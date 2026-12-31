"""Filmin kendi müziği (özgün; oyunun müziğinden alıntı yok).   python filmler/kratos/ses/muzik.py -> ses/muzik.wav
Tek ezgi bütün filmi bağlar, KÜL ezgisi: re – do – fa – mi (– re). k3'te kornoda, k5'te yaylı telde (mi'de asılı kalır),
k11'de lirde, k17'de koroda, k22'de k5'in aynısı olarak döner ve bu kez re'ye çözülür, k25'te son kez lirde.
Bütün zamanlar kr/zaman.py'den gelir; ses değişirse müzik de yeniden yerleşir."""
from ses_kit import *
M = Iz()                                                     # yankılı ana iz
Q = Iz()                                                     # kuru iz (bebek sahnesi, tersten sarma)
rng = np.random.default_rng(1005)
VUR = []                                                     # vuruş anları (kontrol için)


def dizi(t0, t1, adim, notalar, g, calgi=yay_kisa, pan=-.2, vurgu=(1, .6, .78, .6), iz=M, art=0., **k):
    """art: dizi boyunca seviye artışı (0 = düz, 1 = sıfırdan büyür)"""
    i = 0; t = t0
    while t < t1 - .04:
        n = notalar[i % len(notalar)]; u = (t - t0) / max(.01, t1 - t0)
        if n != '-': iz.put(t + rng.normal(0, .002), calgi(n, **k), g * vurgu[i % len(vurgu)] * (1 - art + art * u), pan)
        i += 1; t += adim


def davul(t, g=1., f=56, tau=.34): M.put(t, taiko(f, tau), g); VUR.append(round(t, 3))
def yuvarla(t0, t1, n, g0, g1, f=64):                        # davul yuvarlaması
    for i in range(n): M.put(t0 + (t1 - t0) * (i / n) ** .92, taiko(f, .16, .7), g0 + (g1 - g0) * (i / n) ** 1.5, .25 * (-1) ** i)
def ezgi(L, calgi, g, pan=0., iz=M, **k):
    for t, n, d in L: iz.put(t, calgi(n, d, **k), g, pan)


