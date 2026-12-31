"""fx_core: shared pieces of the effects layer.

Public: FX, put, h1, R, noise, noise_img, glow_poly, hot, ink_broken.
Private building blocks shared by fx_air / fx_fire / fx_break / bolt live here too (names start with an underscore):
the crowd size law, a numba hash, the rotation matrix, the scallop lobe and the licked ribbon used by all fire.
"""
import math
from collections import namedtuple

import numpy as np
import cv2
from numba import njit, prange

from motor import W, H, hizli
from motor.paint import rgb

f32 = np.float32
_M32 = 0xffffffff

FX = namedtuple('FX', 'rgba light')


# ------------------------------------------------------------------------------------------------------------ colours
def _col(c):
    """hex string or rgb triple -> float32 (3,)"""
    if isinstance(c, str):
        return rgb(c)
    return np.asarray(c, f32).reshape(3)


# ------------------------------------------------------------------------------------------------------------ compositing
def put(base, fx, op=1.0, light=1.0):
    """premultiplied layer (or FX) over an RGB frame; returns a new frame"""
    if isinstance(fx, FX):
        lay, li = fx.rgba, fx.light
    else:
        lay, li = fx, None
    if lay is not None:
        if li is not None and light and op == 1.0:
            out = hizli.isikli(base, lay, li, 1. if light == 1.0 else light)
            if out is not None:
                return out
        out = hizli.ustune(base, lay, 1. if np.ndim(op) == 0 and op == 1.0 else op)
    else:
        out = np.array(base, copy=True)
    if li is not None and light:
        k = light * op
        if k == 1.0:
            out += li
        else:
            out += li * k
    return out


# ------------------------------------------------------------------------------------------------------------ hashing
def h1(*k):
    """stable hash of integers -> [0, 1): FNV-1a over 32-bit words, then an xxHash32-style avalanche"""
    n = 2166136261
    for q in k:
        n = ((n ^ (int(q) & _M32)) * 16777619) & _M32
    n ^= n >> 15
    n = (n * 2246822519) & _M32
    n ^= n >> 13
    n = (n * 3266489917) & _M32
    n ^= n >> 16
    return (n & 0xffffff) / 16777216.


@njit(cache=True)
def _hmix(n, q):
    return ((n ^ (q & 0xffffffff)) * 16777619) & 0xffffffff


@njit(cache=True)
def _hfin(n):
    n ^= n >> 15
    n = (n * 2246822519) & 0xffffffff
    n ^= n >> 13
    n = (n * 3266489917) & 0xffffffff
    n ^= n >> 16
    return (n & 0xffffff) / 16777216.


@njit(cache=True)
def _h2(a, b):
    return _hfin(_hmix(_hmix(2166136261, a), b))


@njit(cache=True)
def _h3(a, b, c):
    n = 2166136261
    n = _hmix(n, a)
    n = _hmix(n, b)
    n = _hmix(n, c)
    return _hfin(n)


@njit(cache=True)
def _h4(a, b, c, d):
    n = 2166136261
    n = _hmix(n, a)
    n = _hmix(n, b)
    n = _hmix(n, c)
    n = _hmix(n, d)
    return _hfin(n)


@njit(cache=True)
def _hrows(K):
    """h1 of every row of an int64 (n, m) key table"""
    out = np.empty(K.shape[0])
    for r in range(K.shape[0]):
        n = 2166136261
        for c in range(K.shape[1]):
            n = _hmix(n, K[r, c])
        out[r] = _hfin(n)
    return out


def _hv(*cols):
    """vector h1: each argument an int or an int array (broadcast); returns float64 array"""
    arrs = [c if type(c) is np.ndarray else np.asarray(c) for c in cols]
    shape = np.broadcast_shapes(*[a.shape for a in arrs])
    K = np.empty(shape + (len(arrs),), np.int64)
    for j, a in enumerate(arrs):
        K[..., j] = a
    return _hrows(K.reshape(-1, len(arrs))).reshape(shape)


def R(*k):
    """numpy Generator seeded by the integer keys (each masked to 32 bits)"""
    return np.random.default_rng([int(q) & _M32 for q in k])


# ------------------------------------------------------------------------------------------------------------ value noise
@njit(cache=True)
def _lat(i, j, k):
    n = (374761393 * i + 668265263 * j + 1440662683 * k) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return (((n ^ (n >> 16)) & 0xffff) - 32767.5) * (1.0 / 32767.5)


