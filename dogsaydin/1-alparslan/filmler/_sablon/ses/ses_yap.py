"""Bu filmin bütün sesi: müzik + efektler + (varsa) sizin sesiniz → miks.mp3

    python filmler/_sablon/ses/ses_yap.py           (kendi filminizde: filmler/benim-filmim/ses/ses_yap.py)

Okur : ../zaman.js (kelime zamanları, süre) · ../plan.js (SOZ listesi) · efekt_listesi.txt · seslendirme.wav (mp3, m4a, ogg, flac da olur)
Yazar: miks.mp3. Önizleme ve render bu dosyayı kullanır.
Her nota ve her efekt burada numpy ile üretilir, hazır kayıt yoktur. Yeni filmde önce aşağıdaki BOLUM bloğunu ve efekt_listesi.txt dosyasını düzeltin.
Sonrasında zamanlar kelimelere bağlıdır: metin ya da ses değişince yeniden çalıştırmak yeter.
Seslendirme dosyası yoksa müzik ve efektle devam eder."""
import glob, json, os, re, shutil, subprocess, sys

# ══ BURASI DEĞİŞİR ══ Müziğin üç dönüm noktası. Soldaki adlar kalır, sağa KENDİ filminizin plan.js → SOZ adını yazın (+ ya da − saniye).
BOLUM = {
    'vurus': 'ulak+.06',    # kahramanın adı çakılır: büyük vuruş, davul girer
    'durus': 'durdu+.06',   # kancanın son büyük vuruşu: hızlı müzik burada susar
    'sabah': 'ama-.09',     # "Ama şimdilik": sıcak ve yavaş müzik başlar
}
# ═════════════════════ Bu dosyada zorunlu olan tek değişiklik bu. Efektler ayrı dosyada: efekt_listesi.txt

for akis in (sys.stdout, sys.stderr): akis.reconfigure(encoding='utf-8')
os.chdir(os.path.dirname(os.path.abspath(__file__)))
try: import numpy as np; from scipy.signal import butter, lfilter, sosfilt
except ImportError: sys.exit('HATA: numpy ve scipy gerekli. Kurmak için:  python -m pip install numpy scipy')
FF = os.environ.get('FFMPEG_PATH', 'ffmpeg'); SR = 48000; rng = np.random.default_rng(7)
if not shutil.which(FF): sys.exit('HATA: ffmpeg bulunamadı. Windows için:  winget install Gyan.FFmpeg   (sonra yeni bir terminal açın)')

# ── zamanlar ────────────────────────────────────────────────────────────────────────────────
Z = open('../zaman.js', encoding='utf-8').read(); DUR = float(re.search(r'DUR = ([\d.]+)', Z).group(1)); W = json.loads(re.sub(r',\s*\]$', ']', re.search(r'WORDS = (\[.*\])', Z, re.S).group(1)))
SOZ = {a: int(b) for a, b in re.findall(r'([A-Za-z_]\w*)\s*:\s*(\d+)', re.search(r'const SOZ = \{(.*?)\}', open('../plan.js', encoding='utf-8').read(), re.S).group(1))}
N = int(DUR * SR); L, R = np.zeros(N + SR), np.zeros(N + SR)


class AdYok(Exception): pass
def an(s):                                             # 'ulak+.06' | 'k6-.1' | '3.25' → saniye
    m = re.fullmatch(r'([A-Za-z_]\w*)([+-][\d.]+)?', s)
    if not m:
        try: return float(s)
        except ValueError: sys.exit('HATA: "%s" bir zaman değil. Doğru yazım:  ad+.06   k6-.10   3.25  (ondalık için nokta, arada boşluk yok)' % s)
    ad, ek = m.group(1), float(m.group(2) or 0); i = SOZ[ad] if ad in SOZ else int(ad[1:]) if re.fullmatch(r'k\d+', ad) else None
    if i is None: raise AdYok(ad)
    if i >= len(W): sys.exit('HATA: "%s" %d numaralı kelimeye bağlı ama metinde %d kelime var. plan.js içindeki SOZ listesini düzeltin.' % (ad, i, len(W)))
    return W[i]['s'] + ek


