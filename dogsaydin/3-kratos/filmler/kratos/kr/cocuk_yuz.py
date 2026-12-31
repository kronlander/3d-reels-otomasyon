"""Child heads for k10-k12: Deimos (about 5, big dark eyes, shaved head, red birthmarks on the path of Kratos's tattoo)
and young Kratos (about 8, seen from behind / three-quarter in k10).  Same construction as the k8 baby (kr.bebek_ciz.Head: a smooth
union of spheres shaded per pixel with hard cel tones), with a child's proportions; the stubble cap and the birthmarks are
computed per pixel ON THE SKIN (from the head-local surface point), so they stay put while the head turns.

Units: cranium radius = 1, x = the character's LEFT (screen right at yaw 0), y up, z toward the viewer.  s = px per unit.

    hd = KidHead(hx, hy, s, yaw, pitch, roll)                     (DEIMOS spheres; KRATOS8 for the older boy)
    D  = deimos(hd, ex, pal=PAL_D, L=(.5, .3, .8), f=0, marks=1.)  -> dict(back, face, contour, eyeL, eyeR, mark)
    ex = dict(op=1., sad=0., gx=0., gy=0., mo=0., smile=0., blink=0.)
"""
import numpy as np, math, cv2
from motor import W, H, hizli
from motor.ink import Cel, spl
from motor.kit import outline, contours
from motor.paint import rgb, f32, smooth
from motor.fx_core import noise_img
from motor.karakter import rim, rimlit
from kr import bebek_ciz as BB

PAL_D = dict(skin='#c98a5e', shade='#84462f', deep='#552620', lite='#eeb684', line='#1d0e0f', rim='#fff0c2', rim2='#ffb04a',
             blush='#e2705c', lip='#a9564a', lip_hi='#e4957c', hair='#2a1711', hair2='#4a2a1a', white='#f6ead8', white_sh='#b48a76',
             iris='#2a160e', iris2='#7a4a2a', pupil='#0e0706', crease='#6c3426', brow='#2a1610', cool='#5a3448',
             stub=(.90, .88, .95), mark='#8e1226', mark_sh='#5a0a1c', mark_edge='#6e0b10')

DEIMOS = [(0, .20, 0, .97), (-.37, -.40, .38, .40), (.37, -.40, .38, .40), (0, -.56, .26, .44), (-.27, -.70, .22, .30), (.27, -.70, .22, .30), (0, -.86, .34, .25)]
KRATOS8 = [(0, .15, 0, 1.0), (-.44, -.42, .28, .50), (.44, -.42, .28, .50), (0, -.72, .26, .32), (0, -.52, .02, .54),
           (-.30, .10, .62, .30), (.30, .10, .62, .30)]                    # + a heavy little brow ridge


class KidHead(BB.Head):
    K = .10; KS = .10; bounce = .0; wn = .30

    def __init__(self, hx, hy, s, yaw=0., pitch=0., roll=0., sph=DEIMOS):
        self.SPH = np.array(sph, float)
        super().__init__(hx, hy, s, yaw, pitch, roll)

    def shade_local(self, L, pal, seed=0, nz=.010, t_sh=.20, t_li=.97, pad=.06):
        """per-pixel cel tones + the head-local surface point Q of every pixel: (x0, y0, col, A, a_sk, Q)"""
        x0, y0, x1, y1 = self.roi(pad); s = self.s
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(f32); X = (xx - self.hx) / s; Y = -(yy - self.hy) / s
        z, n, sd = self._field(X, Y, self.rs)
        A = np.clip(.5 - sd * s, 0, 1).astype(f32)
        Lv = np.asarray(L, f32); Lv = Lv / np.linalg.norm(Lv)
        c0 = self.R @ np.array([0., -.05, -.25])                              # one smooth proxy ball under the lumps: clean cel terminators
        npx = np.stack([X - c0[0], Y - c0[1], z - c0[2]], -1); npx /= np.linalg.norm(npx, axis=-1, keepdims=True) + 1e-6
        n = self.wn * n + (1 - self.wn) * npx; n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-6
        ndl = n @ Lv; hh, ww = ndl.shape
        q = noise_img(hh, ww, s * .30, 0., seed, 2, 4, 1., float(x0 - self.hx), float(y0 - self.hy))[:hh, :ww]
        Q = np.stack([X, Y, z], -1) @ self.R                                   # camera -> head-local (R is orthonormal)
        ndl = ndl + q * nz + self.bounce * np.clip((-.58 - Q[..., 1]) / .22, 0, 1) * np.clip(Q[..., 2] + .3, 0, 1)   # warm bounce under the jaw
        gy, gx = np.gradient(ndl); fw = np.abs(gx) + np.abs(gy) + 1e-4
        a_sk = np.clip((ndl - t_sh) / fw + .5, 0, 1); a_li = np.clip((ndl - t_li) / fw + .5, 0, 1)
        col = rgb(pal['shade']) * (1 - a_sk[..., None]) + rgb(pal['skin']) * a_sk[..., None]
        col = col * (1 - a_li[..., None]) + rgb(pal['lite']) * a_li[..., None]
        self.sk = a_sk; self.sdpx = sd * s
        return x0, y0, col.astype(f32), A, a_sk.astype(f32), Q.astype(f32)


