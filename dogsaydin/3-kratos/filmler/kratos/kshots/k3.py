"""k3  "Sonra karının ve kızının külünü teninde taşırdın."  A Greek village burning at night: two white-washed houses frame the street
(left roof fallen in, right roof ablaze), a hill of houses with fires behind, smoke banks lit orange from below, embers up, grey ash down.
Kratos chest-up a little left of centre, facing us: shock -> at 'külünü' a gust of ash sweeps the frame and over him -> from 'teninde'
to the end of 'taşırdın' his skin turns ash-white top-down (two renders blended through a ragged coat mask), flakes stay on him,
grief -> rage.  Slow push-in."""
import math
import numpy as np, cv2
from motor import W, H, onbellek, hizli
from motor.paint import rgb, f32, smooth, grid, fbm
from motor.ink import Cel
from motor.comp import blur, ease, lerp_keys
from motor.fx_core import put, noise, h1
from motor.fx_fire import flames, embers
from motor.fx_air import snow
from kr.zaman import LEN, at
from kr.set_kit import cached, rig, layer_cam, over, M, PW, PH
from kr import koy_set as V, koy_on as ON, koy_duman as DU, set_ash as A
from kr import kratos as KR
import os

FP = dict(rim='#c2340e', body='#f26a12', amber='#fb9c22', hot='#ffd27a', core='#fff3c8', ink='#3a0e08', dark='#1c0506', maroon='#4a0f0c')
FB = dict(rim='#7a1a08', body='#b8360c', amber='#d8560f', hot='#ee7c1c', core='#f79a30', ink='#3a0e08', dark='#1c0506', maroon='#4a0f0c')     # the deeper row behind
K3 = dict(cx=900., cy=440., s=228.)
# smoke columns: (fire, dx, dy, height px, width px, options), one group behind the mid band, one behind the near band, one over it
SMOKE = [[('temple', 10, -36, 330, 50, dict(seed=4, light=110, haze=.34, lean=-.35)), ('m5', 30, -50, 620, 92, dict(seed=6, light=170, haze=.25, lean=-.30))],
         [('m3', -10, -70, 760, 120, dict(seed=5, light=200, haze=.16, lean=-.38))],
         [('ruin', -40, -190, 960, 205, dict(seed=1, light=330, amt=1.2, lean=-.46)), ('big', 0, -200, 960, 235, dict(seed=2, light=400, amt=1.4, lean=-.30))]]


