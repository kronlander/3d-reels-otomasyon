# /// script
# requires-python = ">=3.10,<3.14"
# dependencies = ["imageio-ffmpeg==0.6.0", "numpy", "scipy"]
# [tool.uv]
# exclude-newer = "2026-12-16T00:00:00Z"
# ///
# npm run miks -- <ad>: senaryolar/<ad>/miks.json + public/<ad>/voice.wav -> public/<ad>/ses.wav (anlatım + müzik + efekt, -14 LUFS).
# Müzik ve bütün efektler burada kodla üretilir; telif sorunu yoktur. miks.json biçimi: rehber/ses.md.
import json, re, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from dsp import SR, TAU, ns, tt, rng, lp, hp, bp, place, integrated, write_wav  # noqa: E402
from instruments import m2f, pluck, vibes, musicbox, glock, pad, brush, brass  # noqa: E402
import subprocess, imageio_ffmpeg  # noqa: E402

KOK = Path(__file__).resolve().parents[2]
def hata(m): sys.exit(f"\nHATA: {m}\n")
if len(sys.argv) < 2: hata("video adı eksik. Örnek: npm run miks -- ornek")
ad = sys.argv[1]; PUB, J = KOK / "public" / ad, KOK / "senaryolar" / ad / "miks.json"
if not (PUB / "voice.wav").exists(): hata(f"önce: npm run ses -- {ad}")
if not J.exists(): hata(f"senaryolar/{ad}/miks.json yok (örnek: senaryolar/ornek/miks.json)")
A = json.loads(J.read_text(encoding="utf-8-sig")); KEL = json.loads((KOK / "src/videolar" / ad / "kelimeler.json").read_text(encoding="utf-8"))
duz = lambda s: re.sub(r"[^a-zçğıöşü0-9]", "", s.replace("İ", "i").replace("I", "ı").lower())
def an(x):
    """saniye: sayı, "kelime" ya da "kelime#2" (ikinci geçiş), isteğe bağlı "+0.3" / "-0.1" """
    if isinstance(x, (int, float)): return float(x)
    if x == "son": return KEL[-1]["e"]
    m = re.fullmatch(r"(.+?)(?:#(\d+))?([+-][\d.]+)?", x); w, n, d = m.group(1), int(m.group(2) or 1), float(m.group(3) or 0)
    l = [k for k in KEL if duz(k["w"]) == duz(w)]
    if len(l) < n: hata(f'miks.json: "{x}" metinde yok')
    return max(0.0, l[n - 1]["s"] + d)
raw = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-i", str(PUB / "voice.wav"), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
voice = np.frombuffer(raw, np.float32).reshape(-1, 2).T.astype(float)
DUR = KEL[-1]["e"] + float(A.get("kuyruk_sn", 1.2)); N = ns(DUR); R = rng(37)
vbuf = np.zeros((2, N)); place(vbuf, voice[:, :N], 0.0); V = integrated(vbuf)
ster = lambda x: np.stack([x, np.roll(x, 23)]) if x.ndim == 1 else x
zarf = lambda n, a, b: np.minimum(1, np.arange(n) / max(1, ns(a))) * np.minimum(1, (n - np.arange(n)) / max(1, ns(b)))

# ---------------- müzik: bölüm havaları ----------------
BPM = float(A.get("tempo", 108)); BEAT, BAR = 60 / BPM, 240 / BPM
CH = [(41, [56, 60, 63, 67]), (37, [56, 60, 63, 65]), (39, [55, 58, 63, 65]), (36, [55, 58, 62, 63])]
MEL = [[72, 75, 79, 75], [72, 75, 77, 80], [70, 74, 77, 75], [67, 70, 74, 72]]
def kick(v): t = tt(0.35); return np.sin(np.cumsum(TAU * (45 + 75 * np.exp(-t / 0.035)) / SR)) * np.exp(-t / 0.13) * v
def hat(v): t = tt(0.06); return hp(R.standard_normal(len(t)), 7000) * np.exp(-t / 0.012) * v
def clap(v): t = tt(0.18); return bp(R.standard_normal(len(t)), 900, 2600) * np.exp(-t / 0.05) * v
HAVA = {"neseli", "gergin", "sessiz", "parlak", "dolu", "merak", "yok"}
BOL = sorted([(an(a), h) for a, h in A.get("bolumler", [[0, "neseli"]])])
for _, h in BOL:
    if h not in HAVA: hata(f'bilinmeyen hava "{h}". Seçenekler: {", ".join(sorted(HAVA))}')
