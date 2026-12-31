// a2_ayniyil : c11–c22. Ayni yil dogan iki cocuk, bol yuzuk, babanin ogudu.
const a2_ws = (lt, t) => i => kel(i) - (t - lt);                       // i. kelimenin cekim ici saniyesi
const a2_GUNES = { ton: '#ffd8a0', a: .5, rim: '#ffe6a6', yon: [1, -.65], w: 8, hale: .5, ic: .4 };   // sicak gunes, sag ustten
// anahtar kareler: [[t, deger, ease], …]
function a2_k(t, K) { if (t <= K[0][0]) return K[0][1]; for (let i = 1; i < K.length; i++) if (t < K[i][0]) return lerp(K[i - 1][1], K[i][1], (K[i][2] || eio)((t - K[i - 1][0]) / (K[i][0] - K[i - 1][0]))); return K[K.length - 1][1]; }

// ── marti ───────────────────────────────────────────────────────────────────────────────────
// (x,y) govde ortasi, saga bakar, s 1 = 230 px govde. f kanat fazi, kap 0…1 kanat kapali (tunemis)
// isik()'in kopyasi, tek farkla: kenar isigi karenin sinirina yapismaz (isik()'te cerceveye degen sekiller cercevede parlak cizgi birakiyor). Yeni filmde src/isik.js'teki isik2()'yi kullanin
function a2_isik(o, fn) {
  const A = layer('isA'), g = A.getContext('2d'); g.setTransform(ctx.getTransform()); withCtx(g, fn);
  const son = layer('isB'), b = son.getContext('2d'); b.drawImage(A, 0, 0);
  if (o.ton && (o.a ?? .5) > 0) { b.globalCompositeOperation = 'multiply'; b.globalAlpha = o.a ?? .5; b.fillStyle = o.ton; b.fillRect(0, 0, son.width, son.height); }
  b.globalAlpha = 1; b.globalCompositeOperation = 'destination-in'; b.drawImage(A, 0, 0); b.globalCompositeOperation = 'source-over';
  const serit = (col, yon, w) => { const R = layer('isR'), r = R.getContext('2d'), d = Math.hypot(yon[0], yon[1]) || 1, q = w * SC, dx = yon[0] / d * q, dy = yon[1] / d * q;
    r.drawImage(A, 0, 0); r.globalCompositeOperation = 'source-in'; r.fillStyle = col; r.fillRect(0, 0, R.width, R.height); r.globalCompositeOperation = 'destination-out'; r.drawImage(A, -dx, -dy); r.globalCompositeOperation = 'source-over';
    const X = Math.ceil(Math.abs(dx)) + 1, Y = Math.ceil(Math.abs(dy)) + 1; if (dx) r.clearRect(dx > 0 ? R.width - X : 0, 0, X, R.height); if (dy) r.clearRect(0, dy > 0 ? R.height - Y : 0, R.width, Y); return R; };
  const L = [[o.rim, o.yon || [1, -.35], o.w ?? 7], [o.rim2, o.yon2 || [-1, -.3], o.w2 ?? o.w ?? 6]].filter(q => q[0]);
  ctx.save(); baseT();
  for (const [col, yon, w] of L) if (o.hale) { const R = serit(col, yon, w * 1.6); ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha *= o.hale; ctx.filter = `blur(${22 * SC}px)`; ctx.drawImage(R, 0, 0, W, H); ctx.restore(); }
  ctx.drawImage(son, 0, 0, W, H);
  for (const [col, yon, w] of L) { const ic = o.ic ?? .35; if (ic > 0) { const R = serit(col, yon, w * 5.5); ctx.save(); ctx.globalCompositeOperation = 'soft-light'; ctx.globalAlpha *= ic; ctx.drawImage(R, 0, 0, W, H); ctx.restore(); } const R = serit(col, yon, w); ctx.save(); ctx.globalAlpha *= o.rimA ?? .95; ctx.drawImage(R, 0, 0, W, H); ctx.restore(); }
  ctx.restore();
}
function a2_marti(x, y, s, f, o = {}) {
  ctx.save(); ctx.translate(x, y); if (o.yon === -1) ctx.scale(-1, 1); ctx.rotate(o.don || 0);
  olcek(s, () => {
    const a = .30 + .78 * Math.sin(f), b = .34 + .86 * Math.sin(f - .7), kap = o.kap || 0;
    // kanat: govdeden bilege, bilekten uca; uclar siyah
    const kanat = (dx, C, D, q) => { const M = [dx - 6, -112 * a * q], U = [dx - 96 - 26 * (1 - Math.abs(b)), M[1] - 96 * b * q]; cel(P_smooth([[dx + 46, -20], [M[0] + 30, M[1] - 10], [U[0] + 14, U[1] - 8], [U[0] - 16, U[1] + 2], [U[0] + 14, U[1] + 26], [M[0] - 40, M[1] + 46], [dx - 52, -2]], .42), C, D, 0, -12, { lw: 3.6 }); ctx.fillStyle = '#2b2a33'; smooth([[U[0] + 36, U[1] - 4], [U[0] + 12, U[1] - 8], [U[0] - 16, U[1] + 2], [U[0] + 12, U[1] + 23], [U[0] + 30, U[1] + 16]], true, .4); ctx.fill(); };
    if (kap < .5) kanat(30, '#c4cad4', '#9aa2b1', .92);
    if (o.bacak) for (const q of [-6, 14]) line([[q, 26], [q - 3, 62]], 5, '#d98a3a', false);
    cel(P_smooth([[-134, 0], [-118, 14], [-62, 22], [4, 34], [70, 22], [108, -8], [112, -34], [84, -46], [46, -34], [-20, -30], [-84, -14]], .5), '#fbfaf5', '#c6c9d2', 0, -16, { lw: 3.8 });
    cel(P_smooth([[108, -32], [140, -22], [146, -10], [106, -16]], .3), '#f0b03c', '#c07f20', 0, -4, { lw: 3.2 }); ctx.fillStyle = OL; ctx.beginPath(); ctx.arc(92, -30, 4.6, 0, TAU); ctx.fill();
    if (kap < .5) kanat(4, '#e3e6ea', '#b3b8c3', 1); else { cel(P_smooth([[-140, 10], [-60, -26], [30, -24], [44, 0], [-20, 20], [-100, 20]], .4), '#b9bfcb', '#959cab', 0, -10, { lw: 3.6 }); ctx.fillStyle = '#2b2a33'; smooth([[-140, 10], [-96, -6], [-84, 12], [-112, 20]], true, .4); ctx.fill(); }
  }); ctx.restore();
}
// kahve cuvallari yuklu yelkenli kayik. (x,y) su cizgisi
function a2_yelkenli(x, y, s, t) {
  ctx.save(); ctx.translate(x, y + Math.sin(t * 1.5) * 5); ctx.rotate(Math.sin(t * 1.2) * .012);
  olcek(s, () => {
    cel(P_seg([10, -40], [26, -470], 16, 10, 5), PAL.ahsap, PAL.ahsapSh, 5, 0); const r = Math.sin(t * 1.7) * 8;
    cel(P_smooth([[34, -462], [150 + r, -330], [214 + r, -120], [40, -84], [26, -260]], .4), '#f3e3c2', '#cda878', -40, 0, { shade: () => { for (const q of [.3, .58, .82]) line([[32, lerp(-462, -84, q)], [110 + r, lerp(-430, -96, q)], [200 + r, lerp(-360, -112, q)]], 3, rgba(OL, .25)); } });
    cel(P_smooth([[18, -452], [-120 + r * .5, -190], [-150 + r * .5, -96], [12, -92]], .3), '#ead3a8', '#bd9666', -20, 0); line([[20, -470], [-190, -60]], 3.4, rgba(OL, .7), false);
    for (const [a, b, q] of [[-104, -56, 1], [-40, -58, .92], [-72, -100, .84]]) { cel(P_smooth([[a - 38 * q, b + 30], [a - 42 * q, b - 14 * q], [a - 18 * q, b - 34 * q], [a + 18 * q, b - 34 * q], [a + 42 * q, b - 14 * q], [a + 38 * q, b + 30]], .4), '#b08d5a', '#7e6034', 12, 0); }
    cel(P_smooth([[-236, -76], [-130, -40], [120, -40], [246, -92], [196, 14], [-176, 18]], .3), '#7c4327', '#4f2716', 0, -22, { shade: () => { ctx.fillStyle = '#c8963e'; ctx.fillRect(-300, -26, 600, 7); } });
  }); ctx.restore();
}
// ── c11 : Istanbul, sabah. Rakamlar sozle birlikte tepenin ardindan dogar ───────────────────
function c11(lt, dur, t) {
  const w = a2_ws(lt, t), c = camGlide(lt / dur, { x: 930, y: 558, s: 1.05 }, { x: 975, y: 546, s: 1.105 }), uf = 690;
  const f1 = x => uf - 92 - 46 * Math.sin((x + 260) * .0021) - 18 * Math.sin(x * .006), f2 = x => uf - 26 - 40 * Math.sin((x + 900) * .0026);
  cam(c, () => {
    para(c, .3, () => { ctx.fillStyle = vgrad(-100, uf, [[0, '#5b8ab4'], [.40, '#b9b4b8'], [.70, '#f6c48a'], [1, '#ffeebf']]); ctx.fillRect(-400, -300, W + 800, 1100); glow(330, 560, 900, '#ffa95a', .5); huzme(330, 560, 1500, 11, '#fff0c0', .13, t, -Math.PI, Math.PI); ctx.fillStyle = '#fff6d8'; ctx.beginPath(); ctx.arc(330, 520, 96, 0, TAU); ctx.fill();
      for (let i = 0; i < 7; i++) { const x = ((hash(i + 2) * 2400 + t * (8 + 6 * hash(i))) % 2500) - 300, y = 60 + hash(i + 7) * 300, ww = 220 + hash(i + 4) * 300; ctx.fillStyle = rgba(y > 220 ? '#fff0d2' : '#ffe2c4', .55); smooth([[x - ww / 2, y], [x - ww * .2, y - 15], [x + ww * .1, y - 11], [x + ww / 2, y], [x + ww * .1, y + 11], [x - ww * .25, y + 9]], true, .6); ctx.fill(); } });
    para(c, .4, () => { [['1', 32, 690], ['6', 33, 906], ['1', 35, 1118], ['2', 36, 1326]].forEach(([s, i, x]) => { const k = clamp((lt - w(i) + .08) / .32); if (k <= 0) return; const y = lerp(800, 392, eback(k)); txt(s, x, y, { font: '900 380px Slab', fill: '#fff8e4', stroke: '#8a5a4a', sw: 16, shadow: 'rgba(120,60,50,.35)', sdx: 10, sdy: 12 }); }); });
    para(c, .5, () => { ctx.fillStyle = vgrad(300, 760, [[0, '#85799a'], [1, '#c0968f']]); const g = ctx.fillStyle; smooth([[-400, uf + 60], ...Array.from({ length: 15 }, (_, i) => [-400 + i * 200, f1(-400 + i * 200)]), [2400, uf + 60]], true, .5); ctx.fill(); cami(330, f1(330) + 34, .98, g, 4); cami(1786, f1(1786) + 38, 1.16, g, 6); cami(1010, f1(1010) + 22, .40, g, 2); });
    para(c, .68, () => { ctx.fillStyle = '#8d6f78'; smooth([[-400, uf + 80], ...Array.from({ length: 15 }, (_, i) => [-400 + i * 200, f2(-400 + i * 200)]), [2400, uf + 80]], true, .5); ctx.fill(); evler(-300, 2300, f2, 3, '#a07a78', '#7a4a4c', '#ffe6a8', 46); for (let i = 0; i < 16; i++) { const x = -200 + i * 155 + hash(i) * 80, y = f2(x) + 20, h = 70 + hash(i + 5) * 50; ctx.fillStyle = '#4c5a52'; smooth([[x - 13, y], [x - 9, y - h * .6], [x, y - h], [x + 9, y - h * .6], [x + 13, y]], true, .5); ctx.fill(); } });
    para(c, .82, () => { evler(-300, 2300, x => uf + 24 - 16 * Math.sin(x * .004), 11, '#d59a68', '#a34e38', '#fff1cf', 78); });
    para(c, .9, () => { ctx.fillStyle = vgrad(uf + 40, H + 200, [[0, '#f3cf9c'], [.18, '#8fb7b8'], [.55, '#4f8c9c'], [1, '#26566a']]); ctx.fillRect(-400, uf + 44, W + 800, 700); ctx.fillStyle = rgba('#7a4a3a', .16); ctx.fillRect(-400, uf + 44, W + 800, 14);
      for (let i = 0; i < 26; i++) { const y = uf + 58 + i * 15, ww = (60 + 130 * hash(i)) * (1 - i / 34); ctx.fillStyle = rgba('#ffe9ae', .5 * (1 - i / 30)); ctx.beginPath(); ctx.roundRect(330 - ww / 2 + Math.sin(t * 2.2 + i * 1.3) * 22, y, ww, 6, 3); ctx.fill(); }
      for (let i = 0; i < 60; i++) { const y = uf + 62 + Math.pow(hash(i), 1.6) * 330, ww = 30 + (y - uf) * .5 * hash(i + 4), x = -200 + ((hash(i + 9) * 2300 + Math.sin(t * .8 + i) * 18 + t * 12) % 2300); ctx.fillStyle = rgba('#ffffff', .12 + .16 * hash(i + 2)); ctx.beginPath(); ctx.roundRect(x, y, ww, 3 + (y - uf) * .012, 3); ctx.fill(); }
      kayik(1120 - lt * 20, 792, .52, t + 2, -1); kayik(800 + lt * 30, 872, .86, t); });
    a2_isik({ ...a2_GUNES, yon: [-1, -.35], a: .35 }, () => para(c, .96, () => a2_yelkenli(1500 - lt * 40, 965, 1.02, t)));
    [[1480, 300, .24], [1620, 250, .19], [1322, 268, .15]].forEach(([x, y, s], i) => a2_marti(x + lt * (70 + 20 * i), y - lt * (24 + 8 * i), s, t * (9 + i) + i * 2));
    // onde: iskele babasi + havalanan marti (sola, gunesin onunden)
    para(c, 1.35, () => { const k = ss(.24, .36, lt) * (1 - ss(.36, .44, lt)), u = clamp((lt - .40) / 1.05), gx = 372 - u * 120 - u * u * 420, gy = 716 - Math.pow(u, 1.15) * 520;
      cel(P_rr(300, 800, 150, 500, 18), '#6b4630', '#3f2719', -40, 0, { shade: () => { for (let i = 0; i < 4; i++) line([[320 + i * 36, 810], [316 + i * 36, 1300]], 3, rgba(OL, .35)); } }); cel(P_ell(375, 802, 78, 24), '#9a6d48', '#6b4630', -14, 0); for (let i = 0; i < 3; i++) cel(P_rr(288, 880 + i * 26, 174, 24, 12), '#d8bd8a', '#a78a58', 0, -7);
      a2_marti(u > 0 ? gx : 380, u > 0 ? gy : 730 + k * 16, 1.05, u > 0 ? 1.9 + (lt - .4) * 15 : 0, { yon: -1, kap: u > 0 ? 0 : 1, bacak: u < .25, don: u > 0 ? -.42 + u * .2 : k * .08 }); });
  });
  specks(11, 18, t, 'dust'); kunye('İSTANBUL · 1612', pop(lt, .02, .2), { size: 25 }); finish(t, { vig: .34 });
}

