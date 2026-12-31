// cekimler.js: filmin çekimleri. Çekim n = cNN(lt, sure, t):  lt = kesmeden beri geçen saniye, sure = çekimin uzunluğu, t = filmin saniyesi.
// Her çekim aynı kalıpla yazılır:
//   1. w(i): i. kelimenin bu çekim içindeki saniyesi. Hareketler gözle değil, bu saniyelere göre başlar.
//   2. c = camGlide(lt / sure, A, B): tek yönde, yavaş kamera. Hiç durmaz, hiç sıçramaz.
//   3. cam(c, () => { uzak → orta → kahraman → ön plan })
//   4. finish(t): köşe karartması + doku. Yazılar bundan sonra gelir ki temiz kalsın.
// BURASI DEĞİŞİR: sahneler sizin hikâyenizin sahneleri olur. Kalıp aynı kalır.

// ── vuruşlar: ekranın titreyip parladığı anlar ──────────────────────────────────────────────
// BURASI DEĞİŞİR: [an, sarsıntı px, ışık 0…1, süre sn, ışık rengi]. An hep bir kelimeye bağlı. Yalnız kancada; "Ama şimdilik"ten sonra hiç yok.
const VURUS = [
  [0, 0, .62, .26, '#ffe9c4'],                               // kahraman ışığın içinden gelir
  [kel(SOZ.ulak) + .06, 36, .36, .42, '#ffe6bd'],            // adı çakılır
  [kel(SOZ.tek) + .02, 16, .30, .24, '#dfe0ff'],             // şimşek
  [kel(SOZ.dalardin) + .10, 30, .22, .30, '#dfe0ff'],        // toza dalar
  [kel(SOZ.mektup) + .05, 14, .10, .20, '#ffe6bd'],          // mektup avuca oturur
  [kel(SOZ.durdu) + .06, 42, .26, .38, '#ffe6bd'],           // iki ordu birden durur
];
function herKare(t) { if (t < kel(SOZ.ama) - .09) vurusIsle(t, VURUS); }

