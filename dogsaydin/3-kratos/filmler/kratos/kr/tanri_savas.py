"""k13 set: a battlefield at dusk.  Low camera; the sun is down behind the barbarian king (screen left), the sky a smoky dusk with
heavy smoke banks lit from below; a low ridge, distant smoke columns, banners and broken spears, fallen shapes far away (dark lumps
only, no gore), trampled earth in front.  All plates painted (motor.paint.repaint / clouds.Sky.paint) and cached (cache/k13_*.npy).
Plates are set_kit margin plates (PH, PW): screen (x, y) at frame start = plate (x + M, y + M).

Also Kratos's kneeling lower body (belt, skirt, thighs) for the posed bust (`lower`), drawn with the same cel planes as his torso."""
import math
import numpy as np, cv2, cairo
from motor import W, H, hizli
from motor.paint import rgb, f32, ramp, fbm, smooth, repaint, mottle, grid
from motor.ink import Cel, spl
from motor.kit import outline
from motor import clouds
from motor.fx_core import h1
M = 48                                                       # side / bottom margin of the plates
TOP = 330                                                    # extra sky above the frame: the camera tilts up during the shot
PW, PH = W + 2 * M, H + TOP + M                              # plate pixel (u, v) = world (u - M, v - TOP)
from kr import kratos_geo as G
from kr import kratos as KR

HZ = 655.                                                    # horizon (world y)
SUN = (840., 655.)                                           # the sun, on the horizon just right of the king's legs
INK = '#1b0d10'


def _xy():
    y, x = np.mgrid[0:PH, 0:PW].astype(f32); return x - M, y - TOP


# ------------------------------------------------------------------ sky
def sky():
    """-> (rgb plate, cloud coverage)"""
    x, y = _xy(); n = fbm(PH, PW, (380, 140), (1, .5), 5, aspect=2.6)
    g = ramp(np.clip((y + TOP + 30 * n) / (HZ + TOP), 0, 1.3), [(0, '#191216'), (.30, '#2c1e24'), (.55, '#4e3638'), (.72, '#7a4a44'), (.86, '#b0604a'), (.95, '#d8855a'), (1.0, '#e9a06a'), (1.3, '#c97a52')])
    sun = np.exp(-(((x - SUN[0]) / 360.) ** 2 + ((y - SUN[1]) / 130.) ** 2)); g = g + sun[..., None] * (rgb('#ffe2b0') - g) * .9
    sun2 = np.exp(-(((x - SUN[0]) / 900.) ** 2 + ((y - SUN[1]) / 420.) ** 2)); g = g + sun2[..., None] * (rgb('#d07850') - g) * .35
    S = clouds.Sky(PH, PW, g, light=(-.45, .55, -.35), seed=13)
    low = ('#d88c62', '#9a5644', '#5e3538', '#33202a')
    mid = ('#a8664e', '#6a3e3c', '#3e2630', '#24161e')
    S.bank(1320 + M, 690 + TOP, 1100, 300, low, '#b06a50', seed=3, detail=1.0, foot=.30, rim='#ffd7a0', rim_amt=1., lit=.16, half=.30)
    S.bank(150 + M, 700 + TOP, 800, 260, low, '#b06a50', seed=4, detail=1.0, foot=.30, rim='#ffe0b0', rim_amt=1., lit=.16, half=.30)
    base = S.paint(3, amt=.8).astype(f32); cov = np.clip(S.cov, 0, 1)
    # hanging smoke ceiling: masses painted upright then flipped, lit from below by the sun
    D = clouds.Sky(PH, PW, rgb('#1a1216'), light=(-.40, -.75, .45), seed=17, layered=True)
    Tf = ('#8a5246', '#583436', '#36222a', '#22161c'); Tm = ('#6a3e3a', '#40272c', '#271a20', '#181015'); Tn = ('#4e302e', '#2e1e22', '#1c1216', '#100a0d')
    B = PH + 40
    for xw, w_, h_, T, mm, sd in ((350, 1100, 560, Tf, '#3a2428', 21), (1500, 1200, 520, Tf, '#3a2428', 23), (-60, 900, 430, Tm, '#24161c', 25),
                                  (900, 1000, 400, Tm, '#24161c', 26), (1950, 900, 450, Tm, '#24161c', 27), (300, 1000, 250, Tn, '#140c10', 31), (1500, 1100, 230, Tn, '#140c10', 33)):
        D.bank(xw + M, B, w_, h_, T, mm, seed=sd, detail=.65, tiers=2, levels=2, pool=0., foot=.14, lit=.10, half=.26, rim='#e8a070', rim_amt=.8)
    L = D.layer(D.paint(5, amt=.7)); L = L[::-1].copy()
    img = hizli.ustune(base, L)
    cov = np.clip(np.maximum(cov * .85, L[..., 3]), 0, 1)
    return np.dstack([img, cov]).astype(f32)


