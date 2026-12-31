"""Filmin efektleri: hepsi numpy ile üretilir, tonal ve kısa (hışırtı, uzun gürültü, zil yok).
    python filmler/kahveci/ses/efekt.py   →  efekt.wav (48 kHz, stereo)
Liste: efekt_listesi.txt, her satır:  saniye ad [g=ses gücü 1] [pan=−1 sol … 1 sağ] [f= d= n= ara= …]"""
import os, sys
for a in (sys.stdout, sys.stderr): a.reconfigure(encoding='utf-8')
try:
    import numpy as np
    from scipy.signal import butter, sosfilt
except ImportError: sys.exit('HATA: numpy ve scipy kurulu değil. Paketin ana klasöründe bir kez çalıştırın:\n  python -m pip install -r requirements.txt')
import wave
os.chdir(os.path.dirname(os.path.abspath(__file__)))          # bütün dosyalar bu klasörde
SR = 48000; DUR = 91.1; rng = np.random.default_rng(2091633)
T = lambda d: np.arange(int(d * SR)) / SR
def lp(x, f, o=2): return sosfilt(butter(o, f / (SR / 2), output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f / (SR / 2), 'high', output='sos'), x)
def bp(x, a, b): return sosfilt(butter(2, (a / (SR / 2), b / (SR / 2)), 'band', output='sos'), x)
def ton(f0, f1, d, tau, a=.002): t = T(d); f = f0 * (f1 / f0) ** (t / d); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / a) * np.exp(-t / tau)
def tik(d, tau, f, a=.0006): t = T(d); return lp(rng.standard_normal(len(t)), f) * np.minimum(1, t / a) * np.exp(-t / tau)
def ust(*p):
    n = max(int(o * SR) + len(x) for x, g, o in p); y = np.zeros(n)
    for x, g, o in p: i = int(o * SR); y[i:i + len(x)] += x * g
    return y
S = {}
S['pop'] = lambda **k: ust((ton(300, 520, .10, .03), .7, 0), (ton(900, 1200, .04, .010), .15, .01))                       # etiket gelir
S['tok'] = lambda f=420, **k: ust((ton(f, f * .92, .12, .022), .9, 0), (tik(.03, .005, 2400), .5, 0))                       # tahta
S['vur'] = lambda **k: ust((ton(135, 52, .35, .075), 1, 0), (tik(.08, .016, 900), .9, 0))                                  # agir oturma
S['damga'] = lambda **k: ust((ton(190, 70, .28, .05), 1, 0), (tik(.05, .010, 1700), 1.0, 0), (ton(420, 330, .06, .012), .3, 0))
S['kiris'] = lambda **k: ust((ton(196, 147, .55, .12), .8, 0), (ton(392, 300, .4, .07), .35, 0), (tik(.03, .004, 2600), .5, 0))   # kiris birakildi
def saplan(**k):                                                                                                         # ok tahtaya: tok + titreyen sap
    t = T(.9); tit = np.sin(2 * np.pi * (168 * t + 1.2 * np.sin(2 * np.pi * 27 * t) / 6)) * np.exp(-t / .19) * (.55 + .45 * np.cos(2 * np.pi * 27 * t))
    return ust((ton(240, 78, .30, .055), 1.1, 0), (tik(.05, .008, 2600), 1.2, 0), (tit, .5, .012))