// ── bu filmin mekân parçaları ───────────────────────────────────────────────────────────────
// tek parça toz bulutu: B = [[x, y, yarıçap], …]. Yuvarlaklar ayrı katmanda birleşir, sonra bütün olarak saydamlaşır (üst üste binen daire görünmez)
function u_toz(B, a, col = '#e6cfa6', sh = '#b98f68') {
  if (a <= 0) return; const L = layer('u_toz'), g = L.getContext('2d'); g.setTransform(ctx.getTransform());
  withCtx(g, () => { for (const [c, dx, dy, q] of [[sh, 0, 0, 1], [col, .16, -.18, .80]]) { ctx.fillStyle = c; ctx.beginPath(); for (const [x, y, r] of B) { ctx.moveTo(x + dx * r + r * q, y + dy * r); ctx.arc(x + dx * r, y + dy * r, r * q, 0, TAU); } ctx.fill(); } });
  ctx.save(); baseT(); ctx.globalAlpha = a; ctx.drawImage(L, 0, 0, W, H); ctx.restore();
}
// üstümüze yıkılan toz duvarı: x0'dan sağa doğru her yeri kaplar, tepesi öne eğilir, içi yavaşça döner
function u_tozDuvari(x0, t) {
  const kenar = y => 150 * Math.pow(Math.abs(y - 430) / 430, 1.6) - 210 * ss(300, -60, y);                                   // ön yüzün eğrisi: ortası oyuk, tepesi önde
  [['#4d3630', 0], ['#6d4c40', 120], ['#8e6751', 260], ['#ad8263', 430]].forEach(([col, geri], s) => {
    const xx = x0 + geri, n = 11, M = []; for (let i = 0; i < n; i++) { const h = k => hash(i * 7.3 + s * 31 + k), y = -110 + i * 122 + 30 * Math.sin(t * 1.5 + i * 2 + s), r = 96 + 76 * h(1); M.push([xx + kenar(y) + 46 * h(2) + 26 * Math.sin(t * 2.1 + i * 1.7 + s), y, r]); }
    const kat = (c, dx, dy, q) => { ctx.fillStyle = c; ctx.beginPath(); for (const [x, y, r] of M) { ctx.moveTo(x + dx * r + r * q, y + dy * r); ctx.arc(x + dx * r, y + dy * r, r * q, 0, TAU); } ctx.fill(); };
    kat(col, 0, 0, 1); poly([...M.map(p => [p[0], p[1]]), [xx + 2600, 1500], [xx + 2600, -300]]); ctx.fill();
    kat(mixc(col, '#ffdcae', .13), .20, -.16, .70); kat(mixc(col, '#ffdcae', .24), .30, -.26, .40);                          // her yuvarlağın ışık alan içi: iki düz ton
  });
}
// yerde hızla akan toz ve ot çizgileri (atın hızı buradan okunur)
function u_yerAkisi(y0, y1, hiz, t, col, n = 26) {
  ctx.lineCap = 'round'; for (let i = 0; i < n; i++) { const h = k => hash(i * 5.1 + k), y = lerp(y0, y1, h(1)), d = .5 + (y - y0) / (y1 - y0), L = (90 + 240 * h(2)) * d, x = W + 500 - ((h(3) * 3200 + t * hiz * d) % 3200); ctx.strokeStyle = rgba(col, .25 + .4 * h(4)); ctx.lineWidth = 3 + 7 * d * h(5); ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + L, y); ctx.stroke(); }
}
// atın arkasında kalkan toz: (x,y) arka ayak, r büyüklük
function u_atTozu(x, y, r, t, col, sh) {
  const B = []; for (let i = 0; i < 12; i++) { const k = (t * 1.7 + i / 12) % 1; B.push([x - r * 1.5 * k - 24 * hash(i + 4), y - r * (.05 + .34 * k * hash(i + 9)), r * (.05 + .22 * Math.sin(Math.PI * Math.min(1, k * 1.05))) * (.7 + .6 * hash(i))]); } u_toz(B, .92, col, sh);
}
// şimşek: x'te gökten yere kırık çizgi. k 0…1 ömrü
function u_simsek(x, y0, y1, k, seed = 1) {
  if (k <= 0 || k >= 1) return; const P = []; for (let i = 0; i <= 9; i++) P.push([x + (i ? (hash(i * 3 + seed) - .5) * 150 : 0) + i * 12, lerp(y0, y1, i / 9)]);
  ctx.save(); ctx.globalAlpha = (1 - k) * (.6 + .4 * Math.sin(k * 40)); ctx.lineJoin = 'miter'; for (const [w, c] of [[26, rgba('#b9c0ff', .35)], [12, '#e8eaff'], [5, '#ffffff']]) { ctx.strokeStyle = c; ctx.lineWidth = w; poly(P, false); ctx.stroke(); poly([P[4], [P[4][0] + 90, P[4][1] + 80], [P[4][0] + 120, P[4][1] + 190]], false); ctx.stroke(); } ctx.restore(); glow(x + 40, (y0 + y1) / 2, 620, '#b9c0ff', .5 * (1 - k));
}
// ön plandaki koyu ot: kameraya yakın, kenarlarda. Derinlik verir
function u_onOt(y, t, col = '#3a2226', seed = 1) { for (let i = 0; i < 34; i++) { const h = k => hash(i * 4.7 + seed + k), x = -80 + i * 62 + 40 * h(1), kenar = Math.abs(x - W / 2) / (W / 2), L = (60 + 190 * h(2)) * (.25 + kenar * kenar), sw = Math.sin(t * 2.6 + x * .01) * 14 + 24; taper(Array.from({ length: 9 }, (_, j) => [x - sw * Math.pow(j / 8, 1.8) * 1.4, y - L * j / 8]), 19, col, [.02, .95]); } }

