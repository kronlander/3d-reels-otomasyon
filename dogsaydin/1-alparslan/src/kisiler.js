// kisiler.js : yetiskin kuklalar. Birim: tepe y = 0, taban y = 1000, x = 0 orta cizgi. kisi(o) tabani (o.x, o.y)'ye koyar.
// o = { kim, x, y, s (1 = 1000 px boy), t, yon (−1 aynala), giy, kask (true/false),
//       kolSol, kolSag : { ab, bend, el:'yumruk'|'avuc'|'isaret'|'yok', esya: fn, esyaAci }   (izleyicinin solu / sagi)
//       kas (+1 kizgin … −1 uzgun), bak [dx,dy] −1…1, kirp 0…1, agiz: 'duz'|'gulus'|'acik'|'uzgun'|'sirit', ac 0…1 (agiz acikligi),
//       egik (bas, radyan), fx (yuz kaymasi −1…1), yuru (adim fazi, radyan; verilirse yurur), otur (bacaklari cizme), pelerin (ruzgar 0…1), bagli }
// kol acilari: ab = omuzdan disari aci (0 asagi, π/2 yana, π yukari), bend = dirsekten sonra eklenen aci.

const KISI = {
  alp:     { ten: ['#dba274', '#b77a4e'], sac: PAL.sac, sacHi: PAL.sacHi, biyik: 'uzun', sakal: 'kisa', orgu: true, giy: 'zirh', kask: 'selcuk', gen: 1 },
  cagri:   { ten: ['#cf9566', '#aa6f45'], sac: '#4a3a2f', sacHi: '#6b574a', biyik: 'dolgun', sakal: 'dolgun', orgu: true, giy: 'kaftan', renk: [PAL.hardal, PAL.hardalSh], kask: 'bork', gen: 1.04 },
  tugrul:  { ten: ['#d29a6c', '#ad744a'], sac: '#8d8279', sacHi: '#b1a69b', biyik: 'dolgun', sakal: 'uzun', orgu: true, giy: 'kaftan', renk: [PAL.lacivert, PAL.lacivertSh], kask: 'kulah', gen: 1.02 },
  nizam:   { ten: ['#d9a57a', '#b57f56'], sac: '#5b4c40', sacHi: '#7d6b5c', biyik: 'ince', sakal: 'sivri', giy: 'cubbe', renk: [PAL.yesil, PAL.yesilSh], kask: 'sarik', gen: .96 },
  romen:   { ten: [PAL.tenA, PAL.tenASh], sac: '#7a4a28', sacHi: '#9c653d', biyik: 'dolgun', sakal: 'kisa', giy: 'imparator', kask: 'tac', gen: 1.02 },
  yusuf:   { ten: ['#c58c60', '#9d6640'], sac: '#17110f', sacHi: '#332722', biyik: 'dolgun', sakal: 'pis', giy: 'gomlek', renk: [PAL.komur, PAL.komurSh], kask: 'dagin', gen: 1.05 },
  asker:   { ten: ['#d49b6d', '#b0744a'], sac: '#241a16', sacHi: '#3f3029', biyik: 'ince', sakal: 'yok', giy: 'zirh2', renk: ['#7d5a3c', '#5b3f28'], kask: 'migfer', gen: .98 },
  bizans:  { ten: [PAL.tenA, PAL.tenASh], sac: '#5e3b22', sacHi: '#7e5535', biyik: 'yok', sakal: 'yok', giy: 'bizans', renk: ['#8f2f3a', '#6a1f29'], kask: 'bizans', gen: .98 },
  celimsiz:{ ten: ['#e0ab7e', '#bb8357'], sac: '#2a1d16', sacHi: '#46342a', biyik: 'tuy', sakal: 'yok', giy: 'zirh2', renk: ['#8a6a48', '#664a30'], kask: 'migfer', gen: .62, boy: .84, bas: 1.16 },
};

