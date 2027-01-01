// AI senaryo planını (plan.json) + kelimeler.json'u konuya göre FARKLI mekan (ofis içi, ev içi, dükkan sokağı) ve dinamik animasyonla derler.
// Kullanım: node scripts/otomasyon/sahne-uret.mjs <ad> <plan.json>
import fs from "node:fs";
import path from "node:path";
import { KOK, hata } from "../ortak.mjs";

const ad = process.argv[2];
const planYol = process.argv[3];
if (!ad || !planYol) hata("Kullanım: node scripts/otomasyon/sahne-uret.mjs <ad> <plan.json>");

const plan = JSON.parse(fs.readFileSync(planYol, "utf8"));
const kelimelerYol = path.join(KOK, "src/videolar", ad, "kelimeler.json");
if (!fs.existsSync(kelimelerYol)) hata(`${kelimelerYol} yok. Önce 'npm run ses -- ${ad}' çalıştırın.`);
const kelimeler = JSON.parse(fs.readFileSync(kelimelerYol, "utf8"));

const videoDir = path.join(KOK, "src/videolar", ad);
fs.mkdirSync(videoDir, { recursive: true });

let hash = 0;
for (let i = 0; i < ad.length; i++) hash = (hash * 31 + ad.charCodeAt(i)) >>> 0;

// Konuya göre mekan seçimi: ofis | ev_ic | dukkan
const konuStr = `${plan.konu || ""} ${plan.meta?.baslik || ""}`.toLowerCase();
let mekan = plan.set;
if (!["ofis", "ev_ic", "dukkan"].includes(mekan)) {
  if (/okul|sınav|zeka|iq|meslek|patron|ofis|şirket|çalış|dilek/.test(konuStr)) mekan = "ofis";
  else if (mekan === "ev" || /ev|uyku|ağla|duygu|mesaj|sabah|gece|komşu|aile/.test(konuStr)) mekan = "ev_ic";
  else mekan = "dukkan";
}

// 1. index.tsx
fs.writeFileSync(
  path.join(videoDir, "index.tsx"),
  `import React from "react";
import { Oynatici } from "../../motor/Video";
import { VIDEO } from "./hikaye";

export const Bilesen: React.FC = () => <Oynatici V={VIDEO} ses={\`\${VIDEO.ad}/ses.wav\`} />;
export const toplam = VIDEO.toplam;
`
);

// 2. karakterler.ts
const k1 = plan.karakterler?.[0] || {};
const k2 = plan.karakterler?.[1] || {};
const k1Hat = k1.hat && k1.hat !== "none" ? `hat: ${JSON.stringify(k1.hat)}, cap: ${JSON.stringify(k1.cap || "#e8443a")},` : "";
const k2Hat = k2.hat && k2.hat !== "none" ? `hat: ${JSON.stringify(k2.hat)}, cap: ${JSON.stringify(k2.cap || "#e8443a")},` : "";
const builds = ["adult", "stout", "kid"];
const k1Build = builds[hash % builds.length];
const k2Build = builds[(hash + 1) % builds.length];

fs.writeFileSync(
  path.join(videoDir, "karakterler.ts"),
  `import { kadro } from "../../motor/kart";
import { KALABALIK } from "../../motor/yardim";

export const { front, side } = kadro({
  ana: {
    jacket: ${JSON.stringify(k1.jacket || "#3a6ad8")},
    tee: true,
    pants: ${JSON.stringify(k1.pants || "#2a2a3a")},
    boots: "#2a2226",
    ${k1Hat}
    build: ${JSON.stringify(k1Build)},
    hair: "#3a2a20",
    skin: "#fff3e8",
  },
  yan: {
    jacket: ${JSON.stringify(k2.jacket || "#f08a2c")},
    tee: true,
    pants: ${JSON.stringify(k2.pants || "#2a2a3a")},
    boots: "#f4f1ea",
    ${k2Hat}
    build: ${JSON.stringify(k2Build)},
    hair: "#2a1e1e",
    skin: "#fff3e8",
  },
  ...KALABALIK,
});
`
);