B = .503                                                     # 119,3 BPM: k2, k3, k4, k5 kesimleri 5, 9, 16, 22. vuruşa düşer
k2, k3, k4, k5, k6, k7, k8 = (K('k%d' % i) for i in range(2, 9))
# 1) KANCA -------------------------------------------------- k1: isim vuruşu, "doğsaydın" boş kalır
M.put(0, koro(['D2', 'A2', 'D3', 'F3'], k2 + .25, 'a', .05, .5), .60); M.put(0, bum(), .75); davul(K('k1', 4), 1.05)
dizi(B * .5, k2, B / 2, ['D2', 'D3', 'D2', 'F3', 'D2', 'A2', 'D3', 'E3'], .52); dizi(B * .5, k2, B / 2, ['D3', 'D3', 'A3', 'D3'], .20, pan=.35)
for t, g in ((B * 3.4, .55), (B * 4, .7), (B * 4.5, .55)): davul(t, g, 66, .2)
# k2: iğne gibi ince, "kazırdın"da gözler açılır
M.put(k2, koro(['Bb1', 'F2', 'D3'], k3 - k2 + .2, 'o', .12, .4), .50); davul(k2, .85); dizi(k2, k3, B / 2, ['Bb2', 'D3', 'F3', 'D3', 'Bb2', 'F3', 'E3', 'D3'], .46)
davul(S('k2', 1, 'kazırdın'), .9); M.put(S('k2', 1, 'kazırdın'), koro(['D3', 'F3', 'Bb3'], .75, 'a', .04, .3), .34)
# k3: ezgi kornoda, büyüyerek
kul, tas = S('k3', 2, 'külünü'), S('k3', 2, 'taşırdın'); davul(k3, .8)
M.put(k3, koro(['G2', 'D3', 'G3', 'Bb3'], kul - k3 + .25, 'o', .2, .35), .46); M.put(kul, koro(['A2', 'E3', 'A3'], k4 - kul + .1, 'a', .12, .2), .52)
ezgi([(k3 + .04, 'D3', 1.05), (k3 + B * 2, 'C3', .9), (kul, 'F3', tas - kul + .1), (tas, 'E3', k4 - tas)], korno, .46, .15); ezgi([(k3 + .04, 'D4', 1.05), (k3 + B * 2, 'C4', .9), (kul, 'F4', tas - kul + .1), (tas, 'E4', k4 - tas)], korno, .20, .3)
dizi(k3, kul, B / 2, ['G2', 'D3', 'Bb2', 'D3'], .40); dizi(kul, k4, B / 2, ['A2', 'E3', 'A2', 'C#3'], .46)
for j in range(1, 4): davul(k3 + B * 2 * j, .55, 62, .24)
yuvarla(tas + .1, k4 - .04, 8, .22, .62)
# k4: üç tanrı, üç vuruş; sonuncusu en ağır
g1, g2, g2b, g3 = (S('k4', 3, 'tanr'), LINE[3]['words'][2]['start'], LINE[3]['words'][3]['start'], S('k4', 3, 'öldür'))
M.put(k4, koro(['D2', 'A2', 'D3', 'A3'], g3 - k4 + .1, 'a', .08, .1), .56); M.put(k4, bum(70), .45); dizi(k4, g3 - .06, B / 4, ['D2', 'D3', 'D3', 'Eb3', 'D2', 'D3', 'F3', 'Eb3'], .50, art=.25, d=.15)
for t, g, f in ((k4, .8, 56), (g1, 1.1, 54), (g2, 1.15, 52), (g2b, .7, 60), (g3, 1.45, 46)): davul(t, g, f)
M.put(g1, korno('D3', .6, .02, .4), .40, -.3); M.put(g2, korno('Eb3', .6, .02, .4), .42, .4); M.put(g3, bum(84, 28, 2.4, .9), 1.05)
M.put(g3, koro(['D2', 'A2', 'D3', 'F3', 'A3'], k5 - g3 + .55, 'a', .02, 1.0), .82); M.put(g3, korno('D2', 1.3, .02, .9), .5)
# k5: birden sessiz kar; ezgi yaylı telde, mi'de asılı kalır
av, kl = S('k5', 4, 'avucunda'), S('k5', 4, 'kül')
def kulezgisi(t0, av, kl, son, ucu):                          # k5 ve k22 aynı ezgi, yalnız ucu değişir
    M.put(t0 + .05, koro(['D2', 'A2'], son - t0, 'u', .7, .7), .40); ezgi([(t0 + .16, 'D4', (av - t0) * .62), (t0 + .16 + (av - t0) * .56, 'C4', (av - t0) * .36), (av, 'F4', kl - av + .05), (kl, 'E4', ucu)], kemence, .23, -.12)
