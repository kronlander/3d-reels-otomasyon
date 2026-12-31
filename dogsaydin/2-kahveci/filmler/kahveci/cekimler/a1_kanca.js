// a1_kanca.js : kanca, c01–c10 (0–15.8 sn). Vuruslar ve araya giren kisa cekimler a1_vurus.js'te
// ── yerel yardimcilar ───────────────────────────────────────────────────────────────────────
const a1_can = (a, b, x) => Math.sin(Math.PI * clamp((x - a) / (b - a)));   // 0→1→0 kabarma
// portre'nin bedeni sabit, basi ayri aynalanabilen hali (omuz ustunden bakis icin)
function a1_portre(o) {
  const K = PORTRE[o.kim || 'sen'], t = o.t || 0, C = { a: K.ten[0], g: K.ten[1], i: K.ten[2] }, br = Math.sin(t * 1.9 + (o.faz || 0));
  ctx.save(); ctx.translate(o.x, o.y); ctx.rotate(o.don || 0);
  olcek(o.s ?? 1, () => {
    ctx.save(); ctx.translate(0, br * 2.2); pGovde(o.giy || K.giy, o.renk || K.renk, K.iri || 1, C, t, o, K); ctx.restore();
    ctx.save(); ctx.translate(o.basX || 0, -40 + br * 3.2 + (o.basY || 0)); ctx.rotate((o.egik || 0) + br * .006); if (o.basYon === -1) ctx.scale(-1, 1); ctx.translate(0, 40);
    pBas(K, C, o, t, o.basi === undefined ? K.basi : o.basi); if (o.basOn) o.basOn(); ctx.restore();
    if (o.on) o.on();
  });
  ctx.restore();
}
// perspektif ahsap tezgah: arka kenar y0, one dogru acilan tahtalar
function a1_tezgah(y0, o = {}) {
  const A = o.a || '#7a4526', B = o.b || '#4a2716', vx = o.vx ?? 960, y1 = 1400;
  ctx.fillStyle = vgrad(y0, y1, [[0, mixc(A, B, .55)], [.3, A], [1, B]]); ctx.fillRect(-500, y0, W + 1000, y1 - y0);
  for (let i = -9; i < 10; i++) { const a = vx + i * 205, b = vx + i * 520, a2 = vx + (i + 1) * 205, b2 = vx + (i + 1) * 520; ctx.fillStyle = rgba(B, .1 + .34 * hash(i + 40)); poly([[a, y0], [a2, y0], [b2, y1], [b, y1]]); ctx.fill(); line([[a, y0], [b, y1]], 5, rgba(OL, .7), false); line([[a + 3, y0], [b + 7, y1]], 2.4, rgba('#d8915a', .28), false);
    for (let j = 0; j < 4; j++) { const u = .15 + .7 * hash(i * 5 + j), P = []; for (let q = 0; q < 6; q++) { const v = (hash(i + j * 3) * .4) + q * .11; P.push([lerp(lerp(a, a2, u), lerp(b, b2, u), v) + Math.sin(q * 2 + i) * 7 * v, lerp(y0, y1, v)]); } line(P, 2.6, rgba(OL, .24)); } }
  ctx.fillStyle = rgba('#ffcf8a', .5); ctx.fillRect(-500, y0 - 4, W + 1000, 5); ctx.fillStyle = OL; ctx.fillRect(-500, y0 - 9, W + 1000, 5);
}
// kahve cekirdegi
function a1_cekirdek(x, y, r, a, o = {}) { ctx.save(); ctx.translate(x, y); ctx.rotate(a); olcek(r / 20, () => { cel(P_ell(0, 0, 22, 15), o.col || '#6b3c20', o.sh || '#40200f', 6, -4, { lw: 3.6 }); line([[-19, 1], [-7, -4], [6, 4], [19, -1]], 3.4, '#24100a'); }); ctx.restore(); }
// buyuk, zengin fincan (kitteki fincanla ayni oran ve renkler). (0,0) orta, 170 px genis
function a1_fincan(x, y, s, t, o = {}) {
  const g = P_smooth([[-86, -78], [-84, -20], [-62, 44], [-36, 70], [-38, 84], [38, 84], [36, 70], [62, 44], [84, -20], [86, -78]], .4), c = PAL.cini, d = o.dolu ?? 1, tit = o.titre || 0;
  ctx.save(); ctx.translate(x, y); ctx.rotate(o.don || 0);
  olcek(s, () => {
    cel(g, PAL.porselen, PAL.porselenSh, 36, 0, { shade: () => {
      ctx.fillStyle = rgba('#8f8a96', .32); smooth([[-100, -90], [-66, -90], [-60, -10], [-40, 50], [-20, 90], [-100, 90]], true, .4); ctx.fill();
      for (const [yy, h] of [[-54, 4], [-46, 1.8], [54, 1.8], [59, 4]]) { ctx.fillStyle = c; smooth([[-100, yy - 4], [0, yy + 7], [100, yy - 4], [100, yy - 4 + h], [0, yy + 7 + h], [-100, yy - 4 + h]], true, .5); ctx.fill(); }
      // kivrik dal + cicekler
      ctx.strokeStyle = PAL.ciniSh; ctx.lineWidth = 2.2; ctx.beginPath(); for (let i = 0; i <= 40; i++) { const px = -90 + i * 4.5, py = 8 + Math.sin(i * .46 + .4) * 13 + (1 - Math.pow(px / 90, 2)) * 5; i ? ctx.lineTo(px, py) : ctx.moveTo(px, py); } ctx.stroke();
      for (let i = -2; i <= 2; i++) { const cx = i * 38 + 2, cy = 10 + (i % 2 ? -7 : 6), q = 1 - Math.abs(i) * .13;
        for (let a = 0; a < 6; a++) { const an = a * TAU / 6 - 1.57; ctx.fillStyle = c; ctx.beginPath(); ctx.ellipse(cx + Math.cos(an) * 10 * q, cy + Math.sin(an) * 10.5, 7.4 * q, 5, an, 0, TAU); ctx.fill(); ctx.fillStyle = '#5f9ad0'; ctx.beginPath(); ctx.ellipse(cx + Math.cos(an) * 11 * q, cy + Math.sin(an) * 11.5, 3.6 * q, 2, an, 0, TAU); ctx.fill(); }
        ctx.fillStyle = '#c23b2e'; ctx.beginPath(); ctx.arc(cx, cy, 4.6, 0, TAU); ctx.fill(); ctx.fillStyle = '#f3b09a'; ctx.beginPath(); ctx.arc(cx + 1.4, cy - 1.4, 1.5, 0, TAU); ctx.fill();
        for (const [dx, dy, an] of [[18, -22, -.7], [19, 21, .7], [-19, -20, .7]]) { ctx.fillStyle = PAL.ciniSh; ctx.beginPath(); ctx.ellipse(cx + dx * q, cy + dy, 9 * q, 3.4, an, 0, TAU); ctx.fill(); } }
      ctx.fillStyle = 'rgba(255,255,255,.85)'; smooth([[62, -44], [70, -46], [66, -6], [54, 26], [50, 24], [59, -10]], true, .5); ctx.fill();
    } });
    ink(P_ell(0, -78, 86, 22), '#fbf7ee', { shade: () => {
      ctx.fillStyle = PAL.porselenSh; ctx.beginPath(); ctx.ellipse(0, -75, 78, 17.5, 0, 0, TAU); ctx.fill(); ctx.fillStyle = rgba('#8a7f78', .6); ctx.beginPath(); ctx.ellipse(-8, -78, 72, 15, 0, 0, TAU); ctx.fill();
      if (d > 0) { const cy = -72 + (1 - d) * 24, R = lerp(58, 76, d), r = lerp(12, 16.4, d); ctx.save(); ctx.beginPath(); ctx.ellipse(0, cy, R, r, 0, 0, TAU); ctx.clip(); ctx.fillStyle = '#3a1c0e'; ctx.fillRect(-100, cy - 30, 200, 60);
        ctx.fillStyle = '#a9693a'; ctx.beginPath(); ctx.ellipse(0, cy, R, r, 0, 0, TAU); ctx.ellipse(3, cy + 1, R * .87, r * .82, 0, 0, TAU, true); ctx.fill();
        ctx.fillStyle = '#5b2f18'; ctx.beginPath(); ctx.ellipse(12, cy + 3, R * .6, r * .55, 0, 0, TAU); ctx.fill(); ctx.fillStyle = '#35190c'; ctx.beginPath(); ctx.ellipse(4, cy + 1.5, R * .52, r * .5, 0, 0, TAU); ctx.fill();
        for (let i = 0; i < 26; i++) { const a = hash(i + 3) * TAU + t * .25, q = .66 + .3 * hash(i + 8); ctx.fillStyle = i % 3 ? '#c98d55' : '#eecb95'; ctx.beginPath(); ctx.ellipse(Math.cos(a) * R * q, cy + Math.sin(a) * r * q, 2.4 + hash(i) * 4.4, 1 + hash(i + 5) * 1.4, 0, 0, TAU); ctx.fill(); }
        for (const p of o.halka || []) if (p > 0 && p < 1) { ctx.strokeStyle = rgba('#ffdca0', .85 * (1 - p)); ctx.lineWidth = 2.4 * (1 - p) + .5; ctx.beginPath(); ctx.ellipse(0, cy, R * (.08 + p * .95), r * (.08 + p * .95), 0, 0, TAU); ctx.stroke(); }
        ctx.fillStyle = 'rgba(255,196,116,.75)'; ctx.beginPath(); ctx.ellipse(38 + tit * 2, cy - 4 + tit, 17, 2.8, -.12, 0, TAU); ctx.fill(); ctx.restore(); }
    } });
    if (o.on) o.on();
  });
  ctx.restore();
}

