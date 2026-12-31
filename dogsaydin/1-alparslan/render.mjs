// render.mjs: draws the film frame by frame in headless Chrome (parallel pages, each encoding its own piece),
// joins the pieces and adds the finished sound (filmler/<film>/ses/miks.mp3 or miks.wav, copied as it is).
//
//   node render.mjs                          → out/<film>.mp4 (1920×1080, 30 fps); the film named in paket.json
//   node render.mjs --film=benim-filmim      → out/benim-filmim.mp4
//   node render.mjs --sc=1.33333333          → 2560×1440     (--sc=2 → 4K)
//   node render.mjs --from=38 --to=42        → only these seconds (sound cut at the same place)
//   node render.mjs --check=6.5,20.2,40      → out/check/<name>.jpg: contact sheet with second and shot number, full-size stills next to it
//                                              (--cols=3 --tile=640 --per=12: more and smaller stills on one sheet; no ffmpeg needed)
//   node render.mjs --sayfa=kisiler --check=0  → a page of src/sayfalar.js (characters, places, props)
//   other flags: --name=x  --workers=4  --crf=18  --preset=medium  --height=720 (smaller file)  --audio=256 (kbit/s)
//                --altyazi (readable subtitles, for a film without narration)  --subs (word timing bar, for checking)  --ayni=12.3 (is the same moment always the same picture?)  --sessiz
// TÜRKÇE: Bu dosyayı değiştirmeniz gerekmez. Chrome ya da ffmpeg başka bir yerdeyse CHROME_PATH / FFMPEG_PATH verin (README).
import cp, { spawn, spawnSync } from 'node:child_process';
import { mkdirSync, writeFileSync, readFileSync, existsSync, rmSync } from 'node:fs';
import { homedir } from 'node:os';
import { join } from 'node:path';
import { startServer, filmBul, ROOT } from './serve.mjs';

const args = Object.fromEntries(process.argv.slice(2).filter(a => a.startsWith('--')).map(a => { const m = a.slice(2).match(/^([^=]+)(?:=(.*))?$/); return [m[1], m[2] ?? true]; }));
const dur = msg => { console.error('\nHATA: ' + msg + '\n'); process.exit(1); };

// ---------- requirements, with plain Turkish help ----------
let puppeteer;
try { puppeteer = (await import('puppeteer-core')).default; } catch (e) {
  if (e.code !== 'ERR_MODULE_NOT_FOUND') throw e;
  dur('puppeteer-core kurulu değil. Paketin ana klasöründe (package.json orada) bir kez şunu çalıştırın:\n  npm install');
}
function chromeBul() {
  const elle = process.env.CHROME_PATH;
  if (elle) { if (existsSync(elle)) return elle; dur(`CHROME_PATH içindeki dosya yok: ${elle}`); }
  const E = process.env, yollar = {
    win32: [E.ProgramFiles, E['ProgramFiles(x86)'], E.LOCALAPPDATA].filter(Boolean).flatMap(p => [join(p, 'Google/Chrome/Application/chrome.exe')])
      .concat([E['ProgramFiles(x86)'], E.ProgramFiles].filter(Boolean).map(p => join(p, 'Microsoft/Edge/Application/msedge.exe'))),
    darwin: ['', homedir()].flatMap(p => ['Google Chrome', 'Chromium', 'Microsoft Edge'].map(n => `${p}/Applications/${n}.app/Contents/MacOS/${n}`)),
    linux: ['google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser', 'microsoft-edge'].map(n => '/usr/bin/' + n).concat('/snap/bin/chromium', '/opt/google/chrome/chrome'),
  }[process.platform] || [];
  return yollar.find(p => existsSync(p)) || dur('Google Chrome bulunamadı. https://www.google.com/chrome adresinden kurun.\nBaşka bir yerde kuruluysa yolunu verin:\n'
    + '  Windows (PowerShell):  $env:CHROME_PATH = "…\\chrome.exe"; node render.mjs\n  macOS / Linux:         CHROME_PATH="/…/Google Chrome" node render.mjs\nBakılan yerler:\n  ' + yollar.join('\n  '));
}
const FFMPEG = process.env.FFMPEG_PATH || 'ffmpeg';
const film = await filmBul(args.film), CHROME = chromeBul();
if (!args.check && !args.ayni && spawnSync(FFMPEG, ['-version'], { stdio: 'ignore' }).status !== 0)
  dur('ffmpeg bulunamadı. Videoyu ve sesi o birleştirir.\n  Windows:  winget install Gyan.FFmpeg\n  macOS:    brew install ffmpeg\n  Linux:    sudo apt install ffmpeg\n'
    + 'Kurduktan sonra yeni bir terminal penceresi açın ve "ffmpeg -version" ile deneyin.\nBaşka bir yerdeyse FFMPEG_PATH ile yolunu verin. (Yalnız kare görmek için ffmpeg gerekmez: node render.mjs --check=5,10)');