// ── YENİ KAHRAMAN ── Film klasörü kendi kahramanını dışarıdan ekler, bu dosya değişmez. Çalışan örnek: filmler/_sablon/cekimler/kahraman.js
//   KISI.ad = { ten, sac, sacHi, biyik, sakal, orgu, giy, renk, kask, gen, boy, bas, kasKal (kaş kalınlığı), arkaSac(K) (gövdenin arkasında kalan uzun saç),
//               ense: false (boynun arkasında saç yok), yuz(K) (kirpik, dudak, kırışık: baş uzayı; K = { f, fx, t, goz, kirp, bak, kas, agiz, agizCizgi, agizAc, P, C, o }) }
//   KIYAFET.ad = { renk: [açık, gölge], etek: eteğin bittiği y, etekEn, pantolon, cizme, pelerinRenk, kolAgzi,      hepsi isteğe bağlı
//                  arka(K) sırttakiler, govde(K) gövde süsleri (önce K.kat(açık, gölge) çağırın), on(K) baştan sonra kollardan önce (atkı), kol(K) her kol için }
//   BASLIK.ad = K => { … }      baş uzayı: tepe y = 0, kaşlar y ≈ 65, şapkanın alt kenarı y ≈ 34–62, yarı genişlik ≈ 76
const KIYAFET = {}, BASLIK = {};

const sacSh = P => mixc(P.sac, '#0a0605', .42);   // sac/sakal golgesi, kisinin kendi renginden
const kAt = (A, B, f) => [lerp(A[0], B[0], f), lerp(A[1], B[1], f)];
function kolGeo(sg, a, G) {
  const S = [sg * 116 * G, 262], ab = a.ab ?? .22, bend = a.bend ?? -.06, L1 = 176, L2 = 158;
  const d1 = [sg * Math.sin(ab), Math.cos(ab)], E = [S[0] + d1[0] * L1, S[1] + d1[1] * L1], a2 = ab + bend, d2 = [sg * Math.sin(a2), Math.cos(a2)];
  return { S, E, B: [E[0] + d2[0] * L2, E[1] + d2[1] * L2], d1, d2, sg, bend };
}

