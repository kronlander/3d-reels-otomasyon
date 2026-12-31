// a4_esir.js : c32–c41 (51.86–68.91) esir imparator, af, Ceyhun, gurur.
// Cadir plani (c32–c38 hep ayni): taht + Alparslan SOLDA, vezir tahtin hemen saginda, kapi ve perde EN SAGDA. Alparslan her cekimde solda, imparator sagda.
// Yon: ayna (yon −1) yok; fx + bak + don ile bakilir. Romen'in taci yamuk: kask:false + a4_tac().

// ═══ yardimcilar ═══
const a4_yerel = (lt, t) => i => kel(i) - (t - lt);
const a4_L2 = (A, B, k) => [lerp(A[0], B[0], k), lerp(A[1], B[1], k)];
// anahtar kareler: K = [[zaman, deger | [x,y]], …], araya yumusak gecis
function a4_ank(x, K) { if (x <= K[0][0]) return K[0][1]; for (let i = 1; i < K.length; i++) if (x < K[i][0]) { const k = eio((x - K[i - 1][0]) / (K[i][0] - K[i - 1][0])), a = K[i - 1][1], b = K[i][1]; return Array.isArray(a) ? a.map((v, j) => lerp(v, b[j], k)) : lerp(a, b, k); } return K[K.length - 1][1]; }
// iki kol pozu {ab, bend} arasinda gecis
const a4_kar = (A, B, k) => ({ ab: lerp(A.ab, B.ab, k), bend: lerp(A.bend, B.bend, k) });
// agiz oynatma: a…b arasi heceler
const a4_konus = (lt, a, b) => lt < a || lt > b ? 0 : .16 + .7 * Math.abs(Math.sin((lt - a) * 16.5)) * (.65 + .35 * hash(Math.floor((lt - a) * 5.3) + 3));
// govde ↔ dunya
function a4_dunya(o, bx, by) { const P = KISI[o.kim || 'alp'], k = o.s * (P.boy || 1), hop = o.yuru != null ? -Math.abs(Math.cos(o.yuru)) * 14 : 0, X = bx * k, Y = (by - (OTUR_Y[o.otur] || 1000) + hop) * k, c = Math.cos(o.don || 0), s = Math.sin(o.don || 0); return [o.x + X * c - Y * s, o.y + X * s + Y * c]; }
function a4_govde(o, wx, wy) { const P = KISI[o.kim || 'alp'], k = o.s * (P.boy || 1), hop = o.yuru != null ? -Math.abs(Math.cos(o.yuru)) * 14 : 0, c = Math.cos(-(o.don || 0)), s = Math.sin(-(o.don || 0)), X = wx - o.x, Y = wy - o.y; return [(X * c - Y * s) / k, (X * s + Y * c) / k + (OTUR_Y[o.otur] || 1000) - hop]; }
// bas uzayi (kisiler.js'teki bas donusumunun aynisi): arka / on icinden cagrilir
function a4_basta(o, t, fn) { const P = KISI[o.kim || 'alp'], br = Math.sin(t * 2.1 + (o.faz || 0)) * .5 + .5, hb = 1.12 * (P.bas || 1); ctx.save(); ctx.translate(0, 206 - br * 2.2); ctx.rotate(o.egik || 0); ctx.scale(hb, hb); ctx.translate(0, -206); fn((o.fx || 0) * 13); ctx.restore(); }

// ── ip ──
function a4_sik(P, n = 8) { const Q = []; const g = i => P[clamp(i, 0, P.length - 1)]; for (let i = 0; i < P.length - 1; i++) { const p0 = g(i - 1), p1 = g(i), p2 = g(i + 1), p3 = g(i + 2), k = 1 / 6; const B = bez(p1, [p1[0] + (p2[0] - p0[0]) * k, p1[1] + (p2[1] - p0[1]) * k], [p2[0] - (p3[0] - p1[0]) * k, p2[1] - (p3[1] - p1[1]) * k], p2, n); Q.push(...(i ? B.slice(1) : B)); } return Q; }
const a4_sark = (a, b, sag, n = 6) => Array.from({ length: n + 1 }, (_, i) => { const k = i / n; return [lerp(a[0], b[0], k), lerp(a[1], b[1], k) + sag * 4 * k * (1 - k)]; });
function a4_ip(P, w = 13) {
  const Q = a4_sik(P); ctx.save(); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  poly(Q, false); ctx.strokeStyle = OL; ctx.lineWidth = w + LW * 2 * LWK; ctx.stroke(); poly(Q, false); ctx.strokeStyle = '#9a7a45'; ctx.lineWidth = w; ctx.stroke();
  ctx.save(); ctx.translate(w * .1, -w * .16); poly(Q, false); ctx.strokeStyle = '#c9a56a'; ctx.lineWidth = w * .62; ctx.stroke(); ctx.restore();
  let d = 0; ctx.strokeStyle = rgba(OL, .5); ctx.lineWidth = Math.max(1.6, w * .15); for (let i = 1; i < Q.length; i++) { const a = Q[i - 1], b = Q[i], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1e-6, ux = (b[0] - a[0]) / l, uy = (b[1] - a[1]) / l; let s = w * .95 - d; while (s < l) { const x = a[0] + ux * s, y = a[1] + uy * s; ctx.beginPath(); ctx.moveTo(x - ux * w * .3 - uy * w * .42, y - uy * w * .3 + ux * w * .42); ctx.lineTo(x + ux * w * .3 + uy * w * .42, y + uy * w * .3 - ux * w * .42); ctx.stroke(); s += w * .95; } d = l - (s - w * .95); }
  ctx.restore();
}
// kit elinin aynisi, ipin USTUNE yeniden cizmek icin (on icinden, govde uzayi)
function a4_el(A, el, ten) { const { B, d2, sg } = A, sk = ten[0], sh = ten[1]; ctx.save(); ctx.translate(B[0] + d2[0] * 24, B[1] + d2[1] * 24); ctx.rotate(Math.atan2(d2[1], d2[0]) - Math.PI / 2);
  if (el === 'avuc') { cel(P_ell(-sg * 26, 6, 9, 20, sg * .7), sk, sh, 3, 0); for (let i = 0; i < 4; i++) cel(P_limb([-17 + i * 11.5, 18], [-19 + i * 13, 44 - Math.abs(i - 1.4) * 5], 7.5, 6.5), sk, sh, 3, 0, { lw: 3.4 }); cel(P_rr(-25, -22, 50, 46, 16), sk, sh, 6, 0); }
  else { cel(P_rr(-27, -26, 54, 54, 18), sk, sh, -8 * sg, 0); for (let i = 0; i < 3; i++) line([[-15 + i * 14, 12], [-15 + i * 14, 25]], 2.4, rgba(OL, .55), false); cel(P_ell(-sg * 23, -2, 10, 16, sg * .3), sk, sh, 3, 0, { lw: 3.4 }); } ctx.restore(); }
// iki bilegin ustune sarilmis ip: once ip, sonra eller. L, R = on({AL, AR})
function a4_bagliEl(L, R, el, w = 15) { a4_bilekIpi(L.B, R.B, w); a4_el(L, el, KISI.romen.ten); a4_el(R, el, KISI.romen.ten); }
// A, B bilek noktalari (govde uzayi)
function a4_bilekIpi(A, B, w = 17) { const m = a4_L2(A, B, .5), dx = B[0] - A[0], dy = B[1] - A[1], L = Math.hypot(dx, dy) || 1, ux = dx / L, uy = dy / L, h = L / 2 + 22; for (let i = -1; i <= 1; i++) { const ox = -uy * i * w * 1.02, oy = ux * i * w * 1.02; a4_ip([[m[0] - ux * h + ox, m[1] - uy * h + oy], [m[0] + ox + uy * 5, m[1] + oy - ux * 5], [m[0] + ux * h + ox, m[1] + uy * h + oy]], w); } cel(P_ell(m[0], m[1], w * 1.25, w * 1.1), '#c9a56a', '#9a7a45', 5, -2, { lw: 3.6 }); line([[m[0] - w * .6, m[1] - w * .5], [m[0], m[1] + 2], [m[0] + w * .6, m[1] - w * .3]], 2.6, rgba(OL, .55)); }

// ── imparatorun yamuk taci + toz (kisi({kask:false, on: () => a4_romenBas(...)}) ) ──
function a4_romenBas(o, t, rot, dy = 0, toz_ = 1) {
  a4_basta(o, t, fx => {
    const f = fx * .35;
    if (toz_ > 0) { ctx.save(); P_smooth(K_BAS, .55)(); ctx.clip(); ctx.fillStyle = `rgba(112,82,52,${.34 * toz_})`; for (const [x, y, a, b, r] of [[-44, 112, 22, 10, .5], [-30, 122, 14, 7, .2], [48, 74, 15, 8, -.6], [22, 58, 18, 6, .1], [54, 116, 10, 6, 0]]) { ctx.beginPath(); ctx.ellipse(x + fx, y, a, b, r, 0, TAU); ctx.fill(); } ctx.restore();
      for (const [x, y, a] of [[-30, 176, .5], [24, 190, -.7], [44, 164, .9]]) line([[x + fx - Math.cos(a) * 11, y - Math.sin(a) * 11], [x + fx + Math.cos(a) * 11, y + Math.sin(a) * 11]], 3.4, '#e2c988', false); }
    const O = [f, 46 + dy], q = p => rot2([p[0] + f, p[1] + dy], O, rot);
    ctx.save(); ctx.translate(O[0], O[1]); ctx.rotate(rot); ctx.translate(-O[0], -O[1]); ctx.translate(f, dy);
    cel(P_smooth([[-72, 48], [-66, 6], [-40, -18], [40, -18], [66, 6], [72, 48]], .3), '#8a2f7a', '#5f1d55', 16, 0);
    cel(P_poly([[-78, 54], [-82, 0], [-46, 16], [-28, -26], [0, 8], [28, -26], [46, 16], [82, 0], [78, 54]]), PAL.altin, PAL.altinSh, 14, 0, { shade: () => { if (toz_ > 0) { ctx.fillStyle = `rgba(112,82,52,${.3 * toz_})`; for (const [x, y, r] of [[-60, 30, 15], [36, 46, 17], [66, 14, 10]]) { ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fill(); } } } });
    line([[0, 8], [0, -44]], 6, OL, false); line([[-13, -28], [13, -28]], 6, OL, false); line([[0, 6], [0, -42]], 3, PAL.altinHi, false); line([[-11, -28], [11, -28]], 3, PAL.altinHi, false);
    for (const [x, col] of [[-54, '#b3263b'], [0, '#2f7fa8'], [54, '#b3263b']]) ink(P_ell(x, 34, 10, 10), col, { lw: 3 });
    ctx.restore();
    for (const sg of [-1, 1]) { const a = q([sg * 80, 52]); for (let i = 0; i < 5; i++) ink(P_ell(a[0] + Math.sin(t * 2.4 + i * .5) * i * 1.1, a[1] + 14 + i * 17, 6.5, 6.5), i === 4 ? '#b3263b' : '#fbf7ef', { lw: 2.4 }); }
  });
}