// ── c01: güneşin içinden bir atlı çıkar (geniş) ─────────────────────────────────────────────
function c01(lt, sure, t) {
  const u = clamp(lt / sure), c = camGlide(u, { x: 960, y: 548, s: 1.02 }, { x: 978, y: 538, s: 1.05 }), k = 1 - Math.pow(1 - u, 1.7);
  const x = lerp(930, 1050, k), y = lerp(822, 1000, k), s = lerp(.24, .74, k);          // uzaktan yakına: hem büyür hem aşağı iner
  cam(c, () => {
    bozkir(c, t, 'aksam', { ufuk: 800, gx: 960, gy: 520, gr: 250, seed: 3, daglar: [[60, 700, 200, 40], [560, 860, 190, -60], [1400, 900, 230, 60], [1900, 800, 280, -30]] });
    u_atTozu(x - 180 * s, y + 6, 480 * s, t + 3, '#f0c998', '#c98d6a'); golge(x, y + 8, 330 * s, .35);
    const atli = () => u_atli({ x, y, s, t, faz: 1 + t * 15, ruzgar: 1, kisi: { kolSol: kolHedef(-1, 60, 480), kolSag: kolHedef(1, 190, 440), don: .05 } });
    atli(); siluet('#3a1c2c', atli, 1 - ss(.05, .85, u));                                     // önce kara gölge, sonra renkleri açılır
  });
  u_onOt(H + 20, t); finish(t);
}

// ── c02: kahraman. Başını kaldırır, mektubu gösterir, adı çakılır (orta plan) ───────────────
function c02(lt, sure, t) {
  const w = i => kel(i) - (t - lt), c = camGlide(lt / sure, { x: 930, y: 545, s: 1.0 }, { x: 980, y: 530, s: 1.06 }), v = w(SOZ.ulak) + .06;      // v = vuruş anı
  const kalk = eback((lt - v + .10) / .34), kol = eback((lt - v - .02) / .42), hx = 1270, hy = 1530, hs = 1.24;
  cam(c, () => {
    bozkir(c, t, 'aksam', { ufuk: 850, gx: 1290, gy: 400, gr: 260, seed: 5, daglar: [[100, 800, 330, 40], [760, 760, 240, -60], [1500, 900, 300, 60], [2000, 800, 380, -30]] });
    para(c, .7, () => u_atli({ x: 1130, y: 1330, s: 1.0, t, yon: -1, faz: null, basEg: -.05 + .05 * Math.sin(t * 2.2), kisi: null }));                    // atı arkasında durur
    kisi({ kim: 'ulak', x: hx, y: hy + 16 * Math.exp(-Math.max(0, lt - v) * 9) * (lt > v ? 1 : 0), s: hs, t, faz: 2, ruzgar: .95, don: lerp(-.05, .015, kalk), egik: lerp(.22, -.03, kalk), fx: lerp(.5, -.25, kalk), bak: [lerp(.4, -.25, kalk), lerp(.7, 0, kalk)], kas: .45,
      agiz: lt > v + .35 ? 'gulus' : 'duz', kirp: lt < v - .04 ? .8 : kirp(t, 4), mektupVar: false, kolSol: kolHedef(-1, -168, 500), kolSag: { ...kolHedef(1, lerp(150, 300, kol), lerp(470, 90, kol), { ters: true }), esya: mektupEl(lerp(1.6, -.5, kol), 220) } });
  });
  u_onOt(H + 30, t, '#321c22', 7); specks(2, 26, t, 'ember', { wind: -60 }); finish(t);
  cakAd('ULAK', 'yani sen', 545, 745, lt - v, { size: 200, en: 760 });                                                                                   // BURASI DEĞİŞİR: kahramanın adı
}