// ── c01 : karakter isigin icinden gelir, basini bize cevirir, adi cakilir ───────────────────
function c01(lt, dur, t) {
  const AD = .76, c = camGlide(lt / dur, { x: 935, y: 566, s: 1.0, r: -.016 }, { x: 1000, y: 516, s: 1.13, r: .006 }), kay = eio((lt - .22) / .44), X = lerp(985, 1235, kay);
  bulanik(9, () => cam(c, () => {
    sokak(c, t, 'gece', { kacis: [560, 780], ay: [745, 300, 215], fener: false });
    ctx.fillStyle = 'rgba(8,8,34,.30)'; ctx.fillRect(-400, -300, 2800, 1800); glow(745, 300, 560, '#b4c4ff', .36); glow(1500, 760, 1150, '#ff7a22', .75 + .06 * Math.sin(t * 11)); glow(1260, 300, 700, '#ff9a3f', .5); alev(900, 2150, 1010, 560, t, 4, { duman: false }); fener(1750, -96, 2.3, t, { r: 520, a: .5 });
  }));
  { const L = layer('a1dv'), g = L.getContext('2d'); g.setTransform(ctx.getTransform()); withCtx(g, () => cam(c, () => { for (const i of [1, 0, 2]) { const k = ss(-.5 + i * .1, 1.7, lt); a1_devriye(lerp(430, 230, k) + i * lerp(70, 180, k), lerp(790, 868, k) + (i === 1 ? -14 : 0) - Math.abs(Math.sin(t * 7 + i)) * 10, lerp(.5, 1.18, k), t, i); } }));
    ctx.save(); baseT(); ctx.filter = `blur(${3.4 * SC}px)`; ctx.drawImage(L, 0, 0, W, H); ctx.restore(); }
  const q = clamp((lt - .30) / .24), donus = q >= .5, fx = q < .5 ? lerp(.5, -2.1, eio(q * 2)) : lerp(-2.1, -1.35, eo(q * 2 - 1)), kr = 1 - ss(.02, .34, lt), u = lt - AD, sk = u > 0 ? Math.exp(-u * 10) : 0;
  cam(c, () => {
    isik({ ton: '#b592ae', a: .46, rim: '#ff9a35', yon: [1, -.12], w: 15, hale: 1, rim2: '#ffb25a', yon2: [-1, -.35], w2: 8, kara: .55 * kr, karaCol: '#120810' }, () => {
      a1_portre({ kim: 'sen', x: X, y: 806 + 10 * sk + 90 * (1 - eo(lt / .34)), s: lerp(1.86, 1.56, eo(lt / .34)), t, don: lerp(.02, -.03, kay), basYon: donus ? -1 : 1, basX: lerp(0, -10, kay), basY: 6 * a1_can(.30, .54, lt) + 8 * sk, fx, egik: lerp(.05, -.03, kay) + .012 * Math.sin(t * 1.3), kas: lerp(.1, .85, ss(.5, .74, lt)), bak: donus ? [lerp(-.1, .12, ss(.5, .7, lt)), .02] : [lerp(.5, -.9, ss(.2, .32, lt)), .05], kirp: q > .2 && q < .8 ? 1 : 0, agiz: lt > .9 ? 'gulus' : 'sikik' });
    });
    const ex = X + 175, ey = lerp(1420, 916, eo((lt - .02) / .50)) + Math.sin(t * 2.2) * 3 + 16 * sk;
    isik({ ton: '#c09ab0', a: .42, rim: '#ff9a35', yon: [1, -.1], w: 12, hale: .8 }, () => elTut({ x: ex, y: ey, s: 1.26, t, kolAci: 1.22, don: -.04 + .03 * Math.sin(t * 1.4) }));
    buhar(ex - 6, ey - 108, 380, t, .6, { n: 3, w: 54, kal: 24 });
  });
  specks(3, 46, t, 'ember', { speed: -120 }); finish(t, { vig: .5 }); cakAd('KAHVECİ', '(yani sen)', 486, 420, u, { size: 178 });
}

// ── c02 : suc aleti ─────────────────────────────────────────────────────────────────────────
function c02(lt, dur, t) {
  const HIT = .97, IN = .21, c = camGlide(lt / dur, { x: 985, y: 540, s: 1.02, r: .012 }, { x: 950, y: 560, s: 1.13, r: -.006 }), h = lt - HIT, v = lt - IN, sars = h > 0 ? Math.exp(-h * 9) : 0;
  bulanik(13, () => { cam({ x: 720 + lt * 20, y: 470, s: 1.45 }, () => dukkan({ x: 720, y: 470 }, t, { mod: 'kahve', isik: 'gece' })); });
  cam(c, () => {
    glow(1650, 420, 800, PAL.kor, .4 + .04 * Math.sin(t * 9));
    a1_tezgah(600); glow(1500, 760, 900, '#ff9a4a', .34);
    // fincanin altinda ferman kagidi
    ctx.save(); ctx.translate(930, 890); ctx.rotate(-.035); ctx.scale(1, .44); belge(0, 0, 1420, 860, 0, (w, hh) => { ctx.save(); ctx.globalAlpha = .75; for (let i = 0; i < 9; i++) satir(70, w - 70, 90 + i * 84, i + 3, '#4a2f1a', 7); ctx.restore(); }, { col: '#ecd9b0' }); ctx.restore();
    ctx.save(); ctx.translate(1420, 960); ctx.scale(1, .62); ink(P_smooth(Array.from({ length: 14 }, (_, i) => [Math.cos(i / 14 * TAU) * (74 + 9 * hash(i)), Math.sin(i / 14 * TAU) * (74 + 9 * hash(i + 3))]), .5), '#a3221d', { shade: () => { ctx.fillStyle = '#741512'; ctx.beginPath(); ctx.arc(-12, 14, 70, 0, TAU); ctx.arc(8, -8, 66, 0, TAU, true); ctx.fill(); } }); ctx.strokeStyle = '#741512'; ctx.lineWidth = 6; ctx.beginPath(); ctx.arc(0, 0, 44, 0, TAU); ctx.stroke(); ctx.fillStyle = '#c94438'; smooth([[0, -32], [11, -10], [30, 0], [11, 10], [0, 32], [-11, 10], [-30, 0], [-11, -10]], true, .3); ctx.fill(); ctx.restore();
    // cekirdekler ziplar
    for (const [x, y, r, a, i] of [[330, 760, 26, .4, 1], [262, 830, 28, 1.5, 2], [420, 806, 25, -.6, 3], [1530, 742, 24, .9, 4], [1616, 800, 29, -.3, 5], [1690, 730, 23, 2, 6]]) { const z = v > 0 && v < .30 ? Math.sin(Math.PI * v / .30) * (60 + 40 * hash(i)) : h > 0 ? Math.max(0, Math.sin(Math.min(Math.PI, h * (11 + i * .7)))) * (34 + 26 * hash(i)) : 0; ctx.fillStyle = 'rgba(20,8,4,.4)'; ctx.beginPath(); ctx.ellipse(x - 8, y + 14, 28, 9, 0, 0, TAU); ctx.fill(); a1_cekirdek(x, y - z, r, a + z * .03, {}); }
    const zip = v < 0 ? -740 * (1 - Math.pow(clamp(lt / IN), 2)) : h > 0 ? -Math.sin(Math.min(Math.PI, h * 13)) * 20 : v < .16 ? -Math.sin(Math.PI * v / .16) * 26 : 0, X = 955, Y = 548;
    ctx.fillStyle = `rgba(30,10,4,${.42 * Math.pow(clamp(lt / IN), 2)})`; smooth([[1100, 806], [960, 852], [700, 868], [430, 850], [520, 806], [800, 780]], true, .5); ctx.fill();
    isik({ ton: '#ffc08a', a: .42, rim: '#ffb35a', yon: [1, -.15], w: 9, hale: .5 }, () => a1_fincan(X, Y + zip, 3.15, t, { titre: Math.sin(t * 46) * (.35 + ss(.2, .9, lt)), don: sars * .03 * Math.sin(h * 40) + (v < 0 ? .10 * (1 - lt / IN) : .05 * Math.exp(-v * 9) * Math.sin(v * 44)), halka: [IN, IN + .14, IN + .30, IN + .5, HIT].flatMap(p => [(lt - p) / .55, (lt - p - .1) / .55]) }));
    if (v > 0) { buhar(X, Y - 280, 420, t, .55 * ss(0, .2, v), { n: 3, w: 120, kal: 40 }); vurHalka(X, Y + 262, 640, v, { yas: .26, w: 24, n: 20 }); for (let i = 0; i < 9; i++) if (v < .5) { const a = -Math.PI * (.12 + .76 * (i + .6 * hash(i + 3)) / 8.6), w2 = 560 + 420 * hash(i + 7), px = X + Math.cos(a) * w2 * v * .9 + Math.cos(a) * 120, py = Y - 250 + Math.sin(a) * w2 * v + 1900 * v * v; cel(P_ell(px, py, 9 + 8 * hash(i), 12 + 8 * hash(i + 1)), '#6b3a1f', '#3f1f10', 4, -3, { lw: 3 }); } }
    if (h > 0) { // tac gibi sicrayan kahve: tek parca perde, uclarindan damlalar kopar
      const yk = Math.sin(Math.PI * clamp(h / .40)), n = 6, B = [], D = []; for (let i = 0; i <= n; i++) { const u = i / n * 2 - 1, H2 = (120 + 110 * hash(i * 5 + 2)) * yk * (1 - .25 * u * u), bx = X + u * 176, tx = bx + u * 74 * yk + (hash(i) - .5) * 26, ty = Y - 236 - H2; if (i) B.push([X + (u - 1 / n) * 176 + (u - 1 / n) * 26 * yk, Y - 236 - H2 * .30]); B.push([tx - 13, ty + H2 * .3], [tx, ty], [tx + 13, ty + H2 * .3]); D.push([tx, ty, u]); }
      if (yk > .03) { const P = P_smooth([[X - 196, Y - 226], ...B, [X + 196, Y - 226], [X + 90, Y - 200], [X - 90, Y - 200]], .5); cel(P, '#6b3a1f', '#3f1f10', 12, -8, { lw: 3.6, shade: () => { ctx.strokeStyle = 'rgba(222,160,98,.8)'; ctx.lineWidth = 5; for (const [a, b] of D) { ctx.beginPath(); ctx.moveTo(a + 4, b + 16); ctx.quadraticCurveTo(a + 6, (b + Y - 226) / 2, lerp(a, X, .16) + 4, Y - 236); ctx.stroke(); } } }); }
      D.forEach(([tx, ty, u], i) => { for (let j = 0; j < 2; j++) { const v = 560 + 330 * hash(i * 3 + j), r = (j ? 7 : 12) + 7 * hash(i + j * 9), x = X + u * 190 + u * (430 + j * 260) * h, y = Y - 262 - v * h * (j ? 1.25 : 1) + 1050 * h * h, sq = 1 + .35 * clamp(1 - h * 4); cel(P_ell(x, y, r / Math.sqrt(sq), r * sq), '#6b3a1f', '#3f1f10', 5, -4, { lw: 3.2 }); } }); }
  });
  // damga: hizlanarak iner
  const k = clamp((lt - (HIT - .15)) / .15); if (k > 0) { ctx.save(); ctx.translate(972, 838); const z = lerp(2.5, 1, ei(k)) * (1 + sars * .035); ctx.scale(z, z); stamp('SUÇ ALETİ', 0, 0, 1, { size: 138, ang: -6, alpha: lerp(.15, .96, k), col: '#c4211a' }); ctx.restore(); }
  specks(8, 26, t, 'ember'); finish(t);
}

