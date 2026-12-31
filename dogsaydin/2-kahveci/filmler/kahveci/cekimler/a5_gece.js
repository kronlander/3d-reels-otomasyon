// a5_gece.js : c48–c58, "el". Gece gelen yabancinin parmagindaki yuzuk, son yudum, "berber", ikinci gece, surgu.
// Isik haritasi (butun gece): SEN solda, sicak (mangal/mum, sana gore sagdan). O sagda, mavi gece (sagdan soguk kenar), mum onun solunda.
const A5_KUK = ['#2a2c44', '#171828'];
const A5_O   = { ton: '#a48fae', a: .55, rim: '#ffae4c', yon: [-1, -.15], w: 8, hale: .6, rim2: '#8fa4ff', yon2: [1, -.5], w2: 5 };   // o: mum soldan, gece sagdan
const A5_SEN = { ...ISIK.mum, yon: [1, -.05], w: 8, hale: .65 };
const a5_w = (i, t, lt) => kel(i) - (t - lt);                                   // kelimenin cekim ici saniyesi
function a5_kenar() { ctx.save(); baseT(); ctx.globalAlpha = 1; const h = cv.height; ctx.drawImage(cv, 14 * SC, 0, 50 * SC, h, 0, 0, 64, H); ctx.drawImage(cv, (W - 64) * SC, 0, 50 * SC, h, W - 64, 0, 64, H); ctx.restore(); }
function a5_son(t, k = 1, o = {}) { if (o.kenar !== false) a5_kenar(); finish(t, o); bant2(k); if (o.kar) karart(o.kar); }
function a5_odak(x, y, r0, r1, a, col = '#07030a') { ctx.save(); const g = ctx.createRadialGradient(x, y, r0, x, y, r1); g.addColorStop(0, rgba(col, 0)); g.addColorStop(.55, rgba(col, a * .72)); g.addColorStop(1, rgba(col, a)); ctx.fillStyle = g; ctx.fillRect(-3000, -3000, 9000, 9000); ctx.restore(); }
function a5_perdeRenk(x0, x1, c0, c1, mode = 'source-over', a = 1) { ctx.save(); ctx.globalCompositeOperation = mode; ctx.globalAlpha *= a; const g = ctx.createLinearGradient(x0, 0, x1, 0); g.addColorStop(0, c0); g.addColorStop(1, c1); ctx.fillStyle = g; ctx.fillRect(-1500, -1500, 5000, 4500); ctx.restore(); }