B, yok = {}, []
for k, s in BOLUM.items():
    try: B[k] = an(s)
    except AdYok as e: yok.append('    "%s": "%s"   ← %s adı SOZ listesinde yok' % (k, s, e))
if yok: sys.exit('HATA: ses_yap.py dosyasının başındaki BOLUM bloğu sizin filminize uymuyor (plan.js doğru olabilir):\n%s\n  plan.js içindeki adlar: %s\n  BOLUM bloğunda sağ tarafa bunlardan birini yazın.' % ('\n'.join(yok), ', '.join(SOZ)))
if not 0 <= B['vurus'] <= B['durus'] < B['sabah'] < DUR - 1.2: sys.exit('HATA: ses_yap.py başındaki BOLUM bloğunda sıra yanlış: vurus %.2f, durus %.2f, sabah %.2f sn (film %.2f sn).\n  Sıra böyle olmalı: vurus, durus, sabah; sabah filmin bitişinden en az 1,2 saniye önce.' % (B['vurus'], B['durus'], B['sabah'], DUR))

# ── çalgılar ────────────────────────────────────────────────────────────────────────────────
NOTA = {'C': 0, 'Db': 1, 'D': 2, 'Eb': 3, 'E': 4, 'F': 5, 'Gb': 6, 'G': 7, 'Ab': 8, 'A': 9, 'Bb': 10, 'B': 11}
def hz(n): return 440 * 2 ** ((NOTA[n[:-1]] + 12 * (int(n[-1]) + 1) - 69) / 12)
def T(d): return np.arange(int(d * SR)) / SR
def lp(x, f, o=2): return sosfilt(butter(o, f / (SR / 2), output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f / (SR / 2), 'high', output='sos'), x)
def koy(t, x, g=1., pan=0.):                           # sesi t. saniyeye koyar
    i = max(0, int(t * SR)); x = x[:max(0, len(L) - i)]; L[i:i + len(x)] += x * g * np.sqrt((1 - pan) / 2) * 1.414; R[i:i + len(x)] += x * g * np.sqrt((1 + pan) / 2) * 1.414
def tel(n, d=1.6, parlak=2600):                        # mızraplı tel (kopuz)
    f = hz(n); P = SR / f; Pi = int(P); fr = P - Pi; m = int(d * SR); e = np.zeros(m); b = lp(rng.standard_normal(Pi + 1), parlak); e[:Pi + 1] = b / np.abs(b).max()
    a = np.zeros(Pi + 2); a[0] = 1; a[Pi] = -.996 * (1 - fr); a[Pi + 1] = -.996 * fr; y = lfilter([.5, .5], [1], lfilter([1], a, e)); t = np.arange(m) / SR
    return hp(lp(y, 4200), 90) * np.minimum(1, (d - t) / .12) * np.exp(-t / (d * .55)) * 1.5
def kos(f=62, tau=.28, g=.72): t = T(.9); return g * (np.sin(2 * np.pi * np.cumsum(f * (1 + 1.1 * np.exp(-t / .025))) / SR) * np.exp(-t / tau) + .25 * lp(rng.standard_normal(len(t)), 420) * np.exp(-t / .03))      # büyük davul
def tek(f=205): t = T(.22); return np.sin(2 * np.pi * f * t) * np.exp(-t / .035) + .5 * np.sin(2 * np.pi * f * 1.6 * t) * np.exp(-t / .02)                                                                              # bendir kenarı
def dem(notalar, d, a0=.8, r0=.9, fc=700):             # sıcak, uzun ses
    t = T(d); x = sum(np.sin(2 * np.pi * hz(n) * (1 + k) * t + rng.random() * 6) + .35 * np.sin(4 * np.pi * hz(n) * (1 + k) * t + 1) for n in notalar for k in (-.0016, .0013))
    return .42 * lp(x, fc) / len(notalar) * np.clip(t / a0, 0, 1) ** 1.5 * np.clip((d - t) / r0, 0, 1) ** 1.5
