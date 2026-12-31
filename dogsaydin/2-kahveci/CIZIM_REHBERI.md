# Çizim rehberi: ışık ve yüz stili

Bu rehber filmi kuracak yapay zekâ için. Yeni filme başlamadan baştan sona okuyun. Ölçülmüş sayılar: [STIL_OLCULERI.md](STIL_OLCULERI.md). Her film için geçerli kurallar: [KURALLAR.md](../KURALLAR.md).

## 1. İş sırası

1. `filmler/_sablon/` klasörünü `filmler/<film-adi>/` olarak kopyalayın. Yalnız kopyayı değiştirin.
2. `metin.txt` dosyasına metni yazın. Paketin ana klasöründe `python ses-araclari/zamanla.py 2-kahveci/filmler/<film-adi>` çalıştırın. Komut her kelimenin sırasını yazar.
3. `plan.js` içinde üç yer değişir: `EKRAN` (ekranda görünen yazılar, en başta kahramanın adı), `SOZ` (kelime sıraları) ve `PLAN` (kesmeler). `SOZ` satırındaki adlar etikettir, çekimler ve `ses_yap.py` onları bu adla arar. Yalnız metin değiştiyse adlara dokunmayın, sayıları yazın. Sahneler de değişiyorsa etiketleri değiştirin, yalnız `ad` kalsın: adın çakılması ona bağlı.
4. `cekimler/b0_kahraman.js` içinde kahramanı çizin ve tek başına bakın: `node render.mjs --film=<film-adi> --sayfa=kahraman --check=0`. Yüz oturmadan çekimlere geçmeyin.
5. Çekimleri yazın. Önce hepsinin kaba hâli, sonra en zayıf olandan başlayarak düzeltme.
6. `ses/ses_yap.py` dosyasının başındaki "BURASI DEĞİŞİR" bloğunu uyarlayın ve çalıştırın. İki liste var: `BOLUM` müziğin dönüm noktaları, `EFEKT` efektler. Şablondaki etiketler ya da çekim numaraları değiştiyse ikisi de değişmeli (10. bölüm).
7. Her çekimin başına, ortasına, sonuna bakın. En az iki tur bakıp düzeltin. Sonra bütün filmi alın.

Şablon 11,6 saniyelik bir kancadır. Daha uzun film için çekimlere devam edin (`c09`, `c10`…), `PLAN` satırlarını ekleyin. Müzik filmin süresine kendisi uzar, yalnız `BOLUM` satırlarına kendi anlarınızı yazın.

Klasörde yeni bir dosya açarsanız adını `film.json` içindeki `cekimler` listesine ekleyin. Dosyalar o sırayla yüklenir.

## 2. Görünüm: on kural

1. **Filmi büyük yüzler taşır.** Kadraj yüksekliğinin %60 ila 90'ını dolduran, hafif yandan görünen portre (`portre`). Tam boy figür (`kisi`) yalnız uzak çekimlerde ve kalabalıkta.
2. **Her karakter sahnenin ışığına girer.** `isik2(...)` figürü sahnenin rengine boyar ve ışık gelen yanına parlak bir kenar çizer. Işıksız çizilmiş düz renkli bir karakter bu stilde yanlış durur.
3. **Işığın yönü mekânla aynıdır.** Fener sağdaysa parlak kenar da sağdadır.
4. **Yüzler karanlıktan çıkar.** Siyah siluetle başlayın, ışık yüze tırmansın (`kara` 1 → 0).
5. **Tehdit gölgeyle anlatılır.** Duvarda büyüyen gölge yeter (`duvarGolge`). Şiddetin kendisi hiç görünmez.
6. **Portrenin arkası bulanıktır** (`bulanik(9, ...)`). Göz yüze gider.
7. **Düz renk, tek sert gölge, koyu kahverengi çizgi.** `cel` ve `ink` bunu kendisi yapar. Siyah çizgi kullanmayın.
8. **Kare boş kalmaz.** En az üç derinlik: arka plan, karakter, önde bir şey ya da uçuşan parçacık. En sonda `finish(t)`.
9. **Her çekimde tek fikir** ve yarım saniyede anlaşılır.
10. **Büyüklük değişir.** Çok yakın, uzak, orta. Yan yana iki çekim aynı büyüklükte ve aynı açıda olmaz.

## 3. Bir çekimin yapısı

Her çekim bir fonksiyondur: `cNN(lt, dur, t)`. `lt` çekimin başından beri geçen saniye, `dur` çekimin uzunluğu, `t` filmin saniyesi. Kare 1920×1080 ölçüsünde düşünülür, çıktı büyütülünce kod değişmez.

```js
function c01(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 940, y: 545, s: 1.03 }, { x: 975, y: 530, s: 1.12 });   // kamera: başı ve sonu, hep hareketli
  bulanik(9, () => cam(c, () => { sokak(c, t, 'gece', { ay: [1500, 220, 90] }); glow(1500, 700, 900, '#ff9a3a', .4); }));   // mekân, bulanık
  cam(c, () => {
    isik2({ ...ISIK.geceMum, w: 12 }, () =>                                                  // karakter, sahnenin ışığında
      portre({ kim: 'bekci', x: 800, y: 860, s: 1.4, t, egik: .02 * Math.sin(t * 1.3), bak: [ss(.4, .7, lt), 0], agiz: 'gulus' }));
    b_fener(1500, 260, 1, t, { sal: .05 * Math.sin(t * 2) });                                // kendi ışığı olan eşya, karakterden sonra
  });
  yazi('Bir söz', 1330, 170, pop(lt, .5), { size: 80, a: cik(lt, 1.7) });                                     // yazı kameranın dışında
  specks(3, 26, t, 'ember'); finish(t);                                                      // parçacık, en sonda gren ve kenar kararması
}
```

Uyulması gerekenler:

- Her şey `lt`, `t`, `hash(n)` ve `noise1(x)` ile hesaplanır. `Math.random`, `Date`, zamanlayıcı ve resim dosyası kullanmayın. Kareler ayrı ayrı alınır, aynı saniye hep aynı resmi vermelidir. Denemek için: `node render.mjs --film=<film-adi> --ayni=2`.
- Büyütmek için `ctx.scale` yerine `olcek(k, fn)`. Çizgi kalınlığı böyle dengeli kalır.
- `isik2`, `bulanik`, `siluet`, `duvarGolge`, `sepya` ortak ara yüzeyler kullanır. **Hiçbirini kendi içine, öbürlerini de `isik2` içine koymayın.** Arka arkaya çağırmak serbest.
- Bir karede en çok bir `bulanik` ve üç kadar `isik2`. Fazlası render süresini uzatır.
- `ctx.setTransform` kullanmayın. Ekran ölçüsüne dönmek için `ctx.save(); baseT(); … ctx.restore();`.
- Kelimeye bağlamak: `kel(i)` i numaralı kelimenin filmdeki saniyesi. Şablondaki `b_w(lt, t)` aynı kelimenin çekim içindeki saniyesini verir.

## 4. Işık tarifleri

`isik2(secenekler, fn)`: `fn` içinde çizilen her şeyi ışığa sokar.

| Seçenek | Ne yapar |
|---|---|
| `ton`, `a` | Üstüne çarpılan renk ve gücü (0 ila 1). Gece mavisi, ateş turuncusu |
| `rim`, `yon`, `w` | Parlak kenarın rengi, ışığın geldiği yön, kalınlığı (px). `[1, -.2]` sağdan ve biraz yukarıdan demek |
| `rim2`, `yon2`, `w2` | İkinci kenar ışığı. Genelde ters taraftan, soğuk ve ince |
| `hale` | Kenardan dışarı taşan yumuşak parlama (0 ila 1) |
| `ic` | Kenarın içinde yumuşak ikinci şerit (hazır değer .35) |
| `kara`, `karaCol` | 1 olunca siyah siluet, 0 olunca normal |

