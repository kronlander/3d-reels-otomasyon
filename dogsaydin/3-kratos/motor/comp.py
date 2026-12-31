"""motor.comp: compositing (over, screen), blurs and lens effects, the rostrum camera, easing, light shafts, and the
finish chain every frame goes through (diffusion, bloom, chromatic aberration, vignette, grade, shoulder, film grain)."""
import math
import numpy as np
import cv2
from numba import njit, prange

from . import W, H, hizli
from .paint import rgb, lum, f32

_R101 = cv2.BORDER_REFLECT_101


# ----------------------------------------------------------------------------------------------------------- compositing
@njit(cache=True, parallel=True)
def _over3(base, layer, op, out):
    h, w = base.shape[0], base.shape[1]
    for y in prange(h):
        for x in range(w):
            k = 1. - op * layer[y, x, 3]
            for c in range(3):
                out[y, x, c] = base[y, x, c] * k + op * layer[y, x, c]


def over(base, layer, op=1.0):
    """premultiplied layer over base: base (1 - op a) + op rgb (new array, unclipped)"""
    if (isinstance(base, np.ndarray) and isinstance(layer, np.ndarray) and base.ndim == 3 and base.shape[2] == 3
            and layer.ndim == 3 and layer.shape[2] == 4 and base.shape[:2] == layer.shape[:2]
            and base.dtype == np.float32 and layer.dtype == np.float32):
        out = np.empty(base.shape, np.float32)
        _over3(base, layer, float(op), out)
        return out
    return hizli.ustune(base, layer, 1. if np.ndim(op) == 0 and op == 1.0 else op)


def screen(b, s):
    """screen blend 1 - (1 - b)(1 - clip(s)); only s is clipped"""
    t = np.clip(s, 0, 1) - 1                 # -(1 - s)
    r = (b - 1) * t                          # (1 - b)(1 - s)
    if isinstance(r, np.ndarray):
        return np.subtract(1, r, out=r)
    return 1 - r


# ----------------------------------------------------------------------------------------------------------- blurs
def _cv(img, fn):
    """run an OpenCV image function on any channel count (chunks of 4) and keep the input's rank"""
    a = np.ascontiguousarray(img)
    if a.ndim == 3 and a.shape[2] > 4:
        parts = [fn(np.ascontiguousarray(a[..., i:i + 4])) for i in range(0, a.shape[2], 4)]
        parts = [p[..., None] if p.ndim == 2 else p for p in parts]
        return np.concatenate(parts, 2)
    out = fn(a)
    if a.ndim == 3 and out.ndim == 2:
        out = out[..., None]
    return out