def sky2():
    """k13 sky for the low close framing -> (rgb plate, cloud coverage).  The dusk burns low on the LEFT (behind the king, so he
    reads dark against it); a heavy hanging smoke ceiling closes the sky over the right half, where the rip opens later."""
    x, y = _xy(); n = fbm(PH, PW, (380, 140), (1, .5), 5, aspect=2.6)
    g = ramp(np.clip((y + TOP + 30 * n) / (HZ + TOP), 0, 1.3), [(0, '#1e1418'), (.30, '#34222a'), (.55, '#5a3a3c'), (.72, '#8a5246'), (.86, '#c06a4a'), (.95, '#e08a5a'), (1.0, '#eca46c'), (1.3, '#c97a52')])
    SUNL = (470., 700.)
    sun = np.exp(-(((x - SUNL[0]) / 420.) ** 2 + ((y - SUNL[1]) / 170.) ** 2)); g = g + sun[..., None] * (rgb('#ffe6b8') - g) * .95
    sun2 = np.exp(-(((x - SUNL[0]) / 1000.) ** 2 + ((y - SUNL[1]) / 640.) ** 2)); g = g + sun2[..., None] * (rgb('#e0885a') - g) * .55
    S = clouds.Sky(PH, PW, g, light=(.45, .55, -.35), seed=13)
    low = ('#e89a6a', '#a85e48', '#663a3a', '#3a222c')
    S.bank(1450 + M, 700 + TOP, 1100, 300, low, '#b06a50', seed=3, detail=1.0, foot=.30, rim='#ffd7a0', rim_amt=1., lit=.16, half=.30)
    S.bank(80 + M, 720 + TOP, 700, 200, low, '#c07a58', seed=4, detail=1.0, foot=.30, rim='#fff0c8', rim_amt=1., lit=.16, half=.30)
    base = S.paint(3, amt=.8).astype(f32); cov = np.clip(S.cov, 0, 1)
    D = clouds.Sky(PH, PW, rgb('#1a1216'), light=(.40, -.75, .45), seed=17, layered=True)
    Tf = ('#9a5a48', '#603838', '#3a242c', '#24161c'); Tm = ('#6a3e3a', '#40272c', '#271a20', '#181015'); Tn = ('#4e302e', '#2e1e22', '#1c1216', '#100a0d')
    B = PH + 40
    for xw, w_, h_, T, mm, sd in ((1350, 1300, 760, Tf, '#3a2428', 21), (1900, 1000, 700, Tm, '#24161c', 23), (900, 900, 560, Tm, '#24161c', 25),
                                  (1300, 1200, 420, Tn, '#140c10', 26), (2000, 900, 520, Tn, '#140c10', 27), (-100, 900, 300, Tf, '#3a2428', 31), (300, 700, 190, Tm, '#24161c', 33)):
        D.bank(xw + M, B, w_, h_, T, mm, seed=sd, detail=.65, tiers=2, levels=2, pool=0., foot=.14, lit=.10, half=.26, rim='#e8a070', rim_amt=.8)
    L = D.layer(D.paint(5, amt=.7)); L = L[::-1].copy()
    img = hizli.ustune(base, L)
    cov = np.clip(np.maximum(cov * .85, L[..., 3]), 0, 1)
    return np.dstack([img, cov]).astype(f32)


