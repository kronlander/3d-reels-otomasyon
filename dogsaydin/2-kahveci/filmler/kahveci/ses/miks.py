"""Anlatım + müzik + efekt → miks.mp3 (render.mjs ve önizleme bu dosyayı kullanır).
    python filmler/kahveci/ses/miks.py
Önce müziği ve efektleri üretin:  python filmler/kahveci/ses/muzik.py   ·   python filmler/kahveci/ses/efekt.py
Kendi sesiniz: aynı metni okuyup bu klasöre seslendirme.wav (ya da .mp3, .m4a) adıyla koyun. Koymazsanız anlatımsız bir miks çıkar.
Anlatım varken müzik kısılır (kancada 11 dB, sonra 5 dB). Hedef: yaklaşık −14 LUFS, tepe −1,5 dB'nin altında."""
import json, os, re, shutil, subprocess, sys
for a in (sys.stdout, sys.stderr): a.reconfigure(encoding='utf-8')
try: import numpy as np
except ImportError: sys.exit('HATA: numpy kurulu değil. Paketin ana klasöründe bir kez çalıştırın:\n  python -m pip install -r requirements.txt')
import wave
os.chdir(os.path.dirname(os.path.abspath(__file__)))
FF = os.environ.get('FFMPEG_PATH', 'ffmpeg'); SR = 48000
MUZ, EFK = .38, .50                      # müzik ve efekt seviyesi (anlatım 1)
if not shutil.which(FF): sys.exit('HATA: ffmpeg bulunamadı. Kurulumu ana README dosyasının "Kurulum" bölümünde.')
eksik = [f for f in ('muzik', 'efekt') if not os.path.exists(f + '.wav')]
if eksik: sys.exit('EKSİK: ' + ', '.join(f + '.wav' for f in eksik) + '. Önce şunu çalıştırın:\n' + '\n'.join('  python filmler/kahveci/ses/%s.py' % f for f in eksik))


def ff(*a): return subprocess.run([FF, '-hide_banner', '-nostats', '-y', *a], capture_output=True)
def oku(p, ch, af='anull'):
    r = ff('-v', 'error', '-i', p, '-af', af, '-ar', str(SR), '-ac', str(ch), '-f', 'f32le', '-')
    if r.returncode or not r.stdout: sys.exit('HATA: %s okunamadı.\n%s' % (p, r.stderr.decode('utf-8', 'replace')[-400:]))
    return np.frombuffer(r.stdout, np.float32).reshape(-1, ch).astype(float)
def olc(p):                              # bütünün ses yüksekliği (LUFS) ve tepe (dB)
    s = ff('-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-').stderr.decode('utf-8', 'replace').split('Summary')[-1]
    return float(re.search(r'I:\s+(-?[\d.]+|-inf) LUFS', s)[1]), float(re.search(r'Peak:\s+(-?[\d.]+|-inf) dBFS', s)[1])


m, e = oku('muzik.wav', 2), oku('efekt.wav', 2); N = min(len(m), len(e)); m, e = m[:N], e[:N]
Z = open('../zaman.js', encoding='utf-8-sig').read(); DUR = float(re.search(r'DUR\s*=\s*([\d.]+)', Z)[1]); W = json.loads(re.search(r'WORDS\s*=\s*(\[.*\])\s*;', Z, re.S)[1])
ses = next((f for f in ('seslendirme.wav', 'seslendirme.mp3', 'seslendirme.m4a') if os.path.exists(f)), None)
v, kis = np.zeros(N), np.ones(N)
if ses:
    if len(oku(ses, 1)) < SR: sys.exit('HATA: %s bir saniyeden kısa.' % ses)
    kazanc = -20 - olc(ses)[0]           # her kayıt aynı yükseklikten başlasın
    x = oku(ses, 1, 'highpass=f=60,volume=%.2fdB,acompressor=threshold=0.125:ratio=1.8:attack=8:release=150:makeup=1,volume=7dB,alimiter=limit=0.8:attack=1.5:release=60:level=false' % kazanc)[:, 0]
    if abs(len(x) / SR - DUR) > 3: print('UYARI: %s %.1f sn, film %.1f sn. Bu filmin görüntüsü ve efektleri kendi okumasına göre kurulu; kaydınız farklı hızdaysa sözle görüntü birbirini tutmaz.\n  Metni değiştirmek ya da kendi hızınızla okumak için yeni film açın: filmler/_sablon' % (ses, len(x) / SR, DUR))
    v[:min(N, len(x))] = x[:N]
    d = np.zeros(N)
    for w in W: d[int(max(0, w['s'] - .12) * SR):int((w['e'] + .18) * SR)] = 1
    k = int(.16 * SR); c = np.cumsum(np.concatenate([np.zeros(k), d, np.zeros(k)])); d = (c[2 * k:] - c[:-2 * k])[:N] / (2 * k); kan = np.clip((13.1 - np.arange(N) / SR) / .2, 0, 1)
    kis = 10 ** (-(5 + 6 * kan) * d / 20)
y = v[:, None] + m * kis[:, None] * MUZ + e * EFK
if os.path.exists('miks.mp3') and not os.path.exists('miks_ornek.mp3'):
    shutil.copy2('miks.mp3', 'miks_ornek.mp3'); print('Paketle gelen anlatımlı ses saklandı: miks_ornek.mp3  (geri dönmek için onu miks.mp3 adıyla kopyalayın)')
o = wave.open('_gecici.wav', 'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((np.clip(y * .7, -1, 1) * 32767).astype(np.int16).tobytes()); o.close()
ek = 0. if ses else -14 - (olc('_gecici.wav')[0] + 3.1)            # anlatımsız mikste müzik ve efekt normal yüksekliğe çıkar
r = ff('-v', 'error', '-i', '_gecici.wav', '-af', 'volume=%.4f,volume=%.2fdB,aresample=192000,alimiter=limit=0.80:attack=1:release=60:level=false,aresample=48000' % (1 / .7, ek), '-c:a', 'libmp3lame', '-b:a', '192k', 'miks.mp3'); os.remove('_gecici.wav')
if r.returncode: sys.exit('HATA: miks.mp3 yazılamadı.\n' + r.stderr.decode('utf-8', 'replace')[-400:])
L, T = olc('miks.mp3'); print('→ miks.mp3  %.1f LUFS, tepe %.1f dB' % (L, T))
if ses: print('Anlatım: %s' % ses)
else: print('ANLATIM YOK: bu klasörde seslendirme.wav / .mp3 / .m4a bulunamadı. Miks yalnız müzik ve efektten oluşuyor.\nKendi sesinizi eklemek için metin.txt dosyasını okuyup kaydedin, seslendirme.wav adıyla buraya koyun ve bu komutu yeniden çalıştırın.')
if os.path.exists('miks.wav'): print('NOT: burada bir miks.wav da var; render.mjs önce onu kullanır. miks.mp3 kullanılsın istiyorsanız miks.wav dosyasını silin.')
