// Dogsaydin-stili (2D Canvas Işık & Kukla) uzun video üreticisi.
// Kullanım: node scripts/otomasyon/uzun-dogsaydin.mjs [--cikti-ad=auto-20270101-video1-tr]
import fs from "node:fs";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { KOK, hata } from "../ortak.mjs";
const ciktiYolu = (ad) => path.join(KOK, "cikti", ad);

const args = Object.fromEntries(
  process.argv.slice(2).map((a) => {
    const [k, v] = a.replace(/^--/, "").split("=");
    return [k, v ?? "true"];
  })
);

const DOGSAYDIN_DIR = path.join(KOK, "dogsaydin", "2-kahveci");
const KUYRUK_YOL = path.join(KOK, "senaryolar", "uzun_kuyruk.json");
const GECMIS_YOL = path.join(KOK, "senaryolar", "uzun_gecmis.json");

const TEST_SAHNE = args["test-sahne"] === "true";

function siradakiSenaryo() {
  if (!fs.existsSync(KUYRUK_YOL)) hata(`uzun_kuyruk.json bulunamadı: ${KUYRUK_YOL}`);
  const kuyruk = JSON.parse(fs.readFileSync(KUYRUK_YOL, "utf8"));
  if (!kuyruk.length) hata("uzun_kuyruk.json boş!");
  if (TEST_SAHNE) {
    const s = JSON.parse(JSON.stringify(kuyruk[0]));
    s.bolumler = s.bolumler.slice(0, 4);
    return s;
  }
  let gecmis = fs.existsSync(GECMIS_YOL) ? JSON.parse(fs.readFileSync(GECMIS_YOL, "utf8")) : [];
  let secilen = kuyruk.find((s) => !gecmis.includes(s.id));
  if (!secilen) {
    gecmis = [];
    secilen = kuyruk[0];
  }
  gecmis.push(secilen.id);
  fs.writeFileSync(GECMIS_YOL, JSON.stringify(gecmis, null, 2));
  return secilen;
}

function ffprobeSure(sesYol) {
  const r = spawnSync("ffprobe", ["-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", sesYol], { encoding: "utf8" });
  const d = parseFloat((r.stdout || "").trim());
  return Number.isFinite(d) && d > 1 ? d : 45;
}

function alignmentToWords(text, alignment) {
  const chars = alignment?.characters || [];
  const starts = alignment?.character_start_times_seconds || [];
  const ends = alignment?.character_end_times_seconds || [];
  if (!chars.length) return null;

  const words = [];
  let cur = "";
  let ws = null;
  let we = null;
  for (let i = 0; i < chars.length; i++) {
    const ch = chars[i];
    if (/\s/.test(ch)) {
      if (cur) {
        words.push({ w: cur, s: +ws.toFixed(3), e: +we.toFixed(3) });
        cur = "";
        ws = null;
        we = null;
      }
    } else {
      if (ws === null) ws = starts[i] ?? 0;
      we = ends[i] ?? ws + 0.2;
      cur += ch;
    }
  }
  if (cur) words.push({ w: cur, s: +ws.toFixed(3), e: +we.toFixed(3) });
  return words.length ? words : null;
}

function fallbackWords(text, duration) {
  const tokens = text.trim().split(/\s+/).filter(Boolean);
  const weights = tokens.map((t) => Math.max(2, t.replace(/[^\p{L}\p{N}]/gu, "").length));
  const totalW = weights.reduce((a, b) => a + b, 0) || 1;
  const speakDur = Math.max(5, duration - 0.4);
  let t = 0.15;
  return tokens.map((w, i) => {
    const d = (weights[i] / totalW) * speakDur;
    const item = { w, s: +t.toFixed(3), e: +(t + d).toFixed(3) };
    t += d;
    return item;
  });
}

async function sesVeZamanUret(text, outMp3) {
  const elevenKey = process.env.ELEVENLABS_API_KEY;
  const voiceId = process.env.ELEVEN_VOICE_NARRATOR || "TX3LPaxmHKxFdv7VOQHJ";
  if (elevenKey) {
    try {
      const res = await fetch(`https://api.elevenlabs.io/v1/text-to-speech/${voiceId}/with-timestamps`, {
        method: "POST",
        headers: { "xi-api-key": elevenKey, "Content-Type": "application/json" },
        body: JSON.stringify({
          text,
          model_id: process.env.ELEVEN_MODEL || "eleven_turbo_v2_5",
          language_code: "tr",
          voice_settings: { stability: 0.48, similarity_boost: 0.8, style: 0.35, speed: 0.95, use_speaker_boost: true },
        }),
      });
      if (!res.ok) throw new Error(`ElevenLabs HTTP ${res.status}: ${await res.text()}`);
      const data = await res.json();
      if (!data.audio_base64) throw new Error("ElevenLabs audio_base64 boş");
      fs.writeFileSync(outMp3, Buffer.from(data.audio_base64, "base64"));
      const dur = ffprobeSure(outMp3);
      const words = alignmentToWords(text, data.alignment) || fallbackWords(text, dur);
      console.log(`ElevenLabs TTS + timestamps hazır (${dur.toFixed(2)}s, ${words.length} kelime).`);
      return { dur: +(dur + 1.4).toFixed(3), words };
    } catch (e) {
      console.warn("ElevenLabs başarısız, Edge TTS fallback'e geçiliyor:", e.message);
    }
  }

  const r = spawnSync("edge-tts", ["--voice", "tr-TR-AhmetNeural", "--rate=+4%", "--text", text, "--write-media", outMp3], { encoding: "utf8" });
  if (r.status !== 0) hata(`Edge TTS başarısız: ${r.stderr || r.stdout}`);
  const dur = ffprobeSure(outMp3);
  const words = fallbackWords(text, dur);
  console.log(`Edge TTS hazır (${dur.toFixed(2)}s, ${words.length} kelime).`);
  return { dur: +(dur + 1.4).toFixed(3), words };
}

