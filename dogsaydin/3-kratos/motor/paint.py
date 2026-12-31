"""motor.paint: colour helpers, smooth noise and the gouache layer (stroke repaint, pigment mottle, broad dabs).

Images are float32 (h, w, 3) RGB, nominally 0..1 (light may exceed 1 until the finish)."""
import math
import numpy as np
import cv2
from numba import njit, prange

from . import W, H

f32 = np.float32


# ----------------------------------------------------------------------------------------------------------- colour basics
def rgb(h):
    """'#rrggbb' / 'rrggbb' -> float32 (3,) in 0..1; a 3-sequence of floats passes through as float32."""
    if isinstance(h, str):
        s = h.strip().lstrip('#')
        return np.array([int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)], np.float32) / np.float32(255.)
    return np.asarray(h, np.float32).reshape(3)


def smooth(a, b, x):
    """smoothstep edge from a to b (reversed edges a > b fall from 1 to 0)"""
    x = np.asarray(x)
    if x.dtype == np.float32:                                   # keep big float32 maps in float32
        t = np.clip((x - np.float32(a)) * np.float32(1. / (b - a + 1e-9)), 0, 1)
        return t * t * (np.float32(3.) - np.float32(2.) * t)
    t = np.clip((x.astype(np.float64) - a) / (b - a + 1e-9), 0., 1.)
    return t * t * (3. - 2. * t)


def lum(img):
    """Rec.601 luma over the last axis"""
    img = np.asarray(img)
    return .299 * img[..., 0] + .587 * img[..., 1] + .114 * img[..., 2]


def grid(h=H, w=W):
    """(x, y) pixel coordinate planes, float32 (h, w) each; note argument order (h, w), return order (x, y)"""
    xs = np.arange(int(w), dtype=np.float32)
    ys = np.arange(int(h), dtype=np.float32)
    return np.broadcast_to(xs[None, :], (int(h), int(w))).copy(), np.broadcast_to(ys[:, None], (int(h), int(w))).copy()


def ramp(t, stops):
    """piecewise-linear colour ramp; stops = [(pos, colour), ...] ascending; t clamps to the end colours"""
    t = np.asarray(t, np.float64)
    pos = np.array([float(p) for p, _ in stops], np.float64)
    cols = np.stack([rgb(c) for _, c in stops]).astype(np.float64)
    out = np.empty(t.shape + (3,), np.float32)
    for c in range(3):
        out[..., c] = np.interp(t, pos, cols[:, c])
    return out


# ----------------------------------------------------------------------------------------------------------- noise
def fbm(h, w, scales=(72, 26, 10.5, 4.5), weights=None, seed=0, aspect=1.0):
    """Sum of bicubically upsampled Gaussian lattices, one per feature size; normalised to mean 0, std 1."""
    h, w = int(h), int(w)
    if weights is None:
        weights = [.55 ** i for i in range(len(scales))]
    rng = np.random.default_rng(seed)
    acc = np.zeros((h, w), np.float32)
    for s, wt in zip(scales, weights):
        rows = max(2, int(h / float(s)) + 3)
        cols = max(2, int(w / (float(s) * aspect)) + 3)
        lat = rng.standard_normal((rows, cols)).astype(np.float32)
        up = cv2.resize(lat, (w, h), interpolation=cv2.INTER_CUBIC)
        cv2.scaleAdd(up, float(wt), acc, dst=acc)
    m = float(acc.mean())
    sd = float(acc.std())
    acc -= m
    acc *= np.float32(1. / (sd + 1e-12))
    return acc


def _gauss(img, s):
    s = float(s)
    if s <= .3:
        return img
    return cv2.GaussianBlur(img, (0, 0), s, borderType=cv2.BORDER_REFLECT_101)


