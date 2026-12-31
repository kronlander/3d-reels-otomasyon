// a1_vurus.js : kancanin vurus listesi + kisa cekimleri (c59 cizmeler, c60 teber, c61 kacis yuzu, c63 kese, c64 goz, c65 esikte)
// ── VURUS ───────────────────────────────────────────────────────────────────────────────────
// [an (sn), sarsinti px, isik 0…1, sure sn, isik rengi]. Dosyanin sonundaki herKare her kareden sonra vurusIsle(t, VURUS) cagirir (src/vurus.js).
// Bir saniyede ucten fazla guclu parlama yok (isiga duyarli izleyici).
const VURUS = [
  [0, 0, .62, .26, '#ffe9c4'],                                              // karakter isigin icinden gelir
  [.76, 34, .40, .44, '#ffe6bd'],                                           // KAHVECI cakilir
  [1.70, 20, .07, .20, '#cfd6ff'], [1.93, 28, .09, .22, '#cfd6ff'],         // cizmeler
  [2.24, 50, .36, .30, '#ffe0b0'],                                          // teber
  [2.72, 24, .16, .26, '#ffe6bd'], [3.48, 36, .30, .34, '#ffd9b0'],         // fincan, damga
  [4.70, 24, .10, .13, '#cfd6ff'],                                          // dama inis
  [5.54, 32, .24, .34, '#ffe6bd'],                                          // tabela
  [7.42, 28, .20, .30, '#ffe6bd'],                                          // kese
  [8.11, 20, .06, .15, '#ffe6bd'], [8.30, 24, .07, .15, '#ffe6bd'], [8.49, 38, .24, .32, '#ffe6bd'],   // kapi
  [9.12, 46, .34, .38, '#cfd8ff'],                                          // kapi ardina kadar acilir
  [10.32, 14, .03, .20, '#cfd8ff'], [10.62, 20, .05, .16, '#cfd8ff'],       // iki agir adim
  [11.86, 46, .42, .46, '#ffe6bd'], [12.34, 18, .08, .30, '#ffe6bd'],       // IV. MURAD, duvardaki kavuk
];
// Darbe halkasi, parcalar, toz bulutu ve ad cakmasi (vurHalka, parcala, bulut, cakAd): src/kanca.js

