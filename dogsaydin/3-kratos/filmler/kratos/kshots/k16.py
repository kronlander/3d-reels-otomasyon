"""k16  "Külleri tenine yapışıyor:"  Outside the burning temple, a lower three-quarter, chest-up shot: Kratos (still living tan)
looks at the temple, out of focus on the left.  Its ashes rise from the fire and come round him in a slow spiral of soft grey-white
flakes and fine powder, behind him and in front, and settle onto him.  Where a flake lands the ash-white spreads out in a soft, powdery
front until the tan is gone by the end of 'yapışıyor'.  His eyes squeeze shut as the ash hits ('tenine'), the head tips back; at the
end he turns a little toward us and opens them in a glare.  Not k3 (frontal bust, ash falling from above, a top-down wipe).
Slow push with a drift toward the face."""
import math
import numpy as np, cv2
from motor import W, H, hizli
from motor.paint import rgb, f32, smooth, grid, fbm
from motor.comp import blur, ease, cam2d
from motor.fx_core import put, noise, FX
from motor.fx_fire import embers
from motor.karakter import rim
from kr.zaman import LEN, at
from kr import baskin_set as S, baskin_fig as BF, baskin_kit as K, baskin_ash as BA, set_smoke as SM
from kr import kratos as KR
from kr.set_ash import grain

PW, PH = 2112, 1272
BGK = (0, 5, 10, 15)                              # baked background keys (fires cycle through them)
C0 = (1056., 636.)
KR16 = dict(x=1290., y=480., s=268.)              # between the eyes, plate px (reference framing), px per head unit
SRC = (560., 760.)                                # where the ash leaves the fire (plate px): the temple door
LK = dict(base_palette='fire', key=(-.78, .02, .55), t0=.20, t1=.64, rim='#ffe2a2', rim2='#ff6a1e', cool='#3b2a5e', cool_amt=.5)


def _plate():
    cam = S.Cam3((0., -2.0, .6), -.08, math.radians(9.), 1080., PW / 2, PH / 2)
    return S.ext_plate(cam, PW, PH, place=(-8., 15.), seed=16, sky_seed=6)


