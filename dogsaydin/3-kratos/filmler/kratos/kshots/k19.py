"""k19  "Sonra babanı: Zeus'u."  Close on Zeus in the storm of the hook's k4 (its sky, defocused): old and powerful, long white hair and
beard, white robe with a gold clasp, lightning crawling over his head, beard and shoulders, his eyes burning white-gold.  Kratos is a
dark, out-of-focus shape in the foreground (the back of his bald head with the red band, a heavy shoulder).  On "Zeus'u" the arcs
are pulled into his eyes, one last flash, and the light goes out: the lightning is gone, his eyes are only eyes, his face goes
slack and sinks, the storm behind falls quiet and dark.  Very slow push.  No gore."""
import math
import numpy as np, cv2
from motor import W, H
from motor.paint import rgb, f32, smooth, grid
from motor.ink import Cel, spl
from motor.comp import blur, ease, bokeh
from motor.kit import outline
from motor.karakter import rim
from motor.fx_core import put, FX, h1, glow_poly
from kr.zaman import LEN, at
from kr.set_kit import cached, over
from kr import kratos as KR
from kr import tanri_kit as TK, tanri_zeus as ZE
from kr import oly_plates as PL, oly_kratos as OK

STORM = dict(key=(-.58, .60, .55), t0=.10, t1=.64, base='#e8e6f4', shade='#5e5e88', deep='#2a2a46', gain=(1.14, 1.18, 1.30), rim='#f2f8ff', rim2='#9fc3ff',
             cool='#6a5a96', cool_amt=.5, rim_amt=1.1, line='#0f1020', spec='#f4f8ff')
QUIET = dict(key=(-.58, .60, .55), t0=.16, t1=.80, base='#a8a6c4', shade='#4a4a70', deep='#1e1e36', gain=(1.04, 1.06, 1.14), rim='#b8c2e8', rim2='#6a7ab0',
             cool='#3a3a66', cool_amt=.4, rim_amt=.6, line='#0f1020', spec='#c8d0f0')
ZX, ZY, ZS = 1100., 372., 238.                              # Zeus between the eyes (world px), px per unit


def sky_plate():
    """the k4 storm sky, recentred for a close-up and defocused"""
    sk, m = PL.sky()
    img = cv2.resize(sk, None, fx=1.15, fy=1.15, interpolation=cv2.INTER_LINEAR); mm = cv2.resize(m, None, fx=1.15, fy=1.15, interpolation=cv2.INTER_LINEAR)
    h, w = img.shape[:2]; y0 = int(h * .05); x0 = (w - (W + 120)) // 2
    img = img[y0:y0 + H + 120, x0:x0 + W + 120]; mm = mm[y0:y0 + H + 120, x0:x0 + W + 120]
    img = bokeh(img, 7., 1.); mm = cv2.GaussianBlur(mm, (0, 0), 6)
    return np.dstack([img, mm]).astype(f32)


