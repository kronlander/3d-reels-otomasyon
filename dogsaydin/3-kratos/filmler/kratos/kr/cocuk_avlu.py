"""k10 set: a Spartan training yard at night, seen low from behind young Kratos.  Painted gouache plates (cached), lit per frame:
the plate is an ALBEDO painting; the shot multiplies it by light maps (moon fill, the brazier, Ares's red fire, Athena's white-gold).

Design space = frame px at camera rest (1920 x 1080); plates carry the set_kit margin M on every side (PH, PW).
    sky()       -> (PH, PW, 3)  night clouds (albedo-ish, already moonlit; the shot adds the gods' glow through DENS)
    yard()      -> (PH, PW, 8)  rgb albedo, alpha (wall + rack + ground; 0 = sky), and masks: top (wall coping), front (wall face),
                                 ground, rack
    dens()      -> (PH, PW)     cloud density (where the gods' light catches the clouds)
"""
import numpy as np, math, cv2
from motor import W, H, hizli
from motor.paint import rgb, f32, ramp, grid, fbm, repaint, smooth, mottle
from motor.ink import Cel, spl
from motor.kit import outline, mask_of
from motor.comp import blur
from kr.set_kit import M, PW, PH

INK = '#17131a'
WALL_TOP, WALL_BASE = 606., 760.              # design y of the coping and the foot of the wall
BRAZ = np.array([1655., 872.])                 # brazier foot (design px)


def T(P): return np.asarray(P, float) + [M, M]


def wall_top(x):
    x = np.asarray(x, float)
    return WALL_TOP + 4 * np.sin(x * .013 + 1.) + 3 * np.sin(x * .041) + 7 * np.exp(-((x - 300) / 60.) ** 2) * 0


def sky():
    h, w = PH, PW; x, y = grid(h, w); X, Y = x / w, y / h
    n = fbm(h, w, (420, 160, 60, 22), (1, .6, .35, .18), seed=41, aspect=2.2)
    g = ramp(np.clip(Y * 1.05 + .10 * n, 0, 1), [(0, '#0b0e1c'), (.30, '#141a30'), (.52, '#1e2844'), (.60, '#2a3656'), (1, '#33405e')])
    d = dens_raw(h, w)
    cl = ramp(np.clip(d, 0, 1), [(0, '#0c1020'), (.5, '#26304e'), (1, '#4a5a82')])
    g = g * (1 - .75 * d[..., None]) + cl * .75 * d[..., None]
    moon = np.exp(-(((X - .55) / .30) ** 2 + ((Y - .05) / .22) ** 2))         # moonlit cloud edges toward the top centre
    g = g + (moon * d)[..., None] * rgb('#5a6ea8') * .35
    g = repaint(np.clip(g, 0, 1.2), (36, 16, 8), seed=42, jit=(.004, .02, .02))
    return blur(g, 1.2)


def dens_raw(h=PH, w=PW):
    x, y = grid(h, w); Y = y / h
    n = fbm(h, w, (300, 120, 46, 18), (1, .65, .4, .2), seed=43, aspect=2.6)
    d = smooth(-.05, .55, n + .25 * np.sin(x / w * 7 + 1.) * .3 - .15 * Y)
    return d.astype(f32)


def dens():
    return blur(dens_raw(), 3.)


