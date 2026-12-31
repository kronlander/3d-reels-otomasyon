// isik.js : bu stilin asil gorunumu. Sahne isigi (renk tonu + kenar isigi), karanliktan acilma, duvar golgesi, sepya ani, etiketler.
Object.assign(PAL, {
  kahve: '#4a2a18', kahveSh: '#2f190e', kahveHi: '#7a4a2a', kopuk: '#c9935a', bakir: '#c26a3a', bakirSh: '#8a4424', bakirHi: '#ef9d62',
  cini: '#2f6fae', ciniSh: '#1f4d80', porselen: '#f6f1e6', porselenSh: '#cfc8ba', zumrut: '#1fae74', zumrutSh: '#0f7a4e', zumrutHi: '#8df0bf',
  gece: '#141a33', geceSh: '#0b0f20', geceHi: '#2a3560', mum: '#ffb74a', ay: '#b9c8ff', kor: '#ff8a2e',
});
// isik({ton, a, rim, yon:[dx,dy], w, hale, kara, ic}, fn): fn'in cizdigi seyi sahnenin isigina sokar.
//   ton, a   : carpma rengi ve gucu (gece '#7d86c8' .55 · mum '#ffb066' .35 · yangin '#ff9a4a' .4)
//   rim, yon : kenar isigi rengi ve isigin geldigi yon ([1,-.4] = sagdan ustten). w = kalinlik px. rim2, yon2 ikinci isik.
//   hale     : disari tasan yumusak parlama (0…1).  ic: ic yuzde yumusak ikinci serit (0…1, varsayilan .35)
//   kara     : 0…1, 1 = tamamen siyah siluet (karanliktan yuze acilma: kara 1 → 0)
// ic ice KULLANILMAZ (tek tampon). Icinde bulanik()/siluet() de cagirma.
// YENI FILMLERDE isik2() KULLANIN. isik() karenin kenarindan cikan figurde kenar boyunca sahte bir parlak cizgi birakir;
// kahveci filminin bitmis kareleri degismesin diye oldugu gibi duruyor.
function isik(o, fn) {
  const A = layer('isA'), g = A.getContext('2d'); g.setTransform(ctx.getTransform()); withCtx(g, fn);
  const son = layer('isB'), b = son.getContext('2d'); b.drawImage(A, 0, 0);
  if (o.ton && (o.a ?? .5) > 0) { b.globalCompositeOperation = 'multiply'; b.globalAlpha = o.a ?? .5; b.fillStyle = o.ton; b.fillRect(0, 0, son.width, son.height); }
  if (o.kara > 0) { b.globalCompositeOperation = 'source-over'; b.globalAlpha = clamp(o.kara); b.fillStyle = o.karaCol || '#070509'; b.fillRect(0, 0, son.width, son.height); }
  b.globalAlpha = 1; b.globalCompositeOperation = 'destination-in'; b.drawImage(A, 0, 0); b.globalCompositeOperation = 'source-over';
  const serit = (col, yon, w, a) => { const R = layer('isR'), r = R.getContext('2d'), d = Math.hypot(yon[0], yon[1]) || 1, q = w * SC;
    r.drawImage(A, 0, 0); r.globalCompositeOperation = 'source-in'; r.fillStyle = col; r.fillRect(0, 0, R.width, R.height); r.globalCompositeOperation = 'destination-out'; r.drawImage(A, -yon[0] / d * q, -yon[1] / d * q); return [R, a]; };
  const L = [[o.rim, o.yon || [1, -.35], o.w ?? 7], [o.rim2, o.yon2 || [-1, -.3], o.w2 ?? o.w ?? 6]].filter(q => q[0]);
  ctx.save(); baseT();
  for (const [col, yon, w] of L) if (o.hale) { const [R] = serit(col, yon, w * 1.6); ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha *= o.hale; ctx.filter = `blur(${22 * SC}px)`; ctx.drawImage(R, 0, 0, W, H); ctx.restore(); }
  ctx.drawImage(son, 0, 0, W, H);
  for (const [col, yon, w] of L) {
    const ic = o.ic ?? .35; if (ic > 0) { const [R] = serit(col, yon, w * 5.5); ctx.save(); ctx.globalCompositeOperation = 'soft-light'; ctx.globalAlpha *= ic; ctx.drawImage(R, 0, 0, W, H); ctx.restore(); }
    const [R] = serit(col, yon, w); ctx.save(); ctx.globalAlpha *= o.rimA ?? .95; ctx.drawImage(R, 0, 0, W, H); ctx.restore();
  }
  ctx.restore();
}
// isik2(o, fn): isik() ile ayni secenekler, ayni gorunum; figur kadrajdan ciksa da cercevede parlak cizgi birakmaz.
// (Kenar isigi, seklin kaydirilmis kopyasindan bulunur. Kopya cerceveden iceri kayinca acikta kalan serit, burada karenin son pikselleri uzatilarak kapatilir.)
function isik2(o, fn) {
  const A = layer('isA'), g = A.getContext('2d'); g.setTransform(ctx.getTransform()); withCtx(g, fn);
  const son = layer('isB'), b = son.getContext('2d'); b.drawImage(A, 0, 0);
  if (o.ton && (o.a ?? .5) > 0) { b.globalCompositeOperation = 'multiply'; b.globalAlpha = o.a ?? .5; b.fillStyle = o.ton; b.fillRect(0, 0, son.width, son.height); }
  if (o.kara > 0) { b.globalCompositeOperation = 'source-over'; b.globalAlpha = clamp(o.kara); b.fillStyle = o.karaCol || '#070509'; b.fillRect(0, 0, son.width, son.height); }
  b.globalAlpha = 1; b.globalCompositeOperation = 'destination-in'; b.drawImage(A, 0, 0); b.globalCompositeOperation = 'source-over';
  const serit = (col, yon, w) => {
    const R = layer('isR'), r = R.getContext('2d'), d = Math.hypot(yon[0], yon[1]) || 1, q = w * SC, dx = -yon[0] / d * q, dy = -yon[1] / d * q, w0 = R.width, h0 = R.height;
    r.drawImage(A, 0, 0); r.globalCompositeOperation = 'source-in'; r.fillStyle = col; r.fillRect(0, 0, w0, h0); r.globalCompositeOperation = 'destination-out'; r.drawImage(A, dx, dy);
    if (dx < 0) r.drawImage(A, w0 - 2, 0, 1, h0, w0 + dx - 1, dy, 2 - dx, h0); if (dx > 0) r.drawImage(A, 1, 0, 1, h0, -1, dy, dx + 2, h0);
    if (dy < 0) r.drawImage(A, 0, h0 - 2, w0, 1, dx, h0 + dy - 1, w0, 2 - dy); if (dy > 0) r.drawImage(A, 0, 1, w0, 1, dx, -1, w0, dy + 2);
    return R;
  };
  const L = [[o.rim, o.yon || [1, -.35], o.w ?? 7], [o.rim2, o.yon2 || [-1, -.3], o.w2 ?? o.w ?? 6]].filter(q => q[0]), ic = o.ic ?? .35;
  ctx.save(); baseT();
  for (const [col, yon, w] of L) if (o.hale) { const R = serit(col, yon, w * 1.6); ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha *= o.hale; ctx.filter = `blur(${22 * SC}px)`; ctx.drawImage(R, 0, 0, W, H); ctx.restore(); }
  ctx.drawImage(son, 0, 0, W, H);
  for (const [col, yon, w] of L) {
    if (ic > 0) { const R = serit(col, yon, w * 5.5); ctx.save(); ctx.globalCompositeOperation = 'soft-light'; ctx.globalAlpha *= ic; ctx.drawImage(R, 0, 0, W, H); ctx.restore(); }
    const R = serit(col, yon, w); ctx.save(); ctx.globalAlpha *= o.rimA ?? .95; ctx.drawImage(R, 0, 0, W, H); ctx.restore();
  }
  ctx.restore();
}
// hazir isiklar: isik2({...ISIK.gece, kara: .5}, fn)
const ISIK = {
  mum:    { ton: '#ffc08a', a: .55, rim: '#ffb04a', yon: [1, -.2], w: 7, hale: .55 },              // kahve ocagi / mum, sagdan
  ocak:   { ton: '#ff9d5c', a: .55, rim: '#ff8f35', yon: [1, .25], w: 8, hale: .7 },               // alttan sagdan kor
  gece:   { ton: '#7f8cd0', a: .72, rim: '#a9bbff', yon: [-1, -.5], w: 6, hale: .35 },             // ay, soldan
  geceMum:{ ton: '#8f86b8', a: .62, rim: '#ffab4a', yon: [1, -.1], w: 7, hale: .6, rim2: '#8fa4ff', yon2: [-1, -.5], w2: 4 },
  yangin: { ton: '#ff9a5a', a: .6, rim: '#ff7a22', yon: [1, -.3], w: 9, hale: .9, rim2: '#ff7a22', yon2: [-1, -.3], w2: 7 },
  gunduz: { ton: '#fff1dc', a: .4, rim: '#fff3cf', yon: [1, -.7], w: 5, hale: 0, ic: .3 },
};
// elde tutulan isigin (kitap, mum, lamba) yuze vurmasi. YALNIZ isik2'nin fn'i icinde, figurden sonra cagirin: isik figurun disina tasmaz, koyu cizgiler koyu kalir.
// (x, y) isigin durdugu yer, r erimi (px), a gucu 0…1
function vuranIsik(x, y, r, col = '#ffb056', a = .7) {
  const L = layer('vrn'), g = L.getContext('2d'), n = ctx.canvas; g.setTransform(ctx.getTransform()); const G = g.createRadialGradient(x, y, 0, x, y, r); G.addColorStop(0, rgba(col, a)); G.addColorStop(.5, rgba(col, a * .55)); G.addColorStop(1, rgba(col, 0));
  g.fillStyle = G; g.fillRect(x - r, y - r, 2 * r, 2 * r); g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'destination-in'; g.drawImage(n, 0, 0); g.restore();
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalCompositeOperation = 'overlay'; ctx.drawImage(L, 0, 0); ctx.restore();
}
// duvara dusen yumusak golge (tehdit boyle gosterilir): fn siyah siluet olarak, hafif bulanik
function duvarGolge(fn, a = .55, px = 5, col = '#1a0b06') {
  const L = layer('sil'), g = L.getContext('2d'); g.setTransform(ctx.getTransform()); withCtx(g, fn);
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-in'; g.fillStyle = col; g.fillRect(0, 0, L.width, L.height); g.restore();
  ctx.save(); baseT(); ctx.globalAlpha *= a; ctx.filter = `blur(${px * SC}px)`; ctx.drawImage(L, 0, 0, W, H); ctx.restore();
}
// hatira ani: fn'i sepya renge cevirir, eskimis kagit kenari koyar. Ekran uzayinda cagir.
function sepya(fn, t = 0) {
  const L = layer('sep'), g = L.getContext('2d'); g.setTransform(ctx.getTransform()); withCtx(g, fn);
  ctx.save(); baseT(); ctx.fillStyle = '#e9d7ae'; ctx.fillRect(0, 0, W, H);
  ctx.beginPath(); ctx.roundRect(34, 34, W - 68, H - 68, 10); ctx.clip(); ctx.filter = 'grayscale(1) sepia(.85) saturate(1.25) contrast(1.05) brightness(1.02)'; ctx.drawImage(L, 0, 0, W, H); ctx.filter = 'none'; ctx.restore();
  ctx.save(); baseT(); ctx.strokeStyle = rgba('#3a2412', .8); ctx.lineWidth = 4; ctx.beginPath(); ctx.roundRect(34, 34, W - 68, H - 68, 10); ctx.stroke(); ctx.strokeStyle = rgba('#fff3cf', .5); ctx.lineWidth = 2; ctx.beginPath(); ctx.roundRect(46, 46, W - 92, H - 92, 6); ctx.stroke();
  for (let i = 0; i < 4; i++) { const x = 200 + hash(i + Math.floor(t * 8)) * 1520; ctx.strokeStyle = rgba('#fff6dc', .16); ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(x, 40); ctx.lineTo(x + 6, H - 40); ctx.stroke(); } ctx.restore();
}
// sinema bantlari (son bolum). k 0…1
function bant2(k, h = 84) { ctx.save(); baseT(); ctx.fillStyle = '#050304'; ctx.fillRect(0, 0, W, h * eo(k)); ctx.fillRect(0, H - h * eo(k), W, h * eo(k) + 1); ctx.restore(); }
// karart: butun kareyi siyaha indirir. k 0…1
function karart(k, col = '#050304') { if (k <= 0) return; ctx.save(); baseT(); ctx.globalAlpha = clamp(k); ctx.fillStyle = col; ctx.fillRect(0, 0, W, H); ctx.restore(); }
// buhar: (x,y)'den yukselen uc serit. h boy, a guc
function buhar(x, y, h, t, a = .5, o = {}) {
  const n = o.n ?? 3, w = o.w ?? h * .16, kl = (o.kal ?? h * .05) / 2; ctx.save();
  for (let i = 0; i < n; i++) { const f = i * 2.1 + (o.seed || 0), x0 = x + (i - (n - 1) / 2) * w, hh = h * (.78 + .22 * hash(i + 3)), Lf = [], Rt = [];
    for (let j = 0; j <= 18; j++) { const k = j / 18, px = x0 + Math.sin(k * 5 - t * 2.4 + f) * w * .42 * (.25 + k), py = y - k * hh, q = kl * (.35 + 1.5 * k) * Math.sin(Math.PI * clamp(k * .96 + .04)); Lf.push([px - q, py]); Rt.push([px + q, py]); }
    const g = ctx.createLinearGradient(0, y, 0, y - hh), c = o.col || '#fff4e2', A = a * (.8 + .2 * Math.sin(t * 1.7 + i)); g.addColorStop(0, rgba(c, 0)); g.addColorStop(.18, rgba(c, A)); g.addColorStop(.6, rgba(c, A * .7)); g.addColorStop(1, rgba(c, 0)); ctx.fillStyle = g; smooth([...Lf, ...Rt.reverse()], true, .5); ctx.fill(); }
  ctx.restore();
}
// yangin: tek tek alevler + parlama + koyu duman. x0…x1 taban y'de, h en yuksek alev. (kitin flames()'i duz tabanli, bunu kullan)
// SIRA: once glow()'lar, en son alevler. Alevin ustune sonradan gelen sicak glow, sariyi yesile kaydirir. alev() kendi parlamasini alevden once cizer.
function alev(x0, x1, y, h, t, seed = 1, o = {}) {
  if (h < 6) return; const n = Math.max(1, Math.round((x1 - x0) / (h * .24 + 26))), cols = o.cols || ['#c93414', '#f47a22', '#ffd06a'];
  if (o.duman !== false) { ctx.save(); for (let i = 0; i < 7; i++) { const k = (t * .16 + hash(seed + i)) % 1, r = h * (.25 + .5 * k); ctx.fillStyle = rgba('#1c0d12', .34 * Math.sin(Math.PI * k)); ctx.beginPath(); ctx.ellipse(lerp(x0, x1, hash(seed * 3 + i)) + Math.sin(t + i) * 20 + k * h * .4, y - h * (.6 + 1.3 * k), r, r * .8, 0, 0, TAU); ctx.fill(); } ctx.restore(); }
  glow((x0 + x1) / 2, y - h * .35, (x1 - x0) * .5 + h * .9, '#ff7a22', .42 + .05 * Math.sin(t * 9 + seed));
  for (const p of [0, 1]) for (let i = 0; i < n; i++) { const u = n > 1 ? i / (n - 1) : .5, hh = h * (p ? .5 : .95) * (.62 + .38 * hash(seed * 5 + i * 2.3 + p)) * (1 - .25 * Math.abs(u * 2 - 1)); flame(lerp(x0, x1, u) + (hash(seed + i * 7 + p) - .5) * h * .12, y + p * h * .03, hh, t + hash(i + seed) * 5, seed + i + p * 9, { cols }); }
}
// ── yazilar (egik beyaz ad + elle cizilmis kivrik ok, sag ustte kucuk koyu kunye) ──
// oklu ad: yazi (x,y)'de, ok hedefe [hx,hy] gider. k 0…1
function okluAd(ad, alt, x, y, hedef, k, o = {}) {
  if (k <= 0) return; const sz = o.size || 60; yazi(ad, x, y, clamp(k * 1.6), { size: sz, alt, rest: o.rest ?? -3, a: o.a });
  if (hedef && k > .35) { const kk = clamp((k - .35) / .65), sx = x + (o.sx ?? 0), sy = y + (o.sy ?? sz * (alt ? 1.25 : .72)), dx = hedef[0] - sx, dy = hedef[1] - sy, e = o.egri ?? .28; ctx.save(); ctx.globalAlpha *= o.a ?? 1; arrow([[sx, sy], [sx + dx * .25 - dy * e, sy + dy * .25 + dx * e], [sx + dx * .7 - dy * e, sy + dy * .7 + dx * e], hedef], kk, { w: o.w ?? 8 }); ctx.restore(); }
}
// yer/zaman kunyesi, sag ust kose. o: { size: harf boyu (hazir deger 44 px, daha kucugu telefonda okunmaz), sol: true (sol ust), y }
function kunye(s, k = 1, o = {}) {
  const sz = o.size ?? 44, q = sz / 25;
  if (k <= 0) return; ctx.save(); baseT(); ctx.globalAlpha = clamp(k * 2) * .94; ctx.font = `800 ${sz}px Slab`; ctx.letterSpacing = 3.5 * q + 'px'; const w = ctx.measureText(s).width + 44 * q, x = o.sol ? 48 : W - 48 - w, y = o.y ?? 44;
  ctx.fillStyle = 'rgba(16,9,7,.86)'; ctx.beginPath(); ctx.roundRect(x, y, w, 50 * q, 8 * q); ctx.fill(); ctx.strokeStyle = 'rgba(236,196,120,.55)'; ctx.lineWidth = 2 * q; ctx.stroke(); ctx.fillStyle = '#f3e3c0'; ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillText(s, x + 23 * q, y + 27 * q); ctx.restore();
}
// bolum karti (siyah zemin, kucuk simge, iki satir). ikon: fn(x,y) cizer
function bolumKarti(ust, ad, k, t, ikon) {
  ctx.save(); baseT(); ctx.fillStyle = '#070405'; ctx.fillRect(0, 0, W, H); glow(W / 2, H * .46, 620, '#7a3a16', .35 * k); specks(5, 26, t, 'ember', { speed: -30 }); ctx.globalAlpha = clamp(k * 1.5);
  ctx.strokeStyle = '#d9a451'; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(W / 2, 372, 62, 0, TAU); ctx.stroke(); if (ikon) ikon(W / 2, 372);
  txt(ust, W / 2, 490, { font: '800 44px Slab', fill: '#d9a451', spacing: 12 }); txt(ad, W / 2, 590, { font: '900 118px Slab', fill: '#f7ead0', spacing: 4 }); ctx.restore();
}
// kirmizi tebesir daire (hatirlat). k 0…1 cizilme
function kirmiziDaire(x, y, rx, ry, k, w = 9) { if (k <= 0) return; ctx.save(); ctx.strokeStyle = '#d5281f'; ctx.lineWidth = w; ctx.lineCap = 'round'; ctx.beginPath(); for (let i = 0; i <= 60 * clamp(k); i++) { const a = -2.2 + i / 60 * (TAU + .35), q = 1 + .012 * Math.sin(i * .35) + i * .0011; i ? ctx.lineTo(x + Math.cos(a) * rx * q, y + Math.sin(a) * ry * q) : ctx.moveTo(x + Math.cos(a) * rx * q, y + Math.sin(a) * ry * q); } ctx.stroke(); ctx.restore(); }
