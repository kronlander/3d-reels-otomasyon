"""BEBEK: her "… olarak doğsaydın" filminin son sahnesi.  Kahramanın bebekliği: aynı göz rengi ve aynı başlık (TASARIM'dan gelir), küçük bir kayık beşikte.

    kat = ciz(x, y, s, f=f, ifd=dict(ac=1., mutlu=.3), bak=(0, 0), egim=0.)     -> [RGBA katmanlar], arkadan öne
    img = koy(img, kat, sallan=.02, mil=(960, 1000))                            # beşikle birlikte hafifçe sallanır

(x, y) başın ortası, s = kafatasının yarıçapı (piksel).  Baş, birbirine kaynaşmış kürelerden oluşur ve piksel piksel gölgelenir."""
import math
from types import SimpleNamespace

import cv2
import numpy as np

from motor import W, H
from motor.ink import Cel, spl
from motor.karakter import mir
from motor.kit import outline, contours
from motor.paint import f32
from kr import kahraman as KH
from kr import yuz as Y
from kr.isik import isik, isikta, kenar_isigi
from kr.sekil import donus, carp

# BURASI DEĞİŞİR: bebeğin teni, battaniyesi, beşiği.  Göz rengi ve başlık kahramandan gelir
BEBEK = dict(ten='#e8b08a', yanak='#e8715c', dudak='#c4655a', kas='#8a5a3c', sac='#8a5a3c', battaniye='#2f4a7c', serit='#e9e2d0',
             besik='#8a5630', besik_ic='#4a2a1c', baslik_boy=1.34)


class Bas:
    """kafatası, iki tombul yanak, ağız çevresi, gıdı: beş küre"""
    KURE = np.array([(0, .12, 0, 1.0), (-.50, -.42, .33, .55), (.50, -.42, .33, .55), (0, -.58, .45, .33), (0, -.52, .08, .50)], float)

    def __init__(self, x, y, s, yaw, pitch, roll):
        self.x, self.y, self.s, self.R, self.k, self.yaw = x, y, s, donus(yaw, pitch, roll), s / 300., yaw
        self.c = np.c_[self.KURE[:, :3] @ self.R.T, self.KURE[:, 3]]

    @staticmethod
    def alan(X, Yy, c):
        """kürelerin yumuşak birleşimi: -> derinlik, normal, kenara uzaklık"""
        dx, dy = X[..., None] - c[:, 0], Yy[..., None] - c[:, 1]
        d2, r = dx * dx + dy * dy, c[:, 3]
        sd = np.sqrt(d2) - r
        q = np.sqrt(np.maximum(r * r - d2, 0))
        ze = c[:, 2] + q - 3 * np.maximum(sd, 0)
        m = ze.max(-1, keepdims=True)
        w = np.exp((ze - m) / .06)
        ws = w.sum(-1, keepdims=True)
        z = (m + .06 * np.log(ws))[..., 0] - .021
        w = w / ws
        n = np.stack([(w * dx / r).sum(-1), (w * dy / r).sum(-1), (w * q / r).sum(-1)], -1)
        n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-6
        mn = sd.min(-1, keepdims=True)
        return z, n, (mn - .075 * np.log(np.exp(-(sd - mn) / .075).sum(-1, keepdims=True)))[..., 0]

    def P3(self, Q):
        q = np.asarray(Q, float) @ self.R.T
        g = 1 / (1 - np.clip(q[..., 2] * .06, -.4, .4))
        return np.stack([self.x + q[..., 0] * g * self.s, self.y - q[..., 1] * g * self.s], -1)

    def P(self, xy, dz=0.):
        xy = np.atleast_2d(np.asarray(xy, float))
        return self.P3(np.c_[xy, self.alan(xy[:, 0], xy[:, 1], self.KURE)[0] + dz])

    def S(self, xy, dz=0., kapali=False, n=8):
        return spl(self.P(xy, dz), kapali, n=n)


