"""On-screen words drawn over the shots, applied before comp.finish so grain and bloom sit on them.  Shot modules
never draw text.  apply(shot_id, img, f) -> img.

k1  name card: a red sumi brush stroke (motor.sumi Page.stroke, drawn on over time), KRATOS in bone white with a brushed ink halo,
    "(yani sen)" written on by hand when the voice says "doğsaydın".
k7  the age counter: YAŞ + a number running 99 -> 0 with the rewind, red rewind chevrons.
k8  the counter settles into a small "YAŞ 0" tag in the upper-left corner.
k8-k9  under the tag, three struck-out icons land on their words ("Ne zincir var, ne balta. Sakal bile yok."): chains, axe,
    beard, each a bone-white sign on a dark ink blot, crossed out by a red brush stroke.  Screen space, so they run across the cut.
k25 the closing line "SIRADA KİM DOĞSUN?" (top third, centre) and "yorumlara yaz" written by hand under it.
Letter shapes: motor/yazitipi.py (Impact and Ink Free where the computer has them, else the free fonts in fonts/); their edges are brushed
with motor.sumi.inkify."""
import math
import numpy as np, cv2
from motor.paint import rgb, smooth, f32
from motor.comp import ease
from motor import sumi, hizli
from motor.yazitipi import KALIN as IMPACT, EL as HAND, maske as _mask      # _mask(text, font, size, pad, track) -> float mask
from kr.zaman import at, LEN, START

BONE, INK, RED, RED_THIN = '#f1ebe0', '#120a0c', '#b3121f', '#d4472f'
_C = {}


def _brushed(m, seed, amp=.30, halo=0):
    """inked edge on toothed paper; halo > 0 = grown outline (px) for a dark rim around the letters"""
    if halo: m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * halo + 1, 2 * halo + 1)))
    return np.clip(sumi.inkify(m, amp=amp, seed=seed, sig=.7, warp=1.1), 0, 1).astype(f32)


def _paste(img, a, col, x, y, op=1.):
    """composite a local mask a (h, w) in colour col with its top-left at (x, y); clipped to the frame"""
    h, w = a.shape; H_, W_ = img.shape[:2]; x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W_, x + w), min(H_, y + h)
    if x1 <= x0 or y1 <= y0: return img
    q = a[y0 - y:y1 - y, x0 - x:x1 - x, None] * op; c = rgb(col) if isinstance(col, str) else col
    img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - q) + c * q
    return img


def _wipe(a, u, soft=40., seed=0):
    """reveal a local mask left to right, u 0..1, with a ragged soft front"""
    if u >= 1: return a
    h, w = a.shape; x = np.arange(w, dtype=f32)[None, :]; r = np.random.default_rng(seed)
    rag = np.interp(np.arange(h), np.linspace(0, h, 9), r.normal(0, soft * .35, 9)).astype(f32)[:, None]
    front = -soft + u * (w + 2 * soft)
    return a * np.clip((front + rag - x) / soft, 0, 1)


# ------------------------------------------------------------------ k1: name card
def _card():
    if 'card' in _C: return _C['card']
    pg = sumi.Page(seed=7)
    pg.stroke([(118, 600, 40, 1.), (210, 586, 92, 1.05), (420, 574, 108, 1.), (640, 566, 100, 1.1), (790, 556, 64, 1.3), (850, 548, 26, 1.5)],
              seed=11, load=.95, dry=.22, deplete=1.15, split=.7, fork=.8, forkin=.3)
    k = _mask('KRATOS', IMPACT, 178, track=6.)
    y = _mask('(yani sen)', HAND, 86)
    t = sumi.tooth(*k.shape, seed=9)
    _C['card'] = dict(pg=pg, k=_brushed(k, 3, .22) * (.86 + .14 * smooth(.25, .75, 1 - t)), kh=_brushed(k, 4, .35, halo=6),
                      y=_brushed(y, 5, .16), yh=_brushed(y, 6, .3, halo=5))
    return _C['card']


