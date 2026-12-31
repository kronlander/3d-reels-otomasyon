"""Filmin kendi müziği: numpy ile üretilir, hazır örnek yok. Telli saz (Karplus-Strong ud ve kanun), bendir, ney benzeri sade ton, sıcak dem. Hışırtı yok.
    python filmler/kahveci/ses/muzik.py   →  muzik.wav (48 kHz, stereo)
Saniyeler bu filmin okumasına göre elle yazıldı (filmin bölümleri 1–7). Yeni film için filmler/_sablon/ses/ses_yap.py ile başlayın: orada saniyeler kelimelerden hesaplanır."""
import os, sys
for a in (sys.stdout, sys.stderr): a.reconfigure(encoding='utf-8')
try:
    import numpy as np
    from scipy.signal import lfilter, butter, sosfilt
except ImportError: sys.exit('HATA: numpy ve scipy kurulu değil. Paketin ana klasöründe bir kez çalıştırın:\n  python -m pip install -r requirements.txt')
import wave
os.chdir(os.path.dirname(os.path.abspath(__file__)))          # bütün dosyalar bu klasörde
SR = 48000; DUR = 91.1; N = int((DUR + 1) * SR); L = np.zeros(N); R = np.zeros(N); rng = np.random.default_rng(1633)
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
def ud(n, d=1.8, p=1900): x = tel(n, d, p, .9955); y = tel(n, d, p * .8, .995); k = int(.006 * SR); y = np.concatenate([np.zeros(k), y])[:len(x)]; return x * .75 + y * .4
def kanun(n, d=1.3): return tel(n, d, 3600, .9972) * .8
def ney(n, d, a0=.22, kay=0.):                     # nefes gurultusu yok: yalniz sinusler + titresim
    f = hz(n); m = int(d * SR); t = np.arange(m) / SR; v = 1 + .006 * np.sin(2 * np.pi * 5.1 * t) * np.clip((t - .35) / .5, 0, 1); f = f * v * 2 ** (-kay * np.exp(-t / .09) / 12); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + .42 * np.sin(2 * ph + .4) + .16 * np.sin(3 * ph + 1) + .05 * np.sin(4 * ph)) * np.clip(t / a0, 0, 1) ** 1.3 * np.clip((d - t) / .3, 0, 1) ** 1.4 * .5
def ezgi(L_, calgi, g, pan=0., **k):               # [(sn, nota, [sure])…]
    for q in L_: put(q[0], calgi(q[1], *q[2:], **k), g, pan)
