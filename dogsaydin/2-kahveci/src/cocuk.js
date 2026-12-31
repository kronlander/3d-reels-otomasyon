// cocuk.js : buyuk kafali cocuk figurleri. Birim: tepe y = 0, taban y = 620. cocuk(o) tabani (o.x,o.y)'ye koyar.
// o = { x, y, s (1 = 620 px boy), t, yuz:'mutlu'|'duz'|'kizgin'|'uzgun'|'saskin'|'kis'|'uyku', bak [dx,dy], kirp, fx (yuz kaymasi −1…1), egik,
//       kask:'takke'|'kavuk'(+kaskY,kaskA)|null, kolSol, kolSag:{ab, uz, esya}, yuru (faz), otur, yon, giy:'cirak' (varsayilan, onluklu) | 'padisah', renk, is (yuzde kurum) }. bebek({… altin: saray besigi, kask:'kavuk', besik: { renk, sus }, on: fn })
function cocuk(o) {
  const t = o.t || 0, C = { sk: '#e2ab7c', sh: '#bf855a' }, yr = o.yuru, ad = yr != null ? Math.sin(yr) : 0, hop = yr != null ? -Math.abs(Math.cos(yr)) * 16 : 0, br = Math.sin(t * 2.4 + (o.faz || 0));
  ctx.save(); ctx.translate(o.x, o.y); if (o.yon === -1) ctx.scale(-1, 1); ctx.rotate(o.don || 0);
  olcek(o.s, () => {
    ctx.translate(0, -620 + hop);
    const sal = Math.sin(t * 1.9) * 3, kz = o.renk || (o.giy === 'padisah' ? ['#9d2230', '#6a131f'] : ['#23807c', '#155552']);
    if (o.arka) o.arka();
    if (o.pelerin) cel(P_smooth([[-62, 306], [62, 306], [104, 470], [128 + sal * 2, 590], [0, 602], [-128 + sal * 2, 588], [-104, 470]], .4), '#8e2a24', '#6a1c18', 22, 0);
    // bacaklar
    if (!o.otur) for (const sg of [-1, 1]) { const x = sg * 34, dx = sg * ad * 22, dy = Math.max(0, sg * ad) * -18; cel(P_seg([x, 500], [x + dx * .7, 572 + dy], 48, 44, 12), '#5a4636', '#3f3025', 9, 0); cel(P_smooth([[x + dx - 28, 560 + dy], [x + dx + 28, 560 + dy], [x + dx + 32, 604 + dy], [x + dx + 24, 620 + dy], [x + dx - 28, 620 + dy], [x + dx - 32, 602 + dy]], .4), PAL.deri, PAL.deriSh, 9, 0); }
    // arka kol
    const kol = (sg, a = {}) => { const S = [sg * 58, 338], ab = a.ab ?? (.32 - sg * ad * .5), L = a.uz ?? 98, d = [sg * Math.sin(ab), Math.cos(ab)], E = [S[0] + d[0] * L, S[1] + d[1] * L]; return { S, E, d, a, sg }; };
    const kolCiz = A => { cel(P_limb(A.S, A.E, 27, 25), kz[0], kz[1], 12, 0); const p = kAt(A.S, A.E, .72); cel(P_seg(p, kAt(A.S, A.E, .98), 56, 56, 5), o.giy === 'padisah' ? PAL.altin : '#efe4cb', o.giy === 'padisah' ? PAL.altinSh : '#c7b795', 7, 0, { lw: 3.4 });
      ctx.save(); ctx.translate(A.E[0] + A.d[0] * 22, A.E[1] + A.d[1] * 22); ctx.rotate(Math.atan2(A.d[1], A.d[0]) - Math.PI / 2); if (A.a.esya) A.a.esya(A.sg, t); cel(P_ell(0, 0, 22, 22), C.sk, C.sh, 7, 0); if (A.a.esyaOn) A.a.esyaOn(A.sg, t); ctx.restore(); };
    const AL = kol(-1, o.kolSol), AR = kol(1, o.kolSag);
    // govde: kaftan
    const g = P_smooth([[-46, 292], [46, 292], [72, 330], [80, 420], [100 + sal, 540], [40, 552], [0, 546], [-40, 554], [-100 + sal, 540], [-80, 420], [-72, 330]], .35);
    cel(g, kz[0], kz[1], 24, 0, { shade: () => { ctx.fillStyle = PAL.altin; ctx.fillRect(-140, 520, 280, 18); } });
    if (o.giy === 'padisah') { for (const sg of [-1, 1]) cel(P_smooth([[sg * 14, 288], [sg * 50, 294], [sg * 82, 330], [sg * 74, 400], [sg * 58, 470], [sg * 66, 548], [sg * 26, 550], [sg * 20, 420]], .4), '#6d4327', '#452716', 8, 0, { lw: 3.6 }); for (let i = 0; i < 4; i++) ink(P_ell(0, 330 + i * 46, 7, 7), PAL.altinHi, { lw: 2.6 }); }
    else { cel(P_smooth([[-26, 290], [26, 290], [34, 420], [40, 548], [-40, 548], [-34, 420]], .3), '#efe4cb', '#c7b795', 12, 0, { lw: 3.6 }); if (o.onluk !== false) cel(P_smooth([[-62, 424], [0, 418], [62, 424], [72, 546], [0, 556], [-72, 546]], .3), '#8a5a35', '#623c20', 14, 0, { lw: 3.6 }); }
    if (o.giy === 'padisah') { cel(P_rr(-78, 410, 156, 24, 7), PAL.altin, PAL.altinSh, 0, 5); ink(P_ell(0, 422, 13, 13), PAL.zumrut, { lw: 3.4 }); } else cel(P_rr(-78, 404, 156, 26, 7), '#b5402f', '#7f2619', 0, 5);
    if (!o.onKol) { kolCiz(AL); kolCiz(AR); }
    // bas
    ctx.save(); ctx.translate(0, 296 + br * 1.6); ctx.rotate(o.egik || 0); ctx.translate(0, -296); cBas(o, C, t); ctx.restore();
    if (o.onKol) { kolCiz(AL); kolCiz(AR); }
    if (o.on) o.on({ AL, AR });
  });
  ctx.restore();
}
function cBas(o, C, t) {
  const fx = (o.fx || 0) * 24, bebek = o.bebek, yz = o.yuz || 'duz', kp = o.kirp ?? kirp(t, (o.faz || 0) + 11), ruz = Math.sin(t * 1.8) * 4;
  // orguler (cocukta kisa iki orgu)
  if (!bebek) { cel(P_smooth([[-142, 120], [0, 40], [142, 120], [146, 190], [110, 236], [-110, 236], [-146, 190]], .5), PAL.sac, '#120c0a', 14, 0);
}
  for (const sg of [-1, 1]) cel(P_ell(sg * 142 + fx * .3, 172, 20, 26), C.sk, C.sh, sg * 5, 0);
  const bas = P_smooth([[0, 4], [92, 26], [142, 98], [144, 184], [104, 262], [0, 298], [-104, 262], [-144, 184], [-142, 98], [-92, 26]], .55);
  cel(bas, C.sk, C.sh, 30, 4, { shade: () => {
    ctx.fillStyle = 'rgba(232,96,72,.32)'; for (const sg of [-1, 1]) { ctx.beginPath(); ctx.ellipse(sg * 84 + fx, 214, 25, 15, 0, 0, TAU); ctx.fill(); }
    if (!bebek) { ctx.fillStyle = PAL.sac; smooth([[-150, 150], [-116, 104], [-70, 118], [-34, 88], [6, 112], [44, 86], [82, 116], [118, 102], [150, 150], [160, -20], [-160, -20]].map(p => [p[0] + fx * .3, p[1]]), true, .35); ctx.fill(); ctx.fillStyle = 'rgba(255,255,255,.13)'; ctx.beginPath(); ctx.ellipse(40, 48, 52, 13, .25, 0, TAU); ctx.fill(); }
  } });
  if (!bebek) line([[-138, 142], [-116, 104], [-70, 118], [-34, 88], [6, 112], [44, 86], [82, 116], [118, 102], [138, 142]].map(p => [p[0] + fx * .3, p[1]]), 3.4, OL);
  else { cel(P_smooth([[-6, 6], [-24, -30], [2, -44], [24, -58], [16, -30], [30, -18], [12, 8]], .5), PAL.sac, '#120c0a', 4, 0, { lw: 3.4 }); }   // bebek perçemi
  // yuz
  const kapali = yz === 'kis' || yz === 'uyku', ey = 176;
  for (const sg of [-1, 1]) {
    const x = sg * 54 + fx;
    if (kapali) line(yz === 'kis' ? [[x - 19, ey + 6], [x, ey - 11], [x + 19, ey + 6]] : [[x - 19, ey - 4], [x, ey + 8], [x + 19, ey - 4]], 6, OL);
    else if (yz === 'saskin') { ink(P_ell(x, ey, 25, 27), '#ffffff', { lw: 4 }); ctx.fillStyle = OL; ctx.beginPath(); ctx.arc(x + (o.bak?.[0] || 0) * 10, ey + (o.bak?.[1] || 0) * 9, 9, 0, TAU); ctx.fill(); }
    else { ctx.save(); ctx.translate(x + (o.bak?.[0] || 0) * 9, ey + (o.bak?.[1] || 0) * 7); ctx.scale(1, Math.max(.08, 1 - kp)); ctx.fillStyle = '#1b110d'; ctx.beginPath(); ctx.ellipse(0, 0, 17, 22, 0, 0, TAU); ctx.fill(); ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(6, -8, 6.5, 0, TAU); ctx.arc(-5, 8, 3, 0, TAU); ctx.fill(); ctx.restore(); }
    const k = yz === 'kizgin' ? 1 : yz === 'uzgun' ? -1 : yz === 'saskin' ? -.4 : yz === 'mutlu' || yz === 'kis' ? -.45 : -.15, u = yz === 'saskin' ? -18 : 0; taper([[x - sg * 24, 134 + 12 * k + u], [x, 128 + 3 * k + u], [x + sg * 26, 132 - 7 * k + u]], bebek ? 8 : 11, bebek ? '#5a3c2b' : PAL.sac, [.2, .3]);
  }
  line([[fx - 4, 208], [fx + 5, 208]], 3.4, rgba(OL, .5), false);
  const my = 240; if (yz === 'mutlu' || yz === 'kis') ink(P_smooth([[fx - 26, my - 8], [fx, my - 3], [fx + 26, my - 8], [fx + 15, my + 14], [fx - 15, my + 14]], .5), '#6d231b', { lw: 4, shade: () => { ctx.fillStyle = '#e07a68'; ctx.beginPath(); ctx.ellipse(fx, my + 15, 14, 8, 0, 0, TAU); ctx.fill(); } });
  else if (yz === 'saskin') ink(P_ell(fx, my + 2, 10, 13), '#6d231b', { lw: 4 });
  else if (yz === 'kizgin' || yz === 'uzgun') line([[fx - 19, my + 7], [fx, my - 4], [fx + 19, my + 7]], 5, OL); else line([[fx - 17, my - 2], [fx, my + 4], [fx + 17, my - 2]], 5, OL);
  const kf = fx * .3;
  if (o.kask === 'takke') cel(P_smooth([[-132 + kf, 84], [-126 + kf, 20], [-74 + kf, -34], [0 + kf, -48], [74 + kf, -34], [126 + kf, 20], [132 + kf, 84], [0 + kf, 60]], .45), '#7a3a2a', '#53241a', 34, 0, { shade: () => { ctx.fillStyle = '#e0a93f'; for (let i = -5; i <= 5; i++) { ctx.beginPath(); ctx.arc(i * 25 + kf, 44 - Math.cos(i * .28) * 14 + 8, 6, 0, TAU); ctx.fill(); } for (const x of [-60, 0, 60]) line([[x + kf, 60], [x * .6 + kf, -44]], 3, rgba(OL, .35)); } });
  if (o.kask === 'kavuk') { ctx.save(); ctx.translate(kf, o.kaskY || 0); ctx.rotate(o.kaskA || 0);   // padisah kavugu, cocuga fazla buyuk
    cel(P_smooth([[-150, 74], [-190, -30], [-170, -150], [-84, -226], [30, -232], [140, -176], [184, -40], [150, 74], [0, 92]], .46), '#f7f1e4', '#cdc1a9', 66, 0, { shade: () => { for (const x of [-120, -66, -8, 52, 112]) line([[x, 78], [x * 1.2, -60], [x * .5, -226]], 3, rgba(OL, .22)); ctx.fillStyle = '#d9a13c'; poly([[-206, 6], [170, -250], [206, -214], [-168, 56]]); ctx.fill(); } });
    cel(P_smooth([[-156, 52], [0, 30], [158, 52], [156, 96], [0, 78], [-154, 98]], .3), '#f1e9d8', '#c7baa0', 24, 0);
    const sl = Math.sin(t * 2) * 7; cel(P_smooth([[62, -40], [54 + sl * .4, -140], [82 + sl, -250], [132 + sl * 1.4, -290], [132 + sl, -224], [102 + sl * .5, -130], [84, -40]], .45), '#1b1a22', '#0b0a10', 9, 0); ink(P_smooth([[72, -66], [102, -28], [72, 14], [42, -28]], .35), '#e4b14a', { lw: 4 }); ink(P_ell(72, -26, 15, 19), PAL.zumrut, { lw: 3.4 }); ctx.restore(); }
  if (o.is) { ctx.fillStyle = 'rgba(28,20,18,.6)'; for (const [x, y, a, b] of [[-86, 206, 22, 10], [70, 224, 16, 8], [24, 128, 20, 8]]) { ctx.beginPath(); ctx.ellipse(x + fx, y, a, b, .3, 0, TAU); ctx.fill(); } }
}
// kundaktaki bebek: ahsap besikte. (x,y) besigin taban orta noktasi, s 1 = 420 px genislik
// besik: { renk: [acik, golge], sus: fn({ t, renk }) | false }. sus besigin on yuzunu cizer (x −206…206, y −84…34, yuze kirpilir); false: sussuz; yazilmazsa baklava sirasi
// on: fn, besigin onune cizim. Birim besigin kendi olcusu, (0,0) taban orta: goz y −179 (x ±46), agiz y −130, tepe −330, besigin ust kenari −100. Bebegin eli yok, gerekirse on icinde cizin
function bebek(o) {
  const t = o.t || 0, sal = Math.sin(t * 1.3) * .035; ctx.save(); ctx.translate(o.x, o.y); ctx.rotate(sal);
  olcek(o.s, () => {
    ctx.save(); ctx.translate(0, -330); olcek(.86, () => { ctx.translate(0, 0); cBas({ ...o, bebek: !o.kask }, { sk: '#e8b488', sh: '#c68d62' }, t); }); ctx.restore();
    // kundak + yorgan
    cel(P_smooth([[-150, -92], [-96, -128], [0, -110], [96, -128], [150, -92], [140, -30], [-140, -30]], .4), o.altin ? '#9d2230' : '#23807c', o.altin ? '#6a131f' : '#155552', 22, 0); line([[-120, -96], [0, -78], [120, -96]], 3, rgba(OL, .4));
    // besik
    const bs = o.besik || {}, [ba, bg] = bs.renk || (o.altin ? ['#e0a93f', '#a87322'] : [PAL.ahsap, PAL.ahsapSh]), bAcik = bs.renk ? mixc(ba, '#ffe2b8', .22) : o.altin ? '#f4cf6d' : PAL.ahsapHi, bOrta = bs.renk ? ba : o.altin ? '#c08a2c' : PAL.ahsap, bKoyu = bs.renk ? mixc(bg, '#140a06', .35) : o.altin ? '#7a5014' : '#4a2c17';
    const b = P_smooth([[-206, -84], [206, -84], [176, 0], [120, 34], [-120, 34], [-176, 0]], .25); cel(b, ba, bg, 26, 0, { shade: () => { if (bs.sus === false) return; if (bs.sus) { ctx.save(); bs.sus({ t, renk: [ba, bg] }); ctx.restore(); return; } for (let i = -4; i <= 4; i++) { ctx.fillStyle = o.altin ? '#9d2230' : bs.renk ? bAcik : '#c98a4a'; smooth([[i * 46, -58], [i * 46 + 13, -34], [i * 46, -8], [i * 46 - 13, -34]], true, .4); ctx.fill(); ctx.fillStyle = o.altin ? PAL.zumrut : bs.renk ? bKoyu : '#7a3a2a'; ctx.beginPath(); ctx.arc(i * 46, -34, 5, 0, TAU); ctx.fill(); } } });
    cel(P_rr(-218, -100, 436, 24, 10), bAcik, bOrta, 0, 6);
    cel(P_smooth([[-190, 44], [-120, 20], [120, 20], [190, 44], [120, 52], [-120, 52]], .4), bg, bKoyu, 0, 6);
    if (o.on) o.on();
  });
  ctx.restore();
}
