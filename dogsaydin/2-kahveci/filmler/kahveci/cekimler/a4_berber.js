// a4_berber : c35–c47 (51.9–70.0 sn). Once sahte berberin komedisi ve parola, c41'den sonra gece: padisah kilik degistirir, kapi calar, yabanci parolayi soyler.
// ── yardimcilar ─────────────────────────────────────────────────────────────────────────────
const a4_w = (i, lt, t) => kel(i) - (t - lt);                                  // i. kelimenin cekim icindeki saniyesi
const a4_ek = (c, x, y) => [W / 2 + (x - c.x) * c.s, H / 2 + (y - c.y) * c.s];     // dunya → ekran (r = 0)
// kelligi hak etmis musteriler: kitteki yuzler, sakalsiz, sapkasiz (yalniz bu dosyada kullanilir)
Object.assign(PORTRE, {
  a4_kel1: { ten: ['#dba377', '#b3784f', '#f0c79c'], sac: '#2a1c15', biyik: 'yok', sakal: 'yok', basi: 'kel', giy: 'cepken', renk: ['#a8642c', '#75421a'], goz: '#4a2c18', kas: 17 },
  a4_kel2: { ten: ['#e2ae84', '#bb825a', '#f6d0ab'], sac: '#5e3f26', biyik: 'ince', sakal: 'yok', basi: 'kel', giy: 'cubbe', renk: ['#5a4a86', '#3c3060'], goz: '#5a3c1e', kas: 12, tombul: 1 },
  a4_kel3: { ten: ['#c98f62', '#9b633d', '#dda97b'], sac: '#8b8078', biyik: 'dolgun', sakal: 'yok', basi: 'kel', giy: 'cepken', renk: ['#3f6d52', '#284a37'], goz: '#33210f', kas: 18, yasli: 1 },
  a4_kel4: { ten: ['#d8a076', '#ae754c', '#eab98d'], sac: '#3a2a20', biyik: 'yok', sakal: 'yok', basi: 'kel', giy: 'cubbe', renk: ['#8d4a2c', '#5f2e18'], goz: '#4a3018', kas: 14 },
});
Object.assign(KISI, {
  a4_k1: { ...KISI.hasan, biyik: 'yok', renk: ['#a8642c', '#75421a'], gen: 1 }, a4_k2: { ...KISI.esnaf1, sakal: 'yok', biyik: 'ince', kask: 'kel' }, a4_k3: { ...KISI.esnaf2, sakal: 'yok', kask: 'kel' }, a4_k4: { ...KISI.esnaf4, sakal: 'yok', biyik: 'yok', kask: 'kel' }, a4_k5: { ...KISI.esnaf3, biyik: 'yok', kask: 'kel' },
});
const a4_isik = isik2;                                                         // cercevede parlak cizgi birakmayan isik (src/isik.js)
// portrenin kafa uzayi: portre'nin on: kancasinda kafayla birlikte donen ek cizimler icin
function a4_kafa(o, fn) { const br = Math.sin((o.t || 0) * 1.9 + (o.faz || 0)); ctx.save(); ctx.translate(6, -40 + br * 3.2); ctx.rotate((o.egik || 0) + br * .006); ctx.translate(-6, 40); fn(); ctx.restore(); }
// fal tasi gibi gozler (kitin saskin'i kucuk kaliyor). k 0…1 acilma, bak [dx,dy], damar: kahve fazla kacti
function a4_iriGoz(o, k, bak, goz = '#4a2c18', damar = 0) {
  if (k <= 0) return; a4_kafa(o, () => { for (const [cx, w, sg] of [[-24 + (o.fx || 0) * 13, 42, -1], [86 + (o.fx || 0) * 10, 31, 1]]) { const h = lerp(15, 27, k), cy = -237, al = P_smooth([[-w, 3], [-w * .62, -h * .78], [w * .1, -h], [w * .78, -h * .66], [w, 1], [w * .6, h * .72], [-w * .1, h * .86], [-w * .7, h * .6]], .5);
    ctx.save(); ctx.translate(cx, cy); ink(al, '#fbf4e8', { lw: 3.4, shade: () => { const ix = bak[0] * w * .46, iy = bak[1] * h * .4; if (damar) for (let i = 0; i < 6; i++) { const a = i / 6 * TAU + .4; line([[Math.cos(a) * w, Math.sin(a) * h * .9], [Math.cos(a + .2) * w * .72, Math.sin(a + .2) * h * .62], [Math.cos(a) * w * .5, Math.sin(a) * h * .5]], 1.8, rgba('#c8402e', .7 * damar)); }
      ctx.fillStyle = goz; ctx.beginPath(); ctx.arc(ix, iy, 10, 0, TAU); ctx.fill(); ctx.fillStyle = '#0e0705'; ctx.beginPath(); ctx.arc(ix, iy, damar ? 3.6 : 5, 0, TAU); ctx.fill(); ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(ix + 4, iy - 4, 3.2, 0, TAU); ctx.fill(); ctx.fillStyle = 'rgba(60,24,12,.22)'; ctx.fillRect(-w - 4, -h - 4, 2 * w + 8, 8); } });
    ctx.strokeStyle = OL; ctx.lineCap = 'round'; ctx.lineWidth = 5.6 * LWK; ctx.beginPath(); ctx.moveTo(-w - 1, 2); ctx.quadraticCurveTo(-w * .7, -h * 1.02, w * .1, -h - 1); ctx.quadraticCurveTo(w * .8, -h * .9, w + 1, 0); ctx.stroke(); ctx.restore(); } });
}
// renk ortusu (sabah / ogle / aksam)
function a4_ortu(col, a, mode = 'multiply') { ctx.save(); baseT(); ctx.globalCompositeOperation = mode; ctx.globalAlpha = a; ctx.fillStyle = col; ctx.fillRect(0, 0, W, H); ctx.restore(); }
// yabanci: karanlik kukuletali bust. golge 0…1 yuzun karanligi; on: govde uzayinda ek cizim
function a4_yabanci(o) { const g0 = KUK.golge; KUK.golge = o.golge ?? 1; portre({ kim: 'murad', giy: 'pelerin', basi: 'kukulet', renk: KUK.col, yon: -1, ...o }); KUK.golge = g0; }
// tarak (elin ustunde, yatay)
function a4_tarak() { ctx.save(); ctx.translate(96, -34); ctx.rotate(.06); for (let i = 0; i < 13; i++) cel(P_rr(-86 + i * 14, 4, 8, 40, 3), '#c99a5a', '#96683a', 3, 0, { lw: 2.6 }); cel(P_rr(-96, -16, 196, 26, 10), '#d9ab68', '#a87a42', 0, -7); ctx.restore(); }
// kor parcasi
function a4_kor(x, y, r, i, t) { const n = 9, P = [], p = .5 + .5 * Math.sin(t * (2.2 + hash(i)) + i * 1.9), ic = q => [lerp(x, q[0], .5) + r * .1, lerp(y, q[1], .5) + r * .16]; for (let j = 0; j < n; j++) { const a = j / n * TAU + hash(i) * 3, q = r * (.74 + .36 * hash(i * 7 + j)); P.push([x + Math.cos(a) * q * 1.12, y + Math.sin(a) * q * .8]); }
  ink(P_smooth(P, .16), mixc('#4a150c', '#8c260f', p), { lw: 5, col: '#1e0906', shade: () => { const g = ctx.createRadialGradient(x + r * .1, y + r * .3, 0, x + r * .1, y + r * .3, r * 1.05); g.addColorStop(0, mixc('#ff9a34', '#ffe08a', p)); g.addColorStop(.45, mixc('#e8501a', '#ff8426', p)); g.addColorStop(1, 'rgba(120,28,10,0)'); ctx.fillStyle = g; ctx.fillRect(x - r * 1.3, y - r, r * 2.6, r * 2);
    ctx.fillStyle = 'rgba(34,14,12,.82)'; for (let j = 0; j < 4; j++) { const a = hash(i + j * 5) * TAU, q = r * (.3 + .4 * hash(i * 2 + j)), X = x + Math.cos(a) * q, Y = y - r * .1 + Math.sin(a) * q * .6, m = r * (.18 + .2 * hash(i + j)); poly([[X - m, Y], [X - m * .2, Y - m * .6], [X + m * .9, Y - m * .2], [X + m * .4, Y + m * .5], [X - m * .5, Y + m * .45]]); ctx.fill(); }
    ctx.fillStyle = 'rgba(200,184,178,.30)'; smooth([[x - r * .8, y - r * .42], [x - r * .2, y - r * .82], [x + r * .6, y - r * .6], [x, y - r * .5]], true, .4); ctx.fill(); } }); }

