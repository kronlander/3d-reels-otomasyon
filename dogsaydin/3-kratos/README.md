# 3. stil: boya (Kratos)

![Filmin 25 çekiminden birer kare](ornek/kareler.jpg)

Bu klasörde "Kratos olarak doğsaydın" filminin bütün kodu var: 1 dakika, 25 çekim, 1454 kare. Bitmiş hali: [ornek/kratos.mp4](ornek/kratos.mp4).

Hazır resim yok, resim üreten yapay zekâ da yok. Her kareyi Python hesaplıyor: arka planı fırça darbeleriyle boyuyor, karakteri mürekkep çizgiyle çiziyor,
sonra ışığı, ateşi ve film grenini ekliyor. Film 1920×1080, saniyede 24 kare.

**Kendi filminizi yapacaksanız** bu sayfayı baştan sona okumanız gerekmez. Yeni film [filmler/_sablon/](filmler/_sablon/) klasörünün kopyasıyla başlar,
nasıl çizileceğini [MOTOR_REHBERI.md](MOTOR_REHBERI.md) anlatır. Buradaki film, bitmiş bir örnek olarak duruyor.

## Kurulum

Adımlar [ana sayfada](../README.md#kurulum): Python 3.12, ffmpeg ve bir kez çalışan kurulum satırı.
Aşağıdaki komutlar bu klasörde (`3-kratos/`) çalışır. `python` yazan yerde paketin kendi Python'unu kullanın (Windows'ta `..\.venv\Scripts\python`).

## Komutlar

| Ne yapmak istiyorsunuz | Komut |
|---|---|
| Tek kareye bakmak (2 numaralı çekimin 30. karesi) | `python tools/still.py k2 30` |
| Hareketi tek sayfada görmek (her 6. kare) | `python tools/still.py k2 --strip 0:47:6` |
| Bütün filmi hızlı denemek: her 4. kare, yarı boy, sesli | `python tools/film.py --onizleme` |
| Yalnız kancayı çizmek (ilk 8 çekim, 21 saniye) | `python tools/film.py --part kanca` |
| Bütün filmi çizmek ve sesle birleştirmek | `python tools/film.py` |
| Bir çekimi yeniden çizip filmi tazelemek | `python tools/film.py --only k2 --assemble` |
| Anlatılan cümleyi ekranın altına yazmak | `python tools/film.py --altyazi` |
| Yeni bir filme başlamak (şablonu kopyalar) | `python tools/yeni.py benim-filmim` |
| Dosyayı küçültmek (film greni dosyayı büyütür: 18 saniye yaklaşık 100 MB) | `python tools/film.py --assemble --crf 20` |
| Hangi çekim hangi kelimede başlıyor | `python filmler/kratos/kr/zaman.py` |

Resimler `filmler/kratos/qa/`, videolar `filmler/kratos/out/` klasörüne yazılır. Bitmiş film `filmler/kratos/out/kratos.mp4` olur.
Başka bir film için komutun sonuna adını ekleyin: `python tools/still.py k1 12 --film _sablon`.

- **Yarıda kesilirse** aynı komutu yeniden verin. Biten çekimler durur, kaldığı yerden sürer.
- **Bilgisayar zorlanırsa** `--jobs 2` ekleyin. Aynı anda çalışan işçi sayısını azaltır. Yazmazsanız bilgisayarınıza göre seçilir.
- **Bir çizimi değiştirdiyseniz** yine aynı komutu verin. Araç hangi çekimin değiştiğine bakar, yalnız onu yeniden çizer ve bunu ekrana yazar. Bütün çekimlerin kullandığı bir dosya değiştiyse hepsi yeniden çizilir.
- **Resim yine de eski görünüyorsa** `python tools/still.py k2 30 --temiz` deyin. Pahalı arka planlar `cache/` klasöründe saklanır; bu, o çekiminkileri siler ve yeniden çizer.

### Ne kadar sürüyor?

Süreleri 12 çekirdekli (24 iş parçacıklı), 64 GB bellekli bir Windows dizüstünde ölçtük; bilgisayar o sırada boştu. Eski bir bilgisayarda daha uzun sürer.

| İş | Süre |
|---|---|
| Bütün film, ilk kez, 10 işçiyle (`python tools/film.py`) | yaklaşık 8 dakika. Sesle birleştirmek bunun içinde |
| Yalnız kanca, ilk kez | yaklaşık 2,5 dakika |
| Bütün filmi hızlı denemek, arka planlar hazırken | 1 dakika 45 saniye |
| Tek çekimi yeniden çizip filmi tazelemek (k2; k7 de birlikte yenilenir) | 1 dakika 15 saniye |
| Tek kareye bakmak, arka plan hazırken | 2 saniye |

