// a5_son.js : c42–c53, Yusuf, isabet etmeyen ok, son ve soru. Tek oda: gece taht cadiri (taht solda, ahsap direk sagda, Yusuf diregin onunde).
// Isik c42'den c50'ye koyulasip kizarir (a5_isik k 0…1), c51 sicak ani, c52 sonen ates, c53 sicak yakin plan.

// ═══ ORTAK PARCALAR ═══
// acik egri noktalarini sik ornekler (Catmull-Rom)
function a5_egri(P, adim = 10) {
  const R = [], n = P.length, g = i => P[clamp(i, 0, n - 1)];
  for (let i = 0; i < n - 1; i++) { const a = g(i - 1), b = g(i), c = g(i + 1), d = g(i + 2), m = Math.max(2, Math.ceil(Math.hypot(c[0] - b[0], c[1] - b[1]) / adim));
    for (let j = 0; j < m; j++) { const u = j / m, q = k => .5 * (2 * b[k] + (c[k] - a[k]) * u + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * u * u + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * u * u * u); R.push([q(0), q(1)]); } }
  R.push(P[n - 1]); return R;
}
// burgulu ip: P acik cizgi, w kalinlik
function a5_ip(P, w, o = {}) {
  const R = a5_egri(P, Math.max(3, w * .3)), ciz = (col, ww, dx = 0, dy = 0) => { ctx.save(); ctx.translate(dx, dy); poly(R, false); ctx.lineJoin = 'round'; ctx.lineCap = o.uc || 'round'; ctx.strokeStyle = col; ctx.lineWidth = ww; ctx.stroke(); ctx.restore(); };
  const b = o.col || '#cda869', s = o.sh || '#97713c', kl = LW * LWK;
  ciz(OL, w + kl * 1.8); ciz(s, w); ciz(b, w * .62, w * .10, -w * .15);
  let L = 0; ctx.lineCap = 'round'; ctx.strokeStyle = rgba(OL, .5); ctx.lineWidth = Math.max(1.4 * LWK, w * .085);
  for (let i = 1; i < R.length; i++) { const dx = R[i][0] - R[i - 1][0], dy = R[i][1] - R[i - 1][1], d = Math.hypot(dx, dy); L += d; if (L > w * .62 && d > 0) { L = 0; const tx = dx / d, ty = dy / d, x = R[i][0], y = R[i][1], h = w * .44;
    ctx.beginPath(); ctx.moveTo(x + ty * h - tx * h * .55, y - tx * h - ty * h * .55); ctx.quadraticCurveTo(x, y, x - ty * h + tx * h * .55, y + tx * h + ty * h * .55); ctx.stroke(); } }
  if (o.sacak) { const e = R[R.length - 1], q = R[Math.max(0, R.length - 4)], a = Math.atan2(e[1] - q[1], e[0] - q[0]); for (let i = -2; i <= 2; i++) line([e, [e[0] + Math.cos(a + i * .28) * w * 1.1, e[1] + Math.sin(a + i * .28) * w * 1.1]], w * .16 / LWK, i % 2 ? s : b, false); }
}
// cadir diregi: x orta, w en, yT…yB
function a5_direk(x, w, yT, yB, o = {}) {
  const p = P_rr(x - w / 2, yT, w, yB - yT, 6); cel(p, '#8f5e38', '#5d3820', w * .34, 0, { shade: () => {
    for (let i = 0; i < 5; i++) { const xx = x - w * .42 + i * w * .21; const P = []; for (let y = yT; y <= yB + 60; y += 60) P.push([xx + Math.sin(y * .011 + i * 2.1) * w * .05, y]); line(P, 2.4, rgba(OL, .34)); }
    for (let i = 0; i < 4; i++) { const yy = lerp(yT, yB, hash(i * 3 + 1)), xx = x + (hash(i + 8) - .5) * w * .5; ctx.strokeStyle = rgba(OL, .4); ctx.lineWidth = 2.4 * LWK; ctx.beginPath(); ctx.ellipse(xx, yy, w * .07, w * .13, 0, 0, TAU); ctx.stroke(); }
  } });
  (o.bant || []).forEach((b, i) => { const h = w * .44; ctx.save(); ctx.beginPath(); ctx.rect(x - w / 2, b - 4, w, h + 8); ctx.clip(); ctx.save(); ctx.translate(x - w * .66, 0); bordur(0, w * 1.6, b, h, i ? { col: PAL.turkuazSh, ic: PAL.kizil } : {}); ctx.restore(); ctx.fillStyle = 'rgba(20,8,4,.32)'; ctx.fillRect(x - w / 2, b, w * .30, h); ctx.restore(); line([[x - w / 2, b], [x - w / 2, b + h]], LW, OL, false); line([[x + w / 2, b], [x + w / 2, b + h]], LW, OL, false);
    if (!i) { for (let j = 0; j < 4; j++) { const yy = b + h + w * (.10 + j * .115); a5_ip([[x - w * .53, yy - w * .015], [x, yy + w * .03], [x + w * .53, yy - w * .015]], w * .125); }
      const px = x + w * .24, py = b + h + w * .56, sw = Math.sin((o.t || 0) * 1.6 + x) * w * .02; line([[px, py - w * .06], [px + sw * .4, py + w * .16]], 5 * w / 100, PAL.altin, false); cel(P_poly([[px + sw * .4 - w * .06, py + w * .22], [px + sw * .4 + w * .06, py + w * .22], [px + sw + w * .10, py + w * .62], [px + sw + w * .04, py + w * .58], [px + sw, py + w * .64], [px + sw - w * .05, py + w * .58], [px + sw - w * .10, py + w * .62]]), PAL.kizil, PAL.kizilSh, w * .05, 0, { lw: 3.4 }); cel(P_ell(px + sw * .4, py + w * .19, w * .065, w * .05), PAL.altin, PAL.altinSh, 3, 0, { lw: 3 }); } });
  if (o.kaide !== false) cel(P_smooth([[x - w * .85, yB + w * .2], [x - w * .72, yB - w * .22], [x + w * .72, yB - w * .22], [x + w * .85, yB + w * .2]], .25), '#8a7d70', '#5f544a', w * .3, 0);
}
// kirmizi hali, dort koseden (perspektif): K = [solUst, sagUst, sagAlt, solAlt]
function a5_hali(K, o = {}) {
  const us = o.us ?? 1.35, v2 = v => Math.pow(v, us), at = (u, v) => { const q = v2(v); return [lerp(lerp(K[0][0], K[1][0], u), lerp(K[3][0], K[2][0], u), q), lerp(lerp(K[0][1], K[1][1], u), lerp(K[3][1], K[2][1], u), q)]; };
  ctx.fillStyle = 'rgba(0,0,0,.22)'; poly(K.map(p => [p[0] + 8, p[1] + 12])); ctx.fill();
  const q = (m, n, col) => { ctx.fillStyle = col; const P = []; for (const [a, b] of [[m, n], [1 - m, n], [1 - m, 1 - n], [m, 1 - n]]) P.push(at(a, b)); poly(P); ctx.fill(); };
  const nx = o.nx || 7, ny = o.ny || 2;
  ink(P_poly(K), PAL.kizil, { shade: () => { q(.028, .085, PAL.altin); q(.038, .115, '#7c1d18'); q(.075, .23, PAL.altin); q(.081, .25, '#a02a22');
    // kenar bandi: kucuk elmaslar
    for (let i = 0; i < nx * 4; i++) for (const v of [.17, .83]) { const [cx, cy] = at(.075 + (i + .5) / (nx * 4) * .85, v), w = Math.abs(at(.5 + .010, v)[0] - at(.5, v)[0]), h = Math.abs(at(.5, v + .03)[1] - at(.5, v)[1]); ctx.fillStyle = i % 2 ? '#f1dfb6' : PAL.turkuaz; poly([[cx - w, cy], [cx, cy - h], [cx + w, cy], [cx, cy + h]]); ctx.fill(); }
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const u = .13 + (i + .5) / nx * .74, v = .27 + (j + .5) / ny * .46, [cx, cy] = at(u, v), rx = Math.abs(at(u + .037 * 7 / nx, v)[0] - cx), ry = Math.abs(at(u, v + .15 / ny)[1] - cy); ctx.save(); ctx.translate(cx, cy); ctx.scale(rx, ry);
      const S = R => { const P = []; for (let k = 0; k < 16; k++) { const r = k % 2 ? R * .72 : R, a = k / 16 * TAU; P.push([Math.cos(a) * r, Math.sin(a) * r]); } poly(P); }; ctx.fillStyle = (i + j) % 2 ? PAL.altin : PAL.turkuaz; S(1); ctx.fill(); ctx.fillStyle = '#7c1d18'; S(.62); ctx.fill(); ctx.fillStyle = (i + j) % 2 ? PAL.turkuaz : PAL.altin; S(.34); ctx.fill(); ctx.restore(); }
  } });
  for (let i = 0; i <= 26; i++) for (const s of [0, 1]) { const a = at(s, i / 26), l = (o.pus || 15) * (.6 + .8 * v2(i / 26)); line([a, [a[0] + (s ? 1 : -1) * l, a[1] + l * .16]], 2.6, '#e9dcc0', false); }
}
// zincirli kandil
function a5_kandil(x, yT, y, s, t, k = 1) {
  const sl = Math.sin(t * .9 + x) * .02; ctx.save(); ctx.translate(x, yT); ctx.rotate(sl); ctx.translate(0, y - yT); olcek(s, () => {
    const yy = (yT - y) / s; for (const sg of [-1, 1]) line([[sg * 52, -8], [0, -120], [0, yy]], 4, '#3a2417', false); ink(P_ell(0, -120, 9, 9), PAL.altin, { lw: 3 });
    flame(0, -14, 62 * k, t, x * .01); cel(P_smooth([[-62, -14], [62, -14], [40, 30], [0, 44], [-40, 30]], .4), PAL.altin, PAL.altinSh, 14, 0); cel(P_rr(-66, -22, 132, 14, 6), PAL.altinHi, PAL.altin, 14, 0, { lw: 3.4 }); ink(P_ell(0, 50, 8, 10), PAL.kizil, { lw: 3 });
  }); ctx.restore(); glow(x, y - 30 * s, 260 * s, PAL.fire2, .30 * k + .03 * Math.sin(t * 6 + x));
}
// duvarda yuvarlak kalkan
function a5_kalkan(x, y, r, c1 = PAL.turkuazSh, c2 = '#114b47') { cel(P_ell(x, y, r, r), c1, c2, r * .22, -r * .1); cel(P_ell(x, y, r * .74, r * .74), PAL.kizilSh, '#5b1510', r * .18, -r * .08, { lw: 3.4 }); for (let i = 0; i < 12; i++) { const a = i / 12 * TAU; ink(P_ell(x + Math.cos(a) * r * .87, y + Math.sin(a) * r * .87, r * .045, r * .045), PAL.altin, { lw: 2 }); } cel(P_ell(x, y, r * .26, r * .26), PAL.altin, PAL.altinSh, r * .08, -r * .04); }
// dikine duran yay (x,y) kabza ortasi, s, egim
function a5_yay(x, y, s, a) { ctx.save(); ctx.translate(x, y); ctx.rotate(a); olcek(s, () => { const kol = [[18, -206], [-8, -196], [-30, -150], [4, -104], [12, -40], [4, 0], [12, 40], [4, 104], [-30, 150], [-8, 196], [18, 206]].map(p => [-p[0], p[1]]);
  line([[12, -192], [12, 192]], 4, '#e6dcc4', false); smooth(kol, false, .8); ctx.lineCap = 'round'; ctx.strokeStyle = OL; ctx.lineWidth = 17 + LW * 2 * LWK; ctx.stroke(); ctx.strokeStyle = PAL.ahsap; ctx.lineWidth = 17; ctx.stroke(); ctx.save(); ctx.translate(3, -2); smooth(kol, false, .8); ctx.strokeStyle = PAL.ahsapHi; ctx.lineWidth = 6; ctx.stroke(); ctx.restore();
  cel(P_rr(-17, -26, 24, 52, 7), PAL.deri, PAL.deriSh, 6, 0, { lw: 3.4 }); for (const yy of [-104, 104]) line([[-15, yy - 5], [9, yy + 5]], 9, PAL.turkuaz, false); }); ctx.restore(); }
