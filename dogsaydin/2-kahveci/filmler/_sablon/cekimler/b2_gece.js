// b2_gece.js : c05–c08. Tehdit gölgeyle gelir, yüz büyür, bir anda sıcak odaya dönülür. Ekran yazıları plan.js içindeki EKRAN satırında.

// BURASI DEĞİŞİR: gölgenin dış çizgisi. Kendi filminizde başka bir tehdit düşünün (sorguçlu kavuk, kılıç, dev bir hayvan).
// ── duvardaki gölge: başlıklı bir adam, yandan. Kim olduğu hiç gösterilmez ──
// (0,0) boyun, yüz sağa bakar, baş yaklaşık 480 px. Yalnız düz siyah şekil: duvarGolge() rengi ve yumuşaklığı kendi verir.
const b_golgeEl = (x, y, s, a, ac = 1) => { ctx.save(); ctx.translate(x, y); ctx.rotate(a); ctx.scale(s, s); P_ell(0, 0, 58, 48)(); ctx.fill(); for (const [q, L] of [[-1.02, 74], [-.36, 128], [-.08, 142], [.20, 132], [.48, 104]]) { const d = q * ac, k = [Math.cos(d) * L * .62 + 20, Math.sin(d) * L * .62], u = [k[0] + Math.cos(d + .42 * ac) * L * .72, k[1] + Math.sin(d + .42 * ac) * L * .72]; P_limb([Math.cos(d) * 24, Math.sin(d) * 26], k, 17, 14)(); ctx.fill(); P_limb(k, u, 14, 5)(); ctx.fill(); } ctx.restore(); };
function b_yabanci(x, y, s, o = {}) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(o.don || 0); ctx.scale(s, s); ctx.fillStyle = '#000';
  smooth([[-230, 130], [-236, -60], [-214, -260], [-140, -404], [-30, -486], [40, -440], [104, -366], [126, -304], [120, -276], [132, -246], [180, -204], [146, -186], [160, -168], [140, -155], [154, -138], [146, -98], [92, -70], [84, -16], [220, 50], [318, 190], [352, 1100], [-420, 1100], [-350, 210]], true, .36); ctx.fill();
  if (o.el) { const [ex, ey, ea] = o.el; P_limb([200, 150], [ex - 150, ey + 130], 74, 46)(); ctx.fill(); P_limb([ex - 150, ey + 130], [ex, ey], 46, 30)(); ctx.fill(); b_golgeEl(ex, ey, .9, ea, o.ac ?? 1); }
  ctx.restore();
}
function b_duvar(isik, X, Y) {                             // ahşap cephe, taş etek, sönük pencere; fenerin ışığı (X,Y)'den vurur
  tahtaDuvar(-300, 2300, -300, 830, '#494a80', '#1b1d42', 5, 118); for (let i = 0; i < 90; i++) { const x = -260 + hash(i) * 2500, y = -200 + hash(i + 7) * 1000; line([[x, y], [x + 3, y + 30 + 50 * hash(i + 3)]], 2.4, rgba('#0e1030', .5), false); }
  pencere(1640, 260, 210, 290, '#171a3c'); cel(P_rr(-320, 92, 2700, 34, 4), '#34305c', '#1c1a3a', 0, -14); ctx.fillStyle = vgrad(-300, 100, [[0, '#0c0d24'], [1, '#1c1c40']]); ctx.fillRect(-320, -300, 2700, 394);
  for (let i = 0; i < 17; i++) cel(P_rr(-320 + i * 156 + hash(i) * 8, 822, 150, 92, 12), mixc('#50558c', '#383c6c', hash(i + 3)), '#20234a', 0, -16, { lw: 3.6 });
  glow(X, Y, 1250, '#ff8a3a', .50 * isik); glow(X, Y, 620, '#ffa850', .34 * isik);
}

