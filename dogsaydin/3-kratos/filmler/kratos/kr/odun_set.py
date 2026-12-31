"""k21-k23: Faye's funeral pyre in a snowy northern forest at blue dusk.  One place, one light: the pyre fire
(#ff7a2a / #ffd6a0) against the blue night snow (#2c3a58, shade #7f93b8).  Everything here is deterministic.

k21 (the wide shot) is built from layered plates in DESIGN coordinates (1920 x 1080 at zoom 1; plates carry the set_kit margin M):
    sky21()      sky, far ridge, far pine wall                       opaque  (PH, PW, 3)
    mid21()      snow floor (fire light baked in), mid pines, shadows RGBA    (PH, PW, 4)
    pyre21()     the stacked logs + the wrapped body on top            RGBA + 3 glow channels (PH, PW, 7)
    figs21()     Kratos and the boy from behind, dark, unlit            RGBA    (PH, PW, 4)
    warm21()     where the fire light falls on the floor (0..1)         (PH, PW)
fire21(cam, t)  the flames of the pyre for one frame: (back row behind the body, front row over the logs).
The close-ups (k22, k23) build their own defocused plates from the same palette (see kr/odun_bg.py)."""
import math
import numpy as np, cv2
from motor import W, H, hizli
from motor.paint import rgb, f32, smooth, grid, fbm, ramp, repaint, mottle
from motor.ink import Cel, spl
from motor.comp import blur
from motor.kit import outline, spike
from motor.fx_fire import flames
from kr.set_kit import M, PW, PH
from kr.el_forest import pine

FIRE, FIRE_HI, NIGHT, SHADE = '#ff7a2a', '#ffd6a0', '#2c3a58', '#7f93b8'
FP = dict(rim='#c2340e', body='#f26a12', amber='#fb9c22', hot='#ffd27a', core='#fff3c8', ink='#3a0e08', dark='#1c0506', maroon='#4a0f0c')
INK = '#120f1a'
GROUND = 560.                                            # far edge of the clearing (design y)
# the pyre in k21 (design px): centre x, front ground line, stack half-width, stack height
PY = dict(cx=1262., gy=812., hw=252., h=192.)
PY['top'] = PY['gy'] - PY['h']
FIRE_C = (PY['cx'], PY['top'] - 60.)                     # centre of the fire light (design px)


def mix(a, b, t):
    a = rgb(a) if isinstance(a, str) else np.asarray(a, f32); b = rgb(b) if isinstance(b, str) else np.asarray(b, f32)
    return a * (1 - t) + b * t


def hexs(c):
    c = np.clip(np.asarray(c, float), 0, 1); return '#%02x%02x%02x' % tuple(int(v * 255 + .5) for v in c)


def warm21():
    """(PH, PW) fall-off of the fire light on the floor and the trees of the clearing (design px + M)"""
    x, y = grid(PH, PW); X, Y = x - M, y - M; fx, fy = PY['cx'], PY['gy'] - 30
    d = np.sqrt(((X - fx) / 760.) ** 2 + ((Y - fy) / 250.) ** 2)
    return (np.exp(-d ** 2 * 1.5) * smooth(GROUND - 300, GROUND + 30, Y)).astype(f32)


# ============================================================================================== k21: sky, ridge, far wall
def sky21(seed=21):
    x, y = grid(PH, PW); X, Y = x - M, y - M; r = np.random.default_rng(seed)
    n = fbm(PH, PW, (300, 110, 40), (1, .5, .25), seed=seed, aspect=.35)
    img = ramp(np.clip(Y / GROUND + .05 * n, 0, 1.2), [(0, '#0c1122'), (.30, '#151d37'), (.60, '#223051'), (.84, '#34466e'), (1., '#4a5c88')])
    cb = smooth(.15, .6, fbm(PH, PW, (420, 160, 60), (1, .6, .3), seed=seed + 1, aspect=.18)) * smooth(60, 240, Y) * smooth(520, 330, Y)
    img = img * (1 - cb[..., None] * .35) + cb[..., None] * rgb('#3a4a72') * .35                     # thin cold cloud bands
    fx, fy = FIRE_C; d = np.sqrt(((X - fx) / 620.) ** 2 + ((Y - fy + 160) / 460.) ** 2)              # the fire lights the air above it
    g = np.exp(-d ** 2 * 2.0)[..., None]; img = img * (1 - g * .55) + g * .55 * rgb('#6e3c36')
    # far ridge of the fjord, snow on the upper slopes, in haze
    C = Cel(PW, PH); xs = np.linspace(-60, PW + 60, 70)
    ridge = 420 + 55 * np.sin(xs / 310 + 1.3) + 30 * np.sin(xs / 120 + .4) + 14 * np.sin(xs / 47) - 120 * np.exp(-((xs - 360) / 260) ** 2) - 80 * np.exp(-((xs - 1760) / 220) ** 2)
    C.fill(np.vstack([np.c_[xs, ridge + M], [(PW + 60, PH), (-60, PH)]]), '#28355a')
    low = np.c_[xs[::-1], ridge[::-1] + M + 36 + 24 * np.sin(xs[::-1] / 37)]
    C.fill(np.vstack([np.c_[xs, ridge + M + 3], low]), '#42527c', .85)
    L = blur(C.layer(PH, PW), 1.6); img = hizli.ustune(img, L)
    hz = np.exp(-((Y - GROUND + 30) / 110.) ** 2)[..., None] * .50; img = img * (1 - hz) + rgb('#3a4c76') * hz
    # the far pine wall at the edge of the clearing, warm where the fire reaches
    C = Cel(PW, PH)
    for k in range(80):
        tx = r.uniform(-40, PW + 40); ht = r.uniform(130, 230) * (1.25 if abs(tx - M - PY['cx']) > 560 else 1.)
        wa = math.exp(-((tx - M - PY['cx']) / 460.) ** 2)
        pine(C, tx, GROUND + M + r.uniform(-4, 12), ht, ht * r.uniform(.36, .46), r, hexs(mix('#182238', '#2a1e24', .6 * wa)),
             hexs(mix('#3a4a74', '#b06a48', .85 * wa)), hexs(mix('#283658', '#4a3438', .6 * wa)), sa=.5)
    L = blur(C.layer(PH, PW), 1.3); img = hizli.ustune(img, L)
    img = repaint(np.clip(img, 0, 1.2), (16, 8), seed=seed, density=.7, op=.45, jit=(.006, .012, .014), dry=.08)
    img = mottle(img, .012, seed + 4)
    return np.clip(img, 0, 1.4).astype(f32)