// ── c03: toz duvarına dörtnala (at kadrajı doldurur) ────────────────────────────────────────
function c03(lt, sure, t) {
  const w = i => kel(i) - (t - lt), u = lt / sure, c = camGlide(u, { x: 930, y: 560, s: 1.0 }, { x: 995, y: 550, s: 1.045 }), x = lerp(660, 900, u), hiz = 1500;
  cam(c, () => {
    bozkir(c, t, 'firtina', { ufuk: 690, gunessiz: true, seed: 2 });
    u_simsek(1240, -60, 690, (lt - w(SOZ.tek)) / .30, 4);
    para(c, .85, () => u_tozDuvari(lerp(1560, 1330, u), t));
    u_yerAkisi(720, 1080, hiz, t, '#c9a27c');
    u_atTozu(x - 210, 1030, 460, t, '#caa27e', '#8f6a54'); golge(x + 10, 1034, 330, .4);
    u_atli({ x, y: 1030 + 8 * Math.sin(t * 30), s: .79, t, faz: t * 15, ruzgar: 1, basEg: .10, kisi: { maske: true, don: .12, kas: .9, fx: .6, bak: [.9, 0], kirp: .25, kolSol: kolHedef(-1, 90, 470), kolSag: kolHedef(1, 230, 420) } });
    u_yerAkisi(1010, 1180, hiz * 1.7, t, '#e2bf98', 14);
  });
  specks(8, 60, t, 'dust', { wind: -700, size: 5, col: '#f0d2ae' }); finish(t, { vig: .55 });
  etiket('TEK BAŞINA', 'at sayılmaz', 330, 180, pop(lt, w(SOZ.tek) - .25));                                                                                  // kuru bir not: anlatıcının söylemediği espri
}

// ── c04: yüz (çok yakın) ────────────────────────────────────────────────────────────────────
function c04(lt, sure, t) {
  const w = i => kel(i) - (t - lt), c = camGlide(lt / sure, { x: 945, y: 540, s: 1.0 }, { x: 980, y: 534, s: 1.04 }), v = w(SOZ.dalardin) + .10, kis = ss(v - .06, v + .10, lt), sag = Math.sin(t * 26) * 4;
  bulanik(10, () => cam(c, () => { bozkir(c, t, 'firtina', { ufuk: 860, gunessiz: true, seed: 2 }); u_tozDuvari(lerp(1500, 1040, lt / sure), t); u_simsek(420, -60, 860, (lt - v) / .34, 9); }));
  cam(c, () => {
    kisi({ kim: 'ulak', x: 930, y: 3330 + sag, s: 3.05, t, ruzgar: 1, maske: true, don: .03, egik: lerp(0, .05, kis), fx: .35, bak: [lerp(.1, .75, kis), .05], kas: lerp(.5, 1.15, kis), kirp: lerp(.05, .42, kis), kolSol: { ab: .1 }, kolSag: { ab: .1 } });
  });
  // yüzün önünden geçen toz şeritleri
  for (let i = 0; i < 7; i++) { const h = k => hash(i * 9 + k), x = W + 700 - ((h(1) * 3400 + t * 2600) % 3400), y = 120 + h(2) * 900; taper([[x, y], [x + 260, y - 10], [x + 620, y + 14]], 16 + 30 * h(4), rgba('#f0d3ac', .30 + .25 * h(3)), [.25, .7]); }
  specks(5, 50, t, 'dust', { wind: -900, size: 7, col: '#ffe2bd' }); finish(t, { vig: .6 });
}