// taht arkasi isleme ortu
function a5_ortu(x, y, w, h, t) { const P = [[x - w / 2, y], [x + w / 2, y]], n = 8; for (let i = 0; i <= n; i++) P.push([x + w / 2 - i / n * w, y + h + (i % 2 ? 0 : 26) + Math.sin(t * .8 + i) * 2]); cel(P_poly(P), '#7d211b', '#5a1511', 22, 0, { shade: () => { ctx.strokeStyle = PAL.altinSh; ctx.lineWidth = 7; ctx.strokeRect(x - w / 2 + 22, y + 20, w - 44, h - 46); yayOk(x, y + h * .42, w * .2, PAL.altin); } }); cel(P_rr(x - w / 2 - 20, y - 14, w + 40, 20, 8), PAL.ahsap, PAL.ahsapSh, 0, -6); }

// ── oda ── dunya olculeri: taht 400, kapi 1050, direk 1610, zemin 800
function a5_oda(c, t, o = {}) {
  const f = o.ates ?? 1;
  cadirIci(c, t, { isik: 'gece', saat: 'gece', aciklik: [930, 350, 240, 450], hali: null });
  para(c, .75, () => { a5_ortu(400, 118, 430, 520, t); if (o.kalkan !== false) a5_kalkan(760, 290, 74); a5_kalkan(1345, 300, 74, PAL.hardalSh, '#6b4715'); });
  a5_hali([[330, 836], [1700, 836], [1840, 1052], [190, 1052]], { nx: 8, ny: 1 });
  if (o.direk !== false) a5_direk(1610, 84, -500, 872, { bant: [130, 640], t });
  if (o.taht !== false) { golge(400, 890, 260, .35); taht(400, 884, .82); }
  if (o.mangal !== false) { mangal(790, 912, .86, t, 1); mangal(1822, 926, .95, t, 4); }
  if (o.kandil !== false) { a5_kandil(1210, -200, 176, .8, t, f); a5_kandil(640, -200, 120, .7, t, f); }
}
// isik: k 0…1 koyuluk/kizillik. (x,y) ana isik yeri, r yaricapi. cam icinde cagrilir
function a5_isik(k, x, y, r, t, o = {}) {
  const fl = 1 + .035 * Math.sin(t * 7.3) + .025 * Math.sin(t * 11.1 + 1);
  ctx.save(); ctx.globalCompositeOperation = 'multiply'; const g = ctx.createRadialGradient(x, y, 0, x, y, r * fl), a = mixc('#ffffff', o.ic || '#ffb58a', k * .8), b = mixc('#ffffff', o.orta || '#a34a3a', k), d = mixc('#ffffff', o.dis || '#3a1418', k);
  g.addColorStop(0, a); g.addColorStop(.42, b); g.addColorStop(1, d); ctx.fillStyle = g; ctx.fillRect(-3000, -3000, 8000, 8000); ctx.restore();
}
// elde dik duran esya: govde uzayinda dikey cizer (0,0 = avuc)
const a5_dik = (sg, k, fn) => () => { ctx.save(); ctx.rotate(sg * (k.ab + k.bend)); fn(); ctx.restore(); };
function a5_tut(sg, x, y, fn, o = {}) { const k = kolHedef(sg, x, y, o); return { ...k, el: o.el || 'yumruk', esya: fn ? a5_dik(sg, k, fn) : undefined }; }
const a5_mizrak = (alt, ust, eg = 0) => () => { ctx.save(); ctx.rotate(eg); cel(P_rr(-9, -ust, 18, ust + alt, 6), PAL.ahsap, PAL.ahsapSh, 6, 0); cel(P_poly([[-19, -ust], [0, -ust - 92], [19, -ust], [0, -ust + 14]]), PAL.celikHi, PAL.celikSh, 7, 0); line([[-11, -ust + 22], [11, -ust + 22]], 7, PAL.kizil, false); ctx.restore(); };
// adimlama: n adimda t0→t1 yurur, sonunda tam durusa oturur
function a5_adim(lt, t0, t1, n) { const u = clamp((lt - t0) / (t1 - t0)), yr = n * Math.PI * (1 - Math.pow(1 - u, 1.6)); return { yr, k: 1 - Math.pow(1 - u, 1.6), dy: 14 * Math.abs(Math.cos(yr)) * ss(.72, 1, u) }; }

// Yusuf: bag 1 = bagli (bilek + kol ipleri), 0 = cozuk
function a5_yusuf(o) {
  const hx = o.hx ?? 0, hy = o.hy ?? 548, b = o.bag ?? 1, KL = o.kolSol || kolHedef(-1, hx - 30, hy, { G: 1.05 }), KR = o.kolSag || kolHedef(1, hx + 30, hy, { G: 1.05 });
  kisi({ kas: 1, ...o, kim: 'yusuf', kolSol: KL, kolSag: KR, on: g => {
    if (b) { const n = Math.sin((o.t || 0) * 2.1) * 1.5; a5_sarim(g, .42, 21, n); a5_sarim(g, .68, 21, n); a5_sarim(g, .92, 21, n);
      const A = g.AL.B, B = g.AR.B, dx = B[0] - A[0], dy = B[1] - A[1], L = Math.hypot(dx, dy) || 1, ux = dx / L, uy = dy / L, d = [(g.AL.d2[0] + g.AR.d2[0]) / 2, (g.AL.d2[1] + g.AR.d2[1]) / 2], e = 21; for (const k of [-33, -18, -3, 11]) a5_ip([[A[0] - ux * (e - k * .05) + d[0] * k, A[1] - uy * e + d[1] * k - 5], [(A[0] + B[0]) / 2 + d[0] * k, (A[1] + B[1]) / 2 + d[1] * k + 5], [B[0] + ux * (e - k * .05) + d[0] * k, B[1] + uy * e + d[1] * k - 5]], 16);
      const m = [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2 - 10]; a5_ip([[m[0] - 4, m[1] + 4], [m[0] - 22, m[1] + 40], [m[0] - 16, m[1] + 78]], 12, { sacak: true }); a5_ip([[m[0] - 13, m[1] - 6], [m[0] + 13, m[1] + 8]], 20); a5_ip([[m[0] + 12, m[1] - 8], [m[0] - 10, m[1] + 9]], 18); }
    if (o.on2) o.on2(g);
  } });
}
const a5_asker = o => kisi({ kim: 'asker', ...o });

// buyuk ayrintili ok. (0,0) = uc noktasi, −x'e dogru uzar. L boy, k kalinlik, titre(u) yanal sapma (u 0 uc … 1 kuyruk)
function a5_ok(L, k, o = {}) {
  const f = o.titre || (() => 0), n = 24, pt = u => [-u * L, f(u)], U = [], D = [], h = 5.2 * k, u0 = 26 * k / L; for (let i = 0; i <= n; i++) { const p = pt(lerp(u0, 1, i / n)); U.push([p[0], p[1] - h]); D.push([p[0], p[1] + h]); }
  cel(P_poly([...U, ...D.reverse()]), PAL.ahsapHi, PAL.ahsapSh, 0, -h * .7, { lw: 3.6 });
  { const P = []; for (let i = 0; i <= n; i++) { const p = pt(lerp(u0, .98, i / n)); P.push([p[0], p[1] - h * .35]); } line(P, 1.8, rgba('#ffe2b0', .55)); }
  // sirim sargilar
  for (const [a, b, col] of [[u0 + 6 * k / L, u0 + 30 * k / L, PAL.kizil], [1 - 122 * k / L, 1 - 104 * k / L, PAL.kizil], [1 - 20 * k / L, 1 - 8 * k / L, PAL.altin]]) { const p = pt(a), q = pt(b); cel(P_seg(p, q, h * 2.5, h * 2.5, 2), col, mixc(col, '#000000', .35), 0, -h * .5, { lw: 3 }); }
  // tuyler
  const a = pt(1 - 104 * k / L), b = pt(1 - 16 * k / L), eg = Math.atan2(b[1] - a[1], b[0] - a[0]) + Math.PI; ctx.save(); ctx.translate(b[0], b[1]); ctx.rotate(eg); const T = 88 * k, wv = Math.sin((o.t || 0) * 38) * k * (o.tuyT ?? .8);
  for (const sg of [-1, 1]) { const P = P_smooth([[T, sg * h * .8], [T * .72, sg * (h + 15 * k)], [T * .2, sg * (h + 24 * k) + wv], [-13 * k, sg * (h + 23 * k) + wv], [2, sg * h * .8]], .32); cel(P, PAL.turkuaz, PAL.turkuazSh, 0, sg > 0 ? -9 * k : 5 * k, { lw: 3.8, shade: () => { for (let i = 0; i < 7; i++) line([[T * (.86 - i * .13), sg * h], [T * (.70 - i * .13), sg * (h + 24 * k)]], 2.2, rgba(OL, .38), false); } }); }
  cel(P_ell(T * .42, 0, T * .52, h * .66), PAL.turkuazHi, PAL.turkuaz, 0, -h * .4, { lw: 3 }); ctx.restore();
  // temren
  if (o.uc !== false) { cel(P_poly([[0, 0], [-34 * k, -15 * k], [-46 * k, -13 * k], [-38 * k, -4 * k], [-38 * k, 4 * k], [-46 * k, 13 * k], [-34 * k, 15 * k]]), PAL.celikHi, PAL.celikSh, 0, -9 * k, { lw: 4 }); line([[-4 * k, 0], [-36 * k, 0]], 2.4, rgba(OL, .55), false); }
}
// yerdeki migfer. (x,y) kenar cemberinin ortasi, phi: tepeye giden yon, e: agiz elipsi basikligi, yv: kendi ekseninde donme
function a5_migfer(x, y, s, phi, e, yv) {
  const hk = Math.sqrt(Math.max(.05, 1 - e * e)), H = 186 * hk + 10; ctx.save(); ctx.translate(x, y); ctx.rotate(phi + Math.PI / 2); olcek(s, () => {
    const R = 78, rot = -(phi + Math.PI / 2), is = rot2([24, -15], [0, 0], rot), yay = (r, dy, a0, a1, n = 18) => { const P = []; for (let i = 0; i <= n; i++) { const a = lerp(a0, a1, i / n); P.push([Math.cos(a) * r, dy - Math.sin(a) * r * e]); } return P; };
    const ek = [[.40 * Math.PI, 1], [-.40 * Math.PI, 1], [0, 2]].map(([d, tip]) => ({ th: Math.PI / 2 + yv + d, tip }));
    const cizEk = q => { const S = Math.sin(q.th), cx = Math.cos(q.th) * R, y0 = -S * R * e, f = .25 + .75 * Math.abs(S), ww = (q.tip === 1 ? 26 : 11) * f, h = (q.tip === 1 ? 80 : 60) * hk;
      if (q.tip === 1) { cel(P_smooth([[cx - ww * .85, y0 - 4], [cx + ww * .85, y0 - 4], [cx + ww * .78, y0 + h * .55], [cx + ww * .1, y0 + h], [cx - ww * .72, y0 + h * .6]], .3), PAL.celik, PAL.celikSh, is[0] * .4, is[1] * .4); ink(P_ell(cx, y0 + 12, 4.5 * f, 4.5), PAL.altin, { lw: 2.2 }); }
      else cel(P_smooth([[cx - ww, y0 - 4], [cx + ww, y0 - 4], [cx + ww * .8, y0 + h * .78], [cx, y0 + h], [cx - ww * .8, y0 + h * .78]], .3), PAL.altin, PAL.altinSh, is[0] * .3, is[1] * .3); };
    ek.filter(q => Math.sin(q.th) < 0).forEach(cizEk);
    const K = [[R + 1, 2], [69, -46 * hk], [41, -100 * hk], [12, -148 * hk], [4, -H + 8], [-4, -H + 8], [-12, -148 * hk], [-41, -100 * hk], [-69, -46 * hk], [-R - 1, 2]], kon = () => { ctx.beginPath(); ctx.moveTo(...K[0]); ctx.bezierCurveTo(74, -30 * hk, 60, -66 * hk, 41, -100 * hk); ctx.bezierCurveTo(27, -124 * hk, 14, -140 * hk, 5, -H + 6); ctx.lineTo(-5, -H + 6); ctx.bezierCurveTo(-14, -140 * hk, -27, -124 * hk, -41, -100 * hk); ctx.bezierCurveTo(-60, -66 * hk, -74, -30 * hk, -R - 1, 2); ctx.closePath(); };
    cel(kon, PAL.celik, PAL.celikSh, is[0], is[1], { shade: () => { for (let i = 0; i < 8; i++) { const th = i / 8 * TAU + yv, S = Math.sin(th); if (S > .05) line([[Math.cos(th) * R, -S * R * e], [Math.cos(th) * R * .56, -S * R * e * .55 - 90 * hk], [0, -H + 10]], 2.6, rgba(OL, .4)); } ctx.save(); ctx.translate(is[0] * .7, is[1] * .7); ctx.fillStyle = PAL.celikHi; smooth([[26, -36], [18, -80 * hk], [5, -134 * hk], [7, -84 * hk], [11, -36]], true, .4); ctx.fill(); ctx.restore(); } });
    ink(P_ell(0, 0, R, Math.max(2, R * e)), '#1a0e0a', { shade: () => { ctx.fillStyle = '#4a2c1c'; ctx.beginPath(); ctx.ellipse(0, -R * e * .16, R * .92, R * e * .92, 0, 0, TAU); ctx.fill(); ctx.fillStyle = '#2a1710'; ctx.beginPath(); ctx.ellipse(0, -R * e * .10, R * .80, R * e * .78, 0, 0, TAU); ctx.fill(); ctx.fillStyle = '#120907'; ctx.beginPath(); ctx.ellipse(0, -R * e * .02, R * .64, R * e * .60, 0, 0, TAU); ctx.fill(); } });
    const bn = [...yay(R + 3, 0, 0, Math.PI), ...yay(R + 1, -29 * hk, Math.PI, 0)]; cel(P_poly(bn), PAL.altin, PAL.altinSh, is[0] * .4, is[1] * .4);
    for (let i = 0; i < 16; i++) { const th = i / 16 * TAU + yv, S = Math.sin(th); if (S > .08) ink(P_ell(Math.cos(th) * R, -S * R * e - 14 * hk, 5.5 * (.3 + .7 * S), 5.8), i % 4 === 0 ? PAL.turkuaz : PAL.kizil, { lw: 2.2 }); }
    ek.filter(q => Math.sin(q.th) >= 0).forEach(cizEk);
    cel(P_rr(-9, -H - 2, 18, 13, 4), PAL.altin, PAL.altinSh, 4, 0, { lw: 3 }); ink(P_ell(0, -H - 6, 9, 9), PAL.altin, { lw: 3 });
  }); ctx.restore();
  const r = rot2([0, -(H + 12) * s], [0, 0], phi + Math.PI / 2); return [x + r[0], y + r[1]];
}
// turkuaz sorguc: tepeden P noktalari boyunca (genisleyip sivrilen kumas/tuy)
function a5_sorguc(P, w, yay = 1) { const R = a5_egri(P, 9), n = R.length, tut = (q, b, uz, col, sh) => { const U = [], D = [], m = Math.max(6, Math.round(n * uz)); for (let i = 0; i < m; i++) { const a = R[Math.max(0, i - 1)], c = R[Math.min(n - 1, i + 1)], d = Math.hypot(c[0] - a[0], c[1] - a[1]) || 1, u = i / (m - 1), nx = -(c[1] - a[1]) / d, ny = (c[0] - a[0]) / d, of = q * w * (.10 + .46 * Math.sin(Math.min(1, u * 1.15) * Math.PI * .5)) * (1 + .25 * yay * u * u), h = b * w * (.30 + .70 * Math.sin(Math.PI * Math.min(1, .10 + u * .55))) * Math.pow(1 - Math.pow(u, 2.6), .8); U.push([R[i][0] + nx * (of + h), R[i][1] + ny * (of + h)]); D.push([R[i][0] + nx * (of - h), R[i][1] + ny * (of - h)]); } cel(P_poly([...U, ...D.reverse()]), col, sh, 4, -w * .10, { lw: 3.6 }); };
  for (const [q, b, uz, l] of [[-.72, .30, .84, 0], [.74, .30, .88, 0], [-.36, .32, .96, 1], [.40, .31, .93, 0], [.02, .30, 1, 1]]) tut(q, b, uz, l ? '#35b0a6' : PAL.turkuaz, PAL.turkuazSh);
  for (const q of [-.45, -.15, .2, .5]) { const L = []; for (let i = 2; i < n * .62; i += 2) { const u = i / (n - 1); L.push([R[i][0], R[i][1] + q * w * (.2 + .5 * Math.sin(u * Math.PI * .6))]); } if (L.length > 2) line(L, 2.2, rgba(OL, .32)); }
  const a = R[0], b = R[Math.min(n - 1, 3)], an = Math.atan2(b[1] - a[1], b[0] - a[0]); ctx.save(); ctx.translate(...a); ctx.rotate(an); cel(P_rr(0, -w * .19, w * .24, w * .38, 6), PAL.altin, PAL.altinSh, 0, -6, { lw: 3.4 }); ctx.restore(); }
