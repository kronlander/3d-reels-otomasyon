"""motor.kit: drawing helpers on top of the core: pen outlines split at corners, masks and their contours, rim light and
gradient (para) passes on layers, hair spikes, camera shake, zoom blur."""
import math
import numpy as np
import cv2
from numba import njit, prange

from . import W, H
from .paint import rgb, ramp
from .ink import Cel, resample
from .comp import blur, _cv


# ----------------------------------------------------------------------------------------------------------- pen outline
def _corner_points(R):
    """indices of sharp turns along the 2 px polyline R (one per run of strongly turning 8 px windows)"""
    n = len(R)
    if n < 7:
        return []
    d = np.diff(R, axis=0)
    ang = np.unwrap(np.arctan2(d[:, 1], d[:, 0]))
    turn = np.abs(ang[4:] - ang[:-4])
    hot = turn > .85
    out = []
    i = 0
    while i < len(hot):
        if hot[i]:
            j = i
            while j < len(hot) and hot[j]:
                j += 1
            k = i + int(np.argmax(turn[i:j]))
            c = k + 3
            if 3 <= c <= n - 4:
                out.append(c)
            i = j
        else:
            i += 1
    return out


def outline(cel, P, w=3.0, col='#17131a', seed=0, closed=True, press=.35, corners=(), breaks=0, tremor=.25, gaps=None):
    """ink a contour like a pen: split at sharp corners, every piece a separately tapered line"""
    R = resample(P, 2.0)
    if closed and len(R) > 1:
        R = np.vstack([R, R[:1]])                      # opened at its first point (also a piece boundary)
    n = len(R)
    if n < 2:
        return cel
    cuts = [0] + _corner_points(R) + [n - 1]
    gl = []
    if breaks:
        r = np.random.default_rng(abs(int(seed)) + 5)
        for _ in range(int(breaks)):
            s = r.uniform(.05, .9)
            gl.append((s, s + r.uniform(.008, .022)))
    if gaps:
        gl += [(float(a), float(b)) for a, b in gaps]
    gl = sorted((int(round(a * (n - 1))), int(round(b * (n - 1)))) for a, b in gl)
    k = 0
    for a, b in zip(cuts[:-1], cuts[1:]):
        spans = [(a, b)]
        for g0, g1 in gl:
            nxt = []
            for s0, s1 in spans:
                if g0 > s0 + 4 and g1 < s1 - 4 and g1 > g0:
                    nxt += [(s0, g0), (g1, s1)]
                else:
                    nxt.append((s0, s1))
            spans = nxt
        for s0, s1 in spans:
            if s1 - s0 + 1 >= 4:
                cel.line(R[s0:s1 + 1], w, col, taper=(.16, .16), press=press, seed=seed * 31 + k, tremor=tremor, tmin=.32)
            k += 1
    return cel


# ----------------------------------------------------------------------------------------------------------- masks
def mask_of(P, h=H, w=W, ss=2):
    """anti-aliased coverage (0..1, float32 (h, w)) of polygon(s) P, winding fill"""
    C = Cel(w, h, ss=ss)
    C.fill(P, '#ffffff')
    return np.ascontiguousarray(C.rgba()[..., 3])


_HANN9 = np.hanning(9) / np.hanning(9).sum()