// ── c59 : cizmeler. Kol geliyor ─────────────────────────────────────────────────────────────
function a1_cizme(x, y, s, o = {}) {   // onden-yandan cizme; (x,y) taban ortasi, s 1 = 300 px uzun ayak
  ctx.save(); ctx.translate(x, y); olcek(s, () => { const q = o.ez || 0; ctx.scale(1 + .08 * q, 1 - .10 * q);
    cel(P_smooth([[-34, -300], [-118, -420], [-150, -900], [-150, -1700], [190, -1700], [190, -900], [160, -420], [92, -300], [30, -276]], .4), '#2e4a78', '#1a2b4c', 46, 0, { shade: () => { for (const [a, b] of [[-70, -100], [-10, -20], [50, 76], [110, 140]]) line([[a, -300], [b, -600], [b, -1600]], 6, rgba(OL, .35)); } });
    cel(P_smooth([[-62, -330], [-52, -120], [-88, -70], [-190, -36], [-206, -6], [-196, 10], [100, 10], [112, -20], [100, -160], [112, -330], [26, -346]], .34), '#b8342a', '#741a17', 40, -6, { shade: () => { line([[-66, -128], [10, -110], [104, -140]], 5, rgba(OL, .4)); line([[-60, -200], [16, -186], [104, -214]], 5, rgba(OL, .3)); ctx.fillStyle = '#e0a93f'; ctx.fillRect(-90, -346, 230, 34); ctx.fillStyle = 'rgba(255,190,140,.35)'; smooth([[-160, -36], [-90, -60], [-60, -92], [-46, -80], [-80, -40], [-150, -18]], true, .5); ctx.fill(); } });
    cel(P_smooth([[-210, 2], [-204, 24], [104, 24], [116, 0], [100, 8], [-196, 8]], .3), '#3a2015', '#22110b', 0, 4);
  }); ctx.restore();
}
function c59(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 960, y: 560, s: 1.04, r: .03 }, { x: 930, y: 580, s: 1.12, r: .012 }), V = [.10, .33];
  bulanik(8, () => cam(c, () => { sokak(c, t, 'gece', { kacis: [1080, 470], ay: [1380, 170, 90], fener: false }); ctx.fillStyle = 'rgba(8,8,34,.35)'; ctx.fillRect(-400, -300, 2800, 1800); glow(520, 380, 900, '#ff8a2e', .75); glow(1500, 460, 640, '#ff9a3a', .45); }));
  cam(c, () => {
    ctx.fillStyle = vgrad(690, 1300, [[0, '#262a54'], [1, '#121430']]); ctx.fillRect(-400, 720, 2800, 700);
    for (let r = 0; r < 5; r++) for (let q = -3; q < 13; q++) { const y = 752 + r * r * 21 + r * 26, w = 92 + r * 34, x = q * w * 2.08 + (r % 2) * w - 80, z = V.reduce((s, v) => s + (lt >= v ? Math.exp(-(lt - v) * 16) * 9 * hash(q * 5 + r) : 0), 0); cel(P_ell(x, y - z, w * .95, 17 + r * 7), mixc('#4a5088', '#30345f', hash(q * 3 + r)), '#1c1f42', -8, -5, { lw: 4 }); ctx.fillStyle = rgba('#ffb060', .10 + .16 * hash(q + r * 9)); ctx.beginPath(); ctx.ellipse(x - w * .3, y - 7 - r * 2 - z, w * .4, 4 + r, 0, 0, TAU); ctx.fill(); }
    const ayak = (x, y, s, v, kim) => { const u = lt - v, dus = u < 0 ? clamp(-u / .16) : 0, yy = y - 860 * s * dus * dus; golge(x - 40 * s, y + 16, 210 * s * (1 - .5 * dus), .55); isik({ ton: '#a294c4', a: .5, rim: '#ffa03c', yon: [-1, -.4], w: 11, hale: .8, rim2: '#a9bbff', yon2: [1, -.4], w2: 5 }, () => a1_cizme(x, yy, s, { ez: u >= 0 ? Math.exp(-u * 13) : 0 })); };
    ayak(430, 860, .86, V[0] - .03); ayak(1560, 850, .82, V[0] + .02); bulut(400, 874, 250, (lt - V[0]) / .44, { col: '#8f96cc' }); bulut(1535, 862, 230, (lt - V[0] - .03) / .44, { col: '#8f96cc' });
    ayak(1040, 968, 1.36, V[1]); vurHalka(990, 972, 520, lt - V[1], { yas: .20, w: 20, col: '#ffd9a6' }); bulut(980, 990, 430, (lt - V[1]) / .5, { col: '#a3a9dc', n: 13 });
    parcala(960, 960, 12, lt - V[1], { cols: ['#6a70a8', '#4a5088', '#8f95c8'], hiz: 760, boy: 17, seed: 3, yay: 420 }); parcala(420, 850, 7, lt - V[0], { cols: ['#6a70a8', '#4a5088', '#8f95c8'], hiz: 560, boy: 13, seed: 8, yay: 240 });
  });
  specks(59, 34, t, 'ember', { speed: -160 }); finish(t, { vig: .6 });
}