// ── c05: çantadan çıkan mühürlü mektup (yakın plan el ve eşya) ──────────────────────────────
// Ruloyu saran yumruk. (0,0) rulonun ortası, ruloCiz() elin içinde kalan kısmı çizer.
function u_yakinEl(ruloCiz) {
  const [sk, sh] = KISI.ulak.ten;
  cel(P_seg([640, 700], [262, 196], 330, 236, 60), U.mavi[0], U.mavi[1], 40, -10);                                                                          // kol
  { const P = [], n = 30; for (let i = 0; i < n; i++) { const a = i / n * TAU, k = i % 2 ? 1 : 1.13, u = Math.cos(a) * 172 * k, v = Math.sin(a) * 104 * k; P.push([306 + u * .77 + v * .62, 236 + u * -.62 + v * .77]); }                        // kürk manşet
    cel(P_smooth(P, .4), U.tilki[0], U.tilki[1], 30, -8, { shade: () => { for (let i = 0; i < 26; i++) { const u = -150 + (i % 13) * 25, v = i < 13 ? -52 : 22, q = [306 + u * .77 + v * .62, 236 + u * -.62 + v * .77]; line([q, [q[0] + 24, q[1] + 34]], 8, i % 2 ? U.tilki[2] : U.tilki[1]); } } }); }
  cel(P_smooth([[40, -168], [150, -196], [238, -120], [262, 20], [230, 150], [130, 196], [30, 170]], .5), sk, sh, 26, 10);                                  // avuç
  ruloCiz();
  cel(P_smooth([[176, -150], [90, -226], [-20, -262], [-74, -236], [-60, -196], [20, -176], [110, -110]], .5), sk, sh, 8, -14); ink(P_smooth([[-66, -234], [-30, -254], [-14, -236], [-40, -208], [-62, -212]], .5), '#f0c9a4', { lw: 3 });      // başparmak + tırnak
  for (let i = 0; i < 4; i++) { const y = -108 + i * 80, L = [-118, -128, -120, -96][i], r = [41, 42, 40, 35][i]; cel(P_limb([176 - i * 6, y - 8], [L, y + 10], r + 5, r), sk, sh, 6, -16); ink(P_ell(L - 6, y + 8, r * .52, r * .60, .1), '#f0c9a4', { lw: 3 }); line([[62, y - 30], [72, y - 4], [64, y + 22]], 4, rgba(OL, .45)); }      // dört parmak
}
function c05(lt, sure, t) {
  const w = i => kel(i) - (t - lt), c = camGlide(lt / sure, { x: 930, y: 560, s: 1.0 }, { x: 965, y: 540, s: 1.045 }), v = w(SOZ.mektup) + .05, cik_ = eback(clamp((lt + .10) / (v + .10))), tt = Math.exp(-Math.max(0, lt - v) * 9) * (lt > v ? 1 : 0);
  bulanik(12, () => cam(c, () => { bozkir(c, t, 'aksam', { ufuk: 760, gx: 480, gy: 330, gr: 190, seed: 4 }); }));
  cam(c, () => {
    huzme(820, 430, 1300, 14, '#ffd9a0', .16, t, t * .06);
    ctx.save(); ctx.translate(lerp(900, 850, cik_), lerp(1030, 600, cik_) + 10 * tt); ctx.rotate(lerp(.34, .13, cik_) + .02 * Math.sin(t * 2) + .03 * tt); olcek(1.16, () => u_yakinEl(() => u_mektup(830, 190, { kurdele: -.355 }))); parilti(48, -372, 120, (lt - v + .12) / .42); ctx.restore();                              // mühür parlar
    // çantanın ağzı ön planda, mektup içinden çıkar
    ctx.save(); ctx.translate(560, 985 + 50 * lt / sure); ctx.rotate(-.05); cel(P_smooth([[-560, -40], [-300, -110], [0, -86], [300, -112], [560, -36], [620, 320], [-620, 320]], .35), PAL.deriHi, PAL.deri, 60, 0, { lw: 6, shade: () => { ctx.setLineDash([26, 20]); line([[-540, 0], [-290, -66], [0, -42], [290, -68], [540, 4]], 7, '#e2bd86'); ctx.setLineDash([]); } }); cel(P_ell(-250, 14, 38, 38), PAL.altin, PAL.altinSh, 10, 0, { lw: 5 }); ink(P_ell(-250, 14, 13, 13), PAL.deriSh, { lw: 4 }); ctx.restore();
  });
  specks(3, 24, t, 'ember', { wind: -40 }); finish(t);
  etiket('MEKTUP', 'sakın açma', 1480, 240, pop(lt, .16), { size: 58 });
}

