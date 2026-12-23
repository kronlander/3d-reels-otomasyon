// Ortak yardımcılar (Mac + Windows): Chrome/Edge bulma, uv bulma, paket kökü, tek render kilidi, geçici klasör.
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { spawnSync } from "node:child_process";

export const KOK = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const ilk = (l) => l.find((p) => p && fs.existsSync(p)) ?? null;
/** bilgisayardaki Chrome / Edge; yoksa null (Remotion kendi tarayıcısını indirir) */
export const tarayici = () => {
  const e = process.env, h = os.homedir();
  if (process.platform === "darwin") return ilk(["/Applications", path.join(h, "Applications")].flatMap((d) => ["Google Chrome", "Microsoft Edge"].map((n) => `${d}/${n}.app/Contents/MacOS/${n}`)));
  if (process.platform === "win32") return ilk([e.ProgramFiles, e["ProgramFiles(x86)"], e.LOCALAPPDATA].filter(Boolean).flatMap((d) => [path.join(d, "Google/Chrome/Application/chrome.exe"), path.join(d, "Microsoft/Edge/Application/msedge.exe")]));
  return ilk(["/usr/bin/google-chrome", "/usr/bin/chromium"]);
};
/** uv: PATH'te ya da kurulum klasöründe (yeni kurulunca PATH'i terminal yeniden açılana kadar görmez) */
export const uv = () => {
  const win = process.platform === "win32";
  if (spawnSync("uv", ["--version"], { stdio: "ignore" }).status === 0) return "uv";
  return ilk([path.join(os.homedir(), ".local", "bin", win ? "uv.exe" : "uv"), "/opt/homebrew/bin/uv", "/usr/local/bin/uv"]);
};
export const hata = (m) => { console.error(`\nHATA: ${m}\n`); process.exit(1); };
export const videoAdi = (ad) => {
  if (!ad) hata("video adı eksik. Örnek: npm run kare -- ornek 50,120");
  if (ad !== "vitrin" && !fs.existsSync(path.join(KOK, "src/videolar", ad))) hata(`"${ad}" adlı video yok. Var olanlar: ${fs.readdirSync(path.join(KOK, "src/videolar"), { withFileTypes: true }).filter((d) => d.isDirectory()).map((d) => d.name).join(", ")}`);
  return ad;
};
const calisiyor = (pid) => { try { process.kill(pid, 0); return true; } catch (e) { return e.code === "EPERM"; } };
/** aynı anda tek 3D üretim: iki üretim ekran kartında çakışır ve karelerde titreme yapar */
export const hazirla = () => {
  const kokGecici = process.platform === "linux" ? os.tmpdir() : path.join(KOK, ".gecici");
  const gecici = path.join(kokGecici, `r-${process.pid}`), kilit = path.join(KOK, ".gecici", "kilit");
  fs.mkdirSync(path.join(KOK, ".gecici"), { recursive: true });
  for (;;) {
    try { fs.writeFileSync(kilit, String(process.pid), { flag: "wx" }); break; } catch (e) {
      if (e.code !== "EEXIST") throw e;
      const pid = Number(fs.readFileSync(kilit, "utf8"));
      if (pid && calisiyor(pid)) hata("başka bir görüntü üretimi sürüyor. Bitmesini bekle, sonra tekrar dene.");
      fs.rmSync(kilit, { force: true });
    }
  }
  fs.mkdirSync(gecici, { recursive: true });
  process.env.TMPDIR = process.env.TEMP = process.env.TMP = gecici;
  process.on("exit", () => { fs.rmSync(gecici, { recursive: true, force: true, maxRetries: 3 }); fs.rmSync(kilit, { force: true }); });
  for (const s of ["SIGINT", "SIGTERM"]) process.on(s, () => process.exit(1));
};
/** paketi derler ve istenen videoyu seçer; stills + tam video aynı ayarları kullanır */
export const ac = async (ad, inputProps = {}) => {
  const { bundle } = await import("@remotion/bundler"), { selectComposition, ensureBrowser } = await import("@remotion/renderer");
  const browserExecutable = tarayici(), chromiumOptions = { gl: process.env.GL || "angle" }, chromeMode = browserExecutable ? "chrome-for-testing" : "headless-shell";
  if (!browserExecutable) await ensureBrowser();
  const serveUrl = await bundle({ entryPoint: path.join(KOK, "src/index.ts"), publicDir: path.join(KOK, "public") });
  const ortak = { serveUrl, inputProps, browserExecutable, chromeMode, chromiumOptions, timeoutInMilliseconds: 240000,
    onBrowserLog: (l) => { if (l.type === "error" && !/THREE\.Clock/.test(l.text)) console.log("[tarayıcı]", l.text.slice(0, 300)); } };
  return { ...ortak, composition: await selectComposition({ ...ortak, id: ad }) };
};