// kagit etiket (sadaktaki ile ayni dil). (0,0) = delik; k giris, ciz 0…1 ustunu cizme, alt yazi
function a5_kagit(ad, w, h, k, ciz, alt, altK, fs = 56) { if (k <= 0) return; ctx.save(); ctx.globalAlpha *= clamp(k * 5); olcek(lerp(.6, 1, eback(k)), () => { ctx.fillStyle = 'rgba(0,0,0,.3)'; ctx.beginPath(); ctx.roundRect(-34, -h / 2 + 14, w, h, 18); ctx.fill(); cel(P_rr(-42, -h / 2, w, h, 18), PAL.paper, PAL.paperSh, 0, -12); ink(P_ell(-12, 0, 11, 11), '#7a4a2c', { lw: 3.4 });
  const cx = w / 2 - 28; txt(ad, cx, alt ? -h * .2 : 2, { font: `900 ${fs}px Round`, fill: OL }); if (ciz > 0) { const tw = w - 130, a = cx - tw / 2, y = -h * .2; const P = []; for (let i = 0; i <= 14; i++) P.push([a + tw * clamp(ciz) * i / 14, y + Math.sin(i * .9) * 3 + 6 - i * .7]); taper(P, 17, PAL.red, [.08, .2]); }
  if (alt && altK > 0) { const q = lerp(1.5, 1, eo(altK)); ctx.save(); ctx.globalAlpha *= clamp(altK * 3); ctx.translate(cx, h * .22); ctx.scale(q, q); txt(alt, 0, 0, { font: `900 ${fs * 1.12}px Round`, fill: PAL.red }); ctx.restore(); } }); ctx.restore(); }

// ═══ CEKIMLER ═══
// c42 : genis plan, iki muhafiz bagli adami getirir; Alparslan tahtta
function c42(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 1015, y: 556, s: 1.0 }, { x: 965, y: 545, s: 1.07 }), A = a5_adim(lt, -.6, 1.9, 7), X = lerp(1880, 1450, A.k), dy = A.dy * .74, w = i => kel(i) - (t - lt), dur2 = ss(1.75, 2.15, lt), ck = eio((lt - .75) / 1.0);
  cam(c, () => { a5_oda(c, t);
    golge(640, 906, 60, .35); a5_yay(640, 706, .98, .13); sadak(196, 560, .62, t, [{ ad: '', k: .27 }, { ad: '', k: .24 }], { eg: .06 });
    kisi({ kim: 'alp', x: 400, y: 884, s: .82, t, otur: 'taht', kas: lerp(.3, .95, ss(w(148), w(148) + .4, lt)), bak: [.9, .1], fx: lerp(.45, .8, ss(.2, 1.2, lt)), egik: .06 * ck, don: .025 * ck, kolSol: a5_tut(-1, -196, 402), kolSag: { ...a5_karKol(kolHedef(1, 196, 402), { ab: .44, bend: -2.93 }, ck), el: 'yumruk' } });
    golge(X + 256, 934, 120); golge(X, 942, 110); golge(X - 290, 934, 120);
    a5_asker({ x: X + 256, y: 930 + dy, s: .75, t, faz: 2, yuru: A.yr, bak: [-.8, 0], fx: -.6, kas: .8, don: -.06 * (1 - dur2), kolSag: a5_tut(1, 200, 190, a5_mizrak(742, 580), { ters: true }), kolSol: a5_tut(-1, -190, 318, null, { el: 'avuc' }) });
    a5_yusuf({ x: X, y: 942 + dy, s: .75, t, yuru: A.yr + Math.PI, don: lerp(-.10, .035, dur2), egik: lerp(.10, -.05, dur2), bak: [-.9, lerp(.5, -.2, dur2)], fx: -.6, kas: 1 });
    const gx = X - 290, ger = 1 - dur2, by = 942 + dy - (1000 - 536) * .75; { const e = rot2([126 * .75, -480 * .75], [0, 0], -.09 * ger), ex = gx + e[0], ey = 934 + dy + e[1]; a5_ip([[X - 6, by + 4], [lerp(X, ex, .36), lerp(by, ey, .36) + 26 + 26 * dur2], [lerp(X, ex, .72), lerp(by, ey, .72) + 24 + 24 * dur2 + 6 * Math.sin(t * 5)], [ex, ey]], 13); }
    a5_asker({ x: gx, y: 934 + dy, s: .75, t, faz: 5, yuru: A.yr + .3, bak: [lerp(.8, -.95, dur2), 0], fx: lerp(.4, -.6, dur2), kas: .7, don: -.09 * ger, kolSag: a5_tut(1, 126, 520), kolSol: a5_tut(-1, -204, 194, a5_mizrak(744, 580), { ters: true }) });
    a5_isik(.30, 780, 700, 1500, t);
  });
  a5_onPerde(1, t, lt); specks(42, 26, t, 'ember', { box: [0, 300, W, 800] }); finish(t, { vig: .5 });
}
// koyu on perde: yon 1 sag kenar, −1 sol kenar
function a5_onPerde(yon, t, lt, a = 1) { ctx.save(); if (yon < 0) { ctx.translate(W, 0); ctx.scale(-1, 1); } ctx.translate(48 + lt * 9, 0); const s = Math.sin(t * .8) * 6; for (const [d, al] of [[26, .22], [14, .35], [0, 1]]) { ctx.fillStyle = rgba('#1c0b09', al * a); smooth([[1810 - d, -60], [2300, -60], [2300, 1160], [1866 - d + s, 1160], [1848 - d + s, 860], [1882 - d, 560], [1836 - d, 260]], true, .45); ctx.fill(); } ctx.restore(); }

// c43 : Yusuf yakin plan, basini kaldirir
function c43(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 960, y: 548, s: 1.0 }, { x: 944, y: 538, s: 1.045 }), k = eo((lt + .06) / .42), s = 2.62, X = 1230, Y = 500 + (1000 - 96) * s, yy = lerp(30, 0, k);
  cam(c, () => { bulanik(8, () => { const r = { x: 1330, y: 470, s: 1.9 }; ctx.save(); ctx.translate(960, 540); olcek(1.9, () => { ctx.translate(-r.x, -r.y); a5_oda(r, t, { taht: false }); }); ctx.restore(); a5_isik(.62, 400, 760, 1300, t); });
    a5_yusuf({ x: X, y: Y + yy, s, t, egik: lerp(.16, -.05, k), bak: [-.85, lerp(.8, -.1, k)], fx: -.55, kas: 1.15, kirp: 0, agiz: 'uzgun' });
    for (const sg of [-1, 1]) { ctx.save(); ctx.translate(X + sg * 160 * s, Y - (1000 - 268) * s + yy); ctx.rotate(sg * 1.12); olcek(s, () => { cel(P_limb([0, -180], [sg * 26, -640], 40, 62), '#7d5a3c', '#5b3f28', 18, 0); line([[-40, -212], [-10, -236]], 3, rgba(OL, .5), false); cel(P_seg([0, -190], [0, -34], 86, 72, 10), PAL.deri, PAL.deriSh, 14, 0); for (const q of [-160, -70]) line([[-38, q], [38, q]], 3, rgba(OL, .5), false); cel(P_rr(-28, -36, 56, 52, 18), '#d49b6d', '#b0744a', 8, 0); for (let i = 0; i < 4; i++) cel(P_limb([-19 + i * 12.6, 4], [-20 + i * 13, 34 - Math.abs(i - 1.4) * 4 + 2 * k], 8, 7), '#d49b6d', '#b0744a', 3, 0, { lw: 3.4 }); }); ctx.restore(); }
    a5_isik(.30, 420, 860, 1700, t); glow(200, 1000, 900, '#ff8a3a', .14);
  });
  specks(43, 16, t, 'ember'); etiket('YUSUF', 'esir kale komutanı', 450, 330, clamp((lt + .1) / .3), { size: 104 }); finish(t, { vig: .5 });
}