// eli verilen noktaya goturur. (x,y) govde uzayi: x = 0 orta, tepe y = 0, taban y = 1000; omuz y = 262. sg −1 izleyicinin solu, +1 sagi.
// o.ters: dirsek obur yana kirilir. Donus: { ab, bend } → kolSol / kolSag icine yay: { ...kolHedef(1, 40, 240), el: 'avuc' }
function kolHedef(sg, x, y, o = {}) {
  const G = o.G ?? 1, L1 = 176, L2 = 182, u = sg * (x - sg * 116 * G), v = y - 262, d = clamp(Math.hypot(u, v), 26, L1 + L2 - 1), th = Math.atan2(u, v), al = Math.acos(clamp((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1)), ab = th + (o.ters ? -al : al);
  const ex = Math.sin(ab) * L1, ey = Math.cos(ab) * L1, k = d / Math.max(1e-6, Math.hypot(u, v)), a2 = Math.atan2(u * k - ex, v * k - ey); let bend = a2 - ab; while (bend > Math.PI) bend -= TAU; while (bend < -Math.PI) bend += TAU; return { ab, bend };
}
// yay cekme pozu (saga nisan): k = gerilme 0…1, eg = nisan egimi (+ yukari). kisi({...yayPoz(k), …})
function yayPoz(k, eg = 0, okVar = true) { const a = Math.PI / 2 + eg, r = 358 - (30 + k * 40) - 10 - k * 330; return { onde: 'sol', kolSag: { ab: a, bend: 0, esya: yayEl(k, okVar) }, kolSol: { ...kolHedef(-1, 116 + Math.sin(a) * r, 262 + Math.cos(a) * r), el: 'yumruk' } }; }

// otur: 'at' (kalca (x,y)'de, bacagi at() cizer) | 'taht' (tabanlar (x,y)'de) | 'bagdas' (yerde bagdas, (x,y) yere degen nokta)
const OTUR_Y = { at: 505, taht: 812, bagdas: 612 };
function kisi(o) {
  const P = KISI[o.kim || 'alp'], G = P.gen ?? 1, t = o.t || 0, giy = o.giy || P.giy, C = { sk: P.ten[0], sh: P.ten[1] }, KY = KIYAFET[giy] || {}, r = o.renk || P.renk || KY.renk || [PAL.kizil, PAL.kizilSh], K = { G, g: v => v * G, r, t, o, C, P };
  const yr = o.yuru, adim = yr != null ? Math.sin(yr) : 0, hop = yr != null ? -Math.abs(Math.cos(yr)) * 14 : 0;
  ctx.save(); ctx.translate(o.x, o.y); if (o.yon === -1) ctx.scale(-1, 1); ctx.rotate(o.don || 0);
  olcek(o.s * (P.boy || 1), () => {
    ctx.translate(0, -(OTUR_Y[o.otur] || 1000) + hop);
    const kL = { ...(o.kolSol || {}) }, kR = { ...(o.kolSag || {}) };
    if (yr != null) { if (!o.kolSol) kL.ab = .16 - adim * .16; if (!o.kolSag) kR.ab = .16 + adim * .16; }
    const br = Math.sin(t * 2.1 + (o.faz || 0)) * .5 + .5;     // nefes 0…1
    const AL = kolGeo(-1, kL, G), AR = kolGeo(1, kR, G);
    if (o.arka) o.arka();                                       // sirtta: sadak, yay (gövde uzayi)
    if (KY.arka) KY.arka(K);
    if (P.arkaSac) { ctx.save(); ctx.translate(0, 206 - br * 2.2); ctx.rotate((o.egik || 0) * .5); ctx.scale(1.12, 1.12); ctx.translate(0, -206); P.arkaSac(K); ctx.restore(); }
    if (o.pelerin !== false && (giy === 'zirh' || o.pelerin != null)) { ctx.save(); const py = { taht: .80, bagdas: .58 }[o.otur] || 1; ctx.translate(0, 226); ctx.scale(1, py); ctx.translate(0, -226); kPelerin(G, t, o.pelerin ?? .25, giy === 'zirh' ? [PAL.kizil, PAL.kizilSh] : giy === 'imparator' ? [PAL.mor, PAL.morSh] : KY.pelerinRenk || r); ctx.restore(); }
    if (!o.otur) kBacak(G, giy, adim, C); else if (o.otur !== 'at') kOtur(G, giy, r, o.otur);
    ctx.save(); ctx.translate(0, 470); ctx.scale(1, 1 + .008 * br); ctx.translate(0, -470);
    kGovde(G, giy, r, t, o, C);
    ctx.restore();
    // bas
    ctx.save(); ctx.translate(0, 206 - br * 2.2); ctx.rotate(o.egik || 0); const hb = 1.12 * (P.bas || 1); ctx.scale(hb, hb); ctx.translate(0, -206);
    kBas(P, C, o, t);
    ctx.restore();
    if (KY.on) KY.on(K);
    for (const [A, a] of (o.onde === 'sol' ? [[AR, kR], [AL, kL]] : [[AL, kL], [AR, kR]])) kKol(A, a, G, giy, r, C, o, t);
    if (o.on) o.on({ AL, AR });
  });
  ctx.restore();
}

// ── pelerin, bacak ──────────────────────────────────────────────────────────────────────────
function kPelerin(G, t, w, col) {
  const s = Math.sin(t * 1.7) * 14 * w, u = Math.sin(t * 2.3 + 1) * 10 * w, k = 1 + w * .5;
  const P = [[-118 * G, 226], [118 * G, 226], [160 * G * k + s * .4, 520], [205 * G * k + s, 900 + u], [110 * G, 922 - u], [0, 900 + u * .6], [-110 * G, 922 + u], [-205 * G * k + s, 900 - u], [-160 * G * k + s * .4, 520]];
  cel(P_smooth(P, .45), col[0], col[1], 46, 0);
  for (const f of [-.72, -.42, .42, .72]) line([[f * 130 * G, 300], [f * 205 * G * k + s * .7, 620], [f * 235 * G * k + s, 890]], 2.6, rgba(OL, .45));
}
function kBacak(G, giy, adim, C) {
  const KY = KIYAFET[giy] || {}, cizme = KY.cizme || (giy === 'imparator' ? ['#a5273a', '#7a1a2a'] : giy === 'gomlek' ? ['#54402f', '#3a2b1e'] : [PAL.deri, PAL.deriSh]), pan = KY.pantolon || (giy === 'beyaz' ? [PAL.keten, PAL.ketenSh] : giy === 'gomlek' ? ['#5c5147', '#423930'] : ['#4b3a30', '#352820']);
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
  const c = giy === 'zirh' ? [PAL.kizil, PAL.kizilSh] : giy === 'beyaz' ? [PAL.keten, PAL.ketenSh] : giy === 'imparator' ? [PAL.mor, PAL.morSh] : r, cz = KIYAFET[giy]?.cizme || (giy === 'imparator' ? ['#a5273a', '#7a1a2a'] : [PAL.deri, PAL.deriSh]);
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
  const g = v => v * G, sal = Math.sin(t * 1.9) * 4, KY = KIYAFET[giy];
  // etek (kaftan diz alti)
  const hem = o.otur ? (o.otur === 'at' ? 560 : 545) : KY?.etek ?? (giy === 'gomlek' ? 700 : giy === 'cubbe' || giy === 'imparator' ? 930 : giy === 'zirh2' || giy === 'bizans' ? 720 : 800), hw = o.otur ? 132 : KY?.etekEn ?? (giy === 'cubbe' || giy === 'imparator' ? 150 : giy === 'gomlek' ? 128 : 160);
  const ete = P_smooth([[g(-96), 452], [g(96), 452], [g(118), 560], [g(hw) + sal, hem - 14], [g(hw * .5), hem + 6], [sal, hem - 4], [g(-hw * .5), hem + 8], [g(-hw) + sal, hem - 12], [g(-118), 560]], .35);
  const tors = P_smooth([[g(-40), 200], [g(40), 200], [g(98), 218], [g(124), 262], [g(116), 360], [g(98), 474], [g(-98), 474], [g(-116), 360], [g(-124), 262], [g(-98), 218]], .3);
  const kat = (col, sh) => { cel(ete, col, sh, 34, 0, { shade: () => { for (const f of [-.6, -.2, .25, .62]) line([[g(f * 80), 500], [g(f * hw * .92) + sal * .6, hem]], 2.8, rgba(OL, .32)); } }); cel(tors, col, sh, 30, 0); };
  if (KY) { if (KY.govde) KY.govde({ G, g, r, t, o, C, sal, hem, hw, ete, tors, kat }); else kat(r[0], r[1]); }
  else if (giy === 'zirh') {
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
  const kum = giy === 'zirh' ? [PAL.kizil, PAL.kizilSh] : giy === 'beyaz' ? [PAL.keten, PAL.ketenSh] : giy === 'imparator' ? [PAL.mor, PAL.morSh] : r, n = [-d1[1], d1[0]], m = [-d2[1], d2[0]];
  const KY = KIYAFET[giy], pc = KY?.kolAgzi ?? (giy === 'cubbe' || giy === 'imparator' ? 52 : 34);      // genis kol agzi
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
  if (KY?.kol) KY.kol({ ...A, k, n, m, pc, G, r, t, o, C });
  // omuzluk
  if (giy === 'zirh') for (let i = 1; i >= 0; i--) { const p = [S[0] + d1[0] * (i * 34 - 10), S[1] + d1[1] * (i * 34 - 10) - 6], w = 60 - i * 4;
    const pl = P_smooth([[p[0] - n[0] * w + d1[0] * 22, p[1] - n[1] * w + d1[1] * 22], [p[0] - n[0] * w * .8 - d1[0] * 26, p[1] - n[1] * w * .8 - d1[1] * 26], [p[0] - d1[0] * 42, p[1] - d1[1] * 42], [p[0] + n[0] * w * .8 - d1[0] * 26, p[1] + n[1] * w * .8 - d1[1] * 26], [p[0] + n[0] * w + d1[0] * 22, p[1] + n[1] * w + d1[1] * 22], [p[0] + d1[0] * 34, p[1] + d1[1] * 34]], .5);
    cel(pl, i ? PAL.celikSh : PAL.celik, i ? '#5a626c' : PAL.celikSh, 16, 4); if (!i) ink(P_ell(p[0], p[1] - 4, 10, 10), PAL.altin, { lw: 3 }); }
  // el + esya
  const el = a.el || 'yumruk', F = [B[0] + d2[0] * 24, B[1] + d2[1] * 24], ang = Math.atan2(d2[1], d2[0]) - Math.PI / 2;
  if (el === 'yok') return;
  ctx.save(); ctx.translate(F[0], F[1]); ctx.rotate(ang);
  const tut = f => { if (a.esyaAci == null) return f(sg, t); ctx.save(); ctx.rotate(a.esyaAci - ang); f(sg, t); ctx.restore(); };   // esyaAci: kolun egiminden bagimsiz yon (0 asagi, −π/2 saga, π yukari)
  if (a.esya) tut(a.esya);                                          // esya elin arkasinda cizilir; +y kolun uzantisi
  const e = k;
  if (el === 'yumruk') { cel(P_rr(-27 * e, -26 * e, 54 * e, 54 * e, 18 * e), C.sk, C.sh, -8 * sg * (o.yon || 1), 0); for (let i = 0; i < 3; i++) line([[(-15 + i * 14) * e, 12 * e], [(-15 + i * 14) * e, 25 * e]], 2.4, rgba(OL, .55), false); cel(P_ell(-sg * 23 * e, -2, 10 * e, 16 * e, sg * .3), C.sk, C.sh, 3, 0, { lw: 3.4 }); }
  else if (el === 'avuc') { cel(P_ell(-sg * 26 * e, 6 * e, 9 * e, 20 * e, sg * .7), C.sk, C.sh, 3, 0); for (let i = 0; i < 4; i++) cel(P_limb([(-17 + i * 11.5) * e, 18 * e], [(-19 + i * 13) * e, (44 - Math.abs(i - 1.4) * 5) * e], 7.5 * e, 6.5 * e), C.sk, C.sh, 3, 0, { lw: 3.4 }); cel(P_rr(-25 * e, -22 * e, 50 * e, 46 * e, 16 * e), C.sk, C.sh, 6, 0); }
  else if (el === 'isaret') { cel(P_limb([10 * e, 14 * e], [12 * e, 62 * e], 8.5 * e, 7 * e), C.sk, C.sh, 3, 0); cel(P_rr(-25 * e, -24 * e, 50 * e, 48 * e, 17 * e), C.sk, C.sh, 7, 0); for (let i = 0; i < 2; i++) line([[(-13 + i * 13) * e, 10 * e], [(-13 + i * 13) * e, 23 * e]], 2.4, rgba(OL, .55), false); }
  if (a.esyaOn) tut(a.esyaOn);                                      // elin onunde
  ctx.restore();
}
// ── bas ─────────────────────────────────────────────────────────────────────────────────────
const K_BAS = [[0, 6], [40, 12], [63, 36], [70, 76], [68, 112], [60, 146], [42, 174], [0, 190], [-42, 174], [-60, 146], [-68, 112], [-70, 76], [-63, 36], [-40, 12]];
function kBas(P, C, o, t) {
  const fx = (o.fx || 0) * 13, kas = o.kas ?? .5, bak = o.bak || [0, 0], kp = o.kirp ?? kirp(t, (o.faz || 0) + 3), kask = o.kask === false ? null : (typeof o.kask === 'string' ? o.kask : P.kask), ruz = Math.sin(t * 1.8) * 5;
  // arkadaki sac + orguler
  if (kask === 'migfer' || kask === 'bizans' || kask === 'selcuk') { const zz = kask === 'selcuk' ? [PAL.celikSh, '#5a626c'] : kask === 'bizans' ? ['#8f7236', '#6b5426'] : ['#6f665d', '#4f4842'];   // enselik
    cel(P_smooth([[-76, 66], [76, 66], [92, 150], [84, 214], [0, 226], [-84, 214], [-92, 150]], .35), zz[0], zz[1], 16, 0, { shade: () => { ctx.strokeStyle = rgba(OL, .35); ctx.lineWidth = 2; for (let y = 84; y < 226; y += 13) { ctx.beginPath(); ctx.moveTo(-96, y); ctx.lineTo(96, y); ctx.stroke(); } } }); }
  else if (P.ense !== false && P.kask !== 'sarik' && kask !== 'dagin') cel(P_smooth([[-74, 50], [74, 50], [84, 130], [76, 200], [0, 214], [-76, 200], [-84, 130]], .4), P.sac, sacSh(P), 12, 0);
  cel(P_rr(-32, 158, 64, 64, 16), C.sk, C.sh, 14, 0);                                      // boyun
  if (P.orgu) for (const sg of [-1, 1]) for (let i = 7; i >= 0; i--) { const y = 176 + i * 27, x = sg * (80 + Math.sin(i * .7) * 4 + i * 1.2) + ruz * i * .22; if (i === 7) { cel(P_smooth([[x - 9, y - 6], [x + 9, y - 6], [x + 12, y + 34], [x, y + 28], [x - 12, y + 34]], .4), P.sac, sacSh(P), 4, 0, { lw: 3 }); ink(P_rr(x - 12, y - 12, 24, 14, 4), PAL.turkuaz, { lw: 3 }); } else { cel(P_ell(x, y, 17 - i * .5, 17, 0), P.sac, sacSh(P), 6, -3, { lw: 3 }); line([[x - 8, y - 8], [x, y + 2], [x + 8, y - 8]], 2.4, P.sacHi); } }
  // kulak
  for (const sg of [-1, 1]) { cel(P_ell(sg * 70 + fx * .25, 108, 12, 20), C.sk, C.sh, sg * 4, 0); line([[sg * 67 + fx * .25, 98], [sg * 74 + fx * .25, 108], [sg * 68 + fx * .25, 117]], 2.2, rgba(OL, .55)); }
  if (kask === 'dagin') cel(P_smooth([[-78, 96], [-86, 50], [-62, 8], [-20, -14], [28, -12], [66, 10], [86, 54], [78, 98], [60, 60], [0, 40], [-60, 60]], .5), P.sac, sacSh(P), 10, 0);
  const bas = P_smooth(K_BAS, .55), uzgun = kas < 0;
  cel(bas, C.sk, C.sh, 17, 3, { shade: () => { ctx.fillStyle = 'rgba(214,92,62,.16)'; for (const sg of [-1, 1]) { ctx.beginPath(); ctx.ellipse(sg * 42 + fx, 130, 15, 9, 0, 0, TAU); ctx.fill(); } if (kask === null && P.sac) { ctx.fillStyle = P.sac; smooth([[-74, 104], [-66, 66], [-40, 38], [-3, 22], [0, 16], [3, 22], [40, 38], [66, 66], [74, 104], [92, 0], [0, -20], [-92, 0]], true, .42); ctx.fill(); ctx.strokeStyle = P.sacHi; ctx.lineWidth = 2.6 * LWK; for (const sg of [-1, 1]) for (const q of [.35, .7]) { ctx.beginPath(); ctx.moveTo(sg * 4, 12 - q * 6); ctx.quadraticCurveTo(sg * 44 * q, 14, sg * (52 + 18 * q), 52 - 10 * q); ctx.stroke(); } } } });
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
  // filmin kendi yüz ayrıntıları (kirpik, dudak, kırışık, yara, çil): baş uzayı, yüzün üstünde, başlığın altında
  if (P.yuz) { const h = ag === 'acik' || ac > .05 ? 5 + 15 * (ag === 'acik' && !ac ? 1 : ac) : 0, e = ag === 'gulus' ? [18, -4, 6] : ag === 'uzgun' ? [16, 6, -2] : [15, 0, 1.5];
    P.yuz({ f: fx * .35, fx, t, goz: [[fx - 32, 90], [fx + 32, 90]], kirp: kp, bak, kas, agiz: [fx, my], agizAc: h, agizCizgi: h || ag === 'sirit' ? null : [[fx - e[0], my + e[1]], [fx, my + e[2]], [fx + e[0], my + e[1]]], P, C, o }); }
  kKask(kask, P, t, fx, o);
}
function kKask(k, P, t, fx, o) {
  const f = fx * .35, sal = Math.sin(t * 2.2) * 7;
  if (BASLIK[k]) BASLIK[k]({ f, fx, t, sal, P, o });
  else if (k === 'selcuk') {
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
  } else if (k === 'akbork') {   // beyaz kece bork: Alparslan'in beyazlari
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
