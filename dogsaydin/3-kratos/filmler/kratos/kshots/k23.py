"""k23  "Bu kez katil sen değilsin."  THE MIRROR OF k6.  The same old Norse face in the same framing and the same slow push as k6, but now
by the pyre at night: the fire off-screen right lights his tattoo side orange, the scar side falls into the cold blue of the snow.
k6 lifted his eyes to us on 'katil' in a hard stare; here it runs the other way: he is looking at the fire, grief in the brows, and on
'katil' his eyes go down, on 'değilsin' they close; a tear catches the firelight on its way down to the beard; one slow breath in the
cold air.  In the foreground, out of focus, the back of the boy's head and his fur-collared shoulder: the son is with him.
Helpers: kr/odun_bg.py (plate23), kr/odun_set.py (boy23), kr/kratos.py."""
import numpy as np, math, cv2, os
from motor import W, H, onbellek, hizli
from motor.paint import rgb, f32, smooth
from motor.comp import cam2d, lerp_keys, radial, blur, screen, bokeh, ease
from motor.fx_core import put, noise
from motor.fx_air import snow
from motor.fx_fire import embers
from motor.karakter import rim
from motor.kit import para
from kr.zaman import LEN, at
from kr import kratos as KR, odun_bg as OB, odun_set as O

# the pyre light on the face: an orange key from screen right (his tattoo side), a cold blue night for the shadow planes
PYRE = dict(base_palette='snow', key=(.88, .0, .32), t0=-.02, t1=.44, base='#d0a896', shade='#5c6a9c', deep='#262c4c', gain=(1.62, 1.12, .78),
            rim='#ffd8a8', rim2='#ff8a3a', cool='#6c86c4', cool_amt=.50, rim_amt=1.2, line='#120e18', spec='#fff0d8')


def cached(name, fn): return onbellek.npy(name, fn)                       # cache/<name>.npy


def puff_tex():
    from motor.paint import fbm
    h, w = 420, 560; n = fbm(h, w, (90, 40, 16), (1, .6, .35), seed=33); n2 = fbm(h, w, (60, 22), (1, .5), seed=34)
    return np.dstack([n, n2])