function kahramanJsUret(senaryo) {
  const k = senaryo.karakter;
  const baslikTip = k.baslikTip || "sarik";
  const renk = JSON.stringify(k.renk || ["#256d6b", "#154544"]);
  const ten = JSON.stringify(k.ten || ["#d89f72", "#a87048", "#ecc098"]);
  const serit = k.serit || "#e0a93f";
  return `// Otomatik üretilmiş kahraman: ${senaryo.id}
const B_RENK = ${renk}, B_SERIT = ${JSON.stringify(serit)}, B_POST = ['#f2e8d2', '#c6b795'];
PORTRE.bekci = { ten: ${ten}, sac: ${JSON.stringify(k.sac || "#241610")}, biyik: ${JSON.stringify(k.biyik || "ince")}, sakal: ${JSON.stringify(k.sakal || "kirli")}, basi: ${JSON.stringify(baslikTip)}, giy: 'cepken', renk: B_RENK, goz: ${JSON.stringify(k.goz || "#3d2514")}, kas: 17, iri: 1.04 };
TEN.bekci = PORTRE.bekci.ten;
YEN.bekci = B_RENK;
KISI.bekci = { ten: [${JSON.stringify(k.ten[0])}, ${JSON.stringify(k.ten[1])}], sac: ${JSON.stringify(k.sac || "#241610")}, sacHi: '#4b362a', biyik: ${JSON.stringify(k.biyik || "ince")}, sakal: ${JSON.stringify(k.sakal === "kirli" ? "yok" : (k.sakal || "yok"))}, giy: 'kaftan', renk: B_RENK, kask: ${JSON.stringify(baslikTip)}, gen: 1.04 };

function b_fener(x, y, s, t, o = {}) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(o.sal || 0); olcek(s, () => {
    const f = o.alev ?? 1, h = o.hale ?? 1;
    if (h) { glow(0, 300, 860, '#ff9a3a', .42 * f * h); glow(0, 300, 400, '#ffc163', .5 * f * h); }
    cel(P_rr(-16, 0, 32, 46, 8), B_SERIT, '#8a5a18', 0, -4);
    cel(P_smooth([[-88, 120], [88, 120], [66, 440], [-66, 440]], .2), '#2e241b', '#17110c', 18, 0);
    cel(P_rr(-52, 160, 104, 240, 12), mixc('#3a2c1f', '#ffd27a', .75 * f), '#8a4c18', 0, 0);
    if (f > .05) { glow(0, 290, 140 * f, '#fff3b0', .8 * f); }
  }); ctx.restore();
}
`;
}