# ============================================================================================== k21: snow floor + mid pines
def _trees21(r):
    """(x, base y, height) of the mid pines (design px): two groups framing the clearing, none in front of the pyre"""
    T = []
    for x in (-60, 60, 170, 290, 1650, 1770, 1890, 2000):
        T.append((x + r.uniform(-30, 30), GROUND + 40 + r.uniform(0, 60), r.uniform(620, 820)))
    for x in (400, 530, 1540, 1610):
        T.append((x + r.uniform(-20, 20), GROUND + 6 + r.uniform(0, 14), r.uniform(300, 400)))
    return sorted(T, key=lambda q: q[1])


def mid21(seed=22):
    x, y = grid(PH, PW); X, Y = x - M, y - M; r = np.random.default_rng(seed)
    fx, gy = PY['cx'], PY['gy']
    # snow floor: luminous blue under the dusk, rolling drifts; the fire light pooled round the pyre
    nz = fbm(PH, PW, (220, 80, 26), (1, .5, .25), seed=seed, aspect=.30)
    gnd = ramp(np.clip((Y - GROUND) / (H - GROUND), 0, 1), [(0, '#4e6090'), (.30, '#42548a'), (.65, '#354672'), (1., '#2a3860')])
    gnd = gnd * (1 + .08 * (nz - .5))[..., None]
    wm = warm21()[..., None]; hot = np.exp(-(((X - fx) / 330.) ** 2 + ((Y - gy - 6) / 70.) ** 2))[..., None]
    gnd = gnd * (1 - wm * .78) + wm * .78 * mix('#9a5a52', '#f09a62', np.clip(wm * 1.3, 0, 1))
    gnd = gnd * (1 - hot * .6) + hot * .6 * rgb('#ffc890')
    a = smooth(GROUND - 4, GROUND + 6, Y + 6 * np.sin(X / 90.) + 4 * np.sin(X / 23.))
    L = np.dstack([gnd * a[..., None], a])
    trees = _trees21(r)
    # long shadows of the trunks, thrown away from the fire; the stack's own shadow toward us is lost in its glow
    S = Cel(PW, PH)
    for tx, ty, ht in trees:
        dx, dy = tx - fx, ty - (gy - 60); dd = math.hypot(dx, dy) + 1e-6; ln = 900.; wd = 10 + ht * .02; nx_, ny_ = -dy / dd, dx / dd
        P = np.array([(tx - nx_ * wd, ty - ny_ * wd), (tx + nx_ * wd, ty + ny_ * wd), (tx + dx / dd * ln + nx_ * wd * 4, ty + dy / dd * ln * .35 + ny_ * wd * 4),
                      (tx + dx / dd * ln - nx_ * wd * 4, ty + dy / dd * ln * .35 - ny_ * wd * 4)]) + M
        S.fill(P, '#1a2440', .5)
    sh = blur(S.layer(PH, PW), 6) * a[..., None]; L[..., :3] = L[..., :3] * (1 - sh[..., 3:4]) + sh[..., :3]
    # low drifts: a lit crest, a blue shade under it (cooler away from the fire)
    D = Cel(PW, PH)
    for k in range(10):
        cx_, cy_ = r.uniform(-100, W + 100), r.uniform(GROUND + 40, H + 40); w_ = r.uniform(140, 380); h_ = w_ * r.uniform(.04, .07)
        if abs(cx_ - fx) < 300 and abs(cy_ - gy) < 90: continue
        t_ = np.linspace(0, math.pi, 20); top = np.c_[cx_ + np.cos(t_[::-1]) * w_, cy_ - np.sin(t_[::-1]) * h_]
        D.fill(spl(np.vstack([top, [(cx_ + w_, cy_ + 5), (cx_ - w_, cy_ + 5)]]) + M, True), '#26345a', .40)
        D.line(top[2:12] + M + [0, 1], 2.6, '#8a9ac4', taper=(.4, .4), seed=k, alpha=.30)
    Dl = blur(D.layer(PH, PW), 1.2) * a[..., None]; L[..., :3] = L[..., :3] * (1 - Dl[..., 3:4]) + Dl[..., :3]
    # mid pines (their fire side gets warm snow and a hot edge)
    C = Cel(PW, PH)
    for tx, ty, ht in trees:
        side = 1. if tx < fx else -1.; near = math.exp(-((tx - fx) / 760.) ** 2)
        body = hexs(mix('#0c111d', '#1c1418', .5 * near)); sn = hexs(mix('#34446c', '#b8764c', .8 * near * (side > 0))); ss = hexs(mix('#24304e', '#3e2e36', .5 * near))
        pine(C, tx + M, ty + M, ht, ht * r.uniform(.36, .44), r, body, sn, ss, '#ff9a5a' if side > 0 else None, .5 * near, lean=r.normal(0, .01), sa=.55)
    T = blur(C.layer(PH, PW), .8)
    L = hizli.kat4(L, T)
    rgbp = repaint(np.clip(L[..., :3] / np.maximum(L[..., 3:4], 1e-3), 0, 1.3), (14, 7), seed=seed, density=.6, op=.4, jit=(.006, .012, .014), dry=.06)
    return np.dstack([rgbp * L[..., 3:4], L[..., 3:4]]).astype(f32)


