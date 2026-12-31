"""k18: the head of the colossal Ares.  The film's parametric head (kr.kratos.draw, body=None) with Ares's materials, then
painted over it: deep sockets under the ridge, pupil-less burning eyes, an ember glow in the throat, and hair, beard and moustache of
fire built from large designed licks (nested flat colours, one clear silhouette) rooted on the skull and the jaw in head coordinates,
so that they turn with the head while their tips stream in world space.

    d = head(cx, cy, s, yaw, pitch, roll, t, expr=..., eyes=1., burn=1., sweep=(.8, -.6))
    d['back'], d['face'], d['fire']: premultiplied RGBA layers (behind / head / beard, moustache and hairline);  d['light']: additive RGB
"""
import math
import numpy as np, cv2
from motor import W, H, hizli
from motor.paint import rgb, f32, smooth
from motor.ink import Cel, spl, resample
from motor.kit import outline, contours, mask_of
from motor.karakter import mir
from motor.fx_core import _lick_ribbon, noise, h1
from kr import kratos as KR

ARES = dict(tan='#8a4a30', lip_tan='#6a3024', brow_g='#1c0c0e', brow_n='#1c0c0e', goatee='#1c0c0e', white='#ffe9a8', iris='#fff0b0', iris_dk='#ffd070', pupil='#fff4c8',
            teeth='#f0d8a8', mouth='#2a0806', tongue='#a8381c', gum='#7a2a1c')
LIGHT = dict(key=(.16, -.84, .52), t0=.16, t1=.54, base='#ffffff', shade='#6f5a8a', deep='#2a1018', gain=(1.507, 1.649, 1.375), rim='#ffd890', rim2='#ff6a1e', cool='#3a1832', cool_amt=.35, rim_amt=1.0,
             line='#160709', spec='#ffe0b0')
FIRE = ('#c4320c', '#ff8a22', '#ffd27a', '#fff3c8'); FINK = '#6a1606'


class mat:
    """kr.kratos materials patched for one draw, restored after"""
    def __init__(self, d): self.d = d
    def __enter__(self): self.old = {k: KR.MAT[k] for k in self.d}; KR.MAT.update(self.d); return self
    def __exit__(self, *e): KR.MAT.update(self.old); return False


# ------------------------------------------------------------------------------------------------ fire licks
_V = np.linspace(0, 1, 65)
_BODY = np.sqrt(np.clip(.02 + _V / .22, 0, 1)) * (1 - _V) ** .85 * (1 + .42 * np.exp(-((_V - .30) / .20) ** 2))
_BODY2 = np.sqrt(np.clip(.02 + _V / .22, 0, 1)) * (1 - _V) ** 1.25 * (1 + .60 * np.exp(-((_V - .42) / .17) ** 2))
_ENV = np.clip(np.sin(np.pi * np.clip(_V * 1.02, 0, 1)), 0, 1) ** .7


def lick(root, a0, a1, L, w, t, seed, grow=1., kw=1., kl=1., fork=.55, curl=.10):
    """one big flame lock: from root, heading a0 bending to a1 (screen radians), length L, half width w; the wave runs up the lock"""
    n = 26; v = np.linspace(0, 1, n); Lc = L * kl * grow; ph = 2 * math.pi * h1(seed, 1); sp = 1.15 + .5 * h1(seed, 2)
    a = a0 + (a1 - a0) * v ** .9 + curl * 2.2 * v ** 1.1 * np.sin(2 * math.pi * (1.05 * v - sp * t) + ph) + .05 * np.sin(2 * math.pi * .7 * t + ph)
    d = Lc / (n - 1) * (1 + .06 * math.sin(2 * math.pi * sp * .8 * t + 2 * ph)); P = np.asarray(root, float) + np.c_[np.cumsum(np.cos(a)) * d, np.cumsum(np.sin(a)) * d]
    P = np.vstack([np.asarray(root, float)[None], P]); hl, hr = (_BODY, _BODY2) if h1(seed, 3) > .5 else (_BODY2, _BODY); pitch = max(20., .30 * L)
    return _lick_ribbon(P, hl, hr, w * kw, seed, (.75 * L * t) % (7 * pitch), pitch, fork, 1.55, t, _ENV, wave=.06, step=4.)


