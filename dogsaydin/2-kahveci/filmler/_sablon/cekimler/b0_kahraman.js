// b0_kahraman.js : filmin kendi kahramanı. Yüz, başlık, giysi, el rengi, eşyalar. src/ içindeki dosyalara dokunmadan yeni karakter böyle eklenir.
// BURASI DEĞİŞİR: bütün dosya. Önce karakteri tek başına görün:  node render.mjs --film=<film-adi> --sayfa=kahraman --check=0
// Koordinatlar: src/portre.js (büyük yüz) ve src/kisiler.js (tam boy) dosyalarının başında yazıyor.

const B_KECE = ['#6b5140', '#443125'], B_SARI = ['#e0a236', '#a56f1c'], B_ABA = ['#75703c', '#48451f'], B_POST = ['#f2e8d2', '#c6b795'], B_PIRINC = ['#e2ab45', '#9c6a1d'];

// kırık çizgiyi eşit aralıklı n parçaya böler (kıvırcık kenar için)
const b_bol = (P, n) => { const U = [0]; for (let i = 1; i < P.length; i++) U.push(U[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1])); return Array.from({ length: n + 1 }, (_, k) => { const u = U[U.length - 1] * k / n; let i = 1; while (i < U.length - 1 && U[i] < u) i++; const q = (u - U[i - 1]) / (U[i] - U[i - 1]); return [lerp(P[i - 1][0], P[i][0], q), lerp(P[i - 1][1], P[i][1], q)]; }); };

// ── 1. Yüz: ten [açık, koyu, parlak] · biyik ince | dolgun | pala | yok · sakal yok | kirli | dolgun | uzun · kas kalınlığı · iri omuz genişliği · yasli, tombul ──
PORTRE.bekci = { ten: ['#cf9466', '#a06a42', '#e4b286'], sac: '#2a1b13', biyik: 'pala', sakal: 'kirli', basi: 'bekci', giy: 'bekci', renk: B_ABA, goz: '#4a2c18', kas: 19, iri: 1.06 };
TEN.bekci = PORTRE.bekci.ten; YEN.bekci = B_ABA;      // elTut() ve el() için el ve kol rengi

// ── 2. Başlık (büyük yüz): keçe külah, ucu arkaya devrik, hardal sarım, pirinç plaka ──
BASLIK.bekci = (K, C, t, f, o) => {
  const s = Math.sin(t * 1.9) * 5;
  cel(P_smooth([[-118, -336], [-128, -430], [-104, -506], [-146, -500], [-186, -470 + s], [-212, -478 + s], [-204, -540], [-146, -602], [-50, -628], [36, -598], [92, -514], [120, -424], [123, -336], [0, -316]], .42), B_KECE[0], B_KECE[1], 44, -6, { shade: () => {
    line([[-104, -506], [-64, -534], [-14, -540]], 5, rgba(OL, .55));
    for (let i = 0; i < 34; i++) { const x = -100 + hash(i) * 210, y = -340 - hash(i + 40) * 250; line([[x, y], [x + 5, y - 15]], 2.6, rgba(i % 2 ? '#a5846a' : '#2a1b13', .45), false); } } });
  cel(P_smooth([[-216, -484 + s], [-192, -482 + s], [-184, -424 + s * 1.6], [-204, -402 + s * 1.8], [-226, -420 + s * 1.6]], .4), B_SARI[0], B_SARI[1], 9, 0);
  for (const [cx, cy, rx, ry, a] of [[-3, -358, 135, 37, -.05], [2, -331, 131, 27, .05]]) cel(P_ell(cx, cy, rx, ry, a), B_SARI[0], B_SARI[1], 26, -8, { shade: () => { for (let i = -7; i <= 7; i++) line([[cx + i * 21 - 9, cy + 40], [cx + i * 21 + 9, cy - 40]], 4.5, rgba('#8f2d1e', .75), false); } });
  cel(P_smooth([[-112, -352], [-146, -346], [-176, -276], [-168, -214], [-150, -226], [-142, -280], [-108, -322]], .4), B_SARI[0], B_SARI[1], 10, 0); cel(P_ell(-118, -340, 21, 24, .3), B_SARI[0], B_SARI[1], 9, -4);
  cel(P_ell(58, -349, 24, 27, .05), '#f3cd74', B_PIRINC[1], 8, -5); ink(P_ell(58, -349, 12, 14, .05), '#f7dd9a', { lw: 2.8 });
};

