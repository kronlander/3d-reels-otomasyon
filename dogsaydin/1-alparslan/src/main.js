// main.js: kareyi çizer, render.mjs'e verir, tarayıcıda önizleme oynatır. Filme özel hiçbir şey yok; yeni filmde bu dosyaya dokunmayın.
// Çekim n = cNN(lt, sure, t):  lt = kesmeden beri geçen saniye, sure = çekimin uzunluğu, t = filmin saniyesi.
// İsteğe bağlı: film her karenin üstüne bir şey çizecekse (sarsıntı, ışık vuruşu) cekimler/ içinde  function herKare(t) {…}  tanımlar.
const SUBS = Q.has('subs'), ALTYAZI = Q.has('altyazi'), YAKALA = Q.has('capture');
const cekimFn = n => { try { return eval('typeof c' + String(n).padStart(2, '0') + ' === "function" ? c' + String(n).padStart(2, '0') + ' : null'); } catch { return null; } };
const SHOTS = PLAN.map(([n]) => cekimFn(n));
function shotAt(t) { let i = 0; while (i + 1 < CUT.length && t >= CUT[i + 1] - 1e-6) i++; return i; }
function temiz() { baseT(); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'; ctx.filter = 'none'; SCL = 1; LWK = 1; }
function render(t) {
  temiz(); ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H);
  if (Q.has('sayfa')) { ctx.save(); SAYFA[Q.get('sayfa')](t); ctx.restore(); return; }
  const i = shotAt(t), t0 = CUT[i], t1 = i + 1 < CUT.length ? CUT[i + 1] : DUR, n = PLAN[i][0];
  ctx.save();
  if (SHOTS[i]) SHOTS[i](t - t0, t1 - t0, t);
  else { ctx.fillStyle = '#28303a'; ctx.fillRect(0, 0, W, H); ctx.fillStyle = '#fff'; ctx.font = '900 90px Round'; ctx.textAlign = 'center'; ctx.fillText('çekim ' + n + ' daha çizilmedi', W / 2, H / 2); }
  ctx.restore(); temiz();
  if (typeof herKare === 'function') herKare(t);
  if (SUBS) subs(t, n); else if (ALTYAZI) altyazi(t);
}
// ?altyazi / --altyazi: anlatılan cümle altta, okunacak boyda (seslendirme yokken film anlaşılsın diye)
let ALT = null;
function altyazi(t) {
  if (!ALT) { ALT = []; let p = [];
    WORDS.forEach((w, i) => { p.push(w); const n = p.map(x => x.w).join(' ').length, son = WORDS[i + 1];
      if (!son || /[.!?…:]["'”’»]?$/.test(w.w) || (n > 22 && /[,;]["'”’»]?$/.test(w.w)) || n + son.w.length > (/[.!?…:]["'”’»]?$/.test(son.w) ? 56 : 44)) { ALT.push({ s: p[0].s - .08, k: w.e, e: w.e + .5, y: p.map(x => x.w).join(' ') }); p = []; } });
    for (const a of ALT) for (const k of CUT) { if (k >= a.k - .02 && k < a.e) a.e = k; if (k >= a.s - .25 && k < a.s) a.s = k; }   // eski cümle yeni çekime sarkmaz
    ALT.forEach((a, i) => { if (ALT[i + 1]) a.e = Math.min(a.e, ALT[i + 1].s); }); }
  const a = ALT.find(a => t >= a.s && t < a.e); if (!a) return;
  ctx.save(); ctx.font = '800 50px Round'; ctx.textAlign = 'center'; ctx.textBaseline = 'alphabetic'; ctx.lineJoin = 'round'; ctx.lineWidth = 12; ctx.strokeStyle = 'rgba(20,12,8,.92)'; ctx.fillStyle = '#fff';
  ctx.strokeText(a.y, W / 2, H - 58); ctx.fillText(a.y, W / 2, H - 58); ctx.restore();
}
function subs(t, n) {   // ?subs / --subs: söylenen kelimeler altta (zamanlamayı kontrol etmek için)
  let k = WORDS.findIndex(w => w.e > t - .1); if (k < 0) k = WORDS.length - 1; const a = Math.max(0, k - 3), s = WORDS.slice(a, a + 8);
  ctx.save(); ctx.font = '500 34px Inter'; ctx.textBaseline = 'middle'; ctx.fillStyle = 'rgba(0,0,0,.6)'; ctx.fillRect(0, H - 60, W, 60); let x = 90; ctx.fillStyle = '#ffd45e'; ctx.fillText(String(n), 24, H - 30);
  for (const w of s) { ctx.fillStyle = t >= w.s ? '#fff' : 'rgba(255,255,255,.45)'; ctx.fillText(w.w, x, H - 30); x += ctx.measureText(w.w + ' ').width; } ctx.restore();
}

