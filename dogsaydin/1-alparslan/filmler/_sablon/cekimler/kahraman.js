// kahraman.js: bu filmin kendi kahramanı. Kitte olmayan her şey (kıyafet, başlık, eşya, atı) burada tanımlanır; src/ klasörü değişmez.
// BURASI DEĞİŞİR: yeni film = yeni kahraman. Bu dosyayı örnek alın, adları ve şekilleri değiştirin.
//   Bakmak için:  node render.mjs --film=_sablon --sayfa=kahraman --check=0
// Ölçüler: yetişkinin boyu 1000 birim. Tepe y = 0, omuz y = 262, kemer y = 468, taban y = 1000; x = 0 orta çizgi. Işık sağdan gelir, gölge soldadır.
// Dosyalar aynı sayfada çalışır: kendi adlarınızın başına kısa bir ek koyun (burada u_), kitteki bir adı yeniden kullanmayın.

const U = { mavi: ['#2f8089', '#1d5963'], turuncu: ['#ea7a2c', '#b9541a'], tilki: ['#cc7434', '#93481c', '#efae6c'], krem: ['#f0e3c8', '#cdb996'], at: ['#e9dcc3', '#bfa988'], muhur: ['#b8281f', '#7f1712'] };

// ── kişi: yüz, saç, hangi kıyafet, hangi başlık ─────────────────────────────────────────────
KISI.ulak = { ten: ['#dda577', '#b67c50'], sac: '#3b2519', sacHi: '#63432f', biyik: 'ince', sakal: 'yok', giy: 'ulak', kask: 'tilki', gen: .98 };

