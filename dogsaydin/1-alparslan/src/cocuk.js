// cocuk.js : buyuk kafali cocuk figurleri. Birim: tepe y = 0, taban y = 620. cocuk(o) tabani (o.x,o.y)'ye koyar.
// o = { x, y, s (1 = 620 px boy), t, yuz:'mutlu'|'duz'|'kizgin'|'uzgun'|'saskin'|'kis'|'uyku', bak [dx,dy], kirp, fx (yuz kaymasi −1…1), egik,
//       kask:'bork'|'migfer'|null (ya da film klasöründe tanımlanan bir BASLIK adı), kolSol, kolSag:{ab, uz, esya}, yuru (faz), otur, yon, giy:'kaftan'|'zirh', pelerin,
//       renk: kaftan [açık, gölge], ten: [açık, gölge], sac: [açık, gölge], orgu: false (örgüsüz) }
function cocuk(o) {
  const t = o.t || 0, C = { sk: o.ten?.[0] || '#e2ab7c', sh: o.ten?.[1] || '#bf855a' }, yr = o.yuru, ad = yr != null ? Math.sin(yr) : 0, hop = yr != null ? -Math.abs(Math.cos(yr)) * 16 : 0, br = Math.sin(t * 2.4 + (o.faz || 0));
  ctx.save(); ctx.translate(o.x, o.y); if (o.yon === -1) ctx.scale(-1, 1); ctx.rotate(o.don || 0);
  olcek(o.s, () => {
    ctx.translate(0, -620 + hop);
    const sal = Math.sin(t * 1.9) * 3, kz = o.renk || [PAL.kizil, PAL.kizilSh];
    if (o.arka) o.arka();
    if (o.pelerin) cel(P_smooth([[-62, 306], [62, 306], [104, 470], [128 + sal * 2, 590], [0, 602], [-128 + sal * 2, 588], [-104, 470]], .4), '#8e2a24', '#6a1c18', 22, 0);
    // bacaklar
    if (!o.otur) for (const sg of [-1, 1]) { const x = sg * 34, dx = sg * ad * 22, dy = Math.max(0, sg * ad) * -18; cel(P_seg([x, 500], [x + dx * .7, 572 + dy], 48, 44, 12), '#5a4636', '#3f3025', 9, 0); cel(P_smooth([[x + dx - 28, 560 + dy], [x + dx + 28, 560 + dy], [x + dx + 32, 604 + dy], [x + dx + 24, 620 + dy], [x + dx - 28, 620 + dy], [x + dx - 32, 602 + dy]], .4), PAL.deri, PAL.deriSh, 9, 0); }
    // arka kol
    const kol = (sg, a = {}) => { const S = [sg * 58, 338], ab = a.ab ?? (.32 - sg * ad * .5), L = a.uz ?? 98, d = [sg * Math.sin(ab), Math.cos(ab)], E = [S[0] + d[0] * L, S[1] + d[1] * L]; return { S, E, d, a, sg }; };
    const kolCiz = A => { cel(P_limb(A.S, A.E, 27, 25), kz[0], kz[1], 12, 0); const p = kAt(A.S, A.E, .72); cel(P_seg(p, kAt(A.S, A.E, .98), 56, 56, 5), PAL.altin, PAL.altinSh, 7, 0, { lw: 3.4 });
      ctx.save(); ctx.translate(A.E[0] + A.d[0] * 22, A.E[1] + A.d[1] * 22); ctx.rotate(Math.atan2(A.d[1], A.d[0]) - Math.PI / 2); if (A.a.esya) A.a.esya(A.sg, t); cel(P_ell(0, 0, 22, 22), C.sk, C.sh, 7, 0); if (A.a.esyaOn) A.a.esyaOn(A.sg, t); ctx.restore(); };
    const AL = kol(-1, o.kolSol), AR = kol(1, o.kolSag);
    // govde: kaftan
    const g = P_smooth([[-46, 292], [46, 292], [72, 330], [80, 420], [100 + sal, 540], [40, 552], [0, 546], [-40, 554], [-100 + sal, 540], [-80, 420], [-72, 330]], .35);
    cel(g, kz[0], kz[1], 24, 0, { shade: () => { ctx.fillStyle = PAL.altin; ctx.fillRect(-140, 520, 280, 18); } });
    if (o.giy === 'zirh') { const z = P_smooth([[-46, 292], [46, 292], [70, 330], [74, 420], [-74, 420], [-70, 330]], .3); cel(z, '#687886', '#4a5764', 18, 0, { shade: () => lamel(z, 0, 300, 7, 1) }); }
    else cel(P_smooth([[-28, 290], [-8, 290], [26, 370], [44, 424], [22, 424], [4, 372]], .35), PAL.altin, PAL.altinSh, 4, 0, { lw: 3.4 });
    cel(P_rr(-78, 410, 156, 28, 7), PAL.deri, PAL.deriSh, 0, 5); ink(P_ell(0, 424, 15, 15), PAL.altin, { lw: 3.4 }); ink(P_ell(0, 424, 6, 6), PAL.turkuaz, { lw: 2 });
    if (!o.onKol) { kolCiz(AL); kolCiz(AR); }
    // bas
    ctx.save(); ctx.translate(0, 296 + br * 1.6); ctx.rotate(o.egik || 0); ctx.translate(0, -296); cBas(o, C, t); ctx.restore();
    if (o.onKol) { kolCiz(AL); kolCiz(AR); }
    if (o.on) o.on({ AL, AR });
  });
  ctx.restore();
}
function cBas(o, C, t) {
  const fx = (o.fx || 0) * 24, bebek = o.bebek, yz = o.yuz || 'duz', kp = o.kirp ?? kirp(t, (o.faz || 0) + 11), ruz = Math.sin(t * 1.8) * 4, [sc, scSh] = o.sac || [PAL.sac, '#120c0a'];
  // orguler (cocukta kisa iki orgu)
  if (!bebek) { cel(P_smooth([[-142, 120], [0, 40], [142, 120], [148, 220], [96, 282], [-96, 282], [-148, 220]], .5), sc, scSh, 14, 0);
    if (o.orgu !== false) for (const sg of [-1, 1]) for (let i = 3; i >= 0; i--) { const x = sg * (128 + i * 5) + ruz * i * .3, y = 236 + i * 27; if (i === 3) { cel(P_smooth([[x - 9, y - 6], [x + 9, y - 6], [x + 13, y + 28], [x, y + 22], [x - 13, y + 28]], .4), sc, scSh, 4, 0, { lw: 3 }); ink(P_rr(x - 13, y - 12, 26, 14, 4), PAL.turkuaz, { lw: 3 }); } else cel(P_ell(x, y, 19 - i, 18), sc, scSh, 6, -3, { lw: 3 }); } }
  for (const sg of [-1, 1]) cel(P_ell(sg * 142 + fx * .3, 172, 20, 26), C.sk, C.sh, sg * 5, 0);
  const bas = P_smooth([[0, 4], [92, 26], [142, 98], [144, 184], [104, 262], [0, 298], [-104, 262], [-144, 184], [-142, 98], [-92, 26]], .55);
  cel(bas, C.sk, C.sh, 30, 4, { shade: () => {
    ctx.fillStyle = 'rgba(232,96,72,.32)'; for (const sg of [-1, 1]) { ctx.beginPath(); ctx.ellipse(sg * 84 + fx, 214, 25, 15, 0, 0, TAU); ctx.fill(); }
    if (!bebek) { ctx.fillStyle = sc; smooth([[-150, 150], [-116, 104], [-70, 118], [-34, 88], [6, 112], [44, 86], [82, 116], [118, 102], [150, 150], [160, -20], [-160, -20]].map(p => [p[0] + fx * .3, p[1]]), true, .35); ctx.fill(); ctx.fillStyle = 'rgba(255,255,255,.13)'; ctx.beginPath(); ctx.ellipse(40, 48, 52, 13, .25, 0, TAU); ctx.fill(); }
  } });
  if (!bebek) line([[-138, 142], [-116, 104], [-70, 118], [-34, 88], [6, 112], [44, 86], [82, 116], [118, 102], [138, 142]].map(p => [p[0] + fx * .3, p[1]]), 3.4, OL);
  else if (o.percem !== false) { cel(P_smooth([[-6, 6], [-24, -30], [2, -44], [24, -58], [16, -30], [30, -18], [12, 8]], .5), sc, scSh, 4, 0, { lw: 3.4 }); }   // bebek perçemi
  // yuz
  const kapali = yz === 'kis' || yz === 'uyku', ey = 176;
  for (const sg of [-1, 1]) {
    const x = sg * 54 + fx;
    if (kapali) line(yz === 'kis' ? [[x - 19, ey + 6], [x, ey - 11], [x + 19, ey + 6]] : [[x - 19, ey - 4], [x, ey + 8], [x + 19, ey - 4]], 6, OL);
    else if (yz === 'saskin') { ink(P_ell(x, ey, 25, 27), '#ffffff', { lw: 4 }); ctx.fillStyle = OL; ctx.beginPath(); ctx.arc(x + (o.bak?.[0] || 0) * 10, ey + (o.bak?.[1] || 0) * 9, 9, 0, TAU); ctx.fill(); }
    else { ctx.save(); ctx.translate(x + (o.bak?.[0] || 0) * 9, ey + (o.bak?.[1] || 0) * 7); ctx.scale(1, Math.max(.08, 1 - kp)); ctx.fillStyle = '#1b110d'; ctx.beginPath(); ctx.ellipse(0, 0, 17, 22, 0, 0, TAU); ctx.fill(); ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(6, -8, 6.5, 0, TAU); ctx.arc(-5, 8, 3, 0, TAU); ctx.fill(); ctx.restore(); }
    const k = yz === 'kizgin' ? 1 : yz === 'uzgun' ? -1 : yz === 'saskin' ? -.4 : .15, u = yz === 'saskin' ? -18 : 0; taper([[x - sg * 24, 134 + 12 * k + u], [x, 128 + 3 * k + u], [x + sg * 26, 132 - 7 * k + u]], bebek ? 8 : 11, bebek ? '#5a3c2b' : sc, [.2, .3]);
  }
  line([[fx - 4, 208], [fx + 5, 208]], 3.4, rgba(OL, .5), false);
  const my = 240; if (yz === 'mutlu' || yz === 'kis') ink(P_smooth([[fx - 26, my - 8], [fx, my - 3], [fx + 26, my - 8], [fx + 15, my + 14], [fx - 15, my + 14]], .5), '#6d231b', { lw: 4, shade: () => { ctx.fillStyle = '#e07a68'; ctx.beginPath(); ctx.ellipse(fx, my + 15, 14, 8, 0, 0, TAU); ctx.fill(); } });
  else if (yz === 'saskin') ink(P_ell(fx, my + 2, 10, 13), '#6d231b', { lw: 4 });
  else if (yz === 'kizgin' || yz === 'uzgun') line([[fx - 19, my + 7], [fx, my - 4], [fx + 19, my + 7]], 5, OL); else line([[fx - 17, my - 2], [fx, my + 4], [fx + 17, my - 2]], 5, OL);
  if (o.kask === 'bork') { cel(P_smooth([[-124 + fx * .3, 66], [-104 + fx * .3, -36], [-30 + fx * .3, -88], [58 + fx * .3, -76], [112 + fx * .3, -24], [126 + fx * .3, 66]], .45), PAL.kizil, PAL.kizilSh, 28, 0); ink(P_ell(18 + fx * .3, -86, 14, 14), PAL.turkuaz, { lw: 3.6 }); ctx.save(); ctx.translate(fx * .3, 26); ctx.scale(1.78, 1.6); kurkBant(0, 0, 88, 40); ctx.restore(); }
  if (o.kask === 'migfer') { ctx.save(); ctx.translate(fx * .3, 34 + (o.kaskY || 0)); ctx.scale(2.02, 1.72); LWK /= 1.85; kKask('selcuk', { gen: 1 }, t, 0, {}); LWK *= 1.85; ctx.restore(); }
  if (o.kask && BASLIK[o.kask]) { ctx.save(); ctx.translate(fx * .3, 34 + (o.kaskY || 0)); ctx.scale(2.02, 1.72); LWK /= 1.85; kKask(o.kask, { gen: 1 }, t, 0, o); LWK *= 1.85; ctx.restore(); }
}
// kundaktaki bebek: ahsap besikte. (x,y) besigin taban orta noktasi, s 1 = 420 px genislik. yuz, bak, kirp, fx, ten, sac cocuk ile ayni; kundak: [açık, gölge], percem: false (tepedeki tutam yok, başlık takınca)
// besik: { renk: [açık, gölge], sus: fn({ t, renk }) | false }. sus beşiğin ön yüzünü çizer (x −206…206, y −84…34, yüze kırpılır); false: süssüz; yazılmazsa Selçuklu bordürü
function bebek(o) {
  const t = o.t || 0, sal = Math.sin(t * 1.3) * .035; ctx.save(); ctx.translate(o.x, o.y); ctx.rotate(sal);
  olcek(o.s, () => {
    ctx.save(); ctx.translate(0, -330); olcek(.86, () => { ctx.translate(0, 0); cBas({ ...o, bebek: true }, { sk: o.ten?.[0] || '#e8b488', sh: o.ten?.[1] || '#c68d62' }, t); }); ctx.restore();
    // kundak + yorgan
    cel(P_smooth([[-150, -92], [-96, -128], [0, -110], [96, -128], [150, -92], [140, -30], [-140, -30]], .4), o.kundak?.[0] || PAL.keten, o.kundak?.[1] || PAL.ketenSh, 22, 0); line([[-120, -96], [0, -78], [120, -96]], 3, rgba(OL, .4));
    // besik
    const bs = o.besik || {}, [ba, bg] = bs.renk || [PAL.ahsap, PAL.ahsapSh], bAcik = bs.renk ? mixc(ba, '#ffe2b8', .22) : PAL.ahsapHi, bKoyu = bs.renk ? mixc(bg, '#140a06', .35) : '#4a2c17';
    const b = P_smooth([[-206, -84], [206, -84], [176, 0], [120, 34], [-120, 34], [-176, 0]], .25); cel(b, ba, bg, 26, 0, { shade: () => { if (bs.sus === false) return; ctx.save(); if (bs.sus) bs.sus({ t, renk: [ba, bg] }); else bordur(-230, 230, -58, 46, { col: bg, mot: PAL.altin, ic: PAL.turkuaz }); ctx.restore(); } });
    cel(P_rr(-218, -100, 436, 24, 10), bAcik, ba, 0, 6);
    cel(P_smooth([[-190, 44], [-120, 20], [120, 20], [190, 44], [120, 52], [-120, 52]], .4), bg, bKoyu, 0, 6);
    if (o.on) o.on();
  });
  ctx.restore();
}
