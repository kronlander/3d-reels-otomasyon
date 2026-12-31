"""motor.ink: curves and the cel inker.

Cel = a supersampled pycairo surface addressed in screen pixels; flat fills, clips, gradients and hand-inked ribbons;
read back as premultiplied float32 RGBA.  Curves: centripetal Catmull-Rom (spl), arc-length resampling, 1-D value noise."""
import math
from collections import deque
from itertools import starmap

import numpy as np
import cairo
from numba import njit, prange

from . import W, H
from .paint import rgb

_bitir = deque(maxlen=0).extend                                  # runs an iterator to its end


# ----------------------------------------------------------------------------------------------------------- curves
@njit(cache=True)
def _resample(P, step):
    m0 = P.shape[0]
    Q = np.empty_like(P)
    m = 0
    for i in range(m0):
        if m == 0 or math.hypot(P[i, 0] - Q[m - 1, 0], P[i, 1] - Q[m - 1, 1]) > 1e-6:
            Q[m, 0] = P[i, 0]
            Q[m, 1] = P[i, 1]
            m += 1
    if m < 2:
        return Q[:m].copy()
    cum = np.zeros(m)
    for i in range(1, m):
        cum[i] = cum[i - 1] + math.hypot(Q[i, 0] - Q[i - 1, 0], Q[i, 1] - Q[i - 1, 1])
    total = cum[m - 1]
    n = max(3, int(total / step) + 1)
    out = np.empty((n, 2))
    d = total / (n - 1)
    j = 0
    for k in range(n):
        sk = k * d
        while j < m - 2 and cum[j + 1] < sk:
            j += 1
        seg = cum[j + 1] - cum[j]
        f = (sk - cum[j]) / seg if seg > 0. else 0.
        if f > 1.:
            f = 1.
        out[k, 0] = Q[j, 0] + (Q[j + 1, 0] - Q[j, 0]) * f
        out[k, 1] = Q[j, 1] + (Q[j + 1, 1] - Q[j, 1]) * f
    out[n - 1, 0] = Q[m - 1, 0]
    out[n - 1, 1] = Q[m - 1, 1]
    return out


def resample(P, step=2.0):
    """evenly spaced points along polyline P (first and last kept); spacing = length / (n - 1), a little over step"""
    P = np.ascontiguousarray(np.asarray(P, np.float64).reshape(-1, 2))
    return _resample(P, float(step))


def noise1(n, scale, r):
    """n samples of smooth 1-D value noise (lattice of normals from generator r, smoothstep joins), feature ~scale"""
    n = int(n)
    m = max(4, int(n / max(scale, 1)) + 4)
    lat = r.standard_normal(m)
    if n <= 0:
        return np.zeros(0)
    x = np.linspace(1., m - 2., n)
    i = np.minimum(np.floor(x).astype(np.int64), m - 2)
    f = x - i
    s = f * f * (3. - 2. * f)
    return lat[i] * (1. - s) + lat[i + 1] * s


def _spans(Q, n):
    """centripetal Catmull-Rom spans through Q[1..-2] (Q holds one neighbour on each side); n samples per span,
    span end points excluded"""
    p0, p1, p2, p3 = Q[:-3], Q[1:-2], Q[2:-1], Q[3:]
    def kd(a, b):
        return np.sqrt(np.maximum(np.hypot(b[:, 0] - a[:, 0], b[:, 1] - a[:, 1]), 1e-4))[:, None]
    d1, d2, d3 = kd(p0, p1), kd(p1, p2), kd(p2, p3)
    m1 = (p2 - p1) + d2 * ((p1 - p0) / d1 - (p2 - p0) / (d1 + d2))
    m2 = (p2 - p1) + d2 * ((p3 - p2) / d3 - (p3 - p1) / (d2 + d3))
    t = (np.arange(n) / float(n))[None, :, None]
    t2, t3 = t * t, t * t * t
    a = 2 * t3 - 3 * t2 + 1
    b = t3 - 2 * t2 + t
    c = -2 * t3 + 3 * t2
    d = t3 - t2
    pts = a * p1[:, None] + b * m1[:, None] + c * p2[:, None] + d * m2[:, None]
    return pts.reshape(-1, 2)