// ── c06: iki ordu, ortada o. "durdururdu"da herkes aynı anda durur (geniş) ──────────────────
// tek asker: kit kuklası, elinde mızrak. yon 1 sağa yürür, −1 sola. dur 0 koşar … 1 durmuş, geri yaslanmış
function u_er(x, y, s, yon, i, dur, t, td = 0) {                                             // td: durduğundan beri geçen sn; önce ulağa, sonra karşıdakine bakar
  const f = (t * 13 + i * 1.9) * (1 - dur), renk = yon > 0 ? [PAL.turkuazSh, '#114f4a'] : ['#a4442f', '#742a1c'];
  golge(x, y + 4, 90 * s * 1.2, .3); kisi({ kim: i % 2 ? 'asker' : 'bizans', giy: 'zirh2', kask: yon > 0 ? 'migfer' : 'bork', x, y, s, t, yon, faz: i, renk, yuru: dur < 1 ? f : undefined, don: lerp(.17, -.10, dur) * 1, fx: .6, bak: [.8, lerp(0, -.45, dur) + .45 * ss(.35, .55, td - .04 * i)], egik: lerp(0, -.05, dur) + .07 * ss(.35, .55, td - .04 * i), kas: lerp(1, -.6, dur), saskin: dur > .6, agiz: dur > .5 ? 'acik' : 'duz', ac: dur > .5 ? .25 : 0,
    kolSag: { ...kolHedef(1, lerp(150, 190, dur), 400), esya: mizrakEl(760), esyaAci: lerp(-1.72, -3.08, dur) + .03 * Math.sin(t * 5 + i) }, kolSol: kolHedef(-1, lerp(0, -170, dur), lerp(440, 330, dur)) });      // mızrak: koşarken ileri, durunca dik
}
function c06(lt, sure, t) {
  const w = i => kel(i) - (t - lt), v = w(SOZ.durdu) + .06, c = camGlide(lt / sure, { x: 960, y: 560, s: 1.0 }, { x: 960, y: 542, s: 1.065 }), dur = eback(clamp((lt - v + .03) / .20)), g = Math.min(lt, v), kos = 210 * g + 34 * eo(clamp((lt - v) / .3)), dr = clamp(dur);      // koşu, vuruşta kesilir
  cam(c, () => {
    bozkir(c, t, 'safak', { ufuk: 660, gx: 960, gy: 380, gr: 150, seed: 6 });
    para(c, .7, () => { ordu(-420 + kos * .5, 560 + kos * .5, 740, 130, dr ? v : t, { col: '#24524f', sancak: PAL.turkuaz, seed: 3, mizrak: .1 }); ordu(1360 - kos * .5, 2340 - kos * .5, 740, 130, dr ? v : t, { col: '#5a2f2a', sancak: '#c0432f', seed: 8, mizrak: .1 }); });
    for (let i = 2; i >= 0; i--) { u_er(330 - i * 185 + kos * .8, 872 + (i % 2) * 22, .44, 1, i, dr, t, lt - v); u_er(1590 + i * 185 - kos * .8, 872 + (i % 2) * 22, .44, -1, i + 5, dr, t, lt - v); }
    // ulak: dörtnala ortaya girer, vuruşta durur, mektubu kaldırır
    const kal = eback(clamp((lt - v + .12) / .22)), ux = lerp(640, 930, eo(lt / v)), gel = lt < v - .05; golge(ux + 20, 968, 330, .4); if (gel) u_atTozu(ux - 160, 966, 330, t, '#ecd7b2', '#c4a274');
    u_atli({ x: ux, y: 960, s: .68, t, faz: gel ? t * 15 : null, basEg: gel ? .06 : -.14 + .05 * Math.sin(t * 6), ruzgar: gel ? 1 : .6, kisi: { kas: .7, don: gel ? .08 : -.04, agiz: lt > v - .06 ? 'acik' : 'duz', ac: lt > v - .06 ? .8 * (1 - ss(v + .4, v + .6, lt)) : 0, kolSol: kolHedef(-1, -40, 480), kolSag: { ...kolHedef(1, lerp(190, 215, kal), lerp(420, -50, kal), { ters: true }), esya: mektupEl(0, 250), esyaAci: lerp(-1.4, -3.4, kal) } } });
    for (let i = 1; i >= 0; i--) { u_er(70 - i * 290 + kos * .95, 1062, .60, 1, i + 9, dr, t, lt - v); u_er(1850 + i * 290 - kos * .95, 1062, .60, -1, i + 13, dr, t, lt - v); }
    const td = lt - v; if (td > 0) for (const [x, sg] of [[350, 1], [1570, -1]]) u_toz(Array.from({ length: 9 }, (_, i) => [x + (i - 4) * 74 + sg * 120 * eo(td / .5), 1070 - 60 * hash(i + x) * eo(td / .5), 34 + 60 * hash(i * 3 + 1) * eo(td / .3)]), .95 * (1 - ss(.35, .85, td)), '#ecd7b2', '#c4a274');
  });
  specks(4, 30, t, 'dust'); finish(t);
  balon('Durun!', 500, 200, 848, 286, pop(lt, v - .04, .2), { size: 74 });
}