def _k1(img, f):
    c = _card(); n = LEN['k1']
    u = ease((f - 1) / 9.)                                                       # the red stroke lands first
    if u > 0:
        D, Wt = c['pg'].ink(u); img = sumi.lay(img, D * .96, Wt, None, col=RED, thin=RED_THIN)
    v = ease((f - 3) / 7.)                                                       # KRATOS brushed in over it
    if v > 0:
        kx, ky = 150 + 12 * f / n, 420
        sh = cv2.GaussianBlur(_wipe(c['kh'], v, 60, 1), (0, 0), 7)
        img = _paste(img, sh, '#05030a', kx + 10, ky + 14, .55)                  # soft cast shadow on the set
        img = _paste(img, _wipe(c['kh'], v, 60, 1), INK, kx, ky, .95)
        img = _paste(img, _wipe(c['k'], v, 60, 1), BONE, kx, ky)
    w = ease((f - at('k1', 0, 'doğsaydın') + 2) / 11.)                          # "(yani sen)" written by hand on the word
    if w > 0:
        yx, yy = 452 + 8 * f / n, 622
        img = _paste(img, _wipe(c['yh'], w, 30, 2), INK, yx, yy, .9)
        img = _paste(img, _wipe(c['y'], w, 30, 2), '#fff0d8', yx, yy)
    return img


# ------------------------------------------------------------------ k7 / k8: the age counter
def _counter(v, chevrons=1.):
    """local RGBA (premultiplied) of the counter: YAŞ over the number, red rewind chevrons; origin = top-left"""
    key = ('ctr', v, round(chevrons, 2))
    if key in _C: return _C[key]
    lab = _mask('YAŞ', IMPACT, 50, pad=14, track=8.); num = _mask(str(v), IMPACT, 210, pad=14, track=4.)
    h = lab.shape[0] + num.shape[0] - 26; w = max(lab.shape[1], num.shape[1]) + 190
    rgba = np.zeros((h, w, 4), f32)
    def put(a, col, x, y):
        sub = rgba[y:y + a.shape[0], x:x + a.shape[1]]; q = a[:sub.shape[0], :sub.shape[1], None]; c = rgb(col)
        sub[..., :3] = sub[..., :3] * (1 - q) + c * q; sub[..., 3:] = sub[..., 3:] * (1 - q) + q
    put(_brushed(lab, 21, .3, halo=4), INK, 6, 0); put(_brushed(lab, 22, .2), BONE, 10, 4)
    y0 = lab.shape[0] - 26
    put(_brushed(num, 23 + v % 7, .3, halo=7), INK, 0, y0); put(_brushed(num, 24 + v % 5, .2), BONE, 7, y0 + 7)
    if chevrons > 0:                                                             # two red rewind arrows, brushed
        m = np.zeros((h, w), f32); cx, cy, s = num.shape[1] + 40, y0 + num.shape[0] // 2, 46
        for i in range(2):
            x = cx + i * (s + 8)
            cv2.fillConvexPoly(m, np.round(np.array([(x + s, cy - s), (x + s, cy + s), (x, cy)]) * 16).astype(np.int32), 1., cv2.LINE_AA, 4)
        m = _brushed(m, 25, .3) * chevrons; put(m, RED, 0, 0)
    _C[key] = rgba; return rgba


def _place(img, rgba, x, y, s=1., op=1.):
    M = np.float32([[s, 0, x], [0, s, y]]); H_, W_ = img.shape[:2]
    L = cv2.warpAffine(rgba, M, (W_, H_), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR)
    return hizli.ustune(img, L, op)


def age_at(f):
    """k7 frame -> age shown: fast at first, settling on 0 at the last frame"""
    n = LEN['k7'] - 1
    return int(round(99 * (1 - min(1., f / n)) ** 1.35))


def _k7(img, f):
    return _place(img, _counter(age_at(f)), 96, 70)


def _k8(img, f):
    u = ease(f / 10.); s = 1 - .45 * u
    return _place(img, _counter(0, 1 - u), 96 + 0 * u, 70 + 4 * u, s)


