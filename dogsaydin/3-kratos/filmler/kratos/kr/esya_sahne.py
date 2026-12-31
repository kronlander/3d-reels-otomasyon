"""k15: the two things on the floor.  Her fallen veil, burning slowly from its far end, and the girl's wooden horse, its pull cord ending in
the folds.  One world (metres, floor z = 0), one z-buffer, one set of shadows; esya_ras draws it, esya_kumas dropped the cloth, esya_at
carved the horse, esya_ates burns it."""
import math
import numpy as np, cv2
from motor import W, H
from motor.paint import rgb, f32, smooth
from motor.karakter import cr3
from motor.fx_core import noise, h1
from kr import esya_ras as R, esya_kumas as K, esya_at as A

INK = rgb('#1b0d10')
KEY = np.array([-.52, .36, .78]); KEY = KEY / np.linalg.norm(KEY)                     # the burning temple: high, behind, from the left
SEED = 8; Q = 3                                                                       # which fall of the cloth; mesh refinement
# the horse in the world: base point, heading (radians off straight left, toward the lens), size (m per cm), front propped on a chip
HB = np.array([.725, -.500, 0.]); HA = .42; HS = .0112; PROP = 1.6
FIRE0 = np.array([.525, -.60, .055])                                                  # heart of the small fire at the veil's end

# cel tones: colour multipliers for deep (in a fold), shade, mid, lit
TONES = np.array([(.25, .155, .17), (.55, .39, .35), (.86, .665, .52), (1.04, .91, .73)], f32)

LINEN = np.array([(.27, .165, .165), (.56, .395, .345), (.87, .70, .555), (1.0, .90, .745)], f32)                   # thin pale cloth: lighter in the shade


def cel(alb, t):
    """flat tone t (int 0..3) on albedo alb"""
    return alb * TONES[t]


# ------------------------------------------------------------------ burn: a fixed field over the cloth, a slowly moving threshold
TR = .0012
TU, TV = int(K.LU / TR) + 1, int(K.LV / TR) + 1
HOLES = [(.300, .150, .009, .021, 0.), (.262, .345, .008, .020, 0.), (.395, .070, -.006, .011, .33), (.372, .315, -.007, .0065, .15), (.455, .215, -.007, .0055, .40)]


def _burn_base():
    u, v = np.meshgrid(np.arange(TU) * TR, np.arange(TV) * TR); P = np.stack([u, v, np.zeros_like(u)], -1)
    n1 = R.n3(P, 22., 71) - .5; n2 = R.n3(P, 58., 72) - .5; n3_ = R.n3(P, 150., 73) - .5; n4 = R.n3(P, 330., 74) - .5
    b = (K.LU - u) + .42 * v + .070 * n1 + .034 * n2 + .013 * n3_ + .005 * n4
    hs = [np.hypot((u - (K.LU - a)) * .80, (v - c) * 1.25) + .024 * n2 + .014 * n3_ + .004 * n4 for a, c, _, _, _ in HOLES]
    fr = np.clip(R.n3(P, 95., 75) * .6 + R.n3(P, 240., 76) * .5 - .28, 0, 1)                                     # how far the char lace reaches
    return dict(b=b.astype(f32), hs=np.stack(hs).astype(f32), fr=fr.astype(f32), sp=(R.n3(P, 120., 77) * .6 + R.n3(P, 300., 78) * .4).astype(f32))


def front(u):
    """how deep the fire has eaten (m from the end) at shot time u 0..1: it creeps, a little faster once it crackles"""
    return .165 + .034 * u + .024 * float(smooth(.30, 1., u))


# ------------------------------------------------------------------ small meshes
def chip(p, s, seed, flat=.6):
    """a broken chip of marble: a random convex body, flat shaded -> P, F, N (world)"""
    from scipy.spatial import ConvexHull
    r = np.random.default_rng(seed); q = r.normal(size=(11, 3)); q /= np.linalg.norm(q, axis=1, keepdims=True); q *= r.uniform(.75, 1.1, (11, 1)) * [1.25, .9, flat]
    h = ConvexHull(q); P, N = [], []
    for t, e in zip(h.simplices, h.equations):
        a, b, c = q[t]
        if np.dot(np.cross(b - a, c - a), e[:3]) < 0: b, c = c, b
        P += [a, b, c]; N += [e[:3]] * 3
    P = np.array(P) * s; P[:, 2] -= P[:, 2].min(); return P + np.asarray(p, float), np.arange(len(P)).reshape(-1, 3).astype(np.int32), np.array(N)