// ── c07: mekân. Sakin sabah, oba, aynı at (geniş, sessiz karşıtlık) ─────────────────────────
function c07(lt, sure, t) {
  const w = i => kel(i) - (t - lt), c = camGlide(lt / sure, { x: 930, y: 548, s: 1.02 }, { x: 965, y: 554, s: 1.055 }), eg = lerp(.10, .70, eio(clamp((lt - .06) / .60)));
  cam(c, () => {
    bozkir(c, t, 'gunduz', { ufuk: 660, cadir: 4, gx: 1500, gy: 190, seed: 2 }); u_cimen(700, t);
    yurt(470, 905, 1.02, t, 1); golge(1330, 962, 330, .22); u_atli({ x: 1340, y: 955, s: .74, t, yon: -1, faz: null, basEg: eg, kisi: null });
    golge(900, 968, 130, .25); bebek({ x: 900, y: 945, s: .42, t: t + .4, yuz: 'uyku' });
  });
  u_onOt(H + 26, t, '#4f6b34', 3); specks(6, 26, t, 'dust'); finish(t, { vig: .30 });
}
// taze çimen örtüsü + birkaç çiçek (kitin bozkırı sarı ottur)
function u_cimen(y0, t) {
  ctx.fillStyle = vgrad(y0 - 30, 1200, [[0, rgba('#9fb45c', 0)], [.10, rgba('#9fb45c', .9)], [1, '#6f8f42']]); ctx.fillRect(-300, y0 - 30, W + 600, 700);
  for (let i = 0; i < 60; i++) { const h = k => hash(i * 3.9 + k), y = y0 + 24 + 380 * Math.pow(h(1), .8), x = -100 + h(2) * (W + 200), s = .5 + (y - y0) / 300, sw = Math.sin(t * 1.8 + x * .01) * 4 * s; for (const d of [-6, 0, 6]) taper([[x + d * s * .5, y], [x + d * s + sw * .5, y - 12 * s], [x + d * 1.4 * s + sw, y - 23 * s]], 5 * s, '#587636', [.02, .6]);
    if (i % 5 === 0) { ctx.fillStyle = i % 2 ? '#fff6e2' : '#e8553f'; for (let j = 0; j < 5; j++) { const a = j / 5 * TAU; ctx.beginPath(); ctx.arc(x + 26 * s + Math.cos(a) * 5 * s + sw, y - 16 * s + Math.sin(a) * 5 * s, 3.6 * s, 0, TAU); ctx.fill(); } ctx.fillStyle = '#f2b93b'; ctx.beginPath(); ctx.arc(x + 26 * s + sw, y - 16 * s, 3 * s, 0, TAU); ctx.fill(); } }
}

