// Günlük bulut otomasyonu: 3 Shorts + 1 Uzun Video üretir (çoklu dil + 3 ses destekli), kapak & meta hazırlar, yükler.
// Kullanım: node scripts/otomasyon/gunluk.mjs [--mod=gunluk|tek-test] [--diller=tr|tr,en]
import fs from "node:fs";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { KOK, hata } from "../ortak.mjs";

const args = Object.fromEntries(
  process.argv.slice(2).map((a) => {
    const [k, v] = a.replace(/^--/, "").split("=");
    return [k, v ?? "true"];
  })
);

const MOD = args.mod || process.env.URETIM_MODU || "gunluk"; // gunluk | tek-test | tek-short | tek-video
const SADECE_URET = args["sadece-uret"] === "true" || process.env.SADECE_URET === "1";
const DILLER = (args.diller || process.env.URETIM_DILLERI || "tr")
  .split(",")
  .map((s) => s.trim().toLowerCase())
  .filter(Boolean);

const GEMINI_KEY = process.env.GEMINI_API_KEY;
const kuyrukYol = path.join(KOK, "senaryolar", "kuyruk.json");
const kuyruk = fs.existsSync(kuyrukYol) ? JSON.parse(fs.readFileSync(kuyrukYol, "utf8")) : [];

const gecmisYol = path.join(KOK, "senaryolar", "gecmis.json");
const gecmis = fs.existsSync(gecmisYol) ? JSON.parse(fs.readFileSync(gecmisYol, "utf8")) : [];

function calistir(cmd, cmdArgs, extraEnv = {}) {
  console.log(`\n> ${cmd} ${cmdArgs.join(" ")}`);
  const r = spawnSync(cmd, cmdArgs, {
    cwd: KOK,
    stdio: "inherit",
    env: { ...process.env, ...extraEnv },
  });
  if (r.status !== 0) throw new Error(`Komut başarısız (${r.status}): ${cmd} ${cmdArgs.join(" ")}`);
}

async function geminiJson(prompt) {
  const model = process.env.GEMINI_TEXT_MODEL || "gemini-2.5-flash";
  const res = await fetch(
    `https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent?key=${GEMINI_KEY}`,
    {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        contents: [{ parts: [{ text: prompt }] }],
        generationConfig: {
          responseMimeType: "application/json",
          temperature: 0.9,
        },
      }),
    }
  );
  if (!res.ok) throw new Error(`Gemini API HTTP ${res.status}: ${await res.text()}`);
  const data = await res.json();
  const txt = data.candidates?.[0]?.content?.parts?.[0]?.text;
  if (!txt) throw new Error("Gemini boş yanıt döndürdü.");
  return JSON.parse(txt);
}

const bugun = new Date().toISOString().slice(0, 10).replace(/-/g, "");

const gorevListesi =
  MOD === "tek-test" || MOD === "tek-short"
    ? [{ kod: `short-${Date.now().toString().slice(-4)}`, tip: "short", kategori: "Psikoloji & Para / İnsan Davranışı (ilk 3 sn şok kancalı)" }]
    : MOD === "tek-video"
      ? [{ kod: `video-${Date.now().toString().slice(-4)}`, tip: "video", kategori: "Shorts'tan tamamen farklı, uzun soluklu (60-80 sn) sürükleyici 3D hikaye" }]
      : [
          { kod: "short1", tip: "short", kategori: "Psikoloji, Para ve İnsan Davranışı (merak + şaşırtıcı gerçek)" },
          { kod: "short2", tip: "short", kategori: "Günlük Hayat, Esnaf & Ofis Absürtlükleri (komik, paylaşılabilir)" },
          { kod: "short3", tip: "short", kategori: "Ters Köşe Mini Gizem ('Meğer...' ile son saniye sürprizi)" },
          { kod: "video1", tip: "video", kategori: "Doğsaydın Stili Uzun Video (Sabah 10:00 TR)" },
          { kod: "video2", tip: "video", kategori: "Doğsaydın Stili Uzun Video (Akşam 21:00 TR)" },
        ];