def dizi(t0, t1, adim, notalar, g, pan=-.2, d=1.1, **k):
    for i, t in enumerate(np.arange(t0, t1 - .05, adim)):
        if notalar[i % len(notalar)] != '-': koy(t, tel(notalar[i % len(notalar)], d, **k), g * (1, .55, .7, .55)[i % 4], pan)
def davul(t0, t1, adim, kalip, g):
    for i, t in enumerate(np.arange(t0, t1 - .05, adim)):
        c = kalip[i % len(kalip)]
        if c == 'D': koy(t, kos(), g)
        elif c == 'd': koy(t, kos(74, .16), g * .6)
        elif c == 't': koy(t, tek(), g * .32, .25)


# ── müzik ───────────────────────────────────────────────────────────────────────────────────
# Kanca gergin ve hızlı, "Ama şimdilik" anında kesilir, sonrası sıcak ve seyrek. Anlar dosyanın başındaki BOLUM bloğundan gelir.
vur, dur_, sabah = B['vurus'], B['durus'], B['sabah']; b = .28
koy(0, dem(['D2', 'A2', 'D3'], dur_ + .5, .25, .4), .34)
dizi(0, dur_, b / 2, ['D3', 'A3', 'D4', 'A3', 'Eb4', 'D4', 'A3', 'Bb3', 'D3', 'A3', 'F4', 'Eb4', 'D4', 'Bb3', 'A3', 'G3'], .46, d=.9)
davul(vur, dur_, b / 2, 'D-t-dDt-D-tdD-tt', .60)
for t in (vur, dur_): koy(t, kos(52, .42), .85); koy(t, tel('D2', 2.2, 2000), .8); koy(t, tel('D3', 1.8, 2600), .6)                                       # iki büyük vuruş
s = .27; dizi(sabah, DUR - 1.1, s, ['D4', 'F4', 'G4', '-', 'A4', 'G4', 'F4', '-', 'D4', '-', 'C4', 'D4', 'F4', '-', 'D4', '-'], .74, -.15, 1.3, parlak=3400)
dizi(sabah, DUR - 1.1, s * 4, ['D3', 'G3', 'F3', 'A3'], .60, .15, 1.6); koy(sabah, dem(['D3', 'F3', 'A3'], DUR - sabah, 1.2, 1.0), .20)
for i, n in enumerate(('D3', 'A3', 'D4')): koy(DUR - 1.1 + i * .05, tel(n, 1.1), .60)                                  # kapanış
def oda(x):                                            # küçük bir odanın yankısı
    y = np.zeros_like(x)
    for d, g in ((.031, .28), (.047, .22), (.071, .16), (.113, .11), (.167, .07)): i = int(d * SR); y[i:] += x[:-i] * g
    return x + lp(y, 2400) * .8
muzik = np.stack([oda(L), oda(R)], 1)[:N]; muzik *= .85 / np.abs(muzik).max(); L[:] = 0; R[:] = 0

# ── efektler ────────────────────────────────────────────────────────────────────────────────
def ton(f0, f1, d, tau, a=.002): t = T(d); return np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / d)) / SR) * np.minimum(1, t / a) * np.exp(-t / tau)
def tik(d, tau, f): t = T(d); return lp(rng.standard_normal(len(t)), f) * np.minimum(1, t / .0006) * np.exp(-t / tau)
def ust(*p):                                           # (ses, yükseklik, gecikme) katmanlarını toplar
    y = np.zeros(max(int(o * SR) + len(x) for x, g, o in p))
    for x, g, o in p: i = int(o * SR); y[i:i + len(x)] += x * g
    return y
