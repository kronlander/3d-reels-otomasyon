// a1_kanca.js : kanca, c01–c10 (0–17.12 sn). Yerel yardimcilar a1_ on ekiyle.

// ── yardimcilar ─────────────────────────────────────────────────────────────────────────────
// anahtar kareler: K = [[t, deger|dizi, ease?], …]
function a1_k(x, K) {
  if (x <= K[0][0]) return K[0][1];
  for (let i = 1; i < K.length; i++) if (x < K[i][0]) { const [a, v] = K[i - 1], [b, u, e] = K[i], q = (e || eio)((x - a) / (b - a)); return Array.isArray(v) ? v.map((m, j) => lerp(m, u[j], q)) : lerp(v, u, q); }
  return K[K.length - 1][1];
}
// dizi uzerinden kol acisi: K = [[t, [x, y, ters?, tur?, kat?], ease?], …] (tur: omuz acisina, kat: dirsek acisina 2π ekler; kol obur yandan dolasir)
function a1_kol(lt, sg, K) {
  return (([ab, bend]) => ({ ab, bend }))(a1_k(lt, K.map(([t, [x, y, ters, tur, kat], e]) => { const h = kolHedef(sg, x, y, { ters: !!ters }); let a = h.ab; if (a < -Math.PI / 2) a += TAU; if (a > Math.PI * 1.5) a -= TAU; return [t, [a + (tur || 0) * TAU, h.bend + (kat || 0) * TAU], e]; })));
}
// Catmull-Rom ile siklastirilmis noktalar (taper/line icin puruzsuz egri)
function a1_sik(P, n = 9) { const R = [], g = i => P[clamp(i, 0, P.length - 1)]; for (let i = 0; i < P.length - 1; i++) for (let j = 0; j < n; j++) { const u = j / n, a = g(i - 1), b = g(i), c = g(i + 1), d = g(i + 2), f = q => .5 * (2 * b[q] + (c[q] - a[q]) * u + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * u * u + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * u * u * u); R.push([f(0), f(1)]); } R.push(P[P.length - 1]); return R; }
// konturu olmayan yumusak toz bulutu (iki ton). k 0…1
function a1_toz(x, y, r, k, o = {}) {
  if (k <= 0 || k >= 1) return; const n = o.n || 8, e = eo(k), M = []; for (let i = 0; i < n; i++) { const h = j => hash(i * 7.1 + j + (o.seed || 0)), d = (i + .5) / n * 2 - 1; M.push([x + d * r * (.30 + .85 * e), y - (.08 + .40 * h(1)) * r * e * (o.yuk ?? 1), r * (.17 + .17 * h(2)) * (.5 + .75 * e) * (1 - .5 * k)]); }
  ctx.save(); ctx.globalAlpha = Math.pow(1 - k, 1.2) * (o.a ?? .85); const G = ctx.globalAlpha; for (const [c, dx, dy, q, al] of [[mixc(o.col || '#ead6b0', o.sh || '#c9a878', .45), 0, 0, 1, 1], [o.col || '#ead6b0', .22, -.26, .62, .9]]) { ctx.globalAlpha = G * al; ctx.fillStyle = c; ctx.beginPath(); for (const [a, b, s] of M) { ctx.moveTo(a + dx * s + s * q, b + dy * s); ctx.arc(a + dx * s, b + dy * s, s * q, 0, TAU); } ctx.fill(); } ctx.restore();
}
// kitin mangali, alevin ici daha turuncu (karanlikta yesile kacmasin)
function a1_mangal(x, y, s, t, seed = 1, a = .28) { glow(x, y - 150 * s, 360 * s, PAL.fire2, a + .10 + .04 * Math.sin(t * 7 + seed)); ctx.save(); ctx.translate(x, y); olcek(s, () => { for (const sg of [-1, 0, 1]) line([[sg * 20, -90], [sg * 62, 0]], 9, '#3a2c25', false); flame(0, -118, 176, t, seed, { cols: ['#d8401c', '#f47c22', '#ffb648'] }); flame(-34, -120, 92, t + 1.7, seed + 3, { cols: ['#d8401c', '#f47c22', '#ffb648'] }); cel(P_smooth([[-86, -128], [86, -128], [58, -76], [-58, -76]], .3), PAL.altin, PAL.altinSh, 14, 0); }); ctx.restore(); }
// kitin gokyuzu, gunes diski huzmelerin ustunde duz kalsin
function a1_bozkir(c, t, saat, o) { gok(c, t, saat, o); para(c, .1, () => { ctx.fillStyle = mixc(GOK[saat].gunes, '#ffe9a8', .35); ctx.beginPath(); ctx.arc(o.gx, o.gy, o.gr, 0, TAU); ctx.fill(); ctx.fillStyle = GOK[saat].gunes; ctx.beginPath(); ctx.arc(o.gx + o.gr * .05, o.gy - o.gr * .05, o.gr * .86, 0, TAU); ctx.fill(); }); bozkir(c, t, saat, { ...o, gok: false }); }
// figuru ayri katmana cizer, ustune isik/renk boyar (yalniz figurun icine), kenar isigi ekler.
// o.boya: ekran uzayinda source-atop boyama; o.rim = { dx, dy, col, a } isigin geldigi yon (dx saga, dy yukari)
function a1_fig(fn, o = {}) {
  const L = layer('a1_fig'), g = L.getContext('2d'); g.setTransform(ctx.getTransform()); withCtx(g, fn);
  if (o.boya) withCtx(g, () => { ctx.save(); baseT(); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-atop'; o.boya(); ctx.restore(); });
  ctx.save(); baseT(); ctx.drawImage(L, 0, 0, W, H);
  for (const r of [].concat(o.rim || [])) { const R = layer('a1_rim'), h = R.getContext('2d'), X = Math.ceil(Math.abs(r.dx) * SC) + 1, Y = Math.ceil(Math.abs(r.dy) * SC) + 1; h.drawImage(L, 0, 0); h.globalCompositeOperation = 'destination-out'; h.drawImage(L, -r.dx * SC, r.dy * SC); h.globalCompositeOperation = 'source-in'; h.fillStyle = r.col; h.fillRect(0, 0, R.width, R.height);
    h.globalCompositeOperation = 'source-over'; h.clearRect(0, 0, X, R.height); h.clearRect(R.width - X, 0, X, R.height); h.clearRect(0, 0, R.width, Y); h.clearRect(0, R.height - Y, R.width, Y);   // kadraj kenarinda sahte cizgi olmasin
    ctx.globalAlpha = r.a ?? 1; ctx.drawImage(R, 0, 0, W, H); ctx.globalAlpha = 1; }
  ctx.restore();
}
const a1_dolgu = (col, a) => { ctx.fillStyle = rgba(col, a); ctx.fillRect(0, 0, W, H); };
const a1_isik = (x, y, r, col, a) => { const g = ctx.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, rgba(col, a)); g.addColorStop(1, rgba(col, 0)); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); };
const a1_gecis = (x0, y0, x1, y1, S) => { const g = ctx.createLinearGradient(x0, y0, x1, y1); S.forEach(([k, c]) => g.addColorStop(k, c)); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); };
// yerel +y eksenini ekranda verilen aciya cevirir (elde tutulan esyalarin dunya yonu)
function a1_yonel(aci, fn) { const m = ctx.getTransform(), a = Math.atan2(m.b, m.a); ctx.save(); ctx.rotate(aci - Math.PI / 2 - a); fn(); ctx.restore(); }
// egri kilic: (0,0) kabza, +y namlu. eg = egrilik (+ sola)
function a1_kilic(L = 430, eg = 1, sap = true) {
  if (sap) { cel(P_rr(-9, -40, 18, 70, 7), PAL.deri, PAL.deriSh, 5, 0); ink(P_ell(eg * -5, -44, 13, 11), PAL.altin, { lw: 3 }); }
  const n = 10, A = [], B = []; for (let i = 0; i <= n; i++) { const f = i / n, y = 36 + f * L, x = eg * Math.pow(f, 1.9) * L * .24, w = f < .68 ? 15 : lerp(20, 1, Math.pow((f - .68) / .32, 1.4)); A.push([x + eg * w * .9, y - (f > .9 ? 8 : 0)]); B.push([x - eg * w, y]); }
  cel(P_smooth([...A, ...B.reverse()], .5), PAL.celikHi, PAL.celikSh, eg * -8, 0); line(A.slice(1, 8).map(p => [p[0] - eg * 15, p[1] + 4]), 2.6, rgba(OL, .35));
  if (sap) { cel(P_smooth([[-44, 26], [-40, 18], [40, 18], [44, 26], [40, 40], [-40, 40]], .3), PAL.altin, PAL.altinSh, 0, 5); }
}
// halat: nokta dizisi boyunca (egri)
function a1_ip(P, w = 16) {
  const D = P.length === 4 ? bez(...P, 40) : P; const st = (c, ww) => { poly(D, false); ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.strokeStyle = c; ctx.lineWidth = ww; ctx.stroke(); };
  st(OL, w + 9 * LWK); st('#c9a56a', w); ctx.save(); ctx.translate(0, w * .2); st('rgba(122,90,45,.55)', w * .5); ctx.restore();
  let acc = 0; for (let i = 1; i < D.length; i++) { const dx = D[i][0] - D[i - 1][0], dy = D[i][1] - D[i - 1][1], d = Math.hypot(dx, dy); acc += d; if (acc < w * .9) continue; acc = 0; const ux = dx / d, uy = dy / d, r = w * .46; ctx.beginPath(); ctx.moveTo(D[i][0] - uy * r - ux * r * .7, D[i][1] + ux * r - uy * r * .7); ctx.lineTo(D[i][0] + uy * r + ux * r * .7, D[i][1] - ux * r + uy * r * .7); ctx.strokeStyle = rgba(OL, .5); ctx.lineWidth = 2.6 * LWK; ctx.stroke(); }
}
// Bizans imparatoru, tacı ayri: o.tac = egim, o.tacY = kayma. Kit'in bas donusumu tekrarlanir.
function a1_romen(o) {
  kisi({ kim: 'romen', ...o, kask: false, on: A => {
    const br = Math.sin((o.t || 0) * 2.1 + (o.faz || 0)) * .5 + .5; ctx.save(); ctx.translate(0, 206 - br * 2.2); ctx.rotate(o.egik || 0);
    olcek(1.12, () => { ctx.translate(0, -206); ctx.translate(o.tacX || 0, (o.tacY || 0) + 46); ctx.rotate(o.tac || 0); ctx.translate(0, -46); kKask('tac', KISI.romen, o.t || 0, (o.fx || 0) * 13, o); }); ctx.restore(); if (o.on) o.on(A); } });
}
// ruzgarda savrulan pelerin (govde uzayi, sola dogru)
function a1_pelerin(t, L = 620, kal = 0, o = {}) {
  const n = 10, U = [], D = [];
  for (let i = 0; i <= n; i++) { const f = i / n, d = Math.sin(t * 5.4 - i * .85) * (6 + 44 * f), y = 236 + kal * f - 34 * Math.sin(f * Math.PI) + d; U.push([-64 - f * L, y]); D.push([-20 - f * L * .93, y + 120 + 250 * Math.pow(f, .65) + Math.sin(t * 4.1 - i * .7 + 1) * 16 * f]); }
  const e = Math.sin(t * 5.4 - n * .85) * 20, P = [[112, 224], ...U, [-64 - L - 34 + e, (U[n][1] + D[n][1]) / 2], ...D.slice().reverse(), [104, 520]], q = P_smooth(P, .5);
  cel(q, o.col || PAL.kizil, o.sh || PAL.kizilSh, 0, -34, { shade: () => {
    for (const f of [.28, .52, .76]) line(U.map((u, i) => [lerp(u[0], D[i][0], f), lerp(u[1], D[i][1], f) + 6]).slice(1), 3, rgba(OL, .35));
    line(D.map(p => [p[0], p[1] - 20]), 16, PAL.altin); line([[U[n][0] + 14, U[n][1]], [U[n][0] - 14 + e, (U[n][1] + D[n][1]) / 2], [D[n][0] + 14, D[n][1]]], 16, PAL.altin); } });
}
// at(): kitteki atin sahlanabilen kopyasi. sah = sahlanma acisi (rad), amp = adim genligi 0…1, faz = adim fazi, pen = on ayaklarin havadaki oynamasi
function a1_at(o) {
  const c = o.renk || ['#7a4a2c', '#573220'], ye = o.yele || '#24160f', k = o.amp ?? 0, f = o.faz || 0, t = o.t || 0, R = o.sah || 0, rz = o.ruz ?? 0;
  ctx.save(); ctx.translate(o.x, o.y); olcek(o.s, () => {
    const hop = k * Math.sin(f * 2) * 16, H0 = [-220, -430], dus = R * 74, dn = (x, y) => { const p = rot2([x, y], H0, -R); return [p[0], p[1] + dus]; };
    const ayak = (F, a, col) => { ctx.save(); ctx.translate(F[0], F[1]); ctx.rotate(-a); cel(P_smooth([[-25, 0], [23, 0], [38, 44], [-27, 44]], .2), '#2e211b', '#1c1310', 6, 0); ctx.restore(); };
    const bac = (X, a, b, arka) => { const K = [X[0] + Math.sin(a) * 190, X[1] + Math.cos(a) * 190], F = [K[0] + Math.sin(a - b) * 196, K[1] + Math.cos(a - b) * 196], col = arka ? [c[1], mixc(c[1], '#000000', .2)] : c; cel(P_limb(X, K, 58, 31), col[0], col[1], 16, 0); cel(P_limb(K, F, 29, 21), col[0], col[1], 9, 0); ayak(F, (a - b) * (R > .05 ? .8 : 0)); };
    // yerdeki ayak icin ters kinematik (arka bacaklar)
    const yere = (X, fx, arka) => { const u = fx - X[0], v = -44 - X[1], d = clamp(Math.hypot(u, v), 60, 385), al = Math.acos(clamp((190 * 190 + d * d - 196 * 196) / (2 * 190 * d), -1, 1)), a = Math.atan2(u, v) + al, K = [X[0] + Math.sin(a) * 190, X[1] + Math.cos(a) * 190], a2 = Math.atan2(fx - K[0], -44 - K[1]); bac(X, a, a - a2, arka); };
    const grup = fn => { ctx.save(); ctx.translate(H0[0], H0[1] + dus); ctx.rotate(-R); ctx.translate(-H0[0], -H0[1]); ctx.translate(0, hop); fn(); ctx.restore(); };
    grup(() => { const q = Math.sin(t * 3.4) * 16, w = rz * 120; cel(P_smooth([[-330, -590], [-404 - w * .4, -572 - w * .1], [-470 - w + q, -450 - w * .5], [-452 - w * 1.5 + q * 1.8, -270 - w * .9], [-404 - w, -300 - w * .5], [-376 - w * .4, -430], [-318, -520]], .5), ye, '#120b08', 10, 0); });
    const wl = (x, ph, on, arka) => { const a = k * Math.sin(f + ph) * .62, b = k * Math.max(0, Math.cos(f + ph)) * .9; if (R > .001 && !on) return yere(dn(x, -440), x + 26 + R * 40, arka); if (on) { const m = clamp(R / .3), p = Math.sin(t * 9 + ph) * .16 * m; return bac(dn(x, -440 + hop), a + m * ((arka ? 1.28 : .92) + p), b + m * ((arka ? 1.7 : 1.95) + p * 1.6), arka); } bac([x, -430 + hop], a, b, arka); };
    wl(-250, 2.4, false, true); wl(210, .4, true, true); wl(-190, 0, false, false); wl(260, 3.3, true, false);
    grup(() => {
      cel(P_smooth([[-330, -600], [-200, -650], [40, -622], [200, -668], [330, -640], [340, -500], [250, -398], [40, -372], [-180, -382], [-320, -430], [-352, -520]], .5), c[0], c[1], 20, -26);
      ctx.save(); ctx.translate(250, -580); ctx.rotate((o.basEg || 0) + k * Math.sin(f * 2 + .6) * .05); ctx.translate(-250, 580);
      cel(P_smooth([[188, -650], [276, -800], [348, -900], [420, -900], [430, -830], [390, -720], [346, -560], [270, -500]], .45), c[0], c[1], 16, -8);
      cel(P_smooth([[338, -906], [396, -948], [470, -920], [560, -836], [574, -790], [536, -764], [450, -790], [388, -806], [344, -846]], .45), c[0], c[1], 10, -12); cel(P_poly([[372, -930], [380, -1004], [414, -936]]), c[0], c[1], 8, 0);
      ctx.fillStyle = '#160d0a'; ctx.beginPath(); ctx.ellipse(446, -872, 11, 13, 0, 0, TAU); ctx.fill(); ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(450, -877, 4, 0, TAU); ctx.fill(); ctx.fillStyle = OL; ctx.beginPath(); ctx.arc(552, -806, 6, 0, TAU); ctx.fill();
      if (o.kisne) ink(P_smooth([[500, -772], [548, -768], [556, -748], [516, -742]], .4), '#4a1712', { lw: 3 });
      const M = [[392, -960], [340, -930], [276, -830], [196, -668]], T = [[236, -668], [300, -770], [352, -858], [404, -916]], sv = M.slice().reverse().flatMap((p, i) => { const s = Math.sin(t * 6 + i * 1.4) * 12 * (rz + .2); return [[p[0] - rz * 90 + s, p[1] + 6 + rz * 26 + s], [p[0] - 16 - rz * 18, p[1] - 22]]; });
      cel(P_smooth([...T, ...[[404, -950]], ...sv.reverse()], .4), ye, '#120b08', 8, 0);
      for (const p of [[[404, -930], [420, -786]], [[506, -886], [488, -778]], [[416, -826], [494, -826]]]) line(p, 8, o.kosum || PAL.kizil, false); line([[430, -800], [330, -700], [150, -668]], 5, OL); ctx.restore();
      cel(P_smooth([[-130, -652], [120, -640], [140, -470], [-150, -470]], .25), o.ortu || PAL.turkuaz, o.ortuSh || PAL.turkuazSh, 18, 0); ctx.save(); ctx.beginPath(); ctx.rect(-148, -520, 288, 34); ctx.clip(); bordur(-160, 160, -520, 32, { col: PAL.kizil }); ctx.restore(); cel(P_smooth([[-110, -652], [-86, -700], [0, -664], [70, -690], [94, -640], [0, -628]], .5), PAL.deri, PAL.deriSh, 8, 0);
      if (o.binici) { ctx.save(); ctx.translate(-8, -664); o.binici(); ctx.restore(); const bc = o.bacak || [PAL.kizil, PAL.kizilSh], cz = o.cizme || [PAL.deri, PAL.deriSh];
        cel(P_limb([72, -470], [52, -338], 32, 27), cz[0], cz[1], 10, 0); cel(P_smooth([[26, -346], [80, -346], [118, -318], [116, -296], [28, -296]], .35), cz[0], cz[1], 8, 0); line([[60, -560], [66, -300]], 5, PAL.deriSh, false); line([[22, -290], [122, -290]], 9, PAL.altin, false);
        cel(P_smooth([[-70, -676], [30, -690], [104, -610], [116, -500], [94, -448], [44, -452], [10, -540], [-60, -600]], .45), bc[0], bc[1], 14, -10); }
    });
  }); ctx.restore();
}