hava = lambda t: next((h for a, h in reversed(BOL) if t >= a - 0.05), BOL[0][1])
mz = np.zeros((2, N)); bar = 0
akor = lambda t, ch, v, d, g=0.5, o=0: [place(mz, vibes(m2f(m + o), vel=v, r=R, dur=d), t + 0.005 * i, g) for i, m in enumerate(ch)]
bas = lambda t, b, v, d, br=0.3, g=0.85: place(mz, pluck(m2f(b), vel=v, r=R, dur=d, bright=br), t, g)
while bar * BAR < DUR:
    b0, ch = CH[bar % 4]
    for i in range(8):
        pos = i / 2; t = bar * BAR + pos * BEAT
        if t >= DUR: break
        h = hava(t)
        if h == "neseli":
            if pos in (0, 2.5): akor(t, ch, 0.4 if pos == 0 else 0.26, 1.3); bas(t, b0, 0.7, 0.6)
            if pos in (1, 3): place(mz, brush(vel=0.5, r=R), t, 0.7)
            if i % 2 == 0: place(mz, kick(0.45), t, 0.7)
        elif h == "parlak":
            if pos in (0, 2.5): akor(t, ch, 0.4, 1.3); bas(t, b0, 0.7, 0.6)
            if pos in (0, 2): place(mz, glock(m2f(ch[int(pos)] + 12), vel=0.28, r=R, dur=1.0), t, 0.4)
            if pos in (1, 3): place(mz, brush(vel=0.5, r=R), t, 0.7)
        elif h == "dolu":
            if i % 2 == 0: place(mz, kick(0.8), t, 0.85)
            else: place(mz, hat(0.3), t, 0.6); bas(t, b0, 0.6, 0.3, 0.35)
            if pos in (1, 3): place(mz, clap(0.4), t, 0.7)
            if pos in (0.5, 2.5): akor(t, ch, 0.3, 0.5)
            if bar % 2 and pos in (0, 0.5, 1, 2): place(mz, musicbox(m2f(MEL[bar % 4][[0, 0.5, 1, 2].index(pos)]), vel=0.32, r=R, dur=0.6), t, 0.5)
        elif h == "gergin" and pos == 0: akor(t, ch, 0.28, 2.0, 0.5, -12); bas(t, b0 - 12, 0.45, 1.5, 0.15); place(mz, kick(0.35), t, 0.7); place(mz, pad([m2f(m) for m in ch], min(BAR, DUR - t), vel=0.26, r=R, att=0.4, rel=0.5), t, 0.8)
        elif h == "sessiz" and pos == 0: place(mz, kick(0.22), t, 0.6); bas(t, b0 - 12, 0.35, 1.6, 0.12)
        elif h == "merak":
            if pos in (0, 2): bas(t, b0, 0.42, 1.0, 0.2, 0.6)
            if pos in (0, 0.5, 1, 2): place(mz, musicbox(m2f(MEL[bar % 4][[0, 0.5, 1, 2].index(pos)]), vel=0.34, r=R, dur=1.0), t, 0.55)
    bar += 1
if hava(DUR) != "yok": place(mz, pad([m2f(m) for m in (41, 48, 56, 60, 63)], 0.9, vel=0.42, r=R, att=0.05, rel=0.5), KEL[-1]["e"], 0.9)

# ---------------- efektler (hepsi sentez) ----------------
def pat(f=520): t = tt(0.12); return np.sin(np.cumsum(TAU * (f + 500 * t / 0.12) / SR)) * np.exp(-t / 0.03)
def tik(): t = tt(0.06); return bp(R.standard_normal(len(t)), 1500, 5000) * np.exp(-t / 0.006) + 0.5 * np.sin(TAU * 900 * t) * np.exp(-t / 0.01)
def damga(): t = tt(0.3); return np.sin(TAU * 95 * t) * np.exp(-t / 0.06) + 0.6 * lp(R.standard_normal(len(t)), 1800) * np.exp(-t / 0.025)
def hop(d=0.45):
    n = ns(d); x = R.standard_normal(n); e = np.sin(np.pi * np.arange(n) / n) ** 2; m = np.linspace(0, 1, n)
    return (bp(x, 300, 900) * (1 - m) + bp(x, 900, 3500) * m) * e
def parilti():
    o = np.zeros((2, ns(1.2)))
    for i, m in enumerate((84, 87, 91, 96, 99)): place(o, glock(m2f(m), vel=0.5, r=R, dur=0.8), 0.045 * i, 0.5)
    return o
def bozul():
    o = np.zeros((2, ns(1.1)))
    for i, m in enumerate((50, 49, 48)): place(o, brass(m2f(m), 0.22 if i < 2 else 0.5, vel=0.7, r=R), 0.24 * i, 0.8)
    return o
def kepenk(d=1.0, yukari=True):
    n = ns(d); x = bp(R.standard_normal(n), 600, 4200) * 0.25 * zarf(n, 0.08, 0.15); p = np.cumsum((np.linspace(10, 18, n) if yukari else np.linspace(16, 9, n)) / SR)
    k = np.exp(-np.arange(ns(0.03)) / ns(0.006)) * np.sin(TAU * 1900 * np.arange(ns(0.03)) / SR)
    return x + np.convolve((np.diff(np.floor(p), prepend=0) > 0).astype(float), k, mode="same") * 0.8
def adim(adet=4, ara=0.3):
    o = np.zeros(ns(adet * ara + 0.1))
    for i in range(adet): t = tt(0.09); s = lp(R.standard_normal(len(t)), 900 + 300 * (i % 2)) * np.exp(-t / 0.018); a = ns(i * ara); o[a:a + len(s)] += s
    return o