// ── 3. Giysi (büyük yüz): kalın aba, kıvırcık post yaka, çapraz kayış, boynuz düdük ──
GIYSI.bekci = ({ r, q, om }) => {
  cel(om, r[0], r[1], 62, 0, { shade: () => { for (const [a, b, c] of [[-150, -176, -190], [150, 168, 176], [60, 70, 74]]) line([[a, 150], [b, 420], [c, 780]], 4.4, rgba(OL, .32)); line([[12, 250], [16, 780]], 5, rgba(OL, .7)); for (let i = 0; i < 26; i++) { const x = -260 * q + hash(i) * 520 * q, y = 90 + hash(i + 9) * 680; line([[x, y], [x + 12, y + 3]], 2.6, rgba('#b8b070', .35), false); } } });
  pKolCizgi(q);
  for (let i = 0; i < 4; i++) ink(P_ell(40, 392 + i * 92, 12, 12), B_PIRINC[0], { lw: 3.4 });
  cel(P_smooth([[-60, -20], [62, -20], [52, 120], [16, 290], [-26, 120]], .25), '#e9ddc2', '#b8a986', 16, 0, { shade: () => line([[6, -10], [10, 270]], 3.2, rgba(OL, .5)) });
  cel(P_seg([-214, 40], [214, 760], 58, 58, 6), PAL.deri, PAL.deriSh, 0, 12, { shade: () => { for (const d of [-20, 20]) { ctx.strokeStyle = rgba('#c08a5a', .7); ctx.lineWidth = 2.6; ctx.setLineDash([13, 9]); ctx.beginPath(); ctx.moveTo(-214 + d, 40 - d * .6); ctx.lineTo(214 + d, 760 - d * .6); ctx.stroke(); ctx.setLineDash([]); } } });
  for (const sg of [-1, 1]) {   // post yaka: dış kenarı kıvırcık
    const f = sg < 0 ? 1 : .88, X = p => [sg * p[0] * f, p[1]], dis = b_bol([[80, -30], [150, 0], [204, 74], [186, 176], [134, 262], [70, 326], [18, 352]], 13), P = [[14, 318], [44, 190], [54, 90], [50, -18]].map(X);
    dis.forEach((p, i) => { P.push(X(p)); const b = dis[i + 1]; if (b) { const L = Math.hypot(b[0] - p[0], b[1] - p[1]) || 1; P.push(X([(p[0] + b[0]) / 2 + (b[1] - p[1]) / L * 17, (p[1] + b[1]) / 2 - (b[0] - p[0]) / L * 17])); } });
    cel(P_smooth(P, .62), B_POST[0], B_POST[1], 24, -4, { shade: () => { for (let i = 0; i < 26; i++) { const k = hash(i + sg * 5), y = -10 + k * 310, x = sg * (62 + hash(i * 3) * 110 * (1 - k * .5)) * f; ctx.strokeStyle = rgba('#8d7a56', .5); ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(x, y, 9 + 6 * hash(i + 2), hash(i) * 6, hash(i) * 6 + 3.6); ctx.stroke(); } } });
  }
  ctx.save(); ctx.translate(-60, 402); ctx.rotate(-.35); cel(P_smooth([[-58, -16], [0, -26], [66, -40], [78, -20], [60, 0], [0, 14], [-54, 10], [-74, -2]], .4), '#efe0bd', '#b89a63', 0, -11); cel(P_rr(-86, -13, 26, 24, 6), B_PIRINC[0], B_PIRINC[1], 0, -6); cel(P_ell(70, -28, 9, 17, -.3), B_PIRINC[0], B_PIRINC[1], 3, 0); ctx.restore();
};

