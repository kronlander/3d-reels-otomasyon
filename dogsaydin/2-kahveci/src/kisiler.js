// kisiler.js : yetiskin kuklalar. Birim: tepe y = 0, taban y = 1000, x = 0 orta cizgi. kisi(o) tabani (o.x, o.y)'ye koyar.
// o = { kim, x, y, s (1 = 1000 px boy), t, yon (−1 aynala), giy, kask (true/false),
//       kolSol, kolSag : { ab, bend, el:'yumruk'|'avuc'|'isaret'|'yok', esya: fn }   (izleyicinin solu / sagi)
//       kas (+1 kizgin … −1 uzgun), bak [dx,dy] −1…1, kirp 0…1, agiz: 'duz'|'gulus'|'acik'|'uzgun'|'sirit', ac 0…1 (agiz acikligi),
//       KISI kaydinda biyik: ince dolgun pala uzun tuy yok · sakal: kirli kisa dolgun sivri uzun pis yok (PORTRE ile ayni adlar) · kasKal kas kalinligi (12) · gen yazilmazsa 1, sacHi yazilmazsa sac renginden
//       KISI kaydinda ayrica: ense:false (enseden gorunen sac yok), yuz: fn(K) (yuzun ustune, basligin altina kendi ciziminiz: kirpik, dudak, kirisik, yara; K rehberin 9. bolumunde)
//       KISI'ye yeni kisi, KGIYSI'ye yeni giysi, KBASLIK'a yeni baslik eklenebilir (film klasorunden; ornek: filmler/_sablon/cekimler/b0_kahraman.js)
//       egik (bas, radyan), fx (yuz kaymasi −1…1), yuru (adim fazi, radyan; verilirse yurur), otur (bacaklari cizme), pelerin (ruzgar 0…1), bagli }
// kol acilari: ab = omuzdan disari aci (0 asagi, π/2 yana, π yukari), bend = dirsekten sonra eklenen aci.

const KISI = {
  sen:      { ten: ['#dba377', '#b3784f'], sac: '#1f1511', sacHi: '#3d2c24', biyik: 'ince', sakal: 'yok', giy: 'esnaf', renk: ['#23807c', '#155552'], kask: 'sariksi', gen: .94 },
  murad:    { ten: ['#d39a6e', '#a86d45'], sac: '#17100d', sacHi: '#33261f', biyik: 'dolgun', sakal: 'dolgun', giy: 'kaftan', renk: ['#9d2230', '#6a131f'], kask: 'sorguc', gen: 1.16, boy: 1.08 },
  yabanci:  { ten: ['#d39a6e', '#a86d45'], sac: '#17100d', sacHi: '#33261f', biyik: 'dolgun', sakal: 'dolgun', giy: 'pelerinli', renk: ['#2a2c44', '#171828'], kask: 'kukulet', gen: 1.2, boy: 1.1 },
  baba:     { ten: ['#cf9567', '#a36a43'], sac: '#7d7168', sacHi: '#a59a90', biyik: 'dolgun', sakal: 'yok', giy: 'esnaf', renk: ['#a8642c', '#75421a'], kask: 'sarik', gen: 1 },
  hasan:    { ten: ['#dfa87c', '#b98056'], sac: '#5a4131', sacHi: '#7d6250', biyik: 'dolgun', sakal: 'yok', giy: 'esnaf', renk: ['#6b7f3a', '#475724'], kask: 'kel', gen: 1.12, boy: .92 },
  yeniceri: { ten: ['#c98f62', '#9b633d'], sac: '#241813', sacHi: '#45342b', biyik: 'dolgun', sakal: 'yok', giy: 'yeniceri', renk: ['#a83228', '#731d17'], kask: 'bork2', gen: 1.06 },
  esnaf1:   { ten: ['#d8a076', '#ae754c'], sac: '#3a2a20', sacHi: '#5c483b', biyik: 'dolgun', sakal: 'kisa', giy: 'cubbe', renk: ['#5a4a86', '#3c3060'], kask: 'sarik', gen: 1 },
  esnaf2:   { ten: ['#c88e60', '#9b643d'], sac: '#8b8078', sacHi: '#b1a69b', biyik: 'dolgun', sakal: 'uzun', giy: 'cubbe', renk: ['#3f6d52', '#284a37'], kask: 'sarik', gen: .98 },
  esnaf3:   { ten: ['#e2ae84', '#bb825a'], sac: '#5e3f26', sacHi: '#83603f', biyik: 'ince', sakal: 'yok', giy: 'esnaf', renk: ['#b5872f', '#7f5c1b'], kask: 'takke', gen: .9 },
  esnaf4:   { ten: ['#cf9668', '#a56c44'], sac: '#2a1d16', sacHi: '#4a382e', biyik: 'dolgun', sakal: 'sivri', giy: 'cubbe', renk: ['#8d4a2c', '#5f2e18'], kask: 'sarik', gen: 1.04 },
};

// Film klasorunden eklenen giysiler ve basliklar. Bir ad burada varsa asagidaki hazir cizimlerin yerine o calisir:
//   KGIYSI.ad = ({ G, g, r, t, o, C, ete, tors, kat, hem }) => {…}   kat(acik, koyu) etegi ve govdeyi boyar, ustune ayrinti cizilir; kemer y = 468
//   KBASLIK.ad = (P, t, f, o) => {…}                                 kafa uzayi: yuz x −70…70, tepe y = 6, alin y ≈ 40; f = yuz kaymasi
const KGIYSI = {}, KBASLIK = {};
const sacSh = P => mixc(P.sac, '#0a0605', .42);   // sac/sakal golgesi, kisinin kendi renginden
const kAt = (A, B, f) => [lerp(A[0], B[0], f), lerp(A[1], B[1], f)];
function kolGeo(sg, a, G) {
  const S = [sg * 116 * G, 262], ab = a.ab ?? .22, bend = a.bend ?? -.06, L1 = 176, L2 = 158;
  const d1 = [sg * Math.sin(ab), Math.cos(ab)], E = [S[0] + d1[0] * L1, S[1] + d1[1] * L1], a2 = ab + bend, d2 = [sg * Math.sin(a2), Math.cos(a2)];
  return { S, E, B: [E[0] + d2[0] * L2, E[1] + d2[1] * L2], d1, d2, sg, bend };
}