// ── c05 : boş sokak. Alev kısılır, arkasındaki duvarda biri büyür ──
function c05(lt, dur, t) {
  const w = b_w(lt, t), g = lt - w(SOZ.gece), k = eo(g / .42), kis = clamp(g / .16) * (1 - .55 * ss(.3, .9, g)), c = camGlide(lt / dur, { x: 1000, y: 560, s: 1.04, r: .008 }, { x: 930, y: 530, s: 1.15, r: -.006 }), alev = 1 - .62 * kis;
  const Bk = { kim: 'bekci', x: 1330, y: 1016, s: .79, t, kirp: lt < .4 ? 0 : undefined, yuru: g < 0 ? lt * 9 : undefined, fx: g > .5 ? .2 : .9, bak: g > .45 ? [-1, .1] : [.9, -.1], kas: g > .3 ? -.9 : .1, agiz: g > .45 ? 'acik' : 'duz', ac: .28, egik: g > .3 ? -.03 : .02, kolSol: { ...kolHedef(-1, -196, 452), el: 'yumruk' }, kolSag: { ab: .62, bend: 1.05 }, arka: () => { ctx.translate(-206, 1000); b_sopaUzak(1120); ctx.translate(206, -1000); } }, E = elYeri(Bk, 1);
  cam(c, () => {
    b_duvar(alev, E[0] - 60, 560); b_taslar(906, 0, 99, .9 * alev);
    duvarGolge(() => kisi({ ...Bk, x: Bk.x - 90, y: Bk.y - 40, s: .84 }), .30, 9, '#0c0d26');                         // kendi gölgesi
    if (g > -.05) duvarGolge(() => b_yabanci(590 + 40 * k, lerp(1360, 690, k) + 6 * Math.sin(t * 2), 1.26, { don: .02 + .03 * Math.sin(t * 1.4), el: [lerp(300, 372, ss(.15, .8, g)), lerp(90, -250, ss(.12, .7, g)), -.30], ac: 1 + .22 * Math.sin(t * 7) }), .86, 5, '#0a0b20');
    golge(Bk.x, Bk.y, 130, .5); isik2({ ton: '#a89ac4', a: .5, rim: '#ffa63c', yon: [1, -.1], w: 9, hale: .7 * alev, rim2: '#a9bbff', yon2: [-1, -.4], w2: 4 }, () => kisi(Bk));
    b_fener(E[0], E[1] - 8, .52, t, { alev, sal: .07 * Math.sin(t * 5), hale: .85 });
  });
  specks(8, 26, t, 'ember', { box: [1200, 300, 700, 700] }); finish(t, { vig: .6 });
}

// şakaktan süzülen ter damlası (baş uzayı). k 0…1
function b_ter(k) { if (k <= 0 || k >= 1) return; const y = lerp(-296, -176, k * k), x = -88 - 12 * Math.sin(k * 2.6); ink(P_smooth([[x, y - 17], [x + 8, y + 1], [x + 5, y + 11], [x - 5, y + 11], [x - 8, y + 1]], .5), '#bfe0ee', { lw: 2.4 }); }

// ── c06 : gölge kulağına eğilir ──
function c06(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 985, y: 548, s: 1.02, r: -.010 }, { x: 930, y: 530, s: 1.12, r: .008 }), k = eo(lt / .5), w = b_w(lt, t);
  cam(c, () => {
    bulanik(7, () => { ctx.save(); ctx.translate(-260, -60); ctx.scale(1.25, 1.25); b_duvar(.9, 1360, 520); ctx.restore(); });
    duvarGolge(() => b_yabanci(lerp(330, 470, k), 900 + 5 * Math.sin(t * 3), 1.82, { don: lerp(-.02, .07, k) }), .88, 5, '#0a0b20');
    isik2({ ton: '#b496a8', a: .5, rim: '#ffa640', yon: [1, -.05], w: 14, hale: .8, rim2: '#8fa4ff', yon2: [-1, -.4], w2: 6 }, () =>
      portre({ kim: 'bekci', x: 1130, y: 930, s: 1.62, t, fx: .35, egik: .015 + .02 * ss(0, .6, lt), kas: lerp(-.2, -1, ss(.05, .4, lt)), bak: [lerp(.6, -1, ss(.06, .28, lt)), lerp(0, .1, k)], agiz: 'sikik', kirp: 0, basOn: () => b_ter(lt / .8) }));
  });
  yazi(EKRAN.fisilti, 1660, 320, pop(lt, w(SOZ.biri) + .22), { size: 78, rest: 4, fill: '#cfd8ff' }); specks(9, 24, t, 'ember', { box: [1200, 200, 700, 800] }); finish(t, { vig: .6 });
}

