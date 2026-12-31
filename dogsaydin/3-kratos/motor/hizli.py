"""motor.hizli: katman işlerinin hızlı yolu.  Buradaki her işlev, yanında yazan NumPy satırıyla BİREBİR aynı sayıyı verir (float32, aynı işlem sırası);
yalnız ara dizi açmaz ve resmin boş yerini gezmez.  Girdi float32 değilse çağıran taraf eski NumPy satırına döner.

    kutu(a)                    dolu kutu (y0, y1, x0, x1): herhangi bir kanalı 0 olmayan pikseller; boşsa None
    ustune(img, kat, op)       img * (1 - kat[..., 3:4] * op) + kat[..., :3] * op          → yeni kare
    isikli(img, kat, isik)     img * (1 - kat[..., 3:4]) + kat[..., :3] + isik             → yeni kare
    kat4(alt, ust)             alt * (1 - ust[..., 3:4]) + ust                              → yeni katman (yerinde=True: alt'ın içine)
    enbuyuk(m, a)              np.maximum(m, a), m'nin içine
    bulanik(img, s)            cv2.GaussianBlur(img, (0, 0), s, reflect-101), yalnız dolu yerin çevresinde"""
import cv2
import numpy as np
from numba import njit, prange

f32 = np.float32
_R101 = cv2.BORDER_REFLECT_101


def uygun(*a):
    """hepsi C sırasında ya da dilim, float32"""
    return all(isinstance(x, np.ndarray) and x.dtype == f32 for x in a)


def _sayi(*a):
    return all(isinstance(x, np.ndarray) and x.dtype in (f32, np.float64) for x in a)


def yalin(x):
    """Python sayısı mı (NumPy'de float32 diziyi float64'e çevirmez)"""
    return type(x) in (float, int)


# ------------------------------------------------------------------------------------------------------------ dolu kutu
@njit(cache=True)
def _kutu(a):
    """a: uint32 gözüyle bakılan float32 (satır, sütun, kanal); 0 olmayan ilk ve son satır ile sütun"""
    h, w, n = a.shape
    z = np.uint32(0)

    def dolu(y):
        s = z
        for x in range(w):
            for c in range(n): s |= a[y, x, c]
        return s != z
    y0 = 0
    while y0 < h and not dolu(y0): y0 += 1
    if y0 == h: return 0, 0, 0, 0
    y1 = h
    while not dolu(y1 - 1): y1 -= 1
    x0 = w; x1 = 0
    for y in range(y0, y1):
        for x in range(x0):
            v = z
            for c in range(n): v |= a[y, x, c]
            if v != z: x0 = x; break
        for x in range(w - 1, x1 - 1, -1):
            v = z
            for c in range(n): v |= a[y, x, c]
            if v != z: x1 = x + 1; break
    return y0, y1, x0, x1


@njit(cache=True)
def _kutu1(a, n):
    """_kutu, bitişik bellek için (a: tek boyut hale getirilmiş satırlar, n kanal)"""
    h, m = a.shape
    z = np.uint32(0); w = m // n

    def dolu(y):
        s = z; q = a[y]
        for i in range(m): s |= q[i]
        return s != z
    y0 = 0
    while y0 < h and not dolu(y0): y0 += 1
    if y0 == h: return 0, 0, 0, 0
    y1 = h
    while not dolu(y1 - 1): y1 -= 1
    i0 = m; i1 = 0
    for y in range(y0, y1):
        q = a[y]
        for i in range(i0):
            if q[i] != z: i0 = i; break
        for i in range(m - 1, i1 - 1, -1):
            if q[i] != z: i1 = i + 1; break
    return y0, y1, i0 // n, (i1 + n - 1) // n


def kutu(a):
    """a float32, 2 ya da 3 boyutlu"""
    q = a if a.ndim == 3 else a[..., None]; h, w, n = q.shape; u = q.view(np.uint32)
    b = _kutu1(u.reshape(h, w * n), n) if q.flags.c_contiguous else _kutu(u)
    return b if b[1] > b[0] else None


# ------------------------------------------------------------------------------------------------------------ bindirme
@njit(cache=True, parallel=True)
def _ustune(img, kat, op, bir, out):
    h, w = img.shape[0], img.shape[1]
    for y in prange(h):
        for x in range(w):
            k = bir - kat[y, x, 3] * op
            out[y, x, 0] = img[y, x, 0] * k + kat[y, x, 0] * op
            out[y, x, 1] = img[y, x, 1] * k + kat[y, x, 1] * op
            out[y, x, 2] = img[y, x, 2] * k + kat[y, x, 2] * op