// c44 : hakaret; balonun icinde cizilmis kufur isaretleri
function c44(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 945, y: 548, s: 1.0 }, { x: 975, y: 535, s: 1.05 }), w = i => kel(i) - (t - lt), b = ss(-.05, .16, lt), q = Math.sin(lt * 21) * .5 + .5, kz = ss(w(153) - .05, w(153) + .25, lt);
  cam(c, () => { const r = { x: 1240, y: 520, s: 1.35 }; bulanik(5, () => { ctx.save(); ctx.translate(960, 540); olcek(1.35, () => { ctx.translate(-1230, -500); a5_oda(r, t, { taht: false, mangal: false }); mangal(860, 912, .86, t, 1); }); ctx.restore(); });
    const X = 1486, Y = 1392, s = 1.13, sar = Math.sin(lt * 15) * 5 * (1 - lt / dur * .4);
    a5_asker({ x: X - 316 + sar * .5, y: Y + 150 + 14 * b, s, t, faz: 1, saskin: true, kirp: 0, bak: [.7, -.4], fx: .55, kas: -.5, agiz: 'uzgun', kolSag: a5_tut(1, 186, 350, null, { el: 'avuc' }), kolSol: a5_tut(-1, -150, 150, null, { el: 'avuc', ters: true }), egik: -.10, don: -.04 });
    a5_asker({ x: X + 312 + sar * .5, y: Y - 6, s, t, faz: 4, saskin: true, kirp: 0, bak: [-.7, .1], fx: -.55, kas: -.5, agiz: 'acik', kolSol: a5_tut(-1, -178, 330, null, { el: 'avuc' }), kolSag: a5_tut(1, 200, 190, a5_mizrak(742, 580), { ters: true }), egik: .06 });
    a5_yusuf({ x: X + sar - 30 * b, y: Y + 12, s: s * 1.05, t, don: lerp(-.02, -.09, b), egik: -.06 + .03 * Math.sin(lt * 17), bak: [-.9, -.05], fx: -.75, kas: 1.5, kirp: 0, agiz: 'acik', ac: .35 + .75 * q });
    a5_isik(.38, 1150, 760, 1300, t);
    kisi({ kim: 'alp', x: 310, y: 660 + (1000 - 80) * 1.72, s: 1.72, t, bak: [.95, -.05], fx: .8, kas: lerp(-.3, 1.5, kz), kirp: kz > 0 && kz < 1 ? .35 * Math.sin(Math.PI * kz) : 0, egik: lerp(-.03, .045, kz), don: .02, kolSol: a5_tut(-1, -190, 470), kolSag: { ab: .5, bend: -.9 } });
  });
  a5_kufur(824, 186, 1300, 436, lt, t); specks(44, 18, t, 'ember'); finish(t, { vig: .5 });
}
// sivri bagirma balonu + cizilmis isaretler (harf yok)
function a5_kufur(x, y, tx, ty, lt, t) {
  const k = clamp((lt + .08) / .26), q = lerp(.4, 1, eback(k)), P = [], n = 26, rx = 350, ry = 148; if (k <= 0) return;
  ctx.save(); ctx.translate(tx, ty); ctx.scale(q, q); ctx.translate(-tx, -ty); for (let i = 0; i < n; i++) { const a = i / n * TAU, r = (i % 2 ? .84 : 1.02 + .1 * hash(i + 3)) + .012 * Math.sin(t * 16 + i * 2); P.push([x + Math.cos(a) * rx * r, y + Math.sin(a) * ry * r * 1.05]); }
  const kuy = () => poly([[x + 176, y + 100], [tx, ty], [x + 276, y + 50]]); ctx.fillStyle = 'rgba(0,0,0,.3)'; ctx.save(); ctx.translate(8, 14); poly(P); ctx.fill(); ctx.restore();
  ctx.lineJoin = 'round'; ctx.strokeStyle = OL; ctx.lineWidth = 11; poly(P); ctx.stroke(); kuy(); ctx.stroke(); ctx.fillStyle = '#fffdf7'; poly(P); ctx.fill(); kuy(); ctx.fill();
  const yer = [[-232, 6], [-120, -14], [-6, 10], [110, -14], [224, 8]], F = [
    () => { const S = []; for (let i = 0; i < 10; i++) { const r = i % 2 ? 24 : 54, a = i / 10 * TAU - Math.PI / 2; S.push([Math.cos(a) * r, Math.sin(a) * r]); } cel(P_poly(S), PAL.red, '#7e1712', 9, -4, { lw: 5 }); },
    () => { const S = []; for (let i = 0; i <= 46; i++) { const u = i / 46, a = u * TAU * 2.2 + t * 3, r = 4 + u * 42; S.push([Math.cos(a) * r, Math.sin(a) * r]); } line(S, 18, OL); line(S, 9, PAL.morHi); },
    () => cel(P_poly([[10, -66], [-42, 10], [-8, 8], [-22, 66], [42, -16], [8, -12], [34, -62]]), '#f6b92e', '#c98312', 9, -4, { lw: 5 }),
    () => { ink(P_smooth([[-50, 14], [-54, -12], [-30, -26], [-14, -50], [18, -48], [32, -26], [54, -14], [50, 14], [0, 22]], .6), '#4a4541', { lw: 5 }); cel(P_poly([[4, 18], [-16, 48], [0, 46], [-8, 74], [22, 38], [6, 40], [16, 18]]), '#f6b92e', '#c98312', 4, 0, { lw: 4 }); },
    () => { const S = []; for (let i = 0; i < 16; i++) { const r = i % 2 ? 26 : 50 + 8 * hash(i), a = i / 16 * TAU; S.push([Math.cos(a) * r, Math.sin(a) * r]); } cel(P_poly(S), '#f07a2a', '#bb4d12', 9, -4, { lw: 5 }); ink(P_ell(0, 0, 12, 12), '#fdd35e', { lw: 3 }); } ];
  F.forEach((f, i) => { const e = pop(lt, -.22 + i * .15, .2); if (e <= 0) return; ctx.save(); ctx.translate(x + yer[i][0], y + yer[i][1] + Math.sin(t * 13 + i * 2) * 4); ctx.rotate(Math.sin(t * 9 + i * 1.4) * .10); const z = eback(e) * 1.05; ctx.scale(z, z); f(); ctx.restore(); }); ctx.restore();
}

// c45 : "Çözün onu." el kalkar; kesme: hali hizasinda ipler duser
function c45(lt, dur, t) {
  const KES = .80; if (lt < KES) {
    const c = camGlide(lt / KES, { x: 940, y: 552, s: 1.0 }, { x: 965, y: 538, s: 1.035 }), u = eio((lt + .06) / .50) + .05 * Math.sin(Math.PI * clamp((lt - .30) / .30)), s = 1.22, X = 1130, Y = 560 + 552 * s, kol = a5_karKol(kolHedef(1, 196, 402), kolHedef(1, 252, 66, { ters: true }), u);
    cam(c, () => { const r = { x: 288, y: 480, s: 1.49 }; ctx.save(); ctx.translate(X, Y); olcek(1.49, () => { ctx.translate(-400, -884); a5_oda(r, t, { direk: false, kandil: false, kalkan: false }); a5_kalkan(-20, 452, 78); a5_kandil(20, -200, 130, .7, t); a5_kandil(690, -200, 150, .7, t); sadak(196, 560, .62, t, [{ ad: '', k: .27 }, { ad: '', k: .24 }], { eg: .06 }); a5_yay(640, 706, .98, .13); }); ctx.restore();
      kisi({ kim: 'alp', x: X, y: Y, s, t, otur: 'taht', kas: .55, bak: [.9, 0], fx: .7, egik: .02, ac: lt > .06 && lt < .68 ? .3 + .3 * Math.sin(lt * 24) : 0, kolSol: a5_tut(-1, -196, 402), kolSag: { ab: kol.ab, bend: kol.bend + Math.sin(t * 3) * .02, el: 'avuc' } });
      a5_isik(.40, 1180, 800, 1500, t); });
    specks(45, 20, t, 'ember'); balon(['Çözün onu.'], 470, 300, 1052, 372, pop(lt, -.10, .2), { size: 100 }); finish(t, { vig: .5 }); return;
  }
  const l2 = lt - KES, d2 = dur - KES, c = camGlide(l2 / d2, { x: 965, y: 545, s: 1.0 }, { x: 950, y: 552, s: 1.03 }), ger = eio((l2 - .28) / .30);
  cam(c, () => {
    bulanik(4, () => { cadirIci(c, t, { isik: 'gece', saat: 'gece', zemin: 560, bordurY: -260, hali: null, aciklik: [1290, 150, 210, 410] }); taht(606, 640, .53); kisi({ kim: 'alp', x: 606, y: 640, s: .53, t, otur: 'taht', kas: .6, bak: [.8, 0], fx: .6, kolSol: a5_tut(-1, -196, 402), kolSag: { ...a5_karKol(kolHedef(1, 252, 66, { ters: true }), kolHedef(1, 196, 402), .25 * l2 / d2), el: 'avuc' } }); mangal(1330, 640, .5, t, 2); });
    a5_hali([[260, 668], [1660, 668], [2180, 1180], [-260, 1180]], { nx: 6, ny: 2, pus: 26 });
    golge(960, 932, 300, .4); golge(200 - 40 * ger, 936, 280, .4); golge(1740 + 40 * ger, 936, 280, .4);
    a5_asker({ x: 212 - 50 * ger, y: 938 - 26 * Math.sin(Math.PI * ger), s: 2.1, t, don: -.03 * ger, kolSol: { ab: .5, bend: .2 }, kolSag: { ab: .5, bend: .1 } }); a5_asker({ x: 1722 + 50 * ger, y: 938 - 20 * Math.sin(Math.PI * clamp(ger * 1.2)), s: 2.1, t, don: .03 * ger, kolSol: { ab: .5, bend: .1 }, kolSag: { ab: .5, bend: .2 } });
    a5_yusuf({ x: 970, y: 934, s: 2.1, t, bag: 0, kolSol: { ab: .5, bend: .2 }, kolSag: { ab: .5, bend: .2 } });
    a5_ipDus(970, 962, l2 + .05, t);
    a5_isik(.45, 980, 660, 1350, t);
  });
  specks(46, 20, t, 'ember'); finish(t, { vig: .52 });
}
// dusen ip: yukaridan iner, hali ustunde kivrilir (l: sn)
function a5_ipDus(x, y, l, t) {
  const kiv = (cx, cy, r, tur, faz, ac) => { const P = []; for (let i = 0; i <= 34; i++) { const u = i / 34, a = faz + u * TAU * tur; const rr = r * (1 - u * .45) * ac; P.push([cx + Math.cos(a) * rr, cy + Math.sin(a) * rr * .27 - u * 10]); } return P; };
  [[-90, 0, 200, 1.7, .4, 0], [130, 26, 168, 1.4, 2.4, .06], [0, 54, 150, 1.2, 4.4, .11]].forEach(([dx, dy, r, tur, fz, g], i) => { const u = clamp((l - g) / .20), dus = 1 - u * u, land = clamp((l - g - .20) / .22), ac = lerp(.55, 1, eo(land)), y0 = y + dy - dus * 980; const P = kiv(x + dx, y0, r, tur, fz, ac); const sar = u < 1 ? P.map((p, j) => [p[0] + Math.sin(j * .5 + l * 20) * 14, p[1] - (P.length - j) * 9 * dus]) : P; if (u > 0) a5_ip(sar, 34, { sacak: true }); });
  toz(x, y + 40, 360, clamp((l - .20) / .42), { n: 9, col: '#c9a184', a: .5 });
}