// ── c07 : gözler. İçlerinde fener ve arkasındaki gölge görünür; alev söner ──
function c07(lt, dur, t) {
  const w = b_w(lt, t), v = lt - w(SOZ.fisildardi) - .10, ac = eback(v / .16), son = ss(dur - .26, dur - .06, lt), c = camGlide(lt / dur, { x: 950, y: 545, s: 1.0, r: .010 }, { x: 965, y: 535, s: 1.13, r: -.006 });
  cam(c, () => {
    ctx.fillStyle = '#12132c'; ctx.fillRect(-400, -300, 2800, 1800); glow(1900, 520, 900, '#ff8a3a', .6 * (1 - son));
    isik2({ ton: '#c09aa0', a: .48, rim: '#ffa640', yon: [1, -.05], w: 18, hale: .8 * (1 - son), rim2: '#8fa4ff', yon2: [-1, -.4], w2: 9, kara: .94 * son, karaCol: '#070818' }, () =>
      portre({ kim: 'bekci', x: 848 + 3 * Math.sin(t * 34) * (v > 0 ? 1 : 0), y: 1410, s: 3.6, t, fx: .1, kas: -1, bak: [-.2, 0], kirp: v < -.02 ? ss(-.2, -.04, v) : 0, agiz: 'sikik',
        basOn: () => { b_ter(.25 + lt / 1.4); if (v > -.02) iriGoz(clamp(ac, 0, 1.12), [-.25, .02], { goz: '#4a2c18', fx: .1, r: 14, ic: (x, y, r) => { ctx.fillStyle = '#ffb347'; smooth([[x - r * .1, y + r * .5], [x + r * .1, y - r * .2], [x + r * .34, y - r * .78], [x + r * .62, y - r * .1], [x + r * .56, y + r * .5]], true, .5); ctx.fill(); ctx.fillStyle = '#fff3b0'; ctx.beginPath(); ctx.ellipse(x + r * .33, y + r * .22, r * .14, r * .24, 0, 0, TAU); ctx.fill(); ctx.fillStyle = '#05050d'; smooth([[x - r * .8, y + r * .7], [x - r * .72, y - r * .3], [x - r * .42, y - r * .7], [x - r * .14, y - r * .3], [x - r * .12, y + r * .7]], true, .5); ctx.fill(); } }); } }));
  });
  karart(.55 * son, '#070818'); specks(4, 18, t, 'ember', { box: [1100, 200, 800, 800] }); finish(t, { vig: .62 });
}