def _open_piece(P, n):
    """open spline through P with mirrored phantom ends, its last point left out"""
    if len(P) == 2:
        return np.linspace(P[0], P[1], max(2, n))[:-1]
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    return _spans(Q, n)


def spl(P, closed=False, corners=(), n=10):
    """smooth curve through the points P: centripetal Catmull-Rom; corners = indices where the tangent breaks"""
    P = np.asarray(P, np.float64).reshape(-1, 2)
    m = len(P)
    n = int(n)
    if m == 0:
        return P.copy()
    cs = sorted(set(int(c) % m for c in corners)) if corners is not None and len(corners) else []
    if not closed:
        if m < 3:
            if m == 1:
                return P.copy()
            return np.linspace(P[0], P[-1], max(2, n))
        cs = [c for c in cs if 0 < c < m - 1]
        cuts = [0] + cs + [m - 1]
        parts = [_open_piece(P[a:b + 1], n) for a, b in zip(cuts[:-1], cuts[1:])]
        parts.append(P[-1:])
        return np.vstack(parts)
    if m < 2:
        return P.copy()
    if not cs:
        Q = np.vstack([P[-1:], P, P[:2]])
        return _spans(Q, n)
    parts = []
    for i, a in enumerate(cs):
        b = cs[i + 1] if i + 1 < len(cs) else cs[0] + m
        idx = np.arange(a, b + 1) % m
        parts.append(_open_piece(P[idx], n))
    return np.vstack(parts)


# ----------------------------------------------------------------------------------------------------------- read-back
@njit(cache=True, parallel=True)
def _oku2(buf, out, ox, oy, y0, y1, x0, x1):
    """_readback for ss = 2, only the cel rows y0..y1 and columns x0..x1 (cel px)"""
    k = 1. / 1020.
    n = x1 - x0
    for y in prange(y0, y1):
        a = buf[2 * y, 8 * x0:8 * x1]
        b = buf[2 * y + 1, 8 * x0:8 * x1]
        q = out[y + oy, x0 + ox:x1 + ox]
        for x in range(n):
            i = 8 * x
            q[x, 0] = np.int32(np.int32(a[i + 2]) + np.int32(a[i + 6]) + np.int32(b[i + 2]) + np.int32(b[i + 6])) * k
            q[x, 1] = np.int32(np.int32(a[i + 1]) + np.int32(a[i + 5]) + np.int32(b[i + 1]) + np.int32(b[i + 5])) * k
            q[x, 2] = np.int32(np.int32(a[i]) + np.int32(a[i + 4]) + np.int32(b[i]) + np.int32(b[i + 4])) * k
            q[x, 3] = np.int32(np.int32(a[i + 3]) + np.int32(a[i + 7]) + np.int32(b[i + 3]) + np.int32(b[i + 7])) * k


@njit(cache=True, parallel=True)
def _oku1(buf, out, ox, oy, y0, y1, x0, x1):
    """_readback for ss = 1"""
    k = 1. / 255.
    for y in prange(y0, y1):
        for x in range(x0, x1):
            c = 4 * x
            out[y + oy, x + ox, 0] = buf[y, c + 2] * k
            out[y + oy, x + ox, 1] = buf[y, c + 1] * k
            out[y + oy, x + ox, 2] = buf[y, c] * k
            out[y + oy, x + ox, 3] = buf[y, c + 3] * k


@njit(cache=True, parallel=True)
def _readback(buf, ss, hs, ws, out, ox, oy):
    """box-average the BGRA8 premultiplied ss-surface buf (Hs, stride) of an (hs, ws) cel into out (h, w, 4) RGBA float
    at offset (ox, oy)"""
    oh = out.shape[0]
    ow = out.shape[1]
    y0 = max(0, -oy)
    y1 = min(hs, oh - oy)
    x0 = max(0, -ox)
    x1 = min(ws, ow - ox)
    k = 1. / (255. * ss * ss)
    for y in prange(y0, y1):
        for x in range(x0, x1):
            b = 0
            g = 0
            r = 0
            a = 0
            for j in range(ss):
                row = y * ss + j
                for i in range(ss):
                    c = (x * ss + i) * 4
                    b += buf[row, c]
                    g += buf[row, c + 1]
                    r += buf[row, c + 2]
                    a += buf[row, c + 3]
            out[y + oy, x + ox, 0] = r * k
            out[y + oy, x + ox, 1] = g * k
            out[y + oy, x + ox, 2] = b * k
            out[y + oy, x + ox, 3] = a * k