// ── c01 : gun batimi, sahlanan at, kilic gunese ─────────────────────────────────────────────
function c01(lt, dur, t) {
  const w = i => kel(i) - (t - lt), c = camGlide(lt / dur, { x: 940, y: 470, s: 1.0 }, { x: 1000, y: 466, s: 1.075 });
  const yere = w(1), R = a1_k(lt, [[0, .33], [.24, .44], [.42, .43], [yere, 0, ei], [yere + .1, .035, eo], [yere + .3, 0]]), k = pop(lt, yere + .06, .34);
  const sirt = x => 1036 - 118 * Math.exp(-Math.pow((x - 900) / 720, 2)) + 7 * Math.sin(x * .011);
  cam(c, () => {
    a1_bozkir(c, t, 'aksam', { ufuk: 800, gx: 1140, gy: 380, gr: 172, daglar: [[60, 700, 210, 40], [560, 860, 260, -60], [1330, 900, 230, 60], [1850, 800, 280, -30]] });
    para(c, .55, () => { ordu(-140, 2100, 836, 92, t, { sancak: '#8e2a34', seed: 4, col: '#5a3350', sancakAra: 5 }); });
    ctx.fillStyle = vgrad(700, 900, [[0, 'rgba(246,178,106,0)'], [.7, 'rgba(246,178,106,.42)'], [1, 'rgba(246,178,106,0)']]); ctx.fillRect(-300, 700, W + 600, 220);
    para(c, .72, () => { ordu(-200, 2160, 918, 168, t, { sancak: PAL.kizil, seed: 9, col: '#3c2030', sancakAra: 4 }); });
    ctx.fillStyle = vgrad(840, 1100, [[0, 'rgba(255,190,120,0)'], [.45, 'rgba(255,176,104,.46)'], [1, 'rgba(255,176,104,0)']]); ctx.fillRect(-300, 840, W + 600, 260);
    // sirt: kenari gunesten yanan tepe
    const S = []; for (let x = -300; x <= 2300; x += 40) S.push([x, sirt(x)]); const ot = (n, c0, c1, h0, h1, sd) => { for (let i = 0; i < n; i++) { const x = -200 + i * (2400 / n) + hash(i + sd) * 30, y = sirt(x) + 6, h = lerp(h0, h1, hash(i + sd + 40)), sw = Math.sin(t * 3.2 + x * .012) * 8 + 13; taper(a1_sik([[x, y + 6], [x - sw * .3, y - h * .5], [x - sw, y - h]], 5), 9, i % 3 ? c0 : c1, [.02, .8]); } };
    ot(120, '#4a2628', '#7c4032', 16, 46, 0);
    ink(P_poly([...S, [2300, 1500], [-300, 1500]]), '#5d3029', { lw: 0, shade: () => { ctx.fillStyle = vgrad(920, 1150, [[0, 'rgba(48,18,34,0)'], [1, 'rgba(48,18,34,.85)']]); ctx.fillRect(-300, 900, 2700, 400); for (let i = 0; i < 40; i++) { const x = -200 + i * 62 + hash(i) * 40, y = sirt(x) + 34 + hash(i + 9) * 130, q = 14 + 30 * hash(i + 3); ctx.fillStyle = i % 2 ? '#6e3b30' : '#4a2427'; ctx.beginPath(); ctx.ellipse(x, y, q * 1.8, q * .34, 0, 0, TAU); ctx.fill(); } } });
    line(S, 7, '#ffb469'); line(S.map(p => [p[0], p[1] + 5]), 4, OL);
    const px = 850;
    a1_fig(() => a1_at({ x: px, y: 926, s: .635, t, sah: R, ruz: 1, kisne: lt < yere - .1, basEg: a1_k(lt, [[0, -.16], [.4, -.2], [yere + .04, .16], [yere + .5, 0]]), binici: () => {
      const aci = a1_k(lt, [[0, -1.95], [.35, -1.62], [yere + .1, -1.5], [yere + .62, -.40], [dur, -.33]]);
      kisi({ kim: 'alp', x: 0, y: 0, s: .8, t, otur: 'at', don: R * .55, pelerin: false, arka: () => a1_pelerin(t, 660, -40 + 60 * R), kas: 1, bak: [.8, -.1], fx: .55, egik: a1_k(lt, [[0, -.05], [yere, .05], [1.2, .02]]), ac: a1_k(lt, [[0, .5], [yere - .1, .7], [yere + .2, 0]]),
        kolSol: kolHedef(-1, 20, 452), kolSag: { ...a1_kol(lt, 1, [[0, [262, -20, 1]], [.35, [240, -44, 1]], [yere + .1, [272, 0, 1]], [yere + .62, [448, 178, 1]], [dur, [450, 168, 1]]]), esya: () => a1_yonel(aci, () => a1_kilic(430, 1)) }, onde: 'sol' }); } }),
      { boya: () => { a1_gecis(300, 0, 1500, 0, [[0, 'rgba(58,24,66,.46)'], [.55, 'rgba(88,30,58,.22)'], [1, 'rgba(255,170,90,.12)']]); a1_gecis(0, 600, 0, 1000, [[0, 'rgba(50,18,50,0)'], [1, 'rgba(50,18,50,.40)']]); }, rim: { dx: 4.5, dy: 3.5, col: '#ffd28a' } });
    if (lt > yere) { const q = (lt - yere) / .85; a1_toz(px + 165, 934, 190, q, { col: '#f3b488', sh: '#b4705a', n: 9 }); }
    parilti(px + 428, 208, 96, (lt - yere - .62) / .5, '#fffdf0');
    specks(3, 34, t, 'ember', { box: [-100, 100, W + 200, 900], wind: -60, speed: -26, size: 2.4 });
    // on plan: bulanik mizraklar + sancak
    bulanik(9, () => { ctx.save(); ctx.translate((c.x - 960) * -.9, -40); for (const [x, h, r] of [[70, 700, -.05], [230, 500, .06], [1880, 600, -.04]]) { ctx.save(); ctx.translate(x, 1200); ctx.rotate(r + Math.sin(t * 1.6 + x) * .008); mizrak(0, 0, h, {}); ctx.restore(); } ctx.save(); ctx.translate(1700, 1220); ctx.rotate(.05); mizrak(0, 0, 640, { sancak: 330, t, yon: 1 }); ctx.restore(); ctx.restore(); });
  });
  etiket('ALPARSLAN', 'yani sen', 384, 176, k, { size: 84 });
  finish(t, { vig: .5 });
}

