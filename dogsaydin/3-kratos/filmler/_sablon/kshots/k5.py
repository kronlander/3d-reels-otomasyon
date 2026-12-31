"""k5  "alevle kurtarırdın."  Geniş plan: bekçi arkadan, kayanın üstünde, ateşi havada; gemi ışığı görüp kayalardan döner.
"kurtarırdın" kelimesinde alev parlar, gemi ve deniz sıcak ışıkla aydınlanır.  Kare başına yaklaşık 1 saniye."""
import math

import numpy as np

from motor.fx_air import snow
from motor.fx_core import noise, put
from motor.fx_fire import embers, flames
from motor.ink import Cel
from motor.kit import shake
from kr import kahraman as KH
from kr import yer_deniz as D
from kr.ortak import cached, gecis, isima, kamera_yolu, katman, parla
from kr.zaman import LEN, at


class Shot:
    id = 'k5'
    n = LEN['k5']
    finish = dict(bloom=.38, vig=.22, grain=.013)

    def setup(self):
        self.gok = cached('gok', D.gok)
        self.kaya = cached('on_kaya', D.on_kaya)
        self.deniz = D.Deniz()
        self.gemi = D.gemi()
        self.vur = at('k5', 3, 'kurtar')                                   # BURASI DEĞİŞİR: alevin parladığı kelime

    def frame(self, f):
        t = f / 24.
        a = gecis(f, self.vur - 2, self.vur + 3)                           # ateşin gücü: küçükten büyüğe
        g = (.55 + .45 * a + .35 * parla(f, self.vur + 2, 5., 3.)) * (1 + .06 * noise(t * 8., 1., 0, 5))
        yol = kamera_yolu(f, self.n, 1.10, 1.0, (-44, 0), shake(f, 8, 5, 3.5, self.vur))      # yavaşça geri çekilir
        ki = katman(yol, 1.)
        ayak = ki.nokta((452, 752))
        q = KH.arkadan(ayak[0], ayak[1], 470 * yol[0], f, .55 + .45 * gecis(f, -6, 9), alevden=min(1., g), ruzgar=2.2)
        ex, ey = q['el']

        img = katman(yol, .10).plaka(self.gok) * .92
        img = self.deniz.fon(img, yol)
        isik = (ex + 330, 770, 620, '#ff7d30', .52 * g)
        img = self.deniz.ciz(img, t, yol, (0, 1), isik)
        # gemi: kayalara gelirken ışığı görür, burnu açık denize döner
        gx, gy = katman(yol, .5).nokta((1390 + 3.2 * f, 706 + 9 * math.sin(t * 2.3)))
        img = D.gemi_koy(img, self.gemi, gx, gy, .84, .085 * math.sin(t * 2.3 + .8) - .05 * a, .72, .16 * a)
        img = self.deniz.ciz(img, t, yol, (2, 3), isik)
        img = isima(img, ex, ey - 60, 520, '#ff7a2c', .20 * g)

        L = katman(yol, 1.).plaka(self.kaya)
        img = img * (1 - L[..., 3:4]) + L[..., :3]
        # kayanın üstüne düşen sıcak ışık (yalnız kaya katmanına)
        yy, xx = np.arange(1080, dtype=np.float32)[:, None], np.arange(1920, dtype=np.float32)[None]
        m = np.exp(-((xx - ex - 60) / 420) ** 2 - ((yy - 760) / 130) ** 2) * L[..., 3] * .55 * g
        img = img + m[..., None] * np.float32([1., .55, .22]) * (.25 + L[..., :3].mean(-1, keepdims=True) * 1.6)
        K = q['katman']
        img = img * (1 - K[..., 3:4]) + K[..., :3]
        # elindeki ateş
        C = Cel()
        b = 215 * g * yol[0]
        flames(C, np.array([(ex - 24, ey + 6), (ex + 24, ey + 6)]), b, t, 6, n=8, rows=1, b=.17, hz=1.2, sway=.16, lean=-.34, lw=1.5)
        img = put(img, C.layer())
        img = isima(img, ex - 12, ey - b * .4, 80 + 90 * g, '#ffb458', .42 * g)
        img = put(img, embers(f, 34, 9, box=(int(ex - 50), int(ey - 200), int(ex + 50), int(ey)), wind=(-210., -70.), near=.05, size=.9, life=1.6))
        return put(img, snow(f, (380, 170, 40, 7), wind=-560., fall=210., seed=15, op=.7))
