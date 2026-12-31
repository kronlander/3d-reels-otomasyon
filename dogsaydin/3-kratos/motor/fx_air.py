"""fx_air: things that float in the air: tumbling ash flakes, ground mist, glinting motes, snow in four depths.

Public: ASHF, _tumble, ash, mist, motes, snow.
"""
import math

import numpy as np
import cv2
from numba import njit

from motor import W, H, hizli
from motor.paint import rgb
from motor.ink import Cel
from motor.fx_core import FX, h1, noise, _hv, _rot, _col, _nz, _up3
from numba import prange

f32 = np.float32

# unit ragged ash flake (8 points)
ASHF = np.array([[-.9, -.1], [-.5, -.5], [.1, -.35], [.6, -.6], [.95, 0.], [.4, .25], [.2, .6], [-.4, .35]], np.float64)
ASHPAL = dict(lit='#b7adab', mid='#6f6668', dark='#38333a', ink='#1e1a20')


def _tumble(shape, x, y, s, rx, ry, rz, bend=.0):
    """a flat unit shape tumbling in 3-D, curled by `bend`, seen in perspective -> (polygon (n, 2), facing nz)"""
    P = shape if (type(shape) is np.ndarray and shape.dtype == np.float64) else np.asarray(shape, np.float64)
    out = np.empty((P.shape[0], 2))
    nz = _tumble_nb(P, float(x), float(y), float(s), float(rx), float(ry), float(rz), float(bend), out)
    return out, nz


@njit(cache=True)
def _tumble_nb(P, x, y, s, a, b, c, bend, out):
    ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)
    m00, m01, m02 = cc * cb, cc * sb * sa - sc * ca, cc * sb * ca + sc * sa
    m10, m11, m12 = sc * cb, sc * sb * sa + cc * ca, sc * sb * ca - cc * sa
    m20, m21, m22 = -sb, cb * sa, cb * ca
    for i in range(P.shape[0]):
        px = P[i, 0]
        py = P[i, 1]
        pz = bend * (px * px - .3)
        X = m00 * px + m01 * py + m02 * pz
        Y = m10 * px + m11 * py + m12 * pz
        Z = m20 * px + m21 * py + m22 * pz
        k = s / (1 - .18 * Z)
        out[i, 0] = x + X * k
        out[i, 1] = y + Y * k
    return m22


# ------------------------------------------------------------------------------------------------------------ splats
@njit(cache=True)
def _splat(buf, xs, ys, amp, den, rad, margin):
    """add amp * exp(-d^2 / den) around each (x, y) (buffer px) within radius rad; skip near the border"""
    h, w = buf.shape
    for n in range(xs.shape[0]):
        x = xs[n]
        y = ys[n]
        r = rad[n]
        if x < margin or y < margin or x > w - 1 - margin or y > h - 1 - margin:
            continue
        cx = int(round(x))
        cy = int(round(y))
        a = amp[n]
        d = den[n]
        for j in range(max(0, cy - r), min(h, cy + r + 1)):
            dy = j - y
            for i in range(max(0, cx - r), min(w, cx + r + 1)):
                dx = i - x
                buf[j, i] += a * math.exp(-(dx * dx + dy * dy) / d)


def _up(buf, col, amt=1.0):
    """half-res scalar light -> full-res RGB light (tinted at half res, then upscaled)"""
    b = buf.astype(f32)
    small = cv2.merge([b, b, b])
    small *= _col(col) * amt
    return _up3(small, W, H)


