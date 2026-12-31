"""The defocused backgrounds of the two mirror close-ups, the same clearing and the same pyre as k21 (kr/odun_set.py),
seen past the hand (k22) and behind the old face (k23).  Painted gouache plates, out of focus, cached as float16 by the shots.

    plate22()        -> (PH22, PW22, 3)  the pyre on the right where k5 had its sun; dark pines, blue snow, fire light on the floor
    fire22(f, z, ..) -> per-frame defocused flames of that pyre (half-res, soft), to lay over the plate
    plate23()        -> (PH23, PW23, 3)  night pines behind Kratos, the fire off-screen right warming their right sides
The k22 plate has k5's size and centre (kr/el_forest: 2112 x 1188, the screen sees its centre at zoom 1) so k22 can move it with
k5's own camera."""
import math
import numpy as np, cv2
from motor import W, H, hizli
from motor.paint import rgb, f32, grid, fbm, ramp, repaint, smooth, mottle
from motor.ink import Cel, spl
from motor.comp import blur, bokeh, screen
from motor.fx_fire import flames
from kr.el_forest import pine
from kr.odun_set import FP, mix, hexs

PW22, PH22 = 2112, 1188
OX22, OY22 = (PW22 - W) // 2, (PH22 - H) // 2
G22 = 690. + OY22                                         # far edge of the snow floor (plate px)
PYRE22 = dict(cx=1610. + OX22, gy=800. + OY22, hw=330., h=230.)   # the pyre seen past the hand (plate px)
FIRE22 = (PYRE22['cx'], PYRE22['gy'] - PYRE22['h'] - 60.)        # centre of its light


def plate22(seed=31):
    x, y = grid(PH22, PW22); r = np.random.default_rng(seed); fx, fy = FIRE22; cx, gy, hw, h = PYRE22['cx'], PYRE22['gy'], PYRE22['hw'], PYRE22['h']
    d = np.sqrt(((x - fx) / 1.0) ** 2 + ((y - fy) * 1.15) ** 2)
    img = ramp(y / PH22, [(0, '#0e1426'), (.35, '#172038'), (.55, '#222e4c'), (.60, '#2c3a5c')])
    g = np.exp(-(d / 620) ** 1.4)[..., None]; img = img * (1 - g * .85) + rgb('#7e3c28') * g * .85
    # far pines in haze, the ones near the fire warm
    C = Cel(PW22, PH22)
    for k in range(60):
        tx = r.uniform(-40, PW22 + 40); hz = r.uniform(300, 520); wa = math.exp(-((tx - fx) / 520.) ** 2)
        pine(C, tx, G22 + r.uniform(-10, 20), hz, hz * r.uniform(.40, .52), r, hexs(mix('#1c2640', '#3a2224', .7 * wa)), hexs(mix('#3a4a72', '#c07a50', .9 * wa)),
             hexs(mix('#28365a', '#5a3430', .7 * wa)), sa=.5)
    L = blur(C.layer(PH22, PW22), 2.5); img = hizli.ustune(img, L)
    hz = np.exp(-((y - G22 + 60) / 180) ** 2)[..., None] * .30; img = img * (1 - hz) + rgb('#2e3c62') * hz
    # snow floor: blue in the dusk, a pool of fire light round the pyre
    gr = smooth(G22 - 30, G22 + 40, y)[..., None]; fl = ramp(np.clip((y - G22) / (PH22 - G22), 0, 1), [(0, '#4a5a88'), (.4, '#3c4c78'), (1, '#2e3c64')])
    wp = np.exp(-(((x - cx) / 620.) ** 2 + ((y - gy) / 170.) ** 2))[..., None]
    fl = fl * (1 - wp * .75) + mix('#b06a4c', '#e8a47c', np.clip(wp * 1.4 - .3, 0, 1)) * wp * .75
    img = img * (1 - gr) + fl * gr
    # mid pines, dark, their fire side lit (none in front of the pyre)
    C = Cel(PW22, PH22)
    for tx in list(np.linspace(-80, 1080, 7) + r.normal(0, 50, 7)) + [2020 + r.normal(0, 30)]:
        z = r.uniform(.2, 1); ht = 820 + 520 * z; yb = G22 + 60 + 160 * z; wa = math.exp(-((tx - fx) / 900.) ** 2)
        pine(C, tx, yb, ht, ht * r.uniform(.34, .42), r, hexs(mix('#141b2a', '#0c111c', z)), hexs(mix('#3a4a70', '#c47a4e', .9 * wa)), hexs(mix('#28344f', '#22283c', z)),
             '#ffb070', .6 * wa, lean=r.normal(0, .015), sa=.45)
    L = C.layer(PH22, PW22); img = hizli.ustune(img, L)
    # the pyre: a dark stack of logs, the pale wrapped body on top, lit from the flames below (they are drawn per frame over it)
    C = Cel(PW22, PH22)
    C.fill(np.array([(cx - hw, gy), (cx - hw + 10, gy - h), (cx + hw - 6, gy - h - 6), (cx + hw, gy)]), '#24140f')
    for k in range(6):
        yy_ = gy - h / 6 * (k + .5); C.line(np.array([(cx - hw - 10, yy_), (cx + hw + 10, yy_ + r.normal(0, 3))]), 7, '#5a2a18', taper=(0, 0), seed=k, alpha=.7)
    y0 = gy - h - 4
    top = [(cx - 280, y0), (cx - 290, y0 - 34), (cx - 266, y0 - 66), (cx - 228, y0 - 76), (cx - 190, y0 - 62), (cx - 150, y0 - 80), (cx - 80, y0 - 92),
           (cx + 10, y0 - 84), (cx + 90, y0 - 80), (cx + 180, y0 - 64), (cx + 250, y0 - 58), (cx + 286, y0 - 74), (cx + 300, y0 - 10)]
    S = spl(np.array(top + [(cx + 280, y0 + 10), (cx - 264, y0 + 10)]), True, corners=(0, 12), n=8)
    C.fill(S, '#8c7a72'); C.clip(S)
    C.fill(np.array([(cx - 320, y0 - 40), (cx + 320, y0 - 30), (cx + 320, y0 + 14), (cx - 320, y0 + 14)]), '#c88a6c', .45)
    C.fill(np.array([(cx - 320, y0 - 110), (cx + 320, y0 - 110), (cx + 320, y0 - 64), (cx - 320, y0 - 72)]), '#6e6480', .7)
    C.unclip()
    L = C.layer(PH22, PW22); img = hizli.ustune(img, L)
    g2 = np.exp(-(d / 300) ** 1.3)[..., None]; img = screen(img, g2 * rgb('#e8945e') * .20)
    # defocus, then gouache over the soft forms
    img = blur(img, 14.0)
    img = repaint(img, (18, 9), seed=seed, density=.7, op=.45, jit=(.008, .018, .02), dry=.10)
    img = blur(img, 1.4); img = mottle(img, .014, seed + 4)
    # bokeh: sparks over the fire, glints of fire light on the snow
    B = np.zeros((PH22, PW22, 3), f32)
    for k in range(52):
        if k < 34: px, py = fx + r.normal(-30, 260), fy + r.normal(-120, 220); a = .28 * np.exp(-(np.hypot(px - fx, py - fy + 80) / 460) ** 2) + .04; c = (a, a * .66, a * .40)
        else: px, py = r.uniform(0, PW22), r.uniform(G22 + 40, PH22); a = .05 + .18 * np.exp(-(abs(px - cx) / 500) ** 2); c = (a, a * .72, a * .50)
        rr = r.uniform(8, 26); cv2.circle(B, (int(px * 4), int(py * 4)), int(rr * 4), c, -1, cv2.LINE_AA, 2)
    img = img + bokeh(B, 2.5) * .6
    return np.clip(img, 0, 1.6).astype(f32)


