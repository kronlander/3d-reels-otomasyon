"""Karakter sayfası: filmde yer almaz, tasarımı kontrol etmek içindir.
    python tools/still.py sayfa 0 --film <film> --raw        dört duruş + bir yakın yüz     (kare 1: ışıklar, kare 2: ifadeler)"""
import numpy as np

from motor import W, H
from motor.paint import rgb, f32
from kr import kahraman as KH


class Shot:
    id = 'sayfa'
    n = 3
    finish = {}

    def setup(self):
        pass

    def frame(self, f):
        img = np.empty((H, W, 3), f32)
        img[:] = rgb('#56607a')
        if f == 0:
            isler = [(230, 330, 130, dict(yaw=-.55)), (620, 330, 130, dict(yaw=0.)), (1010, 330, 130, dict(yaw=.55)), (230, 850, 130, dict(yaw=.25, pitch=.22, ifd='haykir')),
                     (620, 850, 130, dict(yaw=-.30, pitch=-.15, ifd='kaygi')), (1500, 600, 300, dict(yaw=.22, ifd='kararli'))]
        elif f == 1:
            isler = [(330 + 640 * i, 330 + 540 * j, 165, dict(yaw=-.25, isik_=a)) for j in range(2) for i, a in enumerate((('fener', 'gece', 'simsek'), ('alev', 'oda', 'fener'))[j])]
        else:
            isler = [(250 + 475 * i, 330 + 540 * j, 150, dict(yaw=.18, ifd=a, govde=False)) for j in range(2)
                     for i, a in enumerate((('sakin', 'kararli', 'kaygi', 'huzun'), ('ofke', 'haykir', 'gulumse', 'kapali'))[j])]
        for x, y, s, kw in isler:
            d = KH.ciz(x, y, s, **kw)
            kes = np.zeros((H, W, 1), f32)                                          # her duruş kendi çerçevesinde kalsın
            kes[max(0, int(y - 2.2 * s)):int(y + 1.65 * s), max(0, int(x - 1.55 * s)):int(x + 1.55 * s)] = 1
            if s >= 300:
                kes[:] = 0
                kes[:, int(x - 1.05 * s):] = 1
            d['katmanlar'] = [q * kes for q in d['katmanlar']]
            img = KH.koy(img, d)
        return img