@njit(cache=True)
def _nz(x, y, z):
    """3-D value noise (z already seed-shifted): quintic fades in x, y, cubic in z"""
    fi = math.floor(x)
    fj = math.floor(y)
    fk = math.floor(z)
    fx = x - fi
    fy = y - fj
    fz = z - fk
    i = np.int64(fi)
    j = np.int64(fj)
    k = np.int64(fk)
    u = fx * fx * fx * (fx * (fx * 6 - 15) + 10)
    v = fy * fy * fy * (fy * (fy * 6 - 15) + 10)
    w = (3 - 2 * fz) * fz * fz
    a = _lat(i, j, k) * (1 - u) + _lat(i + 1, j, k) * u
    b = _lat(i, j + 1, k) * (1 - u) + _lat(i + 1, j + 1, k) * u
    p0 = a + (b - a) * v
    a = _lat(i, j, k + 1) * (1 - u) + _lat(i + 1, j, k + 1) * u
    b = _lat(i, j + 1, k + 1) * (1 - u) + _lat(i + 1, j + 1, k + 1) * u
    p1 = a + (b - a) * v
    return p0 + (p1 - p0) * w


@njit(cache=True)
def _nz_flat(x, y, z, out):
    sx = 1 if x.shape[0] > 1 else 0
    sy = 1 if y.shape[0] > 1 else 0
    sz = 1 if z.shape[0] > 1 else 0
    for n in range(out.shape[0]):
        out[n] = _nz(x[n * sx], y[n * sy], z[n * sz])


@njit(cache=True, parallel=True)
def _nz_flat_par(x, y, z, out):
    sx = 1 if x.shape[0] > 1 else 0
    sy = 1 if y.shape[0] > 1 else 0
    sz = 1 if z.shape[0] > 1 else 0
    for n in prange(out.shape[0]):
        out[n] = _nz(x[n * sx], y[n * sy], z[n * sz])


_SCAL = (float, int, np.float64, np.float32, np.int64, np.int32, np.int16, np.uint8, bool, np.bool_)


def _flat(a, shape, size):
    """1-element array for a scalar, else a C-contiguous flat float64 copy broadcast to `shape`"""
    if a.size == 1:
        return np.full(1, float(a.reshape(-1)[0]))
    if a.shape != shape:
        a = np.broadcast_to(a, shape)
    return np.ascontiguousarray(a, np.float64).reshape(size)


def noise(x, y=0., z=0., seed=0):
    """smooth 3-D value noise, lattice period 1, about -1..1; scalars in -> float out, arrays broadcast"""
    if type(x) in _SCAL and type(y) in _SCAL and type(z) in _SCAL:
        return _nz(float(x), float(y), float(z) + 37.17 * seed)
    xa = np.asarray(x, np.float64)
    ya = np.asarray(y, np.float64)
    za = np.asarray(z, np.float64)
    if seed:
        za = za + 37.17 * seed
    shape = np.broadcast_shapes(xa.shape, ya.shape, za.shape)
    if shape == ():
        return _nz(float(xa), float(ya), float(za))
    size = 1
    for d in shape:
        size *= d
    out = np.empty(size)
    (_nz_flat_par if size > 16384 else _nz_flat)(_flat(xa, shape, size), _flat(ya, shape, size), _flat(za, shape, size), out)
    return out.reshape(shape)


@njit(cache=True, parallel=True)
def _fbm_grid(gh, gw, q, scale, aniso, ox, oy, zb, octs):
    out = np.zeros((gh, gw))
    sx = 1.0 / (scale * aniso)
    sy = 1.0 / scale
    for j in prange(gh):
        Y = (j * q + oy) * sy
        for i in range(gw):
            X = (i * q + ox) * sx
            px = .866 * X - .5 * Y
            py = .5 * X + .866 * Y
            acc = 0.0
            amp = 1.0
            for o in range(octs):
                acc += amp * _nz(px, py, zb + 17.3 * o)
                amp *= .5
                rx = (.707 * px - .707 * py) * 2.03 + 3.1
                ry = (.707 * px + .707 * py) * 2.03 + 1.7
                px = rx
                py = ry
            out[j, i] = acc
    return out


def noise_img(h, w, scale, z=0., seed=0, octs=3, q=4, aniso=1.0, ox=0., oy=0.):
    """fBm picture (feature size `scale` px) from a coarse noise grid, bilinear-upscaled by q"""
    h, w, q = int(h), int(w), max(1, int(q))
    gh, gw = h // q + 2, w // q + 2
    g = _fbm_grid(gh, gw, q, float(scale), float(aniso), float(ox), float(oy), float(z) + 37.17 * seed, int(octs))
    g = g.astype(f32)
    if q > 1:
        g = cv2.resize(g, (gw * q, gh * q), interpolation=cv2.INTER_LINEAR)
    return np.ascontiguousarray(g[:h, :w])


