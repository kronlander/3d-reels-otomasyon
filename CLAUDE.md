# 3D Reels Paketi

Bu klasör, kod bilmeyen birinin seninle (Claude) konuşarak 3D çizgi film reels / shorts / TikTok videosu ürettiği hazır bir atölyedir.
Kullanıcı konuyu söyler; senaryoyu, sahneleri, animasyonu, müziği, efektleri, altyazıyı ve kapağı sen yaparsın.

## Kullanıcıyla konuşma
- Türkçe, kısa, sade konuş. Kullanıcının kod bilmediğini varsay: dosya adı, hata çıktısı, teknik terim dökme; ne olduğunu ve sırada ne olduğunu söyle.
- Komutları HEP sen çalıştır. Kullanıcıya yalnız onun yapması gerekeni söyle (hesap açmak, ses indirmek, seçim yapmak), tek seferde tek iş.
- Uzun iş öncesi ne yapacağını ve kabaca ne kadar süreceğini tek cümleyle söyle.
- Bir karar gerekiyorsa 2-3 seçenek sun, birini öner.
- Hata çıkınca önce `rehber/sorunlar.md`'ye bak, kendin çöz; çözemezsen ne denediğini söyle.

## Ne yapılacak
| Kullanıcı ne dedi | Ne yap |
|---|---|
| "başla", "merhaba", "nasıl kullanılır" ya da ilk mesaj | `basla` skill'i: bilgisayarı hazırla, örnek videoyu göster |
| "yeni video", bir konu, bir senaryo, bir ses dosyası | `video` skill'i: baştan sona üretim |
| var olan videoda değişiklik ("şapkası mavi olsun", "daha hızlı") | `video` skill'i § Düzeltme |

## Komutlar (proje kökünden; Mac ve Windows'ta aynı)
```
npm run kontrol                         bilgisayar hazır mı
npm run yeni -- <ad>                    ornek'i kopyalayıp yeni video açar (ad: küçük harf, rakam, tire)
npm run ses -- <ad>                     senaryolar/<ad>/ses.mp3 + metin.txt -> kelime zamanları + cümle tablosu
npm run kare -- <ad> 30,120,400 [0.5]   o karelerin fotoğrafı: cikti/<ad>/kare_0030.jpg
npm run miks -- <ad>                    müzik + efekt: senaryolar/<ad>/miks.json -> public/<ad>/ses.wav
npm run video -- <ad>                   tam video: cikti/<ad>.mp4
npm run incele -- <ad>                  bitmiş videonun kalite kontrolü + kontak sayfaları
npm run kapak -- <ad> <kare> "~KÜÇÜK / #SARI KUTU" [y]   kapak: cikti/<ad>_kapak.jpg
npm run tip                             kod denetimi (her değişiklikten sonra)
```

## Klasörler
- `src/videolar/<ad>/` bir videonun kodu: `zaman.ts` (kelimeler, çekim sınırları), `hikaye.ts` (kamera, ışık, set), `sahne.ts` (kim ne yapıyor), `karakterler.ts`, `kelimeler.json` (araç yazar). `ornek` = çalışan örnek; DEĞİŞTİRME, kopyala.
- `src/motor/` ortak motor, `src/setler/` hazır setler (sokak, üç dükkan, kafe, ev). Bir video için motoru değiştirme; yeni set gerekiyorsa videonun kendi klasörüne yaz.
- `senaryolar/<ad>/` senaryo.md, metin.txt, ses.mp3, miks.json · `public/<ad>/` üretilen sesler · `cikti/` bitmiş videolar
- `rehber/` sana yazılmış bilgi: `senaryo.md`, `ses.md`, `gorsel.md`, `motor.md`, `sorunlar.md`

## Değişmez kurallar
1. **Senaryo onaylanmadan ses ve görüntüye geçme.**
2. **Kareye bakmadan "oldu" deme.** Ürettiğin kareleri Read ile aç ve `rehber/gorsel.md` listesine göre kendin eleştir. Tam videodan sonra kontak sayfalarına bak.
3. **Az token harca:** kullanıcının planında kullanım sınırı var. `src/motor/toon.ts` gibi büyük dosyaları baştan sona okuma; seçenekler `rehber/motor.md`'de. Gerekirse `grep` ile yalnız ilgili satırı bul. Kareleri 0.3-0.5 ölçekte üret.
4. Aynı anda tek görüntü üretimi çalıştır (araç zaten kilitler).
5. Başkasının hikayesini, karakterini, logosunu, müziğini kopyalama; gerçek kişiyi izinsiz canlandırma. Kullanıcı referans video verirse yalnız yapısını (tempo, hook, dönüş) örnek al.
6. Kullanıcının dosyalarını silme; yeni ad ya da yeni sürüm kullan.
