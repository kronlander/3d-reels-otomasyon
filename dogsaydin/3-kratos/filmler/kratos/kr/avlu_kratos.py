"""k10: YOUNG KRATOS (about 8) in the foreground, seen from behind, straining up toward his brother.  Sculpted with
kr.avlu_sdf: shaved skull with the right ear, nape and neck cords, shoulder blades, a one-shouldered red-brown Spartan tunic (exomis)
pinned on the left shoulder with folds running to the right hip, and the bare right arm stretched up to an open hand (motor.el3b, child
proportions): we see the BACK of his right hand, so the thumb is on the left.

Scene unit = his head radius (kr.cocuk_yuz.KRATOS8); origin = head centre.  build() -> scene, draw() -> layers."""
import math
import numpy as np, cv2
from motor import el3b as E
from motor.paint import rgb
from motor.ink import spl
from kr import avlu_sdf as D
from kr import cocuk_yuz as Y
from kr.avlu_el import KIDRIG, _ik, g_name, rims

f32 = np.float32
unit = E.unit
A3 = lambda *p: np.array(p, float)
OPEN = E.pose(index=(-4, 12, 8, 6), middle=(-6, 9, 6, 1), ring=(-3, 13, 9, -5), little=(2, 18, 12, -13), thumb=(-20, -4, 4, 6, 0), cup=.10)

MATS = {'*': dict(shade='#3b2430', base='#a0603e', lit='#e2a064'), 'tunic*': dict(shade='#35101a', base='#7e271b', lit='#c04e2c'), 'hem*': dict(shade='#4a2a22', base='#a8702e', lit='#f0b860'),
        'pin*': dict(shade='#4a2c18', base='#b5813a', lit='#ffd590'), 'nail*': dict(shade='#5a3a40', base='#c88a68', lit='#ffcf9c')}
INKC = '#0e080c'


