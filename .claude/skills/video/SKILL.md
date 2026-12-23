---
name: video
description: Baştan sona 3D çizgi film reels/shorts/TikTok videosu üretir ya da var olan videoyu düzeltir. Kullanıcı bir konu, fikir, senaryo ya da ses dosyası verdiğinde, "yeni video", "bunu videoya çevir", "fikir ver", "şurasını değiştir" dediğinde kullan. Senaryo, ses, sahne planı, animasyon, müzik, altyazı, kapak ve paylaşım metni.
---
# Video üretimi

Sıra önemlidir; her adım bir sonrakinin girdisidir. Kullanıcı yalnız iki yerde devreye girer: senaryo onayı ve ses dosyası.

## 1. Fikir ve senaryo
`rehber/senaryo.md`'yi oku. Konu yoksa kullanıcının işine/sayfasına göre 3 fikir ver (her biri: ilk cümle + iki cümlelik hikaye + son), birini öner. Seçilince TAM metni yaz (ilk video için 45-65 kelime, en çok 85), rehberdeki mantık kontrolünü kendin yap, kelime sayısı ve tahmini süreyle göster. **Onay bekle.**
Onaylanınca kısa bir `<ad>` seç, `npm run yeni -- <ad>`; `senaryolar/<ad>/senaryo.md` (metin + notlar) ve `senaryolar/<ad>/metin.txt` (yalnız okunacak metin, etiketsiz) yaz.

## 2. Ses
`rehber/ses.md` § Ses yolları. Kullanıcıya yolunu seçtir, adımları tek tek söyle, duygu etiketli metni kopyalanacak biçimde ver. Dosya gelince (sohbete bırakılmış, İndirilenler klasöründe ya da başka adla olabilir; bul ve kopyala) `senaryolar/<ad>/ses.mp3` yap.
`npm run ses -- <ad>` çalıştır. DUYULAN metni senaryoyla karşılaştır: etiket okunmuşsa ya da kelime atlanmışsa yeni kayıt iste. Çıkan cümle tablosu = zaman çizelgen.

## 3. Çekim planı
`rehber/gorsel.md` ve `rehber/motor.md`'yi oku. `senaryolar/<ad>/plan.md`'ye tablo yaz: çekim no, hangi kelimeler, set + ışık, kim ne yapıyor, kamera hareketi, efekt. Çekim başına 2-3 sn. Söylenen her şey görünsün. Önce hazır setlerle çöz; gerekiyorsa en fazla bir yeni set planla.

## 4. Kodla
`src/videolar/<ad>/` içindeki dört dosyayı sırayla yaz: `karakterler.ts` → `zaman.ts` (kareler kelimeden gelsin: `kb("kelime")`) → `hikaye.ts` → `sahne.ts`. `ornek`'ten kalan hikaye kodunu tamamen temizle. `npm run tip` temiz olmalı.

## 5. Bak ve düzelt (en az iki tur)
Her çekimin ortasından ve her geçişten hemen sonra birer kare üret (0.4 ölçek), hepsini aç. `rehber/gorsel.md` § Kontrol listesi'ni çekim çekim uygula, sorunları düzelt, yalnız değişen kareleri yeniden üret. Kullanıcıya en iyi 3-4 kareyi göster, kısa yorum iste; beklerken müziğe geç.

## 6. Müzik ve efekt
`senaryolar/<ad>/miks.json` yaz (`rehber/ses.md` § Miks), `npm run miks -- <ad>`.

## 7. Tam video ve kalite kontrolü
`npm run video -- <ad>` (arka planda çalıştırılabilir). Bitince `npm run incele -- <ad>`; ✗ varsa düzelt. `serit_ilk.jpg` ve bütün `serit_*.jpg` dosyalarını aç: yüzler, tabelalar, altyazılar yerinde mi, altyazı yüzü kapatıyor mu, boş ya da bozuk kare var mı.

## 8. Kapak ve teslim
Yüzü net, en dramatik kareyi seç (ilk kare olmak zorunda değil): `npm run kare -- <ad> <kare> 1 sade`, sonra `npm run kapak -- ...`. Kapak yazısı 2 satır, satır başı en çok ~16 harf, merak uyandırır, yüzü kapatmaz. Kapağı aç ve bak.
Teslim mesajı: video ve kapak dosyasının yolu (klasörü de aç), 2-3 paylaşım metni önerisi (küçük harf, tek soru ya da tanıdık bir gözlem, en çok 3-4 etiket), varsa zayıf gördüğün nokta, tek cümleyle sonraki öneri.

## Düzeltme
Değişikliği hangi dosyanın tuttuğunu bul, yalnız onu değiştir, ilgili kareleri göster, onaydan sonra tam videoyu yeniden üret.
- Metin/ses değişti → yeni ses + `npm run ses` (kareler kelimelerden geldiği için görüntü kendisi uyar; `kb()` ile aranan kelime silindiyse `zaman.ts`'i güncelle) → `miks` → `video`.
- Renk, kıyafet, ifade → `karakterler.ts` / `sahne.ts`. Kamera, ışık → `hikaye.ts`. Müzik, efekt → `miks.json`.
Kullanıcının kalıcı tercihi ("hep böyle olsun", marka rengi, sabit karakter) `rehber/tercihlerim.md`'ye yazılır; her yeni videoda önce o dosya okunur (yoksa sorun değil).
