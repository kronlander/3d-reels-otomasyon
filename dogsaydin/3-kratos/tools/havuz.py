"""İşçi havuzu: bir ya da daha çok çekimi aynı anda çizer.  tools/film.py ve tools/render.py bunu kullanır; tek başına çalıştırılmaz.

Neden havuz: hazırlık (gökyüzü, köy, el …) tek çekirdekte sürer.  Çekimler sırayla çizilince o sırada öbür çekirdekler boş bekler.  Burada
her işçi önce kendi çekimini hazırlar ve çizmeye başlar; başlanmamış çekim kalmayınca, bitmemiş çekimlerden en çok işi kalana yardıma gider.

    ciz(isler, jobs)       isler: [Is(...), ...], uzun sürecek olan önce.  Çizilemeyen çekimlerin adını döndürür
    Is(sid, kareler, cikis, adim, olcek, tam)      tam: çekimin bütün kareleri (yanına kayıt yazılır, tools/taze.py)

Bir çekimin kareleri işçilerden karışık sırayla gelir, burada sıraya konup ffmpeg'e verilir.  Bir işçi düşerse yalnız elindeki çekim yarım kalır."""
import collections
import multiprocessing as mp
import os
import queue
import subprocess
import sys
import threading
import time
from multiprocessing.connection import wait

import render
import taze

KATIL = 8.                                                       # bir çekimde bundan az iş (sn) kaldıysa yardıma gitmeye değmez
SINIR_GB = 3.                                                    # bundan çok bellek tutan işçi, çekim değiştirirken yenilenir


class Is:
    def __init__(self, sid, kareler, cikis, adim=1, olcek=1., tam=True, neden=''):
        self.sid, self.kareler, self.cikis, self.adim, self.olcek, self.tam, self.neden = sid, list(kareler), cikis, adim, olcek, tam, neden
        self.bekler, self.tek = (), False                        # bekler: önce bitmesi gereken çekimler; tek: yalnız bir işçi çizsin
        self.sira = collections.deque(self.kareler); self.isci = set(); self.hazir = False; self.basladi = self.bitti = self.hata = False
        self.gelen = {}; self.yazilan = 0; self.sure = []; self.yazili = False; self.ff = self.yazar = None; self.t0 = 0.; self.kayit = None

    def kalan(self): return len(self.sira) * (sum(self.sure) / len(self.sure) if self.sure else 3.)


# ------------------------------------------------------------------------------------------------------------------ işçi
def _bellek_gb():
    """bu sürecin tuttuğu bellek (GB); bulunamazsa 0"""
    try:
        if os.name == 'nt':
            import ctypes
            from ctypes import wintypes

            class P(ctypes.Structure):
                _fields_ = [('cb', wintypes.DWORD), ('hata', wintypes.DWORD)] + [(k, ctypes.c_size_t) for k in ('tepe', 'simdi', 'a', 'b', 'c', 'd', 'sayfa', 'sayfa_tepe')]
            K = ctypes.WinDLL('kernel32'); K.GetCurrentProcess.restype = wintypes.HANDLE; f = K.K32GetProcessMemoryInfo; f.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD]
            p = P(); p.cb = ctypes.sizeof(P); f(K.GetCurrentProcess(), ctypes.byref(p), p.cb); return p.sayfa / 2 ** 30
        import resource
        return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (2 ** 30 if sys.platform == 'darwin' else 2 ** 20)
    except Exception:
        return 0.


