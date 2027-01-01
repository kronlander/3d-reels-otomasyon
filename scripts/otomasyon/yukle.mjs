// Üretilen videoyu + meta verisini YouTube'a ve/veya Webhook'a (Instagram/TikTok köprüsü) yükler.
// Kullanım: node scripts/otomasyon/yukle.mjs <ad> <meta.json>
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { KOK, hata } from "../ortak.mjs";

const ad = process.argv[2];
const metaYol = process.argv[3];
if (!ad || !metaYol) hata("Kullanım: node scripts/otomasyon/yukle.mjs <ad> <meta.json>");

const meta = JSON.parse(fs.readFileSync(metaYol, "utf8"));
const videoYol = path.join(KOK, "cikti", `${ad}.mp4`);
const kapakYol = path.join(KOK, "cikti", `${ad}_kapak.jpg`);

if (!fs.existsSync(videoYol)) hata(`Video bulunamadı: ${videoYol}`);

async function youtubeYukle() {
  const { YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN } = process.env;
  if (!YT_CLIENT_ID || !YT_CLIENT_SECRET || !YT_REFRESH_TOKEN) {
    console.log("[YouTube] API bilgileri (YT_CLIENT_ID / YT_CLIENT_SECRET / YT_REFRESH_TOKEN) tanımlı değil, atlanıyor.");
    return null;
  }

  // 1. Access token al
  const tokenRes = await fetch("https://oauth2.googleapis.com/token", {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({
      client_id: YT_CLIENT_ID,
      client_secret: YT_CLIENT_SECRET,
      refresh_token: YT_REFRESH_TOKEN,
      grant_type: "refresh_token",
    }),
  });
  if (!tokenRes.ok) throw new Error(`YouTube OAuth hatası: ${await tokenRes.text()}`);
  const { access_token } = await tokenRes.json();

  // 2. Resumable upload başlat
  const videoSize = fs.statSync(videoYol).size;
  const bodyMeta = {
    snippet: {
      title: String(meta.baslik || ad).slice(0, 100),
      description: String(meta.aciklama || ""),
      tags: Array.isArray(meta.etiketler) ? meta.etiketler.slice(0, 20) : [],
      categoryId: "24", // Entertainment
    },
    status: {
      privacyStatus: process.env.YT_PRIVACY || "public",
      selfDeclaredMadeForKids: false,
    },
  };

  const initRes = await fetch(
    "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
    {
      method: "POST",
      headers: {
        Authorization: `Bearer ${access_token}`,
        "Content-Type": "application/json; charset=UTF-8",
        "X-Upload-Content-Length": String(videoSize),
        "X-Upload-Content-Type": "video/mp4",
      },
      body: JSON.stringify(bodyMeta),
    }
  );
  if (!initRes.ok) throw new Error(`YouTube upload init hatası: ${await initRes.text()}`);
  const uploadUrl = initRes.headers.get("location");
  if (!uploadUrl) throw new Error("YouTube upload location URL alınamadı.");

  const videoBytes = fs.readFileSync(videoYol);
  const upRes = await fetch(uploadUrl, {
    method: "PUT",
    headers: {
      "Content-Length": String(videoSize),
      "Content-Type": "video/mp4",
    },
    body: videoBytes,
  });
  if (!upRes.ok) throw new Error(`YouTube video upload hatası: ${await upRes.text()}`);
  const ytData = await upRes.json();
  console.log(`[YouTube] Yüklendi: https://youtube.com/watch?v=${ytData.id}`);

  // Kapak yükle (yalnızca normal videolarda; Shorts'ta da desteklenir ama hata verirse akışı bozmasın)
  if (fs.existsSync(kapakYol)) {
    try {
      const thumbRes = await fetch(
        `https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId=${ytData.id}`,
        {
          method: "POST",
          headers: {
            Authorization: `Bearer ${access_token}`,
            "Content-Type": "image/jpeg",
          },
          body: fs.readFileSync(kapakYol),
        }
      );
      if (thumbRes.ok) console.log(`[YouTube] Kapak ayarlandı: ${ytData.id}`);
    } catch (e) {
      console.warn(`[YouTube] Kapak yüklenemedi (önemli değil): ${e.message}`);
    }
  }
  return ytData.id;
}

