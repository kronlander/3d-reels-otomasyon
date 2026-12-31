"""motor.karakter: small character-drawing helpers.

Point helpers (A, mir, cr3), edge light on premultiplied layers (rim, rimlit), pen hatching across a terminator
(edge_hatch), a hair/fur tuft (clump) and dry-brush grime (dirt).  Layers are premultiplied float32 RGBA (h, w, 4);
screen coordinates are px, x right, y down.
"""
import math
import numpy as np
import cv2
from numba import njit

from motor import hizli


# ---------------------------------------------------------------------------------------------------------- points
def A(*p):
    """the arguments as one float array: A(x, y) -> (2,), A((x, y)) -> (1, 2), A(p, q, ...) -> (n, 2)"""
    return np.array(p, float)


def mir(p, sg):
    """copy of the points with the x column multiplied by sg (mirror authored right-side points)"""
    q = np.array(p, float, copy=True)
    q[..., 0] *= sg
    return q


def cr3(P, n=8):
    """uniform Catmull-Rom through the rows of P (m, d), n samples per span plus the final point"""
    P = np.asarray(P, float)
    m = len(P)
    if m < 2:
        return P.copy()
    ext = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    t = np.arange(n) / n
    # Catmull-Rom basis rows for the four neighbours p0..p3
    b0 = .5 * (-t + 2 * t ** 2 - t ** 3)
    b1 = .5 * (2 - 5 * t ** 2 + 3 * t ** 3)
    b2 = .5 * (t + 4 * t ** 2 - 3 * t ** 3)
    b3 = .5 * (-t ** 2 + t ** 3)
    spans = [b0[:, None] * ext[i] + b1[:, None] * ext[i + 1] + b2[:, None] * ext[i + 2] + b3[:, None] * ext[i + 3]
             for i in range(m - 1)]
    return np.vstack(spans + [P[-1:]])


# ---------------------------------------------------------------------------------------------------------- edge light
def _colour(col):
    if isinstance(col, str):
        from motor.paint import rgb
        return np.asarray(rgb(col), np.float32)
    return np.asarray(col, np.float32).reshape(3)


def _crop_box(alpha, pad):
    """bbox (y0, y1, x0, x1) of alpha > 0 grown by pad, clamped; None if empty"""
    rows = np.flatnonzero(alpha.any(1))
    if not len(rows):
        return None
    cols = np.flatnonzero(alpha.any(0))
    h, w = alpha.shape
    return (max(0, rows[0] - pad), min(h, rows[-1] + 1 + pad), max(0, cols[0] - pad), min(w, cols[-1] + 1 + pad))


def rim(layer, dx, dy, col, amt=1.0, soft=.6, where=None, inplace=False):
    """coloured edge light on the side of the shape facing (-dx, -dy); premultiplied RGBA in, new layer out
    (inplace=True: into the layer itself, for a layer nobody else needs)"""
    out = layer if inplace and hizli.uygun(layer) else np.array(layer, np.float32, copy=True)
    pad = int(math.ceil(max(abs(dx), abs(dy)))) + int(math.ceil(4 * max(soft, 0.))) + 3
    return hizli.kenar(out, dx, dy, _colour(col), amt, soft, pad, where)


def rimlit(layer, dx, dy, pal, k=1., amt=1., wide=26., hot=9., where=None):
    """warm back-light from (-dx, -dy): a broad soft glow band, then a narrow hot edge"""
    g = rim(layer, dx * wide * k, dy * wide * k, pal['rim2'], .62 * amt, 7 * k, where)
    return rim(g, dx * hot * k, dy * hot * k, pal['rim'], amt, .8, where, True)


