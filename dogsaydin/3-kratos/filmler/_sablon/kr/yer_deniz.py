"""MEKÂN 1: fırtınalı deniz, kayalık, fener kulesi, gemi.  Her parça ayrı bir plakadır (guaj gibi boyanır, cache/ içinde saklanır);
çekimler onları farklı derinlikte kaydırarak üst üste koyar.  Hareket eden her şey (dalga, ışık huzmesi, gemi) her karede hesaplanır.

YENİ MEKÂN İÇİN: bu dosyayı kopyalayın, gok() ve kule() gibi plaka işlevlerini kendi mekânınıza göre yeniden yazın.  Sıra hep aynıdır:
    1. Cel ile düz renkli şekiller   2. repaint ile fırça darbeleri   3. mürekkep çizgileri   4. cached(...) ile sakla"""
import math

import cairo
import cv2
import numpy as np

from motor import W, H, clouds
from motor.fx_break import smoke_burst
from motor.fx_core import noise
from motor.ink import Cel, spl
from motor.kit import outline
from motor.paint import rgb, f32, ramp, fbm, smooth, repaint, mottle, grid
from kr.ortak import cached, M, PW, PH, karis, boya_ve_ciz, kirik, kaya_ciz

# BURASI DEĞİŞİR: mekânın renkleri
RENK = dict(gok=('#0b1228', '#172445', '#2f4870', '#5b7a9c'),          # tepeden ufka
            bulut=('#5f779c', '#34486f', '#1d2a4c', '#111a35'), bulut_isik='#a9c2e0',
            deniz=('#8fbcc0', '#3f8092', '#1e4c68', '#122e4a', '#0a1a30'), kopuk='#e3f0f2',
            kaya=('#6f7f99', '#3b4763', '#1f2740', '#10152a'), kar='#dfe8f5',
            kule='#e9e4da', kule_serit='#b3372e', kule_golge='#5a628e', cati='#7c2a2c', demir='#1c2236',
            lamba='#ffd98a', lamba_cekirdek='#fff6dc', murekkep='#0c1022')
UFUK = 640.                                                           # ufuk çizgisi (ekran tasarımında y)


# ---------------------------------------------------------------------------------------------------------------- gök
def gok(seed=5):
    """fırtına göğü: koyu tavan, ufka doğru açılan ışık, üst üste bulut kümeleri -> (PH, PW, 3)"""
    X, Y = grid(PH, PW)
    n = fbm(PH, PW, (380, 140), (1, .5), seed, aspect=2.6)
    img = ramp(np.clip((Y + 26 * n - M) / UFUK, 0, 1.2), [(0, RENK['gok'][0]), (.45, RENK['gok'][1]), (.80, RENK['gok'][2]), (1.0, RENK['gok'][3]), (1.2, RENK['gok'][2])])
    S = clouds.Sky(PH, PW, img, light=(.55, -.45, .30), seed=seed)
    T = RENK['bulut']
    uzak = tuple(karis(a, RENK['gok'][2], .35) for a in T)
    for x, w, h, sd in ((250, 800, 250, 2), (1500, 1000, 300, 6)):
        S.bank(x + M, UFUK + 12 + M, w, h, uzak, RENK['gok'][3], seed=sd, detail=.8, tiers=2, rim=RENK['bulut_isik'], rim_amt=.7, lit=.12, half=.28)
    alt = S.paint(3, amt=.85)
    D = clouds.Sky(PH, PW, rgb(RENK['gok'][0]), light=(.45, -.75, .40), seed=seed + 4, layered=True)       # tavandan sarkan bulutlar: düz çizilip ters çevrilir
    for x, w, h, sd in ((240, 1000, 400, 11), (1240, 1050, 350, 12), (1960, 900, 450, 14), (700, 900, 220, 15)):
        D.bank(x + M, PH + 30, w, h, T, RENK['gok'][0], seed=sd, detail=.7, tiers=2, levels=2, pool=0., lit=.10, half=.26, rim=RENK['bulut_isik'], rim_amt=.55)
    L = D.layer(D.paint(5, amt=.8))[::-1]
    return alt * (1 - L[..., 3:4]) + L[..., :3]


