"""k25  "Sırada kim doğsun? Yorumlara yaz."  The summit at sunset, seen from behind: Kratos and the boy at the edge above a sea of clouds,
the low sun just over it.  On 'Sırada' they open their hands; her ash streams out on the wind, leftward across the sun and the cloud sea,
thinning to glints.  Long blue shadows run from their feet toward the camera.  A long, calm, eased push and drift left with the ash.
The top third of the frame (centre) stays calm sky from frame ~10 on: kr/ust.py writes the closing line there.
Helpers: kr/zirve_alp.py (plates), kr/zirve_fig.py (figures), kr/zirve_kul.py (the ash on the wind)."""
import math
import numpy as np, cv2
from motor import W, H, hizli
from motor.paint import rgb, f32, smooth
from motor.comp import ease, blur, screen, radial
from motor.fx_air import snow
from kr.zaman import LEN, at
from kr import zirve_kit as Z, zirve_alp as AL, zirve_fig as FG, zirve_kul as KU

KS = 400. / 7.6                     # Kratos: px per unit (stands ~400 px tall)
KX, KY = 1236., 951.                # Kratos's feet (world px)
BX, BY = KX - 3.55 * KS, 954.       # the boy's feet
DEPTH = dict(sky=.10, peaks=.22, sea=.42, summit=1.0)


class Shot:
    id = 'k25'; n = LEN['k25']; finish = dict(bloom=.34, bloom_thr=.74, vig=.16, grain=.011, halation='#ffd2a0', soft=.14)

    def setup(self):
        self.sky = AL.k25_sky(); self.sea = AL.k25_sea(); self.peaks = AL.k25_peaks(); self.summit = AL.k25_summit()
        self.o0 = at('k25', 17, 'Sırada')                     # hands start to open
        self.o1 = self.o0 + 9
        self.flow_end = at('k25', 17, 'yaz')                  # the pour thins out by the last word
        self.ash = KU.Stream(self.o0 + 3, self.flow_end, seed=7)

    # ---------------------------------------------------------------- camera
    def cam(self, f):
        return Z.glide(f, self.n, [(0., (1.0, 1004., 556.)), (1., (1.058, 922., 548.))])

    # ---------------------------------------------------------------- figures
    def pose(self, f):
        o = float(ease((f - self.o0) / float(self.o1 - self.o0)))
        late = float(ease((f - self.flow_end) / 30.))                         # the arms sink a little once it is gone
        kr_ = (-2.46, -5.10 + .14 * late, -3.34, -5.22 + .36 * late)         # his left arm out toward the sun, a soft elbow
        at_ = (-1.22, -3.04 + .10 * late, -1.90, -3.26 + .34 * late)          # the boy's LEFT arm, lower than his father's
        return o, kr_, at_

    def figs(self, f):
        o, kr_, at_ = self.pose(f); br = .5 + .5 * math.sin(f * .16)
        Fk = FG.kratos_back(reach=kr_, open_=o, breath=br, look=-.10 * o, seed=4)
        Fa = FG.atreus_back(reach=at_, open_=o, look=.25 * o, seed=6, rside=-1)
        return Fk, Fa

    def hands(self, f, cam):
        """screen points of the two open palms (ash sources)"""
        o, kr_, at_ = self.pose(f); Fk, Fa = self.figs(f)
        hk = Fk.hand if Fk.hand is not None else np.array([kr_[2] - .5, kr_[3]]); hb = Fa.hand if Fa.hand is not None else np.array([at_[2] - .3, at_[3]])
        return cam.pt([(KX + hk[0] * KS, KY + hk[1] * KS), (BX + hb[0] * KS, BY + hb[1] * KS)])

    def figures(self, img, f, cam):
        z = cam.z; Fk, Fa = self.figs(f)
        pk, pb = cam.pt([(KX, KY), (BX, BY)])
        La, xa, ya = FG.draw(Fa, pb, KS * z, 'sunset_back', seed=5 + (f // 3) % 2)
        Lk, xk, yk = FG.draw(Fk, pk, KS * z, 'sunset_back', seed=3 + (f // 3) % 2)
        # long blue shadows toward the camera (the sun is beyond them, at the horizon)
        for L, x0, y0, foot in ((La, xa, ya, pb), (Lk, xk, yk, pk)):
            img = self.shadow(img, L[..., 3], x0, y0, foot)
        img = FG.put(img, La, xa, ya); img = FG.put(img, Lk, xk, yk)
        return img

    def shadow(self, img, a, x0, y0, foot):
        h, w = a.shape; fy = foot[1] - y0
        # flip about the feet, stretch toward the camera, lean away from the sun (bottom right)
        k = 1.25; sh = .55
        Mm = np.float32([[1, -sh * k, x0 + sh * k * fy], [0, -k, foot[1] + k * fy]])
        S = cv2.warpAffine(a, Mm, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        S = blur(S, 2.2) * smooth(foot[1] - 6, foot[1] + 4, np.arange(H, dtype=f32))[:, None]
        S = S * self.snow_mask[..., 0]
        return img * (1 - S[..., None] * .55) + S[..., None] * .55 * rgb('#4c5688') * .8

    # ---------------------------------------------------------------- frame
    def frame(self, f):
        cam = self.cam(f)
        img = cam.plate(self.sky, DEPTH['sky'])
        img = cam.plate(self.peaks, DEPTH['peaks'], img)
        img = cam.plate(self.sea, DEPTH['sea'], img)
        # sun haze over the far layers (the sun sits between the sea and the sky layers)
        sp = cam.pt([AL.SUN25], DEPTH['sky'])[0]
        img = screen(img, radial(sp[0], sp[1], 760, 520, 2.2)[..., None] * rgb('#ffcf96') * .22)
        Mm = cam.M(DEPTH['summit']).copy(); Mm[:, 2] -= Mm[:, :2] @ np.float32([Z.M, Z.M])
        Ls = cv2.warpAffine(self.summit, Mm, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        img = hizli.ustune(img, Ls); self.snow_mask = Ls[..., 3:4]
        # the ash behind the figures (far flakes), the figures, then the near ash
        hp = self.hands(f, cam)
        img = self.ash.draw(img, f, hp, cam, sp, layer='far')
        img = self.figures(img, f, cam)
        img = self.ash.draw(img, f, hp, cam, sp, layer='near')
        # spindrift: fine snow blowing off the plateau, right to left, low
        sd = snow(f + 500, n=(260, 70, 0, 0), wind=-260., fall=14., seed=21, col='#fff2e2', shade='#c8bcd8', size=.8, near=False)
        msk = smooth(860, 1000, np.arange(H, dtype=f32))[:, None, None]
        img = img * (1 - sd[..., 3:4] * msk * .7) + sd[..., :3] * msk * .7
        return np.clip(img, 0, 3.).astype(f32)