// ── yuzuk: zihgir()'in aynisi (ayni govde, ayni zumrut, ayni dort yakut), yakin cekim islemesiyle ──────────────
// o: { bol, isilti 0…1 (gecen parlaklik seridi), kor 0…1 (zumrutun icten yanmasi) }
function a5_zihgir(x, y, s, aci, o = {}) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(aci);
  olcek(s, () => {
    const G = [[-22, -36], [0, -38], [18, -31], [35, -17], [45, 0], [35, 17], [18, 31], [0, 38], [-22, 36], [-26, 0]], g = P_smooth(G, .42), Z = [[0, -18], [19, -12], [31, 0], [19, 12], [0, 18], [-8, 0]], u = o.usd ?? 1;   // u: +1 isik ustten (aci'ya gore ters donunce −1)
    if (o.bol) { ctx.fillStyle = rgba('#2a1006', .55); ctx.beginPath(); ctx.ellipse(0, 2, 15, 33, 0, 0, TAU); ctx.fill(); } if (o.golge !== false) { ctx.save(); ctx.translate(3.5, -6 * u); g(); ctx.fillStyle = rgba('#5a2408', .5); ctx.fill(); ctx.restore(); }
    cel(g, '#efb93f', '#a86f1c', -3 * u, 9 * u, { lw: 4.4, shade: () => {
      ctx.fillStyle = '#c98c28'; smooth([[-30, 40 * u], [-6, 34 * u], [22, 22 * u], [40, 6 * u], [60, 0], [60, 60 * u], [-30, 60 * u]].map(p => [p[0], -p[1]]), true, .3); ctx.globalAlpha = .55; ctx.fill(); ctx.globalAlpha = 1;
      ctx.fillStyle = '#fbe7a2'; smooth([[-12, 30 * u], [12, 28 * u], [34, 15 * u], [40, 4 * u], [30, 13 * u], [10, 23 * u], [-10, 25 * u]], true, .4); ctx.fill();
      // kasnak cizgisi + ic pah
      for (const [q, w, c] of [[-14, 3, '#8a5614'], [-18.5, 1.4, '#f8dc8c']]) { ctx.strokeStyle = c; ctx.lineWidth = w; ctx.beginPath(); ctx.moveTo(q, -40); ctx.quadraticCurveTo(q - 4, 0, q, 40); ctx.stroke(); }
      const ic = G.map(p => [p[0] * .84 + 2.4, p[1] * .84]); smooth(ic.slice(1, 8), false, .42); ctx.strokeStyle = '#8f5b16'; ctx.lineWidth = 1.5; ctx.stroke(); smooth(ic.slice(1, 8).map(p => [p[0] * .97, p[1] * .97]), false, .42); ctx.strokeStyle = rgba('#ffe9a8', .8); ctx.lineWidth = 1; ctx.stroke();
      // kalemkar kivrimlar
      ctx.strokeStyle = '#8f5b16'; ctx.lineWidth = 1.5; ctx.lineCap = 'round'; for (const sg of [-1, 1]) { ctx.beginPath(); ctx.arc(25, sg * 15.5, 3.6, sg > 0 ? -2.6 : 2.6 - 4.4, sg > 0 ? 1.8 : 2.6); ctx.stroke(); ctx.beginPath(); ctx.arc(5.5, sg * 25.5, 3.2, 0, 4.6); ctx.stroke(); ctx.beginPath(); ctx.moveTo(33, sg * 9); ctx.quadraticCurveTo(38, sg * 5, 39, 0); ctx.stroke(); }
      for (let i = -3; i <= 3; i++) { ctx.fillStyle = '#ffe08a'; ctx.beginPath(); ctx.arc(-21.5 - .25 * (3 - Math.abs(i)), i * 9.4, 1.7, 0, TAU); ctx.fill(); }
    } });
    // tasin yuvasi (inci dizisi) + zumrut
    ink(P_smooth(Z.map(p => [p[0] * 1.2 - 1.4, p[1] * 1.22]), .5), '#f6cd62', { lw: 2.2, col: '#7a4a10' });
    const M = [7.6, 0], T = Z.map(p => [lerp(M[0], p[0], .52), lerp(M[1], p[1], .52)]), F = ['#1fae74', '#17935f', '#0f7a4e', '#0b5f3d', '#138a59', '#25bd80'];
    ink(P_smooth(Z, .5), PAL.zumrut, { lw: 3, shade: () => {
      for (let i = 0; i < 6; i++) { const a = Z[i], b = Z[(i + 1) % 6], ta = T[i], tb = T[(i + 1) % 6], up = ((a[1] + b[1]) * u > 6), c = up ? '#3fd598' : F[i]; ctx.fillStyle = c; const ex = p => [M[0] + (p[0] - M[0]) * 1.3, p[1] * 1.3]; poly([ex(a), ex(b), tb, ta]); ctx.fill(); ctx.strokeStyle = rgba('#062a1c', .35); ctx.lineWidth = .8; ctx.stroke(); }
      const gr = ctx.createLinearGradient(0, 12 * u, 0, -12 * u); gr.addColorStop(0, '#49dfa3'); gr.addColorStop(.5, '#1fae74'); gr.addColorStop(1, '#0d6a44'); ctx.fillStyle = gr; smooth(T, true, .2); ctx.fill(); ctx.strokeStyle = rgba('#c9ffe6', .55); ctx.lineWidth = .9; ctx.stroke();
      if (o.kor) glow(9, 0, 27, '#5affb4', .6 * o.kor);
      ctx.fillStyle = rgba('#e6fff4', .92); poly([[1, 10.5 * u], [13, 8 * u], [10, 4.4 * u], [0, 6 * u]]); ctx.fill(); ctx.fillStyle = rgba('#b9ffe0', .7); poly([[17, -6 * u], [22, -3 * u], [20, -1.6 * u], [15, -4 * u]]); ctx.fill();
    } });
    for (const [a, b] of [[-4, -27], [-4, 27], [14, -22], [14, 22]]) { ink(P_ell(a, b, 5.3, 5.3), '#f6cd62', { lw: 1.2, col: '#7a4a10' }); ink(P_ell(a, b, 4, 4), '#d43a33', { lw: 1.5 }); ctx.fillStyle = rgba('#7d1216', .8); ctx.beginPath(); ctx.arc(a - .6, b - 1.2 * u, 2.4, 0, TAU); ctx.fill(); ctx.fillStyle = '#ff8d7e'; ctx.beginPath(); ctx.arc(a - .3, b + 1.4 * u, 1.25, 0, TAU); ctx.fill(); }
    if (o.isilti > 0 && o.isilti < 1) { ctx.save(); g(); ctx.clip(); ctx.globalCompositeOperation = 'lighter'; ctx.transform(1, 0, -.28, 1, 0, 0); const q = lerp(-70, 84, o.isilti), gr = ctx.createLinearGradient(q - 24, 0, q + 20, 0); for (const [k, a] of [[0, 0], [.42, .16], [.55, .62], [.66, .62], [.74, .1], [.82, .1], [.86, .4], [.92, .4], [1, 0]]) gr.addColorStop(k, rgba('#ffedb0', a)); ctx.fillStyle = gr; ctx.fillRect(q - 24, -60, 44, 120); ctx.restore(); }
    if (o.kor) glow(9, 0, 60, '#35e89c', .16 * o.kor);
  });
  ctx.restore();
}
// ── fincan: kitin fincaniyla ayni desen; ry: agzin acikligi, halka: titresim [faz, guc], dudak: yudum izi ──────────
function a5_fincan(x, y, s = 1, o = {}) {
  const ry = o.ry ?? 22, L = o.isk || [1, -1], sg = L[0] < 0 ? -1 : 1;
  ctx.save(); ctx.translate(x, y); ctx.rotate(o.don || 0);
  olcek(s, () => {
    if (o.yerGolge) { ctx.fillStyle = 'rgba(14,5,4,.5)'; ctx.beginPath(); ctx.ellipse(-sg * 26, 84, 104, 17, 0, 0, TAU); ctx.fill(); }
    const g = P_smooth([[-86, -78], [-84, -20], [-62, 44], [-36, 70], [-38, 84], [0, 88], [38, 84], [36, 70], [62, 44], [84, -20], [86, -78]], .4), c = PAL.cini, c2 = PAL.ciniSh;
    cel(g, PAL.porselen, PAL.porselenSh, 40 * sg, 0, { shade: () => {
      ctx.fillStyle = rgba('#b3a893', .55); smooth([[-sg * 92, -80], [-sg * 66, -40], [-sg * 46, 30], [-sg * 22, 90], [-sg * 100, 90]], true, .4); ctx.fill();
      for (const [yy, h, cc] of [[-52, 6.5, c], [-42, 2, c], [56, 6, c], [50, 2, c]]) { ctx.strokeStyle = cc; ctx.lineWidth = h; ctx.beginPath(); ctx.moveTo(-100, yy); ctx.quadraticCurveTo(0, yy + ry * .7, 100, yy); ctx.stroke(); }
      for (let i = -2; i <= 2; i++) { const px = i * 44 * (1 - Math.abs(i) * .06) + (i ? 0 : 0), cy = 10 + ry * .16 - Math.abs(i) * 5, kx = 1 - Math.abs(i) * .17;
        ctx.save(); ctx.translate(px, cy); ctx.scale(kx, 1);
        ctx.strokeStyle = c2; ctx.lineWidth = 2; for (const e of [-1, 1]) { ctx.beginPath(); ctx.moveTo(8, e * 6); ctx.quadraticCurveTo(20, e * 10, 24, e * 24); ctx.stroke(); }
        for (let a = 0; a < 5; a++) { const an = a * TAU / 5 - 1.57; ctx.fillStyle = c; ctx.beginPath(); ctx.ellipse(Math.cos(an) * 10.5, Math.sin(an) * 10.5, 7.8, 5.6, an, 0, TAU); ctx.fill(); ctx.fillStyle = rgba('#8fc0ea', .75); ctx.beginPath(); ctx.ellipse(Math.cos(an) * 12.6, Math.sin(an) * 12.6, 3.6, 1.7, an, 0, TAU); ctx.fill(); }
        ctx.fillStyle = '#c23b2e'; ctx.beginPath(); ctx.arc(0, 0, 5, 0, TAU); ctx.fill(); ctx.fillStyle = '#ee8a72'; ctx.beginPath(); ctx.arc(1.2, -1.4, 1.7, 0, TAU); ctx.fill();
        for (const e of [-1, 1]) { ctx.fillStyle = c; ctx.beginPath(); ctx.ellipse(22, e * 23, 11.5, 4.6, e * .7, 0, TAU); ctx.fill(); ctx.strokeStyle = rgba('#bcdcf4', .8); ctx.lineWidth = 1.1; ctx.beginPath(); ctx.moveTo(22 - 7 * .76, e * (23 - 7 * .64)); ctx.lineTo(22 + 7 * .76, e * (23 + 7 * .64)); ctx.stroke(); }
        ctx.restore(); }
      ctx.fillStyle = 'rgba(255,255,255,.62)'; smooth([[sg * 50, -70], [sg * 66, -70], [sg * 62, -14], [sg * 46, 28], [sg * 50, -16]], true, .4); ctx.fill();
    } });
    const d = o.dolu ?? 1, cy = -78 + ry * .36 + (1 - d) * 24;
    ink(P_ell(0, -78, 86, ry), '#fbf7ee', { shade: () => {
      ctx.fillStyle = PAL.porselenSh; ctx.beginPath(); ctx.ellipse(0, -78 + ry * .2, 80, ry * .84, 0, 0, TAU); ctx.fill(); ctx.fillStyle = rgba('#8f8674', .6); ctx.beginPath(); ctx.ellipse(-sg * 14, -78 + ry * .3, 72, ry * .74, 0, 0, TAU); ctx.fill();
      ctx.strokeStyle = c; ctx.lineWidth = 2.6; ctx.beginPath(); ctx.ellipse(0, -78 + ry * .1, 81, ry * .86, 0, 0, TAU); ctx.stroke();
      if (d > 0) { const rx = 77 - (1 - d) * 16, r2 = ry * .77 * (rx / 77);
        ctx.fillStyle = PAL.kahve; ctx.beginPath(); ctx.ellipse(0, cy, rx, r2, 0, 0, TAU); ctx.fill(); ctx.save(); ctx.beginPath(); ctx.ellipse(0, cy, rx, r2, 0, 0, TAU); ctx.clip();
        ctx.fillStyle = PAL.kahveSh; ctx.beginPath(); ctx.ellipse(-sg * 10, cy + r2 * .24, rx * .86, r2 * .74, 0, 0, TAU); ctx.fill();
        if (o.kopuk ?? 1) for (let i = 0; i < 26; i++) { const a = i / 26 * TAU + hash(i) * .3, q = .97 - .16 * hash(i + 3) - (i % 5 === 0 ? .24 * hash(i + 6) : 0); ctx.fillStyle = i % 3 ? PAL.kopuk : '#e2b780'; ctx.beginPath(); ctx.ellipse(Math.cos(a) * rx * q, cy + Math.sin(a) * r2 * q, 8 + hash(i) * 7, (4 + hash(i + 5) * 3) * ry / 22 * .8, 0, 0, TAU); ctx.fill(); }
        ctx.fillStyle = rgba('#ffb65c', .5); ctx.beginPath(); ctx.ellipse(sg * 26, cy - r2 * .1, 17, 2.4 * ry / 22, 0, 0, TAU); ctx.fill();
        for (const [f, gc] of (o.halka || [])) if (f > 0 && f < 1) for (let j = 0; j < 3; j++) { const k = f * 1.25 - j * .17; if (k <= 0 || k >= 1) continue; ctx.strokeStyle = rgba('#ffd9a0', gc * (1 - k) * .95); ctx.lineWidth = 3.2 * (1 - k * .5); ctx.beginPath(); ctx.ellipse(0, cy, rx * k, r2 * k, 0, 0, TAU); ctx.stroke(); ctx.strokeStyle = rgba('#120603', gc * (1 - k) * .8); ctx.lineWidth = 2.4; ctx.beginPath(); ctx.ellipse(0, cy + 2.4, rx * k, r2 * k, 0, 0, TAU); ctx.stroke(); }
        ctx.restore(); }
      else { ctx.fillStyle = rgba('#5a351d', .8); ctx.beginPath(); ctx.ellipse(-sg * 6, -78 + ry * .55, 54, ry * .4, 0, 0, TAU); ctx.fill(); ctx.fillStyle = rgba('#2f190e', .85); ctx.beginPath(); ctx.ellipse(-sg * 8, -78 + ry * .62, 40, ry * .28, 0, 0, TAU); ctx.fill(); } } });
    ctx.strokeStyle = 'rgba(255,255,255,.85)'; ctx.lineWidth = 2.4; ctx.beginPath(); ctx.ellipse(0, -78, 83.5, ry - 1.6, 0, sg > 0 ? .25 : 1.9, sg > 0 ? 1.25 : 2.9); ctx.stroke();
  });
  ctx.restore();
}
// ── fincani kavrayan el, zengin cizim. Olcu ve yuzugun yeri elTut() ile ayni. (0,0) fincan ortasi, kol sag alttan; yon:-1 aynalar ────
// a5_tut({x,y,s,yon,don,kim:'murad'|'sen', kav 0…1 (acik → kavramis), yuzuk, t, kolAci, isk:[dx,dy] (isigin geldigi yon), parca:'arka'|'on'|null, fincan: fn, sik 0…1, zih:{isilti,kor}})
function a5_tutUzay(o, fn) { ctx.save(); ctx.translate(o.x, o.y); if (o.yon === -1) ctx.scale(-1, 1); ctx.rotate(o.don || 0); olcek(o.s ?? 1, fn); ctx.restore(); }
function a5_tut(o) {
  const M = o.kim !== 'sen', C = TEN[M ? 'murad' : 'sen'], Y = o.yen || YEN[M ? 'murad' : 'sen'], r = M ? 1.14 : 1, kv = o.kav ?? 1, ac = 1 - kv, I = o.isk || [.5, -1], ka = o.kolAci ?? .62, P = o.parca, sik = o.sik || 0;
  const koyu = mixc(C[1], '#3a1408', .35), lo = [I[0] * 12, I[1] * 14];
  a5_tutUzay(o, () => {
    if (P !== 'on') {   // arkadaki dort parmak
      [[-40, 100], [-6, 104], [28, 95], [58, 76]].forEach(([y, l], i) => {
        const a = ac * (.24 - i * .12), piv = [84, y - 8], q = p => rot2(p, piv, a), ex = ac * 16;
        const pts = [[84, y - 10], [14 - ex * .4, y - 9 - ac * 9], [-l * .56 - ex, y - 5 - ac * 9], [-l + 8 - ex * 1.2 + sik * 3, y + 5 + ac * 11]].map(q); parmak(pts, 21.5 * r, 14.5 * r, C, { dx: lo[0] * .4, dy: lo[1] * .55, lw: LW });
        const e = q([-l * .74 - ex * 1.1, y]); ctx.save(); ctx.translate(e[0], e[1]); ctx.rotate(a); line([[2, -12 * r], [-3, 0], [1, 11 * r]], 2.3, rgba(OL, .38)); line([[8, -10 * r], [4, 0], [7, 9 * r]], 1.8, rgba(OL, .25)); ctx.restore();
      });
    }
    if (o.fincan && !P) o.fincan();
    if (P !== 'arka') {
      a5_kol(ka, r, Y, C, I, o);
      // el sirti + basparmak tek parca
      const T = p => rot2([p[0], p[1]], [124, -34], ac * .62 * ss(112, 44, p[0]));
      const G = [[250, 40], [226, -10], [186, -56], [142, -86], [100, -98], [62, -92], [34, -80], [12, -69], [-8, -62], [-34, -46], [-54, -30], [-63, -13], [-55, 3], [-34, 11], [-6, 8], [22, 2], [48, -4], [74, 6], [88, 30], [84, 62], [92, 92], [122, 116], [160, 130], [196, 138]].map(p => T([p[0] * (M ? 1 : .96), p[1] * (M ? 1 : .93)]));
      const e = P_smooth(G, .5);
      cel(e, C[0], C[1], lo[0], lo[1], { shade: () => {
        ctx.fillStyle = rgba(koyu, .5); smooth([[88, 30], [104, 6], [130, 22], [150, 60], [180, 96], [230, 150], [150, 150], [90, 100]], true, .5); ctx.fill();     // avuc ici golgesi
        ctx.fillStyle = rgba(C[2], .85); smooth([[60, -84], [100, -88], [146, -74], [180, -46], [150, -56], [104, -68], [66, -68]].map(T), true, .5); ctx.fill();      // isikli sirt
        ctx.fillStyle = rgba(C[2], .8); smooth([[-44, -34], [-14, -52], [6, -60], [4, -46], [-20, -36], [-40, -24]].map(T), true, .5); ctx.fill();
        // tendon + bogum
        line([[92, -40], [132, -44], [178, -18], [214, 24]].map(T), 3.4 + 2 * sik, rgba(koyu, .28 + .2 * sik)); line([[118, 60], [152, 44], [196, 66]], 3, rgba(koyu, .4)); line([[110, 86], [150, 74], [200, 98]], 2.6, rgba(koyu, .3));
        for (const [a, b, c2] of [[[76, -88], [82, -72], [80, -58]], [[86, -91], [93, -74], [91, -62]], [[66, -86], [70, -74], [68, -64]]]) line([a, b, c2].map(T), 2.4, rgba(OL, .36));
        for (const [a, b, c2] of [[[-6, -60], [-1, -48], [-3, -36]], [[-14, -55], [-9, -44], [-11, -34]]]) line([a, b, c2].map(T), 2.2, rgba(OL, .36));
      } });
      line([[48, -4], [74, 6], [96, -2], [112, -18]].map(T), LW, OL); line([[88, 30], [102, 22], [112, 26]], 3, rgba(OL, .55));
      if (!M || o.yuzuk === undefined) { }
      // tirnak
      { const p = T([-41, -20]), a = Math.atan2(28, -90) + ac * .62; ctx.save(); ctx.translate(p[0], p[1]); ctx.rotate(a); const u = -1; ink(P_smooth([[-15, -10 * u * 1.1], [2, -12.5 * u], [15, -9 * u], [18.5, 0], [15, 9 * u], [2, 11 * u], [-15, 9 * u], [-17, 0]], .5), C[2], { lw: 2.4, col: rgba(OL, .62), shade: () => { ctx.fillStyle = rgba('#fff3e2', .75); ctx.beginPath(); ctx.ellipse(18, 0, 5.5, 14, 0, 0, TAU); ctx.fill(); ctx.fillStyle = rgba('#fff', .55); ctx.beginPath(); ctx.ellipse(-1, 5, 9, 2.6, 0, 0, TAU); ctx.fill(); ctx.fillStyle = rgba(C[1], .5); ctx.fillRect(-20, -14, 6, 28); } }); ctx.restore(); }
      if (o.yuzuk) { const p = T([29, -36.6]), a = Math.atan2(28, -90) + ac * .62;
        if (!o.zihYok) a5_zihgir(p[0], p[1], .84 * r, a, { ...(o.zih || {}), usd: 1 });
        // yuzuge tam oturan et: iki yanda kucuk kabariklar
        ctx.save(); ctx.translate(p[0], p[1]); ctx.rotate(a); for (const e2 of [-1, 1]) { line([[-29, e2 * 34], [-34, e2 * 37], [-41, e2 * 35]], 2.6, rgba(OL, .5)); } line([[-31, -26], [-34, 0], [-31, 26]], 3.4, rgba(koyu, .55)); ctx.restore(); }
    }
    if (o.on) o.on();
  });
}
// kol + yen: icine bakilan genis agiz, islemeli serit, kivrimlar. (elin yerel uzayinda, B noktasindan ka yonune)
function a5_kol(ka, r, Y, C, I, o) {
  const M = o.kim === 'murad' || !o.kim, yw = M ? 128 : 104, dn = rot2(I, [0, 0], -ka); ctx.save(); ctx.translate(176, 62); ctx.rotate(ka);
  const X = M ? 128 : 142, t = o.t || 0, sr = Math.sin(t * 1.6) * 4, govde = P_smooth([[X, -yw], [X + 160, -yw * 1.12], [X + 460, -yw * 1.4], [X + 980, -yw * 1.7], [X + 980, yw * 2.3], [X + 460, yw * 1.85 + sr], [X + 170, yw * 1.45 + sr], [X + 4, yw * 1.06 + sr * .5], [X - 14, 0]], .42);
  cel(govde, Y[0], Y[1], dn[0] * 26, dn[1] * 34, { shade: () => {
    for (const [a, b, w] of [[-.62, -.9, 30], [-.05, .1, 38], [.55, 1.05, 34]]) { ctx.fillStyle = rgba(mixc(Y[1], '#000000', .25), M ? .55 : .4); smooth([[X + 70, a * yw], [X + 420, (a + (b - a) * .5) * yw - w * .3], [X + 960, b * yw - w], [X + 960, b * yw + w], [X + 420, (a + (b - a) * .5) * yw + w * .6]], true, .4); ctx.fill(); }
    for (const [a, b] of [[-.8, -1.2], [-.3, -.35], [.3, .55], [.8, 1.5]]) line([[X + 58, a * yw], [X + 380, (a * .6 + b * .4) * yw], [X + 960, b * yw]], 3.2, rgba(OL, .34));
    // serit
    const yay = (dx, w, c) => { ctx.strokeStyle = c; ctx.lineWidth = w; ctx.beginPath(); ctx.ellipse(X + dx, 0, 36, yw * 1.08, 0, -1.7, 1.7); ctx.stroke(); }, sc = M ? '#4a4d70' : '#d9a13c', s2 = M ? '#7f84b4' : '#f3cf7c';
    yay(30, 21, sc); yay(20, 2.4, s2); yay(40, 2.4, s2); for (let i = -7; i <= 7; i++) { const a = i * .2, px = X + 30 + Math.cos(a) * 36, py = Math.sin(a) * yw * 1.08; ctx.fillStyle = s2; smooth([[px - 6, py], [px, py - 7], [px + 6, py], [px, py + 7]], true, .25); ctx.fill(); }
  } });
  ink(P_ell(X, 0, 36, yw * 1.03), o.astar ? o.astar[0] : M ? '#0c0d18' : '#8f8264', { shade: () => { ctx.fillStyle = o.astar ? o.astar[1] : M ? '#1c1e33' : '#b5a784'; ctx.beginPath(); ctx.ellipse(X - 12, 8, 30, yw * .96, 0, 0, TAU); ctx.fill(); ctx.fillStyle = o.astar ? o.astar[2] : M ? '#08080f' : '#7b6f53'; ctx.beginPath(); ctx.ellipse(X + 4, 10, 26, yw * .86, 0, 0, TAU); ctx.fill(); } });
  ctx.save(); ctx.beginPath(); ctx.rect(-300, -300, 300 + X, 600); ctx.ellipse(X, 0, 34, yw, 0, 0, TAU); ctx.clip();
  const w = M ? 60 : 50; cel(P_smooth([[-10, -w * .98], [70, -w * .9], [X + 60, -w * 1.02], [X + 60, w * 1.05], [70, w * .92], [-10, w * 1.04]], .3), C[0], C[1], dn[0] * 9, dn[1] * 16, { shade: () => { ctx.fillStyle = rgba('#1c0a08', .55); smooth([[X - 26, -80], [X - 8, 0], [X - 26, 80], [X + 80, 80], [X + 80, -80]], true, .4); ctx.fill(); line([[20, -14], [70, -20], [X, -12]], 2.6, rgba(C[1], .9)); line([[30, 18], [80, 14], [X, 24]], 2.4, rgba(C[1], .8)); } }); ctx.restore();
  ctx.restore();
}
// ── mekan: perde arkasi oda, sagdan gece mavisi ─────────────────────────────────────────────────────────────
function a5_oda(c, t, o = {}) { gizliOda(c, t, { mum: o.mum ?? true, mangal: o.mangal }); a5_perdeRenk(760, 1900, 'rgba(255,255,255,1)', '#3a4a9a', 'multiply', o.mavi ?? .8); a5_perdeRenk(1100, 2000, 'rgba(70,90,190,0)', 'rgba(70,90,190,.42)', 'lighter', o.mavi ?? .8); if (o.kis) { ctx.fillStyle = rgba('#08040a', o.kis); ctx.fillRect(-1000, -1000, 4000, 3500); } }