Hazır ışıklar: `ISIK.mum`, `ISIK.ocak`, `ISIK.gece`, `ISIK.geceMum`, `ISIK.yangin`, `ISIK.gunduz`. `isik2({ ...ISIK.mum, w: 12 }, fn)` diye değiştirerek kullanılır. Portre büyüdükçe `w` de büyür: tam boyda 4 ila 6, portrede 9 ila 14, aşırı yakında 18.

**Ateş ya da mum.** Sıcak ton, geniş turuncu kenar, arkada bir ışık havuzu.

```js
cam(c, () => { gizliOda(c, t, { kiris: 0 }); glow(1500, 650, 900, '#ff8a3a', .4);
  isik2({ ...ISIK.mum, w: 12, hale: .8 }, () => portre({ kim: 'esnaf2', x: 860, y: 860, s: 1.4, t, agiz: 'gulus' })); mum(1450, 880, 1.6, t); });
```

**Gece.** Mavi mor ton, ay tarafında ince soğuk kenar.

```js
bulanik(8, () => cam(c, () => sokak(c, t, 'gece', { ay: [420, 230, 100] })));
cam(c, () => isik2({ ...ISIK.gece, w: 9 }, () => portre({ kim: 'esnaf3', x: 1040, y: 860, s: 1.4, t, yon: -1, kas: .4 })));
```

**Gece ve ateş birlikte.** Bu stilin en çok kullanılan ışığı: bir yanda sıcak kalın kenar, öbür yanda soğuk ince kenar.

```js
bulanik(8, () => cam(c, () => { sokak(c, t, 'gece', { ay: [420, 230, 100] }); glow(1650, 760, 900, '#ff9a3a', .5); }));
cam(c, () => isik2({ ...ISIK.geceMum, w: 13, w2: 6 }, () => portre({ kim: 'bekci', x: 940, y: 870, s: 1.45, t })));
```

**Karanlıktan yüze.** `kara` 1 ila 0 arasında iner. Tam 1 vermeyin, .93 kadar bırakın ki siluet okunsun. Kenar çizgisi karanlıkta da görünür.

```js
const ac = ss(.3, 1.1, lt);
cam(c, () => { ctx.fillStyle = '#12101c'; ctx.fillRect(-400, -300, 2800, 1800); glow(1500, 700, 1000, '#ff8a3a', .5 * ac);
  isik2({ ...ISIK.mum, w: lerp(3, 13, ac), kara: .93 * (1 - ac), karaCol: '#0a0a16', rim2: '#a9bbff', yon2: [-1, -.4], w2: 5 }, () => portre({ kim: 'bekci', x: 940, y: 880, s: 1.5, t })); });
```

**Duvarda gölge.** Gölge karakterden önce çizilir. Gölge olacak şekli düz çizmek yeter, rengi ve yumuşaklığı `duvarGolge(fn, güç, bulanıklık, renk)` verir. Duvar açık olmalı, yoksa gölge görünmez.

```js
cam(c, () => { b_duvar(1, 1300, 520);
  duvarGolge(() => b_yabanci(620, lerp(1300, 700, eo(lt / .5)), 1.3), .86, 5, '#0a0b20');
  isik2(ISIK.geceMum, () => kisi({ kim: 'bekci', x: 1340, y: 1010, s: .78, t, bak: [-1, 0], kas: -.8 })); });
```

**Gündüz.** Açık renkli hafif kenar, dışa taşan parlama yok. Bu stilde az kullanın, gece sahnelerinin arasında dinlenme verir.

```js
cam(c, () => { istanbul(c, t, 'sabah', { gunes: [1500, 200, 60] }); isik2(ISIK.gunduz, () => kisi({ kim: 'esnaf1', x: 700, y: 1040, s: .7, t, yuru: t * 6 })); });
```

**Parlamanın sırası.** `glow` rengi alttaki renge ekler. Sarı alevin ya da krem rengi bir yüzeyin üstüne turuncu `glow` gelirse sarı yeşile kayar. Önce bütün `glow` çağrıları, sonra figür, en son alev. Pencereli evlerde de böyle: duvarlar, parlamalar, en son sarı camlar.

Kâğıt, harita, krem duvar gibi açık yüzeyi boyadıktan sonra ısıtmanız gerekiyorsa `glow` işlevinin son değerini `'soft-light'` verin. O zaman renk eklenmez, yüzey yalnız ısınır, sarıya ve beyaza kaçmaz:

```js
cam(c, () => { tezgah(c, t, { isik: [960, 500] }); belge(960, 560, 900, 620, -.03, (w, h) => { for (let i = 0; i < 9; i++) satir(70, w - 70, 110 + i * 50, i); }); glow(1200, 420, 760, '#ff9a3a', .9, 'soft-light'); });
```

**Elde tutulan ışık.** Kitap, mum ya da lamba yüzü alttan aydınlatır. Sıra: arkada parlama, `isik2` içinde figür ve hemen ardından `vuranIsik(x, y, erim, renk, güç)`, en son ışık veren eşya. `vuranIsik` yalnız `isik2` içinde çalışır, ışık figürün dışına taşmaz ve koyu çizgiler koyu kalır. `yon: [.2, 1]` parlak kenarı alta alır.

```js
bulanik(9, () => cam(c, () => { gizliOda(c, t, { kiris: 0 }); glow(1180, 860, 760, '#ff9f3a', .45); }));
cam(c, () => { isik2({ ...ISIK.mum, yon: [.5, 1], w: 11 }, () => { portre({ kim: 'bekci', x: 880, y: 800, s: 1.25, t, bak: [.6, .6] }); vuranIsik(1160, 840, 760, '#ffb056', .7 + .06 * Math.sin(t * 9)); });
  mum(1230, 1080, 2.2, t); });
```

`isik` adlı eski hâl kitte duruyor, çünkü kahveci filmi onunla çizildi. Kadrajdan çıkan figürde ekran kenarına sahte bir parlak çizgi bırakıyor. Yeni filmde `isik2` kullanın.

## 5. Hareket ve kamera

- Kamera hiç durmaz, hiç sıçramaz. Çekim başına tek yönde tek hareket: `camGlide(lt / dur, A, B)`, `A` ve `B` içinde `{ x, y, s, r }`.
- Yakınlaşma saniyede %2 ila 4, kancada en çok %6. Kayma saniyede 12 ila 30 px. Dönüş (`r`) en çok .02 radyan.
- `para(c, derinlik, fn)` katmanları ayrı hızda kaydırır. Uzak .3, orta .6, karakter 1.
- Nefes ve göz kırpma kendiliğinden var. Üstüne en az bir hareket ekleyin: bakış (`bak`), kaş (`kas`), baş eğimi (`egik`), gelen bir el.
- Her çekimde bir olay olur: küçük hazırlık, kelimenin üstünde hareket, oturma. Kimse öylece durmaz.
- Zaman yardımcıları: `pop(lt, .4)` giriş (0 → 1), `cik(lt, 1.6)` çıkış (1 → 0), `nefes(t, faz)` −1 ile 1 arasında yavaş salınım, `camMove(t, t0, t1, A, B)` iki an arasında yumuşak kamera (sabit başlayıp duran hareket; `camGlide` yerine yalnız uzun, sakin çekimde).
- Yumuşatma: `eo(k)` hızlı başlar yavaş biter, `eio(k)` iki ucu yumuşak, `ei(k)` hızlanır (düşen eşya), `eback(k)` hafif taşar (yalnız etiket ve oturan eşya), `ss(a, b, x)` iki saniye arasında 0'dan 1'e geçiş.
- Çekimin ilk karesi okunur olmalı, boş mekânla başlamayın. Son karesi de hâlâ hareket etmeli.

## 6. Kanca: ilk saniyeler

Kancada izleyici üç şeyi hemen görmeli: **isim, karakterin gelişi, bir vuruş.** Şablonda sıra şöyle:

| Saniye | Görüntü | Vuruş |
|---|---|---|
| 0,00 | Ayın önünde siyah siluet, sönük fener yukarı kalkıyor | |
| 0,14 | Fener yanıyor, yüz açılıyor, kahraman bize dönüyor | 12 px |
| 0,70 | Adı çakılıyor (adın söylendiği kelimede), halka açılıyor | 36 px |
| 1,37 | Kesme: demir uçlu sopa taşa iniyor, taşlar oynuyor | 48 px |
| 2,00 | Kesme: bütün mahalle, ışıklar sönüyor | |