# ------------------------------------------------------------------------------------------------ skin maps (head-local)
def _fourier(Q, seed, scale=6., n=7, amp=1.):
    r = np.random.default_rng(seed); out = np.zeros(Q.shape[:-1], f32)
    for i in range(n):
        d = r.normal(0, 1, 3); d /= np.linalg.norm(d); fr = scale * r.uniform(.6, 1.7); ph = r.uniform(0, 2 * math.pi)
        out += np.sin((Q @ (d * fr)).astype(f32) + ph) / (1 + .5 * i)
    return out * amp / 2.2


def stubble(Q):
    """1 where the shaved scalp is (above a hairline: high on the forehead, over the ears, low at the nape)"""
    c = Q - np.array([0, .15, 0], f32); nrm = c / (np.linalg.norm(c, axis=-1, keepdims=True) + 1e-6)
    v = nrm[..., 1] - .55 * nrm[..., 2] - .04 + .025 * _fourier(Q, 3, 14., 5)
    front = np.clip((Q[..., 2] - .2) / .2, 0, 1) * np.clip(1 - np.abs(Q[..., 0]) / .75, 0, 1)
    v = v - .10 * front * (1 - np.abs(Q[..., 0]) / .75) ** 2                # a soft widow's dip in the middle of the forehead
    return v


def _path3(hd):
    """the birthmark centre line in head-local 3-D: back of the crown -> top -> forehead -> brow (then the eye ring) -> cheek -> jaw"""
    def sph(th, ph):
        return np.array([math.sin(th) * math.cos(ph), .15 + math.sin(ph), math.cos(th) * math.cos(ph)])
    top = [sph(.10, math.radians(a)) for a in (128, 112, 96, 82, 68)]
    face = [(.24, .62), (.27, .44), (.30, .27)]
    face = [np.array([x, y, float(hd.zloc(np.array([x]), np.array([y]))[0])]) for x, y in face]
    cheek = [(.42, -.36), (.45, -.50), (.44, -.64), (.40, -.78)]
    cheek = [np.array([x, y, float(hd.zloc(np.array([x]), np.array([y]))[0])]) for x, y in cheek]
    return np.array(top + face), np.array(cheek)


EYE_C = (.36, -.10)


def _seg_dist(Q, P):
    """distance from every point Q (..., 3) to the polyline P (m, 3), and the arc fraction of the nearest point"""
    best = np.full(Q.shape[:-1], 9., f32); u = np.zeros(Q.shape[:-1], f32)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; tot = L[-1]
    for i in range(len(P) - 1):
        a, b = P[i].astype(f32), P[i + 1].astype(f32); d = b - a; dd = float(d @ d) + 1e-9
        t = np.clip(((Q - a) @ d) / dd, 0, 1); p = a + t[..., None] * d; dist = np.linalg.norm(Q - p, axis=-1)
        m = dist < best; best = np.where(m, dist, best); u = np.where(m, (L[i] + t * (L[i + 1] - L[i])) / tot, u)
    return best, u


def _blobs(hd, pts2, top3=None):
    out = []
    for x, y in pts2: out.append(np.array([x, y, float(hd.zloc(np.array([x]), np.array([y]))[0])], f32))
    return out