Çekimler aynı anda çizilir ([tools/havuz.py](tools/havuz.py)): biri arka planını hazırlarken öbürleri kare çizer. Bu yüzden ilk çekimin bitmesi bir dakikayı bulur, sonra birbiri ardına biterler.
Her işçi 1 GB kadar bellek kullanır, bellek az ise işçi sayısı kendiliğinden azalır. Saklanan resimler ve çekim videoları diskte yaklaşık 3 GB yer tutar.

## Bir kare nasıl oluşuyor?

![Aynı karenin altı adımı](ornek/katmanlar.jpg)

Resimdeki sıra 2 numaralı çekimden. Kodu [filmler/kratos/kshots/k2.py](filmler/kratos/kshots/k2.py) dosyasında.

1. **Boyanmış arka plan.** Önce kaba bir resim hazırlanır, sonra binlerce küçük fırça darbesiyle üstünden geçilir. Kenarlar biraz kayar, renk biraz oynar; guaş boya
   gibi görünür. Bir kez yapılır ve saklanır. Dosyalar: [motor/paint.py](motor/paint.py), bulutlar için [motor/clouds.py](motor/clouds.py).
2. **Üç boyutlu kafa.** Yüz düz bir çizim değil: arkasında basit bir üç boyutlu kabuk var. Göz, kaş, ağız bu kabuğun üstüne yerleştirilir; kafa dönünce hepsi doğru yere gider.
   Dosya: [motor/head3.py](motor/head3.py). El için ayrı bir model var: [motor/el3b.py](motor/el3b.py).
3. **Düz renk ve mürekkep.** Kabuğun üstü düz renkle dolar, kenarlara mürekkep çizgi çekilir. Çizginin kalınlığı değişir: ortada kalın, uçlarda ince, hafif titrek. Elle çizilmiş gibi durmasının sebebi bu.
   Dosyalar: [motor/ink.py](motor/ink.py), [motor/karakter.py](motor/karakter.py), [motor/kit.py](motor/kit.py). Kratos'un kendisi: [kr/kratos.py](filmler/kratos/kr/kratos.py).
4. **Işık.** Işığın geldiği yön seçilir. Kabuk sayesinde yüzün hangi yanı aydınlık, hangi yanı gölge belli olur. Gölge yumuşak geçmez, keskin bir sınırla biter. Işık tarafındaki kenara ince, parlak bir çizgi gelir (kenar ışığı).
5. **Hava.** Ateş, köz, kül, kar, sis, duman, yıldırım. Dosyalar: [motor/fx_fire.py](motor/fx_fire.py), [motor/fx_air.py](motor/fx_air.py), [motor/fx_break.py](motor/fx_break.py), [motor/bolt.py](motor/bolt.py).
6. **Bitiş.** Parlak yerler hafifçe taşar, köşeler kararır, en üste film greni düşer. Bütün çekimler aynı bitişten geçer; filmi tek elden çıkmış gibi gösteren adım budur. Dosya: [motor/comp.py](motor/comp.py), `finish` işlevi.

Bunlara iki şey daha eklenir:

- **Kamera.** Arka plan, karakter ve öndeki parçalar ayrı katmanlardır, farklı hızda kayar. Kamera hiç durmaz, ama yavaş gider.
- **Yazı.** İsim kartı, yaş sayacı ve kapanış yazısı [kr/ust.py](filmler/kratos/kr/ust.py) içinde. İsmin altındaki kırmızı fırça darbesini [motor/sumi.py](motor/sumi.py) kıl kıl hesaplar.

Zaman da elle yazılmaz. Her çekim bir kelimede başlar, efektler ve hareketler kelimelere bağlıdır ([kr/zaman.py](filmler/kratos/kr/zaman.py)). Kelimelerin saniyeleri [ses/zaman.json](filmler/kratos/ses/zaman.json) dosyasından gelir. Aynı metni daha yavaş ya da hızlı okursanız kesmeler yeni yerine kayar. Metin değişirse `kr/zaman.py` ve çekimlerdeki kelimeleri de değiştirmek gerekir.

## 25 çekim

"Kare" sütunu çekimin uzunluğudur; 24 kare bir saniyedir. Çekimin kendisi `kshots/` içinde aynı adlı dosyadadır (k1 için `kshots/k1.py`).
Son sütun, o çekimin `filmler/kratos/kr/` içinden kullandığı başlıca dosyalardır.