def _colour(col):
    if isinstance(col, str):
        return [float(v) for v in rgb(col)]
    c = np.asarray(col, np.float64).ravel()
    return [float(c[0]), float(c[1]), float(c[2])]


def _polys(pts):
    """pts -> list of (k, 2) float arrays: one polyline, or a list/tuple (or 3-D array) of polylines"""
    if isinstance(pts, np.ndarray):
        if pts.ndim == 3:
            return [np.asarray(p, np.float64) for p in pts]
        return [np.asarray(pts, np.float64).reshape(-1, 2)]
    if isinstance(pts, (list, tuple)) and len(pts) and np.ndim(pts[0]) == 2:
        return [np.asarray(p, np.float64).reshape(-1, 2) for p in pts]
    return [np.asarray(pts, np.float64).reshape(-1, 2)]


@njit(cache=True)
def _noise_at(lat, n, i):
    """sample i of n of the smooth 1-D value noise over lattice lat (same layout as noise1)"""
    m = lat.shape[0]
    x = 1. + i * (m - 3.) / (n - 1) if n > 1 else 1.
    k = int(math.floor(x))
    if k > m - 2:
        k = m - 2
    f = x - k
    s = f * f * (3. - 2. * f)
    return lat[k] * (1. - s) + lat[k + 1] * s


@njit(cache=True)
def _ribbon(R, closed, w, tap0, tap1, tmin, press, lat_p, tremor, lat_t, wm):
    """left and right offset curves of the inked line along the resampled centreline R"""
    n = R.shape[0]
    left = np.empty((n, 2))
    right = np.empty((n, 2))
    for i in range(n):
        if i == 0:
            tx = R[1, 0] - R[0, 0]
            ty = R[1, 1] - R[0, 1]
        elif i == n - 1:
            tx = R[n - 1, 0] - R[n - 2, 0]
            ty = R[n - 1, 1] - R[n - 2, 1]
        else:
            tx = R[i + 1, 0] - R[i - 1, 0]
            ty = R[i + 1, 1] - R[i - 1, 1]
        ln = math.hypot(tx, ty)
        if ln < 1e-9:
            ln = 1e-9
        nx = -ty / ln
        ny = tx / ln
        t = i / (n - 1.)
        prof = 1.
        if not closed:
            if tap0 > 0.:
                prof *= tmin + (1. - tmin) * min(max(t / tap0, 0.), 1.) ** .7
            if tap1 > 0.:
                prof *= tmin + (1. - tmin) * min(max((1. - t) / tap1, 0.), 1.) ** .7
        pn = _noise_at(lat_p, n, i)
        prof *= 1. + .6 * press * min(max(pn, -1.6), 1.6)
        prof *= wm[i]
        off = .5 * tremor * _noise_at(lat_t, n, i)
        cx = R[i, 0] + nx * off
        cy = R[i, 1] + ny * off
        hw = max(.22, .5 * w * prof)
        left[i, 0] = cx + nx * hw
        left[i, 1] = cy + ny * hw
        right[i, 0] = cx - nx * hw
        right[i, 1] = cy - ny * hw
    return left, right