# ------------------------------------------------------------------ far: ridge, smoke columns, banners, spears, fallen shapes
def far():
    """RGBA: low ridge silhouettes in haze, distant battle debris, painted smoke columns"""
    x, y = _xy(); r = np.random.default_rng(41)
    C = Cel(PW, PH, -M, -TOP)
    def ridge(base, amp, seed, col):
        xs = np.linspace(-M - 20, W + M + 20, 90); n = fbm(1, 90, (14, 5), (1, .4), seed)[0]
        top = base - amp * (.55 + .45 * n) - 18 * np.sin(xs / 260. + seed)
        P = np.vstack([np.c_[xs, top], [(W + M + 20, H + M + 10), (-M - 20, H + M + 10)]]); C.fill(P, col); return np.c_[xs, top]
    ridge(HZ + 8, 40, 2, '#5a3a3e'); ridge(HZ + 22, 26, 5, '#45303a')
    # distant spears, banners on poles, standing at angles; tiny fallen shapes (dark lumps)
    for i in range(70):
        bx = r.uniform(-40, W + 40); by = HZ + 18 + r.uniform(0, 40); ln = r.uniform(18, 55) * (1 + (by - HZ) / 60); a = math.radians(r.uniform(-28, 28)) - math.pi / 2
        C.line(np.array([(bx, by), (bx + math.cos(a) * ln, by + math.sin(a) * ln)]), r.uniform(1., 2.2), '#2a1c22', taper=(0, .6), seed=i)
        if r.random() < .16:
            tx, ty = bx + math.cos(a) * ln, by + math.sin(a) * ln; fl = r.uniform(10, 22)
            C.fill(np.array([(tx, ty), (tx - fl, ty + fl * .15), (tx - fl * .8, ty + fl * .5), (tx, ty + fl * .45)]), '#5a1e1e' if r.random() < .6 else '#3a2a24', .9)
    for i in range(46):
        bx = r.uniform(-40, W + 40); by = HZ + 30 + r.uniform(0, 50); w = r.uniform(12, 30) * (1 + (by - HZ) / 80)
        C.fill(spl(np.array([(bx - w, by), (bx - w * .5, by - w * .32), (bx + w * .3, by - w * .28), (bx + w, by)]), True, n=4), '#231820', .95)
    L = C.rgba()
    # haze over the ridge: lighter toward the sun
    hz = np.exp(-(((x - SUN[0]) / 700.) ** 2)) * .55 + .25
    col = rgb('#8a5246') * (1 - hz[..., None]) + rgb('#d88c62') * hz[..., None]
    L[..., :3] = L[..., :3] * (1 - .45 * L[..., 3:4]) + col * .45 * L[..., 3:4]
    # painted smoke columns rising from the far field, leaning left
    sm = np.zeros((PH, PW), f32); n = fbm(PH, PW, (90, 36, 14), (1, .5, .3), 9, aspect=.5)
    for cx_, h_, w_ in ((1520, 420, 60), (1760, 300, 45), (240, 330, 50), (980, 260, 34)):
        up = np.clip((HZ + 20 - y) / h_, 0, 1.2); xc = cx_ - 120 * up ** 1.4; wd = w_ * (1 + 2.6 * up)
        sm = np.maximum(sm, np.exp(-((x - xc) / wd) ** 2) * smooth(0, .08, up) * (1 - smooth(.7, 1.15, up)) * (.55 + .35 * n))
    sc = rgb('#3a262a') * (1 - smooth(HZ - 300, HZ, y)[..., None]) + rgb('#7a4a40') * smooth(HZ - 300, HZ, y)[..., None]
    a = np.clip(sm, 0, .85)[..., None]
    out = L[..., :3] + sc * a * (1 - L[..., 3:4]); al = L[..., 3:4] + a * (1 - L[..., 3:4])
    g = np.dstack([out / np.maximum(al, 1e-4), al])
    pr = repaint(np.clip(g[..., :3], 0, 1), (10, 5), seed=7, mask=al[..., 0])
    g[..., :3] = pr * al
    g[..., 3:4] = al
    return g.astype(f32)