# ------------------------------------------------------------------ k8 / k9: what the baby doesn't have yet
_ICONS = [('zincir', 7, 'zincir', (214, 430)), ('balta', 7, 'balta', (214, 660)), ('sakal', 7, 'Sakal', (214, 890))]
ICON = 206                                                                       # disc diameter, px


def _shape(kind, S):
    """bone-white sign of `kind` as a float mask S x S (drawn 3x, area-downsampled)"""
    q = 3 * S; m = np.zeros((q, q), np.uint8)
    P = lambda pts: np.round(np.asarray(pts, float) * q * 16).astype(np.int32)
    def ell(c, ax, ang, col=255, th=-1):
        cv2.ellipse(m, tuple(P(c)), tuple(P(ax)), ang, 0, 360, col, -1 if th < 0 else int(th * q), cv2.LINE_AA, 4)
    def line(a, b, w, col=255):
        cv2.line(m, tuple(P(a)), tuple(P(b)), col, max(1, int(w * q)), cv2.LINE_AA, 4)
    if kind == 'zincir':                                                         # ring, edge-on link, ring, along the diagonal
        d = np.array([.71, -.71])
        for i, t in enumerate((-.30, 0., .30)):
            c = np.array([.5, .5]) + d * t
            if i == 1:
                ell(c, (.205, .055), -45); ell(c, (.15, .016), -45, 0)
            else:
                ell(c, (.215, .135), -45); ell(c, (.162, .086), -45, 0)
        ell((.5, .5), (.205, .055), -45); ell((.5, .5), (.15, .016), -45, 0)  # the middle link sits over both rings
    elif kind == 'balta':                                                        # the axe: curved haft, bearded head
        hp = [(.30 + .34 * t - .04 * math.sin(math.pi * t), .88 - .70 * t) for t in np.linspace(0, 1, 12)]
        for a, b in zip(hp[:-1], hp[1:]): line(a, b, .092)
        ell((.30, .89), (.065, .055), 0)
        head = [(.54, .19), (.66, .10), (.82, .04), (.92, .10), (.97, .25), (.97, .42), (.92, .58), (.83, .63), (.75, .50),
                (.67, .41), (.59, .38)]
        cv2.fillPoly(m, [P(head)], 255, cv2.LINE_AA, 4)
        cv2.fillPoly(m, [P([(.58, .23), (.42, .20), (.37, .30), (.55, .33)])], 255, cv2.LINE_AA, 4)
        line((.72, .17), (.88, .47), .022, 0)                                        # a rune line on the blade
    else:                                                                        # the beard, with a moustache and a mouth
        beard = [(.20, .20), (.17, .40), (.23, .60), (.33, .77), (.44, .90), (.50, .97), (.56, .90), (.67, .77), (.77, .60),
                 (.83, .40), (.80, .20), (.70, .33), (.58, .32), (.50, .35), (.42, .32), (.30, .33)]
        cv2.fillPoly(m, [P(beard)], 255, cv2.LINE_AA, 4)
        ell((.5, .48), (.065, .022), 0, 0)
        for a, b, c in (((.30, .45), (.40, .50), (.47, .44)), ((.70, .45), (.60, .50), (.53, .44))):
            line(a, b, .020, 0); line(b, c, .020, 0)
        for x0, x1 in ((.40, .46), (.60, .54)):
            line((x0, .64), (x1, .82), .014, 0)
    return cv2.resize(m.astype(np.float32) / 255., (S, S), interpolation=cv2.INTER_AREA)


