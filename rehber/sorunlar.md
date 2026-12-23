# Sorun giderme

| Belirti | Çözüm |
|---|---|
| `node` / `npm` bulunamıyor | Node kurulu ama uygulama eski PATH'i görüyor: Claude'u tamamen kapatıp aç. Mac'te tam yol: `/usr/local/bin/node`, `/opt/homebrew/bin/node`; Windows: `C:\Program Files\nodejs\node.exe` |
| Windows: "running scripts is disabled on this system" (`npm.ps1`) | `npm` yerine `npm.cmd` kullan: `npm.cmd run kontrol`. Sistem ayarını değiştirme |
| Windows'ta `npm install` yol hatası / çok uzun yol | Klasörü `C:\3d-reels-paketi`'ye taşı, OneDrive dışında olsun, yeniden aç |
| `npm install` ağ hatası | Bir kez daha dene; şirket ağı/VPN engelliyor olabilir |
| `uv` bulunamadı | `npm run kontrol` kurulum komutunu yazar. Kurulduysa Claude'u kapat aç |
| Tarayıcı bulunamadı / açılmıyor | Google Chrome kur; açık bir Chrome penceresi sorun çıkarmaz |
| Siyah kare, "WebGL" ya da "context lost" hatası | Ekran kartı sürücüsünü güncelle, diğer ağır programları kapat. Olmazsa yavaş ama sağlam yol: ortam değişkeni `GL=swangle` ile üret (Mac: `GL=swangle npm run video -- <ad>`; Windows PowerShell: `$env:GL="swangle"; npm.cmd run video -- <ad>`) |
| "başka bir görüntü üretimi sürüyor" | Önceki üretim bitsin. Yarıda kapanan üretimin kilidini araç kendisi temizler |
| Üretim çok yavaş ya da bilgisayar donuyor | 8 GB bellekte tarayıcı ve diğer programları kapat; dizüstünü prize tak |
| Videoda titreme / bozuk kare | `npm run incele` hangi karede gösterir. Üretim sırasında oyun/başka video işi çalışmasın, yeniden üret |
| `kelimeler.json içinde "x" geçmiyor` | Metin değişmiş: `zaman.ts` içindeki `kb("x")` kelimesini yeni metne göre düzelt |
| "metin ile ses uyuşmuyor" | `metin.txt` ile okunan metin farklı. DUYULAN satırına bak: ses yanlışsa yeni kayıt, metin yanlışsa dosyayı düzelt |
| Altyazı zamanı kayık | `npm run ses -- <ad> medium` |
| Tabelada harf eksik | Yazı `Montserrat` ile çizilsin (`txt()`); el yazısı fontunda bazı Türkçe büyük harfler zayıf |
| Disk doldu | `.gecici` klasörünün içi üretim yokken silinebilir; bitmiş videolar `cikti/`'da |
| Claude "kullanım sınırına ulaşıldı" diyor | Sınır 5 saatlik ve haftalık pencerelerle yenilenir. Dosyalar kayıtlı: sonra aynı klasörde "kaldığın yerden devam et" yaz |
