// a3_malazgirt.js : c22–c31, Malazgirt. Kadraj plani:
// c22 alcak aci, orta plan (Romen at ustunde) · c23 yukselen vinc, ufka kadar ordu · c24 cok genis, minicik grup · c25 tam boy, cocuk gibi ucan asker
// c26 bel plani vezir · c27 yuz plani asker + arkada vezir · c28 safak, tam boy + at · c29 cok yakin yuz · c30 harita tepeden · c31 ayni harita, dar kadraj
const a3_w = (lt, t) => i => kel(i) - (t - lt);
const A3 = { mor: ['#6a3b8c', '#4a2566'], bordo: ['#8f2f3a', '#6a1f29'], altin: ['#d9ae4c', '#a67c2c'], toz: '#ecd9b2' };

// ── yardimcilar ─────────────────────────────────────────────────────────────────────────────
// el uzayindan govde uzayina donen esya: fn(F) govde uzayinda cizer, el yine ustte kalir
function a3_eldenGovde(sg, a, G, fn) { return () => { const A = kolGeo(sg, a, G), F = [A.B[0] + A.d2[0] * 24, A.B[1] + A.d2[1] * 24], an = Math.atan2(A.d2[1], A.d2[0]) - Math.PI / 2; ctx.save(); ctx.rotate(-an); ctx.translate(-F[0], -F[1]); fn(F); ctx.restore(); }; }
// kisi() + kaydirilmis kask (kitte yetiskin icin kaskY yok): kKask gecici olarak sarilir, hemen geri konur
function a3_kaskli(o, ky, eg = 0) { const e = kKask; kKask = (k, P, t, fx, q) => { ctx.save(); ctx.translate(0, ky + 50); ctx.rotate(eg); ctx.translate(0, -50); e(k, P, t, fx, q); ctx.restore(); }; try { kisi(o); } finally { kKask = e; } }
// bas uzayinda cizim (kisi'nin `on` kancasi icin)
function a3_basta(kim, o, fn) { const br = Math.sin((o.t || 0) * 2.1 + (o.faz || 0)) * .5 + .5, hb = 1.12 * (KISI[kim].bas || 1); ctx.save(); ctx.translate(0, 206 - br * 2.2); ctx.rotate(o.egik || 0); ctx.scale(hb, hb); ctx.translate(0, -206); fn((o.fx || 0) * 13); ctx.restore(); }
function a3_gulGoz(kim, o) { a3_basta(kim, o, fx => { for (const sg of [-1, 1]) { const x = sg * 32 + fx; ctx.fillStyle = KISI[kim].ten[0]; ctx.beginPath(); ctx.ellipse(x, 90, 23, 14, 0, 0, TAU); ctx.fill(); line([[x - 18, 97], [x - 9, 86], [x + 1, 83], [x + 11, 87], [x + 18, 97]], 6.4, OL); line([[x + sg * 22, 88], [x + sg * 30, 84]], 2.6, rgba(OL, .6), false); line([[x + sg * 23, 95], [x + sg * 31, 95]], 2.6, rgba(OL, .6), false); } }); }
// alcak toz bandi: kabarik duz yuvarlaklar, tek renk
function a3_tozBant(x0, x1, y, r, t, seed, col, a, hiz = -24) {
  const st = r * .92, i0 = Math.floor((x0 - hiz * t) / st), i1 = Math.ceil((x1 - hiz * t) / st); ctx.fillStyle = rgba(col, a); ctx.beginPath();
  for (let i = i0; i <= i1; i++) { const x = i * st + hiz * t, q = k => hash(seed * 17 + i * 3.1 + k), rx = r * (.75 + .55 * q(1)), ry = r * (.42 + .4 * q(2)) * (1 + .07 * Math.sin(t * 1.6 + i)); ctx.moveTo(x + rx, y); ctx.ellipse(x, y, rx, ry, 0, 0, TAU); }
  ctx.rect(x0 - r, y, x1 - x0 + 2 * r, r * 3); ctx.fill();
}
// govde uzayinda dik mizrak (elin arkasinda kalir)
function a3_dikMizrak(x, y0, y1, w = 15) { cel(P_rr(x - w / 2, y0, w, y1 - y0, 5), PAL.ahsap, PAL.ahsapSh, 5, 0); cel(P_poly([[x - w * 1.15, y0], [x, y0 - 84], [x + w * 1.15, y0], [x, y0 + 14]]), PAL.celikHi, PAL.celikSh, 6, 0); }
function a3_hac(x, y, r, col, lw) { ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.lineCap = 'butt'; ctx.beginPath(); ctx.moveTo(x, y - r); ctx.lineTo(x, y + r); ctx.moveTo(x - r * .74, y - r * .2); ctx.lineTo(x + r * .74, y - r * .2); ctx.stroke(); }
// Bizans yaya askeri (kukla): mizrak + badem kalkan
function a3_bizansli(x, y, s, t, f, o = {}) {
  const adim = o.yuru ?? null;
  kisi({ kim: 'bizans', x, y, s, t, faz: f, yuru: adim, fx: -.7, bak: [-.8, .1], kas: .7, renk: f % 2 ? A3.bordo : A3.mor, egik: Math.sin(t * 1.6 + f) * .03,
    kolSag: kolHedef(1, 236, 312, { ters: true }), kolSol: kolHedef(-1, -120, 500), arka: () => a3_dikMizrak(236, -330, 960),
    on: () => { const k = P_smooth([[-218, 330], [-118, 296], [-18, 330], [-26, 500], [-118, 690], [-210, 500]], .5); cel(k, f % 2 ? A3.mor[0] : '#8c2a3a', f % 2 ? A3.mor[1] : '#651b28', 26, -8, { shade: () => a3_hac(-118, 460, 108, PAL.altin, 20) }); k(); ctx.strokeStyle = PAL.altin; ctx.lineWidth = 9; ctx.stroke(); k(); ctx.strokeStyle = OL; ctx.lineWidth = LW * LWK * .7; ctx.save(); ctx.translate(-118, 480); ctx.scale(1.05, 1.03); ctx.translate(118, -480); k(); ctx.restore(); ctx.stroke(); } });
}

// ── c22 : Romen Diyojen geliyor ─────────────────────────────────────────────────────────────
function a3_romenAt(x, y, s, t, faz, kol) {
  at({ x, y, s, t, yon: -1, faz, renk: ['#f1ece1', '#c3bbad'], yele: '#6e655c', kosum: PAL.mor, bacak: [PAL.mor, PAL.morSh], cizme: ['#a5273a', '#7a1a2a'], ortu: PAL.mor, ortuSh: PAL.morSh, basEg: -.03,
    binici: () => { // kitin kizil Selcuklu bandini mor/altin ortuyle kapat
      ctx.save(); ctx.translate(8, 664); const or = P_smooth([[-136, -652], [124, -640], [150, -452], [-160, -452]], .25); cel(or, PAL.mor, PAL.morSh, -18, 0, { shade: () => { ctx.fillStyle = PAL.altin; ctx.fillRect(-200, -500, 400, 30); for (let i = -4; i <= 4; i++) { ctx.fillStyle = i % 2 ? '#b3263b' : PAL.morSh; ctx.beginPath(); ctx.arc(i * 36, -485, 8, 0, TAU); ctx.fill(); } for (let i = -5; i <= 5; i++) { ctx.fillStyle = PAL.altinHi; ctx.fillRect(i * 28 - 3, -470, 6, 22); } } }); cel(P_smooth([[-110, -652], [-86, -700], [0, -664], [70, -690], [94, -640], [0, -628]], .5), PAL.deri, PAL.deriSh, 8, 0); ctx.restore();
      ctx.scale(-1, 1); kisi({ kim: 'romen', x: 0, y: 0, s: .82, t, otur: 'at', ...kol }); } });
}
function c22(lt, dur, t) {
  const w = a3_w(lt, t), c = camGlide(lt / dur, { x: 990, y: 548, s: 1.0 }, { x: 925, y: 520, s: 1.075 }), yk = eio((lt - w(71) + .22) / .34), fz = lt * 5.6 + .6;
  cam(c, () => {
    bozkir(c, t, 'gunduz', { ufuk: 760, gx: 1500, gy: 170, gr: 74, daglar: [[60, 820, 270, 60], [660, 900, 360, -40], [1300, 860, 300, 40], [1860, 900, 380, -50]] });
    para(c, .62, () => { a3_tozBant(-500, 2500, 772, 60, t, 4, '#d9c3a0', .8, -16); a3_sira(-300, 2400, 842, 132, t, 3, .42); a3_tozBant(-500, 2500, 848, 30, t, 9, '#cdb988', .9, -26); });
    para(c, .8, () => { for (const [x, wd, h, f] of [[1330, 190, 700, 1], [1780, 220, 640, 2.4], [660, 150, 520, 3.7]]) { const yy = 1010 - Math.abs(Math.sin(lt * 5 + f)) * 7; cel(P_rr(x - 6, yy - h, 12, h, 4), PAL.ahsap, PAL.ahsapSh, 4, 0); ink(P_ell(x, yy - h - 4, 11, 11), PAL.altin, { lw: 3 }); sancak(x + 6, yy - h + 14, wd, t + f, { col: f === 2.4 ? '#c99531' : PAL.mor, sh: f === 2.4 ? '#96691c' : PAL.morSh, desen: false }); a3_hac(x + 6 + wd * .36, yy - h + 14 + wd * .31 + Math.sin((t + f) * 4.2 - 2.4) * wd * .02, wd * .19, f === 2.4 ? PAL.mor : PAL.altin, wd * .055); } });
    para(c, .86, () => { a3_bizansli(1800, 1130, .74, t, 1, { yuru: lt * 5.4 }); a3_bizansli(1520, 1150, .76, t, 2, { yuru: lt * 5.4 + 1.7 }); a3_bizansli(392, 1180, .60, t, 4, { yuru: lt * 5.4 + 2.6 }); });
    a3_tozBant(-200, 2200, 1075, 62, t, 6, A3.toz, .75, -46);
    a3_romenAt(1120 - lt * 26, 1215, .96, t, fz, { kas: .75, fx: -.75, bak: [-.9, -.05], egik: -.03 + .05 * yk, agiz: 'duz', pelerin: .95, kolSol: kolHedef(-1, -196, 470), kolSag: { ab: lerp(.62, 1.75, yk), bend: lerp(1.75, .72, yk), esya: kilicEl(330) } });
    if (yk > .8) parilti(1592 - lt * 26, 50, 74, (lt - w(71) - .1) / .4);
    a3_tozBant(-200, 2200, 1096, 74, t, 7, '#f3e4c2', .92, -70);
  });
  etiket('ROMEN DİYOJEN', 'Bizans imparatoru', 330, 200, pop(lt, w(69) - .06), { size: 54 });
  specks(5, 34, t, 'dust', { wind: -40, size: 3 }); finish(t);
}