# ------------------------------------------------------------------ mid ground: the earth he kneels on, broken spears, a shield
def ground():
    x, y = _xy(); n = fbm(PH, PW, (160, 60, 20), (1, .5, .3), 51, aspect=3.)
    v = np.clip((y - HZ) / (H - HZ), 0, 1)
    g = ramp(v + .08 * n, [(0, '#5e3e3e'), (.25, '#4a3032'), (.6, '#36242a'), (1, '#24181e')])
    sunl = np.exp(-(((x - SUN[0]) / 520.) ** 2)) * (1 - v) ** 1.5
    g = g + sunl[..., None] * rgb('#c06a4a') * .35
    for i in range(14):                                                    # ruts / scuffs
        r = np.random.default_rng(100 + i); yy = HZ + 40 + r.uniform(0, 400); xx = r.uniform(-100, W)
        g = g * (1 - .12 * np.exp(-((y - yy - (x - xx) * .08) / (5 + (yy - HZ) * .03)) ** 2) * smooth(xx - 80, xx, x) * smooth(xx + 600, xx + 300, x))[..., None]
    a = smooth(HZ + 4, HZ + 16, y)
    C = Cel(PW, PH, -M, -TOP); r = np.random.default_rng(7)
    for i in range(26):                                                    # broken spears stuck in the earth, nearer = bigger
        by = HZ + 30 + (r.uniform(0, 1) ** 1.4) * 330; k = .5 + (by - HZ) / 200; bx = r.uniform(-60, W + 60)
        if 900 < bx < 1500 and by > 760: continue
        ln = r.uniform(60, 160) * k; a_ = math.radians(r.uniform(-35, 35)) - math.pi / 2
        tip = np.array([bx + math.cos(a_) * ln, by + math.sin(a_) * ln])
        C.line(np.array([(bx, by), tip]), 2.6 * k, '#1c1216', taper=(0, .15), seed=i)
        C.line(np.array([(bx - 1.2 * k, by), tip - [1.2 * k, 0]]), 1. * k, '#8a5a48', taper=(.2, .4), seed=i + 50, alpha=.6)
        if r.random() < .45:
            d = (tip - [bx, by]) / ln; nn = np.array([-d[1], d[0]])
            C.fill(np.array([tip, tip + d * 14 * k + nn * 4 * k, tip + d * 26 * k, tip + d * 14 * k - nn * 4 * k]), '#3a3438')
        else:
            C.fill(np.array([tip + [-3 * k, 2 * k], tip + [3 * k, -2 * k], tip + [5 * k, 3 * k]]), '#1c1216')
    for (sx, sy, sr) in ((380, 900, 70), (1640, 820, 46)):                 # fallen round shields, tilted
        a_ = np.linspace(0, 2 * math.pi, 40)[:-1]; P = np.c_[sx + sr * np.cos(a_), sy + sr * .38 * np.sin(a_)]
        C.fill(P, '#4a2e24'); C.fill(np.c_[sx + sr * .55 * np.cos(a_), sy + sr * .21 * np.sin(a_) - 2], '#7a5232'); outline(C, P, 2.4, INK, seed=3)
        C.line(np.c_[sx + sr * np.cos(a_[22:36]), sy + sr * .38 * np.sin(a_[22:36]) - 2], 2.0, '#c08050', taper=(.3, .3), seed=4, alpha=.7)
    L = C.rgba()
    img = hizli.ustune(g, L)
    img = repaint(np.clip(img, 0, 1), (16, 8, 4), seed=9)
    img = mottle(img, .03, 5)
    return np.dstack([img * a[..., None], a]).astype(f32)


