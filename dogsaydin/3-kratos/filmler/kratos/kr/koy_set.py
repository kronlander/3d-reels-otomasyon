"""koy_set: the Greek hill village that burns behind Kratos in k3 (and, if wanted, the city of k18).

village() has the interface of kr.set_village.village(): (RGBA stack (PH, PW, 12) far | mid | near, fires, lights), same stand and projection.
Two slopes climb left and right of a dark valley (the place of his head).  By hand: a ruin with its roof fallen in (left), a two-storey house with
a gallery and an outside stair, burning hardest (right), their neighbours, trees; a small temple burns on the hill at the right; the far houses
are seeded.  extra() gives what k3 uses on top: fire-lit share per band (flicker), and per fire a mask of what stands in front of it."""
import math
import numpy as np, cv2
from motor.paint import rgb, f32, smooth, fbm, ramp, repaint, mottle, grid
from motor.ink import Cel, spl
from .set_kit import M, PW, PH
from . import koy_kit as K, koy_ev as EV, koy_agac as AG
from .koy_kit import proj, kpx, EYE, CX, CY, FOC, INK, Q
from .koy_ev import House, stick, blob, ragged

BANDS = ((52., 1e9), (30., 52.), (0., 30.))
TX, TY = 27.5, 88.                                                # the temple


def ground(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); s = np.clip((y - 26) / 74., 0, 1.25) ** 1.25
    side = .10 * np.clip(np.abs(x) - 7, 0, None) * np.clip((y - 8) / 16, 0, 1)
    hill = 4.5 + 20.5 * np.exp(-((x - 30) / 23.) ** 2) + 17.5 * np.exp(-((x + 50) / 27.) ** 2) + 9 * smooth(45, 95, np.abs(x))
    return .015 * y + np.minimum(side, 4.) * (1 - .6 * np.clip(s, 0, 1)) + hill * s


# ------------------------------------------------------------------------------------------------------------------ layout
def heroes():
    g = ground; H = lambda *a, **k: House(*a, ground=g, **k)
    return [
        # left: the ruin (fire inside the shell), a tall neighbour behind, a dark tiled roof in front
        H(-14.6, 21.5, 8.6, 6.4, 1, .10, 'gx', .52, col=1, burn=.85, pw=1.35, sd=3, h=3.5, name='ruin', ops=[(1.7, 0, 1.15, 2.1, 'arch', 1.), (4.6, .95, .85, 1.1, 'win', 1.), (7.0, .95, .85, 1.1, 'win', .9)], side_ops=[(2.0, 1.0, .8, 1.1, 'win', .9), (4.6, 1.0, .8, 1.1, 'win', .8)], stone=.75),
        H(-8.6, 33., 6.0, 6.0, 2, -.10, 'gx', .36, burn=.0, sd=8, name='tall_l', ops=[(1.4, 0, 1.1, 2.05, 'door', 0), (4.2, 1.0, .8, 1.1, 'win', 0), (1.5, 3.7, .8, 1.15, 'win', 0), (4.3, 3.7, .8, 1.15, 'win', 0)]),
        H(-9.1, 13.4, 5.6, 4.6, 1, .22, 'gx', .42, sd=21, h=2.5, z=-1.0, name='roof_l', stone=.5),
        # right: the house that burns hardest
        H(14.1, 21.0, 7.6, 6.4, 2, -.13, 'gx', .44, burn=1.0, pw=1.75, sd=5, h=5.6, name='big', stone=.55,
          ops=[(1.25, 0, 1.15, 2.15, 'arch', 1.), (3.7, .95, .85, 1.15, 'win', 1.), (1.2, 3.3, .85, 1.25, 'win', 1.), (3.1, 2.95, .95, 1.95, 'door', 1.), (5.0, 3.3, .85, 1.25, 'win', .95), (6.7, 3.3, .8, 1.2, 'win', .8)],
          side_ops=[(1.6, 3.3, .8, 1.2, 'win', 1.), (4.4, 3.3, .8, 1.2, 'win', .9), (3.2, .95, .8, 1.15, 'win', .9)], ex=[('balcony', -3.4, 1.9, 2.92, 1.1, 1), ('pots', 2.4, .5, 3)]),
        H(7.6, 30.5, 6.2, 5.6, 1, .16, 'gy', .46, sd=14, h=3.3, name='gable_r', ops=[(1.5, 0, 1.1, 2.05, 'door', 0), (4.4, 1.0, .85, 1.1, 'win', 0)], stone=.6),
        H(18.5, 35., 7.4, 6., 2, .08, 'hip', .40, burn=.55, sd=9, name='tall_r', stone=.4),
        H(9.4, 13.6, 4.8, 4.2, 1, -.25, 'gx', .40, sd=25, h=2.2, z=-1.15, name='roof_r', stone=.5),
        # mid field
        H(2.2, 41., 6.4, 5.6, 1, -.12, 'gx', .40, sd=31, name='m1'), H(-2.6, 34., 5.4, 5., 1, .14, 'flat', sd=33, name='m0'),
        H(12.6, 43., 6.4, 6., 2, .10, 'gx', .42, burn=.75, sd=35, name='m2'), H(-15.8, 41., 7., 6., 1, .05, 'gx', .44, col=1, burn=.6, sd=37, h=3.4, name='m3'),
        H(-24., 36., 7., 6., 2, .16, 'hip', .4, sd=39, name='m4'), H(28., 41., 7., 6., 1, -.1, 'gx', .46, col=1, burn=.6, sd=41, h=3.6, name='m5'),
        H(-7.4, 47., 6., 5.4, 2, .1, 'gy', .45, sd=43, name='m6'), H(20.6, 49., 6., 5.4, 1, -.1, 'flat', sd=45, name='m7'), H(-23., 48., 6.4, 5.6, 1, .1, 'gx', .44, sd=47, name='m8'), H(6.4, 49.5, 5.6, 5., 1, .1, 'hip', .44, sd=49, name='m9'),
        H(-32., 46., 7., 6., 1, .1, 'gx', .44, burn=.5, sd=51, name='m10'), H(35., 47., 6.4, 5.6, 2, -.12, 'gx', .42, sd=53, name='m11')]