// ── bebek (kitin besiginin yuzu acik, esneyen hali) ─────────────────────────────────────────
function a2_bebek(o) {
  const t = o.t, e = o.esne || 0, al = o.altin; ctx.save(); ctx.translate(o.x, o.y); ctx.rotate(Math.sin(t * 1.6) * .028);
  olcek(o.s, () => {
    // bas tahtasi
    const TP = al ? [-446, -500, -388, -444] : [-458, -474, -404, -420]; cel(P_smooth([[-176, -80], [-190, -310], [-140, -420], [-64, TP[0]], [0, TP[1]], [64, TP[0]], [140, -420], [190, -310], [176, -80]], .42), al ? '#e6b043' : PAL.ahsapHi, al ? '#a87322' : PAL.ahsapSh, 30, 0);
    if (!al) for (const [q, u] of [[-150, -400], [-100, -444], [-40, -470], [40, -470], [100, -444], [150, -400]]) line([[q, u], [q * .84, u + 62]], 3, rgba(OL, .35)); cel(P_smooth([[-146, -80], [-158, -300], [-114, TP[2]], [0, TP[3]], [114, TP[2]], [158, -300], [146, -80]], .42), al ? '#8e1f2d' : '#efe4cb', al ? '#5e121c' : '#c7b795', 24, 0, { lw: 3.4 }); if (al) { ink(P_ell(0, -471, 15, 17), PAL.zumrut, { lw: 3.4, shade: () => { ctx.fillStyle = PAL.zumrutHi; ctx.beginPath(); ctx.arc(5, -478, 5, 0, TAU); ctx.fill(); } }); for (const sg of [-1, 1]) { ink(P_ell(sg * 98, -424, 8, 8), '#d43a33', { lw: 2.8 }); ink(P_ell(sg * 172, -326, 9, 9), '#f4f0e4', { lw: 2.8 }); } }
    ctx.save(); ctx.translate(0, -366 - e * 6); ctx.rotate(-.05 * e); olcek(.86, () => { cBas({ t, faz: o.faz, yuz: 'duz', bebek: true, kirp: Math.max(e > .15 ? 1 : 0, o.goz != null ? 1 - o.goz : 0), bak: o.bak, fx: o.fx || 0 }, { sk: '#e8b488', sh: '#c68d62' }, t); const f = (o.fx || 0) * 24;
      if (al) { cel(P_smooth([[-128, 78], [-104, 14], [-46, -40], [0, -64], [46, -40], [104, 14], [128, 78], [0, 48]], .45), '#f7f1e4', '#cdc1a9', 26, 0, { shade: () => { for (const x of [-60, 0, 60]) line([[x, 60], [x * .4, -56]], 3, rgba(OL, .2)); } }); cel(P_smooth([[-132, 80], [0, 48], [132, 80], [130, 102], [0, 72], [-130, 102]], .3), '#e0a93f', '#a87322', 14, 0, { lw: 3.4 }); ink(P_ell(0, 58, 12, 14), PAL.zumrut, { lw: 3 }); ink(P_ell(0, -64, 13, 13), '#e0a93f', { lw: 3.2 }); }
      if (e > .05) ink(P_ell(f, 238 + e * 10, 13 + e * 15, 3 + e * 27), '#6d231b', { lw: 4, shade: () => { ctx.fillStyle = '#e07a68'; ctx.beginPath(); ctx.ellipse(f, 240 + e * 34, 20, 15 * e + 1, 0, 0, TAU); ctx.fill(); } }); }); ctx.restore();
    // kollar (esnerken yukari gerilir)
    for (const sg of [-1, 1]) { const A = [sg * 104, -96], B = [lerp(sg * 96, sg * 188, e), lerp(-132, -262, e) + Math.sin(t * 3 + sg) * 4]; cel(P_limb(A, B, 27, 21), al ? '#f3ead4' : '#23807c', al ? '#c7b795' : '#155552', 7, 0); const d = Math.atan2(B[1] - A[1], B[0] - A[0]); cel(P_ell(B[0] + Math.cos(d) * 20, B[1] + Math.sin(d) * 20, 20, 20), '#e8b488', '#c68d62', 6, 0); }
    cel(P_smooth([[-152, -88], [-96, -118], [0, -104], [96, -118], [152, -88], [140, -30], [-140, -30]], .4), al ? '#9d2230' : '#fbf3e0', al ? '#6a131f' : '#d6cbb2', 22, 0); line([[-128, -92], [0, -76], [128, -92]], 3, rgba(OL, .4));
    const b = P_smooth([[-206, -84], [206, -84], [176, 0], [120, 34], [-120, 34], [-176, 0]], .25); cel(b, al ? '#e0a93f' : PAL.ahsap, al ? '#a87322' : PAL.ahsapSh, 26, 0, { shade: () => { for (let i = -4; i <= 4; i++) { ctx.fillStyle = al ? '#9d2230' : '#c98a4a'; smooth([[i * 46, -58], [i * 46 + 13, -34], [i * 46, -8], [i * 46 - 13, -34]], true, .4); ctx.fill(); ctx.fillStyle = al ? PAL.zumrut : '#7a3a2a'; ctx.beginPath(); ctx.arc(i * 46, -34, 5, 0, TAU); ctx.fill(); } } });
    cel(P_rr(-218, -100, 436, 24, 10), al ? '#f4cf6d' : PAL.ahsapHi, al ? '#c08a2c' : PAL.ahsap, 0, 6);
    cel(P_smooth([[-190, 44], [-120, 20], [120, 20], [190, 44], [120, 52], [-120, 52]], .4), al ? '#a87322' : PAL.ahsapSh, al ? '#7a5014' : '#4a2c17', 0, 6);
  }); ctx.restore();
}
// ince tul perde (yari saydam) x0…x1, dalgali etek
function a2_tul(x0, x1, y0, y1, t, a, col = '#fff4dc') { const n = 7, P = [[x0, y0], [x1, y0]]; for (let i = n; i >= 0; i--) P.push([lerp(x0, x1, i / n) + Math.sin(t * 1.3 + i * .9) * 9, y1 + (i % 2 ? 12 : -8)]); ctx.save(); ctx.globalAlpha *= a; ctx.fillStyle = col; smooth(P, true, .25); ctx.fill(); for (let i = 0; i < n; i++) { const x = lerp(x0, x1, (i + .35) / n), q = (x1 - x0) / n; ctx.fillStyle = rgba(i % 2 ? '#e8b98a' : '#ffffff', .35); poly([[x, y0], [x + q * .34, y0], [x + q * .5 + Math.sin(t * 1.3 + i) * 9, y1], [x + q * .05 + Math.sin(t * 1.3 + i) * 9, y1]]); ctx.fill(); } ctx.restore(); }
// saray hanimi (yalniz golge olarak kullanilir): (x,y) taban
function a2_hanim(x, y, s, eg, kol, yon = 1) { ctx.save(); ctx.translate(x, y); ctx.scale(yon, 1); olcek(s, () => { ctx.fillStyle = '#000'; smooth([[-150, 0], [-120, -330], [-74, -520], [-70, -640], [70, -640], [78, -520], [130, -330], [170, 0]], true, .4); ctx.fill(); ctx.save(); ctx.translate(0, -640); ctx.rotate(eg); ctx.beginPath(); ctx.ellipse(16, -78, 56, 70, 0, 0, TAU); ctx.fill(); smooth([[-44, -112], [-40, -216], [60, -224], [74, -112]], true, .3); ctx.fill(); smooth([[-40, -204], [-86, -120], [-112, 60], [-70, 170], [-24, 40], [-20, -100]], true, .5); ctx.fill(); ctx.fillRect(-26, -30, 60, 60); ctx.restore(); P_limb([40, -590], [150, -440 - kol * 40], 40, 28)(); ctx.fill(); P_limb([150, -440 - kol * 40], [300, -400 - kol * 70], 28, 20)(); ctx.fill(); ctx.beginPath(); ctx.ellipse(312, -398 - kol * 72, 22, 15, -.2, 0, TAU); ctx.fill(); for (const [q, l] of [[-9, 40], [-1, 46], [7, 40], [16, 24]]) { P_limb([318, -398 - kol * 72 + q * .8], [318 + l, -398 - kol * 72 + q * 1.5 - 5], 6, 4.4)(); ctx.fill(); } }); ctx.restore(); }
// ── c12 : altin besik; "Murad"da ekran ikiye bolunur ────────────────────────────────────────
function c12(lt, dur, t) {
  const w = a2_ws(lt, t), m = w(42), c = camGlide(lt / dur, { x: 960, y: 548, s: 1.0 }, { x: 960, y: 524, s: 1.085 });
  const b = eio((lt - (m - .46)) / .42), X = lerp(-40, 960, b), kay = Math.max(0, X) / 2, esne = a2_k(lt, [[m + .02, 0], [m + .26, 1, eo], [m + .62, .9]]), goz = a2_k(lt, [[0, 0], [.62, 0], [.86, 1, eo]]), yuz = { esne, fx: .28 * Math.sin(lt * 2), bak: [Math.sin(lt * 2.4) * .8, -.2] };
  const SAG = fn => { ctx.save(); baseT(); poly([[X + 26, -10], [W + 40, -10], [W + 40, H + 10], [X - 26, H + 10]]); ctx.clip(); ctx.translate(kay, 0); cam(c, fn); ctx.restore(); };
  const SOL = fn => { if (b <= 0) return; ctx.save(); baseT(); poly([[-40, -10], [X + 26, -10], [X - 26, H + 10], [-40, H + 10]]); ctx.clip(); ctx.translate(X / 2 - 960, 0); cam(c, fn); ctx.restore(); };
  bulanik(7, () => { SAG(() => { saray(c, t); }); SOL(() => { ctx.translate(-150, 0); dukkan(c, t, { kiris: 0 }); }); });
  const n = Math.sin(t * 1.1) * .02; if (b < 1) siluet('#5c2f42', () => SAG(() => { a2_hanim(230, 985, 1.02, .20 + n, .4 + Math.sin(t * 1.6) * .3); a2_hanim(1690, 1000, 1.06, .16 - n, Math.sin(t * 1.4) * .3, -1); }), .85 * (1 - b));
  SAG(() => { a2_tul(-160, 440, -90, 1140, t + 1, .50); a2_tul(1480, 2090, -90, 1140, t + 3, .50); huzme(1180, -320, 1600, 6, '#fff0c0', .22, t, .95, 1.2); golge(960, 958, 360, .34); });
  a2_isik({ ...ISIK.gunduz, ton: '#ffe8c4', a: .45, rim: '#fff2c4', yon: [.45, -1], w: 6, hale: .35 }, () => SAG(() => a2_bebek({ x: 960, y: 900, s: 1.42, t, altin: 1, goz, ...yuz })));
  if (b > 0) { SOL(() => golge(960, 958, 360, .34)); a2_isik({ ...ISIK.mum, a: .42, yon: [1, -.5] }, () => SOL(() => a2_bebek({ x: 960, y: 900, s: 1.42, t, goz: 1, ...yuz })));
    ctx.fillStyle = '#fbf3df'; poly([[X + 20, -10], [X + 34, -10], [X - 18, H + 10], [X - 32, H + 10]]); ctx.fill(); ctx.strokeStyle = OL; ctx.lineWidth = 4; ctx.stroke();
    yazi('SEN', X / 2, 104, pop(lt, m - .32, .28), { size: 66 }); yazi('MURAD', X + (W - X) / 2, 104, pop(lt, m - .32, .28), { size: 66, rest: 2 }); }
  specks(12, 26, t, 'dust'); finish(t, { vig: .36 });
}