// ═══ c35 · dukkan tiklim tiklim: kapidan sokagin sonuna kadar kel kuyrugu ═══
function c35(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 905, y: 556, s: 1.03 }, { x: 968, y: 548, s: 1.09 }), w1 = a4_w(107, lt, t), w2 = a4_w(108, lt, t);
  const ad = i => { const f = a => ss(a + i * .045, a + i * .045 + .26, lt); return f(w1) + f(w2); }, par = i => clamp((lt - (w1 + .02 + i * .06)) / .42), par2 = i => clamp((lt - (w2 + .02 + i * .045)) / .4), KX = 330;
  cam(c, () => { ctx.save(); ctx.translate(KX, 0); cephe(c, t, { isik: 'gunduz', tabela: 'BERBER', eski: 'KAHVEHANE', kapiAc: .85, pencereIsik: 0 }); ctx.restore(); });
  // iceride de adim atacak yer yok
  cam(c, () => { ctx.save(); const px = (c.x - 960) * .25; ctx.beginPath(); ctx.rect(1252 + px, 424, 134, 536); ctx.clip(); a4_isik({ ton: '#d9762e', a: .8, rim: '#ffe2a0', yon: [.4, -1], w: 4, kara: .25, karaCol: '#4a1f0a' }, () => [[1296, 948, .40, 'a4_k2'], [1352, 956, .43, 'a4_k3'], [1270, 966, .37, 'a4_k5']].forEach(([x, y, s, kim], i) => kisi({ kim, x: x + px + Math.sin(t * 3 + i * 2) * 3, y, s, t, faz: i }))); ctx.restore(); });
  glow(1500, 120, 900, '#fff1c4', .24);
  const H2 = (sg, x, y, G = 1) => ({ ...kolHedef(sg, x, y, { G }) });
  // iki yandan kapiya dogru: [kim, x, y, s, yon, kollar]
  const S = [['a4_k5', 1172, 966, .50, 1, { kolSol: { ...H2(-1, -8, 452), el: 'avuc' }, kolSag: { ...H2(1, 30, 470), el: 'avuc' } }], ['a4_k3', 1082, 982, .56, 1, { kolSag: { ...H2(1, 26, 226), el: 'yumruk' }, kolSol: { ...H2(-1, 40, 400), el: 'yumruk' } }], ['a4_k1', 980, 1002, .62, 1, { kolSol: { ...H2(-1, -30, 474), el: 'yumruk' }, kolSag: { ab: .5, bend: 1.2, el: 'avuc' } }], ['a4_k4', 862, 1030, .70, 1, { kolSol: { ...H2(-1, 10, 392, 1.04), el: 'yumruk' }, kolSag: { ...H2(1, -20, 430, 1.04), el: 'yumruk' } }],
    ['a4_k1', 1440, 964, .50, -1, { kolSol: { ...H2(-1, 0, 440), el: 'avuc' } }], ['a4_k2', 1528, 984, .565, -1, { kolSag: { ...H2(1, 26, 224), el: 'yumruk' }, kolSol: { ...H2(-1, 34, 404), el: 'yumruk' } }], ['a4_k5', 1640, 1008, .64, -1, { kolSol: { ...H2(-1, -20, 470), el: 'avuc' }, kolSag: { ...H2(1, 24, 474), el: 'avuc' } }]];
  cam(c, () => a4_isik({ ...ISIK.gunduz, w: 4 }, () => { S.forEach(([kim, x, y, s, yon, kol], i) => { const k = ad(i < 4 ? 6 - i : 8 - i), xx = x + yon * (k * 36 * s - 24), y2 = y - Math.abs(Math.sin(k * Math.PI)) * 10; golge(xx, y, 95 * s); kisi({ kim, x: xx, y: y2, s, t, yon, faz: i * 1.7, fx: .8, bak: [.8, -.1 + .2 * Math.sin(t * 2 + i)], kas: i % 3 ? -.1 : .3, agiz: i % 2 ? 'gulus' : 'duz', egik: .03 * Math.sin(t * 1.7 + i * 2), don: .03 * Math.sin(k * Math.PI) * yon, ...kol }); }); }));
  const P = (kim, x, y, s, i, o = {}) => { const k = ad(i), yon = o.yon || 1; portre({ kim, x: x + yon * k * 22, y: y - Math.abs(Math.sin(k * Math.PI)) * 14 * s, s, t, faz: i * 2.1, don: .02 * Math.sin(k * Math.PI) * yon, ...o }); };
  cam(c, () => a4_isik({ ...ISIK.gunduz, w: 6 }, () => {
    P('a4_kel2', 700, 910, .66, 3, { bak: [.7, -.1], agiz: 'gulus', kas: -.2 });
    P('a4_kel3', 494, 912, .86, 2, { bak: [.6 - 1.3 * ss(.2, .5, lt) * (1 - ss(1.1, 1.35, lt)), 0], agiz: 'duz', kas: .3 });
    P('a4_kel4', 1838, 930, .98, 1, { yon: -1, bak: [.6, -.15], agiz: 'gulus', kas: -.35, egik: -.03 });
    P('a4_kel1', 226, 905, 1.16, 0, { bak: [.5, -.25], agiz: 'gulus', kas: -.3, egik: .03 });
  }));
  // en ondeki kel adam ozenle taraniyor
  const tk = .5 - .5 * Math.cos(lt * 4.2 + .3); cam(c, () => a4_isik({ ...ISIK.gunduz, w: 6 }, () => el({ x: 74 + tk * 60 + ad(0) * 20, y: 442 - Math.sin(tk * Math.PI) * 26, s: .92, don: .42 - tk * .12, poz: 'yumruk', kol: 760, yen: ['#efe4cb', '#c7b795'], onde: a4_tarak })));
  // keller sirayla parliyor
  [[290, 452, 74, 0], [548, 566, 58, 2], [742, 642, 48, 3], [1782, 548, 62, 1]].forEach(([x, y, r, i], j) => { const q = a4_ek(c, x + ad(i) * (j === 3 ? -22 : 22), y); parilti(q[0], q[1], r, par(j)); parilti(q[0], q[1], r, par2(j)); });
  S.forEach(([k, x, y, s, yon], i) => { const n = i < 4 ? 6 - i : 8 - i, q = a4_ek(c, x + yon * (ad(n) * 36 * s - 24 + 22 * s), y - 985 * s); parilti(q[0], q[1], 64 * s, par(n + 1)); parilti(q[0], q[1], 64 * s, par2(n + 1)); });
  specks(35, 22, t, 'dust'); finish(t, { vig: .3 });
}

// ═══ c36 · Kel Hasan: ayni kadraj, uc ziyaret (sabah · ogle · aksam) ═══
function c36(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 950, y: 540, s: 1.02 }, { x: 985, y: 520, s: 1.12 }), K = [a4_w(112, lt, t), a4_w(113, lt, t) + .07, a4_w(114, lt, t) + .32];
  const n = lt < K[1] - .05 ? 0 : lt < K[2] - .05 ? 1 : 2, t0 = [-.14, K[1] - .05, K[2] - .05][n], u = lt - t0, g = eo(u / .24);
  const I = [{ ton: '#ffe3bd', a: .5, rim: '#ffe9b0', yon: [-1, -.35], w: 7, hale: .3 }, { ton: '#ffffff', a: .1, rim: '#ffffff', yon: [-.5, -1], w: 6, hale: .25 }, { ton: '#ff9e62', a: .62, rim: '#ff8a3a', yon: [-1, -.1], w: 9, hale: .6 }][n];
  bulanik(8, () => cam(c, () => dukkan(c, t, { mod: 'berber', isik: 'gunduz', perde: 0 })));
  a4_ortu(['#c3b6d6', '#fff8e6', '#c85a34'][n], [.62, .15, .82][n]); glow(200, 380, 900, ['#ffd9a0', '#ffffff', '#ff6a22'][n], [.34, .4, .55][n]);
  const ad = 1 - g, x = 1010 - ad * 420 + (n === 2 ? Math.sin(t * 61) * 3.4 * g : 0), y = 752 - Math.abs(Math.sin(g * Math.PI * 1.5)) * 22 * ad, gx = x + 54 * 1.24, gy = y - 376 * 1.24;
  if (n === 2) cam(c, () => { const a = ss(.1, .3, u); huzme(gx, gy, 760, 11, '#ffe9b8', .5 * a, t); glow(gx, gy, 420, '#fff0c8', .5 * a); });
  cam(c, () => a4_isik(I, () => { const o = { kim: 'hasan', x, y, s: 1.24, t, faz: 2, don: ad * .07, egik: [.07 + .03 * ss(.3, .9, u), 0, -.03][n] + .012 * Math.sin(t * 2), bak: [[.35, .5], [.75, 0], [.95, 0]][n], kas: [-.15, -.3, -.8][n], kisik: n === 0, saskin: n === 2, kirp: n === 2 ? 0 : n === 0 ? Math.max(ss(.55, .75, u) * (1 - ss(.86, .95, u)), 0) : undefined, agiz: ['duz', 'gulus', 'sirit'][n] };
    portre({ ...o, on: () => { if (n === 2) a4_iriGoz(o, 1, [.5 + .12 * Math.sin(t * 23), .1 * Math.sin(t * 31)], '#4a3018', 1); } }); }));
  // sekerleme → uyanik → fazla uyanik: titreme cizgileri
  if (n === 2) cam(c, () => { ctx.save(); ctx.globalAlpha = .85 * ss(.12, .3, u); for (const sg of [-1, 1]) for (let i = 0; i < 3; i++) { const X = x + 10 + sg * (206 + i * 26 + 3 * Math.sin(t * 50 + i)), Y = y - 250; line([[X, Y - 62 + i * 14], [X + sg * 11, Y - 20 + i * 4], [X, Y + 22 - i * 4], [X + sg * 11, Y + 62 - i * 14]], 6.5, '#fff6de'); } ctx.restore(); });
  const q = a4_ek(c, gx, gy), k = clamp((u - .1) / .5); glow(q[0], q[1], [90, 150, 150][n], '#ffffff', [.22, .4, .42][n] * ss(.05, .3, u)); parilti(q[0], q[1], [56, 96, 150][n], n === 2 ? .34 + .14 * Math.sin(u * 9) : k);
  const h = a4_ek(c, 872, 752 - 300 * 1.24); okluAd('KEL HASAN', 'tıraşa geldi', 400, 250, h, clamp((lt - .08) / .32), { size: 78, a: cik(lt, K[0] - .1, .1) });
  const s0 = [K[0], K[1] - .02, K[2] - .02][n]; if (lt > s0) yazi(`${n + 1}. TIRAŞ`, 430, 270, pop(lt, s0, .2), { size: 116, fill: '#ffd45e', rest: -4 });
  specks(36, 20, t, 'dust'); finish(t);
}