async function webhookGonder() {
  const url = process.env.UPLOAD_WEBHOOK_URL;
  if (!url) {
    console.log("[Webhook] UPLOAD_WEBHOOK_URL tanımlı değil (Instagram/TikTok köprüsü), atlanıyor.");
    return;
  }
  // Make.com webhook 5 MB limiti aşılırsa süreye göre bitrate hesaplayıp <3.8 MB sıkıştır
  let gonderilecekYol = videoYol;
  let geciciKopya = null;
  if (fs.statSync(videoYol).size > 4_200_000) {
    geciciKopya = path.join(os.tmpdir(), `${ad}_webhook.mp4`);
    const probe = spawnSync("ffprobe", [
      "-v", "error", "-show_entries", "format=duration",
      "-of", "default=noprint_wrappers=1:nokey=1", videoYol,
    ], { encoding: "utf8" });
    const sure = Math.max(10, parseFloat(probe.stdout?.trim() || "35") || 35);
    // Hedef: video + ses + kapak toplam ~4.3 MB (Make.com 5 MB sınırının altında, maksimum kalite)
    const hedefKbps = Math.max(250, Math.min(1300, Math.floor((4.2 * 8192) / sure) - 64));
    const scale = sure > 55 ? "scale=540:-2" : "scale=720:-2";
    console.log(`[Webhook] Video >4.2MB (${sure.toFixed(1)}s), ${hedefKbps}k bitrate ile sıkıştırılıyor...`);
    const r = spawnSync("ffmpeg", [
      "-y", "-i", videoYol,
      "-vf", scale,
      "-c:v", "libx264", "-preset", "veryfast", "-b:v", `${hedefKbps}k`, "-maxrate", `${Math.round(hedefKbps * 1.25)}k`, "-bufsize", `${hedefKbps * 2}k`,
      "-c:a", "aac", "-b:a", "64k",
      geciciKopya,
    ], { stdio: "pipe" });
    if (r.status === 0 && fs.existsSync(geciciKopya)) {
      gonderilecekYol = geciciKopya;
      console.log(`[Webhook] Sıkıştırılmış boyut: ${(fs.statSync(gonderilecekYol).size / 1e6).toFixed(2)} MB`);
    }
  }

  // Instagram Reels için herkese açık hızlı MP4 + Kapak URL'si üret (öncelik: GitHub Public Release CDN -> litterbox -> tmpfiles)
  let videoUrl = "";
  let kapakUrl = "";
  if (process.env.GH_TOKEN) {
    try {
      const chk = spawnSync("gh", ["release", "view", "ig-cdn"], { cwd: KOK, stdio: "ignore" });
      if (chk.status !== 0) {
        spawnSync("gh", ["release", "create", "ig-cdn", "--title", "Instagram CDN", "--notes", "Geçici IG Reels bağlantıları"], { cwd: KOK, stdio: "ignore" });
      }
      const up = spawnSync("gh", ["release", "upload", "ig-cdn", gonderilecekYol, "--clobber"], { cwd: KOK, stdio: "pipe" });
      if (up.status === 0) {
        const assetName = path.basename(gonderilecekYol);
        const repoSlug = process.env.GITHUB_REPOSITORY || "kronlander/3d-reels-otomasyon";
        videoUrl = `https://github.com/${repoSlug}/releases/download/ig-cdn/${encodeURIComponent(assetName)}`;
        console.log(`[Webhook] Geçici Instagram Video URL (GitHub CDN): ${videoUrl}`);
      }
      if (fs.existsSync(kapakYol)) {
        const upK = spawnSync("gh", ["release", "upload", "ig-cdn", kapakYol, "--clobber"], { cwd: KOK, stdio: "pipe" });
        if (upK.status === 0) {
          const kName = path.basename(kapakYol);
          const repoSlug = process.env.GITHUB_REPOSITORY || "kronlander/3d-reels-otomasyon";
          kapakUrl = `https://github.com/${repoSlug}/releases/download/ig-cdn/${encodeURIComponent(kName)}`;
          console.log(`[Webhook] Kapak URL (GitHub CDN): ${kapakUrl}`);
        }
      }
    } catch (e) {
      console.warn(`[Webhook] GitHub CDN URL hatası: ${e.message}`);
    }
  }
  const buf = fs.readFileSync(gonderilecekYol);
  if (!videoUrl) {
    try {
      const lbForm = new FormData();
      lbForm.append("reqtype", "fileupload");
      lbForm.append("time", "1h");
      lbForm.append("fileToUpload", new Blob([buf], { type: "video/mp4" }), `${ad}.mp4`);
      const lbRes = await fetch("https://litterbox.catbox.moe/resources/internals/api.php", { method: "POST", body: lbForm });
      if (lbRes.ok) {
        const txt = (await lbRes.text()).trim();
        if (txt.startsWith("https://")) {
          videoUrl = txt;
          console.log(`[Webhook] Geçici Instagram Video URL (litterbox): ${videoUrl}`);
        }
      }
    } catch (e) {
      console.warn(`[Webhook] litterbox URL hatası: ${e.message}`);
    }
  }
  if (!videoUrl) {
    try {
      const tfForm = new FormData();
      tfForm.append("file", new Blob([buf], { type: "video/mp4" }), `${ad}.mp4`);
      const tfRes = await fetch("https://tmpfiles.org/api/v1/upload", { method: "POST", body: tfForm });
      if (tfRes.ok) {
        const tfJson = await tfRes.json();
        const rawUrl = tfJson?.data?.url || "";
        if (rawUrl.startsWith("https://tmpfiles.org/")) {
          videoUrl = rawUrl.replace("https://tmpfiles.org/", "https://tmpfiles.org/dl/");
          console.log(`[Webhook] Geçici Instagram Video URL (tmpfiles): ${videoUrl}`);
        }
      }
    } catch (e) {
      console.warn(`[Webhook] tmpfiles URL hatası: ${e.message}`);
    }
  }

  const form = new FormData();
  form.append("baslik", String(meta.baslik || ad));
  form.append("aciklama", String(meta.aciklama || ""));
  form.append("etiketler", Array.isArray(meta.etiketler) ? meta.etiketler.join(", ") : "");
  form.append("tip", String(meta.tip || "short"));
  form.append("dil", String(meta.dil || "tr"));
  form.append("videoUrl", videoUrl);
  form.append("kapakUrl", kapakUrl);
  form.append("meta", JSON.stringify(meta));
  form.append("video", new Blob([fs.readFileSync(gonderilecekYol)], { type: "video/mp4" }), `${ad}.mp4`);
  if (fs.existsSync(kapakYol)) {
    form.append("kapak", new Blob([fs.readFileSync(kapakYol)], { type: "image/jpeg" }), `${ad}_kapak.jpg`);
  }
  const res = await fetch(url, { method: "POST", body: form });
  if (geciciKopya) fs.rmSync(geciciKopya, { force: true });
  if (!res.ok) throw new Error(`Webhook HTTP ${res.status}: ${await res.text()}`);
  console.log(`[Webhook] IG/TikTok/YT köprüsüne gönderildi (${res.status}).`);
}