| Çekim | Kare | Söz | Ne çiziliyor | `kr/` dosyaları |
|---|---|---|---|---|
| k1 | 61 | Kratos olarak doğsaydın, | gece tapınağı, mangal ateşi, isim kartı | kratos, set_temple, set_kit, ust |
| k2 | 47 | kardeşinin izlerini kendi derine kazırdın. | genç yüz, dövme kendi kendine çiziliyor | kratos |
| k3 | 85 | Sonra karının ve kızının külünü teninde taşırdın. | yanan köy, ten yukarıdan aşağı küle dönüyor | kratos, koy_set, koy_on, koy_duman, set_ash |
| k4 | 73 | Sonra tanrıları tek tek öldürürdün. | dağın tepesinde üç dev heykel sırayla yıkılıyor | oly_plates, oly_statue, oly_kratos |
| k5 | 78 | Ve bir gün, avucunda yine kül olacak. | karlı orman, açık avuca kül düşüyor | el_hand, el_ash, el_forest |
| k6 | 67 | Bu kez… katil sen değilsin. | yaşlı yüz, gözler "katil" kelimesinde kalkıyor | kratos |
| k7 | 24 | Ama şimdilik, | geri sarma: k6'dan k2'ye, yaş 99'dan 0'a | ust |
| k8 | 58 | Sparta'da bir bebeksin. Ne zincir var, | kalkanın içinde kaşları çatık bebek | bebek_ciz, bebek_oda, bebek_set, ust |
| k9 | 70 | ne balta. Sakal bile yok. | bebek yakından, çenesini ovuyor; solda üstü çizili üç simge | bebek_ciz, cocuk_bebek, ust |
| k10 | 70 | Kardeşin Deimos'u iki tanrı götürüyor. | duvarın ardında iki dev tanrı, aşağıdan uzanan küçük Kratos | avlu_ares, avlu_athena, avlu_el, avlu_kratos, avlu_set, avlu_sdf |
| k11 | 31 | Onun kırmızı lekelerini | anı: kardeşin yüzü, sarı ışık | cocuk_yuz |
| k12 | 50 | kendi tenine işletiyorsun. | yandan yüz, yaşlı bir el iğneyle dövme yapıyor | kratos, cocuk_igne, cocuk_yuz |
| k13 | 78 | Bir savaşta, hayatını savaş tanrısına adıyorsun. | çekicini kaldırmış kral, yırtılan gök | kratos, kral_sahne, tanri_savas, tanri_kit |
| k14 | 51 | Bir baskında gözün dönüyor. | çok yakın yüz, gözler kızarıyor | kratos, baskin_fig, baskin_set |
| k15 | 75 | Yerdekiler: karın ve kızın. | yerde yanan örtü ve tahta at, arkada Kratos'un bacakları; ölenler gösterilmiyor | esya_sahne, esya_at, esya_kumas, esya_ates, baskin_set |
| k16 | 46 | Külleri tenine yapışıyor: | kül dönerek yapışıyor, ten beyaza dönüyor | kratos, baskin_ash, baskin_fig, baskin_set |
| k17 | 54 | artık Sparta'nın Hayaletisin. | yumrukta tutuşan kılıç, kamera yüze çıkıyor | baskin_fig, baskin_kit, baskin_set |
| k18 | 30 | Ares'i öldürüyorsun. | yanan şehrin üstünde dev Ares devriliyor | dev_ares, dev_bas, dev_poz, dev_mesh, dev_hava, koy_sehir |
| k19 | 57 | Sonra babanı: Zeus'u. | Zeus yakından, şimşekler, sonra sönen ışık | tanri_zeus, oly_plates, kratos |
| k20 | 61 | Kuzeye kaçıp yeni bir aile kuruyorsun. | karlı kulübe, kapı açılıyor, içeriden ışık | zirve_ev, zirve_fig |
| k21 | 33 | O kadın ölünce, | ormanda cenaze ateşi, baba oğul arkadan | odun_set |
| k22 | 42 | avucunda yine kül var. | k5'teki el, bu kez ateş ışığında | odun_el, odun_ash, odun_bg |
| k23 | 50 | Bu kez katil sen değilsin. | k6'daki yüz, bu kez gözlerini kapatıyor | kratos, odun_bg, odun_set |
| k24 | 84 | Oğlunla onu en yüksek dağa taşıyorsun. | dev dağ, sırtta tırmanan iki küçük figür | zirve_alp, zirve_fig |
| k25 | 79 | Sırada kim doğsun? Yorumlara yaz. | zirvede kül rüzgâra bırakılıyor, kapanış yazısı | zirve_alp, zirve_fig, zirve_kul, ust |

k7 öbür çekimlerin bitmiş videosunu okur, bu yüzden en son çizilir. `tools/film.py` sırayı kendisi ayarlar.

## Ses