// ── c23 : iki yuz bin kisi. Gercek perspektif: kamera yukseldikce siralar ufka kadar acilir ──
const a3_renkler = {};
function a3_tint(hexc, k) { const q = Math.round(k * 16), key = hexc + q; return a3_renkler[key] || (a3_renkler[key] = mixc(hexc, '#dcc9ab', q / 16)); }
// tek asker, h boyunda, (x,y) taban. pus 0…1
function a3_er(x, y, h, i, pus, t, seed) {
  const q = k => hash(seed * 13.7 + i * 2.9 + k), T = col => a3_tint(col, pus), ol = a3_tint(OL, pus * .8), b = -Math.abs(Math.sin(t * 5.2 + (i % 2) * 1.57 + seed)) * h * .018, X = v => x + v * h, Y = v => y + b - v * h; x += (q(1) - .5) * h * .07;
  const lw = clamp(h * .017, .8, 4), mor = q(2) > .42, st = () => { ctx.strokeStyle = ol; ctx.lineWidth = lw; ctx.lineJoin = 'round'; ctx.stroke(); };
  if (q(3) > .3) { ctx.fillStyle = ol; ctx.fillRect(X(.235) - h * .018, Y(1.62), h * .036, h * 1.62); if (h > 60) { ctx.fillStyle = T(PAL.ahsap); ctx.fillRect(X(.235) - h * .018 + lw * .8, Y(1.6), h * .036 - lw * 1.6, h * 1.6); } ctx.fillStyle = T(PAL.celikHi); poly([[X(.235) - h * .034, Y(1.58)], [X(.235), Y(1.75)], [X(.235) + h * .034, Y(1.58)]]); ctx.fill(); st(); }
  smooth([[X(-.2), Y(.62)], [X(-.1), Y(.7)], [X(.1), Y(.7)], [X(.2), Y(.62)], [X(.23), Y(.3)], [X(.2), Y(0)], [X(-.2), Y(0)], [X(-.23), Y(.3)]], true, .4); ctx.fillStyle = T(mor ? A3.bordo[0] : A3.mor[0]); ctx.fill(); st();
  ctx.fillStyle = T('#a5813c'); ctx.beginPath(); ctx.ellipse(X(0), Y(.74), h * .125, h * .12, 0, 0, TAU); ctx.fill(); st();
  ctx.fillStyle = T(PAL.tenA); ctx.beginPath(); ctx.ellipse(X(0), Y(.79), h * .083, h * .105, 0, 0, TAU); ctx.fill(); st();
  if (h > 70) { ctx.fillStyle = ol; for (const sg of [-1, 1]) { ctx.beginPath(); ctx.ellipse(X(sg * .033 - .018), Y(.8), h * .011, h * .014, 0, 0, TAU); ctx.fill(); ctx.fillRect(X(sg * .036 - .036), Y(.835), h * .036, h * .009); } ctx.fillRect(X(-.045), Y(.735), h * .045, h * .008); }
  ctx.fillStyle = T('#b3263b'); ctx.beginPath(); ctx.ellipse(X(.03), Y(1.0), h * .066, h * .048, -.3, 0, TAU); ctx.fill(); st();
  ctx.fillStyle = T('#d9b257'); ctx.beginPath(); ctx.ellipse(X(0), Y(.845), h * .108, h * .125, 0, Math.PI, 0); ctx.closePath(); ctx.fill(); st(); ctx.fillStyle = T('#f0d182'); ctx.fillRect(X(-.115), Y(.86), h * .23, h * .032); if (h > 60) { ctx.strokeStyle = ol; ctx.lineWidth = lw; ctx.strokeRect(X(-.115), Y(.86), h * .23, h * .032); }
  smooth([[X(-.24), Y(.56)], [X(-.05), Y(.6)], [X(.13), Y(.56)], [X(.12), Y(.36)], [X(-.05), Y(.1)], [X(-.23), Y(.36)]], true, .5); ctx.fillStyle = T(mor ? A3.mor[0] : '#a33244'); ctx.fill(); st();
  if (h > 26) a3_hac(X(-.055), Y(.37), h * .13, T(PAL.altin), Math.max(1.4, h * .028));
}
function a3_sira(x0, x1, y, h, t, seed, pus, ara = .5) { const st = h * ara, hz = 34, i0 = Math.floor((x0 + hz * t) / st), i1 = Math.ceil((x1 + hz * t) / st); for (let i = i0; i <= i1; i++) a3_er(i * st - hz * t, y, h, i, pus, t, seed); }
// uzak sira: tek seferde toplu yollar
function a3_uzakSira(y, h, st, off, r, pus, t, ky = 0) { // ky: kac asker boyu kaydi (kimlikler yurudukce sabit kalsin)
  const i0 = Math.floor((-80 - off) / st), i1 = Math.ceil((W + 80 - off) / st), xx = i => i * st + off + (hash((i + ky) * 1.7 + r) - .5) * h * .1, yy = i => y - (hash((i + ky) * 2.3 + r) * .06 + Math.abs(Math.sin(t * 5 + ((i + ky) % 2) * 1.57 + r)) * .03) * h;
  ctx.fillStyle = a3_tint(OL, .25 + pus * .75); ctx.beginPath(); for (let i = i0; i <= i1; i++) if (hash((i + ky) * 3.3 + r) > .35) ctx.rect(xx(i) + h * .22, yy(i) - h * 1.6, Math.max(.8, h * .035), h * 1.4); ctx.fill();
  for (const [m, col] of [[0, A3.mor[0]], [1, '#93303f']]) { ctx.fillStyle = a3_tint(col, pus); ctx.beginPath(); for (let i = i0; i <= i1; i++) if ((hash((i + ky) * 5.1 + r) > .5 ? 1 : 0) === m) { const x = xx(i), q = yy(i); ctx.moveTo(x - h * .25, y + 2); ctx.lineTo(x - h * .23, q - h * .6); ctx.lineTo(x, q - h * .74); ctx.lineTo(x + h * .23, q - h * .6); ctx.lineTo(x + h * .25, y + 2); } ctx.fill(); }
  ctx.strokeStyle = a3_tint(OL, .35 + pus * .65); ctx.lineWidth = Math.max(.7, h * .03); ctx.beginPath(); for (let i = i0; i <= i1; i++) { const x = xx(i) + h * .24; ctx.moveTo(x, yy(i) - h * .58); ctx.lineTo(x, y); } ctx.stroke();
  ctx.fillStyle = a3_tint('#e0b956', pus); ctx.beginPath(); for (let i = i0; i <= i1; i++) { const x = xx(i), q = yy(i) - h * .84; ctx.moveTo(x + h * .13, q); ctx.arc(x, q, h * .13, 0, TAU); } ctx.fill();
}
function a3_sayi(v, x, y, sz, k, fill) {
  const s = String(Math.round(v)).replace(/\B(?=(\d{3})+(?!\d))/g, '.'); ctx.save(); ctx.font = `900 ${sz}px Round`; const wd = ctx.measureText('0').width * 1.0, wn = wd * .5, L = [...s], tw = L.reduce((a, ch) => a + (ch === '.' ? wn : wd), 0);
  ctx.translate(x, y); ctx.rotate(-2 * D2R); ctx.scale(k, k); for (const pass of [0, 1, 2]) { let px = -tw / 2; for (const ch of L) { const cw = ch === '.' ? wn : wd, cx = px + cw / 2; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round'; if (pass < 2) { ctx.strokeStyle = pass ? OL : 'rgba(0,0,0,.35)'; ctx.lineWidth = sz * .17; ctx.strokeText(ch, cx, pass ? 0 : sz * .07); } else { ctx.fillStyle = fill; ctx.fillText(ch, cx, 0); } px += cw; } }
  ctx.restore();
}
function c23(lt, dur, t) {
  const w = a3_w(lt, t), k = lt / dur, e = eio(clamp((lt + .25) / (dur + .5))), Hc = lerp(2.7, 6.4, e), hy = lerp(432, 372, e), f = 1150, c = camGlide(k, { x: 960, y: 540, s: 1.0 }, { x: 990, y: 536, s: 1.03 });
  cam(c, () => {
    gok(c, t, 'gunduz', { gx: 1560, gy: 150, gr: 56 });
    para(c, .3, () => { for (const [x, wd, h, l] of [[60, 900, 210, 60], [700, 1000, 270, -40], [1420, 940, 230, 60], [2000, 900, 260, -40]]) mountain(x, hy + 12, wd, h, '#a3a4b4', '#bcbcc8', { lean: l, snow: '#eceaf0' }); });
    ctx.fillStyle = '#dcc9ab'; ctx.fillRect(-200, hy, W + 400, H); a3_tozBant(-200, W + 200, hy + 4, 46, t, 3, '#e6d5b6', 1, -12);
    const Z = []; for (let z = 1.75; z < 150; z += Math.max(.98, z * .075)) Z.push(z);
    for (let r = Z.length - 1; r >= 0; r--) { const z = Z[r], h = f / z, y = hy + f * Hc / z; if (y - h * 1.8 > H + 60) continue; const pus = clamp(Math.pow((z - 5) / 80, .62)) * .86 || 0, sp = .6 * h, yol = (t * .55 + 30 + hash(r * 1.9) * .6) * h, off = 960 - yol % sp, kay = Math.floor(yol / sp);
      if (r % 4 === 2 && z > 4) for (let j = -9; j <= 9; j++) { const bx = 960 + (j * 5.4 + hash(r * 3 + j) * 3 - lt * .55) * h; if (bx < -200 || bx > W + 200) continue; const by = y - h * 2.35, bw = h * 1.05, al = (j + r) % 3 === 0; ctx.fillStyle = a3_tint(OL, pus); ctx.fillRect(bx - h * .02, by, h * .04, h * 2.2); if (h > 24) { sancak(bx, by, bw, t + j + r, { col: a3_tint(al ? '#d39f36' : PAL.mor, pus), sh: a3_tint(al ? '#9d701f' : PAL.morSh, pus), desen: false }); a3_hac(bx + bw * .36, by + bw * .31, bw * .18, a3_tint(al ? PAL.mor : PAL.altin, pus), Math.max(1.4, bw * .06)); } else { ctx.fillStyle = a3_tint(al ? '#d39f36' : PAL.mor, pus); ctx.fillRect(bx, by, bw, bw * .6); } }
      if (h > 40) { const i0 = Math.floor((-120 - off) / sp), i1 = Math.ceil((W + 120 - off) / sp); for (let i = i0; i <= i1; i++) a3_er(i * sp + off, y, h, i + kay, pus, t, r); } else a3_uzakSira(y, h, sp, off, r, pus, t, kay);
      if (r % 5 === 0 && z > 7) a3_tozBant(-200, W + 200, y + h * .12, h * .5, t, r, '#eadabb', .5, -20); }
  });
  const v = 200000 * Math.pow(ss(.02, 1.86, lt), 1.15), kn = pop(lt, 1.84, .3), pls = 1 + .07 * Math.sin(Math.PI * kn) * (1 - kn * .3);
  a3_sayi(v, 960, 196, lerp(196, 232, ss(0, 1.8, lt)), pls, '#ffd45e');
  const ka = pop(lt, w(73) - .04); if (ka > 0) yazi("(kaynak: İbnü'l-Esîr)", 960, 356, ka, { size: 50, rest: -2, tilt: 0 });
  specks(8, 30, t, 'dust', { wind: -30 }); finish(t);
}

// ── c24 : sende on bes bin ──────────────────────────────────────────────────────────────────
function c24(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 985, y: 552, s: 1.0 }, { x: 955, y: 560, s: 1.045 }), dik = eio((lt - .22) / .28), dy = -(1 - dik) * 46;
  cam(c, () => {
    bozkir(c, t, 'gunduz', { ufuk: 880, gx: 1560, gy: 210, gr: 70, seed: 4, daglar: [[60, 760, 270, 40], [560, 860, 380, -60], [1240, 900, 420, 50], [1860, 900, 340, -30]] });
    para(c, .7, () => { yurt(1500, 936, .34, t, 1); yurt(1722, 950, .4, t, 2); yurt(150, 944, .36, t, 3); });
    para(c, .95, () => { const kn = [[-300, 1330], [-280, 1090], [60, 1058], [330, 960], [560, 806], [760, 752], [960, 746], [1130, 800], [1330, 952], [1560, 1050], [1960, 1080], [2300, 1090], [2300, 1330]], tepe = P_smooth(kn, .5); cel(tepe, '#a9a559', '#807c3d', 36, 22, { shade: () => { ctx.fillStyle = 'rgba(214,206,128,.35)'; smooth([[900, 752], [1120, 800], [1320, 952], [1500, 1040], [1300, 1060], [1080, 940], [960, 820]], true, .5); ctx.fill(); } });
      for (let i = 0; i < 46; i++) { const x = 330 + hash(i) * 1130, y = 900 + hash(i + 50) * 190, s = .9 + hash(i + 9), sw = Math.sin(t * 2 + x * .01) * 7; if (y < 760 + Math.pow(Math.abs(x - 880) / 420, 2) * 180) continue; for (const d of [-8, 0, 8]) taper([[x + d * .5, y], [x + d + sw * .5, y - 15 * s], [x + d * 1.6 + sw, y - 28 * s]], 6, '#77733a', [.02, .6]); }
      const zem = x => 762 + Math.pow(Math.abs(x - 880) / 330, 2) * 34;
      for (let r = 0; r < 3; r++) for (let i = 0; i < 5; i++) { const x = 590 + i * 74 + r * 20 - 30, y = zem(x) - 14 + r * 30, ince = r === 2 && i === 0, hp = -Math.abs(Math.sin(clamp((lt - .5 - i * .03) / .3) * Math.PI)) * 9, G = ince ? .62 : 1; golge(x, y, 34, .22);
        kisi({ kim: ince ? 'celimsiz' : 'asker', x, y: y + hp, s: .22, t, faz: i * 2 + r, fx: .5, bak: [.7, 0], kas: ince ? -.6 : .7, renk: ince ? undefined : [['#7d5a3c', '#5b3f28'], ['#8a4436', '#642c22'], ['#56685a', '#3b4a40']][r], egik: ince ? .1 * Math.sin(t * 3) : 0, kolSag: kolHedef(1, ince ? 188 : 232, 308, { G, ters: true }), kolSol: kolHedef(-1, ince ? -20 : -40, 420, { G }), arka: () => a3_dikMizrak(ince ? 188 : 232, ince ? -560 : -260, 960, 18) }); }
      // Alparslan onde, sancagi tepeye dikiyor
      const ax = 1020, ay = zem(1020) + 16; golge(ax, ay, 66, .28); cel(P_rr(ax + 80, ay - 500 + dy, 10, 504, 4), PAL.ahsap, PAL.ahsapSh, 3, 0); ink(P_ell(ax + 85, ay - 504 + dy, 9, 9), PAL.altin, { lw: 3 }); sancak(ax + 78, ay - 490 + dy, 150, t, { yon: -1, col: PAL.kizil, sh: PAL.kizilSh, desen: false }); yayOk(ax + 78 - 54, ay - 443 + dy + Math.sin(t * 4.2 - 2.4) * 4, 27);
      kisi({ kim: 'alp', x: ax, y: ay, s: .32, t, fx: .7, bak: [.9, 0], kas: .8, egik: .04, pelerin: .9, kolSag: kolHedef(1, 266, lerp(270, 400, dik)), kolSol: kolHedef(-1, -165, 440) }); toz(ax + 85, ay + 4, 80, (lt - .48) / .5); });
  });
  bulanik(7, () => { for (const [x, h, r] of [[110, 400, .05], [230, 270, -.04], [1815, 330, -.06]]) { ctx.save(); ctx.translate(x, 1120); ctx.rotate(r + Math.sin(t * 1.6 + x) * .02); for (const d of [-60, -24, 10, 48]) taper([[d * .4, 0], [d, -h * .5], [d * 2 + 20, -h * (.8 + hash(d + x) * .3)]], 34, '#5f5a2c', [.02, .7]); ctx.restore(); } });
  yazi('15.000', 1366, 540, pop(lt, .2), { size: 66, rest: -2 }); yazi('(hepsi bu)', 1369, 612, pop(lt, .3), { size: 46, rest: -2 });
  specks(3, 26, t, 'dust', { wind: 26 }); finish(t);
}

