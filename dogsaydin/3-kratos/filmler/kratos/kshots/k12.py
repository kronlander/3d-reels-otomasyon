"""k12 "...kendi tenine işletiyorsun."  Teen Kratos (about 15: shaved head, tan, no beard, the scar already there) in near profile,
his LEFT side to us, sitting still in a lamp-lit room while an old tattooist's hand taps red pigment into him with a bronze needle.
The red band is already on the crown and grows down over the brow, round the eye, down the cheek to the jaw (wet at the front, the
needle always at the front).  He does not flinch: eyes open, a hard stare ahead, a small wince on each tap.
The first frames carry a fading ghost of Deimos's face from k11 in the same pose, so the birthmark lies on the tattoo's path.
Not k2 (k2: a self-drawing band, frontal-ish, eyes shut, in a forge tent).  Camera: slow push that drifts down with the needle."""
import numpy as np, math, cv2, os
from motor import W, H, onbellek
from motor.paint import rgb, ramp, grid, fbm, repaint, smooth, f32, lum
from motor.comp import cam2d, blur, radial, screen, over
from motor.fx_core import put, noise, h1
from motor.fx_fire import embers
from motor.fx_air import motes
from motor.ink import Cel
from kr.zaman import LEN, at
from kr import kratos as KR, cocuk_yuz as Y, cocuk_igne as IG

PAD = 1.12
LIGHT = dict(base_palette='tent', key=(.78, .22, .58))


def cached(name, fn): return onbellek.npy(name, fn)                       # cache/<name>.npy


def room_plate():
    """a dark mud-plaster room, the lamp glow upper right, a hanging cloth on the left, soot near the ceiling"""
    h, w = int(H * PAD), int(W * PAD); x, y = grid(h, w); X, Y_ = x / w, y / h
    n = fbm(h, w, (300, 110, 40, 14), (1, .55, .3, .15), seed=71)
    gl = np.exp(-(((X - .86) / .42) ** 2 + ((Y_ - .30) / .50) ** 2))
    g = ramp(np.clip(gl * .95 + .10 * n, 0, 1), [(0, '#0e0505'), (.25, '#220a08'), (.5, '#3a1210'), (.75, '#6a2a18'), (1, '#a8542a')])
    cloth = smooth(.30, .26, X) * (.5 + .5 * np.sin(X * 60 + 2 * n)) ** 2
    g = g * (1 - .35 * cloth[..., None]) + cloth[..., None] * rgb('#4a1410') * .25
    g = g * (1 - .3 * smooth(.25, 0., Y_))[..., None]
    g = repaint(np.clip(g, 0, 1.2), (34, 16, 8), seed=72)
    return blur(g, 9.)