S['saplan'] = saplan
S['ger'] = lambda d=.7, **k: (lambda t: np.sin(2 * np.pi * np.cumsum(95 + 60 * t / d) / SR) * (.5 + .5 * np.sign(np.sin(2 * np.pi * np.cumsum(17 + 16 * t / d) / SR))) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .8 * .5)(T(d))   # yay geriliyor (ahsap gicirti)
S['nal'] = lambda f=1., **k: ust((ton(230 * f, 120 * f, .09, .018), .9, 0), (tik(.03, .006, 1300), .8, 0))
def dortnal(n=6, ara=.36, **k): return ust(*[(S['nal'](f=.9 + .2 * rng.random()), .5 + .5 * (j == 0), i * float(ara) + o) for i in range(int(n)) for j, o in enumerate((0, .085, .17))])
S['dortnal'] = dortnal
S['adim'] = lambda **k: ust((ton(105, 62, .16, .03), .9, 0), (tik(.05, .010, 700), .7, 0))
S['yuruyus'] = lambda n=6, ara=.3, **k: ust(*[(S['adim'](), .8 + .2 * rng.random(), i * float(ara) + rng.random() * .02) for i in range(int(n))])
S['kumas'] = lambda **k: (lambda t: bp(rng.standard_normal(len(t)), 300, 1100) * np.sin(np.pi * t / .22) ** 2 * .35)(T(.22))
def metal(fs=(523, 871, 1327, 1913), tau=.16, d=.7, **k):
    return ust(*[(ton(f, f * .998, d, tau * (1 - .16 * i)), .5 / (1 + i * .8), 0) for i, f in enumerate(fs)], (tik(.03, .004, 3000), .6, 0))
S['metal'] = metal
S['migfer'] = lambda **k: ust((metal((310, 547, 893, 1290), .20), .9, 0), (ton(120, 60, .25, .05), .8, 0), (metal((330, 590, 940), .11), .45, .27), (metal((345, 610, 960), .08), .26, .45), (metal((352, 625), .06), .16, .58))
S['oturt'] = lambda **k: ust((metal((260, 455, 730), .10), .8, 0), (ton(150, 80, .2, .04), .7, 0))                            # migfer kafaya
S['parla'] = lambda **k: metal((1180, 1770), .10, .4) * .45                                                                 # celik parlamasi (kisa)
S['ip'] = lambda **k: ust((ton(260, 120, .12, .025), .7, 0), (tik(.04, .008, 1500), .8, 0), (ton(130, 70, .18, .03), .6, .16), (ton(120, 66, .18, .03), .45, .25))
def fil(d=1.05, **k):
    d = float(d); t = T(d); f = 330 + 260 * np.clip(t / .16, 0, 1) - 130 * np.clip((t - .55) / .5, 0, 1) + 14 * np.sin(2 * np.pi * 23 * t); ph = 2 * np.pi * np.cumsum(f) / SR
    return lp(np.tanh(2.2 * sum(np.sin(ph * h) / h ** .8 for h in range(1, 7))), 2600) * np.minimum(1, t / .05) * np.clip((d - t) / .3, 0, 1) * .55
S['fil'] = fil
S['filadim'] = lambda n=4, ara=.33, **k: ust(*[(ust((ton(78, 38, .4, .10), 1, 0), (tik(.08, .02, 300), .6, 0)), 1, i * float(ara)) for i in range(int(n))])
def koyun(**k):
    d = .62; t = T(d); f = 395 + 26 * np.sin(2 * np.pi * 8.5 * t) - 45 * t / d; ph = 2 * np.pi * np.cumsum(f) / SR
    return bp(sum(np.sin(ph * h) / h ** .6 for h in range(1, 9)), 450, 2100) * np.minimum(1, t / .05) * np.clip((d - t) / .14, 0, 1) * (.75 + .25 * np.sin(2 * np.pi * 8.5 * t)) * .5
