// b1_kanca.js : kanca, c01–c04. Ekran yazıları plan.js içindeki EKRAN satırında. İlk iki saniyede olanlar: karakter gelir, ışığı yanar, adı çakılır, sopası taşa iner.
// lt = çekimin başından beri geçen saniye, dur = çekimin uzunluğu, t = filmin saniyesi.
const b_w = (lt, t) => i => kel(i) - (t - lt);            // w(SOZ.uyurdu) = o kelimenin bu çekim içindeki saniyesi
const b_kabar = (a, b, x) => Math.sin(Math.PI * clamp((x - a) / (b - a)));      // 0 → 1 → 0

// ── vuruşlar: [an, sarsıntı px, ışık 0…1, süre, ışık rengi] ──
// BURASI DEĞİŞİR: her vuruşun görüntüde bir karşılığı olmalı (çakılan ad, yere inen sopa). Bir saniyede en fazla üç parlama.
const B_YAK = .14, B_SOPA = .19;                           // fener c01'de, sopa c02'de bu anda vurur
const VURUS = [
  [B_YAK, 12, .46, .30, '#ffd28a'],                        // fener yanar
  [adAn(), 36, .38, .44, '#ffe6bd'],                  // ad çakılır
  [cekimBas(2) + B_SOPA, 48, .30, .34, '#ffdca0'],         // sopa taşa iner
  [kel(SOZ.gece), 16, 0, .30, '#cfd8ff'],                  // ikinci gölge duvara çıkar
  [kel(SOZ.fisildardi) + .10, 26, .10, .30, '#cfd8ff'],    // gözler açılır
  [kel(SOZ.besikte) + .05, 9, 0, .22, '#ffffff'],          // külah bebeğin başına düşer
  [cekimBas(8), 0, .55, .40, '#ffe0a8'],                   // sıcak ışık: geriye, beşiğe
];
function herKare(t) { vurusIsle(t, VURUS); }               // main.js her kareden sonra çağırır

// ── c01 : karanlıkta bir siluet, fener kalkar ve yanar, yüz açılır, ad çakılır ──
function c01(lt, dur, t) {
  const AD = adAn(), u = lt - AD, sk = u > 0 ? Math.exp(-u * 10) : 0, yan = ss(B_YAK - .05, B_YAK + .16, lt), kalk = eo((lt + .10) / .42), don = eio((lt - .26) / .30);
  const c = camGlide(lt / dur, { x: 930, y: 572, s: 1.0, r: -.016 }, { x: 990, y: 520, s: 1.12, r: .005 });
  bulanik(9, () => cam(c, () => {
    sokak(c, t, 'gece', { kacis: [520, 800], ay: [690, 250, 190], fener: false }); ctx.fillStyle = 'rgba(8,8,34,.38)'; ctx.fillRect(-400, -300, 2800, 1800);
    glow(690, 250, 520, '#b4c4ff', .34); glow(980, 820, 1100, '#ff9a3a', .62 * yan);
  }));
  const X = lerp(1330, 1275, eo(lt / .5)), FX = lerp(800, 850, kalk), FY = lerp(1010, 545, kalk) + 14 * sk + 4 * Math.sin(t * 2.3), q = clamp((lt - .26) / .24), sola = q >= .5;
  cam(c, () => {
    isik2({ ton: mixc('#6f7cc0', '#c79a96', yan), a: lerp(.75, .42, yan), rim: '#ffa640', yon: [-1, .05], w: lerp(2, 15, yan), hale: yan, rim2: '#a9bbff', yon2: [1, -.45], w2: 7, kara: .93 * (1 - yan), karaCol: '#090b1c' }, () =>
      portre({ kim: 'bekci', x: X, y: 900 + 12 * sk + 70 * (1 - eo(lt / .4)), s: lerp(1.66, 1.42, eo(lt / .4)), t, don: lerp(.05, -.02, don), basYon: sola ? -1 : 1, basX: lerp(0, -16, don), basY: 6 * b_kabar(.26, .5, lt) + 8 * sk,
        fx: sola ? lerp(-2.0, -.9, eo(q * 2 - 1)) : lerp(.5, -2.0, eio(q * 2)), egik: lerp(.05, -.025, don) + .012 * Math.sin(t * 1.3), kas: lerp(.1, .8, ss(.45, .7, lt)), bak: sola ? [lerp(.5, -.1, ss(.45, .65, lt)), 0] : [.6, 0], kirp: q > .2 && q < .8 ? 1 : 0, agiz: 'duz' }));
    b_fenerEl(FX, FY, .92, t, { alev: .06 + .94 * yan, sal: .10 * Math.sin(lt * 9) * Math.exp(-lt * 1.8) + .03 * sk * Math.sin(u * 40), hale: .9 * yan, los: 1 - yan, don: -.62, kol: 1000, isk: { ...ISIK.mum, yon: [-1, .4], w: lerp(2, 9, yan), a: .42, kara: .86 * (1 - yan), karaCol: '#090b1c' } });
  });
  specks(3, 40, t, 'ember', { speed: -110, box: [300, 200, 1200, 900] }); finish(t, { vig: .56 }); cakAd(EKRAN.ad, EKRAN.adAlt, 430, 330, u, { size: 200 });
}

