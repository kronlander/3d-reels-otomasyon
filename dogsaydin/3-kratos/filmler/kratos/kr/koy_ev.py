"""koy_ev: the buildings of the burning village, drawn piece by piece into a koy_kit.Scene.

House(...) knows its box (for the shadows) before anything is drawn; .draw(sc) paints it: plastered walls with stone showing through, cracks,
a rubble plinth, openings with depth, lintels and shutters, soot tongues over burning windows, roofs of real tile courses with broken eaves,
burnt-through holes, or no roof at all: standing gables, broken wall tops with thickness, charred rafters and a fallen ridge beam.
Detail follows the scale k (px per metre): near k > 34, mid 18..34, far < 18."""
import math
import numpy as np
from motor.paint import rgb
from motor.ink import spl, resample
from .koy_kit import EYE, INK, proj, kpx, light_at
from .set_village import FOC

PLASTER = ['#efe3d0', '#e6d6bb', '#f2e8da', '#dcc6a6', '#e2c49a']
TILE = ['#b4522f', '#a8452a', '#9c4a30', '#b9603a']
STONE = ['#8d7a68', '#7c6a5b', '#9a8772', '#6e5c50', '#a4907a']
WOOD = '#5a3a28'; CHAR = '#0f0507'
SHUT = ['#4d6f7c', '#5b7a5e', '#7a4a34']


def _u(v): return np.asarray(v, float)


def ragged(r, P, amp, step):
    """polygon with its edges broken into short uneven bites"""
    P = np.asarray(P, float); out = []
    for a, b in zip(P, np.roll(P, -1, 0)):
        L = np.hypot(*(b - a)); m = max(1, int(L / step)); n = _u([-(b - a)[1], (b - a)[0]]) / max(L, 1e-6)
        for j in range(m): out.append(a + (b - a) * j / m + n * amp * r.uniform(-1, 1) * (j > 0))
    return np.array(out)


def blob(r, cx, cy, rx, ry, n=11, amp=.28):
    a = np.linspace(0, 2 * math.pi, n, endpoint=False) + r.uniform(0, .5); q = 1 + amp * r.uniform(-1, 1, n)
    return np.c_[cx + rx * q * np.cos(a), cy + ry * q * np.sin(a)]


def stick(sc, p0, p1, rad, col=CHAR, hot=None, seed=0, kind=1, taper=.75):
    """a beam between two world points, as a flat card at its own distance; hot = side of the glowing edge (+1 / -1)"""
    P = proj(np.array([p0, p1])); k0, k1 = kpx(p0[1]), kpx(p1[1]); d = P[1] - P[0]; L = np.hypot(*d)
    if L < 1.5: return
    n = _u([-d[1], d[0]]) / L; r = np.random.default_rng(seed); w0, w1 = max(.7, rad * k0), max(.6, rad * k1 * taper)
    m = max(2, int(L / 14)); t = np.linspace(0, 1, m + 1); c = P[0] + d * t[:, None]; w = w0 + (w1 - w0) * t
    up = c + n * (w * (1 + .22 * r.uniform(-1, 1, m + 1)))[:, None]; dn = c - n * (w * (1 + .22 * r.uniform(-1, 1, m + 1)))[:, None]
    tip = c[-1] + d / L * w1 * r.uniform(.6, 1.8) + n * w1 * r.uniform(-.7, .7)
    sc.card(np.vstack([up, [tip], dn[::-1]]), (p0[1] + p1[1]) / 2, col)
    if hot:
        e = (up if hot > 0 else dn); sc.K.line(e, max(.9, .42 * w0), '#ff8a34', taper=(.2, .3), seed=seed + 1, alpha=.85)


