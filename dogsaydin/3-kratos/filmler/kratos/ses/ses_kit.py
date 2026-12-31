"""Müzik ve efektlerin ortak parçaları: süzgeçler, çalgılar (hepsi numpy sentezi, hazır örnek yok), oda yankısı, film zamanları.
Zamanlar elle yazılmaz: K('k4', f) çekim içi kareyi, S('k4', 3, 'öldür') söylenen kelimeyi saniyeye çevirir (kr/zaman.py).
Hışırtı yok: gürültü yalnız kısa vuruş başlarında ve 500 Hz altında kullanılır."""
import os, sys, wave
import numpy as np
from scipy.signal import butter, sosfilt, lfilter, fftconvolve
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); sys.path.insert(0, R)          # filmler/<film>/
for _a in (sys.stdout, sys.stderr):
    _a.reconfigure(encoding='utf-8')
from kr.zaman import START, LEN, N as KARE, FPS, at, LINE
SR = 48000; DUR = KARE / FPS; NN = int(round(DUR * SR))
K = lambda shot, f=0: (START[shot] + f) / FPS
S = lambda shot, li, w, edge='start': K(shot, at(shot, li, w, edge))
SON = lambda shot: K(shot, LEN[shot])
NOTA = {'C': 0, 'C#': 1, 'D': 2, 'Eb': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'Ab': 8, 'A': 9, 'Bb': 10, 'B': 11}
hz = lambda n: 440 * 2 ** ((NOTA[n[:-1]] + 12 * (int(n[-1]) + 1) - 69) / 12) if isinstance(n, str) else float(n)
sn = lambda d: np.arange(int(d * SR)) / SR


def lp(x, f, o=2): return sosfilt(butter(o, f / (SR / 2), output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f / (SR / 2), 'high', output='sos'), x)
def bp(x, a, b): return sosfilt(butter(2, (a / (SR / 2), b / (SR / 2)), 'band', output='sos'), x)


class Iz:
    """stereo iz: put(saniye, ses, seviye, pan)"""
    def __init__(self): self.y = np.zeros((NN + 4 * SR, 2))
    def put(self, t, x, g=1., pan=0.):
        i = int(round(t * SR))
        if i < 0: x = x[-i:]; i = 0
        x = x[:len(self.y) - i]; self.y[i:i + len(x), 0] += x * g * np.sqrt((1 - pan) / 2); self.y[i:i + len(x), 1] += x * g * np.sqrt((1 + pan) / 2)


def yanki(y, sure=1.9, koyu=2600, on=.018, islak=.25, seed=5):
    """büyük taş salon: koyu, üstel sönen iki ayrı kuyruk (sol/sağ)"""
    r = np.random.default_rng(seed); t = sn(sure); z = np.zeros_like(y); k = int(on * SR)
    for c in (0, 1):
        ir = hp(lp(r.standard_normal(len(t)), koyu), 140) * np.exp(-t * 6.9 / sure) * np.clip(t / .012, 0, 1); ir /= np.sqrt((ir ** 2).sum())
        w = fftconvolve(y[:, c], ir)[:len(y)]; z[k:, c] = w[:-k]
    return y + z * islak


