"""--altyazi: anlatılan cümle ekranın altında, okunacak boyda.  Seslendirme yokken film anlaşılsın diye.

    satirlar(LINE, kesme)          → [(başlangıç sn, bitiş sn, yazı)]; bölme yerleri nokta, soru işareti, virgül ya da yaklaşık 44 harf.
                                   kesme = çekimlerin başladığı saniyeler: eski cümle yeni çekime sarkmaz
    seritler(LINE, sure, kare_sn, en, boy, kesme)   → (şeridin üst kenarı, yüksekliği, her kare için rgba baytları): tools/film.py bunu birleştirirken videonun üstüne koyar
    yaz(rgb, sn, LINE)             tek kareye yazar (tools/still.py --altyazi)

Yazı çekimlerin videosuna değil, birleştirme sırasında filme konur.  Bu yüzden altyazılı ve altyazısız film aynı çekimleri kullanır,
hiçbir çekim yeniden çizilmez.  Harfler Nunito (fonts/); Pillow ile resme çevrilir, ffmpeg'in yazı süzgeçleri kullanılmaz."""
import functools
import os
import re

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONTS = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fonts'))
BOY, KENAR, ALT = 50, 6, 58                                       # 1080 yükseklikte: harf boyu, dış çizgi, taban çizgisinin alttan uzaklığı (px)
UST = 110                                                         # şeridin taban çizgisi üstünde kalan yüksekliği
RENK, DIS = (255, 255, 255, 255), (20, 12, 8, 235)
BITIS = re.compile(r'[.!?…:]["\'”’»]?$')
SS = 2                                                            # harfler iki kat büyük çizilip küçültülür


def satirlar(LINE, kesme=()):
    kel = [w for l in LINE for w in l['words']]; out, p = [], []
    for i, w in enumerate(kel):
        p.append(w); n = len(' '.join(x['w'] for x in p)); son = kel[i + 1]['w'] if i + 1 < len(kel) else ''
        sinir = 56 if BITIS.search(son) else 44                   # cümlenin son kelimesi tek başına kalmasın
        if not son or BITIS.search(w['w']) or (n > 22 and re.search(r'[,;]["\'”’»]?$', w['w'])) or n + len(son) > sinir:
            out.append([p[0]['start'] - .08, w['end'] + .5, ' '.join(x['w'] for x in p)]); p = []
    bit = [w['end'] for w in kel]
    for a in out:
        soz = max([e for e in bit if e <= a[1] - .5 + 1e-6], default=a[1])                       # satırın son kelimesinin bittiği an
        a[1] = min([a[1]] + [k for k in kesme if soz - .02 <= k < a[1]])                         # kesmeden sonra eski cümle kalmaz
        a[0] = min([a[0]] + [k for k in kesme if a[0] - .25 <= k < a[0]])                        # yeni cümle kesmeyle birlikte gelir
    for a, b in zip(out, out[1:]): a[1] = min(a[1], b[0])
    return [tuple(a) for a in out]


@functools.lru_cache(None)
def _font(px):
    """temel harfler ve ş, ğ, İ gibi harfler iki ayrı dosyada"""
    try: return tuple(ImageFont.truetype(os.path.join(FONTS, 'nunito-%s-800-normal.woff2' % k), px) for k in ('latin', 'latin-ext'))
    except OSError: return (ImageFont.truetype(os.path.join(FONTS, 'Anton-Regular.ttf'), px),) * 2      # Pillow woff2 açamıyorsa


def _sec(F, c): return F[1] if 0x100 <= ord(c) < 0x250 and c != 'ı' else F[0]


@functools.lru_cache(64)
def _serit(yazi, en, boy):
    """yazı ortada, saydam zemin üstünde → uint8 (h, en, 4)"""
    k = boy / 1080. * SS; h = int(round((UST + ALT) * boy / 1080.)); im = Image.new('RGBA', (en * SS, h * SS), DIS[:3] + (0,))
    if yazi:
        px = BOY * k; d = ImageDraw.Draw(im); y = UST * k
        while True:                                               # sığmayan uzun cümle küçülür
            F = _font(max(8, int(round(px)))); g = [_sec(F, c).getlength(c) for c in yazi]
            if sum(g) <= .94 * en * SS or px < 10: break
            px *= .94
        for dolgu in (dict(fill=DIS, stroke_width=max(1, int(round(KENAR * k))), stroke_fill=DIS), dict(fill=RENK)):      # önce bütün dış çizgiler
            x = (en * SS - sum(g)) / 2.
            kat = Image.new('RGBA', im.size, DIS[:3] + (0,)) if 'stroke_fill' in dolgu else im; dd = ImageDraw.Draw(kat) if kat is not im else d
            for c, w in zip(yazi, g): dd.text((x, y), c, font=_sec(F, c), anchor='ls', **dolgu); x += w
            if kat is not im: im = kat; d = ImageDraw.Draw(im)
    a = np.asarray(im, np.float32); al = a[..., 3:4] / 255.; a = np.concatenate([a[..., :3] * al, a[..., 3:4]], -1)            # saydamlıkla çarpıp küçült
    a = a.reshape(h, SS, en, SS, 4).mean((1, 3)); al = np.maximum(a[..., 3:4] / 255., 1e-6)
    return np.clip(np.concatenate([a[..., :3] / al, a[..., 3:4]], -1) + .5, 0, 255).astype(np.uint8)


def _yazi(S, sn):
    return next((y for a, b, y in S if a <= sn < b), '')


def seritler(LINE, kare, kare_sn, en, boy, kesme=()):
    S = satirlar(LINE, kesme); h = _serit('', en, boy).shape[0]
    return boy - h, h, (_serit(_yazi(S, i * kare_sn), en, boy).tobytes() for i in range(kare))


def yaz(rgb, sn, LINE, kesme=()):
    boy, en = rgb.shape[:2]; r = _serit(_yazi(satirlar(LINE, kesme), sn), en, boy); y = boy - r.shape[0]; a = r[..., 3:4] / 255.
    out = rgb.copy(); out[y:] = np.clip(out[y:] * (1 - a) + r[..., :3] * a + .5, 0, 255).astype(np.uint8); return out