// ── c13 : on bir fincan, on bir yil ─────────────────────────────────────────────────────────
const a2_FN = Array.from({ length: 11 }, (_, i) => { const s = .33 * Math.pow(1.158, i); let x = 96; for (let j = 0; j < i; j++) x += 172 * .33 * Math.pow(1.158, j) * 1.07; return { s, x: x + 86 * s, y: 452 + 330 * s }; });   // y = taban
function c13(lt, dur, t) {
  const w = a2_ws(lt, t), son = w(45) + .10, u = lerp(-.25, 10, clamp((lt + .02) / son)), c = camGlide(lt / dur, { x: 932, y: 566, s: 1.0 }, { x: 960, y: 573, s: 1.038 }), tas = ss(son - .02, son + .34, lt), Z = a2_FN[10];
  bulanik(10, () => cam(c, () => { ctx.save(); ctx.translate(-420, -150); ctx.scale(1.25, 1.25); dukkan({ x: 960, y: 540 }, t, { kiris: 0 }); ctx.restore(); }));
  cam(c, () => {
    glow(1500, 200, 900, '#ffcf80', .30);
    // raf: bize dogru gelen kalas
    ink(P_poly([[-200, 520], [-200, 590], [2200, 1160], [2200, 890]]), PAL.ahsapHi, { shade: () => { for (let i = 1; i < 6; i++) line([[-200, 520 + i * 12], [2200, 890 + i * 46]], 2.6, rgba(OL, .24), false); glow(1500, 860, 700, '#ffd58a', .3); } }); ink(P_poly([[-200, 590], [2200, 1160], [2200, 1500], [-200, 1300]]), PAL.ahsapSh, { shade: () => { for (let i = 1; i < 7; i++) line([[-200, 600 + i * 60], [2200, 1170 + i * 50]], 3, rgba(OL, .3), false); } });
    a2_FN.forEach(f => golge(f.x - 14 * f.s, f.y - 2, 96 * f.s, .38));
    // tasan kahvenin golcugu: fincanin dibinden one yayilir
    if (tas > .55) { const k = ss(.55, 1, tas); cel(P_smooth([[Z.x - 60 - 150 * k, Z.y - 6 - 24 * k], [Z.x - 50 - 60 * k, Z.y - 22 - 14 * k], [Z.x + 40 * k, Z.y - 12], [Z.x + 60 * k, Z.y + 14 * k], [Z.x - 30, Z.y + 40 * k], [Z.x - 60 - 110 * k, Z.y + 16 * k]], .5), PAL.kahve, PAL.kahveSh, 4, 5, { lw: 3.6 }); ctx.fillStyle = rgba('#d9a066', .55); ctx.beginPath(); ctx.ellipse(Z.x - 60 - 70 * k, Z.y - 6 * k, 34 * k, 6 * k, .22, 0, TAU); ctx.fill(); }
    a2_isik({ ...ISIK.mum, a: .35, yon: [1, -.6], w: 5 }, () => { a2_FN.forEach((f, i) => { const d = clamp(u - i + .55), z = Math.sin(Math.PI * clamp((u - i + .5) / 1.3)) * .05; ctx.save(); ctx.translate(f.x, f.y); ctx.scale(1 + z, 1 - z); fincan(0, -84 * f.s, f.s, { dolu: d, kopuk: d > .8 ? 1 : 0 });
      if (i === 10 && tas > 0) olcek(f.s, () => { ctx.translate(0, -84); const q = Math.sin(t * 9) * 2; cel(P_smooth([[-76, -80], [-52, -96 - 8 * tas], [-18, -104 - 13 * tas + q], [22, -103 - 11 * tas - q], [56, -96 - 7 * tas], [78, -80], [40, -63], [-36, -61]], .5), PAL.kopuk, '#9a6636', 10, 6, { lw: 3.6, shade: () => { for (let j = 0; j < 12; j++) { ctx.strokeStyle = rgba('#f0cd98', .8); ctx.lineWidth = 2.6; ctx.beginPath(); ctx.arc((hash(j) - .5) * 120, -74 - hash(j + 3) * 34 * tas, 4 + hash(j + 7) * 6, 0, TAU); ctx.stroke(); } } });
        const L = 40 + 112 * tas; cel(P_smooth([[-68, -70], [-40, -61], [-38, -58 + L * .7], [-40, -56 + L], [-56, -56 + L], [-60, -58 + L * .6]], .4), PAL.kahve, PAL.kahveSh, 6, 0, { lw: 3.4 }); cel(P_smooth([[10, -60], [36, -64], [34, -60 + L * .38], [24, -52 + L * .56], [14, -60 + L * .36]], .4), PAL.kahve, PAL.kahveSh, 6, 0, { lw: 3.4 }); line([[-58, -50], [-54, -58 + L * .6]], 3, rgba('#d9a066', .6)); });
      ctx.restore(); }); });
    // gezen cezve + akan kahve
    const q = clamp(u, 0, 10), i0 = Math.floor(q), A = a2_FN[i0], B = a2_FN[Math.min(10, i0 + 1)], kk = q - i0, fx = lerp(A.x, B.x, kk), fy = lerp(A.y, B.y, kk), fs = lerp(A.s, B.s, kk), up = ss(son + .1, son + .36, lt), cx = fx + 128 * fs + up * 120, cy = fy - 330 * fs - up * 160, eg = -.62 + up * .5;
    if (up < .4) { const bx = fx + 14 * fs, y1 = fy - 150 * fs; ctx.save(); ctx.lineCap = 'round'; for (const [cl, ww] of [[OL, 24], [PAL.kahve, 16], [PAL.kahveHi, 5]]) { ctx.strokeStyle = cl; ctx.lineWidth = ww * fs * (1 - up * 2.4); ctx.beginPath(); ctx.moveTo(bx + 16 * fs, fy - 356 * fs); ctx.quadraticCurveTo(bx - 6 * fs, fy - 330 * fs, bx - 6 * fs + Math.sin(t * 30) * 2 * fs, y1); ctx.stroke(); } ctx.restore(); }
    a2_isik({ ...ISIK.mum, a: .35 }, () => cezve(cx, cy, fs * .98, { don: eg, t }));
    a2_FN.forEach((f, i) => { const a = clamp((u - i) * .6) * .5; if (a > 0) buhar(f.x, f.y - 170 * f.s, 210 * f.s, t + i, a, { n: 2 }); });
  });
  specks(13, 18, t, 'dust'); const n = Math.min(11, Math.max(1, Math.floor(u + 1))), z = pop(lt, son - .04, .3); yazi(String(n), 420, 236, 1, { size: n === 11 ? lerp(210, 170, eback(z)) : 150, rest: -4 }); finish(t);
}

// ── c14 : kendi boyunun iki kati tavada kahve kavuran cirak ─────────────────────────────────
function a2_tava(t, lt, at) {   // (0,0) sol el, tava saga uzanir. at: ziplama ani
  const px = 520, py = -112, z = clamp((lt - at) / .52);
  cel(P_seg([-70, 15], [330, -72], 20, 24, 8), PAL.ahsapHi, PAL.ahsapSh, 0, -7); cel(P_seg([286, -62], [400, -88], 17, 24, 5), '#6d6a70', '#45434a', 0, -7);
  cel(P_smooth([[px - 196, py], [px - 176, py + 52], [px - 100, py + 84], [px + 100, py + 84], [px + 176, py + 52], [px + 196, py]], .4), '#4d4a52', '#2c2a31', 40, -14); cel(P_ell(px, py, 198, 44), '#6d6a70', '#45434a', 0, 8); ink(P_ell(px, py + 4, 176, 34), '#241a16', { lw: 3 });
  const F = []; for (let i = 0; i < 58; i++) { const a = hash(i * 2.1) * TAU, r = Math.sqrt(hash(i + 31)), x = px + Math.cos(a) * r * 160, y = py + 2 + Math.sin(a) * r * 26, h = 60 + 250 * hash(i + 77), uc = hash(i + 9) > .35, kk = clamp(z * (1.15 + .3 * hash(i + 4)) - .06 * hash(i)); const ufak = Math.abs(Math.sin(t * (7 + 5 * hash(i)) + i)) * 9; F.push([x + (uc ? Math.sin(Math.PI * .5 * kk) * (hash(i + 5) - .62) * 130 * (kk < 1 ? 1 : .0) : 0), y - ufak - (uc && kk > 0 && kk < 1 ? 4 * kk * (1 - kk) * h : 0), i, kk]); }
  F.sort((a, b) => a[1] - b[1]).forEach(([x, y, i, kk]) => { ctx.save(); ctx.translate(x, y); ctx.rotate(hash(i) * 3 + kk * 7); cel(P_ell(0, 0, 14, 10), mixc('#6b3a1c', '#8c5526', hash(i + 3)), '#3d1f0f', 4, -3, { lw: 2.8 }); line([[-9, 1], [0, -2], [9, 1]], 2, '#2a1208'); ctx.restore(); });
}
// tek parca duman: D = [[x, y, r], …]
function a2_duman(D, col, sh) { ctx.fillStyle = OL; for (const [x, y, r] of D) if (r > 3) { ctx.beginPath(); ctx.arc(x, y, r + 4, 0, TAU); ctx.fill(); } ctx.fillStyle = sh; for (const [x, y, r] of D) if (r > 3) { ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fill(); } ctx.fillStyle = col; for (const [x, y, r] of D) if (r > 3) { ctx.beginPath(); ctx.arc(x + r * .14, y - r * .16, r * .80, 0, TAU); ctx.fill(); } }
function c14(lt, dur, t) {
  const w = a2_ws(lt, t), v = w(48), c = camGlide(lt / dur, { x: 928, y: 588, s: 1.28 }, { x: 968, y: 575, s: 1.347 }), eg = a2_k(lt, [[0, 0], [v - .26, 0], [v - .06, .07], [v + .06, -.10, eo], [v + .3, .02], [v + .5, 0]]), of = clamp((lt - (v + .06)) / .52), hap = lt > v + .2 && lt < v + .46;
  bulanik(6, () => cam(c, () => dukkan(c, t, { kiris: 0 })));
  cam(c, () => {
    glow(1110, 700, 620, PAL.kor, .5); golge(640, 938, 130, .42); golge(1130, 846, 190, .45);
    // ates: odunlar + kor + alev, ustunde demir sacayagi
    alev(1040, 1220, 826, 170, t, 5, { duman: false }); for (const [a, b] of [[[1010, 838], [1170, 812]], [[1250, 840], [1090, 810]], [[1060, 846], [1210, 842]]]) { cel(P_seg(a, b, 30, 26, 10), '#6b3f24', '#3c2012', 0, -8); ink(P_ell(a[0], a[1], 10, 14), '#c98a4a', { lw: 3 }); } for (let i = 0; i < 9; i++) ink(P_ell(1040 + i * 23, 850 + (i % 2) * 5, 14, 9), mixc('#e2602a', '#ffc45a', .5 + .5 * Math.sin(t * 4 + i * 2)), { lw: 2.6 });
    a2_isik({ ...ISIK.ocak, a: .48, yon: [1, .1], w: 7 }, () => { cocuk({ x: 640, y: 936, s: .98, t, yuz: hap ? 'kis' : lt > v - .02 ? 'mutlu' : 'duz', kask: 'takke', fx: lt > v + .5 ? .15 : .5, bak: [lt > v + .5 ? -.1 : .7, lt > v && lt < v + .3 ? -.7 : .1], is: of > .5 ? 1 : 0, egik: a2_k(lt, [[0, .03], [v - .1, .06], [v + .1, -.05], [v + .3, .12, eo], [v + .55, -.07, eo]]), don: eg * .35, onKol: 1,
      kolSol: { ab: -.86 - eg * .5, uz: 96, esya: () => { ctx.rotate(.86 + eg * .5); ctx.rotate(eg); a2_tava(t, lt, v); } }, kolSag: { ab: 1.24 - eg, uz: 118 } }); });
    // tavadan yuze dolan duman
    if (of > 0 && of < 1) a2_duman(Array.from({ length: 13 }, (_, i) => { const h = q => hash(i * 3.1 + q), k = clamp(of * 1.3 - h(1) * .3); return [lerp(1110, 590 + 90 * h(2), eo(k)) + (h(3) - .5) * 120, lerp(690, 500 - 150 * h(4), k), (46 + 52 * h(5)) * Math.sin(Math.PI * Math.pow(clamp(k), .7))]; }), '#b9a28f', '#84705f');
  });
  specks(14, 34, t, 'ember'); finish(t);
}

