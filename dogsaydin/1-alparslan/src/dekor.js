// dekor.js : ortak mekanlar. Hepsi cam() ICINDE cagrilir; c = kamera nesnesi (paralaks icin), t = global sn.
const GOK = {
  gunduz: { ust: '#6fa9d6', orta: '#b9d9ea', alt: '#f2e6c6', gunes: '#fff6d8', dag: '#8f9fb8', dagI: '#aebbd0', dag2: '#7c8a6a', cim: '#b7a867', cimK: '#8f8248', on: '#6f6638' },
  aksam: { ust: '#4a3a72', orta: '#c4627a', alt: '#f6b26a', gunes: '#fff0c4', dag: '#5d4a7e', dagI: '#7e62962', dag2: '#7a4a5a', cim: '#a8683f', cimK: '#7a4630', on: '#4a2a26' },
  gece: { ust: '#0e1838', orta: '#1f3260', alt: '#3d5486', gunes: '#f3efdc', dag: '#182448', dagI: '#22315c', dag2: '#152038', cim: '#22304c', cimK: '#182238', on: '#0d1426' },
  safak: { ust: '#5f7fb8', orta: '#eab7a6', alt: '#fbe3b0', gunes: '#fff4d4', dag: '#7d7fa8', dagI: '#a39cc0', dag2: '#8a7a72', cim: '#b99a63', cimK: '#8d7142', on: '#5d4a30' },
  firtina: { ust: '#2a2a3a', orta: '#59516a', alt: '#a5746a', gunes: '#f4d8b8', dag: '#3b3850', dagI: '#4f4a66', dag2: '#4a3c44', cim: '#6d5544', cimK: '#4d3b32', on: '#2c2122' },
};
GOK.aksam.dagI = '#7e6296';
// gokyuzu: tam ekran. o = { gx, gy (gunes yeri), gr (yaricap), gunessiz, bulut: false, seed }
function gok(c, t, saat = 'gunduz', o = {}) {
  const G = GOK[saat]; para(c, .1, () => {
    ctx.fillStyle = vgrad(-200, 820, [[0, G.ust], [.55, G.orta], [1, G.alt]]); ctx.fillRect(-900, -700, W + 1800, H + 1400);
    if (saat === 'gece') for (let i = 0; i < 90; i++) { const h = k => hash(i * 7.7 + k); ctx.fillStyle = `rgba(255,250,230,${.35 + .5 * h(3) * (.6 + .4 * Math.sin(t * 2 + i))})`; ctx.beginPath(); ctx.arc(-300 + h(1) * (W + 600), -200 + h(2) * 780, 1.4 + h(4) * 1.9, 0, TAU); ctx.fill(); }
    const gx = o.gx ?? 1420, gy = o.gy ?? 250, gr = o.gr ?? 58; if (!o.gunessiz) { for (const [k, a] of [[4.6, .10], [2.9, .14], [1.75, .22]]) { ctx.fillStyle = rgba(G.gunes, a); ctx.beginPath(); ctx.arc(gx, gy, gr * k, 0, TAU); ctx.fill(); } if (saat !== 'gece') huzme(gx, gy, 900, 9, G.gunes, .13, t); ctx.fillStyle = G.gunes; ctx.beginPath(); ctx.arc(gx, gy, gr, 0, TAU); ctx.fill(); if (saat === 'gece') { ctx.fillStyle = 'rgba(190,186,170,.5)'; for (const [a, b, r] of [[-16, -12, 11], [18, 8, 8], [-4, 22, 7]]) { ctx.beginPath(); ctx.arc(gx + a, gy + b, r, 0, TAU); ctx.fill(); } } }
  });
  if (o.bulut !== false) para(c, .2, () => bulutlar(t, saat, o.seed || 1));
}
function bulutlar(t, saat, seed = 1) {
  const col = { gunduz: '#ffffff', aksam: '#f0a080', gece: '#33477c', safak: '#fff1e2', firtina: '#7c6a78' }[saat], a = saat === 'gunduz' ? .85 : .6;
  for (let i = 0; i < 5; i++) { const h = k => hash(seed * 13 + i * 5 + k), x = ((h(1) * (W + 900) + t * (7 + h(2) * 8)) % (W + 900)) - 450, y = 70 + h(3) * 260, s = .6 + h(4) * .8; ctx.fillStyle = rgba(col, a * (.55 + .45 * h(5))); ctx.beginPath(); for (const [dx, dy, rx, ry] of [[0, 0, 120, 24], [-50, -16, 56, 28], [26, -26, 66, 36], [84, -8, 50, 22]]) { ctx.moveTo(x + dx * s + rx * s, y + dy * s); ctx.ellipse(x + dx * s, y + dy * s, rx * s, ry * s, 0, 0, TAU); } ctx.fill(); }
}
// daglar + ova. o = { ufuk: zemin cizgisi y, cadir: uzakta oba sayisi, karli: false, daglar: [[x, en, boy, egim], …], gok: false, seed } + gok() secenekleri
function bozkir(c, t, saat = 'gunduz', o = {}) {
  const G = GOK[saat], u = o.ufuk ?? 720; if (o.gok !== false) gok(c, t, saat, o);
  para(c, .3, () => { for (const [x, w, h, l] of o.daglar || [[120, 760, 250, 40], [640, 900, 330, -60], [1240, 820, 270, 50], [1800, 900, 350, -30]]) mountain(x, u + 6, w, h, G.dag, G.dagI, { lean: l, snow: o.karli === false ? null : mixc(G.dagI, '#ffffff', .55) }); });
  para(c, .5, () => { ctx.fillStyle = G.dag2; smooth([[-700, u + 40], [-200, u - 26], [260, u + 6], [760, u - 40], [1260, u - 2], [1760, u - 44], [2300, u + 4], [2700, u + 40], [2700, u + 300], [-700, u + 300]], true, .5); ctx.fill();
    if (o.cadir) for (let i = 0; i < o.cadir; i++) yurt(160 + i * (1700 / o.cadir) + hash(i + 2) * 90, u + 4 + hash(i) * 14, .26 + hash(i + 7) * .08, t, i, { saat }); });
  para(c, .8, () => { ctx.fillStyle = G.cim; ctx.fillRect(-1200, u + 10, W + 2400, 1400); ctx.strokeStyle = rgba(OL, .8); ctx.lineWidth = 3.4 * LWK; ctx.beginPath(); ctx.moveTo(-1200, u + 10); ctx.lineTo(W + 1200, u + 10); ctx.stroke(); });
  ctx.fillStyle = vgrad(u + 10, H + 300, [[0, rgba(G.cimK, 0)], [1, rgba(G.cimK, .95)]]); ctx.fillRect(-1200, u + 10, W + 2400, 1400);
  for (let i = 0; i < 46; i++) { const h = k => hash(i * 3.3 + k + (o.seed || 0)), y = u + 40 + Math.pow(h(1), .8) * (H - u + 60), x = -300 + h(2) * (W + 600), s = .4 + (y - u) / 420, sw = Math.sin(t * 1.6 + x * .01) * 4 * s; for (const d of [-7, 0, 7]) taper([[x + d * s * .5, y], [x + d * s + sw * .5, y - 13 * s], [x + d * 1.5 * s + sw, y - 24 * s]], 5 * s, G.cimK, [.02, .6]); }
}
// uzaktaki yuvarlak kece cadir (taban orta (x,y)); s 1 = 600 px genis
function yurt(x, y, s, t, seed = 1, o = {}) {
  const nn = o.saat === 'gece' ? c => mixc(c, '#1a2750', .58) : o.saat === 'aksam' ? c => mixc(c, '#8a4a6a', .28) : c => c;
  ctx.save(); ctx.translate(x, y); olcek(s, () => {
    cel(P_smooth([[-300, 0], [-306, -170], [-262, -200], [262, -200], [306, -170], [300, 0]], .15), nn(PAL.kece), nn(PAL.keceSh), 90, 0);
    cel(P_smooth([[-316, -176], [-200, -290], [-52, -352], [52, -352], [200, -290], [316, -176]], .3), nn('#f0dfba'), nn(PAL.keceSh), 90, 0); ctx.save(); ctx.beginPath(); ctx.rect(-306, -204, 612, 44); ctx.clip(); bordur(-306, 306, -200, 36, { col: nn(seed % 2 ? PAL.kizil : PAL.turkuazSh), mot: nn('#f1dfb6'), ic: nn(PAL.turkuaz) }); ctx.restore();
    cel(P_ell(0, -352, 56, 16), nn(PAL.ahsap), nn(PAL.ahsapSh), 0, 5); if (o.saat === 'gece') { ink(P_rr(-62, -168, 124, 170, [10, 10, 0, 0]), '#ffb84f'); glow(0, -80, 260, '#ffb04a', .3); } else cel(P_rr(-62, -168, 124, 170, [10, 10, 0, 0]), nn(PAL.kizilSh), nn('#5b1510'), 20, 0);
    if (o.duman !== false) for (let i = 0; i < 4; i++) { const k = ((t * .25 + i / 4 + hash(seed)) % 1); ctx.fillStyle = `rgba(235,225,215,${.35 * (1 - k)})`; ctx.beginPath(); ctx.arc(Math.sin(k * 5 + seed) * 26 * k, -376 - k * 190, 18 + k * 38, 0, TAU); ctx.fill(); }
  }); ctx.restore();
}
// cadir ici: kece duvar, kafes (kerege), ust bordur, hali, kapi/pencere aciklik. zemin = y
// o = { saat (acikliktan gorunen), aciklik [x,y,w,h] | null, isik: 'gun'|'gece', zemin, hali [x, w], bordurY }
function cadirIci(c, t, o = {}) {
  const gece = o.isik === 'gece', z = o.zemin ?? 800, d1 = gece ? '#6b4a34' : '#e6cda0', d2 = gece ? '#3c271d' : '#c9a876';
  para(c, .75, () => {
    ctx.fillStyle = vgrad(-200, z, [[0, d2], [.45, d1], [1, mixc(d1, d2, .45)]]); ctx.fillRect(-900, -500, W + 1800, z + 520);
    pools(3, 7, [0, 140, W, 420], gece ? '#ffb765' : '#fff6dd', gece ? .07 : .16);
    // kafes
    ctx.save(); ctx.beginPath(); ctx.rect(-900, z - 330, W + 1800, 330); ctx.clip(); for (const [w, col] of [[15, rgba(OL, .55)], [8, gece ? '#6a4630' : '#b5834f']]) { ctx.strokeStyle = col; ctx.lineWidth = w; for (let x = -1300; x < W + 1300; x += 118) { ctx.beginPath(); ctx.moveTo(x, z + 10); ctx.lineTo(x + 340, z - 340); ctx.moveTo(x + 340, z + 10); ctx.lineTo(x, z - 340); ctx.stroke(); } } ctx.restore();
    cel(P_rr(-900, z - 352, W + 1800, 26, 4), gece ? '#6a4630' : PAL.ahsapHi, gece ? '#4b3020' : PAL.ahsap, 0, -7);
    if (o.aciklik !== null) { const [ax, ay, aw, ah] = o.aciklik || [1290, 330, 300, z - 330]; ctx.save(); P_rr(ax, ay, aw, ah, [aw * .4, aw * .4, 0, 0])(); ctx.clip(); const G = GOK[o.saat || 'gunduz']; ctx.fillStyle = vgrad(ay, ay + ah, [[0, G.ust], [.6, G.alt], [.62, G.cim], [1, G.cimK]]); ctx.fillRect(ax, ay, aw, ah); mountain(ax + aw * .35, ay + ah * .61, aw * .9, ah * .26, G.dag, G.dagI, { snow: '#ffffff' }); mountain(ax + aw * .95, ay + ah * .61, aw * .8, ah * .2, G.dag, G.dagI, {}); yurt(ax + aw * .5, ay + ah * .72, .17, t, 2, { saat: o.saat }); ctx.restore(); P_rr(ax, ay, aw, ah, [aw * .4, aw * .4, 0, 0])(); ctx.strokeStyle = OL; ctx.lineWidth = LW * LWK; ctx.stroke();
      cel(P_smooth([[ax - 30, ay + 10], [ax + 34, ay - 16], [ax + 46, ay + ah * .3], [ax + 8, ay + ah * .62], [ax + 22, ay + ah], [ax - 40, ay + ah]], .3), PAL.kizil, PAL.kizilSh, 14, 0); cel(P_smooth([[ax + aw + 30, ay + 10], [ax + aw - 34, ay - 16], [ax + aw - 46, ay + ah * .3], [ax + aw - 8, ay + ah * .62], [ax + aw - 22, ay + ah], [ax + aw + 40, ay + ah]], .3), PAL.kizil, PAL.kizilSh, 14, 0);
      if (!gece) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = 'rgba(255,240,200,.10)'; poly([[ax, ay], [ax + aw, ay], [ax + aw - 420, z + 260], [ax - 760, z + 260]]); ctx.fill(); ctx.restore(); } }
    bordur(-900, W + 900, o.bordurY ?? 26, 62);
    // tavan kirisleri
    for (let i = -3; i <= 14; i++) line([[W / 2 + (i - 5.5) * 190, (o.bordurY ?? 26) - 4], [W / 2 + (i - 5.5) * 60, -420]], 12, gece ? '#4b3020' : PAL.ahsap, false);
  });
  // zemin + hali
  ctx.fillStyle = vgrad(z, H + 200, [[0, gece ? '#4a3022' : '#b98d5a'], [1, gece ? '#2b1a13' : '#8a6238']]); ctx.fillRect(-900, z, W + 1800, 900); ctx.strokeStyle = OL; ctx.lineWidth = LW * LWK; ctx.beginPath(); ctx.moveTo(-900, z); ctx.lineTo(W + 900, z); ctx.stroke();
  if (o.hali !== null) { const [hx, hw] = o.hali || [W / 2, 1150], hy = z + 34, hh = 190; hali(hx, hy, hw, hh); }
}
// perspektifli hali (ust kenar orta (x,y))
function hali(x, y, w, h, o = {}) {
  const e = .14, P = [[x - w / 2 + w * e * .5, y], [x + w / 2 - w * e * .5, y], [x + w / 2 + w * e * .3, y + h], [x - w / 2 - w * e * .3, y + h]]; ctx.fillStyle = 'rgba(0,0,0,.18)'; poly(P.map(p => [p[0] + 6, p[1] + 9])); ctx.fill();
  ink(P_poly(P), o.col || PAL.kizil, { shade: () => { const at = (u, v) => [lerp(lerp(P[0][0], P[1][0], u), lerp(P[3][0], P[2][0], u), v), y + h * v]; const q = (a, b, c2, d, col) => { ctx.fillStyle = col; poly([at(a, b), at(c2, b), at(c2, d), at(a, d)]); ctx.fill(); };
    q(.03, .12, .97, .88, PAL.altin); q(.045, .18, .955, .82, PAL.kizilSh); q(.07, .26, .93, .74, PAL.lacivert); for (let i = 0; i < 7; i++) { const [cx, cy] = at(.13 + i * .123, .5), r = h * .2; ctx.save(); ctx.translate(cx, cy); ctx.scale(1.5, .62); ctx.fillStyle = i % 2 ? PAL.altin : PAL.turkuaz; const S = []; for (let j = 0; j < 16; j++) { const rr = j % 2 ? r * .72 : r, a = j / 16 * TAU; S.push([Math.cos(a) * rr, Math.sin(a) * rr]); } poly(S); ctx.fill(); ctx.fillStyle = PAL.kizil; ctx.beginPath(); ctx.arc(0, 0, r * .32, 0, TAU); ctx.fill(); ctx.restore(); } } });
  for (let i = 0; i <= 34; i++) { const yy = y + h * (i / 34); for (const s of [-1, 1]) { const xx = lerp(s < 0 ? P[0][0] : P[1][0], s < 0 ? P[3][0] : P[2][0], i / 34); line([[xx, yy], [xx + s * 15, yy + 2]], 2.4, '#e9dcc0', false); } }
}
// kandil / meş'ale / mangal
function mangal(x, y, s, t, seed = 1) { ctx.save(); ctx.translate(x, y); olcek(s, () => { for (const sg of [-1, 0, 1]) line([[sg * 20, -90], [sg * 62, 0]], 9, '#3a2c25', false); flame(0, -118, 170, t, seed); cel(P_smooth([[-86, -128], [86, -128], [58, -76], [-58, -76]], .3), PAL.altin, PAL.altinSh, 14, 0); }); ctx.restore(); glow(x, y - 150 * s, 330 * s, PAL.fire2, .26 + .04 * Math.sin(t * 7 + seed)); }
// taht: yuksek arkalikli, yildizli. (x,y) taban ortasi, s 1 = 900 px boy
function taht(x, y, s) { ctx.save(); ctx.translate(x, y); olcek(s, () => {
  cel(P_smooth([[-190, -30], [-190, -640], [-130, -780], [0, -880], [130, -780], [190, -640], [190, -30]], .12), PAL.altin, PAL.altinSh, 40, 0); cel(P_smooth([[-146, -60], [-146, -620], [-100, -730], [0, -806], [100, -730], [146, -620], [146, -60]], .22), PAL.kizil, PAL.kizilSh, 34, 0); yayOk(0, -650, 60);
  for (const sg of [-1, 1]) { cel(P_rr(sg * 190 - 34, -400, 68, 400, 12), PAL.ahsap, PAL.ahsapSh, 18, 0); cel(P_ell(sg * 190, -414, 42, 26), PAL.altin, PAL.altinSh, 12, 0); }
  cel(P_rr(-206, -262, 412, 70, 20), '#c7463a', PAL.kizilSh, 0, -16); cel(P_rr(-230, -196, 460, 140, 10), PAL.ahsap, PAL.ahsapSh, 40, 0); ctx.save(); ctx.beginPath(); ctx.rect(-226, -160, 452, 66); ctx.clip(); bordur(-240, 240, -158, 60, { col: PAL.turkuazSh }); ctx.restore(); cel(P_rr(-280, -58, 560, 60, 8), PAL.ahsapHi, PAL.ahsap, 60, 0);
}); ctx.restore(); }
// at (yandan, saga bakar). (x,y) taban, s 1 = 900 px boy. faz = kosu fazi (null: durur). binici: fn cizer (sirt noktasi (0,0))
function at(o) {
  const c = o.renk || ['#7a4a2c', '#573220'], ye = o.yele || '#24160f', f = o.faz ?? 0, k = o.faz == null ? 0 : 1, t = o.t || 0; ctx.save(); ctx.translate(o.x, o.y); if (o.yon === -1) ctx.scale(-1, 1); olcek(o.s, () => {
    const hop = k * Math.sin(f * 2) * 16, bac = (x, ph, arka) => { const a = k * Math.sin(f + ph) * .62, b = k * Math.max(0, Math.cos(f + ph)) * .9, K = [x + Math.sin(a) * 170, -430 + Math.cos(a) * 190 + hop], F = [K[0] + Math.sin(a - b) * 190, K[1] + Math.cos(a - b) * 196]; const col = arka ? [c[1], mixc(c[1], '#000000', .2)] : c; cel(P_limb([x, -440 + hop], K, 58, 31), col[0], col[1], 16, 0); cel(P_limb(K, F, 29, 21), col[0], col[1], 9, 0); cel(P_smooth([[F[0] - 25, F[1]], [F[0] + 23, F[1]], [F[0] + 38, F[1] + 44], [F[0] - 27, F[1] + 44]], .2), '#2e211b', '#1c1310', 6, 0); };
    ctx.save(); ctx.translate(0, hop); cel(P_smooth([[-330, -590], [-400, -560], [-450 + Math.sin(t * 3) * 14, -430], [-430 + Math.sin(t * 3) * 24, -270], [-392, -300], [-372, -430], [-318, -520]], .5), ye, '#120b08', 10, 0); ctx.restore();
    bac(-250, 2.4, true); bac(210, .4, true); bac(-190, 0, false); bac(260, 3.3, false);
    ctx.save(); ctx.translate(0, hop); const gv = P_smooth([[-330, -600], [-200, -650], [40, -622], [200, -668], [330, -640], [340, -500], [250, -398], [40, -372], [-180, -382], [-320, -430], [-352, -520]], .5); cel(gv, c[0], c[1], 20, -26);
    const bas = k * Math.sin(f * 2 + .6) * .05 + (o.basEg || 0); ctx.save(); ctx.translate(250, -580); ctx.rotate(bas); ctx.translate(-250, 580);
    cel(P_smooth([[188, -650], [276, -800], [348, -900], [420, -900], [430, -830], [390, -720], [346, -560], [270, -500]], .45), c[0], c[1], 16, -8);
    cel(P_smooth([[338, -906], [396, -948], [470, -920], [560, -836], [574, -790], [536, -764], [450, -790], [388, -806], [344, -846]], .45), c[0], c[1], 10, -12); cel(P_poly([[372, -930], [380, -1004], [414, -936]]), c[0], c[1], 8, 0); ctx.fillStyle = '#160d0a'; ctx.beginPath(); ctx.ellipse(446, -872, 11, 13, 0, 0, TAU); ctx.fill(); ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(450, -877, 4, 0, TAU); ctx.fill(); ctx.beginPath(); ctx.arc(552, -806, 6, 0, TAU); ctx.fillStyle = OL; ctx.fill();
    cel(P_smooth([[392, -960], [340, -930], [276, -830], [196, -668], [236, -668], [300, -770], [352, -858], [404, -916]], .5), ye, '#120b08', 8, 0);
    for (const p of [[[404, -930], [420, -786]], [[506, -886], [488, -778]], [[416, -826], [494, -826]]]) line(p, 8, o.kosum || PAL.kizil, false); line([[430, -800], [330, -700], [150, -668]], 5, OL); ctx.restore();
    cel(P_smooth([[-130, -652], [120, -640], [140, -470], [-150, -470]], .25), o.ortu || PAL.turkuaz, o.ortuSh || PAL.turkuazSh, 18, 0); ctx.save(); ctx.beginPath(); ctx.rect(-148, -520, 288, 34); ctx.clip(); bordur(-160, 160, -520, 32, { col: PAL.kizil }); ctx.restore(); cel(P_smooth([[-110, -652], [-86, -700], [0, -664], [70, -690], [94, -640], [0, -628]], .5), PAL.deri, PAL.deriSh, 8, 0);
    if (o.binici) { ctx.save(); ctx.translate(-8, -664); o.binici(); ctx.restore();
      const bc = o.bacak || [PAL.kizil, PAL.kizilSh], cz = o.cizme || [PAL.deri, PAL.deriSh];   // binicinin yandan gorunen bacagi + uzengi
      cel(P_limb([72, -470], [52, -338], 32, 27), cz[0], cz[1], 10, 0); cel(P_smooth([[26, -346], [80, -346], [118, -318], [116, -296], [28, -296]], .35), cz[0], cz[1], 8, 0); line([[60, -560], [66, -300]], 5, PAL.deriSh, false); line([[22, -290], [122, -290]], 9, PAL.altin, false);
      cel(P_smooth([[-70, -676], [30, -690], [104, -610], [116, -500], [94, -448], [44, -452], [10, -540], [-60, -600]], .45), bc[0], bc[1], 14, -10); } ctx.restore();
  }); ctx.restore();
}
// kalabalik ordu silueti: x0…x1 arasi, taban y, boy h. o = { col, sancak: renk|null, sancakAra, seed, mizrak (0…1, kucuk = cok mizrak), kalkan: renk, sivri: false }
function ordu(x0, x1, y, h, t, o = {}) {
  const n = Math.round((x1 - x0) / (h * .34)), col = o.col || '#3a2430';
  for (let i = 0; i <= n; i++) { const q = k => hash((o.seed || 1) * 19 + i * 3.7 + k), x = x0 + i * (x1 - x0) / n + (q(1) - .5) * h * .2, b = Math.sin(t * 3 + i * 1.9) * h * .012, hh = h * (.86 + .2 * q(2)); ctx.fillStyle = col;
    ctx.beginPath(); ctx.ellipse(x, y - hh * .80 + b, hh * .1, hh * .12, 0, 0, TAU); ctx.fill(); if (o.sivri !== false) { poly([[x - hh * .1, y - hh * .84 + b], [x, y - hh * 1.06 + b], [x + hh * .1, y - hh * .84 + b]]); ctx.fill(); }
    smooth([[x - hh * .09, y - hh * .73 + b], [x + hh * .09, y - hh * .73 + b], [x + hh * .19, y - hh * .62 + b], [x + hh * .17, y - hh * .34 + b], [x + hh * .21, y + 2], [x - hh * .21, y + 2], [x - hh * .17, y - hh * .34 + b], [x - hh * .19, y - hh * .62 + b]], true, .35); ctx.fill();
    if (q(3) > (o.mizrak ?? .35)) { ctx.strokeStyle = col; ctx.lineWidth = Math.max(2, h * .024); ctx.beginPath(); ctx.moveTo(x + hh * .2, y + b); ctx.lineTo(x + hh * .22, y - hh * 1.5 + b); ctx.stroke(); poly([[x + hh * .22 - h * .035, y - hh * 1.48 + b], [x + hh * .22, y - hh * 1.64 + b], [x + hh * .22 + h * .035, y - hh * 1.48 + b]]); ctx.fill(); }
    if (o.kalkan && q(5) > .5) { ctx.fillStyle = o.kalkan; ctx.beginPath(); ctx.arc(x - hh * .08, y - hh * .42 + b, hh * .15, 0, TAU); ctx.fill(); }
    if (o.sancak && i % (o.sancakAra || 6) === 3) { const px = x - hh * .2; ctx.strokeStyle = col; ctx.lineWidth = Math.max(2.4, h * .03); ctx.beginPath(); ctx.moveTo(px, y); ctx.lineTo(px, y - hh * 2.1); ctx.stroke(); const w = hh * .62, u = [], d = []; for (let j = 0; j <= 5; j++) { const f = Math.sin(t * 4 - j * .9 + i) * w * .05 * j / 5 * 2; u.push([px + j / 5 * w, y - hh * 2.08 + f]); d.push([px + j / 5 * w, y - hh * 1.66 + f]); } ctx.fillStyle = o.sancak; poly([...u, ...d.reverse()]); ctx.fill(); } }
}
// akilda tut sadagi: deri sadak, icinde etiketli oklar. L = [{ ad, k (0…1 giris), cizik (0…1), alt, altK }]. (x,y) sadagin agzi orta
function sadak(x, y, s, t, L, o = {}) {
  ctx.save(); ctx.translate(x, y); ctx.rotate((o.eg ?? 0) + Math.sin(t * 1.2) * .012); olcek(s, () => {
    line([[-86, -8], [-40, -360], [40, -360], [86, -8]], 12, PAL.deriSh);
    L.forEach((a, i) => { if (a.k <= 0) return; const n = L.length, xx = (i - (n - 1) / 2) * 62, eg = (i - (n - 1) / 2) * .30 + (n === 1 ? -.05 : 0), yy = lerp(-420, 0, eback(clamp(a.k))); ctx.save(); ctx.translate(xx, 60 + yy); ctx.rotate(eg); ctx.globalAlpha *= clamp(a.k * 4); cel(P_rr(-5, -250, 10, 330, 4), PAL.ahsapHi, PAL.ahsap, 3, 0, { lw: 3.2 }); for (const sg of [-1, 1]) cel(P_poly([[sg * 4, -244], [sg * 26, -262], [sg * 26, -196], [sg * 4, -170]]), i ? PAL.altin : PAL.turkuaz, i ? PAL.altinSh : PAL.turkuazSh, 5, 0, { lw: 3.2 }); ctx.restore(); });
    const g = P_smooth([[-104, -14], [104, -14], [94, 200], [78, 420], [0, 452], [-78, 420], [-94, 200]], .22); cel(g, PAL.deri, PAL.deriSh, 34, 0, { shade: () => { bordur(-140, 140, 26, 52, { col: PAL.kizilSh }); bordur(-140, 140, 334, 44, { col: PAL.turkuazSh, ic: PAL.kizil }); for (const sg of [-1, 1]) { ctx.setLineDash([12, 9]); line([[sg * 86, 84], [sg * 72, 330]], 3, '#d8b27c', false); ctx.setLineDash([]); } yayOk(0, 200, 52); } }); cel(P_rr(-114, -30, 228, 34, 14), PAL.deriHi, PAL.deri, 0, 8);
    // etiketler
    L.forEach((a, i) => { if (a.k <= 0) return; const n = L.length, sg = n === 1 ? 1 : (i ? 1 : -1), px = a.px ?? sg * 290, py = a.py ?? -170, h = a.alt ? 150 : 104; ctx.font = `900 ${a.fs || 40}px Round`; const w = a.w ?? Math.max(ctx.measureText(a.ad).width, a.alt ? ctx.measureText(a.alt).width : 0) + 96; const q = clamp(a.k * 1.4 - .4); if (q <= 0) return; line([[sg * 30 + (i - (n - 1) / 2) * 40, -150], [(sg * 30 + px) / 2, py + 60], [px - sg * w * .42, py]], 5, '#7a4a2c'); ctx.save(); ctx.translate(px, py); ctx.rotate(sg * .045 + Math.sin(t * 1.7 + i) * .02); const e = lerp(.5, 1, eback(q)); ctx.scale(e, e);
      cel(P_rr(-w / 2, -h / 2, w, h, 14), PAL.paper, PAL.paperSh, 0, -10); ink(P_ell(-sg * w * .42, 0, 9, 9), '#7a4a2c', { lw: 3 }); txt(a.ad, 10 * sg, a.alt ? -26 : 2, { font: `900 ${a.fs || 40}px Round`, fill: OL }); if (a.cizik > 0) { const tw = w * .8; taper([[-tw / 2, -26], [-tw / 2 + tw * .5 * clamp(a.cizik), -32], [-tw / 2 + tw * clamp(a.cizik), -24]], 13, PAL.red, [.1, .2]); } if (a.alt && a.altK > 0) { ctx.save(); ctx.globalAlpha = clamp(a.altK * 3); txt(a.alt, 0, 34, { font: '900 38px Round', fill: PAL.red }); ctx.restore(); } ctx.restore(); });
  }); ctx.restore();
}
// yer sofrasi: yuvarlak bakir sini, ortada pilav, etrafinda ekmek, testi, kaseler. (x,y) sini ortasi (yere degen), s 1 = 760 px genis
function sofra(x, y, s, t) { ctx.save(); ctx.translate(x, y); olcek(s, () => {
  golge(0, 26, 400, .3); for (const sg of [-1, 1]) cel(P_seg([sg * 170, -50], [sg * 210, 22], 36, 30, 8), PAL.ahsap, PAL.ahsapSh, 8, 0);
  cel(P_ell(0, -66, 380, 74), PAL.altin, PAL.altinSh, 0, -16); cel(P_ell(0, -74, 340, 58), '#f0c25a', '#cf9a35', 0, -10);
  const kase = (cx, cy, r, ic) => { cel(P_smooth([[cx - r, cy - r * .3], [cx + r, cy - r * .3], [cx + r * .62, cy + r * .42], [cx - r * .62, cy + r * .42]], .3), PAL.turkuaz, PAL.turkuazSh, r * .35, 0); ink(P_ell(cx, cy - r * .3, r, r * .24), ic); };
  kase(-236, -92, 52, '#a63c28'); kase(240, -92, 52, '#e8dcc0'); for (const [ex, ey, a] of [[-140, -58, -.1], [150, -54, .15], [-70, -44, .1]]) { cel(P_ell(ex, ey, 62, 21, a), '#d99a4e', '#a86b2c', 0, -6); for (let i = -1; i <= 1; i++) line([[ex + i * 22 - 5, ey - 8], [ex + i * 22 + 5, ey + 6]], 3, '#8a5522', false); }
  cel(P_smooth([[-150, -92], [-96, -176], [0, -216], [96, -176], [150, -92], [0, -66]], .5), '#f5e6bd', '#d8bf86', 30, 0, { shade: () => { for (let i = 0; i < 46; i++) { const px = (hash(i) - .5) * 250, py = -84 - hash(i + 60) * 116; ctx.fillStyle = i % 5 === 0 ? '#c8762c' : 'rgba(255,255,255,.75)'; ctx.beginPath(); ctx.ellipse(px, py, 7, 3, hash(i + 9) * 3, 0, TAU); ctx.fill(); } } });
  cel(P_limb([-26, -200], [26, -226], 15, 22), '#8d4a22', '#66300f', 5, 0); cel(P_limb([-40, -194], [-62, -184], 8, 8), '#f4ead6', '#cfc0a2', 3, 0);
  cel(P_smooth([[288, -240], [324, -240], [330, -206], [362, -160], [352, -96], [306, -80], [260, -96], [250, -160], [282, -206]], .45), '#b5633a', '#874423', 20, 0); line([[346, -196], [386, -176], [360, -128]], 11, OL); line([[346, -196], [386, -176], [360, -128]], 5, '#b5633a');
  for (let i = 0; i < 3; i++) { const P = []; for (let j = 0; j <= 7; j++) P.push([(i - 1) * 54 + Math.sin(t * 2 + j * .8 + i * 2) * 11, -236 - j * 20]); taper(P, 9, 'rgba(255,255,255,.38)', [.3, .5]); }
}); ctx.restore(); }
