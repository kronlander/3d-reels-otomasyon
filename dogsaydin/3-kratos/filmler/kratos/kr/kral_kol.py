"""k13 barbarian king: his raised right arm and the war hammer as one sculpture (kr/kral_sdf): motor/el3b's posable hand closed round a
thick haft, own muscles, a hide-and-iron bracer, an arm ring, and a hammer of a forged block strapped and nailed to its haft.

    rig = kol(...joints...); g = trace_kol(rig, S, clip)
Joints are given in the king's drawing px (= screen px of frame 0) plus z in units toward the camera.  1 unit = 10 cm of a normal man."""
import math
import numpy as np
from motor import el3b as E
from kr import kral_sdf as SD

f32 = np.float32
unit = E.unit
# labels = pieces of the drawing (kr/kral_ciz gives each its material)
PALM, THUMB, FIN, FORE, BIC, TRI, DEL = 0, 1, 2, 6, 7, 8, 9              # FIN + 0..3
CUFF, BAND, RIVET, ARMRING, HAFT, WRAP, BLOCK, FACE, STUD, STRAP, NAIL, CAP, LACE = 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22
G_CUFF, G_BAND, G_RIV, G_RING, G_HAFT, G_WRAP, G_BLOCK, G_FACE, G_STRAP, G_NAIL, G_CAP = 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17
NG = 18
D, FPX, CX, CY = 10.5, 166., 520., 640.                         # eye distance (units), px per unit at z = 0, principal point (drawing px)
THICK = 1.12                                                    # finger thickness


def grip(m=18., d=6., thumb=(40, 24, 30, 40, -10)):
    """a fist closed round the haft: m = extra knuckle flexion, d = how far the finger joints open"""
    return E.pose(index=(46 - d + m, 74 - d, 46 - d * .6, 1.), middle=(52 - d + m, 78 - d, 48 - d * .6, 0), ring=(56 - d + m, 80 - d, 48 - d * .6, -1.),
                  little=(62 - d + m, 82 - d, 46 - d * .6, -2.), thumb=thumb, wrist=(0, 0), cup=.45)


GRIP = grip()


def cam(S=1.): return E.Cam(CX * S, CY * S, FPX * D * S, D)


def world(px, py, z): return np.array([(px - CX) * (D - z) / (FPX * D), -(py - CY) * (D - z) / (FPX * D), z])


HK = 1.16                                                       # his hands are big even for him


def _build(**k):
    """el3b's proportions, every length scaled by HK, thicker fingers"""
    def sc(v): return {a: sc(b) for a, b in v.items()} if isinstance(v, dict) else tuple(np.asarray(v, float) * HK) if np.ndim(v) else float(v) * HK
    B = E.build(); keep = dict(thenar=dict(at=B['thenar']['at']), hypo=dict(tilt=B['hypo']['tilt']), thumb=dict(rest=B['thumb']['rest']))
    for n in ('cmc', 'mcp', 'seg', 'rad', 'palm', 'thenar', 'hypo', 'heel', 'pad', 'thumb'): B[n] = dict(sc(B[n]), **keep.get(n, {}))
    B.update(k); B['rad'] = {n: tuple(v * THICK for v in t) for n, t in B['rad'].items()}
    B['thumb'] = dict(B['thumb'], rad=tuple(v * 1.10 for v in B['thumb']['rad'])); return B


HAFT_AT = (.685, .345, .158)                                    # (y, z, r) of the haft in the closed fist (measured on the hand's own field)


