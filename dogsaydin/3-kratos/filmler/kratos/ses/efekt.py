"""Filmin efektleri: hepsi numpy sentezi, tonlu ve kısa (hışırtı, rüzgâr/ateş yatağı, savurma sesi, çan yok).
python filmler/kratos/ses/efekt.py -> ses/efekt.wav + ses/efekt_listesi.txt (hangi saniyede ne var)
Her satır çekimin kodundaki olay karesine bağlı: E('k4', kare, 'mermer', seviye, pan). Görüntüde karşılığı olmayan vuruş yok."""
from ses_kit import *
rng = np.random.default_rng(1129)


def ton(f0, f1, d, tau, a=.002): t = sn(d); return np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / d)) / SR) * np.minimum(1, t / a) * np.exp(-t / tau)
def tik(d, tau, f, a=.0006): t = sn(d); return lp(rng.standard_normal(len(t)), f) * np.minimum(1, t / a) * np.exp(-t / tau)
def ust(*p):
    y = np.zeros(max(int(o * SR) + len(x) for x, g, o in p))
    for x, g, o in p: i = int(o * SR); y[i:i + len(x)] += x * g
    return y
rs = lambda a, b: float(rng.uniform(a, b))
D = {}
# --- küçük parçalar
D['tok'] = lambda f=420: ust((ton(f, f * .92, .12, .022), .9, 0), (tik(.03, .005, 2400), .5, 0))
D['adim'] = lambda: ust((ton(105, 62, .16, .03), .9, 0), (tik(.05, .010, 700), .7, 0))
D['kalp'] = lambda: ust((ton(64, 44, .22, .05), 1, 0), (ton(56, 40, .2, .045), .7, .19), (ton(165, 110, .12, .03), .45, 0), (ton(150, 100, .11, .028), .32, .19))
D['derin'] = lambda: ust((ton(70, 34, 1.4, .42), 1, 0), (ton(215, 104, .40, .085, .003), .55, 0), (tik(.10, .03, 420), .6, 0))          # ikinci satır: telefon hoparlörü de duysun
D['carp'] = lambda: ust((ton(168, 40, .60, .13), 1, 0), (ton(72, 34, .95, .30), .75, 0), (tik(.06, .012, 1100), .8, 0), (ton(330, 190, .08, .018), .35, 0))
def metal(fs=(523, 871, 1327, 1913), tau=.09, d=.5): return ust(*[(ton(f, f * .998, d, tau * (1 - .16 * i)), .5 / (1 + i * .8), 0) for i, f in enumerate(fs)], (tik(.03, .004, 3000), .6, 0))
D['zincir'] = lambda n=6, ara=.045: ust(*[(metal((900 + rs(0, 160), 1480, 2130), .035, .16), .8 - .5 * i / n, i * ara + rs(0, .012)) for i in range(int(n))])
def kabar(d=.30): t = sn(d); p = 2 * np.pi * np.cumsum(70 + 170 * (t / d) ** 2) / SR; return (np.sin(p) + .4 * np.sin(2 * p)) * (t / d) ** 2 * np.clip((d - t) / .012, 0, 1)
D['kabar'] = kabar
D['citir'] = lambda d=1.5, n=9: ust(*[(ust((tik(.03, .003 + rs(0, .003), 2400), 1, 0), (ton(500 + rs(0, 700), 260, .03, .006), .5, 0)), rs(.25, .85), d * (i + rs(0, 1)) / n) for i in range(int(n))])
def harla(d=1.2): t = sn(d); return lp(rng.standard_normal(len(t)), 220, 3) * 3 * np.sin(np.pi * t / d) ** 1.4 * (.8 + .2 * np.sin(2 * np.pi * 9 * t))
D['harla'] = harla
def gicir(d=.5, f=170): t = sn(d); q = f * (1 + .35 * np.sin(np.pi * t / d) + .05 * np.sin(2 * np.pi * 7 * t)); p = 2 * np.pi * np.cumsum(q) / SR; return lp(sum(np.sin(p * h) / h for h in range(1, 6)), 1500) * (.4 + .6 * (np.sin(2 * np.pi * np.cumsum(20 + 16 * t / d) / SR) > 0)) * np.sin(np.pi * t / d) ** .8 * .4
D['gicir'] = gicir
# --- bu filme özgü
def isim():                                                  # KRATOS yazısı: iki vuruşlu gövde + kısa, koyu re akoru
    t = sn(1.2); ak = lp(sum(np.sin(2 * np.pi * f * h * t + h) / h ** 1.1 for f in (73.4, 110., 146.8) for h in range(1, 7)), 1000) * np.minimum(1, t / .004) * np.exp(-t / .28)
    return ust((D['carp'](), 1.25, 0), (ak / np.abs(ak).max(), .5, 0), (ton(120, 58, .25, .05), .4, .12))