Kahramanın gelişi yarım saniye ister. Bu yüzden metin bir yer ya da dönem sözüyle başlarsa kanca daha rahat kurulur ("Osmanlı'da bekçi olarak…"). Ad metnin ilk kelimesiyse ("Evliya Çelebi olarak…") `plan.js` içindeki `AD_EN_ERKEN` adı 0,56. saniyeye kadar bekletir; efekt ve müzik de aynı ana gelir.

Vuruş listesi çekim dosyasında durur ve `herKare` içinde çalışır:

```js
const LISTE = [[.76, 34, .40, .44, '#ffe6bd'], [1.4, 24, .10, .22, '#cfd8ff']];   // [an, sarsıntı px, ışık 0…1, süre sn, ışık rengi]
cam(c, () => sokak(c, t, 'gece')); finish(t); vurusIsle(lt, LISTE);               // filmde bu satır herKare(t) içinde: vurusIsle(t, VURUS)
```

- **Ne kadar güçlü:** ad ve en büyük darbe 34 ila 50 px, orta vuruş 20 ila 30, ayak sesi 12 ila 16. Işık büyük vuruşta .30 ila .46, küçükte .10'un altında. Süre .20 ila .46 sn.
- **Ne kadar sık:** kahveci filminin ilk 13 saniyesinde 18 vuruş var. Bir saniyede en çok üç parlama. Işığa duyarlı izleyici için bu sınırı aşmayın. Bütün liste ve film boyuna göre hedefler: [STIL_OLCULERI.md](STIL_OLCULERI.md).
- **Karşılığı olmayan vuruş yok.** Bir şey çakılır, iner, kırılır ya da açılır. Ses de aynı kareye gelir.
- Vuruşun izini görüntüde bırakın: `vurHalka` halka, `parcala` parça, `bulut` toz. Hepsi `u` ister, yani vuruştan beri geçen saniye.
- Kancada çekimler kısa: .5 ila 1,4 sn. Kancadan sonra vuruş biter, kamera sakinleşir.

```js
const u = lt - .3; cam(c, () => { b_taslar(680, lt, .3, 1);
  vurHalka(960, 850, 600, u, { yas: .26 }); parcala(960, 845, 16, u, { cols: ['#fff0b0', '#ffc24a', '#ff8a2e'], uzun: 2.4 }); bulut(960, 870, 220, u / .5, { col: '#a3a9dc' }); });
cakAd(['İKİ', 'SATIR'], '(yani sen)', 960, 330, u, { size: 170 });    // tek satır için: cakAd('BEKÇİ', …)
```

`cakAd(ad, alt, x, y, u, { size, rest, halka, en, altBoy })` uzun adı kendisi küçültür. İki kelimelik adı iki satır verin. Kamera dışında çağrılır.

## 7. Çekim tarifleri

| Tarif | Ne zaman | Nasıl | Çalışan örnek |
|---|---|---|---|
| Işığa çıkan yüz | İlk çekim, büyük tanıtma | Siluet, eşyanın ışığı yanar, yüz döner | şablon `c01` |
| Eşya darbesi | Kancada ikinci vuruş | Aşırı yakın, tek eşya iner, halka ve parça | şablon `c02` |
| Mekân | Yer anlatılırken | Uzaktan yakına 3 ya da 4 katman, küçük kahraman yürür, mekânda bir şey değişir | şablon `c03` |
| Yüz ve eşya | Kahramanı sevdirmek | Yüz solda, eşya sağda, arka bulanık, kelimede küçük bir hareket | şablon `c04` |
| Büyüyen gölge | Tehlikenin gelişi | Işık kısılır, arkadaki duvarda gölge yükselir | şablon `c05`, kahveci `c31` (45. sn) |
| Kulağa eğilen gölge | Sır, tehdit | Portre önde, duvarda yandan yüz | şablon `c06` |
| Gözler | Korku, fark etme | `s` 3 ila 4, `iriGoz`, gözün içinde yansıma | şablon `c07`, kahveci `c18` (27. sn) |
| Beşik | "Şimdilik bir bebeksin" | Sıcak oda, kahramanın eşyası bebeğe büyük gelir | şablon `c08`, kahveci `c10` (14. sn) |
| El ve ipucu | Filmin sırrı | El kareyi doldurur, eşya ortada, tek parıltı | kahveci `c17` (25. sn), `c51` (75. sn) |
| Hatıra | Çocukluktaki ayrıntı geri gelince | Aynı kadraj, `sepya` | kahveci `c52` (76. sn) |
| Yarı karanlık yüz | Yabancı | Kukuleta, `KUK.golge` 1 → 0 | kahveci `c08` (11. sn), `c46` (67. sn) |
| Son soru | Bitiş | Bir el, bir karar anı, büyük yazı, yarım bırakılan hareket | kahveci `c58` (88. sn) |

Bir örneğe bakmak için o saniyenin karelerini alın, kodunu `filmler/kahveci/cekimler/` içinde bulun: `node render.mjs --film=kahveci --check=45.2,46,46.8`

## 8. Araçlar

Bütün seçenekler her dosyanın başındaki açıklamada. Aşağıdaki satırlar çalışan örneklerdir; `c`, `lt`, `dur`, `t` çekimden gelir.

**Kitte olan ve olmayan:** adı `b_` ile başlayan her şey (`b_fener`, `b_duvar`, `b_taslar`, `b_yabanci`…) ve `kim: 'bekci'` şablonun `cekimler/` klasöründe yazılıdır, `src/` içinde değildir. O dosyaları değiştirdiyseniz bu örneklerde kendi kahramanınızı ve eşyanızı yazın.

### Yüz ve kişi

`portre`: büyük yüz. (x, y) boyun çukurudur. Çene −62, tepe −410 (sarıkla −560), omuz +60 ila +130, gövde +760'a kadar iner. Yüz izleyicinin sağına bakar, `yon: -1` aynalar.

```js
portre({ kim: 'sen', x: 420, y: 760, s: 1.1, t, kas: 1, agiz: 'sikik' });                                   // kas: +1 çatık … −1 kaygılı
portre({ kim: 'baba', x: 960, y: 760, s: 1.1, t, fx: .6, egik: -.05, bak: [.8, 0], agiz: 'gulus' });          // fx: yüzün dönüşü −1…1
portre({ kim: 'esnaf1', x: 1500, y: 760, s: 1.1, t, basYon: -1, basX: -10, ac: .6, ter: 1 });                 // basYon: yalnız baş ters döner
```

- `kim`: `sen murad baba hasan yeniceri esnaf1 esnaf2 esnaf3` ve sizin ekledikleriniz.
- `agiz`: `duz gulus sirit uzgun acik sikik`. `ac` 0 ila 1 ağzı açar. `kirp: 1` gözü kapatır. `saskin: 1` gözü biraz büyütür, yakın çekimde yetmez, orada `iriGoz` kullanın.
- `giy`: `cepken kurklu pelerin dolama cubbe`. `basi`: `sariksi sarik sorguc bork takke sac kel kukulet`. `renk: [açık, koyu]` giysinin rengi.
- `kim` yazılmazsa `sen` çizilir. Yanlış yazılmış bir ad hata verir.

```js
KUK.golge = 1 - ss(.3, 1.2, lt); portre({ kim: 'murad', x: 600, y: 800, s: 1.2, t, basi: 'kukulet', giy: 'pelerin', renk: KUK.col }); KUK.golge = 0;   // iş bitince 0'a döndürün
portre({ kim: 'esnaf3', x: 1350, y: 800, s: 1.2, t, kas: -1, basOn: () => iriGoz(eback((lt - .4) / .2), [.4, 0], { goz: '#4a2c18' }) });
```