// ── c02 : esir imparator ────────────────────────────────────────────────────────────────────
function c02(lt, dur, t) {
  const w = i => kel(i) - (t - lt), e = w(6), c = camGlide(lt / dur, { x: 1000, y: 566, s: 1 }, { x: 976, y: 540, s: 1.075 });
  const cek = a1_k(lt, [[e - .16, 0], [e + .02, 1, eo], [e + .5, .35], [dur, .2]]), vur = lt > e ? Math.exp(-(lt - e) * 5) * Math.sin((lt - e) * 26) : 0;
  const rx = 1196 - cek * 36, ax = 540, as = 1.62, ay = 1650;
  cam(c, () => {
    bulanik(7, () => { a1_bozkir(c, t, 'safak', { ufuk: 690, gx: 1610, gy: 170, gr: 92 }); para(c, .6, () => ordu(-100, 2050, 770, 150, t, { sancak: PAL.kizil, seed: 6, col: '#6a4a52' })); ctx.fillStyle = vgrad(560, 1000, [[0, 'rgba(250,214,160,0)'], [.5, 'rgba(250,214,160,.6)'], [1, 'rgba(210,150,100,.2)']]); ctx.fillRect(-300, 560, W + 600, 600);
      for (const [x, y, h, r] of [[1500, 960, 460, .16], [1690, 1010, 540, -.1], [1840, 980, 420, .3]]) { ctx.save(); ctx.translate(x, y); ctx.rotate(r); mizrak(0, 0, h, x === 1690 ? { sancak: 220, t, col: PAL.mor, sh: PAL.morSh, desen: false } : {}); ctx.restore(); }
      for (let i = 0; i < 4; i++) a1_toz(1250 + i * 230, 960 + i * 16, 260, (t * .22 + i * .27) % 1, { col: '#f3d8ae', sh: '#d8ae80', a: .55, seed: i * 5 }); });
    // Alparslan: dev
    a1_fig(() => kisi({ kim: 'alp', x: ax, y: ay, s: as, t, kas: a1_k(lt, [[0, .75], [e + .3, .75], [e + .6, .2]]), bak: [.95, .7], fx: .6, egik: .05 + .02 * cek + a1_k(lt, [[e + .3, 0], [e + .7, .05]]), agiz: 'gulus', pelerin: .7, kolSol: kolHedef(-1, -158, 452), kolSag: kolHedef(1, 212 - cek * 44, 440 - cek * 30) }),
      { boya: () => a1_gecis(0, 200, 0, 1080, [[0, 'rgba(70,34,60,.08)'], [1, 'rgba(60,24,44,.40)']]), rim: { dx: 5, dy: 4, col: '#ffe0a6' } });
    // ip: Alparslan'in yumrugundan imparatora
    const hx = ax + (212 - cek * 44) * as, hy = ay - (560 + cek * 30) * as, ipU = [[hx - 6, hy + 60], [hx + 10, hy + 130 - cek * 70], [rx - 200, 1075 - cek * 120], [rx - 44, 968]];
    a1_ip([[hx - 4, hy + 20], [hx - 30, hy + 120], [hx - 16, hy + 200], [hx - 34 + Math.sin(t * 2.4) * 10, hy + 268]], 22);
    const kib = a1_k(lt, [[.3, 0], [.85, 1], [e - .05, 1], [e + .1, 0, eo]]), kus = a1_k(lt, [[e + .25, 0], [e + .6, 1]]);
    a1_romen({ x: rx, y: 1560, s: 1.1, t, don: cek * -.05 + Math.sin(t * 7) * .012 * (1 - kus), egik: kib * .12 - cek * .10 + vur * .05, fx: a1_k(lt, [[0, -.4], [.3, -.3], [.7, .7], [e, .6], [e + .12, -.5], [dur, .3]]), bak: a1_k(lt, [[0, [-.9, -.5]], [.4, [-.6, -.5]], [.75, [.9, -.6]], [e, [.9, -.4]], [e + .12, [-1, -.4]], [e + .5, [.7, .5]]]), kas: a1_k(lt, [[0, .9], [e, 1], [e + .1, -.6], [e + .5, .8]]), saskin: lt > e && lt < e + .42, kirp: lt > .75 && lt < e - .06 ? .82 : undefined,
      agiz: 'uzgun', ac: lt < .7 ? .5 + .5 * Math.sin(t * 17) : 0, tac: .13 + a1_k(lt, [[e, 0], [e + .16, .3, eback], [dur, .33]]), tacX: a1_k(lt, [[e, 0], [e + .16, 16, eback]]), tacY: -6 + a1_k(lt, [[e, 0], [e + .16, 10]]), bagli: true, kolSol: kolHedef(-1, -34, 440), kolSag: kolHedef(1, 34, 448) });
    a1_ip(ipU, 22); for (let i = 0; i < 3; i++) a1_ip([[rx - 70, 924 + i * 17], [rx - 30, 936 + i * 17], [rx + 30, 936 + i * 17], [rx + 72, 922 + i * 17]], 15); cel(P_ell(rx - 46, 962, 17, 15), '#c9a56a', '#9a7a45', 5, -3);
  });
  stamp('ESİR', 1610, 300, lt > e ? clamp((lt - e) / .22) : 0, { size: 138, ang: -9 });
  specks(5, 26, t, 'dust', { col: '#fff0cc', size: 3.4, wind: 18 });
  finish(t, { vig: .42 });
}

// ── c03 : kilic pilava ──────────────────────────────────────────────────────────────────────
function a1_kapak(x, y, s, r) { ctx.save(); ctx.translate(x, y); ctx.rotate(r); olcek(s, () => { cel(P_smooth([[-186, 0], [-176, -70], [-120, -142], [0, -176], [120, -142], [176, -70], [186, 0], [0, 26]], .45), '#c98447', '#94562a', 40, -6, { shade: () => { ctx.fillStyle = 'rgba(255,226,170,.5)'; smooth([[70, -140], [120, -100], [142, -40], [124, -40], [100, -90], [58, -128]], true, .4); ctx.fill(); bordur(-220, 220, -34, 40, { col: '#a5632f', mot: PAL.altinHi }); } }); cel(P_ell(0, -188, 24, 20), PAL.altin, PAL.altinSh, 6, 0); }); ctx.restore(); }
function a1_kasik(L = 230) { cel(P_seg([0, -40], [0, L * .66], 15, 19, 7), PAL.ahsapHi, PAL.ahsap, 5, 0); cel(P_ell(0, L * .84, 34, 48), PAL.ahsapHi, PAL.ahsap, 8, 0); ink(P_ell(3, L * .86, 21, 32), PAL.ahsap, { lw: 3 }); }
function a1_kalkan(x, y, r) { ctx.save(); ctx.translate(x, y); cel(P_ell(0, 0, r, r), PAL.turkuaz, PAL.turkuazSh, r * .22, -r * .10); ctx.strokeStyle = PAL.altin; ctx.lineWidth = r * .10; ctx.beginPath(); ctx.arc(0, 0, r * .84, 0, TAU); ctx.stroke(); const yl = R => { const P = []; for (let i = 0; i < 16; i++) { const q = i % 2 ? R * .74 : R, a = i / 16 * TAU + TAU / 32; P.push([Math.cos(a) * q, Math.sin(a) * q]); } return P; }; cel(P_poly(yl(r * .56)), PAL.altin, PAL.altinSh, r * .10, -r * .05); ink(P_ell(0, 0, r * .2, r * .2), PAL.kizil); ctx.restore(); }
function c03(lt, dur, t) {
  const w = i => kel(i) - (t - lt), v = w(8) + .24, sf = w(9), ot = w(10), c = camGlide(lt / dur, { x: 935, y: 520, s: 1.0 }, { x: 985, y: 540, s: 1.07 });
  const A = { x: 480, y: 935, s: 1.02 }, E = { x: 1440, y: 945, s: .98 }, so = [975, 985, 1.02], PS = [[0, [-262, -22, 1]], [.07, [-244, -44, 1]], [v, [196, 300, 0, 1], ei], [v + .2, [192, 304, 0, 1]], [sf, [-206, 424, 0, 1]], [dur, [-212, 430, 0, 1]]];
  const kAci = a1_k(lt, [[0, -.62], [.07, -.86], [v, .42, ei], [v + .2, .38], [sf, -1.86], [dur, -1.92]]), verildi = lt > ot + .12;
  cam(c, () => {
    cadirIci(c, t, { aciklik: [800, 236, 380, 564], zemin: 800, hali: [975, 1500] });
    para(c, .75, () => { a1_kalkan(690, 232, 72); ctx.save(); ctx.translate(1800, 300); ctx.rotate(-Math.PI / 2 - .10); olcek(.9, () => yayEl(0, false)()); ctx.restore(); });
    golge(A.x, A.y - 6, 260); golge(E.x, E.y - 6, 250);
    const alp = { kim: 'alp', x: A.x, y: A.y, s: A.s, t, otur: 'bagdas', kask: false, pelerin: .1, onde: 'sol', kas: a1_k(lt, [[0, 1], [v + .1, 1], [sf, .1]]), agiz: lt > v + .2 ? 'sirit' : 'duz', bak: a1_k(lt, [[0, [.9, .3]], [v, [.9, .8]], [sf, [1, 0]]]), fx: .6, egik: a1_k(lt, [[0, -.06], [v, .12, ei], [sf, .02], [ot, .09], [dur, .03]]), don: a1_k(lt, [[0, -.05], [v, .07, ei], [sf + .2, .05], [dur, .02]]), kirp: lt < v + .1 ? 0 : undefined };
    const kaSol = a1_kol(lt, -1, PS);
    kisi({ ...alp, kolSol: { ...kaSol, esya: () => a1_yonel(kAci + alp.don, () => a1_kilic(430, -1)) }, kolSag: { ...a1_kol(lt, 1, [[0, [150, 420]], [v + .2, [160, 430]], [sf + .22, [376, 322, 1], eo], [ot + .1, [392, 312, 1]], [ot + .42, [318, 384, 1]], [dur, [312, 392, 1]]]), el: verildi && lt > ot + .3 ? 'avuc' : 'yumruk', esya: lt > v + .25 && !verildi ? () => a1_yonel(-.05, () => { ctx.translate(0, 138); ctx.rotate(Math.PI); a1_kasik(); }) : null } });
    // imparator: siper almis → saskin → mutlu
    a1_romen({ x: E.x, y: E.y, s: E.s, t, otur: 'bagdas', don: a1_k(lt, [[0, .10], [v, .16, eo], [sf + .1, .02], [ot + .1, -.07], [dur, .01]]), egik: a1_k(lt, [[0, .20], [sf + .1, -.05], [dur, -.02]]) + (lt > ot + .2 ? Math.sin((lt - ot) * 13) * .035 : 0), fx: -.6, bak: a1_k(lt, [[0, [-1, -.6]], [v + .3, [-.6, 1]], [sf + .1, [-.7, 1]], [sf + .3, [-1, 0]]]), kirp: lt < v + .3 ? .95 : undefined, saskin: lt >= v + .3 && lt < ot, kas: a1_k(lt, [[0, -1], [ot, -.8], [ot + .15, -.1]]), agiz: lt > ot ? 'sirit' : 'duz', ac: lt < v + .2 ? .9 : lt < ot ? .35 : 0, tac: .2, tacY: -4,
      kolSol: { ...a1_kol(lt, -1, [[0, [-176, 96, 1]], [v, [-150, 70, 1]], [v + .3, [-186, 100, 1]], [sf + .10, [-212, 206, 1]], [ot - .14, [-216, 214, 1]], [ot + .12, [-404, 306, 1], eo], [ot + .5, [-262, 236, 1]], [dur, [-256, 222, 1]]]), el: lt < ot - .02 ? 'avuc' : 'yumruk', esya: verildi ? () => a1_yonel(a1_k(lt, [[ot + .12, Math.PI - .05], [ot + .5, 4.52], [dur, 4.6]]), () => a1_kasik()) : null },
      kolSag: { ...a1_kol(lt, 1, [[0, [180, 78, 1]], [v, [156, 56, 1]], [v + .3, [190, 84, 1]], [sf + .16, [4, 338, 0, 0, 1]], [ot, [2, 342, 0, 0, 1]], [ot + .4, [66, 420, 0, 0, 1]], [dur, [60, 424, 0, 0, 1]]]), el: 'avuc' } });
    sofra(so[0], so[1], so[2], t);
    if (lt > v - .02) { const q = lt - v; a1_kapak(so[0] + 30 + 330 * q, so[1] - 82 - (2500 * q - 700 * q * q), so[2], q * 5.4); a1_toz(so[0], so[1] - 150, 250, q / .8, { col: '#fffdf6', sh: '#efe2c4', n: 9, a: .8, yuk: 1.6 }); patla(so[0] - 112, so[1] - 226, 66, q / .24); }
    else a1_kapak(so[0], so[1] - 82, so[2], 0);
    if (lt > v - .1 && lt < v + .24) { const E1 = kolGeo(-1, kaSol, 1), h = [E1.B[0] + E1.d2[0] * 24, E1.B[1] + E1.d2[1] * 24], rp = rot2([h[0] * A.s, (h[1] - 612) * A.s], [0, 0], alp.don); ctx.save(); ctx.translate(A.x + rp[0], A.y + rp[1]); ctx.rotate(kAci + alp.don - Math.PI / 2); olcek(A.s, () => { ctx.beginPath(); ctx.rect(-300, 34, 600, 700); ctx.clip(); a1_kilic(430, -1); }); ctx.restore(); }
  });
  specks(8, 30, t, 'dust', { size: 3 });
  finish(t, { vig: .38 });
}

