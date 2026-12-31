"""k18  "Ares'i öldürüyorsun."  Night over a burning Greek city seen from above its roofs (kr/koy_sehir.py: its own plates, fires and his light on it).
The colossal Ares looms over the burning houses, a hundred metres tall: a solid figure (kr/dev_ares.py: meshes, one z-buffer, hard cel tones,
a shadow map, tapered ink) in a black-bronze muscled cuirass, layered pauldrons with horns, bracers and plated gauntlets, a torn red
cloak in the hot wind; the film's parametric head with a mane and a beard of fire (kr/dev_bas.py).  He leans in roaring, one clawed hand
closing over the leaping Kratos, the other fist drawn back, the chest open.  Kratos drives the Blade of Olympus in on "öldürüyorsun": a
short white-gold burst, one shake, the blade's light breaking out of cracks in the cuirass (no blood).  He arches round the blade, his
hands fly open, and he topples backward and to his left; his forearm comes down behind the roofs (stone and dust, I + 9), his fire
thins into smoke that trails from his head, and the light in his eyes goes out.  Poses: kr/dev_poz.py.  Slow eased push to the chest."""
import math
import numpy as np, cv2
from motor import W, H, onbellek, hizli
from motor.paint import rgb, f32, smooth, grid, fbm
from motor.ink import Cel, spl, resample
from motor.comp import blur, ease
from motor.kit import shake
from motor.karakter import rim
from motor.fx_core import put, FX, h1, noise, glow_poly, hot
from motor.fx_fire import flames, embers
from motor.fx_break import puffs, billow
from motor.fx_air import ash
from kr.zaman import LEN, at
from kr.set_kit import cached, over, Cam2, M as SM_, PW as SPW, PH as SPH
from kr import koy_sehir as SE, koy_duman as DU
from kr import kratos as KR
from kr import tanri_kit as TK, tanri_ares as AR
from kr import dev_mesh as DM, dev_ares as DA, dev_bas as DB, dev_poz as PZ, dev_hava as DH

FP = dict(rim='#c2340e', body='#f26a12', amber='#fb9c22', hot='#ffd27a', core='#fff3c8', ink='#3a0e08', dark='#1c0506', maroon='#4a0f0c')
AF = dict(rim='#d8400e', body='#ff8a22', amber='#ffb04a', hot='#ffe08a', core='#fffbe8', ink='#4a1206', dark='#2a0806', maroon='#5a160c')   # Ares's own fire
FB = dict(rim='#8f1f0a', body='#c43c0e', amber='#e2641a', hot='#f28a2e', core='#ffb45a', ink='#3a0e08', dark='#1c0506', maroon='#4a0f0c')   # the redder row behind
SMOKE = dict(lit='#6a3a30', mid='#34202a', dark='#1c1219', ink='#0e080c')
AX, AY, AS = 985., 215., 74.                                # Ares: between the eyes (world px), px per unit
WND = (991.2, 427.8)                                        # the breastbone on the design screen: the leap is aimed here
HOR = 570.                                                  # his horizon line (the camera stands at roof height)
LKEY = (.16, -.86, .46)                                     # the burning city: light from below and a little in front
TOPPLE = 31.                                                # degrees he has turned on screen at full fall
ALC = np.array([1.0, .55, .26], f32)                         # his light on the city (kr.koy_sehir keeps it as its own plate)
KS = 22.                                                    # Kratos: px per unit (his head)
DIR = math.radians(-24.)                                    # the thrust direction on screen at the blow (up and to the right)