// ── 4. Tam boy hâli (uzak çekimler): aynı renkler, daha az ayrıntı ──
KISI.bekci = { ten: ['#cf9466', '#a06a42'], sac: '#2a1b13', sacHi: '#4b362a', biyik: 'dolgun', sakal: 'yok', giy: 'bekci', renk: B_ABA, kask: 'bekci', gen: 1.08 };
KBASLIK.bekci = (P, t, f) => {
  const s = Math.sin(t * 1.9) * 4;
  cel(P_smooth([[-70 + f, 36], [-74 + f, -20], [-58 + f, -62], [-84 + f, -56], [-112 + f, -36 + s], [-126 + f, -44 + s], [-118 + f, -84], [-78 + f, -120], [-20 + f, -132], [36 + f, -112], [66 + f, -50], [72 + f, 36]], .42), B_KECE[0], B_KECE[1], 24, -3);
  cel(P_ell(-120 + f, -26 + s * 1.4, 10, 18), B_SARI[0], B_SARI[1], 4, 0, { lw: 3.4 });
  for (const [y, w, a] of [[20, 80, -.04], [38, 78, .04]]) cel(P_ell(f, y, w, 19, a), B_SARI[0], B_SARI[1], 14, -5); ink(P_ell(34 + f, 28, 12, 13), '#f3cd74', { lw: 3 });
};
KGIYSI.bekci = ({ g, r, kat, o }) => {
  kat(r[0], r[1]); line([[0, 300], [4, o.otur ? 500 : 790]], 3.4, rgba(OL, .6), false); if (!o.otur) for (const y of [540, 610, 680]) ink(P_ell(g(18), y, 7, 7), B_PIRINC[0], { lw: 2.6 });   // oturunca etek görünmez
  cel(P_seg([g(-96), 226], [g(100), 460], 30, 30, 5), PAL.deri, PAL.deriSh, 0, 6);
  for (const sg of [-1, 1]) cel(P_smooth([[sg * g(18), 196], [sg * g(74), 200], [sg * g(104), 236], [sg * g(90), 290], [sg * g(56), 340], [sg * g(6), 372], [sg * g(16), 290]], .5), B_POST[0], B_POST[1], 9, -2);
  cel(P_rr(g(-106), 444, g(212), 46, 9), '#8f2d1e', '#5f1b12', 0, 8); cel(P_rr(g(-20), 448, g(40), 38, 6), B_PIRINC[0], B_PIRINC[1], 6, 0);
};

