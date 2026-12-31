"""motor.onbellek: cache/ içindeki dosyalar.  Pahalı resimler (boyanmış gök, köy, el …) bir kez çizilir, cache/ içine yazılır, sonra oradan okunur.

Neden ayrı bir dosya: aynı anda çalışan işçi süreçler aynı dosyayı yazabilir.  Burada her dosya önce geçici bir adla yazılır, bitince tek hamlede
yerine konur; bu yüzden kimse yarım dosya okumaz.  Dosyayı başka bir süreç daha önce bitirdiyse bizimki sessizce atılır.

    a = npy('gok', gok_ciz)                 cache/gok.npy (float16) varsa okur, yoksa gok_ciz() sonucunu yazar; float32 dizi döner
    d = nesne('atesler', atesleri_bul)      cache/atesler.pkl: herhangi bir Python nesnesi (sözlük, liste …)
    npy_yaz(yol, dizi)   npz_yaz(yol, sikistir=False, **diziler)   nesne_yaz(yol, x)      yalnız yazar
    KULLANILAN                              bu süreçte adı geçen önbellek dosyaları (tools/render.py bakar)

Bir çekimin çizim kodu değişince tools/still.py, tools/render.py ve tools/film.py onun eski cache/ dosyalarını kendisi siler (tools/taze.py); elle silmek için --temiz."""
import os
import pickle
import time
import numpy as np

f32 = np.float32
KULLANILAN = set()


def not_al(yol):
    """bu çekim bu dosyayı kullanıyor"""
    KULLANILAN.add(yol.replace('\\', '/')); return yol


def _yerine(gecici, yol):
    """geçici dosyayı tek hamlede yerine koy.  Windows'ta hedefi o an başka bir süreç okuyorsa birkaç kez denenir"""
    for i in range(40):
        try:
            os.replace(gecici, yol); return
        except PermissionError:
            if i > 4 and os.path.exists(yol): break                      # aynı dosyayı bir başkası yazmış ve okunuyor: bizimki gereksiz
            time.sleep(.05)
    if os.path.exists(yol):
        try: os.remove(gecici)
        except OSError: pass
    else: os.replace(gecici, yol)


def _gecici(yol):
    d = os.path.dirname(yol)
    if d: os.makedirs(d, exist_ok=True)
    kok, ek = os.path.splitext(yol); not_al(yol); return '%s.%d.tmp%s' % (kok, os.getpid(), ek)


def npy_yaz(yol, a):
    g = _gecici(yol); np.save(g, a); _yerine(g, yol)


def npz_yaz(yol, sikistir=False, **diziler):
    g = _gecici(yol); (np.savez_compressed if sikistir else np.savez)(g, **diziler); _yerine(g, yol)


def nesne_yaz(yol, x):
    g = _gecici(yol)
    with open(g, 'wb') as fh: pickle.dump(x, fh, protocol=4)
    _yerine(g, yol)


def nesne_oku(yol):
    not_al(yol)
    with open(yol, 'rb') as fh: return pickle.load(fh)


def npy(ad, fn, refresh=False):
    """cache/<ad>.npy (float16) → float32 dizi"""
    yol = not_al('cache/%s.npy' % ad)
    if refresh or not os.path.exists(yol): npy_yaz(yol, np.asarray(fn(), f32).astype(np.float16))
    return np.load(yol).astype(f32)


def nesne(ad, fn, refresh=False):
    """cache/<ad>.pkl → Python nesnesi"""
    yol = not_al('cache/%s.pkl' % ad)
    if refresh or not os.path.exists(yol): nesne_yaz(yol, fn())
    return nesne_oku(yol)