// ── c02 : sopa taşa iner ──
function b_taslar(y0, lt, vur, sicak) {                    // arnavut kaldırımı: arka kenar y0; vurunca taşlar yerinden oynar
  ctx.fillStyle = vgrad(y0, 1300, [[0, '#262a54'], [1, '#101230']]); ctx.fillRect(-500, y0, 2920, 900);
  for (let r = 0; r < 6; r++) for (let q = -4; q < 14; q++) { const y = y0 + 26 + r * r * 17 + r * 30, w = 84 + r * 32, x = q * w * 2.08 + (r % 2) * w - 100, u = lt - vur, z = u > 0 ? Math.exp(-u * 13) * 22 * hash(q * 5 + r) * Math.exp(-Math.pow((x - 940) / 620, 2)) : 0;
    cel(P_ell(x, y - z, w * .95, 15 + r * 7), mixc('#4a5088', '#30345f', hash(q * 3 + r)), '#1a1d3f', -8, -5, { lw: 4 }); ctx.fillStyle = rgba('#ffb060', (.12 + .22 * hash(q + r * 9)) * sicak * Math.exp(-Math.pow((x - 1500) / 900, 2))); ctx.beginPath(); ctx.ellipse(x + w * .2, y - 6 - r * 2 - z, w * .5, 5 + r, 0, 0, TAU); ctx.fill(); }
}
function b_cizme(x, y, s) {                                // yandan çizme + aba eteği; (x,y) taban
  ctx.save(); ctx.translate(x, y); olcek(s, () => {
    cel(P_smooth([[-70, -340], [-60, -120], [-92, -66], [-196, -34], [-212, -4], [-198, 14], [98, 14], [112, -18], [98, -160], [108, -340]], .34), PAL.deri, PAL.deriSh, 40, -6, { shade: () => { line([[-64, -126], [10, -108], [102, -138]], 5, rgba(OL, .45)); line([[-62, -200], [16, -186], [102, -214]], 5, rgba(OL, .35)); ctx.fillStyle = 'rgba(255,196,140,.35)'; smooth([[-166, -34], [-96, -58], [-66, -88], [-50, -78], [-84, -38], [-156, -16]], true, .5); ctx.fill(); } });
    cel(P_smooth([[-216, 16], [-208, 36], [102, 36], [114, 12], [96, 18], [-198, 18]], .3), '#3a2015', '#22110b', 0, 5); }); ctx.restore();
}
function c02(lt, dur, t) {
  const h = lt - B_SOPA, k = clamp(lt / B_SOPA), Y = 846, c = camGlide(lt / dur, { x: 950, y: 560, s: 1.04, r: .026 }, { x: 965, y: 590, s: 1.16, r: .010 }), sal = .05 + .10 * (h > 0 ? Math.exp(-h * 5) * Math.sin(h * 20) : 0);
  bulanik(10, () => cam(c, () => { sokak(c, t, 'gece', { kacis: [700, 470], ay: [430, 150, 90], fener: false }); ctx.fillStyle = 'rgba(8,8,34,.40)'; ctx.fillRect(-400, -300, 2800, 1800); glow(1560, 560, 1000, '#ff9a3a', .7); }));
  cam(c, () => {
    b_taslar(680, lt, B_SOPA, 1); glow(1500, 900, 900, '#ff9a3a', .22);
    // iki çizme ve etek, sopanın arkasında
    const isk = { ton: '#a294c4', a: .5, rim: '#ffa63c', yon: [1, -.2], w: 11, hale: .8, rim2: '#a9bbff', yon2: [-1, -.4], w2: 5 };
    golge(400, 838, 230, .5); golge(1330, 850, 230, .5);
    isik2(isk, () => { b_cizme(430, 824, .98); b_cizme(1330, 836, 1.02); const etek = [[120, 392], [330, 440], [600, 462], [880, 446], [1160, 462], [1400, 440], [1590, 396]], sal2 = h > 0 ? Math.exp(-h * 6) * Math.sin(h * 24) * 12 : 0;
      cel(P_smooth([[60, -200], [1660, -200], ...[...etek].reverse().map(([a, b], i) => [a + sal2 * (i % 2 ? 1 : .5), b])], .3), B_ABA[0], B_ABA[1], 70, -30, { shade: () => { for (const [a, b] of [[330, 270], [560, 520], [790, 780], [1010, 1030], [1250, 1300], [1450, 1510]]) { ctx.fillStyle = rgba('#2e2c12', .38); smooth([[a, -200], [a + 22, -200], [b + 60, 470], [b - 26, 470]], true, .3); ctx.fill(); } for (let i = 0; i < 40; i++) { const x = 100 + hash(i) * 1460, y = -100 + hash(i + 50) * 480; line([[x, y], [x + 20, y + 4]], 3, rgba('#b8b070', .28), false); } } });
      const D = b_bol(etek, 20), K = []; D.forEach((q, i) => { K.push([q[0], q[1] - 44], ...(D[i + 1] ? [[(q[0] + D[i + 1][0]) / 2, (q[1] + D[i + 1][1]) / 2 - 56]] : [])); }); const A = []; [...D].reverse().forEach((q, i, R) => { A.push([q[0], q[1] + 18], ...(R[i + 1] ? [[(q[0] + R[i + 1][0]) / 2, (q[1] + R[i + 1][1]) / 2 + 40]] : [])); });
      cel(P_smooth([...K, ...A].map(([a, b], i) => [a + sal2 * .7, b]), .6), B_POST[0], B_POST[1], 0, -20, { shade: () => { for (let i = 0; i < 46; i++) { const q = D[i % 20], x = q[0] + hash(i) * 70, y = q[1] - 26 + hash(i + 7) * 34; ctx.strokeStyle = rgba('#8d7a56', .5); ctx.lineWidth = 3.4; ctx.beginPath(); ctx.arc(x, y, 11 + 6 * hash(i + 2), hash(i) * 6, hash(i) * 6 + 3.6); ctx.stroke(); } } }); });
    // sopa: hızlanarak iner, taşta biter; ilk karelerde izi kalır
    const sy = lerp(-760, Y, k * k), sa = lerp(.16, .035, k * k) + (h > 0 ? Math.sin(h * 80) * .012 * Math.exp(-h * 12) : 0);
    if (h < 0) for (let i = 3; i > 0; i--) { const kk = clamp(k - i * .11); ctx.save(); ctx.globalAlpha = .16; ctx.translate(945, lerp(-760, Y, kk * kk)); ctx.rotate(lerp(.16, .035, kk * kk)); ctx.fillStyle = '#ffe6b8'; ctx.fillRect(-44, -900, 88, 880); ctx.restore(); }
    if (h > 0) { const e = eo(h / .12); for (const [a, L, s] of [[2.8, 330, 1], [2.1, 240, 2], [1.2, 250, 3], [.4, 340, 4]]) { const P = [[945, Y]]; for (let i = 1; i < 6; i++) P.push([945 + Math.cos(a + (hash(s * 7 + i) - .5) * .5) * L * e * i / 5, Y + 6 + Math.sin(a) * L * .5 * e * i / 5]); taper(P, 13, '#0c0e24', [.05, .8]); } }
    isik2({ ton: '#c9b2c8', a: .35, rim: '#ffb35a', yon: [1, -.2], w: 10, hale: .7, rim2: '#a9bbff', yon2: [-1, -.4], w2: 5 }, () => { ctx.translate(945, sy); ctx.rotate(sa); olcek(1.42, () => b_sopa(1100)); });
    if (h >= 0) { vurHalka(945, Y, 600, h, { yas: .26, w: 28, n: 22, col: '#ffdfa6' }); vurHalka(945, Y, 900, h - .09, { yas: .26, w: 14, n: 0, col: '#cfd8ff', d: .4 }); parcala(945, Y - 8, 16, h, { cols: ['#fff0b0', '#ffc24a', '#ff8a2e'], hiz: 1300, boy: 11, uzun: 2.4, seed: 4, yay: 60 }); parcala(945, Y, 10, h, { cols: ['#6a70a8', '#4a5088', '#8f95c8'], hiz: 800, boy: 18, seed: 9, yay: 260 }); for (const q of [-1, 1]) bulut(945 + q * 210, Y + 26, 170, h / .44, { col: '#a3a9dc', n: 8 }); }
    b_fener(1690, -40, 1.36, t, { sal, hale: .8 });
  });
  specks(2, 30, t, 'ember', { speed: -150 }); finish(t, { vig: .56 });
}

