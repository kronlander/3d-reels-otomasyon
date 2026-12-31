"""Filmin sesi: müzik + efekt + (varsa) sizin sesiniz → miks.mp3. Müzik ve efektler numpy ile üretilir, hazır ses yok.
    python 2-kahveci/filmler/<film-adi>/ses/ses_yap.py        (paketin ana klasöründe)
Yeni filmde yalnız aşağıdaki "BURASI DEĞİŞİR" bloğu değişir. Saniye yazılmaz: her olay plan.js'teki bir söze (SOZ) ya da çekime bağlıdır.
Metin ya da ses değişince komutu yeniden çalıştırmak yeter.
Kendi sesiniz: bu klasöre seslendirme.wav (ya da .mp3, .m4a) adıyla koyun, önce zamanla.py ile kelime zamanlarını ondan çıkarın, sonra bunu çalıştırın."""
import json, os, re, shutil, subprocess, sys, wave
for a in (sys.stdout, sys.stderr): a.reconfigure(encoding='utf-8')
try:
    import numpy as np
    from scipy.signal import butter, lfilter, sosfilt
except ImportError: sys.exit('HATA: numpy ve scipy kurulu değil. Paketin ana klasöründe bir kez çalıştırın:\n  python -m pip install -r requirements.txt')
os.chdir(os.path.dirname(os.path.abspath(__file__)))
FF = os.environ.get('FFMPEG_PATH', 'ffmpeg')
if not shutil.which(FF): sys.exit('HATA: ffmpeg bulunamadı. Kurulumu ana README dosyasının "Kurulum" bölümünde.')

# ══ BURASI DEĞİŞİR ══════════════════════════════════════════════════════════════════════════════════════════════════
# Bir an dört türlü yazılır: 'gece' (plan.js → SOZ adı) · 'c5' (5. çekimin başı) · 'k6' (6 numaralı kelime) · '3.25' (saniye). Sonuna + ya da − saniye eklenir: 'c2+.19'
# 1) Müziğin dönüm noktaları. Soldaki adlar kalır, sağa KENDİ filminizin anını yazın. None yazılan bölüm çalınmaz.
BOLUM = {
    'vurus': 'ad',          # kahramanın adı çakılır: davul ve hızlı müzik girer ('ad' plan.js'te de aynı adla durur, onu değiştirmeyin)
    'darbe': 'c2+.19',      # kancanın ikinci büyük vuruşu (yoksa None)
    'durus': 'c5',          # hızlı müzik susar, tehlikenin alt sesi başlar (tehlike bölümü yoksa None)
    'gerilim': 'gece',      # tehlikenin içindeki tek kalın davul (yoksa None)
    'sabah': 'c8',          # yavaş ve sıcak müzik başlar. Film uzarsa sonuna kadar o sürer
    'son': 'bebeksin',      # sıcak bölümün ilk akoru, en önemli söz (yoksa None)
    'karanlik': [],         # uzun filmde sonradan gelen tehlike bölümleri, başı ve sonu: [('c14', 'c18'), ('c30', 'k95')]
}
# 2) Efektler: (olay, an, kaç saniye sonra, güç, yön −1 sol … 1 sağ). Burada çekim, yalnız numarasıyla da yazılır: 2 = 'c2'.
#    Görüntüde karşılığı olmayan efekt koymayın. Yeni bir olay gerekirse aşağıdaki S listesine eklenir.
EFEKT = [
    ('yan', 1, .12, .9, -.1), ('cak', 'ad', 0, 1.3, 0), ('sopa', 2, .19, 1.5, 0), ('kivil', 2, .24, .5, .2),
    ('adim', 3, .05, .5, -.2), ('adim', 3, .33, .45, -.1), ('adim', 3, .61, .5, 0), ('son1', 3, .12, .35, -.4), ('son1', 3, .30, .32, -.2), ('son1', 3, .48, .30, 0), ('son1', 3, .64, .28, .2),
    ('pop', 'uyurdu', .06, .5, .2), ('adim', 5, .05, .5, .2), ('adim', 5, .32, .45, .2), ('derin', 'gece', 0, 1.2, -.3),
    ('kalp', 6, .10, .8, 0), ('fisil', 'biri', .22, .55, .4), ('goz', 'fisildardi', .10, 1.0, 0), ('kalp', 7, .42, 1.0, 0), ('kalp', 7, .74, .8, 0), ('sonme', 8, -.26, .8, .3),
    ('kulah', 'besikte', .04, .8, 0), ('dus', 'besikte', .10, .35, 0), ('bebek', 'bebeksin', .05, .55, 0), ('pop', 'bebeksin', .14, .35, -.4), ('dus', 'bebeksin', 1.32, .28, 0),
]
MUZ, EFK = .55, .62            # müzik ve efekt seviyesi (anlatım 1)
# ══ Blok bitti. Buradan aşağısı her filmde aynı kalabilir. ══════════════════════════════════════════════════════════

