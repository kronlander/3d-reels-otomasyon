# /// script
# requires-python = ">=3.10,<3.14"
# dependencies = ["pillow"]
# [tool.uv]
# exclude-newer = "2026-12-16T00:00:00Z"
# ///
# npm run kapak -- <ad> <kare> "<satırlar>" [y=260] [yakınlık=1] [cx=0.5] [cy=0.5]: cikti/<ad>_kapak.jpg
#   satırlar " / " ile ayrılır: "~küçük satır", "#sarı kutulu satır", "büyük beyaz satır". Instagram ızgarası için yazı y 240-1680 arasında.
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

KOK = Path(__file__).resolve().parents[1]
if len(sys.argv) < 4: sys.exit('Örnek: npm run kapak -- ornek 340 "~BU DÜKKANIN ÖNÜNDE / #HERKES SIRADA" 260 1.1 0.5 0.45')
ad, kare, spec = sys.argv[1], int(sys.argv[2]), sys.argv[3]; top = int(sys.argv[4]) if len(sys.argv) > 4 else 260
src, out = KOK / "cikti" / ad / f"kare_{kare:04d}.jpg", KOK / "cikti" / f"{ad}_kapak.jpg"
if not src.exists(): sys.exit(f"HATA: {src} yok. Önce altyazısız tam boy kare: npm run kare -- {ad} {kare} 1 sade")
zoom = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
cx = float(sys.argv[6]) if len(sys.argv) > 6 else 0.5
cy = float(sys.argv[7]) if len(sys.argv) > 7 else 0.5
W, H = 1080, 1920
img = Image.open(src).convert("RGB").resize((W, H))
if zoom > 1:
    w, h = W / zoom, H / zoom
    x0 = min(max(cx * W - w / 2, 0), W - w); y0 = min(max(cy * H - h / 2, 0), H - h)
    img = img.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((W, H), Image.LANCZOS)
img = ImageEnhance.Contrast(ImageEnhance.Color(img).enhance(1.12)).enhance(1.05)

lines = [l.strip() for l in spec.split("/")]
BIG = str(KOK / "public/fonts/Montserrat-Black.otf")
probe = ImageDraw.Draw(img)
def fit(text, size, maxw=960):
    while True:
        f = ImageFont.truetype(BIG, size)
        if probe.textlength(text, font=f) <= maxw or size <= 40: return f
        size -= 2
rows = []
for l in lines:
    kind = "box" if l.startswith("#") else "small" if l.startswith("~") else "big"
    t = l.lstrip("#~")
    f = fit(t, {"box": 128, "small": 82, "big": 120}[kind], 900 if kind == "box" else 960)
    asc, desc = f.getmetrics()
    rows.append((kind, t, f, asc + desc))
total = sum(h + (44 if k == "box" else 14) for k, _, _, h in rows)

assert top >= 200 and top + total < 1720, "yazı güvenli alanın dışında: y değerini değiştir ya da satırı kısalt"
# yazının arkasında yumuşak koyu bulut (okunurluk), kenarları sert değil
shade = Image.new("L", (W, H), 0); d = ImageDraw.Draw(shade)
d.rounded_rectangle((40, top - 70, W - 40, top + total + 60), radius=120, fill=150)
img = Image.composite(Image.new("RGB", (W, H)), img, shade.filter(ImageFilter.GaussianBlur(70)))

draw = ImageDraw.Draw(img)
y = top
for kind, t, f, h in rows:
    tw = draw.textlength(t, font=f)
    x = (W - tw) / 2
    if kind == "box":
        pad = 30
        draw.rounded_rectangle((x - pad + 8, y - 12 + 10, x + tw + pad + 8, y + h + 14 + 10), radius=26, fill=(0, 0, 0))
        draw.rounded_rectangle((x - pad, y - 12, x + tw + pad, y + h + 14), radius=26, fill=(255, 217, 59), outline=(0, 0, 0), width=7)
        draw.text((x, y), t, font=f, fill=(0, 0, 0))
        y += h + 44
    else:
        sw = max(7, f.size // 10)
        draw.text((x + 6, y + 8), t, font=f, fill=(0, 0, 0), stroke_width=sw, stroke_fill=(0, 0, 0))
        draw.text((x, y), t, font=f, fill=(255, 255, 255), stroke_width=sw, stroke_fill=(0, 0, 0))
        y += h + 14
img.save(out, quality=93)
print("Hazır:", out.relative_to(KOK))
