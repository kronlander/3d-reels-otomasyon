"""Filmin sesi tek dosyada: müzik + efekt + (varsa) konuşma → ses/miks.wav        python filmler/_sablon/ses/miks.py

Her ses burada hesaplanır, hazır örnek yoktur.  Olayların saniyesi elle yazılmaz: S('k5', 3, 'kurtar') o kelimenin söylendiği andır.
Metni ya da kesmeleri değiştirince bu dosyayı da yeniden çalıştırın, yoksa ses eski zamanlarda kalır.
Konuşma: kaydınızı ses/seslendirme.wav (ya da .mp3, .m4a) adıyla koyun; müzik ve efekt konuşurken kısılır.  Kayıt yoksa yalnız müzik ve efekt karışır.
tools/film.py önce ses/miks.wav'a, o yoksa ses/miks.mp3'e bakar.  --mp3 yazarsanız mp3 de oluşur.

Kural: hışırtı, rüzgâr yatağı, savurma sesi yok; her ses tonlu ve kısa.  Çan benzeri ses en çok bir kez."""
import glob
import os
import shutil
import subprocess
import sys
import wave

import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

FILM = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(FILM)
sys.path.insert(0, FILM)
for _a in (sys.stdout, sys.stderr):
    _a.reconfigure(encoding='utf-8')
from kr.zaman import FPS, LEN, LINE, N, START, at                      # noqa: E402

SR = 48000
SURE = N / FPS
HEDEF = -14.                                                           # LUFS: YouTube'un ses düzeyi
MUZIK, EFEKT = .50, .60                                                # düzeyler; konuşma varken müzik 8 dB, efekt 3 dB daha kısılır
rng = np.random.default_rng(4)


def K(cekim, kare=0):
    """çekimin karesi → filmin saniyesi"""
    if cekim not in START:
        sys.exit('HATA: ses/miks.py "%s" çekimini arıyor ama kr/zaman.py içinde böyle bir çekim yok (var olanlar: %s).\n'
                 'muzik() ve efekt() içinde o çekimin satırlarını silin ya da yeni çekime göre değiştirin.' % (cekim, ', '.join(START)))
    return (START[cekim] + kare) / FPS


def S(cekim, satir, kelime):
    K(cekim)                                                           # çekim yoksa anlaşılır bir hata verir
    return K(cekim, at(cekim, satir, kelime))


# ---------------------------------------------------------------------------------------------------------------- parçalar
def sn(d):
    return np.arange(int(d * SR)) / SR


def lp(x, f, o=2):
    return sosfilt(butter(o, f / (SR / 2), output='sos'), x)


def hz(nota):
    """'A2' → 110.0"""
    ad = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}[nota[0]] + (1 if '#' in nota else -1 if 'b' in nota else 0)
    return 440. * 2 ** ((ad + 12 * (int(nota[-1]) + 1) - 69) / 12)


def zarf(d, a, r):
    t = sn(d)
    return np.clip(t / a, 0, 1) ** 1.3 * np.clip((d - t) / r, 0, 1) ** 1.3


def ton(f0, f1, d, tau, a=.003):
    """kayan ve sönen tek ses: vuruş, tık, düşen damla"""
    t = sn(d)
    return np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / d)) / SR) * np.minimum(1, t / a) * np.exp(-t / tau)


def tik(d, tau, f):
    """vuruşun başındaki çok kısa kırılma (süzülmüş gürültü, en çok birkaç milisaniye)"""
    t = sn(d)
    return lp(rng.standard_normal(len(t)), f) * np.minimum(1, t / .0008) * np.exp(-t / tau)


def ust(*p):
    """(ses, düzey, gecikme) parçalarını üst üste koyar"""
    y = np.zeros(max(int(o * SR) + len(x) for x, _, o in p))
    for x, g, o in p:
        i = int(o * SR)
        y[i:i + len(x)] += x * g
    return y


def yayli(notalar, d, a=.6, r=.8, koyu=900):
    """viyolonsel gibi uzun ses"""
    t = sn(d)
    y = np.zeros(len(t))
    for n in notalar:
        f = hz(n)
        for c in (-7, 0, 6):
            ph = 2 * np.pi * np.cumsum(f * 2 ** (c / 1200) * (1 + .003 * np.sin(2 * np.pi * rng.uniform(4.6, 5.4) * t + rng.uniform(0, 6)))) / SR
            for h in range(1, int(min(14, 2600 / f)) + 1):
                y += np.sin(h * ph + h) / h ** 1.2
    return lp(y, koyu) * zarf(d, a, r) / (3 * len(notalar)) ** .8