class Kol:
    def __init__(self, sh, el, wr, haft, roll=.45, wrist=0.):
        S, El, W = (np.asarray(v, float) for v in (sh, el, wr)); af = unit(W - El); au = unit(El - S)
        x = unit(np.asarray(haft, float)); z = unit(np.cross(x, af)); y = np.cross(z, x); Rw = np.c_[x, y, z]
        self.S3, self.E3, self.W3, self.af, self.au, self.haft, self.roll, self.Rw = S, El, W, af, au, x, roll, Rw
        self.Lf, self.Lu = float(np.linalg.norm(W - El)), float(np.linalg.norm(El - S))
        rig = self
        class H(E.Hand):
            def _rig(s):
                E.Hand._rig(s); s.J['arm'] = (np.zeros(3), E.axes(y=Rw.T @ rig.af, z=np.array([0, 0, 1.])))
        h = H(_build(arm=dict(r=(.285, .31, .42, .40), y=(0., -.40, -self.Lf * .72, -self.Lf), sq=(.72, .78, .92, .95))), GRIP, Rw, W, arm_len=self.Lf)
        self.hand = h; T = self.T = SD.Table()
        lab = np.r_[0, 0, 0, 1, 1, 1, np.repeat(np.arange(2, 6), 3), FORE, CUFF]                       # el3b labels -> ours
        T.take(h.T, lambda g, l: lab[l])
        self._muscles(); self._bracer(); self._hammer()
        gk = np.r_[E.Hand.GK[:6], .09, np.zeros(NG - 7)]; gb = np.r_[E.Hand.GB[:7], np.zeros(NG - 7, np.int64)]
        self.A = T.arrays(gk, gb); self.ext = T.extent()

    def _muscles(self):
        T, S, El, au, af, Lu, Lf = self.T, self.S3, self.E3, self.au, self.af, self.Lu, self.Lf
        b = unit(af - au * (af @ au)); n = unit(np.cross(au, b)); n = n if n[2] > 0 else -n               # b: flexor side, n: toward the camera
        self.b, self.n = b, n; Ru = E.axes(y=au, z=n); Rf = E.axes(y=af, z=n); bf = unit(b - af * (b @ af)); self.Rf, self.bf = Rf, bf
        c = lambda t, u=0., v=0.: S + au * Lu * t + b * u + n * v
        cf = lambda t, u=0., v=0.: El + af * Lf * t + bf * u + n * v
        self.cu, self.cf = c, cf; g = 6
        T.cone(c(-.1), c(.96), .48, .29, g, BIC, k=.08)
        T.ellip(c(.58, .33, .04), Ru, (.36, .70, .38), g, BIC, k=.04)                         # biceps, bunched by the bent elbow
        T.ellip(c(.56, .08, .28), Ru, (.22, .78, .24), g, BIC, k=.03)                         # brachialis strip on the outside
        T.ellip(c(.42, -.26, .20), E.axes(y=unit(au + b * .13), z=n), (.31, .84, .33), g, TRI, k=.02)      # triceps: lateral head
        T.ellip(c(.42, -.44, -.10), E.axes(y=unit(au + b * .10), z=n), (.33, .98, .36), g, TRI, k=.03)     # long head
        T.cone(c(.70, -.24, .10), El - b * .16, .20, .15, g, TRI, k=.08)                      # tendon to the elbow
        T.ellip(c(.05, .02, .16), E.axes(y=unit(au - b * .06), z=n), (.64, .84, .56), g, DEL, k=.02)       # deltoid: a big cap ...
        T.ellip(c(.31, .02, .33), E.axes(y=unit(au - b * .02), z=n), (.27, .60, .27), g, DEL, k=.10)        # ... running into a point
        T.cone(El - b * .05, El - b * .27 - af * .13 + n * .04, .21, .13, g, FORE, k=.10)      # olecranon: the point of the elbow
        T.cone(c(.74, .22, .26), cf(.50, .17, .20), .19, .20, g, FORE, k=.03)                 # brachioradialis over the elbow
        T.ellip(cf(.36, .24, .06), Rf, (.27, .66, .31), g, FORE, k=.05)
        T.ellip(cf(.46, -.24, .08), E.axes(y=unit(af + bf * .10), z=n), (.25, .66, .31), g, FORE, k=.05)
        T.ellip(cf(.38, -.03, .27), E.axes(y=unit(af + bf * .06), z=n), (.16, .70, .17), g, FORE, k=.025)    # extensor strip

    def _bracer(self):
        T, cf, cu, Rf, Lf, n, bf = self.T, self.cf, self.cu, self.Rf, self.Lf, self.n, self.bf
        a, e = .50, .99; r0, r1 = .50, .355; sl = (r1 - r0) / (Lf * (e - a)); m = (a + e) / 2; h = Lf * (e - a) / 2
        self.br = (a, e, r0, r1)
        rr = lambda t: r0 + (r1 - r0) * (t - a) / (e - a); self.rr = rr
        T.ring(cf(m), Rf, (r0 + r1) / 2, .96, h, .05, G_CUFF, CUFF, slope=sl)
        T.cone(cf(a + .02), cf(e - .02), r0 - .03, r1 - .03, G_CUFF, CUFF)                    # its dark inside
        for t, hh in ((a + .055, .085), (.70, .06), (e - .045, .075)):
            T.ring(cf(t), Rf, rr(t) + .06, .96, hh, .035, G_BAND, BAND, slope=sl)
            for ph in np.arange(-72, 100, 34):
                d = math.cos(math.radians(ph)) * n * .96 + math.sin(math.radians(ph)) * bf
                T.ellip(cf(t) + d * (rr(t) + .10), E.axes(y=Rf[:, 1], z=unit(d)), (.052, .052, .042), G_RIV, RIVET)
        # a twisted bronze arm ring over the biceps
        c = cu(.60, -.02, .06); Ru = E.axes(y=self.au, z=n)
        for s_, r_ in ((-.085, .035), (.0, .05), (.085, .035)): T.ring(c + self.au * s_, Ru, .60, .92, .022, r_, G_RING, ARMRING, rr=.02)

    def _hammer(self):
        T = self.T; x = self.haft; hy, hz, hr = np.array(HAFT_AT) * HK; self.hr = hr
        y0 = self.Rw[:, 1]; y = unit(y0 - x * (y0 @ x)); z = np.cross(x, y); o = self.W3 + self.Rw @ np.array([0., hy, hz])
        cr, sr = math.cos(self.roll), math.sin(self.roll); y, z = y * cr + z * sr, z * cr - y * sr
        self.hx, self.hy, self.hz, self.ho = x, y, z, o; P = lambda a, b=0., c=0.: o + x * a + y * b + z * c; self.P = P
        R = np.c_[y, x, z] * [1, 1, -1]; Rb = R; hc = 2.72; self.hc = hc                                  # local +y along the haft
        # haft: a thick, slightly crooked ash pole
        pts = np.array([P(-1.30, .01), P(-.6, -.015), P(.2, .0), P(1.0, .02), P(hc, 0.)]); T.path(pts, np.array([1.02, .98, .97, 1.02, 1.05]) * hr, G_HAFT, HAFT, k=.02)
        T.cone(P(-1.38), P(-1.22), hr * 1.55, hr * 1.40, G_CAP, CAP); T.cone(P(-1.52), P(-1.38), hr * .7, hr * 1.35, G_CAP, CAP)      # pommel
        for i in range(6): T.ring(P(-1.02 + i * .095), R, hr * 1.02, 1., .034, .030, G_WRAP, WRAP, rr=.012)
        # the head: a forged block, flared striking faces with blunt studs
        L_, Wb, Tb = .92, .47, .50; self.dims = (L_, Wb, Tb)
        T.slab(P(hc), Rb, L_, L_, Wb, Tb, .05, G_BLOCK, BLOCK)
        for sg in (-1, 1):
            T.slab(P(hc, sg * (L_ - .02)), Rb, .16, .16, Wb + .11, Tb + .11, .06, G_FACE, FACE)
            for u in (-.31, .31):
                for v in (-.31, .31): p = P(hc + u, sg * (L_ + .19), v); T.cone(p, p + y * sg * .24, .165, .045, G_FACE, STUD)
        # bound on: two iron straps round the block along the haft, a socket collar with langets, cap and wedge
        for v in (-.40, .40):
            T.slab(P(hc, v), Rb, .095, .095, Wb + .07, Tb + .07, .02, G_STRAP, STRAP)
            for u in (-.36, 0., .36): T.ellip(P(hc + u, v, -(Tb + .10)), Rb, (.062, .062, .05), G_NAIL, NAIL); T.ellip(P(hc + u, v, (Tb + .10)), Rb, (.062, .062, .05), G_NAIL, NAIL)
        T.ring(P(hc - Wb - .20), R, hr * 1.30, 1., .22, .055, G_CAP, CAP, rr=.02)
        T.ring(P(hc - Wb - .44), R, hr * 1.36, 1., .045, .07, G_CAP, CAP, rr=.02)
        T.cone(P(hc + Wb + .02), P(hc + Wb + .20), hr * 1.45, hr * 1.15, G_CAP, CAP)


