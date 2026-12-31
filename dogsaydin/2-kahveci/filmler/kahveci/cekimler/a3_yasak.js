// a3_yasak.js : c23–c34. Buyume, buyuk yangin, yasak, sokulen ocak, sahte berber.
// ── ortak yardimcilar ───────────────────────────────────────────────────────────────────────
const a3_GUN = { ton: '#ffe3bd', a: .5, rim: '#fff1cc', yon: [-1, -.45], w: 6, hale: .28, ic: .3 };          // gunduz, isik soldan ustten
// basa yapisik cizim: portre()'nin bas donusumunu tekrarlar (on: icinde cagir)
function a3_basta(t, faz, egik, fn) { const br = Math.sin(t * 1.9 + (faz || 0)); ctx.save(); ctx.translate(6, -40 + br * 3.2); ctx.rotate((egik || 0) + br * .006); ctx.translate(-6, 40); fn(); ctx.restore(); }
// dehsetle acilmis gozler (kitin gozlerinin ustune). f = fx*15, bx/by −1…1, k 0…1 acilma
function a3_gozler(f, bx, by, k = 1, goz = '#4a2c18') { for (const [cx0, w0, sg] of [[-24 + f * .9, 31, -1], [87 + f * .7, 21, 1]]) { const rx = w0 * 1.27 + 3, ry = lerp(17, 29, k), cy = -238; ink(P_ell(cx0, cy, rx, ry), '#fbf4e6', { lw: 3.4, shade: () => { ctx.fillStyle = 'rgba(70,26,12,.22)'; ctx.fillRect(cx0 - rx, cy - ry, rx * 2, 9); const ix = cx0 + bx * rx * .42, iy = cy + by * ry * .4; ctx.fillStyle = goz; ctx.beginPath(); ctx.arc(ix, iy, 10.5, 0, TAU); ctx.fill(); ctx.fillStyle = '#0e0705'; ctx.beginPath(); ctx.arc(ix, iy, 5.6, 0, TAU); ctx.fill(); ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(ix + 4, iy - 4, 3.2, 0, TAU); ctx.fill(); } }); ctx.strokeStyle = OL; ctx.lineCap = 'round'; ctx.lineWidth = 6 * LWK; ctx.beginPath(); ctx.ellipse(cx0, cy, rx, ry, 0, Math.PI * 1.08, Math.PI * 1.92); ctx.stroke(); line([[cx0 - rx * .7, cy + ry + 8], [cx0, cy + ry + 11], [cx0 + rx * .7, cy + ry + 7]], 2.4, rgba(OL, .35)); } }
// yumusak toz bulutu. k 0…1
function a3_toz(x, y, r, k, col = '#ecd4aa', n = 9, a = .85) { if (k <= 0 || k >= 1) return; ctx.save(); ctx.globalAlpha *= 1 - k; for (let i = 0; i < n; i++) { const g = ctx.createRadialGradient(0, 0, 0, 0, 0, 1), px = x + (hash(i + r) - .5) * r * 1.8 * eo(k), py = y - hash(i + 3) * r * .6 * eo(k), q = r * (.3 + .35 * hash(i + 5)) * (.4 + eo(k)); ctx.save(); ctx.translate(px, py); ctx.scale(q, q * .8); g.addColorStop(0, rgba(col, a)); g.addColorStop(.5, rgba(col, a * .55)); g.addColorStop(1, rgba(col, 0)); ctx.fillStyle = g; ctx.fillRect(-1, -1, 2, 2); ctx.restore(); } ctx.restore(); }
// loblu bulut yolu (parlama, duman, balon)
function a3_lob(x, y, rx, ry, n, seed, t = 0, d = .16) { const P = []; for (let i = 0; i < n * 2; i++) { const a = i / (n * 2) * TAU, q = (i % 2 ? 1 - d : 1 + d * .5) * (1 + .1 * (hash(seed + i) - .5) + .03 * Math.sin(t * 3 + i * 1.7)); P.push([x + Math.cos(a) * rx * q, y + Math.sin(a) * ry * q]); } return P_smooth(P, .9); }
// genis, agir duman sutunu (yumusak kenarli)
function a3_duman(x, y, h, w, t, col, a, seed = 1) { ctx.save(); for (let i = 0; i < 16; i++) { const k = (t * .10 + i / 16 + hash(seed) * .5) % 1, r = w * (.5 + 1.5 * k), px = x + Math.sin(k * 5 + seed * 2 + t * .4) * w * .5 + k * k * w * 1.3, py = y - k * h, g = ctx.createRadialGradient(px, py, 0, px, py, r), A = a * Math.sin(Math.PI * clamp(k * .94 + .06)); g.addColorStop(0, rgba(col, A)); g.addColorStop(.62, rgba(col, A * .7)); g.addColorStop(1, rgba(col, 0)); ctx.fillStyle = g; ctx.fillRect(px - r, py - r, 2 * r, 2 * r); } ctx.restore(); }
// arkadan gorunen bas + omuz (kalabalik). tip: sarik | takke | bork
function a3_ense(x, y, s, tip, col) {
  ctx.save(); ctx.translate(x, y); olcek(s, () => {
    ink(P_smooth([[-66, -116], [66, -116], [160, -62], [222, 14], [240, 420], [-240, 420], [-222, 14], [-160, -62]], .35), col[0]);
    ink(P_smooth([[-92, -250], [-64, -310], [64, -310], [92, -250], [88, -120], [54, -40], [-54, -40], [-88, -120]], .5), col[1]);
    if (tip === 'sarik') { ink(P_smooth([[-70, -330], [-40, -400], [0, -414], [40, -400], [70, -330]], .4), col[0]); for (const [a, b, rx, ry] of [[0, -330, 112, 40], [0, -292, 128, 44], [0, -254, 118, 36]]) ink(P_ell(a, b, rx, ry, .04), col[2]); }
    else if (tip === 'takke') ink(P_smooth([[-100, -236], [-94, -320], [-40, -372], [40, -372], [94, -320], [100, -236], [0, -222]], .45), col[2]);
    else ink(P_smooth([[-96, -250], [-92, -400], [-30, -500], [60, -490], [98, -380], [96, -250], [70, -60], [-60, -40]], .4), col[2]);
  }); ctx.restore();
}
// ── c23 : kor uflenir, alev kareyi supurur, icinden buyumus halin cikar ─────────────────────
function a3_kiv(x, y, k, t, n = 40) { if (k <= 0 || k >= 1) return; for (let i = 0; i < n; i++) { const a = -Math.PI * (.05 + .95 * hash(i + 2)), d = (200 + 1500 * hash(i * 3 + 1)) * eo(k), px = x + Math.cos(a) * d, py = y + Math.sin(a) * d + 160 * k * k, q = (1 - k) * (3 + 5 * hash(i + 7)); ctx.strokeStyle = rgba(i % 3 ? '#ffd27a' : '#ff8a3a', 1 - k); ctx.lineCap = 'round'; ctx.lineWidth = q; ctx.beginPath(); ctx.moveTo(px, py); ctx.lineTo(px - Math.cos(a) * 34 * (1 - k), py - Math.sin(a) * 34 * (1 - k)); ctx.stroke(); } }
// bakir mangal + catlaklarindan isik sizan korler. (x,y) agiz ortasi, s 1 = 600 px genis
function a3_korlar(x, y, s, t, guc) {
  ctx.save(); ctx.translate(x, y); olcek(s, () => { glow(0, -20, 620, '#ff8a2e', .34 + .3 * guc);
    cel(P_smooth([[-300, 0], [-250, 130], [-120, 200], [120, 200], [250, 130], [300, 0]], .4), PAL.bakir, PAL.bakirSh, -40, -30, { shade: () => { ctx.fillStyle = rgba('#5a2410', .55); ctx.fillRect(-320, 84, 640, 8); for (let i = -9; i <= 9; i++) { ctx.beginPath(); ctx.arc(i * 30, 62, 7, 0, TAU); ctx.fill(); } } });
    const ag = P_ell(0, 0, 304, 66); ink(ag, '#ff6a18', { shade: () => { ctx.fillStyle = '#ff9a34'; ctx.beginPath(); ctx.ellipse(0, 6, 220, 40, 0, 0, TAU); ctx.fill(); const K = []; for (let i = 0; i < 46; i++) { const a = hash(i) * TAU, r = Math.sqrt(hash(i + 50)); K.push([Math.cos(a) * r * 280, Math.sin(a) * r * 50 - 6, i]); } K.sort((a, b) => a[1] - b[1]); for (const [px, py, i] of K) { const q = .75 + .6 * hash(i + 7), n = clamp(.12 + .55 * guc * hash(i + 9) + .18 * Math.sin(t * 6 + i * 2)), P = []; for (let j = 0; j < 6; j++) { const a = j / 6 * TAU + hash(i + j), r = 27 * q * (.8 + .4 * hash(i * 6 + j)); P.push([px + Math.cos(a) * r, py + Math.sin(a) * r * .62]); } ink(P_poly(P), mixc('#3d160d', '#ff8a30', n), { lw: 2.6, shade: () => { ctx.fillStyle = mixc('#ff7a22', '#ffd26a', n); ctx.beginPath(); ctx.ellipse(px, py + 16 * q, 28 * q, 9 * q, 0, 0, TAU); ctx.fill(); } }); } } });
    ctx.lineWidth = 15; ctx.strokeStyle = OL; ag(); ctx.stroke(); ctx.lineWidth = 8; ctx.strokeStyle = PAL.bakirHi; ag(); ctx.stroke(); for (let i = 0; i < 7; i++) flame(-190 + i * 62 + 10 * Math.sin(i * 3), 8 + (i % 2) * 14, (46 + 40 * hash(i + 3)) * (.7 + .7 * guc), t + i, i + 2); });
  ctx.restore();
}
// alev perdesi: alttan ustten gecen yangin bandi. u ust kenar, a alt kenar (ekran y'si)
function a3_alevPerde(u, a, t) {
  const cols = ['#2c0f0a', '#8f230b', '#d44712', '#f58326', '#ffb850'], AR = 210;
  const kenar = (y0, li, ters) => { const P = []; let x = -260 - 170 * hash(li * 3 + ters), i = 0; while (x < W + 300) { const h1 = hash(li * 11 + i * 2.3 + ters * 7), w = 150 + 170 * hash(li * 5 + i * 1.9 + ters), h = (ters ? 130 : 170) + (ters ? 230 : 400) * h1 * h1 * (1 + .12 * Math.sin(t * 13 + i * 2)), e = (hash(i + li * 3) - .35) * w * .55 + 30 * Math.sin(t * 10 + i * 1.7); P.push([x, y0 + 26 * hash(i + li)], [x + w * .22 + e * .15, y0 - h * .38], [x + w * .34 + e * .75, y0 - h * .78], [x + w * .5 + e * 1.25, y0 - h], [x + w * .60 + e * .55, y0 - h * .52], [x + w * .80, y0 - h * .16]); x += w; i++; } P.push([x, y0]); return P; };
  cols.forEach((col, li) => { const U = u + li * AR, A = a - li * AR; if (A <= U + 40) return; smooth([...kenar(U, li, 0), [W + 600, U], [W + 600, A], ...kenar(A, li, 1).reverse(), [-600, A], [-600, U]], true, .6); ctx.fillStyle = col; ctx.fill(); });
}
function c23(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 952, y: 554, s: 1.045 }, { x: 984, y: 544, s: 1.092 }), buyuk = lt > .41, MX = 1420, MY = 890, guc = ss(0, .26, lt) * (1 - .55 * ss(.5, 1, lt));
  bulanik(11, () => cam({ ...c, x: c.x - 250 }, () => dukkan({ ...c, x: c.x - 250 }, t, { mod: 'kahve', isik: 'gece', ates: 1 })));
  cam(c, () => {
    glow(MX, 860, 1150, '#ff7a22', .28 + .3 * guc);
    if (!buyuk) {
      duvarGolge(() => cocuk({ x: 120, y: 1500, s: 2.5, t, don: .1, yuz: 'duz', kask: 'takke' }), .42, 9); const uf = ss(0, .10, lt);
      isik({ ...ISIK.ocak, yon: [1, .16], w: 11, hale: .85 }, () => cocuk({ x: 470, y: 1560, s: 2.2, t, don: .20 + .02 * uf, yuz: 'duz', fx: 1.7, bak: [1.2, 1.1], kask: 'takke', is: 1, kirp: .3, kolSol: { ab: .5 }, kolSag: { ab: .62, uz: 104 }, on: () => {   // sisen yanaklar + ufleyen agiz
        const f = 41, my = 240; ctx.fillStyle = '#e2ab7c'; ctx.beginPath(); ctx.ellipse(f, my + 3, 34, 15, 0, 0, TAU); ctx.fill();
        for (const sg of [-1, 1]) { ctx.fillStyle = 'rgba(226,92,66,.45)'; ctx.beginPath(); ctx.ellipse(f + sg * 52, my - 14, 30, 24, 0, 0, TAU); ctx.fill(); } line([[f - 78, my + 4], [f - 58, my + 18], [f - 34, my + 14]], 3.2, rgba(OL, .4)); line([[f + 34, my + 14], [f + 56, my + 18], [f + 74, my + 2]], 3.2, rgba(OL, .4));
        ink(P_ell(f + 8, my, 14, 15), '#c9705a', { lw: 4 }); ctx.fillStyle = '#4a1510'; ctx.beginPath(); ctx.ellipse(f + 10, my, 6 + 2 * uf, 7 + 2 * uf, 0, 0, TAU); ctx.fill();
      } }));
      ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.lineCap = 'round'; for (let i = 0; i < 9; i++) { const k = (lt * 4.2 + i / 9) % 1, sp = (hash(i) - .5) * 190 * k, x = lerp(800, 1270, k), y = lerp(752, 862, k) + sp * .5; ctx.strokeStyle = rgba('#fff0d8', .55 * Math.sin(Math.PI * k)); ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + 76, y + 20 + sp * .12); ctx.stroke(); } ctx.restore();
    } else {
      const d = ss(.74, 1.08, lt), eg = lerp(.10, -.02, d);
      duvarGolge(() => portre({ kim: 'sen', x: 480, y: 760, s: 1.5, t }), .4, 10);
      isik({ ...ISIK.ocak, yon: [1, .10], w: 9, hale: .8 }, () => portre({ kim: 'sen', x: 700, y: 880, s: 1.36, t, faz: 1, don: lerp(.13, .03, d), egik: eg, kas: lerp(.35, -.15, d), bak: [lerp(.8, -.05, d), lerp(1, -.05, d)], agiz: d > .5 ? 'gulus' : 'sikik', kirp: lt < .80 ? .3 : 0, onluk: 1 }));
    }
    a3_korlar(MX, MY, 1.02, t, .4 + guc);
    a3_kiv(MX, 860, (lt - .10) / .95, t, 60);
  });
  a3_alevPerde(lerp(1720, -760, clamp((lt - .14) / .28)), lerp(1700, -420, clamp((lt - .42) / .32)), t);
  yazi('21 YAŞ', 1450, 300, pop(lt, .60, .22), { size: 92 });
  specks(23, 34, t, 'ember', { speed: -120 }); finish(t);
}
// ── c24 : Cibali, kayikhane. Mesale zifte deger, alev tekne boyunca kosar ───────────────────
function a3_mesale(x, y, a, t) { ctx.save(); ctx.translate(x, y); ctx.rotate(a); cel(P_seg([0, -40], [0, 150], 20, 15, 6), PAL.ahsap, PAL.ahsapSh, 5, 0); cel(P_seg([0, 128], [0, 184], 30, 34, 9), '#4a3426', '#2d1e15', 7, 0); ctx.restore(); const q = [x - Math.sin(a) * 168, y + Math.cos(a) * 168]; glow(q[0], q[1] - 30, 260, PAL.mum, .45); flame(q[0], q[1] + 12, 104, t, 3); return q; }
function a3_ates(x0, x1, yf, xs, k, h, t, seed) { for (let i = 0, n = Math.round((x1 - x0) / 58); i <= n; i++) { const u = i / n, x = lerp(x0, x1, u) + (hash(seed + i) - .5) * 34, uz = Math.abs(x - xs) / 780, q = clamp((k * 1.35 - uz) / .35); if (q <= 0) continue; flame(x, yf(x) + 14, h * eo(q) * (.55 + .6 * hash(seed * 3 + i)), t + hash(i) * 6, seed + i); } }
function c24(lt, dur, t) {
  const w = i => kel(i) - (t - lt), T = w(73), k = clamp((lt - T + .10) / .74), y1 = ss(.0, 1, k), c = camGlide(lt / dur, { x: 908, y: 600, s: 1.235 }, { x: 956, y: 592, s: 1.32 }), kor = ss(T - .05, T + .1, lt), deg = ss(T - .5, T - .06, lt), XS = 980, seam = x => 652 + Math.pow((x - 940) / 760, 2) * -64, ust = x => 578 - Math.pow(Math.abs(x - 960) / 760, 2.2) * 92;
  cam(c, () => {
    kayikhane(c, t, 0);
    ctx.fillStyle = rgba('#0a0d2a', .40 * (1 - .8 * y1)); ctx.fillRect(-400, -300, W + 800, H + 700);
    para(c, .85, () => { cel(P_poly([[-300, -300], [2300, -300], [2300, 262], [-300, 282]]), '#33201a', '#1b0f0c', 0, -30, { shade: () => { for (let i = 0; i < 34; i++) line([[-300 + i * 78, -300], [-300 + i * 78 + 8, 290]], 4, rgba('#0c0605', .7), false); ctx.fillStyle = rgba('#ff8a3a', .55 * y1); ctx.fillRect(-300, 246, 2600, 11); } });   // sundurma sacagi
      glow(XS, 640, 520 + 900 * y1, '#ff8a2e', .32 + .42 * y1);
      ink(P_smooth([[330, 640], [640, 662], [960, 664], [1300, 648], [1560, 604], [1556, 618], [1300, 666], [960, 684], [640, 682], [330, 656]], .4), '#1a0f0c', { lw: 2.6 });   // surulen zift
      if (k > 0) { glow(XS, 560, 1100 * y1 + 60, '#ff7a22', .34 * y1); a3_ates(300, 1660, ust, XS, k * .9, 230, t + 2, 5); a3_ates(280, 1640, seam, XS, k, 250, t, 2); }
      if (k > .5) a3_ates(500, 1600, () => 276, 1050, (k - .5) * 1.7, 120, t + 5, 11);   // sacak: parlamalardan sonra, yoksa yesile calar
      // zift kazani
      ctx.save(); ctx.translate(1236, 884); for (const q of [-46, 46]) cel(P_seg([q * .7, -40], [q * 1.3, 22], 13, 11, 4), '#3a3437', '#211d20', 3, 0); cel(P_smooth([[-86, -128], [-92, -60], [-54, -12], [54, -12], [92, -60], [86, -128]], .45), '#4b4549', '#2a262a', 30, 0); ink(P_ell(0, -128, 88, 19), '#120b0c'); for (let i = 0; i < 4; i++) { const u = (t * .9 + i * .27) % 1; ctx.strokeStyle = rgba('#8a6a5a', .8 * (1 - u)); ctx.lineWidth = 3; ctx.beginPath(); ctx.ellipse(-50 + i * 32, -128, 5 + 13 * u, 2 + 4 * u, 0, 0, TAU); ctx.stroke(); } alev(-62, 62, 26, 62, t, 7, { duman: false }); ctx.restore();
      const L = { ton: mixc('#8f86b8', '#ff9a5a', y1), a: .6, rim: '#ffab4a', yon: [1, -.15], w: 5 + 3 * y1, hale: .5 + .5 * y1, rim2: '#8fa4ff', yon2: [-1, -.5], w2: 3.4 };
      const el1 = [lerp(250, 268, deg) - 50 * kor, lerp(300, 372, deg) - 90 * kor], X1 = 690 - 46 * kor, S1 = .7, hx = X1 + el1[0] * S1, hy = 946 - 1000 * S1 + el1[1] * S1;
      golge(X1, 946, 110, .4); golge(1490, 962, 150, .4); isik(L, () => { kisi({ kim: 'esnaf3', x: X1, y: 946, s: S1, t, arka: () => cel(P_rr(-86, 540, 172, 150, 24), '#4b3a30', '#352820', 14, 0), fx: .9, egik: .06 - .1 * kor, don: .05 * deg - .07 * kor, bak: [.9, .7], saskin: kor > .5, kas: kor > .5 ? -.8 : .2, agiz: kor > .5 ? 'acik' : 'duz', kolSag: { ...kolHedef(1, el1[0], el1[1], { G: .9, ters: 1 }), el: 'yumruk' }, kolSol: kor > .3 ? { ...kolHedef(-1, -262, 214 + 16 * Math.sin(t * 9), { G: .9, ters: 1 }), el: 'avuc' } : { ab: .62, bend: -1.35, el: 'yumruk' } }); });
      a3_mesale(hx + 14, hy + 6, lerp(-.95, -.62, deg) - .5 * kor, t);
      isik({ ...L, yon: [-1, -.15], yon2: [1, -.5] }, () => { kisi({ kim: 'esnaf4', x: 1480 + 30 * kor, y: 962, s: .74, t, faz: 2, otur: 'bagdas', yon: -1, fx: .8, egik: .10 - .16 * kor, bak: [.9, .1 + .3 * (1 - kor)], saskin: kor > .6, kas: kor > .5 ? -.8 : .25, agiz: kor > .6 ? 'acik' : 'duz', kolSag: kor > .4 ? { ...kolHedef(1, 262, 214, { ters: 1 }), el: 'avuc' } : { ...kolHedef(1, 246, 372 + 26 * Math.sin(lt * 7), { ters: 1 }), el: 'yumruk', esya: () => { cel(P_seg([0, -30], [0, 96], 13, 11, 4), PAL.ahsap, PAL.ahsapSh, 4, 0); cel(P_smooth([[-15, 88], [15, 88], [22, 140], [0, 152], [-22, 140]], .4), '#2a1c18', '#120b0c', 5, 0); } }, kolSol: { ab: .5, bend: -.9, el: 'yumruk' } }); });
      if (k > .25) a3_duman(1020, 420, 700, 150, t * 2.2, '#1c0d12', .4 * k, 3);
    });

  });
  kunye('CİBALİ · AĞUSTOS 1633', pop(lt, .04, .25), { size: 25 }); specks(24, 14 + Math.round(46 * k), t, 'ember', { speed: -70 - 90 * y1 }); finish(t);
}
// ── c25 : yarimada haritasi Cibali'den baslayip yaniyor ─────────────────────────────────────
const a3_YARIM = [[-60, 236], [200, 250], [400, 236], [540, 290], [690, 342], [840, 376], [970, 428], [1050, 502], [1036, 584], [940, 646], [760, 694], [560, 744], [380, 802], [190, 862], [-60, 930]];
const a3_GALATA = [[360, -60], [420, 130], [590, 206], [760, 256], [900, 288], [1004, 298], [1066, 214], [1124, 76], [1146, -60]], a3_ASYA = [[1580, -60], [1300, -60], [1276, 120], [1232, 296], [1262, 432], [1344, 604], [1402, 770], [1580, 960]];
function a3_evcik(x, y, s, cd, kav) { const R = ['#b5432f', '#2f6f8e', '#c98a2c', '#7a3f6a'][cd % 4]; ctx.save(); ctx.translate(x, y); ctx.scale(s, s); const q = c => mixc(c, '#1c100a', kav); ink(P_poly([[-17, 0], [-17, -20], [17, -20], [17, 0]]), q('#f6e9c8'), { lw: 2.6 }); ink(P_poly([[-23, -20], [0, -40], [23, -20]]), q(R), { lw: 2.6 }); ctx.fillStyle = q('#3a2412'); ctx.fillRect(-4, -12, 8, 12); ctx.restore(); }
function a3_kubbe(x, y, s, kav, n = 2) { const q = c => mixc(c, '#1c100a', kav); ctx.save(); ctx.translate(x, y); ctx.scale(s, s); for (const m of n === 2 ? [-46, 46] : [46]) { ink(P_rr(m - 4, -92, 8, 92, 2), q('#f6e9c8'), { lw: 2.6 }); ink(P_poly([[m - 7, -92], [m, -114], [m + 7, -92]]), q('#2f6f8e'), { lw: 2.6 }); } ink(P_rr(-32, -30, 64, 30, 2), q('#f6e9c8'), { lw: 2.6 }); ink(() => { ctx.beginPath(); ctx.arc(0, -30, 30, Math.PI, 0); ctx.closePath(); }, q('#3f86a6'), { lw: 2.6 }); ctx.restore(); }
function a3_harita(t, r, cx, cy) {
  ctx.fillStyle = '#9dbdb2'; ctx.fillRect(-60, -60, 1640, 1040);
  for (let i = 0; i < 90; i++) { const x = hash(i) * 1500, y = hash(i + 40) * 900; ctx.strokeStyle = rgba('#3f7d80', .42); ctx.lineWidth = 2.4; ctx.beginPath(); ctx.arc(x - 9, y, 9, Math.PI, 0); ctx.arc(x + 9, y, 9, Math.PI, 0); ctx.stroke(); }
  for (const L of [a3_YARIM, a3_GALATA, a3_ASYA]) { ink(P_smooth(L.map(p => [p[0], p[1] + 7]), .4), '#6f9c96', { noStroke: true }); ink(P_smooth(L, .4), '#ecd6a2', { lw: 3.6, shade: () => { for (let i = 0; i < 40; i++) { ctx.fillStyle = rgba('#b98f52', .13); ctx.beginPath(); ctx.ellipse(hash(i + 3) * 1500, hash(i + 8) * 900, 60, 34, 0, 0, TAU); ctx.fill(); } } }); }
  const kv = (x, y) => clamp((r * 1.32 - Math.hypot(x - cx, y - cy)) / 90);
  for (let i = 0; i < 9; i++) { const y = 280 + i * 64, x = 206 - i * 4; ink(P_rr(x - 14, y, 28, 40, 2), mixc('#d8c19a', '#1c100a', kv(x, y)), { lw: 2.6 }); if (i < 8) line([[x, y + 40], [x - 3, y + 64]], 9, rgba(OL, .8), false); }   // kara surlari
  const E = []; for (let i = 0; i < 74; i++) { const u = hash(i * 2 + 1), v = hash(i * 5 + 3), x = lerp(262, 1000, u), y0 = 250 + Math.max(0, x - 400) * .28 + 44, y1 = 840 - (x - 260) * .30; E.push([x, lerp(y0, y1, v), .82 + .3 * hash(i + 6), i]); } for (let i = 0; i < 16; i++) E.push([470 + i * 36, 60 + hash(i) * (90 + i * 6), .8, i]); for (let i = 0; i < 12; i++) E.push([1350 + hash(i) * 150, 60 + i * 70, .82, i + 2]);
  E.sort((a, b) => a[1] - b[1]); for (const [x, y, s, i] of E) a3_evcik(x, y, s * 1.2, i, kv(x, y)); for (const [x, y, s, n] of [[720, 520, 1.15, 2], [900, 540, 1.35, 2], [500, 470, 1, 1], [1392, 420, .9, 1], [880, 236, .8, 1]]) a3_kubbe(x, y, s, kv(x, y), n);
  for (const [x, y, d] of [[1130, 400, 1], [1128, 640, -1], [190, 170, 1]]) { ctx.save(); ctx.translate(x, y + Math.sin(t * 2 + x) * 3); ctx.scale(d * 1.25, 1.25); ink(P_smooth([[-34, -4], [34, -8], [22, 12], [-22, 12]], .3), '#8a4a2c', { lw: 2.6 }); line([[0, -4], [0, -46]], 3, OL, false); ink(P_smooth([[2, -44], [30, -24], [2, -10]], .4), '#f6efe0', { lw: 2.6 }); ctx.restore(); }
}
function c25(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 972, y: 516, s: 1.145, r: -.050 }, { x: 946, y: 508, s: 1.188, r: -.042 }), e = .10 + .90 * Math.pow(clamp(lt / dur), .85), X = lerp(655, 640, e), Y = lerp(366, 530, e), r = lerp(20, 305, e), ox = 230, oy = 80;
  cam(c, () => {
    tezgah(c, t, { isik: [ox + X, oy + Y] });
    ctx.save(); ctx.translate(ox, oy); ctx.fillStyle = 'rgba(0,0,0,.45)'; ctx.fillRect(18, 26, 1500, 900);
    const kagit = P_poly([[4, 6], [380, -4], [900, 5], [1500, -3], [1494, 420], [1504, 904], [1010, 897], [520, 906], [-4, 898], [5, 440]]);
    ink(kagit, '#ecd6a2', { shade: () => a3_harita(t, r, X, Y) });
    ctx.strokeStyle = '#a8452f'; ctx.lineWidth = 6; ctx.strokeRect(26, 26, 1446, 848); ctx.lineWidth = 2.4; ctx.strokeRect(40, 40, 1418, 820);
    const kenar = (q, f = 0) => { const P = [], n = 60; for (let i = 0; i < n; i++) { const a = i / n * TAU, ku = Math.sin(i / n * Math.PI), rr = r * q * (1 + .13 * Math.sin(a * 3 + .8) * ku + .15 * noise1(i * .42 + 3) * ku + .045 * noise1(i * .95 + f) + .05 * Math.sin(a * 2 + 1)); P.push([X + Math.cos(a) * rr * 1.24, Y + Math.sin(a) * rr * .90]); } return P; };
    ctx.save(); kagit(); ctx.clip();
    ctx.filter = `blur(${16 * SC}px)`; ctx.fillStyle = rgba('#2a1206', .8); smooth(kenar(1.12), true, .8); ctx.fill(); ctx.filter = 'none';
    ctx.fillStyle = '#3a190a'; smooth(kenar(1.05), true, .7); ctx.fill(); ctx.fillStyle = '#ff7a1e'; smooth(kenar(1.015), true, .7); ctx.fill(); ctx.fillStyle = '#ffd36a'; smooth(kenar(.99), true, .7); ctx.fill(); ctx.fillStyle = '#160a08'; smooth(kenar(.955), true, .7); ctx.fill();
    smooth(kenar(.95), true, .7); ctx.clip(); for (let i = 0; i < 120; i++) { const a = hash(i) * TAU, q = Math.sqrt(hash(i + 9)) * r, x = X + Math.cos(a) * q * 1.1, y = Y + Math.sin(a) * q * .9; ctx.fillStyle = rgba(i % 4 ? '#4a2a1c' : '#ff7a2a', i % 4 ? .5 : .35 + .35 * Math.sin(t * 6 + i)); ctx.beginPath(); ctx.ellipse(x, y, 5 + 14 * hash(i + 2), 4 + 7 * hash(i + 5), a, 0, TAU); ctx.fill(); }
    ctx.restore();
    const K = kenar(.985); glow(X, Y, r * 1.9 + 120, '#ff7a22', .34); K.map((p, i) => [p, i]).sort((a, b) => a[0][1] - b[0][1]).forEach(([p, i]) => { if (p[0] > 10 && p[1] > 10 && p[1] < 890) flame(p[0], p[1] + 8, (44 + 74 * hash(i * 3)) * (.55 + .55 * e), t * 1.2 + i, i + 1); });
    ctx.restore();
  });
  const n = lt < .29 ? 0 : lt < .55 ? 1 : 2, t0 = [-.2, .29, .55][n];
  yazi(['1. GÜN', '2. GÜN', '3. GÜN'][n], 1590, 910, pop(lt, t0 - .06, .2), { size: 124, rest: -3, tilt: -4 });
  specks(25, 40, t, 'ember', { speed: -150 }); finish(t);
}
// ── c26 : kul rengi sabah. Bacalar, yanik direkler, tek kisi ────────────────────────────────
function a3_baca(x, y, s, sd, col, hi) { ctx.save(); ctx.translate(x, y); ctx.rotate((hash(sd) - .5) * .09); olcek(s, () => { const h = 290 + 170 * hash(sd + 1), b = 96 + 26 * hash(sd + 2); cel(P_poly([[-74, 6], [-70, -b], [-34, -b - 46], [-30, -h], [-12, -h - 16], [6, -h + 6], [28, -h - 10], [30, -b - 46], [62, -b], [68, 6]]), hi, col, 24, 0, { shade: () => { for (let r = 0; r < h / 24; r++) { ctx.fillStyle = rgba(OL, .26); ctx.fillRect(-90, -r * 24, 180, 3); for (let q = -3; q < 4; q++) ctx.fillRect(q * 28 + (r % 2) * 14, -r * 24 - 24, 3, 24); } ctx.fillStyle = rgba('#120b0a', .5); poly([[-60, -h - 30], [60, -h - 30], [60, -h * .8], [10, -h * .66], [-60, -h * .76]]); ctx.fill(); } }); ink(P_rr(-38, -78, 72, 80, [36, 36, 0, 0]), '#1a1210'); }); ctx.restore(); }
function a3_direk(x, y, s, sd, col, hi) { ctx.save(); ctx.translate(x, y); olcek(s, () => { for (let i = 0; i < 3; i++) { const a = -80 + i * 78, h = 150 + 190 * hash(sd + i), e = (hash(sd + i * 3) - .5) * 60; cel(P_poly([[a - 13, 8], [a - 11 + e, -h], [a + e, -h - 22], [a + 9 + e, -h + 8], [a + 14, 8]]), hi, col, 9, 0); } cel(P_seg([-104, -118 - 40 * hash(sd)], [112, -86 - 60 * hash(sd + 4)], 20, 17, 3), hi, col, 0, -5); }); ctx.restore(); }
function a3_iskelet(x, y, s, k, col, hi) {   // yanmis ev iskeleti; k 0…1 yikilir
  ctx.save(); ctx.translate(x, y); olcek(s, () => { const d = ei(k), seg = (a, b, p, r0) => { const m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], dy = Math.min(-m[1] - 16, 420 * d * (.7 + .6 * hash(p))); ctx.save(); ctx.translate(m[0] + (hash(p + 2) - .4) * 150 * d, m[1] + Math.max(0, dy) * clamp(d * 1.5)); ctx.rotate(r0 * d); cel(P_seg([a[0] - m[0], a[1] - m[1]], [b[0] - m[0], b[1] - m[1]], 24, 20, 3), hi, col, 8, 0); ctx.restore(); };
    seg([-150, 0], [-146, -300], 1, -1.2); seg([150, 0], [152, -300], 2, 1.25); seg([0, 0], [4, -290], 3, .7); seg([-172, -296], [176, -300], 4, .3); seg([-168, -300], [2, -424], 5, -.9); seg([176, -300], [2, -424], 6, 1); seg([-150, -150], [150, -166], 7, -.25); });
  ctx.restore();
}
function a3_arkadan(x, y, s, t, bas) {   // sen, arkadan (tepe 0, taban 1000)
  ctx.save(); ctx.translate(x, y); olcek(s, () => { ctx.translate(0, -1000);
    for (const q of [-1, 1]) { cel(P_seg([q * 50, 640], [q * 54, 850], 80, 68, 16), '#4b3a30', '#352820', 14, 0); cel(P_smooth([[q * 54 - 42, 806], [q * 54 + 42, 806], [q * 54 + 44, 960], [q * 54 + 50, 1000], [q * 54 - 50, 1000], [q * 54 - 44, 960]], .3), PAL.deri, PAL.deriSh, 13, 0); }
    cel(P_smooth([[-92, 440], [92, 440], [116, 560], [124, 656], [40, 668], [-40, 664], [-124, 656], [-116, 560]], .3), '#efe4cb', '#c7b795', 34, 0);
    const kb = eio(bas), kolA = (q, E, B, n) => { cel(P_limb([q * 108, 268], E, 42, 34), '#efe4cb', '#c7b795', 16, 0); cel(P_limb(E, B, 33, 30), '#efe4cb', '#c7b795', 14, 0); const d = Math.hypot(B[0] - E[0], B[1] - E[1]), h = [B[0] + (B[0] - E[0]) / d * 34, B[1] + (B[1] - E[1]) / d * 34]; if (n) n(h); cel(P_ell(h[0], h[1], 27, 29), '#dba377', '#b3784f', 9, 0); };
    kolA(1, [196, 408], [214, 560], h => { ctx.save(); ctx.translate(h[0], h[1]); ctx.rotate(.10 + .05 * Math.sin(t * 2)); cezve(6, 100, .66, { yon: -1, don: 1.05, t }); ctx.restore(); }); const elB = [lerp(-178, -128, kb), lerp(556, 118, kb)], dr = [lerp(-190, -262, kb), lerp(404, 268, kb)]; const sol = () => kolA(-1, dr, elB); if (kb < .3) sol();
    cel(P_smooth([[-44, 204], [44, 204], [104, 224], [126, 280], [112, 420], [108, 560], [-108, 560], [-112, 420], [-126, 280], [-104, 224]], .3), '#23807c', '#155552', 34, 0, { shade: () => { line([[0, 220], [3, 400], [0, 560]], 3.4, rgba(OL, .4)); ctx.strokeStyle = '#d9a13c'; ctx.lineWidth = 9; ctx.strokeRect(-150, 545, 300, 40); } });
    cel(P_rr(-108, 448, 216, 44, 9), '#b5402f', '#7f2619', 0, 8);
    ctx.save(); ctx.translate(0, 210); ctx.rotate(bas * .06); ctx.translate(0, -210 + bas * 16); cel(P_rr(-30, 160, 60, 60, 16), '#dba377', '#b3784f', 14, 0); for (const q of [-1, 1]) cel(P_ell(q * 74, 112, 12, 20), '#dba377', '#b3784f', 4, 0); cel(P_smooth([[-72, 60], [72, 60], [76, 128], [58, 168], [0, 178], [-58, 168], [-76, 128]], .45), '#1f1511', '#0e0907', 14, 0);
    cel(P_smooth([[-82, 104], [-82, 30], [-44, -18], [0, -28], [44, -18], [82, 30], [82, 104], [0, 118]], .45), '#7a3a2a', '#53241a', 24, 0, { shade: () => { for (const x of [-40, 0, 40]) line([[x * 1.2, 90], [x * .6, -26]], 3, rgba(OL, .35)); } }); cel(P_ell(0, 84, 92, 23, .05), '#f1e9d8', '#c9bda3', 16, -5); cel(P_ell(0, 106, 90, 20, -.05), '#f1e9d8', '#c9bda3', 16, -5); line([[-86, 92], [0, 100], [86, 88]], 2.6, rgba(OL, .35)); cel(P_smooth([[50, 96], [80, 92], [104, 150], [98, 208], [80, 196], [74, 150]], .4), '#f1e9d8', '#c9bda3', 8, 0); ctx.restore(); if (kb >= .3) sol();
  }); ctx.restore();
}
// yazi kul olup dokulur: k 0…1
function a3_kulYazi(s, x, y, size, k, giris) {
  const L = layer('a3yazi'), g = L.getContext('2d'); g.setTransform(ctx.getTransform()); withCtx(g, () => { yazi(s, x, y, giris, { size, rest: -2, fill: mixc('#ffffff', '#b9b2aa', ss(0, .5, k)) }); if (k > 0) { g.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 420; i++) { const u = hash(i * 1.7), v = hash(i * 2.9 + 5), q = clamp(k * 1.9 - v * .9 - u * .35); if (q <= 0) continue; const R = q * size * .13, X = x + (u - .5) * size * 5.4, Yy = y + size * (.62 - v * 1.3); g.beginPath(); for (let j = 0; j < 5; j++) { const an = j / 5 * TAU + i, rr = R * (.6 + .7 * hash(i * 5 + j)); g.lineTo(X + Math.cos(an) * rr, Yy + Math.sin(an) * rr * .8); } g.closePath(); g.fill(); } } });
  ctx.save(); baseT(); ctx.drawImage(L, 0, 0, W, H); ctx.restore();
  if (k > 0) for (let i = 0; i < 90; i++) { const u = hash(i * 1.7), v = hash(i * 2.9 + 5), q = k * 1.9 - v * .9 - u * .35; if (q <= 0 || q > 1.5) continue; const px = x + (u - .5) * size * 5.2 + q * 110 + Math.sin(q * 6 + i) * 20, py = y + size * (.6 - v * 1.2) - q * 60 + q * q * 160; ctx.fillStyle = rgba('#e9e4dc', .9 * (1 - q / 1.5)); ctx.save(); ctx.translate(px, py); ctx.rotate(q * 5 + i); ctx.fillRect(-6, -3, 12 * hash(i + 3) + 4, 7); ctx.restore(); }
}
function c26(lt, dur, t) {
  const w = i => kel(i) - (t - lt), Y = w(80), c = camGlide(lt / dur, { x: 936, y: 558, s: 1.035 }, { x: 968, y: 564, s: 1.088 }), yk = clamp((lt - Y + .08) / .45);
  cam(c, () => {
    para(c, .3, () => { gok(c, t, 'kul', { ufuk: 660 }); glow(1310, 300, 420, '#fff0d0', .42); ctx.fillStyle = rgba('#fff6e4', .85); ctx.beginPath(); ctx.arc(1310, 300, 54, 0, TAU); ctx.fill(); });
    para(c, .42, () => { ctx.fillStyle = '#9b948d'; smooth([[-400, 760], [-400, 610], [100, 560], [560, 540], [1000, 566], [1500, 540], [2300, 590], [2300, 760]], true, .5); ctx.fill(); cami(470, 566, .82, '#948d87', 4); cami(1600, 566, .5, '#948d87', 2); });
    a3_duman(420, 640, 640, 90, t, '#6f6a69', .22, 1); a3_duman(1480, 660, 720, 110, t + 3, '#5f5a5a', .24, 2);
    para(c, .55, () => { ctx.fillStyle = '#8b837d'; ctx.fillRect(-400, 640, 2800, 300); for (let i = 0; i < 26; i++) { const x = -260 + i * 96 + hash(i) * 50; (hash(i + 2) > .5 ? a3_baca : a3_direk)(x, 668 + hash(i + 5) * 14, .34 + .1 * hash(i + 7), i + 11, '#6f6763', '#857c76'); } ctx.fillStyle = vgrad(380, 720, [[0, rgba('#b9b0a6', 0)], [1, rgba('#b9b0a6', .5)]]); ctx.fillRect(-400, 380, 2800, 340); });
    para(c, .72, () => { ctx.fillStyle = '#7a726c'; smooth([[-400, 1000], [-400, 716], [200, 704], [800, 724], [1400, 706], [2300, 720], [2300, 1000]], true, .5); ctx.fill(); for (let i = 0; i < 13; i++) { const x = -260 + i * 200 + hash(i + 30) * 80; if (Math.abs(x - 960) < 170) continue; (hash(i + 22) > .42 ? a3_baca : a3_direk)(x, 742 + hash(i + 25) * 24, .74 + .16 * hash(i + 27), i + 41, '#453d3a', '#655b55'); } ctx.fillStyle = vgrad(460, 780, [[0, rgba('#b9b0a6', 0)], [1, rgba('#b9b0a6', .26)]]); ctx.fillRect(-400, 460, 2800, 320); });
    a3_duman(760, 760, 560, 60, t + 1, '#57514f', .26, 4);
    para(c, .9, () => { ctx.fillStyle = vgrad(760, 1200, [[0, '#8f8780'], [1, '#5b5450']]); smooth([[-400, 1400], [-400, 800], [300, 812], [960, 792], [1600, 814], [2300, 796], [2300, 1400]], true, .5); ctx.fill(); for (let i = 0; i < 9; i++) { const u = i / 8, q = lerp(1.2, .55, u); ctx.fillStyle = rgba('#4f4844', .55); ctx.beginPath(); ctx.ellipse(1010 - 70 * Math.sin(u * 2.4) + (i % 2 ? 24 : -24) * q, lerp(1130, 926, u), 17 * q, 10 * q, 0, 0, TAU); ctx.fill(); }   // kulde ayak izi
      for (let i = 0; i < 60; i++) { const x = -200 + hash(i) * 2300, y = 830 + hash(i + 6) * 300; if (Math.abs(x - 980) < 150) continue; ctx.fillStyle = rgba(i % 5 ? '#3a3230' : '#a9563a', .75); ctx.save(); ctx.translate(x, y); ctx.rotate(hash(i + 3) * 3); ctx.fillRect(-18 * hash(i + 1) - 8, -5, 36 * hash(i + 1) + 16, 9); ctx.restore(); } });
    a3_iskelet(1420, 856, 1.02, yk, '#2c2422', '#4b403b'); if (yk > 0) { a3_toz(1420, 850, 330, clamp((lt - Y - .10) / .7), '#d6cdc2', 11, .8); }
    golge(960, 916, 90, .35); isik({ ton: '#b8b4b8', a: .5, rim: '#fff3da', yon: [.8, -.6], w: 4.5, hale: .25 }, () => a3_arkadan(960, 926, .45, t, ss(Y - .1, Y + .35, lt)));
    para(c, 1.35, () => { for (const [x, y, a, l] of [[40, 1180, -.35, 900], [210, 1230, -.12, 620], [1790, 1190, .30, 560], [1960, 1200, .20, 900]]) { ctx.save(); ctx.translate(x, y); ctx.rotate(a); cel(P_poly([[-46, 0], [-40, -l], [-14, -l - 46], [10, -l + 10], [34, -l - 20], [46, 0]]), '#3a2f2b', '#1a1312', 26, 0, { shade: () => { for (let i = 0; i < 16; i++) { ctx.fillStyle = rgba('#0c0807', .5); ctx.fillRect(-50 + hash(i) * 60, -l * hash(i + 4), 40, 7); } for (let i = 0; i < 6; i++) glow(-20 + hash(i) * 50, -l * hash(i + 14), 26, '#ff7a2a', .5 + .3 * Math.sin(t * 5 + i)); } }); ctx.restore(); } });
  });
  a3_kulYazi('20.000 EV', 620, 222, 138, clamp((lt - Y) / .9), pop(lt, .06, .26)); const kk = pop(lt, .22, .25); if (kk > 0) { ctx.globalAlpha = clamp(kk * 2); txt('(kaynak: Hammer)', 640, 328, { font: '800 44px Round', fill: '#ffffff', stroke: OL, sw: 7 }); ctx.globalAlpha = 1; }
  specks(26, 60, t, 'ash'); finish(t, { vig: .5 });
}
// ── c27 : mahkeme. Karanliktan parmaklar, sert isik, sanik fincan ───────────────────────────
function c27(lt, dur, t) {
  const w = i => kel(i) - (t - lt), S = w(83), sp = clamp((lt - S + .03) / .07), c = camGlide(lt / dur, { x: 960, y: 572, s: 1.04 }, { x: 960, y: 586, s: 1.118 }), tit = sp * (Math.sin(t * 46) * 2.2);
  cam(c, () => {
    ctx.fillStyle = vgrad(-100, 1200, [[0, '#120a12'], [.6, '#24130f'], [1, '#0c0608']]); ctx.fillRect(-400, -300, W + 800, H + 700); tahtaDuvar(-300, 2220, -200, 760, '#2a1713', '#0e0607', 6, 150); glow(960, 620, 900, '#8a4420', .30 - .1 * sp);
    ctx.save(); ctx.globalAlpha = .9; for (let i = 0; i < 11; i++) { const x = 60 + i * 180; if (Math.abs(x - 960) < 130) continue; a3_ense(x, 700 + (i % 2) * 40 + Math.sin(t * 1.6 + i) * 4, .5, ['sarik', 'takke', 'sarik', 'bork'][i % 4], ['#150b0d', '#1b0f0f', '#22140f']); } ctx.restore();
    // isik konisi
    if (sp > 0) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; const g = ctx.createLinearGradient(0, -120, 0, 860); g.addColorStop(0, rgba('#fff0c4', .55 * sp)); g.addColorStop(1, rgba('#ffe2a0', .16 * sp)); ctx.fillStyle = g; poly([[905, -160], [1015, -160], [1290, 850], [630, 850]]); ctx.fill(); ctx.restore(); glow(960, 640, 520, '#ffe2a0', .45 * sp); }
    // sanik kursusu
    const D = () => { cel(P_poly([[640, 790], [1280, 790], [1330, 1300], [590, 1300]]), '#6b4024', '#41230f', 90, 0, { shade: () => { for (let i = 0; i < 6; i++) { const x = 690 + i * 108; cel(P_rr(x - 34, 838, 68, 330, [34, 34, 6, 6]), '#54301a', '#33190c', 12, 0, { lw: 3.4 }); } } }); cel(P_rr(604, 742, 712, 58, 10), '#8f5a34', '#5a341c', 0, -16); };
    isik({ ton: '#a86a4a', a: .75 - .55 * sp, kara: .80 * (1 - sp), rim: '#ffe6ac', yon: [0, -1], w: 5 * sp + .01, hale: .3 * sp }, () => { D(); ctx.save(); ctx.translate(960 + tit, 742); golge(0, 0, 92, .5); cel(P_ell(0, -4, 118, 17), PAL.bakir, PAL.bakirSh, 14, -4); ctx.rotate(tit * .006); fincan(0, -88, 1.0, { dolu: 1 }); ctx.restore(); });
    if (sp > 0) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = rgba('#fff0c4', .16 * sp); ctx.beginPath(); ctx.ellipse(960, 762, 330, 40, 0, 0, TAU); ctx.fill(); ctx.restore(); }
    buhar(960 + tit * 1.5, 560, 230, t * (1 + sp * 1.5), .05 + .6 * sp, { w: 40 });
    // parmaklar: [aci (geldigi yon), uzaklik, giris ani, kim, yen, boy, yon]
    const E = [[Math.PI + .10, 330, -.35, 'baba', YEN.yeniceri, 1.1, 1], [-.16, 345, -.30, 'sen', ['#5a4a86', '#3c3060'], 1.08, -1], [Math.PI - .55, 390, -.02, 'murad', ['#3f6d52', '#284a37'], 1.18, 1], [.58, 400, .12, 'baba', ['#8d4a2c', '#5f2e18'], 1.16, -1], [Math.PI + .60, 486, .30, 'sen', ['#b5872f', '#7f5c1b'], 1.02, 1], [-.62, 500, .44, 'murad', YEN.yeniceri, 1.02, -1], [Math.PI - 1.12, 470, .60, 'sen', ['#5a4a86', '#3c3060'], 1.22, 1], [1.12, 470, .72, 'baba', ['#3f6d52', '#284a37'], 1.22, -1]];
    isik({ ton: mixc('#b0705a', '#ffd9a0', sp), a: .72 - .2 * sp, kara: .34 * (1 - sp), rim: '#ffdf9a', yon: [0, -1], w: 4 + 4 * sp, hale: .15 + .4 * sp }, () => { E.forEach(([a, d, t0, kim, yen, s, yn], i) => { const k = eback(clamp((lt - t0) / .36)); if (lt < t0) return; const R = lerp(1350, d, k) + 14 * Math.sin(t * 2.3 + i * 1.9) - 26 * Math.sin(Math.PI * clamp((lt - S) / .3)), x = 960 + Math.cos(a) * (R + 175 * s), y = 660 + Math.sin(a) * (R * .86 + 175 * s); el({ x, y, s, yon: yn, don: yn * (a - Math.PI / 2) + .03 * Math.sin(t * 3 + i), poz: 'isaret', kim, yen, kol: 1100 }); }); });
  });
  ctx.fillStyle = vgrad(0, 64, [[0, 'rgba(12,6,8,.96)'], [.2, 'rgba(12,6,8,.8)'], [1, 'rgba(12,6,8,0)']]); ctx.fillRect(0, 0, W, 64);
  yazi('SANIK: KAHVE', 960, 176, pop(lt, S + .10, .26), { size: 104, rest: -2 }); specks(27, 26, t, 'dust', { col: '#ffe6b0' }); finish(t, { vig: .62 });
}
// ── c28 : asil suc. Kafa kafaya fisilti, resimli balonlar ───────────────────────────────────
function a3_bulut(x, y, rx, ry, n, seed, t) { const C = []; for (let i = 0; i < n; i++) { const a = i / n * TAU + seed, r = Math.min(rx, ry) * (.40 + .12 * hash(seed + i)) * (1 + .025 * Math.sin(t * 2 + i * 1.6)); C.push([x + Math.cos(a) * (rx - r * .72), y + Math.sin(a) * (ry - r * .72), r]); } for (const [col, e] of [[OL, 6], ['#fffdf4', 0]]) { ctx.fillStyle = col; for (const [a, b, r] of C) { ctx.beginPath(); ctx.arc(a, b, r + e, 0, TAU); ctx.fill(); } ctx.beginPath(); ctx.ellipse(x, y, rx * .78 + e, ry * .78 + e, 0, 0, TAU); ctx.fill(); } ctx.save(); ctx.beginPath(); for (const [a, b, r] of C) { ctx.moveTo(a + r, b); ctx.arc(a, b, r, 0, TAU); } ctx.clip(); ctx.restore(); }
function a3_dusBalon(x, y, rx, ry, tx, ty, k, seed, t, fn) { if (k <= 0) return; const q = lerp(.3, 1, eback(k)); ctx.save(); ctx.globalAlpha = clamp(k * 4); ctx.translate(tx, ty); ctx.scale(q, q); ctx.translate(-tx, -ty); for (const [u, r] of [[.02, 10], [.17, 16]]) ink(P_ell(lerp(tx, x, u), lerp(ty, y, u), r, r * .85), '#fffdf4', { lw: 6 }); a3_bulut(x, y, rx, ry, 9, seed, t); ctx.translate(x, y); fn(); ctx.restore(); }
function a3_kavuk(s, t) { olcek(s, () => { ctx.translate(0, 0); const sal = Math.sin(t * 2.4) * 6; cel(P_smooth([[-96, 70], [-128, -20], [-112, -120], [-50, -178], [30, -184], [98, -130], [126, -30], [100, 70], [0, 86]], .46), '#f7f1e4', '#cdc1a9', 46, 0, { shade: () => { for (const x of [-78, -40, 0, 42, 80]) line([[x, 70], [x * 1.2, -60], [x * .5, -178]], 3, rgba(OL, .24)); ctx.fillStyle = '#d9a13c'; poly([[-140, 10], [128, -200], [164, -172], [-104, 52]]); ctx.fill(); } }); cel(P_smooth([[-104, 50], [0, 30], [108, 50], [106, 88], [0, 72], [-102, 90]], .3), '#f1e9d8', '#c7baa0', 20, 0); cel(P_smooth([[54, -10], [46, -110], [70 + sal, -220], [112 + sal * 1.5, -258], [116 + sal, -196], [90 + sal * .5, -106], [74, -10]], .45), '#1b1a22', '#0b0a10', 9, 0); ink(P_smooth([[64, -40], [92, -6], [64, 34], [38, -6]], .35), '#e4b14a', { lw: 4 }); ink(P_ell(64, -4, 13, 17), PAL.zumrut, { lw: 3.4 }); }); }
function c28(lt, dur, t) {
  const w = i => kel(i) - (t - lt), G = w(87), gul = ss(G - .02, G + .1, lt), don = ss(G + .47, G + .55, lt), c = camGlide(lt / dur, { x: 960, y: 560, s: 1.025 }, { x: 960, y: 590, s: 1.11 }), sal = gul * (1 - don), h = f => Math.sin(t * 17 + f) * sal, fis = f => (Math.sin(t * 11 + f) * .5 + .5) * (1 - gul), kap = v => gul * (1 - don) * v;
  bulanik(10, () => cam({ ...c, x: c.x + 160 }, () => dukkan({ ...c, x: c.x + 160 }, t, { mod: 'kahve', isik: 'gece' })));
  cam(c, () => {
    glow(960, 900, 900, PAL.mum, .42);
    isik({ ...ISIK.mum, yon: [0, .5], w: 5, hale: .4 }, () => portre({ kim: 'esnaf2', x: 950, y: 838 - 12 * don, s: .96 + .05 * don, t, faz: 2, egik: .02 + .03 * h(0) - .03 * don, fx: lerp(.2, -1.2, don), bak: don > .5 ? [-.30, .05] : [Math.sin(t * 2) > 0 ? .7 : -.7, .5], saskin: don > .5, kas: don > .5 ? -.9 : -.2, agiz: don > .5 ? 'sikik' : gul > .3 ? 'acik' : 'gulus', ac: don > .5 ? 0 : gul > .3 ? .7 + .3 * h(1) : 0, kirp: don > .3 ? 0 : kap(.55), on: () => { if (don > .3) a3_basta(t, 2, .02 - .03 * don, () => a3_gozler(lerp(.2, -1.2, don) * 15, -.10, .05, don, '#3a2818')); } }));
    isik({ ...ISIK.mum, yon: [1, .12] }, () => portre({ kim: 'esnaf1', x: 470, y: 968, s: 1.2, t, faz: 0, don: .15 + .015 * h(2) + .02 * fis(1), egik: .04 + .03 * h(2), bak: don > .7 ? [.95, -.15] : [.8, .1], saskin: don > .8, kas: -.2, agiz: gul > .3 && don < .6 ? 'acik' : 'duz', ac: don > .6 ? .16 : gul > .3 ? .75 + .2 * h(3) : .42 * fis(0), kirp: kap(.55) }));
    isik({ ...ISIK.mum, yon: [-1, .12] }, () => portre({ kim: 'esnaf3', x: 1450, y: 972, s: 1.18, yon: -1, t, faz: 4, don: -.15 - .015 * h(4), egik: .04 + .03 * h(4), bak: don > .7 ? [.95, -.15] : [.8, .1], saskin: don > .8, kas: -.3, agiz: gul > .3 && don < .6 ? 'acik' : don > .6 ? 'sikik' : 'gulus', ac: gul > .3 && don < .6 ? .65 + .2 * h(5) : 0, kirp: kap(.55) }));
    // alcak masa, mum, fincanlar
    cel(P_poly([[420, 1030], [1500, 1030], [1640, 1300], [280, 1300]]), '#7a4a2b', '#4a2a17', 0, -26); cel(P_rr(380, 1010, 1160, 40, 14), '#9c6238', '#6a3e20', 0, -12); mum(960, 1020, 1.1, t); for (const [x, q] of [[690, .72], [1240, .72]]) { golge(x, 1020, 70, .4); fincan(x, 964 - Math.abs(h(x)) * 5, q, { dolu: .9 }); buhar(x, 910, 130, t + x, .35 * (1 - don)); }
  });
  const kc = cik(lt, G + .49, .10);
  a3_dusBalon(330, 196, 214, 158, 470, 392, pop(lt, .14, .26) * kc, 2, t, () => { ctx.translate(-6, 44); a3_kavuk(.74, t); });
  a3_dusBalon(1590, 200, 226, 166, 1440, 400, pop(lt, w(86) - .12, .26) * kc, 7, t, () => { const k = ss(w(86) + .12, G + .2, lt); ctx.translate(-26, 124); ctx.translate(74, 0); ctx.rotate(.05 + .55 * eback(k)); ctx.translate(-74, 0); tahtOsm(0, 0, .235); });
  const k3 = pop(lt, .58, .2) * kc; if (k3 > 0) a3_dusBalon(960, 150, 128, 84, 960, 300, k3, 4, t, () => { for (const i of [-1, 0, 1]) { ctx.fillStyle = OL; ctx.beginPath(); ctx.arc(i * 40, 4 - 8 * Math.max(0, Math.sin(t * 7 - i)), 11, 0, TAU); ctx.fill(); } });
  specks(28, 26, t, 'ember'); finish(t);
}
// ── c29 : ferman acilir, muhur iner ─────────────────────────────────────────────────────────
function a3_muhur(x, y, s, k) { if (k <= 0) return; const q = lerp(1.7, 1, eo(clamp(k * 2.2))); ctx.save(); ctx.globalAlpha = clamp(k * 6); ctx.translate(x, y); ctx.rotate(-.12); olcek(s * q, () => { for (const [a, l] of [[.35, 150], [-.3, 142]]) { ctx.save(); ctx.rotate(a); cel(P_poly([[-24, 30], [24, 30], [26, l], [0, l - 22], [-26, l]]), '#a3221d', '#6f1310', 10, 0); ctx.restore(); } const P = []; for (let i = 0; i < 22; i++) { const a = i / 22 * TAU, r = 84 + 9 * noise1(i * 1.3 + 4); P.push([Math.cos(a) * r, Math.sin(a) * r]); } cel(P_smooth(P, .8), '#cf2f25', '#8f1a15', 9, -9); cel(P_ell(0, 0, 60, 60), '#b3241c', '#7d1512', -7, 7, { lw: 3.4 }); ctx.save(); ctx.translate(0, 8); ctx.strokeStyle = '#e8695c'; ctx.lineWidth = 5; for (let i = 0; i < 8; i++) { ctx.save(); ctx.rotate(i / 8 * TAU); ctx.beginPath(); ctx.ellipse(0, -28, 9, 15, 0, 0, TAU); ctx.stroke(); ctx.restore(); } ctx.beginPath(); ctx.arc(0, 0, 9, 0, TAU); ctx.stroke(); ctx.restore(); ctx.fillStyle = 'rgba(255,220,200,.5)'; ctx.beginPath(); ctx.ellipse(40, -56, 20, 8, .7, 0, TAU); ctx.fill(); }); ctx.restore(); }
function c29(lt, dur, t) {
  const w = i => kel(i) - (t - lt), M = w(89), c = camGlide(lt / dur, { x: 960, y: 560, s: 1.04 }, { x: 964, y: 572, s: 1.078 }), ac = lerp(.34, 1, eio(clamp(lt / (M - .04)))), PW = 640, L = 560 * ac, py = 466, sal = Math.sin(t * 2.2) * 4;
  bulanik(9, () => cam(c, () => { sokak(c, t, 'gunbatimi', { kacis: [960, 470], fener: false }); }));
  cam(c, () => {
    glow(960, 560, 900, '#ffcf8a', .34); a3_duman(1500, 420, 640, 80, t, '#2c1a2c', .22, 5);
    const I = { ton: '#d99a8a', a: .6, rim: '#ffd9a0', yon: [1, -.35], w: 7, hale: .5, rim2: '#c98aff', yon2: [-1, -.3], w2: 3 };
    isik(I, () => { portre({ kim: 'yeniceri', x: 952, y: 442, s: .605, t, kas: .85, bak: [Math.sin(t * 1.4) * .5, .25], agiz: 'acik', ac: .35 + .4 * Math.abs(Math.sin(t * 13)), egik: -.02 });
      cel(P_seg([960 - PW / 2 - 104, py - 6], [960 + PW / 2 + 104, py - 6], 24, 24, 10), PAL.ahsap, PAL.ahsapSh, 0, -6); for (const q of [-1, 1]) ink(P_ell(960 + q * (PW / 2 + 108), py - 6, 17, 17), PAL.altin);
      el({ x: 960 - PW / 2 - 52, y: py + 2, s: .62, don: -1.18, poz: 'yumruk', kim: 'baba', yen: YEN.yeniceri, kol: 330 }); el({ x: 960 + PW / 2 + 52, y: py + 2, s: .62, yon: -1, don: -1.18, poz: 'yumruk', kim: 'baba', yen: YEN.yeniceri, kol: 330 }); });
    // kagit
    ctx.save(); ctx.translate(960, py); ctx.rotate(sal * .0016);
    ctx.fillStyle = 'rgba(20,8,16,.42)'; ctx.fillRect(-PW / 2 + 16, 10, PW, L + 20);
    const kg = P_smooth([[-PW / 2, -8], [0, -4], [PW / 2, -8], [PW / 2 - 5, L * .5], [PW / 2 + sal * .5, L], [0, L + 6], [-PW / 2 + sal * .5, L], [-PW / 2 + 5, L * .5]], .3);
    ink(kg, '#f7e8c2', { shade: () => { ctx.fillStyle = vgrad(0, L, [[0, rgba('#a9743a', .5)], [.09, rgba('#c99a5a', .1)], [.9, rgba('#c99a5a', 0)], [1, rgba('#8a5526', .5)]]); ctx.fillRect(-400, -20, 800, L + 40); for (let i = 0; i < 12; i++) { ctx.fillStyle = rgba('#b98f52', .12); ctx.beginPath(); ctx.ellipse((hash(i) - .5) * PW, hash(i + 4) * 560, 70, 40, i, 0, TAU); ctx.fill(); }
      ctx.strokeStyle = '#c0902f'; ctx.lineWidth = 7; ctx.strokeRect(-PW / 2 + 26, 14, PW - 52, 620); ctx.strokeStyle = '#2f6fae'; ctx.lineWidth = 2.6; ctx.strokeRect(-PW / 2 + 38, 26, PW - 76, 620);
      tura(-14, 214, 1.06, '#8f1a1a', 1); for (let i = 0; i < 5; i++) satir(-PW / 2 + 74, PW / 2 - 74 - (i % 2) * 40, 362 + i * 40, i + 5, '#3a2412', 6); } });
    cel(P_rr(-PW / 2 - 16, L - 16, PW + 32, 46, 22), '#ecd6a4', '#b48e55', 0, -14); for (const q of [-1, 1]) { ink(P_ell(q * (PW / 2 + 16), L + 7, 9, 22), '#c9a266'); line([[q * (PW / 2 + 16), L - 6], [q * (PW / 2 + 13), L + 8], [q * (PW / 2 + 18), L + 14]], 2.6, OL); }
    a3_muhur(176, 432, 1.14, clamp((lt - M + .05) / .3)); ctx.restore();
    
    // on sirada kalabalik
    isik({ ton: '#5a3a5a', a: .5, rim: '#ffcf8a', yon: [0, -1], w: 6, hale: .35 }, () => { const col = ['#2b1a2b', '#33202c', '#3f2a38']; for (const [x, y, s, tp] of [[90, 930, .92, 'sarik'], [420, 1000, .98, 'takke'], [1500, 990, 1.0, 'sarik'], [1830, 930, .95, 'bork']]) a3_ense(x + Math.sin(t * 1.7 + x) * 5, y + Math.sin(t * 2.3 + x * 2) * 4 - 16 * ss(M, M + .12, lt) * (1 - ss(M + .15, M + .4, lt)) * hash(x), s, tp, col); });
  });
  kunye('2 EYLÜL 1633', pop(lt, .03, .2), { size: 25 }); specks(29, 24, t, 'ember', { speed: -40 }); finish(t);
}
// ── c30 : dukkan listesi, tek tek cizilir, damga ────────────────────────────────────────────
function a3_dukkancik(x, y, s, i) { ctx.save(); ctx.translate(x, y); olcek(s, () => { ink(P_poly([[-50, 40], [-50, -14], [50, -14], [50, 40]]), '#dcb67c', { lw: 3.6 }); const R = ['#b5432f', '#2f6f8e', '#4f7a4a', '#c08a2f'][i % 4]; ink(P_poly([[-64, -12], [-46, -46], [46, -46], [64, -12]]), R, { lw: 3.6, shade: () => { ctx.fillStyle = 'rgba(255,250,235,.75)'; for (let q = -2; q <= 2; q += 2) poly([[q * 22 - 11, -8], [q * 18 - 9, -50], [q * 18 + 9, -50], [q * 22 + 11, -8]]), ctx.fill(); } }); ink(P_rr(-14, 2, 28, 38, 3), '#5e3a22', { lw: 3 }); }); ctx.restore(); }
function c30(lt, dur, t) {
  const w = i => kel(i) - (t - lt), D = w(91), c = camGlide(lt / dur, { x: 944, y: 530, s: 1.085, r: -.092 }, { x: 970, y: 548, s: 1.133, r: -.082 }), N = 5, tk = i => -.06 + i * .104, dk = clamp((lt - D + .04) / .3), RX = [560, 1330], yy = i => 178 + i * 158;
  cam(c, () => {
    tezgah(c, t, { isik: [1650, 160] });
    ctx.save(); ctx.translate(1720, 210); golge(0, 40, 110, .4); fincan(0, -10, 1.05, { dolu: .7 }); ctx.restore(); buhar(1720, 100, 170, t, .4); mum(180, 330, 1.7, t); ctx.save(); ctx.translate(205, 860); cel(P_ell(0, 0, 84, 78), '#3a3c56', '#22243a', 14, -12); cel(P_ell(0, -14, 56, 40), '#1b1016', '#0a0608', 0, 6); ctx.restore();
    belge(950, 560, 1180, 1240, .0, (wd, h) => { ctx.strokeStyle = '#c0902f'; ctx.lineWidth = 6; ctx.strokeRect(34, 34, wd - 68, h - 68); }, { seed: 3, col: '#f4e4bd' });
    for (let i = 0; i < N; i++) { const y = yy(i) - 60, od = ss(tk(i) + .02, tk(i) + .14, lt); ctx.save(); ctx.globalAlpha = 1 - .42 * od; a3_dukkancik(480, y + 10, 1.02, i); fincan(646, y + 2, .5, { dolu: .8 }); satir(760, 1420 - 90 * hash(i), y + 10, i + 3, '#3a2412', 8); if (i < N - 1) line([[410, y + 76], [1480, y + 78]], 2.4, rgba('#8a5f2c', .45), false); ctx.restore(); }
    const cz = i => { const y = yy(i) - 60; return Array.from({ length: 15 }, (_, j) => { const u = j / 14; return [lerp(410, 1490, u), y + 20 - 26 * u + Math.sin(u * 7 + i * 2) * 9]; }); };
    let uc = null; for (let i = 0; i < N; i++) { const k = clamp((lt - tk(i)) / .095); if (k <= 0) continue; const P = cz(i), m = Math.max(2, Math.ceil(P.length * k)); taper(P.slice(0, m), 25, '#c4231c', [.05, .22]); if (k < 1 || i === N - 1) uc = P[Math.min(P.length - 1, Math.floor((P.length - 1) * k))]; else if (!uc || i < N - 1) uc = P[P.length - 1]; }
    if (uc) { const cek = eio(clamp((lt - tk(N)) / .3)); isik({ ...ISIK.mum, yon: [.6, -1], w: 5, hale: .25 }, () => { const x = uc[0] + 104 + 760 * cek, y = uc[1] + 118 + 360 * cek; cel(P_seg([uc[0] + 760 * cek + 3, uc[1] + 360 * cek - 2], [x + 118, y - 190], 9, 24, 5), '#e0b25e', '#a5782f', 0, -6); cel(P_poly([[uc[0] + 760 * cek - 2, uc[1] + 360 * cek + 4], [uc[0] + 760 * cek + 14, uc[1] + 360 * cek - 38], [uc[0] + 760 * cek + 32, uc[1] + 360 * cek - 24]]), '#c4231c', '#7d1512', 3, 0, { lw: 3 }); el({ x, y, s: .82, don: -.72, poz: 'yumruk', kim: 'baba', yen: ['#3f6d52', '#284a37'], kol: 1100 }); }); }
    if (dk > 0) { stamp('KAPATILDI', 950, 500, dk, { size: 176, ang: -7, col: '#b01712', alpha: .96 }); }
  });
  yazi('yalnız Eyüp çevresinde 120 dükkân', 960, 992, pop(lt, D - .13, .24), { size: 58, rest: -1, tilt: -2 }); specks(30, 22, t, 'dust'); finish(t);
}
// ── c31 : tehdit. Duvarda balta omuzlu dev golge, elden kayan fincan ────────────────────────
function a3_muhafiz(a = 0) {   // duvardaki dev golge: kukuleta, genis omuz, omuzda teber. (0,0) boyun
  const K = '#000'; ink(P_smooth([[-120, 10], [-290, 60], [-430, 170], [-486, 360], [-500, 1300], [560, 1300], [530, 360], [456, 160], [300, 50], [120, 0]], .4), K, { lw: 1 });
  ink(P_smooth([[-150, 70], [-190, -30], [-204, -130], [-184, -250], [-124, -350], [-30, -404], [60, -404], [134, -352], [176, -250], [190, -130], [184, -20], [160, 70]], .5), K, { lw: 1 }); ink(P_poly([[20, -402], [96, -432], [128, -350]]), K, { lw: 1 });
  ctx.save(); ctx.translate(-150, 470); ctx.rotate(.60 + a); ink(P_seg([0, 120], [0, -1010], 40, 32, 10), K, { lw: 1 }); ctx.translate(0, -850); ink(P_smooth([[-14, -96], [60, -118], [130, -210], [226, -176], [272, -40], [256, 110], [180, 220], [104, 140], [36, 96], [-14, 90]], .5), K, { lw: 1 }); ink(P_poly([[-14, -60], [-96, -14], [-14, 40]]), K, { lw: 1 }); ink(P_poly([[-17, -140], [0, -250], [17, -140]]), K, { lw: 1 }); ctx.restore();
  ink(P_smooth([[-240, 400], [-170, 370], [-90, 400], [-76, 490], [-130, 560], [-230, 540], [-262, 470]], .5), K, { lw: 1 });
}
// kirik porselen parcasi: (x,y)'den sekip yerdeki yerine konar. V = kirilmadan beri gecen sn
const a3_KIRIK = [[[-40, -34], [8, -40], [44, -22], [30, 18], [-4, 34], [-34, 12]], [[-30, -30], [26, -36], [40, 8], [2, 30], [-38, 18]], [[-22, -26], [34, -14], [18, 24], [-30, 20]], [[-46, -16], [-6, -34], [48, -12], [20, 14], [-24, 22]]];
function a3_parca(x, y, i, V, s, yalnizGolge) { const T = .26 + .20 * hash(i + 5), u = clamp(V / T), an = (i + hash(i) * .8) / 15 * TAU, R = 130 + 330 * hash(i + 11), lx = x + Math.cos(an) * R * 1.30, ly = y + 34 + Math.sin(an) * R * .40, px = lerp(x, lx, eo(u)), py = lerp(y - 30, ly, u) - Math.sin(Math.PI * u) * (90 + 330 * hash(i + 8)), q = s * (.55 + .75 * hash(i + 4)); if (yalnizGolge) { golge(lx + 4, ly + 16 * q, 46 * q * u, .42 * u); return; } ctx.save(); ctx.translate(px, py); ctx.rotate(hash(i) * 6 + u * (hash(i + 2) - .5) * 15); ctx.scale(1, lerp(1, .72, ss(.7, 1, u))); const P = a3_KIRIK[i % 4].map(p => [p[0] * q, p[1] * q]); cel(P_poly(P), i % 5 ? PAL.porselen : '#e2d8c6', PAL.porselenSh, 7, -6, { lw: 3.8, shade: () => { ctx.fillStyle = PAL.cini; if (i % 4 === 0) ctx.fillRect(-90, -22 * q, 180, 7 * q); else for (let a = 0; a < 5; a++) { ctx.beginPath(); ctx.ellipse(4 + Math.cos(a * TAU / 5) * 11 * q, Math.sin(a * TAU / 5) * 11 * q, 7 * q, 5 * q, a * TAU / 5, 0, TAU); ctx.fill(); } if (i % 4) { ctx.fillStyle = '#c23b2e'; ctx.beginPath(); ctx.arc(4, 0, 5 * q, 0, TAU); ctx.fill(); } } }); ctx.restore(); }
function a3_tac(x, y, V) { const k = clamp(V / .30); if (k <= 0 || k >= 1) return; const h = 250 * Math.sin(Math.PI * Math.pow(k, .6)), r = 60 + 190 * eo(k), P = [[x - r, y + 30]]; for (let i = 0; i <= 14; i++) { const u = i / 14, tp = i % 2; P.push([x + (u * 2 - 1) * r * (tp ? 1.25 : 1), y + 24 - (tp ? h * (.55 + .45 * hash(i * 3)) : h * .28) * (1 - .35 * Math.abs(u * 2 - 1))]); } P.push([x + r, y + 30]); P.push([x, y + 62]); cel(P_smooth(P, .5), '#6b3b1e', '#3d1f0f', 9, 8); }
function c31(lt, dur, t) {
  const w = i => kel(i) - (t - lt), K = w(94), KES = K - .40;
  if (lt < KES) {   // yuz + golge
    const c = camGlide(lt / KES, { x: 946, y: 556, s: 1.045 }, { x: 974, y: 546, s: 1.09 }), g = eo(clamp((lt + .25) / (KES + .1))), kay = clamp((lt - KES + .17) / .30), tit = Math.sin(t * 38) * 2.4 * ss(.3, .7, lt);
    cam(c, () => {
      para(c, .7, () => { tahtaDuvar(-300, 2220, -200, 1300, '#8a4a28', '#4a2212', 8, 118); glow(560, 1050, 1500, '#ff9a3e', .5); pools(9, 5, [900, 100, 800, 500], '#ffb56a', .07, [200, 360]); });
      duvarGolge(() => { const q = lerp(.72, 1.06, g); ctx.translate(lerp(1330, 1165, g), lerp(640, 596, g)); ctx.rotate(.02 * Math.sin(t * 1.5)); ctx.scale(q, q); a3_muhafiz(.03 * Math.sin(t * 1.5)); }, .86, 5, '#170806');
      isik({ ton: '#ff9d5c', a: .58, rim: '#ffb050', yon: [1, 0], w: 8, hale: .7, rim2: '#5a2a50', yon2: [-1, -.6], w2: 3 }, () => { portre({ kim: 'sen', x: 470, y: 900, s: .98, t, faz: 1, fx: .4, egik: -.05 + .03 * ss(.2, .9, lt), don: -.03 - .03 * g, bak: [lerp(.2, .9, ss(.05, .5, lt)), lerp(.5, -.35, ss(.05, .5, lt))], kas: -1, saskin: lt > .4, agiz: 'uzgun', kirp: 0, on: () => a3_basta(t, 1, -.05 + .03 * ss(.2, .9, lt), () => { const k = clamp((lt - .15) / .95), y = -322 + 46 * k * k; ctx.save(); ctx.globalAlpha = clamp(k * 6); ink(P_smooth([[-78, y - 18], [-68, y + 4], [-78, y + 14], [-88, y + 4]], .5), '#bfe6f5', { lw: 3 }); ctx.restore(); }) }); });
      isik({ ...ISIK.ocak, yon: [1, 0], w: 6 }, () => { elTut({ x: 830 + tit, y: 900 + tit * .6, s: .92, yon: -1, t, nesne: kay > 0 ? 'yok' : 'fincan', don: lerp(.02, .12, ss(.5, KES - .2, lt)) + .5 * kay }); if (kay > 0) fincan(838 + 30 * kay, 902 + 760 * kay * kay + 60 * kay, .92, { don: -.14 + .9 * kay }); });
    });
    ctx.fillStyle = vgrad(900, 1080, [[0, 'rgba(20,6,4,0)'], [1, 'rgba(20,6,4,.7)']]); ctx.fillRect(0, 880, W, 200);
  } else {   // yer: fincan duser, "olum"de kirilir
    const u = lt - KES, c = camGlide(u / (dur - KES), { x: 954, y: 584, s: 1.075 }, { x: 974, y: 590, s: 1.112 }), V = lt - K, X = 900, Y = 742, dk = 1 - Math.exp(-Math.max(0, V) * 7);
    cam(c, () => {
      para(c, .7, () => { tahtaDuvar(-300, 2220, -300, 380, '#4a2718', '#1f0d08', 4, 130); cel(P_rr(-300, 336, 2600, 50, 4), '#3b1f12', '#200f08', 0, -14); });
      ctx.fillStyle = vgrad(380, 1200, [[0, '#6e3c20'], [1, '#a45c30']]); ctx.fillRect(-300, 380, 2600, 900); for (let i = 0; i < 9; i++) { ctx.fillStyle = rgba(OL, .4); ctx.fillRect(-300, 380 + Math.pow(i / 8, 1.6) * 760, 2600, 4 + i * .6); for (let j = 0; j < 4; j++) { const x = -200 + hash(i * 5 + j) * 2300; line([[x, 396 + Math.pow(i / 8, 1.6) * 760], [x + 190, 402 + Math.pow(i / 8, 1.6) * 760]], 2.6, rgba(OL, .22)); } }
      glow(330, 760, 1000, '#ff9a3e', .42);
      { const gr = 26 * ss(.02, .22, V), kl = { ton: '#c97a4a', a: .7, rim: '#ffb050', yon: [-1, 0], w: 7, hale: .4, kara: .25 }; golge(330 - gr, 566, 260, .45); isik(kl, () => kisi({ kim: 'sen', x: 330 - gr * 1.6, y: 570, s: 1.75, t, don: -.012 * ss(0, .2, V) })); }
      duvarGolge(() => { ctx.translate(1400, 900); ctx.transform(1, 0, -.30, .62, 0, 0); ctx.scale(.9, .9); a3_muhafiz(.03 * Math.sin(t * 1.5)); }, .72, 6, '#1a0806');
      if (V < 0) { const k = clamp(u / (K - KES)), yy = lerp(96, Y - 78, k * k * .7 + k * .3); golge(X, Y + 12, lerp(40, 120, k), .5 * k); isik({ ...ISIK.ocak, yon: [-1, .1] }, () => fincan(X + 10 - 10 * k, yy, 1.35, { don: lerp(-.9, -2.2, k) })); for (let i = 0; i < 6; i++) { const a = i * 1.1; ink(P_ell(X + Math.sin(a) * 90, yy - 120 - i * 26 * (1 - k * .3), 9 + 5 * hash(i), 13), PAL.kahve, { lw: 3 }); } }
      else {
        // kahve gol + sicramalar
        const P = []; for (let i = 0; i < 30; i++) { const a = i / 30 * TAU, r = (170 + 150 * hash(i * 2.3)) * (.25 + .75 * dk) * (1 + .1 * Math.min(V, .5)); P.push([X + 20 + Math.cos(a) * r * 1.35, Y + 30 + Math.sin(a) * r * .36]); } cel(P_smooth(P, .85), '#5a3018', '#331a0c', 10, 10, { shade: () => { ctx.fillStyle = rgba('#c98a52', .55); ctx.beginPath(); ctx.ellipse(X - 90, Y + 2, 120 * dk, 12, -.05, 0, TAU); ctx.fill(); } });
        for (let i = 0; i < 10; i++) { const a = hash(i + 30) * TAU, r = (270 + 260 * hash(i + 4)) * dk; ink(P_ell(X + Math.cos(a) * r * 1.3, Y + 34 + Math.sin(a) * r * .36, 8 + 16 * hash(i), 4 + 6 * hash(i)), '#4a2814', { lw: 3 }); }
        for (let i = 0; i < 12; i++) { const a = -Math.PI * (.1 + .8 * hash(i + 60)), v = 420 + 520 * hash(i + 61), px = X + Math.cos(a) * v * V, py = Y + Math.sin(a) * v * V + 2300 * V * V; if (py < Y + 40) ink(P_ell(px, py, 9 + 7 * hash(i), 11 + 7 * hash(i)), PAL.kahve, { lw: 3 }); }
        a3_tac(X, Y, V + .02);
        for (let i = 0; i < 15; i++) a3_parca(X, Y, i, V + .035, 1.5, 1);
        isik({ ton: '#ffb27a', a: .35, rim: '#ffb050', yon: [-1, -.2], w: 5, hale: .35 }, () => { const S = Array.from({ length: 15 }, (_, i) => i).sort((a, b) => Math.sin((a + hash(a) * .8) / 15 * TAU) - Math.sin((b + hash(b) * .8) / 15 * TAU)); for (const i of S) a3_parca(X, Y, i, V + .035, 1.5); const u = clamp((V + .03) / .34), e = eo(u); ctx.save(); ctx.translate(X + 40 + 60 * e, Y + 24 - 120 * Math.sin(Math.PI * u) + 16 * e); ctx.rotate(lerp(-2.2, -3.32, e) + .06 * Math.sin(V * 16) * Math.exp(-V * 5)); cel(P_smooth([[-60, -84], [-34, -78], [34, -78], [58, -84], [72, -34], [96, -6], [54, 8], [40, 50], [6, 22], [-26, 58], [-52, 14], [-94, -2], [-76, -36]], .28), PAL.porselen, PAL.porselenSh, 18, 8, { shade: () => { ctx.fillStyle = PAL.cini; ctx.fillRect(-120, -72, 240, 8); for (let q = -1; q <= 1; q++) for (let a = 0; a < 5; a++) { ctx.beginPath(); ctx.ellipse(q * 52 + Math.cos(a * TAU / 5) * 12, -18 + Math.sin(a * TAU / 5) * 12, 8, 6, a * TAU / 5, 0, TAU); ctx.fill(); } } }); ctx.restore(); });
        buhar(X + 40, Y, 260, t, .35 * ss(.1, .4, V), { w: 90 });
      }
    });
  }
  specks(31, 24, t, 'ember', { speed: -30 }); finish(t, { vig: .6 });
}
// ── c32 : ocak sokulur. Sen kirise sarilirsin, birakmazsin ──────────────────────────────────
function a3_balyoz() { cel(P_seg([0, -70], [0, 236], 17, 15, 5), PAL.ahsap, PAL.ahsapSh, 5, 0); cel(P_rr(-64, 214, 128, 66, 9), '#7d838c', '#4c5159', 14, 0); }
function a3_yeniceri(x, y, s, yon, vur, t, faz) {   // vur 0 = kalkik, 1 = carpti
  const ab = lerp(2.45, 1.12, vur), H = kolHedef(-1, lerp(112, 176, vur), lerp(286, 306, vur)); kisi({ kim: 'yeniceri', x, y, s, yon, t, faz, don: lerp(-.10, .16, vur), egik: lerp(-.06, .08, vur), fx: .9, bak: [.9, .2], kas: .9, agiz: vur > .5 ? 'acik' : 'duz', ac: vur > .5 ? .5 : 0, onde: 'sol', kolSag: { ab, bend: lerp(.25, -.08, vur), el: 'yumruk', esya: a3_balyoz }, kolSol: { ...H, el: 'yumruk' } });
}
function a3_parmaklar(x, y, s, a, C) { ctx.save(); ctx.translate(x, y); ctx.rotate(a); olcek(s, () => { for (let i = 0; i < 4; i++) { const px = -57 + i * 38; cel(P_smooth([[px - 19, -34], [px, -48], [px + 19, -34], [px + 18, 32], [px, 50], [px - 18, 32]], .5), C[0], C[1], 8, -8, { lw: 4 }); line([[px - 10, -8], [px + 10, -8]], 2.6, rgba(OL, .4), false); ink(P_rr(px - 11, 16, 22, 24, 9), C[2], { lw: 2.4, col: rgba(OL, .5) }); } }); ctx.restore(); }
function c32(lt, dur, t) {
  const w = i => kel(i) - (t - lt), V1 = w(96), V2 = w(98), c = camGlide(lt / dur, { x: 948, y: 556, s: 1.035 }, { x: 994, y: 550, s: 1.102 }), yk = lt < V1 ? .10 : lt < V2 ? lerp(.32, .44, ss(V1, V2, lt)) : lerp(.58, 1.0, eo((lt - V2) / .8)), OX = 1270, zem = 806;
  const vur = (p0, p1) => lt < p0 ? ss(p0 - .13, p0, lt) * 1 : lt < p1 ? (lt < p0 + .1 ? 1 : 1 - ss(p0 + .1, p1 - .15, lt) + ss(p1 - .12, p1, lt)) : 1 - .25 * ss(p1 + .1, p1 + .5, lt);
  const cek = ss(V2 + .05, V2 + .25, lt) * (1 - .8 * ss(V2 + .34, V2 + .62, lt)) + .12 * Math.sin(t * 21) * ss(V2, V2 + .2, lt), S = a3_GUN;
  const sars = (a, d) => clamp(1 - (lt - a) / d) * (lt >= a ? 1 : 0);
  cam(c, () => {
    para(c, .7, () => { tahtaDuvar(-300, W + 300, -200, zem + 10, '#96653a', '#6a4124', 3); ctx.fillStyle = rgba(OL, .24); ctx.fillRect(-300, -200, W + 600, 210); for (let i = 0; i < 6; i++) cel(P_rr(-240 + i * 420, -40, 70, 130, 6), PAL.ahsapSh, '#3f2413', 0, -20);
      pencere(90, 170, 290, 320, '#f7e3ad', { ic: () => glow(240, 300, 260, '#fff6d6', .8) }); raf(1600, 330, 4, .36, { bos: .35, seed: 8 });
      ctx.save(); ctx.translate(1600, 500); ctx.rotate(.16 + .12 * ss(V2, V2 + .3, lt)); raf(0, 0, 4, .36, { bos: .7, seed: 3 }); ctx.restore();
      ink(P_poly([[OX - 210, 20], [OX + 210, 20], [OX + 214, 800], [OX - 214, 800]]), '#4a2c1c', { noStroke: true }); });   // ocagin isli izi
    para(c, .78, () => { ctx.save(); ctx.translate((sars(V1 - .26, .14) * .6 + sars(V1, .18)) * Math.sin(t * 90) * 5, 0); ocak(OX, zem, 1.0, t, { ates: yk < .3 ? .35 : 0, yik: yk }); ctx.restore();
      // dusen davlumbaz (kit onu .5'te siler, biz dusururuz)
      if (yk >= .5) { const k = clamp((lt - V2) / .42), d = ei(k); ctx.save(); ctx.translate(OX + 130 * d, zem - 640 + 500 * d); ctx.rotate(1.25 * d); ctx.translate(0, 640); cel(P_smooth([[-190, -380], [-96, -620], [-88, -900], [88, -900], [96, -620], [190, -380]], .2), PAL.bakir, PAL.bakirSh, 70, 0, { shade: () => { ctx.fillStyle = rgba(PAL.bakirHi, .7); poly([[92, -400], [48, -620], [50, -900], [66, -900], [70, -620], [130, -400]]); ctx.fill(); } }); cel(P_rr(-206, -396, 412, 32, 8), PAL.bakirHi, PAL.bakir, 0, -8); ctx.restore(); } });
    para(c, .85, () => { ctx.fillStyle = '#7d5030'; ctx.fillRect(-300, zem, W + 600, 700); for (let i = 0; i < 6; i++) { ctx.fillStyle = rgba(OL, .32); ctx.fillRect(-300, zem + Math.pow(i / 5, 1.7) * 330, W + 600, 4); } for (let i = 0; i < 16; i++) { const x = OX - 330 + hash(i + 4) * 700, y = zem + 20 + hash(i + 9) * 120; if (hash(i) < yk * 1.2) { ctx.save(); ctx.translate(x, y); ctx.rotate(hash(i) * 3); ink(P_rr(-30, -18, 60, 36, 5), mixc('#a9563a', '#7f3c28', hash(i + 1)), { lw: 3 }); ctx.restore(); } } });
    // ucan tuglalar
    for (const [a, n, sd] of [[V1 - .26, 4, 80], [V1, 9, 1], [V2, 16, 40]]) if (lt > a) for (let i = 0; i < n; i++) { const u = lt - a, an = -Math.PI * (.12 + .76 * hash(sd + i)), v = 420 + 620 * hash(sd + i + 5), x = OX - 40 + Math.cos(an) * v * u, y = 560 + Math.sin(an) * v * u + 1250 * u * u; if (y > 1200) continue; ctx.save(); ctx.translate(x, y); ctx.rotate(hash(i) * 6 + u * (hash(i + 3) - .5) * 22); const q = .7 + .7 * hash(sd + i * 2); ink(P_rr(-32 * q, -20 * q, 64 * q, 40 * q, 5), mixc('#b4603f', '#7f3c28', hash(i)), { lw: 3.4 }); ctx.restore(); }
    huzme(230, 330, 1900, 5, '#ffe9b0', .22, t, .12, .62);
    isik(S, () => { a3_yeniceri(1640, 975, .78, -1, vur(V1 - .26, V2 - .06), t, 5); a3_yeniceri(930, 962, .74, 1, vur(V1, V2 + .02), t, 1); });
    for (const [a, r, al, tx = OX, ty = 640] of [[V1 - .26, 170, .6, 1105, 700], [V1, 300, .62], [V2, 500, .58]]) { const k = clamp((lt - a) / .7); if (k > 0 && k < 1) { ctx.save(); ctx.globalAlpha = 1 - k; for (let i = 0; i < 9; i++) { const g = ctx.createRadialGradient(0, 0, 0, 0, 0, 1), x = tx + (hash(i + r) - .5) * r * 1.8 * eo(k), y = ty - hash(i + 3) * r * .6 * eo(k), q = r * (.3 + .35 * hash(i + 5)) * (.4 + eo(k)); ctx.save(); ctx.translate(x, y); ctx.scale(q, q * .8); g.addColorStop(0, rgba('#c39c78', al)); g.addColorStop(.5, rgba('#c39c78', al * .55)); g.addColorStop(1, rgba('#c39c78', 0)); ctx.fillStyle = g; ctx.fillRect(-1, -1, 2, 2); ctx.restore(); } ctx.restore(); } }
    // sen + kiris
    const bx = 742 + 34 * cek, by = 868, ba = -.055 - .012 * cek, SX = 560 + 22 * cek, G = { ...S, ton: '#ffdcae', w: 8, hale: .4 };
    duvarGolge(() => portre({ kim: 'sen', x: 700, y: 900, s: 1.12, t }), .22, 14);
    isik(G, () => { portre({ kim: 'sen', x: SX, y: 800, s: 1.12, t, faz: 2, don: .05 + .035 * cek, egik: .05 + .03 * cek, kas: .85, bak: [.9, .15], agiz: 'sikik', kisik: lt > V2 ? 1 : 0 }); kiris(bx, by, 1260, 1, { don: ba, h: 146 }); const p = (u, v) => [bx + Math.cos(ba) * u - Math.sin(ba) * v, by + Math.sin(ba) * u + Math.cos(ba) * v]; const a = p(-500, -78), b = p(110, -78); a3_parmaklar(a[0], a[1], .82, ba, TEN.sen); a3_parmaklar(b[0], b[1], .82, ba, TEN.sen); const e = p(586 + 420 * (1 - eo(clamp((lt - V1 + .1) / .4))), 4); if (lt > V1 - .1) el({ x: e[0], y: e[1], s: .86, yon: -1, don: 1.32, poz: 'yumruk', kim: 'baba', yen: YEN.yeniceri, kol: 900 }); });
  });
  specks(32, 46, t, 'dust', { col: '#ffe9c0', speed: 14 }); finish(t);
}
// kulaktan kulaga siritis (kit agzinin ustune)
function a3_gulus(f, k = 1) { const mx = 44 + f, my = -130, w = lerp(48, 72, k), h = lerp(20, 34, k); ink(P_smooth([[mx - w, my - 20], [mx - w * .5, my - 8], [mx, my - 5], [mx + w * .42, my - 9], [mx + w * .80, my - 20], [mx + w * .62, my + h * .35], [mx + w * .1, my + h], [mx - w * .5, my + h * .66], [mx - w * .86, my + h * .1]], .5), '#fbf5e8', { lw: 4.2, shade: () => { line([[mx - w, my - 2], [mx, my + 11], [mx + w, my - 4]], 3, rgba(OL, .5)); for (let i = -5; i <= 5; i++) line([[mx + i * 13, my - 24], [mx + i * 12, my + 36]], 2.2, rgba(OL, .32), false); } }); line([[mx - w - 10, my - 32], [mx - w - 14, my - 18], [mx - w - 4, my - 6]], 3.6, rgba(OL, .7)); line([[mx + w * .80 + 6, my - 30], [mx + w * .80 + 9, my - 18], [mx + w * .80 + 2, my - 8]], 3.2, rgba(OL, .6)); }
// ── c33 : bir hafta sonra. BERBER ───────────────────────────────────────────────────────────
function c33(lt, dur, t) {
  const w = i => kel(i) - (t - lt), B = w(101), c = camGlide(lt / dur, { x: 960, y: 552, s: 1.02 }, { x: 975, y: 544, s: 1.078 }), gk = ss(B - .1, B + .12, lt);
  bulanik(7, () => cam({ ...c, x: c.x + 40 }, () => dukkan({ ...c, x: c.x + 40 }, t, { mod: 'berber', isik: 'gunduz', perde: 0 })));
  cam(c, () => {
    glow(1620, 940, 620, '#ff6a2a', .34 + .05 * Math.sin(t * 5)); huzme(60, 300, 1900, 5, '#fff0c0', .15, t, .05, .6);
    // tabela
    const TW = 1010, TH = 262, tx = 930, ty = 64, sal = Math.sin(t * 1.3) * .010; ctx.save(); ctx.translate(tx, ty); ctx.rotate(sal);
    ctx.fillStyle = 'rgba(40,16,8,.3)'; ctx.fillRect(-TW / 2 + 22, 30, TW, TH); for (const q of [-400, 400]) { ctx.strokeStyle = OL; ctx.lineWidth = 15; ctx.beginPath(); ctx.moveTo(q, -260); ctx.lineTo(q, 14); ctx.stroke(); ctx.strokeStyle = '#9b9087'; ctx.lineWidth = 7; ctx.setLineDash([18, 11]); ctx.stroke(); ctx.setLineDash([]); }
    cel(P_rr(-TW / 2, 0, TW, TH, 18), PAL.ahsapHi, PAL.ahsap, 0, -34, { shade: () => { for (let i = 0; i < 9; i++) line([[-TW / 2 + 14, 20 + i * 30], [0, 14 + i * 31], [TW / 2 - 14, 22 + i * 29]], 2.6, rgba(OL, .22)); txt('KAHVEHANE', 0, 82, { font: '900 126px Slab', fill: rgba('#2a160b', .62), spacing: 8 }); for (let i = 0; i < 20; i++) { const x = -440 + hash(i) * 880, y = 40 + hash(i + 3) * 90; line([[x, y], [x + 34, y - 7]], 4, rgba(PAL.ahsapHi, .75), false); } } });
    for (const q of [-1, 1]) for (const r of [26, TH - 26]) ink(P_ell(q * (TW / 2 - 26), r, 9, 9), '#8d8279', { lw: 3 });
    // taze boya: harfler + akan damlalar
    ctx.save(); ctx.rotate(-.022); const F = { font: '900 158px Slab', spacing: 10 }, BO = '#fdf3dc', HY = 178, D = [[-262, 84, .1], [-170, 50, .5], [-76, 26, 0], [18, 40, .3], [104, 92, .15], [166, 46, .6], [268, 104, .05]];
    for (const [f, e] of [[OL, 8], [BO, 0]]) { for (const [x, L, d] of D) { const l = 34 + L * clamp((lt + .5 - d * .4) / 1.9); ctx.fillStyle = f; ctx.beginPath(); ctx.roundRect(x - 6 - e, HY + 24 - e, 12 + 2 * e, l + e, 6 + e); ctx.fill(); ctx.beginPath(); ctx.ellipse(x, HY + 24 + l, 9 + e, 13 + e, 0, 0, TAU); ctx.fill(); } txt('BERBER', 0, HY, { ...F, fill: f, ...(e ? { stroke: OL, sw: 16 } : {}) }); }
    ctx.save(); ctx.beginPath(); ctx.rect(-560, HY + 30, 1120, 50); ctx.clip(); txt('BERBER', 0, HY, { ...F, fill: '#dccba4' }); ctx.restore(); for (const [x] of D) { ctx.fillStyle = '#fffdf4'; ctx.fillRect(x - 3, HY + 32, 4, 24); } ctx.restore(); ctx.restore();
    const L = { ...a3_GUN, w: 8, hale: .4, rim2: '#ff8a3a', yon2: [1, 0], w2: 5 }, ry = 800 - 84 * ss(.1, B, lt);
    duvarGolge(() => portre({ kim: 'sen', x: 1010, y: 880, s: 1.06, t }), .24, 14);
    isik(L, () => portre({ kim: 'sen', x: 850, y: 856, s: 1.02, t, faz: 3, havlu: 1, don: -.015 + .02 * Math.sin(t * 1.2), egik: .02 + .04 * gk, fx: lerp(.5, -.5, gk), bak: [lerp(.9, -.1, ss(.3, .55, lt)), lerp(-.5, 0, ss(.3, .55, lt))], kas: lerp(-.2, -.75, gk), saskin: gk > .5, agiz: gk > .2 ? 'sirit' : 'gulus', kirp: lt > .3 && lt < .42 ? Math.sin((lt - .3) / .12 * Math.PI) : 0, on: () => { ctx.save(); smooth([[-104, -6], [-150, 22], [-228, 58], [-252, 220], [-244, 470], [-126, 486], [-118, 220], [-70, 60]], true, .28); ctx.clip(); for (const [y, h, col] of [[112, 17, '#b8443a'], [140, 7, '#b8443a'], [162, 17, '#2f6fae']]) { ctx.fillStyle = col; poly([[-270, y + 10], [-60, y - 14], [-60, y - 14 + h], [-270, y + 10 + h]]); ctx.fill(); } ctx.restore(); if (gk > .25) a3_basta(t, 3, .02 + .04 * gk, () => a3_gulus(lerp(.5, -.5, gk) * 15, eback(clamp((gk - .25) / .75)))); } }));
    isik(L, () => { ctx.save(); ctx.translate(1330, ry); ctx.rotate(-.05 + .06 * Math.sin(t * 2.2)); ustura(24, -32, 1.2, -.92); ctx.restore(); el({ x: 1330, y: ry, s: .92, yon: -1, don: -.20, poz: 'yumruk', kim: 'sen', kol: 900 }); }); parilti(1440, ry - 200, 90, clamp((lt - B - .04) / .4));
    // damla omza
    const dk = clamp((lt - B - .10) / .32), dy = lerp(344, 950, dk * dk); if (dk > 0 && dk < 1) ink(P_ell(1090, dy, 10, 17), '#fdf3dc', { lw: 4 }); if (dk >= 1) ink(P_smooth([[1066, 954], [1090, 944], [1114, 962], [1108, 978], [1100, 974], [1094, 996], [1086, 976], [1070, 970]], .5), '#fdf3dc', { lw: 4 });
  });
  specks(33, 26, t, 'dust', { col: '#fff3cf' }); finish(t);
}
// ── c34 : aynada felaket ────────────────────────────────────────────────────────────────────
PORTRE.a3_musteri = { ten: ['#dba67b', '#b17a50', '#efc398'], sac: '#38261b', biyik: 'yok', sakal: 'yok', basi: null, giy: 'cubbe', renk: ['#8a5a34', '#5f3b20'], goz: '#4a3018', kas: 0, tombul: 1 };
function a3_makas(x, y, s, don, ac) { ctx.save(); ctx.translate(x, y); ctx.rotate(don); olcek(s, () => { for (const q of [-1, 1]) { ctx.save(); ctx.rotate(q * ac); cel(P_poly([[-q * 11, 18], [q * 9, 18], [q * 7, -150], [-q * 3, -196], [-q * 13, -150]]), PAL.celikHi, PAL.celikSh, 6 * q, 0); cel(P_seg([0, 10], [-q * 34, 92], 16, 14, 5), PAL.celik, PAL.celikSh, 4, 0); ctx.lineWidth = 20; ctx.strokeStyle = OL; ctx.beginPath(); ctx.ellipse(-q * 48, 128, 27, 36, q * .3, 0, TAU); ctx.stroke(); ctx.lineWidth = 12; ctx.strokeStyle = PAL.celik; ctx.stroke(); ctx.restore(); } ink(P_ell(0, 6, 9, 9), PAL.altin, { lw: 3 }); }); ctx.restore(); }
function a3_tutam(x, y, s, a, sac = '#38261b') { ctx.save(); ctx.translate(x, y); ctx.rotate(a); ctx.scale(s, s); cel(P_smooth([[-20, 10], [-34, -22], [-14, -12], [-10, -46], [6, -16], [26, -40], [22, -4], [16, 14]], .4), sac, '#1f130d', 6, -3, { lw: 3.4 }); ctx.restore(); }
// yarim sakal, yarim biyik, tek kas, cim bicilmis sac. dus 0…1: son perçem duser
function a3_felaket(t, f, tek, dus) {
  const S = '#38261b', D = '#1f130d', H = '#5b4030';
  // sac: arasindan makine gecmis gibi iki ciplak serit
  const sc = P_smooth([[-124, -250], [-140, -330], [-112, -420], [-36, -462], [60, -452], [120, -400], [126, -322], [106, -338], [70, -362], [20, -350], [-40, -362], [-84, -334], [-94, -260]], .42);
  cel(sc, S, D, 24, -6, { shade: () => { for (const x of [-92, -60, 60, 88]) line([[x, -440], [x + 12, -396], [x + 6, -350]], 3.4, H);
    for (const P of [[[-46, -480], [8, -480], [16, -430], [2, -400], [22, -372], [10, -336], [-44, -336], [-30, -370], [-52, -398], [-34, -430]], [[70, -480], [96, -470], [92, -420], [106, -390], [92, -356], [66, -360], [78, -396], [62, -424]]]) { ctx.fillStyle = '#e5b48a'; poly(P); ctx.fill(); ctx.strokeStyle = OL; ctx.lineWidth = 3.4 * LWK; ctx.stroke(); } for (let i = 0; i < 26; i++) { ctx.fillStyle = rgba(S, .6); ctx.fillRect(-44 + hash(i) * 56, -470 + hash(i + 4) * 130, 3, 7); } } });
  if (dus <= 0) a3_tutam(-10, -414, 1.1, -.1); a3_tutam(-112, -392, .8, -.7); a3_tutam(116, -396, .7, .6);
  // yarim sakal (yakin taraf durur, uzak taraf gitmis)
  const sk = P_smooth([[-120, -272], [-98, -262], [-90, -214], [-66, -174], [-34, -160], [-8 + f, -156], [12 + f, -146], [2 + f, -124], [16 + f, -106], [4 + f, -84], [20 + f, -62], [6 + f, -40], [20 + f, -14], [4 + f, 12], [-46, -10], [-96, -74], [-124, -160]], .3);
  cel(sk, S, D, 24, -5, { shade: () => { for (let i = 0; i < 9; i++) { const x = -98 + i * 13; line([[x, -190 + i * 6], [x * .92 + 4, -100], [x * .8 + 10, -36]], 3.4, H); } } });
  for (let i = 0; i < 16; i++) { ctx.fillStyle = rgba(S, .55); ctx.fillRect(34 + f + hash(i) * 74, -120 + hash(i + 3) * 46, 3, 7); } a3_tutam(80 + f, -92, .42, 1.2);
  for (const [x, y, r] of [[112, -176, 15], [104, -158, 19], [118, -148, 12], [-100, -150, 12]]) ink(P_ell(x, y, r, r * .85), '#fffdf8', { lw: 3 });
  // yarim biyik
  cel(P_smooth([[46 + f, -168], [14 + f, -168], [-22 + f, -156], [-46 + f, -178], [-52 + f, -150], [-20 + f, -130], [16 + f, -136], [44 + f, -146]], .5), S, D, 8, -3, { lw: 3.6 }); for (let i = 0; i < 5; i++) { ctx.fillStyle = rgba(S, .5); ctx.fillRect(58 + f + i * 9, -156 + (i % 2) * 6, 3, 7); }
  // dehset: iri gozler, dalgali agiz
  a3_gozler(f, .05 + .05 * Math.sin(t * 23), .02, 1, '#4a3018'); ctx.fillStyle = '#d49d72'; ctx.beginPath(); ctx.ellipse(56 + f, -124, 36, 19, 0, 0, TAU); ctx.fill(); { const P = []; for (let i = 0; i <= 8; i++) P.push([24 + f + i * 8.6, -124 + (i % 2 ? 6 : -6) + Math.sin(t * 19 + i) * 1.6]); line(P, 5, OL); }
  // tek kas (uzak) + gitmis kasin yeri
  const ky = -296 - 14 * tek; taper([[62 + f * .7, ky + 10], [82 + f * .7, ky - 6], [106 + f * .7, ky - 8], [120 + f * .7, ky + 8]], 17, S, [.1, .5]); ctx.fillStyle = rgba('#f6d3ad', .85); smooth([[-60 + f, -282], [-22 + f, -296], [14 + f, -284], [-20 + f, -276]], true, .5); ctx.fill(); for (let i = 0; i < 5; i++) { ctx.fillStyle = rgba(S, .55); ctx.fillRect(-44 + f + i * 13, -288 - (i % 2) * 5, 3, 6); }
}
function c34(lt, dur, t) {
  const w = i => kel(i) - (t - lt), B = w(104), c = camGlide(lt / dur, { x: 955, y: 545, s: 1.02 }, { x: 940, y: 527, s: 1.067 }), dus = clamp((lt - B) / .55), faz = 2, MR = { x: 960, y: 540, s: 1 }, br = Math.sin(t * 1.9 + faz), fx = -.55;
  const sn = lt < B ? .30 * Math.abs(Math.sin((lt - B) / B * Math.PI * 2.5)) : .04 + .22 * ss(B + .18, B + .4, lt), dn = ss(B + .1, B + .3, lt);
  cam(c, () => {
    tahtaDuvar(-300, W + 300, -200, 1300, '#7d5030', '#4d2c18', 3);
    const ay = P_ell(955, 530, 890, 556), ic = P_ell(955, 530, 806, 474);
    ctx.fillStyle = 'rgba(24,8,4,.45)'; ctx.beginPath(); ctx.ellipse(985, 566, 894, 560, 0, 0, TAU); ctx.fill();
    ctx.save(); ic(); ctx.clip();
    tahtaDuvar(-100, 2100, -100, 900, '#a9713f', '#7a4b28', 3, 104); ctx.fillStyle = rgba(OL, .14); ctx.fillRect(-100, -100, 2200, 250); ctx.fillStyle = '#8a5a35'; ctx.fillRect(-100, 896, 2200, 300);
    ctx.fillStyle = '#170a06'; ctx.fillRect(150, 130, 440, 770); glow(370, 760, 460, PAL.kor, .7); perde(150, 590, 130, 892, t, 0); pencere(1500, 190, 280, 330, '#f7e3ad', { ic: () => glow(1640, 330, 260, '#fff6d6', .8) });
    line([[960, 190], [1240, 190]], 8, PAL.ahsapSh, false); for (let i = 0; i < 3; i++) cel(P_rr(978 + i * 86, 190, 68, 200, 6), '#f4efe4', '#cbc3b2', 12, 0, { shade: () => { ctx.fillStyle = '#b8443a'; ctx.fillRect(960, 350, 300, 11); } });
    ctx.fillStyle = 'rgba(176,200,196,.34)'; ctx.fillRect(-100, -100, 2200, 1300);
    ctx.restore();
    const LG = { ...a3_GUN, yon: [1, -.45], w: 7, hale: .35, ton: '#f3e2c8' };
    const L = layer('a3ayna'), g = L.getContext('2d'); g.setTransform(ctx.getTransform());
    withCtx(g, () => {
      isik(LG, () => { portre({ kim: 'sen', x: 1400, y: 880, s: 1.16, yon: -1, t, faz: 5, havlu: 1, don: .02, egik: -.07 + .05 * Math.sin(t * 2.4), fx: lerp(.9, -.2, dn), bak: [lerp(.8, -.2, dn), lerp(.1, 0, dn)], kas: -.7, agiz: 'sirit', on: () => a3_basta(t, 5, -.07 + .05 * Math.sin(t * 2.4), () => a3_gulus(lerp(.9, -.2, dn) * 15)) }); });
      isik(LG, () => { portre({ kim: 'a3_musteri', x: 770, y: 850, s: 1.36, t, faz, fx, egik: 0, don: -.01, bak: [-.35 + .05 * Math.sin(t * 9), .05], saskin: 1, kirp: 0, kas: -.9, agiz: 'uzgun', on: () => {
        cel(P_smooth([[-92, -34], [-20, 26], [30, 28], [88, -30], [186, 30], [300, 130], [350, 780], [-400, 780], [-340, 150], [-220, 46]], .35), '#f6f1e6', '#cdc6b6', 60, 0, { shade: () => { for (const [a, b, d] of [[-120, -200, -260], [-40, -70, -110], [40, 70, 100], [130, 200, 250]]) line([[a, 40], [b, 300], [d, 780]], 4, rgba(OL, .22)); } }); for (let i = 0; i < 11; i++) a3_tutam(-250 + hash(i) * 480, 90 + hash(i + 5) * 190, .30 + .25 * hash(i + 2), hash(i) * 6);
        a3_basta(t, faz, 0, () => a3_felaket(t, fx * 15, .4 + .6 * ss(B, B + .12, lt), dus)); } }); });
      isik(LG, () => { const hx = lerp(1075, 1120, dn) + 8 * Math.sin(lt * 10), hy = lerp(420, 470, dn) - 6 * Math.abs(Math.sin(lt * 10)); a3_makas(hx - 62, hy - 34, .98, -1.02, sn); el({ x: hx, y: hy, s: .86, yon: -1, don: .30, poz: 'yumruk', kim: 'sen', kol: 900 }); });
      if (dus > 0 && dus < 1) { const y = 262 + 130 * dus + 420 * dus * dus; a3_tutam(772 + 70 * dus + 26 * Math.sin(dus * 9), y, 1.5, -.1 + 3 * dus); }
      g.save(); g.globalCompositeOperation = 'destination-in'; ic(); g.fillStyle = '#000'; g.fill(); g.restore();
    });
    ctx.save(); baseT(); ctx.drawImage(L, 0, 0, W, H); ctx.restore();
    // cam parlamasi
    ctx.save(); ic(); ctx.clip(); ctx.fillStyle = 'rgba(255,255,255,.13)'; poly([[300 + 60 * lt, 1100], [760 + 60 * lt, -40], [900 + 60 * lt, -40], [440 + 60 * lt, 1100]]); ctx.fill(); poly([[500 + 60 * lt, 1100], [960 + 60 * lt, -40], [990 + 60 * lt, -40], [530 + 60 * lt, 1100]]); ctx.fill(); ctx.restore();
    // cerceve (halka)
    ctx.save(); const halka = () => { ctx.beginPath(); ctx.ellipse(955, 530, 890, 556, 0, 0, TAU); ctx.closePath(); ctx.moveTo(955 + 806, 530); ctx.ellipse(955, 530, 806, 474, 0, 0, TAU, true); ctx.closePath(); }; halka(); ctx.fillStyle = '#9c6c1e'; ctx.fill(); ctx.save(); halka(); ctx.clip(); ctx.fillStyle = '#e0a93f'; ctx.beginPath(); ctx.ellipse(975, 512, 886, 552, 0, 0, TAU); ctx.fill(); for (let i = 0; i < 48; i++) { const a = i / 48 * TAU; ctx.fillStyle = i % 2 ? '#fbe19a' : '#a8382c'; ctx.beginPath(); ctx.ellipse(955 + Math.cos(a) * 848, 530 + Math.sin(a) * 515, i % 2 ? 13 : 10, i % 2 ? 13 : 10, 0, 0, TAU); ctx.fill(); ctx.strokeStyle = OL; ctx.lineWidth = 3; ctx.stroke(); } ctx.restore(); ctx.strokeStyle = OL; ctx.lineWidth = LW * 1.3; halka(); ctx.stroke(); ctx.strokeStyle = 'rgba(40,14,6,.35)'; ctx.lineWidth = 20; ctx.beginPath(); ctx.ellipse(955, 530, 796, 464, 0, 0, TAU); ctx.stroke(); ctx.restore();
  });
  // onde raf: tas, firca, siseler
  cam({ ...c, x: 960 + (c.x - 955) * 1.7, y: 540 + (c.y - 548) * 1.7 }, () => { cel(P_rr(-200, 1000, 2400, 60, 8), PAL.ahsapHi, PAL.ahsap, 0, -18); ctx.fillStyle = '#3a2012'; ctx.fillRect(-200, 1060, 2400, 300);
    for (const [x, h, k, q] of [[180, 190, '#2f6fae', 1], [300, 140, '#1fae74', 1], [1760, 176, '#b5402f', 1.05]]) cel(P_smooth([[x - 44, 1002], [x - 50, 1002 - h * .55], [x - 16, 1002 - h * .78], [x - 16, 1002 - h], [x + 16, 1002 - h], [x + 16, 1002 - h * .78], [x + 50, 1002 - h * .55], [x + 44, 1002]], .3), k, mixc(k, '#000000', .4), 20, 0);
    cel(P_smooth([[1430, 900], [1450, 970], [1500, 1004], [1600, 1004], [1650, 970], [1670, 900]], .4), PAL.bakir, PAL.bakirSh, 40, 0); for (let i = 0; i < 9; i++) ink(P_ell(1452 + i * 25, 894 - Math.sin(i / 8 * Math.PI) * 34, 27, 23), '#fffdf8', { lw: 3 }); });
  specks(34, 20, t, 'dust'); finish(t);
}