# ── zamanlar: zaman.js ve plan.js'ten okunur ──────────────────────────────────────────────────────────────────────
def oku_js(ad):
    try: return open(ad, encoding='utf-8-sig').read()
    except OSError: sys.exit('EKSİK: %s yok. Paketin ana klasöründe önce şunu çalıştırın:\n  python ses-araclari/zamanla.py 2-kahveci/filmler/<film-adi>' % ad[3:])
Z, P = oku_js('../zaman.js'), oku_js('../plan.js'); DUR = float(re.search(r'DUR\s*=\s*([\d.]+)', Z)[1]); W = json.loads(re.search(r'WORDS\s*=\s*(\[.*\])\s*;', Z, re.S)[1])
SOZ = {a: int(b) for a, b in re.findall(r'(\w+):\s*(\d+)', re.search(r'SOZ\s*=\s*\{(.*?)\}', P, re.S)[1])}
def kel(i): return W[i]['s'] if i < len(W) else sys.exit('HATA: plan.js %d numaralı kelimeyi istiyor, metinde %d kelime var. zamanla.py çıktısındaki sıraları SOZ satırına yazın.' % (i, len(W)))
PL = re.search(r'PLAN\s*=\s*\[(.*?)\]\s*;', re.sub(r'//[^\n]*', '', P), re.S)[1]
CUT = {int(n): float(t) if t else kel(SOZ[s] if s else int(i)) - .09 for n, t, s, i in re.findall(r"\[\s*(\d+)\s*,\s*(?:['\"]t:([\d.]+)['\"]|SOZ\.(\w+)|(\d+))\s*\]", PL)}
ERKEN = float((re.search(r'AD_EN_ERKEN\s*=\s*([\d.]+)', P) or [0, 0])[1])          # adın en erken çakıldığı an, plan.js ile aynı
class Yok(Exception): pass
def an(b, ek=0.):
    m = re.fullmatch(r'([^\W\d]\w*|\d+\.?\d*|\.\d+)([+-][\d.]+)?', 'c%d' % b if isinstance(b, int) else str(b).replace(' ', '').replace('−', '-'))
    if not m: sys.exit('HATA: ses_yap.py içinde "%s" bir an değil. Doğru yazım: \'gece\', \'c5\', \'k6\', \'3.25\', \'c2+.19\' (ondalık için nokta).' % b)
    ad, ek = m[1], ek + float(m[2] or 0)
    if ad in SOZ: return max(kel(SOZ[ad]), ERKEN if ad == 'ad' else 0) + ek
    if re.fullmatch(r'c\d+', ad):
        if int(ad[1:]) in CUT: return CUT[int(ad[1:])] + ek
        raise Yok('%s. çekim plan.js\'te yok' % ad[1:])
    if re.fullmatch(r'k\d+', ad): return kel(int(ad[1:])) + ek
    if ad[0] in '.0123456789': return float(ad) + ek
    raise Yok('%s adı plan.js\'teki SOZ satırında yok' % ad)
VAR = '  plan.js\'teki SOZ adları: %s\n  plan.js\'teki çekimler: %s' % (', '.join(SOZ), ' '.join('c%d' % n for n in CUT))
B, yok = dict.fromkeys(('vurus', 'darbe', 'durus', 'gerilim', 'sabah', 'son')), []
def dene(k, b):
    try: return an(b)
    except Yok as e: yok.append('    \'%s\': %r   ← %s' % (k, b, e)); return 0.
for k, b in BOLUM.items():
    if k == 'karanlik': KARA = [(dene(k, x), dene(k, y)) for x, y in b or []]
    elif k not in B: sys.exit('HATA: ses_yap.py başındaki BOLUM bloğunda \'%s\' diye bir satır olamaz. Soldaki adlar: %s, karanlik.' % (k, ', '.join(B)))
    elif b is not None: B[k] = dene(k, b)
