// sayfalar.js : karakter ve dekor deneme sayfalari (node render.mjs --sayfa=kisiler --check=0)
const SAYFA = {
  kisiler(t) { ctx.fillStyle = '#d9c39a'; ctx.fillRect(0, 0, W, H);
    ['alp', 'cagri', 'tugrul', 'nizam', 'romen', 'yusuf', 'asker', 'celimsiz', 'bizans'].forEach((k, i) => { const x = 150 + i * 202; golge(x, 960, 100); kisi({ kim: k, x, y: 960, s: .74, t, faz: i }); txt(k, x, 1020, { font: '800 30px Round', fill: OL }); }); },
  yay(t) { ctx.fillStyle = '#cfe0e6'; ctx.fillRect(0, 0, W, H); [0, .5, 1].forEach((k, i) => kisi({ kim: 'alp', x: 300 + i * 620, y: 1100, s: .9, t, ...yayPoz(k, i === 2 ? .2 : 0), kas: 1, bak: [.9, 0], fx: .7 })); },
  alp(t) { ctx.fillStyle = '#d9c39a'; ctx.fillRect(0, 0, W, H);
    kisi({ kim: 'alp', x: 330, y: 1960, s: 1.75, t, kas: .8 }); kisi({ kim: 'alp', x: 960, y: 1960, s: 1.75, t, giy: 'beyaz', kask: false, kas: .2, bak: [.6, 0], fx: .5 }); kisi({ kim: 'romen', x: 1590, y: 1960, s: 1.75, t, kas: -.7, agiz: 'uzgun', bak: [-.6, .2], fx: -.5 }); },
  poz(t) { ctx.fillStyle = '#cfe0e6'; ctx.fillRect(0, 0, W, H);
    kisi({ kim: 'alp', x: 330, y: 980, s: .86, t, ...yayPoz(1), kas: 1, bak: [.9, 0], fx: .6 });
    kisi({ kim: 'yusuf', x: 920, y: 980, s: .86, t, kas: 1, agiz: 'acik', bagli: true, kolSol: { ab: -.1, bend: 0 }, kolSag: { ab: -.1, bend: 0 } });
    kisi({ kim: 'nizam', x: 1280, y: 980, s: .86, t, kolSag: { ab: 1.3, bend: .1, el: 'isaret' }, agiz: 'sirit', bak: [.8, 0], fx: .7 });
    kisi({ kim: 'asker', x: 1620, y: 980, s: .86, t, kolSag: { ab: .5, bend: 1.9, esya: kilicEl() }, kolSol: { ab: .7, bend: .8, el: 'avuc' }, agiz: 'gulus', yuru: 1 }); },
  cocuk(t) { ctx.fillStyle = '#d9c39a'; ctx.fillRect(0, 0, W, H);
    bebek({ x: 260, y: 900, s: .95, t, yuz: 'mutlu' }); cocuk({ x: 700, y: 960, s: 1.1, t, yuz: 'mutlu', kask: 'bork' }); cocuk({ x: 1080, y: 960, s: 1.1, t, yuz: 'kizgin', giy: 'zirh', pelerin: true, kolSag: { ab: 1.4 } }); cocuk({ x: 1500, y: 960, s: 1.1, t, yuz: 'saskin', giy: 'zirh', kask: 'migfer', yuru: 1, bak: [.5, .3] }); },
  bozkir(t) { cam({ x: 960, y: 540, s: 1.03 }, () => { bozkir({ x: 960, y: 540, s: 1.03 }, t, 'gunduz', { cadir: 4 }); yurt(420, 860, .75, t, 1); }); finish(t); },
  aksam(t) { cam({ x: 960, y: 540, s: 1.03 }, () => { bozkir({ x: 960, y: 540, s: 1.03 }, t, 'aksam', {}); ordu(-50, 2000, 800, 120, t, { sancak: PAL.kizil }); at({ x: 960, y: 960, s: .62, t, faz: null, binici: () => kisi({ kim: 'alp', x: 0, y: 0, s: .8, t, otur: 'at', kolSag: kolHedef(1, 170, 420), kolSol: { ab: .3, bend: .2 } }) }); }); finish(t); },
  gece(t) { cam({ x: 960, y: 540, s: 1.03 }, () => { bozkir({ x: 960, y: 540, s: 1.03 }, t, 'gece', { cadir: 5 }); }); finish(t); },
  firtina(t) { cam({ x: 960, y: 540, s: 1.03 }, () => { bozkir({ x: 960, y: 540, s: 1.03 }, t, 'firtina', {}); at({ x: 960, y: 960, s: .7, t, faz: t * 8, renk: ['#e8e2d6', '#bfb6a6'] }); }); finish(t); },
  otur(t) { const c = { x: 960, y: 540, s: 1.03 }; cam(c, () => { cadirIci(c, t, {}); taht(400, 880, .82); kisi({ kim: 'alp', x: 400, y: 880, s: .82, t, otur: 'taht', kolSol: kolHedef(-1, -170, 440), kolSag: kolHedef(1, 170, 440) }); kisi({ kim: 'romen', x: 1130, y: 930, s: .8, t, otur: 'bagdas', agiz: 'gulus', fx: -.4, bak: [-.7, 0] }); kisi({ kim: 'nizam', x: 1640, y: 930, s: .8, t, otur: 'bagdas' }); sofra(1390, 990, .75, t); }); finish(t); },
  cadir(t) { const c = { x: 960, y: 540, s: 1.03 }; cam(c, () => { cadirIci(c, t, {}); taht(560, 860, .75); mangal(1130, 930, 1, t); kisi({ kim: 'alp', x: 860, y: 960, s: .7, t }); }); finish(t); },
  cadirg(t) { const c = { x: 960, y: 540, s: 1.03 }; cam(c, () => { cadirIci(c, t, { isik: 'gece', saat: 'gece' }); mangal(400, 930, 1, t); sadak(1000, 520, .8, t, [{ ad: 'OKUN HİÇ ŞAŞMAZ', k: 1, cizik: 0 }, { ad: 'ÇELİMSİZ ASKER', k: 1, cizik: 1, alt: 'yakaladı', altK: 1 }]); }); finish(t); },
  etiket(t) { ctx.fillStyle = '#7c9bb0'; ctx.fillRect(0, 0, W, H); etiket('ÇAĞRI BEY', 'baban', 300, 200, 1); yazi('TAM 15.000', 900, 200, 1, { alt: '(on beş bin)' }); balon(['Belki imparatoru', 'bu yakalar!'], 1500, 220, 1400, 460, 1); patla(300, 600, 150, .3); toz(800, 700, 160, .4); hizCizgi(1300, 600, 260, 120); bordur(0, W, 900, 80); sancak(1500, 560, 260, t); okCiz(300, 820, 300, 0); },
};