@njit(cache=True, parallel=True)
def _isikli(img, kat, isik, g, bir, out):
    h, w = img.shape[0], img.shape[1]
    for y in prange(h):
        for x in range(w):
            k = bir - kat[y, x, 3]
            out[y, x, 0] = (img[y, x, 0] * k + kat[y, x, 0]) + isik[y, x, 0] * g
            out[y, x, 1] = (img[y, x, 1] * k + kat[y, x, 1]) + isik[y, x, 1] * g
            out[y, x, 2] = (img[y, x, 2] * k + kat[y, x, 2]) + isik[y, x, 2] * g


def _boylar(img, kat): return img.ndim == 3 and img.shape[2] == 3 and kat.ndim == 3 and kat.shape == img.shape[:2] + (4,)


def ustune(img, kat, op=1.):
    if not (_sayi(img, kat) and np.ndim(op) == 0 and _boylar(img, kat)):
        a = kat[..., 3:4] * op; return img * (1 - a) + kat[..., :3] * op
    T = np.float64 if kat.dtype != f32 or not (yalin(op) or isinstance(op, f32)) else f32                    # NumPy'nin tür kuralı
    out = np.empty(img.shape, np.float64 if T is np.float64 or img.dtype != f32 else f32); _ustune(img, kat, T(op), T(1), out); return out


def isikli(img, kat, isik, g=1.):
    """ışık ve katman birlikte; uymuyorsa None (çağıran NumPy yoluna döner)"""
    if not (uygun(img, kat, isik) and yalin(g) and _boylar(img, kat) and isik.shape == img.shape): return None
    out = np.empty(img.shape, f32); _isikli(img, kat, isik, f32(g), f32(1), out); return out


@njit(cache=True, parallel=True)
def _kat4(alt, ust, bir, out):
    h, w = alt.shape[0], alt.shape[1]
    for y in prange(h):
        for x in range(w):
            k = bir - ust[y, x, 3]
            for c in range(4): out[y, x, c] = alt[y, x, c] * k + ust[y, x, c]


def kat4(alt, ust, yerinde=False):
    if not (uygun(alt, ust) and alt.shape == ust.shape and alt.ndim == 3 and alt.shape[2] == 4): return alt * (1 - ust[..., 3:4]) + ust
    if yerinde:
        b = kutu(ust)
        if b is None: return alt
        s = np.s_[b[0]:b[1], b[2]:b[3]]; q = alt[s]; _kat4(q, ust[s], f32(1), q); return alt
    out = np.empty(alt.shape, f32); _kat4(alt, ust, f32(1), out); return out


@njit(cache=True, parallel=True)
def _enbuyuk(m, a):
    for y in prange(m.shape[0]):
        for x in range(m.shape[1]):
            if a[y, x, 3] > m[y, x]: m[y, x] = a[y, x, 3]


def enbuyuk(m, kat):
    """np.maximum(m, kat[..., 3]), m'nin içine"""
    if not uygun(m, kat): return np.maximum(m, kat[..., 3])
    _enbuyuk(m, kat); return m


@njit(cache=True, parallel=True)
def _boya(a, c, out):
    for y in prange(a.shape[0]):
        for x in range(a.shape[1]):
            v = a[y, x]
            out[y, x, 0] = v * c[0]; out[y, x, 1] = v * c[1]; out[y, x, 2] = v * c[2]; out[y, x, 3] = v


def boya(a, c):
    """tek renk katman: rgb = a c, alfa = a  (a (h, w) ve c (3,) float32)"""
    out = np.empty(a.shape + (4,), f32); _boya(a, c, out); return out


@njit(cache=True, parallel=True)
def _karistir(col, c, a):
    for y in prange(a.shape[0]):
        for x in range(a.shape[1]):
            k = a[y, x]
            if k == 0: continue
            for i in range(3): col[y, x, i] += (c[i] - col[y, x, i]) * k


@njit(cache=True, parallel=True)
def _karistir_etiket(col, T, lab, a):
    for y in prange(a.shape[0]):
        for x in range(a.shape[1]):
            k = a[y, x]
            if k == 0: continue
            q = lab[y, x]
            for i in range(3): col[y, x, i] += (T[q, i] - col[y, x, i]) * k


