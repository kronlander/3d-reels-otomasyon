"""k10: the yard without its painted rack, and the spear rack + shield as crisp cel objects in front of the wall.

Why the rack is not painted into the yard plate: the gouache repaint pass (brushes of 24 / 11 / 6 px on shafts 10 px wide) washes ink,
light side and shadow side into one flat brown, so thin things lose their edge and their form.  Here it is drawn per frame, sharp, with its own ink, a shadow side, a cast shadow on
the wall and light from the brazier / Ares / Athena.

yard()                       -> the kr.cocuk_avlu plate, same painting, rack left out, outlines anti-aliased (cache avlu_yard)
rack(X, z, rA, rB, fk)       -> (cast-shadow alpha layer, rack layer)  X = design px -> screen px, z = zoom"""
import math
import numpy as np
from motor import W, H, hizli
from motor.paint import rgb, f32, ramp, grid, fbm, repaint, smooth, mottle
from motor.ink import Cel, spl
from motor.kit import outline
from kr import cocuk_avlu as AV
from kr.set_kit import M, PW, PH

INK = '#0a070b'
TOP, BASE = AV.WALL_TOP, AV.WALL_BASE


def _cov(d, w=1.5):
    """anti-aliased step: 0 below, 1 above d = 0, with a linear edge w plate px wide"""
    return np.clip(np.asarray(d, f32) / np.float32(w) + np.float32(.5), 0, 1)


def yard():
    """kr.cocuk_avlu.yard repainted stroke for stroke (same seeds) without the rack, and with every outline as pixel coverage instead of
    a hard threshold: the wavy top of the wall and its lit cap no longer move in 1 px steps when the camera is close"""
    INK_, WALL_BASE, T, wall_top = AV.INK, AV.WALL_BASE, AV.T, AV.wall_top
    h, w = PH, PW; x, y = grid(h, w); wx, wy = x - M, y - M; top = wall_top(wx)
    gn = fbm(h, w, (160, 50, 16, 6), (1, .6, .4, .3), seed=51, aspect=3.)
    g_ = ramp(np.clip((wy - WALL_BASE) / (H - WALL_BASE + M), 0, 1), [(0, '#8a6a4a'), (.5, '#7a5a3c'), (1, '#5a4030')]); ground = g_ * (1 + .10 * gn)[..., None]
    sc = smooth(.62, .8, fbm(h, w, (90, 30), (1, .5), seed=52, aspect=4.)); ground = ground * (1 - .10 * sc)[..., None]
    wn = fbm(h, w, (120, 40, 12), (1, .5, .3), seed=53); wallc = rgb('#9a7a58') * (1 + .08 * wn)[..., None]
    alpha = _cov(wy - (top - 2)); below = _cov(wy - WALL_BASE); capc = _cov((top + 20) - wy)                       # coverage of wall + ground, ground, cap (open upward: alpha closes it)
    img = wallc * (1 - below[..., None]) + ground * below[..., None]; img = img * (1 - capc[..., None]) + rgb('#b8a284') * (1 + .06 * wn)[..., None] * capc[..., None]
    C = Cel(PW, PH); r = np.random.default_rng(5)
    for k in range(4):
        yy = top.mean() + 20 + 34 * (k + 1) + M
        if yy > WALL_BASE + M - 6: break
        C.line(np.array([(0, yy + r.normal(0, 1.2)), (PW, yy + r.normal(0, 1.2))]), 2.0, '#2a1a12', taper=(0, 0), alpha=.45, press=.5, seed=k)
        for xx in np.arange(r.uniform(0, 90), PW, 92): C.line(np.array([(xx + (k % 2) * 46, yy - 34), (xx + (k % 2) * 46 + r.normal(0, 1.5), yy)]), 1.6, '#2a1a12', taper=(.1, .1), alpha=.35, seed=int(xx) + k * 7)
    xs = np.arange(-M, W + M + 1, 6.); C.line(T(np.c_[xs, wall_top(xs) + 20]), 3.0, INK_, taper=(0, 0), press=.4, alpha=.9); C.line(T(np.c_[xs, wall_top(xs) - 1]), 2.6, INK_, taper=(0, 0), press=.4)
    for xx in np.arange(40, W, 150): C.line(T(np.array([(xx + r.normal(0, 8), wall_top(xx) - 1), (xx + r.normal(0, 8), wall_top(xx) + 20)])), 1.8, INK_, taper=(.1, .1), alpha=.7, seed=int(xx))
    C.line(T(np.array([(-M, WALL_BASE), (W + M, WALL_BASE)])), 2.6, INK_, taper=(0, 0), press=.5, alpha=.8)
    for k in range(70):
        p = np.array([r.uniform(0, W), r.uniform(WALL_BASE + 20, H + 40)]); d = r.uniform(.6, 1.) * (p[1] - WALL_BASE) / 300.
        C.line(T(np.array([p, p + [r.uniform(14, 40) * d, r.normal(0, 3)]])), 2.2 * d + .8, '#3a2618', taper=(.3, .3), alpha=.5, seed=200 + k)
    for k in range(26):
        p = T((r.uniform(0, W), r.uniform(WALL_BASE + 10, H))); s_ = r.uniform(3, 9) * (p[1] - WALL_BASE) / 250.; tt = np.linspace(0, 2 * math.pi, 10)[:-1]; P = np.c_[p[0] + s_ * np.cos(tt), p[1] + s_ * .6 * np.sin(tt)]
        C.fill(P, '#a08a6a'); C.fill(P + [0, s_ * .3], '#4a3424', .6)
    L = C.layer(PH, PW); img = hizli.ustune(img, L); am = np.maximum(alpha, L[..., 3])
    img = mottle(repaint(np.clip(img, 0, 1.2).astype(f32), (24, 11, 6), seed=54, jit=(.006, .02, .025), op=.85, dry=.12), .03, 55)
    topm = _cov((top + 6) - wy); front = _cov(wy - (top + 20)) * (1 - below)
    return np.dstack([img, am, topm, front, below, np.zeros_like(am)]).astype(f32)


