"""Metinden kelime zamanları.  Çekimler ve efektler bu zamanlara bağlanır, saniyeler gözle tahmin edilmez.

    python ses-araclari/zamanla.py 2-kahveci/filmler/benim-filmim            ses daha yoksa: okuma hızından tahmin
    python ses-araclari/zamanla.py 2-kahveci/filmler/benim-filmim --ses      gerçek kayıttan: filmin ses/seslendirme.mp3 dosyası (faster-whisper)
    python ses-araclari/zamanla.py 2-kahveci/filmler/benim-filmim --ses okuma.mp3    kayıt başka yerdeyse

Okur : <film>/metin.txt      her satır bir cümle ya da cümle parçası; [BÖLÜM] başlık, # açıklama; "…" bilinçli uzun duraktır
Yazar: <film>/zaman.js       JavaScript filmleri:  DUR (sn) ve WORDS = [{w: kelime, s: başlangıç, e: bitiş}, …]
       <film>/ses/zaman.json Python filmleri:      [{sec: bölüm, text, start, end, words: [{w, start, end}]}, …]
Hangisini yazacağını klasörden anlar (film.json varsa JavaScript, kr/ varsa Python). Sayıları metinde yazıyla yazın: "bin yetmiş bir".

--hiz 6.65   saniyede hece (tahmin için; Türkçe anlatımda 6–7 doğaldır)      --son 2.0   son kelimeden sonra kalan görüntü (sn)
--model small  kaydı dinleyen model: small ya da medium (daha yavaş, daha iyi duyar)"""
import argparse
import json
import math
import os
import re
import sys

DURAK = {'.': .44, '!': .44, '?': .44, ',': .20, ';': .20, ':': .30}
UZUN = .60                                                            # "…"
UNLU = set('aeıioöuüâîûAEIİOÖUÜÂÎÛ')


def hece(w): return max(1, sum(c in UNLU for c in w))


def oku(yol):
    if not os.path.isfile(yol): sys.exit('HATA: %s bulunamadı. Filmin okunacak metnini bu dosyaya yazın (örnek: metin-iskeleti/bos_metin.txt).' % yol)
    satir, bolum = [], ''
    for s in open(yol, encoding='utf-8-sig'):
        s = s.strip()
        if not s or s.startswith('#'): continue
        m = re.match(r'\[(.+)\]$', s)
        if m: bolum = m.group(1); continue
        satir.append((bolum, s))
    if not satir: sys.exit('HATA: %s boş.' % yol)
    rakam = [w for _, s in satir for w in s.split() if re.search(r'\d', w)]
    if rakam: print('UYARI: Rakamlar okunduğu gibi yazılmalı, yoksa süre yanlış çıkar (1071 → bin yetmiş bir): ' + ', '.join(rakam))
    return satir


def durak(w):
    if w.endswith('…') or w.endswith('...'): return UZUN
    return DURAK.get(w.rstrip('"”’\'')[-1:], 0.)


def tahmin(satirlar, hiz, bas=.10):
    t, out = bas, []
    for bolum, s in satirlar:
        W = []
        for w in s.split():
            d = hece(w) / hiz; W.append({'w': w, 'start': round(t, 3), 'end': round(t + d, 3)}); t += d + durak(w)
        out.append({'sec': bolum, 'text': s, 'start': W[0]['start'], 'end': W[-1]['end'], 'words': W})
    return out


def yaz(film, L, son):
    bitis = L[-1]['words'][-1]['end']
    if os.path.exists(os.path.join(film, 'film.json')):
        dur = math.ceil((bitis + son) * 30) / 30; W = [{'w': k['w'], 's': k['start'], 'e': k['end']} for l in L for k in l['words']]
        yol = os.path.join(film, 'zaman.js')
        open(yol, 'w', encoding='utf-8', newline='\n').write('// ses-araclari/zamanla.py yazar, elle değiştirmeyin.\nconst DUR = %.3f;\nconst WORDS = [\n%s\n];\n' % (
            dur, ',\n'.join('  ' + json.dumps(w, ensure_ascii=False) for w in W)))
    elif os.path.isdir(os.path.join(film, 'kr')):
        os.makedirs(os.path.join(film, 'ses'), exist_ok=True); yol = os.path.join(film, 'ses', 'zaman.json')
        json.dump(L, open(yol, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
    else: sys.exit('HATA: %s bir film klasörü değil (film.json ya da kr/ yok).' % film)
    n = 0
    for l in L:
        print('%6.2f–%6.2f  ' % (l['start'], l['end']) + ' '.join('%s[%d]' % (k['w'], n + i) for i, k in enumerate(l['words']))); n += len(l['words'])
    print('→ %s   %d kelime, konuşma %.1f sn' % (yol, n, bitis))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); sys.stderr.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(); ap.add_argument('film'); ap.add_argument('--ses', nargs='?', const=''); ap.add_argument('--hiz', type=float, default=6.65); ap.add_argument('--son', type=float, default=2.); ap.add_argument('--model', default='small')
    A = ap.parse_args()
    if not os.path.isdir(A.film): sys.exit('HATA: %s klasörü yok. Önce _sablon klasörünü bu adla kopyalayın.' % A.film)
    satirlar = oku(os.path.join(A.film, 'metin.txt'))
    if A.ses is not None:                                             # yalnız "--ses" yazıldıysa filmin kendi kaydı: ses/seslendirme.*
        from kayittan import dinle
        aday = [os.path.join(A.film, 'ses', 'seslendirme.' + u) for u in ('wav', 'mp3', 'm4a', 'aac', 'ogg', 'opus', 'flac', 'wma')]; ses = A.ses or next(filter(os.path.isfile, aday), '')
        if not ses: sys.exit('HATA: Ses kaydı yok. Kaydınızı şu adla koyun: %s' % os.path.join(A.film, 'ses', 'seslendirme.mp3'))
        L = dinle(ses, satirlar, A.model)
    else: L = tahmin(satirlar, A.hiz)
    yaz(A.film, L, A.son)
