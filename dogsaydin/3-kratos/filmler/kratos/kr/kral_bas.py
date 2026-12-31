"""k13 barbarian king: his head as a sculpture (kr/kral_sdf): heavy brow over deep sockets, a nose broken twice, a snarl with teeth, an iron
helm with a riveted brow band, a crest and a cheek plate, two ox horns; the beard is a dark base volume here, its locks and braids are
drawn on top (kr/kral_kil.py).

Local frame: f forward (where he looks), u up, r to his right (toward the camera when he looks to screen right); origin between the
ears at eye height; 1 unit = 10 cm of a normal man (eye line to chin 1.15)."""
import math
import numpy as np
from motor import el3b as E
from kr import kral_sdf as SD

unit = E.unit
EYE_C, EYE_R = (.775, -.095, .345), .185                       # eyeball centre (f, u, |r|) and radius; the eye itself is drawn by kral_kil.eye
FACE, NOSE, LIP, EYE, TEETH, MOUTH, HELM, BROWB, CREST, CHEEK, RIV, HORN, HBAND, BEARD, NECK, BROW = range(16)
MAT = ['face', 'face', 'face2', 'socket', 'teeth', 'mouth', 'iron', 'bronze', 'bronze', 'iron', 'steel', 'horn', 'bronze', 'hair', 'skin2', 'hair']
GS, GE, GT, GM, GH, GB, GC, GR, GN, GBE, GNK, GBR = range(12)          # skin, eye, teeth, mouth, helm, band, cheek plate, rivets, horns, beard, neck, brow hair
NG = 12
D, FPX, CX, CY = 11., 149., 520., 760.


def cam(S=1.): return E.Cam(CX * S, CY * S, FPX * D * S, D)


def world(px, py, z): return np.array([(px - CX) * (D - z) / (FPX * D), -(py - CY) * (D - z) / (FPX * D), z])


