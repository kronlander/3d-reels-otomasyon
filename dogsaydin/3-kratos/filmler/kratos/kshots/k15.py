"""k15  "Yerdekiler: karın ve kızın."  The aftermath, told only by objects (no bodies, no blood, no wounds).  Inside the burning
temple, a camera on the floor.  Kratos drops to his knees in the mid-ground ('Yerdekiler': dust rolls out from his knees, his head is
above the frame), the Blades of Chaos lie on the floor beside him, their chains still on his forearms.  In front of the lens lie her
fallen veil (thin linen with a woven border, a small fire eating into its far end) and a hand-carved wooden horse on wheels, propped
on a chip of marble, one wheel still turning; its pull cord ends in the folds of the veil.  The focus leads softly: him, then the veil
on 'karın', then the toy on 'kızın'; both objects stay readable from the first second on.  The camera drifts right along the floor and
tilts a little down.  Veil, toy, fire and floor: kr/esya_*.py."""
import math
import numpy as np, cv2
from motor import W, H, hizli
from motor.paint import rgb, f32, smooth, grid
from motor.ink import Cel, spl
from motor.comp import blur, ease
from motor.fx_core import put, noise, FX
from motor.fx_fire import embers
from motor.fx_air import ash
from motor.karakter import rim
from kr.zaman import LEN, at
from kr import baskin_set as S, baskin_fig as BF, baskin_kit as K, baskin_obj as O
from kr import esya_ras as ER, esya_sahne as ES, esya_ates as EA

PW, PH = 2112, 1272
C0 = (1056., 636.)
CAM = ((0.3, -1.4, .25), 0., -3., 1150.)
KN = (0.40, 0.12)                    # between his knees on the floor
BLADES = (((-.50, .30), math.radians(158)), ((1.25, .38), math.radians(22)))
D_K, D_V, D_T, D_B = 1.52, .80, .98, 7.                                          # depths (m) for the focus pulls
KB = 18.                                                                        # defocus px per diopter
LK = dict(base_palette='fire', key=(-.62, .10, .32), t0=.34, t1=.72, rim='#ffd890', rim2='#ff6a1e', cool='#3a2850', cool_amt=.55)


def _cam(): return S.Cam3(CAM[0], CAM[1], math.radians(CAM[2]), CAM[3], PW / 2, PH / 2)


