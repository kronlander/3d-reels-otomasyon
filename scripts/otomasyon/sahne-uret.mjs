// AI senaryo planını (plan.json) + kelimeler.json'u geçerli Remotion/Three.js sahne koduna derler.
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
    hat: ${JSON.stringify(k1.hat || "cap")},
    cap: ${JSON.stringify(k1.cap || "#e8443a")},
    hair: "#3a2a20",
    skin: "#fff3e8",
  },
  yan: {
    jacket: ${JSON.stringify(k2.jacket || "#f08a2c")},
    tee: true,
    pants: ${JSON.stringify(k2.pants || "#2a2a3a")},
    boots: "#f4f1ea",
    hat: ${JSON.stringify(k2.hat || "none")},
    hair: "#2a1e1e",
    skin: "#fff3e8",
  },
  ...KALABALIK,
});
`
);

// 3. kelimeler.json üzerinden her çekimin başlangıç/bitiş karesini bul
const totalDurationSec = kelimeler.length ? (kelimeler[kelimeler.length - 1].e ?? kelimeler[kelimeler.length - 1].end ?? 25) : 25;
const totalFrames = Math.max(90, Math.round(totalDurationSec * 30) + 30);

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

// 4. hikaye.ts (set + kamera açıları)
const setTipi = ["dukkan", "kafe", "ev", "sokak"].includes(plan.set) ? plan.set : "dukkan";
const tabelalar = Array.isArray(plan.tabelalar) && plan.tabelalar.length === 3 ? plan.tabelalar : ["KAFE", "MARKET", "FIRIN"];

// Sete göre temel koordinatlar
const sahneMerkez = setTipi === "kafe" ? { x: 8.0, y: 1.6, z: -3.5 } : setTipi === "ev" ? { x: -0.6, y: 1.5, z: -2.2 } : { x: -0.8, y: 1.6, z: 1.5 };

const kameraSatirlari = cekimler
  .map((c, i) => {
    const idx = i + 1;
    const kam = c.kamera || "genis";
    const startF = idx === 1 ? "0" : `B(${idx})`;
    if (kam === "yakin") {
      return `  ${idx}: [{ f: ${startF}, s: (f) => push(at(${sahneMerkez.x + 0.8}, ${sahneMerkez.y}, ${sahneMerkez.z + 3.2}), at(${sahneMerkez.x}, ${sahneMerkez.y - 0.1}, ${sahneMerkez.z}), f, ${startF}, 0.005, { fov: 40, roll: 0.004 }) }],`;
    }
    if (kam === "kaydir") {
      return `  ${idx}: [{ f: ${startF}, s: (f) => move({ pos: at(${sahneMerkez.x + 2.8}, ${sahneMerkez.y + 0.2}, ${sahneMerkez.z + 4.8}), look: at(${sahneMerkez.x + 1.2}, ${sahneMerkez.y - 0.1}, ${sahneMerkez.z}), fov: 48 }, { pos: at(${sahneMerkez.x - 1.6}, ${sahneMerkez.y + 0.2}, ${sahneMerkez.z + 4.8}), look: at(${sahneMerkez.x - 0.2}, ${sahneMerkez.y - 0.1}, ${sahneMerkez.z}), fov: 50 }, f, ${startF}, BITIS[${i}]) }],`;
    }
    if (kam === "yukari") {
      return `  ${idx}: [{ f: ${startF}, s: (f) => { const k = glide((f - ${startF}) / 75); return { pos: at(lerp(${sahneMerkez.x}, ${sahneMerkez.x + 1.2}, k), lerp(2.5, 4.8, k), lerp(${sahneMerkez.z + 5.2}, ${sahneMerkez.z + 7.5}, k)), look: at(${sahneMerkez.x}, 1.4, ${sahneMerkez.z}), fov: 54 }; } }],`;
    }
    return `  ${idx}: [{ f: ${startF}, s: (f) => push(at(${sahneMerkez.x - 1.2}, ${sahneMerkez.y + 0.25}, ${sahneMerkez.z + 5.2}), at(${sahneMerkez.x}, ${sahneMerkez.y - 0.15}, ${sahneMerkez.z}), f, ${startF}, 0.003, { fov: 50, roll: -0.004 }) }],`;
  })
  .join("\n");

const setlerConfig =
  setTipi === "dukkan"
    ? `{ orta: "dukkan", tabelalar: ${JSON.stringify(tabelalar)} }`
    : setTipi === "kafe"
      ? `{ kafe: true }`
      : setTipi === "ev"
        ? `{ orta: "ev" }`
        : `{ orta: "dukkan", tabelalar: ${JSON.stringify(tabelalar)} }`;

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
  odak: () => ({ cInf: 8, focus: [${sahneMerkez.x}, 1.4, ${sahneMerkez.z}] }),
  golge: () => ({ target: [${sahneMerkez.x}, 0, ${sahneMerkez.z}], half: 9 }),
  altyaziY: () => 0.74,
  setler: ${setlerConfig},
  sahne,
};
`
);