// ── c04 : evine ugurlama ────────────────────────────────────────────────────────────────────
function a1_bohca(t, zip) {
  ctx.save(); ctx.translate(-330, -250 + zip * 10); ctx.rotate(-.10 + zip * .03); const R = 330, col = '#c9543b', sh = '#94331f';
  // disari tasan yiyecekler
  ctx.save(); ctx.translate(-120, -300); ctx.rotate(-.5); cel(P_limb([0, 40], [0, -120], 44, 74), '#a85c2c', '#7a3d17', 16, 0); cel(P_limb([0, 60], [0, 118], 13, 13), '#f4ead6', '#cfc0a2', 5, 0); ctx.restore();
  ctx.save(); ctx.translate(40, -350); ctx.rotate(.12); for (const x of [-46, 30]) cel(P_ell(x, x * -.2, 52, 118, x * .004), '#dda253', '#aa6c2c', 14, 0, { shade: () => { for (let i = -2; i <= 2; i++) line([[x - 30, i * 40 + 8], [x + 30, i * 40 - 12]], 5, '#8a5522', false); } }); ctx.restore();
  ctx.save(); ctx.translate(196, -300); ctx.rotate(.42); cel(P_smooth([[-34, -150], [34, -150], [40, -104], [84, -30], [70, 70], [-70, 70], [-84, -30], [-40, -104]], .4), PAL.turkuaz, PAL.turkuazSh, 22, 0); cel(P_rr(-40, -170, 80, 28, 8), PAL.altin, PAL.altinSh, 8, 0); ctx.restore();
  cel(P_smooth([[0, -R * .92], [R * .7, -R * .74], [R * 1.02, -R * .05], [R * .82, R * .62], [R * .2, R * .84], [-R * .5, R * .8], [-R * .98, R * .36], [-R * 1.0, -R * .24], [-R * .66, -R * .78]], .55), col, sh, 60, -34, { shade: () => {
    for (let i = 0; i < 34; i++) { const a = hash(i) * TAU, r = Math.sqrt(hash(i + 50)) * R; ctx.fillStyle = i % 2 ? '#f3d9a0' : PAL.altin; ctx.beginPath(); ctx.arc(Math.cos(a) * r, Math.sin(a) * r, 13, 0, TAU); ctx.fill(); }
    for (const [a, b, d] of [[-.2, -.9, -.8], [.05, -.9, -.2], [.2, -.9, .45]]) line([[a * R, b * R], [d * R * .8, -R * .2], [d * R * .95, R * .5]], 4, rgba(OL, .4)); } });
  for (const sg of [-1, 1]) cel(P_smooth([[0, -R * .86], [sg * 60, -R * 1.12], [sg * 176, -R * 1.2], [sg * 150, -R * .98], [sg * 60, -R * .84]], .5), col, sh, 12, -8); cel(P_ell(0, -R * .88, 46, 34), col, sh, 12, -6);
  a1_ip([[-R * .98, 30], [-R * .3, 130], [R * .5, 120], [R * 1.0, -10]], 22); ctx.restore();
}
function c04(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 940, y: 560, s: 1.02 }, { x: 975, y: 546, s: 1.06 }), f = t * 7.4, zip = Math.sin(f * 2), hx = 1030 + lt * 62;
  cam(c, () => {
    a1_bozkir(c, t, 'gunduz', { ufuk: 700, gx: 1690, gy: 160, gr: 60 });
    // eve giden yol: ufukta incelir
    ctx.fillStyle = '#dccb94'; smooth([[-300, 985], [300, 962], [900, 930], [1420, 868], [1700, 790], [1776, 738], [1796, 712], [1808, 712], [1806, 746], [1770, 822], [1600, 930], [1100, 1030], [300, 1090], [-300, 1130]], true, .42); ctx.fill();
    ctx.strokeStyle = 'rgba(150,126,74,.45)'; ctx.lineWidth = 7; for (const q of [0, 36]) { smooth([[-300, 1024 + q], [500, 992 + q * .9], [1200, 934 + q * .6], [1620, 850 + q * .4], [1790, 744 + q * .1]], false); ctx.stroke(); }
    golge(hx - 40, 948, 300, .22);
    for (let i = 0; i < 4; i++) { const q = (t * 1.5 + i / 4) % 1; a1_toz(hx - 250 - q * 120, 954, 86, q, { n: 5, col: '#f4e6bf', sh: '#d3bd88', a: .8, seed: i * 3 }); }
    at({ x: hx, y: 946, s: .60, t, faz: f, renk: ['#efe8da', '#c3b7a2'], yele: '#8f8371', ortu: PAL.mor, ortuSh: PAL.morSh, kosum: PAL.altin, bacak: [PAL.mor, PAL.morSh], cizme: ['#a5273a', '#7a1a2a'], binici: () => { a1_bohca(t, zip);
      a1_romen({ x: 20, y: 0, s: .84, t, otur: 'at', don: .03 + zip * .012, egik: -.12 + zip * .03, fx: -.85, bak: [-1, -.1], kirp: 0, kas: -.5, agiz: 'sirit', tac: .16 + zip * .04, tacY: -4 - Math.max(0, zip) * 5, kolSol: { ...kolHedef(-1, -268 + Math.sin(t * 11) * 46, 14 + Math.abs(Math.cos(t * 11)) * 16, { ters: true }), el: 'avuc' }, kolSag: kolHedef(1, 128, 446) }); } });
    bulanik(9, () => { siluet('#2b2230', () => kisi({ kim: 'alp', x: 40 - lt * 26, y: 1980, s: 1.62, t, pelerin: .6, kolSol: kolHedef(-1, -190, 420), kolSag: { ...kolHedef(1, 288 + Math.sin(t * 8) * 34, 16, { ters: true }), el: 'avuc' } })); });
  });
  yazi('yolluk', 498, 152, pop(lt, .05, .22), { size: 88, rest: -4 }); if (lt > .135) arrow([[646, 176], [704, 180], [750, 222], [758, 288]], clamp((lt - .10) / .16), { w: 11 });
  finish(t, { vig: .30 });
}

// ── c05 : bir yil sonra, gece ───────────────────────────────────────────────────────────────
function c05(lt, dur, t) {
  const w = i => kel(i) - (t - lt), c = camGlide(lt / dur, { x: 985, y: 566, s: 1.0 }, { x: 960, y: 540, s: 1.085 }), gz = w(16) + .06, y0 = w(13);
  cam(c, () => {
    cadirIci(c, t, { isik: 'gece', saat: 'gece', aciklik: [740, 150, 480, 650], hali: null });
    para(c, .75, () => { ctx.save(); P_rr(740, 150, 480, 650, [192, 192, 0, 0])(); ctx.clip(); ctx.fillStyle = vgrad(150, 800, [[0, '#14224c'], [.62, '#4a68a8'], [.63, '#26345a'], [1, '#141c34']]); ctx.fillRect(700, 100, 600, 720); for (let i = 0; i < 26; i++) { ctx.fillStyle = `rgba(255,250,230,${.4 + .5 * hash(i + 3)})`; ctx.beginPath(); ctx.arc(750 + hash(i) * 460, 170 + hash(i + 30) * 300, 1.6 + 1.6 * hash(i + 7), 0, TAU); ctx.fill(); }
      mountain(840, 556, 460, 170, '#1a2750', '#2a3d70', { snow: '#8fa4d4' }); mountain(1150, 556, 420, 130, '#1a2750', '#2a3d70', { snow: '#8fa4d4' }); for (const [r, a] of [[210, .10], [140, .14], [96, .22]]) { ctx.fillStyle = `rgba(214,226,255,${a})`; ctx.beginPath(); ctx.arc(1080, 292, r, 0, TAU); ctx.fill(); } ctx.fillStyle = '#f3efdc'; ctx.beginPath(); ctx.arc(1080, 292, 58, 0, TAU); ctx.fill(); ctx.restore();
      ctx.beginPath(); ctx.rect(-400, -300, W + 800, 1108); ctx.clip(); for (const sg of [-1, 1]) { const x = 980 + sg * 240; cel(P_smooth([[x + sg * 40, 130], [x - sg * 30, 118], [x - sg * 56, 330], [x - sg * 14, 560], [x - sg * 34, 830], [x + sg * 56, 830]], .3), '#7e1f1b', '#4c1012', sg * 12, 0); cel(P_rr(x - 34, 540, 68, 26, 8), PAL.altinSh, '#6f4a12', 6, 0); } });
    // ay isigi yerde + kirmizi yol hali
    ink(P_poly([[850, 806], [1110, 806], [1440, 1300], [520, 1300]]), '#8a231d', { shade: () => { for (const [a, b] of [[.03, .10], [.90, .97]]) { ctx.fillStyle = PAL.altinSh; poly([[lerp(850, 1110, a), 806], [lerp(850, 1110, b), 806], [lerp(520, 1440, b), 1300], [lerp(520, 1440, a), 1300]]); ctx.fill(); } } });
    ctx.fillStyle = 'rgba(12,6,10,.40)'; ctx.fillRect(-400, 806, W + 800, 700);
    ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = vgrad(800, 1180, [[0, 'rgba(126,158,240,.50)'], [1, 'rgba(126,158,240,0)']]); poly([[760, 806], [1200, 806], [1500, 1200], [440, 1200]]); ctx.fill(); ctx.restore();
    const Y = { kim: 'yusuf', x: 966 + Math.sin(lt * 5) * 3, y: 846 + lt * 16, s: .60 + lt * .022, t, kas: 1, bagli: true, egik: a1_k(lt, [[0, .16], [gz - .34, .16], [gz + .06, 0]]), kolSol: { ab: -.16, bend: -.10 }, kolSag: { ab: -.16, bend: -.10 }, kirp: 0, don: Math.sin(lt * 5) * .012 };
    ctx.fillStyle = 'rgba(8,4,14,.62)'; poly([[Y.x - 44, Y.y - 8], [Y.x + 44, Y.y - 8], [Y.x + 150, 1260], [Y.x - 210, 1260]]); ctx.fill();
    for (const sg of [-1, 1]) a1_fig(() => { const gx = 980 + sg * 372; kisi({ kim: 'asker', x: gx, y: 930, s: .74, t, faz: sg, fx: -sg * .8, bak: [-sg, .1], kas: .8, kirp: 0, kolSol: sg < 0 ? kolHedef(-1, -204, 330, { ters: true }) : kolHedef(-1, -112, 440), kolSag: sg > 0 ? kolHedef(1, 204, 330, { ters: true }) : kolHedef(1, 96, 470) }); const mx = gx + sg * 204 * .74; mizrak(mx, 934, 800); cel(P_rr(mx - 20, 930 - 670 * .74 - 20, 40, 40, 13), KISI.asker.ten[0], KISI.asker.ten[1], 6, 0); },
      { boya: () => { a1_dolgu('#140a12', .70); a1_isik(sg < 0 ? 330 : 1640, 980, 620, '#ff8a30', .30); }, rim: [{ dx: -sg * 4.5, dy: 2, col: '#8aa8ee', a: .8 }, { dx: sg * 4, dy: -3, col: '#ff9a48', a: .55 }] });
    a1_fig(() => { kisi(Y); a1_ip([[Y.x + 58, Y.y - 400], [1080, Y.y - 250], [1190, Y.y - 250], [980 + 372 - 112 * .74, 930 - 560 * .74]], 9); }, { boya: () => a1_dolgu('#0a0710', .94), rim: [{ dx: 5, dy: 4, col: '#b4caff' }, { dx: -4, dy: 3, col: '#8aa8ee', a: .7 }] });
    // yalniz gozler isik alir
    const g = ss(gz - .10, gz + .06, lt); if (g > 0) { const ey = Y.y - 924 * Y.s, u = 1.12 * Y.s; ctx.save(); ctx.globalAlpha = g; for (const sg of [-1, 1]) { ctx.save(); ctx.translate(Y.x + sg * 32 * u, ey); const kx = sg * u, ky = u * lerp(.25, 1, g), kp = P => P.map(([a, b]) => [a * kx, b * ky]), yv = (a, b, q) => { ctx.beginPath(); ctx.ellipse(a * kx, b * ky, q * u, q * ky, 0, 0, TAU); ctx.fill(); }, al = P_smooth(kp([[-19, 5], [-6, -5], [8, -10], [20, -8], [9, 7], [-8, 10]]), .5); al(); ctx.fillStyle = '#ffe7bd'; ctx.fill(); ctx.save(); al(); ctx.clip(); ctx.fillStyle = '#6b2f12'; yv(-1, 0, 8.6); ctx.fillStyle = '#120604'; yv(-1, 0, 5); ctx.restore(); ctx.fillStyle = '#fff'; yv(sg * 3 - 1, -4, 2.6); taper(kp([[-24, 2], [-4, -9], [24, -13]]), 6 * u, '#050308', [.2, .3]); ctx.restore(); glow(Y.x + sg * 32 * u, ey, 40, '#ffb668', .34 * g); } ctx.restore(); }
    a1_mangal(300, 1040, 1.3, t, 2); a1_mangal(1690, 1040, 1.3, t, 5);
  });
  specks(11, 30, t, 'ember');
  // +1 YIL karti
  etiket('+1 YIL', null, 262, 262, pop(lt, y0 - .05, .30), { size: 100, rest: -4 });
  finish(t, { vig: .5 });
}