// ── c08: bebek. Koca börk "bebeksin"de kafasına düşer (yakın) ───────────────────────────────
function c08(lt, sure, t) {
  const w = i => kel(i) - (t - lt), c = camGlide(lt / sure, { x: 950, y: 560, s: 1.0 }, { x: 985, y: 520, s: 1.10 }), v = w(SOZ.bebek) + .12, d = lt - v;
  // börk: yukarıdan düşer, gözlerini örter, bebek kafasını oynatınca geri kayar
  const kaskY = d < 0 ? lerp(-330, 62, ei(clamp((d + .26) / .26))) : lerp(62, -6, eio(clamp((d - .55) / .45))) - 26 * Math.exp(-d * 8) * Math.abs(Math.sin(d * 16)), ez = d > 0 ? Math.exp(-d * 9) : 0, isir = Math.max(0, Math.sin(t * 7)) * ss(1.15, 1.35, d);
  bulanik(7, () => cam(c, () => { bozkir(c, t, 'gunduz', { ufuk: 640, cadir: 3, gx: 1540, gy: 170, seed: 2 }); u_cimen(680, t); yurt(330, 860, 1.25, t, 1); }));
  cam(c, () => {
    golge(1010, 1010, 420, .3); u_onAtBasi(1700, 330, t, lt);
    ctx.save(); ctx.translate(1010, 985); ctx.scale(1 + .03 * ez, 1 - .05 * ez);
    bebek({ x: 0, y: 0, s: 1.72, t, yuz: d < 0 ? 'uyku' : d < 1.0 ? 'saskin' : 'mutlu', bak: [lerp(0, .5, ss(1.0, 1.2, d)), .1], egik: 0, kask: d > -.30 ? 'tilki' : null, percem: d < -.03, kaskY, ruzgar: 0,
      on: () => {                                                                            // beşik uzayı: elindeki mektubu kemirir
        const k = ss(.95, 1.25, d), ex = lerp(150, 86, k), ey = lerp(-108, -98, k) - 4 * isir;
        cel(P_limb([168, -76], [ex + 12, ey + 14], 27, 22), PAL.keten, PAL.ketenSh, 9, 0); ctx.save(); ctx.translate(ex, ey); ctx.rotate(lerp(.75, 1.86, k) + .08 * isir); u_mektup(150, 34, { kurdele: -.30 }); ctx.restore(); cel(P_ell(ex + 2, ey + 2, 21, 20), '#e8b488', '#c68d62', 6, 0);
      } }); ctx.restore();
  });
  specks(6, 22, t, 'dust'); finish(t, { vig: .32 });
  etiket('ULAK', 'daha yürüyemiyor', 470, 250, pop(lt, v + .30), { size: 60 });                                                                        // BURASI DEĞİŞİR
  ctx.fillStyle = `rgba(12,6,4,${ss(sure - .35, sure - .03, lt)})`; ctx.fillRect(0, 0, W, H);                                                        // şablon burada biter; film uzayınca bu satırı son çekime taşıyın
}
// sağ kenardan uzanan at başı: merakla bebeğe bakar
function u_onAtBasi(x, y, t, lt) { u_atli({ x: x + 470, y: y + 900, s: 1.12, t, yon: -1, faz: null, basEg: .22 + .05 * Math.sin(t * 2) - .06 * ss(0, 1.5, lt), kisi: null }); }