const WORKERS = Math.max(1, Math.round(+args.workers || 4)), OUT = join(ROOT, 'out'); mkdirSync(OUT, { recursive: true });
const run = (cmd, a) => new Promise((ok, bad) => { const p = spawn(cmd, a, { stdio: ['ignore', 'pipe', 'pipe'] }); let err = '', out = '';
  p.on('error', bad); p.stdout.on('data', d => out += d); p.stderr.on('data', d => err += d); p.on('close', c => c ? bad(new Error(cmd + ' durdu, kod ' + c + '\n' + err.slice(-2000))) : ok(err + out)); });

const { port, close } = await startServer(0);
const browser = await puppeteer.launch({ executablePath: CHROME, headless: true, protocolTimeout: 0,
  args: ['--ignore-gpu-blocklist', '--enable-gpu-rasterization', '--window-size=1920,1080', '--disable-renderer-backgrounding', '--disable-background-timer-throttling', '--force-color-profile=srgb',
    ...(process.getuid?.() === 0 ? ['--no-sandbox'] : [])] });
const errors = [];
const SC = +(args.sc || 1), q = ['capture', `film=${encodeURIComponent(film)}`, SC !== 1 && `sc=${SC}`, args.subs && 'subs', args.altyazi && 'altyazi', args.sayfa && `sayfa=${args.sayfa}`].filter(Boolean).join('&');
async function openPage(tag = '') {
  const page = await browser.newPage();
  await page.setViewport({ width: 1920, height: 1080 });
  page.on('pageerror', e => { errors.push(e.message); console.log(`[sayfa hatası${tag}]`, e.message); });
  page.on('console', m => { const s = m.text(); if (m.type() === 'error' && !/Failed to load resource/.test(s) && tag === '#0') console.log('[sayfa]', s); });
  await page.goto(`http://127.0.0.1:${port}/index.html?${q}`, { waitUntil: 'load' });
  await page.waitForFunction('window.ready === true || window.hata', { timeout: 60000, polling: 100 });
  const hata = await page.evaluate(() => window.hata); if (hata) throw new Error(hata);
  return page;
}
const grab = async (page, t) => { const url = await page.evaluate(t => window.captureAt(t), t); return b64(url); };
const b64 = url => Buffer.from(url.slice(url.indexOf(',') + 1), 'base64');

let kod = 0, TMP = null;
try { kod = await isle(); } catch (e) { console.error('\nHATA: ' + (e?.message || e) + '\n'); kod = 1; }
if (TMP) rmSync(TMP, { recursive: true, force: true });
const cs = cp.execSync; cp.execSync = (k, o) => cs(k, String(k).startsWith('taskkill') ? { ...o, stdio: 'ignore' } : o);   // Chrome kapandıktan sonra Windows'un yazdığı zararsız "process not found" satırı görünmesin
await browser.close().catch(() => {}); await close();
process.exit(kod);