def karistir(col, c, a, lab=None):
    """col += (c - col) * a[..., None], yerinde.  lab verilirse c[lab] yerine geçer (c: etiket başına renk)"""
    if lab is not None and uygun(col, a) and _sayi(c) and c.ndim == 2: _karistir_etiket(col, c, lab, a)
    elif lab is None and uygun(col, a) and _sayi(c) and c.shape == (3,): _karistir(col, c, a)
    else: col[...] += ((c if lab is None else c[lab]) - col) * a[..., None]


# ------------------------------------------------------------------------------------------------------------ bulanıklık
def bulanik(img, s):
    """dolu kutu küçükse yalnız onun çevresini bulanıklaştırır (dışı zaten 0 kalır)"""
    if uygun(img) and img.ndim in (2, 3) and img.size > 300000 and (img.ndim == 2 or img.shape[2] <= 4):
        h, w = img.shape[:2]; b = kutu(img)
        if b is None: return np.zeros(img.shape, f32)
        r = (int(round(s * 8 + 1)) | 1) // 2 + 1; y0, y1, x0, x1 = b
        Y0, Y1, X0, X1 = max(0, y0 - 2 * r), min(h, y1 + 2 * r), max(0, x0 - 2 * r), min(w, x1 + 2 * r)
        if (Y1 - Y0) * (X1 - X0) < .85 * h * w and Y1 - Y0 > r and X1 - X0 > r:
            q = cv2.GaussianBlur(np.ascontiguousarray(img[Y0:Y1, X0:X1]), (0, 0), s, borderType=_R101)
            if q.ndim < img.ndim: q = q[..., None]
            out = np.zeros(img.shape, f32); a0, a1, c0, c1 = max(0, y0 - r), min(h, y1 + r), max(0, x0 - r), min(w, x1 + r)
            out[a0:a1, c0:c1] = q[a0 - Y0:a1 - Y0, c0 - X0:c1 - X0]; return out
    out = cv2.GaussianBlur(np.ascontiguousarray(img), (0, 0), s, borderType=_R101)
    return out[..., None] if out.ndim < img.ndim else out


# ------------------------------------------------------------------------------------------------------------ kenar ışığı
@njit(cache=True, parallel=True)
def _fark(a, b, out):
    for y in prange(a.shape[0]):
        for x in range(a.shape[1]):
            v = a[y, x] - b[y, x]
            out[y, x] = min(max(v, np.float32(0.)), np.float32(1.))


@njit(cache=True, parallel=True)
def _kenar(seg, a, m, kes, esik, amt, bir, c):
    """m[a <= .02] = 0 (kes);  km = amt m;  rgb = rgb (1 - km) + c (km a)"""
    for y in prange(a.shape[0]):
        for x in range(a.shape[1]):
            v = m[y, x]
            if kes and a[y, x] <= esik: v = np.float32(0.)
            km = amt * v; k = bir - km; g = km * a[y, x]
            seg[y, x, 0] = np.float32(seg[y, x, 0] * k) + c[0] * g
            seg[y, x, 1] = np.float32(seg[y, x, 1] * k) + c[1] * g
            seg[y, x, 2] = np.float32(seg[y, x, 2] * k) + c[2] * g


def kenar(out, dx, dy, col, amt, soft, pad, where=None):
    """motor.karakter.rim'in işi, out'un (float32, 4 kanal) içine; col float32 (3,)"""
    b = kutu(out)
    if b is None: return out
    h, w = out.shape[:2]; y0, y1, x0, x1 = max(0, b[0] - pad), min(h, b[1] + pad), max(0, b[2] - pad), min(w, b[3] + pad)
    a = np.ascontiguousarray(out[y0:y1, x0:x1, 3])
    mv = cv2.warpAffine(a, np.float32([[1, 0, dx], [0, 1, dy]]), (a.shape[1], a.shape[0]), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    m = np.empty(a.shape, f32); _fark(a, mv, m)
    if soft > 0: m = cv2.GaussianBlur(m, (0, 0), float(soft))
    if where is not None:
        if soft > 0: m[a <= .02] = 0
        m = m * np.asarray(where, f32)[y0:y1, x0:x1]
    t = f32 if yalin(amt) else np.float64
    _kenar(out[y0:y1, x0:x1], a, m, soft > 0 and where is None, f32(.02), t(amt), t(1), col); return out
