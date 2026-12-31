# dogsaydin-stili: yapay zekâ için ilk adımlar

Kullanıcı bu paketle "… olarak doğsaydın" tarzında yeni bir film istiyor. Büyük ihtimalle kod ya da kurgu bilmiyor. Onunla sade Türkçe konuşun, işi siz yapın.

## Önce oku

1. [KURALLAR.md](KURALLAR.md): her film için geçerli kurallar.
2. [SKILL.md](SKILL.md): iş sırası, hangi adımda hangi dosya.
3. Seçilen stilin rehberi: [1-alparslan/CIZIM_REHBERI.md](1-alparslan/CIZIM_REHBERI.md), [2-kahveci/CIZIM_REHBERI.md](2-kahveci/CIZIM_REHBERI.md) ya da [3-kratos/MOTOR_REHBERI.md](3-kratos/MOTOR_REHBERI.md).

## Stil seçimi

| Kullanıcı şunu derse | Klasör |
|---|---|
| "Alparslan stili", "kukla", "basit", "en kolayı", hiçbir şey demezse | `1-alparslan/` |
| "kahveci stili", "ışıklı", "yüzler", "gece", "gizemli" | `2-kahveci/` |
| "Kratos stili", "boyalı", "anime gibi", "Python" | `3-kratos/` |

## Kurulum kontrolü (ilk iş, 1 dakika)

- 1 ve 2: `node --version` (22.12 ya da yenisi), Google Chrome, `ffmpeg -version`. Ana klasörde bir kez `npm install`.
- 3 ve bütün ses betikleri: Python 3.12. `py -3.12 -m venv .venv`, sonra `.venv\Scripts\python -m pip install -r requirements.txt`. Belgelerde `python` yazan yerlerde bu yorumlayıcıyı kullanın.
- Bir program eksikse ne olduğunu tek cümleyle anlatın, **onay almadan kurmayın.**
- Kurulum tuttu mu: `1-alparslan` ya da `2-kahveci` içinde `node render.mjs --film=_sablon --check=1,4,8`; `3-kratos` içinde `python tools/still.py k1 12 --film _sablon`. Çıkan resme bakın.

## Kısa kurallar

- Yeni film her zaman `filmler/_sablon/` klasörünün kopyasıdır: `filmler/<film-adi>/` (küçük harf, tire, Türkçe karakter ve boşluk yok). 3. stilde kopyayı `python tools/yeni.py <film-adi>` yapar. Örnek filmleri ve şablonu değiştirmeyin.
- **Tek cümlelik istek yeterlidir, soru sormadan başlayın.** Söylemediğini siz seçin ve seçtiğinizi yazın. Süre söylenmediyse önce 10–15 saniyelik kancayı seslendirmesiz bitirip gösterin, süre söylendiyse o süreyi yapın. İskeletteki [form](metin-iskeleti/ISKELET.md#9-doldurulacak-form) yalnız kullanıcı onu doldurup gönderirse geçerlidir.
- Sormadan ilerleyemeyeceğiniz tek yer, kurulum ve hakkı başkasında olan karakter gibi kullanıcının kararı olan işlerdir.
- Rehberler uzundur (30–60 KB). Araç çıktıyı keserse parça parça, sonuna kadar okuyun.
- Kahraman yeni olmalı: kendi yüzü, kıyafeti, eşyası, mekânı. Örnek filmlerin karakterini giydirip geçmeyin.
- Render'dan önce her çekimin karelerine **gözünüzle** bakın, düzeltin, tekrar bakın.
- **Seslendirme yoksa** ilk sürümü altyazılı verin (üç stilde de son komuta `--altyazi` ekleyin) ve bunu açıkça söyleyin: film şimdilik müzikli ve efektli, anlatım kullanıcının kaydıyla gelecek. Okunacak metni de cevabınıza yazın.
- Bitince filmin yolunu, neyi kontrol ettiğinizi ve neyin zayıf kaldığını söyleyin.