kulezgisi(k5, av, kl, k6 + .2, k6 - kl + .1); M.put(k5 + .02, lir('D3', 2.4), .34, .2); M.put(av, lir('A2', 2.4), .30, .2); M.put(kl, lir('Bb2', 2.2), .34, .2)
# k6: bekleyiş; "katil"de tek vuruş
kt = S('k6', 5, 'katil'); M.put(k6, koro(['D2', 'A2', 'E3'], k7 - k6 + .02, 'u', .5, .06), .46); davul(kt, .75, 44, .5); [davul(t, .30, 50, .16) for t in (k6 + .25, k6 + .47)]
yk = K('k7') - kt; t = sn(yk); M.put(kt, np.sin(2 * np.pi * np.cumsum(73.4 * 2 ** ((t / yk) ** 2 * 1.0)) / SR) * (t / yk) ** 2.2 * np.clip((yk - t) / .02, 0, 1), .30)
# 2) BEBEK --------------------------------------------------- küçük, ciddi, komik: çimdik tel
bb = S('k8', 6, 'bebeksin'); zn, bl, sk, yo = S('k8', 7, 'zincir'), S('k9', 7, 'balta'), S('k9', 7, 'Sakal'), S('k9', 7, 'yok')
p = .21; dizi(k8 + .05, sk - .1, p, ['D4', '-', 'A3', 'D4', 'F#4', '-', 'A3', '-', 'G4', '-', 'F#4', 'E4', 'D4', '-', 'A3', '-'], .40, lir, -.2, iz=Q, d=.5); dizi(k8 + .05, sk - .1, p * 4, ['D3', 'A2', 'G2', 'A2'], .44, lir, .15, iz=Q, d=.8)
Q.put(bb, taiko(74, .16), .55); Q.put(bb + .12, lir('D2', .9), .5)
for t, n in ((zn, 'A3'), (bl, 'G3'), (sk, 'E3')): Q.put(t, lir(n, .35, 1500), .55, -.5); Q.put(t, deri(150), .35, -.5)
Q.put(yo + .16, lir('D3', 1.0), .55); Q.put(yo + .16, lir('D2', 1.2), .55); Q.put(yo + .16, taiko(80, .12), .35)      # "yok" bitince tek kuru nota
# 3) DEIMOS --------------------------------------------------- iki tanrı, iki korno
k10, k11, k12, k13 = K('k10'), K('k11'), K('k12'), K('k13'); ik, tn, go = S('k10', 8, 'iki'), S('k10', 8, 'tanrı'), S('k10', 8, 'götürüyor')
M.put(k10, koro(['D2', 'A2'], k11 - k10 + .1, 'o', .5, .3), .50); M.put(k10 + .05, taiko(46, .5), .6); M.put(k10 + .3, lir('D4', 1.4), .30); M.put(k10 + .72, lir('F4', 1.4), .30)
davul(ik, .95, 50); davul(tn, 1.05, 48); M.put(ik, korno('D3', .9, .04, .5), .50, -.4); M.put(tn, korno('Ab3', 1.15, .04, .5), .44, .4); M.put(tn, koro(['D3', 'Ab3'], k11 - tn + .1, 'a', .06, .25), .42)
yuvarla(go, k11 - .05, 7, .15, .45, 60)
kz = S('k11', 9, 'kırmızı'); M.put(k11, koro(['F2', 'C3', 'A3'], k12 - k11 + .2, 'u', .15, .4), .36); u = (k12 - k11) / 5
ezgi([(k11 + .06, 'D4', 1.5), (k11 + u, 'C4', 1.4), (kz + .02, 'F4', 1.6), (k11 + 3.4 * u, 'E4', 1.4)], lir, .52, .1)
# k12: iğnenin vuruşu davul olur (4 karede bir)
nt = (LEN['k12'] + 3) // 4
for i in range(nt): M.put(K('k12', 4 * i), deri(150 + 20 * (i % 2)), .20 + .40 * i / nt, .25); M.put(K('k12', 4 * i), yay_kisa(['D2', 'D2', 'Eb2', 'D2'][i % 4], .15), .26 + .34 * i / nt, -.2)
M.put(k12, koro(['D2', 'A2'], k13 - k12 + .05, 'o', 1.2, .08), .46)
# 4) SAVAŞ ----------------------------------------------------
k14, k15, k16, k17, k18, k19, k20 = (K('k%d' % i) for i in range(14, 21)); hy, ta = S('k13', 10, 'hayatını'), S('k13', 10, 'tanrısına')
davul(k13, 1.1, 48, .5); M.put(k13, koro(['D2', 'A2', 'F3'], hy - k13 + .2, 'o', .05, .4), .50)
for j in range(1, 3): davul(k13 + j * .42, .5, 60, .2)
M.put(hy, koro(['C2', 'G2', 'E3'], ta - hy + .03, 'o', .3, .05), .52); M.put(hy, korno('G2', ta - hy, .6, .06), .5); yuvarla(hy + .1, ta - .05, 9, .18, .75)
davul(ta, 1.4, 46, .5); M.put(ta, bum(84, 29, 2.0, .7), .95); M.put(ta, koro(['Bb1', 'F2', 'Bb2', 'D3', 'F3', 'Bb3'], k14 - ta + .15, 'a', .03, .35), .86); M.put(ta, korno('Bb2', k14 - ta, .03, .3), .55, -.2); M.put(ta, korno('F3', k14 - ta, .03, .3), .36, .3)
# k14: çılgınlık
a14 = (k15 - k14) / 16; gz, do = S('k14', 11, 'gözün'), S('k14', 11, 'dönüyor'); ds = S('k14', 11, 'dönüyor', 'end')
dizi(k14, ds + .1, a14, ['D3', 'Eb3', 'D3', 'F3', 'D3', 'Ab3', 'G3', 'Eb3'], .52, art=.3, d=.17, parlak=1900); dizi(k14, ds + .1, a14, ['D2', 'D2', 'Eb2', 'D2'], .52, art=.3, d=.17, pan=.2); dizi(k14, ds + .1, a14 * 2, [58, 62, 58, 70], .42, lambda f, **k: taiko(f, .18), 0., art=.3)
davul(gz, 1.0, 50); M.put(gz, koro(['D3', 'Ab3'], .7, 'a', .02, .3), .55); davul(do, 1.2, 48); M.put(do, koro(['D2', 'Ab2', 'D3', 'Eb3'], ds - do + .25, 'a', .02, .15), .72)
# k15: yıkım. Tek ağır vuruş, sonra neredeyse hiçbir şey
yr, kr_, ki = S('k15', 11, 'Yerdekiler'), S('k15', 11, 'karın'), S('k15', 11, 'kızın'); davul(yr, 1.0, 40, .8); M.put(yr, bum(60, 27, 2.6, .9), .7)
M.put(yr + .5, koro(['D2', 'A2'], k16 - yr - .4, 'u', .9, .5), .34); ezgi([(kr_, 'F4', 1.9), (kr_ + .5, 'D4', 1.8), (ki, 'A4', 2.0)], lir, .50, .1); M.put(kr_ + .02, kemence('A3', k16 - kr_ + .1, .5, .5), .15, -.2)
# k16–k17: kül yapışır, Hayalet doğar; ezgi koroda
yp, ar, hl = S('k16', 12, 'yapışıyor'), S('k17', 12, 'artık'), S('k17', 12, 'Hayaletisin'); M.put(k16, koro(['G2', 'D3', 'Bb3'], yp - k16 + .15, 'o', .4, .2), .50); M.put(yp, koro(['A2', 'E3', 'A3', 'C#4'], ar - yp + .02, 'a', .4, .06), .62)
M.put(k16, yay_uzun(['G2', 'D3'], ar - k16, 1.2, .08), .24); yuvarla(yp + .1, ar - .04, 10, .12, .75)
c18 = (hl - ar) / 4; davul(ar, 1.3, 48, .45); M.put(ar, bum(80, 30, 1.8, .6), .8); M.put(ar, koro(['D2', 'A2', 'D3'], k18 - ar + .02, 'a', .03, .12), .70)
ezgi([(ar, 'D4', c18 * 2 + .05), (ar + 2 * c18, 'C4', c18 * 2 + .05), (hl, 'F4', .62), (hl + .56, 'E4', k18 - hl - .5)], lambda n, d: koro([n], d, 'a', .04, .15, 7), .62); ezgi([(ar, 'D3', c18 * 2 + .05), (ar + 2 * c18, 'C3', c18 * 2 + .05), (hl, 'F3', .62), (hl + .56, 'E3', k18 - hl - .5)], korno, .52, .2)
dizi(ar, k18, c18 / 2, ['D2', 'D3', 'A2', 'D3', 'F3', 'D3', 'A2', 'Eb3'], .55, d=.16, parlak=1800); [davul(ar + c18 * j, .55, 62, .2) for j in (1, 2, 3)]; davul(hl, 1.25, 48, .45); yuvarla(hl + .5, k18 - .03, 7, .3, .8)
# k18–k19: Ares ve Zeus
vr, zs = K('k18', at('k18', 13, 'öldür') - 1), S('k19', 13, 'Zeus'); a18 = .105; dizi(k18, vr - .03, a18, ['D3', 'Eb3', 'F3', 'Ab3'], .60, d=.14, parlak=2000, art=.4); davul(k18, .8, 58, .2)
davul(vr, 1.6, 44, .55); M.put(vr, bum(90, 28, 2.2, .8), 1.15); M.put(vr, koro(['D2', 'A2', 'D3', 'F3', 'A3', 'D4'], k19 - vr + .1, 'a', .02, .25), .95); M.put(vr, korno('D3', k19 - vr, .02, .3), .55)
son = S('k19', 13, 'Zeus') - .02; m19 = (k19 + son) / 2; M.put(k19, koro(['Bb1', 'F2', 'D3', 'Bb3'], m19 - k19 + .1, 'a', .05, .12), .74); M.put(m19, koro(['A1', 'E2', 'C#3', 'A3'], son - m19, 'a', .08, .03), .84); davul(k19, 1.0, 52)
dizi(k19, son, a18 * 1.2, ['Bb2', 'D3', 'F3', 'D3', 'Bb2', 'D3', 'E3', 'C#3'], .54, d=.15, art=.25); [davul(k19 + (son - k19) * q, .6 + .4 * q, 60, .2) for q in (.28, .5, .66, .82)]
davul(zs, 1.4, 38, .9); M.put(zs, bum(64, 25, 2.6, .9), 1.0); M.put(zs + .45, koro(['D2'], k20 - zs - .1, 'u', .4, .5), .30)           # ışık söner, müzik de
# 5) KUZEY ----------------------------------------------------
k21, k22, k23, k24, k25 = (K('k%d' % i) for i in range(21, 26)); kp = K('k20', at('k20', 14, 'yeni') - 3)
M.put(k20 + .05, koro(['F2', 'C3'], kp - k20 + .3, 'u', .4, .4), .36); dizi(k20 + .08, k21 - .15, .29, ['F3', 'C4', 'A3', 'C4', 'D3', 'Bb3', 'F3', 'Bb3'], .40, lir, .2, d=1.3)
M.put(kp, koro(['Bb1', 'F2', 'D3', 'A3'], k21 - kp + .1, 'o', .3, .5), .46); ezgi([(k20 + .2, 'A3', .75), (kp, 'D4', .62), (kp + .58, 'C4', .5), (kp + 1.05, 'F4', k21 - kp - 1.0)], kemence, .20, -.15); davul(kp, .45, 52, .3)
# k21: "O kadın" sessiz başlar
ol = S('k21', 15, 'ölünce'); M.put(k21 + .55, koro(['D2', 'A2', 'F3'], k22 - k21 - .3, 'u', .35, .4), .34); davul(ol + .02, .55, 42, .6)
# k22: k5'in aynası; bu kez çözülür
av2, kl2, var_ = S('k22', 15, 'avucunda'), S('k22', 15, 'kül'), S('k22', 15, 'var'); M.put(k22, koro(['D2', 'A2'], k23 - k22 + .2, 'u', .4, .5), .40); yi = S('k22', 15, 'yine')
ezgi([(k22 + .02, 'D4', .36), (k22 + .32, 'C4', yi - k22 - .26), (yi, 'F4', kl2 - yi + .06), (kl2, 'E4', .42), (kl2 + .36, 'D4', k23 + .55 - kl2 - .3)], kemence, .24, -.12); M.put(k22 + .02, lir('D3', 2.2), .34, .2); M.put(kl2, lir('A2', 2.), .32, .2); M.put(kl2 + .36, lir('D3', 2.4), .36, .2)
# k23: k6'nın aynası; aynı bekleyiş, bu kez üçlüsüyle (yas)
kt2 = S('k23', 16, 'katil'); M.put(k23, koro(['D2', 'A2', 'F3'], k24 - k23 + .15, 'u', .4, .4), .44); davul(kt2, .6, 44, .5); [davul(t, .26, 50, .16) for t in (k23 + .12, k23 + .34)]; M.put(S('k23', 16, 'değilsin'), kemence('A3', k24 - S('k23', 16, 'değilsin') + .1, .3, .4), .15, -.2)
# k24: tırmanış; davul adımlara basar, "dağa"nın üstü boş
da = S('k24', 16, 'dağa'); c1 = k24; c2 = k24 + 1.25; c3 = k25 - 1.0
for t0, t1, C, H in ((c1, c2, ['Bb1', 'F2', 'D3', 'Bb3'], 'F3'), (c2, c3, ['C2', 'G2', 'E3', 'C4'], 'G3'), (c3, k25, ['A1', 'E2', 'C#3', 'A3'], 'A3')): M.put(t0, koro(C, t1 - t0 + .3, 'o', .25, .35), .52); M.put(t0, yay_uzun(C[:3], t1 - t0 + .2, .3, .3), .22); M.put(t0, korno(H, t1 - t0 + .1, .2, .3), .26, .2)
t = k24 + .02
while t < k25 - .1:
    if not (da - .06 < t < da + .22): davul(t, .52 + .10 * (t - k24), 52, .28)
    t += .575