// ── c03 : mekân. Yamaçtaki mahalle; o alttan geçtikçe pencereler söner ──
// Yeni mekân böyle yazılır: uzaktan yakına katmanlar, her katman para(c, derinlik, …) içinde. Derinlik .3 uzak, 1 kahramanın düzlemi.
function b_ev(x, y, w, h, i, sonuk, yakin) {               // ahşap ev: gövde, cumba, saçak, kafesli pencereler. sonuk(x) 0…1
  const col = mixc(['#4a4372', '#3b4a72', '#58446a', '#3a4066'][i % 4], '#10132c', yakin ? .1 : .4), sh = mixc(col, '#080a1c', .5), P = [];
  cel(P_rr(x, y - h, w, h + 40, 3), col, sh, w * .24, 0, { lw: yakin ? 4 : 2.6 }); for (let q = 1; q < 5; q++) line([[x, y - h + q * h / 5], [x + w, y - h + q * h / 5]], 1.8, rgba(OL, .3), false);
  cel(P_poly([[x + w * .10, y - h * .86], [x + w * .90, y - h * .86], [x + w * .90, y - h * .42], [x + w * .78, y - h * .34], [x + w * .22, y - h * .34], [x + w * .10, y - h * .42]]), mixc(col, '#ffffff', .07), sh, w * .18, 0, { lw: yakin ? 3.6 : 2.4 });
  cel(P_poly([[x - w * .10, y - h + 3], [x + w * 1.10, y - h + 3], [x + w * .84, y - h * 1.20], [x + w * .16, y - h * 1.20]]), '#33203c', '#1e1228', w * .2, 0, { lw: yakin ? 4 : 2.6 });
  for (const [a, b, ww, hh] of [[.18, .78, .18, .30], [.41, .78, .18, .30], [.64, .78, .18, .30], [.18, .24, .20, .20], [.64, .24, .20, .20]]) P.push([x + w * a, y - h * b, w * ww, h * hh, sonuk(x + w * a), w * .42]);
  return P;
}
// pencereler en son: önce hepsinin parlaması, sonra camlar. Tersi olursa sarı cam yeşile kayar. Işık sönerken sarıdan önce kor turuncuya, sonra laciverte iner
function b_camlar(L, lw) {
  for (const [x, y, w, h, sn, r] of L) if (sn < 1) glow(x + w / 2, y + h / 2, r * 1.5, '#ff9a3a', .34 * (1 - sn));
  for (const [x, y, w, h, sn] of L) { ink(P_rr(x, y, w, h, 3), sn < .5 ? mixc('#ffcf74', '#c05a1e', sn * 2) : mixc('#c05a1e', '#161a38', sn * 2 - 1), { lw }); line([[x + w / 2, y], [x + w / 2, y + h]], 2, OL, false); line([[x, y + h * .5], [x + w, y + h * .5]], 2, OL, false); }
}
function b_mahalle(c, t, on) {                             // on: ışığı sönen çizginin x'i; solunda kalan pencereler karanlık
  const sn = x => ss(-60, 60, on - x);
  para(c, .3, () => { gok(c, t, 'gece', { ufuk: 760, ay: [1500, 150, 84] }); });
  para(c, .42, () => { ctx.fillStyle = '#1a2150'; smooth([[-400, 900], [-400, 420], [100, 330], [560, 286], [1000, 330], [1500, 420], [2300, 470], [2300, 900]], true, .5); ctx.fill(); cami(590, 306, .86, '#1a2150', 4, { isik: '#c98a4a' }); const L = []; for (let i = 0; i < 22; i++) { const x = -160 + i * 104 + hash(i + 60) * 16; L.push(...b_ev(x, 500 - 92 * Math.exp(-Math.pow((x - 600) / 620, 2)) + 20 * hash(i + 4), 78 + 20 * hash(i + 31), 84 + 26 * hash(i + 37), i + 1, sn, 0)); } b_camlar(L, 1.8); });
  para(c, .55, () => { const L = []; for (let i = 0; i < 17; i++) L.push(...b_ev(-160 + i * 134 + hash(i) * 20, 650 - 40 * Math.sin(i * .5 + .4), 104 + 26 * hash(i + 3), 118 + 34 * hash(i + 7), i, sn, 0)); b_camlar(L, 2.2); });
  para(c, .75, () => { const L = []; for (let i = 0; i < 12; i++) L.push(...b_ev(-200 + i * 204 + hash(i + 20) * 24, 806 - 24 * Math.sin(i * .7 + 2), 164 + 26 * hash(i + 5), 180 + 40 * hash(i + 9), i + 2, sn, 1)); b_camlar(L, 3); });
  para(c, .95, () => { ctx.fillStyle = vgrad(800, 1200, [[0, '#2a2e5c'], [1, '#121432']]); ctx.fillRect(-400, 812, 2800, 700); for (let r = 0; r < 5; r++) for (let q = -3; q < 20; q++) { ctx.fillStyle = rgba('#8d96d8', .10 + .14 * hash(q * 3 + r)); ctx.beginPath(); ctx.ellipse(q * 128 + (r % 2) * 64, 846 + r * 42, 58, 13, 0, 0, TAU); ctx.fill(); } });
}
function c03(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 860, y: 560, s: 1.10, r: -.008 }, { x: 1040, y: 575, s: 1.17, r: .004 }), X = lerp(560, 1290, lt / dur), y = 1016;
  cam(c, () => { b_mahalle(c, t, X + 40);
    ctx.save(); ctx.translate(X + 90, 1014); ctx.scale(1, .16); glow(0, 0, 640, '#ff9a3a', .75); ctx.restore();      // yere düşen ışık: basılmış glow
    const B = { kim: 'bekci', x: X, y, s: .52, t, yuru: lt * 11 + 1, fx: .9, bak: [.8, -.3], kas: -.1, agiz: 'gulus', kolSol: { ...kolHedef(-1, -196, 452), el: 'yumruk' }, kolSag: { ab: .62, bend: .95 }, arka: () => { ctx.translate(-206, 1000); b_sopaUzak(1120); ctx.translate(206, -1000); } }, E = elYeri(B, 1);
    golge(X, y, 90, .5); isik2({ ton: '#b8a0b8', a: .5, rim: '#ffa63c', yon: [1, -.1], w: 6, hale: .6, rim2: '#a9bbff', yon2: [-1, -.4], w2: 3 }, () => kisi(B));
    b_fener(E[0], E[1] - 6, .34, t, { sal: .10 * Math.sin(lt * 11), hale: .9 }); });
  specks(5, 30, t, 'dust', { col: '#ffd9a0' }); finish(t, { vig: .5 });
}

