"""KAHRAMAN: bu filmin kişisi yalnızca burada tasarlanır.  Çekimler onu şöyle çağırır:

    from kr import kahraman as KH
    d = KH.ciz(cx, cy, s, yaw=-.2, ifd='sakin', isik_='fener', f=f)     # (cx, cy) iki gözün ortası, s = göz çizgisinden çeneye kaç piksel
    img = KH.koy(img, d)                                                 # katmanları arkadan öne resmin üstüne koyar

YENİ KAHRAMAN İÇİN SIRA
    1. Aşağıdaki TASARIM sözlüğünü değiştirin (ten, yüz ölçüleri, göz, sakal, başlık, giysi renkleri).
    2. python tools/still.py sayfa 0 --film <film> --raw     -> qa/sayfa/f0000.jpg: kahraman beş duruşta.  Bakın, düzeltin, yine bakın.
    3. Başlık ya da giysi hazır seçeneklerde yoksa BASLIKLAR / GIYSILER sözlüğüne yeni bir işlev ekleyin (altta örnekleri var)."""
import math

import cv2
import numpy as np

from motor import W, H
from motor.ink import Cel, spl
from motor.karakter import mir
from motor.kit import outline
from motor.paint import f32, rgb
from kr import yuz as Y
from kr.isik import isik, isikta, kenar_isigi
from kr.sekil import donus, normaller, kubbe, simit, simit_normali, cel, carp, yumusak

# ================================================================================================================ BURASI DEĞİŞİR
TASARIM = dict(
    # --- ten ve yüz ölçüleri (1 = ortalama)
    ten='#cf9468', yanak='#c4503c', yanak_guc=.8, dudak='#a9604e',      # yanak_guc 0 = kızarıklık yok
    yuz_eni=1.02,           # .90 ince uzun yüz .. 1.10 geniş yüz
    cene=.98,               # .75 sivri çene .. 1.25 köşeli çene
    burun=1.25,             # .80 küçük .. 1.40 iri burun
    kas_kemigi=.55,         # 0 düz alın .. 1 çıkık kaş kemiği (sert bakış)
    cukur=.35,              # 0 dolgun yanak .. 1 çökük yanak
    yas=.95,                # 0 genç .. 1 yaşlı: kırışıklar, kaz ayakları, göz altı
    # --- göz ve kaş
    goz='#4fa39b', goz_boy=1.12,
    kas='#ece7dd', kas_koyu='#8d8a94', kas_gur=1.,                      # kas_gur 0 ince düzgün .. 1 gür dağınık
    # --- saç, sakal ('yok' | 'biyik' | 'tam'), saç ('yok' | 'kisa' | 'uzun')
    sakal='tam', sakal_boy=.62, sakal_en=1.06, biyik_boy=1.,            # sakal_boy .4 kısa .. 1.2 göğse kadar
    sac='kisa', kil='#ddd8d0', kil_koyu='#8a8791', kil_acik='#fbf8f0',
    # --- yüz işaretleri: yüz koordinatında noktalar (x sağ, y yukarı; çene -1, tepe +1).  Yoksa None
    yara=None,              # örnek: [[(-.30, .30), (-.33, .12)], [(-.35, -.12), (-.38, -.40)]]
    boya=None,              # örnek: [('#2b4a7a', [(.30, -.20), (.42, -.18), (.40, -.42), (.30, -.40)])]
    # --- başlık: 'firtina' (muşamba şapka) | 'sarik' | 'bere' | 'yok'
    baslik='firtina', baslik_renk='#efab1e', baslik_koyu='#9a5f10', baslik_ic='#7a3a22',
    # --- giysi: 'musamba' (yakalı kalın ceket) | 'kaftan'
    giysi='musamba', giysi_renk='#e9a31b', giysi_koyu='#8f5710', giysi_ic='#263a63', giysi_serit='#c9d2df', dugme='#c79a4a',
    omuz=1.,                # .85 dar .. 1.25 geniş omuz
)
# ================================================================================================================================


class GovdeIz:
    """gövde noktalarını ekrana düşürür: baş döner, gövde onu yarı yolda izler; boyun ikisini birbirine bağlar"""
    PV = np.array([0., -.80, -.28])

    def __init__(self, iz, yaw, pitch, roll):
        self.iz, self.Rh, self.R = iz, iz.H.R, donus(yaw, pitch, roll)

    def P3(self, Q):
        Q = np.asarray(Q, float)
        w = yumusak(-1.35, -.70, Q[..., 1])[..., None]
        q = (Q @ self.Rh.T) * w + (self.Rh @ self.PV + (Q - self.PV) @ self.R.T) * (1 - w)
        h = self.iz.H
        f_ = 1 / (1 - np.clip(q[..., 2] * h.persp, -.5, .5))
        return np.stack([h.cx + q[..., 0] * f_ * h.s, h.cy - q[..., 1] * f_ * h.s], -1)


class Kalem:
    """başlık ve giysi işlevlerine verilen takım: tuvaller, izdüşümler, palet"""

    def __init__(self, T, iz, gv, L, pal, k, seed, f):
        self.T, self.iz, self.gv, self.L, self.pal, self.k, self.seed, self.f = T, iz, gv, L, pal, k, seed, f
        self.ink = L['murekkep']
        self.r = lambda c, g=1.: isikta(L, T.get(c, c), g)                          # TASARIM adı ya da '#renk' -> bu ışıktaki renk

    def parca(self, C, G, renk, govde=False, yon=None, merkez=None, **kw):
        """bir ızgarayı başa (ya da gövdeye) takılı parça olarak çizer"""
        iz, R = (self.gv.P3, self.gv.R) if govde else (self.iz.P3, self.iz.H.R)
        return cel(C, G, normaller(G, merkez, yon), iz, R, self.L['yon'], self.pal, renk, self.k, **kw)


