"""EL: motor/el3b.py'nin üç boyutlu eli, avucu yukarıda, içinde küçük bir kandil.  Işık alevin kendisinden gelir: her piksel için
alevden o noktaya giden yöne bakılır, bu yüzden parmakların içi sıcak, dışı soğuktur.  Ten ve kol rengi TASARIM'dan alınır.

    d = el_ciz(cx, cy, s, kapan=.2, guc=1., isik_='gece')    -> dict(rgba, ox, oy, alev=(x, y) fitilin ekrandaki yeri, birim=ölçek)
    img = el_koy(img, d)

kapan 0 açık avuç .. 1 kapanan parmaklar.  Parmak uçları çok yakın çekimde sade kalır; eli ekranın yarısından büyük göstermeyin."""
import math

import cv2
import numpy as np

from motor import W, H, el3b as E
from motor.ink import Cel, spl
from motor.kit import outline
from motor.paint import f32, rgb
from kr.isik import isik
from kr.kahraman import TASARIM

_YAPI = E.build()
ACIK = E.pose(index=(24, 26, 14, 3), middle=(27, 30, 16, 0), ring=(30, 34, 18, -2), little=(33, 38, 20, -5), thumb=(4, 14, 18, 20, 0), wrist=(-8, 0), cup=.70)
KAPALI = E.pose(index=(44, 40, 22, 1.), middle=(48, 44, 24, 0), ring=(52, 48, 26, 0), little=(56, 52, 28, 1), thumb=(10, 20, 26, 28, 5), wrist=(-10, 0), cup=1.)
# BURASI DEĞİŞİR: elin duruşu.  ay = parmakların yönü, az = avucun baktığı yön (kamera uzayı: x sağ, y yukarı, z bize)
YON = dict(ay=(-.45, .45, -.77), az=(.0, .86, .50))                               # kahramanın kendi gözünden: avuç yukarı, parmaklar ileri
KOL_Y = .30                                                                        # kol ağzı bilekten ne kadar aşağıda (el birimi, 1 = 10 cm)
_POZ = {}


def _bulanik(F, m, sig):
    """alanı yalnızca maskenin içinde yumuşatır"""
    mf = m.astype(f32)
    a = cv2.GaussianBlur(F * (mf[..., None] if F.ndim == 3 else mf), (0, 0), sig)
    b = np.maximum(cv2.GaussianBlur(mf, (0, 0), sig), 1e-4)
    return a / (b[..., None] if F.ndim == 3 else b)


def _temiz(F, m, alan=200, sig=1.1):
    """küçük adaları ve delikleri siler, kenarı keskin ama tırtıksız bırakır"""
    b = (F > .5) & m
    for ters in (False, True):
        x = (~b & m) if ters else b
        n, lab, st, _ = cv2.connectedComponentsWithStats(x.astype(np.uint8), connectivity=8)
        kucuk = np.zeros(n, bool)
        kucuk[1:] = st[1:, cv2.CC_STAT_AREA] < alan
        b = (b | kucuk[lab]) if ters else (b & ~kucuk[lab])
    return np.clip((cv2.GaussianBlur(b.astype(f32), (0, 0), sig) - .5) * 2.2 + .5, 0, 1).astype(f32)


def _poz(cx, cy, s, kapan):
    """elin piksel piksel geometrisi (G-buffer).  Pahalı kısım budur (yaklaşık 1 sn); aynı duruş süreçte bir kez hesaplanır"""
    key = (round(cx), round(cy), round(s, 1), round(kapan, 3))
    if key not in _POZ:
        if len(_POZ) > 3:
            _POZ.pop(next(iter(_POZ)))
        p = E.blend(ACIK, KAPALI, kapan, drag=.25, order=(0, 1, 2, 3))
        R = E.axes(y=np.array(YON['ay'], float), z=np.array(YON['az'], float))
        cam = E.Cam(cx, cy, s * 4.6, 4.6)
        h = E.Hand(_YAPI, p, R, (0, 0, 0), cuff=dict(y=KOL_Y, thick=.10, flare=.05), arm_len=3.0)
        X, _, _ = h.on_volar([(.03, .50)])
        h = E.Hand(_YAPI, p, R, -X[0], cuff=h.cuff, arm_len=3.0)                    # avucun ortası dünyanın sıfırında
        g = E.render(h, cam, clip=(-40, -40, W + 40, H + 40), sky=E.unit(np.array([.2, .9, .4])), cast=False, pad=24)
        _POZ[key] = (p, h, cam, g)
    return _POZ[key]


