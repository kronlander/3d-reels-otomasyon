// a2_cocukluk.js : c11–c21, besikten tahta ve 1071 kartina. Butun yerel adlar a2_ ile baslar (dosyalar ayni kapsami paylasir).

// ═══ YARDIMCILAR ═══
const a2_w = (i, lt, t) => kel(i) - (t - lt);                                  // kelimenin cekim ici saniyesi
const a2_P = (A, B, k) => A.map((p, i) => [lerp(p[0], B[i][0], k), lerp(p[1], B[i][1], k)]);
// anahtar kareler: [[sn, deger, ease?], …]; ease o anahtara VARIS egrisi
function a2_an(x, K) { if (x <= K[0][0]) return K[0][1]; for (let i = 1; i < K.length; i++) if (x <= K[i][0]) return lerp(K[i - 1][1], K[i][1], (K[i][2] || eio)((x - K[i - 1][0]) / (K[i][0] - K[i - 1][0]))); return K[K.length - 1][1]; }
const a2_lin = k => clamp(k), a2_ei2 = k => clamp(k) ** 2, a2_eo2 = k => 1 - (1 - clamp(k)) ** 2;
// iki kemikli kol/bacak: dirsek noktasi (uzanmazsa kemikler uzar)
function a2_ik(A, B, L1, L2, yon = 1) {
  const dx = B[0] - A[0], dy = B[1] - A[1], d = Math.hypot(dx, dy) || 1e-6, m = (L1 + L2) * .995, q = d > m ? d / m : 1; L1 *= q; L2 *= q;
  const a = (L1 * L1 - L2 * L2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, L1 * L1 - a * a)), ux = dx / d, uy = dy / d; return [A[0] + ux * a - uy * h * yon, A[1] + uy * a + ux * h * yon];
}
// dunya noktasi → kisi() govde uzayi (kolHedef icin). o: kisi'ye verilen { kim, x, y, s, don, yon, otur }
function a2_govde(o, wx, wy) {
  const s = o.s * (KISI[o.kim].boy || 1); let q = rot2([wx, wy], [o.x, o.y], -(o.don || 0)); q = [q[0] - o.x, q[1] - o.y]; if (o.yon === -1) q = (() => { const z = [wx - o.x, wy - o.y], c = Math.cos(-(o.don || 0)), n = Math.sin(-(o.don || 0)), zx = -z[0]; return [zx * c - z[1] * n, zx * n + z[1] * c]; })();
  return [q[0] / s, q[1] / s + (OTUR_Y[o.otur] || 1000)];
}
const a2_el = (o, sg, wx, wy, ek = {}) => { const p = a2_govde(o, wx, wy); return { ...kolHedef(sg, p[0], p[1], { G: KISI[o.kim].gen, ters: ek.ters }), ...ek }; };
// serbest yetiskin eli (el uzayi: +y parmak yonu), e = olcek
function a2_elCiz(tip, e, sg, C) {
  if (tip === 'yumruk') { cel(P_rr(-27 * e, -26 * e, 54 * e, 54 * e, 18 * e), C[0], C[1], 8 * e, 0); for (let i = 0; i < 3; i++) line([[(-15 + i * 14) * e, 12 * e], [(-15 + i * 14) * e, 25 * e]], 2.4, rgba(OL, .55), false); cel(P_ell(-sg * 23 * e, -2, 10 * e, 16 * e, sg * .3), C[0], C[1], 3, 0, { lw: 3.4 }); }
  else { cel(P_ell(-sg * 26 * e, 6 * e, 9 * e, 20 * e, sg * .7), C[0], C[1], 3, 0); for (let i = 0; i < 4; i++) cel(P_limb([(-17 + i * 11.5) * e, 18 * e], [(-19 + i * 13) * e, (44 - Math.abs(i - 1.4) * 5) * e], 7.5 * e, 6.5 * e), C[0], C[1], 3, 0, { lw: 3.4 }); cel(P_rr(-25 * e, -22 * e, 50 * e, 46 * e, 16 * e), C[0], C[1], 6 * e, 0); }
}
// serbest on kol: A dirsek → B avuc ortasi (dunya), r yen yaricapi
function a2_onKol(A, B, r, renk, C, o = {}) {
  const d = [B[0] - A[0], B[1] - A[1]], L = Math.hypot(d[0], d[1]), u = [d[0] / L, d[1] / L], e = r / 34 * (o.e || 1), W = [B[0] - u[0] * 24 * e, B[1] - u[1] * 24 * e];
  cel(P_limb(A, W, r * 1.1, r * .92), renk[0], renk[1], 14, -6); cel(P_seg(kAt(A, W, .8), kAt(A, W, .99), r * 2.05, r * 2, 5), PAL.altin, PAL.altinSh, 8, 0, { lw: 3.4 });
  ctx.save(); ctx.translate(B[0], B[1]); ctx.rotate(Math.atan2(u[1], u[0]) - Math.PI / 2); a2_elCiz(o.el || 'avuc', e, o.sg || 1, C); ctx.restore();
}
// kisi()'nin tek kolu, ayni govde donusumuyle (yorgan gibi bir seyin USTUNE yeniden cizmek icin)
function a2_kolTek(o, sg, a, t) { const P = KISI[o.kim], G = P.gen; ctx.save(); ctx.translate(o.x, o.y); ctx.rotate(o.don || 0); olcek(o.s * (P.boy || 1), () => { ctx.translate(0, -(OTUR_Y[o.otur] || 1000)); kKol(kolGeo(sg, a, G), a, G, o.giy || P.giy, P.renk, { sk: P.ten[0], sh: P.ten[1] }, o, t); }); ctx.restore(); }
// dirsekli cocuk: kit cocugu + kendi kollarimiz. o.sol / o.sag = { p: [x, y] avuc (cocuk uzayi, tepe 0 taban 620), dir: +1 dirsek disari, esya, esyaOn }
const a2_SK = ['#e2ab7c', '#bf855a'];
function a2_cocuk(o) {
  const gizli = { ab: Math.PI / 2, uz: -9 }, t = o.t || 0, nf = Math.sin(t * 2.4) * 1.6;
  const kol = (sg, a) => {
    const S = [sg * 57, 339], H = [a.p[0], a.p[1] + nf], q0 = a.L || 1, E = a2_ik(S, H, 70 * q0, 78 * q0, -sg * (a.dir ?? 1)), dl = Math.hypot(H[0] - E[0], H[1] - E[1]) || 1, u = [(H[0] - E[0]) / dl, (H[1] - E[1]) / dl], B = [H[0] - u[0] * 20, H[1] - u[1] * 20];
    const ust = P_limb(S, E, 36, 28), alt = P_limb(E, B, 27, 25); for (const q of [ust, alt]) { q(); ctx.strokeStyle = OL; ctx.lineWidth = LW * 2 * LWK; ctx.lineJoin = 'round'; ctx.stroke(); }
    cel(alt, PAL.kizil, PAL.kizilSh, 11, -3, { noStroke: true }); cel(ust, PAL.kizil, PAL.kizilSh, 13, -3, { noStroke: true });
    cel(P_seg(kAt(E, B, .62), kAt(E, B, .98), 57, 56, 5), PAL.altin, PAL.altinSh, 7, 0, { lw: 3.4 });
    ctx.save(); ctx.translate(H[0], H[1]); ctx.rotate(Math.atan2(u[1], u[0]) - Math.PI / 2); if (a.esya) a.esya(sg, t); cel(P_ell(0, 0, 24, 23), a2_SK[0], a2_SK[1], 7, 0); cel(P_ell(-sg * 15, -7, 9, 13, sg * .5), a2_SK[0], a2_SK[1], 3, 0, { lw: 3.2 }); if (a.esyaOn) a.esyaOn(sg, t); ctx.restore();
  };
  const sira = o.onde === 'sol' ? [[1, o.sag], [-1, o.sol]] : [[-1, o.sol], [1, o.sag]];
  cocuk({ ...o, kolSol: gizli, kolSag: gizli, on: () => { for (const [sg, a] of sira) kol(sg, a); if (o.ustune) o.ustune(); } });
}
// cocuk yayi: yayEl'in kucultulmusu; q = olcek. Kiris eli: avuc + yon * a2_ip(k) * q
const a2_ip = k => -(30 + k * 40) - 10 - k * 330;
const a2_yay = (k, q = .52, ok = true) => () => { ctx.save(); olcek(q, yayEl(k, ok)); ctx.restore(); };

// etekte ipli toz bulutu: dolu, golgeli yumaklar. k 0…1
function a2_toz(x, y, r, k, o = {}) {      // tek parca, kabarik toz bulutu: once ortak kontur, sonra dolgu; sonunda butun olarak solar
  if (k <= 0 || k >= 1) return; const n = o.n || 7, B = [], kuc = 1 - .25 * ss(.6, 1, k);
  for (let i = 0; i < n; i++) { const h = q => hash(i * 5.1 + q + (o.seed || 0)), d = (i / (n - 1) - .5) * 2, rr = r * (.17 + .15 * h(3)) * (.4 + .7 * eo(k * 1.6)) * kuc; if (rr < 2) continue; B.push([x + (d * .8 + (o.yon || 0) * (.4 + h(1))) * r * (.35 + eo(k)), y - h(2) * r * .5 * eo(k) - rr * .55, rr]); }
  const ciz = () => {
    for (const [a, b, q] of B) { P_ell(a, b, q, q * .92)(); ctx.strokeStyle = o.ol || '#8a7148'; ctx.lineWidth = LW * 2 * LWK; ctx.stroke(); }
    for (const [a, b, q] of B) { ctx.fillStyle = o.sh || '#cdb283'; P_ell(a, b, q, q * .92)(); ctx.fill(); }
    for (const [a, b, q] of B) { ctx.save(); P_ell(a, b, q, q * .92)(); ctx.clip(); ctx.fillStyle = o.col || '#ecd9b2'; P_ell(a + q * .2, b - q * .22, q * .96, q * .9)(); ctx.fill(); ctx.restore(); }
  };
  if (k < .55) { ciz(); return; }
  const Lk = layer('a2toz'), lg = Lk.getContext('2d'); lg.setTransform(ctx.getTransform()); withCtx(lg, ciz); ctx.save(); baseT(); ctx.globalAlpha *= 1 - ss(.55, 1, k); ctx.drawImage(Lk, 0, 0, W, H); ctx.restore();
}
// buhar
function a2_buhar(x, y, s, t, n = 3) { for (let i = 0; i < n; i++) { const P = []; for (let j = 0; j <= 8; j++) P.push([x + (i - (n - 1) / 2) * 34 * s + Math.sin(t * 2.2 + j * .8 + i * 2) * 11 * s, y - j * 20 * s]); taper(P, 9 * s, 'rgba(255,255,255,.42)', [.3, .5]); } }
// sekiz kollu yildiz yolu
const a2_yildiz = (x, y, R, ic = .76, a0 = 0) => { const P = []; for (let i = 0; i < 16; i++) { const rr = i % 2 ? R * ic : R, a = a0 + i / 16 * TAU; P.push([x + Math.cos(a) * rr, y + Math.sin(a) * rr]); } return P; };
// on plan otlari (bulaniklik yerine koyu, buyuk)
function a2_otlar(c, y, t, col, n = 26, seed = 3) { para(c, 1.35, () => { for (let i = 0; i < n; i++) { const h = q => hash(seed * 9 + i * 4.3 + q), x = -200 + i * (W + 400) / n + h(1) * 60, L = 70 + h(2) * 120, e = (h(3) - .5) * 60 + Math.sin(t * 1.7 + i * .6) * 9; taper([[x, y + 30], [x + e * .35, y - L * .5], [x + e, y - L]], 17, col, [.02, .75]); } }); }

