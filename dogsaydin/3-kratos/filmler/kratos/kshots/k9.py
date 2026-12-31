"""k9 "...ne balta. Sakal bile yok."  The k8 baby, closer: face right of centre, both little fists up, the lamp off-frame right.
He glares on; just before "Sakal" his right fist comes up to his bare chubby chin and rubs it, brows lifting into puzzlement,
eyes squinting down at it; on "yok" the fist drops and the scowl comes back, deeper, with a pout.
Camera: slow push + drift toward his face, eased, never still.  The LEFT quarter (x < 480) stays dark and soft for the
struck-out icons under the "YAŞ 0" tag (kr/ust.py)."""
import numpy as np, math
from motor import W, H, hizli
from motor.paint import rgb, f32, grid, smooth
from motor.ink import Cel, over_roi
from motor.comp import cam2d, blur, bokeh, radial, over
from motor.fx_core import hot, noise, h1
from motor.fx_air import motes
from motor.karakter import rimlit
from motor.kit import para
from kr.zaman import LEN, at
from kr import bebek_oda as OD, bebek_set as ST, bebek_ciz as BB, cocuk_bebek as CB

HX, HY, HS = 930., 668., 166.
FISTL, FISTR = (-.90, .84), (.97, .78)
CHIN = (.10, .99)                                              # where the right fist rubs (head units from the head centre)


def ez(t): t = min(max(t, 0.), 1.); return t * t * (3 - 2 * t)
def eo(t, p=2.2): t = min(max(t, 0.), 1.); return 1 - (1 - t) ** p
def back(t, o=1.5): t = min(max(t, 0.), 1.); t -= 1; return t * t * ((o + 1) * t + o) + 1
def bump(x, c, w): return math.exp(-((x - c) / w) ** 2)