// ── c15 : dev taht, kucuk sultan ────────────────────────────────────────────────────────────
function a2_arkaBas(x, y, s, tip, col) {   // on planda sirti donuk divan uyesi (sarik + omuz)
  ctx.save(); ctx.translate(x, y); olcek(s, () => { cel(P_smooth([[-330, 560], [-290, 180], [-130, 76], [130, 76], [290, 180], [330, 560]], .4), col[0], col[1], 46, 0, { shade: () => line([[0, 80], [6, 560]], 4, rgba(OL, .4)) }); cel(P_rr(-60, -40, 120, 140, 34), '#c08a5e', '#93623e', 22, 0); cel(P_smooth([[-70, 96], [0, 60], [70, 96], [60, 124], [0, 96], [-60, 124]], .4), '#efe4cb', '#c7b795', 10, 0); for (const sg of [-1, 1]) cel(P_ell(sg * 98, -36, 18, 30), '#c08a5e', '#93623e', 5, 0);
    cel(P_smooth([[-96, -60], [-104, 0], [-60, 40], [60, 40], [104, 0], [96, -60]], .4), '#5e4a38', '#3f3025', 20, 0);
    if (tip) { cel(P_smooth([[-102, -44], [-110, -170], [-70, -268], [70, -268], [110, -170], [102, -44], [0, -34]], .35), '#f3ecdc', '#c6baa1', 50, 0); cel(P_smooth([[-104, -92], [0, -74], [104, -92], [106, -42], [0, -24], [-106, -42]], .35), '#dba33e', '#a87322', 16, 8, { shade: () => { for (let q = -3; q <= 3; q++) { ctx.fillStyle = '#a5281f'; ctx.beginPath(); ctx.arc(q * 30, -56 - Math.abs(q) * 3, 6, 0, TAU); ctx.fill(); } } }); cel(P_smooth([[-62, -264], [0, -278], [62, -264], [76, -150], [56, 24], [0, 46], [-56, 24], [-76, -150]], .4), '#fbf5e8', '#d6cbb2', 30, 0, { shade: () => { for (const q of [-28, 0, 28]) line([[q, -254], [q * 1.2, 36]], 3.4, rgba(OL, .22)); } }); }
    else { cel(P_smooth([[-76, -196], [-58, -286], [0, -308], [58, -286], [76, -196]], .4), '#8a3b30', '#5c241c', 22, 0); for (const [b, q, r] of [[-184, 116, 40], [-136, 138, 46], [-82, 130, 42]]) cel(P_ell(0, b, q, r, .04), '#f1e9d8', '#c7baa0', 28, -8); line([[-110, -120], [0, -150], [118, -128]], 3, rgba(OL, .3)); line([[-108, -72], [10, -98], [116, -76]], 3, rgba(OL, .3)); } }); ctx.restore();
}
function c15(lt, dur, t) {
  const w = a2_ws(lt, t), v = w(51), c = camGlide(lt / dur, { x: 942, y: 573, s: 1.0 }, { x: 968, y: 548, s: 1.05 }), KS = .77, OT = 742;
  const ky = a2_k(lt, [[0, 34], [.10, 40], [.40, 124, ei], [.47, 116], [v - .02, 118], [v + .16, 14, eo], [v + .3, 24]]), el = a2_k(lt, [[0, 0], [v - .30, 0], [v - .04, 1], [v + .16, 1.12, eo], [v + .30, 1.05], [v + .54, .0]]), sal = Math.sin(t * 5.2) * 10, it = a2_k(lt, [[v - .02, 0], [v + .14, 62, eo], [v + .26, 50], [v + .5, 0]]);
  bulanik(6, () => cam(c, () => saray(c, t)));
  cam(c, () => {
    huzme(1640, -40, 1600, 6, '#fff0c0', .22, t, 1.85, .9); golge(960, 1016, 560, .4);
    a2_isik({ ...ISIK.gunduz, yon: [1, -.5] }, () => { tahtOsm(960, 1010, 1.36);
      // arkalik: kapitone kadife, altin cerceve
      ctx.save(); ctx.translate(960, 1010); olcek(1.36, () => { cel(P_rr(-250, -580, 500, 380, [130, 130, 0, 0]), '#e0a93f', '#a87322', 26, 0); cel(P_rr(-226, -556, 452, 360, [112, 112, 0, 0]), '#94202e', '#5e121c', 54, 0, { shade: () => { for (let r = 0; r < 7; r++) for (let q = -4; q <= 4; q++) { const x = (q + (r % 2) * .5) * 62, y = -520 + r * 48; line([[x - 31, y - 24], [x, y], [x + 31, y - 24]], 3, rgba('#3a0a12', .55)); ctx.fillStyle = '#e0a93f'; ctx.beginPath(); ctx.arc(x, y, 5, 0, TAU); ctx.fill(); } } }); cel(P_rr(-300, -214, 600, 60, 26), '#c2473c', '#8c2b26', 0, -14); }); ctx.restore(); });
    a2_isik({ ...ISIK.gunduz, yon: [1, -.6], a: .35 }, () => { cel(P_rr(850, 968, 220, 34, 14), '#c2473c', '#8c2b26', 0, -9); for (const q of [872, 1034]) cel(P_rr(q, 1000, 16, 40, 5), '#e0a93f', '#a87322', 6, 0);
      cocuk({ x: 960, y: OT + 70 * KS, s: KS, t, giy: 'padisah', kask: 'kavuk', kaskY: ky, kaskA: a2_k(lt, [[0, 0], [.4, .07], [v, .07], [v + .16, -.05, eo], [v + .32, 0]]), yuz: lt > v ? 'duz' : 'uzgun', bak: [lt > v + .2 ? -.3 : 0, 0], otur: 1, onKol: el > .1, egik: a2_k(lt, [[0, 0], [.4, .06], [v, .05], [v + .16, -.04, eo], [v + .4, 0]]),
        kolSol: { ab: lerp(.36, 2.56, clamp(el)), uz: lerp(98, 138, el) + it }, kolSag: { ab: lerp(.36, 2.56, clamp(el)), uz: lerp(98, 138, el) + it },
        arka: () => { for (const sg of [-1, 1]) { const x = sg * 52, q = sal * sg; cel(P_seg([x, 560], [x + q * .6, 664], 50, 42, 12), '#7f2619', '#571509', 9, 0); cel(P_smooth([[x + q - 28, 640], [x + q + 28, 640], [x + q + sg * 7 + 36, 684], [x + q + sg * 9 + 30, 706], [x + q - 32 + sg * 4, 706], [x + q - 34, 680]], .4), '#c2473c', '#8c2b26', 8, 0); } },
        on: () => { /* kucak: dizler one gelir */ cel(P_smooth([[-86, 452], [86, 452], [126, 520], [122, 590], [66, 612], [0, 600], [-66, 612], [-122, 590], [-126, 520]], .42), '#9d2230', '#6a131f', 26, -10, { shade: () => { line([[0, 470], [4, 604]], 4, rgba(OL, .45)); ctx.strokeStyle = PAL.altin; ctx.lineWidth = 13; smooth([[-130, 572], [-66, 596], [0, 584], [66, 596], [130, 572]], false, .4); ctx.stroke(); } }); cel(P_rr(-82, 408, 164, 28, 8), PAL.altin, PAL.altinSh, 0, 6); ink(P_ell(0, 422, 14, 14), PAL.zumrut, { lw: 3.4 }); if (el <= .1) for (const sg of [-1, 1]) cel(P_ell(sg * 88, 474, 23, 22), '#e2ab7c', '#bf855a', 7, 0); } }); });
  });
  // on plan: divan uyeleri
  const d = lt * 26, bs = Math.sin(t * 1.6) * 3; a2_isik({ ton: '#b08478', a: .55, rim: '#ffe0a0', yon: [.6, -.8], w: 6, hale: .3 }, () => { a2_arkaBas(212 - d, 968 + bs, .92, 0, ['#3f6d52', '#284a37']); a2_arkaBas(1730 + d, 968 - bs, .94, 1, ['#a83228', '#731d17']); });
  specks(15, 24, t, 'dust'); okluAd('SULTAN MURAD', '11 yaşında', 420, 226, [776, 396], pop(lt, .04, .34), { size: 62 }); finish(t, { vig: .36 });
}

// ── at: saga yurur, Osmanli tore haşasi ───────────
// tek parca bacak: P merkez noktalari, R yaricaplar
function a2_uzuv(P, R, C, dx, dy, o = {}) { const n = P.length - 1, L = [], Q = []; P.forEach((p, i) => { const a = P[Math.max(0, i - 1)], b = P[Math.min(n, i + 1)], d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, q = [-(b[1] - a[1]) / d, (b[0] - a[0]) / d]; L.push([p[0] + q[0] * R[i], p[1] + q[1] * R[i]]); Q.push([p[0] - q[0] * R[i], p[1] - q[1] * R[i]]); }); cel(P_smooth([...L, ...Q.reverse()], .45), C[0], C[1], dx, dy, o); }
function a2_at(o) {
  const c = o.renk || ['#efe8dc', '#b9ad9d'], f = o.faz, t = o.t, Y = o.yon === -1 ? -1 : 1; ctx.save(); ctx.translate(o.x, o.y); if (o.yon === -1) ctx.scale(-1, 1); olcek(o.s, () => {
    const hop = Math.sin(f * 2) * 5, bac = (x, ph, arka) => { const on = x > 0, a = Math.sin(f + ph) * .24, b = Math.max(0, Math.cos(f + ph)) * (on ? .75 : .55), X = [x, -440 + hop], K = [X[0] + Math.sin(a) * 190, X[1] + Math.cos(a) * 190], F = [K[0] + Math.sin(a - b) * 184, K[1] + Math.cos(a - b) * 184], C = arka ? [c[1], mixc(c[1], '#2a1a14', .35)] : c, m = (p, q, k) => [lerp(p[0], q[0], k), lerp(p[1], q[1], k)], geri = on ? 0 : -14;
      a2_uzuv([X, m(X, K, .5), [K[0] + geri, K[1]], m(K, F, .25), m(K, F, .7), F, [F[0] + 6, F[1] + 18]], [on ? 62 : 78, on ? 44 : 52, on ? 34 : 32, 22, 19, 27, 21], C, (arka ? 12 : 18) * Y, 0); if (on) line([[K[0] - 14, K[1] - 12], [K[0] + 4, K[1] - 4], [K[0] + 18, K[1] - 14]], 3, rgba(OL, .35)); else line([[K[0] - 34, K[1] + 4], [K[0] - 18, K[1] + 18]], 3, rgba(OL, .4));
      ctx.save(); ctx.translate(F[0], F[1]); ctx.rotate(-(a - b) * .8); cel(P_smooth([[-28, 4], [28, 4], [48, 44], [-32, 44]], .16), '#5a463a', '#33251d', 10 * Y, 0); cel(P_smooth([[-30, -26], [26, -30], [32, -4], [30, 12], [-34, 12], [-36, -8]], .4), '#fbf6ea', '#cfc3b2', 8 * Y, 0, { lw: 3.4 }); ctx.restore(); };
    bac(-250, 2.2, true); bac(204, .3, true); bac(-196, 0, false); bac(262, 3.4, false);
    ctx.save(); ctx.translate(0, hop); cel(P_smooth([[-330, -600], [-200, -650], [40, -622], [200, -668], [330, -640], [340, -500], [250, -398], [40, -372], [-180, -382], [-320, -430], [-352, -520]], .5), c[0], c[1], 20 * Y, -26);
    // hasa: kirmizi kadife, altin sacak, puskuller
    const y = i => -430 + (i % 2 ? 10 : 0); cel(P_smooth([[-306, -660], [300, -668], [322, -540], [296, y(1)], [150, -412], [0, -408], [-150, -412], [-300, y(1)], [-326, -540]], .18), '#a3202c', '#6a131f', 0, -20, { shade: () => { ctx.fillStyle = '#e4b14a'; ctx.fillRect(-400, -446, 800, 9); ctx.fillRect(-400, -516, 800, 5); for (let i = -7; i <= 7; i++) { ctx.fillStyle = '#e4b14a'; smooth([[i * 44, -507], [i * 44 + 13, -481], [i * 44, -455], [i * 44 - 13, -481]], true, .35); ctx.fill(); ctx.fillStyle = PAL.turkuaz; ctx.beginPath(); ctx.arc(i * 44, -481, 5, 0, TAU); ctx.fill(); } } });
    for (let i = -9; i <= 9; i++) { const x = i * 32, s = Math.sin(t * 6 - i * .7) * 6; cel(P_smooth([[x - 7, -418], [x + 7, -418], [x + 11 + s, -376], [x + s, -366], [x - 11 + s, -376]], .3), '#e9b849', '#a87322', 4 * Y, 0, { lw: 2.8 }); ink(P_ell(x, -418, 7, 6), '#c2473c', { lw: 2.4 }); }
    ctx.restore(); }); ctx.restore();
}
// ── c16 : alay geciyor, cocuk cubbelerin arasindan basini uzatiyor ──────────────────────────
function c16(lt, dur, t) {
  const w = a2_ws(lt, t), g = w(53), c = camGlide(lt / dur, { x: 984, y: 570, s: 1.03 }, { x: 952, y: 560, s: 1.074 }), ac = eo((lt + .05) / .36), KS = .95;
  bulanik(8, () => cam(c, () => { sokak(c, t, 'gunduz', { fener: false }); for (let i = 0; i < 9; i++) { const x = -60 + i * 250; kisi({ kim: ['esnaf3', 'esnaf4', 'baba', 'esnaf2'][i % 4], x, y: 960, s: .78, t, faz: i }); } ctx.fillStyle = 'rgba(60,26,10,.22)'; ctx.fillRect(-300, -200, W + 600, H + 400); }));
  cam(c, () => {
    glow(1650, 60, 1000, '#ffe6a8', .45); golge(960, 966, 420, .35);
    const kx = lerp(944, 960, ac), eg = a2_k(lt, [[0, .13], [.3, -.03], [g, 0], [g + .35, -.08]]), kA = [lerp(.7, 2.0, ac) + Math.sin(t * 3) * .05, lerp(.7, 1.18, ac) - Math.sin(t * 3 + 1) * .05];
    a2_isik({ ...ISIK.gunduz, yon: [1, -.7], a: .5 }, () => { cocuk({ x: kx, y: 962, s: KS, t, yuz: 'saskin', kask: 'takke', is: 1, fx: a2_k(lt, [[0, .7], [g, .2], [g + .35, -.5]]), bak: [a2_k(lt, [[0, 1], [g - .05, .5], [g + .28, -.75]]), a2_k(lt, [[0, -.2], [g, -.4], [g + .28, -1]])], egik: eg, onKol: 1, kolSol: { ab: kA[0], uz: 80 }, kolSag: { ab: kA[1], uz: 80 } });
      const xs = lerp(832, 672, ac), xg = lerp(1088, 1252, ac); kisi({ kim: 'esnaf1', x: xs, y: 985, s: 1.22, t, don: lerp(0, -.035, ac), kolSag: kolHedef(1, -10, 430), kolSol: kolHedef(-1, 20, 450) }); kisi({ kim: 'esnaf2', x: xg, y: 985, s: 1.25, t, faz: 2, don: lerp(0, .035, ac), kolSol: kolHedef(-1, 10, 430), kolSag: kolHedef(1, -20, 450) });
      // cubbeleri aralayan kucuk eller
      for (const sg of [-1, 1]) { const ab = kA[sg < 0 ? 0 : 1], hx = kx + sg * (58 + Math.sin(ab) * 98) * KS, hy = 962 - (620 - 338 - Math.cos(ab) * 98) * KS; ctx.save(); ctx.translate(hx, hy); ctx.scale(sg, 1); ctx.rotate(Math.PI / 2 - ab); olcek(KS, () => { cel(P_rr(-34, -28, 28, 56, 6), '#efe4cb', '#c7b795', 6, 0, { lw: 3.6 }); cel(P_ell(8, 0, 25, 25), '#e2ab7c', '#bf855a', 7, 0); for (let i = 0; i < 3; i++) line([[14, -13 + i * 12], [30, -12 + i * 12]], 3, rgba(OL, .55), false); }); ctx.restore(); } });
    // onde: agir agir gecen at
    const ax = 1290 - lt * 410; ctx.fillStyle = rgba('#3a2010', .30); ctx.beginPath(); ctx.ellipse(ax, 1082, 900, 44, 0, 0, TAU); ctx.fill();
    a2_isik({ ton: '#c79a82', a: .55, rim: '#fff0c0', yon: [1, -.5], w: 8, hale: .35 }, () => a2_at({ x: ax, y: 1082, s: 2.12, yon: -1, t, faz: 1.0 + lt * 3.0 }));
  });
  specks(16, 34, t, 'dust'); finish(t, { vig: .36 });
}