// ── c60 : teber tezgaha iner ────────────────────────────────────────────────────────────────
function a1_teber() {   // (0,0) agzin orta alti (kesen uc asagi). Sap yukari saga uzar
  cel(P_seg([96, -330], [96, -1500], 40, 36, 8), '#7a4a2b', '#4a2a17', 12, 0); cel(P_rr(40, -430, 112, 210, 14), '#5b5a63', '#35343c', 24, 0); for (const y of [-400, -330, -260]) ink(P_ell(96, y, 10, 10), '#a9a8b4', { lw: 3 });
  cel(P_smooth([[60, -400], [-20, -390], [-150, -300], [-300, -210], [-420, -80], [-330, -26], [-160, 6], [0, 14], [160, 4], [330, -34], [410, -96], [280, -200], [170, -270], [140, -300], [60, -250]], .3), '#b9c0cf', '#747b8f', 0, -70, { shade: () => { ctx.fillStyle = '#eef2fb'; smooth([[-420, -84], [-300, -52], [-140, -28], [0, -20], [150, -28], [320, -62], [410, -100], [420, 40], [-430, 40]], true, .4); ctx.fill(); ctx.strokeStyle = rgba(OL, .35); ctx.lineWidth = 5; smooth([[-380, -100], [-260, -70], [0, -40], [250, -76], [380, -116]], false, .5); ctx.stroke(); ctx.fillStyle = '#c99a3e'; for (const [x, y] of [[-90, -190], [30, -170], [150, -190]]) { ctx.beginPath(); for (let i = 0; i < 8; i++) { const a = i / 8 * TAU, r = i % 2 ? 13 : 32; ctx.lineTo(x + Math.cos(a) * r, y + Math.sin(a) * r); } ctx.fill(); } } });
}
function c60(lt, dur, t) {
  const HIT = .16, h = lt - HIT, c = camGlide(lt / dur, { x: 950, y: 560, s: 1.05, r: -.03 }, { x: 965, y: 580, s: 1.16, r: -.018 }), k = clamp(lt / HIT), Y = 700;
  bulanik(11, () => cam({ x: 900, y: 470, s: 1.25 }, () => { dukkan({ x: 900, y: 470 }, t, { mod: 'kahve', isik: 'gece' }); ctx.fillStyle = 'rgba(20,6,10,.32)'; ctx.fillRect(-300, -300, 2600, 1800); }));
  cam(c, () => {
    glow(420, 520, 900, '#ff7a22', .55); a1_tezgah(610);
    const zip = i => h > 0 ? Math.max(0, Math.sin(Math.min(Math.PI, h * (10 + i * 1.3)))) * (120 + 60 * hash(i)) : 0;
    for (const [x, y, s, i] of [[300, 640, .92, 1], [560, 630, .86, 2], [1420, 632, .86, 3], [1690, 645, .95, 4]]) { const z = zip(i); golge(x, y + 74 * s, 78 * s, .45); isik({ ...ISIK.ocak, yon: [-1, -.1], w: 6, a: .4 }, () => fincan(x + (h > 0 ? (x - 960) * .25 * h : 0), y - z, s, { don: h > 0 ? (x < 960 ? -1 : 1) * Math.min(.5, h * 2.4) : 0 })); if (h > 0) for (let j = 0; j < 4; j++) { const u = h, px = x + (hash(i * 7 + j) - .5) * 520 * u, py = y - 90 - (560 + 260 * hash(i + j * 3)) * u + 2100 * u * u; cel(P_ell(px, py, 9 + 6 * hash(j + i), 12 + 6 * hash(j)), '#6b3a1f', '#3f1f10', 4, -3, { lw: 3 }); } }
    // teber
    const ty = lerp(-420, Y + 30, k * k), ta = lerp(-.62, -.10, k * k) + (h > 0 ? Math.sin(h * 90) * .028 * Math.exp(-h * 11) : 0);
    if (h < 0) for (let i = 3; i > 0; i--) { const kk = clamp(k - i * .10); ctx.save(); ctx.globalAlpha = .13; ctx.translate(lerp(1180, 960, kk * kk), lerp(-420, Y + 30, kk * kk)); ctx.rotate(lerp(-.62, -.10, kk * kk)); ctx.scale(1.12, 1.12); ctx.fillStyle = '#eef2fb'; smooth([[-420, -84], [0, 14], [410, -96], [140, -300], [-20, -390]], true, .3); ctx.fill(); ctx.restore(); }
    ctx.save(); if (h >= 0) { ctx.beginPath(); ctx.rect(-600, -900, 3200, 900 + Y - 6); ctx.clip(); } isik({ ton: '#c9b2c8', a: .35, rim: '#ffb35a', yon: [-1, -.3], w: 9, hale: .7, rim2: '#a9bbff', yon2: [1, -.5], w2: 5 }, () => { ctx.translate(lerp(1180, 960, k * k), ty); ctx.rotate(ta); olcek(1.12, () => a1_teber()); }); ctx.restore();
    if (h >= 0) { // yarik + catlaklar
      const e = eo(h / .10); ink(P_smooth([[960 - 430 * e, Y - 8], [820, Y - 20], [960, Y - 16], [1110, Y - 20], [960 + 420 * e, Y - 6], [1090, Y + 22], [950, Y + 34], [800, Y + 20]], .3), '#1a0a06', { lw: 5 });
      for (const [a, L, s] of [[2.75, 420, 1], [2.2, 330, 2], [1.75, 300, 3], [1.35, 320, 4], [.92, 340, 5], [.38, 440, 6]]) { const P = [[960 + Math.cos(a) * 60, Y + 20 + Math.sin(a) * 14]]; for (let i = 1; i < 6; i++) P.push([960 + Math.cos(a + (hash(s * 7 + i) - .5) * .5) * L * e * i / 5, Y + 20 + Math.sin(a) * L * .72 * e * i / 5]); taper(P, 17, '#1a0a06', [.05, .8]); }
      vurHalka(960, Y, 620, h, { yas: .34, w: 28, n: 20 }); parcala(960, Y - 10, 22, h, { hiz: 1250, boy: 21, uzun: 2.1, en: 1.2, seed: 11, yay: 560 }); for (const q of [-1, 1]) bulut(960 + q * 400, Y + 26, 170, h / .42, { col: '#d9b58a', n: 7 });
    }
  });
  specks(60, 36, t, 'ember', { speed: -190 }); finish(t, { vig: .55 });
}