class Shot:
    id = 'k9'; n = LEN['k9']
    finish = dict(bloom=.34, bloom_thr=.74, vig=.24, grain=.013, soft=.18, halation='#ffd2a6', grade=('#1c0c16', (1.03, .99, .93), '#ffe2b4', .30), sat=1.06)

    def setup(self):
        self.plate = OD.plate()
        self.FS = at('k9', 7, 'Sakal'); self.FY = at('k9', 7, 'yok'); self.FE = at('k9', 7, 'yok', 'end')
        self.gx, self.gy = grid()
        self.plate_soft = blur(self.plate, 5.)

    # ------------------------------------------------------------------ camera: face at ~x 1100, push 1.78 -> 1.86
    def cam(self, f):
        t = f / max(1., self.n - 1.); u = .75 * ez(t) + .25 * t
        z = 1.78 + .08 * u
        sx, sy = 1105. - 10 * u, 488. - 8 * u                      # where the head centre sits on screen
        c = np.array([HX - (sx - W / 2) / z, HY - (sy - H / 2) / z])
        return c, z

    # ------------------------------------------------------------------ acting (on twos)
    def pose(self, f):
        d = f // 2 * 2; FS, FY = self.FS, self.FY; t = d / 24.
        up = back((d - (FS - 9)) / 8., 1.2)                          # the fist rises to the chin
        down = ez((d - (FY + 1)) / 9.)                               # ...and drops after "yok"
        reach = up * (1 - down)
        puz = ez((d - (FS - 5)) / 6.) * (1 - ez((d - (FY - 1)) / 5.))  # puzzled window
        hmph = ez((d - FY) / 6.)
        rub = math.sin(2 * math.pi * (d - FS) / 7.) * ez((d - (FS - 1)) / 3.) * (1 - ez((d - (FY - 1)) / 4.))
        sc0 = .92 + .10 * math.sin(t * 1.4)                          # the glare he carries over from k8
        exL = dict(op=.56 + .30 * puz, sc=sc0 * (1 - puz) + .02 * puz, sq=.22 * (1 - puz) + .06 * puz, gx=.020 * puz, gy=-.075 * puz, po=.75)
        exR = dict(op=.56 + .22 * puz, sc=sc0 * (1 - puz) + .55 * puz, sq=.24 * (1 - puz) + .16 * puz, gx=-.015 * puz, gy=-.072 * puz, po=.75)
        for e in (exL, exR):
            e['sc'] = e['sc'] + .12 * hmph; e['op'] = e['op'] - .05 * hmph; e['sq'] = e['sq'] + .06 * hmph
        po = .72 + .25 * puz + .40 * hmph + .10 * bump(d, FY + 6, 2.5)
        bl = bump(d, 10, 1.6)                                        # one blink before the gag
        for e in (exL, exR): e['op'] = e['op'] * (1 - .9 * bl)
        pitch = .05 + .06 * puz - .02 * hmph; yaw = .05 + .03 * puz - .035 * hmph + .010 * math.sin(t * 1.3)
        roll = -.03 - .05 * puz * (1 + .3 * rub) + .02 * hmph + .008 * math.sin(t * 1.7 + .4)
        br = math.sin(2 * math.pi * t / 1.45 + 1.4)
        return dict(exL=exL, exR=exR, po=po, pitch=pitch, yaw=yaw, roll=roll, br=br, reach=reach, rub=rub, puz=puz, hmph=hmph, d=d)

    # ------------------------------------------------------------------ frame
    def frame(self, f):
        c, z = self.cam(f); p = self.pose(f); t = f / 24.
        fl = 1 + .045 * noise(t * 6.5, 1.3, 0, 7) + .025 * noise(t * 15., 4.1, 0, 7)
        cb = np.array([W / 2, H / 2]) + (c - [W / 2, H / 2]) * .80; zb = 1 + (z - 1) * .62
        img = cam2d(self.plate_soft, cb[0] + OD.OX, cb[1] + OD.OY, zb).astype(f32)
        T = lambda P: (np.asarray(P, float) - c) * z + [W / 2, H / 2]
        fx, fy = T(ST.FLAME)
        dd = np.hypot(self.gx - fx, (self.gy - fy) * 1.12)
        lmap = (.42 + .70 * np.exp(-(dd / 1500.) ** 1.5)).astype(f32)[..., None]
        # the shield's shadow on the floor (only its edge shows this close)
        S = ST.Pen(c, z); tt = np.linspace(0, 2 * math.pi, 60)
        S.fill(np.c_[ST.CX - 60 + 610 * np.cos(tt), ST.CY + 92 + 120 * np.sin(tt)], '#000000', .75)
        sh = blur(S.layer()[..., 3], 26 * z); img = img * (1 - .78 * sh[..., None])
        # cradle
        P = ST.Pen(c, z, (0, 0, W, H)); ST.cradle_back(P, f); ST.pillow(P, f)
        L = P.layer(); L[..., :3] *= lmap; img = over(img, L)
        # the baby's head
        bob = -1.6 * p['br']; hx, hy = T((HX, HY + bob)); s = HS * z
        hd = BB.Head(hx, hy, s, p['yaw'], p['pitch'], p['roll'])
        D = CB.face(hd, p['exL'], p['exR'], f2=p['d'], seed=10, po=p['po'])
        hm = np.clip(lmap * 1.10, 0, 1.08)
        for nm in ('back', 'face'): Lh = D[nm]; Lh[..., :3] *= hm; img = over(img, Lh)
        # swaddle, fists
        P = ST.Pen(c, z, T((HX - 2.4 * HS, HY + .5 * HS)).tolist() + T((HX + 2.4 * HS, HY + 2.6 * HS)).tolist())
        ST.body(P, HX, HY, HS, p['br'])
        Lb = P.layer(); Lb0 = Lb.copy(); k = hd.k; br = p['br']
        FP = BB.Cel(); HP = BB.Cel(); FR = BB.Cel()
        for side, (u, v), ang in ((-1, FISTL, .35), (1, FISTR, -.30)):
            q = np.array([HX + u * HS, HY + v * HS - 5 * br])
            sq = .9 if side < 0 else .55
            if side > 0:
                r = p['reach']; tgt = np.array([HX + (CHIN[0] + .11 * p["rub"]) * HS, HY + (CHIN[1] - .015 * abs(p["rub"])) * HS])
                q = q * (1 - r) + tgt * r; ang = ang * (1 - r) + (.05 + .22 * p['rub']) * r; sq = .55 + .45 * r
            ay = -((HY + 1.10 * HS - 5 * br) - q[1]) / (.235 * HS); ax = -.25 + (.60 * p['reach'] if side > 0 else 0.)
            BB.fist(FP if side < 0 else FR, T(q), .235 * s, ang, sq, BB.SKIN, k, 900 + side * 10, flip=side, arm=(ax, min(-1.0, ay)))
            BB.fist(HP, T(q), .235 * s, ang, sq, BB.SKIN, k, 900 + side * 10, flip=side, arm=(0., -.35))
        Lf = rimlit(FP.layer(), -1., .18, BB.SKIN, k, .9, wide=14, hot=5)
        Lfr = rimlit(FR.layer(), -1., .18, BB.SKIN, k, .9, wide=14, hot=5); up_ = p['reach'] > .3     # the raised fist sits over the blanket roll
        Lb = hizli.kat4(Lb, Lf)
        if not up_: Lb = hizli.kat4(Lb, Lfr)
        Mb = Lb0 * (1 - HP.layer()[..., 3:4]); Lb = hizli.kat4(Lb, Mb)
        P = ST.Pen(c, z, T((HX - 3.0 * HS, HY + .5 * HS)).tolist() + T((HX + 3.0 * HS, HY + 1.6 * HS)).tolist()); ST.roll(P, HX, HY, HS, p['br'], f)
        Lr = P.layer(); Lb = hizli.kat4(Lb, Lr)
        if up_: Lb = hizli.kat4(Lb, Lfr)
        Lb = para(Lb, T((HX, HY + .9 * HS)), T((HX - .3 * HS, HY + 2.2 * HS)), [(0, '#fff6ea'), (.55, '#e6cfb4'), (1, '#9a7a62')])
        Lb[..., :3] *= lmap * .92; img = over(img, Lb)
        # lamp light from off-frame right: flicker, a warm wash on the right, the cool dark side on the left
        lm = np.exp(-(dd / 1300.) ** 1.3)[..., None]
        img = img * (1 + (fl - 1) * 2.2 * lm)
        g = radial(fx, fy, 1500 * z * .7, power=1.8)[..., None]; img = img + g * rgb('#ff9a40') * .10 * fl
        # dust in the lamp light
        fm = blur(np.maximum(D['face'][..., 3], D['back'][..., 3]), 6)
        img = img + motes(f, 90, 4, np.clip(lm[..., 0] * 1.4, 0, 1) * (1 - .9 * fm) * smooth(420, 900, self.gx), '#ffd9a6', (5., -7.), 1.3, .70)
        # left quarter: depth of field falls off into soft dark (calm under the icons)
        X = self.gx; m = smooth(560, 120, X)[..., None]
        img = img * (1 - m) + blur(img, 9.) * m
        img = img * (1 - .48 * smooth(620, 60, X))[..., None]
        # foreground: the crimson cloak close to the lens, bottom left, defocused
        cf = np.array([W / 2, H / 2]) + (c - [W / 2, H / 2]) * 1.30; zf = 1 + (z - 1) * 1.15
        P = ST.Pen(cf, zf, (0, 600, 900, H)); ST.cloak(P)
        R = P.C.rgba(); R = bokeh(R, 15., 1.)
        R[..., :3] *= .45 + .20 * fl
        over_roi(img, R, P.C.ox, P.C.oy)
        return np.clip(img, 0, 3).astype(f32)