function sahnelerJsUret(senaryo) {
  const bolumler = senaryo.bolumler;
  const vurusSatirlari = [
    `[0.18, 12, .42, .30, '#ffd28a']`,
    `[adAn(), 34, .36, .42, '#ffe6bd']`,
    `[cekimBas(Math.min(3, PLAN.length)), 18, .25, .28, '#ffdca0']`,
    `[cekimBas(Math.max(2, Math.floor(PLAN.length * 0.45))), 22, .22, .30, '#ffd28a']`,
    `[cekimBas(Math.max(2, Math.floor(PLAN.length * 0.72))), 26, .18, .32, '#cfd8ff']`,
    `[cekimBas(Math.max(1, PLAN.length - 1)), 0, .50, .38, '#ffe0a8']`,
  ];

  const fnList = bolumler.map((b, idx) => {
    const cNo = `c${String(idx + 1).padStart(2, "0")}`;
    const duygu = b.duygu || "duz";
    const yaziKod = b.yazi ? `yazi(${JSON.stringify(b.yazi)}, 1380, 240, pop(lt, .25), { size: 84, rest: -4, fill: '#ffe9b8' });` : (b.yaziKey ? `yazi(EKRAN[${JSON.stringify(b.yaziKey)}] || '', 1380, 250, pop(lt, .25), { size: 88, rest: -4, fill: '#ffe9b8' });` : "");

    switch (b.tip) {
      case "kanca_portre":
        return `function ${cNo}(lt, dur, t) {
  const AD = adAn(), u = lt - AD, yan = ss(.05, .30, lt);
  const c = camGlide(lt / dur, { x: 930, y: 570, s: 1.0, r: -.015 }, { x: 990, y: 520, s: 1.12, r: .005 });
  bulanik(9, () => cam(c, () => {
    sokak(c, t, 'gece', { kacis: [520, 800], ay: [690, 250, 190], fener: false });
    ctx.fillStyle = 'rgba(8,8,34,.40)'; ctx.fillRect(-400, -300, 2800, 1800);
    glow(690, 250, 520, '#b4c4ff', .34); glow(980, 820, 1100, '#ff9a3a', .62 * yan);
  }));
  cam(c, () => {
    isik2({ ton: mixc('#6f7cc0', '#c79a96', yan), a: lerp(.75, .42, yan), rim: '#ffa640', yon: [-1, .05], w: lerp(2, 15, yan), hale: yan, rim2: '#a9bbff', yon2: [1, -.45], w2: 7, kara: .90 * (1 - yan), karaCol: '#090b1c' }, () =>
      portre({ kim: 'bekci', x: 1270, y: 900, s: 1.44, t, fx: lerp(.4, -1.6, eo(lt / .6)), kas: .3, bak: [.2, 0], agiz: '${duygu}' }));
    b_fener(830, 560, .86, t, { alev: .1 + .9 * yan, sal: .06 * Math.sin(lt * 6), hale: .9 * yan });
  });
  specks(3, 36, t, 'ember', { speed: -100, box: [300, 200, 1200, 900] }); finish(t, { vig: .55 }); cakAd(EKRAN.ad, EKRAN.adAlt, 430, 330, u, { size: 185 });
}`;
      case "istanbul_pan":
        return `function ${cNo}(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 880, y: 550, s: 1.06, r: -.006 }, { x: 1050, y: 560, s: 1.15, r: .006 });
  const X = lerp(520, 1340, lt / dur);
  cam(c, () => {
    istanbul(c, t, 'gece', {});
    kayik(lerp(1300, 980, lt / dur), 760, .72, t, -1);
    cel(P_rr(-400, 900, 2800, 340, 0), '#282c52', '#141734', 0, -24);
    for (let i = -3; i < 20; i++) cel(P_rr(i * 140, 900, 132, 32, 6), '#3a3f70', '#1e2246', 0, -8);
    const B = { kim: 'bekci', x: X, y: 1010, s: .56, t, yuru: lt * 9, fx: .8, bak: [.7, -.1], agiz: '${duygu}' };
    golge(X, 1010, 90, .5);
    isik2({ ton: '#b8a0b8', a: .48, rim: '#ffa63c', yon: [1, -.1], w: 8, hale: .6, rim2: '#a9bbff', yon2: [-1, -.4], w2: 4 }, () => kisi(B));
    b_fener(X + 95, 760, .36, t, { sal: .08 * Math.sin(lt * 8), hale: .8 });
  });
  ${yaziKod}
  specks(5, 28, t, 'dust', { col: '#ffd9a0' }); finish(t, { vig: .5 });
}`;
      case "dukkan_ic":
        return `function ${cNo}(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 960, y: 540, s: 1.02, r: .005 }, { x: 940, y: 530, s: 1.12, r: -.005 });
  cam(c, () => {
    dukkan(c, t, {});
    isik2({ ton: '#d0a292', a: .38, rim: '#ffb050', yon: [1, -.2], w: 12, hale: .75 }, () =>
      portre({ kim: 'bekci', x: 760, y: 890, s: 1.46, t, fx: lerp(-.4, .5, lt / dur), kas: .1, agiz: '${duygu}' }));
    b_fener(1440, 260, .82, t, { sal: .04 * Math.sin(t * 2), hale: .85 });
  });
  ${yaziKod}
  specks(6, 24, t, 'ember', { box: [800, 200, 900, 800] }); finish(t, { vig: .48 });
}`;
      case "saray_taht":
        return `function ${cNo}(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 950, y: 545, s: 1.0, r: -.006 }, { x: 970, y: 535, s: 1.10, r: .004 });
  cam(c, () => {
    saray(c, t, {});
    tahtOsm(1340, 980, .85);
    const B = { kim: 'bekci', x: lerp(540, 740, eo(lt / dur)), y: 1005, s: .72, t, yuru: lt < dur * .6 ? lt * 8 : undefined, fx: .8, agiz: '${duygu}' };
    golge(B.x, 1005, 110, .5);
    isik2({ ton: '#d8b090', a: .40, rim: '#ffc060', yon: [1, -.2], w: 10, hale: .7 }, () => kisi(B));
  });
  ${yaziKod}
  specks(7, 26, t, 'dust', { col: '#ffe0b0' }); finish(t, { vig: .46 });
}`;
      case "gizli_oda":
        return `function ${cNo}(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 960, y: 540, s: 1.04, r: .008 }, { x: 940, y: 530, s: 1.14, r: -.006 });
  cam(c, () => {
    gizliOda(c, t, {});
    mangal2(1380, 960, .85, t);
    isik2({ ton: '#c9988c', a: .45, rim: '#ff9640', yon: [1, -.1], w: 14, hale: .85 }, () =>
      portre({ kim: 'bekci', x: 720, y: 890, s: 1.48, t, fx: .3, kas: -.2, agiz: '${duygu}' }));
  });
  ${yaziKod}
  specks(8, 28, t, 'ember', { box: [900, 300, 900, 700] }); finish(t, { vig: .54 });
}`;
      case "yakin_yuz":
        return `function ${cNo}(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 980, y: 540, s: 1.02, r: .006 }, { x: 930, y: 520, s: 1.14, r: -.006 });
  bulanik(10, () => cam(c, () => { sokak(c, t, 'gece', { ay: [400, 200, 120] }); glow(1450, 600, 950, '#ff8a3a', .42); }));
  cam(c, () => {
    isik2({ ton: '#c99a94', a: .42, rim: '#ffa640', yon: [1, -.02], w: 14, hale: .9, rim2: '#a9bbff', yon2: [-1, -.45], w2: 6 }, () =>
      portre({ kim: 'bekci', x: 800, y: 880, s: 1.54, t, fx: lerp(.4, -.3, lt / dur), kas: -.2, agiz: '${duygu}' }));
    b_fener(1460, 240, 1.0, t, { sal: .05 * Math.sin(t * 2.2), hale: .85 });
  });
  ${yaziKod}
  specks(6, 26, t, 'ember', { box: [900, 200, 1000, 900] }); finish(t, { vig: .5 });
}`;
      case "tehdit_golge":
        return `function ${cNo}(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 1000, y: 550, s: 1.04, r: .008 }, { x: 930, y: 530, s: 1.15, r: -.006 });
  const k = eo(lt / .5);
  cam(c, () => {
    tahtaDuvar(-300, 2300, -300, 920, '#494a80', '#1b1d42', 5, 118);
    pencere(1620, 260, 210, 290, '#171a3c');
    glow(1200, 560, 1100, '#ff8a3a', .45);
    const Bk = { kim: 'bekci', x: 1320, y: 1010, s: .78, t, fx: .2, bak: [-1, .1], kas: -.8, agiz: '${duygu}' };
    duvarGolge(() => kisi({ ...Bk, x: Bk.x - 90, y: Bk.y - 40, s: .84 }), .30, 9, '#0c0d26');
    duvarGolge(() => kisi({ kim: 'yabanci', x: 560 + 50 * k, y: lerp(1360, 1020, k), s: 1.18, t, fx: .8 }), .86, 6, '#0a0b20');
    golge(Bk.x, Bk.y, 130, .5);
    isik2({ ton: '#a89ac4', a: .5, rim: '#ffa63c', yon: [1, -.1], w: 9, hale: .7, rim2: '#a9bbff', yon2: [-1, -.4], w2: 4 }, () => kisi(Bk));
    b_fener(1410, 660, .48, t, { alev: .7, sal: .06 * Math.sin(t * 4), hale: .8 });
  });
  ${yaziKod}
  specks(8, 26, t, 'ember', { box: [1200, 300, 700, 700] }); finish(t, { vig: .6 });
}`;
      case "fisilti_yuz":
        return `function ${cNo}(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 985, y: 548, s: 1.02, r: -.010 }, { x: 930, y: 530, s: 1.12, r: .008 });
  const k = eo(lt / .5);
  cam(c, () => {
    bulanik(7, () => { tahtaDuvar(-300, 2300, -300, 920, '#494a80', '#1b1d42', 5, 118); glow(1360, 520, 900, '#ff8a3a', .45); });
    duvarGolge(() => kisi({ kim: 'yabanci', x: lerp(340, 480, k), y: 1220, s: 1.65, t, fx: .8 }), .88, 6, '#0a0b20');
    isik2({ ton: '#b496a8', a: .5, rim: '#ffa640', yon: [1, -.05], w: 14, hale: .8, rim2: '#8fa4ff', yon2: [-1, -.4], w2: 6 }, () =>
      portre({ kim: 'bekci', x: 1130, y: 930, s: 1.62, t, fx: .35, kas: lerp(-.2, -1, ss(.05, .4, lt)), bak: [lerp(.6, -1, ss(.06, .3, lt)), 0], agiz: '${duygu}' }));
  });
  yazi(EKRAN.fisilti, 1620, 320, pop(lt, .25), { size: 78, rest: 4, fill: '#cfd8ff' });
  specks(9, 24, t, 'ember', { box: [1200, 200, 700, 800] }); finish(t, { vig: .6 });
}`;
      case "goz_yakindan":
        return `function ${cNo}(lt, dur, t) {
  const son = ss(dur - .26, dur - .06, lt);
  const c = camGlide(lt / dur, { x: 950, y: 545, s: 1.0, r: .010 }, { x: 965, y: 535, s: 1.13, r: -.006 });
  cam(c, () => {
    ctx.fillStyle = '#12132c'; ctx.fillRect(-400, -300, 2800, 1800); glow(1900, 520, 900, '#ff8a3a', .6 * (1 - son));
    isik2({ ton: '#c09aa0', a: .48, rim: '#ffa640', yon: [1, -.05], w: 18, hale: .8 * (1 - son), rim2: '#8fa4ff', yon2: [-1, -.4], w2: 9, kara: .92 * son, karaCol: '#070818' }, () =>
      portre({ kim: 'bekci', x: 860, y: 1400, s: 3.5, t, fx: .1, kas: -1, bak: [-.2, 0], agiz: '${duygu}' }));
  });
  karart(.5 * son, '#070818'); specks(4, 18, t, 'ember', { box: [1100, 200, 800, 800] }); finish(t, { vig: .62 });
}`;
      case "el_esya":
        return `function ${cNo}(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 960, y: 540, s: 1.0, r: -.008 }, { x: 950, y: 530, s: 1.12, r: .006 });
  cam(c, () => {
    gizliOda(c, t, {});
    glow(1080, 560, 900, '#ff9a3a', .55);
    isik2({ ton: '#d4a68e', a: .40, rim: '#ffb860', yon: [1, -.2], w: 12, hale: .85 }, () => {
      elTut({ x: 860, y: 620 + Math.sin(t * 2) * 8, s: 1.18, t, kim: 'sen', nesne: 'fincan', dolu: .85, don: -.06 });
    });
    b_fener(1460, 220, .82, t, { sal: .04 * Math.sin(t * 2.2), hale: .8 });
  });
  ${yaziKod}
  specks(6, 26, t, 'ember', { box: [700, 200, 1000, 800] }); finish(t, { vig: .5 });
}`;
      case "kalabalik_carsi":
        return `function ${cNo}(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 900, y: 550, s: 1.04, r: -.006 }, { x: 1020, y: 555, s: 1.14, r: .005 });
  const X = lerp(580, 1180, lt / dur);
  cam(c, () => {
    sokak(c, t, 'gunduz', { kacis: [960, 620] });
    isik2({ ton: '#d9b89c', a: .25, rim: '#ffe0a0', yon: [1, -.3], w: 7, hale: .5 }, () => {
      kisi({ kim: 'esnaf1', x: 420, y: 980, s: .58, t, fx: .6, agiz: 'gulus' });
      kisi({ kim: 'esnaf2', x: 1460, y: 990, s: .56, t, yon: -1, fx: .5, agiz: 'duz' });
      kisi({ kim: 'esnaf3', x: 1640, y: 975, s: .54, t, yon: -1, fx: .4, agiz: 'acik' });
      kisi({ kim: 'bekci', x: X, y: 1012, s: .62, t, yuru: lt * 9, fx: .7, agiz: '${duygu}' });
    });
  });
  ${yaziKod}
  specks(5, 28, t, 'dust', { col: '#ffe8b8' }); finish(t, { vig: .42 });
}`;
      case "muhafiz_karsi":
        return `function ${cNo}(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 940, y: 545, s: 1.02, r: .006 }, { x: 980, y: 540, s: 1.13, r: -.005 });
  cam(c, () => {
    sokak(c, t, 'gece', { kacis: [720, 680], ay: [1480, 180, 100], fener: true });
    glow(960, 640, 1000, '#ff8a3a', .48);
    isik2({ ton: '#b89ea8', a: .45, rim: '#ff9840', yon: [1, -.15], w: 10, hale: .75, rim2: '#8fa4ff', yon2: [-1, -.4], w2: 5 }, () => {
      kisi({ kim: 'bekci', x: 640, y: 1010, s: .72, t, fx: .8, kas: -.4, agiz: '${duygu}' });
      kisi({ kim: 'yeniceri', x: 1320, y: 1015, s: .76, t, yon: -1, fx: .7, kas: .8, agiz: 'stern', kolSag: { ab: .7, bend: .8, esya: kilicEl(310) } });
    });
  });
  ${yaziKod}
  specks(8, 28, t, 'ember', { box: [900, 300, 900, 700] }); finish(t, { vig: .56 });
}`;
      case "saray_konusma":
        return `function ${cNo}(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 950, y: 540, s: 1.02, r: -.004 }, { x: 970, y: 530, s: 1.12, r: .004 });
  cam(c, () => {
    saray(c, t, {});
    isik2({ ton: '#d8b090', a: .36, rim: '#ffc060', yon: [1, -.2], w: 12, hale: .7 }, () => {
      portre({ kim: 'murad', x: 1300, y: 890, s: 1.48, t, yon: -1, fx: .4, kas: .3, agiz: 'duz' });
      portre({ kim: 'bekci', x: 620, y: 920, s: 1.38, t, fx: .5, kas: -.1, agiz: '${duygu}' });
    });
  });
  ${yaziKod}
  specks(7, 26, t, 'dust', { col: '#ffe0b0' }); finish(t, { vig: .46 });
}`;
      case "dukkan_musteri":
        return `function ${cNo}(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 940, y: 540, s: 1.02, r: -.004 }, { x: 980, y: 535, s: 1.12, r: .004 });
  cam(c, () => {
    dukkan(c, t, {});
    isik2({ ton: '#d4a892', a: .36, rim: '#ffb860', yon: [1, -.2], w: 10, hale: .75 }, () => {
      portre({ kim: 'bekci', x: 640, y: 900, s: 1.40, t, fx: .4, kas: .1, agiz: '${duygu}' });
      portre({ kim: 'esnaf1', x: 1320, y: 890, s: 1.42, t, yon: -1, fx: .3, kas: .2, agiz: 'gulus' });
    });
  });
  ${yaziKod}
  specks(6, 24, t, 'ember', { box: [800, 200, 900, 800] }); finish(t, { vig: .46 });
}`;
      case "gizli_calisma":
        return `function ${cNo}(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 960, y: 540, s: 1.04, r: .006 }, { x: 940, y: 530, s: 1.14, r: -.006 });
  cam(c, () => {
    gizliOda(c, t, {});
    mangal2(1380, 960, .9, t);
    isik2({ ton: '#d4a088', a: .42, rim: '#ff9a3a', yon: [1, -.15], w: 14, hale: .85 }, () => {
      elTut({ x: 840, y: 640 + Math.sin(t * 2.4) * 7, s: 1.16, t, kim: 'sen', nesne: 'topuz', don: -.08 });
    });
  });
  ${yaziKod}
  specks(9, 28, t, 'ember', { box: [800, 250, 950, 750] }); finish(t, { vig: .52 });
}`;
      case "istanbul_gece_yangin":
        return `function ${cNo}(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 900, y: 550, s: 1.04, r: -.008 }, { x: 1020, y: 540, s: 1.15, r: .008 });
  cam(c, () => {
    istanbul(c, t, 'gece', {});
    glow(960, 720, 1400, '#ff4518', .55 + .15 * Math.sin(t * 6));
    glow(560, 680, 900, '#ff8a2a', .45);
    isik2({ ton: '#c98878', a: .48, rim: '#ff6020', yon: [1, -.1], w: 14, hale: .9 }, () =>
      kisi({ kim: 'bekci', x: 760, y: 1012, s: .72, t, fx: .6, kas: -.6, agiz: '${duygu}' }));
  });
  ${yaziKod}
  specks(16, 42, t, 'ember', { speed: -160, box: [200, 150, 1500, 900] }); finish(t, { vig: .58 });
}`;
      case "sokak_yagmur":
        return `function ${cNo}(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 880, y: 555, s: 1.06, r: -.008 }, { x: 1040, y: 565, s: 1.16, r: .006 });
  const X = lerp(520, 1300, lt / dur);
  cam(c, () => {
    sokak(c, t, 'gece', { kacis: [640, 700], ay: [1460, 180, 90], fener: true });
    ctx.fillStyle = 'rgba(10,14,36,.32)'; ctx.fillRect(-400, -300, 2800, 1800);
    const B = { kim: 'bekci', x: X, y: 1012, s: .58, t, yuru: lt * 10, fx: .8, kas: -.4, agiz: '${duygu}' };
    golge(X, 1012, 95, .5);
    isik2({ ton: '#98a6c8', a: .52, rim: '#ffa63c', yon: [1, -.1], w: 8, hale: .65, rim2: '#a9bbff', yon2: [-1, -.4], w2: 5 }, () => kisi(B));
    b_fener(X + 90, 760, .38, t, { sal: .12 * Math.sin(lt * 10), hale: .85 });
    ctx.strokeStyle = 'rgba(180,205,255,.35)'; ctx.lineWidth = 2.4;
    for (let i = 0; i < 48; i++) {
      const rx = ((hash(i) * 2200 + t * 420) % 2200) - 140;
      const ry = ((hash(i + 31) * 1200 + t * 1450) % 1200) - 60;
      ctx.beginPath(); ctx.moveTo(rx, ry); ctx.lineTo(rx - 18, ry + 54); ctx.stroke();
    }
  });
  ${yaziKod}
  finish(t, { vig: .56 });
}`;
      case "bebek_final":
        return `function ${cNo}(lt, dur, t) {
  const D = lt - .35, M = lt - .85;
  const c = camGlide(lt / dur, { x: 985, y: 566, s: 1.02, r: -.006 }, { x: 930, y: 520, s: 1.17, r: .006 });
  const dus = ei((D + .16) / .20), kay = D > .04 ? 1 - Math.exp(-(D - .04) * 9) * Math.cos((D - .04) * 22) : 0, HY = lerp(-900, 0, dus) + 46 * kay;
  cam(c, () => {
    para(c, .7, () => {
      tahtaDuvar(-300, 2300, -300, 860, '#a8683c', '#6b3d22', 9, 126);
      pencere(270, 180, 220, 270, '#26346e'); raf(1010, 250, 3, .5); gugum(1330, 250, .62);
    });
    para(c, .85, () => {
      cel(P_poly([[-400, 846], [2320, 846], [2320, 1500], [-400, 1500]]), '#6e4126', '#44260f', 0, -30);
      cel(P_ell(960, 985, 720, 104), '#9d2f26', '#651a16', 0, -20);
    });
    glow(1480, 480, 1150, '#ff9a3a', .46);
    golge(960, 962, 330, .5);
    isik2({ ton: '#ffd2a8', a: .30, rim: '#ffc061', yon: [1, -.3], w: 9, hale: .55, rim2: '#a9bbff', yon2: [-1, -.4], w2: 4 }, () =>
      bebek({ x: 960, y: 906, s: 1.62, t, yuz: M > 0 ? 'mutlu' : D > -.2 && D < .06 ? 'saskin' : 'duz', bak: [.15, .1], egik: .04 * Math.sin(t * 1.8),
        on: () => { if (D > -.2) { ctx.save(); ctx.translate(-3, 98 + HY); ctx.rotate(.05 * Math.sin(t * 1.8)); olcek(1.06, () => pBaslik(PORTRE.bekci.basi, PORTRE.bekci, { a: PORTRE.bekci.ten[0], g: PORTRE.bekci.ten[1], i: PORTRE.bekci.ten[2] }, t, 0, {})); ctx.restore(); } } }));
    b_fener(1480, 170, .78, t, { sal: .05 * Math.sin(t * 1.5), hale: .7 });
  });
  okluAd(EKRAN.bebek, EKRAN.bebekAlt, 300, 590, [664, 664], clamp((M + .02) / .40), { size: 104, sx: 128, sy: 6, egri: -.16 });
  specks(12, 30, t, 'dust', { col: '#ffe0b0' }); finish(t, { vig: .46 }); karart(ss(dur - .5, dur - .04, lt));
}`;
      case "mekan_yuru":
      default:
        return `function ${cNo}(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 860, y: 560, s: 1.08, r: -.008 }, { x: 1040, y: 575, s: 1.16, r: .004 });
  const X = lerp(540, 1320, lt / dur);
  cam(c, () => {
    sokak(c, t, 'gece', { kacis: [600, 720], ay: [1480, 180, 96], fener: true });
    const B = { kim: 'bekci', x: X, y: 1012, s: .56, t, yuru: lt * 10, fx: .85, bak: [.8, -.2], agiz: '${duygu}' };
    golge(X, 1012, 95, .5);
    isik2({ ton: '#b8a0b8', a: .5, rim: '#ffa63c', yon: [1, -.1], w: 8, hale: .6, rim2: '#a9bbff', yon2: [-1, -.4], w2: 4 }, () => kisi(B));
    b_fener(X + 90, 760, .36, t, { sal: .09 * Math.sin(lt * 10), hale: .85 });
  });
  ${yaziKod}
  specks(5, 30, t, 'dust', { col: '#ffd9a0' }); finish(t, { vig: .5 });
}`;
    }
  });

  return `// Otomatik üretilmiş sahneler: ${senaryo.id}
const VURUS = [
  ${vurusSatirlari.join(",\n  ")}
];
function herKare(t) { vurusIsle(t, VURUS); }

${fnList.join("\n\n")}
`;
}