// ── c17 : yuzuk ─────────────────────────────────────────────────────────────────────────────
// Bulanik alay + gunes arka plani. b = atin adim salinimi
function a2_alayArka(c, t, b) {
  ctx.fillStyle = vgrad(-100, 1100, [[0, '#e9a65c'], [.35, '#f6c47e'], [1, '#9c5a30']]); ctx.fillRect(-300, -200, W + 600, H + 400);
  para(c, .4, () => { for (let i = 0; i < 9; i++) { const x = ((i * 290 + t * 60) % 2610 + 2610) % 2610 - 260, h = 170 + 110 * hash(i); ctx.fillStyle = ['#a8663a', '#8f5030', '#b87a48'][i % 3]; ctx.fillRect(x, h, 280, 760); ctx.fillStyle = '#6e3524'; poly([[x - 24, h + 4], [x + 140, h - 76], [x + 304, h + 4]]); ctx.fill(); ctx.fillStyle = '#4a2a1a'; for (const q of [44, 164]) ctx.fillRect(x + q, h + 130, 66, 116); } });
  glow(1500, 170, 900, '#ff9c4a', .5); ctx.fillStyle = '#fff6d8'; ctx.beginPath(); ctx.arc(1500, 170, 118, 0, TAU); ctx.fill();
  para(c, .6, () => { for (let i = 0; i < 17; i++) { const x = ((i * 150 + t * 90) % 2550 + 2550) % 2550 - 240, y = 760 + 40 * hash(i), k = ['#4a3c70', '#33584a', '#8d5426', '#74402a', '#1e625f'][i % 5]; ctx.fillStyle = k; ctx.beginPath(); ctx.ellipse(x, y + 190, 92, 170, 0, 0, TAU); ctx.fill(); ctx.fillStyle = '#c08a60'; ctx.beginPath(); ctx.ellipse(x, y, 42, 50, 0, 0, TAU); ctx.fill(); ctx.fillStyle = '#ecdcbc'; ctx.beginPath(); ctx.ellipse(x, y - 44, 54, 34, 0, 0, TAU); ctx.fill(); }
    for (let i = 0; i < 3; i++) { const x = [500, 950, 1740][i] + (t - 25) * 26, s = Math.sin(t * 3 + i) * 18, r = [1, 0, 1][i]; ctx.fillStyle = '#4a2a1a'; ctx.fillRect(x, 20, 15, 800); ctx.fillStyle = r ? '#a5281f' : '#2f6048'; smooth([[x + 14, 40], [x + 130, 58 + s], [x + 250, 40 - s], [x + 244, 220 - s], [x + 130, 240 + s], [x + 14, 220]], true, .4); ctx.fill(); ctx.fillStyle = '#e0a93f'; ctx.fillRect(x + 14, 214, 226, 12); } });
  // isik yuvarlari
  for (let i = 0; i < 12; i++) { ctx.fillStyle = rgba('#ffeab0', .10 + .16 * hash(i + 3)); ctx.beginPath(); ctx.arc(900 + hash(i) * 1050 + (t - 25) * 9, 60 + hash(i + 7) * 620, 30 + 44 * hash(i + 1), 0, TAU); ctx.fill(); }
  // atin boynu, yelesi, kulaklari (sol): binici sagda, at sola gider
  ctx.save(); ctx.translate(0, b * 1.6); for (const x of [40, 210]) cel(P_smooth([[x - 46, 70], [x - 20, -40], [x + 16, -110], [x + 44, -20], [x + 52, 80]], .4), '#f6dcae', '#c4965f', 14, 0);
  cel(P_smooth([[-300, 1300], [-260, 560], [-140, 120], [20, 0], [260, 10], [360, 160], [420, 520], [600, 860], [800, 1300]], .4), '#fae0b2', '#cf9f68', 60, 0); line([[-240, 560], [40, 470], [330, 560]], 34, '#a3202c'); line([[-240, 560], [40, 470], [330, 560]], 10, '#e4b14a'); cel(P_smooth([[190, -20], [320, 10], [420, 170], [470, 400], [560, 640], [690, 860], [560, 850], [440, 720], [350, 540], [290, 330], [250, 140]], .5), '#d9b98e', '#a07d56', -26, 0); for (let i = 0; i < 8; i++) cel(P_ell(262 + i * 44 + i * i * 1.6, 40 + i * 112, 58, 74, .5), '#c79f68', '#86643f', 16, -10);
  ctx.restore();
}
// yuzuk karesi: kay 0…1 yuzugun parmak ucuna kaymasi. c52 ayni kadraji kitin elTut'uyla kurar.
// cocugun eli ve yuzugun yakin cekimi: c52'deki hatira karesiyle birebir ayni cizim (oradan yerel kopya)
function a2_tutUzay(o, fn) { ctx.save(); ctx.translate(o.x, o.y); if (o.yon === -1) ctx.scale(-1, 1); ctx.rotate(o.don || 0); olcek(o.s ?? 1, fn); ctx.restore(); }
function a2_zihgir(x, y, s, aci, o = {}) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(aci);
  olcek(s, () => {
    const G = [[-22, -36], [0, -38], [18, -31], [35, -17], [45, 0], [35, 17], [18, 31], [0, 38], [-22, 36], [-26, 0]], g = P_smooth(G, .42), Z = [[0, -18], [19, -12], [31, 0], [19, 12], [0, 18], [-8, 0]], u = o.usd ?? 1;   // u: +1 isik ustten (aci'ya gore ters donunce −1)
    if (o.bol) { ctx.fillStyle = rgba('#2a1006', .55); ctx.beginPath(); ctx.ellipse(0, 2, 15, 33, 0, 0, TAU); ctx.fill(); } if (o.golge !== false) { ctx.save(); ctx.translate(3.5, -6 * u); g(); ctx.fillStyle = rgba('#5a2408', .5); ctx.fill(); ctx.restore(); }
    cel(g, '#efb93f', '#a86f1c', -3 * u, 9 * u, { lw: 4.4, shade: () => {
      ctx.fillStyle = '#c98c28'; smooth([[-30, 40 * u], [-6, 34 * u], [22, 22 * u], [40, 6 * u], [60, 0], [60, 60 * u], [-30, 60 * u]].map(p => [p[0], -p[1]]), true, .3); ctx.globalAlpha = .55; ctx.fill(); ctx.globalAlpha = 1;
      ctx.fillStyle = '#fbe7a2'; smooth([[-12, 30 * u], [12, 28 * u], [34, 15 * u], [40, 4 * u], [30, 13 * u], [10, 23 * u], [-10, 25 * u]], true, .4); ctx.fill();
      // kasnak cizgisi + ic pah
      for (const [q, w, c] of [[-14, 3, '#8a5614'], [-18.5, 1.4, '#f8dc8c']]) { ctx.strokeStyle = c; ctx.lineWidth = w; ctx.beginPath(); ctx.moveTo(q, -40); ctx.quadraticCurveTo(q - 4, 0, q, 40); ctx.stroke(); }
      const ic = G.map(p => [p[0] * .84 + 2.4, p[1] * .84]); smooth(ic.slice(1, 8), false, .42); ctx.strokeStyle = '#8f5b16'; ctx.lineWidth = 1.5; ctx.stroke(); smooth(ic.slice(1, 8).map(p => [p[0] * .97, p[1] * .97]), false, .42); ctx.strokeStyle = rgba('#ffe9a8', .8); ctx.lineWidth = 1; ctx.stroke();
      // kalemkar kivrimlar
      ctx.strokeStyle = '#8f5b16'; ctx.lineWidth = 1.5; ctx.lineCap = 'round'; for (const sg of [-1, 1]) { ctx.beginPath(); ctx.arc(25, sg * 15.5, 3.6, sg > 0 ? -2.6 : 2.6 - 4.4, sg > 0 ? 1.8 : 2.6); ctx.stroke(); ctx.beginPath(); ctx.arc(5.5, sg * 25.5, 3.2, 0, 4.6); ctx.stroke(); ctx.beginPath(); ctx.moveTo(33, sg * 9); ctx.quadraticCurveTo(38, sg * 5, 39, 0); ctx.stroke(); }
      for (let i = -3; i <= 3; i++) { ctx.fillStyle = '#ffe08a'; ctx.beginPath(); ctx.arc(-21.5 - .25 * (3 - Math.abs(i)), i * 9.4, 1.7, 0, TAU); ctx.fill(); }
    } });
    // tasin yuvasi (inci dizisi) + zumrut
    ink(P_smooth(Z.map(p => [p[0] * 1.2 - 1.4, p[1] * 1.22]), .5), '#f6cd62', { lw: 2.2, col: '#7a4a10' });
    const M = [7.6, 0], T = Z.map(p => [lerp(M[0], p[0], .52), lerp(M[1], p[1], .52)]), F = ['#1fae74', '#17935f', '#0f7a4e', '#0b5f3d', '#138a59', '#25bd80'];
    ink(P_smooth(Z, .5), PAL.zumrut, { lw: 3, shade: () => {
      for (let i = 0; i < 6; i++) { const a = Z[i], b = Z[(i + 1) % 6], ta = T[i], tb = T[(i + 1) % 6], up = ((a[1] + b[1]) * u > 6), c = up ? '#3fd598' : F[i]; ctx.fillStyle = c; const ex = p => [M[0] + (p[0] - M[0]) * 1.3, p[1] * 1.3]; poly([ex(a), ex(b), tb, ta]); ctx.fill(); ctx.strokeStyle = rgba('#062a1c', .35); ctx.lineWidth = .8; ctx.stroke(); }
      const gr = ctx.createLinearGradient(0, 12 * u, 0, -12 * u); gr.addColorStop(0, '#49dfa3'); gr.addColorStop(.5, '#1fae74'); gr.addColorStop(1, '#0d6a44'); ctx.fillStyle = gr; smooth(T, true, .2); ctx.fill(); ctx.strokeStyle = rgba('#c9ffe6', .55); ctx.lineWidth = .9; ctx.stroke();
      if (o.kor) glow(9, 0, 27, '#5affb4', .6 * o.kor);
      ctx.fillStyle = rgba('#e6fff4', .92); poly([[1, 10.5 * u], [13, 8 * u], [10, 4.4 * u], [0, 6 * u]]); ctx.fill(); ctx.fillStyle = rgba('#b9ffe0', .7); poly([[17, -6 * u], [22, -3 * u], [20, -1.6 * u], [15, -4 * u]]); ctx.fill();
    } });
    for (const [a, b] of [[-4, -27], [-4, 27], [14, -22], [14, 22]]) { ink(P_ell(a, b, 5.3, 5.3), '#f6cd62', { lw: 1.2, col: '#7a4a10' }); ink(P_ell(a, b, 4, 4), '#d43a33', { lw: 1.5 }); ctx.fillStyle = rgba('#7d1216', .8); ctx.beginPath(); ctx.arc(a - .6, b - 1.2 * u, 2.4, 0, TAU); ctx.fill(); ctx.fillStyle = '#ff8d7e'; ctx.beginPath(); ctx.arc(a - .3, b + 1.4 * u, 1.25, 0, TAU); ctx.fill(); }
    if (o.isilti > 0 && o.isilti < 1) { ctx.save(); g(); ctx.clip(); ctx.globalCompositeOperation = 'lighter'; ctx.transform(1, 0, -.28, 1, 0, 0); const q = lerp(-70, 84, o.isilti), gr = ctx.createLinearGradient(q - 24, 0, q + 20, 0); for (const [k, a] of [[0, 0], [.42, .16], [.55, .62], [.66, .62], [.74, .1], [.82, .1], [.86, .4], [.92, .4], [1, 0]]) gr.addColorStop(k, rgba('#ffedb0', a)); ctx.fillStyle = gr; ctx.fillRect(q - 24, -60, 44, 120); ctx.restore(); }
    if (o.kor) glow(9, 0, 60, '#35e89c', .16 * o.kor);
  });
  ctx.restore();
}
function a2_kol(ka, r, Y, C, I, o) {
  const M = o.kim === 'murad' || !o.kim, yw = M ? 128 : 104, dn = rot2(I, [0, 0], -ka); ctx.save(); ctx.translate(176, 62); ctx.rotate(ka);
  const X = M ? 128 : 142, t = o.t || 0, sr = Math.sin(t * 1.6) * 4, govde = P_smooth([[X, -yw], [X + 160, -yw * 1.12], [X + 460, -yw * 1.4], [X + 980, -yw * 1.7], [X + 980, yw * 2.3], [X + 460, yw * 1.85 + sr], [X + 170, yw * 1.45 + sr], [X + 4, yw * 1.06 + sr * .5], [X - 14, 0]], .42);
  cel(govde, Y[0], Y[1], dn[0] * 26, dn[1] * 34, { shade: () => {
    for (const [a, b, w] of [[-.62, -.9, 30], [-.05, .1, 38], [.55, 1.05, 34]]) { ctx.fillStyle = rgba(mixc(Y[1], '#000000', .25), M ? .55 : .4); smooth([[X + 70, a * yw], [X + 420, (a + (b - a) * .5) * yw - w * .3], [X + 960, b * yw - w], [X + 960, b * yw + w], [X + 420, (a + (b - a) * .5) * yw + w * .6]], true, .4); ctx.fill(); }
    for (const [a, b] of [[-.8, -1.2], [-.3, -.35], [.3, .55], [.8, 1.5]]) line([[X + 58, a * yw], [X + 380, (a * .6 + b * .4) * yw], [X + 960, b * yw]], 3.2, rgba(OL, .34));
    // serit
    const yay = (dx, w, c) => { ctx.strokeStyle = c; ctx.lineWidth = w; ctx.beginPath(); ctx.ellipse(X + dx, 0, 36, yw * 1.08, 0, -1.7, 1.7); ctx.stroke(); }, sc = M ? '#4a4d70' : '#d9a13c', s2 = M ? '#7f84b4' : '#f3cf7c';
    yay(30, 21, sc); yay(20, 2.4, s2); yay(40, 2.4, s2); for (let i = -7; i <= 7; i++) { const a = i * .2, px = X + 30 + Math.cos(a) * 36, py = Math.sin(a) * yw * 1.08; ctx.fillStyle = s2; smooth([[px - 6, py], [px, py - 7], [px + 6, py], [px, py + 7]], true, .25); ctx.fill(); }
  } });
  ink(P_ell(X, 0, 36, yw * 1.03), o.astar ? o.astar[0] : M ? '#0c0d18' : '#8f8264', { shade: () => { ctx.fillStyle = o.astar ? o.astar[1] : M ? '#1c1e33' : '#b5a784'; ctx.beginPath(); ctx.ellipse(X - 12, 8, 30, yw * .96, 0, 0, TAU); ctx.fill(); ctx.fillStyle = o.astar ? o.astar[2] : M ? '#08080f' : '#7b6f53'; ctx.beginPath(); ctx.ellipse(X + 4, 10, 26, yw * .86, 0, 0, TAU); ctx.fill(); } });
  ctx.save(); ctx.beginPath(); ctx.rect(-300, -300, 300 + X, 600); ctx.ellipse(X, 0, 34, yw, 0, 0, TAU); ctx.clip();
  const w = M ? 60 : 50; cel(P_smooth([[-10, -w * .98], [70, -w * .9], [X + 60, -w * 1.02], [X + 60, w * 1.05], [70, w * .92], [-10, w * 1.04]], .3), C[0], C[1], dn[0] * 9, dn[1] * 16, { shade: () => { ctx.fillStyle = rgba('#5a2412', .5); smooth([[X - 4, -80], [X + 12, 0], [X - 4, 80], [X + 80, 80], [X + 80, -80]], true, .4); ctx.fill(); line([[20, -14], [70, -20], [X, -12]], 2.6, rgba(C[1], .9)); line([[30, 18], [80, 14], [X, 24]], 2.4, rgba(C[1], .8)); } }); ctx.restore();
  ctx.restore();
}
function a2_cocukEl(o, on) {
  const C = o.ten || TEN.cocuk, Y = YEN.padisah, b = o.bas || 0, T = p => rot2(p, [112, -34], b * ss(100, 40, p[0]));
  a2_tutUzay(o, () => {
    [[-30, 88], [6, 86], [41, 76]].forEach(([y, l]) => { parmak([[70, y - 6], [0, y - 5], [-l * .7, y - 2], [-l + 8, y + 4]], 24.5, 18.5, C, { dx: 4, dy: -9, lw: LW }); line([[-l * .72 + 4, y - 22], [-l * .72 - 2, y - 2], [-l * .72 + 3, y + 17]], 2.2, rgba(OL, .3)); });
    // egerin kasi: fildisi topuz, altin bilezik
    cel(P_smooth([[-34, 62], [34, 62], [46, 110], [62, 190], [-62, 190], [-46, 110]], .3), '#e0a93f', '#a87322', 14, 0, { shade: () => { ctx.fillStyle = rgba('#fbe39a', .8); poly([[14, 60], [24, 60], [38, 190], [24, 190]]); ctx.fill(); for (let i = -2; i <= 2; i++) { ctx.strokeStyle = '#8a5614'; ctx.lineWidth = 2.4; ctx.beginPath(); ctx.arc(i * 24, 124, 9, 0, TAU); ctx.stroke(); } line([[-70, 96], [0, 104], [70, 96]], 3, '#8a5614'); line([[-70, 148], [0, 158], [70, 148]], 3, '#8a5614'); } });
    cel(P_ell(0, 0, 80, 76), '#f6eedb', '#c9b994', 14, -16, { shade: () => { ctx.strokeStyle = rgba('#b99a5c', .8); ctx.lineWidth = 3; for (const q of [46, 53]) { ctx.beginPath(); ctx.ellipse(0, q - 26, 86, 40, 0, .25, 2.9); ctx.stroke(); } ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.ellipse(-30, -42, 22, 11, -.5, 0, TAU); ctx.fill(); } });
    a2_kol(.62, 1, Y, C, [.7, -1], { kim: 'cocuk', t: o.t, astar: ['#6a131f', '#8a1e2b', '#3d0a12'] });
    const e = P_smooth([[238, 34], [218, -4], [184, -44], [140, -68], [96, -74], [60, -69], [24, -56], [-6, -45], [-30, -33], [-41, -17], [-34, -2], [-12, 5], [16, 3], [42, -2], [62, 4], [74, 26], [72, 60], [88, 94], [124, 116], [166, 118], [204, 108]].map(T), .5);
    cel(e, C[0], C[1], 9, -15, { shade: () => { ctx.fillStyle = rgba(C[1], .45); smooth([[76, 30], [92, 10], [116, 26], [136, 62], [190, 110], [120, 130], [80, 90]], true, .5); ctx.fill(); ctx.fillStyle = rgba(C[2], .95); smooth([[50, -62], [96, -67], [140, -60], [176, -36], [140, -46], [96, -54], [56, -50]].map(T), true, .5); ctx.fill(); line([[104, 74], [138, 60], [176, 78]], 2.6, rgba(C[1], .7)); for (const q of [66, 76]) line([[q, -66], [q + 5, -56], [q + 3, -46]].map(T), 2.2, rgba(OL, .3)); } });
    line([[42, -2], [62, 4], [80, -4], [92, -16]].map(T), LW, OL);
    { const p = T([-20, -21]); ctx.save(); ctx.translate(p[0], p[1]); ctx.rotate(2.89 + b); ink(P_smooth([[-11, 8], [2, 10], [12, 7], [15, 0], [12, -7], [2, -9], [-11, -7], [-13, 0]], .5), C[2], { lw: 2.2, col: rgba(OL, .55), shade: () => { ctx.fillStyle = rgba('#fff', .6); ctx.beginPath(); ctx.ellipse(-1, 4, 7, 2.2, 0, 0, TAU); ctx.fill(); } }); ctx.restore(); }
    if (on) on(T);
  });
}
// kay: 0 = yerinde, 1 = basparmagin ucuna kaymis. b: atin adimiyla inip kalkma (px). c52 de bunu cagirabilir: a2_yuzukEl(t, kay, b)
const a2_YZ = (t, kay) => { const s = Math.sin(t * 3.2); return [56 - kay * 27, -30 + kay * 13 + s * 1.6, Math.atan2(18, -70) + .2 + s * .05 + kay * .22]; };   // yuzugun el uzayindaki yeri + acisi
function a2_yuzukEl(t, kay = 0, b = 0, isilti = 0) {
  const O = { ...YUZUK_KADRAJ, y: YUZUK_KADRAJ.y + b, t, bas: -.05 * kay + .015 * Math.sin(t * 3.2) };
  a2_cocukEl(O, () => { const [x, y, q] = a2_YZ(t, kay); ctx.save(); ctx.translate(x + 5, y + 11); ctx.rotate(q); ctx.scale(1.34, 1.34); ctx.fillStyle = rgba('#5a2a10', .34); smooth([[-22, -36], [0, -38], [18, -31], [35, -17], [45, 0], [35, 17], [18, 31], [0, 38], [-22, 36], [-26, 0]], true, .42); ctx.fill(); ctx.restore(); a2_zihgir(x, y, 1.3, q, { bol: true, isilti }); });
}
// kareyi yuzugun cevresinde karartir (ekran uzayi)
function a2_odak(x, y, k, r = 420) { if (k <= 0) return; ctx.save(); baseT(); const g = ctx.createRadialGradient(x, y, r, x, y, r * 2.7); g.addColorStop(0, 'rgba(34,12,4,0)'); g.addColorStop(1, `rgba(34,12,4,${.72 * k})`); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); ctx.restore(); }
function c17(lt, dur, t) {
  const w = a2_ws(lt, t), y = w(55), g = w(56), c = camGlide(lt / dur, { x: 965, y: 574, s: 1.02 }, { x: 990, y: 556, s: 1.092 }), b = Math.sin(t * 8.2) * 7;
  const kay = a2_k(lt, [[0, .08], [.16, -.04], [.26, .06], [.58, 1, ei], [.66, .88], [.74, .95], [g - .06, .95], [g + .14, -.10, eo], [g + .26, 0], [g + .46, .02], [dur, .30, ei]]), sars = Math.sin(t * 8.2 + 1) * .05;
  // iten parmak: dokunma noktasi yuzugun sol ust kenari
  const [rx, ry, rq] = a2_YZ(t, kay + sars), kn = rot2([30 * 1.3, 22 * 1.3], [0, 0], rq), dk = [876 + (rx + kn[0]) * 2.9 - 4, 619 + (ry + kn[1]) * 2.9 - 10], geri = a2_k(lt, [[y - .06, 1], [g - .08, 0, eio], [g + .18, 0], [g + .54, 1, eio]]);
  const od = ss(y - .22, y + .05, lt) * (1 - .55 * ss(g + .1, g + .5, lt)); bulanik(13, () => cam(c, () => a2_alayArka(c, t, b))); a2_odak(980, 545, od * .8, 380);
  cam(c, () => {
    glow(1500, 170, 560, '#ffb050', .34); glow(1500, 170, 250, '#ffeeb4', .95, 'source-over'); huzme(1500, 170, 1700, 8, '#fff0c0', .15, t, 1.9, 1.5);
    a2_isik({ ...a2_GUNES, a: .42, w: 9, hale: .55 }, () => {
      ctx.save(); ctx.translate(0, b); cel(P_smooth([[-300, 1400], [-200, 1130], [300, 1060], [640, 1006], [876, 980], [1100, 1006], [1500, 1090], [2100, 1160], [2300, 1400]], .4), '#8e1f2d', '#5e121c', 0, 30, { shade: () => { ctx.strokeStyle = '#e4b14a'; ctx.lineWidth = 12; smooth([[-200, 1180], [300, 1110], [640, 1054], [876, 1030], [1100, 1054], [1500, 1140], [2100, 1210]], false, .4); ctx.stroke(); } }); ctx.restore();
      a2_yuzukEl(t, kay + sars, b, clamp((lt - y + .04) / .6));
      if (geri < 1) el({ x: dk[0] - 313 - geri * 900, y: dk[1] - 151 + b - geri * 630, s: 1.95, poz: 'isaret', kim: 'cocuk', yen: YEN.padisah, kol: 1000, don: 2.18 });
    });
    const k = clamp((lt - y + .05) / .42), px = 876 + rx * 2.9, py = 619 + b + ry * 2.9; if (k > 0 && k < 1) parilti(px - 14, py - 12, 150, k, '#fffbe0'); glow(px, py, 430, '#ffe08a', .26 * Math.sin(Math.PI * clamp((lt - y + .12) / .9)));
  });
  a2_odak(985, 550, od * .4); cam(c, () => glow(1500, 170, 300, '#ffdc9a', .55 * od)); specks(17, 30, t, 'dust', { col: '#ffeab0' }); finish(t);
}