// ── c06 : hancer yukselir, namluda Alparslan'in gozleri ─────────────────────────────────────
function c06(lt, dur, t) {
  const w = i => kel(i) - (t - lt), hn = w(20), c = camGlide(lt / dur, { x: 960, y: 548, s: 1.0 }, { x: 930, y: 528, s: 1.065 }), TH = -58 * D2R;
  const k = a1_k(lt, [[0, .22], [hn + .16, .93, eo], [dur, 1, x => x]]), G = [lerp(2010, 1470, k), lerp(1240, 858, k)];
  cam(c, () => {
    ctx.fillStyle = (() => { const g = ctx.createRadialGradient(720, 450, 40, 760, 480, 1250); g.addColorStop(0, '#a8241b'); g.addColorStop(.42, '#6a1213'); g.addColorStop(1, '#1f0609'); return g; })(); ctx.fillRect(-300, -300, W + 600, H + 600);
    para(c, .4, () => { huzme(720, 450, 1300, 9, '#ff5a34', .10, t, .2); for (const [r, a] of [[640, .05], [450, .06], [280, .08]]) { ctx.fillStyle = `rgba(255,96,60,${a})`; ctx.beginPath(); ctx.arc(720, 450, r + Math.sin(t * 2) * 6, 0, TAU); ctx.fill(); } });
    para(c, .7, () => { for (let i = 0; i < 16; i++) { const h = k => hash(i * 4.7 + k), y = 1180 - ((h(1) * 1300 + t * (40 + 60 * h(2))) % 1300), x = h(3) * 2100 - 90 + Math.sin(t + i) * 26; ctx.fillStyle = `rgba(255,${Math.round(90 + 80 * h(4))},60,${.05 + .06 * h(5)})`; ctx.beginPath(); ctx.arc(x, y, 16 + 46 * h(6), 0, TAU); ctx.fill(); } });
    ctx.save(); ctx.translate(G[0], G[1]); ctx.rotate(TH);
    const N = [[-140, 10], [140, 10], [168, -330], [156, -700], [40, -1290], [-66, -1090], [-150, -690], [-152, -330]], nam = P_smooth(N, .35);
    ctx.save(); ctx.shadowColor = 'rgba(0,0,0,.55)'; ctx.shadowBlur = 50 * SC; ctx.shadowOffsetX = -18 * SC; ctx.shadowOffsetY = 34 * SC; nam(); ctx.fillStyle = '#c9ced4'; ctx.fill(); ctx.restore();
    cel(nam, '#c3cad2', '#7b838d', 60, 0, { lw: 9, shade: () => {
      // yansima: Alparslan'in gozleri
      const s = 3.85, ac = ss(hn, hn + .14, lt); ctx.save(); ctx.translate(-20, -610); ctx.rotate(-TH + 22 * D2R); kisi({ kim: 'alp', x: 0, y: 1000 * s - 82 * s + 6, s, t, kas: lerp(1, -.4, ac), bak: [.75, .25], fx: 0, kirp: 0, pelerin: false });
      const u = 1.12 * s, gy = 6 + (76.1 - 82) * s; for (const sg of [-1, 1]) { ctx.fillStyle = sg < 0 ? mixc(PAL.ten, PAL.tenSh, .3) : PAL.ten; ctx.beginPath(); ctx.ellipse(sg * 33 * u, gy, 22.5 * u, 14 * u, 0, 0, TAU); ctx.fill(); a1_goz(sg * 34 * u, gy + 2, 19 * u, { ac: lerp(.55, 1.02, ac), bak: [.5, .1], sg, t, bebek: lerp(.44, .26, ac), sade: true }); }
      ctx.restore();
      ctx.fillStyle = 'rgba(126,150,182,.24)'; ctx.fillRect(-400, -1500, 800, 1700); ctx.fillStyle = 'rgba(96,10,14,.22)'; ctx.fillRect(-400, -1500, 800, 1700);
      const gg = ctx.createLinearGradient(0, -1300, 0, 20); gg.addColorStop(0, 'rgba(214,222,232,1)'); gg.addColorStop(.24, 'rgba(206,214,224,.85)'); gg.addColorStop(.33, 'rgba(200,210,220,0)'); gg.addColorStop(.76, 'rgba(180,190,202,0)'); gg.addColorStop(.88, 'rgba(176,186,198,.85)'); gg.addColorStop(1, 'rgba(150,160,172,1)'); ctx.fillStyle = gg; ctx.fillRect(-400, -1500, 800, 1700);
      ctx.fillStyle = 'rgba(52,12,20,.55)'; smooth([[-200, 40], [-112, 20], [-122, -330], [-120, -690], [-44, -1080], [30, -1290], [-100, -1290], [-240, -690]], true, .35); ctx.fill();
      ctx.fillStyle = 'rgba(255,255,255,.62)'; smooth([[118, 0], [144, -330], [132, -690], [42, -1240], [70, -1130], [156, -700], [170, -330], [140, 0]], true, .35); ctx.fill();
      const p = (lt - hn - .02) / .55; if (p > 0 && p < 1) { ctx.fillStyle = 'rgba(255,255,255,.72)'; const y = lerp(60, -1500, eio(p)); poly([[-300, y + 160], [300, y - 40], [300, y - 130], [-300, y + 70]]); ctx.fill(); poly([[-300, y + 220], [300, y + 20], [300, y], [-300, y + 200]]); ctx.fill(); }
      bordur(-220, 220, -96, 74, { col: '#8d949d', mot: '#dfe4e9', ic: '#6a717a' }); } });
    // yumruk, balcak, kabza
    const sk = KISI.yusuf.ten; cel(P_seg([30, 480], [120, 1500], 330, 560, 60), PAL.komur, PAL.komurSh, 80, 0, { lw: 9 });
    cel(P_rr(-76, 70, 152, 560, 40), PAL.deri, PAL.deriSh, 34, 0, { lw: 8 }); cel(P_smooth([[60, 110], [170, 120], [216, 220], [204, 420], [130, 520], [30, 510]], .45), sk[0], sk[1], 26, 0, { lw: 8 });
    for (let i = 3; i >= 0; i--) cel(P_rr(-168 + i * 9, 104 + i * 98, 300 - i * 14, 106, 50), sk[0], sk[1], 34, -14, { lw: 8 }); for (let i = 0; i < 4; i++) line([[-60 + i * 9, 122 + i * 98], [-52 + i * 9, 154 + i * 98], [-64 + i * 9, 188 + i * 98]], 5, rgba(OL, .35));
    cel(P_smooth([[-30, 118], [60, 92], [150, 98], [206, 150], [200, 214], [140, 226], [60, 190], [-24, 178]], .5), sk[0], sk[1], 18, -14, { lw: 8 }); cel(P_ell(-18, 146, 26, 19, .1), '#dba887', '#b27c56', 5, -5, { lw: 6 });
    cel(P_rr(-244, 0, 488, 88, 40), PAL.altin, PAL.altinSh, 0, -24, { lw: 8 }); ink(P_ell(0, 42, 32, 32), '#8e1f1c', { lw: 7 }); ink(P_ell(8, 34, 9, 9), '#e8776a', { noStroke: true });
    ctx.save(); ctx.translate(48, 590); for (let i = 0; i < 3; i++) a1_ip([[-190 - i * 8, i * 44 + 10], [-70, i * 44 + 34], [80, i * 44 + 34], [186 + i * 8, i * 44 - 4]], 36); a1_ip([[-150, 60], [-230, 120], [-250 + Math.sin(t * 4) * 16, 220], [-220 + Math.sin(t * 4) * 26, 330]], 30); ctx.restore();
    ctx.restore();
    const uc = [G[0] + (40 * Math.cos(TH) + 1290 * Math.sin(TH)), G[1] + (40 * Math.sin(TH) - 1290 * Math.cos(TH))]; parilti(uc[0] + 14, uc[1] + 10, 105, (lt - hn - .36) / .5);
  });
  specks(21, 34, t, 'ember', { size: 3.2 });
  finish(t, { vig: .62 });
}

