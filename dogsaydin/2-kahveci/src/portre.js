// portre.js : buyuk gogus portreleri (bu stilin temel cekimi). Yuz 3/4 donuk, varsayilan izleyicinin SAGINA bakar; yon:-1 aynalar.
// Orijin (0,0) = boyun cukuru. Tepe yaklasik −410 (sarikla −560), cene −62, omuzlar +60…+130, govde alti +760. s 1 = bas 340 px.
// portre({ kim, x, y, s, t, yon, faz,  fx (−1…1 yuz donusu), don (govde egimi), egik (bas egimi), kas (+1 catik … −1 kaygili), bak [dx,dy], kirp, saskin,
//          agiz:'duz'|'gulus'|'sirit'|'uzgun'|'acik'|'sikik', ac 0…1, giy, basi, renk:[acik,koyu], ter, kopuk 0…1 (tiras kopugu), is (yuzde kurum), on: fn (govde uzayinda, en ustte), arka: fn,
//          biyik ve sakal adlari KISI ile ayni: biyik ince dolgun pala uzun tuy yok · sakal kirli kisa dolgun sivri uzun pis yok ('pis' burada 'dolgun' gibi cizilir)
//          basYon:-1 (yalniz bas ters yone doner: omuz ustunden bakis), basX, basY (basi kaydirir), basOn: fn (bas uzayinda, yuzun ustune) })
// PORTRE kaydinda ayrica: yuz: fn(K) (yuzun ustune, basligin altina kendi ciziminiz; K rehberin 9. bolumunde)
// PORTRE'ye yeni kisi, GIYSI'ye yeni giysi, BASLIK'a yeni baslik eklenebilir (film klasorunden; ornek: filmler/_sablon/cekimler/b0_kahraman.js).
const PORTRE = {
  sen:    { ten: ['#dba377', '#b3784f', '#edbd92'], sac: '#1f1511', biyik: 'ince', sakal: 'kirli', basi: 'sariksi', giy: 'cepken', renk: ['#23807c', '#155552'], goz: '#4a2c18', kas: 15 },
  murad:  { ten: ['#d39a6e', '#a86d45', '#e8b588'], sac: '#17100d', biyik: 'dolgun', sakal: 'dolgun', basi: 'sorguc', giy: 'kurklu', renk: ['#9d2230', '#6a131f'], goz: '#3a2415', kas: 20, iri: 1.1 },
  baba:   { ten: ['#cf9567', '#a36a43', '#e3b083'], sac: '#7d7168', biyik: 'pala', sakal: 'kirli', basi: 'sarik', giy: 'cepken', renk: ['#a8642c', '#75421a'], goz: '#4a2f1c', kas: 17, yasli: 1 },
  hasan:  { ten: ['#dfa87c', '#b98056', '#f3c9a0'], sac: '#5a4131', biyik: 'pala', sakal: 'yok', basi: 'kel', giy: 'cepken', renk: ['#6b7f3a', '#475724'], goz: '#4a3018', kas: 14, tombul: 1 },
  yeniceri:{ ten: ['#c98f62', '#9b633d', '#dda97b'], sac: '#241813', biyik: 'pala', sakal: 'yok', basi: 'bork', giy: 'dolama', renk: ['#a83228', '#731d17'], goz: '#33210f', kas: 19 },
  esnaf1: { ten: ['#d8a076', '#ae754c', '#eab98d'], sac: '#3a2a20', biyik: 'dolgun', sakal: 'dolgun', basi: 'sarik', giy: 'cubbe', renk: ['#5a4a86', '#3c3060'], goz: '#4a3018', kas: 15 },
  esnaf2: { ten: ['#c88e60', '#9b643d', '#dca87a'], sac: '#8b8078', biyik: 'dolgun', sakal: 'uzun', basi: 'sarik', giy: 'cubbe', renk: ['#3f6d52', '#284a37'], goz: '#3a2818', kas: 15, yasli: 1 },
  esnaf3: { ten: ['#e2ae84', '#bb825a', '#f2c9a2'], sac: '#5e3f26', biyik: 'ince', sakal: 'yok', basi: 'takke', giy: 'cepken', renk: ['#b5872f', '#7f5c1b'], goz: '#5a3c1e', kas: 12 },
};
// Film klasorunden eklenen giysiler ve basliklar. Bir ad burada varsa asagidaki hazir cizimlerin yerine o calisir:
//   GIYSI.ad  = ({ r, q, C, t, o, K, om }) => {…}   govde uzayi (boyun cizilmis gelir); om = omuzdan asagi butun govdenin yolu, q = irilik
//   BASLIK.ad = (K, C, t, f, o) => {…}              bas uzayi: alin cizgisi y ≈ −330, tepe y ≈ −406, yuz x −120…120; f = yuz donusu
const GIYSI = {}, BASLIK = {};
const pX = (P, f) => P.map(p => [p[0] + f * (p[2] ?? 1), p[1]]);
function portre(o) {
  const K = PORTRE[o.kim || 'sen'], t = o.t || 0, C = { a: K.ten[0], g: K.ten[1], i: K.ten[2] }, giy = o.giy || K.giy, basi = o.basi === undefined ? K.basi : o.basi, r = o.renk || K.renk, q = K.iri || 1, br = Math.sin(t * 1.9 + (o.faz || 0));
  ctx.save(); ctx.translate(o.x, o.y); if (o.yon === -1) ctx.scale(-1, 1); ctx.rotate(o.don || 0);
  olcek(o.s ?? 1, () => {
    if (o.arka) o.arka();
    if (basi === 'kukulet') pKukuletArka(t);
    ctx.save(); ctx.translate(0, br * 2.2); pGovde(giy, r, q, C, t, o, K); ctx.restore();
    ctx.save(); ctx.translate(6 + (o.basX || 0), -40 + br * 3.2 + (o.basY || 0)); ctx.rotate((o.egik || 0) + br * .006); if (o.basYon === -1) ctx.scale(-1, 1); ctx.translate(-6, 40);
    pBas(K, C, o, t, basi); if (o.basOn) o.basOn();
    ctx.restore();
    if (basi === 'kukulet') pKukuletOn(t, br);
    if (o.on) o.on();
  });
  ctx.restore();
}
// ── govde ───────────────────────────────────────────────────────────────────────────────────
function pGovde(giy, r, q, C, t, o, K) {
  // boyun
  cel(P_smooth([[-66, -150], [70, -130], [66, -20], [96, 40], [-96, 44], [-70, -20]], .3), C.a, C.g, 58, 0, { shade: () => { ctx.fillStyle = rgba('#3a1a0c', .28); smooth([[-80, -140], [80, -120], [74, -62], [10, -30], [-60, -56]], true, .5); ctx.fill(); line([[28, -40], [40, 0], [24, 30]], 3, rgba(OL, .4)); } });
  const om = P_smooth([[-62, -22], [-120, 12], [-226 * q, 54], [-298 * q, 128], [-322 * q, 300], [-336 * q, 780], [288 * q, 780], [272 * q, 300], [246 * q, 122], [186 * q, 52], [98, 14], [56, -20]], .32);
  if (GIYSI[giy]) { GIYSI[giy]({ r, q, C, t, o, K, om }); return; }
  if (giy === 'cepken') {
    cel(om, '#efe4cb', '#c7b795', 60, 0, { shade: () => { ctx.strokeStyle = rgba('#9b8257', .4); ctx.lineWidth = 3; for (let i = -7; i <= 7; i++) { ctx.beginPath(); ctx.moveTo(i * 26, 0); ctx.lineTo(i * 30, 780); ctx.stroke(); } line([[8, 20], [12, 200], [10, 500]], 3.4, rgba(OL, .55)); for (let i = 0; i < 6; i++) { ctx.fillStyle = '#8a5a2c'; ctx.beginPath(); ctx.arc(10, 62 + i * 66, 6.5, 0, TAU); ctx.fill(); } } });
    pKolCizgi(q); // gomlek kollari
    for (const sg of [-1, 1]) { const f = sg < 0 ? 1 : .86, yn = P_smooth([[sg * 58 * f, -14], [sg * 122 * f, 16], [sg * 214 * f * q, 56], [sg * 236 * f * q, 180], [sg * 222 * f * q, 420], [sg * 232 * f * q, 780], [sg * 118 * f, 780], [sg * 108 * f, 380], [sg * 84 * f, 160]], .32);
      cel(yn, r[0], r[1], sg < 0 ? 50 : 30, 0, { shade: () => { for (const [w, c] of [[17, '#d9a13c'], [6, r[1]]]) { ctx.strokeStyle = c; ctx.lineWidth = w; smooth([[sg * 62 * f, -10], [sg * 96 * f, 160], [sg * 120 * f, 380], [sg * 132 * f, 780]], false, .5); ctx.stroke(); } for (let i = 0; i < 3; i++) { ctx.strokeStyle = rgba('#e2b458', .8); ctx.lineWidth = 4.5; const cx = sg * (162 * f), cy = 190 + i * 92; ctx.beginPath(); ctx.arc(cx, cy, 20, sg > 0 ? .4 : 2.7, sg > 0 ? 4.8 : 7.1); ctx.stroke(); } } }); }
    cel(P_smooth([[-64, -30], [-30, 4], [8, 18], [44, 2], [60, -28], [72, -6], [44, 32], [10, 46], [-36, 34], [-82, -4]], .4), '#f3ead4', '#cdbf9f', 14, -4);   // hakim yaka
    if (o.havlu !== undefined && o.havlu !== false) { cel(P_smooth([[-104, -6], [-150, 22], [-228 * q, 58], [-252 * q, 220], [-244 * q, 470], [-126, 486], [-118, 220], [-70, 60]], .28), '#f4efe4', '#cbc3b2', 30, 0, { shade: () => { ctx.fillStyle = '#b8443a'; ctx.fillRect(-300, 410, 240, 12); ctx.fillRect(-300, 432, 240, 6); } }); for (const x of [-222, -190, -158]) line([[x, 70], [x - 4, 260], [x, 460]], 2.6, rgba(OL, .25)); }
    if (o.onluk) cel(P_smooth([[-120, 330], [10, 316], [140, 330], [170, 780], [-170, 780]], .2), '#7d4a28', '#58311a', 40, 0, { shade: () => { ctx.fillStyle = rgba('#c98a4a', .7); for (let i = -5; i < 6; i++) ctx.fillRect(i * 36, 320, 8, 470); } });
  } else if (giy === 'kurklu') {
    cel(om, r[0], r[1], 64, 0, { shade: () => { pLale(-215 * q, 250, 1.1); pLale(-236 * q, 480, 1.1); pLale(205 * q, 280, 1); pLale(220 * q, 520, 1); pLale(-250 * q, 690, 1.1); } });
    pKolCizgi(q);
    cel(P_smooth([[-52, -10], [58, -10], [84, 200], [96, 780], [-96, 780], [-78, 200]], .3), '#d9a441', '#a97321', 30, 0, { shade: () => { for (let j = 0; j < 9; j++) for (let i = -2; i <= 2; i++) { const x = i * 46 + (j % 2) * 23 + 6, y = 50 + j * 74; ctx.fillStyle = rgba('#8f1f2b', .8); smooth([[x, y - 20], [x + 14, y], [x, y + 20], [x - 14, y]], true, .3); ctx.fill(); } line([[4, 10], [6, 780]], 3.4, rgba(OL, .6)); for (let i = 0; i < 7; i++) ink(P_ell(5, 60 + i * 84, 11, 11), '#f2d68a', { lw: 3 }); } });
    for (const sg of [-1, 1]) { const P = [], f = sg < 0 ? 1 : .86, ic = [[56, -16], [92, 130], [104, 330], [108, 780]], ds = [[250, 780], [236, 380], [214, 150], [150, 16], [96, -22]]; ic.forEach(p => P.push([sg * p[0] * f, p[1]])); ds.forEach((p, i) => { const a = ds[i], b = ds[i + 1]; P.push([sg * a[0] * f * q, a[1]]); if (b) for (let j = 1; j < 6; j++) P.push([sg * (lerp(a[0], b[0], j / 6) + (j % 2 ? 12 : -2)) * f * q, lerp(a[1], b[1], j / 6)]); });
      cel(P_smooth(P, .45), '#6d4327', '#452716', 34, 0, { shade: () => { for (let i = 0; i < 46; i++) { const y = -10 + hash(i + sg * 7) * 780, x = sg * (90 + hash(i * 3 + 1) * 130) * f; line([[x, y], [x + sg * 6, y + 24]], 4, i % 3 ? rgba('#a06b41', .75) : rgba('#2c170c', .6), false); } } }); }
  } else if (giy === 'pelerin') {
    cel(om, r[0], r[1], 60, 0, { shade: () => { for (const [a, b, c] of [[-40, -90, -150], [40, 70, 120], [-130, -210, -260], [130, 190, 230]]) line([[a, 20], [b, 300], [c, 780]], 5, rgba('#05060c', .5)); } });
    cel(P_smooth([[-86, -20], [10, 60], [92, -22], [150, 40], [10, 128], [-150, 44]], .4), mixc(r[0], '#ffffff', .06), r[1], 20, -6); ink(P_ell(8, 92, 19, 19), '#b98a3a', { lw: 4 });
  } else if (giy === 'dolama') {
    cel(om, r[0], r[1], 60, 0); pKolCizgi(q);
    cel(P_smooth([[-66, -24], [8, 20], [64, -24], [84, 20], [22, 74], [6, 780], [-30, 780], [-14, 74], [-90, 22]], .25), '#e8b64a', '#b27f22', 12, 0); for (let i = 0; i < 7; i++) for (const sg of [-1, 1]) cel(P_seg([sg * 14, 120 + i * 88], [sg * 92, 112 + i * 88], 22, 14, 7), '#e8b64a', '#b27f22', 0, 5, { lw: 3.4 });
  } else {   // cubbe
    cel(om, '#e4d8bd', '#b9aa88', 60, 0, { shade: () => { line([[-50, -6], [20, 120], [44, 300], [40, 780]], 4, rgba(OL, .6)); line([[56, -14], [30, 60], [20, 120]], 4, rgba(OL, .6)); } });
    for (const sg of [-1, 1]) { const f = sg < 0 ? 1 : .86; cel(P_smooth([[sg * 60 * f, -18], [sg * 126 * f, 14], [sg * 232 * f * q, 54], [sg * 306 * f * q, 130], [sg * 330 * f * q, 300], [sg * 344 * f * q, 780], [sg * 112 * f, 780], [sg * 104 * f, 380], [sg * 86 * f, 150]], .3), r[0], r[1], sg < 0 ? 56 : 26, 0, { shade: () => { ctx.strokeStyle = '#d9a13c'; ctx.lineWidth = 12; smooth([[sg * 66 * f, -12], [sg * 92 * f, 150], [sg * 112 * f, 380], [sg * 120 * f, 780]], false, .5); ctx.stroke(); } }); }
    pKolCizgi(q);
  }
}
function pKolCizgi(q) { line([[-232 * q, 196], [-246 * q, 330], [-236 * q, 560], [-240 * q, 780]], 3.6, rgba(OL, .6)); line([[204 * q, 180], [214 * q, 330], [206 * q, 560], [210 * q, 780]], 3.6, rgba(OL, .6)); }
function pLale(x, y, s) { ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.fillStyle = '#e4b14a'; smooth([[0, -58], [16, -26], [38, -46], [34, 6], [0, 34], [-34, 6], [-38, -46], [-16, -26]], true, .4); ctx.fill(); ctx.fillStyle = '#7d1622'; smooth([[0, -28], [10, 0], [0, 18], [-10, 0]], true, .4); ctx.fill(); ctx.strokeStyle = '#e4b14a'; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(0, 34); ctx.quadraticCurveTo(-6, 62, 10, 84); ctx.stroke(); ctx.restore(); }
// ── bas ─────────────────────────────────────────────────────────────────────────────────────
function pBas(K, C, o, t, basi) {
  const f = (o.fx || 0) * 15, kp = o.kirp ?? kirp(t, (o.faz || 0) + 4), bak = o.bak || [0, 0], kas = o.kas ?? .35, tb = K.tombul ? 1 : 0, sacD = mixc(K.sac, '#000000', .4), sacA = mixc(K.sac, '#ffffff', .16);
  const YUZ = [[-112, -330], [-121, -262], [-119 - tb * 8, -200], [-108 - tb * 14, -146], [-74 - tb * 14, -96], [-12, -64 + tb * 4], [38, -56 + tb * 4], [78 + tb * 6, -72], [104 + tb * 10, -112], [115 + tb * 10, -160], [121 + tb * 3, -200], [110 + f * .3, -238], [118 + f * .3, -270], [116, -322], [82, -382], [0, -406], [-72, -390]];
  // enseden gorunen sac
  if (basi !== 'kel' && basi !== 'kukulet') cel(P_smooth([[-126, -330], [-138, -250], [-132, -176], [-96, -128], [-60, -150], [-70, -330]], .4), K.sac, sacD, 10, 0);
  // kulak (yakin taraf)
  cel(P_smooth([[-116, -250], [-138, -264], [-152, -238], [-146, -200], [-130, -176], [-114, -186]], .5), C.a, C.g, 8, 0); line([[-122, -244], [-138, -240], [-136, -212], [-124, -204]], 3, rgba(OL, .6));
  const yuz = P_smooth(YUZ, .42);
  ink(yuz, C.a, { shade: () => {
    // golge yuzleri: sol yan, goz cukuru, elmacik alti, burun yani, alt dudak alti (keskin kenarli)
    ctx.fillStyle = C.g;
    poly([[-140, -420], [-88, -410], [-78, -330], [-96, -270], [-84, -214], [-66, -150], [-30, -84], [-10, -40], [-140, -40]]); ctx.fill();
    ctx.fillStyle = rgba(C.g, .55); poly([[-84, -214], [-40, -186], [-16, -140], [-30, -84], [-66, -150]]); ctx.fill();
    poly([[8 + f, -282], [34 + f, -262], [44 + f, -196], [22 + f, -172], [4 + f, -196], [12 + f, -236]]); ctx.fill();
    poly([[-60 + f * .7, -262], [6 + f, -254], [8 + f, -226], [-26 + f * .8, -210], [-62 + f * .7, -222]]); ctx.fill(); poly([[66 + f, -254], [112, -264], [110, -224], [90 + f, -210], [70 + f, -222]]); ctx.fill();
    poly([[24 + f, -108], [66 + f, -108], [56 + f, -92], [34 + f, -92]]); ctx.fill();
    ctx.fillStyle = rgba(C.i, .8); poly([[-34, -392], [66, -396], [88, -340], [70, -296], [-10, -292], [-46, -326]]); ctx.fill(); poly([[-48, -204], [-12, -200], [0, -172], [-24, -156], [-46, -178]]); ctx.fill(); poly([[86 + f, -204], [108, -202], [106, -170], [90, -160]]); ctx.fill();
    ctx.fillStyle = rgba(C.i, .9); poly([[42 + f, -262], [54 + f, -258], [68 + f, -206], [58 + f, -194], [48 + f, -214]]); ctx.fill();
    if (K.yasli) { for (const y of [-338, -318]) line([[-40, y], [20, y + 6], [84, y - 2]], 2.6, rgba(OL, .3)); line([[-66, -212], [-84, -200]], 2.4, rgba(OL, .35)); line([[-66, -224], [-88, -222]], 2.4, rgba(OL, .35)); line([[-16 + f, -176], [-26, -140], [-18, -118]], 2.8, rgba(OL, .4)); }
    if (o.is) { ctx.fillStyle = 'rgba(28,20,18,.55)'; for (const [x, y, a, b] of [[-54, -170, 30, 12], [80, -168, 18, 10], [30, -350, 34, 12]]) { ctx.beginPath(); ctx.ellipse(x, y, a, b, .4, 0, TAU); ctx.fill(); } }
    if (basi === 'kel') { ctx.fillStyle = rgba('#ffffff', .5); smooth([[-6, -392], [46, -388], [70, -362], [40, -372], [0, -378]], true, .5); ctx.fill(); }
    if (K.sakal === 'kirli' || basi === 'kel') { ctx.fillStyle = rgba(K.sac, basi === 'kel' ? .1 : .2); poly([[-100, -190], [-62, -160], [-10, -152], [20, -168], [80, -160], [104, -176], [130, -120], [60, -30], [-60, -40]]); ctx.fill(); }
  } });
  // favori
  const tam = ['dolgun', 'uzun', 'kisa', 'pis'].includes(K.sakal);   // butun yanagi kaplayan sakal
  if (basi !== 'kel' && !tam) { ctx.fillStyle = K.sac; poly([[-118, -330], [-92, -330], [-90, -262], [-98, -214], [-108, -206], [-120, -240]]); ctx.fill(); }
  // sakal
  const my = -132;
  if (tam) { const d = { uzun: 92, kisa: -40 }[K.sakal] || 0;
    const S = P_smooth([[-120, -272], [-98, -262], [-90, -214], [-66, -172], [-30, -158], [-6 + f, -164], [6 + f, -140], [22 + f, -104], [68 + f, -104], [84 + f, -140], [98 + f * .6, -160], [116, -178], [126, -168], [124, -108], [104, -44 + d * .5], [56, 2 + d], [14, 10 + d], [-46, -14 + d * .8], [-96, -76 + d * .3], [-122, -160]], .36);
    cel(S, K.sac, sacD, 26, -4, { shade: () => { for (let i = 0; i < 15; i++) { const x = -96 + i * 15, y0 = -140 + Math.abs(i - 9) * -5 + (i > 5 && i < 12 ? 52 : 0); const y1 = -36 + d * .7 - Math.abs(i - 8) * 4; line([[x, y0], [x * .92 + 6, d < 0 ? (y0 + y1) / 2 : y0 + 50], [x * .8 + 14, y1]], 3.4, rgba(sacA, .8)); } } }); }
  if (K.sakal === 'sivri') cel(P_smooth([[-10 + f, -118], [16 + f, -102], [42 + f, -98], [68 + f, -102], [92 + f, -120], [98 + f * .8, -84], [78 + f * .6, -26], [48 + f * .4, 38], [20 + f * .4, -14], [-6 + f * .6, -64]], .4), K.sac, sacD, 14, -4, { shade: () => { for (let i = 0; i < 7; i++) line([[2 + f + i * 14, -100], [14 + f * .8 + i * 10, -56], [32 + f * .5 + i * 5, 2 - Math.abs(i - 3) * 12]], 3.2, rgba(sacA, .8)); } });
  // agiz
  const ag = o.agiz || 'duz', ac = o.ac ?? (ag === 'acik' ? .8 : 0), mx = 44 + f, dud = mixc(C.g, '#7a2a22', .42);
  if (ac > .06) { const h = 8 + 30 * ac; ink(P_smooth([[mx - 38, my - 4], [mx - 6, my - 12], [mx + 34, my - 5], [mx + 30, my + h * .6], [mx + 2, my + h], [mx - 28, my + h * .6]], .5), '#45130f', { lw: 3.6, shade: () => { ctx.fillStyle = '#f7efe2'; ctx.fillRect(mx - 40, my - 16, 80, 10 + h * .28); ctx.fillStyle = '#b84d42'; ctx.beginPath(); ctx.ellipse(mx + 2, my + h * 1.05, 24, h * .45, 0, 0, TAU); ctx.fill(); } }); }
  else if (ag === 'sirit') ink(P_smooth([[mx - 48, my - 14], [mx, my - 5], [mx + 42, my - 14], [mx + 28, my + 15], [mx, my + 21], [mx - 32, my + 15]], .5), '#f8f1e4', { lw: 3.8, shade: () => { line([[mx - 50, my + 4], [mx + 44, my + 3]], 2.6, rgba(OL, .45), false); for (let i = -3; i <= 3; i++) line([[mx + i * 12, my - 14], [mx + i * 11, my + 20]], 2, rgba(OL, .3), false); } });
  else { const u = { gulus: [-11, 4], uzgun: [9, -3], sikik: [2, 0] }[ag] || [0, 1.5]; if (K.sakal !== 'dolgun' && K.sakal !== 'uzun' || 1) { ctx.fillStyle = rgba(dud, .75); smooth([[mx - 30, my + u[0] * .4 + 3], [mx, my + u[1] + 3], [mx + 28, my + u[0] * .4 + 3], [mx + 14, my + 15], [mx - 14, my + 15]], true, .5); ctx.fill(); } line([[mx - 40, my + u[0]], [mx - 14, my + u[1] + 1], [mx + 14, my + u[1]], [mx + 36, my + u[0]]], 4.4, OL); if (ag === 'gulus') { line([[mx - 50, my - 26], [mx - 52, my - 8]], 3, rgba(OL, .5)); } }
  // biyik
  const bx = 48 + f, by = -160;
  if (K.biyik === 'ince') for (const [sg, L] of [[-1, 50], [1, 40]]) taper([[bx + sg * 3, by + 6], [bx + sg * L * .5, by + 7], [bx + sg * L, by + 22]], 15, K.sac, [.12, .55]);
  else if (K.biyik === 'dolgun') cel(P_smooth([[bx, by - 4], [bx + 26, by - 2], [bx + 46, by + 18], [bx + 50, by + 40], [bx + 24, by + 26], [bx, by + 20], [bx - 28, by + 26], [bx - 58, by + 42], [bx - 54, by + 16], [bx - 28, by - 4]], .45), K.sac, sacD, 12, -3, { lw: 3.4, shade: () => { for (let i = -4; i <= 4; i++) line([[bx + i * 5, by], [bx + i * 12, by + 30]], 2.6, rgba(sacA, .7), false); } });
  else if (K.biyik === 'pala') { for (const [sg, L] of [[-1, 88], [1, 68]]) cel(P_smooth([[bx, by - 8], [bx + sg * L * .4, by - 4], [bx + sg * L * .8, by + 8], [bx + sg * L * 1.06, by - 18], [bx + sg * L * 1.1, by + 10], [bx + sg * L * .76, by + 32], [bx + sg * L * .3, by + 26], [bx, by + 16]], .5), K.sac, sacD, 8, -3, { lw: 3.4, shade: () => { for (let i = 1; i < 6; i++) line([[bx + sg * i * 10, by], [bx + sg * i * 15, by + 24]], 2.4, rgba(sacA, .8), false); } }); }
  else if (K.biyik === 'uzun') { for (const [sg, L] of [[-1, 66], [1, 50]]) cel(P_smooth([[bx, by - 7], [bx + sg * L * .5, by - 2], [bx + sg * L, by + 24], [bx + sg * L * 1.12, by + 84], [bx + sg * L * 1.02, by + 128], [bx + sg * L * .86, by + 74], [bx + sg * L * .5, by + 32], [bx, by + 18]], .5), K.sac, sacD, 7, -3, { lw: 3.4, shade: () => { for (const q of [.3, .62]) line([[bx + sg * L * q, by], [bx + sg * L * (q + .3), by + 34], [bx + sg * L * (q + .4), by + 92]], 2.4, rgba(sacA, .8), false); } }); }
  else if (K.biyik === 'tuy') for (const [sg, L] of [[-1, 11], [1, 8]]) for (let i = 0; i < 4; i++) line([[bx + sg * (5 + i * L), by + 4 + i], [bx + sg * (10 + i * L * 1.1), by + 14 + i]], 2.6, rgba(K.sac, .65), false);
  // burun
  line([[40 + f, -258], [60 + f * 1.1, -214], [78 + f * 1.3, -186], [70 + f * 1.2, -170], [50 + f, -167]], 4.2, OL); line([[26 + f, -188], [18 + f, -174], [30 + f, -165]], 3.6, rgba(OL, .8)); ctx.fillStyle = rgba(OL, .55); ctx.beginPath(); ctx.ellipse(46 + f, -169, 8, 3.4, .1, 0, TAU); ctx.fill();
  // gozler + kaslar
  for (const [cx, w, sg] of [[-24 + f * .9, 31, -1], [87 + f * .7, 21, 1]]) {
    const cy = -236, gw = o.saskin ? 1.2 : 1, ka = Math.max(.06, 1 - kp) * (o.kisik ? .55 : 1), h = 14 * gw, uz = .18 * -kas * sg;
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(uz * .25); ctx.scale(gw, ka);
    const al = () => smooth([[-w, 4], [-w * .45, -h * .85], [w * .25, -h], [w, -1], [w * .4, h * .62], [-w * .5, h * .66]], true, .55);
    al(); ctx.fillStyle = '#f6eee0'; ctx.fill(); ctx.save(); al(); ctx.clip(); const ix = bak[0] * w * .42 + w * .06, iy = bak[1] * 7 - 1, ir = o.saskin ? 10 : 12.5;
    ctx.fillStyle = K.goz; ctx.beginPath(); ctx.arc(ix, iy, ir, 0, TAU); ctx.fill(); ctx.fillStyle = mixc(K.goz, '#e0a050', .45); ctx.beginPath(); ctx.arc(ix, iy + 3, ir * .62, 0, Math.PI); ctx.fill(); ctx.fillStyle = '#0e0705'; ctx.beginPath(); ctx.arc(ix, iy, ir * .48, 0, TAU); ctx.fill(); ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(ix + 4, iy - 4.5, 3.4, 0, TAU); ctx.fill();
    ctx.fillStyle = 'rgba(60,24,12,.28)'; ctx.fillRect(-w - 4, -h - 4, w * 2 + 8, 9); ctx.restore();
    ctx.strokeStyle = OL; ctx.lineCap = 'round'; ctx.lineWidth = 5.6 * LWK; ctx.beginPath(); ctx.moveTo(-w - 3, 6); ctx.quadraticCurveTo(-w * .3, -h * 1.7, w + 4, 0); ctx.stroke(); ctx.lineWidth = 2.6 * LWK; ctx.beginPath(); ctx.moveTo(-w * .7, h * .6); ctx.quadraticCurveTo(0, h * .95, w * .8, h * .3); ctx.stroke(); ctx.restore();
    line([[cx - w * .85, cy - h - 5], [cx, cy - h - 11 - (o.saskin ? 6 : 0)], [cx + w * .8, cy - h - 6]], 2.6, rgba(OL, .45)); line([[cx - w * .6, cy + h + 5], [cx + w * .3, cy + h + 9]], 2.4, rgba(OL, .3));
    const by0 = cy - 36 - (o.saskin ? 16 : 0), icS = -sg, dy = 13 * kas; taper([[cx + icS * w * 1.12, by0 + dy], [cx + icS * w * .2, by0 - 4 + dy * .1], [cx - icS * w * .7, by0 - 7 - dy * .35], [cx - icS * w * 1.3, by0 + 6 - dy * .2]], K.kas * (sg > 0 ? .86 : 1), K.sac, [.1, .5]);
  }
  if (kas > .6) { line([[24 + f, -272], [28 + f, -256]], 3.4, rgba(OL, .55)); line([[42 + f, -274], [44 + f, -262]], 3, rgba(OL, .45)); }
  if (o.kopuk) { const n = Math.round(15 * o.kopuk); for (let i = 0; i < n; i++) { const a = i / 14, x = lerp(-104, 118, a), y = -112 + Math.sin(a * Math.PI) * 58 + (hash(i) - .5) * 16; ink(P_ell(x, y, 30 + hash(i + 4) * 10, 26 + hash(i + 8) * 8), '#fffdf8', { lw: 3, col: rgba(OL, .5) }); } for (let i = 0; i < n; i++) { const a = i / 14; ctx.fillStyle = '#fffdf8'; ctx.beginPath(); ctx.ellipse(lerp(-94, 108, a), -114 + Math.sin(a * Math.PI) * 52, 27, 22, 0, 0, TAU); ctx.fill(); } }
  if (o.ter) for (const [x, y, d] of [[-72, -330, 0], [96, -300, .5]]) { const k = (t * .55 + d) % 1, yy = y + k * 60; ctx.save(); ctx.globalAlpha = Math.sin(Math.PI * k); ink(P_smooth([[x, yy - 17], [x + 9, yy + 4], [x, yy + 13], [x - 9, yy + 4]], .5), '#bfe6f5', { lw: 3 }); ctx.restore(); }
  // filmin kendi yuz ayrintilari: bas uzayi, yuzun (sakal, biyik dahil) ustunde, basligin altinda. Alanlar KISI.yuz ile ayni, olculer bu yuzun
  if (K.yuz) { const h = ac > .06 ? 8 + 30 * ac : 0, u = { gulus: [-11, 4], uzgun: [9, -3], sikik: [2, 0] }[ag] || [0, 1.5];
    ctx.save(); K.yuz({ f, fx: f, t, goz: [[-24 + f * .9, -236], [87 + f * .7, -236]], gozEn: [31, 21], kirp: kp, bak, kas, agiz: [mx, my], agizAc: h, agizCizgi: h || ag === 'sirit' ? null : [[mx - 40, my + u[0]], [mx, my + u[1]], [mx + 36, my + u[0]]], P: K, C: { sk: C.a, sh: C.g }, o }); ctx.restore(); }
  pBaslik(basi === 'kukulet' ? 'sac' : basi, K, C, t, f, o);
}
// ── baslik ──────────────────────────────────────────────────────────────────────────────────
function pBaslik(b, K, C, t, f, o) {
  if (BASLIK[b]) { BASLIK[b](K, C, t, f, o); return; }
  const sarim = (R, col, sh, bas0 = 0) => { for (const [cx, cy, rx, ry, a] of R) cel(P_ell(cx, cy, rx, ry, a), col, sh, 24, -8); };
  if (b === 'sariksi') {   // kucuk esnaf sarigi: kahverengi takke + ince beyaz sarim
    cel(P_smooth([[-118, -330], [-112, -400], [-62, -446], [10, -456], [80, -438], [118, -392], [122, -330], [0, -312]], .42), '#7a3a2a', '#53241a', 42, 0, { shade: () => { for (const x of [-60, -10, 44, 88]) line([[x, -330], [x * .7, -452]], 3, rgba(OL, .35)); } });
    sarim([[-4, -352, 132, 34, -.05], [2, -330, 130, 28, .05]], '#f1e9d8', '#c9bda3'); for (const [a, c, d] of [[[-120, -340], [0, -362], [122, -366]], [[-118, -322], [10, -344], [126, -340]], [[-60, -314], [40, -322], [118, -322]]]) line([a, c, d], 2.8, rgba(OL, .35)); cel(P_smooth([[-116, -336], [-146, -330], [-168, -262], [-152, -196], [-136, -214], [-140, -266], [-112, -306]], .4), '#f1e9d8', '#c9bda3', 10, 0);
  } else if (b === 'sarik') {
    cel(P_smooth([[-84, -400], [-66, -486], [0, -512], [66, -488], [90, -400]], .42), K.renk ? mixc(K.renk[0], '#7a2a20', .5) : '#8a3b30', '#5c241c', 36, 0, { shade: () => { for (const x of [-46, 0, 46]) line([[x, -400], [x * .55, -508]], 3, rgba(OL, .4)); } });
    sarim([[0, -412, 122, 40, -.06], [2, -378, 144, 44, .05], [0, -344, 140, 36, -.03]], '#f1e9d8', '#c7baa0'); for (const [a, c, d] of [[[-126, -392], [-10, -430], [104, -424]], [[-140, -368], [0, -398], [130, -392]], [[-134, -340], [10, -366], [140, -358]], [[-90, -318], [30, -332], [124, -328]]]) line([a, c, d], 3, rgba(OL, .35));
  } else if (b === 'sorguc') {   // padisah kavugu: iri beyaz, altin serit, sorguc
    const sal = Math.sin(t * 1.6) * 6;
    cel(P_smooth([[-112, -326], [-146, -420], [-132, -530], [-60, -606], [30, -612], [110, -556], [146, -452], [122, -326], [0, -310]], .46), '#f7f1e4', '#cdc1a9', 60, 0, { shade: () => { for (const x of [-96, -54, -8, 40, 88]) line([[x, -326], [x * 1.25, -470], [x * .5, -608]], 3, rgba(OL, .24)); ctx.fillStyle = '#d9a13c'; poly([[-160, -400], [150, -640], [190, -610], [-120, -350]]); ctx.fill(); ctx.strokeStyle = OL; ctx.lineWidth = 3; ctx.stroke(); } });
    cel(P_smooth([[-122, -352], [0, -376], [128, -354], [126, -316], [0, -334], [-120, -314]], .3), '#f1e9d8', '#c7baa0', 24, 0); 
    cel(P_smooth([[62, -430], [54 + sal * .4, -540], [80 + sal, -660], [128 + sal * 1.5, -704], [132 + sal, -640], [104 + sal * .5, -540], [84, -430]], .45), '#1b1a22', '#0b0a10', 10, 0, { shade: () => { for (let i = 0; i < 7; i++) line([[78 + i * 3, -470 - i * 26], [104 + sal + i * 3, -506 - i * 26]], 3, '#3d3b4c', false); } });
    ink(P_smooth([[72, -462], [104, -424], [72, -378], [42, -424]], .35), '#e4b14a', { lw: 4 }); ink(P_ell(73, -421, 17, 21), PAL.zumrut, { lw: 3.4, shade: () => { ctx.fillStyle = PAL.zumrutHi; ctx.beginPath(); ctx.arc(80, -430, 7, 0, TAU); ctx.fill(); } }); for (const a of [0, 1, 2, 3]) ink(P_ell(73 + Math.cos(a * 1.57) * 42, -421 + Math.sin(a * 1.57) * 54, 7, 7), '#f4f0e4', { lw: 2.6 });
  } else if (b === 'bork') {     // yeniceri borku: arkaya katlanan beyaz kece, altin uskuf
    cel(P_smooth([[-60, -560], [30, -590], [96, -560], [30, -540], [-40, -500], [-120, -380], [-176, -220], [-214, -90], [-262, -100], [-240, -260], [-180, -440]], .4), '#f3ecdc', '#c6baa1', 24, 0);
    cel(P_smooth([[-122, -330], [-114, -440], [-70, -560], [30, -592], [104, -560], [122, -440], [122, -330], [0, -312]], .3), '#f3ecdc', '#c6baa1', 50, 0, { shade: () => { for (const x of [-50, 20, 80]) line([[x, -340], [x * .8, -580]], 3, rgba(OL, .25)); } });
    cel(P_smooth([[-124, -372], [0, -390], [126, -372], [126, -318], [0, -334], [-122, -316]], .25), '#dba33e', '#a87322', 34, 0, { shade: () => { for (let i = -4; i <= 4; i++) { ctx.fillStyle = '#8f1f2b'; smooth([[i * 28, -372], [i * 28 + 8, -354], [i * 28, -336], [i * 28 - 8, -354]], true, .3); ctx.fill(); } } }); cel(P_rr(30, -470, 26, 104, 8), '#dba33e', '#a87322', 8, 0);
  } else if (b === 'takke') cel(P_smooth([[-120, -326], [-112, -402], [-58, -448], [14, -454], [86, -430], [120, -382], [120, -326], [0, -314]], .42), '#efe5cf', '#c3b595', 44, 0, { shade: () => { for (let i = 0; i < 4; i++) line([[-130, -336 - i * 28], [0, -352 - i * 30], [130, -334 - i * 28]], 3, rgba('#8a6a3a', .5)); } });
  else if (b === 'sac') { cel(P_smooth([[-122, -262], [-134, -340], [-104, -420], [-30, -452], [60, -442], [118, -394], [124, -318], [104, -340], [70, -366], [20, -352], [-40, -366], [-84, -336], [-92, -268]], .42), K.sac, mixc(K.sac, '#000', .4), 26, -6, { shade: () => { for (const x of [-70, -30, 14, 56]) line([[x, -440], [x + 14, -400], [x + 8, -366]], 3.4, mixc(K.sac, '#ffffff', .18)); } }); }
}
// kukulet: yuzu golgede birakan basliK (arka + on). Yuzu karartmak icin portre'yi isik({kara}) icinde cizmek yerine pKukuletOn kendi golgesini koyar.
let KUK = { golge: 0, col: ['#2a2c44', '#171828'] };   // golge 0…1: yuzun ustundeki karanlik
function pKukuletArka() { cel(P_smooth([[-150, 40], [-196, -120], [-190, -300], [-130, -440], [0, -500], [120, -462], [170, -330], [172, -140], [140, 40]], .45), KUK.col[1], '#0b0c16', 30, 0); }
function pKukuletOn(t, br) {
  ctx.save(); ctx.translate(0, br * 3);
  if (KUK.golge > 0) { ctx.save(); ctx.globalAlpha = clamp(KUK.golge); ctx.fillStyle = '#06060c'; smooth([[-134, 6], [-150, -180], [-128, -350], [-40, -430], [70, -420], [134, -330], [142, -160], [116, 4], [0, 40]], true, .5); ctx.fill(); ctx.restore(); }
  const k = P_smooth([[-152, 52], [-204, -120], [-198, -306], [-136, -452], [4, -518], [132, -476], [182, -330], [178, -140], [142, 48], [104, 30], [138, -150], [136, -310], [84, -400], [0, -424], [-84, -396], [-132, -300], [-136, -140], [-100, 34]], .42);
  cel(k, KUK.col[0], KUK.col[1], 26, 0, { shade: () => { line([[-168, -40], [-172, -250], [-110, -410], [0, -470], [100, -440]], 5, rgba('#05060c', .45)); line([[158, -60], [160, -260], [120, -380]], 4, rgba('#05060c', .4)); } }); ctx.restore();
}