def yaz(p, y):
    o = wave.open(p, 'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()); o.close()


# ------------------------------------------------------------------ çalgılar
_rng = np.random.default_rng(300)
_C = {}
def _onbellek(f):
    def g(*a, **k):
        key = (f.__name__, tuple(tuple(q) if isinstance(q, list) else q for q in a), tuple(sorted(k.items())))
        if key not in _C: _C[key] = f(*a, **k)
        return _C[key]
    return g


def zarf(d, a, r): t = sn(d); return np.clip(t / a, 0, 1) ** 1.4 * np.clip((d - t) / r, 0, 1) ** 1.4


UNLU = dict(u=((300, 90, 1.), (700, 130, .10)), o=((420, 110, 1.), (820, 150, .38), (2500, 300, .035)), a=((680, 140, 1.), (1090, 170, .55), (2500, 320, .09)))
@_onbellek
def koro(notalar, d, unlu='o', a=.35, r=.6, ses=5):
    """erkek koro: her nota için birkaç hafif akortsuz ses, gecikmeli titreşim, ünlü biçimleri. Nefes gürültüsü yok."""
    t = sn(d); y = np.zeros(len(t))
    for n in notalar:
        f0 = hz(n)
        for v in range(ses):
            vib = 1 + .0055 * np.sin(2 * np.pi * _rng.uniform(4.5, 5.7) * t + _rng.uniform(0, 6.28)) * np.clip((t - .25) / .6, 0, 1) + .0015 * np.sin(2 * np.pi * _rng.uniform(.4, 1.1) * t + _rng.uniform(0, 6.28))
            ph = 2 * np.pi * np.cumsum(f0 * 2 ** (_rng.normal(0, 7) / 1200) * vib) / SR + _rng.uniform(0, 6.28); z = np.zeros(len(t))
            for h in range(1, int(min(24, 3200 / f0)) + 1):
                fh = f0 * h; g = sum(A * np.exp(-.5 * ((fh - F) / (B * 1.4)) ** 2) for F, B, A in UNLU[unlu]) + .05 / h
                z += g * h ** -.35 * np.sin(h * ph + _rng.uniform(0, 6.28))
            i = int(_rng.uniform(0, .03) * SR); y[i:] += z[:len(z) - i] if i else z
    return y / (len(notalar) * ses) ** .75 * zarf(d, a, r)


@_onbellek
def yay_kisa(n, d=.24, parlak=1500):
    """kısa, sert yaylı (viyolonsel/bas): testere dişi, hızla kararan ton"""
    f = hz(n); t = sn(d); y = np.zeros(len(t))
    for c in (-6, 5, 0):
        ph = 2 * np.pi * f * 2 ** (c / 1200) * t + _rng.uniform(0, 6.28)
        for h in range(1, int(min(18, 3600 / f)) + 1): y += np.sin(h * ph) / h * np.exp(-t * (3 + h * 1.6))
    return lp(y, parlak) * np.minimum(1, t / .010) * np.clip((d - t) / .05, 0, 1) * .4


@_onbellek
def yay_uzun(notalar, d, a=.5, r=.6, parlak=1100):
    t = sn(d); y = np.zeros(len(t))
    for n in notalar:
        f = hz(n)
        for c in (-8, -2, 7):
            ph = 2 * np.pi * np.cumsum(f * 2 ** (c / 1200) * (1 + .003 * np.sin(2 * np.pi * _rng.uniform(4.6, 5.6) * t + _rng.uniform(0, 6)))) / SR
            for h in range(1, int(min(16, 3000 / f)) + 1): y += np.sin(h * ph + h) / h ** 1.15
    return lp(y, parlak) * zarf(d, a, r) / (3 * len(notalar)) ** .8


@_onbellek
def korno(n, d, a=.09, r=.25, g=1.):
    """bakır nefesli: yükseldikçe parlar"""
    f = hz(n); t = sn(d); e = zarf(d, a, r); y = np.zeros(len(t))
    for c in (-4, 4):
        ph = 2 * np.pi * np.cumsum(f * 2 ** (c / 1200) * (1 + .003 * np.sin(2 * np.pi * 5 * t) * np.clip((t - .3) / .4, 0, 1))) / SR
        for h in range(1, int(min(14, 3000 / f)) + 1): y += np.sin(h * ph) * np.exp(-(h - 1) * (.95 - .55 * e * g))
    return y * e * .5


@_onbellek
def kemence(n, d, a=.16, r=.3, kay=0.):
    """kuzeyin yaylı teli: tek, boğuk, hafif titreyen"""
    f = hz(n); t = sn(d); q = f * 2 ** (-kay * np.exp(-t / .07) / 12) * (1 + .0045 * np.sin(2 * np.pi * 5.0 * t) * np.clip((t - .3) / .5, 0, 1)); ph = 2 * np.pi * np.cumsum(q) / SR; y = np.zeros(len(t))
    for h in range(1, int(min(22, 3400 / f)) + 1):
        fh = f * h; y += np.sin(h * ph + h * h * .3) / h ** .75 * (.25 + np.exp(-.5 * ((fh - 480) / 230) ** 2) + .55 * np.exp(-.5 * ((fh - 1250) / 330) ** 2) + .18 * np.exp(-.5 * ((fh - 2400) / 400) ** 2))
    return y * zarf(d, a, r) * (1 + .07 * np.sin(2 * np.pi * 3.1 * t)) * .42


@_onbellek
def lir(n, d=1.8, parlak=2400, sus=.9965):
    """mızraplı bağırsak tel (Karplus-Strong)"""
    f = hz(n); P = SR / f; Pi = int(P); fr = P - Pi; m = int(d * SR); e = np.zeros(m); b = lp(_rng.standard_normal(Pi + 1), parlak); e[:Pi + 1] = b / np.abs(b).max()
    a = np.zeros(Pi + 2); a[0] = 1; a[Pi] = -sus * (1 - fr); a[Pi + 1] = -sus * fr
    y = lfilter([.5, .5], [1], lfilter([1], a, e)); t = np.arange(m) / SR; return hp(lp(y, 4000), 90) * np.minimum(1, (d - t) / .12) * np.exp(-t / (d * .5)) * 1.5


@_onbellek
def taiko(f=56, tau=.34, sert=1.):
    """büyük savaş davulu: kayan gövde, ikinci mod, kısa ve koyu tokmak"""
    t = sn(1.6); fr = f * (1 + 1.3 * np.exp(-t / .022)); ph = 2 * np.pi * np.cumsum(fr) / SR
    return np.sin(ph) * np.exp(-t / tau) + .38 * np.sin(1.59 * ph) * np.exp(-t / (tau * .4)) + .20 * np.sin(2.3 * ph) * np.exp(-t / (tau * .22)) + .55 * sert * lp(_rng.standard_normal(len(t)), 520) * np.exp(-t / .016)


@_onbellek
def deri(f=170, tau=.045):
    """çerçeveli küçük davul"""
    t = sn(.3); return np.sin(2 * np.pi * f * t * (1 + .15 * np.exp(-t / .01))) * np.exp(-t / tau) + .4 * np.sin(2 * np.pi * f * 1.7 * t) * np.exp(-t / (tau * .5)) + .35 * lp(_rng.standard_normal(len(t)), 1100) * np.exp(-t / .010)


@_onbellek
def bum(f0=78, f1=30, d=2.2, tau=.7):
    t = sn(d); f = f1 + (f0 - f1) * np.exp(-t / .12); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / tau) * np.minimum(1, t / .003) + .4 * lp(_rng.standard_normal(len(t)), 200) * np.exp(-t / .04)