// koyun: sola bakar. (x,y) ayak tabani, s 1 ≈ 380 px en. stres 0…1, cene: cigneme
function a2_koyun(o) {      // c09'daki koyunun aynisi (koyu yuz, krem burun, kehribar goz, cingirak), sola bakar. (x,y) ayak tabani
  const t = o.t, st = o.stres || 0, tit = st * Math.sin(t * 44) * 4, Y = ['#54392b', '#38241b'], yun = (cx, cy, rx, ry, n, k = 1.2, f = 0) => () => { ctx.beginPath(); for (let i = 0; i <= n; i++) { const a = f + i / n * TAU, m = a - TAU / n / 2, q = k + .06 * Math.sin(i * 2.7); if (!i) ctx.moveTo(cx + Math.cos(a) * rx, cy + Math.sin(a) * ry); else ctx.quadraticCurveTo(cx + Math.cos(m) * rx * q, cy + Math.sin(m) * ry * q, cx + Math.cos(a) * rx, cy + Math.sin(a) * ry); } ctx.closePath(); };
  const buk = (x, y, r, a) => { ctx.save(); ctx.translate(x, y); ctx.rotate(a); ctx.beginPath(); ctx.arc(0, 0, r, .3, 4.4); ctx.arc(r * .2, r * .06, r * .5, 4.2, 7.4); ctx.strokeStyle = 'rgba(120,92,62,.55)'; ctx.lineWidth = 5 * LWK; ctx.lineCap = 'round'; ctx.stroke(); ctx.restore(); };
  ctx.save(); ctx.translate(o.x + tit, o.y); olcek(o.s, () => {
    for (const [lx, ar] of [[330, 1], [80, 1], [270, 0], [20, 0]]) { cel(P_seg([lx, -170], [lx, -22], 58, 44, 12), ar ? Y[1] : Y[0], ar ? '#291a13' : Y[1], 10, 0); cel(P_rr(lx - 26, -28, 54, 30, 8), '#241711', '#170e0a', 5, 0); }
    const nf = 1 + .01 * Math.sin(t * 2.6) + (o.oh || 0) * .035; ctx.save(); ctx.translate(170, -300); ctx.scale(nf, nf); cel(yun(0, 0, 300, 172, 17, 1.16, .1), '#fbf3e2', '#d6c5a5', 34, -30); for (const [a, b, r] of [[-170, -60, 24], [-60, -100, 28], [70, -96, 24], [180, -50, 28], [-90, 10, 24], [40, -10, 30], [160, 40, 26], [-10, 80, 26], [110, 100, 22]]) buk(a, b, r, a); ctx.restore();
    cel(yun(-6, -330, 130, 126, 11, 1.2, .3), '#fbf3e2', '#d6c5a5', 22, -18);
    line([[-104, -262], [-20, -206], [80, -252]], 17, OL); line([[-104, -262], [-20, -206], [80, -252]], 10, PAL.kizil); ctx.save(); ctx.translate(-20, -200); ctx.rotate(Math.sin(t * (5 + st * 30)) * .12); cel(P_smooth([[-20, 0], [20, 0], [34, 56], [-34, 56]], .35), PAL.altin, PAL.altinSh, 9, 0); ink(P_ell(0, 60, 9, 9), PAL.altinSh, { lw: 3 }); ctx.restore();
    ctx.save(); ctx.translate(-30 + (o.bx || 0), -400 + (o.by || 0)); ctx.rotate(o.eg || 0); olcek(1.12, () => {
      const f = t * 11, c = o.cene || 0, jx = Math.sin(f) * 17 * c, jy = Math.max(0, Math.cos(f)) * 13 * c + st * 10, uy = o.uyku ?? 0;
      for (const sg of [-1, 1]) { ctx.save(); ctx.translate(sg * 74, -62); ctx.rotate(sg * lerp(.2, -.34, st) + Math.sin(t * 30) * .05 * st); cel(P_smooth([[0, -24], [sg * 78, -34], [sg * 150, 2], [sg * 126, 34], [sg * 60, 32], [0, 20]], .5), Y[0], Y[1], 8, -8); ctx.fillStyle = '#c98a76'; smooth([[sg * 24, -8], [sg * 78, -16], [sg * 122, 6], [sg * 70, 16]], true, .5); ctx.fill(); ctx.restore(); }
      cel(P_smooth([[-52 + jx, 96], [52 + jx, 96], [58 + jx, 140 + jy], [30 + jx, 176 + jy], [-30 + jx, 176 + jy], [-58 + jx, 140 + jy]], .5), '#d9b99a', '#b08c6c', 14, 0);
      cel(P_smooth([[0, -150], [74, -126], [94, -44], [76, 40], [66, 112], [34, 142], [-34, 142], [-66, 112], [-76, 40], [-94, -44], [-74, -126]], .5), Y[0], Y[1], 24, 0);
      cel(P_smooth([[-58, 78], [0, 58], [58, 78], [66, 116], [36, 146], [0, 150], [-36, 146], [-66, 116]], .5), '#e6c9ab', '#c19c7a', 16, 0); for (const sg of [-1, 1]) { ctx.fillStyle = OL; ctx.beginPath(); ctx.ellipse(sg * 22, 96, 9, 6, sg * .5, 0, TAU); ctx.fill(); } line([[0, 106], [0, 126]], 4, OL, false);
      if (st > .4) ink(P_ell(0, 138, 17, 11 * st), '#3a1712', { lw: 4 }); else line([[-34 + jx * .3, 128], [0, 136], [34 + jx * .3, 128]], 5, OL);
      for (const sg of [-1, 1]) { ctx.save(); ctx.translate(sg * 50, -42); const q = 1 + st * .34; ink(P_ell(0, 0, 27 * q, 24 * q), '#f6dfa0', { lw: 5, shade: () => { ctx.fillStyle = '#1a0f0a'; ctx.beginPath(); const pw = lerp(34, 16, st); ctx.roundRect(-pw / 2 + (o.bak || 0) * 8, -6, pw, 13, 6); ctx.fill(); ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(6 + (o.bak || 0) * 8, -6, 4, 0, TAU); ctx.fill(); const kp = Math.max(uy, kirp(t, 21) * (1 - st)), al = lerp(lerp(25, 0, st), 62, kp); ctx.fillStyle = Y[0]; ctx.fillRect(-46, -44, 92, al + (st > .5 ? 0 : 4)); if (al > 6) { ctx.fillStyle = OL; ctx.fillRect(-46, -40 + al, 92, 5); } } }); ctx.restore(); }
      cel(yun(0, -152, 98, 52, 9, 1.24, .2), '#fbf3e2', '#d9c9ab', 16, -10); buk(-34, -156, 16, 0); buk(30, -164, 18, 1); buk(0, -136, 12, 2);
    }); ctx.restore();
  }); ctx.restore();
}

// ═══ c11 : besikten bakis, Cagri Bey egilir ═══
function a2_bebekKol(A, B, r, o = {}) {      // tombul bebek kolu: beyaz yen, kirmizi bilezik (c10 gibi), el
  const C = ['#e8b488', '#c68d62'], d = Math.atan2(B[1] - A[1], B[0] - A[0]), m = kAt(A, B, .66), m2 = kAt(A, B, .78); cel(P_limb(A, B, r * 1.0, r * .84), C[0], C[1], 14, -8); cel(P_limb(A, m, r * 1.34, r * 1.12), PAL.keten, PAL.ketenSh, 16, -8); cel(P_seg(m, m2, r * 2.3, r * 2.2, 6), PAL.kizil, PAL.kizilSh, 9, 0, { lw: 3.6 });
  ctx.save(); ctx.translate(B[0], B[1]); ctx.rotate(d + Math.PI / 2); const q = r / 30, ac = o.ac ?? 1;
  if (ac > .3) for (let i = 0; i < 4; i++) cel(P_limb([(-20 + i * 13) * q, -14 * q], [(-27 + i * 18) * q, (-30 - 20 * ac + Math.abs(i - 1.5) * 5) * q], 10 * q, 9 * q), C[0], C[1], 4, 0, { lw: 3.6 });
  cel(P_ell(0, 0, 31 * q, 29 * q), C[0], C[1], 9 * q, 0); if (ac <= .3) for (let i = 0; i < 3; i++) line([[(-13 + i * 13) * q, -25 * q], [(-13 + i * 13) * q, -11 * q]], 3, rgba(OL, .55), false);
  cel(P_ell((o.sg || 1) * 26 * q, 2 * q, 11 * q, 18 * q, (o.sg || 1) * (ac > .3 ? .7 : -.5)), C[0], C[1], 4, 0, { lw: 3.6 }); ctx.restore();
}
function c11(lt, dur, t) {
  const w = i => a2_w(i, lt, t), c = camGlide(lt / dur, { x: 950, y: 560, s: 1.02, r: -.014 }, { x: 985, y: 536, s: 1.075, r: .008 }), g = eo((lt + .1) / .62), k2 = ss(.3, .62, lt);
  cam(c, () => {
    bulanik(8, () => { gok(c, t, 'gunduz', { gx: 1650, gy: 160, gr: 74 }); ctx.save(); ctx.translate(150, 1190); ctx.rotate(.13); yurt(0, 0, 1.75, t, 1); ctx.restore(); ctx.save(); ctx.translate(1860, 1230); ctx.rotate(-.16); yurt(0, 0, 1.35, t, 2, { duman: false }); ctx.restore(); });
    huzme(1650, 160, 1300, 9, '#fff3cf', .12, t);
    const o = { kim: 'cagri', x: lerp(1400, 1150, g), y: lerp(2230, 2560, g), s: 2.36, don: lerp(.03, -.03, g) };
    kisi({ ...o, t, kas: lerp(.1, -.35, k2), agiz: lt > w(32) - .06 ? 'sirit' : 'gulus', bak: [-.35, .8], fx: -.35, egik: lerp(.12, -.07, g) + Math.sin(t * 2.4) * .012, kolSol: { ab: .78, bend: 1.82 + Math.sin(t * 12) * .17, el: 'avuc' }, kolSag: { ab: .5, bend: -.5 } });
    // on plan: besigin ayak ucu, kundagimiz, kendi ellerimiz
    para(c, 1.18, () => {
      cel(P_smooth([[-140, 1010], [330, 912], [960, 890], [1590, 912], [2060, 1010], [2060, 1300], [-140, 1300]], .4), PAL.ahsapHi, PAL.ahsap, 0, 14); line([[-140, 1034], [330, 938], [960, 916], [1590, 938], [2060, 1034]], 3, rgba(OL, .35));
      cel(P_smooth([[-60, 1120], [360, 972], [960, 950], [1560, 972], [1980, 1120], [1900, 1300], [0, 1300]], .4), '#5a3820', '#452915', 0, 30);
      const nf = Math.sin(t * 2.4) * 5; cel(P_smooth([[430, 1230], [520, 1060 - nf], [740, 986 - nf], [960, 972 - nf], [1190, 986 - nf], [1400, 1060 - nf], [1490, 1230], [960, 1300]], .5), PAL.keten, PAL.ketenSh, 40, -18, { shade: () => { cel(P_poly([[430, 1010], [500, 960], [1500, 1130], [1500, 1200]]), PAL.kizil, PAL.kizilSh, 0, -12); cel(P_poly([[1490, 1000], [1420, 950], [430, 1130], [430, 1200]]), PAL.kizil, PAL.kizilSh, 0, -12); } });
      a2_bebekKol([600, 1150], [540 + Math.sin(t * 10) * 16, 905 + Math.cos(t * 8.6) * 12], 46, { ac: 1, sg: 1 }); a2_bebekKol([1330, 1150], [1392 + Math.sin(t * 9 + 1) * 14, 896 + Math.cos(t * 9.4) * 12], 46, { ac: 1, sg: -1 });
    });
  });
  for (const [x, L, i] of [[118, 190, 0], [252, 96, 1], [1806, 170, 2]]) { const e = Math.sin(t * 1.6 + i * 1.7) * .07; ctx.save(); ctx.translate(x, -10); ctx.rotate(e); line([[0, 0], [0, L]], 5, '#7a4a2c', false); if (i === 1) { cel(P_poly(a2_yildiz(0, L + 40, 46)), PAL.altin, PAL.altinSh, 8, -6); ink(P_ell(0, L + 40, 16, 16), PAL.turkuaz, { lw: 3.4 }); } else { cel(P_ell(0, L + 24, 27, 27), i ? PAL.kizil : PAL.turkuaz, i ? PAL.kizilSh : PAL.turkuazSh, 8, -6); for (const d of [-9, 0, 9]) line([[d * .6, L + 50], [d * 1.6, L + 112]], 5, i ? PAL.kizil : PAL.turkuazSh, false); } ctx.restore(); }
  etiket('ÇAĞRI BEY', 'baban', 452, 322, pop(lt, w(32) - .02), { size: 74, rest: -3 });
  specks(11, 18, t, 'dust', { col: '#ffffff' }); finish(t);
}