// ═══ c37 · perdenin arkasi: ayna gecilir, el perdeyi ceker, sicak isik dokulur ═══
function c37(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 1060, y: 522, s: 1.28 }, { x: 1345, y: 508, s: 1.4 }), w1 = a4_w(118, lt, t), k = clamp((lt - w1 + .1) / .8), ak = eio(k), x0 = 1250, x1 = 1880, kx = x0 + (x1 - x0) * .78 * ak, px = (c.x - 960) * .3, py = (c.y - 540) * .3;
  cam(c, () => { dukkan(c, t, { mod: 'berber', isik: 'gece' });
    para(c, .7, () => {
      ctx.save(); ctx.beginPath(); ctx.rect(x0, 120, x1 - x0, 680); ctx.clip(); tahtaDuvar(x0, x1, 100, 800, '#8a4a26', '#3a1a0d', 9, 96); glow(1540, 640, 620, '#ff5a14', .5); raf(1325, 330, 6, .37); raf(1325, 480, 2, .37, { seed: 3 }); gugum(1740, 480, .62); mangal2(1560, 800, .84, t); cezve(1545, 616, .9, { t, kopuk: .62 + .12 * Math.sin(t * 4) }); buhar(1545, 500, 300, t, .8, { w: 40 });
      ctx.fillStyle = `rgba(20,6,4,${.75 * (1 - ak)})`; ctx.fillRect(x0, 100, x1 - x0, 720); ctx.restore();
      ctx.save(); ctx.translate(x0 + x1, 0); ctx.scale(-1, 1); perde(x0, x1, 120, 796, t, k); ctx.restore(); glow(kx - 60, 600, 640, '#ff5a14', .10 + .28 * ak);
      ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = rgba('#ff7a2a', .30 * ak); poly([[x0, 800], [kx, 800], [kx + 60, 1200], [x0 - 420, 1200]]); ctx.fill(); ctx.fillStyle = rgba('#ff8a3a', .14 * ak); poly([[x0, 130], [x0, 800], [x0 - 900, 800], [x0 - 900, -60]]); ctx.fill(); ctx.restore(); });
  });
  cam(c, () => a4_isik({ ton: '#ffb47a', a: .55, rim: '#ff9a3e', yon: [1, -.05], w: 3 + 8 * ak, hale: .2 + .7 * ak, kara: .5 * (1 - ak) }, () => {
    const X = lerp(935, 1105, ak), hx = kx + px + 6, hy = 726 + py - 20 * Math.sin(ak * Math.PI), om = [X + 200, 960], D = Math.hypot(hx - om[0], hy - om[1]), dx = (hx - om[0]) / D, dy = (hy - om[1]) / D, bk = lerp(74, 84, ak), of = lerp(-.12, .46, ak), dr = [om[0] + dx * D * of - dy * bk, om[1] + dy * D * of + dx * bk], ex = hx - dr[0], ey = dr[1] - hy;   // dr: dirsek, asagi bukuk
    el({ x: hx, y: hy, s: .84, don: Math.atan2(ex, ey), poz: 'yumruk', kol: Math.max(215, Math.hypot(ex, ey) / .84 + 24) });
    cel(P_limb(om, dr, 116, 107), YEN.sen[0], YEN.sen[1], 24, 0); for (const q of [-46, -8, 30]) line([[dr[0] - 60 + q, dr[1] - 74 + q * .3], [dr[0] - 18 + q, dr[1] - 40 + q * .4], [dr[0] + 22 + q * .6, dr[1] + 6 + q * .5]], 3.4, rgba(OL, .3));
    portre({ kim: 'sen', x: X, y: 836 - 10 * Math.sin(ak * Math.PI), s: 1.24, t, faz: 1, havlu: 1, don: .02 + .05 * ak, egik: -.02 + .05 * ak, bak: [lerp(-.95, .9, ss(w1 - .22, w1 + .1, lt)), 0], kas: lerp(.5, -.4, ak), agiz: ak > .5 ? 'gulus' : 'sikik' }); }));
  specks(37, 10 + Math.round(20 * ak), t, 'ember', { box: [700, 0, 1300, 1080] }); finish(t);
}

// ═══ c38 · cezve kabariyor: kopuk agza kadar gelir, tasmaz ═══
function a4_cezve(x, y, s, k, t) {     // yakin cekim cezvesi. k 0…1 kopugun kabarmasi
  ctx.save(); ctx.translate(x, y); olcek(s, () => {
    const kor = .5 + .5 * Math.sin(t * 5.3) * Math.sin(t * 2.1);
    cel(P_seg([74, -56], [470, -140], 30, 24, 9), PAL.ahsap, PAL.ahsapSh, 0, -8); cel(P_seg([66, -52], [156, -72], 38, 34, 6), PAL.bakir, PAL.bakirSh, 0, -9); for (const q of [100, 136]) ink(P_ell(q, -62 - (q - 100) * .2, 5, 5), PAL.bakirHi, { lw: 2.6 });
    ink(P_ell(0, -84, 78, 19), PAL.bakirSh, { lw: 4 }); ink(P_ell(0, -80, 69, 14), PAL.kahveSh, { noStroke: true });
    // kopuk: yuvarlak kubbe, kenari kabarcik kabarcik; agzi doldurur ama tasmaz
    const h = 12 + 84 * k, nab = 1 + .018 * k * Math.sin(t * 9), w = 65 + 7 * k, ust = a => [-Math.cos(a) * w * (1 + .05 * Math.sin(a) * k), -80 - Math.pow(Math.sin(a), .72) * h * nab], N = 15, R = i => (8 + 6 * hash(i * 3 + 2)) * (.7 + .5 * k) * (1 + .07 * Math.sin(t * 6 + i * 2));
    for (let i = 1; i < N; i++) { const p = ust(i / N * Math.PI); ctx.fillStyle = OL; ctx.beginPath(); ctx.arc(p[0], p[1], R(i) + 2, 0, TAU); ctx.fill(); }
    const K = Array.from({ length: 21 }, (_, i) => ust(i / 20 * Math.PI)); K.push([w, -70], [0, -64], [-w, -70]); ctx.fillStyle = '#dca566'; for (let i = 1; i < N; i++) { const p = ust(i / N * Math.PI); ctx.beginPath(); ctx.arc(p[0], p[1], R(i), 0, TAU); ctx.fill(); }
    ink(P_smooth(K, .5), '#dca566', { noStroke: true, shade: () => { ctx.fillStyle = '#b47a42'; smooth([[-90, -60], [-90, -200], [-34, -84 - h], [-46, -84 - h * .5], [-34, -60]], true, .5); ctx.fill(); ctx.fillStyle = rgba('#f7dcae', .8); smooth([[4, -82 - h * .93], [34, -82 - h * .82], [54, -82 - h * .45], [38, -82 - h * .5], [16, -82 - h * .74]], true, .5); ctx.fill();
      for (let i = 0; i < 40; i++) { const f = (hash(i) + t * (.22 + .3 * hash(i + 4))) % 1, bx = (hash(i * 3 + 1) - .5) * 130 * (1 - .35 * f), by = -74 - f * h * .95, r = (3 + 8.5 * hash(i + 7)) * (.5 + .7 * f), a = Math.sin(Math.PI * f); ctx.globalAlpha = a; ctx.fillStyle = i % 3 ? rgba('#8a5428', .32) : rgba('#fbe6c0', .6); ctx.beginPath(); ctx.arc(bx, by, r, 0, TAU); ctx.fill(); ctx.strokeStyle = rgba('#fbe6c0', .95); ctx.lineWidth = 1.7; ctx.stroke(); ctx.fillStyle = '#fff6e2'; ctx.beginPath(); ctx.arc(bx + r * .35, by - r * .35, r * .2, 0, TAU); ctx.fill(); } ctx.globalAlpha = 1; } });
    const g = P_smooth([[-78, -84], [-62, -56], [-68, -34], [-100, 24], [-99, 70], [-78, 92], [78, 92], [99, 70], [100, 24], [68, -34], [62, -56], [78, -84], [40, -71], [0, -66], [-40, -71]], .34);
    cel(g, PAL.bakir, PAL.bakirSh, 44, 0, { shade: () => { ctx.fillStyle = PAL.bakirHi; smooth([[50, -30], [80, 22], [80, 62], [62, 34], [40, -22]], true, .4); ctx.fill(); ctx.fillStyle = rgba('#ffe0b0', .75); smooth([[58, -14], [72, 14], [70, 28], [60, 6]], true, .4); ctx.fill();
      ctx.fillStyle = rgba('#5a2410', .55); ctx.fillRect(-120, 4, 240, 4); ctx.fillRect(-120, 46, 240, 4); for (let i = -5; i <= 5; i++) { ctx.beginPath(); ctx.moveTo(i * 19, 14); ctx.lineTo(i * 19 + 7, 27); ctx.lineTo(i * 19, 40); ctx.lineTo(i * 19 - 7, 27); ctx.closePath(); ctx.fill(); }
      for (let i = 0; i < 18; i++) { ctx.fillStyle = rgba('#7a3418', .22); ctx.beginPath(); ctx.ellipse((hash(i) - .5) * 190, -30 + hash(i + 3) * 116, 9, 6, .4, 0, TAU); ctx.fill(); }
      ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = vgrad(20, 96, [[0, 'rgba(255,90,20,0)'], [1, `rgba(255,110,30,${.5 + .2 * kor})`]]); ctx.fillRect(-120, 20, 240, 80); ctx.restore(); } });
    line([[-76, -83], [-40, -71], [0, -66], [40, -71], [76, -83]], 6, PAL.bakirHi);
  }); ctx.restore();
}
function c38(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 960, y: 562, s: 1.0 }, { x: 975, y: 540, s: 1.06 }), w1 = a4_w(121, lt, t), k = .34 + .5 * ss(-.1, w1 + .12, lt) + .16 * ss(w1, w1 + .35, lt) - .05 * ss(w1 + .36, w1 + .55, lt);
  bulanik(7, () => cam(c, () => { para(c, .6, () => { tahtaDuvar(-300, W + 300, -200, 1300, '#5a3018', '#2a120a', 9, 170); glow(900, 800, 1100, PAL.kor, .6); kiris(960, 158, 1360, 1, { h: 150 }); raf(-60, 420, 5, .8, { seed: 2 }); gugum(1640, 640, 1.5); }); }));
  cam(c, () => { glow(880, 960, 900, '#ff7a22', .55 + .06 * Math.sin(t * 6)); for (let i = 0; i < 13; i++) a4_kor(120 + i * 142 + hash(i) * 40, 948 + hash(i + 3) * 26, 82, i, t);
    a4_isik({ ton: '#ffbd86', a: .4, rim: '#ff8a34', yon: [.5, 1], w: 9, hale: .6, rim2: '#ffc37a', yon2: [1, -.3], w2: 5 }, () => a4_cezve(880, 770, 2.72, k, t));
    for (let i = 0; i < 12; i++) a4_kor(40 + i * 170 + hash(i + 9) * 60, 1046 + hash(i + 5) * 24, 104, i + 20, t); buhar(900, 770 - 2.72 * (86 + 84 * k), 330, t, .5, { w: 74, kal: 20 }); });
  specks(38, 40, t, 'ember', { speed: -120 }); finish(t);
}

