"""Ekrandaki yazılar: isim kartı, küçük etiket, kapanış yazısı.  Çekim dosyaları yazı çizmez; araçlar her kareye apply(çekim, resim, kare) uygular.
Yazı finish'ten önce konur, bu yüzden gren ve parlama yazının üstüne de düşer.  Harfler motor/yazitipi.py'den gelir (fonts/ klasörü pakettedir)."""
import cv2
import numpy as np

from motor import W, H, sumi
from motor.comp import ease
from motor.paint import rgb, smooth, f32
from motor.yazitipi import KALIN, EL, maske
from kr.zaman import at

# ---------------------------------------------------------------------------------------------------------------- BURASI DEĞİŞİR
AD = ('FENER', 'BEKÇİSİ')                          # isim kartı: bir ya da iki satır.  Harf boyu genişliğe kendiliğinden sığar
AD_KELIME = ('k1', 0, 'bekçi')                     # kart hangi çekimde, hangi satırın hangi kelimesinde çarpar
AD_YER = (110, 250, 800)                           # sol kenar, üst kenar, en çok genişlik (px)
ALT = '(yani sen)'                                 # el yazısı ek.  İstemezseniz ''
ALT_KELIME = ('k1', 0, 'doğsaydın')
YIL = ('k2', 1, 'kırk', 'bekler', 1, 40, '%d. YIL')  # sayaç etiketi: çekim, satır, ilk kelime, son kelime, ilk sayı, son sayı, yazı.  İstemezseniz None
KAPANIS = ('k6', 4, 'bebeksin', 14, 'Sırada kim doğsun?')      # son yazı: çekim, satır, kelime, kelimeden kaç kare sonra, yazı ('Sırada|kim doğsun?': solda iki satır).  İstemezseniz None
KEMIK, MUREKKEP, FIRCA, FIRCA_ACIK, KREM = '#f3ecdd', '#0e0b14', '#b3271f', '#d9603a', '#fff0d8'      # harf, harf çevresi, fırça darbesi (iki ton), el yazısı
# ------------------------------------------------------------------------------------------------------------------------------
_C = {}


def firca_kenar(m, seed, amp=.12, hale=0):
    """yazı maskesinin kenarını kâğıda değmiş mürekkep gibi pürüzler; hale > 0: harfi o kadar piksel büyütür (koyu çevre için)"""
    if hale:
        m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * hale + 1, 2 * hale + 1)))
    return np.clip(sumi.inkify(m, amp=amp, seed=seed, sig=.7, warp=.6), 0, 1).astype(f32)


def yapistir(img, m, renk, x, y, op=1., olcek=1.):
    """m maskesini (h, w) renkle boyayıp (x, y) sol üst köşeye koyar; olcek ortasından büyütür"""
    h, w = m.shape
    A = np.float32([[olcek, 0, x + w * (1 - olcek) / 2], [0, olcek, y + h * (1 - olcek) / 2]])
    x0, y0 = max(0, int(A[0, 2]) - 2), max(0, int(A[1, 2]) - 2)
    x1, y1 = min(W, int(A[0, 2] + w * olcek) + 3), min(H, int(A[1, 2] + h * olcek) + 3)
    if x1 <= x0 or y1 <= y0 or op <= 0:
        return img
    A[:, 2] -= (x0, y0)
    q = cv2.warpAffine(m, A, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)[..., None] * f32(op)
    img = np.ascontiguousarray(img)
    img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - q) + rgb(renk) * q
    return img


def silme(m, u, yumusak=40., seed=0):
    """maskeyi soldan sağa açar (u 0..1); ucu fırça gibi yırtık"""
    if u >= 1:
        return m
    h, w = m.shape
    r = np.random.default_rng(seed)
    dis = np.interp(np.arange(h), np.linspace(0, h, 9), r.normal(0, yumusak * .35, 9)).astype(f32)[:, None]
    return (m * np.clip((-yumusak + u * (w + 2 * yumusak) + dis - np.arange(w, dtype=f32)[None]) / yumusak, 0, 1)).astype(f32)


def sigdir(yazi, font, boy, en, **k):
    """yazıyı en piksele sığdırır -> maske"""
    m = maske(yazi, font, boy, **k)
    if m.shape[1] > en:
        m = maske(yazi, font, max(24, int(boy * en / m.shape[1])), **k)
    return m


# ---------------------------------------------------------------------------------------------------------------- isim kartı
def _kart():
    if 'kart' not in _C:
        x, y, en = AD_YER
        satir = [sigdir(a, KALIN, 250, en, track=6.) for a in AD]
        d = sumi.tooth(max(m.shape[0] for m in satir), max(m.shape[1] for m in satir), seed=9)
        L, yy = [], y
        for i, m in enumerate(satir):
            aki = .92 + .08 * smooth(.25, .75, 1 - d[:m.shape[0], :m.shape[1]])       # harfin içinde hafif kâğıt dokusu
            L.append(dict(m=firca_kenar(m, 3 + i) * aki, h=firca_kenar(m, 13 + i, .22, 7), y=yy))
            yy += m.shape[0] - 40
        gen, alt = max(m.shape[1] for m in satir), yy
        pg = sumi.Page(seed=7)                                                       # altındaki fırça darbesi yazının genişliğine uyar
        yb = L[-1]['y'] + satir[-1].shape[0] * .70
        X = np.linspace(x - 60, x + gen + 190, 6)
        pg.stroke([(X[0], yb + 26, 40, 1.), (X[1], yb + 14, 112, 1.05), (X[2], yb + 6, 128, 1.), (X[3], yb, 122, 1.1), (X[4], yb - 8, 92, 1.2), (X[5], yb - 22, 40, 1.4)],
                  seed=11, load=.95, dry=.22, deplete=1.15, split=.7, fork=.8, forkin=.3)
        a = sigdir(ALT, EL, 92, en) if ALT else None
        _C['kart'] = dict(L=L, pg=pg, alt=alt, x=x, gen=gen, a=None if a is None else (firca_kenar(a, 5, .16), firca_kenar(a, 6, .3, 5)))
    return _C['kart']


