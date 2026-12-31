"""k17  "artık Sparta'nın Hayaletisin."  The Ghost of Sparta.  Night, the burning temple behind him thrown out of focus.
It opens close on his heavy fist, the chain wrapped round the forearm, gripping a Blade of Chaos; on 'artık' the blade ignites, fire
running from the guard to the tip, the edge going orange-hot.  He raises it to his shoulder while the camera tilts up and eases out
into a low, heroic medium close-up (by ~f20): ash-white face, red tattoo on the near side, goatee, amber eyes glowing, the burning
blade beside his face lighting him from below, ash and embers drifting.  Then a slow push to the end on 'Hayaletisin'."""
import math
import numpy as np, cv2
from motor import W, H, hizli
from motor.paint import rgb, f32, smooth, grid, fbm
from motor.ink import Cel
from motor.comp import blur, ease
from motor.fx_core import put, noise, FX
from motor.fx_fire import embers
from motor.fx_air import ash
from motor.karakter import rim
from kr.zaman import LEN, at
from kr import baskin_set as S, baskin_fig as BF, baskin_kit as K, set_smoke as SM

PW, PH = 2112, 1572
SW = 270.                                    # px per head unit of the figure at zoom 1 ("world" = these px, eyes at the origin)
Z1, Z2 = 1.11, 1.20                          # zoom at the end of the tilt (s = 300) and at the end of the push
EYE1, EYE2 = (1150., 410.), (1140., 418.)    # where the eyes sit on screen then (eye line at 38 %)
ARM0 = dict(el=(3.2, -5.0, .4), wr=(2.4, -3.3, 1.5))      # the fist lower, in front of the chest (opening close-up)
ARM1 = dict(el=(2.8, -4.2, .9), wr=(1.8, -1.85, 1.6))     # raised to the shoulder
BANG = .75                                   # blade swung out from the forearm (radians)
BG = (1150., 470.)                           # plate point behind the frame centre at the end of the tilt
LK = dict(base_palette='fire', key=(-.62, -.45, .62), base='#c6b0a8', shade='#6a4458', deep='#2a1420', gain=(1.42, 1.28, 1.12),
          rim='#ffe6b0', rim2='#ff6a1e', cool='#5a3a6e', cool_amt=.45, t0=.30, t1=.66)


def _plate():
    cam = S.Cam3((0., -2.5, .9), 0., math.radians(10.), 1000., PW / 2, 636.)
    return S.ext_plate(cam, PW, PH, place=(4., 12.), seed=17)


