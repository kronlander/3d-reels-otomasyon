"""k8 baby: a three-month-old in the TV-anime cel look.  Head = smooth union of spheres (cranium, two chubby cheeks, muzzle), shaded per
pixel with hard cel tones from the lamp, then inked features authored in head-local coordinates and projected through the same
rotation.  Units: cranium radius = 1, x right, y up, z toward the viewer.  s = px per unit on screen."""
import numpy as np, math, cv2
from motor import W, H, hizli
from motor.ink import Cel, spl, resample
from motor.kit import outline, contours
from motor.paint import rgb, f32, smooth
from motor.fx_core import noise_img, h1
from motor.karakter import rim, rimlit

SKIN = dict(skin='#bf7c52', shade='#81422e', deep='#552620', lite='#e6a670', line='#1d0e0f', rim='#fff0c2', rim2='#ffb04a',
            blush='#e86a58', lip='#b4554a', lip_hi='#e7957c', hair='#2a1711', hair2='#4a2a1a', hair_hi='#7a4a2c', white='#fbebd3',
            white_sh='#b88a72', iris='#3b2116', iris2='#8a5530', pupil='#120908', crease='#6c3426', brow='#2e1a12', cool='#5a3448')


def rotm(yaw, pitch, roll):
    """turn about y (yaw), then x (pitch), then the screen axis z (roll, clockwise on screen) -> one 3x3"""
    cy, sy, cp, sp, cr, sr = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll)
    turn_y = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    turn_x = np.array([[1, 0, 0], [0, cp, sp], [0, -sp, cp]])
    turn_z = np.array([[cr, sr, 0], [-sr, cr, 0], [0, 0, 1]])
    return turn_z @ (turn_x @ turn_y)


def mirx(P, sg):
    P = np.array(P, float); P[:, 0] *= sg; return P


def lerp(a, b, t): return np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t