def fire(C, locks, t, k, grow=1., cols=FIRE, ink=True, sil_w=2.6, bare=1.6):
    """locks = [(root, a0, a1, L, w, seed)]: every colour is painted for all locks before the next one, so the mass reads as one flame"""
    P0 = []
    lay = ((0, 1.0, 1.0, 0.), (1, .74, .86, .10), (2, .47, .66, .20), (3, .25, .42, .26))
    for ci, kw, kl, off in lay:
        for r, a0, a1, L, w, sd in locks:
            if grow * L < 6: continue
            if ci == 3 and grow < .55: continue
            r = np.asarray(r, float) - np.array([math.cos(a0), math.sin(a0)]) * w * off
            P = lick(r, a0, a1, L, w * (.55 + .45 * min(1., grow)), t, sd, grow, kw, kl, fork=.62 if ci == 0 else .5)
            if len(P) < 3: continue
            C.fill(P, cols[ci]); P0.append(P) if ci == 0 else None
            if ink and ci == 1 and h1(sd, 9) > .35: m = len(P); C.line(P[m // 12: int(m * .42)], 1.2 * k, FINK, taper=(.3, .5), press=.4, seed=sd, alpha=.75)
    if ink and P0:                                                                 # one drawn silhouette round the whole flame
        A = np.vstack(P0); x0, y0 = np.floor(A.min(0)).astype(int) - 4; x1, y1 = np.ceil(A.max(0)).astype(int) + 4; q = 2; M = np.zeros(((y1 - y0) * q, (x1 - x0) * q), np.uint8)
        if M.size < 6e7:
            for P in P0: cv2.fillPoly(M, [np.round((P - [x0, y0]) * q * 16).astype(np.int32)], 255, cv2.LINE_8, 4)
            Rt = np.array([r for r, *_ in locks], float); Rw = np.array([w for *_, w, _ in locks]) * bare                  # the roots melt into the skin: no line there
            for c in contours(cv2.GaussianBlur(M, (0, 0), 1.6 * q * max(k, .5)) / 255., min_len=60):
                c = c / q + [x0, y0]; far = (np.hypot(c[:, None, 0] - Rt[None, :, 0], c[:, None, 1] - Rt[None, :, 1]) > Rw[None]).all(1); n = len(c)
                if far.all(): outline(C, c, sil_w * k, FINK, seed=3, press=.4, tremor=.1); continue
                i0 = int(np.argmin(far)); c = np.roll(c, -i0, 0); far = np.roll(far, -i0); e = np.flatnonzero(np.diff(np.r_[0, far.astype(int), 0]))
                for a, b in zip(e[::2], e[1::2]):
                    if b - a > 24: outline(C, c[a:b], sil_w * k, FINK, seed=3, closed=False, press=.4, tremor=.1)
    return P0


# ------------------------------------------------------------------------------------------------ the head
def head(cx, cy, s, yaw, pitch, roll, t, expr='rage', eyes=1., burn=1., back=0.0, wind=.0, seed=2, persp=.08, light=LIGHT):
    """back: screen direction (radians) the mane streams toward; wind bends all tips further that way"""
    with mat(ARES):
        d = KR.draw(cx, cy, s, yaw, pitch, roll, f=0, era='greek', skin=0., tat=0., beard='none', expr=expr, light=light, body=None, scar=False, seed=seed, grit=.22, persp=persp, rim_amt=.9, lw=1.0, age=.75)
    fx = d['fx']; k = s / 95.; p = KR.ex(expr); face = d['layers'][d['names'].index('head')]; ink = LIGHT['line']; Hd = fx.H
    # ---- sockets, burning eyes, throat
    C = Cel(); lgt = np.zeros((H, W, 3), f32); eye_pts = []
    on = float(np.clip(eyes, 0, 1)); bi, bo = p['bin'], p['bout']
    for sg in (-1, 1):
        sock = fx.S(mir([(.060, .095 + bi * .6), (.17, .165 + bi * .7), (.36, .195 + (bi + bo) * .4), (.535, .155 + bo), (.585, .05), (.52, -.075), (.36, -.125), (.19, -.105), (.095, -.045)], sg), .012, True)
        C.fill(sock, KR.mixc('#743c28', '#2a0f12', on)); C.fill(fx.S(mir([(.075, .085 + bi * .6), (.20, .140 + bi * .7), (.38, .165 + (bi + bo) * .4), (.52, .115 + bo), (.50, .01), (.36, -.055), (.20, -.05), (.10, -.01)], sg), .014, True), KR.mixc('#3c1a1a', '#160608', on))
        h_ = .050 * (.35 + .75 * p['lid']) * (.45 + .55 * on); q = [(.125, -.022 + bi * .2), (.26, .020 + h_ * .45 + bi * .35), (.40, .058 + h_ * .40 + bo * .4), (.525, .070 + bo * .5), (.43, -.012 - h_ * .10), (.27, -.040 - h_ * .25)]
        E = fx.S(mir(q, sg), .016, True, (0, 3)); cen = E.mean(0); eye_pts.append(cen)
        C.fill(E, KR.mixc('#3a2018', '#ffb04a', on)); C.fill(cen + (E - cen) * .80, KR.mixc('#8a6450', '#fffbe0', on)); C.line(np.vstack([E, E[:1]]), 1.5 * k, KR.mixc(ink, '#ff7a1e', on), taper=(.1, .1), seed=seed + sg, alpha=.9)
        C.line(fx.S(mir([(.13, -.115), (.28, -.170), (.46, -.125)], sg), .0), 1.7 * k, ink, taper=(.4, .5), seed=seed + 5 + sg)
        # the ridge: one heavy wedge that hangs over the socket, lit from below along its lower edge
        rg = fx.S(mir([(.022, .070 + bi * .8), (.040, .190 + bi), (.18, .262 + bi * .7), (.40, .300 + (bi + bo) * .4), (.655, .285 + bo), (.560, .165 + bo * .8), (.38, .150 + (bi + bo) * .4), (.17, .098 + bi * .75)], sg), .035, True, (0, 4)); C.fill(rg, KR.mixc('#7a4029', '#4a2019', on))
        C.line(fx.S(mir([(.040, .082 + bi * .8), (.18, .108 + bi * .75), (.38, .160 + (bi + bo) * .4), (.55, .172 + bo * .8)], sg), .04), 2.6 * k, KR.mixc('#5a2a1e', '#d07a42', on), taper=(.2, .3), seed=seed + 8 + sg); outline(C, rg, (1.2 + 1.1 * on) * k, KR.mixc('#3c1a1a', ink, on), seed=seed + 11 + sg)
    if p['mo'] > .3:                                                               # embers in the throat
        th = fx.P(np.array([(0., -.80)]), .0)[0]; r = .16 * s; a = np.linspace(0, 2 * math.pi, 20)[:-1]; O = d['layers'][0]
        C.fill(np.c_[th[0] + r * np.cos(a), th[1] + r * .55 * np.sin(a)], '#ff7a1e', .55 * burn if burn < 1 else .55); C.fill(np.c_[th[0] + r * .55 * np.cos(a), th[1] + r * .32 * np.sin(a)], '#ffd27a', .6 * min(1., burn))
    ov = C.layer() * face[..., 3:4]; face = hizli.kat4(face, ov)
    # ---- roots on the skull (front coordinates of the head; z behind the hairline)
    B = Cel(); F = Cel(); P3 = lambda q: Hd.P3(np.asarray(q, float)); J = fx.J
    up = -math.pi / 2 + roll * .5
    def ang(u): return up * (1 - u) + back * u
    lk = []; char = float(np.clip(1.05 - burn, 0, 1)); CH = ('#0e080c', '#241419', '#3c1c1c', '#5a2418')
    if burn > .02 or char > .02:
        #        x     y     z    toward-back  bend   L    w
        rows = [(-.60, .52, .10, -.30, .42, .95, .20), (-.52, .80, .00, -.12, .50, 1.35, .25), (-.30, .96, -.10, .06, .62, 1.75, .29), (-.02, 1.00, -.20, .24, .74, 2.10, .32), (.26, .97, -.30, .40, .84, 2.25, .32),
                (.50, .84, -.36, .56, .94, 2.15, .30), (.66, .58, -.42, .74, 1.04, 1.85, .27), (.74, .28, -.44, .92, 1.10, 1.35, .23), (.72, .02, -.40, 1.12, 1.18, .95, .18)]
        for j, (x, y, z, u0, u1, L, w) in enumerate(rows): lk.append((P3((x * .96, y * .96, z)), ang(u0), ang(u1 + wind), L * s, w * s, 40 + 7 * j))
        if char > .1: fire(B, lk, .3, k, .62 * char, cols=CH[:3] + (CH[2],), sil_w=1.6)                 # burnt locks stay when the fire leaves
        if burn > .02: fire(B, lk, t, k, burn)
        #  the hairline: shorter licks combed back over the crown, in front of the skull
        lf = []; z_ = lambda x, y: float(Hd.z(np.array(x), np.array(y)))
        for j, (x, y, u0, u1, L, w) in enumerate(((-.66, .34, -.42, .10, .60, .115), (-.57, .56, -.34, .22, .92, .155), (-.38, .66, -.18, .36, 1.12, .175), (-.14, .69, .00, .46, 1.24, .185), (.12, .69, .14, .56, 1.24, .185), (.36, .66, .30, .70, 1.12, .175), (.56, .55, .46, .84, .95, .155), (.67, .32, .62, .98, .70, .12))):
            lf.append((P3((x, y, z_(x, y) - .01)), ang(u0), ang(u1 + wind), L * s, w * s, 140 + 5 * j))
        if char > .1: fire(F, lf, .3, k, .78 * char, cols=CH[:3] + (CH[2],), sil_w=1.4)
        if burn > .02: fire(F, lf, t + .13, k, burn, sil_w=2.0)
        # ---- beard along the jaw: licks flow down and gather into one point; sideburns join it to the hair
        lb = []; dn = math.pi / 2 + roll * .5; jx = J(P3((0., -.98, .62))); tip = jx + np.array([math.cos(dn), math.sin(dn)]) * 1.02 * s * (.55 + .45 * min(1.2, max(burn, .3))) + np.array([.10 * s * math.sin(2.0 * t + 1), 0])
        Yb = ((.70, .02, .20, .46, .10), (.695, -.22, .24, .60, .135), (.665, -.46, .34, .74, .165), (.55, -.69, .47, .90, .19), (.37, -.84, .60, 1.05, .20), (.15, -.885, .70, 1.15, .20))
        for sg in (-1, 1):
            for j, (x, y, z, L, w) in enumerate(Yb):
                r = P3((sg * x, y, z)); r = J(r) if y < -.45 else r; to = tip - r; a1 = math.atan2(to[1], to[0]); a0 = dn + sg * (-.42 + .06 * j) if j < 5 else dn; Lq = min(L * s, .97 * np.hypot(*to))
                lb.append((r, a0, a1, Lq, w * s, 240 + 11 * j + (sg > 0) * 70))
        lb.append((J(P3((0., -.90, .70))), dn, math.atan2(*(tip - jx)[::-1]), 1.16 * s, .24 * s, 399)); 
        if char > .1: fire(F, lb, .3, k, .74 * char, cols=CH[:3] + (CH[2],), sil_w=1.4)
        if burn > .02: fire(F, lb, t + .31, k, min(1.15, burn), sil_w=2.0)
        # ---- moustache: two licks from under the nose, over the corners of the mouth, into the beard
        lm = []; mw = p['mw']
        for sg in (-1, 1):
            r = fx.P(np.array([(sg * .035, -.500)]), .05)[0]; e = J(fx.P(np.array([(sg * (mw + .13), -.72)]), .04))[0]; m = fx.P(np.array([(sg * mw * .75, -.505)]), .05)[0]; a0 = math.atan2(*(m - r)[::-1]); a1 = math.atan2(*(e - m)[::-1])
            lm.append((r, a0, a0 + ((a1 - a0 + math.pi) % (2 * math.pi) - math.pi) * 1.35, .56 * s, .070 * s, 500 + sg))
        if char > .1: fire(F, lm, .3, k, .9 * char, cols=CH[:3] + (CH[2],), sil_w=1.4)
        if burn > .02: fire(F, lm, t + .5, k, min(1.1, burn), sil_w=1.8)
    # eye light: additive
    if on > .01:
        x0, y0 = int(cx - 1.4 * s), int(cy - 1.4 * s); x1, y1 = int(cx + 1.4 * s), int(cy + 1.4 * s); x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
        if x1 > x0 and y1 > y0:
            yy, xx = np.mgrid[y0:y1, x0:x1].astype(f32)
            for e in eye_pts:
                r2 = (xx - e[0]) ** 2 + ((yy - e[1]) * 1.35) ** 2; lgt[y0:y1, x0:x1] += (np.exp(-r2 / (2 * (.085 * s) ** 2)) * .55 + np.exp(-r2 / (2 * (.24 * s) ** 2)) * .22)[..., None] * rgb('#ffb04a') * on
    return dict(back=B.layer(), face=face, fire=F.layer(), light=lgt, eyes=eye_pts, sil=d['head'], fx=fx, pts=d['pts'])
