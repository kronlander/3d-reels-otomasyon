"""koy_sehir: the burning Greek CITY at the feet of the colossal Ares (shot k18).

Built from the houses of kr/koy_ev.py and the painter of kr/koy_kit.py, but seen from above: the eye stands EH = 24 m over the lowest street, the
ground climbs gently away from us, so hundreds of small houses stack up in tiers to the horizon.  One paved street runs from the foot of the frame
straight at him, a small temple and a colonnade stand among the roofs, and the city wall closes the ridge: broken open where he came through.
Fires are few and small, left and right.  His own light is a second light pass (high, behind the city: it falls on ridges, flat roofs and down the
street, the walls towards us stay dark) kept as its own additive plate, so the shot can let it die with him.

city() -> dict(stack (PH, PW, 12) far | mid | near, share (PH, PW, 3) = part of the light that flickers, ares (PH, PW, 9) = his light, fires)."""
import math
from motor import hizli
import numpy as np, cv2
from motor.paint import rgb, f32, smooth, fbm, repaint
from motor.ink import Cel
from .set_kit import M, PW, PH
from . import koy_kit as K, koy_ev as EV, koy_agac as AG
from .koy_kit import proj, kpx, INK, Q
from .koy_ev import House, stick, blob
from .koy_set import _seen, _wmask

EH, FC, HY = 24., 900., 575.                                      # eye height (m), focal length (px), horizon (screen y)
BANDS = ((196., 1e9), (92., 196.), (0., 92.)); OVER = (150., 80., 0.)      # depth bands; how near the ground of each band runs under the next one
ARES = (12., 335., 24. + 360. / 900. * 335.)                       # his burning head, in the world of the city
AMB_W, AMB_S, AMB_R = np.array([.168, .108, .172], f32), np.array([.235, .134, .182], f32), np.array([.385, .220, .270], f32)      # night on walls towards us, side walls, roofs
HAZE = rgb('#54211d'); WALL_Y = 274.
TEMPLE = (41., 128.); STOA = (-23., 84.)


def ground(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); s = np.clip((y - 48) / 220., 0, 1.08) ** 1.1
    return 19. * s + 2.6 * s * (1 - np.exp(-(x / (.34 * np.maximum(y, 1.))) ** 2)) + .5 * np.sin(x / 23. + y / 41.) * np.clip(s * 4, 0, 1)


def street_x(y):
    """centre line of the main street"""
    y = np.asarray(y, float); return -1.5 + 5.5 * np.sin((y - 40) / 46.) * np.clip((250 - y) / 120., 0, 1)


# ------------------------------------------------------------------------------------------------------------------ layout
class Ev(House):
    """a house of koy_ev, drawn for small scale: some windows carry a lamp"""
    lamp = 0.

    def opening(s, sc, F, r, q, sd, n):
        House.opening(s, sc, F, r, q, sd, n); u, v, w, h, kind, gl = q
        if gl <= .05 and kind == 'win' and s.lamp and ((sd * 7919) % 97) / 97. < s.lamp:
            P = F.px([(u - w / 2, v), (u - w / 2, v + h), (u + w / 2, v + h), (u + w / 2, v)]); sc.E.fill(P, '#d9742c', .85); sc.E.fill(P * .6 + P.mean(0) * .4, '#ffb65a', .8)


def blocked(x, y, w):
    if abs(x - TEMPLE[0]) < 11 + w / 2 and TEMPLE[1] - 17 < y < TEMPLE[1] + 17: return True
    return abs(x - STOA[0]) < 13.5 + w / 2 and STOA[1] - 13 < y < STOA[1] + 6