def _goz(C, b, sg, p, pal, k, bak, seed):
    ac = p['ac']
    x0, y0, w, h = .345, -.09, .212, .182

    def E(L):
        return [(sg * (x0 + u * w), y0 + v * h) for u, v in L]
    us = (-1.0, -.62, -.05, .55, 1.0)
    acik, kapa = np.array([.0, .66, .96, .78, .10]), np.array([.0, -.40, -.52, -.38, .10])
    U = b.S(E(zip(us, kapa + (acik - kapa) * ac)), .01)
    A = b.S(E(zip(us, np.array([.0, -.64, -.86, -.62, .10]) + .34 * p['mutlu'] * np.array([0, .8, 1., .8, 0]))), .01)
    if ac > .10:
        Q = np.vstack([U, A[::-1]])
        C.fill(Q, pal['ak'])
        C.clip(Q)
        c = b.P([(sg * x0 + bak[0], y0 - .010 + bak[1])], .02)[0]
        R = .142 * b.s
        C.fill(Y._yuvar(c, R, R * 1.05), pal['iris_koyu'])
        C.fill(Y._yuvar(c + [0, R * .16], R * .84, R * .76), pal['iris'])
        C.fill(Y._yuvar(c + [0, R * .42], R * .56, R * .38), np.clip(pal['iris'] * 1.35, 0, 1), .8)
        C.fill(Y._yuvar(c, R * .50, R * .54), '#120b10')
        C.fill(np.vstack([U - [0, 30 * k], (U + [0, .30 * h * b.s])[::-1]]), pal['ak_golge'], .55)
        C.fill(Y._yuvar(c + [R * .32, -R * .36], R * .30, R * .30), '#ffffff')
        C.fill(Y._yuvar(c + [-R * .40, R * .40], R * .13, R * .13), '#ffffff', .9)
        C.unclip()
        C.line(A[int(len(A) * .12):], 2.4 * k, pal['cizgi'], taper=(.4, .3), press=.3, seed=seed + 4 + sg, alpha=.7)
    C.line(U, (8.0 if ac > .1 else 6.) * k, pal['murekkep'], taper=(.18, .10), press=.22, seed=seed + sg)
    if ac > .4:
        C.line(b.S(E([(-.45, acik[1] + .46), (.15, acik[2] + .36), (.85, acik[3] + .18)]), .02), 2.0 * k, pal['cizgi'], taper=(.5, .5), seed=seed + 9 + sg, alpha=.6)
    ks = p['kas']
    q = b.S(mir([(.15, .235 + .05 * ks), (.30, .30 + .06 * ks), (.47, .26 + .05 * ks)], sg), .02)
    C.line(q, .040 * b.s, pal['kas'], taper=(.35, .6), press=.15, seed=seed + 30 + sg, tmin=.3)