def far_houses(seed=6):
    r = np.random.default_rng(seed); out = []; pts = []
    for _ in range(900):
        y = r.uniform(54, 104); x = r.uniform(-.98, .98) * y
        if abs(x - TX) < 13 and y > 72: continue
        if any((x - a) ** 2 / (7.4 + .02 * y) ** 2 + (y - b) ** 2 / 25. < 1 for a, b in pts): continue
        pts.append((x, y)); st = 1 + (r.random() < .38); out.append(House(x, y, r.uniform(5, 7.6), r.uniform(4.6, 6.2), st, r.uniform(-.25, .25), str(r.choice(['gx', 'gx', 'gy', 'hip', 'flat'])), r.uniform(.34, .5), sd=int(100 + len(out)), ground=ground, name='far'))
        if len(out) >= 64: break
    def near(px, py): return int(np.argmin([(h.x - px) ** 2 + (h.y - py) ** 2 for h in out]))
    for px, py, b, col in ((-40, 62, .75, 1), (-24, 60, .6, 0), (-52, 84, .7, 0), (-30, 92, .6, 1), (44, 60, .7, 1), (55, 86, .7, 0), (-3, 80, .4, 0)):
        h = out[near(px, py)]; h.burn = b; h.col = col
        if col: h.roof = 'gx'; h.rh = h.pitch * h.d / 2
    return out


def trees():
    """(kind, x, y, height or size, seed, flag)"""
    T = [('c', -8.55, 24.2, 9.6, 1, 0), ('c', -10.0, 26.0, 7.8, 2, 1), ('c', 10.55, 25.6, 8.2, 3, 2), ('c', 24.0, 27.5, 9.0, 4, 0), ('o', -21.5, 28.5, 1.2, 5, 0), ('c', 11.6, 36.5, 8.6, 6, 0), ('c', 4.9, 37.5, 8.0, 7, 0), ('c', -13.0, 38.2, 9., 8, 0),
         ('o', 6.3, 26.5, .85, 9, 0), ('c', -19.8, 45., 9., 10, 0), ('c', 24.6, 44., 9., 11, 0), ('o', -4.2, 40., 1., 12, 0), ('c', 1.0, 47., 8.5, 13, 0)]
    r = np.random.default_rng(12)
    for j in range(40):
        y = r.uniform(54, 100); x = r.uniform(-.95, .95) * y
        if abs(x - TX) < 11 and y > 70: continue
        T.append(('c' if r.random() < .7 else 'o', x, y, r.uniform(7, 10.5) if True else 1, 40 + j, 0))
    for x in (TX - 13, TX - 11, TX + 11.5, TX + 14): T.append(('c', x, TY - 1, r.uniform(8, 10), int(x * 9), 0))
    return T


