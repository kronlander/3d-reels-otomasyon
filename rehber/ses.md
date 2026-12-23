# Ses rehberi

## Ses yolları (kullanıcıya seçtir)
| Yol | Ücret | Not |
|---|---|---|
| **A. ElevenLabs** (önerilen) | Ücretsiz planda aylık 10.000 kredi; Starter 6 $/ay (ilk ay 1 $), 30.000 kredi | Para kazanılan ya da reklam olan videoda ticari lisans gerekir: lisans Starter planında listeleniyor. Fiyatlar Aralık 2026; değişmiş olabilir. |
| **B. Kendi sesi** | Ücretsiz | Telefonun ses kaydediciyle, sessiz odada, telefona bir karış mesafeden. m4a olur. |

### A için kullanıcıya söylenecek adımlar
1. elevenlabs.io → hesap aç → **Text to Speech**.
2. Model: **Eleven v4** (listede varsa en yeni; yoksa v3). Dil ayarı gerekmez.
3. Ses seç: Voices → Turkish filtresi; "conversational / social media" etiketli, genç ve enerjik bir ses. İki ses dene, birini hep kullan (kanalın sesi olur).
4. Aşağıda verdiğin etiketli metni yapıştır → **Generate** → iki denemeyi de dinle → beğendiğini indir (Download).
5. Dosyayı sohbete sürükle ya da "indirdim" yaz.

**Etiketli metin:** cümle başına en çok bir İngilizce etiket, cümlelerin yarısında: `[casual]` `[excited]` `[sarcastic]` `[deadpan]` `[surprised]` `[sighs]` `[annoyed]` `[cheerful]`. Duraklama için "…". Etiketler yalnız bu kopyada olur; `metin.txt`'ye yazılmaz. Yanlış okunan kelimeyi yalnız bu kopyada okunuşuyla yaz ("Wi-Fi" → "vay fay").

Örnek: `[casual] Bu dükkanın önünde her gece uzun bir kuyruk oluyor. [deadpan] Ama dükkan kapalı.`

## `npm run ses` ne yapar
0,6 sn'den uzun boşlukları 0,45'e indirir, sesi -14 LUFS'a getirir, her kelimenin zamanını bulur. İlk çalıştırmada ses tanıma modelini indirir. Zamanlar kayıksa daha büyük modelle dene: `npm run ses -- <ad> medium`.

## Miks: `senaryolar/<ad>/miks.json`
```json
{
  "tempo": 108,
  "bolumler": [[0, "neseli"], ["kimse", "sessiz"], ["meğer", "parlak"], ["kuyruk#2", "merak"]],
  "efektler": [["hop", "yoldan-0.1"], ["damga", "kapalı"], ["pat", 12.4, -3]],
  "ortam": [["gece", 0, "son"]]
}
```
- **Zaman:** saniye ya da metindeki kelime. `"kuyruk#2"` ikinci geçiş, `"+0.3"` / `"-0.1"` kaydırma, `"son"` metnin sonu. Kelime kullan: ses değişince miks kendiliğinden uyar.
- **Havalar:** `neseli` (hafif ritim), `gergin` (seyrek, alçak), `sessiz` (neredeyse boş; komik sessizlik), `parlak` (açıklama anı), `dolu` (tam ritim, kalabalık), `merak` (müzik kutusu), `yok`. Hikaye vuruşlarında değiştir: genelde 3-5 bölüm.
- **Efektler:** `pat` belirme, `tik` dokunma, `damga` vurgu, `hop` geçiş, `parilti` fikir/sihir, `bozul` hüsran, `kepenk_ac`, `kepenk_kapa`, `adim`, `otobus`, `zil` kapı/telefon, `vizilti` floresan, `patlar` peş peşe belirme. Üçüncü değer ses farkı (dB). Saniyede birden fazla koyma; hep bir görüntüye bağla.
- **Ortam:** `gece`, `gunduz`, `kalabalik`, `oda`, `yagmur`: `[tür, başlangıç, bitiş]`.
- Müzik ve efektler `scripts/ses/miks.py` içinde kodla üretilir, telif sorunu yoktur. Yeni efekt gerekiyorsa orada `EF` sözlüğüne kısa bir fonksiyon ekle.
- Kullanıcı kendi müziğini isterse: lisanslı olduğundan emin ol; trend müzik için videoyu `"bolumler": [[0, "yok"]]` ile üret, müziği uygulamanın içinden ekletsin.