// ═══ c12 : Tugrul Bey obur yandan, bebek sakala yapisir ═══
function c12(lt, dur, t) {
  const w = i => a2_w(i, lt, t), c = camGlide(lt / dur, { x: 930, y: 556, s: 1.01, r: .008 }, { x: 975, y: 566, s: 1.075, r: -.006 });
  const tut = w(35) - .1, g = eo((lt + .16) / .5), cek = a2_an(lt, [[tut, 0], [tut + .2, 1, eo], [tut + .36, .72], [tut + .54, 1.06], [tut + .74, .84], [dur + .1, 1]]), yak = ss(tut - .14, tut, lt);
  cam(c, () => {
    bulanik(6, () => { bozkir(c, t, 'gunduz', { ufuk: 640, gx: 420, gy: 180, cadir: 3 }); yurt(1430, 900, 1.35, t, 1); });
    const cg = { kim: 'cagri', x: 1640, y: 1560, s: 1.25, don: -.05 + Math.sin(t * 8) * .012 * yak }; kisi({ ...cg, t, faz: 2, kas: -.3, agiz: lt > tut + .1 ? 'sirit' : 'gulus', kirp: lt > tut + .16 ? .8 : undefined, bak: [-.9, .4], fx: -.7, kolSol: a2_el(cg, -1, 1520, 1060), kolSag: a2_el(cg, 1, 1700, 1010, { el: 'avuc' }) });
    // Tugrul
    const o = { kim: 'tugrul', x: lerp(120, 392, g), y: 1800 + cek * 26, s: 1.56, don: lerp(.10, .235, g) + cek * .03 }, eski = KISI.tugrul.sakal;
    const yum = [lerp(lerp(1010, 905, yak), 978, cek), lerp(lerp(700, 716, yak), 792, cek) + Math.sin(t * 24) * 2 * cek];      // bebegin yumrugu (dunya)
    KISI.tugrul.sakal = 'kisa'; try {
    kisi({ ...o, t, kas: lerp(.1, -.9, cek), saskin: cek > .3, kirp: lt > tut - .16 ? 0 : undefined, agiz: cek > .3 ? 'acik' : 'gulus', ac: cek > .3 ? .55 : 0, bak: [.75, .7], fx: .55, egik: lerp(.02, .17, cek), kolSol: { ab: lerp(.6, 1.18, cek), bend: lerp(.7, 1.5, cek) + Math.sin(t * 17) * .13 * cek, el: 'avuc' }, kolSag: a2_el(o, 1, lerp(600, 742, cek), lerp(1010, 905, cek) + Math.sin(t * 15) * 8 * cek, { el: 'avuc' }),
      on: () => { // sakal: ceneden bebegin yumruguna gerilir
        const e = lerp(.02, .17, cek), bs = p => { const q = [p[0] * 1.12, (p[1] - 206) * 1.12]; return [q[0] * Math.cos(e) - q[1] * Math.sin(e), 206 + q[0] * Math.sin(e) + q[1] * Math.cos(e)]; }, fx = 7, uc0 = [16 + Math.sin(t * 2) * 8, 372], uc1 = a2_govde(o, yum[0], yum[1]), uc = [lerp(uc0[0], uc1[0], yak), lerp(uc0[1], uc1[1], yak)];
        const L = bs([-66 + fx, 152]), R = bs([66 + fx, 146]), Lk = bs([-52 + fx, 206]), Rk = bs([62 + fx, 190]), dx = uc[0] - (Lk[0] + Rk[0]) / 2, dy = uc[1] - (Lk[1] + Rk[1]) / 2, d = Math.hypot(dx, dy), n = [-dy / d, dx / d], m = [(Lk[0] + Rk[0]) / 2 + dx * .55, (Lk[1] + Rk[1]) / 2 + dy * .55 + 14 * (1 - cek)], gw = lerp(44, 27, cek), uw = lerp(13, 15, cek);
        const yol = P_smooth([L, bs([-30 + fx, 168]), bs([0 + fx, 172]), bs([30 + fx, 166]), R, Rk, [m[0] - n[0] * gw, m[1] - n[1] * gw], [uc[0] - n[0] * uw, uc[1] - n[1] * uw], [uc[0] + dx / d * 22, uc[1] + dy / d * 22], [uc[0] + n[0] * uw, uc[1] + n[1] * uw], [m[0] + n[0] * gw, m[1] + n[1] * gw], Lk], .5);
        cel(yol, '#8d8279', '#6b6058', 10, -8, { noStroke: true, shade: () => { for (const q of [-.6, -.2, .2, .6]) line([bs([q * 52 + fx, 178]), [m[0] - n[0] * gw * -q * -1, m[1] - n[1] * gw * -q * -1], [uc[0], uc[1]]], 3, '#b1a69b'); } });
        line([L, Lk, [m[0] + n[0] * gw, m[1] + n[1] * gw], [uc[0] + n[0] * uw, uc[1] + n[1] * uw], [uc[0] + dx / d * 22, uc[1] + dy / d * 22], [uc[0] - n[0] * uw, uc[1] - n[1] * uw], [m[0] - n[0] * gw, m[1] - n[1] * gw], Rk, R], LW, OL);
      } });
    } finally { KISI.tugrul.sakal = eski; }
    // bebek
    bebek({ x: 1240, y: 1010, s: 1.5, t, yuz: lt > tut ? 'kis' : 'mutlu', bak: [-.8, -.5], fx: -.55, egik: -.06 * cek + Math.sin(t * 9) * .02 * yak });
    a2_bebekKol([1098, 872], yum, 37, { ac: 1 - yak, sg: 1 }); a2_bebekKol([1384, 880], [1462 + Math.sin(t * 13) * 9 * yak, 772 + Math.cos(t * 11) * 14 * yak], 36, { ac: 1, sg: -1 });
  });
  etiket('TUĞRUL BEY', 'amcan', 318, 186, pop(lt, w(35) - .02), { size: 70, rest: -3 });
  specks(12, 16, t, 'dust', { col: '#ffffff' }); finish(t);
}

// ═══ c13 : aile dukkani tabelasi ═══
function a2_tezgah(x, y, t) {      // devlet malzemeleri: tac, migfer, minik cadir, harita rulosu
  golge(x, y + 4, 360, .3); cel(P_rr(x - 290, y - 128, 580, 128, 8), PAL.ahsap, PAL.ahsapSh, 60, 0); for (const i of [-1, 0, 1]) line([[x + i * 145, y - 112], [x + i * 145, y - 6]], 3, rgba(OL, .4), false);
  ctx.save(); P_poly([[x - 310, y - 146], [x + 310, y - 146], [x + 310, y - 70], [x - 310, y - 70]])(); ctx.clip(); bordur(x - 330, x + 330, y - 146, 62, { col: PAL.turkuazSh, ic: PAL.kizil }); ctx.restore(); cel(P_rr(x - 316, y - 160, 632, 22, 8), PAL.ahsapHi, PAL.ahsap, 0, 6);
  const tac = (cx, cy, s, col = [PAL.altin, PAL.altinSh], tas = PAL.kizil) => { ctx.save(); ctx.translate(cx, cy); olcek(s, () => { cel(P_poly([[-60, 0], [-68, -66], [-34, -36], [0, -88], [34, -36], [68, -66], [60, 0]]), col[0], col[1], 16, 0); for (const q of [-68, 0, 68]) ink(P_ell(q, q ? -70 : -92, 9, 9), PAL.altinHi, { lw: 3 }); for (const q of [-32, 0, 32]) ink(P_ell(q, -16, 8, 8), q ? tas : PAL.turkuaz, { lw: 2.6 }); }); ctx.restore(); };
  tac(x - 212, y - 160, .95); tac(x - 92, y - 160, .66, [PAL.celik, PAL.celikSh], PAL.lacivert);
  yurt(x + 60, y - 160, .23, t, 1, { duman: false }); cel(P_seg([x + 168, y - 174], [x + 286, y - 182], 30, 30, 10), PAL.paper, PAL.paperSh, 0, -8); line([[x + 222, y - 192], [x + 226, y - 163]], 7, PAL.kizil, false);
}
function c13(lt, dur, t) {
  const w = i => a2_w(i, lt, t), c = camGlide(lt / dur, { x: 935, y: 566, s: 1.0 }, { x: 980, y: 528, s: 1.075 }), kk = w(39) + .04, u = lt - kk, cek = eio((lt - (kk - .42)) / .42), son = ss(.28, .5, u);
  const an = (u < 0 ? 12.5 * (1 - cek) + Math.sin(t * 2.6) * .8 * (1 - cek) : -2.6 * Math.exp(-4.2 * u) * Math.sin(u * 13)) * D2R, P0 = [520, 268], Rr = rot2([1400, 268], P0, an), mak = [1452, 186];
  cam(c, () => {
    bozkir(c, t, 'gunduz', { ufuk: 660, gx: 250, gy: 150, cadir: 3, seed: 3 }); yurt(960, 900, 1.72, t, 1);
    for (const x of [430, 1490]) { golge(x, 934, 60, .3); cel(P_rr(x - 20, 140, 40, 800, 8), PAL.ahsap, PAL.ahsapSh, 14, 0); for (const y of [330, 610, 800]) line([[x - 8, y], [x + 2, y + 34], [x - 4, y + 66]], 2.6, rgba(OL, .4)); }
    line([[430, 150], [430, 46]], 9, PAL.ahsapSh, false); line([[1490, 150], [1490, 46]], 9, PAL.ahsapSh, false); cel(P_rr(372, 150, 1176, 40, 10), PAL.ahsapHi, PAL.ahsap, 0, -12); sancak(430, 60, 118, t, { yon: -1 }); sancak(1490, 60, 118, t, { faz: 2, col: PAL.turkuaz, sh: PAL.turkuazSh });
    a2_tezgah(960, 946, t);
    // Cagri: bir eli belinde, oburuyle "kaldir, kaldir" yapar; tabela oturunca bize sunar
    const cg = { kim: 'cagri', x: 226, y: 1012, s: .84 }, sal = Math.sin(t * 11) * 34 * (1 - ss(-.1, .1, u)); golge(226, 1010, 150, .3);
    kisi({ ...cg, t, kas: lerp(.5, -.25, son), agiz: son > .4 ? 'sirit' : 'gulus', bak: [lerp(.95, .1, son), lerp(-.3, 0, son)], fx: lerp(.6, .15, son), egik: lerp(.06, -.06, son), don: lerp(.015, -.015, son), kolSol: kolHedef(-1, -112, 470), kolSag: a2_el(cg, 1, 424 + son * 20, 520 + sal + son * 10, { el: 'avuc', ters: true }) });
    // Tugrul ipi ceker
    const tg = { kim: 'tugrul', x: 1668, y: 1012, s: .84, don: .06 * Math.sin(Math.PI * clamp((lt - kk + .42) / .8)) }, el1 = [1560, lerp(452, 566, cek)], el2 = [1580, lerp(532, 640, cek)], ip = '#d8b27c'; golge(1668, 1010, 150, .3);
    const hat = (a, b) => { line([a, b], 10, OL, false); line([a, b], 5.4, ip, false); };
    kisi({ ...tg, t, faz: 1, kas: lerp(.9, -.1, son), agiz: u > .1 ? 'gulus' : 'duz', bak: [lerp(-.85, 0, ss(.5, .7, u)), lerp(-.6, 0, ss(.5, .7, u))], fx: lerp(-.55, -.1, ss(.5, .7, u)), egik: lerp(-.07, .05, son), kolSol: a2_el(tg, -1, el1[0], el1[1]), kolSag: a2_el(tg, 1, el2[0], el2[1]) });
    hat([P0[0], 176], P0);
    // tabela
    ctx.save(); ctx.translate(P0[0], P0[1]); ctx.rotate(an); ctx.fillStyle = 'rgba(30,14,8,.28)'; ctx.beginPath(); ctx.roundRect(-46, 20, 968, 268, 22); ctx.fill();
    cel(P_rr(-56, 0, 968, 268, 20), PAL.ahsapHi, PAL.ahsap, 26, -14, { shade: () => { for (const [y, f] of [[90, 0], [178, 2]]) line([[-60, y], [300, y + 5 - f], [640, y - 4 + f], [930, y + 2]], 3, rgba(OL, .32)); for (let i = 0; i < 9; i++) line([[-20 + i * 110, 30 + hash(i) * 200], [40 + i * 110, 33 + hash(i) * 200]], 2.4, rgba(OL, .2)); } });
    ink(P_rr(-36, 20, 928, 228, 12), null, { col: PAL.altin, lw: 6 }); for (const [x, y] of [[-38, 18], [894, 18], [-38, 250], [894, 250]]) ink(P_ell(x, y, 9, 9), PAL.altinHi, { lw: 3 });
    txt('ÇAĞRI & TUĞRUL KARDEŞLER', 428, 62, { font: '900 52px Slab', fill: '#fff3d8', stroke: OL, sw: 10 }); txt('DEVLET KURULUR', 428, 140, { font: '900 92px Slab', fill: '#ffd564', stroke: OL, sw: 14, shadow: 'rgba(0,0,0,.35)', sdy: 6 }); txt("1040'tan beri", 428, 219, { font: '800 60px Round', fill: '#fff3d8', stroke: OL, sw: 10 });
    ctx.restore(); hat(Rr, mak); hat(mak, el1); hat(el1, el2); { const q = [el2[0] + 6, el2[1] + 20], P = [q, [q[0] + 10, q[1] + 70], [q[0] - 6 + Math.sin(t * 5) * 8, q[1] + 130]]; line(P, 10, OL); line(P, 5.4, ip); }
    for (const [p, sg] of [[el1, -1], [el2, 1]]) { ctx.save(); ctx.translate(p[0], p[1]); ctx.rotate(sg * .5); a2_elCiz('yumruk', .84, sg, KISI.tugrul.ten); ctx.restore(); }
    ink(P_ell(mak[0], mak[1], 20, 20), PAL.altin, { lw: 4 }); ink(P_ell(mak[0], mak[1], 7, 7), OL, { lw: 2 });
    for (const [x, sd] of [[500, 1], [760, 2], [1090, 3], [1400, 4]]) a2_toz(x, 592 + (sd % 2) * 6, 118, (u - sd * .012) / .46, { n: 9, seed: sd * 7 });
    parilti(P0[0] + 894, P0[1] + 18, 74, (u - .2) / .42, '#fff6cf'); parilti(P0[0] - 38, P0[1] + 18, 60, (u - .34) / .42, '#fff6cf');
    a2_otlar(c, 1110, t, '#6f6638', 24, 5);
  });
  specks(13, 22, t, 'dust'); finish(t);
}

