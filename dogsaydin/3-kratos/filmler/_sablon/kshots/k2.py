"""k2  "kırk yıl tek bir ışığı beklerdin."  Mekân: kayalık, kule, deniz.  Dönen huzme "ışığı" kelimesinde tam bize bakar.
Solda yıl sayacı döner (kr/ust.py).  Kare başına yaklaşık 1 saniye."""
import math

from motor.fx_air import snow
from motor.fx_core import put
from motor.ink import Cel
from motor.kit import shake
from kr import yer_deniz as D
from kr.ortak import cached, kamera_yolu, katman, parla, isima
from kr.zaman import LEN, at


class Shot:
    id = 'k2'
    n = LEN['k2']
    finish = dict(bloom=.34, vig=.20, grain=.013)

    def setup(self):
        self.gok = cached('gok', D.gok)
        self.kule = cached('kule', D.kule)
        self.deniz = D.Deniz()
        self.bak = at('k2', 1, 'ışığı') + 1                          # huzmenin bize baktığı kare
        self.dalga = (at('k2', 1, 'tek'), at('k2', 1, 'bekler'))     # dalganın kayaya çarptığı kareler

    def frame(self, f):
        t = f / 24.
        yol = kamera_yolu(f, self.n, 1.02, 1.15, (54, -26), shake(f, 7, 3, 3., self.dalga[0]) + shake(f, 7, 4, 3., self.dalga[1]))
        kk = katman(yol, .55)
        img = katman(yol, .10).plaka(self.gok)
        img = self.deniz.fon(img, yol)
        lx, ly = kk.nokta(D.LAMBA)
        faz = math.pi / 2 + 2.9 * (f - self.bak) / 24.               # saniyede yarım turdan biraz az döner
        parlak = parla(f, self.bak, 5., 3.)
        lamba = (lx, ly + 330, 420, '#ffcf80', .55 * parlak + .10)
        img = self.deniz.ciz(img, t, yol, (0, 1), lamba)
        L = kk.plaka(self.kule)
        img = img * (1 - L[..., 3:4]) + L[..., :3] * (1 + .15 * parlak)
        C = Cel()                                                    # köpük: kayanın önünde, öndeki dalgaların arkasında
        for i, (t0, x, b) in enumerate(((self.dalga[0], 905, 84), (self.dalga[1], 1590, 92))):
            px, py = kk.nokta((x, 792))
            D.carpma(C, f, px, py, b, 40 + i, t0, 1.1)
        q = C.layer()
        img = img * (1 - q[..., 3:4]) + q[..., :3]
        img = D.donen_huzme(img, lx, ly, faz, t)
        img = self.deniz.ciz(img, t, yol, (2, 3, 4), lamba)
        img = isima(img, lx, ly, 130, '#ffc670', .30)
        return put(img, snow(f, (300, 130, 26, 4), wind=-420., fall=170., seed=8, op=.6))