// ═══ c39 · gozetleme deligi: tahta surgu acilir, supheci gozler sola saga ═══
function c39(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 958, y: 530, s: 1.42 }, { x: 962, y: 526, s: 1.49 }), ac = eo((lt + .05) / .2), x0 = 480, y0 = 360, w = 960, h = 330;
  cam(c, () => { tahtaDuvar(-200, W + 200, -100, H + 100, '#4b2f2a', '#241210', 21, 210); for (let i = 0; i < 26; i++) line([[hash(i) * 2100 - 60, hash(i + 4) * 1100], [hash(i) * 2100 - 50, hash(i + 4) * 1100 + 90], [hash(i) * 2100 - 64, hash(i + 4) * 1100 + 210]], 3, rgba(OL, .35)); glow(420, 200, 700, '#5f78d0', .26); glow(960, 720, 620, '#ff8a3a', .16 * ac);
    cel(P_rr(x0 - 46, y0 - 46, w + 92, h + 92, 14), '#6b4128', '#3e2314', 0, -14); for (const [a, b] of [[-24, -24], [w + 24, -24], [-24, h + 24], [w + 24, h + 24]]) ink(P_ell(x0 + a, y0 + b, 11, 11), '#8b8b95');
    ctx.save(); ctx.beginPath(); ctx.rect(x0, y0, w, h); ctx.clip(); ctx.fillStyle = '#2a0f08'; ctx.fillRect(x0, y0, w, h); glow(x0 + w, y0 + h * .4, 900, PAL.kor, .8);
    const bk = lerp(-.95, .95, ss(.24, .4, lt)); a4_isik({ ...ISIK.mum, w: 8 }, () => portre({ kim: 'sen', x: 850, y: 530 + 236 * 3.7 + 4, s: 3.7, t, faz: 3, fx: bk * .25, kisik: 1, kas: .95, kirp: 0, bak: [bk, .1], havlu: 1 }));
    ctx.fillStyle = vgrad(y0, y0 + h, [[0, 'rgba(12,4,3,.75)'], [.28, 'rgba(12,4,3,0)'], [1, 'rgba(12,4,3,.15)']]); ctx.fillRect(x0, y0, w, h);
    const sx = x0 + w * .93 * ac; ctx.save(); ctx.fillStyle = 'rgba(8,3,2,.5)'; ctx.fillRect(sx - 26, y0, 40, h); cel(P_rr(sx, y0 - 10, w + 60, h + 20, 6), '#7f5232', '#54321c', 20, 0, { shade: () => { for (let i = 0; i < 4; i++) line([[sx, y0 + 50 + i * 74], [sx + 400, y0 + 42 + i * 76], [sx + w, y0 + 54 + i * 72]], 3, rgba(OL, .3)); } }); ctx.restore(); ctx.restore(); ctx.strokeStyle = OL; ctx.lineWidth = 7; ctx.strokeRect(x0, y0, w, h);
    ink(P_rr(x0 + w * .93 * ac + 20, y0 + h / 2 - 50, 26, 100, 12), '#8b8b95', { lw: 5 }); });
  specks(39, 10, t, 'dust'); finish(t, { vig: .6 });
}