def birthmark(hd, Q, seed=5, amt=1.):
    """signed field (> 0 inside) of the port-wine birthmark on the character's LEFT side: a band of very uneven width with ragged,
    map-like edges from the back of the crown over the top and the forehead to the brow, a lumpy ring round the left eye, a broad
    irregular stain over the cheek (wider than tall, never running down), and a few ragged islands beside it (temple, cheekbone,
    forehead).  No drips, no round drops: a flat stain in the skin."""
    def sph(th, ph):
        return np.array([math.sin(th) * math.cos(ph), .20 + .97 * math.sin(ph), .97 * math.cos(th) * math.cos(ph)], f32)
    top = [sph(.10 + .05 * (1 - a / 140.), math.radians(a)) for a in (140, 122, 104, 88, 74, 60)]
    fore = _blobs(hd, [(.20, .70), (.24, .55), (.26, .42), (.30, .28)])
    A = np.array(top + fore, f32)
    d1, u1 = _seg_dist(Q, A)
    r1 = .105 + .030 * np.sin(u1 * 11 + 1.) + .018 * np.sin(u1 * 23 + 2.5) + .02 * smooth(.8, 1., u1)
    v = r1 - d1
    ex, ey = EYE_C; dx = (Q[..., 0] - ex) / .245; dy = (Q[..., 1] - ey) / .205
    rr = np.sqrt(dx * dx + dy * dy); ang = np.arctan2(dy, dx)
    rw = .070 + .024 * np.sin(ang * 3 + .7) + .016 * np.sin(ang * 7 + 2.) + .02 * (dy < -.2)
    front = Q[..., 2] > .05
    v = np.maximum(v, np.where(front, rw - np.abs(rr - 1.) * .22, -1.))
    for (x, y, rx, ry) in ((.40, -.30, .15, .10), (.52, -.36, .12, .09), (.34, -.40, .10, .07), (.55, -.24, .09, .08)):   # the cheek stain
        c = np.array(_blobs(hd, [(x, y)])[0]); q = (Q - c) / np.array([rx, ry, .12], f32)
        v = np.maximum(v, (1. - np.linalg.norm(q, axis=-1)) * .09)
    v = v + .022 * _fourier(Q, seed + 1, 7., 6) + .010 * _fourier(Q, seed + 2, 19., 5)        # ragged, map-like edges
    for (x, y, rad, sd) in ((.66, .06, .045, 3), (.70, -.40, .040, 4), (.12, .56, .032, 5), (.50, .24, .030, 6)):      # ragged islands
        c = np.array(_blobs(hd, [(x, y)])[0]); w = rad - np.linalg.norm(Q - c, axis=-1) + .028 * _fourier(Q, seed + 10 + sd, 14., 4)
        v = np.maximum(v, w)
    if amt < 1:
        v = v - (1 - amt) * .25
    return v


# ------------------------------------------------------------------------------------------------ features
def eye(C, hd, sg, p, pal, k, seed=0, big=1.):
    """sg -1 screen left, +1 screen right.  p: op (openness), sad, gx, gy (gaze, units), blink"""
    op = p.get('op', 1.) * (1 - p.get('blink', 0.)); sad = p.get('sad', 0.)
    x0, y0, w, h = .355, -.10, .205 * big, .175 * big
    def E(L): return [(sg * (x0 + u * w), y0 + v * h) for u, v in L]
    us = np.array([-1.0, -.60, -.02, .58, 1.0])
    up_o = np.array([.04, .70, .96, .84, .22]) + sad * np.array([.05, .10, .02, -.12, -.20])
    shut = np.array([.02, -.30, -.42, -.30, .10])
    upv = shut + (up_o - shut) * op
    lov = np.array([.04, -.66, -.86, -.62, .14])
    U = hd.S(E(zip(us, upv)), .012, n=8); Lo = hd.S(E(zip(us, lov)), .012, n=8)
    if op > .08:
        Ep = np.vstack([U, Lo[::-1]]); C.fill(Ep, pal['white']); C.clip(Ep)
        c = hd.P([(sg * x0 + p.get('gx', 0.), y0 - .03 + p.get('gy', 0.))], .02)[0]; R = .150 * big * hd.s; a = np.linspace(0, 2 * math.pi, 40)[:-1]
        C.fill(np.c_[c[0] + R * np.cos(a), c[1] + R * 1.06 * np.sin(a)], pal['iris'])
        C.fill(np.c_[c[0] + R * .78 * np.cos(a), c[1] + R * .30 + R * .55 * np.sin(a)], pal['iris2'], .85)
        C.fill(np.c_[c[0] + R * .66 * np.cos(a), c[1] + R * .02 + R * .74 * np.sin(a)], pal['iris'])
        C.fill(np.c_[c[0] + R * .44 * np.cos(a), c[1] + R * .47 * np.sin(a)], pal['pupil'])
        C.fill(np.vstack([U - [0, 30 * k], (U + [0, .36 * h * hd.s])[::-1]]), pal['white_sh'], .55)
        C.fill(np.c_[c[0] + R * .30 + R * .34 * np.cos(a), c[1] - R * .34 + R * .30 * np.sin(a)], '#fffaf0')
        C.fill(np.c_[c[0] - R * .40 + R * .13 * np.cos(a), c[1] + R * .40 + R * .12 * np.sin(a)], '#fffaf0', .9)
        C.unclip()
        C.line(Lo[int(len(Lo) * .2):], 2.2 * k, pal['crease'], taper=(.4, .3), press=.3, seed=seed + 4 + sg, alpha=.85)
    C.line(U, (7.0 if op > .1 else 5.4) * k, pal['line'], taper=(.20, .08), press=.22, seed=seed + sg)
    if op > .1:                                                               # lash flick at the outer corner
        q = U[-1]; d = U[-1] - U[-4]; d = d / (np.hypot(*d) + 1e-6)
        C.line(np.array([q - d * 6 * k, q + d * 12 * k + [0, -4 * k]]), 4.2 * k, pal['line'], taper=(.1, .9), seed=seed + 7 + sg)
    if op > .35:
        cr = hd.S(E([(-.40, up_o[1] + .40), (.15, up_o[2] + .30), (.80, up_o[3] + .16)]), .02, n=8)
        C.line(cr, 2.0 * k, pal['crease'], taper=(.5, .5), seed=seed + 9 + sg, alpha=.6 * min(1, (op - .35) / .3))
    return U