# ------------------------------------------------------------------------------------------------ yard pieces (plate px)
def rack(C, x0=118., x1=420.):
    """a wooden spear rack against the wall: two posts, two rails, six spears leaning, a round shield at its foot"""
    wood, wood_d, wood_l = '#6a4a30', '#3a2618', '#9a7048'
    by = WALL_BASE + 30
    for x in (x0, x1):
        P = np.array([T((x - 9, by)), T((x - 7, WALL_TOP - 20)), T((x + 7, WALL_TOP - 20)), T((x + 9, by))]); C.fill(P, wood)
        C.fill(np.array([P[0], P[1], (P[1] + P[2]) / 2, (P[0] + P[3]) / 2]), wood_d); outline(C, P, 2.4, INK, int(x))
    for yy in (WALL_TOP + 26, WALL_BASE - 30):
        P = np.array([T((x0 - 16, yy - 7)), T((x1 + 16, yy - 7)), T((x1 + 16, yy + 7)), T((x0 - 16, yy + 7))]); C.fill(P, wood)
        C.fill(np.array([P[0], P[1], P[1] + [0, 4], P[0] + [0, 4]]), wood_l); outline(C, P, 2.2, INK, int(yy))
    r = np.random.default_rng(7)
    for i in range(6):
        bx = x0 + 22 + i * (x1 - x0 - 44) / 5 + r.normal(0, 4); lean = r.uniform(-.05, .09)
        b = T((bx, by - 4)); t = T((bx + lean * 330, WALL_TOP - 150 - r.uniform(0, 40)))
        d = (t - b) / np.hypot(*(t - b)); nrm = np.array([-d[1], d[0]]); w = 5.
        sh = np.array([b + nrm * w, t + nrm * w, t - nrm * w, b - nrm * w]); C.fill(sh, '#5a3a22'); C.fill(np.array([b + nrm * w, t + nrm * w, t, b]), '#8a603c')
        outline(C, sh, 1.8, INK, 30 + i)
        L = 46; bw = 9; tip = t + d * L
        bl = spl(np.array([t + nrm * 3, t + d * L * .3 + nrm * bw, tip, t + d * L * .3 - nrm * bw, t - nrm * 3]), True, (2,), n=5)
        C.fill(bl, '#7a6040'); C.fill(np.array([t, tip, t + d * 14 + nrm * bw]), '#b89a64'); outline(C, bl, 1.8, INK, 40 + i)
    c = T((x1 + 70, WALL_BASE - 10)); tt = np.linspace(0, 2 * math.pi, 64)
    S = np.c_[c[0] + 78 * np.cos(tt), c[1] + 84 * np.sin(tt)]; C.fill(S, '#6a4a26'); C.clip(S)
    C.fill(np.c_[c[0] - 20 + 78 * np.cos(tt), c[1] + 84 * np.sin(tt)], '#3a2814'); C.unclip()
    C.line(np.c_[c[0] + 66 * np.cos(tt), c[1] + 72 * np.sin(tt)], 2.0, INK, taper=(0, 0), alpha=.6)
    lam = np.array([(0, -.6), (.5, .45), (.31, .45), (0, -.18), (-.31, .45), (-.5, .45)]) * 70 + c; C.fill(lam, '#5a1410', .9)
    outline(C, S, 2.6, INK, 50)


def yard():
    h, w = PH, PW; x, y = grid(h, w); wx, wy = x - M, y - M
    top = wall_top(wx)
    # ground: packed earth, darker and coarser toward the lens
    gn = fbm(h, w, (160, 50, 16, 6), (1, .6, .4, .3), seed=51, aspect=3.)
    g_ = ramp(np.clip((wy - WALL_BASE) / (H - WALL_BASE + M), 0, 1), [(0, '#8a6a4a'), (.5, '#7a5a3c'), (1, '#5a4030')])
    ground = g_ * (1 + .10 * gn)[..., None]
    sc = smooth(.62, .8, fbm(h, w, (90, 30), (1, .5), seed=52, aspect=4.)); ground = ground * (1 - .10 * sc)[..., None]
    # wall: mud brick with a stone coping
    wn = fbm(h, w, (120, 40, 12), (1, .5, .3), seed=53)
    wallc = rgb('#9a7a58') * (1 + .08 * wn)[..., None]
    cop = (wy >= top - 2) & (wy < top + 20)
    img = np.where((wy > WALL_BASE)[..., None], ground, wallc)
    img = np.where(cop[..., None], rgb('#b8a284') * (1 + .06 * wn)[..., None], img)
    alpha = (wy >= top - 2).astype(f32)
    C = Cel(PW, PH); r = np.random.default_rng(5)
    for k in range(4):                                                   # brick courses
        yy = top.mean() + 20 + 34 * (k + 1) + M
        if yy > WALL_BASE + M - 6: break
        C.line(np.array([(0, yy + r.normal(0, 1.2)), (PW, yy + r.normal(0, 1.2))]), 2.0, '#2a1a12', taper=(0, 0), alpha=.45, press=.5, seed=k)
        for xx in np.arange(r.uniform(0, 90), PW, 92): C.line(np.array([(xx + (k % 2) * 46, yy - 34), (xx + (k % 2) * 46 + r.normal(0, 1.5), yy)]), 1.6, '#2a1a12', taper=(.1, .1), alpha=.35, seed=int(xx) + k * 7)
    xs = np.arange(-M, W + M + 1, 6.); C.line(T(np.c_[xs, wall_top(xs) + 20]), 3.0, INK, taper=(0, 0), press=.4, alpha=.9)
    C.line(T(np.c_[xs, wall_top(xs) - 1]), 2.6, INK, taper=(0, 0), press=.4)
    for xx in np.arange(40, W, 150): C.line(T(np.array([(xx + r.normal(0, 8), wall_top(xx) - 1), (xx + r.normal(0, 8), wall_top(xx) + 20)])), 1.8, INK, taper=(.1, .1), alpha=.7, seed=int(xx))
    C.line(T(np.array([(-M, WALL_BASE), (W + M, WALL_BASE)])), 2.6, INK, taper=(0, 0), press=.5, alpha=.8)
    for k in range(70):                                                  # scuffs and footprints in the earth
        p = np.array([r.uniform(0, W), r.uniform(WALL_BASE + 20, H + 40)]); d = r.uniform(.6, 1.) * (p[1] - WALL_BASE) / 300.
        C.line(T(np.array([p, p + [r.uniform(14, 40) * d, r.normal(0, 3)]])), 2.2 * d + .8, '#3a2618', taper=(.3, .3), alpha=.5, seed=200 + k)
    for k in range(26):                                                  # pebbles
        p = T((r.uniform(0, W), r.uniform(WALL_BASE + 10, H))); s_ = r.uniform(3, 9) * (p[1] - WALL_BASE) / 250.
        tt = np.linspace(0, 2 * math.pi, 10)[:-1]; P = np.c_[p[0] + s_ * np.cos(tt), p[1] + s_ * .6 * np.sin(tt)]
        C.fill(P, '#a08a6a'); C.fill(P + [0, s_ * .3], '#4a3424', .6)
    rack(C)
    L = C.layer(PH, PW); img = hizli.ustune(img, L)
    am = np.maximum(alpha, L[..., 3])
    rk = Cel(PW, PH); rack(rk); rm = rk.layer(PH, PW)[..., 3]
    img = repaint(np.clip(img, 0, 1.2).astype(f32), (24, 11, 6), seed=54, jit=(.006, .02, .025), op=.85, dry=.12)
    img = mottle(img, .03, 55)
    topm = (cop & (wy < top + 6)).astype(f32)
    front = ((wy >= top + 20) & (wy <= WALL_BASE)).astype(f32)
    grd = (wy > WALL_BASE).astype(f32)
    return np.dstack([img, am, topm, front, grd, rm]).astype(f32)