// ═══ c48 : pisirip uzatiyorsun ═══════════════════════════════════════════════════════════════════════════════
function c48(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 915, y: 550, s: 1.05 }, { x: 948, y: 545, s: 1.10 }), wu = a5_w(148, t, lt), e = eio(ss(wu - .16, wu + .40, lt)), ak = 1 - ss(.34, .44, lt), geri = eio(ss(.38, .98, lt));
  bulanik(8, () => cam(c, () => a5_oda(c, t, { mum: false })));
  cam(c, () => {
    const fx = lerp(1262, 1452, e), fy = lerp(846, 740, e) + Math.sin(t * 3) * 2, fs = lerp(1.04, 1.52, e);
    isik({ ...A5_SEN }, () => { portre({ kim: 'sen', x: 505, y: 668, s: 1.16, t, faz: 1, havlu: 1, don: lerp(.03, .07, e), egik: lerp(.10, -.03, e), fx: .5, bak: [lerp(.8, .95, e), lerp(1, -.3, e)], kirp: lerp(.3, 0, ss(.5, .8, lt)), kas: lerp(.2, -.45, e), agiz: 'duz' }); });
    const th = lerp(.56, .02, geri), cx = lerp(1146, 1010, geri), cy = lerp(588, 900, geri), cs = 1.04;
    isik({ ...A5_SEN, hale: .4 }, () => {
      cezve(cx, cy, cs, { yon: -1, don: -th, t }); const hp = rot2([286, -96], [0, 0], -th); el({ x: cx - hp[0] * cs, y: cy + hp[1] * cs, s: .84, don: .2 - geri * .05, poz: 'yumruk', kim: 'sen', kol: 1100 });
      if (ak > 0) { const lp = rot2([-72, -84], [0, 0], -th), lx = cx - lp[0] * cs, ly = cy + lp[1] * cs, y1 = fy - 78 * fs + 14, u = ss(.34, .44, lt), w = 13 * (1 - u * .7), P = [], R = []; for (let i = 0; i <= 8; i++) { const k = lerp(u, 1, i / 8), px = lerp(lx - 6, fx - 4, Math.pow(k, .6)), py = lerp(ly, y1, k * k * .55 + k * .45), q = w * (1 - .35 * k) * (.9 + .14 * Math.sin(k * 14 - t * 30)); P.push([px - q, py]); R.push([px + q, py]); } cel(P_smooth([...P, ...R.reverse()], .5), '#6a3c20', PAL.kahveSh, 7, 0); }
    });
    isik({ ...A5_SEN, yon: [.8, -.6], hale: .5 }, () => a5_tut({ x: fx, y: fy, s: fs, yon: -1, kim: 'sen', t, isk: [-.5, -1], fincan: () => a5_fincan(0, 0, 1, { t, dolu: lerp(.45, 1, ss(-.1, .42, lt)), isk: [-1, -1], ry: 26 }) }));
    buhar(fx, fy - 96 * fs, 250 * fs, t, .5);
  });
  specks(48, 26, t, 'ember'); a5_son(t, ss(.02, .7, lt));
}
// ═══ c49 : fincani aliyor ═══════════════════════════════════════════════════════════════════════════════════
function c49(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 980, y: 562, s: 1.02 }, { x: 1004, y: 552, s: 1.065 }), wa = a5_w(150, t, lt), g = eio(ss(-.42, wa + .04, lt)), kv = eio(ss(wa - .16, wa + .14, lt)), al = eio(ss(wa + .16, dur + .35, lt)), bir = ss(wa + .14, wa + .5, lt);
  const zc = { x: 1500, y: 640, s: 1.5 }; bulanik(12, () => cam(zc, () => a5_oda(zc, t, { mum: false, mavi: 1 })));
  cam(c, () => {
    const fx = 900 + al * 90, fy = 600 - al * 46 + Math.sin(t * 2.4) * 2, s = 1.95, hx = fx + (1 - g) * 620, hy = fy + (1 - g) * 150, O = { ton: '#b48f9f', a: .82, rim: '#b3c3ff', yon: [.5, -1], w: 7, hale: .45, kara: .2, karaCol: '#0a0d22' };
    const H = { x: hx, y: hy, s, kim: 'murad', yuzuk: 'tam', kav: kv, t, don: (1 - g) * -.1, isk: [.6, -1], zih: {} };
    isik(O, () => a5_tut({ ...H, parca: 'arka' }));
    const sx = fx - bir * 210 - al * 40, sy = fy + 44 + bir * 70; isik({ ...A5_SEN, yon: [-.5, -1], hale: .4 }, () => { const S = { x: sx, y: sy, s: s * .94, yon: -1, kim: 'sen', kav: 1 - bir * .9, t, isk: [.5, -1], kolAci: .5 }; a5_tut({ ...S, parca: 'arka' }); a5_fincan(fx, fy, s, { t, ry: 26, isk: [-1, -1] }); a5_tut({ ...S, parca: 'on' }); });
    isik(O, () => a5_tut({ ...H, parca: 'on' }));
    buhar(fx - 10, fy - 210, 330, t, .45);
  });
  specks(49, 22, t, 'ember', { box: [-100, 200, 1100, 900] }); a5_son(t);
}
// ═══ c50 : ve sen, eline bakiyorsun ═════════════════════════════════════════════════════════════════════════
function c50(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 908, y: 536, s: 1.02 }, { x: 878, y: 522, s: 1.12 }), wb = a5_w(153, t, lt), we = a5_w(154, t, lt), in1 = eio(ss(wb - .04, wb + .72, lt)), son = ss(we + .42, we + .95, lt), fl = Math.sin(t * 7.1) * .5 + Math.sin(t * 11.7) * .3;
  const hx = 1452, hy = 858 + Math.sin(t * 1.6) * 5, yak = ss(we - .1, we + .6, lt);
  bulanik(4.5, () => cam(c, () => { para(c, .6, () => { tahtaDuvar(-400, W + 400, -300, 1500, '#4b2a1c', '#23100a', 9, 150); glow(1180, 700, 900, PAL.kor, .4 + .03 * fl); pools(8, 5, [700, 100, 1300, 800], '#ffb56a', .06, [160, 320]); kiris(1352, 236, 860, 1, { h: 108 }); ctx.save(); ctx.translate(1130, 520); olcek(1.75, () => raf(0, 0, 5, .34, { bos: .3, seed: 3 })); ctx.restore(); }); a5_perdeRenk(1200, 2150, 'rgba(255,255,255,1)', '#46549c', 'multiply', .85); mum(1150, 912, 1.7, t);
    // onun eli fincanla, bakisin gittigi yer (yuzle cakismaz, bu yuzden ayni bulanik gecisinde)
    isik({ ton: '#b592a0', a: .8, rim: '#ffae4c', yon: [-1, -.5], w: 8, hale: .4, kara: .3, karaCol: '#0a0d22', rim2: '#a9bbff', yon2: [.8, -.8], w2: 6 }, () => a5_tut({ x: hx, y: hy, s: 1.72, kim: 'murad', yuzuk: 'tam', t, fincan: () => a5_fincan(0, 0, 1, { ry: 24 }) })); glow(hx + 46, hy - 66, 150, '#ffcf70', .24 * yak + .04 * fl * yak); }));
  cam(c, () => {
    const E = lerp(.015, .06, in1), bk = [lerp(.95, .7, in1), lerp(-.55, 1, in1)], fx = lerp(.35, .7, in1), kr = Math.max(lerp(0, .34, in1) - .16 * son, lt > .36 && lt < .5 ? Math.sin((lt - .36) / .14 * Math.PI) : 0);
    isik({ ...A5_SEN, w: 10 + fl * .8, yon: [1, .12] }, () => portre({ kim: 'sen', x: 632, y: 905 - son * 5, s: 1.86, t, faz: 2, havlu: 1, fx, egik: E, kas: lerp(-.1, -.85, ss(we, we + 1, lt)), bak: bk, kirp: kr, agiz: 'duz',
      on: () => { const br = Math.sin(t * 1.9 + 2), f = fx * 15; ctx.translate(6, -40 + br * 3.2); ctx.rotate(E + br * .006); ctx.translate(-6, 40);   // goz bebeginde yuzugun yansimasi + sakaktaki ter
        if (son > 0) for (const [ex, w] of [[-24 + f * .9, 31], [87 + f * .7, 21]]) { const gx = ex + bk[0] * w * .42 + w * .06 - 1.5, gy = -236 + (bk[1] * 7 - 1) * (1 - kr) - 3.2; ctx.save(); ctx.globalAlpha = son; ctx.translate(gx - 1.2, gy + 1); ctx.rotate(2.84); ctx.fillStyle = '#f2b23c'; smooth([[-3, -3.7], [1.4, -3.2], [4.6, 0], [1.4, 3.2], [-3, 3.7]], true, .3); ctx.fill(); ctx.fillStyle = '#19c47e'; ctx.beginPath(); ctx.arc(.3, 0, 1.7, 0, TAU); ctx.fill(); ctx.restore(); }
        const k = clamp((lt - .5) / 2.1), ty = -316 + k * k * 120; ctx.save(); ctx.globalAlpha = ss(0, .12, k); ink(P_smooth([[-86, ty - 13], [-79.5, ty + 3], [-86, ty + 10], [-92.5, ty + 3]], .5), '#d9eef2', { lw: 2.4, col: rgba(OL, .7) }); ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(-84, ty + 2, 1.8, 0, TAU); ctx.fill(); ctx.restore(); } }));
  });
  specks(50, 30, t, 'ember'); a5_son(t);
}
// ═══ c51–c53 : ortak kadraj, tek kamera ═════════════════════════════════════════════════════════════════════
const A5_Y0 = CUT[PLAN.findIndex(p => p[0] === 51)], A5_Y1 = CUT[PLAN.findIndex(p => p[0] === 54)];
function a5_yCam(t, off = [0, 0]) { const k = (t - A5_Y0) / (A5_Y1 - A5_Y0), c = { x: lerp(936, 954, k), y: lerp(552, 530, k), s: lerp(1.08, 1.225, k), r: lerp(-.012, .012, k) }; c.x += off[0]; c.y += off[1]; return c; }
const A5_YZ = [960, 513];   // buyuk elde yuzugun dunya yeri
function a5_elKare(t, o = {}) {
  const c = a5_yCam(t), fl = .5 + .5 * Math.sin(t * 7.3) * .5 + .25 * Math.sin(t * 11.1);
  const zc = { x: 760, y: 700, s: 1.7 }; bulanik(16, () => cam(zc, () => a5_oda(zc, t, { mavi: 1, kis: .25 })));
  cam(c, () => {
    isik({ ton: '#ffb27a', a: .5, rim: '#ffb650', yon: [-.75, -1], w: 9, hale: .5, rim2: '#7f95ff', yon2: [1, -.3], w2: 6 }, () => a5_tut({ ...YUZUK_KADRAJ, don: o.don || 0, kim: 'murad', yuzuk: 'tam', t, isk: [-.6, -1], sik: o.sik, zih: { isilti: o.isilti, kor: o.kor }, fincan: () => a5_fincan(0, 0, 1, { t, isk: [-1, -1], ry: 25, dolu: 1 }) }));
    buhar(840, 400, 420, t, .38, { n: 3 });
    a5_odak(A5_YZ[0], A5_YZ[1], o.r0 ?? 120, o.r1 ?? 760, o.kar ?? .9);
    if (o.kor) { glow(A5_YZ[0], A5_YZ[1], 460, '#38e6a0', .13 * o.kor); }
    glow(A5_YZ[0] - 90, A5_YZ[1] - 90, 460, '#ff9d45', (o.sicak ?? .2) * (.85 + .15 * fl));
    if (o.yildiz > 0 && o.yildiz < 1) { const q = Math.sin(Math.PI * o.yildiz), px = A5_YZ[0] - 20, py = A5_YZ[1] - 34; ctx.fillStyle = '#f2fff9'; for (const [an, L, w] of [[1.57 + o.yildiz * .25, 150, 4.4], [o.yildiz * .25, 105, 3.6], [.785 + o.yildiz * .25, 44, 2.6], [2.356 + o.yildiz * .25, 44, 2.6]]) { const dx = Math.cos(an), dy = Math.sin(an); poly([[px + dx * L * q, py + dy * L * q], [px - dy * w, py + dx * w], [px - dx * L * q, py - dy * L * q], [px + dy * w, py - dx * w]]); ctx.fill(); } glow(px, py, 110 * q + 1, '#bfffe4', .55 * q); }
  });
}
function c51(lt, dur, t) {
  const w = a5_w(156, t, lt), ac = ss(-.12, w + .12, lt);
  a5_elKare(t, { r0: lerp(20, 120, ac), r1: lerp(330, 720, eo(ss(0, .8, lt))), kar: .95, kor: ss(w - .1, w + .06, lt) * (1 - .62 * ss(w + .1, w + .7, lt)), isilti: clamp((lt - w + .02) / .75), yildiz: clamp((lt - w + .06) / .6), sicak: .1 + .16 * ac });
  specks(51, 20, t, 'ember'); a5_son(t, 1, { vig: .55 });
}
// cocugun eli: elTut(kim:'cocuk', nesne:'topuz') ile ayni yer ve boy, daha ozenli cizim. bas: basparmak kivrilmasi (rad)
function a5_cocukEl(o, on) {
  const C = o.ten || TEN.cocuk, Y = YEN.padisah, b = o.bas || 0, T = p => rot2(p, [112, -34], b * ss(100, 40, p[0]));
  a5_tutUzay(o, () => {
    [[-30, 88], [6, 86], [41, 76]].forEach(([y, l]) => { parmak([[70, y - 6], [0, y - 5], [-l * .7, y - 2], [-l + 8, y + 4]], 24.5, 18.5, C, { dx: 4, dy: -9, lw: LW }); line([[-l * .72 + 4, y - 22], [-l * .72 - 2, y - 2], [-l * .72 + 3, y + 17]], 2.2, rgba(OL, .3)); });
    // egerin kasi: fildisi topuz, altin bilezik
    cel(P_smooth([[-34, 62], [34, 62], [46, 110], [62, 190], [-62, 190], [-46, 110]], .3), '#e0a93f', '#a87322', 14, 0, { shade: () => { ctx.fillStyle = rgba('#fbe39a', .8); poly([[14, 60], [24, 60], [38, 190], [24, 190]]); ctx.fill(); for (let i = -2; i <= 2; i++) { ctx.strokeStyle = '#8a5614'; ctx.lineWidth = 2.4; ctx.beginPath(); ctx.arc(i * 24, 124, 9, 0, TAU); ctx.stroke(); } line([[-70, 96], [0, 104], [70, 96]], 3, '#8a5614'); line([[-70, 148], [0, 158], [70, 148]], 3, '#8a5614'); } });
    cel(P_ell(0, 0, 80, 76), '#f6eedb', '#c9b994', 14, -16, { shade: () => { ctx.strokeStyle = rgba('#b99a5c', .8); ctx.lineWidth = 3; for (const q of [46, 53]) { ctx.beginPath(); ctx.ellipse(0, q - 26, 86, 40, 0, .25, 2.9); ctx.stroke(); } ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.ellipse(-30, -42, 22, 11, -.5, 0, TAU); ctx.fill(); } });
    a5_kol(.62, 1, Y, C, [.7, -1], { kim: 'cocuk', t: o.t, astar: ['#6a131f', '#8a1e2b', '#3d0a12'] });
    const e = P_smooth([[238, 34], [218, -4], [184, -44], [140, -68], [96, -74], [60, -69], [24, -56], [-6, -45], [-30, -33], [-41, -17], [-34, -2], [-12, 5], [16, 3], [42, -2], [62, 4], [74, 26], [72, 60], [88, 94], [124, 116], [166, 118], [204, 108]].map(T), .5);
    cel(e, C[0], C[1], 9, -15, { shade: () => { ctx.fillStyle = rgba(C[1], .45); smooth([[76, 30], [92, 10], [116, 26], [136, 62], [190, 110], [120, 130], [80, 90]], true, .5); ctx.fill(); ctx.fillStyle = rgba(C[2], .95); smooth([[50, -62], [96, -67], [140, -60], [176, -36], [140, -46], [96, -54], [56, -50]].map(T), true, .5); ctx.fill(); line([[104, 74], [138, 60], [176, 78]], 2.6, rgba(C[1], .7)); for (const q of [66, 76]) line([[q, -66], [q + 5, -56], [q + 3, -46]].map(T), 2.2, rgba(OL, .3)); } });
    line([[42, -2], [62, 4], [80, -4], [92, -16]].map(T), LW, OL);
    { const p = T([-20, -21]); ctx.save(); ctx.translate(p[0], p[1]); ctx.rotate(2.89 + b); ink(P_smooth([[-11, 8], [2, 10], [12, 7], [15, 0], [12, -7], [2, -9], [-11, -7], [-13, 0]], .5), C[2], { lw: 2.2, col: rgba(OL, .55), shade: () => { ctx.fillStyle = rgba('#fff', .6); ctx.beginPath(); ctx.ellipse(-1, 4, 7, 2.2, 0, 0, TAU); ctx.fill(); } }); ctx.restore(); }
    if (on) on(T);
  });
}
function c52(lt, dur, t) {
  const c = a5_yCam(t, [64, 26]), w = a5_w(158, t, lt), sal = Math.sin(lt * 7.2 - .4), kay = ss(.0, .34, lt) - ss(.5, .72, lt), k = eio(ss(w - .32, w + .12, lt)), O = { ...YUZUK_KADRAJ, y: YUZUK_KADRAJ.y + sal * 5, t, bas: -.05 * kay + .02 * sal }, tb = Math.atan2(18, -70);
  sepya(() => {
    // c17'nin yankisi: solda atin boynu ve orgulu yelesi, ustte sancaklar, sagda gunes, altta eyer
    bulanik(12, () => { const v = { x: 960, y: 540, s: 1 }, d = lt * 46, hp = Math.sin(lt * 7.2) * 7; ctx.save(); ctx.translate(d * .5, 0); ctx.translate(W / 2, H / 2); ctx.scale(1.25, 1.25); ctx.translate(-W / 2, -H / 2); sokak(v, t, 'gunduz', { fener: false }); ctx.restore();
      glow(1500, 130, 520, '#fff2c0', .5); huzme(1500, 130, 1500, 14, '#fff0c0', .17, t);
      for (let i = 0; i < 5; i++) { const x = 280 + i * 330 + d, y = 70 + (i % 2) * 26, q = Math.sin(t * 5 + i) * 10; ctx.fillStyle = i % 2 ? '#b8604f' : '#8f8a66'; smooth([[x, y - 160], [x + 190, y - 160], [x + 184 + q, y + 120], [x + 96 + q, y + 86], [x + 8 + q, y + 124]], true, .2); ctx.fill(); }
      cel(P_smooth([[-300, -200], [230, -200], [300, 160], [420, 520], [600, 900], [640, 1300], [-300, 1300]].map(p => [p[0] - d * .3, p[1] + hp]), .4), '#c4a67c', '#94754e', -110, -30, { shade: () => { ctx.fillStyle = rgba('#8c6c46', .55); smooth([[-300, 120], [80, 200], [230, 520], [300, 1100], [-300, 1100]], true, .5); ctx.fill(); ctx.strokeStyle = '#6a2a28'; ctx.lineWidth = 30; ctx.beginPath(); ctx.moveTo(-200, 300 + hp); ctx.quadraticCurveTo(120, 420 + hp, 420, 470 + hp); ctx.stroke(); } }); for (let i = 0; i < 9; i++) cel(P_ell(236 + i * 44 + i * i * 1.6 - d * .3, 30 + i * 112 + hp, 58, 74, .5), '#a98755', '#6f5330', 16, -10);
      cel(P_smooth([[300, 1010], [960, 940], [1700, 1010], [1900, 1300], [200, 1300]], .4), '#8e2531', '#5a131d', 0, -20); });
    cam(c, () => { isik({ ton: '#d2a57c', a: .42, rim: '#fff3cf', yon: [1, -.7], w: 8, hale: 0, ic: .25 }, () => a5_cocukEl({ ...O, ten: ['#d79a6a', '#a06a40', '#efbb8c'] })); });
  }, t);
  ctx.save(); baseT(); ctx.beginPath(); ctx.roundRect(34, 34, W - 68, H - 68, 10); ctx.clip(); ctx.globalCompositeOperation = 'overlay'; ctx.globalAlpha = .3; ctx.fillStyle = '#c0742a'; ctx.fillRect(0, 0, W, H); ctx.restore();
  // yuzuk hatiranin icinde tek renkli sey
  cam(c, () => { a5_tutUzay(O, () => { const p = [56 - kay * 15 + sal * 1.6, -30 + kay * 7 + sal * 2.6]; a5_zihgir(p[0], p[1], 1.3, tb + .2 + sal * .09 - kay * .08, { bol: true, isilti: clamp((lt - .06) / .6) }); });
    const px = O.x + 44 * 2.9, py = O.y - 32 * 2.9; glow(px, py, 420, '#ffd98a', .16); kirmiziDaire(px, py, 262, 226, k, 13); });
  a5_son(t, 1, { vig: .3, kenar: false });
}
function c53(lt, dur, t) {
  const w = a5_w(159, t, lt), n = Math.sin(lt * 2.2);
  a5_elKare(t, { r0: 170, r1: lerp(980, 860, lt / dur), kar: .82, sicak: .24, kor: .55 * ss(-.1, w + .06, lt) * (1 - .45 * ss(.4, 1.2, lt)) + .06 * n, isilti: clamp((lt - .22) / .95), sik: eio(ss(-.02, w + .14, lt)), don: -.012 * eio(ss(.3, 1.3, lt)) });
  specks(53, 24, t, 'ember'); a5_son(t, 1, { vig: .5 });
}
// ═══ c54 : son damlasina kadar ══════════════════════════════════════════════════════════════════════════════
function a5_duvar(c, t) { para(c, .75, () => { tahtaDuvar(-400, W + 500, -300, 1500, '#7a4526', '#4a2714', 7, 160); for (const y of [118]) { ctx.fillStyle = rgba('#1c0b06', .5); ctx.fillRect(-400, y - 60, W + 900, 40); } glow(1020, 560, 1050, '#ff9a4a', .42); }); }
// duvardaki golge: tahtin sahibi, profilden (sola). boyun cukuru (x,y), sorguc tepesi −800
function a5_golgeSultan(x, y, s, t) {
  const p = Math.sin(t * 2.1) * 6; ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.fillStyle = '#000';
  smooth([[-360, 700], [-352, 330], [-318, 170], [-236, 78], [-150, 34], [-92, 8], [-104, -14], [-140, -44], [-150, -92], [-136, -128], [-152, -148], [-140, -168], [-172, -196], [-160, -214], [-136, -250], [-138, -286], [-160, -304], [-206, -372], [-214, -462], [-172, -556], [-84, -612], [22, -618], [122, -574], [178, -484], [176, -388], [138, -310], [112, -276], [106, -150], [112, -60], [150, 0], [232, 50], [322, 130], [362, 300], [380, 700]], true, .42); ctx.fill();
  smooth([[-128, -560], [-150, -640], [-158 + p * .4, -716], [-128 + p * .7, -782], [-74 + p, -806], [-26 + p, -776], [-52 + p, -752], [-86 + p * .6, -716], [-94, -650], [-84, -590]], true, .5); ctx.fill(); ctx.beginPath(); ctx.arc(-116, -548, 26, 0, TAU); ctx.fill();
  ctx.restore();
}
function c54(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 985, y: 560, s: 1.0 }, { x: 1012, y: 542, s: 1.12 }), wk = a5_w(162, t, lt), wi = a5_w(166, t, lt), kal = eio(ss(-.25, wk + .1, lt)), eg = eio(ss(wk + .1, wi - .12, lt)), in1 = eio(ss(wi - .1, wi + .4, lt)), ay = ss(-.05, .5, lt), gl = ss(.05, .75, lt), fl = Math.sin(t * 7.3) * .5 + Math.sin(t * 12.1) * .3;
  bulanik(5, () => cam(c, () => a5_duvar(c, t)));
  cam(c, () => {
    const mx = 830, my = 760, s = 1.2, gx = 1470 + fl * 5, gs = .935 + fl * .004;
    if (gl < 1) duvarGolge(() => portre({ kim: 'murad', giy: 'pelerin', basi: 'kukulet', renk: A5_KUK, x: gx, y: 900, s: 1.12, yon: -1, t: 0 }), .66 * (1 - gl), 10, '#1c0804');
    duvarGolge(() => a5_golgeSultan(gx, 912, gs, t), .74 * gl, 8, '#1c0804');
    glow(250, 930, 760, PAL.mum, .36 + .04 * fl);
    const I = { ...A5_O, ton: mixc('#7d80bc', '#ffbd8a', ay), a: .5, kara: lerp(.55, 0, ay) };
    KUK.golge = lerp(.95, .06, ay); isik(I, () => { portre({ kim: 'murad', giy: 'pelerin', basi: 'kukulet', renk: A5_KUK, x: mx, y: my, s, yon: -1, t, egik: lerp(.03, -.12, eg) + in1 * .11, fx: .2, bak: [lerp(.55, .85, kal), lerp(.2, .5, eg) - in1 * .4], kas: lerp(.55, .3, in1), kirp: lerp(0, .22, eg) * (1 - in1), agiz: 'duz' }); }); KUK.golge = 0;
    const bx = lerp(lerp(600, 750, kal) + eg * 6, 520, in1), by = lerp(lerp(960, 694, kal) - eg * 16, 838, in1), don = lerp(lerp(0, .12, kal) + eg * .66, -.36, in1);
    isik({ ...I, yon: [-1, -.4] }, () => a5_tut({ x: bx, y: by, s: 1.04, don, kolAci: .78 - don * .62, kim: 'murad', yuzuk: 'tam', t, isk: [-.6, -1], zih: { isilti: clamp((lt - .95) / .95) }, fincan: () => a5_fincan(0, 0, 1, { t, isk: [-1, -1], ry: lerp(lerp(24, 12, eg), 46, in1), dolu: in1 > .02 ? 0 : 1 }) }));
    if (kal > .5 && in1 < .2) buhar(bx - 40, by - 120, 150, t, .3 * (1 - eg), { n: 2 });
  });
  specks(54, 26, t, 'ember'); a5_son(t);
}
// ═══ c55 : kapida duruyor ═══════════════════════════════════════════════════════════════════════════════════
// arkadan pelerinli figur: taban (x,y), 1000 px boy. sal: etek savrulmasi (px), k: basin hafif donusu
function a5_sirt(x, y, s, t, o = {}) {
  const sw = o.sal || 0, a = Math.sin(t * 2.2) * 7, [k0, k1] = A5_KUK, z = '#05060c'; ctx.save(); ctx.translate(x, y); ctx.rotate(o.don || 0); olcek(s, () => { ctx.translate(0, -1000);
    const H = [[-66, 196], [-128, 214], [-186, 268], [-212, 390], [-224, 600], [-246 + sw * .4, 830], [-268 + sw + a, 978], [-170 + sw * .9, 1004], [-60 + sw * .8 + a, 984], [50 + sw * .7, 1006], [160 + sw * .8 - a, 986], [262 + sw * .9, 992], [240 + sw * .4, 830], [222, 600], [210, 390], [184, 268], [126, 214], [66, 196]];
    cel(P_smooth(H, .4), k0, k1, 46, -8, { shade: () => { for (const [a0, b0, c0, w] of [[-60, -120, -190, 26], [-10, -30, -60, 30], [50, 84, 100, 30], [110, 160, 200, 22]]) { ctx.fillStyle = rgba('#0b0c18', .55); smooth([[a0, 260], [b0 + sw * .2 - w * .3, 600], [c0 + sw * .8 - w, 1010], [c0 + sw * .8 + w, 1010], [b0 + sw * .2 + w * .5, 600]], true, .4); ctx.fill(); line([[a0, 250], [b0 + sw * .2, 600], [c0 + sw * .8, 1000]], 4, rgba(z, .7)); } } });
    cel(P_smooth([[-92, 178], [-168, 246], [-150, 330], [-60, 372], [0, 384], [60, 372], [150, 330], [168, 246], [92, 178]], .45), mixc(k0, '#ffffff', .05), k1, 26, -10, { shade: () => { for (const q of [-90, -30, 30, 90]) line([[q * .5, 200], [q * .9, 290], [q * 1.05, 380]], 3.4, rgba(z, .5)); } });
    ctx.save(); ctx.translate(0, 210); ctx.rotate(o.egik || 0); ctx.translate(0, -210); const d = o.k || 0;
    cel(P_smooth([[2, -8], [54, 8], [92, 66], [102, 142], [92, 214], [0, 246], [-92, 214], [-102, 142], [-92, 66], [-50, 8]], .5), k0, k1, 22, -8, { shade: () => { line([[4 + d * 46, -6], [16 + d * 60, 90], [6 + d * 50, 240]], 4, rgba(z, .7)); for (const sg of [-1, 1]) { line([[sg * 66, 40], [sg * 74 + d * 8, 120], [sg * 50, 220]], 3.2, rgba(z, .45)); } } }); ctx.restore();
  }); ctx.restore();
}
function c55(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 992, y: 610, s: .915 }, { x: 975, y: 603, s: .95 }), wd = a5_w(168, t, lt), e = eo(ss(-.35, wd + .05, lt)), sw = -80 * (1 - e) + 40 * Math.sin((lt - wd) * 5.2) * Math.exp(-Math.max(0, lt - wd) * 2) * ss(wd - .12, wd + .1, lt), don = ss(wd + .12, dur + .1, lt);
  cam(c, () => {
    kapiIc(c, t, { ac: 1, isikX: 260, disari: () => { const v = { x: 960, y: 540, s: 1 }; sokak(v, t, 'gece', { fener: false, kacis: [960, 640], ay: [1096, 292, 70] }); } });
    para(c, .75, () => { line([[1450, 262], [1770, 262]], 8, '#2c180e', false); for (let i = 0; i < 3; i++) cel(P_rr(1470 + i * 98, 262, 80, 250 - (i % 2) * 20, 6), '#8d86a4', '#5f5a7a', 16, 0, { shade: () => { ctx.fillStyle = '#6e3440'; ctx.fillRect(1450, 456 - (i % 2) * 20, 340, 12); for (const q of [24, 52]) line([[1470 + i * 98 + q, 270], [1470 + i * 98 + q - 3, 500]], 2.4, rgba(OL, .25)); } }); });
    para(c, .8, () => { const g = ctx.createLinearGradient(0, 960, 0, 1180); g.addColorStop(0, 'rgba(120,150,255,.34)'); g.addColorStop(1, 'rgba(120,150,255,.02)'); ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = g; poly([[770, 960], [1232, 960], [1560, 1300], [560, 1300]]); ctx.fill(); ctx.restore();
      ctx.fillStyle = rgba('#070510', .74); smooth([[884, 966], [1046, 966], [1120, 1060], [1180, 1300], [780, 1300], [824, 1060]], true, .3); ctx.fill();
      isik({ ton: '#6f7cc4', a: .55, kara: .16, karaCol: '#07081a', rim: '#b5c5ff', yon: [1, -.7], w: 7, hale: .5, rim2: '#ff9f45', yon2: [-1, .1], w2: 6 }, () => a5_sirt(962 + (1 - e) * -30, 978 - Math.abs(Math.sin((1 - e) * 3)) * 10, .81, t, { sal: sw, don: (1 - e) * .02, egik: -.06 * don, k: -.45 * don })); });
    glow(60, 960, 900, PAL.mum, .34 + .03 * Math.sin(t * 8));
    // sen: on planda, los, arkasindan bakiyorsun
    isik({ ton: '#5a3a40', a: .7, kara: .8, karaCol: '#140a10', rim: '#ffab4a', yon: [-1, -.1], w: 7, hale: .5, rim2: '#8fa4ff', yon2: [1, -.3], w2: 4 }, () => a5_senSirt(236, 1010, .95, t));
  });
  specks(55, 30, t, 'dust', { col: '#cdd8ff' }); a5_son(t);
}
// sen, arkadan (gogus): portre olculeriyle ayni takke, sarim ve omuzlar; yuz gorunmez
function a5_senSirt(x, y, s, t) {
  const br = Math.sin(t * 1.9); ctx.save(); ctx.translate(x, y); olcek(s, () => {
    ctx.translate(0, br * 2); cel(P_smooth([[-60, -22], [-120, 12], [-226, 54], [-298, 128], [-322, 300], [-336, 780], [330, 780], [316, 300], [290, 128], [220, 54], [118, 12], [60, -22]], .32), '#efe4cb', '#c7b795', 40, 0);
    cel(P_smooth([[-66, -18], [-190, 48], [-214, 220], [-200, 780], [200, 780], [214, 220], [190, 48], [66, -18]], .3), '#23807c', '#155552', 40, 0, { shade: () => line([[0, 10], [0, 780]], 4, rgba(OL, .5)) }); cel(P_smooth([[60, -30], [150, 22], [236, 62], [258, 260], [250, 470], [128, 486], [116, 200], [40, 40]], .3), '#f4efe4', '#cbc3b2', 24, 0);
    cel(P_smooth([[-74, -190], [74, -190], [78, -60], [92, 10], [-92, 10], [-78, -60]], .3), '#dba377', '#b3784f', 30, 0); cel(P_smooth([[-120, -330], [-124, -250], [-108, -180], [-72, -138], [-24, -146], [0, -140], [24, -146], [72, -138], [108, -180], [124, -250], [120, -330]], .4), '#1f1511', '#120b08', 20, 0); for (const q of [-1, 1]) cel(P_smooth([[q * 118, -262], [q * 140, -266], [q * 148, -234], [q * 134, -198], [q * 116, -200]], .5), '#dba377', '#b3784f', 8, 0);
    cel(P_smooth([[-120, -330], [-112, -400], [-62, -446], [0, -458], [70, -442], [116, -396], [122, -330], [0, -312]], .42), '#7a3a2a', '#53241a', 42, 0); cel(P_ell(0, -352, 134, 34, .04), '#f1e9d8', '#c9bda3', 24, -8); cel(P_ell(0, -328, 131, 28, -.05), '#f1e9d8', '#c9bda3', 24, -8); cel(P_smooth([[40, -330], [70, -318], [84, -240], [64, -170], [42, -184], [54, -250], [30, -306]], .4), '#f1e9d8', '#c9bda3', 10, 0);
  }); ctx.restore();
}
// ═══ c56 : "Eline saglik… berber." ══════════════════════════════════════════════════════════════════════════
// arkasi donuk gogus + donen kukulet. k 0 = tam arkadan, 1 = omzunun ustunden 3/4 bakis (sola)
function a5_donen(o) {
  const t = o.t, k = o.k, K = PORTRE.murad, [k0, k1] = A5_KUK, C = { a: K.ten[0], g: K.ten[1], i: K.ten[2] }, br = Math.sin(t * 1.9), z = '#05060c'; ctx.save(); ctx.translate(o.x, o.y); ctx.scale(-1, 1); olcek(o.s, () => {
    ctx.save(); ctx.translate(0, br * 2.4); cel(P_smooth([[-70, -60], [-140, -8], [-262, 46], [-346, 140], [-384, 330], [-410, 860], [400, 860], [370, 330], [330, 140], [250, 46], [134, -8], [66, -60]], .34), k0, k1, 60, -20, { shade: () => { for (const [a, b, d, w] of [[-120, -210, -290, 34], [-40, -70, -110, 40], [50, 70, 110, 40], [130, 210, 280, 34]]) { ctx.fillStyle = rgba('#0b0c18', .5); smooth([[a, 90], [b - w * .4, 380], [d - w, 870], [d + w, 870], [b + w * .5, 380]], true, .4); ctx.fill(); line([[a, 80], [b, 380], [d, 860]], 4.4, rgba(z, .7)); } } });
    cel(P_smooth([[-176, -64], [-226, 40], [-150, 120], [-20, 152], [120, 128], [214, 44], [170, -64], [0, -110]], .45), mixc(k0, '#ffffff', .05), k1, 24, -14, { shade: () => { for (const [a, b] of [[[-150, 10], [-60, 96]], [[-120, -20], [0, 60]], [[150, 6], [70, 98]], [[-60, 128], [90, 110]]]) line([a, [(a[0] + b[0]) / 2 - 10, (a[1] + b[1]) / 2 + 16], b], 4, rgba(z, .5)); } }); ctx.restore();
    ctx.save(); ctx.translate(6, -40 + br * 3.2); ctx.rotate((o.egik || 0) + br * .006); ctx.translate(-6, 40);
    const dis = P_smooth([[-140, 64], [-204, -110], [-202, -300], [-140, -450], [0, -520], [130, -478], [184, -330], [182, -140], [146, 56], [0, 96]], .44);
    cel(dis, k0, k1, 28, -10, { shade: () => { line([[lerp(6, -120, k), -520], [lerp(30, -150, k), -300], [lerp(10, -130, k), 60]], 5, rgba(z, .6)); line([[-150, -60], [-168, -250], [-116, -420]], 4.4, rgba(z, .4)); line([[lerp(110, 170, k), -60], [lerp(130, 176, k), -260], [lerp(80, 120, k), -430]], 4, rgba(z, .4)); } });
    if (k > .04) { ctx.save(); dis(); ctx.clip(); const sx = lerp(.18, 1, Math.pow(k, .85)); ctx.translate(lerp(205, 14, k), 0); ctx.scale(sx, 1);
      const H = P_smooth([[104, 34], [138, -150], [136, -310], [84, -400], [0, -424], [-84, -396], [-128, -300], [-132, -140], [-98, 34], [0, 60]], .45); ctx.save(); H(); ctx.lineWidth = 46; ctx.strokeStyle = mixc(k0, '#ffffff', .08); ctx.lineJoin = 'round'; ctx.stroke(); ctx.lineWidth = 50; ctx.restore();
      H(); ctx.fillStyle = '#0a0a14'; ctx.fill(); ctx.save(); H(); ctx.clip(); pBas(K, C, { ...o.yuz, t }, t, 'kukulet'); if (o.gul > 0) { ctx.save(); ctx.globalAlpha = o.gul; const f = (o.yuz.fx || 0) * 15; line([[-60 + f, -238], [-70 + f, -243], [-78 + f, -252]], 2.6, rgba(OL, .6)); line([[-60 + f, -232], [-72 + f, -231], [-82 + f, -235]], 2.6, rgba(OL, .6)); line([[-50 + f, -214], [-22 + f, -208], [4 + f, -216]], 3, rgba(OL, .5)); ctx.fillStyle = rgba(C.i, .6); smooth([[-56 + f, -206], [-26 + f, -202], [-6 + f, -190], [-20 + f, -176], [-48 + f, -184]], true, .5); ctx.fill(); ctx.restore(); } ctx.fillStyle = rgba('#06060c', o.golge ?? .2); ctx.fillRect(-400, -700, 800, 900); const g = ctx.createLinearGradient(0, -430, 0, -250); g.addColorStop(0, 'rgba(6,6,12,.85)'); g.addColorStop(1, 'rgba(6,6,12,0)'); ctx.fillStyle = g; ctx.fillRect(-300, -500, 600, 260); ctx.restore(); H(); ctx.lineWidth = 4.6 * LWK; ctx.strokeStyle = OL; ctx.stroke(); ctx.restore(); dis(); ctx.lineWidth = LW * LWK; ctx.strokeStyle = OL; ctx.stroke(); }
    ctx.restore();
  }); ctx.restore();
}
function c56(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 960, y: 556, s: 1.02 }, { x: 990, y: 536, s: 1.12 }), wb = a5_w(171, t, lt), k = eio(ss(-.3, .52, lt)), b = ss(wb - .05, wb + .25, lt);
  bulanik(9, () => cam(c, () => { const v = { x: 960 + (c.x - 960) * .5, y: 540, s: 1 }; sokak(v, t, 'gece', { kacis: [1730, 700], ay: [1612, 226, 86], fener: false }); para(c, .8, () => { cel(P_rr(-300, -200, 520, 1500, 4), '#4a2a18', '#28140c', 30, 0); }); }));
  cam(c, () => {
    isik({ ...A5_O, a: .5, kara: lerp(.4, 0, ss(.05, .5, lt)) }, () => a5_donen({ x: 1240, y: 770, s: 1.28, t, k, egik: lerp(.02, -.02, k) + b * .035, golge: lerp(.7, .12, ss(.05, .6, lt)), gul: b, yuz: { fx: .3, bak: [lerp(.3, .8, k), .1], kas: lerp(.5, .1, b), kirp: b * .2, agiz: 'gulus' } }));
  });
  const p1 = pop(lt, .06, .3), p2 = pop(lt, wb - .06, .3); balon('Eline sağlık…', 480, 330, 930, 520, p1, { size: 62 }); balon('berber.', 540, 580, 930, 575, p2, { size: 88 });
  specks(56, 30, t, 'dust', { col: '#cdd8ff' }); a5_son(t);
}
// ═══ c57 : ertesi gece, iki fincan ══════════════════════════════════════════════════════════════════════════
function c57(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 945, y: 548, s: 1.0 }, { x: 990, y: 566, s: 1.09 }), wk = a5_w(176, t, lt), V = [wk, wk + .2, wk + .4], sars = V.reduce((a, v) => a + (lt > v ? Math.exp(-(lt - v) * 9) : 0), 0), kalk = eio(ss(wk + .04, wk + .42, lt)), son = ss(wk + .4, dur + .2, lt);
  bulanik(6.5, () => cam(c, () => { dukkan(c, t, { mod: 'berber', isik: 'gece' });
    ctx.save(); ctx.translate(700, 22); olcek(.815, () => { ctx.beginPath(); ctx.rect(626, 60, 668, 900); ctx.clip(); kapiIc({ x: W / 2, y: H / 2, s: 1 }, t, { isikX: 200 }); ctx.fillStyle = 'rgba(20,10,30,.28)'; ctx.fillRect(600, 0, 760, 1000); ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = '#8fa8ff'; ctx.fillRect(1226, 130, 7, 830); ctx.fillRect(690, 950, 540, 10); ctx.restore(); ctx.fillStyle = '#070512'; for (const x of [890, 1010]) ctx.fillRect(x - 34, 948, 68, 14); glow(960, 960, 330, '#6f8cff', .5); }); ctx.restore(); }));
  const HL = V.map(v => [clamp((lt - v) / .75), 1]);
  cam(c, () => {
    a5_toz(t, lt, V);
    glow(1000, 720, 760, PAL.mum, .3 + .04 * Math.sin(t * 9));
    isik({ ...A5_SEN, yon: [1, .1] }, () => { portre({ kim: 'sen', x: 520, y: 700 - kalk * 16, s: 1.04, t, faz: 3, havlu: 1, egik: lerp(-.12, .02, kalk) - son * .03, fx: lerp(.1, .8, kalk), bak: [lerp(.55 + .4 * ss(.35, .7, lt), 1, kalk), lerp(lerp(.95, .45, ss(.35, .7, lt)), -.1, kalk)], kas: lerp(-.1, -.7, kalk) + son * .5, kirp: lerp(.34, 0, kalk), agiz: kalk > .5 ? 'gulus' : 'duz' }); el({ x: lerp(432, 420, kalk), y: lerp(622, 742, kalk), s: .78, don: .1, poz: 'yumruk', kim: 'sen', kol: 500 }); });
    // tezgah
    cel(P_poly([[-300, 800], [2300, 800], [2500, 1300], [-500, 1300]]), '#6b3c22', '#3a1d10', 0, -26, { shade: () => { for (let i = 0; i < 7; i++) line([[-300, 826 + i * i * 9 + i * 14], [2300, 826 + i * i * 9 + i * 14]], 2.6, rgba(OL, .35), false); glow(1000, 840, 900, PAL.mum, .5); } });
    for (const [x, y, w, yn] of [[690, 952, 118, -1], [1390, 984, 158, 1]]) { for (const [q, a] of [[1, .26], [.8, .3]]) { ctx.fillStyle = `rgba(16,5,4,${a})`; ctx.beginPath(); ctx.ellipse(x + yn * w * .42 * q, y, w * 1.08 * q, w * .15 * q, 0, 0, TAU); ctx.fill(); } }
    a5_mum(1010, 872, 1.25, t, .42, sars);
    isik({ ton: '#ffc08a', a: .5, rim: '#ffb04a', yon: [1, -.3], w: 6, hale: .35 }, () => a5_fincan(690, 858, 1.12, { ry: 34, isk: [1, -1], halka: HL, t }));
    isik({ ton: '#d8a090', a: .5, rim: '#ffb04a', yon: [-1, -.3], w: 7, hale: .35, rim2: '#8fa4ff', yon2: [1, -.6], w2: 4 }, () => a5_fincan(1390, 858, 1.46, { ry: 36, isk: [-1, -1], halka: HL, t }));
    buhar(690, 758, 210, t, .5); buhar(1390, 736, 300, t, .5, { seed: 3 });
  });
  specks(57, 24, t, 'ember'); a5_son(t);
}
// kapi vuruldukca kasasindan dokulen toz
function a5_toz(t, lt, V) { V.forEach((v, j) => { const k = (lt - v) / .9; if (k <= 0 || k >= 1) return; for (let i = 0; i < 16; i++) { const h = q => hash(i * 7.7 + j * 31 + q), x = 1250 + h(1) * 460, y = 128 + 340 * k * k * (.5 + h(2)); ctx.fillStyle = rgba('#d9c3a0', .7 * (1 - k)); ctx.beginPath(); ctx.arc(x + Math.sin(k * 5 + i) * 6, y, 1.6 + h(3) * 3.4, 0, TAU); ctx.fill(); } }); }
// kisa mum: boy 0…1, sars alevi yana yatirir
function a5_mum(x, y, s, t, boy = 1, sars = 0) { ctx.save(); ctx.translate(x, y); olcek(s, () => { const h = 72 * boy + 6; glow(0, -h - 60, 360, PAL.mum, .42 + .05 * Math.sin(t * 7 + x)); ctx.fillStyle = 'rgba(14,5,4,.45)'; ctx.beginPath(); ctx.ellipse(0, 2, 74, 12, 0, 0, TAU); ctx.fill(); cel(P_smooth([[-62, -4], [-46, -16], [-16, -20], [-14, -40], [14, -40], [16, -20], [46, -16], [62, -4], [40, 6], [-40, 6]], .3), '#c99a3e', '#8f6620', 16, 0); cel(P_smooth([[-17, -38], [-18, -40 - h], [-10, -44 - h], [6, -40 - h], [17, -44 - h], [18, -38]], .25), '#f4ead2', '#cdbf9c', 11, 0); cel(P_smooth([[-18, -36 - h], [-26, -8 - h * .6], [-22, -30], [-14, -34], [-12, -20 - h * .7]], .5), '#fbf3df', '#cdbf9c', 5, 0, { lw: 3 }); line([[0, -42 - h], [1, -54 - h]], 3, OL, false); ctx.save(); ctx.translate(0, -48 - h); ctx.rotate(sars * .35 * Math.sin(t * 40)); flame(0, 0, 58 * (1 - sars * .3), t, 2); ctx.restore(); }); ctx.restore(); }
// ═══ c58 : acar miydin? ═════════════════════════════════════════════════════════════════════════════════════
function c58(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 950, y: 556, s: 1.0 }, { x: 1010, y: 540, s: 1.14 }), wa = a5_w(179, t, lt), wm = a5_w(180, t, lt), sik = eio(ss(.18, .5, lt)) - .25 * ss(1.0, 1.5, lt) + .25 * ss(2.3, 2.7, lt), ot = eio(ss(.48, wa + .02, lt)) * 54, n = eio(ss(2.0, 2.6, lt));
  cam(c, () => { a5_kapiYakin(t, lt, ot, n);
    isik({ ton: '#e8a880', a: .5, rim: '#b3c4ff', yon: [1, -.2], w: 9, hale: .5, rim2: '#ffb04a', yon2: [-1, -.3], w2: 6 }, () => a5_yumruk(1236 - ot, 452, 1.95, .44 + .012 * Math.sin(t * 1.9), { sik, t }));
    // pas tozu: surgu oynarken
    for (let i = 0; i < 20; i++) { const h = q => hash(i * 5.3 + q), k = (lt - .5 - h(1) * .34) / .8; if (k > 0 && k < 1) { ctx.fillStyle = rgba(i % 2 ? '#e2b58a' : '#b9c6ff', .8 * (1 - k)); ctx.beginPath(); ctx.arc(1380 + h(2) * 90 + (h(3) - .5) * 40 * k, 470 + 300 * k * k * (.6 + h(4)), 1.6 + h(5) * 2.6, 0, TAU); ctx.fill(); } }
    glow(330, 1000, 900, PAL.mum, .2 + .03 * Math.sin(t * 8)); });
  const k1 = pop(lt, wa - .04, .34), k2 = pop(lt, wm - .04, .34); yazi('AÇAR', 405, 336, k1, { size: 168, rest: -4 }); yazi('MIYDIN?', 480, 524, k2, { size: 168, rest: -4, fill: '#ffd45e' });
  specks(58, 34, t, 'dust', { col: '#cdd8ff' }); a5_son(t, 1, { kar: ss(dur - .4, dur - .03, lt) });
}
function a5_kapiYakin(t, lt, ot, n) {
  tahtaDuvar(1500, 2500, -300, 900, '#4a2d22', '#26130d', 5, 130); cel(P_rr(1566, -300, 196, 1200, 4), '#6b4428', '#3b2212', 30, 0, { shade: () => { for (let i = 0; i < 4; i++) line([[1600 + i * 44, -300], [1606 + i * 44 - 12 * hash(i), 300], [1598 + i * 44, 900]], 2.4, rgba(OL, .28)); } });
  const ZY = 852, ay = [[300, 0], [520, n * 26]]; ctx.fillStyle = '#23120c'; ctx.fillRect(-400, ZY, 3000, 700); for (const y of [902, 976]) line([[-400, y], [2600, y]], 3, rgba(OL, .5), false);
  // yerde mavi isik + onun ayaklari
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; const g = ctx.createLinearGradient(0, ZY, 0, 1060); g.addColorStop(0, 'rgba(110,145,255,.85)'); g.addColorStop(.3, 'rgba(96,126,240,.38)'); g.addColorStop(1, 'rgba(90,120,240,.03)'); ctx.fillStyle = g; poly([[-400, ZY], [1548, ZY], [1760, 1200], [-600, 1200]]); ctx.fill(); ctx.restore();
  for (const [x, d] of ay) { const X = x + d, k = (X - 700) * .22, gg = ctx.createLinearGradient(0, ZY, 0, 1080); gg.addColorStop(0, 'rgba(7,5,18,.96)'); gg.addColorStop(1, 'rgba(7,5,18,.35)'); ctx.fillStyle = gg; smooth([[X - 62, ZY - 8], [X + 62, ZY - 8], [X + 92 + k * .5, 930], [X + 118 + k, 1160], [X - 118 + k, 1160], [X - 92 + k * .5, 930]], true, .25); ctx.fill(); }
  // kanat: kalin tahtalar, budaklar, demir kusak
  ink(P_rr(-400, -300, 1948, 1138, 2), '#7a4a2b', { shade: () => {
    for (let i = 0; i < 9; i++) { const x = -330 + i * 232, h = q => hash(i * 3.7 + q); ctx.fillStyle = mixc('#7d4c2c', '#4d2b18', h(0) * .8); ctx.fillRect(x, -300, 232, 1200); ctx.fillStyle = rgba('#b07a4a', .28); ctx.fillRect(x + 5, -300, 7, 1200); ctx.fillStyle = rgba('#1c0c06', .35); ctx.fillRect(x + 218, -300, 12, 1200);
      for (let j = 0; j < 5; j++) line([[x + 28 + j * 42, -300], [x + 34 + j * 42 + 20 * (h(j) - .5), 180], [x + 24 + j * 42 + 16 * (h(j + 4) - .5), 560], [x + 32 + j * 42, 900]], 2.4, rgba(OL, .24)); const by = 120 + h(9) * 620; for (const q of [1, .62, .3]) { ctx.strokeStyle = rgba(OL, .34); ctx.lineWidth = 2.6; ctx.beginPath(); ctx.ellipse(x + 116, by, 24 * q, 46 * q, .1, 0, TAU); ctx.stroke(); } line([[x, -300], [x, 900]], 5, rgba(OL, .85), false); }
    const kg = ctx.createLinearGradient(-300, 0, 1548, 0); kg.addColorStop(0, 'rgba(60,24,10,.35)'); kg.addColorStop(.55, 'rgba(12,6,20,.42)'); kg.addColorStop(1, 'rgba(40,50,120,.45)'); ctx.fillStyle = kg; ctx.fillRect(-400, -300, 2000, 1200); } });
  // aralik: dikey ve yerde
  const tt = .92 + .08 * Math.sin(t * 1.7); ctx.fillStyle = '#c9d6ff'; ctx.fillRect(1550, -300, 13, 1154); ctx.fillStyle = '#b7c7ff'; ctx.fillRect(-400, 839, 1956, 12); ctx.fillStyle = '#070512'; for (const [x, d] of ay) { ctx.beginPath(); ctx.roundRect(x + d - 62, 834, 124, 20, 8); ctx.fill(); }
  glow(1556, 430, 520, '#7f9bff', .5 * tt); glow(1556, 60, 380, '#7f9bff', .3 * tt); glow(900, 846, 700, '#6f8cff', .2 * tt);
  // surgu yuvalari + surgu
  const dv = (x, w, y, h) => { cel(P_rr(x - w / 2, y, w, h, 12), '#62616d', '#393843', 16, -8, { shade: () => { ctx.fillStyle = rgba('#b9c6ff', .3); ctx.fillRect(x + w / 2 - 9, y, 9, h); } }); for (const q of [22, h - 22]) { ink(P_ell(x, y + q, 9, 9), '#8b8b98', { lw: 3 }); ctx.fillStyle = '#d6dcf4'; ctx.beginPath(); ctx.arc(x + 2.4, y + q - 3, 2.6, 0, TAU); ctx.fill(); } };
  dv(1020, 76, 322, 212); dv(1450, 76, 322, 212);
  cel(P_rr(968 - ot, 396, 737, 66, 16), '#8f8f9b', '#565560', 0, -20, { shade: () => { ctx.fillStyle = rgba('#dfe6ff', .55); ctx.fillRect(905 - ot, 404, 800, 7); for (let i = 0; i < 26; i++) { ctx.fillStyle = rgba(i % 2 ? '#3d3c47' : '#c6cbe0', .28); ctx.beginPath(); ctx.ellipse(925 - ot + hash(i) * 760, 412 + hash(i + 9) * 40, 7 + hash(i + 3) * 14, 3 + hash(i + 5) * 4, 0, 0, TAU); ctx.fill(); } const gg = ctx.createLinearGradient(1300, 0, 1640, 0); gg.addColorStop(0, 'rgba(150,175,255,0)'); gg.addColorStop(1, 'rgba(150,175,255,.5)'); ctx.fillStyle = gg; ctx.fillRect(1200, 390, 520, 80); } });
  for (const x of [1020, 1450]) cel(P_rr(x - 38, 386, 76, 18, 6), '#74737f', '#45444f', 8, -4); dv(1652, 96, 350, 160);
}
// bizim taraftan gorulen, surguyu kavrayan el (elin sirti). (0,0) bogumlarin altı, kol asagi. sik 0…1
function a5_yumruk(x, y, s, don, o = {}) {
  const C = TEN.sen, Y = YEN.sen, k = o.sik || 0, t = o.t, kk = mixc(C[1], '#5a2a14', .3); ctx.save(); ctx.translate(x, y); ctx.rotate(don); olcek(s, () => {
    // yen: agzi bize donuk
    const sr = Math.sin(t * 1.6) * 2; cel(P_smooth([[-92, 196], [0, 214], [92, 196], [140 + sr, 480], [176 + sr, 860], [-190 + sr, 860], [-146 + sr, 480]], .3), Y[0], Y[1], -34, 0, { shade: () => { for (const [a, b, w] of [[-46, -96, 15], [6, 10, 18], [54, 104, 14]]) { ctx.fillStyle = rgba('#a8966e', .5); smooth([[a, 236], [(a + b) / 2 - w * .4, 480], [b - w, 860], [b + w, 860], [(a + b) / 2 + w * .6, 480]], true, .4); ctx.fill(); line([[a, 230], [(a + b) / 2, 480], [b, 860]], 3, rgba(OL, .34)); } for (const [yy, w, c] of [[228, 19, '#d9a13c'], [216, 2.4, '#f3cf7c'], [240, 2.4, '#f3cf7c']]) { ctx.strokeStyle = c; ctx.lineWidth = w; ctx.beginPath(); ctx.moveTo(-130, yy - 16); ctx.quadraticCurveTo(0, yy + 22, 130, yy - 16); ctx.stroke(); } for (let i = -4; i <= 4; i++) { const px = i * 24, py = 231 - Math.abs(i) * Math.abs(i) * 1.1; ctx.fillStyle = '#f3cf7c'; poly([[px - 6, py], [px, py - 6], [px + 6, py], [px, py + 6]]); ctx.fill(); } } });
    ink(P_ell(0, 196, 90, 20), '#8f8264', { shade: () => { ctx.fillStyle = '#6d6148'; ctx.beginPath(); ctx.ellipse(0, 190, 78, 15, 0, 0, TAU); ctx.fill(); } });
    ctx.save(); ctx.beginPath(); ctx.rect(-300, -400, 600, 596); ctx.ellipse(0, 196, 88, 19, 0, 0, TAU); ctx.clip();
    // basparmak: surgunun altindan kivriliyor
    cel(P_smooth([[-50, 60], [-72, 34], [-88, 2], [-92, -30 + k * 3], [-84, -58 + k * 5], [-66, -68 + k * 6], [-50, -56 + k * 5], [-46, -28], [-40, 10]], .5), C[0], C[1], -7, -5, { shade: () => { line([[-88, -22], [-78, -27], [-68, -25]], 2.3, rgba(OL, .34)); line([[-88, -15], [-79, -19], [-71, -17]], 2, rgba(OL, .24)); } });
    // parmaklarin ilk bogumu: surgunun ustunden asiyor
    for (let i = 3; i >= 0; i--) { const fx = -46 + i * 31, fy = -60 + [8, 0, 3, 14][i] + k * 5, w = i === 3 ? 15 : 17; cel(P_smooth([[fx - w, fy + 36], [fx - w - 1, fy - 10], [fx - w + 4, fy - 40 + k * 6], [fx, fy - 50 + k * 7], [fx + w - 4, fy - 40 + k * 6], [fx + w + 1, fy - 10], [fx + w, fy + 36]], .45), C[0], C[1], -6, 5, { lw: 3.8, shade: () => { ctx.fillStyle = rgba(kk, .5); ctx.beginPath(); ctx.ellipse(fx, fy - 50 + k * 7, w * 1.3, 15, 0, 0, TAU); ctx.fill(); for (const q of [-23, -17]) line([[fx - 9, fy + q + 2], [fx, fy + q - 1], [fx + 9, fy + q + 2]], 2.1, rgba(OL, .32)); } }); }
    // el sirti, bogum tepeleriyle
    cel(P_smooth([[-66, -34], [-56, -50], [-44, -55], [-30, -51], [-16, -60], [0, -58], [14, -57], [30, -53], [44, -44], [58, -38], [70, -20], [72, 14], [62, 60], [50, 110], [54, 260], [-54, 260], [-50, 110], [-62, 58], [-74, 14]], .45), C[0], C[1], -13, -7, { shade: () => {
      for (let i = 0; i < 4; i++) { const fx = -46 + i * 31, fy = -36 + [4, -2, 1, 12][i]; ctx.fillStyle = rgba(mixc(C[2], '#ffffff', .25 * k), .8); smooth([[fx - 11, fy - 2], [fx, fy - 10], [fx + 11, fy - 2], [fx, fy + 2]], true, .6); ctx.fill(); line([[fx - 11, fy + 5], [fx, fy + 9], [fx + 11, fy + 5]], 2.2, rgba(OL, .26)); line([[fx, fy + 18], [fx * .8, 24], [fx * .62, 78]], 3.6 + 1.6 * k, rgba(C[1], .55 + .4 * k)); if (i < 3) { ctx.fillStyle = rgba(kk, .2 + .12 * k); smooth([[fx + 15, fy + 2], [fx + 19, fy + 16], [fx * .8 + 13, 26], [fx + 11, fy + 14]], true, .5); ctx.fill(); } }
      line([[-34, 104], [-14, 66], [4, 44], [10, 16]], 2.8, rgba('#6f5a78', .34)); line([[-14, 66], [-26, 36]], 2.2, rgba('#6f5a78', .3)); line([[-46, 122], [0, 130], [46, 122]], 2.4, rgba(OL, .26)); line([[-44, 131], [0, 139], [42, 131]], 2, rgba(OL, .18)); ctx.fillStyle = rgba('#1c0a08', .5); smooth([[-70, 168], [0, 186], [70, 168], [80, 280], [-80, 280]], true, .3); ctx.fill(); } });
    ctx.restore();
  }); ctx.restore();
}
