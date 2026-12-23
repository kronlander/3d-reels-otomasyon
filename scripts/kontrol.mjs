// npm run kontrol: bilgisayar hazır mı? Eksikleri ve çözümünü söyler. Hiçbir şey kurmaz, değiştirmez.
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { KOK, tarayici, uv } from "./ortak.mjs";

const win = process.platform === "win32"; let eksik = 0;
const yaz = (ok, ad, not, zorunlu = true) => { if (!ok && zorunlu) eksik++; console.log(`${ok ? "✓" : zorunlu ? "✗" : "!"} ${ad}${not ? `: ${not}` : ""}`); };
const [maj, min] = process.versions.node.split(".").map(Number);
yaz(maj > 20 || (maj === 20 && min >= 19), `Node.js ${process.version}`, maj >= 20 ? "" : "nodejs.org adresinden LTS sürümünü kur");
yaz(fs.existsSync(path.join(KOK, "node_modules/remotion")), "Proje paketleri", fs.existsSync(path.join(KOK, "node_modules/remotion")) ? "" : "npm install çalıştır");
const u = uv(); yaz(!!u, "uv (ses araçları)", u ? spawnSync(u, ["--version"], { encoding: "utf8" }).stdout.trim() : win ? "winget install --id=astral-sh.uv -e" : "curl -LsSf https://astral.sh/uv/install.sh | sh");
const t = tarayici(); yaz(!!t, "Chrome ya da Edge", t ?? "yok; Remotion ilk üretimde kendi tarayıcısını indirir. Sorun olursa Google Chrome kur", false);
const gb = Math.round(os.totalmem() / 2 ** 30); yaz(gb >= 8, `Bellek ${gb} GB`, gb >= 16 ? "" : "16 GB önerilir; 8 GB'ta diğer programları kapat", false);
try { const d = fs.statfsSync(KOK), bos = Math.round((d.bavail * d.bsize) / 2 ** 30); yaz(bos >= 10, `Boş disk ${bos} GB`, bos >= 10 ? "" : "en az 10 GB boş yer aç"); } catch { /* eski dosya sistemi */ }
if (/OneDrive|iCloud|Mobile Documents/i.test(KOK)) yaz(false, "Klasör yeri", "paket OneDrive/iCloud içinde. Eşitlenmeyen bir klasöre taşı (Mac: ev klasörün, Windows: C:\\3d-reels-paketi)", false);
if (win && KOK.length > 60) yaz(false, "Klasör yolu uzun", "Windows'ta kısa bir yola taşı: C:\\3d-reels-paketi", false);
console.log(eksik ? `\n${eksik} eksik var.` : "\nHer şey hazır. Claude'a \"yeni video yapalım\" yaz."); process.exit(eksik ? 1 : 0);
