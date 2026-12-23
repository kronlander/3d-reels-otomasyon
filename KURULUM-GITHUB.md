# GitHub Bulut Otomasyonu Kurulumu

Bu proje bilgisayarında **yer kaplamadan** her gün GitHub Actions üzerinde otomatik çalışacak şekilde ayarlandı:
- **Günlük Üretim:** 3 Shorts (Psikoloji/Para, Esnaf/Günlük Hayat, Ters Köşe Gizem) + 1 farklı Uzun Hikaye Videosu
- **MrBeast Çoklu Dil Desteği:** İstersen `tr,en` seçerek aynı videoyu hem Türkçe hem İngilizce çıkarabilirsin.
- **3 Kaliteli Ses:** Anlatıcı + 2 karakter sesi (ElevenLabs API veya Gemini TTS).
- **Çıktılar:** `.mp4` video + `_kapak.jpg` + `_meta.json` (başlık, açıklama, etiketler).

---

## 1. GitHub'a Yükle
GitHub'da **Private (Özel)** bir repo açtıktan sonra bu klasörden şu komutları çalıştır (veya bana repo linkini ver, ben göndereyim):

```bash
git remote add origin https://github.com/KULLANICI_ADIN/REPO_ADIN.git
git push -u origin main
```

---

## 2. GitHub Secrets (API Anahtarları) Ekle
GitHub reponda **Settings → Secrets and variables → Actions → New repository secret** kısmına gir:

### Zorunlu:
- `GEMINI_API_KEY` → Senaryo, başlık/açıklama/etiket üretimi (ve ElevenLabs yoksa seslendirme) için.

### İsteğe Bağlı (Daha Kaliteli 3 Ses İçin):
- `ELEVENLABS_API_KEY` → ElevenLabs API anahtarın.
- `ELEVEN_VOICE_NARRATOR`, `ELEVEN_VOICE_CHAR1`, `ELEVEN_VOICE_CHAR2` → Özel ses ID'lerin (boş bırakırsan varsayılan 3 ses kullanılır).

### Otomatik Paylaşım İçin:
- **YouTube:** `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`
- **Instagram & TikTok:** `UPLOAD_WEBHOOK_URL` (Zapier / n8n / Upload-Post webhook adresin — video, kapak ve başlık/açıklama/etiket JSON'ını otomatik alır).

*(Sosyal medya anahtarlarını henüz eklemesen bile sistem her gün videoları üretip **Actions → Artifacts** kısmında indirilmeye hazır tutar.)*

---

## 3. İlk Testi Çalıştır
1. GitHub reponda **Actions** sekmesine gir.
2. Soldan **Günlük 3D Video & Shorts Otomasyonu** seç.
3. Sağdan **Run workflow** → Mod: `tek-test`, Diller: `tr` (veya `tr,en`) seçip çalıştır.
4. Bittikten sonra her gün **09:00 TR** saatinde otomatik çalışmaya devam eder.
