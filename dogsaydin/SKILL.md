---
name: dogsaydin-stili
description: '"… olarak doğsaydın" tarzında, "sen" diye anlatılan kısa hayat hikâyesi filmi yapar (16:9; üç stil: kukla ve ışıklı portre JavaScript Canvas 2D ile, boyalı stil Python ile). Kullanıcı "Evliya Çelebi olarak doğsaydın diye film yap", "Alparslan / kahveci / Kratos stilinde", "Born in Lore tarzı" ya da "dogsaydin-stili paketiyle film" istediğinde kullan.'
---

# dogsaydin-stili: iş sırası

Her adımda yalnız o adımın dosyasını okuyun. Kurallar: [KURALLAR.md](KURALLAR.md). `STİL` = `1-alparslan`, `2-kahveci` ya da `3-kratos`. `FİLM` = `STİL/filmler/<film-adi>`.

| # | Adım | Oku | Çıktı |
|---|---|---|---|
| 0 | Kurulum kontrolü, şablondan birkaç kare | [AGENTS.md](AGENTS.md) | bakılmış bir kare |
| 1 | Stil, kahraman, süre. Kahramanın hayatındaki **tek kararı** bulun. Sonra `STİL/filmler/_sablon/` klasörünü `FİLM` adıyla kopyalayın (`FİLM` önceden olmasın, yoksa şablon içine kopyalanır; 3. stilde `python tools/yeni.py <film-adi>`) | [ISKELET.md](metin-iskeleti/ISKELET.md) | bir cümle, `FİLM/` |
| 2 | Bilgi toplama ve metin | [ISKELET.md](metin-iskeleti/ISKELET.md), [ORNEK_METINLER.md](metin-iskeleti/ORNEK_METINLER.md) | `FİLM/metin.txt`, `FİLM/KAYNAKLAR.md` |
| 3 | Kelime zamanlarını çıkar | [ses-araclari/README.md](ses-araclari/README.md) | `python ses-araclari/zamanla.py FİLM` |
| 4 | Çekim listesi: her fikre bir çekim, her kesme bir kelimeye bağlı | stilin `STIL_OLCULERI.md` dosyası (3. stilde rehber) | `plan.js` ya da `kr/zaman.py` |
| 5 | Kahraman: önce tek başına, büyük, düz arka planda. Yüz ve siluet tamam olmadan çekime geçmeyin | stilin rehberi | karakter karesi |
| 6 | Mekânlar ve eşyalar | stilin rehberi | mekân kareleri |
| 7 | Çekimler; en çok emek kancaya | stilin rehberi | `cekimler/` ya da `kshots/` |
| 8 | Bak ve düzelt: her çekimden üç kare, en az iki tur | [KURALLAR.md](KURALLAR.md) | kontrol sayfaları |
| 9 | Müzik, efekt, miks | stilin rehberi | `FİLM/ses/miks.mp3` |
| 10 | Render ve son kontrol | stilin `README.md` dosyası | `STİL/out/<film-adi>.mp4` (3. stilde `FİLM/out/`) |

## Çalışma biçimi

- **Önce kısa sürüm.** Süre söylenmediyse kancayı (10–15 sn) bitirip gösterin, beğenilirse devam edin. 30–60 saniye istendiyse doğrudan o boyu yapın. Daha uzununda önce kancayı gösterin.
- **Çekim sayısı:** 1. stilde 30 saniyeye yaklaşık 14–18, 90 saniyeye 45–55 çekim. 2. stilde 18–26 ve 48–64. 3. stilde çekim daha az ve uzun: örnek film 60 saniyede 25 çekim. Az çekim çizip uzun tutmak ilk iki stili bozar.
- **Birden çok ajan kullanabiliyorsanız** kancayı tek ajana verin, kalanını çekim gruplarına bölün. Ortak dosyalara (karakter, mekân, `plan.js`) yalnız bir ajan yazsın.
- **Ses yoksa** tahminî zamanla, altyazılı bitirin. Ses gelince `zamanla.py --ses` ile zamanı yenileyin; kelimeye bağlı kesmeler kendiliğinden kayar, efekt listesine yeniden bakın.
- **Bitti derken** neyi kontrol ettiğinizi, neyi edemediğinizi ve hangi çekimin zayıf kaldığını söyleyin.