// ── c07 : ok boyunca goz ────────────────────────────────────────────────────────────────────
function a1_goz(cx, cy, R, o = {}) {
  const a = o.ac ?? .7, U = a1_sik([[-R, R * .13], [-R * .55, -R * .36 * a], [R * .1, -R * .60 * a], [R * .66, -R * .38 * a], [R, -R * .05]]), D = a1_sik([[R, -R * .05], [R * .52, R * .37 * a], [-R * .1, R * .46 * a], [-R * .62, R * .36 * a], [-R, R * .13]]), al = P_poly([...U, ...D]), b = o.bak || [0, 0], sg = o.sg || 1;
  ctx.save(); ctx.translate(cx, cy); ctx.scale(sg, 1);
  ctx.fillStyle = 'rgba(120,60,34,.30)'; ctx.beginPath(); ctx.ellipse(0, R * .02, R * 1.14, R * .70, 0, 0, TAU); ctx.fill();
  ink(al, '#f9efdd', { noStroke: true, shade: () => {
    const ix = b[0] * R * .42 * sg, iy = b[1] * R * .2 - R * .03, r = R * .47; ctx.fillStyle = '#25120a'; ctx.beginPath(); ctx.arc(ix, iy, r, 0, TAU); ctx.fill(); ctx.fillStyle = '#7d4a20'; ctx.beginPath(); ctx.arc(ix, iy, r * .86, 0, TAU); ctx.fill();
    ctx.save(); ctx.beginPath(); ctx.arc(ix, iy, r * .86, 0, TAU); ctx.clip(); ctx.fillStyle = '#c9822f'; ctx.beginPath(); ctx.arc(ix + r * .1, iy + r * .42, r * .72, 0, TAU); ctx.fill(); for (let i = 0; i < 26; i++) { const q = i / 26 * TAU; line([[ix + Math.cos(q) * r * .36, iy + Math.sin(q) * r * .36], [ix + Math.cos(q) * r * .82, iy + Math.sin(q) * r * .82]], R * .03, 'rgba(60,28,10,.45)', false); } ctx.restore();
    ctx.fillStyle = '#120806'; ctx.beginPath(); ctx.arc(ix, iy, r * (o.bebek ?? .42), 0, TAU); ctx.fill();
    if (!o.sade) flame(ix + r * .34 * sg, iy + r * .58, r * .66, o.t || 0, 4, { cols: ['#d8401c', '#f47c22', '#ffc25a'] });
    ctx.save(); ctx.translate(0, R * .17); ctx.fillStyle = 'rgba(80,38,30,.40)'; ctx.beginPath(); ctx.rect(-R * 2, -R * 2, R * 4, R * 4); U.slice().reverse().forEach((p, i) => i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1])); ctx.lineTo(-R * 2, R * .2); ctx.lineTo(-R * 2, R * 3); ctx.lineTo(R * 2, R * 3); ctx.lineTo(R * 2, 0); ctx.closePath(); ctx.fill('evenodd'); ctx.restore();   // kapagin goz akina dusen golgesi
    ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.ellipse(ix + r * .32 * sg, iy - r * .36, r * .21, r * .16, -.4, 0, TAU); ctx.fill(); } });
  taper(a1_sik([[-R * 1.08, R * .19], [-R * .55, -R * .40 * a], [R * .1, -R * .65 * a], [R * .68, -R * .42 * a], [R * 1.06, -R * .06], [R * 1.22, R * .03]]), R * .17, OL, [.16, .3]); line(D.filter((_, i) => i % 3 === 0), R * .055, rgba(OL, .8));
  line([[-R * .92, -R * .18 - R * .14 * a], [-R * .35, -R * .70 * a - R * .12], [R * .3, -R * .80 * a - R * .10], [R * 1.0, -R * .30 * a - R * .10]], R * .05, rgba(OL, .5)); if (!o.sade) line([[-R * .6, R * .66], [R * .1, R * .74], [R * .7, R * .56]], 8, rgba(OL, .32));
  ctx.restore();
}
function c07(lt, dur, t) {
  const w = i => kel(i) - (t - lt), ilk = w(23), kez = w(24), br = dur - .26, c = camGlide(lt / dur, { x: 936, y: 562, s: 1.0 }, { x: 992, y: 526, s: 1.09 });
  const b = lt - br, salla = lt < br ? noise1(t * 9) * 2.2 : 0, FX = 900, S = 8.04, gx = v => FX + v * 9.0, gy = 430, FY = gy + 923.9 * S;
  const ac = a1_k(lt, [[0, .74], [.35, .58], [ilk, .56], [ilk + .14, .86], [kez + .1, .74], [br, .76], [br + .1, 1.08, eo]]), px = a1_k(lt, [[0, .42], [.5, .62], [dur, .64]]);
  cam(c, () => {
    bulanik(14, () => { cadirIci(c, t, { isik: 'gece', saat: 'gece', aciklik: null, hali: null }); ctx.fillStyle = 'rgba(22,8,10,.38)'; ctx.fillRect(-400, -300, W + 800, 1700); a1_mangal(1800, 1190, 2.7, t, 2, .4); a1_mangal(60, 1010, 1.9, t, 5); });
    a1_fig(() => {
      kisi({ kim: 'alp', x: FX, y: FY, s: S, t: t * .5, kas: 1, bak: [.8, 0], kirp: 0, pelerin: false });
      // yakin plan ayrintisi: kitin goz ve kaslarini ortup yeniden cizer (kitin nefes kaymasini izler)
      ctx.save(); ctx.translate(0, -(Math.sin(t * .5 * 2.1) * .5 + .5) * 2.2 * S);
      const ten = PAL.ten, tsh = PAL.tenSh;
      ctx.fillStyle = ten; ctx.fillRect(gx(-52), 213, gx(-10.1) - gx(-52), 310); ctx.fillRect(gx(10.1), 213, gx(57) - gx(10.1), 310); ctx.fillStyle = mixc(ten, tsh, .8); ctx.fillRect(gx(-57), 213, gx(-10.1) - gx(-57), 28); ctx.fillRect(gx(10.1), 213, gx(57) - gx(10.1), 28);
      a1_goz(gx(-32), gy + 14, 156, { ac: ac * .36, bak: [px, 0], sg: -1, t }); a1_goz(gx(33), gy + 8, 172, { ac, bak: [px, .04], t, bebek: a1_k(lt, [[0, .46], [ilk, .44], [ilk + .12, .29], [br, .31], [br + .1, .22]]) });
      const ky = a1_k(lt, [[0, 0], [.4, 16], [ilk, 16], [ilk + .16, -8], [br, -2], [br + .1, -26]]);
      const kasP = [a1_sik([[gx(9.5), gy - 74 + ky], [gx(24), gy - 118 + ky], [gx(42), gy - 148 + ky], [gx(57), gy - 116 + ky]]), a1_sik([[gx(-9.5), gy - 62 + ky * .4], [gx(-24), gy - 98 + ky * .4], [gx(-42), gy - 116 + ky * .4], [gx(-57), gy - 80 + ky * .4]])];
      ctx.save(); ctx.beginPath(); ctx.rect(gx(-59), 210, gx(-9.8) - gx(-59), 400); ctx.rect(gx(9.8), 210, gx(59) - gx(9.8), 400); ctx.clip(); for (const K of kasP) taper(K, 66, PAL.sac, [.16, .62]);
      for (const [K, sg] of [[kasP[0], 1], [kasP[1], -1]]) for (let i = 2; i < K.length - 5; i += 3) line([[K[i][0], K[i][1] + 14], [K[i][0] + sg * 34, K[i][1] - 10]], 6, PAL.sacHi, false); ctx.restore();
      line([[gx(13), gy - 172], [gx(15), gy - 132], [gx(11), gy - 104]], 8, rgba(OL, .4)); line([[gx(-13), gy - 160], [gx(-15), gy - 122], [gx(-11), gy - 96]], 8, rgba(OL, .4));
      // biyik telleri
      for (const sg of [-1, 1]) for (let i = 0; i < 7; i++) line([[gx(sg * (6 + i * 3)), 800 + i * 6], [gx(sg * (24 + i * 4)), 812 + i * 20], [gx(sg * (44 + i * 3)), 900 + i * 34]], 6, i % 2 ? '#4a342a' : PAL.sacHi);
      ctx.restore();
    }, { boya: () => { a1_dolgu('#2a1020', .22); a1_gecis(0, 0, 1500, 300, [[0, 'rgba(22,8,28,.74)'], [.5, 'rgba(26,10,28,.22)'], [1, 'rgba(26,10,28,0)']]); a1_isik(1700, 900, 1250, '#ff8a2c', .50); a1_isik(1300, 560, 420, '#ffc070', .16); }, rim: { dx: 7, dy: -5, col: '#ffb45a', a: .9 } });
    // kiris + ok + el
    const kop = b > 0, nx = kop ? 742 + ei(b / .09) * 2600 : 742 - 6 * ss(0, .6, lt) + salla, ny = 772 + salla * .6;
    const el = kop ? [-eo(b / .24) * 120, eo(b / .24) * 26] : [-6 * ss(0, .6, lt) + salla, salla * .6];
    a1_fig(() => {
      const kirisCiz = () => { for (const [cl, ww] of [[OL, 15], ['#efe6d2', 7]]) { ctx.strokeStyle = cl; ctx.lineWidth = ww; ctx.lineJoin = 'round'; ctx.beginPath(); ctx.moveTo(nx + 430, ny - 800); ctx.lineTo(nx, ny); ctx.lineTo(nx + 430, ny + 800); ctx.stroke(); } };
      if (!kop || b < .12) { ctx.save(); ctx.translate(nx, ny); ctx.rotate(-.035); cel(P_poly([[-14, -15], [1500, -24], [1500, 24], [-14, 15]]), PAL.ahsapHi, PAL.ahsap, 0, -12, { lw: 9 }); for (const [sg, h] of [[-1, 92], [1, 80]]) cel(P_poly([[54, sg * 14], [22, sg * h], [270, sg * h], [372, sg * 15]]), PAL.turkuaz, PAL.turkuazSh, 0, 22, { lw: 8, shade: () => { for (let i = 0; i < 9; i++) line([[84 + i * 32, sg * 14], [40 + i * 32, sg * h]], 5, rgba(OL, .35), false); } }); line([[16, 0], [420, -1]], 7, rgba(OL, .5), false); cel(P_rr(376, -21, 34, 42, 8), PAL.altin, PAL.altinSh, 0, -8, { lw: 7 }); cel(P_rr(-26, -19, 34, 38, 9), PAL.kizil, PAL.kizilSh, 0, -8, { lw: 7 }); ctx.restore(); kirisCiz(); }
      // el: basparmak halkasi (zihgir) ile tutus
      ctx.save(); ctx.translate(el[0], el[1]); const sk = KISI.alp.ten, a = kop ? eo(b / .12) : 0;
      cel(P_seg([200, 1130], [520, 880], 330, 250, 40), PAL.celik, PAL.celikSh, 40, -20, { lw: 9 }); for (const f of [.28, .80]) { const p = [lerp(200, 520, f), lerp(1130, 880, f)]; line([[p[0] - 86, p[1] - 110], [p[0] + 92, p[1] + 118]], 46, OL, false); line([[p[0] - 86, p[1] - 110], [p[0] + 92, p[1] + 118]], 30, PAL.altin, false); }
      cel(P_smooth([[430, 800], [500, 716], [610, 690], [700, 726], [730, 800], [716, 910], [640, 986], [540, 996], [456, 930]], .5), sk[0], sk[1], 34, -16, { lw: 9 });
      for (let i = 2; i >= 0; i--) { ctx.save(); ctx.translate(664 - i * 14, 858 + i * 52); ctx.rotate(.05 + i * .08); cel(P_rr(-74, -34, 152, 70, 34), sk[0], sk[1], 18, -14, { lw: 8 }); line([[-10, -30], [-4, -4], [-12, 26]], 5, rgba(OL, .35)); ctx.restore(); }
      ctx.save(); ctx.translate(604, 800); ctx.rotate(-.10 + a * .5); cel(P_limb([0, 0], [138, 6], 42, 33), sk[0], sk[1], 12, -14, { lw: 8 }); cel(P_seg([62, 4], [104, 6], 86, 82, 12), '#e9e0c8', '#b9ad8c', 10, -10, { lw: 8 }); line([[70, -16], [96, -14]], 7, '#ffffff', false); ctx.restore();
      ctx.save(); ctx.translate(590, 742); ctx.rotate(.06 - a * .7); cel(P_limb([0, 0], [150, 4], 40, 29), sk[0], sk[1], 12, -14, { lw: 8 }); line([[74, -36], [82, -8], [76, 22]], 5, rgba(OL, .4)); cel(P_ell(158, 0, 15, 20), '#eec09a', '#c98f66', 4, -4, { lw: 5 }); ctx.restore();
      ctx.restore();
    }, { boya: () => { a1_dolgu('#2a1020', .10); a1_gecis(200, 700, 1100, 760, [[0, 'rgba(22,8,28,.46)'], [1, 'rgba(26,10,28,0)']]); a1_isik(1700, 900, 1100, '#ff8a2c', .34); }, rim: { dx: 5, dy: -5, col: '#ffb45a', a: .8 } });
  });
  specks(31, 30, t * .45, 'ember', { size: 3.6 });
  const kn = ss(.2, 1.4, lt) * .22; ctx.fillStyle = (() => { const g = ctx.createRadialGradient(1160, 470, 330, 1160, 470, 1250); g.addColorStop(0, 'rgba(16,3,4,0)'); g.addColorStop(1, `rgba(16,3,4,${.42 + kn})`); return g; })(); ctx.fillRect(0, 0, W, H);
  finish(t, { vig: .34 });
}

