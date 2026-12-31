"""k5: "Ve bir gun, avucunda yine kul olacak."  A snowy northern forest under a low winter sun.  Kratos's Norse-era hand, palm up and big in
the foreground (palm-up hand, ash collecting): from 'avucunda' grey ash tumbles down into the palm, a few flakes first, then a small heap by 'kul'
with a few dull embers in it that die out by the end; a life tremor in the hand, the fingers curl a little on 'olacak' as if to hold it.
Snow near (big, soft) and far (small); the soft painted forest behind; a slow eased push toward the palm.
Helpers: kr/el_hand.py (the hand cel, the fur), kr/el_forest.py (plate), kr/el_ash.py (flakes, heap, embers)."""
import numpy as np, math, cv2, os
from motor import W, H, onbellek, hizli
from motor.paint import rgb, f32, smooth, grid
from motor.comp import blur, bokeh, ease, screen, radial
from motor.ink import Cel
from motor.fx_core import noise
from motor.fx_air import snow
from motor.kit import para
from motor.karakter import rim as rim2
from kr.zaman import LEN, at
from kr import el_hand as EH, el_forest as EF, el_ash as EA

S = 1.06                    # hand canvas scale = final zoom, so the last frame is 1:1
VER = 'm1'
SUN_SCR = (EF.SUN[0] - EF.OX, EF.SUN[1] - EF.OY)


def _cached(name, fn):
    p = onbellek.not_al(f'cache/k5_{name}.npy')
    if not os.path.exists(p): onbellek.npy_yaz(p, fn())
    return np.load(p)