def world():
    """houses, trees, lights and shadow boxes"""
    hs = heroes() + far_houses(); B = []
    for i, h in enumerate(hs): B += h.boxes(i)
    Lt = [h.light() for h in hs if h.burn > 0]
    z = float(ground(6.6, 21.)); Lt += [(9.1, 19.0, z + 1.6, .80, 4.6, -9), (TX, TY - 6.5, ground(TX, TY) + 5., 1.1, 8., -9)]      # burning wreckage in the lane; the fires in front of him, off screen; the temple
    for h in hs:
        if h.y < 30: Lt += h.spill()
    T = trees()
    for q in T:
        zz = float(ground(q[1], q[2])); w = .5 if q[0] == 'c' else 1.2 * min(1.3, q[3] if q[3] < 3 else 1.); hh = q[3] if q[0] == 'c' else 3.2
        if q[2] < 60: B.append((q[1], q[2], 1., 0., w, w, zz + (0 if q[0] == 'c' else 1.4), zz + hh * .8, 900 + q[4]))
    return hs, T, np.array(Lt, float), np.array(B, float)


# ------------------------------------------------------------------------------------------------------------------ ground
def ground_rows(sc, y0, y1, seed=0):
    """-> list of (y, draw) strips from far to near"""
    ys = [y0]
    while ys[-1] < y1: ys.append(ys[-1] + max(.7, ys[-1] * .022))
    out = []
    for a, b in list(zip(ys[:-1], ys[1:]))[::-1]: out.append((a, (a, b)))
    return out


def strip(sc, a, b, r):
    """a strip of slope: earth, dry grass, the trodden lane; colours run over the cells so no grid shows"""
    span = a * .98 + 6; n = int(np.clip(span * 2 / max(.45, a * .022), 40, 150)); xs = np.linspace(-span, span, n + 1); za, zb = ground(xs, a), ground(xs, b); wv = .5 * math.sin(a * 1.3) + .35 * math.sin(a * 2.9 + 1)
    P = np.vstack([np.c_[xs, np.full(n + 1, a), za], np.c_[xs, np.full(n + 1, b), zb][::-1]]); px = proj(P); sc._wipe(px)
    for i in range(n):
        q = np.array([(xs[i], a, za[i]), (xs[i], b, zb[i]), (xs[i + 1], b, zb[i + 1]), (xs[i + 1], a, za[i + 1])]); q3 = np.cross(q[3] - q[0], q[1] - q[0]); x = (xs[i] + xs[i + 1]) / 2
        ln = min(abs(x - 5.2 - 1.6 * math.sin(a * .13) - .25 * wv), abs(((x * .5 + a) % 17) - 8) * 2. + 1.2 if a > 44 else 9.); g = .5 + .5 * math.sin(x * .8 + a * .5 + wv) * math.sin(x * .27 - a * .35)
        c = rgb('#5a4838') * (1 - g) + rgb('#45402c') * g; k_ = float(np.clip((2.1 - ln) / .7, 0, 1)); c = c * (1 - k_) + rgb('#846a55') * k_; c = c * r.uniform(.93, 1.07); e = np.array([[-.6, .5], [-.6, -.5], [.6, -.5], [.6, .5]])
        P2 = proj(q); fid = sc._reg(q3, q[0], 2); sc.A.fill(P2 + e, c); sc._id(P2 + e, fid)
        if a < 60 and k_ < .2 and r.random() < .3:                                        # grass tufts
            k = kpx(a); o = P2[0] + [r.uniform(0, 12), 0]
            for j in range(4): sc.A.fill(np.array([o + [j * 2, 0], o + [j * 2.6 + r.uniform(-2, 2), -k * r.uniform(.12, .3)], o + [j * 2 + 2, 0]]), '#241f16')
        elif a < 40 and k_ > .5 and r.random() < .12: k = kpx(a); sc.A.fill(P2.mean(0) + blob(r, 0, 0, k * .16, k * .06, 8), '#6f5b4b')


