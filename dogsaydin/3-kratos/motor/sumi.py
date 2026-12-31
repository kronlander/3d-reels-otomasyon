"""motor.sumi: a bristled ink brush on toothy paper.

A stroke is simulated, not drawn as a shape: a footprint of a few thousand hairs (grouped in tufts) is dragged along the
authored path in sub-pixel steps.  At every step each hair marks the paper or skips it, depending on how hard it presses,
how dry it is and how deep the paper grain is under it.  Ink running out, speed and lift-off make the tufts part and the
hairs miss, which gives the streaky dry-brush end.  Every pixel also keeps the stroke time of its first touch, so a page
can be revealed progressively (`Page.ink(t)`).

Public: BLACK, tooth, Mark, drag, Page, lay, inkify.  Images float32, 1x screen px unless noted.
"""
import math
import numpy as np
import cv2
from numba import njit

BLACK = '#0d0b0e'
THIN = '#4a4037'
SHEET = 2304                                         # paper relief sheet size (px)
_FIB = 1400                                          # capillary fibre tile size (px)
_TUFT_CELLS = 2.5                                    # tuft dryness noise: lattice cells across the whole brush
_FINE_ARC = .5                                       # fibre / hair dryness noise runs on 1x arc length (long streaks)
_INK_USE = 1.25                                      # ink use per px of (pressure-weighted) travel
_TUFT_SLOW = .5                                      # tuft dryness clock of a loaded brush (1 = sim px, .5 = 1x px)
_CACHE = {}


def _paint():
    from motor import paint
    return paint


# ====================================================================================================== numba helpers
@njit(cache=True)
def _u01(a, b, sd):
    """integer lattice hash -> 0..1"""
    v = (a * 0x27d4eb2d + b * 0x165667b1 + sd * 0x61c88647 + 0x9e3779b9) & 0xffffffff
    v = ((v ^ (v >> 15)) * 0x2c1b3c6d) & 0xffffffff
    v = ((v ^ (v >> 12)) * 0x297a2d39) & 0xffffffff
    v = v ^ (v >> 15)
    return (v & 0xffffff) / 16777215.0


@njit(cache=True)
def _wave(x, row, sd):
    """1-D value noise 0..1 along x (lattice period 1), an independent stream per integer `row`"""
    f = math.floor(x)
    i = np.int64(f)
    t = x - f
    t = t * t * (3. - 2. * t)
    a = _u01(i, row, sd)
    return a + (_u01(i + 1, row, sd) - a) * t


@njit(cache=True)
def _wave2(x, y, sd):
    """2-D value noise 0..1 (lattice period 1 on both axes)"""
    fy = math.floor(y)
    j = np.int64(fy)
    t = y - fy
    t = t * t * (3. - 2. * t)
    a = _wave(x, j, sd)
    return a + (_wave(x, j + 1, sd) - a) * t


@njit(cache=True)
def _lines_replace(img, pts, vals, wrap):
    """AA 1-px polylines pts (n, k, 2), each with one value; a later line replaces what is under it.
    wrap: pixel indices taken modulo the image size (seamless tiles)."""
    h, w = img.shape
    for n in range(pts.shape[0]):
        val = vals[n]
        for s in range(pts.shape[1] - 1):
            ax = pts[n, s, 0]; ay = pts[n, s, 1]; bx = pts[n, s + 1, 0]; by = pts[n, s + 1, 1]
            dx = bx - ax; dy = by - ay
            l2 = dx * dx + dy * dy
            x0 = int(math.floor(min(ax, bx))) - 1; x1 = int(math.ceil(max(ax, bx))) + 1
            y0 = int(math.floor(min(ay, by))) - 1; y1 = int(math.ceil(max(ay, by))) + 1
            for yy in range(y0, y1 + 1):
                for xx in range(x0, x1 + 1):
                    t = 0.
                    if l2 > 1e-12:
                        t = ((xx - ax) * dx + (yy - ay) * dy) / l2
                        t = min(1., max(0., t))
                    qx = ax + t * dx - xx; qy = ay + t * dy - yy
                    cov = 1. - math.sqrt(qx * qx + qy * qy)
                    if cov <= 0.:
                        continue
                    if wrap:
                        X = xx % w; Y = yy % h
                    else:
                        if xx < 0 or yy < 0 or xx >= w or yy >= h:
                            continue
                        X = xx; Y = yy
                    img[Y, X] += (val - img[Y, X]) * cov