class Shot:
    id = 'k5'; n = LEN['k5']; finish = dict(bloom=.30, bloom_thr=.80, vig=.20, halation='#ffdcb8', grain=.012)

    def setup(self):
        self.av, self.yine, self.kul, self.ol = at('k5', 4, 'avucunda'), at('k5', 4, 'yine'), at('k5', 4, 'kül'), at('k5', 4, 'olacak')
        self.end = at('k5', 4, 'olacak', edge='end')
        self.F = EA.finger_flakes(EA.schedule(self.av, self.kul, self.end), self.av, self.kul, self.end)
        self.plate = _cached('plate_' + VER, lambda: EF.plate().astype(np.float16)).astype(f32)
        self.fur = _cached('fur_' + VER, lambda: bokeh(EH.mantle(), 4.5, 1.0).astype(np.float16)).astype(f32)
        self.draw = {}
        for key in sorted({self.key(f) for f in range(self.n)}):
            self.draw[key] = self._drawing(*key)
        self.A = np.array(self.draw[self.key(0)]['pf']['o'], float) / S          # push target: the cup of the palm (layout px)

    # ------------------------------------------------------------ drawings of the hand
    def key(self, f):
        """(curl x1000, tremor seed): open hand boiling on threes, the curl on twos from 'olacak', then held"""
        if f < self.ol: return (0, 11 + (f // 3) % 4)
        c = ease(min(1., ((f - self.ol) // 2 * 2) / 12.))
        if c < 1: return (int(round(c * 1000)), 0)
        return (1000, 21 + (f // 3) % 2)

    def _drawing(self, c, tr):
        p = onbellek.not_al(f'cache/k5_h{VER}_c{c:04d}_t{tr:02d}.npz')
        if not os.path.exists(p):
            d = EH.drawing(c / 1000., trem=tr if tr else None, S=S)
            L = d['rgba'].astype(f32) / 255.; ox, oy = d['ox'], d['oy']; h, w = L.shape[:2]
            L = rim2(L, -7, 6, EH.WARM, .80, 1.2)                                  # the low sun behind, upper right
            L = rim2(L, 5, -4, '#b5c6ea', .45, .8)                                  # cold sky bounce, lower left
            L = para(L, (1500 * S - ox, 60 * S - oy), (520 * S - ox, 1060 * S - oy), [(0, '#fff1dc'), (.40, '#f2eff1'), (1, '#b3bdd8')])
            pf = d['palm']
            cr = d['creases']; cp = np.concatenate(cr) if cr else np.zeros((0, 2)); cl = np.array([len(q) for q in cr], int)
            onbellek.npz_yaz(p, sikistir=True, rgba=np.clip(L * 255 + .5, 0, 255).astype(np.uint8), ox=ox, oy=oy, cr_pts=cp, cr_len=cl, **{'pf_' + k: np.asarray(v, float) for k, v in pf.items()})
        z = np.load(p)
        cr = np.split(z['cr_pts'], np.cumsum(z['cr_len'])[:-1]) if len(z['cr_len']) else []
        return dict(rgba=z['rgba'], ox=int(z['ox']), oy=int(z['oy']), cr=cr, pf={k[3:]: z[k] for k in z.files if k.startswith('pf_')})

    # ------------------------------------------------------------ camera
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

    def smoke(self, img, f, pf, amt):
        """two thin cold wisps rising off the embers, bending with the wind"""
        if amt <= .01: return img
        o = pf['o'] + pf['en'] * .12; x0, y0 = int(o[0] - 260), int(o[1] - 520); C = Cel(520, 560, x0, y0, ss=1)
        for i in range(3):
            u = np.linspace(0, 1, 36); ph = f / 24. * 1.1 + i * 2.1
            X = o[0] + (-8 + 10 * i) + (20 + 90 * u) * np.sin(u * (3.6 + i * .5) - ph * 1.8 + i) * u ** .8 - 120 * u * u
            Y = o[1] - u * (420 + 50 * i)
            C.line(np.c_[X, Y], 16 + 8 * i, '#aab4c8', taper=(.15, .8), press=.5, seed=40 + i, alpha=.20 * amt, wfun=lambda q: .35 + 1.5 * q)
        L = cv2.GaussianBlur(C.rgba(), (0, 0), 7); h_, w_ = L.shape[:2]
        xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w_), min(H, y0 + h_)
        if xb > xa and yb > ya:
            S_ = L[ya - y0:yb - y0, xa - x0:xb - x0]; img[ya:yb, xa:xb] = img[ya:yb, xa:xb] * (1 - S_[..., 3:4]) + S_[..., :3]
        return img

    # ------------------------------------------------------------ frame
    def frame(self, f):
        z, drift = self.cam(f)
        # background plate: a slower push (far), opposite drift
        zb = 1 + (z - 1) * .35; A = self.A; Pa = A + [EF.OX, EF.OY]; cen = Pa + (np.array([W / 2, H / 2]) - A - drift * .3) / zb
        img = np.ascontiguousarray(cv2.warpAffine(self.plate, np.float32([[1 / zb, 0, cen[0] - W / 2 / zb], [0, 1 / zb, cen[1] - H / 2 / zb]]), (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT_101))
        fs = snow(f, n=(360, 150, 0, 0), wind=-34., fall=66., seed=11, col='#e8eef6', shade='#8fa0c4', size=.85)
        img = img * (1 - fs[..., 3:4] * .8) + fs[..., :3] * .8
        # the hand
        d = self.draw[self.key(f)]; Lin, b = self.hand_M(f, z, drift)
        o = np.array([d['ox'], d['oy']], float); M = np.float32(np.c_[Lin, Lin @ o + b])
        Lh = cv2.warpAffine(d['rgba'].astype(f32) * (1 / 255.), M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        ha = Lh[..., 3:4]
        img = img * (1 - ha) + Lh[..., :3]
        pf0 = d['pf']; pf = dict(o=Lin @ (pf0['o']) + b, ex=Lin @ pf0['ex'], ey=Lin @ pf0['ey'], en=Lin @ pf0['en'], ax=pf0['ax'], ay=pf0['ay'], n=pf0['n'])
        kk = z / S * S
        # ash: heap shadow, heap, lumps, embers, falling flakes
        g = EA.growth(self.F, f); light = np.zeros((H, W, 3), f32)
        die = (self.kul + 6, self.end + 5)
        es = sum(e for _, e in EA.ember_state(self.F, f, die))
        if es > 0:                                                                    # warm breath of the embers on the palm
            gl = radial(pf['o'][0], pf['o'][1] - 8, 220, 170, 1.6)[..., None] * rgb('#ff8a3a') * min(1., es * .35) * .16
            img = img + gl * ha
        hp = EA.heap(pf, g, f, EH.SKY, EH.SUN, kk)
        if hp is not None:
            lay, ox, oy, Am = hp; h_, w_ = lay.shape[:2]
            sh = np.zeros((H, W), f32); am = cv2.resize(Am, (w_, h_), interpolation=cv2.INTER_AREA)
            x0, y0, x1, y1 = max(0, ox), max(0, oy), min(W, ox + w_), min(H, oy + h_)
            sh[y0:y1, x0:x1] = am[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
            sh = blur(cv2.warpAffine(sh, np.float32([[1.06, 0, -9 - .06 * pf['o'][0]], [0, 1.06, 10 - .06 * pf['o'][1]]]), (W, H)), 7)[..., None]
            img = img * (1 - sh * .42 * ha) + sh * ha * rgb('#4a5272') * .10
            L_ = lay[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
        D = Cel(); EA.dust(D, pf, g, kk); EA.crease_dust(D, pf, [q @ Lin.T + b for q in d['cr']], g, kk); Ld = D.layer(); img = img * (1 - Ld[..., 3:4] * ha) + Ld[..., :3] * ha
        if hp is not None: sub = img[y0:y1, x0:x1]; img[y0:y1, x0:x1] = hizli.ustune(sub, L_)
        C = Cel()
        EA.grains(C, pf, g, kk); EA.lumps(C, pf, self.F, f, g, kk)
        EA.embers(C, light, pf, self.F, f, g, die, kk)
        EA.falling(C, light, pf, self.F, f, kk)
        L2 = C.layer(); img = hizli.ustune(img, L2)
        img = img + light + blur(light, 10) * .6
        if es > 0 or f < self.end + 6:
            img = self.smoke(img, f, pf, min(1., es * .5) * smooth(self.kul - 6, self.kul, f))
        # fur of the mantle, near the lens: a faster push
        zf = 1 + (z - 1) * 1.8; T = A * (1 - zf) + drift * 1.7
        Lf = cv2.warpAffine(self.fur, np.float32([[zf, 0, T[0]], [0, zf, T[1]]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        img = hizli.ustune(img, Lf)
        # near snow, in front of everything
        ns = snow(f, n=(0, 0, 34, 9), wind=-34., fall=66., seed=12, col='#eef2fa', shade='#9aa8c8', size=1.0)
        img = hizli.ustune(img, ns)
        # low sun haze over the whole frame
        img = screen(img, radial(SUN_SCR[0] - drift[0], SUN_SCR[1], 900, 700, 1.8)[..., None] * rgb('#ffd6a0') * .16)
        return img
