// AI senaryo planını (plan.json) + kelimeler.json'u 9:16 Shorts'a uygun, her videoda FARKLI mekan, açı ve karakter düzeniyle derler.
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

// Video adına göre deterministik çeşitlilik tohumu (her video farklı açı/mekan/karakter alsın)
let hash = 0;
for (let i = 0; i < ad.length; i++) hash = (hash * 31 + ad.charCodeAt(i)) >>> 0;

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

// 2. karakterler.ts — her videoda farklı vücut tipi, saç ve aksesuar
const k1 = plan.karakterler?.[0] || {};
const k2 = plan.karakterler?.[1] || {};
const k1Hat = k1.hat && k1.hat !== "none" ? `hat: ${JSON.stringify(k1.hat)}, cap: ${JSON.stringify(k1.cap || "#e8443a")},` : "";
const k2Hat = k2.hat && k2.hat !== "none" ? `hat: ${JSON.stringify(k2.hat)}, cap: ${JSON.stringify(k2.cap || "#e8443a")},` : "";
const builds = ["default", "tall", "stocky", "slim"];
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
    build: ${JSON.stringify(k1Build === "default" ? undefined : k1Build)},
    hair: "#3a2a20",
    skin: "#fff3e8",
  },
  yan: {
    jacket: ${JSON.stringify(k2.jacket || "#f08a2c")},
    tee: true,
    pants: ${JSON.stringify(k2.pants || "#2a2a3a")},
    boots: "#f4f1ea",
    ${k2Hat}
    build: ${JSON.stringify(k2Build === "default" ? undefined : k2Build)},
    hair: "#2a1e1e",
    skin: "#fff3e8",
  },
  ...KALABALIK,
});
`
);

// 3. kelimeler.json üzerinden kare sınırları
const totalDurationSec = kelimeler.length ? (kelimeler[kelimeler.length - 1].e ?? kelimeler[kelimeler.length - 1].end ?? 25) : 25;
const totalFrames = Math.max(120, Math.round(totalDurationSec * 30) + 30);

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
  const val = c.isik === "aksam" ? "gunbatimi" : c.isik;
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

// 4. hikaye.ts — Her video farklı dükkan (sol/orta/sağ), farklı ev açısı ve 3/4 kamera açısı alır!
const setTipi = plan.set === "ev" ? "ev" : "dukkan";
const tabelalar = Array.isArray(plan.tabelalar) && plan.tabelalar.length === 3 ? plan.tabelalar : ["MARKET", "BÜFE", "FIRIN"];
const dukkanMerkezleri = [-4.0, -0.8, 2.4]; // sol, orta, sağ dükkan
const mx = setTipi === "ev" ? [-1.5, 0.2, 1.4][hash % 3] : dukkanMerkezleri[hash % 3];
const mz = 1.85;
// Kamera yan açısı (sola/sağa çapraz 3/4 perspektif, düz duvar gibi durmasın)
const camYan = (hash % 2 === 0 ? 1 : -1) * 1.9;

const kameraSatirlari = cekimler
  .map((c, i) => {
    const idx = i + 1;
    const kam = c.kamera || "genis";
    const startF = idx === 1 ? "0" : `B(${idx})`;
    const aciYon = i % 2 === 0 ? camYan : -camYan;
    if (kam === "yakin") {
      return `  ${idx}: [{ f: ${startF}, s: (f) => push(at(${mx + aciYon * 0.6}, 1.52, ${mz + 3.1}), at(${mx - 0.35}, 1.32, ${mz}), f, ${startF}, 0.004, { fov: 42, roll: 0.004 }) }],`;
    }
    if (kam === "kaydir") {
      return `  ${idx}: [{ f: ${startF}, s: (f) => move({ pos: at(${mx + 2.8}, 1.72, ${mz + 4.4}), look: at(${mx + 0.6}, 1.25, ${mz}), fov: 48 }, { pos: at(${mx - 2.2}, 1.62, ${mz + 4.6}), look: at(${mx - 0.4}, 1.25, ${mz}), fov: 50 }, f, ${startF}, BITIS[${i}]) }],`;
    }
    if (kam === "yukari") {
      return `  ${idx}: [{ f: ${startF}, s: (f) => { const k = glide((f - ${startF}) / 65); return { pos: at(lerp(${mx + aciYon * 0.5}, ${mx + aciYon * 1.1}, k), lerp(1.9, 3.8, k), lerp(${mz + 4.6}, ${mz + 7.0}, k)), look: at(${mx}, 1.25, ${mz - 0.3}), fov: 54 }; } }],`;
    }
    return `  ${idx}: [{ f: ${startF}, s: (f) => push(at(${mx + aciYon}, 1.72, ${mz + 4.8}), at(${mx}, 1.25, ${mz - 0.4}), f, ${startF}, 0.003, { fov: 50, roll: -0.003 }) }],`;
  })
  .join("\n");

const setlerConfig = setTipi === "ev" ? `{ orta: "ev" }` : `{ orta: "dukkan", tabelalar: ${JSON.stringify(tabelalar)} }`;

fs.writeFileSync(
  path.join(videoDir, "hikaye.ts"),
  `import { Video, CamKey, cekimListesi, push, move, at, glide, lerp } from "../../motor/core";