# ---------------------------------------------------------------------------------------------------------------- deniz
SERIT_EN = PW + 1500                                                  # şerit ekrandan geniştir: çekim boyunca akar
#         tepe y  genlik dalga  hız  boy  derinlik  koyuluk          (uzaktan yakına)
SERITLER = ((652, 9, 150, 26, 170, .30, .62), (684, 17, 230, 44, 210, .45, .46), (736, 30, 340, 70, 270, .65, .26), (816, 48, 500, 105, 350, .95, .10), (930, 70, 720, 150, 420, 1.35, .0))


def serit(i):
    """bir dalga şeridi: sivri tepeler, altına doğru koyulaşan su, tepede köpük -> premultiplied RGBA (boy + 160, SERIT_EN)"""
    _, A, lam, _, boy, _, koyu = SERITLER[i]
    h, w = boy + 160, SERIT_EN
    r = np.random.default_rng(70 + i)
    x = np.arange(w, dtype=f32)
    yc = np.zeros(w)
    for q, (a, l) in enumerate(((1., lam), (.45, lam * .43), (.22, lam * .19))):
        s = 1 - np.abs(np.sin(math.pi * x / l + r.uniform(0, 6)))                  # sivri tepe, yayvan çukur
        yc += a * A * s ** (1.5 if q == 0 else 1.2) * (.72 + .28 * np.sin(x / l * .8 + q))
    yc = 130 - yc
    Y = np.arange(h, dtype=f32)[:, None]
    d = Y - yc[None].astype(f32)
    n = fbm(h, w, (46 + 8 * i, 18 + 3 * i, 7 + i), (1, .6, .35), 30 + i, aspect=3.6)
    c = RENK['deniz']
    img = ramp(np.clip((d + 7 * n * (1 + i * .5)) / boy, 0, 1), [(0, c[0]), (.05 + .01 * i, c[1]), (.22, c[2]), (.55, c[3]), (1, c[4])])
    kp = smooth(1.15, 1.75, n) * smooth(.62, .10, d / boy) * .55
    img = img + (rgb(RENK['kopuk']) - img) * kp[..., None]
    img = img + (rgb(RENK['gok'][2]) - img) * koyu                                 # uzak şerit havaya karışır
    egim = np.arctan(np.gradient(yc))[None] * np.exp(-np.clip(d, 0, None) / (1.6 * A + 20)) + .10 * n
    img = repaint(img.astype(f32), (9 + i, 5, 2.6), seed=40 + i, angle=egim.astype(f32), thr=(0, .012, .014), aspect=6., jit=(.005, .018, .02), dry=.16)
    a = np.clip(d + .5, 0, 1)
    out = np.dstack([img * a[..., None], a]).astype(f32)
    C = Cel(w, h)                                                                  # tepe köpüğü: kırık kırık açık çizgiler, altında ince mürekkep
    P = np.c_[x, yc][::3]
    k = .5 + .22 * i
    dik = np.abs(np.gradient(P[:, 1]))
    j = 0
    while j < len(P) - 8:
        m = int(r.integers(10, 44))
        q = P[j:j + m]
        if len(q) > 6 and dik[j:j + m].mean() > .18 and r.random() < .85:
            C.line(q + [0, 1.5 * k], r.uniform(2.5, 6.5) * k, RENK['kopuk'], taper=(.3, .5), press=.6, seed=j, alpha=.95 * (1 - koyu * .8))
            if i > 1 and r.random() < .7:
                C.line(q[len(q) // 3:] + [5 * k, r.uniform(8, 20) * k], r.uniform(1.4, 3.2) * k, RENK['kopuk'], taper=(.3, .7), press=.6, seed=j + 5, alpha=.55 * (1 - koyu))
        j += m
    C.line(P, 1.5 * k, RENK['murekkep'], taper=(0, 0), press=.5, seed=9, alpha=.55 * (1 - koyu))
    L = C.rgba()
    return out * (1 - L[..., 3:4]) + L


class Deniz:
    """hareketli deniz.  D = Deniz(); D.ciz(img, t, yol, (0, 1, 2)) istenen şeritleri uzaktan yakına çizer.
    ufuk: denizin ufku ekranda kaçıncı pikselde (tasarımda 640); boy: dalga yüksekliği çarpanı"""

    def __init__(self, ufuk=UFUK):
        self.S = [cached('dalga%d' % i, serit, i) for i in range(len(SERITLER))]
        self.kay = ufuk - UFUK
        self.uzak = cached('denizuzak', uzak_deniz)

    def fon(self, img, yol):
        """ufkun altındaki uzak su (dalga şeritlerinin arkası)"""
        from kr.ortak import katman
        cam = katman(yol, .25)
        L = cam.plaka(np.roll(self.uzak, int(self.kay), 0))
        return img * (1 - L[..., 3:4]) + L[..., :3]

    def ciz(self, img, t, yol, hangi=(0, 1, 2, 3, 4), isik=None):
        """t saniye; yol = kamera_yolu(...); isik = (x, y, r, renk, güç): suya düşen ışık lekesi"""
        z, dx, dy = yol
        for i in hangi:
            y0, A, lam, hiz, boy, k, _ = SERITLER[i]
            S = self.S[i]
            zk = 1 + (z - 1) * k
            ys = (y0 + self.kay - H / 2 - dy * k) * zk + H / 2 - 130 * zk                  # şeridin üst kenarı ekranda
            a, b = max(0, int(ys) - int(A) - 4), min(H, int(ys + S.shape[0] * zk) + int(A) + 4)
            if b <= a:
                continue
            X = np.arange(W, dtype=f32)[None]
            Y = np.arange(a, b, dtype=f32)[:, None]
            sx = (X - W / 2) / zk + W / 2 + dx * k + 700 + hiz * t
            dal = A * (.42 * np.sin(sx * 2 * math.pi / (lam * 2.7) - 1.5 * t + i) + .24 * np.sin(sx * 2 * math.pi / (lam * 1.3) + 1.1 * t + 2 * i))      # kabarıp inme
            sy = (Y - ys) / zk + dal
            mx = np.broadcast_to(np.mod(sx, SERIT_EN - 1), sy.shape).astype(f32)
            L = cv2.remap(S, mx, sy.astype(f32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
            alt = (sy > S.shape[0] - 2)[..., None]                                       # şerit biterse altı düz su kalır
            L = np.where(alt, np.r_[rgb(RENK['deniz'][4]), 1.].astype(f32), L)
            c = L[..., :3]
            if isik is not None:                                                       # suya düşen ışık: parlak yerler daha çok alır
                x_, y_, r_, renk, g = isik
                m = np.exp(-((X - x_) / r_) ** 2 - ((Y - y_) / (r_ * .8)) ** 2) * g
                lum = c.mean(-1, keepdims=True)
                c = c + m[..., None] * (.05 * L[..., 3:4] + 1.5 * lum ** 1.4) * rgb(renk)
            img[a:b] = img[a:b] * (1 - L[..., 3:4]) + c
        return img


def uzak_deniz():
    X, Y = grid(PH, PW)
    n = fbm(PH, PW, (60, 20, 7), (1, .6, .4), 3, aspect=7.)
    v = np.clip((Y - UFUK - M) / 170., 0, 1)
    img = ramp(v, [(0, karis(RENK['gok'][3], RENK['deniz'][1], .45)), (.25, karis(RENK['deniz'][1], RENK['gok'][2], .4)), (1, RENK['deniz'][3])])
    img = img * (1 + .10 * n[..., None])
    img = repaint(img.astype(f32), (7, 3.5), seed=8, angle=np.zeros((PH, PW), f32), aspect=9., thr=(0, .012))
    a = smooth(UFUK + M - 1.5, UFUK + M + 1.5, Y)
    return np.dstack([img * a[..., None], a])


# ---------------------------------------------------------------------------------------------------------------- kaya ve kule
def _pay(P):
    return np.asarray(P, float) + M


KULE = dict(x=1230., alt=612., ust=236., en_alt=58., en_ust=38.)       # kulenin yeri; lambanın ortası (x, ust - 34)
LAMBA = (KULE['x'], KULE['ust'] - 34.)


def kule():
    """kayalık + kırmızı beyaz çizgili fener kulesi + bekçinin evi -> premultiplied RGBA plaka"""
    x, ya, yu, wa, wu = (KULE[q] for q in ('x', 'alt', 'ust', 'en_alt', 'en_ust'))
    C = Cel(PW, PH)
    adaP = kirik(_pay([(800, 780), (838, 726), (905, 700), (948, 660), (1010, 648), (1062, 622), (1130, 612), (1330, 606), (1392, 634), (1440, 640), (1476, 682), (1545, 706),
                       (1592, 752), (1660, 780), (1660, 900), (800, 900)]), 4, 8., 22.)
    kaya_ciz(C, adaP, 11, RENK['kaya'], kar=1.)

    def g(y):
        return wu + (wa - wu) * ((y - yu) / (ya - yu)) ** 1.25                      # aşağı doğru genişleyen gövde
    ys = np.linspace(yu, ya, 40)
    G = _pay(np.vstack([np.c_[x - np.array([g(y) for y in ys]), ys], np.c_[x + np.array([g(y) for y in ys]), ys][::-1]]))
    C.fill(G, RENK['kule'])
    C.clip(G)
    for i in range(2):                                                              # çizgiler: alttan üste kavis yapar
        y0, y1 = yu + 74 + i * 150, yu + 142 + i * 156
        u = np.linspace(-1, 1, 20)
        C.fill(_pay(np.vstack([np.c_[x + u * (g(y0) + 3), y0 + 9 * (1 - u * u)], np.c_[x + u * (g(y1) + 3), y1 + 11 * (1 - u * u)][::-1]])), RENK['kule_serit'])
    kol = [(x - 90, yu - 5), (x - .30 * wu, yu - 5), (x - .34 * wa, ya + 5), (x - 90, ya + 5)]
    C.ctx.set_operator(cairo.OPERATOR_MULTIPLY)
    C.fill(_pay(kol), RENK['kule_golge'])                                           # gölge yanı
    C.fill(_pay([(x - .62 * wu, yu), (x - .72 * wa, ya), (x - 90, ya), (x - 90, yu)]), RENK['kule_golge'], .5)
    C.fill(_pay([(x - 90, yu), (x + 90, yu), (x + 90, yu + 26), (x - 90, yu + 34)]), RENK['kule_golge'], .8)     # balkonun gölgesi
    C.ctx.set_operator(cairo.OPERATOR_OVER)
    C.unclip()
    pencereler = [(x + 8, yu + 178, 9, 17), (x + 2, yu + 300, 10, 18)]
    for px, py, w, h in pencereler:
        C.fill(_pay([(px - w, py - h), (px + w, py - h), (px + w, py + h), (px - w, py + h)]), RENK['lamba'])
    C.fill(_pay([(x - 13, ya + 4), (x - 13, ya - 40), (x - 8, ya - 50), (x + 8, ya - 50), (x + 13, ya - 40), (x + 13, ya + 4)]), '#5a2f20')
    # ev
    ev = [(1010, 646), (1010, 574), (1128, 574), (1128, 632)]
    C.fill(_pay(ev), karis(RENK['kule'], RENK['kule_golge'], .45))
    C.fill(_pay([(1092, 632), (1092, 574), (1128, 574), (1128, 632)]), RENK['kule'])
    C.fill(_pay([(996, 580), (1030, 528), (1112, 528), (1142, 580)]), RENK['cati'])
    C.fill(_pay([(996, 580), (1030, 528), (1112, 528), (1117, 540), (1036, 543), (1012, 580)]), RENK['kar'])
    C.fill(_pay([(1092, 536), (1092, 506), (1110, 506), (1110, 536)]), '#6b5a5a')
    C.fill(_pay([(1040, 596), (1066, 596), (1066, 622), (1040, 622)]), RENK['lamba'])

    def cizgi(D):
        ink = RENK['murekkep']
        outline(D, adaP, 3.4, ink, 5)
        r = np.random.default_rng(8)
        for i in range(46):                                                          # çatlaklar
            c = _pay([r.uniform(840, 1620), r.uniform(650, 850)])
            D.line(np.cumsum(np.vstack([c, r.normal(0, 1, (4, 2)) * [9, 12] + [3, 9]]), 0), r.uniform(1.2, 2.6), ink, taper=(.2, .7), seed=i, alpha=.7)
        outline(D, G, 3.6, ink, 6)
        D.line(G[42:78] + [-5, 0], 3.0, '#fff4d8', taper=(.2, .2), seed=3, alpha=.8)   # ışık alan kenar
        for px, py, w, h in pencereler:
            q = _pay([(px - w, py - h), (px + w, py - h), (px + w, py + h), (px - w, py + h)])
            outline(D, q, 2.2, ink, 7)
            D.line(_pay([(px, py - h), (px, py + h)]), 1.6, ink, taper=(0, 0))
        for q in (ev, [(996, 580), (1030, 528), (1112, 528), (1142, 580)], [(1040, 596), (1066, 596), (1066, 622), (1040, 622)], [(1092, 530), (1092, 506), (1110, 506), (1110, 530)]):
            outline(D, _pay(q), 2.6, ink, 8)
        D.line(_pay([(1053, 596), (1053, 622)]), 1.6, ink, taper=(0, 0))
        for y in np.linspace(yu + 40, ya - 40, 9):                                   # taş sıraları
            D.line(_pay([(x - g(y) * .1, y + 9), (x + g(y) * .9, y + 2)]), 1.0, ink, taper=(.4, .4), seed=int(y), alpha=.35)
        # balkon, korkuluk, camlı lamba odası, kubbe
        b = yu
        D.fill(_pay([(x - 56, b - 6), (x + 56, b - 6), (x + 50, b + 8), (x - 50, b + 8)]), RENK['demir'])
        for u in np.linspace(-1, 1, 11):
            D.line(_pay([(x + 53 * u, b - 6), (x + 53 * u, b - 30)]), 2.0, RENK['demir'], taper=(0, 0))
        for yy in (b - 30, b - 19):
            D.line(_pay([(x - 55, yy), (x + 55, yy)]), 2.4, RENK['demir'], taper=(0, 0))
        D.fill(_pay([(x - 31, b - 6), (x - 31, b - 64), (x + 31, b - 64), (x + 31, b - 6)]), RENK['lamba'])
        D.fill(_pay([(x - 15, b - 12), (x - 15, b - 58), (x + 15, b - 58), (x + 15, b - 12)]), RENK['lamba_cekirdek'])
        for u in (-1, -.36, .36, 1):
            D.line(_pay([(x + 31 * u, b - 6), (x + 31 * u, b - 64)]), 2.6, RENK['demir'], taper=(0, 0))
        kb = spl(_pay([(x - 40, b - 63), (x - 34, b - 80), (x - 18, b - 97), (x, b - 104), (x + 18, b - 97), (x + 34, b - 80), (x + 40, b - 63)]), n=8)
        D.fill(kb, RENK['cati'])
        D.fill(spl(_pay([(x + 6, b - 66), (x + 8, b - 90), (x + 22, b - 90), (x + 33, b - 76), (x + 36, b - 65)]), n=6), karis(RENK['cati'], '#ff9a5a', .45))
        outline(D, kb, 3.0, ink, 9)
        D.line(_pay([(x, b - 103), (x, b - 132)]), 3.4, RENK['demir'], taper=(0, .4))
        D.fill(_pay([(x - 5, b - 112), (x, b - 118), (x + 5, b - 112), (x, b - 106)]), RENK['demir'])
    return boya_ve_ciz(C, (8, 4.5, 2.6), 21, cizgi)


def on_kaya():
    """ön plandaki kaya: kahramanın üstünde durduğu burun (ekranın solu) -> plaka"""
    C = Cel(PW, PH)
    P = kirik(_pay([(-90, 742), (120, 716), (330, 724), (470, 738), (640, 742), (742, 768), (806, 822), (846, 900), (930, 986), (1000, 1100), (1010, 1180), (-90, 1180)]), 9, 10., 30.)
    kaya_ciz(C, P, 17, tuple(karis(c, '#0c1226', .35) for c in RENK['kaya']), kar=1.2)

    def cizgi(D):
        outline(D, P, 4.6, RENK['murekkep'], 5)
        r = np.random.default_rng(3)
        for i in range(60):
            c = _pay([r.uniform(-40, 900), r.uniform(790, 1100)])
            D.line(np.cumsum(np.vstack([c, r.normal(0, 1, (4, 2)) * [16, 16] + [6, 14]]), 0), r.uniform(1.6, 3.6), RENK['murekkep'], taper=(.2, .7), seed=i, alpha=.7)
    return boya_ve_ciz(C, (12, 6, 3.2), 23, cizgi)


# ---------------------------------------------------------------------------------------------------------------- hareketli parçalar
def huzme(x, y, aci, guc=1., acilma=.055, menzil=1900., dalga=0., t=0.):
    """fener huzmesi: (x, y) lambadan aci yönünde açılan yumuşak ışık konisi -> (H, W) maske (0..1).
    Çeyrek boyda hesaplanır; içindeki sis dokusu t ile akar"""
    q = 4
    X = np.arange(W // q, dtype=f32)[None] * q + 1.5 - f32(x)
    Y = np.arange(H // q, dtype=f32)[:, None] * q + 1.5 - f32(y)
    c, s = math.cos(aci), math.sin(aci)
    a = X * c + Y * s
    b = -X * s + Y * c
    w = 7 + np.maximum(a, 0) * acilma
    m = np.exp(-(b / w) ** 2) * smooth(-6, 26, a) * np.exp(-np.maximum(a, 0) / menzil)
    if dalga > 0:
        n = noise(a / 260. - .5 * t, b / 70., .3 * t, 11)
        m = m * (1 + dalga * n)
    return cv2.resize((m * guc).astype(f32), (W, H), interpolation=cv2.INTER_LINEAR)


def donen_huzme(img, lx, ly, faz, t, guc=1., renk=None):
    """kulenin dönen iki huzmesi; faz (radyan) döndürür.  Bize dönünce mercek parlar"""
    renk = RENK['lamba'] if renk is None else renk
    m = np.zeros((H, W), f32)
    for k in range(2):
        th = faz + k * math.pi
        c, s = math.cos(th), math.sin(th)                                            # s > 0: bize doğru
        yakin = max(.16, abs(c))
        m += huzme(lx, ly, math.atan2(.16 * s, c), (.62 + .38 * s) * yakin ** .35, .045 / yakin, 1500 * yakin + 260, .22, t)
        g = max(0., s) ** 26                                                          # tam bize bakarken
        if g > .01:
            yy, xx = np.arange(H, dtype=f32)[:, None] - ly, np.arange(W, dtype=f32)[None] - lx
            r2 = xx * xx + yy * yy
            m += g * (.9 * np.exp(-r2 / 90. ** 2) + .45 * np.exp(-np.sqrt(r2) / 190.) + .5 * np.exp(-(yy / 5.) ** 2 - (xx / 520.) ** 2)).astype(f32)
    return img + (m * guc)[..., None] * rgb(renk) * .85


def carpma(C, f, x, y, boy, seed, t0, guc=1.):
    """dalganın kayaya çarpışı: köpük bulutu (t0 karesinde başlar)"""
    pal = dict(lit='#f2f9fb', mid='#a9c6d2', dark='#56799a', ink=RENK['murekkep'])
    if f >= t0:
        smoke_burst(C, f, x, y, boy, seed=seed, n=7, ang=(-2.5, -.65), speed=520. * guc, life=1.15, pal=pal, light=(.6, -.7), step=1, lw=1.6, lobes=7, drag=2.8, rise=.0, t0=t0 / 24.)      # fx_break zamanı saniye ister


def gemi():
    """fırtınadaki yelkenli: gövde, üç direk, yarı toplanmış yelkenler, sıcak pencereler -> premultiplied RGBA (520, 720)"""
    C = Cel(720, 520, ss=3)
    ink = RENK['murekkep']
    g = spl([(70, 372), (110, 392), (210, 404), (340, 408), (470, 402), (580, 380), (640, 352), (622, 392), (590, 440), (540, 470), (200, 470), (130, 446), (92, 408)], True, (0, 6), n=8)
    C.fill(g, '#2a2036')
    C.clip(g)
    C.fill([(60, 372), (340, 410), (640, 350), (640, 366), (340, 424), (60, 388)], '#6b4a44')
    C.fill([(60, 398), (340, 434), (640, 380), (640, 388), (340, 443), (60, 407)], '#8a5a44')
    C.unclip()
    outline(C, g, 4.0, ink, 1)
    for x in range(170, 560, 52):                                                    # lombozlar
        y = 436 - .00022 * (x - 340) ** 2
        C.fill([(x - 7, y - 6), (x + 7, y - 6), (x + 7, y + 6), (x - 7, y + 6)], RENK['lamba'])
    kic = [(66, 374), (62, 330), (150, 336), (152, 392)]
    C.fill(kic, '#3a2a3e')
    outline(C, kic, 3.2, ink, 2)
    for x in (82, 104, 126):
        C.fill([(x - 7, 346), (x + 7, 347), (x + 7, 364), (x - 7, 363)], RENK['lamba'])
    C.line(np.array([(636, 356), (715, 300)]), 6., ink, taper=(0, .4))                  # civadra
    for i, (x, h) in enumerate(((180, 230), (330, 290), (490, 250))):
        ya, yu = 392, 392 - h
        C.line(np.array([(x, ya), (x + 6, yu)]), 6.5, ink, taper=(0, .5))
        for j, (u, w, b) in enumerate(((.30, 66, 66), (.62, 50, 58), (.86, 34, 30))):       # yelkenler: rüzgârla dolu
            y0 = ya - h * u
            y1 = y0 + b * (1 if j else .8)
            q = spl([(x - w, y0 - 3), (x + 6, y0 - 7), (x + w, y0 - 3), (x + w * 1.16, (y0 + y1) / 2), (x + w * .96, y1), (x + 8, y1 - 9), (x - w * .92, y1), (x - w * .80, (y0 + y1) / 2)], True, (0, 2, 4, 6), n=6)
            C.fill(q, '#a7aebd')
            C.clip(q)
            C.fill([(x - w * 1.2, y0 - 12), (x - w * .1, y0 - 12), (x + w * .05, y1 + 8), (x - w * 1.2, y1 + 8)], '#5b678a')
            for z in (.3, .62):
                C.line(spl([(x - w + 2 * w * z, y0), (x - w + 2 * w * z + 9, (y0 + y1) / 2), (x - w + 2 * w * z, y1)]), 1.4, ink, seed=j, alpha=.5)
            C.unclip()
            outline(C, q, 2.8, ink, 10 + 3 * i + j)
            C.line(np.array([(x - w - 6, y0 - 4), (x + w + 6, y0 - 4)]), 4., ink, taper=(.1, .1))
        for sg in (-1, 1):                                                              # halatlar
            C.line(np.array([(x + 5, yu + 10), (x + sg * 86, 396)]), 1.3, ink, taper=(0, 0), alpha=.7)
    return C.rgba()


def gemi_koy(img, S, x, y, olcek, yat=0., parlak=1., isik=0., isik_renk='#ffb45a'):
    """gemiyi su çizgisinin ortası (x, y) olacak biçimde koyar; yat = yalpa (radyan), isik = kahramandan gelen sıcak ışık 0..1"""
    c, s = math.cos(yat) * olcek, math.sin(yat) * olcek
    A = np.float32([[c, -s, x - c * 340 + s * 440], [s, c, y - s * 340 - c * 440]])
    L = cv2.warpAffine(S, A, (W, H), flags=cv2.INTER_AREA if olcek < 1 else cv2.INTER_LINEAR)
    renkli = L[..., :3] * parlak
    sicak = (L[..., 0:1] > .8 * L[..., 3:4]) & (L[..., 2:3] < .75 * L[..., 0:1])                # pencereler hep parlak kalır
    c_ = np.where(sicak, L[..., :3], renkli)
    if isik > 0:
        c_ = c_ + L[..., :3] * rgb(isik_renk) * isik
    return img * (1 - L[..., 3:4]) + c_