class Shot:
    id = 'k3' ; n = LEN['k3']; finish = dict(bloom=.34, vig=.20, grain=.013, soft=.12)

    def setup(self):
        self.sky = cached('koy_sky', ON.sky); self.par = cached('koy_wall', ON.wall)
        if not all(os.path.exists(onbellek.not_al('cache/koy_' + q)) for q in ('village.npy', 'share.npy', 'fires.pkl')):
            q = V.build(); onbellek.npy_yaz('cache/koy_village.npy', q['stack'].astype(np.float16)); onbellek.npy_yaz('cache/koy_share.npy', q['share'].astype(np.float16)); onbellek.nesne_yaz('cache/koy_fires.pkl', q['fires'])
        self.vil = np.load('cache/koy_village.npy').astype(f32); self.share = np.load('cache/koy_share.npy').astype(f32); self.fl = onbellek.nesne_oku('cache/koy_fires.pkl')
        self.by = {}
        for q in self.fl: self.by.setdefault(q['name'], q)
        x, y = grid(); n = fbm(H, W, (240, 90), (1, .5), 17, aspect=2.6)
        self.haze = [np.clip(a * np.exp(-((y - yc) / s_) ** 2) * (.55 + .45 * np.exp(-((x - 1500) / 520.) ** 2) + .35 * np.exp(-((x - 330) / 380.) ** 2)) * (1 + .22 * n), 0, .8).astype(f32) for a, yc, s_ in ((.50, 400, 150.), (.26, 560, 120.))]
        self.w = dict(kar=at('k3', 2, 'karının'), kul=at('k3', 2, 'külünü'), ten=at('k3', 2, 'teninde'), tas=at('k3', 2, 'taşırdın'), end=at('k3', 2, 'taşırdın', 'end'))

    # ---------------------------------------------------------------- Kratos (kr.kratos)
    def kratos_pose(self, f):
        """shock building from 'karının', flinch + blink in the gust, grief while the ash takes his skin, rage on 'taşırdın'"""
        w = self.w; fl = math.exp(-max(0, f - w['kul'] - 3) / 4.) * (f >= w['kul'] + 3)
        X = lambda a, b, t: {k_: a[k_] * (1 - t) + b[k_] * t for k_ in KR.KEY}
        E = KR.EXPR; shock = dict(E['calm'], lid=.97, sq=.04, bin=.035, bout=.03, fore=.75, mo=.20, mw=.22, frown=.15, glab=.25, flare=.35, chin=0.)
        sm = lambda a, b: float(ease((f - a) / max(1., b - a)))
        ex = X(E['glare'], shock, sm(w['kar'] - 2, w['kar'] + 5))
        ex = X(ex, E['grief'], sm(w['kul'] + 5, w['ten'] - 1))
        ex = X(ex, E['rage'], .9 * sm(w['tas'] - 3, w['tas'] + 4))
        return dict(yaw=.04 - .05 * fl, pitch=-.02 - .03 * ease((f - w['ten']) / 20.), roll=.02 * fl, look=(.01 * fl, -.02 * fl), expr=ex,
                    blink=float(np.interp(f, [w['kul'] + 3, w['kul'] + 5, w['kul'] + 8], [0, 1, 0])), tat=1.,
                    tears=.7 * sm(w['kul'] + 8, w['ten'] + 6) * (1 - sm(w['tas'], w['tas'] + 6)))

    def kratos(self, f, cam):
        """-> [figure, stuck flakes] premultiplied RGBA.  kr.kratos lights him ('fire'); the set adds the ash coat (two renders, skin 0 and 1,
        blended through the ragged coat mask, powder at the front) and the flakes that stick to him."""
        p = self.kratos_pose(f); cx, cy = cam.spt((K3['cx'], K3['cy'])); s = K3['s'] * cam.z
        dr = lambda sk: sum_layers(KR.draw(cx, cy, s, p['yaw'], p['pitch'], p['roll'], f=f, era='greek', skin=sk, tat=1., beard='goatee', expr=p['expr'],
                                           look=p['look'], blink=p['blink'], light='fire', body='bust', scar=True, seed=5, tears=p['tears'], grit=.65)['layers'])
        m, band = A.coat_mask(f, self.w['ten'], self.w['end'], cx, cy, s)
        L0 = dr(0.) if (m is None or m.min() < .999) else None
        if m is None: L = L0
        else:
            L1 = dr(1.); L = L1 if L0 is None else L0 * (1 - m[..., None]) + L1 * m[..., None]
            pw = band * L[..., 3] * np.clip(np.roll(A.grain(3), (7 * f) % 40, 1) * .55 + .15, 0, 1)
            L[..., :3] = L[..., :3] * (1 - pw[..., None] * .55) + rgb('#e2dbd0') * L[..., 3:4] * pw[..., None] * .55            # powder at the front
        F = A.stuck_flakes(f, L[..., 3], cx, cy, s, (self.w['kul'] + 2, self.n + 4), gust_t0=self.w['kul'] - 2)
        F = F * L[..., 3:4]
        return [L, F]

    # ---------------------------------------------------------------- the burning village (kr/koy_*)
    @staticmethod
    def hidden(cam, m, mx, my):
        """a plate patch (uint8) seen by a layer camera -> screen box x0, y0, x1, y1 and its values 0..1"""
        z = cam.z; c0 = cam.pt([mx, my]); c1 = cam.pt([mx + m.shape[1], my + m.shape[0]]); x0, y0 = max(0, int(c0[0])), max(0, int(c0[1])); x1, y1 = min(W, int(c1[0]) + 1), min(H, int(c1[1]) + 1)
        if x1 - x0 < 1 or y1 - y0 < 1: return x0, y0, x0, y0, None
        A = np.float64([[1 / z, 0, (x0 - W / 2) / z + PW / 2 + cam.ox - mx], [0, 1 / z, (y0 - H / 2) / z + PH / 2 + cam.oy - my]])
        return x0, y0, x1, y1, cv2.warpAffine(m, A, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE).astype(f32) / 255.

    def fires(self, f, cams):
        """living fire: every burning house, the temple and the burning trees, each hidden behind the walls, beams and houses that stand in front of
        it; tongues out of the visible windows -> one RGBA layer per depth band (0 far, 1 mid, 2 near)"""
        t = (f // 2) / 12.; out = [np.zeros((H, W, 4), f32) for _ in range(3)]
        for i, q in enumerate(self.fl):
            cam = cams[q['band']]; z = cam.z; b = cam.pt(q['root']); near = q['band'] == 2; tree = q['name'] == 'tree'; hp = q['h'] * z * (.92 + .08 * noise(t * 3 + i, 1., 0, 3))
            x0, y0, x1, y1, hid = self.hidden(cam, *q['mask'])
            if x1 - x0 < 6 or y1 - y0 < 6: continue
            C = Cel(x1 - x0, y1 - y0, x0, y0); k = q['k'] / 50.
            if not tree and hp > 60: flames(C, b, hp * 1.16, t * .9 + i * .41, 170 + i * 3, pal=FB, rows=1, spread=.14, b=.20, hz=.9, sway=.20, lean=-.20, ink=False, dens=.9)       # a deeper, redder row behind
            flames(C, b, hp, t + i * .23, 70 + i * 3, pal=FP, hot=True, rows=1 if tree or hp < 60 else 2, spread=.10 if not tree else .02, b=.24 if tree else .17 if near else .20, hz=1.0 + .2 * near, sway=.17, lean=-.16, lw=max(.7, 1.4 * k),
                   dens=1.3 if not tree else .8)
            L = C.rgba() * (1 - hid[..., None]); o = out[q['band']][y0:y1, x0:x1]; o *= 1 - L[..., 3:4]; o += L
        for bi in range(3):                                                                  # windows: short tongues licking up the wall, behind rails and beams
            C = Cel(); n = 0; cam = cams[bi]
            for i, q in enumerate(self.fl):
                if q['band'] != bi: continue
                for j, (wq, wm) in enumerate(zip(q['wins'], q['wmask'])):
                    wq = cam.pt(wq); hh = float(np.hypot(*(wq[1] - wq[0]))); r = h1(i, j, 5)
                    if hh < 9 or r > .78: continue
                    bb = np.array([wq[0] * .95 + wq[1] * .05, wq[3] * .95 + wq[2] * .05]); fh = hh * (1.35 + .55 * r + .30 * noise(t * 2 + j, 1., 0, 9 + i)); c_ = C
                    if wm is not None:
                        x0, y0, x1, y1, hid = self.hidden(cam, *wm)
                        if x1 - x0 < 4 or y1 - y0 < 4: continue
                        c_ = Cel(x1 - x0, y1 - y0, x0, y0)
                    else: n += 1
                    flames(c_, bb, fh, t + j * .31 + i, 300 + i * 11 + j, pal=FP, hot=True, n=2 if hh < 24 else 3, rows=1, spread=.08, b=.20, hz=1.3, sway=.16, lean=-.14, lw=max(.6, hh / 50.), dens=1., core=False)
                    if wm is not None: L = c_.rgba() * (1 - hid[..., None]); o = out[bi][y0:y1, x0:x1]; o *= 1 - L[..., 3:4]; o += L
            if n: L = C.layer(); out[bi] = out[bi] * (1 - L[..., 3:4]) + L
        return out

    def smoke(self, f, cams, fk):
        """rolling columns from the fires, leaning left with the wind -> (behind the mid band, behind the near band, over the near band)"""
        out = []
        for grp in SMOKE:
            cols = []
            for nm, dx, dy, hgt, w, o in grp:
                q = self.by[nm]; p = cams[q['band']].pt(q['root'].mean(0)); cols.append(dict(o, x=p[0] + dx, y=p[1] + dy, hgt=hgt, w=w))
            out.append(DU.draw(f, cols, fk))
        return out

    # ---------------------------------------------------------------- frame
    def frame(self, f):
        t = f / 24.; st = rig(f, self.n, 1.0, 1.06, drift=(-6., -12.))
        cS, cHl, cF, cM, cN, cP, cK = (layer_cam(st, k) for k in (.20, .32, .42, .55, .70, .90, 1.0))
        X, Y = grid(); fk = 1 + .07 * noise(t * 4.2, 3., 0, 5) + .05 * noise(t * 11, 1., 0, 6)
        img = cS.plate(self.sky); cams = (cF, cM, cN); FL = self.fires(f, cams); SMK = self.smoke(f, cams, 1 + .3 * (fk - 1))
        for bi, cam in enumerate(cams):
            if bi:                                                                             # warm haze lying between the depths, then their smoke
                hz = self.haze[bi - 1][..., None]; img = img * (1 - hz) + rgb(('#5e2014', '#3c1410')[bi - 1]) * hz; img = over(img, SMK[bi - 1])
            L = cam.plate(self.vil[..., bi * 4:bi * 4 + 4]); sh = cam.plate(self.share[..., bi]); fl = 1 + .11 * noise(X[0] / 420. + 7 * bi, t * 3.4, bi, 21) + .05 * noise(X[0] / 160., t * 8., bi, 22)
            L[..., :3] *= (1 + sh * (fl[None, :] - 1))[..., None]; img = over(img, L)                              # the walls breathe with the fire
            g = FL[bi]; img = img + blur(g[..., :3], (14, 26, 60)[bi]) * (.45, .40, .34)[bi] * fk; img = put(img, g); img = img + blur(g[..., :3], (5, 8, 12)[bi]) * .28
        img = over(img, SMK[2]); kx, ky = cK.spt((K3['cx'], K3['cy'] + 30)); img = img * (1 - .46 * np.exp(-(((X - kx) / 330.) ** 2 + ((Y - ky) / 360.) ** 2) ** 1.4))[..., None]      # quieter right behind his head
        img = put(img, embers(f, 60, 4, box=(0, 0, 1920, 900), wind=(-60., -150.), pal=FP, near=.06, size=.9, life=2.4))
        for j, (nm, n_) in enumerate((('big', 46), ('ruin', 34))):                          # sparks torn up along the two big columns
            p = cN.pt(self.by[nm]['root'].mean(0)); img = put(img, embers(f, n_, 40 + j, origin=(p[0], p[1] - 60), spread=150., wind=(-95., -230.), pal=FP, near=.0, size=1.15, life=2.0, swirl=60.))
        img = over(img, cP.plate(self.par))
        img = put(img, snow(f, n=(260, 90, 0, 0), wind=-38., fall=58., seed=8, col='#a89e96', shade='#6e6468', size=.9, op=.6))
        img = put(img, A.ash_fall(f))
        # gust, part 1 (behind him): far/mid flakes and the veil
        gf, gn, gv, gd = A.gust(f, self.w['kul'] - 2)
        if gf is not None:
            gc = rgb('#5e524e') * (1 - Y[..., None] / H) + rgb('#9a6a52') * (Y[..., None] / H)
            img = img * (1 - gv[..., None] * .80) + gv[..., None] * .80 * gc; img = put(img, gf)
        for L in self.kratos(f, cK): img = over(img, L)
        if gn is not None:                                                             # the dense front passes in front of him too
            fr = np.clip(gv * .22 + gd * .55, 0, .8)[..., None]
            img = over(img, gn); img = img * (1 - fr) + fr * (rgb('#8a7c74') * (1 - Y[..., None] / H) + rgb('#a87c62') * (Y[..., None] / H))
        img = put(img, snow(f, n=(0, 0, 0, 8), wind=-50., fall=70., seed=31, col='#b0a69e', shade='#6a6064', size=1.1, op=.8))
        return img


def sum_layers(Ls):
    o = np.zeros((H, W, 4), f32)
    for L in Ls: o = hizli.kat4(o, L, True)
    return o