S['koyun'] = koyun
S['bebek'] = lambda **k: ust(*[(ton(a, b, .13, .06, .02), .4, o) for a, b, o in ((520, 700, 0), (640, 520, .17), (560, 760, .34))])
S['kaydir'] = lambda f=300, **k: ton(float(f), float(f) * 1.7, .16, .08, .02) * .5                                              # kucuk yukari kayma
S['dus'] = lambda **k: ton(620, 210, .34, .2, .01) * .35                                                                       # komik dusus
S['yutkun'] = lambda **k: ust((ton(210, 120, .10, .04, .01), .8, 0), (ton(150, 230, .09, .04, .01), .6, .10))
S['cizik'] = lambda **k: ust((tik(.05, .012, 1500), .5, 0), (ton(300, 190, .18, .05), .5, 0), (ton(200, 90, .12, .025), .5, .13))         # ustu cizildi
S['sayac'] = lambda d=1.2, n=16, **k: ust(*[(ton(500 + 420 * i / int(n), 500 + 420 * i / int(n), .05, .012), .3, float(d) * (1 - (1 - i / int(n)) ** 1.6)) for i in range(int(n))])
S['kalp'] = lambda **k: ust((ton(64, 44, .22, .05), 1, 0), (ton(56, 40, .2, .045), .7, .19))
S['derin'] = lambda **k: ust((ton(70, 34, 1.4, .42), 1, 0), (tik(.10, .03, 260), .6, 0))
S['kesik'] = lambda **k: ust((ton(880, 540, .07, .014), .4, 0), (tik(.05, .010, 2200), .6, 0), (ton(180, 90, .14, .03), .6, .03))         # ip kesildi
S['kase'] = lambda **k: ust((ton(640, 620, .25, .05), .5, 0), (ton(1090, 1080, .15, .03), .2, 0), (ton(200, 130, .08, .02), .5, 0))
S['sonme'] = lambda **k: ton(240, 60, .8, .25, .02) * .4
S['su'] = lambda n=7, d=2.3, **k: ust(*[(ton(260 + 260 * rng.random(), 520 + 380 * rng.random(), .09, .03, .008), .16 + .12 * rng.random(), float(d) * (i + rng.random() * .7) / int(n)) for i in range(int(n))])
# ── kahveci ──
S['kapi'] = lambda n=3, ara=.19, **k: ust(*[(ust((ton(148, 88, .22, .045), 1, 0), (ton(292, 240, .10, .018), .45, 0), (tik(.03, .006, 1500), .8, 0)), (1, .86, .95, .8)[i % 4], i * float(ara) + rng.random() * .012) for i in range(int(n))])   # yumrukla kapi
S['surgu'] = lambda **k: ust((ton(330, 300, .10, .02), .5, 0), (metal((420, 760, 1180), .05, .2), .5, 0), (tik(.10, .05, 700), .25, .02), (ton(170, 90, .16, .035), .9, .15), (metal((380, 690), .05, .18), .35, .15))
def gicir(d=.6, f=170, **k):                                                                                             # agir kapi gicirtisi: tonlu, alcak
    d = float(d); t = T(d); q = float(f) * (1 + .35 * np.sin(np.pi * t / d) + .05 * np.sin(2 * np.pi * 7 * t)); p = 2 * np.pi * np.cumsum(q) / SR; return lp(sum(np.sin(p * h) / h for h in range(1, 6)), 1500) * (.4 + .6 * (np.sin(2 * np.pi * np.cumsum(20 + 16 * t / d) / SR) > 0)) * np.sin(np.pi * t / d) ** .8 * .4
