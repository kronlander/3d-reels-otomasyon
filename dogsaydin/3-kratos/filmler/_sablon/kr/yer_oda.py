"""MEKÂN 2: kulenin içindeki oda.  Taş duvar, yuvarlak pencere (dışarısı ayrı katman, içinden huzme geçer), raf, askıda ceket, küçük masada lamba.
plaka() premultiplied RGBA verir: pencerenin içi saydamdır, arkasına gök konur.  İki ışık vardır: sağdaki lambanın sıcağı, pencerenin soğuğu."""
import math

import numpy as np

from motor.ink import Cel, spl
from motor.kit import outline
from motor.paint import rgb, f32, fbm, smooth, repaint, mottle, grid
from kr.kahraman import TASARIM
from kr.ortak import M, PW, PH, cached, karis

# BURASI DEĞİŞİR
RENK = dict(tas='#8a7468', tas_koyu='#3a2a30', derz='#241820', zemin='#6a4530', ahsap='#7a4c2c', ahsap_koyu='#3c2218', demir='#2a2630',
            sicak='#ffb765', soguk='#6f94d8', murekkep='#170d14')
PENCERE = (560., 330., 150.)                                          # orta x, orta y, yarıçap (ekran tasarımı)
LAMBA = (1560., 560.)                                                 # lambanın alevi


def _p(q):
    return np.asarray(q, float) + M


def _yuvar(x, y, rx, ry=None, n=48):
    a = np.linspace(0, 2 * math.pi, n)[:-1]
    return np.c_[x + rx * np.cos(a), y + (rx if ry is None else ry) * np.sin(a)]


def plaka():
    """önbellekteki oda.  Askıdaki ceketin rengi TASARIM'dan gelir; parametre olarak verildiği için renk değişince oda da yeniden boyanır"""
    return cached('oda', oda, TASARIM['giysi_renk'], TASARIM['baslik_renk'])


