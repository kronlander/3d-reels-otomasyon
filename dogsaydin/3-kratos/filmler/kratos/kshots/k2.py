"""k2  "kardeşinin izlerini kendi derine kazırdın."  Young Kratos in a forge tent, extreme close-up, his left side to us.
The red tattoo paints itself on from the crown on "izlerini", runs down round the eye, cheek, jaw and neck (wet at the front);
he endures it with his eyes squeezed and teeth clenched, and on "kazırdın" the eyes open into a glare.  Ember key from low right."""
import numpy as np, math, cv2, os
from motor import W, H, onbellek
from motor.paint import rgb, ramp, grid, fbm, repaint, smooth, f32
from motor.comp import cam2d, lerp_keys, ease, radial, blur, screen
from motor.fx_core import put, h1
from motor.fx_fire import embers
from motor.ink import Cel
from kr.zaman import LEN, at
from kr import kratos as KR

PAD = 1.14                                                    # plates are painted larger than the frame for the camera


def cached(name, fn): return onbellek.npy(name, fn)                       # cache/<name>.npy


def tent_plate():
    """dark tent wall lit by a forge low right: hanging canvas folds, soot, a hot glow, gouache"""
    h, w = int(H * PAD), int(W * PAD); x, y = grid(h, w); X, Y = x / w, y / h
    n = fbm(h, w, (300, 120, 46), (1, .55, .3), seed=21); n2 = fbm(h, w, (90, 30), (1, .5), seed=22)
    fold = .5 + .5 * np.sin(X * 15.5 + 1.4 * n + 3.0 * Y) * np.sin(X * 6.1 - .8)                       # vertical canvas folds
    g = ramp(np.clip(.55 * Y + .25 * fold + .16 * n, 0, 1), [(0, '#140607'), (.35, '#2a0d0c'), (.6, '#3a1210'), (1, '#5a1e14')])
    fr = np.exp(-(((X - .92) / .36) ** 2 + ((Y - 1.02) / .40) ** 2))                                   # forge glow, low right
    g = g + (fr * (.6 + .4 * fold))[..., None] * rgb('#ff7a2a') * .75 + (fr ** 3)[..., None] * rgb('#ffc070') * .45
    g = g * (1 - .45 * np.exp(-(((X - .12) / .30) ** 2 + ((Y - .15) / .35) ** 2)))[..., None]          # deep corner top left
    sm = smooth(.55, .9, n2 + .3 * Y); g = g * (1 - .25 * sm)[..., None]
    g = repaint(np.clip(g, 0, 1.4), (34, 16, 8), seed=5)
    return blur(g, 6.)