// ── kıyafet: kısa binici kaftanı, kürk etek, çanta, turuncu atkı ────────────────────────────
KIYAFET.ulak = {
  renk: U.mavi, etek: 712, etekEn: 158, pantolon: ['#5d493a', '#403127'], cizme: ['#7d4d2e', '#57331c'],
  // gövde: önce kat() ile düz kaftan, sonra süsler
  govde({ g, r, t, hem, hw, ete, sal, kat, o }) {
    kat(r[0], r[1]);
    bant(ete, () => u_kurkSerit(-hw * 1.3, hw * 1.3, hem - 30, 44, t));                                              // etek ucu kürk
    const on = P_smooth([[g(-52), 200], [g(-20), 200], [g(38), 318], [g(58), 462], [g(28), 462], [g(6), 336]], .35); cel(on, U.krem[0], U.krem[1], 6, 0, { lw: 3.4 });   // çapraz ön
    for (const [x, y] of [[8, 300], [24, 354], [36, 408]]) { line([[g(x), y], [g(x + 34), y - 6], [g(x + 44), y + 4]], 5, U.krem[1]); ink(P_ell(g(x + 46), y + 4, 8, 8), PAL.altin, { lw: 2.6 }); }   // ilik + düğme
    cel(P_seg([g(-92), 216], [g(92), 462], 25, 25, 6), PAL.deriHi, PAL.deri, 0, 6);                                 // çanta kayışı
    kKemer(o.G || 1, PAL.deri, PAL.deriSh, 'sade');
    if (o.otur !== 'at') u_canta(g(112) + sal * .4, 476, 1, o.mektupVar !== false);
  },
  arka({ t, o }) { u_atki(-34, 236, o.ruzgar ?? .25, t, 1); },                                                         // atkının uçan ucu, sırtın arkasında
  on({ g }) {                                                                                                          // atkının boyna sarılı kısmı: baştan sonra, kollardan önce
    const s = P_smooth([[g(-80), 214], [g(-48), 200], [0, 214], [g(48), 200], [g(80), 214], [g(90), 250], [g(54), 284], [0, 294], [g(-54), 284], [g(-90), 250]], .45);
    cel(s, U.turuncu[0], U.turuncu[1], 12, -9, { shade: () => { for (const [a, b, c] of [[-70, 236, 262], [-30, 246, 280], [26, 242, 276]]) line([[g(a), b], [g(a + 34), c - 4], [g(a + 74), b + 6]], 3, rgba(OL, .38)); } });
  },
  kol({ E, B, k }) { cel(P_seg(kAt(E, B, .74), kAt(E, B, 1), 88 * k, 90 * k, 16), U.tilki[0], U.tilki[1], 12, 0); for (const f of [.80, .92]) { const p = kAt(E, B, f), q = kAt(E, B, f + .05); line([[p[0] - 16, p[1]], [q[0] - 10, q[1]]], 3, U.tilki[2]); line([[p[0] + 14, p[1]], [q[0] + 16, q[1]]], 3, U.tilki[2]); } },
};
// kürk şeridi: x0…x1, üst kenarı tırtıklı
function u_kurkSerit(x0, x1, y, h, t) {
  const P = [[x0, y + h * 2]]; for (let x = x0, i = 0; x <= x1; x += 11, i++) P.push([x, y + (i % 2 ? 0 : 11) + 3 * hash(i)]); P.push([x1, y + h * 2]);
  ink(P_poly(P), U.tilki[0], { lw: 3 }); for (let x = x0, i = 0; x <= x1; x += 19, i++) line([[x, y + 16], [x + 5, y + h * .9]], 3, i % 3 ? U.tilki[2] : U.tilki[1], false);
}
// atkının uçan ucu. (x,y) boyun, w rüzgâr: 0 sarkar … 1 yatay savrulur, yon 1 sola, −1 sağa
function u_atki(x, y, w, t, yon = 1) {
  const aci = lerp(1.35, .06, clamp(w)), hiz = 3 + 5 * w;
  for (const [L, en, faz, dy] of [[330, 50, 1.3, 14], [450, 62, 0, 0]]) {
    const n = 11, U1 = [], D1 = [];
    for (let i = 0; i <= n; i++) { const f = i / n, d = Math.sin(t * hiz - i * .72 + faz) * (5 + 34 * w * f + 6 * f), e = en * (.55 + .5 * f) / 2; const px = x - yon * (Math.cos(aci) * L * f - Math.sin(aci) * d), py = y + dy + Math.sin(aci) * L * f + Math.cos(aci) * d; U1.push([px - yon * Math.sin(aci) * -e, py - Math.cos(aci) * e]); D1.push([px + yon * Math.sin(aci) * -e, py + Math.cos(aci) * e]); }
    cel(P_smooth([...U1, ...D1.slice().reverse()], .5), U.turuncu[0], U.turuncu[1], 0, -11);
    const A = U1[n], B = D1[n], ux = U1[n][0] - U1[n - 1][0], uy = U1[n][1] - U1[n - 1][1], uz = Math.hypot(ux, uy) || 1; for (let i = 0; i <= 5; i++) { const p = kAt(A, B, i / 5); line([p, [p[0] + ux / uz * 20, p[1] + uy / uz * 20]], 5, U.turuncu[1], false); }   // püskül
    for (const f of [.80, .88]) { const j = Math.round(f * n); line([U1[j], D1[j]], 6, U.krem[0], false); }                 // iki krem çizgi
  }
}
// kalçadaki çanta. (x,y) üst orta; mektup: ağzından görünen rulo
function u_canta(x, y, s, mektup = true) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(-.05); olcek(s, () => {
    if (mektup) { ctx.save(); ctx.translate(20, -8); ctx.rotate(.22); u_mektup(150, 34); ctx.restore(); }
    cel(P_rr(-58, 0, 116, 118, [10, 10, 26, 26]), PAL.deriHi, PAL.deri, 16, 0); cel(P_smooth([[-62, -8], [62, -8], [60, 44], [0, 76], [-60, 44]], .22), '#a4704a', PAL.deriHi, 14, -6);
    ctx.setLineDash([9, 7]); line([[-50, 38], [0, 64], [50, 38]], 2.6, '#e2bd86'); ctx.setLineDash([]); cel(P_ell(0, 62, 15, 15), PAL.altin, PAL.altinSh, 4, 0, { lw: 3 });
  }); ctx.restore();
}