// ── 5. Kahramanın eşyaları. Çekimin üstünde durduğu eşyayı kendiniz, büyük ve ayrıntılı çizin ──
// Fener: (x,y) tutulan yer, gövde aşağı sarkar, s 1 = 500 px boy. o: { alev 0…1, sal (radyan), hale (dış parlama gücü), los 0…1 (pirinç karanlıkta) }
// Sıra önemli: önce parlamalar (glow), sonra cam, en son alev. Alevin üstüne gelen glow sarıyı yeşile kaydırır.
const b_alev = (t, a) => a * (1 + .05 * Math.sin(t * 11) + .03 * Math.sin(t * 23));
function b_hale(x, y, s, t, o) { const h = o.hale ?? 1, f = b_alev(t, o.alev ?? 1); if (h) { glow(x, y + 320 * s, 900 * s, '#ff9a3a', .42 * f * h); glow(x, y + 320 * s, 420 * s, '#ffc163', .5 * f * h); } }
function b_fener(x, y, s, t, o = {}) {
  const B_PIRINC = [mixc('#e2ab45', '#171a38', (o.los || 0) * .85), mixc('#9c6a1d', '#0c0e22', (o.los || 0) * .85)], a = o.alev ?? 1; b_hale(x, y, s, t, o); ctx.save(); ctx.translate(x, y);
  olcek(s, () => { ctx.rotate(o.sal || 0);
    for (const [w, c] of [[24, OL], [13, B_PIRINC[0]]]) { ctx.strokeStyle = c; ctx.lineWidth = w; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(-100, 178); ctx.bezierCurveTo(-112, 60, -60, 2, 0, 2); ctx.bezierCurveTo(60, 2, 112, 60, 100, 178); ctx.stroke(); }
    const cam_ = P_poly([[-104, 206], [104, 206], [138, 330], [104, 462], [-104, 462], [-138, 330]]);
    ink(cam_, mixc('#2b1c18', '#d9822e', .25 + .75 * a), { shade: () => {
      const g = ctx.createRadialGradient(0, 356, 10, 0, 340, 190); g.addColorStop(0, rgba('#fff0b8', .95 * a)); g.addColorStop(.45, rgba('#ffc45c', .85 * a)); g.addColorStop(1, rgba('#c9701f', .2 * a)); ctx.fillStyle = g; ctx.fillRect(-150, 200, 300, 270);
      ctx.fillStyle = rgba('#5a2a10', .22); poly([[-104, 206], [-44, 206], [-56, 330], [-44, 462], [-104, 462], [-138, 330]]); ctx.fill();
      cel(P_rr(-22, 396, 44, 70, 6), '#f6ecd2', '#cfbf97', 12, 0, { lw: 3.4 }); if (a > .03) flame(0, 398, (34 + 92 * a) * (1 + .06 * Math.sin(t * 13)), t * 1.3, 3, { cols: ['#f0721e', '#ffb22e', '#fff3b0'] }); else line([[0, 396], [3, 382]], 4, OL, false);
      ctx.fillStyle = 'rgba(255,255,255,.34)'; poly([[62, 222], [84, 222], [106, 326], [86, 330]]); ctx.fill(); poly([[-92, 236], [-80, 236], [-100, 330], [-112, 326]]); ctx.fill(); } });
    for (const q of [-1, 1]) { const P = [[q * 42, 206], [q * 56, 330], [q * 42, 462]]; line(P, 17 / LWK, OL, false); line(P, 8 / LWK, B_PIRINC[0], false); }
    cel(P_smooth([[-126, 212], [-112, 168], [-60, 126], [-34, 88], [34, 88], [60, 126], [112, 168], [126, 212]], .3), B_PIRINC[0], B_PIRINC[1], 40, 0, { shade: () => { for (let i = -2; i <= 2; i++) { ctx.fillStyle = mixc('#4a2c12', '#ffe39a', a); ctx.beginPath(); ctx.ellipse(i * 36, 172 + Math.abs(i) * 3, 8, 12, 0, 0, TAU); ctx.fill(); } ctx.fillStyle = 'rgba(255,240,190,.55)'; poly([[44, 124], [60, 128], [96, 168], [80, 172]]); ctx.fill(); } });
    cel(P_rr(-128, 456, 256, 32, 9), B_PIRINC[0], B_PIRINC[1], 0, -10); cel(P_smooth([[-92, 488], [92, 488], [74, 512], [-74, 512]], .2), B_PIRINC[0], B_PIRINC[1], 24, 0);
  }); ctx.restore();
}
// Post manşet: el({ onde: b_manset }) ile kolun ucuna. El uzayı: bilek y ≈ 170
function b_manset() {
  const K = (y, s) => Array.from({ length: 13 }, (_, i) => [-104 + i * 17.4, y + (i % 2 ? s : 0) + 7 * Math.sin(i / 12 * Math.PI)]);
  cel(P_smooth([...K(166, -15), ...K(262, 15).reverse()], .6), B_POST[0], B_POST[1], 26, -6, { shade: () => { for (let i = 0; i < 16; i++) { ctx.strokeStyle = rgba('#8d7a56', .5); ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(-80 + hash(i) * 160, 184 + hash(i + 5) * 66, 9 + 6 * hash(i + 2), hash(i) * 6, hash(i) * 6 + 3.6); ctx.stroke(); } } });
}
// Feneri tutan yumruk: önce parlama (kolun üstüne gelirse açık renkler yeşile kayar), sonra kol, sonra fener, sonra yalnız parmaklar yeniden (kulp avucun içinden geçsin). isk: elin ışığı
function b_fenerEl(x, y, s, t, o = {}) {
  const e = () => el({ x, y, s: s * .95, don: o.don ?? .5, yon: o.yon, poz: 'yumruk', kim: 'bekci', kol: o.kol || 900, serit: false, onde: b_manset }), isk = o.isk || { ...ISIK.mum, yon: [-1, .4], w: 9, a: .42 };
  b_hale(x, y - 26 * s, s, t, o); isik2(isk, e); b_fener(x, y - 26 * s, s, t, { ...o, hale: 0 });
  ctx.save(); ctx.translate(x, y); ctx.rotate((o.don ?? .5) * (o.yon || 1)); ctx.beginPath(); ctx.rect(-110 * s, -110 * s, 220 * s, 140 * s); ctx.restore(); ctx.save(); ctx.clip(); isik2(isk, e); ctx.restore();
}
// Bekçi sopası: (0,0) demir uç, yukarı doğru L px uzar
function b_sopa(L = 1500) {
  cel(P_seg([0, -110], [0, -L], 62, 54, 10), '#8a5632', '#54301a', 18, 0, { shade: () => { for (let i = 0; i < 9; i++) { const x = -22 + hash(i) * 44; line([[x, -130 - i * 120], [x + 6, -190 - i * 120], [x - 3, -250 - i * 120]], 3, rgba(OL, .35)); } } });
  for (const y of [-300, -262]) cel(P_rr(-39, y, 78, 24, 7), B_PIRINC[0], B_PIRINC[1], 14, 0, { lw: 3.6 });
  cel(P_smooth([[-42, -196], [42, -196], [36, -70], [14, -4], [-14, -4], [-36, -70]], .2), '#b4bac7', '#666c7b', 20, 0, { shade: () => { ctx.fillStyle = '#eef2fb'; poly([[14, -190], [26, -190], [20, -74], [10, -40]]); ctx.fill(); for (const y of [-170, -140]) line([[-44, y], [44, y]], 3, rgba(OL, .4), false); } });
}