function planJsUret(senaryo, words, dur) {
  const maxIdx = words.length - 1;
  const cumleKelimeSayilari = senaryo.bolumler.map((b) =>
    b.cumle ? b.cumle.trim().split(/\s+/).filter(Boolean).length : Math.max(1, Math.round(words.length / senaryo.bolumler.length))
  );
  const toplamHamKelime = cumleKelimeSayilari.reduce((a, b) => a + b, 0) || 1;
  let kumu = 0;
  const cuts = senaryo.bolumler.map((b, i) => {
    if (i === 0) {
      kumu += cumleKelimeSayilari[i];
      return [1, "'t:0'"];
    }
    const wIdx = Math.min(maxIdx, Math.max(i, Math.round((kumu / toplamHamKelime) * words.length)));
    kumu += cumleKelimeSayilari[i];
    return [i + 1, wIdx];
  });

  // Garanti: kesmeler kesinlikle artan ve dur'dan kucuk
  const cutLines = cuts.map(([no, w]) => `  [${no}, ${w}]`).join(",\n");
  const adIdx = Math.min(maxIdx, 2);

  return `// Otomatik üretilmiş plan.js: ${senaryo.id}
const EKRAN = ${JSON.stringify(senaryo.ekran)};
const SOZ = { ad: ${adIdx} };
const PLAN = [
${cutLines}
];

const planHata = m => { window.hata = m; document.getElementById('bilgi').textContent = 'HATA: ' + m; throw new Error(m); };
const CUT = PLAN.map(([n, w], idx) => {
  let t = typeof w === 'string' ? +w.slice(2) : (WORDS[w] ? +(WORDS[w].s - .09).toFixed(3) : (idx * (DUR / PLAN.length)));
  if (idx === 0) t = 0;
  return +Math.min(DUR - 0.5 - (PLAN.length - idx) * 0.25, Math.max(0, t)).toFixed(3);
});
for (let i = 1; i < CUT.length; i++) {
  if (CUT[i] <= CUT[i - 1]) CUT[i] = +(CUT[i - 1] + 0.35).toFixed(3);
}
const AD_EN_ERKEN = .56, adAn = () => Math.max(kel(SOZ.ad), AD_EN_ERKEN);
const cekimBas = no => CUT[PLAN.findIndex(p => p[0] === no)] ?? 0;
`;
}

