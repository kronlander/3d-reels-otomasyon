"""k11 "Onun kırmızı lekelerini..."  A memory: Deimos's face close, warm amber-sepia, soft and dreamy (haze, halation, drifting
light motes).  He looks at his big brother with a small smile; on "kırmızı" the red birthmarks (the same path as Kratos's tattoo:
crown, round the left eye, down the cheek) warm a little; he turns slowly into three-quarter, birthmark side to us, so the cut to
k12 can dissolve his marks onto the teen Kratos's tattoo.  Camera: one slow eased push, a little drift."""
import numpy as np, math, cv2, os
from motor import W, H, onbellek
from motor.paint import rgb, ramp, grid, fbm, repaint, smooth, f32, lum
from motor.comp import cam2d, blur, radial, screen, over, bokeh
from motor.fx_core import noise
from motor.fx_air import motes
from kr.zaman import LEN, at
from kr import cocuk_yuz as Y

PAD = 1.12


def cached(name, fn): return onbellek.npy(name, fn)                       # cache/<name>.npy


def memory_plate():
    """a sunlit Spartan yard by day, far out of focus: warm sky, a pale wall band, the dark gap of a doorway, light blooms"""
    h, w = int(H * PAD), int(W * PAD); x, y = grid(h, w); X, Y_ = x / w, y / h
    n = fbm(h, w, (280, 100, 36), (1, .5, .25), seed=31)
    g = ramp(np.clip(Y_ + .08 * n, 0, 1), [(0, '#f4d6a0'), (.35, '#e8b878'), (.55, '#c88a54'), (.62, '#a8683e'), (1, '#6a3a22')])
    wall = smooth(.50, .54, Y_) * smooth(.80, .76, Y_)
    g = g * (1 - .30 * wall[..., None]) + wall[..., None] * rgb('#e6b27a') * .30
    door = np.exp(-(((X - .16) / .06) ** 2 + ((Y_ - .62) / .14) ** 4)); g = g * (1 - .55 * door[..., None])
    sun = np.exp(-(((X - .84) / .30) ** 2 + ((Y_ - .18) / .26) ** 2)); g = g + sun[..., None] * rgb('#fff0c8') * .45
    g = repaint(np.clip(g, 0, 1.2), (34, 16), seed=12)
    return blur(g, 16.)


def blooms():
    """soft light discs (sun through leaves), additive"""
    h, w = int(H * PAD), int(W * PAD); L = np.zeros((h // 2, w // 2, 3), f32); r = np.random.default_rng(14)
    for i in range(34):
        x, y = r.uniform(0, w / 2), r.uniform(0, h / 2 * .7); R = r.uniform(14, 60)
        m = np.zeros((h // 2, w // 2), np.uint8); a = np.linspace(0, 2 * math.pi, 9)[:-1] + r.uniform(0, 1)
        cv2.fillPoly(m, [np.round(np.c_[x + R * np.cos(a), y + R * np.sin(a)] * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
        mm = cv2.GaussianBlur(m.astype(f32) / 255., (0, 0), 1.5 + R * .05)
        L += mm[..., None] * rgb('#ffe2a8') * r.uniform(.15, .45) * (.5 + .8 * x / (w / 2))
    return cv2.resize(L, (w, h), interpolation=cv2.INTER_LINEAR)


def sepia(img, amt):
    l = lum(np.clip(img, 0, 2))[..., None]
    s = ramp(np.clip(l, 0, 1)[..., 0], [(0, '#2a140c'), (.35, '#5a3320'), (.7, '#c08a58'), (1, '#f6dcae')])
    return img * (1 - amt) + s * amt


class Shot:
    id = 'k11'; n = LEN['k11']
    finish = dict(bloom=.42, bloom_thr=.66, halation='#ffc890', vig=.30, grain=.016, soft=.34, lift=.03,
                  grade=('#24120c', (1.04, .98, .88), '#ffe0b0', .35), sat=.98)

    def setup(self):
        self.plate = cached('k11_mem', memory_plate); self.bl = cached('k11_bloom', blooms)
        self.fk = at('k11', 9, 'kırmızı'); self.fl = at('k11', 9, 'lekelerini')
        self.gx, self.gy = grid()

    def pose(self, f):
        n = self.n; u = float(np.clip(f / (n - 1), 0, 1)); e = u * u * (3 - 2 * u)
        turn = float(np.clip((f - 6) / (n - 10), 0, 1)); turn = turn * turn * (3 - 2 * turn)
        yaw = -.20 - .50 * turn; pitch = .06 - .03 * turn; roll = .03 - .05 * turn
        bl = math.exp(-((f // 2 * 2 - 18) / 1.6) ** 2)
        ex = dict(op=1., sad=.15, gx=.035 + .07 * turn, gy=-.01, smile=.85 + .15 * math.exp(-((f - self.fl - 4) / 6.) ** 2), blink=bl)
        glow = .16 * math.exp(-((f - self.fk - 3) / 4.5) ** 2) + .05 * smooth(self.fk, self.fk + 6, f)
        return yaw, pitch, roll, ex, glow

    def cam(self, f):
        u = f / (self.n - 1.); e = .7 * u * u * (3 - 2 * u) + .3 * u
        return 1.0 + .055 * e, 16. * e, -8. * e

    def frame(self, f):
        z, dx, dy = self.cam(f); t = f / 24.
        img = cam2d(self.plate, self.plate.shape[1] / 2 + dx * .4 + 6 * t, self.plate.shape[0] / 2 + dy * .4, .98 + (z - 1) * .4)
        img = img + cam2d(self.bl, self.bl.shape[1] / 2 + dx * .3 + 14 * t, self.bl.shape[0] / 2 + dy * .3 - 4 * t, .98 + (z - 1) * .5)
        yaw, pitch, roll, ex, glow = self.pose(f)
        hx, hy = (930 - dx - W / 2) * z + W / 2, (500 - dy - H / 2) * z + H / 2
        hd = Y.KidHead(hx, hy, 318 * z, yaw, pitch, roll)
        L = (.60, .06, .80)
        Lb = Y.bust(hd, L=L, drop=.22); img = over(img, Lb)
        D = Y.deimos(hd, ex, L=L, f=f, rim_dir=(-1., .25), rim_amt=1.1, mark_glow=glow)
        img = over(img, D['back']); img = over(img, D['face'])
        # the memory look: amber sepia over everything but the red marks, a warm haze, light wrapping the edges
        m = blur(D['mark'], 1.2)[..., None] * .80
        img = sepia(img, .62) * (1 - m) + img * m
        img = screen(img, (radial(1500, 180, 1100, 820, 1.6) * .32)[..., None] * rgb('#ffcf90'))
        img = img + motes(f, 70, 11, np.clip(radial(1300, 300, 1400, 1100, 1.2) * 1.4, 0, 1), '#fff0cf', (10., -6.), 1.6, .65)
        hz = (blur(np.clip(img - .55, 0, 2), 28) * .35)
        return np.clip(img + hz, 0, 3).astype(f32)