# ------------------------------------------------------------------ foreground: out of focus spear, rubble, grass
def fg():
    C = Cel(PW, PH, -M, -TOP)
    C.fill(np.array([(1900, 1130), (1945, 1130), (1838, 420), (1820, 424)]), '#140c0f')                 # a broken spear, right edge
    C.fill(np.array([(1820, 424), (1838, 420), (1848, 380), (1836, 370), (1824, 394)]), '#140c0f')
    C.fill(spl(np.array([(-60, 1130), (-60, 980), (60, 940), (200, 960), (330, 1010), (420, 1130)]), True, n=6), '#120a0d')       # rubble, low left
    r = np.random.default_rng(3)
    for i in range(40):
        bx = r.uniform(-40, 520); by = 1000 + r.uniform(-20, 60); ln = r.uniform(30, 90)
        C.line(np.array([(bx, by), (bx + r.uniform(-20, 20), by - ln)]), r.uniform(2, 5), '#140b0e', taper=(0, .9), seed=i)
    L = C.rgba()
    from motor.comp import blur
    return blur(L, 6.)


# ------------------------------------------------------------------ Kratos: kneeling lower body (belt, skirt, thighs)
PALK = dict(cloth='#7a2a22', cloth_dk='#4a1612', gold='#b08a44', gold_lt='#f0c870', leather='#4a2a1c', leather_lt='#8a5a3a')


def _with_op(C, op, fn): C.ctx.save(); C.ctx.set_operator(op); fn(); C.ctx.restore()


def mesh_cel(C, Mm, Nn, bp, Lc, t0, t1, base, shade_m, lite, ink, lw, seed, clip=None):
    """fill + hard shadow + lit plane + ink outline for one mesh, like kr.kratos does for the torso"""
    P_ = bp.P3(Mm); S_ = G.mesh_sil(P_)
    if S_ is None: return None
    C.fill(S_, base); C.clip(S_)
    Nc = bp.Rn(Nn, Mm); sh, li = G.raster_regions([(P_, Nc[..., 2], Nc @ Lc, False)], t0, t1)
    if sh: _with_op(C, cairo.OPERATOR_MULTIPLY, lambda: C.fill(sh, shade_m, evenodd=True))
    if li: _with_op(C, cairo.OPERATOR_COLOR_DODGE, lambda: C.fill(li, lite, evenodd=True))
    C.unclip(); outline(C, S_, lw, ink, seed=seed)
    return S_