def rubble(sc, x, y, w, n, seed):
    """a heap of fallen stones and tiles at the foot of a wall, lit piece by piece"""
    r = np.random.default_rng(seed); k = kpx(y); it = []
    for _ in range(n): a = r.normal(0, .42); it.append((y - r.uniform(0, 1.1), x + a * w, max(0., (.75 - abs(a)) * r.uniform(0, .9)), r.uniform(.12, .34)))
    for yy, xx, zz, s in sorted(it, key=lambda q: -q[0]):
        z = float(ground(xx, yy)) + zz * .6; o = np.array([xx, yy, z]); f = r.uniform(-.5, .5); eu = np.array([math.cos(f), math.sin(f), r.uniform(-.25, .25)]); eu /= np.linalg.norm(eu); w2 = s * r.uniform(1., 1.8); c = str(r.choice(EV.STONE + ['#a8452a', '#9c4a30']))
        F = sc.face(o, eu, (0, 0, 1.), np.array([(0, -.05), (s * .08, s * .8), (w2 * .5, s), (w2, s * .75), (w2 * .96, -.05)]), c); T = np.array([o + eu * s * .08 + [0, 0, s * .8], o + eu * w2 * .5 + [0, 0, s], o + eu * w2 + [0, 0, s * .75], o + eu * w2 * .8 + [0, s * .8, s * .85], o + eu * w2 * .2 + [0, s * .8, s * .9]]); sc.poly3(T, np.clip(rgb(c) * 1.15, 0, 1), (0, 0, 1))
        if k > 26: sc.K.line(np.vstack([F.px(F.poly), F.px(F.poly[:1])]), 1.1, INK, taper=(.05, .05), seed=seed)


def yard(sc, x0, y, x1, h=1.7, gate=None, seed=0):
    """a rubble courtyard wall facing us, broken top, gate with an arch; thickness on top"""
    r = np.random.default_rng(seed); L = x1 - x0; m = int(L / .5); z = float(min(ground(x0, y), ground(x1, y))); u = np.linspace(0, L, m); tp = h - r.uniform(0, .22, m) - (r.random(m) < .18) * r.uniform(.3, .8, m); top = []
    for i in range(m - 1): top += [(u[i], tp[i]), (u[i + 1] - .03, tp[i])]
    o = np.array([x0, y, z])
    for a, b in zip(top[::2], top[1::2]): sc.poly3(np.array([o + [a[0], 0, a[1]], o + [a[0], .45, a[1]], o + [b[0], .45, b[1]], o + [b[0], 0, b[1]]]), '#b8a084', (0, 0, 1))
    F = sc.face(o, (1, 0, 0), (0, 0, 1), np.array([(0, -1.2)] + top + [(L, -1.2)]), '#6d5847'); h_ = House(0, y, 1, 1, sd=seed); F.clip(); h_.stones(F, r, 0, L, -.6, h + .1, .30)
    F.unclip(); sc.K.line(F.px(top), 1.8 * kpx(y) / 45, INK, taper=(.02, .02), seed=seed)