// ── c25 : celimsiz asker, ruzgarda bayrak gibi ──────────────────────────────────────────────
function a3_ruzgar(t, a, n = 7, seed = 1) { ctx.save(); ctx.lineCap = 'round'; for (let i = 0; i < n; i++) { const q = k => hash(seed * 7 + i * 3.7 + k), L = 300 + q(1) * 320, x = W + 400 - ((q(2) * 2700 + t * (1500 + q(3) * 700)) % 2900), y = 120 + (i + q(4)) / n * 800; ctx.strokeStyle = `rgba(255,255,255,${a * (.35 + .4 * q(5))})`; ctx.lineWidth = 4 + q(6) * 4; ctx.beginPath(); ctx.moveTo(x, y); ctx.bezierCurveTo(x + L * .35, y - 26, x + L * .6, y + 24, x + L, y - 6); if (i % 3 === 0) ctx.arc(x + L, y - 30, 24, Math.PI / 2, -Math.PI * .8, true); ctx.stroke(); } ctx.restore(); }
function c25(lt, dur, t) {
  const w = a3_w(lt, t), c = camGlide(lt / dur, { x: 940, y: 540, s: 1.0 }, { x: 985, y: 528, s: 1.05 }), vur = w(85), u = eio((lt - vur + .06) / .34) * (1 - ss(w(87) - .1, w(87) + .14, lt)), don = u, zem = 1004, S = .9, sb = S * .84;
  const sal = Math.sin(lt * 13) * .07 * u, th = (1 - u) * (-.13 + .035 * Math.sin(lt * 9)) + u * 1.02 + sal, egb = -(.075 + .03 * u + .016 * Math.sin(lt * 9 + .6) * (1 - u) + .012 * Math.sin(lt * 7) * u), px = 1050, uz = 868, m = k => [px + Math.sin(egb) * uz * k * 1.0 - 60 * u * k * k, zem - uz * k]; // mizrak ekseni
  const kav = .575, g = m(kav), h = [lerp(206, 301, u), lerp(326, -14, u)], R = (x, y) => [Math.cos(th) * x - Math.sin(th) * y, Math.sin(th) * x + Math.cos(th) * y], q = R(h[0] * sb, (h[1] - 1000) * sb), inis = clamp((lt - w(87) - .12) / .4);
  cam(c, () => {
    bozkir(c, t, 'gunduz', { ufuk: 742, gx: 1235, gy: 170, cadir: 4, seed: 9, daglar: [[180, 860, 300, 40], [860, 900, 250, -60], [1500, 900, 340, 50]] });
    for (let i = 0; i < 34; i++) { const x = hash(i + 3) * 2100 - 90, y = 850 + hash(i + 30) * 230, s = (y - 700) / 180, r = -(10 + 26 * u + 5 * Math.sin(t * 9 + i)) * s; for (const d of [-7, 0, 7]) taper([[x + d * s * .5, y], [x + d * s * .8 + r * .4, y - 16 * s], [x + d * s + r, y - 27 * s]], 6 * s, '#857838', [.02, .6]); }
    // saglam duran iki arkadas (ruzgar onlari etkilemiyor)
    for (const [x, s, f, r] of [[1796, .80, 5, ['#8a4436', '#642c22']], [1448, .83, 2, ['#56685a', '#3b4a40']]]) { golge(x, 1012, 110 * s); kisi({ kim: 'asker', x, y: 1012, s, t, faz: f, renk: r, fx: -.7, bak: [-.95, u > .4 ? -.05 : .1], kas: f === 2 ? lerp(.3, -.5, u) : .3, saskin: f === 2 && u > .5, egik: -.05, agiz: 'duz', kolSag: kolHedef(1, 236, 306, { ters: true }), kolSol: f === 2 ? kolHedef(-1, -165, 430) : kolHedef(-1, -40, 400), arka: () => a3_dikMizrak(236, -190, 985) }); }
    golge(lerp(g[0] - q[0], g[0] - 320, u), zem + 8, lerp(100, 190, u), lerp(.3, .16, u)); golge(px, zem + 6, 40, .3);
    // dev mizrak
    const M = []; for (let i = 0; i <= 14; i++) M.push(m(i / 14)); line(M, 25, OL); line(M, 17, PAL.ahsap); line(M.map(p => [p[0] - 4, p[1]]), 5, PAL.ahsapSh);
    const tp = m(1), ta = Math.atan2(tp[1] - m(.93)[1], tp[0] - m(.93)[0]); ctx.save(); ctx.translate(tp[0], tp[1]); ctx.rotate(ta + Math.PI / 2); cel(P_poly([[-26, 6], [0, -104], [26, 6], [0, 24]]), PAL.celikHi, PAL.celikSh, 9, 0); cel(P_rr(-15, 8, 30, 20, 5), PAL.altin, PAL.altinSh, 5, 0); for (const d of [-1, 1]) taper([[0, 30], [-40 - 30 * u, 44 + d * 8 + Math.sin(t * 11 + d) * 8], [-86 - 40 * u, 40 + d * 16 + Math.sin(t * 11 + d + 1) * 14]], 15, PAL.turkuaz, [.05, .5]); ctx.restore();
    const kolB = u > .02 ? { ab: lerp(kolHedef(-1, 170, 420, { G: .62 }).ab, 1.0 + Math.sin(lt * 17) * .22, clamp(u * 1.5)), bend: lerp(kolHedef(-1, 170, 420, { G: .62 }).bend, -.3 + Math.cos(lt * 15) * .28, clamp(u * 1.5)) } : kolHedef(-1, 176, 420, { G: .62 });
    a3_kaskli({ kim: 'celimsiz', x: g[0] - q[0], y: g[1] - q[1], s: S, t, don: th, yuru: u > .05 ? lt * 21 : Math.PI, fx: .5, egik: -.10 * u + .05, kas: -.9, agiz: u > .25 ? 'acik' : 'uzgun', kolSag: kolHedef(1, h[0], h[1], { G: .62, ters: true }), kolSol: { ...kolB, el: u > .2 ? 'avuc' : 'yumruk' } }, 26 - 4 * u + 5 * Math.sin(Math.PI * inis), -.05 - .06 * u);
    toz(g[0] - q[0], zem + 6, 150, inis); toz(m(0)[0] - 110, zem + 4, 110, (lt - vur) / .4);
    a3_ruzgar(lt + 3, .25 + .75 * u, 8, 2);
  });
  etiket('ÇELİMSİZ ASKER', 'rüzgârda uçmasın', 330, 134, pop(lt, vur - .02), { size: 56 });
  specks(12, 34, t, 'dust', { wind: -60 - 0, size: 3.2 }); finish(t);
}