# ------------------------------------------------------------------------------------------------------------ ash
def ash(f, n=90, seed=0, wind=(-60., -26.), size=(2, 11), glow=.25, pal=ASHPAL, **k):
    """floating ash: a tumbling-flake field (rgba) plus small burning specks (light)"""
    near = int(k.get('near', 4))
    t = f / 24.
    x0, y0, bw, bh = -100., -100., W + 200., H + 200.
    spin, sway = 1.6, 50.
    i = np.arange(n)
    u = {q: _hv(seed, i, q) for q in (1, 2, 3, 4, 5, 6, 7, 8)}
    z = u[1]
    d = .35 + .65 * z
    s = size[0] + (size[1] - size[0]) * z ** 1.6
    isn = i >= n - near
    s = np.where(isn, size[1] * (2.0 + 1.6 * u[2]), s)
    d = np.where(isn, 1.9, d)
    x = x0 + np.mod(u[3] * bw + wind[0] * d * t + sway * d * np.sin(t * (.9 + u[4]) + i), bw)
    y = y0 + np.mod(u[5] * bh + wind[1] * d * t * (.7 + .6 * u[6]) + .4 * sway * d * np.sin(1.7 * t + 2 * i), bh)
    sr = spin * (.4 + 1.1 * u[7])
    rx = sr * t + i
    ry = .7 * sr * t + 2.2 * i
    rz = .35 * sr * t * np.where(i % 2 == 1, 1., -1.) + 1.3 * i
    bend = .35 * u[8]
    lit, mid, dark = _col(pal['lit']), _col(pal['mid']), _col(pal['dark'])

    order = np.argsort(d, kind='stable')
    far = Cel()
    nearP = []
    for q in order:
        if not (-80 <= x[q] <= W + 80 and -80 <= y[q] <= H + 80):
            continue
        P, nz = _tumble(ASHF, x[q], y[q], s[q], rx[q], ry[q], rz[q], bend[q])
        a = abs(nz)
        c = lit if (a > .55 and nz > 0) else (mid if a > .22 else dark)
        if isn[q]:
            nearP.append((P, c))
            continue
        far.fill(P, c)
        if s[q] > 9:
            m = (P[0] + P[4]) * .5
            m = m + .25 * (P[6] - m)
            far.fill(np.vstack([P[4:8], m[None]]), mid if nz > 0 else dark)
    L = far.layer()
    if nearP:
        allp = np.vstack([p for p, _ in nearP])
        pad = 24
        bx0 = int(math.floor(allp[:, 0].min())) - pad
        by0 = int(math.floor(allp[:, 1].min())) - pad
        bx1 = int(math.ceil(allp[:, 0].max())) + pad
        by1 = int(math.ceil(allp[:, 1].max())) + pad
        bx0, by0, bx1, by1 = max(bx0, 0), max(by0, 0), min(bx1, W), min(by1, H)
        if bx1 > bx0 and by1 > by0:
            C = Cel(bx1 - bx0, by1 - by0, bx0, by0)
            for P, c in nearP:
                C.fill(P, c)
            N = cv2.GaussianBlur(C.rgba(), (0, 0), 5.5)
            sub = L[by0:by1, bx0:bx1]
            hizli.kat4(sub, N, True)
    light = None
    ng = int(n * glow)
    if ng > 0:
        j = np.arange(ng)
        gx = np.mod(_hv(seed, j, 41) * (W + 200) + wind[0] * t * (.5 + _hv(seed, j, 42)), W + 200) - 100
        gy = np.mod(_hv(seed, j, 43) * (H + 200) + wind[1] * t * (.6 + _hv(seed, j, 44)), H + 200) - 100
        fl = .4 + .6 * np.abs(np.sin(5 * t + j))
        buf = np.zeros((H // 2, W // 2))
        _splat(buf, gx * .5, gy * .5, fl.astype(np.float64), np.full(ng, 2.6), np.full(ng, 4, np.int64), 4.)
        light = _up(buf, '#ff6a1e')
    return FX(L, light)


# ------------------------------------------------------------------------------------------------------------ mist
def mist(f, seed=0, y0=560., y1=1080., col='#c9d4ea', amt=.55, speed=26., bands=6, scale=340., hard=.18):
    """drifting ground mist: stacked banks with torn tops drifting left (lower banks faster)"""
    t = f / 24.
    hw, hh = W // 2, H // 2
    xs = np.arange(hw) * 2.0
    tops = []
    for b in range(bands):
        kb = b / (bands - 1) if bands > 1 else 0.
        v = speed * (.5 + kb)
        nn = (noise(xs / scale - t * v / scale, 7.7 * b, .12 * t, seed)
              + .45 * noise(2.7 * xs / scale - 2.2 * t * v / scale, 3.1 * b, .2 * t, seed)
              + .2 * noise(7 * xs / scale, b, .3 * t, seed))
        tops.append((kb, y0 + (y1 - y0) * (.8 * kb - .05) + 62 * (.5 + kb) * nn))
    lo = min(tp.min() for _, tp in tops) - 120 * hard
    j0 = int(min(hh, max(0, math.floor(lo / 2))))
    small = np.zeros((hh, hw, 4), f32)
    if j0 < hh:
        T = np.ascontiguousarray(np.stack([tp for _, tp in tops]), np.float64)
        K = np.array([kb for kb, _ in tops], np.float64)
        A = np.zeros((hh - j0, hw), f32)
        _mist_alpha(T, K, np.arange(j0, hh) * 2.0, float(hard), A)
        A *= amt
        c = _col(col)
        for ch in range(3):
            small[j0:, :, ch] = A * c[ch]
        small[j0:, :, 3] = A
    return _up3(small, W, H)


@njit(cache=True, parallel=True)
def _mist_alpha(tops, kbs, ys, hard, out):
    """union of the banks: A = 1 - prod(1 - .34 bank) per pixel"""
    nb, nx = tops.shape
    e0 = -120. * hard
    e1 = 120. * hard
    for j in prange(ys.shape[0]):
        y = ys[j]
        for i in range(nx):
            a = 0.
            for b in range(nb):
                d = y - tops[b, i]
                q = (d - e0) / (e1 - e0 + 1e-9)
                if q <= 0.:
                    continue
                if q > 1.:
                    q = 1.
                bank = q * q * (3 - 2 * q) * math.exp(-max(d, 0.) / (110. + 170. * kbs[b]))
                a = 1 - (1 - a) * (1 - .34 * bank)
            out[j, i] = a


# ------------------------------------------------------------------------------------------------------------ motes
def motes(f, n=120, seed=0, light=None, col='#fff0cf', drift=(6., -5.), size=1., amt=.8):
    """dust specks glinting in a light beam -> light (H, W, 3)"""
    t = f / 24.
    i = np.arange(n)
    z = _hv(seed, i, 1)
    nx = noise(1.3 * i, .25 * t, 0, seed)
    ny = noise(2.7 * i, .25 * t, 5, seed)
    x = np.mod(_hv(seed, i, 2) * W + drift[0] * t * (.4 + z) + 22 * nx, W)
    y = np.mod(_hv(seed, i, 3) * H + drift[1] * t * (.4 + z) + 22 * ny, H)
    r = size * (.6 + 2.6 * z ** 5)
    b = (.25 + .75 * np.abs(np.sin(t * (.8 + z) + 2.1 * i))) * (.35 + .65 * z)
    if light is not None:
        lm = np.asarray(light)
        b = b * lm[np.clip(y.astype(int), 0, lm.shape[0] - 1), np.clip(x.astype(int), 0, lm.shape[1] - 1)]
    keep = b > .02
    buf = np.zeros((H // 2, W // 2))
    rr = r[keep]
    _splat(buf, x[keep] * .5, y[keep] * .5, b[keep].astype(np.float64), .5 * rr * rr + .25,
           (3 * rr + 2).astype(np.int64), 2.)
    return _up(buf, col, amt).astype(f32)


# ------------------------------------------------------------------------------------------------------------ snow
_SN_A = np.linspace(0, 2 * math.pi, 19, endpoint=False)


def _flakes(x, y, r, rot, idx, cx=0., cy=0., k=1.0):
    """lumpy discs (19 points, y squashed .9): (m, 19, 2)"""
    A = _SN_A[None, :]
    i = idx[:, None]
    rr = (r * k)[:, None] * (1 + .10 * np.sin(3 * A + i) + .13 * np.sin(2 * A - 2 * i) + .10 * np.sin(5 * A + 3 * i))
    ang = A + rot[:, None]
    X = (x + cx * r)[:, None] + rr * np.cos(ang)
    Y = (y + cy * r)[:, None] + .9 * rr * np.sin(ang)
    return np.stack([X, Y], 2)


def _disc_kernel(rad):
    m = int(math.ceil(rad))
    yy, xx = np.mgrid[-m:m + 1, -m:m + 1]
    d = np.hypot(xx, yy)
    k = np.clip(rad + .5 - d, 0, 1) * (1 + .25 * np.clip(d / rad, 0, 1) ** 4)
    return (k / k.sum()).astype(f32)


_DISC36 = _disc_kernel(3.6)


def snow(f, n=(520, 240, 70, 12), wind=-40., fall=95., seed=0, col='#f6f8ff', shade='#b9c3dd', gust=.6, size=1., tau=None,
         near=True, op=1.):
    """snow (or ash-snow) in four depths: dust specks, small flakes, shaded clumps, big soft near flakes -> layer"""
    t = f / 24. if tau is None else float(tau)
    pad = 80.
    spec = [(n[0], .40, .9), (n[1], .75, 2.2), (n[2], 1.25, 5.2), (n[3] if near else 0, 2.3, 17.)]
    cc, cs = _col(col), _col(shade)
    lay = [None] * 4
    for L, (cnt, sp, r0) in enumerate(spec):
        cnt = int(cnt)
        if cnt <= 0:
            continue
        i = np.arange(cnt)
        u1, u2, u4, u5 = _hv(seed, L, i, 1), _hv(seed, L, i, 2), _hv(seed, L, i, 4), _hv(seed, L, i, 5)
        q = t * fall * sp * (.75 + .5 * u1) / (H + 2 * pad) + u2
        c = np.floor(q)
        y = (q - c) * (H + 2 * pad) - pad
        g = 1 + gust * np.sin(.9 * t + .002 * y + L)
        x = np.mod(_hv(seed, L, i, c.astype(np.int64), 3) * (W + 400) + wind * sp * g * t
                   + 26 * sp * np.sin(t * (1.1 + u1) + i) + 30 * sp * noise(1.7 * i, .7 * t, L, seed), W + 400) - 200
        r = r0 * size * (.6 + .8 * u4)
        rot = t * (u5 - .5) * 3 + i
        lay[L] = (i, x, y, r, rot, u1)

    out = np.zeros((H, W, 4), f32)
    # L0: dust specks into an 8-bit mask, later ones overwrite
    if lay[0] is not None:
        i, x, y, r, rot, u1 = lay[0]
        m = np.zeros((H, W), np.uint8)
        sh = 4
        ok = (x > -4) & (x < W + 4) & (y > -4) & (y < H + 4)
        for q in np.nonzero(ok)[0]:
            cv2.circle(m, (int(round(x[q] * 16)), int(round(y[q] * 16))), max(1, int(round(r[q] * 16))),
                       int(120 + 100 * u1[q]), -1, cv2.LINE_AA, sh)
        a = m.astype(f32) * (.75 / 255.)
        out = hizli.boya(a, cc)
    # L1 + L2 on one cel
    if lay[1] is not None or lay[2] is not None:
        C = Cel()
        if lay[1] is not None:
            i, x, y, r, rot, u1 = lay[1]
            ok = (x > -2 * r) & (x < W + 2 * r) & (y > -2 * r) & (y < H + 2 * r)
            if ok.any():
                for P in _flakes(x[ok], y[ok], r[ok], rot[ok], i[ok]):
                    C.fill(P, cc, .92)
        if lay[2] is not None:
            i, x, y, r, rot, u1 = lay[2]
            ok = (x > -2 * r) & (x < W + 2 * r) & (y > -2 * r) & (y < H + 2 * r)
            if ok.any():
                big = _flakes(x[ok], y[ok], r[ok], rot[ok], i[ok])
                small = _flakes(x[ok], y[ok], r[ok], rot[ok], i[ok], -.12, -.16, .8)
                for P, Q in zip(big, small):
                    C.fill(P, cs, .92)
                    C.fill(Q, cc)
        out = hizli.kat4(out, C.layer(), True)
    # L3: big near flakes, half resolution, disc defocus
    if lay[3] is not None:
        i, x, y, r, rot, u1 = lay[3]
        ok = (x > -2 * r) & (x < W + 2 * r) & (y > -2 * r) & (y < H + 2 * r)
        if ok.any():
            C = Cel(W // 2, H // 2)
            for P in _flakes(x[ok] * .5, y[ok] * .5, r[ok] * .5, rot[ok], i[ok]):
                C.fill(P, cc, .55)
            hl = cv2.filter2D(C.rgba(), -1, _DISC36, borderType=cv2.BORDER_REPLICATE)
            N = cv2.resize(hl, (W, H), interpolation=cv2.INTER_LINEAR)
            out = hizli.kat4(out, N, True)
    if op != 1.:
        out *= op
    return out