# ============================================================================================== k21: the pyre
def _log_end(C, c, r, rot, seed):
    """the cut end of a log facing us: dark bark ring, end grain, a crack"""
    a = np.linspace(0, 2 * math.pi, 22, endpoint=False); rr = r * (1 + .07 * np.sin(a * 3 + seed) + .04 * np.sin(a * 7 + seed))
    P = np.c_[c[0] + np.cos(a) * rr, c[1] + np.sin(a) * rr * .94]
    C.fill(P, '#1c110d'); C.fill((P - c) * .80 + c, '#3e281e'); C.fill((P - c) * .48 + c + [r * .10, -r * .08], '#56382a', .8)
    C.line(np.vstack([P, P[:1]]), 2.2, INK, seed=seed, tremor=.3, taper=(0, 0))
    C.line(spl(((P - c) * .55 + c)[::3], True), 1.0, '#22140e', seed=seed + 1, taper=(.3, .3), alpha=.8)
    C.line(np.array([c, c + [math.cos(rot) * r * .8, math.sin(rot) * r * .7]]), 1.3, '#160d09', seed=seed + 2, taper=(.1, .6))


def _log_side(C, x0, x1, y, r, seed, rg):
    """a log lying across the stack, long side to us"""
    top = np.c_[np.linspace(x0, x1, 12), y - r + rg.normal(0, 1., 12)]; bot = np.c_[np.linspace(x1, x0, 12), y + r + rg.normal(0, 1., 12)]
    P = np.vstack([top, bot]); C.fill(P, '#2a1a13'); C.fill(np.vstack([top, top[::-1] + [0, r * .6]]), '#42291d', .9)
    C.line(np.vstack([P, P[:1]]), 2.2, INK, seed=seed, tremor=.3, taper=(0, 0))
    for k in range(5):
        xa = rg.uniform(x0 + 10, x1 - 60); C.line(np.array([(xa, y - r * .2 + rg.normal(0, 2)), (xa + rg.uniform(30, 70), y - r * .1 + rg.normal(0, 2))]), 1.2, '#160d09', seed=seed + k, taper=(.4, .4), alpha=.7)


def shroud21():
    """the wrapped body lying on the stack (design px): head to the left, then shoulders, the waist, the hips, the legs, the feet"""
    cx, y0 = PY['cx'], PY['top'] - 4
    top = [(cx - 220, y0), (cx - 228, y0 - 26), (cx - 214, y0 - 52), (cx - 184, y0 - 62), (cx - 152, y0 - 54), (cx - 138, y0 - 46),
           (cx - 116, y0 - 58), (cx - 70, y0 - 70), (cx - 10, y0 - 66), (cx + 40, y0 - 56), (cx + 86, y0 - 62), (cx + 128, y0 - 54),
           (cx + 170, y0 - 44), (cx + 196, y0 - 42), (cx + 214, y0 - 58), (cx + 230, y0 - 48), (cx + 234, y0 - 8)]
    return spl(np.array(top + [(cx + 214, y0 + 8), (cx - 204, y0 + 8)]), True, corners=(0, 16), n=8)


def pyre21():
    """the stack (alternating courses: ends toward us / long side to us) and the wrapped body on top -> RGBA plate + glow (7 channels)"""
    rg = np.random.default_rng(7); C = Cel(W, H); G = Cel(W, H)
    cx, gy, hw, h = PY['cx'], PY['gy'], PY['hw'], PY['h']; nc = 6; r = h / (2 * nc)
    C.fill(np.array([(cx - hw + 20, gy - h - 14), (cx + hw + 16, gy - h - 14), (cx + hw - 2, gy - h + 4), (cx - hw, gy - h + 4)]), '#24160f')
    for k in range(nc):
        yc = gy - r - 2 * r * k
        if k % 2 == 0:
            n = 15; xs = np.linspace(cx - hw + r * .9, cx + hw - r * .9, n) + rg.normal(0, 5., n)
            for i, xc in enumerate(xs):
                if rg.random() < .12: continue
                if i < n - 1 and rg.random() < .45: G.fill(np.array([(xc + r * .85, yc - r * .55), (xc + r * 1.2, yc - r * .55), (xc + r * 1.2, yc + r * .65), (xc + r * .85, yc + r * .65)]), FIRE, rg.uniform(.5, 1.))
                _log_end(C, np.array([xc + rg.normal(0, 2.), yc + rg.normal(0, r * .18)]), r * rg.uniform(.78, 1.22), rg.uniform(0, 6.28), 100 + 20 * k + i)
        else:
            _log_side(C, cx - hw - rg.uniform(-10, 26), cx + hw + rg.uniform(-10, 26), yc + rg.normal(0, 2.), r * rg.uniform(.95, 1.1), 300 + k, rg)
            G.fill(np.array([(cx - hw, yc + r * .85), (cx + hw, yc + r * .85), (cx + hw, yc + r * 1.2), (cx - hw, yc + r * 1.2)]), FIRE, .75)
    # the wrapped body: pale linen, its underside lit by the fire, its top cool in the dusk; bindings, folds, pine boughs
    S = shroud21(); y0 = PY['top'] - 4
    C.fill(S, '#cbbca2'); C.clip(S)
    C.fill(np.array([(cx - 260, y0 - 30), (cx + 260, y0 - 18), (cx + 260, y0 + 12), (cx - 260, y0 + 12)]), '#f2b27a', .9)
    C.fill(spl(np.array([(cx - 260, y0 - 80), (cx + 260, y0 - 80), (cx + 260, y0 - 46), (cx + 120, y0 - 40), (cx - 60, y0 - 56), (cx - 260, y0 - 48)]), True), '#7a82a6', .70)
    for k, xb in enumerate((cx - 170, cx - 95, cx - 10, cx + 70, cx + 150)):
        C.line(np.array([(xb - 8, y0 - 80), (xb + 4, y0 - 26), (xb + 9, y0 + 12)]), 4.6, '#3a2418', taper=(0, 0), seed=k, tremor=.4)
        C.line(np.array([(xb - 4, y0 - 80), (xb + 6, y0 - 30)]), 1.5, '#8a6040', taper=(.2, .5), seed=k + 9, alpha=.8)
    for k in range(7):
        xa = cx - 190 + k * 60 + rg.normal(0, 8); C.line(np.array([(xa, y0 - 44 + rg.normal(0, 4)), (xa + 26, y0 - 14), (xa + 34, y0 + 4)]), 1.7, '#8a7458', taper=(.4, .5), seed=40 + k, alpha=.7)
    C.unclip(); outline(C, S, 3.2, INK, 5)
    for k, (bx, by, ang) in enumerate(((cx - 40, y0 - 64, -.25), (cx + 100, y0 - 54, .35), (cx - 150, y0 - 52, .1))):      # pine boughs on her
        for j in range(8):
            u = j / 7.; p = np.array([bx + math.cos(ang) * 70 * (u - .5), by + math.sin(ang) * 70 * (u - .5)])
            for sg in (-1, 1):
                q = p + np.array([math.cos(ang + sg * 1.2 - .4), math.sin(ang + sg * 1.2 - .4)]) * 18
                C.line(np.array([p, q]), 2.6, '#16241c', taper=(.1, .8), seed=k * 20 + j * 2 + sg)
        C.line(np.array([[bx - math.cos(ang) * 38, by - math.sin(ang) * 38], [bx + math.cos(ang) * 38, by + math.sin(ang) * 38]]), 2.4, '#2a1a12', seed=k)
    L = np.zeros((PH, PW, 4), f32); L[M:M + H, M:M + W] = C.layer()
    Gl = np.zeros((PH, PW, 4), f32); Gl[M:M + H, M:M + W] = G.layer()
    return np.concatenate([L, Gl[..., :3]], 2)