// ── render.mjs için ──
window.ayniMi = (t, ara) => {   // aynı an, araya başka kareler girince de aynı mı: en büyük piksel farkı (0-255) ve belirgin farklı piksel sayısı
  const al = () => { render(t); return cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data; };
  render(t); const a = al(); ara.forEach(x => render(x)); const b = al(); let en = 0, say = 0;
  for (let i = 0; i < a.length; i++) { const d = Math.abs(a[i] - b[i]); if (d > en) en = d; if (d > 16) say++; }
  return { en, say };
};
window.captureAt = t => { render(t); return cv.toDataURL('image/jpeg', .93); };
let sh = null;   // kontrol sayfası: küçük kareler yan yana, üstünde saniye ve çekim no
window.sheetStart = (n, cols, tw) => { const th = Math.round(tw * 9 / 16), c = document.createElement('canvas'); c.width = cols * (tw + 4) - 4; c.height = Math.ceil(n / cols) * (th + 4) - 4; sh = { c, g: c.getContext('2d'), cols, tw, th }; sh.g.fillStyle = '#303030'; sh.g.fillRect(0, 0, c.width, c.height); };
window.sheetAdd = (k, yazi) => { const x = (k % sh.cols) * (sh.tw + 4), y = Math.floor(k / sh.cols) * (sh.th + 4), g = sh.g; g.drawImage(cv, x, y, sh.tw, sh.th); g.font = '500 20px Inter'; const w = g.measureText(yazi).width + 16; g.fillStyle = 'rgba(0,0,0,.65)'; g.fillRect(x, y, w, 30); g.fillStyle = '#ffd45e'; g.fillText(yazi, x + 8, y + 21); };
window.sheetEnd = () => sh.c.toDataURL('image/jpeg', .9);
window.info = () => ({ TOTAL: DUR, FPS: 30, fontsOk: YAZI.every(f => document.fonts.check(f)), shots: PLAN.map(([n], i) => ({ id: 'c' + String(n).padStart(2, '0'), bas: CUT[i], cizildi: !!SHOTS[i] })), sayfalar: typeof SAYFA === 'object' ? Object.keys(SAYFA) : [] });

// ── önizleme ──
const YAZI = ['900 80px Slab', '800 40px Slab', 'italic 600 40px Ital', '900 80px Round', '800 40px Round', '700 40px Hand', '500 40px Inter'];
document.fonts.ready.then(() => Promise.all(YAZI.map(f => document.fonts.load(f, 'ALPŞİĞÜÇÖıüğşçöİ')))).then(() => { window.ready = true; if (!YAKALA) onizle(); });
function onizle() {
  const bilgi = document.getElementById('bilgi'), ses = new Audio(FILM.klasor + 'ses/miks.mp3'); let sesli = false, oynuyor = false, an = +(Q.get('t') || 0), p0 = 0;
  const cal = () => { ses.currentTime = an; ses.play().catch(() => { sesli = false; p0 = performance.now() - an * 1000; }); };
  ses.addEventListener('canplaythrough', () => { sesli = true; if (oynuyor) cal(); }, { once: true });   // film ses yüklenmeden başlatıldıysa ses ona yetişir
  const simdi = () => !oynuyor ? an : sesli && !ses.ended ? ses.currentTime : (performance.now() - p0) / 1000;
  const git = t => { an = clamp(t, 0, DUR - .001); p0 = performance.now() - an * 1000; if (sesli) ses.currentTime = an; ciz(); };
  const ciz = () => { render(an); const i = shotAt(an); bilgi.textContent = `${an.toFixed(2)} / ${DUR.toFixed(1)} sn   çekim ${PLAN[i][0]}   ${sesli ? '' : '(sessiz)  '} boşluk: oynat/durdur   ←/→: bir kare   J/L: 5 sn   , ve . : önceki/sonraki çekim`; };
  const oynat = () => { oynuyor = !oynuyor; if (oynuyor) { p0 = performance.now() - an * 1000; if (sesli) cal(); } else ses.pause(); };
  addEventListener('keydown', e => { const k = e.key; if (k === ' ') { e.preventDefault(); oynat(); } else if (k === 'ArrowRight') git(an + 1 / 30); else if (k === 'ArrowLeft') git(an - 1 / 30); else if (k === 'l' || k === 'L') git(an + 5); else if (k === 'j' || k === 'J') git(an - 5); else if (k === '.') git(CUT[Math.min(CUT.length - 1, shotAt(an) + 1)] + .001); else if (k === ',') git(CUT[Math.max(0, shotAt(an) - 1)] + .001); });
  cv.addEventListener('click', oynat);
  const dongu = () => { if (oynuyor) { an = simdi(); if (an >= DUR) { oynuyor = false; ses.pause(); an = 0; } ciz(); } requestAnimationFrame(dongu); };
  ciz(); dongu();
}