def _wide_gauss(img, s):
    """large-sigma Gaussian on a half-size copy (bilinear back up); the structure field is smooth anyway"""
    h, w = img.shape[:2]
    if s <= 8 or h < 64 or w < 64:
        return _gauss(img, s)
    sm = cv2.resize(img, (w // 2, h // 2), interpolation=cv2.INTER_AREA)
    sm = cv2.GaussianBlur(sm, (0, 0), s / 2., borderType=cv2.BORDER_REFLECT_101)
    return cv2.resize(sm, (w, h), interpolation=cv2.INTER_LINEAR)


# ----------------------------------------------------------------------------------------------------------- brush marks
@njit(cache=True, fastmath=True)
def _hash01(ix, iy, sd):
    h = (ix * 73856093) ^ (iy * 19349663) ^ (sd * 83492791)
    h = h & 0xffffffff
    h = ((h ^ (h >> 16)) * 0x45d9f3b) & 0xffffffff
    h = ((h ^ (h >> 16)) * 0x45d9f3b) & 0xffffffff
    h = h ^ (h >> 16)
    return (h & 0xffffff) / 16777215.0


@njit(cache=True, fastmath=True)
def _vn(x, y, sd):
    """2-D value noise in 0..1: hashed lattice, smoothstep blend"""
    fx = math.floor(x)
    fy = math.floor(y)
    ix = np.int64(fx)
    iy = np.int64(fy)
    tx = x - fx
    ty = y - fy
    tx = tx * tx * (3. - 2. * tx)
    ty = ty * ty * (3. - 2. * ty)
    a = _hash01(ix, iy, sd)
    b = _hash01(ix + 1, iy, sd)
    c = _hash01(ix, iy + 1, sd)
    d = _hash01(ix + 1, iy + 1, sd)
    top = a + (b - a) * tx
    bot = c + (d - c) * tx
    return top + (bot - top) * ty


@njit(cache=True, fastmath=True)
def _vn1(x, row, sd):
    """1-D value noise in 0..1 along x on lattice row `row` (an independent stream per row)"""
    fx = math.floor(x)
    ix = np.int64(fx)
    tx = x - fx
    tx = tx * tx * (3. - 2. * tx)
    a = _hash01(ix, row, sd)
    b = _hash01(ix + 1, row, sd)
    return a + (b - a) * tx


@njit(cache=True, fastmath=True)
def _stroke_geom(paths, hws, shape, hh):
    """per stroke: segments (ax, ay, ux, uy, len, cum), reach segments (ends pushed out by the end overshoot),
    total length and the row range it can touch"""
    ns = paths.shape[0]
    nseg = paths.shape[1] - 1
    seg = np.empty((ns, nseg, 6))
    rch = np.empty((ns, nseg, 4))
    ltot = np.empty(ns)
    yr = np.empty((ns, 2), np.int64)
    for k in range(ns):
        hw = hws[k]
        tot = 0.
        for i in range(nseg):
            ax = paths[k, i, 0]
            ay = paths[k, i, 1]
            dx = paths[k, i + 1, 0] - ax
            dy = paths[k, i + 1, 1] - ay
            ln = math.sqrt(dx * dx + dy * dy)
            if ln < 1e-6:
                ln = 1e-6
            seg[k, i, 0] = ax
            seg[k, i, 1] = ay
            seg[k, i, 2] = dx / ln
            seg[k, i, 3] = dy / ln
            seg[k, i, 4] = ln
            seg[k, i, 5] = tot
            tot += ln
            rch[k, i, 0] = ax
            rch[k, i, 1] = ay
            rch[k, i, 2] = ax + dx
            rch[k, i, 3] = ay + dy
        if tot < .5:
            tot = .5
        ltot[k] = tot
        om = (.07 * tot + .25 * hw + 1.) if shape == 0 else 0.
        rch[k, 0, 0] -= seg[k, 0, 2] * om
        rch[k, 0, 1] -= seg[k, 0, 3] * om
        rch[k, nseg - 1, 2] += seg[k, nseg - 1, 2] * om
        rch[k, nseg - 1, 3] += seg[k, nseg - 1, 3] * om
        reach = hw + min(1.6, .28 * hw) * .5 + 1.7
        lo = 1e18
        hi = -1e18
        for i in range(nseg):
            lo = min(lo, rch[k, i, 1], rch[k, i, 3])
            hi = max(hi, rch[k, i, 1], rch[k, i, 3])
        yr[k, 0] = max(0, int(math.floor(lo - reach)))
        yr[k, 1] = min(hh - 1, int(math.ceil(hi + reach)))
    return seg, rch, ltot, yr


@njit(cache=True, fastmath=True, parallel=True)
def _lay_strokes(canvas, lab, use_lab, paths, cols, hws, opas, drys, seeds, labc, bristle, shape):
    """Paint the strokes in order (later over earlier).  Every pixel only sees the strokes that cover it, in order, so
    horizontal bands of the canvas are painted independently.  paths (n, npt, 2) xy; shape 0 flat, 1 round, 2 leaf,
    3 taper."""
    hh = canvas.shape[0]
    ww = canvas.shape[1]
    ns = paths.shape[0]
    nseg = paths.shape[1] - 1
    seg, rch, ltots, yr = _stroke_geom(paths, hws, shape, hh)
    bh = 8
    nb = (hh + bh - 1) // bh
    for band in prange(nb):
        yb0 = band * bh
        yb1 = min(hh - 1, yb0 + bh - 1)
        for k in range(ns):
            if yr[k, 1] < yb0 or yr[k, 0] > yb1:
                continue
            hw = hws[k]
            sd = seeds[k]
            ltot = ltots[k]
            over_max = (.07 * ltot + .25 * hw + 1.) if shape == 0 else 0.
            rag_amp = min(1.6, .28 * hw)
            lim = hw + rag_amp * .5 + 1.2
            reach = lim + .5
            cr = cols[k, 0]
            cg = cols[k, 1]
            cb = cols[k, 2]
            opa = opas[k]
            dry = drys[k]
            rag_per = 1. / (3. + .5 * hw)
            f1 = 3. + .42 * hw
            f2 = 7. + .9 * hw
            g1 = 1. / (4. * hw + 10.)
            g2 = 1. / (7. * hw + 14.)
            ihw = 1. / hw
            iL = 1. / ltot
            endzone = .07 * ltot + .25 * hw + 1.6
            lk = labc[k]
            for y in range(max(yr[k, 0], yb0), min(yr[k, 1], yb1) + 1):
                fy = float(y)
                # x span of this row within reach of any segment (conservative)
                xl = 1e18
                xr = -1e18
                for i in range(nseg):
                    ay = rch[k, i, 1]
                    by = rch[k, i, 3]
                    if by != ay:
                        ta = (fy - reach - ay) / (by - ay)
                        tb = (fy + reach - ay) / (by - ay)
                        if ta > tb:
                            tt = ta
                            ta = tb
                            tb = tt
                        if ta < 0.:
                            ta = 0.
                        if tb > 1.:
                            tb = 1.
                        if ta > tb:
                            continue
                    else:
                        if abs(fy - ay) > reach:
                            continue
                        ta = 0.
                        tb = 1.
                    xa = rch[k, i, 0] + (rch[k, i, 2] - rch[k, i, 0]) * ta
                    xb = rch[k, i, 0] + (rch[k, i, 2] - rch[k, i, 0]) * tb
                    xl = min(xl, xa, xb)
                    xr = max(xr, xa, xb)
                if xr < xl:
                    continue
                x0 = max(0, int(math.floor(xl - reach)))
                x1 = min(ww - 1, int(math.ceil(xr + reach)))
                for x in range(x0, x1 + 1):
                    if use_lab and lab[y, x] != lk:
                        continue
                    fx = float(x)
                    # nearest point on the centre polyline (first / last segment extended past the ends)
                    best = 1e18
                    bs = 0.
                    bp = 0.
                    for i in range(nseg):
                        qx0 = fx - seg[k, i, 0]
                        qy0 = fy - seg[k, i, 1]
                        ux = seg[k, i, 2]
                        uy = seg[k, i, 3]
                        t = qx0 * ux + qy0 * uy
                        if i > 0 and t < 0.:
                            t = 0.
                        if i < nseg - 1 and t > seg[k, i, 4]:
                            t = seg[k, i, 4]
                        qx = qx0 - t * ux
                        qy = qy0 - t * uy
                        d2 = qx * qx + qy * qy
                        if d2 < best:
                            best = d2
                            bp = seg[k, i, 5] + t
                            bs = 1. if ux * qy0 - uy * qx0 >= 0. else -1.
                    if best > lim * lim:
                        continue
                    if bp < -over_max or bp > ltot + over_max:
                        continue
                    dist = math.sqrt(best)
                    u = dist * bs * ihw
                    bt = bp * iL
                    if bt < 0.:
                        bt = 0.
                    elif bt > 1.:
                        bt = 1.
                    # half-width of the mark here (constant for the flat brush)
                    if shape == 0:
                        hwl = hw
                    elif shape == 1:
                        hwl = hw * (.35 + .65 * math.sqrt(max(0., math.sin(math.pi * (.06 + .88 * bt)))))
                    elif shape == 2:
                        hwl = hw * max(0., math.sin(math.pi * bt ** .75)) ** .8 + .15
                    else:
                        hwl = hw * (1. - bt) ** .7 + .25
                    # ragged sides, independent on the two sides
                    rag = (_vn1(bp * rag_per, 1 if bs > 0. else 2, sd) - .5) * rag_amp
                    ce = (hwl + rag - dist) * (1. / 1.15) + .5
                    if ce <= 0.:
                        continue
                    if ce > 1.:
                        ce = 1.
                    # squared, slightly ragged ends
                    fe = 1.
                    if shape == 0:
                        if bp < endzone:
                            o0 = (.02 + .10 * (_vn1(u * 3.1, 3, sd) - .5)) * ltot + .25 * hw
                            fe = (bp + o0) * (1. / 1.6) + .5
                        if bp > ltot - endzone:
                            o1 = (.02 + .10 * (_vn1(u * 3.1, 4, sd) - .5)) * ltot + .25 * hw
                            e1 = (ltot - bp + o1) * (1. / 1.6) + .5
                            if e1 < fe:
                                fe = e1
                        if fe <= 0.:
                            continue
                        if fe > 1.:
                            fe = 1.
                    elif bp < 0. or bp > ltot:
                        continue
                    # bristle streaks along the stroke
                    b = 2. * (.62 * _vn(u * f1, bp * g1, sd + 1) + .38 * _vn(u * f2, bp * g2, sd + 2) - .5)
                    a = ce * fe * opa
                    if dry > 0.:
                        fd = (.5 + .5 * b - .78 * dry * (.25 + bt)) * 5. + .5
                        if fd <= 0.:
                            continue
                        if fd < 1.:
                            a *= fd
                    if a < .003:
                        continue
                    v = 1. + b * bristle
                    canvas[y, x, 0] += (cr * v - canvas[y, x, 0]) * a
                    canvas[y, x, 1] += (cg * v - canvas[y, x, 1]) * a
                    canvas[y, x, 2] += (cb * v - canvas[y, x, 2]) * a


_SHAPES = {'flat': 0, 'round': 1, 'leaf': 2, 'taper': 3}


@njit(cache=True, fastmath=True)
def _luma32(img):
    h, w = img.shape[0], img.shape[1]
    out = np.empty((h, w), np.float32)
    for y in range(h):
        for x in range(w):
            r = max(img[y, x, 0], 0.)
            g = max(img[y, x, 1], 0.)
            b = max(img[y, x, 2], 0.)
            out[y, x] = .299 * r + .587 * g + .114 * b
    return out


@njit(cache=True, fastmath=True)
def _tensor(gx, gy):
    h, w = gx.shape
    out = np.empty((h, w, 3), np.float32)
    for y in range(h):
        for x in range(w):
            a = gx[y, x]
            b = gy[y, x]
            out[y, x, 0] = a * a
            out[y, x, 1] = b * b
            out[y, x, 2] = a * b
    return out


@njit(cache=True, fastmath=True)
def _heading(J, wander):
    """dominant structure direction + pi/2 (along the edges), plus wander scaled by (1 - coherence)"""
    h, w = wander.shape
    out = np.empty((h, w), np.float32)
    hp = math.pi / 2
    for y in range(h):
        for x in range(w):
            jxx = J[y, x, 0]
            jyy = J[y, x, 1]
            jxy = J[y, x, 2]
            d = jxx - jyy
            c = math.sqrt(d * d + 4. * jxy * jxy) / (jxx + jyy + 1e-6)
            if c > 1.:
                c = 1.
            elif c < 0.:
                c = 0.
            out[y, x] = .5 * math.atan2(2. * jxy, d) + hp + wander[y, x] * (.15 + .6 * (1. - c))
    return out


def _orientation(guide, seed):
    """stroke heading field (radians): along the image structure, wandering where the structure is weak"""
    h, w = guide.shape[:2]
    L = _gauss(_luma32(guide), 6.)
    gx = cv2.Sobel(L, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(L, cv2.CV_32F, 0, 1, ksize=3)
    J = np.ascontiguousarray(_wide_gauss(_tensor(gx, gy), 14.))
    return _heading(J, fbm(h, w, (160, 60), (1, .5), seed + 9))


def repaint(guide, sizes=(30, 14, 7), seed=1, angle=None, lab=None, mask=None, thr=(0, .02, .02), density=1.0, aspect=4.5,
            jit=(.012, .03, .03), op=.92, dry=.12, start=None, curve=.5, bristle=.05, shape='flat'):
    """Coarse-to-fine painterly re-statement of `guide` in flat gouache brush strokes (one pass per half-width)."""
    guide = np.ascontiguousarray(np.asarray(guide, np.float32)[..., :3])
    h, w = guide.shape[:2]
    rng = np.random.default_rng(seed)
    canvas = np.array(start if start is not None else guide, np.float32, copy=True)[..., :3]
    canvas = np.ascontiguousarray(canvas)
    theta = _orientation(guide, seed) if angle is None else np.asarray(angle, np.float32)
    use_lab = lab is not None
    labi = np.ascontiguousarray(lab, dtype=np.int32) if use_lab else np.zeros((1, 1), np.int32)
    mk = None if mask is None else np.asarray(mask, np.float32)
    shp = _SHAPES.get(shape, 0)
    thr = tuple(thr) if thr is not None else (0,)
    for pi, hw in enumerate(sizes):
        hw = float(hw)
        ref = guide if use_lab else _gauss(guide, max(.6, .28 * hw))
        step = 1.35 * hw / math.sqrt(max(density, 1e-6))
        xs = np.arange(step / 2, w, step)
        ys = np.arange(step / 2, h, step)
        if len(xs) == 0 or len(ys) == 0:
            continue
        gx, gy = np.meshgrid(xs, ys)
        gx = gx.ravel()
        gy = gy.ravel()
        n = gx.size
        gx = np.clip(gx + rng.uniform(-.6, .6, n) * step, 0, w - 1)
        gy = np.clip(gy + rng.uniform(-.6, .6, n) * step, 0, h - 1)
        ix = np.rint(gx).astype(np.int64)
        iy = np.rint(gy).astype(np.int64)
        keep = np.ones(n, bool)
        if mk is not None:
            keep &= mk[iy, ix] > .3
        th_p = float(thr[min(pi, len(thr) - 1)])
        if pi > 0 or th_p > 0:
            cur = _wide_gauss(canvas, max(.8, .4 * hw))
            err = np.abs(cur[iy, ix] - ref[iy, ix]).mean(-1)
            keep &= err > th_p * rng.uniform(.4, 1.6, n)
        idx = np.nonzero(keep)[0]
        rng.shuffle(idx)
        m = idx.size
        if m == 0:
            continue
        cx = gx[idx]
        cy = gy[idx]
        jx = ix[idx]
        jy = iy[idx]
        # colour: sampled reference, jittered in saturation, value and warmth
        c = np.clip(ref[jy, jx].astype(np.float64), 0, None)
        g = c.mean(1, keepdims=True)
        cs = g + (c - g) * (1. + 4. * rng.normal(0, jit[1], (m, 1)))
        v = rng.normal(0, jit[2], (m, 1))
        warm = rng.normal(0, jit[0], (m, 1)) * np.array([1.2, .2, -1.2])
        col = np.clip(cs * (1. + v) + .15 * v + warm, 0, 1)
        # geometry: a gently bent 5-point arc centred on the point
        length = hw * aspect * rng.uniform(.6, 1.35, m)
        head = theta[jy, jx].astype(np.float64) + rng.normal(0, .16, m)
        bend = rng.normal(0, curve, m)
        steps = np.linspace(-.5, .5, 4)[None, :] * bend[:, None] + head[:, None]
        dl = (length / 4.)[:, None]
        px = np.concatenate([np.zeros((m, 1)), np.cumsum(np.cos(steps) * dl, 1)], 1)
        py = np.concatenate([np.zeros((m, 1)), np.cumsum(np.sin(steps) * dl, 1)], 1)
        px += (cx - px.mean(1))[:, None]
        py += (cy - py.mean(1))[:, None]
        paths = np.ascontiguousarray(np.stack([px, py], -1))
        hws = hw * rng.uniform(.6, 1.2, m)
        opas = op * rng.uniform(.75, 1., m)
        drys = dry * rng.uniform(0., 2., m)
        seeds = rng.integers(0, 2 ** 30, m).astype(np.int64)
        labc = labi[jy, jx].astype(np.int32) if use_lab else np.zeros(m, np.int32)
        _lay_strokes(canvas, labi, use_lab, paths, np.ascontiguousarray(col), hws, opas, drys, seeds, labc, float(bristle), shp)
    return canvas


# ----------------------------------------------------------------------------------------------------------- pigment
def mottle(img, amt=.02, seed=3, hue=.008, scales=(72, 26, 10.5, 4.5)):
    """isotropic pigment mottle: value blotches down to grain size plus a large warm/cool drift; clips to 0..1"""
    img = np.asarray(img, np.float32)
    h, w = img.shape[:2]
    n = fbm(h, w, scales, None, seed)
    m = fbm(h, w, (110, 40), (1, .5), seed + 7)
    return _mottle_mix(np.ascontiguousarray(img), n, m, float(amt), float(hue))


@njit(cache=True, fastmath=True, parallel=True)
def _mottle_mix(img, n, m, amt, hue):
    h, w = n.shape
    out = np.empty((h, w, 3), np.float32)
    for y in prange(h):
        for x in range(w):
            k = 1. + amt * n[y, x]
            d = hue * m[y, x]
            out[y, x, 0] = min(max(img[y, x, 0] * k + d, 0.), 1.)
            out[y, x, 1] = min(max(img[y, x, 1] * k + .1 * d, 0.), 1.)
            out[y, x, 2] = min(max(img[y, x, 2] * k - d, 0.), 1.)
    return out


@njit(cache=True, fastmath=True, parallel=True)
def _scale_clip(img, q, amt):
    h, w = q.shape
    out = np.empty((h, w, 3), np.float32)
    for y in prange(h):
        for x in range(w):
            k = 1. + amt * q[y, x]
            for c in range(3):
                out[y, x, c] = min(max(img[y, x, c] * k, 0.), 1.)
    return out


_DAB = np.array([(-1, -.8), (-.2, -1), (1, -.7), (.9, .8), (0, 1), (-1, .9)], np.float64)


def flat_dabs(img, n=90, seed=2, amt=.03, rmin=60, rmax=220):
    """large soft chisel-ended dabs that lift or sink the picture by a few percent; clips to 0..1"""
    img = np.asarray(img, np.float32)
    h, w = img.shape[:2]
    qh, qw = max(1, h // 4), max(1, w // 4)
    q = np.zeros((qh, qw), np.float32)
    r = np.random.default_rng(seed)
    for _ in range(int(n)):
        cx, cy = r.uniform(0, w), r.uniform(0, h)
        ang = r.uniform(0, math.pi)
        a = r.uniform(rmin, rmax)
        b = .4 * r.uniform(rmin, rmax)
        sa = r.uniform(.85, 1.1, 6)
        sb = r.uniform(.8, 1.1, 6)
        sig = r.uniform(1, 3)
        wt = r.normal()
        loc = _DAB * np.c_[sa * a, sb * b]
        ca, sn = math.cos(ang), math.sin(ang)
        vx = (cx + loc[:, 0] * ca - loc[:, 1] * sn) / 4.
        vy = (cy + loc[:, 0] * sn + loc[:, 1] * ca) / 4.
        pad = int(math.ceil(3 * sig)) + 2
        bx0 = int(math.floor(vx.min())) - pad
        by0 = int(math.floor(vy.min())) - pad
        bx1 = int(math.ceil(vx.max())) + pad + 1
        by1 = int(math.ceil(vy.max())) + pad + 1
        X0, Y0, X1, Y1 = max(0, bx0), max(0, by0), min(qw, bx1), min(qh, by1)
        if X1 <= X0 or Y1 <= Y0:
            continue
        patch = np.zeros((by1 - by0, bx1 - bx0), np.float32)
        pts = np.c_[vx.astype(np.int32) - bx0, vy.astype(np.int32) - by0].astype(np.int32)
        cv2.fillConvexPoly(patch, pts, 1.0, cv2.LINE_AA)
        patch = cv2.GaussianBlur(patch, (0, 0), sig)
        q[Y0:Y1, X0:X1] += wt * patch[Y0 - by0:Y1 - by0, X0 - bx0:X1 - bx0]
    up = cv2.resize(q, (w, h), interpolation=cv2.INTER_CUBIC)
    return _scale_clip(np.ascontiguousarray(img), up, float(amt))
