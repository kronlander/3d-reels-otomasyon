"""Ortak parçalar: resim önbelleği, katmanlı kamera, renk, zamanlama ve boyama yardımcıları.  Her şey kareye (f) bağlıdır, durum tutmaz."""
import hashlib
import inspect
import math

import numpy as np

from motor import W, H, onbellek
from motor.comp import cam2d, ease
from motor.ink import Cel
from motor.paint import rgb, f32, repaint, mottle

M = 60                                              # plakaların her yandaki payı (px): kamera kayınca kenar görünmesin
PW, PH = W + 2 * M, H + 2 * M                       # plaka boyu


# ---------------------------------------------------------------------------------------------------------------- önbellek
def _damga(fn, args):
    """fn'in yazıldığı dosyanın içeriği + parametreler: dosyada bir satır değişince önbellek kendiliğinden yenilenir"""
    with open(inspect.getsourcefile(fn), 'rb') as fh:
        src = fh.read().replace(b'\r\n', b'\n')
    return hashlib.sha1(src + repr((fn.__name__, args)).encode('utf-8')).hexdigest()[:10]


def cached(ad, fn, *args):
    """fn(*args) sonucunu cache/<ad>_<damga>.npy olarak saklar.  Boyanan plakalar 2-20 saniye sürer, bir kez çizilir.
    Çizen dosyada bir satır değişince ad da değişir ve plaka kendiliğinden yeniden çizilir; eski dosyalar cache/ içinde kalır, silebilirsiniz"""
    return onbellek.npy('%s_%s' % (ad, _damga(fn, args)), lambda: fn(*args))


# ---------------------------------------------------------------------------------------------------------------- kamera
class Kamera:
    """bir derinlik katmanının kamerası: kare ortası çevresinde yakınlaşma + kayma.
    plaka(resim) PW x PH plakayı ekrana getirir; nokta(P) ekran tasarımındaki noktayı (1920x1080) ekrandaki yerine çevirir."""

    def __init__(self, z=1., dx=0., dy=0., rot=0.):
        self.z, self.dx, self.dy, self.rot = float(z), float(dx), float(dy), float(rot)

    def plaka(self, img):
        return cam2d(img, PW / 2 + self.dx, PH / 2 + self.dy, self.z, self.rot)

    def nokta(self, P):
        P = np.asarray(P, float)
        c, s = math.cos(self.rot), math.sin(self.rot)
        q = P - [W / 2 + self.dx, H / 2 + self.dy]
        q = np.stack([q[..., 0] * c + q[..., 1] * s, -q[..., 0] * s + q[..., 1] * c], -1)
        return q * self.z + [W / 2, H / 2]


def kamera_yolu(f, n, z0=1., z1=1.05, kay=(0., 0.), sars=(0., 0.)):
    """çekim boyunca yumuşak yakınlaşma ve kayma -> (z, dx, dy).  Hiç durmaz: uçlarda da küçük bir nefes payı vardır.
    sars = motor.kit.shake çıktısı (vuruşlarda)"""
    t = f / max(1., n - 1.)
    u = .35 * t + .65 * float(ease(t))              # düz akış + yumuşak uçlar: ilk ve son karede de hareket sürer
    return (z0 + (z1 - z0) * u, kay[0] * u + 1.4 * math.sin(f * .17) + sars[0], kay[1] * u + .9 * math.sin(f * .13 + 2.) + sars[1])


def katman(yol, k):
    """k = derinlik: 0 sonsuz uzak (hiç kıpırdamaz), 1 kahramanın düzlemi, 1'den büyük = kameraya yakın (daha çok kayar)"""
    z, dx, dy = yol
    return Kamera(1 + (z - 1) * k, dx * k, dy * k)


# ---------------------------------------------------------------------------------------------------------------- küçük işler
def karis(a, b, t):
    """iki değerin ya da iki rengin arası"""
    a = rgb(a) if isinstance(a, str) else np.asarray(a, f32)
    b = rgb(b) if isinstance(b, str) else np.asarray(b, f32)
    return a * (1 - t) + b * t


def gecis(f, a, b):
    """a karesinde 0, b karesinde 1; yumuşak"""
    return float(ease((f - a) / max(1e-6, float(b - a))))


def parla(f, vurus, sure=6., yuksel=1.):
    """vurus karesinde parlayıp sönen ışık: 0..1 (şimşek, darbe)"""
    if f < vurus - yuksel:
        return 0.
    if f < vurus:
        return float((f - vurus + yuksel) / yuksel)
    return float(math.exp(-(f - vurus) / sure))