// eli verilen noktaya goturur. (x,y) govde uzayi: x = 0 orta, tepe y = 0, taban y = 1000; omuz y = 262. sg −1 izleyicinin solu, +1 sagi.
// o.ters: dirsek obur yana kirilir; el basa kalkinca (y < 250) yazin, yoksa dirsek yuzun onune duser. o.G: kisinin gen degeri (1 degilse yazin, yoksa el noktayi tutturamaz). Donus: { ab, bend } → kolSol / kolSag icine yay: { ...kolHedef(1, 40, 240), el: 'avuc' }
function kolHedef(sg, x, y, o = {}) {
  const G = o.G ?? 1, L1 = 176, L2 = 182, u = sg * (x - sg * 116 * G), v = y - 262, d = clamp(Math.hypot(u, v), 26, L1 + L2 - 1), th = Math.atan2(u, v), al = Math.acos(clamp((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1)), ab = th + (o.ters ? -al : al);
  const ex = Math.sin(ab) * L1, ey = Math.cos(ab) * L1, k = d / Math.max(1e-6, Math.hypot(u, v)), a2 = Math.atan2(u * k - ex, v * k - ey); let bend = a2 - ab; while (bend > Math.PI) bend -= TAU; while (bend < -Math.PI) bend += TAU; return { ab, bend };
}
// elin dunyadaki yeri: elde tutulan ve kendi isigi olan esyayi (fener, mum) figurden ayri cizmek icin. o = kisi()'ye verdiginiz nesnenin aynisi (don ve yon haric), sg −1 sol, +1 sag
function elYeri(o, sg) { const P = KISI[o.kim || 'sen'], a = { ...((sg < 0 ? o.kolSol : o.kolSag) || {}) }, A = kolGeo(sg, a, P.gen ?? 1), k = o.s * (P.boy || 1), hop = o.yuru != null ? -Math.abs(Math.cos(o.yuru)) * 14 : 0; return [o.x + (A.B[0] + A.d2[0] * 24) * k, o.y + (A.B[1] + A.d2[1] * 24 - (OTUR_Y[o.otur] || 1000) + hop) * k]; }
// yay cekme pozu (saga nisan): k = gerilme 0…1, eg = nisan egimi (+ yukari). kisi({...yayPoz(k), …})
function yayPoz(k, eg = 0, okVar = true) { const a = Math.PI / 2 + eg, r = 358 - (30 + k * 40) - 10 - k * 330; return { onde: 'sol', kolSag: { ab: a, bend: 0, esya: yayEl(k, okVar) }, kolSol: { ...kolHedef(-1, 116 + Math.sin(a) * r, 262 + Math.cos(a) * r), el: 'yumruk' } }; }

// otur: 'at' (kalca (x,y)'de, bacagi at() cizer) | 'taht' (tabanlar (x,y)'de) | 'bagdas' (yerde bagdas, (x,y) yere degen nokta)
const OTUR_Y = { at: 505, taht: 812, bagdas: 612 };
function kisi(o) {
  const P = KISI[o.kim || 'sen'], G = P.gen ?? 1, t = o.t || 0, giy = o.giy || P.giy, C = { sk: P.ten[0], sh: P.ten[1] }, r = o.renk || P.renk || [PAL.kizil, PAL.kizilSh];
  const yr = o.yuru, adim = yr != null ? Math.sin(yr) : 0, hop = yr != null ? -Math.abs(Math.cos(yr)) * 14 : 0;
  if (P.sac && !P.sacHi) P.sacHi = mixc(P.sac, '#ffffff', .16);
  ctx.save(); ctx.translate(o.x, o.y); if (o.yon === -1) ctx.scale(-1, 1); ctx.rotate(o.don || 0);
  olcek(o.s * (P.boy || 1), () => {
    ctx.translate(0, -(OTUR_Y[o.otur] || 1000) + hop);
    const kL = { ...(o.kolSol || {}) }, kR = { ...(o.kolSag || {}) };
    if (yr != null) { if (!o.kolSol) kL.ab = .16 - adim * .16; if (!o.kolSag) kR.ab = .16 + adim * .16; }
    const br = Math.sin(t * 2.1 + (o.faz || 0)) * .5 + .5;     // nefes 0…1
    const AL = kolGeo(-1, kL, G), AR = kolGeo(1, kR, G);
    if (o.arka) o.arka();                                       // sirtta: sadak, yay (gövde uzayi)
    if (o.pelerin !== false && (giy === 'zirh' || o.pelerin != null)) { ctx.save(); const py = { taht: .80, bagdas: .58 }[o.otur] || 1; ctx.translate(0, 226); ctx.scale(1, py); ctx.translate(0, -226); kPelerin(G, t, o.pelerin ?? .25, giy === 'zirh' ? [PAL.kizil, PAL.kizilSh] : giy === 'imparator' ? [PAL.mor, PAL.morSh] : r); ctx.restore(); }
    if (!o.otur) kBacak(G, giy, adim, C); else if (o.otur !== 'at') kOtur(G, giy, r, o.otur);
    ctx.save(); ctx.translate(0, 470); ctx.scale(1, 1 + .008 * br); ctx.translate(0, -470);
    kGovde(G, giy, r, t, o, C);
    ctx.restore();
    // bas
    ctx.save(); ctx.translate(0, 206 - br * 2.2); ctx.rotate(o.egik || 0); const hb = 1.12 * (P.bas || 1); ctx.scale(hb, hb); ctx.translate(0, -206);
    kBas(P, C, o, t);
    ctx.restore();
    for (const [A, a] of (o.onde === 'sol' ? [[AR, kR], [AL, kL]] : [[AL, kL], [AR, kR]])) kKol(A, a, G, giy, r, C, o, t);
    if (o.on) o.on({ AL, AR });
  });
  ctx.restore();
}

// ── pelerin, bacak ──────────────────────────────────────────────────────────────────────────
// yandan kosan kisi, saga. (x,y) yere bastigi nokta. Dizli iki bacak kendi cizimi; giysi kalcada biter (uzun cubbe ceket gibi gorunur).
// kosan({ kisi() secenekleri, faz, pantolon:[acik,golge], cizme:[acik,golge], hiz: adim hizi (14), yon: −1 sola })
const kosuPozu = p => { const k = Math.sin(p); return { don: .19 + .02 * k, fx: .8, bak: [.9, 0], kas: .7, onde: 'sol', kolSol: { ab: .48 - .63 * k, bend: -1.45 - .25 * k }, kolSag: { ab: .40 - .55 * k, bend: 1.45 - .25 * k } }; };
function kosan(o) {
  const p = (o.t || 0) * (o.hiz ?? 14) + (o.faz || 0), G = kosuPozu(p), s = o.s, [pr, ps] = o.pantolon || ['#4b3a30', '#352820'], [cr, cs] = o.cizme || [PAL.deri, PAL.deriSh];
  const bacak = q => { const u = .22 + .78 * Math.sin(q), v = u - .22 - 1.45 * Math.pow(Math.max(0, Math.cos(q - .25)), 1.3), D = [Math.sin(u) * 236, Math.cos(u) * 236]; return { D, A: [D[0] + Math.sin(v) * 232, D[1] + Math.cos(v) * 232], v }; };   // D diz, A bilek
  const L = [bacak(p), bacak(p + Math.PI)], alt = Math.max(L[0].A[1], L[1].A[1]), hop = 26 * Math.cos(p + .5) ** 2;                                  // alt: yere en yakin ayak, hop: havada kalis
  kisi({ ...G, ...o, otur: 'at', y: o.y - (alt + 32 + hop) * s, arka: () => { ctx.save(); ctx.translate(0, 478); ctx.rotate(-G.don);
    L.forEach((b, i) => { const x = i ? 14 : -14, r = c => i ? c : mixc(c, '#000000', .28), [dx, dy] = b.D, [ax, ay] = b.A;                          // once uzaktaki (koyu) bacak
      ctx.save(); ctx.translate(x + ax, ay); ctx.rotate(-b.v * .75 - .05); cel(P_smooth([[-38, -110], [38, -110], [38, -10], [84, 26], [86, 52], [-38, 52], [-42, 0]], .3), r(cr), r(cs), 12, 0); ctx.restore();   // cizme
      cel(P_limb([x + dx, dy], [x + ax, ay - 40], 42, 35), r(pr), r(ps), 10, 0); cel(P_limb([x, 0], [x + dx, dy], 56, 43), r(pr), r(ps), 12, 0); });  // baldir, uyluk
    ctx.restore(); } });
}
function kPelerin(G, t, w, col) {
  const s = Math.sin(t * 1.7) * 14 * w, u = Math.sin(t * 2.3 + 1) * 10 * w, k = 1 + w * .5;
  const P = [[-118 * G, 226], [118 * G, 226], [160 * G * k + s * .4, 520], [205 * G * k + s, 900 + u], [110 * G, 922 - u], [0, 900 + u * .6], [-110 * G, 922 + u], [-205 * G * k + s, 900 - u], [-160 * G * k + s * .4, 520]];
  cel(P_smooth(P, .45), col[0], col[1], 46, 0);
  for (const f of [-.72, -.42, .42, .72]) line([[f * 130 * G, 300], [f * 205 * G * k + s * .7, 620], [f * 235 * G * k + s, 890]], 2.6, rgba(OL, .45));
}
function kBacak(G, giy, adim, C) {
  if (giy === 'pelerinli') return; const cizme = giy === 'yeniceri' ? ['#b5402f', '#7f2619'] : giy === 'imparator' ? ['#a5273a', '#7a1a2a'] : giy === 'gomlek' ? ['#54402f', '#3a2b1e'] : [PAL.deri, PAL.deriSh], pan = giy === 'beyaz' ? [PAL.keten, PAL.ketenSh] : giy === 'gomlek' ? ['#5c5147', '#423930'] : ['#4b3a30', '#352820'];
  for (const sg of [-1, 1]) {
    const x = sg * 52 * G, dx = sg * adim * 30, dy = Math.max(0, sg * adim) * -26;
    cel(P_seg([x, 640], [x + dx * .7, 860 + dy * .5], 82 * G, 70 * G, 18), pan[0], pan[1], 14, 0);
    const b = x + dx, y = dy;
    cel(P_smooth([[b - 41 * G, 806 + y], [b + 41 * G, 806 + y], [b + 40 * G, 930 + y], [b + sg * 14 + 50 * G, 978 + y], [b + sg * 14 + 48 * G, 1000 + y], [b + sg * 4 - 48 * G, 1000 + y], [b - 41 * G, 940 + y]], .3), cizme[0], cizme[1], 13, 0);
    line([[b - 40 * G, 834 + y], [b, 842 + y], [b + 40 * G, 834 + y]], 2.6, rgba(OL, .55));
    if (giy === 'zirh') cel(P_rr(b - 44 * G, 800 + y, 88 * G, 20, 8), PAL.altin, PAL.altinSh, 8, 0, { lw: 3 });
  }
}
// oturan bacaklar: kaftanin rengi dizlerin ustune ortulur
function kOtur(G, giy, r, tip) {
  const c = giy === 'zirh' ? [PAL.kizil, PAL.kizilSh] : giy === 'beyaz' ? [PAL.keten, PAL.ketenSh] : giy === 'imparator' ? [PAL.mor, PAL.morSh] : r, cz = giy === 'imparator' ? ['#a5273a', '#7a1a2a'] : [PAL.deri, PAL.deriSh];
  if (tip === 'taht') for (const sg of [-1, 1]) {
    cel(P_seg([sg * 74 * G, 610], [sg * 80 * G, 760], 78 * G, 70 * G, 16), cz[0], cz[1], 14, 0); cel(P_smooth([[sg * 80 * G - 40, 744], [sg * 80 * G + 40, 744], [sg * 88 * G + 48, 790], [sg * 88 * G + 44, 812], [sg * 88 * G - 48, 812], [sg * 80 * G - 44, 780]], .35), cz[0], cz[1], 12, 0);
    cel(P_smooth([[sg * 6, 480], [sg * 112 * G, 480], [sg * 138 * G, 560], [sg * 130 * G, 650], [sg * 76 * G, 672], [sg * 22, 650], [sg * 8, 560]], .4), c[0], c[1], 20, -12);
  } else {
    for (const sg of [-1, 1]) cel(P_smooth([[sg * 4, 500], [sg * 120 * G, 506], [sg * 212 * G, 556], [sg * 214 * G, 602], [sg * 120 * G, 614], [sg * -30, 600]], .45), c[0], c[1], 22, -10);
    for (const sg of [-1, 1]) cel(P_smooth([[sg * 8, 572], [sg * 62, 566], [sg * 86, 590], [sg * 70, 612], [sg * 6, 612]], .4), cz[0], cz[1], 9, 0);
  }
}
// ── govde ───────────────────────────────────────────────────────────────────────────────────
function kGovde(G, giy, r, t, o, C) {
  const g = v => v * G, sal = Math.sin(t * 1.9) * 4;
  // etek (kaftan diz alti)
  const hem = o.otur ? (o.otur === 'at' ? 560 : 545) : giy === 'gomlek' ? 700 : giy === 'esnaf' ? 610 : giy === 'yeniceri' ? 760 : giy === 'pelerinli' ? 985 : giy === 'cubbe' || giy === 'imparator' ? 930 : giy === 'zirh2' || giy === 'bizans' ? 720 : 800, hw = o.otur ? 132 : giy === 'cubbe' || giy === 'imparator' ? 150 : giy === 'gomlek' ? 128 : giy === 'esnaf' ? 118 : giy === 'pelerinli' ? 190 : 160;
  const ey = o.otur === 'at' ? 508 : 560;   // atta ve kosarken etek kisa
  const ete = P_smooth([[g(-96), 452], [g(96), 452], [g(118), ey], [g(hw) + sal, hem - 14], [g(hw * .5), hem + 6], [sal, hem - 4], [g(-hw * .5), hem + 8], [g(-hw) + sal, hem - 12], [g(-118), ey]], .35);
  const tors = P_smooth([[g(-40), 200], [g(40), 200], [g(98), 218], [g(124), 262], [g(116), 360], [g(98), 474], [g(-98), 474], [g(-116), 360], [g(-124), 262], [g(-98), 218]], .3);
  const kat = (col, sh) => { cel(ete, col, sh, 34, 0, { shade: () => { for (const f of [-.6, -.2, .25, .62]) line([[g(f * 80), 500], [g(f * hw * .92) + sal * .6, hem]], 2.8, rgba(OL, .32)); } }); cel(tors, col, sh, 30, 0); };
  if (KGIYSI[giy]) { KGIYSI[giy]({ G, g, r, t, o, C, ete, tors, kat, hem }); return; }
  if (giy === 'zirh') {
    kat(PAL.kizil, PAL.kizilSh);
    bant(ete, () => { ctx.fillStyle = PAL.altin; ctx.fillRect(-300, hem - 44, 600, 30); ctx.fillStyle = PAL.kizilSh; for (let i = -9; i <= 9; i++) { ctx.beginPath(); ctx.arc(i * 26 + sal, hem - 29, 6, 0, TAU); ctx.fill(); } });
    // lamel zirh: govde + dizlere inen iki etek parcasi
    if (!o.otur) for (const sg of [-1, 1]) { const yan = P_smooth([[sg * g(12), 470], [sg * g(104), 470], [sg * g(128), 600], [sg * g(134) + sal * .5, 672], [sg * g(24), 690]], .25); cel(yan, '#5d6b78', '#434f5b', 12, 0, { shade: () => lamel(yan, sg * g(74), 470, 9, G) }); }
    cel(tors, '#687886', '#4a5764', 26, 0, { shade: () => lamel(tors, 0, 212, 13, G) });
    // gogus: altin yaka + turkuaz tas
    cel(P_smooth([[g(-62), 200], [g(62), 200], [g(50), 238], [0, 262], [g(-50), 238]], .4), PAL.altin, PAL.altinSh, 8, 0);
    ink(P_ell(0, 240, 12, 12), PAL.turkuaz, { lw: 3 });
    // carpraz kayis (sadak kayisi)
    cel(P_seg([g(92), 214], [g(-104), 452], 26, 26, 6), PAL.deri, PAL.deriSh, 0, 6);
    kKemer(G, PAL.deri, PAL.deriSh, 'yildiz');
  } else if (giy === 'esnaf') {
    kat('#efe4cb', '#c7b795');
    for (const sg of [-1, 1]) { const yn = P_smooth([[sg * g(26), 198], [sg * g(98), 218], [sg * g(124), 262], [sg * g(116), 360], [sg * g(104), 560], [sg * g(50), 566], [sg * g(46), 360]], .3); cel(yn, r[0], r[1], sg > 0 ? 12 : 30, 0, { shade: () => { ctx.strokeStyle = PAL.altin; ctx.lineWidth = 9; smooth([[sg * g(29), 200], [sg * g(47), 360], [sg * g(52), 566]], false, .5); ctx.stroke(); } }); }
    cel(P_rr(g(-104), 440, g(208), 50, 9), '#b5402f', '#7f2619', 0, 8, { shade: () => { ctx.fillStyle = '#e0a93f'; ctx.fillRect(-200, 456, 400, 6); ctx.fillRect(-200, 470, 400, 6); } });
    if (o.onluk) cel(P_smooth([[g(-86), 486], [g(86), 486], [g(100), 700], [g(-100), 700]], .15), '#7d4a28', '#58311a', 26, 0);
  } else if (giy === 'yeniceri') {
    kat(r[0], r[1]); for (let i = 0; i < 6; i++) line([[g(-52), 232 + i * 36], [g(52), 232 + i * 36]], 9, '#e0a93f', false); line([[0, 204], [0, 440]], 3.4, rgba(OL, .6), false);
    if (!o.otur) cel(P_smooth([[g(-20), 474], [g(-96), 480], [g(-150), 640], [g(-96), 700]], .3), '#efe4cb', '#c7b795', 10, 0);
    kKemer(G, PAL.deri, PAL.deriSh, 'sade');
  } else if (giy === 'pelerinli') {
    kat(r[0], r[1]); for (const f of [-.55, .1, .5]) line([[g(f * 60), 300], [g(f * 200), 640], [g(f * 330) + sal, 976]], 4, rgba('#05060c', .5)); ink(P_ell(0, 236, 13, 13), '#b98a3a', { lw: 3.4 });
  } else if (giy === 'zirh2') {
    kat(r[0], r[1]);
    cel(tors, '#8b6c4c', '#69503a', 24, 0, { shade: () => lamel(tors, 0, 216, 11, G, '#a08160', '#5a4430') });
    kKemer(G, PAL.deri, PAL.deriSh, 'sade');
  } else if (giy === 'bizans') {
    kat(r[0], r[1]);
    cel(tors, '#b9984f', '#8f7236', 24, 0, { shade: () => pul(tors, G, '#d3b469', '#7c6330') });
    for (let i = -4; i <= 4; i++) cel(P_rr(g(i * 24) - g(11), 470, g(22), 120, [0, 0, 8, 8]), '#9a7d3e', '#745c2a', 6, 0, { lw: 3 });
    kKemer(G, '#6a1f29', '#4d141c', 'sade');
  } else if (giy === 'beyaz') {
    kat(PAL.keten, PAL.ketenSh);
    line([[g(-30), 204], [g(6), 300], [g(34), 440]], 3.4, rgba(OL, .7)); line([[g(34), 204], [g(16), 262], [g(6), 300]], 3.4, rgba(OL, .7));
    line([[g(36), 476], [g(48), Math.min(620, hem)], [g(56), hem - 8]], 3, rgba(OL, .5));
    kKemer(G, '#cbbfa8', '#a89b83', 'dugum');
  } else if (giy === 'kaftan') {
    kat(r[0], r[1]);
    // capraz kapanan yaka, kenar bandi, tiraz
    const yaka = P_smooth([[g(-52), 198], [g(-22), 198], [g(40), 330], [g(74), 470], [g(44), 470], [g(4), 340]], .35); cel(yaka, PAL.altin, PAL.altinSh, 5, 0, { lw: 3.4 });
    const yaka2 = P_smooth([[g(52), 198], [g(24), 198], [g(2), 262], [g(16), 292]], .3); cel(yaka2, PAL.altin, PAL.altinSh, 5, 0, { lw: 3.4 });
    const on = o.otur ? P_smooth([[g(44), 474], [g(74), 474], [g(80), hem - 4], [g(52), hem - 2]], .2) : P_smooth([[g(44), 474], [g(74), 474], [g(92), 640], [g(96) + sal, hem - 6], [g(64) + sal, hem - 2], [g(62), 640]], .3); cel(on, PAL.altin, PAL.altinSh, 5, 0, { lw: 3.4 });
    if (!o.otur) for (let i = 0; i < 7; i++) { const f = i / 6; ctx.fillStyle = r[1]; ctx.beginPath(); ctx.arc(lerp(g(60), g(80), f) + sal * f, lerp(510, hem - 26, f), 5.5, 0, TAU); ctx.fill(); }
    bant(ete, () => { ctx.fillStyle = PAL.altin; ctx.fillRect(-300, hem - 40, 600, 26); });
    kKemer(G, PAL.deri, PAL.deriSh, 'yildiz');
  } else if (giy === 'cubbe') {
    kat('#d9ccb2', '#b5a685');
    for (const sg of [-1, 1]) { const yn = P_smooth([[sg * g(30), 200], [sg * g(100), 218], [sg * g(128), 270], [sg * g(120), 470], ...(o.otur ? [[sg * g(134), hem], [sg * g(46), hem + 4]] : [[sg * g(150) + sal, 700], [sg * g(166) + sal, 936], [sg * g(56) + sal, 940], [sg * g(42), 600]]), [sg * g(26), 330]], .3);
      cel(yn, r[0], r[1], sg > 0 ? 14 : 34, 0); line([[sg * g(34), 220], [sg * g(34), 420], ...(o.otur ? [[sg * g(44), hem]] : [[sg * g(50), 700], [sg * g(62) + sal, 930]])], 5, PAL.altin); }
    line([[g(-24), 470], [g(24), 470]], 12, PAL.deri, false);
  } else if (giy === 'imparator') {
    kat(PAL.mor, PAL.morSh);
    // loros: altin islemeli serit, boyundan asagi ve omuzdan capraz
    const lo = P_smooth([[g(-30), 200], [g(30), 200], [g(32), 560], [g(36), hem - 6], [g(-36), hem - 6], [g(-32), 560]], .1), mucevher = (x, y, i) => { ink(P_rr(x - 10, y - 10, 20, 20, 5), i % 2 ? '#b3263b' : '#2f7fa8', { lw: 2.6 }); };
    cel(lo, PAL.altin, PAL.altinSh, 10, 0); for (let i = 0; 262 + i * 84 < hem - 20; i++) mucevher(0, 262 + i * 84, i);
    cel(P_smooth([[g(-112), 224], [g(-40), 200], [g(40), 200], [g(112), 224], [g(118), 262], [g(48), 250], [g(-48), 250], [g(-118), 262]], .3), PAL.altin, PAL.altinSh, 8, 0);
    for (const x of [-86, -46, 46, 86]) mucevher(g(x), 230 + Math.abs(x) * .06, x > 0 ? 1 : 0);
    bant(ete, () => { ctx.fillStyle = PAL.altin; ctx.fillRect(-300, hem - 46, 600, 34); ctx.fillStyle = '#b3263b'; for (let i = -9; i <= 9; i++) { poly([[i * 34 - 8, hem - 29], [i * 34, hem - 40], [i * 34 + 8, hem - 29], [i * 34, hem - 18]]); ctx.fill(); } });
    cel(P_rr(g(-102), 446, g(204), 34, 8), PAL.altin, PAL.altinSh, 0, 6);
  } else if (giy === 'gomlek') {
    const y = P_smooth([[g(-96), 452], [g(96), 452], [g(118), 560], [g(128), 700], [g(96), 676], [g(70), 712], [g(36), 680], [0, 716], [g(-40), 682], [g(-76), 714], [g(-128), 690], [g(-118), 560]], .12);
    cel(y, r[0], r[1], 28, 0); cel(tors, r[0], r[1], 28, 0);
    ink(P_poly([[g(-34), 198], [g(34), 198], [g(4), 296]]), C.sk, { shade: () => { ctx.fillStyle = C.sh; ctx.fillRect(-60, 190, 46, 120); } });
    for (const [a, b] of [[[-70, 330], [-40, 352]], [[52, 396], [84, 380]], [[-80, 600], [-54, 622]]]) line([[g(a[0]), a[1]], [g(b[0]), b[1]]], 3, rgba(OL, .6));
    kKemer(G, '#4a3626', '#33251a', 'ip');
  }
  if (o.bagli) for (let i = 0; i < 3; i++) { const yy = 318 + i * 44; cel(P_seg([g(-130), yy + 6], [g(130), yy - 8], 20, 20, 9), '#c9a56a', '#9a7a45', 0, 4, { lw: 3.4 }); for (let j = -6; j <= 6; j++) line([[g(j * 19) - 5, yy - 9], [g(j * 19) + 6, yy + 7]], 2, rgba(OL, .45), false); }
}
const bant = (path, fn) => { ctx.save(); path(); ctx.clip(); fn(); ctx.restore(); path(); ctx.strokeStyle = OL; ctx.lineWidth = LW * LWK; ctx.stroke(); };
// lamel siralari (kucuk dikey levhalar)
function lamel(path, cx, y0, n, G, hi = '#8b9aa7', lo = '#3d4852') {
  const h = 22, w = 21; for (let r = 0; r < n; r++) for (let i = -8; i <= 8; i++) { const x = cx + (i + (r % 2) * .5) * w * Math.max(.75, G), y = y0 + r * h;
    ctx.beginPath(); ctx.roundRect(x - w * .44, y, w * .84, h + 5, [2, 2, 7, 7]); ctx.strokeStyle = lo; ctx.lineWidth = 2.4; ctx.stroke(); ctx.fillStyle = rgba(hi, .55); ctx.fillRect(x - w * .1, y + 3, w * .3, h - 8); }
}
function pul(path, G, hi, lo) { const w = 24; for (let r = 0; r < 14; r++) for (let i = -7; i <= 7; i++) { const x = (i + (r % 2) * .5) * w, y = 206 + r * 19; ctx.beginPath(); ctx.arc(x, y, w * .52, 0, Math.PI); ctx.strokeStyle = lo; ctx.lineWidth = 2.4; ctx.stroke(); ctx.fillStyle = rgba(hi, .5); ctx.fillRect(x - 2, y + 1, 5, 7); } }
function kKemer(G, a, b, tip) {
  const g = v => v * G; cel(P_rr(g(-104), 446, g(208), 44, 9), a, b, 0, 7);
  if (tip === 'yildiz') {   // sekiz kollu Selcuklu yildizi
    const yl = R => { const P = []; for (let i = 0; i < 16; i++) { const rr = i % 2 ? R * .76 : R, an = i / 16 * TAU + TAU / 32; P.push([Math.cos(an) * rr, 468 + Math.sin(an) * rr]); } return P; };
    cel(P_poly(yl(31)), PAL.altin, PAL.altinSh, 5, 4); ink(P_ell(0, 468, 11, 11), PAL.turkuaz, { lw: 3 });
    for (const x of [-78, -52, 52, 78]) ink(P_rr(g(x) - 7, 460, 14, 16, 4), PAL.altin, { lw: 2.4 });
    for (const x of [-62, 62]) { cel(P_rr(g(x) - 6, 488, 12, 46, 5), a, b, 3, 0, { lw: 3 }); ink(P_ell(g(x), 538, 7, 7), PAL.altin, { lw: 2.4 }); }
  } else if (tip === 'sade') ink(P_rr(-20, 450, 40, 36, 6), PAL.altin, { lw: 3.4 });
  else if (tip === 'dugum') { cel(P_ell(g(44), 470, 17, 15), a, b, 4, 0, { lw: 3.4 }); cel(P_seg([g(48), 480], [g(62), 574], 16, 20, 5), a, b, 4, 0, { lw: 3.4 }); cel(P_seg([g(38), 480], [g(34), 556], 15, 18, 5), a, b, 4, 0, { lw: 3.4 }); }
}
// ── kol ─────────────────────────────────────────────────────────────────────────────────────
function kKol(A, a, G, giy, r, C, o, t) {
  const { S, E, B, d1, d2, sg } = A, k = Math.max(.72, G);
  const kum = giy === 'zirh' ? [PAL.kizil, PAL.kizilSh] : giy === 'beyaz' || giy === 'esnaf' ? ['#efe4cb', '#c7b795'] : giy === 'imparator' ? [PAL.mor, PAL.morSh] : r, n = [-d1[1], d1[0]], m = [-d2[1], d2[0]];
  const pc = giy === 'cubbe' || giy === 'imparator' || giy === 'pelerinli' ? 52 : giy === 'esnaf' ? 40 : 34;      // genis kol agzi
  const ust = P_limb([S[0] - d1[0] * 4, S[1] - d1[1] * 4], E, 43 * k, 34 * k), son = kAt(E, B, giy === 'gomlek' ? .98 : .95), alt = P_limb(E, son, giy === 'gomlek' ? 30 * k : 34 * k, giy === 'gomlek' ? 24 * k : pc * .92 * k);
  for (const q of [ust, alt]) { q(); ctx.strokeStyle = OL; ctx.lineWidth = LW * 2 * LWK; ctx.lineJoin = 'round'; ctx.stroke(); }
  const ac = giy === 'gomlek' ? [C.sk, C.sh] : kum; cel(alt, ac[0], ac[1], 15, 0, { noStroke: true }); cel(ust, kum[0], kum[1], 21, 0, { noStroke: true });
  if (giy === 'gomlek') { const e = kAt(S, E, .94); line([[e[0] - n[0] * 34 * k, e[1] - n[1] * 34 * k], [e[0] + d1[0] * 8, e[1] + d1[1] * 8], [e[0] + n[0] * 34 * k, e[1] + n[1] * 34 * k]], 4, OL); }
  else { const h = Math.abs(A.bend) > .5 ? 1 : .55, dd = [d1[0] - d2[0], d1[1] - d2[1]], sgn = (dd[0] * n[0] + dd[1] * n[1]) >= 0 ? 1 : -1; for (const f of [.5, .95]) line([[E[0] + n[0] * sgn * -33 * k, E[1] + n[1] * sgn * -33 * k], [E[0] + (n[0] * sgn * -8 + d2[0] * 16 * (f - .7)) * k, E[1] + (n[1] * sgn * -8 + d2[1] * 16 * (f - .7)) * k]], 2.6 * h + .8, rgba(OL, .5), false); }
  if (giy === 'kaftan' || giy === 'zirh' || giy === 'imparator') { const p = kAt(S, E, .5), q = kAt(S, E, .66); cel(P_seg(p, q, 86 * k, 82 * k, 5), PAL.altin, PAL.altinSh, 10, 0, { lw: 3.4 }); }   // tiraz
  if (giy === 'zirh' || giy === 'bizans' || giy === 'zirh2') {      // kolluk
    const cc = giy === 'zirh' ? [PAL.celik, PAL.celikSh] : giy === 'bizans' ? ['#b9984f', '#8f7236'] : [PAL.deri, PAL.deriSh];
    cel(P_seg(kAt(E, B, .3), kAt(E, B, .96), 80 * k, 68 * k, 10), cc[0], cc[1], 14, 0);
    for (const f of [.42, .84]) { const p = kAt(E, B, f); line([[p[0] - m[0] * 34 * k, p[1] - m[1] * 34 * k], [p[0] + m[0] * 34 * k, p[1] + m[1] * 34 * k]], giy === 'zirh' ? 7 : 3, giy === 'zirh' ? PAL.altin : rgba(OL, .5), false); }
  } else if (giy === 'kaftan' || giy === 'imparator' || giy === 'cubbe') cel(P_seg(kAt(E, B, .84), kAt(E, B, .99), pc * 2 * k, pc * 2 * k, 5), PAL.altin, PAL.altinSh, 8, 0, { lw: 3.4 });
  // omuzluk
  if (giy === 'zirh') for (let i = 1; i >= 0; i--) { const p = [S[0] + d1[0] * (i * 34 - 10), S[1] + d1[1] * (i * 34 - 10) - 6], w = 60 - i * 4;
    const pl = P_smooth([[p[0] - n[0] * w + d1[0] * 22, p[1] - n[1] * w + d1[1] * 22], [p[0] - n[0] * w * .8 - d1[0] * 26, p[1] - n[1] * w * .8 - d1[1] * 26], [p[0] - d1[0] * 42, p[1] - d1[1] * 42], [p[0] + n[0] * w * .8 - d1[0] * 26, p[1] + n[1] * w * .8 - d1[1] * 26], [p[0] + n[0] * w + d1[0] * 22, p[1] + n[1] * w + d1[1] * 22], [p[0] + d1[0] * 34, p[1] + d1[1] * 34]], .5);
    cel(pl, i ? PAL.celikSh : PAL.celik, i ? '#5a626c' : PAL.celikSh, 16, 4); if (!i) ink(P_ell(p[0], p[1] - 4, 10, 10), PAL.altin, { lw: 3 }); }
  // el + esya
  const el = a.el || 'yumruk', F = [B[0] + d2[0] * 24, B[1] + d2[1] * 24], ang = Math.atan2(d2[1], d2[0]) - Math.PI / 2;
  if (el === 'yok') return;
  ctx.save(); ctx.translate(F[0], F[1]); ctx.rotate(ang);
  if (a.esya) { ctx.save(); a.esya(sg, t); ctx.restore(); }                                        // esya elin arkasinda cizilir; +y kolun uzantisi
  const e = k;
  if (el === 'yumruk') { cel(P_rr(-27 * e, -26 * e, 54 * e, 54 * e, 18 * e), C.sk, C.sh, -8 * sg * (o.yon || 1), 0); for (let i = 0; i < 3; i++) line([[(-15 + i * 14) * e, 12 * e], [(-15 + i * 14) * e, 25 * e]], 2.4, rgba(OL, .55), false); cel(P_ell(-sg * 23 * e, -2, 10 * e, 16 * e, sg * .3), C.sk, C.sh, 3, 0, { lw: 3.4 }); }
  else if (el === 'avuc') { cel(P_ell(-sg * 26 * e, 6 * e, 9 * e, 20 * e, sg * .7), C.sk, C.sh, 3, 0); for (let i = 0; i < 4; i++) cel(P_limb([(-17 + i * 11.5) * e, 18 * e], [(-19 + i * 13) * e, (44 - Math.abs(i - 1.4) * 5) * e], 7.5 * e, 6.5 * e), C.sk, C.sh, 3, 0, { lw: 3.4 }); cel(P_rr(-25 * e, -22 * e, 50 * e, 46 * e, 16 * e), C.sk, C.sh, 6, 0); }
  else if (el === 'isaret') { cel(P_limb([10 * e, 14 * e], [12 * e, 62 * e], 8.5 * e, 7 * e), C.sk, C.sh, 3, 0); cel(P_rr(-25 * e, -24 * e, 50 * e, 48 * e, 17 * e), C.sk, C.sh, 7, 0); for (let i = 0; i < 2; i++) line([[(-13 + i * 13) * e, 10 * e], [(-13 + i * 13) * e, 23 * e]], 2.4, rgba(OL, .55), false); }
  if (a.esyaOn) { ctx.save(); a.esyaOn(sg, t); ctx.restore(); }                                    // elin onunde
  ctx.restore();
}
// ── bas ─────────────────────────────────────────────────────────────────────────────────────
const K_BAS = [[0, 6], [40, 12], [63, 36], [70, 76], [68, 112], [60, 146], [42, 174], [0, 190], [-42, 174], [-60, 146], [-68, 112], [-70, 76], [-63, 36], [-40, 12]];
function kBas(P, C, o, t) {
  const fx = (o.fx || 0) * 13, kas = o.kas ?? .05, bak = o.bak || [0, 0], kp = o.kirp ?? kirp(t, (o.faz || 0) + 3), kask = o.kask === false ? null : (typeof o.kask === 'string' ? o.kask : P.kask), ruz = Math.sin(t * 1.8) * 5;
  // arkadaki sac + orguler
  if (kask === 'migfer' || kask === 'bizans' || kask === 'selcuk') { const zz = kask === 'selcuk' ? [PAL.celikSh, '#5a626c'] : kask === 'bizans' ? ['#8f7236', '#6b5426'] : ['#6f665d', '#4f4842'];   // enselik
    cel(P_smooth([[-76, 66], [76, 66], [92, 150], [84, 214], [0, 226], [-84, 214], [-92, 150]], .35), zz[0], zz[1], 16, 0, { shade: () => { ctx.strokeStyle = rgba(OL, .35); ctx.lineWidth = 2; for (let y = 84; y < 226; y += 13) { ctx.beginPath(); ctx.moveTo(-96, y); ctx.lineTo(96, y); ctx.stroke(); } } }); }
  else if (P.ense !== false && P.kask !== 'sarik' && kask !== 'dagin' && kask !== 'kel') cel(P_smooth([[-74, 50], [74, 50], [80, 118], [66, 158], [0, 168], [-66, 158], [-80, 118]], .4), P.sac, sacSh(P), 12, 0);
  cel(P_rr(-32, 158, 64, 64, 16), C.sk, C.sh, 14, 0);                                      // boyun
  if (P.orgu) for (const sg of [-1, 1]) for (let i = 7; i >= 0; i--) { const y = 176 + i * 27, x = sg * (80 + Math.sin(i * .7) * 4 + i * 1.2) + ruz * i * .22; if (i === 7) { cel(P_smooth([[x - 9, y - 6], [x + 9, y - 6], [x + 12, y + 34], [x, y + 28], [x - 12, y + 34]], .4), P.sac, sacSh(P), 4, 0, { lw: 3 }); ink(P_rr(x - 12, y - 12, 24, 14, 4), PAL.turkuaz, { lw: 3 }); } else { cel(P_ell(x, y, 17 - i * .5, 17, 0), P.sac, sacSh(P), 6, -3, { lw: 3 }); line([[x - 8, y - 8], [x, y + 2], [x + 8, y - 8]], 2.4, P.sacHi); } }
  // kulak
  for (const sg of [-1, 1]) { cel(P_ell(sg * 70 + fx * .25, 108, 12, 20), C.sk, C.sh, sg * 4, 0); line([[sg * 67 + fx * .25, 98], [sg * 74 + fx * .25, 108], [sg * 68 + fx * .25, 117]], 2.2, rgba(OL, .55)); }
  if (kask === 'dagin') cel(P_smooth([[-78, 96], [-86, 50], [-62, 8], [-20, -14], [28, -12], [66, 10], [86, 54], [78, 98], [60, 60], [0, 40], [-60, 60]], .5), P.sac, sacSh(P), 10, 0);
  const bas = P_smooth(K_BAS, .55), uzgun = kas < 0;
  cel(bas, C.sk, C.sh, 17, 3, { shade: () => { ctx.fillStyle = 'rgba(214,92,62,.16)'; for (const sg of [-1, 1]) { ctx.beginPath(); ctx.ellipse(sg * 42 + fx, 130, 15, 9, 0, 0, TAU); ctx.fill(); } if (P.sakal === 'kirli') { ctx.fillStyle = rgba(P.sac, .2); poly([[-80, 116], [-54, 130], [-26 + fx, 128], [fx, 122], [26 + fx, 128], [54, 130], [80, 116], [84, 200], [-84, 200]]); ctx.fill(); } if (kask === 'kel') { ctx.fillStyle = rgba('#ffffff', .5); ctx.beginPath(); ctx.ellipse(22, 26, 24, 8, .3, 0, TAU); ctx.fill(); } if (kask === null && P.sac) { ctx.fillStyle = P.sac; smooth([[-74, 104], [-66, 66], [-40, 38], [-3, 22], [0, 16], [3, 22], [40, 38], [66, 66], [74, 104], [92, 0], [0, -20], [-92, 0]], true, .42); ctx.fill(); ctx.strokeStyle = P.sacHi; ctx.lineWidth = 2.6 * LWK; for (const sg of [-1, 1]) for (const q of [.35, .7]) { ctx.beginPath(); ctx.moveTo(sg * 4, 12 - q * 6); ctx.quadraticCurveTo(sg * 44 * q, 14, sg * (52 + 18 * q), 52 - 10 * q); ctx.stroke(); } } } });
  if (kask === null && P.sac) line([[-70, 100], [-65, 66], [-40, 38], [-3, 22], [0, 16], [3, 22], [40, 38], [65, 66], [70, 100]], 3, OL);
  if (kask === 'dagin') { cel(P_smooth([[-74, 92], [-80, 40], [-52, -4], [0, -20], [52, -4], [80, 40], [74, 92], [62, 62], [50, 74], [36, 44], [16, 62], [-2, 38], [-22, 60], [-38, 42], [-52, 72], [-62, 60]], .3), P.sac, sacSh(P), 8, 0); for (const q of [-44, -14, 20, 48]) line([[q * .5, -8], [q * .9, 14], [q, 36]], 2.6, P.sacHi); }
  // sakal
  const sk = P.sakal; const bp = B => B.map(p => [p[0] + fx * (p[1] > 118 ? 1 : .4), p[1]]);
  const Sk = { kisa: [[-66, 112], [-56, 138], [-36, 146], [-14, 140], [0, 143], [14, 140], [36, 146], [56, 138], [66, 112], [64, 150], [46, 184], [0, 204], [-46, 184], [-64, 150]],
    dolgun: [[-68, 106], [-58, 136], [-36, 146], [-14, 140], [0, 143], [14, 140], [36, 146], [58, 136], [68, 106], [72, 156], [58, 204], [26, 230], [0, 236], [-26, 230], [-58, 204], [-72, 156]],
    uzun: [[-68, 104], [-58, 136], [-36, 146], [-14, 140], [0, 143], [14, 140], [36, 146], [58, 136], [68, 104], [74, 160], [62, 224], [34, 278], [0, 300], [-34, 278], [-62, 224], [-74, 160]],
    sivri: [[-52, 136], [-34, 146], [-14, 140], [0, 143], [14, 140], [34, 146], [52, 136], [52, 166], [32, 206], [0, 262], [-32, 206], [-52, 166]],
    pis: [[-68, 108], [-58, 134], [-36, 144], [-14, 139], [0, 142], [14, 139], [36, 144], [58, 134], [68, 108], [74, 152], [66, 176], [62, 206], [44, 196], [34, 226], [14, 208], [0, 234], [-14, 208], [-34, 226], [-44, 196], [-62, 206], [-66, 176], [-74, 152]] }[sk];
  if (Sk) cel(P_smooth(bp(Sk), sk === 'pis' ? .3 : .5), P.sac, sacSh(P), 9, 0, { shade: () => { ctx.strokeStyle = P.sacHi; ctx.lineWidth = 2.8 * LWK; ctx.lineCap = 'round'; const yb = Math.max(...Sk.map(p => p[1])); for (let i = -3; i <= 3; i++) { ctx.beginPath(); ctx.moveTo(i * 15 + fx, 170); ctx.quadraticCurveTo(i * 13 + fx + 3, (170 + yb) / 2, i * 8 + fx, yb - 14 - Math.abs(i) * 9); ctx.stroke(); } } });
  // agiz
  const my = 153, ac = o.ac ?? 0, ag = o.agiz || 'duz';
  if (ag === 'acik' || ac > .05) { const h = 5 + 15 * (ag === 'acik' && !ac ? 1 : ac); ink(P_ell(fx, my + h * .35, 17, h), '#4a1712', { lw: 3, shade: () => { ctx.fillStyle = '#fbf3e6'; ctx.fillRect(-30, my - h, 60, h * .62); ctx.fillStyle = '#c4574a'; ctx.beginPath(); ctx.ellipse(fx, my + h * 1.1, 13, h * .5, 0, 0, TAU); ctx.fill(); } }); }
  else if (ag === 'sirit') ink(P_smooth([[fx - 26, my - 6], [fx, my - 1], [fx + 26, my - 6], [fx + 16, my + 13], [fx - 16, my + 13]], .5), '#fbf3e6', { lw: 3, shade: () => line([[fx - 26, my + 3], [fx + 26, my + 3]], 2, rgba(OL, .6), false) });
  else line(ag === 'gulus' ? [[fx - 18, my - 4], [fx, my + 6], [fx + 18, my - 4]] : ag === 'uzgun' ? [[fx - 16, my + 6], [fx, my - 2], [fx + 16, my + 6]] : [[fx - 15, my], [fx, my + 1.5], [fx + 15, my]], 3.4, sk === 'yok' ? OL : '#5a2a1e');
  // biyik
  const bb = P.biyik;
  if (bb === 'uzun') for (const sg of [-1, 1]) { const w = ruz * .5; cel(P_smooth([[fx, 128], [fx + sg * 20, 126], [fx + sg * 46, 138], [fx + sg * 62, 164], [fx + sg * 68 + w, 206], [fx + sg * 58 + w, 236], [fx + sg * 54 + w, 204], [fx + sg * 44, 172], [fx + sg * 24, 150], [fx, 146]], .5), P.sac, sacSh(P), 5, 0, { lw: 3.4 }); line([[fx + sg * 8, 135], [fx + sg * 38, 146], [fx + sg * 58, 190]], 2.6, P.sacHi); }
  else if (bb === 'dolgun') for (const sg of [-1, 1]) cel(P_smooth([[fx, 126], [fx + sg * 22, 124], [fx + sg * 48, 138], [fx + sg * 60, 156], [fx + sg * 36, 153], [fx, 147]], .5), P.sac, sacSh(P), 4, 0, { lw: 3.2 });
  else if (bb === 'pala') for (const sg of [-1, 1]) cel(P_smooth([[fx, 126], [fx + sg * 22, 126], [fx + sg * 44, 134], [fx + sg * 57, 126], [fx + sg * 64, 108], [fx + sg * 68, 130], [fx + sg * 56, 150], [fx + sg * 32, 152], [fx, 146]], .5), P.sac, sacSh(P), 4, 0, { lw: 3.2 });
  else if (bb === 'ince') for (const sg of [-1, 1]) taper([[fx + sg * 2, 135], [fx + sg * 22, 136], [fx + sg * 42, 150]], 10, P.sac, [.1, .5]);
  else if (bb === 'tuy') for (const sg of [-1, 1]) for (let i = 0; i < 3; i++) line([[fx + sg * (6 + i * 9), 136], [fx + sg * (9 + i * 10), 142]], 2.2, rgba(P.sac, .7), false);
  // burun
  line([[fx + 3, 96], [fx - 6, 122], [fx + 1, 129], [fx + 10, 126]], 3.2, rgba(OL, .8));
  // gozler + kaslar
  for (const sg of [-1, 1]) {
    const cx = sg * 32 + fx, cy = 90, ac2 = Math.max(.07, 1 - kp), gw = o.saskin ? 1.32 : 1;
    ctx.save(); ctx.translate(cx, cy); ctx.scale(gw, ac2 * gw);
    const al = () => smooth([[-17, 2], [-7, -9], [8, -9], [17, -1], [7, 7], [-8, 7]], true, .6);
    al(); ctx.fillStyle = '#fbf5ea'; ctx.fill(); ctx.save(); al(); ctx.clip();
    ctx.fillStyle = '#2a1710'; ctx.beginPath(); ctx.arc(bak[0] * 7, bak[1] * 4 - .5, o.saskin ? 5.4 : 7.6, 0, TAU); ctx.fill(); ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(bak[0] * 7 + 2.6, bak[1] * 4 - 3.4, 2.3, 0, TAU); ctx.fill(); ctx.restore();
    al(); ctx.strokeStyle = OL; ctx.lineWidth = 2.2 * LWK; ctx.stroke(); ctx.beginPath(); ctx.moveTo(-18, 2); ctx.quadraticCurveTo(-2, -14, 18, -2); ctx.lineWidth = 4.4 * LWK; ctx.lineCap = 'round'; ctx.stroke(); ctx.restore();
    const yk = o.saskin ? -12 : 0, ic = 74 + 9 * kas + yk, ds = 65 - 3 * kas + yk; taper([[cx - sg * 21, ic], [cx - sg * 2, (ic + ds) / 2 - 5], [cx + sg * 25, ds]], P.kasKal ?? (P.kask === 'dagin' ? 15 : 12), P.sac, [.2, .45]);
  }
  if (o.ter) { const y = 62 + (t * 26 % 18); ink(P_smooth([[58, y - 14], [66, y + 3], [58, y + 11], [50, y + 3]], .5), '#a9dcf0', { lw: 2.6 }); }
  if (o.iz) line([[-46 + fx, 62], [-34 + fx, 92], [-38 + fx, 120]], 4, '#9c4a36');
  // filmin kendi yuz ayrintilari (kirpik, dudak, kirisik, yara, cil): bas uzayi, yuzun ustunde, basligin altinda
  if (P.yuz) { const h = ag === 'acik' || ac > .05 ? 5 + 15 * (ag === 'acik' && !ac ? 1 : ac) : 0, e = ag === 'gulus' ? [18, -4, 6] : ag === 'uzgun' ? [16, 6, -2] : [15, 0, 1.5];
    ctx.save(); P.yuz({ f: fx * .35, fx, t, goz: [[fx - 32, 90], [fx + 32, 90]], gozEn: [17, 17], kirp: kp, bak, kas, agiz: [fx, my], agizAc: h, agizCizgi: h || ag === 'sirit' ? null : [[fx - e[0], my + e[1]], [fx, my + e[2]], [fx + e[0], my + e[1]]], P, C, o }); ctx.restore(); }
  kKask(kask, P, t, fx, o);
}
function kKask(k, P, t, fx, o) {
  const f = fx * .35, sal = Math.sin(t * 2.2) * 7;
  if (KBASLIK[k]) { KBASLIK[k](P, t, f, o); return; }
  if (k === 'selcuk') {
    // sivri migfer: konik govde, kas bandi, burunluk, tepede turkuaz perçem
    cel(P_smooth([[2, -118], [18 + sal * .5, -128], [54 + sal, -112], [74 + sal * 1.4, -74], [58 + sal, -86], [34, -92], [6, -98]], .5), PAL.turkuaz, PAL.turkuazSh, 4, 3);
    const kon = P_smooth([[-76 + f, 60], [-68 + f, 14], [-40 + f, -40], [-10 + f, -88], [0, -118], [10 + f, -88], [40 + f, -40], [68 + f, 14], [76 + f, 60]], .28);
    cel(kon, PAL.celik, PAL.celikSh, 26, 0, { shade: () => { ctx.fillStyle = PAL.celikHi; smooth([[26, 40], [22, -20], [6, -84], [14, -60], [40, 0], [44, 40]], true, .4); ctx.fill(); for (const x of [-40, 0, 40]) line([[x + f, 60], [x * .55 + f, -30], [0, -110]], 2.4, rgba(OL, .4)); } });
    cel(P_rr(-79 + f, 36, 158, 30, 9), PAL.altin, PAL.altinSh, 14, 0); for (let i = -3; i <= 3; i++) ink(P_ell(i * 22 + f, 51, 5.5, 5.5), i ? PAL.kizil : PAL.turkuaz, { lw: 2.2 });
    cel(P_smooth([[-9 + fx * .8, 60], [9 + fx * .8, 60], [8 + fx, 104], [fx, 114], [-8 + fx, 104]], .3), PAL.altin, PAL.altinSh, 5, 0, { lw: 3.4 }); ink(P_ell(0, -120, 8, 8), PAL.altin, { lw: 3 });
    for (const sg of [-1, 1]) cel(P_smooth([[sg * 78 + f, 58], [sg * 58 + f, 62], [sg * 60 + f, 112], [sg * 70 + f, 142], [sg * 82 + f, 118]], .3), PAL.celik, PAL.celikSh, 7, 0);
  } else if (k === 'migfer') {
    const cel2 = P.gen < .7 ? 1.14 : 1, y0 = P.gen < .7 ? 3 : 0;   // celimsiz askerde migfer buyuk gelir
    ctx.save(); ctx.translate(f, y0); ctx.scale(cel2, cel2);
    cel(P_smooth([[-76, 58], [-68, 12], [-38, -34], [0, -70], [38, -34], [68, 12], [76, 58]], .32), '#8f857a', '#6a6158', 24, 0, { shade: () => { ctx.fillStyle = '#b8aea2'; smooth([[22, 30], [18, -20], [4, -56], [26, -30], [40, 26]], true, .4); ctx.fill(); } });
    cel(P_rr(-79, 34, 158, 27, 8), '#6f5a40', '#523f2b', 12, 0); ink(P_ell(0, -72, 7, 7), '#b8aea2', { lw: 3 });
    ctx.restore();
  } else if (k === 'bizans') {
    cel(P_smooth([[-8, -46], [-30, -92], [-10, -122], [30, -120], [58 + sal, -92], [66 + sal, -56], [36, -62], [10, -44]], .5), '#b3263b', '#821a2a', 6, 0);
    cel(P_smooth([[-76 + f, 56], [-72 + f, 8], [-44 + f, -34], [0 + f, -48], [44 + f, -34], [72 + f, 8], [76 + f, 56]], .4), '#c9a653', '#997a35', 24, 0); cel(P_rr(-80 + f, 32, 160, 28, 8), '#e2c06a', '#b0913f', 12, 0);
    for (const sg of [-1, 1]) cel(P_smooth([[sg * 78 + f, 56], [sg * 56 + f, 60], [sg * 58 + f, 116], [sg * 72 + f, 146], [sg * 82 + f, 112]], .3), '#c9a653', '#997a35', 7, 0);
  } else if (k === 'akbork') {   // beyaz kece bork
    cel(P_smooth([[-62 + f, 30], [-56 + f, -26], [-20 + f, -66], [22 + f, -66], [56 + f, -26], [62 + f, 30]], .4), PAL.keten, PAL.ketenSh, 20, 0, { shade: () => { for (const x of [-26, 0, 26]) line([[x + f, 24], [x * .6 + f, -62]], 2.6, rgba(OL, .28)); } }); kurkBant(f, 14, 88, 44); ink(P_ell(f, 24, 12, 12), PAL.turkuaz, { lw: 3.4 });
  } else if (k === 'bork') {
    cel(P_smooth([[-62 + f, 30], [-54 + f, -28], [-14 + f, -62], [34 + f, -54], [60 + f, -14], [64 + f, 30]], .45), PAL.kizil, PAL.kizilSh, 18, 0); kurkBant(f, 14, 88, 44);
  } else if (k === 'kulah') {
    cel(P_smooth([[-60 + f, 30], [-50 + f, -40], [-26 + f, -104], [0 + f, -128], [26 + f, -104], [50 + f, -40], [60 + f, 30]], .4), PAL.lacivert, PAL.lacivertSh, 20, 0, { shade: () => { ctx.fillStyle = PAL.altin; for (const y of [-14, -64]) ctx.fillRect(-90, y, 180, 11); } });
    ink(P_ell(f, -128, 9, 9), PAL.altin, { lw: 3 }); kurkBant(f, 14, 88, 40); ink(P_ell(f, 14, 13, 13), PAL.turkuaz, { lw: 3.4 });
  } else if (k === 'sarik') {
    cel(P_smooth([[-40 + f, -20], [-24 + f, -62], [0 + f, -74], [24 + f, -62], [40 + f, -20]], .4), '#8a3b30', '#632620', 10, 0);
    for (const [y, w, h] of [[-22, 66, 25], [6, 82, 27], [34, 86, 25]]) cel(P_ell(f, y, w, h, 0), PAL.ak, PAL.akSh, 16, -5);
    for (const [a, b] of [[[-70, 20], [40, -30]], [[-60, 48], [66, 6]], [[-20, 54], [76, 28]]]) line([[a[0] + f, a[1]], [f, (a[1] + b[1]) / 2 - 6], [b[0] + f, b[1]]], 2.6, rgba(OL, .4));
  } else if (k === 'sariksi') {
    cel(P_smooth([[-70 + f, 40], [-62 + f, -10], [-30 + f, -36], [30 + f, -36], [62 + f, -10], [70 + f, 40]], .45), '#7a3a2a', '#53241a', 20, 0); cel(P_ell(f, 24, 80, 20, -.04), PAL.ak, PAL.akSh, 14, -5); cel(P_ell(f, 38, 78, 17, .04), PAL.ak, PAL.akSh, 14, -5); cel(P_smooth([[-70 + f, 30], [-94 + f, 40], [-98 + f, 92], [-86 + f, 118], [-78 + f, 60]], .4), PAL.ak, PAL.akSh, 6, 0, { lw: 3.4 });
  } else if (k === 'bork2') {
    cel(P_smooth([[-20 + f, -120], [60 + f, -124], [30 + f, -90], [-60 + f, 0], [-96 + f, 110], [-128 + f, 104], [-116 + f, 0], [-80 + f, -84]], .4), '#f3ecdc', '#c6baa1', 12, 0); cel(P_smooth([[-74 + f, 34], [-68 + f, -40], [-40 + f, -118], [44 + f, -124], [70 + f, -40], [74 + f, 34]], .3), '#f3ecdc', '#c6baa1', 24, 0); cel(P_rr(-78 + f, 10, 156, 32, 8), '#dba33e', '#a87322', 16, 0); cel(P_rr(-8 + f, -40, 16, 58, 5), '#dba33e', '#a87322', 5, 0, { lw: 3.4 });
  } else if (k === 'sorguc') {
    cel(P_smooth([[-70 + f, 40], [-94 + f, -20], [-86 + f, -84], [-40 + f, -128], [24 + f, -132], [76 + f, -98], [96 + f, -34], [74 + f, 40]], .46), '#f7f1e4', '#cdc1a9', 34, 0, { shade: () => { ctx.fillStyle = '#d9a13c'; poly([[-110, 8], [96, -146], [120, -122], [-86, 36]]); ctx.fill(); } }); cel(P_rr(-78 + f, 22, 156, 24, 10), '#f1e9d8', '#c7baa0', 14, 0); cel(P_smooth([[34 + f, -30], [30 + f, -90], [48 + sal + f, -150], [80 + sal + f, -172], [78 + f, -130], [58 + f, -80], [48 + f, -30]], .45), '#1b1a22', '#0b0a10', 5, 0, { lw: 3.4 }); ink(P_ell(42 + f, -18, 14, 17), PAL.zumrut, { lw: 4, col: '#b07a20' });
  } else if (k === 'kukulet') {
    ctx.fillStyle = 'rgba(6,6,12,.86)'; smooth([[-72, 200], [-76, 60], [-50, 6], [50, 6], [76, 60], [72, 200]], true, .5); ctx.fill(); cel(P_smooth([[-84, 232], [-112, 120], [-100, 10], [-52, -56], [6, -78], [62, -54], [104, 14], [112, 124], [84, 232], [58, 214], [78, 110], [66, 40], [0, 4], [-66, 40], [-78, 110], [-58, 214]], .42), P.renk[0], P.renk[1], 16, 0);
  } else if (k === 'takke') {
    cel(P_smooth([[-70 + f, 46], [-60 + f, 2], [-26 + f, -24], [26 + f, -24], [60 + f, 2], [70 + f, 46]], .45), PAL.keten, PAL.ketenSh, 20, 0); line([[-70 + f, 40], [f, 30], [70 + f, 40]], 3, rgba(OL, .5));
  } else if (k === 'tac') {
    cel(P_smooth([[-72 + f, 48], [-66 + f, 6], [-40 + f, -18], [40 + f, -18], [66 + f, 6], [72 + f, 48]], .3), '#8a2f7a', '#5f1d55', 16, 0);
    cel(P_poly([[-78 + f, 54], [-82 + f, 0], [-46 + f, 16], [-28 + f, -26], [0 + f, 8], [28 + f, -26], [46 + f, 16], [82 + f, 0], [78 + f, 54]]), PAL.altin, PAL.altinSh, 14, 0);
    line([[0 + f, 8], [0 + f, -44]], 6, OL, false); line([[-13 + f, -28], [13 + f, -28]], 6, OL, false); line([[f, 6], [f, -42]], 3, PAL.altinHi, false); line([[-11 + f, -28], [11 + f, -28]], 3, PAL.altinHi, false);
    for (const [x, c] of [[-54, '#b3263b'], [0, '#2f7fa8'], [54, '#b3263b']]) ink(P_ell(x + f, 34, 10, 10), c, { lw: 3 });
    for (const sg of [-1, 1]) for (let i = 0; i < 5; i++) ink(P_ell(sg * 80 + f + Math.sin(t * 2.4 + i * .5) * i * .9, 66 + i * 17, 6.5, 6.5), i === 4 ? '#b3263b' : '#fbf7ef', { lw: 2.4 });
  }
}
function kurkBant(f, y, w, h) { const P = []; const n = 22; for (let i = 0; i < n; i++) { const a = i / n * TAU, rr = i % 2 ? 1 : 1.09; P.push([f + Math.cos(a) * w * rr, y + 20 + Math.sin(a) * h * .56 * rr]); } cel(P_smooth(P, .5), PAL.kurk, PAL.kurkSh, 14, -6, { shade: () => { for (let i = -5; i <= 5; i++) line([[f + i * 15, y + 6], [f + i * 16 + 4, y + 28]], 2.6, PAL.kurkHi, false); } }); }

// ═══ ESYALAR (el uzayi: (0,0) avuc, +y kolun uzantisi) ═══
// yay: k = gerilme 0…1. Kol yatay uzatildiginda (+y ileri) yay dik durur. ok: kirisin ustunde ok ciz
function yayEl(k = 0, okVar = true) { return () => {
  const H2 = 200 - k * 30, dx = 30 + k * 40, ip = -dx - 10 - k * 330;   // ip: kirisin orta noktasi (el uzayi, −y omuza dogru)
  ctx.save(); ctx.lineCap = 'round';
  const kol = [[-H2, -dx + 26], [-H2 * .92, -dx - 6], [-H2 * .55, -2], [-38, 12], [0, 4], [38, 12], [H2 * .55, -2], [H2 * .92, -dx - 6], [H2, -dx + 26]];
  ctx.strokeStyle = '#efe6d2'; ctx.lineWidth = 3.4 * LWK; ctx.beginPath(); ctx.moveTo(-H2, -dx + 26); ctx.lineTo(0, ip); ctx.lineTo(H2, -dx + 26); ctx.stroke();
  smooth(kol, false); ctx.strokeStyle = OL; ctx.lineWidth = 17 + LW * 2 * LWK; ctx.stroke(); smooth(kol, false); ctx.strokeStyle = PAL.ahsap; ctx.lineWidth = 17; ctx.stroke(); smooth(kol.slice(2, 7), false); ctx.strokeStyle = PAL.deriHi; ctx.lineWidth = 9; ctx.stroke();
  for (const x of [-H2 * .55, H2 * .55]) line([[x - 7, -10], [x + 7, 8]], 7, PAL.turkuaz, false);
  ctx.restore(); if (okVar) { ctx.save(); ctx.translate(0, ip); okCiz(0, 0, 455, Math.PI / 2); ctx.restore(); }
}; }
// ok: (x,y) = arka uc (tuyler), L boy, aci yon
function okCiz(x, y, L, aci, o = {}) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(aci);
  cel(P_rr(0, -4.5, L - 20, 9, 4), PAL.ahsapHi, PAL.ahsap, 0, -3, { lw: 3.2 });
  for (const sg of [-1, 1]) cel(P_poly([[6, sg * 3], [-10, sg * 20], [34, sg * 20], [54, sg * 3]]), o.tuy || PAL.turkuaz, o.tuySh || PAL.turkuazSh, 0, 5, { lw: 3.2 });
  cel(P_poly([[L - 34, 0], [L - 40, -13], [L, 0], [L - 40, 13]]), PAL.celik, PAL.celikSh, 0, -5, { lw: 3.2 }); ctx.restore();
}
function hancerEl() { return () => { cel(P_rr(-9, -34, 18, 62, 7), PAL.deri, PAL.deriSh, 5, 0); cel(P_rr(-30, 24, 60, 14, 6), PAL.altin, PAL.altinSh, 0, 5); cel(P_smooth([[-15, 38], [15, 38], [19, 100], [4, 186], [-8, 160], [-17, 96]], .35), PAL.celikHi, PAL.celikSh, 9, 0); ink(P_ell(0, -36, 11, 11), PAL.altin, { lw: 3 }); }; }
function kilicEl(L = 330) { return () => { cel(P_rr(-9, -34, 18, 60, 7), PAL.deri, PAL.deriSh, 5, 0); cel(P_rr(-40, 24, 80, 14, 6), PAL.altin, PAL.altinSh, 0, 5); cel(P_smooth([[-15, 38], [15, 38], [17, L * .6], [0, L], [-17, L * .6]], .25), PAL.celikHi, PAL.celikSh, 9, 0); line([[0, 52], [0, L * .78]], 2.4, rgba(OL, .4), false); }; }
function mizrakEl(L = 820, sancak) { return (sg, t) => { ctx.save(); ctx.rotate(0); cel(P_rr(-8, -L * .42, 16, L, 6), PAL.ahsap, PAL.ahsapSh, 5, 0); ctx.translate(0, L * .58); cel(P_poly([[-17, 0], [0, 78], [17, 0], [0, -12]]), PAL.celikHi, PAL.celikSh, 6, 0); ctx.restore(); }; }
// yere dikili mizrak (govde uzayi degil, dunya uzayi): taban (x,y), boy h
function mizrak(x, y, h, o = {}) { cel(P_rr(x - 7, y - h, 14, h, 5), PAL.ahsap, PAL.ahsapSh, 5, 0); cel(P_poly([[x - 16, y - h], [x, y - h - 70], [x + 16, y - h], [x, y - h + 12]]), PAL.celikHi, PAL.celikSh, 6, 0); if (o.sancak) sancak(x, y - h + 8, o.sancak, o.t || 0, o); }
// dalgalanan sancak: (x,y) ust kose, w en
function sancak(x, y, w, t, o = {}) {
  const h = w * .62, n = 8, U = [], D = [], f = i => Math.sin(t * 4.2 - i * .8 + (o.faz || 0)) * w * .035 * (i / n * 1.5); for (let i = 0; i <= n; i++) { U.push([x + i / n * w * (o.yon || 1), y + f(i)]); D.push([x + i / n * w * (o.yon || 1), y + h + f(i)]); }
  D[n] = [x + w * .72 * (o.yon || 1), y + h * .5 + f(n)]; const P = [...U, D[n], [x + w * (o.yon || 1), y + h + f(n)], ...D.slice(0, n).reverse()];
  cel(P_poly(P), o.col || PAL.kizil, o.sh || PAL.kizilSh, 0, -h * .14);
  if (o.desen !== false) { const cx = x + w * .36 * (o.yon || 1), cy = y + h * .5 + f(3); if (o.desen === 'hac') { line([[cx, cy - h * .28], [cx, cy + h * .28]], w * .05 / LWK * LWK, PAL.altin, false); line([[cx - h * .24, cy - h * .06], [cx + h * .24, cy - h * .06]], w * .05, PAL.altin, false); } else yayOk(cx, cy, h * .3); }
}
// Selcuklu isareti: yay ve ok (Tugrul Bey'in paralarindaki alamet)
function yayOk(x, y, r, col = PAL.altinHi) { ctx.save(); ctx.translate(x, y); ctx.strokeStyle = col; ctx.lineCap = 'round'; ctx.lineWidth = r * .17; ctx.beginPath(); ctx.arc(0, r * .35, r, Math.PI * 1.12, Math.PI * 1.88); ctx.stroke(); ctx.beginPath(); ctx.moveTo(0, r * .75); ctx.lineTo(0, -r * 1.05); ctx.moveTo(-r * .26, -r * .76); ctx.lineTo(0, -r * 1.08); ctx.lineTo(r * .26, -r * .76); ctx.stroke(); ctx.restore(); }