# ---------------------------------------------------------------------------------------------------------- pen work
def edge_hatch(cel, P, n, L, ang, w, col, seed=0, spread=.35, along=None):
    """a small fan of tapered pen hatches stabbing across the edge P (screen polyline)"""
    from motor.ink import resample, spl
    E = resample(np.asarray(P, float), 2.0)
    if len(E) < 2:
        return None
    n = int(n)
    if n < 1:
        return None
    r = np.random.default_rng(seed)
    where = np.clip(np.linspace(.08, .92, n) + r.normal(0, .25 / n, n), 0, 1)
    last = len(E) - 1
    for u in where:
        q = E[int(round(u * last))]
        th = ang + r.normal(0, .25 * spread)
        ln = L * r.uniform(.55, 1.15) * (1 - .45 * abs(2 * u - 1))
        d = np.array([math.cos(th), math.sin(th)])
        side = np.array([-d[1], d[0]])
        p0 = q - .18 * ln * d
        p2 = q + ln * d
        p1 = .5 * (p0 + p2) + side * (r.normal(0, .05) * ln)
        curve = spl(np.array([p0, p1, p2]), n=8)
        cel.line(curve, w * r.uniform(.75, 1.2), col, taper=(.1, .75), press=.3, seed=int(r.integers(0, 2 ** 30)))
    return None


def clump(cel, a, tip, b, pal, k, seed=0, bulge=.16, bend=0., lines=3, hi=0., hcol=None, w=2.4, fill=None, edge=None):
    """one tapered tuft of hair: filled shape, inner strands, optional sheen lens, inked sides; returns its polygon"""
    from motor.kit import spike
    S = np.asarray(spike(np.asarray(a, float), np.asarray(tip, float), np.asarray(b, float), bulge, bend), float)
    cel.fill(S, fill if fill is not None else pal['hair'])
    t_i = int(np.argmin(np.hypot(*(S - np.asarray(tip, float)).T)))
    s1 = S[:t_i + 1]                              # root a -> tip
    s2 = S[t_i:][::-1]                            # root b -> tip
    m = min(len(s1), len(s2))
    s1, s2 = s1[:m], s2[:m]
    blend = lambda u: s1 * (1 - u) + s2 * u
    r = np.random.default_rng(seed + 11)
    for i in range(int(lines)):
        u = (i + .7 + r.uniform(-.2, .2)) / (lines + .4)
        i0 = int(math.floor(m * r.uniform(0, .3)))
        i1 = int(math.floor(m * r.uniform(.6, .96)))
        seg = blend(u)[i0:i1]
        if len(seg) < 4:
            continue
        cel.line(seg, .72 * w * k, pal['hl'], taper=(.35, .6), press=.3, seed=7 * seed + i)
    if hi > 0:
        j0 = int(math.floor(.18 * m))
        j1 = int(math.floor((.18 + .55 * hi) * m))
        if len(range(m)[j0:j1]) >= 4:
            lo_, up_ = blend(.30)[j0:j1], blend(.62)[j0:j1]
            mid = .5 * (lo_ + up_)
            pinch = np.sin(np.pi * np.linspace(0, 1, len(mid)))[:, None]
            lens = np.vstack([mid + (lo_ - mid) * pinch, (mid + (up_ - mid) * pinch)[::-1]])
            cel.fill(lens, hcol if hcol is not None else pal['hi'])
    cel.line(s1, w * k, edge if edge is not None else pal['hl'], taper=(.1, .25), press=.3, seed=5 * seed + 1)
    cel.line(s2, w * k, edge if edge is not None else pal['line'], taper=(.1, .25), press=.3, seed=5 * seed + 2)
    return S


# ---------------------------------------------------------------------------------------------------------- dry-brush grime
@njit(cache=True)
def _h01(ix, iy, sd):
    v = (ix * 374761393 + iy * 668265263 + sd * 2147483647) & 0xffffffff
    v = ((v ^ (v >> 13)) * 1274126177) & 0xffffffff
    v = v ^ (v >> 16)
    return (v & 0xffffff) / 16777215.0


@njit(cache=True)
def _vnoise(x, y, sd):
    fx = math.floor(x); fy = math.floor(y)
    ix = np.int64(fx); iy = np.int64(fy)
    tx = x - fx; ty = y - fy
    tx = tx * tx * (3. - 2. * tx); ty = ty * ty * (3. - 2. * ty)
    a = _h01(ix, iy, sd); b = _h01(ix + 1, iy, sd)
    c = _h01(ix, iy + 1, sd); d = _h01(ix + 1, iy + 1, sd)
    top = a + (b - a) * tx; bot = c + (d - c) * tx
    return top + (bot - top) * ty


