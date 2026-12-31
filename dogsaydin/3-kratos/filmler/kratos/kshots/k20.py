"""k20  "Kuzeye kaçıp yeni bir aile kuruyorsun."  The north at dusk: a timber house in a snowy clearing, pines, mountains in alpenglow
beyond a fjord, snow falling, smoke from the chimney, two warm windows.  Kratos (Norse, from behind, fur mantle, the pale-blue axe on his
back) stands on the trodden path before the door.  On 'yeni' the door swings open: warm light pours over the snow and over him, and in the
doorway stand a tall woman with a long auburn braid (Faye) and a small boy (Atreus).  His long shadow falls toward us in the light.
Slow eased push toward the door.  Helpers: kr/zirve_ev.py (plates), kr/zirve_fig.py (figures)."""
import math
import numpy as np, cv2
from motor import W, H, hizli
from motor.paint import rgb, f32, smooth, fbm
from motor.comp import ease, blur, screen, radial
from motor.fx_air import snow
from motor.fx_core import noise
from kr.zaman import LEN, at
from kr import zirve_kit as Z, zirve_ev as EV, zirve_fig as FG

DEPTH = dict(sky=.06, mtn=.24, forest=.70, house=.85, kratos=.90, fg=1.4)
KX, KY, KS = 762., 792., 23.8            # Kratos's feet (world): on the step, just left of the door, facing it
FS = 23.6                                # the doorway figures' scale
DC = ((EV.DOOR[0] + EV.DOOR[2]) / 2, EV.DOOR[3])