class Bas:
    """yaw: 0 = he looks at the camera, 90 = profile to screen right; pitch > 0 looks up; roll > 0 leans the head back (screen, about the
    view axis); jaw 0..1 opens the mouth"""
    def __init__(self, pos=(470, 505, .2), yaw=68., pitch=-6., roll=0., jaw=.7, look=(0., 0.)):
        y, p = math.radians(yaw), math.radians(pitch)
        f = np.array([math.sin(y), 0, math.cos(y)]); r = np.array([-math.cos(y), 0, math.sin(y)]); u = np.array([0, 1., 0])
        f, u = f * math.cos(p) + u * math.sin(p), u * math.cos(p) - f * math.sin(p)
        ro = math.radians(roll); c, s = math.cos(ro), math.sin(ro); Rz = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
        self.f, self.u, self.r = Rz @ f, Rz @ u, Rz @ r; self.o = world(*pos); self.jaw = jaw; self.look = look
        self.R = np.c_[self.f, self.u, self.r]                                           # local (f, u, r) -> world
        # the beard hangs: below the chin it follows only a third of the nod
        q = math.radians(-9. + (pitch + 9.) * .30); f2 = np.array([math.sin(y), 0, math.cos(y)]) * math.cos(q) + np.array([0, math.sin(q), 0])
        u2 = np.array([0, math.cos(q), 0]) - np.array([math.sin(y), 0, math.cos(y)]) * math.sin(q); self.Rh = np.c_[Rz @ f2, Rz @ u2, self.r]
        self.T = SD.Table(); self._skull(); self._mouth(); self._beard(); self._helm(); self._horns()
        gk = np.zeros(NG); self.A = self.T.arrays(gk, np.zeros(NG, np.int64)); self.ext = self.T.extent()

    def hang(self, q):
        """local points of the beard -> world: rigid with the head at the chin, more and more left to hang below it"""
        q = np.asarray(q, float); pv = np.array([.70, -1.10, 0.]); k = np.clip((-q[..., 1] - 1.05) / .55, 0, 1)[..., None]; k = k * k * (3 - 2 * k)
        return self.o + (q @ self.R.T) * (1 - k) + (pv @ self.R.T + (q - pv) @ self.Rh.T) * k

    def side(self, fu, lift=0.):
        """points (f, u) dropped onto the near side of the head -> world points, normals, ok"""
        fu = np.asarray(fu, float); O = self.o + np.c_[fu, np.full(len(fu), 2.2)] @ self.R.T; X, N, ok = SD.snap(self.A, O, -self.r); return X + N * lift, N, ok

    def W(self, *q): return self.o + self.R @ np.asarray(q[0] if len(q) == 1 else q, float)

    def _e(self, c, rad, g, lab, k=0., op=0, tilt=None):
        R = self.R if tilt is None else self.R @ tilt; self.T.ellip(self.W(c), R, rad, g, lab, k, op)

    def _c(self, a, b, r1, r2, g, lab, k=0., op=0): self.T.cone(self.W(a), self.W(b), r1, r2, g, lab, k, op)

    def _skull(self):
        e, c = self._e, self._c; g = GS
        e((-.10, .36, 0), (.98, .84, .76), g, FACE)
        e((.50, .02, 0), (.46, .60, .62), g, FACE, k=.12)                                  # the front of the face
        e((.56, -.50, 0), (.42, .46, .47), g, FACE, k=.12)                                 # upper jaw
        e((-.40, -.12, 0), (.74, .62, .76), g, BEARD)                                      # the hair at the back of the skull (its locks are drawn)
        for s in (-1, 1):
            e((.62, -.30, s * .46), (.29, .14, .20), g, FACE, k=.08)                       # cheekbones
            c((-.02, -.42, s * .60), (.04, -.74, s * .58), .17, .17, g, FACE, k=.10)       # the corner of the jaw
        for s in (-1, 1): e((1.03, -.075, s * .35), (.24, .145, .215), g, FACE, k=.05, op=1)   # sockets
        for s in (-1, 1):
            fr = 0. if s > 0 else -.07                                                        # the far brow hides behind the helm band
            c((1.03 + fr, .015, s * .08), (.99 + fr, .11, s * .40), .100, .115, g, FACE, k=.05); c((.99 + fr, .11, s * .40), (.72, .07, s * .66), .115, .09, g, FACE, k=.05)   # brow ridge
        c((.98, .01, 0), (1.17, -.12, .02), .080, .100, g, NOSE, k=.05)                      # the nose: a hump where it was broken ...
        c((1.17, -.12, .02), (1.165, -.26, -.04), .092, .076, g, NOSE, k=.03)                # ... pushed in below it ...
        c((1.165, -.26, -.04), (1.315, -.405, .015), .076, .098, g, NOSE, k=.03)               # ... and a heavy, hanging tip
        e((1.05, -.31, 0), (.19, .19, .13), g, NOSE, k=.06)
        for s in (-1, 1): e((1.13, -.425, s * .125), (.130, .078, .075), g, NOSE, k=.03)       # wings
        for s in (-1, 1): e((1.20, -.500, s * .075), (.070, .034, .036), g, NOSE, k=.015, op=1)
        for s in (-1, 1):
            e((EYE_C[0], EYE_C[1], s * EYE_C[2]), (EYE_R,) * 3, GE, EYE)
            tl = E.rx(s * 14.) @ E.rz(8.)
            e((.88, .035, s * .36), (.17, .080, .22), g, FACE, k=.02, tilt=tl); e((.83, -.265, s * .35), (.17, .080, .20), g, FACE, k=.03)       # heavy lids, angry slant
        self.T.cone(self.W((-.22, -.75, 0)), self.W((-.75, -2.1, 0)), .66, .86, GNK, NECK)

    def _mouth(self):
        """a snarl: the upper lip pulled off the teeth, the jaw dropped by self.jaw"""
        e, c = self._e, self._c; j = self.jaw; dy = -.24 * j; df = -.07 * j; self.jd = (df, dy)
        for s in (-1, 1): c((.12 + df, -.80 + dy * .6, s * .48), (.76 + df, -1.02 + dy, s * .20), .17, .20, GS, FACE, k=.12)              # lower jaw
        e((.86 + df, -1.03 + dy, 0), (.20, .17, .27), GS, FACE, k=.10)                                                               # chin
        e((.98, -.755 + dy * .5, 0), (.40, .075 + .17 * j, .38), GS, LIP, k=.03, op=1)                                                # the open mouth
        e((.62, -.755 + dy * .5, 0), (.33, .12 + .16 * j, .33), GM, MOUTH)
        for s in (-1, 1):                                                                                                    # teeth: two rows on arcs
            for i in range(5):
                a = math.radians(9 + i * 17); w = (.070, .064, .062, .060, .056)[i]; cf, cr = .60 + .35 * math.cos(a), s * .31 * math.sin(a)
                bu, bl = (2.15 if i == 2 else 1.55), (1.9 if i == 2 else 1.25)
                e((cf, -.665 - .035 * bu, cr), (.045, .070 * bu, w), GT, TEETH); e((cf + df - .02, -.835 + dy + .035 * bl, cr), (.045, .065 * bl, w), GT, TEETH)
        for s in (-1, 1): c((1.015, -.585, 0), (.98, -.60, s * .16), .062, .060, GS, LIP, k=.04); c((.98, -.60, s * .16), (.72, -.74 + dy * .3, s * .38), .060, .045, GS, LIP, k=.04)
        for s in (-1, 1): c((.965 + df, -.885 + dy, 0), (.93 + df, -.88 + dy, s * .16), .060, .058, GS, LIP, k=.04); c((.93 + df, -.88 + dy, s * .16), (.72, -.76 + dy * .5, s * .38), .058, .045, GS, LIP, k=.04)

    def _beard(self):
        e, c = self._e, self._c; df, dy = self.jd; g = GBE
        for s in (-1, 1):                                                                                                    # moustache: two heavy wings
            c((1.055, -.530, s * .05), (.985, -.565, s * .26), .065, .085, g, BEARD, k=.04); c((.985, -.575, s * .26), (.70, -.80 + dy * .3, s * .53), .095, .085, g, BEARD, k=.04)
            c((.70, -.80 + dy * .3, s * .53), (.62, -1.20 + dy * .6, s * .56), .085, .05, g, BEARD, k=.04)
            c((.12, -.66, s * .60), (.30, -.92 + dy, s * .58), .16, .25, g, BEARD, k=.10)                                                 # whiskers
            c((.30, -.95 + dy, s * .54), (.80 + df, -1.18 + dy, s * .26), .24, .22, g, BEARD, k=.12)
        for q, rad, k in (((.88 + df, -1.30 + dy, 0), (.30, .30, .38), .10), ((.74 + df, -1.85 + dy, 0), (.38, .62, .44), .18), ((.28, -1.55 + dy, 0), (.55, .60, .62), .18)):
            self.T.ellip(self.hang(q), self.Rh, rad, g, BEARD, k)

    def _helm(self):
        T, W = self.T, self.W; tl = E.rz(-7.)                                                # the helm sits low over the brow, a little tipped forward
        R = self.R @ tl; up = R[:, 1]; c = W((-.08, .26, 0)); self.hR, self.hc = R, c; P = lambda f, u, r=0.: c + R @ np.array([f, u, r])
        T.ellip(P(0, -.02), R, (1.14, 1.16, .93), GH, HELM); T.plane(P(0, .0), -up, GH, P(0, .5), 1.6)
        T.ring(P(.02, .055), R, 1.175, .81, .105, .035, GB, BROWB, slope=-.10)                      # brow band
        T.path(np.array([P(1.16 * math.cos(a), .02 + 1.17 * math.sin(a)) for a in np.linspace(.10, math.pi - .1, 11)]), np.full(11, .062), GB, CREST)       # crest strap over the crown
        T.cone(P(0, 1.08), P(-.02, 1.30), .17, .07, GB, CREST, k=.05)
        for a in np.arange(8, 180, 23): T.ellip(P(1.20 * math.cos(math.radians(a)), .06, .985 * math.sin(math.radians(a))), R, (.052, .052, .052), GR, RIV)
        for a in np.arange(20, 170, 17): T.ellip(P(1.22 * math.cos(math.radians(a)), .02 + 1.23 * math.sin(math.radians(a)), .0), R, (.042, .042, .042), GR, RIV)
        for s in (-1, 1):                                                                # a frowning brow guard and a cheek plate hinged on the band
            T.cone(P(1.17, -.075, 0.), P(1.02, .0, s * .48), .080, .070, GB, BROWB, k=.03)
            Rc = self.R @ E.rx(4. * s) @ E.rz(8.)
            T.slab(W((.10, -.40, s * .74)), Rc, .13, .27, .36, .030, .035, GC, CHEEK)
            for q in ((.02, -.22), (.26, -.20), (.12, -.66)): T.ellip(W((q[0], q[1], s * .81)), Rc, (.045, .045, .04), GR, RIV)

    def _horns(self):
        """ox horns: out of the temples, forward and up; ringed at the root"""
        T = self.T; c, R = self.hc, self.hR; P = lambda f, u, r=0.: c + R @ np.array([f, u, r]); self.horn = []
        from motor.karakter import cr3
        for s in (-1, 1):
            K = np.array([P(.02, .48, s * .72), P(.12, .52, s * 1.12), P(.46, .56, s * 1.40), P(.86, .74, s * 1.40), P(1.08, 1.14, s * 1.24)]); K = K if s > 0 else np.vstack([K[:3], P(.74, .62, s * 1.38), P(.88, .86, s * 1.27)]); Q = cr3(K, 7); t = np.linspace(0, 1, len(Q))
            rr = .255 * (1 - t) ** .72 + .012; T.path(Q, rr, GN, HORN, k=.03); self.horn.append((Q, rr))
            for i in (7, 10, 13, 16):
                ax = unit(Q[i + 1] - Q[i - 1]); T.ring(Q[i], E.axes(y=ax, z=self.r + .01), rr[i] * .985, 1., .012, .018, GN, HORN, rr=.012, k=.03)
            ax = unit(Q[1] - Q[0]); T.cone(Q[0] - ax * .10, Q[0] + ax * .10, .36, .315, GB, BROWB)            # riveted socket
            sd = unit(np.cross(ax, self.u)); up = np.cross(sd, ax)
            for a in np.arange(15, 375, 60): d = up * math.sin(math.radians(a)) + sd * math.cos(math.radians(a)); T.ellip(Q[0] + ax * .155 + d * .345, self.R, (.04, .04, .04), GR, RIV)


def trace_bas(b, S=1., clip=None): return SD.trace(b.A, b.ext, cam(S), clip)


def tex(b):
    """painter's texture for the head: worn iron on the dome and the cheek plate"""
    from kr import kral_ciz as KZ
    def f(g, col, F):
        q = (g.P - b.o) @ b.R; KZ.wear(g, col, F, [HELM], q[..., 0], q[..., 1] + .4 * q[..., 2]); s_ = (g.P - b.W((.10, -.40, .74))) @ b.R
        KZ.wear(g, col, F, [CHEEK], q[..., 0] * 1.3, q[..., 1] * 1.3, np.minimum(.44 - np.abs(s_[..., 1]), 9.))
    return f