def lower(d, bp, L, skin=0., k=1., seed=0, front_mask=None):
    """-> (behind RGBA, front RGBA): thighs (behind the torso), skirt + belt (over the torso bottom)"""
    Lc = L['kv']; t0, t1 = L['t0'], L['t1']; shade_m = KR.C3(L['shade']); lite = np.clip(1 - 1 / np.maximum(np.array(L['gain'], f32), 1.), 0, .95)
    sk = KR.lit(L, KR.mixc(KR.MAT['tan'], KR.MAT['ash'], skin)); ink = KR.C3(L['line'])
    Cb = Cel()
    from kr.tanri_kit import tube
    for sd in (-1, 1):                                                       # kneeling: thighs forward to the knees, shins folded back under
        Pt = np.array([(sd * 1.0, -8.2, -.35), (sd * 1.45, -8.9, .55), (sd * 1.95, -9.35, 1.45), (sd * 2.2, -9.5, 2.0)])
        Ps = np.array([(sd * 2.25, -9.95, 2.05), (sd * 2.2, -10.25, 1.0), (sd * 2.05, -10.35, -.1), (sd * 1.9, -10.3, -.8)])
        for P, rr, sdd in ((Ps, [.70, .64, .55, .46], 14), (Pt, [1.05, 1.08, .98, .84], 10)):
            Mm, Nn = tube(P, rr)
            mesh_cel(Cb, Mm, Nn, bp, Lc, t0, t1, sk, shade_m, lite, ink, 4.6 * k, seed + sdd + sd)
        kc = bp.P3(np.array([(sd * 2.25, -9.55, 2.75)]))[0]; rr = .30 * bp.fx.s       # kneecap accent
        Cb.line(np.array([kc + (-rr, -rr * .3), kc + (0, -rr * .7), kc + (rr, -rr * .3)]), 2.4 * k, ink, taper=(.3, .3), seed=seed + 60 + sd)
    # skirt: superellipse slices just outside the torso, flaring to the hem
    ys = np.linspace(-6.25, -9.55, 30)[:, None]; ph = np.linspace(-math.pi * .62, math.pi * .62, 60)[None]
    yy = np.repeat(ys, ph.shape[1], 1); pp = np.repeat(ph, ys.shape[0], 0)
    T = G.torso_pt(pp, np.maximum(yy, -8.)); fl = 1.05 + .16 * smooth(-6.5, -9.5, yy)
    Ms = np.stack([T[..., 0] * fl, yy, (T[..., 2] - (-.5)) * (fl + .05) + (-.5) + .06 + .5 * smooth(-7.5, -9.5, yy)], -1)
    Ns = -G._normals(Ms)
    if np.mean(Ns[..., 2]) < 0: Ns = -Ns
    Cf = Cel()
    cl = KR.lit(L, PALK['cloth'])
    S_ = mesh_cel(Cf, Ms, Ns, bp, Lc, t0, t1, cl, shade_m, lite, ink, 4.6 * k, seed + 20)
    if S_ is not None:
        Cf.clip(S_)
        for j, xx in enumerate(np.linspace(-1.3, 1.3, 7)):                   # folds
            q = np.array([(xx * 1.0, -6.6, 0.), (xx * 1.1, -7.8, 0.), (xx * 1.18, -9.4, 0.)])
            q[:, 2] = np.interp(q[:, 0], [-2, 0, 2], [-.2, .45, -.2]) + .55 * smooth(-7.5, -9.5, q[:, 1])
            Cf.line(spl(bp.P3(q), n=6), 2.6 * k, ink, taper=(.4, .3), press=.35, seed=seed + 30 + j, alpha=.8)
        hem = Ms[-1, 4:-4]; Cf.line(bp.P3(hem + [0, .12, .02]), .10 * bp.fx.s, KR.lit(L, PALK['gold']), taper=(.05, .05), press=.1, seed=seed + 40)
        Cf.unclip()
    # belt band with gold studs
    bt = Ms[:4, 2:-2].copy(); bt[..., 2] += .03; bt[..., 1] = np.linspace(-6.15, -6.55, 4)[:, None]
    P_b = bp.P3(bt); top, bot = P_b[0], P_b[-1]
    belt = np.vstack([top, bot[::-1]])
    Cf.fill(belt, KR.lit(L, PALK['leather'])); outline(Cf, belt, 3.4 * k, ink, seed=seed + 50)
    for q in np.linspace(.15, .85, 5):
        i = int(q * (bt.shape[1] - 1)); c = bp.P3(bt[1:3, i].mean(0)[None])[0]; rr = .09 * bp.fx.s
        a_ = np.linspace(0, 2 * math.pi, 12)[:-1]; Cf.fill(np.c_[c[0] + rr * np.cos(a_), c[1] + rr * .8 * np.sin(a_)], KR.lit(L, PALK['gold']))
        Cf.fill(np.c_[c[0] + rr * .5 * np.cos(a_) - rr * .2, c[1] + rr * .4 * np.sin(a_) - rr * .25], KR.lit(L, PALK['gold_lt']), .8)
    F = Cf.layer()
    if front_mask is not None: F = F * (1 - front_mask[..., None])
    return Cb.layer(), F