// 5. sahne.ts
const sahneCases = cekimler
  .map((c, i) => {
    const idx = i + 1;
    const expr1 = ["smile", "shock", "dazed", "nervous", "stern", "awe", "grin", "neutral"].includes(c.expr1) ? c.expr1 : "smile";
    const expr2 = ["smile", "shock", "dazed", "nervous", "stern", "awe", "grin", "neutral"].includes(c.expr2) ? c.expr2 : "neutral";
    const prop1 = ["phone", "shrug", "hip", "dance"].includes(c.prop1) ? JSON.stringify(c.prop1) : "null";
    const balonLine = c.balon
      ? `balon(out, f, B(${idx}) + 6, BITIS[${i}] - 4, ${JSON.stringify(String(c.balon).slice(0, 12))}, ${sahneMerkez.x - 0.5}, SW + 2.0, ${sahneMerkez.z}, 0.5);`
      : "";
    return `    case ${idx}:
      front(out, cam, "ana", f, ${sahneMerkez.x - 0.65}, SW, ${sahneMerkez.z}, { mode: "stand", prop: ${prop1}, ...bak(cam, ${sahneMerkez.x - 0.65}, ${sahneMerkez.z}, ${sahneMerkez.x + 0.65}, ${sahneMerkez.z}), expr: ${JSON.stringify(expr1)} });
      front(out, cam, "yan", f, ${sahneMerkez.x + 0.65}, SW, ${sahneMerkez.z}, { mode: "stand", ...bak(cam, ${sahneMerkez.x + 0.65}, ${sahneMerkez.z}, ${sahneMerkez.x - 0.65}, ${sahneMerkez.z}), expr: ${JSON.stringify(expr2)} });
      ${balonLine}
      break;`;
  })
  .join("\n");

fs.writeFileSync(
  path.join(videoDir, "sahne.ts"),
  `import { Stage, CamInfo } from "../../motor/kart";
import { bosSahne, bak, balon } from "../../motor/yardim";
import { SW } from "../../setler/olculer";
import { front } from "./karakterler";
import { BITIS, ISIK } from "./zaman";

const B = (n: number) => (n < 2 ? 0 : BITIS[n - 2]);

export const sahne = (c: number, f: number, cam: CamInfo): Stage => {
  const out = bosSahne(ISIK[c] || "gunduz");
  switch (c) {
${sahneCases}
    default:
      front(out, cam, "ana", f, ${sahneMerkez.x - 0.65}, SW, ${sahneMerkez.z}, { mode: "stand", expr: "smile" });
      break;
  }
  return out;
};
`
);

// 6. liste.ts güncelle (yoksa ekle)
const listeYol = path.join(KOK, "src/videolar/liste.ts");
let liste = fs.readFileSync(listeYol, "utf8");
const varAdi = "v_" + ad.replace(/[^a-z0-9]/g, "_");
if (!liste.includes(`"${ad}":`)) {
  liste = liste
    .replace("\nexport const VIDEOLAR", `import * as ${varAdi} from "./${ad}";\n\nexport const VIDEOLAR`)
    .replace(/\n};\s*$/, `\n  "${ad}": ${varAdi},\n};\n`);
  fs.writeFileSync(listeYol, liste);
}

// 7. senaryolar/<ad>/miks.json yaz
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
      tempo: 112,
      bolumler,
      efektler,
      ortam: [[ortamTipi, 0, "son"]],
    },
    null,
    2
  )
);

console.log(`Sahne derlendi: src/videolar/${ad}/ (${n} çekim, ${totalFrames} kare)`);