// ── c03 : damlarda kacis ────────────────────────────────────────────────────────────────────
function a1_bacak(th, kn) { const D = [Math.sin(th) * 98, Math.cos(th) * 98], a = th - kn, B = [D[0] + Math.sin(a) * 100, D[1] + Math.cos(a) * 100]; return { D, B, a }; }
function a1_kosan(x, yer, s, faz, uc, kalk, t) {
  const L = [a1_bacak(lerp(.18 + .9 * Math.sin(faz), 1.32, uc), lerp(.3 + 1.15 * Math.max(0, Math.cos(faz)), .62, uc)), a1_bacak(lerp(.18 + .9 * Math.sin(faz + Math.PI), -1.12, uc), lerp(.3 + 1.15 * Math.max(0, Math.cos(faz + Math.PI)), .42, uc))];
  const alt = Math.max(L[0].B[1], L[1].B[1]) + 14; ctx.save(); ctx.translate(x, yer - (alt + kalk) * s);
  olcek(s, () => { const F = '#0a0e22', f = (p) => { p(); ctx.fillStyle = F; ctx.fill(); }, ru = Math.sin(t * 17) * 10, ru2 = Math.sin(t * 17 + 1.4) * 14;
    for (const b of [L[1], L[0]]) { f(P_limb([0, -6], b.D, 38, 25)); f(P_limb(b.D, b.B, 24, 14)); const u = [Math.cos(b.a), -Math.sin(b.a)], v = [Math.sin(b.a), Math.cos(b.a)]; f(P_smooth([[b.B[0] - u[0] * 14 - v[0] * 6, b.B[1] - u[1] * 14 - v[1] * 6], [b.B[0] - u[0] * 16 + v[0] * 14, b.B[1] - u[1] * 16 + v[1] * 14], [b.B[0] + u[0] * 40 + v[0] * 15, b.B[1] + u[1] * 40 + v[1] * 15], [b.B[0] + u[0] * 46 + v[0] * 4, b.B[1] + u[1] * 46 + v[1] * 4], [b.B[0] + u[0] * 14 - v[0] * 10, b.B[1] + u[1] * 14 - v[1] * 10]], .5)); }
    // ucusan etek: iki parca
    f(P_smooth([[34, -60], [30, 14], [-10, 40], [-92, 34 + ru], [-168, 6 + ru2], [-226, -30 + ru], [-196, -44 + ru * .6], [-120, -40], [-40, -84]], .5));
    f(P_smooth([[-10, -100], [-20, -20], [-86, 2 - ru], [-150, -34 - ru2], [-196, -78 - ru], [-158, -84 - ru * .5], [-70, -86]], .5));
    // arka kol: dengede, geriye savrulur
    f(P_limb([48, -156], [-30, -150 - 16 * uc], 24, 18)); f(P_limb([-30, -150 - 16 * uc], [-92, -196 - 26 * uc], 18, 12)); f(P_ell(-101, -204 - 26 * uc, 16, 15));
    // govde
    f(P_smooth([[-34, 10], [-38, -60], [-6, -140], [34, -184], [74, -186], [90, -150], [70, -80], [42, 12], [4, 22]], .45));
    // gugum: gogsune bastirdigi bakir ibrik (one tasar, ay onunde okunur)
    ctx.save(); ctx.translate(140, -66); ctx.rotate(.13 + Math.sin(t * 15) * .02); f(P_smooth([[-15, -98], [-19, -78], [-50, -38], [-56, 6], [-40, 36], [40, 36], [56, 6], [50, -38], [19, -78], [15, -98]], .4)); f(P_smooth([[-22, -96], [0, -116], [22, -96]], .5)); f(P_ell(0, -121, 6.5, 6.5)); f(P_smooth([[40, -46], [84, -84], [112, -92], [114, -78], [92, -62], [52, -4]], .35)); ctx.restore();
    // on kol gugumu sarar
    f(P_limb([62, -154], [76, -70], 25, 19)); f(P_limb([76, -70], [166, -34], 19, 14)); f(P_ell(178, -30, 17, 14));
    // bas
    ctx.save(); ctx.translate(84, -206); ctx.rotate(.12); f(P_limb([-14, 34], [0, 0], 20, 22)); f(P_smooth([[-34, -24], [-30, 14], [-6, 36], [18, 38], [30, 26], [30, 14], [44, 6], [33, -10], [34, -30], [0, -44]], .42)); f(P_smooth([[-46, -18], [-44, -50], [-8, -74], [30, -62], [44, -28], [40, -14], [0, -24]], .45)); f(P_smooth([[18, 8], [38, 9], [43, 16], [30, 18]], .4));
    f(P_smooth([[-36, -34], [-74, -40 + ru * .7], [-112, -28 + ru2], [-150, -34 + ru], [-114, -12 + ru2], [-74, -20 + ru * .7], [-38, -12]], .5)); ctx.restore();
  }); ctx.restore();
}
// kiremit dam: ust sirt cizgisi y, sacak y+h; kenar: hangi yaninda bosluk var
function a1_dam(x0, x1, y, h, seed, o = {}) {
  const col = '#1c2350', sh = '#12183a', hi = '#5d70c8', sx = o.sola ? -1 : 1;
  ctx.fillStyle = '#0e1230'; ctx.fillRect(x0 + 26, y + h - 10, x1 - x0 - 52, 900);
  for (let i = 0; i < 16; i++) { ctx.fillStyle = rgba('#070a1e', .5); ctx.fillRect(x0 + 26, y + h + 30 + i * 46, x1 - x0 - 52, 4); }
  const n = 5; for (let r = n - 1; r >= 0; r--) { const ya = y + r * h / n, w = 46; for (let x = x0 - 10 + (r % 2) * w / 2, i = 0; x < x1 + 10; x += w, i++) { const u = hash(seed + r * 31 + i); ink(P_smooth([[x - w / 2, ya - 4], [x + w / 2, ya - 4], [x + w / 2 - 2, ya + h / n + 4], [x, ya + h / n + 17], [x - w / 2 + 2, ya + h / n + 4]], .35), mixc(col, sh, .2 + .7 * u), { lw: 2.6, col: '#080b20', shade: () => { ctx.fillStyle = rgba(hi, .16 + .16 * u); ctx.fillRect(x + (sx > 0 ? 6 : -14), ya - 4, 8, h); } }); } }
  for (let x = x0 - 6, i = 0; x < x1 + 6; x += 58, i++) { ctx.fillStyle = '#232c60'; smooth([[x - 4, y + 10], [x, y - 12], [x + 30, y - 18], [x + 62, y - 10], [x + 62, y + 10]], true, .45); ctx.fill(); ctx.strokeStyle = '#080b20'; ctx.lineWidth = 2.6; ctx.stroke(); line([[x + 4, y - 12], [x + 30, y - 17], [x + 56, y - 11]], 3, '#8fa4ff'); }
}
function a1_devriye(x, y, s, t, i) { ctx.save(); ctx.translate(x, y); olcek(s, () => { const b = Math.sin(t * 9 + i * 2) * 5; ctx.translate(0, b); glow(74, -214, 230, '#ff9a3a', .6);
  cel(P_smooth([[-62, 200], [-58, -40], [-30, -72], [30, -72], [58, -40], [62, 200]], .35), '#5a1c2a', '#331020', -16, 0); cel(P_limb([48, -40], [76, -118], 19, 15), '#5a1c2a', '#331020', -8, 0); cel(P_seg([80, -100], [70, -196], 13, 15, 4), '#6b4226', '#3b2212', 4, 0); flame(72, -186, 82, t, i * 3); cel(P_ell(77, -122, 15, 14), '#c98f62', '#8a5434', -5, 0);
  cel(P_ell(0, -92, 32, 34), '#b57f56', '#7a4a30', -10, 0); cel(P_smooth([[-36, -98], [-34, -180], [-8, -206], [26, -196], [36, -100], [0, -90]], .35), '#f3ecdc', '#a9a2b4', -16, 0); cel(P_smooth([[-20, -202], [-44, -186], [-62, -90], [-54, -26], [-30, -30], [-30, -110], [-14, -170]], .4), '#f3ecdc', '#a9a2b4', -8, 0); ctx.fillStyle = '#dba33e'; ctx.fillRect(-35, -118, 70, 12); }); ctx.restore(); }
function c03(lt, dur, t) {
  lt += .28; dur = .98; const IN = .70;
  const c = camGlide(lt / dur, { x: 900, y: 548, s: 1.02, r: .012 }, { x: 1010, y: 530, s: 1.09, r: .012 });
  cam(c, () => {
    para(c, .25, () => { gok(c, t, 'gece', { ufuk: 900 }); const x = 965, y = 372, r = 336; glow(x, y, r * 2.4, '#9fb2ff', .5); ctx.fillStyle = '#eef1fc'; ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fill(); ctx.save(); ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.clip(); ctx.fillStyle = '#d3daf0'; for (const [a, b, q] of [[-.42, -.3, .2], [.28, .22, .25], [.42, -.42, .13], [-.2, .42, .15], [-.62, .16, .1], [.08, -.55, .1], [.66, .06, .09]]) { ctx.beginPath(); ctx.arc(x + a * r, y + b * r, q * r, 0, TAU); ctx.fill(); } ctx.fillStyle = 'rgba(190,200,236,.5)'; ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.arc(x + 50, y - 40, r, 0, TAU, true); ctx.fill('evenodd'); ctx.restore();
      for (const [bx, by, w] of [[640, 520, 420], [1330, 250, 360], [1220, 590, 300]]) { ctx.fillStyle = 'rgba(38,49,95,.85)'; const X = bx + lt * 26; smooth([[X - w / 2, by], [X - w * .2, by - 17], [X + w * .1, by - 12], [X + w / 2, by], [X + w * .1, by + 12], [X - w * .25, by + 10]], true, .6); ctx.fill(); } });
    para(c, .5, () => { cami(400, 860, .9, '#18204a', 4); cami(1580, 870, .8, '#18204a', 2); evler(-300, 2300, x => 850 + 20 * Math.sin(x * .004), 5, '#161d44', '#10163a', '#ffc766', 60); });
    para(c, .8, () => { ctx.fillStyle = '#12183a'; ctx.fillRect(700, 850, 560, 500); glow(980, 1060, 420, '#ff8a2e', .55); ctx.fillStyle = '#241a34'; poly([[820, 1400], [1160, 1400], [1020, 900], [960, 900]]); ctx.fill(); });
    for (let i = 0; i < 3; i++) a1_devriye(880 + i * 92 + lt * 40, 1070 + (i % 2) * 26, .62, t, i);
    a1_dam(-420, 800, 716, 118, 3); a1_dam(1130, 2400, 742, 118, 9, { sola: 1 });
    // tek yanan pencere + baca
    ink(P_rr(1300, 930, 118, 160, 6), '#080b20'); ink(P_rr(1312, 942, 94, 140, 4), '#ffc863'); line([[1359, 942], [1359, 1080]], 5, '#080b20', false); line([[1312, 1000], [1406, 1000]], 5, '#080b20', false); glow(1359, 1010, 240, PAL.mum, .5);
    cel(P_rr(1640, 560, 96, 190, 5), '#232c60', '#141a40', -20, 0, { col: '#080b20' }); cel(P_rr(1626, 540, 124, 30, 5), '#2c3670', '#141a40', -20, 0, { col: '#080b20' }); buhar(1688, 540, 300, t, .22, { n: 2, w: 40, kal: 46, col: '#8fa0d8' });
    cel(P_rr(250, 566, 84, 156, 5), '#232c60', '#141a40', -20, 0, { col: '#080b20' }); cel(P_rr(238, 548, 108, 28, 5), '#2c3670', '#141a40', -20, 0, { col: '#080b20' });
    ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = 'rgba(255,138,46,.16)'; ctx.fillRect(760, 850, 30, 600); ctx.fillRect(1146, 876, 30, 600); ctx.restore();
    const x = lerp(712, 1390, lt / .98), u = ss(.16, .32, lt) * (1 - ss(.62, .74, lt)), hv = clamp((lt - .2) / .5), kalk = Math.sin(Math.PI * hv) * 118, yer = lerp(706, 732, ss(.4, .7, lt));
    isik({ kara: 1, karaCol: '#080b1e', rim: '#c4d0ff', yon: [-.35, -1], w: 4, hale: .25, ic: 0 }, () => a1_kosan(x, yer, 1.12, 1.1 + lt * 15, u, kalk, t));
    for (let i = 0; i < 4; i++) { const t0 = .24 + i * .075, tt = lt - t0; if (tt < 0 || tt > .42) continue; const X0 = lerp(712, 1390, t0 / .98) + 282, Y0 = lerp(706, 732, ss(.4, .7, t0)) - 352 - Math.sin(Math.PI * clamp((t0 - .2) / .5)) * 118; ctx.fillStyle = '#080b1e'; ctx.beginPath(); ctx.ellipse(X0 + tt * (560 + 60 * hash(i)), Y0 - 190 * tt + 1500 * tt * tt, 6 - i * .5, 10 - i, -.5 + tt * 2, 0, TAU); ctx.fill(); }
    { const v = lt - IN, xi = lerp(712, 1390, IN / .98) + 20; vurHalka(xi, 732, 230, v, { yas: .3, w: 16, col: '#c4d0ff' }); parcala(xi, 726, 14, v, { cols: ['#3a4690', '#232c60', '#5d70c8'], hiz: 820, boy: 17, seed: 5, yay: 130 }); bulut(xi, 742, 170, v / .42, { col: '#7f8cd0', n: 9 }); }
  });
  specks(6, 18, t, 'ember', { box: [600, 500, 700, 700] }); finish(t);
}