# ============================================================================================== k21: Kratos and the boy, from behind
KR21 = dict(x=590., y=470., u=126.)          # Kratos: centre of the back of his head, unit = head height
AT21 = dict(x=884., y=790., u=94.)           # Atreus (his left shoulder sits under Kratos's right hand)
DARK = dict(skin='#282a38', skin2='#20222e', back='#1a1c26', arm='#262838', warm='#8a4a2a', fur='#1e1918', fur2='#30281f', fur3='#0e0b0b', cloth='#141218', leather='#20140e', tat='#5a1015',
            kilt='#26120f', kilt2='#1a0c0a', legs='#16141a', axe='#202836', frost='#4a6088', haft='#20140c',
            hair='#26170c', hair2='#4a2e18', hair3='#6a4224', tunic='#131c17', tunic2='#18231d')


def _P(o, pts):
    return np.asarray(pts, float) * o['u'] + [o['x'], o['y']]


def _tufts(C, edge, n, L, col, out, seed, w=.09, jit=.35):
    """fur tufts along a polyline (screen px), pointing along `out` (unit vector or a function of the point)"""
    r = np.random.default_rng(seed); E = spl(edge, n=6); d = np.r_[0, np.cumsum(np.hypot(*np.diff(E, axis=0).T))]
    for k in range(n):
        s = r.uniform(0, d[-1]); p = np.array([np.interp(s, d, E[:, 0]), np.interp(s, d, E[:, 1])])
        o = np.asarray(out(p) if callable(out) else out, float); o = o / np.hypot(*o)
        a = math.atan2(o[1], o[0]) + r.normal(0, jit); ln = L * r.uniform(.55, 1.15); wd = ln * w * r.uniform(.8, 1.4)
        tip = p + np.array([math.cos(a), math.sin(a)]) * ln; sd = np.array([-math.sin(a), math.cos(a)])
        C.fill(spike(p - sd * wd, tip, p + sd * wd, .14, r.normal(0, .25)), col)


def _part(C, o, pts, col, w, seed, corners=(), lines=()):
    """one filled, inked body part in head units (+ a few interior strokes at weight .55)"""
    P = spl(_P(o, pts), True, corners=corners, n=6); C.fill(P, col)
    k = o['u'] / 150.
    for j, q in enumerate(lines): C.line(spl(_P(o, q), n=5), 2.2 * k, INK, taper=(.4, .5), press=.3, seed=seed + 10 + j, alpha=.6)
    outline(C, P, w * k, INK, seed)
    return P