class House:
    def __init__(s, x, y, w=7., d=6., st=1, rot=0., roof='gx', pitch=.38, col=0, burn=0., sd=0, z=None, h=None, ex=(), ops=None, ground=None, wall=None, name='', pw=1.15, side_ops=None, stone=.35):
        s.x, s.y, s.w, s.d, s.st, s.rot, s.roof, s.pitch, s.col, s.burn, s.sd, s.ex, s.ops, s.name, s.side_ops, s.stone, s.pw = x, y, w, d, st, rot, roof, pitch, col, burn, sd, list(ex), ops, name, side_ops, stone, pw
        s.c, s.s = math.cos(rot), math.sin(rot); s.h = h if h else (3.0 if st == 1 else 5.7); s.r = np.random.default_rng(sd + 11)
        cs = [s.W(a, b, 0) for a in (-w / 2, w / 2) for b in (0, d)]
        s.z = float(np.mean([ground(p[0], p[1]) for p in cs]) if z is None and ground else (z or 0.)); s.k = kpx(y)
        s.rh = 0. if roof == 'flat' else pitch * (d / 2 if roof == 'gx' else w / 2 if roof == 'gy' else min(d, w) / 2 if roof == 'hip' else d * .6)
        s.alb = wall or str(s.r.choice(PLASTER)); s.tile = str(s.r.choice(TILE)); s.wins = []; s.rafters = []; s.skirt = s.r.random() < .28; s.frame = '#b39c84' if s.r.random() < .5 else '#8a7564'
        s.owner = -1

    def W(s, a, b, z): return np.array([s.x + a * s.c - b * s.s, s.y + a * s.s + b * s.c, getattr(s, 'z', 0.) + z])

    def V(s, a, b, z=0.): return np.array([a * s.c - b * s.s, a * s.s + b * s.c, z])

    # ---- shadow boxes: (cx, cy, cos, sin, ha, hb, z0, z1, owner)
    def boxes(s, i):
        s.owner = i; c = s.W(0, s.d / 2, 0); h = s.h * (.80 if s.col else 1.); out = [(c[0], c[1], s.c, s.s, s.w / 2, s.d / 2, s.z - 1, s.z + h, i)]
        if not s.col and s.rh > .2:
            for q, zz in ((.72, .36), (.38, .74)):
                ha, hb = (s.w / 2, s.d / 2 * q) if s.roof == 'gx' else (s.w / 2 * q, s.d / 2) if s.roof == 'gy' else (s.w / 2 * q, s.d / 2 * q)
                out.append((c[0], c[1], s.c, s.s, ha, hb, s.z + h, s.z + h + s.rh * zz, i))
        return out

    def light(s, pw=None):
        c = s.W(0, s.d * .5, s.h + (1.2 if s.col else s.rh + 1.3)); q = s.burn if pw is None else pw
        return (c[0], c[1], c[2], s.pw * q ** .8, (4.2 + 2.6 * q) * (1. if s.y < 52 else 1.15), s.owner)

    def spill(s):
        """small lights just outside the burning openings of a composed house: pools on the wall and the ground"""
        out = []; vis = s.vis()
        for side, ops in (('F', s.ops), (vis, s.side_ops)):
            if not ops or not side or s.burn <= 0: continue
            o, eu, _ = s.frame_of(side); n = np.cross(eu, _u([0, 0, 1.]))
            for u, v, w, h, kind, gl in ops:
                if gl > .05: p = o + eu * (u - .1) + _u([0, 0, v + h * .62]) + n * .62; out.append((p[0], p[1], p[2], .46 * gl, 1.15, s.owner))
        return out

    def vis(s):
        w, d, h = s.w, s.d, s.h; return 'L' if np.dot(EYE - s.W(-w / 2, d / 2, h / 2), s.V(-1, 0)) > 0 else 'R' if np.dot(EYE - s.W(w / 2, d / 2, h / 2), s.V(1, 0)) > 0 else None

    def frame_of(s, side): w, d = s.w, s.d; return {'F': (s.W(-w / 2, 0, 0), s.V(1, 0), w), 'R': (s.W(w / 2, 0, 0), s.V(0, 1), d), 'L': (s.W(-w / 2, d, 0), s.V(0, -1), d)}[side]

    # ---- helpers
    def edge(s, sc, P3, n, w=1.6, seed=0):
        """hot rim on an edge if the fires reach it"""
        P3 = np.asarray(P3, float); L = light_at(P3.mean(0) + _u(n) * .05, n, sc.Lt, sc.B)
        if L > .12: sc.K.line(proj(P3), w * min(2., max(.55, s.k / 40)), '#ffd08a' if L > .7 else '#ff8a3a', taper=(.12, .12), seed=seed, alpha=min(.95, .35 + L))

    def ink(s, sc, P3, w=1.9, seed=0, alpha=.95):
        """contour, thinner and redder with distance"""
        k = s.k; col = INK if k > 28 else '#23090d' if k > 17 else '#2c0e12'
        sc.K.line(proj(np.asarray(P3, float)), max(.7, w * min(1.35, k / 36.)), col, taper=(.08, .08), seed=s.sd * 7 + seed, alpha=alpha * (1. if k > 17 else .6))

    # ---- a wall
    def wall(s, sc, side, top=None):
        w, d, h, k, r = s.w, s.d, s.h, s.k, np.random.default_rng(s.sd * 13 + 'FLRB'.index(side))
        o, eu, L = {'F': (s.W(-w / 2, 0, 0), s.V(1, 0), w), 'R': (s.W(w / 2, 0, 0), s.V(0, 1), d), 'L': (s.W(-w / 2, d, 0), s.V(0, -1), d)}[side]
        gab = (s.roof == 'gx' and side != 'F') or (s.roof == 'gy' and side == 'F'); ez = _u([0, 0, 1.])
        if top is None: top = [(0, h), (L / 2, h + s.rh), (L, h)] if gab and s.rh > .15 else [(0, h), (L, h)]
        top = [tuple(q) for q in top]; poly = np.array([(0, -1.6)] + top + [(L, -1.6)])
        F = sc.face(o, eu, ez, poly, s.alb); F.clip(); base = rgb(s.alb); n = np.cross(eu, ez); sd = s.sd * 31 + ord(side)
        if k > 16:                                                                        # plaster: worn and patched
            for j in range(int(5 + L)):
                F.fill(blob(r, r.uniform(0, L), r.uniform(0, h), r.uniform(.4, 1.6), r.uniform(.3, .9)), '#6b5240' if r.random() < .6 else '#fff6e6', r.uniform(.07, .17))
            F.fill([(-.1, -1.6), (-.1, .10 + r.uniform(0, .3)), (L * .3, .22), (L * .6, .5), (L + .1, .2), (L + .1, -1.6)], '#5a4334', .30)
        if s.skirt and k > 14: F.fill([(0, -1.6), (0, 1.05), (L, 1.05), (L, -1.6)], '#8a3a2a', .55)      # a lime-red skirt on some houses
        if k > 22: s.stones(F, r, 0, L, -.5, .55, .30 if k > 34 else .40, ragged_top=True)
        # ---- plaster fallen off: stone behind it
        if k > 20:
            for j in range(int(round(L * s.stone * r.uniform(.6, 1.2)))):
                cx, cy = r.uniform(.3, L - .3), r.uniform(.5, h * .95); rx, ry = r.uniform(.45, 1.15), r.uniform(.3, .75)
                B = ragged(r, blob(r, cx, cy, rx, ry, 9, .35), .07, .22); F.fill(B, '#4f3b30'); F.clip(B); s.stones(F, r, cx - rx * 1.4, cx + rx * 1.4, cy - ry * 1.4, cy + ry * 1.4, .24, fill=False); F.unclip()
                F.line(np.vstack([B, B[:1]]), 1.3 * k / 45, '#2a1512', seed=sd + j, alpha=.8)
        if k > 24:                                                                        # corner stones on the near ones
            for u0, sg in ((0, 1), (L, -1)):
                v = .5
                while v < h - .3:
                    q = r.uniform(.24, .34); wd = r.uniform(.28, .55)
                    if r.random() < .55: F.fill(ragged(r, [(u0, v), (u0, v + q), (u0 + sg * wd, v + q * .95), (u0 + sg * wd * 1.05, v)], .02, .2), str(r.choice(STONE)), .85)
                    v += q + .03
        gl = s.burn > 0
        ops = (s.ops if side == 'F' else s.side_ops)
        if ops is None: ops = s.auto_ops(r, L, side)
        for j, q in enumerate(ops): s.opening(sc, F, r, q, sd + j * 5, n)
        if k > 20:                                                                        # cracks run from the openings and the top
            for j in range(int(2 + L * .35)):
                if ops and r.random() < .6: q = ops[int(r.integers(len(ops)))]; u, v = q[0] + q[2] / 2 * r.choice([-1, 1]), q[1] + q[3]
                else: u, v = r.uniform(.2, L - .2), h
                pts = [(u, v)]; a = r.uniform(.6, 2.5) if v < h - .1 else -r.uniform(.6, 2.5)
                for _ in range(int(r.integers(4, 8))): a += r.normal(0, .65); st_ = r.uniform(.14, .34); u += math.cos(a) * st_; v += math.sin(a) * st_; pts.append((u, v))
                F.line(pts, 1.6 * k / 45, '#24100f', taper=(.0, .7), seed=sd + 40 + j, alpha=.85, tremor=.6)
                if k > 34 and len(pts) > 4: F.line([pts[2], (pts[2][0] + r.uniform(-.3, .3), pts[2][1] + r.uniform(-.35, .1))], 1.1, '#24100f', taper=(0, .8), seed=sd + 60 + j, alpha=.8)
        if s.rh > 0 and not s.col and not gab: F.fill([(0, h), (L, h), (L, h - .34), (0, h - .26)], '#000000', .42)          # shade of the eaves
        F.unclip(); P = F.w3(poly); s.ink(sc, P[[0, 1]], seed=1 + ord(side)); s.ink(sc, P[1:-1], seed=2 + ord(side)); s.ink(sc, P[[-2, -1]], seed=3 + ord(side))
        return F

    def stones(s, F, r, u0, u1, v0, v1, sz, fill=True, ragged_top=False):
        """rubble courses: uneven rounded stones over dark mortar"""
        if fill:
            tp = [(u, v1 + (r.uniform(-.16, .12) if ragged_top else 0)) for u in np.linspace(u0, u1, max(3, int((u1 - u0) / .5)))]; F.fill([(u0, v0)] + tp + [(u1, v0)], '#463429')
        v = v0
        while v < v1 - sz * .3:
            q = sz * r.uniform(.75, 1.1); u = u0 - r.uniform(0, sz)
            while u < u1:
                w = sz * r.uniform(.9, 2.0)
                if v + q < v1 + .1 * sz:
                    c = rgb(str(r.choice(STONE))) * r.uniform(.8, 1.15); g = .10 * sz
                    F.fill(spl(np.array([(u + g, v + g), (u + g * r.uniform(.6, 2), v + q - g), (u + w - g * r.uniform(1, 2.4), v + q - g * r.uniform(.4, 1.6)), (u + w - g, v + g * r.uniform(.6, 1.8))]), True, n=4), np.clip(c, 0, 1))
                    F.fill([(u + 2 * g, v + g), (u + w - 2 * g, v + g), (u + w - 2.4 * g, v + q * .32), (u + 2.4 * g, v + q * .30)], '#1c0f0c', .28)
                u += w
            v += q

    def auto_ops(s, r, L, side):
        """(u, v, w, h, kind, glow): doors and windows for houses nobody composed by hand"""
        out = []; n = max(1, int(L / 2.5)); b = s.burn
        for fl in range(s.st):
            for i in range(n):
                if r.random() < .22: continue
                u = (i + .5) * L / n + r.uniform(-.25, .25); g = b * (r.random() < .85)
                if fl == 0 and side == 'F' and i == n // 2: out.append((u, 0., 1.05, 2.05, 'arch' if r.random() < .4 else 'door', g))
                else: out.append((u, .95 + 2.7 * fl, r.uniform(.62, .85), r.uniform(.95, 1.2), 'win', g))
        lim = s.h - (1.1 if s.col else .25); return [q for q in out if q[1] + q[3] < lim]

    def opening(s, sc, F, r, q, sd, n):
        """a hole with depth: jamb, lintel, sill, shutters; fire behind it (soot above, glow on the jamb) or darkness"""
        u, v, w, h, kind, gl = q; k = s.k; a, b = u - w / 2, u + w / 2
        if kind == 'arch': an = np.linspace(math.pi, 0, 11); O = np.vstack([[(a, v)], np.c_[u + w / 2 * np.cos(an), v + h - w / 2 + w / 2 * np.sin(an)], [(b, v)]])
        else: O = np.array([(a, v), (a, v + h), (b, v + h), (b, v)])
        if k > 9 and gl > .05:                                                            # soot tongues licked up the wall
            for j in range(3 if k > 18 else 1):
                sw = w * (.85 - .16 * j); sh = (1.75 - .42 * j) * (.7 + .6 * gl) * r.uniform(.8, 1.15); lean = -.22 * sh
                T = spl(np.array([(u - sw * .62, v + h * .90), (u - sw * .80, v + h + .22 * sh), (u - sw * .42 + lean * .4, v + h + .62 * sh), (u - sw * .30 + lean, v + h + sh), (u - .05 * w + lean * .5, v + h + .66 * sh),
                                  (u + sw * .22 + lean * .6, v + h + .86 * sh), (u + sw * .52, v + h + .42 * sh), (u + sw * .74, v + h + .16 * sh), (u + sw * .60, v + h * .90)]), True, n=6)
                F.fill(T, '#1a0b0a' if j else '#2a1510', (.42, .55, .72)[j])
        if k > 18:                                                                        # frame
            F.fill([(a - .13, v - (.10 if v > .2 else 0)), (a - .13, v + h + .10), (b + .13, v + h + .10), (b + .13, v - (.10 if v > .2 else 0))] if kind != 'arch' else
                   np.vstack([[(a - .16, v)], np.c_[u + (w / 2 + .16) * np.cos(np.linspace(math.pi, 0, 13)), v + h - w / 2 + (w / 2 + .16) * np.sin(np.linspace(math.pi, 0, 13))], [(b + .16, v)]]), s.frame)
        H = sc.face(F.o, F.eu, F.ev, O, '#12070b' if gl > .05 else '#170b11', kind=1); P = H.px(O)
        cam = float(np.dot(EYE - F.w3([(u, v)])[0], F.eu)); sg = 1 if cam > 0 else -1; jb = min(.32, .25 * w)          # the jamb we see is the one away from us
        x0 = a if sg > 0 else b; J = [(x0, v), (x0, v + h * (.98 if kind != 'arch' else .62)), (x0 + sg * jb * .62, v + h * (.93 if kind != 'arch' else .70)), (x0 + sg * jb * .62, v + .07)]
        if gl > .05:
            H.clip(); bot, tp = H.px([(u, v)])[0], H.px([(u, v + h)])[0]
            H.sc.E.grad(P, bot, tp, [(0, '#fff0b8', .98 * gl ** .4), (.34, '#ffc458', .96 * gl ** .4), (.70, '#f9812a', .92 * gl ** .4), (1., '#a8340f', .85 * gl ** .4)])
            if k > 16:                                                                    # what is left inside, black against it
                x = r.uniform(a, b); H.sc.E.fill(H.px([(x, v), (x + .10, v), (x + r.uniform(-.7, .7) + .08, v + h), (x + r.uniform(-.7, .7), v + h)]), '#2a0a08', .9)
                H.sc.E.fill(H.px(ragged(r, [(a, v), (a, v + h * r.uniform(.05, .2)), (u, v + h * r.uniform(.12, .3)), (b, v + h * r.uniform(.03, .16)), (b, v)], .05, .15)), '#3a0f08', .92)
            H.sc.E.fill(H.px(J), '#ffb35a', .9); H.unclip(); s.wins.append((H.px([(a, v), (a, v + h), (b, v + h), (b, v)]), float(H.w3([(u, v)])[0][1])))
        elif k > 16: F2 = sc.face(F.o, F.eu, F.ev, np.array(J), np.clip(rgb(s.alb) * .55, 0, 1))
        if k > 12: s.ink(sc, F.w3(np.vstack([O, O[:1]])), 1.4, sd)
        if k > 18:
            hot = gl > .05
            if kind != 'arch':
                l0, l1 = a - .24, b + .24; T = np.array([(l0, v + h - .01), (l0 + .02, v + h + .19), (l1, v + h + .17), (l1 + .02, v + h - .02)]); G = sc.face(F.o + n * .05, F.eu, F.ev, T, WOOD if not hot else '#2a130e'); s.ink(sc, G.w3(np.vstack([T, T[:1]])), 1.2, sd + 1)
                if hot: sc.K.line(G.px([T[0], T[3]]), max(1., 2. * k / 45), '#ffb45a', taper=(.1, .1), seed=sd, alpha=.9)
            if v > .3: T = np.array([(a - .18, v - .13), (a - .18, v), (b + .18, v), (b + .18, v - .13)]); G = sc.face(F.o + n * .08, F.eu, F.ev, T, '#a8937c'); s.ink(sc, G.w3(T[[1, 2, 3, 0, 1]]), 1.1, sd + 2)
            if kind == 'win' and r.random() < .72:                                        # shutters, some hanging by one hinge
                sc_ = str(np.random.default_rng(s.sd).choice(SHUT))
                for sg2, e in ((-1, a), (1, b)):
                    if r.random() < .22: continue
                    dr = r.uniform(-.22, .22) if r.random() < .35 else 0.; ww = w * .52; T = np.array([(e, v), (e, v + h), (e + sg2 * ww, v + h - dr), (e + sg2 * ww, v - dr)]) + [sg2 * .05, 0]
                    G = sc.face(F.o + n * .06, F.eu, F.ev, T, sc_ if not hot else '#33201a')
                    for z in np.linspace(.12, .9, 6 if k > 34 else 4): p0, p1 = T[0] * (1 - z) + T[1] * z, T[3] * (1 - z) + T[2] * z; sc.A.line(G.px([p0, p1]), 1.4 * k / 45, '#000000', taper=(.05, .05), seed=sd, alpha=.45)
                    s.ink(sc, G.w3(np.vstack([T, T[:1]])), 1.2, sd + 4)
        if kind in ('door', 'arch') and k > 18 and gl <= .05:                             # planks behind the frame
            D_ = O * [1, 1]; D_ = np.array([(a + .05, v), (a + .05, v + h * .72), (b - w * .45, v + h * .74), (b - w * .45, v)]); G = sc.face(F.o, F.eu, F.ev, D_, '#4a3226')
            for z in (.33, .66): sc.A.line(G.px([(a + (w * .5) * z, v), (a + (w * .5) * z, v + h * .72)]), 1.2, '#000000', seed=sd, alpha=.5)

    # ---- a tiled slope.  o = lower-left corner, eu along the eave, ev up the slope
    def slope(s, sc, o, eu, ev, U, V, seed, hole=None, trap=(0., 0.), ink=True):
        """trap = how far the upper corners come in (hip roofs, gable cuts)"""
        k = s.k; r = np.random.default_rng(seed); n = np.cross(eu, ev); cw = .30 if k > 34 else .42 if k > 20 else .8; ch = .42 if k > 34 else .55 if k > 20 else 1.
        nc = max(2, int(round(U / cw))); cw = U / nc; nr = max(2, int(round(V / ch))); ch = V / nr
        e0 = np.zeros(nc)                                                                 # broken eaves: tiles gone from the first course
        if k > 18 and s.burn + s.stone > .3:
            for _ in range(int(nc * .10) + 1): j = int(r.integers(nc)); e0[j:j + int(r.integers(1, 3))] = ch * r.choice([.5, 1.])
        low = []
        for j in range(nc):
            for q in ((0., .0), (.5, -.055), (1., 0.)) if k > 20 else ((0., 0.),): low.append(((j + q[0]) * cw, e0[j] + q[1]))
        low.append((U, e0[-1])); up = [(U - trap[1], V), (trap[0], V)]
        poly = np.array(low + up); F = sc.face(o, eu, ev, poly, s.tile, n); F.clip()
        base = rgb(s.tile)
        if k > 20:
            for i in range(nr):
                for j in range(nc):
                    c = base * r.uniform(.74, 1.22) + r.uniform(-.03, .03); F.fill([(j * cw, i * ch), (j * cw, (i + 1) * ch), ((j + 1) * cw, (i + 1) * ch), ((j + 1) * cw, i * ch)], np.clip(c, 0, 1), .8)
                    if r.random() < .05: F.fill([(j * cw, i * ch), (j * cw, (i + 1) * ch), ((j + 1) * cw, (i + 1) * ch), ((j + 1) * cw, i * ch)], '#170a08', .75)
            for j in range(nc): F.fill([(j * cw + cw * .62, -.1), (j * cw + cw * .62, V), (j * cw + cw * 1.02, V), (j * cw + cw * 1.02, -.1)], '#1d0705', .42)
            for i in range(nr + 1):                                                       # course lips
                t = np.linspace(0, 1, nc * 4 + 1); y = i * ch - .055 * np.abs(np.sin(t * nc * math.pi)); y = y + np.interp(t * nc, np.arange(nc + 1), r.normal(0, .018, nc + 1))
                sc.A.line(F.px(np.c_[t * U, y]), max(1., 2.4 * k / 45), '#1a0505', taper=(.02, .02), seed=seed + i, alpha=.8, tremor=.2)
                sc.A.line(F.px(np.c_[t * U, y + .05]), max(.7, 1.3 * k / 45), '#ffd0a0', taper=(.02, .02), seed=seed + i, alpha=.28, tremor=.2)
        else:
            for i in range(1, nr): sc.A.line(F.px([(0, i * ch), (U, i * ch)]), max(.6, 2 * k / 45), '#1a0505', taper=(.02, .02), seed=seed + i, alpha=.6)
            for j in range(max(2, nc)): F.fill(blob(r, r.uniform(0, U), r.uniform(0, V), .8, .5), '#2a0d0a' if r.random() < .6 else '#f0a070', .22)
        H = None
        if hole: H = s.hole(sc, F, r, hole, cw, ch, nc, nr, n)
        F.unclip(); P = F.w3(poly)
        if ink:
            s.ink(sc, P[:len(low)], 1.8, seed + 71); s.ink(sc, P[[len(low) - 1, len(low)]], 1.7, seed + 72); s.ink(sc, P[len(low):], 1.7, seed + 73); s.ink(sc, P[[-1, 0]], 1.7, seed + 74)
        up_ = np.cross(n, eu); up_ = up_ if up_[2] > 0 else -up_; s.edge(sc, P[len(low):], n + _u([0, 0, .6]), 2.0, seed + 75)
        return F, H

    def hole(s, sc, F, r, hole, cw, ch, nc, nr, n):
        """burnt through: a stepped hole (whole tiles gone), battens and rafters black over the fire"""
        c0, c1, r0, r1 = [int(round(q)) for q in (hole[0] * nc, hole[1] * nc, hole[2] * nr, hole[3] * nr)]; c1, r1 = max(c1, c0 + 2), max(r1, r0 + 2); m = c1 - c0
        lo = np.clip(r0 + np.abs(np.linspace(-1, 1, m)) ** 2 * (r1 - r0) * .35 + r.integers(-1, 2, m) * .8, 0, r1 - 1).round(); hi = np.clip(r1 - np.abs(np.linspace(-1, 1, m)) ** 2 * (r1 - r0) * .35 + r.integers(-1, 2, m) * .8, lo + 1, nr).round()
        P = []
        for j in range(m): P += [((c0 + j) * cw, lo[j] * ch), ((c0 + j + 1) * cw, lo[j] * ch - .05)]
        for j in range(m)[::-1]: P += [((c0 + j + 1) * cw, hi[j] * ch), ((c0 + j) * cw, hi[j] * ch)]
        P = np.array(P); F.fill(ragged(r, P.mean(0) + (P - P.mean(0)) * 1.22, .08, .3), '#160706', .55)             # scorched tiles round it
        H = sc.face(F.o, F.eu, F.ev, P, '#1a0706', n, kind=1); H.clip(); px = H.px(P); b, t = px[px[:, 1].argmax()], px[px[:, 1].argmin()]
        sc.E.grad(px, (0, b[1]), (0, t[1]), [(0, '#ffe49a', .95), (.5, '#ff9a34', .95), (1, '#c23c10', .9)])
        for j in range(c0, c1 + 1, 2 if s.k > 34 else 1): x = j * cw + .05; sc.E.fill(H.px([(x, r0 * ch - .5), (x + .13, r0 * ch - .5), (x + .10, r1 * ch + .5), (x - .02, r1 * ch + .5)]), CHAR, .96)
        for i in range(int(lo.min()), int(hi.max()) + 1): sc.E.fill(H.px([(c0 * cw, i * ch), (c1 * cw, i * ch), (c1 * cw, i * ch + .07), (c0 * cw, i * ch + .07)]), CHAR, .8)
        H.unclip(); sc.K.line(H.px(np.vstack([P, P[:1]])), max(1., 2.2 * s.k / 45), '#ffb04a', taper=(0, 0), seed=s.sd, alpha=.8, tremor=.5); return H.w3([(P[:, 0].mean(), lo.mean() * ch + .05)])[0], (c1 - c0) * cw, H

    def ridge(s, sc, p0, p1, seed=0):
        """row of cap tiles along a ridge"""
        k = s.k
        if k < 14: return
        p0, p1 = _u(p0), _u(p1); L = np.linalg.norm(p1 - p0); m = max(2, int(L / .42)); r = np.random.default_rng(seed); n = _u([p0[0] - EYE[0], p0[1], 0]); n = -n / np.linalg.norm(n)
        for j in range(m):
            if r.random() < .10: continue
            a, b = p0 + (p1 - p0) * j / m, p0 + (p1 - p0) * (j + 1.12) / m; t = np.linspace(0, 1, 5); z = .05 + .16 * np.sin(np.pi * (.15 + .7 * t))
            P3 = np.vstack([a - [0, 0, .06], np.c_[a[0] + (b - a)[0] * t, a[1] + (b - a)[1] * t, a[2] + (b - a)[2] * t + z], b - [0, 0, .06]]); sc.poly3(P3, np.clip(rgb(s.tile) * r.uniform(.85, 1.25), 0, 1), n + _u([0, 0, .9])); s.ink(sc, P3[1:-1], 1.2, seed + j)
        s.edge(sc, [p0 + [0, 0, .2], p1 + [0, 0, .2]], n * .3 + _u([0, 0, 1.]), 2.0, seed + 5)

    def box(s, sc, a0, a1, b0, b1, z0, z1, col, seed=0, stones=False):
        """an axis-aligned block of the house: top, the side we see, front"""
        r = np.random.default_rng(s.sd + seed); W = s.W; q = lambda *c: np.array([W(*p) for p in c])
        if EYE[2] > s.z + z1: P = q((a0, b0, z1), (a0, b1, z1), (a1, b1, z1), (a1, b0, z1)); sc.poly3(P, np.clip(rgb(col) * 1.04, 0, 1), (0, 0, 1)); s.ink(sc, np.vstack([P, P[:1]]), 1.3, seed)
        for a, sg in ((a0, -1), (a1, 1)):
            if np.dot(EYE - W(a, b0, z0), s.V(sg, 0)) > 0: P = q((a, b0, z0), (a, b0, z1), (a, b1, z1), (a, b1, z0)); sc.poly3(P, col, s.V(sg, 0)); s.ink(sc, np.vstack([P, P[:1]]), 1.3, seed + 1)
        F = sc.face(W(a0, b0, z0), s.V(1, 0), _u([0, 0, 1.]), np.array([(0, 0), (0, z1 - z0), (a1 - a0, z1 - z0), (a1 - a0, 0)]), col)
        if stones: F.clip(); s.stones(F, r, 0, a1 - a0, 0, z1 - z0, .30 if s.k > 34 else .42, fill=True); F.unclip()
        s.ink(sc, F.w3(np.vstack([F.poly, F.poly[:1]])), 1.4, seed + 2); return F

    # ---- the whole house
    def draw(s, sc):
        w, d, h, rh, k = s.w, s.d, s.h, s.rh, s.k; e = s.W; vis = 'L' if np.dot(EYE - e(-w / 2, d / 2, h / 2), s.V(-1, 0)) > 0 else 'R' if np.dot(EYE - e(w / 2, d / 2, h / 2), s.V(1, 0)) > 0 else None
        fire = None
        if s.col: fire = s.ruin(sc, vis)
        else:
            if s.roof == 'gx' and EYE[2] > s.z + h: s.back(sc)
            if vis: s.wall(sc, vis)
            s.wall(sc, 'F'); o = .38; H = None; hole = None if s.burn <= 0 else (.24, .80, .16, .94) if s.name == 'big' else (.28, .74, .22, .84)
            if s.roof == 'gx':
                V = math.hypot(d / 2, rh) + o; ev = s.V(0, d / 2, rh); ev = ev / np.linalg.norm(ev); o0 = e(-w / 2 - .3, 0, h) - ev * o; F, H = s.slope(sc, o0, s.V(1, 0), ev, w + .6, V, s.sd + 300, hole)
                s.ridge(sc, e(-w / 2 - .3, d / 2, h + rh), e(w / 2 + .3, d / 2, h + rh), s.sd + 5); s.verge(sc, vis, o0, ev, V)
            elif s.roof == 'gy':
                for sd_, sg in (('L', -1), ('R', 1)):
                    ev = s.V(-sg * w / 2, 0, rh); V = np.linalg.norm(ev) + o; ev = ev / np.linalg.norm(ev); n = np.cross(s.V(0, sg), ev)
                    o0 = e(sg * w / 2, -.35 if sg > 0 else d + .3, h) - ev * o
                    if np.dot(EYE - o0, n) <= 0: continue
                    ho = hole if (sd_ == vis or vis is None) else None
                    F, q = s.slope(sc, o0, s.V(0, sg), ev, d + .65, V, s.sd + 300 + sg, ho); H = q or H
                s.ridge(sc, e(0, -.35, h + rh), e(0, d + .3, h + rh), s.sd + 5)
                for sg in (-1, 1): P = np.array([e(sg * (w / 2 + .33), -.36, h - .30), e(0, -.36, h + rh + .02), e(0, -.36, h + rh - .17), e(sg * (w / 2 + .33), -.36, h - .50)]); sc.poly3(P, '#6b4430', s.V(0, -1)); s.ink(sc, np.vstack([P, P[:1]]), 1.2, s.sd + 9)
            elif s.roof == 'hip':
                q = min(w, d) / 2; ev = s.V(0, q, rh); V = np.linalg.norm(ev) + o; ev = ev / np.linalg.norm(ev); m = q + .3
                for sg, nm in ((-1, 'L'), (1, 'R')):
                    if nm != vis: continue
                    es = s.V(-sg * q, 0, rh); Vs = np.linalg.norm(es) + o; es = es / np.linalg.norm(es); s.slope(sc, e(sg * w / 2, 0 if sg > 0 else d, h) - es * o + s.V(0, -sg * .3), s.V(0, sg), es, d + .6, Vs, s.sd + 340 + sg, None, (d / 2 + .3, d / 2 + .3))
                F, H = s.slope(sc, e(-w / 2 - .3, 0, h) - ev * o, s.V(1, 0), ev, w + .6, V, s.sd + 300, hole, (m, m)); s.ridge(sc, e(-w / 2 + q, q, h + rh), e(w / 2 - q, q, h + rh), s.sd + 5)
            else: H = s.flat(sc, vis)
            if s.burn > 0:
                c, ww = (H[0], H[1]) if H else (e(0, d / 2, h + .1), w * .5); eu = s.V(1, 0) if s.roof != 'gy' else s.V(0, 1) * (1 if vis == 'R' else -1) if vis else s.V(1, 0)
                b3 = np.array([c - eu * ww * .40, c, c + eu * ww * .40]); fire = dict(base3=b3, root3=b3 + s.V(0, .55) - [0, 0, .05], y=float(c[1]) + .6)
                if k > 18 and s.roof != 'flat':                                           # charred rafters still standing in the hole, black against the fire
                    rr = np.random.default_rng(s.sd + 88); m = 6 if k > 34 else 4
                    for j in range(m):
                        t_ = -.42 + .84 * (j + rr.uniform(-.2, .2)) / (m - 1); p0 = c + eu * ww * t_ + s.V(0, .15) - [0, 0, .35]; ln = rr.uniform(.8, 1.7) if j % 2 else rr.uniform(.35, .8)
                        stick(sc, p0, p0 + eu * rr.uniform(-.65, .45) * ln + s.V(0, .12) + [0, 0, ln], .085, CHAR, 1 if j % 2 else -1, s.sd + 700 + j)
                    if k > 34: stick(sc, c - eu * ww * .46 + s.V(0, .1) + [0, 0, .55], c + eu * ww * .30 + s.V(0, .1) + [0, 0, 1.15], .10, CHAR, 1, s.sd + 720)
        for q in s.ex: getattr(s, 'x_' + q[0])(sc, *q[1:])
        return fire

    def back(s, sc): pass

    def verge(s, sc, vis, o0, ev, V):
        """edge board of the slope on the gable we see"""
        if not vis: return
        a = -.0 if vis == 'L' else s.w + .6; P = np.array([o0 + s.V(a, 0), o0 + s.V(a, 0) + ev * V, o0 + s.V(a, 0) + ev * V - [0, 0, .2], o0 + s.V(a, 0) - [0, 0, .2]]); sc.poly3(P, '#5f3b2a', s.V(-1 if vis == 'L' else 1, 0)); s.ink(sc, np.vstack([P, P[:1]]), 1.2, s.sd + 8)
        q = np.array([s.W((-1 if vis == 'L' else 1) * (s.w / 2 + .3), s.d / 2, s.h + s.rh), s.W((-1 if vis == 'L' else 1) * (s.w / 2 + .3), s.d + .3, s.h - .25)]); s.ink(sc, q, 1.4, s.sd + 12)

    def flat(s, sc, vis):
        """flat clay roof with a worn parapet; burning ones are open in the middle"""
        w, d, h, e = s.w, s.d, s.h, s.W; t = .28; r = np.random.default_rng(s.sd + 9)
        if EYE[2] < s.z + h: s.box(sc, -w / 2, w / 2, 0, t, h, h + .3, s.alb, 21); return None
        P = np.array([e(-w / 2, 0, h), e(-w / 2, d, h), e(w / 2, d, h), e(w / 2, 0, h)]); sc.poly3(P, '#a98d70', (0, 0, 1)); F = sc.face(e(-w / 2, 0, h), s.V(1, 0), s.V(0, 1), np.array([(0, 0), (0, d), (w, d), (w, 0)]), '#a98d70', (0, 0, 1)); H = None
        F.clip()
        for j in range(5): F.fill(blob(r, r.uniform(0, w), r.uniform(0, d), 1.2, .7), '#5a4334', .25)
        if s.burn > 0:
            B = ragged(r, blob(r, w * .5, d * .5, w * .30, d * .30, 10, .2), .1, .35); F.fill(B * 1. + (B - B.mean(0)) * .2, '#1a0b08', .6); G = sc.face(F.o, F.eu, F.ev, B, '#1a0706', (0, 0, 1), kind=1); px = G.px(B)
            sc.E.grad(px, (0, px[:, 1].max()), (0, px[:, 1].min()), [(0, '#ffd27a', .95), (1, '#d8500f', .95)])
            for x in np.linspace(w * .25, w * .75, 6): sc.E.fill(G.px([(x, d * .15), (x + .16, d * .15), (x + .16, d * .85), (x, d * .85)]), CHAR, .95)
            sc.K.line(np.vstack([px, px[:1]]), 1.6 * s.k / 45, '#ffb04a', taper=(0, 0), alpha=.8); H = (F.w3([(w * .5, d * .32)])[0], w * .55, G)
        F.unclip(); z = h + .32
        for a0, a1, b0, b1 in ((-w / 2, w / 2, d - t, d), (-w / 2, -w / 2 + t, 0, d), (w / 2 - t, w / 2, 0, d), (-w / 2, w / 2, 0, t)): s.box(sc, a0, a1, b0, b1, h - .02, z, s.alb, 20)
        return H

    def ruin(s, sc, vis):
        """no roof any more: gables still up, wall tops broken, the ridge beam down, rafters black against the fire inside"""
        w, d, h, rh, k, e = s.w, s.d, s.h, max(s.rh, 1.1), s.k, s.W; r = np.random.default_rng(s.sd + 77); t = .42; far = 'R' if vis == 'L' else 'L'
        def jag(L, amp):
            """broken masonry: a slow slump of the wall top, stepped in stones of uneven width, one deeper breach"""
            u, P = 0., []; f1, f2, c0, br = r.uniform(.5, .9), r.uniform(1.4, 2.2), r.uniform(0, 6), r.uniform(.25, .75) * L
            while u < L - 1e-6:
                w_ = min(L - u, r.uniform(.22, .62)); m = u + w_ / 2; q = .5 + .32 * math.sin(m * f1 + c0) + .18 * math.sin(m * f2 + 2 * c0); q = max(0., q) * amp + 1.0 * amp * math.exp(-((m - br) / .55) ** 2)
                v = h - round(min(q, amp * 1.35) / .17) * .17 + r.uniform(-.03, .03); P += [(u, v), (min(L, u + w_), v + r.uniform(-.07, .04))]; u += w_
            return P
        # inside faces
        def inner(P3, n):
            P = proj(P3); sc.card(P, float(e(0, d + .5, 0)[1]) + 1., '#2a0f0c'); b, tp = P[:, 1].max(), P[:, 1].min()
            sc.E.grad(P, (0, b), (0, tp), [(0, '#ffc863', 1.), (.30, '#ee7c26', .97), (.52, '#9a3510', .95), (.74, '#4a160c', .95), (1., '#200a08', .95)])
            if k > 18:                                                                    # courses of stone, darker joints, a few blackened blocks
                sc.E.clip(P); x0, x1 = P[:, 0].min(), P[:, 0].max(); y = b
                while y > tp:
                    q = k * r.uniform(.24, .34); x = x0 - r.uniform(0, q)
                    while x < x1: w_ = q * r.uniform(1., 2.1); v = r.random(); sc.E.fill([(x + 2, y - 2), (x + 2, y - q), (x + w_ - 1, y - q + r.uniform(-1, 2)), (x + w_ - 1, y - 2)], '#1a0705' if v < .5 else '#ffb050', .34 * v if v < .5 else .16 * (v - .5)); x += w_
                    sc.E.line([(x0, y), (x1, y + r.uniform(-1, 1))], 1.6 * k / 45, '#2a0b07', taper=(0, 0), seed=int(y), alpha=.45); y -= q
                sc.E.unclip()
            return P
        bk = jag(w, .9); inner(np.array([e(-w / 2, d, .2)] + [e(-w / 2 + u, d, v) for u, v in bk] + [e(w / 2, d, .2)]), s.V(0, -1))
        a = w / 2 if far == 'R' else -w / 2; g = [(0, h), (d * .28, h + rh * .5), (d * .5, h + rh * .86), (d * .62, h + rh * .55), (d * .80, h + rh * .10), (d, h - .3)]; inner(np.array([e(a, 0, .2)] + [e(a, b, z) for b, z in g] + [e(a, d, .2)]), s.V(-1 if far == 'R' else 1, 0))
        s.ink(sc, [e(a, b, z) for b, z in g], 1.6, 3)
        yf = float(e(0, d * .52, 0)[1]); up = -1 if vis == 'L' else 1; zz = lambda b, q=1.: h + rh * q * (1 - abs(b - d / 2) / (d / 2))
        for j in range(4): b = d * r.uniform(.7, .95); a0 = r.uniform(-w * .4, w * .4); stick(sc, e(a0, b, .3), e(a0 + r.uniform(-1.2, 1.2), b - .2, h + r.uniform(-.4, .9)), .09, '#1a0806', 0, s.sd + j)
        av = -w / 2 if vis == 'L' else w / 2; sg = 1 if vis == 'L' else -1                  # beams that still hang on the standing gable
        stick(sc, e(av - sg * .2, d / 2, h + rh * .90), e(av + sg * w * .72, d * .45, h - .9), .17, CHAR, 1 if sg < 0 else -1, s.sd + 20)
        for j, q in enumerate((.10, .25, .43)):
            b1 = d * .5; top_ = h + rh * .9 - q * w * .72 / (w * .72) * 1.6 * (1 if j else .7); a0 = av + sg * w * q
            stick(sc, e(a0, .1, h - .1), e(a0 + sg * r.uniform(-.1, .25), b1, top_ + .1), .10, CHAR, 1, s.sd + 30 + j)
        for j in range(5):                                                                # fallen ones, leaning over the front wall
            a0 = -w / 2 + w * (.16 + .17 * j) + r.uniform(-.2, .2); ln = r.uniform(1.4, 2.6); q = r.uniform(-.9, .9); b = d * r.uniform(.12, .34); z = h - r.uniform(.9, 1.5)
            stick(sc, e(a0, b, z), e(a0 + q * ln, b - .25, z + ln * math.sqrt(1 - .75 * q * q)), .10, CHAR, 1 if q > 0 else -1, s.sd + 40 + j)
        # outer walls with their thickness
        if vis:
            L = d; g2 = [(0, h - .1), (L * .14, h + rh * .26), (L * .20, h + rh * .30), (L * .47, h + rh * .92), (L * .53, h + rh * .90), (L * .60, h + rh * .62), (L * .70, h + rh * .56), (L * .78, h + rh * .16), (L * .9, h - .25), (L, h - .5)]
            if vis == 'R': g2 = [(L - u, v) for u, v in g2][::-1]
            o, eu = (e(-w / 2, d, 0), s.V(0, -1)) if vis == 'L' else (e(w / 2, 0, 0), s.V(0, 1)); inw = s.V(sg, 0) * t
            for p, q in zip(g2[:-1], g2[1:]): A_, B_ = o + eu * p[0] + _u([0, 0, p[1]]), o + eu * q[0] + _u([0, 0, q[1]]); nn = np.cross(B_ - A_, inw); nn = nn if nn[2] > 0 else -nn; sc.poly3(np.array([A_, B_, B_ + inw, A_ + inw]), '#b79a7c', nn + _u([0, 0, .001]))
            s.wall(sc, vis, g2); s.hotline(sc, [o + eu * u + _u([0, 0, v]) for u, v in g2], 2.4)
        fr = jag(w, 1.15); fr[0] = (0., h - (.35 if vis == 'L' else .8)); inw = s.V(0, 1) * t
        for p, q in zip(fr[:-1], fr[1:]):
            A_, B_ = e(-w / 2 + p[0], 0, p[1]), e(-w / 2 + q[0], 0, q[1])
            if abs(p[1] - q[1]) < .15: sc.poly3(np.array([A_, B_, B_ + inw, A_ + inw]), '#b79a7c', (0, 0, 1))
        s.wall(sc, 'F', fr); s.hotline(sc, [e(-w / 2 + u, 0, v) for u, v in fr], 2.6)
        b3 = np.array([e(-w * .40, d * .5, h - .75), e(0, d * .5, h - .55), e(w * .40, d * .5, h - .75)]); return dict(base3=b3, root3=b3 - [0, 0, 1.2], y=yf)

    def hotline(s, sc, P3, w):
        """glowing tops of the broken masonry: only where a stone looks up into the fire, stone by stone, dying away from the flames"""
        P3 = np.asarray(P3, float); P = proj(P3); r = np.random.default_rng(s.sd * 5 + len(P)); c = proj(np.array([s.W(0, s.d * .5, s.h)]))[0]; R = s.w * .55 * s.k
        for i in range(len(P) - 1):
            d = P[i + 1] - P[i]; L = np.hypot(*d)
            if L < 2.5 or abs(d[0]) < .45 * L: continue                                   # upright faces of the steps stay dark
            q = math.exp(-(np.hypot(*((P[i] + P[i + 1]) / 2 - c)) / R) ** 2) * r.uniform(.65, 1.15)
            if q < .22 or r.random() < .10: continue
            u0, u1 = r.uniform(0, .12), 1 - r.uniform(0, .18); sc.K.line(P[i] + d * np.linspace(u0, u1, max(3, int(L / 6)))[:, None], max(.9, w * s.k / 42 * (.55 + .8 * min(1., q))), '#ffcf86' if q > .80 else '#ff9a44' if q > .45 else '#b8501f', taper=(.25, .35), seed=s.sd + i, alpha=min(.95, .35 + .7 * q), tremor=.6)

    # ---- attachments
    def x_chimney(s, sc, a, b, hh=1.0): z = s.h + s.rh * .45; s.box(sc, a - .3, a + .3, b, b + .5, z - .4, z + hh, '#cdb79c', 61); s.box(sc, a - .38, a + .38, b - .08, b + .58, z + hh, z + hh + .14, '#a8917a', 62)

    def x_balcony(s, sc, a0, a1, z, out=1.05, broken=0):
        """wooden gallery on the front wall: joists, deck, posts and rail; its shadow comes from the light pass"""
        r = np.random.default_rng(s.sd + 400); W = s.W; n = s.V(0, -1); m = max(3, int((a1 - a0) / .55))
        for a in np.linspace(a0 + .1, a1 - .1, m): sc.poly3(np.array([W(a, -out, z - .16), W(a, 0, z - .16), W(a, 0, z - .30), W(a, -out, z - .30)]), '#3a241a', s.V(1 if W(a, 0, 0)[0] < 0 else -1, 0))
        D = np.array([W(a0, -out, z), W(a0, 0, z), W(a1, 0, z), W(a1, -out, z)]); sc.poly3(D, '#7a5238', (0, 0, 1)); s.ink(sc, np.vstack([D, D[:1]]), 1.3, 400)
        E_ = np.array([W(a0, -out, z), W(a1, -out, z), W(a1, -out, z - .15), W(a0, -out, z - .15)]); sc.poly3(E_, '#8a5e40', n); s.ink(sc, np.vstack([E_, E_[:1]]), 1.3, 401)
        ps = np.linspace(a0 + .06, a1 - .06, m * 2 + 1)
        for j, a in enumerate(ps):
            if broken and .52 < j / len(ps) < .80: continue
            hh = .95 if j % 4 else (1.02 if s.k < 30 else 2.15); ww = .035 if j % 4 else .065; lean = r.uniform(-.05, .05)
            P = np.array([W(a - ww, -out, z), W(a - ww + lean, -out, z + hh), W(a + ww + lean, -out, z + hh), W(a + ww, -out, z)]); sc.poly3(P, '#6b4630', n)
            if s.k > 24: s.ink(sc, P, 1.0, 410 + j)
        for q0, q1 in (((a0, .95), (a0 + (a1 - a0) * (.53 if broken else 1.), .95)),) + ((((a0 + (a1 - a0) * .80, .95), (a1, .95)),) if broken else ()):
            P = np.array([W(q0[0], -out, z + q0[1] - .05), W(q0[0], -out, z + q0[1] + .06), W(q1[0], -out, z + q1[1] + .06), W(q1[0], -out, z + q1[1] - .05)]); sc.poly3(P, '#8a5e40', n); s.ink(sc, np.vstack([P, P[:1]]), 1.1, 430)
        if broken: stick(sc, W(a0 + (a1 - a0) * .53, -out, z + .95), W(a0 + (a1 - a0) * .72, -out - .2, z - .5), .05, '#3a2016', 0, 431)
        for a in (a0 + .15, a1 - .15): stick(sc, W(a, -.02, z - 1.0), W(a, -out + .1, z - .2), .06, '#2a1812', 0, 432, taper=1.)

    def x_stairs(s, sc, a0, a1, z, out=1.15, steps=None):
        """outside stone stair up the front wall from a0 (ground) to a1 (height z)"""
        m = steps or max(5, int(z / .27)); W = s.W; r = np.random.default_rng(s.sd + 500); da = (a1 - a0) / m; dz = z / m; sg = 1 if a1 > a0 else -1; pr = [(a0, -1.2)]
        for i in range(m): pr += [(a0 + i * da, (i + 1) * dz), (a0 + (i + 1) * da, (i + 1) * dz)]
        land = a1 + sg * 1.1; pr += [(land, z), (land, -1.2)]
        for i in range(m)[::-1]:
            A_ = np.array([W(a0 + i * da, -out, (i + 1) * dz), W(a0 + i * da, 0, (i + 1) * dz), W(a0 + (i + 1) * da, 0, (i + 1) * dz), W(a0 + (i + 1) * da, -out, (i + 1) * dz)]); sc.poly3(A_, '#c9b59b', (0, 0, 1)); s.ink(sc, A_[[0, 1, 2, 3]], 1.0, 500 + i)
            if np.dot(EYE - W(a0 + i * da, 0, 0), s.V(-sg, 0)) > 0: R_ = np.array([W(a0 + i * da, -out, i * dz), W(a0 + i * da, -out, (i + 1) * dz), W(a0 + i * da, 0, (i + 1) * dz), W(a0 + i * da, 0, i * dz)]); sc.poly3(R_, '#a8937c', s.V(-sg, 0)); s.ink(sc, np.vstack([R_, R_[:1]]), 1.0, 530 + i)
        L_ = np.array([W(a1, -out, z), W(a1, 0, z), W(land, 0, z), W(land, -out, z)]); sc.poly3(L_, '#c9b59b', (0, 0, 1)); s.ink(sc, np.vstack([L_, L_[:1]]), 1.1, 560)
        o = W(min(a0, land), -out, 0); uv = np.array([(abs(p[0] - min(a0, land)), p[1]) for p in pr]); F = sc.face(o, s.V(1, 0), _u([0, 0, 1.]), uv, s.alb); F.clip()
        for j in range(4): F.fill(blob(r, r.uniform(0, abs(land - a0)), r.uniform(0, z), .9, .5), '#6b5240', .16)
        if s.k > 26: s.stones(F, r, 0, abs(land - a0), -1.2, .5, .32, ragged_top=True)
        an = np.linspace(math.pi, 0, 9); u = abs(a1 - min(a0, land)) - .1
        if z > 2.2: F.fill(np.vstack([[(u - .55, 0)], np.c_[u + .55 * np.cos(an), 1.05 + .55 * np.sin(an)], [(u + .55, 0)]]), '#1a0d0c', .9)          # the arch under the landing
        F.unclip(); s.ink(sc, F.w3(uv), 1.6, 570)
        if s.k > 26: s.edge(sc, [W(p[0], -out, p[1]) for p in pr[1:-1]], (0, -.2, 1), 1.6, 571)

    def x_pots(s, sc, a, b, n=3):
        """jars by the door"""
        r = np.random.default_rng(s.sd + 600)
        for j in range(n):
            q = r.uniform(.8, 1.2); p = s.W(a + j * .55, -b - r.uniform(0, .3), 0); jar(sc, p, .75 * q, str(r.choice(['#a85a34', '#8d4a2c', '#b9704a'])), s.sd + j)