def vuruslar(t0, t1, adim, kalip, g): davul(t0, t1, adim, kalip, g)
GEN = 0.850                                         # 15. saniyeden sonraki tepe
HALKA = ['A4', 'Bb4', 'F#4', 'G4', 'D4']             # yuzugun ezgisi: 25.1'de parlak, 75'te agir, 76.2'de hatira, 77.1'de cozulur
# 1) kanca 0–13.1 (hicaz: D Eb F# G A Bb C)
b = .27
put(0, dem(['D2', 'A2', 'D3'], 8.2, .5, .5), .28)
dizi(.05, 7.95, b, ['D3', 'A3', 'D4', 'Eb4', 'F#4', 'Eb4', 'D4', 'A3', 'Bb3', 'A3', 'G3', 'F#3', 'G3', 'A3', 'D3', '-'], .50, parlak=2100)
vuruslar(0.05, 7.9, b, 'D-tdD-t-D-tdDtt-', .50); ezgi([(2.51, 'D5', .9), (3.85, 'Eb5', .5), (4.35, 'D5', .5)], kanun, .26, .3)
put(8.01, dem(['D2', 'Eb3'], 2.9, .15, .25, 480), .34); put(8.97, dem(['A2', 'D3'], 4.1, 1.3, .12, 560), .30)      # kapi: yalniz dem, tiklar efektte
for t in (9.0, 9.7, 10.25): put(t, kos(46, .22), .42)
put(10.79, kos(40, .8), .95); ezgi([(10.79, 'D3', 2.4), (11.45, 'Eb3', 2.), (12.35, 'D3', 2.)], ud, .5); ezgi([(11.7, 'A3', 1.35)], ney, .13, -.2)
# 13.11 geri sarma: ayni muzik tersten (asagida eklenir)
# 2) ayni yil 14.09–32.4 (ussak/rast havasi, oyunbaz)
p = .25; P1 = ['D4', 'E4', 'F4', 'G4', 'A4', '-', 'G4', 'F4', 'E4', 'F4', 'G4', '-', 'E4', '-', 'D4', '-']; P2 = ['A4', '-', 'C5', 'Bb4', 'A4', 'G4', 'F4', 'G4', 'E4', 'F4', 'D4', '-', 'C4', 'E4', 'D4', '-']
dizi(14.09, 24.9, p, P1 + P2, .42, -.2, .8, parlak=3300); dizi(14.09, 24.9, p * 4, ['D3', 'A2', 'G2', 'D3', 'F3', 'C3', 'G2', 'A2'], .46, .15, 1.4)
vuruslar(15.80, 23.8, p, 'd-t-t-d-t-t-dtt-', .36); put(22.58, kos(58, .3), .55); vuruslar(23.92, 25.0, p * .5, 'D-ttD-t-', .42)
put(25.0, dem(['D3', 'A3'], 2.9, .3, .6), .22); ezgi([(25.12 + i * .30, n, 1.6) for i, n in enumerate(HALKA)], kanun, .50, .12); ezgi([(25.12 + i * .30 + .15, n, 1.2) for i, n in enumerate(HALKA)], kanun, .15, -.4)
dizi(27.72, 31.2, .29, ['D3', 'F3', 'A3', 'F3', 'G3', 'Bb3', 'A3', 'F3'], .44, -.1, 1.2); dizi(28.76, 31.2, .58, ['A4', 'F4', 'G4', 'E4'], .24, .3, .8, parlak=3300)
put(31.30, kos(50, .4), .6); put(31.30, dem(['D2', 'A2', 'D3'], 1.5, .1, .7), .34); ezgi([(31.32, 'D3', 1.6), (31.62, 'A3', 1.4)], ud, .5)
# 3) yasak 32.4–51.9
put(32.42, dem(['D2', 'A2', 'D3', 'F#3'], 1.7, .5, .4), .32); ezgi([(32.42, 'D3'), (32.95, 'A3'), (33.2, 'D4')], ud, .48)
vuruslar(33.70, 36.6, .165, 'D-dtD-dtD-dtDddt', .55); dizi(33.70, 36.6, .165, ['D3', 'D4', 'Eb4', 'D4', 'F#4', 'D4', 'Eb4', 'A3'], .44); put(33.7, dem(['D2', 'A2', 'Eb3'], 3.05, .6, .15), .34)
put(36.69, dem(['D3', 'A3'], 1.6, .4, .5, 520), .22); ezgi([(36.75, 'A4', 1.35, .18, 1.)], ney, .20, -.1)
dizi(38.15, 42.5, p, ['D3', '-', 'A3', '-', 'F3', '-', 'A3', '-', 'Bb3', 'A3', 'G3', 'F3', 'E3', '-', 'A2', '-'], .48, -.1, .5); put(39.28, kos(56, .3), .6); vuruslar(40.29, 42.5, p, 'd-t-t-t-', .28)
put(42.65, kos(42, .6), .85); put(43.16, kos(42, .6), .8); put(42.65, dem(['D2', 'A2', 'Eb3'], 2.4, .05, .3), .34); dizi(43.67, 44.85, .16, ['D3', 'Eb3', 'D3', 'C3'], .42)
put(44.93, dem(['D2', 'Eb2', 'A2'], 1.55, .4, .03, 420), .42); [put(t, kos(46, .2), .46) for t in (45.0, 45.55, 46.0)]
vuruslar(47.09, 48.85, .15, 'DtdDtdDD', .56); dizi(47.09, 48.85, .15, ['D3', 'Eb4', 'D4', 'C4', 'Bb3', 'A3', 'G3', 'F#3'], .42); put(47.09, dem(['D2', 'A2'], 1.8, .1, .2), .32)
dizi(48.98, 51.8, .21, ['D4', '-', 'F4', 'E4', '-', 'C#4', 'D4', '-', '-', 'G4', '-', 'F#4', 'G4', '-'], .46, -.15, .5, parlak=3300); vuruslar(48.98, 51.8, .21, 'd--t--d-t--t-t', .34)
# 4) tiklim tiklim 51.9–60.8: 9/8 aksak (2+2+2+3)
q = .148; A9 = ['D4', '-', 'F#4', 'G4', 'A4', '-', 'G4', 'F#4', 'Eb4', 'F#4', '-', 'G4', 'A4', 'Bb4', 'A4', 'G4', 'F#4', 'D4']
dizi(51.91, 60.65, q, A9, .44, -.2, .6, vurgu=(1, .5, .85, .5, .85, .5, .95, .5, .6), parlak=3500); dizi(51.91, 60.65, q * 9 / 3, ['D3', 'A2', 'D3', 'G2', 'A2', 'D3'], .42, .15, .8); vuruslar(51.91, 57.6, q, 'D-t-t-Dtt', .46); vuruslar(57.66, 60.65, q, 'd-t-t-dtt', .32)
# 5) rivayet 60.8–70: gece, ney
put(60.80, kos(41, .7), .9); put(60.80, dem(['D2', 'A2', 'D3'], 5.1, .5, .4, 560), .36); ezgi([(60.95, 'D4', 1.1, .25, 1.), (61.95, 'Eb4', .55, .1), (62.42, 'F#4', .75, .12), (63.1, 'Eb4', .5, .1), (63.55, 'D4', 1.3, .15)], ney, .21, -.1)
ezgi([(61.0, 'D3'), (62.34, 'A2'), (63.1, 'D3'), (63.7, 'Eb3')], ud, .46)
put(65.70, dem(['D2', 'Eb3', 'A2'], 4.4, .7, .4, 440), .36); t = 65.74
while t < 69.7: put(t, kos(46, .17), .40); put(t + .21, kos(42, .14), .24); t += .92
ezgi([(66.0, 'Eb3', 2.), (67.06, 'D3', 2.), (68.25, 'C3', 2.)], ud, .40)
# 6) el 70–74.9: az tel, yukselen dem, yuzukten hemen once susar
put(69.97, dem(['D3', 'A3'], 2.7, .5, .6), .22); ezgi([(70.0, 'D3', 1.6), (70.5, 'F#3', 1.4), (71.25, 'G3', 1.6), (71.8, 'A3', 1.4)], ud, .44)
put(72.39, dem(['D2', 'A2'], 1.95, .5, .08, 480), .40); put(72.9, dem(['Eb3', 'Bb3'], 1.44, 1.2, .06, 620), .20); t = 72.45; ar = .74
while t < 74.2: put(t, kos(48, .15), .40); t += ar; ar *= .86
# 74.34–75.0 tam sessizlik
ezgi([(75.02, 'D2', 2.6)], ud, .5); put(75.02, kos(38, .9), .85); put(75.0, dem(['D2', 'A2', 'D3'], 1.4, .06, .4, 600), .36); ezgi([(75.12 + i * .24, n, 1.7) for i, n in enumerate(['A3', 'Bb3', 'F#3', 'G3'])], ud, .52)
ezgi([(76.22 + i * .19, n, 1.4) for i, n in enumerate(HALKA)], kanun, .44, .2)                                    # hatira
put(77.14, dem(['D2', 'A2', 'D3', 'F#3', 'A3'], 4.6, .25, 1.2, 760), .40); put(77.23, kos(44, .6), .7); ezgi([(77.23, 'D4', 2.2), (77.23, 'D3', 2.4)], ud, .55)
ezgi([(78.5, 'F#4', .8, .2, 1.), (79.2, 'G4', .6, .1), (79.72, 'A4', 1.5, .12)], ney, .19, -.15); ezgi([(78.5, 'G2'), (79.5, 'A2'), (80.6, 'D3')], ud, .44)
# 7) kapida 81.4–91.1
put(81.39, dem(['D3', 'A3'], 3.6, .6, .8, 560), .24); ezgi([(81.42, 'A3'), (82.4, 'F#3'), (83.0, 'G3'), (83.62, 'D3', 2.4)], ud, .46); put(83.62, kos(44, .5), .5)
put(84.90, dem(['D2', 'A2', 'D3'], 6.1, .8, 1.4, 560), .34); ezgi([(84.95, 'D3'), (85.4, 'A3'), (87.5, 'Bb3'), (87.95, 'A3'), (88.35, 'F#3'), (88.72, 'G3', 2.4)], ud, .46); ezgi([(88.7, 'A4', 2.1, .4, 1.)], ney, .16, -.1); ezgi([(90.0, 'Eb4', 1.1)], kanun, .20, .2)
# kanca vuruslari: buyuk davul, goruntudeki darbelerle ayni anda + arada itici bendir
for q, g_ in ((0., .7), (.76, 1.1), (1.70, .6), (1.93, .8), (2.24, 1.1), (2.72, .7), (3.48, 1.), (4.70, .7), (5.54, .95), (7.42, .6), (9.12, 1.15), (10.32, .8), (10.62, .9), (11.86, 1.2), (12.34, .8)): put(q, kos(44, .40), g_ * .9)
vuruslar(2.51, 7.9, .135, 'd-tt-t-tdt-t-ttt', .22); put(.76, dem(['D2', 'A2', 'D3', 'F#3'], 1.6, .01, .8, 900), .42); put(11.86, dem(['D2', 'A2', 'Eb3', 'A3'], 1.2, .01, .5, 900), .46); put(9.12, dem(['D2', 'Eb3'], 1.6, .01, .8, 700), .36)
# oda: kisa, koyu yanki
def oda(x):
    y = np.zeros_like(x)
    for d_, g in ((.031, .30), (.047, .24), (.071, .19), (.113, .14), (.167, .10), (.241, .07)): i = int(d_ * SR); y[i:] += x[:-i] * g
    return x + lp(y, 2400) * .8