// ── c18 : kocaman gozler, icinde yuzuk ──────────────────────────────────────────────────────
function c18(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 960, y: 544, s: 1.0 }, { x: 960, y: 522, s: 1.032 }), k = eback(clamp((lt - .02) / .30)), R = lerp(118, 186, k), sk = '#e6b083', sh = '#c08457';
  cam(c, () => {
    ctx.fillStyle = sk; ctx.fillRect(-300, -300, W + 600, H + 600); glow(960, 420, 900, '#ffd9a0', .22); ctx.fillStyle = sh; smooth([[1590, -300], [1716, 200], [1730, 560], [1640, 1100], [2400, 1400], [2400, -300]], true, .4); ctx.fill();
    ctx.fillStyle = 'rgba(232,96,72,.30)'; for (const x of [230, 1690]) { ctx.beginPath(); ctx.ellipse(x, 880, 190, 90, 0, 0, TAU); ctx.fill(); }
    ctx.fillStyle = 'rgba(28,20,18,.42)'; for (const [x, y, a, q] of [[1600, 850, 120, 30], [110, 790, 96, 26], [980, 262, 84, 22]]) { ctx.beginPath(); ctx.ellipse(x, y, a, q, .25, 0, TAU); ctx.fill(); }
    for (const sg of [-1, 1]) { const x = 960 + sg * 372, y = 524, yk = 172 - 58 * k; taper(bez([x - sg * 226, yk + 74], [x - sg * 120, yk - 34], [x + sg * 80, yk - 40], [x + sg * 236, yk + 52], 20), 60, PAL.sac, [.22, .34]);
      ink(P_ell(x, y, 236 + 10 * k, 252 + 16 * k), '#fffdf6', { lw: 11, shade: () => { ctx.fillStyle = 'rgba(120,70,40,.22)'; ctx.beginPath(); ctx.ellipse(x, y - 250, 300, 110, 0, 0, TAU); ctx.fill();
        const px = x - 10 + Math.sin(t * 2) * 5, py = y + 6; ctx.fillStyle = '#5a3520'; ctx.beginPath(); ctx.arc(px, py, R + 24, 0, TAU); ctx.fill(); ctx.strokeStyle = OL; ctx.lineWidth = 6; ctx.stroke(); ctx.fillStyle = '#170d09'; ctx.beginPath(); ctx.arc(px, py, R, 0, TAU); ctx.fill(); glow(px, py, R * 1.1, '#ffb84a', .5);
        ctx.save(); ctx.beginPath(); ctx.arc(px, py, R - 8, 0, TAU); ctx.clip(); ctx.translate(px, py + 6); a2_zihgir(8, 0, 2.7 * lerp(.72, 1, k), Math.PI - .2 + Math.sin(t * 3.2) * .08, { golge: false }); ctx.restore(); ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.ellipse(px + 100, py - 118, 44, 32, .6, 0, TAU); ctx.fill(); ctx.beginPath(); ctx.arc(px - 112, py + 108, 16, 0, TAU); ctx.fill(); } });
      const pk = clamp((lt - .22 - (sg > 0 ? .06 : 0)) / .4); parilti(x + 40, y - 40, 70, pk, '#fffbe0'); }
    line([[930, 812], [962, 820], [996, 812]], 9, rgba(OL, .55));
    cel(P_smooth([[-300, -60], [200, 40], [420, 10], [640, 66], [880, 22], [1100, 70], [1330, 16], [1560, 60], [1760, 20], [2200, -40], [2200, -400], [-300, -400]], .4), PAL.sac, '#120c0a', 0, -14, { lw: 8 });
  });
  // on planda cubbe: ustunden bakiyor. yazi buraya
  const d = lt * 10; ctx.save(); ctx.translate(0, -d); a2_isik({ ton: '#e0b0a0', a: .35, rim: '#ffe6a6', yon: [0, -1], w: 7, hale: .3 }, () => { cel(P_smooth([[-200, 918], [300, 884], [960, 872], [1600, 886], [2120, 922], [2120, 1300], [-200, 1300]], .3), '#5a4a86', '#3c3060', 0, 40, { lw: 7, shade: () => { ctx.strokeStyle = '#d9a13c'; ctx.lineWidth = 14; smooth([[-200, 962], [300, 928], [960, 916], [1600, 930], [2120, 966]], false, .3); ctx.stroke(); for (let i = 0; i < 9; i++) line([[60 + i * 230, 960], [90 + i * 226, 1200]], 4, rgba(OL, .3)); } });
    for (const x0 of [236, 1452]) for (let i = 0; i < 4; i++) cel(P_smooth([[x0 + i * 58, 852], [x0 + 26 + i * 58, 834], [x0 + 52 + i * 58, 852], [x0 + 52 + i * 58, 926], [x0 + 26 + i * 58, 946], [x0 + i * 58, 926]], .5), '#eab98d', '#c98f62', 10, 0, { lw: 6 }); }); ctx.restore();
  specks(18, 16, t, 'dust'); yazi('üç beden büyük', 960, 984 - d, clamp(.4 + lt / .16), { size: 68, rest: -1.5 }); finish(t);
}