// ── başlık: tilki kürklü börk, yanda kuyruk, tek tüy ────────────────────────────────────────
BASLIK.tilki = ({ f, fx, sal, o }) => {
  cel(P_smooth([[-34 + f, -34], [-66 + f + sal * .4, -92], [-78 + f + sal, -158], [-58 + f + sal * .8, -128], [-36 + f + sal * .3, -84], [-16 + f, -40]], .5), U.krem[0], U.krem[1], 5, 0, { lw: 3.4, shade: () => { ctx.fillStyle = '#5a4032'; ctx.fillRect(-120, -170, 120, 44); } });   // tüy
  cel(P_smooth([[-66 + f, 30], [-60 + f, -26], [-26 + f, -62], [26 + f, -62], [60 + f, -26], [66 + f, 30]], .42), '#24626c', '#17434c', 18, 0, { shade: () => { for (const x of [-30, 0, 30]) line([[x + f, 26], [x * .55 + f, -58]], 2.8, rgba(OL, .35)); } });
  const P = [], n = 34; for (let i = 0; i < n; i++) { const a = i / n * TAU, rr = i % 2 ? 1 : 1.13 + .05 * hash(i); P.push([f + Math.cos(a) * 90 * rr, 34 + Math.sin(a) * 29 * rr]); }
  cel(P_smooth(P, .4), U.tilki[0], U.tilki[1], 14, -9, { shade: () => { for (let i = -6; i <= 6; i++) line([[f + i * 14, 18 + Math.abs(i)], [f + i * 15 + 4, 46]], 3, i % 2 ? U.tilki[2] : U.tilki[1], false); } });
  // kuyruk: başın sağ yanından iner, ucu krem
  const w = o.ruzgar ?? .25, q = i => sal * (.2 + i * .35) + w * 7 * i, K = P_smooth([[74 + f, 28], [102 + f + q(.3), 58], [118 + f + q(1), 108], [114 + f + q(1.6), 158], [96 + f + q(2), 192], [84 + f + q(1.6), 152], [78 + f + q(1), 102], [70 + f, 58]], .5);
  cel(K, U.tilki[0], U.tilki[1], 9, 0, { shade: () => { ctx.fillStyle = U.krem[0]; ctx.fillRect(-100, 148, 300, 80); } });
  // atkı ağza çekili (yakın yüz çekimi): kisi({ …, maske: true })
  if (o.maske) cel(P_smooth([[-76, 116], [-40 + fx * .5, 108], [4 + fx, 100], [44 + fx * .5, 108], [76, 116], [84, 176], [52, 226], [0, 240], [-52, 226], [-84, 176]], .42), U.turuncu[0], U.turuncu[1], 16, -4, { shade: () => { for (const [a, b] of [[128, 150], [160, 184], [192, 210]]) line([[-70, a], [fx, b], [72, a - 6]], 3, rgba(OL, .34)); } });
};

