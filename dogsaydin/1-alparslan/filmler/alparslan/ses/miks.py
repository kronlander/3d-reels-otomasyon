"""Sizin sesiniz + müzik + efekt → miks.mp3 (önizleme ve render bu dosyayı kullanır)

    1. Bu filmin metnini okuyup kaydedin, dosyayı bu klasöre koyun:  seslendirme.wav  (mp3, m4a, ogg, flac da olur)
    2. python filmler/alparslan/ses/muzik.py
    3. python filmler/alparslan/ses/efekt.py
    4. python filmler/alparslan/ses/miks.py

Konuşma varken müzik 5 dB kısılır; bunun için ../zaman.js içindeki kelime zamanları okunur. Ses dosyası yoksa müzik ve efektle
devam eder, yalnız eksiği söyler. Ayar: MUZ (müzik), EFK (efekt), HEDEF (genel yükseklik, LUFS)."""
import glob, json, os, re, shutil, subprocess, sys, wave
for akis in (sys.stdout, sys.stderr): akis.reconfigure(encoding='utf-8')
os.chdir(os.path.dirname(os.path.abspath(__file__)))
try: import numpy as np
except ImportError: sys.exit('HATA: numpy gerekli. Kurmak için:  python -m pip install numpy scipy')
FF = os.environ.get('FFMPEG_PATH', 'ffmpeg'); SR = 48000; MUZ, EFK, HEDEF = .32, .42, -14.
if not shutil.which(FF): sys.exit('HATA: ffmpeg bulunamadı. Windows için:  winget install Gyan.FFmpeg   (sonra yeni bir terminal açın)')


def ff(*a, girdi=None): return subprocess.run([FF, '-v', 'error', '-y', *a], input=girdi, capture_output=True, check=True).stdout
def oku(yol, kanal): return np.frombuffer(ff('-i', yol, '-ar', str(SR), '-ac', str(kanal), '-f', 'f32le', '-'), np.float32).reshape(-1, kanal).astype(float)
def suz(x, zincir):                                    # bir sesi ffmpeg süzgecinden geçirir
    k = x.shape[1]; return np.frombuffer(ff('-f', 'f32le', '-ar', str(SR), '-ac', str(k), '-i', '-', '-af', zincir, '-ar', str(SR), '-f', 'f32le', '-', girdi=x.astype(np.float32).tobytes()), np.float32).reshape(-1, k).astype(float)
def lufs(x):                                           # kulağın duyduğu ortalama yükseklik
    k = x.shape[1]; r = subprocess.run([FF, '-hide_banner', '-nostats', '-f', 'f32le', '-ar', str(SR), '-ac', str(k), '-i', '-', '-af', 'ebur128=peak=true', '-f', 'null', '-'], input=x.astype(np.float32).tobytes(), capture_output=True).stderr.decode('utf-8', 'ignore').split('Summary:')[-1]
    return float(re.search(r'I:\s+(-?[\d.]+)', r).group(1)), float(re.search(r'Peak:\s+(-?[\d.]+|-inf)', r).group(1))
def boy(x, n): return np.concatenate([x[:n], np.zeros((max(0, n - len(x)), x.shape[1]))])


eksik = [f for f in ('muzik.wav', 'efekt.wav') if not os.path.exists(f)]
if eksik: sys.exit('HATA: %s yok. Önce şunları çalıştırın:\n  python filmler/alparslan/ses/muzik.py\n  python filmler/alparslan/ses/efekt.py' % ' ve '.join(eksik))
Z = open('../zaman.js', encoding='utf-8').read(); DUR = float(re.search(r'DUR = ([\d.]+)', Z).group(1)); W = json.loads(re.sub(r',\s*\]$', ']', re.search(r'WORDS = (\[.*\])', Z, re.S).group(1)))
N = int(DUR * SR); m, e = boy(oku('muzik.wav', 2), N), boy(oku('efekt.wav', 2), N)
ses = sorted(f for f in glob.glob('seslendirme.*') if f.rsplit('.', 1)[-1].lower() in ('wav', 'mp3', 'm4a', 'aac', 'ogg', 'opus', 'flac', 'wma'))
if ses:
    v = suz(oku(ses[0], 1), 'highpass=f=60,acompressor=threshold=0.125:ratio=1.8:attack=8:release=150:makeup=1')
    if len(v) / SR > DUR + .5: print('UYARI: %s %.1f sn, film %.1f sn. Sesin sonu kesilecek. Kelime zamanlarını kendi kaydınızdan yeniden çıkarın (ses-araclari klasörü).' % (ses[0], len(v) / SR, DUR))
    v = boy(v * 10 ** ((-16.8 - lufs(v)[0]) / 20), N); v = suz(v, 'alimiter=limit=0.8:attack=1.5:release=60:level=false')
    d = np.zeros(N)                                    # konuşma olan yerler 1
    for w in W: d[int(max(0, w['s'] - .12) * SR):int((w['e'] + .18) * SR)] = 1
    k = int(.16 * SR); c = np.cumsum(np.concatenate([np.zeros(k), d, np.zeros(k)])); d = (c[2 * k:] - c[:-2 * k])[:N] / (2 * k); d = np.pad(d, (0, N - len(d)))
    y = v[:N] + m * 10 ** (-5 * d / 20)[:, None] * MUZ + e * EFK; print('ses: %s' % ses[0])
else:
    y = m * MUZ + e * EFK; HEDEF -= 3
    print('SES DOSYASI YOK: bu klasörde seslendirme.wav (ya da .mp3, .m4a) bulunamadı.\n  Miks yalnız müzik ve efektle yapılıyor. Metni okuyup kaydedin, dosyayı buraya koyun ve bu komutu yeniden çalıştırın.')
if os.path.exists('miks.mp3') and not os.path.exists('miks_ilk.mp3'): os.rename('miks.mp3', 'miks_ilk.mp3'); print('Hazır gelen anlatımlı miks saklandı: miks_ilk.mp3 (geri almak için adını miks.mp3 yapın)')
y = suz(y * 10 ** ((HEDEF - lufs(y)[0]) / 20), 'aresample=192000,alimiter=limit=0.80:attack=1:release=60:level=false')
ff('-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '192k', 'miks.mp3', girdi=y[:N].astype(np.float32).tobytes())
print('→ miks.mp3  %.1f sn, %.1f LUFS, tepe %.1f dB' % ((DUR,) + lufs(y[:N])))
