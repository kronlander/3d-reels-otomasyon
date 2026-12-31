"""k22  "avucunda yine kül var."  THE MIRROR OF k5.  The same hand (Kratos's Norse right hand, palm up), the same framing and the same
slow push toward the palm as k5, but night has come: the pyre burns behind the hand, out of focus on the right where k5 had its low sun,
and its light is the key: orange from the right on the thumb side and the heel of the palm, the cold blue of the snowy dusk in the shade.
From 'avucunda' grey ash drifts in from the fire and settles in the palm, many flakes still glowing; a small heap by 'kül' with embers
in it that dim but do not all die.  A life tremor; on 'var' the fingers close a little round it (less than in k5: he holds, he does not
grip).  Snow near and far, sparks rising from the pyre, the fur of his mantle near the lens.
Helpers: kr/odun_el.py (the k5 hand relit), kr/odun_ash.py (k5's ash, relit, coming from the fire), kr/odun_bg.py (plate, flames)."""
import numpy as np, math, cv2, os
from motor import W, H, onbellek, hizli
from motor.paint import rgb, f32, smooth
from motor.comp import blur, bokeh, ease, screen, radial
from motor.ink import Cel
from motor.fx_core import noise, put
from motor.fx_air import snow
from motor.fx_fire import embers
from motor.kit import para
from motor.karakter import rim as rim2
from kr.zaman import LEN, at
from kr import odun_el as OE, odun_ash as OA, odun_bg as OB, odun_set as O

S = 1.06                    # hand canvas scale = final zoom, so the last frame is 1:1 (as k5)
VER = 'p2'
FIRE_SCR = (OB.FIRE22[0] - OB.OX22, OB.FIRE22[1] - OB.OY22)
CURL_MAX = .55


def _cached(name, fn):
    p = onbellek.not_al(f'cache/k22_{name}.npy')
    if not os.path.exists(p): onbellek.npy_yaz(p, fn())
    return np.load(p)