// ═══ c14 : uc ok, uc isabet ═══
function a2_hedef(x, y, r, t, vur) {      // saman hedef, sola donuk. vur = sarsinti
  ctx.save(); ctx.translate(x, y); for (const [a, b] of [[[-10, -r * .7], [-120, r + 250]], [[60, -r * .7], [170, r + 250]], [[50, -r * .5], [84, r + 214]]]) cel(P_seg(a, b, 30, 34, 8), PAL.ahsap, PAL.ahsapSh, 10, 0);
  ctx.translate(0, 0); ctx.rotate(vur); const e = .66, yol = (dx, k) => P_ell(dx, 0, r * e * k, r * k); cel(yol(44, 1), '#b98d45', '#8f6a30', 0, -20); ink(P_poly([[0, -r], [44, -r], [44, r], [0, r]]), '#a87d3b', { noStroke: true }); line([[0, -r], [44, -r]], LW, OL, false); line([[0, r], [44, r]], LW, OL, false);
  cel(yol(0, 1), '#e2bd70', '#c0964a', 18, -14, { shade: () => { for (let i = 1; i < 9; i++) { ctx.beginPath(); ctx.ellipse(0, 0, r * e * (1 - i * .035), r * (1 - i * .035), 0, 0, TAU); ctx.strokeStyle = rgba(OL, i < 4 ? .22 : 0); ctx.lineWidth = 2.4; ctx.stroke(); } for (let i = 0; i < 30; i++) { const a = i / 30 * TAU; line([[Math.cos(a) * r * e * .88, Math.sin(a) * r * .88], [Math.cos(a + .06) * r * e, Math.sin(a + .06) * r]], 2.4, rgba(OL, .3), false); } } });
  for (const [k, a, b] of [[.80, '#f6ecd8', '#d6c8ac'], [.60, PAL.kizil, PAL.kizilSh], [.40, '#f6ecd8', '#d6c8ac'], [.20, PAL.altin, PAL.altinSh]]) cel(yol(0, k), a, b, 12 * k, -10 * k, { lw: 3.6 }); ctx.restore();
}
function a2_saplanmis(x, y, L, a, col) { ctx.save(); ctx.translate(x, y); ctx.rotate(a); ctx.beginPath(); ctx.rect(-L - 60, -60, L + 62, 120); ctx.clip(); okCiz(-L, 0, L + 46, 0, col || {}); ctx.restore(); ink(P_ell(x + 1, y, 5, 11), '#6b4a20', { lw: 2.4 }); }
function c14(lt, dur, t) {
  const w = i => a2_w(i, lt, t), at_ = [.02, w(42) - .09, w(43) + .01], uc = .13, vr = at_.map(a => a + uc), c = camGlide(lt / dur, { x: 900, y: 556, s: 1.01 }, { x: 1010, y: 556, s: 1.09 });
  const HX = 1318, HY = 556, son = vr[2], bitti = ss(son + .12, son + .36, lt); let k = 1; for (let i = 0; i < 3; i++) { if (lt >= at_[i]) { const nx = at_[i + 1]; k = nx != null ? a2_an(lt, [[at_[i], 0], [at_[i] + .08, 0], [nx - .05, 1, eio], [nx, 1]]) : 0; if (lt < at_[i] + .03) k = 1 - (lt - at_[i]) / .03; } }
  const okVar = lt < at_[0] || (lt > at_[0] + .1 && lt < at_[1]) || (lt > at_[1] + .1 && lt < at_[2]);
  cam(c, () => {
    bozkir(c, t, 'gunduz', { ufuk: 690, gx: 890, gy: 140, seed: 8, cadir: 4, daglar: [[-60, 820, 300, 30], [560, 760, 240, -40], [1180, 980, 350, 60], [1840, 800, 270, -30]] });
    // koyun: hedefin arkasina siner, uc isabetten sonra gevser ve cignemeye doner
    const st = 1 - bitti, irk = vr.reduce((a, v) => a + (lt > v ? Math.exp(-14 * (lt - v)) : 0), 0); golge(1830, 958, 250, .25);
    a2_koyun({ x: lerp(1716, 1762, eback(bitti)) + irk * 16, y: 962, s: .86, t, stres: st, bak: lerp(-1, -.2, bitti), by: lerp(52, 6, eback(bitti)) + irk * 16, bx: lerp(-8, 0, bitti), eg: lerp(.10, -.05, bitti), cene: ss(son + .34, son + .44, lt), uyku: bitti * .38, oh: Math.sin(Math.PI * clamp((lt - son - .1) / .4)) });
    const sars = vr.reduce((a, v) => a + (lt > v ? .045 * Math.exp(-13 * (lt - v)) * Math.sin((lt - v) * 60) : 0), 0); golge(HX + 30, 966, 230, .3); a2_hedef(HX, HY, 268, t, sars);
    const tit = (i) => lt > vr[i] ? .05 * Math.exp(-9 * (lt - vr[i])) * Math.sin((lt - vr[i]) * 75) : 0;
    if (lt > vr[0]) a2_saplanmis(HX - 8, HY - 44, 214, .07 + tit(0));
    if (lt > vr[1] && lt < vr[2]) a2_saplanmis(HX - 4, HY + 10, 220, -.01 + tit(1));
    if (lt >= vr[2]) { const q = eback(clamp((lt - vr[2]) / .16)), bx = HX - 4, by = HY + 10;
      for (const sg of [-1, 1]) { const uz = sg < 0 ? .8 : 1, U = [[bx - 74, by + sg * 3], [bx - 120, by + sg * (8 + 14 * q * uz)], [bx - 168, by + sg * (10 + 44 * q * uz)], [bx - 196, by + sg * (8 + 92 * q * uz)]], V = U.map(p => [p[0] + 3, p[1] + sg * 9]).reverse(); cel(P_poly([[bx - 184 - 18 * q, by + sg * (20 + 78 * q * uz)], [bx - 226 + 12 * q, by + sg * (16 + 112 * q * uz)], [bx - 196 + 24 * q, by + sg * (22 + 132 * q * uz)], [bx - 160 + 4 * q, by + sg * (20 + 74 * q * uz)]]), PAL.turkuaz, PAL.turkuazSh, 4, 0, { lw: 3.2 }); cel(P_smooth([...U, ...V], .5), PAL.ahsapHi, PAL.ahsap, 3, 0, { lw: 3.2 }); }
      cel(P_poly([[bx - 88, by - 6], [bx, by - 5], [bx, by + 5], [bx - 88, by + 6]]), PAL.ahsapHi, PAL.ahsap, 0, -3, { lw: 3.2 }); ink(P_ell(bx + 1, by, 5, 11), '#6b4a20', { lw: 2.4 });
      ctx.save(); ctx.translate(bx - 62, by); ctx.rotate(tit(2) * .8); okCiz(-246, 0, 252, 0); ctx.restore();
      for (let i = 0; i < 6; i++) { const kk = (lt - vr[2]) / .42; if (kk > 1) continue; const a = -2.6 + i * .42, r = 30 + kk * 130; ctx.save(); ctx.translate(bx - 120 + Math.cos(a) * r, by + Math.sin(a) * r + kk * kk * 120); ctx.rotate(i + kk * 9); cel(P_poly([[-10, -3], [12, -4], [9, 4], [-11, 3]]), PAL.ahsapHi, PAL.ahsap, 0, -2, { lw: 2.8 }); ctx.restore(); } }
    patla(HX - 90, HY + 8, 74, (lt - vr[2]) / .24); patla(HX - 10, HY - 42, 58, (lt - vr[0]) / .18, '#fff3cf'); patla(HX - 8, HY + 10, 58, (lt - vr[1]) / .18, '#fff3cf');
    // cocuk
    const kx = 420, ky = 958, s = 1.02, q = .56, sevin = ss(son + .14, son + .4, lt), hx = lerp(204, 190, sevin), hy = lerp(326, 404, sevin), sx = lerp(hx + a2_ip(k) * q - 4, -104, sevin), sy = lerp(334, 446, sevin);
    golge(kx, ky + 2, 170, .3);
    a2_cocuk({ x: kx, y: ky, s, t, yuz: sevin > .4 ? 'kis' : 'kizgin', kask: 'bork', bak: [.95, 0], fx: lerp(.8, .4, sevin), egik: lerp(.05, -.07, sevin), onde: 'sol', don: -.02 * k + .015 * sevin,
      arka: () => { ctx.save(); ctx.translate(-66, 330); ctx.rotate(-.32); for (const d of [-22, 0, 22]) { cel(P_rr(d - 4, -96, 8, 100, 3), PAL.ahsapHi, PAL.ahsap, 3, 0, { lw: 3 }); cel(P_poly([[d, -100], [d + 13, -108], [d + 13, -66], [d, -54], [d - 13, -66], [d - 13, -108]]), PAL.turkuaz, PAL.turkuazSh, 4, 0, { lw: 3 }); } cel(P_rr(-38, -28, 76, 190, 16), PAL.deri, PAL.deriSh, 14, 0); ctx.restore(); },
      sag: { p: [hx, hy], dir: -1, esya: a2_yay(k, q, okVar) }, sol: { p: [sx, sy], dir: 1 } });
    at_.forEach((a, i) => { const f = (lt - a) / uc; if (f <= 0 || f >= 1) return; const x0 = kx + 60, x1 = HX - 236 - (i === 2 ? 74 : 0), xx = lerp(x0, x1, f), yy = lerp(ky - 620 * s + 334 * s, HY + (i ? 10 : -44), f) - Math.sin(Math.PI * f) * 16; if (xx - x0 > 150) hizCizgi(xx - 8, yy + 2, Math.min(300, xx - x0 - 90), 46, 4); okCiz(xx, yy, 244, 0); });
    a2_otlar(c, 1112, t, '#6f6638', 26, 2);
  });
  specks(14, 20, t, 'dust'); finish(t);
}

// ═══ c15 : akilda tut sadagi ═══
function c15(lt, dur, t) {
  const w = i => a2_w(i, lt, t), k = clamp((lt - (w(45) - .17)) / .36), c = camGlide(lt / dur, { x: 950, y: 530, s: 1.05, r: .008 }, { x: 1000, y: 506, s: 1.125, r: -.004 }), v = Math.max(0, lt - w(45) - .02);
  cam(c, () => {
    bulanik(9, () => { cadirIci(c, t, { aciklik: [1500, 280, 330, 560], zemin: 860 }); a2_mangal(1210, 1010, 1.45, t, 1, 3); });
    glow(840, 440, 860, '#ffe0a0', .24, 'source-over'); huzme(1800, -150, 2100, 6, '#fff0c8', .14, t, Math.PI * .60, Math.PI * .36);
    ctx.save(); ctx.translate(-150, 0); cel(P_rr(436, -80, 96, 1300, 10), PAL.ahsap, PAL.ahsapSh, 30, 0, { shade: () => { for (let i = 0; i < 7; i++) line([[458 + hash(i) * 50, -60 + i * 190], [466 + hash(i) * 46, 20 + i * 190], [454 + hash(i) * 50, 110 + i * 190]], 3, rgba(OL, .32)); } }); a2_bordurDik(436, 532, 700); a2_bordurDik(436, 532, 210);
    cel(P_seg([516, 128], [672, 104], 27, 20, 9), PAL.deriHi, PAL.deri, 0, -6); ctx.restore();
    a2_sadakEtiket(520, 595, 1.35, t, 'OKUN HİÇ ŞAŞMAZ', k, .012 + .055 * Math.exp(-5 * v) * Math.sin(v * 16));
    cel(P_ell(526, 102, 20, 20), PAL.altin, PAL.altinSh, 6, -4);
    parilti(1652, 366, 70, (lt - w(46) + .02) / .42);
  });
  specks(15, 34, t, 'dust', { size: 3.2 }); finish(t, { vig: .5 });
}
// kit sadagi + tek ok + buyuk etiket (etiket kitten genis: okun hemen saginda, ipi kisa)
function a2_sadakEtiket(x, y, s, t, ad, k, eg) {
  const E = () => { ctx.translate(x, y); ctx.rotate(eg + Math.sin(t * 1.2) * .012); };
  if (k > 0) { ctx.save(); E(); olcek(s, () => { ctx.translate(0, 60 + lerp(-420, 0, eback(k))); ctx.rotate(-.05); ctx.globalAlpha *= clamp(k * 4); cel(P_rr(-5, -250, 10, 330, 4), PAL.ahsapHi, PAL.ahsap, 3, 0, { lw: 3.2 }); for (const sg of [-1, 1]) cel(P_poly([[sg * 4, -244], [sg * 26, -262], [sg * 26, -196], [sg * 4, -170]]), PAL.turkuaz, PAL.turkuazSh, 5, 0, { lw: 3.2 }); }); ctx.restore(); }
  sadak(x, y, s, t, [], { eg });
  const q = clamp(k * 1.4 - .4); if (q <= 0) return; ctx.save(); E(); olcek(s, () => {
    ctx.font = '900 66px Round'; const w = ctx.measureText(ad).width + 122, h = 122, L = 92, e = lerp(.5, 1, eback(q)), sal = .035 + Math.sin(t * 1.7) * .014;      // sol kenari sabit, oradan buyur
    ctx.save(); ctx.translate(L, -122); ctx.rotate(sal); ctx.scale(e, e);
    cel(P_rr(0, -h / 2, w, h, 16), PAL.paper, PAL.paperSh, 0, -11); ink(P_ell(36, 0, 10, 10), '#7a4a2c', { lw: 3 }); txt(ad, w / 2 + 20, 3, { font: '900 66px Round', fill: OL }); ctx.restore(); line([[-6, -92], [50, -70], [L + 36 * e, -121]], 5, '#7a4a2c');      // ip etiketin deliginden gecer
  }); ctx.restore();
}
function a2_bordurDik(x0, x1, y) { ctx.save(); ctx.beginPath(); ctx.rect(x0, y, x1 - x0, 56); ctx.clip(); bordur(x0 - 30, x1 + 30, y, 56, { col: PAL.kizilSh }); ctx.restore(); line([[x0, y], [x1, y]], LW, OL, false); line([[x0, y + 56], [x1, y + 56]], LW, OL, false); }