// ── c04 : masum berber dukkani ──────────────────────────────────────────────────────────────
function a1_kedi(x, y, s, t, o = {}) {   // oturan kedi, taban ortasi (x,y), 200 px boy, sola bakar
  const b = o.bak || 0, k = Math.sin(t * 2.4) * .16 + (o.kuyruk || 0); ctx.save(); ctx.translate(x, y); olcek(s, () => {
    const A = '#d08a4a', S = '#96592c', cz = (P, w = 5) => line(P, w, '#7d4522');
    cel(P_smooth([[40, -14], [86, -10], [124, -34 - k * 60], [132, -80 - k * 120], [116, -112 - k * 130], [104, -100 - k * 120], [110, -70 - k * 70], [92, -38], [50, -36]], .5), A, S, 0, 8);
    cel(P_smooth([[-26, -118], [16, -124], [48, -84], [62, -30], [54, 0], [-34, 0], [-40, -46]], .5), A, S, -14, 0, { shade: () => { for (const q of [-96, -74, -52]) cz([[30, q], [48, q + 8], [64, q + 6]]); ctx.fillStyle = '#f1e2cb'; smooth([[-34, -100], [-14, -96], [-8, -50], [-22, -16], [-44, -30]], true, .5); ctx.fill(); } });
    cel(P_smooth([[-38, -50], [-22, -52], [-18, -8], [-14, 0], [-44, 0], [-42, -10]], .4), A, S, -5, 0); cel(P_smooth([[-14, -46], [4, -46], [6, -8], [10, 0], [-18, 0], [-14, -10]], .4), A, S, -5, 0);
    ctx.save(); ctx.translate(-14, -140); ctx.rotate(-.05 + b * .1); for (const [q, w] of [[-34, -1], [30, 1]]) { cel(P_smooth([[q - 16, -22], [q + w * 4, -64], [q + 18, -24]], .15), A, S, -4, 0); ctx.fillStyle = '#c57f72'; poly([[q - 6, -26], [q + w * 3, -50], [q + 9, -27]]); ctx.fill(); }
    cel(P_smooth([[-50, -4], [-40, -34], [0, -44], [40, -34], [50, -2], [28, 28], [0, 34], [-28, 28]], .5), A, S, -12, 0, { shade: () => { for (const q of [-12, 0, 12]) cz([[q, -46], [q * .8, -26]], 5); ctx.fillStyle = '#f1e2cb'; smooth([[-22 - b * 6, 6], [0 - b * 6, 0], [20 - b * 6, 6], [18, 34], [-20, 34]], true, .5); ctx.fill(); } });
    for (const q of [-20, 18]) { const g = o.goz ?? 1; ink(P_ell(q - 4 - b * 6, -6, 11, 11 * g), '#d8ee7c', { lw: 3 }); ctx.fillStyle = '#10180a'; ctx.beginPath(); ctx.ellipse(q - 4 - b * 11, -6, o.iri ? 6 : 3, 9 * g, 0, 0, TAU); ctx.fill(); ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(q - 1 - b * 9, -10, 2.2, 0, TAU); ctx.fill(); }
    ctx.fillStyle = '#b8564e'; poly([[-9 - b * 7, 8], [1 - b * 7, 8], [-4 - b * 7, 14]]); ctx.fill(); line([[-14 - b * 7, 20], [-4 - b * 7, 15], [6 - b * 7, 20]], 2.6, OL); for (const w of [-1, 1]) for (const q of [0, 6]) line([[w * 22 - 4, 13 + q], [w * 56 - 4, 8 + q * 2.2]], 1.6, 'rgba(255,255,255,.6)');
    ctx.restore(); }); ctx.restore();
}
// kafesli pencerenin arkasinda kahve icen golgeler. egil 0…1: hepsi asagi siner
function a1_pencere(x, y, w, h, t, egil, seed) {
  pencere(x, y, w, h, '#ffc863', { ic: () => { glow(x + w / 2, y + h * .55, h * .8, '#fff0b0', .5);
    for (let i = 0; i < 2; i++) { const px = x + w * (.27 + i * .47), b = Math.sin(t * 2.2 + i * 2 + seed) * 4, py = y + h * (.50 + .08 * hash(i + seed)) + b + egil * h * .62, sg = i ? -1 : 1, ic = .5 + .5 * Math.sin(t * 3.4 + i * 2.6 + seed); ctx.fillStyle = '#6b3114';
      smooth([[px - 62, y + h + 200], [px - 56, py + 58], [px - 24, py + 34], [px + 24, py + 34], [px + 56, py + 58], [px + 62, y + h + 200]], true, .4); ctx.fill(); ctx.beginPath(); ctx.ellipse(px, py, 26, 32, 0, 0, TAU); ctx.fill(); ctx.beginPath(); ctx.ellipse(px, py - 28, 43, 20, .05 * sg, 0, TAU); ctx.fill(); ctx.beginPath(); ctx.ellipse(px, py - 45, 22, 16, 0, 0, TAU); ctx.fill();
      const cx = px + sg * lerp(56, 34, ic), cy = py + lerp(46, 12, ic); ctx.lineCap = 'round'; ctx.strokeStyle = '#6b3114'; ctx.lineWidth = 17; ctx.beginPath(); ctx.moveTo(px + sg * 44, py + 76); ctx.lineTo(cx + sg * 8, cy + 12); ctx.stroke(); poly([[cx - 17, cy - 15], [cx + 17, cy - 15], [cx + 10, cy + 12], [cx - 10, cy + 12]]); ctx.fill(); } } });
}
function c04(lt, dur, t) {
  const TAB = .71, tb = lt - TAB, yk = lt >= 1.10;
  const ac = eio((lt - .98) / .5) * .46, egil = eo((lt - .12) / .16) * (1 - eback((lt - 1.08) / .28)), c = yk ? camGlide((lt - 1.10) / (dur - 1.10), { x: 1066, y: 770, s: 1.86, r: .014 }, { x: 1052, y: 748, s: 2.04, r: .004 }) : camGlide(lt / 1.10, { x: 965, y: 540, s: 1.10 }, { x: 975, y: 520, s: 1.20 }), kb = tb > 0 && tb < .3 ? 1 : ss(1.02, 1.2, lt);
  cam(c, () => {
    cephe(c, t, { kapiAc: ac, pencereIsik: 1, ay: [1610, 210, 84], tabela: false });
    if (tb > -.16) para(c, .75, () => { const y = 196 + (tb < 0 ? -640 * (1 - Math.pow(1 + tb / .16, 2)) : 30 * Math.exp(-tb * 9) * Math.cos(tb * 40)); for (const q of [-187, 187]) { ctx.strokeStyle = OL; ctx.lineWidth = 9; ctx.beginPath(); ctx.moveTo(960 + q, 90); ctx.lineTo(960 + q, Math.max(92, y)); ctx.stroke(); } tabela('BERBER', 960, y, 520, { h: 150, sal: tb > 0 ? .07 * Math.exp(-tb * 4.5) * Math.sin(tb * 24) + .012 * Math.sin(t * 1.2) : -.05 }); if (tb > 0) { vurHalka(960, 270, 420, tb, { yas: .42, w: 20 }); for (const q of [-187, 187]) parcala(960 + q, 118, 6, tb, { hiz: 300, boy: 11, seed: 2 + q, d: .5, yay: 60 }); for (const q of [-187, 187]) bulut(960 + q, 112, 90, tb / .4, { col: '#b3a6cc', n: 6 }); } });
    para(c, .75, () => { a1_pencere(500, 420, 230, 260, t, egil, 1); a1_pencere(1190, 420, 230, 260, t, egil, 5);
      fener(790, 350, .82, t, { r: 330, a: .5 });
      // berberin bakir legeni ve havlular
      const sl = Math.sin(t * 1.5) * .04; ctx.save(); ctx.translate(1130, 408); ctx.rotate(sl); line([[0, 0], [0, 40]], 4, OL, false); ink(P_ell(0, 82, 42, 42), PAL.bakir, { shade: () => { ctx.fillStyle = PAL.bakirSh; ctx.beginPath(); ctx.arc(0, 82, 31, 0, TAU); ctx.fill(); ctx.fillStyle = PAL.bakirHi; ctx.beginPath(); ctx.arc(0, 82, 40, -2.6, -.9); ctx.arc(0, 82, 34, -.9, -2.6, true); ctx.fill(); } }); ink(P_ell(0, 124, 19, 14), '#2c2a50', { lw: 3.6 }); ctx.restore(); });
    para(c, .88, () => { // esik tasi + sizan isik
      cel(P_rr(820, 946, 290, 34, 6), '#4c5080', '#2c3058', 0, -12); if (ac > 0) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; const g = ctx.createLinearGradient(0, 960, 0, 1200); g.addColorStop(0, `rgba(255,176,80,${Math.min(1, 2.1 * ac)})`); g.addColorStop(1, 'rgba(255,176,80,0)'); ctx.fillStyle = g; poly([[1060 - 200 * ac * .8, 962], [1060, 962], [1390, 1300], [930, 1300]]); ctx.fill(); ctx.restore(); glow(1030, 760, 460, '#ffb04a', 1.1 * ac); }
      // sokak tarafinda bir sira, ustunde havlu
      cel(P_rr(1210, 846, 250, 22, 5), '#6a4a4a', '#3c2836', 0, -8); for (const q of [1232, 1426]) cel(P_rr(q, 866, 20, 92, 4), '#5a3e42', '#33222e', 8, 0); cel(P_smooth([[1372, 838], [1440, 838], [1444, 862], [1440, 926], [1378, 922], [1374, 860]], .25), '#d9d3e2', '#9c96b4', 14, 0, { shade: () => { ctx.fillStyle = '#a5443f'; ctx.fillRect(1360, 900, 100, 7); } });
    });
    if (ac > .02) buhar(1044, 700, 440, t, .6 * ss(0, .3, ac), { n: 3, w: 56, kal: 30, col: '#ffe2b8' });
    golge(1192, 970, 70, .45); isik({ ...ISIK.gece, a: .5, rim: kb > .3 ? '#ffb45a' : '#a9bbff', yon: [-1, -.3], w: 6 }, () => a1_kedi(1160, 970, .98, t, { bak: lerp(-1, kb > .5 ? .8 : -1, kb), iri: kb > .5, kuyruk: kb * .25, goz: kirp(t, 3) > .3 ? .2 : 1 }));
    // onden gecen kol: durup bakar, bir sey gormez, gecer gider
    const X = 660 - 500 * lt - 60 * a1_can(-.4, .9, lt), y = 906 - Math.abs(Math.sin(lt * 7.5)) * 16; if (X > -420) { glow(X + 60, 700, 620, '#ff8a2e', .10);
      isik({ ton: '#7f82c4', a: .74, rim: '#ffb04a', yon: [1, -.15], w: 8, hale: .55, rim2: '#9fb4ff', yon2: [-1, -.5], w2: 4, kara: .18, karaCol: '#0b0d24' }, () => portre({ kim: 'yeniceri', x: X, y, s: 1.02, t, faz: 2, yon: -1, don: -.02, egik: lerp(0, .05, a1_can(.2, .9, lt)), fx: lerp(.4, -1.4, a1_can(.18, .95, lt)), bak: [lt > .2 && lt < .82 ? -1 : .7, 0], kas: lt > .2 && lt < .86 ? .8 : .1, kirp: 0 })); }
  });
  specks(4, 22, t, 'dust', { col: '#c4d0ff' }); finish(t, { vig: .56 });
}