def isima(img, x, y, r, renk, guc):
    """toplanan yumuşak ışık (x, y merkez, r yarıçap px)"""
    dx = (np.arange(W, dtype=f32) - f32(x)) / f32(r)
    dy = (np.arange(H, dtype=f32) - f32(y)) / f32(r)
    g = np.exp(-dx * dx)[None, :] * np.exp(-dy * dy)[:, None]
    return img + (g * f32(guc))[..., None] * rgb(renk)


def daire(x, y, rx, ry=None, n=28, a0=0., a1=2 * math.pi):
    a = np.linspace(a0, a1, n, endpoint=(a1 - a0) < 6.28)
    return np.c_[x + rx * np.cos(a), y + (rx if ry is None else ry) * np.sin(a)]


# ---------------------------------------------------------------------------------------------------------------- boyama yardımcıları (her mekânda işe yarar)
def boya_ve_ciz(C, boyutlar=(10, 5, 3), seed=1, murekkep=None, aci=None, kat=.9):
    """düz renkli Cel çizimini guaj fırça darbeleriyle yeniden boyar, üstüne mürekkep(D) çizgilerini çeker -> premultiplied RGBA"""
    L = C.rgba()
    a = L[..., 3]
    c = L[..., :3] / np.maximum(a, 1e-3)[..., None]
    lab = (a > .5).astype(np.int32)
    fon = c[a > .5].mean(0) if (a > .5).any() else np.zeros(3, f32)
    g = np.where(a[..., None] > .02, c, fon).astype(f32)
    p = mottle(repaint(g, boyutlar, seed=seed, lab=lab, angle=aci, thr=(0, .015, .015), jit=(.006, .02, .02), dry=.16), .025, seed + 3)
    g = g * (1 - kat) + p * kat
    out = np.dstack([g * a[..., None], a]).astype(f32)
    if murekkep is not None:
        D = Cel(C.w, C.h)
        murekkep(D)
        q = D.rgba()
        out = out * (1 - q[..., 3:4]) + q
    return out


def kirik(P, seed, amp=7., adim=20.):
    """düz kenarlı çokgenin kenarlarını kaya gibi çentikler"""
    r = np.random.default_rng(seed)
    out = []
    P = np.asarray(P, float)
    for a, b in zip(P, np.vstack([P[1:], P[:1]])):
        out.append(a)
        d = b - a
        L = float(np.hypot(*d))
        n = int(L / adim)
        if n < 1:
            continue
        nn = np.array([d[1], -d[0]]) / L
        for k in range(1, n + 1):
            out.append(a + d * (k + r.uniform(-.3, .3)) / (n + 1) + nn * amp * (r.uniform(-.6, 1.) if r.random() < .7 else -1.5))
    return np.array(out)


def kaya_ciz(C, P, seed, renk, isik=(.75, -.65), kar=0., kar_renk='#dfe8f5'):
    """bir kaya kütlesi: düz taban, üstünde köşeli yüzeyler (ışığa bakan açık, bakmayan koyu), tepelerde kar"""
    r = np.random.default_rng(seed)
    lit, orta, golge, derin = renk
    C.fill(P, orta)
    C.clip(P)
    lo, hi = P.min(0), P.max(0)
    L = np.asarray(isik, float) / np.hypot(*isik)
    for i in range(int((hi[0] - lo[0]) * (hi[1] - lo[1]) / 2600)):
        c = np.array([r.uniform(lo[0], hi[0]), r.uniform(lo[1], hi[1])])
        s = r.uniform(24, 74) * (.7 + .6 * (c[1] - lo[1]) / (hi[1] - lo[1]))
        a0 = r.uniform(0, 6.28)
        q = c + np.array([[math.cos(a0 + a) * s * r.uniform(.5, 1.), math.sin(a0 + a) * s * r.uniform(.7, 1.3)] for a in (0, 1.5, 2.9, 4.4)])
        n = np.array([math.cos(a0), math.sin(a0)]) @ L + r.normal(0, .25) - .35 * (c[1] - lo[1]) / (hi[1] - lo[1])
        C.fill(q, lit if n > .45 else golge if n < -.25 else derin if n < -.8 else orta, .85)
    if kar > 0:
        j = np.nonzero((np.diff(P[:, 1], append=P[:1, 1]) < 14) & (P[:, 1] < lo[1] + .75 * (hi[1] - lo[1])) & (np.diff(P[:, 0], append=P[:1, 0]) > 0))[0]
        for i in j:
            a, b = P[i], P[(i + 1) % len(P)]
            C.fill(np.array([a - [6, 6], b + [6, -6], b + [4, r.uniform(8, 20) * kar], (a + b) / 2 + [0, r.uniform(12, 26) * kar], a + [-4, r.uniform(6, 16) * kar]]), kar_renk, .95)
    C.unclip()