def brow(C, hd, sg, p, pal, k, seed=0, thick=1., angry=0.):
    sad = p.get('sad', 0.)
    P = hd.S(BB.mirx([(.12, .245 + .07 * sad - .10 * angry), (.27, .31 + .02 * sad - .03 * angry), (.45, .275 - .04 * sad + .01 * angry)], sg), .03, n=10)
    C.line(P, .040 * thick * hd.s, pal['brow'], taper=(.15, .85), press=.18, seed=seed + sg, tremor=.15, tmin=.25)


def nose(C, hd, pal, k, seed=0):
    C.fill(hd.S([(-.026, -.24), (-.060, -.33), (-.058, -.385), (-.026, -.40), (-.040, -.35)], .05, True), pal['shade'], .8)
    C.line(hd.S([(-.055, -.372), (-.030, -.398), (0, -.405), (.030, -.398), (.052, -.375)], .06), 2.4 * k, pal['line'], taper=(.4, .4), seed=seed, alpha=.8)
    a = np.linspace(0, 2 * math.pi, 14)[:-1]
    c = hd.P([(.022, -.335)], .065)[0]; C.fill(np.c_[c[0] + 4.5 * k * np.cos(a), c[1] + 3.2 * k * np.sin(a)], pal['lite'], .9)


def mouth(C, hd, p, pal, k, seed=0):
    """mo = open 0..1 (calling out), smile -1 (sad, corners down) .. 1"""
    mo, sm = p.get('mo', 0.), p.get('smile', 0.); cy = -.66; w = .10 + .02 * mo + .025 * max(sm, 0.)
    cd = .055 * sm
    if sm > .25:
        for sg in (-1, 1):
            C.line(hd.S([(sg * (w - .005), cy + cd - .004), (sg * (w + .022), cy + cd + .022)], .02), 2.2 * k, pal['line'], taper=(.2, .6), seed=seed + 5 + sg, alpha=.75 * min(1., (sm - .25) / .3))
            C.line(hd.S([(sg * (w + .07), cy + .10), (sg * (w + .09), cy + .02), (sg * (w + .07), cy - .05)], .02), 1.8 * k, pal['crease'], taper=(.5, .5), seed=seed + 7 + sg, alpha=.45 * min(1., (sm - .25) / .3))
    up = hd.S([(-w, cy + cd), (-w * .5, cy + .012 + .005 * mo), (0, cy + .018 + .01 * mo), (w * .5, cy + .012 + .005 * mo), (w, cy + cd)], .02)
    if mo > .05:
        lo = hd.S([(-w, cy + cd), (-w * .5, cy - .06 * mo), (0, cy - .085 * mo), (w * .5, cy - .06 * mo), (w, cy + cd)], .02)
        M = np.vstack([up, lo[::-1]]); C.fill(M, '#3a1214'); C.clip(M)
        C.fill(hd.S([(-w * .6, cy - .07 * mo), (0, cy - .04 * mo), (w * .6, cy - .07 * mo), (0, cy - .12 * mo)], .02, True), '#a8454a', .9)
        C.unclip(); C.line(lo, 2.2 * k, pal['line'], taper=(.4, .4), seed=seed + 2, alpha=.8)
    C.line(up, 3.0 * k, pal['line'], taper=(.35, .35), press=.25, seed=seed + 1)
    C.line(hd.S([(-.05, cy - .075 - .06 * mo), (0, cy - .085 - .065 * mo), (.05, cy - .075 - .06 * mo)], .02), 2.0 * k, pal['lip'], taper=(.5, .5), seed=seed + 3, alpha=.8)