def el_ciz(cx, cy, s, kapan=.15, guc=1., isik_='gece', alev=True, kalin=5.2, seed=5):
    """avucu (cx, cy)'de duran eli çizer; s = el biriminin (10 cm) piksel boyu; guc = alevin gücü (titreme burada verilir)"""
    T, L = TASARIM, isik(isik_)
    p, h, cam, g = _poz(cx, cy, s, kapan)
    m, grp = g.mask, g.grp
    kol = m & (grp == E.G_CUFF)
    az = E.unit(np.array(YON['az'], float))
    fl = az * .50 + np.array([0, .10, .06])                                          # alevin yeri (dünya)
    Ns = E.unit(_bulanik(g.N, m, 4.)).astype(f32)
    d = fl.astype(f32) - g.P
    r = np.linalg.norm(d, axis=-1)
    v = np.einsum('ijk,ijk->ij', Ns, d / np.maximum(r, 1e-3)[..., None])
    uzak = 1 / (1 + (r / 1.25) ** 2)                                                 # uzaklaştıkça sönen ışık
    ao = _bulanik(g.ao, m, 2.)
    cep = g.soft(.11 - ao)
    lit = _temiz(g.soft(v - .16) * cep, m, 500)
    parlak = _temiz(g.soft(v * (.45 + uzak) - .66) * cep, m, 400)
    kenar = _temiz(g.soft(Ns @ L['yon'].astype(f32) - .45) * (1 - lit), m, 300)      # soğuk gökten gelen karşı ışık
    if not alev:
        lit, parlak, kenar = _temiz(g.soft(Ns @ L['yon'].astype(f32) - .15) * cep, m, 500), 0 * lit, 0 * lit
    guc = guc if alev else 1.
    ten, kr = rgb(T['ten']), rgb(T['giysi_renk'])
    boya = np.empty(m.shape + (3,), f32)
    boya[:] = ten
    boya[kol] = kr
    sicak = rgb('#ffd3a0') if alev else L['taban']
    golge = boya * L['taban'] * L['golge'] * 1.05
    col = golge.copy()
    E.mix(col, np.clip(ten * L['taban'] * L['golge'] * 1.9, 0, 1), np.ascontiguousarray(kenar * (~kol), f32))
    E.mix(col, np.clip(kr * L['taban'] * L['golge'] * 1.9, 0, 1), np.ascontiguousarray(kenar * kol, f32))
    a = (lit * np.clip(.35 + 1.1 * uzak, 0, 1) * guc)[..., None]
    col = col * (1 - np.clip(a, 0, 1)) + boya * sicak * np.maximum(a, 0)
    col = col + (parlak * uzak * guc * .30)[..., None] * rgb('#ffb060')
    # siluet altına boya
    C = E.Sheet(m.shape[1], m.shape[0], g.ox, g.oy)
    sil = E.outlines(g, sig=1.3, min_hole=150)
    mf = m.astype(f32)
    tas = cv2.GaussianBlur(col * mf[..., None], (0, 0), 1.5) / np.maximum(cv2.GaussianBlur(mf, (0, 0), 1.5), 1e-3)[..., None]
    C.over(np.where(m[..., None], col, tas).astype(f32), C.poly_cov([q for q, _ in sil], evenodd=True) * cv2.dilate(mf, np.ones((5, 5), np.uint8)))
    # mürekkep: eklem kıvrımları, avuç çizgileri, parçaların kenarları, siluet
    D = Cel(m.shape[1], m.shape[0], g.ox, g.oy)
    ink = L['murekkep'] if not alev else rgb('#1a0e14')

    def yuzey(X, N, ok, w, sd, al=.8):
        var = np.isfinite(X).all(-1)                                             # yüzeyde karşılığı olmayan noktalar
        vis, Q = g.visible(np.where(var[:, None], X, 0.), np.where(var[:, None], N, 0.))
        ok = ok & var
        for q0, q1 in E.runs(vis & ok, min_len=4):
            D.line(Q[q0:q1], w, ink, taper=(.4, .45), press=.25, seed=sd + q0, alpha=al)
    for i, ad in enumerate(E.FINGERS):
        boy = _YAPI['seg'][ad][0]
        for j, (ek, yer, a0, a1, w) in enumerate(((ad + '1', .0, -40, 34, .46), (ad + '2', .002, -32, 28, .36), (ad + '0', boy * .32, -44, 40, .38))):
            X, N, ok = h.ring(ek, yer, np.linspace(a0, a1, 15))
            yuzey(X, N, ok, kalin * w, seed + 30 * i + 5 * j)
    for j, cizgi in enumerate(([(-.40, .66), (-.17, .705), (.07, .755), (.19, .835)], [(.33, .63), (.10, .565), (-.15, .50), (-.27, .47)], [(.33, .645), (.165, .505), (.105, .31), (.14, .12)])):
        X, N, ok = h.on_volar(E.resample(spl(cizgi), .02))
        yuzey(X, N, ok, kalin * .42, seed + 200 + 9 * j, .7)
    for y_, sd in ((KOL_Y + .07, 1), (KOL_Y + .11, 2)):                              # kol ağzının dikişi
        X, N, ok = h.ring('arm', -y_, np.linspace(-175, 175, 120), lift=.004)
        yuzey(X, N, ok, kalin * .34, seed + 300 + sd, .7)
    for y_ in (.75, 1.15, 1.6):                                                      # kolun kırışıkları
        X, N, ok = h.ring('arm', -y_, np.linspace(-60, 40, 30), lift=.004)
        yuzey(X, N, ok, kalin * .45, seed + 310 + int(y_ * 9), .7)
    for k, (q, gu, tur) in enumerate(E.edges(g, d0=.02, d1=.08, sig=3., corner=15.)):
        if len(q) > 3:
            D.line(q, kalin * (.66 if tur == 'occ' else .42), ink, taper=(.2, .2), press=.2, seed=seed + 11 + k)
    for k, (q, _) in enumerate(sil):
        D.line(q, kalin * 1.05, ink, closed=True, press=.2, seed=seed + 400 + k, tremor=.25)
    K = D.rgba()
    Lr = C.rgba()
    Lr = Lr * (1 - K[..., 3:4]) + K
    o = cam.px(np.array([[0., 0., 0.]]))[0]
    return dict(rgba=Lr, ox=g.ox, oy=g.oy, alev=o + np.array([.0, -.27]) * s, avuc=o, birim=s, isik=L)


