"""Üç boyutlu şekilden düz boyalı çizim (cel) çıkaran genel parçalar.  Yüz, şapka, ceket, bebek beşiği: hepsi buradan geçer.

Yöntem: şekil bir ızgara olarak tutulur (satır x sütun x 3 nokta).  Izgara ekrana düşürülür, dış çizgisi tek renkle dolar,
ışığa dönük olmayan yerler tek ve SERT kenarlı bir gölge şekli olur, ışığa en dönük yerler açık bir düzlem olur, en son mürekkep
çizgisi çekilir.  Gölge ve ışık şekilleri üç boyuttan hesaplandığı için baş dönünce doğru yerde kalır."""
import math

import cairo
import cv2
import numpy as np

from motor.ink import resample
from motor.karakter import cr3
from motor.kit import contours, outline
from motor.paint import rgb

f32 = np.float32


def yumusak(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def donus(yaw, pitch, roll):
    """önce y (sağa sola), sonra x (yukarı aşağı), sonra ekran ekseni (yana yatma) çevresinde dönüş matrisi"""
    cy, sy, cp, sp, cr, sr = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll)
    ty = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    tx = np.array([[1, 0, 0], [0, cp, sp], [0, -sp, cp]])
    tz = np.array([[cr, sr, 0], [-sr, cr, 0], [0, 0, 1]])
    return tz @ (tx @ ty)


# ---------------------------------------------------------------------------------------------------------------- ızgaralar
def normaller(G, merkez=None, yon=None):
    """ızgaranın yüzey normalleri; merkez verilirse ondan dışa, yon verilirse o yöne bakacak biçimde çevrilir"""
    n = np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0))
    n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9
    if yon is not None:
        return n if float((n @ np.asarray(yon, float)).mean()) >= 0 else -n
    c = G.reshape(-1, 3).mean(0) if merkez is None else np.asarray(merkez, float)
    return n if float(((G - c) * n).sum(-1).mean()) >= 0 else -n


def kubbe(ys, en, on, arka, p=2.2, cz=0., nf=84, kay=None):
    """yatay dilimlerden kapalı kabuk: ys yükseklikler, en yarı genişlik, on/arka derinlik (hepsi aynı uzunlukta diziler).
    kay = her dilimin (x, z) kayması"""
    if len(ys) < 22:                                                                # az dilim verildiyse ara dilimler yumuşak eklenir
        n = max(2, int(math.ceil(30 / (len(ys) - 1))))
        tb = [np.asarray(v, float)[:, None] for v in (ys, en, on, arka)] + ([] if kay is None else [np.asarray(kay, float)])
        tb = cr3(np.hstack(tb), n)
        ys, en, on, arka = tb[:, 0], np.maximum(tb[:, 1], 1e-3), np.maximum(tb[:, 2], 1e-3), np.maximum(tb[:, 3], 1e-3)
        kay = tb[:, 4:] if kay is not None else None
    ys, en, on, arka = (np.asarray(v, float)[:, None] for v in (ys, en, on, arka))
    ph = np.linspace(-math.pi, math.pi, nf)[None]
    s, c = np.sin(ph), np.cos(ph)
    r = (np.abs(s) ** p + np.abs(c) ** p) ** (-1. / p)
    G = np.stack([en * s * r, np.repeat(ys, nf, 1), cz + np.where(c >= 0, on, arka) * c * r], -1)
    if kay is not None:
        G[..., 0] += np.asarray(kay, float)[:, :1]
        G[..., 2] += np.asarray(kay, float)[:, 1:]
    return G


def simit(cx, cy, cz, rx, rz, tup, egim=0., duz=1., nu=72, nv=18, a0=-math.pi, a1=math.pi):
    """halka (atkı, sarık katı, halat): merkez, halka yarıçapları, tüp yarıçapı; egim = yana yatma (radyan), duz = tüpün boyu/eni"""
    u = np.linspace(a0, a1, nu)[None]
    v = np.linspace(-math.pi, math.pi, nv)[:, None]
    tup = tup * np.ones_like(u) if np.ndim(tup) == 0 else np.interp(u, np.linspace(a0, a1, len(tup)), tup)
    R = 1 + 0 * v
    x = (rx * R + tup * np.cos(v)) * np.sin(u)
    z = (rz * R + tup * np.cos(v)) * np.cos(u)
    y = tup * np.sin(v) * duz + x * math.tan(egim)
    return np.stack([cx + x, cy + y, cz + z], -1)


def simit_normali(G):
    """simit ızgarasının normalleri: tüpün ortasından dışa"""
    n = G - G[:-1].mean(0, keepdims=True)
    return n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9)