# ---------------------------------------------------------------------------------------------------------------- başlıklar
# Bir başlık: fn(K, arka, on) -> alna düşen gölge (yüz koordinatında noktalar) ya da None.
# arka = başın arkasında kalan tuval, on = başın önüne gelen tuval.
def _on_aralik(iz, pay=.30):
    """başın bize bakan yarısındaki açılar (kenar payıyla); yaw ile birlikte kayar"""
    return -math.pi / 2 - iz.yaw - pay, math.pi / 2 - iz.yaw + pay


def _firtina(K, arka, on):
    """muşamba fırtına şapkası: dilimli kubbe, önde kısa, arkada enseyi örten uzun siperlik"""
    y0 = .43
    a0, a1 = _on_aralik(K.iz, .42)

    def siperlik(p0, p1, n):
        ph, t = np.linspace(p0, p1, n)[None], np.linspace(0, 1, 9)[:, None]
        s, c = np.sin(ph), np.cos(ph)
        r = (np.abs(s) ** 2.1 + np.abs(c) ** 2.1) ** (-1 / 2.1)
        on_, ar = np.clip(c, 0, 1), np.clip(-c, 0, 1)
        w = .44 - .10 * on_ ** 2 + .50 * ar ** 1.3
        dus = .15 * on_ ** 2 + .38 * (1 - np.abs(c)) + .74 * ar ** 1.2
        return np.stack([(.80 * r + w * t) * s, y0 - dus * t ** 1.15 + .02 * np.sin(ph * 5 + .7) * t, -.04 + (np.where(c >= 0, .86, 1.0) * r + w * t) * c], -1)
    renk, ic = K.r('baslik_renk'), K.r('baslik_koyu')

    def dikis(G, iz):
        def fn(C):
            for t in (3, 6):
                C.line(iz(G[t]), 1.7 * K.k, K.r('baslik_koyu'), taper=(.05, .05), seed=K.seed + t, alpha=.75)
        return fn
    G = siperlik(a1 - .1, a0 + 2 * math.pi + .1, 60)
    K.parca(arka, G, renk, yon=(0, 1, 0), ic=ic, seed=K.seed + 1, detay=dikis(G, K.iz.P3))
    ys = np.array([y0 - .02, .55, .68, .81, .93, 1.03, 1.10, 1.13])
    en = np.array([.80, .805, .78, .715, .60, .44, .24, .02])
    D = kubbe(ys, en, en * 1.075, en * 1.22, 2.1, cz=-.04)

    def dilim(C):
        for p in (0., 1.05, 2.1, math.pi, -2.1, -1.05):                             # dilim dikişleri
            j = int(round((p + math.pi) / (2 * math.pi) * (D.shape[1] - 1)))
            if (normaller(D, (0, .6, 0))[2:6, j] @ K.iz.H.R.T)[:, 2].mean() > .02:
                C.line(spl(K.iz.P3(D[:, j]), n=6), 2.6 * K.k, K.ink, taper=(.1, .3), seed=K.seed + 20 + j, alpha=.8)
        j0, j1 = (int((a + math.pi) / (2 * math.pi) * (D.shape[1] - 1)) for a in (max(-math.pi, a0), min(math.pi, a1)))
        C.fill(np.vstack([K.iz.P3(D[0, j0:j1]), K.iz.P3(D[0, j0:j1] + [0, .085, 0])[::-1]]), ic, .75)      # siperliğin üstündeki şerit
    K.parca(on, D, renk, merkez=(0, .6, 0), seed=K.seed + 2, detay=dilim)
    G2 = siperlik(a0, a1, 72)
    K.parca(on, G2, renk, yon=(0, 1, 0), ic=ic, seed=K.seed + 3, detay=dikis(G2, K.iz.P3))
    return [(-.72, .75), (.72, .75), (.72, .13), (.50, .17), (.25, .205), (0, .215), (-.25, .205), (-.50, .17), (-.72, .13)]


def _sarik(K, arka, on):
    """sarık: ortada kavuk, çevresinde üst üste binen kumaş katları"""
    a0, a1 = _on_aralik(K.iz, -.10)
    ys = np.linspace(.55, 1.62, 8)
    en = np.array([.66, .67, .66, .62, .56, .46, .30, .02])
    D = kubbe(ys, en, en * 1.05, en * 1.15, 2.1, cz=-.06)

    def dilim(C):
        for j in range(0, D.shape[1], 7):
            C.line(spl(K.iz.P3(D[:, j]), n=5), 1.8 * K.k, K.ink, taper=(.1, .4), seed=K.seed + j, alpha=.55)
    K.parca(on, D, K.r('baslik_ic'), merkez=(0, .9, 0), seed=K.seed + 1, detay=dilim)
    for i, (y, r_, t, e) in enumerate(((1.16, .60, .165, .16), (1.05, .72, .18, -.20), (.90, .79, .19, .15), (.74, .83, .185, -.13), (.58, .82, .17, .07))):
        G = simit(0, y, -.06, r_, r_ * 1.10, t, e, duz=.92, nu=60, a0=a0, a1=a1)
        tam = simit(0, y, -.06, r_, r_ * 1.10, t, e, duz=.92, nu=80)

        def kat(C, G=G, i=i):                                                       # kumaş katının ince kıvrımları
            for j in (3, 5, 7, 10):
                q = K.iz.P3(G[j])
                n = len(q)
                C.line(q[int(n * .08 * (j % 3)):int(n * (.72 + .08 * (j % 4)))], 1.8 * K.k, K.r('baslik_koyu'), taper=(.4, .4), seed=K.seed + 30 + i * 9 + j, alpha=.7)
        cel(on, G, simit_normali(G), K.iz.P3, K.iz.H.R, K.L['yon'], K.pal, K.r('baslik_renk'), K.k, seed=K.seed + 10 + i, detay=kat, kalin=3.8, dis=tam)
    return [(-.72, .75), (.72, .75), (.72, .24), (.40, .28), (0, .30), (-.40, .28), (-.72, .24)]