def metal(fs=(523, 871, 1327, 1913), tau=.16, d=.7): return ust(*[(ton(f, f * .998, d, tau * (1 - .16 * i)), .5 / (1 + i * .8), 0) for i, f in enumerate(fs)], (tik(.03, .004, 3000), .6, 0))
def nal(f=1.): return ust((ton(230 * f, 120 * f, .09, .018), .9, 0), (tik(.03, .006, 1300), .8, 0))
S = {
    'pop': lambda: ust((ton(300, 520, .10, .03), .7, 0), (ton(900, 1200, .04, .010), .15, .01)),                       # yazı kartı gelir
    'tok': lambda f=420: ust((ton(f, f * .92, .12, .022), .9, 0), (tik(.03, .005, 2400), .5, 0)),                      # tahta, avuca oturan eşya
    'vur': lambda: ust((ton(135, 52, .35, .075), 1, 0), (tik(.08, .016, 900), .9, 0)),                                 # ağır oturma
    'damga': lambda: ust((ton(190, 70, .28, .05), 1, 0), (tik(.05, .010, 1700), 1.0, 0), (ton(420, 330, .06, .012), .3, 0)),   # ad çakılır, damga basılır
    'derin': lambda: ust((ton(70, 34, 1.4, .42), 1, 0), (tik(.10, .03, 260), .6, 0)),                                  # çok kalın vuruş, uzak gök gürültüsü
    'dortnal': lambda n=6, ara=.36: ust(*[(nal(.9 + .2 * rng.random()), .5 + .5 * (j == 0), i * ara + o) for i in range(int(n)) for j, o in enumerate((0, .085, .17))]),
    'adim': lambda: ust((ton(105, 62, .16, .03), .9, 0), (tik(.05, .010, 700), .7, 0)),
    'metal': metal, 'parla': lambda: metal((1180, 1770), .10, .4) * .45,                                               # çelik · kısa parıltı
    'oturt': lambda: ust((ton(150, 80, .2, .04), .9, 0), (ton(300, 210, .12, .03), .5, 0), (ton(140, 90, .16, .03), .4, .16)),   # başlık kafaya oturur
    'kaydir': lambda f=300: ton(f, f * 1.7, .16, .08, .02) * .5, 'dus': lambda: ton(620, 210, .34, .2, .01) * .35,     # yukarı kayma · komik düşüş
    'ger': lambda d=.7: (lambda t: np.sin(2 * np.pi * np.cumsum(95 + 60 * t / d) / SR) * (.5 + .5 * np.sign(np.sin(2 * np.pi * np.cumsum(17 + 16 * t / d) / SR))) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .8 * .5)(T(d)),   # ahşap ya da ip gerilir
    'kalp': lambda: ust((ton(64, 44, .22, .05), 1, 0), (ton(56, 40, .2, .045), .7, .19)),
    'cizik': lambda: ust((tik(.05, .012, 1500), .5, 0), (ton(300, 190, .18, .05), .5, 0), (ton(200, 90, .12, .025), .5, .13)),   # yazının üstü çizilir
    'bebek': lambda: ust(*[(ton(a, c, .13, .06, .02), .4, o) for a, c, o in ((520, 700, 0), (640, 520, .17), (560, 760, .34))]),
}
n, atlanan = 0, []
for no, ln in enumerate(open('efekt_listesi.txt', encoding='utf-8'), 1):
    p = ln.split('#')[0].split()
    if not p: continue
    if p[1] not in S: sys.exit('HATA: "%s" diye bir efekt yok. Var olanlar: %s' % (p[1], ', '.join(S)))
    o = {k: float(v) for k, v in (q.split('=') for q in p[2:])}; g, pan = o.pop('g', 1.), o.pop('pan', 0.); x = S[p[1]](**o)
    try: ne = an(p[0])
    except AdYok as e: atlanan.append('    satır %d: %s %s   ← %s' % (no, p[0], p[1], e)); continue
    koy(ne, x / max(1e-9, np.abs(x).max()) * .5, g, pan); n += 1
