"""k4  "ve bir gemiyi avucundaki"  Kahramanın kendi gözünden: avucunda küçük bir kandil, arkada fırtına ve bir geminin ışıkları.
Rüzgâr alevi yatırır, "avucundaki" derken parmaklar kapanıp onu korur.  Kare başına yaklaşık 1,6 saniye: en yavaş çekim, çünkü el her karede yeniden hesaplanır."""
import math

import numpy as np

from motor.comp import blur
from motor.fx_air import snow
from motor.fx_core import noise, put
from motor.fx_fire import embers
from kr import el as E
from kr import yer_deniz as D
from kr.ortak import cached, gecis, isima, kamera_yolu, katman
from kr.zaman import LEN, at


class Shot:
    id = 'k4'
    n = LEN['k4']
    finish = dict(bloom=.36, vig=.26, grain=.013)

    def setup(self):
        self.gok = cached('gok', D.gok)
        self.deniz = D.Deniz(ufuk=560.)
        self.gemi = D.gemi()
        self.avuc = at('k4', 3, 'avucun')                                 # BURASI DEĞİŞİR: parmakların kapandığı kelime

    def frame(self, f):
        t = f / 24.
        yol = kamera_yolu(f, self.n, 1.0, 1.09, (-34, 14))
        # arka: gök, gemi, deniz; hepsi bulanık (odak elde)
        img = katman(yol, .10).plaka(self.gok) * .85
        img = self.deniz.fon(img, yol)
        gx, gy = katman(yol, .4).nokta((1420 - 1.5 * f, 600 + 7 * math.sin(t * 2.1)))
        img = self.deniz.ciz(img, t, yol, (0,))
        img = D.gemi_koy(img, self.gemi, gx, gy, .60, .10 * math.sin(t * 2.1 + .6), .8)
        img = self.deniz.ciz(img, t, yol, (1, 2, 3))
        img = blur(img, 6) * np.float32([.62, .66, .78])                 # koyulaştır: göz alevde kalsın

        # el: rüzgârda alev yatar, parmaklar kapanınca doğrulur
        kapan = gecis(f, self.avuc - 5, self.avuc + 7)
        esinti = (1 - .75 * kapan) * (.55 + .45 * noise(t * 2.2, 0., 0, 7))
        guc = (.80 + .28 * kapan) * (1 + .07 * noise(t * 9., 3., 0, 2)) * (1 - .30 * esinti * (1 - kapan))
        x, y = katman(yol, 1.).nokta((800, 742))
        d = E.el_ciz(x, y + 5 * math.sin(t * 2.), 418 * yol[0], kapan=.05 + .42 * kapan, guc=guc)
        ax, ay = d['alev']
        img = isima(img, ax, ay - 90, 520, '#ff8a34', .34 * guc)
        img = E.el_koy(img, d)
        k = E.kandil(d)
        img = img * (1 - k[..., 3:4]) + k[..., :3]
        img = put(img, E.el_alevi(d, t, guc, -.55 * esinti))
        img = isima(img, ax, ay - 90, 210, '#ffb860', .26 * guc)
        img = put(img, embers(f, 16, 4, box=(int(ax - 60), int(ay - 260), int(ax + 60), int(ay)), wind=(-170. * esinti - 20, -150.), near=0., size=.8, life=1.2))
        return put(img, snow(f, (260, 110, 30, 6), wind=-520., fall=200., seed=12, op=.55))
