// npm run kare -- <ad> <kare,kare,...> [ölçek=0.5] [sade]: karelerin fotoğrafını cikti/<ad>/ altına üretir; "sade" = altyazısız (kapak için).
//   ileri kullanım: 4. değer JSON olabilir, ör. {"dbgCam":{"pos":[0,3,9],"look":[0,1,0],"fov":50}} (serbest kamera), {"nocast":true} (karaktersiz)
import path from "node:path";
import fs from "node:fs";
import { KOK, videoAdi, hazirla, ac, hata } from "./ortak.mjs";

const [a, kareler, olcek = "0.5", props = ""] = process.argv.slice(2), ad = videoAdi(a), liste = (kareler ?? "").split(",").map(Number);
if (!kareler || liste.some((n) => !Number.isInteger(n) || n < 0)) hata("kare numaraları eksik. Örnek: npm run kare -- ornek 50,120,300");
hazirla();
const { renderStill } = await import("@remotion/renderer"), o = await ac(ad, props === "sade" ? { sade: true } : props ? JSON.parse(props) : {}), klasor = path.join(KOK, "cikti", ad);
fs.mkdirSync(klasor, { recursive: true });
for (const f of liste) {
  if (f >= o.composition.durationInFrames) { console.log(`kare ${f} yok (video ${o.composition.durationInFrames} kare)`); continue; }
  const t = Date.now(), output = path.join(klasor, `kare_${String(f).padStart(4, "0")}.jpg`);
  await renderStill({ ...o, frame: f, output, imageFormat: "jpeg", jpegQuality: 90, scale: Number(olcek) });
  console.log(path.relative(KOK, output), `${((Date.now() - t) / 1000).toFixed(1)} sn`);
}
process.exit(0);