def _mix(a, b, k): return np.asarray(rgb(a), float) * (1 - k) + np.asarray(rgb(b), float) * k


def rack(X, z, rA, rB, fk=1., x0=118., x1=420.):
    C, Sh = Cel(), Cel(); A = lambda *q: np.array(q, float); lum = .30 * fk
    # night wood: shade side, body, and the plane that catches the brazier (screen right)
    wd = dict(d=_mix('#110d16', '#2c0e10', .7 * rA), b=_mix('#2c2128', '#4a231c', .7 * rA), l=_mix('#7a5238', '#b0603a', .5 * rA) * (.75 + lum))
    irn = dict(d=_mix('#14141f', '#2c1014', .6 * rA), b=_mix('#343a4c', '#5a3430', .6 * rA), l=_mix('#8c98b4', '#ffb070', .75 * rA)); fire = _mix('#5f78b4', '#ff8a3c', rA); fa = .55 + .45 * rA
    cast = []
    def bar(p, q, w0, w1, sd, c=wd, lw=2.4, shadow=True, ink=True):
        p, q = A(*p), A(*q); d = (q - p) / np.hypot(*(q - p)); n = A(-d[1], d[0]); n = n if n[0] > 0 or (abs(n[0]) < 1e-6 and n[1] < 0) else -n
        if abs(d[0]) > abs(d[1]): n = A(0, -1.)
        e = lambda s: X(np.array([p + n * w0 * s, q + n * w1 * s])); P = np.vstack([e(1), e(-1)[::-1]]); C.fill(P, c['b']); C.fill(np.vstack([e(-1), e(-.25)[::-1]]), c['d']); C.fill(np.vstack([e(1), e(.52)[::-1]]), c['l'])
        if ink: outline(C, P, lw * z, INK, sd, press=.2)
        if shadow: cast.append(np.array([p + n * w0, q + n * w1, q - n * w1, p - n * w0]))
        return p, q, d, n
    by = BASE + 34
    ys = (TOP + 30, BASE - 26)
    r = np.random.default_rng(17); shafts = []
    for i in range(6):
        bx = x0 + 28 + i * (x1 - x0 - 56) / 5 + r.normal(0, 3); ln = (-.030, .045, .010, .070, -.015, .055)[i]; h = (98, 124, 106, 134, 116, 94)[i]; shafts.append((A(bx, by - 6), A(bx + ln * 330, TOP - h), i))
    for x in (x0, x1): bar((x, by), (x, TOP - 26), 9.5, 8., int(x)); C.fill(X(np.array([(x - 11, TOP - 26), (x + 11, TOP - 26), (x + 7, TOP - 36), (x - 7, TOP - 36)])), wd['b']); outline(C, X(np.array([(x - 11, TOP - 26), (x + 11, TOP - 26), (x + 7, TOP - 36), (x - 7, TOP - 36)])), 2.2 * z, INK, 5)
    bar((x0 - 20, ys[1]), (x1 + 20, ys[1]), 8, 8, 60)                                                     # lower rail stands behind the shafts, upper one in front
    for b, t, i in shafts:
        p, q, d, n = bar(b, t, 4.6, 4.2, 30 + i, lw=2.2); e = lambda s, a, k=4.6: q + d * a + n * s * k                       # ash shaft
        C.line(X(np.array([p + n * 4.4 + d * 40, q + n * 4.2 - d * 2])), 1.5 * z, fire, taper=(.4, .1), alpha=fa, seed=70 + i, press=.2)
        sk = X(np.array([e(-1.25, -4), e(1.25, -4), e(.95, 16), e(-.95, 16)])); C.fill(sk, irn['b']); outline(C, sk, 2. * z, INK, 90 + i)
        L, w = 60., 11.5; half = lambda s: [q + d * 14 + n * s * 3, q + d * 26 + n * s * w, q + d * 40 + n * s * w * .72]; tip = q + d * (14 + L)
        bl = spl(X(np.array(half(1) + [tip] + half(-1)[::-1])), True, corners=(3,), n=8); C.fill(bl, irn['d']); C.fill(np.vstack([X(np.array([q + d * 14])), spl(X(np.array(half(1) + [tip])), n=8)]), irn['l'])
        C.line(X(np.array([q + d * 14, tip - d * 4])), 1.8 * z, INK, taper=(.05, .4), seed=95 + i); outline(C, bl, 2.3 * z, INK, 100 + i); C.line(spl(X(np.array(half(1) + [tip])), n=8), 1.6 * z, fire, taper=(.3, .3), alpha=fa * .9, seed=99 + i)
    bar((x0 - 20, ys[0]), (x1 + 20, ys[0]), 8, 8, 61)
    C.line(X(np.array([(x0 - 18, ys[0] - 7), (x1 + 18, ys[0] - 7)])), 1.8 * z, fire, taper=(.1, .1), alpha=fa * .8, seed=62)
    for x in (x0, x1):                                                                                  # rope lashings at the joints
        for y in ys:
            for k in range(3): C.line(X(np.array([(x - 11, y - 9 + 8 * k), (x + 11, y - 13 + 8 * k)])), 4.4 * z, INK, taper=(0, 0)); C.line(X(np.array([(x - 10, y - 9 + 8 * k), (x + 10, y - 13 + 8 * k)])), 2.4 * z, _mix('#6a5644', '#a86a44', .6 * rA), taper=(0, 0))
    # the round shield leaning at its foot: bronze rim, dark red field, ox-hide lambda (Laconia's letter), convex light
    c = A(x1 + 78, BASE - 14); a = np.linspace(0, 2 * math.pi, 73)[:-1]; el = lambda rx, ry, ox=0, oy=0: X(np.c_[c[0] + ox + rx * np.cos(a), c[1] + oy + ry * np.sin(a)])
    R = el(80, 86); cast.append(np.c_[c[0] + 80 * np.cos(a), c[1] + 86 * np.sin(a)])
    C.fill(R, _mix('#4a3622', '#7a4422', .6 * rA)); C.clip(R); C.fill(el(80, 86, -20, 10), _mix('#1c141a', '#34141a', .6 * rA)); C.unclip()
    F = el(66, 71); C.fill(F, _mix('#3a1418', '#6a1c18', .6 * rA)); C.clip(F); C.fill(el(66, 71, -22, 12), _mix('#1a0c14', '#340e14', .6 * rA)); C.fill(el(26, 30, 28, -26), _mix('#6a3028', '#b84a2c', .6 * rA), .8)
    lam = np.array([(0, -.62), (.54, .50), (.33, .50), (0, -.20), (-.33, .50), (-.54, .50)]) * 74 + c; C.fill(X(lam), _mix('#5e4a34', '#a8683a', .6 * rA)); C.unclip(); outline(C, X(lam), 2. * z, INK, 52)
    outline(C, F, 2.2 * z, INK, 51); outline(C, R, 3.2 * z, INK, 50); ar = np.linspace(-1.35, .55, 26); C.line(X(np.c_[c[0] + 74 * np.cos(ar), c[1] + 80 * np.sin(ar)]), 3.2 * z, _mix('#c89a5a', '#ffb868', rA) * (.8 + .2 * fk), taper=(.4, .5), alpha=.95, seed=53)
    aa = np.linspace(-2.7, -1.2, 20); C.line(X(np.c_[c[0] + 78 * np.cos(aa), c[1] + 84 * np.sin(aa)]), 2.2 * z, fire, taper=(.4, .4), alpha=fa, seed=54)
    # shadow on the wall: thrown left and down by the brazier
    xs = np.arange(-60, 700, 8.); wall = np.vstack([np.c_[xs, AV.wall_top(xs) + 20], np.array([(700., BASE + 6), (-60., BASE + 6)])]); Sh.clip(X(wall))
    for q in cast: Sh.fill(X(q + [-15., 9.]), '#ffffff')
    Sh.unclip(); return Sh.layer()[..., 3], C.layer()