def el_koy(img, d):
    from motor.ink import over_roi
    return over_roi(np.ascontiguousarray(img), d['rgba'], d['ox'], d['oy'])


def kandil(d, renk='#a8683a'):
    """avuçtaki küçük toprak kandil -> Cel katmanı (alev bunun üstüne konur)"""
    x, y = d['alev']
    u = d['birim']
    C = Cel()
    ink = '#1a0e14'
    ge, dip = .235 * u, y + .20 * u
    g = spl([(x - ge, y + .02 * u), (x - ge * 1.04, y + .08 * u), (x - ge * .70, dip - .03 * u), (x, dip), (x + ge * .70, dip - .03 * u), (x + ge * 1.04, y + .08 * u), (x + ge, y + .02 * u)], n=8)
    C.fill(g, renk)
    C.clip(g)
    C.fill([(x - ge * 1.2, y - 9), (x - ge * .40, y - 9), (x - ge * .25, dip + 5), (x - ge * 1.2, dip + 5)], '#54301f')
    C.fill([(x + ge * .30, y - 9), (x + ge * .70, y - 9), (x + ge * .52, dip + 5), (x + ge * .20, dip + 5)], '#e2a260')
    C.line(spl([(x - ge * 1.1, y + .085 * u), (x, y + .125 * u), (x + ge * 1.1, y + .085 * u)]), .016 * u, ink, taper=(0, 0), seed=4, alpha=.6)
    C.unclip()
    C.line(g, .026 * u, ink, taper=(.1, .1), seed=1)
    a = np.linspace(0, 2 * math.pi, 40)[:-1]
    agiz = np.c_[x + ge * np.cos(a), y + .02 * u + .055 * u * np.sin(a)]
    C.fill(agiz, '#ffdf9a')
    C.fill(np.c_[x + ge * .82 * np.cos(a), y + .026 * u + .038 * u * np.sin(a)], '#d9822e')
    outline(C, agiz, .020 * u, ink, 2)
    return C.layer()


def el_alevi(d, t, guc=1., yat=0.):
    """kandilin alevi -> FX(katman, ışık): iki dil halinde çizilmiş alev + parıltı; yat = rüzgârla yatma (radyan)"""
    from motor.fx_core import FX, glow_poly
    from motor.fx_fire import flames
    x, y = d['alev']
    u = d['birim']
    pal = dict(rim='#e2551a', body='#ff8a22', amber='#ffb23e', hot='#ffe07a', core='#fff8d8', ink='#6a2410', dark='#2a0507', maroon='#5c0c0a')
    C = Cel()
    taban = np.array([(x - .095 * u, y + .03 * u), (x + .095 * u, y + .03 * u)])
    flames(C, taban, 1.0 * u * guc, t, 5, n=6, pal=pal, rows=1, b=.17, hz=1.1, sway=.10, lean=yat, spread=.05, lw=.010 * u)
    flames(C, taban, .66 * u * guc, t + .4, 9, n=3, pal=pal, hot=True, rows=1, b=.20, hz=1.3, sway=.08, lean=yat, lw=.008 * u)
    L = C.layer()
    a = np.linspace(0, 2 * math.pi, 24)[:-1]
    dis = np.c_[x + yat * .3 * u + .12 * u * np.cos(a), y - .26 * u * guc + .30 * u * np.sin(a)]
    return FX(L, glow_poly([dis], pal['amber'], r=(.10 * u, .42 * u), wts=(.6, .55), amt=.9 * guc))
