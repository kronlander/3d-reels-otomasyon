"""python tools/bak.py k3 [k4 ...] [--n 12] [--film ad]   çizilmiş out/<çekim>.mkv → qa/ses/<çekim>.jpg: karelerin üstünde kare numarası, saniye ve
o an söylenen kelime.  Ekrana art arda kareler arasındaki ortalama farkı da yazar (donmuş ya da sıçrayan kareyi bulmak için)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortam                                                    # noqa: E402
ortam.kur()
import cv2                                                      # noqa: E402
import numpy as np                                              # noqa: E402
from kr.zaman import LINE, START, LEN, FPS                      # noqa: E402

a = sys.argv[1:]; n = 12
if '--n' in a: i = a.index('--n'); n = int(a[i + 1]); del a[i:i + 2]
if not a: sys.exit(__doc__)
W = [w for l in LINE for w in l['words']]
for s in a:
    if not os.path.exists(f'out/{s}.mkv'): sys.exit(f'HATA: out/{s}.mkv yok. Önce: python tools/render.py {s}')
    c = cv2.VideoCapture(f'out/{s}.mkv'); F = []
    while True:
        ok, x = c.read()
        if not ok: break
        F.append(cv2.resize(x, (640, 360), interpolation=cv2.INTER_AREA))
    d = [float(np.abs(F[i + 1].astype(np.int16) - F[i]).mean()) for i in range(len(F) - 1)]
    T = []
    for f in np.unique(np.linspace(0, len(F) - 1, n).round().astype(int)):
        t = (START[s] + f + .5) / FPS; w = next((q['w'] for q in W if q['start'] <= t < q['end']), '-')
        x = F[f].copy(); w = w.translate(str.maketrans('ığüşöçİĞÜŞÖÇ…', 'igusocIGUSOC.')); cv2.rectangle(x, (0, 0), (300, 30), (0, 0, 0), -1); cv2.putText(x, f'{f} {t:.2f} {w}', (6, 22), 0, .62, (255, 255, 255), 1, cv2.LINE_AA); T.append(x)
    while len(T) % 4: T.append(np.zeros_like(T[0]))
    ortam.resim_yaz(f'qa/ses/{s}.jpg', np.vstack([np.hstack(T[i:i + 4]) for i in range(0, len(T), 4)]), 84)
    print(s, len(F), 'kare (çizelge %d)' % LEN[s], 'fark en az %.2f, tipik %.2f, en çok %.2f (kare %d)' % (min(d), float(np.median(d)), max(d), int(np.argmax(d)) + 1), 'donmuş:', [i + 1 for i, v in enumerate(d) if v < .15][:12])
