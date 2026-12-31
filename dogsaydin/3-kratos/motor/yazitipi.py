"""motor.yazitipi: ekrana yazılan kelimeler için iki yazı tipi ve yazıyı maskeye çeviren işlev.

    KALIN   başlık harfleri: bilgisayarda varsa Impact, yoksa fonts/Anton-Regular.ttf
    EL      el yazısı: bilgisayarda varsa Ink Free (Windows 10/11), yoksa fonts/Caveat-Bold.ttf
    maske(yazi, KALIN, boy, pad=24, track=0.)  → float32 (h, w) 0 … 1; track = harf arası ek boşluk (px)

fonts/ içindekiler özgür lisanslıdır (OFL) ve her bilgisayarda aynı görünür.  Yalnız onları kullanmak için YAZI=paket ortam değişkeni verin.
Anton, Impact'ten dar ve uzun; Caveat, Ink Free'den küçüktür.  OLCU bu farkı kapatır: (boy çarpanı, enine çekme)."""
import os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

PAKET = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'fonts'))
ANTON, CAVEAT = os.path.join(PAKET, 'Anton-Regular.ttf'), os.path.join(PAKET, 'Caveat-Bold.ttf')
OLCU = {ANTON: (.95, 1.15), CAVEAT: (1.28, 1.)}


def _bul(adlar, yedek):
    if os.environ.get('YAZI', '') != 'paket':
        for d in (os.path.join(os.environ.get('WINDIR', ''), 'Fonts'), '/System/Library/Fonts/Supplemental', '/Library/Fonts'):
            for a in adlar:
                p = os.path.join(d, a)
                if os.path.isfile(p): return p
    if not os.path.isfile(yedek): raise SystemExit('HATA: yazı tipi yok: fonts/%s. Paketi yeniden indirin.' % os.path.basename(yedek))
    return yedek


KALIN, EL = _bul(('impact.ttf', 'Impact.ttf'), ANTON), _bul(('Inkfree.ttf',), CAVEAT)
_C = {}


def maske(text, font, size, pad=24, track=0., ss=3):
    """text -> float mask (1x), tight box plus pad.  track = extra letter spacing in px"""
    key = (text, font, size, pad, track)
    if key in _C: return _C[key]
    boy, en = OLCU.get(font, (1., 1.)); F = ImageFont.truetype(font, int(size * ss * boy))
    widths = [F.getlength(c) for c in text]; tw = sum(widths) + track * ss * (len(text) - 1)
    l, t, r, b = F.getbbox(text)
    im = Image.new('L', (int(tw + 2 * pad * ss), int(b + 2 * pad * ss)), 0); d = ImageDraw.Draw(im); x = pad * ss
    for c, w in zip(text, widths): d.text((x, pad * ss), c, font=F, fill=255); x += w + track * ss
    m = np.asarray(im, np.float32) / 255.
    ys = np.where(m.max(1) > 0)[0]; m = m[max(0, ys[0] - pad * ss): ys[-1] + pad * ss]
    m = cv2.resize(m, (int(m.shape[1] * en) // ss, m.shape[0] // ss), interpolation=cv2.INTER_AREA)
    _C[key] = m; return m