async function tiktokYukle() {
  let token = process.env.TT_ACCESS_TOKEN;
  const { TT_CLIENT_KEY, TT_CLIENT_SECRET, TT_REFRESH_TOKEN } = process.env;
  if (!token && TT_CLIENT_KEY && TT_CLIENT_SECRET && TT_REFRESH_TOKEN) {
    const tRes = await fetch("https://open.tiktokapis.com/v2/oauth/token/", {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: new URLSearchParams({
        client_key: TT_CLIENT_KEY,
        client_secret: TT_CLIENT_SECRET,
        grant_type: "refresh_token",
        refresh_token: TT_REFRESH_TOKEN,
      }),
    });
    if (!tRes.ok) throw new Error(`TikTok OAuth hatası: ${await tRes.text()}`);
    const tData = await tRes.json();
    if (!tData.access_token) throw new Error(`TikTok OAuth token alınamadı: ${JSON.stringify(tData)}`);
    token = tData.access_token;
  }
  if (!token) {
    console.log("[TikTok] TT_ACCESS_TOKEN veya TT_REFRESH_TOKEN tanımlı değil, atlanıyor.");
    return;
  }
  const videoBytes = fs.readFileSync(videoYol);
  const videoSize = videoBytes.length;
  const title = `${String(meta.baslik || ad)} ${Array.isArray(meta.etiketler) ? meta.etiketler.map((t) => `#${t.replace(/\s+/g, "")}`).join(" ") : ""}`.slice(0, 150);

  const postInit = async (privacy) =>
    fetch("https://open.tiktokapis.com/v2/post/publish/video/init/", {
      method: "POST",
      headers: {
        Authorization: `Bearer ${token}`,
        "Content-Type": "application/json; charset=UTF-8",
      },
      body: JSON.stringify({
        post_info: {
          title,
          privacy_level: privacy,
          disable_duet: false,
          disable_comment: false,
          disable_stitch: false,
        },
        source_info: {
          source: "FILE_UPLOAD",
          video_size: videoSize,
          chunk_size: videoSize,
          total_chunk_count: 1,
        },
      }),
    });

  let initRes = await postInit(process.env.TT_PRIVACY || "PUBLIC_TO_EVERYONE");
  if (!initRes.ok) {
    const errTxt = await initRes.text();
    console.warn(`[TikTok] PUBLIC_TO_EVERYONE reddedildi (${initRes.status}): ${errTxt} -> SELF_ONLY deneniyor...`);
    initRes = await postInit("SELF_ONLY");
    if (!initRes.ok) throw new Error(`TikTok init HTTP ${initRes.status}: ${await initRes.text()}`);
  }
  const initData = await initRes.json();
  const uploadUrl = initData?.data?.upload_url;
  if (!uploadUrl) throw new Error(`TikTok upload_url alınamadı: ${JSON.stringify(initData)}`);

  const putRes = await fetch(uploadUrl, {
    method: "PUT",
    headers: {
      "Content-Range": `bytes 0-${videoSize - 1}/${videoSize}`,
      "Content-Type": "video/mp4",
    },
    body: videoBytes,
  });
  if (!putRes.ok) throw new Error(`TikTok upload HTTP ${putRes.status}: ${await putRes.text()}`);
  console.log(`[TikTok] Yüklendi (publish_id: ${initData?.data?.publish_id})`);
}

const sadeceYoutube = meta.tur === "uzun" || meta.tip === "video" || /-video[0-9]*-/.test(ad);

try { await youtubeYukle(); } catch (e) { console.error("[YouTube HATA]", e.message); }
if (sadeceYoutube) {
  console.log("[Uzun Video] Yalnızca YouTube'a yüklendi (Instagram/TikTok atlandı).");
} else {
  try { await webhookGonder(); } catch (e) { console.error("[Webhook HATA]", e.message); }
  try { await tiktokYukle(); } catch (e) { console.error("[TikTok HATA]", e.message); }
}
