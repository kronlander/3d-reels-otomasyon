# Ses araçları: her kelime kaçıncı saniyede?

Bu paketteki filmlerde kesmeler saniyeye değil **kelimeye** bağlı. "Yirmi üçüncü kelimede yeni çekim başlasın" diyoruz. Bunun için her kelimenin saniyesini bilmek gerekiyor. [zamanla.py](zamanla.py) bu saniyeleri çıkarıyor: ses varsa kayıttan, ses yoksa metinden tahmin ederek.

Komutları paketin ana klasöründe çalıştırın. `benim-filmim` yerine kendi film klasörünüzün adını yazın. Bunları Claude'a da bırakabilirsiniz: "sesim hazır, filmi sesime göre zamanla" demeniz yeter.

## Sesi nereden bulacaksınız?

| Yol | Ne yapıyorsunuz | Zamanlar |
|---|---|---|
| **1. Kendi sesiniz** | Metni telefonla ya da mikrofonla okuyup kaydediyorsunuz | kayıttan ölçülür |
| **2. Bir seslendirme programı** | Metnin tamamını yazıdan sese çeviren herhangi bir programa okutup dosyayı indiriyorsunuz | kayıttan ölçülür |
| **3. Daha ses yok** | Hiçbir şey. Film tahminî zamanla kurulur, anlatım sonra eklenir | okuma hızından tahmin |

Üçüncü yolla başlayıp sonra birinciye ya da ikinciye geçebilirsiniz.

## Ses yokken: tahmin

```text
python ses-araclari/zamanla.py 2-kahveci/filmler/benim-filmim
```

Program filmin `metin.txt` dosyasını okur, heceleri ve durakları sayar. Türkçe anlatım için saniyede 6,65 hece, noktada 0,44, virgülde 0,20, "…" işaretinde 0,60 saniye sayıyor. Ek program gerektirmez.

**Ne kadar tutuyor?** Üç filmimizin bitmiş sesiyle karşılaştırdık:

| Film | Tahmin | Bitmiş ses | Fark |
|---|---|---|---|
| Alparslan | 86,2 sn | 88,3 sn | %2 kısa |
| Kaçak kahveci | 89,5 sn | 89,0 sn | %1 uzun |
| Kratos | 52,3 sn | 59,2 sn | %12 kısa |

- Son satırdaki ses cümle aralarında daha uzun bekliyor. Tahmin her sesin huyunu bilemez.
- Toplam süre tutsa bile aradaki kelimeler kayıyor: ilk iki filmde en çok 2,3 saniye, Kratos'ta 7 saniye.
- Bu yüzden tahminle kurulan filmi bitmiş saymayın. Ses gelince zamanı yenileyin.

Sesiniz yavaşsa sayıyı küçültün. Kratos'un sesi için en yakın değer 5,7 çıktı:

```text
python ses-araclari/zamanla.py 2-kahveci/filmler/benim-filmim --hiz 5.7
```

## Ses varken: ölçüm

1. Kaydı film klasöründeki `ses/` içine **`seslendirme.mp3`** adıyla koyun (`.wav`, `.m4a`, `.ogg` ve `.flac` da olur).
2. Kaydı dinleyen kütüphaneyi bir kez kurun:

```text
python -m pip install faster-whisper
```

3. Zamanları çıkarın:

```text
python ses-araclari/zamanla.py 2-kahveci/filmler/benim-filmim --ses
```

Ana sayfadaki `.venv` kurulumunu yaptıysanız bu sayfada `python` yazan her yerde `.venv\Scripts\python` kullanın; kütüphane de oraya kurulur.

Dinleme sizin bilgisayarınızda oluyor, ses hiçbir yere gönderilmiyor. İlk kullanımda bir konuşma modeli iner (yaklaşık 500 MB); program bunu inmeden önce yazar.

Kelimelerin yazılışı her zaman `metin.txt` dosyasından gelir. Program bir kelimeyi yanlış duysa bile filmde yanlış yazı çıkmaz, yalnız o kelimenin saniyesi biraz kayar.

**Ne kadar tutuyor?** Üç filmin kaydını yeniden dinlettik, bulduğu başlangıçları filmde kullandığımız kelime zamanlarıyla karşılaştırdık:

| Model | Tipik fark | On kelimenin dokuzunda | En kötü | 90 saniyelik ses |
|---|---|---|---|---|
| `small` (kendiliğinden) | 0,05–0,07 sn | 0,16 sn'nin altında | 0,40 sn | 20–50 sn sürüyor |
| `medium` (1,5 GB) | 0,03 sn | 0,10 sn'nin altında | 0,25 sn | 1–1,5 dakika sürüyor |