D['isim'] = isim
D['firca'] = lambda: ust(*[(ton(210 + 26 * i, 150 + 20 * i, .05, .014, .004), .5 + .05 * i, i * .034) for i in range(8)])                       # fırça darbesi: tonlu, kesik
D['kemik'] = lambda f=1.: ust((ton(260 * f, 120 * f, .10, .018), .9, 0), (tik(.025, .004, 1900), .8, 0), (ton(760 * f, 520 * f, .03, .006), .35, .004))
def mermer(boy=1., n=15):                                    # taş dev: çatlama, gövde, düşen parçalar
    return ust((ton(900, 310, .07, .012), .55, 0), (tik(.05, .009, 2600), 1.0, 0), (ton(120 / boy, 38 / boy ** .5, .9 * boy, .20 * boy), 1.2, .015), (tik(.12, .035, 420), .9, .02),
               *[(ust((ton(rs(150, 420), rs(70, 130), .14, .026), 1, 0), (tik(.03, .006, 1500), .7, 0)), rs(.2, .55) * (1 - .55 * i / n), .10 + .95 * boy * ((i + rs(0, .7)) / n) ** 1.15) for i in range(int(n))])
D['mermer'] = mermer
def simsek(uz=1.):                                           # yıldırım: kısa çatlak + 110 Hz altı gümbürtü
    t = sn(1.5 * uz); g = lp(rng.standard_normal(len(t)), 105, 3); g /= np.abs(g).max()
    return ust((tik(.05, .007, 3200), 1.0, 0), (tik(.04, .006, 2400), .7, .035), (ton(520, 62, .22, .05), .8, 0), (g * np.exp(-t / (.38 * uz)) * np.clip(t / .03, 0, 1), 1.1, .02))
D['simsek'] = simsek
D['ark'] = lambda n=7: ust(*[(ust((ton(rs(700, 1300), rs(300, 500), .035, .008), .7, 0), (tik(.02, .003, 2600), .8, 0)), rs(.4, 1), i * .04 + rs(0, .02)) for i in range(int(n))])   # küçük elektrik çatırtısı
def gok():                                                   # gök yırtılır: gövde + kabaran alçak kükreme
    t = sn(1.5); p = 2 * np.pi * np.cumsum(58 + 26 * np.exp(-t / .3) + 3 * np.sin(2 * np.pi * 6 * t)) / SR; k = lp(sum(np.sin(p * h + h) / h ** .7 for h in range(1, 9)), 480) * (.7 + .3 * np.sin(2 * np.pi * 19 * t)) * np.clip(t / .05, 0, 1) * np.exp(-t / .45)
    return ust((D['carp'](), 1.2, 0), (simsek(.8), .7, 0), (k / np.abs(k).max(), .8, .03))