def lamp_bokeh():
    h, w = int(H * PAD), int(W * PAD); L = np.zeros((h // 2, w // 2, 3), f32); r = np.random.default_rng(73)
    for i in range(26):
        x, y = r.uniform(.55, 1.0) * w / 2, r.uniform(.02, .7) * h / 2; R = r.uniform(10, 44)
        m = np.zeros((h // 2, w // 2), np.uint8); a = np.linspace(0, 2 * math.pi, 9)[:-1] + r.uniform(0, 1)
        cv2.fillPoly(m, [np.round(np.c_[x + R * np.cos(a), y + R * np.sin(a)] * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
        L += cv2.GaussianBlur(m.astype(f32) / 255., (0, 0), 1.4 + R * .05)[..., None] * (rgb('#ff8a3a') if r.random() < .6 else rgb('#ffc068')) * r.uniform(.15, .45)
    return cv2.resize(L, (w, h), interpolation=cv2.INTER_LINEAR)


def sepia(img, amt):
    l = lum(np.clip(img, 0, 2))[..., None]
    s = ramp(np.clip(l, 0, 1)[..., 0], [(0, '#2a140c'), (.35, '#5a3320'), (.7, '#c08a58'), (1, '#f6dcae')])
    return img * (1 - amt) + s * amt


class Shot:
    id = 'k12'; n = LEN['k12']
    finish = dict(bloom=.36, bloom_thr=.72, vig=.26, grain=.014, soft=.16, halation='#ffb28a', grade=('#160606', (1.03, .98, .92), '#ffd8a8', .24), sat=1.04)

    def setup(self):
        self.plate = cached('k12_room', room_plate); self.bok = cached('k12_bokeh', lamp_bokeh)
        self.fK = at('k12', 9, 'kendi'); self.fT = at('k12', 9, 'tenine'); self.fI = at('k12', 9, 'işletiyorsun'); self.fE = at('k12', 9, 'işletiyorsun', 'end')

    def tattoo(self, f):
        T = KR.TAT; q = float(np.clip((f - self.fK + 2) / max(1., self.fE - 4 - self.fK + 2), 0, 1)); q = .5 * q + .5 * q * q * (3 - 2 * q)
        return (0., T['brow'] - .02 + (T['jaw'] + .015 - T['brow'] + .02) * q)

    def taps(self, f):
        """needle lift (0 = in the skin) on a 4-frame cycle, and the wince that follows each tap"""
        ph = (f % 4) / 4.; lift = 0. if ph < .25 else math.sin((ph - .25) / .75 * math.pi) * 1.
        win = math.exp(-(f % 4) / 1.2)
        return lift, win

    def cam(self, f):
        u = f / (self.n - 1.); e = .7 * u * u * (3 - 2 * u) + .3 * u
        return 1.0 + .045 * e, -10. * e, 30. * e

    def frame(self, f):
        z, dx, dy = self.cam(f); t = f / 24.
        fl = 1 + .05 * noise(t * 5.5, 2.1, 0, 4) + .03 * noise(t * 13, 5., 0, 4)
        img = cam2d(self.plate, self.plate.shape[1] / 2 + dx * .4, self.plate.shape[0] / 2 + dy * .35, .98 + (z - 1) * .5) * (.85 + .15 * fl)
        img = img + cam2d(self.bok, self.bok.shape[1] / 2 + dx * .3 - 3 * t, self.bok.shape[0] / 2 + dy * .3 + 2 * t, 1. + (z - 1) * .6) * .7 * fl
        S = lambda x, y: ((x - W / 2 + dx) * z + W / 2, (y - H / 2 + dy) * z + H / 2)
        lift, win = self.taps(f)
        cx, cy = S(800, 420); s = 330 * z
        yaw = -.84 + .02 * math.sin(t * 1.1); pitch = -.07 - .015 * (f / self.n); roll = .045
        e = KR.ex('glare', 'pain', .16 + .22 * win * (f > self.fK)); e['sq'] = e['sq'] + .10 * win
        d = KR.draw(cx, cy, s, yaw, pitch, roll, f=f, era='greek', skin=0., tat=self.tattoo(f), beard='none', expr=e, look=(-.04, .0),
                    light=LIGHT, body=None, scar=True, seed=5, age=0., grit=.6, wet=.07, sweat=.25)
        fx = d['fx']
        # teen neck and shoulders under the head
        Ln = Cel(); L = KR.light_of(LIGHT); sk = KR.lit(L, KR.MAT['tan'])
        pal = dict(skin=sk, shade=sk * KR.C3(L['shade']) * .85, lite=np.clip(sk * 1.22, 0, 1), line=KR.C3(L['line']))
        IG.teen_neck(Ln, fx, s, pal, fx.k * 1.3, yaw, 11)
        from motor.karakter import rimlit
        Lnk = rimlit(Ln.layer(), -1., .1, dict(rim='#ffd08a', rim2='#ff6a1e'), fx.k * 1.3, .9, wide=20, hot=7)
        img = over(img, Lnk)
        img = KR.put(img, d)
        # Deimos's face from k11 fading on the same path (first frames)
        gh = .40 * (1 - smooth(0., 8., f))
        if gh > .01:
            hd1 = Y.KidHead(0, 0, 1., yaw, pitch, roll)
            e1, c1 = hd1.P([(.355, -.10)])[0], hd1.P3(np.array([[0, 1.15, 0]]))[0]
            eK, cK = d['pts']['eyeL'], d['pts']['crown']
            sd = np.hypot(*(eK - cK)) / max(1e-6, np.hypot(*(e1 - c1)))
            hd = Y.KidHead(eK[0] - e1[0] * sd, eK[1] - e1[1] * sd, sd, yaw, pitch, roll)
            D = Y.deimos(hd, dict(op=1., sad=.15, gx=.09, smile=.5), L=(.60, .06, .80), f=f, rim_amt=.6)
            G = D['face']; a = G[..., 3:4]; c = G[..., :3] / np.maximum(a, 1e-4)
            m = blur(D['mark'], 2.)[..., None]; c = sepia(c, .6) * (1 - m) + c * m
            a = blur(a[..., 0], 3.)[..., None] * (.45 + .55 * m)                             # the face a faint memory, the marks clearest
            c = blur(c, 1.5)
            img = img * (1 - a * gh) + c * a * gh
        # the tattooist's hand: needle at the wet front, tapping
        tf = d['pts'].get('tat_front')
        if tf is not None:
            ang = math.radians(-50); dvec = np.array([math.cos(ang), math.sin(ang)])
            tip = np.asarray(tf, float) + dvec * (3 + 18 * lift) * z
            Ch = Cel(); IG.hand_needle(Ch, tip, ang, 33. * z, 21, k=fx.k * 1.9)
            Lh = Ch.layer(); Lh = rimlit(Lh, -1., .2, dict(rim='#ffe0a8', rim2='#ff7a2a'), fx.k * 1.2, .9, wide=18, hot=6)
            img = over(img, Lh)
            hit = 1. - min(1., lift * 3)
            img = screen(img, (radial(tf[0], tf[1], 70 * z, 70 * z, 2.) * (.22 + .25 * hit))[..., None] * rgb('#ff9a6a'))
        # lamp light wash from the right, smoke-dust in it
        img = screen(img, (radial(1850, 200, 1100, 900, 1.8) * .30 * fl)[..., None] * rgb('#ff8a3a'))
        img = img + motes(f, 60, 9, np.clip(radial(1500, 300, 900, 800, 1.3) * 1.5, 0, 1), '#ffd2a0', (-6., -8.), 1.2, .6)
        return np.clip(img, 0, 3).astype(f32)