// ── c05 : perdeden uzanan el ────────────────────────────────────────────────────────────────
function a1_kumas(x0, x1, y0, y1, t, seed, col) { const n = Math.max(1, Math.round((x1 - x0) / 92)), P = [[x0, y0], [x1, y0]], d = i => Math.sin(t * 1.3 + i * .9 + seed) * 9; for (let i = n; i >= 0; i--) P.push([lerp(x0, x1, i / n) + d(i), y1]); cel(P_poly(P), col[0], col[1], 0, 0, { shade: () => { for (let i = 0; i < n; i++) { const a = lerp(x0, x1, i / n), q = (x1 - x0) / n, w = .34 + .22 * hash(i + seed); ctx.fillStyle = rgba(col[1], .88); poly([[a, y0], [a + q * w, y0], [a + q * (w + .06) + d(i), y1], [a + d(i), y1]]); ctx.fill(); ctx.fillStyle = rgba('#3a0c10', .4); poly([[a, y0], [a + q * .14, y0], [a + q * .16 + d(i), y1], [a + d(i), y1]]); ctx.fill(); ctx.fillStyle = rgba('#e0665a', .16); poly([[a + q * (w + .22), y0], [a + q * (w + .36), y0], [a + q * (w + .38) + d(i), y1], [a + q * (w + .24) + d(i), y1]]); ctx.fill(); } } }); }
// tiras kopugu: yanaktan ceneye kabarik beyaz (bas uzayinda)
function a1_sabun(t) {
  const R = [[-116, -204, 25], [-118, -160, 32], [-106, -112, 37], [-78, -70, 40], [-32, -42, 42], [20, -30, 43], [70, -42, 39], [106, -80, 33], [122, -124, 27], [126, -166, 20], [-88, -168, 27], [-78, -122, 34], [-44, -92, 32], [4, -72, 30], [52, -76, 26], [90, -108, 21]].map(([x, y, r], i) => [x, y, r + Math.sin(t * 2.2 + i * 1.7) * .9]);
  for (const [x, y, r] of R) { ctx.strokeStyle = OL; ctx.lineWidth = 9 * LWK; ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.stroke(); }
  for (const [x, y, r] of R) { ctx.fillStyle = '#d4d3df'; ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fill(); } for (const [x, y, r] of R) { ctx.fillStyle = '#fffefa'; ctx.beginPath(); ctx.arc(x + 5, y - 6, r * .88, 0, TAU); ctx.fill(); }
  for (const [x, y, r, a] of [[-98, -128, 17, 2.4], [-52, -66, 20, 2.0], [22, -46, 19, 1.6], [74, -66, 15, 1.2], [-84, -168, 12, 2.6]]) { ctx.strokeStyle = 'rgba(120,120,150,.55)'; ctx.lineWidth = 3; ctx.lineCap = 'round'; ctx.beginPath(); ctx.arc(x, y, r, a - .9, a + .7); ctx.stroke(); }
}
function c05(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 960, y: 560, s: 1.03 }, { x: 1020, y: 532, s: 1.12 }), e = eo((lt - .02) / .28), yut = ss(.6, .85, lt), col = ['#a1332c', '#64191a'];
  bulanik(9, () => cam({ x: c.x - 130, y: c.y - 60, s: c.s * 1.12 }, () => dukkan(c, t, { mod: 'berber', isik: 'gece' })));
  cam(c, () => {
    glow(1500, 560, 760, PAL.kor, .5 + .04 * Math.sin(t * 8));
    isik({ ...ISIK.ocak, a: .40, ton: '#ffa86a', yon: [1, -.1], w: 9, hale: .7, rim2: '#7f93e8', yon2: [-1, -.4], w2: 4 }, () => a1_portre({ kim: 'hasan', x: 690, y: 716, s: 1.34, t, faz: 1, basOn: () => a1_sabun(t), kas: lerp(.1, -.7, ss(.2, .5, lt)), fx: lerp(-1.3, -.12, ss(.12, .42, lt)), bak: [lerp(-.25, 1, ss(.1, .34, lt)), lerp(0, .35, ss(.1, .34, lt))], kirp: 0, egik: lerp(-.02, .05, ss(.3, .8, lt)), agiz: lt > .32 ? 'gulus' : 'duz', saskin: lt > .14 && lt < .32,
      on: () => { cel(P_smooth([[-92, -6], [-20, 34], [70, 2], [130, 26], [290, 96], [350, 330], [380, 800], [-400, 800], [-366, 320], [-330, 128], [-250, 40], [-150, 10]], .35), '#f6f1e6', '#c9bfae', 60, 0, { shade: () => { for (const [a, b, d] of [[-60, -110, -190], [10, 10, 0], [90, 150, 220], [-150, -230, -290], [170, 240, 300]]) line([[a, 40], [b, 300], [d, 790]], 4, rgba(OL, .22)); ctx.fillStyle = '#b8443a'; ctx.fillRect(-420, 560, 840, 14); ctx.fillRect(-420, 586, 840, 6); } }); cel(P_smooth([[-96, -26], [-20, 20], [64, -14], [96, 8], [10, 62], [-60, 48], [-112, 8]], .5), '#fffdf7', '#d8cfbe', 14, -6); } }));
    // perde: sol kanat, isikli aralik, kol, sag kanat
    a1_kumas(1250, 1452, -120, 1300, t, 1, col); ctx.fillStyle = vgrad(-120, 1300, [[0, '#b8481c'], [.55, '#f08a34'], [1, '#c85a20']]); ctx.fillRect(1448, -120, 120, 1500); glow(1490, 700, 460, '#ff7a30', .5);
    const ex = lerp(1560, 1140, e), ey = 742 + Math.sin(t * 2.4) * 4 - yut * 14; ctx.save();
    isik({ ...ISIK.ocak, a: .35, w: 8, yon: [1, -.3], hale: .6 }, () => elTut({ x: ex, y: ey, s: 1.36, t, kolAci: .40, don: -.10 }));
    buhar(ex - 10, ey - 118, 380, t, .6, { n: 3, w: 54 }); ctx.restore();
    a1_kumas(1503, 2300, -120, 1300, t, 5, col);
  });
  specks(5, 26, t, 'ember'); finish(t);
}

// ── c06 : uc vurus ──────────────────────────────────────────────────────────────────────────
const a1_TAK = [.10, .29, .48];
function c06(lt, dur, t) {
  const v = a1_TAK.reduce((s, k) => s + (lt >= k ? Math.exp(-(lt - k) * 15) : 0), 0), cek = eio((lt - .66) / .34) * .9, adm = a1_TAK.filter(k => lt >= k - 1e-3).length, c = camGlide(lt / dur, { x: 1000, y: 716, s: 1.34, r: -.055 }, { x: 1016, y: 730, s: 1.44, r: -.047 }); c.s *= 1 + .125 * adm; c.y -= 42 * adm; c.x += 14 * adm; c.r += .022 * adm;
  cam(c, () => {
    kapiIc(c, t, { vur: Math.min(1, v) * .9, surgu: 1 - cek }); ctx.save(); ctx.globalCompositeOperation = 'multiply'; ctx.fillStyle = vgrad(300, 1000, [[0, 'rgba(120,92,110,1)'], [1, 'rgba(176,150,176,1)']]); ctx.fillRect(-300, -200, 2600, 1800); ctx.restore();
    para(c, .75, () => { const y = 952; ctx.save(); // esikten sizan ay isigi + iki ayak
      ctx.globalCompositeOperation = 'lighter'; const g = ctx.createLinearGradient(0, y, 0, y + 260); g.addColorStop(0, 'rgba(120,146,255,.55)'); g.addColorStop(1, 'rgba(120,146,255,0)'); ctx.fillStyle = g; poly([[690, y], [1230, y], [1420, y + 260], [500, y + 260]]); ctx.fill(); ctx.restore();
      ctx.fillStyle = '#dfe6ff'; ctx.fillRect(692, y - 7, 536, 13); glow(960, y, 420, '#9fb2ff', .5);
      for (const [a, b, e] of [[858, 930, -1], [986, 1058, 1]]) { ctx.fillStyle = '#120a10'; ctx.fillRect(a, y - 8, b - a, 15); const s = ctx.createLinearGradient(0, y, 0, y + 250); s.addColorStop(0, 'rgba(18,8,12,.95)'); s.addColorStop(1, 'rgba(18,8,12,0)'); ctx.fillStyle = s; poly([[a, y + 6], [b, y + 6], [b + 26 + e * 50, y + 250], [a - 26 + e * 50, y + 250]]); ctx.fill(); }
      for (let i = 1; i < 6; i++) if (i < 2 || i > 4) { ctx.fillStyle = rgba('#a9bbff', .55); ctx.fillRect(690 + i * 90 - 1.5 + v * Math.sin(t * 70) * 5, 200, 3.4, 750); }
    });
    para(c, .75, () => { const g = eo((lt - .40) / .22); if (g > 0) { const kx = 1079 - 150 * cek, ky = 548, hx = lerp(560, kx, g), hy = lerp(800, ky, g) + (lt < .66 ? Math.sin(t * 30) * 1.6 * g : 0); isik({ ton: '#9a7488', a: .72, rim: '#ffb04a', yon: [.7, -1], w: 6, hale: .5, rim2: '#a9bbff', yon2: [.3, 1], w2: 5 }, () => el({ x: hx + 4, y: hy + 8, s: .70, yon: -1, poz: 'yumruk', don: -1.12 + .05 * cek, kol: 1400, kim: 'sen' })); } });
    a1_TAK.forEach((k0, j) => { const u = lt - k0; if (u < 0) return; const a = 1 - clamp(u / .62);
      for (let q = 0; q < 9; q++) { const x = 700 + (q + .5) * 58 + (hash(j * 3 + q) - .5) * 40, y = 300 + 60 * hash(q + j) + 420 * u * (.6 + .6 * hash(q * 2 + j)), r = 50 + 190 * u; const g = ctx.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, `rgba(214,184,142,${.26 * a})`); g.addColorStop(1, 'rgba(214,184,142,0)'); ctx.fillStyle = g; ctx.beginPath(); ctx.ellipse(x, y, r, r, 0, 0, TAU); ctx.fill(); }
      for (let i = 0; i < 70; i++) { const h = q => hash(j * 97 + i * 7 + q), x = 690 + Math.round(h(1) * 6) * 90 + (h(5) - .5) * (30 + 160 * u), y = 230 + h(2) * 440 + 240 * u + 1000 * u * u * (.3 + h(3)), v = 1 + 3.2 * u, r = 1.1 + h(4) * h(4) * 3; ctx.fillStyle = rgba(y > 800 ? '#b9c8ff' : '#ecd0a0', .85 * a); ctx.beginPath(); ctx.ellipse(x + Math.sin(u * 9 + i) * 6, y, r, r * v, 0, 0, TAU); ctx.fill(); } });
  });
  glow(1800, 300, 900, PAL.mum, .22 + .05 * Math.sin(t * 9) - v * .06);
  specks(5, 18, t, 'dust'); finish(t, { vig: .6 });
}