// 3. zaman.ts
const totalDurationSec = kelimeler.length ? (kelimeler[kelimeler.length - 1].e ?? kelimeler[kelimeler.length - 1].end ?? 25) : 25;
// Ölü boşluğu kes: son kelimeden hemen 0.25 sn sonra bitir (replay/loop oranını artırır)
const totalFrames = Math.max(90, Math.round(totalDurationSec * 30) + 8);

const cekimler = plan.cekimler || [];
const n = cekimler.length;
const wordsPerShot = Math.max(1, Math.floor(kelimeler.length / Math.max(n, 1)));

const bitisFrames = [];
for (let i = 0; i < n; i++) {
  if (i === n - 1) {
    bitisFrames.push(totalFrames);
  } else {
    const idx = Math.min(kelimeler.length - 1, (i + 1) * wordsPerShot);
    const wStart = kelimeler[idx]?.s ?? kelimeler[idx]?.start ?? ((i + 1) * totalDurationSec) / n;
    const f = Math.round(wStart * 30);
    const prev = i > 0 ? bitisFrames[i - 1] : 0;
    bitisFrames.push(Math.max(prev + 30, Math.min(totalFrames - (n - i) * 15, f)));
  }
}

const isikMap = {};
cekimler.forEach((c, i) => {
  let val = c.isik === "aksam" ? "gunbatimi" : c.isik;
  if ((mekan === "ofis" || mekan === "ev_ic") && (val === "gunduz" || !val)) val = "ic_sicak";
  const gecerli = ["gunduz", "gunbatimi", "gece", "gece_gec", "ic_sicak", "ic_soguk", "alarm"].includes(val) ? val : "gunduz";
  isikMap[i + 1] = gecerli;
});

fs.writeFileSync(
  path.join(videoDir, "zaman.ts"),
  `import { Isik } from "../../motor/core";
import kelimeler from "./kelimeler.json";

export const TOPLAM = ${totalFrames};
export const BITIS = ${JSON.stringify(bitisFrames)};
export const ISIK: Record<number, Isik> = ${JSON.stringify(isikMap)};
export const KELIME_SAYISI = kelimeler.length;
`
);

// 4. Mekan koordinatları (ofis içi vs ev içi vs dükkan sokağı)
let mx = -0.8;
let mz = 1.85;
let floorY = "SW";
if (mekan === "ofis") {
  mx = 199.6;
  mz = -2.3;
  floorY = "0";
} else if (mekan === "ev_ic") {
  mx = -0.6;
  mz = -2.6;
  floorY = "SW";
} else {
  const dukkanMerkezleri = [-4.0, -0.8, 2.4];
  mx = dukkanMerkezleri[hash % 3];
  mz = 1.85;
  floorY = "SW";
}

const camYan = (hash % 2 === 0 ? 1 : -1) * (mekan === "dukkan" ? 1.8 : 1.1);
const zDist = mekan === "dukkan" ? 4.8 : 2.35; // iç mekanlarda duvar içinde kalmamak için yakın kamera