def oda(giysi, baslik):
    X, Y = grid(PH, PW)
    X, Y = X - M, Y - M
    zy = 850.                                                         # zemin çizgisi
    C = Cel(PW, PH)
    C.fill(_p([(-90, -90), (2010, -90), (2010, zy), (-90, zy)]), RENK['tas'])
    r = np.random.default_rng(4)
    tas = []
    y = -70.
    sira = 0
    while y < zy:                                                     # taş örgü: kule yuvarlak olduğu için sıralar hafif kavisli
        h = r.uniform(62, 84)
        x = -90. - (sira % 2) * 60
        while x < 2010:
            w = r.uniform(96, 190)
            kv = lambda x_: 22 * ((x_ - 960) / 960.) ** 2 * (1 if y > 400 else -1) * abs(y - 400) / 400.
            q = [(x + 5, y + 5 + kv(x)), (x + w - 5, y + 5 + kv(x + w)), (x + w - 5, y + h - 5 + kv(x + w)), (x + 5, y + h - 5 + kv(x))]
            q = np.array(q) + r.uniform(-5, 5, (4, 2))
            t = float(r.uniform(-.16, .16))
            C.fill(_p(spl(q, True, n=5)), np.clip(rgb(RENK['tas']) * (1 + t) + np.array([.01, 0, -.01]) * r.normal(), 0, 1))
            tas.append(q)
            x += w
        y += h
        sira += 1
    C.fill(_p([(-90, zy), (2010, zy), (2010, 1230), (-90, 1230)]), RENK['zemin'])
    for i in range(9):                                                # döşeme tahtaları: kaçış noktasına
        a, b = -500 + i * 370, 330 + i * 160
        C.line(_p([(b, zy), (a, 1240)]), 4, RENK['ahsap_koyu'], taper=(0, 0), seed=i)
    px, py, pr = PENCERE
    C.fill(_p(_yuvar(px, py, pr + 44)), karis(RENK['tas'], '#ffffff', .12))              # pencere çerçevesinin taşı
    duvar = C
    C = Cel(PW, PH)                                                   # eşyalar ayrı katman: taş çizgileri üstlerinden geçmesin
    # raf ve üstündekiler
    C.fill(_p([(1130, 330), (1480, 330), (1480, 352), (1130, 352)]), RENK['ahsap'])
    for x, w, h, c in ((1150, 34, 92, '#6a3a34'), (1188, 26, 104, '#3f5a6a'), (1218, 30, 86, '#8a6a34'), (1252, 24, 98, '#4a4a3a')):
        C.fill(_p([(x, 330), (x + w, 330), (x + w, 330 - h), (x, 330 - h)]), c)
    C.fill(_p(spl([(1350, 330), (1336, 290), (1352, 262), (1392, 262), (1410, 290), (1396, 330)], True, (0, 5), n=6)), '#4f7a78')              # şişe
    C.fill(_p([(1360, 264), (1384, 264), (1380, 226), (1364, 226)]), '#4f7a78')
    # askıdaki ceket ve şapka: kahramanın eşyası
    cx, cy = 1790, 290
    C.fill(_p(spl([(cx - 46, cy + 40), (cx - 92, cy + 90), (cx - 108, cy + 300), (cx - 96, cy + 420), (cx, cy + 436), (cx + 96, cy + 420), (cx + 108, cy + 300), (cx + 92, cy + 90), (cx + 46, cy + 40)], True, n=8)), giysi)
    C.fill(_p(spl([(cx - 118, cy + 40), (cx - 60, cy + 6), (cx + 60, cy + 6), (cx + 118, cy + 40), (cx + 60, cy + 62), (cx - 60, cy + 62)], True, n=8)), baslik)
    C.fill(_p(spl([(cx - 64, cy + 24), (cx - 56, cy - 26), (cx, cy - 50), (cx + 56, cy - 26), (cx + 64, cy + 24)], True, (0, 4), n=8)), baslik)
    # masa ve lambanın gövdesi
    lx, ly = LAMBA
    C.fill(_p([(lx - 190, 700), (lx + 190, 700), (lx + 176, 734), (lx - 176, 734)]), RENK['ahsap'])
    for x in (lx - 150, lx + 128):
        C.fill(_p([(x, 734), (x + 24, 734), (x + 16, 1010), (x + 4, 1010)]), RENK['ahsap'])
    C.fill(_p(spl([(lx - 44, 700), (lx - 50, 668), (lx - 26, 640), (lx + 26, 640), (lx + 50, 668), (lx + 44, 700)], True, (0, 5), n=6)), '#b9853c')
    C.fill(_p([(lx - 20, 642), (lx + 20, 642), (lx + 14, 616), (lx - 14, 616)]), '#8a5a2a')
    # boya sırasında ışık: lambadan sıcak, pencereden soğuk, köşelerde karanlık
    n = fbm(PH, PW, (160, 60, 22), (1, .5, .3), 5)
    ds = np.sqrt((X - lx) ** 2 + ((Y - ly) * 1.15) ** 2)
    sic = 1 / (1 + (ds / 430.) ** 2)
    dp = np.sqrt((X - px) ** 2 + (Y - py) ** 2)
    sog = np.exp(-(np.maximum(dp - pr, 0) / 190.) ** 1.3) * .55 + .35 * np.exp(-(((X - px - .45 * (Y - py)) / 170.) ** 2)) * smooth(zy - 30, zy + 40, Y)

    def boya(C, guc, seed):
        """düz renkleri ışıklandırır ve fırça darbeleriyle yeniden boyar"""
        L = C.rgba()
        a = L[..., 3]
        g = np.where(a[..., None] > .02, L[..., :3] / np.maximum(a, 1e-3)[..., None], rgb(RENK['tas_koyu']))
        isi = (.13 + guc * sic * (1 + .10 * n))[..., None] * rgb(RENK['sicak']) + sog[..., None] * rgb(RENK['soguk']) * .8 + rgb('#3a3048') * .22
        g = (g * isi).astype(f32)
        g = repaint(g, (12, 6, 3.4), seed=seed, lab=(a > .5).astype(np.int32), thr=(0, .012, .012), jit=(.006, .02, .022), dry=.18) * .9 + g * .1
        return mottle(g, .03, seed + 3), a[..., None]
    g = boya(duvar, 1.25, 6)[0]
    # mürekkep
    D = Cel(PW, PH)
    ink = RENK['murekkep']
    for i, q in enumerate(tas):
        if r.random() < .85:
            s = spl(q, True, n=4)
            j = int(r.integers(0, 8))
            D.line(_p(np.roll(s, -j, 0)[:int(len(s) * r.uniform(.35, .8))]), r.uniform(1.6, 2.8), ink, taper=(.3, .5), seed=i, alpha=.55)
    D.line(_p([(-90, zy), (2010, zy)]), 4., ink, taper=(0, 0), seed=2)
    q = D.rgba()
    g = g * (1 - q[..., 3:4]) + q[..., :3]
    for dx, dy, gu in ((-26, 16, .55),):                              # eşyaların duvara düşen gölgesi: lambadan uzağa
        m = np.roll(C.rgba()[..., 3], (dy, dx), (0, 1))
        g = g * (1 - gu * m[..., None] * (1 - rgb('#4a3040')))
    e, ae = boya(C, .74, 8)
    g = g * (1 - ae) + e * ae
    D = Cel(PW, PH)
    outline(D, _p(_yuvar(px, py, pr + 44)), 4., ink, 3)
    for k in range(14):                                               # pencere taşları
        t = 2 * math.pi * k / 14
        D.line(_p([(px + (pr + 2) * math.cos(t), py + (pr + 2) * math.sin(t)), (px + (pr + 43) * math.cos(t), py + (pr + 43) * math.sin(t))]), 2.4, ink, taper=(0, .2), seed=k)
    for q in ([(1130, 330), (1480, 330), (1480, 352), (1130, 352)], [(lx - 190, 700), (lx + 190, 700), (lx + 176, 734), (lx - 176, 734)]):
        outline(D, _p(q), 3.6, ink, 5)
        D.line(_p([(q[0][0] + 8, q[0][1] + 5), (q[1][0] - 8, q[1][1] + 5)]), 2.2, '#ffcf8a', taper=(.2, .2), seed=6, alpha=.6)
    for x, w, h in ((1150, 34, 92), (1188, 26, 104), (1218, 30, 86), (1252, 24, 98)):
        outline(D, _p([(x, 330), (x + w, 330), (x + w, 330 - h), (x, 330 - h)]), 2.8, ink, x)
    outline(D, _p(spl([(1350, 330), (1336, 290), (1352, 262), (1360, 262), (1364, 226), (1380, 226), (1384, 262), (1392, 262), (1410, 290), (1396, 330)], True, (0, 9), n=6)), 3., ink, 8)
    outline(D, _p(spl([(cx - 46, cy + 62), (cx - 92, cy + 90), (cx - 108, cy + 300), (cx - 96, cy + 420), (cx, cy + 436), (cx + 96, cy + 420), (cx + 108, cy + 300), (cx + 92, cy + 90), (cx + 46, cy + 62)], n=8)), 3.8, ink, 9, closed=False)
    outline(D, _p(spl([(cx - 118, cy + 40), (cx - 60, cy + 6), (cx + 60, cy + 6), (cx + 118, cy + 40), (cx + 60, cy + 62), (cx - 60, cy + 62)], True, n=8)), 3.4, ink, 10)
    D.line(_p(spl([(cx - 64, cy + 24), (cx - 56, cy - 26), (cx, cy - 50), (cx + 56, cy - 26), (cx + 64, cy + 24)], n=8)), 3.4, ink, seed=11)
    for x in (-40, 6, 52):
        D.line(_p(spl([(cx + x, cy + 110), (cx + x * 1.2 + 6, cy + 260), (cx + x * 1.3, cy + 410)])), 2.6, ink, taper=(.3, .4), seed=12 + x, alpha=.7)
    outline(D, _p(spl([(lx - 44, 700), (lx - 50, 668), (lx - 26, 640), (lx + 26, 640), (lx + 50, 668), (lx + 44, 700)], True, (0, 5), n=6)), 3.2, ink, 14)
    outline(D, _p([(lx - 20, 642), (lx + 20, 642), (lx + 14, 612), (lx - 14, 612)]), 3., ink, 15)
    q = D.rgba()
    g = g * (1 - q[..., 3:4]) + q[..., :3]
    ac = np.clip((dp - pr) / 1.5 + .5, 0, 1).astype(f32)               # pencerenin içi saydam
    for k in (0, 1):                                                  # pencere kayıtları (artı biçiminde demir)
        s = np.abs((X - px) if k == 0 else (Y - py))
        b = np.clip((7 - s) + .5, 0, 1) * (dp < pr + 2)
        g = g * (1 - b[..., None]) + rgb(RENK['demir']) * b[..., None]
        ac = np.maximum(ac, b)
    return np.dstack([g * ac[..., None], ac]).astype(f32)