- "Tipik", farkları küçükten büyüğe dizince ortada kalandır.
- Karşılaştırdığımız zamanlar da bir programdan çıktı, elle ölçülmüş kesin doğru değil.
- Aracın ayarlarını bu üç kayda bakarak yaptık ve üçü de çok temiz. Başka bir seste fark büyüyebilir. Kahvecinin sesine yankı ve uğultu ekleyip denedik: `small` modelde tipik fark 0,08, en kötüsü 0,46 saniye; `medium` modelde tipik 0,04, en kötüsü 0,61 saniye oldu.
- Süreler 24 çekirdekli bir bilgisayardan. Sizinkinde daha uzun sürebilir.

Kesmeler sözden önce geliyorsa `medium` deneyin:

```text
python ses-araclari/zamanla.py 2-kahveci/filmler/benim-filmim --ses --model medium
```

## Kayıt için dört öğüt

1. **Bütün metni tek seferde okuyun.** Cümle cümle kaydederseniz ton ve hız her parçada değişir, ekleme belli olur. Seslendirme programında da metnin tamamını tek işte verin.
2. **Takılırsanız durun, o cümleyi baştan okuyun,** sonra hatalı olanı kesin. Dosyada her cümle bir kez kalsın. Yoksa kelimeler kayar.
3. **Metni aynen okuyun.** Okurken cümleyi değiştirdiyseniz `metin.txt` dosyasını da değiştirin.
4. **Sessiz bir oda yeter.** Müziği siz eklemeyin, film kendi müziğini yapıyor.

## Kullanmadan önce dinleyin

Zamanlamayı bağlamadan önce kaydı baştan sona bir kez kulağınızla dinleyin. Program kelimeyi doğru tanıyor diye doğru okunmuş olmuyor. Şunlara bakın:

- Özel adlar doğru okunmuş mu?
- Kelime sonları duyuluyor mu? ("satardın" sonundaki n gibi)
- Soru cümlesi soru gibi mi bitiyor?
- Uzun durak istediğiniz yerde mi?

Sorun varsa önce sesi düzeltin. Sonradan değişen ses bütün işi yeniden zamanlatır.

## Çıkan zaman filmi nasıl yönetiyor?

Program her kelimenin yanına numarasını yazar:

```text
  0.10–  4.66  Osmanlı'da[0] kahveci[1] olarak[2] doğsaydın,[3] bir[4] fincan[5] …
```

| Film türü | Zaman dosyası | Kesmeler nerede |
|---|---|---|
| JavaScript (1. ve 2. stil) | `zaman.js` | `plan.js`: her çekim bir kelime numarasına bağlı |
| Python (3. stil) | `ses/zaman.json` | `kr/zaman.py`: her çekim `metin.txt` içindeki bir satırın bir kelimesine bağlı |

Çekim, bağlı olduğu kelimeden yaklaşık 0,1 saniye önce başlar. Göz yeni görüntüyü görür, kulak hemen ardından sözü duyar.

`zaman.js` ve `zaman.json` dosyalarını elle değiştirmeyin, her çalıştırmada yeniden yazılır. Örnek filmlerin klasöründe de bu programı çalıştırmayın; oradaki zamanlar bitmiş sesten ölçüldü, üstüne yazılır.

## Ses değişince ne yapmalı?

1. Yeni kaydı aynı adla koyun, `zamanla.py … --ses` komutunu yeniden çalıştırın.
2. **Metin aynıysa** kelimeye bağlı bütün kesmeler kendiliğinden yeni yerine gider.
3. **Metin de değiştiyse** kelime numaraları kayar. Yeni numaraları `plan.js` içindeki `SOZ` listesine yazın. 3. stilde numara yok: `kr/zaman.py` içindeki satır numarasını ve kelimeyi düzeltin.
4. **Şablondan başladıysanız** kesmeler ve kancadaki vuruşlar kelimeye bağlıdır, birlikte kayarlar. **Örnek filmin kopyasıyla çalışıyorsanız** saniyeyle yazılmış yerler kaymaz: `plan.js` içindeki `'t:9.7'` gibi satırlara, vuruş listesine (`VURUS`) ve efekt listesine tek tek bakın.
5. Filmin müzik, efekt ve miks betiğini yeniden çalıştırın. Hangisi olduğu stilin README dosyasında.
6. Her çekimden birer kareye bakın, sonra filmi baştan render edin.

## Sorun çıkarsa

| Yazan | Anlamı |
|---|---|
| "faster-whisper kurulu değil" | Yukarıdaki kurulum komutunu çalıştırın ya da `--ses` olmadan tahminle devam edin |
| "Metin ile kayıt pek uyuşmuyor" | Kayıtta okunan metin `metin.txt` ile aynı değil. Hangisi eskiyse onu düzeltin |
| "Rakamlar okunduğu gibi yazılmalı" | Metinde 1071 gibi bir rakam var. "bin yetmiş bir" yazın |
| "kelime metindekinden farklı duyuldu" | Birkaç kelimede olağan. Zamanları yaklaşık, yazılışları metinden |

Bunları Windows 11'de, Türkçe seslerle denedik.