class Shot:
    id = 'k15'; n = LEN['k15']; finish = dict(bloom=.30, vig=.30, grain=.014, soft=.10)

    def setup(self):
        P = {}
        def get(k):
            if not P: P.update(S.int_plate(_cam(), PW, PH))
            return P[k]
        self.back = K.cached('k15_back', lambda: get('back')); self.front = K.cached('k15_front', lambda: get('front'))
        self.fires = K.cached_pk('k15_fires', lambda: get('fires'))
        cam = _cam(); self.pcam = cam
        self.esya = ES.Esya(cam)
        self.w = dict(yer=at('k15', 11, 'Yerdekiler'), kar=at('k15', 11, 'karın'), kiz=at('k15', 11, 'kızın'))
        fl = cam(np.array([(KN[0], KN[1], 0.)]))[0]; self.s = .13 * cam.scale((KN[0], KN[1], .7))
        self.floor = fl                                                          # plate px of the knees' floor contact
        self.blade_pts = [(cam, p, a) for p, a in BLADES]
        def ratio():                                                             # knee bottom below the eyes, in head units (this pose)
            d = self.fig(960., 100., 60., 0); return np.array([max(q['knee'][1] for q in d['knees']) - 100.]) / 60.
        self.kr = float(K.cached('k15_kr', ratio)[0])

    # ---------------------------------------------------------------- camera, focus, the fall
    def cam(self, f):
        u = float(ease(f / (self.n - 1.))); sh = self.shake(f)
        return (C0[0] - 34. + 110. * u + sh[0] + .8 * math.sin(f * .17), C0[1] - 18. + 58. * u + sh[1] + .6 * math.sin(f * .13 + 1.), 1. + .09 * u)

    def shake(self, f):
        t = f - self.w['yer']
        if t < 0: return (0., 0.)
        a = 3.2 * math.exp(-t / 2.2); return (a * math.sin(t * 2.9), a * math.cos(t * 3.7) * 1.2)

    def focus(self, f):
        w = self.w; e = lambda a, b: float(ease((f - a) / (b - a)))
        D = 1 / D_K + (1 / D_V - 1 / D_K) * e(w['kar'] - 6, w['kar'] + 2)
        return D + (1 / D_T - 1 / D_V) * e(w['kiz'] - 5, w['kiz'] + 2)

    def sig(self, f, d): return KB * abs(1. / d - self.focus(f))

    def sig_obj(self, f, d, w0):
        """defocus of the two objects: the same focus pull, but held so shallow that both stay readable from about frame 18 on"""
        e = float(ease((f - 6.) / 13.)); return min(self.sig(f, d), 4.6 + (1.9 - 4.6) * e) * (1 - float(ease((f - w0 + 8.) / 10.))) + self.away(f, d)

    def away(self, f, d):
        """the veil softens a touch once the focus has gone on to the toy"""
        return 1.0 * float(ease((f - self.w['kiz'] + 5.) / 7.)) if d == D_V else 0.

    def drop(self, f):
        """the fall onto his knees: px (plate) above the floor; contact on 'Yerdekiler', a small settle after"""
        t0 = self.w['yer']
        if f < t0: tt = float(np.clip((f - (t0 - 3.)) / 3., 0, 1)); return -.16 * self.s / .13 * (1 - tt * tt)
        t = f - t0; return 3.0 * math.exp(-t / 3.) * math.sin(min(t, 6) * .52)

    # ---------------------------------------------------------------- the toy's small movements
    def hop(self, f):
        """the floor jumps under his knees: the horse's nose lifts and knocks back down 4 frames later, then rattles to rest on the wooden
        knocks of the sound (+4, +7, +11, +17 frames)"""
        t = f - self.w['yer']
        for a, b, h in ((0, 4, .060), (4, 7, .020), (7, 11, .010), (11, 17, .004)):
            if a < t < b: q = (t - a) / (b - a); return h * 4 * q * (1 - q)
        return 0.

    def spin(self, f):
        """the loose front wheel: set turning by the blow, runs down and catches on 'kızın' + 2, rocks back and stops (clicks at +2, +5, +9)"""
        t0, t1 = self.w['yer'] + 1., self.w['kiz'] + 2.; A = 7.4
        if f <= t0: return 0.
        if f < t1: return A * (1 - (1 - (f - t0) / (t1 - t0)) ** 1.6)
        t = f - t1; e = lambda q: .5 - .5 * math.cos(math.pi * min(1., max(0., q))); return A - .24 * e(t / 3.) + .13 * e((t - 3.) / 4.)

    # ---------------------------------------------------------------- frame
    def frame(self, f):
        t = f / 24.; cur = self.cam(f); ref = (C0[0], C0[1], 1.)
        vB, vK = (K.depth_view(ref, cur, k) for k in (.45, 1.)); kam = ER.Kam(self.pcam, C0, cur, D_K)
        fk = 1 + .08 * noise(t * 4.2, 3., 0, 5) + .05 * noise(t * 11, 1., 0, 6)
        mx, my, _, _, dd = kam.floor_maps(); back = cv2.remap(self.back, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101); img = back
        Lr, lr = K.set_fires(f, self.fires, vB, kinds=('wall', 'roof', 'statue'), lw=1.1); img = put(img, FX(Lr, lr * fk))
        Lf = vB.plate(self.front); img = hizli.ustune(img, Lf)
        Lb, lb = K.set_fires(f, self.fires, vB, kinds=('beam',), lw=1.0); img = put(img, FX(Lb, lb * fk))
        img = put(img, embers(f, 60, 15, box=(0, 0, 1920, 900), wind=(20., -120.), pal=K.FP, near=.0, size=.9, life=2.6))
        img = blur(img, self.sig(f, D_B))
        # the floor close to the lens comes out of the blur: three blur levels mixed by the depth of each row
        sr = KB * np.abs(1. / np.clip(dd, .5, 3.) - self.focus(f)); sr = np.minimum(sr, 3.4 + 3. * smooth(1., 1.8, dd))
        nf = smooth(2.9, 1.5, dd); y0 = max(0, int(np.argmax(nf > 0)) - 24); s = slice(y0, H); bk = np.ascontiguousarray(back[s]); b1, b2 = blur(bk, 2.), blur(bk, 6.)
        w0 = np.interp(sr[s], [0, 2.], [1, 0])[:, None, None].astype(f32); w2 = np.interp(sr[s], [2., 6.], [0, 1])[:, None, None].astype(f32); near = bk * w0 + b2 * w2 + b1 * (1 - w0 - w2)
        n_ = nf[s][:, None, None].astype(f32); img[s] = img[s] * (1 - n_) + near * n_
        img = img * (.80 + .20 * fk)
        # the small fire breathes; it brightens a little once the cloth begins to crackle
        u = f / (self.n - 1.); amp = .86 + .22 * float(smooth(22, 36, f)); fk2 = 1 + .13 * noise(t * 5.1, 7., 0, 9) + .08 * noise(t * 12.5, 2., 0, 10)
        img = EA.floor_light(self.esya, kam, u, fk2, amp, img)
        # him, his blades and chains
        Kl, kli = self.kratos(f, vK, fk)
        img = hizli.ustune(img, Kl) + kli
        # the veil, the toy, the fire
        X = self.esya; o = X.draw(kam, f, self.n, hop=self.hop(f), spin=self.spin(f), fk=fk2 * amp); roi = o['roi']
        sv, st = self.sig_obj(f, D_V, self.w['kar']), self.sig_obj(f, D_T, self.w['kiz'])
        full = lambda a: np.pad(a, ((roi[1], H - roi[3]), (roi[0], W - roi[2]), (0, 0)))
        Lv, Lt = blur(full(o['veil']), sv), blur(full(o['toy']), st); a = np.clip(Lv[..., 3:4] + Lt[..., 3:4], 0, 1)
        img = img * (1 - a) + Lv[..., :3] + Lt[..., :3]
        Fl = blur(EA.fire(f, X, X.SS_, X.GG, kam, o['z'], roi, amp), sv); img = hizli.ustune(img, Fl)
        em = full(o['light']); img = img + (blur(em, 5.) * .55 + blur(em, 18.) * .55) * fk2 + (blur(Fl[..., :3], 12.) * .30 + blur(Fl[..., :3], 48.) * .26) * fk2
        img = put(img, EA.smoke(f, X, X.SS_, X.GG, kam))
        La, la = EA.flakes(f, X, X.SS_, X.GG, kam); img = put(img, FX(blur(La, sv * .7) * (1 - Fl[..., 3:4]), la))
        img = put(img, ash(f, 40, 23, wind=(-12., 55.), size=(3, 9), glow=.3, near=3))
        img = put(img, embers(f, 12, 25, box=(0, 400, 1920, 1080), wind=(-10., -120.), pal=K.FP, near=.0, size=1.0, life=2.0))
        return img.astype(f32)

    def kratos(self, f, v, fk):
        """the kneeling figure (head above the frame), floor blades, chains, contact shadows, dust -> premult RGBA (defocused)"""
        s = self.s * v.z; fx, fy = self.floor; dy = self.drop(f)
        fl = v.pt((fx, fy)); cx, cy = fl[0], fl[1] + dy - self.kr * s
        d = self.fig(cx, cy, s, f)
        C = Cel(); pal = d['pal']; k = d['k']
        for kk in (d['knees'] or []):                                                      # contact shadows under the knees
            x0 = kk['knee'][0]; a = np.linspace(0, 6.28, 20)
            C.fill(np.c_[x0 + np.cos(a) * kk['u'] * 1.1, fl[1] + 2 + np.sin(a) * kk['u'] * .16], '#0e0606', .6 * smooth(-8, 0, dy))
        L = C.layer()
        F = BF.flat(d); F = rim(F, -10 * k, 6 * k, '#ff7a2a', .6 * fk, 5 * k); F = rim(F, 9 * k, 5 * k, '#ffb060', .45 * fk, 4 * k)
        kb = max(q['knee'][1] for q in d['knees']); sy = fl[1] + dy - kb                    # knees exactly on the floor (+ the fall)
        F = cv2.warpAffine(F, np.float32([[1, 0, 0], [0, 1, sy]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)   # (no gap above his arms)
        for q in d['knees']: q['knee'] = q['knee'] + [0, sy]
        for a_ in d['arms']: a_['fc'] = a_['fc'] + [0, sy]
        F[..., :3] *= .86
        Cb = Cel(); gs = []
        for (p, a), arm in zip(BLADES, sorted(d['arms'], key=lambda q: q['sg'])):
            q = np.array([[p[0], p[1], 0.]]); pp = v.pt(self.pcam(q)[0])
            vcam = self._vcam(v)
            g = O.floor_blade(Cb, vcam, p, a, .70, pal, k, seed=11 + arm['sg'], heat=.62, tilt=.85, flip=1.); gs.append(g['g'])
            wrist = arm['fc'] - arm['fd'] * arm['R'] * 1.4
            mid = np.array([(g['grip'][0] * .55 + wrist[0] * .45), fl[1] - 4])
            O.chain_line(Cb, [g['grip'], mid, wrist], s, pal, lw=max(1., 1.2 * k * 1.6))
        Lb = Cb.layer()
        out = hizli.kat4(L, Lb); li = np.zeros((H, W, 3), np.float32)
        for i, g in enumerate(gs):                                                          # still smouldering: low flames along them
            Lf, lf = K.blade_fire(f, g, .55, seed=7 + i, scale=.30)
            out = hizli.kat4(out, Lf); li += lf * .6
        out = hizli.kat4(out, F)
        Du = EA.dust(f, self.w['yer'], [(kk['knee'][0], fl[1] - 2) for kk in (d['knees'] or [])], kk['u'] * 2.2 if d['knees'] else 20., seed=4)
        if Du is not None: out = hizli.kat4(out, Du)
        sg = self.sig(f, D_K); return blur(out, sg), blur(li, sg + 4.) * fk

    def fig(self, cx, cy, s, f):
        br = .012 * math.sin(f * .19)
        return BF.figure(cx, cy, s, yaw=.12, pitch=-.38 + br, roll=.03, f=f, skin=0., tat=1., beard='goatee', expr='grief', look=(0., .04),
                         light=LK, body_pose=(.10, -.10 + br * .5, .02), seed=7, arms=dict(spread=.18, fwd=.25), legs='kneel', cut=-7.2,
                         tears=.6, grit=.7, lw=1.1)

    def _vcam(self, v):
        """the plate camera re-expressed for this frame's view (2-D zoom + pan on its output)"""
        c = self.pcam; z = v.z; ox, oy = v.pt((0., 0.))
        class VC:
            e = c.e
            def __call__(s_, P): return c(P) * z + [ox, oy]
            def depth(s_, P): return c.depth(P)
            def scale(s_, P): return c.scale(P) * z
        return VC()
