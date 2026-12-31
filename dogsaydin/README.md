# dogsaydin-stili

"… olarak doğsaydın" filmleri yapmak için ücretsiz paket. İçinde üç film, üç ayrı çizim stili ve bu filmlerin bütün kodu var.
Paketi Claude'a veriyorsunuz, hangi stili ve kimin hayatını istediğinizi yazıyorsunuz; filmi o kuruyor. Kod bilmeniz gerekmiyor.

| | Stil | Örnek film | Neyle çiziliyor |
|---|---|---|---|
| ![Alparslan](1-alparslan/ornek/kareler.jpg) | **1. Kukla:** düz renk, tek gölge, koyu kahverengi çizgi, hızlı kesme | [Alparslan, 90 sn](1-alparslan/ornek/alparslan.mp4) | JavaScript, tarayıcıda |
| ![Kahveci](2-kahveci/ornek/kareler.jpg) | **2. Işık ve yüz:** büyük portreler, ateş ve gece ışığı, parlak kenar | [Kaçak kahveci, 91 sn](2-kahveci/ornek/kahveci.mp4) | JavaScript, tarayıcıda |
| ![Kratos](3-kratos/ornek/kareler.jpg) | **3. Boya:** fırça izli arka plan, mürekkep çizgi, film greni | [Kratos, 61 sn](3-kratos/ornek/kratos.mp4) | Python |

Hazır resim ya da video üreten yapay zekâ yok. Gördüğünüz her kareyi kod çiziyor.

## Başlamak

1. [claude.com/download](https://claude.com/download) adresinden Claude masaüstü uygulamasını kurun ve **Code** sekmesini açın (bu sekme ücretli bir Claude planı istiyor).
2. Filminiz için boş bir klasör açın ve oturumu o klasörde başlatın.
3. Şunu yapıştırın, son satırı kendinize göre değiştirin:

```text
Şu paketi bu klasöre indir ve kullan: https://github.com/kodlaciz/dogsaydin-stili
Önce AGENTS.md dosyasını oku. Eksik program varsa ne olduğunu sade Türkçe anlat, kurmadan önce onayımı al.
Kahveci stilinde, "Evliya Çelebi olarak doğsaydın" diye 30 saniyelik bir film yap.
```

Paketi elle indirmek isterseniz: bu sayfada yeşil **Code** düğmesi → **Download ZIP**, klasöre çıkarın, oturumu o klasörde açın.

**Hangi stilden başlamalı?** Birincisinden. Çizimi en basit, hatası en az, en hızlı çıkan o. Boyanmış gibi dokulu bir görüntü istediğinizde üçüncüye geçin;
o stilde bilgisayar her kareyi birkaç saniyede hazırlıyor, bir dakikalık film güçlü bir dizüstünde ilk seferde yaklaşık 8 dakika sürüyor, daha eski bir bilgisayarda daha uzun.

## Kurulum

Bunları Claude'a bırakabilirsiniz. Elle yapmak isterseniz:

| Ne | Hangi stil için | Windows'ta kurulumu |
|---|---|---|
| Google Chrome | 1 ve 2 | [google.com/chrome](https://www.google.com/chrome) |
| Node.js 22.12 ya da yenisi | 1 ve 2 | `winget install OpenJS.NodeJS.LTS` |
| ffmpeg | hepsi | `winget install Gyan.FFmpeg` |
| Python 3.12 | 3 ve bütün ses betikleri | `winget install Python.Python.3.12` |

Programlardan sonra, paketin ana klasöründe bir kez:

```text
npm install
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

`npm install` 1. ve 2. stil için, öbür iki satır 3. stil ve ses betikleri için. Belgelerde `python` yazan yerlerde `.venv\Scripts\python` kullanın.

Paketi Windows 11'de denedik. Mac ve Linux'ta denemedik: komutların Mac ve Linux karşılığı `.venv/bin/python`, `pycairo` için de önce sistemin cairo kütüphanesi gerekiyor.

## Klasörler

| Klasör | Ne var |
|---|---|
| [1-alparslan/](1-alparslan/README.md) | Kukla stili: filmin kodu, çizim rehberi, [ölçtüğümüz sayılar](1-alparslan/STIL_OLCULERI.md), kopyalanacak şablon film |
| [2-kahveci/](2-kahveci/README.md) | Işık ve yüz stili: aynı düzen, ayrıca kancanın [vuruş ölçüleri](2-kahveci/STIL_OLCULERI.md) |
| [3-kratos/](3-kratos/README.md) | Boya stili: Python çizim motoru, 25 çekimin kodu, [motor rehberi](3-kratos/MOTOR_REHBERI.md) ve kopyalanacak şablon film |
| [metin-iskeleti/](metin-iskeleti/ISKELET.md) | "… olarak doğsaydın" metni için doldurulacak iskelet ve üç filmin metni |
| [ses-araclari/](ses-araclari/README.md) | Metinden ya da ses kaydından kelime zamanlarını çıkaran araç |

[KURALLAR.md](KURALLAR.md) ve [SKILL.md](SKILL.md) dosyalarını yapay zekâ okuyor; siz de bakabilirsiniz.

## Ses

Paket sessiz de çalışır: kelimelerin zamanını metinden tahmin eder, müziği ve efektleri kod üretir. Film böyle biter, anlatım sonra eklenir.
Kendi sesinizi kaydederseniz bütün metni tek seferde okuyun; kesmeler sesinize göre kendiliğinden yerleşir. Ayrıntı: [ses-araclari/README.md](ses-araclari/README.md).

## Lisans, haklar ve kaynak

- **Kod ve belgeler:** MIT ([LICENSE](LICENSE)). Yazı tipleri kendi lisanslarıyla geliyor (`fonts/` klasörlerindeki LISANS dosyaları).
- **Kratos bize ait değil.** Karakterin hakları oyunun sahibinde. O klasörü stili öğrenmek için kullanın, kendi kanalınızda kendi kahramanınızı çizdirin. MIT lisansı karaktere hak vermez.
- **Örnek filmlerdeki anlatım sesini** başka yerde kullanmayın ve taklit ettirmeyin.
- **Stillerin kaynağı:** YouTube kanalı [Born in Lore](https://www.youtube.com/watch?v=pVUgJt1sDmI). Bu bağımsız bir çalışma, kanalla bir bağımız yok. Pakette onun çizimi, sesi ya da metni yok; neyle çizdiğini de bilmiyoruz.
- **Python yöntemini** ilk kez [DON!](https://github.com/ChetasLua/don-film) adlı filmde gördük. Çizim motorunu kendimiz yazdık, pakette o filmin kodu yok.
- **Tarihî bilgiler:** kaynaklar ve bilerek sadeleştirdiğimiz yerler [Alparslan](1-alparslan/filmler/alparslan/KAYNAKLAR.md) ve [kahveci](2-kahveci/filmler/kahveci/KAYNAKLAR.md) sayfalarında.