CHIPS = [(.232, -.878, .009, 3), (.93, -.70, .013, 5), (1.00, -.60, .007, 6), (.52, -.88, .006, 8), (-.05, -.86, .010, 9), (.60, -.30, .010, 12), (1.04, -.44, .014, 14), (.70, -.80, .005, 15), (-.10, -.40, .010, 17)]


def brooch():
    """her bronze pin: a domed disc with a beaded rim and a rosette, the needle showing behind it (cm, axis z)"""
    pr = np.array([(0, .62), (.35, .60), (.55, .42), (.62, .30), (.80, .30), (.90, .46), (1.25, .40), (1.45, .26), (1.52, .22), (1.62, .40), (1.80, .42), (1.92, .28), (1.95, .0), (1.7, -.12), (0, -.12)])
    n = 72; th = np.linspace(0, 2 * math.pi, n + 1)[:-1]; m = len(pr); P = np.stack([pr[:, :1] * np.cos(th), pr[:, :1] * np.sin(th), np.repeat(pr[:, 1:], n, 1)], -1)
    i = np.arange(m * n).reshape(m, n); j = np.roll(i, -1, 1)
    F = np.vstack([np.c_[i[:-1].ravel(), i[1:].ravel(), j[1:].ravel()], np.c_[i[:-1].ravel(), j[1:].ravel(), j[:-1].ravel()]]).astype(np.int32)
    P = P.reshape(-1, 3); c = np.linspace(0, 1, 14)[:, None]; pin = np.array([-3.3, -1.5, .05]) + (np.array([3.0, 1.35, .10]) - np.array([-3.3, -1.5, .05])) * c; pin[:, 2] += .22 * np.sin(c[:, 0] * math.pi)
    a, b, n_, _ = R.tube(pin, .13 - .05 * c[:, 0], 8); k = len(P); return np.vstack([P, a]), np.vstack([F, b + k]), np.vstack([R.vnormals(P, F), n_])