// ── cadir dekoru ──
function a4_kalkan(x, y, r, col, sh) { cel(P_ell(x, y, r, r), col, sh, r * .22, -r * .12); ctx.strokeStyle = PAL.altin; ctx.lineWidth = r * .1; ctx.beginPath(); ctx.arc(x, y, r * .82, 0, TAU); ctx.stroke(); const P = []; for (let i = 0; i < 16; i++) { const rr = i % 2 ? r * .4 : r * .56, a = i / 16 * TAU + .2; P.push([x + Math.cos(a) * rr, y + Math.sin(a) * rr]); } ink(P_poly(P), PAL.altin, { lw: 3 }); cel(P_ell(x, y, r * .22, r * .22), PAL.celik, PAL.celikSh, 5, -3, { lw: 3.4 }); }
function a4_duvar(x, y, s, tur) { ctx.save(); ctx.translate(x, y); olcek(s, () => {
  if (tur === 'kalkan') { for (const sg of [-1, 1]) { ctx.save(); ctx.rotate(sg * .72); cel(P_rr(-7, -250, 14, 500, 5), PAL.ahsap, PAL.ahsapSh, 5, 0); cel(P_poly([[-17, -246], [0, -322], [17, -246], [0, -232]]), PAL.celikHi, PAL.celikSh, 6, 0); ctx.restore(); } a4_kalkan(0, 0, 118, PAL.kizil, PAL.kizilSh); }
  else { line([[-150, -176], [150, -176]], 13, OL, false); line([[-148, -176], [148, -176]], 6, PAL.ahsapHi, false); cel(P_poly([[-124, -172], [124, -172], [124, 150], [62, 118], [0, 168], [-62, 118], [-124, 150]]), PAL.turkuazSh, '#13554f', 26, 0, { shade: () => { ctx.strokeStyle = PAL.altin; ctx.lineWidth = 7; ctx.strokeRect(-108, -156, 216, 420); yayOk(0, -6, 74); } }); }
}); ctx.restore(); }
function a4_kandil(x, y, s, t) { ctx.save(); ctx.translate(x, -60); ctx.rotate(Math.sin(t * 1.1 + x) * .02); line([[0, -200], [0, y]], 4.5, OL, false); ctx.translate(0, y); olcek(s, () => { for (const sg of [-1, 1]) line([[0, 0], [sg * 46, 66]], 4, OL, false); cel(P_smooth([[-54, 62], [54, 62], [34, 112], [0, 126], [-34, 112]], .3), PAL.altin, PAL.altinSh, 14, 0); flame(0, 62, 44, t, x); }); ctx.restore(); glow(x, y + 0 * s, 170 * s, '#ffcf7a', .3); }
function a4_sandik(x, y, s) { ctx.save(); ctx.translate(x, y); olcek(s, () => { golge(0, 4, 170, .25); cel(P_rr(-150, -118, 300, 118, 8), PAL.ahsap, PAL.ahsapSh, 34, 0); cel(P_smooth([[-156, -116], [-150, -160], [-110, -186], [110, -186], [150, -160], [156, -116]], .3), PAL.ahsapHi, PAL.ahsap, 34, 0); for (const q of [-96, 96]) cel(P_rr(q - 14, -184, 28, 184, 4), PAL.altin, PAL.altinSh, 7, 0); ink(P_rr(-20, -136, 40, 44, 7), PAL.altin); ink(P_ell(0, -114, 6, 8), OL); }); ctx.restore(); }
// gunduz cadiri: kapi en sagda
function a4_cadir(c, t, o = {}) {
  cadirIci(c, t, { zemin: o.z ?? 800, aciklik: o.kapi === undefined ? [1395, 300, 320, (o.z ?? 800) - 300] : o.kapi, hali: o.hali });
  para(c, .75, () => { for (const [x, y, s, tur] of o.duvar || [[960, 268, .74, 'kalkan'], [1240, 262, .6, 'sancak'], [80, 262, .6, 'sancak']]) a4_duvar(x, y, s, tur); });
}
// agir turkuaz perde: xl = sol kenar, sis = arkasinda kipirdayan sey
function a4_perde(xl, ust, alt, t, sis = 0, sy = 640) {
  const ken = (y, d = 1) => xl + Math.sin(y * .006 + t * 1.1) * 8 - d * sis * Math.exp(-Math.pow((y - sy) / 150, 2)), L = []; for (let y = ust; y <= alt; y += 40) L.push([ken(y), y]);
  const B = []; for (let i = 0; i <= 26; i++) B.push([xl + i * 26, alt + Math.sin(i * 1.25) * 9 + 6]);
  cel(P_poly([...L, ...B, [xl + 680, ust]]), PAL.turkuaz, PAL.turkuazSh, 30, 0, { shade: () => {
    for (let i = 0; i < 7; i++) { const x0 = 74 + i * 84, d = Math.max(0, 1 - i * .28), R = L.map(p => [p[0] + (ken(p[1], d) - ken(p[1], 1)) + x0, p[1]]); ctx.fillStyle = PAL.turkuazSh; poly([...R, ...R.map(p => [p[0] + 30 + 8 * Math.sin(p[1] * .01 + i), p[1]]).reverse()]); ctx.fill(); ctx.fillStyle = rgba(PAL.turkuazHi, .5); poly([...R.map(p => [p[0] + 44, p[1]]), ...R.map(p => [p[0] + 54, p[1]]).reverse()]); ctx.fill(); }
    ctx.fillStyle = PAL.altin; poly([...L, ...L.map(p => [p[0] + 26, p[1]]).reverse()]); ctx.fill(); for (const p of L) { ctx.fillStyle = PAL.kizil; poly([[p[0] + 4, p[1]], [p[0] + 13, p[1] - 11], [p[0] + 22, p[1]], [p[0] + 13, p[1] + 11]]); ctx.fill(); }
  } }); line(L.map(p => [p[0] + 26, p[1]]), 3.4, OL, false); for (let i = 0; i < 26; i++) line([[B[i][0] + 8, B[i][1] - 2], [B[i][0] + 6, B[i][1] + 20]], 5, PAL.altin, false);
}

// ═══ c32 · 1.68 sn: celimsiz asker ipi ceke ceke girer, ucundaki perdenin arkasinda ═══
function c32(lt, dur, t) {
  const w = a4_yerel(lt, t), c = camGlide(lt / dur, { x: 928, y: 548, s: 1.045 }, { x: 970, y: 540, s: 1.105 });
  const as = ss(w(112) - .04, w(112) + .34, lt), yr = Math.min(lt, .86), tit = as * Math.sin(t * 31) * 2.2;
  cam(c, () => {
    a4_cadir(c, t, { kapi: [1395, 300, 320, 500], hali: [940, 1180] });
    a4_sandik(150, 850, .8);
    taht(352, 900, .84); golge(352, 906, 260, .22);
    const ilgi = ss(.25, .9, lt);
    kisi({ kim: 'alp', kask: false, x: 352, y: 898, s: .84, t, otur: 'taht', don: .035 * ilgi, kolSol: kolHedef(-1, -168, 442), kolSag: { ...kolHedef(1, lerp(150, 34, ilgi), lerp(430, 236, ilgi)) }, fx: lerp(.3, .85, ilgi), bak: [.9, .1], egik: .05 * ilgi, kas: lerp(.1, .55, ilgi) });
    golge(700, 884, 110, .25);
    kisi({ kim: 'nizam', x: 700, y: 882, s: .73, t, faz: 2, kolSol: kolHedef(-1, -12, 408), kolSag: kolHedef(1, 26, 380), agiz: 'sirit', fx: .7, bak: [.9, lerp(0, .3, ilgi)], kas: .2, egik: .04 * Math.sin(lt * 5) });
    // asker
    const o = { kim: 'celimsiz', x: 1300 - 120 * eo(yr / 1.0) - 26 * as, y: 948, s: .86, t, yuru: lt * 9.2 * (1 - .0 * as), don: -.10 - .13 * as, egik: -.05 - .12 * as, fx: lerp(-.7, -.2, as), bak: [-.8, .1], kas: lerp(.2, .95, as), agiz: as > .3 ? 'sirit' : 'duz', kirp: as > .45 ? Math.max(.55, kirp(t, 3)) : undefined };
    o.yuru = 9.2 * yr; const G = { G: KISI.celimsiz.gen }, hs = [lerp(86, 74, as), 398 - 20 * as], hr = [lerp(286, 268, as), 446 - 22 * as];
    o.kolSol = kolHedef(-1, hs[0], hs[1], G); o.kolSag = kolHedef(1, hr[0], hr[1], { ...G, ters: true });
    const A = a4_dunya(o, hs[0], hs[1]), B = a4_dunya(o, hr[0], hr[1]), U = [1745, 716 + tit];
    golge(o.x + 20, 952, 130, .3);
    a4_ip([[A[0] - 44, A[1] + 96], [A[0] - 34, A[1] + 40], A, B, ...a4_sark(B, U, lerp(74, 3, as) + tit).slice(1)], 13);
    kisi(o);
    toz(o.x + 36, 952, 110, clamp((lt - w(112)) / .8), { n: 5 });
    // cizme ve perde
    ctx.save(); ctx.translate(1690 - 46 * as, 962); ctx.rotate(-.16 - .1 * as); cel(P_smooth([[-6, -96], [70, -96], [66, -30], [70, 2], [-20, 4], [-70, 0], [-84, -20], [-52, -38], [-14, -46]], .35), '#b52c42', '#7a1a2a', 12, -6); line([[-4, -74], [68, -74]], 3, rgba(OL, .55)); ctx.restore();
    toz(1640 - 40 * as, 962, 90, clamp((lt - w(112) - .05) / .8), { n: 5 });
    a4_perde(1676, -80, 946, t, 26 + 60 * as + tit * 2 + 10 * Math.sin(lt * 9), 690);
  });
  specks(32, 26, t, 'dust'); finish(t);
}