def tel(nota, d=1.6, parlak=6):
    """mızrapla çekilen yumuşak tel"""
    f, t = hz(nota), sn(d)
    return sum(np.sin(2 * np.pi * f * h * (1 + .0004 * h * h) * t) / h ** 1.2 * np.exp(-t * (2.2 + 1.5 * h)) for h in range(1, parlak + 1)) * np.minimum(1, t / .004) * .6


def davul(f=58, tau=.30):
    t = sn(1.3)
    ph = 2 * np.pi * np.cumsum(f * (1 + 1.2 * np.exp(-t / .022))) / SR
    return np.sin(ph) * np.exp(-t / tau) + .35 * np.sin(1.6 * ph) * np.exp(-t / (tau * .35)) + .4 * tik(1.3, .012, 600)


def duduk_borusu(nota, d, a=.12):
    """gemi düdüğü: iki alçak borunun birlikte titremesi"""
    t = sn(d)
    f = hz(nota)
    return lp(sum(np.sin(2 * np.pi * f * k * h * t + h) / h ** 1.1 for k in (1, 1.5, 1.007) for h in range(1, 7)), 700) * zarf(d, a, .5) * .3


class Iz:
    """stereo iz: koy(saniye, ses, düzey, yön -1..1)"""

    def __init__(self):
        self.y = np.zeros((int(SURE * SR) + 4 * SR, 2))

    def koy(self, t, x, g=1., pan=0.):
        i = int(round(t * SR))
        if i < 0:
            x, i = x[-i:], 0
        x = x[:len(self.y) - i]
        self.y[i:i + len(x), 0] += x * g * np.sqrt((1 - pan) / 2)
        self.y[i:i + len(x), 1] += x * g * np.sqrt((1 + pan) / 2)


def yanki(y, sure=1.6, koyu=2400, islak=.22):
    """taş kule: koyu, kısa yankı"""
    t = sn(sure)
    z = np.zeros_like(y)
    for c in (0, 1):
        ir = lp(np.random.default_rng(20 + c).standard_normal(len(t)), koyu) * np.exp(-t * 6.9 / sure) * np.clip(t / .012, 0, 1)
        z[:, c] = fftconvolve(y[:, c], ir / np.sqrt((ir ** 2).sum()))[:len(y)]
    return y + z * islak


# ---------------------------------------------------------------------------------------------------------------- BURASI DEĞİŞİR: müzik
def muzik():
    """la minör: alçak yaylı, çekimlerde davul, dönen huzmeyle yürüyen tel; kurtuluşta majöre açılır, bebekte ninniye döner"""
    m = Iz()
    b = [K(s) for s in LEN] + [SURE]                                          # çekimlerin başları
    son = len(LEN) - 1
    akor = [(('A1', 'E2', 'A2'), .50, 1300), (('A1', 'E2', 'C3'), .42, 1300), (('F1', 'C2', 'A2'), .34, 1300), (('D2', 'A2', 'F3'), .46, 1300), (('F2', 'C3', 'A3'), .62, 1700)]
    ninni = (('C2', 'G2', 'E3'), .26, 1700)
    for i in range(son + 1):                                                  # her çekime bir akor; çekim çoksa akorlar başa döner, son çekim hep ninni
        notalar, duzey, koyu = ninni if i == son else akor[i % len(akor)]
        m.koy(b[i] - .10, yayli(notalar, b[i + 1] - b[i] + .7, .30, .6, koyu), duzey)
        if 0 < i < son:
            m.koy(b[i], davul(56 + 3 * (i % len(akor))), .55)
    for t, g in ((S('k1', 0, 'bekçi'), .95), (S('k5', 3, 'kurtar'), 1.)):
        m.koy(t, davul(50, .42), g)
    for j, n in enumerate(('A3', 'E4', 'C4', 'E4', 'A3', 'E4', 'B3', 'E4')):              # k2: yılları sayan tel
        m.koy(K('k2') + .10 + j * LEN['k2'] / FPS / 8, tel(n), .52, -.35 + .1 * j)
    for j, n in enumerate(('D4', 'F4', 'A4', 'D5')):                                     # k4: alev büyür
        m.koy(K('k4') + .15 + j * .30, tel(n), .36 + .06 * j, .3 - .2 * j)
    t0 = S('k6', 4, 'Ama')
    for j, n in enumerate(('E5', 'G5', 'E5', 'C5', 'D5', 'E5', 'C5')):                   # k6: ninni
        if t0 + .38 * j < SURE - .3:
            m.koy(t0 + .38 * j, tel(n, 1.8, 3), .62, .2 * (-1) ** j)
    return yanki(m.y)