class Shot:
    id = 'k19'; n = LEN['k19']; finish = dict(bloom=.32, bloom_thr=.74, vig=.22, grain=.013, soft=.12, grade=('#1d1830', (1.0, .98, 1.04), '#f2eaff', .10))

    def setup(self):
        self.sky = cached('k19_sky', sky_plate)
        self.Z = at('k19', 13, "Zeus")                                      # the light goes out on his name
        self.x, self.y = grid()

    # ---------------------------------------------------------------- timing
    def quiet(self, f): return TK.ramp_t(f, self.Z + 1, self.Z + 9)
    def collapse(self, f): return TK.ramp_t(f, self.Z - 3, self.Z + 1)

    def flicks(self):
        Z = self.Z
        return [(1, 300, 160, 520, .55), (6, 1500, 120, 600, .7), (11, 700, 90, 520, .45), (15, 1700, 220, 560, .8), (19, 420, 140, 500, .5),
                (23, 1350, 90, 640, .75)] + ([(28, 520, 180, 540, .55)] if Z > 31 else []) + [(Z - 1, 1100, 120, 900, 1.2), (Z, 1100, 120, 900, .8)]

    def flash(self, f):
        a = 0.
        for f0, x, y, r, amp in self.flicks():
            d = f - f0
            if 0 <= d < 3: a = max(a, amp * (1, .42, .14)[d])
        return a

    def cams(self, f):
        u = f / (self.n - 1.); p = .4 * u + .6 * float(ease(u)); z = 1 + .045 * p
        dx = 26 * p; dy = -8 * p
        br = (.9 * math.sin(f * .17), .6 * math.sin(f * .13 + 2.))
        def cam(k): return TK.TCam(1 + (z - 1) * k, 960 + dx * k + br[0] * k, 540 + dy * k + br[1] * k)
        return {k: cam(v) for k, v in dict(sky=.3, zeus=1.0, fg=1.35).items()}

    # ---------------------------------------------------------------- Zeus
    def pose(self, f):
        q = self.quiet(f); cl = self.collapse(f); Z = self.Z
        tr = (h1(3, f // 2) - .5) * .010 * (1 - q)
        e0 = KR.ex({'glare': .55, 'pain': .2, 'rage': .25}); e0['mo'] = .16; e0['teeth'] = 1.; e0['snarl'] = .7
        e1 = KR.ex({'calm': .6, 'grief': .4}); e1['lid'] = .30; e1['mo'] = .10
        e = KR.ex(e0, e1, q)
        if 0 < cl < 1: e['lid'] = min(1., e['lid'] + .25 * cl); e['fore'] = e['fore'] + .3 * cl
        return dict(yaw=-.30 + .06 * q + tr, pitch=-.05 - .16 * q, roll=.03 + .06 * q, expr=e, blink=.35 * q, body_pose=(-.16, -.04 - .05 * q, .02 + .03 * q))

    def zeus(self, f, cam, fl):
        p = self.pose(f); cx, cy = cam.spt((ZX, ZY)); s = ZS * cam.z; q = self.quiet(f)
        L = TK.lmix(STORM, QUIET, q)
        if fl > 0 and q < 1:                                                 # lightning flashes brighten the key
            L['gain'] = tuple(np.asarray(L['gain']) * (1 + .12 * fl)); L['rim_amt'] = L['rim_amt'] * (1 + .5 * fl)
        with ZE.white():
            d = KR.draw(cx, cy, s, p['yaw'], p['pitch'], p['roll'], f=f, era='norse', skin=.35, tat=0., beard='full', grey=1., expr=p['expr'], blink=p['blink'],
                        light=L, body='bust', scar=False, seed=9, body_pose=p['body_pose'], mantle=False, age=1., grit=.3)
        mane, cap, self.hp, self.locks, fr = ZE.hair(d, s, p['yaw'], f, seed=4, wind=1. - .8 * q)
        ch = ZE.chest(d, s, p['yaw'], p['pitch'], p['roll'], p['body_pose'], L, seed=7)
        rb = ZE.robe(d, s, p['yaw'], p['pitch'], p['roll'], p['body_pose'], L, seed=6)
        lay = dict(zip(d['names'], d['layers']))
        k = s / 230.
        mane = rim(mane, 14 * k, 10 * k, '#f2f8ff', .8 * (1 - .5 * q), .8)
        order = [mane, lay.get('back'), lay['body'], ch, rb, lay['head'], cap, lay.get('beard'), fr]
        return [L_ for L_ in order if L_ is not None], d, p

    # ---------------------------------------------------------------- Kratos in the foreground
    def kratos_fg(self, f, cam, fl):
        """Kratos from behind in the foreground (the hook's k4 back view, kr/oly_kratos): the back of his ash skull with the red band,
        the ear, the trap and shoulder, looking up at Zeus; in shadow and defocused"""
        S = 190 * cam.z; c = cam.spt((215, 830))
        X = lambda P: (np.asarray(P, float) * S + c) * .5                     # drawn at half size (it is defocused anyway)
        lay, li = OK.draw(f, X, S * .5, flash=.5 * fl * (1 - self.quiet(f)), look=.75, pitch=-.08)
        L = cv2.resize(np.ascontiguousarray(lay[:H // 2, :W // 2]), (W, H), interpolation=cv2.INTER_LINEAR)
        L[..., :3] *= .62 - .22 * self.quiet(f)
        return bokeh(L, 9., 1.4)

    # ---------------------------------------------------------------- frame
    def frame(self, f):
        f = int(f); C = self.cams(f); q = self.quiet(f); cl = self.collapse(f); Z = self.Z; X, Y = self.x, self.y
        fl = self.flash(f) * (1 - q)
        sk = C['sky'].plate(self.sky, 60, 60); img = sk[..., :3] * (1 - .45 * q); cov = sk[..., 3]
        acc = np.zeros((H, W), f32)
        for f0, x, y, r, amp in self.flicks():
            d_ = f - f0
            if not 0 <= d_ < 3: continue
            c = C['sky'].spt((x, y)); acc += np.exp(-(((X - c[0]) / r) ** 2 + ((Y - c[1]) / (r * .6)) ** 2) * 2.2) * amp * (1, .42, .14)[d_]
        img = img + (acc * (.25 + .9 * cov))[..., None] * rgb('#cfdcff') * .55
        img = img * (1 - .3 * q) + q * .3 * (img.mean(-1, keepdims=True) * rgb('#9a96c0') * 1.1)      # the storm falls quiet: darker, greyer
        lays, d, p = self.zeus(f, C['zeus'], fl)
        for L in lays: img = over(img, L)
        s = ZS * C['zeus'].z
        # lightning crawling over him; pulled into the eyes on his name, then gone
        light = np.zeros((H, W, 3), f32)
        if f <= Z + 1:
            for fxb in ZE.crawl(f, d, s, amt=1. + .5 * fl, seed=5, collapse=cl if cl > 0 else None, hair_pts=self.hp, locks=self.locks):
                img = put(img, fxb)
        # the eyes: white-gold fire, a last flare, then out
        e = 1. if f < Z - 2 else (1. + 2.2 * math.sin(math.pi * np.clip((f - (Z - 2)) / 4., 0, 1)) if f < Z + 2 else max(0., 1. - (f - (Z + 2)) / 5.) * 1.2)
        e *= 1 - q * .999
        if e > 0.01:
            for ep in (d['pts']['eyeL'], d['pts']['eyeR']):                 # (in a box round the eye: the glow is small)
                R = int(.8 * s); x0, x1 = max(0, int(ep[0]) - R), min(W, int(ep[0]) + R); y0, y1 = max(0, int(ep[1]) - R), min(H, int(ep[1]) + R)
                if x1 <= x0 or y1 <= y0: continue
                Xs, Ys = X[y0:y1, x0:x1] - ep[0], Y[y0:y1, x0:x1] - ep[1]
                g0 = np.exp(-((Xs ** 2 + (Ys * 1.5) ** 2) / (2 * (.030 * s) ** 2)))
                g1 = np.exp(-((Xs ** 2 + (Ys * 1.8) ** 2) / (2 * (.075 * s) ** 2)))
                g2 = np.exp(-((Xs ** 2 + Ys ** 2) / (2 * (.22 * s) ** 2)))
                light[y0:y1, x0:x1] += (g0 * 1.5 + g1 * .35)[..., None] * rgb('#fff4d0') * e + (g2 * .10 * e)[..., None] * rgb('#a8bcff')
        if Z - 1 <= f <= Z: light += (np.exp(-(((X - d['pts']['eyeL'][0]) ** 2 + (Y - d['pts']['eyeL'][1]) ** 2) / (2 * (.7 * s) ** 2))) * (.22 if f == Z else .12))[..., None] * rgb('#e8f0ff')
        img = img + light
        img = over(img, self.kratos_fg(f, C['fg'], fl))
        if f == Z: img = img * .85 + rgb('#eef4ff') * .15                    # the last flash
        return np.clip(img, 0, 4.).astype(f32)