def otobus(d=1.9):
    n = ns(d); t = np.arange(n) / SR; f = np.linspace(72, 40, n); m = sum(np.sin(np.cumsum(TAU * f * k / SR)) / k for k in (1, 2, 3, 5)) * np.minimum(1, t / 0.6)
    fren = hp(R.standard_normal(n), 2500) * np.where(t > d - 0.75, np.exp(-(t - d + 0.75) / 0.22), 0) * 0.9
    return lp(m, 700) * zarf(n, 0.3, 0.25) + fren
def zil():
    o = np.zeros((2, ns(1.2)))
    for i, m in enumerate((88, 84)): place(o, glock(m2f(m), vel=0.6, r=R, dur=1.0), 0.16 * i, 0.6)
    return o
def vizilti(d=1.0): t = tt(d); return sum(a * np.sin(TAU * 100 * k * t) for k, a in ((1, 0.5), (2, 0.25), (3, 0.12))) * zarf(len(t), 0.02, 0.2)
def patlar(adet=8):
    o = np.zeros((2, ns(adet * 0.07 + 0.3)))
    for i in range(adet): place(o, pat(480 + 60 * (i % 4)), i * 0.07, 0.7)
    return o
EF = {"pat": (pat, -18), "tik": (tik, -17), "damga": (damga, -15), "hop": (hop, -23), "parilti": (parilti, -19), "bozul": (bozul, -19), "kepenk_ac": (lambda: kepenk(1.0, True), -17), "kepenk_kapa": (lambda: kepenk(1.4, False), -17),
      "adim": (adim, -19), "otobus": (otobus, -15), "zil": (zil, -18), "vizilti": (vizilti, -24), "patlar": (patlar, -18)}
sfx = np.zeros((2, N))
for e in A.get("efektler", []):
    ad_, t, fark = e[0], an(e[1]), (e[2] if len(e) > 2 else 0)
    if ad_ not in EF: hata(f'bilinmeyen efekt "{ad_}". Seçenekler: {", ".join(EF)}')
    f, db = EF[ad_]; x = ster(np.asarray(f(), float)); place(sfx, x / (np.abs(x).max() + 1e-9) * 10 ** ((db + fark) / 20), t)

# ---------------- ortam sesleri ----------------
def o_gece(d):
    n = ns(d); t = np.arange(n) / SR; c = np.sin(TAU * 4300 * t) * (np.sin(TAU * 14 * t) > 0.2) * (np.sin(TAU * 0.9 * t) > 0.1); return lp(R.standard_normal(n), 300) * 0.5 + c * 0.05
def o_kalabalik(d):
    n = ns(d); x = bp(R.standard_normal(n), 250, 1400); e = np.abs(lp(R.standard_normal(n), 6)); return x * (0.5 + e / (e.max() + 1e-9))
ORT = {"gece": (o_gece, 24), "gunduz": (lambda d: lp(R.standard_normal(ns(d)), 700), 27), "kalabalik": (o_kalabalik, 24), "oda": (lambda d: lp(R.standard_normal(ns(d)), 220), 27), "yagmur": (lambda d: hp(lp(R.standard_normal(ns(d)), 6000), 700), 25)}
amb = np.zeros((2, N))
for tur, a, b in A.get("ortam", []):
    a, b = an(a), DUR if b == "son" else min(DUR, an(b))
    if tur not in ORT: hata(f'bilinmeyen ortam "{tur}". Seçenekler: {", ".join(ORT)}')
    if b - a < 0.3: continue
    f, alt = ORT[tur]; x = f(b - a); x = ster(x * zarf(len(x), 0.25, 0.4)); place(amb, x * 10 ** ((V - alt - integrated(x)) / 20), a)

# ---------------- seviyeler ----------------
mz = lp(mz, 9000)
if np.abs(mz).max() > 1e-6: mz *= 10 ** ((V - float(A.get("muzik_alti_lu", 11)) - integrated(mz)) / 20)
env = np.sqrt(np.convolve(vbuf[0] ** 2, np.ones(ns(0.05)) / ns(0.05), mode="same"))
mz *= (1 - 0.35 * np.convolve((env > 0.01).astype(float), np.ones(ns(0.12)) / ns(0.12), mode="same"))[None, :]
mix = vbuf + mz + sfx + amb; mix *= 10 ** ((-14 - integrated(mix)) / 20)
c = 10 ** (-1.2 / 20); mix = np.where(np.abs(mix) > c * 0.8, np.sign(mix) * (c * 0.8 + c * 0.2 * np.tanh((np.abs(mix) - c * 0.8) / (c * 0.2))), mix)
write_wav(str(PUB / "ses.wav"), mix)
print(f"Hazır: public/{ad}/ses.wav  ({DUR:.1f} sn, {integrated(mix):.1f} LUFS, tepe {20 * np.log10(np.abs(mix).max()):.1f} dB; müzik konuşmanın {V - integrated(mz) if np.abs(mz).max() > 1e-6 else 0:.0f} LU altında)")