class _Ctx(cairo.Context):
    """cairo.Context that remembers which part of the surface has been drawn on (kutu: device px x0, y0, x1, y1), so that Cel.layer()
    reads back only that part.  Whatever it cannot measure cheaply counts as the whole surface."""

    def _basla(self, w, h):
        self.en, self.boy = w, h
        self.kutu = [w, h, 0, 0]
        self.taban = self.get_matrix()
        self.grup = False
        return self

    def _kat(self, x0, y0, x1, y1):
        if x1 <= x0 and y1 <= y0:
            return
        m = self.get_matrix()
        if m == self.taban:
            xx, yy = m.xx, m.yy
            a, b, c, d = x0 * xx + m.x0, y0 * yy + m.y0, x1 * xx + m.x0, y1 * yy + m.y0
        else:
            q = [self.user_to_device(x, y) for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1))]
            a, b = min(p[0] for p in q), min(p[1] for p in q)
            c, d = max(p[0] for p in q), max(p[1] for p in q)
        k = self.kutu
        if a - 2 < k[0]: k[0] = max(0, int(a) - 2)
        if b - 2 < k[1]: k[1] = max(0, int(b) - 2)
        if c + 2 > k[2]: k[2] = min(self.en, int(c) + 3)
        if d + 2 > k[3]: k[3] = min(self.boy, int(d) + 3)

    def _hepsi(self):
        self.kutu = [0, 0, self.en, self.boy]

    def fill(self):
        self._kat(*self.path_extents())
        cairo.Context.fill(self)

    def fill_preserve(self):
        self._kat(*self.path_extents())
        cairo.Context.fill_preserve(self)

    def stroke(self):
        self._kat(*self.stroke_extents())
        cairo.Context.stroke(self)

    def stroke_preserve(self):
        self._kat(*self.stroke_extents())
        cairo.Context.stroke_preserve(self)

    def pop_group_to_source(self):                                 # what the group holds was measured while it was drawn
        cairo.Context.pop_group_to_source(self)
        self.grup = True

    def set_source(self, *a):
        self.grup = False
        cairo.Context.set_source(self, *a)

    def set_source_surface(self, *a):
        self.grup = False
        cairo.Context.set_source_surface(self, *a)

    def set_source_rgb(self, *a):
        self.grup = False
        cairo.Context.set_source_rgb(self, *a)

    def set_source_rgba(self, *a):
        self.grup = False
        cairo.Context.set_source_rgba(self, *a)

    def paint(self):
        if not self.grup: self._hepsi()
        cairo.Context.paint(self)

    def paint_with_alpha(self, a):
        if not self.grup: self._hepsi()
        cairo.Context.paint_with_alpha(self, a)

    def _tam(ad):
        f = getattr(cairo.Context, ad)

        def g(self, *a, **k):
            self._hepsi()
            return f(self, *a, **k)
        return g
    for _ad in ('mask', 'mask_surface', 'show_text', 'show_glyphs', 'show_text_glyphs', 'copy_page', 'show_page'):
        if hasattr(cairo.Context, _ad): locals()[_ad] = _tam(_ad)
    del _ad