`kisi`: tam boy. (x, y) ayakların bastığı yer, `s: 1` 1000 px boy. Kollar: `ab` omuzdan açılma (0 aşağı, 1,57 yana, 3,14 yukarı), `bend` dirsek. `kolHedef(yan, x, y, { ters, G })` eli gövde üstünde bir noktaya götürür (omuz y 262, kemer y 468; yan −1 sol, +1 sağ).

```js
golge(500, 1000, 120); kisi({ kim: 'yeniceri', x: 500, y: 1000, s: .8, t, kolSag: { ...kolHedef(1, 60, 300), el: 'isaret' }, kas: 1 });
kisi({ kim: 'esnaf2', x: 960, y: 1000, s: .8, t, yuru: t * 8, fx: .7 });                                       // yuru: adım
const O = { kim: 'baba', x: 1450, y: 1000, s: .8, t, kolSag: { ab: .7, bend: 1.0 } }; kisi(O); const [ex, ey] = elYeri(O, 1); fener(ex, ey - 30, 1, t);   // eldeki ışıklı eşya
```

- `kolSol.el`, `kolSag.el`: `yumruk avuc isaret yok`. `esya: () => {…}` elde eşya çizer, (0, 0) avucun ortası.
- **`ters: true`** dirseği öbür yana kırar. El başa, şapkaya, kulağa gidiyorsa (y 250'den küçük) yazın, yoksa dirsek yüzün önüne düşer. Göğüs ve kemer hizasında yazmayın.
- **`G`** kişinin `gen` değeridir. `gen` 1 değilse yazın (`{ G: 1.08 }`), yoksa el noktanın biraz yanına gider.
- `esya` elin arkasında, `esyaOn` elin önünde çizilir. İkisinde de (0, 0) avuç, +y kolun uzantısıdır.
- `otur: 'taht'` ya da `'bagdas'` oturtur. `arka: () => {…}` sırtına, `on: () => {…}` önüne çizer.

Silah ve sancak taşıyan kişiler. Bu çizimler `esya` olarak ele verilir ya da dünyaya konur:

```js
kisi({ kim: 'esnaf4', x: 330, y: 1010, s: .8, t, kolSag: { ab: .5, bend: 1.9, esya: kilicEl(330) }, kolSol: { ab: .5, bend: 1.6, esya: hancerEl() } });
kisi({ kim: 'yeniceri', x: 860, y: 1010, s: .8, t, kolSag: { ab: .3, bend: .2, esya: mizrakEl(620) } }); mizrak(1120, 1010, 760, { sancak: 200, t }); sancak(620, 80, 220, t); yayOk(1200, 160, 60);
kisi({ kim: 'yeniceri', x: 1480, y: 1010, s: .8, t, ...yayPoz(ss(.2, .9, lt)) }); okCiz(480, 200, 260, -.1);      // yayPoz(gerilme 0…1): yay geren kişi, sağa nişan alır
```

Silah kimseye ve izleyiciye doğrultulmaz.

Yandan görünen iki şey var: koşan kişi ve at. İkisinde de baş ve gövde yarım öne bakar, bacaklar yandandır.

```js
cam(c, () => { gok(c, t, 'gunbatimi', { ufuk: 860 }); mountain(420, 860, 900, 380, '#4a2f4a', '#6a4458'); ctx.fillStyle = '#2a1c2c'; ctx.fillRect(-300, 860, W + 600, 500); glow(1500, 780, 900, '#ff9a4a', .4);
  for (let i = 0; i < 14; i++) { const x = 2300 - (hash(i) * 2800 + t * 1100) % 2800, y = 890 + 170 * hash(i + 40); line([[x, y], [x + 90 + 130 * hash(i + 9), y]], 4, rgba('#ffd9a0', .3), false); }       // yer geriye akar
  golge(700, 1016, 260); golge(1480, 1016, 110);
  isik2({ ...ISIK.geceMum, w: 7 }, () => at({ x: 700, y: 1010, s: .74, t, faz: t * 9, ortu: '#3f6d52', ortuSh: '#284a37', serit: '#d9a13c', bacak: ['#5a4a86', '#3c3060'],
    binici: () => kisi({ kim: 'esnaf1', x: 0, y: 0, s: .82, t, otur: 'at', fx: .7, bak: [.8, 0], kolSag: kolHedef(1, 193, 480), kolSol: kolHedef(-1, 40, 440) }) }));
  isik2({ ...ISIK.geceMum, w: 6 }, () => kosan({ kim: 'yeniceri', x: 1480, y: 1010, s: .74, t })); });
```

- `at({ x, y, s, t, faz, yon, renk, yele, basEg, kosum, ortu, ortuSh, serit, binici, bacak, cizme })`: (x, y) toynakların bastığı yer. `faz` yazılmazsa at durur, `t * 9` hızlı koşu, `t * 5` ağır koşu. `serit: false` örtünün bordürünü kaldırır. `renk`, `bacak` ve `cizme` [açık, koyu] ister.
- Binicinin yeri eyerdir: `x: 0, y: 0, s: .82, otur: 'at'`. Dizgin tutan el `kolHedef(1, 193, 480)`. Binicinin bacağını `at` çizer, rengini `bacak` ile verin. Binicinin başı atın `s` değerinin yaklaşık 1200 katı yüksekliktedir, kadrajı buna göre kurun.
- `kosan({ …kisi seçenekleri, faz, hiz, pantolon, cizme })`: (x, y) bastığı yer. Koşan ve ata binen kişide giysi kalçada biter, uzun cübbe ceket gibi görünür. Uzun etek önemliyse kişiyi belden kesin. Kendi `KGIYSI` çiziminizde etek ayrıntısı varsa `if (!o.otur)` ile kapatın. Kalabalıkta herkese ayrı `faz` verin.

Çocuk ve bebek. Çocuğun boyu 620 px, beşiğin eni 420 px (`s: 1`).

```js
cocuk({ x: 560, y: 980, s: 1, t, yuz: 'mutlu', kask: 'takke', yuru: t * 7, kolSag: { ab: 1.2 } });              // yuz: mutlu duz kizgin uzgun saskin kis uyku
bebek({ x: 1300, y: 900, s: 1.3, t, yuz: 'saskin', bak: [0, -.8], on: () => {} });                             // on: beşiğin üstüne çizim
```

Beşiğin rengi ve süsü `besik` ile değişir. Bebeğin eli yoktur; eli ve tuttuğu eşyayı `on` içinde çizin. `on` beşiğin kendi ölçüsüyle çalışır, `s` büyüdükçe çizdiğiniz de büyür:

| Nokta | Yeri (0, 0 beşiğin taban ortası) |
|---|---|
| Gözler | (−46, −179) ve (46, −179) |
| Ağız | (0, −130) |
| Başın tepesi | (0, −330); yanaklar x −124 ile 124 |
| Beşiğin üst kenarı | y −100 ile −76, x −218 ile 218 |
| Ön yüz (`sus` buraya kırpılır) | x −206 ile 206, y −84 ile 34 |
| Kol nereden çıkar | (±110, −92), el için iyi yer (±185, −200) |

```js
bebek({ x: 520, y: 900, s: 1.3, t, yuz: 'mutlu', besik: { renk: ['#3f5f8a', '#29405f'] } });                    // yalnız renk: baklavalar da ona uyar
bebek({ x: 1330, y: 900, s: 1.3, t, yuz: 'saskin', bak: [.8, -.3], besik: { renk: ['#8a3f3f', '#5f2929'], sus: ({ renk }) => { for (let i = -3; i <= 3; i++) ink(P_ell(i * 56, -26, 13, 13), i % 2 ? '#e6b450' : renk[1], { lw: 3 }); } },   // sus: false süssüz
  on: () => { const y = -200 + 8 * Math.sin(t * 5); cel(P_limb([112, -88], [180, y + 26], 26, 21), '#23807c', '#155552', 6, 0); cel(P_ell(186, y, 27, 25), '#e8b488', '#c68d62', 6, -4); line([[176, y + 4], [196, y + 8]], 3, rgba(OL, .5)); } });
```

### El ve eşya

`elTut` fincan tutan eldir, kol sağ alttan gelir. `el` öbür duruşlar, kol aşağı uzar, `don` ile çevrilir.

```js
elTut({ x: 420, y: 420, s: 1.2, kim: 'sen', t }); el({ x: 960, y: 420, s: 1, poz: 'yumruk', kim: 'bekci', kol: 700 });
el({ x: 1250, y: 420, s: 1, poz: 'isaret', kim: 'baba', don: .3 }); el({ x: 1600, y: 420, s: 1, poz: 'avuc', kim: 'cocuk' });   // bir de 'uzat': eşya uzatan avuç
```

- `TEN.ad` ve `YEN.ad` elin ve kolun rengidir. Yeni kahramanda ikisini de yazın. `TEN` eksikse `el` hata verir, `YEN` eksikse kol `sen` karakterinin rengini alır.
- `elTut` seçenekleri: `nesne: 'fincan' | 'topuz' | 'yok'` ya da çizen bir fonksiyon, `dolu` 0 ila 1, `kopuk`, `yuzuk: 'tam' | 'bol'`, `yen`, `don`, `kolAci`.

**Kalem, fırça, anahtar gibi ince eşya.** `elTut` içinde `nesne` bir fonksiyon olursa eşya parmaklarla başparmağın arasına girer. (0, 0) tutulan yerdir. Kalın sap, sopa, dümen için `el({ poz: 'yumruk', arkada: fn })`: eşya yumruğun arkasından geçer. Küçük figürde `esya` kullanın.

```js
const kalem = L => { cel(P_rr(-8, -L * .35, 16, L * 1.15, 6), '#b98246', '#7f5426', 5, 0, { lw: 3.6 }); cel(P_poly([[-8, L * .8], [8, L * .8], [0, L * .8 + 46]]), '#2a1a12', '#140a06', 4, 0, { lw: 3.2 }); };   // (0,0) tutulan yer, ucu +y
ctx.fillStyle = '#efe0ba'; ctx.fillRect(0, 0, W, H); for (let i = 0; i < 5; i++) satir(180, 900, 300 + i * 90, i);
isik2({ ...ISIK.mum, w: 8 }, () => elTut({ x: 860 + 60 * Math.sin(t * 2), y: 430, s: 1.1, kim: 'sen', t, nesne: () => { ctx.rotate(.55); kalem(330); } }));
el({ x: 1480, y: 330, s: .9, poz: 'yumruk', kim: 'bekci', arkada: () => { ctx.rotate(1.2); kalem(420); } });
kisi({ kim: 'esnaf1', x: 1740, y: 1500, s: .8, t, kolSag: { ...kolHedef(1, 60, 330), esya: () => { ctx.rotate(-1.2); olcek(.45, () => kalem(330)); } }, kolSol: { ...kolHedef(-1, -90, 60, { ters: true }), el: 'avuc' } });   // sol el alında: ters
```

```js
tezgah(c, t, { isik: [960, 500] }); fincan(300, 300, 1.2, { yerGolge: 1 }); buhar(300, 190, 160, t); cezve(660, 320, 1.1, { kopuk: .8, t }); gugum(1040, 420, 1.2); mum(1300, 420, 1.3, t); fener(1540, 60, 1.2, t);
kese(1760, 300, 1.2); ustura(330, 760, 1.1, -.2); zihgir(700, 760, 2.4, -.3, { t }); tabela('FIRIN', 1120, 620, 420, { eski: 'HAN' });
belge(1600, 780, 380, 480, .05, (w, h) => { tura(w / 2, 110, .6); for (let i = 0; i < 6; i++) satir(50, w - 50, 210 + i * 40, i + 2); });    // satir ve tura okunmayan süslemedir
```

### Mekânlar

Hepsi `cam(c, ...)` içinde, ilk seçenek kamera, ikincisi saniye. `--sayfa=d1` ile `--sayfa=d16` arasında hazır görüntüleri var.

| Çağrı | Yer |
|---|---|
| `gok(c, t, 'gece', { ufuk, ay: [x, y, r], gunes })` | Yalnız gök. Türleri: `gece gunbatimi sabah gunduz yangin kul` |
| `istanbul(c, t, 'sabah')` | Haliç, camiler, kayıklar. Türleri gökle aynı |
| `sokak(c, t, 'gece', { kacis: [x, y], ay })` | Cumbalı sokak. Türleri: `gece gunduz gunbatimi` |
| `cephe(c, t, { isik: 'gece', tabela: 'HAN', kapiAc, pencereIsik })` | Dükkân önü. `tabela` yazılmazsa BERBER yazar, `false` tabelasız |
| `dukkan(c, t, { mod: 'berber', isik: 'gece', perde: 0 })` | Dükkânın içi. `mod`: `kahve berber yikik` |
| `gizliOda(c, t, { kiris: 0 })` | Mangallı loş oda |
| `saray(c, t, { gece: 1, taht: 1 })` | Çinili salon |
| `kapiIc(c, t, { ac, vur, surgu, disari: fn })` | Kapı, içeriden. `disari` aralıkta görüneni çizer |
| `tezgah(c, t, { gece: true, isik: [x, y] })` | Yukarıdan ahşap tezgâh |
| `kayikhane(c, t, 0)` | Kızakta tekne. Son sayı yangın 0 ila 1 |

`dukkan` içindeki kirişte kahveci filminin sözü yazar. Kendi sözünüz için ilk çekim dosyasına `KURAL.splice(0, 2, 'BİRİNCİ', 'İKİNCİ')` yazın ya da `kiris: 0` verin.

Mekân parçaları:

```js
tahtaDuvar(-200, 2120, -100, 860, '#4b2a1c', '#23100a', 9, 120); pencere(200, 240, 220, 300, '#26346e'); raf(560, 420, 5, .36); kiris(1420, 200, 620, 1); ocak(1420, 860, .9, t, { ates: 1 });
perde(80, 420, 620, 980, t, .2); mangal2(760, 900, .8, t); tahtOsm(1800, 1040, .5); column(1240, 1040, 90, 420, { broken: false }); cami(960, 300, .6, '#2a1c3a', 2); evler(1700, 2100, () => 860, 5, '#3a2a4a', '#20162c', '#ffc766', 60); kayik(1050, 960, .8, t);
```

### Işık, hava, geçiş

```js
ctx.fillStyle = vgrad(0, 1080, [[0, '#141a33'], [1, '#2a1a2a']]); ctx.fillRect(0, 0, W, H); huzme(1500, 100, 1100, 7, '#ffd9a0', .25, t, 2.4, .9); glow(1500, 100, 500, '#ffb74a', .5);
pools(4, 6, [200, 100, 1500, 500], '#ffb56a', .08); alev(300, 700, 900, 260, t, 3); flame(960, 900, 160, t); buhar(1200, 900, 220, t, .5); golge(1500, 920, 140);
specks(2, 30, t, 'ember', { box: [200, 300, 800, 700] }); specks(5, 30, t, 'dust'); bant2(ss(0, .5, lt)); karart(ss(dur - .3, dur, lt));       // bant2: sinema bantları, karart: siyaha iniş
```

- `specks` türleri: `ember` kıvılcım, `dust` toz, `ash` kül, `snow` kar.
- `siluet('#0b0f20', fn)` şekli tek renge çevirir, `sepya(fn, t)` hatıra görüntüsü yapar.

```js
cam(c, () => { gok(c, t, 'gunbatimi', { ufuk: 860 }); mountain(500, 860, 900, 420, '#4a2f4a', '#6a4458'); siluet('#1a1020', () => { kisi({ kim: 'yeniceri', x: 1200, y: 960, s: .7, t, yuru: t * 6 }); mizrak(1420, 960, 620, { sancak: 180, t }); }); });
cloudBand(-40, t, '#2a1c3a', '#1a1228'); flames(1500, 1900, 1080, 160, t, 2);       // cloudBand: üstten sarkan bulut, flames: düz tabanlı alev sırası (dekor için)
```

```js
sepya(() => { cam(c, () => { istanbul(c, t, 'gunduz'); cocuk({ x: 960, y: 1000, s: 1, t, yuz: 'mutlu' }); }); }, t);
kirmiziDaire(960, 640, 220, 240, eo((lt - .3) / .5));
```

### Yazı

Bir karede en çok iki yazı. En küçük 44 px, en az 0,8 sn ekranda, yüzün üstüne gelmez. Hazır boylar bu sınırın üstündedir; `kunye` de 44 px yazar, `{ size: 60 }` ile büyür. Küçük alt satır ana yazının yarısı kadardır (`yazi` ve `okluAd` içinde .46, `etiket` içinde .62, `nameCard` içinde .36). Okunması gereken bir alt satır varsa `size` en az 96 olsun, `nameCard` için 124. `k` giriştir ve 0'dan 1'e çıkar: `pop(lt, .4)` yazıyı .4. saniyede getirir.

```js
istanbul(c, t, 'gece'); okluAd('BABAN', 'fener ustası', 420, 260, [700, 420], pop(lt, .3, .5), { size: 96 });   // ad, küçük açıklama, okun hedefi
kunye('İSTANBUL · GECE', pop(lt, .2)); yazi('Sessiz ol.', 1400, 300, pop(lt, .5), { size: 72, fill: '#ffd45e' }); balon(['Kim var', 'orada?'], 1300, 640, 1080, 800, pop(lt, .7));
stamp('YASAK', 520, 760, pop(lt, .9), { size: 90 }); txt('düz yazı', 960, 1000, { font: '800 44px Round', fill: '#ffffff' });
```

Yazı tipleri: `Slab` (başlık, 800 ve 900), `Round` (etiket, 800 ve 900), `Ital` (italik 600), `Hand` (el yazısı 700). Diğer yardımcılar: `etiket` (beyaz kart), `nameCard`, `arrow`, `xMark`, `patla`, `toz`, `parilti`, `hizCizgi`, `bordur`, `paperCard`, `spark`, `bolumKarti`.

```js
ctx.fillStyle = '#3a2a4a'; ctx.fillRect(0, 0, W, H); etiket('USTA', 'fenerci', 260, 200, 1); nameCard('SEN', '(yine)', 640, 200, 1); xMark(1000, 200, 80, pop(lt, .2)); patla(1300, 200, 120, .3); toz(1600, 240, 140, .4); spark(1800, 200, 60, .5);
arrow([[200, 500], [320, 420], [460, 420], [560, 520]], pop(lt, .2)); parilti(760, 480, 80, .5); hizCizgi(1200, 480, 260, 90); bordur(1300, 1800, 440, 70); paperCard(200, 640, 420, 300);
```

### Kendi çiziminiz

Yol önce kurulur, sonra boyanır. `cel(yol, açık, koyu, dx, dy)`: şeklin (dx, dy) kadar kaydırılmış kopyası aydınlık kalır, dışarıda kalan ince dilim gölge olur. Işık sağdaysa `dx` artı, yukarıdaysa `dy` eksi. `ink(yol, renk, { shade: fn })` gölgesiz boyar, `shade` içine çizilenler şeklin dışına taşmaz.

```js
ctx.fillStyle = '#c9b48c'; ctx.fillRect(0, 0, W, H);
cel(P_smooth([[300, 300], [500, 240], [620, 420], [480, 620], [280, 560]], .5), '#b5402f', '#7f2619', 26, 0, { shade: () => line([[340, 380], [460, 400], [560, 470]], 5, rgba(OL, .4)) });   // yumuşak şekil
ink(P_rr(760, 280, 220, 320, 24), PAL.altin); cel(P_ell(1160, 440, 110, 150), PAL.turkuaz, PAL.turkuazSh, 20, 0); cel(P_poly([[1340, 600], [1440, 260], [1540, 600]]), PAL.celik, PAL.celikSh, 14, 0);
cel(P_seg([1640, 280], [1760, 600], 60, 40, 12), PAL.ahsap, PAL.ahsapSh, 10, 0); cel(P_limb([300, 780], [620, 860], 40, 22), PAL.deri, PAL.deriSh, 0, 8); taper([[760, 800], [900, 760], [1060, 820]], 22);
```

Renkler: `PAL` listesi `src/kit.js` ve `src/isik.js` içinde. `mixc(a, b, k)` iki rengi karıştırır, `rgba(renk, saydamlık)` saydam yapar.

## 9. Yeni kahraman, mekân, eşya

`src/` klasörüne dokunmayın. Yeni her şey filmin `cekimler/` klasörüne yazılır. Çalışan örnek: [filmler/_sablon/cekimler/b0_kahraman.js](filmler/_sablon/cekimler/b0_kahraman.js).

**Kahraman** sekiz kayıtla eklenir. Hepsi aynı adı taşır:

| Kayıt | Ne için |
|---|---|
| `PORTRE.ad = { ten, sac, biyik, sakal, basi, giy, renk, goz, kas, iri, yuz }` | Büyük yüz |
| `KISI.ad = { ten, sac, sacHi, biyik, sakal, kask, giy, renk, gen, boy, kasKal, ense, yuz }` | Tam boy |
| `TEN.ad`, `YEN.ad` | El ve kol rengi |
| `BASLIK.ad`, `GIYSI.ad` | Büyük yüzün başlığı ve giysisi (çizen fonksiyon) |
| `KBASLIK.ad`, `KGIYSI.ad` | Tam boyun başlığı ve giysisi (çizen fonksiyon) |

**Aynı kişi iki yerde aynı görünsün.** Ten, saç, bıyık ve sakalı bir kez yazıp iki kayda da dağıtın. Değerlerin adları ikisinde de aynıdır:

| Alan | Değerler | İkisi arasındaki fark |
|---|---|---|
| `ten` | `[açık, gölge, parlak]` | Tam boy ilk ikisini kullanır. Aynı üçlüyü `TEN.ad` için de verin |
| `biyik` | `yok tuy ince dolgun pala uzun` | Fark yok. `tuy` yeni terlemiş bıyık, `pala` uçları yukarı kıvrık, `uzun` uçları çeneye iner |
| `sakal` | `yok kirli kisa dolgun sivri uzun pis` | `kirli` hafif bir gölge, `sivri` yalnız çenede. `pis` (dağınık) büyük yüzde `dolgun` gibi çizilir |
| `sac` | Renk | Bıyık, sakal ve kaş da bu renktedir. `sacHi` tam boydaki parlak tel, yazılmazsa `sac` renginden çıkar |
| `basi` ve `kask` | `sariksi sarik sorguc takke kel kukulet` ikisinde de var | Yeniçeri börkü büyük yüzde `bork`, tam boyda `bork2`. Açık saç büyük yüzde `sac`, tam boyda `null` |
| `giy` | `cubbe` ikisinde de var | Öbürlerinin karşılığı: `cepken` ile `esnaf`, `kurklu` ile `kaftan`, `dolama` ile `yeniceri`, `pelerin` ile `pelerinli` (önce büyük yüz) |
| `iri` ve `gen` | 1 normal | Omuz genişliği: büyük yüzde `iri`, tam boyda `gen`. Aynı sayıyı verin |
| `kas` ve `kasKal` | 14 ila 20, tam boyda 12 | Kaş kalınlığı: büyük yüzde `kas`, tam boyda `kasKal` |
| `ense` | `false` | Yalnız tam boyda: enseden saç görünmez. Kısa saçlı erkek, asker, şapkalı kişi |

Listede olmayan bir değer hata vermez, yalnız hiç çizilmez. Yazdıktan sonra iki yüze yan yana bakın.

```js
const YUZ = { ten: ['#c98f62', '#9b633d', '#dda97b'], sac: '#5a3a24', biyik: 'pala', sakal: 'sivri' }, YESIL = ['#3f6d52', '#284a37'];
PORTRE.usta = { ...YUZ, basi: 'takke', giy: 'cepken', renk: YESIL, goz: '#4a2c18', kas: 16 }; KISI.usta = { ...YUZ, kask: 'takke', giy: 'esnaf', renk: YESIL, ense: false }; TEN.usta = YUZ.ten; YEN.usta = YESIL;
portre({ kim: 'usta', x: 520, y: 800, s: 1.3, t }); golge(1150, 1010, 120); kisi({ kim: 'usta', x: 1150, y: 1010, s: .85, t }); el({ x: 1600, y: 420, s: 1, kim: 'usta', poz: 'avuc' });
```

- Kahramanı üç şey tanıtır: başlığın dış çizgisi, bir parlak renk, elindeki eşya. Siyah siluet hâlinde de tanınmalı.
- Hazır karakterlere yeni renk verip geçmeyin. En az yüz, başlık ve giysi yeni olsun.
- `SAYFA.kahraman = t => {…}` sayfasında yüzü düz, ışıkta, tam boy ve eşyasıyla yan yana görün.

**Yüz ayrıntıları: `yuz(K)`.** `PORTRE.ad` ve `KISI.ad` içine isteğe bağlı bir fonksiyon. Yüzün, bıyığın ve sakalın üstüne, başlığın altına çizilir. Kirpik, dudak, kırışık, yara, çil, gözlük, boyalı yüz buraya yazılır. `K` içindeki noktalar yüzün dönüşünü zaten içerir, siz eklemeyin:

| `K` alanı | Ne | Büyük yüzde | Tam boyda |
|---|---|---|---|
| `goz` | İki göz merkezi `[[x, y], [x, y]]`, önce izleyicinin solu | (−24, −236) ve (87, −236) | (−32, 90) ve (32, 90) |
| `gozEn` | Gözlerin yarı genişliği `[sol, sağ]` | 31 ve 21 (yüz yana döndüğü için) | 17 ve 17 |
| `kirp` | Göz kapağı: 0 açık, 1 kapalı | aynı | aynı |
| `agiz` | Ağzın merkezi `[x, y]` | (44, −132) | (0, 153) |
| `agizCizgi` | Kapalı ağzın üç noktası: sol köşe, orta, sağ köşe. Ağız açıkken ve `sirit` ifadesinde `null` | aynı | aynı |
| `agizAc` | Açık ağzın ölçüsü, kapalıyken 0 | Ağız `agiz` noktasından bu kadar aşağı iner (en çok 38), 12 yukarı çıkar, yarı genişliği 36 | Elipsin dikey yarıçapı (en çok 20), merkezi `y + agizAc * .35`, yarı genişliği 17 |
| `fx` | Yüzün yana kayması. Alın ve yanak çizgilerine bunu ekleyin | en çok ±15 | en çok ±13 |
| `f`, `t`, `bak`, `kas`, `P`, `C`, `o` | Başlığın kayması, saniye, bakış, kaş, kayıt, ten (`C.sk`, `C.sh`), çağrının seçenekleri | aynı | aynı |

Yüzün sınırları. Büyük yüz: alın y −330, burun ucu (78, −186), çene y −60, x −118 ile 118. Tam boy: tepe y 6, kaş y 65 ila 74, çene y 190, x −70 ile 70. Ölçüyü `gozEn` ile çarparsanız aynı fonksiyon iki yüzde de çalışır:

```js
const ayrinti = ({ goz, gozEn, kirp, agizCizgi, agiz, agizAc }) => {
  goz.forEach(([x, y], i) => { const w = gozEn[i], sg = i ? 1 : -1, a = 1 - 1.6 * kirp; if (kirp > .7) line([[x - w, y], [x, y + w * .22], [x + w, y]], 4.4, OL); for (const q of w < gozEn[0] ? [.5] : [.62, 1]) line([[x + sg * w * q, y - w * .30 * a], [x + sg * w * (q + .34), y - w * .72 * a]], 3.4, OL, false); });       // kirpik
  if (agizCizgi) { const [A, M, B] = agizCizgi, h = (B[0] - A[0]) * .13; ink(P_smooth([A, [M[0], M[1] - h], B, [M[0], M[1] + h * 1.3]], .5), '#b9504a', { noStroke: true }); line(agizCizgi, 3, '#6d231f'); }              // dudak, ağız kapalı
  else if (agizAc && gozEn[0] > 20) { const [x, y] = agiz, h = agizAc; ink(P_smooth([[x - 40, y - 5], [x - 6, y - 14], [x + 36, y - 6], [x + 32, y + h * .6], [x + 2, y + h + 2], [x - 30, y + h * .6]], .5), null, { col: '#b9504a', lw: 8 }); }      // açık, büyük yüz
  else if (agizAc) ink(P_ell(agiz[0], agiz[1] + agizAc * .35, 18, agizAc + 1), null, { col: '#b9504a', lw: 4.6 });                                                                                                                                     // açık, tam boy
  const [gx, gy] = goz[0], w = gozEn[0]; line([[gx - w * .5, gy + w * 1.1], [gx - w * .1, gy + w * 2.3]], 4, '#9c4a36'); };                                                                                              // yanakta yara izi
const Y2 = { ten: ['#dba47a', '#b57b52', '#efc39a'], sac: '#5a3524', biyik: 'yok', sakal: 'yok', yuz: ayrinti };
PORTRE.gezgin = { ...Y2, basi: 'yazma', giy: 'cubbe', renk: ['#7a4a86', '#55305f'], goz: '#3f5a34', kas: 9, iri: .86 }; KISI.gezgin = { ...Y2, kask: 'yazma', giy: 'cubbe', renk: ['#7a4a86', '#55305f'], gen: .86, kasKal: 7, ense: false };
BASLIK.yazma = (K, C, t, f) => { cel(P_smooth([[-120, -52], [-156, -170], [-158, -320], [-104, -430], [10, -466], [112, -424], [146, -326], [140, -200], [100, -66], [106, -190], [110, -300], [80, -366], [0, -384], [-78, -362], [-108, -290], [-112, -170]], .45), '#f0e6d2', '#c9baa0', 26, 0); for (let i = 0; i < 7; i++) ink(P_ell(-84 + i * 29, -362 - 20 * Math.sin(i / 6 * Math.PI), 8, 8), i % 2 ? '#e0a53a' : '#c23b2e', { lw: 2.6 }); };
KBASLIK.yazma = (P, t, f) => { cel(P_smooth([[-70 + f, 176], [-86 + f, 90], [-78 + f, 10], [-38 + f, -30], [38 + f, -30], [78 + f, 10], [86 + f, 90], [70 + f, 176], [68 + f, 96], [56 + f, 44], [f, 24], [-56 + f, 44], [-68 + f, 96]], .45), '#f0e6d2', '#c9baa0', 16, 0); for (let i = -3; i <= 3; i++) ink(P_ell(i * 18 + f, 34 + Math.abs(i) * 3.6, 5.5, 5.5), i % 2 ? '#e0a53a' : '#c23b2e', { lw: 2.4 }); };
isik2({ ...ISIK.gunduz, w: 9 }, () => portre({ kim: 'gezgin', x: 560, y: 820, s: 1.35, t, agiz: 'gulus', kas: -.1 })); golge(1360, 1016, 110); kisi({ kim: 'gezgin', x: 1360, y: 1010, s: .92, t, agiz: 'gulus', bak: [-.6, 0] });
```

Kapalı gözün (`kirp: 1`) kitteki çizgisi incedir. Uyuyan ya da gözünü uzun kapatan yüzde yukarıdaki gibi kapak çizgisi ekleyin.

Kitte hazır kadın karakter ve kadın saçı yok; yukarıdaki gibi başlık, ince kaş, dar omuz ve kirpikle kurulur.

**Eşya.** Çekimin üstünde durduğu eşyayı kitten almayın, kendiniz büyük ve ayrıntılı çizin. (0, 0) tutulan yer olsun, `olcek(s, ...)` ile büyüsün. Işık veren eşyanın parlamasını ayrı bir fonksiyona koyun ki koldan önce çizebilin (`b_hale` ve `b_fener` böyle).

**Mekân.** Uzaktan yakına katman yazın, her katman `para(c, derinlik, ...)` içinde. Dünya x −300 ile 2300 arası dolu olsun, kamera kayınca kenar görünmesin. Örnek: `b_mahalle` ve `b_oda`.

Tarihî bir kahramanda kıyafet, eşya ve yapı o döneme ait olmalı. Emin olmadığınız ayrıntıyı `KAYNAKLAR.md` dosyasına yazın.

## 10. Ses

- Kahveci filminde müzik, efekt ve miks ayrı betiklerde: `filmler/kahveci/ses/muzik.py`, `efekt.py`, `miks.py`. Yeni filmde şablondaki tek dosya yeter: `ses/ses_yap.py`.
- **Yeni filmde yalnız `ses_yap.py` dosyasının başındaki "BURASI DEĞİŞİR" bloğu değişir.** Bir an dört türlü yazılır: `'gece'` (`plan.js` içindeki `SOZ` adı), `'c5'` (5. çekimin başı), `'k6'` (6 numaralı kelime), `'3.25'` (saniye). Sonuna saniye eklenir: `'c2+.19'`.
- **`BOLUM`** müziğin dönüm noktalarıdır. Soldaki adlar kalır, sağa kendi anlarınızı yazarsınız:

| Satır | Ne olur | Şablonda |
|---|---|---|
| `vurus` | Ad çakılır, davul ve hızlı müzik girer | `'ad'` |
| `darbe` | Kancanın ikinci büyük vuruşu; müziğin hızı ikisinin arasından çıkar | `'c2+.19'` |
| `durus` | Hızlı müzik susar, tehlikenin alt sesi başlar | `'c5'` |
| `gerilim` | Tehlikenin içindeki tek kalın davul | `'gece'` |
| `sabah` | Yavaş ve sıcak müzik başlar, filmin sonuna kadar sürer | `'c8'` |
| `son` | Sıcak bölümün ilk akoru | `'bebeksin'` |
| `karanlik` | Uzun filmde sonradan gelen tehlike bölümleri: `[('c14', 'c18')]` | `[]` |

- `darbe`, `durus`, `gerilim` ve `son` satırına `None` yazılırsa o parça çalınmaz. Bir ad `plan.js` içinde yoksa betik durur, yanlış satırları ve `plan.js` içindeki bütün adları ve çekimleri yazar.
- **Süre:** sıcak müzik filmin sonuna kadar kendisi uzar: dört akorluk bir ezgi döner, bir turda dolu, bir turda seyrek çalar, `karanlik` bölümlerde susar. 40 saniyeye kadar bu yeter. 90 saniyede de boşluk bırakmaz ama aynı ezgi yaklaşık 13 saniyede bir geri gelir; uzun filmde `karanlik` ile en az bir iki kez bölün ya da betikteki `ninni` içine yeni akor ekleyin. Kovalamaca ve savaş gibi ikinci bir hızlı bölüm için hazır müzik yok, onu yazmak gerekir.
- **`EFEKT`** listesinde saniye yazılmaz, olay kelimeye ya da çekime bağlanır: `('cak', 'ad', 0, 1.3, 0)`. Metin değişince ses de kayar. Olmayan bir ada ya da çekime bağlı efekt atlanır, betik atladığı satırları yazar. Ama 3. çekimin sahnesi değiştiyse eski ayak sesleri orada kalır; listeyi baştan sona kendi görüntünüze göre okuyun.
- Efektler kısa ve tonludur. Hışırtı, rüzgâr, savurma sesi ve uzun gürültü yok. Çan en çok bir kez.
- Kancada büyük vuruşlara davul da eşlik eder. Müzik üç bölümdür: hızlı kanca, tehdidin alt sesi, sıcak bitiş.
- Tehditte ses azalır. En etkili an, sesin kesildiği andır.
- Hedef yükseklik seslendirmeli filmde −14 LUFS, seslendirmesiz filmde −16 LUFS, tepe −1 dB'nin altında. Betik bunu kendisi ayarlar.

## 11. Sık yapılan hatalar

| Ne görürsünüz | Neden | Çözüm |
|---|---|---|
| Film açılmıyor, "SOZ… ama metinde N kelime var" | Metin değişti, sıralar eski | `zamanla.py` çıktısındaki sıraları `plan.js` içine yazın |
| Ad yanlış kelimede çakılıyor | `SOZ` sınır içinde ama yanlış kelimede | `--subs` ile kareye bakın, altta söylenen kelimeler yazar |
| Film sessiz, ne anlatıldığı anlaşılmıyor | Henüz seslendirme yok | `node render.mjs --film=<film-adi> --altyazi` cümleleri altta okunur boyda yazar. `--check` ile de çalışır; alttaki yazılarla çakışmadığına bakın |
| Müzik yanlış yerde değişiyor ya da "BOLUM bloğu bu filme uymuyor" | `ses_yap.py` şablonun anlarına bağlı kaldı | Dosyanın başındaki `BOLUM` satırlarına kendi `SOZ` adlarınızı ve çekimlerinizi yazın (10. bölüm) |
| Render "bu ses şablonun sesi" diyor | `ses_yap.py` bu film için çalıştırılmadı | Çalıştırın, sonra videoyu yeniden alın |
| Sarı alev ya da krem kumaş yeşile kayıyor | Üstüne `glow` geldi | Önce `glow`, sonra figür, en son alev. Kâğıtta `glow(…, 'soft-light')` |
| Karakter mekâna yapıştırılmış gibi | Işıksız çizildi ya da kenar ışığı ters yanda | `isik2`, `yon` ışığın geldiği yan |
| Figür görünmüyor, kare karışıyor | `isik2` içinde `bulanik` ya da `duvarGolge` var | Arka arkaya çağırın |
| Oyuncak gibi duran figür | Kollar düz, gövde dik | `kolHedef` ile elleri işe koyun, `don` ve `egik` verin |
| Kalkan kol yüzü kapatıyor | Dirsek içeri kırıldı | `kolHedef(…, { ters: true })` |
| Uzak çekimde sakal başka, yakında başka | `PORTRE` ve `KISI` ayrı değer almış | Ten, saç, bıyık, sakalı tek yerde yazıp ikisine dağıtın (9. bölüm) |
| Yakın çekimde şaşkınlık okunmuyor | `saskin` küçük kalıyor | `iriGoz` |
| Kol tahta gibi | Kareden geçen uzun düz kol | Manşet ekleyin, kolu eşyanın arkasına alın, kadrajı daraltın |
| Yazı şapkaya ya da yüze değiyor | Kamera yaklaşırken figür büyüdü, yazı yerinde kaldı | Yazıyı çekimin **son** karesine göre yerleştirin |
| Aynı saniye farklı resim veriyor | `Math.random` ya da kareler arası değişken | `hash(n)` ve `t` |
| `--ayni` "FARKLI!" diyor ama iki bayt sayısı neredeyse aynı | Kodda `Math.random` ya da kareler arası değişken yoksa: tarayıcı ilk çizimde birkaç pikseli farklı yumuşatıyor olabilir | Önce o ikisini arayın. Yoksa ve fark birkaç on baytsa o kareyi iki kez `--check` ile alıp gözle karşılaştırın |
| Kenarda boşluk | Mekân dar çizildi | Dünya x −300 ila 2300 dolu olsun |

Bilinen sınırlar: yüzler çok yakın çekimde basit kalır, konuşurken dudak eşlemesi yok, tam boy figür yalnız koşarken (`kosan`) ve at üstünde yandan görünür, yandan yürüyen kişi yok, eller dört duruş ve bir tutuş bilir. Senaryoyu bunlara göre kurun.

## 12. Render'dan önce

- [ ] `--check` ile her çekimin başına, kelimesine ve sonuna tam boy karede baktım.
- [ ] İlk iki saniyede isim, karakterin gelişi, vuruş ve en az iki kesme var.
- [ ] Bütün yüzler ışıkta, kenar ışığı doğru yanda.
- [ ] Havada duran parça, kesik kol, boş köşe yok.
- [ ] Yazılar yüzün üstünde değil, Türkçe harfler doğru.
- [ ] Bir saniyede üçten fazla parlama yok.
- [ ] `ses_yap.py` son metinle çalıştırıldı, `ses/miks.mp3` yeni.
