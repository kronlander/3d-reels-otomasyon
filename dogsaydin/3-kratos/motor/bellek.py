"""motor.bellek: büyük dizilerin belleğini elde tutar, tekrar tekrar istemez.

Bir kare çizilirken 1920×1080×3'lük yüzlerce ara dizi doğar ve ölür.  Her biri için işletim sisteminden yeni bellek istemek, dizinin
hesabı kadar sürebilir (en çok Windows'ta; işçi süreçler çoğaldıkça artar).  ac() NumPy'nin bellek yöneticisinin önüne küçük bir raf koyar:
bırakılan büyük bloklar rafa konur, aynı boyda dizi isteyince oradan verilir.  Hesaplara dokunmaz, resim birebir aynı kalır.

    ac()            bu süreçte aç (tools/render.py ve tools/still.py çağırır).  Kurulamazsa sessizce False döner, her şey eskisi gibi çalışır
    durum()         (raftan verilen, sistemden istenen, rafta duran MB)
    BELLEK_RAFI=0   ortam değişkeni: hiç açma.  Yalnız Windows'ta denendi; macOS ve Linux'ta kapalı durur, BELLEK_RAFI=1 ile açılır"""
import ctypes
import os
import sys

RAF = 48                                                         # rafta en çok kaç blok durur
BAS = 16                                                         # kayıt dizisinin başı: 0 sayı, 1 toplam bayt, 2 sınır, 3 sıra, 4 raftan, 5 sistemden
N = BAS + 3 * RAF                                                # her göz: adres, boy, sıra
_A = {}


def _kur(sinir):
    import numpy as np
    import llvmlite.binding as ll
    from numba import cfunc, carray, types
    from numba.core import types as T
    C = ctypes.CDLL('ucrtbase' if sys.platform == 'win32' else None)
    for k in ('malloc', 'free', 'calloc', 'realloc', 'memset'): ll.add_symbol('dsd_' + k, ctypes.cast(getattr(C, k), ctypes.c_void_p).value)
    P, I = T.uintp, T.CPointer(T.uint64)
    c_malloc = T.ExternalFunction('dsd_malloc', P(P)); c_free = T.ExternalFunction('dsd_free', T.void(P)); c_calloc = T.ExternalFunction('dsd_calloc', P(P, P))
    c_realloc = T.ExternalFunction('dsd_realloc', P(P, P)); c_memset = T.ExternalFunction('dsd_memset', P(P, T.int32, P))
    RAF_, BAS_, N_ = RAF, BAS, N; ALT = 262144; u = np.uint64

    from numba import njit

    @njit(cache=True)
    def boy(n):
        """istenen boyu yuvarla: 256 KB altı olduğu gibi, üstü 1/16'lık basamaklarla"""
        if n < ALT: return n
        b = np.uint64(ALT)
        while (b << u(1)) <= n: b = b << u(1)
        a = b >> u(4); return (n + a - u(1)) // a * a

    @njit(cache=True)
    def al(s, n):
        """raftan aynı boyda blok; yoksa 0"""
        k = np.int64(s[0])
        for i in range(k - 1, -1, -1):
            j = BAS_ + 3 * i
            if s[j + 1] == n:
                p = s[j]; e = BAS_ + 3 * (k - 1)
                s[j] = s[e]; s[j + 1] = s[e + 1]; s[j + 2] = s[e + 2]; s[0] = u(k - 1); s[1] -= n; s[4] += u(1); return p
        s[5] += u(1); return u(0)

    @njit(cache=True)
    def at(s):
        """en eski bloğu sisteme geri ver"""
        k = np.int64(s[0]); q = 0
        for i in range(1, k):
            if s[BAS_ + 3 * i + 2] < s[BAS_ + 3 * q + 2]: q = i
        j = BAS_ + 3 * q; e = BAS_ + 3 * (k - 1); p = s[j]; s[1] -= s[j + 1]
        s[j] = s[e]; s[j + 1] = s[e + 1]; s[j + 2] = s[e + 2]; s[0] = u(k - 1); c_free(p)

    @cfunc(P(I, P), cache=True)
    def f_malloc(c, n):
        if n < ALT: return c_malloc(n)
        s = carray(c, N_); m = boy(n); p = al(s, m)
        return p if p != 0 else c_malloc(m)

    @cfunc(P(I, P, P), cache=True)
    def f_calloc(c, k, e):
        n = k * e
        if n < ALT: return c_calloc(k, e)
        s = carray(c, N_); m = boy(n); p = al(s, m)
        if p == 0: return c_calloc(m, u(1))
        c_memset(p, 0, n); return p

    @cfunc(P(I, P, P), cache=True)
    def f_realloc(c, p, n): return c_realloc(p, boy(n))

    @cfunc(T.void(I, P, P), cache=True)
    def f_free(c, p, n):
        if p == 0: return
        if n < ALT: c_free(p); return
        s = carray(c, N_); m = boy(n)
        if m > s[2] // u(2): c_free(p); return
        while s[0] > 0 and (s[0] >= RAF_ or s[1] + m > s[2]): at(s)
        k = np.int64(s[0]); j = BAS_ + 3 * k; s[3] += u(1); s[j] = p; s[j + 1] = m; s[j + 2] = s[3]; s[0] = u(k + 1); s[1] += m

    class Al(ctypes.Structure):
        _fields_ = [(k, ctypes.c_void_p) for k in ('ctx', 'malloc', 'calloc', 'realloc', 'free')]

    class El(ctypes.Structure):
        _fields_ = [('ad', ctypes.c_char * 127), ('surum', ctypes.c_uint8), ('al', Al)]
    s = (ctypes.c_uint64 * N)(); s[2] = int(sinir)
    h = El(b'dsd_raf', 1, Al(ctypes.addressof(s), f_malloc.address, f_calloc.address, f_realloc.address, f_free.address))
    api = np._core._multiarray_umath._ARRAY_API; G = ctypes.pythonapi
    G.PyCapsule_GetPointer.restype = ctypes.c_void_p; G.PyCapsule_GetPointer.argtypes = [ctypes.py_object, ctypes.c_char_p]
    G.PyCapsule_New.restype = ctypes.py_object; G.PyCapsule_New.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_void_p]
    tab = ctypes.cast(G.PyCapsule_GetPointer(api, None), ctypes.POINTER(ctypes.c_void_p))
    ad = ctypes.c_char_p(b'mem_handler'); cap = G.PyCapsule_New(ctypes.addressof(h), ad, None)
    eski = ctypes.PYFUNCTYPE(ctypes.py_object, ctypes.py_object)(tab[304])(cap)                       # PyDataMem_SetHandler
    _A.update(s=s, h=h, ad=ad, cap=cap, eski=eski, f=(f_malloc, f_calloc, f_realloc, f_free))         # süreç bitene kadar yaşasınlar


def ac(sinir_mb=512):
    if _A: return True
    if os.environ.get('BELLEK_RAFI', '1' if sys.platform == 'win32' else '0') == '0': return False
    try:
        import numpy as np
        if int(np.__version__.split('.')[0]) < 2 or ctypes.sizeof(ctypes.c_void_p) != 8: return False
        _kur(int(sinir_mb) << 20); a = np.ones((512, 512), np.float32); a = a + a; ok = float(a.sum()) == 524288.
        return ok and _A['s'][5] > 0
    except Exception as e:
        if os.environ.get('BELLEK_RAFI') == 'hata': raise
        return False


def durum():
    s = _A.get('s'); return (int(s[4]), int(s[5]), s[1] / 2 ** 20) if s else (0, 0, 0.)