S['gicir'] = gicir
S['fincan'] = lambda f=1., **k: ust((ton(1460 * f, 1455 * f, .22, .040), .5, 0), (ton(2310 * f, 2300 * f, .12, .020), .2, 0), (ton(420, 260, .07, .014), .7, 0), (tik(.02, .003, 2600), .4, 0))
S['kir'] = lambda **k: ust((ton(210, 80, .22, .04), 1, 0), (tik(.06, .014, 2600), 1.0, 0), *[(ton(900 + 1500 * rng.random(), 880 + 1400 * rng.random(), .14, .014 + .02 * rng.random()), .34 * (1 - i / 16), .012 + .40 * (i / 13) ** 1.6) for i in range(13)])
S['dok'] = lambda d=.8, **k: ust(*[(ton(300 + 330 * i / (float(d) * 24) + 110 * rng.random(), 520 + 420 * i / (float(d) * 24) + 160 * rng.random(), .07, .022, .006), .26 + .14 * rng.random(), i / 24 + rng.random() * .02) for i in range(int(float(d) * 24))])
S['fokur'] = lambda d=1., **k: ust(*[(ton(150 + 130 * rng.random(), 300 + 260 * rng.random(), .08, .024, .006), .3 + .3 * rng.random(), float(d) * (i + rng.random() * .8) / (float(d) * 15)) for i in range(int(float(d) * 15))])
S['citir'] = lambda d=1.5, n=9, **k: ust(*[(ust((tik(.03, .003 + .003 * rng.random(), 2400), 1, 0), (ton(500 + 700 * rng.random(), 260, .03, .006), .5, 0)), .25 + .6 * rng.random(), float(d) * (i + rng.random()) / int(n)) for i in range(int(n))])   # seyrek ates citirtisi
S['harla'] = lambda d=1.2, **k: (lambda t: lp(rng.standard_normal(len(t)), 240, 3) * 3 * np.sin(np.pi * np.clip(t / float(d), 0, 1)) ** 1.4 * (.8 + .2 * np.sin(2 * np.pi * 9 * t)))(T(float(d)))   # alev kabarir: yalniz 240 Hz alti
S['kagit'] = lambda **k: ust(*[(bp(rng.standard_normal(int(.07 * SR)), 500, 1900) * np.sin(np.pi * np.arange(int(.07 * SR)) / (.07 * SR)) ** 2, .30 + .25 * rng.random(), o) for o in (0, .06, .13, .21)])
S['tugla'] = lambda n=5, ara=.16, **k: ust(*[(ust((ton(170 + 60 * rng.random(), 70, .20, .04), 1, 0), (tik(.05, .012, 1100), .9, 0)), .6 + .4 * rng.random(), i * float(ara) + rng.random() * .05) for i in range(int(n))])
S['sikke'] = lambda n=4, **k: ust(*[(metal((1620 + 200 * rng.random(), 2480, 3350), .05, .25), .4 + .3 * rng.random(), i * .055 + rng.random() * .02) for i in range(int(n))])
S['perde'] = lambda **k: ust((S['kumas'](), 1, 0), (S['kumas'](), .8, .14), *[(ton(1250 + 90 * i, 1240 + 90 * i, .06, .012), .16, .03 + i * .045) for i in range(6)])
S['makas'] = lambda **k: ust((metal((1350, 2100), .03, .12), .6, 0), (ton(500, 420, .05, .010), .5, .015), (metal((1500, 2300), .025, .1), .45, .13), (ton(520, 420, .05, .010), .45, .145))
S['yontu'] = lambda n=3, ara=.13, **k: ust(*[(S['tok'](f=620 + 60 * i), .8, i * float(ara)) for i in range(int(n))])
S['kavur'] = lambda d=1., **k: ust(*[(ton(700 + 500 * rng.random(), 520, .03, .006), .3 + .3 * rng.random(), float(d) * rng.random()) for i in range(int(float(d) * 34))])
S['oksur'] = lambda **k: ust((bp(tik(.10, .03, 1500), 250, 1300), 1, 0), (ton(230, 150, .10, .03, .01), .4, 0), (bp(tik(.09, .025, 1500), 250, 1300), .7, .16))
S['yudum'] = lambda n=2, **k: ust(*[(S['yutkun'](), .8, i * .42) for i in range(int(n))])
def geri(d=.92, **k):                                                                                                    # geri sarma: ters dokulme + yukselen ton
    d = float(d); x = S['dok'](d=d)[::-1]; t = T(d); return ust((x, .8, 0), (np.sin(2 * np.pi * np.cumsum(180 + 420 * (t / d) ** 2) / SR) * np.sin(np.pi * t / d) ** 1.5, .35, 0))
