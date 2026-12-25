// npm run video -- <ad>: tam videoyu üretir: cikti/<ad>.mp4 (1080x1920, 30 fps, sesli).
import path from "node:path";
import fs from "node:fs";
import { KOK, videoAdi, hazirla, ac } from "./ortak.mjs";

const ad = videoAdi(process.argv[2]); hazirla();
const isFast = process.env.FAST_CLOUD === "1";
const fastProps = isFast ? { post: { ao: false, lens: false, bloom: false, msaa: false } } : {};
const { renderMedia } = await import("@remotion/renderer"), o = await ac(ad, fastProps), bas = Date.now(), son = path.join(KOK, "cikti", `${ad}.mp4`), yarim = path.join(KOK, "cikti", `${ad}.yarim.mp4`);
fs.mkdirSync(path.dirname(son), { recursive: true }); let onceki = -1;
// concurrency 1 şart: paralel sekmeler ekran kartında çakışıp karelerde titreme yapar
await renderMedia({ ...o, codec: "h264", crf: isFast ? 22 : 20, scale: isFast ? 0.67 : 1, imageFormat: "jpeg", jpegQuality: 92, concurrency: 1, outputLocation: yarim,
  onProgress: ({ progress }) => { const y = Math.floor(progress * 20) * 5; if (y !== onceki) { onceki = y; const g = (Date.now() - bas) / 60000; console.log(`%${y}  ${g.toFixed(1)} dk geçti${progress > 0.05 ? `, yaklaşık ${((g / progress) * (1 - progress)).toFixed(0)} dk kaldı` : ""}`); } } });
fs.renameSync(yarim, son); console.log(`\nHazır: ${path.relative(KOK, son)}`); process.exit(0);
