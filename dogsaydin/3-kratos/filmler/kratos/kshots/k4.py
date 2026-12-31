"""k4 "Sonra tanrilari tek tek oldururdun."  Olympus summit at storm dusk: three colossal marble gods on the peaks break and fall one by
one (trident god on 'tanrilari', helm god on the first 'tek', the giant centre god on 'oldururdun' with a lightning burst); Kratos from
behind, large in the lower-left foreground (low camera looking up), rim-lit by the lightning, blades glowing.  Haze between the layers
(far centre peak paler than the side peaks), slow eased push + rise with parallax by layer, shake only on the impacts."""
import math
import numpy as np, cv2
from motor import W, H, hizli
from motor.paint import rgb, f32, smooth
from motor.ink import Cel, spl
from motor.comp import ease
from motor.kit import shake
from motor.fx_core import put, FX, h1, glow_poly
from motor.fx_break import debris, smoke_burst, dust_skirt, puffs, billow
from motor.fx_air import mist
from motor import bolt as BO
from kr.zaman import LEN, LINE, START, FPS, at
from kr import oly_plates as PL, oly_statue as ST, oly_kratos as KR

W3 = LINE[3]['words']
B1 = at('k4', 3, 'tanr')                                   # trident god breaks
B2 = int(round(W3[2]['start'] * FPS)) - START['k4']        # first 'tek': helm god breaks
B2b = int(round(W3[3]['start'] * FPS)) - START['k4']       # second 'tek': a flicker, the helm god's pieces land
B3 = at('k4', 3, 'öldür')                                  # the bolt: Zeus splits
END = int(round(LINE[3]['end'] * FPS)) - START['k4']

MARBLE = dict(lit='#e4e0ec', mid='#a099b4', dark='#565070', ink='#17131f')
DUSTC = dict(lit='#b6b0cc', mid='#7d779a', dark='#4b4567', ink='#2a2540')     # cool marble dust under the storm
DEPTH = dict(sky=.30, far=.60, mid=.85, sea=.95, fg=1.5)
KX, KY, KS = 400., 455., 84.                               # Kratos head centre (world px), px per unit
LAYER = ('mid', 'mid', 'far')                              # trident, helm, bolt


def flicks():
    """(frame, world x, y, radius, amp) in-cloud lightning"""
    return [(2, 380, 220, 520, .45), (B1 - 1, 820, 170, 620, .9), (B1, 820, 170, 620, .5), (B1 + 7, 1760, 260, 480, .35), (B2 - 1, 1680, 150, 640, .9), (B2, 1680, 150, 640, .5),
            (B2b, 1420, 210, 520, .6), (B3 - 1, 1250, 110, 700, .55), (B3, 1250, 80, 950, 1.6), (B3 + 1, 1250, 80, 900, 1.0), (B3 + 2, 1250, 80, 800, .45), (B3 + 5, 700, 150, 600, .45),
            (B3 + 13, 1760, 220, 520, .35), (B3 + 18, 300, 230, 520, .3)]


def flick_amp(f, F=None):
    a = 0.
    for f0, x, y, r, amp in (F or flicks()):
        d = f - f0
        if 0 <= d < 3: a = max(a, amp * (1, .42, .14)[d])
    return a