class Cel:
    """Transparent drawing surface over the screen rectangle [ox, ox + w) x [oy, oy + h), supersampled ss times.
    ctx is a real cairo.Context in screen-pixel user space."""

    def __init__(self, w=W, h=H, ox=0, oy=0, ss=2):
        self.w, self.h, self.ox, self.oy = int(w), int(h), int(ox), int(oy)
        self.ss = ss
        k = int(round(ss))
        self._k = max(1, k)
        self.surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, max(1, self.w * self._k), max(1, self.h * self._k))
        self.ctx = _Ctx(self.surf)
        self.ctx.scale(self._k, self._k)
        self.ctx.translate(-self.ox, -self.oy)
        self.ctx._basla(max(1, self.w * self._k), max(1, self.h * self._k))
        self.ctx.set_antialias(cairo.ANTIALIAS_BEST)
        self.ctx.set_operator(cairo.OPERATOR_OVER)
        self.ctx.set_fill_rule(cairo.FILL_RULE_WINDING)

    # ---- paths
    def _path(self, pts):
        cx = self.ctx
        cx.new_path()
        mv, ln = cx.move_to, cx.line_to
        for p in _polys(pts):
            if len(p) < 2:
                continue
            q = p.tolist()
            mv(*q[0])
            _bitir(starmap(ln, q[1:]))
            cx.close_path()
        return self

    # ---- drawing
    def fill(self, pts, col, alpha=1.0, evenodd=False):
        cx = self.ctx
        cx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD if evenodd else cairo.FILL_RULE_WINDING)
        self._path(pts)
        r, g, b = _colour(col)
        cx.set_source_rgba(r, g, b, float(alpha))
        cx.fill()
        return self

    def clip(self, pts):
        self.ctx.save()
        self._path(pts)
        self.ctx.clip()
        return self

    def unclip(self):
        self.ctx.restore()
        return self

    def shade(self, pts, col, within=None, alpha=1.0):
        if within is not None:
            self.clip(within)
        self.fill(pts, col, alpha)
        if within is not None:
            self.unclip()
        return self

    def grad(self, pts, p0, p1, stops):
        g = cairo.LinearGradient(float(p0[0]), float(p0[1]), float(p1[0]), float(p1[1]))
        for st in stops:
            t, c = st[0], st[1]
            a = st[2] if len(st) > 2 else 1.0
            r, gg, b = _colour(c)
            g.add_color_stop_rgba(float(t), r, gg, b, float(a))
        self._path(pts)
        self.ctx.set_source(g)
        self.ctx.fill()
        return self

    def group(self):
        self.ctx.push_group()
        return self

    def ungroup(self, alpha=1.0, within=None):
        self.ctx.pop_group_to_source()
        self.ctx.paint_with_alpha(float(alpha))
        return self

    def line(self, P, w=2.4, col='#2b1d1c', taper=(.25, .25), press=.22, seed=0, tremor=.3, alpha=1.0, closed=False,
             wfun=None, tmin=.12):
        """hand-inked line along P (screen px) as one filled ribbon polygon; w = full width in px"""
        R = _resample(np.ascontiguousarray(np.asarray(P, np.float64).reshape(-1, 2)), 1.6)
        n = len(R)
        if n < 3:
            return self
        if closed and math.hypot(R[0, 0] - R[-1, 0], R[0, 1] - R[-1, 1]) > 1e-3:
            R = np.vstack([R, R[:1]])
            n += 1
        rng = np.random.default_rng(abs(int(seed)))
        lat_p = rng.standard_normal(max(4, int(n / 26) + 4))           # pressure lattice first, then tremor (noise1)
        lat_t = rng.standard_normal(max(4, int(n / 22) + 4))
        wm = np.asarray(wfun(np.linspace(0., 1., n)), np.float64) * np.ones(n) if wfun is not None else np.ones(n)
        left, right = _ribbon(R, bool(closed), float(w), float(taper[0]), float(taper[1]), float(tmin), float(press), lat_p,
                              float(tremor), lat_t, np.ascontiguousarray(wm))
        r, g, b = _colour(col)
        cx = self.ctx
        if closed:
            cx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
            self._path([left, right])
        else:
            cx.set_fill_rule(cairo.FILL_RULE_WINDING)
            self._path(np.vstack([left, right[::-1]]))
        cx.set_source_rgba(r, g, b, float(alpha))
        cx.fill()
        return self

    # ---- read-back
    def _buf(self):
        self.surf.flush()
        hs = self.surf.get_height()
        st = self.surf.get_stride()
        return np.frombuffer(self.surf.get_data(), np.uint8).reshape(hs, st)

    def rgba(self):
        return self._oku(np.zeros((self.h, self.w, 4), np.float32), 0, 0)

    def layer(self, h=H, w=W):
        return self._oku(np.zeros((int(h), int(w), 4), np.float32), self.ox, self.oy)

    def _oku(self, out, ox, oy):
        """only what has been drawn on is read; the rest of out is already 0"""
        k, b = self._k, self.ctx.kutu
        if k > 2:
            _readback(self._buf(), k, self.h, self.w, out, ox, oy)
            return out
        y0, y1 = max(b[1] // k, -oy, 0), min((b[3] + k - 1) // k, self.h, out.shape[0] - oy)
        x0, x1 = max(b[0] // k, -ox, 0), min((b[2] + k - 1) // k, self.w, out.shape[1] - ox)
        if y1 > y0 and x1 > x0:
            (_oku2 if k == 2 else _oku1)(self._buf(), out, ox, oy, y0, y1, x0, x1)
        return out


def over_roi(base, src, ox, oy, opacity=1.0):
    """premultiplied RGBA patch src over RGB base with its top-left at (ox, oy); in place, returns base"""
    ox, oy = int(ox), int(oy)
    sh, sw = src.shape[:2]
    bh, bw = base.shape[:2]
    x0, y0 = max(0, ox), max(0, oy)
    x1, y1 = min(bw, ox + sw), min(bh, oy + sh)
    if x1 <= x0 or y1 <= y0:
        return base
    s = src[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
    a = s[..., 3:4] * opacity
    b = base[y0:y1, x0:x1]
    b *= (1 - a)
    b += s[..., :3] * opacity
    return base


def _warm():
    """load the compiled helpers once at import (numba cache), so the first drawn line pays no load cost"""
    R = _resample(np.array([[0., 0.], [4., 0.], [8., 1.]]), 1.6)
    _ribbon(R, False, 2., .2, .2, .12, .2, np.zeros(4), .3, np.zeros(4), np.ones(len(R)))


_warm()