def kratos_back(C, o, lw=1., D=DARK):
    """Norse Kratos from behind, his head turned a little to screen right (toward the pyre).  Heavy arms at full length: the screen-left
    arm hangs to a big fist at the thigh, the screen-right one comes down and rests its hand on the boy's shoulder.  Bare back tapering
    into the belt, a leather kilt, the legs to the frame bottom; the fur mantle, the Leviathan axe across the back, the bald head with
    the red band up the back of the skull, the right ear and the edge of the beard."""
    k = o['u'] / 150. * lw; u = o['u']
    # legs, kilt, belt (behind the arms)
    for sg in (-1, 1):
        _part(C, o, [(sg * .06, 4.05), (sg * 1.02, 4.05), (sg * 1.08, 4.6), (sg * 1.04, 5.3), (sg * .10, 5.3), (sg * .08, 4.6)], D['legs'], 3.4, 120 + sg, corners=(3, 4))
    kilt = _part(C, o, [(-.92, 3.12), (.92, 3.12), (1.06, 3.6), (1.16, 4.28), (.6, 4.34), (0, 4.28), (-.6, 4.34), (-1.16, 4.28), (-1.06, 3.6)], D['kilt'], 3.4, 125,
                 corners=(0, 1, 3, 7))
    C.clip(kilt)
    for x in (-.70, -.25, .22, .66):
        C.line(_P(o, [(x, 3.16), (x * 1.18, 4.34)]), 2.4 * k, INK, taper=(.1, .3), seed=int(x * 90) + 130, alpha=.75)
        C.fill(_P(o, [(x - .05, 3.16), (x + .02, 3.16), (x * 1.18 + .02, 4.34), (x * 1.18 - .12, 4.34)]), D['kilt2'], .8)
    C.unclip()
    # the bare back: traps under the mantle, lats flaring under the arms, the waist tapering into the belt
    back = _part(C, o, [(-.50, .40), (-1.0, .60), (-1.45, .80), (-1.60, 1.10), (-1.50, 1.50), (-1.30, 1.84), (-1.14, 2.20), (-.98, 2.60), (-.88, 3.00), (-.90, 3.14),
                        (.90, 3.14), (.88, 3.00), (.98, 2.60), (1.14, 2.20), (1.30, 1.84), (1.50, 1.50), (1.60, 1.10), (1.45, .80), (1.0, .60), (.50, .40)], D['back'], 3.8, 4,
                 corners=(9, 10), lines=[[(0, 1.5), (.02, 2.3), (0, 3.0)], [(-.30, 2.2), (-.34, 2.9)], [(.30, 2.2), (.34, 2.9)],
                                         [(-.95, 1.95), (-.62, 2.32), (-.42, 2.20)], [(.95, 1.95), (.62, 2.32), (.42, 2.20)], [(-1.05, 2.35), (-.80, 2.75)], [(1.05, 2.35), (.80, 2.75)]])
    C.fill(_P(o, [(-.96, 2.95), (.96, 2.95), (.98, 3.22), (-.98, 3.22)]), D['leather']); outline(C, _P(o, [(-.96, 2.95), (.96, 2.95), (.98, 3.22), (-.98, 3.22)]), 2.6 * k, INK, 126)
    C.fill(_P(o, [(-.14, 2.96), (.14, 2.96), (.14, 3.21), (-.14, 3.21)]), '#4a3a2a')
    C.fill(_P(o, [(-1.12, 1.20), (-.84, 1.10), (1.18, 2.92), (.92, 2.98)]), D['leather'])                              # the axe sling
    # the screen-left arm: hangs at full length, held a little away from the lats (snow shows between arm and waist), to a big fist at the thigh
    A_ = D['arm']; ew = 3.0 * k
    _part(C, o, [(-1.40, 1.00), (-1.80, 1.12), (-2.02, 1.55), (-2.08, 2.00), (-2.00, 2.40), (-1.90, 2.64), (-1.40, 2.66), (-1.32, 2.25), (-1.30, 1.60)], A_, 4.0, 140,
          lines=[[(-1.62, 1.72), (-1.70, 2.14)], [(-1.84, 2.46), (-1.64, 2.56), (-1.46, 2.50)]])
    _part(C, o, [(-1.94, 2.56), (-2.06, 2.86), (-2.00, 3.22), (-1.86, 3.56), (-1.42, 3.58), (-1.36, 3.10), (-1.36, 2.72), (-1.40, 2.56)], A_, 4.0, 141,
          lines=[[(-1.66, 2.66), (-1.80, 2.98)]])
    _part(C, o, [(-2.00, 2.98), (-1.88, 3.46), (-1.40, 3.48), (-1.36, 3.02)], D['leather'], 3.0, 142, lines=[[(-1.98, 3.14), (-1.37, 3.17)], [(-1.94, 3.32), (-1.38, 3.34)]])
    fist = _part(C, o, [(-1.90, 3.50), (-2.00, 3.82), (-1.94, 4.14), (-1.70, 4.30), (-1.44, 4.24), (-1.30, 3.98), (-1.36, 3.52)], A_, 3.8, 143,
                 lines=[[(-1.94, 3.86), (-1.70, 3.94), (-1.46, 3.90)], [(-1.90, 4.04), (-1.68, 4.12)], [(-1.42, 3.62), (-1.36, 3.86)]])
    for q in ([(-1.33, 1.70), (-1.34, 2.30), (-1.42, 2.62)], [(-1.38, 2.74), (-1.38, 3.10), (-1.44, 3.54)], [(-1.36, 3.60), (-1.33, 3.96), (-1.46, 4.20)]):
        C.line(spl(_P(o, q), n=5), ew, D['warm'], taper=(.35, .35), press=.2, seed=int(q[0][1] * 77), alpha=.75)          # fire light on the arm's inner edge
    # the screen-right arm: hangs from the shoulder, the elbow a little out, the forearm coming forward and the hand resting on the boy's
    # shoulder: the back of the hand on top, the fingers draping over the outside of his shoulder, the thumb lying along his collar
    _part(C, o, [(1.40, 1.00), (1.80, 1.12), (2.02, 1.55), (2.08, 2.00), (2.02, 2.40), (1.94, 2.62), (1.42, 2.64), (1.32, 2.25), (1.30, 1.60)], A_, 4.0, 150,
          lines=[[(1.62, 1.72), (1.70, 2.14)], [(1.84, 2.44), (1.64, 2.54), (1.46, 2.48)]])
    _part(C, o, [(1.96, 2.52), (2.04, 2.74), (1.98, 2.96), (1.88, 3.08), (1.50, 3.08), (1.42, 2.84), (1.44, 2.54)], A_, 4.0, 151)
    _part(C, o, [(2.02, 2.66), (1.94, 2.96), (1.46, 2.98), (1.42, 2.70)], D['leather'], 3.0, 152, lines=[[(2.00, 2.82), (1.44, 2.84)]])
    for j, x in enumerate((1.36, 1.48, 1.60, 1.72)):                                               # fingers over the outside of his shoulder
        _part(C, o, [(x - .01, 3.10), (x + .12, 3.10), (x + .10, 3.36 - .03 * j), (x + .04, 3.42 - .03 * j), (x - .03, 3.34 - .03 * j)], A_, 3.0, 160 + j, corners=(0, 1))
    _part(C, o, [(1.40, 2.98), (1.92, 2.98), (2.00, 3.10), (1.90, 3.22), (1.44, 3.22), (1.34, 3.12)], A_, 3.6, 153,
          lines=[[(1.50, 3.16), (1.62, 3.12), (1.74, 3.14), (1.86, 3.12)]])
    _part(C, o, [(1.88, 3.06), (2.10, 3.12), (2.22, 3.20), (2.18, 3.27), (2.02, 3.24), (1.86, 3.20)], A_, 3.0, 165)         # the thumb along his collar
    for q in ([(2.06, 1.70), (2.06, 2.20), (1.96, 2.58)], [(2.02, 2.80), (1.94, 3.04)], [(1.98, 3.06), (2.18, 3.18)]):
        C.line(spl(_P(o, q), n=5), ew * 1.2, D['warm'], taper=(.35, .35), press=.2, seed=int(q[0][1] * 91), alpha=.85)     # fire light down its outer edge
    # the fur mantle: a heavy dark mass over the shoulders, tufts along its top and its lower edge
    top = _P(o, [(-2.02, 1.48), (-1.86, .98), (-1.40, .68), (-.80, .55), (-.36, .48), (.36, .48), (.80, .55), (1.40, .68), (1.86, .98), (2.02, 1.48)])
    bot = _P(o, [(2.02, 1.48), (1.55, 1.50), (1.45, 1.46), (1.0, 1.38), (.45, 1.50), (-.1, 1.42), (-.62, 1.54), (-1.15, 1.42), (-1.55, 1.52), (-2.02, 1.48)])
    mant = spl(np.vstack([top, bot]), True, corners=(0, 9), n=6)
    C.fill(mant, D['fur'])
    _tufts(C, bot, 60, .28 * u, D['fur'], (0, 1), 21, jit=.5)
    _tufts(C, top, 76, .24 * u, D['fur'], lambda p: (p[0] - o['x'], -(p[1] - o['y'] - .9 * u) * 1.4 - .6 * u), 22, jit=.45)
    rr = np.random.default_rng(23); C.clip(mant)
    for kk in range(160):
        p = np.array([rr.uniform(-2.0, 2.0), rr.uniform(.5, 1.5)])
        q = _P(o, [p, p + [rr.normal(0, .06) + .06 * np.sign(p[0]), .15 + rr.uniform(0, .1)]])
        C.line(q, (2.4 + rr.uniform(0, 1.8)) * k, D['fur2'] if rr.random() < .45 else D['fur3'], taper=(.2, .8), seed=kk, alpha=.8)
    C.unclip()
    outline(C, mant, 3.2 * k, INK, 24, tremor=.4)
    # the Leviathan axe strapped over the mantle: dark haft from his lower left to the right shoulder, the ice-blue head at the top
    hA, hB = _P(o, [(-.80, 2.90)])[0], _P(o, [(.92, 1.02)])[0]; dv = (hB - hA) / np.hypot(*(hB - hA)); nv = np.array([-dv[1], dv[0]])
    haft = np.array([hA - nv * 7 * k, hB - nv * 7 * k, hB + nv * 7 * k, hA + nv * 7 * k])
    C.fill(haft, D['haft']); outline(C, haft, 2.4 * k, INK, 11)
    for t_ in (.12, .34, .62):
        c_ = hA + (hB - hA) * t_; C.fill(np.array([c_ - dv * 8 * k - nv * 8.5 * k, c_ + dv * 8 * k - nv * 8.5 * k, c_ + dv * 8 * k + nv * 8.5 * k, c_ - dv * 8 * k + nv * 8.5 * k]), '#3e2c20')
    hd = _P(o, [(.66, .80), (1.00, .58), (1.36, .40), (1.60, .62), (1.70, 1.06), (1.58, 1.48), (1.26, 1.38), (1.02, 1.24), (.78, 1.20)])
    hp = spl(hd, True, corners=(0, 3, 5, 8), n=6); C.fill(hp, D['axe'])
    C.line(spl(_P(o, [(1.42, .48), (1.60, .70), (1.66, 1.06), (1.55, 1.42)]), n=5), 3.2 * k, D['frost'], taper=(.4, .4), seed=13, alpha=.85)
    for q in ([(.90, .78), (1.28, .66)], [(.94, 1.06), (1.32, 1.00)]):
        C.line(_P(o, q), 1.7 * k, '#222a3a', taper=(.3, .3), seed=int(q[0][1] * 40), alpha=.8)
    outline(C, hp, 3.2 * k, INK, 12)
    # head: the back of the bald skull, the thick neck, the right ear, the edge of the beard
    neck = _P(o, [(-.40, .12), (.42, .12), (.52, .62), (-.50, .62)]); C.fill(neck, D['skin2'])
    bd = spl(_P(o, [(.30, .14), (.48, .20), (.56, .42), (.48, .60), (.32, .50)]), True, n=5); C.fill(bd, '#3a3632')
    _tufts(C, _P(o, [(.46, .28), (.54, .46), (.46, .60)]), 10, .12 * u, '#3a3632', (1, .7), 33, jit=.4)
    outline(C, bd, 2.4 * k, INK, 31)
    ear = spl(_P(o, [(.34, -.10), (.45, -.14), (.48, .03), (.43, .18), (.35, .16)]), True, n=5); C.fill(ear, D['skin']); outline(C, ear, 2.6 * k, INK, 34)
    sk = spl(_P(o, [(0, -.58), (.26, -.52), (.39, -.32), (.42, -.04), (.38, .16), (.24, .32), (0, .36), (-.24, .32), (-.38, .16), (-.41, -.04), (-.37, -.32), (-.25, -.52)]), True, n=8)
    C.fill(sk, D['skin']); C.clip(sk)
    band = spl(_P(o, [(-.21, .42), (-.18, .10), (-.14, -.25), (-.09, -.62), (.05, -.62), (0, -.25), (-.03, .10), (-.05, .42)]), True, n=6)
    C.fill(band, D['tat']); C.unclip()
    outline(C, sk, 4.2 * k, INK, 35)
    C.line(_P(o, [(-.18, .26), (0, .30), (.18, .26)]), 2.0 * k, INK, taper=(.3, .3), seed=36, alpha=.7)            # a fold at the nape


