"""python tools/still.py <çekim> [kare ...] [--film ad] [--sheet] [--strip a:b:adım] [--crop x,y[,en,boy]]... [--scale .5] [--raw] [--altyazi] [--temiz]

Bir çekimin tek karelerini çizer (video çizmez, ffmpeg istemez) → qa/<çekim>/fNNNN.jpg.  Kare, filmdekiyle aynı yoldan geçer.
  --sheet          kareleri tek sayfada gösterir → qa/<çekim>/sheet.jpg (640×360 kutular, kare numarası solda altta; --cols sütun sayısı)
  --strip a:b:s    a, a+s, a+2s … b'ye kadar; hareketi görmek için (--sheet ile aynı sayfa)
  --crop           1:1 kesit (varsayılan 600×450) → fNNNN_cK.jpg; birkaç kez yazılabilir
  --raw            yazılar ve bitiş (parlama, gren) olmadan          --temiz   önce çekimin cache/ dosyalarını siler
  --altyazi        o anda söylenen cümle altta (filmdeki --altyazi ile aynı)
  --out KLASÖR     başka bir klasöre yazar"""
import os
import sys
import time
import argparse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ortam                                                    # noqa: E402
import taze                                                     # noqa: E402
from render import load_shot, finished, ROOT                    # noqa: E402  (same frame pipeline as the render)


def _crop_arg(s):
    v = [int(round(float(x))) for x in s.split(',')]
    if len(v) == 2:
        v += [600, 450]
    if len(v) != 4:
        raise argparse.ArgumentTypeError('--crop x,y ya da x,y,en,boy ister')
    return v


def main():
    ap = argparse.ArgumentParser(description='bir çekimin tek karelerini çizer')
    ap.add_argument('shot')
    ap.add_argument('frames', nargs='*', type=int)
    ap.add_argument('--crop', action='append', type=_crop_arg, default=[])
    ap.add_argument('--sheet', action='store_true')
    ap.add_argument('--strip', default=None, help='a:b:adım')
    ap.add_argument('--raw', action='store_true', help='yazısız, bitişsiz')
    ap.add_argument('--altyazi', action='store_true', help='söylenen cümleyi alta yazar')
    ap.add_argument('--scale', type=float, default=1.0)
    ap.add_argument('--temiz', action='store_true', help='önce çekimin cache/ dosyalarını sil')
    ap.add_argument('--out', default=None)
    ap.add_argument('--cols', type=int, default=3)
    A = ap.parse_args()
    frames = list(A.frames)
    if A.strip:
        p = [int(x) for x in A.strip.split(':')]
        a, b, st = p[0], p[1], (p[2] if len(p) > 2 else 1)
        frames += list(range(a, b, max(1, st)))
        A.sheet = True
    t0 = time.time()
    if A.temiz: taze.temizle(A.shot)
    if os.path.isfile(os.path.join(ROOT, 'kshots', A.shot + '.py')): taze.cache_ac(A.shot)
    S = load_shot(A.shot)
    import numpy as np
    import cv2
    n = int(S.n)
    print('hazırlık %.1f sn, çekim %d kare' % (time.time() - t0, n), flush=True)
    if not frames:
        frames = [0]
    bad = [f for f in frames if not 0 <= f < n]
    if bad:
        raise SystemExit('HATA: %s çekiminde kareler 0 … %d; olmayan: %s' % (A.shot, n - 1, bad))
    out = os.path.abspath(A.out or os.path.join(ROOT, 'qa', A.shot))
    os.makedirs(out, exist_ok=True)
    tiles = []
    for f in frames:
        t = time.time()
        u8 = finished(S, A.shot, f, raw=A.raw)
        if A.altyazi:
            from kr import zaman
            import altyazi
            u8 = altyazi.yaz(u8, (zaman.START.get(A.shot, 0) + f) / zaman.FPS, zaman.LINE, [a / zaman.FPS for a in zaman.START.values()])
        print('f%04d %.2f sn' % (f, time.time() - t), flush=True)
        bgr = np.ascontiguousarray(u8[..., ::-1])
        for k, (x, y, w, h) in enumerate(A.crop):
            x0, y0 = max(0, x), max(0, y)
            c = bgr[y0:y + h, x0:x + w]
            if c.size:
                ortam.resim_yaz(os.path.join(out, 'f%04d_c%d.jpg' % (f, k)), c, 92)
        if A.sheet:
            tile = cv2.resize(bgr, (640, 360), interpolation=cv2.INTER_AREA)
            cv2.putText(tile, '%d' % f, (8, 350), cv2.FONT_HERSHEY_SIMPLEX, .8, (0, 0, 0), 4, cv2.LINE_AA)
            cv2.putText(tile, '%d' % f, (8, 350), cv2.FONT_HERSHEY_SIMPLEX, .8, (0, 255, 255), 2, cv2.LINE_AA)
            tiles.append(tile)
        else:
            img = bgr
            if A.scale != 1.0:
                img = cv2.resize(bgr, (max(1, int(round(bgr.shape[1] * A.scale))), max(1, int(round(bgr.shape[0] * A.scale)))),
                                 interpolation=cv2.INTER_AREA)
            ortam.resim_yaz(os.path.join(out, 'f%04d.jpg' % f), img, 90)
    taze.cache_kapat(A.shot)
    if A.sheet and tiles:
        cols = max(1, A.cols)
        while len(tiles) % cols:
            tiles.append(np.zeros_like(tiles[0]))
        rows = [np.concatenate(tiles[i:i + cols], 1) for i in range(0, len(tiles), cols)]
        p = os.path.join(out, 'sheet.jpg')
        ortam.resim_yaz(p, np.concatenate(rows, 0), 88)
        print(p)
    else:
        print(out)


if __name__ == '__main__':
    main()