def bokeh_plate():
    """out-of-focus embers and lamp sparks: soft uneven discs (additive light)"""
    h, w = int(H * PAD), int(W * PAD); L = np.zeros((h // 2, w // 2, 3), f32); r = np.random.default_rng(8)
    for i in range(46):
        x, y = r.uniform(0, w / 2), r.uniform(0, h / 2) * .9 + h * .05; R = r.uniform(8, 46) * (1.4 if x > w * .3 else 1.)
        b = (.25 + .75 * r.random()) * (.5 + .5 * (x / (w / 2))); c = rgb('#ff8a3a') if r.random() < .6 else rgb('#ffc068')
        m = np.zeros((h // 2, w // 2), np.uint8); a = np.linspace(0, 2 * math.pi, 9)[:-1] + r.uniform(0, 1)
        cv2.fillPoly(m, [np.round(np.c_[x + R * np.cos(a), y + R * np.sin(a)] * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
        mm = cv2.GaussianBlur(m.astype(f32) / 255., (0, 0), 1.2 + R * .06); L += mm[..., None] * c * b * .30
    return cv2.resize(L, (w, h), interpolation=cv2.INTER_LINEAR)


class Shot:
    id = 'k2'; n = LEN['k2']; finish = dict(bloom=.34, bloom_thr=.74, vig=.22, grain=.013, halation='#ffb28a')

    def setup(self):
        self.plate = cached('k2_tent', tent_plate); self.bok = cached('k2_bokeh', bokeh_plate)
        self.f_iz = at('k2', 1, 'izlerini'); self.f_kz = at('k2', 1, 'kazırdın'); self.f_end = at('k2', 1, 'kazırdın', 'end')

    # ------------------------------------------------------------ timing
    def tattoo(self, f):
        """crown -> forward over brow, eye, cheek, jaw, neck; complete by the end of the line.  The back part creeps the other way."""
        a, b = self.f_iz, self.f_end - 2
        q = float(np.clip((f - a) / max(1., b - a), 0, 1)); q = .55 * q + .45 * (q * q * (3 - 2 * q))             # steady, eased ends
        T = KR.TAT; u1 = T['crown'] + (T['neck'] + .035 - T['crown']) * q
        u0 = max(0., T['crown'] - .16 * q) if f >= a else T['crown']
        return (u0, u1) if f >= a else (T['crown'], T['crown'])

    def face(self, f):
        t = float(np.clip((f - (self.f_kz - 2)) / 6., 0, 1))                                                 # eyes open on "kazirdin"
        e = KR.ex('pain', 'glare', t)
        e['shut'] = max(0., e['shut'] - .15 * t)
        if f < self.f_kz - 2:                                                                               # it hurts more as it reaches the eye
            g = float(np.clip((f - 10) / 14., 0, 1)); e['nosew'] = .55 + .35 * g; e['snarl'] = .40 + .25 * g
        return e

    def cam(self, f):
        z = float(lerp_keys(f, [(0, 1.0), (self.n - 1, 1.042)])); rot = float(lerp_keys(f, [(0, -.010), (self.n - 1, .014)])); dx = float(lerp_keys(f, [(0, 10.), (self.n - 1, -14.)]))
        return z, rot, dx

    def frame(self, f):
        z, rot, dx = self.cam(f); c, s_ = math.cos(rot), math.sin(rot)
        def cp(x, y):                                                     # world (frame-centred) -> screen under the camera
            x, y = (x - W / 2 + dx) * z, (y - H / 2) * z; return W / 2 + x * c - y * s_, H / 2 + x * s_ + y * c
        fl = .88 + .08 * math.sin(f * .9) + .05 * math.sin(f * 2.3 + 1) + .03 * math.sin(f * 4.1)                  # forge flicker
        img = cam2d(self.plate, self.plate.shape[1] / 2 - dx * .4, self.plate.shape[0] / 2, z * .98, rot) * (.50 + .06 * fl)
        img = img + cam2d(self.bok, self.bok.shape[1] / 2 - dx * .25 - f * .6, self.bok.shape[0] / 2 + f * .35, z * .99, rot) * fl * .55
        # ---- Kratos, young: tan, no beard, no scar yet.  3/4 with his left (tattoo) side to us, eyes at ~40 % from the top, crown cut
        t_in = float(np.clip((f - (self.f_kz - 3)) / 8., 0, 1)); t_in = t_in * t_in * (3 - 2 * t_in)
        tr = 0. if f >= self.f_kz - 1 else 1.; jit = (f // 2) * 2
        pitch = -.10 + .07 * t_in + .005 * tr * math.sin(jit * 1.9); yaw = -.56 + .05 * t_in + .004 * tr * math.sin(jit * 2.7 + 1); roll = .05 - .03 * t_in + rot
        cx, cy = cp(985, 432)
        d = KR.draw(cx, cy, 520 * z, yaw=yaw, pitch=pitch, roll=roll, f=f, era='greek', skin=0., tat=self.tattoo(f), beard='none', expr=self.face(f),
                    light='tent', body='bust', scar=False, seed=7, look=(.0, .01 * t_in), wet=.075, age=0., sweat=0., grit=.8)
        img = KR.put(img, d)
        tf = d['pts'].get('tat_front')
        if tf is not None:                                                # the wet front catches the forge light
            img = screen(img, (radial(tf[0], tf[1], 80 * z, 80 * z, 2.2) * (.26 + .10 * math.sin(f * 1.7)))[..., None] * rgb('#ff9a6a'))
        img = screen(img, (radial(1900, 1120, 760, 560, 2.0) * .40 * fl)[..., None] * rgb('#ff6a22'))
        img = put(img, embers(f, 56, seed=12, box=(-100, 200, W + 100, H + 300), wind=(-30., -150.), near=.18, size=1.2, gain=1.0 * fl))
        return np.clip(img, 0, 3.).astype(f32)