JAR = np.array([(-.12, 0), (-.30, .30), (-.36, .58), (-.26, .82), (-.11, .92), (-.13, 1.02), (.13, 1.02), (.11, .92), (.26, .82), (.36, .58), (.30, .30), (.12, 0)])


def jar(sc, p, hgt, col, seed=0, tilt=0.):
    """an amphora standing at world point p; lit side from the fires"""
    c, s = math.cos(tilt), math.sin(tilt); Q = spl(JAR, True, corners=(0, 5, 6, 11), n=5) * hgt; Q = np.c_[Q[:, 0] * c - Q[:, 1] * s, Q[:, 0] * s + Q[:, 1] * c]; y = p[1]; k = kpx(y); o = proj(p)
    P = o + np.c_[Q[:, 0], -Q[:, 1]] * k; L, R = (light_at(p + _u([0, -.05, hgt * .6]), (sg, -.5, .3), sc.Lt, sc.B) for sg in (-1, 1)); b = rgb(col); fid = sc.card(P, y, np.clip(b * [.20, .13, .20], 0, 1))
    sg, L = (1, R) if R > L else (-1, L)
    if L > .08: sc.A.clip(P); sc.A.fill(P + [sg * hgt * k * .26, 0], np.clip(b * (_u([.55, .30, .2]) if L < .4 else _u([1.05, .62, .32])), 0, 1)); sc.A.unclip()
    sc.K.line(np.vstack([P, P[:1]]), max(.8, 1.3 * k / 45), INK, taper=(.05, .05), seed=seed)