if yok: sys.exit('HATA: ses_yap.py dosyasının başındaki BOLUM bloğu bu filme uymuyor:\n%s\n%s\n  Bloktaki satırların sağına bunlardan birini yazın.' % ('\n'.join(yok), VAR))
if B['vurus'] is None or B['sabah'] is None: sys.exit('HATA: ses_yap.py başındaki BOLUM bloğunda vurus ve sabah boş olamaz.')
SIRA = [(k, B[k]) for k in ('vurus', 'darbe', 'durus', 'sabah', 'son') if B[k] is not None] + [('film sonu', DUR - .3)]
if any(x[1] >= y[1] for x, y in zip(SIRA, SIRA[1:])): sys.exit('HATA: ses_yap.py başındaki BOLUM bloğunda sıra yanlış. Anlar şu sırayla artmalı: %s.' % ', '.join('%s %.2f sn' % q for q in SIRA))
if any(x >= y for x, y in KARA): sys.exit('HATA: ses_yap.py başındaki BOLUM bloğunda karanlik satırı yanlış. Her bölüm önce başı, sonra sonu: [(\'c14\', \'c18\')].')

# ── sentez araçları ───────────────────────────────────────────────────────────────────────────────────────────────
SR = 48000; N = int(DUR * SR); rng = np.random.default_rng(7); M = np.zeros((N + 4 * SR, 2)); E = np.zeros((N + 4 * SR, 2))
def koy(X, t, x, g=1., pan=0.): i = max(0, int(t * SR)); x = x[:max(0, len(X) - i)]; X[i:i + len(x)] += np.outer(x, [np.sqrt((1 - pan) / 2), np.sqrt((1 + pan) / 2)]) * g
T = lambda d: np.arange(int(d * SR)) / SR
def lp(x, f, o=2): return sosfilt(butter(o, f / (SR / 2), output='sos'), x)
def ton(f0, f1, d, tau, a=.002): t = T(d); return np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / d)) / SR) * np.minimum(1, t / a) * np.exp(-t / tau)
def tik(d, tau, f): t = T(d); return lp(rng.standard_normal(len(t)), f) * np.minimum(1, t / .0006) * np.exp(-t / tau)          # çok kısa çarpma, hışırtı değil
def ust(*p):
    y = np.zeros(max(int(o * SR) + len(x) for x, g, o in p))
    for x, g, o in p: i = int(o * SR); y[i:i + len(x)] += x * g
    return y
S = dict(
    yan=lambda: ust((ton(150, 320, .30, .10, .02), .8, 0), (ton(300, 640, .26, .08, .03), .3, .02), (ton(90, 60, .3, .08), .7, 0)),
    cak=lambda: ust((ton(150, 44, .55, .13), 1.1, 0), (ton(300, 88, .30, .05), .5, 0), (tik(.06, .010, 1500), 1.0, 0), (ton(96, 40, .4, .10), .5, .07)),
    sopa=lambda: ust((ton(170, 50, .50, .11), 1.1, 0), (tik(.05, .008, 2400), 1.1, 0), (ton(620, 610, .35, .06), .30, .004), (ton(1010, 1000, .25, .035), .16, .004), (ton(240, 150, .2, .04), .6, .012)),
    kivil=lambda: ust(*[(ton(700 + 900 * rng.random(), 640 + 700 * rng.random(), .08, .012), .35 * (1 - i / 9), .05 * i ** 1.2 + .02 * rng.random()) for i in range(8)]),
    adim=lambda: ust((ton(110, 64, .16, .03), .9, 0), (tik(.04, .008, 800), .7, 0)), son1=lambda: ton(520, 300, .16, .05, .004), pop=lambda: ust((ton(300, 520, .10, .03), .7, 0), (ton(900, 1200, .04, .010), .15, .01)),
    derin=lambda: ust((ton(72, 33, 1.5, .45), 1, 0), (ton(108, 52, 1.0, .25), .4, 0), (tik(.10, .03, 260), .5, 0)), kalp=lambda: ust((ton(66, 44, .22, .05), 1, 0), (ton(58, 40, .2, .045), .7, .17)),
    fisil=lambda: ust((ton(392, 370, .5, .16, .05), .5, 0), (ton(415, 392, .6, .18, .05), .5, .16)), goz=lambda: ust((ton(98, 46, .6, .16), 1, 0), (ton(311, 311, .7, .16, .004), .4, 0), (ton(330, 330, .7, .16, .004), .4, 0), (tik(.05, .009, 1600), .7, 0)),
    sonme=lambda: ton(260, 60, .7, .22, .02), kulah=lambda: ust((ton(170, 80, .24, .05), 1, 0), (tik(.06, .014, 700), .6, 0)), dus=lambda: ton(520, 240, .34, .16, .01),
    bebek=lambda: ust(*[(ton(a, b, .14, .06, .02), .5, o) for a, b, o in ((520, 700, 0), (640, 540, .17), (580, 780, .34))]))
