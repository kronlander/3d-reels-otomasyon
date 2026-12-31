"""k6  "Ama şimdilik bir bebeksin."  Son sahne hep bebektir.  Kayık beşik sallanır, kule yeniden yanar (huzme pencereden geçer),
"bebeksin" kelimesinde büyük gelen başlık gözüne düşer.  Kapanış yazısı kr/ust.py'de.  Kare başına yaklaşık 1,5 saniye."""
import math

import numpy as np

from motor.comp import blur
from motor.fx_air import motes
from motor.fx_core import noise
from kr import bebek as B
from kr import yer_deniz as D
from kr import yer_oda as O
from kr.ortak import cached, gecis, isima, kamera_yolu, katman, parla
from kr.zaman import LEN, at


def bulanik():
    """odak bebekte: oda hafif bulanık"""
    return blur(O.plaka(), 2.2)


class Shot:
    id = 'k6'
    n = LEN['k6']
    finish = dict(bloom=.32, vig=.24, grain=.012)

    def setup(self):
        self.oda = bulanik()
        self.gok = cached('gok', D.gok)
        self.dus = at('k6', 4, 'bebek')                                    # BURASI DEĞİŞİR: başlığın düştüğü kelime

    def frame(self, f):
        t = f / 24.
        yol = kamera_yolu(f, self.n, 1.0, 1.10, (0, 6))
        ka = katman(yol, .6)
        img = katman(yol, .05).plaka(self.gok) * 1.1
        px, py = ka.nokta(O.PENCERE[:2])
        faz = 2.6 * t + .5                                                 # dışarıda kule dönüyor
        gec = max(0., math.sin(faz)) ** 10
        img = isima(img, px + 260 * math.cos(faz), py, 190, '#ffdc90', .62 * gec)
        L = ka.plaka(self.oda)
        titrek = 1 + .05 * noise(t * 5., 1., 0, 3)
        img = img * (1 - L[..., 3:4]) + L[..., :3] * titrek
        img = isima(img, px, py, 330, '#ffdf9a', .20 * gec)
        lamba, (lx, ly) = O.lamba_cami(ka, t)
        img = isima(img, lx, ly, 280, '#ff9a3a', .34 * titrek)
        img = img * (1 - lamba[..., 3:4]) + lamba[..., :3]
        img = isima(img, lx, ly, 70, '#ffe0a0', .40 * titrek)

        # bebek: önce yana bakar, "şimdilik"te bize; başlık düşer, biraz sonra yukarı kayar ve güler
        don = gecis(f, 2, at('k6', 4, 'şimdilik') + 2)
        duser = gecis(f, self.dus - 1, self.dus + 3) * (1 - gecis(f, self.dus + 17, self.dus + 24))
        zip_ = parla(f, self.dus + 3, 3.)
        gul = gecis(f, self.dus + 22, self.dus + 30)
        kirp = max(float(np.interp(f, [8, 10, 12], [0, 1, 0])), float(np.interp(f, [self.dus + 19, self.dus + 23, self.dus + 25], [0, 1, 0])))
        x, y = katman(yol, 1.).nokta((900, 548))
        s = 196 * yol[0]
        kat = B.ciz(x, y + 5 * math.sin(t * 2.4) + 7 * zip_, s, f, yaw=.42 - .50 * don, pitch=-.02 + .10 * duser, roll=.05 * math.sin(t * 1.9 + .5),
                    ifd=dict(ac=1 - kirp, mutlu=.12 - .30 * duser + .85 * gul, kas=.2 + .7 * duser), bak=(.05 * (1 - don), -.01 + .02 * duser), baslik_kay=duser)
        img = B.koy(img, kat, .022 * math.sin(t * 2.4), (x, y + 3.4 * s))
        return img + motes(f, 70, 9, col='#ffd9a0', drift=(5., -6.), amt=.45)
