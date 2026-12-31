"""k24  "Oğlunla onu en yüksek dağa taşıyorsun."  A huge snow mountain landscape: the highest peak towers on the right, its left faces
gold in a low sun that breaks through a cloud bank at the upper left (rays fanning out), a snow plume streaming off its summit; a valley
of golden cloud below a far range.  Two tiny figures climb the ridge crest toward the peak: the boy ahead with his bow, Kratos behind,
broad, the linen bundle with her ashes on his back and the pale-blue axe at his hip.  Their boots sink into the crest snow, a line of
footprints behind them.  Slow eased drift up and right toward the peak (parallax by layer).
Helpers: kr/zirve_alp.py (plates), kr/zirve_fig.py (walking figures)."""
import math
import numpy as np, cv2
from motor import W, H
from motor.paint import rgb, f32, smooth, fbm
from motor.comp import ease, blur, screen, radial, bokeh
from motor.fx_air import snow
from kr.zaman import LEN, at
from kr import zirve_kit as Z, zirve_alp as AL, zirve_fig as FG

KS = 17.5                                   # px per unit: Kratos ~135 px tall
DEPTH = dict(sky=.10, far=.20, peak=.32, ridge=1.0, fg=1.5)


class Shot:
    id = 'k24'; n = LEN['k24']; finish = dict(bloom=.32, bloom_thr=.76, vig=.17, grain=.011, halation='#ffd6a8', soft=.12)

    def setup(self):
        self.sky = AL.k24_sky(); self.far = AL.k24_far(); self.peak = AL.k24_peak(); self.ridge = AL.k24_ridge()
        x, y = np.meshgrid(np.arange(Z.PW, dtype=f32), np.arange(Z.PH, dtype=f32))
        lipm = (y > AL.crest24(x - Z.M) + Z.M + 7).astype(f32)                    # the crest snow in front of their boots
        lipm = cv2.GaussianBlur(lipm, (0, 0), 1.2)
        self.lip = (self.ridge * lipm[..., None]).astype(f32)
        self.plume_tex = Z.cached('zirve_k24_plume', lambda: np.dstack([fbm(400, 1400, (120, 40, 14), (1, .6, .35), 71, aspect=3.), fbm(400, 1400, (90, 30), (1, .5), 72, aspect=2.)]))
        self.fg = Z.cached('zirve_k24_fg', self.fg_plate)
        self.w_dag = at('k24', 16, 'dağa')

    # ---------------------------------------------------------------- plates made here
    def fg_plate(self):
        """a snow-capped rock right at the lens, bottom right, out of focus (premult RGBA plate)"""
        pal = dict(Z.SNOW, lit='#ffeedc', half='#d8b4b0', shade='#6c76a4', deep='#4c547e', rlit='#8a6a62', rhalf='#5a4a5e', rshade='#383a5a', rdeep='#24253c', seam='#2a2c48')
        P = Z.jag(AL.P_([(1520, 1160), (1600, 1040), (1700, 980), (1800, 950), (1900, 930), (2010, 940), (2010, 1160)]), 77, amp=8, step=20)
        pal = dict(pal, lit='#e8d0c4', half='#8e94ba', shade='#5e6890', deep='#454c74')
        L = Z.mountain(P, [AL.R_([(1900, 930, 60), (1750, 1060, 80), (1650, 1160, 90)])], 77, pal=pal, sun=(-.6, -.7, .4), slope=.7, tilt=.5, sm=5.,
                       rockiness=.05, n_gully=20, paint=(8, 4), rim=('#fff0d8', 1.), th=(-.05, .55, .8))
        return bokeh(L, 9., 1.)

    # ---------------------------------------------------------------- camera
    def cam(self, f):
        return Z.glide(f, self.n, [(0., (1.0, 930., 572.)), (1., (1.048, 992., 528.))])

    # ---------------------------------------------------------------- snow plume off the summit
    def plume(self, img, f, cam):
        top = cam.pt([(1336., 112.)], DEPTH['peak'])[0]; z = 1 + (cam.z - 1) * DEPTH['peak']
        h, w = 400, 1400; t = f / 24.
        ox = int(t * 90) % (1400 - 900)                                              # the texture streams right
        T = self.plume_tex[:, ox:ox + 900]
        yy, xx = np.mgrid[0:400, 0:900].astype(f32)
        u = xx / 900.; ctr = 130 + 120 * u ** 1.1
        wd = 12 + 125 * u ** .8
        wedge = np.exp(-((yy - ctr) / wd) ** 2) * smooth(0, .025, u) * (1 - u) ** 1.3
        T0, T1 = np.clip(.5 + .22 * T[..., 0], 0, 1), np.clip(.5 + .22 * T[..., 1], 0, 1)
        a = np.clip(wedge * (.35 + .9 * T0) * (.8 + .35 * T1) * 1.25, 0, 1) * .9
        sh = np.clip((yy - ctr) / wd * .9 + .5 * (T1 - .5), 0, 1)[..., None]                               # the sun is high left: underside in shade
        c = rgb('#fff2dc') * (1 - sh) + rgb('#b8a4c0') * sh
        col = np.dstack([c * a[..., None], a]).astype(f32)
        Mm = np.float32([[z, 0, top[0] - 6 * z], [0, z, top[1] - 120 * z]])
        L = cv2.warpAffine(col, Mm, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        return img * (1 - L[..., 3:4]) + L[..., :3]

    # ---------------------------------------------------------------- the climbers
    def walkers(self, img, f, cam):
        t = f / 24.
        xk = 548. + 22. * t; xb = xk + 132. + 4 * math.sin(t * 1.3)
        out = []
        for who, x, per, ph0 in (('a', xb, .78, 1.3), ('k', xk, 1.15, 0.)):
            ph = 2 * math.pi * t / per + ph0
            F = FG.kratos_side(ph, lean=.10) if who == 'k' else FG.atreus_side(ph, lean=.10)
            s = KS * cam.z; gy = AL.crest24(x) + (15. if who == 'k' else 13.)
            p = cam.pt([(x, gy)])[0]
            sun = np.array(AL.SUN24) - (x, gy - 60); key = sun / np.hypot(*sun)
            lt = dict(FG.LIGHTS['sun_side'], key=tuple(key), fill='#2c3052', gain='#ffcf9c', band=.07, rim_amt=.8)     # the sun is beyond them: mostly shade
            L, x0, y0 = FG.draw(F, p, s * (1. if who == 'k' else 1.), lt, seed=7 + (f // 3) % 2, lw=max(1.2, .085 * s))
            out.append((L, x0, y0))
        for L, x0, y0 in out: img = FG.put(img, L, x0, y0)
        return img

    # ---------------------------------------------------------------- frame
    def frame(self, f):
        cam = self.cam(f)
        img = cam.plate(self.sky, DEPTH['sky'])
        img = cam.plate(self.far, DEPTH['far'], img)
        img = cam.plate(self.peak, DEPTH['peak'], img)
        img = self.plume(img, f, cam)
        img = cam.plate(self.ridge, DEPTH['ridge'], img)
        img = self.walkers(img, f, cam)
        img = cam.plate(self.lip, DEPTH['ridge'], img)
        # spindrift off the crest, streaming right in the sun
        sd = snow(f + 900, n=(300, 90, 10, 0), wind=180., fall=10., seed=31, col='#fff4e4', shade='#d8c4cc', size=.8, near=False)
        msk = np.exp(-((np.arange(H, dtype=f32)[:, None] - (AL.crest24(np.arange(W, dtype=f32))[None, :] - (cam.cy - 540) * .9) + 10) / 60.) ** 2)[..., None]
        img = img * (1 - sd[..., 3:4] * msk * .8) + sd[..., :3] * msk * .8
        img = cam.plate(self.fg, DEPTH['fg'], img)
        # the low sun's haze over everything
        sp = cam.pt([AL.SUN24], DEPTH['sky'])[0]
        img = screen(img, radial(sp[0], sp[1], 1100, 800, 2.0)[..., None] * rgb('#ffd29a') * .18)
        return np.clip(img, 0, 3.).astype(f32)
