"""Zaman çizelgesi: hangi çekim hangi kelimede başlar.  Kesmeler saniyeye değil kelimeye bağlıdır; metin ya da ses değişince
ses-araclari/zamanla.py yeniden çalışır ve çekimler kendiliğinden yeni yerine oturur.

    from kr.zaman import LEN, at
    LEN['k3']                      k3 kaç kare sürüyor (saniyede 24 kare)
    at('k3', 2, 'sönerdi')         metnin 2 numaralı satırındaki "sönerdi" k3'ün kaçıncı karesinde başlar (satırlar 0'dan sayılır)
    at('k3', 2, 'sönerdi', 'end')  aynı kelime kaçıncı karede biter
    sec('k3', 4.5)                 filmin 4,5. saniyesi k3'ün kaçıncı karesi

Çizelgeyi görmek için, 3-kratos/ klasöründe:  python filmler/_sablon/kr/zaman.py"""
import json
import os
import sys

if __name__ == '__main__':                        # hata yazıları da Türkçe harfle çıksın
    for _a in (sys.stdout, sys.stderr):
        _a.reconfigure(encoding='utf-8')

FPS = 24
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))

# ---------------------------------------------------------------------------------------------------------------- BURASI DEĞİŞİR
# (çekim, satır numarası, kelimenin başı).  Çekim o kelimeden ONCE saniye önce başlar.  İlk çekim her zaman 0. karede başlar.
# Çekim eklemek: buraya bir satır yazın, kshots/ içine aynı adla bir dosya koyun.
CUTS = [
    ('k1', 0, 'Fener'),          # kahraman karanlıktan çıkar, adı çarpar
    ('k2', 1, 'kırk'),           # mekân: kayalık ve fener kulesi
    ('k3', 2, 'Bir'),            # yakın yüz, baş döner, ışık söner
    ('k4', 3, 've'),             # el ve alev
    ('k5', 3, 'alevle'),         # kahraman arkadan, gemi
    ('k6', 4, 'Ama'),            # bebek
]
ONCE = .10                       # kesme kelimeden bu kadar saniye önce gelir (göz kulaktan önce hazır olur)
KUYRUK = 1.7                     # son kelimeden sonra görüntünün süreceği saniye
EN_KISA = 12                     # bir çekim bundan az kare sürerse uyarı verilir (12 kare = yarım saniye)
# ------------------------------------------------------------------------------------------------------------------------------


def _load():
    p = os.path.join(ROOT, 'ses', 'zaman.json')
    if not os.path.exists(p):
        raise SystemExit('HATA: ses/zaman.json yok. Önce şunu çalıştırın: python ses-araclari/zamanla.py <film klasörü>')
    with open(p, encoding='utf-8') as fh:
        return json.load(fh)


def _kucuk(s):
    """Türkçe küçük harf (Python 'I' harfini 'i' yapar, bizde 'ı' olmalı)"""
    return s.replace('I', 'ı').replace('İ', 'i').lower()


LINE = _load()                   # metnin satırları: [{sec, text, start, end, words: [{w, start, end}]}]


def word(li, bas):
    """li numaralı satırda bas ile başlayan ilk kelime -> {w, start, end}"""
    if not 0 <= li < len(LINE):
        raise SystemExit('HATA: metinde %d numaralı satır yok (0..%d arası var).' % (li, len(LINE) - 1))
    for w in LINE[li]['words']:
        if _kucuk(w['w']).startswith(_kucuk(bas)):
            return w
    raise SystemExit('HATA: %d numaralı satırda "%s" ile başlayan kelime yok. Satırdaki kelimeler: %s\n'
                     'metin.txt değiştiyse CUTS listesini (kr/zaman.py), kr/ust.py ve çekimlerdeki at(...), ses/miks.py içindeki S(...) kelimelerini de değiştirin.'
                     % (li, bas, ' '.join(w['w'] for w in LINE[li]['words'])))


END = LINE[-1]['words'][-1]['end'] + KUYRUK
_FR = [0] + [int(round((word(li, b)['start'] - ONCE) * FPS)) for _, li, b in CUTS[1:]] + [int(round(END * FPS))]
SHOTS = [(s, _FR[i], _FR[i + 1] - _FR[i]) for i, (s, _, _) in enumerate(CUTS)]          # (çekim, ilk kare, uzunluk)
START = {s: a for s, a, n in SHOTS}
LEN = {s: n for s, a, n in SHOTS}
N = _FR[-1]                      # filmin toplam karesi
HOOK = SHOTS                     # araçlar bu adı da arar: kısa film olduğu için filmin tamamı kancadır
for _s, _a, _n in SHOTS:
    if _n < EN_KISA:
        raise SystemExit('HATA: %s yalnızca %d kare sürüyor. CUTS listesindeki kelimelerin sırasını kontrol edin.' % (_s, _n))


def at(shot, li, bas, edge='start'):
    """li numaralı satırdaki kelime, shot çekiminin kaçıncı karesinde başlar (edge='end': biter).  Çekimin dışına da düşebilir."""
    return int(round(word(li, bas)[edge] * FPS)) - START[shot]


def sec(shot, t):
    """filmin t. saniyesi, shot çekiminin kaçıncı karesi"""
    return int(round(t * FPS)) - START[shot]


if __name__ == '__main__':
    for s, a, n in SHOTS:
        print('%-4s kare %4d-%4d  %5.2f-%5.2f sn  %3d kare' % (s, a, a + n - 1, a / FPS, (a + n) / FPS, n))
    print('toplam %d kare, %.2f sn' % (N, N / FPS))
    for i, l in enumerate(LINE):
        print(i, '  '.join('%s@%d' % (w['w'], round(w['start'] * FPS)) for w in l['words']))
