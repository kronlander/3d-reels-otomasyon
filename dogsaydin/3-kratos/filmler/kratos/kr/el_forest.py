"""k5 helper: the out-of-focus northern forest behind the hand, a painted gouache plate (cache it as float16).
Low winter sun at the upper right behind the pines, cold blue shade, sunlit snow, long shadows toward the camera.
plate() -> float32 (PH, PW, 3), the screen sees its centre 1920 x 1080 at zoom 1.  SUN = sun in plate px."""
import numpy as np, math, cv2
from motor import W, H, hizli
from motor.paint import rgb, f32, grid, fbm, ramp, repaint, smooth, mottle
from motor.ink import Cel, spl
from motor.comp import blur, screen, radial, bokeh, shaft
from motor.kit import zoomblur

PW, PH = 2112, 1188
OX, OY = (PW - W) // 2, (PH - H) // 2
SUN = (1560. + OX, 300. + OY)
GROUND = 650. + OY                     # where the forest floor meets the far trees


def mix(a, b, t): a = rgb(a) if isinstance(a, str) else a; b = rgb(b) if isinstance(b, str) else b; return a * (1 - t) + b * t


def pine(C, x, yb, ht, wd, r, body, snow, snow_sh, rimc=None, ra=0., lean=0., sa=1.):
    """one spruce: trunk, drooping branch tiers with snow on their tops (sun behind, to the right).  sa = how thick the snow lies"""
    C.fill(np.array([(x - wd * .035, yb), (x - wd * .02, yb - ht * .9), (x + wd * .02, yb - ht * .9), (x + wd * .035, yb)]), body)
    n = int(9 + 4 * r.random()); top = yb - ht
    for i in range(n):
        q = (i + 1) / n; y = top + ht * .92 * q ** 1.05; hw = wd * .5 * (.12 + .88 * q ** .85) * r.uniform(.85, 1.1); th = ht * .16 * (.5 + .5 * q)
        cx = x + lean * (1 - q) * ht; dr = th * r.uniform(.35, .6)
        L = np.array([(cx - hw, y + dr), (cx - hw * .55, y + dr * .15), (cx - hw * .2, y - th * .55), (cx, y - th * .9), (cx + hw * .2, y - th * .55), (cx + hw * .55, y + dr * .15), (cx + hw, y + dr)])
        lo = [(cx + hw * (1 - 2 * k / 6.), y + dr * (.6 + .4 * math.sin(k * 2.3 + i)) - th * .12 * (k % 2)) for k in range(7)]
        P = spl(np.vstack([L, lo]), True, corners=(0, 6), n=5); C.fill(P, body)
        if snow is not None and sa > 0:
            top_ = np.array([(cx - hw * .92, y + dr * .82), (cx - hw * .5, y + dr * .05 - th * .05), (cx - hw * .18, y - th * .58), (cx, y - th * .86), (cx + hw * .2, y - th * .56), (cx + hw * .55, y + dr * .02), (cx + hw * .95, y + dr * .85)])
            low = np.array([(cx + hw * .5, y + dr * .25 + th * .10), (cx + hw * .1, y - th * .32), (cx - hw * .25, y - th * .2), (cx - hw * .6, y + dr * .4)])
            ref = np.array([top_[5], top_[4], top_[2], top_[1]]); low = ref + (low - ref) * sa * r.uniform(.6, 1.1)
            C.fill(spl(np.vstack([top_, low]), True, corners=(0, 6), n=5), snow_sh)
            C.fill(spl(np.array([top_[3], top_[4], top_[5], top_[6], top_[6] * .5 + low[0] * .5, low[0], low[1]]), True, corners=(0, 3), n=5), snow)
        if rimc is not None and ra > 0:
            C.line(np.array([(cx, y - th * .9), (cx + hw * .2, y - th * .58), (cx + hw * .6, y + dr * .1), (cx + hw * 1.0, y + dr * 1.0)]), 2.5 + wd * .006, rimc, taper=(.3, .3), alpha=ra, seed=i)