const kameraSatirlari = cekimler
  .map((c, i) => {
    const idx = i + 1;
    // İlk çekim her zaman yakın/vurucu kanca olsun (ilk 1.5 sn swipe-away önleme)
    const kam = idx === 1 ? "yakin" : (c.kamera || "genis");
    const startF = idx === 1 ? "0" : `B(${idx})`;
    const endF = `BITIS[${i}]`;
    const aciYon = i % 2 === 0 ? camYan : -camYan;
    if (kam === "yakin") {
      return `  ${idx}: [
    { f: ${startF}, s: (f) => push(at(${mx + aciYon * 0.4}, 1.46, ${mz + (mekan === "dukkan" ? 2.75 : 1.72)}), at(${mx - 0.18}, 1.30, ${mz}), f, ${startF}, 0.006, { fov: 41, roll: 0.005 }) },
    { f: Math.round(((${startF}) + ${endF}) / 2), s: (f) => push(at(${mx - aciYon * 0.35}, 1.50, ${mz + (mekan === "dukkan" ? 2.45 : 1.58)}), at(${mx + 0.15}, 1.32, ${mz}), f, Math.round(((${startF}) + ${endF}) / 2), 0.006, { fov: 37, roll: -0.004 }) },
  ],`;
    }
    if (kam === "kaydir") {
      return `  ${idx}: [{ f: ${startF}, s: (f) => move({ pos: at(${mx + 1.5}, 1.6, ${mz + zDist}), look: at(${mx + 0.3}, 1.2, ${mz - 0.4}), fov: 48 }, { pos: at(${mx - 1.5}, 1.55, ${mz + zDist}), look: at(${mx - 0.3}, 1.2, ${mz - 0.4}), fov: 46 }, f, ${startF}, ${endF}) }],`;
    }
    if (kam === "yukari") {
      return `  ${idx}: [{ f: ${startF}, s: (f) => { const k = glide((f - ${startF}) / 45); return { pos: at(lerp(${mx + aciYon * 0.4}, ${mx + aciYon * 0.8}, k), lerp(1.62, ${mekan === "dukkan" ? 3.2 : 2.25}, k), lerp(${mz + zDist}, ${mz + zDist + (mekan === "dukkan" ? 1.8 : 0.35)}, k)), look: at(${mx}, 1.22, ${mz - 0.4}), fov: 54 }; } }],`;
    }
    return `  ${idx}: [
    { f: ${startF}, s: (f) => push(at(${mx + aciYon}, 1.58, ${mz + zDist}), at(${mx}, 1.22, ${mz - 0.5}), f, ${startF}, 0.005, { fov: 52, roll: -0.004 }) },
    { f: Math.round(((${startF}) + ${endF}) / 2), s: (f) => push(at(${mx - aciYon * 0.65}, 1.48, ${mz + zDist * 0.82}), at(${mx}, 1.28, ${mz - 0.3}), f, Math.round(((${startF}) + ${endF}) / 2), 0.005, { fov: 45, roll: 0.004 }) },
  ],`;
  })
  .join("\n");

const tabelalar = Array.isArray(plan.tabelalar) && plan.tabelalar.length === 3 ? plan.tabelalar : ["MARKET", "BÜFE", "FIRIN"];
const ofisImport = mekan === "ofis" ? `import { buildOfis } from "../../setler/ofis";\n` : "";
const setlerConfig =
  mekan === "ofis"
    ? `{ orta: "duz" }`
    : mekan === "ev_ic"
      ? `{ orta: "ev" }`
      : `{ orta: "dukkan", tabelalar: ${JSON.stringify(tabelalar)} }`;
const ozelSetSatiri = mekan === "ofis" ? `  ozelSetler: [buildOfis],\n` : "";

fs.writeFileSync(
  path.join(videoDir, "hikaye.ts"),
  `import { Video, CamKey, cekimListesi, push, move, at, glide, lerp } from "../../motor/core";
${ofisImport}import { sahne } from "./sahne";
import { TOPLAM, BITIS, ISIK } from "./zaman";
import kelimeler from "./kelimeler.json";

const B = (n: number) => (n < 2 ? 0 : BITIS[n - 2]);

const K: Record<number, CamKey[]> = {
${kameraSatirlari}
};

export const VIDEO: Video = {
  ad: ${JSON.stringify(ad)},
  toplam: TOPLAM,
  kelimeler,
  cekimler: cekimListesi(BITIS.map((b, i): [number, number] => [b, i === 0 ? 0 : 4])),
  isik: ISIK,
  kameralar: K,
  odak: () => ({ cInf: 10, focus: [${mx}, 1.3, ${mz}] }),
  golge: () => ({ target: [${mx}, 0, ${mz}], half: 9 }),
  altyaziY: () => 0.72,
  setler: ${setlerConfig},
${ozelSetSatiri}  sahne,
};
`
);

// 5. sahne.ts — Konu ve mekana göre hareketli bloklama
const spread = mekan === "dukkan" ? 0.8 : 0.65;
const walkStart = mekan === "dukkan" ? 3.2 : 1.7;