# ------------------------------------------------------------------------------------------------------------ glows
def _poly_list(polys):
    if isinstance(polys, np.ndarray) and polys.ndim == 2:
        return [polys]
    if isinstance(polys, (list, tuple)) and len(polys) and np.ndim(polys[0]) == 1:
        return [np.asarray(polys, float)]
    return [np.asarray(p, float) for p in polys]


def _mask_small(polys, h, w, q):
    """union of polygons, antialiased, at 1/q size, float32 0..1"""
    m = np.zeros((h, w), np.uint8)
    sh = 4
    for P in polys:
        if P is None or len(P) <= 2:
            continue
        pts = np.round(((np.asarray(P, np.float64) + .5) / q - .5) * (1 << sh)).astype(np.int32)   # pixel-centre aligned
        cv2.fillPoly(m, [pts.reshape(-1, 1, 2)], 255, cv2.LINE_AA, sh)
    return m.astype(f32) * (1 / 255.)


def _up3(small, w, h):
    """bilinear upscale of a small float image to (h, w); returns float32"""
    small = np.ascontiguousarray(small, f32)
    if small.shape[:2] == (h, w):
        return small
    return cv2.resize(small, (w, h), interpolation=cv2.INTER_LINEAR)


def glow_poly(polys, col, r=(8, 40), wts=(.6, .5), amt=1., h=H, w=W, q=4):
    """soft additive glow shaped like the polygons -> light (h, w, 3)"""
    q = max(1, int(q))
    hs, ws = max(1, h // q), max(1, w // q)
    m = _mask_small(_poly_list(polys), hs, ws, q)
    g = np.zeros_like(m)
    for rk, wk in zip(r, wts):
        g += wk * cv2.GaussianBlur(m, (0, 0), max(.3, rk / q))
    g3 = cv2.merge([g, g, g])
    g3 *= _col(col) * amt
    return _up3(g3, w, h)


def hot(layer, thr=.35, r=(5, 20, 64), wts=(.5, .35, .3), col=None, amt=.8, gain=1.0):
    """bloom of the bright parts of a layer (hue kept) -> light (h, w, 3)"""
    hh, ww = layer.shape[:2]
    src = layer if (layer.dtype == f32 and layer.flags.c_contiguous) else np.ascontiguousarray(layer, f32)
    sm = cv2.resize(src, (max(1, ww // 4), max(1, hh // 4)), interpolation=cv2.INTER_AREA)[..., :3]
    mx = sm.max(axis=2)
    m = np.clip((mx - thr) * (1.0 / (1.0 - thr)), 0, 1) * gain
    b = np.ascontiguousarray(sm * m[..., None])
    acc = np.zeros_like(b)
    for rk, wk in zip(r, wts):
        acc += wk * cv2.GaussianBlur(b, (0, 0), max(.3, rk / 4.))
    k = np.full(3, amt, f32) if col is None else _col(col) * amt
    acc *= k
    return _up3(acc, ww, hh)


# ------------------------------------------------------------------------------------------------------------ ink
def ink_broken(cel, P, w=1.4, col='#5a1408', seed=0, cover=.75, piece=(60, 220), taper=(.2, .35), alpha=1.0):
    """a thin broken pen line along an open polyline: tapered dashes with irregular lifted gaps"""
    from motor.ink import resample
    P = np.asarray(P, np.float64)
    if len(P) < 2:
        return cel
    Q = resample(P, 3.0)
    n = len(Q)
    if n < 4:
        return cel
    g = R(seed, 77)
    i = int(g.integers(0, 12))
    k = 0
    while n - i > 6:
        m = max(2, int(round(g.uniform(piece[0], piece[1]) / 3.0)))
        draw = g.random() < cover
        wk = w * g.uniform(.75, 1.2)
        seg = Q[i:min(n, i + m + 1)]
        if draw and len(seg) >= 3:
            cel.line(seg, wk, col, taper=taper, press=.3, seed=31 * seed + k, tremor=.2, alpha=alpha)
        i += m + int(g.integers(2, 13))
        k += 1
    return cel


# ------------------------------------------------------------------------------------------------------------ shared private blocks
def _S(u, pb=.18, pm=.34):
    """crowd size law: few big, some medium, many small"""
    if u < pb:
        return .85 + .30 * u / pb
    if u < pb + pm:
        return .45 + .25 * (u - pb) / pm
    return .16 + .20 * (u - pb - pm) / (1 - pb - pm)


@njit(cache=True)
def _Sn(u, pb, pm):
    if u < pb:
        return .85 + .30 * u / pb
    if u < pb + pm:
        return .45 + .25 * (u - pb) / pm
    return .16 + .20 * (u - pb - pm) / (1 - pb - pm)


def _Sv(u, pb=.18, pm=.34):
    u = np.asarray(u, np.float64)
    return np.where(u < pb, .85 + .30 * u / pb,
                    np.where(u < pb + pm, .45 + .25 * (u - pb) / pm, .16 + .20 * (u - pb - pm) / (1 - pb - pm)))


def _rot(a, b, c):
    """Rz(c) . Ry(b) . Rx(a), x right, y down, z toward the viewer"""
    ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)
    return np.array([[cc * cb, cc * sb * sa - sc * ca, cc * sb * ca + sc * sa],
                     [sc * cb, sc * sb * sa + cc * ca, sc * sb * ca - cc * sa],
                     [-sb, cb * sa, cb * ca]])


_SC_A = np.linspace(0, 2 * math.pi, 34, endpoint=False)


def _scallop(x, y, r, seed, rot=0., bumps=7, amp=.12):
    """one cauliflower lobe: `bumps` rounded bulges with creases, 34 points"""
    return _scallops(np.array([x], float), np.array([y], float), np.array([r], float), np.array([seed]),
                     np.array([rot], float), bumps, amp)[0]


def _scallops(x, y, r, seed, rot, bumps=7, amp=.12):
    """many scallop lobes at once (arrays of centres, radii, seeds, rotations; bumps scalar or array) -> (n, 34, 2)"""
    ph = (2 * math.pi * _hv(np.asarray(seed, np.int64), 1))[:, None]
    A = _SC_A[None, :]
    rot = np.asarray(rot, float)[:, None]
    bm = np.asarray(bumps, float)
    bm = bm[:, None] if bm.ndim else bm
    amp = np.asarray(amp, float)
    amp = amp[:, None] if amp.ndim else amp
    rr = np.asarray(r, float)[:, None] * (1 - .7 * amp + 1.25 * amp * np.abs(np.sin((A + rot) * (bm * .5) + ph)) ** .65
                                          + .06 * np.sin(2 * A + rot + 2 * ph) + .03 * np.sin(3 * A - rot))
    return np.stack([np.asarray(x, float)[:, None] + rr * _SC_COS, np.asarray(y, float)[:, None] + rr * _SC_SIN], 2)


_SC_COS = np.cos(_SC_A)[None, :]
_SC_SIN = np.sin(_SC_A)[None, :]


def _leaf(v, a=.30, p0=.6, p1=1.0):
    v = np.clip(v, 0, 1)
    return np.where(v < a, (v / a) ** p0, ((1 - v) / (1 - a)) ** p1)


def _tongue(v, belly=.28, need=1.35):
    v = np.clip(v, 0, 1)
    return (1 - v) ** (need * (.55 + .55 * v)) * (1 + .38 * np.exp(-((v - belly) / .20) ** 2)) / 1.2


# --- licked ribbon (the outline of every drawn flame) -------------------------------------------------------------
@njit(cache=True)
def _resample_n(P, step, nmin):
    m = P.shape[0]
    cum = np.zeros(m)
    for i in range(1, m):
        cum[i] = cum[i - 1] + math.hypot(P[i, 0] - P[i - 1, 0], P[i, 1] - P[i - 1, 1])
    L = cum[m - 1]
    n = max(nmin, int(L / step) + 1)
    Q = np.empty((n, 2))
    j = 0
    for k in range(n):
        s = L * k / (n - 1)
        while j < m - 2 and cum[j + 1] < s:
            j += 1
        d = cum[j + 1] - cum[j]
        f = (s - cum[j]) / d if d > 1e-12 else 0.0
        Q[k, 0] = P[j, 0] + (P[j + 1, 0] - P[j, 0]) * f
        Q[k, 1] = P[j, 1] + (P[j + 1, 1] - P[j, 1]) * f
    return Q, L


@njit(cache=True)
def _frame(Q):
    n = Q.shape[0]
    T = np.empty((n, 2))
    for i in range(n):
        a = max(0, i - 1)
        b = min(n - 1, i + 1)
        dx = Q[b, 0] - Q[a, 0]
        dy = Q[b, 1] - Q[a, 1]
        d = math.hypot(dx, dy)
        if d < 1e-12:
            T[i, 0] = 1.0
            T[i, 1] = 0.0
        else:
            T[i, 0] = dx / d
            T[i, 1] = dy / d
    return T


@njit(cache=True)
def _at(Q, T, L, s, nn, out, o):
    """path point at arc length s, offset nn along the normal (T.y, -T.x); straight past the ends"""
    n = Q.shape[0]
    if s <= 0.0:
        tx, ty = T[0, 0], T[0, 1]
        out[o, 0] = Q[0, 0] + tx * s + ty * nn
        out[o, 1] = Q[0, 1] + ty * s - tx * nn
        return
    if s >= L:
        tx, ty = T[n - 1, 0], T[n - 1, 1]
        out[o, 0] = Q[n - 1, 0] + tx * (s - L) + ty * nn
        out[o, 1] = Q[n - 1, 1] + ty * (s - L) - tx * nn
        return
    x = s / L * (n - 1)
    i = int(x)
    if i > n - 2:
        i = n - 2
    f = x - i
    px = Q[i, 0] + (Q[i + 1, 0] - Q[i, 0]) * f
    py = Q[i, 1] + (Q[i + 1, 1] - Q[i, 1]) * f
    tx = T[i, 0] + (T[i + 1, 0] - T[i, 0]) * f
    ty = T[i, 1] + (T[i + 1, 1] - T[i, 1]) * f
    d = math.hypot(tx, ty)
    if d > 1e-12:
        tx /= d
        ty /= d
    out[o, 0] = px + ty * nn
    out[o, 1] = py - tx * nn


@njit(cache=True)
def _prof(A, v):
    if v <= 0.0:
        return A[0]
    if v >= 1.0:
        return A[A.shape[0] - 1]
    x = v * (A.shape[0] - 1)
    i = int(x)
    if i >= A.shape[0] - 1:
        return A[A.shape[0] - 1]
    f = x - i
    return A[i] + (A[i + 1] - A[i]) * f


@njit(cache=True)
def _wat(ws, L, step, s):
    """edge width at arc length s from samples at 0, step, 2 step, ... and L"""
    n = ws.shape[0]
    if s <= 0.0:
        return ws[0]
    if s >= L:
        return ws[n - 1]
    i = int(s / step)
    if i > n - 2:
        i = n - 2
    s0 = i * step
    s1 = min((i + 1) * step, L)
    f = (s - s0) / (s1 - s0) if s1 > s0 else 0.0
    return ws[i] + (ws[i + 1] - ws[i]) * f


@njit(cache=True)
def _bez(p0s, p0n, c1s, c1n, c2s, c2n, p3s, p3n, t):
    m = 1 - t
    a = m * m * m
    b = 3 * m * m * t
    c = 3 * m * t * t
    d = t * t * t
    return a * p0s + b * c1s + c * c2s + d * p3s, a * p0n + b * c1n + c * c2n + d * p3n


@njit(cache=True)
def _edge(L, ws, wstep, hp, env, hscale, seed, side, shift, pitch, amp, ln, t, sfac, under, S, N):
    """one licked edge in (s, n) coordinates; returns the count written into S, N"""
    k = 0
    S[k] = 0.0
    N[k] = _wat(ws, L, wstep, 0.0)
    k += 1
    cur = 0.0
    sp = 13 * seed + 7 * side + 1
    k0 = int(math.floor((-shift - 2 * pitch) / pitch))
    k1 = int(math.ceil((L - shift + 2 * pitch) / pitch))
    for kk in range(k0, k1 + 1):
        u1 = _h3(sp, kk, 1)
        u2 = _h3(sp, kk, 2)
        u3 = _h3(sp, kk, 3)
        u4 = _h3(sp, kk, 4)
        u5 = _h3(sp, kk, 5)
        u6 = _h3(sp, kk, 6)
        z = _Sn(u1, .18, .34)
        s1 = (kk + .15 + .7 * u2) * pitch + shift
        ll = pitch * ln * (.45 + .9 * z) * (.75 + .5 * u3)
        if not (s1 > 6 and s1 - ll < L):
            continue
        a = z * (1 + .25 * math.sin(2 * math.pi * (u4 + t * (1.3 + u5))))
        v1 = min(1.0, max(0.0, s1 / L))
        A = a * amp * _prof(hp, v1) * hscale * _prof(env, v1) * sfac
        st = max(s1 - ll, cur)
        en = min(s1, L + .6 * A)
        lp = en - st
        if lp < 5 or A < .6:
            continue
        # follow the width up to the lick root
        g = (math.floor(cur / wstep) + 1) * wstep
        while g < st:
            S[k] = g
            N[k] = _wat(ws, L, wstep, g)
            k += 1
            g += wstep
        w0 = _wat(ws, L, wstep, st)
        w1 = _wat(ws, L, wstep, en)
        b = en - lp * under * (.35 + u6)
        wb = _wat(ws, L, wstep, b)
        S[k] = st
        N[k] = w0
        k += 1
        if u6 < .5:
            r1s, r1n, r2s, r2n = st + .45 * lp, w0 + .10 * A, en - .42 * lp, w1 + 1.02 * A
            f1s, f1n, f2s, f2n = en - .06 * lp, w1 + .40 * A, b - .02 * lp, wb + .30 * A
        else:
            r1s, r1n, r2s, r2n = st + .50 * lp, w0 - .06 * A, en - .30 * lp, w1 + .62 * A
            f1s, f1n, f2s, f2n = en - .16 * lp, w1 + .52 * A, b - .10 * lp, wb + .20 * A
        es, enn = b + .02 * lp, wb - .04 * A
        for q in range(1, 8):
            ss, nn = _bez(st, w0, r1s, r1n, r2s, r2n, en, w1 + A, q / 7.0)
            S[k] = ss
            N[k] = nn
            k += 1
        for q in range(1, 7):
            ss, nn = _bez(en, w1 + A, f1s, f1n, f2s, f2n, es, enn, q / 6.0)
            S[k] = ss
            N[k] = nn
            k += 1
        cur = es
    g = (math.floor(cur / wstep) + 1) * wstep
    while g < L:
        S[k] = g
        N[k] = _wat(ws, L, wstep, g)
        k += 1
        g += wstep
    S[k] = L
    N[k] = _wat(ws, L, wstep, L)
    k += 1
    return k


@njit(cache=True)
def _ribbon(P, hl, hr, env, hscale, seed, shift, pitch, amp, ln, t, sl, sr, wave, under, step):
    """closed polygon round path P (root -> tip) with licked edges; hl / hr / env sampled evenly over v = 0..1"""
    Q, L = _resample_n(P, step, 3)
    if L < 1.0:
        return np.zeros((0, 2))
    T = _frame(Q)
    wstep = 14.0                               # width samples every 14 px from the root, plus one at the tip
    nw = int(math.ceil(L / wstep)) + 1
    nl = int((L + 4 * pitch) / pitch) + 8
    cap = nw + 2 + nl * 16 + 8
    out = np.empty((2 * cap, 2))
    S = np.empty(cap)
    N = np.empty(cap)
    o = 0
    for side in range(2):
        hp = hl if side == 0 else hr
        sfac = sl if side == 0 else sr
        ws = np.empty(nw)
        for j in range(nw):
            s = min(j * wstep, L)
            v = min(1.0, max(0.0, s / L))
            nz = _nz(s / (1.4 * pitch) - shift / (1.4 * pitch), 9.1 * side, .9 * t + 37.17 * seed)
            ws[j] = max(0.0, _prof(hp, v) * hscale * (1 + wave * nz))
        k = _edge(L, ws, wstep, hp, env, hscale, seed, side, shift, pitch, amp, ln, t, sfac, under, S, N)
        if side == 0:
            for q in range(k):
                _at(Q, T, L, S[q], N[q], out, o)
                o += 1
        else:
            for q in range(k - 1, -1, -1):
                _at(Q, T, L, S[q], -N[q], out, o)
                o += 1
    return out[:o].copy()


def _lick_ribbon(P, hl, hr, hscale=1.0, seed=0, shift=0., pitch=70., amp=.8, ln=1.5, t=0., env=None, sides=(1., 1.),
                 wave=.10, under=.34, step=5.):
    """python face of the licked ribbon: hl, hr, env are profile arrays over v = 0..1 (env None = flat 1)"""
    if env is None:
        env = _ONE
    return _ribbon(np.ascontiguousarray(P, np.float64), hl, hr, env, float(hscale), int(seed), float(shift),
                   float(pitch), float(amp), float(ln), float(t), float(sides[0]), float(sides[1]), float(wave),
                   float(under), float(step))


_ONE = np.ones(2)