// ── c61 : kacarken arkasina bakan yuz ───────────────────────────────────────────────────────
function c61(lt, dur, t) {
  const c = { x: 960 + 26 * Math.sin(lt * 9), y: 545, s: lerp(1.05, 1.16, lt / dur), r: .035 + .012 * Math.sin(lt * 20) }, adim = Math.abs(Math.sin(lt * 14.6)), X = lerp(1130, 1040, lt / dur), Y = 800 - adim * 46, don = lt > .15;
  bulanik(12, () => { const cc = { x: 900, y: 540, s: 1.18 + lt * .7 }; cam(cc, () => { sokak(cc, t, 'gece', { kacis: [700, 520], ay: [930, 250, 120], fener: false }); glow(560, 620, 760, '#ff8a2e', .8); }); });
  const L = layer('a1dv'), g = L.getContext('2d'); g.setTransform(ctx.getTransform()); withCtx(g, () => cam(c, () => { for (const [i, x, y, s] of [[1, 520, 640, 1.15], [0, 250, 700, 1.5], [2, 730, 610, .95]]) a1_devriye(x + lt * 90, y - Math.abs(Math.sin(lt * 13 + i * 1.7)) * 34, s * (1 + lt * .35), t, i); })); ctx.save(); baseT(); ctx.filter = `blur(${2.6 * SC}px)`; ctx.drawImage(L, 0, 0, W, H); ctx.restore();
  cam(c, () => {
    isik({ ton: '#9a90c0', a: .56, rim: '#ff9a3a', yon: [-1, -.15], w: 14, hale: .95, rim2: '#a9bbff', yon2: [1, -.6], w2: 6 }, () => a1_portre({ kim: 'sen', x: X, y: Y, s: 1.42, t, don: .09 + .03 * Math.sin(lt * 14.6), basYon: don ? -1 : 1, fx: don ? lerp(-1.6, .1, eo((lt - .15) / .10)) : lerp(.4, -1.8, clamp(lt / .15)), basX: don ? -14 : 0, basY: 6 * adim, egik: don ? -.10 : .05, kas: -1, bak: don ? [.95, .05] : [.4, 0], kirp: 0, saskin: true, agiz: 'acik', ac: .6 }));
    isik({ ...ISIK.geceMum, yon: [-1, -.2], w: 9 }, () => { ctx.save(); ctx.translate(X + 40, Y + 330); ctx.rotate(.10 + .05 * Math.sin(lt * 14.6)); gugum(0, 0, 1.75); el({ x: 96, y: -60, s: 1.02, don: -1.0, poz: 'yumruk', kim: 'sen', kol: 640 }); ctx.restore(); });
    for (let i = 0; i < 7; i++) { const u = (lt * 2.6 + hash(i)) % 1; ctx.fillStyle = '#4a2412'; ctx.beginPath(); ctx.ellipse(X + 170 + u * 420, Y + 60 - 150 * u + 420 * u * u + 40 * hash(i + 4), 9 * (1 - u * .4), 13 * (1 - u * .4), .8, 0, TAU); ctx.fill(); }
  });
  ctx.save(); baseT(); ctx.lineCap = 'round'; for (let i = 0; i < 16; i++) { const y = 60 + hash(i + 2) * 960, x = ((hash(i + 9) * 2400 + lt * (3600 + 1500 * hash(i))) % 2600) - 300; ctx.strokeStyle = `rgba(255,214,160,${.10 + .20 * hash(i + 5)})`; ctx.lineWidth = 3 + 5 * hash(i + 6); ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + 260 + 260 * hash(i + 1), y - 10); ctx.stroke(); } ctx.restore();
  specks(61, 34, t, 'ember', { speed: -120 }); finish(t, { vig: .58 });
}