# ------------------------------------------------------------------------------------------------ the whole head
def deimos(hd, ex, pal=PAL_D, L=(.50, .30, .80), f=0, seed=20, marks=1., rim_dir=(-1., .18), rim_amt=1., cool_amt=.45, ink=1., mark_glow=0.):
    """Deimos's head -> dict(back=ears, face=lit head, contour, mark=alpha of the birthmark on screen (H, W))"""
    k = hd.k * ink
    Bk = Cel(); Fe = Cel(); near = []
    for sg in (-1, 1):
        cz = (hd.R @ np.array([sg * .97, -.1, -.05]))[2]
        if cz > .32: near.append(sg); BB.ear(Fe, hd, sg, pal, k, sg * L[0] > 0, seed + 40 + sg)
        else: BB.ear(Bk, hd, sg, pal, k, sg * L[0] > 0, seed + 40 + sg)
    back = Bk.layer()
    x0, y0, col, A, ask, Q = hd.shade_local(L, pal, seed)
    hh, ww = A.shape
    # shaved scalp
    st = stubble(Q); gy_, gx_ = np.gradient(st); fw = np.abs(gx_) + np.abs(gy_) + 1e-4; a_st = np.clip(st / fw + .5, 0, 1)[..., None] * .9
    col = col * (1 - a_st) + col * np.asarray(pal['stub'], f32) * a_st
    # birthmark
    mk = np.zeros((H, W), f32)
    if marks > 0:
        v = birthmark(hd, Q, seed + 5, marks); gy_, gx_ = np.gradient(v); fw = np.abs(gx_) + np.abs(gy_) + 1e-4
        soft = np.clip((v + .006) / (.022 + 2 * fw), 0, 1); soft = soft * soft * (3 - 2 * soft)
        patch = np.clip(.86 + .20 * _fourier(Q, seed + 31, 22., 4) + .08 * _fourier(Q, seed + 32, 60., 3), .68, 1.)
        a_m = (soft * patch * .92 * (Q[..., 2] > -.6)).astype(f32)
        edge = soft
        mc = rgb(pal['mark_sh']) * (1 - ask[..., None]) + rgb(pal['mark']) * ask[..., None]
        mc = mc + rgb('#ff5a4a') * mark_glow * edge[..., None]
        col = col * (1 - a_m[..., None]) + mc * a_m[..., None]
        mk[y0:y0 + hh, x0:x0 + ww] = a_m * A
    face = np.zeros((H, W, 4), f32)
    face[y0:y0 + hh, x0:x0 + ww, :3] = col * A[..., None]; face[y0:y0 + hh, x0:x0 + ww, 3] = A
    cs = contours(A, min_len=40); Ct = max(cs, key=len) + [x0, y0]
    X0, Y0, X1, Y1 = hd.roi(.55); C = Cel(X1 - X0, Y1 - Y0, X0, Y0)
    C.clip(Ct)
    a = np.linspace(0, 2 * math.pi, 30)[:-1]
    for sg in (-1, 1):                                                     # cheeks: a soft blush
        cx, cy = sg * .50, -.42; E_ = [(cx + .14 * math.cos(t), cy + .07 * math.sin(t)) for t in a]
        C.fill(hd.S(E_, .01, True, n=3), pal['blush'], .22)
    U = {}
    for sg in (-1, 1): U[sg] = eye(C, hd, sg, ex, pal, k, seed + 80)
    for sg in (-1, 1): brow(C, hd, sg, ex, pal, k, seed + 90)
    nose(C, hd, pal, k, seed + 100); mouth(C, hd, ex, pal, k, seed + 110)
    C.unclip()
    outline(C, Ct, 5.2 * k, pal['line'], seed + 120, tremor=.25)
    lay = C.layer(); face = hizli.kat4(face, lay)
    if near: le = Fe.layer(); face = hizli.kat4(face, le)
    face = rim(face, 7 * k * -rim_dir[0], 1.5 * k, pal['cool'], cool_amt, 3. * k)
    if rim_amt > 0:
        face = rimlit(face, rim_dir[0], rim_dir[1], pal, k, rim_amt, wide=22, hot=7)
        back = rimlit(back, rim_dir[0], rim_dir[1], pal, k, rim_amt * .8, wide=16, hot=6)
    return dict(back=back, face=face, contour=Ct, mark=mk, eyes=U)


