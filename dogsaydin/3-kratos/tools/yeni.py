"""python tools/yeni.py <film-adi>        filmler/_sablon klasörünü yeni bir film olarak kopyalar

Yalnız kaynak dosyalar kopyalanır.  cache/, qa/, out/ ve üretilmiş .wav dosyaları kopyaya girmez; şablonu denemiş olsanız bile yeni film temiz başlar."""
import os
import re
import shutil
import sys

for _a in (sys.stdout, sys.stderr):
    _a.reconfigure(encoding='utf-8')
KOK = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'filmler'))
if len(sys.argv) != 2 or sys.argv[1].startswith('-'):
    sys.exit('Kullanım: python tools/yeni.py <film-adi>      örnek: python tools/yeni.py ipek-yolu')
ad = sys.argv[1]
if not re.fullmatch(r'[a-z0-9][a-z0-9_-]*', ad):
    sys.exit('HATA: film adında yalnız küçük harf (a-z), rakam ve tire olsun; Türkçe harf ve boşluk olmasın. Yazdığınız: %s' % ad)
hedef = os.path.join(KOK, ad)
if os.path.exists(hedef):
    sys.exit('HATA: filmler/%s zaten var. Başka bir ad seçin ya da o klasörle devam edin.' % ad)
shutil.copytree(os.path.join(KOK, '_sablon'), hedef, ignore=shutil.ignore_patterns('cache', 'qa', 'out', '__pycache__', '*.wav'))
print('Hazır: 3-kratos/filmler/%s\nSıradaki iş: filmler/%s/metin.txt dosyasını yazın, sonra kelime zamanlarını çıkarın:\n  python ../ses-araclari/zamanla.py filmler/%s' % (ad, ad, ad))
