// kanca.js : ilk saniyelerin araclari. Sarsinti ve isik vurusu: vurus.js. Burada goruntunun icindeki izleri var: halka, parca, toz, cakilan ad, iri goz.
// Hepsi u = vurustan beri gecen saniye ile calisir (u < 0: daha vurmadi, bir sey cizilmez). Dunya uzayinda, cam() icinde cagirin; cakAd ekran uzayindadir, cam() disinda.
// darbe halkasi + isinlar. u: vurustan beri gecen sn. yas: basiklik
function vurHalka(x, y, r, u, o = {}) {
  const D = o.d || .34; if (u < 0 || u > D) return; const k = u / D, e = eo(k), ys = o.yas ?? .5, cc = o.col || '#ffe9c0'; ctx.save(); ctx.translate(x, y); ctx.scale(1, ys); ctx.lineCap = 'round'; ctx.strokeStyle = rgba(cc, .85 * (1 - k)); ctx.lineWidth = (o.w || 22) * (1 - k) + 1; ctx.beginPath(); ctx.arc(0, 0, r * (.35 + .85 * e), 0, TAU); ctx.stroke();
  const n = o.n ?? 16; for (let i = 0; i < n; i++) { const a = (i + hash(i + x) * .7) / n * TAU, r0 = r * (.42 + .75 * e) * (.9 + .3 * hash(i + 3)), L = r * (.20 + .30 * hash(i + 7)) * (1 - k); ctx.lineWidth = (4 + 7 * hash(i + 9)) * (1 - k * .6); ctx.beginPath(); ctx.moveTo(Math.cos(a) * r0, Math.sin(a) * r0); ctx.lineTo(Math.cos(a) * (r0 + L), Math.sin(a) * (r0 + L)); ctx.stroke(); } ctx.restore();
}
// savrulan parcalar (kiymik, tas, kiremit). yc: yercekimi, acilar yukari yelpaze
function parcala(x, y, n, u, o = {}) {
  if (u < 0 || u > (o.d || .7)) return; for (let i = 0; i < n; i++) { const h = q => hash(i * 5.7 + q + (o.seed || 0)), a = -Math.PI * (.06 + .88 * h(1)), v = (o.hiz || 900) * (.45 + .8 * h(2)), px = x + (h(6) - .5) * (o.yay || 0) + Math.cos(a) * (v * u + 24) * (o.en || 1), py = y + Math.sin(a) * (v * u + 18) + (o.yc || 2400) * u * u, s = (o.boy || 22) * (.5 + .9 * h(3));
    ctx.save(); ctx.translate(px, py); ctx.rotate(h(4) * 6 + u * (h(5) - .5) * 26); const uz = o.uzun || 1; ink(P_poly([[-s * uz, -s * .35], [s * uz * .7, -s * .5], [s * uz, s * .2], [-s * uz * .5, s * .5]]), (o.cols || ['#8a5632', '#c08850', '#5e3a22'])[i % 3], { lw: 3.2 }); ctx.restore(); }
}
// tek parca toz bulutu (kabarciklar birlesik, dis cizgili). k 0…1
function bulut(x, y, r, k, o = {}) {
  if (k <= 0 || k >= 1) return; const n = o.n || 11, e = eo(k), col = o.col || '#d9bd94', L = layer('bul'), g = L.getContext('2d'); g.setTransform(ctx.getTransform());
  withCtx(g, () => { const B = Array.from({ length: n }, (_, i) => { const d = i / (n - 1) * 2 - 1, ara = 2 * r * (.30 + .62 * e) / (n - 1), rr = Math.max(ara * .74, r * (.13 + .10 * hash(i * 3 + x)) * (.55 + .75 * e) * (1 - .30 * k)) * (1 - .30 * d * d) * (.92 + .16 * hash(i + 5)); return [x + d * r * (.30 + .62 * e), y - rr * .45 - (1 - d * d) * r * .10 * e - (i % 2) * r * .07 * e, rr]; });
    for (const [c, dx, dy, dr] of [[OL, 0, 0, 3.6 * LWK], [mixc(col, '#3a2030', .34), 0, 0, 0], [col, .10, -.16, -.16]]) for (const [a, b, q] of B) { ctx.fillStyle = c; ctx.beginPath(); ctx.arc(a + dx * q, b + dy * q, Math.max(.5, q + (dr > 0 ? dr : dr * q)), 0, TAU); ctx.fill(); } });
  ctx.save(); baseT(); ctx.globalAlpha = (o.a ?? .92) * Math.min(1, (1 - k) * 2.4); ctx.drawImage(L, 0, 0, W, H); ctx.restore();
}
// ad cakilmasi: u = vurusa gore sn (−.10'da uzaktan gelmeye baslar, 0'da oturur, yaylanir). alt: .30 sn sonra belirir. Ekran uzayi, (x,y) = adin ortasi.
// ad iki satir da olabilir: ['EVLİYA', 'ÇELEBİ']. Sigmazsa kendiliginden kuculur; siniri siz verin: o.en (px). o: { size 190, rest −3.5 (derece), spacing, halka, en }
function cakAd(ad, alt, x, y, u, o = {}) {
  const G = .10; if (u < -G) return; const S = Array.isArray(ad) ? ad : [ad], n = S.length; let sz = o.size || 190; const k = clamp((u + G) / G), s = u < 0 ? lerp(2.7, 1.12, k * k) : 1 + .12 * Math.exp(-u * 13) * Math.cos(u * 52), a = u < 0 ? .25 + .6 * k : 1;
  ctx.save(); baseT(); ctx.font = `900 ${sz}px Slab`; if (o.spacing) ctx.letterSpacing = o.spacing + 'px'; const en = Math.max(...S.map(q => ctx.measureText(q).width)) + sz * .17, sinir = o.en || 2 * Math.min(x, W - x) - 30; ctx.letterSpacing = '0px'; if (en > sinir) sz *= sinir / en;
  const satirlar = c => S.forEach((q, i) => txt(q, 0, (i - (n - 1) / 2) * sz * .98, c));
  if (u >= 0) vurHalka(x, y, sz * (o.halka || 3.1), u, { yas: .42, w: 26, n: 20, d: .30 }); ctx.translate(x, y); ctx.rotate(((o.rest ?? -3.5) + (u < 0 ? -5 * (1 - k) : 1.6 * Math.exp(-u * 12) * Math.sin(u * 60))) * D2R); ctx.scale(s, s); ctx.globalAlpha = a;
  if (u < 0) for (let i = 2; i > 0; i--) { ctx.save(); ctx.globalAlpha = a * .22; ctx.scale(1 + i * .16, 1 + i * .16); satirlar({ font: `900 ${sz}px Slab`, fill: '#ffe2a8', spacing: o.spacing }); ctx.restore(); }
  satirlar({ font: `900 ${sz}px Slab`, fill: '#ffeecb', stroke: OL, sw: sz * .17, shadow: 'rgba(12,5,3,.75)', sdy: sz * .085, spacing: o.spacing });
  if (alt && u > .28) { ctx.globalAlpha = clamp((u - .28) / .10); const q = o.altBoy || sz * .29; txt(alt, 0, (n - 1) / 2 * sz * .98 + sz * .51 + q, { font: `800 ${q}px Round`, fill: '#ffffff', stroke: OL, sw: q * .085 / .29 }); } ctx.restore();
}
// iri, korkmus gozler: portre()'nin saskin:true gozu yakin cekimde kucuk kalir. basOn icinde cagirin: portre({…, basOn: () => iriGoz(k, [dx, dy], { goz: '#4a2c18', fx })})
// k 0…1 acilma, bak [dx,dy] −1…1, o.fx portreye verilen fx ile ayni, o.ic(x, y, r): goz bebeginin icine cizim (yansima)
function iriGoz(k, bak = [0, 0], o = {}) {
  if (k <= 0) return; const fx = o.fx || 0;
  for (const [cx, w] of [[-24 + fx * 13, 42], [86 + fx * 10, 31]]) {
    const h = lerp(15, 27, k), al = P_smooth([[-w, 3], [-w * .62, -h * .78], [w * .1, -h], [w * .78, -h * .66], [w, 1], [w * .6, h * .72], [-w * .1, h * .86], [-w * .7, h * .6]], .5), ix = bak[0] * w * .46, iy = bak[1] * h * .4, r = o.r || 12;
    ctx.save(); ctx.translate(cx, -237);
    ink(al, '#fbf4e8', { lw: 3.4, shade: () => { ctx.fillStyle = o.goz || '#4a2c18'; ctx.beginPath(); ctx.arc(ix, iy, r, 0, TAU); ctx.fill(); ctx.fillStyle = '#0e0705'; ctx.beginPath(); ctx.arc(ix, iy, r * .55, 0, TAU); ctx.fill(); if (o.ic) o.ic(ix, iy, r); else { ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(ix + r * .36, iy - r * .36, r * .28, 0, TAU); ctx.fill(); } ctx.fillStyle = 'rgba(60,24,12,.22)'; ctx.fillRect(-w - 4, -h - 4, 2 * w + 8, 8); } });
    ctx.strokeStyle = OL; ctx.lineCap = 'round'; ctx.lineWidth = 5.6 * LWK; ctx.beginPath(); ctx.moveTo(-w - 1, 2); ctx.quadraticCurveTo(-w * .7, -h * 1.02, w * .1, -h - 1); ctx.quadraticCurveTo(w * .8, -h * .9, w + 1, 0); ctx.stroke(); ctx.restore();
  }
}