D['gok'] = gok
D['tutus'] = lambda: ust((ton(85, 260, .34, .30, .06), .55, 0), (harla(1.1), .8, .05), (tik(.05, .012, 1200), .7, 0), (D['citir'](.9, 10), .45, .12))         # kılıç tutuşur
D['kilic'] = lambda: ust((metal((410, 705, 1130, 1690), .085, .4), .8, 0), (ton(230, 90, .2, .04), .8, 0), (tik(.03, .005, 2600), .7, 0))
D['sapla'] = lambda: ust((D['carp'](), 1.35, 0), (metal((330, 590, 940), .07, .3), .5, 0), (simsek(.9), .55, .03), (harla(1.2), .7, .08), (D['derin'](), .7, .02))
D['igne'] = lambda f=1.: ust((ton(980 * f, 700 * f, .03, .006), .5, 0), (tik(.015, .0025, 2600), .7, 0), (ton(240 * f, 170 * f, .05, .010), .5, 0))
D['karadim'] = lambda: ust((ton(88, 54, .15, .028), .6, 0), (ton(250, 150, .09, .020), .55, .004), *[(tik(.016, .0035, 2300), rs(.6, 1.1), .006 + .014 * i + rs(0, .006)) for i in range(5)])           # kara basan bot: kısa taneler
D['kul'] = lambda: ust(*[(ton(rs(230, 420), rs(120, 190), .06, .014, .003), rs(.2, .6), .5 * (i + rs(0, .8)) / 9) for i in range(9)], (ton(92, 58, .25, .06), .7, .02))   # kül avuca düşer: yumuşak, alçak
D['homur'] = lambda: (lambda t: bp(sum(np.sin(2 * np.pi * np.cumsum(300 - 110 * t / .26) / SR * h) / h ** .7 for h in range(1, 8)), 300, 1300) * np.sin(np.pi * t / .26) ** .7 * .6)(sn(.26))   # bebek homurdanır
D['mirik'] = lambda: ust(*[(ton(a, b, .13, .06, .02), .4, o) for a, b, o in ((430, 560, 0), (540, 430, .17))])
D['sayac'] = lambda d=1., n=24: ust(*[(ton(980 - 560 * i / n, 960 - 560 * i / n, .04, .010), .35 + .3 * i / n, d * (i / n) ** .8) for i in range(int(n))])     # yaş geriye sayar
D['mandal'] = lambda f=1.: ust((metal((620 * f, 1040 * f, 1580 * f), .04, .2), .5, 0), (ton(190, 90, .14, .03), .9, 0), (tik(.03, .005, 1800), .7, 0))            # simge damgası
D['cizgi'] = lambda: ust((ton(330, 170, .16, .05, .006), .7, 0), (ton(190, 90, .10, .022), .7, .10))                                                           # üstü çizilir
D['at'] = lambda n=4: ust(*[(ust((ton(rs(640, 760), 560, .05, .011), .8, 0), (ton(300, 240, .05, .012), .5, 0)), .8 - .15 * i, i * (.10 + .025 * i)) for i in range(int(n))])   # tahta at yuvarlanır

L = []
def E(shot, kare, ad, g=1., pan=0., iv=0, **k): L.append((K(shot, kare), shot, ad, g, pan, iv, k))     # iv=1: görüntüde keskin karşılığı var
W = lambda shot, li, w, e='start': at(shot, li, w, e)
# k1: isim kartı (fırça 1. karede başlar, KRATOS 3–10. karelerde oturur). "doğsaydın"ın üstüne bir şey konmaz.
E('k1', 1, 'firca', .45, -.4); E('k1', 4, 'isim', 1.15, -.15, 1); E('k1', at('k1', 0, 'doğsaydın', 'end') + 1, 'citir', .30, .55, d=.9, n=7)
# k2: dövme kendini çizer
a, z = W('k2', 1, 'izlerini'), W('k2', 1, 'kazırdın', 'end') - 2
for i, f in enumerate(range(a, z, 5)): E('k2', f, 'igne', .30 + .02 * i, .1, f=.8 + .05 * (i % 3))
E('k2', W('k2', 1, 'kazırdın'), 'carp', .60)
# k3
E('k3', 3, 'citir', .35, -.5, d=3., n=18); E('k3', 2, 'harla', .5, .4, d=1.6); E('k3', W('k3', 2, 'külünü') - 6, 'kabar', .40, d=.25); E('k3', W('k3', 2, 'külünü'), 'derin', .75); E('k3', W('k3', 2, 'taşırdın'), 'kalp', .55)
# k4: heykeller
b1, b2, b2b, b3 = W('k4', 3, 'tanr'), int(round(LINE[3]['words'][2]['start'] * 24)) - START['k4'], int(round(LINE[3]['words'][3]['start'] * 24)) - START['k4'], W('k4', 3, 'öldür')
E('k4', 2, 'simsek', .40, -.6); E('k4', b1, 'mermer', 1.0, -.35, 1); E('k4', b2, 'mermer', 1.05, .6, 1, boy=1.05); E('k4', b2b, 'mermer', .45, .5, boy=.7, n=8); E('k4', b3 - 6, 'kabar', .5, d=.25); E('k4', b3, 'simsek', 1.2, .1, 1); E('k4', b3, 'mermer', 1.35, .15, boy=1.45, n=22)
# k5–k6
E('k5', W('k5', 4, 'avucunda') + 3, 'kul', .34); E('k5', W('k5', 4, 'kül'), 'kul', .55); E('k5', W('k5', 4, 'olacak') + 3, 'adim', .30)
E('k6', W('k6', 5, 'katil'), 'derin', .85); E('k6', W('k6', 5, 'değilsin') + 6, 'kalp', .55); E('k6', LEN['k6'] - 8, 'kabar', .5, d=8 / 24)
# k7: geri sarma
E('k7', 0, 'mandal', .7, 0., 1); E('k7', 0, 'sayac', .75, -.35, d=.94, n=22); E('k7', LEN['k7'] - 2, 'carp', .55)
# k8–k9: bebek ve simgeler
E('k8', 2, 'citir', .18, .7, d=2., n=8); E('k8', W('k8', 6, 'bebeksin') + 4, 'homur', .55, .1); E('k8', W('k8', 6, 'bebeksin') + 2, 'tok', .45, f=300)
for sh, li, w, son_, sg in (('k8', 7, 'zincir', 'zincir', .55), ('k9', 7, 'balta', 'kilic', .50), ('k9', 7, 'Sakal', 'kemik', .60)):
    f0 = W(sh, li, w); E(sh, f0, 'mandal', .55, -.6, 1); E(sh, f0 + 1, son_, sg, -.6); E(sh, f0 + 6, 'cizgi', .55, -.6)
