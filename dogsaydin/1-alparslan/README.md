# 1. Stil: kâğıt kukla

Düz renkler, tek sert gölge, koyu kahverengi çizgi, eklemli kollar ve bacaklar. Kısa beyaz yazı kartları şakayı söyler, sahne yaklaşık iki saniyede bir değişir.
Üç stilin en kolayı budur. İlk filminizi bununla yapın.

![Alparslan filminden on iki kare](ornek/kareler.jpg)

Örnek film: [ornek/alparslan.mp4](ornek/alparslan.mp4) (90 saniye, 1080p, sesli). Her kareyi kod çiziyor, hazır resim yok.

Kurulumu henüz yapmadıysanız önce [ana sayfadaki](../README.md#kurulum) adımları izleyin.

## Claude'a yaptırmak

Paketin klasöründe oturum açın ve isteğinizi yazın. Örnek:

```text
AGENTS.md dosyasını oku. Kukla stilinde "İpek Yolu'nda bir tüccar olarak doğsaydın" diye 30 saniyelik bir film yap.
```

Gerisi bu sayfada: ne nerede duruyor ve komutları kendiniz çalıştırmak isterseniz ne yazacaksınız.

## Klasörde ne var

| Yer | Ne işe yarar |
|---|---|
| [filmler/_sablon/](filmler/_sablon/cekimler/cekimler.js) | Kopyalanacak şablon: bir ulağın 10 saniyelik açılışı, 8 çekim, kendi müziği ve efektleriyle |
| [filmler/alparslan/](filmler/alparslan/plan.js) | Örnek filmin tamamı: metin, kelime zamanları, 53 çekim, ses |
| [src/](src/kit.js) | Çizim takımı: kişiler, çocuk, bebek, at, çadır, ordu, ışık, yazı. Bütün filmler bunu kullanır |
| [ornek/](ornek/kareler.jpg) | Bitmiş örnek film ve yukarıdaki resim |
| [CIZIM_REHBERI.md](CIZIM_REHBERI.md) | Yapay zekâ için çizim rehberi: kurallar, bütün fonksiyonlar, çalışan örnekler |
| [STIL_OLCULERI.md](STIL_OLCULERI.md) | Stilin ölçtüğümüz sayıları: kesme, kamera, yazı, ses |
| [KAYNAKLAR.md](filmler/alparslan/KAYNAKLAR.md) | Alparslan filmindeki bilgilerin kaynakları ve sadeleştirdiğimiz yerler |

## Komutlar

Hepsi bu klasörde (`1-alparslan/`) çalışır.

| Ne istiyorsunuz | Komut |
|---|---|
| Örnek filmi tarayıcıda izlemek | `node serve.mjs`, sonra yazdığı adresi açın. Boşluk tuşu oynatır |
| Birkaç kareye bakmak | `node render.mjs --film=_sablon --check=1,4,8` |
| Karakterleri tek sayfada görmek | `node render.mjs --sayfa=kisiler --check=0` |
| Şablonu video yapmak | `node render.mjs --film=_sablon` |
| Örnek filmi video yapmak | `node render.mjs --film=alparslan` |
| 1440p video | `node render.mjs --film=_sablon --sc=1.33333333` |

Videolar `out/`, kareler `out/check/` klasörüne yazılır. Bizim bilgisayarda (24 çekirdek) şablon yarım dakikadan kısa, örnek film yaklaşık 75 saniye sürdü. Yavaş bir bilgisayarda birkaç katı sürebilir.

## Kendi filminiz

1. `filmler/_sablon` klasörünü kopyalayın, adını `filmler/benim-filmim` yapın. Adda boşluk ve Türkçe harf olmasın.
2. `metin.txt` dosyasına kendi metninizi yazın. Her satır bir cümle.
3. Kelimelerin zamanını çıkarın: `python ../ses-araclari/zamanla.py filmler/benim-filmim`
4. Komut her kelimenin numarasını yazar. `plan.js` içindeki `SOZ` listesine bu numaraları geçirin. Sahneler böylece doğru kelimede değişir.
5. `cekimler/kahraman.js` içinde kahramanı, `cekimler/cekimler.js` içinde sahneleri değiştirin. Bu iki adımı Claude'a bırakın; değişecek yerler `BURASI DEĞİŞİR` diye işaretli.
6. `ses/ses_yap.py` dosyasının en başındaki `BOLUM` bloğuna `SOZ` listenizdeki adları yazın, sonra sesi yapın: `python filmler/benim-filmim/ses/ses_yap.py`
7. Bakın ve kaydedin: `node serve.mjs --film=benim-filmim`, sonra `node render.mjs --film=benim-filmim`. Henüz sesiniz yoksa sonuna `--altyazi` ekleyin; cümleler altta yazar, yoksa ne anlatıldığı anlaşılmaz

Metinde olmayan bir numara yazarsanız ya da sıra bozulursa komut durur ve nedenini söyler.
**Var olan ama yanlış kelimeyi gösteren numarada uyarı çıkmaz:** film çalışır, sahneler yanlış sözde değişir. Metni her değiştirdiğinizde 4. adımı yeniden yapın. Kontrol için `node render.mjs --film=benim-filmim --subs` komutu söylenen kelimeleri videonun altına yazar.

## Ses

Film `ses/miks.mp3` dosyasını kullanır. O dosya yoksa film sessiz çıkar, render bunu yazar.

- **Kendi filminizde** `ses_yap.py` müziği ve efektleri kodla üretir. Seslendirme olmadan da çalışır; o zaman sesi bilerek biraz kısık bırakır (−16 LUFS). Kendi sesiniz eklenince −14 olur.
- **Kendi sesinizi eklemek için** kaydı aynı klasöre `seslendirme.wav` (ya da `.mp3`, `.m4a`) adıyla koyun ve `ses_yap.py` komutunu yeniden çalıştırın. Müzik konuşmanın altında kendiliğinden kısılır. Sahnelerin sesinize uyması için önce kelime zamanlarını kayıttan çıkarın: [ana sayfa, Ses](../README.md#ses).
- **Örnek filmi kendi sesinizle denemek için** kaydı `filmler/alparslan/ses/` klasörüne koyun ve sırayla `muzik.py`, `efekt.py`, `miks.py` dosyalarını çalıştırın. Bizim hazır ses `miks_ilk.mp3` adıyla saklanır.
- **Efektleri değiştirmek için** `ses/efekt_listesi.txt` dosyasını açın: her satır bir an ve bir efekt adı.

## Zayıf yanları

- **Yüzler yakın çekimde basit kalıyor.** Yakın yüzü kısa tutun ya da atkı, başlık, sakal gibi büyük bir parça ekleyin. Yüz önemliyse [ikinci stile](../2-kahveci/README.md) bakın.
- **Kişiler hep önden görünüyor.** Yüz biraz sağa ve sola dönebiliyor, tam yandan duruş yok.
- **Hazır kıyafetler ve süsler Selçuklu dönemine yakın.** Başka bir dönem için kıyafeti ve mekânı yeni çizmek gerekiyor. Hazır kadın karakter de yok; [rehberdeki örnek](CIZIM_REHBERI.md#kadın-kahraman-örneği) kopyalanıp değiştirilebilir.
- **Ses kaydı yokken zamanlar tahmindir.** Kendi kaydınız gelince sahnelerin yeri biraz değişir.
- **İlk çizim nadiren iyi olur.** Claude'dan karelere bakıp düzeltmesini isteyin, en az iki tur.
- Yalnız Windows 11'de denedik.

Bir şey çalışmazsa çıkan yazıyı olduğu gibi Claude'a verin. Hata mesajları Türkçe ve ne yapılacağını söylüyor.