// ═══ c16 : hasta baba, gece cadiri ═══
function c16(lt, dur, t) {
  const w = i => a2_w(i, lt, t), c = camGlide(lt / dur, { x: 985, y: 556, s: 1.03 }, { x: 905, y: 590, s: 1.16 }), hs = ss(w(50) - .1, w(50) + .5, lt), sik = ss(w(49) - .05, w(49) + .3, lt);
  cam(c, () => {
    cadirIci(c, t, { isik: 'gece', saat: 'gece', zemin: 740, aciklik: [1500, 250, 270, 490], hali: [1130, 1500] });
    para(c, .75, () => { yurt(1635, 603, .17, t, 2, { saat: 'gece' });      // aciklikta gece oba + duvarda asili kalkan, yay, bork
      ctx.save(); ctx.translate(1010, 236); ctx.rotate(-.5); smooth([[-150, 40], [-112, -14], [-40, 6], [0, -8], [40, 6], [112, -14], [150, 40]], false); ctx.strokeStyle = OL; ctx.lineWidth = 22; ctx.lineCap = 'round'; ctx.stroke(); smooth([[-150, 40], [-112, -14], [-40, 6], [0, -8], [40, 6], [112, -14], [150, 40]], false); ctx.strokeStyle = PAL.ahsap; ctx.lineWidth = 13; ctx.stroke(); line([[-150, 40], [150, 40]], 3, '#d8c9a8', false); ctx.restore();
      cel(P_ell(1010, 250, 84, 84), '#7c2822', '#591a16', 22, -10); ink(P_ell(1010, 250, 60, 60), null, { col: PAL.altinSh, lw: 6 }); cel(P_ell(1010, 250, 22, 22), PAL.altin, PAL.altinSh, 8, -4);
      line([[1300, 262], [1300, 300]], 12, OL, false); ctx.save(); ctx.translate(1300, 318); ctx.rotate(Math.sin(t * 1.3) * .03); olcek(.92, () => kKask('bork', KISI.cagri, t, 0, {})); ctx.restore(); });
    // asili kandil: isigin kaynagi
    { const e = Math.sin(t * 1.25) * .045, kd = [745, -60]; glow(745, 236, 620, '#ffb050', .30); ctx.save(); ctx.translate(kd[0], kd[1]); ctx.rotate(e); line([[0, -60], [0, 190]], 5, '#2e1f18', false); for (const sg of [-1, 1]) line([[0, 190], [sg * 44, 262]], 4, '#2e1f18', false); flame(0, 258, 64, t, 4); cel(P_smooth([[-52, 256], [52, 256], [30, 300], [0, 314], [-30, 300]], .4), PAL.altin, PAL.altinSh, 14, -4); ink(P_ell(0, 322, 8, 8), PAL.turkuaz, { lw: 3 }); ctx.restore(); }
    a2_mangal(1700, 1010, 1.02, t, 1, 5); glow(1700, 760, 900, '#ff9a3c', .16);
    // sedir
    golge(860, 930, 620, .4); cel(P_rr(214, 470, 44, 470, 14), PAL.ahsap, PAL.ahsapSh, 14, 0); cel(P_ell(236, 462, 34, 34), PAL.altin, PAL.altinSh, 10, 0); cel(P_rr(230, 730, 1180, 190, 12), PAL.ahsap, PAL.ahsapSh, 40, 0); ctx.save(); ctx.beginPath(); ctx.rect(232, 812, 1176, 60); ctx.clip(); bordur(200, 1440, 812, 58, { col: PAL.kizilSh }); ctx.restore();
    cel(P_smooth([[250, 706], [1400, 700], [1410, 760], [240, 764]], .2), PAL.keten, PAL.ketenSh, 0, -14);
    cel(P_smooth([[250, 520], [440, 470], [560, 520], [590, 640], [540, 730], [300, 740], [236, 650]], .5), PAL.turkuaz, PAL.turkuazSh, 26, -14); cel(P_smooth([[330, 590], [500, 530], [650, 570], [690, 680], [620, 742], [400, 746], [310, 690]], .5), PAL.keten, PAL.ketenSh, 26, -14);
    const nf = Math.sin(t * 2.1) * 5, o = { kim: 'cagri', x: 905, y: 742, s: 1.02, otur: 'bagdas', don: -.98 }, eg = lerp(.26, .13, hs) + Math.sin(t * 1.7) * .012, El = [928, 652 + hs * 12 + nf * .4], kolR = { ...a2_el(o, 1, El[0], El[1]), el: 'yumruk' };
    ctx.save(); ctx.beginPath(); ctx.rect(-200, -300, 2300, 1100); ctx.clip(); kisi({ ...o, t, kask: false, giy: 'beyaz', kas: lerp(-.45, -.8, hs), agiz: hs > .5 ? 'uzgun' : 'gulus', bak: [.8, -.2], fx: .5, kirp: lerp(.34, .86, hs), egik: eg, kolSol: { ab: 0, bend: -1.5 }, kolSag: kolR,
      on: () => { ctx.save(); ctx.translate(0, 206); ctx.rotate(eg); ctx.scale(1.12, 1.12); ctx.translate(0, -206); const ky = hs * 5; cel(P_smooth([[-70, 22 + ky], [-30, 2 + ky], [30, 0 + ky], [72, 20 + ky], [82, 58 + ky], [66, 74 + ky], [30, 56 + ky], [-30, 58 + ky], [-68, 76 + ky], [-82, 58 + ky]], .4), '#f7f3ea', '#c9d3d6', 14, 0); for (const q of [-34, 4, 40]) line([[q, 10 + ky], [q + 5, 52 + ky]], 3, rgba(OL, .35)); const dm = (t * .9) % 1; ink(P_smooth([[-74, 84 + dm * 40], [-68, 98 + dm * 40], [-74, 104 + dm * 40], [-80, 98 + dm * 40]], .5), '#a9dcf0', { lw: 2.6 }); ctx.restore(); } }); ctx.restore();
    // yorgan: kurk kenarli
    cel(P_smooth([[640, 664], [700, 560 - nf], [820, 520 - nf], [980, 560 - nf * .6], [1150, 600], [1330, 600], [1410, 660], [1424, 800], [1390, 868], [1100, 856], [800, 868], [620, 850], [596, 760]], .5), PAL.kizil, PAL.kizilSh, 40, -26, { shade: () => { for (const [a, b, d] of [[820, 560, 700], [1010, 590, 860], [1200, 620, 1080]]) line([[a, b], [a - 40, b + 130], [d, 860]], 4, rgba(OL, .3)); bordur(560, 1460, 786, 50, { col: PAL.lacivertSh }); } });
    { const U = [], Dd = [], A = [[606, 742], [626, 650], [690, 556 - nf], [800, 506 - nf], [900, 506 - nf]]; A.forEach((p, i) => { const q = A[Math.min(A.length - 1, i + 1)], r0 = A[Math.max(0, i - 1)], d = Math.hypot(q[0] - r0[0], q[1] - r0[1]), n = [-(q[1] - r0[1]) / d, (q[0] - r0[0]) / d]; U.push([p[0] - n[0] * 30, p[1] - n[1] * 30]); Dd.unshift([p[0] + n[0] * 34, p[1] + n[1] * 34]); }); cel(P_smooth([...U, [932, 536 - nf], ...Dd], .5), PAL.kurk, PAL.kurkSh, 14, -12, { shade: () => { for (let i = 0; i < 20; i++) { const k = i / 19 * 3.99, a = A[Math.floor(k)], b = A[Math.floor(k) + 1], p = kAt(a, b, k % 1); line([[p[0] - 16, p[1] - 14], [p[0] + 10, p[1] + 14]], 3, PAL.kurkHi, false); } } }); }
    a2_kolTek({ ...o, giy: 'beyaz' }, 1, kolR, t);      // babanin kolu yorganin ustunde
    // kase + tabure (on sol)
    ctx.save(); ctx.translate(330, 1012); golge(0, 0, 150, .35); for (const sg of [-1, 1]) cel(P_seg([sg * 70, -84], [sg * 92, 0], 26, 22, 6), PAL.ahsap, PAL.ahsapSh, 8, 0); cel(P_rr(-118, -108, 236, 30, 10), PAL.ahsapHi, PAL.ahsap, 0, 8); line([[18, -168], [66, -226]], 11, OL, false); line([[18, -168], [66, -226]], 5, PAL.ahsapHi, false); cel(P_smooth([[-78, -168], [78, -168], [50, -110], [-50, -110]], .3), PAL.turkuaz, PAL.turkuazSh, 24, 0); ink(P_ell(0, -168, 78, 18), '#c98a3a'); ctx.restore(); a2_buhar(330, 838, 1.1, t);
    // cocuk: iki eliyle babasinin elini tutar
    const kx = 1158, ky = 1034, s = .98, cy = p => [(p[0] - kx) / s, (p[1] - ky) / s + 620], ek = [El[0] + 40, El[1] + 18], ek2 = [lerp(1090, El[0] + 58, sik), lerp(840, El[1] - 20, sik)];
    golge(kx, 1026, 170, .4);
    a2_cocuk({ x: kx, y: ky, s, t, yuz: 'uzgun', bak: [-.95, lerp(-.3, .2, hs)], fx: -.75, egik: lerp(-.05, -.14, hs), don: -.03 - .04 * hs, sol: { p: cy(ek), dir: 1 }, sag: { p: cy(ek2), dir: 1 }, onde: 'sol' });
    ctx.save(); ctx.translate(ek[0] - 20, ek[1] + 4); ctx.rotate(-.25); for (let i = 0; i < 3; i++) cel(P_ell(-4 + i * 2, -14 + i * 13, 16, 8, 0), a2_SK[0], a2_SK[1], 3, 0, { lw: 3.2 }); ctx.restore();
  });
  specks(16, 14, t, 'ember', { box: [1100, 100, 900, 900] }); finish(t, { vig: .55 });
}
// mangal: guc 0…1 alev (0 = sonmus, duman)
function a2_mangal(x, y, s, t, guc = 1, seed = 1) { ctx.save(); ctx.translate(x, y); olcek(s, () => { golge(0, 0, 90, .4); for (const sg of [-1, 0, 1]) line([[sg * 20, -90], [sg * 62, 0]], 12, '#2e211b', false); if (guc > .04) flame(0, -118, 170 * guc, t, seed); if (guc < .5) for (let i = 0; i < 5; i++) { const k = (t * .55 + i / 5) % 1; ctx.fillStyle = `rgba(205,195,185,${.26 * (1 - k) * (1 - guc * 2)})`; ctx.beginPath(); ctx.arc(Math.sin(k * 6 + seed) * 26 * k, -140 - k * 250, 10 + k * 30, 0, TAU); ctx.fill(); } cel(P_smooth([[-86, -128], [86, -128], [58, -76], [-58, -76]], .3), PAL.altin, PAL.altinSh, 14, 0); for (let i = 0; i < 5; i++) { ctx.fillStyle = rgba('#ff7a2c', .35 + .4 * guc); ctx.beginPath(); ctx.ellipse(-46 + i * 23, -130, 13, 6, 0, 0, TAU); ctx.fill(); } }); ctx.restore(); glow(x, y - 150 * s, 360 * s, PAL.fire2, (.28 + .04 * Math.sin(t * 7 + seed)) * guc); }