L, R = oda(L), oda(R)
sil = np.ones(N); r = int(.05 * SR)
for a, z in ((74.36, 74.98), (46.50, 47.05), (13.02, 14.07)): a, z = int(a * SR), int(z * SR); sil[a:z] = 0; sil[a - r:a] = np.linspace(1, 0, r)
L *= sil; R *= sil
g0, g1 = int(11.0 * SR), int(11.92 * SR); zz = np.sin(np.pi * np.linspace(0, 1, g1 - g0)) ** .5; hh = int(13.11 * SR)      # geri sarma: 11.0–11.92 tersten, giderek tizlesir
idx = (np.linspace(0, 1, g1 - g0) ** 1.25 * (g1 - g0 - 1)).astype(int)
for X in (L, R): X[hh:hh + g1 - g0] += lp(X[int(2.6 * SR):int(2.6 * SR) + g1 - g0][::-1][idx], 3000) * zz * .8
k15 = int(15 * SR); m = max(np.abs(L[k15:]).max(), np.abs(R[k15:]).max()); y = np.stack([L, R], 1)[:int(DUR * SR)] / m * GEN; b_ = np.abs(y) > .75; y[b_] = np.sign(y[b_]) * (.75 + .20 * np.tanh((np.abs(y[b_]) - .75) / .20));   # kanca vuruslari yumusak sinirlanir
f = int(.35 * SR); y[-f:] *= np.linspace(1, 0, f)[:, None]
o = wave.open('muzik.wav', 'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((y * 32767).astype(np.int16).tobytes()); o.close()
print('→ muzik.wav')
