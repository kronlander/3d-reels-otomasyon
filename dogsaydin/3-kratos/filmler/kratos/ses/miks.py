"""Konuşma + müzik + efekt → ses/miks.wav        python filmler/kratos/ses/miks.py

Konuşma: kendi kaydınızı ses/ klasörüne seslendirme.wav (ya da .mp3, .m4a, .flac, .ogg) adıyla koyun.  Kayıt yoksa yalnız müzik ve efekt karışır.
Müzik ve efekt: ses/muzik.wav ile ses/efekt.wav yoksa ya da eskimişse muzik.py ve efekt.py kendiliğinden çalışır.
Müzik ve efekt konuşurken kısılır.  Hedef: -14 LUFS (YouTube'un ses düzeyi), tepe -1,9 dBFS.
tools/film.py ses/miks.wav varsa onu, yoksa paketle gelen ses/miks.mp3 dosyasını kullanır.  Paketteki karışıma dönmek için ses/miks.wav dosyasını silin.

Ayar (ortam değişkenleri):  MUZ müzik düzeyi (.40)   EFK efekt düzeyi (.62)   KM, KE konuşurken müzik / efekt kaç dB kısılır (7, 2.5)"""
from ses_kit import *
import glob
import shutil
import subprocess

FF = os.environ.get('FFMPEG_PATH') or shutil.which('ffmpeg')
if not FF: sys.exit('HATA: ffmpeg bulunamadı. Windows: winget install Gyan.FFmpeg   macOS: brew install ffmpeg   Linux: sudo apt install ffmpeg')
AYAR = lambda ad, d: float(os.environ.get(ad, d))
MUZ, EFK, KM, KE = AYAR('MUZ', .40), AYAR('EFK', .62), AYAR('KM', 7), AYAR('KE', 2.5)
HEDEF, KONUSMA = -14., -14.                                    # LUFS: bütün karışım, yalnız konuşma


def oku(p):
    with wave.open(p) as w:
        if w.getframerate() != SR or w.getnchannels() != 2: sys.exit('HATA: %s 48 kHz stereo değil.' % p)
        return np.frombuffer(w.readframes(10 ** 9), np.int16).reshape(-1, 2) / 32768.


def lufs(p):
    r = subprocess.run([FF, '-hide_banner', '-nostats', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='replace').stderr.split('Summary')[-1].split()
    return float(r[r.index('I:') + 1]), float(r[r.index('Peak:') + 1])


def tazele(ad):
    """muzik / efekt: zaman çizelgesinden ya da betiklerden eskiyse yeniden üret"""
    w = 'ses/%s.wav' % ad; bak = ['ses/zaman.json', 'ses/ses_kit.py', 'ses/%s.py' % ad, 'kr/zaman.py']
    if not os.path.exists(w) or any(os.path.getmtime(b) > os.path.getmtime(w) for b in bak):
        print('ses/%s.py çalışıyor …' % ad, flush=True); subprocess.run([sys.executable, 'ses/%s.py' % ad], check=True)


def konusma():
    """seslendirme.* → 48 kHz stereo, hafif sıkıştırılmış, seviyesi ayarlı; yoksa None"""
    k = [p for p in sorted(glob.glob('ses/seslendirme.*')) if p.lower().endswith(('.wav', '.mp3', '.m4a', '.flac', '.ogg', '.aac'))]
    if not k: print('ses/seslendirme.* yok: karışımda yalnız müzik ve efekt olacak.'); return None
    print('konuşma: ' + k[0]); g = KONUSMA - lufs(k[0])[0]
    subprocess.run([FF, '-v', 'error', '-y', '-i', k[0], '-af', 'aresample=48000,highpass=f=60,volume=%.2fdB,acompressor=threshold=0.28:ratio=1.8:attack=8:release=150:makeup=1,' % g
                    + 'aresample=192000,alimiter=limit=0.80:attack=1.5:release=60:level=false,aresample=48000,apad,atrim=0:%.6f' % DUR, '-ac', '2', '-c:a', 'pcm_s16le', 'ses/_konusma.wav'], check=True)
    v = oku('ses/_konusma.wav'); os.remove('ses/_konusma.wav'); m = np.abs(v).max(1); son = np.nonzero(m > .03)[0][-1] / SR
    if abs(son - LINE[-1]['end']) > 1.2:
        print('DİKKAT: kaydınız %.1f. saniyede bitiyor, zaman çizelgesi (ses/zaman.json) %.1f diyor. Önce kelime zamanlarını kaydınızdan çıkarın\n'
              '(ses-araclari/zamanla.py --ses), sonra filmi yeniden çizin; yoksa görüntü ile ses tutmaz.' % (son, LINE[-1]['end']))
    return v


for ad in ('muzik', 'efekt'): tazele(ad)
m, e, v = oku('ses/muzik.wav'), oku('ses/efekt.wav'), konusma()
n = min(len(q) for q in (m, e, v) if q is not None); m, e = m[:n], e[:n]
if v is None: y = m * MUZ * 1.6 + e * EFK
else:
    v = v[:n]; d = np.zeros(n)
    for l in LINE:
        for w in l['words']: d[int(max(0, w['start'] - .10) * SR):int((w['end'] + .14) * SR)] = 1
    k = int(.12 * SR); c = np.cumsum(np.concatenate([np.zeros(k), d, np.zeros(k)])); d = (c[2 * k:] - c[:-2 * k])[:n] / (2 * k)
    # konuşmanın anlaşıldığı bantta (900 Hz–3,5 kHz) müzik konuşurken ayrıca 4 dB kısılır
    b = np.stack([bp(m[:, i], 900, 3500) for i in (0, 1)], 1); g = lambda dB: (10 ** (-dB * d / 20))[:, None]
    y = v + (m - b * (1 - g(4))) * g(KM) * MUZ + e * g(KE) * EFK
ham = .5 / max(.5, np.abs(y).max()); yaz('ses/_ham.wav', y * ham); sev = 0.
for tur in range(3):                                           # seviyeyi hedefe getir: ölç, düzelt
    subprocess.run([FF, '-v', 'error', '-y', '-i', 'ses/_ham.wav', '-af', 'volume=%.4f,volume=%.2fdB,aresample=192000,alimiter=limit=0.80:attack=1:release=60:level=false,aresample=48000' % (1 / ham, sev),
                    '-c:a', 'pcm_s16le', 'ses/miks.wav'], check=True)
    I, tepe = lufs('ses/miks.wav')
    if abs(I - HEDEF) < .3: break
    sev += HEDEF - I
os.remove('ses/_ham.wav')
print('→ ses/miks.wav   %.2f sn, %.1f LUFS, tepe %.1f dBFS' % (n / SR, I, tepe))