// ═══ c17 : migfer kafaya iner ═══
function c17(lt, dur, t) {
  const w = i => a2_w(i, lt, t), dus = w(53) + .02, c = camGlide(lt / dur, { x: 938, y: 540, s: 1.0 }, { x: 968, y: 546, s: 1.07 });
  const kY = a2_an(lt, [[dus - .15, -168], [dus, 66, a2_ei2], [dus + .07, 50], [dus + .15, 60], [dus + .38, 58], [dus + .62, -4, eback]]), it = ss(dus + .28, dus + .42, lt), bakis = ss(dus + .34, dus + .56, lt), birak = lt > dus - .15;
  cam(c, () => {
    bozkir(c, t, 'safak', { ufuk: 640, gx: 1500, gy: 210, seed: 4, daglar: [[60, 820, 260, 40], [760, 900, 330, 20], [1520, 960, 300, -50]] });
    para(c, .6, () => { ordu(-140, 2060, 742, 150, t, { col: '#6d5866', sancak: PAL.kizil, seed: 5, sancakAra: 7 }); }); para(c, .78, () => ordu(-160, 2080, 800, 210, t, { col: '#4d3a46', seed: 9, mizrak: .5 }));
    for (const [x, i] of [[120, 1], [395, 2], [1535, 3], [1800, 4]]) { golge(x, 902, 100, .25); kisi({ kim: 'asker', x, y: 900, s: .7, t, faz: i, renk: i % 2 ? ['#7d5a3c', '#5b3f28'] : ['#6a4a5a', '#4c3340'], kas: .3 - bakis * .7, bak: [x < 960 ? .9 : -.9, .4], fx: x < 960 ? .5 : -.5, kolSag: { ...kolHedef(1, 206, 486), el: 'yumruk' }, kolSol: i % 2 ? { ...kolHedef(-1, -106, 474) } : { ...kolHedef(-1, -40, 470), el: 'yumruk' }, arka: () => { mizrak(206, 1000, 1130); } }); }
    const kx = 960, ky = 1004, s = .92, ucY = ky + (-620 + 34 - 118 * 1.72 + kY) * s;                               // migferin tepesi (dunya)
    // iki yakin asker
    const sl = { kim: 'asker', x: 620, y: 968, s: .9 }, sr = { kim: 'asker', x: 1322, y: 968, s: .9 }; golge(620, 966, 150, .3); golge(1322, 966, 150, .3);
    const eld = eio((lt - dus - .02) / .46), kA = a2_el(sl, 1, 944, (birak ? ky + (-620 + 34 - 203 - 168) * s : ucY) + 16), kB = a2_el(sl, 1, 690, 268), kAB = { ab: lerp(kA.ab, kB.ab, eld), bend: lerp(kA.bend, kB.bend, eld) };
    kisi({ ...sl, t, faz: 3, kas: lerp(.2, -.7, bakis), agiz: 'duz', bak: [lerp(.8, 1, bakis), lerp(.7, -.05, bakis)], fx: .62, egik: lerp(.09, .02, bakis), kolSol: kolHedef(-1, -104, 474), kolSag: { ...kAB, el: birak ? 'avuc' : 'yok' }, ter: bakis > .8 });
    kisi({ ...sr, t, faz: 6, renk: ['#5d6b4a', '#434e35'], kas: lerp(.2, -.8, bakis), agiz: bakis > .6 ? 'uzgun' : 'duz', bak: [lerp(-.7, -1, bakis), lerp(.7, -.05, bakis)], fx: -.62, egik: lerp(-.08, .03, bakis), ter: bakis > .7, kolSag: a2_el(sr, 1, 1498, 560, { el: 'yok' }), kolSol: a2_el(sr, -1, lerp(1200, 1236, bakis), lerp(690, 520, bakis), { el: 'avuc' }) });
    mizrak(1500, 990, 860); ctx.save(); ctx.translate(1498, 560); ctx.rotate(.5); a2_elCiz('yumruk', .9, 1, KISI.asker.ten); ctx.restore();
    // cocuk
    golge(kx, ky, 170, .34); const sic = ss(dus - .02, dus + .06, lt), kip = Math.sin(t * 9) * 4 * (1 - sic), sak = lt > dus ? Math.exp(-9 * (lt - dus)) * Math.sin((lt - dus) * 42) : 0;
    a2_cocuk({ x: kx, y: ky + Math.max(0, sak) * 9, s, t, giy: 'zirh', pelerin: true, kask: 'migfer', kaskY: kY, yuz: lt < dus - .02 ? 'duz' : 'saskin', bak: [lerp(0, .1, it), lt < dus ? -1 : lerp(.4, -.5, it)], egik: sak * .05 + .05 * it, don: sak * .012,
      sol: { p: [lerp(lerp(-22, -136, sic), -124, it) + kip, lerp(lerp(430, 404, sic), 440, it)], dir: 1 }, sag: { p: [lerp(lerp(24, 138, sic), 182, it) + kip, lerp(lerp(438, 400, sic), lerp(178, 112, ss(dus + .4, dus + .62, lt)), it)], dir: lerp(1, -1, it), L: lerp(1, 1.8, it) } });
    if (!birak) { ctx.save(); ctx.translate(944, ucY + 14); ctx.rotate(-1.0); a2_elCiz('yumruk', .9, 1, KISI.asker.ten); ctx.restore(); }
    patla(kx + 150, ky - 560 * s, 66, (lt - dus) / .24); patla(kx - 168, ky - 520 * s, 48, (lt - dus - .02) / .24); a2_toz(kx, ky + 6, 190, (lt - dus) / .55, { n: 8, col: '#e2cfa4', sh: '#c2a873' });
    a2_otlar(c, 1112, t, '#5d4a30', 24, 7);
  });
  specks(17, 22, t, 'dust'); finish(t);
}