def lamba_cami(cam, t, guc=1.):
    """masadaki lambanın alevi ve camı -> (Cel katmanı, alevin ekrandaki yeri)"""
    from motor.fx_fire import flames
    x, y = cam.nokta(LAMBA)
    z = cam.z
    C = Cel()
    cam_ = spl(np.array([(-15, 56), (-27, 24), (-25, -10), (-13, -46), (-13, -78), (13, -78), (13, -46), (25, -10), (27, 24), (15, 56)]) * z + [x, y], True, (0, 4, 5, 9), n=6)
    C.fill(cam_, '#ffd99a', .22)
    flames(C, np.array([(x - 9 * z, y + 48 * z), (x + 9 * z, y + 48 * z)]), 78 * z * guc, t, 4, n=2, rows=1, b=.16, hz=1.1, sway=.05, lw=1.2, spread=.04,
           pal=dict(rim='#f08a2a', body='#ffb03a', amber='#ffc85a', hot='#ffe9a0', core='#fffbe6', ink='#7a3410', dark='#2a0507', maroon='#5c0c0a'))
    C.line(cam_, 2.6 * z, '#2a1a18', taper=(0, 0), seed=3, alpha=.85)
    C.line(spl(np.array([(-18, 20), (-17, -8), (-8, -42)]) * z + [x, y]), 3 * z, '#fff6e0', taper=(.3, .3), seed=4, alpha=.7)
    return C.layer(), (x, y + 14 * z)