# ------------------------------------------------------------------------------------------------------------------ the temple
def temple(sc):
    """a small Doric temple on the hill, its roof half gone, the fire inside standing between black columns"""
    z = float(ground(TX, TY)) + .4; w, d, hc = 13.6, 15., 6.6; W = lambda a, b, c: np.array([TX + a, TY + b, z + c]); r = np.random.default_rng(3); n = (0, -1, 0); st = '#e6dccb'
    for j, e in enumerate((1.5, .9, .35)): sc.poly3(np.array([W(-w / 2 - e, -e, -1.4 + .45 * j - (2.5 if j == 0 else 0)), W(-w / 2 - e, -e, -.95 + .45 * j), W(w / 2 + e, -e, -.95 + .45 * j), W(w / 2 + e, -e, -1.4 + .45 * j - (2.5 if j == 0 else 0))]), st, n); sc.K.line(proj(np.array([W(-w / 2 - e, -e, -.95 + .45 * j), W(w / 2 + e, -e, -.95 + .45 * j)])), 1.1, '#ffb060', alpha=.8, taper=(.05, .05))
    P = sc.poly3(np.array([W(-w / 2 + .3, .6, 0), W(-w / 2 + .3, .6, hc), W(w / 2 - .3, .6, hc), W(w / 2 - .3, .6, 0)]), '#3a120c', n, kind=1); b, t = P[:, 1].max(), P[:, 1].min()
    sc.E.grad(P, (0, b), (0, t), [(0, '#fff0b8', 1.), (.35, '#ffc458', 1.), (.72, '#f5802a', .98), (1, '#a8340f', .95)])
    for x in (-3.1, 3.1): sc.E.fill(proj(np.array([W(x - .5, .5, 0), W(x - .5, .5, hc), W(x + .5, .5, hc), W(x + .5, .5, 0)])), '#8a2a0c', .8)       # the cella wall behind
    for i, x in enumerate(np.linspace(-w / 2 + .6, w / 2 - .6, 6)):
        hh = hc if i != 4 else hc * .52; a = np.linspace(0, 1, 7); rad = .56 - .12 * a + .04 * np.sin(np.pi * a); L_ = [W(x - q, 0, v * (hh - (.5 if i != 4 else 0))) for q, v in zip(rad, a)]; R_ = [W(x + q, 0, v * (hh - (.5 if i != 4 else 0)) + (.35 * (v == 1) if i == 4 else 0)) for q, v in zip(rad, a)]
        sc.poly3(np.array(L_ + R_[::-1]), '#5a2c22', n, kind=1)
        for q in (-.3, 0, .3): sc.K.line(proj(np.array([W(x + q * .9, 0, .1), W(x + q * .72, 0, hh * .9)])), .8, '#2a0f0c', alpha=.8, taper=(.02, .02))
        for sg in (-1, 1): sc.K.line(proj(np.array(L_ if sg < 0 else R_)), 1.3, '#ffb45a', alpha=.9, taper=(.02, .02))
        if i != 4: sc.poly3(np.array([W(x - .85, 0, hh - .3), W(x - .85, 0, hh), W(x + .85, 0, hh), W(x + .85, 0, hh - .3)]), '#6b3626', n, kind=1); sc.poly3(np.array([W(x - .5, 0, hh - .6), W(x - .85, 0, hh - .3), W(x + .85, 0, hh - .3), W(x + .5, 0, hh - .6)]), '#54291f', n, kind=1)
    e0 = np.array([W(-w / 2 - .3, -.1, hc), W(-w / 2 - .3, -.1, hc + 1.5), W(w / 2 - 1.2, -.1, hc + 1.5), W(w / 2 - 1.9, -.1, hc + .8), W(w / 2 - 1.5, -.1, hc)]); sc.poly3(e0, '#6e3828', n, kind=1)
    for x in np.linspace(-w / 2, w / 2 - 2.4, 14): sc.A.fill(proj(np.array([W(x, -.1, hc + .75), W(x, -.1, hc + 1.4), W(x + .42, -.1, hc + 1.4), W(x + .42, -.1, hc + .75)])), '#3d1a14')
    ped = np.array([W(-w / 2 - .7, -.2, hc + 1.5), W(-1.0, -.2, hc + 4.0), W(.2, -.2, hc + 4.35), W(1.4, -.2, hc + 3.7), W(1.9, -.2, hc + 3.0), W(3.0, -.2, hc + 2.9), W(3.4, -.2, hc + 1.5)]); sc.poly3(ped, '#7a402c', n, kind=1); sc.A.fill(proj(ped * 1.) * .74 + proj(ped).mean(0) * .26 + [0, 1], '#4a2018')
    sc.K.line(proj(ped[:-1]), 1.9, '#ffb45a', alpha=.9, taper=(.03, .03)); sc.K.line(proj(np.array([W(-w / 2 - .3, -.1, hc), W(w / 2 - 1.5, -.1, hc)])), 1.6, '#ffc870', alpha=.95, taper=(.02, .02))
    for j in range(3): stick(sc, W(-1 + j * 2.4, 3, hc + 1.5), W(1.5 + j * 2., 3.5, hc + 4.2 - j * .8), .14, EV.CHAR, 0, j)
    b3 = np.array([W(-w * .22, 5, hc + 2.0), W(w * .12, 5, hc + 2.4), W(w * .40, 5, hc + 1.0)]); return dict(base3=b3, root3=b3 - [0, 0, 1.0], y=TY + 5.), np.array([W(-w * .4, .55, .1), W(0, .55, .1), W(w * .4, .55, .1)])