def fire22(f, seed=7):
    """the pyre's flames for frame f, drawn at half resolution in PLATE px / 2 and defocused -> (PH22//2, PW22//2, 3) light"""
    t = (f // 2) / 12.; q = 2; cx, gy, hw, h = (PYRE22[k] / q for k in ('cx', 'gy', 'hw', 'h'))
    C = Cel(PW22 // q, PH22 // q, ss=1)
    flames(C, np.array([(cx - hw + 20, gy - h - 4), (cx, gy - h - 14), (cx + hw - 10, gy - h - 4)]), 196, t, seed, pal=FP, hot=True, rows=2, spread=.12, b=.22,
           hz=1.0, sway=.16, lean=-.04, ink=False, dens=1.4, heights=lambda u: .55 + .45 * math.sin(math.pi * min(1, max(0, u))) ** .6)
    flames(C, np.array([(cx - hw - 6, gy - 2), (cx + hw + 6, gy - 2)]), 124, t + .3, seed + 3, pal=FP, hot=False, rows=2, spread=.10, b=.24, hz=1.3, sway=.18,
           ink=False, dens=1.3)
    L = C.rgba()
    return bokeh(L[..., :3], 13.0, ca=.6), bokeh(L[..., 3:4], 13.0, ca=0.)[..., 0]


# ============================================================================================== k23: behind the old face
PAD23 = 1.12                                              # as k6: the plate is 12 % bigger than the frame


def _pine23(m, x, y, h, w, r):
    """one pine silhouette as stacked drooping tiers into mask m (uint8, 4-bit subpixel)"""
    tiers = int(7 + h / 70)
    for i in range(tiers):
        u = i / (tiers - 1); ty = y - h * (.08 + .92 * u); bw = w * (1 - u) ** .9 * (.55 + .45 * r.random()) + 6
        top = ty - h * .16; P = np.array([(x, top), (x + bw * .55, ty - h * .03), (x + bw, ty + h * .03), (x + bw * .4, ty + h * .015), (x, ty + h * .05),
                                          (x - bw * .4, ty + h * .015), (x - bw, ty + h * .03), (x - bw * .55, ty - h * .03)])
        cv2.fillPoly(m, [np.round(P * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    cv2.rectangle(m, (int((x - 5) * 16), int((y - h * .1) * 16)), (int((x + 5) * 16), int(y * 16)), 255, -1, cv2.LINE_AA, 4)


def plate23(seed=41):
    """night sky, three depths of snowy pines heavily out of focus, the fire off-screen right: a warm glow on the right edge, the trees'
    right sides and the snow lit orange, the left side cold blue (the same build as k6's forest, turned to night)"""
    h, w = int(H * PAD23), int(W * PAD23); x, y = grid(h, w); X, Y = x / w, y / h
    n = fbm(h, w, (260, 90), (1, .5), seed=seed)
    g = ramp(np.clip(Y + .1 * n, 0, 1), [(0, '#151e38'), (.45, '#26345a'), (.75, '#34446c'), (1, '#42527a')])
    fire = np.exp(-(((X - 1.10) / .40) ** 2 + ((Y - .62) / .38) ** 2))                                  # the pyre off frame right
    g = g * (1 - .45 * fire[..., None]) + fire[..., None] * rgb('#c0603a') * .70 + (fire ** 4)[..., None] * rgb('#ffc080') * .35
    r = np.random.default_rng(4)
    for depth, (cnt, hh, ww, col, snowc, y0) in enumerate(((22, (300, 520), (70, 120), '#2a3656', '#4a5a84', .66), (14, (520, 820), (110, 170), '#18203a', '#3a4a74', .82),
                                                          (8, (800, 1250), (170, 260), '#0c111e', '#2e3c60', 1.02))):
        m = np.zeros((h, w), np.uint8)
        for i in range(cnt):
            px = r.uniform(-.05, 1.05) * w
            if depth == 2 and .30 < px / w < .72: px = r.choice((r.uniform(-.05, .28), r.uniform(.74, 1.05))) * w      # keep his silhouette clear
            _pine23(m, px, y0 * h + r.uniform(-30, 30), r.uniform(*hh), r.uniform(*ww), r)
        nz = fbm(h, w, (40, 14), (1, .6), seed=70 + depth)
        A = m.astype(f32) / 255.; ys = np.roll(A, 10, 0); top = np.clip(A - ys, 0, 1)                        # snow on the upper sides of the tiers
        S = np.clip(cv2.GaussianBlur(top, (0, 0), 6) * 3. * (.6 + .6 * nz), 0, 1) * A
        warm = np.clip(fire * 1.6, 0, 1)[..., None]
        layer = rgb(col) * (1 - S[..., None]) + (rgb(snowc) * (1 - warm) + rgb('#e09060') * warm) * S[..., None]
        xs = np.clip(A - np.roll(A, 8, 1), 0, 1); side = cv2.GaussianBlur(xs, (0, 0), 5)[..., None] * warm   # their right edges catch the fire
        layer = layer * (1 - side * .6) + rgb('#ff9a5a') * side * .6
        haze = .50 - .2 * depth; sky = g.copy()
        layer = layer * (1 - haze) + sky * haze
        b = (5, 11, 22)[depth]; A = cv2.GaussianBlur(A, (0, 0), b); layer = cv2.GaussianBlur(layer, (0, 0), b)
        g = g * (1 - A[..., None]) + layer * A[..., None]
    ground = smooth(.86, 1., Y); gc = rgb('#3a4a74') * (1 - fire[..., None]) + rgb('#d08058') * fire[..., None]
    g = g * (1 - ground[..., None] * .5) + ground[..., None] * gc * .5
    img = repaint(np.clip(g, 0, 1.2), (30, 14, 8), seed=9)
    B = np.zeros((h, w, 3), f32)                                                                        # out-of-focus sparks near the fire side
    for k in range(30):
        px, py = r.uniform(.62, 1.05) * w, r.uniform(.10, .80) * h; a = .30 * float(np.exp(-((px / w - 1.05) / .30) ** 2)) + .03
        rr = r.uniform(7, 22); cv2.circle(B, (int(px * 4), int(py * 4)), int(rr * 4), (a, a * .62, a * .32), -1, cv2.LINE_AA, 2)
    return np.clip(img + bokeh(B, 2.5) * .6, 0, 1.4).astype(f32)
