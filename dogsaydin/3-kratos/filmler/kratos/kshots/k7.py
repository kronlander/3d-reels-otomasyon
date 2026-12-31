"""k7: the rewind ("Ama şimdilik,").  The life runs backwards through the finished shots k6 -> k2, faster and faster: frames are
taken from the rendered out/kN.mkv (or drawn live if a shot is not rendered yet), smeared along the scrub direction, cut by
tracking bands, washed toward tape colour, streaked; the age counter (kr/ust.py) runs 99 -> 0 on top.  Last two frames flare
warm white into the lamp light of k8."""
import os, math, importlib
import numpy as np, cv2
from motor import W, H
from motor.paint import rgb, smooth, lum, f32
from motor.comp import blur, ease
from kr.zaman import LEN

SEG = [('k6', 5), ('k5', 5), ('k4', 4), ('k3', 4), ('k2', 4)]          # (source shot, frames of k7 it gets), oldest life first


def plan():
    """k7 frame -> (source shot, source frame); each segment plays its shot from the end to the start"""
    out = []; n = LEN['k7']; tot = sum(k for _, k in SEG); seg = [(s, max(1, round(k * n / tot))) for s, k in SEG]
    seg[-1] = (seg[-1][0], n - sum(k for _, k in seg[:-1]))
    for s, k in seg:
        L = LEN[s]
        for i in range(k): out.append((s, int(round((L - 1) * (1 - (i + .5) / k)))))
    return out


class Shot:
    id = 'k7'; n = LEN['k7']; finish = dict(bloom=.22, grain=.009, vig=.14, ca=1.8, soft=.05, lift=.0)

    def setup(self):
        self.plan = plan(); want = {}
        for s, f in self.plan: want.setdefault(s, set()).add(f)
        self.src = {}
        for s, fs in want.items():
            p = f'out/{s}.mkv'
            if os.path.exists(p):
                cap = cv2.VideoCapture(p); i = 0; last = max(fs)
                while i <= last:
                    ok, im = cap.read()
                    if not ok: break
                    if i in fs: self.src[s, i] = im[..., ::-1].astype(f32) / 255.
                    i += 1
                cap.release()
            missing = [f for f in fs if (s, f) not in self.src]
            if missing:                                                      # not rendered yet: draw those frames live
                from motor import comp
                from kr import ust
                S = importlib.import_module('kshots.' + s).Shot(); S.setup()
                for f in missing: self.src[s, f] = comp.finish(ust.apply(s, S.frame(f), f), f, **getattr(S, 'finish', {}))

    def frame(self, f):
        s, sf = self.plan[f]; img = self.src[s, sf].copy(); n = self.n; u = f / (n - 1)
        r = np.random.default_rng(700 + f)
        # scrub smear: the picture is dragged sideways, harder as the rewind speeds up
        k = int(6 + 26 * u); acc = np.zeros_like(img)
        for i in range(k): acc += np.roll(img, -i * (2 + int(4 * u)), axis=1)
        img = img * .35 + acc / k * .65
        # tape colour: less saturation, a cold cast in the shadows, lifted blacks
        L = lum(img)[..., None]; img = L + (img - L) * (.55 - .15 * u); img = img * rgb('#e8e2f2') + (1 - L) * rgb('#141a2c') * .25
        # tracking bands: a few rows slip sideways with a chroma split
        for b in range(3 + int(3 * u)):
            y0 = int(r.uniform(0, H - 40)); hgt = int(r.uniform(14, 70 + 60 * u)); dx = int(r.normal(0, 30 + 60 * u))
            band = img[y0:y0 + hgt]; band = np.roll(band, dx, axis=1); band[..., 0] = np.roll(band[..., 0], 6, axis=1); band[..., 2] = np.roll(band[..., 2], -6, axis=1)
            img[y0:y0 + hgt] = band * (1.05 + .1 * r.random())
        # bright scrub streaks and a rolling noise bar
        st = np.zeros((H, W), f32)
        for i in range(40 + int(60 * u)):
            y = int(r.uniform(0, H)); x0 = int(r.uniform(-200, W)); L_ = int(r.uniform(60, 600)); st[y:y + 1 + (r.random() < .2), max(0, x0):x0 + L_] = r.uniform(.3, 1.)
        st = cv2.GaussianBlur(st, (0, 0), sigmaX=6, sigmaY=.6)
        img = img + st[..., None] * rgb('#f4f0ff') * .55
        bar_y = int((f * 97) % (H + 160)) - 80; bar = np.exp(-((np.arange(H) - bar_y) / 26.) ** 2).astype(f32)[:, None, None]
        img = img * (1 - .25 * bar) + bar * .22 * r.random((H, W, 1)).astype(f32)
        # the hand-off into k8: a warm flare on the last two frames
        fl = smooth(n - 3, n - 1, f)
        if fl > 0: img = img * (1 - .45 * fl) + rgb('#ffcf8e') * .62 * fl
        return np.clip(img, 0, 1.4)