class Head:
    SPH = np.array([(0, .12, 0, 1.0), (-.50, -.43, .33, .54), (.50, -.43, .33, .54), (0, -.60, .45, .33), (0, -.52, .08, .48)], float)
    K = .06; KS = .075

    def __init__(self, hx, hy, s, yaw=0., pitch=0., roll=0.):
        self.hx, self.hy, self.s = hx, hy, s; self.R = rotm(yaw, pitch, roll); self.k = s / 300.
        c = self.SPH[:, :3] @ self.R.T; self.rs = np.c_[c, self.SPH[:, 3]]

    def _field(self, X, Y, c):
        """smooth union of spheres seen along z: -> z, normal, signed distance (units)"""
        dx = X[..., None] - c[:, 0]; dy = Y[..., None] - c[:, 1]; d2 = dx * dx + dy * dy; r = c[:, 3]; ins = r * r - d2
        sd = np.sqrt(d2) - r; q = np.sqrt(np.maximum(ins, 0)); ze = c[:, 2] + q - 3 * np.maximum(sd, 0)
        m = ze.max(-1, keepdims=True); w = np.exp((ze - m) / self.K); ws = w.sum(-1, keepdims=True); z = (m + self.K * np.log(ws))[..., 0] - self.K * .35; w = w / ws
        n = np.stack([(w * dx / r).sum(-1), (w * dy / r).sum(-1), (w * q / r).sum(-1)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-6
        mn = sd.min(-1, keepdims=True); sdu = (mn - self.KS * np.log(np.exp(-(sd - mn) / self.KS).sum(-1, keepdims=True)))[..., 0]
        return z, n, sdu

    def zloc(self, x, y):
        x = np.asarray(x, float); y = np.asarray(y, float); return self._field(x, y, self.SPH)[0]

    def P3(self, Q):
        q = np.asarray(Q, float) @ self.R.T
        return np.stack([self.hx + q[..., 0] * self.s, self.hy - q[..., 1] * self.s], -1)

    def P(self, xy, dz=0.):
        xy = np.atleast_2d(np.asarray(xy, float)); return self.P3(np.c_[xy, self.zloc(xy[:, 0], xy[:, 1]) + dz])

    def S(self, xy, dz=0., closed=False, n=8, corners=()):
        return spl(self.P(xy, dz), closed, corners, n)

    def roi(self, pad=.5):
        c = self.rs; s = self.s
        x0 = self.hx + (c[:, 0] - c[:, 3]).min() * s - pad * s; x1 = self.hx + (c[:, 0] + c[:, 3]).max() * s + pad * s
        y0 = self.hy - (c[:, 1] + c[:, 3]).max() * s - pad * s; y1 = self.hy - (c[:, 1] - c[:, 3]).min() * s + pad * s
        x0, y0 = max(0, int(x0)), max(0, int(y0)); x1, y1 = min(W, int(x1) + 1), min(H, int(y1) + 1)
        return x0, y0, x1, y1

    def shade(self, L, pal, seed=0, nz=.025, t_sh=.26, t_li=.91):
        """per-pixel cel tones of the head.  -> (x0, y0, rgb, alpha, normal) over the head's ROI"""
        x0, y0, x1, y1 = self.roi(.06); s = self.s
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(f32); X = (xx - self.hx) / s; Y = -(yy - self.hy) / s
        z, n, sd = self._field(X, Y, self.rs)
        A = np.clip(.5 - sd * s, 0, 1).astype(f32)
        Lv = np.asarray(L, f32); Lv = Lv / np.linalg.norm(Lv)
        ndl = n @ Lv; hh, ww = ndl.shape
        q = noise_img(hh, ww, s * .30, 0., seed, 2, 4, 1., float(x0 - self.hx), float(y0 - self.hy))[:hh, :ww]
        ndl = ndl + q * nz * np.clip((Y + .62) / .2, 0, 1); bnc = .62 * np.clip((-.50 - Y) / .22, 0, 1)      # warm bounce from the wool under the chin
        gy, gx = np.gradient(ndl); fw = np.abs(gx) + np.abs(gy) + 1e-4
        a_sk = np.clip((ndl + bnc - t_sh) / fw + .5, 0, 1)[..., None]; a_li = np.clip((ndl - t_li) / fw + .5, 0, 1)[..., None]
        col = rgb(pal['shade']) * (1 - a_sk) + rgb(pal['skin']) * a_sk; col = col * (1 - a_li) + rgb(pal['lite']) * a_li
        self.sk = a_sk[..., 0]; self.sdpx = sd * s
        return x0, y0, col.astype(f32), A, n


# ---------------------------------------------------------------------------------------------------- the face
def eye(C, hd, sg, p, pal, k, seed=0):
    """sg -1 screen left, +1 screen right.  p: op (openness 0..1), sc (scowl 0..1), sq (squint), gx, gy (gaze, units)"""
    op, sc, sq = p['op'], p['sc'], p['sq']
    x0, y0, w, h = .345, -.10, .190, .138
    def E(L): return [(sg * (x0 + u * w), y0 + v * h) for u, v in L]
    us = np.array([-1.0, -.62, -.05, .55, 1.0])
    up_o = np.array([.02, .62, .92, .80, .16]) - sc * .70 * ((1 - us) / 2) ** 1.25 - sc * .10
    shut = np.array([.02, -.36, -.48, -.34, .16])
    upv = shut + (up_o - shut) * op
    lov = np.array([.02, -.62, -.82, -.58, .16]) + sq * np.array([0, .30, .40, .30, 0])
    U = hd.S(E(zip(us, upv)), .01, n=8); Lo = hd.S(E(zip(us, lov)), .01, n=8)
    if op > .10:
        Ep = np.vstack([U, Lo[::-1]]); C.fill(Ep, pal['white']); C.clip(Ep)
        c = hd.P([(sg * x0 + p['gx'], y0 - .035 + p['gy'])], .02)[0]; R = .132 * hd.s; a = np.linspace(0, 2 * math.pi, 40)[:-1]
        C.fill(np.c_[c[0] + R * np.cos(a), c[1] + R * 1.04 * np.sin(a)], pal['iris'])
        C.fill(np.c_[c[0] + R * .80 * np.cos(a), c[1] + R * .22 + R * .62 * np.sin(a)], pal['iris2'], .85)
        C.fill(np.c_[c[0] + R * .70 * np.cos(a), c[1] + R * .05 + R * .78 * np.sin(a)], pal['iris'])
        C.fill(np.c_[c[0] + R * .48 * np.cos(a), c[1] + R * .50 * np.sin(a)], pal['pupil'])
        C.fill(np.vstack([U - [0, 30 * k], (U + [0, .40 * h * hd.s])[::-1]]), pal['white_sh'], .62)
        C.fill(np.c_[c[0] + R * .34 + R * .36 * np.cos(a), c[1] - R * .30 + R * .32 * np.sin(a)], '#fffaf0')
        C.fill(np.c_[c[0] - R * .38 + R * .12 * np.cos(a), c[1] + R * .42 + R * .11 * np.sin(a)], '#fffaf0', .9)
        C.unclip()
        C.line(Lo[int(len(Lo) * .15):], 2.4 * k, pal['crease'], taper=(.4, .3), press=.3, seed=seed + 4 + sg, alpha=.9)
    C.line(U, (7.6 if op > .1 else 6.0) * k, pal['line'], taper=(.18, .10), press=.22, seed=seed + sg)
    if op > .35:
        cr = hd.S(E([(-.45, up_o[1] + .42 + .2 * (1 - sc)), (.15, up_o[2] + .34), (.85, up_o[3] + .18)]), .02, n=8)
        C.line(cr, 2.2 * k, pal['crease'], taper=(.5, .5), seed=seed + 9 + sg, alpha=.75 * min(1, (op - .35) / .3))


def brow(C, hd, sg, sc, pal, k, seed=0):
    P = hd.S(mirx([(.112, .155 - .12 * sc), (.24, .212 - .045 * sc), (.385, .222 + .005 * sc)], sg), .03, n=10)
    C.line(P, .062 * hd.s, pal['brow'], taper=(.0, .85), press=.18, seed=seed + sg, tremor=.15, tmin=.25)
    for i in range(3):
        u = .45 + .18 * i; q = P[int(u * (len(P) - 1))]; d = P[-1] - P[0]; d = d / np.hypot(*d)
        C.line(np.array([q - d * 4 * k + [0, 3 * k], q + d * 12 * k - [0, 4 * k]]), 1.6 * k, pal['hair2'], taper=(.2, .7), seed=seed + 20 + i + sg)


def furrow(C, hd, sc, pal, k, seed=0):
    a = float(smooth(.40, .90, sc))
    if a <= .01: return
    for sg in (-1, 1):
        C.line(hd.S(mirx([(.050, .045), (.062, .13), (.052, .215)], sg), .03), 2.4 * k, pal['crease'], taper=(.45, .45), seed=seed + sg, alpha=a)
        C.line(hd.S(mirx([(.09, .265), (.17, .292), (.24, .286)], sg), .03), 2.0 * k, pal['crease'], taper=(.5, .5), seed=seed + 4 + sg, alpha=a * .7)


def nose(C, hd, pal, k, seed=0):
    C.fill(hd.S([(-.030, -.29), (-.072, -.365), (-.070, -.415), (-.030, -.432), (-.048, -.385)], .06, True), pal['shade'], .9)
    C.line(hd.S([(-.068, -.398), (-.036, -.428), (0, -.436), (.036, -.428), (.064, -.402)], .07), 2.6 * k, pal['line'], taper=(.4, .4), seed=seed, alpha=.85)
    a = np.linspace(0, 2 * math.pi, 14)[:-1]
    for sg in (-1, 1):
        c = hd.P([(sg * .036, -.420)], .07)[0]; C.fill(np.c_[c[0] + 3.4 * k * np.cos(a), c[1] + 2.3 * k * np.sin(a)], pal['deep'])
    c = hd.P([(.025, -.365)], .075)[0]; C.fill(np.c_[c[0] + 5 * k * np.cos(a), c[1] + 3.5 * k * np.sin(a)], pal['lite'], .9)


def mouth(C, hd, po, pal, k, seed=0):
    """po = pout 0..1: the corners pull down, the lower lip pushes out"""
    cy = -.625; w = .125 + .01 * po
    up = hd.S([(-w, cy - .040 - .045 * po), (-w * .55, cy + .006 - .006 * po), (0, cy + .022), (w * .55, cy + .006 - .006 * po), (w, cy - .040 - .045 * po)], .02)
    lo = hd.S([(-.058, cy - .018), (-.030, cy - .050 - .016 * po), (0, cy - .060 - .022 * po), (.032, cy - .050 - .016 * po), (.060, cy - .018)], .025)
    mid = hd.S([(-.058, cy - .018), (0, cy - .004), (.060, cy - .018)], .025)
    L = np.vstack([mid, lo[::-1]]); C.fill(L, pal['lip'], .75); C.clip(L)
    C.fill(hd.S([(.0, cy - .028), (.026, cy - .024), (.044, cy - .032), (.026, cy - .046), (.004, cy - .044)], .035, True), pal['lip_hi'], .8)
    C.unclip()
    C.line(lo, 1.8 * k, pal['crease'], taper=(.5, .5), seed=seed + 2, alpha=.75)
    C.line(up, 3.6 * k, pal['line'], taper=(.30, .30), press=.25, seed=seed + 1)
    for sg in (-1, 1):
        C.line(hd.S(mirx([(w - .012, cy - .030 - .045 * po), (w + .010, cy - .052 - .05 * po), (w + .004, cy - .078 - .05 * po)], sg), .02), 2.2 * k, pal['crease'], taper=(.3, .6), seed=seed + 5 + sg, alpha=.8)
    a = float(smooth(.3, .9, po))
    C.line(hd.S([(-.055, cy - .150), (0, cy - .170 - .012 * po), (.055, cy - .150)], .02), 2.0 * k, pal['crease'], taper=(.5, .5), seed=seed + 3, alpha=.25 + .5 * a)


def fuzz(C, hd, pal, k, f2=0, seed=0, part='in'):
    """a little hair: a soft dark cap, stubble ticks, a dozen wisps standing off the crown, one curl"""
    r = np.random.default_rng(seed + 5); cz = lambda x, y: math.sqrt(max(0., 1 - x * x - (y - .10) ** 2))
    def sp(th, ph):
        return np.array([math.sin(th) * math.cos(ph), .12 + math.sin(ph), math.cos(th) * math.cos(ph)])
    if part == 'out': return wisps(C, hd, pal, k, f2, seed, sp, r)
    cap = []
    for u in np.linspace(-1.25, 1.25, 26):
        ph = math.radians(52 + 6 * math.sin(u * 9 + 1) + 4 * math.cos(u * 17))
        cap.append(sp(u, ph))
    for u in np.linspace(1.25, -1.25, 12): cap.append(sp(u, math.radians(89)) * [1, 1, 1])
    # stubble ticks
    for i in range(110):
        th = r.uniform(-1.15, 1.15); ph = math.radians(r.uniform(58, 88)); p0 = sp(th, ph); nrm = p0 - [0, .12, 0]; up = np.array([0, 1., 0])
        p1 = p0 + nrm * .012 + (up * .6 + nrm * .4) * r.uniform(.03, .06)
        q = hd.P3(np.array([p0, p1]))
        C.line(q, 1.5 * k, pal['hair'], taper=(.1, .8), seed=seed + 100 + i, alpha=.55, tremor=.0)


def wisps(C, hd, pal, k, f2, seed, sp, r):
    for i in range(13):
        th = -1.0 + 2.0 * (i + .5) / 13 + r.normal(0, .06); ph = math.radians(r.uniform(66, 86)); p0 = sp(th, ph); nrm = (p0 - [0, .12, 0]); nrm /= np.linalg.norm(nrm)
        ln = r.uniform(.12, .24); side = np.array([math.cos(th), 0, -math.sin(th)]) * r.choice((-1, 1)) * r.uniform(.2, .6)
        sway = .015 * math.sin(f2 * .35 + i * 1.3)
        pts = [p0, p0 + nrm * ln * .45 + side * ln * .15, p0 + nrm * ln * .85 + side * ln * .55 + [sway, 0, 0], p0 + nrm * ln + side * ln * .95 + [sway * 1.6, -ln * .15, 0]]
        C.line(spl(hd.P3(np.array(pts)), n=6), r.uniform(2.0, 3.0) * k, pal['hair'], taper=(.1, .9), press=.3, seed=seed + 200 + i, tremor=.1)
    # the curl on top
    p0 = sp(.10, math.radians(80)); nrm = (p0 - [0, .12, 0]); nrm /= np.linalg.norm(nrm)
    c = [p0, p0 + nrm * .10 + [.02, 0, .02], p0 + nrm * .20 + [.10, .02, .03], p0 + nrm * .16 + [.18, -.04, .03], p0 + nrm * .09 + [.14, -.08, .03], p0 + nrm * .10 + [.08, -.03, .03]]
    C.line(spl(hd.P3(np.array(c)), n=8), 3.6 * k, pal['hair'], taper=(.05, .8), press=.25, seed=seed + 300, tremor=.1)


def ear(C, hd, sg, pal, k, lit, seed=0):
    o = mirx([(.84, .06), (.97, .10), (1.075, .02), (1.10, -.12), (1.05, -.25), (.95, -.31), (.84, -.27)], sg)
    inn = mirx([(.93, -.01), (1.02, -.04), (1.035, -.14), (.98, -.21)], sg)
    q = lambda L: hd.P3(np.c_[L, np.full(len(L), -.05)])
    O = spl(q(o), True, n=6); C.fill(O, pal['skin'] if lit else pal['shade'])
    if lit: C.fill(spl(q(mirx([(1.0, .06), (1.075, .0), (1.09, -.12), (1.04, -.22), (1.05, -.10)], sg)), True, n=6), pal['lite'])
    C.line(spl(q(inn), n=6), 2.4 * k, pal['crease'], taper=(.3, .4), seed=seed + 1)
    outline(C, O, 4.2 * k, pal['line'], seed + 2)


def hatch_terminator(C, hd, x0, y0, pal, k, seed=0):
    """pen hatching across the cel shadow edge (only inside the face, away from the silhouette)"""
    hh, ww = hd.sk.shape; yy, xx = np.mgrid[0:hh, 0:ww]; X = (xx + x0 - hd.hx) / hd.s; Y = -(yy + y0 - hd.hy) / hd.s
    m = ((hd.sk > .5) & (hd.sdpx < -1)).astype(np.uint8); zone = (Y > -.42) & (X < .15)
    cs, _ = cv2.findContours(m, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    r = np.random.default_rng(seed)
    for c in cs:
        c = c[:, 0]; ok = (hd.sdpx[c[:, 1], c[:, 0]] < -9 * k - 4) & zone[c[:, 1], c[:, 0]]
        i = 0; n = len(c)
        while i < n:
            if not ok[i]: i += 1; continue
            j = i
            while j < n and ok[j]: j += 1
            if j - i > 40 * k + 20:
                P = c[i:j].astype(float) + [x0, y0]; P = P[::3]
                if len(P) > 6:
                    from motor.karakter import edge_hatch
                    edge_hatch(C, P, max(3, int((j - i) / (14 * k + 7))), 30 * k + 6, 2.55, 1.8 * k + .6, '#4a2014', int(r.integers(1 << 20)), .45)
            i = j + 1


def head_layers(hd, ex, pal=SKIN, L=(.64, .06, .77), f2=0, seed=10, rim_amt=1.):
    """-> dict(back=ears layer, face=lit head layer, mask)   ex: op, sc, sq, gx, gy, po, blush"""
    k = hd.k
    # ears (behind)
    Bk = Cel(); [ear(Bk, hd, sg, pal, k, sg > 0, seed + 40 + sg) for sg in (-1, 1)]
    back = Bk.layer()
    # shaded head
    x0, y0, col, A, n = hd.shade(L, pal, seed)
    face = np.zeros((H, W, 4), f32); hh, ww = A.shape
    face[y0:y0 + hh, x0:x0 + ww, :3] = col * A[..., None]; face[y0:y0 + hh, x0:x0 + ww, 3] = A
    cs = contours(A, min_len=40); Ct = max(cs, key=len) + [x0, y0]
    X0, Y0, X1, Y1 = hd.roi(.55); C = Cel(X1 - X0, Y1 - Y0, X0, Y0)
    C.clip(Ct)
    # blush: hard ellipse + three pen ticks (anime cheeks)
    a = np.linspace(0, 2 * math.pi, 30)[:-1]
    for sg in (-1, 1):
        cx, cy = sg * .54, -.40; E_ = [(cx + .17 * math.cos(t), cy + .085 * math.sin(t)) for t in a]
        C.fill(hd.S(E_, .01, True, n=3), pal['blush'], .30 if sg > 0 else .22)
        for i in range(3):
            u = cx - .08 + .075 * i
            C.line(hd.S([(u + .018, cy + .045), (u - .022, cy - .045)], .015), 2.0 * k, pal['blush'], taper=(.3, .3), seed=seed + 60 + i + 3 * sg, alpha=.85)
    fuzz(C, hd, pal, k, f2, seed + 400)
    hatch_terminator(C, hd, x0, y0, pal, k, seed + 500)
    C.unclip()
    fuzz(C, hd, pal, k, f2, seed + 400, 'out')
    furrow(C, hd, ex['sc'], pal, k, seed + 70)
    for sg in (-1, 1): eye(C, hd, sg, ex, pal, k, seed + 80)
    for sg in (-1, 1): brow(C, hd, sg, ex['sc'], pal, k, seed + 90)
    nose(C, hd, pal, k, seed + 100); mouth(C, hd, ex['po'], pal, k, seed + 110)
    outline(C, Ct, 5.6 * k, pal['line'], seed + 120, tremor=.25)
    lay = C.layer(); face = hizli.kat4(face, lay)
    # light on the layers: warm-dark bounce on the shadow side, lamp rim on the key side
    face = rim(face, 7 * k, 1.5 * k, pal['cool'], .45, 3. * k)
    face = rimlit(face, -1., .18, pal, k, rim_amt, wide=22, hot=7)
    back = rimlit(back, -1., .18, pal, k, rim_amt * .8, wide=16, hot=6)
    return dict(back=back, face=face, contour=Ct)


# ---------------------------------------------------------------------------------------------------- fists
def fist(C, p, rf, ang, sq, pal, k, seed=0, flip=1, arm=(-.55, -1.9)):
    """a chubby baby fist seen from the curled-finger side.  p centre px, rf radius px, ang tilt (rad), sq squeeze 0..1."""
    ca, sa = math.cos(ang), math.sin(ang); s_ = rf * (1 - .05 * sq)
    T = lambda L: np.array([(p[0] + (x * flip * ca - (-y) * sa) * s_, p[1] + (x * flip * sa + (-y) * ca) * s_) for x, y in L])
    # forearm into the blanket
    ax, ay = arm
    Af = T([(-.78, -.40), (ax - .86, ay), (ax + .90, ay - .05), (.80, -.55)]); Af = spl(Af, True, (1, 2), n=6)
    C.fill(Af, pal['skin']); C.clip(Af); C.fill(T([(-1.4, -.4), (-.05, -.55), (ax + .05, ay - .2), (ax - 1., ay - .2)]), pal['shade']); C.unclip()
    C.line(spl(T([(-.78, -.40), (ax - .86, ay)]), n=4), 3.8 * k, pal['line'], taper=(.1, .5), seed=seed + 1)
    C.line(spl(T([(.80, -.55), (ax + .90, ay - .05)]), n=4), 3.8 * k, pal['line'], taper=(.1, .5), seed=seed + 2)
    C.line(spl(T([(-.80, -1.05), (-.05, -1.18), (.82, -1.08)]), n=6), 2.6 * k, pal['crease'], taper=(.3, .3), seed=seed + 3)
    O = spl(T([(-1.0, .05), (-.97, .62), (-.62, .96), (-.05, 1.06), (.52, 1.0), (.86, .80), (1.02, .40), (1.03, -.05), (.92, -.48), (.60, -.86), (.05, -.98), (-.52, -.86), (-.88, -.50)]), True, n=6)
    C.fill(O, pal['skin']); C.clip(O)
    C.fill(T([(-1.5, 1.5), (-.30, 1.2), (-.20, .55), (-.40, .05), (-.25, -.45), (.05, -1.3), (-1.5, -1.5)]), pal['shade'])
    C.fill(spl(T([(.48, .92), (.84, .55), (.92, .05), (.70, -.55), (.80, -.05), (.72, .50)]), True, n=5), pal['lite'], .95)
    C.unclip()
    # curled fingers: creases between the rolls, knuckle tips on the right
    for i, y in enumerate((.42, .0, -.40)):
        d = .05 + .04 * sq
        C.line(spl(T([(-.62, y + .08), (-.10, y - d), (.45, y - d * .6), (.80, y + .04)]), n=6), (2.6 + 1.0 * sq) * k, pal['crease'], taper=(.35, .2), seed=seed + 10 + i)
    # thumb over the top finger
    Th = spl(T([(-.98, .22), (-.62, .58), (-.10, .70), (.22, .62), (.18, .46), (-.25, .40), (-.80, .05)]), True, n=6)
    C.fill(Th, pal['skin']); C.clip(Th); C.fill(T([(-1.2, .0), (-.4, .55), (-.4, .2)]), pal['shade'], .8); C.unclip()
    outline(C, Th, 2.8 * k, pal['line'], seed + 20)
    C.fill(spl(T([(.05, .64), (.19, .60), (.16, .50), (.04, .53)]), True, n=4), pal['lite'], .9)
    outline(C, O, 4.4 * k, pal['line'], seed + 30, tremor=.2)
    return O