// ═══ c18 : savas fili ═══
// (x,y) ayak tabani, s 1: sirt 870, tepe ~1180. Sola bakar (sx −1: saga). kos 0…1 kosu, faz adim, fren 0…1, sok 0…1, eg govde egimi, hort: 4 nokta, bin: { don, kol }
const a2_HORT = { hucum: [[-536, -676], [-730, -520], [-900, -640], [-846, -900]], sok: [[-536, -684], [-690, -700], [-800, -742], [-900, -806]], kac: [[-536, -680], [-700, -600], [-800, -700], [-930, -700]] };
function a2_fil(o) {
  const t = o.t, f = o.faz || 0, kos = o.kos ?? 1, fren = o.fren || 0, sok = o.sok || 0, eg = o.eg || 0, G = ['#a19aac', '#756d82'], GD = ['#7a7287', '#5a5366'], YE = ['#2f8058', '#1d553b'], hop = -kos * Math.abs(Math.sin(f)) * 24, piv = [180, -330];
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(o.sx ?? 1, 1); olcek(o.s, () => {
    const R = p => { const q = rot2(p, piv, eg); return [q[0], q[1] + hop]; };
    const bac = (x, ph, on, ar) => { const C = ar ? GD : G, H = R([x, -420]), ay = [x + Math.cos(f + ph) * 138 * kos, -Math.max(0, Math.sin(f + ph)) * 120 * kos], fr = [x - (on ? 205 : 118) + (ar ? 60 : 0), 0], F = [lerp(ay[0], fr[0], fren), lerp(ay[1], fr[1], fren)], A = [F[0] + 6, F[1] - 48], K = a2_ik(H, A, 196, 190, 1);
      const ust = P_limb(H, K, 104, 74), alt = P_limb(K, kAt(K, A, .84), 74, 65), kalk = clamp(-F[1] / 120); for (const q of [ust, alt]) { q(); ctx.strokeStyle = OL; ctx.lineWidth = LW * 2 * LWK; ctx.stroke(); } cel(alt, C[0], C[1], 26, -4, { noStroke: true }); cel(ust, C[0], C[1], 30, -4, { noStroke: true });
      for (const q of [.86, 1.06]) line([[K[0] - 52, K[1] + (q - 1) * 120], [K[0] - 12, K[1] + 12 + (q - 1) * 120], [K[0] + 26, K[1] + 4 + (q - 1) * 120]], 3, rgba(OL, .35));
      ctx.save(); ctx.translate(A[0], A[1]); ctx.rotate(kalk * .5); cel(P_smooth([[-66, -26], [66, -26], [80, 20], [76, 46], [30, 48], [-30, 48], [-84, 46], [-84, 14]], .3), C[0], C[1], 22, -3); for (const q of [-66, -34, 0]) cel(P_smooth([[q - 16, 48], [q - 13, 24], [q, 17], [q + 13, 24], [q + 16, 48]], .4), '#f1e4c8', '#cdbb95', 5, 0, { lw: 3.2 }); ctx.restore();
      const z = kAt(K, A, .74), zz = kAt(K, A, .92); cel(P_seg(z, zz, 146, 142, 8), PAL.altin, PAL.altinSh, 18, 0, { lw: 3.4 }); };
    // kuyruk
    { const A = R([396, -640]), ku = Math.sin(t * 9) * 26 * (1 - sok) + sok * 70, P = bez(A, [A[0] + 50, A[1] + 30 - sok * 60], [A[0] + 66 + sok * 60, A[1] + 150 - ku * 2], [A[0] + 40 + ku, A[1] + 250 - sok * 190], 12); taper(P, 34, OL, [.01, .3]); taper(P, 24, G[1], [.01, .3]); const e = P[12], e0 = P[10], an = Math.atan2(e[1] - e0[1], e[0] - e0[0]); ctx.save(); ctx.translate(e[0], e[1]); ctx.rotate(an - Math.PI / 2); cel(P_smooth([[-9, -14], [9, -14], [24, 34], [6, 66], [0, 48], [-10, 68], [-22, 34]], .4), '#3a3340', '#241f2a', 6, 0); ctx.restore(); }
    bac(290, 2.2, false, true); bac(-190, .5, true, true); bac(230, 5.2, false, false); bac(-250, 3.6, true, false);
    ctx.save(); ctx.translate(0, hop); ctx.translate(piv[0], piv[1]); ctx.rotate(eg); ctx.translate(-piv[0], -piv[1]);
    // govde
    const gv = P_smooth([[-330, -800], [-180, -856], [20, -878], [220, -850], [360, -760], [420, -600], [404, -440], [320, -340], [140, -306], [-70, -300], [-250, -330], [-372, -440], [-400, -620]], .5); cel(gv, G[0], G[1], 46, -46, { shade: () => { for (const [a, b, d] of [[[330, -420], [360, -500], [350, -590]], [[-300, -400], [-330, -470], [-326, -540]], [[60, -330], [0, -340], [-60, -334]]]) line([a, b, d], 4, rgba(OL, .3)); } });
    // ortu
    const or = P_smooth([[-262, -842], [-120, -872], [60, -882], [240, -846], [338, -740], [366, -560], [352, -424], [180, -404], [0, -398], [-170, -404], [-286, -430], [-306, -600]], .4); cel(or, YE[0], YE[1], 34, -30, { shade: () => {
      ctx.save(); ctx.translate(30, -640); for (const [r, col] of [[118, PAL.altin], [102, YE[1]], [88, '#c7463a'], [54, PAL.altinHi]]) { ctx.fillStyle = col; poly(a2_yildiz(0, 0, r, .8, t * 0)); ctx.fill(); } ctx.fillStyle = YE[1]; poly(a2_yildiz(0, 0, 30, .6)); ctx.fill(); ctx.restore();
      for (const [x, y] of [[-190, -740], [-200, -560], [250, -740], [266, -570]]) { ctx.fillStyle = PAL.altin; poly(a2_yildiz(x, y, 26, .5)); ctx.fill(); } bordur(-340, 400, -494, 62, { col: '#8e2a24', mot: PAL.altinHi, ic: YE[0] }); } });
    for (let i = 0; i <= 12; i++) { const k = i / 12, x = lerp(-280, 350, k), y = -428 + Math.sin(k * Math.PI) * 28, e = Math.sin(t * 8 + i * .7) * 7 * kos; cel(P_smooth([[x - 9, y - 6], [x + 9, y - 6], [x + 14 + e, y + 40], [x + e, y + 48], [x - 14 + e, y + 40]], .3), PAL.altin, PAL.altinSh, 6, 0, { lw: 3 }); }
    // taht-i revan: kolonlar, biniciler, sandik
    ctx.save(); gv(); ctx.clip(); for (const x of [-150, 196]) { const K = [[x, -900], [x + (x < 0 ? -22 : 28), -620], [x * .86, -270]]; line(K, 24, OL); line(K, 15, PAL.deriHi); } ctx.restore(); ctx.save(); ctx.beginPath(); ctx.rect(-500, -420, 1000, 300); ctx.clip(); gv(); ctx.strokeStyle = OL; ctx.lineWidth = LW * LWK; ctx.stroke(); ctx.restore();
    cel(P_rr(222, -1330, 14, 470, 5), PAL.ahsap, PAL.ahsapSh, 4, 0); sancak(234, -1322, 190, t * 1.4, { col: YE[0], sh: YE[1], desen: false }); ink(P_ell(229, -1336, 13, 13), PAL.altin, { lw: 3.4 });
    const B = o.bin || {}, bd = B.don || 0; for (const [x, i] of [[128, 1], [-72, 0]]) { const r = i ? ['#7a3f6a', '#572a4c'] : ['#c08a35', '#936420'], q = { kim: 'asker', x, y: -900 + (B.zip || 0) * (i ? -1.3 : -1), s: .5, otur: 'at', don: bd * (i ? .8 : 1) }; kisi({ ...q, t, faz: i * 2, giy: 'kaftan', renk: r, kask: !i && B.basiAcik ? false : 'sarik', kas: lerp(1, -1, sok), saskin: sok > .5, agiz: 'acik', ac: lerp(.7, 1, sok), bak: [-.9, .5], fx: -.7, egik: -bd * .4 + (i ? .05 : -.04),
      kolSol: i ? { ...kolHedef(-1, lerp(-170, -74, sok), lerp(330, 34, sok), { ters: sok > .3 }), el: 'avuc' } : { ab: lerp(1.75, 2.5, sok), bend: lerp(.2, .25, sok) + Math.sin(t * 19) * .12 * sok, el: sok > .5 ? 'avuc' : 'yumruk', esya: sok > .5 ? undefined : mizrakEl(700) }, kolSag: i ? { ...kolHedef(1, lerp(170, 78, sok), lerp(350, 30, sok), { ters: sok > .3 }), el: 'avuc' } : { ab: lerp(.8, 2.72, sok), bend: lerp(.7, .22, sok) + Math.cos(t * 17) * .1 * sok, el: 'avuc' } }); }
    cel(P_rr(-196, -1000, 420, 132, 10), PAL.ahsap, PAL.ahsapSh, 40, 0, { shade: () => { for (let x = -190; x < 230; x += 46) line([[x, -1000], [x, -860]], 3, rgba(OL, .35), false); } }); cel(P_rr(-212, -1018, 452, 30, 10), PAL.altin, PAL.altinSh, 20, 6); cel(P_rr(-212, -884, 452, 26, 8), PAL.ahsapHi, PAL.ahsap, 0, 8);
    for (const x of [-104, 14, 132]) { cel(P_ell(x, -938, 47, 47), '#8e2a24', '#651a16', 13, -6); ink(P_ell(x, -938, 32, 32), null, { col: PAL.altin, lw: 6 }); cel(P_ell(x, -938, 13, 13), PAL.altinHi, PAL.altinSh, 5, -3, { lw: 3 }); }
    // bas
    ctx.save(); ctx.translate(-320, -690); ctx.rotate(o.bas || 0); ctx.translate(320, 690);
    const H4 = o.hort || a2_HORT.hucum, om = bez(...H4, 16), n = om.length, L = [], Rr = [], dal = i => Math.sin(t * 9 - i * .5) * i * .9 * (1 + sok); for (let i = 0; i < n; i++) om[i] = [om[i][0], om[i][1] + dal(i)];
    for (let i = 0; i < n; i++) { const a = om[Math.max(0, i - 1)], b = om[Math.min(n - 1, i + 1)], d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, k = i / (n - 1), r = lerp(74, 27, Math.pow(k, .8)) + (k > .93 ? 6 : 0); L.push([om[i][0] - (b[1] - a[1]) / d * r, om[i][1] + (b[0] - a[0]) / d * r]); Rr.push([om[i][0] + (b[1] - a[1]) / d * r, om[i][1] - (b[0] - a[0]) / d * r]); }
    const hr = P_smooth([...L, [om[n - 1][0] * 2 - om[n - 2][0], om[n - 1][1] * 2 - om[n - 2][1]], ...Rr.slice().reverse()], .5);
    const dis = (dx, dy, C) => { cel(P_smooth([[-548 + dx, -612 + dy], [-506 + dx, -566 + dy], [-570 + dx, -520 + dy], [-680 + dx, -520 + dy], [-782 + dx, -600 + dy], [-800 + dx, -640 + dy], [-700 + dx, -580 + dy], [-610 + dx, -586 + dy]], .5), C[0], C[1], 8, -14); cel(P_seg([-640 + dx, -600 + dy], [-660 + dx, -508 + dy], 26, 26, 6), PAL.altin, PAL.altinSh, 6, 0, { lw: 3.4 }); };
    dis(-26, -34, ['#dccfae', '#b5a47c']);
    const kf = P_smooth([[-280, -850], [-352, -936], [-440, -950], [-520, -910], [-576, -826], [-612, -730], [-606, -640], [-560, -578], [-490, -548], [-420, -520], [-330, -548], [-270, -640], [-250, -760]], .5); for (const q of [hr, kf]) { q(); ctx.strokeStyle = OL; ctx.lineWidth = LW * 2 * LWK; ctx.lineJoin = 'round'; ctx.stroke(); }
    cel(hr, G[0], G[1], 12, -22, { noStroke: true, shade: () => { for (let i = 2; i < n - 1; i++) line([kAt(L[i], Rr[i], .04), [om[i][0] + (om[i][0] - om[i - 1][0]) * .22, om[i][1] + (om[i][1] - om[i - 1][1]) * .22], kAt(L[i], Rr[i], .72)], 3, rgba(OL, .36)); } }); cel(kf, G[0], G[1], 26, -30, { noStroke: true });
    // agiz + yakin dis
    const ag = lerp(.35, 1, sok); ink(P_smooth([[-536, -574], [-470, -566], [-416, -582], [-420, -546 + ag * 26], [-478, -528 + ag * 42], [-528, -546 + ag * 20]], .5), '#5c2430', { lw: 4, shade: () => { ctx.fillStyle = '#d27a7a'; ctx.beginPath(); ctx.ellipse(-474, -520 + ag * 34, 40, 20, 0, 0, TAU); ctx.fill(); } }); dis(0, 0, ['#f5ead0', '#cfbf98']);
    // alinlik
    cel(P_smooth([[-368, -944], [-446, -956], [-520, -914], [-560, -850], [-556, -774], [-510, -706], [-470, -770], [-420, -850]], .35), YE[0], YE[1], 14, -12); ink(P_poly(a2_yildiz(-494, -850, 38, .74)), PAL.altin, { lw: 3.6 }); ink(P_ell(-494, -850, 14, 14), '#c7463a', { lw: 3 }); for (const [x, y] of [[-556, -782], [-510, -700], [-464, -772]]) { ink(P_ell(x, y + 6, 11, 11), PAL.altin, { lw: 3 }); line([[x, y + 16], [x + Math.sin(t * 8 + x) * 6, y + 42]], 7, '#c7463a', false); }
    // goz
    const er = lerp(25, 44, sok), ex = -440, ey = -716; ink(P_ell(ex, ey, er * 1.06, er), '#fffaf0', { lw: 4.4 }); ctx.fillStyle = '#1a100c'; ctx.beginPath(); ctx.arc(ex - 8 - sok * 9, ey + 3 + sok * 12, lerp(12, 9, sok), 0, TAU); ctx.fill(); ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(ex - 4 - sok * 9, ey - 2 + sok * 10, 4, 0, TAU); ctx.fill();
    if (sok < .5) { ctx.save(); P_ell(ex, ey, er * 1.1, er + 2)(); ctx.clip(); ctx.fillStyle = G[1]; poly([[ex - 40, ey - 34], [ex + 40, ey - 40], [ex + 40, ey - 18], [ex - 40, ey + 2]]); ctx.fill(); ctx.restore(); }
    const by = lerp(-26, -70, sok); taper([[ex - 48, ey + by + lerp(20, -2, sok)], [ex - 4, ey + by - 10], [ex + 42, ey + by + lerp(-12, 14, sok)]], 19, '#3a3340', [.2, .3]);
    // kulak
    ctx.save(); const kl = Math.sin(t * 8.5) * .1 * kos + sok * .13; ctx.translate(-336, -800); ctx.rotate(-sok * .24 + kl * .35); ctx.scale(1 + kl + sok * .1, 1 + sok * .06); ctx.translate(336, 800);
    cel(P_smooth([[-362, -842], [-290, -900], [-178, -884], [-104, -790], [-108, -668], [-160, -556], [-226, -498], [-262, -540], [-300, -606], [-342, -680]], .5), G[0], G[1], 24, -20, { shade: () => { ctx.fillStyle = 'rgba(206,132,140,.42)'; smooth([[-318, -826], [-236, -846], [-160, -778], [-158, -676], [-206, -576], [-262, -620], [-306, -706]], true, .5); ctx.fill(); line([[-300, -800], [-230, -760], [-170, -690]], 3, rgba(OL, .3)); line([[-306, -760], [-250, -700], [-214, -610]], 3, rgba(OL, .3)); } }); ink(P_ell(-250, -532, 17, 17), PAL.altin, { lw: 3.6 }); ctx.restore();
    ctx.restore(); ctx.restore();
  }); ctx.restore();
}
function c18(lt, dur, t) {
  const w = i => a2_w(i, lt, t), c = camGlide(lt / dur, { x: 1010, y: 556, s: 1.0 }, { x: 960, y: 566, s: 1.075 });
  const D = .70, K = w(58) - .16;      // D: cocugu gorur, K: kacmaya doner
  const x = a2_an(lt, [[-.1, 1760], [D - .22, 1352, a2_lin], [D + .1, 1244, eo], [K, 1260], [K + .2, 1306, a2_ei2], [dur + .05, 2080, a2_lin]]), don = eio((lt - K) / .2), sx0 = Math.cos(Math.PI * don), sx = Math.abs(sx0) < .5 ? (sx0 < 0 ? -.5 : .5) : sx0;
  const kos = lt < D ? 1 - ss(D - .24, D - .08, lt) : ss(K + .1, K + .26, lt), fren = ss(D - .24, D - .06, lt) * (1 - ss(K, K + .12, lt)), sok = ss(D - .04, D + .1, lt), kac = ss(K + .1, K + .3, lt), eg = a2_an(lt, [[D - .24, 0], [D - .02, .12, eo], [D + .2, .05], [K, .07], [K + .16, -.03], [K + .4, .03]]);
  const hort = kac > 0 ? a2_P(a2_HORT.sok, a2_HORT.kac, kac) : a2_P(a2_HORT.hucum, a2_HORT.sok, eback(sok)), bd = a2_an(lt, [[D - .2, .02], [D, -.42, eo], [D + .24, -.12], [K, -.1], [K + .2, .34], [K + .5, .22]]);
  cam(c, () => {
    bozkir(c, t, 'gunduz', { ufuk: 676, gx: 830, gy: 130, seed: 6, daglar: [[60, 860, 280, 40], [900, 800, 220, -30], [1640, 980, 300, 30]] });
    para(c, .62, () => ordu(1130 + kac * (lt - K) * 420, 2200 + kac * (lt - K) * 420, 740, 124, t * (1 + kac * 2), { col: '#5a6a58', sancak: '#2f8058', seed: 12, sancakAra: 6 })); para(c, .5, () => glow(1500, 700, 700, '#ecd09a', .5, 'source-over'));
    // arkadan kalkan toz
    for (let i = 0; i < 5; i++) { const b = i * .13 - .1; a2_toz(x + 330 + i * 24, 978, 190, (lt - b) / .6 * (lt < D ? 1 : 0), { seed: i * 3, n: 6, yon: .5 }); }
    golge(x, 984, 430 * Math.max(.4, Math.abs(sx)), .34);
    a2_fil({ x, y: 984 - Math.sin(Math.PI * don) * 70, s: .73, t, sx, faz: lt * 13.5 + .6, kos, fren, sok, eg, bas: a2_an(lt, [[0, .05], [D - .1, .08], [D + .08, -.16, eo], [K, -.1], [K + .3, .02]]) + Math.sin(lt * 13.5) * .03 * kos, hort, bin: { basiAcik: lt > K + .16, don: bd, zip: Math.max(0, Math.sin(Math.PI * clamp((lt - D + .1) / .3))) * 26 + kac * Math.abs(Math.sin(lt * 13)) * 24 } });
    // fren tozu + kacis tozu
    for (const [dx, d, r] of [[-330, 0, 210], [-120, .05, 170], [180, .03, 200]]) a2_toz(1248 + dx, 992, r, (lt - (D - .16) - d) / .72, { seed: dx, n: 8, yon: -.5 });
    for (const [dx, r, sd] of [[-190, 230, 61], [30, 260, 64], [230, 220, 67]]) a2_toz(1268 + dx, 994, r, (lt - K + .03) / .46, { seed: sd, n: 8, yon: dx < 0 ? -.4 : .4 });      // donus tozu
    for (let i = 0; i < 6; i++) { const b = K + .14 + i * .1; if (lt > b) a2_toz(a2_an(b, [[K, 1260], [K + .2, 1306, a2_ei2], [dur + .05, 2080, a2_lin]]) - 160, 990, 200, (lt - b) / .62, { seed: 40 + i * 5, n: 7, yon: -.3 }); }
    if (sok > .3 && lt < K + .5) for (let i = 0; i < 4; i++) { const k = (lt - D) / .5 - i * .06; if (k <= 0 || k >= 1) continue; const a = -2.5 + i * .5, r = 178 + k * 120, px = x - 322 + Math.cos(a) * r, py = 430 + Math.sin(a) * r + k * k * 130; ctx.save(); ctx.translate(px, py); ctx.rotate(a + Math.PI / 2); ink(P_smooth([[0, -22], [12, 6], [0, 18], [-12, 6]], .5), '#a9dcf0', { lw: 3.2 }); ctx.restore(); }
    // dusen sarik
    { const k = clamp((lt - K - .16) / .56); if (k > 0) { const px = lerp(1376, 1130, k), py = 250 + 690 * a2_ei2(k) - Math.sin(Math.PI * k) * 60; ctx.save(); ctx.translate(px, Math.min(py, 940)); ctx.rotate(-k * 5.4); olcek(.52, () => { ctx.translate(0, -8); for (const [y, wd, h] of [[-22, 66, 25], [6, 82, 27], [34, 86, 25]]) cel(P_ell(0, y, wd, h), PAL.ak, PAL.akSh, 16, -5); }); ctx.restore(); } }
    // minik kahraman
    const kx = 372, ky = 986, s = .5, ger = a2_an(lt, [[D + .02, 0], [K - .06, .62], [K + .02, .66], [K + .05, 0, a2_lin]]), q = .56, hx = 204, sirit = ss(K + .3, K + .5, lt); mizrak(250, 990, 400, { sancak: 128, t, yon: -1 }); golge(kx, ky + 1, 96, .34);
    a2_cocuk({ x: kx, y: ky, s, t, giy: 'zirh', pelerin: true, kask: 'migfer', kaskY: 6 + Math.sin(lt * 27) * 5 * (lt < D ? 1 : kac), yuz: sirit > .3 ? 'kis' : 'duz', bak: [.95, -.3], fx: lerp(.8, .3, sirit), egik: lerp(-.03, .04, sirit), onde: 'sol', sag: { p: [hx, lerp(326, 380, sirit)], dir: -1, esya: a2_yay(ger, q, false) }, sol: { p: [lerp(hx + a2_ip(ger) * q, -112, sirit), lerp(332, 424, sirit)], dir: 1 } });
    { const k = (lt - K - .04) / .34; if (k > 0 && k < 1) { ctx.save(); ctx.globalAlpha = 1 - k; for (let i = 0; i < 3; i++) { ctx.strokeStyle = '#fff'; ctx.lineWidth = 6; ctx.lineCap = 'round'; ctx.beginPath(); ctx.arc(kx + 104, ky - 150, 60 + i * 26 + k * 40, -.5, .5); ctx.stroke(); } ctx.restore(); } }
    a2_otlar(c, 1116, t, '#6f6638', 24, 9);
  });
  etiket('GAZNELİLER', 'filleri var', 352, 146, pop(lt, w(55) + .02), { size: 66, rest: -3 });
  { const k = pop(lt, K - .03, .16); if (k > 0) { ctx.save(); ctx.translate(352, 146); ctx.rotate(-3 * D2R); ctx.font = `800 ${66 * .62}px Round`; const x0 = ctx.measureText('filleri var').width / 2; const q = lerp(1.8, 1, eo(k)); ctx.translate(x0 + 25, 66 * .62 - 3); ctx.rotate(-.09); ctx.scale(q, q); ctx.globalAlpha = clamp(k * 3); txt('dı', 0, 0, { font: '900 44px Round', fill: PAL.red }); ctx.restore(); } }      // fil kacinca "var" → "vardı"
  specks(18, 26, t, 'dust', { size: 3 }); finish(t);
}