// c46 : yay gerilir, isik alttan
function c46(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 930, y: 556, s: 1.0 }, { x: 985, y: 536, s: 1.06 }), k = lerp(.42, 1, eio((lt - .06) / .86)), r = { x: 700, y: 470, s: 1.5 };
  cam(c, () => {
    bulanik(6, () => { ctx.save(); ctx.translate(960, 540); olcek(1.5, () => { ctx.translate(-760, -500); a5_oda(r, t, { mangal: false }); }); ctx.restore(); a5_isik(.72, 760, 1000, 1200, t); a5_yusufUzak(1716, 1010, .62, t); });
    const X = 640, s = 1.30, Y = 588 + (1000 - 262) * s, tr = k > .98 ? Math.sin(t * 34) * .0016 : 0; kisi({ kim: 'alp', x: X, y: Y, s, t, ...yayPoz(k, tr), don: lerp(.02, -.045, k), egik: lerp(0, .05, k), kas: lerp(.6, 1.3, k), bak: [.95, .05], fx: .85, kirp: 0, pelerin: .5 });
    ctx.save(); ctx.globalCompositeOperation = 'multiply'; ctx.fillStyle = vgrad(-60, 1100, [[0, '#6d3a3c'], [.45, '#c98a72'], [1, '#fff0dc']]); ctx.fillRect(-300, -300, 2600, 1800); ctx.restore();
    ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = vgrad(560, 1120, [[0, 'rgba(255,120,40,0)'], [1, 'rgba(255,120,40,.34)']]); ctx.fillRect(-300, 400, 2600, 900); ctx.restore();
  });
  // merceğe yakin mangal alevi: bulanikligi ust uste acik kopyalarla
  for (const [x, h, sd] of [[170, 520, 3], [1690, 600, 8]]) for (const [q, a] of [[1.22, .16], [1.1, .22], [1, .5]]) { ctx.save(); ctx.globalAlpha = a; ctx.translate(x, 1190); ctx.scale(q, q); flame(0, 0, h * .8, t * .8, sd); ctx.restore(); }
  glow(170, 1080, 620, '#ff7a2c', .30); glow(1690, 1080, 680, '#ff7a2c', .30);
  specks(47, 46, t, 'ember', { size: 3.4 }); finish(t, { vig: .5 });
}
function a5_yusufUzak(x, y, s, t, o = {}) { a5_direk(x + 60 * s, 96 * s, y - 2200 * s, y - 40 * s, { bant: [y - 1150 * s], t }); a5_yusuf({ x, y, s, t, bag: 0, bak: [-.9, 0], fx: -.7, kas: 1.1, kolSol: { ab: .42, bend: -.2 }, kolSag: { ab: .42, bend: -.2 }, ...o }); }

// c47 : goz, kiris, ok ucu; arkada sadak etiketi. "sasmaz"da birakir
function c47(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 945, y: 545, s: 1.0 }, { x: 985, y: 530, s: 1.06 }), w = i => kel(i) - (t - lt), B = w(162) + .02, l = lt - B, br = l > 0, s = 3.45, X = 455, Y = 408 + (1000 - 76) * s, nk = [X + 78 * s, 408 + (158 - 76) * s], ger = Math.sin(t * 9) * 1.2;
  cam(c, () => {
    bulanik(8, () => { ctx.save(); ctx.translate(960, 540); olcek(1.6, () => { ctx.translate(-620, -470); a5_oda({ x: 620, y: 470, s: 1.6 }, t, { mangal: false, taht: false, kandil: false }); a5_kandil(560, -200, 230, .8, t); a5_kandil(1130, -200, 176, .7, t); }); ctx.restore(); a5_isik(.75, 1300, 700, 1200, t); });
    sadak(1322, 520, .70, t, [{ ad: 'OKUN HİÇ ŞAŞMAZ', k: 1, px: 34, py: -300, fs: 64, w: 790 }]); ctx.fillStyle = 'rgba(40,12,8,.16)'; ctx.fillRect(-300, -300, 2600, 1800);
    const geri = br ? eo(l / .34) : 0, k0 = kolHedef(-1, 78, 158), k1 = kolHedef(-1, -122, 176, { ters: true }); while (k1.ab < k0.ab) k1.ab += TAU; while (k1.bend > k0.bend) k1.bend -= TAU;
    kisi({ kim: 'alp', x: X - 10 * geri, y: Y, s, t, onde: 'sol', kas: lerp(1.2, .7, ss(.35, .6, l)), bak: [.9, .08], fx: .8, kirp: br ? .5 * Math.sin(Math.PI * clamp(l / .16)) : ss(.2, .9, lt) * .16, egik: .03, kolSag: { ab: Math.PI / 2, bend: 0, el: 'yok' }, kolSol: { ...a5_karKol(k0, k1, geri), el: br && l > .03 ? 'avuc' : 'yumruk' } });
    const ust = [1600, -260], alt = [1560, 1360], salla = br ? Math.sin(l * 95) * 46 * Math.exp(-l * 7) : 0, orta = br ? [lerp(nk[0], 1590, eo(l / .05)) + salla, lerp(nk[1], 700, eo(l / .05))] : [nk[0] + 16, nk[1] - 6 + ger];
    for (const [ww, col] of [[9, OL], [4.6, '#efe6d2']]) { ctx.lineWidth = ww; ctx.strokeStyle = col; ctx.lineJoin = 'round'; ctx.beginPath(); ctx.moveTo(...ust); ctx.lineTo(...orta); ctx.lineTo(...alt); ctx.stroke(); }
    if (!br || l < .10) { const kay = br ? l / .10 * 1500 : 0; ctx.save(); ctx.translate(kay, kay * .13); a5_okYakin([nk[0] + 10, nk[1] - 6 + ger], [1846, 752 + ger * 2], t, lt); ctx.restore(); }
    const kol = [[1600, -300], [1702, -60], [1738, 220], [1690, 520], [1606, 700], [1590, 806], [1600, 920], [1676, 1100], [1700, 1300]]; smooth(kol, false, 1); ctx.lineCap = 'round'; ctx.strokeStyle = OL; ctx.lineWidth = 74; ctx.stroke(); ctx.strokeStyle = '#54301b'; ctx.lineWidth = 64; ctx.stroke(); ctx.save(); ctx.translate(12, -6); smooth(kol, false, 1); ctx.strokeStyle = '#80502d'; ctx.lineWidth = 34; ctx.stroke(); ctx.restore(); for (const [x, y, a] of [[1728, 330, .14], [1722, 372, .2]]) { ctx.save(); ctx.translate(x, y); ctx.rotate(a); cel(P_rr(-42, -13, 84, 26, 6), PAL.turkuaz, PAL.turkuazSh, 14, 0); ctx.restore(); }
    a5_yumrukBuyuk(1590, 846, 1.0);
    a5_isik(.42, 1050, 900, 1300, t);
  });
  specks(48, 30, t * (br ? 1 : .6), 'ember', { size: 3.4 }); finish(t, { vig: .5 });
}
// kabzayi tutan buyuk yumruk (izleyiciye yakin)
function a5_yumrukBuyuk(x, y, s) { ctx.save(); ctx.translate(x, y); olcek(s, () => { const sk = '#dba274', sh = '#b77a4e';
  cel(P_smooth([[-70, 60], [90, 40], [150, 330], [-60, 380]], .3), PAL.celik, PAL.celikSh, 40, 0); cel(P_smooth([[-100, -70], [-40, -104], [66, -96], [112, -40], [112, 50], [60, 96], [-60, 96], [-108, 40]], .5), sk, sh, 26, -8);
  for (let i = 0; i < 4; i++) cel(P_limb([-88 + i * 6, -62 + i * 42], [34, -70 + i * 44], 25, 24), sk, sh, 9, -7); cel(P_limb([-70, -110], [70, -92], 24, 21), sk, sh, 8, -7); }); ctx.restore(); }
// yakin planda kisalmis ok: a kuyruk, b uc
function a5_okYakin(a, b, t, lt) { const an = Math.atan2(b[1] - a[1], b[0] - a[0]), L = Math.hypot(b[0] - a[0], b[1] - a[1]); ctx.save(); ctx.translate(...a); ctx.rotate(an);
  cel(P_poly([[-20, -7], [L - 150, -19], [L - 150, 19], [-20, 7]]), PAL.ahsapHi, PAL.ahsapSh, 0, -9); line([[20, -3], [L - 160, -9]], 2.4, rgba('#ffe2b0', .5), false);
  for (const sg of [-1, 1]) cel(P_smooth([[12, sg * 6], [44, sg * 40], [180, sg * 52], [236, sg * 12]], .28), PAL.turkuaz, PAL.turkuazSh, 0, sg > 0 ? -16 : 10, { shade: () => { for (let i = 0; i < 7; i++) line([[60 + i * 26, sg * 8], [40 + i * 26, sg * 56]], 2.4, rgba(OL, .38), false); } });
  cel(P_poly([[L - 210, -19], [L - 150, -22], [L - 150, 22], [L - 210, 19]]), PAL.kizil, PAL.kizilSh, 0, -12);
  cel(P_poly([[L, 0], [L - 136, -56], [L - 176, -46], [L - 150, -14], [L - 150, 14], [L - 176, 46], [L - 136, 56]]), PAL.celikHi, PAL.celikSh, 0, -34, { lw: 5 }); line([[L - 8, 0], [L - 150, 0]], 3, rgba(OL, .55), false); const g = (lt * .8 + .1) % 1; parilti(L - 60, -20, 74, g); ctx.restore(); }

// c48 : sessizlik. ok yalniz, agir agir
function c48(lt, dur, t) {
  const k = lt / dur, r = { x: lerp(1090, 1180, k), y: 520, s: lerp(1.34, 1.42, k) }, tt = t * .35;
  bulanik(7, () => { cam(r, () => { a5_oda(r, tt, { taht: false, mangal: false, kandil: false }); a5_kandil(980, -200, 196, .8, tt); mangal(960, 936, .9, tt, 1); a5_yusuf({ x: 1520, y: 474 + 910, s: 1.0, t: tt, bag: 0, kirp: 0, bak: [-.95, .05], fx: -.7, kas: .2, saskin: lt > .3, kolSol: { ab: .5, bend: -.35 }, kolSag: { ab: .5, bend: -.35 } }); a5_isik(.80, 1000, 800, 1050, tt); }); });
  // havada asili korlar: uc derinlik, yakinlari bulanik benek
  for (let i = 0; i < 44; i++) { const h = j => hash(i * 5.3 + j + 480), z = h(1), x = ((h(2) * 2300 - k * (50 + 240 * z)) + 2300) % 2300 - 190, y = 40 + h(3) * 1000 - lt * 12 * (1 - z), rr = lerp(2.6, 17, z * z * z), a = lerp(.95, .26, z), co = h(4) > .5 ? '#ffb45a' : '#ff7a35'; ctx.fillStyle = rgba(co, a); ctx.beginPath(); ctx.arc(x, y, rr, 0, TAU); ctx.fill(); glow(x, y, rr * 4.5, co, .22); }
  const x = lerp(930, 1190, k), y = 462 + 4 * k; ctx.save(); ctx.translate(x, y); ctx.rotate(.012);
  for (let i = 0; i < 5; i++) { ctx.fillStyle = rgba('#ffd9a8', .10 - i * .016); poly([[-1010, -9 - i * 7], [-1010 - 420 - i * 60, -2], [-1010 - 420 - i * 60, 2], [-1010, 9 + i * 7]]); ctx.fill(); }
  a5_ok(1010, 2.5, { t: tt, titre: u => Math.sin(u * 5.2 - lt * 9) * 5 * u, tuyT: 1.2 }); ctx.save(); ctx.globalCompositeOperation = 'lighter'; const pg = clamp((lt - .1) / .7), gx = lerp(-900, -100, pg), g = ctx.createLinearGradient(gx - 160, 0, gx + 160, 0); g.addColorStop(0, 'rgba(255,170,90,0)'); g.addColorStop(.5, 'rgba(255,190,120,.75)'); g.addColorStop(1, 'rgba(255,170,90,0)'); ctx.fillStyle = g; ctx.fillRect(gx - 160, -4, 320, 9); ctx.restore(); parilti(-50, -10, 62, clamp((lt - .52) / .42)); ctx.restore();
  finish(t, { vig: .62 });
}