for (const gorev of gorevListesi) {
  for (const dil of DILLER) {
    const ad = `auto-${bugun}-${gorev.kod}-${dil}`.toLowerCase();
    if (gorev.tip === "video") {
      calistir("node", ["scripts/otomasyon/uzun-dogsaydin.mjs", `--cikti-ad=${ad}`]);
      if (!SADECE_URET) {
        calistir("node", ["scripts/otomasyon/yukle.mjs", ad, `cikti/${ad}_meta.json`]);
      }
      continue;
    }
    const dilAdi = dil === "en" ? "İngilizce (Natural US English)" : "Türkçe (doğal konuşma dili)";
    const hedefKelime = gorev.tip === "video" ? "110-140 kelime, 8-10 çekim" : "50-75 kelime, 5-6 çekim";

    const sonGecmis = gecmis.slice(-15).map((g) => g.konu).join(" | ") || "yok";

    const prompt = `Sen viral 3D çizgi film Shorts/Reels/TikTok senaristi ve yönetmenisin ("Alternatif Evren / Sen Hikayesi" formatı).
Aşağıdaki kurallara göre TEK BİR JSON üret:
- Tip: ${gorev.tip}
- Kategori: ${gorev.kategori}
- Dil: ${dilAdi}
- Uzunluk: ${hedefKelime}
- Daha önce işlenen konular (TEKRAR ETME): ${sonGecmis}

Viral Yapı Kuralları:
1. "Sen" diliyle başla: garip bir dünya/şehir kuralı koy (ör: "Herkesin kafasının üstünde şans puanı yazan bir şehirde doğuyorsun...").
2. Ana karakter (sen) en düşük/en garip/en işe yaramaz görünen özelliği seçsin ya da kuralın kurbanı olsun; etraftakiler gülsün.
3. Tam sonunda o "işe yaramaz" özelliğin aslında en güçlü şey olduğu ortaya çıksın (ters köşe!).
4. Son cümlede herkesi tartışmaya çekecek net bir seçim sorusu sor ve "Yoruma yaz!" de (ör: "Sen olsan bir milyon lirayı mı seçerdin yoksa zamanı geri almayı mı? Yoruma yaz!").
5. Her çekimde 3 farklı ses rolünden biri kullanılabilir: "narrator" (anlatıcı), "char1" (ana karakter), "char2" (rakip/kalabalık).
6. Sayıları okunuşuyla yaz (ör: "yüz kelime", "sıfır puan"). Set olarak "ofis", "ev_ic" veya "dukkan" seç.

JSON Şeması (kesinlikle bu alanları döndür):
{
  "konu": "kısa konu özeti",
  "set": "dukkan" | "kafe" | "ev",
  "tabelalar": ["TABELA1", "TABELA2", "TABELA3"],
  "karakterler": [
    { "jacket": "#3a6ad8", "pants": "#2a2a3a", "hat": "cap", "cap": "#e8443a" },
    { "jacket": "#f08a2c", "pants": "#2a2a3a", "hat": "none" }
  ],
  "cekimler": [
    {
      "metin": "Okunacak net cümle",
      "ses": "narrator" | "char1" | "char2",
      "isik": "gunduz" | "gece" | "ic_sicak" | "aksam",
      "kamera": "genis" | "yakin" | "kaydir" | "yukari",
      "expr1": "smile" | "shock" | "dazed" | "nervous" | "stern" | "awe" | "grin",
      "expr2": "neutral" | "smile" | "shock" | "nervous",
      "prop1": "phone" | "shrug" | "hip" | "dance" | null,
      "balon": "kısa tepki veya null",
      "efekt": "pat" | "hop" | "damga" | "parilti" | "bozul" | "zil" | null,
      "hava": "neseli" | "gergin" | "sessiz" | "parlak" | "dolu" | "merak"
    }
  ],
  "kapakSatir": "~ÜST SATIR / #SARI VURGU",
  "meta": {
    "baslik": "Dikkat çekici SEO başlık (max 90 karakter)",
    "aciklama": "Kısa açıklama + etkileşim sorusu + 3-5 hashtag",
    "etiketler": ["etiket1", "etiket2", "etiket3", "etiket4", "etiket5"]
  }
}`;

    console.log(`\n==============================`);
    console.log(`ÜRETİLİYOR: ${ad} (${gorev.tip} / ${dil})`);
    console.log(`==============================`);

    let plan;
    const kuyrukIdx = kuyruk.findIndex((item) => !item.kullanildi && (item.tip || "short") === gorev.tip && (item.dil || "tr") === dil);
    if (kuyrukIdx !== -1) {
      plan = kuyruk[kuyrukIdx];
      console.log(`[Kuyruk] Hazır senaryo kullanılıyor: ${plan.konu}`);
    } else if (GEMINI_KEY) {
      plan = await geminiJson(prompt);
    } else {
      hata(`Hazır senaryo kuyruğunda (${gorev.tip}/${dil}) için içerik kalmadı ve GEMINI_API_KEY tanımlı değil.`);
    }
    plan.dil = dil;

    // 0. Video klasörünü aç (ornek'ten kopyala)
    if (!fs.existsSync(path.join(KOK, "src/videolar", ad))) {
      calistir("npm", ["run", "yeni", "--", ad]);
    }

    const senaryoDir = path.join(KOK, "senaryolar", ad);
    fs.mkdirSync(senaryoDir, { recursive: true });
    const planYol = path.join(senaryoDir, "plan.json");
    fs.writeFileSync(planYol, JSON.stringify(plan, null, 2));

    // 1. Ses üret (3 kaliteli ses)
    calistir("node", ["scripts/otomasyon/ses-uret.mjs", ad, planYol]);

    // 2. Kelime zamanlaması (Whisper)
    const sesArgs = ["run", "ses", "--", ad];
    if (dil !== "tr") {
      // scripts/ses/ses.py Türkçe varsayılan olabilir; ortam/argüman desteklemezse normal çalışır
    }
    calistir("npm", sesArgs);

    // 3. Sahne kodunu üret ve liste.ts'e ekle
    calistir("node", ["scripts/otomasyon/sahne-uret.mjs", ad, planYol]);

    // 4. Müzik + efekt miksi
    calistir("npm", ["run", "miks", "--", ad]);

    // 5. TypeScript kontrolü
    calistir("npm", ["run", "tip"]);

    // 6. Tam video render (Bulut için GL=swangle)
    calistir("npm", ["run", "video", "--", ad], { GL: process.env.GL || "swangle" });

    // 7. Kapak üret (orta kareden)
    const kelimeler = JSON.parse(fs.readFileSync(path.join(KOK, "src/videolar", ad, "kelimeler.json"), "utf8"));
    const sonSn = kelimeler.length ? (kelimeler[kelimeler.length - 1].e ?? kelimeler[kelimeler.length - 1].end ?? 20) : 20;
    const kapakKare = Math.max(30, Math.round((sonSn * 30) / 2));
    calistir("npm", ["run", "kare", "--", ad, String(kapakKare), "1", "sade"], { GL: process.env.GL || "swangle" });
    calistir("npm", ["run", "kapak", "--", ad, String(kapakKare), plan.kapakSatir || "~BUNU BİLİYOR MUYDUN / #İZLE"]);

    // 8. Meta dosyasını cikti/ içine yaz
    const metaOut = {
      ad,
      tarih: new Date().toISOString(),
      tip: gorev.tip,
      dil,
      konu: plan.konu,
      ...plan.meta,
    };
    const metaYol = path.join(KOK, "cikti", `${ad}_meta.json`);
    fs.writeFileSync(metaYol, JSON.stringify(metaOut, null, 2));

    // 9. Sosyal medya yükleme (SADECE_URET=1 ise atlanır, gece havuzuna konur)
    if (!SADECE_URET) {
      calistir("node", ["scripts/otomasyon/yukle.mjs", ad, metaYol]);
    } else {
      console.log(`[Hazır Havuz] ${ad} üretildi, paylaşım saatini bekliyor.`);
    }

    if (kuyrukIdx !== -1) {
      kuyruk[kuyrukIdx].kullanildi = true;
      fs.writeFileSync(kuyrukYol, JSON.stringify(kuyruk, null, 2));
    }
    gecmis.push({ tarih: bugun, ad, tip: gorev.tip, dil, konu: plan.konu });
    fs.writeFileSync(gecmisYol, JSON.stringify(gecmis, null, 2));
  }
}

console.log("\nGünlük bulut üretimi tamamlandı!");