# ---------------------------------------------------------------------------------------------------------------- ekranda şekiller
def _izo(mask, up, P):
    """parametre ızgarasındaki maskenin kenarları -> ekran çizgileri"""
    cs = cv2.findContours(mask.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)[-2]
    ny, nf = P.shape[:2]
    mx, my = P[..., 0].astype(f32), P[..., 1].astype(f32)
    out = []
    for c in cs:
        c = c[:, 0].astype(f32)
        if len(c) < 8:
            continue
        u = np.clip((c[:, 0] + .5) / up - .5, 0, nf - 1)[None]
        v = np.clip((c[:, 1] + .5) / up - .5, 0, ny - 1)[None]
        out.append(np.c_[cv2.remap(mx, u, v, cv2.INTER_LINEAR)[0], cv2.remap(my, u, v, cv2.INTER_LINEAR)[0]].astype(float))
    return out


def dis_cizgi(Ps, adim=3., bakis=None):
    """ekrana düşmüş bir ya da birkaç ızgaranın ortak dış çizgisi; bakis verilirse (ny, nf) yalnızca bize bakan yüzler sayılır"""
    Ps = [Ps] if isinstance(Ps, np.ndarray) else list(Ps)
    hep = np.vstack([p.reshape(-1, 2) for p in Ps])
    lo, hi = hep.min(0) - 6, hep.max(0) + 6
    k = min(1., 760. / max(1., float(max(hi - lo))))
    w, h = np.ceil((hi - lo) * k).astype(int) + 2
    m = np.zeros((h, w), np.uint8)
    for P in Ps:
        q = np.round((P - lo) * k * 16).astype(np.int32)
        q = np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]], 2).reshape(-1, 4, 2)
        if bakis is not None:
            b = np.maximum(np.maximum(bakis[:-1, :-1], bakis[:-1, 1:]), np.maximum(bakis[1:, 1:], bakis[1:, :-1])).ravel()
            q = q[b > 0]
        for c in q:
            cv2.fillConvexPoly(m, c, 255, cv2.LINE_8, 4)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    cs = contours(cv2.GaussianBlur(m, (0, 0), 1.) / f32(255.))
    return resample(max(cs, key=len) / k + lo, adim) if cs else None


def _temizle(m, en_az):
    """en_az pikselden küçük adaları siler, delikleri doldurur: yalnızca büyük, tasarlanmış şekiller kalır"""
    b = (m > 127).astype(np.uint8)
    for ters in (0, 1):
        n, lab, st, _ = cv2.connectedComponentsWithStats((1 - b) if ters else b, connectivity=8)
        kucuk = np.nonzero(st[:, cv2.CC_STAT_AREA] < en_az)[0]
        kucuk = kucuk[kucuk > 0]
        if ters:
            h, w = b.shape
            kenar = (st[:, 0] == 0) | (st[:, 1] == 0) | (st[:, 0] + st[:, 2] >= w) | (st[:, 1] + st[:, 3] >= h)
            kucuk = kucuk[~kenar[kucuk]]
        if len(kucuk):
            b[np.isin(lab, kucuk)] = 1 if ters else 0
    return np.where(b > 0, m.clip(128, 255), m.clip(0, 127)).astype(np.uint8)


def bolgeler(parcalar, t0, t1, up=6, temiz=0.):
    """parcalar = [(P ekran (ny,nf,2), bakis (ny,nf), d (ny,nf), sil)] arkadan öne -> (gölge şekilleri, ışık şekilleri) ekran px.
    d = normal . ışık yönü.  gölge: d < t0, ışık: d > t1; yalnızca bize bakan yüzey (bakis > 0) sayılır"""
    hep = np.vstack([p[0].reshape(-1, 2) for p in parcalar])
    lo, hi = hep.min(0) - 6, hep.max(0) + 6
    k = min(1., 900. / max(float(max(hi - lo)), 1.))
    w, h = np.ceil((hi - lo) * k).astype(int) + 2
    ms, ml = np.zeros((h, w), np.uint8), np.zeros((h, w), np.uint8)

    def boya(m, cs, v):
        if cs:
            cv2.fillPoly(m, [np.round((c - lo) * k * 16).astype(np.int32) for c in cs], v, cv2.LINE_AA, 4)
    for P, bakis, d, sil in parcalar:
        ny, nf = bakis.shape
        V = cv2.resize(bakis.astype(f32), (nf * up, ny * up), interpolation=cv2.INTER_LINEAR) > 0
        D = cv2.resize(d.astype(f32), (nf * up, ny * up), interpolation=cv2.INTER_LINEAR)
        if sil:
            cs = _izo(V, up, P)
            boya(ms, cs, 0)
            boya(ml, cs, 0)
        boya(ms, _izo(V & (D < t0), up, P), 255)
        boya(ml, _izo(V & (D > t1), up, P), 255)
    out = []
    for m in (ms, ml):
        if temiz > 0:
            m = _temizle(m, temiz * k * k)
        out.append([c / k + lo for c in contours(cv2.GaussianBlur(m, (0, 0), .8) / f32(255.), min_len=16)])
    return out