def _seen(dep, w, y):
    """is the window (plate px quad, distance y) not covered by something nearer?"""
    c = (np.asarray(w).mean(0) * Q).astype(int); return 0 <= c[0] < PW * Q and 0 <= c[1] < PH * Q and dep[c[1], c[0]] > y - 1.2


def _wmask(dep, w, y):
    """what stands in front of a window (rails, beams, other houses): (patch, x0, y0)"""
    hh = np.hypot(*(w[1] - w[0])); x0, y0 = np.floor(w.min(0) - [hh * .9, hh * 1.9]).astype(int); x1, y1 = np.ceil(w.max(0) + [hh * .9, hh * .3]).astype(int); x0, y0, x1, y1 = max(0, x0), max(0, y0), min(PW, x1), min(PH, y1)
    return K.in_front(dep, y - .55, (x0, y0, x1, y1)), x0, y0


# ------------------------------------------------------------------------------------------------------------------ the village
_BUILD = {}


def build(seed=12, bands=(0, 1, 2), paint=.75):
    """draw everything once -> dict(stack, fires, lights, share (PH, PW, 3))"""
    hs, T, Lt, B = world(); fires = []; out, sh = [], []
    items = [(h.y, 'h', h) for h in hs] + [(q[2], 't', q) for q in T] + [(TY, 'T', None), (20.9, 'w', (-10.4, -7.2, 1.5, 71)), (24.6, 'w', (8.2, 11.6, 1.7, 72)), (28.6, 'w', (-22., -12., 1.5, 73)), (21.0, 'r', (-10.2, 2.0, 26, 74)), (20.6, 'r', (9.6, 1.8, 24, 75)), (33.6, 'r', (12.4, 1.6, 12, 76)), (19.0, 'c', (9.1,))]
    for bi, (lo, hi) in enumerate(BANDS):
        if bi not in bands: out.append(np.zeros((PH, PW, 4), f32)); sh.append(np.zeros((PH, PW), f32)); continue
        sc = K.Scene(); sc.Lt, sc.B = Lt, B; r = np.random.default_rng(seed + bi); g0, g1 = (9.5 if lo == 0 else lo), min(hi, 118.)
        it = [q for q in items if lo <= q[0] < hi] + [(a, 'g', q) for a, q in ground_rows(sc, g0, g1)]
        it.sort(key=lambda q: (-q[0], q[1] != 'g')); fb = []
        for yy, kind, q in it:
            if kind == 'g': strip(sc, q[0], q[1], r)
            elif kind == 'h':
                fi = q.draw(sc)
                if q.burn > 0 and fi: fb.append(dict(fi, burn=q.burn, k=q.k, col=int(q.col), wins=q.wins, h=q.k * (2.3 + 2.4 * q.burn) * (1.2 if q.col else 1.) * dict(big=1.55, ruin=1.25).get(q.name, 1.), name=q.name))
            elif kind == 't':
                p = np.array([q[1], q[2], float(ground(q[1], q[2]))])
                if q[0] == 'c': L = AG.cypress(sc, p, q[3], seed=q[4]);
                else: L = AG.olive(sc, p, q[3] if q[3] < 3 else 1.2, seed=q[4], charred=bool(q[5]))
                if q[5]:
                    k = kpx(q[2]); L = np.asarray(L); hw = q[3] * .115 * k; H_ = q[3] * k                 # a torch: fire wraps the tree from behind, the black tree stands in it
                    for j, (i, ws, hs_) in enumerate(((1, 1.25, .50), (3, 1.15, .46))): c = L[i]; fb.append(dict(line=np.array([c + [-hw * ws, 6], c + [0, 10], c + [hw * ws, 6]]), y=q[2] + .3, burn=.8, k=k, col=1, wins=[], h=H_ * hs_, name='torch'))
                    fb.append(dict(line=np.array([L[-1] + [-hw * .32, 14], L[-1], L[-1] + [hw * .32, 14]]), y=q[2] - .3, burn=.8, k=k, col=0, wins=[], h=H_ * .30, name='torch'))
            elif kind == 'T':
                fi, fl = temple(sc); fb.append(dict(fi, burn=.8, k=kpx(TY), col=1, wins=[], h=kpx(TY) * 7.5, name='temple'))
            elif kind == 'w': yard(sc, q[0], yy, q[1], q[2], seed=q[3])
            elif kind == 'r': rubble(sc, q[0], yy, q[1], q[2], q[3])
            elif kind == 'c':                                                             # wreckage burning in the lane, its flames seen through the gap in the wall
                zz = float(ground(q[0], yy)); b3 = np.array([[q[0] - 1.1, yy, zz + .3], [q[0], yy, zz + .5], [q[0] + 1.1, yy, zz + .3]]); fb.append(dict(base3=b3, root3=b3, y=yy - .4, burn=.7, k=kpx(yy), col=1, wins=[], h=kpx(yy) * 2.5, name='cart'))
                for j in range(5): stick(sc, np.array([q[0] - 1 + .5 * j, yy - .5, zz]), np.array([q[0] - .6 + .3 * j, yy - .6, zz + 1.0 + .3 * (j % 3)]), .07, EV.CHAR, 1, j)
        L, s_, dep = K.develop(sc, Lt, B, 21 + bi, sizes=((7, 3.5, 2.), (8, 4., 2.), (10, 5, 2.4))[bi], paint=paint); out.append(L); sh.append(s_)
        for q in fb:
            if 'line' in q: base = root = q.pop('line')
            else: base, root = proj(q['base3']), proj(q['root3'])
            x0, x1 = int(max(0, base[:, 0].min() - q['h'] * .8)), int(min(PW, base[:, 0].max() + q['h'] * .8)); y0, y1 = int(max(0, base[:, 1].min() - q['h'] * 1.7)), int(min(PH, max(base[:, 1].max(), root[:, 1].max()) + q['h'] * .35))
            if x1 - x0 < 4 or y1 - y0 < 4: continue
            fires.append(dict(base=base, root=root, h=float(q['h']), pos=(q['base3'].mean(0) if 'base3' in q else np.array([0, q['y'], 0.])), k=q['k'], burn=q['burn'], depth=float(q['y']), band=bi, col=q['col'], wins=[np.asarray(w) for w, wy in q['wins'] if np.hypot(*(w[1] - w[0])) > 4 and _seen(dep, w, wy)], rafters=[],
                              name=q['name'], mask=(K.in_front(dep, q['y'], (x0, y0, x1, y1)), x0, y0)))
            fires[-1]['wmask'] = [_wmask(dep, np.asarray(w), wy) if bi == 2 else None for w, wy in q['wins'] if np.hypot(*(w[1] - w[0])) > 4 and _seen(dep, w, wy)]
    lights = [(np.array(q[:3]), float(q[3])) for q in Lt]
    return dict(stack=np.dstack(out), fires=fires, lights=lights, share=np.dstack(sh))


def village(seed=12, zoom=1.):
    """same interface as kr.set_village.village().  zoom < 1 draws the village natively for a camera that stands wider (bottom centre anchored, as k18's
    VZ does), so the plate reaches the frame edges: show it with plate zoom 1 instead of `zoom`"""
    f0, c0 = K.FOC, K.CY; b = M + 1080.
    try: K.FOC, K.CY = f0 * zoom, b - zoom * (b - c0); q = build(seed)
    finally: K.FOC, K.CY = f0, c0
    return q['stack'], q['fires'], q['lights']