function chromeBul() {
  if (process.env.CHROME_PATH && fs.existsSync(process.env.CHROME_PATH)) return process.env.CHROME_PATH;
  const adaylar = [
    "/usr/bin/google-chrome",
    "/usr/bin/google-chrome-stable",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
  ];
  return adaylar.find((p) => fs.existsSync(p)) || "";
}

function kapakOlustur(videoYol, kapakYol, senaryo) {
  const hamKare = kapakYol.replace(/\.jpg$/, "_ham.jpg");
  const r1 = spawnSync("ffmpeg", ["-y", "-ss", "1.4", "-i", videoYol, "-vframes", "1", "-q:v", "2", hamKare], { encoding: "utf8" });
  if (r1.status !== 0 || !fs.existsSync(hamKare)) return false;

  const yazi = (senaryo.kapakYazi || "DOĞSAYDIN").replace(/[:'\\]/g, "");
  const alt = (senaryo.kapakAlt || "TARİHİ HİKAYE").replace(/[:'\\]/g, "");
  const fontAday = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf"].find((p) =>
    fs.existsSync(p)
  );
  const fontArg = fontAday ? `:fontfile=${fontAday}` : "";

  const vf = [
    `drawbox=x=0:y=ih-220:w=iw:h=220:color=black@0.68:t=fill`,
    `drawtext=text='${yazi}'${fontArg}:fontcolor=white:fontsize=84:borderw=4:bordercolor=black:x=(w-text_w)/2:y=h-185`,
    `drawtext=text='${alt}'${fontArg}:fontcolor=#ffd27a:fontsize=42:borderw=2:bordercolor=black:x=(w-text_w)/2:y=h-85`,
  ].join(",");

  const r2 = spawnSync("ffmpeg", ["-y", "-i", hamKare, "-vf", vf, "-q:v", "2", kapakYol], { encoding: "utf8" });
  if (r2.status !== 0 || !fs.existsSync(kapakYol)) {
    fs.copyFileSync(hamKare, kapakYol);
  }
  fs.rmSync(hamKare, { force: true });
  return true;
}

async function main() {
  const senaryo = siradakiSenaryo();
  const bugun = new Date().toISOString().slice(0, 10).replace(/-/g, "");
  const ciktiAd = (args["cikti-ad"] || `auto-${bugun}-video-${Date.now().toString().slice(-4)}-tr`).toLowerCase();
  const filmId = `oto-${senaryo.id}-${Date.now().toString().slice(-4)}`;
  const filmDir = path.join(DOGSAYDIN_DIR, "filmler", filmId);
  fs.mkdirSync(path.join(filmDir, "cekimler"), { recursive: true });
  fs.mkdirSync(path.join(filmDir, "ses"), { recursive: true });

  const tamMetin = senaryo.bolumler.some((b) => b.cumle)
    ? senaryo.bolumler.map((b) => b.cumle).filter(Boolean).join(" ")
    : senaryo.metin;

  console.log(`\n=== DOĞSAYDIN UZUN VİDEO ÜRETİMİ: ${senaryo.baslik} ===`);

  const mp3Yol = path.join(filmDir, "ses", "miks.mp3");
  const mp3Ham = path.join(filmDir, "ses", "miks_ham.mp3");
  const { dur, words } = await sesVeZamanUret(tamMetin, mp3Ham);
  // Anlatımın altına yumuşak sinematik atmosfer (drone/ambiyans) ekle
  const ambiansRes = spawnSync(
    "ffmpeg",
    [
      "-y",
      "-i",
      mp3Ham,
      "-f",
      "lavfi",
      "-t",
      String(dur),
      "-i",
      "sine=frequency=65:sample_rate=44100",
      "-f",
      "lavfi",
      "-t",
      String(dur),
      "-i",
      "anoisesrc=color=brown:sample_rate=44100:amplitude=0.018",
      "-filter_complex",
      "[1:a]volume=0.045,lowpass=f=180[d];[2:a]lowpass=f=320[n];[0:a][d][n]amix=inputs=3:duration=first:normalize=0,afade=t=out:st=" + Math.max(1, dur - 1.2) + ":d=1.2[out]",
      "-map",
      "[out]",
      "-b:a",
      "192k",
      mp3Yol,
    ],
    { encoding: "utf8" }
  );
  if (ambiansRes.status !== 0 || !fs.existsSync(mp3Yol)) {
    fs.copyFileSync(mp3Ham, mp3Yol);
  }
  fs.rmSync(mp3Ham, { force: true });

  fs.writeFileSync(path.join(filmDir, "film.json"), JSON.stringify({ ad: senaryo.baslik, cekimler: ["b0_kahraman.js", "b1_sahneler.js"] }, null, 2));
  fs.writeFileSync(path.join(filmDir, "zaman.js"), `const DUR = ${dur};\nconst WORDS = ${JSON.stringify(words, null, 2)};\n`);
  fs.writeFileSync(path.join(filmDir, "plan.js"), planJsUret(senaryo, words, dur));
  fs.writeFileSync(path.join(filmDir, "cekimler", "b0_kahraman.js"), kahramanJsUret(senaryo));
  fs.writeFileSync(path.join(filmDir, "cekimler", "b1_sahneler.js"), sahnelerJsUret(senaryo));

  const chrome = chromeBul();
  const workers = process.env.FAST_CLOUD === "1" ? "2" : "4";
  const renderArgs = ["render.mjs", `--film=${filmId}`, `--workers=${workers}`, "--crf=23", "--preset=veryfast"];
  if (TEST_SAHNE) {
    renderArgs.push("--from=0", `--to=${Math.min(16, Math.floor(dur))}`, "--height=720");
  } else if (dur > 140) {
    renderArgs.push("--height=720");
  }
  console.log(`Render başlıyor (film=${filmId}, workers=${workers}, süre=${dur}s${TEST_SAHNE ? ", TEST 16s" : ""})...`);
  const renderRes = spawnSync("node", renderArgs, {
    cwd: DOGSAYDIN_DIR,
    stdio: "inherit",
    env: { ...process.env, ...(chrome ? { CHROME_PATH: chrome } : {}) },
  });
  if (renderRes.status !== 0) hata(`dogsaydin render.mjs başarısız (${renderRes.status})`);

  if (TEST_SAHNE) {
    const toSec = Math.min(16, Math.floor(dur));
    spawnSync("node", ["render.mjs", `--film=${filmId}`, "--check=0.8,5,10,14"], {
      cwd: DOGSAYDIN_DIR,
      stdio: "inherit",
      env: { ...process.env, ...(chrome ? { CHROME_PATH: chrome } : {}) },
    });
    const testMp4 = ciktiYolu("test_sahne.mp4");
    fs.mkdirSync(path.dirname(testMp4), { recursive: true });
    const srcTestMp4 = path.join(DOGSAYDIN_DIR, "out", `${filmId}_0-${toSec}.mp4`);
    fs.copyFileSync(fs.existsSync(srcTestMp4) ? srcTestMp4 : path.join(DOGSAYDIN_DIR, "out", `${filmId}.mp4`), testMp4);
    const checkSrc = path.join(DOGSAYDIN_DIR, "out", "check", `${filmId}_0.8-14_4kare.jpg`);
    const checkDst = ciktiYolu("test_kareler.jpg");
    if (fs.existsSync(checkSrc)) fs.copyFileSync(checkSrc, checkDst);
    fs.rmSync(filmDir, { recursive: true, force: true });
    console.log(`TEST SAHNE HAZIR: ${testMp4} | Kareler: ${checkDst}`);
    return;
  }

  const srcMp4 = path.join(DOGSAYDIN_DIR, "out", `${filmId}.mp4`);
  if (!fs.existsSync(srcMp4)) hata(`Render çıktısı bulunamadı: ${srcMp4}`);

  const dstMp4 = ciktiYolu(`${ciktiAd}.mp4`);
  fs.mkdirSync(path.dirname(dstMp4), { recursive: true });
  fs.copyFileSync(srcMp4, dstMp4);

  const kapakYol = ciktiYolu(`${ciktiAd}_kapak.jpg`);
  kapakOlustur(dstMp4, kapakYol, senaryo);

  const metaYol = ciktiYolu(`${ciktiAd}_meta.json`);
  const meta = {
    ad: ciktiAd,
    tur: "uzun",
    dil: "tr",
    baslik: senaryo.baslik,
    aciklama: senaryo.aciklama,
    etiketler: senaryo.etiketler,
    kapakYol: fs.existsSync(kapakYol) ? kapakYol : null,
    videoYol: dstMp4,
  };
  fs.writeFileSync(metaYol, JSON.stringify(meta, null, 2));

  // Geçici film klasörünü temizle (disk tasarrufu)
  fs.rmSync(filmDir, { recursive: true, force: true });
  fs.rmSync(srcMp4, { force: true });

  console.log(`TAMAMLANDI: ${dstMp4} | Kapak: ${kapakYol}`);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