def atreus_back(C, o, lw=1., D=DARK):
    """Atreus from behind: brown hair drawn in strands, gathered at the back of the head into a tied tail that hangs over his fur collar,
    the fire side of his hair a shade warmer; dark green tunic, a small bow across his back"""
    k = o['u'] / 150. * lw; u = o['u']
    torso = _P(o, [(-1.02, 1.00), (-1.16, 1.8), (-1.04, 3.0), (-1.00, 4.6), (1.00, 4.6), (1.04, 3.0), (1.16, 1.8), (1.02, 1.00)])
    tp = spl(torso, True, corners=(3, 4), n=6)
    for sg in (-1, 1):
        a_ = spl(_P(o, [(sg * .98, 1.05), (sg * 1.34, 1.45), (sg * 1.42, 2.5), (sg * 1.32, 3.5), (sg * 1.04, 3.5), (sg * 1.06, 2.5), (sg * 1.04, 1.8)]), True, n=5)
        C.fill(a_, D['tunic2']); outline(C, a_, 3.0 * k, INK, 40 + sg)
    C.fill(tp, D['tunic'])
    C.fill(_P(o, [(-1.04, 3.0), (1.04, 3.0), (1.02, 3.3), (-1.02, 3.3)]), D['leather'])
    outline(C, tp, 3.4 * k, INK, 43)
    t_ = np.linspace(0, 1, 18); a0, a1 = _P(o, [(.98, .50)])[0], _P(o, [(-.94, 3.3)])[0]; dv = a1 - a0; nv = np.array([-dv[1], dv[0]]) / np.hypot(*dv)
    arc = a0 + np.outer(t_, dv) + np.outer(np.sin(t_ * math.pi), nv) * .32 * u
    C.line(np.array([a0, a1]), 1.5 * k, '#8a8070', taper=(0, 0), seed=46, alpha=.7)
    C.line(arc, 7.5 * k, '#2a180e', taper=(.25, .25), seed=44, tremor=.2); C.line(arc, 2.0 * k, '#6a4426', taper=(.4, .4), seed=45, alpha=.7)
    top = _P(o, [(-1.22, 1.14), (-.86, .68), (-.34, .54), (.34, .54), (.86, .68), (1.22, 1.14)])
    bot = _P(o, [(1.22, 1.14), (.75, 1.12), (.2, 1.22), (-.4, 1.14), (-.86, 1.22), (-1.22, 1.14)])
    col = spl(np.vstack([top, bot]), True, corners=(0, 6), n=6); C.fill(col, D['fur2'])
    _tufts(C, top, 42, .20 * u, D['fur2'], lambda p: (p[0] - o['x'], -(p[1] - o['y'] - .9 * u) - .5 * u), 47, jit=.45)
    _tufts(C, bot, 30, .18 * u, D['fur2'], (0, 1), 48, jit=.5)
    outline(C, col, 2.6 * k, INK, 53, tremor=.4)
    neck = _P(o, [(-.22, .22), (.24, .22), (.30, .62), (-.28, .62)]); C.fill(neck, D['skin2'])
    ear = spl(_P(o, [(.35, -.04), (.47, -.08), (.49, .08), (.39, .20)]), True, n=5); C.fill(ear, '#3e3436'); outline(C, ear, 2.4 * k, INK, 49)
    # hair: a ragged outline (loose tufts at the crown and the sides), strands combed back to the tie, the fire side lit
    hp = [(0, -.58), (.27, -.50), (.41, -.25), (.43, .06), (.35, .30), (.16, .42), (-.16, .42), (-.35, .30), (-.43, .06), (-.41, -.25), (-.27, -.50)]
    hd = spl(_P(o, hp), True, n=8); C.fill(hd, D['hair'])
    _tufts(C, _P(o, [(-.40, -.05), (-.36, -.36), (-.18, -.54), (.06, -.58), (.28, -.50), (.40, -.30), (.42, -.02)]), 26, .09 * u, D['hair'],
           lambda p: (p[0] - o['x'], p[1] - o['y'] + .1 * u), 54, w=.16, jit=.5)
    C.clip(hd)
    C.fill(_P(o, [(.08, -.70), (.60, -.70), (.60, .50), (.14, .50), (.20, .10), (.16, -.30)]), D['hair2'])          # the side toward the fire
    rr = np.random.default_rng(50)
    for kk in range(46):                                                                          # strands combed back to the tie
        a = rr.uniform(-2.8, -.35); p0 = np.array([math.cos(a) * .44, math.sin(a) * .58 + .04]); p1 = np.array([rr.normal(0, .025), .15])
        mid = p0 * .45 + p1 * .55 + [rr.normal(0, .035) + .05 * math.cos(a), 0]
        light = p0[0] > .05 and rr.random() < .7
        C.line(_P(o, [p0, mid, p1]), (2.0 + rr.uniform(0, 1.2)) * k, D['hair3'] if light else ('#120a04' if rr.random() < .6 else D['hair2']),
               taper=(.3, .6), press=.4, seed=kk, alpha=.9)
    C.unclip(); outline(C, hd, 3.4 * k, INK, 51)
    # the tied tail hanging over the fur collar, the tie
    tail = spl(_P(o, [(-.10, .10), (.10, .10), (.15, .34), (.12, .62), (.04, .86), (-.02, .92), (-.10, .78), (-.14, .50), (-.13, .28)]), True, n=5)
    C.fill(tail, D['hair']); C.clip(tail)
    C.fill(_P(o, [(.02, .05), (.30, .05), (.30, 1.0), (.04, 1.0)]), D['hair2'])
    for j in range(7):
        x0 = -.09 + .03 * j; C.line(_P(o, [(x0, .16), (x0 * .9 + .01, .50), (x0 * .5 - .01, .86)]), 1.8 * k, D['hair3'] if j > 3 else '#120a04', taper=(.2, .6), seed=60 + j, alpha=.85)
    C.unclip(); outline(C, tail, 2.8 * k, INK, 52)
    tie = _P(o, [(-.13, .14), (.13, .14), (.14, .25), (-.14, .25)]); C.fill(tie, '#7a5a30'); outline(C, tie, 1.8 * k, INK, 59)