# ------------------------------------------------------------------------------------------------ neck and shoulders (close-ups)
TUNIC = dict(base='#e6d8bc', shade='#a49076', deep='#6e5c4a', lite='#fff2da', line='#2a1a14')


def bust(hd, pal=PAL_D, tun=TUNIC, L=(.5, .3, .8), byaw=None, k=None, seed=60, sh_amt=1., drop=0.):
    """a small child's neck and shoulders in a plain linen tunic under the head (screen px) -> premultiplied layer (draw it
    BEFORE the head).  Light side from L[0]; the jaw casts a shadow on the neck."""
    k = hd.k if k is None else k; s = hd.s; yaw = math.atan2(hd.R[0, 2], hd.R[0, 0]) if byaw is None else byaw
    by = .45 * yaw; cb = math.cos(by); sx = 1 if L[0] >= 0 else -1
    nt = hd.P3(np.array([(0, -.62, -.10)]))[0]; ox = nt[0] + math.sin(by) * .10 * s
    def B(x, y): return (ox + x * s * cb, nt[1] + (y + (drop if y > .3 else 0.)) * s)
    C = Cel()
    neck = spl(np.array([B(-.36, -.10), B(-.36, .40), B(-.42, .66), B(.42, .66), B(.36, .40), B(.36, -.10)]), True, (0, 5), n=6)
    sho = spl(np.array([B(-.44, .58), B(-.98, .74), B(-1.45, .96), B(-1.66, 1.45), B(-1.74, 2.6), B(1.74, 2.6), B(1.66, 1.45), B(1.45, .96), B(.98, .74), B(.44, .58)]), True, (4, 5), n=6)
    C.fill(neck, pal['skin']); C.clip(neck)
    C.fill(np.array([B(-.5 * sx, -.2), B(-.12 * sx, -.2), B(-.06 * sx, .9), B(-.5 * sx, .9)]), pal['shade'])
    jaw = [B(-.6, -.2), B(.6, -.2), B(.6, .10 + .06 * sx), B(.2, .24), B(-.3, .18), B(-.6, .05)]
    C.fill(spl(np.array(jaw), True, n=5), pal['shade'], .9 * sh_amt)
    C.unclip(); outline(C, neck, 3.6 * k, pal['line'], seed)
    C.fill(sho, tun['base']); C.clip(sho)
    C.fill(np.array([B(-2. * sx, .6), B(-.55 * sx, .6), B(-.20 * sx, 1.4), B(-.45 * sx, 2.7), B(-2. * sx, 2.7)]), tun['shade'])
    C.fill(spl(np.array([B(.55 * sx, .80), B(1.30 * sx, 1.02), B(1.50 * sx, 1.40), B(1.05 * sx, 1.20)]), True, n=5), tun['lite'], .9)
    col = spl(np.array([B(-.46, .56), B(-.22, .90), B(0, .98), B(.22, .90), B(.46, .56), B(.36, .56), B(0, .84), B(-.36, .56)]), True, (4, 7), n=5)
    C.fill(np.array([B(-.42, .56), B(0, .90), B(.42, .56)]), pal['shade'])
    C.fill(col, tun['deep'], .55)
    for i, (a, b) in enumerate(((-.9, 1.25), (-.55, 1.6), (.6, 1.5), (1.0, 1.9))):
        C.line(spl(np.array([B(a, b), B(a * .8 + .05, b + .35), B(a * .7 + .1, b + .8)]), n=6), 2.2 * k, tun['deep'], taper=(.3, .6), seed=seed + 5 + i, alpha=.6)
    C.unclip(); outline(C, sho, 4.2 * k, tun['line'], seed + 2)
    C.line(spl(np.array([B(-.42, .56), B(0, .90), B(.42, .56)]), n=6), 2.6 * k, tun['line'], taper=(.2, .2), seed=seed + 3)
    return C.layer()