E('k9', W('k9', 7, 'yok') + 7, 'homur', .6, .15); E('k9', W('k9', 7, 'yok') + 5, 'adim', .45, .1)
# k10–k12
E('k10', 2, 'citir', .30, .6, d=2.6, n=14); E('k10', W('k10', 8, 'iki') - 1, 'tutus', .60, -.4, 1); E('k10', W('k10', 8, 'tanrı') - 1, 'simsek', .55, .45, 1); E('k10', W('k10', 8, 'götürüyor') - 3, 'derin', .85); E('k10', W('k10', 8, 'götürüyor') + 2, 'zincir', .30, -.3)
E('k11', W('k11', 9, 'kırmızı'), 'mirik', .22)
for i, f in enumerate(range(0, LEN['k12'], 4)): E('k12', f, 'igne', .42 + .02 * i, .15, f=1. + .06 * (i % 2))
# k13–k14
E('k13', 1, 'adim', .8, .2); E('k13', W('k13', 10, 'hayatını'), 'kemik', .35, .2, f=.7); E('k13', W('k13', 10, 'tanrısına') - 8, 'kabar', .65, d=8 / 24); E('k13', W('k13', 10, 'tanrısına'), 'gok', 1.35, .1, 1); E('k13', W('k13', 10, 'tanrısına') + 10, 'citir', .35, .2, d=.9, n=9)
bs, do, en = W('k14', 11, 'baskında'), W('k14', 11, 'dönüyor'), W('k14', 11, 'dönüyor', 'end')
E('k14', 1, 'harla', .5, -.3, d=1.9); E('k14', bs - 2, 'zincir', .50, .4, n=7, ara=.04); E('k14', W('k14', 11, 'gözün'), 'derin', .8); E('k14', W('k14', 11, 'gözün') + 3, 'kalp', .8); E('k14', do - 1, 'zincir', .9, -.2, 1, n=8, ara=.034); E('k14', do, 'carp', .85); E('k14', en - 4, 'zincir', .45, .2)
# k15: diz çöküş, örtü, tahta at
yr = W('k15', 11, 'Yerdekiler'); E('k15', yr, 'carp', 1.05, .1, 1); E('k15', yr + 2, 'kilic', .55, .45); E('k15', yr + 6, 'zincir', .40, .4, n=5); E('k15', yr + 4, 'at', .35, .3); E('k15', 26, 'citir', .28, -.4, d=1.8, n=9); E('k15', W('k15', 11, 'kızın') + 2, 'at', .38, .35, n=3)
# k16–k17: kül yapışır, kılıç tutuşur
for i, f in enumerate(range(W('k16', 12, 'tenine'), W('k16', 12, 'yapışıyor', 'end'), 6)): E('k16', f, 'kul', .28 + .05 * i, -.4 + .2 * i)
ar = W('k17', 12, 'artık'); E('k17', ar, 'tutus', 1.15, .1, 1); E('k17', ar, 'kilic', .7, .1); E('k17', ar + 8, 'zincir', .45, .1, n=7); E('k17', ar + 20, 'citir', .3, .2, d=1.2, n=10); E('k17', W('k17', 12, 'Hayaletisin'), 'carp', .9)
# k18–k19: Ares, Zeus
I = W('k18', 13, 'öldür') - 1; E('k18', 0, 'harla', .6, d=1.2); E('k18', I - 6, 'kabar', .6, d=.25); E('k18', I, 'sapla', 1.55, 0., 1); E('k18', I + 9, 'mermer', .50, .2, boy=1.2, n=10)
Z = W('k19', 13, 'Zeus')
for f, p, g in ((1, -.6, .5), (6, .5, .55), (11, -.2, .4), (15, .7, .6), (19, -.5, .42), (23, .4, .55)): E('k19', f, 'simsek', g, p, uz=.55)
E('k19', 3, 'ark', .35, .1, n=16); E('k19', Z - 7, 'kabar', .6, d=6 / 24); E('k19', Z - 1, 'simsek', 1.35, 0., 1, uz=1.3); E('k19', Z, 'derin', 1.1); E('k19', Z + 14, 'kalp', .45)
# k20–k23: kuzey
d0 = W('k20', 14, 'yeni') - 3; E('k20', 6, 'karadim', .30, .1); E('k20', 17, 'karadim', .26, .1); E('k20', d0 - 1, 'mandal', .32, .15, f=.7); E('k20', d0, 'gicir', .42, .15, 1, d=.42, f=150); E('k20', d0 + 11, 'tok', .38, .15, f=190)
E('k21', 14, 'harla', .5, .1, d=1.0); E('k21', 12, 'citir', .36, .15, d=1.1, n=9)
E('k22', 2, 'citir', .28, .5, d=1.6, n=9); E('k22', W('k22', 15, 'avucunda') + 5, 'kul', .34); E('k22', W('k22', 15, 'kül'), 'kul', .55); E('k22', W('k22', 15, 'var') + 3, 'adim', .28)
E('k23', 2, 'citir', .24, .6, d=1.9, n=9); E('k23', W('k23', 16, 'katil'), 'derin', .6); E('k23', W('k23', 16, 'değilsin') + 6, 'kalp', .45)
# k24: Kratos'un adımları 0,575 sn'de bir, çocuğunkiler daha hafif
dg = W('k24', 16, 'dağa')
for i in range(int(LEN['k24'] / 24 / .575) + 1):
    f = .14 * 24 + i * .575 * 24
    if f < LEN['k24'] - 3 and not dg - 2 < f < dg + 6: E('k24', f, 'karadim', .55, -.15)