def islem(C, op, fn):
    """cairo birleştirme işlemiyle çiz (çarpma, renk soldurma, silme)"""
    C.ctx.save()
    C.ctx.set_operator(op)
    fn()
    C.ctx.restore()


CARP, SOLDUR, SIL = cairo.OPERATOR_MULTIPLY, cairo.OPERATOR_COLOR_DODGE, cairo.OPERATOR_CLEAR


def carp(C, P, renk, a=1., eo=False):
    if P is not None and len(P):
        islem(C, CARP, lambda: C.fill(P, renk, a, evenodd=eo))


def golgele(C, sekiller, renk):
    """üst üste binen gölge şekillerini TEK düz tonda birleştirir: sekiller = [(çizgiler, güç 0..1, evenodd)].
    Ayrı ayrı çarpılsalardı kesiştikleri yer simsiyah olurdu."""
    C.ctx.push_group()
    for P, a, eo in sekiller:
        if P is not None and len(P):
            C.fill(P, renk, a, evenodd=eo)
    C.ctx.pop_group_to_source()
    C.ctx.set_operator(CARP)
    C.ctx.paint()
    C.ctx.set_operator(cairo.OPERATOR_OVER)


def aydinlat(C, P, renk, a=1., eo=True):
    if P is not None and len(P):
        islem(C, SOLDUR, lambda: C.fill(P, renk, a, evenodd=eo))


def cel(C, G, N, iz, R, isik, pal, renk, k, seed=0, kalin=4.6, ic=None, detay=None, t0=None, t1=None, cizgi=True, dis=None):
    """bir ızgarayı düz boyalı parça olarak çizer; yeni giysi, şapka ve eşya eklemenin en kısa yolu.
    G, N ızgara ve normalleri; iz(G) -> ekran noktaları; R ızgaradan kameraya dönüş; isik kamera uzayında ışığa giden birim yön;
    pal: golge (çarpan renk), acik (ışık düzlemi), murekkep; renk düz boya; ic = içi (bize sırtını dönen yüz) görünürse rengi;
    detay(C) dikiş, düğme, desen: gölgeden ÖNCE, parçanın içine kırpılmış olarak çizilir; dis = dış çizgi başka (tam) ızgaradan
    alınsın (halkanın yalnızca ön yarısı gölgelenirken).  -> dış çizgi"""
    P = iz(G)
    Nc = N @ R.T
    S = dis_cizgi(P, bakis=Nc[..., 2] if ic is None else None) if dis is None else dis_cizgi(iz(dis))
    if S is None:
        return None
    C.fill(S, renk if ic is None else ic)
    if ic is not None:                                                             # önce içi, sonra bize bakan yüzü
        on = _izo(cv2.resize(Nc[..., 2].astype(f32), (G.shape[1] * 6, G.shape[0] * 6), interpolation=cv2.INTER_LINEAR) > 0, 6, P)
        if on:
            C.fill(on, renk)
    C.clip(S)
    if detay is not None:
        detay(C)
    sh, li = bolgeler([(P, Nc[..., 2], Nc @ isik, False)], pal['t0'] if t0 is None else t0, pal['t1'] if t1 is None else t1,
                      temiz=(26 * k) ** 2)
    carp(C, sh, pal['golge'], 1., True)
    aydinlat(C, li, pal['acik'])
    C.unclip()
    if cizgi:
        outline(C, S, kalin * k, pal['murekkep'], seed)
    return S


def sekme(P, bakis, d, t0, satirlar):
    """gölge sınırının ızgara satırlarını kestiği yerler -> [(satır, ekran noktası, gölgeye giden yön)] (kalem taraması için)"""
    out = []
    for i in satirlar:
        v = bakis[i] > .05
        dd = d[i] - t0
        j = np.nonzero(v[:-1] & v[1:] & (np.sign(dd[:-1]) != np.sign(dd[1:])))[0]
        vv = np.nonzero(v)[0]
        for jj in j:
            if jj <= vv.min() + 2 or jj >= vv.max() - 3:
                continue
            t = dd[jj] / (dd[jj] - dd[jj + 1] + 1e-9)
            r = (P[i, jj + 1] - P[i, jj]) * (1 if dd[jj + 1] < dd[jj] else -1)
            out.append((i, P[i, jj] * (1 - t) + P[i, jj + 1] * t, r / (np.hypot(*r) + 1e-9)))
    return out


def renk(c):
    return rgb(c) if isinstance(c, str) else np.asarray(c, f32)