// ═══ c33 · 0.92 sn: imparator, yakindan, cok gucenik ═══
function c33(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 950, y: 552, s: 1.02 }, { x: 975, y: 535, s: 1.055 }), gir = eo(lt / .3), kus = eio((lt - .42) / .26);
  cam(c, () => {
    bulanik(9, () => { a4_cadir(c, t, { z: 900, kapi: [1330, 60, 470, 840], hali: null, duvar: [[430, 330, 1.25, 'kalkan']] }); a4_perde(1790, -80, 1200, t); });
    glow(1560, 330, 700, '#fff0c4', .28);
    const o = { kim: 'romen', kask: false, x: 1150 + 110 * (1 - gir), y: 2560, s: 2.28, t, bagli: true, don: .035 * (1 - gir) - .012, egik: lerp(-.05, .10, kus) + .05 * Math.sin(lt * 14) * (1 - gir), fx: lerp(-.75, .7, kus), bak: [lerp(-.95, .1, kus), lerp(.05, -.5, kus)], kas: lerp(1, .75, kus), kirp: lerp(0, .97, eio((lt - .5) / .16)), agiz: 'uzgun', kolSol: { ab: .16, bend: .1 }, kolSag: { ab: .2, bend: .1 } };
    o.on = () => { ctx.save(); ctx.fillStyle = 'rgba(112,82,52,.30)'; for (const [x, y, a, b, r] of [[-84, 300, 34, 16, .6], [70, 392, 30, 14, -.4], [150, 330, 22, 34, .2], [-140, 372, 18, 30, 0]]) { ctx.beginPath(); ctx.ellipse(x, y, a, b, r, 0, TAU); ctx.fill(); } ctx.restore(); a4_romenBas(o, t, lerp(-.2, -.3, gir) + .05 * kus + .03 * Math.sin(lt * 16) * (1 - ss(.2, .7, lt)), 6); const kp = ss(.7, .97, o.kirp); if (kp > 0) a4_basta(o, t, fx => { ctx.save(); ctx.globalAlpha = kp; for (const sg of [-1, 1]) { const x = sg * 32 + fx; cel(P_ell(x, 91, 18, 9), KISI.romen.ten[0], KISI.romen.ten[1], 0, 4, { noStroke: true }); taper([[x - 19, 88], [x - 9, 95], [x + 2, 97], [x + 11, 94], [x + 19, 86]], 6.5, OL, [.2, .2]); line([[x + sg * 14, 92], [x + sg * 21, 97]], 3, OL); } ctx.restore(); }); };
    kisi(o);
    const g = a4_dunya(o, -118, 372); a4_ip([[-160, 742], [300, 868 - 5 * Math.sin(lt * 15)], g], 26);
    for (let i = 0; i < 9; i++) { const h = q => hash(i * 5.1 + q), k = clamp((lt - .40 - h(1) * .12) / .5); if (k > 0 && k < 1) { ctx.fillStyle = `rgba(196,164,116,${.5 * (1 - k)})`; ctx.beginPath(); ctx.arc(o.x - 150 + h(2) * 300 + (h(3) - .5) * 160 * k, 250 + h(4) * 90 - 80 * eo(k), 12 + 26 * k, 0, TAU); ctx.fill(); } }
  });
  specks(33, 18, t, 'dust'); etiket('İMPARATOR', 'evet, gerçekten o', 470, 330, pop(lt, .06, .26), { size: 76 }); finish(t);
}

// ═══ c34 · 0.96 sn: vezirin siritisi donar, Alparslan yavasca ona doner ═══
function c34(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 955, y: 544, s: 1.03 }, { x: 978, y: 537, s: 1.063 }), don = eio((lt - .06) / .5), kac = eio((lt - .42) / .26), sol = eio((lt - .2) / .55);
  cam(c, () => {
    bulanik(8, () => { a4_cadir(c, t, { z: 960, kapi: null, hali: null, duvar: [[1010, 300, 1.0, 'sancak'], [1700, 350, 1.15, 'kalkan']] }); });
    taht(560, 1660, 1.66);
    kisi({ kim: 'alp', kask: false, x: 560, y: 1600, s: 1.62, t, otur: 'taht', don: .02 * don, egik: lerp(.02, .09, don), fx: lerp(-.1, 1.15, don), bak: [lerp(.2, 1, don), lerp(.2, -.35, don)], kas: lerp(.2, .85, don), kolSol: kolHedef(-1, -168, 442), kolSag: kolHedef(1, 168, 442) });
    const o = { kim: 'nizam', x: 1240, y: 1650, s: 1.46, t, faz: 2, don: .03 * sol, egik: lerp(-.03, .07, sol), fx: lerp(-.2, .85, kac), bak: [lerp(-.75, 1, kac), lerp(0, -.35, kac)], kas: lerp(.2, -1, sol), agiz: 'sirit', kirp: lt < .5 ? 0 : undefined, kolSol: kolHedef(-1, -6, 396), kolSag: { ab: lerp(.72, .70, sol), bend: lerp(1.72, -.18, sol), el: 'isaret' } };
    o.on = () => a4_basta(o, t, fx => { const k = clamp((lt - .3) / .6); if (k > 0) { const y = lerp(66, 118, k * k); ink(P_smooth([[57, y - 21], [68, y + 3], [57, y + 14], [46, y + 3]], .5), '#a9dcf0', { lw: 3, shade: () => { ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(60, y + 1, 3.4, 0, TAU); ctx.fill(); } }); } });
    kisi(o);
  });
  specks(34, 18, t, 'dust'); finish(t);
}