def _bere(K, arka, on):
    """örgü bere: yumuşak kubbe, kıvrılmış kenar"""
    ys = np.array([.42, .60, .78, .95, 1.09, 1.18, 1.22])
    en = np.array([.77, .79, .77, .69, .52, .30, .02])
    D = kubbe(ys, en, en * 1.08, en * 1.2, 2.1, cz=-.05)

    def orgu(C):
        for j in range(0, D.shape[1], 4):
            C.line(spl(K.iz.P3(D[:, j]), n=5), 1.9 * K.k, K.r('baslik_koyu'), taper=(.05, .3), seed=K.seed + j, alpha=.75)
    K.parca(on, D, K.r('baslik_renk'), merkez=(0, .6, 0), seed=K.seed + 1, detay=orgu)
    B = kubbe(np.array([.30, .34, .48, .62, .66]), np.array([.76, .83, .85, .83, .76]), np.array([.83, .92, .94, .91, .83]), np.array([.93, 1.01, 1.03, 1.01, .93]), 2.1, cz=-.05)

    def cizgi(C):
        for j in range(0, B.shape[1], 3):
            C.line(K.iz.P3(B[:, j]), 2.2 * K.k, K.r('baslik_koyu'), taper=(.2, .2), seed=K.seed + 200 + j, alpha=.8)
    K.parca(on, B, K.r('baslik_renk') * .92, merkez=(0, .48, 0), seed=K.seed + 2, detay=cizgi)
    return [(-.72, .7), (.72, .7), (.72, .20), (.40, .235), (0, .25), (-.40, .235), (-.72, .20)]


BASLIKLAR = dict(firtina=_firtina, sarik=_sarik, bere=_bere)