# ---------------------------------------------------------------------------------------------------------------- BURASI DEĞİŞİR: efektler
def efekt():
    """görüntüdeki her olayın sesi; kareler çekim dosyalarındakiyle aynı kelimelere bağlıdır"""
    e = Iz()
    gurle = ust((tik(.05, .006, 2600), .8, 0), (ton(420, 60, .22, .05), .7, 0),
                (sum(np.sin(2 * np.pi * f * sn(1.6) + f) for f in (41, 47, 55, 62)) * np.exp(-sn(1.6) / .42) * np.clip(sn(1.6) / .03, 0, 1), .30, .02))
    vurus = ust((ton(165, 40, .6, .13), 1, 0), (ton(72, 34, .95, .30), .8, 0), (tik(.06, .012, 1100), .7, 0))
    vurus2 = ust((vurus, 1, 0), (yayli(('A2', 'E3'), .9, .01, .7, 1000), .5, 0))
    dalga = ust((ton(110, 46, .9, .24, .05), .9, 0), (ton(230, 90, .5, .12, .04), .35, .02))
    citir = [ust((tik(.03, .004, 2400), .8, 0), (ton(f, f * .5, .03, .006), .5, 0)) for f in (620, 480, 820)]

    e.koy(K('k1', 2), gurle, .80, -.2)                                                    # şimşek
    e.koy(S('k1', 0, 'bekçi'), vurus2, 1.0)                                               # isim çarpar: iki satır, iki vuruş
    e.koy(S('k1', 0, 'bekçi') + 2 / FPS, vurus, .75)
    e.koy(S('k1', 0, 'doğsaydın') - .30, yayli(('A3', 'E4'), 1.1, .30, .7, 1500), .34, .4)     # huzme yüze gelir
    e.koy(K('k2', 1), duduk_borusu('A2', 1.5), .42, -.5)                                  # uzakta düdük
    a, b = S('k2', 1, 'kırk'), S('k2', 1, 'bekler')
    for i in range(12):                                                                   # yıl sayacı
        e.koy(a + (b - a) * (i / 12) ** 1.5, ton(900 - 30 * i, 860 - 30 * i, .04, .010), .20, -.6)
    for w, p in (('tek', -.3), ('bekler', .4)):                                           # dalga kayaya çarpar
        e.koy(S('k2', 1, w), dalga, .75, p)
    son = S('k3', 2, 'sönerdi')
    for i, d in enumerate((6, 3, 1)):                                                      # lamba göz kırpar
        e.koy(son - d / FPS, citir[i], .45, .5)
    e.koy(son, ust((ton(520, 70, .75, .22, .01), .5, 0), (ton(70, 34, 1.3, .40), 1, .03)), .85, .2)      # ışık söner
    for d in (.42, .60):                                                                  # kalp
        e.koy(son + d, ton(64, 44, .22, .05), .55)
    for i, d in enumerate((.15, .52, .80, 1.12)):                                         # alev çıtırdar
        e.koy(K('k4') + d, citir[i % 3], .40, -.3)
    e.koy(S('k4', 3, 'avucun'), ton(150, 90, .20, .05, .02), .45, -.2)                    # parmaklar kapanır
    kur = S('k5', 3, 'kurtar')
    e.koy(kur - .05, ust((ton(80, 240, .40, .35, .08), .5, 0), (vurus, .8, .04), (citir[0], .5, .12), (citir[2], .5, .22)), .95, -.4)      # alev parlar
    e.koy(kur + .22, duduk_borusu('E3', 1.0, .06), .40, .5)                               # gemi cevap verir
    dus = S('k6', 4, 'bebek')
    e.koy(dus + .04, ust((ton(420, 190, .14, .04, .004), .8, 0), (ton(120, 70, .12, .03), .8, .10)), .60)         # başlık düşer
    e.koy(dus + 22 / FPS, ust((ton(420, 560, .13, .06, .02), .5, 0), (ton(540, 430, .17, .07, .02), .5, .17)), .42)       # bebek güler
    for i in range(3):                                                                    # beşik gıcırdar
        e.koy(K('k6', 8 + 31 * i), ton(170, 230, .30, .12, .08), .16, -.2)
    return yanki(e.y, 1.1, 2000, .16)


