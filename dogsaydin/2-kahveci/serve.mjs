// serve.mjs: tiny static web server for the film page.
//   node serve.mjs                        → http://localhost:8187/   (paket.json içindeki film)
//   node serve.mjs --film=benim-filmim --port=8190      (?t=42 o saniyeden başlar, ?subs kelimeleri gösterir)
//   import { startServer }                → render.mjs starts one on a free port
// It serves only this folder, only to this computer (127.0.0.1).
import { createServer } from 'node:http';
import { readFile, stat, readdir } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { extname, join, normalize, resolve, sep } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

export const ROOT = resolve(fileURLToPath(new URL('.', import.meta.url)));
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json; charset=utf-8',
  '.wav': 'audio/wav', '.mp3': 'audio/mpeg', '.m4a': 'audio/mp4', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.woff2': 'font/woff2' };

// --film=<name> must be a folder in filmler/ that holds a film.json; without it: the film named in paket.json
export async function filmBul(ad) {
  ad = String(ad || JSON.parse(await readFile(join(ROOT, 'paket.json'), 'utf8')).film);
  if (/^[\p{L}\p{N}_-]+$/u.test(ad) && existsSync(join(ROOT, 'filmler', ad, 'film.json'))) return ad;
  const var_ = (await readdir(join(ROOT, 'filmler'), { withFileTypes: true })).filter(d => d.isDirectory()).map(d => d.name);
  console.error(`HATA: "filmler/${ad}/film.json" bulunamadı.\nVar olan filmler: ${var_.join(', ')}\nKlasör adında boşluk kullanmayın: benim-filmim gibi yazın.`);
  process.exit(1);
}

export function startServer(port = 8187, host = '127.0.0.1') {
  const server = createServer(async (req, res) => {
    try {
      if (req.method !== 'GET' && req.method !== 'HEAD') { res.writeHead(405).end(); return; }
      const url = new URL(req.url, 'http://x'), rel = decodeURIComponent(url.pathname === '/' ? '/index.html' : url.pathname);
      const file = normalize(join(ROOT, rel));
      if (!file.startsWith(ROOT + sep)) { res.writeHead(403).end('forbidden'); return; }
      const st = await stat(file);
      if (!st.isFile()) { res.writeHead(404).end('not found'); return; }
      const type = TYPES[extname(file).toLowerCase()] || 'application/octet-stream';
      const data = await readFile(file);
      const range = req.headers.range && /bytes=(\d*)-(\d*)/.exec(req.headers.range);   // audio seeking in the preview
      if (range) {
        const a = range[1] ? +range[1] : 0, b = range[2] ? Math.min(+range[2], data.length - 1) : data.length - 1;
        res.writeHead(206, { 'Content-Type': type, 'Content-Range': `bytes ${a}-${b}/${data.length}`, 'Accept-Ranges': 'bytes', 'Content-Length': b - a + 1, 'Cache-Control': 'no-cache' });
        res.end(data.subarray(a, b + 1));
      } else {
        res.writeHead(200, { 'Content-Type': type, 'Content-Length': data.length, 'Accept-Ranges': 'bytes', 'Cache-Control': 'no-cache' });
        res.end(data);
      }
    } catch { res.writeHead(404).end('not found'); }
  });
  return new Promise((ok, bad) => { server.once('error', bad);
    server.listen(port, host, () => ok({ server, port: server.address().port, close: () => new Promise(r => { server.close(r); server.closeAllConnections(); }) })); });
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const arg = k => process.argv.find(a => a.startsWith(`--${k}=`))?.slice(k.length + 3);
  const port = +(arg('port') || 8187), film = await filmBul(arg('film'));
  try {
    const { port: p } = await startServer(port);
    console.log(`Önizleme hazır. Tarayıcıda açın:\n  http://localhost:${p}/?film=${encodeURIComponent(film)}\nBoşluk: oynat/durdur   ←/→: bir kare   J/L: 5 saniye   , ve . : önceki/sonraki çekim\nKapatmak için bu pencerede Ctrl+C.`);
  } catch (e) {
    if (e.code !== 'EADDRINUSE') throw e;
    console.error(`HATA: ${port} numaralı kapı dolu (önizleme başka bir pencerede açık olabilir). Deneyin: node serve.mjs --port=${port + 1}`); process.exit(1);
  }
}