@njit(cache=True)
def _flat_mark(rgb, alpha, path, hw, cr, cg, cb, op, dry, gain, sd):
    """one flat-brush mark along `path` (k, 2) into straight colour `rgb` (h, w, 3) and coverage `alpha` (h, w)"""
    h, w = alpha.shape
    k = path.shape[0]
    ns = k - 1
    sx = np.empty(ns); sy = np.empty(ns); ux = np.empty(ns); uy = np.empty(ns); sl = np.empty(ns); s0 = np.empty(ns)
    tot = 0.
    for i in range(ns):
        dx = path[i + 1, 0] - path[i, 0]; dy = path[i + 1, 1] - path[i, 1]
        ln = math.sqrt(dx * dx + dy * dy)
        sx[i] = path[i, 0]; sy[i] = path[i, 1]
        if ln > 1e-9:
            ux[i] = dx / ln; uy[i] = dy / ln
        else:
            ux[i] = 0.; uy[i] = 0.
        sl[i] = ln; s0[i] = tot; tot += ln
    if tot < .5:
        tot = .5
    amp = min(1.6, .28 * hw)
    over = .07 * tot + .25 * hw + 2.
    reach = hw + amp + 2. + over
    bx0 = 1e18; bx1 = -1e18; by0 = 1e18; by1 = -1e18
    for i in range(k):
        bx0 = min(bx0, path[i, 0]); bx1 = max(bx1, path[i, 0]); by0 = min(by0, path[i, 1]); by1 = max(by1, path[i, 1])
    x0 = max(0, int(math.floor(bx0 - reach))); x1 = min(w - 1, int(math.ceil(bx1 + reach)))
    y0 = max(0, int(math.floor(by0 - reach))); y1 = min(h - 1, int(math.ceil(by1 + reach)))
    side_cell = 1. / (3. + .5 * hw)
    fa = 3. + .42 * hw; fb = 7. + .9 * hw
    la = 1. / (4. * hw + 10.); lb = 1. / (7. * hw + 14.)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            best = 1e18; along = 0.; sgn = 1.
            for i in range(ns):
                rx = x - sx[i]; ry = y - sy[i]
                t = rx * ux[i] + ry * uy[i]
                if i > 0 and t < 0.:
                    t = 0.
                if i < ns - 1 and t > sl[i]:
                    t = sl[i]
                qx = rx - t * ux[i]; qy = ry - t * uy[i]
                d2 = qx * qx + qy * qy
                if d2 < best:
                    best = d2; along = s0[i] + t
                    sgn = 1. if ux[i] * ry - uy[i] * rx >= 0. else -1.
            dist = math.sqrt(best)
            if dist > hw + amp + 1.2:
                continue
            if along < -over or along > tot + over:
                continue
            u = sgn * dist / hw
            # ragged sides, each side its own noise row
            rag = (_vnoise(along * side_cell, 0. if sgn > 0 else 5.5, sd) - .5) * amp
            cov = (hw + rag - dist) / 1.15 + .5
            if cov <= 0.:
                continue
            if cov > 1.:
                cov = 1.
            # squared ends, torn a little across the bristles
            ja = .10 * (_vnoise(u * 3.1, 2.3, sd + 7) - .5)
            jb = .10 * (_vnoise(u * 3.1, 8.9, sd + 7) - .5)
            ea = (along + (.02 + ja) * tot + .25 * hw) / 1.6 + .5
            eb = (tot - along + (.02 + jb) * tot + .25 * hw) / 1.6 + .5
            fe = min(ea, eb)
            if fe <= 0.:
                continue
            if fe > 1.:
                fe = 1.
            br = 2. * (.62 * _vnoise(u * fa, along * la, sd + 1) + .38 * _vnoise(u * fb, along * lb, sd + 2) - .5)
            sig = along / tot
            if sig < 0.:
                sig = 0.
            elif sig > 1.:
                sig = 1.
            cv = cov * fe * op
            if dry > 0.:
                fd = 5. * (.5 + .5 * br - .78 * dry * (.25 + sig)) + .5
                if fd <= 0.:
                    continue
                if fd < 1.:
                    cv *= fd
            if cv < .003:
                continue
            v = 1. + gain * br
            rgb[y, x, 0] += (cr * v - rgb[y, x, 0]) * cv
            rgb[y, x, 1] += (cg * v - rgb[y, x, 1]) * cv
            rgb[y, x, 2] += (cb * v - rgb[y, x, 2]) * cv
            alpha[y, x] += (1. - alpha[y, x]) * cv