const sahneCases = cekimler
  .map((c, i) => {
    const idx = i + 1;
    const startF = idx === 1 ? "0" : `B(${idx})`;
    const expr1 = ["smile", "shock", "dazed", "nervous", "stern", "awe", "grin", "neutral"].includes(c.expr1) ? c.expr1 : "smile";
    const expr2 = ["smile", "shock", "dazed", "nervous", "stern", "awe", "grin", "neutral"].includes(c.expr2) ? c.expr2 : "neutral";
    const prop1 = ["phone", "shrug", "hip", "dance"].includes(c.prop1) ? JSON.stringify(c.prop1) : "null";
    const aksiyon = c.aksiyon || "karsilikli";
    const kam = c.kamera || "genis";

    const balonLine = c.balon
      ? `balon(out, f, ${startF} + 6, BITIS[${i}] - 4, ${JSON.stringify(String(c.balon).slice(0, 12))}, ${mx - 0.5}, ${floorY} + 1.98, ${mz}, 0.5);`
      : "";
    const terLine =
      expr1 === "shock" || expr1 === "nervous"
        ? `sweat(out, f, ${startF} + 8, ${mx - 0.35}, ${floorY} + 1.62, ${mz + 0.1}, 0.12);`
        : "";
    const pariltiLine =
      c.efekt === "parilti"
        ? `parilti(out, f, ${startF} + 8, ${mx}, ${floorY} + 1.85, ${mz}, 0.55, 0.12);`
        : "";
    const c1Expr = `...canli(f, 1, [[${startF}, "neutral"], [${startF} + 16, ${JSON.stringify(expr1)}]], "ana")`;
    const c2Expr = `...canli(f, 2, [[${startF}, "neutral"], [${startF} + 20, ${JSON.stringify(expr2)}]], "yan")`;

    if (aksiyon === "yuru") {
      const yon = i % 2 === 0 ? 1 : -1;
      return `    case ${idx}: {
      const t = clamp01((f - ${startF}) / 36);
      const ax = lerp(${mx + yon * walkStart}, ${mx - 0.5}, easeOut(t));
      front(out, cam, "ana", f, ax, ${floorY}, ${mz + 0.1}, { mode: t < 1 ? "stroll" : "stand", phase: yuru(ax, 0.9), ...bak(cam, ax, ${mz + 0.1}, ${mx + spread}, ${mz - 0.1}), ${c1Expr} });
      front(out, cam, "yan", f, ${mx + spread}, ${floorY}, ${mz - 0.15}, { mode: "stand", ...bak(cam, ${mx + spread}, ${mz - 0.15}, ax, ${mz + 0.1}), ${c2Expr} });
      ${pariltiLine}
      ${balonLine}
      break;
    }`;
    }

    if (aksiyon === "kalabalik") {
      return `    case ${idx}:
      front(out, cam, "ana", f, ${mx - spread}, ${floorY}, ${mz + 0.15}, { mode: "stand", prop: ${prop1}, ...bak(cam, ${mx - spread}, ${mz + 0.15}, ${mx + 0.4}, ${mz}), ${c1Expr} });
      front(out, cam, "yan", f, ${mx + 0.4}, ${floorY}, ${mz - 0.2}, { mode: "stand", ...bak(cam, ${mx + 0.4}, ${mz - 0.2}, ${mx - spread}, ${mz + 0.15}), ${c2Expr} });
      [0, 1].forEach((j) => {
        const kx = ${mx + 1.05} + j * 0.65;
        const kz = ${mz - 0.3} + (j % 2 ? 0.35 : -0.15);
        front(out, cam, \`k\${(j + ${hash}) % 10}\`, f, kx, ${floorY}, kz, { mode: "stand", prop: j % 2 ? "phone" : null, ...bak(cam, kx, kz, ${mx - spread}, ${mz + 0.15}), expr: "awe" });
      });
      ${pariltiLine}
      ${balonLine}
      break;`;
    }

    if (kam === "yakin") {
      return `    case ${idx}:
      front(out, cam, "ana", f, ${mx - 0.3}, ${floorY}, ${mz + 0.2}, { mode: "stand", prop: ${prop1}, ...bak(cam, ${mx - 0.3}, ${mz + 0.2}, ${mx - 0.3}, ${mz + 2.5}), ${c1Expr} });
      front(out, cam, "yan", f, ${mx + 0.85}, ${floorY}, ${mz - 0.45}, { mode: "stand", ...bak(cam, ${mx + 0.85}, ${mz - 0.45}, ${mx - 0.3}, ${mz + 0.2}), ${c2Expr} });
      ${terLine}
      ${pariltiLine}
      ${balonLine}
      break;`;
    }

    return `    case ${idx}:
      front(out, cam, "ana", f, ${mx - spread}, ${floorY}, ${mz + 0.1}, { mode: "stand", prop: ${prop1}, ...bak(cam, ${mx - spread}, ${mz + 0.1}, ${mx + spread}, ${mz - 0.15}), ${c1Expr} });
      front(out, cam, "yan", f, ${mx + spread}, ${floorY}, ${mz - 0.15}, { mode: "stand", ...bak(cam, ${mx + spread}, ${mz - 0.15}, ${mx - spread}, ${mz + 0.1}), ${c2Expr} });
      ${terLine}
      ${pariltiLine}
      ${balonLine}
      break;`;
  })
  .join("\n");