// c49 : kulaginin yanindan gecer, direge saplanir; etiket cizilir
function c49(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 950, y: 545, s: 1.0 }, { x: 990, y: 534, s: 1.045 }), V = .09, l = lt - V, kac = eo((lt - .02) / .22), don2 = ss(.42, .75, lt);
  cam(c, () => {
    bulanik(8, () => { ctx.save(); ctx.translate(960, 540); olcek(1.7, () => { const r = { x: 1500, y: 480, s: 1.7 }; ctx.translate(-1330, -470); a5_oda(r, t, { taht: false, direk: false, kandil: false, mangal: false }); a5_kandil(1060, -200, 190, .8, t); a5_kandil(1760, -200, 210, .8, t); a5_kalkan(1730, 420, 80); mangal(1640, 800, .8, t, 3); }); ctx.restore(); a5_isik(.66, 1450, 800, 1200, t); });
    const dx = 1190, dw = 196, ok = 372; a5_direk(dx, dw, -300, 1400, { bant: [-14], kaide: false, t });
    if (l > 0) { const q = eo(l / .08), sx = dx - dw / 2; for (const P of [[[4, -14], [30, -60], [20, -104], [44, -150]], [[4, 16], [38, 60], [28, 112], [50, 168]], [[8, 0], [58, -10], [92, 6], [128, -2]]]) taper(P.map(p => [sx + p[0] * q, ok + p[1] * q]), 11, OL, [.02, .8]); }
    const tip = l > 0 ? dx - dw / 2 + 76 : lerp(700, dx - dw / 2 + 76, lt / V), sal = l > 0 ? Math.sin(l * 62) * Math.exp(-l * 4.2) : 0; ctx.save(); ctx.beginPath(); ctx.rect(-800, -400, 800 + (l > 0 ? dx - dw / 2 + 3 : 3000), 2200); ctx.clip(); ctx.translate(tip, ok); ctx.rotate(sal * .05 + .012); a5_ok(450, 2.1, { t, titre: u => sal * 24 * u * u }); ctx.restore();
    if (l > 0) ink(P_ell(dx - dw / 2 + 3, ok, 8, 26), '#2a150c', { noStroke: true });
    if (l > 0 && l < .7) for (let i = 0; i < 13; i++) { const h = j => hash(i * 3.7 + j + 490), a = lerp(2.0, 4.3, h(1)), v = 260 + 420 * h(2), px = dx - dw / 2 + Math.cos(a) * v * l * 1.1, py = ok + Math.sin(a) * v * l + 620 * l * l; ctx.save(); ctx.translate(px, py); ctx.rotate(l * (9 + h(3) * 14) + i); ctx.globalAlpha = 1 - ss(.4, .7, l); cel(P_poly([[-22 - 14 * h(4), -4], [18, -7], [26, 1], [-14, 7]]), PAL.ahsapHi, PAL.ahsap, 0, -3, { lw: 2.6 }); ctx.restore(); }
    patla(dx - dw / 2, ok, 130, clamp(l / .18));
    const s = 1.95, X = 590 - 64 * kac, Y = 452 + (1000 - 90) * s; a5_yusuf({ x: X, y: Y + 26 * kac, s, t, bag: 0, don: -.05 * kac, egik: lerp(0, -.15, kac) + .06 * don2, saskin: lt > .04 && lt < .62, kirp: lt < .5 ? 0 : undefined, kas: lerp(-.8, .3, don2), bak: [lerp(-.8, .95, ss(.08, .24, lt)), 0], fx: lerp(-.5, .75, ss(.10, .34, lt)), agiz: 'duz', kolSol: { ...a5_karKol({ ab: .5, bend: .5 }, kolHedef(-1, -205, 318, { ters: true, G: 1.05 }), kac), el: 'avuc' }, kolSag: { ...a5_karKol({ ab: .45, bend: -.9 }, kolHedef(1, 34, 356, { G: 1.05 }), eio((lt - .04) / .36)), el: 'avuc' } });
    a5_isik(.55, 900, 900, 1300, t);
    const e = pop(lt, .16, .22), sw = .035 + Math.sin(l * 7.5) * .10 * Math.exp(-l * 3); if (e > 0) { const bx = dx - dw / 2 - 40, by = ok + 14; ctx.save(); ctx.translate(bx, by); ctx.rotate(sw); ctx.save(); ctx.translate(32, 268); ctx.rotate(-.02); a5_kagit('OKUN HİÇ ŞAŞMAZ', 690, 226, e, clamp((lt - .36) / .13), 'BİR KERE ŞAŞTI', clamp((lt - .46) / .12), 61); ctx.restore(); line([[0, 0], [4, 130], [21, 266]], 6, '#7a4a2c'); ctx.restore(); }
  });
  specks(49, 26, t, 'ember'); finish(t, { vig: .5 });
}

// c50 : iki golge, hancer parlar; sonra halida yuvarlanan migfer
const A5_KES50 = 1.35;
function c50(lt, dur, t) {
  if (lt < A5_KES50) return a5_golgeler(lt, A5_KES50, t);
  a5_yerdeKask(lt - A5_KES50, dur - A5_KES50, t, { ates: 1, dus: lt - A5_KES50, c0: { x: 948, y: 552, s: 1.0 }, c1: { x: 962, y: 545, s: 1.03 } });
}
function a5_golgeler(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 985, y: 545, s: 1.0 }, { x: 930, y: 536, s: 1.06 }), w = i => kel(i) - (t - lt), k = lt / dur, at = eio(clamp((lt + .1) / 1.6)), hz = w(165);
  cam(c, () => {
    const g = ctx.createRadialGradient(850, 560, 60, 850, 560, 1250); g.addColorStop(0, '#d2452a'); g.addColorStop(.35, '#98241c'); g.addColorStop(1, '#210708'); ctx.fillStyle = g; ctx.fillRect(-400, -400, 2800, 2000);
    huzme(850, 600, 1200, 14, '#ff9a4a', .12, t); ctx.fillStyle = 'rgba(255,150,70,.20)'; ctx.beginPath(); ctx.arc(850, 560, 420 + 6 * Math.sin(t * 6), 0, TAU); ctx.fill(); ctx.fillStyle = 'rgba(255,196,110,.22)'; ctx.beginPath(); ctx.arc(850, 560, 270, 0, TAU); ctx.fill();
    siluet('#5c1512', () => { taht(200, 950, .84); a5_direk(1660, 90, -300, 930, {}); a5_ok2(1618, 330); for (const [x, y, s, f] of [[1540, 934, .60, 1], [1850, 944, .62, 2]]) a5_asker({ x: x - 50 * k, y, s, t, yuru: f + lt * 6, don: -.12, kolSol: { ab: 1.75, bend: .3, el: 'avuc' }, kolSag: { ab: .9, bend: .8 } }); });
    ctx.fillStyle = '#2a0808'; ctx.fillRect(-400, 930, 2800, 700);
    const ikili = () => {
      const ax = 520 - 40 * at; kisi({ kim: 'alp', x: ax, y: 962, s: .80, t, don: -.13 * at, egik: .06, fx: .8, saskin: true, kirp: 0, kas: -.5, bak: [.8, -.3], yuru: lerp(.1, -1.45, at), pelerin: .9 + .6 * at, kolSag: { ab: lerp(.6, .86, at), bend: lerp(.5, .95, at), el: 'avuc' }, kolSol: { ab: .8, bend: -.1, esya: () => { ctx.save(); ctx.rotate(.4); a5_yay(0, 0, .95, -.5); ctx.restore(); } } });
      const hx = lerp(1430, 1262, at), hy = 640, L = (a, b, r1, r2) => { P_limb(a, b, r1, r2)(); ctx.fillStyle = '#2a1c16'; ctx.fill(); }, d1 = [hx - 150, hy + 130], f1 = [lerp(1280, 1082, at), 940], d2 = [hx + 130, hy + 150], f2 = [1530 - 50 * at, 944];
      L([hx - 24, hy - 10], d1, 58, 42); L(d1, f1, 42, 30); L([f1[0] + 14, f1[1] + 4], [f1[0] - 66, f1[1] + 10], 26, 18); L([hx + 24, hy - 10], d2, 58, 42); L(d2, f2, 42, 28); L([f2[0] + 20, f2[1]], [f2[0] - 48, f2[1] + 14], 24, 17);
      a5_yusuf({ x: hx, y: hy, s: .9, t, otur: 'at', bag: 0, don: -.34 - .06 * at, egik: .12, fx: -.8, kolSol: a5_hancerKol(lt, at), kolSag: { ab: 1.0, bend: 1.2 } });
      a5_hancerYer(lt, at, hx, hy, () => cel(P_rr(-32, 24, 64, 15, 6), PAL.altin, PAL.altinSh, 0, 0));
    }; ikili(); siluet('#190607', ikili, .84);
    a5_hancerYer(lt, at, lerp(1430, 1262, at), 640, () => { a5_bicak(1.2); parilti(5, 178, 150, clamp((lt - hz) / .5), '#fff3d8'); });
  });
  flames(-60, W + 60, 1150, 110, t, 5, { step: 110, cols: ['#4a0f0c', '#7a1c12', '#a8331a'], glow: false }); specks(50, 40, t, 'ember', { size: 3.2 }); finish(t, { vig: .7 });
}
const a5_hancerKol = (lt, at) => ({ ab: lerp(2.05, 2.5, ss(-.05, .6, lt)) - .22 * ss(.85, 1.35, lt), bend: lerp(.75, .35, at) });
function a5_bicak(k) { cel(P_smooth([[-15 * k, 38], [15 * k, 38], [19 * k, 38 + 66 * k], [4 * k, 38 + 160 * k], [-8 * k, 38 + 130 * k], [-17 * k, 38 + 62 * k]], .35), '#f3f6f8', '#aab4be', 9, 0, { lw: 3 }); }

// hali hizasi: migfer, arkada direkte ok, mangal, bos taht. o.dus: dusme saati (sn) ya da null = durmus
function a5_yerdeKask(l, d, t, o) {
  const c = camGlide(l / d, o.c0, o.c1), f = o.ates, ay = 1 - f;
  cam(c, () => {
    bulanik(4, () => { cadirIci(c, t, { isik: 'gece', saat: 'gece', zemin: 540, bordurY: -230, hali: null, aciklik: [830, 90, 220, 450] }); taht(330, 600, .56); a5_kalkan(640, 150, 50); });
    a5_direk(1470, 104, -300, 590, { bant: [-14, 400], t }); ctx.save(); ctx.beginPath(); ctx.rect(-400, -400, 400 + 1421, 1400); ctx.clip(); ctx.translate(1474, 196); ctx.rotate(.03); a5_ok(350, 1.45, { t: 0 }); ctx.restore(); ink(P_ell(1420, 194, 5, 18), '#2a150c', { noStroke: true });
    a5_hali([[300, 640], [1620, 640], [2260, 1200], [-340, 1200]], { nx: 7, ny: 2, pus: 28 });
    a5_mangalYer(1190, 660, .94, t, f);
    a5_ip([[1290, 972], [1376, 934], [1520, 946], [1546, 994], [1420, 1016], [1316, 990], [1376, 958], [1500, 972], [1620, 1012], [1730, 992]], 27, { sacak: true });
    a5_kaskHareket(o.dus, t);
    a5_isik(o.k ?? lerp(.90, .70, f), lerp(860, 1190, f), lerp(760, 620, f), lerp(900, 1500, f), t, { ic: mixc('#8f9fd0', '#ffb58a', f), orta: mixc('#3c4270', '#a34a3a', f), dis: mixc('#10122a', '#33121a', f) });
    glow(1190, 530, 640, '#ff8a3a', .22 * f);
    // ates sonunca kapidan ay isigi haliya duser
    if (ay > 0) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; const g = ctx.createLinearGradient(940, 500, 800, 1080); g.addColorStop(0, rgba('#7f9be0', .30 * ay)); g.addColorStop(1, rgba('#7f9be0', .05 * ay)); ctx.fillStyle = g; poly([[838, 540], [1044, 540], [1130, 1130], [380, 1130]]); ctx.fill(); ctx.restore(); }
  });
  specks(51, Math.round(26 * f) + 5, t, 'ember', { box: [500, 200, 1300, 800] }); if (ay > .3) specks(52, 20, t, 'dust', { col: '#b9c8f4', size: 2.2, box: [560, 300, 700, 760] }); finish(t, { vig: .58 });
}
// sonen mangal: f 1 yaniyor … 0 kor + duman
function a5_mangalYer(x, y, s, t, f) { ctx.save(); ctx.translate(x, y); olcek(s, () => { golge(0, 4, 130, .4); for (const sg of [-1, 0, 1]) line([[sg * 20, -90], [sg * 62, 0]], 11, '#3a2c25', false); if (f > .02) flame(0, -118, 175 * f * (1 + .10 * (1 - f) * Math.sin(t * 23)), t, 1); for (let i = 0; i < 9; i++) { ctx.fillStyle = mixc('#3a2620', i % 2 ? '#ff7a2c' : '#e8481d', .45 + .45 * f + .15 * Math.sin(t * 3 + i * 2)); ctx.beginPath(); ctx.arc(-60 + i * 15, -126 - (i % 3) * 5, 13, 0, TAU); ctx.fill(); } cel(P_smooth([[-86, -128], [86, -128], [58, -76], [-58, -76]], .3), PAL.altin, PAL.altinSh, 14, 0);
  if (f < .6) for (let j = 0; j < 3; j++) { const P = []; for (let i = 0; i <= 12; i++) P.push([(j - 1) * 18 + Math.sin(t * 1.5 + i * .5 + j * 2) * (3 + i * 3.2) + i * 3, -140 - i * 32]); taper(P, 26, `rgba(200,200,225,${.22 * (1 - f / .6)})`, [.2, .75]); } }); ctx.restore(); glow(x, y - 150 * s, 420 * s, PAL.fire2, .34 * f); glow(x, y - 125 * s, 170 * s, '#ff5a1e', .32); }