# ---------------------------------------------------------------------------------------------------------------- saç
def _sac(K, arka, on, basta):
    """kisa: şakakta ve ensede tutamlar; başlık yoksa başın üstü de saçlıdır.  uzun: omuza inen saç"""
    T, k, sd, P3 = K.T, K.k, K.seed + 700, K.iz.P3
    r = np.random.default_rng(sd)
    f2 = (K.f // 2) * 2

    def sal(i):
        return .015 * math.sin(f2 * .15 + i * 1.7)

    def yan(z0):                                                                   # başın yanından sarkan tutamların izdüşümü
        return lambda q: P3(np.c_[q[:, 0], q[:, 1], z0 + 0 * q[:, 0]])
    tonlar = (K.pal['kil'], K.pal['kil_orta'], K.pal['kil'] * .8)
    if T['sac'] == 'uzun':
        for sg in (-1, 1):
            for i, x in enumerate((.10, .28, .46, .62, .76)):
                Y.tutam(arka, yan(-.45), (sg * x, .10), (sg * (x * 1.12 + .04) + sal(i), -1.55 + .22 * x + r.uniform(-.1, .1)), .34, tonlar[i % 3] * .85, K.pal, k, sd + i + sg * 20, .04 * sg, tel=14)
    for sg in (-1, 1):                                                             # ensede ve kulak arkasında
        for i, (x, y) in enumerate(((.62, .10), (.68, -.02), (.66, -.16))):
            Y.tutam(arka, yan(-.35), (sg * x, y), (sg * (x + .20 - .03 * i) + sal(i + 5), y - .34), .22, tonlar[i % 3], K.pal, k, sd + 40 + i + sg * 9, -.2 * sg)
    for sg in (-1, 1):                                                             # favoriler, kulağın önünde
        if K.iz.H.ear(sg)['vis'] < -.35:
            continue
        for i, (x, y, uz) in enumerate(((.67, .12, .34), (.69, .26, .36), (.665, .42, .38))):         # alttan üste: kökler örtülür
            Y.tutam(on, yan(.22), (sg * x, y), (sg * (x + .07) + sal(i + 9), y - uz), .15, tonlar[(i + 1) % 3], K.pal, k, sd + 130 + i + sg * 9, -.12 * sg, tel=7)
        if T['sac'] == 'uzun':                                                       # yüzün iki yanında ince tutamlar; baş dönünce uzak taraftakiler başın arkasında kalır
            ruz = T.get('ruzgar', 0.)                                                # TASARIM'a ruzgar=.6 yazarsanız saç bir yana savrulur
            for i, (x, y, z_, ux, uy, w) in enumerate(((.68, .34, -.42, 1.02, -1.44, .22), (.73, .36, -.30, 1.00, -1.16, .17), (.765, .38, -.18, .95, -.86, .13), (.755, .40, -.04, .86, -.52, .085))):
                sa = ruz * (.10 + .10 * i) + .035 * math.sin(f2 * .30 + i * 1.3 + sg)
                Y.tutam(arka if sg * K.iz.yaw > .10 else on, yan(z_), (sg * x, y), (sg * ux - sa, uy + .10 * abs(sa)), w, tonlar[(i + (sg > 0)) % 3], K.pal, k, sd + 150 + sg + 7 * i, -.07 * sg - .10 * ruz, tel=9, acik=i == 1)
    if basta:                                                                      # başın üstü: saç kabuğu + alına dökülen tutamlar
        ph = np.linspace(-math.pi, math.pi, 90)
        alt = np.interp(np.abs(ph), [0, .6, 1.0, 1.35, 1.75, 2.4, math.pi], [.60, .56, .40, -.02, -.10, -.38, -.42])
        t = np.linspace(0, 1, 26)[:, None]
        yy = alt[None] * (1 - t) + 1.0 * t
        h = K.iz.H
        a, on_, ar = (np.interp(yy, h.yy, q) for q in (h.A, h.F, h.B))
        s, c = np.sin(ph)[None], np.cos(ph)[None]
        m = (np.abs(s) ** 2.3 + np.abs(c) ** 2.3) ** (-1 / 2.3)
        G = np.stack([a * 1.06 * s * m, yy + .05 * t, np.where(c >= 0, on_, ar) * 1.05 * c * m], -1)

        def teller(C):
            for j in range(0, 90, 3):
                C.line(spl(P3(G[2:22:4, j]), n=5), 1.7 * k, K.pal['kil_koyu'] if j % 2 else K.pal['kil_acik'], taper=(.3, .5), seed=sd + 80 + j, alpha=.6)
        K.parca(on, G, K.pal['kil'], merkez=(0, .4, 0), seed=sd + 60, detay=teller, cizgi=T['sac'] == 'kisa')
        z = K.iz.H.z
        for i, x in enumerate((-.52, .54, -.40, .42, -.26, .30, -.12, .16, .02)):    # alna dökülen tutamlar: tepeden başlar, kökleri görünmez
            Y.tutam(on, lambda q: P3(np.c_[q[:, 0], q[:, 1], z(np.clip(q[:, 0], -.60, .60), np.minimum(q[:, 1], .97)) + .06]), (x * .26, .94),
                    (x * 1.06 + .05 + sal(i), .43 + .10 * r.random() - .16 * abs(x)), .24, tonlar[i % 2], K.pal, k, sd + 100 + i, .10 * np.sign(x), tel=12, acik=i % 3 == 0)


# ---------------------------------------------------------------------------------------------------------------- giysiler
# Bir giysi: fn(K, arka, C).  C gövdenin tuvali, arka = başın ve gövdenin arkasında kalan tuval.
def _govde(o):
    """omuzlu gövde kabuğu (o = omuz genişliği çarpanı)"""
    y = np.array([-.98, -1.08, -1.22, -1.38, -1.56, -1.80, -2.15, -2.7, -3.4, -4.6, -8.])
    en = np.array([.52, .66, .92, 1.22, 1.47, 1.66, 1.76, 1.76, 1.72, 1.74, 1.9]) * np.interp(y, [-1.6, -1.1], [o, 1.])
    return kubbe(y, en, np.array([.42, .46, .54, .64, .76, .90, 1.02, 1.08, 1.06, 1.06, 1.1]), np.array([.44, .50, .62, .74, .84, .94, 1.0, 1.0, .98, .98, 1.]), 2.3, cz=-.36)


def _kol(sg, o, y1=-8.):
    """omuzdan sarkan kol"""
    y = np.linspace(-1.62, y1, 26)
    t = np.linspace(0, 1, 26)
    r = np.interp(t, [0, .03, .08, .2, .5, 1.], [.16, .38, .50, .56, .54, .50])
    kay = np.c_[sg * (1.50 * o + .30 * np.sqrt(t)), -.42 + .10 * t]
    return kubbe(y, r, r, r, 2., nf=40, kay=kay)


def _on(gv_G, x, y):
    """gövdenin ön yüzünde (x, y) noktasının derinliği"""
    yy = gv_G[:, 0, 1][::-1]
    j = gv_G.shape[1] // 2
    return np.interp(y, yy, gv_G[:, j, 2][::-1]) - .20 * (np.abs(x) / 1.4) ** 2.2


def _musamba(K, arka, C):
    """kalın muşamba ceket: dik yaka, ön pat, kopçalar, omuz robası; içinde çizgili atkı"""
    T, k, o, renk, koyu = K.T, K.k, K.T['omuz'], K.r('giysi_renk'), K.r('giysi_koyu')
    G = _govde(o)

    def Pg(q, dz=.02):
        q = np.asarray(q, float)
        return K.gv.P3(np.c_[q[:, 0], q[:, 1], _on(G, q[:, 0], q[:, 1]) + dz])

    def yaka(p0, p1):
        ph, t = np.linspace(p0, p1, 60)[None], np.linspace(0, 1, 7)[:, None]
        r = .80 + .20 * t
        ac = np.exp(-(ph / .55) ** 2)                                               # önde açılır, alçalır
        return np.stack([r * np.sin(ph) * 1.03, -1.36 + (.52 - .34 * ac) * t, -.30 + (.70 + .24 * t) * np.cos(ph)], -1)
    a0, a1 = _on_aralik(K.iz, .1)
    K.parca(arka, yaka(a1 - .2, a0 + 2 * math.pi + .2), renk, govde=True, ic=koyu * .8, seed=K.seed + 30)
    for sg in (-1, 1):                                                              # kollar
        A = _kol(sg, o)

        def kirisik(D, A=A, sg=sg):
            for i, y in enumerate((-2.35, -2.75, -3.3)):
                D.line(K.gv.P3(np.array([(sg * (1.50 * o + .0 + .1 * j), y - .10 * j + .05 * math.sin(j + i), .10) for j in range(5)])), 2.6 * k, K.ink, taper=(.3, .6), seed=K.seed + 40 + i, alpha=.7)
        K.parca(C, A, renk, govde=True, seed=K.seed + 32 + sg, detay=kirisik)

    def onu(D):
        D.line(Pg([(.10, y) for y in np.linspace(-1.4, -8, 20)]), 3.0 * k, K.ink, taper=(.02, .02), seed=K.seed + 50)           # pat
        D.line(Pg([(.16, y) for y in np.linspace(-1.4, -8, 20)]), 1.6 * k, koyu, taper=(.02, .02), seed=K.seed + 51)
        for sg in (-1, 1):                                                          # roba ve dikişi
            D.line(spl(Pg(mir([(.10, -2.42), (.6, -2.44), (1.1, -2.34), (1.55, -2.12)], sg))), 3.0 * k, K.ink, taper=(.1, .4), seed=K.seed + 52 + sg)
            D.line(spl(Pg(mir([(.16, -2.37), (.6, -2.39), (1.1, -2.29), (1.5, -2.08)], sg))), 1.6 * k, koyu, taper=(.1, .4), seed=K.seed + 55 + sg)
            D.line(spl(Pg(mir([(.95, -2.6), (1.0, -3.2), (.92, -3.9)], sg))), 2.4 * k, K.ink, taper=(.4, .6), seed=K.seed + 58 + sg, alpha=.7)
        carp(D, spl(Pg([(-1.0, -1.45), (0, -1.75), (1.0, -1.45), (.8, -1.75), (0, -2.05), (-.8, -1.75)]), True), K.pal['golge'], .85)    # atkının gölgesi
    K.parca(C, G, renk, govde=True, merkez=(0, -3, -.36), seed=K.seed + 31, detay=onu)
    for y in (-2.12, -2.78, -3.44, -4.10, -4.76):                                   # iki sıra pirinç düğme
        for x in (-.34, .50):
            c, u, v = (Pg([q], .04)[0] for q in ((x, y), (x + .1, y), (x, y + .1)))
            daire = np.array([math.cos(t) * (u - c) + math.sin(t) * (v - c) for t in np.linspace(0, 2 * math.pi, 26)[:-1]])
            C.fill(c + daire * .95 + [2 * k, 5 * k], K.r('giysi_koyu'), .8)
            C.fill(c + daire * .85, K.r('dugme'))
            C.fill(c + daire * .52, K.r('dugme') * .74)
            C.fill(c + daire * .20 + (u - c) * .38 + (v - c) * .38, np.clip(K.r('dugme') * 1.5, 0, 1))
            outline(C, c + daire * .85, 2.6 * k, K.ink, K.seed + 61)
    for i, (y, r_, t, e) in enumerate(((-1.42, .74, .20, .05), (-1.17, .62, .19, -.06))):   # atkı: iki kat
        S = simit(0, y, -.26, r_, r_ * .86, t, e, duz=.95, nu=60, a0=a0 + .16, a1=a1 - .16)

        def orgu(D, S=S, i=i):
            for v in (6, 11):                                                      # atkının iki şeridi
                D.fill(np.vstack([K.gv.P3(S[v]), K.gv.P3(S[v + 1])[::-1]]), K.r('giysi_serit'), .92)
            for j in range(1, 60, 2):
                D.line(K.gv.P3(S[3:15, j]), 1.6 * k, K.ink, taper=(.3, .3), seed=K.seed + 70 + j, alpha=.45)
        cel(C, S, simit_normali(S), K.gv.P3, K.gv.R, K.L['yon'], K.pal, K.r('giysi_ic'), k, seed=K.seed + 65 + i, detay=orgu, kalin=4.,
            dis=simit(0, y, -.26, r_, r_ * .86, t, e, duz=.95, nu=80))
    for p0, p1 in ((a0 - .1, -.42), (.42, a1 + .1)):                                # yakanın önü, iki yanda
        if p1 - p0 > .3:
            K.parca(C, yaka(p0, p1), renk, govde=True, ic=koyu, seed=K.seed + 34, kalin=4.2)


def _kaftan(K, arka, C):
    """yakasız kaftan: önden açık, içinde entari, belden kuşak; kenarı şeritli"""
    k, o = K.k, K.T['omuz']
    G = _govde(o)

    def Pg(q, dz=.02):
        q = np.asarray(q, float)
        return K.gv.P3(np.c_[q[:, 0], q[:, 1], _on(G, q[:, 0], q[:, 1]) + dz])
    B = kubbe(np.linspace(-1.35, -.55, 8), np.linspace(.50, .43, 8), np.linspace(.44, .38, 8), np.linspace(.48, .42, 8), 2.1, cz=-.24)
    K.parca(C, B, K.r('ten'), govde=True, seed=K.seed + 29, kalin=4.)               # boyun
    for sg in (-1, 1):
        K.parca(C, _kol(sg, o), K.r('giysi_renk'), govde=True, seed=K.seed + 32 + sg)

    def onu(D):
        ic = [(-.42, -1.02), (.42, -1.02), (.50, -1.6), (.46, -2.4), (.55, -8), (-.55, -8), (-.46, -2.4), (-.50, -1.6)]
        D.fill(Pg(ic), K.r('giysi_ic'))
        for x in (-.28, -.14, 0, .14, .28):
            D.line(Pg([(x, y) for y in np.linspace(-1.1, -8, 14)]), 1.7 * k, K.ink, taper=(.1, .1), seed=K.seed + int(100 * x) + 60, alpha=.5)
        D.fill(Pg([(-.60, -3.3), (.60, -3.3), (.60, -4.0), (-.60, -4.0)], .06), K.r('baslik_ic'))
        for y in (-3.45, -3.62, -3.80):
            D.line(Pg([(-.6, y), (0, y - .04), (.6, y)], .06), 2. * k, K.ink, seed=K.seed + 81, alpha=.6)
        for sg in (-1, 1):
            c = mir([(.42, -1.02), (.50, -1.6), (.46, -2.4), (.48, -3.6), (.55, -8)], sg)
            q = spl(Pg(c, .04), n=8)
            q2 = spl(Pg(c + [sg * .13, 0], .04), n=8)
            D.fill(np.vstack([q, q2[::-1]]), K.r('giysi_serit'))
            D.line(q, 3.4 * k, K.ink, taper=(.05, .05), seed=K.seed + 83 + sg)
            D.line(q2, 2.2 * k, K.ink, taper=(.05, .05), seed=K.seed + 86 + sg)
            D.line(spl(Pg(mir([(.95, -1.7), (1.05, -2.6), (.95, -3.8)], sg))), 2.4 * k, K.ink, taper=(.4, .5), seed=K.seed + 90 + sg, alpha=.7)
    K.parca(C, G, K.r('giysi_renk'), govde=True, merkez=(0, -3, -.36), seed=K.seed + 31, detay=onu)


GIYSILER = dict(musamba=_musamba, kaftan=_kaftan)


# ---------------------------------------------------------------------------------------------------------------- çizim
def ciz(cx, cy, s, yaw=0., pitch=0., roll=0., f=0, ifd='sakin', isik_='fener', bak=(0., 0.), kirp=0., govde=True, govde_yon=None, seed=3, T=None):
    """kahramanı çizer -> dict(katmanlar=[arkadan öne premultiplied RGBA], maske, nokta).  Bir çizim yaklaşık 1 saniye sürer.
    s: 120 (uzak) .. 750 (çok yakın); yaw -.65..+.65; bak = gözün yönü (x, y), en çok .06; kirp 0..1 göz kırpma;
    isik_: isik.ISIKLAR'dan bir ad ya da isik('fener', 'gece', t) sonucu; govde_yon = (yaw, pitch, roll), yazılmazsa başın yarısı"""
    T = dict(TASARIM, **(T or {}))
    L = isik_ if isinstance(isik_, dict) and 'acik' in isik_ else isik(isik_)
    p = Y.ifade(ifd)
    iz = Y.Iz(T, cx, cy, s, yaw, pitch, roll, .16 * p['agiz'])
    gy = govde_yon if govde_yon is not None else (.45 * yaw, .25 * pitch, .5 * roll)
    gv = GovdeIz(iz, *gy)
    pal, k = Y.palet(T, L), iz.k
    K = Kalem(T, iz, gv, L, pal, k, seed, f)
    lsx = 1. if (iz.H.R.T @ L['yon'])[0] >= 0 else -1.
    arka, gvd, on = Cel(), Cel(), Cel()
    golge = BASLIKLAR[T['baslik']](K, arka, on) if T['baslik'] != 'yok' else None
    if govde:
        GIYSILER[T['giysi']](K, arka, gvd)
    sac_on = Cel()
    if T['sac'] != 'yok':
        _sac(K, arka, sac_on, T['baslik'] == 'yok')
    bas = Cel()
    b = Y.yuz_ciz(bas, iz, T, L, pal, p, f, bak, kirp, seed, None if golge is None else iz.S(golge, .01, True, n=4))
    kat = [['arka', arka.layer(), .8, 18, 6], ['govde', gvd.layer(), .85, 24, 9], ['bas', bas.layer(), 1., 24, 9]]   # ad, katman, kenar ışığı
    delik = None
    if T['sakal'] != 'yok':
        sk = Cel()
        HP = Y._sakal(sk, iz, T, p, pal, k, seed + 800, L['murekkep'], f, lsx)
        sk = sk.layer()
        if T['sakal'] == 'tam':
            delik = HP
            hg = Y._hacim_golgesi(iz, L['yon'], T, pal['t0'] + .04)
            if hg:
                Cs = Cel(ss=1)
                Cs.fill(hg, '#ffffff', evenodd=True)
                m = cv2.GaussianBlur(Cs.layer()[..., 3], (0, 0), 1.2 * k + .5)[..., None]
                sk[..., :3] *= 1 - m * (1 - pal['golge']) * .9
        kat.append(['sakal', sk, .9, 12, 5])
    kat += [['sac', sac_on.layer(), .8, 10, 5], ['baslik', on.layer(), 1., 22, 8]]
    # başın ve sakalın gövdeye düşen gölgesi, sonra kenar ışığı
    yx, yy = L['yon'][0], -L['yon'][1]
    n = max(1e-3, math.hypot(yx, yy))
    ust = np.zeros((H, W), f32)
    for q in kat[2:]:
        ust = np.maximum(ust, q[1][..., 3])
    if govde and yy < .15 * n:
        g = float(np.clip(1 - L['yon'][2] * .6, .3, 1)) * .30 * s
        cs = cv2.warpAffine(ust, np.float32([[1, 0, -yx / n * g * .6], [0, 1, abs(yy / n) * g * .6 + .14 * s]]), (W, H))
        m = np.clip((cv2.GaussianBlur(cs, (0, 0), 1.2 + .004 * s) - .45) * 6, 0, 1)[..., None]
        kat[1][1][..., :3] *= 1 - m * (1 - pal['golge'])
    katmanlar = []
    for ad, q, guc, genis, sert in kat:
        o = kenar_isigi(q, L, k, guc, genis, sert)
        if ad == 'sakal' and delik is not None:                                     # ağız açıklığının kenarına ışık düşmez
            Ch = Cel(ss=1)
            Ch.fill(delik, '#ffffff')
            hm = cv2.dilate(Ch.layer()[..., 3], np.ones((3, 3), np.uint8), iterations=max(1, int(12 * k)))[..., None]
            o = q * hm + o * (1 - hm)
        katmanlar.append(o)
    maske = np.maximum(ust, np.maximum(katmanlar[0][..., 3], katmanlar[1][..., 3]))
    nokta = dict(gozL=iz.P([(.30, 0)])[0], gozR=iz.P([(-.30, 0)])[0], agiz=iz.P([(0, -.62)])[0], cene=iz.P([(0, -1.)])[0], tepe=iz.P3(np.array([(0, 1., 0)]))[0],
                 gogus=gv.P3(np.array([(0, -2.4, .5)]))[0])
    return dict(katmanlar=katmanlar, maske=maske, nokta=nokta, sil=b['sil'], isik=L)


def koy(img, d, op=1., parlaklik=1.):
    """katmanları resmin üstüne koyar; parlaklik < 1 karanlıkta bırakır (siluet), > 1 ışık vurmuş gibi açar"""
    for q in d['katmanlar']:
        img = img * (1 - q[..., 3:4] * op) + q[..., :3] * (op * parlaklik)
    return img


# ---------------------------------------------------------------------------------------------------------------- uzak duruş
def arkadan(x, y, boy, f=0, kol=1., isik_='gece', alevden=0., ruzgar=1., seed=3, T=None):
    """kahraman arkadan, ayakta, sağ kolu havada: uzak ve orta planlar için düz çizilmiş figür (yüz yok).
    (x, y) ayakların ortası, boy piksel; kol 0 aşağıda .. 1 havada; alevden 0..1 elindeki ateşin üstüne düşürdüğü sıcak ışık.
    -> dict(katman=RGBA, el=(x, y) havadaki elin ucu).  Giysi 'musamba' ya da 'kaftan', başlık TASARIM'daki gibi"""
    T = dict(TASARIM, **(T or {}))
    L = isik(isik_) if not isinstance(isik_, dict) else isik_
    k, ink = boy / 460., L['murekkep']
    r = lambda c: isikta(L, T.get(c, c))
    f2 = (f // 2) * 2
    ru = lambda i, a=1.: ruzgar * a * (.012 * math.sin(f2 * .45 + i * 1.1) + .006 * math.sin(f2 * .9 + i * 2.3))

    def P(q):
        return np.asarray(q, float) * [boy, -boy] + [x, y]
    C = Cel()
    golge = L['golge']
    sicak = rgb('#ff9c42')

    def parca(q, renk, isikli=None, golgeli=None, kose=(), n=8, kalin=3.6, sd=0, detay=None):
        S = spl(P(q), True, kose, n)
        C.fill(S, renk)
        C.clip(S)
        if detay:
            detay()
        if golgeli is not None:
            carp(C, spl(P(golgeli), True, n=6), golge)
        if isikli is not None and alevden > 0:
            C.fill(spl(P(isikli), True, n=6), np.clip(renk * .60 + sicak * .62, 0, 1), .85 * alevden)
        C.unclip()
        outline(C, S, kalin * k, ink, seed + sd)
        return S
    kaftan = T['giysi'] == 'kaftan'
    g, gk = r('giysi_renk'), r('giysi_koyu')
    for sg in (-1, 1):                                                              # çizmeler
        parca([(sg * .022, .16), (sg * .112, .16), (sg * .108, .05), (sg * .132, .012), (sg * .120, .0), (sg * .034, .0), (sg * .026, .05)], r('#2b2430'), sd=sg)
    # sol kol aşağıda
    parca([(-.115, .815), (-.172, .785), (-.212, .66), (-.236, .50), (-.170, .478), (-.140, .60), (-.105, .70)], g, golgeli=[(-.4, .9), (-.165, .82), (-.185, .6), (-.195, .4), (-.4, .4)], sd=3)
    parca([(-.232, .500), (-.172, .482), (-.168, .445), (-.198, .420), (-.234, .448)], r('ten'), sd=4)
    # etekleri rüzgârda açılan gövde
    e = [(-.218 + ru(0), .118 + ru(5)), (-.14 + ru(1), .100), (-.05 + ru(2), .120), (.04 + ru(3), .098), (.14 + ru(4), .122), (.250 + ru(5, 2.5), .135 + ru(1))]
    G = [(-.060, .862), (-.142, .822), (-.158, .72), (-.132, .585), (-.162, .36)] + e + [(.182 + ru(6), .36), (.132, .585), (.158, .72), (.142, .822), (.060, .862)]

    def kat():
        for i, (a, b) in enumerate((((-.07, .56), (-.120, .12)), ((-.02, .56), (-.035, .13)), ((.035, .56), (.05, .12)), ((.09, .56), (.150, .14)))):
            C.line(spl(P([a, ((a[0] + b[0]) / 2 + ru(i), (a[1] + b[1]) / 2), (b[0] + ru(i + 1), b[1])])), 2.6 * k, ink, taper=(.2, .4), seed=seed + 20 + i, alpha=.75)
        if not kaftan:
            C.line(spl(P([(-.155, .745), (0, .720), (.155, .745)])), 2.4 * k, ink, taper=(.1, .1), seed=seed + 25)                                # omuz robası
            C.line(spl(P([(-.155, .735), (0, .710), (.155, .735)])), 1.4 * k, gk, taper=(.1, .1), seed=seed + 26)
        else:
            for sg in (-1, 1):
                C.line(spl(P([(sg * .02, .84), (sg * .03, .5), (sg * .05, .16)])), 5. * k, r('giysi_serit'), taper=(.05, .05), seed=seed + 27)
        C.fill(P([(-.14, .588), (.14, .588), (.14, .553), (-.14, .553)]), gk if not kaftan else r('baslik_ic'))                                # kemer
        for sg in (-1, 1):
            C.fill(np.array([P([(sg * .055 + .010 * math.cos(a), .570 + .010 * math.sin(a))])[0] for a in np.linspace(0, 6.28, 14)]), r('dugme'))
    parca(G, g, golgeli=[(-.40, .95), (-.045, .90), (-.060, .70), (-.030, .55), (-.075, .35), (-.050, .05), (-.40, .05)],
          isikli=[(.30, .90), (.075, .86), (.100, .70), (.092, .58), (.145, .38), (.185, .1), (.40, .1)], sd=5, detay=kat)
    # sağ kol: aşağıdan havaya
    a0 = math.radians(-80 + 118 * kol)                                              # omuzdan dirseğe yön
    a1 = math.radians(-86 + 160 * kol)
    om = np.array([.128, .785])
    di = om + .150 * np.array([math.cos(a0), math.sin(a0)])
    bi = di + .175 * np.array([math.cos(a1), math.sin(a1)])

    def boru(p, q, w0, w1):
        d = (q - p) / (np.hypot(*(q - p)) + 1e-9)
        n_ = np.array([-d[1], d[0]])
        return [p + n_ * w0 - d * .02, (p + q) / 2 + n_ * (w0 + w1) * .52, q + n_ * w1, q + d * .012, q - n_ * w1, (p + q) / 2 - n_ * (w0 + w1) * .52, p - n_ * w0 - d * .02]
    el = bi + .030 * np.array([math.cos(a1), math.sin(a1)])
    parca([el + .024 * np.array([math.cos(t), 1.15 * math.sin(t)]) for t in np.linspace(0, 6.28, 9)[:-1]], r('ten'), isikli=[(el[0] - .01, el[1] + .04), (el[0] + .04, el[1] + .04), (el[0] + .04, el[1] - .03), (el[0] - .01, el[1] - .03)], sd=8)
    parca(boru(di, bi, .043, .040), g, isikli=boru(di + [-.020, .012], bi + [-.022, .004], .022, .020), sd=9)
    parca(boru(om, di, .054, .045), g, isikli=boru(om + [.0, .03], di + [0, .03], .018, .016), sd=10)
    # yaka
    if not kaftan:
        parca([(-.098, .880), (0, .868), (.098, .880), (.090, .815), (0, .800), (-.090, .815)], g, golgeli=[(-.2, .9), (-.02, .9), (-.02, .7), (-.2, .7)],
              isikli=[(.2, .9), (.055, .88), (.062, .78), (.2, .78)], kose=(0, 2, 3, 5), sd=11)
    # ense, başlık
    if T['baslik'] == 'firtina':
        b, bk = r('baslik_renk'), r('baslik_koyu')
        parca([(-.070, .930), (-.118, .900), (-.158, .862 + ru(1)), (-.128, .838), (-.060, .822 + ru(2)), (.0, .816 + ru(3)), (.060, .822 + ru(4)), (.128, .838), (.158, .862 + ru(5)), (.118, .900), (.070, .930)], b,
              golgeli=[(-.2, .95), (-.03, .95), (-.045, .80), (-.2, .78)], isikli=[(.2, .95), (.072, .94), (.100, .80), (.2, .78)], kose=(2, 8), sd=12)
        parca([(-.086, .915), (-.088, .948), (-.066, .985), (.0, 1.000), (.066, .985), (.088, .948), (.086, .915), (0, .900)], b, golgeli=[(-.2, 1.05), (-.02, 1.05), (-.035, .88), (-.2, .88)],
              isikli=[(.2, 1.02), (.040, 1.0), (.060, .90), (.2, .88)], kose=(0, 6), sd=13)
        C.line(spl(P([(-.087, .922), (0, .907), (.087, .922)])), 4.5 * k, bk, taper=(0, 0), seed=seed + 40)
        for u in (-.030, .030):
            C.line(spl(P([(u * .2, 1.0), (u, .96), (u * 1.25, .906)])), 2. * k, ink, taper=(.2, .2), seed=seed + 41, alpha=.7)
    else:
        parca([(-.060, .850), (-.066, .900), (-.050, .945), (0, .960), (.050, .945), (.066, .900), (.060, .850), (0, .835)], r('kil'), golgeli=[(-.2, 1.), (-.01, 1.), (-.02, .8), (-.2, .8)], sd=12)
        if T['baslik'] == 'sarik':
            parca([(-.050, .985), (-.036, 1.045), (0, 1.075), (.036, 1.045), (.050, .985)], r('baslik_ic'), sd=13)
            for i, (yy, w, eg) in enumerate(((1.000, .070, .010), (.965, .082, -.012), (.928, .080, .008))):
                parca([(-w, yy - eg), (-w * .8, yy + .022 - eg), (0, yy + .026), (w * .8, yy + .022 + eg), (w, yy + eg), (w * .8, yy - .022 + eg), (0, yy - .024), (-w * .8, yy - .022 - eg)], r('baslik_renk'),
                      golgeli=[(-.2, 1.1), (-.02, 1.1), (-.03, .8), (-.2, .8)], isikli=[(.2, 1.1), (.045, 1.1), (.05, .8), (.2, .8)], sd=14 + i, kalin=3.)
        elif T['baslik'] == 'bere':
            parca([(-.074, .912), (-.070, .960), (-.040, .992), (0, 1.), (.040, .992), (.070, .960), (.074, .912), (0, .902)], r('baslik_renk'), golgeli=[(-.2, 1.1), (-.02, 1.1), (-.03, .8), (-.2, .8)], sd=13)
    Lr = kenar_isigi(C.layer(), L, max(.5, k), 1., 14, 6)
    return dict(katman=Lr, el=P([el + .03 * np.array([math.cos(a1), math.sin(a1)])])[0], isik=L)