def build(cx, cy, s, target, strain=0., look=0., t=0., yaw=math.pi - .88, pitch=-.40, roll=.05):
    """target = screen point the wrist reaches for"""
    S = D.Scene(); cam = D.Cam(cx, cy, s, .05); br = .02 * math.sin(t * 3.0)
    # ---- head
    Rh = D.rotm(yaw, pitch, roll); S.push(Rh, (0, 0, 0)); hf = S.frame(); g = S.g('head', k=.05)
    # a boy's skull, not a ball: long cranium, the two parietal bumps, the round of the occiput and the hollow of the nape under it,
    # flat temples, the bump (mastoid) behind each ear; the face spheres are kr.cocuk_yuz's
    S.ell((0, .16, .0), (.965, .99, 1.03), g)
    for sg in (-1, 1): S.ell((sg * .34, .40, -.30), (.60, .60, .64), g, k=.34)
    S.ell((0, -.04, -.52), (.60, .52, .56), g, k=.34); S.cone((0, -.40, -.30), (0, -.80, -.20), .56, .46, g, k=.18)
    for x, y, z, r in Y.KRATOS8[1:]: S.ell((x, y, z), (r, r, r), g, k=.10)
    for sg in (-1, 1):
        S.ell((sg * 1.34, .20, .46), (.46, .46, .50), g, op=1, k=.16)                                    # temple
        S.ell((sg * .72, -.38, -.24), (.17, .24, .18), g, k=.20)                                         # behind the ear
    S.ell((0, -.66, -.98), (.22, .36, .30), g, op=1, k=.22)                                            # nape hollow
    for sg in (-1, 1):                                                                                # ears: a cupped shell on the side of the head
        Re = E.rz(-14 * sg) @ E.ry(sg * 32); ge = S.g(f'ear{sg}', 'head', k=.05); c = A3(sg * 1.02, -.10, -.02)
        S.ell(c, (.10, .34, .235), ge, R=Re, lab=1); S.ell(c + A3(sg * .02, -.27, .05), (.085, .12, .10), ge, R=Re, k=.06, lab=1)
        S.ell(c + A3(sg * .115, .045, .045), (.085, .215, .135), ge, R=Re, k=.03, op=1)
    S.pop()
    # ---- neck and back
    tl = .22 * strain; sR = A3(.98 + .02 * strain, -1.46 + .34 * strain + br, .02); sL = A3(-1.26, -1.86 - .10 * strain + br, .02); nb = A3(-.04, -1.42 + .05 * strain, -.02)
    def torso(g, q):                                                                                  # one body for skin, cloth (q = how far it stands off) and hem
        S.ell((-.03, -2.72 + br, -.10), (1.06 + q, 1.30, .70 + q), g, k=.25); S.ell((-.05, -4.1, -.10), (.98 + q, 1.6, .68 + q), g, k=.30)
        for sh in (sL, sR): S.cone(nb + A3(math.copysign(.30, sh[0]), -.10, .08), sh * .86 + A3(0, .06, 0), .40 + q, .33 + q, g, k=.16)
        S.ell(sL, (.44 + q, .43 + q, .42 + q), g, k=.16)
        for sg in (-1, 1): S.cone(A3(sg * .20, -.55, .26), A3(sg * .40, -1.62, .30), .155 + q, .27 + q, g, k=.07)       # neck cords, the furrow of the nape between them
        S.ell(A3(-.62, -2.55, .44), (.36 + q, .56, .24 + q), g, R=E.rz(-8), k=.10); S.ell(A3(.64 + .06 * strain, -2.36 + .20 * strain, .42), (.33 + q, .56, .25 + q), g, R=E.rz(24 + 10 * strain), k=.10)      # shoulder blades (the right one swings up with the arm)
    b = S.g('back', k=.04)
    S.cone((0, -.45, -.12), nb, .47, .56, b, k=.12)
    torso(b, 0.); S.ell(sR, (.33, .36, .35), b, k=.16)
    S.cone((-.02, -1.75, .80), (-.05, -4.2, .76), .10, .10, b, k=.16, op=1)                              # spine furrow
    S.cone(sL + A3(-.04, -.05, 0), sL + A3(-.42, -1.6, .10), .37, .27, S.g('armL', 'back', k=.10), k=.03)
    # ---- tunic: over the left shoulder, under the right arm, with a woven border along the edge
    n1 = unit(A3(.70, .71, 0)); p1 = A3(-.46, -1.56, 0); pin = A3(-1.00, -1.50 + br, .36)
    tn = S.g('tunic', k=.03); torso(tn, .085); S.ell((-.05, -4.3, -.08), (1.14, 1.5, .78), tn, k=.3); S.cut(p1, n1, 'tunic', k=.03); S.cut(sL + A3(-.16, 0, 0), A3(-1., -.18, 0), 'tunic', k=.03)
    u_ = unit(A3(.62, .60, .1)); S.ripple('tunic', pin + A3(.75, -.95, .3), u_, 7.2, .050, 1.05, phase=.4, v=A3(.75, -.66, 0), bend=.10); S.ripple('tunic', A3(-.75, -3.2, .5), A3(1, .25, 0), 6.4, .060, 1.25, phase=.9, v=A3(0, 1, 0), bend=.12)
    hm = S.g('hem', k=.02); torso(hm, .165); S.cut(p1 + n1 * .012, n1, 'hem', k=.01); S.cut(p1 - n1 * .11, -n1, 'hem', k=.01); S.cut(sL + A3(-.10, 0, 0), A3(-1., -.18, 0), 'hem', k=.01)
    S.ell(pin + A3(0, 0, .13), (.16, .16, .07), S.g('pin'), R=E.rx(-18)); S.ell(pin + A3(0, .02, .19), (.07, .07, .05), S.g('pin1'))
    # ---- the raised right arm
    tw = cam.at(target, -.10); s0 = sR + A3(.05, .05, -.04); el, w = _ik(s0, tw, 1.40, 1.26, (.86, -.35, .05)); a = S.g('arm', 'back', k=.13)
    y1 = unit(el - s0); y2 = unit(w - el); o = unit(A3(.86, -.35, .05) - y1 * (A3(.86, -.35, .05) @ y1)); L1 = 1.40; L2 = 1.26
    S.cone(s0, el, .32, .235, a, k=.08); S.ell(s0 + y1 * .20 + o * .04, (.35, .48, .35), a, R=np.c_[o, y1, np.cross(o, y1)], k=.08)                 # deltoid
    S.ell(s0 + y1 * .72 + o * .09, (.21, .48, .24), a, R=np.c_[o, y1, np.cross(o, y1)], k=.06); S.ell(s0 + y1 * .78 - o * .10, (.20, .44, .23), a, R=np.c_[o, y1, np.cross(o, y1)], k=.06)       # triceps, biceps
    S.ell(el + o * .05, (.17, .22, .18), a, R=np.c_[o, y1, np.cross(o, y1)], k=.07); fa = S.g('fore', 'arm', k=.10)
    S.chain([el, el + y2 * L2 * .30, el + y2 * L2 * .62, w, w + y2 * .10], [.205, .225, .185, .140, .135], fa, k=.05); o2 = unit(o - y2 * (o @ y2)); S.ell(el + y2 * .40 + o2 * .045, (.18, .40, .20), fa, R=np.c_[o2, y2, np.cross(o2, y2)], k=.10)
    # ---- the open hand, back toward us
    d = unit(y2 + A3(-.10, .30, .0)); z = unit(A3(.16, .18, -1.) - d * (A3(.16, .18, -1.) @ d)); x = np.cross(d, z); M = np.c_[x, d, z]; sc = 1.42 / 1.78
    h = E.Hand(KIDRIG, E.tremble(OPEN, int(t * 12) % 11, .45), np.eye(3), (0, 0, 0)); ids = {0: S.g('hand', 'fore', k=.10)}
    for i in range(1, 6): ids[i] = S.g(f'hand{i}', 'hand', k=.05 * sc)
    S.hand(h, M, w, sc, ids); P = lambda q: w + M @ np.asarray(q, float) * sc
    return S, cam, dict(head=hf, tip=P(h.J['middle_tip'][0]), wrist=w, el=el, s0=s0, h=h, P=P, M=M, pin=pin, y1=y1, y2=y2, o=o, sL=sL, sR=sR)


