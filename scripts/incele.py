# /// script
# requires-python = ">=3.10,<3.14"
# dependencies = ["imageio-ffmpeg==0.6.0", "numpy", "pillow"]
# [tool.uv]
# exclude-newer = "2026-12-16T00:00:00Z"
# ///
# npm run incele -- <ad>: bitmiş cikti/<ad>.mp4'ü kontrol eder (süre, ses yüksekliği, siyah/beyaz/donmuş/sıçrayan kare) ve
# cikti/<ad>/serit_*.jpg kontak sayfalarını üretir (kare numaralı). İlk 90 kare her karesiyle serit_ilk.jpg'de.
import re, subprocess, sys
from pathlib import Path
import imageio_ffmpeg, numpy as np
from PIL import Image, ImageDraw
KOK = Path(__file__).resolve().parents[1]; FF = imageio_ffmpeg.get_ffmpeg_exe()
if len(sys.argv) < 2: sys.exit("HATA: video adı eksik. Örnek: npm run incele -- ornek")
ad = sys.argv[1]; V = KOK / "cikti" / f"{ad}.mp4"; OUT = KOK / "cikti" / ad; OUT.mkdir(parents=True, exist_ok=True)
if not V.exists(): sys.exit(f"HATA: {V} yok. Önce: npm run video -- {ad}")
bilgi = subprocess.run([FF, "-hide_banner", "-i", str(V), "-map", "0:a:0?", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
W, H = 180, 320
F = np.frombuffer(subprocess.run([FF, "-v", "error", "-i", str(V), "-vf", f"scale={W}:{H}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout, np.uint8).reshape(-1, H, W, 3)
n = len(F); L = (F.astype(np.float32) @ np.array([.2126, .7152, .0722], np.float32) / 255).reshape(n, -1).mean(1); d = np.abs(np.diff(F.astype(np.int16), axis=0)).mean((1, 2, 3))
donuk, s = [], None
for i, x in enumerate(list(d) + [9]):
    if x < .02: s = i if s is None else s
    else:
        if s is not None and i - s >= 12: donuk.append((s, i))
        s = None
sic = [i + 1 for i in range(1, len(d) - 1) if d[i] > 6 and d[i] > 3 * max(d[i - 1], .5) and np.abs(F[min(n - 1, i + 2)].astype(int) - F[i].astype(int)).mean() < d[i] * .5]
lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", bilgi)
print(f"Süre {n / 30:.1f} sn ({n} kare), ses {lufs[-1] + ' LUFS (hedef -14)' if lufs else 'YOK'}")
for etiket, l in (("Siyah kare", [i for i in range(n) if L[i] < .03]), ("Beyaz kare", [i for i in range(n) if L[i] > .95]), ("Donuk aralık (12+ kare)", donuk), ("Tek karelik bozulma/titreme", sic)): print(f"{'✓' if not l else '✗'} {etiket}: {'yok' if not l else l[:15]}")
def serit(kareler, dosya, sut=10, kw=144):
    kh = kw * 16 // 9; S = Image.new("RGB", (kw * sut, kh * -(-len(kareler) // sut))); q = ImageDraw.Draw(S)
    for j, k in enumerate(kareler):
        x, y = j % sut * kw, j // sut * kh; S.paste(Image.fromarray(F[k]).resize((kw, kh)), (x, y)); q.rectangle([x, y, x + 30, y + 13], fill="black"); q.text((x + 3, y + 1), str(k), fill="yellow")
    S.save(OUT / dosya, quality=88); print("  ", (OUT / dosya).relative_to(KOK))
print("Kontak sayfaları:"); serit(range(0, min(90, n), 3), "serit_ilk.jpg")
tum = list(range(0, n, 10))
for i in range(0, len(tum), 40): serit(tum[i:i + 40], f"serit_{i // 40 + 1}.jpg")