// ═══ c40 · parola: ayni kopuk, ayni donus. Solda tiras, sagda kahve ═══
function a4_girdap(x, y, r, aci, P, t) {       // tepeden kopuk girdabi. P = [taban, acik, koyu, parlak]
  ink(P_ell(x, y, r, r), P[0], { lw: 6, shade: () => {
    for (let k = 0; k < 4; k++) { const a0 = aci + k * TAU / 4, L = [], R = [], M = []; for (let i = 0; i <= 26; i++) { const q = i / 26, rr = r * (.06 + .98 * q), a = a0 + q * 3.5, g = r * (.05 + .13 * q); L.push([x + Math.cos(a) * rr, y + Math.sin(a) * rr]); R.push([x + Math.cos(a + g / (rr + 30)) * rr, y + Math.sin(a + g / (rr + 30)) * rr]); M.push([x + Math.cos(a + g * 1.75 / (rr + 30)) * rr, y + Math.sin(a + g * 1.75 / (rr + 30)) * rr]); }
      ctx.fillStyle = P[2]; poly([...L, ...R.slice().reverse()]); ctx.fill(); ctx.fillStyle = P[1]; poly([...R, ...M.slice().reverse()]); ctx.fill(); }
    for (let i = 0; i < 40; i++) { const q = Math.sqrt(hash(i + 2)), a = hash(i * 3) * TAU + aci * (1.1 - .3 * q), b = 5 + 15 * hash(i + 6), bx = x + Math.cos(a) * r * .95 * q, by = y + Math.sin(a) * r * .95 * q; ctx.fillStyle = rgba(P[3], .55); ctx.beginPath(); ctx.arc(bx, by, b, 0, TAU); ctx.fill(); ctx.strokeStyle = rgba(P[4], .55); ctx.lineWidth = 2.4; ctx.stroke(); ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(bx + b * .3, by - b * .35, b * .22, 0, TAU); ctx.fill(); }
    const g = ctx.createRadialGradient(x, y, r * .7, x, y, r); g.addColorStop(0, 'rgba(40,14,6,0)'); g.addColorStop(1, 'rgba(40,14,6,.38)'); ctx.fillStyle = g; ctx.fillRect(x - r, y - r, 2 * r, 2 * r); } });
}
function c40(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 960, y: 540, s: 1.0 }, { x: 960, y: 548, s: 1.055 }), aci = .4 + lt * 3.1 + .25 * Math.sin(lt * 5), w = [123, 124, 125].map(i => a4_w(i, lt, t)), cy = 640, X = [500, 1420], R = 268, ta = aci + 1.1, tr = 96;
  const kes = sg => { ctx.beginPath(); if (sg < 0) { ctx.moveTo(-100, -100); ctx.lineTo(1010, -100); ctx.lineTo(910, H + 100); ctx.lineTo(-100, H + 100); } else { ctx.moveTo(1010, -100); ctx.lineTo(W + 100, -100); ctx.lineTo(W + 100, H + 100); ctx.lineTo(910, H + 100); } ctx.closePath(); };
  // sol: berber. havlu, bakir tas, firca
  cam(c, () => { ctx.save(); kes(-1); ctx.clip(); ctx.fillStyle = '#7fa9ad'; ctx.fillRect(-100, -100, 1200, H + 200); for (let yy = -1; yy < 9; yy++) for (let xx = -1; xx < 9; xx++) if ((xx + yy) % 2) { ctx.fillStyle = '#6f999e'; ctx.fillRect(xx * 140, yy * 140, 140, 140); }
    ctx.save(); ctx.translate(500, 640); ctx.rotate(-.1); cel(P_rr(-430, -330, 860, 900, 14), '#f4efe4', '#cbc3b2', 16, -12, { shade: () => { ctx.fillStyle = '#b8443a'; ctx.fillRect(-500, -268, 1000, 20); ctx.fillRect(-500, -234, 1000, 8); } }); ctx.restore();
    ctx.fillStyle = 'rgba(30,20,20,.3)'; ctx.beginPath(); ctx.arc(X[0] + 20, cy + 28, R + 58, 0, TAU); ctx.fill(); cel(P_ell(X[0], cy, R + 54, R + 54), PAL.bakirHi, PAL.bakir, -18, -20); ink(P_ell(X[0], cy, R + 30, R + 30), PAL.bakirSh); a4_girdap(X[0], cy, R, aci, ['#f4f1ea', '#ffffff', '#cfd3d6', '#ffffff', '#9aa4ab'], t); ctx.restore(); });
  // sag: kahve. koyu tezgah, cekirdekler, fincan, kasik
  cam(c, () => { ctx.save(); kes(1); ctx.clip(); ctx.fillStyle = '#4a2716'; ctx.fillRect(800, -100, 1300, H + 200); for (let i = 0; i < 9; i++) { ctx.fillStyle = rgba('#200d06', .2 + .3 * hash(i)); ctx.fillRect(800, i * 140 - 100, 1300, 136); ctx.fillStyle = rgba(OL, .7); ctx.fillRect(800, i * 140 - 100, 1300, 5); } glow(1760, 160, 900, PAL.mum, .4);
    for (let i = 0; i < 34; i++) { const bx = 1000 + hash(i) * 900, by = 260 + hash(i + 4) * 800; if (Math.hypot(bx - X[1], by - cy) < R + 90) continue; ctx.save(); ctx.translate(bx, by); ctx.rotate(hash(i + 8) * 6); cel(P_ell(0, 0, 25, 17), '#6e3d20', '#3f2010', 5, -4, { lw: 3.6 }); line([[-20, 0], [0, 4], [20, 0]], 3.4, '#2a1208'); ctx.restore(); }
    ctx.fillStyle = 'rgba(10,3,0,.45)'; ctx.beginPath(); ctx.arc(X[1] + 20, cy + 28, R + 58, 0, TAU); ctx.fill(); cel(P_ell(X[1], cy, R + 54, R + 54), PAL.porselen, PAL.porselenSh, -14, -18); for (let i = 0; i < 26; i++) { const a = i / 26 * TAU, q = [X[1] + Math.cos(a) * (R + 40), cy + Math.sin(a) * (R + 40)]; ctx.fillStyle = i % 2 ? PAL.cini : '#c23b2e'; ctx.beginPath(); ctx.ellipse(q[0], q[1], i % 2 ? 13 : 5, i % 2 ? 6 : 5, a + 1.57, 0, TAU); ctx.fill(); } ink(P_ell(X[1], cy, R + 24, R + 24), '#e4dccb'); a4_girdap(X[1], cy, R, aci, ['#c48a50', '#e2b57c', '#8a552b', '#f0cd98', '#7a4520'], t); ctx.restore(); });
  // iki el, ayni hareket
  const uc = [Math.cos(ta) * tr, Math.sin(ta) * tr * .9];
  cam(c, () => { for (const sg of [0, 1]) { ctx.save(); kes(sg ? 1 : -1); ctx.clip(); a4_isik(sg ? { ...ISIK.mum, w: 6 } : { ...ISIK.gunduz, w: 5, yon: [1, -.7] }, () => { const tx = X[sg] + uc[0], ty = cy + uc[1], hx = X[sg] + 96 + uc[0] * .72, hy = cy + 250 + uc[1] * .62, a = Math.atan2(ty - hy, tx - hx);
    if (sg) { cel(P_seg([tx, ty], [hx, hy], 20, 26, 10), '#c08a4e', '#8a5a2c', 6, 0); cel(P_ell(tx, ty, 40, 58, a + 1.57), '#c99a5c', '#94632f', 8, -4); ctx.fillStyle = rgba('#e2b57c', .85); ctx.beginPath(); ctx.ellipse(tx, ty - 6, 26, 40, a + 1.57, 0, TAU); ctx.fill(); }
    else { cel(P_seg([lerp(tx, hx, .42), lerp(ty, hy, .42)], [hx, hy], 40, 34, 10), '#4a2c1a', '#2f1a0e', 8, 0); cel(P_seg([lerp(tx, hx, .28), lerp(ty, hy, .28)], [lerp(tx, hx, .46), lerp(ty, hy, .46)], 60, 46, 8), PAL.altin, PAL.altinSh, 8, 0); cel(P_smooth([[-62, -26], [-20, -60], [30, -54], [64, -14], [50, 40], [40, 76], [-40, 76], [-54, 40]].map(p => { const q = rot2(p, [0, 0], a + 1.57); return [tx + q[0], ty + q[1]]; }), .4), '#e8dcc0', '#b9a884', 12, 0); for (let i = 0; i < 9; i++) { const an = i / 9 * TAU; ctx.fillStyle = i % 2 ? '#ffffff' : '#eceae4'; ctx.beginPath(); ctx.arc(tx + Math.cos(an) * 44, ty + Math.sin(an) * 34 - 12, 26, 0, TAU); ctx.fill(); } }
    el({ x: hx + 8, y: hy + 14, s: .96, don: -.32 + uc[0] * .0006, poz: 'yumruk', kol: 640 }); }); ctx.restore(); }
    ctx.strokeStyle = OL; ctx.lineWidth = 26; ctx.beginPath(); ctx.moveTo(1010, -100); ctx.lineTo(910, H + 100); ctx.stroke(); ctx.strokeStyle = '#fdf2d8'; ctx.lineWidth = 11; ctx.stroke(); });
  yazi('KÖPÜĞÜ', 420, 172, pop(lt, w[0] - .04, .24), { size: 136, rest: -3 }); yazi('BOL', 985, 160, pop(lt, w[1] - .04, .22), { size: 156, rest: 2, fill: '#ffd45e' }); yazi('OLSUN', 1480, 178, pop(lt, w[2] - .04, .24), { size: 136, rest: -2 });
  finish(t);
}
// ═══════════════════════════════ GECE ═══════════════════════════════
// saray penceresi: sivri kemer, arkasinda Halic gecesi. (x,y) taban orta
function a4_kemer(c, t, x, y, w, h, ayX, ayY, bulut) {
  const K = q => P_smooth([[x - w / 2 - q, y + q * .4], [x - w / 2 - q, y - h * .62], [x - w * .36 - q * .8, y - h * .84], [x, y - h - q * 1.3], [x + w * .36 + q * .8, y - h * .84], [x + w / 2 + q, y - h * .62], [x + w / 2 + q, y + q * .4]], .3);
  cel(K(58), '#7d8ab8', '#4f5a8a', -30, 0); ink(K(26), '#39457c'); const p = K(0); p(); ctx.save(); ctx.clip(); ctx.translate(x - 1330, y - 1010); istanbul({ x: 960, y: 540, s: 1 }, t, 'gece', { ay: [ayX - x + 1330, ayY - y + 1010, 72], kayik: false });
  const mx = ayX - x + 1330, my = ayY - y + 1010; for (let i = 0; i < 26; i++) { const k = i / 25, yy = 742 + k * k * 260, ww = (26 + 120 * k) * (.6 + .5 * hash(i)) * (1 - .25 * Math.sin(t * 3 + i)); ctx.fillStyle = rgba('#e9edfb', (.16 + .3 * hash(i + 4)) * (bulut === undefined ? 1 : ss(120, 340, bulut) * .8 + .2)); ctx.beginPath(); ctx.roundRect(mx - ww / 2 + Math.sin(t * 1.6 + i * 1.3) * 16 * k, yy, ww, 3 + 5 * k, 4); ctx.fill(); }
  if (bulut !== undefined) for (const [a, b, r, q] of [[-150, 26, 120, 34], [-40, 6, 150, 50], [100, 30, 140, 40], [210, 44, 110, 26]]) { ctx.fillStyle = '#1d2650'; ctx.beginPath(); ctx.ellipse(mx + bulut + a, my + b, r, q, 0, 0, TAU); ctx.fill(); ctx.fillStyle = rgba('#93a5e8', .35); ctx.beginPath(); ctx.ellipse(mx + bulut + a + 6, my + b - q * .72, r * .62, 5, -.03, 0, TAU); ctx.fill(); }
  ctx.restore(); K(0)(); ctx.strokeStyle = OL; ctx.lineWidth = LW * 1.4; ctx.stroke();
}
// saray()'in iki penceresinde de ay var; gokte iki ay olmasin diye pencereyi aysiz geceyle kapatir (saray uzayi, para .65)
function a4_aysiz(x, t) { ink(P_smooth([[x - 130, 620], [x - 130, 260], [x - 90, 150], [x, 70], [x + 90, 150], [x + 130, 260], [x + 130, 620]], .3), '#101838', { shade: () => { ctx.fillStyle = vgrad(60, 640, [[0, '#0c1230'], [1, '#263264']]); ctx.fillRect(x - 200, 0, 400, 700); for (let i = 0; i < 16; i++) { ctx.fillStyle = `rgba(230,236,255,${.35 + .4 * Math.abs(Math.sin(t + i))})`; ctx.beginPath(); ctx.arc(x - 120 + hash(i + x) * 240, 110 + hash(i * 3) * 330, 1.6 + hash(i) * 1.8, 0, TAU); ctx.fill(); } cami(x, 640, .5, '#1c2650', 2); } }); }
// ═══ c41 · RIVAYET: saray, gece. Bulut aydan cekilir, ay isigi padisahin yuzunu bulur ═══
function c41(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 940, y: 552, s: 1.02 }, { x: 988, y: 540, s: 1.09 }), w1 = a4_w(128, lt, t), ay = ss(w1 - .6, w1 + .16, lt);
  bulanik(4.5, () => cam(c, () => { saray(c, t, { gece: 1 }); para(c, .65, () => { a4_aysiz(300, t); a4_aysiz(1620, t); }); para(c, .72, () => { ctx.fillStyle = 'rgba(8,8,30,.38)'; ctx.fillRect(-400, -300, 2800, 1700); a4_kemer(c, t, 1440, 930, 640, 900, 1476, 186, lerp(20, 560, ay)); glow(1476, 186, 560, '#9fb2ff', .08 + .30 * ay);
    ctx.save(); ctx.globalCompositeOperation = 'lighter'; const g = ctx.createLinearGradient(1120, 500, -100, 1100); g.addColorStop(0, rgba('#8ea4f6', .05 + .17 * ay)); g.addColorStop(1, rgba('#8ea4f6', 0)); ctx.fillStyle = g; poly([[1120, 260], [1120, 930], [760, 1400], [-500, 1400]]); ctx.fill(); ctx.restore(); mum(210, 900, 1.5, t); }); }));
  specks(41, 30, t, 'dust', { col: '#c9d4ff' });
  cam(c, () => a4_isik({ ton: '#8b97da', a: .6, rim: '#dbe4ff', yon: [1, -.35], w: 5 + 6 * ay, hale: .2 + .5 * ay, kara: .84 - .82 * ay, karaCol: '#0a0c1c', rim2: '#ffab4a', yon2: [-1, .1], w2: 4 }, () =>
    portre({ kim: 'murad', x: 800, y: 856, s: 1.1, t, faz: 1, fx: .5 - .3 * ay, egik: -.035 + .04 * ay, kas: .55, bak: [lerp(.75, .5, ay), lerp(-.35, .3, ay)], agiz: 'duz' })));
  const h = a4_ek(c, 676, 856 - 286 * 1.1); okluAd('IV. MURAD', '21 yaşında', 330, 340, h, clamp((lt - .28) / .4), { size: 76 }); kunye('RİVAYET', clamp(lt / .25 + .3), { size: 25 });
  finish(t, { vig: .55 });
}