// ── c07 : kapidaki golge ────────────────────────────────────────────────────────────────────
function a1_yabanci(x, y, s, t, o = {}) {   // kapiyi dolduran kukuletali silüet; (x,y) yer, s 1 = 940 px
  ctx.save(); ctx.translate(x, y); olcek(s, () => { const r = Math.sin(t * 1.7) * 9, r2 = Math.sin(t * 2.3 + 1) * 11, br = Math.sin(t * 1.9) * 3, A = '#2a2e52', S = '#12152c';
    cel(P_smooth([[-90, -700 + br], [-186, -676 + br], [-268, -606 + br], [-296, -470 + br], [-292, -300], [-286 + r * .4, -150], [-300 + r, -6], [-150, 10 + r2 * .5], [0, -4], [150, 12 - r2 * .5], [308 + r2, -8], [288 + r * .4, -150], [294, -300], [298, -470 + br], [270, -606 + br], [188, -676 + br], [92, -700 + br]], .34), A, S, 70, 0, { shade: () => { for (const [a, b, d] of [[-74, -116, -170], [52, 78, 118], [-176, -214, -246], [168, 206, 240], [-8, -14, -34]]) line([[a, -560], [b, -300], [d + r * .5, 0]], 6, 'rgba(4,5,14,.6)'); } });
    // omuz pelerini + kol kivrimlari
    cel(P_smooth([[-96, -690 + br], [-196, -668 + br], [-272, -596 + br], [-288, -500 + br], [-170, -452 + br], [0, -430 + br], [172, -452 + br], [290, -500 + br], [274, -596 + br], [198, -668 + br], [96, -690 + br]], .4), mixc(A, '#ffffff', .05), S, 60, -10, { shade: () => { for (const q of [-150, -60, 50, 150]) line([[q * .7, -640], [q * 1.25, -440]], 5, 'rgba(4,5,14,.5)'); } });
    ctx.save(); ctx.translate(0, -640 + br); ctx.rotate(o.egik || 0); ctx.translate(0, 640); cel(P_smooth([[-118, -626], [-150, -716], [-140, -826], [-86, -906], [-6, -946], [66, -922], [128, -846], [150, -728], [120, -622], [0, -584]], .44), mixc(A, '#ffffff', .08), S, 40, 0, { shade: () => { line([[-116, -650], [-128, -780], [-70, -880], [-6, -912]], 5, 'rgba(4,5,14,.5)'); line([[118, -660], [122, -790], [70, -876]], 5, 'rgba(4,5,14,.5)'); } });
    ctx.fillStyle = '#020308'; smooth([[-76, -646], [-98, -738], [-82, -826], [-6, -872], [70, -828], [92, -738], [74, -644], [-2, -610]], true, .46); ctx.fill(); ctx.strokeStyle = 'rgba(130,148,220,.4)'; ctx.lineWidth = 5; ctx.stroke(); ctx.restore(); ink(P_ell(0, -572 + br, 17, 17), '#b98a3a', { lw: 4 });
  }); ctx.restore();
}
function c07(lt, dur, t) { a1_kapi(lt, dur, t); }
function a1_kapi(lt, dur, t, o = {}) {
  const Z = o.yakin, ad = Z === undefined ? 0 : ss(.0, .07, Z) + ss(.28, .37, Z), ac = clamp((lt - .01) / .137), c = Z === undefined ? camGlide(lt / dur, { x: 965, y: 676, s: .98, r: .016 }, { x: 960, y: 630, s: 1.12, r: -.004 }) : { x: 958, y: lerp(500, 452, ad / 2) + 8 * Math.sin(Z * 9), s: 1.42 + .24 * ad + Z * .12, r: -.02 + .014 * ad }, yak = Z === undefined ? ss(.1, 1.8, lt) : 1 + .55 * ad, k = eio(ac);
  cam(c, () => {
    kapiIc(c, t, { ac, disari: () => {
      gok(c, t, 'gece', { ufuk: 980 }); const mx = 985, my = 392, r = 214; glow(mx, my, 640, '#9fb2ff', .7); ctx.fillStyle = '#eef1fc'; ctx.beginPath(); ctx.arc(mx, my, r, 0, TAU); ctx.fill(); ctx.fillStyle = '#d3daf0'; for (const [a, b, q] of [[-.5, -.4, .2], [.55, -.2, .2], [.3, -.72, .13], [-.75, .2, .13], [.72, .35, .12]]) { ctx.beginPath(); ctx.arc(mx + a * r, my + b * r, q * r, 0, TAU); ctx.fill(); }
      evler(600, 1300, () => 900, 4, '#141a3c', '#0d1230', '#ffc766', 58); ctx.fillStyle = '#1b2148'; ctx.fillRect(600, 920, 700, 80); for (let i = 0; i < 5; i++) { ctx.fillStyle = 'rgba(160,178,255,.13)'; ctx.beginPath(); ctx.ellipse(700 + i * 140 + Math.sin(lt * .8 + i) * 40, 900 + (i % 2) * 34, 190, 26, 0, 0, TAU); ctx.fill(); }
      isik({ kara: .55, karaCol: '#05060f', rim: '#c4d0ff', yon: [-1, -.7], w: 8, rim2: '#c4d0ff', yon2: [1, -.7], w2: 7, hale: .5, ic: 0 }, () => a1_yabanci(955, 992, lerp(.80, .875, yak), t, { egik: lerp(-.03, .045, yak) }));
    } });
    para(c, .75, () => { // yerde: ay isigi yolu + ona uzanan golgesi
      ctx.fillStyle = '#2a160e'; ctx.fillRect(-300, 960, W + 600, 700); const xl = 1230 - 540 * k * .86, yl = lerp(1100, 150, k); ctx.save(); ctx.globalCompositeOperation = 'lighter'; let g = ctx.createLinearGradient(0, 960, 0, 1330); g.addColorStop(0, `rgba(140,164,255,${.85 * k})`); g.addColorStop(1, `rgba(86,108,220,${.26 * k})`); ctx.fillStyle = g; poly([[xl, 960], [1230, 960], [1790, 1400], [yl, 1400]]); ctx.fill(); ctx.restore();
      for (let i = 0; i < 8; i++) line([[960 + (i - 3.5) * 150, 960], [960 + (i - 3.5) * 430, 1400]], 3, rgba(OL, .55), false); for (const [y, i] of [[996, 0], [1052, 1], [1130, 2], [1240, 3]]) for (let j = 0; j < 7; j++) { const u = (y - 960) / 440, a = j - 3.5 + ((i + j) % 2) * .0, w = 150 + 280 * u; if ((i + j) % 2) line([[960 + a * w, y], [960 + (a + 1) * w, y]], 3, rgba(OL, .5), false); }
      const L = lerp(1000, 1420, eo((lt - .1) / 1.15)), Y = q => lerp(958, L, q); ctx.save(); ctx.globalAlpha = .9 * k; ctx.fillStyle = '#08070f'; smooth([[790, 958], [1130, 958], [1186, Y(.3)], [1262, Y(.62)], [1210, Y(.74)], [1100, Y(.78)], [1098, Y(.9)], [1030, Y(1)], [890, Y(1)], [822, Y(.9)], [820, Y(.78)], [710, Y(.74)], [658, Y(.62)], [734, Y(.3)]], true, .4); ctx.fill(); ctx.restore();
      for (let i = 0; i < 6; i++) { const u = (hash(i) + lt * (.24 + .12 * hash(i + 2))) % 1, x = 640 + hash(i + 5) * 640 + (u - .3) * 300 * (hash(i + 7) - .4), y = lerp(560, 1190, u); ctx.save(); ctx.globalAlpha = k * Math.sin(Math.PI * u); ctx.translate(x, y); ctx.rotate(lt * (2 + i) + i); ctx.scale(1, .72 + .28 * Math.sin(lt * 5 + i)); ink(P_smooth([[-22, 0], [-4, -11], [24, -2], [2, 10]], .5), i % 2 ? '#a5764a' : '#7c5a4a', { lw: 2.6 }); line([[-20, 0], [18, -1]], 2, rgba(OL, .6)); ctx.restore(); }
    });
  });
  { const u = lt - .146; cam(c, () => { if (u > 0 && u < .5) { vurHalka(960, 620, 760, u, { yas: .7, w: 22, col: '#cfd8ff', n: 18 }); } if (Z === undefined) for (let i = 0; i < 16; i++) { const v = u * (1.5 + hash(i)), x = 960 + (hash(i + 3) - .5) * 420 + (hash(i + 5) - .5) * 1500 * v, y = 420 + 520 * hash(i + 8) + 240 * v; if (u < 0 || v > 1.4) continue; ctx.save(); ctx.globalAlpha = 1 - v / 1.4; ctx.translate(x, y); ctx.rotate(i + v * 7); const q = 1 + v; ink(P_smooth([[-24 * q, 0], [-4 * q, -12 * q], [26 * q, -2], [2, 11 * q]], .5), i % 2 ? '#a5764a' : '#7c5a4a', { lw: 3 }); ctx.restore(); } }); }
  glow(1900, 980, 900, PAL.mum, .26); specks(9, 26, t, 'dust', { col: '#c4d0ff' }); finish(t, { vig: .55 });
}

