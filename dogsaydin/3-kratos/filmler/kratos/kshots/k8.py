"""k8 "Sparta'da bir bebeksin."  A Spartan room at night, one clay lamp.  In a bronze aspis lined with wool lies a three-month-old
who already frowns like Kratos: slow blink on "bir", the scowl deepens on "bebeksin", a tiny fist comes up and clenches; then he
just breathes and glares while the lamp flickers.  Camera: slow push + crane down toward him, eased, never still.
Upper-left (x 80-520, y 60-260) is kept dark and empty for the "YAŞ 0" tag (kr/ust.py)."""
import numpy as np, math, cv2
from motor import W, H, hizli
from motor.paint import rgb, f32, grid, smooth
from motor.ink import Cel, over_roi
from motor.comp import cam2d, blur, bokeh, radial, lerp_keys, ease, over
from motor.fx_core import put, hot, noise, h1
from motor.fx_air import motes
from motor.fx_fire import flames
from kr.zaman import LEN, at
from kr import bebek_oda as OD, bebek_set as ST, bebek_ciz as BB

HX, HY, HS = 930., 668., 166.                                     # baby head centre (world) and px per unit
FISTL, FISTR = (-.90, .84), (.97, .78)                          # fist rest positions (head units from the head centre)


def ez(t): t = min(max(t, 0.), 1.); return t * t * (3 - 2 * t)


def eo(t, p=2.2): t = min(max(t, 0.), 1.); return 1 - (1 - t) ** p


def back(t, o=1.5): t = min(max(t, 0.), 1.); t -= 1; return t * t * ((o + 1) * t + o) + 1


