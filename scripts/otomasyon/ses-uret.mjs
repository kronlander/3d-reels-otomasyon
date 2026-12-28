// 3 kaliteli ses destekli TTS üretici: ElevenLabs API -> Gemini TTS API -> Ücretsiz Edge Neural TTS (anahtar gerektirmez).
// Kullanım: node scripts/otomasyon/ses-uret.mjs <ad> <plan.json>
import fs from "node:fs";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { KOK, hata } from "../ortak.mjs";

const ad = process.argv[2];
const planYol = process.argv[3];
if (!ad || !planYol) hata("Kullanım: node scripts/otomasyon/ses-uret.mjs <ad> <plan.json>");

const plan = JSON.parse(fs.readFileSync(planYol, "utf8"));
const dil = (plan.dil || "tr").toLowerCase();
const senaryoDir = path.join(KOK, "senaryolar", ad);
fs.mkdirSync(senaryoDir, { recursive: true });

const ELEVEN_VOICES = {
  narrator: process.env.ELEVEN_VOICE_NARRATOR || "TX3LPaxmHKxFdv7VOQHJ", // Liam - Energetic Social Media Creator
  char1: process.env.ELEVEN_VOICE_CHAR1 || "FGY2WhTYpPnrIDTdsKH5",       // Laura - Enthusiast Social Media
  char2: process.env.ELEVEN_VOICE_CHAR2 || "IKne3meq5aSn9XLyUdCD",       // Charlie - Deep, Confident, Energetic
};

const GEMINI_VOICES = {
  narrator: process.env.GEMINI_VOICE_NARRATOR || "Puck",
  char1: process.env.GEMINI_VOICE_CHAR1 || "Kore",
  char2: process.env.GEMINI_VOICE_CHAR2 || "Charon",
};

const EDGE_VOICES =
  dil === "en"
    ? {
        narrator: { voice: "en-US-AndrewMultilingualNeural", rate: "+5%", pitch: "+0Hz" },
        char1: { voice: "en-US-AvaMultilingualNeural", rate: "+5%", pitch: "+0Hz" },
        char2: { voice: "en-US-BrianMultilingualNeural", rate: "+0%", pitch: "-6Hz" },
      }
    : {
        narrator: { voice: "tr-TR-AhmetNeural", rate: "+6%", pitch: "+0Hz" },
        char1: { voice: "tr-TR-EmelNeural", rate: "+4%", pitch: "+0Hz" },
        char2: { voice: "tr-TR-AhmetNeural", rate: "+2%", pitch: "-12Hz" },
      };

async function elevenTts(text, voiceId, outMp3) {
  const key = process.env.ELEVENLABS_API_KEY;
  const res = await fetch(`https://api.elevenlabs.io/v1/text-to-speech/${voiceId}`, {
    method: "POST",
    headers: {
      "xi-api-key": key,
      "Content-Type": "application/json",
      Accept: "audio/mpeg",
    },
    body: JSON.stringify({
      text,
      model_id: process.env.ELEVEN_MODEL || "eleven_turbo_v2_5",
      ...(dil === "tr" ? { language_code: "tr" } : {}),
      voice_settings: { stability: 0.42, similarity_boost: 0.80, style: 0.45, speed: 1.08, use_speaker_boost: true },
    }),
  });
  if (!res.ok) throw new Error(`ElevenLabs HTTP ${res.status}: ${await res.text()}`);
  fs.writeFileSync(outMp3, Buffer.from(await res.arrayBuffer()));
}

