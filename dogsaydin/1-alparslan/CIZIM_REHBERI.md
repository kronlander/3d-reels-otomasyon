# Çizim rehberi: kâğıt kukla stili

Bu rehber yeni film çizecek yapay zekâ içindir. Baştan sona okuyun, sonra [şablonu](filmler/_sablon/cekimler/cekimler.js) kopyalayın.
Komutlar `1-alparslan/` klasöründe çalışır. Kesme, kamera ve ses sayıları: [STIL_OLCULERI.md](STIL_OLCULERI.md). Her stilde geçerli kurallar: [../KURALLAR.md](../KURALLAR.md).

- [1. Yeni film nasıl kurulur](#1-yeni-film-nasıl-kurulur)
- [2. Stil: on kural](#2-stil-on-kural)
- [3. Hareket ve kamera](#3-hareket-ve-kamera)
- [4. Bir çekimin kalıbı](#4-bir-çekimin-kalıbı)
- [5. Çizim araçları](#5-çizim-araçları)
- [6. Kişiler](#6-kişiler) · [koşan kişi](#koşan-kişi)
- [7. Mekânlar ve eşyalar](#7-mekânlar-ve-eşyalar)
- [8. Yeni kahraman eklemek](#8-yeni-kahraman-eklemek) · **[kadın kahraman örneği: ilk bununla başlayın](#kadın-kahraman-örneği)** · [yüz ayrıntıları](#yüz-ayrıntıları)
- [9. Yeni mekân ve yeni eşya](#9-yeni-mekân-ve-yeni-eşya)
- [10. Çekim tarifleri](#10-çekim-tarifleri)
- [11. Ses](#11-ses)
- [12. Bakmak ve düzeltmek](#12-bakmak-ve-düzeltmek)
- [13. Sık hatalar](#13-sık-hatalar)
- [14. Örnek filmden alınabilecek parçalar](#14-örnek-filmden-alınabilecek-parçalar)

## 1. Yeni film nasıl kurulur

1. `filmler/_sablon/` klasörünü `filmler/benim-filmim/` adıyla kopyalayın. `film.json` içindeki `ad` alanını değiştirin.
2. `metin.txt` dosyasını yazın, sonra zamanları çıkarın: `python ../ses-araclari/zamanla.py filmler/benim-filmim`. Komut her kelimenin numarasını yazar.
3. `plan.js` içinde `SOZ` listesine o numaraları geçirin, sonra çekim listesini kurun.
4. `cekimler/kahraman.js` içinde kahramanı çizin. Önce tek başına bakın: `node render.mjs --film=benim-filmim --sayfa=kahraman --check=0`.
   Kahraman Selçuklu bir erkek değilse en az şunlar gerekir: `KISI` (`ten sac sacHi`, `biyik: 'yok'`, `sakal: 'yok'`, `giy`, `kask`), `KIYAFET` (`renk etek govde`), `BASLIK` (bir fonksiyon, ya da `kask: false`). Kısa saç için `ense: false`. [Kadın kahraman örneğini](#kadın-kahraman-örneği) kopyalayıp değiştirin.
5. `cekimler/cekimler.js` içinde çekimleri yazın. Film uzunsa bölün (`kanca.js`, `cocukluk.js` …) ve adlarını `film.json` içindeki `cekimler` listesine ekleyin.
6. `ses/ses_yap.py` dosyasının en başındaki `BOLUM` bloğuna kendi `SOZ` adlarınızı yazın, `ses/efekt_listesi.txt` dosyasını düzeltin. Sonra sesi yapın: `python filmler/benim-filmim/ses/ses_yap.py`.
7. Karelere bakın, düzeltin, tekrar bakın. Sonra render alın: `node render.mjs --film=benim-filmim`.

Şablonda değişecek yerler `BURASI DEĞİŞİR` diye işaretlidir.

| Dosya | Görevi | Yeni filmde |
|---|---|---|
| `filmler/benim-filmim/` | Filme ait her şey | Yalnız burayı değiştirin |
| [src/kit.js](src/kit.js) | Çizgi, gölge, ışık, kamera, yazı | Dokunmayın |
| [src/kisiler.js](src/kisiler.js) | Yetişkinler, kıyafetler, başlıklar, elde tutulan eşyalar | Dokunmayın |
| [src/cocuk.js](src/cocuk.js) | Çocuk ve beşikteki bebek | Dokunmayın |
| [src/dekor.js](src/dekor.js) | Gökyüzü, bozkır, çadır, at, ordu, taht, sofra | Dokunmayın |
| [src/vurus.js](src/vurus.js) | Kancadaki sarsıntı ve ışık | Dokunmayın |
| [src/sayfalar.js](src/sayfalar.js) | Karakterleri ve mekânları tek karede gösteren sayfalar | Bakmak için |

## 2. Stil: on kural

1. **Düz renk ve tek sert gölge.** Geçişli boya yalnız gökyüzünde ve ışıkta. Gövde, eşya ve kumaş `cel()` ile çizilir.
2. **Kontur sıcak koyu kahverengidir** (`OL`), siyah değildir. Kalınlık `LW`, yakın çekimde biraz artar, uzakta incelir. Bunu `olcek()` ayarlar.
3. **Işık sağ üstten gelir, gölge solda ve alttadır.** Bütün şekillerde aynı.
4. **Kâğıt kukla.** Yetişkin gerçeğe yakın oranlıdır; kol ve bacak parça parça döner. Çocuğun kafası boyunun yarısına yakındır.
5. **Her kare doludur.** En az üç derinlik: uzak, orta, ön. Bir ışık kaynağı, uçuşan toz ya da kıvılcım, köşe karartması.
6. **Özne büyüktür.** Şaka küçüklüğü değilse kadraj yüksekliğinin en az yarısını doldurur.
7. **Her çekimde tek fikir.** İzleyicinin 1–2,6 saniyesi var.
8. **Yan yana iki çekim aynı büyüklükte ve aynı açıda olmaz.** Çok yakın, geniş, orta diye değişir.
9. **Yazı azdır.** Bir çekimde en çok iki parça, ana yazı en az 44 piksel, en az 0,8 saniye ekranda. Yüzün üstüne gelmez. Kart, anlatıcının söylemediği kuru şakayı söyler.
10. **Renk sahneyi anlatır.** Sıcak akşam: kahramanlık. Koyu fırtına: tehlike. Parlak yeşil sabah: "ama şimdilik". Kahramanın iki rengi her çekimde aynıdır ki tanınsın.

## 3. Hareket ve kamera

- **Kamera hiç durmaz ve hiç sıçramaz.** Bir çekimde tek yönlü, yavaş hareket: saniyede %2–4 yaklaşma ya da saniyede 10–28 piksel kayma. Kancada %5'e kadar çıkabilir. İleri geri, ani zoom ve sallanan kamera yok.
- **Sarsıntı kamera değildir.** Kancadaki sert vuruşlar `vurusIsle()` ile bütün karenin üstüne ayrı bir katman olarak gelir, yarım saniyeden kısa sürer ve bir kelimeye bağlıdır. "Ama şimdilik"ten sonra kullanmayın. Bir saniyede üçten fazla güçlü parlama koymayın.
- **Her çekimde bir şey olur:** başlar, anahtar kelimede vurur, yerine oturur. Kimse öylece durmaz.
- **Karakter hiç donmaz.** Nefes ve göz kırpma kitin içinde. Siz bir baş eğimi (`egik`), bir bakış (`bak`), bir kaş (`kas`) ve hareket eden bir kol ekleyin.
- **Yumuşatın:** `eo` hızlı girip yavaşlar, `eio` iki ucu yumuşak, `ei` düşen eşya için, `eback` hafif taşar (yalnız kart, damga ve yere konan eşya).
- **Hazırlık, hareket, oturma.** Kol kalkmadan önce biraz iner; ağır eşya yere oturunca biraz ezilir.
- **Çekimin ilk karesi hemen anlaşılır,** boş sahneden açılmaz. Son kare hâlâ hareket eder.
- **Zamanı kelimeden alın.** `const w = i => kel(i) - (t - lt)`: i. kelimenin bu çekim içindeki saniyesi.

## 4. Bir çekimin kalıbı

Çekim, `cNN(lt, sure, t)` adlı bir fonksiyondur. `lt` kesmeden beri geçen saniye, `sure` çekimin uzunluğu, `t` filmin saniyesi.

```js
function c01(lt, sure, t) {
  const c = camGlide(lt / sure, { x: 940, y: 548, s: 1.0 }, { x: 975, y: 536, s: 1.05 });   // tek yönde yavaş kamera
  const kalk = eback((lt - .2) / .4);                                                        // .2. saniyede başlayan hareket
  cam(c, () => {                                                                             // dünya: uzaktan yakına
    bozkir(c, t, 'aksam', { ufuk: 780, gx: 1300, gy: 380, gr: 150 });
    para(c, .7, () => ordu(-200, 2100, 850, 130, t, { sancak: PAL.kizil }));
    golge(900, 1010, 150);
    kisi({ kim: 'cagri', x: 900, y: 1010, s: .86, t, bak: [.6, -.2], fx: .5, agiz: 'gulus', kolSag: { ...kolHedef(1, lerp(150, 300, kalk), lerp(470, 120, kalk), { ters: true }), el: 'avuc' } });
  });
  specks(1, 24, t, 'dust');                                                                  // uçuşan toz
  finish(t);                                                                                 // köşe karartması + doku
  etiket('ÇAĞRI BEY', 'selam veriyor', 1420, 250, pop(lt, .3));                              // yazı en sonda, temiz kalır
}
```

- Kare 1920×1080 birimdir. Bütün kareyi boyayın; boş yer bırakmayın.
- Her şey `lt`, `t`, `hash(n)` ve `noise1(x)` ile hesaplanır. `Math.random`, `Date`, zamanlayıcı, hazır resim yok. Aynı saniye hep aynı kareyi vermelidir; denemek için `node render.mjs --film=_sablon --ayni=5`.
- `ctx.scale` yerine `olcek(k, fn)` kullanın, yoksa çizgi kalınlığı bozulur. `ctx.setTransform` kullanmayın; ekran uzayına dönmek için `baseT()`.
- Dosyalar aynı sayfada çalışır. Kendi fonksiyonlarınızın başına kısa bir ek koyun (`u_toz` gibi). Kitteki bir adı yeniden tanımlamayın: `at`, `toz`, `pop`, `line`, `hali`, `kel` ve benzerleri doludur.

## 5. Çizim araçları

Hepsi [src/kit.js](src/kit.js) içinde. Yol (path) bir fonksiyondur: `ink` ve `cel` onu istediği kadar çağırır.

### Şekil, dolgu, çizgi

| Fonksiyon | Ne yapar | Seçenekler |
|---|---|---|
| `P_poly(P)` · `P_smooth(P, k)` | Noktalardan köşeli · yumuşak kapalı yol | `k` 0,2 köşeli … 0,6 yuvarlak |
| `P_rr(x, y, w, h, r)` · `P_ell(x, y, rx, ry, a)` | Yuvarlak köşeli kutu · elips | `r` tek sayı ya da dört köşe |
| `P_limb(a, b, r1, r2)` · `P_seg(a, b, w1, w2, r)` | İki nokta arası kapsül (kol) · uçları daha düz parça | |
| `cel(yol, renk, gölge, dx, dy, o)` | Dolgu + sert gölge + kontur. Gölge, şeklin (dx, dy) kaydırılmış hâlinin dışında kalır | `o.lw`, `o.shade()` şeklin içine kırpılmış süs, `o.noStroke` |
| `ink(yol, renk, o)` | Gölgesiz dolgu + kontur | aynı |
| `line(P, w, renk, eğri)` · `taper(P, w, renk, uçlar)` | Çizgi · uçları incelen fırça izi | `eğri: false` düz parça; `uçlar: [.15, .15]` |
| `bez(a, b, c, d, n)` | Dört noktalı eğrinin noktaları | |
| `bant(yol, fn)` | `fn` içindekileri yola kırpar, sonra konturu çizer | |

```js
ctx.fillStyle = '#d9c39a'; ctx.fillRect(0, 0, W, H);
cel(P_smooth([[500, 400], [760, 340], [900, 520], [820, 760], [520, 740]], .45), PAL.turkuaz, PAL.turkuazSh, 34, 0, {
  shade: () => { for (let i = 0; i < 5; i++) line([[540 + i * 70, 420], [560 + i * 60, 720]], 4, rgba(OL, .35)); } });
cel(P_limb([1100, 420], [1360, 700], 60, 44), PAL.ten, PAL.tenSh, 18, 0); ink(P_ell(1420, 760, 60, 60), PAL.altin);
taper(bez([420, 900], [800, 820], [1200, 980], [1560, 880]), 26, PAL.kizil);
```

### Renk ve sayı

| Fonksiyon | Ne yapar |
|---|---|
| `PAL` | Hazır renkler: `kizil turkuaz altin celik deri kurk mor lacivert yesil hardal keten ahsap kece ten tenA` ve gölgeleri (`…Sh`), açıkları (`…Hi`) |
| `mixc('#a', '#b', k)` · `rgba('#a', a)` | İki rengi karıştırır · saydam renk. Renkler altı haneli `#rrggbb` olmalı |
| `clamp lerp ss(a, b, x)` | Sınırla · ara değer · a ile b arasında 0'dan 1'e yumuşak geçiş |
| `eo eio ei eback` | Yumuşatma eğrileri, giriş ve çıkış 0…1 |
| `hash(n)` · `noise1(x)` | Sabit "rastgele" sayı 0…1 · yumuşak dalgalanma −1…1 |
| `kAt(A, B, f)` · `rot2(p, o, a)` · `TAU` · `D2R` | İki nokta arası · noktayı döndürme · tam tur · derece → radyan |

### Kamera ve katman

| Fonksiyon | Ne yapar | Dikkat |
|---|---|---|
| `camGlide(k, A, B)` | A'dan B'ye kayan kamera, `k` = `lt / sure` | A ve B: `{ x, y, s, r }`. Yalnız A'da yazılı alanlar hareket eder; `r` (eğim) isterseniz A'da da yazın |
| `camMove(t, t0, t1, A, B)` | İki saniye arasında yumuşak kamera | |
| `cam(c, fn)` | `fn` içindekileri kameradan çizer | |
| `para(c, d, fn)` | Derinlik kayması. `d` 1 özneyle aynı, .3 çok uzak | yalnız `cam()` içinde |
| `olcek(k, fn)` | Ölçekler, çizgi kalınlığını korur | |
| `bulanik(px, fn)` | `fn` içindekileri bulanık çizer | karede en çok bir kez; içine `cam()` koyun |
| `siluet(renk, fn, a)` | `fn` içindekilerin tek renk gölgesini çizer, `a` saydamlık | karanlıktan geliş için: önce renklisini çizin, üstüne `a` değeri azalan gölgeyi |
| `layer(ad)` · `withCtx(g, fn)` | Ayrı katman · orada çizmek | tek parça duman, maske |
| `finish(t, { vig, grain })` | Köşe karartması + kâğıt dokusu | her çekimin sonunda, yazıdan önce |

### Işık, hava, vuruş

| Fonksiyon | Ne yapar | Seçenekler |
|---|---|---|
| `glow(x, y, r, renk, a)` | Yumuşak ışık | |
| `huzme(x, y, r, n, renk, a, t, açı, yay)` | Işık demetleri | |
| `pools(seed, n, [x, y, w, h], renk, a, [r1, r2])` | Duvarda soluk ışık daireleri | |
| `golge(x, y, rx, a)` | Yerdeki gölge | ayakta duran her şeyin altına |
| `specks(seed, n, t, tür, o)` | Uçuşan parçacık: `'dust' 'ember' 'snow' 'ash'` | `speed size wind box`, tozda `col` |
| `flame(x, y, h, t, seed, o)` · `flames(x0, x1, y, h, t, seed, o)` | Tek alev · alev sırası | `cols` üç renk; `flames` için `wind ks step glow: false` |
| `cloudBand(y, t, renk, arka, o)` · `mountain(x, y, w, h, renk, ışık, o)` · `column(x, y, w, h, o)` | Bulut bandı · dağ · taş sütun | `o.lean o.snow` dağ; `o.broken` sütun |
| `patla(x, y, r, k)` · `spark(x, y, r, k)` · `parilti(x, y, r, k)` | Sarı patlama · küçük yıldız · çelik parlaması | `k` 0…1 ömrü |
| `toz(x, y, r, k, o)` · `hizCizgi(x, y, boy, h, n, yön)` | Yerden kalkan toz · hız çizgileri | `o.n o.col` |
| `vurHalka(x, y, r, u, o)` | Vuruş halkası, `u` vuruştan beri geçen saniye | `d yas w n col` |
| `vgrad(y0, y1, [[0, renk], [1, renk]])` | Dikey renk geçişi, `ctx.fillStyle` için | gökyüzü, ışık |
| `vurusIsle(t, liste)` | Ekran sarsıntısı ve ışık ([src/vurus.js](src/vurus.js)) | `herKare(t)` içinden çağrılır |

```js
const c = camGlide(lt / sure, { x: 940, y: 540, s: 1.02, r: 0 }, { x: 980, y: 540, s: 1.06, r: .01 });
bulanik(8, () => cam(c, () => bozkir(c, t, 'gece', { cadir: 5, gx: 1500 })));          // arka plan bulanık
cam(c, () => { huzme(1500, 250, 1400, 10, '#cfd8ff', .10, t); mangal(520, 980, 1.2, t); golge(1100, 1040, 190);
  const adam = () => kisi({ kim: 'asker', x: 1100, y: 1040, s: .95, t }); adam(); siluet('#0b1024', adam, 1 - ss(.2, 1.4, lt)); });   // altta renklisi, üstünde açılan gölge
specks(3, 30, t, 'ember'); vurHalka(1100, 1030, 420, lt - .3, { yas: .3 }); finish(t, { vig: .5 });
```

Kancanın vuruş listesi filmin çekim dosyasında durur. Her an bir kelimeye bağlıdır:

```js film
const VURUS_ORNEK = [[0, 0, .62, .26, '#ffe9c4'], [kel(2) + .06, 36, .36, .42, '#ffe6bd']];   // [an, sarsıntı px, ışık 0…1, süre sn, ışık rengi]
function herKare(t) { if (t < 15) vurusIsle(t, VURUS_ORNEK); }                                 // main.js bunu her kareden sonra çağırır
```

### Yazı

| Fonksiyon | Ne yapar | Seçenekler |
|---|---|---|
| `cakAd(ad, alt, x, y, u, o)` | Kahramanın adı uzaktan gelir, `u` = 0 anında çakılır | `size en` (en fazla genişlik) `fill rest halka` |
| `etiket(ad, alt, x, y, k, o)` | Beyaz isim kartı + küçük not | `size rest col ink a` |
| `yazi(s, x, y, k, o)` | Koyu kenarlı serbest yazı | `size fill alt rest` |
| `balon([satırlar], x, y, kuyrukX, kuyrukY, k, o)` | Konuşma balonu | `size col` |
| `stamp(s, x, y, k, o)` | Kırmızı damga | `size ang col` |
| `arrow([a, b, c, d], k, o)` · `xMark(x, y, r, k)` | Elle çizilmiş ok · kırmızı çarpı | `w col` |
| `nameCard(ad, alt, x, y, k)` · `paperCard(x, y, w, h)` | Kartsız isim · boş kâğıt pano | |
| `txt(s, x, y, o)` | Düz yazı | `font fill stroke sw align shadow spacing` |

`k` giriş değeridir: `pop(lt, 0.3)` 0,3. saniyede başlar. Çıkış için `{ a: cik(lt, 1.6) }`.
Yazı tipleri: `Slab` (başlık), `Round` (kart), `Ital` (ara not), `Hand` (el yazısı), `Inter`. Türkçe harfler hepsinde var.

```js
ctx.fillStyle = '#7c9bb0'; ctx.fillRect(0, 0, W, H);
cakAd('GEZGİN', 'yani sen', 480, 260, lt - .3, { size: 170, en: 760 });
etiket('PUSULA', 'çalışmıyor', 1500, 230, pop(lt, .2), { size: 58 });
yazi('+1 YIL', 420, 640, pop(lt, .1), { size: 90, fill: '#ffd45e', alt: '(uzun bir yıl)' });
balon(['Nereye', 'gidiyoruz?'], 1080, 560, 940, 800, pop(lt, .1), { size: 60 });
stamp('KAYIP', 1540, 620, pop(lt, .4, .4), { size: 90 }); arrow([[1290, 300], [1180, 270], [1080, 330], [1070, 440]], pop(lt, .2, .5)); xMark(1500, 860, 60, pop(lt, .3, .4));
```

### Zaman

| Fonksiyon | Ne yapar |
|---|---|
| `kel(i)` · `kelSon(i)` | i. kelimenin başladığı · bittiği saniye (film saniyesi) |
| `pop(lt, t0, süre)` · `cik(lt, t1, süre)` | Giriş 0 → 1 · çıkış 1 → 0 |
| `kirp(t, tohum)` · `nefes(t, tohum)` | Göz kırpma · bekleme salınımı |

## 6. Kişiler

Hepsine tek karede bakın: `node render.mjs --sayfa=kisiler --check=0`. Pozlar: `--sayfa=poz`, çocuk ve bebek: `--sayfa=cocuk`, oturuş: `--sayfa=otur`.

### Yetişkin: `kisi({ … })`

Taban (x, y) noktasındadır, `s: 1` 1000 piksel boydur. **Gövde uzayı:** tepe y = 0, omuz 262, kemer 468, taban 1000; x = 0 orta çizgi.

| Seçenek | Değer |
|---|---|
| `kim` | `alp cagri tugrul nizam romen yusuf asker celimsiz bizans` ya da kendi kahramanınız. İlk altısı gerçek kişilerdir; yeni filmde onların yerine kendi kahramanınızı çizin, `asker` ve `bizans` figüran olarak kullanılabilir |
| `giy` | `zirh` lamel zırh + pelerin · `zirh2` asker · `bizans` pul zırh · `kaftan` · `cubbe` uzun açık cübbe · `imparator` · `gomlek` kısa yırtık gömlek · `beyaz` |
| `kask` | `selcuk` sorguçlu miğfer · `migfer` · `bizans` · `bork` kürklü · `akbork` · `kulah` sivri · `sarik` · `takke` · `tac` · `dagin` dağınık saç · `false` açık baş |
| `renk` | Kumaş `[açık, gölge]` (`kaftan cubbe gomlek zirh2 bizans` için) |
| `kolSol`, `kolSag` | `{ ab, bend, el, esya, esyaAci }`. İzleyicinin solu ve sağı. `ab` omuz açısı: 0 aşağı, π/2 yana, π yukarı. `el`: `yumruk avuc isaret yok` |
| `kas` · `bak` · `fx` | Kaş −1 üzgün … 1 kızgın · bakış `[x, y]` −1…1 · yüzün yana dönüşü −1…1 |
| `agiz` · `ac` · `kirp` · `saskin` · `ter` | `duz gulus acik uzgun sirit` · ağız açıklığı 0…1 · göz kapağı 0…1 · iri göz · ter damlası |
| `egik` · `don` | Baş eğimi · bütün gövdenin eğimi (radyan) |
| `yuru` | Adım açısı (radyan). Yürürken `t * 7`, koşarken `t * 13` |
| `otur` | `'taht'` · `'bagdas'` · `'at'` |
| `yon: -1` · `faz` · `onde: 'sol'` | Aynala · aynı kişiler aynı anda nefes almasın diye sayı · sol kol üstte |
| `pelerin` | Rüzgâr 0…1. `zirh` dışında yalnız yazınca çıkar |
| `bagli` · `iz` | Gövdede ip · yüzde eski iz |
| `arka` · `on({ AL, AR })` | Gövdenin arkasına ve en öne, gövde uzayında çizen fonksiyon |

**El bir yere uzanacaksa açı hesaplamayın:** `...kolHedef(sg, x, y, { ters })` eli gövde uzayında (x, y) noktasına götürür. `sg` 1 izleyicinin sağı, −1 solu. Kol yüzün önünden geçiyorsa `ters: true` dirseği dışarı kırar.
**Eşya hep aynı yöne baksın isterseniz** `esyaAci` verin: 0 aşağı, `-Math.PI / 2` sağa, `Math.PI` yukarı. Yoksa eşya ön kolun uzantısıdır.

Eldeki eşyalar: `hancerEl()` · `kilicEl(boy)` · `mizrakEl(boy)` · `yayEl(gerilme, okVar)`. Yay çekme pozu: `...yayPoz(k, eğim)` (sağa nişan alır).

```js
ctx.fillStyle = '#cfe0e6'; ctx.fillRect(0, 0, W, H); golge(420, 1010, 130); golge(980, 1010, 130); golge(1530, 1010, 130);
kisi({ kim: 'asker', x: 420, y: 1010, s: .86, t, kolSag: { ...kolHedef(1, 190, 400), esya: mizrakEl(820), esyaAci: Math.PI }, kolSol: kolHedef(-1, -150, 470), bak: [.5, 0] });
kisi({ kim: 'bizans', giy: 'kaftan', renk: ['#3d6b4c', '#294b34'], kask: 'bork', x: 980, y: 1010, s: .86, t, yuru: t * 7, agiz: 'gulus', kolSag: { ...kolHedef(1, 300, 110, { ters: true }), el: 'avuc' } });
kisi({ kim: 'asker', giy: 'gomlek', renk: ['#7d6a52', '#5b4b39'], kask: false, x: 1530, y: 1010, s: .86, t, saskin: true, kas: -.8, agiz: 'acik', ter: true, egik: .08 });
```

### Çocuk, bebek, at

| Fonksiyon | Yer ve boy | Seçenekler |
|---|---|---|
| `cocuk({ x, y, s, t, … })` | Taban (x, y), `s: 1` 620 piksel. Omuz y = 338 | `yuz: mutlu duz kizgin uzgun saskin kis uyku` · `giy: kaftan zirh` · `kask: bork migfer` ya da kendi başlığınız · `kaskY` · `renk ten sac [açık, gölge]` · `orgu: false` · `pelerin` · `yuru` · `kolSol/kolSag: { ab, uz, esya }` · `onKol: true` kollar başın önünde |
| `bebek({ x, y, s, t, … })` | Beşiğin tabanı (x, y), `s: 1` 420 piksel en | `yuz bak kask kaskY ten kundak` · `percem: false` · `besik: { renk: [açık, gölge], sus }` · `on()` beşik uzayında el ya da oyuncak |
| `at({ x, y, s, t, … })` | Toynak (x, y), sağa bakar, `s: 1` 900 piksel boy | `faz` koşu (`t * 15` dörtnal, `t * 7` yürüyüş, `null` durur) · `renk yele ortu ortuSh kosum` · `basEg` baş eğimi · `yon: -1` · `binici: () => kisi({ x: 0, y: 0, s: .8, otur: 'at', … })` · `bacak cizme` binicinin renkleri |

```js
const c = { x: 960, y: 540, s: 1.02 };
cam(c, () => {
  bozkir(c, t, 'safak', { cadir: 4 }); golge(560, 1000, 380); golge(1180, 1000, 110); golge(1620, 1000, 160);
  at({ x: 560, y: 1000, s: .7, t, faz: t * 7, renk: ['#4b3a34', '#33261f'], ortu: PAL.hardal, ortuSh: PAL.hardalSh, bacak: [PAL.yesil, PAL.yesilSh], binici: () => kisi({ kim: 'asker', giy: 'kaftan', renk: [PAL.yesil, PAL.yesilSh], kask: 'takke', x: 0, y: 0, s: .8, t, otur: 'at', kolSag: kolHedef(1, 180, 420) }) });
  cocuk({ x: 1180, y: 1000, s: .8, t, yuz: 'mutlu', renk: [PAL.lacivert, PAL.lacivertSh], orgu: false, kolSag: { ab: 2.2 } });
  bebek({ x: 1620, y: 985, s: .75, t, yuz: 'kis', kundak: ['#cfe3ea', '#a5c0c9'],
    besik: { renk: ['#c98d54', '#96612f'], sus: () => { for (let i = -2; i <= 2; i++) ink(P_ell(i * 66, -30, 13, 13), '#f3e3bd', { lw: 3 }); line([[-190, -62], [190, -62]], 5, '#8c3b2f', false); } } });
}); finish(t);
```

**Beşik:** `sus` bir fonksiyonsa hazır bordürün yerine o çizilir, ön yüzün içine kırpılır (x −206…206, y −84…34). `sus: false` düz beşik. `besik` yazmazsanız Selçuklu yıldızlı bordür gelir; başka bir dönem ya da ülke için mutlaka verin. Yüzden taşan direk ya da örtü için `on()` kullanın.

### Koşan kişi

Kitin `yuru` seçeneği dizsiz, düz bacaklarla yürütür. Yürüyüşte yeter, **koşuda tahta gibi durur.** Kameraya doğru, önden koşu da bu stilde zayıf kalıyor.
Koşuyu yandan gösterin: gövde öne eğik, dirsekler bükük, dizli iki bacak. Aşağıdaki `b_kosan()` bunu yapar; kitin bacaklarını `otur: 'at'` ile kapatır, kendi bacaklarını `arka` içinde çizer.

```js film
// koşan gövde: p adım açısı. Eğim, kol salınımı ve bakış tek yerde
const b_kosu = p => { const k = Math.sin(p); return { don: .19 + .02 * k, fx: .8, bak: [.9, 0], kas: .7, onde: 'sol', kolSol: { ab: .48 - .63 * k, bend: -1.45 - .25 * k }, kolSag: { ab: .40 - .55 * k, bend: 1.45 - .25 * k } }; };
// sağa koşan kişi, (x, y) yere bastığı nokta. o.pantolon, o.cizme: [açık, gölge]
function b_kosan(o) {
  const p = o.t * 14 + (o.faz || 0), G = b_kosu(p), s = o.s, [pr, ps] = o.pantolon || ['#4b3a30', '#352820'], [cr, cs] = o.cizme || [PAL.deri, PAL.deriSh];
  const bacak = q => { const u = .22 + .78 * Math.sin(q), v = u - .22 - 1.45 * Math.pow(Math.max(0, Math.cos(q - .25)), 1.3), D = [Math.sin(u) * 236, Math.cos(u) * 236]; return { D, A: [D[0] + Math.sin(v) * 232, D[1] + Math.cos(v) * 232], v }; };   // D diz, A bilek
  const L = [bacak(p), bacak(p + Math.PI)], alt = Math.max(L[0].A[1], L[1].A[1]), hop = 26 * Math.cos(p + .5) ** 2;                                  // alt: yere en yakın ayak, hop: havada kalış
  golge(o.x + 10, o.y + 4, (156 - hop) * s, .32);
  kisi({ ...G, ...o, otur: 'at', y: o.y - (alt + 32 + hop) * s, arka: () => { ctx.save(); ctx.translate(0, 478); ctx.rotate(-G.don);
    L.forEach((b, i) => { const x = i ? 14 : -14, r = c => i ? c : mixc(c, '#000000', .28), [dx, dy] = b.D, [ax, ay] = b.A;                          // önce uzaktaki (koyu) bacak
      ctx.save(); ctx.translate(x + ax, ay); ctx.rotate(-b.v * .75 - .05); cel(P_smooth([[-38, -110], [38, -110], [38, -10], [84, 26], [86, 52], [-38, 52], [-42, 0]], .3), r(cr), r(cs), 12, 0); ctx.restore();   // çizme
      cel(P_limb([x + dx, dy], [x + ax, ay - 40], 42, 35), r(pr), r(ps), 10, 0); cel(P_limb([x, 0], [x + dx, dy], 56, 43), r(pr), r(ps), 12, 0); });  // baldır, uyluk
    ctx.restore(); } });
}
function c01(lt, sure, t) {
  const c = camGlide(lt / sure, { x: 930, y: 548, s: 1.0 }, { x: 980, y: 540, s: 1.04 });
  cam(c, () => {
    bozkir(c, t, 'aksam', { ufuk: 760, gx: 1400, gy: 380, gr: 150 });
    for (let i = 0; i < 16; i++) { const h = k => hash(i * 5.1 + k), y = 800 + 240 * h(1), x = 2300 - ((h(2) * 2800 + t * 1300) % 2800); line([[x, y], [x + 90 + 160 * h(3), y]], 4, rgba('#ffd9a0', .4), false); }   // yer geriye akar
    b_kosan({ kim: 'bizans', giy: 'kaftan', renk: [PAL.lacivert, PAL.lacivertSh], kask: 'takke', x: 560, y: 990, s: .66, t, faz: 2 });
    ctx.fillStyle = '#e6bd92'; ctx.beginPath(); for (let i = 0; i < 12; i++) { const k = (t * 1.7 + i / 12) % 1, r = 46 * Math.sin(Math.PI * k) * (.6 + .5 * hash(i)), x = 1050 - 380 * k, y = 1012 - 70 * k * hash(i + 9); ctx.moveTo(x + r, y); ctx.arc(x, y, r, 0, TAU); } ctx.fill();   // ayak tozu: tek yol, tek parça bulut
    b_kosan({ kim: 'asker', x: 1130, y: 1020, s: .84, t, agiz: 'acik', ac: .4 });
  });
  specks(4, 30, t, 'dust', { wind: -500 }); finish(t);
}
```

**Uzun etek** bu bacakları gizleyemez. O zaman kişiyi belden kesin: aynı `b_kosu()` hareketi, `y` kadrajın altında, dikey sekme. Kalabalık için uzakta düz siluet yeter.

```js
const c = camGlide(lt / sure, { x: 940, y: 540, s: 1.0 }, { x: 975, y: 536, s: 1.04 }), p = t * 14;
bulanik(7, () => cam(c, () => bozkir(c, t, 'firtina', { ufuk: 700, gunessiz: true })));
cam(c, () => kisi({ kim: 'bizans', giy: 'cubbe', renk: [PAL.mor, PAL.morSh], kask: 'sarik', x: 900, y: 1640 - 34 * Math.abs(Math.cos(p)), s: 1.4, t, ...b_kosu(p), ac: .35 }));
specks(5, 40, t, 'dust', { wind: -800, size: 6 }); finish(t);
```

## 7. Mekânlar ve eşyalar

Mekânlar `cam(c, …)` içinde çağrılır ve kamerayı (`c`) ister; derinlik kaymasını kendileri yapar. Saatler: `gunduz aksam gece safak firtina`.

| Fonksiyon | Ne çizer | Seçenekler |
|---|---|---|
| `bozkir(c, t, saat, o)` | Gökyüzü, dağlar, ova, ot | `ufuk` zemin çizgisi · `cadir` uzaktaki oba sayısı · `gx gy gr` güneş · `gunessiz` · `bulut: false` · `daglar: [[x, en, boy, eğim]]` · `karli: false` · `seed` |
| `gok(c, t, saat, o)` | Yalnız gökyüzü. Kendi şehrinizi, denizinizi önüne çizin | `gx gy gr gunessiz bulut seed` |
| `yurt(x, y, s, t, seed, o)` | Keçe çadır, bacasında duman | `saat` · `duman: false` |
| `cadirIci(c, t, o)` | Çadırın içi: kafes, bordür, halı, kapı | `isik: 'gece'` · `saat` kapıdan görünen · `aciklik: null` · `zemin` · `hali: null` |
| `ordu(x0, x1, y, h, t, o)` | Kalabalık silueti | `col` · `sancak` renk · `sancakAra` · `mizrak` 0…1 (küçük = çok mızrak) · `kalkan` renk · `sivri: false` düz baş · `seed` |
| `hali(x, y, w, h)` · `mangal(x, y, s, t)` · `taht(x, y, s)` · `sofra(x, y, s, t)` | Halı · ateş · taht · yer sofrası | |
| `sancak(x, y, w, t, o)` · `mizrak(x, y, h, o)` · `okCiz(x, y, L, açı, o)` · `yayOk(x, y, r)` | Bayrak · yere dikili mızrak · ok · yay-ok işareti | `col sh yon faz desen: false`; `o.sancak` mızrağa bayrak eni; `o.tuy o.tuySh` |
| `bordur(x0, x1, y, h, o)` | Sekiz kollu yıldızlı süs bandı | `col mot ic` |
| `sadak(x, y, s, t, L)` | "Bunu aklında tut" sadağı: her söz bir ok | `L: [{ ad, k, cizik, alt, altK }]` |

```js
const c = camGlide(lt / sure, { x: 930, y: 540, s: 1.02 }, { x: 980, y: 540, s: 1.06 });
cam(c, () => { cadirIci(c, t, { isik: 'gece', saat: 'gece', zemin: 780 }); taht(420, 900, .8); mangal(1200, 940, 1, t); sofra(1560, 1010, .7, t);
  sadak(900, 420, .7, t, [{ ad: 'SÖZÜNÜ TUT', k: pop(lt, .1, .5), cizik: ss(.8, 1.1, lt), alt: 'tutamadı', altK: ss(1.1, 1.3, lt) }]); });
specks(2, 20, t, 'ember'); finish(t);
```

Kitteki süslerin çoğu Selçuklu'dur (sekiz kollu yıldız, yay-ok işareti, keçe çadır). Kahramanınız başka bir yerden ya da çağdansa bu süsleri taşımayın; bölüm 9'daki gibi kendi deseninizi çizin.

## 8. Yeni kahraman eklemek

Üç liste film klasöründen büyütülür: `KISI` (yüz ve saç), `KIYAFET` (gövde), `BASLIK` (şapka). Tam örnek şablondadır: [kahraman.js](filmler/_sablon/cekimler/kahraman.js).

| Liste | Alanlar |
|---|---|
| `KISI.ad` | `ten sac sacHi` · `biyik: uzun dolgun ince tuy yok` · `sakal: kisa dolgun uzun sivri pis yok` · `orgu` · `giy` · `kask` · `renk` · `gen` omuz genişliği · `boy` · `bas` · `kasKal` kaş kalınlığı · `ense: false` boynun arkasında saç yok (kısa saçlı erkek, asker, şapkalı kişi) · `arkaSac(K)` gövdenin arkasında kalan uzun saç (baş uzayı) · `yuz(K)` kirpik, dudak, kırışık, yara, çil |
| `KIYAFET.ad` | `renk` · `etek` eteğin bittiği y · `etekEn` · `pantolon` · `cizme` · `pelerinRenk` · `kolAgzi` · `govde(K)` · `arka(K)` sırttakiler · `on(K)` baştan sonra, kollardan önce (atkı, kolye) · `kol(K)` her kol için (manşet) |
| `BASLIK.ad` | `K => { … }`. Baş uzayı: tepe y = 0, kaş y ≈ 65, çene y ≈ 190, yarı genişlik ≈ 76. `K.f` ile kaydırın ki yüz dönünce şapka da dönsün |

`govde(K)` içinde önce `K.kat(açık, gölge)` çağırın, düz elbiseyi o çizer. `K.ete` etek yolu, `K.tors` göğüs yolu, `K.hem` eteğin ucu, `K.g(v)` genişliğe göre x, `K.sal` salınım.
`kol(K)` içinde `K.E` dirsek, `K.B` bilek, `K.k` kalınlık.

### Yüz ayrıntıları

`KISI.ad` içindeki `yuz(K)`, yüz çizildikten sonra, başlıktan önce çağrılır. Baş uzayında çizer (tepe y = 0, çene y ≈ 190). Noktalar yüzün dönüşünü (`fx`) zaten içerir; siz ayrıca eklemeyin.

| `K` alanı | Ne |
|---|---|
| `goz` | İki göz merkezi: `[[x, y], [x, y]]`, önce izleyicinin solu. Göz 34 geniş, 16 yüksek |
| `kirp` | Göz kapağı şu an: 0 açık, 1 kapalı. Kirpiği bununla indirin |
| `agiz` | Ağız merkezi `[x, y]` |
| `agizCizgi` | Kapalı ağzın üç noktası: sol köşe, orta, sağ köşe. Ağız açıkken ve `sirit`te `null` |
| `agizAc` | Açık ağzın yarı yüksekliği, kapalıyken 0. Açık ağız: merkezi `[x, y + agizAc * .35]`, yarı genişliği 17 olan elips |
| `f` · `fx` | Başlığın · yüzün yana kayması. Alın ve yanaktaki çizgilere `fx` ekleyin |
| `t bak kas P C o` | Saniye · bakış · kaş · `KISI` kaydı · ten renkleri (`C.sk`, `C.sh`) · `kisi()` seçenekleri |

Yaşlı yüz için kısa bir örnek:

```js film
KISI.nine = { ten: ['#dcaf8a', '#b58260'], sac: '#d8d2c8', sacHi: '#f2eee6', biyik: 'yok', sakal: 'yok', kasKal: 6, giy: 'cubbe', renk: ['#6d5a45', '#4c3d2e'], kask: 'takke', gen: .84, boy: .88,
  yuz({ goz, agiz, fx }) { const c = rgba('#6b3f28', .6);
    goz.forEach(([x, y], i) => { const sg = i ? 1 : -1; line([[x - 14, y + 17], [x, y + 22], [x + 14, y + 17]], 2.4, c); for (const d of [-7, 0, 7]) line([[x + sg * 21, y + d * .5], [x + sg * 31, y + d * 1.4]], 2, c, false); line([[agiz[0] + sg * 17, 124], [agiz[0] + sg * 29, 142], [agiz[0] + sg * 26, 160]], 2.6, c); });   // göz altı, göz kenarı, yanak
    for (const y of [54, 62]) line([[fx - 24, y + 2], [fx, y - 1], [fx + 24, y + 2]], 2.2, c); } };   // alın
SAYFA.nine = t => { ctx.fillStyle = '#d9c39a'; ctx.fillRect(0, 0, W, H); golge(380, 1010, 130); kisi({ kim: 'nine', x: 380, y: 1010, s: 1, t, agiz: 'gulus', kas: -.2 }); kisi({ kim: 'nine', x: 1300, y: 2500, s: 2.7, t, kas: -.2, bak: [-.4, 0], fx: -.4 }); };
```

### Kadın kahraman örneği

Kitte hazır kadın karakter yok, böyle kurulur. Başka bir dönemin erkeği için de iyi bir başlangıçtır: `arkaSac` ve `yuz` satırlarını silin, `ense: false` ekleyin.

```js film
KISI.sifaci = { ten: ['#dba47a', '#b57b52'], sac: '#5a3524', sacHi: '#84543a', biyik: 'yok', sakal: 'yok', kasKal: 7, giy: 'sifaci', kask: 'yazma', gen: .90,
  arkaSac({ P, t }) { const s = Math.sin(t * 1.7) * 5; cel(P_smooth([[-80, 60], [80, 60], [120, 200], [150 + s, 330], [128 + s, 430], [0, 440], [-128 + s, 430], [-150 + s, 330], [-120, 200]], .45), P.sac, sacSh(P), 18, 0); },
  yuz({ goz, kirp, agiz, agizAc, agizCizgi }) {
    const a = 1 - kirp; goz.forEach(([x, y], i) => { const sg = i ? 1 : -1; if (kirp > .7) line([[x - 17, y], [x, y + 4], [x + 17, y]], 3.6, OL); for (const [d, y0, u, y1] of [[13, -5, 23, -12], [16, -1, 26, -6]]) line([[x + sg * d, y + y0 * a], [x + sg * (u - 4 * kirp), y + y1 * a + 6 * kirp]], 3.2, OL, false); });   // kirpik: göz kapanınca iner
    if (agizCizgi) { const [A, M, B] = agizCizgi; ink(P_smooth([A, [M[0] - 6, M[1] - 7], [M[0], M[1] - 4.5], [M[0] + 6, M[1] - 7], B, [M[0] + 9, M[1] + 5.5], [M[0], M[1] + 7.5], [M[0] - 9, M[1] + 5.5]], .5), '#b9504a', { noStroke: true }); line(agizCizgi, 2.6, '#6d231f'); }   // dudak
    else if (agizAc) { ctx.strokeStyle = '#b9504a'; ctx.lineWidth = 4.5; ctx.beginPath(); ctx.ellipse(agiz[0], agiz[1] + agizAc * .35, 18, agizAc + 1.5, 0, 0, TAU); ctx.stroke(); }   // konuşurken
  } };
KIYAFET.sifaci = { renk: ['#7a4a86', '#55305f'], etek: 960, etekEn: 176, cizme: ['#8d5c3b', '#66402a'],
  govde({ g, r, hem, ete, kat }) {
    kat(r[0], r[1]);                                                                                             // düz elbise
    bant(ete, () => { ctx.fillStyle = '#e8c25a'; ctx.fillRect(-300, hem - 54, 600, 14); ctx.fillRect(-300, hem - 30, 600, 8); });   // etek şeridi
    cel(P_smooth([[g(-60), 470], [g(60), 470], [g(82), 860], [g(-82), 860]], .15), '#f0e3c8', '#cdb996', 16, 0);   // önlük
    cel(P_rr(g(-100), 440, g(200), 40, 12), '#d9853b', '#a65d22', 0, 7);                                         // kuşak
  },
  kol({ E, B, k }) { cel(P_seg(kAt(E, B, .82), kAt(E, B, 1), 84 * k, 92 * k, 6), '#e8c25a', '#b98f2c', 8, 0); } };   // kol ucu
BASLIK.yazma = ({ f }) => {
  cel(P_smooth([[-80 + f, 74], [-76 + f, 6], [-40 + f, -34], [40 + f, -34], [76 + f, 6], [80 + f, 74], [58 + f, 40], [f, 26], [-58 + f, 40]], .45), '#f3ecdf', '#cfc4b2', 16, 0);
  for (let i = -3; i <= 3; i++) ink(P_ell(i * 21 + f, 34 + Math.abs(i) * 3.4, 6, 6), i % 2 ? '#e0a53a' : '#c23b2e', { lw: 2.4 });   // boncuklar
};
SAYFA.sifaci = t => { ctx.fillStyle = '#d9c39a'; ctx.fillRect(0, 0, W, H); golge(420, 1020, 130); kisi({ kim: 'sifaci', x: 420, y: 1020, s: .92, t, agiz: 'gulus', kas: 0 }); kisi({ kim: 'sifaci', x: 1330, y: 2050, s: 1.9, t, faz: 2, kas: .1, agiz: 'gulus', bak: [.4, .1], kolSag: { ...kolHedef(1, 90, 330), el: 'avuc' } }); };
```

**Kahramanı tanıtan üç şey seçin:** bir başlık, bir renk çifti, bir eşya. Siyah siluet olarak da tanınmalı. Şablonda bunlar kürklü börk, turuncu atkı ve mühürlü mektup.
**Bebeklik sahnesi bunlardan birini kullanır:** koca börk bebeğin kafasına düşer.

## 9. Yeni mekân ve yeni eşya

Mekân, `cam()` içinde uzaktan yakına çizilen bir fonksiyondur. Önce `gok()`, sonra her derinlik için `para(c, d, …)`, en son zemin. Örnek, kıyıda bir liman:

```js film
function b_liman(c, t, saat = 'aksam') {
  const G = GOK[saat]; gok(c, t, saat, { gx: 1380, gy: 330, gr: 120 });
  para(c, .3, () => { ctx.fillStyle = G.dag2; for (let i = 0; i < 16; i++) { const h = k => hash(i * 5 + k), x = -200 + i * 150, b = 90 + 170 * h(1); ctx.fillRect(x, 640 - b, 130, b); poly([[x - 12, 640 - b], [x + 65, 580 - b], [x + 142, 640 - b]]); ctx.fill(); } });   // uzak evler: düz renk
  para(c, .6, () => { ctx.fillStyle = vgrad(620, 1080, [[0, '#5b4a7e'], [1, '#2c2b52']]); ctx.fillRect(-500, 620, W + 1000, 700);                                       // deniz
    for (let i = 0; i < 40; i++) { const h = k => hash(i * 3.1 + k), y = 640 + 330 * h(1), x = -200 + h(2) * 2300 + Math.sin(t * 1.3 + i) * 16; line([[x, y], [x + 60 + 120 * h(3), y]], 4, rgba('#ffd9a0', .20 + .35 * h(4)), false); } });
  para(c, .8, () => { ctx.save(); ctx.translate(620, 800 + Math.sin(t * 1.4) * 8); ctx.rotate(Math.sin(t * 1.1) * .02);                                                  // kayık
    cel(P_rr(-10, -430, 20, 430, 6), PAL.ahsap, PAL.ahsapSh, 7, 0); cel(P_smooth([[16, -420], [240, -210], [220, -70], [16, -50]], .25), PAL.keten, PAL.ketenSh, 20, 0); cel(P_smooth([[-300, -40], [300, -40], [230, 70], [-220, 70]], .25), PAL.ahsapHi, PAL.ahsap, 0, -26); ctx.restore(); });
  cel(P_rr(-300, 930, W + 600, 400, 4), '#8a7a72', '#5f534d', 0, 30); for (let x = -200; x < 2200; x += 190) line([[x, 936], [x - 40, 1100]], 4, rgba(OL, .4), false);     // rıhtım
}
function c01(lt, sure, t) { const c = camGlide(lt / sure, { x: 930, y: 540, s: 1.0 }, { x: 975, y: 534, s: 1.05 }); cam(c, () => { b_liman(c, t); golge(1300, 1020, 130); kisi({ kim: 'asker', giy: 'kaftan', renk: [PAL.lacivert, PAL.lacivertSh], kask: 'takke', x: 1300, y: 1020, s: .8, t, bak: [-.7, 0], fx: -.5 }); }); specks(4, 22, t, 'dust'); finish(t); }
```

**Eşya** kendi uzayında, (0, 0) çevresinde çizilir. Aynı fonksiyon hem elde küçük hem yakın çekimde büyük kullanılır; ayrıntıları yakın çekime göre koyun. Örnek: şablondaki `u_mektup()`.
Elde tutmak için bir fonksiyon döndürün: `kolSag: { ...kolHedef(1, 200, 300), esya: () => benimEsyam() }`. El uzayında (0, 0) avuç, +y kolun uzantısıdır.
**Yakın çekim el:** kitin yumruğu küçük boy içindir, büyütünce boş kalır. Şablondaki `u_yakinEl()` dört parmağı, tırnakları ve kürk manşeti olan büyük eldir.

## 10. Çekim tarifleri

| Tarif | Nasıl | Çalışan örnek |
|---|---|---|
| Işıktan geliş | Kocaman güneş, önünde `siluet()`; bir saniyeden kısa sürede renkleri açılır, büyür | şablon `c01` |
| Ad çakılması | Orta plan, baş aşağıda; `cakAd` + `vurusIsle` + `damga` aynı anda, baş kalkar | şablon `c02` |
| Atlı koşu | At kadrajın ortasında, zemin çizgileri ve toz geriye akar; tehlike sağda duvar gibi | şablon `c03` |
| Yaya koşu | Yandan, öne eğik, dizli bacaklar; uzun etekte belden kesilir | [koşan kişi](#koşan-kişi) |
| Çok yakın yüz | `s: 3`, arka plan `bulanik()`, tek hareket: göz kısılır, kaş iner | şablon `c04`, örnek film `c07` |
| El ve eşya | Eşya aşağıdan gelir, kelimede oturur, mühür parlar | şablon `c05`, örnek film `c06` |
| Kalabalık durur | İki yandan akın, vuruşta hepsi aynı anda durur, mızraklar dikilir | şablon `c06` |
| Sert karşıtlık | Kancadan sonra parlak, sakin, sessiz geniş plan | şablon `c07`, örnek film `c09` |
| Bebek | Kahramanın eşyası bebeğe büyük gelir | şablon `c08`, örnek film `c10` |
| Bebeğin gözünden | Beşiğin kenarı ve minik eller önde, büyükler eğilir | örnek film `c11`, `c12` |
| "Bunu aklında tut" | Söz bir eşyaya bağlanır, sonda aynı eşya döner | örnek film `c15`, `c49` |
| Eşleşen kesme | Aynı kadraj iki kez: boş taht, sonra dolu taht | örnek film `c19`, `c20` |
| Bölüm kartı | Koyu zemin, büyük yıl, dönen süs | örnek film `c21` |
| Sayı şakası | Sayaç büyük orduda, küçük yazı küçük orduda | örnek film `c23`, `c24` |
| Harita | Parşömen üstünde yandan küçük atlılar, mürekkep oklar | örnek film `c30`, `c31` |
| Zaman atlaması | Aynı manzara, gök ve mevsim döner | örnek film `c39` |
| Kansız ölüm | Siluet, bıçağın parıltısı, sonra yere düşen miğfer | örnek film `c50`, `c52` |
| Son soru | Tek yakın plan, yavaş kamera, iki satır büyük yazı, en az 4 saniye | örnek film `c53` |

Örnek filmin karelerine bakmak için `--check` ile saniyeyi verin, örneğin `node render.mjs --check=11.8,46.2,87.9`.

## 11. Ses

Şablonun sesi tek dosyadadır: [ses_yap.py](filmler/_sablon/ses/ses_yap.py). Müzik ve efektler sayılardan üretilir, hazır kayıt yoktur.

- **Önce `BOLUM`:** `ses_yap.py` dosyasının en başındaki üç satır müziğin dönüm noktalarıdır. `vurus` ad çakılması, `durus` kancanın son vuruşu, `sabah` "Ama şimdilik" anı. Sağ tarafa kendi `SOZ` adlarınızı yazın. Ad uymazsa betik durur, bloğu ve `plan.js` içindeki adları gösterir.
- **Efekt listesi** [efekt_listesi.txt](filmler/_sablon/ses/efekt_listesi.txt): `ulak+.06 damga g=1.0`. İlk alan `SOZ` adı, kelime numarası (`k6+.1`) ya da saniyedir. Metin değişince efektler de kayar. `SOZ` listesinde olmayan ada bağlı efekt atlanır, betik hangi satırlar olduğunu yazar.
- **Hazır efektler:** `pop tok vur damga derin dortnal adim metal parla oturt kaydir dus ger kalp cizik bebek`. Örnek filmin [efekt.py](filmler/alparslan/ses/efekt.py) dosyasında daha fazlası var: `kiris saplan nal yuruyus migfer ip fil koyun yutkun sayac kesik kase su`.
- **Yalnız kısa ve tonlu vuruşlar.** Hışırtı, rüzgâr yatağı, savurma sesi yok; zil en fazla bir kez.
- **Her efektin görüntüde karşılığı olur.** Kesmelerin yarısı kadarında efekt yeter.
- **Müzik:** kanca gergin ve hızlı, "Ama şimdilik" anında susar, sonrası sıcak ve seyrek. En duygusal yerde yalnız tel ve uzun ses kalır. Bir iki saniyelik tam sessizlik en güçlü efekttir (örnek filmde ok havadayken).
- **Hedef:** seslendirmeli filmde −14 LUFS, tepe −1 dB'nin altında. Seslendirme yokken `ses_yap.py` bilerek −16'ya ayarlar; render'ın yazdığı −16 civarı sayı hata değildir. Konuşma varken müzik 5 dB kısılır; `ses_yap.py` bunu kendisi yapar.

## 12. Bakmak ve düzeltmek

| İş | Komut |
|---|---|
| Birkaç an, küçük kareler + tam boy kareler | `node render.mjs --film=_sablon --check=1,3.4,8.6` |
| Çok kare, tek sayfada | `node render.mjs --film=_sablon --check=0,.4,.8,1.2,1.6,2 --cols=3 --tile=480` |
| Kelimeler altta görünsün (denetim için) | `node render.mjs --film=_sablon --check=2.5 --subs` |
| Seslendirme yok, izleyiciye altyazı | `node render.mjs --film=_sablon --altyazi` (`--check` ile de çalışır) |
| Bir parçayı izlemek | `node render.mjs --film=_sablon --from=5 --to=7 --height=720` |
| Aynı an hep aynı kare mi | `node render.mjs --film=_sablon --ayni=5` |

Resimler `out/check/` klasörüne yazılır; tam boy kareler aynı adlı alt klasördedir.

- Önce **bütün** çekimlerin kabasını çizin, sonra en zayıfını düzeltin. En az iki tur.
- Her çekimde ilk, vuruş ve son kareye tam boy bakın: el, yüz, üst üste binen parça, kesilen yazı, boş köşe.
- Hareketi görmek için vuruşun çevresine 0,04 saniye arayla kareler alın.

## 13. Sık hatalar

| Hata | Çözüm |
|---|---|
| Kahramanın başı kadrajdan taşıyor | Ata binen kişi, atın `s` değerinin yaklaşık 1240 katı yüksekliktedir. `s: .8` için toynak y en az 1040 |
| Kollar gövdeye yapışık, kukla gibi | Her kola bir iş verin: kemer, dizgin, eşya, işaret. Dirsek bükülsün |
| Kalkan kol yüzü kapatıyor | `kolHedef(…, { ters: true })` ya da hedefi dışarı alın |
| Mızrak yanlış yere bakıyor | `esyaAci` verin |
| Kıyafet ya da başlık görünmüyor | `giy` ya da `kask` adı `KIYAFET` / `BASLIK` içindekiyle birebir aynı olmalı. Yanlış ad hata vermez, parça çizilmez |
| Çizgiler bir karede çok kalın | `ctx.scale` yerine `olcek()` |
| Üst üste binen daireler görünüyor (toz, duman) | Bulutu ayrı katmanda tek parça çizin: şablondaki `u_toz()` |
| Yakın çekimde yüz boş kalıyor | `yuz(K)` ile kirpik, dudak, kırışık ekleyin; atkı, sakal, saç gibi büyük şekiller koyun ya da yalnız göz çevresini çerçeveleyin |
| Kısa saçlı kişinin omzunda saç var | `KISI` kaydına `ense: false` |
| Koşan kişi tahta gibi | `yuru` yerine [koşan kişi](#koşan-kişi) tarifi |
| Beşikte yanlış döneme ait süs var | `besik: { renk, sus }` |
| Kalabalıkta herkes aynı | `kim`, `kask`, `renk`, `faz` değerlerini sırayla değiştirin |
| Hepsi aynı anda nefes alıyor | Her kişiye farklı `faz` |
| Metin değişti, çekimler kaydı | `plan.js` içindeki `SOZ` numaralarını `zamanla.py` listesine göre düzeltin. Render yalnız metinde olmayan numarada ya da bozuk sırada hata verir. Var olan ama yanlış kelimede uyarı çıkmaz: `--subs` ile bakın |
| Yazı kartı okunmadan kesiliyor | Kartı kelimeden önce başlatın ya da bir sonraki kesmeyi geç kelimeye bağlayın |
| Render çok yavaş | Karede birden fazla `bulanik()` var ya da çok büyük `huzme` / `glow` kullanılmış |

## 14. Örnek filmden alınabilecek parçalar

[Alparslan filminin](filmler/alparslan/cekimler/a1_kanca.js) yerel fonksiyonları kitte değildir. İşinize yarayanı kendi çekim dosyanıza kopyalayın ve adının başındaki eki değiştirin.

| Parça | Fonksiyon | Dosya |
|---|---|---|
| Şahlanan at, savrulan pelerin, eğri kılıç, ip | `a1_at a1_pelerin a1_kilic a1_ip` | [a1_kanca.js](filmler/alparslan/cekimler/a1_kanca.js) |
| Anahtar kareli değer ve kol | `a1_k a1_kol` | aynı |
| Figüre ışık ve parlak kenar vermek | `a1_fig` | aynı |
| Çok yakın göz | `a1_goz` ve `c07` | aynı |
| Koyun, savaş fili, hedef tahtası | `a2_koyun a2_fil a2_hedef` | [a2_cocukluk.js](filmler/alparslan/cekimler/a2_cocukluk.js) |
| Dirsekli çocuk, bebek kolu, buhar | `a2_cocuk a2_bebekKol a2_buhar` | aynı |
| Ufka kadar ordu, sayaç, haritadaki atlılar | `a3_uzakSira a3_sayi a3_harita` | [a3_malazgirt.js](filmler/alparslan/cekimler/a3_malazgirt.js) |
| Mevsim değişimi, ağaç, perde, kayık köprü | `c39 a4_agac a4_perde a4_kopru` | [a4_esir.js](filmler/alparslan/cekimler/a4_esir.js) |
| Gece odası, kandil, perspektifli halı, yerde yuvarlanan miğfer | `a5_oda a5_kandil a5_hali a5_migfer` | [a5_son.js](filmler/alparslan/cekimler/a5_son.js) |