// ── c19 : baban ─────────────────────────────────────────────────────────────────────────────
function a2_bez(x, y, s, a, t) { ctx.save(); ctx.translate(x, y); ctx.rotate(a); olcek(s, () => { cel(P_smooth([[-96, -40], [-40, -72], [40, -58], [98, -24], [86, 40], [104, 116 + Math.sin(t * 6) * 8], [40, 150], [-10, 104], [-60, 140], [-104, 60]], .5), '#f4efe4', '#cbc3b2', 22, -8, { shade: () => { ctx.fillStyle = '#b8443a'; poly([[-120, 74], [120, 60], [120, 72], [-120, 86]]); ctx.fill(); line([[-50, -40], [-20, 20], [-40, 100]], 3, rgba(OL, .3)); line([[30, -40], [40, 30], [20, 100]], 3, rgba(OL, .3)); } }); }); ctx.restore(); }
function c19(lt, dur, t) {
  const w = a2_ws(lt, t), g = w(59), c = camGlide(lt / dur, { x: 960, y: 548, s: 1.0 }, { x: 979, y: 569, s: 1.04 }), e = eio(lt / .8), z = t * 9;
  bulanik(9, () => cam(c, () => { ctx.save(); ctx.translate(-760, -130); ctx.scale(1.32, 1.32); dukkan({ x: 960, y: 540 }, t, { kiris: 0 }); ctx.restore(); }));
  cam(c, () => {
    a2_isik({ ...ISIK.mum, a: .42, yon: [-1, -.3], w: 8 }, () => { portre({ kim: 'baba', x: lerp(1200, 1160, e), y: lerp(676, 738, e), s: lerp(1.24, 1.33, e), t, yon: -1, don: lerp(.0, -.07, e), egik: lerp(-.02, .08, e), kas: a2_k(lt, [[0, .1], [g, .1], [g + .2, -.4]]), bak: [lerp(.5, .3, e), lerp(.5, 1, e)], agiz: 'gulus' }); });
    a2_isik({ ...ISIK.mum, a: .42, yon: [-1, -.3], w: 7 }, () => { elTut({ x: 742, y: 832, s: 1.1, kim: 'baba', yen: YEN.baba, dolu: 0, t, don: -.10 + Math.sin(z) * .03 }); const bx = 604 + Math.cos(z) * 20, by = 846 + Math.sin(z) * 36; a2_bez(bx + 26, by - 4, .86, -.5 + Math.sin(z) * .16, t); el({ x: bx - 36, y: by + 18, s: .92, poz: 'yumruk', kim: 'baba', kol: 700, don: .62, yon: 1 }); });
  });
  specks(19, 26, t, 'ember'); okluAd('BABAN', 'usta kahveci', 430, 250, [905, 352], pop(lt, -.04, .28), { size: 68 }); finish(t);
}

// ── c20 : "Param yok." ──────────────────────────────────────────────────────────────────────
function c20(lt, dur, t) {
  const w = a2_ws(lt, t), y = w(61), s = w(62), c = camGlide(lt / dur, { x: 935, y: 550, s: 1.0 }, { x: 975, y: 541, s: 1.054 }), a = eo((lt + .06) / .32), Y = ['#5a4a86', '#3c3060'];
  bulanik(9, () => cam(c, () => { ctx.save(); ctx.translate(W, 0); ctx.scale(-1, 1); dukkan({ x: 960, y: 540 }, t, { kiris: 0 }); ctx.restore(); }));
  cam(c, () => {
    a2_isik({ ...ISIK.mum, a: .4, yon: [-1, -.35] }, () => { portre({ kim: 'esnaf1', x: 700, y: 676 + Math.sin(lt * 3) * 4, s: 1.2, t, kas: -.75, agiz: 'sirit', bak: [a2_k(lt, [[0, .1], [y, .1], [y + .2, .8]]), a2_k(lt, [[0, -.5], [y, -.5], [y + .2, 0]])], egik: a2_k(lt, [[0, -.05], [.4, .07], [s, .07], [s + .3, -.03]]) });
      for (const sg of [-1, 1]) el({ x: 700 + sg * lerp(330, 392, a), y: lerp(1010, 806, a) + Math.sin(t * 2.4 + sg) * 6, s: 1.02, yon: sg, don: lerp(.1, .22, a) + .05 * Math.sin(lt * 5), poz: 'avuc', kim: 'sen', yen: Y, kol: 640 }); });
    a2_isik({ ...ISIK.mum, a: .55, yon: [-1, -.3], w: 9 }, () => portre({ kim: 'baba', x: 1690, y: 800, s: 1.5, t, faz: 3, yon: -1, kas: a2_k(lt, [[0, .2], [y, .3], [y + .25, .95]]), kisik: lt > y + .04, bak: [a2_k(lt, [[0, .1], [y - .04, .1], [y + .14, 1]]), 0], agiz: 'sikik', egik: a2_k(lt, [[0, .0], [y, .0], [y + .3, .06]]) }));
    parilti(752, 520, 60, clamp((lt - s + .04) / .45));
  });
  specks(20, 24, t, 'ember'); balon('Param yok.', 1140, 190, 882, 508, pop(lt, .0, .28), { size: 62 }); finish(t);
}