// ═══ c35 · 1.44 sn: celimsiz asker, kahraman ═══
function c35(lt, dur, t) {
  const w = a4_yerel(lt, t), c = camGlide(lt / dur, { x: 960, y: 560, s: 1.02 }, { x: 935, y: 535, s: 1.075 }), kab = eback((lt - .02) / .4), vur = ss(w(118) - .16, w(118), lt), G = { G: KISI.celimsiz.gen };
  const g = ctx.createRadialGradient(600, 420, 40, 600, 420, 1500); g.addColorStop(0, '#ffe9a8'); g.addColorStop(.22, '#f7bd5c'); g.addColorStop(.55, '#c9612f'); g.addColorStop(1, '#6d1f1c'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  cam(c, () => {
    para(c, .4, () => huzme(600, 430, 1700, 15, '#fff2c0', .5, t, t * .10));
    para(c, .6, () => { ordu(-200, 2150, 1090, 250, t, { col: '#8c3424', seed: 5, sancak: '#b5432c', sancakAra: 7 }); }); para(c, .8, () => ordu(-200, 2150, 1190, 300, t, { col: '#5e2119', seed: 9 }));
    const o = { kim: 'celimsiz', x: 560, y: 1262, s: 1.22, t, don: lerp(.05, -.02, kab), egik: lerp(.10, -.05, kab) + (lt > w(118) ? .10 * Math.exp(-(lt - w(118)) * 5) * Math.sin((lt - w(118)) * 22) : 0), fx: lerp(lerp(-.2, .35, kab), 0, ss(1.0, 1.25, lt)), bak: a4_ank(lt, [[0, [.35, -.55]], [w(118) + .16, [.35, -.55]], [w(118) + .34, [0, 0]], [dur, [0, 0]]]), kas: lerp(.8, .2, ss(.95, 1.2, lt)), agiz: 'gulus', kolSol: kolHedef(-1, -104, 452, G) };
    const dik = -18 * Math.sin(Math.PI * clamp((lt - w(118) + .22) / .22)); o.kolSag = kolHedef(1, 206, 330 + dik, G);
    o.arka = () => { const s = Math.sin(t * 3) * 14, u = Math.sin(t * 4.1 + 1) * 12; cel(P_smooth([[-66, 246], [66, 246], [70, 420], [20, 560], [-120, 640 + u], [-250, 690 + s], [-390, 640 + u], [-330, 560 + s], [-210, 470 + u], [-110, 360]], .45), PAL.kizil, PAL.kizilSh, 26, -16); line([[-60, 300], [-150, 480], [-330, 620 + u]], 3, rgba(OL, .45)); line([[-20, 320], [-90, 520], [-220, 660 + s]], 3, rgba(OL, .45));
      ctx.save(); ctx.translate(206, 330 + dik); cel(P_rr(-9, -520, 18, 1240, 6), PAL.ahsapHi, PAL.ahsap, 6, 0); cel(P_poly([[-22, -512], [0, -620], [22, -512], [0, -494]]), PAL.celikHi, PAL.celikSh, 8, 0); cel(P_smooth([[-6, -490], [30, -486], [66, -458 + s * .4], [96, -470 + s], [70, -430 + s * .5], [20, -452], [-6, -462]], .4), PAL.turkuaz, PAL.turkuazSh, 5, 3); ctx.restore(); };
    kisi(o);
    const e = a4_dunya(o, 40, -58); parilti(e[0], e[1], 70, clamp((lt - .3) / .5));
    const e2 = a4_dunya(o, 206, -270 + dik); parilti(e2[0], e2[1], 60, clamp((lt - w(118)) / .5));
  });
  specks(35, 30, t, 'ember');
  sadak(1440, 640 + 14 * (1 - eo(lt / .4)), 1.02, t, [{ ad: 'OKUN HİÇ ŞAŞMAZ', k: 1, cizik: 0, fs: 44, px: -150, py: -400 }, { ad: 'ÇELİMSİZ ASKER', k: 1, cizik: eio((lt - w(117)) / .3), alt: ' ', altK: 0, fs: 48, px: 170, py: -200, w: 520 }], { eg: .03 });
  { const kY = clamp((lt - .52) / .26); if (kY > 0) { ctx.save(); ctx.translate(1440, 640 + 14 * (1 - eo(lt / .4))); ctx.rotate(.03 + Math.sin(t * 1.2) * .012); ctx.scale(1.02, 1.02); ctx.translate(170, -200); ctx.rotate(.045 + Math.sin(t * 1.7 + 1) * .02); const e = lerp(1.5, 1, eback(kY)); ctx.translate(0, 37); ctx.scale(e, e); ctx.globalAlpha = clamp(kY * 3); txt('YAKALADI', 0, 0, { font: '900 58px Round', fill: PAL.red, spacing: 2 }); ctx.restore(); } }
  spark(1830, 415, 60, clamp((lt - w(117) - .28) / .35)); finish(t);
}

// ═══ c36 · 2.64 sn: iki hukumdar yuz yuze ═══
function c36(lt, dur, t) {
  const w = a4_yerel(lt, t), c = camGlide(lt / dur, { x: 925, y: 560, s: 1.0 }, { x: 990, y: 535, s: 1.085 });
  cam(c, () => {
    bulanik(8, () => { a4_cadir(c, t, { z: 900, kapi: [1480, 140, 420, 760], hali: null, duvar: [[960, 420, 1.1, 'sancak'], [180, 330, 1.0, 'kalkan']] }); });
    glow(1690, 380, 620, '#fff0c4', .26);
    const h = a4_ank(lt, [[0, [.30, .80]], [w(119) + .10, [.60, 1.12]], [w(120) + .0, [.58, 1.08]], [w(120) + .24, [.78, -2.62]], [w(122) - .10, [.74, -2.60]], [w(123) + .02, [.50, 1.30]], [w(123) + .25, [.40, 1.14]], [w(124) + .3, [.38, 1.24]], [dur, [.36, 1.12]]]);
    const son = eio((lt - w(122)) / .5), ac = a4_konus(lt, w(119), w(121) + .56) || a4_konus(lt, w(122), w(123) + .52);
    const R = { kim: 'romen', kask: false, x: 1440, y: 1752, s: 1.32, t, faz: 4, bagli: true, don: -.05, egik: a4_ank(lt, [[0, -.10], [w(122), -.08], [w(124), .02], [dur, -.04]]), fx: a4_ank(lt, [[0, -.8], [w(123) + .1, -.75], [w(124), -.1], [dur, -.5]]), bak: a4_ank(lt, [[0, [-.95, -.35]], [.16, [-.95, -.35]], [.30, [-.9, .75]], [.62, [-.9, .7]], [.80, [-.95, -.35]], [w(123) + .15, [-.95, -.35]], [w(124) - .05, [.35, -.7]], [dur - .3, [.3, -.7]], [dur, [-.7, -.2]]]), kas: a4_ank(lt, [[0, .7], [w(121), .4], [w(124), -.4], [dur, -.7]]), agiz: 'duz', kolSol: kolHedef(-1, -20, 372), kolSag: kolHedef(1, 22, 352) };
    R.on = ({ AL, AR }) => { a4_ip([[20, 400], [64, 500], [150, 600], [360, 640 + 5 * Math.sin(t * 2)]], 15); a4_bagliEl(AL, AR, 'yumruk'); a4_romenBas(R, t, -.24, 6); };
    kisi(R);
    const A = { kim: 'alp', kask: false, x: 535, y: 1560, s: 1.34, t, don: a4_ank(lt, [[0, .01], [w(121), .015], [w(123), .035], [dur, .025]]), egik: a4_ank(lt, [[0, .02], [w(120), .06], [w(123), .12], [dur, .08]]), fx: .85, bak: [.95, .3], kas: a4_ank(lt, [[0, .35], [w(122), .3], [w(123), -.3], [dur, -.1]]), ac, kolSol: kolHedef(-1, -166, 446), kolSag: { ab: h[0], bend: h[1], el: 'avuc' } };
    kisi(A);
    specks(36, 22, t, 'dust'); const m = a4_dunya(A, 74, 172); balon(['Sen beni yakalasaydın', 'ne yapardın?'], 1090, 178, m[0] + 34, m[1] - 4, pop(lt, w(119)), { size: 58 });
  }); finish(t);
}

// Alparslan'in sirti (omuz ustu cekim, golgede): (x,y) tepe
function a4_sirt(x, y, s, t) { const kd = q => mixc(q, '#1a0d12', .46), br = Math.sin(t * 2.1) * 2; ctx.save(); ctx.translate(x, y); ctx.rotate(.05); olcek(s, () => {
  const pe = P_smooth([[-120, 214], [0, 196], [120, 214], [176, 300], [214, 520], [240, 700], [-240, 700], [-214, 520], [-176, 300]], .4); cel(pe, kd(PAL.kizil), kd(PAL.kizilSh), -40, 0); for (const f of [-.5, .1, .6]) line([[f * 90, 250], [f * 170, 460], [f * 210, 690]], 3, rgba(OL, .6));
  cel(P_seg([-90, 232], [104, 226], 30, 30, 8), kd(PAL.altin), kd(PAL.altinSh), 0, 6);
  for (let i = 1; i >= 0; i--) { const q = i * 34; cel(P_smooth([[78 + q * .4, 262 + q], [86 + q * .4, 222 + q], [128 + q * .5, 204 + q], [178 + q * .4, 226 + q], [196 + q * .3, 276 + q], [138 + q * .3, 292 + q]], .5), kd(i ? PAL.celikSh : PAL.celik), kd(i ? '#5a626c' : PAL.celikSh), -14, 4); } ink(P_ell(142, 244, 10, 10), kd(PAL.altin), { lw: 3 });
  ctx.save(); ctx.translate(0, br); const sac = P_smooth([[-84, 60], [-60, 8], [0, -14], [60, 8], [84, 60], [94, 140], [88, 214], [44, 240], [0, 232], [-44, 240], [-88, 214], [-94, 140]], .45); cel(sac, '#2a1b18', '#150c0b', -18, 0, { shade: () => { for (const f of [-.8, -.45, -.1, .25, .6]) line([[f * 20, -8], [f * 84, 90], [f * 92, 226]], 3, '#4a332b'); } });
  for (const [w, a] of [[9, .5], [4, .8]]) line([[58, 6], [83, 58], [94, 140], [89, 206]], w, rgba('#ffd9a0', a)); ctx.restore(); line([[182, 232], [199, 274], [207, 306]], 5, rgba('#ffe9c4', .8));
}); ctx.restore(); }

// ═══ c37 · 1.34 sn: "Kotuluk." ═══
function c37(lt, dur, t) {
  const w = a4_yerel(lt, t), c = camGlide(lt / dur, { x: 975, y: 550, s: 1.02 }, { x: 1000, y: 530, s: 1.075 });
  const om = a4_ank(lt, [[0, 0], [.10, 0], [.32, 1], [.82, .9], [1.12, 0], [dur, 0]]);
  cam(c, () => {
    bulanik(10, () => { a4_cadir(c, t, { z: 1000, kapi: [1240, -40, 560, 1040], hali: null, duvar: [[760, 330, 1.35, 'kalkan']] }); a4_perde(1810, -80, 1200, t); });
    glow(1520, 300, 760, '#fff0c4', .3);
    const R = { kim: 'romen', kask: false, x: 1190, y: 2215 - 36 * om, s: 1.94, t, faz: 4, bagli: true, don: -.03, egik: lerp(-.05, .07, om), fx: a4_ank(lt, [[0, -.6], [.3, -.5], [.95, -.45], [dur, .3]]), bak: a4_ank(lt, [[0, [-.95, -.2]], [.85, [-.9, -.2]], [1.08, [.7, .25]], [dur, [.75, .3]]]), kas: lerp(-.35, -1, om), agiz: 'uzgun', ac: a4_konus(lt, w(125), w(125) + .58), kolSol: { ...kolHedef(-1, lerp(-22, -46, om), lerp(382, 330, om)), el: 'avuc' }, kolSag: { ...kolHedef(1, lerp(24, 48, om), lerp(372, 322, om)), el: 'avuc' } };
    R.on = ({ AL, AR }) => { a4_bagliEl(AL, AR, 'avuc'); a4_romenBas(R, t, -.24 - .03 * om, 6 - 4 * om); };
    kisi(R);
    const m = a4_dunya(R, -66, 178); balon('Kötülük.', 690, 230, m[0] - 40, m[1] + 4, pop(lt, w(125)), { size: 84 });
    para(c, 1.12, () => a4_sirt(150, 330, 2.15, t));
  });
  specks(37, 18, t, 'dust'); finish(t);
}

// ═══ c38 · 2.04 sn: ipi keser, ayaga kaldirir, tacini duzeltir ═══
const a4_bicak = k => () => { if (k <= .02) return; cel(P_rr(-8, -30, 16, 56, 6), PAL.deri, PAL.deriSh, 5, 0); ctx.save(); ctx.translate(0, 22); ctx.scale(1, k); ctx.translate(0, -22); cel(P_rr(-18, 22, 36, 11, 5), PAL.altin, PAL.altinSh, 0, 4); cel(P_smooth([[-12, 33], [12, 33], [14, 84], [2, 132], [-10, 96]], .3), PAL.celikHi, PAL.celikSh, 8, 0); ctx.restore(); };
// kalkik kol: dirsek disarida, ab 0…π araliginda (kolHedef yukarida −π tarafina atliyor)
function a4_yukari(sg, x, y, G) { const p = kolHedef(sg, x, y, { G, ters: true }); return { ab: p.ab < 0 ? p.ab + TAU : p.ab, bend: p.bend }; }
function c38(lt, dur, t) {
  const w = a4_yerel(lt, t), c = camGlide(lt / dur, { x: 985, y: 562, s: 1.075 }, { x: 1026, y: 532, s: 1.155 });
  const tK = .28, kalk = eio((lt - .58) / .62), tac = eio((lt - 1.40) / .28), sic = ss(w(129) - .15, w(129) + .7, lt), kes = lt >= tK, S = .8, Y = 952;
  cam(c, () => {
    a4_cadir(c, t, { kapi: [1395, 270, 340, 530], hali: [1060, 1250] });
    huzme(1760, -120, 2100, 7, '#ffe2a0', .14 + .26 * sic, t, Math.PI * .58, Math.PI * .40); glow(1560, 480, 900, '#ffd890', .12 + .22 * sic);
    a4_kandil(716, 176, .62, t);
    taht(300, 888, .76);
    const inan = ss(w(129), w(129) + .3, lt);
    golge(560, 886, 100, .22); kisi({ kim: 'nizam', x: 560, y: 884, s: .68, t, faz: 2, saskin: inan > .5, kas: lerp(.3, -1, inan), agiz: inan > .3 ? 'acik' : 'duz', fx: .6, bak: [.8, .1], egik: -.05 * inan, kolSol: { ...a4_kar(kolHedef(-1, -20, 400), a4_yukari(-1, -30, 2, .96), inan), el: 'avuc' }, kolSag: { ...a4_kar(kolHedef(1, 24, 384), a4_yukari(1, 62, 158, .96), eio((lt - w(129) - .12) / .34)), el: 'avuc' } });
    // asker arkada, elinde bosalan ip
    const As = { kim: 'celimsiz', x: 1640, y: 900, s: .74, t, faz: 1, fx: -.6, bak: [-.7, kes ? .7 : 0], kas: kes ? -.7 : .4, egik: kes ? -.08 : 0 }, G = { G: KISI.celimsiz.gen }; As.kolSol = kolHedef(-1, -190, 420, { ...G, ters: true }); As.kolSag = kolHedef(1, -60, 440, G); golge(1640, 902, 90, .22);
    // imparator
    const E = { kim: 'romen', kask: false, x: 1240, y: Y + 215 * S * (1 - kalk), s: S, t, faz: 4, don: -.05 * (1 - kalk), egik: lerp(-.14, -.02, kalk), fx: -.75, bak: [-.9, lerp(-.55, -.05, kalk)], kas: a4_ank(lt, [[0, .2], [tK, .2], [.55, -.9], [1.5, -.8], [dur, -.5]]), agiz: tac > .6 ? 'gulus' : 'duz', bagli: !kes };
    const bilek = [-206, 284], hL = a4_ank(lt, [[0, bilek], [tK, bilek], [.60, [-150, 350]], [1.15, [-20, 372]], [1.6, [6, 338]], [dur, [8, 334]]]), hR = a4_ank(lt, [[0, [-150, 304]], [tK, [-150, 304]], [.60, [10, 380]], [1.15, [84, 452]], [dur, [96, 440]]]);
    E.kolSol = { ...kolHedef(-1, hL[0], hL[1], { ters: hL[0] < -130 }), el: kes ? 'avuc' : 'yumruk' }; E.kolSag = { ...kolHedef(1, hR[0], hR[1]), el: kes ? 'avuc' : 'yumruk' };
    E.on = ({ AL, AR }) => { if (!kes) a4_bagliEl(AL, AR, 'yumruk', 14); a4_romenBas(E, t, lerp(-.27, 0, tac), 5 * (1 - tac), 1 - .3 * tac); };
    const kn = a4_dunya(E, -178, 300), el = a4_dunya(As, -190, 420);
    if (!kes) a4_ip([kn, ...a4_sark(kn, el, 60).slice(1)], 11);
    kisi(As);
    golge(1240, Y + 4, 190, .3);
    ctx.save(); ctx.beginPath(); ctx.rect(-2000, -2000, 6000, 2000 + Y + 6); ctx.clip(); kisi(E); ctx.restore();
    if (kalk < 1) { const q = 1 - kalk; ctx.save(); ctx.translate(1240, Y + 8); ctx.scale(lerp(.5, 1, q), q); cel(P_smooth([[-190, 0], [-168, -34], [-96, -62], [0, -70], [96, -62], [168, -34], [190, 0], [90, 14], [-90, 14]], .45), PAL.mor, PAL.morSh, 40, -8, { shade: () => { ctx.strokeStyle = PAL.altin; ctx.lineWidth = 16; smooth([[-190, -4], [-90, 6], [0, 8], [90, 6], [190, -4]], false); ctx.stroke(); } }); ctx.restore(); }
    // kopan ipler
    if (kes) { const T = lt - tK, dus = (x, y, L, a, v, i) => { const yy = Math.min(Y - 4 - i * 7, y - 60 * T + 1500 * T * T), yer = yy >= Y - 5 - i * 7, aa = yer ? (i % 2 ? .08 : -.1) : a + v * T; const p = [x + v * 26 * Math.min(T, .6), yy]; a4_ip([[p[0] - Math.cos(aa) * L, p[1] - Math.sin(aa) * L], [p[0], p[1] + (yer ? -4 : 9)], [p[0] + Math.cos(aa) * L, p[1] + Math.sin(aa) * L]], 11); };
      dus(1090, 630, 42, .3, -3, 0); dus(1130, 640, 34, -.5, 4, 1); dus(1240, 690, 70, .05, -1.6, 2); dus(1236, 735, 66, -.05, 2.2, 1);
      const el2 = a4_dunya(As, -190, 420); a4_ip([el2, [el2[0] - 16, el2[1] + 60], [el2[0] - 40 - 60 * eo(T / .5), Math.min(905, el2[1] + 240 * T + 60)], [lerp(kn[0], el2[0] - 210, eo(T / .5)), Math.min(910, lerp(kn[1], 1100, eio(T / .5)))]], 10); }
    // Alparslan
    const A = { kim: 'alp', kask: false, x: 900, y: Y, s: S, t, don: a4_ank(lt, [[0, .05], [tK, .04], [1.05, .015], [1.5, .03], [dur, .015]]), egik: a4_ank(lt, [[0, .16], [.5, .12], [1.0, .04], [1.4, -.02], [dur, .03]]), fx: .85, bak: a4_ank(lt, [[0, [.9, .8]], [tK, [.9, .8]], [1.1, [.95, 0]], [1.3, [.95, -.4]], [dur, [.95, 0]]]), kas: a4_ank(lt, [[0, .5], [.9, 0], [dur, -.25]]), agiz: lt > .9 ? 'gulus' : 'duz' };
    // tek kol: ipi asagidan yukari keser → bicagi kusagina sokar → dirseginden kaldirir → taci duzeltir → omzuna koyar
    const dirsek = a4_dunya(E, -158, 424), tacN = a4_dunya(E, -78, 26), omuz = a4_dunya(E, -128, 262), alt = a4_dunya(E, -224, 404), ust = a4_dunya(E, -226, 318), kus = a4_dunya(A, 98, 470);
    const hd = a4_ank(lt, [[0, alt], [.13, [alt[0], alt[1] + 12]], [tK + .03, ust], [.50, kus], [.55, kus], [.74, dirsek], [1.18, dirsek], [1.38, tacN], [1.70, tacN], [1.95, omuz], [dur, omuz]]), gs = a4_govde(A, hd[0], hd[1]), bk = 1 - ss(.42, .54, lt);
    A.kolSag = { ...kolHedef(1, gs[0], gs[1], { ters: true }), el: lt < .58 ? 'yumruk' : 'avuc' }; { const a2 = A.kolSag.ab + A.kolSag.bend, an = Math.atan2(Math.cos(a2), Math.sin(a2)) - Math.PI / 2, yon = a4_ank(lt, [[0, Math.PI + .12], [tK, Math.PI - .15], [.44, .1], [1, .1]]); A.kolSag.esya = () => { ctx.save(); ctx.rotate(yon - an - A.don); a4_bicak(bk)(); ctx.restore(); }; }
    A.kolSol = kolHedef(-1, -166, 446);
    golge(900, Y + 4, 170, .3); kisi(A);
    const kp = a4_dunya(E, -206, 290); parilti(kp[0], kp[1], 90, clamp((lt - tK + .05) / .3)); const tp = a4_dunya(E, 40, -10); parilti(tp[0], tp[1], 90, clamp((lt - 1.60) / .44), '#fff6d0');
  });
  specks(38, 30, t, 'dust', { col: '#ffe9b8' }); finish(t, { vig: .36 });
}

// ═══ c39 · 1.02 sn: gok carki doner, mevsimler gecer, 1071 → 1072 ═══
function a4_agac(x, y, s, t, L, col, sh, kar) { ctx.save(); ctx.translate(x, y); olcek(s, () => {
  golge(0, 4, 190, .25); cel(P_smooth([[-34, 4], [-20, -130], [-26, -250], [-6, -300], [20, -250], [16, -130], [38, 4]], .4), PAL.ahsap, PAL.ahsapSh, 14, 0);
  const D = [[[-10, -210], [-90, -300], [-160, -350]], [[8, -220], [80, -320], [150, -350]], [[0, -280], [-20, -380], [-50, -470]], [[6, -280], [40, -390], [80, -450]], [[-90, -300], [-110, -370], [-100, -420]], [[80, -320], [130, -300], [190, -300]]];
  for (const d of D) { taper(d, 30, OL, [.02, .7]); taper(d, 20, PAL.ahsap, [.02, .7]); }
  if (kar > .02) for (const d of D) { ctx.save(); ctx.translate(0, -8); taper(d, 11 * kar, '#f4f8ff', [.2, .5]); ctx.restore(); }
  if (L > .02) for (const [px, py, r] of [[-120, -340, 92], [120, -340, 96], [-60, -440, 96], [66, -440, 98], [0, -350, 104], [0, -500, 82]]) cel(P_ell(px + Math.sin(t * 2 + px) * 4, py, r * L, r * .86 * L), col, sh, 24 * L, -14 * L);
}); ctx.restore(); }
function c39(lt, dur, t) {
  const k = clamp(lt / dur), c = camGlide(k, { x: 968, y: 552, s: 1.055 }, { x: 990, y: 540, s: 1.095 }), m = lerp(.15, 4.1, k), u = 770;
  const th = 2.25 - (TAU * 1.0 + 1.35) * (k < .5 ? lerp(k, 2 * k * k, .35) : lerp(k, 1 - 2 * (1 - k) * (1 - k), .35)), gun = clamp(Math.sin(th) * 2.2 + .35);
  const kis = ss(1.35, 1.8, m) * (1 - ss(2.45, 2.95, m)), guz = ss(.35, .9, m) * (1 - ss(1.4, 1.8, m)), bah = ss(2.6, 3.1, m) * (1 - ss(3.7, 4.2, m));
  const kar3 = (a, g, k2, b) => mixc(mixc(m > 2.7 ? '#93ad58' : mixc(a, g, m > 1.8 ? 1 : guz), k2, kis), b, bah), cim = kar3('#b7a867', '#b87a3a', '#e8eef5', '#8db45c'), cimK = kar3('#8f8248', '#8a5426', '#b9c8da', '#5f8a3e');
  cam(c, () => {
    para(c, .15, () => { const cx = 960, cy = 800, g = ctx.createConicGradient(-th, cx, cy); for (const [p, col] of [[0, '#8fcbee'], [.17, '#a6d6ea'], [.235, '#f6c07a'], [.285, '#c4627a'], [.34, '#33306a'], [.42, '#131f4c'], [.5, '#1f3264'], [.58, '#131f4c'], [.66, '#3a3a78'], [.715, '#d98a9a'], [.765, '#f8d6a0'], [.83, '#a6d6ea'], [1, '#8fcbee']]) g.addColorStop(p, col); ctx.fillStyle = g; ctx.fillRect(-600, -500, W + 1200, 1500);
      const pol = (a, r) => [cx + Math.cos(a) * r * 1.62, cy - Math.sin(a) * r];
      for (let i = 0; i < 90; i++) { const h = q => hash(i * 4.9 + q), p = pol(th + Math.PI + (h(1) - .5) * 2.1, 140 + h(2) * 800); ctx.fillStyle = `rgba(255,250,230,${.4 + .5 * h(3)})`; ctx.beginPath(); ctx.arc(p[0], p[1], 1.6 + h(4) * 2.6, 0, TAU); ctx.fill(); }
      const gs = pol(th, 405); huzme(gs[0], gs[1], 900, 10, '#fff6d8', .22, t); for (const [q, a] of [[2.6, .16], [1.6, .28]]) { ctx.fillStyle = rgba('#fff2c4', a); ctx.beginPath(); ctx.arc(gs[0], gs[1], 74 * q, 0, TAU); ctx.fill(); } ink(P_ell(gs[0], gs[1], 74, 74), '#ffe9a0', { lw: 4 });
      const ay = pol(th + Math.PI, 405); for (const [q, a] of [[2.6, .10], [1.6, .16]]) { ctx.fillStyle = rgba('#dfe6ff', a); ctx.beginPath(); ctx.arc(ay[0], ay[1], 64 * q, 0, TAU); ctx.fill(); } ink(P_ell(ay[0], ay[1], 64, 64), '#f3efdc', { lw: 4, shade: () => { ctx.fillStyle = 'rgba(190,186,170,.6)'; for (const [a, b, r] of [[-22, -16, 15], [24, 12, 11], [-6, 30, 9]]) { ctx.beginPath(); ctx.arc(ay[0] + a, ay[1] + b, r, 0, TAU); ctx.fill(); } } });
      ctx.save(); ctx.strokeStyle = 'rgba(255,244,214,.35)'; ctx.lineWidth = 3; ctx.setLineDash([4, 22]); ctx.beginPath(); ctx.ellipse(cx, cy, 405 * 1.62, 405, 0, Math.PI, TAU); ctx.stroke(); ctx.restore(); });
    para(c, .35, () => { for (const [x, ww, h, l] of [[60, 760, 280, 40], [560, 900, 380, -50], [1290, 860, 320, 50], [1880, 900, 390, -40]]) mountain(x, u + 8, ww, h, mixc('#8f9fb8', '#b7c6dc', kis), mixc('#aebbd0', '#e6eef8', kis), { lean: l, snow: '#f6f9ff' }); });
    para(c, .6, () => { ctx.fillStyle = mixc(cimK, '#8f9fb8', .35); smooth([[-700, u + 40], [-200, u - 30], [300, u + 6], [800, u - 34], [1300, u + 2], [1800, u - 40], [2400, u + 10], [2600, u + 300], [-700, u + 300]], true, .5); ctx.fill(); });
    ctx.fillStyle = cim; ctx.fillRect(-900, u + 10, W + 1800, 1200); ctx.strokeStyle = OL; ctx.lineWidth = LW * LWK; ctx.beginPath(); ctx.moveTo(-900, u + 10); ctx.lineTo(W + 900, u + 10); ctx.stroke(); ctx.fillStyle = vgrad(u + 10, H + 200, [[0, rgba(cimK, 0)], [1, rgba(cimK, .95)]]); ctx.fillRect(-900, u + 10, W + 1800, 1200);
    for (let i = 0; i < 46; i++) { const h = q => hash(i * 3.3 + q), y = u + 50 + Math.pow(h(1), .8) * 330, x = -200 + h(2) * 2300, s = .5 + (y - u) / 380, sw = Math.sin(t * 1.6 + x * .01) * 5 * s; for (const d of [-7, 0, 7]) taper([[x + d * s * .5, y], [x + d * s + sw * .5, y - 13 * s], [x + d * 1.5 * s + sw, y - (24 - 12 * kis) * s]], 5 * s, cimK, [.02, .6]); if (bah > .05 && i % 2) ink(P_ell(x + sw, y - 24 * s, 8 * s * bah, 8 * s * bah), i % 3 ? '#e8574a' : '#f7d66a', { lw: 2.4 }); }
    yurt(690, 940, 1.18, t, 1);
    if (kis > .02) { ctx.save(); ctx.translate(690, 940); olcek(1.18, () => { cel(P_smooth([[-318, -178], [-200, -296 - 22 * kis], [-52, -356 - 20 * kis], [52, -356 - 20 * kis], [200, -296 - 22 * kis], [318, -178], [250, -178 - 40 * (1 - kis)], [170, -210], [90, -186 - 50 * (1 - kis)], [0, -222], [-90, -190 - 50 * (1 - kis)], [-180, -214], [-250, -176 - 40 * (1 - kis)]], .35), '#f6f9ff', '#c5d3e6', 60, 0); }); ctx.restore(); }
    const yap = clamp(1 - ss(1.2, 1.7, m) + ss(2.7, 3.4, m)); a4_agac(1420, 930, 1.05, t, yap, m > 2.4 ? '#e9a0b4' : kar3('#7f9a45', '#d9822f', '#d9822f', '#e9a0b4'), m > 2.4 ? '#c06f8a' : kar3('#5c7431', '#a8551c', '#a8551c', '#c06f8a'), kis);
    if (guz > .05) for (let i = 0; i < 30; i++) { const h = q => hash(i * 6.1 + q), ph = (h(1) + lt * 1.3) % 1, x = 1420 + (h(2) - .5) * 420 - ph * 160, y = 420 + ph * 520; ctx.save(); ctx.translate(x, y); ctx.rotate(t * 5 + i); ctx.globalAlpha = guz; ink(P_ell(0, 0, 13, 7), i % 2 ? '#d9822f' : '#c9512a', { lw: 2.4 }); ctx.restore(); }
    ctx.fillStyle = vgrad(300, 780, [[0, 'rgba(16,20,62,0)'], [1, `rgba(16,20,62,${.5 * (1 - gun)})`]]); ctx.fillRect(-900, 300, W + 1800, 1500);
    if (gun < .6) { ctx.save(); ctx.globalAlpha = 1 - gun; glow(690, 850, 200, '#ffb04a', .9); ctx.restore(); }
    if (kis > .05) { ctx.save(); ctx.globalAlpha = kis; specks(39, 130, lt + 2, 'snow', { speed: 420, size: 7, wind: -60 }); ctx.restore(); }
  });
  // 107[1→2]
  const kd = eback((lt - .10) / .28), sz = 220, y = 200, f = `900 ${sz}px Slab`; ctx.save(); ctx.font = f; const w1 = ctx.measureText('107').width, w2 = ctx.measureText('2').width, x0 = W / 2 - (w1 + w2) / 2, st = { font: f, fill: PAL.altinHi, stroke: OL, sw: 26, shadow: 'rgba(0,0,0,.35)', sdy: 12, align: 'left' };
  txt('107', x0, y, st); ctx.beginPath(); ctx.rect(x0 + w1 - 14, y - sz * .56, w2 + 60, sz * 1.10); ctx.clip(); txt('1', x0 + w1, y - sz * 1.02 * kd, st); txt('2', x0 + w1, y + sz * 1.02 * (1 - kd), st); ctx.restore();
  finish(t);
}

// ═══ c40 · 2.56 sn: Ceyhun, kayiklardan kopru, sonu gelmeyen ordu ═══
// yer duzlemi: birim = insan boyu; a4_pr(X, h, Z) → ekran [x, y, S (px/birim)]. Tahta doseme h = 0, su h = −.3
const a4_K = { UFUK: 312, HC: 1.62, SU: -.3 };
const a4_pr = (X, h, Z) => { const S = 1000 / Z; return [960 + S * X, a4_K.UFUK + S * (a4_K.HC - h), S]; };
let a4_kpr = null;
function a4_kopru() { if (a4_kpr) return a4_kpr; const E = a4_sik([[1560, 322], [1330, 326], [1030, 334], [720, 350], [470, 380], [372, 428], [440, 500], [670, 592], [1000, 700], [1380, 806], [1840, 900], [2450, 985], [3400, 1070]], 40), P = []; let s = 0; for (const [x, y] of E) { const S = (y - a4_K.UFUK) / a4_K.HC, p = { X: (x - 960) / S, Z: 1000 / S, s: 0 }; if (P.length) { const q = P[P.length - 1]; s += Math.hypot(p.X - q.X, p.Z - q.Z); } p.s = s; P.push(p); } return a4_kpr = P; }
// koprude s yolundaki nokta: { X, Z, tx, tz (yon), nx, nz (izleyiciye bakan yan) }
function a4_yer(s) { const P = a4_kopru(); let a = 0, b = P.length - 1; s = clamp(s, 0, P[b].s - .001); while (b - a > 1) { const m = (a + b) >> 1; if (P[m].s <= s) a = m; else b = m; } const p = P[a], q = P[b], k = (s - p.s) / Math.max(1e-6, q.s - p.s), i0 = P[Math.max(0, a - 3)], i1 = P[Math.min(P.length - 1, b + 3)], dx = i1.X - i0.X, dz = i1.Z - i0.Z, L = Math.hypot(dx, dz) || 1; return { X: lerp(p.X, q.X, k), Z: lerp(p.Z, q.Z, k), tx: dx / L, tz: dz / L, nx: dz / L * (dx > 0 ? 1 : 1), nz: -dx / L }; }
// kucuk asker: (x,y) taban, h boy. tip 'on' (bize / yandan) | 'arka' (sirttan)
function a4_er(x, y, h, seed, t, o = {}) {
  const q = k => hash(seed * 7.7 + k), T = o.renk || [[PAL.kizil, PAL.kizilSh], ['#7d5a3c', '#5b3f28'], [PAL.hardal, PAL.hardalSh], [PAL.turkuazSh, '#13554f'], [PAL.lacivert, PAL.lacivertSh]][Math.floor(q(1) * 5)], ph = (o.faz ?? 0) + q(2) * .6, b = Math.abs(Math.sin(ph)) * -2.4;
  ctx.save(); ctx.translate(x, y); olcek(h / 100, () => { const lw = h < 46 ? 2.0 : 2.6, k = { lw };
    if (h > 26) for (const sg of [-1, 1]) { const d = Math.sin(ph) * sg * 5; cel(P_seg([sg * 6, -34], [sg * 6 + d, 0 + Math.min(0, -d * .6)], 10, 9, 3), PAL.deri, PAL.deriSh, 3, 0, k); }
    ctx.translate(0, b);
    if (o.mizrak ?? q(3) > .35) { cel(P_rr(14, -168, 3.6, 160, 1), PAL.ahsap, PAL.ahsapSh, 1, 0, k); cel(P_poly([[11, -166], [15.8, -186], [20.6, -166]]), PAL.celikHi, PAL.celikSh, 2, 0, k); if (o.flama || q(9) > .82) cel(P_poly([[18, -162], [46, -156 + Math.sin(t * 5 + seed) * 3], [18, -144]]), PAL.turkuaz, PAL.turkuazSh, 0, -4, k); }
    cel(P_smooth([[-14, -74], [14, -74], [18, -52], [21, -22], [0, -18], [-21, -22], [-18, -52]], .3), T[0], T[1], 7, 0, k);
    if (h > 40) { if (o.tip === 'arka') { cel(P_seg([10, -76], [-12, -40], 5, 5, 1), PAL.deri, PAL.deriSh, 0, 1, k); if (q(5) > .5) cel(P_seg([4, -78], [-10, -36], 13, 11, 3), PAL.deriHi, PAL.deri, 3, 0, k); } else cel(P_smooth([[-13, -74], [13, -74], [15, -46], [-15, -46]], .3), '#8b9aa7', '#5b6a77', 6, 0, k); }
    cel(P_smooth([[-12, -92], [12, -92], [14, -74], [0, -70], [-14, -74]], .3), '#7d746a', '#57504a', 4, 0, k);
    if (o.tip !== 'arka') { cel(P_ell(1.5, -86, 8.4, 10), '#d49b6d', '#b0744a', 3, 0, k); if (h > 60) { ctx.fillStyle = OL; for (const sx of [-2, 5]) { ctx.beginPath(); ctx.arc(sx + 1, -87, 1.3, 0, TAU); ctx.fill(); } line([[-2, -81], [2, -82.5], [6, -81]], 2, OL); } }
    cel(P_smooth([[-12.5, -90], [-10, -101], [0, -115], [10, -101], [12.5, -90]], .25), PAL.celik, PAL.celikSh, 6, 0, k); if (h > 40) line([[-12.5, -90], [12.5, -90]], 3.4, PAL.altin, false);
    if (o.kalkan ?? q(4) > .5) { const kx = o.tip === 'arka' ? -15 : -8; cel(P_ell(kx, -52, 13, 14), q(6) > .5 ? PAL.kizil : PAL.turkuaz, q(6) > .5 ? PAL.kizilSh : PAL.turkuazSh, 4, -2, k); ink(P_ell(kx, -52, 4, 4.4), PAL.altin, { lw: 1.6 }); }
  }); ctx.restore();
}
function a4_kayik(s, t, yansi) {
  const p = a4_yer(s), q = (a, n, h) => a4_pr(p.X + p.tx * a + p.nx * n, h, p.Z + p.tz * a + p.nz * n), sa = Math.sin(t * 1.4 + s) * .012, v = h => h + sa, SU = a4_K.SU;
  if (p.Z < 1.6) return; const S = 1000 / p.Z, lw = clamp(S / 60, .9, LW);
  for (const n of [-1, 1]) { const hw = .36, a0 = q(-hw, n * .3, v(-.03)), a1 = q(hw, n * .3, v(-.03)), b0 = q(-hw * .82, n * .72, v(-.02)), b1 = q(hw * .82, n * .72, v(-.02)), u = q(0, n * 1.12, v(.10)), w0 = q(-hw * .8, n * .3, SU), w1 = q(hw * .8, n * .3, SU), x0 = q(-hw * .62, n * .70, SU), x1 = q(hw * .62, n * .70, SU), uw = q(0, n * .95, SU);
    if ([u, uw].some(z => !isFinite(z[0]) || z[2] < 0 || z[2] > 3000)) continue;
    if (yansi) { const kucuk = S < 130; const m = (a, nn, h) => q(a, nn, 2 * SU - h); ctx.fillStyle = 'rgba(12,52,62,.42)'; poly([w0, x0, uw, x1, w1, m(hw, n * .3, -.03), m(hw * .82, n * .72, -.02), m(0, n * 1.12, .10), m(-hw * .82, n * .72, -.02), m(-hw, n * .3, -.03)]); ctx.fill(); if (kucuk) { ctx.strokeStyle = 'rgba(235,252,250,.5)'; ctx.lineCap = 'round'; ctx.lineWidth = clamp(S * .012, .8, 3.4); const d = .06 + .04 * Math.sin(t * 3 + s * 2), e = q(-.34, n * (.80 + d), SU), f = q(0, n * (1.0 + d), SU), g = q(.34, n * (.80 + d), SU); poly([e, f, g], false); ctx.lineJoin = 'round'; ctx.stroke(); } continue; }
    for (const [a, b, xx, ww, col, sh] of [[a0, b0, x0, w0, PAL.ahsapSh, '#4d2e18'], [a1, b1, x1, w1, PAL.ahsap, PAL.ahsapSh]]) { const m = z => [lerp(a[0], ww[0], z), lerp(a[1], ww[1], z)], m2 = z => [lerp(b[0], xx[0], z), lerp(b[1], xx[1], z)], m3 = z => [lerp(u[0], uw[0], z), lerp(u[1], uw[1], z)]; ink(P_poly([a, b, u, uw, xx, ww]), col, { lw, shade: () => { ctx.fillStyle = sh; poly([m(.55), m2(.55), m3(.6), uw, xx, ww]); ctx.fill(); if (S > 60) for (const z of [.3, .58]) line([m(z), m2(z), m3(z)], S * .008, rgba(OL, .6), false); } }); }
    ink(P_poly([a0, b0, u, b1, a1]), '#5a3820', { lw }); if (S > 70) { const c0 = q(-hw * .66, n * .62, v(-.05)), c1 = q(hw * .66, n * .62, v(-.05)); line([c0, c1], S * .05, OL, false); line([c0, c1], S * .034, PAL.ahsapHi, false); }
  }
}
function a4_alpS(lt) { let sA = 0; for (const p of a4_kopru()) if (960 + 1000 / p.Z * p.X < 1090 || p.Z > 5) sA = p.s; return sA + .30 * lt; }
// atlilar: i = 0 Alparslan, 1…4 arkasindaki beyler. Dizgin elde (at() dizgini (150, −668)'de biter → govde (197, 500))
function a4_atli(i, lt, t, sade) {
  const AT = [['#f1eadf', '#c3b8a8'], ['#8a8078', '#645b54'], ['#3f2a20', '#291a13'], ['#b98a58', '#8f6438'], ['#5b3a26', '#3d2618']][i], s = a4_alpS(lt) - (i ? 1.85 * i + .1 : 0), n = i ? (i % 2 ? -.16 : .12) : 0, p = a4_yer(s), [x, y, S] = a4_pr(p.X + p.nx * n, 0, p.Z + p.nz * n), q = S / 800 * (i ? 1.0 : 1.22), w = j => kel(j) - (t - lt), ileri = ss(w(138) - .22, w(138) + .10, lt);
  if (!sade) golge(x, y + 2, 420 * q, .3); const dizgin = sg => kolHedef(sg, 190, 486, { ters: sg > 0 });
  const bin = i ? () => kisi({ kim: 'asker', x: 0, y: 0, s: .8, t, faz: i, otur: 'at', fx: .5, bak: [.6, 0], kolSag: dizgin(1), kolSol: kolHedef(-1, -156, 372), arka: () => { ctx.save(); ctx.translate(-156, 380); cel(P_rr(-8, -560, 16, 700, 5), PAL.ahsap, PAL.ahsapSh, 5, 0); if (i % 2) sancak(4, -556, 230, t, { faz: i }); else cel(P_poly([[-17, -556], [0, -640], [17, -556], [0, -542]]), PAL.celikHi, PAL.celikSh, 6, 0); ctx.restore(); } })
    : () => kisi({ kim: 'alp', x: 0, y: 0, s: .84, t, otur: 'at', pelerin: 1.1, fx: lerp(.4, .85, ss(.3, 1.2, lt)), bak: [.95, 0], egik: .02 * Math.sin(lt * 3) - .03 * ileri, kas: .55, kolSol: dizgin(-1), kolSag: { ...a4_kar(kolHedef(1, 158, 452), { ab: 2.22, bend: -.34 }, ileri), el: ileri > .4 ? 'isaret' : 'yumruk' }, onde: 'sol', arka: () => { cel(P_seg([70, 190], [-110, 470], 60, 50, 14), PAL.deri, PAL.deriSh, 10, 0); for (const f of [0, 1, 2]) { ctx.save(); ctx.translate(76 + f * 17, 176 - f * 5); ctx.rotate(.57 + f * .08); cel(P_poly([[-4, 0], [-15, -14], [-15, -62], [0, -48], [15, -62], [15, -14], [4, 0]]), PAL.turkuaz, PAL.turkuazSh, 5, 0, { lw: 3 }); ctx.restore(); } } });
  at({ x, y, s: q, t, faz: lt * 2.5 + s, renk: AT, yele: i ? undefined : '#9b9086', ortu: i ? (i % 2 ? PAL.kizilSh : PAL.lacivert) : PAL.turkuaz, ortuSh: i ? (i % 2 ? '#5b1510' : PAL.lacivertSh) : PAL.turkuazSh, bacak: i ? ['#7d5a3c', '#5b3f28'] : undefined, binici: bin });
}
// suda ters goruntu: ilk uc atli
const a4_yansiyan = (lt, t) => () => { for (let i = 2; i >= 0; i--) { const s = a4_alpS(lt) - (i ? 1.85 * i + .1 : 0), p = a4_yer(s), y = a4_pr(p.X, a4_K.SU, p.Z)[1]; ctx.save(); ctx.translate(0, 2 * y); ctx.scale(1, -1); a4_atli(i, lt, t, true); ctx.restore(); } };
function c40(lt, dur, t) {
  const w = a4_yerel(lt, t), c = camGlide(lt / dur, { x: 920, y: 550, s: 1.03 }, { x: 980, y: 532, s: 1.09 }), u = a4_K.UFUK;
  cam(c, () => {
    para(c, .15, () => { ctx.fillStyle = vgrad(-100, 350, [[0, '#4f93c9'], [.6, '#a9d8e6'], [1, '#fdeec6']]); ctx.fillRect(-600, -500, W + 1200, 900); const gx = 1590, gy = 150; for (const [q, a] of [[4.6, .12], [2.9, .18], [1.75, .3]]) { ctx.fillStyle = rgba('#fff6d8', a); ctx.beginPath(); ctx.arc(gx, gy, 62 * q, 0, TAU); ctx.fill(); } ctx.fillStyle = '#fffbe6'; ctx.beginPath(); ctx.arc(gx, gy, 62, 0, TAU); ctx.fill(); bulutlar(t, 'gunduz', 4); huzme(gx, gy, 1000, 11, '#fff6d8', .2, t); ctx.fillStyle = '#fffbe6'; ctx.beginPath(); ctx.arc(gx, gy, 62, 0, TAU); ctx.fill(); });
    para(c, .3, () => { for (const [x, ww, h, l] of [[180, 700, 130, 30], [700, 860, 180, -50], [1300, 800, 140, 40], [1850, 760, 170, -30]]) mountain(x, u + 6, ww, h, '#8fa9c0', '#b3c8d6', { lean: l, snow: '#f4f8fc' }); ctx.fillStyle = '#9aa878'; smooth([[-500, u + 8], [0, u - 16], [500, u - 4], [1000, u - 20], [1500, u - 6], [2400, u - 14], [2400, u + 30], [-500, u + 30]], true, .5); ctx.fill(); });
    // su
    ctx.fillStyle = vgrad(u + 6, H + 60, [[0, '#cfeae2'], [.12, '#86c9c6'], [.45, '#3a9aa0'], [1, '#1a6470']]); ctx.fillRect(-600, u + 6, W + 1200, 1200);
    ctx.fillStyle = '#d9c48c'; smooth([[-600, u + 2], [300, u + 2], [900, u + 4], [1500, u + 3], [2500, u + 2], [2500, u + 12], [1500, u + 14], [900, u + 13], [200, u + 15], [-600, u + 13]], true, .4); ctx.fill();
    // karsi kiyida bekleyen ordu
    ordu(560, 2050, u + 10, 17, t, { col: '#5b4236', seed: 4, sancak: PAL.kizil, sancakAra: 9 }); for (let i = 0; i < 7; i++) { ctx.fillStyle = 'rgba(232,210,164,.35)'; ctx.beginPath(); ctx.ellipse(1150 + i * 130 + Math.sin(t + i) * 12, u - 6 - hash(i) * 8, 90, 15, 0, 0, TAU); ctx.fill(); }
    // dalgalar + gunes yolu
    ctx.lineCap = 'round'; for (let i = 0; i < 210; i++) { const h = q => hash(i * 2.9 + q), S = 9 + Math.pow(h(1), 1.7) * 430, y = u + S * 1.62, x = ((h(2) * 2700 - t * S * .22) % 2700 + 2700) % 2700 - 400, l = S * (.12 + .22 * h(3)); ctx.strokeStyle = h(4) > .5 ? 'rgba(220,246,242,.42)' : 'rgba(14,74,84,.36)'; ctx.lineWidth = Math.max(1.2, S * .013); ctx.beginPath(); ctx.moveTo(x - l, y); ctx.quadraticCurveTo(x, y - S * .03, x + l, y); ctx.stroke(); }
    for (let i = 0; i < 90; i++) { const h = q => hash(i * 8.3 + q), k = Math.pow(h(1), 1.5), y = u + 16 + k * 560, sp = 40 + k * 210, x = 1610 + (h(2) - .5) * 2 * sp, a = .5 + .5 * Math.sin(t * (4 + 4 * h(3)) + i * 2); ctx.fillStyle = `rgba(255,250,222,${.75 * a})`; ctx.beginPath(); ctx.ellipse(x, y, (6 + k * 34) * (.5 + .5 * a), 1.4 + k * 4.4, 0, 0, TAU); ctx.fill(); }
    // kopru: yansima, kayik, doseme
    const Pk = a4_kopru(), top = Pk[Pk.length - 1].s, KS = []; for (let s = .5; s < top - .4; s += 1.5) KS.push(s);
    const YS = a4_yansiyan(lt, t); if (YS) { ctx.save(); ctx.beginPath(); ctx.rect(-600, u + 8, W + 1200, 1400); ctx.clip(); siluet('#0f4854', YS, .30); ctx.restore(); }
    for (const s of KS) a4_kayik(s, t, true); for (const s of KS) a4_kayik(s, t, false);
    const HW = .4, kenar = (s, n, h = 0) => { const p = a4_yer(s); return a4_pr(p.X + p.nx * n, h, p.Z + p.nz * n); };
    const L = [], R = [], R2 = []; for (let i = 0; i <= 260; i++) { const s = (top - .1) * (1 - Math.pow(1 - i / 260, 2.4)); L.push(kenar(s, -HW)); R.push(kenar(s, HW)); R2.push(kenar(s, HW, -.09)); }
    ctx.fillStyle = PAL.ahsapSh; poly([...R, ...R2.slice().reverse()]); ctx.fill(); ctx.strokeStyle = OL; ctx.lineWidth = 3; poly(R2, false); ctx.stroke(); ctx.fillStyle = '#b98a58'; poly([...L, ...R.slice().reverse()]); ctx.fill(); ctx.lineWidth = 3; poly(L, false); ctx.stroke(); poly(R, false); ctx.stroke();
    for (let s = top - .1; s > top - 46; s -= .17) { const a = kenar(s, -HW), b = kenar(s, HW); if (a[2] < 34) break; ctx.strokeStyle = rgba(OL, .4); ctx.lineWidth = clamp(a[2] * .012, .8, 3.4); ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke(); }
    // ordu: uzaktan yakina
    const sL = a4_alpS(lt), B = [];
    for (let i = 0; i < 92; i++) { const s = sL - 8.4 - i * 1.06; if (s < .2) break; for (const n of [-.24, 0, .24]) B.push({ s: s + hash(i * 3 + n) * .2, n: n + (hash(i + n * 9) - .5) * .06, i: i * 3 + Math.round(n * 4) + 1 }); }
    const N = B.map(b => { const p = a4_yer(b.s), e = a4_pr(p.X + p.nx * b.n, 0, p.Z + p.nz * b.n); return { ...b, e }; }).sort((a, b) => a.e[1] - b.e[1]);
    for (const b of N) { const [x, y, S] = b.e; if (S < 13) { ctx.fillStyle = b.i % 5 ? '#6b4a3a' : PAL.kizil; ctx.beginPath(); ctx.ellipse(x, y - S * .5, S * .2, S * .52, 0, 0, TAU); ctx.fill(); } else a4_er(x, y, S * .96, b.i, t, { faz: lt * 5.5 + b.i * .4 }); if (b.i % 27 === 1 && S > 12) { a4_bayrak(x, y, S, t, b.i); } }
    // atlilar + Alparslan
    for (let i = 4; i >= 0; i--) a4_atli(i, lt, t);
    para(c, 1.5, () => bulanik(7, () => { for (const [x, y, n, sg] of [[70, 1130, 17, 1]]) for (let i = 0; i < n; i++) { const h = q => hash(i * 3.7 + q + x), bx = x + (i - n / 2) * 26 + h(1) * 20, hh = 190 + h(2) * 230, sw = Math.sin(t * 1.5 + i * .5) * 14; taper([[bx, y], [bx + sg * 14 + sw * .4, y - hh * .6], [bx + sg * 44 + sw, y - hh]], 17, i % 2 ? '#3f6b3a' : '#2c4f2f', [.02, .7]); if (i % 3 === 0) ink(P_ell(bx + sg * 40 + sw, y - hh, 11, 36, sg * .2), '#6b4a2c', { lw: 3 }); } }));
  });
  specks(40, 16, t, 'dust'); etiket('CEYHUN NEHRİ', 'bugünkü adıyla Amuderya', 822, 142, pop(lt, w(136) - .04), { size: 64 }); finish(t, { vig: .34 });
}
function a4_bayrak(x, y, S, t, i) { cel(P_rr(x - S * .02, y - S * 2.5, S * .045, S * 2.4, 1), PAL.ahsap, PAL.ahsapSh, 1, 0, { lw: clamp(S / 40, .8, 3) }); const l0 = LWK; LWK = clamp(S / 260, .22, 1); sancak(x + S * .02, y - S * 2.5, S * .95, t, { faz: i }); LWK = l0; }

// ═══ c41 · 2.44 sn: tepede, gunesin onunde: "Bana kimse karsi koyamaz." ═══
function c41(lt, dur, t) {
  const w = a4_yerel(lt, t), c = camGlide(lt / dur, { x: 960, y: 566, s: 1.02 }, { x: 975, y: 520, s: 1.10 }), gx = 960, gy = 286;
  cam(c, () => {
    para(c, .25, () => { const g = ctx.createRadialGradient(gx, gy, 60, gx, gy, 1250); g.addColorStop(0, '#fff6cf'); g.addColorStop(.16, '#ffd873'); g.addColorStop(.38, '#f39a3f'); g.addColorStop(.66, '#c2473a'); g.addColorStop(1, '#4c1b3c'); ctx.fillStyle = g; ctx.fillRect(-700, -600, W + 1400, H + 1300); huzme(gx, gy, 1700, 18, '#fff0b8', .42, t, t * .06); });
    para(c, .4, () => { for (const sg of [-1, 1]) for (let r = 0; r < 3; r++) for (let i = 0; i < 6; i++) { const h = q => hash(i * 7 + r * 31 + sg * 3 + q), x = gx + sg * (560 + i * 170 + r * 60 + 14 * lt), y = 90 + r * 120 + h(1) * 70 + i * 6; ctx.fillStyle = ['#ffd98c', '#e2703f', '#8f2f3e'][r]; ctx.beginPath(); ctx.ellipse(x, y, 150 + 60 * h(2), 40 + 22 * h(3), 0, 0, TAU); ctx.fill(); } });
    para(c, .5, () => { ctx.fillStyle = '#fffbe8'; ctx.beginPath(); ctx.arc(gx, gy, 196, 0, TAU); ctx.fill(); glow(gx, gy, 560, '#ffe9a0', .55); });
    para(c, .5, () => { for (const [x, ww, h, l] of [[-40, 900, 260, 40], [420, 700, 180, -40], [1560, 760, 200, 40], [2040, 900, 290, -40]]) mountain(x, 860, ww, h, '#7c2f42', '#b14a3f', { lean: l }); ctx.fillStyle = '#7c2f42'; ctx.fillRect(-700, 855, W + 1400, 500); });
    // tepe
    const tp = P_smooth([[-300, 1190], [120, 1010], [420, 960], [640, 860], [800, 792], [960, 778], [1120, 792], [1290, 866], [1500, 958], [1800, 1010], [2240, 1190]], .5); cel(tp, '#a5512f', '#6b2a26', 40, 16, { shade: () => { ctx.strokeStyle = '#ffcf73'; ctx.lineWidth = 20; tp(); ctx.stroke(); for (const [x, y, l] of [[600, 930, 120], [1300, 940, 140], [760, 860, 80], [1190, 868, 70], [420, 1010, 120], [1560, 1020, 120]]) line([[x, y], [x + l * .5, y - 9], [x + l, y + 4]], 4, rgba(OL, .35)); } });
    // adam
    const ac = a4_ank(lt, [[0, 0], [w(140) - .12, .06], [w(141) + .12, .85], [w(142) + .2, 1], [dur, 1.05]]);
    const kalca = kolHedef(1, 160, 452), A = { kim: 'alp', x: 960, y: 800, s: .625, t, pelerin: false, fx: .06, bak: [0, -.75], egik: -.02 + .02 * Math.sin(t), kas: .75, kirp: Math.max(.28, kirp(t, 9)), ac: a4_konus(lt, w(139), w(142) + .52), kolSol: { ...a4_kar({ ab: .42, bend: -.08 }, { ab: 1.28, bend: 1.12 }, ac), esya: () => { const a2 = lerp(.34, 2.40, ac), an = Math.atan2(Math.cos(a2), -Math.sin(a2)) - Math.PI / 2; ctx.save(); ctx.rotate(Math.PI / 2 - an + lerp(.35, -.10, ac)); ctx.scale(1.15, 1.15); yayEl(0, false)(); ctx.restore(); } }, kolSag: { ...a4_kar(kalca, { ab: 1.20, bend: 1.02 }, ac), el: ac > .35 ? 'avuc' : 'yumruk' } };
    A.arka = () => { const s = Math.sin(t * 2.1) * 20, u = Math.sin(t * 2.9 + 1) * 18, q = (sg, g, f) => [[sg * 120, 226], [sg * g * .5, 262 - 50 * ac + f * .3], [sg * g * .92, 372 - 90 * ac + f], [sg * g * 1.08, 560 - 40 * ac - f * .6], [sg * g * 1.04, 740 + f], [sg * g * .99, 900 - f * .5], [sg * g * .80, 846 + f * .4], [sg * g * .66, 950 - f * .5], [sg * g * .48, 884 + f * .3], [sg * g * .33, 972], [sg * g * .16, 906], [0, 962]];
      const gL = lerp(270, 640, ac), gR = lerp(250, 520, ac), R = q(1, gR, s), Lk = q(-1, gL, u), O = [...R, ...Lk.slice(0, -1).reverse()], yol = P_smooth(O, .5); cel(yol, '#a82c25', '#74190f', 0, -40, { shade: () => {
        for (const B of [R, Lk]) for (let i = 1; i < B.length - 1; i += 2) { const sg = B === R ? 1 : -1, a = B[i], b = B[i + 1]; ctx.fillStyle = i % 4 === 1 ? PAL.kizilHi : '#8a2119'; ctx.beginPath(); ctx.moveTo(sg * (100 - i * 9), 230); ctx.quadraticCurveTo((sg * 100 + a[0]) * .52, (230 + a[1]) * .47, a[0] * 1.1, a[1] * 1.04); ctx.lineTo(lerp(a[0], b[0], .62) * 1.1, lerp(a[1], b[1], .62) * 1.04); ctx.quadraticCurveTo((sg * 100 + b[0]) * .46, (230 + b[1]) * .5, sg * (92 - i * 9), 236); ctx.fill(); }
        ctx.strokeStyle = PAL.altin; ctx.lineWidth = 24; smooth(O, true, .5); ctx.stroke(); } }); };
    const fig = () => kisi(A); for (const [dx, dy] of [[-6, -3], [6, -3], [0, -8], [5, 4], [-5, 4]]) { ctx.save(); ctx.translate(dx, dy); siluet('#ffe9a6', fig); ctx.restore(); } fig(); siluet('#3a1016', fig, .30);
    // asagidaki ordu: siralar + golgesi
    const sira = (y, h, n, sd, x0, x1) => { for (let i = 0; i < n; i++) { const x = lerp(x0, x1, (i + .5) / n) + (hash(i * 3 + sd) - .5) * 16; a4_er(x, y + Math.pow((x - 960) / 960, 2) * 24 + hash(i + sd) * 8, h, i + sd, t, { tip: 'arka', faz: 0, renk: [['#8f3a2c', '#5b1d1c'], ['#7a4a34', '#4c2a22'], ['#8a5a34', '#573220']][i % 3], kalkan: hash(i + sd * 2) > .55 }); } };
    sira(965, 78, 26, 11, 60, 1860); for (const [x, h] of [[250, 330], [560, 250], [1370, 250], [1690, 330]]) { cel(P_rr(x - 4, 985 - h, 8, h, 3), PAL.ahsap, PAL.ahsapSh, 3, 0, { lw: 3 }); sancak(x + 4, 985 - h, 120, t, { faz: x }); }
    sira(1032, 112, 20, 47, 0, 1920);
    // golge: ayaklarindan bize dogru uzar
    const uz = lerp(.22, 1, eio((lt + .25) / 2.3)), dl = Math.sin(t * 2.1) * 10, sag = [[34, 800], [70, 836], [96, 872], [250, 884], [400, 930 + dl], [520, 1000], [560, 1090 - dl], [360, 1180], [150, 1300], [0, 1430]], gol = [...sag.map(p => [960 + p[0], p[1]]), ...sag.slice(0, -1).reverse().map(p => [960 - p[0] * 1.08, p[1]])].map(p => [lerp(960, p[0], .3 + .7 * uz), lerp(800, p[1], uz)]); ctx.save(); ctx.globalCompositeOperation = 'multiply'; ctx.fillStyle = 'rgba(70,20,58,.70)'; smooth(gol, true, .4); ctx.fill(); ctx.restore();
    para(c, 1.35, () => bulanik(6, () => { for (const [x, y, h] of [[90, 1330, 520], [470, 1390, 470], [1480, 1390, 480], [1850, 1330, 530]]) a4_er(x, y, h, x, t, { tip: 'arka', renk: ['#4c1f1f', '#2f1216'], mizrak: true, kalkan: false }); }));
    specks(41, 34, t, 'ember'); const m = a4_dunya(A, 40, 176); balon(['Bana kimse', 'karşı koyamaz.'], 1540, 184, m[0] + 30, m[1], pop(lt, w(139)), { size: 62 });
  }); finish(t);
}