// aynı sopanın uzak çekim hâli (ince, ayrıntısız)
function b_sopaUzak(L) { cel(P_rr(-13, -L, 26, L - 40, 6), '#8a5632', '#54301a', 8, 0); cel(P_poly([[-17, -96], [17, -96], [5, 0], [-5, 0]]), '#b4bac7', '#666c7b', 7, 0); cel(P_rr(-17, -128, 34, 14, 4), B_PIRINC[0], B_PIRINC[1], 6, 0, { lw: 3 }); }

// ── 6. Bakma sayfası: karakter düz arka planda. Burası tamam olmadan çekimlere geçmeyin ──
SAYFA.kahraman = t => {
  ctx.fillStyle = '#c9b48c'; ctx.fillRect(0, 0, W, H);
  portre({ kim: 'bekci', x: 330, y: 640, s: 1, t }); isik2({ ...ISIK.geceMum, w: 10 }, () => portre({ kim: 'bekci', x: 880, y: 640, s: 1, t, basYon: -1, kas: .8, agiz: 'gulus' }));
  golge(1300, 1000, 120); kisi({ kim: 'bekci', x: 1300, y: 1000, s: .8, t, kolSag: { ab: .5, bend: 1.2 } }); b_fener(1600, 80, .8, t, { hale: .3 }); ctx.save(); ctx.translate(1820, 1010); ctx.rotate(.05); b_sopa(1000); ctx.restore();
};