def kol(sh=(352, 800, -.5), el=(142, 545, .75), wr=(306, 292, -.05), haft=(.985, .13, -.08), roll=.42):
    return Kol(world(*sh), world(*el), world(*wr), haft, roll)


def trace_kol(rig, S=1., clip=None): return SD.trace(rig.A, rig.ext, cam(S), clip)


def tex(k):
    """painter's texture for the arm and the hammer: worn iron with rubbed edges on the block, its faces, straps and collar"""
    from kr import kral_ciz as KZ
    L_, Wb, Tb = k.dims
    def f(g, col, F):
        q = g.P - k.ho; a, b, c = q @ k.hx - k.hc, q @ k.hy, q @ k.hz; front = np.abs(np.einsum('ijk,k->ij', g.N, k.hz.astype(f32))) > .7
        KZ.wear(g, col, F, [BLOCK], a, b + .8 * c, np.where(front, Wb + .05 - np.abs(a), 9.))
        KZ.wear(g, col, F, [FACE], a, b + .8 * c, np.where(front, np.minimum(Wb + .17 - np.abs(a), .22 - np.abs(np.abs(b) - (L_ - .02))), 9.))
        KZ.wear(g, col, F, [STRAP], a, b * 2. + .8 * c, np.where(front, .115 - np.abs(np.abs(b) - .40), 9.), .8); KZ.wear(g, col, F, [CAP, BAND], a * 1.4 + .3 * c, b * 1.4 + c, None, .8)
    return f