def figs21():
    C = Cel(W, H)
    atreus_back(C, AT21); kratos_back(C, KR21)                     # Kratos last: his hand lies on the boy's shoulder
    L = np.zeros((PH, PW, 4), f32); L[M:M + H, M:M + W] = C.layer()
    return L


# ============================================================================================== k21: the fire
def fire21(cam, t, seed=0):
    """-> (back flames RGBA, front flames RGBA) in screen px for the camera `cam` (kr.set_kit.Cam2 of the pyre layer)"""
    cx, gy, hw, h = PY['cx'], PY['gy'], PY['hw'], PY['h']; z = cam.z
    B, F = Cel(), Cel()
    bb = cam.spt(np.array([(cx - hw + 30, h * 0 + gy - h - 10), (cx - 60, gy - h - 18), (cx + 60, gy - h - 20), (cx + hw - 20, gy - h - 10)]))
    flames(B, bb, 400 * z, t, seed + 1, pal=FP, hot=True, rows=2, spread=.12, b=.20, hz=1.0, sway=.16, lean=.03, lw=1.4, dens=1.5,
           heights=lambda u: .50 + .50 * math.sin(math.pi * min(1, max(0, u))) ** .6)
    for sg in (-1, 1):                                                                          # the ends of the stack burn high
        sb = cam.spt(np.array([(cx + sg * (hw - 8), gy - 12), (cx + sg * (hw + 10), gy - h * .6), (cx + sg * (hw - 12), gy - h - 4)]))
        flames(B, sb, 250 * z, t + .4 * sg, seed + 5 + sg, pal=FP, hot=True, rows=1, spread=.10, b=.26, hz=1.2, sway=.2, lean=.10 * sg, lw=1.3, dens=1.6)
    fb = cam.spt(np.array([(cx - hw - 8, gy - 4), (cx, gy - 2), (cx + hw + 8, gy - 4)]))
    flames(F, fb, 240 * z, t + .21, seed + 9, pal=FP, hot=False, rows=2, spread=.10, b=.24, hz=1.3, sway=.18, lean=.03, lw=1.3, dens=1.35,
           heights=lambda u: .40 + .60 * (.5 + .5 * math.sin(u * 9 + 1.3)))
    mb = cam.spt(np.array([(cx - hw + 30, gy - h * .52), (cx + hw - 30, gy - h * .52)]))
    flames(F, mb, 180 * z, t + .57, seed + 13, pal=FP, hot=True, rows=1, spread=.12, b=.30, hz=1.1, sway=.2, lean=.02, lw=1.2, dens=1.2, core=False,
           heights=lambda u: .25 + .75 * (.5 + .5 * math.sin(u * 7 + 2.1)))
    return B.layer(), F.layer()


