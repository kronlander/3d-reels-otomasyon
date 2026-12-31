"""k14  "Bir baskında gözün dönüyor."  The raid.  Inside the burning temple, an extreme close-up of Kratos (living tan, red tattoo,
goatee), the fire behind him thrown out of focus.  He breathes hard in a glare; his own blades swing past behind him on their burning
chains ('baskında').  On 'gözün' his eyes turn: the irises go blood-red and start to glow, the whites flush, and a red wash creeps in
from the edges of the frame; on 'dönüyor' he roars and a burning chain whips across the lens in front of his face.  Slow eased push
into the eyes, no shake."""
import math
import numpy as np, cv2
from motor import W, H, hizli
from motor.paint import rgb, f32, smooth, grid
from motor.comp import blur, ease
from motor.fx_core import put, noise, FX
from motor.fx_fire import embers
from motor.fx_air import ash
from motor.karakter import rim
from kr.zaman import LEN, at
from kr import baskin_set as S, baskin_fig as BF, baskin_kit as K
from kr import kratos as KR

PW, PH = 2112, 1272
C0 = (1056., 636.)
EYES = (1110., 510.)                 # between his eyes (plate px, reference framing)
SK = 390.
LK = dict(base_palette='fire', key=(-.55, -.42, .72), t0=.22, t1=.62, rim='#ffd890', rim2='#ff5a1a', cool='#3a2246', cool_amt=.5,
          gain=(1.30, 1.10, .92))


def _plate():
    cam = S.Cam3((0.6, -1.2, 1.55), .05, math.radians(4.), 900., PW / 2, PH / 2)
    return S.int_plate(cam, PW, PH, seed=14, beam_at=((-3.6, 5.6), (.6, 8.2)))