fs.writeFileSync(
  path.join(videoDir, "sahne.ts"),
  `import { Stage, CamInfo, sweat } from "../../motor/kart";
import { bosSahne, bak, balon, yuru, canliYap, parilti } from "../../motor/yardim";
import { easeOut, lerp, clamp01 } from "../../motor/core";
import { SW } from "../../setler/olculer";
import { front } from "./karakterler";
import { BITIS, ISIK } from "./zaman";
import kelimeler from "./kelimeler.json";

const B = (n: number) => (n < 2 ? 0 : BITIS[n - 2]);
const canli = canliYap(kelimeler, [], []);

export const sahne = (c: number, f: number, cam: CamInfo): Stage => {
  const out = bosSahne(ISIK[c] || "gunduz");
  switch (c) {
${sahneCases}
    default:
      front(out, cam, "ana", f, ${mx - 0.5}, ${floorY}, ${mz}, { mode: "stand", expr: "smile" });
      break;
  }
  return out;
};
`
);

// 6. liste.ts
const listeYol = path.join(KOK, "src/videolar/liste.ts");
let liste = fs.readFileSync(listeYol, "utf8");
const varAdi = "v_" + ad.replace(/[^a-z0-9]/g, "_");
if (!liste.includes(`"${ad}":`)) {
  liste = liste
    .replace("\nexport const VIDEOLAR", `import * as ${varAdi} from "./${ad}";\n\nexport const VIDEOLAR`)
    .replace(/\n};\s*$/, `\n  "${ad}": ${varAdi},\n};\n`);
  fs.writeFileSync(listeYol, liste);
}

// 7. miks.json
const bolumler = cekimler.map((c, i) => {
  const hava = ["neseli", "gergin", "sessiz", "parlak", "dolu", "merak", "yok"].includes(c.hava) ? c.hava : "neseli";
  const t = i === 0 ? 0 : Number((bitisFrames[i - 1] / 30).toFixed(2));
  return [t, hava];
});
const efektler = cekimler
  .map((c, i) => {
    const ef = ["pat", "tik", "damga", "hop", "parilti", "bozul", "zil"].includes(c.efekt) ? c.efekt : null;
    if (!ef) return null;
    const t = i === 0 ? 0.3 : Number(((bitisFrames[i - 1] + 5) / 30).toFixed(2));
    return [ef, t, -2];
  })
  .filter(Boolean);

const ortamTipi = mekan === "ofis" || mekan === "ev_ic" ? "oda" : isikMap[1] === "gece" ? "gece" : "gunduz";
const miksYol = path.join(KOK, "senaryolar", ad, "miks.json");
fs.writeFileSync(
  miksYol,
  JSON.stringify(
    {
      tempo: 118,
      bolumler,
      efektler,
      ortam: [[ortamTipi, 0, "son"]],
    },
    null,
    2
  )
);

console.log(`Sahne derlendi (mekan=${mekan}): src/videolar/${ad}/ (${n} çekim, ${totalFrames} kare)`);