// ── c21 : sirtinda sakladigi kese ───────────────────────────────────────────────────────────
function c21(lt, dur, t) {
  const w = a2_ws(lt, t), v = w(64), c = camGlide(lt / dur, { x: 915, y: 575, s: 1.05 }, { x: 893, y: 600, s: 1.096 }), hop = -Math.abs(Math.sin(lt * 7.5)) * 16 * (1 - ss(.5, .9, lt)), dus = Math.max(0, (lt - v - .02) / .46), Y = ['#5a4a86', '#3c3060'], para1 = (x, y, r, a = 0, e = .42) => { ctx.save(); ctx.translate(x, y); ctx.rotate(a); cel(P_ell(0, 0, r, r * e), '#f6cf62', '#b98328', r * .15, -r * .15, { lw: 4 }); ink(P_ell(0, 0, r * .62, r * .62 * e), null, { lw: 2.6, col: '#a87322' }); ctx.restore(); };
  bulanik(10, () => cam(c, () => { ctx.save(); ctx.translate(-300, -60); ctx.scale(1.15, 1.15); dukkan({ x: 960, y: 540 }, t, { kiris: 0 }); ctx.restore(); isik({ ...ISIK.mum, a: .4 }, () => portre({ kim: 'baba', x: 1560, y: 640, s: .92, t, faz: 3, yon: -1, kas: .5, bak: [.8, .1], agiz: 'sikik' })); }));
  cam(c, () => {
    const sirt = P_smooth([[330, -260], [470, -160], [980, -170], [1130, -40], [1210, 240], [1230, 700], [1290, 1400], [60, 1400], [120, 700], [130, 240], [200, 0]], .35);
    a2_isik({ ...ISIK.mum, a: .45, yon: [1, -.35], w: 9 }, () => {
      cel(sirt, Y[0], Y[1], 110, 0, { shade: () => { line([[672, -140], [664, 500], [676, 1300]], 5, rgba(OL, .45)); for (const [a, b] of [[300, 240], [440, 420], [900, 930], [1060, 1120]]) line([[a, 560], [b, 900], [b - 10, 1300]], 5, rgba(OL, .3)); for (const [a, b] of [[820, 760], [1010, 1060]]) line([[a, 60], [lerp(a, b, .5), 260], [b, 450]], 4, rgba(OL, .22));
        cel(P_smooth([[60, 456], [660, 500], [1300, 440], [1300, 556], [660, 606], [60, 566]], .3), '#e4d8bd', '#b9aa88', 0, 22, { shade: () => { for (let i = 0; i < 3; i++) line([[60, 484 + i * 25], [660, 528 + i * 25], [1300, 468 + i * 25]], 3.4, rgba(OL, .28)); } }); } });
      // ust kol + dirsek (solda), on kol arkadan ortaya gelir
      cel(P_smooth([[146, -40], [20, 180], [-50, 520], [-20, 700], [120, 760], [250, 690], [280, 420], [300, 120]], .45), mixc(Y[0], '#ffffff', .05), Y[1], 60, 0); line([[90, 600], [170, 640], [250, 610]], 5, rgba(OL, .5));
      ctx.save(); ctx.translate(0, hop); el({ x: 760, y: 640, s: 1.55, poz: 'uzat', kim: 'sen', yen: Y, kol: 520, don: 1.50, onde: () => { ctx.save(); ctx.rotate(-1.50); const q = Math.sin(lt * 7.5) * .05 + .06; ctx.save(); ctx.translate(4, 6); ctx.rotate(q); [[-26, -128, 22, -.5], [18, -136, 24, .3], [-4, -118, 24, -.1], [40, -120, 21, .7]].forEach(([x, y, r, a], i) => { if (i === 3 && dus > 0) return; para1(x, y + Math.sin(lt * 15 + i) * 2, r, a, .8); }); ctx.restore(); kese(4, 6, 1.28, { don: q, para: false }); ctx.restore(); } }); ctx.restore();
    });
    // agizdan kayip dusen para
    if (dus > 0 && dus < 1.4) { const u = dus, x = 832 + 190 * u, yy = 462 - 250 * u + 760 * u * u; ctx.save(); ctx.translate(x, yy); ctx.rotate(u * 5); const e = .25 + .75 * Math.abs(Math.cos(u * 8 + .4)); para1(0, 0, 37, 0, e); ctx.restore(); parilti(x + 14, yy - 16, 44, clamp((lt - v - .10) / .34), '#fff6c8'); }
  });
  specks(21, 22, t, 'ember'); finish(t);
}

// ── c22 : kirise kazinan soz ────────────────────────────────────────────────────────────────
function a2_harfX(w, h, n) { ctx.save(); ctx.font = `900 ${h * .5}px Slab`; ctx.letterSpacing = h * .05 + 'px'; const s = `${KURAL[0]}, ${KURAL[1]}`, W0 = ctx.measureText(s).width, a = ctx.measureText(s.slice(0, n)).width; ctx.restore(); return -W0 / 2 + a; }   // n harf sonrasi x (kiris uzayi)
function c22(lt, dur, t) {
  const w = a2_ws(lt, t), KW = 1640, KH = 214, KY = 372, c = camGlide(lt / dur, { x: 985, y: 518, s: 1.055 }, { x: 960, y: 500, s: 1.102 }), N = 20, vur = [-.06, .14, .32], x0 = a2_harfX(KW, KH, N - 2), x1 = a2_harfX(KW, KH, N);
  const kz = a2_k(lt, [[0, .30], [vur[1], .34], [vur[1] + .05, .66, eo], [vur[2], .7], [vur[2] + .06, 1, eo]]), kx = lerp(x0, x1 + 6, kz), git = ss(.42, .66, lt), vk = vur.reduce((m, v) => Math.max(m, lt >= v - .12 && lt < v + .14 ? (lt < v ? ei((lt - v + .12) / .12) : 1 - (lt - v) / .14) : 0), 0), par = .5 + .5 * Math.sin(t * 7) * .4;
  bulanik(8, () => cam(c, () => { para(c, .7, () => { tahtaDuvar(-300, W + 300, -200, 1300, '#8a5a34', '#5a3620', 3); }); raf(120, 90, 4, .5); raf(1500, 90, 5, .5); glow(960, 900, 1100, PAL.kor, .25); }));
  cam(c, () => {
    // davlumbaz + tugla ocak agzi
    a2_isik({ ...ISIK.ocak, yon: [0, 1], a: .5, w: 6 }, () => { cel(P_smooth([[560, 300], [700, 40], [740, -260], [1180, -260], [1220, 40], [1360, 300]], .2), PAL.bakir, PAL.bakirSh, 120, 0, { shade: () => { ctx.fillStyle = rgba(PAL.bakirHi, .7); poly([[1140, 300], [1080, 40], [1080, -260], [1120, -260], [1130, 40], [1230, 300]]); ctx.fill(); } });
      ink(P_rr(222, 470, 1476, 1000, 10), '#5a2c1c'); for (let r = 0; r < 10; r++) for (let q = -5; q <= 5; q++) { const px = 960 + (q + (r % 2) * .5) * 140, py = 522 + r * 78; if (px > 1660 || Math.abs(px - 960) < 210 && r > 1) continue; ink(P_rr(px - 66, py - 36, 132, 71, 9), mixc('#a9563a', q % 3 ? '#7f3c28' : '#c27a52', hash(q * 3 + r) * .7), { lw: 3.4 }); }
      // kemer taslari
      for (let i = 0; i < 13; i++) { const a = Math.PI * (1 + i / 12), px = 960 + Math.cos(a) * 366, py = 966 + Math.sin(a) * 330; ctx.save(); ctx.translate(px, py); ctx.rotate(a + Math.PI / 2); cel(P_rr(-46, -44, 92, 86, 10), i % 2 ? '#b8623f' : '#d08a5c', '#7f3c28', 0, -10, { lw: 3.6 }); ctx.restore(); } });
    ctx.fillStyle = '#1a0906'; ctx.beginPath(); ctx.moveTo(640, 1500); ctx.lineTo(640, 966); ctx.ellipse(960, 966, 320, 286, 0, Math.PI, TAU); ctx.lineTo(1280, 1500); ctx.closePath(); ctx.fill(); ctx.strokeStyle = OL; ctx.lineWidth = LW; ctx.stroke(); glow(960, 1010, 620, PAL.kor, .7); alev(720, 1200, 1100, 330, t, 6, { duman: false });
    a2_isik({ ton: '#ffc48e', a: .4, rim: '#ffab52', yon: [0, 1], w: 7, hale: .5 }, () => { ctx.save(); ctx.translate(960, KY + vk * 3); kiris(0, 0, KW, (kx + KW / 2) / KW, { h: KH }); for (const q of [-1, 1]) for (const r of [-.28, .28]) ink(P_ell(q * (KW / 2 - 46), r * KH, 11, 11), '#6a6570', { lw: 3.4 }); ctx.restore(); });
    // atesin yazida gezinen isigi
    glow(lerp(380, 1500, ss(.4, 1.12, lt)), KY + 60, 420, '#ffb45a', .16 * par * ss(.38, .6, lt));
    // keski + tokmak
    const X = 960 + kx, dx = git * 760, dy = -git * 260; if (git < 1) a2_isik({ ...ISIK.ocak, a: .4, yon: [0, 1] }, () => {
      ctx.save(); ctx.translate(X + 8 + dx, KY + 18 + dy); ctx.rotate(.62); cel(P_poly([[-15, 0], [15, 0], [21, -96], [-21, -96]]), PAL.celikHi, PAL.celikSh, 8, 0); cel(P_rr(-25, -292, 50, 206, 16), '#a8643a', '#6e3c1f', 12, 0); cel(P_rr(-30, -308, 60, 26, 9), PAL.altin, PAL.altinSh, 10, 0); ctx.restore();
      el({ x: X + 108 + dx, y: KY - 124 + dy, s: .98, poz: 'yumruk', kim: 'baba', kol: 1100, don: -1.92 });
      // tokmak: keskinin basina iner
      ctx.save(); ctx.translate(X + 8 + dx + Math.sin(.62) * 316, KY + 18 + dy - Math.cos(.62) * 316); ctx.rotate(.62 - .55 * (1 - vk)); cel(P_seg([30, -44], [470, -60], 34, 34, 10), PAL.ahsapHi, PAL.ahsapSh, 0, -9); cel(P_rr(-66, -128, 132, 126, 20), '#b07a48', '#7a4c28', 24, 0, { shade: () => { for (const q of [-96, -34]) { ctx.fillStyle = '#5a3a20'; ctx.fillRect(-80, q, 160, 9); } } }); ctx.restore(); });
    // yongalar + talas
    vur.forEach((v, j) => { const u = (lt - v) / .6; if (u <= 0 || u >= 1) return; const xx = 960 + lerp(x0, x1, (j + .7) / 3); for (let i = 0; i < 7; i++) { const h = q => hash(j * 31 + i * 5.3 + q), px = xx + 20 + (h(1) - .4) * 620 * u, py = KY + 74 - (150 * h(2)) * u * (1 - u) * 3 + (180 + 240 * h(6)) * u + 640 * u * u; ctx.save(); ctx.translate(px, py); ctx.rotate(h(3) * 6 + u * 9 * (h(4) - .5)); cel(P_smooth([[-22, -4], [0, -11], [22, -2], [9, 8], [-13, 7]], .4), '#e2b67e', '#a9713f', 4, 0, { lw: 2.8 }); ctx.restore(); } });
    for (let i = 0; i < 26; i++) { const u = (lt - .1 - hash(i) * .5) / .6; if (u <= 0 || u >= 1) continue; ctx.fillStyle = rgba('#f0cf9c', .8 * (1 - u)); ctx.beginPath(); ctx.arc(960 + lerp(x0 - 30, x1 + 40, hash(i + 5)) + Math.sin(u * 6 + i) * 8, KY + 66 + u * u * 340, 2.5 + 2.5 * hash(i + 2), 0, TAU); ctx.fill(); }
    // cocuk arkadan, yukari bakiyor
    a2_isik({ ton: '#8a5a48', a: .6, rim: '#ff9c42', yon: [.45, -1], w: 9, hale: .6 }, () => { ctx.save(); ctx.translate(500, 948 - eo(lt / .5) * 24); ctx.rotate(a2_k(lt, [[0, -.10], [.55, .06]])); olcek(1.12, () => { cel(P_smooth([[-210, 400], [-186, 176], [-90, 104], [90, 104], [186, 176], [210, 400]], .4), '#23807c', '#155552', 34, 0); cel(P_smooth([[-86, 112], [0, 88], [86, 112], [70, 142], [0, 118], [-70, 142]], .4), '#efe4cb', '#c7b795', 10, 0); for (const sg of [-1, 1]) cel(P_ell(sg * 148, -14, 22, 30), '#e2ab7c', '#bf855a', 5, 0); cel(P_smooth([[-146, -60], [-150, 30], [-110, 104], [0, 126], [110, 104], [150, 30], [146, -60], [0, -140]], .5), PAL.sac, '#120c0a', 24, 0, { shade: () => { for (const q of [-80, -28, 28, 80]) line([[q, -20], [q * 1.1, 50], [q * .8, 112]], 4, '#3b2a23'); } }); cel(P_smooth([[-152, -26], [-144, -110], [-84, -176], [0, -194], [84, -176], [144, -110], [152, -26], [0, 6]], .45), '#7a3a2a', '#53241a', 36, 0, { shade: () => { ctx.fillStyle = '#e0a93f'; for (let i = -5; i <= 5; i++) { ctx.beginPath(); ctx.arc(i * 28, -44 + Math.cos(i * .28) * 18, 7, 0, TAU); ctx.fill(); } for (const x of [-70, 0, 70]) line([[x, 0], [x * .5, -190]], 3, rgba(OL, .35)); } }); }); ctx.restore(); });
  });
  specks(22, 40, t, 'ember'); finish(t);
}