class Shot:
    id = 'k17'; n = LEN['k17']; finish = dict(bloom=.38, vig=.30, grain=.013, soft=.10, bloom_thr=.72)

    def setup(self):
        P = {}
        def get(k):
            if not P: P.update(_plate())
            return P[k]
        self.far = K.cached('k17_far', lambda: get('far')); self.back = K.cached('k17_back', lambda: get('back'))
        self.front = K.cached('k17_front', lambda: get('front')); self.fires = K.cached_pk('k17_fires', lambda: get('fires'))
        self.w = dict(art=at('k17', 12, 'artık'), spa=at('k17', 12, "Sparta'nın"), hay=at('k17', 12, 'Hayaletisin'))
        self.nz = fbm(H // 2 + 160, W // 2 + 120, (46, 20, 8), (1, .5, .28), 31, aspect=1.0)    # larger than the frame: no wrap seam
        self.nz2 = fbm(H // 2 + 160, W // 2 + 120, (120, 52), (1, .45), 37, aspect=1.0)
        self.x2, self.y2 = grid(H // 2, W // 2); self.X, self.Y = grid()
        def fist0():                                                          # the opening fist in world px (eyes at 0, 0)
            d = self.fig(960., 540., SW, 0); a = [q for q in d['arms'] if q['sg'] < 0][0]
            return np.array(a['fc']) - [960., 540.]
        self.fist0 = K.cached('k17_fist0', fist0).astype(np.float64)

    # ---------------------------------------------------------------- camera (world px -> screen), the raise
    def cam(self, f):
        """-> (ux, uy, z): world point at the frame centre and the zoom"""
        z0 = 1.14; u0 = self.fist0 - (np.array([920., 560.]) - [960., 540.]) / z0 + [0., -12. * f / 8.]
        u1 = -(np.array(EYE1) - [960., 540.]) / Z1; u2 = -(np.array(EYE2) - [960., 540.]) / Z2
        a = float(ease((f - 7.) / 14.)); b = float(ease((f - 21.) / (self.n - 22.)))
        z = z0 * (Z1 / z0) ** a * (Z2 / Z1) ** b
        u = u0 * (1 - a) + u1 * a; u = u * (1 - b) + u2 * b
        return (float(u[0] + .9 * math.sin(f * .17)), float(u[1] + .7 * math.sin(f * .13 + 2.)), z)

    def arm(self, f):
        t = float(ease((f - 8.) / 12.))
        return dict(el=tuple(np.add(np.multiply(ARM0['el'], 1 - t), np.multiply(ARM1['el'], t))),
                    wr=tuple(np.add(np.multiply(ARM0['wr'], 1 - t), np.multiply(ARM1['wr'], t))))

    def fig(self, cx, cy, s, f, heat=0.):
        br = .010 * math.sin(f * .21)
        return BF.figure(cx, cy, s, yaw=-.30, pitch=.12 + br, roll=.0, f=f, skin=1., tat=1., beard='goatee', expr=dict(mw=.17, frown=.70, sq=.40), look=(0., -.03),
                         light=LK, body_pose=(-.15, .08 + br * .5, 0.), seed=3, blades=dict(ang=(BANG, .4), length=2.1, heat=heat), skirt=False,
                         arm_r=self.arm(f), arms_front=(-1,), blades_over=True, lw=1.15)

    # ---------------------------------------------------------------- frame
    def frame(self, f):
        t = f / 24.; ux, uy, z = self.cam(f)
        fk = 1 + .07 * noise(t * 4.2, 3., 0, 5) + .05 * noise(t * 11, 1., 0, 6)
        # the temple behind, out of focus: little parallax, a little zoom
        a = float(ease((f - 7.) / 14.)); vb = K.View(BG[0] + (ux - (-(EYE1[0] - 960.) / Z1)) * .16, BG[1] + (uy - (-(EYE1[1] - 540.) / Z1)) * .16,
                                                     1. + (z - Z1) * .22)
        img = vb.plate(self.far)
        Lh, lh = K.set_fires(f, self.fires, vb, kinds=('house',), lw=.8); img = put(img, FX(Lh, lh * fk))
        img = self.smoke(img, f, vb)
        Lr, lr = K.set_fires(f, self.fires, vb, kinds=('roof',), lw=1.3, dens=1.1); img = put(img, FX(Lr, lr * fk))
        Lb = vb.plate(self.back); img = hizli.ustune(img, Lb)
        Li, li = K.set_fires(f, self.fires, vb, kinds=('door', 'inner'), lw=1.1); img = put(img, FX(Li, li * fk))
        Lf = vb.plate(self.front); img = hizli.ustune(img, Lf)
        Lk, lk = K.set_fires(f, self.fires, vb, kinds=('rake',), lw=1.1); img = put(img, FX(Lk, lk * fk))
        img = put(img, embers(f, 70, 4, box=(0, 0, 1920, 1080), wind=(-60., -150.), pal=K.FP, near=.0, size=.9, life=2.6))
        img = blur(img, 5.5 + 2. * (z - Z1)); img = img * .92 + blur(np.clip(img - .5, 0, 1), 36.) * .9          # warm bokeh
        img = put(img, ash(f, 50, 17, wind=(-40., 30.), size=(2, 7), glow=.25, near=0))
        heat = float(smooth(self.w['art'] - 1, self.w['art'] + 7, f))
        img = self.kratos(img, f, ux, uy, z, heat, fk)
        img = put(img, embers(f, 26, 9, box=(0, 200, 1920, 1080), wind=(-30., -170.), pal=K.FP, near=.35, size=1.3, life=2.2))
        img = put(img, ash(f, 22, 29, wind=(-60., 46.), size=(5, 14), glow=.3, near=4))
        return img

    def smoke(self, img, f, v):
        a = v.pt((1530., 120.)); b = v.pt((2050., 420.))
        Sm, fz = SM.soft(f, [(a[0], a[1], 1150, 420, -.55), (b[0], b[1], 700, 220, -.65)], self.nz, self.nz2, self.x2, self.y2)
        return img * (1 - Sm[..., 3:4] * .85) + Sm[..., :3] * .85

    def kratos(self, img, f, ux, uy, z, heat, fk):
        cx, cy = (0. - ux) * z + 960., (0. - uy) * z + 540.; s = SW * z; X, Y = self.X, self.Y
        d = self.fig(cx, cy, s, f, heat); k = d['k']
        fig = BF.flat(d)
        fig = rim(fig, -14 * k, 8 * k, '#ff7a2a', .70 * fk, 6 * k); fig = rim(fig, -5 * k, 3 * k, '#ffd890', .85, .8)     # the temple fire behind
        arm = [q for q in d['arms'] if q['sg'] < 0][0]; g = arm['blade']
        # the blade's own fire lights him from below and from the side (on the figure only)
        pts = [(*(g['g0'] + g['bd'] * g['L'] * u), g['L'] * (.55 + .3 * u), heat * fk * (1. - .4 * u)) for u in (.2, .6, 1.)]
        li = K.ember_light(X, Y, pts, '#ff7a2a', .55)
        fig[..., :3] = fig[..., :3] + li * np.clip(fig[..., :3], 0, 1) * 1.1 * fig[..., 3:4] + li * .10 * fig[..., 3:4]
        img = hizli.ustune(img, fig)
        Lb, lb = K.blade_fire(f, g, heat, seed=2, scale=.38)
        if Lb is not None:
            img = put(img, FX(Lb, lb * fk))
            Cb = Cel(); BF.draw_blade(Cb, g, d['pal'], k, 95, heat, hilt=False, body=.42 * heat); Lx = Cb.layer()           # the blade again through its flames
            img = img * (1 - Lx[..., 3:4] * .80) + Lx[..., :3] * .80
        for e in ('eyeL', 'eyeR'):                                                                      # amber eyes, glowing
            ex, ey = d['pts'][e]; r = .045 * s
            g_ = np.exp(-((X - ex) ** 2 + (Y - ey) ** 2) / (2 * r * r)) * .45 + np.exp(-((X - ex) ** 2 + (Y - ey) ** 2) / (2 * (3 * r) ** 2)) * .10
            img = img + (g_ * smooth(self.w['spa'] - 6, self.w['hay'], f))[..., None] * rgb('#ffa828')
        return img
