"""k21  "O kadın ölünce,"  The forest at blue dusk: Faye's funeral pyre burning in a snowy clearing, the shape of her body wrapped in
linen on the stacked logs (no face), the flames rising round it, sparks and smoke going up into the blue.  Kratos and the boy stand in
the foreground, seen from behind, dark against the fire, rimmed in its light.  Snow falls.  A short establishing shot: a slow eased
push toward the pyre with parallax.  Helpers: kr/odun_set.py (plates, the pyre, the two figures, the flames)."""
import math
import numpy as np, cv2
from motor import W, H
from motor.paint import rgb, f32, smooth, grid, fbm
from motor.comp import blur, ease
from motor.fx_core import put, noise
from motor.fx_fire import embers
from motor.fx_air import snow, ash
from motor.fx_core import FX
from motor.karakter import rim
from kr.zaman import LEN, at
from kr.set_kit import cached, rig, layer_cam, over, M
from kr import odun_set as O


class Shot:
    id = 'k21'; n = LEN['k21']; finish = dict(bloom=.36, bloom_thr=.74, vig=.24, grain=.013, soft=.07, halation='#ffc8a0')

    def setup(self):
        self.sky = cached('k21_sky', O.sky21); self.mid = cached('k21_mid', O.mid21); self.pyre = cached('k21_pyre', O.pyre21)
        self.figs = cached('k21_figs', O.figs21); self.warm = cached('k21_warm', O.warm21)
        self.sk = fbm(H // 2, W // 2, (110, 44, 16), (1, .55, .3), 17, aspect=.30)        # smoke streaks
        self.x2, self.y2 = grid(H // 2, W // 2)
        self.ol = at('k21', 15, 'ölünce')

    def flick(self, f):
        t = f / 24.; return 1 + .10 * noise(t * 4.1, 3., 0, 5) + .06 * noise(t * 10.5, 1., 0, 6)

    def smoke(self, img, f, cam):
        """a column of smoke from the pyre, leaning left in a light wind, lit orange from below, lost in the blue above"""
        t = f / 24.; x, y = self.x2, self.y2
        a = cv2.remap(self.sk, np.mod(x + 12 * np.sin(y * .011 + t * .8) + 6 * t, W // 2 - 1).astype(f32), np.mod(y + 40 * t, H // 2 - 1).astype(f32), cv2.INTER_LINEAR)
        cx, top = cam.spt((O.PY['cx'], O.PY['top'] - 230)) / 2
        up = np.clip(top - y, 0, None); col = np.exp(-((x - cx + up * .55 + 16 * np.sin(up * .018 - t * .9)) / (30 + up * .38)) ** 2) * smooth(top + 20, top - 60, y)
        m = np.clip(col, 0, 1); a = smooth(.25, 1.2, a + m * .7 - .25) * m * smooth(-60, 160, y)
        a = cv2.GaussianBlur(cv2.resize(a.astype(f32), (W, H), interpolation=cv2.INTER_LINEAR), (0, 0), 3)[..., None]
        X, Y = grid(); fx, fy = cam.spt(O.FIRE_C)
        warm = np.exp(-((X - fx) ** 2 + ((Y - fy) * .8) ** 2) / (2 * 300. ** 2))[..., None]
        c = rgb('#1c2134') * (1 - warm) + rgb('#b0603a') * warm
        return img * (1 - a * .62) + a * .62 * c

    def frame(self, f):
        t = f / 24.; fk = self.flick(f)
        st = rig(f, self.n, 1.0, 1.04, drift=(26., -10.))
        cS, cM, cP, cF = (layer_cam(st, k) for k in (.35, .72, .80, 1.25))
        X, Y = grid()
        img = cS.plate(self.sky)
        # ground + mid pines, and the fire light on them
        mid = cM.plate(self.mid); wm = cM.plate(self.warm)
        img = over(img, mid)
        img = img + (wm * mid[..., 3] * (fk - 1) * 2.2)[..., None] * rgb('#ff8a3a')
        fx, fy = cP.spt(O.FIRE_C)
        img = img + (np.exp(-((X - fx) ** 2 + ((Y - fy) * 1.3) ** 2) / (2 * (380 * fk) ** 2)) * .16 * fk)[..., None] * rgb('#ff7a2a')
        # the pyre: back flames, logs and body, front flames
        tf = (f // 2) / 12.; Bk, Fr = O.fire21(cP, tf, seed=3)
        img = put(img, Bk); img = img + blur(Bk[..., :3], 12) * .55 + blur(Bk[..., :3], 48) * .40 * fk
        py = cP.plate(self.pyre[..., :4]); gl = cP.plate(self.pyre[..., 4:])
        img = over(img, py); img = img + gl * (.8 + .5 * (fk - 1) * 4) + blur(gl, 6) * .8
        img = put(img, Fr); img = img + blur(Fr[..., :3], 10) * .5 + blur(Fr[..., :3], 40) * .35 * fk
        img = self.smoke(img, f, cP)
        img = put(img, embers(f, 130, 21, origin=(fx, fy + 40), spread=200., wind=(-40., -175.), pal=O.FP, near=.0, size=1.1, life=2.8, swirl=55.))
        # grey ash lifting off the pyre with the sparks, only in the column over it
        A = ash(f, n=70, seed=5, wind=(-36., -70.), size=(2, 8), glow=.3, near=0)
        cm = np.exp(-((X - fx + (fy - Y) * .35) / (260 + np.clip(fy - Y, 0, None) * .5)) ** 2) * smooth(fy + 200, fy - 40, Y)
        img = put(img, FX(A.rgba * cm[..., None], None if A.light is None else A.light * cm[..., None]))
        # Kratos and the boy: dark shapes, the fire rims their right edges, the dusk sky their left
        fg = cF.plate(self.figs)
        fg = rim(fg, -34, 6, '#a0583a', .30, 9.)
        fg = rim(fg, -11, 3, '#ffb070', .95 * min(1.1, fk), 2.2)
        fg = rim(fg, -4, 1, '#ffe2b0', .9 * min(1.1, fk), .6)
        fg = rim(fg, 4, 3, '#6f84b0', .35, 1.0)
        img = over(img, fg)
        # snow, warmer near the fire
        sn = snow(f, n=(260, 110, 26, 7), wind=-22., fall=62., seed=21, col='#c8d4ee', shade='#6a7aa4', size=.9)
        wl = np.exp(-((X - fx) ** 2 + ((Y - fy) * .9) ** 2) / (2 * 520. ** 2))[..., None]
        sn[..., :3] = sn[..., :3] * (1 - wl * .6) + sn[..., :3] * rgb('#ffc890') * wl * .6
        img = put(img, sn)
        return img