// ── c26 : vezirin dalga geciyor ─────────────────────────────────────────────────────────────
function a3_oba(c, t, v = 0) { // gunduz ordugah: yurtlar + sancaklar (v 1: karsi taraftan bakis)
  if (v) { bozkir(c, t, 'gunduz', { ufuk: 610, gx: 1030, gy: 130, gr: 58, seed: 12, daglar: [[200, 900, 330, -50], [980, 820, 230, 40], [1640, 980, 390, 30]] }); para(c, .7, () => { yurt(620, 712, .5, t, 2); yurt(1010, 740, .55, t, 5); yurt(1640, 905, 1.3, t, 1);  ordu(-200, 560, 800, 190, t, { col: '#7d6a58', seed: 4 }); }); return; }
  bozkir(c, t, 'gunduz', { ufuk: 700, gx: 1500, gy: 170, seed: 6 }); para(c, .7, () => { yurt(260, 850, .95, t, 1); yurt(1180, 800, .62, t, 2); yurt(1740, 860, .85, t, 3); for (const [x, h] of [[620, 560], [1460, 520]]) { cel(P_rr(x - 7, 860 - h, 14, h, 4), PAL.ahsap, PAL.ahsapSh, 4, 0); sancak(x, 870 - h, 210, t + x, {}); } });
}
function c26(lt, dur, t) {
  const w = a3_w(lt, t), c = camGlide(lt / dur, { x: 930, y: 540, s: 1.0 }, { x: 985, y: 530, s: 1.05 }), gu = ss(w(89) - .16, w(89) + .1, lt), hh = Math.abs(Math.sin(lt * 15)) * gu, isr = eio((lt - .1) / .34);
  bulanik(6, () => cam(c, () => { a3_oba(c, t); }));
  cam(c, () => {
    // hedef: celimsiz asker, uzakta, mizraga tutunmus
    golge(1620, 1000, 90); a3_kaskli({ kim: 'celimsiz', x: 1620, y: 1000, s: .66, t, fx: -.4, bak: [-.7, .1], kas: -1, agiz: 'uzgun', egik: -.12 - .04 * gu, don: .05 + Math.sin(lt * 4) * .02, kolSag: kolHedef(1, 196, 312, { G: .62, ters: true }), kolSol: kolHedef(-1, 170, 418, { G: .62 }), arka: () => a3_dikMizrak(196, -560, 985, 19) }, 16, -.05);
    const S = 1.52, kr = { ab: lerp(.5, 1.36, isr), bend: lerp(.9, .16, isr) - .05 * hh, el: 'isaret' };
    kisi({ kim: 'nizam', x: 690, y: 1755 - hh * 16, s: S, t, don: -.03 - .05 * gu, egik: .05 - .17 * gu + .03 * hh, fx: .55, bak: [.9, .1], kas: lerp(.2, -.7, gu), on: () => { if (gu > .5) a3_gulGoz('nizam', { t, egik: .05 - .17 * gu + .03 * hh, fx: .55 }); }, agiz: gu > .15 ? 'acik' : 'sirit', ac: gu > .15 ? .75 + .6 * hh : 0, kolSag: kr, kolSol: { ...kolHedef(-1, -14, 432 - 8 * hh), el: 'avuc' } });
  });
  etiket('NİZÂMÜLMÜLK', 'vezirin', 1290, 190, pop(lt, .16), { size: 62 });
  specks(4, 26, t, 'dust'); finish(t);
}

