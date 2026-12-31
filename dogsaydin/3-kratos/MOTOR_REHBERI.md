# Motor rehberi: bu stilde yeni film yapmak

Bu dosya yapay zekâ (Claude) için yazıldı. İçinde şunlar var: şablonu nasıl kopyalarsınız, bir kare hangi sırayla kurulur, kahraman nasıl değişir,
motor klasöründeki işlevler ne yapar, hangi hatalar saat kaybettirir. Bütün komutlar ve örnekler bu pakette çalıştırılıp denendi.

İçindekiler: [1 Başlangıç](#1-başlangıç) · [2 Şablonda ne var](#2-şablonda-ne-var) · [3 Bir karenin sırası](#3-bir-karenin-sırası) · [4 Çekim dosyası](#4-çekim-dosyası) ·
[5 Zaman ve kelimeler](#5-zaman-ve-kelimeler) · [6 Kahramanı değiştirmek](#6-kahramanı-değiştirmek) · [7 Motor işlevleri](#7-motor-işlevleri) · [8 Tarifler](#8-tarifler) ·
[9 Ses](#9-ses) · [10 Çalışma sırası](#10-çalışma-sırası) · [11 Süreler](#11-süreler) · [12 Tuzaklar](#12-tuzaklar) · [13 Zayıf yerler](#13-zayıf-yerler)

Bütün komutlar `3-kratos/` klasöründe çalışır. `python` yazan yerde paketin sanal ortamındaki Python'u kullanın.

## 1. Başlangıç

`filmler/_sablon/` klasörü 11,5 saniyelik, altı çekimlik, sesli, bitmiş bir filmdir: "Fener bekçisi olarak doğsaydın". Yeni film onun kopyasıdır.
Kopyayı kurulumdan hemen sonra, hiçbir şey değiştirmeden bir kez çalıştırın. Çalıştığını görünce değiştirmeye başlayın.

1. Şablonu kopyalayın: `python tools/yeni.py deneme`. Adda yalnız küçük harf, rakam ve tire olsun. Komut şablonun `cache/`, `qa/` ve `out/` klasörlerini kopyaya almaz.
2. Metni yazın: `filmler/deneme/metin.txt`.
3. Kelimelerin zamanını çıkarın: `python ../ses-araclari/zamanla.py filmler/deneme`
4. Metni değiştirdiyseniz eski kelimeleri dört yerde yenileyin: `kr/zaman.py` içindeki `CUTS`, `kr/ust.py` başındaki satırlar, çekimlerdeki `at(...)`, `ses/miks.py` içindeki `S(...)`.
5. Çizelgeye bakın: `python filmler/deneme/kr/zaman.py`
6. Bir kareye bakın: `python tools/still.py k1 36 --film deneme`
7. Sesi üretin: `python filmler/deneme/ses/miks.py`
8. Filmi hızlı deneyin: `python tools/film.py --film deneme --onizleme`
9. Filmin tamamını çizin: `python tools/film.py --film deneme`

8 ve 9'u her değişiklikten sonra yeniden verebilirsiniz. Araç hangi çekimin kodunun, zamanının ya da yazısının değiştiğine bakar, yalnız onları yeniden çizer ve hangilerini neden çizdiğini yazar.
Bütün çekimlerin kullandığı bir dosya değiştiyse (`kr/zaman.py`, `ses/zaman.json`, `motor/ink.py` gibi) hepsi yeniden çizilir.

Seslendirme yoksa 8 ve 9'un sonuna `--altyazi` ekleyin: anlatılan cümle altta yazar, film sessizken de anlaşılır. Örnek: `python tools/film.py --film deneme --altyazi`.
Altyazı birleştirirken konur. Açıp kapatmak hiçbir çekimi yeniden çizdirmez.

Bitmiş film `filmler/deneme/out/deneme.mp4` olur.

## 2. Şablonda ne var

| Dosya | Ne yapar | Yeni filmde |
|---|---|---|
| `metin.txt` | okunacak metin, her satır bir cümle parçası | baştan yazılır |
| `ses/zaman.json` | her kelimenin saniyesi | `zamanla.py` üretir, elle değiştirmeyin |
| `kr/zaman.py` | hangi çekim hangi kelimede başlar (`CUTS` listesi) | `CUTS` değişir |
| `kr/kahraman.py` | kahramanın kendisi: `TASARIM` sözlüğü, başlıklar, giysiler | `TASARIM` değişir, gerekirse yeni başlık ya da giysi eklenir |
| `kr/yuz.py` | göz, kaş, burun, ağız, sakal, ifadeler | genellikle değişmez |
| `kr/sekil.py` | üç boyutlu şekli düz renkli çizime çevirir | değişmez |
| `kr/isik.py` | sahne ışıkları (`ISIKLAR`) | yeni ışık eklenebilir |
| `kr/el.py` | avuç içi yukarıda duran el, kandil, alev | duruş ve eldeki eşya değişir |
| `kr/bebek.py` | bebek ve beşik; başlığı ve göz rengini kahramandan alır | renkler ve beşik değişir |
| `kr/yer_deniz.py` | dış mekân: gök, deniz, kaya, kule, gemi | kendi mekânınızla değişir |
| `kr/yer_oda.py` | iç mekân: taş oda, pencere, lamba | kendi mekânınızla değişir |
| `kr/ortak.py` | önbellek, katmanlı kamera, küçük zamanlama işlevleri; her mekânda işe yarayan boyama yardımcıları `boya_ve_ciz`, `kirik`, `kaya_ciz` | değişmez |
| `kr/ust.py` | isim kartı, sayaç, kapanış yazısı | baştaki yazılar ve kelimeler değişir |
| `kshots/k1.py` … `k6.py` | her çekim bir dosya | her biri yeniden yazılır |
| `kshots/sayfa.py` | filmde yer almayan kontrol sayfası: kahraman farklı duruş, ışık ve ifadelerde | değişmez |
| `ses/miks.py` | müzik, efekt ve karışım | olaylar ve notalar değişir |

**Şablonda olmayan bir parça gerekirse** önce Kratos filmine bakın: karlı orman, kulübe, dağ, yanan köy, şehir ve dev heykel orada var.
Hangi çekimin hangi dosyayı kullandığı [README tablosunda](README.md#25-çekim). Kratos dosyaları birbirini çağırır; bir işlevi alırken dosyanın başındaki `import` satırlarına bakın, gerekenleri de alın.

Değişecek yerlerin başında dosyada `BURASI DEĞİŞİR` yazar. Hepsini bulmak için `kr/`, `kshots/` ve `ses/` içinde bu iki kelimeyi arayın.

## 3. Bir karenin sırası

Her kare arkadan öne kurulur. Sırayı bozmayın: ışık ve yazı yanlış yerde durursa resim kesilip yapıştırılmış gibi görünür.

| Sıra | Katman | Neden burada |
|---|---|---|
| 1 | Boyanmış uzak plan (gök, dağ, oda) | En az o kayar. Bir kez boyanır, `cache/` içinden okunur |
| 2 | Arkadaki ışık ve hareket (şimşek, huzme, uzak dalga) | Işık figürün arkasından gelirse figür öne çıkar |
| 3 | Orta plan (kule, gemi, ağaç) | Uzak plandan biraz hızlı kayar, derinlik böyle anlaşılır |
| 4 | Kahraman: düz renk, sert gölge, mürekkep çizgi | Çizgi yalnız kahramanda ve yakın eşyada kalındır; göz oraya gider |
| 5 | Kenar ışığı | Figürün ışık gelen kenarına ince parlak şerit. Koyu fonda figürü ayırır |
| 6 | Önündeki ışık ve hava (kor, kar, kül, sis) | Figürün önünden de bir şey geçmezse figür boşlukta durur |
| 7 | Yazı (`kr/ust.py`) | Bitişten önce konur, grenin altında kalsın diye |
| 8 | Bitiş (`comp.finish`): parlak yerlerin taşması, köşe kararması, gren | Bütün katmanları aynı film gibi gösterir |

1 ile 6 arasını çekim dosyası yapar. 7 ve 8'i araçlar her kareye kendisi uygular.

## 4. Çekim dosyası

Bir çekim, `kshots/` içinde `Shot` adlı sınıfı olan bir dosyadır. Dört şeyi olmalı:

- `n`: kaç kare sürdüğü. Çizelgeden alın: `LEN['k1']`.
- `setup(self)`: bir kez çalışır. Pahalı ve değişmeyen resimler burada hazırlanır.
- `frame(self, f)`: `f` numaralı kareyi döndürür. `(1080, 1920, 3)` boyunda, `float32`, kırmızı yeşil mavi sırasında, 0 ile 1 arası sayılar. 1'i biraz geçebilir, bitiş toparlar.
- `finish`: bitiş ayarları, örneğin `dict(bloom=.34, vig=.2)`. Boş sözlük varsayılan ayarları kullanır.

**En önemli kural:** `frame(f)` yalnız `f`'ye bağlı olmalı. İşçiler kareleri sırasız çizer; bir önceki kareden kalan değer kullanırsanız film titrer.
Rastgelelik gerekiyorsa sabit tohum kullanın: `np.random.default_rng(7)`.

Çizelgeye eklemeden bir şey denemek için `kshots/` içine deneme dosyası koyabilirsiniz. Aşağıdakini `filmler/deneme/kshots/kd.py` adıyla kaydedin, sonra
`python tools/still.py kd 0 12 --film deneme` komutuyla bakın. Resimler `filmler/deneme/qa/kd/` klasörüne düşer.

```python
# kshots/kd.py
import numpy as np
from motor.fx_air import snow
from motor.fx_core import put
from kr import kahraman as KH
from kr import yer_deniz as D
from kr.ortak import cached, gecis, kamera_yolu, katman


class Shot:
    id = 'kd'
    n = 24
    finish = dict(bloom=.34, vig=.22)

    def setup(self):
        self.gok = cached('gok', D.gok)                       # bir kez boyanır, sonra cache/ içinden okunur
        self.deniz = D.Deniz()

    def frame(self, f):
        t = f / 24.                                           # saniye
        yol = kamera_yolu(f, self.n, 1.0, 1.08, (20, -6))     # yavaş yakınlaşma ve kayma
        img = katman(yol, .1).plaka(self.gok)                 # .1: neredeyse hiç kaymaz
        img = self.deniz.fon(img, yol)
        img = self.deniz.ciz(img, t, yol, (0, 1, 2))
        x, y = katman(yol, 1.).nokta((960, 480))              # 1: kahramanın düzlemi
        d = KH.ciz(x, y, 260 * yol[0], yaw=-.4 + .5 * gecis(f, 0, 20), ifd='sakin', isik_='fener', f=f)
        img = KH.koy(img, d)
        return put(img, snow(f, (300, 140, 30, 5), wind=-400., fall=180., seed=1))
```

## 5. Zaman ve kelimeler

Kesmeler ve vuruşlar saniyeye değil kelimeye bağlanır. Ses kaydı gelince ya da metin değişince her şey kendiliğinden yeni yerine oturur.

`kr/zaman.py` içindeki `CUTS` listesi hangi çekimin hangi kelimede başladığını söyler: `('k3', 2, 'Bir')`, metnin 2 numaralı satırındaki "Bir" kelimesi demektir. Satırlar 0'dan sayılır.
Yeni çekim eklemek için listeye bir satır yazın ve `kshots/` içine aynı adla bir dosya koyun. Çekim silmek için ikisini de silin.
`ses/miks.py` içindeki müzik çekim sayısına kendisi uyar, efektleri siz eklersiniz. Silinen çekimin efekt satırlarını da silin; unutursanız betik hangi çekimi aradığını yazar.

| İfade | Ne verir |
|---|---|
| `LEN['k3']` | k3 kaç kare sürüyor |
| `START['k3']` | k3 filmin kaçıncı karesinde başlıyor |
| `at('k3', 2, 'sönerdi')` | 2 numaralı satırdaki "sönerdi" k3'ün kaçıncı karesinde söyleniyor |
| `at('k3', 2, 'sönerdi', 'end')` | aynı kelime kaçıncı karede bitiyor |
| `sec('k3', 4.5)` | filmin 4,5. saniyesi k3'ün kaçıncı karesi |

Kelimenin başını yazmak yeter: `'doğsay'`, "doğsaydın" kelimesini bulur. Metni değiştirip kelimeyi değiştirmeyi unutursanız araç durur ve satırdaki kelimeleri yazar.

Kelimeye bağlı hareket için üç işlev var (ilk ikisi `kr/ortak.py` içinde). Örneklerdeki `v`, `at(...)` sonucudur.

| İşlev | Ne yapar |
|---|---|
| `gecis(f, a, b)` | a karesinde 0, b karesinde 1, arası yumuşak. Dönüş, ışık geçişi, açılma |
| `parla(f, v, sure=6)` | v karesinde 1 olur, sonra söner. Şimşek, darbe, alev parlaması |
| `shake(f, guc, tohum, sonme, v)` | `motor.kit` içinde. v karesinden sonra sönen kamera sarsıntısı (piksel) |

## 6. Kahramanı değiştirmek

Kahramanın yüzü, sakalı, başlığı ve giysisi tek sözlükte durur: `kr/kahraman.py` içindeki `TASARIM`. Bütün çekimler, el ve bebek oradan okur.

1. **Üç cümleyle tarif edin.** Kim, kaç yaşında, onu ilk bakışta ayıran şey ne? Siluetten tanınmalı: başlık, sakal ya da saç.
2. **`TASARIM` değerlerini değiştirin.** Sıra önemli: önce `baslik`, `sac`, `sakal`, `giysi`; sonra `yuz_eni`, `cene`, `burun`, `yas`; en son renkler.
3. **Kontrol sayfasına bakın.** Üç kare: 0 duruşlar, 1 ışıklar, 2 ifadeler.
   `python tools/still.py sayfa 0 1 2 --film deneme --raw`
4. **Düzeltin ve yeniden bakın.** En az iki tur yapın. Bakılacaklar: siluet farklı mı, gözler okunuyor mu, gölge ışığın karşısında mı, başlık alna oturuyor mu.
5. **Eşyayı ve bebeği değiştirin.** `kr/el.py` içindeki kandil yerine kahramanın kendi eşyası, `kr/bebek.py` içindeki `BEBEK` renkleri ve beşik.

| Alan | Değerler |
|---|---|
| `baslik` | `'firtina'` (muşamba şapka), `'sarik'`, `'bere'`, `'yok'` |
| `sac` | `'yok'`, `'kisa'`, `'uzun'`. Uzun saça `ruzgar=.6` eklerseniz bir yana savrulur |
| `sakal` | `'yok'`, `'biyik'`, `'tam'`; uzunluğu `sakal_boy` (.4 kısa, 1.2 göğse kadar) |
| `giysi` | `'musamba'` (yakalı kalın ceket), `'kaftan'` |
| `yuz_eni`, `cene`, `burun` | 1 ortalama. Güvenli aralık .8 ile 1.3 arası |
| `yas` | 0 genç, 1 yaşlı (kırışık, göz altı) |
| `yara`, `boya` | yüz koordinatında noktalar; örnekleri sözlüğün içinde |
| `goz`, `kas`, `kil`, `ten`, `giysi_renk` … | renkler, `'#rrggbb'` |

Kahramanı çizen işlev: `KH.ciz(cx, cy, s, yaw=0, pitch=0, roll=0, f=0, ifd='sakin', isik_='fener', bak=(0, 0), kirp=0, govde=True, govde_yon=None, seed=3, T=None)`

- `(cx, cy)` iki gözün ortası, `s` göz çizgisinden çeneye kaç piksel. 130 uzak, 260 göğüs planı, 370 yakın yüz.
- `yaw` başı çevirir: eksi değer ekranın soluna, artı değer sağına. Güvenli aralık -.65 ile +.65.
- `ifd` ifade: `sakin`, `kararli`, `kaygi`, `huzun`, `ofke`, `haykir`, `gulumse`, `kapali`. İki ifadenin arası: `KH.Y.ifade('sakin', 'kaygi', .4)`.
- `isik_` ışık: `fener`, `gece`, `simsek`, `alev`, `oda`. İki ışığın arası: `isik('gece', 'fener', .4)` (`kr/isik.py`).
- `bak` gözün yönü, en çok .06. `kirp` 0 ile 1 arası göz kırpma.
- `T` yalnız bu çağrı için tasarım değişikliği: `T=dict(yas=.1)`.

Uzaktan ve arkadan duruş için: `KH.arkadan(x, y, boy, f, kol, isik_, alevden, ruzgar)`. `(x, y)` ayakların ortası, `kol` 0 aşağıda, 1 havada.

Hazır başlıklar yetmezse yenisini ekleyin. Bir başlık, üç boyutlu bir yüzey kurup `K.parca` ile çizen kısa bir işlevdir. Koordinatlar başın koordinatlarıdır:
gözler `y = 0`, çene `y = -1`, tepe `y = +1`, `x` kahramanın solu, `z` bize doğru. Aşağıdaki örnek fes ekler; aynı işlevi `kr/kahraman.py` içine, `BASLIKLAR` satırının üstüne koyarsanız kalıcı olur.

```python
# kshots/kd.py
import numpy as np
from motor import W, H
from motor.ink import spl
from motor.paint import rgb, f32
from kr import kahraman as KH
from kr.sekil import kubbe


def fes(K, arka, on):
    """arka: başın arkasında kalan tuval, on: başın önündeki tuval.  Dönen liste: alna düşen gölgenin sınırı"""
    ys = np.array([.40, .55, .80, 1.10, 1.36, 1.40, 1.41])                     # alttan üste yükseklikler
    en = np.array([.76, .77, .73, .67, .61, .54, .02])                         # her yükseklikte yarı genişlik
    G = kubbe(ys, en, en * 1.08, en * 1.18, 2.1, cz=-.06)                      # öne ve arkaya derinlik

    def dikis(C):                                                              # üstüne ince ayrıntı
        for j in range(0, G.shape[1], 9):
            C.line(spl(K.iz.P3(G[:, j]), n=5), 1.6 * K.k, K.ink, taper=(.2, .4), seed=j, alpha=.35)
    K.parca(on, G, K.r('baslik_renk'), merkez=(0, .8, 0), seed=K.seed + 1, detay=dikis)
    return [(-.72, .7), (.72, .7), (.72, .27), (0, .31), (-.72, .27)]


KH.BASLIKLAR['fes'] = fes


class Shot:
    id = 'kd'
    n = 1
    finish = {}

    def setup(self):
        pass

    def frame(self, f):
        img = np.empty((H, W, 3), f32)
        img[:] = rgb('#56607a')
        yeni = dict(baslik='fes', baslik_renk='#a3262c', sakal='biyik', sac='kisa', giysi='kaftan', giysi_renk='#2f4a6b', kil='#4a3426', kil_koyu='#2a1c16',
                    kil_acik='#8a6a4c', kas='#4a3426', kas_koyu='#2a1c16', yas=.4, goz='#6a4526')
        return KH.koy(img, KH.ciz(960, 500, 300, yaw=.3, f=f, T=yeni))
```

## 7. Motor işlevleri

`motor/` klasörü her filmde aynıdır, değiştirmeyin. Aşağıda film yaparken gereken işlevler dosya dosya duruyor. Kısa imzalar yazıldı; bütün ayrıntı işlevin kendi açıklamasında.

**Ortak kurallar.** Renk `'#rrggbb'` ya da üç sayıdır. Kare `(1080, 1920, 3)`, katman `(1080, 1920, 4)` boyundadır. Katmanlarda renk, saydamlıkla çarpılmış durur
(yarı saydam beyaz `.5, .5, .5, .5`). Bir katmanı resme koymak: `img = img * (1 - L[..., 3:4]) + L[..., :3]`. `comp.over(img, L)` aynı işi yapar ve ikisi de `float32` ise daha hızlıdır.
`seed` rastgeleliğin tohumudur: aynı sayı hep aynı resmi verir.

Bu bölümdeki örnekler tek başına çalışır: `3-kratos/` klasörüne `deneme.py` adıyla kaydedin, `python deneme.py` deyin, `deneme.jpg` dosyasına bakın.

### paint.py: boya

| İşlev | Ne yapar |
|---|---|
| `rgb('#aabbcc')` | rengi 0 ile 1 arası üç sayıya çevirir |
| `smooth(a, b, x)` | a'da 0, b'de 1, arası yumuşak. a > b verirseniz tersine iner |
| `grid(h, w)` | x ve y koordinat tabloları. Yazılmazsa ekran boyu |
| `ramp(t, [(0, renk), (1, renk)])` | sayı tablosunu renk geçişine çevirir |
| `fbm(h, w, boylar, agirliklar, seed, aspect)` | bulutumsu düzensizlik. `boylar` leke büyüklüğü (piksel), `aspect` enine çekme |
| `repaint(resim, boylar, seed, angle, lab)` | resmi guaş fırça darbeleriyle yeniden boyar. Boylar büyükten küçüğe: `(16, 8, 4)` |
| `mottle(resim, amt, seed)` | boya yüzeyine hafif leke |
| `flat_dabs(resim, n, seed, amt)` | büyük, yumuşak açık ve koyu lekeler |
| `lum(resim)` | parlaklık |

`repaint` stilin arka plandaki kalbidir. `angle` fırçanın yönüdür (radyan, piksel başına), su için yatay, kaya için serbest bırakın. `lab` farklı parçaları ayrı sayılarla işaretler; darbeler sınırdan taşmaz.

### ink.py ve kit.py: düz renk ve mürekkep

| İşlev | Ne yapar |
|---|---|
| `Cel()` | ekran boyunda çizim tuvali. Kenarları yumuşak |
| `C.fill(noktalar, renk, saydamlik)` | düz renkli şekil |
| `C.clip(noktalar)` … `C.unclip()` | arada çizilenler bu şeklin içinde kalır. Gölge için gerekir |
| `C.line(noktalar, kalinlik, renk, taper=(.25, .25), press=.22, seed=0)` | kalınlığı değişen mürekkep çizgi. `taper` uçların incelen payı |
| `C.grad(noktalar, p0, p1, duraklar)` | renk geçişli şekil |
| `C.layer()` | tuvali katmana çevirir |
| `spl(noktalar, kapali, corners, n)` | noktalardan geçen yumuşak eğri. `corners` keskin kalacak noktaların sırası |
| `kit.outline(C, noktalar, kalinlik, renk, seed)` | kapalı şeklin çevre çizgisi: köşelerde kesilir, her parça ayrı incelir |
| `kit.shake(f, guc, seed, sonme, t0)` | kamera sarsıntısı, iki sayı |
| `kit.contours(maske)` | maskenin sınır çizgileri |
| `kit.mask_of(noktalar)` | şeklin 0 ile 1 arası maskesi |
| `kit.para(katman, p0, p1, duraklar, 'mul')` | katmanın üstüne renk geçişi (yukarıdan aşağı kararma gibi) |
| `kit.spike(a, uc, b)` | saç tutamı, diken, alev gibi sivri şekil |
| `kit.zoomblur(resim, cx, cy, amt)` | merkezden dışa doğru bulanıklık |

```python
import numpy as np
from motor import W, H, comp
from motor.ink import Cel, spl
from motor.kit import outline
from motor.paint import rgb, ramp, fbm, grid, repaint

X, Y = grid()
n = fbm(H, W, (300, 90), (1, .5), seed=3, aspect=2.5)
img = ramp((Y + 40 * n) / H, [(0, '#1b2a52'), (.6, '#5d7fae'), (1, '#e0a66a')])
img = repaint(img, (16, 8, 4), seed=1)                                    # önce boya

C = Cel()
tepe = spl([(-50, 900), (420, 620), (900, 760), (1400, 560), (1980, 820), (1980, 1130), (-50, 1130)], True, corners=(0, 4, 5, 6))
C.fill(tepe, '#46507a')                                                   # sonra düz renk
C.clip(tepe)
C.fill(spl([(-50, 1000), (420, 700), (760, 980), (1100, 1130), (-50, 1130)], True), '#262c4c')      # sert kenarlı gölge
C.unclip()
outline(C, tepe, 5., '#11101c', seed=2)                                   # en son mürekkep
img = comp.over(img, C.layer())
comp.save('deneme.jpg', comp.finish(img, 0))
```

### karakter.py ve head3.py: kafa ve ışık

| İşlev | Ne yapar |
|---|---|
| `head3.Head(a, f, b, p, nose, ear, cheek, socket)` | üç boyutlu kafa kabuğu. Sayılar yarı genişlik, ön ve arka derinlik; boş bırakabilirsiniz |
| `h.pose(cx, cy, s, yaw, pitch, roll)` | kafayı yerleştirir ve çevirir |
| `h.P([(x, y), …])` | yüzün üstündeki noktayı ekrana düşürür. Göz, kaş, ağız böyle yapışır |
| `h.P3([(x, y, z), …])` | uzaydaki noktayı ekrana düşürür. Başlık, sakal ucu için |
| `h.face()`, `h.skull()`, `h.ear(1)` | yüzün, kafatasının, kulağın ekrandaki sınırı |
| `karakter.rim(katman, dx, dy, renk, guc, yumusaklik)` | kenar ışığı. `(dx, dy)` ışığın gittiği yön: soldan gelen ışık için `dx` artı |
| `karakter.rimlit(katman, dx, dy, palet, k)` | iki kat kenar ışığı: geniş yumuşak bant ve ince parlak çizgi. Palette `rim` ve `hot` renkleri olmalı |
| `karakter.clump(C, a, uc, b, palet, k)` | içi çizgili saç ya da sakal tutamı |
| `karakter.edge_hatch(C, noktalar, n, L, ang, w, renk)` | kenarda kısa kalem taramaları |

**İki `rim` var, karıştırmayın.** `kit.rim` resmi kaydırırken kenardan boşluk sokar; göğüs planında ekranın altında kesilen gövdeye alttan parlak bir çizgi çeker.
Ekran kenarında kesilen her figürde `karakter.rim` kullanın. Şablondaki `isik.kenar_isigi` bunu kendisi yapar.

Kabuğun nasıl çalıştığını gösteren en küçük örnek. Şablondaki `kr/yuz.py` aynı fikrin tamamıdır, sıfırdan yüz yazmanız gerekmez.

```python
import numpy as np
from motor import W, H, comp
from motor.head3 import Head
from motor.ink import Cel, spl
from motor.karakter import rim
from motor.kit import contours, mask_of, outline
from motor.paint import rgb

img = np.empty((H, W, 3), np.float32)
img[:] = rgb('#27304a')
for i, yaw in enumerate((-.5, 0., .5)):
    h = Head().pose(400 + 560 * i, 500, 200, yaw=yaw)
    C = Cel()
    dis = max(contours(mask_of([h.skull(), h.face()])), key=len)          # kafatası ve yüz birlikte: başın dış sınırı
    C.fill(dis, '#d9a27a')
    C.clip(dis)
    C.fill(spl(h.P([(-.2, 1.1), (-.12, .3), (-.2, -.5), (-.1, -1.1), (-1.2, -1.1), (-1.2, 1.1)]), True), '#8a5560')     # gölge yüze yapışık, kafayla döner
    C.unclip()
    outline(C, dis, 5., '#17131a', seed=i)
    for sg in (-1, 1):
        C.line(h.P([(sg * .18, .02), (sg * .30, .06), (sg * .44, .0)], .02), 7., '#17131a', seed=5 + sg)                   # göz
        C.line(h.P([(sg * .14, .22), (sg * .30, .28), (sg * .48, .22)], .03), 12., '#5a3420', seed=9 + sg)                 # kaş
    C.line(h.P([(-.18, -.62), (0, -.64), (.18, -.61)], .02), 6., '#17131a', seed=3)
    img = comp.over(img, rim(C.layer(), -10, 3, '#ffd9a0', .9))                                                            # ışık sağdan
comp.save('deneme.jpg', comp.finish(img, 0))
```

### comp.py: birleştirme, kamera, bitiş

| İşlev | Ne yapar |
|---|---|
| `over(resim, katman, op)` | katmanı resmin üstüne koyar |
| `blur(resim, s)` | bulanıklık. Odakta olmayan arka plan için 6 ile 12 arası |
| `bokeh(katman, radius)` | mercek bulanıklığı, ışıklar yuvarlak açılır |
| `radial(cx, cy, rx, ry)` | ortada 1, kenarda 0 olan yumuşak elips maske |
| `shaft(h, w, dortgen, yumusaklik)` | ışık huzmesi maskesi |
| `cam2d(resim, cx, cy, zoom, rot)` | büyük resimden kamera kadrajı. Şablondaki `Kamera` bunu kullanır |
| `ease(t)` | 0 ile 1 arasını yumuşatır |
| `lerp_keys(f, [(kare, değer), …])` | anahtar kareler arası yumuşak geçiş |
| `finish(resim, f, bloom, vig, grain, soft, sat, grade)` | bitiş. Çekimin `finish` sözlüğü buraya gider |
| `to8(resim, f)`, `save(yol, resim)` | 8 bite çevirir, dosyaya yazar |

`finish` için denenmiş aralık: `bloom` .30 ile .38, `vig` .16 ile .26, `grain` .012 ile .014. Bunların üstünde resim kirlenir.

### fx_core.py, fx_fire.py, fx_air.py, fx_break.py, bolt.py: ateş, hava, patlama

| İşlev | Ne yapar |
|---|---|
| `fx_core.put(resim, efekt, op)` | efekti ya da katmanı resme koyar. `None` verirseniz resmi değiştirmez |
| `fx_core.noise(x, y, z, seed)` | zamanla yumuşak değişen sayı, -1 ile 1 arası. Titreyen ışık, sallanan şey |
| `fx_core.hot(katman, thr, r)` | parlak yerlerden taşan ışık |
| `fx_core.glow_poly(sekiller, renk, r)` | şeklin çevresinde ışık |
| `fx_fire.flames(C, taban, h, t, seed, n, pal)` | çizilmiş alev. `taban` alevin oturduğu çizgi, `h` yükseklik, `n` dil sayısı |
| `fx_fire.embers(f, n, seed, box, wind)` | uçuşan korlar. `box` çıktıkları alan |
| `fx_air.snow(f, n=(520, 240, 70, 12), wind, fall, seed)` | dört derinlikte kar. `n` her derinlikteki tane sayısı |
| `fx_air.ash(f, n, seed, wind)` | dönerek uçan kül |
| `fx_air.motes(f, n, seed, light)` | ışıkta parlayan toz |
| `fx_air.mist(f, seed, y0, y1, col, amt)` | yerde sürünen sis |
| `fx_break.smoke_burst(C, f, cx, cy, boy, seed, t0=…)` | bir anda açılan duman ya da köpük bulutu |
| `fx_break.debris(C, f, (x, y), n, seed, t0=…)` | savrulan taş parçaları |
| `fx_break.dust_skirt(C, f, cx, cy, rx, ry, boy, t0=…)` | yerde halka halinde yayılan toz |
| `bolt.storm(f, p0, p1, w, seed, t0, life)` | p0'dan p1'e şimşek. Ömrü dışında `None` verir |

`t0` olayın başladığı andır; `at(...)` ile kelimeye bağlayın. **Birimi aynı değil:** `bolt.storm` kare ister, `fx_break` içindekiler saniye ister (`t0=at(...) / 24.`).
Yanlış birim hata vermez, efekt sessizce görünmez.

### clouds.py: bulut

`Sky(h, w, gok, light, seed)` bir gök kurar, `S.bank(x, taban, genislik, yukseklik, tonlar, sis_rengi, seed=…)` bulut kümesi ekler, `S.paint(seed)` boyayıp resmi verir.
`tonlar` dört renktir: ışıklı, orta, gölge, derin gölge. Uzaktaki kümeyi önce ekleyin ve renklerini göğe yaklaştırın. `layered=True` verirseniz `S.layer()` gökten ayrı katman döndürür.

### sumi.py ve yazitipi.py: fırça ve yazı

| İşlev | Ne yapar |
|---|---|
| `Page(seed).stroke([(x, y, en, hız), …], seed=…)` | kuruyan, çatallaşan fırça darbesi |
| `sayfa.ink(u)` | darbenin 0 ile 1 arası çizilmiş hali. İki tablo döndürür: boya, ıslaklık |
| `lay(resim, boya, islak, None, col, thin)` | darbeyi renkle resme koyar |
| `inkify(maske, amp, seed)` | yazının kenarını kâğıda değmiş gibi pürüzler |
| `yazitipi.maske(yazi, KALIN, boy, track)` | yazıyı maskeye çevirir. Yazı tipleri `KALIN` ve `EL`. Türkçe harflerin hepsi var |

### el3b.py: el

Üç boyutlu sağ el. `build()` ölçüleri, `pose(...)` parmak açılarını verir; `render` her pikselin yönünü ve derinliğini hesaplar, siz renge çevirirsiniz.
Şablondaki `kr/el.py` bunun tamamıdır: ten, gölge, avuç çizgileri, kol ağzı, alevden gelen ışık. Kendi elinizi yazmak isterseniz en küçük hali şu:

```python
import numpy as np
from motor import W, H, comp, el3b as E
from motor.ink import Cel
from motor.paint import rgb

yapi = E.build()
poz = E.pose(index=(20, 24, 12, 3), middle=(24, 28, 14, 0), ring=(28, 32, 16, -2), little=(32, 36, 18, -5), thumb=(4, 14, 18, 20, 0), cup=.7)      # derece
yon = E.axes(y=np.array([-.35, .80, -.45]), z=np.array([.05, .50, .86]))          # y: parmakların yönü, z: avucun baktığı yön
kamera = E.Cam(960, 640, 430 * 4.6, 4.6)                                         # ekrandaki yer, büyüklük, uzaklık
el = E.Hand(yapi, poz, yon, (0, 0, 0), cuff=dict(y=.3, thick=.10, flare=.05), arm_len=3.)
g = E.render(el, kamera, clip=(0, 0, W, H), cast=False)                          # yaklaşık 1 saniye

isik = E.unit(np.array([.7, .5, .5]))
acik = g.soft(g.N @ isik.astype(np.float32) - .15)[..., None]                    # sert kenarlı ışık maskesi
renk = rgb('#7a4a50') * (1 - acik) + rgb('#dca27c') * acik
S = E.Sheet(g.mask.shape[1], g.mask.shape[0], g.ox, g.oy)
sinir = E.outlines(g)
S.over(renk.astype(np.float32), S.poly_cov([p for p, _ in sinir]) * g.mask)
D = Cel(g.mask.shape[1], g.mask.shape[0], g.ox, g.oy)
for i, (p, _) in enumerate(sinir):
    D.line(p, 5., '#17131a', closed=True, seed=i)
for i, (p, guc, tur) in enumerate(E.edges(g)):
    D.line(p, 3., '#17131a', seed=40 + i)
img = np.empty((H, W, 3), np.float32)
img[:] = rgb('#27304a')
q = S.rgba()
y, x = g.oy, g.ox
h, w = q.shape[:2]
img[y:y + h, x:x + w] = img[y:y + h, x:x + w] * (1 - q[..., 3:4]) + q[..., :3]
img = comp.over(img, D.layer())
comp.save('deneme.jpg', comp.finish(img, 0))
```

### onbellek.py: saklanan resimler

Şablonda `kr/ortak.py` içindeki `cached(ad, işlev, …)` kullanılır: sonucu `cache/` klasörüne yazar, işlevin yazıldığı dosya değişince yeniden çizer.
Başka bir dosyadaki renge bağlı bir plaka yapıyorsanız o rengi parametre olarak verin; yoksa renk değişince plaka eski kalır. Örneği `yer_oda.plaka()`.

### hizli.py ve bellek.py: hız

Motor bunları kendisi kullanır, film yaparken bir şey yapmanız gerekmez. `hizli.py` sık geçen katman işlerini ara resim açmadan ve boş yerleri atlayarak hesaplar; sonuç yavaş yolla aynı sayıdır.
`bellek.py` büyük resimlerin belleğini elde tutar, her seferinde sistemden yeniden istemez. Yalnız Windows'ta denendi, öbür sistemlerde kapalı durur. Bir sorundan şüphelenirseniz komuttan önce `BELLEK_RAFI=0` ortam değişkenini verin.

## 8. Tarifler

İlk üç örnek `kshots/kd.py` olarak kaydedilir ve `python tools/still.py kd --strip 0:24:6 --film deneme` komutuyla hareketli bakılır. Sonrakiler tek başına çalışan `deneme.py` örnekleridir.

### Dönen kafa

Kafa dönerken gözler önce, baş sonra, gövde en son hareket eder. Işık da değişiyorsa iki paleti karıştırın.

```python
# kshots/kd.py
import numpy as np
from motor import W, H
from motor.paint import rgb, f32
from kr import kahraman as KH
from kr.isik import isik
from kr.ortak import gecis


class Shot:
    id = 'kd'
    n = 24
    finish = dict(vig=.24)

    def setup(self):
        self.fon = np.empty((H, W, 3), f32)
        self.fon[:] = rgb('#1c2540')

    def frame(self, f):
        goz, bas, govde = gecis(f, 2, 8), gecis(f, 4, 16), gecis(f, 8, 22)
        d = KH.ciz(960, 500, 330, yaw=.45 - .70 * bas, pitch=-.04 + .05 * bas, roll=.03 - .05 * bas, f=f,
                   ifd=KH.Y.ifade('sakin', 'kararli', bas), isik_=isik('fener', 'gece', gecis(f, 8, 18)),
                   bak=(.04 - .08 * goz + .04 * bas, 0.), kirp=float(np.interp(f, [6, 8, 10], [0, 1, 0])), govde_yon=(.20 - .32 * govde, 0., 0.))
        return KH.koy(self.fon.copy(), d)
```

### El ve elindeki ateş

```python
# kshots/kd.py
import numpy as np
from motor import W, H
from motor.fx_core import noise, put
from motor.paint import rgb, f32
from kr import el as E
from kr.ortak import gecis, isima


class Shot:
    id = 'kd'
    n = 24
    finish = dict(bloom=.36, vig=.26)

    def setup(self):
        self.fon = np.empty((H, W, 3), f32)
        self.fon[:] = rgb('#121a30')

    def frame(self, f):
        t = f / 24.
        guc = .9 + .1 * noise(t * 9., 3., 0, 2)                           # titreyen ışık
        d = E.el_ciz(860, 700, 420, kapan=.05 + .5 * gecis(f, 4, 18), guc=guc)
        x, y = d['alev']                                                  # fitilin ekrandaki yeri
        img = isima(self.fon.copy(), x, y - 90, 480, '#ff8a34', .34 * guc)
        img = E.el_koy(img, d)
        k = E.kandil(d)                                                   # buraya kahramanın kendi eşyası gelir
        img = img * (1 - k[..., 3:4]) + k[..., :3]
        return put(img, E.el_alevi(d, t, guc, -.2))
```

### Katmanlı, boyanmış mekân

Mekân üç ayrı plakadan kurulur ve her biri farklı hızda kayar. Plakalar ekrandan 60 piksel geniştir (`PW`, `PH`), kamera kayınca kenar görünmez.

```python
# kshots/kd.py
import numpy as np
from motor.ink import Cel, spl
from motor.paint import fbm, grid, ramp, repaint
from kr.ortak import M, PH, PW, boya_ve_ciz, cached, kamera_yolu, katman, kirik


def gok():
    X, Y = grid(PH, PW)
    n = fbm(PH, PW, (400, 120), (1, .5), 3, aspect=3.)
    return repaint(ramp((Y + 50 * n) / PH, [(0, '#2a3a6a'), (.55, '#c9785a'), (.75, '#f0b56e'), (1, '#8a5a5a')]), (18, 9, 5), seed=2)


def dag(taban, tepe, renk, golge, seed, kalin):
    """çentikli dağ sırası: düz renk, gölge yüzleri, fırça, mürekkep"""
    C = Cel(PW, PH)
    r = np.random.default_rng(seed)
    P = [(-80, taban)]
    for x in np.linspace(-80, 2000, 9):
        P.append((x, taban - r.uniform(.35, 1.) * tepe))
    P = kirik(np.array(P + [(2000, taban), (2000, 1200), (-80, 1200)]) + M, seed, 9., 34.)
    C.fill(P, renk)
    C.clip(P)
    for i in range(14):
        x, y = r.uniform(-60, 1980) + M, taban - tepe * r.uniform(.2, .8) + M
        C.fill([(x, y), (x + r.uniform(30, 90), y + 60), (x + r.uniform(60, 160), y + 500), (x - 160, y + 500)], golge, .8)
    C.unclip()
    return boya_ve_ciz(C, (11, 6, 3), seed + 1, lambda D: D.line(P[:-2], kalin, '#1a1220', taper=(0, 0), seed=seed))


class Shot:
    id = 'kd'
    n = 24
    finish = dict(vig=.2)

    def setup(self):
        self.gok = cached('ornek_gok', gok)
        self.uzak = cached('ornek_uzak', dag, 760, 330, '#7a5a78', '#5a4468', 5, 2.)
        self.yakin = cached('ornek_yakin', dag, 1010, 420, '#3c3050', '#261e38', 8, 4.5)

    def frame(self, f):
        yol = kamera_yolu(f, self.n, 1.0, 1.12, (50, -10))
        img = katman(yol, .1).plaka(self.gok)
        for plaka, k in ((self.uzak, .4), (self.yakin, 1.1)):             # yakın olan daha çok kayar
            L = katman(yol, k).plaka(plaka)
            img = img * (1 - L[..., 3:4]) + L[..., :3]
        return img
```

### Gece ateşi

Alevi iki kat çizin: arkada açık sarı ve uzun, önde kırmızımsı ve kısa. `n` küçük olursa alevin boyu sürekli değişir, titrek görünür; en az 6 verin.

```python
import numpy as np
from motor import W, H, comp
from motor.fx_core import noise, put
from motor.fx_fire import embers, flames
from motor.ink import Cel
from motor.paint import grid, rgb

f = 30
t = f / 24.
X, Y = grid()
img = np.empty((H, W, 3), np.float32)
img[:] = rgb('#141a30')
titrek = 1 + .08 * noise(t * 6., 0., 0, 1)
isik = np.exp(-((X - 960) / 420) ** 2 - ((Y - 720) / 330) ** 2) * .5 * titrek          # önce çevreye düşen ışık
img = img + isik[..., None] * rgb('#ff7a2a')
C = Cel()
taban = np.array([(860, 900), (960, 910), (1060, 900)], float)
flames(C, taban, 430, t, seed=3, n=7, hot=True, rows=1)
flames(C, taban + [0, 14], 270, t + .4, seed=8, n=7, rows=1)
L = C.layer()
img = put(img, L) + comp.blur(L[..., :3], 40) * .35                                    # alevden taşan ışık
img = put(img, embers(f, 50, 4, box=(820, 560, 1100, 900), wind=(60., -160.)))
comp.save('deneme.jpg', comp.finish(img, f, bloom=.36))
```

### Kar, kül ve sis

```python
import numpy as np
from motor import W, H, comp
from motor.fx_air import ash, mist, snow
from motor.fx_core import put
from motor.paint import grid, ramp

f = 20
X, Y = grid()
img = ramp(Y / H, [(0, '#33456e'), (.7, '#8fa3c0'), (1, '#dfe6f0')])
img = put(img, mist(f, seed=2, y0=600., col='#dbe4f2', amt=.5))
img = put(img, snow(f, (420, 200, 60, 8), wind=-160., fall=120., seed=5))              # rüzgâr eksi: sola
img = put(img, ash(f, 60, seed=3, wind=(-90., -20.)))
comp.save('deneme.jpg', comp.finish(img, f))
```

### Bulut

```python
from motor import W, H, clouds, comp
from motor.paint import grid, ramp

X, Y = grid()
gok = ramp(Y / 760., [(0, '#3a66a8'), (.8, '#9cc4e0'), (1, '#f3d9b0')])
S = clouds.Sky(H, W, gok, light=(-.6, -.7, .36), seed=4)                                # ışık soldan ve üstten
uzak = ('#e3dfe6', '#b4bed6', '#8fa2c4', '#7f94ba')                                     # ışıklı, orta, gölge, derin gölge
yakin = ('#fff3dc', '#c9cbe0', '#8a93bd', '#5f6a9a')
S.bank(1500, 720, 900, 260, uzak, '#c4d2e2', seed=2, detail=.8, tiers=2)
S.bank(500, 800, 1300, 520, yakin, '#c4d2e2', seed=7)
comp.save('deneme.jpg', comp.finish(S.paint(3), 0))
```

### Şimşek ve patlama

```python
import numpy as np
from motor import W, H, comp
from motor.bolt import storm
from motor.fx_break import debris, smoke_burst
from motor.fx_core import put
from motor.ink import Cel
from motor.paint import rgb

vurus, f = 10, 15                                                                      # olay 10. karede başlar, biz 15. kareye bakıyoruz
img = np.empty((H, W, 3), np.float32)
img[:] = rgb('#1b2442')
img = put(img, storm(f, (1000, -20), (900, 760), 14., seed=2, t0=vurus, life=7))
C = Cel()
smoke_burst(C, f, 900, 800, 120, seed=3, n=9, t0=vurus / 24.)                          # dikkat: fx_break saniye ister
debris(C, f, (900, 800), 24, seed=5, t0=vurus / 24.)
img = put(img, C.layer())
comp.save('deneme.jpg', comp.finish(img, f))
```

### İsim kartı

Şablonda hazır: `kr/ust.py` başındaki `AD` ve `AD_KELIME` satırlarını değiştirmek yeter. Harf boyu ve fırça darbesi genişliğe kendiliğinden uyar. İçinde ne olduğunu görmek için:

```python
import numpy as np
from motor import W, H, comp, sumi
from motor.paint import rgb
from motor.yazitipi import KALIN, maske

u = .9                                                                                 # fırça darbesinin ne kadarı çizildi, 0 ile 1 arası
img = np.empty((H, W, 3), np.float32)
img[:] = rgb('#31405f')
darbe = sumi.Page(seed=7)
darbe.stroke([(300, 640, 40, 1.), (520, 620, 110, 1.), (1000, 610, 120, 1.), (1400, 600, 60, 1.3), (1560, 590, 24, 1.5)], seed=11, dry=.22, split=.7)
boya, islak = darbe.ink(u)
img = sumi.lay(img, boya * .96, islak, None, col='#b3271f', thin='#d9603a')
m = np.clip(sumi.inkify(maske('KAHRAMAN', KALIN, 230, track=6.), amp=.12, seed=3, sig=.7, warp=.6), 0, 1)[..., None]
y, x = 400, 340
h, w = m.shape[:2]
img[y:y + h, x:x + w] = img[y:y + h, x:x + w] * (1 - m) + rgb('#f3ecdd') * m
comp.save('deneme.jpg', comp.finish(img, 0))
```

## 9. Ses

`python filmler/deneme/ses/miks.py` müziği ve efektleri hesaplar, `ses/miks.wav` yazar. Olayların zamanı kelimelerden gelir, ama **komutu siz çalıştırmalısınız**:
metin, `CUTS` ya da çekimdeki bir vuruş değişince ses kendiliğinden yenilenmez.

- Her görünen vuruşun bir sesi olsun, sesi olan her şey de ekranda görünsün. `efekt()` içindeki satırlar çekimlerdeki kelimelerle aynı olmalı.
- Tonlu ve kısa sesler kullanın. Rüzgâr yatağı, hışırtı ve savurma sesi koymayın; telefonda cızırtı gibi duyulur.
- Kendi kaydınız varsa `ses/seslendirme.wav` ya da `.mp3` adıyla koyun, kelime zamanlarını kayıttan çıkarın ([ses-araclari/README.md](../ses-araclari/README.md)), sonra `miks.py` çalıştırın. Müzik konuşurken kısılır.

## 10. Çalışma sırası

Ucuz kontrolden pahalıya doğru gidin. Bir adım iyi görünmeden sonrakine geçmeyin.

1. **Metin ve çizelge.** `zamanla.py`, sonra `kr/zaman.py`. Hiçbir çekim yarım saniyeden kısa olmasın.
2. **Kahraman.** Kontrol sayfası: `python tools/still.py sayfa 0 --film deneme --raw`
3. **Mekân.** Önce boş plaka, sonra kahramanla birlikte.
4. **Her çekimden üç kare.** Başı, vuruşu, sonu: `python tools/still.py k1 2 14 36 --film deneme --sheet`
5. **Tam boy kesit.** Yüz ve el için 1:1 bakın: `python tools/still.py k3 30 --film deneme --crop 700,250`
6. **Hareket şeridi.** Zıplama ve titreme burada görünür: `python tools/still.py k1 --strip 0:44:4 --film deneme --cols 4`
7. **Ses ve hızlı deneme.** `miks.py`, sonra `film.py --onizleme`.
8. **Tam çizim.** `python tools/film.py --film deneme`. Sonraki seferlerde yalnız değişen çekimler çizilir.
9. **Bir çekimi düzeltmek.** `python tools/film.py --film deneme --only k3 --assemble`

Resme bakarken sorulacaklar: Göz ilk nereye gidiyor? Siluet tek başına okunuyor mu? Işık her figürde aynı yönden mi geliyor? Kamera hiç duruyor mu? Yazı yüzü kapatıyor mu? Vuruş kelimeyle aynı karede mi?

## 11. Süreler

Ölçüm: şablondan yapılmış 283 karelik (11,8 saniye) bir film, 12 çekirdekli dizüstü bilgisayar, `--jobs 4`, boş `cache/`. İlk iki satır boş bir bilgisayarda, kalanlar bilgisayarda başka bir çizim de sürerken ölçüldü. Kendi bilgisayarınızda farklı çıkar.

| İş | Süre |
|---|---|
| Hızlı deneme (`--onizleme`) | yaklaşık 1 dakika |
| Filmin tamamı, sesle birleştirilmiş, denemeden sonra | yaklaşık 1,5 dakika |
| Tek kare (`still.py`): gök, deniz, kule (k2, k5) | 1 saniye |
| Tek kare: kahraman yakından (k1, k3) | 1 ile 1,5 saniye |
| Tek kare: el (k4) | 1,6 saniye |
| İlk karenin fazladan süresi (derleme) | 1 ile 3 saniye |
| Bulutlu gök plakası, bir kez | 14 saniye |
| Kule, deniz ya da oda plakası, bir kez | 2 ile 6 saniye |
| Ses (`miks.py`) | yarım dakikadan az |

Bilgisayar doluyken tek kare süresi iki katına çıkabilir. Bir kare tek başına 5 saniyeyi geçiyorsa pahalı işi `setup` içine taşıyın: `repaint`, `fbm` ve `Sky` karede çalışmamalı.
Bir dakikalık filmi bu sürelerden kabaca hesaplayabilirsiniz: 1440 kare, `--jobs 4` ile yaklaşık 7 dakika çizim.

## 12. Tuzaklar

| Belirti | Neden | Çözüm |
|---|---|---|
| Tek satır değişti, bütün film yeniden çiziliyor | Değişen dosyayı bütün çekimler kullanıyor (`kr/zaman.py`, `ses/zaman.json`, `kr/kahraman.py` gibi) | Doğru davranış. Ortak dosyalardaki işi bitirip en son tam çizin, o zamana kadar `--onizleme` kullanın |
| `UYARI: bu ses şablonun sesi` | Yeni filmin sesi daha üretilmedi | `python filmler/deneme/ses/miks.py` |
| Plakanın rengi eski kalıyor | Renk başka bir dosyada duruyor, `cached` onu göremiyor | Rengi `cached(...)` çağrısına parametre olarak verin |
| `cache/` büyüyor | Dosya her değişince yeni adla yeni plaka yazılır | Film bitince `cache/` klasörünü silin, gerekirse yeniden oluşur |
| Film titriyor, tek karede her şey iyi | `frame(f)` önceki kareden değer taşıyor ya da tohumsuz rastgelelik var | Her şeyi `f`'den hesaplayın, `default_rng(sabit)` kullanın |
| Doku her karede kaynıyor | `repaint` ya da `fbm` kare içinde farklı tohumla çalışıyor | Plakayı `setup` içinde bir kez boyayın, karede yalnız kaydırın |
| Çizgiler kareden kareye oynuyor | `C.line` tohumu kareye bağlı | `seed` sabit kalsın. Canlılık isterseniz `f // 2` ile iki karede bir değiştirin |
| Gövdenin altında parlak bir şerit var | `kit.rim` ekran kenarını da kenar sanıyor | `karakter.rim` kullanın |
| Kareler beklenenden yavaş | Bir yerde resim `float64` olmuş (örneğin `np.zeros` tür verilmeden kullanılmış) | `np.zeros(boy, np.float32)`, `L.astype(np.float32)` |
| İlk kare çok yavaş | Hızlandırılan işlevler derleniyor, plakalar boyanıyor | Normal. İkinci çalıştırmada kısalır |
| Bilgisayar donuyor, bellek doluyor | Her işçi süreç kendi belleğini kullanır (bu filmde yaklaşık yarım ile 1 GB) | `--jobs 2` |
| Duman ya da taş parçası hiç görünmüyor | `t0` kare olarak verildi, `fx_break` saniye ister | `t0=kare / 24.` |
| Yazı başka bilgisayarda farklı | Impact ve Ink Free her bilgisayarda yok | Komuttan önce `YAZI=paket` ortam değişkenini verin; yalnız `fonts/` kullanılır |
| Kapanış yazısı kahramanın başlığına biniyor | Yazı üstte ortada durur | `kr/ust.py` içindeki `KAPANIS` yazısına dik çizgi koyun (`'Sırada\|kim doğsun?'` gibi); solda iki satır olur |
| `kelime yok` hatası | Metin değişti, kod eski kelimeyi arıyor | `CUTS`, `kr/ust.py`, çekimlerdeki `at(...)` ve `ses/miks.py` içindeki `S(...)` kelimelerini güncelleyin |

## 13. Zayıf yerler

Bunları filmi verirken söyleyin, saklamayın.

- **Yüz çok yakında sade kalır.** `s` 400'ü geçince ten düz, kırışıklar seyrek görünür. Yakın plan için `s` 330 ile 380 arası iyidir.
- **Kadın yüzü sert kalıyor.** Kafa kabuğu tek ölçüyle kurulu. `yuz_eni` ve `cene` değerlerini düşürmek, `kas_kemigi=0` ve `yas=0` vermek yumuşatır, ama tam çözmez.
- **Baş -.65 ile +.65 dışına dönmez.** Tam yandan görünüş yok; o açıda göz ve burun kayar.
- **Konuşan ağız yok.** İfadeler arası geçiş var, sese uyan dudak hareketi yok. Bu tür filmde anlatıcı konuşur, kahraman konuşmaz.
- **El bir duruş için ayarlandı.** Avuç yukarıda, kahramanın gözünden iyi durur. Başka açılarda parmak uçları yuvarlak ve kalın görünür, `YON` değerini değiştirince mutlaka bakın.
- **Bir şey tutan el yok.** Kandil avucun üstüne konmuş ayrı bir çizimdir. Sap kavrayan parmak için yeni duruş yazmak gerekir.
- **Arkadan duruş basittir.** Adım atmaz, yalnız kolu ve eteği hareket eder.
- **Hazır hayvan ve binici yok.** Bir hayvan 150 ile 270 satır kod demektir; metni yazarken hesaba katın.
- **Mekânlar baştan yazılır.** Motorda hazır mekân ya da kalabalık yok. Bir mekân 80 ile 150 satır kod demektir.
