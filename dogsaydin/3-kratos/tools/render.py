"""python tools/render.py <çekim> [--film ad] [--jobs 4] [--range a:b] [--adim 4] [--olcek .5] [--out YOL] [--temiz]

Bir çekimin karelerini işçi süreçlerde çizer, sırayla ffmpeg'e verir → filmler/<ad>/out/<çekim>.mkv (24 fps, kayba yakın kalite; filmi
tools/film.py bunlardan kurar).  Her kare: Shot.frame(f) → kr.ust.apply (yazılar) → motor.comp.finish(**Shot.finish) → motor.comp.to8.

  --jobs    işçi sayısı.  Yazılmazsa bilgisayara göre seçilir (en çok 10).  Bellek yetmezse küçültün
  --range   yalnız a … b-1 kareleri        --adim 4   her dördüncü kare        --olcek .5   yarı boy
            bu üçünden biri varsa sonuç out/onizleme/ klasörüne gider; out/<çekim>.mkv dosyasına dokunulmaz
  --temiz   önce çekimin cache/ dosyalarını siler (kodu değiştirdiyseniz gerekmez, kendisi anlar)

Önce bir işçi çekimi hazırlar: cache/ dosyaları yazılır, hızlandırılan işlevler derlenir.  Sonra öbürleri katılır (tools/havuz.py)."""
import os
import sys
import argparse
import subprocess

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortam                                                    # noqa: E402
import taze                                                     # noqa: E402
ROOT = ortam.kur()                                              # filmler/<film>, motor da sys.path'te
W_, H_ = 1920, 1080
YAZILI = set()                                                  # bu süreçte kr/ust.py'nin yazı eklediği çekimler


def load_shot(sid):
    """import kshots.<sid>, set it up once; returns the Shot instance"""
    import importlib
    import cv2
    from motor import bellek
    cv2.setNumThreads(1); bellek.ac()
    if not os.path.isfile(os.path.join(ROOT, 'kshots', sid + '.py')):
        raise SystemExit('HATA: kshots/%s.py yok.' % sid)
    mod = importlib.import_module('kshots.' + sid)
    S = mod.Shot()
    S.setup()
    if not hasattr(S, 'id'):
        S.id = sid
    return S


def finished(S, sid, f, raw=False):
    """the finished uint8 RGB frame f of shot S (raw=True: no overlay, no finish)"""
    import numpy as np
    from motor import comp
    img = S.frame(f)
    assert getattr(img, 'shape', None) == (H_, W_, 3), 'shot %s frame %d has shape %r, expected (%d, %d, 3)' % (
        sid, f, getattr(img, 'shape', None), H_, W_)
    if raw:
        return comp.to8(np.clip(img, 0, 1), f)
    from kr import ust
    once = img.copy(); img = ust.apply(sid, img, f)
    if not np.array_equal(once, img): YAZILI.add(sid)
    img = comp.finish(img, f, **(getattr(S, 'finish', None) or {}))
    return comp.to8(img, f)


def ffmpeg(yol, adim=1, olcek=1.):
    """ham RGB kareleri borudan alıp videoya çeviren süreç"""
    cmd = [ortam.arac('ffmpeg'), '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W_, H_), '-r', '%d/%d' % (24, adim), '-i', '-', '-an']
    if olcek != 1.: cmd += ['-vf', 'scale=%d:%d:flags=area' % (int(W_ * olcek) // 2 * 2, int(H_ * olcek) // 2 * 2)]
    return subprocess.Popen(cmd + ['-c:v', 'libx264', '-crf', '6', '-preset', 'veryfast', '-pix_fmt', 'yuv444p', '-f', 'matroska', yol], stdin=subprocess.PIPE)


def kareler(sid, adim=1, a=0, b=None):
    """çizilecek kareler.  adim > 1: film çizelgesinde adim'in katına düşenler (çekimler art arda gelince aralık bozulmaz)"""
    from kr import zaman
    n = zaman.LEN[sid]; s = getattr(zaman, 'START', {}).get(sid, 0)
    return [f for f in range(max(0, a), n if b is None else min(n, b)) if (s + f) % adim == 0]


def main():
    ap = argparse.ArgumentParser(description='bir çekimi çizer: out/<çekim>.mkv')
    ap.add_argument('shot')
    ap.add_argument('--range', default=None, help='a:b = a … b-1 kareleri (yazılmazsa hepsi)')
    ap.add_argument('--jobs', type=int, default=0, help='işçi süreç sayısı (yazılmazsa bilgisayara göre)')
    ap.add_argument('--adim', type=int, default=1, help='her kaçıncı kare')
    ap.add_argument('--olcek', type=float, default=1., help='çıkış boyu, .5 = yarı')
    ap.add_argument('--temiz', action='store_true', help='önce çekimin cache/ dosyalarını sil')
    ap.add_argument('--out', default=None, help='çıkış dosyası (yazılmazsa out/<çekim>.mkv)')
    A = ap.parse_args()
    from kr import zaman
    LEN = zaman.LEN
    if A.shot not in LEN:
        raise SystemExit('HATA: %s adlı çekim yok. Bu filmin çekimleri: %s' % (A.shot, ', '.join(LEN)))
    a, b = 0, None
    if A.range:
        p = A.range.split(':')
        a = int(p[0]) if p[0] else 0
        b = int(p[1]) if len(p) > 1 and p[1] else None
    adim = max(1, A.adim)
    frames = kareler(A.shot, adim, a, b)
    if not frames:
        raise SystemExit('HATA: bu aralıkta kare yok (%s %d kare).' % (A.shot, LEN[A.shot]))
    parca = bool(A.range) or adim > 1 or A.olcek != 1.
    out = os.path.abspath(A.out or os.path.join('out', 'onizleme' if parca else '', A.shot + '.mkv'))
    ortam.arac('ffmpeg')
    import havuz
    q = havuz.Is(A.shot, frames, out, adim, A.olcek, tam=not A.range); jobs = A.jobs or ortam.isci()
    if A.temiz: taze.temizle(A.shot)
    kaynak = [s for s in getattr(zaman, 'KAYNAK', {}).get(A.shot, ()) if not os.path.exists('out/%s.mkv' % s)]
    if kaynak:                                                    # kaynak çekimler çizilmemiş: onları çizen tek süreç yeter
        print('%s, %s çekimlerinin bitmiş videosunu okur; olmayanları kendisi çizer (tek süreç, yavaş).' % (A.shot, ', '.join(kaynak)), flush=True)
        jobs = 1; q.tek = True
    elif not taze.hazir_mi(A.shot): print('%s  hazırlanıyor (ilk seferde uzun sürer) …' % A.shot, flush=True)
    if havuz.ciz([q], jobs): sys.exit(1)


if __name__ == '__main__':
    try:
        main()
    except SystemExit:
        raise
    except KeyboardInterrupt:
        sys.exit('\ndurduruldu')
    except BaseException:
        import traceback
        traceback.print_exc()
        sys.exit(1)