// BURASI DEĞİŞİR: oda ve bebeğin başına düşen eşya kahramanınıza ait olmalı.
// ── c08 : sıcak oda, beşikte bebek. Babadan kalma külah başına düşer ──
function b_oda(c, t) {
  para(c, .7, () => { tahtaDuvar(-300, 2300, -300, 860, '#a8683c', '#6b3d22', 9, 126); cel(P_rr(-320, 60, 2700, 40, 4), '#7a4628', '#4c2a17', 0, -14);
    pencere(270, 180, 220, 270, '#26346e', { ic: () => { ctx.fillStyle = '#e8edff'; ctx.beginPath(); ctx.arc(420, 250, 38, 0, TAU); ctx.fill(); } });
    raf(1010, 250, 3, .5); gugum(1330, 250, .62); });
  para(c, .85, () => { cel(P_poly([[-400, 846], [2320, 846], [2320, 1500], [-400, 1500]]), '#6e4126', '#44260f', 0, -30); for (let i = 0; i < 5; i++) line([[-400, 900 + i * 60], [2320, 900 + i * 60]], 3, rgba(OL, .35), false);
    cel(P_ell(960, 985, 720, 104), '#9d2f26', '#651a16', 0, -20, { shade: () => { ctx.strokeStyle = '#e0a93f'; ctx.lineWidth = 9; P_ell(960, 985, 660, 84)(); ctx.stroke(); ctx.lineWidth = 5; ctx.setLineDash([26, 20]); P_ell(960, 985, 600, 70)(); ctx.stroke(); ctx.setLineDash([]); } }); });
}
function c08(lt, dur, t) {
  const w = b_w(lt, t), D = lt - w(SOZ.besikte), M = lt - w(SOZ.bebeksin), c = camGlide(lt / dur, { x: 985, y: 566, s: 1.02, r: -.006 }, { x: 930, y: 520, s: 1.17, r: .006 });
  // külah: düşer, gözlerin üstüne kayar, bebek gülünce yukarı zıplar, sonra bir kez daha kayar
  const dus = ei((D + .16) / .20), kay = D > .04 ? 1 - Math.exp(-(D - .04) * 9) * Math.cos((D - .04) * 22) : 0, zip = M > 0 ? 1 - Math.exp(-M * 8) * Math.cos(M * 17) : 0, kay2 = M > 1.3 ? 1 - Math.exp(-(M - 1.3) * 8) * Math.cos((M - 1.3) * 18) : 0, HY = lerp(-900, 0, dus) + 62 * kay * (1 - zip) + 58 * kay2, acik = zip > .5 && M > .02;
  cam(c, () => {
    b_oda(c, t); glow(1480, 480, 1150, '#ff9a3a', .46); golge(1712, 962, 70, .5); ctx.save(); ctx.translate(1700, 960); ctx.rotate(.13); b_sopa(1000); ctx.restore();
    golge(960, 962, 330, .5);
    isik2({ ton: '#ffd2a8', a: .30, rim: '#ffc061', yon: [1, -.3], w: 9, hale: .55, rim2: '#a9bbff', yon2: [-1, -.4], w2: 4 }, () => bebek({ x: 960, y: 906, s: 1.62, t, yuz: acik ? 'mutlu' : D > -.2 && D < .06 ? 'saskin' : M > 0 ? 'mutlu' : 'duz', bak: D < .06 ? [lerp(.3, 0, clamp(D + 1)), -.9 * ss(-.5, -.2, D)] : M > 1.45 ? [.1, -1] : [.15, .1], kirp: M > .8 && M < .92 ? 1 : 0, egik: .04 * Math.sin(t * 1.8) + (D > 0 ? -.05 * Math.exp(-D * 6) * Math.cos(D * 24) : 0),
      on: () => { if (D > -.2) { ctx.save(); ctx.translate(-3, 98 + HY); ctx.rotate(.05 * Math.sin(t * 1.8) + .10 * (1 - dus) - .06 * kay * (1 - zip)); olcek(1.06, () => BASLIK.bekci(PORTRE.bekci, null, t, 0, {})); ctx.restore(); } } }));
    b_fener(1480, 170, .78, t, { sal: .05 * Math.sin(t * 1.5), hale: .7 });
    const a = t * 3.1, mx = 1480 + Math.cos(a) * 215, my = 380 + Math.sin(a) * 262; for (const q of [-1, 1]) ink(P_ell(mx + q * 9, my, 11, 15 * Math.abs(Math.sin(t * 26)) + 3, q * .5), '#e8d2a6', { lw: 2.6 });      // pervane
  });
  okluAd(EKRAN.bebek, EKRAN.bebekAlt, 300, 590, [664, 664], clamp((M + .02) / .40), { size: 104, sx: 128, sy: 6, egri: -.16 });
  specks(12, 30, t, 'dust', { col: '#ffe0b0' }); finish(t, { vig: .46 }); karart(ss(dur - .5, dur - .04, lt));
}
