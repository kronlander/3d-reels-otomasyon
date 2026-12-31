"""Bu filmin müziği. Her nota burada numpy ile üretilir, hazır kayıt yoktur: telli saz, alçak davul, sıcak dem sesi.

    python filmler/alparslan/ses/muzik.py      yazar: filmler/alparslan/ses/muzik.wav (48 kHz, stereo)

Bölümlerin saniyeleri bu filmin kesmelerine göre elle yazıldı. Yeni film için filmler/_sablon/ses/ses_yap.py daha kolaydır:
orada her şey kelimelere bağlıdır ve müzik filmin süresine kendiliğinden uyar."""
import os, sys, wave
for akis in (sys.stdout, sys.stderr): akis.reconfigure(encoding='utf-8')
os.chdir(os.path.dirname(os.path.abspath(__file__)))
try: import numpy as np; from scipy.signal import lfilter, butter, sosfilt
except ImportError: sys.exit('HATA: numpy ve scipy gerekli. Kurmak için:  python -m pip install numpy scipy')
SR = 48000; DUR = 90.2; N = int((DUR + 1) * SR); L = np.zeros(N); R = np.zeros(N); rng = np.random.default_rng(1071)
NOTE = {'C': 0, 'C#': 1, 'Db': 1, 'D': 2, 'Eb': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'Ab': 8, 'A': 9, 'Bb': 10, 'B': 11}
hz = lambda n: 440 * 2 ** ((NOTE[n[:-1]] + 12 * (int(n[-1]) + 1) - 69) / 12)
def put(t, x, g=1., pan=0.):
    i = int(t * SR)
    if i >= N or i < 0: return
    x = x[:N - i]; L[i:i + len(x)] += x * g * np.sqrt((1 - pan) / 2); R[i:i + len(x)] += x * g * np.sqrt((1 + pan) / 2)
def lp(x, f, o=2): return sosfilt(butter(o, f / (SR / 2), output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f / (SR / 2), 'high', output='sos'), x)
def tel(n, d=1.6, parlak=2600, sus=.996):       # mizrapli tel (kopuz/tambur)
    f = hz(n); P = SR / f; Pi = int(P); fr = P - Pi; m = int(d * SR); e = np.zeros(m); b = lp(rng.standard_normal(Pi + 1), parlak); e[:Pi + 1] = b / np.abs(b).max()
    a = np.zeros(Pi + 2); a[0] = 1; a[Pi] = -sus * (1 - fr) * 1.; a[Pi + 1] = -sus * fr
    y = lfilter([1], a, e); y = lfilter([.5, .5], [1], y); t = np.arange(m) / SR
    return hp(lp(y, 4200), 90) * np.minimum(1, (d - t) / .12) * np.exp(-t / (d * .55)) * 1.5
def kos(f=62, tau=.28, g=.72):                    # buyuk davul
    m = int(.9 * SR); t = np.arange(m) / SR; fr = f * (1 + 1.1 * np.exp(-t / .025)); return g * (np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / tau) + .25 * lp(rng.standard_normal(m), 420) * np.exp(-t / .03))
def tek(f=205, g=1.):                            # def/bendir kenari
    m = int(.22 * SR); t = np.arange(m) / SR; return g * (np.sin(2 * np.pi * f * t) * np.exp(-t / .035) + .5 * np.sin(2 * np.pi * f * 1.6 * t) * np.exp(-t / .02) + .35 * lp(rng.standard_normal(m), 1500) * np.exp(-t / .012))
def dem(notes, d, a0=.8, r0=.9, fc=700):         # sicak dem (kaval/yayli arasi, yalniz sinus katmanlari)
    m = int(d * SR); t = np.arange(m) / SR; x = np.zeros(m)
    for n in notes:
        f = hz(n)
        for dt in (-.0016, .0013): x += np.sin(2 * np.pi * f * (1 + dt) * t + rng.random() * 6) + .35 * np.sin(4 * np.pi * f * (1 + dt) * t + 1) + .12 * np.sin(6 * np.pi * f * t)
    return .42 * lp(x, fc) / len(notes) * np.clip(t / a0, 0, 1) ** 1.5 * np.clip((d - t) / r0, 0, 1) ** 1.5