S['geri'] = geri
# ── kanca vuruslari: derin govde + kisa tok ses. Hisirti yok ──
S['carp'] = lambda **k: ust((ton(168, 40, .60, .13), 1, 0), (ton(72, 34, .95, .30), .75, 0), (tik(.06, .012, 1100), .8, 0), (ton(330, 190, .08, .018), .35, 0))
def cak(**k):                                                                                                            # ad cakilir: iki vuruslu davul + kisa, koyu re-la akoru
    t = T(1.1); ak = lp(sum(np.sin(2 * np.pi * f * h * t + h) / h ** 1.1 for f in (73.4, 110., 146.8) for h in range(1, 7)), 1100) * np.minimum(1, t / .004) * np.exp(-t / .26)
    return ust((S['carp'](), 1.25, 0), (ak / np.abs(ak).max(), .55, 0), (ton(120, 60, .2, .04), .35, .11))
S['cak'] = cak
S['teber'] = lambda **k: ust((S['carp'](), 1, 0), (ton(520, 300, .10, .016), .7, 0), (tik(.05, .008, 2600), 1.0, 0), (metal((410, 705, 1130), .10, .5), .5, .004), *[(tik(.03, .004, 2200), .5 - .06 * i, .03 + .035 * i) for i in range(5)])
S['cizme'] = lambda **k: ust((ton(118, 48, .30, .06), 1, 0), (tik(.06, .014, 800), .9, 0), (ton(240, 150, .06, .012), .4, 0))
S['kapicarp'] = lambda **k: ust((S['carp'](), 1, 0), (S['tok'](f=250), .8, 0), (S['tok'](f=190), .5, .10), (metal((330, 590, 940), .06, .3), .35, .02), (S['tok'](f=170), .25, .19))
S['zincir'] = lambda **k: ust(*[(metal((900 + 160 * rng.random(), 1480, 2130), .035, .16), .8 - .11 * i, i * .045 + rng.random() * .012) for i in range(6)])
def kabar(d=.30, **k):                                                                                                   # vurustan once yukselen ton (hisirti degil)
    d = float(d); t = T(d); f = 70 + 170 * (t / d) ** 2; p = 2 * np.pi * np.cumsum(f) / SR; return (np.sin(p) + .4 * np.sin(2 * p)) * (t / d) ** 2 * np.clip((d - t) / .012, 0, 1)
S['kabar'] = kabar
if __name__ == '__main__':
    N = int(DUR * SR); L = np.zeros(N); R = np.zeros(N); n = 0
    for ln in open('efekt_listesi.txt', encoding='utf-8-sig'):
        ln = ln.split('#')[0].split()
        if not ln: continue
        t, ad = float(ln[0]), ln[1]
        if ad not in S: sys.exit('HATA: efekt_listesi.txt içindeki "%s" diye bir ses yok. Var olanlar: %s' % (ad, ', '.join(sorted(S))))
        o = dict(q.split('=') for q in ln[2:]); g, pan = float(o.pop('g', 1)), float(o.pop('pan', 0)); o = {a: float(b) for a, b in o.items()}
        x = S[ad](**o); x = x / max(1e-9, np.abs(x).max()) * .5 * g; i = int(t * SR); x = x[:N - i]; L[i:i + len(x)] += x * np.sqrt((1 - pan) / 2) * 1.414; R[i:i + len(x)] += x * np.sqrt((1 + pan) / 2) * 1.414; n += 1
    def oda(x):
        y = np.zeros_like(x)
        for d_, g in ((.023, .16), (.041, .12), (.067, .08), (.109, .05)): i = int(d_ * SR); y[i:] += x[:-i] * g
        return x + lp(y, 2200)
    y = np.clip(np.stack([oda(L), oda(R)], 1), -1, 1); o = wave.open('efekt.wav', 'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((y * 32767).astype(np.int16).tobytes()); o.close(); print('→ efekt.wav  (%d efekt)' % n)