// ── c08 : padisahin ta kendisi ──────────────────────────────────────────────────────────────
function c08(lt, dur, t) {
  const AD = 1.075, IC = AD - .10, c = lt < IC ? camGlide(lt / IC, { x: 930, y: 580, s: .985, r: -.012 }, { x: 950, y: 552, s: 1.06, r: -.004 }) : camGlide((lt - IC) / (dur - IC), { x: 872, y: 520, s: 1.12, r: .012 }, { x: 888, y: 512, s: 1.21, r: .002 }), k = ss(.38, .84, lt), g = eback((lt - 1.50) / .20), isi = .25 + .75 * k;
  bulanik(8, () => cam(c, () => { tahtaDuvar(-300, 2220, -300, 1400, '#54301f', '#2a140c', 5, 150); ctx.fillStyle = `rgba(8,5,12,${.72 - .5 * k})`; ctx.fillRect(-300, -300, 2600, 1800); glow(1420, 520, 900, '#ff9a3f', .66 * k); glow(300, 700, 700, '#ff9a3f', .4 * k); ctx.fillStyle = '#16204a'; ctx.fillRect(1830, -200, 500, 1700); glow(1950, 420, 420, '#9fb2ff', .5); cel(P_rr(1786, -300, 60, 1800, 4), '#5e3a22', '#2b170c', -18, 0); }));
  cam(c, () => {
    // duvardaki golge: once kukulet, sonra uzerinde padisah kavugu ve sorguc buyur (profil, sola bakar)
    duvarGolge(() => { ctx.save(); ctx.translate(1580 - 14 * Math.sin(t * 6) * .3, 948); olcek(lerp(1.0, 1.06, lt / dur), () => { const f = (P, q = .45) => { smooth(P, true, q); ctx.fillStyle = '#000'; ctx.fill(); }, sl = Math.sin(t * 1.8) * 8;
      f([[-104, 6], [-250, 70], [-330, 170], [-350, 500], [350, 500], [330, 170], [240, 66], [100, -10]]);
      f([[-96, -346], [-106, -290], [-118, -262], [-154, -216], [-124, -196], [-150, -176], [-140, -150], [-164, -104], [-146, -40], [-92, 14], [-40, 34], [70, 30], [96, -90], [118, -220], [112, -340]], .34);
      const kk = 1 - ss(1.50, 1.60, lt); if (kk > 0) { ctx.save(); ctx.globalAlpha = kk; f([[-150, 40], [-196, -120], [-190, -300], [-124, -446], [4, -508], [128, -462], [180, -326], [176, -130], [140, 40]], .42); ctx.restore(); }
      if (g > 0) { ctx.save(); ctx.translate(0, -326); ctx.scale(lerp(.7, 1, g), g); f([[132, 30], [182, -40], [198, -150], [146, -256], [36, -312], [-66, -304], [-164, -236], [-196, -128], [-176, -34], [-128, 32], [0, 46]], .46); ctx.lineCap = 'round'; ctx.strokeStyle = '#000'; ctx.lineWidth = 66; ctx.beginPath(); ctx.moveTo(-122, 8); ctx.quadraticCurveTo(0, 34, 126, 6); ctx.stroke();
        // devekusu sorguc: egri omurga + tuylu kenar
        const SP = bez([-52, -270], [-40, -400], [-90 - sl, -500], [-214 - sl * 2, -452 + sl], 22); SP.forEach((p, i) => { const u = i / 22, a = SP[Math.max(0, i - 1)], b = SP[Math.min(22, i + 1)], an = Math.atan2(b[1] - a[1], b[0] - a[0]), L2 = (14 + 62 * Math.sin(Math.PI * Math.min(1, u * .86 + .14))) * (.86 + .28 * hash(i)); for (const sd of [-1, 1]) { ctx.lineWidth = 15; ctx.beginPath(); ctx.moveTo(p[0], p[1]); ctx.quadraticCurveTo(p[0] + Math.cos(an + sd * .9) * L2 * .6, p[1] + Math.sin(an + sd * .9) * L2 * .6, p[0] + Math.cos(an + sd * .55) * L2 * (sd > 0 ? .9 : 1.1), p[1] + Math.sin(an + sd * .55) * L2 * (sd > 0 ? .9 : 1.1)); ctx.stroke(); } }); ctx.lineWidth = 26; smooth(SP, false); ctx.stroke(); ctx.restore(); } }); ctx.restore(); }, .34 + .5 * k, 6, '#120604');
    const yuz = P_smooth([[-134, 40], [-150, -140], [-132, -310], [-84, -400], [0, -428], [86, -404], [138, -312], [142, -150], [112, 40]], .42);
    isik({ ton: '#ffb27a', a: .5, rim: '#ffb04a', yon: [-1, -.02], w: lerp(1.2, 10, k), rimA: .85, rim2: '#b4c4ff', yon2: [1, -.5], w2: 8, hale: .6, kara: lerp(.72, 0, k) }, () => portre({ kim: 'murad', giy: 'pelerin', basi: 'kukulet', renk: KUK.col, x: lerp(918, 905, ss(0, 1.3, lt)), y: lerp(866, 846, ss(0, 1.3, lt)), s: 1.5, t, yon: -1, don: lerp(-.045, .004, ss(0, 1.35, lt)), kas: .75, bak: [lerp(.5, .15, ss(.84, 1.0, lt)), .05], kirp: 1 - ss(.72, .84, lt), agiz: 'duz', egik: lerp(.10, -.01, ss(.5, .86, lt)),
      on: () => { const e = lerp(30, -600, clamp((lt - .42) / .40)); ctx.save(); yuz(); ctx.clip(); const q = ctx.createLinearGradient(0, e - 130, 0, e + 90); q.addColorStop(0, 'rgba(5,5,11,1)'); q.addColorStop(1, 'rgba(5,5,11,0)'); ctx.fillStyle = q; ctx.fillRect(-400, -700, 800, 900); ctx.restore(); } }));
    // elindeki mum yukari kalkar
    const mx = 330, my = lerp(1262, 960, ss(-.25, .75, lt)); glow(mx, my - 210, 760, '#ffb04a', .5 * isi); isik({ ...ISIK.mum, yon: [0, -1], a: .4 }, () => { cel(P_rr(mx - 21, my - 170, 42, 210, 6), '#f4ead2', '#cdbf9c', 14, 0, { shade: () => { ctx.fillStyle = '#ffcf94'; ctx.fillRect(mx - 30, my - 172, 60, 34); } }); el({ x: mx, y: my, s: .95, poz: 'yumruk', kol: 640 }); }); glow(mx, my - 220, 240, '#ffb04a', .5); flame(mx, my - 172, 128, t, 2);
  });
  specks(5, 34, t, 'ember', { speed: -90 }); finish(t); cakAd('IV. MURAD', 'yasağı koyan kişi', 412, 226, lt - AD, { size: 122, halka: 3.6 });
}

// ── c09 : zaman geri akar ───────────────────────────────────────────────────────────────────
function a1_geriKahve(lt, dur, t) {
  const gt = -lt * 1.6, c = camGlide(lt / dur, { x: 950, y: 560, s: 1.04 }, { x: 960, y: 530, s: 1.10 }), gun = ss(.2, .95, lt), bos = 1 - ss(.02, .66, lt), kes = ss(.52, .74, lt), dik = eio((lt - .58) / .32);
  cam(c, () => {
    para(c, .6, () => { tahtaDuvar(-300, 2220, -300, 760, mixc('#4a2d22', '#a9713f', gun), mixc('#26130d', '#7a4b28', gun), 5, 130); const wx = 430, wy = 60, ww = 760, wh = 520;
      cel(P_rr(wx - 34, wy - 34, ww + 68, wh + 68, 10), PAL.ahsapHi, PAL.ahsapSh, 0, -14); ctx.save(); ctx.beginPath(); ctx.rect(wx, wy, ww, wh); ctx.clip(); ctx.fillStyle = vgrad(wy, wy + wh, [[0, mixc('#0c1230', '#7fa6c4', gun)], [.6, mixc('#1b2654', '#f6dfae', gun)], [1, mixc('#3a4580', '#ffc98a', gun)]]); ctx.fillRect(wx, wy, ww, wh);
      for (let i = 0; i < 26; i++) { const x = wx + ((hash(i) * ww - lt * 620) % ww + ww) % ww, y = wy + hash(i + 7) * wh * .6; ctx.strokeStyle = `rgba(230,236,255,${.7 * (1 - gun)})`; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + 46, y - 3); ctx.stroke(); }
      for (let i = 5; i >= 0; i--) { const u = lt / .8 - i * .035, x = lerp(wx + ww - 120, wx - 160, u), y = wy + 330 - Math.sin(clamp(u) * Math.PI) * 210; ctx.globalAlpha = (i ? .16 : 1) * (1 - gun * .8); if (!i) glow(x, y, 300, '#9fb2ff', .5); ctx.fillStyle = '#eef1fc'; ctx.beginPath(); ctx.arc(x, y, 74, 0, TAU); ctx.fill(); } ctx.globalAlpha = 1;
      cami(wx + 480, wy + wh + 10, .9, mixc('#1a2148', '#8b7f86', gun), 4); evler(wx - 40, wx + ww + 40, () => wy + wh - 10, 4, mixc('#141a3c', '#8a6a5c', gun), mixc('#0d1230', '#a0563c', gun), gun < .6 ? '#ffc766' : null, 50); for (const [p, q] of [[[wx + ww / 2, wy - 40], [wx + ww / 2, wy + wh + 40]], [[wx - 40, wy + 250], [wx + ww + 40, wy + 250]]]) { line([p, q], 24, OL, false); line([p, q], 15, PAL.ahsap, false); } ctx.restore(); ctx.strokeStyle = OL; ctx.lineWidth = LW; ctx.strokeRect(wx, wy, ww, wh); });
    a1_tezgah(742, { a: mixc('#7a4526', '#a9713f', gun), b: mixc('#4a2716', '#7a4b28', gun) }); glow(800, 800, 800, '#ffb45a', .3);
    const X = 700, Y = 818, S = 1.7, CX = 1075, CY = 372, CS = 1.65, ang = lerp(-.98, -.06, dik), lip = rot2([-74, -86], [0, 0], ang), LX = CX + lip[0] * CS, LY = CY + lip[1] * CS;
    // mum geri uzar
    const mh = lerp(90, 230, lt / dur); glow(330, 840 - mh, 420, PAL.mum, .5); cel(P_smooth([[262, 900], [290, 876], [370, 876], [398, 900], [330, 914]], .4), '#c99a3e', '#8f6620', 14, 0); cel(P_rr(306, 884 - mh, 48, mh, 7), '#f4ead2', '#cdbf9c', 14, 0); flame(330, 882 - mh, 88, gt * 2, 3);
    golge(X - 30, 966, 170, .45);
    isik({ ...ISIK.mum, a: .35, w: 6 }, () => a1_fincan(X, Y, S, gt, { dolu: bos, halka: [1 - (lt * 3) % 1, 1 - (lt * 3 + .5) % 1] }));
    buhar(X, Y - 130, 300 * (1 - ss(0, .6, lt)) + 10, gt * 4, .55, { n: 3, w: 50 });
    // yukari akan kahve
    const y1 = lerp(Y - 128 + (1 - bos) * 40, LY + 24, kes); if (kes < .98) { const P = [], R = []; for (let i = 0; i <= 14; i++) { const u = i / 14, y = lerp(LY, y1, u), xx = lerp(LX, X, Math.pow(u, .5) * (1 - kes * .6)), w = lerp(19, 11, u) + Math.sin(u * 9 + lt * 40) * 3; P.push([xx - w, y]); R.push([xx + w, y]); } cel(P_smooth([...P, ...R.reverse()], .5), '#5b2f18', '#35190c', 7, 0); for (let i = 0; i < 6; i++) { const u = 1 - (lt * 3.4 + i / 6) % 1, y = lerp(LY, y1, u); ctx.fillStyle = 'rgba(255,210,150,.75)'; ctx.beginPath(); ctx.ellipse(lerp(LX, X, Math.pow(u, .5) * (1 - kes * .6)) + 4, y, 4, 22, 0, 0, TAU); ctx.fill(); } }
    for (let i = 0; i < 12; i++) { const u = (lt * 1.7 + hash(i)) % 1, x = X + (hash(i + 3) - .5) * 260 * (1 - u) + (LX - X) * u, y = lerp(Y - 60, LY + 30, u), r = 5 + hash(i + 6) * 7; ctx.globalAlpha = Math.sin(Math.PI * u) * (1 - kes); cel(P_ell(x, y, r, r * 1.5), '#5b2f18', '#35190c', 3, -3, { lw: 2.6 }); ctx.globalAlpha = 1; }
    isik({ ...ISIK.mum, a: .35, w: 7 }, () => { cezve(CX, CY, CS, { don: ang, t: gt }); });
    // geri toplanan cekirdekler + bakir gugum
    golge(1560, 924, 170, .4); isik({ ...ISIK.mum, a: .4, yon: [-1, -.2], w: 6 }, () => gugum(1560, 920, 1.45)); for (let i = 0; i < 9; i++) { const u = clamp(lt / .8 + (hash(i) - .5) * .2), x = lerp(1000 + hash(i + 2) * 420, 1330 + hash(i) * 90, eio(u)), y = lerp(1000 - hash(i + 8) * 90, 948 + hash(i + 3) * 30, u) - Math.sin(Math.PI * clamp(u * 1.4 - hash(i) * .4)) * 120; a1_cekirdek(x, y, 21, i - lt * 14, { col: '#8a4f2a', sh: '#5a2e16' }); }
  });
  // dikey iz: her sey yukari suzulur
  const sm = layer('a1iz'), sg = sm.getContext('2d'); sg.drawImage(cv, 0, 0); ctx.save(); baseT(); for (let i = 1; i <= 18; i++) { ctx.globalAlpha = .085 * (1 - i / 20); ctx.drawImage(sm, 0, -i * (3 + 4 * lt), W, H); } ctx.restore();
  specks(12, 30, -t * 7, 'ember'); finish(t);
  const w = ss(.66, .98, lt); if (w > 0) { ctx.save(); baseT(); const g = ctx.createRadialGradient(960, 480, 0, 960, 480, 1300); g.addColorStop(0, `rgba(255,248,232,${Math.min(1, w * 1.6)})`); g.addColorStop(1, `rgba(255,240,212,${w * w})`); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); ctx.restore(); }
}