class Shot:
    id = 'k22'; n = LEN['k22']; finish = dict(bloom=.34, bloom_thr=.76, vig=.24, halation='#ffc8a0', grain=.012, soft=.10)

    def setup(self):
        self.av, self.yine, self.kul, self.var = at('k22', 15, 'avucunda'), at('k22', 15, 'yine'), at('k22', 15, 'kül'), at('k22', 15, 'var')
        self.end = at('k22', 15, 'var', edge='end')
        self.F = OA.finger_flakes(OA.schedule(self.av, self.kul, self.end), self.av, self.kul, self.end)
        self.plate = _cached('plate_' + VER, lambda: OB.plate22().astype(np.float16)).astype(f32)
        self.fur = _cached('fur_' + VER, lambda: bokeh(OE.mantle(), 4.5, 1.0).astype(np.float16)).astype(f32)
        self.draw = {}
        for key in sorted({self.key(f) for f in range(self.n)}):
            self.draw[key] = self._drawing(*key)
        self.A = np.array(self.draw[self.key(0)]['pf']['o'], float) / S          # push target: the cup of the palm (layout px)

    # ------------------------------------------------------------ drawings of the hand
    def key(self, f):
        """(curl x1000, tremor seed): open hand boiling on threes, from 'var' a gentle close on twos, then held boiling"""
        if f < self.var: return (0, 11 + (f // 3) % 4)
        c = ease(min(1., ((f - self.var) // 2 * 2) / 12.)) * CURL_MAX
        if c < CURL_MAX - 1e-3: return (int(round(c * 1000)), 0)
        return (int(round(CURL_MAX * 1000)), 21 + (f // 3) % 2)

    def _drawing(self, c, tr):
        p = onbellek.not_al(f'cache/k22_h{VER}_c{c:04d}_t{tr:02d}.npz')
        if not os.path.exists(p):
            d = OE.drawing(c / 1000., trem=tr if tr else None, S=S)
            L = d['rgba'].astype(f32) / 255.; ox, oy = d['ox'], d['oy']
            L = rim2(L, -9, 2, '#ffb070', .85, 1.2)                                 # the fire, right and a little behind
            L = rim2(L, 5, -4, '#7a8cbc', .32, .8)                                  # cold bounce of the snow, lower left
            L = para(L, (1750 * S - ox, 520 * S - oy), (420 * S - ox, 760 * S - oy), [(0, '#ffe0c0'), (.40, '#eee2e2'), (1, '#8c98c4')])
            pf = d['palm']
            cr = d['creases']; cp = np.concatenate(cr) if cr else np.zeros((0, 2)); cl = np.array([len(q) for q in cr], int)
            onbellek.npz_yaz(p, sikistir=True, rgba=np.clip(L * 255 + .5, 0, 255).astype(np.uint8), ox=ox, oy=oy, cr_pts=cp, cr_len=cl, **{'pf_' + k: np.asarray(v, float) for k, v in pf.items()})
        z = np.load(p)
        cr = np.split(z['cr_pts'], np.cumsum(z['cr_len'])[:-1]) if len(z['cr_len']) else []
        return dict(rgba=z['rgba'], ox=int(z['ox']), oy=int(z['oy']), cr=cr, pf={k[3:]: z[k] for k in z.files if k.startswith('pf_')})

    # ------------------------------------------------------------ camera (k5's)
    def cam(self, f):
        q = ease(f / (self.n - 1.)); z = 1 + (S - 1) * q
        drift = np.array([-14., -8.]) * q + np.array([3 * math.sin(f * .07), 2 * math.sin(f * .05 + 1)])
        return z, drift

    def hand_M(self, f, z, drift):
        """world canvas px -> screen: push about the palm, drift, a life tremor (shift + a hair of rotation about the forearm)"""
        k = z / S; T0 = self.A * (1 - z) + drift
        tr = np.array([1.1 * noise(f * .23, 1.3, 0, 5), .9 * noise(f * .19, 4.1, 0, 6)]); th = .0016 * noise(f * .17, 2.2, 0, 7)
        c, s = math.cos(th), math.sin(th); Rm = np.array([[c, -s], [s, c]]); P = np.array([1080., 1080.])
        Lin = k * Rm; b = Rm @ (T0 + tr - P) + P
        return Lin, b

    def flick(self, f):
        t = f / 24.; return 1 + .09 * noise(t * 4.1, 3., 0, 5) + .05 * noise(t * 10.5, 1., 0, 6)

    def smoke(self, img, f, pf, amt):
        """thin wisps rising off the embers in the palm, drifting left away from the fire, warm at the root"""
        if amt <= .01: return img
        o = pf['o'] + pf['en'] * .12; x0, y0 = int(o[0] - 300), int(o[1] - 520); C = Cel(560, 560, x0, y0, ss=1)
        for i in range(3):
            u = np.linspace(0, 1, 36); ph = f / 24. * 1.1 + i * 2.1
            X = o[0] + (-8 + 10 * i) + (20 + 90 * u) * np.sin(u * (3.6 + i * .5) - ph * 1.8 + i) * u ** .8 - 150 * u * u
            Y = o[1] - u * (420 + 50 * i)
            C.line(np.c_[X, Y], 16 + 8 * i, '#b0a4a8', taper=(.15, .8), press=.5, seed=40 + i, alpha=.20 * amt, wfun=lambda q: .35 + 1.5 * q)
        L = cv2.GaussianBlur(C.rgba(), (0, 0), 7); h_, w_ = L.shape[:2]
        xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w_), min(H, y0 + h_)
        if xb > xa and yb > ya:
            S_ = L[ya - y0:yb - y0, xa - x0:xb - x0]; img[ya:yb, xa:xb] = img[ya:yb, xa:xb] * (1 - S_[..., 3:4]) + S_[..., :3]
        return img

    # ------------------------------------------------------------ frame
    def frame(self, f):
        z, drift = self.cam(f); fk = self.flick(f)
        # background plate: a slower push (far), opposite drift (k5's), and the pyre's flames, out of focus
        zb = 1 + (z - 1) * .35; A = self.A; Pa = A + [OB.OX22, OB.OY22]; cen = Pa + (np.array([W / 2, H / 2]) - A - drift * .3) / zb
        Mb = np.float32([[1 / zb, 0, cen[0] - W / 2 / zb], [0, 1 / zb, cen[1] - H / 2 / zb]])
        img = np.ascontiguousarray(cv2.warpAffine(self.plate, Mb, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT_101))
        fl, fa = OB.fire22(f); M2 = Mb.copy(); M2[:, :2] *= .5; M2[:, 2] *= .5
        fl = cv2.warpAffine(np.ascontiguousarray(fl), M2, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_CONSTANT)
        fa = cv2.warpAffine(np.ascontiguousarray(fa), M2, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_CONSTANT)
        # held down so the palm stays the brightest thing: ~30 % less light, a quarter of its colour gone
        fl = (fl * .72 + (fl @ np.float32([.2126, .7152, .0722]))[..., None] * .28) * .64
        img = img * (1 - fa[..., None] * .45) + fl + blur(fl, 48) * .34 * fk
        # a soft shoulder on the background's light: nothing behind the hand gets past ~.70 luminance
        Yb = img @ np.float32([.2126, .7152, .0722]); ex = np.maximum(Yb - .58, 0)
        img = img * ((Yb - ex + ex / (1 + ex / .18)) / np.maximum(Yb, 1e-4))[..., None]
        fs = (FIRE_SCR[0] - drift[0] * .3, FIRE_SCR[1] - drift[1] * .3)
        img = put(img, embers(f, 40, 22, origin=(fs[0], fs[1] + 60), spread=260., wind=(-30., -120.), pal=O.FP, near=.30, size=1.1, life=3.0, swirl=40., gain=.45))
        fsn = snow(f, n=(260, 110, 0, 0), wind=-30., fall=60., seed=11, col='#c4cee8', shade='#5e6e98', size=.85)
        wl = np.exp(-(((np.arange(W, dtype=f32)[None, :] - fs[0]) / 700.) ** 2 + ((np.arange(H, dtype=f32)[:, None] - fs[1]) / 600.) ** 2))[..., None]
        fsn[..., :3] = fsn[..., :3] * (1 - wl * .7) + fsn[..., :3] * rgb('#ffc890') * wl * .7
        img = img * (1 - fsn[..., 3:4] * .8) + fsn[..., :3] * .8
        # the hand, its fire side breathing with the flicker
        d = self.draw[self.key(f)]; Lin, b = self.hand_M(f, z, drift)
        o = np.array([d['ox'], d['oy']], float); M = np.float32(np.c_[Lin, Lin @ o + b])
        Lh = cv2.warpAffine(d['rgba'].astype(f32) * (1 / 255.), M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        ha = Lh[..., 3:4]
        xr = np.clip((np.arange(W, dtype=f32) - 500.) / 800., 0, 1)[None, :, None]
        img = img * (1 - ha) + Lh[..., :3] * (1 + (fk - 1) * 1.6 * xr)
        pf0 = d['pf']; pf = dict(o=Lin @ (pf0['o']) + b, ex=Lin @ pf0['ex'], ey=Lin @ pf0['ey'], en=Lin @ pf0['en'], ax=pf0['ax'], ay=pf0['ay'], n=pf0['n'])
        kk = z / S * S
        # the fire's warm key on the palm, a touch up from k5's sun
        img = img + ha * radial(pf['o'][0] + 140, pf['o'][1] - 60, 560, 480, 1.6)[..., None] * rgb('#ffb47a') * (.17 * fk)
        # ash: heap shadow, heap, lumps, embers, falling flakes (OA = k5's ash, relit by the fire)
        g = OA.growth(self.F, f); light = np.zeros((H, W, 3), f32)
        die = (self.end + 8, self.n + 30)                                             # the embers dim but outlast the shot
        es = sum(e for _, e in OA.ember_state(self.F, f, die))
        if es > 0:                                                                    # warm breath of the embers on the palm
            gl = radial(pf['o'][0], pf['o'][1] - 8, 240, 180, 1.6)[..., None] * rgb('#ff8a3a') * min(1., es * .35) * .22
            img = img + gl * ha
        hp = OA.heap(pf, g, f, OE.FIRE_SKY, OE.FIRE_SUN, kk)
        if hp is not None:
            lay, ox, oy, Am = hp; h_, w_ = lay.shape[:2]
            sh = np.zeros((H, W), f32); am = cv2.resize(Am, (w_, h_), interpolation=cv2.INTER_AREA)
            x0, y0, x1, y1 = max(0, ox), max(0, oy), min(W, ox + w_), min(H, oy + h_)
            sh[y0:y1, x0:x1] = am[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
            sh = blur(cv2.warpAffine(sh, np.float32([[1.06, 0, -14 - .06 * pf['o'][0]], [0, 1.06, 6 - .06 * pf['o'][1]]]), (W, H)), 7)[..., None]
            img = img * (1 - sh * .45 * ha) + sh * ha * rgb('#2a3050') * .10
            L_ = lay[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
        D = Cel(); OA.dust(D, pf, g, kk); OA.crease_dust(D, pf, [q @ Lin.T + b for q in d['cr']], g, kk); Ld = D.layer(); img = img * (1 - Ld[..., 3:4] * ha) + Ld[..., :3] * ha
        if hp is not None: sub = img[y0:y1, x0:x1]; img[y0:y1, x0:x1] = hizli.ustune(sub, L_)
        C = Cel()
        OA.grains(C, pf, g, kk); OA.lumps(C, pf, self.F, f, g, kk)
        OA.embers(C, light, pf, self.F, f, g, die, kk)
        OA.falling(C, light, pf, self.F, f, kk)
        L2 = C.layer(); img = hizli.ustune(img, L2)
        img = img + light + blur(light, 10) * .6
        img = self.smoke(img, f, pf, min(1., es * .5) * smooth(self.kul - 6, self.kul, f))
        # sparks drifting past the lens from the pyre
        img = put(img, embers(f, 22, 23, origin=(fs[0] + 80, fs[1] + 120), spread=300., wind=(-150., -90.), pal=O.FP, near=0., size=1.4, life=2.6, swirl=60.))
        # fur of the mantle, near the lens: a faster push
        zf = 1 + (z - 1) * 1.8; T = A * (1 - zf) + drift * 1.7
        Lf = cv2.warpAffine(self.fur, np.float32([[zf, 0, T[0]], [0, zf, T[1]]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        Lf[..., :3] *= rgb('#c8b0b8')
        img = hizli.ustune(img, Lf)
        # near snow, in front of everything, warm on the fire side
        ns = snow(f, n=(0, 0, 26, 7), wind=-30., fall=60., seed=12, col='#dde4f4', shade='#7a88b0', size=1.0)
        ns[..., :3] = ns[..., :3] * (1 - wl * .6) + ns[..., :3] * rgb('#ffc890') * wl * .6
        img = hizli.ustune(img, ns)
        # the fire's haze over the whole frame
        img = screen(img, radial(fs[0], fs[1] + 80, 1000, 760, 1.8)[..., None] * rgb('#ff9a58') * .09 * fk)
        return img