async function geminiTts(text, voiceName, outWavOrMp3) {
  const key = process.env.GEMINI_API_KEY;
  const model = process.env.GEMINI_TTS_MODEL || "gemini-2.5-flash-preview-tts";
  const res = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent?key=${key}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      contents: [{ parts: [{ text }] }],
      generationConfig: {
        responseModalities: ["AUDIO"],
        speechConfig: {
          voiceConfig: { prebuiltVoiceConfig: { voiceName } },
        },
      },
    }),
  });
  if (!res.ok) throw new Error(`Gemini TTS HTTP ${res.status}: ${await res.text()}`);
  const data = await res.json();
  const part = data.candidates?.[0]?.content?.parts?.find((p) => p.inlineData?.data);
  if (!part) throw new Error("Gemini TTS ses verisi döndürmedi");
  const raw = Buffer.from(part.inlineData.data, "base64");
  const mime = part.inlineData.mimeType || "audio/L16;rate=24000";
  const rawFile = `${outWavOrMp3}.raw`;
  fs.writeFileSync(rawFile, raw);

  if (mime.includes("L16") || mime.includes("pcm")) {
    const rateMatch = mime.match(/rate=(\d+)/);
    const rate = rateMatch ? rateMatch[1] : "24000";
    const conv = spawnSync("ffmpeg", ["-y", "-f", "s16le", "-ar", rate, "-ac", "1", "-i", rawFile, outWavOrMp3], { stdio: "pipe" });
    fs.rmSync(rawFile, { force: true });
    if (conv.status !== 0) throw new Error(`ffmpeg PCM dönüşüm hatası: ${conv.stderr?.toString()}`);
  } else {
    const conv = spawnSync("ffmpeg", ["-y", "-i", rawFile, outWavOrMp3], { stdio: "pipe" });
    fs.rmSync(rawFile, { force: true });
    if (conv.status !== 0) throw new Error(`ffmpeg ses dönüşüm hatası: ${conv.stderr?.toString()}`);
  }
}

function edgeTts(text, cfg, outMp3) {
  const args = [
    "--voice", cfg.voice,
    `--rate=${cfg.rate}`,
    `--pitch=${cfg.pitch}`,
    "--text", text,
    "--write-media", outMp3,
  ];
  let r = spawnSync("edge-tts", args, { stdio: "pipe" });
  if (r.status !== 0) {
    r = spawnSync("uvx", ["edge-tts", ...args], { stdio: "pipe" });
  }
  if (r.status !== 0) {
    throw new Error(`edge-tts hatası: ${r.stderr?.toString() || r.stdout?.toString()}`);
  }
}

const parcalarDir = path.join(senaryoDir, "parcalar");
fs.mkdirSync(parcalarDir, { recursive: true });

const hasEleven = Boolean(process.env.ELEVENLABS_API_KEY);
const hasGemini = Boolean(process.env.GEMINI_API_KEY);

const parcaYollari = [];
const temizCumleler = [];

for (let i = 0; i < plan.cekimler.length; i++) {
  const c = plan.cekimler[i];
  const metin = String(c.metin || "").trim();
  if (!metin) continue;
  temizCumleler.push(metin);

  const rol = ["narrator", "char1", "char2"].includes(c.ses) ? c.ses : "narrator";
  const parcaMp3 = path.join(parcalarDir, `p_${String(i).padStart(2, "0")}.mp3`);

  if (hasEleven) {
    try {
      console.log(`[TTS ElevenLabs:${rol}] ${metin}`);
      await elevenTts(metin, ELEVEN_VOICES[rol], parcaMp3);
    } catch (err) {
      console.warn(`[TTS ElevenLabs uyarısı -> Edge TTS'e geçiliyor]: ${err.message}`);
      const cfg = EDGE_VOICES[rol];
      edgeTts(metin, cfg, parcaMp3);
    }
  } else if (hasGemini) {
    console.log(`[TTS Gemini:${GEMINI_VOICES[rol]}] ${metin}`);
    await geminiTts(metin, GEMINI_VOICES[rol], parcaMp3);
  } else {
    const cfg = EDGE_VOICES[rol];
    console.log(`[TTS Edge:${cfg.voice}] ${metin}`);
    edgeTts(metin, cfg, parcaMp3);
  }
  parcaYollari.push(parcaMp3);
}

if (parcaYollari.length === 0) hata("Senaryoda okunacak cümle bulunamadı.");

const listTxt = path.join(parcalarDir, "concat.txt");
fs.writeFileSync(listTxt, parcaYollari.map((p) => `file '${p.replace(/'/g, "'\\''")}'`).join("\n"));

const sonMp3 = path.join(senaryoDir, "ses.mp3");
const merge = spawnSync("ffmpeg", ["-y", "-f", "concat", "-safe", "0", "-i", listTxt, "-c:a", "libmp3lame", "-b:a", "192k", sonMp3], { stdio: "pipe" });
if (merge.status !== 0) hata(`ffmpeg birleştirme hatası: ${merge.stderr?.toString()}`);

fs.writeFileSync(path.join(senaryoDir, "metin.txt"), temizCumleler.join(" ") + "\n");
console.log(`Ses hazır: ${path.relative(KOK, sonMp3)} (${parcaYollari.length} parça)`);