// ── c63 : kese tezgaha iner ─────────────────────────────────────────────────────────────────
const a1_akce = (x, y, r, b, a) => { ctx.save(); ctx.translate(x, y); ctx.rotate(a); cel(P_ell(0, 0, r, r * b), '#dfe3ea', '#8d93a3', 4, -4, { lw: 3.2, shade: () => { ctx.strokeStyle = 'rgba(70,74,92,.55)'; ctx.lineWidth = 2.4; ctx.beginPath(); ctx.ellipse(0, 0, r * .68, r * .68 * b, 0, 0, TAU); ctx.stroke(); } }); ctx.restore(); };
function c63(lt, dur, t) {
  const HIT = .16, h = lt - HIT, k = clamp(lt / HIT), c = camGlide(lt / dur, { x: 985, y: 545, s: 1.05, r: .022 }, { x: 960, y: 560, s: 1.17, r: .010 }), X = 1180, Y = 690;
  bulanik(12, () => cam({ x: 960, y: 480, s: 1.35 }, () => dukkan({ x: 960, y: 480 }, t, { mod: 'berber', isik: 'gece' })));
  cam(c, () => {
    glow(420, 420, 900, '#ff9a4a', .5); a1_tezgah(560); glow(760, 760, 800, '#ffb45a', .3);
    // fincan muşteriye itilir
    const fx = lerp(330, 640, eo((lt - .02) / .40)); golge(fx - 10, 872, 190, .5); isik({ ...ISIK.mum, yon: [-1, -.3], a: .35, w: 8 }, () => a1_fincan(fx, 720, 1.75, t, { titre: h > 0 ? Math.sin(t * 60) * Math.exp(-h * 7) * 5 : 0, halka: h > 0 ? [h / .4, (h - .12) / .4] : [] })); buhar(fx, 560, 330, t, .5, { n: 3, w: 62 });
    isik({ ...ISIK.mum, yon: [-1, -.4], a: .4, w: 8 }, () => el({ x: fx - 210, y: 760, s: 1.3, yon: -1, don: -1.30, poz: 'yumruk', kim: 'sen', kol: 900 }));
    // kese yukaridan iner, akceler sacilir
    const yy = lerp(-260, Y, k * k), ez = h > 0 ? Math.exp(-h * 12) * Math.cos(h * 34) : 0; golge(X, Y + 172, 230 * (.4 + .6 * k), .5 * k);
    for (let i = 0; i < 15; i++) if (h > 0) { const sg = i % 3 ? 1 : -1, v = 60 + i / 14 * 640 + 90 * hash(i + 1), T = .24 + .22 * hash(i + 6), u = clamp(h / T), px = X + sg * (70 + v * .72 * eo(u)) * (sg < 0 ? .46 : 1), ye = Y + 130 + 170 * (hash(i + 8) - .25), py = lerp(Y + 60, ye, u) - Math.sin(Math.PI * u) * (150 + 260 * hash(i + 2)); if (u >= 1) golge(px, py + 10, 30, .4); a1_akce(px, py, 27, u < 1 ? .35 + .6 * Math.abs(Math.sin(h * 26 + i)) : .46, u < 1 ? h * 9 + i : (hash(i) - .5) * .4); }
    isik({ ton: '#ffc79a', a: .35, rim: '#ffb35a', yon: [-1, -.3], w: 9, hale: .6 }, () => { ctx.save(); ctx.translate(X, yy + 150); ctx.scale(1 + .16 * ez, 1 - .20 * ez); ctx.translate(0, -150); kese(0, 0, 2.25, { don: lerp(-.5, .04, k), para: false }); ctx.restore(); });
    if (h < .34) { const cek = clamp(h / .30); isik({ ...ISIK.mum, yon: [-1, -.3], a: .4, w: 7 }, () => el({ x: X + 60 + 260 * eio(cek), y: yy - 235 - 520 * eio(cek), s: 1.28, don: 2.72, poz: h < .05 ? 'yumruk' : 'uzat', kim: 'baba', yen: ['#6f8f3c', '#465f24'], kol: 1100 })); }
    vurHalka(X, Y + 150, 460, h, { yas: .26, w: 22, n: 18 }); bulut(X, Y + 186, 300, h / .42, { col: '#d9b58a', n: 11 });
  });
  specks(63, 26, t, 'ember'); finish(t);
}