def _hairs(n=1500, seed=33):
    """seeded stubble: points on the cranium (head units) and the way the hair lies there, turning round the whorl on the crown"""
    r = np.random.default_rng(seed); i = np.arange(n) + .5; ph = np.arccos(1 - 2 * i / n); th = math.pi * (1 + 5 ** .5) * i; d = np.c_[np.cos(th) * np.sin(ph), np.cos(ph), np.sin(th) * np.sin(ph)] + r.normal(0, .022, (n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; wh = unit(A3(.10, .72, -.66)); out = d - wh * (d @ wh)[:, None]; out /= np.linalg.norm(out, axis=1)[:, None] + 1e-9
    fl = out * .80 + np.cross(np.broadcast_to(wh, d.shape), out) * .60; fl = fl - d * (fl * d).sum(1)[:, None]; return d, fl / (np.linalg.norm(fl, axis=1)[:, None] + 1e-9), r.uniform(.6, 1.3, n), r.uniform(0, 1, n)


HAIRS = _hairs()


def D_c(fr, c=(0, -.26, .04)):
    """point the scalp's round is measured from (below the skull's middle, so the shadow tapers out toward the crown)"""
    R, t, sc = fr; return np.asarray(t, float) + (np.asarray(c, float) * sc) @ R.T


def _onto(S, c, V, sc):
    """drop points on the skull: from outside along -V to the centre c -> points, hit"""
    V = V / (np.linalg.norm(V, axis=1)[:, None] + 1e-9); O = c + V * 1.45 * sc; PR, TY, GR, LB, KK, OP, BC, BR, GK, GP, RP = S.arrays(); X = np.empty_like(O); ok = np.zeros(len(O), np.bool_)
    D._cast(np.ascontiguousarray(O), np.ascontiguousarray(-V), 1.2 * sc, PR, TY, GR, LB, KK, OP, GK, GP, RP, X, ok); return X, ok


def draw(S, cam, pt, light, rim_l, mats=MATS, clip=(0, 0, 1920, 1080), lw=4., seed=800, thr=.10, lit2=.70):
    g = D.render(S, cam, clip, lights=(tuple(light) + (0,),), ao=.30); area = int((cam.s / 100.) ** 2 * 260); Ns = D.blur_in(g.N, g.mask, cam.s * .016)
    lit, v = D.tone(g, 0, thr, 0, area, Ns=Ns, ao=.66); hi = D.clean(g.soft(v - lit2) * lit, g.mask, area)
    sh, ba, li = (D.table(g, mats, k) for k in ('shade', 'base', 'lit'))
    hd = g.isg('head').astype(f32)                                                                  # the shaved scalp
    if hd.any():
        Q = g.loc(pt['head']).astype(f32); u = unit(np.asarray(light, float)); hv = unit(u + A3(0, 0, 1.)); one = lambda a: a[..., None]
        # stubble: a faint cool-dark cap that thins out softly at the hairline and the nape, combed round the whorl on the crown
        sb = Y.stubble(Q); wh = Q - np.array([.10, .80, -.62], f32); rr = np.sqrt((wh ** 2).sum(-1)); an = np.arctan2(wh[..., 0], wh[..., 1] + .8 * wh[..., 2])
        gr = np.sin(an * 11 + rr * 13 + 2.2 * np.sin(an * 3 + 1.)) * np.clip(1 - rr / 1.25, 0, 1) * np.clip(rr / .10, 0, 1)
        a = np.clip((sb + .17) / .34, 0, 1); a = a * a * (3 - 2 * a) * (.72 + .10 * gr) * hd; k = np.array([.70, .72, .84], f32)
        # light: one lit field; the highlight is a small lens lying along the curve of the skull on its lit upper side
        Nh = D.blur_in(g.N, g.mask, cam.s * .06); sp = g.P - np.asarray(D_c(pt['head']), f32); sp = sp / (np.linalg.norm(sp, axis=-1, keepdims=True) + 1e-6)      # bone forms riding on the round of the cranium
        vh = (.45 * Nh + .55 * sp) @ u.astype(f32)
        bp = lambda c, k_, w2: k_ * np.exp(-((sp - unit(A3(*c)).astype(f32)) ** 2).sum(-1) / w2); vh = vh + bp((-.50, .62, .62), .17, .10) - bp((-.34, -.02, .94), .17, .11)      # the light rides over the parietal bump, the shadow fills the hollow under it
        ao_ = 1 - .35 * (1 - np.clip(g.ao, 0, 1)); lh = D.clean(g.soft(vh * ao_ - (thr - .07)) * hd, g.mask, area); lit = lit * (1 - hd) + lh
        ea = np.sqrt((((Q - np.array([-.90, -.17, -.215], f32)) / np.array([.36, .30, .085], f32)) ** 2).sum(-1)); lit = lit * (1 - g.soft((1 - ea) * .12) * hd)              # the fold between the ear and the bump behind it
        c_ = unit(u * .80 + A3(.02, .40, .86)); t1 = unit(np.cross(A3(0, 0, 1.), A3(u[0], u[1] + .55, 0))); t2 = np.cross(c_, t1); q1, q2 = Nh @ t1.astype(f32), Nh @ t2.astype(f32) - 0.
        hw = D.clean(g.soft((1 - np.sqrt((q1 / .20) ** 2 + ((q2 + .55 * q1 * q1) / .065) ** 2)) * .10) * (Nh @ c_.astype(f32) > 0) * lit * hd, g.mask, area // 8); hi = hi * (1 - hd) + hw * .8
        sh, ba, li = (c * (1 - one(a)) + c * k * one(a) for c in (sh, ba, li)); ba = ba * (1 + one(hd) * np.array([.08, .06, .04], f32))
    col = sh * (1 - lit[..., None]) + ba * lit[..., None]; col = col * (1 - hi[..., None]) + li * hi[..., None]
    col = rims(g, col, rim_l); Ly, sil = D.fill_layer(g, col, sig=1.1); K = D.Ink(g)
    K.overlaps(lw * .85, INKC, seed, d0=.05, d1=.20, sig=1.6, corner=8.)
    if hd.any():                                                                                    # fine stubble strokes, fixed to the skull
        R, t_, sc = pt['head']; d, fl, ln, q_ = HAIRS; C0 = np.asarray(t_, float) + R @ A3(0, .15, 0) * sc; w_ = lambda V: V @ R.T; e = .021 * ln[:, None]
        X0, k0 = _onto(S, C0, w_(d - fl * e), sc); X1, k1 = _onto(S, C0, w_(d + fl * e), sc)
        sb0 = Y.stubble(((X0 - np.asarray(t_, float)) @ R / sc).astype(f32)); p0, p1 = cam.px(X0), cam.px(X1); face_ = w_(d)[:, 2]
        for i in np.flatnonzero(k0 & k1 & (face_ > .12) & (q_ < np.clip((sb0 + .10) / .30, 0, 1))):
            x_, y_ = int(round(p0[i, 0] - g.ox)), int(round(p0[i, 1] - g.oy))
            if 0 <= x_ < g.w and 0 <= y_ < g.h and hd[y_, x_] > 0 and abs(g.z[y_, x_] - X0[i, 2]) < .08: K.C.line(np.array([p0[i], (p0[i] + p1[i]) / 2, p1[i]]), lw * .30, '#2a1620', taper=(.3, .5), press=.2, alpha=.34, seed=seed + 300 + int(i), tremor=0.)
    # drawn creases: nape furrow, shoulder blade, elbow, wrist, tendons on the back of the hand, folds from the pin
    q = lambda P, w, sd, a=.9, tol=.10, **kw: K.curve(P, lw * w, INKC, seed + sd, alpha=a, tol=tol, **kw)
    P, h = pt['P'], pt['h']
    for i, n in enumerate(E.FINGERS):
        o0, R0 = h.J[n + '0']; o1, R1 = h.J[n + '1']; r = KIDRIG['rad'][n]; b0 = np.array([KIDRIG['cmc'][n][0], KIDRIG['cmc'][n][1], 0.])
        q([P(o0 * .42 + b0 * .58 + A3(0, 0, -.165)), P(o0 * .72 + b0 * .28 + A3(0, 0, -.165)), P(o0 - R0[:, 2] * r[0] * 1.05 - R0[:, 1] * .03)], .42, 60 + i, .55, .12)
        for dy in (-.018, .018): q([P(o1 + R1[:, 0] * r[1] * x - R1[:, 2] * r[1] * 1.02 + R1[:, 1] * (dy + .012 * x * x)) for x in (-.6, 0, .6)], .40, 70 + i * 3 + int(dy * 100), .6, .12)
    el, y1, y2, o = pt['el'], pt['y1'], pt['y2'], pt['o']; c = np.cross(o, y1)
    pn = pt['pin']
    for j, (a_, ln, bw) in enumerate(((-.62, 1.3, .10), (-.95, 1.7, .05), (-1.25, 1.9, -.06), (-.35, .9, .10))):
        d_ = A3(math.cos(a_), math.sin(a_), 0); m_ = A3(-d_[1], d_[0], 0); pts = [pn + d_ * ln * u + m_ * bw * math.sin(u * math.pi) for u in (.14, .4, .7, 1.)]
        z = [float(np.max(g.z[np.clip(int(cam.px(p_)[1] - g.oy), 0, g.h - 1), np.clip(int(cam.px(p_)[0] - g.ox), 0, g.w - 1)])) for p_ in pts]
        K.C.line(spl(np.array([cam.px(A3(p_[0], p_[1], zz if zz > -5 else .4)) for p_, zz in zip(pts, z)]), n=8), lw * .55, INKC, taper=(.15, .7), seed=seed + 90 + j, alpha=.75)
    K.silhouette(sil, lw * 1.35, INKC, seed, Ld=(.8, -.5), thin=.35)
    return K.on(Ly), g