import { sahne } from "./sahne";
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
  odak: () => ({ cInf: 10, focus: [${mx}, 1.35, ${mz}] }),
  golge: () => ({ target: [${mx}, 0, ${mz}], half: 10 }),
  altyaziY: () => 0.80,
  setler: ${setlerConfig},
  sahne,
};
`
);

// 5. sahne.ts — her çekimde farklı karakter yerleşimi (tekli yakın, yürüyüş, kalabalık dağınık)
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
      ? `balon(out, f, ${startF} + 6, BITIS[${i}] - 4, ${JSON.stringify(String(c.balon).slice(0, 12))}, ${mx - 0.55}, SW + 1.98, ${mz}, 0.5);`
      : "";
    const terLine =
      expr1 === "shock" || expr1 === "nervous"
        ? `sweat(out, f, ${startF} + 8, ${mx - 0.35}, SW + 1.62, ${mz + 0.1}, 0.12);`
        : "";

    if (aksiyon === "yuru") {
      const yon = i % 2 === 0 ? 1 : -1;
      return `    case ${idx}: {
      const t = clamp01((f - ${startF}) / 36);
      const ax = lerp(${mx + yon * 3.4}, ${mx - 0.55}, easeOut(t));
      front(out, cam, "ana", f, ax, SW, ${mz + 0.15}, { mode: t < 1 ? "stroll" : "stand", phase: yuru(ax, 0.9), ...bak(cam, ax, ${mz + 0.15}, ${mx + 0.75}, ${mz}), expr: ${JSON.stringify(expr1)} });
      front(out, cam, "yan", f, ${mx + 0.75}, SW, ${mz - 0.2}, { mode: "stand", ...bak(cam, ${mx + 0.75}, ${mz - 0.2}, ax, ${mz + 0.15}), expr: ${JSON.stringify(expr2)} });
      ${balonLine}
      break;
    }`;
    }

    if (aksiyon === "kalabalik") {
      return `    case ${idx}:
      front(out, cam, "ana", f, ${mx - 0.9}, SW, ${mz + 0.2}, { mode: "stand", prop: ${prop1}, ...bak(cam, ${mx - 0.9}, ${mz + 0.2}, ${mx + 0.5}, ${mz}), expr: ${JSON.stringify(expr1)} });
      front(out, cam, "yan", f, ${mx + 0.45}, SW, ${mz - 0.25}, { mode: "stand", ...bak(cam, ${mx + 0.45}, ${mz - 0.25}, ${mx - 0.9}, ${mz + 0.2}), expr: ${JSON.stringify(expr2)} });
      [0, 1, 2].forEach((j) => {
        const kx = ${mx + 1.25} + j * 0.85;
        const kz = ${mz} + (j % 2 ? 0.35 : -0.35);
        front(out, cam, \`k\${(j + ${hash}) % 10}\`, f, kx, SW, kz, { mode: "stand", prop: j % 2 ? "phone" : null, ...bak(cam, kx, kz, ${mx - 0.9}, ${mz + 0.2}), expr: "awe" });
      });
      ${balonLine}
      break;`;
    }

    // Yakın çekimde ana karakter kameraya daha yakın tek başına veya yan karakter biraz geride
    if (kam === "yakin") {
      return `    case ${idx}:
      front(out, cam, "ana", f, ${mx - 0.35}, SW, ${mz + 0.25}, { mode: "stand", prop: ${prop1}, ...bak(cam, ${mx - 0.35}, ${mz + 0.25}, ${mx - 0.35}, ${mz + 3.0}), expr: ${JSON.stringify(expr1)} });
      front(out, cam, "yan", f, ${mx + 0.95}, SW, ${mz - 0.55}, { mode: "stand", ...bak(cam, ${mx + 0.95}, ${mz - 0.55}, ${mx - 0.35}, ${mz + 0.25}), expr: ${JSON.stringify(expr2)} });
      ${terLine}
      ${balonLine}
      break;`;
    }

    return `    case ${idx}:
      front(out, cam, "ana", f, ${mx - 0.75}, SW, ${mz + 0.1}, { mode: "stand", prop: ${prop1}, ...bak(cam, ${mx - 0.75}, ${mz + 0.1}, ${mx + 0.65}, ${mz - 0.15}), expr: ${JSON.stringify(expr1)} });
      front(out, cam, "yan", f, ${mx + 0.65}, SW, ${mz - 0.15}, { mode: "stand", ...bak(cam, ${mx + 0.65}, ${mz - 0.15}, ${mx - 0.75}, ${mz + 0.1}), expr: ${JSON.stringify(expr2)} });
      ${terLine}
      ${balonLine}
      break;`;
  })
  .join("\n");

fs.writeFileSync(
  path.join(videoDir, "sahne.ts"),
  `import { Stage, CamInfo, sweat } from "../../motor/kart";
import { bosSahne, bak, balon, yuru } from "../../motor/yardim";
import { easeOut, lerp, clamp01 } from "../../motor/core";
import { SW } from "../../setler/olculer";
import { front } from "./karakterler";
import { BITIS, ISIK } from "./zaman";

const B = (n: number) => (n < 2 ? 0 : BITIS[n - 2]);

export const sahne = (c: number, f: number, cam: CamInfo): Stage => {
  const out = bosSahne(ISIK[c] || "gunduz");
  switch (c) {
${sahneCases}
    default:
      front(out, cam, "ana", f, ${mx - 0.65}, SW, ${mz}, { mode: "stand", expr: "smile" });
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

const ortamTipi = isikMap[1] === "gece" ? "gece" : "gunduz";
const miksYol = path.join(KOK, "senaryolar", ad, "miks.json");
fs.writeFileSync(
  miksYol,
  JSON.stringify(
    {
      tempo: 116,
      bolumler,
      efektler,
      ortam: [[ortamTipi, 0, "son"]],
    },
    null,
    2
  )
);

console.log(`Sahne derlendi (cesitlilik=${hash % 3}): src/videolar/${ad}/ (${n} çekim, ${totalFrames} kare)`);
