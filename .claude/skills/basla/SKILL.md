---
name: basla
description: İlk kurulum ve tanışma. Kullanıcı "başla", "merhaba", "kurulum", "nasıl kullanılır", "çalışmıyor" dediğinde ya da paketi ilk kez açtığında kullan. Bilgisayarı kontrol eder, eksikleri kurar, örnek videoyu gösterir, ilk videoya geçirir.
---
# Başla

Amaç: kod bilmeyen kullanıcı 10 dakika içinde hazır olsun ve ilk videosuna başlasın. Komutları sen çalıştır.

**1. Selamla (3-4 cümle).** Bu paketle konusunu söyleyip 3D çizgi film videosu yaptırabileceğini, önce bilgisayarı hazırlayacağını, birkaç izin penceresi çıkacağını ve "izin ver" demesinin yeterli olduğunu söyle.

**2. Ortamı tanı.** İşletim sistemini öğren, `node --version` çalıştır. Sen bir bilgisayar klasöründe değil de tarayıcıdaki sohbetteysen (komut çalıştıramıyorsan) bunu söyle: video üretmek için Claude masaüstü uygulamasının **Code** sekmesi gerekir; klasör orada açılır. Senaryo yazmaya burada da yardım edebilirsin.

**3. Node.js yoksa ya da 20.19'dan eskiyse kur.**
- Windows: `winget install OpenJS.NodeJS.LTS -e --accept-source-agreements --accept-package-agreements`
- Mac: kullanıcıdan https://nodejs.org adresinden LTS `.pkg` dosyasını indirip çift tıklamasını iste (şifre sorar). Homebrew varsa `brew install node` da olur.
- Kurulumdan sonra `node` bulunamıyorsa uygulama eski PATH'i görüyordur: kullanıcıdan Claude'u tamamen kapatıp (Mac: Cmd+Q, Windows: sistem tepsisinden çıkış) yeniden açmasını, aynı klasörde "devam" yazmasını iste.

**4. uv yoksa kur** (ses araçları için; Python'u kendisi indirir).
- Windows: `winget install --id=astral-sh.uv -e --accept-source-agreements --accept-package-agreements`
- Mac: `curl -LsSf https://astral.sh/uv/install.sh | sh`
- Paketin komutları uv'yi varsayılan klasöründe de arar, yeniden başlatma çoğunlukla gerekmez.

**5. Proje paketleri:** `npm install` (birkaç dakika sürebilir). Ardından `npm run kontrol`. ✗ olan her satırı çöz; "!" satırlarını yalnız kullanıcıyı ilgilendiriyorsa söyle (OneDrive/iCloud klasörü ve uzun Windows yolu önemlidir: klasörü taşıt).

**6. Gerçekten çalıştığını gör.** `npm run kare -- ornek 341,375 0.4` çalıştır, çıkan iki kareyi Read ile aç. Sahne doğru görünüyorsa kurulum tamamdır. Hata varsa `rehber/sorunlar.md`.

**7. Örneği göster.** `ORNEK-VIDEO.mp4` dosyasını aç (Mac: `open ORNEK-VIDEO.mp4`, Windows: `start ORNEK-VIDEO.mp4`). Tek cümleyle: bu 20 saniyelik video bu paketle yapıldı.

**8. İlk videoya geçir.** Şunu sor: "Ne hakkında video yapalım? Konun yoksa işini ya da sayfanı anlat, ben üç fikir çıkarayım." Cevap gelince `video` skill'iyle devam et.

Ses için ne gerekeceğini şimdiden tek cümleyle söyle: ya kendi sesini telefonla kaydeder ya da ElevenLabs hesabı açar; ayrıntı sırası gelince.