class Shot:
    id = 'k20'; n = LEN['k20']; finish = dict(bloom=.38, bloom_thr=.70, vig=.22, grain=.013, halation='#ffc890', soft=.12)

    def setup(self):
        self.sky = EV.sky(); self.mtn = EV.mountains(); self.forest = EV.forest(); self.house = EV.house(); self.fg = EV.foreground()
        self.d0 = at('k20', 14, 'yeni') - 3                    # the door starts to open just before 'yeni'
        self.d1 = self.d0 + 11

    def opening(self, f):
        return float(ease((f - self.d0) / float(self.d1 - self.d0)))

    def cam(self, f):
        return Z.glide(f, self.n, [(0., (1.0, 960., 560.)), (1., (1.42, 805., 664.))])         # a long eased push into the doorway (~1.36x there)

    # ---------------------------------------------------------------- the door, the room's light, the two in the doorway
    def doorway(self, img, f, cam, o):
        k = DEPTH['house']; z = 1 + (cam.z - 1) * k
        x0, y0, x1, y1 = EV.DOOR
        q = cam.pt([(x0, y0), (x1, y1)], k); X0, Y0 = q[0]; X1, Y1 = q[1]
        xi0, yi0, xi1, yi1 = int(math.floor(X0)) - 2, int(math.floor(Y0)) - 2, int(math.ceil(X1)) + 2, int(math.ceil(Y1)) + 2
        hh, ww = yi1 - yi0, xi1 - xi0
        yy, xx = np.mgrid[yi0:yi1, xi0:xi1].astype(f32)
        inside = np.clip(xx - X0 + .5, 0, 1) * np.clip(X1 - xx + .5, 0, 1) * np.clip(yy - Y0 + .5, 0, 1) * np.clip(Y1 - yy + .5, 0, 1)
        lx = X0 + (X1 - X0) * (1 - .86 * o)                                       # the leaf swings in on its left hinge
        # the room: hot amber light, brighter low and toward the hearth (right), a dim back wall at the top
        u = (xx - X0) / max(1., X1 - X0); v = (yy - Y0) / max(1., Y1 - Y0)
        room = (rgb('#ffb85a')[None, None] * (.9 + .5 * v[..., None]) * (1 + .25 * u[..., None]) + rgb('#ffe2a8') * np.exp(-((u - .6) / .3) ** 2 - ((v - .75) / .3) ** 2)[..., None] * .6)
        room = room * (1 - .45 * smooth(.25, 0., v)[..., None]) * (.96 + .04 * math.sin(f * .9) + .03 * math.sin(f * 2.3))
        rev = inside * np.clip(xx - lx + .5, 0, 1)                                 # the revealed part of the opening
        sub = img[yi0:yi1, xi0:xi1]
        sub[:] = sub * (1 - rev[..., None]) + room * 1.15 * rev[..., None]
        # the two in the doorway, revealed by the opening leaf
        if o > .02:
            for F, org, seed in ((FG.faye_front(hand=o, seed=2), (DC[0] + 14, DC[1] - 2), 2), (FG.atreus_front(seed=3), (DC[0] - 16, DC[1] + 4), 3)):
                p = cam.pt([org], k)[0]; s = FS * z
                lt = dict(FG.LIGHTS['door'], key=(0., -1.), fill='#7a7896', gain='#ffcf9a', band=.05, rim_amt=0.)
                L, ax, ay = FG.draw(F, p, s, lt, seed=seed + (f // 3) % 2, lw=max(1.2, .08 * s), rim=False)
                L = FG.backlit(L, s / 50., amt=o)
                hh_, ww_ = L.shape[:2]
                cx = np.arange(ax, ax + ww_, dtype=f32)[None, :]
                cy_ = np.arange(ay, ay + hh_, dtype=f32)[:, None]
                L = L * (np.clip(cx - lx + .5, 0, 1) * np.clip(X1 - cx + .5, 0, 1) * np.clip(cy_ - Y0 + .5, 0, 1))[..., None]
                img = FG.put(img, L, ax, ay)
        # the leaf: dark planks, its inner edge catching the light; while shut, light leaks round the edges
        C = FG.Cel(ww + 8, hh + 8, xi0 - 4, yi0 - 4)
        leaf = np.array([(X0, Y0), (lx, Y0 + (1 - .86 * o) * 0 - 3 * o), (lx, Y1 + 2 * o), (X0, Y1)])
        if lx - X0 > 1:
            C.fill(leaf, '#3a2a24');
            for j in range(1, 4): C.line(np.array([(X0 + (lx - X0) * j / 4, Y0 + 2), (X0 + (lx - X0) * j / 4, Y1 - 2)]), 1.4, '#1e1414', taper=(0, 0))
            C.line(np.array([(lx, Y0), (lx, Y1)]), max(1.5, 2.5 * z), '#ffc27a' if o > .02 else '#1e1414', taper=(0, 0), alpha=.9)
        L = C.rgba(); h_, w_ = L.shape[:2]; img = FG.put(img, L, xi0 - 4, yi0 - 4)
        if o < .2:
            leak = (1 - o * 5) * (.55 + .1 * math.sin(f * 1.3))
            C = FG.Cel(ww + 12, hh + 12, xi0 - 6, yi0 - 6)
            C.line(np.array([(X0 + 1, Y1 - 1), (X0 + 1, Y0 + 1), (X1 - 1, Y0 + 1), (X1 - 1, Y1 - 1)]), 1.6 * z, '#ffc06a', taper=(0, 0), alpha=leak)
            C.line(np.array([(X0 + 2, Y1 - 1), (X1 - 2, Y1 - 1)]), 2.4 * z, '#ffd890', taper=(0, 0), alpha=leak)
            Lk = C.rgba(); img[yi0 - 6:yi0 - 6 + Lk.shape[0], xi0 - 6:xi0 - 6 + Lk.shape[1]] += Lk[..., :3] * 1.2
        return img, (X0, Y0, X1, Y1, lx)

    def spill(self, img, f, cam, o, door):
        """the light poured over the snow toward the camera (and the windows' small patches)"""
        X0, Y0, X1, Y1, lx = door; z = cam.z
        a = np.zeros((H, W), f32)
        if o > .01:
            ln = 230. * z; C = FG.Cel()                                           # the door's patch of light on the snow, a widening fan
            C.fill(np.array([(lx + 1, Y1 - 3), (X1, Y1 - 3), (X1 + .75 * ln, Y1 + ln), (lx - .45 * ln, Y1 + ln)]), '#ffffff', 1.)
            yy = np.arange(H, dtype=f32)[:, None]
            a = blur(C.rgba()[..., 3], 12 * z) * np.exp(-np.maximum(yy - Y1, 0) / (95. * z)) * (yy > Y1 - 4) * o
            a = a + radial((lx + X1) / 2, Y1 + 6 * z, 150 * z, 40 * z, 1.6) * o * .6                     # the bright threshold
        for (wx0, wy0, wx1, wy1) in EV.WIN:
            q = cam.pt([((wx0 + wx1) / 2, EV.GROUND + 18)], DEPTH['house'])[0]
            a = a + radial(q[0], q[1] + 10 * z, 60 * z, 16 * z, 1.6) * .25
        self.spill_a = a
        return img + a[..., None] * rgb('#ffa64a') * .62 + (a ** 2)[..., None] * rgb('#ffd28a') * .30

    def kratos(self, img, f, cam, o):
        k = DEPTH['kratos']; z = 1 + (cam.z - 1) * k
        p = cam.pt([(KX, KY)], k)[0]; s = KS * z
        F = FG.kratos_back(reach=None, breath=.5 + .5 * math.sin(f * .17), look=.5 * o, seed=6)
        dc = cam.pt([DC], DEPTH['house'])[0]; key = np.array([dc[0] - p[0], -(p[1] - dc[1]) - 160 * z]); key = key / np.hypot(*key)
        lt = dict(FG.LIGHTS['door'], key=tuple(key), fill='#2e3456', band=.13, rim_amt=.25 + .85 * o)
        L, x0, y0 = FG.draw(F, p, s, lt, seed=6 + (f // 3) % 2, lw=max(1.3, .08 * s))
        L = FG.krim(L, 1.2 * s / 50., 3.0 * s / 50., '#8e9cd0', .55, .6)          # the cold dusk sky on his head and shoulders
        sh = radial(p[0] - 6 * z, p[1] + 2 * z, 62 * z, 11 * z, 1.5)             # contact shadow in the snow
        img = img * (1 - sh[..., None] * .5)
        return FG.put(img, L, x0, y0)

    def smoke(self, img, f, cam):
        """soft puffs climbing from the chimney, leaning right with the breeze, cold grey-blue, faintly warm at the mouth"""
        k = DEPTH['house']; z = 1 + (cam.z - 1) * k; t = f / 24.
        top = cam.pt([(1211., 344.)], k)[0]
        C = FG.Cel(700, 520, int(top[0] - 200), int(top[1] - 470), ss=1)
        for i in range(16):
            age = ((t * .5 + i / 16.) % 1.)
            r_ = (12 + 62 * age) * z; dx = (6 + 200 * age ** 1.4) * z + 12 * z * math.sin(i * 1.7 + t); dy = -(14 + 360 * age) * z
            a = .55 * min(1., age * 6) * (1 - age) ** 1.1
            c = Z.mix('#d8b0a8', '#9a9ab8', min(1., age * 2.5))
            P = np.array([(top[0] + dx + r_ * math.cos(q) * (1 + .12 * math.sin(3 * q + i)), top[1] + dy + r_ * .85 * math.sin(q)) for q in np.linspace(0, 6.28, 20)])
            C.fill(P, c, a)
        L = cv2.GaussianBlur(C.rgba(), (0, 0), 4.5 * z)
        return FG.put(img, L, C.ox, C.oy)

    def frame(self, f):
        cam = self.cam(f); o = self.opening(f)
        img = cam.plate(self.sky, DEPTH['sky'])
        img = cam.plate(self.mtn, DEPTH['mtn'], img)
        img = cam.plate(self.forest, DEPTH['forest'], img)
        fs = snow(f + 40, n=(420, 160, 0, 0), wind=-26., fall=60., seed=41, col='#dfe6f4', shade='#9aa6c8', size=.8, near=False)
        img = img * (1 - fs[..., 3:4] * .7) + fs[..., :3] * .7
        img = cam.plate(self.house, DEPTH['house'], img)
        img = self.smoke(img, f, cam)
        # window glows (a slow fire flicker)
        fl = .9 + .06 * math.sin(f * .8) + .04 * math.sin(f * 2.1 + 1)
        for (wx0, wy0, wx1, wy1) in EV.WIN + [EV.LOFT]:
            q = cam.pt([((wx0 + wx1) / 2, (wy0 + wy1) / 2)], DEPTH['house'])[0]
            img = img + radial(q[0], q[1], 60 * cam.z, 50 * cam.z, 2.0)[..., None] * rgb('#ff9a3a') * .35 * fl
        img, door = self.doorway(img, f, cam, o)
        img = self.spill(img, f, cam, o, door)
        img = self.kratos(img, f, cam, o)
        ns = snow(f + 40, n=(0, 60, 40, 4), wind=-30., fall=80., seed=43, col='#e8eef8', shade='#a4b0d0', size=1.)
        img = hizli.ustune(img, ns)
        img = cam.plate(self.fg, DEPTH['fg'], img)
        return np.clip(img, 0, 3.).astype(f32)
