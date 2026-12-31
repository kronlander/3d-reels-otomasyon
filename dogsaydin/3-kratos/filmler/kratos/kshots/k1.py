"""k1  "Kratos olarak doğsaydın,"  Night colonnade of a war-god temple.  Moon through the open left colonnade (shafts in the smoke),
a bronze brazier burning at screen right (the key on Kratos), a far one by the altar under the statue, smoke under the coffers.
Kratos chest-up right of centre, turning his eyes to us by 'doğsaydın'.  The left 40 % stays calm for the name card."""
import math
import numpy as np, cv2
from motor import W, H
from motor.paint import rgb, f32, smooth, grid, fbm
from motor.ink import Cel
from motor.comp import blur, ease, lerp_keys
from motor.fx_core import put, noise, FX
from motor.fx_fire import flames, embers, PAL
from motor.fx_air import motes
from kr.zaman import LEN, at
from kr.set_kit import cached, rig, layer_cam, over, M, PW, PH
from kr import set_temple as T
from kr import kratos as KR

FP = dict(rim='#c2340e', body='#f26a12', amber='#fb9c22', hot='#ffd27a', core='#fff3c8', ink='#3a0e08', dark='#1c0506', maroon='#4a0f0c')
K1 = dict(cx=1180., cy=420., s=230.)                      # between the eyes, design space (before the camera)