// ── c64 : gozler ────────────────────────────────────────────────────────────────────────────
function c64(lt, dur, t) {
  const s = lerp(3.0, 3.45, lt / dur), kor = ss(.05, .16, lt), tit = Math.sin(t * 44) * 2.2 * kor, c = { x: 960, y: 540, s: 1, r: lerp(-.03, -.012, lt / dur) };
  bulanik(20, () => cam({ x: 900, y: 460, s: 1.9 }, () => { dukkan({ x: 900, y: 460 }, t, { mod: 'berber', isik: 'gece' }); ctx.fillStyle = 'rgba(10,8,26,.45)'; ctx.fillRect(-300, -300, 2600, 1800); }));
  cam(c, () => {
    isik({ ton: lt < .1 ? '#ffb27a' : '#a99cc8', a: .52, rim: '#b9c8ff', yon: [1, -.15], w: 16, hale: .8, rim2: '#ff9a3a', yon2: [-1, .1], w2: 11 }, () => portre({ kim: 'sen', x: 960 - 34 * s + tit, y: 548 + 240 * s, s, t: t * 1.2, faz: 2, fx: -1.15, egik: .02, kas: lerp(.1, -1, kor), bak: [lerp(-.2, .55, kor), lerp(.2, -.12, kor)], kirp: lt < .08 ? .55 : 0, saskin: lt > .09, agiz: 'acik', ac: .35 }));
    glow(1920, 420, 1000, '#9fb2ff', .30 * kor); glow(120, 900, 900, '#ff9a3a', .22 + .06 * Math.sin(t * 13));
  });
  ctx.save(); baseT(); for (const [a, b] of [[0, 250], [H, H - 250]]) { const g = ctx.createLinearGradient(0, a, 0, b); g.addColorStop(0, 'rgba(6,3,8,.96)'); g.addColorStop(1, 'rgba(6,3,8,0)'); ctx.fillStyle = g; ctx.fillRect(0, Math.min(a, b), W, 250); } ctx.restore();
  specks(64, 18, t, 'dust', { col: '#c4d0ff' }); finish(t, { vig: .66 });
}
// ── c65 : esikte, iki agir adim ─────────────────────────────────────────────────────────────
function c65(lt, dur, t) { a1_kapi(lt + 1.28, 1.82, t, { yakin: lt }); }

// ── c09 : zaman geri akar: once kancanin sahneleri tersten, sonra kahve cezveye geri doner ─
const A1_GERI = [[8, 2.15, 2.32], [7, .55, .72], [5, .50, .53], [4, .95, 1.9], [60, .30, .43], [1, 1.35, 1.6]];
function c09(lt, dur, t) {
  const N = A1_GERI.length, D = .1, SON = N * D;
  if (lt < SON - 1e-4) { const i = Math.min(N - 1, Math.floor(lt / D + .02)), u = lt - i * D, [no, b, d] = A1_GERI[i], bt = CUT[PLAN.findIndex(p => p[0] === no)] + b; ctx.save(); cekimFn(no)(b - u * 3.2, d, bt - u * 3.2); ctx.restore(); baseT(); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'; ctx.filter = 'none'; SCL = 1; LWK = 1;
    const sm = layer('a1iz'); sm.getContext('2d').drawImage(cv, 0, 0); ctx.save(); for (let q = 1; q <= 18; q++) { ctx.globalAlpha = .13 * (1 - q / 20); ctx.drawImage(sm, 0, -q * 5, W, H); } ctx.globalAlpha = .34; ctx.globalCompositeOperation = 'multiply'; ctx.fillStyle = '#ffca86'; ctx.fillRect(0, 0, W, H); ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1;
    for (let q = 0; q < 26; q++) { const v = (hash(q) + lt * (2.4 + hash(q + 5))) % 1, x = hash(q + 9) * W, y = lerp(H + 60, -60, v), r = 5 + 11 * hash(q + 2); ctx.fillStyle = rgba('#4a2412', .85); ctx.beginPath(); ctx.ellipse(x, y, r * .7, r * 2.2, 0, 0, TAU); ctx.fill(); ctx.fillStyle = 'rgba(255,206,140,.7)'; ctx.beginPath(); ctx.ellipse(x + r * .2, y - r * .4, r * .16, r * .9, 0, 0, TAU); ctx.fill(); } ctx.restore();
  } else a1_geriKahve(lerp(.36, .98, (lt - SON) / (dur - SON)), .98, t);
}

// main.js her kareden sonra çağırır: vuruşlar yalnız kancada (ilk 15 sn)
function herKare(t) { if (t < 15) vurusIsle(t, VURUS); }