class Shot:
    id = 'k23'; n = LEN['k23']; finish = dict(bloom=.32, bloom_thr=.78, vig=.22, grain=.012, halation='#ffc8a0', soft=.10)

    def setup(self):
        self.plate = cached('k23_forest', OB.plate23); self.tex = cached('k23_puff', puff_tex)
        self.boy = cached('k23_boy', lambda: bokeh(O.boy23(), 13., 1.0))
        self.f_kez = at('k23', 16, 'kez'); self.f_kat = at('k23', 16, 'katil'); self.f_sen = at('k23', 16, 'sen'); self.f_deg = at('k23', 16, 'değilsin')
        self.f_end = at('k23', 16, 'değilsin', 'end')

    # ------------------------------------------------------------ performance
    def lower(self, f):
        """0 = eyes on the fire, 1 = eyes down.  Starts on 'katil', lands on 'sen'."""
        t = float(np.clip((f - self.f_kat) / max(1., self.f_sen + 2 - self.f_kat), 0, 1)); return t * t * (3 - 2 * t)

    def close(self, f):
        """the lids close slowly from 'değilsin' and stay closed (a little life in them)"""
        t = float(np.clip((f - self.f_deg - 1) / 10., 0, 1)); return .92 * t * t * (3 - 2 * t)

    def flick(self, f):
        t = f / 24.; return 1 + .09 * noise(t * 4.1, 3., 0, 5) + .05 * noise(t * 10.5, 1., 0, 6)

    def puff(self):
        """one long exhale after 'değilsin', ~16 frames: age 0..1 or None"""
        return self.f_deg + 2, 16.

    def frame(self, f):
        fk = self.flick(f)
        z = float(lerp_keys(f, [(0, 1.0), (self.n - 1, 1.048)])); rot = float(lerp_keys(f, [(0, .006), (self.n - 1, -.008)]))
        dx = float(lerp_keys(f, [(0, -8.), (self.n - 1, 12.)])); dy = float(lerp_keys(f, [(0, 6.), (self.n - 1, -6.)]))
        c, s_ = math.cos(rot), math.sin(rot)
        def cp(x, y):
            x, y = (x - W / 2 + dx) * z, (y - H / 2 + dy) * z; return W / 2 + x * c - y * s_, H / 2 + x * s_ + y * c
        img = cam2d(self.plate, self.plate.shape[1] / 2 - dx * .35 + f * .25, self.plate.shape[0] / 2 - dy * .3, z * .985, rot * .6)
        img = img * (1 + (fk - 1) * 1.4 * np.clip((np.arange(W, dtype=f32) - 900) / 1000., 0, 1))[None, :, None]
        img = put(img, embers(f, 34, 31, box=(1500, 300, 2050, 1150), wind=(-170., -110.), pal=O.FP, near=.45, size=1.0, life=3.2, swirl=50., gain=.8))
        sn = snow(f + 300, n=(300, 130, 24, 0), wind=24., fall=64., seed=3, near=False, op=.75, col='#c8d2ec', shade='#5e6e98')
        wr = np.clip((np.arange(W, dtype=f32) - 800) / 1100., 0, 1)[None, :, None]
        sn[..., :3] = sn[..., :3] * (1 - wr * .7) + sn[..., :3] * rgb('#ffc08a') * wr * .7
        img = put(img, sn)                                                                               # snow behind him
        # ---- Kratos, old, by the pyre: eyes on the fire, lowered on 'katil', closed on 'değilsin'
        lw_ = self.lower(f); cl = self.close(f)
        br = 0.; p0, pl = self.puff(); a_ = (f - p0) / pl
        if 0 <= a_ <= 1: br = math.sin(min(1., a_ * 2.5) * math.pi * .5) * .5 * (1 - a_)
        sway = .004 * math.sin(f * .21) + .003 * math.sin(f * .53 + 1)
        pitch = -.06 - .14 * lw_ - .05 * cl + sway; yaw = -.24 + .02 * lw_ + .5 * sway; roll = .035 * lw_ + rot
        e = KR.ex('grief', 'calm', .0); e['frown'] = max(e['frown'], .9); e['lid'] = .44 - .14 * lw_; e['gy'] = -.012 - .02 * lw_
        cx, cy = cp(1000, 446 + 10 * lw_)
        d = KR.draw(cx, cy, 330 * z, yaw=yaw, pitch=pitch, roll=roll, f=f, era='norse', skin=1., tat=1., beard='full', grey=.55, expr=e,
                    look=(.034 * (1 - lw_) + .012, .004 - .028 * lw_), blink=cl, light=PYRE, body='bust', scar=True, seed=11, tears=.55 + .3 * lw_,
                    breath=br, grit=.6, snowy=.45)
        X = (np.arange(W, dtype=f32)[None, :] - cx) / (330 * z * 1.8); fl = (1 + (fk - 1) * 1.8 * np.clip(X + .2, 0, 1))[..., None]
        fo = lambda L: para(L, (cx + 380 * z, cy + 460 * z), (cx - 320 * z, cy - 640 * z), [(0, '#ffffff'), (.45, '#e2dce6'), (1, '#9aa2cc')])   # the fire light falls off
        img = KR.put(img, dict(layers=[fo(np.dstack([L[..., :3] * fl, L[..., 3:]])) for L in d['layers']]))
        img = self.tear(img, f, d, z)
        mo = d['pts']['mouth']
        if 0 <= a_ <= 1: img = self.breath(img, mo, a_, z)
        # ---- the boy near the lens, out of focus: the back of his head and his shoulder, the fire on his right edge
        zb = 1 + (z - 1) * 1.7; bx, by = (dx * 1.6) * zb, (dy * 1.6) * zb
        B = cv2.warpAffine(self.boy, np.float32([[zb, 0, (1 - zb) * 300 + bx], [0, zb, (1 - zb) * 900 + by]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        B = rim(B, -26, 4, '#ff9a5a', .55 * min(1.1, fk), 10.)
        B = rim(B, 14, 6, '#4a5c90', .35, 8.)
        img = hizli.ustune(img, B)
        img = put(img, snow(f + 300, n=(0, 34, 22, 7), wind=30., fall=100., seed=8, near=True, op=1., col='#dfe6f6', shade='#7a88b0'))   # snow in front
        img = screen(img, radial(W + 120, 640, 1100, 900, 1.6)[..., None] * rgb('#ff8a48') * .16 * fk)                        # the fire's spill
        return np.clip(img, 0, 3.).astype(f32)

    def tear(self, img, f, d, z):
        """one tear from his left eye (the fire side): it wells on 'sen', runs down the cheek into the beard, catching the firelight"""
        t0 = self.f_sen + 1; T = (f - t0) / 15.
        if T < 0: return img
        fx = d['fx']; T = min(T, 1.)
        path = np.array([(.36, -.10), (.38, -.18), (.385, -.28), (.39, -.38), (.40, -.46)])
        u = T ** 1.4 * (len(path) - 1); i = min(int(u), len(path) - 2); q = path[i] + (path[i + 1] - path[i]) * (u - i)
        trail = np.vstack([path[:i + 1], q[None]])
        P = fx.P(trail, .02); head = fx.P(q[None], .025)[0]
        from motor.ink import Cel
        C = Cel(ss=2); k = fx.k if hasattr(fx, 'k') else z
        fade = 1 - smooth(.85, 1., T) * .6
        if len(P) >= 2: C.line(P, 4.0 * z, '#ffe0b8', taper=(.6, .2), press=.2, seed=3, tremor=.1, alpha=.45 * fade)
        a = np.linspace(0, 2 * math.pi, 16, endpoint=False); R = 9. * z
        drop = np.c_[head[0] + R * .75 * np.cos(a), head[1] + R * np.sin(a) * np.where(np.sin(a) > 0, 1.15, .8)]
        C.fill(drop, '#c08a70', .9 * fade); C.fill((drop - head) * .55 + head + [R * .25, -R * .2], '#fff6e6', fade)
        C.line(np.vstack([drop, drop[:1]])[4:13], 1.4 * z, '#2a1a20', taper=(.3, .3), seed=5, alpha=.6 * fade)
        L = C.layer(); return img * (1 - L[..., 3:4]) + L[..., :3]

    def breath(self, img, mo, a, z):
        """one exhale: soft vapour leaving the mouth, rising to screen left (away from the fire), warm on its fire side; only brightens"""
        e = 1 - (1 - a) ** 1.8; R = (70 + 220 * e) * z
        cx = mo[0] - (60 + 260 * e) * z; cy = mo[1] - (20 + 160 * e) * z
        x0, y0 = int(max(0, cx - R * 2.4)), int(max(0, cy - R * 1.8)); x1, y1 = int(min(W, cx + R * 2.4)), int(min(H, cy + R * 1.8))
        if x1 - x0 < 8 or y1 - y0 < 8: return img
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(f32); m = np.zeros_like(xx); r = np.random.default_rng(40)
        for j in range(5):
            t = j / 4.; ox = (.9 - 1.5 * t) * R * (.55 + .45 * e) + r.normal(0, .12) * R; oy = (.45 - .8 * t) * R * .6 + r.normal(0, .1) * R
            rx, ry = R * (.55 + .35 * r.random()) * (1.1 - .3 * t), R * (.32 + .22 * r.random()) * (1.1 - .3 * t)
            m = np.maximum(m, np.exp(-(((xx - cx - ox) / rx) ** 2 + ((yy - cy - oy) / ry) ** 2) * 1.6) * (.65 + .35 * r.random()))
        tx = cv2.resize(self.tex[..., 0], (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR); tx = cv2.GaussianBlur(tx, (0, 0), 3 + R * .06)
        m = m * (.55 + .45 * np.clip(tx * 1.4, 0, 1)); m = cv2.GaussianBlur(m, (0, 0), 2 + R * .05)
        fade = min(1., a * 5.) * (1 - a) ** 1.1; warm = np.clip(.55 + (xx - cx) / (R * 3.), 0, 1)
        al = np.clip(m * fade * (.85 + .25 * warm), 0, .55)[..., None]
        col = rgb('#c8d2ee') * (1 - warm[..., None]) + rgb('#ffd2a8') * warm[..., None]
        out = img.copy(); out[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - al) + col * al
        return out