def blur(img, s):
    """Gaussian blur, sigma s px (reflect-101); s <= .3 returns img itself; s > 12 works on a downsampled copy"""
    s = float(s)
    if s <= .3:
        return img
    if s <= 12:
        if img.ndim == 2 or (img.ndim == 3 and img.shape[2] <= 4):
            return hizli.bulanik(img, s)
        return _cv(img, lambda a: cv2.GaussianBlur(a, (0, 0), s, borderType=_R101))
    q = 2 if s < 24 else (4 if s < 60 else 8)
    h, w = img.shape[:2]
    sw, sh = max(1, w // q), max(1, h // q)

    def f(a):
        sm = cv2.resize(a, (sw, sh), interpolation=cv2.INTER_AREA)
        sm = cv2.GaussianBlur(sm, (0, 0), s / q, borderType=_R101)
        return cv2.resize(sm, (w, h), interpolation=cv2.INTER_LINEAR)
    return _cv(img, f)


def radial(cx, cy, rx, ry=None, power=2.0, h=H, w=W):
    """elliptical falloff: 1 at (cx, cy), 0 at and beyond the ellipse (rx, ry); float32 (h, w)"""
    ry = rx if ry is None else ry
    dx = ((np.arange(int(w), dtype=np.float32) - np.float32(cx)) / np.float32(rx)) ** 2
    dy = ((np.arange(int(h), dtype=np.float32) - np.float32(cy)) / np.float32(ry)) ** 2
    d = np.sqrt(dy[:, None] + dx[None, :])
    v = np.clip(1 - d, 0, 1)
    if power != 1:
        v **= np.float32(power)
    return v.astype(np.float32, copy=False)


def _shift(a, dx, dy, border, interp=cv2.INTER_LINEAR):
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    h, w = a.shape[:2]
    return cv2.warpAffine(a, M, (w, h), flags=interp, borderMode=border)


def bokeh(layer, radius=7.8, ca=1.0):
    """lens defocus: disc kernel with a slightly bright rim, then R shifted +ca px and B -ca px"""
    r = float(radius)
    c = int(math.ceil(r))
    yy, xx = np.mgrid[-c:c + 1, -c:c + 1].astype(np.float64)
    d = np.hypot(xx, yy)
    k = np.clip(r + .5 - d, 0, 1) * (1 + .25 * np.clip(d / max(r, 1e-6), 0, 1) ** 4)
    k = (k / k.sum()).astype(np.float32)
    src = np.asarray(layer, np.float32)
    out = _cv(src, lambda a: cv2.filter2D(a, -1, k, borderType=cv2.BORDER_REPLICATE))
    out = np.array(out, np.float32, copy=False)
    if ca > 0 and out.ndim == 3 and out.shape[2] >= 3:
        out[..., 0] = _shift(np.ascontiguousarray(out[..., 0]), ca, 0, cv2.BORDER_REPLICATE)
        out[..., 2] = _shift(np.ascontiguousarray(out[..., 2]), -ca, 0, cv2.BORDER_REPLICATE)
    return out


# ----------------------------------------------------------------------------------------------------------- camera
def cam2d(img, cx=W / 2, cy=H / 2, zoom=1.0, rot=0.0, w=W, h=H, interp=cv2.INTER_LINEAR, border=cv2.BORDER_REFLECT_101):
    """rostrum camera: painting point (cx, cy) lands on the frame centre, zoom > 1 magnifies, +rot turns the picture
    counter-clockwise on screen"""
    w, h = int(w), int(h)
    co, si = math.cos(rot) / zoom, math.sin(rot) / zoom
    M = np.float64([[co, -si, cx - (co * w / 2 - si * h / 2)],
                    [si, co, cy - (si * w / 2 + co * h / 2)]])
    if interp == cv2.INTER_AREA:
        interp = cv2.INTER_LINEAR
    src = np.asarray(img)
    if src.dtype != np.float32 and src.dtype != np.uint8:
        src = src.astype(np.float32)
    return _cv(src, lambda a: cv2.warpAffine(a, M, (w, h), flags=interp | cv2.WARP_INVERSE_MAP, borderMode=border))


# ----------------------------------------------------------------------------------------------------------- timing
def ease(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def lerp_keys(f, keys, e=ease):
    """eased in-between of [(frame, value), ...]"""
    if f <= keys[0][0]:
        return np.asarray(keys[0][1], float)
    for (a, va), (b, vb) in zip(keys[:-1], keys[1:]):
        if a <= f < b:
            u = e((f - a) / float(b - a))
            return np.asarray(np.asarray(va, float) * (1 - u) + np.asarray(vb, float) * u, float)
    return np.asarray(keys[-1][1], float)


# ----------------------------------------------------------------------------------------------------------- light shafts
_HANN9 = np.hanning(9) / np.hanning(9).sum()


def shaft(h, w, quad, soft_px=10, seed=0, streak=.35):
    """soft light-beam mask from quad [q0, q1, q2, q3] (q0-q1 at the source), streaked along the beam; 0..1.5"""
    h, w = int(h), int(w)
    q = np.asarray(quad, np.float64)
    m = np.zeros((h, w), np.float32)
    cv2.fillPoly(m, [q.astype(np.int32)], 1.0, cv2.LINE_AA)
    m = blur(m, soft_px)
    a0 = (q[0] + q[1]) / 2
    a1 = (q[2] + q[3]) / 2
    ax = a1 - a0
    ax /= max(np.hypot(*ax), 1e-9)
    nx, ny = -ax[1], ax[0]
    prof = np.convolve(np.random.default_rng(seed).standard_normal(512), _HANN9, 'same').astype(np.float32)
    ux = ((np.arange(w, dtype=np.float32) - np.float32(a0[0])) * np.float32(nx))
    uy = ((np.arange(h, dtype=np.float32) - np.float32(a0[1])) * np.float32(ny))
    u = uy[:, None] + ux[None, :]
    pos = np.clip((u + 600.) * (511. / 1200.), 0, 511)
    i = np.minimum(pos.astype(np.int32), 510)
    fr = pos - i
    P = prof[i] * (1 - fr) + prof[i + 1] * fr
    P = blur(P.astype(np.float32), 3.)
    out = m * (1 + streak * P)
    np.clip(out, 0, 1.5, out=out)
    return out.astype(np.float32, copy=False)


# ----------------------------------------------------------------------------------------------------------- finish
_GRAIN = {}
_VIG = {}


def _grain_plates(h, w):
    key = (h, w)
    if key not in _GRAIN:
        r = np.random.default_rng(4242)
        plates = []
        for _ in range(5):
            a = cv2.GaussianBlur(r.standard_normal((h + 64, w + 64)).astype(np.float32), (0, 0), .75)
            a /= a.std()
            b = cv2.GaussianBlur(r.standard_normal((h + 64, w + 64, 3)).astype(np.float32), (0, 0), 1.1).mean(-1)
            b /= b.std()
            plates.append((.85 * a + .2 * b).astype(np.float32))
        _GRAIN[key] = plates
    return _GRAIN[key]


def _vig_map(h, w):
    key = (h, w)
    if key not in _VIG:
        x = (np.arange(w, dtype=np.float32) - w / 2) / (.60 * w)
        y = (np.arange(h, dtype=np.float32) - h / 2) / (.70 * h)
        d = np.sqrt(y[:, None] ** 2 + x[None, :] ** 2)
        _VIG[key] = (np.clip(d - .5, 0, 1) ** 1.5).astype(np.float32)
    return _VIG[key]


@njit(cache=True, parallel=True)
def _diffuse(img, d, soft):
    h, w = img.shape[0], img.shape[1]
    for y in prange(h):
        for x in range(w):
            for c in range(3):
                v = img[y, x, c]
                cv = min(max(v, 0.), 1.)
                dv = min(max(d[y, x, c], 0.), 1.)
                t = 1. - (1. - cv) * (1. - .5 * dv)
                if t < v:
                    t = v
                img[y, x, c] = v + (t - v) * soft


@njit(cache=True, parallel=True)
def _highs(img, L, thr, out):
    h, w = img.shape[0], img.shape[1]
    k = 1. / (1. - thr)
    for y in prange(h):
        for x in range(w):
            m = (L[y, x] - thr) * k
            m = min(max(m, 0.), 2.)
            for c in range(3):
                out[y, x, c] = m * min(max(img[y, x, c], 0.), 1.6)


@njit(cache=True, parallel=True)
def _bloom_on(img, b, tint):
    h, w = img.shape[0], img.shape[1]
    for y in prange(h):
        for x in range(w):
            for c in range(3):
                bb = min(max(b[y, x, c] * tint[c], 0.), .95)
                img[y, x, c] = 1. - (1. - min(img[y, x, c], 1.3)) * (1. - bb)


@njit(cache=True, parallel=True)
def _tail(img, vmap, vig, do_grade, gain, shadow, high, gamt, sat, lift, shoulder, plate, gx, gy, grain):
    h, w = img.shape[0], img.shape[1]
    vk = 1.5 * vig
    for y in prange(h):
        for x in range(w):
            m = 1. - vk * vmap[y, x]
            r = img[y, x, 0] * m
            g = img[y, x, 1] * m
            b = img[y, x, 2] * m
            if do_grade:
                l = .299 * min(max(r, 0.), 1.) + .587 * min(max(g, 0.), 1.) + .114 * min(max(b, 0.), 1.)
                sh = (1. - l) * (1. - l) * .5
                l2 = .35 * l * l
                tr = r * gain[0] + sh * shadow[0]
                tg = g * gain[1] + sh * shadow[1]
                tb = b * gain[2] + sh * shadow[2]
                tr = tr * (1. - l2) + l2 * high[0] * max(tr, l)
                tg = tg * (1. - l2) + l2 * high[1] * max(tg, l)
                tb = tb * (1. - l2) + l2 * high[2] * max(tb, l)
                r = r * (1. - gamt) + tr * gamt
                g = g * (1. - gamt) + tg * gamt
                b = b * (1. - gamt) + tb * gamt
            if sat != 1.:
                l = .299 * r + .587 * g + .114 * b
                r = l + (r - l) * sat
                g = l + (g - l) * sat
                b = l + (b - l) * sat
            r = lift + r * (1. - lift)
            g = lift + g * (1. - lift)
            b = lift + b * (1. - lift)
            if shoulder:
                if r > .84:
                    r = .84 + .145 * math.tanh((r - .84) / .145)
                if g > .84:
                    g = .84 + .145 * math.tanh((g - .84) / .145)
                if b > .84:
                    b = .84 + .145 * math.tanh((b - .84) / .145)
            if grain > 0.:
                l = .299 * r + .587 * g + .114 * b
                if l < 0.:
                    l = 0.
                env = 1.1 - .9 * l ** 1.4
                env = min(max(env, .18), 1.1)
                n = plate[y + gy, x + gx] * env * grain
                r += n
                g += n
                b += n
            img[y, x, 0] = min(max(r, 0.), 1.)
            img[y, x, 1] = min(max(g, 0.), 1.)
            img[y, x, 2] = min(max(b, 0.), 1.)


def _quarter(img):
    h, w = img.shape[:2]
    return cv2.resize(img, (max(1, w // 4), max(1, h // 4)), interpolation=cv2.INTER_AREA)


def _up(img, h, w):
    return cv2.resize(img, (w, h), interpolation=cv2.INTER_LINEAR)


def finish(img, f=0, bloom=.30, bloom_thr=.78, halation='#ffd9c8', grain=.013, vig=.16, lift=.012, ca=.9, shoulder=True,
           grade=None, soft=.16, sat=1.0):
    """the finish of every frame: diffusion, bloom, CA, vignette, grade, saturation, lift, shoulder, grain; 0..1 f32"""
    img = np.maximum(np.asarray(img, np.float32)[..., :3], 0)
    img = np.ascontiguousarray(img)
    h, w = img.shape[:2]
    L = np.ascontiguousarray(lum(img), dtype=np.float32)
    if soft > 0:
        d = cv2.GaussianBlur(_quarter(img), (0, 0), 11, borderType=_R101)
        _diffuse(img, _up(d, h, w), float(soft))
    hi = np.empty_like(img)
    _highs(img, L, float(bloom_thr), hi)
    q = _quarter(hi)
    b = .4 * cv2.GaussianBlur(q, (0, 0), 2.2, borderType=_R101) + .34 * cv2.GaussianBlur(q, (0, 0), 7, borderType=_R101) \
        + .3 * cv2.GaussianBlur(q, (0, 0), 22, borderType=_R101)
    b = _up(b.astype(np.float32), h, w)
    _bloom_on(img, b, (rgb(halation) * float(bloom)).astype(np.float64))
    if ca > 0:
        cx, cy = w / 2., h / 2.
        for ch, s in ((0, 1 + ca / 1900.), (2, 1 - ca / 1900.)):
            M = np.float64([[s, 0, (1 - s) * cx], [0, s, (1 - s) * cy]])
            img[..., ch] = cv2.warpAffine(np.ascontiguousarray(img[..., ch]), M, (w, h), flags=cv2.INTER_LINEAR, borderMode=_R101)
    if grade is not None:
        sh_hex, gain, hi_hex, gamt = grade
        gd = (True, np.asarray(gain, np.float64).reshape(3), rgb(sh_hex).astype(np.float64), rgb(hi_hex).astype(np.float64), float(gamt))
    else:
        gd = (False, np.ones(3), np.zeros(3), np.zeros(3), 0.)
    if grain > 0:
        plate = _grain_plates(h, w)[f % 5]
        gx, gy = (int(v) for v in np.random.default_rng(9000 + f).integers(0, 64, 2))
    else:
        plate, gx, gy = np.zeros((1, 1), np.float32), 0, 0
    _tail(img, _vig_map(h, w), float(vig), gd[0], gd[1], gd[2], gd[3], gd[4], float(sat), float(lift), bool(shoulder),
          plate, gx, gy, float(grain))
    return img


# ----------------------------------------------------------------------------------------------------------- output
@njit(cache=True, parallel=True)
def _dither8(img, d, out):
    h, w, c = img.shape
    for y in prange(h):
        for x in range(w):
            dv = d[y, x]
            for k in range(c):
                v = img[y, x, k] * 255. + dv
                if v < 0.:
                    v = 0.
                elif v > 255.:
                    v = 255.
                out[y, x, k] = np.uint8(v)


def to8(img, f=0):
    """float -> uint8 with one dither value per pixel (shared by the channels), seeded by the frame number"""
    img = np.asarray(img, np.float32)
    d = np.random.default_rng(77 + f).random(img.shape[:2], dtype=np.float32)       # U(0,1) = U(-.5,.5) + .5
    a = img if img.ndim == 3 else img[..., None]
    out = np.empty(a.shape, np.uint8)
    _dither8(np.ascontiguousarray(a), d, out)
    return out if img.ndim == 3 else out[..., 0]


def save(path, img, q=93):
    """write an RGB image (uint8 as is, float through to8) with OpenCV; q = JPEG quality"""
    a = img if img.dtype == np.uint8 else to8(np.clip(img, 0, 1), 0)
    a = np.ascontiguousarray(a[..., ::-1]) if a.ndim == 3 else a
    ext = str(path).lower().rsplit('.', 1)[-1]
    params = [cv2.IMWRITE_JPEG_QUALITY, int(q)] if ext in ('jpg', 'jpeg') else []
    ok = cv2.imwrite(str(path), a, params)
    if not ok:
        raise IOError('could not write ' + str(path))
    return path
