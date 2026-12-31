// esya.js : eller + esyalar (yakin cekimlerin yildizlari). Hepsi (x,y,s) ile, s 1 = asagida yazan boy.
const TEN = { sen: ['#dba377', '#b3784f', '#edbd92'], murad: ['#d39a6e', '#a86d45', '#e8b588'], baba: ['#cf9567', '#a36a43', '#e3b083'], cocuk: ['#eab98d', '#c98f62', '#f7d2ae'] };
const YEN = { sen: ['#efe4cb', '#c7b795'], murad: ['#2a2c44', '#171828'], padisah: ['#9d2230', '#6a131f'], baba: ['#efe4cb', '#c7b795'], yeniceri: ['#a83228', '#731d17'] };
const parmak = (P, r0, r1, C, o = {}) => {   // kemikli parmak: P eklem noktalari, uca dogru incelir
  const n = P.length - 1, L = [], R = []; const N = i => { const a = P[Math.max(0, i - 1)], b = P[Math.min(n, i + 1)], d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [-(b[1] - a[1]) / d, (b[0] - a[0]) / d]; };
  P.forEach((p, i) => { const q = N(i), r = lerp(r0, r1, i / n); L.push([p[0] + q[0] * r, p[1] + q[1] * r]); R.push([p[0] - q[0] * r, p[1] - q[1] * r]); });
  const a = P[n - 1], b = P[n], d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, u = [b[0] + (b[0] - a[0]) / d * r1 * 1.05, b[1] + (b[1] - a[1]) / d * r1 * 1.05];
  cel(P_smooth([...L, u, ...R.reverse()], .5), C[0], C[1], o.dx ?? 5, o.dy ?? -7, { lw: o.lw ?? LW });
};
const tirnak = (x, y, a, r, C) => { ctx.save(); ctx.translate(x, y); ctx.rotate(a); ink(P_rr(-r, -r * .72, r * 1.9, r * 1.44, r * .7), C[2], { lw: 2.6, col: rgba(OL, .6) }); ctx.restore(); };
// Fincan tutan el. (0,0) = fincanin ortasi, fincan 170 px genis. Kol sag alttan gelir (yon:-1 aynalar). s 1.
// elTut({ x, y, s, yon, kim:'sen'|'murad'|'baba'|'cocuk', yen: [acik,koyu] ya da YEN.x, yuzuk: null|'tam'|'bol', t, nesne:'fincan'|'topuz'|'yok'|fn (parmaklarla basparmak arasinda cizilir, (0,0) tutulan yer), dolu 0…1, kopuk, don, kolAci })
function elTut(o) {
  const C = TEN[o.kim || 'sen'], ck = o.kim === 'cocuk', t = o.t || 0, Y = o.yen || YEN[o.kim] || YEN.sen, r = ck ? 1.12 : o.kim === 'murad' ? 1.14 : 1, nesne = o.nesne || 'fincan', ka = o.kolAci ?? .62;
  ctx.save(); ctx.translate(o.x, o.y); if (o.yon === -1) ctx.scale(-1, 1); ctx.rotate(o.don || 0);
  olcek(o.s ?? 1, () => {
    // kol + yen
    const B = [176, 62], d = [Math.cos(ka), Math.sin(ka)], K1 = [B[0] + d[0] * 150, B[1] + d[1] * 150], K2 = [B[0] + d[0] * 900, B[1] + d[1] * 900], n = [-d[1], d[0]], w = (ck ? 46 : 54) * r;
    cel(P_seg(B, K2, w * 2, w * 2.3, 12), C[0], C[1], 8, -14);
    const yw = ck ? 92 : 112; cel(P_smooth([[K1[0] + n[0] * -yw * .86, K1[1] + n[1] * -yw * .86], [K1[0] - d[0] * 14, K1[1] - d[1] * 14], [K1[0] + n[0] * yw * .86, K1[1] + n[1] * yw * .86], [K2[0] + n[0] * yw * 1.5, K2[1] + n[1] * yw * 1.5], [K2[0] - n[0] * yw * 1.5, K2[1] - n[1] * yw * 1.5]], .22), Y[0], Y[1], 14, -30, { shade: () => { for (const q of [-.4, .1, .5]) line([[K1[0] + n[0] * yw * q, K1[1] + n[1] * yw * q], [K2[0] + n[0] * yw * q * 1.6, K2[1] + n[1] * yw * q * 1.6]], 3.4, rgba(OL, .3)); if (o.serit !== false) { ctx.strokeStyle = o.serit || (o.kim === 'murad' ? '#4a4d70' : '#d9a13c'); ctx.lineWidth = 15; ctx.beginPath(); ctx.moveTo(K1[0] + d[0] * 22 - n[0] * yw * 1.2, K1[1] + d[1] * 22 - n[1] * yw * 1.2); ctx.lineTo(K1[0] + d[0] * 22 + n[0] * yw * 1.2, K1[1] + d[1] * 22 + n[1] * yw * 1.2); ctx.stroke(); } } });
    // arkadaki parmaklar
    if (ck) [[-30, 86], [6, 84], [42, 74]].forEach(([y, l], i) => parmak([[70, y - 6], [0, y - 4], [-l + 8, y + 2]], 24, 19, C, { dx: 3, dy: -6 }));
    else [[-40, 100], [-6, 100], [28, 92], [58, 74]].forEach(([y, l], i) => { parmak([[74, y - 10], [10, y - 8], [-l + 10, y]], 21 * r, 15 * r, C, { dx: 3, dy: -6 }); });
    if (typeof nesne === 'function') { ctx.save(); nesne(); ctx.restore(); } else if (nesne === 'fincan') fincan(0, 0, 1, { dolu: o.dolu ?? 1, kopuk: o.kopuk, golgeli: true }); else if (nesne === 'topuz') { cel(P_ell(0, 0, 80, 76), '#f3ead6', '#c9b994', 18, -14, { shade: () => { ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.ellipse(26, -34, 20, 12, .5, 0, TAU); ctx.fill(); } }); cel(P_smooth([[-34, 66], [34, 66], [52, 150], [-52, 150]], .2), '#e0a93f', '#a87322', 14, 0); }
    // el sirti
    const elP = P_smooth(ck ? [[58, -62], [118, -70], [176, -40], [214, 24], [202, 98], [140, 116], [82, 92], [60, 30]] : [[58, -74], [112, -82], [172, -52], [222, 6], [226, 70], [186, 122], [120, 116], [74, 86], [58, 20]].map(p => [p[0] * lerp(1, r, .5), p[1] * r]), .5);
    cel(elP, C[0], C[1], 10, -18, { shade: () => { if (!ck) { line([[104, 88], [128, 44], [120, 6]], 3, rgba(OL, .28)); line([[150, 98], [168, 54], [152, 10]], 3, rgba(OL, .22)); } } });
    // basparmak onde
    const T0 = [128, -34], T1 = ck ? [58, -34] : [56, -42], T2 = ck ? [-12, -16] : [-34, -14], R0 = (ck ? 36 : 37) * r, R1 = (ck ? 25 : 22) * r;
    parmak([T0, [96, -44], T1, [(T1[0] + T2[0]) / 2, (T1[1] + T2[1]) / 2 - 4], T2], R0, R1, C, { dx: 6, dy: -10 });
    ctx.save(); ctx.beginPath(); ctx.rect(ck ? 112 : 120, -150, 220, 154); ctx.clip(); ink(elP, C[0]); ctx.restore();
    if (!ck) { line([[T1[0] - 8, T1[1] - 18], [T1[0] - 4, T1[1] - 6]], 2.6, rgba(OL, .4)); line([[T1[0] + 4, T1[1] - 20], [T1[0] + 8, T1[1] - 7]], 2.6, rgba(OL, .4)); }
    tirnak(T2[0] - 6, T2[1] - 4, Math.atan2(T2[1] - T1[1], T2[0] - T1[0]), ck ? 13 : 14, C);
    if (o.yuzuk) { const a = Math.atan2(T2[1] - T1[1], T2[0] - T1[0]), m = o.yuzuk === 'bol' ? .34 : .30, p = [lerp(T1[0], T2[0], m), lerp(T1[1], T2[1], m) - 3]; if (o.yuzuk === 'bol') zihgir(p[0] + 4, p[1] + 9 + Math.sin(t * 3.2) * 2.5, 1.36, a + .26 + Math.sin(t * 3.2) * .05, { bol: true, t }); else zihgir(p[0], p[1], .84 * r, a, { t }); }
    if (o.on) o.on();
  });
  ctx.restore();
}
// okcu yuzugu (zihgir): basparmaga takilir; uca dogru uzayan "damak", altin kasnak, zumrut goz. (0,0) parmak ekseni, aci = parmagin uca bakan yonu
function zihgir(x, y, s, aci, o = {}) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(aci);
  olcek(s, () => {
    if (o.bol) { ctx.fillStyle = rgba('#3a1a0c', .55); ctx.beginPath(); ctx.ellipse(0, 2, 15, 33, 0, 0, TAU); ctx.fill(); }
    const g = P_smooth([[-22, -36], [0, -38], [18, -31], [35, -17], [45, 0], [35, 17], [18, 31], [0, 38], [-22, 36], [-26, 0]], .42);
    cel(g, '#efb93f', '#a86f1c', 4, -9, { lw: 4.4, shade: () => { ctx.fillStyle = '#fbe7a2'; smooth([[-10, -28], [14, -26], [36, -14], [16, -20], [-8, -21]], true, .4); ctx.fill(); ctx.strokeStyle = '#8a5614'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(-14, -38); ctx.quadraticCurveTo(-18, 0, -14, 38); ctx.stroke(); } });
    ink(P_smooth([[0, -18], [19, -12], [31, 0], [19, 12], [0, 18], [-8, 0]], .5), PAL.zumrut, { lw: 3.4, shade: () => { ctx.fillStyle = PAL.zumrutSh; poly([[-10, 20], [40, 20], [40, 2], [14, 5], [-10, 3]]); ctx.fill(); ctx.fillStyle = PAL.zumrutHi; poly([[5, -13], [20, -9], [15, -3], [3, -5]]); ctx.fill(); } });
    for (const [a, b] of [[-4, -27], [-4, 27], [14, -22], [14, 22]]) ink(P_ell(a, b, 4, 4), '#d43a33', { lw: 2.2 });
  });
  ctx.restore();
}
// diger el pozlari. (0,0) avuc ortasi, kol asagi dogru uzar (don ile cevir). s 1 = el 190 px.
// el({ x, y, s, yon, don, poz:'yumruk'|'isaret'|'avuc'|'uzat', kim, yen, kol: uzunluk, onde: fn (elin onunde), arkada: fn (parmaklarin arkasinda) })
function el(o) {
  const C = TEN[o.kim || 'sen'], Y = o.yen || YEN[o.kim] || YEN.sen, L = o.kol ?? 700, p = o.poz || 'yumruk';
  ctx.save(); ctx.translate(o.x, o.y); if (o.yon === -1) ctx.scale(-1, 1); ctx.rotate(o.don || 0);
  olcek(o.s ?? 1, () => {
    cel(P_seg([0, 40], [0, L], 98, 128, 14), C[0], C[1], 16, 0);
    cel(P_smooth([[-78, 170], [0, 182], [78, 170], [128, L], [-128, L]], .2), Y[0], Y[1], 30, 0, { shade: () => { for (const q of [-30, 14, 48]) line([[q, 184], [q * 1.7, L]], 3.4, rgba(OL, .3)); if (o.serit !== false) { ctx.fillStyle = o.serit || (o.kim === 'murad' ? '#4a4d70' : '#d9a13c'); ctx.fillRect(-140, 192, 280, 15); } } });
    if (o.arkada) { ctx.save(); o.arkada(); ctx.restore(); }
    if (p === 'yumruk') {
      cel(P_smooth([[-70, -40], [-40, -78], [40, -80], [74, -40], [72, 34], [44, 74], [-44, 74], [-72, 32]], .45), C[0], C[1], 16, -8);
      for (let i = 0; i < 4; i++) cel(P_smooth([[-66 + i * 34, -70], [-38 + i * 34, -72], [-34 + i * 34, -34], [-38 + i * 34, 2], [-64 + i * 34, 2], [-68 + i * 34, -34]], .5), C[0], C[1], 8, -8, { lw: 3.6 });
      parmak([[-66, 34], [-28, 26], [26, 22]], 24, 18, C, { dx: 5, dy: -8 }); tirnak(28, 20, 0, 11, C);
    } else if (p === 'isaret') {
      parmak([[-26, -30], [-30, -92], [-28, -160]], 21, 15, C, { dx: 8, dy: 0 }); tirnak(-28, -166, -1.55, 10, C);
      cel(P_smooth([[-62, -44], [-30, -66], [52, -60], [72, -22], [68, 36], [42, 74], [-42, 74], [-68, 30]], .45), C[0], C[1], 16, -8); for (let i = 1; i < 4; i++) cel(P_smooth([[-46 + i * 32, -62], [-18 + i * 32, -60], [-16 + i * 32, -26], [-20 + i * 32, 6], [-44 + i * 32, 6], [-48 + i * 32, -26]], .5), C[0], C[1], 7, -7, { lw: 3.6 });
      parmak([[-62, 34], [-24, 22], [22, 14]], 23, 17, C, { dx: 5, dy: -8 });
    } else {   // acik avuc ('avuc' parmaklar yukari, 'uzat' hafif kapali: icine kese/fincan konur)
      const u = p === 'uzat' ? .82 : 1; parmak([[-58, 34], [-104, -8], [-126, -58]], 24, 17, C, { dx: 8, dy: -4 });
      [[-50, -112], [-16, -132], [20, -126], [52, -100]].forEach(([x, y], i) => parmak([[x * .92, -40], [x * 1.08, y * .72 * u], [x * 1.18, y * 1.22 * u]], 20, 15, C, { dx: 7, dy: 0 }));
      cel(P_smooth([[-70, -38], [-30, -62], [40, -60], [72, -30], [70, 36], [44, 76], [-42, 76], [-70, 34]], .5), C[0], C[1], 16, -8, { shade: () => { line([[-52, -14], [0, -24], [54, -8]], 3, rgba(OL, .3)); line([[-46, 48], [-22, 6], [-40, -30]], 3, rgba(OL, .3)); line([[-20, 34], [20, 12], [58, 14]], 3, rgba(OL, .25)); } });
    }
    if (o.onde) { ctx.save(); o.onde(); ctx.restore(); }
  });
  ctx.restore();
}
// ── kahve takimi ────────────────────────────────────────────────────────────────────────────
// kulpsuz porselen fincan, cini mavisi cicek. 170 px genis, 160 yuksek; (0,0) orta. dolu 0…1, kopuk 0…1
function fincan(x, y, s = 1, o = {}) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(o.don || 0);
  olcek(s, () => {
    if (o.yerGolge) golge(0, 86, 96, .35);
    const g = P_smooth([[-86, -78], [-84, -20], [-62, 44], [-36, 70], [-38, 84], [38, 84], [36, 70], [62, 44], [84, -20], [86, -78]], .4);
    cel(P_ell(0, -78, 86, 22), PAL.porselen, PAL.porselenSh, 12, 0);
    cel(g, PAL.porselen, PAL.porselenSh, 40, 0, { shade: () => { const c = PAL.cini; ctx.fillStyle = c; ctx.fillRect(-100, -50, 200, 6); ctx.fillRect(-100, 58, 200, 6); for (let i = -2; i <= 2; i++) { const cx = i * 44 + 4, cy = 4 + Math.abs(i) * -4; for (let a = 0; a < 5; a++) { ctx.beginPath(); ctx.ellipse(cx + Math.cos(a * TAU / 5 - 1.57) * 10, cy + Math.sin(a * TAU / 5 - 1.57) * 10, 7, 5, a * TAU / 5 - 1.57, 0, TAU); ctx.fill(); } ctx.fillStyle = '#c23b2e'; ctx.beginPath(); ctx.arc(cx, cy, 4.6, 0, TAU); ctx.fill(); ctx.fillStyle = c; ctx.beginPath(); ctx.ellipse(cx + 22, cy + 22, 11, 4, .7, 0, TAU); ctx.fill(); ctx.beginPath(); ctx.ellipse(cx + 22, cy - 22, 11, 4, -.7, 0, TAU); ctx.fill(); } } });
    ink(P_ell(0, -78, 86, 22), '#e9e1d0', { shade: () => { ctx.fillStyle = PAL.porselenSh; ctx.beginPath(); ctx.ellipse(-8, -72, 80, 18, 0, 0, TAU); ctx.fill(); const d = o.dolu ?? 1; if (d > 0) { ctx.fillStyle = PAL.kahve; ctx.beginPath(); ctx.ellipse(0, -70 + (1 - d) * 26, 78, 17, 0, 0, TAU); ctx.fill(); ctx.fillStyle = PAL.kahveSh; ctx.beginPath(); ctx.ellipse(-10, -66 + (1 - d) * 26, 66, 12, 0, 0, TAU); ctx.fill(); if (o.kopuk ?? 1) for (let i = 0; i < 13; i++) { ctx.fillStyle = i % 3 ? PAL.kopuk : '#e2b780'; ctx.beginPath(); ctx.ellipse((hash(i + 2) - .5) * 120, -70 + (1 - d) * 26 + (hash(i + 9) - .5) * 18, 9 + hash(i) * 9, 4 + hash(i + 5) * 3, 0, 0, TAU); ctx.fill(); } } } });
  });
  ctx.restore();
}
// cezve: bakir, uzun sap sagda (yon:-1 solda). 190 px genis govde; (0,0) govde ortasi. kopuk 0…1 kabarma
function cezve(x, y, s = 1, o = {}) {
  const k = o.kopuk ?? 0, t = o.t || 0; ctx.save(); ctx.translate(x, y); if (o.yon === -1) ctx.scale(-1, 1); ctx.rotate(o.don || 0);
  olcek(s, () => {
    cel(P_seg([74, -56], [420, -128], 28, 22, 9), PAL.ahsap, PAL.ahsapSh, 0, -8); cel(P_seg([66, -54], [150, -72], 34, 32, 6), PAL.bakir, PAL.bakirSh, 0, -8); ink(P_ell(404, -125, 7, 7), '#2a1810', { lw: 2.4 });
    if (k > 0) { const P = [[-70, -70]]; for (let i = 0; i <= 8; i++) { const a = i / 8; P.push([lerp(-72, 72, a), -78 - Math.sin(a * Math.PI) * 78 * k - (i % 2 ? 9 : 0) * k + Math.sin(t * 5 + i * 1.4) * 3 * k]); } P.push([70, -70]); cel(P_smooth(P, .5), PAL.kopuk, '#9a6636', 16, 8, { shade: () => { for (let i = 0; i < 18; i++) { ctx.strokeStyle = rgba('#f0cd98', .8); ctx.lineWidth = 3; ctx.beginPath(); ctx.arc((hash(i) - .5) * 130, -84 - hash(i + 3) * 62 * k + Math.sin(t * 4 + i) * 2, 5 + hash(i + 7) * 8, 0, TAU); ctx.stroke(); } } }); }
    cel(P_smooth([[-74, -84], [-60, -58], [-66, -36], [-98, 24], [-96, 70], [-74, 90], [74, 90], [96, 70], [98, 24], [66, -36], [60, -58], [74, -84]], .34), PAL.bakir, PAL.bakirSh, 46, 0, { shade: () => { ctx.fillStyle = PAL.bakirHi; smooth([[52, -26], [78, 26], [76, 60], [60, 30], [40, -20]], true, .4); ctx.fill(); ctx.fillStyle = rgba('#5a2410', .5); ctx.fillRect(-120, 6, 240, 5); ctx.fillRect(-120, 44, 240, 5); for (let i = -4; i <= 4; i++) { ctx.beginPath(); ctx.arc(i * 24, 27, 5, 0, TAU); ctx.fill(); } } });
    cel(P_ell(0, -84, 76, 13), PAL.bakirHi, PAL.bakir, 6, 0); if (k < .35) { ctx.fillStyle = PAL.kahveSh; ctx.beginPath(); ctx.ellipse(0, -82, 64, 8, 0, 0, TAU); ctx.fill(); }
  });
  ctx.restore();
}
// buyuk gugum (raf/ocak dekoru). 200 px yuksek, taban (x,y)
function gugum(x, y, s = 1, o = {}) { ctx.save(); ctx.translate(x, y); olcek(s, () => { ctx.strokeStyle = OL; ctx.lineWidth = 20; ctx.beginPath(); ctx.arc(62, -112, 48, -1.4, 1.5); ctx.stroke(); ctx.strokeStyle = PAL.bakirSh; ctx.lineWidth = 11; ctx.stroke(); cel(P_smooth([[-64, -110], [-140, -168], [-128, -190], [-52, -140]], .3), PAL.bakir, PAL.bakirSh, 5, -5); cel(P_smooth([[-26, -190], [-30, -156], [-72, -96], [-80, -34], [-58, 0], [58, 0], [80, -34], [72, -96], [30, -156], [26, -190]], .4), PAL.bakir, PAL.bakirSh, 34, 0, { shade: () => { ctx.fillStyle = PAL.bakirHi; smooth([[34, -120], [58, -70], [56, -30], [44, -66]], true, .5); ctx.fill(); ctx.fillStyle = rgba('#5a2410', .5); ctx.fillRect(-90, -58, 180, 5); } }); cel(P_smooth([[-32, -188], [0, -214], [32, -188]], .5), PAL.bakirHi, PAL.bakir, 8, 0); ink(P_ell(0, -214, 8, 8), PAL.altin, { lw: 3 }); }); ctx.restore(); }
// mum (samdanli) taban (x,y), 150 px
function mum(x, y, s, t, o = {}) { ctx.save(); ctx.translate(x, y); olcek(s, () => { if (o.isik !== false) glow(0, -150, 330, PAL.mum, .34 + .04 * Math.sin(t * 7 + x)); cel(P_smooth([[-46, 0], [-30, -14], [-10, -20], [-10, -44], [10, -44], [10, -20], [30, -14], [46, 0]], .3), '#c99a3e', '#8f6620', 14, 0); cel(P_rr(-13, -112, 26, 72, 5), '#f4ead2', '#cdbf9c', 9, 0); line([[0, -112], [1, -122]], 3, OL, false); flame(0, -118, 46, t, x * .01 + 1); }); ctx.restore(); }
// asma fener: (x,y) asildigi nokta
function fener(x, y, s, t, o = {}) { const a = Math.sin(t * 1.3 + x) * .05; ctx.save(); ctx.translate(x, y); ctx.rotate(a); olcek(s, () => { line([[0, 0], [0, 60]], 4, OL, false); if (o.isik !== false) glow(0, 130, o.r || 420, PAL.mum, o.a ?? .4); cel(P_smooth([[-34, 76], [0, 50], [34, 76]], .4), '#6d4a22', '#4a3014', 8, 0); ink(P_smooth([[-34, 78], [-46, 130], [-34, 180], [34, 180], [46, 130], [34, 78]], .4), '#ffd98a', { shade: () => { ctx.fillStyle = '#ffb44e'; ctx.fillRect(-60, 130, 120, 60); glow(0, 134, 60, '#fff2c0', .8); } }); for (const q of [-18, 18]) line([[q, 78], [q * 1.4, 130], [q, 180]], 3.4, OL); cel(P_rr(-36, 178, 72, 14, 5), '#6d4a22', '#4a3014', 8, 0); }); ctx.restore(); }
// para kesesi. 150 px
function kese(x, y, s, o = {}) { ctx.save(); ctx.translate(x, y); ctx.rotate(o.don || 0); olcek(s, () => { cel(P_smooth([[-26, -62], [-70, -10], [-78, 44], [-40, 76], [40, 76], [78, 44], [70, -10], [26, -62]], .5), '#8c3a2c', '#5f231a', 26, 0, { shade: () => { for (const q of [-34, 0, 34]) line([[q * .5, -56], [q * 1.4, 20], [q, 70]], 3, rgba(OL, .3)); } }); cel(P_smooth([[-24, -62], [-46, -96], [-14, -86], [0, -104], [16, -86], [46, -96], [24, -62]], .4), '#a74a38', '#702b20', 10, 0); cel(P_rr(-32, -70, 64, 15, 7), '#e0a93f', '#a87322', 8, 0); if (o.para !== false) for (const [a, b] of [[-44, 74], [-8, 84], [34, 76]]) ink(P_ell(a, b, 21, 10), '#f0c04e', { lw: 3.4 }); }); ctx.restore(); }
// ustura (acik). 260 px, sap solda
function ustura(x, y, s, don = 0) { ctx.save(); ctx.translate(x, y); ctx.rotate(don); olcek(s, () => { cel(P_smooth([[-10, -10], [-150, -30], [-168, -8], [-150, 12], [-8, 14]], .3), '#4a2c1a', '#2f1a0e', 4, -6); cel(P_poly([[-4, -16], [150, -34], [166, -14], [152, 24], [0, 16]]), PAL.celikHi, PAL.celikSh, 0, -14); ink(P_ell(-6, 0, 8, 8), PAL.altin, { lw: 3 }); }); ctx.restore(); }
// cizilmis padisah turasi benzeri susleme (gercek yazi degil). 300 px genis
function tura(x, y, s, col = '#8a1f1f', k = 1) { ctx.save(); ctx.translate(x, y); olcek(s, () => { ctx.strokeStyle = col; ctx.lineCap = 'round'; const L = [[[30, 58], [-90, 72], [-186, 26], [-176, -38], [-92, -68], [6, -40], [92, 2], [196, 34]], [[14, 40], [-70, 46], [-132, 14], [-122, -24], [-62, -40], [20, -12], [100, 24], [178, 54]], [[-12, 44], [-16, -50], [-8, -150]], [[20, 44], [16, -56], [24, -160]], [[52, 44], [48, -50], [56, -146]], [[-8, -150], [22, -120], [6, -84], [30, -46]], [[24, -160], [54, -128], [38, -90], [62, -50]], [[56, -146], [88, -116], [72, -78], [104, -40]], [[-52, 66], [-28, 88], [0, 66], [24, 90], [52, 66], [84, 84]], [[-40, 84], [20, 104], [84, 100]]]; L.forEach((P, i) => { const a = clamp(k * L.length - i); if (a <= 0) return; const n = Math.max(2, Math.ceil(P.length * a)); ctx.lineWidth = i > 1 && i < 5 ? 10 : i > 7 ? 8 : 6.5; smooth(P.slice(0, n), false, .9); ctx.stroke(); }); ctx.fillStyle = '#2f6fae'; for (const [a, b] of [[-92, 4], [-60, 10], [128, 12]]) { ctx.beginPath(); ctx.arc(a, b, 6, 0, TAU); ctx.fill(); } }); ctx.restore(); }
// yazi satiri benzeri cizgiler (okunmaz, kufi/divani havasinda)
function satir(x0, x1, y, seed, col = '#3a2412', w = 5) { ctx.strokeStyle = col; ctx.lineCap = 'round'; ctx.lineWidth = w; let x = x1; ctx.beginPath(); ctx.moveTo(x, y); let i = 0; while (x > x0) { const h = hash(seed * 13 + i++), dx = 16 + h * 26; ctx.quadraticCurveTo(x - dx * .5, y + (h - .45) * 30, x - dx, y - (hash(i + seed) - .5) * 6); x -= dx; if (h > .72) { ctx.stroke(); x -= 13; ctx.beginPath(); ctx.moveTo(x, y); } } ctx.stroke(); for (let j = 0; j < (x1 - x0) / 46; j++) { ctx.fillStyle = col; ctx.beginPath(); ctx.arc(x0 + hash(seed + j * 3) * (x1 - x0), y + (hash(j + seed * 2) > .5 ? -16 : 15), w * .62, 0, TAU); ctx.fill(); } }
// ahsap tabela, zincirle asili. (x,y) ust orta. alt: kucuk satir
function tabela(s, x, y, w, o = {}) { const h = o.h || w * .3, a = (o.sal ?? 0); ctx.save(); ctx.translate(x, y); ctx.rotate(a); if (o.zincir !== false) for (const q of [-w * .36, w * .36]) { ctx.strokeStyle = OL; ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(q, -44); ctx.lineTo(q, 8); ctx.stroke(); ctx.strokeStyle = '#8d8279'; ctx.lineWidth = 3.4; ctx.setLineDash([9, 6]); ctx.stroke(); ctx.setLineDash([]); }
  cel(P_rr(-w / 2, 0, w, h, 12), o.col || PAL.ahsapHi, o.sh || PAL.ahsap, 0, -h * .16, { shade: () => { for (let i = 0; i < 6; i++) line([[-w / 2 + 14, h * (.14 + i * .15)], [0, h * (.12 + i * .155)], [w / 2 - 14, h * (.15 + i * .148)]], 2.2, rgba(OL, .22)); if (o.eski) { ctx.globalAlpha = .55; txt(o.eski, 0, h * .27, { font: `900 ${h * .40}px Slab`, fill: '#2a160b' }); ctx.globalAlpha = 1; } } });
  for (const q of [-1, 1]) for (const r of [.16, .84]) ink(P_ell(q * (w / 2 - 18), h * r, 5, 5), '#8d8279', { lw: 2.4 }); if (o.eski) for (let i = 0; i < 6; i++) { const X = (i - 2.5) * h * .30, L = h * (.10 + .16 * hash(i + 3)); ctx.lineCap = 'round'; for (const [q, cc] of [[h * .10, OL], [h * .045, '#fdf2d8']]) { ctx.strokeStyle = cc; ctx.lineWidth = q; ctx.beginPath(); ctx.moveTo(X, h * .78); ctx.lineTo(X, h * .84 + L); ctx.stroke(); } }
  txt(s, 0, h * (o.eski ? .66 : o.alt ? .42 : .54), { font: `900 ${o.size || h * (o.eski ? .44 : .5)}px Slab`, fill: o.yazi || '#fdf2d8', stroke: OL, sw: h * .09 }); if (o.alt) txt(o.alt, 0, h * .8, { font: `800 ${h * .19}px Round`, fill: '#fdf2d8' }); ctx.restore(); }