class Shot:
    id = 'k1'; n = LEN['k1']; finish = dict(bloom=.34, vig=.22, grain=.013, soft=.10)

    def setup(self):
        self.bg = cached('k1_bg', T.build_bg); self.brz = cached('k1_brz', T.build_fg); self.vol = cached('k1_beams', T.beams)
        self.geo = T.fire_geo(); self.wd = at('k1', 0, 'doğsaydın')
        r = np.random.default_rng(5)
        self.nz = fbm(H // 2, W // 2, (150, 60, 24), (1, .6, .35), 9, aspect=1.2)          # air texture, scrolled per frame
        self.sk = fbm(H // 2, W // 2, (110, 44, 16), (1, .55, .3), 17, aspect=.30)           # smoke: vertical streaks
        self.sh = fbm(H // 4, W // 4, (14, 6), (1, .5), 13)                                  # heat shimmer noise
        self.x2, self.y2 = grid(H // 2, W // 2)
        self.ms = fbm(H // 2, W // 2, (240, 90, 30), (1, .55, .3), 23, aspect=3.2)          # low mist: long horizontal banks

    # ---------------------------------------------------------------- Kratos (kr.kratos)
    def kratos_pose(self, f):
        """head turned a little to screen left (tattoo side to us), eyes slide onto the camera by 'doğsaydın', then one slow blink"""
        e = float(ease((f - 2) / max(1., self.wd - 2))); b = float(np.interp(f, [34, 36, 39], [0, 1, 0]))
        return dict(yaw=-.42 + .10 * e, pitch=.02 - .02 * e, roll=.02, look=(-.05 + .095 * e, .012 * (1 - e)), expr='glare', blink=b,
                    skin=1., tat=1., light='temple')

    def kratos(self, f, cam, fk=1.):
        """-> list of premultiplied RGBA layers (back to front).  kr.kratos lights him (temple: brazier key right, moon fill left);
        the set only adds the brazier's flicker on his lit side."""
        p = self.kratos_pose(f); cx, cy = cam.spt((K1['cx'], K1['cy'])); s = K1['s'] * cam.z
        d = KR.draw(cx, cy, s, p['yaw'], p['pitch'], p['roll'], f=f, era='greek', skin=1., tat=1., beard='goatee', expr='glare',
                    look=p['look'], blink=p['blink'], light='temple', body='bust', scar=True, seed=3)
        X = (np.arange(W, dtype=f32)[None, :] - cx) / (s * 2.6); fl = (1 + (fk - 1) * 1.6 * np.clip(X + .3, 0, 1))[..., None]
        return [np.dstack([L[..., :3] * fl, L[..., 3:]]) for L in d['layers']]

    # ---------------------------------------------------------------- pieces
    def fire(self, cam, key, f, t, h_m, seed, lw, dens=1.6):
        """drawn brazier fire: a tall yellow back row (hot) and a shorter red-orange front row (classic), on twos"""
        g = self.geo[key]; base = cam.pt(g['base']); hpx = g['px'] * h_m * cam.z; C = Cel()
        flames(C, base, hpx, t, seed, pal=FP, hot=True, rows=1, spread=.10, b=.16, hz=1.1, sway=.15, lean=-.05, lw=lw, dens=dens)
        flames(C, base + [0, hpx * .04], hpx * .62, t + .37, seed + 5, pal=FP, hot=False, rows=1, spread=.14, b=.20, hz=1.4, sway=.17, lean=-.05, lw=lw, dens=dens * .8, core=False)
        return C.layer(), base, hpx

    def smoke(self, img, f, cam):
        """thin smoke rising from both bowls (streaky, curling a little), a faint layer pooling under the coffers; warm where the fire lights it"""
        t = f / 24.; x, y = self.x2, self.y2
        a = cv2.remap(self.sk, np.mod(x + 10 * np.sin(y * .013 + t * .9) + 4 * t, W // 2 - 1).astype(f32), np.mod(y + 46 * t, H // 2 - 1).astype(f32), cv2.INTER_LINEAR)
        nb = cam.pt(self.geo['near']['top']) / 2; fb = cam.pt(self.geo['far']['top']) / 2
        up = np.clip(nb[1] - 60 - y, 0, None); col1 = np.exp(-((x - nb[0] + up * .22 - 10 * np.sin(up * .02 - t)) / (16 + up * .16)) ** 2) * smooth(nb[1] - 60, nb[1] - 140, y) * .75
        upf = np.clip(fb[1] - 14 - y, 0, None); col2 = np.exp(-((x - fb[0] + upf * .12) / (8 + upf * .22)) ** 2) * smooth(fb[1] - 14, fb[1] - 40, y) * .9
        ceil = smooth(110, 10, y) * .30
        m = np.clip(col1 * smooth(0, 160, y) + col2 + ceil, 0, 1); a = smooth(.2, 1.6, a + m * .8 - .35) * m
        a = cv2.resize(a.astype(f32), (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
        nfx, nfy = cam.pt(self.geo['near']['top']); X, Y = grid()
        warm = np.exp(-((X - nfx) ** 2 + (Y - nfy + 160) ** 2) / (2 * 240. ** 2))[..., None]
        c = rgb('#3a3040') * (1 - warm) + rgb('#c8703a') * warm
        a = cv2.GaussianBlur(a, (0, 0), 3)[..., None] if a.ndim == 3 else a
        return img * (1 - a * .32) + a * .32 * c

    def mist(self, img, f, cam, v):
        """a low moonlit mist creeping over the floor of the left half: long soft banks, brighter where a shaft lands, never busy"""
        t = f / 24.; x, y = self.x2, self.y2
        a = cv2.remap(self.ms, np.mod(x - 9 * t + 3 * np.sin(y * .02 + t), W // 2 - 1).astype(f32), y.astype(f32), cv2.INTER_LINEAR)
        a = cv2.resize(smooth(-.25, .9, a).astype(f32), (W, H), interpolation=cv2.INTER_LINEAR)
        X, Y = grid(); fl = cam.spt((0, 640))[1]
        band = smooth(fl - 40, fl + 90, Y) * smooth(H + 60, fl + 200, Y) * smooth(1400, 640, X)
        m = (a * band)[..., None]; lit = (.55 + .9 * np.clip(v, 0, 1))[..., None]
        return img * (1 - m * .30) + m * .30 * rgb('#4a5c8e') * lit

    def shimmer(self, img, f, cam, base, hpx):
        """heat haze above the near fire: small vertical-rising displacement, masked to the hot column"""
        t = f / 24.; q = 4; h, w = H // q, W // q; yy, xx = np.mgrid[0:h, 0:w].astype(f32)
        n1 = cv2.remap(self.sh, xx, np.mod(yy + 60 * t / q * 4, h - 1).astype(f32), cv2.INTER_LINEAR)
        cx = base[:, 0].mean() / q; top = (base[:, 1].min() - hpx * .55) / q
        mk = np.exp(-((xx - cx) / (np.ptp(base[:, 0]) / q * .45 + 6)) ** 2) * smooth(top + 6, top - 40, yy) * smooth(top - 120, top - 50, yy)
        dx = cv2.resize((n1 * mk * 2.2).astype(f32), (W, H)); dy = cv2.resize((np.roll(n1, 7, 1) * mk * 1.6).astype(f32), (W, H))
        X, Y = grid(); return cv2.remap(img.astype(f32), X + dx, Y + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)

    # ---------------------------------------------------------------- frame
    def frame(self, f):
        t = f / 24.; st = rig(f, self.n, 1.0, 1.05, drift=(14., -7.))
        cB, cF, cK = layer_cam(st, .82), layer_cam(st, 1.22), layer_cam(st, 1.10)
        fk = 1 + .08 * noise(t * 4.3, 3., 0, 5) + .05 * noise(t * 11, 1., 0, 6)
        X, Y = grid()
        img = cB.plate(self.bg)
        # moon shafts in the smoke: baked in-scatter volume, broken by drifting smoke
        v = cB.plate(self.vol); sm = cv2.resize(cv2.remap(self.nz, np.mod(self.x2 - 14 * t, W // 2 - 1).astype(f32), np.mod(self.y2 + 8 * t, H // 2 - 1).astype(f32), cv2.INTER_LINEAR), (W, H))
        calm = 1 - .45 * (smooth(80, 200, X) * smooth(820, 700, X) * smooth(300, 380, Y) * smooth(760, 680, Y))
        img = img + (v * (.65 + .5 * sm) * calm)[..., None] * rgb('#7d93d0') * .30
        # far fire (by the altar)
        Lf, bf, hf = self.fire(cB, 'far', f, (f // 2) / 12., .95, 21, .7, 1.2)
        g = self.geo['far']; fx, fy = bf[:, 0].mean(), bf[:, 1].mean() - hf * .3
        img = img + (np.exp(-((X - fx) ** 2 + (Y - fy) ** 2) / (2 * (70 * fk) ** 2)) * .32 * fk)[..., None] * rgb('#ff8a3a')
        img = put(img, Lf); img = img + blur(Lf[..., :3], 10) * .5
        fl = cB.pt(g['floor']); img = img + (np.exp(-((X - fx) / 16) ** 2) * smooth(fl[1] - 8, fl[1] + 4, Y) * smooth(fl[1] + 90, fl[1] + 20, Y) * .22 * fk)[..., None] * rgb('#ff8a3a')
        img = self.mist(img, f, cB, v)
        # near fire: light on the hall, heat haze, smoke
        Ln, bn, hn = self.fire(cF, 'near', f, (f // 2) / 12., 1.10, 7, 1.5, 1.8)
        nx, ny = bn[:, 0].mean(), bn[:, 1].mean() - hn * .35
        img = img + (np.exp(-((X - nx) ** 2 + (Y - ny) ** 2) / (2 * (330 * fk) ** 2)) * .20 * fk)[..., None] * rgb('#ff7a2a')
        img = self.smoke(img, f, cB)
        img = self.shimmer(img, f, cF, bn, hn)
        bz = cF.plate(self.brz); img = over(img, bz[..., :4])
        img = put(img, Ln); img = over(img, bz[..., 4:]); img = img + blur(Ln[..., :3], 18) * .55 + blur(Ln[..., :3], 60) * .30
        nf = cF.pt(self.geo['near']['floor'])                         # polished floor: a long warm streak under the bowl
        img = img + (np.exp(-((X - nx) / 70) ** 2) * smooth(nf[1] - 30, nf[1] + 10, Y) * smooth(nf[1] + 260, nf[1] + 40, Y) * .28 * fk)[..., None] * rgb('#ff8a3a')
        # Kratos
        for L in self.kratos(f, cK, fk): img = over(img, L)
        # air: embers off the near fire, motes in the moon shafts
        img = put(img, embers(f, 46, 7, box=(int(nx - 180), int(ny - 260), int(nx + 140), int(ny + 60)), wind=(-28., -120.), pal=FP, near=.10, size=.95, life=2.4))
        img = img + motes(f, 70, 3, light=np.clip(v * .9, 0, 1) * calm, col='#b8c8f0', drift=(10., 4.), size=1.1, amt=.55)
        return img