// dusus → sekme → yuvarlanma → durus. u null: durmus
function a5_kaskHareket(u, t) {
  const S = 2.12, zem = 996, SON = 2.80 - TAU, HT = e => (186 * Math.sqrt(1 - e * e) + 22) * S, yer0 = (ph, e) => zem - Math.max(Math.abs(Math.cos(ph)) * 78 * S, Math.sin(ph) * HT(e), 78 * e * S - Math.sin(ph) * 60 * S); let q = { x: 870, phi: 2.80, e: .52, yv: .42 }, hiz = 0, h = 0;
  if (u != null) { const d = .17, yu = clamp((u - d) / .72), ro = eo(yu), dv = clamp((u - d) / .5);
    if (u < d) { const k = u / d; q = { x: lerp(1370, 1330, k), phi: lerp(-2.7, .30, k), e: .34, yv: 0 }; h = lerp(800, 0, k * k); hiz = 1; }
    else { const p = 1 - Math.pow(1 - dv, 2.1), sal = u > d + .42 ? .055 * Math.sin((u - d - .42) * 17) * Math.exp(-(u - d - .42) * 5.5) : 0; q = { x: lerp(1330, 870, ro), phi: lerp(.30, SON, p) + sal, e: lerp(.34, .52, p) - .20 * Math.sin(Math.PI * p), yv: .42 + (1 - ro) * 5.4 }; h = 70 * Math.max(0, Math.sin(Math.PI * clamp((u - d) / .17))) * (u < d + .17 ? 1 : 0); hiz = 1 - ro; } }
  q.y = yer0(q.phi, q.e) - h; const yk = 1 - clamp(h / 700), ox = Math.cos(q.phi), oy = Math.sin(q.phi); golge(q.x + ox * 150 * (1 - Math.abs(oy)), zem + 8, (190 + 140 * Math.abs(ox)) * (.6 + .4 * yk), .46 * yk);
  if (u != null) toz(1330, 985, 300, clamp((u - .17) / .4), { n: 8, col: '#c9a184', a: .5 });
  // sorguc: tepeden cikar, hareketin gerisinde savrulur, sonunda haliya serilir
  const tp = [q.x + ox * HT(q.e), q.y + oy * HT(q.e)], nf = Math.sin(t * 1.1) * 3, yer = zem - 6, P = [tp]; for (let i = 1; i <= 4; i++) { const an = u != null && u < .17 ? lerp(-1.5, -.5, u / .17) - i * .08 : lerp(-.5 - i * .08, -3.28 + (i - 2) * .05, ss(.28 + .06 * i, .84 + .035 * i, 1 - hiz)), o = P[i - 1]; P.push([o[0] + Math.cos(an) * 70, Math.min(yer + [0, -10, -4, 0, -4][i] + (i > 2 ? nf * .4 : 0), o[1] + Math.sin(an) * 70)]); }
  a5_sorguc(P, 98, .5);
  a5_migfer(q.x, q.y, S, q.phi, q.e, q.yv);
}

// c51 : sicak ani, imparatorun taci minderde
function c51(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 978, y: 556, s: 1.0 }, { x: 942, y: 538, s: 1.065 }), w = i => kel(i) - (t - lt), k = eio(clamp((lt + .22) / .74)), l = lt - .52, cok = l > 0 ? Math.exp(-l * 7) * Math.cos(l * 18) : 0, yer = clamp(l / .12), git = eio((lt - .76) / .62);
  cam(c, () => {
    bulanik(5, () => { bozkir(c, t, 'aksam', { ufuk: 640, gx: 1500, gy: 262, gr: 84 }); ordu(-100, 2050, 690, 118, t, { sancak: PAL.kizil, col: '#5a2c3a' }); golge(1424, 872, 100); golge(1690, 872, 90); kisi({ kim: 'romen', x: 1692, y: 872, s: .56, t, fx: -.6, bak: [-.8, 0], kas: -.3, kask: false, egik: .06, kolSol: a5_tut(-1, -70, 420), kolSag: a5_tut(1, 60, 430) }); kisi({ kim: 'alp', x: 1424, y: 872, s: .59, t, fx: .7, bak: [.8, 0], kas: 0, kolSag: { ab: 1.38, bend: .12, el: 'avuc' }, kolSol: a5_tut(-1, -150, 470) }); });
    huzme(1560, 250, 1700, 12, '#ffd98a', .14, t); glow(1560, 250, 900, '#ffcf7a', .24);
    cel(P_rr(150, 930, 1160, 260, 18), PAL.ahsap, PAL.ahsapSh, 90, 0); ctx.save(); P_rr(150, 962, 1160, 74, 0)(); ctx.clip(); bordur(150, 1310, 962, 74, { col: PAL.turkuazSh, ic: PAL.kizil }); ctx.restore(); cel(P_rr(110, 906, 1240, 40, 12), PAL.ahsapHi, PAL.ahsap, 0, -14);
    const cx = 730, b = 16 * yer + 11 * cok; cel(P_smooth([[cx - 440, 792 + b * .3], [cx - 220, 762 + b * 1.4], [cx, 768 + b * 2], [cx + 220, 762 + b * 1.4], [cx + 440, 792 + b * .3], [cx + 478, 856], [cx + 440, 912], [cx, 926], [cx - 440, 912], [cx - 478, 856]], .5), PAL.kizil, PAL.kizilSh, 60, -26, { shade: () => { for (const x of [-300, -150, 150, 300]) line([[cx + x, 782 + b], [cx + x * .55, 846], [cx + x, 910]], 3, rgba(OL, .35)); line([[cx - 470, 860], [cx - 200, 880], [cx, 884], [cx + 200, 880], [cx + 470, 860]], 5, PAL.altin); } });
    for (const [x, y] of [[cx - 462, 800], [cx + 462, 800], [cx - 464, 908], [cx + 464, 908]]) { for (let i = -2; i <= 2; i++) line([[x, y + 10], [x + i * 9 + Math.sin(t * 2 + i) * 3, y + 60]], 5, PAL.altin, false); cel(P_ell(x, y, 18, 18), PAL.altin, PAL.altinSh, 6, -3); }
    const ty = lerp(560, 800, k) + 14 * yer + 9 * cok; golge(cx, 808 + b, lerp(120, 290, k), .40 * k); ctx.save(); ctx.translate(cx, ty); ctx.rotate(lerp(-.12, .012, k) + cok * .012); olcek(3.0, () => a5_tac(ss(.25, .62, lt), t)); ctx.restore();
    parilti(cx + 124, ty - 200, 150, clamp((lt - w(170) + .02) / .5), '#fff6d8'); parilti(cx - 6, ty - 420, 90, clamp((lt - w(170) - .14) / .42), '#fff6d8');
    ctx.save(); ctx.translate(lerp(0, -640, git), ty - 800 - 90 * Math.sin(Math.PI * git * .5)); a5_elBirak(cx - 262, 758, git); ctx.restore();
  });
  etiket('1071', null, 330, 190, pop(lt, .02, .26), { size: 104 }); specks(511, 40, t, 'dust', { col: '#ffe0a0', size: 3.4 }); finish(t, { vig: .4 });
}
function a5_elBirak(x, y, g) { ctx.save(); ctx.translate(x, y); ctx.rotate(-.20); const sk = '#dba274', sh = '#b77a4e';
  cel(P_smooth([[-800, -170], [-330, -96], [-330, 96], [-800, 160]], .2), PAL.kizil, PAL.kizilSh, 0, -40, { shade: () => { line([[-560, -110], [-480, -20], [-500, 70]], 4, rgba(OL, .4)); } }); cel(P_rr(-392, -104, 66, 208, 10), PAL.altin, PAL.altinSh, 0, -30); cel(P_seg([-330, 0], [-96, 0], 168, 134, 14), PAL.celik, PAL.celikSh, 0, -36); for (const q of [-290, -140]) cel(P_rr(q, -86, 22, 172, 6), PAL.altin, PAL.altinSh, 0, -24);
  const ac = lerp(0, 1, ss(0, .3, g)); cel(P_limb([-30, 40], [80, 92 + 16 * ac], 24, 18), sk, sh, 0, -9);
  cel(P_smooth([[-104, -58], [-30, -76], [48, -62], [74, -6], [46, 54], [-34, 68], [-104, 56]], .5), sk, sh, 0, -20); for (let i = 3; i >= 0; i--) { const y0 = -50 + i * 28, L = [112, 132, 126, 104][i]; cel(P_limb([40, y0], [40 + L * .52, y0 - 12 * ac], 18, 16), sk, sh, 0, -8, { noStroke: false }); cel(P_limb([40 + L * .5, y0 - 12 * ac], [40 + L, y0 + 12 - 20 * ac], 16, 13), sk, sh, 0, -7); } line([[-60, -40], [-10, -48]], 3, rgba(OL, .35)); ctx.restore(); }

// c52 : ayni aci, migfer durmus, ates soner
function c52(lt, dur, t) { const f = clamp(1 - .35 * eio((lt - .1) / .6) - .65 * eio((lt - .62) / .62)); a5_yerdeKask(lt, dur, t, { ates: f, dus: null, c0: { x: 958, y: 551, s: 1.04 }, c1: { x: 918, y: 580, s: 1.13 } }); }

