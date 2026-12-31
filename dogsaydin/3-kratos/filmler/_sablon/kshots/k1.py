"""k1  "Fener bekçisi olarak doğsaydın,"  Kahraman karanlıktan çıkar: önce şimşekte siluet, sonra adı çarpar, en son fenerin ışığı yüzünü tarar.
Solda isim kartı için boş gökyüzü kalır (kart kr/ust.py'de).  Kare başına yaklaşık 1,5 saniye; yavaş olan kahramanın kendisi."""
import math

import numpy as np

from motor.bolt import storm
from motor.fx_air import snow
from motor.fx_core import put
from motor.kit import shake
from kr import kahraman as KH
from kr import yer_deniz as D
from kr.isik import isik
from kr.ortak import cached, gecis, kamera_yolu, katman, parla
from kr.zaman import LEN, at


class Shot:
    id = 'k1'
    n = LEN['k1']
    finish = dict(bloom=.36, vig=.26, grain=.013)                   # motor.comp.finish ayarları

    def setup(self):
        self.gok = cached('gok', D.gok)
        self.deniz = D.Deniz()
        self.ad = at('k1', 0, 'bekçi')                               # BURASI DEĞİŞİR: vuruşların bağlı olduğu kelimeler
        self.isik = at('k1', 0, 'doğsaydın')

    def frame(self, f):
        simsek = max(parla(f, 2, 4.), .75 * parla(f, self.ad, 4.))    # biri açılışta, biri isim çarparken
        vur = gecis(f, self.isik - 9, self.isik)                     # fener ışığı yüzüne gelir
        sars = shake(f, 16, 1, 3., 2) + shake(f, 22, 2, 3.5, self.ad)
        yol = kamera_yolu(f, self.n, 1.0, 1.085, (26, -8), sars)
        t = f / 24.

        # 1 uzak: gök, şimşek, deniz
        img = katman(yol, .10).plaka(self.gok) * (.62 + .75 * simsek)
        b = storm(f, (1010, -20), (820, 560), 11., 4, 1, 6)
        if b is not None:
            img = put(img, b)
        img = self.deniz.fon(img, yol)
        img = self.deniz.ciz(img, t, yol, (0, 1, 2, 3)) * (.80 + .35 * simsek)

        # 2 fenerin huzmesi: sağ üstten girer, kahramanın üstünden geçer
        aci = math.radians(172 - 26 * vur)
        img = img + D.huzme(2060, -30, aci, .55 * vur, .16, 2600, .25, t)[..., None] * np.float32([1., .86, .58])

        # 3 kahraman: önce siluet (parlaklik düşük), sonra ışıkta
        L = isik('gece', 'simsek', min(1., simsek)) if simsek > vur else isik('gece', 'fener', vur)
        x, y = katman(yol, 1.).nokta((1360, 470))
        e = gecis(f, 6, self.isik)
        d = KH.ciz(x, y, 262 * yol[0], yaw=-.52 + .24 * e, pitch=.10 - .12 * e, roll=-.03, f=f, ifd='kararli', isik_=L,
                   bak=(-.03 + .045 * e, 0.), kirp=parla(f, self.isik - 6, 1.6, 2.))
        img = KH.koy(img, d, parlaklik=.30 + .70 * max(min(1., simsek), vur))
        if vur > .01:                                                # ışık yüzüne vurunca çevresi de parlar
            img = img + D.huzme(2060, -30, aci, .22 * vur, .16, 2600, .25, t)[..., None] * np.float32([1., .80, .50])

        # 4 ön: rüzgârda savrulan kar
        return put(img, snow(f, (380, 170, 44, 7), wind=-620., fall=230., seed=3, op=.75))