// kagit belge (hafif kivrik kenar, golgeli): icini ic(w,h) cizer, orijin sol ust. don radyan
function belge(x, y, w, h, don, ic, o = {}) { ctx.save(); ctx.translate(x, y); ctx.rotate(don || 0); ctx.fillStyle = 'rgba(0,0,0,.35)'; ctx.fillRect(-w / 2 + 14, -h / 2 + 18, w, h); const P = [], n = 9; for (let i = 0; i <= n; i++) P.push([-w / 2 + i / n * w, -h / 2 + (hash(i + (o.seed || 1)) - .5) * 9]); for (let i = 1; i <= n; i++) P.push([w / 2 + (hash(i + 20) - .5) * 9, -h / 2 + i / n * h]); for (let i = 1; i <= n; i++) P.push([w / 2 - i / n * w, h / 2 + (hash(i + 40) - .5) * 9]); for (let i = 1; i < n; i++) P.push([-w / 2 + (hash(i + 60) - .5) * 9, h / 2 - i / n * h]);
  ink(P_poly(P), o.col || '#f0e2c0', { shade: () => { ctx.fillStyle = rgba('#b98f52', .16); for (let i = 0; i < 6; i++) { ctx.beginPath(); ctx.ellipse((hash(i) - .5) * w, (hash(i + 5) - .5) * h, 60 + hash(i + 8) * 90, 40 + hash(i + 3) * 60, i, 0, TAU); ctx.fill(); } ctx.fillStyle = rgba('#8a5f2c', .12); ctx.fillRect(-w / 2, h / 2 - 40, w, 40); ctx.save(); ctx.translate(-w / 2, -h / 2); ic(w, h); ctx.restore(); } }); ctx.restore(); }
// ortak kadraj ornegi: kahveci filminde yuzuk c17'de ve c51–c53'te ayni yerde durur, izleyici iki eli karsilastirir
const YUZUK_KADRAJ = { x: 876, y: 619, s: 2.9, don: 0 };