// ── c04 : yüz ve fener. "uyurdu"da parmağını dudağına götürür ──
function c04(lt, dur, t) {
  const w = b_w(lt, t), sus = eo((lt - w(SOZ.uyurdu) + .10) / .26), kis = ss(0, .5, lt - w(SOZ.uyurdu)), c = camGlide(lt / dur, { x: 985, y: 540, s: 1.02, r: .006 }, { x: 930, y: 520, s: 1.12, r: -.006 });
  bulanik(10, () => cam(c, () => { b_mahalle({ x: c.x + 260, y: c.y - 60, s: 1 }, t, 700 + lt * 900); glow(1450, 640, 1000, '#ff6a2a', .36 - .12 * kis); }));
  cam(c, () => {
    const X = 700, Y = 868, S = 1.5;
    isik2({ ton: '#c99a94', a: .42, rim: '#ffa640', yon: [1, -.02], w: 14, hale: .95 - .3 * kis, rim2: '#a9bbff', yon2: [-1, -.45], w2: 6 }, () =>
      portre({ kim: 'bekci', x: X, y: Y, s: S, t, faz: 1, fx: lerp(.5, -.3, sus), don: .01, egik: lerp(.045, -.03, eio((lt - .2) / 1)) + .010 * Math.sin(t * 1.7), kas: lerp(.2, -.35, sus), bak: [lerp(.9, .25, ss(-.1, .15, lt - w(SOZ.uyurdu))), lerp(-.1, 0, sus)], agiz: 'gulus' }));
    b_fenerEl(1440, 250 + 5 * Math.sin(t * 2.1), 1.12, t, { alev: 1 - .55 * kis, sal: .05 * Math.sin(t * 2.4), hale: .85, don: -.34, kol: 1300 });
    if (sus > 0) isik2({ ton: '#d0a090', a: .38, rim: '#ffb050', yon: [1, -.1], w: 10, hale: .6 }, () => el({ x: lerp(560, X + 92, sus), y: lerp(1350, 868, sus), s: 1.12, don: lerp(-.5, .07, sus) + .02 * Math.sin(t * 5), poz: 'isaret', kim: 'bekci', kol: 900, serit: false, onde: b_manset }));
  });
  if (lt > w(SOZ.uyurdu) + .05) yazi(EKRAN.sus, 1140, 214, pop(lt, w(SOZ.uyurdu) + .06), { size: 96, rest: -5, fill: '#ffe9b8' });
  specks(6, 26, t, 'ember', { box: [900, 200, 1000, 900] }); finish(t, { vig: .5 });
}