class Shot:
    id = 'k18'; n = LEN['k18']; finish = dict(bloom=.36, bloom_thr=.72, vig=.22, grain=.013, soft=.12, halation='#ffc8a0')

    def setup(self):
        self.sky = cached('k18_sky', AR.sky); self.hill = cached('koy_sehir_hill', SE.hills)
        self.vil, self.share, self.al, self.fl = city()
        self.I = at('k18', 13, 'öldür') - 1                             # the blow lands just as the word starts
        self.x, self.y = grid(); DA.cuirass(); DA.pauldron(); DA.bracer(); crack_lines()
        self.sm = fbm(H // 2, W // 2, (150, 60, 22), (1, .55, .3), 71, aspect=.6)

    # ---------------------------------------------------------------- camera
    def cams(self, f):
        u = f / (self.n - 1.); p = .4 * u + .6 * float(ease(u)); z = 1 + .05 * p
        tgt = np.array([AX - 960, AY + 150 - 540]) * .35 * p
        br = (1.0 * math.sin(f * .19), .7 * math.sin(f * .14 + 2.))
        sh = shake(f, 16., 3, 2.8, self.I) if f >= self.I else np.zeros(2)
        def cam(k): return TK.TCam(1 + (z - 1) * k, 960 + tgt[0] * k + br[0] * k - sh[0], 540 + tgt[1] * k + br[1] * k - sh[1])
        out = {k: cam(v) for k, v in dict(sky=.3, smoke=.5, ares=.8, city=1.0, kr=.9).items()}
        for name, kk in (('hill', .45), ('v0', .85), ('v1', .95), ('v2', 1.05)):
            zz = 1 + (z - 1) * kk; cy = SM_ + H - (H - 540) / zz                        # keep the bottom centre anchored
            ox = tgt[0] * kk + br[0] * kk - sh[0]; oy = cy - SPH / 2 + (tgt[1] * kk + br[1] * kk - sh[1]) / zz
            out[name] = Cam2(zz, ox / zz, oy)
        return out

    # ---------------------------------------------------------------- Ares
    def state(self, f):
        I = self.I; a = f - I
        fall = TK.ramp_t(f, I + 3, self.n + 3) ** 1.5 if a >= 3 else 0.                     # the topple (Kratos hangs on this curve)
        burn = 1. if a < 0 else (1. + .28 * math.sin(math.pi * min(1., a / 4.))) * (1 - TK.ramp_t(f, I + 4, self.n)) ** .75
        eyes = (1. - TK.ramp_t(f, I + 8, self.n - 1)) ** .6
        crack = PZ.eo(f, I - .6, I + 5); heat = 1. - .72 * TK.ramp_t(f, I + 5, self.n)
        return dict(fall=fall, burn=burn, eyes=eyes, crack=crack if a >= 0 else 0., heat=heat, spin=math.radians(TOPPLE) * fall)

    def wound(self, f, st):
        """where the breastbone sits on the design screen: still before the blow (the leap is aimed at it), then along the topple"""
        fall, th = st['fall'], st['spin']; w = np.array(WND) + [-3. * PZ.ez(f, 0, self.I), 0.]
        if fall <= 0: return w
        piv = np.array([AX, AY + 8.4 * AS]); v = w - piv; c, s = math.cos(th), math.sin(th); sc = 1 - .13 * fall
        return piv + sc * np.array([v[0] * c - v[1] * s, v[0] * s + v[1] * c]) + np.array([40., 30.]) * fall

    def pose(self, f):
        st = self.state(f); cam = DM.Cam(PZ.S0, AX + 4, HOR, PZ.YH, PZ.D); return st, cam, PZ.pose(f, self.I, self.n, self.wound(f, st), cam, st['spin'])

    def ares(self, f, tc):
        """-> dict of layers.  tc = the TCam of his depth: its affine goes into the projection, so nothing is resampled"""
        st, cam, ps = self.pose(f); A = np.array([[tc.z, 0, 960 - tc.cx * tc.z], [0, tc.z, 540 - tc.cy * tc.z]]); cam = DM.Cam(PZ.S0, AX + 4, HOR, PZ.YH, PZ.D, A)
        parts, info = DA.body(ps, f); g = DM.Scene(cam, parts); k = tc.z; burn = st['burn']
        fire_pt = ps['eye'] + ps['R'] @ np.array([.2, 1.3, -.5]); pal, par = DA.palette(); par = par.copy(); par[:, 3] *= min(1., burn * 1.3)
        lay = g.shade(pal, par, LKEY, fire=fire_pt, reach=6.4)
        Ci = Cel(); g.ink(Ci, col='#0d070b', sil=3.3, inner=2.2, seam=1.25, k=k); inkl = Ci.layer(); lay = hizli.kat4(lay, inkl)
        e = cam(ps['eye']); sh = PZ.S0 * k * float(cam.iz(ps['eye'])); tt = (f // 2) / 12.
        rg_ = KR.ex('rage'); rg_['mo'] = 1. + .07 * math.sin(f * 2.1); ex_ = KR.ex(rg_, dict(KR.ex('rage', 'grief', .45), mo=1.15, lid=1.0, sq=0., bin=-.02), ps['hit']); ex_ = KR.ex(ex_, dict(KR.ex('grief'), mo=.10, lid=.35, sq=.1, bin=.02), ps['a2']); qt = 1 - TK.ramp_t(f, self.I + 9, self.n - 4); ex_['teeth'] *= qt; ex_['snarl'] *= qt; ex_['mw'] = ex_['mw'] * qt + .20 * (1 - qt)      # the roar goes slack: no bared teeth at the end
        sweep = -.30 + .10 * math.sin(f * .16); sweep = sweep - 1.0 * ps['hit'] * (1 - ps['a1']) * .35 - 1.15 * ps['a1']          # the mane streams back; as he falls it trails up behind him
        hd = DB.head(float(e[0]), float(e[1]), sh, ps['yaw'], ps['pitch'], ps['roll'], tt, expr=ex_, eyes=st['eyes'], burn=burn, back=sweep)
        return dict(body=lay, g=g, cam=cam, hd=hd, st=st, ps=ps, info=info, eye=e, s=sh, k=k, wound=cam(info['wound']))

    def cracks(self, C, o, w0=1., glow=None):
        """the cuirass breaks open round the blade: jagged cracks on its surface, the blade's light behind them"""
        st, g = o['st'], o['g']; w = o['info']['w']; S = DA.cuirass()['S']; hot = st['heat']; polys = []
        for P, wd, t0 in crack_lines():
            u = np.clip((st['crack'] - t0) / max(1e-6, 1 - t0), 0, 1)
            if u <= .02: continue
            m = max(4, int(len(P) * u)); Q = w(P[:m]); v = DM._debounce(g.visible(Q, .02).astype(int), 5); s = o['cam'](Q)
            for a, b, _ in DM._runs(v, closed=False):
                if b - a < 4: continue
                C.line(s[a:b], wd * 2.6 * w0, '#1c0806', taper=(.02, .8), press=.5, seed=a, tremor=.2); C.line(s[a:b], wd * 1.7 * w0, KR.mixc('#a8280a', '#ff8a2a', hot), taper=(.02, .85), press=.5, seed=a + 1, tremor=.2)
                C.line(s[a:b], wd * .8 * w0, KR.mixc('#ff7a22', '#fffbe6', hot), taper=(.02, .9), press=.4, seed=a + 2, tremor=.2); polys.append(np.vstack([s[a:b] + [0, wd], (s[a:b] - [0, wd])[::-1]]))
        return polys

    # ---------------------------------------------------------------- Kratos and the blade
    def kratos(self, f, cam, wound, th):
        """grip position, blade angle, how deep it is, his pose; after the blow the blade turns with Ares"""
        I = self.I; s = KS * cam.z; Lb = 9.0
        if f < I:
            u = float(np.clip(f / max(1., I), 0, 1)); ue = 1 - (1 - u) ** 1.6; d = np.array([math.cos(DIR), math.sin(DIR)])
            p0 = wound - d * (Lb * s) + np.array([-520, 260]) * cam.z
            p1 = wound - d * (Lb * s * .74)
            g = p0 + (p1 - p0) * ue + np.array([0, -90 * math.sin(math.pi * ue)]) * cam.z
            ang = DIR + .25 * (1 - ue); inside = 0.; pose = 0.
        else:
            ins = 2.9 + 1.3 * TK.ramp_t(f, I, I + 4)
            ang = DIR + math.radians(th); d2 = np.array([math.cos(ang), math.sin(ang)]); g = wound - d2 * (Lb - ins) * s
            inside = ins; pose = TK.ramp_t(f, I + 2, I + 10)
        ca, sa = math.cos(ang), math.sin(ang)
        def Xk(P):
            P = np.asarray(P, float).reshape(-1, 2); x, y = P[:, 0], -P[:, 1]
            return np.c_[g[0] + (x * ca - y * sa) * s, g[1] + (x * sa + y * ca) * s]
        def Xs(P):
            P = np.asarray(P, float).reshape(-1, 2); return np.c_[g[0] + P[:, 0] * s, g[1] - P[:, 1] * s]
        lk = (math.cos(ang), math.sin(ang)) if f >= I else (.3, -1.)
        K = AR.kratos_small(Xk, Xs, s, pose=pose, seed=3, lk=lk, dark=True)
        K = rim(K, -math.cos(ang) * 3, -math.sin(ang) * 3, '#ffd08a', .9 if f >= I else .6, .6)
        K = rim(K, 0, -3, '#ff7a2a', .7, .6)                                   # the burning city below
        B, bl = AR.blade(Xk, s, seed=5, inside=inside)
        return K, B, bl, g, ang

    # ---------------------------------------------------------------- the fires of the city
    @staticmethod
    def hidden(cam, m, mx, my):
        """a plate patch (uint8) of what stands in front of a fire, seen by its layer camera -> screen box x0, y0, x1, y1 and values 0..1"""
        z = cam.z; c0 = cam.pt([mx, my]); c1 = cam.pt([mx + m.shape[1], my + m.shape[0]]); x0, y0 = max(0, int(c0[0])), max(0, int(c0[1])); x1, y1 = min(W, int(c1[0]) + 1), min(H, int(c1[1]) + 1)
        if x1 - x0 < 1 or y1 - y0 < 1: return x0, y0, x0, y0, None
        A = np.float64([[1 / z, 0, (x0 - W / 2) / z + SPW / 2 + cam.ox - mx], [0, 1 / z, (y0 - H / 2) / z + SPH / 2 + cam.oy - my]])
        return x0, y0, x1, y1, cv2.warpAffine(m, A, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE).astype(f32) / 255.

    def fires(self, f, C):
        """small far fires in the roofs, each behind the walls and beams that stand in front of it -> one layer per depth band"""
        t = (f // 2) / 12.; out = [np.zeros((H, W, 4), f32) for _ in range(3)]
        def lay(bi, m, draw):
            x0, y0, x1, y1, hid = self.hidden(C['v%d' % bi], *m)
            if x1 - x0 < 4 or y1 - y0 < 4: return
            c = Cel(x1 - x0, y1 - y0, x0, y0); draw(c); L = c.rgba() * (1 - hid[..., None]); o = out[bi][y0:y1, x0:x1]; o *= 1 - L[..., 3:4]; o += L
        for i, q in enumerate(self.fl):
            cam = C['v%d' % q['band']]; b = cam.pt(q['root']); hp = q['h'] * cam.z * (.92 + .08 * noise(t * 3 + i, 1., 0, 3)); lw = float(np.clip(hp / 70., .5, 1.1))
            def roof(c):
                if hp > 30: flames(c, b, hp * 1.14, t * .9 + i * .41, 170 + i * 3, pal=FB, rows=1, spread=.12, b=.20, hz=.9, sway=.20, lean=-.18, ink=False, dens=.9)
                flames(c, b, hp, t + i * .23, 70 + i * 3, pal=FP, hot=True, rows=1, spread=.10, b=.20, hz=1.05, sway=.17, lean=-.14, lw=lw, dens=1.2)
            lay(q['band'], q['mask'], roof)
            for j, (wq, wm) in enumerate(zip(q['wins'], q['wmask'])):
                w_ = cam.pt(wq); hh = float(np.hypot(*(w_[1] - w_[0])))
                if hh >= 9: lay(q['band'], wm, lambda c: flames(c, np.array([w_[0] * .95 + w_[1] * .05, w_[3] * .95 + w_[2] * .05]), hh * (1.4 + .3 * noise(t * 2 + j, 1., 0, 9 + i)), t + j * .31 + i, 300 + i * 11 + j, pal=FP, hot=True, n=2, rows=1, spread=.08, b=.20, hz=1.3, sway=.16, lean=-.12, lw=.6, dens=1., core=False))
        return out

    def smoke(self, f, C, bi):
        """low dark smoke over the bigger fires of a band: it leans outwards and stays below the city wall, clear of his arms"""
        cols = []
        for i, q in enumerate(self.fl):
            if q['band'] != bi or not q['smoke'] or q['h'] < 24: continue
            p = C['v%d' % bi].pt(q['root'].mean(0)); hp = q['h']; cols.append(dict(x=p[0], y=p[1] - .5 * hp, hgt=min(2.6 * hp + 40, max(30., p[1] - 612.), 105. if bi == 2 else 1e3), w=min(.42 * hp + 5, 24., .24 * max(30., p[1] - 612.) + 6), lean=-.45 if p[0] < 960 else .35, seed=i + 1, n=20, rise=.13, light=1.0 * hp + 10, amt=.95, op=.78, haze=(.55, .38, .18)[bi], kids=5))
        return DU.draw(f, cols, 1., haze='#54211d') if cols else None

    # ---------------------------------------------------------------- frame
    def frame(self, f):
        f = int(f); C = self.cams(f); I = self.I; a = f - I; X, Y = self.x, self.y; t = f / 24.; o = self.ares(f, C['ares']); st = o['st']; hd = o['hd']; k = o['k']; burn = st['burn']; wnd = o['wound']; e = o['eye']
        img = C['sky'].plate(self.sky, AR.MG, AR.MG).copy(); img = over(img, C['hill'].plate(self.hill))
        sm = cv2.remap(self.sm, DH.mirror(X[::2, ::2] / 2 + 10 * t, W // 2 - 1), DH.mirror(Y[::2, ::2] / 2 + 30 * t, H // 2 - 1), cv2.INTER_LINEAR)      # mirrored: no seam at the right edge
        sm = cv2.resize(smooth(-.1, 1.2, sm).astype(f32), (W, H)) * smooth(1000, 300, Y) * .5
        img = img * (1 - sm[..., None]) + sm[..., None] * (rgb('#2a1218') * (1 - smooth(500, 950, Y)[..., None]) + rgb('#8a3a22') * smooth(500, 950, Y)[..., None])
        # the air behind him glows: his fire above, the burning city below
        glow = np.exp(-(((X - e[0] - 40 * k) / (430 * k)) ** 2 + ((Y - e[1] + 40 * k) / (330 * k)) ** 2)) * .46 * min(1.25, burn) + np.exp(-(((X - wnd[0]) / 620.) ** 2 + ((Y - 600) / 190.) ** 2)) * .30
        img = img + glow[..., None] * rgb('#ff6a24')
        img = DH.birds(img, f, wnd, k, behind=True)
        # mane, body, head, beard
        img = DH.trail(img, self, f)                                           # his dying fire: smoke that leaves the mane and trails his fall
        img = over(img, hd['back']); body = o['body']
        body = rim(body, 0, -3.2 * k, '#ff8a3a', .80, .7)                      # a thin hot edge from the fires below
        img = over(img, DH.haze(body, o, Y, f)); img = over(img, hd['face']); img = over(img, hd['fire'])
        ml = np.maximum(hd['back'], hd['fire']); img = img + hot(ml, .42, r=(5, 22, 70), amt=.30 * min(1., burn)) + hd['light']
        # the breastplate breaks open: cracks on its surface with the blade's light in them, a compact burst that is gone in three frames
        lights = np.zeros((H, W, 3), f32)
        if a >= 0:
            Cc = Cel(); pl = self.cracks(Cc, o, k); Lc = Cc.layer(); face_a = np.maximum(hd['face'][..., 3:4], hd['fire'][..., 3:4]); img = over(img, Lc * (1 - face_a))
            r2 = (X - wnd[0]) ** 2 + (Y - wnd[1]) ** 2; rr = np.sqrt(r2); ang_ = np.arctan2(Y - wnd[1], X - wnd[0]); pop = (1.5, 1.0, .58, .34)[a] if a < 4 else .30 * st['heat'] ** 2
            lights += (np.exp(-r2 / (2 * (46 * k) ** 2)) * 1.0 * min(1.5, pop + .25) + np.exp(-r2 / (2 * (150 * k) ** 2)) * .36 * pop)[..., None] * rgb('#ffd890')
            if pl: lights += glow_poly(pl, '#ffb45a', (5, 18), (.55, .35), amt=.75 * st['heat'])
            rp = max(0., 1 - a / 7.); star = np.clip(np.cos(ang_ * 4 + .5) ** 60 + .8 * np.cos(ang_ * 3.5 + 1.5) ** 80, 0, 1) * np.exp(-rr / ((150 + 45 * a) * k))
            lights += (star * .85 * rp * smooth(0, 40, rr))[..., None] * rgb('#fff0c0'); lights *= 1 - .72 * face_a * min(1., .35 + a / 3.)       # the face stays readable
        # Kratos and the blade: once the blade is in, he hangs on Ares's chest (behind the village: he goes down behind the roofs with him)
        K, B, bl, gp, ang = self.kratos(f, C['kr'], wnd if f >= I else C['ares'].spt(self.wound(f, st)), TOPPLE * st['fall'])
        img = img + lights; lw_ = lights; lights = np.zeros((H, W, 3), f32)    # the wound light first: he is a dark shape against it
        if bl is not None: lights += glow_poly([bl], '#fff0c8', (6, 30), (.8, .5), amt=.9 + .35 * (1 - TK.ramp_t(f, I, I + 6)) - .55 * TK.ramp_t(f, I + 4, I + 14) if a >= 0 else .9)
        if a >= 0:
            cool = TK.ramp_t(f, I + 2, I + 10); lights = lights * (1 - .92 * cool * B[..., 3:4])                                       # the glow leaves the steel: ridge and shadow side come back
            if bl is not None:                                                 # the torn plate round the blade: a dark split, its lips glowing
                d = np.array([math.cos(ang), math.sin(ang)]); nn = np.array([-d[1], d[0]]); hw = .5 * float(np.hypot(*(bl[1] - bl[-2]))) if len(bl) > 4 else 12.; hw = max(hw, 10. * k); Cw = Cel()
                Q = np.array([(.10, -2.1), (.42, -1.1), (.30, -.5), (.62, .1), (.34, .6), (.50, 1.2), (.06, 2.2), (-.34, 1.15), (-.16, .5), (-.40, -.1), (-.18, -.7), (-.36, -1.2)]) * hw; Q = wnd + Q[:, :1] * d + Q[:, 1:] * nn
                Cw.fill(wnd + (Q - wnd) * 1.32, KR.mixc('#b8380e', '#ffd88a', st['heat'])); Cw.fill(Q, '#1a0807'); Lw = Cw.layer(); img = over(img, Lw * (1 - np.maximum(hd['face'][..., 3:4], hd['fire'][..., 3:4])))
            img = over(img, B); img = over(img, K)
        img = DH.banks(img, f, X, Y, k, a)                                     # smoke lit from below drifts across his waist
        if a < 6: near = smooth(1.13, 1.19, o['g'].down((o['g'].zb * (o['g'].tb >= 0)).astype(f32)))[..., None] * (1 - TK.ramp_t(f, I, I + 5)); img = over(img, body * near)      # the hand that reaches over the roofs is in front of it
        if 5 <= a < 14:                                                        # the arm that comes down stays solid until its dust hides it (the arm only: not the cloak behind it)
            g = o['g']; arm = g.down(((g.tb >= 0) & (g.M[np.maximum(g.tb, 0)] != DA.CLOTH)).astype(f32))
            img = over(img, DH.haze(body, o, Y - 40, f) * (arm * smooth(1300, 1440, X) * TK.ramp_t(f, I + 4, I + 7) * (1 - TK.ramp_t(f, I + 10, I + 14)))[..., None])
        # the city, far to near.  His fire lights it from behind: ridges, flat roofs and the street; it dies with him.  The blow throws one white-gold flash down on it
        FL = self.fires(f, C); gx = (e[0] * .6 + wnd[0] * .4); flash = (1.6, .9, .5, .25)[a] if 0 <= a < 4 else 0.
        gl = ((.26 + .50 * np.exp(-((X - gx) / 560.) ** 2)) * min(1.2, burn))[..., None] * ALC + (np.exp(-((X - wnd[0]) / 520.) ** 2) * smooth(1080, 600, Y) * .55 * flash)[..., None] * rgb('#ffd9a0')
        img = DH.impact(img, f, I + 9, self)                                   # his forearm comes down behind the city wall: stone and dust
        cov = np.zeros((H, W, 1), f32)
        for bi in range(3):
            cam = C['v%d' % bi]; L = cam.plate(self.vil[..., bi * 4:bi * 4 + 4]); s_ = cam.plate(self.share[..., bi]); fk = 1 + .11 * noise(X[0] / 420. + 7 * bi, t * 3.4, bi, 21) + .05 * noise(X[0] / 160., t * 8., bi, 22)
            L[..., :3] = L[..., :3] * (1 + s_ * (fk[None, :] - 1))[..., None] + cam.plate(self.al[..., bi * 3:bi * 3 + 3]) * gl
            cov = np.maximum(cov, L[..., 3:4]); img = over(img, L); sm_ = self.smoke(f, C, bi); g = FL[bi]; img = img + blur(g[..., :3], (10, 16, 26)[bi]) * (.5, .45, .40)[bi]
            if sm_ is not None: img = over(img, sm_)
            img = put(img, g); img = img + blur(g[..., :3], (3, 5, 7)[bi]) * .25
            if bi == 1:                                                        # fire-lit haze standing over the left quarter: the dark leaping Kratos reads against it, then it thins
                hx, hy = cam.spt((250., 690.)); tx = cv2.remap(DH.tex(), DH.mirror(X * .9 + 5 * t + 300, W - 1), DH.mirror(Y * .8, H // 2 - 1), cv2.INTER_LINEAR)
                h_ = np.clip(np.exp(-(((X - hx) / 400.) ** 2 + ((Y - hy) / 105.) ** 2)) * (.46 + .16 * tx) * (1 - .7 * TK.ramp_t(f, I, I + 8)), 0, 1)[..., None]; img = img * (1 - h_) + rgb('#b4552b') * h_
        if a >= 0: lights = lights * (1 - cov * TK.ramp_t(f, I + 3, I + 9))      # the blade sinks behind the city: so does its glow
        if a < 0: img = over(img, B); img = over(img, K)                  # still leaping in over the roofs
        if f < I:                                                            # speed lines behind the leap
            Cl = Cel(); d = np.array([math.cos(ang), math.sin(ang)]); nn = np.array([-d[1], d[0]])
            for j in range(7):
                o_ = (h1(j, f // 2) - .5) * 120; st_ = gp - d * (60 + 80 * h1(j, 2)) + nn * o_
                Cl.line(np.array([st_, st_ - d * (140 + 120 * h1(j, 3))]), 2.2, '#ffe0b0', taper=(.6, .1), seed=j, alpha=.55)
            img = put(img, Cl.layer())
        img = img + lights + lw_ * .12                                     # the blade glow, and a little of the wound light over the roofs
        img = DH.birds(img, f, wnd, k, behind=False)
        img = put(img, embers(f, 80, 11, box=(0, 200, W, 1080), wind=(-40., -170.), pal=FP, near=.10, size=.9, life=2.2))
        if burn > .15: img = put(img, embers(f, int(46 * min(1.2, burn)), 23, wind=(70., -150.), pal=AF, near=.0, size=.8, life=1.3, origin=(float(e[0]) + 60, float(e[1]) - 60), spread=230.))
        img = put(img, ash(f, 40, seed=5, wind=(-60., 30.), size=(2, 7), glow=.3))
        if a == 0: q = np.exp(-(r2 / (2 * (330 * k) ** 2)))[..., None]; img = img * (1 - .20 * q) + rgb('#fff4dc') * (.13 + .42 * q)         # the blow: white-gold at the chest, the figure still there
        elif a == 1: img = img + rgb('#ffe0b0') * .06
        return np.clip(img, 0, 4.).astype(f32)


_CR = []


def crack_lines():
    """[(points on the cuirass (body frame), width px, start fraction)]: jagged branches from the wound"""
    if _CR: return _CR
    S = DA._torso(False); r = np.random.default_rng(18); base = np.radians([8, 52, 97, 140, 176, 214, 252, 288, 330])
    def walk(p, a, L, w, t0, depth):
        P = [np.array(p, float)]; n = max(4, int(L / .16))
        for q in range(n):
            a += r.normal(0, .42) * (1 if q else .3); P.append(P[-1] + np.array([math.cos(a), math.sin(a)]) * L / n)
            if depth < 2 and q in (int(n * .35), int(n * .62)) and r.random() < .8: walk(P[-1], a + r.choice((-1, 1)) * r.uniform(.6, 1.1), L * r.uniform(.30, .5), w * .6, t0 + (1 - t0) * (q + 1) / n * .8, depth + 1)
        P = np.array(P); P = P[(np.abs(P[:, 0]) < 1.9) & (P[:, 1] > -3.2) & (P[:, 1] < 1.0)]
        if len(P) < 3: return
        Q = np.array([np.interp(np.linspace(0, len(P) - 1, (len(P) - 1) * 6 + 1), np.arange(len(P)), P[:, i]) for i in (0, 1)]).T; _CR.append((S.front(Q, lift=.02)[0], w, t0))
    for i, a in enumerate(base): walk((0., 0.), a + r.normal(0, .12), r.uniform(1.1, 2.1) * (1.15 if i % 2 else .9), 4.4 if i % 2 else 3.2, .0, 0)
    return _CR


def city():
    """the plates of kr.koy_sehir, built once -> (stack, share, his light, fires)"""
    import os
    if not all(os.path.exists(onbellek.not_al('cache/koy_sehir_' + q)) for q in ('stack.npy', 'share.npy', 'ares.npy', 'fires.pkl')):
        q = SE.city()
        for k in ('stack', 'share', 'ares'): onbellek.npy_yaz('cache/koy_sehir_%s.npy' % k, q[k].astype(np.float16))
        onbellek.nesne_yaz('cache/koy_sehir_fires.pkl', q['fires'])
    return tuple(np.load('cache/koy_sehir_%s.npy' % k).astype(f32) for k in ('stack', 'share', 'ares')) + (onbellek.nesne_oku('cache/koy_sehir_fires.pkl'),)