# ------------------------------------------------------------------------------------------------ the brazier (per frame, screen px)
BRZ = dict(dark='#2a160c', base='#7a4a22', lit='#c8803a', hot='#ffd27a', ink='#1b0d10')


def brazier(C, P, s=1.):
    """tripod brazier; P = screen foot point, s = scale.  -> fire base polyline (screen px)"""
    fx, fy = P; b = lambda x, y: (fx + x * s, fy + y * s)
    for (a, c_) in (((-62, 0), (-30, -128)), ((62, 0), (30, -128)), ((0, 8), (0, -128))):
        q = spl(np.array([b(*a), b((a[0] + c_[0]) * .5 + (4 if a[0] > 0 else -4), (a[1] + c_[1]) * .5), b(*c_)]), n=6)
        T_ = np.gradient(q, axis=0); T_ /= np.hypot(*T_.T)[:, None] + 1e-9; Nn = np.c_[-T_[:, 1], T_[:, 0]]; wd = 5 * s
        leg = np.vstack([q + Nn * wd, (q - Nn * wd)[::-1]]); C.fill(leg, BRZ['dark'] if a[0] != 0 else BRZ['base']); outline(C, leg, 2.0 * s, BRZ['ink'], int(a[0]) + 70)
    tt = np.linspace(math.pi, 2 * math.pi, 30)
    rimc = np.array(b(0, -150)); rx, ry = 92 * s, 20 * s
    bowl = np.vstack([np.c_[rimc[0] + rx * np.cos(tt[::-1]), rimc[1] - ry * np.sin(tt[::-1]) * 0],
                      spl(np.array([b(92, -150), b(70, -112), b(0, -98), b(-70, -112), b(-92, -150)]), n=8)])
    bowl = spl(np.array([b(-94, -150), b(-78, -116), b(0, -100), b(78, -116), b(94, -150)]), n=8)
    bowl = np.vstack([bowl, np.array([b(94, -150), b(-94, -150)])])
    C.fill(bowl, BRZ['base']); C.clip(bowl); C.fill(np.array([b(-100, -160), b(-20, -160), b(-30, -90), b(-100, -90)]), BRZ['dark'])
    C.fill(np.array([b(40, -160), b(100, -160), b(100, -90), b(60, -90)]), BRZ['lit']); C.unclip(); outline(C, bowl, 2.6 * s, BRZ['ink'], 77)
    E = np.c_[rimc[0] + rx * np.cos(np.linspace(0, 2 * math.pi, 50)), rimc[1] + ry * np.sin(np.linspace(0, 2 * math.pi, 50))]
    C.fill(E, '#5a1408'); C.fill(np.c_[rimc[0] + rx * .8 * np.cos(np.linspace(0, 2 * math.pi, 40)), rimc[1] + 2 * s + ry * .6 * np.sin(np.linspace(0, 2 * math.pi, 40))], '#ff8a2a')
    C.line(E, 2.6 * s, BRZ['hot'], taper=(0, 0), alpha=.8); outline(C, E, 2.2 * s, BRZ['ink'], 78)
    a = np.linspace(math.pi * 1.1, math.pi * 1.9, 11)
    return np.c_[rimc[0] + rx * .8 * np.cos(a), rimc[1] + 2 * s + ry * .4 * np.sin(a)], rimc