def plate(seed=3):
    x, y = grid(PH, PW); r = np.random.default_rng(seed); sx, sy = SUN
    d = np.sqrt((x - sx) ** 2 + ((y - sy) * 1.15) ** 2)
    # sky: cold blue-grey above, warm haze round the low sun
    img = ramp(y / PH, [(0, '#6f7f9e'), (.30, '#97a5be'), (.52, '#c3c8d4'), (.62, '#d6d2cc')])
    g = np.exp(-(d / 560) ** 1.3)[..., None]; img = img * (1 - g * .9) + rgb('#ffdcaa') * g * .9; g2 = np.exp(-(d / 150) ** 1.5)[..., None]; img = img * (1 - g2) + rgb('#fff4e0') * g2
    # far forest wall in haze, lit from behind
    C = Cel(PW, PH)
    for k in range(80):
        tx = r.uniform(-40, PW + 40); hz = r.uniform(220, 420); fd = np.exp(-(abs(tx - sx) / 650) ** 2)
        pine(C, tx, GROUND + r.uniform(-10, 20), hz, hz * r.uniform(.40, .55), r, tuple(mix('#64728f', '#a8a0a2', .5 * fd)), tuple(mix('#a7b3c9', '#ecd8bc', fd)), tuple(mix('#7a88a6', '#b6a8a4', fd)), sa=.5)
    L = blur(C.layer(PH, PW), 2.5); img = hizli.ustune(img, L)
    hz = np.exp(-((y - GROUND + 80) / 200) ** 2)[..., None] * .35; img = img * (1 - hz) + rgb('#c9cfdc') * hz
    # the snow floor: blue shade, warm where the sun skims it
    gr = smooth(GROUND - 30, GROUND + 40, y)[..., None]; fl = ramp(np.clip((y - GROUND) / (PH - GROUND), 0, 1), [(0, '#d3d9e6'), (.35, '#aebbd4'), (1, '#8395b8')])
    warm = np.exp(-(np.abs(x - sx + 120) / 480) ** 1.6)[..., None] * (1 - smooth(GROUND, PH + 200, y))[..., None]; fl = fl * (1 - warm * .6) + rgb('#ffe0b8') * warm * .6
    img = img * (1 - gr) + fl * gr
    # mid forest: dark backlit spruces, snow on their tiers in shade, a warm edge toward the sun
    C = Cel(PW, PH); trunks = []
    xs = list(np.linspace(-60, PW + 60, 17) + r.normal(0, 50, 17))
    for k, tx in enumerate(xs):
        if abs(tx - sx) < 150: continue
        z = r.uniform(.2, 1); ht = 760 + 560 * z; yb = GROUND + 40 + 150 * z; trunks.append((tx, yb, z))
        fd = np.exp(-(abs(tx - sx) / 500) ** 2)
        body = tuple(mix(mix('#3a475e', '#1e2a35', z), '#5e5a68', .35 * fd)); sn = tuple(mix('#8ea0bf', '#a9b8d2', .3 * z)); ss = tuple(mix('#5c6f94', '#4d6086', z))
        pine(C, tx, yb, ht, ht * r.uniform(.34, .42), r, body, sn, ss, '#ffd6a0', .35 + .5 * fd, lean=r.normal(0, .015), sa=.40)
    lay = C.layer(PH, PW)
    # long blue shadows of the trunks running toward the camera
    S = Cel(PW, PH)
    for tx, yb, z in trunks:
        dx = (tx - sx) / 700.; ln = 700 + 300 * z; w0 = 18 + 40 * z
        S.fill(np.array([(tx - w0, yb), (tx + w0, yb), (tx + w0 * 2.6 + dx * ln, yb + ln), (tx - w0 * 2.6 + dx * ln, yb + ln)]), '#6a7ea6', .6)
    sl = blur(S.layer(PH, PW), 7); sl = sl * (smooth(GROUND, GROUND + 60, y))[..., None]
    img = hizli.ustune(img, sl); img = hizli.ustune(img, lay)
    # shafts from the sun through the trunks
    for k, (a, wd, am) in enumerate(((2.25, .08, .20), (2.55, .06, .16), (1.95, .05, .14), (2.80, .045, .10), (2.40, .03, .12))):
        L_ = 2600; p0 = np.array([sx, sy]); u = np.array([math.cos(a), math.sin(a)]); nrm = np.array([-u[1], u[0]])
        q = [p0 + nrm * 20, p0 - nrm * 20, p0 + u * L_ - nrm * L_ * wd, p0 + u * L_ + nrm * L_ * wd]
        m = shaft(PH, PW, q, 30, seed + k, .5); img = screen(img, (m * am)[..., None] * rgb('#ffe2b0'))
    g3 = np.exp(-(d / 260) ** 1.4)[..., None]; img = screen(img, g3 * rgb('#ffe8c0') * .45)
    # defocus, then gouache over the soft forms
    sg = np.exp(-(d / 700) ** 1.5)[..., None]; img = img * (.70 + .30 * sg) * (1 - .10 * (1 - sg) * rgb('#40301a'))         # cold, darker away from the sun
    img = blur(img, 10.0)
    img = repaint(img, (18, 9), seed=seed, density=.7, op=.5, jit=(.008, .018, .02), dry=.10)
    img = blur(img, 1.4); img = mottle(img, .014, seed + 4)
    # bokeh: sun through the branches, a few glints on the snow
    B = np.zeros((PH, PW, 3), f32)
    for k in range(46):
        if k < 30: px, py = sx + r.normal(-40, 300), sy + r.normal(60, 170); a = .55 * np.exp(-(np.hypot(px - sx, py - sy) / 420) ** 2) + .04
        else: px, py = r.uniform(0, PW), r.uniform(GROUND + 40, PH); a = .06 + .20 * np.exp(-(abs(px - sx) / 500) ** 2)
        rr = r.uniform(8, 24); cv2.circle(B, (int(px * 4), int(py * 4)), int(rr * 4), (a, a * .90, a * .74), -1, cv2.LINE_AA, 2)
    img = img + bokeh(B, 2.5) * .6
    return np.clip(img, 0, 1.6).astype(f32)