class Shot:
    id = 'k14'; n = LEN['k14']; finish = dict(bloom=.36, vig=.30, grain=.014, soft=.10)

    def setup(self):
        P = {}
        def get(k):
            if not P: P.update(_plate())
            return P[k]
        self.back = K.cached('k14_back', lambda: get('back')); self.front = K.cached('k14_front', lambda: get('front'))
        self.fires = K.cached_pk('k14_fires', lambda: get('fires'))
        self.w = dict(bir=at('k14', 11, 'Bir'), bas=at('k14', 11, 'baskında'), goz=at('k14', 11, 'gözün'), don=at('k14', 11, 'dönüyor'),
                      end=at('k14', 11, 'dönüyor', 'end'))
        self.X, self.Y = grid()
        r = np.hypot((self.X - W / 2) / (W / 2), (self.Y - H / 2) / (H / 2)); self.edge = np.clip((r - .45) / .75, 0, 1) ** 1.4
        # the swings: (f0, f1, path in screen px of the reference framing, width, behind him?)
        t = np.linspace(0, 1, 60)
        A = np.c_[1900 - 1500 * t, 120 + 260 * np.sin(t * math.pi) * -1 + 300 * t]                         # behind, high, right -> left
        B = np.c_[-150 + 2300 * t, 1180 - 900 * t - 260 * np.sin(t * math.pi)]                              # in front: low left -> up right
        Cc = np.c_[60 + 1700 * t, 820 - 520 * t + 160 * np.sin(t * math.pi * 1.3)]                          # behind again, lower
        self.swings = [(self.w['bas'] - 2, self.w['bas'] + 5, A, 22., True), (self.w['don'] - 1, self.w['don'] + 6, B, 64., False),
                       (self.w['end'] - 4, self.w['end'] + 2, Cc, 26., True)]

    def cam(self, f):
        u = float(ease(f / (self.n - 1.)))
        return (C0[0] + 10. - 26. * u + .9 * math.sin(f * .17), C0[1] + 6. - 30. * u + .7 * math.sin(f * .13 + 1.), 1. + .11 * u)

    def red(self, f): return float(ease((f - self.w['goz'] + 1) / 6.))

    def pose(self, f):
        w = self.w; e = lambda a, b: float(ease((f - a) / max(1., b - a)))
        ex = KR.ex('glare', 'rage', .45 * e(w['bas'], w['bas'] + 6) + .55 * e(w['don'] - 3, w['don'] + 3))
        br = math.sin(f * .55) * (1 - .6 * e(w['don'] - 3, w['don'] + 3))                                   # hard breathing
        return dict(expr=ex, yaw=-.34 + .06 * e(0, self.n), pitch=-.06 + .012 * br - .05 * e(w['don'] - 3, w['don'] + 4),
                    roll=.03 - .03 * e(w['goz'], w['don']), breath=.5 + .4 * br, look=(.02, -.02 * e(w['goz'], w['goz'] + 4)))

    def frame(self, f):
        t = f / 24.; cur = self.cam(f); ref = (C0[0], C0[1], 1.)
        vB, vK = K.depth_view(ref, cur, .35, .3), K.depth_view(ref, cur, 1.)
        fk = 1 + .08 * noise(t * 4.2, 3., 0, 5) + .06 * noise(t * 11, 1., 0, 6)
        img = vB.plate(self.back)
        Lr, lr = K.set_fires(f, self.fires, vB, kinds=('wall', 'roof', 'statue'), lw=1.2); img = put(img, FX(Lr, lr * fk))
        Lf = vB.plate(self.front); img = hizli.ustune(img, Lf)
        Lb, lb = K.set_fires(f, self.fires, vB, kinds=('beam',), lw=1.1); img = put(img, FX(Lb, lb * fk))
        img = put(img, embers(f, 70, 14, box=(0, 0, 1920, 1080), wind=(30., -140.), pal=K.FP, near=.0, size=1., life=2.4))
        img = blur(img, 9.); img = img * 1.12 + blur(np.clip(img - .45, 0, 1), 40.) * .8            # out-of-focus fire blooms
        light = np.zeros_like(img)
        for f0, f1, P, wd, behind in self.swings:                                                         # the swings behind him
            if not behind: continue
            La, la = K.fire_arc(f, f0, f1, vK.pt(P), wd * vK.z, seed=int(f0))
            if La is not None: img = put(img, FX(blur(La, 3.), la * .6)); light += la
        img = self.kratos(img, f, vK, fk, light)
        for f0, f1, P, wd, behind in self.swings:                                                         # the one in front of his face
            if behind: continue
            La, la = K.fire_arc(f, f0, f1, vK.pt(P), wd * vK.z, seed=int(f0))
            if La is not None: img = put(img, FX(blur(La, 5.), la))
        img = put(img, ash(f, 26, 41, wind=(30., -40.), size=(4, 12), glow=.4, near=4))
        rd = self.red(f); surge = float(np.exp(-((f - self.w['don'] - 1) / 3.5) ** 2))
        if rd > 0:                                                                                         # the red creeps in from the edges
            m = (self.edge * (.55 * rd + .35 * surge) + .10 * rd)[..., None]
            img = img * (1 - m) + img * rgb('#ff2a14') * 1.15 * m
        return img

    def kratos(self, img, f, v, fk, light):
        p = self.pose(f); cx, cy = v.pt(EYES); s = SK * v.z; rd = self.red(f)
        with BF.red_eyes(rd):
            d = BF.figure(cx, cy, s, yaw=p['yaw'], pitch=p['pitch'], roll=p['roll'], f=f, skin=0., tat=1., beard='goatee', expr=p['expr'],
                          look=p['look'], light=LK, seed=9, skirt=False, breath=p['breath'], sweat=.25, grit=.7, lw=1.05)
        F = BF.flat(d); k = d['k']
        F = rim(F, -12 * k, 5 * k, '#ff6a1e', .55 * fk, 6 * k)
        F[..., :3] = F[..., :3] + light * .35 * F[..., 3:4] * np.clip(F[..., :3], 0, 1)                    # the swings light his face
        img = hizli.ustune(img, F)
        if rd > 0:                                                                                         # the eyes glow
            X, Y = self.X, self.Y
            for e in ('eyeL', 'eyeR'):
                ex, ey = d['pts'][e]; r1, r2 = .07 * s, .26 * s
                g = np.exp(-((X - ex) ** 2 + (Y - ey) ** 2) / (2 * r1 * r1)) * .8 + np.exp(-((X - ex) ** 2 + ((Y - ey) * 2.2) ** 2) / (2 * r2 * r2)) * .25
                img = img + (g * rd)[..., None] * rgb('#ff3a1a')
        return img