// c53 : son soru. bagli bilekler, dugumun ustunde duran bicak
function c53(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 960, y: 552, s: 1.0 }, { x: 968, y: 590, s: 1.15 }), w = i => kel(i) - (t - lt), g = eo((lt + .12) / 1.55), cek = eio((lt - 2.55) / 1.1), tit = ss(1.4, 1.9, lt) * (1 - cek * .5);
  cam(c, () => {
    bulanik(9, () => { ctx.save(); ctx.translate(960, 540); olcek(2.1, () => { ctx.translate(-1440, -540); a5_oda({ x: 1440, y: 540, s: 2.1 }, t, { taht: false, direk: false, mangal: false, kandil: false }); mangal(1040, 800, .9, t, 1); mangal(1850, 830, 1.0, t, 4); }); ctx.restore(); a5_isik(.50, 500, 900, 1300, t); });
    a5_bilekler(960, 676, t, lt);
    a5_bicakEl(lerp(1560, 1004, g) + 30 * cek + Math.sin(t * 1.7) * 3 + Math.sin(t * 31) * 1.1 * tit, lerp(1060, 668, g) + 22 * cek + Math.sin(t * 2.3) * 4 + Math.cos(t * 27) * 1.1 * tit, t, lt);
    a5_isik(.34, 640, 860, 1500, t); glow(300, 1080, 900, '#ff8a3a', .12 + .02 * Math.sin(t * 7));
  });
  specks(53, 34, t, 'ember', { size: 3.2 }); finish(t, { vig: .5 });
  // ust yaziyi koyu bir gecis tasir; yazi vinyetten sonra, sari parlak kalsin
  const p1 = pop(lt, w(179) - .40, .3), p2 = pop(lt, w(179) - .02, .3); ctx.save(); baseT(); ctx.globalAlpha = clamp(p1 * 2); ctx.fillStyle = vgrad(0, 480, [[0, 'rgba(18,7,5,.62)'], [.7, 'rgba(18,7,5,.34)'], [1, 'rgba(18,7,5,0)']]); ctx.fillRect(0, 0, W, 480); ctx.restore();
  yazi('O İPLERİ', 960, 158 + Math.sin(t * 1.1) * 2, p1, { size: 108, rest: -1.2, tilt: -2 }); yazi('ÇÖZDÜRÜR MÜYDÜN?', 960, 316 + Math.sin(t * 1.1 + 1) * 2, p2, { size: 146, rest: -1.2, tilt: -2, fill: '#ffd45e' });
  const kr = ss(dur - .42, dur - .02, lt); if (kr > 0) { ctx.save(); baseT(); ctx.fillStyle = `rgba(8,4,4,${.96 * kr})`; ctx.fillRect(0, 0, W, H); ctx.restore(); }
}
// Yusuf'un govdesi + iki kol + bilek ipi, (x,y) dugum
function a5_bilekler(x, y, t, lt) { const sk = '#c98f63', sh = '#9d6640', nf = Math.sin(t * 2.1) * 4, sik = ss(1.7, 2.3, lt) + .12 * Math.sin(t * 5); ctx.save(); ctx.translate(x, y + nf);
  // govde: yirtik gomlek, ip kemer
  cel(P_smooth([[-640, -760], [640, -760], [690, -200], [640, 520], [-640, 520], [-690, -200]], .3), PAL.komur, PAL.komurSh, 120, 0, { shade: () => { for (const [a, b, d] of [[-440, -330, -60], [-250, -200, 30], [250, 220, -40], [440, 350, 60]]) line([[a, -760], [b, -320], [b + d, 120], [a, 520]], 5, rgba(OL, .5)); for (const [a, b] of [[[-520, -120], [-440, -80]], [[420, 260], [500, 236]]]) line([a, [(a[0] + b[0]) / 2, a[1] + 34], b], 5, rgba(OL, .6)); } });
  cel(P_poly([[-700, -86], [700, -86], [700, -2], [-700, -2]]), '#4a3626', '#33251a', 0, -26); for (let i = -12; i <= 12; i++) line([[i * 58 - 16, -84], [i * 58 + 16, -4]], 3, rgba(OL, .4), false);
  { const g = ctx.createRadialGradient(-20, 110, 60, -20, 110, 420); g.addColorStop(0, 'rgba(16,6,4,.55)'); g.addColorStop(.5, 'rgba(16,6,4,.34)'); g.addColorStop(1, 'rgba(16,6,4,0)'); ctx.fillStyle = g; ctx.fillRect(-460, -330, 880, 860); }
  for (const sg of [-1, 1]) { const z = sg < 0 ? 30 : -30;      // isik sagdan: golge hep solda
    ctx.save(); ctx.scale(sg, 1); a5_elSarkik(z / 2, sk, sh, sik, sg, t);
    cel(P_smooth([[330, -660], [590, -540], [276, -150], [196, 44], [22, 44], [34, -128]], .35), sk, sh, z, 0, { shade: () => { line([[330, -470], [206, -230], [120, -60]], 4, rgba(OL, .28)); line([[410, -450], [260, -200]], 4, rgba(OL, .2)); line([[250, -330], [190, -190]], 3.4, rgba(OL, .18)); } });
    cel(P_smooth([[300, -780], [730, -660], [600, -440], [500, -404], [420, -430], [340, -486], [270, -580]], .3), PAL.komur, PAL.komurSh, z * 1.3, 0); line([[326, -500], [430, -440], [590, -452]], 4, rgba(OL, .5)); ctx.restore(); }
  // ip: bes tur, ucu kollarin arkasina doner
  for (let i = 0; i < 5; i++) { const yy = -110 + i * 34, xe = lerp(244, 190, i / 4); a5_ip([[-xe, yy - 13], [-xe + 34, yy - 2], [-110, yy + 10], [0, yy + 16], [110, yy + 9], [xe - 34, yy - 3], [xe, yy - 14]], 37); }
  for (const q of [-18, 18]) a5_ip([[q, -138], [q * 1.4, -50], [q, 66]], 34);
  const uc = Math.sin(t * 1.6) * 7; a5_ip([[-12, 0], [-96, 64], [-142, 160], [-118 + uc, 262]], 29, { sacak: true }); a5_ip([[16, 4], [60, 90], [26, 190], [52 + uc, 292]], 29, { sacak: true });
  a5_ip([[-52, -26], [-14, -60], [42, -46], [54, -2], [12, 28], [-40, 16], [-52, -26]], 37); a5_ip([[-34, 10], [4, -16], [38, -34]], 35);
  // bicak degince kopan bir iki lif
  const kp = eo((lt - 1.42) / .4); if (kp > 0) for (let i = 0; i < 5; i++) { const a = -.9 + i * .42, r = 34 * kp * (.7 + .5 * hash(i + 53)); line([[46, -14], [46 + Math.cos(a) * r * .6, -14 + Math.sin(a) * r * .4 - 6], [46 + Math.cos(a) * r, -14 + Math.sin(a) * r]], 3.4, i % 2 ? '#97713c' : '#e6c68c'); }
  ctx.restore(); }
// izleyicinin (Alparslan'in) bicakli eli; (x,y) bicagin ucu
function a5_bicakEl(x, y, t, lt) { const sk = '#dba274', sh = '#b77a4e'; ctx.save(); ctx.translate(x, y); ctx.rotate(.60);
  cel(P_smooth([[0, 0], [96, -36], [236, -44], [268, -36], [268, 30], [150, 27]], .35), PAL.celikHi, PAL.celikSh, 0, -24, { lw: 5 }); line([[46, -10], [244, -20]], 3, rgba(OL, .35)); { const g = (lt * .45 + .1) % 1; parilti(lerp(60, 196, g), -22, 66, g); }
  cel(P_seg([284, -4], [700, 0], 58, 66, 12), PAL.turkuazSh, '#114b47', 0, -14); cel(P_rr(262, -58, 28, 110, 10), PAL.altin, PAL.altinSh, 0, -24); cel(P_rr(292, -40, 14, 74, 5), PAL.altin, PAL.altinSh, 0, -18, { lw: 3.4 });
  cel(P_smooth([[880, -200], [1560, -290], [1560, 370], [880, 214]], .2), PAL.kizil, PAL.kizilSh, 0, -60, { shade: () => { line([[1060, -210], [1110, -40], [1080, 160]], 5, rgba(OL, .4)); } }); cel(P_rr(868, -196, 60, 404, 12), PAL.altin, PAL.altinSh, 0, -60); cel(P_seg([616, 0], [880, 6], 214, 296, 18), PAL.celik, PAL.celikSh, 0, -64); for (const q of [650, 812]) cel(P_rr(q, -140, 30, 286, 8), PAL.altin, PAL.altinSh, 0, -40);
  cel(P_smooth([[336, -84], [430, -112], [560, -104], [656, -78], [660, 92], [540, 120], [400, 104], [336, 60]], .45), sk, sh, 0, -30, { shade: () => { line([[600, -60], [560, -30]], 3.4, rgba(OL, .3)); } });
  for (let i = 3; i >= 0; i--) { const b = i * 57, s = Math.sin(t * 1.4 + i) * 1.5; cel(P_limb([366 + b, -72], [348 + b, 8], 33, 31), sk, sh, -4, -14); cel(P_limb([348 + b, 6], [368 + b, 66 + s], 31, 26), sk, sh, -4, -14); }
  cel(P_limb([500, -96], [400, -92], 36, 32), sk, sh, 0, -14); cel(P_limb([402, -92], [312, -58], 31, 25), sk, sh, 0, -13); cel(P_ell(306, -60, 15, 11, -.35), '#f0cfa8', '#d5a67c', 0, -4, { lw: 3 }); ctx.restore(); }

function a5_sarim(g, f, w, nf = 0) { const kenar = (A, sg) => { const p = kAt(A.S, A.E, f), r = lerp(43, 34, f) + 2, n = [sg * A.d1[1], -sg * A.d1[0]]; return [[p[0] + n[0] * r, p[1] + n[1] * r - 7], [p[0] + n[0] * r * .55, p[1] + n[1] * r * .55 + 3], [p[0] - n[0] * r * .7, p[1] - n[1] * r * .7 + 9]]; }, L = kenar(g.AL, -1), R = kenar(g.AR, 1), my = (L[2][1] + R[2][1]) / 2 + 6 + nf;
  a5_ip([L[0], L[1], L[2], [0, my], R[2], R[1], R[0]], w, { uc: 'butt' }); }
const a5_karKol = (a, b, k) => ({ ab: lerp(a.ab, b.ab, k), bend: lerp(a.bend, b.bend, k) });

function a5_ok2(x, y) { ctx.save(); ctx.translate(x, y); ctx.rotate(.02); a5_ok(230, 1.2, { t: 0 }); ctx.restore(); }
function a5_hancerYer(lt, at, hx, hy, fn) { ctx.save(); ctx.translate(hx, hy); ctx.rotate(-.34 - .06 * at); olcek(.9, () => { ctx.translate(0, -505); const G = kolGeo(-1, a5_hancerKol(lt, at), 1.05); ctx.translate(G.B[0] + G.d2[0] * 24, G.B[1] + G.d2[1] * 24); ctx.rotate(Math.atan2(G.d2[1], G.d2[0]) - Math.PI / 2 + lerp(.75, .35, at)); fn(); }); ctx.restore(); }
function a5_tac(yat, t) {
  const R = 84, e = .17;
  for (const sg of [-1, 1]) for (let i = 0; i < 6; i++) { const u = i / 5, a = [sg * (R - 3), 2 + i * 15], b = [sg * (R + 4 + u * 44), 4 + Math.sin(u * 1.6) * 15 + (i === 5 ? 1 : 0)], p = kAt(a, b, yat); ink(P_ell(p[0] + (1 - yat) * Math.sin(t * 5 + i * .6) * i * 1.3, p[1], 6.6, 6.6), i === 5 ? '#b3263b' : '#fbf7ef', { lw: 2.4 }); }
  cel(P_smooth([[-72, -40], [-64, -84], [-38, -110], [0, -118], [38, -110], [64, -84], [72, -40]], .5), '#8a2f7a', '#5f1d55', 18, 0, { shade: () => { for (const x of [-34, 0, 34]) line([[x * .5, -116], [x, -40]], 2.6, rgba(OL, .35)); } });
  const alt = []; for (let i = 0; i <= 16; i++) { const a = Math.PI - i / 16 * Math.PI; alt.push([Math.cos(a) * R, Math.sin(a) * R * e]); }
  const go = P_poly([...alt, [90, -64], [60, -46], [50, -50], [30, -96], [12, -52], [0, -46], [-12, -52], [-30, -96], [-50, -50], [-60, -46], [-90, -64]]); cel(go, PAL.altin, PAL.altinSh, 20, 0, { shade: () => { ctx.fillStyle = PAL.altinHi; smooth([[34, -30], [40, -72], [47, -46], [52, 6], [40, 8]], true, .3); ctx.fill(); } });
  for (const [dy, c] of [[-4, PAL.altinHi], [-32, PAL.altinSh]]) { const P = []; for (let i = 0; i <= 16; i++) { const a = Math.PI - i / 16 * Math.PI; P.push([Math.cos(a) * (R - 1), Math.sin(a) * R * e + dy]); } line(P, 4, c); }
  for (const [x, y] of [[-90, -66], [-30, -99], [30, -99], [90, -66]]) ink(P_ell(x, y, 7, 7), '#fbf7ef', { lw: 2.6 });
  for (const [a, c2, r] of [[-.95, '#b3263b', 9], [-.48, '#2f7fa8', 10], [0, '#b3263b', 13], [.48, '#2f7fa8', 10], [.95, '#b3263b', 9]]) { const x = Math.sin(a) * R, y = -18 + Math.cos(a) * R * e, w = r * (.45 + .55 * Math.cos(a)); ink(P_ell(x, y, w + 3.5, r + 3.5), PAL.altinHi, { lw: 2.4 }); cel(P_ell(x, y, w, r), c2, mixc(c2, '#000000', .35), 3, -2, { lw: 2.4 }); ctx.fillStyle = 'rgba(255,255,255,.75)'; ctx.beginPath(); ctx.arc(x + w * .3, y - r * .35, r * .2, 0, TAU); ctx.fill(); }
  for (const [w, c2] of [[11, OL], [5, PAL.altinHi]]) { line([[0, -54], [0, -146]], w, c2, false); line([[-17, -122], [17, -122]], w, c2, false); }
}

function a5_elSarkik(z, sk, sh, k, sg, t) { const e = 5 * k, L = (a, b, r1, r2) => cel(P_limb(a, b, r1, r2), sk, sh, z * .7, -4);
  ctx.save(); ctx.translate(6, 0);
  L([150, 214], [84, 268 - e], 25, 22); L([84, 268 - e], [44, 236 - e], 21, 18);                    // yuzuk + serce, arkada
  cel(P_smooth([[14, 20], [190, 20], [208, 92], [212, 158], [190, 208], [134, 226], [66, 214], [22, 176], [10, 100]], .45), sk, sh, z, 0, { shade: () => { line([[150, 60], [164, 120], [168, 176]], 3.6, rgba(OL, .24)); line([[110, 60], [120, 110]], 3.2, rgba(OL, .18)); } });
  L([184, 166], [160, 246 - e], 34, 29); L([158, 246 - e], [78, 262 - e * 1.4], 29, 24); line([[170, 226 - e], [184, 236 - e]], 3, rgba(OL, .4)); line([[118, 238 - e], [122, 252 - e]], 3, rgba(OL, .35));   // isaret parmagi
  L([70, 62], [52, 158], 37, 30); L([52, 158], [80, 226 - e], 29, 23); line([[34, 150], [48, 146]], 3, rgba(OL, .4)); cel(P_ell(84, 226 - e, 12, 16, -.35), '#edc8a4', '#cf9f78', 3, 0, { lw: 3 });   // basparmak + tirnak
  ctx.restore(); }