// ── c10 : besikte bir bebek ─────────────────────────────────────────────────────────────────
function a1_cuval(x, y, s, seed = 1) { ctx.save(); ctx.translate(x, y); olcek(s, () => { cel(P_smooth([[-104, 0], [-122, -106], [-84, -190], [-40, -212], [40, -212], [84, -190], [122, -106], [104, 0], [0, 12]], .42), '#c39c66', '#8a6638', 40, 0, { shade: () => { for (let i = 0; i < 10; i++) line([[-130, -10 - i * 21], [0, -4 - i * 21], [130, -14 - i * 21]], 2, rgba(OL, .16)); for (let i = -5; i < 6; i++) line([[i * 24, 10], [i * 21, -210]], 2, rgba(OL, .12)); } }); cel(P_smooth([[-88, -204], [-60, -232], [0, -240], [60, -232], [88, -204], [60, -180], [0, -172], [-60, -180]], .5), '#d8b47c', '#a37b47', 0, -10); ink(P_ell(0, -208, 66, 21), '#2e170c'); for (let i = 0; i < 30; i++) { const a = hash(seed + i) * TAU, r = Math.sqrt(hash(seed + i + 40)); a1_cekirdek(Math.cos(a) * r * 58, -214 + Math.sin(a) * r * 15 - (1 - r) * 16, 13, hash(i + seed * 3) * 3); } }); ctx.restore(); }
function a1_bebek(o) {   // kitteki besik + daha yukarda bas, iki minik el, cekirdek cingirak
  const t = o.t, sal = Math.sin(t * 1.5) * .03; ctx.save(); ctx.translate(o.x, o.y); ctx.rotate(sal); olcek(o.s, () => {
    cel(P_smooth([[-196, -90], [-210, -220], [-168, -330], [-90, -384], [0, -398], [90, -384], [168, -330], [210, -220], [196, -90]], .42), PAL.ahsap, PAL.ahsapSh, 26, 0, { shade: () => { for (let i = -4; i <= 4; i++) line([[i * 44, -80], [i * 40, -400]], 3, rgba(OL, .35)); } }); cel(P_smooth([[-172, -90], [-184, -216], [-148, -308], [-78, -354], [0, -366], [78, -354], [148, -308], [184, -216], [172, -90]], .42), '#efe4cb', '#c7b795', 30, 0);
    cel(P_ell(0, -132, 150, 58), '#fbf5e8', '#d3c8b2', 20, -8);
    ctx.save(); ctx.translate(0, -100 + (o.basY || 0)); ctx.rotate(o.egik || 0); ctx.translate(0, -264); olcek(.88, () => cBas({ ...o, bebek: 1 }, { sk: '#ecb98d', sh: '#c68d62' }, t)); if (o.agizda) o.agizda(); ctx.restore();
    cel(P_smooth([[-156, -84], [-110, -112], [-50, -96], [0, -90], [50, -96], [110, -112], [156, -84], [146, -20], [-146, -20]], .4), '#23807c', '#155552', 22, 0, { shade: () => { ctx.strokeStyle = '#d9a13c'; ctx.lineWidth = 7; smooth([[-160, -70], [-60, -78], [0, -72], [60, -78], [160, -70]], false, .5); ctx.stroke(); } });
    if (o.eller) o.eller();
    const b = P_smooth([[-206, -84], [206, -84], [176, 0], [120, 34], [-120, 34], [-176, 0]], .25); cel(b, PAL.ahsap, PAL.ahsapSh, 26, 0, { shade: () => { for (const y of [-52, -14]) line([[-210, y], [210, y]], 2.4, rgba(OL, .25)); for (let i = -4; i <= 4; i++) { ctx.fillStyle = '#c98a4a'; smooth([[i * 46, -58], [i * 46 + 13, -34], [i * 46, -8], [i * 46 - 13, -34]], true, .4); ctx.fill(); ctx.fillStyle = '#7a3a2a'; ctx.beginPath(); ctx.arc(i * 46, -34, 5, 0, TAU); ctx.fill(); } } });
    cel(P_rr(-218, -100, 436, 24, 10), PAL.ahsapHi, PAL.ahsap, 0, 6); cel(P_smooth([[-190, 44], [-120, 20], [120, 20], [190, 44], [120, 52], [-120, 52]], .4), PAL.ahsapSh, '#4a2c17', 0, 6);
  }); ctx.restore();
}
function c10(lt, dur, t) {
  const c = camGlide(lt / dur, { x: 950, y: 556, s: 1.02 }, { x: 990, y: 540, s: 1.11 }), k = eback((lt - .60) / .22), em = Math.sin(t * 13) * (1 - clamp((lt - .5) / .1)), sals = lt > .72 ? Math.sin((lt - .72) * 27) * (.35 + .65 * Math.abs(Math.cos((lt - .72) * 3.4))) : 0;
  bulanik(8, () => cam({ x: c.x - 60, y: c.y - 50, s: c.s * 1.05 }, () => { dukkan(c, t, { mod: 'kahve', isik: 'gunduz', kiris: 0 }); buhar(1110, 560, 420, t, .5, { n: 4, w: 70, kal: 44 }); }));
  cam(c, () => {
    huzme(-160, -120, 2100, 7, '#ffe9b0', .26, t, .22, .62);
    ctx.fillStyle = 'rgba(52,24,12,.35)'; ctx.beginPath(); ctx.ellipse(1070, 1050, 620, 60, 0, 0, TAU); ctx.fill();
    isik({ ton: '#ffe0b4', a: .4, rim: '#fff0bd', yon: [-1, -.7], w: 6, hale: .25 }, () => { a1_cuval(610, 1030, 1.75, 2); a1_cuval(1660, 1040, 2.05, 7); a1_cuval(1830, 1090, 1.6, 4); });
    isik({ ton: '#ffe6c4', a: .35, rim: '#fff3cf', yon: [-1, -.8], w: 6, hale: .3 }, () => a1_bebek({ x: 1110, y: 960, s: 2.0, t, yuz: lt > .62 ? 'mutlu' : 'duz', bak: [lerp(-.5, .1, ss(.3, .7, lt)), lerp(.3, -.1, ss(.3, .7, lt))], egik: .03 * Math.sin(t * 2) + .05 * k, basY: -8 - 6 * k,
      eller: () => { const rx = lerp(6, 128, k), ry = lerp(-150 + em * 3, -196, k) , a = lerp(0, .5, k) + sals * .35; ctx.save(); ctx.translate(rx, ry); ctx.rotate(a); cel(P_seg([0, 24], [0, 84], 13, 12, 5), PAL.ahsapHi, PAL.ahsap, 4, 0); ctx.save(); ctx.translate(0, -8); ctx.rotate(1.57); olcek(1.75, () => { cel(P_ell(0, 0, 25, 18), '#7a4522', '#4a2512', 7, -5); line([[-22, 1], [-8, -5], [7, 5], [22, -1]], 4, '#24100a'); }); ctx.restore(); cel(P_ell(-4, 62, 23, 21), '#ecb98d', '#c68d62', 6, -4); line([[-14, 56], [-4, 54]], 2.4, rgba(OL, .5)); ctx.restore(); cel(P_limb([-104, -86], [lerp(-64, -92, k), lerp(-104, -116, k)], 24, 21), '#23807c', '#155552', 6, 0); cel(P_ell(lerp(-56, -88, k), lerp(-112, -130, k), 22, 20), '#ecb98d', '#c68d62', 6, -4); } }));
  });
  okluAd('SEN', '0 yaşında', 366, 300, [836, 372], clamp((lt - .10) / .42), { size: 104, sx: 132, sy: -4, egri: -.24, w: 9 });
  specks(3, 34, t, 'dust'); finish(t, { vig: .34 });
  const w = 1 - ss(0, .2, lt); if (w > 0) { ctx.save(); baseT(); ctx.fillStyle = `rgba(255,246,226,${.8 * w})`; ctx.fillRect(0, 0, W, H); ctx.restore(); }
}