async function isle() {
  const page0 = await openPage('#0');
  const info = await page0.evaluate(() => window.info());
  if (!info.fontsOk) console.warn('UYARI: yazı tipleri yüklenmedi (fonts klasörü yerinde mi?)');
  if (args.sayfa && !info.sayfalar.includes(args.sayfa)) throw new Error(`"${args.sayfa}" diye bir sayfa yok. Var olanlar: ${info.sayfalar.join(', ')}`);
  const bos = info.shots.filter(s => !s.cizildi).map(s => s.id); if (bos.length && !args.sayfa) console.warn('UYARI: çizilmemiş çekim: ' + bos.join(', '));
  const shotOf = T => info.shots.filter(s => s.bas <= T + 1e-9).pop() || info.shots[0];

  // ---------- determinism test ----------
  if (args.ayni) {
    const t = +args.ayni; if (!(t >= 0)) throw new Error('Kullanım: --ayni=12.3');
    const { en, say } = await page0.evaluate((t, ara) => window.ayniMi(t, ara), t, [Math.max(0, info.TOTAL - t), (t * 7.3) % info.TOTAL]), farkli = say > 40;
    console.log(`t=${t}: ${farkli ? `FARKLI! ${say} yerde belirgin fark var. Çizimde Math.random, Date ya da bir önceki kareden kalan değer olabilir.` : en ? `AYNI (tarayıcının gözle görünmeyen oynaması: en çok ${en}/255)` : 'AYNI (aynı an hep aynı kareyi veriyor)'}`);
    return farkli ? 1 : 0;
  }

  // ---------- stills ----------
  if (args.check) {
    const times = String(args.check).split(',').map(s => parseFloat(s)).filter(Number.isFinite);
    if (!times.length) throw new Error('Kullanım: --check=6.5,20.2,40.9 (saniyeler, ondalık için nokta)');
    const name = String(args.name || (args.sayfa ? `sayfa_${args.sayfa}` : `${film}_${times[0]}${times.length > 1 ? '-' + times.at(-1) + '_' + times.length + 'kare' : ''}`)), dir = join(OUT, 'check', name);
    rmSync(dir, { recursive: true, force: true }); mkdirSync(dir, { recursive: true });
    const tw = +(args.tile || 640), cols = +(args.cols || 3), per = +(args.per || 12);
    for (let s = 0; s * per < times.length; s++) {
      const grup = times.slice(s * per, s * per + per);
      await page0.evaluate((n, c, w) => window.sheetStart(n, c, w), grup.length, Math.min(cols, grup.length), tw);
      for (const [k, t] of grup.entries()) {
        writeFileSync(join(dir, `${String(s * per + k).padStart(2, '0')}_${t.toFixed(2)}.jpg`), await grab(page0, t));
        await page0.evaluate((k, l) => window.sheetAdd(k, l), k, `${t.toFixed(2)} sn  ${shotOf(t).id}`);
      }
      const f = join(OUT, 'check', `${name}${times.length > per ? '_' + (s + 1) : ''}.jpg`);
      writeFileSync(f, b64(await page0.evaluate(() => window.sheetEnd()))); console.log('→ ' + f);
    }
    return errors.length ? 1 : 0;
  }

  // ---------- film / range ----------
  const FPS = info.FPS;
  let T0 = 0, T1 = info.TOTAL;
  if (args.from != null) T0 = Math.max(0, +args.from); if (args.to != null) T1 = Math.min(info.TOTAL, +args.to);
  if (!(T1 > T0)) throw new Error(`--from ve --to yanlış: film 0 ile ${info.TOTAL} saniye arasında, --to daha büyük olmalı.`);
  const full = T0 === 0 && T1 === info.TOTAL, ham = Math.round(1080 * SC), yuk = +(args.height || ham);
  if (!(yuk >= 180 && yuk % 2 === 0)) throw new Error('--height çift bir sayı olmalı: 1080, 720 …');
  const name = String(args.name || (full ? film : `${film}_${T0}-${T1}`));
  const NF = Math.round((T1 - T0) * FPS), D = NF / FPS;
  const sesK = join(ROOT, 'filmler', film, 'ses'), sesF = ['miks.wav', 'miks.mp3'].map(f => join(sesK, f)).find(existsSync) || join(sesK, 'miks.mp3'), sesVar = !args.sessiz && existsSync(sesF);
  console.log(`${name}: ${T0.toFixed(2)} → ${T1.toFixed(2)} sn, ${NF} kare, ${FPS} fps, ${Math.round(yuk * 16 / 9)}×${yuk}, ${WORKERS} işçi`);
  if (!sesVar && !args.sessiz) console.log(`  SES YOK: ${sesF} bulunamadı. Film sessiz çıkacak. Sesi hazırlamak için README'de "Ses" bölümüne bakın.`);
  if (sesVar) {   // a new film that still carries the template's sound, or a sound from an older cut
    const m = /Duration: (\d+):(\d+):([\d.]+)/.exec(String(spawnSync(FFMPEG, ['-hide_banner', '-i', sesF]).stderr)), sure = m ? +m[1] * 3600 + +m[2] * 60 + +m[3] : info.TOTAL;
    const sab = join(ROOT, 'filmler', '_sablon', 'ses', 'miks.mp3');
    if (film !== '_sablon' && existsSync(sab) && readFileSync(sab).equals(readFileSync(sesF))) console.log('  UYARI: bu ses şablonun sesi. Filmin kendi sesini yapın: python filmler/' + film + '/ses/ses_yap.py');
    else if (Math.abs(sure - info.TOTAL) > .5) console.log(`  UYARI: ses ${sure.toFixed(1)} sn, film ${info.TOTAL.toFixed(1)} sn. Ses büyük ihtimalle eski: filmin ses betiğini yeniden çalıştırın.`);
  }
  TMP = join(OUT, '_tmp_' + name); rmSync(TMP, { recursive: true, force: true }); mkdirSync(TMP, { recursive: true });
  const per = Math.ceil(NF / WORKERS), t0 = Date.now(); let made = 0;
  const chunks = [], olcek = yuk === ham ? '' : `scale=-2:${yuk}:flags=lanczos,`;
  await Promise.all(Array.from({ length: WORKERS }, async (_, w) => {
    const a = w * per, b = Math.min(NF, a + per); if (a >= b) return;
    const page = w === 0 ? page0 : await openPage('#' + w);
    const f = join(TMP, `chunk${String(w).padStart(2, '0')}.mp4`); chunks[w] = f;
    const ff = spawn(FFMPEG, ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', String(FPS), '-i', '-',
      '-vf', olcek + 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-preset', String(args.preset || 'medium'), '-crf', String(args.crf || 18),
      '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-r', String(FPS), f], { stdio: ['pipe', 'inherit', 'inherit'] });
    let bitti = null; const closed = new Promise(ok => { ff.on('close', c => { bitti = c; ok(); }); ff.on('error', () => { bitti = -1; ok(); }); });
    ff.stdin.on('error', () => {});
    for (let i = a; i < b; i++) {
      const buf = await grab(page, T0 + i / FPS);
      if (bitti !== null) throw new Error('ffmpeg görüntüyü yazarken durdu (üstteki satıra bakın; disk dolu olabilir).');
      if (!ff.stdin.write(buf)) await Promise.race([new Promise(ok => ff.stdin.once('drain', ok)), closed]);
      if (++made % 200 === 0) console.log(`  ${made}/${NF} kare  ${((Date.now() - t0) / 1000).toFixed(0)} sn`);
    }
    ff.stdin.end(); await closed; if (bitti) throw new Error('ffmpeg görüntüyü yazamadı, kod ' + bitti);
    if (w) await page.close();
  }));
  const list = join(TMP, 'list.txt'); writeFileSync(list, chunks.filter(Boolean).map(f => `file '${f.replace(/\\/g, '/').replace(/'/g, "'\\''")}'`).join('\n'));
  const mp4 = join(OUT, name + '.mp4');
  const sesA = sesVar ? ['-i', sesF, '-filter_complex', `[1:a]atrim=start=${T0.toFixed(4)}:duration=${D.toFixed(4)},asetpts=PTS-STARTPTS,aresample=48000,apad=whole_dur=${D.toFixed(4)}[a]`,
    '-map', '0:v', '-map', '[a]', '-c:a', 'aac', '-b:a', `${args.audio || 256}k`, '-ar', '48000'] : ['-map', '0:v'];
  await run(FFMPEG, ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', list, ...sesA, '-c:v', 'copy', '-movflags', '+faststart', mp4]);
  console.log(`→ ${mp4}  (toplam ${((Date.now() - t0) / 1000).toFixed(1)} sn)${errors.length ? `  ${errors.length} sayfa hatası` : ''}`);
  if (sesVar) {   // loudness of the finished file
    const log = await run(FFMPEG, ['-hide_banner', '-nostats', '-i', mp4, '-map', '0:a', '-af', 'ebur128=peak=true', '-f', 'null', '-']), s = log.slice(log.lastIndexOf('Summary:'));
    console.log(`  ses: ${(/I:\s+(-?[\d.]+) LUFS/.exec(s) || [])[1]} LUFS, en yüksek tepe ${(/Peak:\s+(-?[\d.]+) dBFS/.exec(s) || [])[1]} dBTP (hedef: seslendirmeli film −14, seslendirmesiz −16 LUFS; tepe −1'in altında)`);
  }
  return errors.length ? 1 : 0;
}