# ====================================================================================================== paper
def _tooth_sheet(seed):
    key = ('tooth', int(seed))
    if key not in _CACHE:
        fbm = _paint().fbm
        S = SHEET
        g = .9 * fbm(S, S, (3.6, 2.0, 1.2), (1, .9, .6), seed) + .10 * fbm(S, S, (26, 11), (1, .7), seed + 4)
        r = np.random.default_rng(seed + 7001)
        nf = 5200
        start = r.uniform(0, S, (nf, 2))
        head = r.uniform(0, np.pi, nf)
        length = r.uniform(18, 110, nf)
        bend = r.normal(0, .7, nf)
        turn = head[:, None] + bend[:, None] * (np.arange(8) / 7. - .5)[None, :]
        step = (length / 8.)[:, None]
        pts = np.empty((nf, 9, 2))
        pts[:, 0] = start
        pts[:, 1:, 0] = start[:, :1] + np.cumsum(np.cos(turn) * step, 1)
        pts[:, 1:, 1] = start[:, 1:] + np.cumsum(np.sin(turn) * step, 1)
        fib = np.zeros((S, S), np.float32)
        _lines_replace(fib, pts, r.uniform(-1, 1, nf), True)
        fib = cv2.GaussianBlur(fib, (0, 0), .8)
        g += .13 * fib / (float(fib.std()) + 1e-9)
        g = (g - float(g.mean())) / (float(g.std()) + 1e-9)
        sheet = (.5 + .5 * np.tanh(.62 * g)).astype(np.float32)
        sheet.flags.writeable = False
        _CACHE[key] = sheet
    return _CACHE[key]