def ciz(x, y, s, f=0, yaw=0., pitch=0., roll=0., ifd=None, bak=(0., 0.), isik_='oda', baslik_kay=0., seed=10, T=None):
    """bebek + battaniye + kayık beşik.  ifd: ac göz açıklığı 0..1, mutlu -1 (büzük ağız) .. 1 (gülümseme), kas -1 .. 1 (kaş kalkar).
    baslik_kay 0..1: başlık gözlerin üstüne kayar"""
    T = dict(KH.TASARIM, **(T or {}))
    p = dict(ac=1., mutlu=.2, kas=0.)
    p.update(ifd or {})
    L = isik_ if isinstance(isik_, dict) else isik(isik_)
    r = lambda c: isikta(L, BEBEK.get(c, c))
    b = Bas(x, y, s, yaw, pitch, roll)
    k, ink = b.k, L['murekkep']
    ten = r('ten')
    pal = dict(golge=L['golge'], acik=L['acik'], murekkep=ink, t0=L['t0'], t1=L['t1'], ak=isikta(L, '#fbf3e6'), ak_golge=isikta(L, '#fbf3e6') * L['golge'] ** .5,
               iris=isikta(L, T['goz'], .4), iris_koyu=isikta(L, T['goz'], .4) * .30, kas=r('kas'), cizgi=ten * L['golge'] * .8)
    # ---- baş: piksel piksel üç düz ton
    x0, y0, x1, y1 = max(0, int(x - 1.5 * s)), max(0, int(y - 1.4 * s)), min(W, int(x + 1.5 * s)), min(H, int(y + 1.4 * s))
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(f32)
    _, n, sd = b.alan((xx - x) / s, -(yy - y) / s, b.c)
    a = np.clip(.5 - sd * s, 0, 1).astype(f32)
    yb = -(yy - y) / s
    d = n @ L['yon'].astype(f32) + .85 * np.clip((-.38 - yb) / .35, 0, 1) * np.exp(-((xx - x) / (.80 * s)) ** 4)                        # battaniyeden yansıyan ışık
    gy, gx = np.gradient(d)
    fw = np.abs(gx) + np.abs(gy) + 1e-4
    t0, t1 = np.clip((d - .16) / fw + .5, 0, 1)[..., None], np.clip((d - 1.1 * np.clip(.12 - yb, 0, 1) - .90) / fw + .5, 0, 1)[..., None]      # ışık düzlemi yalnız alında
    col = ten * L['golge'] * 1.12 * (1 - t0) + ten * t0
    col = col * (1 - t1) + np.clip(ten * L['kazanc'], 0, 1) * t1
    yuz = np.zeros((H, W, 4), f32)
    yuz[y0:y1, x0:x1] = np.dstack([col * a[..., None], a])
    dis = max(contours(a, min_len=40), key=len) + [x0, y0]
    C = Cel()
    C.clip(dis)
    for sg in (-1, 1):                                                              # yanaklar
        q = [(sg * .56 + .17 * math.cos(t), -.40 + .095 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 26)[:-1]]
        C.fill(b.S(q, .01, True, n=3), r('yanak'), .38)
        for i in range(3):
            u = sg * .56 - .075 + .075 * i
            C.line(b.S([(u + .018, -.355), (u - .022, -.445)], .015), 2.4 * k, r('yanak'), taper=(.3, .3), seed=seed + 60 + i + 3 * sg, alpha=.8)
    C.unclip()
    for sg in (-1, 1):
        _goz(C, b, sg, p, pal, k, bak, seed + 80)
    C.fill(b.S([(-.034, -.300), (-.072, -.365), (-.066, -.415), (-.028, -.430), (-.046, -.385)], .06, True), pal['cizgi'], .7)               # burun
    C.line(b.S([(-.062, -.398), (-.034, -.426), (0, -.433), (.034, -.426), (.060, -.402)], .07), 2.8 * k, ink, taper=(.4, .4), seed=seed + 100, alpha=.85)
    C.fill(Y._yuvar(b.P([(.024, -.365)], .075)[0], 6 * k, 4 * k, 14), np.clip(ten * 1.35, 0, 1), .9)
    m, cy = p['mutlu'], -.615                                                         # ağız
    w = .105 + .035 * max(m, 0)
    q = [(-w, cy + .050 * m), (-w * .5, cy - .008 * m), (0, cy - .022 * m), (w * .5, cy - .008 * m), (w, cy + .050 * m)]
    if m > .45:                                                                     # açık gülümseme
        ag = b.S(q + [(w * .55, cy - .075 * m), (0, cy - .115 * m), (-w * .55, cy - .075 * m)], .02, True)
        C.fill(ag, '#6a1f2a')
        C.clip(ag)
        C.fill(b.S([(-.07, cy - .115), (0, cy - .060), (.07, cy - .115), (0, cy - .16)], .02, True), r('dudak'))
        C.unclip()
        outline(C, ag, 2.8 * k, ink, seed + 111)
    else:
        C.fill(b.S([(-.045, cy - .030 - .01 * m), (0, cy - .022), (.045, cy - .030 - .01 * m), (0, cy - .066)], .02, True), r('dudak'), .75)
        C.line(b.S(q, .02), 3.8 * k, ink, taper=(.30, .30), press=.25, seed=seed + 111)
    if T['baslik'] == 'yok':                                                        # başlıksız kahramanın bebeği: birkaç tel saç
        rg = np.random.default_rng(seed)
        for i in range(12):
            u = -.40 + .80 * (i + .5) / 12
            ln = rg.uniform(.10, .22)
            z = math.sqrt(max(0., 1 - u * u - .90 ** 2 + .1))
            C.line(spl(b.P3(np.array([(u, .98, z), (u * 1.2 + .03, 1.06 + ln * .5, z), (u * 1.4 + rg.uniform(-.05, .12), 1.02 + ln, z)]))), 2.6 * k, r('sac'), taper=(.1, .9), seed=seed + 200 + i)
    outline(C, dis, 5.4 * k, ink, seed + 120, tremor=.25)
    q = C.layer()
    yuz = yuz * (1 - q[..., 3:4]) + q
    # ---- başlık: kahramanınkinin aynısı, bebeğe biraz büyük gelir
    arka, on = Cel(), Cel()
    for sg in (-1, 1):                                                              # kulaklar
        kl = spl(b.P3(np.c_[mir([(.90, .02), (1.02, .05), (1.10, -.06), (1.08, -.22), (.98, -.30), (.88, -.24)], sg), np.full(6, -.05)]), True, n=6)
        arka.fill(kl, ten if sg * L['yon'][0] > 0 else ten * L['golge'])
        outline(arka, kl, 4. * k, ink, seed + 42)
    if T['baslik'] != 'yok':
        o, kz = BEBEK['baslik_boy'], .46 * baslik_kay
        iz = SimpleNamespace(P3=lambda Q: b.P3(np.asarray(Q, float) * o + [0, .085 - kz, .02 + .10 * baslik_kay]), H=SimpleNamespace(R=b.R), yaw=yaw)
        KH.BASLIKLAR[T['baslik']](KH.Kalem(T, iz, None, L, dict(pal, ten=ten), k * 1.15, seed + 500, f), arka, on)
        g = [(-1.45, .95), (1.45, .95), (1.45, .30 - kz), (1.05, .30 - kz), (.6, .345 - kz), (0, .375 - kz), (-.6, .345 - kz), (-1.05, .30 - kz), (-1.45, .30 - kz)]     # alna düşen gölge
        Cg = Cel(ss=1)
        Cg.clip(dis)
        Cg.fill(b.P(np.array(g) * [.93, 1.]), '#ffffff')
        m_ = Cg.layer()[..., 3:4]
        par = yuz[..., :3].sum(-1, keepdims=True) / np.maximum(yuz[..., 3:4], 1e-3) / float(np.sum(ten))
        m_ = m_ * np.clip((par - (1 + float(np.mean(L['golge']))) / 2) * 12 + .5, 0, 1)                 # zaten gölgede olan yanak ikinci kez kararmasın
        yuz[..., :3] *= 1 - m_ * (1 - L['golge'])
    # ---- battaniye, yumruklar, kayık beşik
    B = Cel()
    u = lambda q: np.asarray(q, float) * [s, -s] + [x, y]
    bat, serit = r('battaniye'), r('serit')
    gb = spl(u([(-.62, -.82), (-1.05, -1.02), (-1.50, -1.45), (-1.62, -2.1), (1.62, -2.1), (1.50, -1.45), (1.05, -1.02), (.62, -.82), (.3, -.96), (0, -1.0), (-.3, -.96)]), True, n=8)
    B.fill(gb, bat)
    B.clip(gb)
    for y_ in (-1.18, -1.52):
        B.fill(np.vstack([spl(u([(-1.8, y_ - .16), (-.7, y_ + .02), (0, y_ - .03), (.7, y_ + .02), (1.8, y_ - .16)])), spl(u([(-1.8, y_ - .26), (-.7, y_ - .07), (0, y_ - .12), (.7, y_ - .07), (1.8, y_ - .26)]))[::-1]]), serit)
    carp(B, u([(-2., -.7), (-.55, -.7), (-.30, -1.05), (-.55, -1.5), (-.4, -2.3), (-2., -2.3)]), L['golge'])
    carp(B, spl(u([(-.9, -.8), (0, -1.12), (.9, -.8), (.55, -1.12), (0, -1.28), (-.55, -1.12)]), True), L['golge'])
    B.unclip()
    outline(B, gb, 4.6 * k, ink, seed + 130)
    for i, q in enumerate(([(-.55, -1.0), (-.75, -1.3), (-.70, -1.7)], [(.50, -1.0), (.72, -1.3), (.75, -1.7)], [(.05, -1.25), (.10, -1.5), (.02, -1.8)])):
        B.line(spl(u(q)), 2.6 * k, ink, taper=(.2, .6), seed=seed + 131 + i, alpha=.7)
    for sg in (-1, 1):                                                              # battaniyeyi tutan minik yumruklar
        c = np.array([sg * .60, -1.10 + .012 * math.sin(f * .3 + sg)])
        ym = [(c[0] + .20 * math.cos(t) * (1 + .06 * math.sin(3 * t)), c[1] + .175 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 18)[:-1]]
        Q = spl(u(ym), True, n=4)
        B.fill(Q, ten)
        B.clip(Q)
        carp(B, u([(c[0] - .4, c[1] + .3), (c[0] - .06, c[1] + .3), (c[0] - .10, c[1] - .3), (c[0] - .4, c[1] - .3)]), L['golge'])
        for i in range(3):
            xx_ = c[0] - .09 + .09 * i
            B.line(spl(u([(xx_, c[1] - .17), (xx_ + .012, c[1] - .08), (xx_ - .004, c[1] - .01)])), 2.6 * k, pal['cizgi'], taper=(.2, .4), seed=seed + 140 + i)
        B.unclip()
        outline(B, Q, 4. * k, ink, seed + 145)
    K = Cel()                                                                       # beşik: önde bindirme tahtalı küçük kayık
    ust = spl(u([(-2.55, -.78), (-2.0, -1.28), (-1.2, -1.52), (0, -1.60), (1.2, -1.54), (2.0, -1.32), (2.5, -.95)]), n=10)
    alt = spl(u([(-1.55, -2.95), (0, -3.05), (1.6, -2.95)]), n=10)
    gv = np.vstack([ust, spl(u([(2.5, -.95), (2.30, -2.0), (1.6, -2.95)]), n=8), alt[::-1], spl(u([(-1.55, -2.95), (-2.35, -1.9), (-2.55, -.78)]), n=8)])
    K.fill(gv, r('besik'))
    K.clip(gv)
    for i in range(5):                                                              # tahtalar
        t = .20 + .19 * i
        q = ust * (1 - t) + np.c_[np.interp(np.linspace(0, 1, len(ust)), np.linspace(0, 1, len(alt)), alt[:, 0]), np.interp(np.linspace(0, 1, len(ust)), np.linspace(0, 1, len(alt)), alt[:, 1])] * t
        K.fill(np.vstack([q, (q + [0, .055 * s])[::-1]]), r('besik_ic'), .55)
        K.line(q, 3.2 * k, ink, taper=(.02, .02), seed=seed + 150 + i)
        K.line(q + [0, -.022 * s], 1.8 * k, np.clip(r('besik') * 1.5, 0, 1), taper=(.1, .1), seed=seed + 156 + i, alpha=.6)
    carp(K, u([(-3., -.5), (-1.25, -.5), (-.75, -1.7), (-1.0, -3.2), (-3., -3.2)]), L['golge'])
    K.unclip()
    kn = np.vstack([ust + [0, -.075 * s], (ust + [0, .055 * s])[::-1]])                 # küpeşte
    K.fill(kn, np.clip(r('besik') * 1.25, 0, 1))
    outline(K, gv, 5.2 * k, ink, seed + 160)
    outline(K, kn, 4.0 * k, ink, seed + 161)
    kat = [kenar_isigi(arka.layer(), L, k, .9, 18, 6), kenar_isigi(yuz, L, k, .9, 20, 7), kenar_isigi(on.layer(), L, k, 1., 18, 7)]
    bt = B.layer()
    m_ = cv2.GaussianBlur(cv2.warpAffine(yuz[..., 3], np.float32([[1, 0, -.10 * s], [0, 1, .16 * s]]), (W, H)), (0, 0), 1.5)[..., None]
    bt[..., :3] *= 1 - np.clip(m_ * 1.2, 0, 1) * (1 - L['golge']) * .9                 # başın battaniyeye düşen gölgesi
    return kat[:1] + [kenar_isigi(bt, L, k, .8, 18, 6)] + kat[1:] + [kenar_isigi(K.layer(), L, k, .9, 20, 7)]


def koy(img, kat, sallan=0., mil=(W / 2, H + 60)):
    """katmanları resmin üstüne koyar; sallan (radyan) hepsini mil noktası çevresinde birlikte döndürür"""
    A = cv2.getRotationMatrix2D((float(mil[0]), float(mil[1])), math.degrees(sallan), 1.)
    for q in kat:
        if abs(sallan) > 1e-5:
            q = cv2.warpAffine(q, A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)      # dönerken alt kenarda boşluk açılmasın
        img = img * (1 - q[..., 3:4]) + q[..., :3]
    return img