Paketteki karışım [ses/miks.mp3](filmler/kratos/ses/miks.mp3): anlatım, müzik ve 138 efekt. Müziği [muzik.py](filmler/kratos/ses/muzik.py), efektleri [efekt.py](filmler/kratos/ses/efekt.py) üretir; hazır ses dosyası kullanılmaz.
Anlatım sesi yalnız bu karışımın ve örnek filmin içinde var. Başka yerde kullanmayın.

**Müziği ya da efektleri değiştirdiyseniz** `python filmler/kratos/ses/miks.py` komutunu çalıştırın. Sonuç `ses/miks.wav` olur, `tools/film.py` artık onu kullanır. Yalnız müzik ve efekt içerir, anlatım yoktur. Paketteki sese dönmek için bu dosyayı silin.

**Filmi kendi sesinizle denemek isterseniz** aynı metni okuyun ve bir kopya üstünde çalışın:

1. `filmler/kratos/` klasörünü kopyalayın, kopyanın adı `kratos-sesim` olsun.
2. Kaydınızı kopyanın `ses/` klasörüne `seslendirme.mp3` adıyla koyun (`.wav` ve `.m4a` de olur).
3. Kelimelerin zamanını kayıttan çıkarın: [ses-araclari/README.md](../ses-araclari/README.md).
4. Karışımı yapın: `python filmler/kratos-sesim/ses/miks.py`
5. Hızlı deneyin: `python tools/film.py --onizleme --film kratos-sesim`. Beğenirseniz aynı komutu `--onizleme` olmadan verin.

Bu yolu gerçek bir kayıtla baştan sona denemedik. Kelime zamanlarını kaydırıp 25 çekimin hepsine baktık, bozulan çıkmadı.

Seslendirme metni: [metin.txt](filmler/kratos/metin.txt).

## Yazı tipleri

Bilgisayarınızda Impact ve Ink Free varsa (Windows 10 ve 11'de var) yazılar onlarla çizilir, film örnektekiyle aynı çıkar. Yoksa [fonts/](fonts/) klasöründeki Anton ve Caveat kullanılır; ikisi de özgür lisanslı, boyları ayarlandı. Altyazı her zaman paketteki Nunito ile yazılır.
Yalnız paketteki yazı tiplerini kullanmak için PowerShell'de önce `$env:YAZI = "paket"` yazın. Kendi filminizde bunu öneririz: her bilgisayarda aynı görünür.

## Zayıf yerler

- Yüzler yakın çekimde sade kalıyor: az kırışık, düz ten rengi. En çok k2, k6 ve k11'de belli.
- Bebeğin yattığı yün (k8, k9) yakından pirinç tanesi gibi duruyor.
- k4'te kılıçlar kadrajın altında kalıyor, yalnız ışıkları görünüyor.
- Kuzeyli Kratos'un sakalı, kafa yana dönünce yüzün fazlasını kapatıyor.
- k7'de sayı iki haneliyken "YAŞ" yazısındaki ş'nin çengeli sayının altında kalıyor.
- Kratos arkadan ya da uzaktan göründüğünde başka dosyalarda çiziliyor (`oly_kratos`, `odun_set`, `zirve_fig`). Tasarımı değiştirirseniz hepsini ayrı ayrı değiştirmeniz gerekir.
- Kod yorumlarının çoğu İngilizce. Claude için sorun değil, siz okuyacaksanız işinizi zorlaştırabilir.

## Mac ve Linux

Paketi Windows 11'de denedik, Mac ve Linux'ta denemedik. Bildiğimiz iki fark:

- Çizgileri çizen `pycairo` kütüphanesinin yalnız Windows için hazır paketi var. Mac ve Linux'ta kurulumdan önce sistemin cairo kütüphanesi gerekir (Mac: `brew install cairo pkg-config`, Ubuntu: `sudo apt install libcairo2-dev pkg-config python3-dev`).
- Hesabı hızlandıran `numba` kütüphanesinin bu sürümünün Intel işlemcili Mac'ler için hazır paketi yok. Apple işlemcili Mac'ler için var.

## Haklar ve teşekkür

- **Kratos bize ait değil.** Karakterin, isimlerin ve hikâyenin hakları oyunun sahibinde. Bu klasörü stili öğrenmek için kullanın, kendi filminizde kendi kahramanınızı çizdirin.
- **Teşekkür:** Bir filmin her karesini Python'la çizme fikrini ilk kez [DON!](https://github.com/ChetasLua/don-film) adlı filmde gördük. Buradaki motoru kendimiz yazdık; pakette o filmin kodu yok.
- Yazı tiplerinin lisansları: [Anton](fonts/LISANS-Anton-OFL.txt), [Caveat](fonts/LISANS-Caveat-OFL.txt), [Nunito](fonts/LISANS-Nunito-OFL.txt).