def tooth(h, w, seed=5):
    """paper relief (h, w) float32 0..1, high = a pit the brush skips; top-left crop of a cached sheet (tiled if bigger).
    The returned array is read-only (it may be a view of the cache)."""
    sh = _tooth_sheet(seed)
    h, w = int(h), int(w)
    if h > SHEET or w > SHEET:
        sh = np.tile(sh, (-(-h // SHEET), -(-w // SHEET)))
        sh.flags.writeable = False
    return sh[:h, :w]


def _fibre_tile():
    """capillary fibre map for the creep halo (0..1), cached"""
    if 'fib' not in _CACHE:
        r = np.random.default_rng(4242)
        n = 9000
        p = r.uniform(0, _FIB, (n, 2))
        a = r.uniform(0, np.pi, n)
        ln = r.uniform(5, 26, n)
        d = np.stack([np.cos(a), np.sin(a)], -1) * ln[:, None]
        pts = np.stack([p, p + d], 1)
        lines = np.zeros((_FIB, _FIB), np.float32)
        _lines_replace(lines, pts, r.uniform(.3, 1., n) * .38, True)
        n_ = _paint().fbm(_FIB, _FIB, (9, 4, 2), None, 4243)
        f = lines + .30 * np.clip(.5 + n_ / 6., 0, 1) + .1
        _CACHE['fib'] = np.clip(f, 0, 1).astype(np.float32)
    return _CACHE['fib']


# ====================================================================================================== the stroke path
def _cr_run(P, n):
    """centripetal Catmull-Rom through P (r, 2), n samples per span plus the last point; returns (pts, local param)"""
    r = len(P)
    t = np.arange(n) / n
    if r == 2:
        tt = np.r_[t, 1.]
        return P[0] + (P[1] - P[0]) * tt[:, None], tt
    ext = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    h00 = 2 * t ** 3 - 3 * t ** 2 + 1; h10 = t ** 3 - 2 * t ** 2 + t
    h01 = -2 * t ** 3 + 3 * t ** 2; h11 = t ** 3 - t ** 2
    out, par = [], []
    for i in range(r - 1):
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        d1 = math.sqrt(max(np.hypot(*(p1 - p0)), 1e-4))
        d2 = math.sqrt(max(np.hypot(*(p2 - p1)), 1e-4))
        d3 = math.sqrt(max(np.hypot(*(p3 - p2)), 1e-4))
        m1 = (p2 - p1) + d2 * ((p1 - p0) / d1 - (p2 - p0) / (d1 + d2))
        m2 = (p2 - p1) + d2 * ((p3 - p2) / d3 - (p3 - p1) / (d2 + d3))
        out.append(h00[:, None] * p1 + h10[:, None] * m1 + h01[:, None] * p2 + h11[:, None] * m2)
        par.append(i + t)
    out.append(P[-1:]); par.append(np.array([r - 1.]))
    return np.vstack(out), np.concatenate(par)


def _skeleton(keys, corners, ss, speed, vmin):
    """the brush path at 1x: uniform arc-length samples with key parameter, width, heading, speed, drawing time"""
    K = np.asarray(keys, float)
    m = len(K)
    cut = sorted(set(int(c) % m for c in corners if 0 < int(c) % m < m - 1)) if len(corners) else []
    bounds = [0] + cut + [m - 1]
    pts, par = [], []
    for a, b in zip(bounds[:-1], bounds[1:]):
        q, u = _cr_run(K[a:b + 1, :2], 48)
        last = b == m - 1
        pts.append(q if last else q[:-1]); par.append((u if last else u[:-1]) + a)
    Q = np.vstack(pts); U = np.concatenate(par)
    seg = np.hypot(*np.diff(Q, axis=0).T)
    cum = np.r_[0., np.cumsum(seg)]
    L = float(cum[-1])
    step = .75 / ss
    n = max(8, int(round(L / step)) + 1)
    s = np.linspace(0., L, n)
    x = np.interp(s, cum, Q[:, 0]); y = np.interp(s, cum, Q[:, 1]); prm = np.interp(s, cum, U)
    if m == 2:
        wid = np.interp(prm, [0, 1], K[:, 2])
    else:
        from scipy.interpolate import PchipInterpolator
        wid = PchipInterpolator(np.arange(m), K[:, 2])(prm)
    wid = np.maximum(wid, 0.)
    head = np.unwrap(np.arctan2(np.gradient(y), np.gradient(x)))
    # slow at the start, the end and every corner
    wm = max(8., float(np.median(K[:, 2])))
    slow = [(0., 1.3 * wm), (L, .8 * wm)] + [(float(np.interp(c, U, cum)), 1.3 * wm) for c in cut]
    v = np.ones(n)
    for sq, R in slow:
        v = np.minimum(v, vmin + (1 - vmin) * np.clip(np.abs(s - sq) / R, 0, 1) ** .8)
    if K.shape[1] > 3:
        v = v * np.clip(np.interp(prm, np.arange(m), K[:, 3]), .05, 3)
    v = np.clip(np.clip(v, 0, 1.4) * speed, 0, 1.6)
    extra = np.zeros(n)
    if K.shape[1] > 4:
        if m == 2:
            extra = np.interp(prm, [0, 1], K[:, 4])
        else:
            from scipy.interpolate import PchipInterpolator
            extra = PchipInterpolator(np.arange(m), K[:, 4])(prm)
    dt = np.r_[0., np.diff(s) / np.maximum(v[1:], .05)]
    tm = np.cumsum(dt)
    tm = tm / max(tm[-1], 1e-9)
    return dict(x=x, y=y, s=s, L=L, n=n, w=wid, head=head, v=v, t=tm, extra=extra, prm=prm)


# ====================================================================================================== the brush
def _hairs(Wb, r, nt=None):
    """hair table for a brush Wb sim px wide (nt = tuft count, None = from the width)"""
    nt = int(np.clip(6 + Wb / 8., 6, 52)) if nt is None else max(1, int(nt))
    nh = int(np.clip(19 * Wb, 260, 5600))
    even = (np.arange(nt) + .5) / nt * 2 - 1
    cen = .5 * np.sort(r.uniform(-1, 1, nt)) + .5 * even
    gap = np.gradient(cen) if nt > 1 else np.array([2.])
    half = .74 * np.abs(gap) + .01
    tuft = r.choice(nt, nh, p=half / half.sum())
    beta = np.clip(cen[tuft] + r.uniform(-1, 1, nh) * 1.02 * half[tuft], -1, 1)
    alpha = r.beta(1.35, 1.2, nh)
    # strays: a few hairs just outside the body, touching on and off
    stray = r.random(nh) < .007
    ns = int(stray.sum())
    beta[stray] = r.choice((-1., 1.), ns) * (1 + .2 * r.random(ns) ** 2)
    alpha[stray] = r.uniform(.35, .9, ns)
    tuft[stray] = np.where(beta[stray] > 0, nt - 1, 0)
    # per tuft: dryness multiplier (lognormal, smoothed with its neighbours) and a lift threshold for forks
    dm = r.lognormal(0, .55, nt)
    dm = np.clip(dm / np.median(dm), .3, 3)
    nb = np.convolve(np.r_[dm[0], dm, dm[-1]], [.5, 0, .5], 'valid')
    dm = .8 * dm + .2 * nb
    lift = r.beta(1, 1.5, nt)
    # five fibres per tuft by across position
    rel = (beta - (cen[tuft] - half[tuft])) / (2 * half[tuft])
    fib = tuft * 5 + np.clip((rel * 5).astype(int), 0, 4)
    prof = 1.2 * alpha ** .66 * np.sqrt(np.clip(1 - alpha ** 5, 0, 1))
    con = 1.14 - .16 * beta ** 2 - .62 * beta ** 8 - .10 * alpha
    return dict(nt=nt, nh=nh, cen=cen, tuft=tuft.astype(np.int64), beta=beta, alpha=alpha, stray=stray, dm=dm, lift=lift,
                fib=fib.astype(np.int64), prof=prof, con=con)


@njit(cache=True)
def _deposit(ink, wet, arr, px, py, cph, sph, wl, spread, ratio, splitj, dryj, forkj, vj, tj, sarc, sarc_t, sarc_f,
             cen, dm, lift, tuft, fib, beta, alpha, prof, con, stray, sheet, offy, offx, grip, gain, Wb, sd):
    """sweep the hairs along the path samples, depositing ink / wetness / first-touch time (sim px buffers)"""
    H, Wd = ink.shape
    S = sheet.shape[0]
    nt = cen.shape[0]
    nh = beta.shape[0]
    wander = np.zeros(nt)
    ntuft = np.zeros(nt)
    nfib = np.zeros(nt * 5)
    off = np.zeros(nt, np.bool_)
    p_wander = 1. / (1.6 * Wb); p_tuft = 1. / (.95 * Wb); p_fib = 1. / (.42 * Wb)
    p_hair = 1. / (.16 * Wb); p_stray = 1. / (.22 * Wb)
    tcell = _TUFT_CELLS / nt
    for j in range(px.shape[0]):
        if spread[j] < .5:
            continue
        sj = sarc[j]
        st = sarc_t[j]
        sf = sarc_f[j]
        dj = dryj[j]
        fj = forkj[j]
        spl_ = splitj[j]
        noisy = dj > .02
        for t in range(nt):
            wander[t] = .22 * (spl_ + fj) * (_wave(sj * p_wander, t, sd + 3) - .5)
            off[t] = ratio[j] < 1.6 * fj * lift[t]
            if noisy:
                ntuft[t] = _wave2(st * p_tuft, t * tcell, sd + 5) - .5      # neighbouring tufts dry out together
                for f in range(5):
                    nfib[t * 5 + f] = _wave(sf * p_fib, t * 5 + f, sd + 7) - .5
        shrink = 1. - .86 * spl_
        vv = vj[j]
        paper = grip + .30 * vv * (.18 + .55 * dj)
        wetk = (1.12 - min(1., vv)) * (1. - min(1., dj))
        cx = px[j]; cy = py[j]; c = cph[j]; s = sph[j]; L = wl[j]; half = .5 * spread[j]; tnow = tj[j]
        for k in range(nh):
            t = tuft[k]
            if off[t]:
                continue
            if stray[k]:
                b = beta[k] + wander[t]
                cn = 2.6 * _wave(sj * p_stray, k, sd + 11) - 1.55
            else:
                b = cen[t] + wander[t] + (beta[k] - cen[t]) * shrink
                cn = con[k]
            d = dj * dm[t]
            if noisy:
                d += dj * (1.5 * ntuft[t] + 1.5 * nfib[fib[k]] + .7 * (_wave(sf * p_hair, k, sd + 13) - .5))
            uu = (alpha[k] - .52) * L
            ww = b * prof[k] * half
            x = cx + uu * c - ww * s
            y = cy + uu * s + ww * c
            ix = int(math.floor(x + .5)); iy = int(math.floor(y + .5))
            if ix < 1 or iy < 1 or ix >= Wd - 1 or iy >= H - 1:
                continue
            tau = sheet[(iy + offy) % S, (ix + offx) % S]
            g = 7. * (cn - d - tau * paper) + .35
            if g <= 0.:
                continue
            if g > 1.:
                g = 1.
            q = g * gain
            if stray[k]:
                q *= 1.4
            for oy in range(-1, 2):
                wy = 1. - abs(iy + oy - y) / 1.05
                if wy <= 0.:
                    continue
                for ox in range(-1, 2):
                    wx = 1. - abs(ix + ox - x) / 1.05
                    if wx <= 0.:
                        continue
                    qq = q * wx * wy
                    ink[iy + oy, ix + ox] += qq
                    wet[iy + oy, ix + ox] += qq * wetk
                    if qq > .004 and tnow < arr[iy + oy, ix + ox]:
                        arr[iy + oy, ix + ox] = tnow


def _blur(a, s):
    return cv2.GaussianBlur(a, (0, 0), float(s)) if s > .3 else a


def _smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _down(a, ss):
    h, w = a.shape
    return a.reshape(h // ss, ss, w // ss, ss).mean((1, 3))


class Mark:
    """one simulated stroke on a page: ROI origin (ox, oy) and maps d (thickness), wet, arr (first-touch time, 2 = never),
    bleed (grain density); drawn over page time t0..t1"""

    def __init__(self, ox, oy, d, wet, arr, t0=0., t1=1., bleed=None, kind='stroke', info=None):
        self.ox, self.oy = int(ox), int(oy)
        self.d, self.wet, self.arr = d, wet, arr
        self.t0, self.t1 = float(t0), float(t1)
        self.bleed = bleed if bleed is not None else np.zeros_like(d)
        self.kind = kind
        self.info = info if info is not None else {}


def _creep(d, wet, arr, R, seed):
    """capillary feathering: a hairy fringe grows out of the solid wet ink along the paper fibres"""
    from scipy.ndimage import distance_transform_edt
    src = (d > .55) & (cv2.dilate(wet, np.ones((9, 9), np.uint8)) > .12)
    if not src.any():
        return d, arr
    h, w = d.shape
    r, (iy, ix) = distance_transform_edt(~src, return_indices=True)
    wn = cv2.dilate(wet, np.ones((15, 15), np.uint8))[iy, ix]
    src_t = arr[iy, ix]
    tile = np.roll(_fibre_tile(), ((131 * seed) % 997, (57 * seed) % 991), (0, 1))
    if h > _FIB or w > _FIB:
        tile = np.tile(tile, (-(-h // _FIB), -(-w // _FIB)))
    f = tile[:h, :w]
    reach = R * wn * (.25 + 1.75 * f * f + .35 * f)
    a = np.clip(reach - r + .6, 0, 1) * np.clip(1.05 - r / (2.6 * R + 1), 0, 1) * .8
    a = _blur(a.astype(np.float32), .6)
    grow = a > d + .02
    arr = np.where(grow, src_t + .05 + .035 * r, arr).astype(np.float32)
    return np.maximum(d, a), arr


def drag(keys, corners=(), seed=0, load=1.0, dry=.18, deplete=.75, split=.55, speed=1.0, tilt=math.radians(50),
         follow=.55, lag=.75, elong=1.36, flat=.84, gain=.55, grip=.26, tufts=None, vmin=.22, t0=0., t1=1., bleed=2.6,
         fork=0., forkin=0., ss=2, h=1080, w=1920):
    """simulate one brush stroke along keys (x, y, width[, speed[, dryness]]) -> Mark (None if its ROI is < 4 px)"""
    K = np.asarray(keys, float)
    if K.ndim != 2 or len(K) < 2:
        return None
    ss = int(ss)
    wmax = float(K[:, 2].max())
    grow = 1.1 * wmax + 10
    x0 = max(-40., K[:, 0].min() - grow); x1 = min(w + 40., K[:, 0].max() + grow)
    y0 = max(-40., K[:, 1].min() - grow); y1 = min(h + 40., K[:, 1].max() + grow)
    ox, oy = int(math.floor(x0)), int(math.floor(y0))
    rw, rh = int(math.ceil(x1)) - ox, int(math.ceil(y1)) - oy
    if rw < 4 or rh < 4 or wmax <= 0:
        return None
    P = _skeleton(K, corners, ss, speed, vmin)
    n = P['n']
    r = np.random.default_rng(seed)
    Wb = wmax * ss
    hb = _hairs(Wb, r, tufts)
    # footprint angle: follows the heading with a lag
    lag_px = max(lag * wmax, 2.)
    ds = np.r_[0., np.diff(P['s'])]
    phi = np.empty(n)
    ph = tilt
    wrap = lambda a: (a + np.pi) % (2 * np.pi) - np.pi
    for j in range(n):
        target = tilt + follow * wrap(P['head'][j] - tilt)
        ph = ph + wrap(target - ph) * min(1., ds[j] / lag_px)
        phi[j] = ph
    # ink schedule
    wid = P['w']
    used = _INK_USE * np.cumsum(np.sqrt(np.clip(wid / wmax, 0, None)) * ds)
    reach = 9 * load * wmax
    v = P['v']
    vs = v
    if n > 130:
        k = np.hanning(121); k /= k.sum()
        vs = np.convolve(np.r_[np.full(60, v[0]), v, np.full(60, v[-1])], k, 'valid')
    dryj = dry * (.15 + .85 * np.clip(vs, 0, 1)) + deplete * np.clip(used / reach, 0, 1.6) ** 1.35 * (.30 + .70 * np.clip(vs, 0, 1.3))
    rel = np.clip(1 - wid / wmax, 0, 1)
    pos = P['s'] / max(P['L'], 1e-9)
    let_go = _smoothstep(.15, .8, rel)
    forkj = np.clip(fork * _smoothstep(.55, .95, pos) * let_go + forkin * (1 - _smoothstep(.04, .30, pos)) * let_go, 0, 1)
    wd = wid * ss * flat
    spread = wd * (1 - forkj) + forkj * (.40 * Wb * flat + .60 * wd)
    spread = np.where(wd < .5, 0., spread)
    ratio = wd / (Wb * flat)
    dryj = np.maximum(0, 1.15 * dryj + .35 * forkj + P['extra'])
    splitj = np.clip(1.25 * split * dryj + .10 * split * np.clip(vs, 0, 1) + .5 * forkj, 0, .97)
    # sim buffers (pixel centres at integers; 1x point x -> sim (x - ox + .5) ss - .5)
    Hs, Ws = rh * ss, rw * ss
    ink = np.zeros((Hs, Ws), np.float32)
    wet = np.zeros((Hs, Ws), np.float32)
    arr = np.full((Hs, Ws), 2., np.float32)
    px = (P['x'] - ox + .5) * ss - .5
    py = (P['y'] - oy + .5) * ss - .5
    # dryness-noise clocks (sim px of arc): a brush that starts dry skips whole tufts in short bursts (the tilted
    # footprint turns them into diagonal dry bands); a loaded brush that runs out loses tufts in long streaks
    tuft_rate = _TUFT_SLOW + (1. - _TUFT_SLOW) * float(_smoothstep(.25, .45, dry))
    sarc = P['s'] * ss
    sarc_t = sarc * tuft_rate
    sarc_f = sarc * _FINE_ARC
    sheet = _tooth_sheet(5)
    offy = (37 * int(seed)) % 1500
    _deposit(ink, wet, arr, px, py, np.cos(phi), np.sin(phi), wid * ss * elong, spread, ratio, splitj, dryj, forkj,
             v, P['t'], sarc, sarc_t, sarc_f, hb['cen'], hb['dm'], hb['lift'], hb['tuft'], hb['fib'], hb['beta'], hb['alpha'],
             hb['prof'], hb['con'], hb['stray'], sheet, offy, 3 * offy, float(grip), float(gain), float(Wb),
             int(seed) * 31 + 17)
    # finishing at sim resolution
    c = 1 - np.exp(-.46 * ink)
    soak = (1 - np.exp(-.34 * _blur(wet, 6 * ss / 2))) ** 1.3
    closed = _smoothstep(.33, .52, _blur(c, 3.2 * ss / 2))
    c = c + (closed - c) * soak
    c = np.clip(1.1 * (_blur(c.astype(np.float32), .4 * ss / 2) - .05), 0, 1).astype(np.float32)
    hole = (arr > 1.5) & (c > .02)
    if hole.any():
        near = cv2.erode(arr, np.ones((9, 9), np.uint8))
        arr = np.where(hole, near, arr)
    wt = ((1 - np.exp(-.14 * wet)) * c).astype(np.float32)
    D = _down(c, ss).astype(np.float32)
    Wt = _down(wt, ss).astype(np.float32)
    cov = (c > .02) & (arr < 1.5)
    num = _down(np.where(cov, arr, 0.), ss)
    cnt = _down(cov.astype(np.float32), ss)
    A1 = np.where(cnt > 0, num / np.maximum(cnt, 1e-9), 2.).astype(np.float32)
    Po = _down((1 - np.exp(-.045 * ink)), ss).astype(np.float32)
    if bleed > 0:
        D, A1 = _creep(D, Wt, A1, float(bleed), int(seed))
    info = dict(n=n, hairs=hb['nh'], tufts=hb['nt'], length=P['L'])
    return Mark(ox, oy, D.astype(np.float32), Wt, A1.astype(np.float32), t0, t1, Po, 'stroke', info)


# ====================================================================================================== page
class Page:
    """an ordered set of simulated marks on one page"""

    def __init__(self, h=1080, w=1920, seed=0, ss=2):
        self.h, self.w, self.seed, self.ss = int(h), int(w), seed, int(ss)
        self.marks = []

    def stroke(self, keys, corners=(), **kw):
        if 'seed' not in kw:
            kw['seed'] = 101 * self.seed + 17 * len(self.marks) + 3
        m = drag(keys, corners, ss=self.ss, h=self.h, w=self.w, **kw)
        if m is not None:
            self.marks.append(m)
        return m

    def add(self, mark):
        if mark is not None:
            self.marks.append(mark)
        return mark

    def ink(self, t=1e9, only=None, skip=(), full=False):
        D = np.zeros((self.h, self.w), np.float32)
        Wt = np.zeros((self.h, self.w), np.float32)
        Po = np.zeros((self.h, self.w), np.float32) if full else None
        for i, m in enumerate(self.marks):
            if (only is not None and i not in only) or i in skip or t < m.t0:
                continue
            mh, mw = m.d.shape
            X0, Y0 = max(0, m.ox), max(0, m.oy)
            X1, Y1 = min(self.w, m.ox + mw), min(self.h, m.oy + mh)
            if X1 <= X0 or Y1 <= Y0:
                continue
            sl = (slice(Y0 - m.oy, Y1 - m.oy), slice(X0 - m.ox, X1 - m.ox))
            d = m.d[sl]
            u = (t - m.t0) / max(1e-6, m.t1 - m.t0)
            if u >= 1.6:
                dg, wg = d, m.wet[sl]
            else:
                g = np.clip((u + .012 - m.arr[sl]) * 50., 0, 1)
                dg, wg = d * g, m.wet[sl] * g
            tgt = D[Y0:Y1, X0:X1]
            tgt[:] = 1 - (1 - tgt) * (1 - dg)
            np.maximum(Wt[Y0:Y1, X0:X1], wg, out=Wt[Y0:Y1, X0:X1])
            if full:
                p = Po[Y0:Y1, X0:X1]
                p[:] = 1 - (1 - p) * (1 - .8 * m.bleed[sl] * (dg > .02))
        return (D, Wt, Po) if full else (D, Wt)


# ====================================================================================================== on paper
def lay(base, ink, wet=None, pool=None, col=BLACK, thin=THIN, sheen=0.):
    """ink of thickness `ink` (h, w) 0..1 on the picture `base`: thin film leans to `thin`, full film is `col`"""
    rgb = _paint().rgb
    base = np.asarray(base, np.float32)
    out = np.array(base, np.float32, copy=True)
    ink = np.asarray(ink, np.float32)
    nz = ink > 0
    rows = np.flatnonzero(nz.any(1))
    if not len(rows):
        return out
    cols = np.flatnonzero(nz.any(0))
    pad = 8 if pool is not None else 0
    y0, y1 = max(0, rows[0] - pad), min(ink.shape[0], rows[-1] + 1 + pad)
    x0, x1 = max(0, cols[0] - pad), min(ink.shape[1], cols[-1] + 1 + pad)
    k_ = ink[y0:y1, x0:x1]
    k = _smoothstep(.15, .95, k_)[..., None]
    c = rgb(thin) * (1 - k) + rgb(col) * k
    if pool is not None:
        g = _blur(np.asarray(pool, np.float32), .7)[y0:y1, x0:x1][..., None]
        c = c * (1.2 - .5 * _smoothstep(.10, .60, g)) + .030 * (1 - _smoothstep(.06, .50, g)) * k
        if wet is not None and sheen > 0:
            wt = np.asarray(wet, np.float32)
            hgt = _blur(np.asarray(pool, np.float32) * wt, 2.2) + .35 * _blur(ink, 3.2)
            gx = cv2.Sobel(hgt, cv2.CV_32F, 1, 0)[y0:y1, x0:x1]
            gy = cv2.Sobel(hgt, cv2.CV_32F, 0, 1)[y0:y1, x0:x1]
            hi = np.clip(.55 * gx + .84 * gy - .02, 0, .5) * sheen * 3 * _smoothstep(.15, .6, wt[y0:y1, x0:x1]) * (k_ > .9)
            c = c + hi[..., None] * np.array([.86, .93, 1.], np.float32)
    a = k_[..., None]
    seg = out[y0:y1, x0:x1]
    seg[:] = seg * (1 - a) + c * a
    return out


def inkify(mask, amp=.45, seed=0, sig=1.2, warp=1.6):
    """a clean mask (h, w) 0..1 -> the same shape with a torn, paper-grain edge"""
    m = np.asarray(mask, np.float32)
    h, w = m.shape
    if warp > 0:
        fbm = _paint().fbm
        mx = fbm(h, w, (14, 4.9), (1, .45), seed)
        my = fbm(h, w, (14, 4.9), (1, .45), seed + 1)
        mx *= warp; mx += np.arange(w, dtype=np.float32)[None, :]
        my *= warp; my += np.arange(h, dtype=np.float32)[:, None]
        m = cv2.remap(m, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    m = np.array(_blur(m, sig), np.float32, copy=True)
    t = np.roll(tooth(h, w, 5), (97 * seed, 41 * seed), (0, 1))
    # the grain only acts near the edge (m ~ .5): (.5 - t) amp (1 - |2m - 1|), then re-sharpen with a smoothstep
    e = np.abs(2 * m - 1)
    np.subtract(1, e, out=e)
    e *= (.5 - t)
    e *= amp
    m += e
    m -= .32
    m *= 1 / .36
    np.clip(m, 0, 1, out=m)
    return m * m * (3 - 2 * m)
