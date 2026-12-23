# /// script
# requires-python = ">=3.10,<3.14"
# dependencies = ["faster-whisper==1.2.1", "imageio-ffmpeg==0.6.0", "numpy"]
# [tool.uv]
# exclude-newer = "2026-12-16T00:00:00Z"
# ///
# npm run ses -- <ad> [model=small]: senaryolar/<ad>/ses.(mp3|wav|m4a) + metin.txt ->
#   public/<ad>/voice.wav (0,6 sn'den uzun boşluklar 0,45'e iner, -14 LUFS), public/<ad>/ses.wav (miks yapılana kadar aynısı),
#   src/videolar/<ad>/kelimeler.json (her kelimenin zamanı) ve cümle tablosu (kare numaraları).
import difflib, json, re, shutil, subprocess, sys
from pathlib import Path
import imageio_ffmpeg

KOK = Path(__file__).resolve().parents[2]
FF = imageio_ffmpeg.get_ffmpeg_exe()
def hata(m): sys.exit(f"\nHATA: {m}\n")
if len(sys.argv) < 2: hata("video adı eksik. Örnek: npm run ses -- ornek")
ad, model = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "small")
S, KOD, PUB = KOK / "senaryolar" / ad, KOK / "src" / "videolar" / ad, KOK / "public" / ad
if not KOD.is_dir(): hata(f'"{ad}" yok. Önce: npm run yeni -- {ad}')
src = next((S / f"ses.{u}" for u in ("mp3", "wav", "m4a", "aac", "ogg") if (S / f"ses.{u}").exists()), None)
if not src: hata(f"senaryolar/{ad}/ses.mp3 bulunamadı. Ses dosyasını bu adla koy.")
if not (S / "metin.txt").exists(): hata(f"senaryolar/{ad}/metin.txt bulunamadı (okunan metin, köşeli etiketler olmadan).")
metin = (S / "metin.txt").read_text(encoding="utf-8-sig").split()
if any(w.startswith("[") for w in metin): hata("metin.txt içinde [etiket] var. Etiketler yalnız ses üretirken kullanılır, bu dosyadan sil.")
PUB.mkdir(parents=True, exist_ok=True)

def ff(*a): return subprocess.run([FF, "-hide_banner", "-y", *a], capture_output=True, text=True, encoding="utf-8", errors="replace")
def sart(r):
    if r.returncode: hata("ses işlenemedi:\n" + r.stderr[-600:])
    return r
# 1) uzun boşlukları kısalt
ham, sik, son = PUB / "_ham.wav", PUB / "_sik.wav", PUB / "voice.wav"
sart(ff("-i", str(src), "-ac", "1", "-ar", "48000", str(ham)))
log = sart(ff("-i", str(ham), "-af", "silencedetect=noise=-38dB:d=0.6", "-f", "null", "-")).stderr
bas, bit = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", log)], [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
tut, t = [], 0.0
for a, b in zip(bas, bit):
    if a <= 0.05: t = max(0.0, b - 0.05); continue
    tut.append((t, a + 0.225)); t = b - 0.225
if len(bas) > len(bit): tut.append((t, bas[-1] + 0.3))
else: tut.append((t, 1e6))
sart(ff("-i", str(ham), "-af", "aselect='" + "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in tut if b > a) + "',asetpts=N/SR/TB", str(sik)))
# 2) ses yüksekliği: iki geçişli, -14 LUFS
e = sart(ff("-i", str(sik), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-")).stderr
d = json.loads(e[e.rindex("{"): e.rindex("}") + 1])
sart(ff("-i", str(sik), "-af", f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={d['input_i']}:measured_TP={d['input_tp']}:measured_LRA={d['input_lra']}:measured_thresh={d['input_thresh']}:offset={d['target_offset']}:linear=true", "-ar", "48000", "-ac", "1", str(son)))
shutil.copyfile(son, PUB / "ses.wav"); ham.unlink(); sik.unlink()
# 3) kelime zamanları: duyulan ses metnin kendisine harf harf hizalanır
print(f"Kelimeler dinleniyor (model: {model}; ilk seferde indirilir)...", flush=True)
import numpy as np
from faster_whisper import WhisperModel
nrm = lambda w: re.sub(r"[^a-zçğıöşü0-9]", "", w.replace("İ", "i").replace("I", "ı").lower())
pcm = subprocess.run([FF, "-v", "error", "-i", str(son), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
seg, _ = WhisperModel(model, device="cpu", compute_type="int8").transcribe(np.frombuffer(pcm, np.float32), language="tr", word_timestamps=True)
duy = [(w.word.strip(), float(w.start), float(w.end)) for s in seg for w in s.words]
hc, ht = [], []
for w, a, b in duy:
    n = nrm(w)
    for i, c in enumerate(n): hc.append(c); ht.append(a + (b - a) * i / max(1, len(n)))
    if n: ht[-1] = b
sc, sahip = [], []
for k, w in enumerate(metin):
    for c in nrm(w): sc.append(c); sahip.append(k)
tm = [None] * len(sc)
for a, b, n in difflib.SequenceMatcher(a=sc, b=hc, autojunk=False).get_matching_blocks():
    for i in range(n): tm[a + i] = ht[b + i]
out = []
for k, w in enumerate(metin):
    ts = [tm[i] for i in range(len(sc)) if sahip[i] == k and tm[i] is not None]
    out.append({"w": w, "s": min(ts) if ts else None, "e": max(ts) if ts else None})
kayip = [x["w"] for x in out if x["s"] is None]
for i, x in enumerate(out):
    if x["s"] is None:
        p = next((out[j]["e"] for j in range(i - 1, -1, -1) if out[j]["e"] is not None), 0.0)
        x["s"] = p; x["e"] = next((out[j]["s"] for j in range(i + 1, len(out)) if out[j]["s"] is not None), p)
for x in out: x["s"], x["e"] = round(x["s"], 3), round(max(x["e"], x["s"] + 0.05), 3)
if len(kayip) > max(2, len(metin) * 0.15): hata(f"metin ile ses uyuşmuyor. Duyulan: {' '.join(w for w, _, _ in duy)}")
(KOD / "kelimeler.json").write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding="utf-8")
# 4) cümle tablosu (30 kare = 1 sn)
print("\nDUYULAN:", " ".join(w for w, _, _ in duy))
if kayip: print("DİKKAT, tam duyulmayan kelimeler:", ", ".join(kayip))
print("\n  kare aralığı   cümle (her kelimenin başladığı kare)")
cum = []
for x in out:
    cum.append(x)
    if re.search(r"[.?!…:][\"”']?$", x["w"]) or x is out[-1]:
        print(f"  {round(cum[0]['s'] * 30):4d}-{round(cum[-1]['e'] * 30):4d}    " + " ".join(f"{c['w']}({round(c['s'] * 30)})" for c in cum)); cum = []
s = out[-1]["e"]; print(f"\nSes {s:.1f} sn, {len(out)} kelime, {len(out) / s:.1f} kelime/sn. Videonun bitişi: {round(s * 30) + 30}. kare civarı.")