# ------------------------------------------------------------------ the scene
class Esya:
    def __init__(self, pcam):
        self.p = pcam
        z = R.cached32('kumas_%d' % SEED, lambda: dict(P=K.settle(SEED).astype(f32)))
        G = K.fine(z['P'].astype(float), Q); self.nv, self.nu = G.shape[:2]; self.G = G.reshape(-1, 3)
        U, V = np.meshgrid(np.linspace(0, K.LU, self.nu), np.linspace(0, K.LV, self.nv)); self.uv = np.c_[U.ravel(), V.ravel()]
        from scipy.spatial import cKDTree
        c0 = self._cord()[0].reshape(-1, 7, 3).mean(1); c0 = c0[c0[:, 2] < .01]; d, i = cKDTree(c0[:, :2]).query(self.G[:, :2]); self.G[:, 2] = np.maximum(self.G[:, 2], .0068 * np.exp(-(d / .0085) ** 2) + self.G[:, 2] * .35)
        F0 = R.grid_faces(self.nu, self.nv); n0 = R.vnormals(self.G, F0); du, dv = self.uv[:, 0] - BRO[0], self.uv[:, 1] - BRO[1]; rr = np.hypot(du, dv); th = np.arctan2(dv, du)
        w = smooth(.006, .020, rr) * np.exp(-(rr / .042) ** 2); self.G += n0 * (w * (.0030 * np.sin(th * 6 + .6) + .0014 * np.sin(th * 11 + 2.)))[:, None]
        self.cF = R.grid_faces(self.nu, self.nv); self.cN = R.vnormals(self.G, self.cF)
        self.B = R.cached32('yanik', _burn_base); S = self.burn(.5); q = np.clip((self.uv / TR).astype(int), 0, [TU - 1, TV - 1]); alive = S[q[:, 1], q[:, 0]] > -.008; self.sF = self.cF[alive[self.cF].any(1)]
        M = A.mesh(); self.M = M; self.seeds = R.cached32('yontma', lambda: dict(zip(('SP', 'SN', 'c'), A.carve(M['P'], M['N']))))
        S = R.cached32('ip', lambda: dict(zip(('P', 'F', 'N', 'A'), A.string_mesh()))); self.S = S
        self.chips = [chip((x, y, 0.), s, q) for x, y, s, q in CHIPS]
        w = self.obj(np.array([[A.AX[0], -A.WY, 0.]]), 0.)[0]; self.chips.append(chip((w[0], w[1], 0.), .021, 21, .62)); c = self.chips[-1]; c[0][:, 2] *= PROP * HS / c[0][:, 2].max()
        self.cord = self._cord(); self.yer = R.Yer()
        self.light = R.cached32('isik', self._light)
        self.fl = R.cached32('zemin', self._floor)
        self.keymap = R.ShadowMap([(self.G, self.sF)] + self.toy_mesh(0.) + [(c[0], c[1]) for c in self.chips] + [(self.cord[0], self.cord[1])], KEY, .0008)

    # ---------------------------------------------------------------- the horse in the world
    def obj(self, X, hop, n=False):
        """object cm -> world m (n: directions only).  hop = extra pitch (radians) about the back wheels' contact"""
        X = np.asarray(X, float); a = math.asin(PROP / (A.AX[0] - A.AX[1])) + hop; ca, sa = math.cos(a), math.sin(a)
        x, y, z = X[..., 0], X[..., 1], X[..., 2]
        if not n: x = x - A.AX[1]; z = z + 0.
        xr = x * ca - z * sa; zr = x * sa + z * ca
        if n: xr2, zz = xr, zr
        else:
            r = A.RW; xr2 = xr + r * sa + A.AX[1]; zz = zr + r * (1 - ca)                                          # the wheel's lowest point stays on the floor
        c, s = math.cos(HA), math.sin(HA); w = np.stack([-c * xr2 + s * y, -s * xr2 - c * y, zz], -1)
        return w if n else HB + w * HS

    def toy_mesh(self, hop):
        M = self.M; out = [(self.obj(M['P'], hop), M['F'])]
        for ax in A.AX:
            for sg in (1, -1): out.append((self.obj(M['wP'] * [1, sg, 1] + [ax, sg * A.WY, A.RW], hop), M['wF']))
        return out + [(self.obj(self.S['P'], hop), self.S['F'])]

    def _cord(self, hop=0.):
        pg = self.obj(np.array([A.PEG]), hop)[0]
        q = np.array([pg, pg + [-.018, -.012, -.022], pg + [-.040, -.040, -.075], pg + [-.052, -.078, -.118], (.575, -.735, .003), (.520, -.800, .003), (.455, -.828, .003),
                      (.390, -.866, .003), (.325, -.880, .003), (.270, -.850, .003), (.232, -.800, .003), (.215, -.745, .003), (.21, -.70, .003)], float)
        c = cr3(q, 14); c[:, 2] = np.maximum(c[:, 2], .0026); return R.tube(c, .0024, 7)

    # ---------------------------------------------------------------- baked light: sky visibility per vertex, floor maps
    def _light(self):
        M = self.M; ms = [(self.G, self.sF)] + self.toy_mesh(0.) + [(c[0], c[1]) for c in self.chips]
        fl = [(np.array([(-3, -3, -.001), (4, -3, -.001), (4, 3, -.001), (-3, 3, -.001)], float), np.array([(0, 1, 2), (0, 2, 3)], np.int32))]
        pts = [self.G + self.cN * .002, self.G - self.cN * .002, self.obj(M['P'], 0.) + self.obj(M['N'], 0., True) * .001]
        for ax in A.AX:
            for sg in (1, -1): pts.append(self.obj(M['wP'] * [1, sg, 1] + [ax, sg * A.WY, A.RW], 0.) + self.obj(M['wN'] * [1, sg, 1], 0., True) * .001)
        pts.append(self.obj(self.S['P'], 0.) + self.obj(self.S['N'], 0., True) * .001)
        v = R.sky_vis(ms, np.vstack(pts), 80, res=.002, bias=.003); k = np.cumsum([0] + [len(p) for p in pts])
        return dict(a=v, k=k)

    def _floor(self):
        """floor maps: contact darkness, the key's hard shadow, worn stone detail"""
        ms = [(self.G, self.sF)] + self.toy_mesh(0.) + [(c[0], c[1]) for c in self.chips] + [(self.cord[0], self.cord[1])]; y = self.yer
        q = 4; p = y.points(q); v = R.sky_vis(ms, p.reshape(-1, 3) + [0, 0, .0015], 90, res=.003, bias=.0015).reshape(p.shape[:2]); ao = cv2.resize(v, (y.w, y.h), interpolation=cv2.INTER_CUBIC)
        sh = y.shadow(ms, L=KEY); sh = cv2.GaussianBlur(cv2.dilate(sh, np.ones((3, 3))), (0, 0), 1.0)
        # stone: fine chips, a few cracks, pale ash dust and soot, in world space
        P = y.points(); n1 = R.n3(P, 9., 81); n2 = R.n3(P, 34., 82); n4 = R.n3(P, 240., 83); r = np.random.default_rng(11)
        det = 1 + .22 * (n1 - .5) + .16 * (n2 - .5); det -= .20 * (n4 > .86) * (n2 > .45); det += .16 * (n4 < .10) * (n1 > .5)
        from motor.ink import Cel, spl
        C = Cel(y.w, y.h, ss=2)
        for i in range(7):                                                                                        # cracks running from the joints
            p0 = np.array([r.uniform(.05, .95) * y.w, r.uniform(.15, .95) * y.h]); a = r.uniform(0, 6.28); pt = [p0]
            for k in range(r.integers(5, 9)): a += r.normal(0, .55); pt.append(pt[-1] + np.array([math.cos(a), .75 * math.sin(a)]) * r.uniform(14, 38))
            C.line(spl(np.array(pt), corners=range(1, len(pt) - 1), n=4), 2.6, '#000000', taper=(.15, .8), seed=i, alpha=.8)
        cr = C.layer(y.h, y.w)[..., 3]
        soot = smooth(.05, .0, np.hypot(P[..., 0] - .545, (P[..., 1] + .595) * 1.2) - .045 - .13 * (n2 - .5) - .05 * (n4 - .5))                # scorched stone where the cloth has burnt away
        return dict(ao=ao.astype(f32), sh=sh.astype(f32), det=det.astype(f32), cr=cr.astype(f32), soot=soot.astype(f32))

    def fshadow(self, u):
        if not hasattr(self, '_fs'):
            fp = self.fire_at(.5).astype(float) + [0, 0, .010]; sh = self.yer.shadow(self.toy_mesh(0.) + [(c[0], c[1]) for c in self.chips], at=fp)
            self._fs = cv2.GaussianBlur(sh, (0, 0), 1.6)
        return self._fs

    # ---------------------------------------------------------------- burn state
    def burn(self, u):
        S = self.B['b'] - front(u)
        for h, (a, c, r0, r1, t0) in zip(self.B['hs'], HOLES): S = np.minimum(S, h - (r0 + (r1 - r0) * float(np.clip((u - t0) / (1 - t0), 0, 1)) ** .8))
        return S.astype(f32)

    def at_uv(self, G, u, v):
        """world point of the (deformed) cloth at cloth coordinates (m)"""
        x = np.clip(np.asarray(u) / K.LU * (self.nu - 1), 0, self.nu - 1.001); y = np.clip(np.asarray(v) / K.LV * (self.nv - 1), 0, self.nv - 1.001); i, j = x.astype(int), y.astype(int); a, b = (x - i)[..., None], (y - j)[..., None]
        g = G.reshape(self.nv, self.nu, 3); return (g[j, i] * (1 - a) + g[j, i + 1] * a) * (1 - b) + (g[j + 1, i] * (1 - a) + g[j + 1, i + 1] * a) * b

    def cloth(self, u):
        """cloth vertices at shot time u: the charred rim shrinks and curls up as the fire passes"""
        S = self.burn(u); q = self.uv / TR; s = cv2.remap(S, q[:, 0].astype(f32).reshape(self.nv, self.nu), q[:, 1].astype(f32).reshape(self.nv, self.nu), cv2.INTER_LINEAR).ravel()
        c = smooth(.012, -.030, s); G = self.G.copy(); n = R.n3(np.c_[self.uv, np.zeros(len(self.uv))], 48., 91)
        G[:, 2] += c * (.004 + .016 * n); G[:, 0] -= c * .008 * n; return G, S, s

    # ---------------------------------------------------------------- one frame
    def draw(self, kam, f, n, hop=0., spin=0., fk=1., fire=1., only=None):
        """-> dict(veil=(premult RGBA, light), toy=(premult RGBA, light), ...) at screen size over the roi rows"""
        u = f / (n - 1.); G, S, sv = self.cloth(u); M = self.M
        q = np.vstack([kam(G[::9]), kam(self.obj(M['P'][::7], hop)), kam(self.obj(self.S['P'][::3], hop)), kam(self._cord(hop)[0]), kam(np.vstack([c[0] for c in self.chips if c[0][:, 0].max() > -.12]))])
        lo, hi = np.floor(q.min(0) - 12).astype(int), np.ceil(q.max(0) + 12).astype(int); roi = (max(0, lo[0]), max(0, lo[1]), min(W, hi[0]), min(H, hi[1])); Bf = R.Buf(*roi); self.GG, self.SS_ = G, S
        lk = self.light['k']; la = self.light['a']; nc = len(G); Z0 = np.zeros
        def add(name, P, F, N, ao, at, burn=None):
            v, d = kam.full(P); Bf.add(name, v, d, F, np.c_[P, N, ao, at].astype(f32), burn)
        cN = R.vnormals(G, self.cF); lace = S + .004 + .030 * self.B['fr'] ** 1.3
        if only != 'toy':
            add('veil', G, self.cF, cN, la[lk[0]:lk[1]], np.c_[self.uv, la[lk[1]:lk[2]], Z0(nc)], (lace, 0., self.uv, 1 / TR, 1 / TR))
        if only != 'veil':
            add('body', self.obj(M['P'], hop), M['F'], self.obj(M['N'], hop, True), la[lk[2]:lk[3]], np.c_[M['P'], Z0(len(M['P']))])
            j = 3
            for ax in A.AX:
                for sg in (1, -1):
                    a = spin if (ax > 0 and sg > 0) else (.5 + ax * .13 + sg); c, s = math.cos(a), math.sin(a); w = M['wP']; q = np.c_[w[:, 0] * c - w[:, 2] * s, w[:, 1] * sg, w[:, 0] * s + w[:, 2] * c]; wn = M['wN']; qn = np.c_[wn[:, 0] * c - wn[:, 2] * s, wn[:, 1] * sg, wn[:, 0] * s + wn[:, 2] * c]
                    add('wheel%d%d' % (ax > 0, sg > 0), self.obj(q + [ax, sg * A.WY, A.RW], hop), M['wF'], self.obj(qn, hop, True), la[lk[j]:lk[j + 1]], np.c_[w, np.full(len(w), sg)]); j += 1
            add('ip', self.obj(self.S['P'], hop), self.S['F'], self.obj(self.S['N'], hop, True), la[lk[7]:lk[8]], self.S['A'])
            cP, cF, cN_, cs = self._cord(hop); add('kordon', cP, cF, cN_, np.full(len(cP), .8), np.c_[cs, np.tile(np.arange(7) / 7., len(cP) // 7), Z0((len(cP), 2))])
            p, F, N = R.merge([(c[0], c[1], c[2]) for c in self.chips]); add('tas', p, F, N, np.full(len(p), .75), Z0((len(p), 4)))
        if only != 'toy': self._add_brooch(add)
        self.Bf = Bf; T = Bf.tid; idx = np.flatnonzero(T.ravel() >= 0); a = Bf.attrs().reshape(-1, 11)[idx]; tid = T.ravel()[idx]
        names = [q[0] for q in Bf.parts]; part = (np.searchsorted(np.array([q[1] for q in Bf.parts]), tid, 'right') - 1).astype(np.int32)
        pid = np.full(T.size, -1, np.int32); pid[idx] = part; pid = pid.reshape(T.shape)
        X, N, ao, at = a[:, :3], a[:, 3:6], a[:, 6], a[:, 7:]; N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6)
        view = self.p.e.astype(f32) - X; view /= np.linalg.norm(view, axis=1, keepdims=True); back = (N * view).sum(1) < 0
        alb = np.zeros((len(idx), 3), f32); em = np.zeros((len(idx), 3), f32); press = np.ones(len(idx), f32); nofold = np.zeros(len(idx), bool)
        isv = np.isin(part, [i for i, nm in enumerate(names) if nm in ('veil', 'igne')]); trans = np.zeros(len(idx), f32); charm = np.zeros(len(idx), f32); bron = np.zeros(len(idx), bool)
        for i, nm in enumerate(names):
            m = np.flatnonzero(part == i)
            if not len(m): continue
            if nm == 'veil':
                N[m] = np.where(back[m][:, None], -N[m], N[m]); ao[m] = np.where(back[m], at[m, 2], ao[m])
                alb[m], em[m], charm[m] = self._linen(at[m, 0], at[m, 1], back[m], S, u, fk); trans[m] = 1 - charm[m]; press[m] = .72 + .56 * R.n3(np.c_[at[m, :2], np.zeros(len(m))], 30., 95)
            elif nm == 'body':
                O = at[m, :3]; e = np.empty(len(m), f32); o = np.empty((len(m), 3), f32); F0 = M['F'][tid[m] - Bf.parts[i][1], 0]
                A._facets(np.ascontiguousarray(O), F0.astype(np.int32), self.seeds['c'], self.seeds['SP'], self.seeds['SN'], np.ascontiguousarray(self._loc(N[m], hop)), .74, o, e)
                N[m] = self.obj(o, hop, True); alb[m], charm[m], ee = A.paint_body(O, e); em[m] = ee[:, None] * rgb('#ff5a14') * (.6 + .5 * fk)
                rid = smooth(.085, .02, e) * smooth(.45, .62, R.n3(O, (.5, .8, .8), 96)); alb[m] *= (1 + .10 * rid)[:, None]; press[m] = .75 + .5 * R.n3(O, .42, 97)
            elif nm.startswith('wheel'):
                alb[m] = A.paint_wheel(at[m, :3], at[m, 3]); press[m] = .8 + .4 * R.n3(at[m, :3], .5, 98)
            elif nm == 'ip': alb[m], em[m] = self._string(at[m], fk)
            elif nm == 'kordon':
                tw = np.mod(at[m, 0] / .0052 + at[m, 1], 1.); alb[m] = rgb('#d8bd8a') * np.where(tw < .30, .66, 1.)[:, None]
            elif nm == 'igne':
                r_, th = np.hypot(at[m, 0], at[m, 1]), np.arctan2(at[m, 1], at[m, 0]); alb[m] = rgb('#c98f3f'); disc = tid[m] - Bf.parts[i][1] < 2 * 14 * 72
                pet = np.abs(np.mod(th / (math.pi / 4), 1.) - .5) * 2; dk = ((r_ > .72) & (r_ < .84)) | ((r_ > 1.44) & (r_ < 1.56)) | ((r_ > .84) & (r_ < 1.44) & (pet * r_ * .39 > .30)) | ((r_ > 1.56) & (np.abs(np.mod(th * 13 / math.pi, 1.) - .5) > .38))
                alb[m] *= np.where(dk & disc, .42, 1.)[:, None]; bron[m] = True
            else: alb[m] = rgb('#c3ad97') * (1 - .25 * (R.n3(X[m], 160., 99) > .62))[:, None]
        # tones: key light with cast shadows, cleaned to one drawn edge; contact darkness makes the deepest tone
        lit = self.keymap.lit(X + N * .0022, .0022, 1.); full = np.zeros(T.size, f32); full[idx] = lit; cov = np.zeros(T.size, f32); cov[idx] = 1.; full, cov = full.reshape(T.shape), cov.reshape(T.shape)
        lit = (cv2.GaussianBlur(full, (0, 0), 2.6) / np.maximum(cv2.GaussianBlur(cov, (0, 0), 2.6), 1e-3)).ravel()[idx] > .5
        cl = part == names.index('veil') if 'veil' in names else np.zeros(len(idx), bool); col = np.empty((len(idx), 3), f32); lens = np.array([-.42, -.50, .76]) / 1.0025
        # the small fire (inside tone): warm planes in hard steps on what faces it, glow through the thin cloth, all with its flicker
        R.tone(N.astype(f32), KEY, lit, ao, cl, bron, lens, X.astype(f32), alb, TONES.astype(float), LINEN.astype(float), self.fire_at(u).astype(float), float(fire * fk), trans, charm, em, col)
        press_img = np.ones(T.size, f32); press_img[idx] = press; inkm, own = R.ink(Bf, pid, press_img.reshape(T.shape), gmin=.0032, gfull=.026, w=(.5, 4.2), sil=1.12)[:2]
        slot = np.full(T.size, -1, np.int32); slot[idx] = np.arange(len(idx), dtype=np.int32); isv = np.array([nm in ('veil', 'igne') for nm in names] + [False]); toy = np.array([nm in ('body', 'ip') or nm.startswith('wheel') for nm in names] + [False])
        m1, m2 = self._rims(Bf, toy[pid]); h, w = Bf.h // Bf.ss, Bf.w // Bf.ss; oL, oE = np.zeros((2, h, w, 4), f32), np.zeros((h, w, 3), f32)
        R.compose(slot.reshape(T.shape), col, em, T, pid, np.asarray(own, np.int32), inkm, m1, m2, isv, INK.astype(float), rgb('#ffce86').astype(float), rgb('#ff8a3c').astype(float), Bf.ss, oL, oE)
        return dict(veil=oL[0], toy=oL[1], light=oE, z=cv2.resize(Bf.zb, (w, h), interpolation=cv2.INTER_NEAREST), roi=roi)

    def _loc(self, Nw, hop):
        """world directions -> object space (inverse of obj for normals)"""
        B = self.obj(np.eye(3), hop, True); return (Nw @ B.T.astype(f32)).astype(f32)

    def fire_at(self, u): return (FIRE0 + np.array([-.030, .004, 0.]) * u).astype(f32)

    def _rims(self, Bf, toy):
        """thin hot edges: from the burning temple on every upper-left border, and an orange one from the burning blade on the right of the
        horse, which keeps its dark haunch apart from the dark hall"""
        ss = Bf.ss; z = Bf.zb; out = []; g = lambda m: cv2.GaussianBlur(m.astype(np.uint8) * f32(1), (0, 0), .7 * ss)
        dx, dy = int(round(1.6 * ss)), int(round(1.9 * ss)); m = np.zeros(z.shape, bool); m[dy:, dx:] = z[:-dy, :-dx] - z[dy:, dx:] > .05; m[:dy] = True; out.append(g(m & (z < 1e8)))
        dx, dy = int(round(2.1 * ss)), int(round(.7 * ss)); m = np.zeros(z.shape, bool); m[dy:, :-dx] = z[:-dy, dx:] - z[dy:, :-dx] > .06; out.append(g(m & (z < 1e8) & toy)); return out

    # ---------------------------------------------------------------- materials
    def _linen(self, u, v, back, S, us, fk):
        """woven linen at cloth coordinates (m): ochre cream, a narrow madder border with a Greek key, scorch, embers, char"""
        n = len(u); P = np.c_[u, v, np.zeros(n)]; big = R.n3(P, 14., 101); alb = np.tile(rgb('#ecd6a4'), (n, 1)).astype(f32) * (1 + .09 * (big[:, None] - .5))
        th = np.abs(np.mod(v / .0125, 1.) - .5); alb *= (1 - .06 * (th < .06))[:, None]                                 # a thicker thread now and then
        d = np.minimum(np.minimum(v, K.LV - v), u)                                                                      # distance to the hem (the far end is burnt)
        along = np.where(np.minimum(v, K.LV - v) <= u, u, v); c = .0040; y0 = .0135; gy = (d - y0) / c; per = np.mod(along / c, 6.); iy = np.floor(gy).astype(int); ix = np.floor(per).astype(int)
        KEYP = np.array([[1, 0, 1, 1, 1, 1], [1, 0, 1, 0, 0, 0], [1, 0, 1, 1, 1, 0], [1, 0, 0, 0, 1, 0], [1, 1, 1, 1, 1, 0]], bool)
        ok = (iy >= 0) & (iy < 5); mt = np.zeros(n, bool); mt[ok] = KEYP[iy[ok], ix[ok]]; ln = ((d > .0065) & (d < .0100)) | ((d > .0370) & (d < .0398)); fine = (d > .0425) & (d < .0438)
        fade = .90 - .25 * (R.n3(P, 40., 102) > .62); mad = rgb('#96382a')
        k = ((mt | ln) * fade * np.where(back, .50, 1.))[:, None]; alb = alb * (1 - k) + mad * k; k = (fine * .6 * np.where(back, .4, 1.))[:, None]; alb = alb * (1 - k) + rgb('#4a5270') * k
        alb = np.where(back[:, None], alb * [.90, .87, .86], alb).astype(f32)
        # scorch, ember, char along the burn field
        q = lambda T: cv2.remap(T, (u / TR).astype(f32).reshape(-1, 1), (v / TR).astype(f32).reshape(-1, 1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).ravel() if n < 32000 else self._look(T, u, v)
        s, sp = q(S), q(self.B['sp'])
        w = s + .020 * (sp - .5) * 2
        for a, b, cc in ((.038, .55, '#c08a4e'), (.025, .75, '#7e4a28'), (.0135, .88, '#3a1d17')):
            k = (smooth(a + .0009, a - .0009, w) * b)[:, None]; alb = alb * (1 - k) + rgb(cc) * k
        spk = ((sp > .70) & (s < .048)).astype(f32)[:, None] * .7; alb = alb * (1 - spk) + rgb('#5a3018') * spk
        ch = (s < 0).astype(f32); n5 = R.n3(P, 210., 104); n6 = R.n3(P, 70., 105)
        k = ch[:, None]; ash = smooth(.60, .72, n5)[:, None]; alb = alb * (1 - k) + (rgb('#241614') * (1 - ash) + rgb('#6b5a54') * ash) * k
        # the ember line: white-hot thread, orange body, dying in places; a few veins glow on in the char
        br = .35 + .65 * smooth(.34, .60, R.n3(np.c_[u, v, np.full(n, us * .35)], 60., 106)); fl = .82 + .18 * fk
        e1 = smooth(.0052, .0020, np.abs(s + .0004)); e2 = smooth(.0022, .0010, np.abs(s))
        vein = smooth(.030, .010, np.abs(R.n3(P, 95., 107) - .5)) * ch * smooth(-.030, -.004, s) * smooth(.45, .62, n6)
        em = (e1 * br * fl)[:, None] * rgb('#ff5a10') * 1.0 + (e2 * br * fl)[:, None] * rgb('#ffd890') * 1.1 + (vein * fl)[:, None] * rgb('#ff6a18') * .9
        return alb.astype(f32), em.astype(f32), ch

    @staticmethod
    def _look(T, u, v):
        n = len(u); k = int(math.ceil(n / 8192.)); pad = k * 8192 - n
        a = np.pad((u / TR).astype(f32), (0, pad)).reshape(k, 8192); b = np.pad((v / TR).astype(f32), (0, pad)).reshape(k, 8192)
        return cv2.remap(T, a, b, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).ravel()[:n]

    def _string(self, at, fk):
        """mane and tail: twisted cream-brown string, the tail bound with madder thread, its ends singed"""
        kind, s, i, w = at[:, 0], at[:, 1], at[:, 2], at[:, 3]; i = np.rint(i); h = np.mod(np.sin(i * 12.9898) * 43758.5453, 1.)
        c = rgb('#8c6238') * (1 - h[:, None]) + rgb('#c79a5c') * h[:, None]; tw = np.mod(s / .62 + w * 1., 1.); c = c * np.where(tw < .26, .62, 1.)[:, None]
        t2 = (kind > 1.5) & (s > 1.2) & (s < 2.3); c[t2] = rgb('#a03626') * np.where(np.mod(s[t2] / .22, 1.) < .3, .6, 1.)[:, None]
        b = (kind > 1.5) * smooth(7.2, 9.2, s + 2.2 * h); c = c * (1 - b[:, None]) + rgb('#241512') * b[:, None]
        em = (smooth(.05, .0, np.abs(b - .55)) * (h > .35) * .7)[:, None] * rgb('#ff7a22') * (.7 + .4 * fk); return c.astype(f32), em.astype(f32)

    def _add_brooch(self, add):
        P, F, N = self._br if hasattr(self, '_br') else brooch(); self._br = (P, F, N)
        u, v = BRO; h = .004; p = self.at_uv(self.G, np.array([u, u + h, u]), np.array([v, v, v + h])); nn = np.cross(p[1] - p[0], p[2] - p[0]); nn /= np.linalg.norm(nn)
        if nn @ (self.p.e - p[0]) < 0: nn = -nn
        a = np.cross(nn, [.3, .2, 1.]); a /= np.linalg.norm(a); b = np.cross(nn, a); M_ = np.stack([a, b, nn]); add('igne', p[0] + nn * .002 + P @ M_ * .0100, F, N @ M_, np.full(len(P), .7), np.c_[P, np.zeros(len(P))])


BRO = (.748, .100)                                                                    # where her pin sits (cloth coordinates, m)