hz = lambda n: 440 * 2 ** (({'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}[n[0]] + n.count('#') - n[1:].count('b') + 12 * (int(n[-1]) + 1) - 69) / 12)
def tel(n, d=1.5, parlak=2300, sus=.996):                  # mızraplı tel (ud, kanun)
    q = SR / hz(n); k = int(q); m = int(d * SR); e = np.zeros(m); b = lp(rng.standard_normal(k + 1), parlak); e[:k + 1] = b / np.abs(b).max(); a = np.zeros(k + 2); a[0], a[k], a[k + 1] = 1, -sus * (1 - q + k), -sus * (q - k)
    t = np.arange(m) / SR; return lp(lfilter([.5, .5], [1], lfilter([1], a, e)), 4200) * np.minimum(1, (d - t) / .12) * np.exp(-t / (d * .55)) * 1.4
def dem(notalar, d, a0=.6, r0=.5, fc=620):                 # sürekli, sıcak alt ses
    t = T(d); x = sum(np.sin(2 * np.pi * hz(n) * k * t + rng.random() * 6) * g for n in notalar for k, g in ((.9985, 1), (1.0013, 1), (2, .5), (3, .12))); return .42 * lp(x, fc) / len(notalar) * np.clip(t / a0, 0, 1) ** 1.5 * np.clip((d - t) / r0, 0, 1) ** 1.5
def davul(f=62, tau=.25): t = T(.8); return np.sin(2 * np.pi * np.cumsum(f * (1 + 1.1 * np.exp(-t / .025))) / SR) * np.exp(-t / tau) + .22 * lp(rng.standard_normal(len(t)), 420) * np.exp(-t / .03)
def tef(): t = T(.2); return np.sin(2 * np.pi * 205 * t) * np.exp(-t / .035) + .5 * np.sin(2 * np.pi * 328 * t) * np.exp(-t / .02) + .3 * lp(rng.standard_normal(len(t)), 1500) * np.exp(-t / .010)

# ── müzik: kanca (hızlı, hicaz) · tehlike (yalnız alt ses) · sıcak bölüm (yavaş, filmin sonuna kadar). Anlar baştaki BOLUM bloğundan gelir ──
ad, dar, bes = B['vurus'], B['darbe'], B['sabah']; teh = bes if B['durus'] is None else B['durus']; son = B['son']
if son is None: son = max(bes + .4, DUR - 2.4)
adim = .17 if dar is None else (dar - ad) / 4              # vuruş aralığı: ad ile ikinci darbe arası dört adım; böylece ritim iki darbeye de oturur
while adim > .24: adim /= 2
while adim < .12: adim *= 2
koy(M, 0, dem(['D2', 'A2', 'D3'], teh + .2, .25, .3), .40); koy(M, ad, davul(44, .4), .8)
if dar is not None: koy(M, dar, davul(46, .36), .7)
EZGI = ['D3', 'A3', 'D4', 'Eb4', 'F#4', 'Eb4', 'D4', 'A3', 'Bb3', 'A3', 'G3', 'F#3', 'G3', 'A3', 'D3', '-']; RITIM = 'D-tdD-t-D-tdDtt-'
for i in range(int((teh - ad) / adim)):
    if EZGI[i % 16] != '-': koy(M, ad + i * adim, tel(EZGI[i % 16]), .66 * (1, .6, .75, .6)[i % 4], -.25)
    if RITIM[i % 16] in 'Dd': koy(M, ad + i * adim, davul(62 if RITIM[i % 16] == 'D' else 74, .2), .80 if RITIM[i % 16] == 'D' else .50)
    if RITIM[i % 16] == 't': koy(M, ad + i * adim, tef(), .30, .25)
def tehlike(t0, t1, vur=None):                             # alt ses, seyrek üç nota, bir kalın davul
    koy(M, t0, dem(['D2', 'Eb3', 'A2'], t1 - t0 - .22, .5, .06, 440), .62)
    if vur is not None: koy(M, vur, davul(40, .6), .8)
    n = max(3, int(np.ceil((t1 - t0 - .8) / 2.4)))
    for i in range(n): koy(M, t0 + .12 + i * (t1 - t0 - .8) / n, tel(('A3', 'Bb3', 'F#3')[i % 3], 1.6, 1700), .42, .1)
if bes - teh > .8: tehlike(teh, bes, B['gerilim'])
NINNI = ['A4', 'F#4', 'D4', 'F#4', 'G4', 'E4', 'D4', '-']; UZUN = DUR - son > 4.6
def ninni(t0, t1):                                         # uzun film: dört akor döner, ezgi bir turda dolu bir turda seyrek; 'karanlik' bölümlerde susar
    AKOR = [(['D3', 'A3', 'F#3'], 'A4 - F#4 D4 - F#4 A4 -', 'A4 - - - F#4 - - -'), (['G2', 'D3', 'B3'], 'B4 - G4 D4 - G4 B4 A4', 'G4 - - - B4 - - -'), (['B2', 'F#3', 'D4'], 'F#4 - D4 B3 - D4 F#4 -', 'F#4 - - - D4 - - -'), (['A2', 'E3', 'C#4'], 'E4 - C#4 A3 - C#4 E4 G4', 'E4 - - - A3 - - -')]
    s, j, bas = .42, 0, t0
    for x, y in sorted(q for q in KARA if t0 < q[1] and q[0] < t1) + [(t1, t1)]:
        for i in range(max(0, int(np.ceil((x - bas) / s - .1)))):
            t, (P, dolu, seyrek) = bas + i * s, AKOR[j % 4]
            if i % 8 == 0:
                bit = min(x + (.6 if x == t1 else 0), t + 8 * s + .5)
                if bit - t > 1.2: koy(M, t, dem(P, bit - t, .6, .5, 760), .30); koy(M, t, tel(P[0], 2.4, 1800), .34, -.15)
            n = (seyrek if j // 4 % 2 else dolu).split()[i % 8]
            if n != '-': koy(M, t, tel(n, 1.7, 2800), .34 if i % 4 else .42, .2)
            j += i % 8 == 7
        bas = max(bas, y)
if son - bes <= 2.8:
    koy(M, bes, dem(['D3', 'A3', 'F#3'], son + 2.4 - bes if UZUN else DUR - bes, .3, 1.2, 760), .34); ar = (son - bes) / 4
    for i in range(4): koy(M, bes + i * ar, tel(NINNI[i], 1.6, 2800), .40, .2)
else: koy(M, son, dem(['D3', 'A3', 'F#3'], 2.4 if UZUN else DUR - son, .3, 1.2, 760), .34); ninni(bes, son)
for i, n in enumerate(['D3', 'A3', 'D4', 'F#4']): koy(M, son + i * .05, tel(n, 2.6, 2400), .40, -.2 + .15 * i)
if B['son'] is not None:
    for i in range(4): koy(M, son + .5 + i * .34, tel(NINNI[4 + i] if NINNI[4 + i] != '-' else 'D3', 1.6, 2800), .32, .2)
if UZUN:
    ninni(son + 2.0, DUR - 1.7); koy(M, DUR - 1.7, dem(['D3', 'A3', 'F#3'], 1.7, .2, .8, 760), .34)
    for i, n in enumerate(['D3', 'A3', 'D4', 'F#4']): koy(M, DUR - 1.7 + i * .06, tel(n, 1.7, 2400), .38, -.2 + .15 * i)
for x, y in KARA: tehlike(x, y, x + .1)
atlanan = []
for ad_, bag, ek, g, pan in EFEKT:
    if ad_ not in S: sys.exit('HATA: ses_yap.py başındaki EFEKT listesinde "%s" diye bir olay var, ama böyle bir ses yok. Olanlar: %s' % (ad_, ' '.join(S)))
    try: z = an(bag, ek)
    except Yok as e: atlanan.append('    %r, %r   ← %s' % (ad_, bag, e)); continue
    if z < DUR: koy(E, z, S[ad_](), g, pan)
def oda(X):                                                # kısa, koyu yankı
    Y = X.copy()
    for d, g in ((.031, .30), (.047, .24), (.071, .19), (.113, .14), (.167, .10)): i = int(d * SR); Y[i:] += np.stack([lp(X[:-i, k], 2400) for k in (0, 1)], 1) * g * .7
    return Y
M, E = oda(M)[:N], E[:N]; M /= np.abs(M).max(); E /= max(1e-6, np.abs(E).max())

# ── anlatım ve miks ───────────────────────────────────────────────────────────────────────────────────────────────
def ff(*a): return subprocess.run([FF, '-hide_banner', '-nostats', '-y', *a], capture_output=True)
def olc(p): s = ff('-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-').stderr.decode('utf-8', 'replace').split('Summary')[-1]; return float(re.search(r'I:\s+(-?[\d.]+|-inf) LUFS', s)[1]), float(re.search(r'Peak:\s+(-?[\d.]+|-inf) dBFS', s)[1])
ses = next((f for f in ('seslendirme.wav', 'seslendirme.mp3', 'seslendirme.m4a') if os.path.exists(f)), None); v, kis = np.zeros(N), np.ones(N)
if ses:
    r = ff('-v', 'error', '-i', ses, '-af', 'highpass=f=60,volume=%.2fdB,acompressor=threshold=0.125:ratio=1.8:attack=8:release=150:makeup=1,volume=7dB,alimiter=limit=0.8:attack=1.5:release=60:level=false' % (-20 - olc(ses)[0]), '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-')
    if r.returncode or not r.stdout: sys.exit('HATA: %s okunamadı.\n%s' % (ses, r.stderr.decode('utf-8', 'replace')[-400:]))
    x = np.frombuffer(r.stdout, np.float32); v[:min(N, len(x))] = x[:N]; d = np.zeros(N)
    if abs(len(x) / SR - DUR) > 3: print('UYARI: %s %.1f sn, film %.1f sn. Kelime zamanlarını bu kayıttan çıkarın (paketin ana klasöründe):\n  python ses-araclari/zamanla.py 2-kahveci/filmler/<film-adi> --ses 2-kahveci/filmler/<film-adi>/ses/%s' % (ses, len(x) / SR, DUR, ses))
    for w in W: d[int(max(0, w['s'] - .12) * SR):int((w['e'] + .18) * SR)] = 1
    k = int(.16 * SR); c = np.cumsum(np.concatenate([np.zeros(k), d, np.zeros(k)])); kis = 10 ** (-7 * (c[2 * k:] - c[:-2 * k])[:N] / (2 * k) / 20)      # konuşurken müzik 7 dB kısılır
HEDEF = -14 if ses else -16                                 # seslendirmesiz filmde 2 dB alçak: müzik tek başına bağırmasın
y = v[:, None] + M * kis[:, None] * MUZ + E * EFK; f = int(.5 * SR); y[-f:] *= np.linspace(1, 0, f)[:, None]
o = wave.open('_gecici.wav', 'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((np.clip(y * .5, -1, 1) * 32767).astype(np.int16).tobytes()); o.close(); ek = HEDEF - olc('_gecici.wav')[0]
for _ in (0, 1):                                           # hedef: yaklaşık −14 LUFS (seslendirmesiz −16), tepe −1,5 dB'nin altında
    r = ff('-v', 'error', '-i', '_gecici.wav', '-af', 'volume=%.2fdB,aresample=192000,alimiter=limit=0.80:attack=1:release=60:level=false,aresample=48000' % ek, '-c:a', 'libmp3lame', '-b:a', '192k', 'miks.mp3')
    if r.returncode: sys.exit('HATA: miks.mp3 yazılamadı.\n' + r.stderr.decode('utf-8', 'replace')[-400:])
    L, tepe = olc('miks.mp3'); ek += HEDEF - L
os.remove('_gecici.wav'); print('→ miks.mp3  %.1f sn, %.1f LUFS, tepe %.1f dB' % (DUR, L, tepe))
print('Anlatım: ' + ses if ses else 'ANLATIM YOK: ses klasöründe seslendirme.wav / .mp3 / .m4a bulunamadı. Miks yalnız müzik ve efektten oluşuyor.')
if atlanan: print('UYARI: EFEKT listesindeki %d efekt atlandı, çünkü bağlı oldukları an bu filmde yok:\n%s\n%s\n  Bu satırları kendi sahnelerinize göre yazın ya da silin, sonra bu komutu yeniden çalıştırın.' % (len(atlanan), '\n'.join(atlanan), VAR))
