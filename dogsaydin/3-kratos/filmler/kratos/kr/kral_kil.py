"""k13 barbarian king: everything hairy.  The pelt mantle (overlapping locks combed away from the neck over a sculpted body), the locks of
the beard, two braids with bronze rings, tufts at the bracer.  Each lock is a drawn shape: flat tone, a lit side, a dark root, two inked
edges.  Roots are sampled once on the sculpture at rest and then ride on it, so the drawing never crawls; the wind is a slow travelling
wave through the tips."""
import math
import numpy as np
from motor.ink import Cel, spl
from motor.kit import spike
from motor.paint import rgb
from motor import el3b as E
from kr import kral_sdf as SD, kral_bas as KB, kral_ciz as KZ

unit = E.unit
INK = '#0a0607'
FUR = dict(deep='#0d0809', dark='#1a1011', base='#2b1b17', mid='#43291f', litd='#7a4a30', litg='#9a3420', hotd='#f4b27a', hotg='#ff9a4e')
HAIR = dict(deep='#0c0808', dark='#1d1614', base='#352a25', mid='#51413a', litd='#9a7458', litg='#a84a32', hotd='#ffc896', hotg='#ffb066')


def mix(a, b, t): return rgb(a) * (1 - t) + rgb(b) * t if isinstance(a, str) else a * (1 - t) + b * t


class Pal:
    """the lock palette for this frame's light"""
    def __init__(self, d, g1):
        self.deep, self.dark, self.base, self.mid = rgb(d['deep']), rgb(d['dark']), rgb(d['base']), rgb(d['mid'])
        self.lit = mix(d['litd'], d['litg'], g1); self.hot = mix(d['hotd'], d['hotg'], g1); self.g1 = g1
        self.side_key = KZ.DUSK_K if g1 < .5 else KZ.GOD_K; self.key = unit(KZ.DUSK_K * (1 - g1) + KZ.GOD_K * g1); self.back = unit(KZ.DUSK_R * (1 - g1) + KZ.GOD_R * g1)


def _rest(P, v):
    """screen direction of a head-local vector on the head at rest (one pose per light): decides a lock's lit flank, so it never flips as he moves"""
    y, p = math.radians(68.), math.radians(-9. if P.g1 < .5 else 14.); f0 = np.array([math.sin(y), 0, math.cos(y)]); u0 = np.array([0, 1., 0])
    w = np.c_[f0 * math.cos(p) + u0 * math.sin(p), u0 * math.cos(p) - f0 * math.sin(p), [-math.cos(y), 0, math.sin(y)]] @ np.asarray(v, float); return np.array([w[0], -w[1]])