# ---------------------------------------------------------------------------------------------------------------- karışım
def ffmpeg():
    yol = shutil.which(os.environ.get('FFMPEG_PATH') or 'ffmpeg')
    if not yol:
        sys.exit('HATA: ffmpeg bulunamadı.  Windows: winget install Gyan.FFmpeg   macOS: brew install ffmpeg   Linux: sudo apt install ffmpeg')
    return yol


def yaz(p, y):
    with wave.open(p, 'wb') as o:
        o.setnchannels(2)
        o.setsampwidth(2)
        o.setframerate(SR)
        o.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())


def olc(FF, p):
    """→ (LUFS, tepe dBFS)"""
    r = subprocess.run([FF, '-hide_banner', '-nostats', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True,
                       encoding='utf-8', errors='replace').stderr.split('Summary')[-1].split()
    return float(r[r.index('I:') + 1]), float(r[r.index('Peak:') + 1])


def konusma(FF):
    """ses/seslendirme.* → 48 kHz stereo dizi, düzeyi ayarlı; yoksa None"""
    k = [p for p in sorted(glob.glob('ses/seslendirme.*')) if p.lower().endswith(('.wav', '.mp3', '.m4a', '.flac', '.ogg'))]
    if not k:
        print('ses/seslendirme.* yok: karışımda yalnız müzik ve efekt olacak.')
        return None
    g = HEDEF - olc(FF, k[0])[0]
    subprocess.run([FF, '-v', 'error', '-y', '-i', k[0], '-af', 'aresample=48000,highpass=f=60,volume=%.2fdB,apad,atrim=0:%.6f' % (g, SURE), '-ac', '2',
                    '-c:a', 'pcm_s16le', 'ses/_konusma.wav'], check=True)
    with wave.open('ses/_konusma.wav') as w:
        v = np.frombuffer(w.readframes(10 ** 9), np.int16).reshape(-1, 2) / 32768.
    os.remove('ses/_konusma.wav')
    print('konuşma: ' + k[0])
    return v


def main():
    FF = ffmpeg()
    n = int(round(SURE * SR))
    m, e, v = muzik()[:n], efekt()[:n], konusma(FF)
    m, e = m / np.abs(m).max(), e / np.abs(e).max()
    if v is None:
        y = m * MUZIK * 1.3 + e * EFEKT
    else:
        d = np.zeros(n)                                                                   # konuşulan yerler 1, kenarları yumuşak
        for satir in LINE:
            for w in satir['words']:
                d[int(max(0, w['start'] - .1) * SR):int((w['end'] + .14) * SR)] = 1
        k = int(.12 * SR)
        d = np.convolve(d[::48], np.ones(k // 48) / (k // 48), 'same').repeat(48)[:n]
        d = np.pad(d, (0, n - len(d)))[:, None]
        v = np.pad(v[:n], ((0, max(0, n - len(v))), (0, 0)))
        y = v + m * MUZIK * 10 ** (-8 * d / 20) + e * EFEKT * 10 ** (-3 * d / 20)
    son = np.clip((SURE - np.arange(n) / SR) / .35, 0, 1)[:, None]                         # son üçte bir saniyede sönüş
    yaz('ses/_ham.wav', y * son * .5 / np.abs(y).max())
    duzey = 0.
    for _ in range(4):                                                                    # düzeyi hedefe getir: ölç, düzelt
        subprocess.run([FF, '-v', 'error', '-y', '-i', 'ses/_ham.wav', '-af', 'volume=%.2fdB,highpass=f=34,aresample=192000,alimiter=limit=0.80:attack=1:release=60:level=false,aresample=48000' % duzey,
                        '-c:a', 'pcm_s16le', 'ses/miks.wav'], check=True)
        lufs, tepe = olc(FF, 'ses/miks.wav')
        if abs(lufs - HEDEF) < .3:
            break
        duzey += HEDEF - lufs
    os.remove('ses/_ham.wav')
    if '--mp3' in sys.argv:
        subprocess.run([FF, '-v', 'error', '-y', '-i', 'ses/miks.wav', '-c:a', 'libmp3lame', '-b:a', '192k', 'ses/miks.mp3'], check=True)
    print('→ ses/miks.wav   %.2f sn, %.1f LUFS, tepe %.1f dBFS' % (SURE, lufs, tepe))


if __name__ == '__main__':
    main()
