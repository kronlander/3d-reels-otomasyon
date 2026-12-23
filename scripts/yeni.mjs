// npm run yeni -- <ad>: ornek videosunu kopyalayıp yeni bir video klasörü açar ve listeye ekler.
import fs from "node:fs";
import path from "node:path";
import { KOK, hata } from "./ortak.mjs";

const ad = process.argv[2];
if (!ad || !/^[a-z][a-z0-9-]{1,40}$/.test(ad)) hata('ad yalnız küçük harf, rakam ve tire içerir (Türkçe harf yok). Örnek: npm run yeni -- kedi-kafe');
const hedef = path.join(KOK, "src/videolar", ad); if (ad === "vitrin" || fs.existsSync(hedef)) hata(`"${ad}" zaten var.`);
fs.cpSync(path.join(KOK, "src/videolar/ornek"), hedef, { recursive: true });
const h = path.join(hedef, "hikaye.ts"); fs.writeFileSync(h, fs.readFileSync(h, "utf8").replace('ad: "ornek"', `ad: "${ad}"`).replace("// ORNEK:", `// ${ad} (ornek'ten kopyalandı, hikayeye göre değiştir):`));
for (const d of ["senaryolar", "public"]) fs.mkdirSync(path.join(KOK, d, ad), { recursive: true });
const l = path.join(KOK, "src/videolar/liste.ts"), degisken = "v_" + ad.replace(/-/g, "_"), s = fs.readFileSync(l, "utf8");
fs.writeFileSync(l, s.replace("\nexport const VIDEOLAR", `import * as ${degisken} from "./${ad}";\n\nexport const VIDEOLAR`).replace(/\n\n(import \* as v_)/, "\n$1").replace(/\n};\s*$/, `\n  "${ad}": ${degisken},\n};\n`));
console.log(`Hazır.\n  kod      src/videolar/${ad}/\n  senaryo  senaryolar/${ad}/  (metin.txt + ses.mp3 buraya)\nSonraki adım: npm run ses -- ${ad}`);