def _icon(kind, i):
    key = ('icon', kind)
    if key in _C: return _C[key]
    S = ICON; yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) - (S - 1) / 2.
    ang = np.arctan2(yy, xx); r = np.random.default_rng(40 + i)
    wob = sum(r.normal(0, .018) * np.cos(k * ang + r.uniform(0, 6.28)) for k in range(2, 7))
    disc = np.clip((S * (.47 + wob) - np.hypot(xx, yy)) / 1.5, 0, 1).astype(f32)
    ic = _shape(kind, int(S * .74)); pad = (S - ic.shape[0]) // 2
    icf = np.zeros((S, S), f32); icf[pad:pad + ic.shape[0], pad:pad + ic.shape[1]] = ic
    pg = sumi.Page(seed=60 + i)
    cx, cy = _ICONS[i][3]; h = S * .5
    pg.stroke([(cx - h * .95, cy - h * .80, 12, 1.), (cx - h * .4, cy - h * .32, 30, 1.), (cx + h * .5, cy + h * .42, 32, 1.05),
               (cx + h * 1.0, cy + h * .86, 14, 1.3)], seed=70 + i, load=.95, dry=.25, deplete=1.1, split=.6)
    _C[key] = dict(disc=_brushed(disc, 50 + i, .35), ic=_brushed(icf, 55 + i, .08), pg=pg)
    return _C[key]


def _icons(img, F):
    """F = frame on the film timeline"""
    for i, (kind, li, w, (cx, cy)) in enumerate(_ICONS):
        w0 = START['k8'] + at('k8', li, w)
        u = ease((F - w0 + 2) / 5.)
        if u <= 0: continue
        c = _icon(kind, i); S = ICON; s = .84 + .16 * u
        for a, col, op in ((c['disc'], INK, .80), (c['ic'], BONE, 1.)):
            rgba = np.zeros((S, S, 4), f32); rgba[..., :3] = rgb(col) * a[..., None]; rgba[..., 3] = a
            img = _place(img, rgba, cx - S * s / 2, cy - S * s / 2, s, op * u)
        v = (F - w0 - 5) / 7.
        if v > 0:
            D, Wt = c['pg'].ink(min(1., v)); img = sumi.lay(img, D * .97, Wt, None, col=RED, thin=RED_THIN)
    return img


def _k9(img, f):
    img = _place(img, _counter(0, 0.), 96, 74, .55)
    return _icons(img, START['k9'] + f)


# ------------------------------------------------------------------ k25: the closing line
def _end():
    if 'end' in _C: return _C['end']
    k = _mask('SIRADA KİM DOĞSUN?', IMPACT, 118, track=5.)
    y = _mask('yorumlara yaz', HAND, 104)
    pg = sumi.Page(seed=81)
    y = cv2.dilate(y, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
    _C['end'] = dict(k=_brushed(k, 31, .22), kh=_brushed(k, 32, .35, halo=6), y=_brushed(y, 33, .16), yh=_brushed(y, 34, .3, halo=6),
                     pg=pg)
    return _C['end']


def _k25(img, f):
    c = _end()
    v = ease((f - at('k25', 17, 'Sırada') + 2) / 10.)
    if v > 0:
        kx, ky = (1920 - c['k'].shape[1]) / 2, 96
        sh = cv2.GaussianBlur(_wipe(c['kh'], v, 60, 7), (0, 0), 7)
        img = _paste(img, sh, '#05030a', kx + 8, ky + 12, .45)
        img = _paste(img, _wipe(c['kh'], v, 60, 7), INK, kx, ky, .92)
        img = _paste(img, _wipe(c['k'], v, 60, 7), BONE, kx, ky)
    w = ease((f - at('k25', 17, 'Yorumlara') + 2) / 11.)
    if w > 0:
        yx, yy = (1920 - c['y'].shape[1]) / 2 + 60, 96 + c['k'].shape[0] - 30
        img = _paste(img, _wipe(c['yh'], w, 30, 8), INK, yx, yy, .9)
        img = _paste(img, _wipe(c['y'], w, 30, 8), '#fff0d8', yx, yy)
    return img


def apply(sid, img, f):
    if sid == 'k1': return _k1(img, f)
    if sid == 'k7': return _k7(img, f)
    if sid == 'k8': return _icons(_k8(img, f), START['k8'] + f)
    if sid == 'k9': return _k9(img, f)
    if sid == 'k25': return _k25(img, f)
    return img