def dizi(t0, t1, adim, notalar, g, pan=-.25, d=1.1, vurgu=(1, .55, .7, .55), **k):
    i = 0; t = t0
    while t < t1 - .05:
        n = notalar[i % len(notalar)]
        if n != '-': put(t + rng.normal(0, .003), tel(n, d, **k), g * vurgu[i % len(vurgu)], pan)
        i += 1; t += adim
def davul(t0, t1, adim, kalip, g):
    i = 0; t = t0
    while t < t1 - .05:
        c = kalip[i % len(kalip)]
        if c == 'D': put(t, kos(), g)
        elif c == 'd': put(t, kos(74, .16), g * .6)
        elif c == 't': put(t, tek(), g * .32, .25)
        i += 1; t += adim
# 1) kanca 0–12.84: gergin yuruyus; ok saplaninca susar
b = .30
put(0, dem(['D2', 'A2', 'D3'], 8.0), .30); put(7.6, dem(['D2', 'Eb3', 'A2'], 5.25, 1.2, .15), .32)
dizi(0, 7.6, b, ['D3', 'A3', 'D4', 'A3', 'Eb4', 'D4', 'A3', 'Bb3', 'D3', 'A3', 'F4', 'Eb4', 'D4', 'Bb3', 'A3', 'G3'], .50)
davul(0, 7.6, b, 'D-t-Dtt-D-t-dDt-', .55)
for k, t in enumerate(np.arange(7.63, 10.7, .62)): put(t, kos(52, .35), .5)
put(9.47, kos(44, .6), .8)
dizi(7.63, 10.7, .62, ['D3', '-', 'Eb3', '-', 'D3'], .45, d=1.8)
for t in (10.9, 11.62, 12.2): put(t, kos(46, .2), .34)
# 2) cocukluk 14.29–32.5: sicak, zipzip
p = .27; P1 = ['D4', 'F4', 'G4', 'A4', '-', 'G4', 'F4', 'D4', 'C4', 'D4', 'F4', '-', 'D4', '-', 'A3', 'C4']; P2 = ['G4', 'A4', 'C5', 'A4', '-', 'G4', 'A4', 'F4', 'G4', 'F4', 'D4', '-', 'C4', 'D4', '-', '-']
dizi(14.29, 24.4, p, P1 + P2, .46, -.2, .8, parlak=3400); dizi(14.29, 24.4, p * 4, ['D3', 'D3', 'G3', 'C3', 'D3', 'F3', 'G3', 'A3'], .42, .15, 1.4)
davul(17.12, 24.4, p, 'd-t-t-d-t-tt', .36)
put(24.5, dem(['D3', 'F3', 'A3'], 2.4, .5, .5), .24); dizi(24.55, 26.6, .54, ['A3', 'F3', 'D3', 'C3'], .42, 0, 1.5)
dizi(26.68, 30.3, p * .5 * 2, ['D3', 'D4', 'A3', 'D4', 'F3', 'D4', 'G3', 'D4'], .5); davul(26.68, 30.3, p, 'D-tdD-tt', .5)
put(30.43, dem(['D3', 'A3'], 2.1, .3, .4), .26); put(30.5, tel('A3', 1.8), .4); put(31.0, tel('F3', 1.8), .36); put(31.57, tel('D4', 1.8), .5); put(31.57, tel('D3', 1.8), .5); put(31.57, kos(58, .3), .55)
# 3) 1071
put(32.53, kos(41, .75), 1.0); put(32.53, dem(['D2', 'A2', 'Eb3'], 1.9, .05, .9), .42)
# 4) ordu 33.99–44.9
dizi(33.99, 44.8, b, ['D3', 'D3', 'A3', 'D3', 'Bb3', 'A3', 'D3', 'F3', 'D3', 'D3', 'A3', 'C4', 'Bb3', 'A3', 'F3', 'Eb3'], .48)
davul(33.99, 38.7, b, 'D-DtD-dt', .62); davul(39.89, 44.7, b, 'd-t-t-t-', .34)
put(33.99, dem(['D2', 'A2', 'D3'], 4.7, .4, .4), .34)
# 5) beyazlar 44.94–48.9: yalniz dem ve seyrek tel
put(44.94, dem(['D3', 'A3', 'D4'], 4.1, .7, .6), .34); [put(t, tel(n, 2.4, 2000), .46) for t, n in ((45.0, 'D4'), (46.0, 'C4'), (46.9, 'A3'), (47.9, 'F3'))]
# 6) hilal 48.9–51.86
davul(48.90, 50.7, .15, 'D-dtD-dt', .62); davul(50.76, 51.75, .124, 'DdDdDdDD', .66); dizi(48.90, 51.75, .15, ['D3', 'D4', 'Eb4', 'D4', 'F4', 'D4', 'Eb4', 'A3'], .42); put(48.9, dem(['D2', 'A2'], 2.95, .2, .1), .36)
# 7) esir 51.86–62.9: hafif, sonra sicak
dizi(51.9, 56.8, p, ['D4', '-', 'A3', '-', 'F4', '-', 'D4', '-', 'G4', '-', 'F4', '-', 'D4', 'C4', 'A3', '-'], .42, -.2, .7); put(53.54, kos(56, .35), .6); put(55.42, kos(56, .3), .5)
[put(t, tel(n, 2.0, 2200), .42) for t, n in ((56.9, 'D3'), (57.9, 'A3'), (59.51, 'Eb4'))]
put(60.6, dem(['D3', 'F3', 'A3', 'C4'], 2.6, .5, .7), .34); dizi(60.85, 62.8, .32, ['D4', 'F4', 'A4', 'C5', 'A4', 'G4'], .42, -.1, 1.4)
# 8) Ceyhun 62.9–68.9: buyuyen yuruyus
put(62.89, kos(50, .5), .7); dizi(63.91, 68.85, b, ['D3', 'A3', 'D4', 'F4', 'E4', 'D4', 'A3', 'G3'], .5); davul(63.91, 68.85, b, 'D-dtD-Dt', .62); put(63.6, dem(['D2', 'A2', 'D3', 'A3'], 5.4, .8, .12), .42); put(66.47, dem(['D3', 'A3', 'D4', 'F4'], 2.45, .7, .08), .3)
# 9) Yusuf 68.9–77.9: kalp atisi, incelen dem
put(68.91, dem(['D2', 'A2'], 9.0, .6, .06, 420), .40); put(73.5, dem(['Eb3'], 4.42, 1.6, .06, 500), .15)
t = 69.0; ar = 1.0
while t < 77.7: put(t, kos(48, .16), .46); put(t + .2, kos(44, .13), .28); t += ar; ar = max(.62, ar * .955)
[put(t, tel(n, 2.0, 1800), .40) for t, n in ((69.0, 'D3'), (70.7, 'Eb3'), (72.4, 'D3'), (75.1, 'A2'))]
# 77.95–78.94: tam sessizlik. 79.03 saplanma (efekt). 80.1 karanlik vurus
put(80.03, dem(['D2', 'Ab2'], 1.9, .4, .5, 380), .42); put(81.10, kos(38, .9), 1.0)
# 10) son 82.4–90.2: yalniz tel + dem
put(82.38, dem(['D3', 'F3', 'A3'], 3.9, .6, 1.0), .28); put(85.9, dem(['D2', 'A2', 'D3', 'E3'], 4.2, .8, 1.6), .34)
[put(t, tel(n, 2.8, 2200), .46) for t, n in ((82.42, 'A3'), (82.98, 'D4'), (83.6, 'F4'), (84.14, 'E4'), (84.75, 'C4'), (85.3, 'A3'), (86.05, 'D3'), (87.4, 'A3'), (88.35, 'E4'), (88.75, 'D4'))]
# oda: kisa, koyu yanki
def oda(x):
    y = np.zeros_like(x)
    for d_, g in ((.031, .30), (.047, .24), (.071, .19), (.113, .14), (.167, .10), (.241, .07)): i = int(d_ * SR); y[i:] += x[:-i] * g
    return x + lp(y, 2400) * .8
L, R = oda(L), oda(R)
sil = np.ones(N); a, z = int(77.95 * SR), int(79.0 * SR); r = int(.05 * SR); sil[a:z] = 0; sil[a - r:a] = np.linspace(1, 0, r); L *= sil; R *= sil
m = max(np.abs(L).max(), np.abs(R).max()); y = np.stack([L, R], 1)[:int(DUR * SR)] / m * .85; f = int(.35 * SR); y[-f:] *= np.linspace(1, 0, f)[:, None]
o = wave.open('muzik.wav', 'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((y * 32767).astype(np.int16).tobytes()); o.close()
print('→ muzik.wav  %.1f sn' % (len(y) / SR))