class Shot:
    id = 'k4'; n = LEN['k4']; finish = dict(bloom=.28, vig=.18, grade=('#1d1830', (1.0, .98, 1.04), '#f2eaff', .12), soft=.10)

    def setup(self):
        self.sky, self.skym = PL.sky(); m = PL.mountains(); self.mfar, self.mmid = m['far'], m['mid']; self.sea = PL.sea()
        self.st = [ST.Statue('trident', 760, 712, 44, 1, haze=.06), ST.Statue('helm', 1700, 748, 46, 2, haze=.06), ST.Statue('bolt', 1230, 782, 60, 3, haze=.15)]
        for s in self.st: s.setup()
        self.F = flicks()
        x, y = np.mgrid[0:H, 0:W].astype(f32)[::-1]; self.gx, self.gy = x, y

    # ---------------------------------------------------------------- camera
    def cam(self, f):
        u = f / (self.n - 1.); p = .45 * u + .55 * float(ease(u))
        Z = 1 + .065 * p; rise = 30 * p; drift = -14 * p
        sh = np.zeros(2)
        for t0, amp, dec, sd in ((B1, 8., 2.6, 1), (B2, 8., 2.6, 2), (B2b, 3., 2., 3), (B3, 20., 3.2, 4), (B3 + 8, 5., 2.4, 5)):
            if f >= t0: sh += shake(f, amp, sd, dec, t0)
        M = {}
        for k, m in DEPTH.items():
            z = 1 + (Z - 1) * m; cx, cy = 960 + drift * m, 540 - rise * m
            M[k] = np.float32([[z, 0, 960 - cx * z + sh[0]], [0, z, 540 - cy * z + sh[1]]])
        return M

    @staticmethod
    def tp(M, P):
        P = np.asarray(P, float); return P @ M[:, :2].T + M[:, 2]

    def plate(self, img, M, L):
        Mp = M.copy(); Mp[:, 2] += M[:, :2] @ np.array([PL.OX, PL.OY], np.float32)
        o = cv2.warpAffine(L, Mp, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101 if img is None else cv2.BORDER_CONSTANT)
        if img is None: return o
        return hizli.ustune(img, o)

    # ---------------------------------------------------------------- the gods
    def statue_state(self, i, f):
        """(crack progress, motions, inner, flash, shudder) of statue i at f"""
        s = self.st[i]; fl = 0.
        for f0, x, y, r, amp in self.F:                                   # each flash lights the god nearest to it
            d = f - f0
            if 0 <= d < 3: fl = max(fl, amp * (1, .45, .15)[d] * math.exp(-((s.x - x) / 650.) ** 2))
        if i == 0:
            p = float(np.clip((f - (B1 - 5)) / 5., 0, 1)); tau = (f - B1) / 24.
            mo, inn = ST.topple(s, tau, -1, alpha=4.2, g=900., seed=11) if tau >= 0 else (None, None)
        elif i == 1:
            p = float(np.clip((f - (B2 - 4)) / 4., 0, 1)); tau = (f - B2) / 24.
            mo, inn = ST.topple(s, tau, 1, alpha=4.4, g=900., seed=12) if tau >= 0 else (None, None)
        else:
            p = 0. if f < B3 else float(np.clip((f - B3 + 1) / 2., 0, 1)); tau = (f - B3 - 1) / 24.
            org = np.array([s.bx - .5 * s.S, s.by - 8.6 * s.S])
            mo, inn = ST.burst(s, tau, org, speed=330., g=1700., seed=13, up=0.) if tau >= 0 else (None, None)
            if B3 <= f <= B3 + 2: fl = 1.
        sh = (0., 0.)
        if mo is None and p > 0: sh = ((h1(i, f, 1) - .5) * 2.4 * p, (h1(i, f, 2) - .5) * 1.2 * p)
        return p, mo, inn, min(1., fl), sh

    FALL = ((B1, B1 + 11, -1), (B2, B2 + 11, 1), (B3 + 1, B3 + 9, 0))

    def debris_fx(self, f, M, idx):
        """marble chunks (lit / shadow faces) with speed trails out of the breaks"""
        C = Cel(); z = float(M[0, 0]); hit = False
        for i in idx:
            b, land, side = self.FALL[i]; s = self.st[i]; t = f - b
            if t < 0: continue
            hit = True; mid = self.tp(M, [(s.bx, s.by - 4.6 * s.S)])[0]; S = s.S * z; big = 1.3 if i == 2 else 1.
            debris(C, t, (mid[0], mid[1]), n=int(26 * big), seed=40 + i, speed=(140 * z * big, 600 * z * big), ang=(-math.pi * .95, -math.pi * .05) if side == 0 else ((-math.pi, -.6) if side < 0 else (-math.pi + .6, 0.)),
                   size=(3 * z, 18 * z * big), grav=1000 * z, pal=MARBLE, spread=(S * 1.2, S * 2.4), lw=1.8, streak='#c9c4dc', light=(.5, -.75, .45))
        return C.layer() if hit else None

    def dust_fx(self, f, M, idx, fl):
        """grey-violet marble dust: big billows rolling out and up, shaded like drawn puffs but with no ink and soft lost edges"""
        z = float(M[0, 0]); items = []
        for i in idx:
            b, land, side = self.FALL[i]; s = self.st[i]; S = s.S * z; big = 1.3 if i == 2 else 1.
            mid = self.tp(M, [(s.bx - side * .4 * s.S, s.by - 4.2 * s.S)])[0]; base = self.tp(M, [(s.x + side * s.S, s.y - 1.0 * s.S)])[0]
            if f >= b: items.append((f - b, mid, S * 1.0 * big, 60 + i, 3, (-math.pi * 1.05, .05), 180 * z, 1.3, .5, 2.6))
            if f >= land: items.append((f - land, base, S * (2.3 if i < 2 else 2.9), 80 + i, 6 if i < 2 else 8, (-math.pi * 1.08, .08), 560 * z * big, 2.4, .95, 2.0))
        if not items: return None
        pal = dict(DUSTC)
        if fl > 0: pal['lit'] = rgb(DUSTC['lit']) * (1 - min(1., fl) * .7) + rgb('#f6f8ff') * min(1., fl) * .7; pal['mid'] = rgb(DUSTC['mid']) * (1 - fl * .3) + rgb('#c9c8ea') * min(1., fl) * .3
        C = Cel(W // 2, H // 2, ss=1)
        for t, c, size, sd, n, ang, speed, life, rise, drag in items:
            tq = (int(t) // 2 * 2) / 24.
            for j in range(n):
                a = ang[0] + (ang[1] - ang[0]) * (j + .5 + .6 * (h1(sd, j, 1) - .5)) / n; zz = h1(sd, j, 2); d = speed * (.35 + .8 * h1(sd, j, 3)) * (1 - math.exp(-drag * tq)) / drag
                x = c[0] + math.cos(a) * d; y = c[1] + math.sin(a) * d * .45
                L = billow(tq, x * .5, y * .5, size * .5 * (.55 + .7 * zz), sd * 7 + j, 6, rise, 1., life * (.7 + .5 * h1(sd, j, 4)), 1.0, 0., 2)
                puffs(C, L, pal, (.40, -.92), 1., sd * 7 + j, ink=False, curls=False, lit=.9)
        L = cv2.resize(C.rgba(), (W, H), interpolation=cv2.INTER_LINEAR)
        return cv2.GaussianBlur(L, (0, 0), 2.2)

    # ---------------------------------------------------------------- lightning
    def bolts(self, f, M):
        """distant thin bolts in the sky, and the strike on Zeus"""
        out, strike = [], []
        for f0, p0, p1, w, sd in ((2, (420, -40), (340, 300), 5., 1), (B1 - 1, (930, -40), (880, 270), 7., 2), (B2 - 1, (1560, -40), (1830, 330), 7., 3), (B2b, (1460, -40), (1390, 260), 5., 4),
                                   (B3 + 13, (1800, -40), (1880, 300), 4., 5)):
            if 0 <= f - f0 < 3:
                fx = BO.storm(f, self.tp(M, [p0])[0], self.tp(M, [p1])[0], w=w, seed=sd, t0=f0, life=3, kids=4, amt=.6, rim='#9fb2ff'); out.append(fx)
        z = self.st[2]; tip = self.tp(M, [(z.bx - 1.22 * z.S, z.by - 11.25 * z.S)])[0]; foot = self.tp(M, [(z.bx, z.by - .4 * z.S)])[0]
        if B3 <= f < B3 + 5:
            top = self.tp(M, [(1330, -90)])[0]
            strike.append(BO.storm(f, top, tip, w=22., seed=77, t0=B3, life=5, kids=7, jag=.12, n=8, amt=1.3, rim='#a9bcff', run=1))
            if f < B3 + 3: strike.append(BO.storm(f, tip, foot, w=15., seed=78, t0=B3, life=3, kids=5, jag=.10, n=9, amt=1.0, rim='#a9bcff', run=1))
        return [q for q in out if q is not None], [q for q in strike if q is not None]

    def sky_light(self, f, M):
        """cloud interiors lit from inside by the lightning (additive, masked by cloud coverage)"""
        acc = None
        for f0, x, y, r, amp in self.F:
            d = f - f0
            if not 0 <= d < 3: continue
            a = amp * (1, .42, .14)[d]; c = self.tp(M, [(x, y)])[0]; rr = r * float(M[0, 0])
            g = np.exp(-(((self.gx - c[0]) / rr) ** 2 + ((self.gy - c[1]) / (rr * .6)) ** 2) * 2.2).astype(f32) * a
            acc = g if acc is None else acc + g
        return acc

    # ---------------------------------------------------------------- frame
    def frame(self, f):
        f = int(f); M = self.cam(f); fl = flick_amp(f, self.F)
        Ms = M['sky']; Mp = Ms.copy(); Mp[:, 2] += Ms[:, :2] @ np.array([PL.OX, PL.OY], np.float32)
        img = cv2.warpAffine(self.sky, Mp, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
        g = self.sky_light(f, Ms)
        if g is not None:
            cm = cv2.warpAffine(self.skym, Mp, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
            img = img + (g * (.25 + .9 * cm))[..., None] * rgb('#cfdcff') * .55
        amb, strike = self.bolts(f, M['far'])
        for fx in amb: img = put(img, fx)
        st = [self.statue_state(i, f) for i in range(3)]
        # far: centre peak, the bolt god, his dust
        img = self.plate(img, M['far'], self.mfar)
        if fl > .05: img = img + (np.exp(-((self.gy - 800) / 260.) ** 2) * fl * .08)[..., None] * rgb('#cfd9ff')
        p, mo, inn, sf, sh = st[2]; self.st[2].draw(img, M['far'], p, sf, mo, sh, inn)
        for q in (self.dust_fx(f, M['far'], (2,), fl), self.debris_fx(f, M['far'], (2,))):
            if q is not None: img = put(img, q)
        for fx in strike: img = put(img, fx)
        # mid: the side peaks and their gods
        img = self.plate(img, M['mid'], self.mmid)
        for i in (0, 1):
            p, mo, inn, sf, sh = st[i]; self.st[i].draw(img, M['mid'], p, sf, mo, sh, inn)
        for q in (self.dust_fx(f, M['mid'], (0, 1), fl), self.debris_fx(f, M['mid'], (0, 1))):
            if q is not None: img = put(img, q)
        img = self.plate(img, M['sea'], self.sea)
        img = put(img, mist(f, seed=4, y0=900, y1=1080, col='#8f87ad', amt=.26, speed=60., bands=4, scale=420.))
        # Kratos
        Mf = M['fg']; X = lambda P: self.tp(Mf, np.asarray(P, float) * KS + [KX, KY]); s = KS * float(Mf[0, 0])
        kf = max(fl, 1. if B3 <= f <= B3 + 1 else 0.)
        lk, pt = self.look(f)
        lay, li = KR.draw(f, X, s, flash=kf, look=lk, pitch=pt)
        img = put(img, FX(lay, li))
        img = put(img, KR.crag(X, s))
        img = put(img, self.grit(f))
        if f == B3: return self.impact(f, M, strike, lay, X, s, st)
        if f == B3 + 1: img = img * .72 + rgb('#e6eeff') * .32
        return img.astype(f32)

    def impact(self, f, M, strike, lay, X, s, st):
        """the strike frame: paper-white field, every solid thing a flat black silhouette, the bolt black, his tattoo stays red"""
        def plate_a(Mx, L):
            Mp = Mx.copy(); Mp[:, 2] += Mx[:, :2] @ np.array([PL.OX, PL.OY], np.float32)
            return cv2.warpAffine(np.ascontiguousarray(L[..., 3]), Mp, (W, H), flags=cv2.INTER_LINEAR)
        sol = np.maximum(plate_a(M['far'], self.mfar), plate_a(M['mid'], self.mmid))
        for i in (0, 1, 2):
            p, mo, inn, sf, sh = st[i]; z0 = np.zeros((H, W, 3), f32); z1 = np.ones((H, W, 3), f32); Mi = M[LAYER[i]]
            self.st[i].draw(z0, Mi, p, sf, mo, sh, inn); self.st[i].draw(z1, Mi, p, sf, mo, sh, inn); sol = np.maximum(sol, 1 - (z1 - z0)[..., 0])
        for q in (lay, KR.crag(X, s)): sol = np.maximum(sol, q[..., 3])
        for fx in strike:
            if fx.rgba is not None: sol = np.maximum(sol, np.clip(fx.rgba[..., 3] * 1.6, 0, 1))
        sol = np.clip(sol, 0, 1)[..., None]
        img = rgb('#f2eff8') * (1 - sol) + rgb('#0e0c16') * sol
        red = ((lay[..., 0] > lay[..., 1] * 2.2) & (lay[..., 3] > .5)).astype(f32)
        red = cv2.GaussianBlur(red, (0, 0), .6)[..., None]
        img = img * (1 - red) + rgb('#c3161c') * red
        return img.astype(f32)

    @staticmethod
    def look(f):
        """(yaw offset, pitch) of his head: toward each god as it goes (on twos); negative yaw = face to screen right"""
        f = f // 2 * 2
        K = [(0, -.10, .10), (B1 + 1, -.10, .10), (B1 + 6, -.30, .12), (B2 - 1, -.32, .12), (B2 + 4, -.80, .10), (B3 - 1, -.72, .12), (B3 + 4, -.50, .20), (60, -.48, .20)]
        for (a, va, pa), (b, vb, pb) in zip(K, K[1:]):
            if a <= f < b: e = float(ease((f - a) / float(b - a))); return va + (vb - va) * e, pa + (pb - pa) * e
        return -.48, .2

    def grit(self, f):
        """wind: fine grit streaming across, a few near flecks"""
        C = Cel(); t = f / 24.
        for i in range(70):
            z = h1(7, i, 1); sp = 380 + 900 * z; x = (h1(7, i, 2) * (W + 400) - sp * t) % (W + 400) - 200; y = h1(7, i, 3) * H * .95 + 30 * math.sin(t * 2 + i)
            L = 6 + 30 * z; w = .8 + 2.2 * z ** 2
            C.fill(np.array([(x, y), (x + L, y - L * .12 + w), (x + L * 1.1, y - L * .1)]), '#d3cce0' if i % 3 else '#a99fb8', .25 + .45 * z)
        return C.layer()