def houses(seed=5):
    r = np.random.default_rng(seed); out = []; y = 29.; j = 0
    while y < 262:
        d = r.uniform(5.4, 7.2); lim = 1.10 * y * 960 / FC + 14
        for sg in (-1, 1):
            half = 4.2 + .8 * (y < 70); x = 0.; run = int(r.integers(2, 6))
            while x < lim:
                w = r.uniform(4.6, 7.8) * (1 + .10 * (y > 170)); xc = float(street_x(y)) + sg * (half + x + w / 2); yy = y + 5.5 * math.sin(xc / 44. + y / 80.) * min(1., x / 20.); rot = math.atan(5.5 / 44. * math.cos(xc / 44. + y / 80.)) * min(1., x / 20.) + r.uniform(-.03, .03)
                x += w + .05; run -= 1
                if run <= 0: x += r.uniform(1.6, 3.4); run = int(r.integers(2, 6))
                if blocked(xc, yy, w): continue
                st = 2 if r.random() < .42 else 1; roof = str(r.choice(['gx', 'gx', 'gx', 'gy', 'hip', 'flat', 'flat'])); roof = 'gx' if roof == 'flat' and yy < 43 else roof; h = (r.uniform(2.6, 3.5) if st == 1 else r.uniform(5., 6.3)); dd = d * r.uniform(.86, 1.)
                e = Ev(xc, yy + r.uniform(0, .7), w, dd, st, rot, roof, r.uniform(.34, .50), sd=int(1000 + len(out)), h=h, ground=ground, name='city', stone=.3); e.lamp = .22 if r.random() < .22 else 0.; out.append(e)
        y += d + (.5 if j % 2 else r.uniform(2.8, 4.0)); j += 1
    return out


# (screen x, distance, how hard it burns, roof gone, houses, flame height px): left and right only, nothing under his chest, nothing in the path of the leap
BURN = ((104, 120, .9, 1, 3, 84), (250, 174, .6, 0, 2, 40), (440, 50, .55, 0, 1, 92), (1726, 112, 1., 1, 3, 98), (1428, 158, .6, 0, 2, 44), (1604, 64, .6, 0, 1, 84), (1856, 184, .8, 1, 3, 56), (40, 228, .6, 0, 2, 34), (1318, 232, .4, 0, 1, 20))
# wreckage burning at the kerb of the street: (side, distance, flame height px)
WRECK = ((-1, 58, 56), (1, 81, 44), (-1, 114, 30), (1, 158, 20))


def world():
    hs = houses(); fired = []
    for sx, y, b, col, n, hp in BURN:
        x = (sx - 960) / FC * y
        for j in range(n):
            h = min((h for h in hs if h.burn == 0), key=lambda h: (h.x - x) ** 2 + 2. * (h.y - y) ** 2); h.burn, h.col, h.lamp, h.hp = b * (1 - .15 * j), col if j == 0 else 0, 0., hp * (1, .72, .55)[j]
            if h.roof in ('gy', 'flat') or h.col: h.roof = 'gx'; h.pitch = .42; h.rh = h.pitch * h.d / 2
            fired.append(h)
    B = []
    for i, h in enumerate(hs): B += h.boxes(i)
    r = np.random.default_rng(31); T = []
    for _ in range(400):                                                                    # trees in the yards and lanes
        y = r.uniform(46, 250); x = r.uniform(-1.02, 1.02) * y * 960 / FC; sx = 960 + x / y * FC
        if abs(x - street_x(y)) < 7 or 330 < sx < 640 and y > 140 or 760 < sx < 1240 and y > 170: continue
        if any(abs(h.x - x) < h.w / 2 + .5 and -.6 < y - h.y < h.d + .4 for h in hs) or blocked(x, y, -6): continue
        if any((x - q[1]) ** 2 + (y - q[2]) ** 2 < 60 for q in T): continue
        T.append(('c' if r.random() < .72 else 'o', x, y, r.uniform(6.5, 9.5), 40 + len(T)))
        if len(T) > 60: break
    for q in T:
        z = float(ground(q[1], q[2])); w = .45 if q[0] == 'c' else 1.1; B.append((q[1], q[2], 1., 0., w, w, z + (0 if q[0] == 'c' else 1.4), z + (q[3] * .8 if q[0] == 'c' else 3.), 9000 + q[4]))
    Lt = []
    for h in fired: q = h.light(); Lt.append((q[0], q[1], q[2] + 1., 1.15 * h.burn ** .5, 7.5 + 1.5 * h.burn, q[5]))
    for sg, y, hp in WRECK: x = float(street_x(y)) + sg * 3.1; Lt.append((x, y - .3, float(ground(x, y)) + 2.4, .62, 7.5, -9))
    TX, TY = TEMPLE; Lt.append((TX + 1, TY + 21., float(ground(TX, TY)) + 6, .8, 8., -9)); z = float(ground(TX, TY)); B.append((TX, TY + 9, 1., 0., 5.2, 6., z, z + 8., 9900)); B.append((TX, TY + 9, 1., 0., 7.2, 9.4, z + 8., z + 11., 9901))
    SX, SY = STOA; z = float(ground(SX, SY)); B.append((SX, SY + 5.0, 1., 0., 12., .4, z, z + 6., 9902)); B.append((SX, SY + 2.8, 1., 0., 12., 2.8, z + 4.6, z + 6., 9903))
    return hs, T, np.array(Lt, float), np.array(B, float)