def _isci(boru, iplik):
    """işçi süreç: ('yukle', çekim, hazırlık mı) → ('hazir', …);  ('kare', f) → ('kare', f, sn, yazılı) + kare baytları.
    Hazırlığı yapan süreç çizime devam etmez, yerini yenisine bırakır: elindeki resimler cache/ dosyasındakinden ince farklıdır (dosyada float16),
    kareleri öbür işçilerinkine uymazdı"""
    import gc
    import signal
    import traceback
    signal.signal(signal.SIGINT, signal.SIG_IGN)                  # Ctrl+C'yi ana süreç karşılar, işçileri o kapatır
    os.environ['NUMBA_NUM_THREADS'] = str(iplik)
    for k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ.setdefault(k, '1')
    from motor import onbellek
    S = sid = None
    while True:
        try: ne = boru.recv()
        except (EOFError, OSError): return
        try:
            if ne[0] == 'yukle':
                S = None; gc.collect()
                if sid is not None and _bellek_gb() > SINIR_GB: boru.send(('yenile', False)); return
                sid = ne[1]; onbellek.KULLANILAN.clear(); S = render.load_shot(sid)
                if ne[2]:                                         # ortadaki kare: işlevler derlenir, kalan cache/ dosyaları yazılır
                    render.finished(S, sid, int(S.n) // 2); taze.cache_kapat(sid, hazir=True); boru.send(('yenile', True)); return
                boru.send(('hazir', sid))
            elif ne[0] == 'kare':
                t = time.time(); u8 = render.finished(S, sid, ne[1]); boru.send(('kare', ne[1], time.time() - t, sid in render.YAZILI)); boru.send_bytes(memoryview(u8).cast('B'))
            else: return
        except BaseException:
            try: boru.send(('hata', traceback.format_exc()))
            except OSError: return


class _El:
    """bir işçinin ana süreçteki ucu"""
    def __init__(self, no, iplik):
        C = mp.get_context('spawn'); self.boru, b = C.Pipe(); self.p = C.Process(target=_isci, args=(b, iplik), name='isci%d' % no, daemon=True)
        self.p.start(); b.close(); self.is_ = None; self.yuklu = False; self.kare = collections.deque(); self.no = no


# ------------------------------------------------------------------------------------------------------------------ video yazan
class _Yazar(threading.Thread):
    """sıraya konmuş kareleri ffmpeg'e veren iplik: ana süreç ffmpeg'i beklemez"""
    def __init__(self, is_):
        super().__init__(daemon=True); self.q = queue.Queue(); self.yol = is_.cikis + '.part'; self.ff = render.ffmpeg(self.yol, is_.adim, is_.olcek); self.hata = None; self.start()

    def run(self):
        try:
            while True:
                b = self.q.get()
                if b is None: break
                self.ff.stdin.write(b)
            self.ff.stdin.close(); rc = self.ff.wait()
            if rc: self.hata = 'ffmpeg %d koduyla bitti (disk dolu olabilir)' % rc
        except OSError as e: self.hata = 'ffmpeg durdu: %s' % e

    def birak(self):
        """yarım videoyu at"""
        self.q.put(None)
        try: self.ff.kill()
        except OSError: pass
        self.ff.wait(); self.join(5)
        if os.path.exists(self.yol):
            try: os.remove(self.yol)
            except OSError: pass


# ------------------------------------------------------------------------------------------------------------------ dağıtım
def ciz(isler, jobs, sessiz=False):
    t0 = time.time(); top = len(isler); bitmis = 0; hatali = []; eller = []; adlar = {q.sid for q in isler}; tty = sys.stdout.isatty() and not sessiz
    jobs = max(1, min(jobs, sum(len(q.kareler) for q in isler))); cekirdek = os.cpu_count() or 2
    iplik = cekirdek if jobs == 1 else max(1, min(4, round(cekirdek / jobs)))                               # tek işçi bütün çekirdekleri kullanır
    taze.simdi()                                                                                            # dosyaların şimdiki hali: çizim sürerken değişen dosya sonra fark edilsin
    for q in isler: taze.kod(q.sid)
    for q in isler: taze.cache_ac(q.sid)                                                                    # eski cache/ dosyaları hiçbir işçi başlamadan silinir
    for q in isler: q.hazir = taze.hazir_mi(q.sid)

    def yaz(s): print(('\r' + ' ' * 70 + '\r' if tty else '') + s, flush=True)

    def durum():
        if tty: print('\r%d/%d kare  %.0f sn ' % (sum(q.yazilan for q in isler), sum(len(q.kareler) for q in isler), time.time() - t0), end='', flush=True)

    def sec(el):
        """işçiye çekim: önce başlanmamış ilk çekim, yoksa en çok işi kalan"""
        for q in isler:
            if not q.basladi and not q.hata and not any(b in adlar and not next(z for z in isler if z.sid == b).bitti for b in q.bekler): return q
        aday = [q for q in isler if q.basladi and q.hazir and not q.hata and not q.tek and q.sira]
        q = max(aday, key=lambda q: q.kalan() / (len(q.isci) + 1), default=None)
        return q if q and q.kalan() / len(q.isci or [0]) > KATIL else None

    def yolla(el, ne):
        try: el.boru.send(ne)
        except OSError: pass                                                                                # işçi düşmüş: bir sonraki okumada anlaşılır

    def ver(el):
        """işçiye iş ver; verecek iş yoksa boşta kalır"""
        q = el.is_
        if q and (q.hata or not q.sira) and not el.kare: q.isci.discard(el); el.is_ = q = None; el.yuklu = False
        if q is None:
            q = sec(el)
            if q is None: return
            el.is_ = q; q.isci.add(el); el.yuklu = False; ilk = False
            if not q.basladi:
                q.basladi = True; q.t0 = time.time(); q.kayit = taze.basla(q.sid, q.adim, q.olcek); ilk = not q.hazir
                os.makedirs(os.path.dirname(q.cikis), exist_ok=True); q.yazar = _Yazar(q)
            yolla(el, ('yukle', q.sid, ilk and not q.tek)); return
        if el.yuklu:
            while q.sira and len(el.kare) < (2 if len(q.sira) > 2 * len(q.isci) else 1): f = q.sira.popleft(); el.kare.append(f); yolla(el, ('kare', f))

    def boz(q, neden):
        """çekim çizilemedi: yarım videoyu at, öbürleri sürsün"""
        nonlocal bitmis
        if q.hata or q.bitti: return
        q.hata = True; bitmis += 1; hatali.append(q.sid); q.sira.clear(); q.gelen.clear()
        if q.yazar: q.yazar.birak()
        yaz('%s\n[%d/%d] %s ÇİZİLEMEDİ' % (neden.rstrip(), bitmis, top, q.sid))
        for z in isler:                                                                                     # onun videosunu bekleyen de çizilemez
            if q.sid in z.bekler and not z.basladi: boz(z, '%s, %s videosunu bekliyordu.' % (z.sid, q.sid))

    def kapat(q):
        """son kare geldi: videoyu bitir, yerine koy"""
        nonlocal bitmis
        q.yazar.q.put(None); q.yazar.join()
        if q.yazar.hata: boz(q, 'HATA: ' + q.yazar.hata); return
        taze.sil(q.cikis); os.replace(q.yazar.yol, q.cikis)                                                 # eski kayıt yeni videonun yanında kalmasın
        if q.tam: taze.kaydet(q.cikis, q.kayit, q.yazili)
        q.bitti = True; bitmis += 1
        yaz('%s%s  %d kare  %.1f sn%s' % ('[%d/%d] ' % (bitmis, top) if top > 1 else '', q.sid, len(q.kareler), time.time() - q.t0, '  (%s)' % q.neden if q.neden else ''))

    def dustu(i, el):
        """işçi süreç kapandı: yerine yenisi"""
        el.boru.close(); el.p.join(5); eller[i] = _El(el.no, iplik); return eller[i]
    try:
        eller += [_El(i, iplik) for i in range(jobs)]
        for el in eller: ver(el)
        while bitmis < top:
            for el in eller:                                                                                # boşta kalan (örneğin videosu yeni biten bir çekimi bekleyen) varsa
                if el.is_ is None: ver(el)
            hazirlar = wait([el.boru for el in eller if el.is_ is not None], timeout=1.)
            for i, el in enumerate(eller):
                if el.boru not in hazirlar: continue
                q = el.is_
                try:
                    m = el.boru.recv(); b = el.boru.recv_bytes() if m[0] == 'kare' else None
                except (EOFError, OSError):                                                                 # işçi düştü (bellek yetmemiş olabilir)
                    q.isci.discard(el); dustu(i, el); boz(q, 'HATA: %s çizilirken işçi süreç kapandı. Bellek yetmediyse daha küçük bir --jobs deneyin.' % q.sid); continue
                if m[0] == 'yenile':                                                                        # hazırlık bitti ya da belleği şişmiş: temiz bir süreç aynı işi alır
                    q.hazir |= m[1]
                    yeni = dustu(i, el); q.isci.discard(el); q.isci.add(yeni); yeni.is_ = q; yolla(yeni, ('yukle', q.sid, not q.hazir and not q.tek)); continue
                if m[0] == 'hazir': el.yuklu = True; q.hazir = True
                elif m[0] == 'hata': q.isci.discard(el); boz(q, m[1]); el = dustu(i, el)
                else:
                    el.kare.popleft()
                    if not q.hata:
                        q.sure.append(m[2]); q.yazili |= m[3]; q.gelen[m[1]] = b
                        while q.yazilan < len(q.kareler) and q.kareler[q.yazilan] in q.gelen: q.yazar.q.put(q.gelen.pop(q.kareler[q.yazilan])); q.yazilan += 1
                        if q.yazar.hata: boz(q, 'HATA: ' + q.yazar.hata)
                        elif q.yazilan == len(q.kareler): ver(el); kapat(q)                                  # işçi beklemesin, video sonra kapansın
                        durum()
                ver(el)
    finally:
        for q in isler:
            if q.basladi and not q.bitti and not q.hata and q.yazar: q.yazar.birak()
        for el in eller:
            if bitmis < top: el.p.terminate()                                                               # yarıda kesildi (Ctrl+C)
            else: yolla(el, ('bitti',))
        for el in eller:
            el.p.join(5)
            if el.p.is_alive(): el.p.terminate()
    return hatali