yuvarla(k25 - .55, k25 - .03, 6, .12, .5)
# 6) KAPANIŞ --------------------------------------------------
sr = S('k25', 17, 'Sırada'); davul(sr, .80, 48, .3); M.put(sr, bum(72, 30, 1.2, .3), .4); M.put(k25, koro(['D2', 'A2', 'D3', 'F#3'], DUR - k25 + .3, 'o', .12, 1.3), .44); M.put(k25, yay_uzun(['D2', 'A2', 'D3'], DUR - k25 + .3, .3, 1.2), .24)
yz = S('k25', 17, 'yaz', 'end'); ds_ = S('k25', 17, 'doğsun', 'end'); ezgi([(sr + .02, 'D4', 1.), (ds_ + .02, 'C4', 1.2), (S('k25', 17, 'Yorumlara') + .30, 'F#4', 1.5), (S('k25', 17, 'yaz'), 'E4', 1.5), (yz + .10, 'D4', 1.6), (yz + .12, 'D3', 1.6), (yz + .10, 'A4', 1.6)], lir, .50, .1); davul(yz + .10, .6, 46, .4)

# ------------------------------------------------------------------ bitiş
M.y = yanki(M.y, 2.0, 2600, .018, .26); Q.y = yanki(Q.y, .5, 2400, .008, .14, 9)
def sus(y, a, z, r=.05):                                      # [a, z] arası sessizlik
    e = np.ones(len(y)); i, j = int(a * SR), int(z * SR); q = int(r * SR); e[i:j] = 0; e[i - q:i] = np.linspace(1, 0, q); e[j:j + 4 * q] = np.linspace(0, 1, 4 * q); return y * e[:, None]