// ── c08 : ok direge saplanir ────────────────────────────────────────────────────────────────
// direge sapli ok: (x,y) giris noktasi, L gorunen boy, bk = titresim bukulmesi (px, kuyrukta)
function a1_sapli(x, y, L, bk, aci = 0) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(aci); const f = u => bk * u * u, n = 16, U = [], D = []; for (let i = 0; i <= n; i++) { const u = i / n; U.push([-u * L, f(u) - 11]); D.push([-u * L, f(u) + 11]); }
  cel(P_poly([...U, ...D.reverse()]), PAL.ahsapHi, PAL.ahsap, 0, -9, { lw: 7 });
  const eg = Math.atan2(2 * bk, -L); ctx.translate(-L, f(1)); ctx.rotate(-Math.atan2(2 * bk, L)); for (const sg of [-1, 1]) cel(P_poly([[8, sg * 8], [-22, sg * 58], [96, sg * 58], [150, sg * 9]]), PAL.turkuaz, PAL.turkuazSh, 0, 13, { lw: 7, shade: () => { for (let i = 0; i < 6; i++) line([[24 + i * 22, sg * 8], [-2 + i * 22, sg * 58]], 4, rgba(OL, .35), false); } });
  cel(P_rr(152, -13, 20, 26, 5), PAL.altin, PAL.altinSh, 0, -6, { lw: 5 }); cel(P_rr(-14, -13, 24, 26, 6), PAL.kizil, PAL.kizilSh, 0, -6, { lw: 6 }); ctx.restore();
}
function a1_direk(x, w, t, sal) {
  const P = P_poly([[x - w / 2, -400], [x + w / 2, -400], [x + w / 2 + 8, 1500], [x - w / 2 - 8, 1500]]);
  cel(P, '#8f5f38', '#5a361e', 74, 0, { lw: 8, shade: () => {
    ctx.fillStyle = 'rgba(255,190,110,.20)'; ctx.fillRect(x + w * .24, -400, w * .16, 1900); for (let i = 0; i < 9; i++) { const xx = x - w * .42 + i * w * .105; line([[xx, -300], [xx + Math.sin(i) * 9, 100], [xx - 7, 480], [xx + 8, 900], [xx, 1400]], 5, 'rgba(48,24,12,.42)'); } for (const [a, b] of [[-.2, 760], [.22, 170]]) { ctx.save(); ctx.translate(x + a * w, b); for (const r of [26, 15, 6]) { ctx.beginPath(); ctx.ellipse(0, 0, r * .7, r * 1.5, .1, 0, TAU); ctx.strokeStyle = 'rgba(48,24,12,.55)'; ctx.lineWidth = 4; ctx.stroke(); } ctx.restore(); } } });
  ctx.save(); P(); ctx.clip(); bordur(x - w, x + w, 32, 92, { col: PAL.kizilSh }); bordur(x - w, x + w, 890, 92, { col: PAL.turkuazSh, ic: PAL.kizil }); ctx.restore();
  for (let i = 0; i < 4; i++) a1_ip([[x - w / 2 - 12, 150 + i * 27], [x - w * .2, 164 + i * 27], [x + w * .2, 164 + i * 27], [x + w / 2 + 12, 146 + i * 27]], 24);
}
function c08(lt, dur, t) {
  const v = .07, q = lt - v, c = camGlide(lt / dur, { x: 936, y: 552, s: 1.0 }, { x: 990, y: 534, s: 1.065 }), DX = 1390, DW = 270, gx = DX - DW / 2 + 6, gy = 492;
  const bk = q > 0 ? 74 * Math.exp(-q * 3.4) * Math.sin(q * TAU * 7.2) : 0, sar = q > 0 ? Math.exp(-q * 2.0) * Math.sin(q * 9) : 0;
  cam(c, () => {
    bulanik(8, () => { cadirIci(c, t, { isik: 'gece', saat: 'gece', aciklik: null, hali: [420, 900] }); ctx.fillStyle = 'rgba(20,8,12,.26)'; ctx.fillRect(-400, -300, W + 800, 1700); glow(1800, 760, 620, '#ff8a30', .20); taht(230, 880, .62); kisi({ kim: 'alp', x: 450, y: 930, s: .66, t, ...yayPoz(.0, -.05 - .55 * ss(.45, 1.3, lt), false), kas: -.8, saskin: true, kirp: 0, bak: [1, 0], fx: .8, egik: .05 * ss(.4, 1.2, lt) }); ctx.fillStyle = 'rgba(20,8,12,.22)'; ctx.fillRect(-400, -300, W + 800, 1700); a1_mangal(770, 960, 1.0, t, 2); a1_mangal(1850, 990, 1.25, t, 6); });
    a1_fig(() => { a1_direk(DX, DW, t); // yarilan ahsap
      if (q > 0) { for (const [x1, y1, x2, y2] of [[10, -4, 74, -74], [12, 4, 96, 58], [6, -10, 26, -128], [6, 10, 34, 122]]) taper(a1_sik([[gx + x1, gy + y1], [gx + (x1 + x2) / 2 + 6, gy + (y1 + y2) / 2], [gx + x2, gy + y2]], 5), 17, '#2a160c', [.02, .8]); }
      // puskul
      ctx.save(); ctx.translate(DX + 40, 262); ctx.rotate(sar * .34 + Math.sin(t * 1.3) * .03); line([[0, 0], [0, 80]], 9, PAL.altin); cel(P_ell(0, 92, 20, 22), PAL.altin, PAL.altinSh, 7, 0); cel(P_smooth([[-18, 104], [18, 104], [36, 236], [12, 226], [0, 242], [-14, 226], [-36, 238]], .25), PAL.kizil, PAL.kizilSh, 14, 0, { shade: () => { for (const x of [-12, 0, 12]) line([[x * .6, 110], [x * 1.6, 232]], 3, rgba(OL, .4), false); } }); ctx.restore();
    }, { boya: () => { a1_gecis(1200, 0, 1620, 0, [[0, 'rgba(255,150,60,.26)'], [.4, 'rgba(20,8,20,.16)'], [1, 'rgba(20,8,20,.52)']]); a1_gecis(0, 0, 0, 1080, [[0, 'rgba(18,8,18,.45)'], [.4, 'rgba(18,8,18,0)'], [1, 'rgba(18,8,18,.30)']]); }, rim: [{ dx: -6, dy: 0, col: '#ffb060', a: .9 }, { dx: 5, dy: 0, col: '#ff8a3c', a: .5 }] });
    // ok: once ucar (uc gorunur), sonra direkte titrer
    const ox = q < 0 ? q * 6200 - 60 : 0; if (q < 0) hizCizgi(gx + ox - 860, gy, 900, 110, 5, -1, .55);
    a1_fig(() => { if (q < 0) cel(P_poly([[gx + ox - 14, gy - 20], [gx + ox + 84, gy], [gx + ox - 14, gy + 20], [gx + ox + 4, gy]]), PAL.celikHi, PAL.celikSh, 0, -9, { lw: 6 }); a1_sapli(gx + ox - 4, gy, 856, bk, .015); }, { rim: { dx: -3, dy: -4, col: '#ffb060', a: .7 } });
    if (q > 0) { patla(gx - 4, gy, 120, q / .17, '#ffe9b0'); a1_toz(gx - 70, gy + 40, 170, q / .8, { col: '#d9ba90', sh: '#a5835c', n: 9, a: .62, yuk: 1.2 }); for (const [a, b, d, e] of [[-40, -40, 8, -14], [-32, 38, 10, 14]]) cel(P_poly([[gx + a, gy + b], [gx + d, gy + e - 9], [gx + d + 4, gy + e + 9]]), PAL.ahsapHi, PAL.ahsap, 0, -4, { lw: 5 });
      for (let i = 0; i < 10; i++) { const h = k => hash(i * 5.1 + k), vx = -140 - 1150 * h(1), vy = -760 + 900 * h(2), x = gx - 14 + vx * q, y = gy + vy * (q + .05) + 2100 * q * q, z = 1 - clamp((lt - .29) / .10); if (y > 1200 || z <= 0) continue; ctx.save(); ctx.translate(x, y); ctx.rotate(h(3) * 6 + q * (6 + 9 * h(4))); cel(P_poly([[-30 * (.5 + h(5)) * z, -6 * z], [28 * (.5 + h(5)) * z, -2 * z], [-22 * (.5 + h(5)) * z, 9 * z]]), PAL.ahsapHi, PAL.ahsap, 0, -4, { lw: 4 }); ctx.restore(); } }
  });
  specks(41, 24, t, 'ember');
  stamp('ISKA', 1036, 745, pop(lt, .40, .2), { size: 104, ang: -7, col: PAL.redHi });
  finish(t, { vig: .5 });
}