for i in range(int(LEN['k24'] / 24 / .39)):
    f = .02 * 24 + i * .39 * 24
    if not dg - 2 < f < dg + 6: E('k24', f, 'karadim', .20, .05)
# k25: eller açılır, yazı
o0 = W('k25', 17, 'Sırada'); E('k25', o0, 'carp', .42, 0., 1); E('k25', o0 + 4, 'kul', .40, -.3); E('k25', o0 + 25, 'kul', .26, -.6); E('k25', W('k25', 17, 'Yorumlara') - 1, 'firca', .28)

if __name__ == '__main__':
    M = Iz(); sat = []
    for t, shot, ad, g, pan, iv, k in sorted(L, key=lambda q: q[0]):
        x = D[ad](**k); x = x / max(1e-9, np.abs(x).max()) * .5 * g; M.put(t, x, 1.414, pan); sat.append('%6.2f  %-4s %-8s g=%.2f pan=%+.1f %s' % (t, shot, ad, g, pan, ' '.join('%s=%s' % (a, round(b, 2)) for a, b in k.items())))
    y = yanki(M.y, .9, 2200, .012, .16, 11)[:NN]; tp = np.abs(y).max(); y = np.where(np.abs(y) > .7, np.sign(y) * (.7 + .25 * np.tanh((np.abs(y) - .7) / .25)), y); f = int(.3 * SR); y[-f:] *= np.linspace(1, 0, f)[:, None]
    yaz('ses/efekt.wav', y); open('ses/efekt_listesi.txt', 'w', encoding='utf8').write('# saniye çekim efekt seviye pan   (ses/efekt.py yazar, elle değiştirmeyin)\n' + '\n'.join(sat) + '\n')
    P = np.abs(np.fft.rfft(y.mean(1))) ** 2; fr = np.fft.rfftfreq(len(y), 1 / SR); print(len(L), 'efekt, tepe %.2f, 6 kHz ustu enerji %%%.3f' % (tp, 100 * P[fr > 6000].sum() / P.sum()))