// ═══ c42 · kavuk ayaginda kalir, kukulet basina gecer ═══
const A4_KDIS = [[-152, 52], [-204, -120], [-198, -306], [-136, -452], [4, -518], [132, -476], [182, -330], [178, -140], [142, 48]], A4_KIC = [[104, 30], [138, -150], [136, -310], [84, -400], [0, -424], [-84, -396], [-132, -300], [-136, -140], [-100, 34]];
const A4_INIK = [[-150, 62], [-214, 24], [-222, -26], [-160, -74], [0, -96], [156, -78], [212, -30], [204, 22], [142, 58]];   // omuzlarda duran kukulet
function a4_kukDis(k) { return A4_KDIS.map((p, i) => { const q = A4_INIK[i], m = Math.sin(k * Math.PI); return [lerp(q[0], p[0], k) * (1 + .10 * m), lerp(q[1], p[1], k) - 26 * m]; }); }
function a4_kukArka(k) { const D = a4_kukDis(k); cel(P_smooth([...D, [90, 70], [0, 92], [-96, 74]], .42), mixc(KUK.col[1], '#0b0c16', .3), '#0b0c16', 26, 0); }
function a4_kukOn(k, f) {      // f 0…1: on kenarin alna inmesi
  if (f <= 0) return; const D = a4_kukDis(k), I = A4_KIC.map((p, i) => { const d = D[8 - i]; return [lerp(d[0], p[0], f), lerp(d[1], p[1], f)]; });
  cel(P_smooth([...D, ...I], .42), KUK.col[0], KUK.col[1], 26, 0, { shade: () => { if (f > .7) line([[-168, -40], [-172, -250], [-110, -410], [0, -470], [100, -440]], 5, rgba('#05060c', .45)); } });
}
// kukuleti ceken kollar: dirsekler yanda, bilekler ve eller kukuletin arkasinda kalir (yuzuk erken gorunmesin)
function a4_kollar(k) { for (const sg of [-1, 1]) { const O = [sg * 236, 150], E = [sg * lerp(352, 368, k), lerp(180, -20, k)], B = [sg * 96, lerp(-20, -340, k)], u = P_limb(O, E, 88, 74), a = P_limb(E, B, 74, 62); web = () => { ctx.beginPath(); ctx.moveTo(sg * 80, B[1] + 30); ctx.quadraticCurveTo(E[0] - sg * 30, lerp(B[1], E[1], .4), E[0], E[1]); ctx.quadraticCurveTo(sg * 330, 170, sg * 300, 420); ctx.lineTo(sg * 60, 420); ctx.closePath(); }; ink(web, mixc(KUK.col[1], '#0b0c16', .25), { noStroke: true }); for (const j of [0, 1, 2]) line([[E[0] - sg * (50 + j * 14), E[1] + 34 + j * 20], [sg * (236 - j * 30), E[1] + 70 + j * 34], [sg * (170 - j * 20), E[1] + 60 + j * 60]], 4, rgba('#05060c', .55)); for (const q of [u, a]) { q(); ctx.strokeStyle = OL; ctx.lineWidth = LW * 2 * LWK; ctx.stroke(); }
  cel(u, KUK.col[0], KUK.col[1], sg < 0 ? 26 : 14, 0, { noStroke: true }); cel(a, KUK.col[0], KUK.col[1], sg < 0 ? 22 : 12, -10, { noStroke: true }); for (const d of [-22, 8, 34]) line([[E[0] - sg * 54, E[1] + d + 26], [E[0] - sg * 10, E[1] + d * .6], [E[0] + sg * 34, E[1] + d - 18]], 4.4, rgba('#05060c', .5)); } }
function c42(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 950, y: 545, s: 1.04 }, { x: 975, y: 528, s: 1.1 }), k = eio((lt + .2) / .46), f = lt > .16 ? .42 + .58 * ss(.16, .48, lt) : 0, g = ss(.34, .6, lt);
  bulanik(9, () => cam(c, () => { ctx.save(); ctx.translate(1920, 0); ctx.scale(-1, 1); saray(c, t, { gece: 1 }); para({ x: 1920 - c.x, y: c.y }, .65, () => a4_aysiz(300, t)); ctx.restore(); para(c, .7, () => { ctx.fillStyle = 'rgba(8,8,30,.45)'; ctx.fillRect(-400, -300, 2800, 1700); glow(300, 260, 700, '#9fb2ff', .3); }); }));
  specks(42, 22, t, 'dust', { col: '#c9d4ff' });
  cam(c, () => { a4_isik({ ton: '#8b97da', a: .6, rim: '#dbe4ff', yon: [-1, -.45], w: 8, hale: .5, rim2: '#ffab4a', yon2: [1, .1], w2: 5 }, () => {
    portre({ kim: 'murad', giy: 'pelerin', basi: 'sac', renk: KUK.col, x: 790, y: 850, s: 1.36, t, faz: 1, fx: .1, egik: .05 - .09 * f, kas: .6, bak: [.3, .55 - .4 * g], agiz: 'sikik',
      arka: () => { a4_kollar(k); ctx.fillStyle = mixc(KUK.col[1], '#0b0c16', .3); smooth([[-300, 170], [-222, 6], [0, -10], [222, 6], [300, 170]], true, .2); ctx.fill(); a4_kukArka(k); },
      on: () => { const D = a4_kukDis(k), I = A4_KIC.map((p, i) => { const d = D[8 - i]; return [lerp(d[0], p[0], f), lerp(d[1], p[1], f)]; });
        if (f > 0) { ctx.save(); ctx.globalAlpha = g; ctx.fillStyle = '#06060c'; smooth([...I, [0, 60]], true, .42); ctx.fill(); ctx.restore(); }
        a4_kukOn(k, f); } }); }); });
  // kavuk, sehpasinda: tuyu hala sallaniyor
  cam(c, () => { glow(1700, 640, 460, PAL.mum, .34); a4_isik({ ton: '#c9a5a0', a: .5, rim: '#ffb04a', yon: [1, -.1], w: 8, hale: .5, rim2: '#a9bbff', yon2: [-1, -.4], w2: 4 }, () => { cel(P_seg([1450, 760], [1450, 1120], 46, 60, 10), '#8a5a35', '#5a3820', 14, 0); cel(P_ell(1450, 770, 150, 34), '#e0a93f', '#a87322', 24, -8); ctx.save(); ctx.translate(1450, 1096); ctx.rotate(.05 * Math.exp(-lt * 4) * Math.sin(lt * 16)); olcek(1.02, () => pBaslik('sorguc', PORTRE.murad, null, t + Math.sin(lt * 9) * 1.2 * Math.exp(-lt * 3), 0, {})); ctx.restore(); }); mum(1716, 960, 1.4, t); });
  finish(t, { vig: .55 });
}

// ═══ c43 · gece sokagi: tek basina, uzun golgesiyle ═══
function a4_kopek(x, y, s, t, bak, kulak) {      // oturan sokak kopegi, saga bakar. bak 0…1 kafa kalkar, kulak 0…1 geriye yatar
  ctx.save(); ctx.translate(x, y); olcek(s, () => { const A = ['#a07a58', '#6b4b38'], nf = Math.sin(t * 3) * 2, kq = Math.sin(t * 5) * 6 * (1 - kulak);
    cel(P_smooth([[-112, -22], [-176, -30], [-222, -70 + kq], [-232, -112 + kq], [-206, -104 + kq], [-186, -72], [-112, -58]], .5), A[0], A[1], 6, -6);
    cel(P_smooth([[-132, -6], [-142, -84], [-104, -168 + nf], [-46, -236 + nf], [8, -270 + nf], [50, -236 + nf], [62, -160], [52, -84], [54, -6], [-40, 0]], .45), A[0], A[1], 30, 0);
    cel(P_seg([20, -150], [26, -8], 34, 26, 12), A[1], '#4c3428', 6, 0); cel(P_seg([42, -156], [58, -10], 40, 28, 13), A[0], A[1], 12, 0); for (const q of [30, 66]) cel(P_ell(q, -8, 25, 12), q > 40 ? A[0] : A[1], q > 40 ? A[1] : '#4c3428', 5, -3);
    cel(P_smooth([[-134, -4], [-140, -66], [-92, -112], [-36, -84], [-22, -30], [-8, -8], [-30, 0], [-90, 2]], .5), A[0], A[1], 18, -6); ctx.fillStyle = rgba('#e8d2b0', .85); smooth([[22, -224 + nf], [52, -212 + nf], [58, -160], [44, -118], [26, -150]], true, .5); ctx.fill();
    ctx.save(); ctx.translate(20, -270 + nf); ctx.rotate(.10 - .26 * bak + .1 * kulak);
    ctx.save(); ctx.translate(-22, -44); ctx.rotate(-.15 - 1.05 * kulak); cel(P_smooth([[-20, 8], [-22, -34], [-6, -70], [14, -30], [16, 6]], .4), A[1], '#4c3428', 5, 0); ctx.restore();
    cel(P_smooth([[-50, 14], [-52, -26], [-22, -58], [22, -58], [48, -34], [78, -16], [112, -8], [118, 10], [104, 24], [62, 30], [28, 42], [-16, 44]], .5), A[0], A[1], 14, -8);
    ctx.save(); ctx.translate(4, -48); ctx.rotate(.05 - 1.15 * kulak); cel(P_smooth([[-18, 10], [-16, -36], [2, -76], [20, -32], [22, 8]], .4), A[0], A[1], 7, 0, { shade: () => { ctx.fillStyle = rgba('#5a3426', .6); smooth([[-6, 0], [-4, -30], [2, -56], [10, -28], [10, 0]], true, .4); ctx.fill(); } }); ctx.restore();
    ink(P_ell(110, -4, 12, 10), '#1c1210', { lw: 3 }); ctx.fillStyle = '#1a0f0c'; ctx.beginPath(); ctx.ellipse(44, -20, 8, 9, 0, 0, TAU); ctx.fill(); ctx.fillStyle = '#ffe2a8'; ctx.beginPath(); ctx.arc(47, -24, 3.4, 0, TAU); ctx.fill(); line([[34, -36], [46, -40], [56, -34]], 4, A[1]); line([[108, 10], [86, 14], [66, 8]], 3.4, OL); ctx.restore(); }); ctx.restore();
}
function c43(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 955, y: 556, s: 1.03 }, { x: 985, y: 545, s: 1.09 }), fz = lt * 6.4 + .6, fx = 1010 - lt * 6, fy = 800 + lt * 34, fs = .565 + lt * .038; let uc = [0, 0];
  const ad = (kaydet) => kisi({ kim: 'yabanci', x: fx, y: fy, s: fs, t, yuru: fz, kolSol: { ab: .12, bend: .05, el: 'yok' }, kolSag: { ab: .42, bend: .62, el: 'yok' }, don: .014 * Math.sin(fz), on: ({ AR }) => { ctx.fillStyle = '#05060c'; smooth([[-74, 214], [-84, 110], [-70, 36], [0, 2], [70, 36], [84, 110], [74, 214], [0, 236]], true, .5); ctx.fill(); if (kaydet === true) { const m = ctx.getTransform(), q = AR.B; uc = [(m.a * q[0] + m.c * q[1] + m.e) / SC, (m.b * q[0] + m.d * q[1] + m.f) / SC]; } } });
  cam(c, () => { sokak(c, t, 'gece', { kacis: [1010, 500], ay: [1016, 214, 158], fener: false }); glow(fx, fy - 480, 560, '#9fb2ff', .18); });
  // uzun golgesi tasa yatar, bize kadar uzanir
  cam(c, () => { ctx.save(); ctx.translate(fx, fy - 26); ctx.transform(1.5, 0, -.42, -.9, 0, 0); ctx.translate(-fx, -fy); duvarGolge(ad, .6, 4, '#05060f'); ctx.restore(); });
  const F = { ton: '#5f6cb4', a: .85, rim: '#dbe4ff', yon: [-.25, -1], w: 5, hale: .7, kara: .5, karaCol: '#080a18', rim2: '#ffab4a', yon2: [1, .2], w2: 6 };
  cam(c, () => a4_isik(F, () => ad(true)));
  // fener yenin ucundan sarkar
  const L = uc, ls = .8 * c.s, sl = Math.sin(fz) * .10; ctx.save(); ctx.translate(L[0], L[1] + 230 * ls); ctx.scale(1, .3); glow(0, 0, 520, PAL.mum, .5); ctx.restore(); ctx.save(); ctx.translate(L[0] + 2, L[1] - 4); ctx.rotate(sl); fener(0, -26 * ls, ls, t, { r: 430, a: .55 }); ctx.restore();
  specks(43, 26, t, 'dust', { col: '#c9d4ff' });
  cam(c, () => a4_isik({ ton: '#7f8cd0', a: .72, rim: '#ffb35a', yon: [1, -.15], w: 6, hale: .4, rim2: '#a9bbff', yon2: [-.3, -1], w2: 4 }, () => a4_kopek(390, 1020, 1.16, t, ss(.05, .5, lt), ss(.55, .95, lt))));
  finish(t, { vig: .6 });
}