// ── eşya: mühürlü mektup ────────────────────────────────────────────────────────────────────
// Rulo dik durur, (0,0) ortası. L boyu, w eni. Aynı çizim hem elde küçük hem yakın çekimde büyük kullanılır.
function u_mektup(L = 190, w = 46, o = {}) {
  cel(P_rr(-w / 2, -L / 2, w, L, w * .16), PAL.paper, '#d3bf95', w * .30, 0, { shade: () => { line([[w * .20, -L / 2], [w * .20, L / 2]], w * .035, rgba('#8d6f3c', .7), false); for (let i = 0; i < 9; i++) line([[-w * .3 + w * .55 * hash(i), -L / 2 + L * (i + .5) / 9], [-w * .3 + w * .55 * hash(i) + w * .12, -L / 2 + L * (i + .5) / 9 + 2]], w * .02, rgba('#8d6f3c', .45), false); } });
  for (const sg of [-1, 1]) { cel(P_ell(0, sg * L / 2, w / 2, w * .17), '#fbf3df', '#d9c59c', w * .1, 0); line([[-w * .22, sg * L / 2], [0, sg * L / 2 + w * .06], [w * .18, sg * L / 2 - w * .02], [0, sg * L / 2 - w * .06], [-w * .08, sg * L / 2]], w * .035, rgba(OL, .6)); }
  const y = L * (o.kurdele ?? .26); cel(P_rr(-w * .56, y - w * .16, w * 1.12, w * .32, w * .06), U.muhur[0], U.muhur[1], w * .22, 0);      // kurdele
  for (const [dx, dy] of [[-.34, .95], [.26, 1.08]]) cel(P_poly([[-w * .1, y], [w * .12, y], [w * (dx + .14), y + w * dy], [w * dx, y + w * (dy - .12)], [w * (dx - .14), y + w * (dy + .02)]]), U.muhur[0], U.muhur[1], w * .05, 0);
  const M = []; for (let i = 0; i < 18; i++) { const a = i / 18 * TAU, r = w * (.37 + .055 * hash(i * 2.3)); M.push([Math.cos(a) * r, y + Math.sin(a) * r]); } cel(P_smooth(M, .5), '#cf3a2c', U.muhur[1], w * .07, -w * .05);                                // mum mühür
  ink(P_ell(0, y, w * .25, w * .25), '#a8221a', { lw: Math.max(1.6, w * .03) }); ctx.save(); ctx.translate(0, y); ctx.scale(w / 100, w / 100); ctx.strokeStyle = ctx.fillStyle = '#f0a08c'; ctx.lineWidth = 4; ctx.lineCap = 'round'; for (let i = 0; i < 4; i++) { ctx.rotate(Math.PI / 4); ctx.beginPath(); ctx.moveTo(0, -17); ctx.lineTo(0, 17); ctx.stroke(); } ctx.restore();
}
// elde tutulan mektup: kolSag: { …, esya: mektupEl(aci) }. aci: rulonun kola göre eğimi (radyan)
const mektupEl = (aci = .35, L = 210) => () => { ctx.save(); ctx.rotate(aci); ctx.translate(0, -8); u_mektup(L, 48, { kurdele: -.32 }); ctx.restore(); };

// ── kahramanın atı: kitin at() fonksiyonu, kendi renkleriyle ────────────────────────────────
// o = { x, y, s, t, faz (koşu fazı, null durur), yon, basEg, ruzgar, kisi: { kisi() seçenekleri } | null }
function u_atli(o) {
  at({ x: o.x, y: o.y, s: o.s, t: o.t, faz: o.faz ?? null, yon: o.yon, basEg: o.basEg, renk: U.at, yele: '#4a2c1c', ortu: U.turuncu[0], ortuSh: U.turuncu[1], kosum: '#7d4d2e', bacak: U.mavi, cizme: ['#7d4d2e', '#57331c'],
    binici: o.kisi === null ? null : () => kisi({ kim: 'ulak', x: 0, y: 0, s: .82, t: o.t, otur: 'at', ruzgar: o.ruzgar ?? .8, ...(o.kisi || {}) }) });
}

// ── tanıtım sayfası: kahramanı tek karede görmek için ──────────────────────────────────────
SAYFA.kahraman = t => {
  ctx.fillStyle = '#d9c39a'; ctx.fillRect(0, 0, W, H); for (const x of [230, 640]) golge(x, 985, 130);
  kisi({ kim: 'ulak', x: 230, y: 980, s: .82, t }); kisi({ kim: 'ulak', x: 640, y: 980, s: .82, t, faz: 2, ruzgar: .9, maske: true, kas: .9, kolSag: { ...kolHedef(1, 215, 60), esya: mektupEl() }, kolSol: kolHedef(-1, -150, 470) });
  u_atli({ x: 1200, y: 985, s: .66, t, faz: 1, ruzgar: .9 }); ctx.save(); ctx.translate(1660, 330); u_mektup(420, 104); ctx.restore(); bebek({ x: 1660, y: 960, s: .8, t, yuz: 'mutlu', kask: 'tilki', kaskY: -10 });
};