def lock(C, root, d, L, w, P, shade, edge, bend, lw, seed, lines=1, fork=0., d0=None):
    """one tuft of hair: root point, unit direction d (px), length, root width; shade 0..1 how lit its place is, edge 0..1 hot rim,
    fork > 0: the tip splits into side points (fur), 0: one point (beard); d0: its direction without wind (chooses the lit flank)"""
    n = np.array([-d[1], d[0]]); base = root - d * w * .3; r = np.random.default_rng(seed); parts = []
    if fork > 0:
        for sg in (-1, 1):
            a = sg * fork * r.uniform(.6, 1.2); dd = d * math.cos(a) + n * math.sin(a); l = L * r.uniform(.60, .85)
            parts.append((base + n * sg * w * .26, dd, l, w * .62, bend + sg * .10))
    parts.append((base, d, L, w * (.78 if fork > 0 else 1.), bend))
    k2 = np.array([P.side_key[0], -P.side_key[1]]); n0 = n if d0 is None else np.array([-d0[1], d0[0]]); side = 1. if (n0 @ k2) > 0 else -1.                                  # which flank faces the light
    q = min(1., shade * 2); tone = P.dark * (1 - q) + P.base * q if shade < .5 else P.base * (2 - shade * 2) + P.mid * (shade * 2 - 1)
    lit = min(1., max(0., (shade - .34) * 2.4))
    for i, (r0, dd, l, wd, bn) in enumerate(parts):
        nn = np.array([-dd[1], dd[0]]); S = spike(r0 - nn * wd * .5, r0 + dd * l, r0 + nn * wd * .5, .16, bn, 9); h = len(S) // 2; s1, s2 = S[:h + 1], S[h:][::-1]
        ls, ds = (s2, s1) if side > 0 else (s1, s2); m = min(len(ls), len(ds)); ls, ds = ls[:m], ds[:m]; last = i == len(parts) - 1
        if fork <= 0: ap = (r0 - dd * wd * 1.5)[None]; ls, ds = np.vstack([ap, ls]), np.vstack([ap, ds]); S = np.vstack([ls, ds[::-1]]); m += 1     # hair starts from a point
        C.fill(S, tone); C.fill(np.vstack([ds, (ds * .70 + ls * .30)[::-1]]), P.deep, .7)
        if lit > .02: C.line((ls * .84 + ds * .16)[1:], wd * .20, P.lit, taper=(.45, .5), press=.1, seed=seed + i, tremor=0., alpha=lit)
        if lit > .35 and last and lines: C.line((ls * .58 + ds * .42)[2:-1], wd * .10, P.lit, taper=(.5, .6), press=.1, seed=seed + i + 9, tremor=0., alpha=lit * .7)
        C.line(ds, lw, INK, taper=(.25, .30), press=.1, seed=seed + 5, tremor=0.); C.line(ls[m // 3:], lw * .75, INK, taper=(.5, .25), press=.1, seed=seed + 6, tremor=0., alpha=.9)
        if last and lines: C.line((ls * .45 + ds * .55)[2:-2], lw * .5, INK, taper=(.4, .7), press=.1, seed=seed + 3, tremor=0., alpha=.7)
        if edge > .05: C.line(ls[1:] * .95 + ds[1:] * .05, lw * (.9 + 1.3 * edge), P.hot, taper=(.4, .2), press=.15, seed=seed + 8, tremor=0., alpha=min(1., edge * 1.3))


# ------------------------------------------------------------------ the mantle
NECK = np.array([400., 690.])                                    # drawing px: the locks are combed away from here
_M = {}


def _body():
    """the bulk under the pelts (camera and px of kr.kral_bas) -> G-buffer at rest"""
    T = SD.Table(); W = KB.world; I = np.eye(3)
    T.ellip(W(150, 890, -.6), I, (1.80, 1.35, 1.3), 0, 0, k=.5)                              # the back, humped over the shoulder blades
    T.ellip(W(325, 770, -.4), I, (1.15, 1.05, 1.1), 0, 0, k=.5)                               # the collar standing up behind his neck
    T.ellip(W(455, 880, -.2), I, (.85, .80, 1.0), 0, 0, k=.4)                                  # collar in front of the neck
    T.ellip(W(440, 1100, .0), I, (1.40, 1.70, 1.2), 0, 0, k=.5)                              # chest
    T.ellip(W(200, 1150, .1), I, (2.20, 1.90, 1.3), 0, 0, k=.5)
    return SD.trace(T.arrays(np.zeros(1), np.zeros(1, np.int64)), T.extent(), KB.cam(), clip=(-160, 500, 900, 1260))


def mantle_data(seed=5):
    if 'm' in _M: return _M['m']
    g = _body(); r = np.random.default_rng(seed); out = []; sp = 30.
    ys = np.arange(g.oy, g.oy + g.h, sp * .86)
    for j, y in enumerate(ys):
        for x in np.arange(g.ox + (j % 2) * sp / 2, g.ox + g.w, sp):
            q = np.array([x + r.uniform(-.42, .42) * sp, y + r.uniform(-.42, .42) * sp]); i, jj = int(q[0] - g.ox), int(q[1] - g.oy)
            if not (0 <= i < g.w and 0 <= jj < g.h) or not g.mask[jj, i]: continue
            N = g.N[jj, i]; v = q - NECK; dist = float(np.hypot(*v)); v = v / (dist + 1e-6)
            d = v * .75 + np.array([-.10, .85]) + np.array([N[0], -N[1]]) * .55 * (1 - N[2]) + r.normal(0, .16, 2); d /= np.hypot(*d) + 1e-9
            big = r.uniform(.75, 1.35); out.append(dict(q=q, N=N.astype(float), d=d, L=92 * big * r.uniform(.85, 1.15), w=33 * big ** .5, dist=dist + r.uniform(-14, 14), bend=r.uniform(-.16, .16),
                                                       ph=r.uniform(0, 6.28), tone=r.uniform(-.16, .16), sd=int(r.integers(0, 9999)), lines=int(r.integers(0, 3))))
    out.sort(key=lambda o: -o['dist'])                                                    # nearest the neck last: it lies over the others
    sil = [q for q, h in E.outlines(g, sig=3.) if not h][0]; dt = _dist_in(g.mask)
    for o in out:
        i, j = int(o['q'][0] - g.ox), int(o['q'][1] - g.oy); o['in'] = float(dt[j, i]); q = o['q']; a, b = np.array([455., 720.]), np.array([560., 1010.]); u = float(np.clip((q - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1))
        o['sdw'] = float(np.clip((np.hypot(*(q - a - (b - a) * u)) - 70) / 90, .12, 1.))
    _M['m'] = (out, sil); return _M['m']


def _dist_in(m):
    import cv2
    return cv2.distanceTransform(np.pad(m, 1).astype(np.uint8), cv2.DIST_L2, 5)[1:-1, 1:-1]


def draw_mantle(C, X, S, t, g1, lw, wind=1.):
    """X: drawing px (n, 2) -> canvas px (with breathing), S: canvas px per drawing px"""
    out, sil = mantle_data(); P = Pal(FUR, g1); C.fill(X(sil), P.deep)
    for o in out:
        N = o['N']; a = wind * (.085 * math.sin(2.1 * t - o['q'][0] * .010 + o['q'][1] * .004) + .045 * math.sin(4.3 * t + o['ph'])); c, s = math.cos(a), math.sin(a)
        d = o['d']; d = np.array([d[0] * c - d[1] * s, d[0] * s + d[1] * c]); root = X(o['q'][None])[0]
        sh = float(np.clip(.30 + .62 * (N @ P.key) + o['tone'], 0, 1)); sh *= float(np.clip(1.25 - (o['q'][1] - 760) / 620, .35, 1.)) * o['sdw']     # darker toward the ground and under the beard
        bk = float(N @ P.back); ed = float(np.clip((bk - .02) * 2.2, 0, 1)) * float(np.clip(1.4 - o['in'] / 46., 0, 1)) * float(np.hypot(*(o['q'] - NECK)) > 85)
        lock(C, root, d, o['L'] * S, o['w'] * S, P, sh, ed, o['bend'], lw, o['sd'], o['lines'], .30, o['d'])


# ------------------------------------------------------------------ the beard
def beard_data(seed=9):
    """locks on the beard at rest: root and direction in the head's local frame"""
    if 'b' in _M: return _M['b']
    b = KB.Bas(pitch=-9., jaw=.6); g = KB.trace_bas(b, 1.); r = np.random.default_rng(seed); out = []; sp = 21.; hit = (g.grp == KB.GBE)
    for j, y in enumerate(np.arange(g.oy, g.oy + g.h, sp * .9)):
        for x in np.arange(g.ox + (j % 2) * sp / 2, g.ox + g.w, sp):
            q = np.array([x, y]) + r.uniform(-.4, .4, 2) * sp; i, jj = int(q[0] - g.ox), int(q[1] - g.oy)
            if not (0 <= i < g.w and 0 <= jj < g.h) or not hit[jj, i]: continue
            loc = b.R.T @ (g.P[jj, i] - b.o); N = g.N[jj, i].astype(float); u = loc[1]
            mou = u > -.90 and loc[0] > .55                                              # the moustache is drawn by hand below
            if mou: continue
            whisk = loc[0] < .45 and u > -1.05
            if whisk: dl = np.array([.30, -1., 0.]); L = 84. * r.uniform(.6, 1.25)
            else: dl = np.array([.06 + .30 * np.clip((loc[0] - .4) / .5, -1, 1), -1., .10 * loc[2]]); L = 104 + 44 * np.clip((-u - 1.1) / 1.0, 0, 1)
            dl = dl + r.normal(0, .12, 3); big = r.uniform(.75, 1.3)
            out.append(dict(loc=loc, dl=dl, N=N, L=L * big, w=17. * big ** .5, u=u, mou=mou, bend=r.uniform(-.18, .18), ph=r.uniform(0, 6.28), tone=r.uniform(-.14, .14),
                            sd=int(r.integers(0, 9999)), lines=int(r.integers(0, 2)), key=u + (.8 if mou else 0) + r.uniform(-.06, .06)))
    out.sort(key=lambda o: o['key']); _M['b'] = (out, .6); return _M['b']


def draw_beard(C, b, px, S, t, g1, lw, wind=1.):
    """b: kral_bas.Bas of this frame; px: world -> canvas px"""
    out, j0 = beard_data(); P = Pal(HAIR, g1); dj = b.jaw - j0; dd = np.array([-.07 * dj, -.24 * dj, 0])
    for o in out:
        if o['mou'] and not o.get('late'): continue
        _beard_lock(C, b, px, S, t, P, o, dd, lw, wind)
    braids(C, b, px, S, t, P, dd, lw, wind)
    moustache(C, b, px, S, t, P, dd, lw, wind)


def moustache(C, b, px, S, t, P, dd, lw, wind):
    """long locks from under the nose, over the corner of the mouth and down along the jaw"""
    A0 = np.array([(1.13, -.535, .02), (1.11, -.530, .14), (1.02, -.520, .25), (.93, -.54, .34), (.84, -.575, .42), (.75, -.63, .49), (.67, -.70, .55)])
    LEN = (58, 66, 78, 92, 104, 104, 92)
    for i in (6, 5, 4, 3, 2, 1, 0):
        for k in (1, 0):
            p = A0[i] + dd * .15 + [0, -.035 * k, 0]; q = p + np.array([-.30, -.045 - .062 * i - .05 * k, .12 - .02 * i]); r0, r1 = px(b.o + np.array([p, q]) @ b.R.T); d = r1 - r0; d /= np.hypot(*d) + 1e-9
            a = wind * (.06 * math.sin(2.3 * t + .5 * i) + .03 * math.sin(4.9 * t + i)); c, s = math.cos(a), math.sin(a); d = np.array([d[0] * c - d[1] * s, d[0] * s + d[1] * c])
            lock(C, r0, d, LEN[i] * (1. - .12 * k) * S, (14 - 4 * k) * S, P, .62 - .05 * i - .2 * k, 0., -.20 + .02 * i, lw, 500 + i * 3 + k, 1, d0=_rest(P, q - p))


def mane(C, b, px, S, t, g1, lw, wind=1.):
    """matted hair from under the helm band behind the cheek plate, hanging over his neck into the pelts"""
    P = Pal(HAIR, g1); r = np.random.default_rng(21); R = []
    for row, n, du, k in ((2, 9, -.62, .80), (1, 10, -.32, .93), (0, 12, -.075, 1.)):
        for i in range(n):
            a = math.radians(101 + 92 * (i + r.uniform(-.3, .3)) / (n - 1.)); R.append((row, i, b.hc + b.hR @ np.array([.02 + 1.10 * k * math.cos(a), du, .80 * k * math.sin(a)]), r.uniform(.8, 1.2), r.uniform(-.16, .16), r.uniform(-.13, .13), r.uniform(0, 6.28)))
    for row, i, p, big, bend, tone, ph in R:
        q = p + np.array([0, -.30, 0]) - b.f * (.05 + .05 * row) + b.f * .012 * i; r0, r1 = px(np.array([p, q])); d = r1 - r0; d /= np.hypot(*d) + 1e-9
        a = wind * (.07 * math.sin(2.2 * t - .3 * i) + .035 * math.sin(4.6 * t + ph)) + tone * .8; c, s = math.cos(a), math.sin(a); d = np.array([d[0] * c - d[1] * s, d[0] * s + d[1] * c])
        N = unit(p - b.hc); lock(C, r0, d, (128 - 14 * row) * big * S, 19. * big ** .5 * S, P, float(np.clip(.34 + .42 * (N @ P.key) - .10 * row + tone, .08, .8)), 0., bend, lw, 1200 + row * 40 + i, i % 2)


def _beard_lock(C, b, px, S, t, P, o, dd, lw, wind):
    k = float(np.clip((-o['u'] - .8) / 1.4, 0, 1)); W3 = b.hang; p = o['loc'] + dd
    a0, a1 = px(b.hang(np.array([p, p + o['dl'] * .2]))); d = a1 - a0; d /= np.hypot(*d) + 1e-9
    a = wind * k * (.10 * math.sin(2.3 * t - o['u'] * 1.1) + .05 * math.sin(4.7 * t + o['ph'])) - .10 * wind * k; c, s = math.cos(a), math.sin(a)
    d = np.array([d[0] * c - d[1] * s, d[0] * s + d[1] * c]); N = o['N']
    sh = float(np.clip(.26 + .60 * (N @ P.key) + o['tone'], 0, 1)); ed = 0.
    lock(C, a0, d, o['L'] * S, o['w'] * S, P, sh, ed, o['bend'], lw, o['sd'], o['lines'])


def braids(C, b, px, S, t, P, dd, lw, wind):
    """two braids from the chin, bound with bronze rings, swinging a little behind the head's movement"""
    br, brl, brd = rgb('#5e3a20'), mix('#c08a4a', '#d0602e', P.g1), rgb('#23130d')
    for i, (f, u, r_, n, ph, w0) in enumerate(((.62, -1.62, .46, 8, 1.9, 25.), (.98, -1.42, .12, 9, .4, 27.))):
        root = px(b.hang(np.array([f, u, r_]) + dd)[None])[0]; seg = 25. * S; pts = [root]; an = .10 + .05 * i
        for j in range(n):
            q = (j + 1) / n; a = an + wind * q * (.12 * math.sin(2.0 * t + ph - 1.1 * q) + .05 * math.sin(3.7 * t + ph * 2 - 2 * q)) - .10 * q; pts.append(pts[-1] + np.array([math.sin(a), math.cos(a)]) * seg)
        Q = spl(np.array(pts), n=6); T = np.gradient(Q, axis=0); T /= np.hypot(*T.T)[:, None] + 1e-9; Nn = np.c_[-T[:, 1], T[:, 0]]; m = len(Q) - 1
        w = w0 * S; tuft = Q[-1]
        for j, off in enumerate((-.45, .0, .45, .2)): lock(C, tuft + Nn[-1] * off * w * .5, unit(T[-1] + Nn[-1] * off * .5), 44 * S * (1 - .2 * abs(off)), 15 * S, P, .35, .4 if off < -.3 else 0., .1 * off, lw, 70 + j + 10 * i, 1)
        for j in range(2 * n - 1, -1, -1):                                               # plaited lobes, left over right over left
            i0 = int(m * j / (2 * n)); i1 = min(m, int(m * (j + 2.6) / (2 * n))); sg = 1. if j % 2 else -1.; tp = 1 - .30 * j / (2 * n)
            a0, a1 = Q[i0] + Nn[i0] * sg * w * .50 * tp, Q[i1] - Nn[i1] * sg * w * .30 * tp; md = (Q[i0] + Q[i1]) / 2 + Nn[i0] * sg * w * .62 * tp
            Lb = spl(np.array([Q[i0] - Nn[i0] * sg * w * .18, a0, md, a1, (Q[i0] + Q[i1]) / 2 - Nn[i0] * sg * w * .10]), True, n=5)
            lit = sg < 0; C.fill(Lb, P.mid if lit else P.dark); C.clip(Lb); C.fill(Lb + Nn[i0] * w * .22, P.base if lit else P.deep)
            if lit: C.line(spl(np.array([a0, md, a1]) , n=5), lw * 1.5, P.lit, taper=(.3, .3), press=.1, seed=j, tremor=0.)
            C.unclip(); C.line(np.vstack([Lb, Lb[:1]]), lw * .85, INK, taper=(.1, .1), press=.1, seed=j + 30, tremor=0.)
        for q in (.30, .97):                                                             # rings
            c = int(m * q); R_ = w * .74 * (1 - .25 * q); h = 9.5 * S; tv, nv = T[c], Nn[c]
            B = np.array([Q[c] - nv * R_ - tv * h, Q[c] - tv * (h - 3 * S), Q[c] + nv * R_ - tv * h, Q[c] + nv * R_ + tv * h, Q[c] + tv * (h + 4 * S), Q[c] - nv * R_ + tv * h]); B = spl(B, True, (0, 2, 3, 5), 4)
            C.fill(B, br); C.clip(B); C.fill(B + nv * R_ * 1.15, brd, .8); C.fill(np.array([Q[c] - nv * R_ * .80 - tv * 20 * S, Q[c] - nv * R_ * .42 - tv * 20 * S, Q[c] - nv * R_ * .42 + tv * 20 * S, Q[c] - nv * R_ * .80 + tv * 20 * S]), brl); C.unclip()
            C.line(np.vstack([B, B[:1]]), lw, INK, taper=(.05, .05), press=.1, seed=c, tremor=0.)


# ------------------------------------------------------------------ the eye, the brow, the lines of the face
def eye(C, b, px, S, g1, lw, look=(8., 0.), glow=1.):
    """the near eye from the side: a narrow slit under the slanted lid, the amber iris cut by both lids, a wet gleam"""
    c = np.array(KB.EYE_C); R = KB.EYE_R * 1.03
    def pt(az, el): az, el = np.radians(az), np.radians(el); return px((b.o + (c + R * np.stack([np.cos(el) * np.cos(az), np.sin(el), np.cos(el) * np.sin(az)], -1)) @ b.R.T))
    op = 1. + .35 * np.clip(look[1] / 10., 0, 1); az = np.linspace(-6, 96, 16); q = (az + 6) / 102.
    up = pt(az, -7 + op * 13.5 * np.sin(np.pi * np.clip(q, 0, 1) ** .85 * .80) + 3 * q); lo = pt(az, -15 - 7 * np.sin(np.pi * q) + 17 * q ** 2); W = np.vstack([up, lo[::-1]])
    C.fill(W, mix('#8a6c4a', '#a05a38', g1)); C.clip(W)
    a = np.linspace(0, 2 * math.pi, 25)[:-1]; ia = lambda r: pt(30 + look[0] + r * np.cos(a), look[1] - 3 + r * np.sin(a))
    C.fill(ia(24.), '#240c05'); C.fill(ia(19.5), mix('#f59a2a', '#ff8418', g1)); C.fill(ia(12.), '#ffd866'); C.fill(ia(7.5), '#120604')
    C.fill(np.vstack([up - [0, 30 * S], (up + [0, 3.4 * S])[::-1]]), '#0c0506', .8); C.unclip()
    C.line(up, lw * 2.6, INK, taper=(.05, .15), press=.1, seed=1, tremor=0.); C.line(lo, lw * .9, INK, taper=(.3, .2), press=.1, seed=2, tremor=0.)
    g = pt(24 + look[0], look[1] + 3); C.fill(np.c_[g[0] + 2.2 * S * np.cos(a), g[1] + 1.8 * S * np.sin(a)], '#fff6e0')


def brow(C, b, px, S, g1, lw):
    """bristling hair of the near brow: low at the nose, hanging over the eye, combed up and back"""
    P = Pal(HAIR, g1); A_ = np.array([(1.12, -.055, .06), (1.13, -.025, .18), (1.11, .02, .32), (1.02, .07, .47), (.90, .09, .60), (.78, .05, .70)])
    r = np.random.default_rng(8)
    for row, n, l0, w0, sh in ((0, 9, 40., 13., .22), (1, 8, 34., 12., .55), (2, 5, 26., 10., .75)):
        for i in range(n - 1, -1, -1):
            u = min(4.99, max(0., (i + r.uniform(-.3, .3)) / (n - 1.) * 4.999)); k = int(u); p = A_[k] * (1 - u + k) + A_[k + 1] * (u - k) + [0, .04 * row, 0]
            v = np.array([-.16, .085 - .026 * i + .03 * row + r.uniform(-.05, .05), .10]); r0, r1 = px(b.o + np.array([p, p + v]) @ b.R.T); d = r1 - r0; d /= np.hypot(*d) + 1e-9
            lock(C, r0, d, l0 * r.uniform(.75, 1.25) * S, w0 * S, P, sh, 0., r.uniform(-.18, .10), lw, 300 + i + 20 * row, 0, d0=_rest(P, v))


LINES = (([(1.02, -.10), (.98, -.15), (.97, -.21)], .8), ([(1.045, -.035), (1.0, -.075), (.985, -.12)], .7),                      # snarl wrinkles beside the nose
         ([(1.00, -.40), (.90, -.44), (.80, -.52), (.72, -.64), (.68, -.76)], 1.25),                                             # nasolabial fold
         ([(.80, -.42), (.70, -.50), (.60, -.62)], .8), ([(.95, -.245), (.84, -.285), (.70, -.27)], .9), ([(.90, -.30), (.80, -.335), (.70, -.325)], .6),        # cheek, bags under the eye
         ([(.62, -.05), (.52, -.03), (.42, .02)], .7), ([(.62, -.11), (.50, -.13), (.38, -.12)], .7), ([(.62, -.17), (.52, -.22), (.42, -.26)], .6))         # crow's feet
SCAR = [(.86, -.52), (.74, -.42), (.60, -.36), (.46, -.33)]


def face_lines(C, b, g, px, S, lw, g1):
    from motor.ink import spl as _s
    for i, (P_, w) in enumerate(LINES):
        X_, N, ok = b.side(_s(np.array(P_), n=5), .004); v, Q = g.visible(X_, N, tol=.05); v &= ok
        for a, e in E.runs(v, min_len=4): C.line(Q[a:e], lw * w, INK, taper=(.35, .55), press=.15, seed=40 + i, tremor=0.)
    X_, N, ok = b.side(_s(np.array(SCAR), n=6), .004); v, Q = g.visible(X_, N, tol=.05); v &= ok
    for a, e in E.runs(v, min_len=4):
        C.line(Q[a:e], lw * 3.0, mix('#9a6a56', '#b4684e', g1), taper=(.4, .5), press=.3, seed=60, tremor=0.); C.line(Q[a:e] + [1.6 * S, .6 * S], lw * .8, INK, taper=(.4, .5), press=.1, seed=61, tremor=0.)


def iron_marks(C, b, g, px, S, lw, g1):
    """dents and scratches on the helm: a short dark cut with its lower lip lit"""
    r = np.random.default_rng(12); lit = mix('#a58068', '#d0603a', g1)
    for i in range(11):
        f0, u0 = r.uniform(-.75, .85), r.uniform(.42, 1.05); a = r.uniform(-.9, .3); ln = r.uniform(.05, .17); P_ = np.array([(f0, u0), (f0 + math.cos(a) * ln * .5, u0 + math.sin(a) * ln * .5 + .012), (f0 + math.cos(a) * ln, u0 + math.sin(a) * ln)])
        if i in (6, 9): continue                                                         # these two slip under the horn as he looks up
        X_, N, ok = b.side(spl(P_, n=4), .004); v, Q = g.visible(X_, N, tol=.05); j, k, _ = g.at(Q)
        if not (v & ok).all() or not (g.grp[j, k] == KB.GH).all(): continue
        C.line(Q, lw * 1.0, INK, taper=(.3, .5), press=.2, seed=80 + i, tremor=0.); C.line(Q + [.6 * S, 1.8 * S], lw * .7, lit, taper=(.4, .5), press=.2, seed=90 + i, tremor=0., alpha=.8)


# ------------------------------------------------------------------ worn wood and iron of the hammer, the arm's scars, the baldric
def _vis_line(C, g, X_, N, w, col, tap, seed, off=(0., 0.), alpha=1., grp=None, tol=.05):
    v, Q = g.visible(X_, N, tol=tol)
    if grp is not None: j, k, ok = g.at(Q); v &= ok & np.isin(g.grp[j, k], grp)
    for a, e in E.runs(v, min_len=4): C.line(Q[a:e] + np.asarray(off, float), w, col, taper=tap, press=.2, seed=seed, tremor=0., alpha=alpha)


def hammer_marks(C, a, g, S, lw, g1):
    """a: kral_kol.Kol of this frame.  Grain along the haft, chisel scratches on the block"""
    from kr import kral_kol as KK
    P = a.P; r = np.random.default_rng(4); lit = mix('#a58a70', '#d8683e', g1); L_, Wb, Tb = a.dims; hc = a.hc; zs = 1. if a.hz[2] > 0 else -1.; fr = zs * a.hz
    for i in range(9):                                                                   # wood grain
        a0 = r.uniform(-1.2, 1.4); ln = r.uniform(.35, .9); th = r.uniform(-1.0, 1.0); u = np.linspace(a0, min(a0 + ln, 1.72), 12); w = .10 * np.sin((u - a0) * 5 + i)
        if i == 3: r.random(); continue                                                              # on the limb of the haft: it would blink
        X_ = np.array([P(q) + a.hr * (math.cos(th + ww) * fr + math.sin(th + ww) * a.hy) for q, ww in zip(u, w)]); N = np.array([math.cos(th + ww) * fr + math.sin(th + ww) * a.hy for ww in w])
        _vis_line(C, g, X_ + N * .01, N, lw * r.uniform(.6, 1.0), INK if i % 3 else mix('#8a5a34', '#c0562a', g1), (.4, .6), 700 + i, alpha=.85, grp=[KK.G_HAFT], tol=.09)
    N0 = np.repeat(fr[None], 7, 0)
    for i in range(16):                                                                  # scratches on the near face
        c = np.array([r.uniform(-Wb * .85, Wb * .85), r.uniform(-L_ * .95, L_ * .95)]); an = r.choice((-.9, -.6, .8)) + r.normal(0, .15); ln = r.uniform(.10, .34); d = np.array([math.cos(an), math.sin(an)])
        if i in (2, 5, 6): continue                                                      # these cross an edge of the block: they would blink
        q = np.array([c + d * ln * (t - .5) + np.array([-d[1], d[0]]) * .02 * math.sin(t * 3.1) for t in np.linspace(0, 1, 7)]); X_ = np.array([P(hc + p_[0], p_[1]) + fr * (Tb + .055) for p_ in q])
        _vis_line(C, g, X_, N0, lw * 1.0, INK, (.3, .6), 720 + i, grp=[KK.G_BLOCK, KK.G_FACE], tol=.12); _vis_line(C, g, X_, N0, lw * .7, lit, (.4, .6), 740 + i, off=(.7 * S, 1.7 * S), alpha=.75, grp=[KK.G_BLOCK, KK.G_FACE], tol=.12)


def arm_marks(C, a, g, S, lw, g1):
    """old scars across the forearm and the upper arm, a vein over the forearm"""
    n = a.n
    for i, (pts, w, sc) in enumerate((([(.10, -.30), (.18, -.10), (.23, .10)], 2.6, 1), ([(.17, -.34), (.25, -.16), (.30, .02)], 2.2, 1), ([(.02, .16), (.16, .20), (.30, .10), (.44, .14)], 1.2, 0), ([(.30, .10), (.38, .00), (.46, -.04)], 1.0, 0))):
        q = spl(np.array(pts), n=6); O = np.array([a.cf(t_, u_, 1.4) for t_, u_ in q]); X_, N, ok = SD.snap(a.A, O, -n)
        if not ok.all(): continue
        if sc: _vis_line(C, g, X_, N, lw * w, mix('#94604a', '#b84e36', g1), (.35, .45), 780 + i, grp=[6])
        _vis_line(C, g, X_, N, lw * (.8 if sc else w), INK, (.35, .55), 785 + i, off=(1.5 * S, 1.2 * S) if sc else (0, 0), alpha=.9, grp=[6])


def baldric(C, X, S, g1, lw, t):
    """a broad hide strap across the pelts, studded with iron, its edges sunk in the fur"""
    c = spl(np.array([(92., 742.), (150., 800.), (235., 905.), (345., 1010.), (470., 1110.)]), n=10); T = np.gradient(c, axis=0); T /= np.hypot(*T.T)[:, None]; n = np.c_[-T[:, 1], T[:, 0]]; w = 31.
    P = Pal(FUR, g1); B = np.vstack([c + n * w, (c - n * w)[::-1]]); q = X(B); C.fill(X(np.vstack([c + n * (w + 9), (c - n * (w + 6))[::-1]])), P.deep, .8)
    C.fill(q, '#2c1a12'); C.fill(X(np.vstack([c - n * w, (c - n * w * .45)[::-1]])), mix('#5e3a24', '#8a341e', g1)); C.fill(X(np.vstack([c + n * w, (c + n * w * .55)[::-1]])), '#170d0a')
    for o in (-.78, .78): C.line(X(c + n * w * o), lw * .8, INK, taper=(.05, .05), press=.1, seed=9, tremor=0.)
    m = len(c)
    for i in range(3, m - 1, 4):
        k = X(c[i][None])[0]; a_ = np.linspace(0, 2 * math.pi, 19)[:-1]; R = 11.5 * S; e = lambda r_, dx=0., dy=0.: np.c_[k[0] + dx + r_ * np.cos(a_), k[1] + dy + r_ * .95 * np.sin(a_)]
        C.fill(e(R * 1.25, 1.5 * S, 2.5 * S), INK, .8); C.fill(e(R), '#2e2624'); C.fill(e(R * .62, 2.6 * S, -2.6 * S * (1 if g1 > .5 else -.2)), mix('#8a7064', '#c05434', g1)); C.fill(e(R * .24, 3.6 * S, -3.6 * S * (1 if g1 > .5 else -.2)), P.hot); C.line(np.vstack([e(R), e(R)[:1]]), lw * 1.1, INK, taper=(0, 0), press=.1, seed=i, tremor=0.)
    for o in (1, -1): C.line(X(c + n * w * o), lw * 1.5, INK, taper=(.02, .02), press=.15, seed=12 + o, tremor=0.)
    r = np.random.default_rng(3)
    for i in range(1, m - 1):                                                            # fur falling over both edges
        for o in (1, -1):
            if r.random() < .30: continue
            g0 = c[i] + n[i] * o * (w + 16) + T[i] * r.uniform(-6, 6); d = -n[i] * o * .55 + T[i] * r.uniform(.4, .9) + np.array([0, .45]); d /= np.hypot(*d); an = .07 * math.sin(2.1 * t - g0[0] * .01); cs, sn = math.cos(an), math.sin(an)
            lock(C, X(g0[None])[0], np.array([d[0] * cs - d[1] * sn, d[0] * sn + d[1] * cs]), r.uniform(34, 52) * S, 20 * S, P, r.uniform(.25, .6) * float(np.clip(1.25 - (g0[1] - 760) / 620, .4, 1)), 0., r.uniform(-.15, .15), lw, 900 + i * 2 + (o > 0), 1, .28)
