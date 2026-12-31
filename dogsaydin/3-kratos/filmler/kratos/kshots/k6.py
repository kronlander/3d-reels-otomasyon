"""k6  "Bu kez... katil sen değilsin."  Old Norse Kratos, close-up head and shoulders in falling snow.
Grey beard, pale weathered skin, faded tattoo, scar, fur mantle.  He looks down (at a palm off frame) until "katil", his eyes lift slowly
to the camera by "sen" and hold a hard grieving stare; one blink near the end.  Two breath puffs in the cold air.
Cold blue light, low warm sun rim from screen left, out-of-focus snowy pines behind.  Slow push-in."""
import numpy as np, math, cv2, os
from motor import W, H, onbellek
from motor.paint import rgb, ramp, grid, fbm, repaint, smooth, f32
from motor.comp import cam2d, lerp_keys, radial, blur, screen
from motor.fx_core import put
from motor.fx_air import snow
from kr.zaman import LEN, at
from kr import kratos as KR

PAD = 1.12


def cached(name, fn): return onbellek.npy(name, fn)                       # cache/<name>.npy


def pine(m, x, y, h, w, r):
    """one pine silhouette as stacked drooping tiers into mask m (uint8, 4-bit subpixel)"""
    tiers = int(7 + h / 70)
    for i in range(tiers):
        u = i / (tiers - 1); ty = y - h * (.08 + .92 * u); bw = w * (1 - u) ** .9 * (.55 + .45 * r.random()) + 6
        top = ty - h * .16; P = np.array([(x, top), (x + bw * .55, ty - h * .03), (x + bw, ty + h * .03), (x + bw * .4, ty + h * .015), (x, ty + h * .05),
                                          (x - bw * .4, ty + h * .015), (x - bw, ty + h * .03), (x - bw * .55, ty - h * .03)])
        cv2.fillPoly(m, [np.round(P * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    cv2.rectangle(m, (int((x - 5) * 16), int((y - h * .1) * 16)), (int((x + 5) * 16), int(y * 16)), 255, -1, cv2.LINE_AA, 4)


def forest_plate():
    """cold sky, a low sun haze from the left, three depths of snowy pines, heavily out of focus"""
    h, w = int(H * PAD), int(W * PAD); x, y = grid(h, w); X, Y = x / w, y / h
    n = fbm(h, w, (260, 90), (1, .5), seed=61)
    g = ramp(np.clip(Y + .1 * n, 0, 1), [(0, '#5a6b90'), (.45, '#7c8db0'), (.75, '#a3aec6'), (1, '#c4cbda')])
    sun = np.exp(-(((X + .05) / .42) ** 2 + ((Y - .58) / .30) ** 2))                                   # low sun off frame left
    g = g * (1 - .35 * sun[..., None]) + sun[..., None] * rgb('#ffcf9e') * .55 + (sun ** 4)[..., None] * rgb('#fff0d6') * .35
    r = np.random.default_rng(4)
    for depth, (cnt, hh, ww, col, snowc, y0) in enumerate(((22, (300, 520), (70, 120), '#6a7999', '#c9d1e2', .66), (14, (520, 820), (110, 170), '#3c4865', '#b8c2d6', .82),
                                                          (8, (800, 1250), (170, 260), '#1d2539', '#a4afc6', 1.02))):
        m = np.zeros((h, w), np.uint8); sm = np.zeros((h, w), np.uint8)
        for i in range(cnt):
            px = r.uniform(-.05, 1.05) * w
            if depth == 2 and .30 < px / w < .72: px = r.choice((r.uniform(-.05, .28), r.uniform(.74, 1.05))) * w      # keep his silhouette clear
            pine(m, px, y0 * h + r.uniform(-30, 30), r.uniform(*hh), r.uniform(*ww), r)
        nz = fbm(h, w, (40, 14), (1, .6), seed=70 + depth)
        A = m.astype(f32) / 255.; ys = np.roll(A, 10, 0); top = np.clip(A - ys, 0, 1)                        # snow sits on the upper sides of the tiers
        S = np.clip(cv2.GaussianBlur(top, (0, 0), 6) * 3. * (.6 + .6 * nz), 0, 1) * A
        layer = rgb(col) * (1 - S[..., None]) + rgb(snowc) * S[..., None]
        haze = .55 - .2 * depth; sky = g.copy()
        layer = layer * (1 - haze) + sky * haze
        b = (5, 11, 22)[depth]; A = cv2.GaussianBlur(A, (0, 0), b); layer = cv2.GaussianBlur(layer, (0, 0), b)
        g = g * (1 - A[..., None]) + layer * A[..., None]
    dk = np.exp(-(((X - .74) / .16) ** 2 + ((Y - .42) / .40) ** 2)); g = g * (1 - .42 * dk[..., None])            # dark firs where the breath drifts
    g = g * (1 - .12 * sun[..., None]) + (sun ** 2)[..., None] * rgb('#ffb680') * .18                     # sun bloom wraps the trunks
    ground = smooth(.86, 1., Y); g = g * (1 - ground[..., None] * .5) + ground[..., None] * rgb('#e6e9f0') * .5
    return repaint(np.clip(g, 0, 1.2), (30, 14, 8), seed=9)


def puff_tex():
    h, w = 420, 560; x, y = grid(h, w); n = fbm(h, w, (90, 40, 16), (1, .6, .35), seed=33); n2 = fbm(h, w, (60, 22), (1, .5), seed=34)
    return np.dstack([n, n2])


class Shot:
    id = 'k6'; n = LEN['k6']; finish = dict(bloom=.30, bloom_thr=.80, vig=.16, grain=.012, halation='#ffe2c8')

    def setup(self):
        self.plate = cached('k6_forest', forest_plate); self.tex = cached('k6_puff', puff_tex)
        self.f_kez = at('k6', 5, 'kez'); self.f_kat = at('k6', 5, 'katil'); self.f_sen = at('k6', 5, 'sen'); self.f_deg = at('k6', 5, 'değilsin')
        self.f_end = at('k6', 5, 'değilsin', 'end')

    # ------------------------------------------------------------ performance
    def lift(self, f):
        """0 = looking down at the palm, 1 = eyes on the camera.  Starts on 'katil', lands on 'sen'."""
        t = float(np.clip((f - self.f_kat) / max(1., self.f_sen + 1 - self.f_kat), 0, 1)); return t * t * (3 - 2 * t)

    def blink(self, f):
        b0 = self.f_end + 3                                                     # one slow blink after the line
        if b0 + 6 >= self.n: b0 = self.n - 8
        t = (f - b0) / 5.
        return float(max(0., 1 - abs(t * 2 - 1))) ** .7 if 0 <= t <= 1 else 0.

    def puffs(self, f):
        """two exhales, ~12 frames each: (index, age 0..1)"""
        out = []
        for i, f0 in enumerate((self.f_kez - 3, self.f_deg - 1)):
            a = (f - f0) / 12.
            if 0 <= a <= 1: out.append((i, a))
        return out

    def frame(self, f):
        z = float(lerp_keys(f, [(0, 1.0), (self.n - 1, 1.048)])); rot = float(lerp_keys(f, [(0, .006), (self.n - 1, -.008)]))
        dx = float(lerp_keys(f, [(0, -8.), (self.n - 1, 12.)])); dy = float(lerp_keys(f, [(0, 6.), (self.n - 1, -6.)]))
        c, s_ = math.cos(rot), math.sin(rot)
        def cp(x, y):
            x, y = (x - W / 2 + dx) * z, (y - H / 2 + dy) * z; return W / 2 + x * c - y * s_, H / 2 + x * s_ + y * c
        img = cam2d(self.plate, self.plate.shape[1] / 2 - dx * .35 + f * .25, self.plate.shape[0] / 2 - dy * .3, z * .985, rot * .6)
        img = put(img, snow(f + 300, n=(380, 170, 30, 0), wind=30., fall=70., seed=3, near=False, op=.85))       # snow behind him
        # ---- Kratos, old: looks down, then lifts his eyes on "katil" and holds
        lt = self.lift(f); late = float(np.clip((f - self.f_sen) / 10., 0, 1))
        br = 0.
        for i, a in self.puffs(f): br = max(br, math.sin(min(1., a * 3.) * math.pi) * .6)
        sway = .004 * math.sin(f * .21) + .003 * math.sin(f * .53 + 1)
        pitch = -.29 + .27 * lt + sway; yaw = -.20 + .03 * lt + .5 * sway; roll = .03 - .03 * lt + rot
        e = KR.ex('grief', 'glare', .25 + .35 * lt); e['lid'] = .20 + (e['lid'] - .20) * lt; e['gy'] = -.032 * (1 - lt); e['frown'] = max(e['frown'], .8)
        cx, cy = cp(1000, 446 + 12 * (1 - lt))
        d = KR.draw(cx, cy, 330 * z, yaw=yaw, pitch=pitch, roll=roll, f=f, era='norse', skin=1., tat=1., beard='full', grey=.55, expr=e,
                    look=(.0, -.020 * (1 - lt) + .004 * late), blink=self.blink(f), light='snow', body='bust', scar=True, seed=11, tears=.35 * lt, breath=br, grit=.6, snowy=.8)
        img = KR.put(img, d)
        # ---- breath: two puffs of vapour from the mouth, drifting up and left, catching the sun
        mo = d['pts']['mouth']
        for i, a in self.puffs(f):
            img = self.puff(img, mo, a, i, z)
        img = put(img, snow(f + 300, n=(0, 40, 26, 9), wind=38., fall=110., seed=8, near=True, op=1.))             # snow in front
        return np.clip(img, 0, 3.).astype(f32)

    def puff(self, img, mo, a, i, z):
        """vapour: a few soft white wisps that leave the mouth, expand, rise to one side and fade; no edges, never grey.
        Lerped toward white (only brightens), a touch warmer and brighter on the sun side (left)"""
        e = 1 - (1 - a) ** 1.8; R = (70 + 220 * e) * z
        cx = mo[0] + (90 + 300 * e) * z * (1 if i == 0 else .9); cy = mo[1] - (25 + 170 * e) * z
        x0, y0 = int(max(0, cx - R * 2.4)), int(max(0, cy - R * 1.8)); x1, y1 = int(min(W, cx + R * 2.4)), int(min(H, cy + R * 1.8))
        if x1 - x0 < 8 or y1 - y0 < 8: return img
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(f32); m = np.zeros_like(xx); r = np.random.default_rng(40 + i)
        for j in range(5):                                                          # wisps strung out along the drift
            t = j / 4.; ox = (-.9 + 1.5 * t) * R * (.55 + .45 * e) + r.normal(0, .12) * R; oy = (.45 - .8 * t) * R * .6 + r.normal(0, .1) * R
            rx, ry = R * (.55 + .35 * r.random()) * (1.1 - .3 * t), R * (.32 + .22 * r.random()) * (1.1 - .3 * t)
            m = np.maximum(m, np.exp(-(((xx - cx - ox) / rx) ** 2 + ((yy - cy - oy) / ry) ** 2) * 1.6) * (.65 + .35 * r.random()))
        tx = cv2.resize(self.tex[..., i], (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR); tx = cv2.GaussianBlur(tx, (0, 0), 3 + R * .06)
        m = m * (.55 + .45 * np.clip(tx * 1.4, 0, 1)); m = cv2.GaussianBlur(m, (0, 0), 2 + R * .05)
        fade = min(1., a * 5.) * (1 - a) ** 1.1; warm = np.clip(.55 - (xx - cx) / (R * 3.), 0, 1)
        al = np.clip(m * fade * (1.05 + .30 * warm), 0, .72)[..., None]
        col = rgb('#f8faff') * (1 - warm[..., None]) + rgb('#fff3e4') * warm[..., None]
        out = img.copy(); out[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - al) + col * al
        return out