// kitin sadagi + iki etiketi de solda (kit ikinci etiketi hep saga, askinin ustune koyar)
function a3_sadakSol(x, y, s, t, L, eg) {
  const don = fn => { ctx.save(); ctx.translate(x, y); ctx.rotate(eg + Math.sin(t * 1.2) * .012); olcek(s, fn); ctx.restore(); };
  don(() => L.forEach((a, i) => { if (a.k <= 0) return; ctx.save(); ctx.translate((i - .5) * 62, 60 + lerp(-420, 0, eback(clamp(a.k)))); ctx.rotate((i - .5) * .3); ctx.globalAlpha *= clamp(a.k * 4); cel(P_rr(-5, -250, 10, 330, 4), PAL.ahsapHi, PAL.ahsap, 3, 0, { lw: 3.2 }); for (const sg of [-1, 1]) cel(P_poly([[sg * 4, -244], [sg * 26, -262], [sg * 26, -196], [sg * 4, -170]]), i ? PAL.altin : PAL.turkuaz, i ? PAL.altinSh : PAL.turkuazSh, 5, 0, { lw: 3.2 }); ctx.restore(); }));
  sadak(x, y, s, t, [], { eg });
  don(() => L.forEach((a, i) => { const q = clamp(a.k * 1.4 - .4); if (q <= 0) return; const w = a.w, h = 108, ux = a.px + w * .45;
    line([[(i - .5) * 62 + (i ? 14 : -14), -128 - (i ? 0 : 40)], [(ux - 20) / 2, a.py + 44], [ux, a.py]], 5, '#7a4a2c'); ctx.save(); ctx.translate(a.px, a.py); ctx.rotate(a.eg + Math.sin(t * 1.7 + i) * .012); const e = lerp(.5, 1, eback(q)); ctx.scale(e, e);
    cel(P_rr(-w / 2, -h / 2, w, h, 14), PAL.paper, PAL.paperSh, 0, -10); ink(P_ell(w * .45, 0, 9, 9), '#7a4a2c', { lw: 3 }); txt(a.ad, -14, 2, { font: `900 ${a.fs}px Round`, fill: OL }); ctx.restore(); }));
}
// ── c27 : "Belki imparatoru bu yakalar!" ────────────────────────────────────────────────────
function c27(lt, dur, t) {
  const w = a3_w(lt, t), c = camGlide(lt / dur, { x: 960, y: 546, s: 1.0 }, { x: 930, y: 534, s: 1.05 }), it = eio((lt - .34) / .34), yut = clamp((lt - 1.02) / .34), hh = Math.abs(Math.sin(lt * 14)) * (1 - ss(1.1, 1.42, lt)), gel = eback(clamp((lt - .84) / .36));
  bulanik(6, () => cam(c, () => { a3_oba(c, t, 1); }));
  cam(c, () => {
    para(c, .85, () => kisi({ kim: 'nizam', x: 290, y: 1440 - hh * 10, s: 1.08, t, egik: .02 - .08 * hh, fx: .6, bak: [.95, .1], kas: -.5, kirp: 0, agiz: lt < 1.42 ? 'acik' : 'sirit', ac: lt < 1.42 ? .4 + .55 * hh : 0, on: () => { if (lt < 1.42) a3_gulGoz('nizam', { t, egik: .02 - .08 * hh, fx: .6 }); }, kolSag: { ab: 1.12, bend: .5 - .1 * hh, el: 'avuc' }, kolSol: { ...kolHedef(-1, -20, 430), el: 'avuc' } }));
    const eg7 = .05 - .07 * it, S = 1.72, G = .62, bx = 830, by = 1890;
    a3_kaskli({ kim: 'celimsiz', x: bx, y: by, s: S, t, fx: lerp(lerp(-.3, .05, ss(.8, 1, lt)), .5, ss(1.46, 1.66, lt)), bak: [lerp(lerp(-.9, 0, ss(.72, .92, lt)), .95, ss(1.44, 1.6, lt)), lerp(.05, -.35, ss(1.44, 1.6, lt))], kas: -1, saskin: it > .5, agiz: yut > 0 && yut < 1 ? 'duz' : 'uzgun', egik: eg7, don: Math.sin(lt * 9) * .006, kirp: yut > .2 && yut < .8 ? .55 : kirp(t, 4) * 0,
      arka: () => a3_dikMizrak(206, -700, 985, 21), kolSag: kolHedef(1, 206, 268, { G, ters: true }), kolSol: { ...kolHedef(-1, lerp(-122, -116, it), lerp(118, 62, it), { G, ters: true }), el: 'yumruk' },
      on: () => { const gy = 199 + 17 * (yut <= 0 ? 0 : yut < .3 ? -.5 * Math.sin(yut / .3 * Math.PI / 2) : lerp(-.5, 1, eio((yut - .3) / .4)) * (yut > .7 ? 1 - eio((yut - .7) / .3) : 1)); ctx.fillStyle = KISI.celimsiz.ten[1]; ctx.beginPath(); ctx.ellipse(1, gy + 4, 12, 9, 0, 0, TAU); ctx.fill(); ctx.fillStyle = KISI.celimsiz.ten[0]; ctx.beginPath(); ctx.ellipse(3, gy, 11, 8, 0, 0, TAU); ctx.fill(); line([[-9, gy + 3], [1, gy + 11], [12, gy + 3]], 3, rgba(OL, .75));
        a3_basta('celimsiz', { t, egik: eg7 }, () => { const k = (lt * .9 + .2) % 1, y = 96 + k * 58; ctx.globalAlpha *= 1 - ss(.75, 1, k); ink(P_smooth([[63, y - 14], [71, y + 3], [63, y + 11], [55, y + 3]], .5), '#a9dcf0', { lw: 2.6 }); }); } }, lerp(27, 0, it), .06 * (1 - it));
  });
  balon(['Belki imparatoru', 'bu yakalar!'], 548, 114, 404, 430, pop(lt, .06), { size: 53 });
  if (lt > .82) a3_sadakSol(1800 + (1 - gel) * 620, 560, .8, t, [{ ad: 'OKUN HİÇ ŞAŞMAZ', k: 1, px: -436, py: -268, fs: 56, w: 632, eg: -.03 }, { ad: 'ÇELİMSİZ ASKER', k: clamp((lt - .95) / .26), px: -426, py: -132, fs: 56, w: 590, eg: .02 }], .02 + (1 - gel) * .2);
  specks(6, 24, t, 'dust'); finish(t);
}