# ============================================================================================== k23: the boy, near the lens
BOY23 = dict(x=292., y=790., u=330.)        # the back of Atreus's head in the lower-left corner of k23 (screen px at zoom 1)


def boy23():
    """the back of Atreus's head and his left shoulder, big and near the lens (sharp here: the shot defocuses it) -> premult RGBA (H, W).
    Brown hair gathered back into a tail, an ear, the fur collar, the dark green tunic.  Flat cel tones for the cold side; the shot adds
    the fire rim on his right."""
    o = BOY23; u = o['u']; k = u / 150.; C = Cel(W, H)
    sh = spl(_P(o, [(-.9, .55), (-.2, .52), (.55, .62), (1.15, .86), (1.55, 1.20), (1.70, 1.6), (-.9, 1.6)]), True, corners=(5, 6), n=6)
    C.fill(sh, '#141e18')
    col = _P(o, [(-.9, .58), (-.3, .50), (.40, .56), (1.00, .74), (1.46, 1.02)])
    C.fill(spl(np.vstack([col, _P(o, [(1.40, 1.16), (.9, .96), (.3, .84), (-.3, .80), (-.9, .86)])]), True, corners=(0, 4, 5, 9), n=6), '#2c241e')
    _tufts(C, col, 70, .14 * u, '#2c241e', lambda p: (p[0] - o['x'] - .2 * u, -(p[1] - o['y'] - 1.4 * u)), 61, jit=.5)
    _tufts(C, _P(o, [(1.40, 1.16), (.9, .96), (.3, .84), (-.3, .80), (-.9, .86)]), 40, .10 * u, '#2c241e', (0, 1), 62, jit=.5)
    outline(C, sh, 2.6 * k, INK, 63)
    neck = _P(o, [(-.20, .20), (.24, .20), (.28, .62), (-.24, .62)]); C.fill(neck, '#3a3036')
    ear = spl(_P(o, [(.36, -.06), (.48, -.10), (.51, .07), (.41, .21)]), True, n=5); C.fill(ear, '#4a3a3e'); outline(C, ear, 2.4 * k, INK, 64)
    hd = spl(_P(o, [(0, -.56), (.26, -.49), (.40, -.24), (.42, .06), (.34, .30), (.16, .42), (-.16, .42), (-.34, .30), (-.42, .06), (-.40, -.24), (-.26, -.49)]), True, n=8)
    C.fill(hd, '#2e1c10')
    rr = np.random.default_rng(65); C.clip(hd)
    for kk in range(40):
        a = rr.uniform(-2.7, -.45); p0 = np.array([math.cos(a) * .46, math.sin(a) * .58 + .04]); p1 = np.array([rr.normal(0, .03), .16])
        C.line(_P(o, [p0, p0 * .5 + p1 * .5 + [rr.normal(0, .04), 0], p1]), 2.2 * k, '#4a3020' if rr.random() < .55 else '#1a0e06', taper=(.3, .6), seed=kk, alpha=.85)
    C.unclip(); outline(C, hd, 3.4 * k, INK, 66)
    tail = spl(_P(o, [(-.08, .12), (.08, .12), (.12, .38), (.06, .70), (0, .78), (-.08, .64), (-.10, .38)]), True, n=5)
    C.fill(tail, '#2e1c10'); outline(C, tail, 2.4 * k, INK, 67)
    C.fill(_P(o, [(-.10, .12), (.10, .12), (.10, .20), (-.10, .20)]), '#5a3e22')
    return C.layer()