M.y = sus(M.y, k7, k8, .02)
x = M.y[int(K('k2', 1) * SR):int(K('k4', 40) * SR)]; n = int((k8 - k7) * SR); idx = (np.linspace(0, 1, n) ** 1.3 * (len(x) * .55)).astype(int); u = np.linspace(0, 1, n)   # geri sarma: kancanın kendi müziği tersten, giderek hızlanır
Q.y[int(k7 * SR):int(k7 * SR) + n] += np.stack([lp(x[::-1][idx, c], 2600) for c in (0, 1)], 1) * (np.clip(u / .05, 0, 1) * np.clip((1 - u) / .06, 0, 1) * .75)[:, None]
y = (M.y + Q.y)[:NN]; tepe = np.percentile(np.abs(y), 99.97); y = np.tanh(y / tepe * .85 * 1.05) * .92; f = int(.45 * SR); y[-f:] *= np.cos(np.linspace(0, np.pi / 2, f))[:, None]
yaz('ses/muzik.wav', y); mono = y.mean(1); P = np.abs(np.fft.rfft(mono)) ** 2; fr = np.fft.rfftfreq(len(mono), 1 / SR)
print('%.3f sn, 6 kHz ustu enerji %%%.4f, 60 Hz alti %%%.0f' % (len(y) / SR, 100 * P[fr > 6000].sum() / P.sum(), 100 * P[fr < 60].sum() / P.sum()))
for i in range(1, 26): z = mono[int(K('k%d' % i) * SR):int(SON('k%d' % i) * SR)]; print('k%-3d %5.1f dB' % (i, 20 * np.log10(np.sqrt((z ** 2).mean()) + 1e-9)), end='  ' if i % 6 else '\n')
print()