// ═══ c19 + c20 : bos taht → Alparslan (eslesmeli kesme: ayni sahne, ayni kamera) ═══
function a2_kulahSapka(x, y, s, a, t) { ctx.save(); ctx.translate(x, y); ctx.rotate(a); olcek(s, () => { ctx.translate(0, -48); kKask('kulah', KISI.tugrul, t, 0, {}); }); ctx.restore(); }
function a2_tahtSahne(lt, dur, t, dolu) {
  const k = (t - CUT[18]) / (CUT[20] - CUT[18]), c = { x: lerp(946, 970, k), y: lerp(530, 536, k), s: lerp(1.0, 1.07, k), r: 0 }, TX = 960, TY = 886, TS = .84;
  const son = dolu ? 1 : 1 - ss(a2_w(60, lt, t) - .1, a2_w(60, lt, t) + .34, lt);      // mangal gucu
  cam(c, () => {
    cadirIci(c, t, { isik: 'gece', aciklik: null, zemin: 742, hali: [960, 1540] }); glow(TX, 420, 760, dolu ? '#ffb04a' : '#b8c8f0', dolu ? .42 : .16);
    para(c, .8, () => { for (const sg of [-1, 1]) {      // baglanmis perdeler: belde toplanir, sonra duser
      const e = Math.sin(t * .9 + sg) * 6, X = q => 960 + sg * q, pr = P_smooth([[X(1060), 30], [X(500), 30], [X(512) + e, 200], [X(590) + e, 360], [X(700), 462], [X(668) + e * .5, 600], [X(650) + e, 780], [X(1060), 780]], .42), pc = dolu ? [PAL.kizil, PAL.kizilSh] : ['#7d2a28', '#571a1a'];
      cel(pr, pc[0], pc[1], sg < 0 ? 60 : 40, 0, { shade: () => { for (const [a, b] of [[560, 712], [650, 730], [760, 752], [880, 780]]) { line([[X(a), 40], [X(a + 10) + e, 250], [X(b), 462]], 3.6, rgba(OL, .4)); line([[X(b), 462], [X(b - 16) + e * .5, 620], [X(b - 26) + e, 780]], 3.6, rgba(OL, .4)); } cel(P_poly([[X(680), 440], [X(1070), 418], [X(1070), 462], [X(680), 486]]), PAL.altin, PAL.altinSh, 0, 10); } });
      ink(P_ell(X(724), 466, 17, 17), PAL.altinHi, { lw: 4 }); cel(P_smooth([[X(724) - 15, 480], [X(724) + 15, 480], [X(724) + 22 + e, 560], [X(724) + e, 570], [X(724) - 22 + e, 560]], .3), PAL.altin, PAL.altinSh, 8, 0); for (const q of [-8, 4]) line([[X(724) + q, 500], [X(724) + q * 1.4 + e, 558]], 2.6, rgba(OL, .45), false); } });
    cel(P_poly([[420, 846], [1500, 846], [1570, 922], [350, 922]]), PAL.ahsapHi, PAL.ahsap, 0, -18); cel(P_rr(344, 920, 1232, 44, 6), PAL.ahsap, PAL.ahsapSh, 70, 0); for (let i = 1; i < 8; i++) line([[344 + i * 154, 924], [344 + i * 154, 960]], 3, rgba(OL, .35), false);
    golge(TX, TY + 4, 330, .45); taht(TX, TY, TS);
    if (!dolu) a2_kulahSapka(TX - 4, TY - 268 * TS, 1.16, -.06 + Math.sin(t * .8) * .004, t);
    a2_mangal(510, 908, .92, t, son, 2); a2_mangal(1410, 908, .92, t + 3, son, 7);
    if (dolu) {      // taht kavgasindan kalanlar: tahtta bir ok, yerde kirik mizrak + okla delinmis kalkan
      a2_saplanmis(TX + 126, 258, 196, Math.PI * .88, { tuy: PAL.lacivert, tuySh: PAL.lacivertSh });
      ctx.save(); ctx.translate(1236, 878); ctx.rotate(-.1); cel(P_ell(0, 0, 88, 31), PAL.lacivert, PAL.lacivertSh, 16, -8); ink(P_ell(0, -4, 56, 18), null, { col: PAL.altin, lw: 5 }); cel(P_ell(0, -8, 17, 10), PAL.altin, PAL.altinSh, 4, -3, { lw: 3 }); ctx.restore(); ctx.save(); ctx.beginPath(); ctx.rect(1100, 600, 400, 257); ctx.clip(); okCiz(1282, 764, 128, Math.PI * .62, { tuy: PAL.kizil, tuySh: PAL.kizilSh }); ctx.restore();
      ctx.save(); ctx.translate(655, 884); ctx.rotate(-.07); cel(P_poly([[-60, -8], [70, -8], [86, -2], [66, 2], [84, 8], [-60, 8]]), PAL.ahsapHi, PAL.ahsap, 0, -5); cel(P_poly([[-58, -18], [-130, 0], [-58, 18], [-48, 0]]), PAL.celikHi, PAL.celikSh, 0, -7); ctx.restore();
      const otr = eo((lt + .12) / .4), o = { kim: 'alp', x: TX, y: TY + 2 - (1 - otr) * 20, s: TS, otur: 'taht' };
      kisi({ ...o, t, kas: .75, bak: [lerp(-.6, 0, ss(.25, .5, lt)), 0], fx: lerp(-.4, 0, ss(.25, .55, lt)), egik: lerp(-.06, .02, ss(.2, .65, lt)), agiz: 'duz', pelerin: .2, kolSag: a2_el(o, 1, TX + 172, TY - 362 * TS, { el: 'yumruk' }), kolSol: a2_el(o, -1, TX - 212, TY - 396, { el: 'yok' }) });
      const K0 = [TX - 212, TY - 408], K1 = [TX - 230, TY + 14]; ctx.save(); ctx.translate(K0[0], K0[1]); ctx.rotate(Math.atan2(K1[1] - K0[1], K1[0] - K0[0]) - Math.PI / 2); kilicEl(Math.hypot(K1[0] - K0[0], K1[1] - K0[1]))(); a2_elCiz('yumruk', .84, -1, KISI.alp.ten); ctx.restore(); parilti(K0[0] - 6, K0[1] + 150, 50, (lt - .3) / .4);
    }
    // isik huzmesi: cadirin tepe acikligindan
    ctx.save(); ctx.globalCompositeOperation = 'lighter'; const sl = Math.sin(t * .8) * 8, hz = dolu ? '#ffe2a0' : '#cfe0ff'; for (const [a, b, d, e, al] of [[1190, 1420, 560, 1330, .10], [1235, 1370, 720, 1190, .11]]) { const g = ctx.createLinearGradient(1300, -40, 960, 960); g.addColorStop(0, rgba(hz, al * (dolu ? .9 : 2.1))); g.addColorStop(1, rgba(hz, al * (dolu ? .1 : .5))); ctx.fillStyle = g; poly([[a + sl, -80], [b + sl, -80], [e + sl * .4, 940], [d + sl * .4, 940]]); ctx.fill(); } ctx.restore();
    if (!dolu) { ctx.fillStyle = `rgba(14,18,40,${.12 + .2 * (1 - son)})`; ctx.fillRect(-400, -400, W + 800, H + 800); glow(TX, TY - 330, 420, '#dce8ff', .24); }
  });
  specks(19, 60, t, 'dust', { size: 2.8, col: dolu ? '#ffe9b8' : '#eef4ff', box: [500, -60, 950, 1100] }); if (dolu) specks(20, 12, t, 'ember');
}
function c19(lt, dur, t) { a2_tahtSahne(lt, dur, t, false); finish(t, { vig: .62 }); }
function c20(lt, dur, t) { a2_tahtSahne(lt, dur, t, true); yazi('(küçük bir taht kavgasından sonra)', 960, 972, pop(lt, .03, .24), { size: 62, rest: 0, tilt: -2 }); finish(t, { vig: .46 }); }

// ═══ c21 : 1071 bolum karti ═══
function c21(lt, dur, t) {
  const w = i => a2_w(i, lt, t), c = camGlide(lt / dur, { x: 960, y: 540, s: 1.0 }, { x: 960, y: 532, s: 1.06 }), a = t * .16;
  ctx.fillStyle = '#0d0706'; ctx.fillRect(0, 0, W, H);
  cam(c, () => {
    glow(960, 450, 900, '#8a3a16', .46); const X = 960, Y = 436, R0 = 330; huzme(X, Y, 880, 12, '#e0a53a', .07, t, t * .05);
    const kare = (R, r0, col, lw) => { for (const q of [0, Math.PI / 4]) { const P = []; for (let i = 0; i < 4; i++) P.push([X + Math.cos(r0 + q + i * Math.PI / 2) * R, Y + Math.sin(r0 + q + i * Math.PI / 2) * R]); poly(P); ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.lineJoin = 'miter'; ctx.stroke(); } };
    ctx.fillStyle = '#1c0d0a'; poly(a2_yildiz(X, Y, R0, .765, a)); ctx.fill(); kare(R0, a, '#0d0706', 28); kare(R0, a, PAL.altinSh, 12); kare(R0 * .915, a, rgba(PAL.altin, .5), 3.4); kare(R0 * .74, -a * 1.5 + .2, PAL.turkuazSh, 7); kare(R0 * .68, -a * 1.5 + .2, rgba(PAL.turkuaz, .4), 2.6);
    for (let i = 0; i < 8; i++) { const an = a + i * TAU / 8; ctx.save(); ctx.translate(X + Math.cos(an) * (R0 + 40), Y + Math.sin(an) * (R0 + 40)); ctx.rotate(an); ctx.fillStyle = PAL.altin; poly([[-17, 0], [0, -10], [17, 0], [0, 10]]); ctx.fill(); ctx.restore(); }
    // yan suslemeler: ince cizgi + yildiz, bos kose kalmasin
    for (const sg of [-1, 1]) { const uz = eo((lt + .3) / .7); for (const [dy, L, al] of [[-26, 250, .5], [0, 350, 1], [26, 250, .5]]) { ctx.fillStyle = rgba(PAL.altinSh, al); ctx.fillRect(sg < 0 ? X - 440 - L * uz : X + 440, Y + 6 + dy, L * uz, dy ? 3 : 5); } for (const [dx, r, ic] of [[470, 26, .7], [440 + 360 * uz, 34, .765]]) { ctx.fillStyle = '#0d0706'; poly(a2_yildiz(X + sg * dx, Y + 8, r + 9, ic, -a * 2)); ctx.fill(); ctx.fillStyle = PAL.altin; poly(a2_yildiz(X + sg * dx, Y + 8, r, ic, -a * 2)); ctx.fill(); ctx.fillStyle = PAL.turkuazSh; ctx.beginPath(); ctx.arc(X + sg * dx, Y + 8, r * .36, 0, TAU); ctx.fill(); } }
    // 1071
    const gz = 316, on = eo((lt + .16) / .3); ctx.save(); ctx.translate(X, Y + 20); ctx.scale(lerp(1.05, 1, on), lerp(1.05, 1, on)); ctx.font = `900 ${gz}px Slab`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.letterSpacing = '10px'; ctx.lineJoin = 'round';
    ctx.strokeStyle = '#0d0706'; ctx.lineWidth = 46; ctx.strokeText('1071', 5, 0); ctx.fillStyle = '#7c4c10'; ctx.fillText('1071', 5, 12); ctx.fillStyle = vgrad(-120, 120, [[0, '#fbe08c'], [.49, '#efb948'], [.5, '#d9952c'], [1, '#c07c1f']]); ctx.fillText('1071', 5, 0); ctx.restore();
    // MALAZGIRT: harf harf
    const s = 'MALAZGİRT', t0 = w(65) - .06; ctx.font = '900 104px Slab'; const ar = 26, gen = [...s].map(h => ctx.measureText(h).width), top = gen.reduce((p, q) => p + q, 0) + ar * (s.length - 1); let xx = X - top / 2; [...s].forEach((h, i) => { const k = clamp((lt - t0 - i * .02) / .2); if (k > 0) { ctx.save(); ctx.globalAlpha = clamp(k * 2); txt(h, xx + gen[i] / 2, 868 + (1 - eo(k)) * 26, { font: '900 104px Slab', fill: '#f6e8cb', stroke: '#0d0706', sw: 18 }); ctx.restore(); } xx += gen[i] + ar; });
  });
  ctx.save(); ctx.translate(-lt * 16, 0); bordur(-60, W + 160, 22, 58, { col: '#4a1612', mot: '#c79a45', ic: '#1c766f' }); ctx.restore(); ctx.save(); ctx.translate(lt * 16 - 60, 0); bordur(-60, W + 160, H - 80, 58, { col: '#4a1612', mot: '#c79a45', ic: '#1c766f' }); ctx.restore();
  specks(21, 46, t, 'ember', { size: 3 }); finish(t, { vig: .5 });
}
