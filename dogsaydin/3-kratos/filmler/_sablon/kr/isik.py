"""Işık paletleri.  Bir palet, sahnenin ışığını tek yerde anlatır: ışık nereden gelir, gölge hangi renge kayar, kenar ışığı ne renk.
Kahraman, eli ve bebek aynı paletten boyanır; bu yüzden sahneyle aynı resimdeymiş gibi durur.

    yon     ışığa giden yön (x sağ, y yukarı, z bize doğru)
    taban   ışık renginin boyayla çarpımı (beyaz = boya rengi değişmez)
    golge   gölge şeklinin çarpan rengi (koyu ve ışığın karşıt rengine kaymış olmalı)
    kazanc  ışığa en dönük düzlemin parlaklık çarpanı (kırmızı, yeşil, mavi)
    kenar, kenar2   sıcak kenar ışığı: ince sert çizgi ve onu saran geniş yumuşak bant
    serin, serin_g  öteki yanın hafif karşı ışığı ve gücü
    murekkep        çizgi rengi        t0, t1   gölge ve ışık düzleminin eşikleri (t0 büyürse gölge büyür)"""
import numpy as np

from motor.paint import rgb

# BURASI DEĞİŞİR: filmin ışıkları.  Yeni sahne için en yakın paleti kopyalayıp adını ve renklerini değiştirin.
ISIKLAR = dict(
    fener=dict(yon=(.80, .30, .50), taban='#ffe3bd', golge='#6d6ba6', kazanc=(1.26, 1.20, 1.06), kenar='#fff0c0', kenar2='#ffab3d',
               kenar_g=1., serin='#4f74b4', serin_g=.60, murekkep='#17131f', t0=.12, t1=.66),
    gece=dict(yon=(-.62, .55, .50), taban='#7f96c8', golge='#46558f', kazanc=(1.16, 1.20, 1.30), kenar='#c9dcff', kenar2='#6f93d6',
              kenar_g=.85, serin='#2f4680', serin_g=.45, murekkep='#0c1024', t0=.14, t1=.70),
    simsek=dict(yon=(-.70, .62, .25), taban='#dfe8ff', golge='#39457c', kazanc=(1.30, 1.32, 1.36), kenar='#ffffff', kenar2='#b9ccff',
                kenar_g=1.2, serin='#3c5596', serin_g=.4, murekkep='#0a0d1e', t0=.22, t1=.55),
    alev=dict(yon=(.35, -.30, .72), taban='#ffd2a0', golge='#6a4a74', kazanc=(1.24, 1.14, 1.0), kenar='#ffe6ae', kenar2='#ff8a2e',
              kenar_g=1.05, serin='#3c5a9c', serin_g=.6, murekkep='#1b0f16', t0=.10, t1=.62),
    oda=dict(yon=(.62, .22, .66), taban='#ffe0b8', golge='#84587a', kazanc=(1.18, 1.12, 1.02), kenar='#fff0c8', kenar2='#ffb04a',
             kenar_g=1., serin='#5a5a90', serin_g=.4, murekkep='#1e1016', t0=.18, t1=.86))

_RENKLER = ('taban', 'golge', 'kenar', 'kenar2', 'serin', 'murekkep')
_SAYILAR = ('kazanc', 'yon', 'kenar_g', 'serin_g', 't0', 't1')


def isik(ad, ad2=None, t=0.):
    """isik('fener') ya da isik('fener', 'gece', .3): iki paletin arası (ışık sönerken, şimşek çakarken)"""
    def tek(a):
        d = dict(ISIKLAR[a]) if isinstance(a, str) else dict(a)
        for q in _RENKLER:
            d[q] = rgb(d[q])
        for q in _SAYILAR:
            d[q] = np.asarray(d[q], np.float32)
        return d
    A = tek(ad)
    if ad2 is not None and t > 0:
        B = tek(ad2)
        t = float(min(1., t))
        A = {q: A[q] * (1 - t) + B[q] * t for q in _RENKLER + _SAYILAR}
    A['yon'] = np.asarray(A['yon'], float) / np.linalg.norm(A['yon'])
    A['acik'] = np.clip(1 - 1 / np.maximum(A['kazanc'], 1.), 0, .95)
    A['t0'], A['t1'], A['kenar_g'], A['serin_g'] = (float(A[q]) for q in ('t0', 't1', 'kenar_g', 'serin_g'))
    return A


def isikta(L, c, guc=1.):
    """boya renginin bu ışıktaki hali"""
    return np.clip(rgb(c) * (1 + (L['taban'] - 1) * guc), 0, 1)


def kenar_isigi(katman, L, k, guc=1., genis=24., sert=9.):
    """katmana (premultiplied RGBA) kenar ışığı: karşı yanda serin ince bant, ışık yanında geniş yumuşak bant + ince sert çizgi"""
    from motor.karakter import rim
    yx, yy = L['yon'][0], -L['yon'][1]
    n = float(np.hypot(yx, yy))
    dx, dy = (-yx / n, -yy / n) if n > 1e-3 else (0., 1.)
    g = L['kenar_g'] * guc * float(np.clip(1.25 - .5 * L['yon'][2], .4, 1.2))
    o = rim(katman, -dx * 9 * k, 1.5 * k, L['serin'], L['serin_g'] * .8 * guc, 3. * k)
    o = rim(o, dx * genis * k, dy * genis * k, L['kenar2'], .62 * g, 7 * k)
    return rim(o, dx * sert * k, dy * sert * k, L['kenar'], g, .8)