// ── dukkan kapisi, icerden (c06–c08 ile ayni kapi). kay: kapinin saga kaymasi. disarida ay + gece sokagi
function a4_kapi(c, t, kay, o) { para(c, .75, () => tahtaDuvar(kay - 300 - 990, kay - 300, -200, 970, '#4a2d22', '#26130d', 5, 110)); ctx.save(); ctx.translate(kay, 0); ctx.save(); ctx.fillStyle = '#2a160e'; para(c, .75, () => ctx.fillRect(-1300, 960, 1100, 700)); ctx.restore(); kapiIc(c, t, o); ctx.restore(); }
// disarisi c07 ile ayni: kapinin tam arkasinda dev dolunay, altinda uyuyan evler
const a4_disari = (c, t) => () => { gok(c, t, 'gece', { ufuk: 980 }); const mx = 985, my = 392, r = 214; glow(mx, my, 640, '#9fb2ff', .7); ctx.fillStyle = '#eef1fc'; ctx.beginPath(); ctx.arc(mx, my, r, 0, TAU); ctx.fill(); ctx.fillStyle = '#d3daf0'; for (const [a, b, q] of [[-.5, -.4, .2], [.55, -.2, .2], [.3, -.72, .13], [-.75, .2, .13], [.72, .35, .12]]) { ctx.beginPath(); ctx.arc(mx + a * r, my + b * r, q * r, 0, TAU); ctx.fill(); }
  evler(600, 1300, () => 900, 4, '#141a3c', '#0d1230', '#ffc766', 58); ctx.fillStyle = '#1b2148'; ctx.fillRect(600, 920, 700, 80); };
const a4_vur = (lt, T) => T.reduce((a, q) => lt >= q ? Math.max(a, Math.exp(-(lt - q) * 16)) : a, 0);
// ═══ c44 · gece, temizlik, tek mum. Kapi calinir, donup kalirsin ═══
function c44(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 950, y: 552, s: 1.03 }, { x: 996, y: 540, s: 1.1 }), w1 = a4_w(135, lt, t), w2 = a4_w(136, lt, t), T = [w1 + .02, w1 + .22, w2 + .14], v = a4_vur(lt, T), don = ss(T[0] + .05, T[0] + .17, lt), dn2 = ss(T[1] - .02, T[1] + .22, lt), ph = Math.min(lt, T[0] + .06) * 11 + .4;
  bulanik(4, () => cam(c, () => { a4_kapi(c, t, 470, { ac: 0, vur: v * 2.4, isikX: 330 }); para(c, .75, () => { glow(1430, 958, 420, '#8fa4ff', .34); ctx.fillStyle = 'rgba(12,6,10,.85)'; for (const q of [1360, 1500]) { ctx.beginPath(); ctx.ellipse(q, 958, 46, 7, 0, 0, TAU); ctx.fill(); }
    raf(-20, 330, 4, .42); raf(-20, 520, 3, .42, { seed: 5 }); for (const q0 of T) for (let i = 0; i < 12; i++) { const q = clamp((lt - q0 - hash(i) * .12) / .6); if (q > 0 && q < 1) { ctx.fillStyle = rgba('#e6d3ae', .6 * (1 - q)); ctx.beginPath(); ctx.arc(1150 + hash(i + 3 + q0) * 560, 70 + q * q * 460, 4 + 9 * hash(i + 6), 0, TAU); ctx.fill(); } } }); }));
  // vurus halkalari
  cam(c, () => { for (const q0 of T) { const q = (lt - q0) / .34; if (q > 0 && q < 1) for (let i = 0; i < 2; i++) { ctx.save(); ctx.globalAlpha = .8 * (1 - q); ctx.strokeStyle = '#fff3d6'; ctx.lineWidth = 7; ctx.lineCap = 'round'; for (const a of [Math.PI, 0]) { ctx.beginPath(); ctx.arc(1440, 520, 70 + i * 40 + 70 * eo(q), a - .5, a + .5); ctx.stroke(); } ctx.restore(); } } });
  cam(c, () => { const L = { ...ISIK.mum, yon: [1, .12], w: 8, hale: .55 }, o = { kim: 'sen', x: 560, y: 748 + 4 * Math.sin(ph) * (1 - don) - 8 * don, s: 1.26, t, faz: 2, havlu: 1, fx: .7 * dn2, don: .02 * Math.sin(ph) * (1 - don) - .025 * don, egik: lerp(.13, -.03, don), kas: lerp(.05, -.95, don), saskin: don > .4, kirp: don > 0 ? 0 : undefined, bak: [lerp(.1, .95, don), lerp(.95, 0, don)], agiz: don > .4 ? 'sikik' : 'duz' };
    duvarGolge(() => portre({ ...o, x: 250, y: 720, s: 1.5 }), .4, 10);
    a4_isik(L, () => portre({ ...o, on: () => { if (don > .4) a4_iriGoz(o, .8 * don, [lerp(.1, .9, dn2), 0]); } }));
    // tezgah: legen, bos fincanlar, bez, mum
    cel(P_rr(-300, 930, 2600, 400, 6), '#6b4026', '#3f2314', 0, -24); for (let i = 0; i < 4; i++) line([[-200, 980 + i * 36], [900, 974 + i * 38], [2200, 982 + i * 36]], 3, rgba(OL, .3)); glow(1090, 960, 640, PAL.mum, .30);
    golge(1420, 1012, 150, .4); a4_isik(L, () => { fincan(1310, 950, .72, { dolu: .25 }); fincan(1456, 962, .72, { dolu: .12, don: -.04 }); 
      const X = 800 + Math.sin(ph) * 92, Y = 962 + Math.cos(ph * 2) * 5, dx = 330 - X, dy = 872 - Y; cel(P_smooth([[X - 80, Y + 50], [X - 40, Y - 2], [X + 60, Y - 26], [X + 136, Y - 4], [X + 172, Y + 34], [X + 120, Y + 66], [X + 20, Y + 74], [X - 50, Y + 72]], .5), '#e9dfca', '#b7ab93', 16, -10, { shade: () => { for (const q of [0, 1, 2]) line([[X + 40 + q * 14, Y + 58 - q * 24], [X + 96, Y + 44 - q * 20], [X + 158, Y + 42 - q * 16]], 3, rgba(OL, .32)); ctx.fillStyle = rgba('#b8443a', .8); poly([[X + 128, Y - 20], [X + 138, Y - 20], [X + 156, Y + 70], [X + 144, Y + 70]]); ctx.fill(); } });
      el({ x: X, y: Y, s: .92, don: Math.atan2(-dx, dy), poz: 'yumruk', kol: Math.hypot(dx, dy) / .92 });
      ctx.save(); ctx.beginPath(); ctx.rect(0, 0, 1400, 932); ctx.clip(); ctx.translate(o.x, o.y); ctx.rotate(o.don); olcek(o.s, () => { cel(P_smooth([[-104, -6], [-150, 22], [-228, 58], [-256, 220], [-248, 470], [-126, 486], [-118, 220], [-70, 60]], .28), '#f4efe4', '#cbc3b2', 30, 0); for (const x of [-222, -190, -158]) line([[x, 70], [x - 4, 260], [x, 460]], 2.6, rgba(OL, .25)); }); ctx.restore();
      cel(P_smooth([[130, 936], [450, 936], [392, 1024], [188, 1024]], .3), PAL.bakir, PAL.bakirSh, 34, 0); cel(P_ell(290, 936, 162, 26), PAL.bakirHi, PAL.bakir, 10, -4); ink(P_ell(290, 934, 136, 18), '#f4f1ea', { lw: 3 }); for (let i = 0; i < 7; i++) { ctx.fillStyle = i % 2 ? '#ffffff' : '#e6e4dd'; ctx.beginPath(); ctx.ellipse(210 + i * 26, 930 - (i % 3) * 5, 22, 13, 0, 0, TAU); ctx.fill(); } });
    ctx.save(); ctx.translate(1090, 1020); ctx.rotate(v * .03 * Math.sin(t * 60)); mum(0, 0, 1.55, t * (1 + .4 * (v > .2 ? 1 : 0)), { isik: true }); ctx.restore(); });
  specks(44, 16, t, 'dust', { col: '#ffe0b0' }); finish(t, { vig: .55 });
}
// kukuletin ic astari: mumun degdigi kenar (yon −1 oldugu icin yerel +x, ekranda sol)
function a4_astar(a) { const P = bez([112, 34], [134, -60], [150, -230], [134, -318], 14).concat(bez([134, -318], [124, -362], [104, -392], [74, -410], 8).slice(1)); taper(P, 30, rgba('#ff8a3a', a * .30), [.25, .55]); taper(P.map(([x, y]) => [x - 3, y]), 13, rgba('#ff9d4c', a * .55), [.25, .6]); taper(P.map(([x, y]) => [x - 6, y + 1]), 4.5, rgba('#ffc27a', a * .9), [.3, .65]); }
// ═══ c45 · iri yari yabanci: once govdesi kapiyi doldurur, sonra lentonun altindan egilip girer ═══
function c45(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 930, y: 560, s: 1.02, r: -.018 }, { x: 985, y: 535, s: 1.1, r: -.03 }), w1 = a4_w(140, lt, t), e = clamp((lt - .02) / (w1 + .06)), kap = lerp(.6, 1, eo((lt + .12) / .4)), in_ = eio(e / .82), kalk = ss(w1 - .02, w1 + .5, lt);
  // once yalniz govdesi gorunur (basi lentonun ustunde kalir) → egilir → iceri girer → dogrulunca kapidan uzundur
  const Y = lerp(182, 884, in_) - 112 * kalk, S = lerp(.90, 1.3, in_) + .06 * kalk, X = lerp(1166, 1170, in_), eg = Math.sin(clamp(e / .95) * Math.PI), gw = ss(.26, .5, e), px = (c.x - 960) * .25, py = (c.y - 540) * .25;
  cam(c, () => { a4_kapi(c, t, 210, { ac: kap, isikX: 40, disari: a4_disari(c, t) }); });
  specks(45, 26, t, 'dust', { col: '#c9d4ff' });
  cam(c, () => { ctx.save(); if (e < .8) { ctx.beginPath(); ctx.rect(lerp(900, 300, gw) + px, 130 + py, lerp(540, 1740, gw), lerp(830, 1100, eio(gw))); ctx.clip(); }
    a4_isik({ ton: '#5f6cb4', a: .85, rim: '#cfdaff', yon: [.15, -1], w: 7, hale: .55, kara: .5, karaCol: '#05060d', rim2: '#ff9a4a', yon2: [-1, .1], w2: 5 }, () => a4_yabanci({ x: X, y: Y, s: S, t, faz: 4, egik: -.2 * eg, don: -.05 * eg, on: () => { a4_astar(.3); ctx.fillStyle = KUK.col[0]; poly([[-368, 690], [317, 690], [356, 1700], [-420, 1700]]); ctx.fill(); ctx.fillStyle = KUK.col[1]; poly([[-368, 690], [-300, 690], [-330, 1700], [-420, 1700]]); ctx.fill(); for (const [a, b] of [[-368, -420], [317, 356], [-252, -300], [-138, -160], [111, 130], [222, 262]]) line([[a, 690], [b, 1700]], 5, rgba('#05060c', .6), false); } })); ctx.restore(); });
  // golgesi yerden sana uzanir, ustune duser
  cam(c, () => { ctx.save(); ctx.fillStyle = `rgba(4,4,12,${.5 * ss(.1, .6, lt)})`; ctx.filter = 'blur(16px)'; poly([[760, 980], [900, 980], [700, 1300], [-300, 1300], [-200, 1080]]); ctx.fill(); ctx.restore(); });
  const kr = ss(.3, .75, e), o = { kim: 'sen', x: 400, y: 952, s: .86, t, faz: 1, havlu: 1, don: -.05 - .06 * kr, egik: -.08 - .17 * kr, bak: [.9, lerp(-.1, -1, kr)], saskin: 1, kas: -.8, kirp: 0, agiz: kr > .3 ? 'acik' : 'sikik', ac: .1 + .4 * kr };
  cam(c, () => a4_isik({ ton: '#cf9a90', a: .62, rim: '#a9bbff', yon: [1, -.6], w: 6, hale: .4, rim2: '#ffab4a', yon2: [-1, .1], w2: 7, kara: .16 * kr }, () => portre({ ...o, on: () => a4_iriGoz(o, .55 + .45 * kr, [.75, lerp(-.2, -.95, kr)]) })));
  finish(t, { vig: .6 });
}