// ── c09 : sabah, koyun ──────────────────────────────────────────────────────────────────────
const a1_yun = (cx, cy, rx, ry, n, k = 1.2, f = 0) => () => { ctx.beginPath(); for (let i = 0; i <= n; i++) { const a = f + i / n * TAU, m = a - TAU / n / 2, q = k + .06 * Math.sin(i * 2.7); if (!i) ctx.moveTo(cx + Math.cos(a) * rx, cy + Math.sin(a) * ry); else ctx.quadraticCurveTo(cx + Math.cos(m) * rx * q, cy + Math.sin(m) * ry * q, cx + Math.cos(a) * rx, cy + Math.sin(a) * ry); } ctx.closePath(); };
const a1_bukle = (x, y, r, a = 0) => { const P = []; for (let i = 0; i <= 14; i++) { const u = i / 14, q = a + u * TAU * 1.35, rr = r * (1 - .72 * u); P.push([x + Math.cos(q) * rr, y + Math.sin(q) * rr]); } line(P, 5, 'rgba(120,92,62,.55)'); };
function a1_koyunBas(t, o = {}) {
  const f = t * 9.5, jx = Math.sin(f) * 17, jy = Math.max(0, Math.cos(f)) * 13, kp = o.kirp ?? 0, yz = ['#54392b', '#38241b'];
  for (const sg of [-1, 1]) { ctx.save(); ctx.translate(sg * 74, -62); ctx.rotate(sg * (.20 + (sg > 0 ? (o.kulak || 0) : 0))); cel(P_smooth([[0, -24], [sg * 78, -34], [sg * 150, 2], [sg * 126, 34], [sg * 60, 32], [0, 20]], .5), yz[0], yz[1], 8, -8); ctx.fillStyle = '#c98a76'; smooth([[sg * 24, -8], [sg * 78, -16], [sg * 122, 6], [sg * 70, 16]], true, .5); ctx.fill(); ctx.restore(); }
  // cene
  cel(P_smooth([[-52 + jx, 96], [52 + jx, 96], [58 + jx, 140 + jy], [30 + jx, 176 + jy], [-30 + jx, 176 + jy], [-58 + jx, 140 + jy]], .5), '#d9b99a', '#b08c6c', 14, 0);
  cel(P_smooth([[0, -150], [74, -126], [94, -44], [76, 40], [66, 112], [34, 142], [-34, 142], [-66, 112], [-76, 40], [-94, -44], [-74, -126]], .5), yz[0], yz[1], 24, 0);
  cel(P_smooth([[-58, 78], [0, 58], [58, 78], [66, 116], [36, 146], [0, 150], [-36, 146], [-66, 116]], .5), '#e6c9ab', '#c19c7a', 16, 0); for (const sg of [-1, 1]) { ctx.fillStyle = OL; ctx.beginPath(); ctx.ellipse(sg * 22, 96, 9, 6, sg * .5, 0, TAU); ctx.fill(); } line([[0, 106], [0, 128]], 4, OL, false); line([[-34 + jx * .3, 134], [0, 128], [34 + jx * .3, 134]], 5, OL);
  for (const sg of [-1, 1]) { ctx.save(); ctx.translate(sg * 50, -42); const e = P_ell(0, 0, 27, 24); ink(e, '#f6dfa0', { lw: 5, shade: () => { ctx.fillStyle = '#1a0f0a'; ctx.beginPath(); ctx.roundRect(-17 + (o.bak || 0) * 6, -6, 34, 13, 6); ctx.fill(); ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(8 + (o.bak || 0) * 6, -6, 4.5, 0, TAU); ctx.fill(); ctx.fillStyle = yz[0]; ctx.fillRect(-40, -40, 80, 25 + 42 * kp); ctx.fillStyle = OL; ctx.fillRect(-40, -17 + 36 * kp, 80, 5 + 2 * kp); } }); ctx.restore(); }
  cel(a1_yun(0, -152, 98, 52, 9, 1.24, .2), '#fbf3e2', '#d9c9ab', 16, -10); a1_bukle(-34, -156, 16); a1_bukle(30, -164, 18, 1); a1_bukle(0, -136, 12, 2);
  // agzinda ot
  const g = [30 + jx * .7, 146 + jy * .4]; for (const [dx, dy, col] of [[96, -10, '#7da34a'], [112, 26, '#5f8a3a']]) taper(a1_sik([[g[0], g[1]], [g[0] + dx * .5, g[1] + dy * .35 - 8 + Math.sin(f) * 5], [g[0] + dx, g[1] + dy + Math.sin(f + .5) * 14]], 6), 10, col, [.02, .75]); ctx.save(); ctx.translate(g[0] + 116, g[1] + 24 + Math.sin(f + .5) * 14); for (let i = 0; i < 6; i++) { ctx.save(); ctx.rotate(i / 6 * TAU); ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.ellipse(12, 0, 10, 6, 0, 0, TAU); ctx.fill(); ctx.restore(); } ctx.fillStyle = PAL.altin; ctx.beginPath(); ctx.arc(0, 0, 7, 0, TAU); ctx.fill(); ctx.restore();
}
function a1_koyun(x, y, s, t, o = {}) {
  ctx.save(); ctx.translate(x, y); if (o.yon === -1) ctx.scale(-1, 1); olcek(s, () => {
    for (const [lx, ar] of [[330, 1], [80, 1], [270, 0], [20, 0]]) { cel(P_seg([lx, -170], [lx, -22], 58, 44, 12), ar ? '#38241b' : '#54392b', ar ? '#291a13' : '#38241b', 10, 0); cel(P_rr(lx - 26, -28, 54, 30, 8), '#241711', '#170e0a', 5, 0); }
    const nf = 1 + .008 * Math.sin(t * 2.6); ctx.save(); ctx.translate(170, -300); olcek(nf, () => { cel(a1_yun(0, 0, 300, 172, 17, 1.16, .1), '#fbf3e2', '#d6c5a5', 34, -30); for (const [a, b, r] of [[-170, -60, 24], [-60, -100, 28], [70, -96, 24], [180, -50, 28], [-90, 10, 24], [40, -10, 30], [160, 40, 26], [-10, 80, 26], [110, 100, 22], [-150, 80, 22]]) a1_bukle(a, b, r, a); }); ctx.restore();
    cel(a1_yun(476, -330, 44, 48, 7, 1.25), '#fbf3e2', '#d6c5a5', 8, -8);
    cel(a1_yun(-6, -330, 130, 126, 11, 1.2, .3), '#fbf3e2', '#d6c5a5', 22, -18);
    // can + nazar
    for (const [ww, cc] of [[19, OL], [12, PAL.kizil]]) line([[-126, -282], [-74, -226], [-10, -204], [62, -222], [118, -276]], ww, cc); ctx.save(); ctx.translate(-20, -200); ctx.rotate(Math.sin(t * 5) * .12); cel(P_smooth([[-20, 0], [20, 0], [34, 56], [-34, 56]], .35), PAL.altin, PAL.altinSh, 9, 0); ink(P_ell(0, 60, 9, 9), PAL.altinSh, { lw: 3 }); ctx.restore();
    ctx.save(); ctx.translate(-30 + (o.bx || 0), -400 + (o.by || 0)); ctx.rotate(o.eg || 0); olcek(1.12, () => a1_koyunBas(t, o)); ctx.restore();
  }); ctx.restore();
}
function a1_otlar(t, y, n, h0, h1, sd = 0) {
  for (let i = 0; i < n; i++) { const x = -160 + i * (2260 / n) + hash(i + sd) * 50, h = lerp(h0, h1, hash(i + 9 + sd)), sw = Math.sin(t * 1.9 + i) * 14 + 6; taper(a1_sik([[x, y], [x + sw * .2, y - h * .5], [x + sw, y - h]], 6), 22, ['#6f8a38', '#8ba548', '#a3b655'][i % 3], [.02, .85]);
    if (i % 5 === 1) { ctx.save(); ctx.translate(x + sw, y - h - 4); ctx.rotate(Math.sin(t * 1.9 + i) * .12); for (let j = 0; j < 5; j++) { ctx.rotate(TAU / 5); ctx.fillStyle = i % 10 === 1 ? '#fffdf5' : '#e2574a'; ctx.beginPath(); ctx.ellipse(15, 0, 13, 9, 0, 0, TAU); ctx.fill(); } ctx.fillStyle = PAL.altin; ctx.beginPath(); ctx.arc(0, 0, 8, 0, TAU); ctx.fill(); ctx.restore(); } }
}
function c09(lt, dur, t) {
  const w = i => kel(i) - (t - lt), si = w(27), c = camGlide(lt / dur, { x: 940, y: 556, s: 1.03 }, { x: 974, y: 540, s: 1.08 });
  cam(c, () => {
    a1_bozkir(c, t, 'gunduz', { ufuk: 650, gx: 1640, gy: 170, gr: 72, seed: 5 });
    ctx.fillStyle = vgrad(655, 900, [[0, 'rgba(134,164,66,.18)'], [1, 'rgba(120,156,60,.46)']]); ctx.fillRect(-300, 664, W + 600, 760);
    para(c, .62, () => { yurt(1360, 770, .56, t, 1); yurt(1760, 800, .66, t, 2); yurt(150, 752, .40, t, 3); });
    for (const [x, y, s, yn] of [[1230, 850, .19, 1], [1430, 912, .25, -1], [1700, 952, .28, 1]]) { golge(x + 60 * yn, y, 90 * s * 4, .22); a1_koyun(x, y, s, t + x, { yon: yn, by: 30, eg: .2 }); }
    golge(720, 1096, 520, .3); a1_koyun(570, 1136, 1.5, t, { kirp: a1_k(lt, [[si + .02, 0], [si + .1, 1], [si + .24, 0]]), kulak: Math.sin(clamp((lt - si) / .4) * Math.PI * 3) * .22, eg: a1_k(lt, [[0, -.03], [si, -.02], [si + .35, .13]]), bx: Math.sin(t * 2) * 3 });
    a1_otlar(t, 1130, 46, 60, 190);
  });
  specks(51, 20, t, 'dust', { size: 3.4 });
  finish(t, { vig: .22 });
}

// ── c10 : besikteki bebek ───────────────────────────────────────────────────────────────────
function c10(lt, dur, t) {
  const w = i => kel(i) - (t - lt), bb = w(30), c = camGlide(lt / dur, { x: 950, y: 566, s: 1.02 }, { x: 986, y: 546, s: 1.09 });
  const cek = a1_k(lt, [[0, 0], [.08, 0], [.30, 1, eo], [.40, .55], [.62, 1.25, eo], [bb, 1.3], [bb + .14, 0, eo]]), bir = lt > bb + .02, sal = bir ? Math.exp(-(lt - bb) * 2.4) * Math.sin((lt - bb) * 11) * -.11 : 0;
  cam(c, () => {
    a1_bozkir(c, t, 'gunduz', { ufuk: 560, gx: 1740, gy: 110, gr: 62 });
    ctx.fillStyle = vgrad(560, 900, [[0, 'rgba(134,164,66,.18)'], [1, 'rgba(120,156,60,.46)']]); ctx.fillRect(-300, 574, W + 600, 860);
    para(c, .72, () => { golge(750, 852, 640, .22); yurt(750, 850, 2.05, t, 1, { duman: false }); });
    golge(1790, 772, 110, .2); a1_koyun(1770, 772, .30, t, { yon: -1, by: 10 });
    golge(720, 1000, 460, .3); golge(1390, 984, 270, .3);
    // babanin dev migferi: cimene oturur
    ctx.save(); ctx.translate(1390, 806 + Math.abs(sal) * 20); ctx.rotate(.10 + Math.sin(t * 1.5) * .006 + sal * .35); olcek(2.75, () => { ctx.save(); ctx.beginPath(); ctx.moveTo(-140, -160); ctx.lineTo(140, -160); ctx.lineTo(140, 58); ctx.quadraticCurveTo(0, 96, -140, 58); ctx.closePath(); ctx.clip(); cel(P_poly([[-77, 40], [77, 40], [84, 100], [-84, 100]]), PAL.celikSh, '#5a626c', 14, 0, { shade: () => { for (let y = 60; y < 100; y += 9) line([[-96, y - 4], [0, y + 6], [96, y - 4]], 2, rgba(OL, .4)); } }); kKask('selcuk', { gen: 1 }, t, 0, {}); ctx.restore(); line([[-82, 70.6], [-40, 75.4], [0, 77], [40, 75.4], [82, 70.6]], LW, OL); for (let i = -9; i <= 9; i++) taper(a1_sik([[i * 10 + 3, 84], [i * 10, 74], [i * 10 + 5 * Math.sin(i * 3 + t), 62 - 9 * hash(i + 20)]], 4), 5.5, i % 2 ? '#6f8a38' : '#8ba548', [.02, .85]); }); ctx.restore();
    parilti(1452, 640, 60, (lt - bb - .5) / .5);
    ctx.save(); ctx.translate(700 + cek * 26, 960); ctx.rotate(cek * .10 + sal);
    bebek({ x: 0, y: 0, s: 1.62, t: 0, yuz: 'uyku', faz: 2, on: () => {
      const yx = 214 + cek * 12, yy = -236, A = [104, -112], B = [yx - 22, yy + 14];
      ctx.save(); ctx.translate(yx, yy); ctx.rotate(-Math.PI / 2 + .16 + cek * .06); yayEl(0, false)(); ctx.restore();
      cel(P_limb(A, B, 27, 23), PAL.keten, PAL.ketenSh, 10, -6); cel(P_seg(kAt(A, B, .72), kAt(A, B, .90), 56, 54, 6), PAL.kizil, PAL.kizilSh, 6, 0, { lw: 3.4 });
      cel(P_rr(yx - 30, yy - 24, 54, 48, 20), '#e8b488', '#c68d62', 8, 0); for (let i = 0; i < 3; i++) line([[yx + 2, yy - 10 + i * 12], [yx + 20, yy - 9 + i * 12]], 2.6, rgba(OL, .6), false);
      const C = [-134, -96], D = [-98, -56]; cel(P_limb(C, D, 25, 21), PAL.keten, PAL.ketenSh, 10, -6); cel(P_seg(kAt(C, D, .62), kAt(C, D, .9), 50, 48, 6), PAL.kizil, PAL.kizilSh, 6, 0, { lw: 3.4 }); cel(P_rr(-116, -66, 46, 40, 17), '#e8b488', '#c68d62', 6, 0); for (let i = 0; i < 3; i++) line([[-104 + i * 12, -40], [-104 + i * 12, -29]], 2.6, rgba(OL, .5), false);
      // uyku baloncugu
      const nb = (t * .62) % 1, br = 8 + 19 * eio(nb < .85 ? nb / .85 : 1); if (nb < .94) { ctx.save(); ctx.globalAlpha = .8; ink(P_ell(17 + br * .8, -148 + br * .15, br, br), '#cdeaf6', { lw: 2.6, shade: () => { ctx.fillStyle = 'rgba(255,255,255,.9)'; ctx.beginPath(); ctx.ellipse(17 + br * 1.15, -148 - br * .3, br * .26, br * .18, .6, 0, TAU); ctx.fill(); } }); ctx.restore(); } } });
    ctx.restore();
    // babanin eli yayi almaya calisir, sonra vazgecer
    const gt = bir ? eio((lt - bb) / .30) : 0, hx = 1138 + cek * 84 + gt * 940, hy = 440 + cek * 12 + gt * 70; if (lt < bb + .30) { ctx.save(); ctx.translate(hx, hy); ctx.rotate(-.30);
      cel(P_seg([1000, 0], [150, 0], 230, 160, 20), PAL.hardal, PAL.hardalSh, 0, -30); for (const x of [330, 520]) line([[x, -88], [x + 16, 0], [x - 6, 88]], 5, rgba(OL, .35)); cel(P_seg([190, 0], [116, 0], 176, 172, 10), PAL.altin, PAL.altinSh, 0, -22); for (let i = -2; i <= 2; i++) ink(P_ell(153, i * 32, 9, 9), PAL.kizil, { lw: 3 }); const sk = KISI.cagri.ten; cel(P_rr(-22, -66, 150, 132, 46), sk[0], sk[1], 0, -20); for (let i = 0; i < 4; i++) cel(P_rr(bir ? -80 : -40, -66 + i * 33, bir ? 96 : 74, 36, 17), sk[0], sk[1], 0, -9); cel(P_limb([74, -56], [bir ? 6 : -10, -78], 21, 18), sk[0], sk[1], 0, -8); ctx.restore(); }
    a1_otlar(t, 1140, 30, 40, 130, 70);
  });
  specks(61, 18, t, 'dust', { size: 3.2 });
  etiket('ALPARSLAN', 'görevi: uyumak', 1500, 226, pop(lt, bb + .13, .30), { size: 76 });
  finish(t, { vig: .24 });
}