_CORE_MARK = []
_CORE_ARGS = ['canvas', 'lab', 'use_lab', 'paths', 'cols', 'hws', 'opas', 'drys', 'seeds', 'labc', 'bristle', 'shape']


def _core_mark():
    """core's flat-brush rasteriser (the mark `repaint` paints with), if its interface is the one we know"""
    if not _CORE_MARK:
        fn = None
        try:
            import inspect
            from motor.paint import _lay_strokes
            if list(inspect.signature(_lay_strokes.py_func).parameters) == _CORE_ARGS:
                fn = _lay_strokes
        except Exception:
            fn = None
        _CORE_MARK.append(fn)
    return _CORE_MARK[0]


def _marks_core(fn, rgbs, al3, paths, c, op, seed):
    """paint with core's mark: once in colour (bristle .2) into `rgbs`, once in white without bristle into `al3`
    (h, w, 3); a mark's coverage does not depend on its colour, so the second pass accumulates exactly its alpha"""
    lab = np.zeros((1, 1), np.int32)
    labc = np.zeros(1, np.int32)
    white = np.ones((1, 3))
    cc = np.asarray(c, float).reshape(1, 3)
    hws, opas, drys = np.zeros(1), np.array([float(op)]), np.array([.72])
    sds = np.zeros(1, np.int64)
    for path, hw, i in paths:
        P = np.ascontiguousarray(path[None])
        hws[0] = hw
        sds[0] = 7919 * (seed + i) + 101
        fn(rgbs, lab, False, P, cc, hws, opas, drys, sds, labc, .2, 0)
        fn(al3, lab, False, P, white, hws, opas, drys, sds, labc, 0., 0)


def dirt(h, w, strokes, col, seed=0, op=.5):
    """dry-brush grime: strokes = [(polyline, full width px), ...] -> premultiplied float32 RGBA (h, w, 4)"""
    from motor.ink import resample
    c = _colour(col).astype(np.float64)
    out = np.zeros((int(h), int(w), 4), np.float32)
    paths = []
    for i, (P, wd) in enumerate(strokes):
        P = np.asarray(P, float)
        if len(P) < 2:
            continue
        R = resample(P, max(3., .4 * wd))
        idx = np.round(np.linspace(0, len(R) - 1, 10)).astype(int)
        # short strokes repeat samples here; the zero-length end segments give the mark its round, pressed-down
        # ends (the grit look), so the repeats are kept on purpose
        paths.append((np.ascontiguousarray(R[idx]), .5 * float(wd), i))
    if not paths:
        return out
    # work only inside the union of the strokes' boxes
    lo, hi = np.full(2, np.inf), np.full(2, -np.inf)
    for p, hw, _ in paths:                         # each mark's reach: width, ragged edge, squared-end overshoot
        ln = float(np.hypot(*np.diff(p, axis=0).T).sum())
        m = 1.3 * hw + .07 * ln + 6
        lo = np.minimum(lo, p.min(0) - m); hi = np.maximum(hi, p.max(0) + m)
    x0, y0 = max(0, int(math.floor(lo[0]))), max(0, int(math.floor(lo[1])))
    x1, y1 = min(int(w), int(math.ceil(hi[0])) + 1), min(int(h), int(math.ceil(hi[1])) + 1)
    if x1 <= x0 or y1 <= y0:
        return out
    off = np.array([x0, y0], float)
    shifted = [(p - off, hw, i) for p, hw, i in paths]
    fn = _core_mark()
    if fn is not None:
        rgbs = np.empty((y1 - y0, x1 - x0, 3), np.float32)
        rgbs[:] = c
        al3 = np.zeros((y1 - y0, x1 - x0, 3), np.float32)
        _marks_core(fn, rgbs, al3, shifted, c, op, seed)
        al = al3[..., 0]
    else:
        rgbs = np.empty((y1 - y0, x1 - x0, 3), np.float64)
        rgbs[:] = c
        al = np.zeros((y1 - y0, x1 - x0), np.float64)
        for path, hw, i in shifted:
            _flat_mark(rgbs, al, path, hw, c[0], c[1], c[2], float(op), .72, .2, 7919 * (seed + i) + 101)
    out[y0:y1, x0:x1, :3] = rgbs * al[..., None]
    out[y0:y1, x0:x1, 3] = al
    return out