// Beyazlar icinde Alparslan: ak bork, cubbenin ONUNDE iki orgu, turkuaz tirazlar, kizil ic yaka. Kitin orguleri kollarin arkasinda kaldigi icin
// cizim suresince kapatilir (KISI.alp.orgu), burada `on` kancasinda one cizilir.
function a3_beyazAlp(o) {
  const og = KISI.alp.orgu, t = o.t; KISI.alp.orgu = false;
  try { kisi({ kim: 'alp', giy: 'beyaz', kask: 'akbork', renk: ['#f6f1e6', '#d3c8b6'], ...o, on: A => {
    for (const K of [A.AL, A.AR]) { const a = kAt(K.S, K.E, .52), b = kAt(K.S, K.E, .70); cel(P_seg(a, b, 84, 80, 5), PAL.turkuaz, PAL.turkuazSh, 10, 0, { lw: 3.4 }); for (const f of [.555, .665]) { const q = kAt(K.S, K.E, f), n = [-K.d1[1] * 37, K.d1[0] * 37]; line([[q[0] - n[0], q[1] - n[1]], [q[0] + n[0], q[1] + n[1]]], 5, PAL.altinHi, false); } }
    cel(P_poly([[-26, 221], [32, 221], [5, 274]]), PAL.kizil, PAL.kizilSh, 8, 0, { lw: 3.4 }); line([[-26, 221], [5, 274], [32, 221]], 5, PAL.altin, false);
    const rz = Math.sin(t * 1.8) * 5; for (const sg of [-1, 1]) for (let i = 7; i >= 0; i--) { const y = 214 + i * 25, x = sg * (77 - i * 1.6) + rz * i * .2;
      if (i === 7) { cel(P_smooth([[x - 9, y - 6], [x + 9, y - 6], [x + 13, y + 32], [x, y + 26], [x - 13, y + 32]], .4), PAL.sac, '#120c0a', 4, 0, { lw: 3 }); cel(P_rr(x - 14, y - 15, 28, 19, 5), PAL.turkuaz, PAL.turkuazSh, 6, 0, { lw: 3.2 }); }
      else { cel(P_ell(x, y, 17 - i * .5, 16.5), PAL.sac, '#120c0a', 6, -3, { lw: 3 }); line([[x - 8, y - 8], [x, y + 2], [x + 8, y - 8]], 2.6, PAL.sacHi); } }
    if (o.on) o.on(A);
  } }); } finally { KISI.alp.orgu = og; }
}
// ── c28 : beyazlar ──────────────────────────────────────────────────────────────────────────
function c28(lt, dur, t) {
  const w = a3_w(lt, t), c = camGlide(lt / dur, { x: 1000, y: 530, s: 1.0 }, { x: 945, y: 512, s: 1.05 }), ck = eio((lt - .3) / .85), bk = ss(1.1, 1.6, lt), S = .9;
  cam(c, () => {
    bozkir(c, t, 'safak', { ufuk: 780, gx: 1180, gy: 520, gr: 92, seed: 3, daglar: [[40, 860, 300, 60], [700, 760, 210, -30], [1560, 900, 340, 40], [2050, 800, 260, -30]] });
    para(c, .55, () => { ordu(-200, 640, 800, 74, t, { col: '#7a5f62', sancak: '#a8463c', seed: 5, sancakAra: 7 }); ordu(1500, 2200, 800, 74, t, { col: '#7a5f62', sancak: '#a8463c', seed: 8, sancakAra: 7 }); });
    // cikarilan zirh: mizraga asili migfer, yaninda kalkan
    para(c, .95, () => { mizrak(250, 1010, 640, {}); ctx.save(); ctx.translate(250, 560); olcek(.98, () => kKask('selcuk', KISI.alp, t, 0, {})); ctx.restore(); golge(270, 1016, 120, .25); cel(P_ell(300, 892, 118, 122), PAL.kizil, PAL.kizilSh, 24, 0); ink(P_ell(300, 892, 88, 91), PAL.turkuazSh, { lw: 3.4 }); yayOk(300, 900, 48); ink(P_ell(300, 892, 118, 122), null); });
    golge(1528, 1018, 330, .24); at({ x: 1538, y: 1016, s: .87, t, yon: -1, faz: null, basEg: .09 + .035 * Math.sin(t * 1.5) });
    glow(1180, 520, 760, '#ffdf9a', .2);
    const kn = [44, 468], L = kolHedef(-1, lerp(8, -112, ck), lerp(438, 420, ck)), Rr = kolHedef(1, lerp(76, 200, ck), lerp(448, 424, ck)), serit = (F, sg) => { const n = [], sark = lerp(60, 8, ck); for (let i = 0; i <= 10; i++) { const k = i / 10; n.push([lerp(kn[0], F[0], k), lerp(kn[1], F[1], k) + Math.sin(Math.PI * k) * sark * .5]); } line(n, 25, OL); line(n, 17, '#cbbfa8'); const u = []; for (let i = 0; i <= 8; i++) { const k = i / 8; u.push([F[0] + sg * 6 * k + 34 * k + Math.sin(t * 5 - k * 4 + sg) * 12 * k, F[1] + 14 + k * 150]); } line(u, 24, OL); line(u, 16, '#d8cdb8'); };
    golge(722, 1027, 170, .3);
    a3_beyazAlp({ x: 722, y: 1022, s: S, t, pelerin: 1.1, kas: -.35, fx: lerp(.1, .55, bk), bak: [lerp(.15, .8, bk), lerp(.95, -.05, bk)], egik: lerp(.09, -.02, bk), kirp: lt > 1.02 && lt < 1.14 ? .8 : 0,
      kolSol: { ...L, esya: a3_eldenGovde(-1, L, 1, F => serit(F, -1)) }, kolSag: { ...Rr, esya: a3_eldenGovde(1, Rr, 1, F => serit(F, 1)) } });
  });
  etiket('26 AĞUSTOS 1071', 'cuma', 1530, 150, 1, { size: 54, tilt: 0, rest: 0, a: ss(.05, .3, lt) });
  specks(14, 40, t, 'dust', { wind: 34, col: '#fff0cf', size: 3 }); finish(t);
}

// ── c29 : "Olursem, kefenim bu olsun." ──────────────────────────────────────────────────────
function c29(lt, dur, t) {
  const w = a3_w(lt, t), c = camGlide(lt / dur, { x: 960, y: 560, s: 1.0 }, { x: 960, y: 540, s: 1.085 }), kl = ss(0, .55, lt), el = eio((lt - w(100) + .3) / .5), S = 1.8, soz = [[99, 1], [100, 1], [101, .7], [102, 1]].reduce((a, [i, g]) => { const k = (lt - w(i)) / (kelSon(i) - kel(i)); return k > 0 && k < 1 ? Math.max(a, g * Math.sin(Math.PI * k) * (.7 + .3 * Math.sin(lt * 30))) : a; }, 0);
  bulanik(9, () => cam(c, () => { gok(c, t, 'safak', { gx: 1330, gy: 430, gr: 120 }); para(c, .3, () => { for (const [x, wd, h] of [[120, 900, 300], [900, 900, 230], [1700, 1000, 340]]) mountain(x, 800, wd, h, '#8d86a8', '#b0a3bf', { snow: '#e8d9dc' }); }); para(c, .55, () => { ctx.fillStyle = '#a98a68'; ctx.fillRect(-400, 780, 2800, 700); ordu(-250, 2200, 900, 250, t, { col: '#5c4654', sancak: '#a03a32', seed: 3, sancakAra: 4 }); ordu(-300, 2300, 1120, 350, t, { col: '#43323e', sancak: '#8c2a26', seed: 11, sancakAra: 5 }); }); }));
  cam(c, () => {
    glow(1330, 430, 900, '#ffd890', .22);
    const R = kolHedef(1, lerp(40, 8, el), lerp(430, 312, el));
    a3_beyazAlp({ x: 940, y: 266 + 1000 * S, s: S, t, pelerin: .7, kas: lerp(-.75, -.4, kl), fx: 0, bak: [0, lerp(.8, 0, kl)], egik: lerp(.05, 0, kl), kirp: lt > .06 && lt < .2 ? .7 : 0, ac: soz * .34, kolSol: { ab: .2, bend: .02 }, kolSag: { ...R, el: 'yumruk' }, on: () => { if (el > .6) { ctx.globalAlpha *= ss(.6, 1, el); for (const [a, b, d] of [[[-18, 316], [-36, 336], [-42, 368]], [[-8, 332], [-18, 362], [-18, 398]], [[-20, 298], [-38, 302], [-54, 316]]]) line([a, b, d], 2.8, rgba(OL, .5)); } } });
  });
  specks(21, 34, t, 'dust', { wind: 26, col: '#fff0cf', size: 3.4 }); finish(t, { vig: .5 });
}