class Shot:
    id = 'k16'; n = LEN['k16']; finish = dict(bloom=.34, vig=.28, grain=.013, soft=.10)

    def setup(self):
        P = {}
        def get(k):
            if not P: P.update(_plate())
            return P[k]
        self.far = K.cached('k16_far', lambda: get('far')); self.back = K.cached('k16_back', lambda: get('back'))
        self.front = K.cached('k16_front', lambda: get('front')); self.fires = K.cached_pk('k16_fires', lambda: get('fires'))
        self.w = dict(kul=at('k16', 12, 'Külleri'), ten=at('k16', 12, 'tenine'), yap=at('k16', 12, 'yapışıyor'), end=at('k16', 12, 'yapışıyor', 'end'))
        self.nz = fbm(H // 2 + 160, W // 2 + 120, (46, 20, 8), (1, .5, .28), 33, aspect=1.0)          # larger than the frame: no wrap seam
        self.nz2 = fbm(H // 2 + 160, W // 2 + 120, (120, 52), (1, .45), 39, aspect=1.0)
        self.x2, self.y2 = grid(H // 2, W // 2); self.gr = grain(5)
        def ref():
            cx, cy = KR16['x'] - 96, KR16['y'] - 96; p = self.pose(26); d = self.fig(cx, cy, KR16['s'], p, 26, 1.)
            return BA.sample_landing(d['mask'], cx, cy, KR16['s'], 4000, 16, head_w=3.5)
        self.ref = K.cached('k16_land3', ref).astype(np.float64)
        self.keys = [K.cached(f'k16_bg{kf}', lambda kf=kf: self.bg(kf)) for kf in BGK]                  # the defocused temple, baked

    def cam(self, f):
        u = float(ease(f / (self.n - 1.))); z = 1. + .06 * u
        return (C0[0] + 10. - 26. * u + 1.0 * math.sin(f * .17), C0[1] - 4. - 10. * u + .8 * math.sin(f * .13 + 2.), z)

    def pose(self, f):
        w = self.w; sm = lambda a, b: float(ease((f - a) / max(1., b - a)))
        e = KR.ex('grief', 'pain', .9 * sm(w['ten'] - 4, w['ten'] + 3))
        e = KR.ex(e, 'glare', sm(w['end'] - 7, w['end'] + 2))
        tip = .09 * sm(w['ten'] - 4, w['ten'] + 5) * (1 - .7 * sm(w['end'] - 6, w['end'] + 3))
        turn = sm(w['end'] - 9, self.n + 3)
        return dict(expr=e, pitch=.13 + tip, yaw=-.52 + .18 * turn, look=(-.05 + .07 * turn, .015 - .035 * sm(w['end'] - 7, w['end'] + 2)),
                    tears=.5 * sm(w['kul'], w['ten']) * (1 - sm(w['yap'], w['end'])))

    def fig(self, cx, cy, s, p, f, sk):
        return BF.figure(cx, cy, s, yaw=p['yaw'], pitch=p['pitch'], roll=.02, f=f, skin=sk, tat=1., beard='goatee', expr=p['expr'], look=p['look'],
                         light=LK, body_pose=(-.32, .10, 0.), seed=5, arms_order='auto', tears=p['tears'], grit=.6, lw=1.1, skirt=False,
                         arms=dict(spread=.10))

    def bg(self, f):
        """the temple and the village behind him at the reference framing, out of focus (fires of frame f)"""
        ref = (C0[0], C0[1], 1.); vF, vS = K.depth_view(ref, ref, .45, .45), K.depth_view(ref, ref, .6, .6)
        img = vF.plate(self.far)
        Lh, lh = K.set_fires(f, self.fires, vF, kinds=('house',), lw=.8); img = put(img, FX(Lh, lh))
        img = self.smoke(img, f, vS)
        Lr, lr = K.set_fires(f, self.fires, vS, kinds=('roof',), lw=1.2, dens=1.0); img = put(img, FX(Lr, lr))
        Lb = vS.plate(self.back); img = hizli.ustune(img, Lb)
        Li, li = K.set_fires(f, self.fires, vS, kinds=('door', 'inner'), lw=1.0); img = put(img, FX(Li, li))
        Lf = vS.plate(self.front); img = hizli.ustune(img, Lf)
        Lk, lk = K.set_fires(f, self.fires, vS, kinds=('rake',), lw=1.0); img = put(img, FX(Lk, lk))
        img = blur(img, 6.5); return img * .95 + blur(np.clip(img - .5, 0, 1), 34.) * .7

    def frame(self, f):
        t = f / 24.; cur = self.cam(f); ref = (C0[0], C0[1], 1.)
        vK = K.depth_view(ref, cur, 1.)
        fk = 1 + .07 * noise(t * 4.2, 3., 0, 5) + .05 * noise(t * 11, 1., 0, 6)
        q = (f % 20) / 5.; i0 = int(q) % 4; i1 = (i0 + 1) % 4; w = q - int(q); w = w * w * (3 - 2 * w)                # fires cycle through the keys
        bgi = self.keys[i0] * (1 - w) + self.keys[i1] * w
        kb = .55; img = cam2d(bgi, W / 2 + (cur[0] - C0[0]) * kb, H / 2 + (cur[1] - C0[1]) * kb, 1. + (cur[2] - 1.) * kb) * (.94 + .06 * fk)
        img = put(img, embers(f, 60, 6, box=(0, 0, 1100, 900), wind=(40., -150.), pal=K.FP, near=.0, size=.9, life=2.6))
        img = self.kratos(img, f, vK, fk)
        img = put(img, embers(f, 16, 11, box=(0, 300, 1920, 1080), wind=(30., -150.), pal=K.FP, near=.4, size=1.2, life=2.2))
        return img

    def smoke(self, img, f, v):
        a = v.pt((560., 160.)); b = v.pt((150., 420.))
        Sm, fz = SM.soft(f, [(a[0], a[1], 900, 300, .35), (b[0], b[1], 600, 200, .3)], self.nz, self.nz2, self.x2, self.y2)
        return img * (1 - Sm[..., 3:4] * .85) + Sm[..., :3] * .85

    def kratos(self, img, f, v, fk):
        p = self.pose(f); cx, cy = v.pt((KR16['x'], KR16['y'])); s = KR16['s'] * v.z
        body = (cx, cy, s); src = v.pt(SRC); land = (self.w['ten'] - 3, self.w['end'] - 2)
        V = BA.Vortex(self.ref, 7, 140, 70, src=src, land=land, body=body, axis=(.6, 1.2), h_range=(-1.8, 3.2))
        Pw = BA.Vortex(self.ref, 19, 700, 500, src=src, land=land, body=body, axis=(.6, 1.2), h_range=(-1.8, 3.4))            # the fine powder
        f0, f1 = land[0], self.w['end'] + 4
        d1 = self.fig(cx, cy, s, p, f, 1.) if f >= f0 else None
        d0 = self.fig(cx, cy, s, p, f, 0.) if f < f1 else None
        d = d1 if d1 is not None else d0; mask = d['mask']
        if d1 is None: L = BF.flat(d0)
        elif d0 is None: L = BF.flat(d1)
        else:                                                                                            # tan -> ash through the coat mask
            L = BF.flat(d0); L1 = BF.flat(d1); b = BF.bbox(mask > 0, 2)
            M, edge = V.coat(f, mask, self.gr); y0, y1, x0, x1 = b
            m = M[y0:y1, x0:x1, None]; sub = L[y0:y1, x0:x1]; sub *= (1 - m); sub += L1[y0:y1, x0:x1] * m
            pw = (edge[y0:y1, x0:x1] * .45)[..., None] * sub[..., 3:4]                                    # fresh powder at the front
            sub[..., :3] = sub[..., :3] * (1 - pw) + rgb('#efe9e2') * pw
        k = d['k']; L = rim(L, 16 * k, 6 * k, '#ff6a1e', .35 * fk, 6 * k)                                # the fire on the left wraps his near edge
        B, F = V.flakes(f, mask, powder=Pw)
        img = hizli.ustune(img, B)
        img = hizli.ustune(img, L)
        img = hizli.ustune(img, F)
        return img
