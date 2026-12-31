# Stil 2: ışık ve yüz

Büyük yüzler, ateş ve gece ışığı, parlak kenar çizgisi. Tehlike duvardaki bir gölgeyle gelir. Örnek film: IV. Murad'ın kahveyi yasakladığı yıllarda gizlice kahve satan biri.

![Kaçak kahveci filminden 12 kare](ornek/kareler.jpg)

Filmin bitmiş hâli: [ornek/kahveci.mp4](ornek/kahveci.mp4) (91 saniye, sesli). Neyin gerçek, neyin kurgu olduğu: [filmler/kahveci/KAYNAKLAR.md](filmler/kahveci/KAYNAKLAR.md).

Programları daha kurmadıysanız önce [ana sayfadaki kuruluma](../README.md) bakın.

## Klasörde ne var

| Dosya | Ne işe yarar |
|---|---|
| [CIZIM_REHBERI.md](CIZIM_REHBERI.md) | Filmi kuracak yapay zekânın okuyacağı rehber: ışık, hareket, kanca, bütün araçlar |
| [STIL_OLCULERI.md](STIL_OLCULERI.md) | Bu stilde ölçtüğümüz sayılar |
| [filmler/kahveci/](filmler/kahveci/metin.txt) | Örnek film: metin, zamanlar, 64 çekimin kodu, ses betikleri |
| [filmler/_sablon/](filmler/_sablon/metin.txt) | Yeni filmin başlangıcı: 11,6 saniyelik, 8 çekimlik bitmiş bir film (uydurma bir gece bekçisi) |
| [src/](src/kit.js) | Çizim araçları. Yeni film yaparken değiştirilmez |
| `index.html`, `serve.mjs`, `render.mjs` | Önizleme ve video alma |

## İzlemek ve video almak

Komutları bu klasörde (`2-kahveci`) çalıştırın.

Tarayıcıda izlemek için:

```text
node serve.mjs --film=kahveci
```

Sonra tarayıcıda http://localhost:8187 adresini açın. Boşluk tuşu oynatır, ok tuşları kare kare gezer. Kapatmak için komut penceresinde Ctrl+C.

Birkaç kareye bakmak için (sayılar saniye):

```text
node render.mjs --film=kahveci --check=1,12,25
```

Resim `out/check/` klasörüne yazılır.

Bütün filmi almak için:

```text
node render.mjs --film=kahveci
```

Video `out/kahveci.mp4` olur. Bizim bilgisayarda yaklaşık bir buçuk dakika sürdü; daha yavaş bir bilgisayarda birkaç kat uzun sürebilir. 1440p isterseniz:

```text
node render.mjs --film=kahveci --sc=1.33333333
```

## Kendi filminiz

En kolayı işi Claude'a bırakmak: "Kahveci stilinde, … olarak doğsaydın diye bir film yap" demeniz yeter. Elle denemek isterseniz:

1. Şablonu kopyalayın (PowerShell). Ad küçük harfli olsun, Türkçe harf ve boşluk olmasın:

   ```text
   Copy-Item -Recurse filmler/_sablon filmler/benim-filmim
   ```

2. `filmler/benim-filmim/metin.txt` dosyasındaki metni değiştirin.
3. **Ana klasöre** geçip kelime zamanlarını çıkarın:

   ```text
   python ses-araclari/zamanla.py 2-kahveci/filmler/benim-filmim
   ```

   Komut her kelimenin sıra numarasını yazar.

   Sonra `filmler/benim-filmim/plan.js` dosyasında iki satırı değiştirin: `EKRAN` satırına ekranda görünecek adı ve yazıları, `SOZ` satırına yeni sıra numaralarını yazın. `SOZ` içindeki adlara dokunmayın, yalnız sayıları değiştirin.
4. Müziği ve efektleri yeni zamanlara göre üretin (yine ana klasörde):

   ```text
   python 2-kahveci/filmler/benim-filmim/ses/ses_yap.py
   ```

5. `2-kahveci` klasörüne dönüp bakın ve videoyu alın:

   ```text
   node render.mjs --film=benim-filmim --check=1,4,8
   node render.mjs --film=benim-filmim
   ```

Henüz sesiniz yoksa cümleleri altyazı olarak gösterin, yoksa ne anlatıldığı anlaşılmaz:

```text
node render.mjs --film=benim-filmim --altyazi
```

Karakteri, mekânı ve çekimleri değiştirmek kod işidir. Dosyalarda değişecek yerlerin başında "BURASI DEĞİŞİR" yazar; geri kalanı [CIZIM_REHBERI.md](CIZIM_REHBERI.md) anlatır. Sahneler değişince müziğin de yeri değişir: `ses/ses_yap.py` dosyasının başındaki blokta müziğin dönüm noktaları ve efekt listesi durur.

## Kendi sesiniz

Metni tek seferde okuyup kaydedin, dosyayı `filmler/benim-filmim/ses/seslendirme.wav` adıyla koyun (mp3 ve m4a da olur). Ana klasörde sırayla:

```text
python ses-araclari/zamanla.py 2-kahveci/filmler/benim-filmim --ses 2-kahveci/filmler/benim-filmim/ses/seslendirme.wav
python 2-kahveci/filmler/benim-filmim/ses/ses_yap.py
```

Kesmeler ve efektler sesinize göre yerleşir, konuşurken müzik kısılır.

Örnek filmin müziği ve efektleri de kodla yapıldı. Yeniden üretmek için ana klasörde:

```text
python 2-kahveci/filmler/kahveci/ses/muzik.py
python 2-kahveci/filmler/kahveci/ses/efekt.py
python 2-kahveci/filmler/kahveci/ses/miks.py
```

Son komut pakete konan anlatımlı sesi önce `miks_ornek.mp3` adıyla saklar. Yeni miks, siz kendi sesinizi eklemedikçe anlatımsızdır.

## Zayıf yanları

- Yüzler çok yakın çekimde basit kalıyor.
- Karakterler konuşurken dudakları sözle eşleşmiyor.
- Tam boy figürler önden görünüyor. Yandan yalnız koşan kişi ve atlı var, yandan yürüyen kişi yok. Eller birkaç hazır duruştan birini alıyor.
- Hazır kadın karakter yok. Rehberde nasıl kurulacağını gösteren kısa bir örnek var.
- Hazır mekân ve eşyaların çoğu eski İstanbul için çizildi. Başka bir dünya için yenilerini çizdirmek gerekiyor.
- Şablonun müziği kanca için yazıldı. Film uzayınca sakin bölüm sonuna kadar sürüyor, ama uzun filmde aynı ezgi yaklaşık 13 saniyede bir geri geliyor.
- Hazır ses anlatımsızdır. Zamanlar okuma hızından tahmin edildiği için kendi sesinizi ekleyince kesmeler biraz kayar.
- Windows 11'de denedik, Mac ve Linux'ta denemedik.