efekt = np.clip(np.stack([oda(L), oda(R)], 1)[:N], -1, 1)

# ── miks ────────────────────────────────────────────────────────────────────────────────────
MUZ, EFK, HEDEF = .34, .46, -14.                       # müzik, efekt, genel yükseklik (LUFS)
def ff(*a, girdi=None): return subprocess.run([FF, '-v', 'error', '-y', *a], input=girdi, capture_output=True, check=True).stdout
def f32(x): return x.astype(np.float32).tobytes()
def suz(x, zincir): k = x.shape[1]; return np.frombuffer(ff('-f', 'f32le', '-ar', str(SR), '-ac', str(k), '-i', '-', '-af', zincir, '-ar', str(SR), '-f', 'f32le', '-', girdi=f32(x)), np.float32).reshape(-1, k).astype(float)
def lufs(x): r = subprocess.run([FF, '-hide_banner', '-nostats', '-f', 'f32le', '-ar', str(SR), '-ac', str(x.shape[1]), '-i', '-', '-af', 'ebur128', '-f', 'null', '-'], input=f32(x), capture_output=True).stderr.decode('utf-8', 'ignore').split('Summary:')[-1]; return float(re.search(r'I:\s+(-?[\d.]+)', r).group(1))
ses = sorted(f for f in glob.glob('seslendirme.*') if f.rsplit('.', 1)[-1].lower() in ('wav', 'mp3', 'm4a', 'aac', 'ogg', 'opus', 'flac', 'wma'))
if ses:
    v = np.frombuffer(ff('-i', ses[0], '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-'), np.float32).reshape(-1, 1).astype(float); v = suz(v, 'highpass=f=60,acompressor=threshold=0.125:ratio=1.8:attack=8:release=150:makeup=1')
    if len(v) / SR > DUR + .5: print('UYARI: %s %.1f sn, film %.1f sn. Önce zamanları kendi kaydınızdan çıkarın (ses-araclari klasörü).' % (ses[0], len(v) / SR, DUR))
    v = suz(v * 10 ** ((-16.8 - lufs(v)) / 20), 'alimiter=limit=0.8:attack=1.5:release=60:level=false')[:N]; v = np.concatenate([v, np.zeros((N - len(v), 1))])
    d = np.zeros(N)                                    # konuşma olan yerler 1: müzik orada 5 dB kısılır
    for w in W: d[int(max(0, w['s'] - .12) * SR):int((w['e'] + .18) * SR)] = 1
    k = int(.16 * SR); c = np.cumsum(np.concatenate([np.zeros(k), d, np.zeros(k)])); d = (c[2 * k:] - c[:-2 * k])[:N] / (2 * k); d = np.pad(d, (0, N - len(d)))
    y = v + muzik * 10 ** (-5 * d / 20)[:, None] * MUZ + efekt * EFK; print('ses: ' + ses[0])
else: y = muzik * MUZ + efekt * EFK; HEDEF -= 2; print('Seslendirme yok, müzik ve efektle devam. Kendi sesiniz için bu klasöre seslendirme.wav (ya da .mp3, .m4a) koyun.')
son = int(.30 * SR); y[-son:] *= np.linspace(1, 0, son)[:, None]
y = suz(y * 10 ** ((HEDEF - lufs(y)) / 20), 'aresample=192000,alimiter=limit=0.80:attack=1:release=60:level=false,aresample=48000')[:N]
ff('-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '192k', 'miks.mp3', girdi=f32(y)); print('→ miks.mp3  %.1f sn, %d efekt, %.1f LUFS' % (DUR, n, lufs(y)))
if atlanan: print('UYARI: efekt_listesi.txt içindeki %d efekt atlandı, çünkü adları plan.js → SOZ listesinde yok:\n%s\n  SOZ adları: %s\n  Bu satırları kendi sahnelerinize göre yazın, sonra bu komutu yeniden çalıştırın.' % (len(atlanan), '\n'.join(atlanan), ', '.join(SOZ)))
