"""k3  "Bir gece o ışık sönerdi,"  Yakın yüz.  Bekçi ışığa bakarken lamba söner; başını bize çevirir, yüzü sıcaktan soğuğa döner.
Arkada kulenin odası bulanık durur.  Kare başına yaklaşık 1 saniye."""
import numpy as np

from motor.comp import blur
from motor.fx_air import motes
from motor.fx_core import noise
from motor.paint import rgb
from kr import kahraman as KH
from kr import yer_deniz as D
from kr import yer_oda as O
from kr.isik import isik
from kr.ortak import cached, gecis, isima, kamera_yolu, katman
from kr.zaman import LEN, at


def arka():
    """odanın bulanık hali: pencereden gök görünür -> (PH, PW, 3)"""
    oda, gok = O.plaka(), cached('gok', D.gok)
    return blur(gok * (1 - oda[..., 3:4]) + oda[..., :3], 11)


class Shot:
    id = 'k3'
    n = LEN['k3']
    finish = dict(bloom=.34, vig=.24, grain=.013)

    def setup(self):
        self.sicak = arka()
        lum = self.sicak.mean(-1, keepdims=True)
        self.soguk = (lum * .55 + self.sicak * .10) * rgb('#7f9fe0') * 1.05      # aynı oda, lamba sönmüş
        self.son = at('k3', 2, 'sönerdi')                                # BURASI DEĞİŞİR: ışığın söndüğü kelime

    def frame(self, f):
        t = f / 24.
        titrek = 1 + .10 * noise(t * 7., 1., 0, 3) + .05 * noise(t * 15., 2., 0, 4)
        can = 1 - gecis(f, self.son - 1, self.son + 3)                    # lambanın canı: 1 -> 0
        if self.son - 7 <= f < self.son:                                  # sönmeden önce iki kez göz kırpar
            can *= (1, .45, .9, 1, .5, .85, .7)[f - self.son + 7]
        yol = kamera_yolu(f, self.n, 1.02, 1.12, (-20, 6))
        ka = katman(yol, .45)
        img = ka.plaka(self.soguk) * (1 - can) + ka.plaka(self.sicak) * can * titrek
        lx, ly = ka.nokta(O.LAMBA)
        img = isima(img, lx + 60, ly - 120, 420, '#ff9a3c', .55 * can * titrek)
        img = isima(img, lx + 60, ly - 120, 130, '#ffe2a0', .85 * can * titrek)

        don = gecis(f, self.son - 2, min(self.n - 3, self.son + 9))        # baş bize döner
        ifd = KH.Y.ifade('sakin', 'kaygi', gecis(f, self.son - 1, self.son + 5))
        L = isik('gece', 'fener', can)
        x, y = katman(yol, 1.).nokta((900, 520))
        d = KH.ciz(x, y, 372 * yol[0], yaw=.46 - .56 * don, pitch=.03 - .05 * don, roll=.03 - .05 * don, f=f, ifd=ifd, isik_=L,
                   bak=(.035 - .035 * don, .0), kirp=float(np.interp(f, [self.son + 1, self.son + 3, self.son + 5], [0, 1, 0])), govde_yon=(.18 - .2 * don, 0, 0))
        img = KH.koy(img, d, parlaklik=.72 + .28 * can * titrek)
        return img + motes(f, 60, 5, col='#ffdca0', drift=(-8., -5.), amt=.6 * can)