// ═══ c46 · yuzu karanlikta: siyah, tek goz pirilti, titreyen mum ═══
function c46(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 960, y: 548, s: 1.0 }, { x: 945, y: 536, s: 1.065 }), w1 = a4_w(142, lt, t), son = ss(w1 - .1, w1 + .12, lt) * (1 - ss(w1 + .5, w1 + .8, lt)), fl = .8 + .16 * Math.sin(t * 13) * Math.sin(t * 5.1) - .55 * son, gz = ss(w1 + .04, w1 + .26, lt), kp = 1 - .92 * Math.sin(clamp((lt - w1 - .46) / .15) * Math.PI);
  bulanik(11, () => cam(c, () => { a4_kapi(c, t, 420, { ac: 1, isikX: 0, disari: a4_disari(c, t) }); glow(1500, 392, 600, '#9fb2ff', .22); glow(190, 760, 900, PAL.mum, .42 * fl); mum(190, 1150, 3.1, t * 1.2, { isik: false }); }));
  specks(46, 16, t, 'dust', { col: '#c9d4ff' });
  cam(c, () => { a4_isik({ ton: '#7683cc', a: .72, rim: '#dbe4ff', yon: [1, -.5], w: 10, hale: .5, kara: .12 + .3 * son, karaCol: '#05060d', rim2: '#ff9d42', yon2: [-1, .12], w2: 4 + 7 * fl }, () => a4_yabanci({ x: 990, y: 1190, s: 2.5, t, faz: 4, egik: .02 * Math.sin(t), on: () => a4_astar(.62 * fl) }));
    const ex = 990 + 24 * 2.5, ey = 1190 - 240 * 2.5 + Math.sin(t * 1.9 + 4) * 7; ctx.save(); ctx.translate(ex, ey); ctx.scale(1, kp); glow(0, 0, 150, '#ffb45a', .22 * gz); ctx.fillStyle = `rgba(255,238,206,${gz})`; ctx.beginPath(); ctx.ellipse(-4, 0, 13, 9, .2, 0, TAU); ctx.fill(); ctx.strokeStyle = `rgba(214,160,112,${.42 * gz})`; ctx.lineWidth = 5; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(-64, 14); ctx.quadraticCurveTo(2, -42, 68, 8); ctx.stroke(); ctx.restore(); });
  a4_ortu('#05060d', .26 * son, 'source-over'); finish(t, { vig: .7 });
}

// ═══ c47 · parola karanliktan gelir ═══
function c47(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 960, y: 552, s: 1.02 }, { x: 975, y: 540, s: 1.09 }), w1 = a4_w(143, lt, t), w2 = a4_w(146, lt, t), yut = Math.sin(clamp((lt - w2 + .02) / .3) * Math.PI), duy = ss(w1 + .02, w1 + .26, lt), rah = ss(w1 + .75, w1 + 1.1, lt);
  bulanik(7, () => cam(c, () => { a4_kapi(c, t, 560, { ac: 1, isikX: 60, disari: a4_disari(c, t) }); }));
  specks(47, 22, t, 'dust', { col: '#ffe0b0' });
  cam(c, () => { duvarGolge(() => portre({ kim: 'sen', x: 210, y: 800, s: 1.3, t, havlu: 1 }), .4, 10); glow(930, 850, 520, PAL.mum, .2);
    a4_isik({ ton: '#7683cc', a: .8, rim: '#dbe4ff', yon: [1, -.6], w: 8, hale: .5, kara: .28, karaCol: '#05060d', rim2: '#ff9d42', yon2: [-1, .1], w2: 7 }, () => a4_yabanci({ x: 1430, y: 812 - 8 * duy, s: 1.42, t, faz: 4, egik: -.05 + .05 * ss(w1 - .05, w1 + .2, lt) - .03 * ss(w1 + .5, w1 + .9, lt), don: -.02, on: () => a4_astar(.45 + .06 * Math.sin(t * 11)) }));
    const o = { kim: 'sen', x: 490, y: 860 + 8 * yut, s: 1.12, t, faz: 2, havlu: 1, don: -.03 - .02 * duy, egik: -.07 + .07 * yut, bak: [.95, -.4], saskin: 1, kas: lerp(-.5, -.95, duy), agiz: 'sikik', kirp: 0 };
    a4_isik({ ...ISIK.mum, yon: [1, .1], w: 8 }, () => portre({ ...o, on: () => { a4_iriGoz(o, lerp(.35, .95, duy) - .25 * rah - .75 * yut, [.85, lerp(-.5, -.4, duy) + 1.1 * yut]);
      a4_kafa(o, () => { const tk = clamp((lt - .5) / 1.1), yy = lerp(-318, -196, tk * tk); if (tk > 0) { ctx.globalAlpha = Math.min(1, tk * 6); cel(P_smooth([[-88, yy - 20], [-77, yy + 5], [-88, yy + 16], [-99, yy + 5]], .5), '#cfeaf2', '#8fbccb', 4, -3, { lw: 3 }); ctx.globalAlpha = 1; } }); } }));
    mum(930, 1080, 1.5, t); });
  const q = a4_ek(c, 1322, 618); balon('Köpüğü bol olsun.', 850, 196, q[0], q[1], pop(lt, w1 - .02, .24), { size: 68 });
  finish(t, { vig: .55 });
}