def contours(mask, eps=1.0, min_len=24):
    """smoothed boundary polylines (outer and holes) of a float mask thresholded at .5"""
    b = (np.asarray(mask) >= .5).view(np.uint8)                    # = 8-bit value > 127
    found = cv2.findContours(b, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    cs = found[-2]
    out = []
    for c in cs:
        c = c.reshape(-1, 2).astype(np.float64)
        if len(c) < min_len:
            continue
        ext = np.vstack([c[-4:], c, c[:4]])
        sm = np.empty_like(c)
        sm[:, 0] = np.convolve(ext[:, 0], _HANN9, 'valid')
        sm[:, 1] = np.convolve(ext[:, 1], _HANN9, 'valid')
        out.append(sm)
    return out


# ----------------------------------------------------------------------------------------------------------- light on layers
def shifted(a, dx, dy):
    """translate by (dx, dy) px (bilinear), zeros enter at the borders"""
    a = np.asarray(a)
    if a.dtype != np.float32 and a.dtype != np.float64:
        a = a.astype(np.float32)
    h, w = a.shape[:2]
    M = np.float64([[1, 0, dx], [0, 1, dy]])
    return _cv(a, lambda z: cv2.warpAffine(z, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0))


def rim(layer, dx, dy, col, amt=1.0, soft=.6, where=None):
    """hard rim light on a premultiplied layer: the band of the shape not covered by itself moved by (dx, dy)"""
    layer = np.ascontiguousarray(layer, dtype=np.float32)
    a = np.ascontiguousarray(layer[..., 3])
    m = a - shifted(a, dx, dy)
    np.clip(m, 0, 1, out=m)
    if soft > 0:
        m = blur(m, soft)
    wh = np.ones((1, 1), np.float32) if where is None else np.ascontiguousarray(np.broadcast_to(where, a.shape), np.float32)
    out = np.empty_like(layer)
    _rim_mix(layer, m, wh, where is not None, soft > 0, rgb(col).astype(np.float64), float(amt), out)
    return out


@njit(cache=True, parallel=True)
def _rim_mix(layer, m, wh, use_w, cut, col, amt, out):
    h, w = m.shape
    for y in prange(h):
        for x in range(w):
            a = layer[y, x, 3]
            b = m[y, x]
            if cut and a <= .02:
                b = 0.
            if use_w:
                b *= wh[y, x]
            k = 1. - amt * b
            g = b * a * amt
            for c in range(3):
                out[y, x, c] = layer[y, x, c] * k + col[c] * g
            out[y, x, 3] = a


def para(layer, p0, p1, stops, mode='mul', amt=1.0):
    """linear colour gradient p0 -> p1 laid over a premultiplied layer (mul / screen / over)"""
    h, w = layer.shape[:2]
    p0 = np.asarray(p0, np.float64)
    p1 = np.asarray(p1, np.float64)
    d = p1 - p0
    L2 = max(float(d @ d), 1e-12)
    tx = ((np.arange(w, dtype=np.float32) - np.float32(p0[0])) * np.float32(d[0] / L2))
    ty = ((np.arange(h, dtype=np.float32) - np.float32(p0[1])) * np.float32(d[1] / L2))
    t = np.clip(ty[:, None] + tx[None, :], 0, 1)
    g = ramp(t, stops)
    c = layer[..., :3]
    a = layer[..., 3:4]
    if mode == 'mul':
        nw = c * g
    elif mode == 'screen':
        nw = a - (a - c) * (1 - g)
    else:
        nw = g * a
    out = np.array(layer, np.float32, copy=True)
    out[..., :3] = c + (nw - c) * amt
    return out


# ----------------------------------------------------------------------------------------------------------- shapes, motion
_BERN = {}


def _bernstein(n):
    if n not in _BERN:
        t = np.linspace(0, 1, n)
        mt = 1 - t
        _BERN[n] = np.stack([mt ** 3, 3 * mt * mt * t, 3 * mt * t * t, t ** 3], 1)
    return _BERN[n]


def spike(a, tip, b, bulge=.18, bend=0., n=12):
    """hair tuft polygon root a -> tip -> root b; two cubic Bezier sides bellied by bulge, flicked by bend"""
    ax_, ay_ = float(a[0]), float(a[1])
    tx, ty = float(tip[0]), float(tip[1])
    bx_, by_ = float(b[0]), float(b[1])
    mx, my = (ax_ + bx_) / 2, (ay_ + by_) / 2
    vx, vy = tx - mx, ty - my
    L = math.hypot(vx, vy)
    nx, ny = (-vy / L, vx / L) if L > 1e-12 else (0., 0.)
    sg = 1. if (ax_ - mx) * nx + (ay_ - my) * ny > 0 else -1.
    B = _bernstein(int(n))

    def ctrl(px, py, s):
        k1 = L * (s * bulge + .6 * bend)
        k2 = L * (.35 * s * bulge + bend)
        return np.array([(px, py),
                         (px + .38 * vx + nx * k1, py + .38 * vy + ny * k1),
                         (px + .74 * (tx - px) + nx * k2, py + .74 * (ty - py) + ny * k2),
                         (tx, ty)])
    A = B @ ctrl(ax_, ay_, sg)
    C = B @ ctrl(bx_, by_, -sg)
    return np.concatenate([A, C[-2::-1]])


def shake(f, amp, seed=0, decay=None, t0=0):
    """camera shake offset (px): a new random offset every frame, optionally decaying after t0"""
    r = np.random.default_rng(abs(int(seed) * 977 + int(f)))
    v = r.standard_normal(2) * amp
    if decay is None:
        k = 1.
    elif f < t0:
        k = 0.
    else:
        k = math.exp(-max(0., f - t0) / decay)
    return v * k


def zoomblur(img, cx, cy, amt=.08, n=13):
    """radial zoom blur: mean of n copies scaled about (cx, cy) by 1 .. 1 + amt"""
    src = np.ascontiguousarray(np.asarray(img, np.float32))
    h, w = src.shape[:2]
    acc = np.zeros(src.shape, np.float32)
    for t in np.linspace(0, 1, int(n)):
        s = 1 + amt * t
        M = np.float64([[s, 0, (1 - s) * cx], [0, s, (1 - s) * cy]])
        acc += _cv(src, lambda z: cv2.warpAffine(z, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101))
    acc *= np.float32(1. / int(n))
    return acc