class Shot:
    id = 'k8'; n = LEN['k8']
    finish = dict(bloom=.34, bloom_thr=.74, vig=.22, grain=.013, soft=.18, halation='#ffd2a6', grade=('#1c0c16', (1.03, .99, .93), '#ffe2b4', .30), sat=1.06)

    def setup(self):
        self.plate = OD.plate()
        self.FB = at('k8', 6, 'bir'); self.FE = at('k8', 6, 'bebeksin'); self.FX = at('k8', 6, 'bebeksin', 'end')
        self.gx, self.gy = grid()

    # ------------------------------------------------------------------ camera
    def cam(self, f):
        t = f / max(1., self.n - 1.); u = .78 * ez(t) + .22 * t
        z = 1.06 + .056 * u; c = np.array([946. - 14 * u, 552. + 46 * u])
        return c, z

    # ------------------------------------------------------------------ acting (on twos)
    def pose(self, f):
        d = f // 2 * 2; FB, FE, FX = self.FB, self.FE, self.FX; t = d / 24.
        op = .60
        if d >= FB - 2: op = .60 * (1 - ez((d - (FB - 2)) / 4.))
        if d >= FB + 3: op = .56 * ez((d - (FB + 3)) / 5.)
        sc = .38 + .62 * eo((d - (FE + 1)) / 7.) + .06 * math.exp(-((d - (FE + 7)) / 2.2) ** 2) * (d > FE)
        sc += .06 * math.exp(-((d - (FX + 19)) / 2.0) ** 2)
        po = .35 + .65 * eo((d - (FE + 2)) / 7.) + .14 * math.exp(-((d - (FX + 11)) / 2.5) ** 2)
        sq = .04 + .20 * eo((d - (FE + 1)) / 7.)
        pitch = .05 - .06 * eo((d - FE) / 8.); yaw = .045 + .012 * math.sin(t * 1.3); roll = -.035 + .010 * math.sin(t * 1.7 + .4)
        br = math.sin(2 * math.pi * t / 1.45 + .6)
        rise = back((d - (FE + 1)) / 6., 1.8) if d > FE + 1 else 0.
        sqz = eo((d - (FE + 3)) / 4.) + .25 * math.exp(-((d - (FX + 17)) / 2.0) ** 2)
        trem = (h1(d, 7) - .5) * 2.2 * math.exp(-max(0, d - (FE + 7)) / 4.) * (d > FE + 5)
        return dict(op=op, sc=min(sc, 1.08), sq=sq, po=po, gx=.004 * math.sin(t * .9), gy=.022, pitch=pitch, yaw=yaw, roll=roll, br=br, rise=rise, sqz=min(sqz, 1.1), trem=trem, d=d)

    # ------------------------------------------------------------------ frame
    def frame(self, f):
        c, z = self.cam(f); p = self.pose(f); t = f / 24.
        fl = 1 + .045 * noise(t * 6.5, 1.3, 0, 7) + .025 * noise(t * 15., 4.1, 0, 7)          # lamp flicker
        # back plate with a little less push and crane (parallax)
        cb = np.array([W / 2, H / 2]) + (c - [W / 2, H / 2]) * .72; zb = 1 + (z - 1) * .55
        img = cam2d(self.plate, cb[0] + OD.OX, cb[1] + OD.OY, zb).astype(f32)
        T = lambda P: (np.asarray(P, float) - c) * z + [W / 2, H / 2]
        fx, fy = T(ST.FLAME)
        d = np.hypot(self.gx - fx, (self.gy - fy) * 1.12)
        lmap = (.50 + .62 * np.exp(-(d / 860.) ** 1.4)).astype(f32)[..., None]
        # floor shadows of the shield and the stool
        S = ST.Pen(c, z); tt = np.linspace(0, 2 * math.pi, 60)
        S.fill(np.c_[ST.CX - 60 + 610 * np.cos(tt), ST.CY + 92 + 120 * np.sin(tt)], '#000000', .75)
        S.fill(np.c_[ST.CX - 330 + 560 * np.cos(tt), ST.CY + 70 + 95 * np.sin(tt)], '#000000', .45)
        S.fill(np.c_[1660 + 120 * np.cos(tt), 900 + 26 * np.sin(tt)], '#000000', .6)
        sh = blur(S.layer()[..., 3], 26 * z); img = img * (1 - .78 * sh[..., None])
        # mat + cradle
        x0, y0 = T((ST.CX - ST.RX - 420, ST.CY - ST.RY - 140)); x1, y1 = T((ST.CX + ST.RX + 720, 1200))
        P = ST.Pen(c, z, (x0, y0, x1, y1)); ST.mat(P); ST.cradle_back(P, f); ST.pillow(P, f)
        L = P.layer(); L[..., :3] *= lmap; img = over(img, L)
        # stool and lamp
        P = ST.Pen(c, z, T((1480, 470)).tolist() + T((1800, 940)).tolist()); ST.stool(P); ST.lamp(P)
        L = P.layer(); L[..., :3] *= np.clip(lmap * 1.1, 0, 1.15); img = over(img, L)
        # the baby
        bob = -1.6 * p['br']; hx, hy = T((HX, HY + bob)); s = HS * z
        hd = BB.Head(hx, hy, s, p['yaw'], p['pitch'], p['roll'])
        D = BB.head_layers(hd, p, f2=p['d'], seed=10)
        hm = np.clip(lmap * 1.12, 0, 1.08)
        for nm in ('back', 'face'): Lh = D[nm]; Lh[..., :3] *= hm; img = over(img, Lh)
        # swaddle, fists, the drape over the rim
        P = ST.Pen(c, z, T((HX - 2.4 * HS, HY + .5 * HS)).tolist() + T((HX + 2.4 * HS, HY + 2.6 * HS)).tolist())
        ST.body(P, HX, HY, HS, p['br'])
        Lb = P.layer()
        k = hd.k; br = p['br']; Lb0 = Lb.copy()
        FP = BB.Cel(); HP = BB.Cel()
        for side, (u, v), ang in ((-1, FISTL, .35), (1, FISTR, -.30)):
            q = np.array([HX + u * HS, HY + v * HS - 5 * br])
            if side > 0: q = q + np.array([-.04 * HS, -.26 * HS]) * p['rise'] + [p['trem'], 0]
            sq = p['sqz'] if side > 0 else .2
            ay = -((HY + 1.10 * HS - 5 * br) - q[1]) / (.235 * HS)
            BB.fist(FP, T(q), .235 * s, ang - (.20 * p['rise'] if side > 0 else 0), sq, BB.SKIN, k, 900 + side * 10, flip=side, arm=(-.25, min(-1.0, ay)))
            BB.fist(HP, T(q), .235 * s, ang - (.20 * p['rise'] if side > 0 else 0), sq, BB.SKIN, k, 900 + side * 10, flip=side, arm=(0., -.35))
        Lf = FP.layer()
        from motor.karakter import rimlit
        Lf = rimlit(Lf, -1., .18, BB.SKIN, k, .9, wide=14, hot=5)
        Lb = hizli.kat4(Lb, Lf)
        Mb = Lb0 * (1 - HP.layer()[..., 3:4]); Lb = hizli.kat4(Lb, Mb)      # forearms go under the blanket, hands rest on its edge
        P = ST.Pen(c, z, T((HX - 3.0 * HS, HY + .5 * HS)).tolist() + T((HX + 3.0 * HS, HY + 1.6 * HS)).tolist()); ST.roll(P, HX, HY, HS, p['br'], f)
        Lr = P.layer(); Lb = hizli.kat4(Lb, Lr)
        from motor.kit import para
        Lb = para(Lb, T((HX, HY + .9 * HS)), T((HX - .3 * HS, HY + 2.2 * HS)), [(0, '#fff6ea'), (.55, '#e6cfb4'), (1, '#9a7a62')])
        Lb[..., :3] *= lmap * .92; img = over(img, Lb)
        # lamp light flickers over everything it reaches
        lm = np.exp(-(d / 700.) ** 1.3)[..., None]
        img = img * (1 + (fl - 1) * 2.2 * lm)
        # the flame
        Fc = Cel(200, 260, int(fx) - 100, int(fy) - 230)
        bx = T(ST.FLAME + [-7, 0]); ex = T(ST.FLAME + [7, 0])
        flames(Fc, np.array([bx, ex]), 96 * z * (.96 + .06 * (fl - 1) / .07), t=t, seed=5, n=2, rows=1, b=.28, hz=1.1, sway=.10, spread=.05, lw=1.3, lick=.35, dens=1.)
        FLy = Fc.layer()
        img = over(img, FLy)
        img = img + hot(FLy, .25, (4, 14, 46), (.7, .5, .4), '#ffc070', 1.4)
        g = radial(fx, fy - 26 * z, 300 * z, power=2.4)[..., None]; img = img + g * rgb('#ffb45a') * .70 * fl
        g = radial(fx, fy, 1150 * z, power=1.8)[..., None]; img = img + g * rgb('#ff9a40') * .10 * fl
        # dust in the lamp light
        fm = blur(np.maximum(D['face'][..., 3], D['back'][..., 3]), 6)
        img = img + motes(f, 140, 3, np.clip(lm[..., 0] * 1.6, 0, 1) * (1 - .9 * fm), '#ffd9a6', (5., -7.), 1.0, .80)
        # foreground: the cloak close to the lens, defocused
        cf = np.array([W / 2, H / 2]) + (c - [W / 2, H / 2]) * 1.35; zf = 1 + (z - 1) * 1.8
        P = ST.Pen(cf, zf, (0, 760, 760, H)); ST.cloak(P)
        R = P.C.rgba(); R = bokeh(R, 11., 1.)
        R[..., :3] *= .55 + .25 * fl
        over_roi(img, R, P.C.ox, P.C.oy)
        return np.clip(img, 0, 3).astype(f32)