def isim_karti(img, f, vurus, alt_kare):
    """vurus karesinde isim büyükten yerine çarpar (3 kare), altından fırça darbesi geçer; alt_kare'de el yazısı yazılır"""
    c = _kart()
    kay = .28 * (f - vurus)                                                          # yazı da kıpırdar: yavaşça sağa
    u = float(ease((f - vurus + 1) / 8.))
    if u > 0:
        D, Wt = c['pg'].ink(u)
        img = sumi.lay(img, D * .96, Wt, None, col=FIRCA, thin=FIRCA_ACIK)
    for i, s in enumerate(c['L']):
        v = (f - vurus - 2 * i + 2) / 3.                                              # ikinci satır iki kare sonra
        if v <= 0:
            continue
        v = min(1., v)
        ol = 1 + .55 * (1 - v) ** 2 + .035 * max(0., 1 - abs(f - vurus - 2 * i - 2) / 3.)
        x, y = c['x'] + kay * (1 - .4 * i), s['y']
        img = yapistir(img, cv2.GaussianBlur(s['h'], (0, 0), 8), '#04030a', x + 10, y + 16, .55 * v, ol)
        op = min(1., v * 2.4)                                                         # hemen görünür, büyükten yerine oturur
        img = yapistir(img, s['h'], MUREKKEP, x, y, .95 * op, ol)
        img = yapistir(img, s['m'], KEMIK, x, y, op, ol)
    w = float(ease((f - alt_kare + 2) / 10.))
    if c['a'] is not None and w > 0:
        x, y = c['x'] + c['gen'] * .34 + kay, c['alt'] + 8
        img = yapistir(img, silme(c['a'][1], w, 30, 2), MUREKKEP, x, y, .9)
        img = yapistir(img, silme(c['a'][0], w, 30, 2), KREM, x, y)
    return img


# ---------------------------------------------------------------------------------------------------------------- etiket ve kapanış
def etiket(img, yazi, x, y, boy=86, op=1., vurus=0., font=KALIN):
    """küçük bilgi etiketi (yer, yıl, yaş): kemik rengi harf, mürekkep çevre; vurus 0..1 sayı değişince hafif zıplama"""
    if ('e', yazi, boy) not in _C:
        m = maske(yazi, font, boy, track=4.)
        _C['e', yazi, boy] = (firca_kenar(m, 21, .2), firca_kenar(m, 22, .3, 5))
    m, h = _C['e', yazi, boy]
    img = yapistir(img, h, MUREKKEP, x, y, .92 * op, 1 + .06 * vurus)
    return yapistir(img, m, KEMIK, x, y, op, 1 + .06 * vurus)


def sayac(f, a, b, s0, s1):
    """a karesinde s0, b karesinde s1; başta hızlı, sonda yavaş"""
    u = min(1., max(0., (f - a) / max(1., b - a)))
    return int(round(s0 + (s1 - s0) * (1 - (1 - u) ** 1.6)))


def kapanis(img, f, basla, yazi, y=44):
    """üstte ortada, elle yazılır gibi açılan son yazı.  Yazıda | varsa iki satır olur ve solda durur: 'Sırada|kim doğsun?' (uzun başlıklı yüz ortadaysa üstüne binmesin)"""
    if '|' in yazi:
        for i, s in enumerate(yazi.split('|')):
            if ('k', s) not in _C:
                m = cv2.dilate(sigdir(s, EL, 102, 800), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
                _C['k', s] = (firca_kenar(m, 33 + i, .16), firca_kenar(m, 35 + i, .3, 7))
            m, h = _C['k', s]
            w = float(ease((f - basla - 7 * i) / (7. + 4 * i)))
            if w > 0:
                x, yy = 84 + 26 * i + .12 * (f - basla), y + 106 * i
                img = yapistir(img, silme(h, w, 36, 8), MUREKKEP, x, yy, .9)
                img = yapistir(img, silme(m, w, 36, 8), KREM, x, yy)
        return img
    if ('k', yazi) not in _C:
        m = sigdir(yazi, EL, 128, W - 300)
        m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
        _C['k', yazi] = (firca_kenar(m, 33, .16), firca_kenar(m, 34, .3, 7))
    m, h = _C['k', yazi]
    w = float(ease((f - basla) / 13.))
    if w > 0:
        x = (W - m.shape[1]) / 2 + .12 * (f - basla)
        img = yapistir(img, silme(h, w, 36, 8), MUREKKEP, x, y, .9)
        img = yapistir(img, silme(m, w, 36, 8), KREM, x, y)
    return img


# ---------------------------------------------------------------------------------------------------------------- hangi çekimde ne yazar
def apply(sid, img, f):
    if sid == AD_KELIME[0]:
        img = isim_karti(img, f, at(*AD_KELIME), at(*ALT_KELIME))
    if YIL and sid == YIL[0]:
        a, b = at(sid, YIL[1], YIL[2]), at(sid, YIL[1], YIL[3])
        n = sayac(f, a, b, YIL[4], YIL[5])
        img = etiket(img, YIL[6] % n, 96 + .3 * f, 84, 104, min(1., (f + 1) / 3.), max(0., 1 - abs(f - b) / 4.) * 1.5)
    if KAPANIS and sid == KAPANIS[0]:
        img = kapanis(img, f, at(sid, KAPANIS[1], KAPANIS[2]) + KAPANIS[3], KAPANIS[4])
    return img