// ── c30, c31 : hilal ────────────────────────────────────────────────────────────────────────
const A3_C = [1010, 540];
function a3_suvari(x, y, s, yon, eg, t, i, hiz = 1) { // minyatur haritadaki gibi yandan atli; (x,y) orta nokta
  const at = [['#b5764a', '#875330'], ['#8a5533', '#643a20'], ['#e4d8c0', '#baa988']][Math.floor(hash(i * 3.7) * 3)], f = t * 15 * (.6 + .4 * hiz) + i * 1.9, hop = Math.sin(f) * 3.4, yl = '#24160f';
  ctx.save(); ctx.translate(x, y); ctx.scale(yon, 1); ctx.rotate(eg); olcek(s, () => { ctx.translate(0, 58);
    ctx.fillStyle = 'rgba(60,30,10,.24)'; ctx.beginPath(); ctx.ellipse(2, 2, 50, 7, 0, 0, TAU); ctx.fill();
    const bac = (bx, ph, col) => { const a = Math.sin(f + ph) * .85, k = [bx + Math.sin(a) * 20, -42 + Math.cos(a) * 19 + hop], b = Math.max(0, Math.cos(f + ph)) * 1.1, u = [k[0] + Math.sin(a - b) * 21, k[1] + Math.cos(a - b) * 21]; line([[bx, -44 + hop], k, u], 12, OL, false); line([[bx, -44 + hop], k, u], 7, col, false); };
    bac(-28, 2.2, at[1]); bac(30, .7, at[1]); ctx.translate(0, hop);
    taper([[-38, -62], [-54, -58], [-66, -44 + Math.sin(f) * 4], [-74, -34 + Math.sin(f) * 7]], 14, yl, [.1, .5]);
    cel(P_smooth([[28, -64], [44, -88], [56, -101], [63, -99], [80, -86], [82, -77], [72, -74], [60, -79], [53, -62], [42, -46]], .5), at[0], at[1], 4, -4, { lw: 3.4 }); ctx.fillStyle = OL; ctx.beginPath(); ctx.arc(64, -90, 2.4, 0, TAU); ctx.fill(); taper([[56, -105], [42, -94], [32, -78], [24, -64]], 12, yl, [.2, .3]);
    cel(P_smooth([[-42, -60], [-22, -68], [18, -64], [40, -68], [48, -52], [32, -38], [-8, -36], [-36, -40], [-48, -50]], .5), at[0], at[1], 4, -7, { lw: 3.4 });
    ctx.translate(0, -hop); bac(-34, 0, at[0]); bac(36, 3, at[0]); ctx.translate(0, hop);
    cel(P_smooth([[-18, -68], [16, -66], [18, -44], [-20, -44]], .2), PAL.kizil, PAL.kizilSh, 4, 0, { lw: 3 }); line([[2, -62], [12, -44], [6, -32]], 13, OL); line([[2, -62], [12, -44], [6, -32]], 8, PAL.turkuazSh);
    cel(P_smooth([[-13, -62], [11, -62], [15, -88], [7, -102], [-8, -102], [-16, -86]], .4), PAL.turkuaz, PAL.turkuazSh, 6, 0, { lw: 3.4 });
    line([[-46, -76], [86, -96]], 6.6, OL, false); line([[-46, -76], [86, -96]], 3, PAL.ahsapHi, false); ctx.fillStyle = PAL.celikHi; poly([[82, -102], [104, -99], [84, -90]]); ctx.fill(); ctx.strokeStyle = OL; ctx.lineWidth = 2.6 * LWK; ctx.stroke();
    line([[2, -94], [14, -82], [26, -87]], 13, OL); line([[2, -94], [14, -82], [26, -87]], 8, PAL.turkuazHi);
    cel(P_ell(1, -110, 9, 10), KISI.asker.ten[0], KISI.asker.ten[1], 3, 0, { lw: 3 }); ctx.fillStyle = OL; ctx.beginPath(); ctx.arc(6, -109, 1.8, 0, TAU); ctx.fill(); cel(P_smooth([[-11, -111], [13, -111], [8, -124], [2, -138], [-6, -125]], .25), PAL.celikHi, PAL.celikSh, 6, 0, { lw: 3 });
  }); ctx.restore();
}
// konum: u −1…1 (yukari…asagi), ac 0 duz hat → 1 hilal, kp 0 → 1 halka
let A3_RS = 288; // halkanin son yaricapi (c31 cizerken ayarlar)
function a3_hilalNokta(u, sr, ac, kp) { // sabit uzunluklu hat yay gibi bukulur
  const RS = A3_RS, fm = Math.max(.02, ac * lerp(1.80, Math.PI, kp)), L = lerp(lerp(395, 408 * 1.8, Math.pow(ac, 1.5)), RS * Math.PI, kp), R = L / fm, x0 = lerp(lerp(560, A3_C[0] - 415, ac), A3_C[0] - RS, kp), a = u * fm, rr = R + sr * 34; return [x0 + R - Math.cos(a) * rr, 540 + Math.sin(a) * rr];
}
function a3_harita(c, t, lt, o) { // o: ac, kp, mor (merkez x), sik (0…1), ok (ok cizimi), kar (disari karartma)
  // masa + parsomen
  ctx.fillStyle = '#4a2f1f'; ctx.fillRect(-500, -500, W + 1000, H + 1000); for (let i = -2; i < 9; i++) line([[-500, i * 170 + 30], [W + 500, i * 170 + 44]], 4, 'rgba(20,10,6,.5)', false);
  const kn = [], N = 60; for (let i = 0; i < N; i++) { const k = i / N * 4, e = Math.floor(k), f = k - e, j = (hash(i * 3.1) - .5) * 14; kn.push(e === 0 ? [lerp(56, 1864, f), 34 + j] : e === 1 ? [1864 + j, lerp(34, 1046, f)] : e === 2 ? [lerp(1864, 56, f), 1046 + j] : [56 + j, lerp(1046, 34, f)]); }
  ctx.save(); ctx.translate(12, 20); poly(kn); ctx.fillStyle = 'rgba(0,0,0,.35)'; ctx.fill(); ctx.restore();
  ink(P_smooth(kn, .4), '#ecd9ae', { shade: () => { for (let i = 0; i < 26; i++) { const q = k => hash(i * 4.3 + k); ctx.fillStyle = `rgba(160,110,50,${.05 + .06 * q(3)})`; ctx.beginPath(); ctx.ellipse(q(1) * W, q(2) * H, 60 + q(4) * 170, 40 + q(5) * 110, q(6) * 3, 0, TAU); ctx.fill(); } ctx.strokeStyle = 'rgba(120,70,25,.35)'; ctx.lineWidth = 46; poly(kn); ctx.stroke(); } });
  const mk = '#6d4526'; ctx.strokeStyle = rgba(mk, .75); ctx.lineWidth = 3.4; ctx.strokeRect(92, 72, 1736, 936); ctx.lineWidth = 1.8; ctx.strokeRect(104, 84, 1712, 912);
  // murekkep daglar, gol, akarsu, pusula
  for (const [x, y, s] of [[230, 210, 1.2], [340, 176, .9], [430, 224, 1.05], [250, 900, .9], [1560, 170, 1], [1660, 210, 1.25], [1760, 170, .8], [1600, 920, 1], [1720, 900, 1.2], [1490, 935, .75]]) { line([[x - 52 * s, y + 34 * s], [x - 8 * s, y - 42 * s], [x + 50 * s, y + 34 * s]], 5, mk, false); for (const d of [0, 14, 28]) line([[x + (4 + d * .9) * s, y - (22 - d) * s], [x + (-6 + d * .7) * s, y + (24) * s]], 2.4, rgba(mk, .6), false); }
  const gol = P_smooth([[150, 640], [220, 600], [320, 622], [372, 690], [330, 770], [232, 790], [160, 736]], .6); ink(gol, '#a9c7bd', { col: mk, lw: 4, shade: () => { for (let i = 0; i < 5; i++) line([[190 + i * 24, 640 + i * 30], [214 + i * 24, 632 + i * 30], [240 + i * 24, 642 + i * 30]], 2.6, rgba(mk, .5)); } });
  line([[372, 690], [470, 720], [540, 800], [660, 842], [740, 930], [770, 1000]], 5, rgba('#5f8f88', .8)); ctx.save(); ctx.translate(300, 420); ctx.rotate(.05); for (const [r, col] of [[58, rgba(mk, .8)], [30, PAL.kizil]]) { const P = []; for (let i = 0; i < 16; i++) { const rr = i % 2 ? r * .42 : r, a = i / 16 * TAU; P.push([Math.cos(a) * rr, Math.sin(a) * rr]); } ink(P_poly(P), col, { lw: 2.6 }); } ctx.restore();
  const { ac, kp } = o;
  // hilal lekesi: turkuaz sulu boya, kalin orta + sivri uclar
  if (ac > .02) { const dis = [], ic = [], n = 40; for (let i = 0; i <= n; i++) { const u = lerp(-1, 1, i / n), kal = Math.pow(Math.max(0, 1 - Math.pow(Math.abs(u), 2)), .7); dis.push(a3_hilalNokta(u, .5 + 3.3 * kal, ac, kp)); ic.push(a3_hilalNokta(u, .3 - 1.2 * kal, ac, kp)); } ctx.save(); ctx.globalAlpha = .5 * ss(.05, .5, ac); ctx.fillStyle = PAL.turkuaz; poly(dis.concat(ic.reverse())); ctx.fill(); ctx.globalAlpha = .9 * ss(.05, .5, ac); ctx.strokeStyle = PAL.turkuazSh; ctx.lineWidth = 6; ctx.lineJoin = 'round'; ctx.stroke(); ctx.restore(); }
  // yol oklari: kanatlar
  if (o.ok > 0) for (const sg of [-1, 1]) { const P = bez([640, 540 + sg * 250], [760, 540 + sg * 470], [1080, 540 + sg * 520], [1310, 540 + sg * 330], 40), m = Math.floor(40 * clamp(o.ok)); ctx.save(); ctx.globalAlpha = .9 * (1 - kp); ctx.setLineDash([26, 17]); ctx.lineCap = 'butt'; ctx.strokeStyle = PAL.turkuazSh; ctx.lineWidth = 9; poly(P.slice(0, Math.max(2, m)), false); ctx.stroke(); ctx.setLineDash([]); if (m > 6) { const a = P[m], b = P[m - 3], an = Math.atan2(a[1] - b[1], a[0] - b[0]); ctx.fillStyle = PAL.turkuazSh; poly([[a[0] + Math.cos(an) * 34, a[1] + Math.sin(an) * 34], [a[0] + Math.cos(an + 2.4) * 27, a[1] + Math.sin(an + 2.4) * 27], [a[0] + Math.cos(an - 2.4) * 27, a[1] + Math.sin(an - 2.4) * 27]]); ctx.fill(); } ctx.restore(); }
  // mor kitle
  { const rr = lerp(300, 232, o.sik), P = []; for (let i = 0; i < 28; i++) { const a = i / 28 * TAU, q = 1 + .05 * Math.sin(a * 5 + 1) + .03 * Math.sin(a * 9 + t * 2), kare = lerp(1 / Math.pow(Math.pow(Math.abs(Math.cos(a)), 4) + Math.pow(Math.abs(Math.sin(a)), 4), .25), 1, .35 + .65 * o.sik); P.push([o.mor + Math.cos(a) * rr * q * kare * .98, 540 + Math.sin(a) * rr * q * kare * .92]); } ctx.save(); ctx.globalAlpha = .34; ctx.fillStyle = PAL.mor; smooth(P, true, .8); ctx.fill(); ctx.restore(); }
  // imparatorun yolu: iceri giren mor ok
  if (o.morOk > 0) { const x0 = o.mor - 300, x1 = lerp(x0, 650, clamp(o.morOk)); if (x0 - x1 > 30) { ctx.save(); ctx.globalAlpha = o.morA ?? .85; ctx.setLineDash([26, 17]); ctx.strokeStyle = PAL.morSh; ctx.lineWidth = 9; poly([[x0, 548], [(x0 + x1) / 2, 536], [x1 + 30, 542]], false); ctx.stroke(); ctx.setLineDash([]); ctx.fillStyle = PAL.morSh; poly([[x1 - 6, 543], [x1 + 38, 520], [x1 + 38, 566]]); ctx.fill(); ctx.restore(); } }
  const K = [], n2 = 11; let idx = 0; for (let i = 0; i < n2; i++) for (let j = 0; j < 9; j++) { idx++; const a = i / (n2 - 1) * 2 - 1 + (j % 2 ? .05 : -.05), b = j / 8 * 2 - 1, da = a * Math.sqrt(1 - b * b / 2), db = b * Math.sqrt(Math.max(0, 1 - a * a / 2)), rr = lerp(246, 172, o.sik), k = .35 + .65 * o.sik, q = z => hash(idx * 2.7 + z), tr = 3.2 * o.sik, m = idx;
    const x = o.mor + lerp(a, da, k) * rr * lerp(1.1, 1.06, o.sik) + (q(1) - .5) * 14 + Math.sin(t * 34 + idx * 2.1) * tr, y = 540 + lerp(b, db, k) * rr * lerp(.96, .92, o.sik) + (q(2) - .5) * 12 + Math.cos(t * 31 + idx * 1.3) * tr; K.push([y + 26, () => a3_er(x, y + 26, 62, m, 0, t, 7)]); }
  const yon = (u, sr) => { const p = a3_hilalNokta(u, sr, ac, kp), q = a3_hilalNokta(u + (u < 0 ? -.02 : .02), sr, ac, kp), tx = q[0] - p[0], ty = q[1] - p[1], tl = Math.hypot(tx, ty) || 1, cx = A3_C[0] - p[0], cy = A3_C[1] - p[1], cl = Math.hypot(cx, cy) || 1, m = Math.pow(Math.abs(u), 1.3) * ac * 1.2, vx = cx / cl * ac + (1 - ac) + tx / tl * m, vy = cy / cl * ac + ty / tl * m, vl = Math.hypot(vx, vy) || 1; return [p, vx / vl, vy / vl]; };
  let no = 0; for (let sr = 0; sr < 4; sr++) { const n = [21, 15, 10, 5][sr], us = [.985, .80, .56, .30][sr]; for (let i = 0; i < n; i++) { const id = no++, [p, vx, vy] = yon(lerp(-us, us, i / (n - 1)), sr * 1.1 + .2), yn = vx < -.12 ? -1 : 1, hz = o.hiz ?? 1, jj = Math.sin(t * 7 + id * 2.2) * 2.5;
    K.push([p[1] + 26, () => { for (let d = 0; d < 3; d++) { const kk = (t * 2.6 + id * .37 + d / 3) % 1; ctx.fillStyle = `rgba(205,168,108,${.62 * (1 - kk) * hz})`; ctx.beginPath(); ctx.arc(p[0] - yn * (26 + kk * 34), p[1] + 34 - kk * 10 + Math.sin(id * 5 + d) * 5, 6 + kk * 13, 0, TAU); ctx.fill(); } a3_suvari(p[0] + vx * jj, p[1] + vy * jj, .66, yn, clamp(vy * .3, -.24, .24), t, id, hz); }]); } }
  K.sort((a, b) => a[0] - b[0]); for (const [, fn] of K) fn();
}
const a3_durum = tt => ({ ac: eio((tt - .34) / 1.35) * .985 + .015 * ss(1.2, 1.9, tt), mor: lerp(1560, 1130, ss(-.5, 2.3, tt)), ok: eo((tt - .3) / .8), morOk: eo((tt - .02) / .5) });
function c30(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 965, y: 540, s: .97, r: -.012 }, { x: 985, y: 540, s: 1.035, r: .004 }), D = a3_durum(lt);
  cam(c, () => a3_harita(c, t, lt, { ac: D.ac, kp: 0, mor: D.mor, sik: 0, ok: D.ok, hiz: 1, morOk: D.morOk, morA: .85 * (1 - ss(1.3, 1.8, lt)) }));
  glow(1500, 120, 1000, '#fff0c0', .5, 'soft-light'); specks(17, 20, t, 'dust'); finish(t, { vig: .5 });
}
function c31(lt, dur, t) {
  const D = a3_durum(1.86 + lt); A3_RS = lerp(300, 272, ss(.45, 1.15, lt)); const kp = eio((lt - .06) / .62), c = camGlide(lt / dur, { x: 1030, y: 540, s: 1.24, r: -.05 }, { x: 1010, y: 540, s: 1.33, r: -.085 }), sk = ss(.3, .72, lt);
  cam(c, () => { a3_harita(c, t, lt, { ac: 1, kp, mor: lerp(D.mor, A3_C[0], ss(0, .6, lt)), sik: sk, ok: 1, hiz: 1 });
    const kg = clamp((lt - .56) / .4); patla(A3_C[0] + 300, 540, 70, kg); });
  A3_RS = 288; specks(19, 20, t, 'dust'); finish(t, { vig: .62 });
}