# ------------------------------------------------------------------------------------------------------------------ ground, street, monuments
def rows(y0, y1):
    ys = [y0]
    while ys[-1] < y1: ys.append(ys[-1] + max(.9, ys[-1] * .018))
    return list(zip(ys[:-1], ys[1:]))


def strip(sc, a, b, r):
    """earth between the houses, the paved street in the middle: slabs with dark joints, kerbs"""
    span = 1.14 * a * 960 / FC + 8; n = int(np.clip(span * 2 / max(1.1, a * .020), 50, 130)); xs = np.linspace(-span, span, n + 1); za, zb = ground(xs, a), ground(xs, b); P = np.vstack([np.c_[xs, np.full(n + 1, a), za], np.c_[xs, np.full(n + 1, b), zb][::-1]]); sc._wipe(proj(P))
    e = np.array([[-.6, .6], [-.6, -.6], [.6, -.6], [.6, .6]])
    for i in range(n):
        q = np.array([(xs[i], a, za[i]), (xs[i], b, zb[i]), (xs[i + 1], b, zb[i + 1]), (xs[i + 1], a, za[i + 1])]); x = (xs[i] + xs[i + 1]) / 2; g = .5 + .5 * math.sin(x * .8 + a * .5) * math.sin(x * .27 - a * .35); c = (rgb('#6e5844') * (1 - g) + rgb('#57482f') * g) * r.uniform(.92, 1.08); P2 = proj(q) + e
        fid = sc._reg(np.cross(q[3] - q[0], q[1] - q[0]), q[0], 2); sc.A.fill(P2, c); sc._id(P2, fid)
    c0, c1 = float(street_x(a)), float(street_x(b)); hw = 3.7; m = 6; u = np.linspace(-hw, hw, m + 1); k = kpx(a)                                  # the paving
    za, zb = ground(c0 + u, a) + .06, ground(c1 + u, b) + .06; fid = sc._reg((0, -(zb[0] - za[0]) / (b - a), 1.), (c0, a, za[m // 2]), 2)
    for i in range(m):
        q = np.array([(c0 + u[i], a, za[i]), (c1 + u[i], b, zb[i]), (c1 + u[i + 1], b, zb[i + 1]), (c0 + u[i + 1], a, za[i + 1])]); P2 = proj(q); sc.A.fill(P2 + e, rgb('#a8927a') * r.uniform(.80, 1.10)); sc._id(P2 + e, fid)
        if k > 7: sc.A.line(P2[[0, 1]] + [r.uniform(-1, 1), 0], max(.6, k * .06), '#2a1a14', taper=(0, 0), seed=i, alpha=.55)
    if k > 5: sc.A.line(proj(np.array([(c0 - hw, a, za[0]), (c0 + hw, a, za[-1])])), max(.5, k * .05), '#2a1a14', taper=(0, 0), seed=int(a), alpha=.5)
    for i, s_ in ((0, -1), (m, 1)): q = np.array([(c0 + u[i], a, za[i] + .16), (c1 + u[i], b, zb[i] + .16), (c1 + u[i] + s_ * .5, b, zb[i] + .16), (c0 + u[i] + s_ * .5, a, za[i] + .16)]); sc.poly3(q, '#8a745c', (0, 0, 1.), kind=2)


def block(sc, cx, y0, y1, hw, z0, z1, col, ink=1., top=True, sx=None):
    """an upright block: top, the side we see, front"""
    e = K.EYE
    if top and e[2] > z1: P = sc.poly3(np.array([(cx - hw, y0, z1), (cx - hw, y1, z1), (cx + hw, y1, z1), (cx + hw, y0, z1)]), np.clip(rgb(col) * 1.05, 0, 1), (0, 0, 1)); sc.K.line(np.vstack([P, P[:1]]), ink, INK, taper=(.05, .05), alpha=.7)
    s = -1 if cx - hw > e[0] else 1 if cx + hw < e[0] else 0
    if s: x = cx + s * hw; P = sc.poly3(np.array([(x, y0, z0), (x, y0, z1), (x, y1, z1), (x, y1, z0)]), col, (s, 0, 0)); sc.K.line(P[[1, 2]], ink, INK, taper=(.05, .05), alpha=.7)
    P = sc.poly3(np.array([(cx - hw, y0, z0), (cx - hw, y0, z1), (cx + hw, y0, z1), (cx + hw, y0, z0)]), col, (0, -1, 0)); sc.K.line(P, ink, INK, taper=(.05, .05), alpha=.8)


def column(sc, x, y, z, h, rad, col, k):
    """a drum with a lit and a shaded half, cap on top"""
    t = np.linspace(0, 1, 5); rr = rad * (1 - .16 * t)
    for s_, nx in ((-1, -.72), (1, .72)): P3 = np.vstack([np.c_[np.full(5, x), np.full(5, y), z + t * h], np.c_[x + s_ * rr, np.full(5, y), z + t * h][::-1]]); sc.poly3(P3, col, (nx, -.7, 0))
    sc.K.line(proj(np.c_[x - rr, np.full(5, y), z + t * h]), max(.6, .05 * k), INK, taper=(0, 0), alpha=.8); sc.K.line(proj(np.c_[x + rr, np.full(5, y), z + t * h]), max(.6, .05 * k), INK, taper=(0, 0), alpha=.8)
    block(sc, x, y - rad * 1.3, y, rad * 1.45, z + h - .1, z + h + .35, col, .6, top=False)


def temple(sc):
    """a small Doric temple over a square, whole and dark, the fire behind it showing between the columns"""
    x, y = TEMPLE; z = float(ground(x, y)) - .3; k = kpx(y); c = '#e4d8c4'
    for j in range(3): block(sc, x, y - 2.4 + .7 * j, y + 20, 9.0 - .7 * j, z - 2.5 if j == 0 else z + .45 * j, z + .45 * (j + 1), c, .7)
    z += 1.35; P = sc.poly3(np.array([(x - 5.2, y + 4, z), (x - 5.2, y + 4, z + 6.6), (x + 5.2, y + 4, z + 6.6), (x + 5.2, y + 4, z)]), '#5e4638', (0, -1, 0)); sc.E.grad(P, (0, P[:, 1].max()), (0, P[:, 1].min()), [(0, '#e8842e', .85), (.45, '#a8401a', .75), (1, '#3a140f', .6)])
    for i in range(6): column(sc, x - 6.6 + i * 2.64, y, z, 6.4, .62, c, k)
    block(sc, x, y - .7, y + 18, 7.6, z + 6.7, z + 8.1, c, .8, top=False)
    F = np.array([(x - 8.1, y - .8, z + 8.1), (x, y - .8, z + 11.0), (x + 8.1, y - .8, z + 8.1)]); P = sc.poly3(F, c, (0, -1, 0)); sc.A.fill(P * .76 + P.mean(0) * .24 + [0, .8], '#7a6250'); sc.K.line(np.vstack([P, P[:1]]), .9, INK, taper=(0, 0), alpha=.8)
    s = -1; R_ = np.array([(x + s * 8.4, y - .9, z + 8.0), (x, y - .9, z + 11.1), (x, y + 19, z + 11.1), (x + s * 8.4, y + 19, z + 8.0)]); P = sc.poly3(R_, '#a8482c', (s * .34, 0, 1.)); sc.K.line(np.vstack([P, P[:1]]), .8, INK, taper=(0, 0), alpha=.7)


def stoa(sc):
    """a long colonnade on the left of the street: back wall in shade, a row of columns, tiled lean-to roof"""
    x, y = STOA; z = float(ground(x, y)); k = kpx(y); c = '#ddcfb8'; hw = 12.
    block(sc, x, y - .8, y + 6, hw + .5, z - 2., z + .4, c, .9); z += .4; sc.poly3(np.array([(x - hw, y + 5, z), (x - hw, y + 5, z + 4.6), (x + hw, y + 5, z + 4.6), (x + hw, y + 5, z)]), '#6b5140', (0, -1, 0)); n = 11
    for i in range(n): column(sc, x - hw + .7 + i * (2 * hw - 1.4) / (n - 1), y, z, 3.9, .36, c, k)
    block(sc, x, y - .45, y + .4, hw, z + 4.2, z + 5.0, c, .8, top=False)
    h = Ev(x, y - .35, 2 * hw, 11.4, 1, 0., 'gx', .30, sd=777, z=z, h=5.0); ev = np.array([0, 1., .30]); ev /= np.linalg.norm(ev); h.k = max(k, 12); h.slope(sc, np.array([x - hw - .4, y - .8, z + 4.95]), (1., 0, 0), ev, 2 * hw + .8, 6.6, 5)


def rampart(sc):
    """the city wall on the ridge, battlements and square towers, broken open in the middle where he came through"""
    r = np.random.default_rng(8); Y = WALL_Y; col = '#a08770'
    for sg, x0 in ((-1, 33.), (1, 78.)):
        x = x0; hh = 2.0 if sg < 0 else 8.6; seg = []
        while x < 330:
            y = Y - 26 * (x / 330.) ** 2; w = 2.2 if x < x0 + 26 else 3.0; full = 8.6; hh = min(full, hh + r.uniform(.0, 1.3)) if x < x0 + 26 else full; z = float(ground(sg * x, y)); c = rgb(col) * r.uniform(.93, 1.05)
            seg.append((x, y, w, z, hh, c)); x += w
        for x, y, w, z, hh, c in seg[::-1]:                                                # from the ends inwards: the inner piece hides the side of the outer one
            block(sc, sg * (x + w / 2), y, y + 2.4, w / 2 + .03, z - 4, z + hh, c, .0)
            if hh >= full: block(sc, sg * (x + w * .28), y, y + .8, w * .27, z + hh, z + hh + 1.7, c, .0)
        for i, tx in enumerate(np.arange(x0 + 34, 330, 41)):
            y = Y - 26 * (tx / 330.) ** 2 - 2.5; z = float(ground(sg * tx, y)); top = z + 13.5 + (i % 2) * 1.6; block(sc, sg * tx, y, y + 8, 4.1, z - 4, top, col, .8); block(sc, sg * tx, y - .5, y + 8.5, 4.6, top - .9, top, '#b39a80', .7)
            for q in (-3.7, -1.25, 1.25, 3.7): block(sc, sg * tx + q, y - .5, y + .5, .8, top, top + 1.7, col, .0)
            for q in (-1.6, 1.6): P = proj(np.array([(sg * tx + q - .35, y - .02, top - 5), (sg * tx + q - .35, y - .02, top - 3.2), (sg * tx + q + .35, y - .02, top - 3.2), (sg * tx + q + .35, y - .02, top - 5)])); sc.A.fill(P, '#1a0b0d')
    # the ruined gatehouse right of the breach: two broken towers over the gate.  Its top stands at the skyline: the fallen Kratos sinks behind it
    z = float(ground(44., WALL_Y)); m_ = lambda x, h, w=1.9, d=1.55: [(x, h), (x + w, h), (x + w, h - d), (x + 2 * w, h - d)]                       # battlements that still stand
    t1 = [(18.0, 11.8), (18.7, 13.6), (19.9, 13.2), (20.5, 15.2), (22.2, 15.7), (22.9, 14.9), (24.6, 16.4)] + m_(25.4, 17.4) + m_(29.2, 17.4) + [(33.0, 17.4), (36.0, 17.4)]
    cu = [(35.0, 13.9), (37.6, 13.9), (38.1, 12.7), (40.2, 12.5), (41.0, 13.4), (43.4, 13.6), (44.2, 12.6), (46.4, 12.9), (47.0, 14.0), (52.0, 14.0)]
    t2 = m_(51.0, 17.2) + m_(54.8, 17.2) + [(58.6, 16.9), (60.1, 15.6), (61.6, 16.0), (62.9, 14.1), (64.7, 14.5), (66.0, 12.6), (67.6, 12.9), (68.6, 11.0), (70.0, 10.2)]
    def piece(top, y, c, depth=7.):
        x0, x1 = top[0][0], top[-1][0]; T = np.array([(q[0], y, z + q[1]) for q in top])
        for A_, B_ in zip(T[:-1], T[1:]):
            if B_[0] - A_[0] > .3: sc.poly3(np.array([A_, A_ + [0, depth, 0], B_ + [0, depth, 0], B_]), '#b39a80', (0, 0, 1.))
        sc.poly3(np.array([(x0, y, z - 5), T[0], T[0] + [0, depth, 0], (x0, y + depth, z - 5)]), c, (-1., 0, 0))
        P = sc.poly3(np.vstack([[(x0, y, z - 5)], T, [(x1, y, z - 5)]]), c, (0, -1., 0)); sc.A.clip(P)
        for v in np.arange(.8, 17.5, 1.45): sc.A.line(proj(np.array([(x0, y, z + v), ((x0 + x1) / 2, y, z + v + r.uniform(-.12, .12)), (x1, y, z + v)])), .8, '#4a3428', taper=(0, 0), seed=int(v * 9), alpha=.40)
        for _ in range(int((x1 - x0) * 1.2)): u, v = r.uniform(x0, x1), r.uniform(0, 16); sc.A.fill(proj(np.array([(u, y, z + v), (u, y, z + v + 1.3), (u + 1.9, y, z + v + 1.3), (u + 1.9, y, z + v)])), '#5e4638' if r.random() < .6 else '#c2a98c', .28)
        sc.A.unclip(); sc.K.line(P[1:-1], 1.1, INK, taper=(0, 0), alpha=.75)
    piece([(68., 9.8), (71., 10.4), (73., 9.2), (78.4, 8.8)], WALL_Y, col, 3.); piece(cu, WALL_Y - .5, '#957d68', 4.); piece(t2, WALL_Y - 3, col); piece(t1, WALL_Y - 3, col)
    an = np.linspace(math.pi, 0, 11); P = proj(np.vstack([[(40.3, WALL_Y - .6, z - 5)], np.c_[43.5 + 3.2 * np.cos(an), np.full(11, WALL_Y - .6), z + 6.0 + 3.2 * np.sin(an)], [(46.7, WALL_Y - .6, z - 5)]])); sc.A.fill(P, '#1c0c0e')          # the gate
    for x, v in ((24.5, 9.6), (30.5, 9.6), (55.5, 9.6), (61., 9.6)): sc.A.fill(proj(np.array([(x - .45, WALL_Y - 3.1, z + v), (x - .45, WALL_Y - 3.1, z + v + 2.4), (x + .45, WALL_Y - 3.1, z + v + 2.4), (x + .45, WALL_Y - 3.1, z + v)])), '#1c0c0e')
    for i, (x, h) in enumerate(((16.4, 8.2), (14.2, 5.6), (12.0, 4.4), (9.6, 2.6))): block(sc, x, WALL_Y - 2.5 - i * .6, WALL_Y + 3, 1.9 - .15 * i, z - 5, z + h, rgb(col) * r.uniform(.86, 1.04), .7)     # what fell out of it
    for _ in range(60): x = r.normal(-9, 13); y = Y - r.uniform(0, 7); s = r.uniform(.5, 1.7); block(sc, x, y, y + s, s, float(ground(x, y)) - 1, float(ground(x, y)) + s * r.uniform(.6, 1.3), rgb(col) * r.uniform(.8, 1.05), .0)


# ------------------------------------------------------------------------------------------------------------------ light and paint
def develop(sc, Lt, B, seed, sizes, paint=.7):
    """as koy_kit.develop, plus: night light by the way a face looks, longer haze, and his light as its own additive plate"""
    ids = sc.ids(); h, w = ids.shape; dep = np.full((h, w), 1e6, f32); L, LA = np.zeros((h, w), f32), np.zeros((h, w), f32); pl = np.array(sc.pl, np.float64); kind = np.array(sc.kind, np.int64); BB = np.ascontiguousarray(B, np.float64)
    K._light(ids, pl, kind, np.ascontiguousarray(Lt, np.float64), BB, K.CX, K.CY, K.FOC, K.EYE[2], float(Q), L, dep)
    K._light(ids, pl, kind, np.array([(*ARES, 1., 1e5, -9.)]), BB, K.CX, K.CY, K.FOC, K.EYE[2], float(Q), LA, dep)
    A = sc.raw(sc.A); a = A[..., 3]; alb = A[..., :3] / np.maximum(a, 1e-3)[..., None]; lit = (kind[ids] != 1)[..., None]; n = pl[ids]; up = np.abs(n[..., 2]).astype(f32); sd = np.abs(n[..., 0]).astype(f32)
    nz = cv2.resize(fbm(h // 2, w // 2, (60, 20, 7), (1, .5, .45), seed + 3), (w, h), interpolation=cv2.INTER_LINEAR)
    amb = AMB_W + (AMB_S - AMB_W) * sd[..., None]; amb = amb + (AMB_R - amb) * (up ** 1.5)[..., None]
    k1, k2, k3 = K.cel_tone(L, nz); T = amb.copy(); gr = kind[ids] == 2; k1, k2, k3 = (np.where(gr, np.clip((L - u) / (v - u), 0, 1) ** 1.3, q).astype(f32) for q, u, v in ((k1, .01, .22), (k2, .10, .75), (k3, .55, 1.4)))      # open ground: a soft pool, no rim
    for t, k_ in zip(K.TONE[1:], (k1, k2, k3)): T = T + (np.maximum(t, amb) - T) * k_[..., None]
    T *= (.90 + .20 * np.clip(L, 0, 1.4))[..., None]; col = np.where(lit, alb * T, alb); base = np.where(lit, alb * amb * .92, alb)
    hz = (np.clip(1 - np.exp(-np.clip(dep - 62., 0, None) / 230.), 0, .60) * (dep < 1e5))[..., None]; col = col * (1 - hz) + HAZE * hz; base = base * (1 - hz) + HAZE * hz
    share = np.clip((col - base).sum(-1) / np.maximum(col.sum(-1), 1e-3), 0, 1)
    e = LA * (1 + .06 * nz); s1 = np.clip((e - .17) / .03 + .5, 0, 1); s2 = np.clip((e - .50) / .05 + .5, 0, 1); s2 = np.where(kind[ids] == 2, np.clip((LA - .42) / .45, 0, 1), s2).astype(f32); ar = np.where(lit, alb, .0) * ((s1 * .42 + s2 * .42) * (.75 + .35 * LA))[..., None] * (1 - .45 * hz)
    dn = lambda z: cv2.resize(z.astype(f32), (PW, PH), interpolation=cv2.INTER_AREA)
    a1 = dn(a); m1 = np.maximum(a1, 1e-3)[..., None]; col = dn(col * a[..., None]) / m1; share = dn(share * a) / m1[..., 0]; ar = dn(ar * a[..., None]); hz = dn(hz[..., 0])[..., None]
    if paint > 0:
        lab = np.where(kind[ids] == 2, 1, ids)[::Q, ::Q].copy(); p = repaint(cv2.GaussianBlur(col, (0, 0), .6), sizes, seed=seed + 1, lab=lab, mask=(a1 > .2).astype(f32), thr=(0, .006, .010), density=.9, jit=(.006, .03, .035), op=.75, dry=.2, curve=.35); col = col * (1 - paint) + p * paint
    kl, E = sc.K.layer(PH, PW), sc.E.layer(PH, PW); kl = np.dstack([kl[..., :3] * (1 - hz) + HAZE * hz * kl[..., 3:4], kl[..., 3:4]]); E = E * a1[..., None]
    out = hizli.ustune(col, kl); out = hizli.ustune(out, E); share = np.maximum(share * (1 - kl[..., 3]), E[..., 3]); ar = ar * (1 - kl[..., 3:4]) * (1 - E[..., 3:4])
    return np.dstack([out * a1[..., None], a1]).astype(f32), share.astype(f32), ar.astype(f32), dep


# ------------------------------------------------------------------------------------------------------------------ the city
def build(seed=5, bands=(0, 1, 2), paint=.7):
    hs, T, Lt, B = world(); out, sh, al, fires = [], [], [], []
    items = [(h.y, 'h', h) for h in hs] + [(q[2], 't', q) for q in T] + [(TEMPLE[1], 'T', None), (STOA[1], 'S', None), (WALL_Y - 28, 'W', None)] + [(y, 'w', (sg, hp)) for sg, y, hp in WRECK]
    for bi, (lo, hi) in enumerate(BANDS):
        if bi not in bands: out.append(np.zeros((PH, PW, 4), f32)); sh.append(np.zeros((PH, PW), f32)); al.append(np.zeros((PH, PW, 3), f32)); continue
        sc = K.Scene(); sc.Lt, sc.B = Lt, B[B[:, 1] < 1e9]; r = np.random.default_rng(seed + bi); it = [q for q in items if lo <= q[0] < hi] + [(a, 'g', (a, b)) for a, b in rows(max(OVER[bi], 31.), min(hi, 300.))]; it.sort(key=lambda q: (-q[0], q[1] != 'g')); fb = []
        for yy, kind, q in it:
            if kind == 'g': strip(sc, q[0], q[1], r)
            elif kind == 'h':
                fi = q.draw(sc)
                if q.burn > 0 and fi: fb.append(dict(fi, burn=q.burn, k=q.k, col=int(q.col), wins=q.wins, h=q.hp, smoke=not (yy < 92 and q.x > 0)))
            elif kind == 't':
                p = np.array([q[1], q[2], float(ground(q[1], q[2]))])
                if q[0] == 'c': AG.cypress(sc, p, q[3], seed=q[4])
                else: AG.olive(sc, p, 1.25, seed=q[4])
            elif kind == 'w':                                                                 # a broken cart and beams, burning
                x = float(street_x(yy)) + q[0] * 3.1; z = float(ground(x, yy)); k = kpx(yy); b3 = np.array([[x - .9, yy, z + .35], [x, yy, z + .55], [x + .9, yy, z + .35]]); fb.append(dict(base3=b3, root3=b3, y=yy - .3, burn=.6, k=k, col=1, wins=[], h=q[1], smoke=False))
                for j in range(4): stick(sc, np.array([x - 1.2 + .7 * j, yy - .5, z]), np.array([x - .5 + .35 * j, yy - .6, z + .6 + .4 * (j % 2)]), .10, EV.CHAR, 1, j)
            else: dict(T=temple, S=stoa, W=rampart)[kind](sc)
        L, s_, a_, dep = develop(sc, Lt, sc.B, 41 + bi, ((4, 2.2), (5, 2.6, 1.8), (5, 2.8, 1.8))[bi], paint * (1., .9, .65)[bi]); out.append(L); sh.append(s_); al.append(a_)
        for q in fb:
            base, root = proj(q['base3']), proj(q['root3']); x0, x1 = int(max(0, base[:, 0].min() - q['h'] * .9)), int(min(PW, base[:, 0].max() + q['h'] * .9)); y0, y1 = int(max(0, base[:, 1].min() - q['h'] * 1.8)), int(min(PH, max(base[:, 1].max(), root[:, 1].max()) + q['h'] * .4))
            if x1 - x0 < 4 or y1 - y0 < 4: continue
            ws = [(np.asarray(w), wy) for w, wy in q['wins'] if np.hypot(*(w[1] - w[0])) > 4 and _seen(dep, w, wy)]
            fires.append(dict(base=base, root=root, h=float(q['h']), k=q['k'], burn=q['burn'], depth=float(q['y']), band=bi, col=q['col'], smoke=q['smoke'], wins=[w for w, _ in ws], wmask=[_wmask(dep, w, wy) for w, wy in ws], mask=(K.in_front(dep, q['y'], (x0, y0, x1, y1)), x0, y0)))
    return dict(stack=np.dstack(out), share=np.dstack(sh), ares=np.dstack(al), fires=fires)


def city(**kw):
    """build with the eye of this shot; everything shared with k3 is put back afterwards"""
    keep = (K.FOC, K.CY, float(K.EYE[2]), AG._haze)
    try: K.FOC, K.CY, K.EYE[2], AG._haze = FC, M + HY, EH, (lambda c, y: rgb(c)); return build(**kw)
    finally: K.FOC, K.CY, K.EYE[2], AG._haze = keep


def hills():
    """dark ranges behind him, a few far fires: silhouettes only -> premult RGBA plate"""
    C = Cel(PW, PH); xs = np.linspace(-60, PW + 60, 160); r = np.random.default_rng(6); b = M + HY + 60
    for j, (y0, amp, col, sd) in enumerate(((HY - 52, 34, '#3a161c', 1), (HY - 22, 20, '#2c1118', 4))):
        y = M + y0 - amp * (np.sin(xs / 210. + sd) + .5 * np.sin(xs / 83. + 2.2 * sd) + .22 * np.sin(xs / 31. + sd)) - 26 * np.exp(-((xs - (330 if j else 1640)) / 260.) ** 2); C.fill(np.vstack([np.c_[xs, y], [[PW + 60, b + 60], [-60, b + 60]]]), col)
        for _ in range(26):
            x = r.uniform(0, PW); t = np.interp(x, xs, y) + r.uniform(6, 26); s = r.uniform(.8, 1.7); C.fill(np.array([[x - s, t], [x - s, t - 1.6 * s], [x + s, t - 1.6 * s], [x + s, t]]), '#d8702c' if r.random() < .6 else '#ffb45a', .8)
    return C.layer(PH, PW)
