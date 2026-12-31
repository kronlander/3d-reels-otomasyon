"""k10: ARES behind the yard wall, chest up, colossal:
kr.kratos head with dark bronze skin and burning eyes without pupils, hair and beard of real fire (few big licks with a clear outer
silhouette, drawn per frame by fire()), muscled black-bronze cuirass with raised collar and a bronze spearhead relief, three lapped
pauldron plates per shoulder with five curved horns, bare heavy arms, a deep red cloak in long folds.

The body and head are sculpted once (kr.avlu_sdf), shaded in two lights (moon-dark / his own fire) and cached as plates; the shot
blends them and moves them.  Design px = frame px at camera rest; plates are SC times larger."""
import math, os
import numpy as np, cv2
from motor import W, H, hizli
from motor import el3b as E
from motor.paint import rgb
from motor.ink import Cel, spl, resample
from motor.kit import contours
from motor.fx_core import h1
from kr import avlu_sdf as D
from kr import kratos as KR
from kr.avlu_el import g_name

f32 = np.float32
unit = E.unit
A3 = lambda *p: np.array(p, float)
SC = 1.30
EYE = np.array([388., 262.])                                  # design px of the point between his eyes
SB, SH = 110., 94.                                            # px per unit of the body / of the head (eye line to chin)
INKC = '#0b070b'
SHOULDER = A3(2.02, -1.92, -.25)

ML = {'*': dict(shade='#0f0c12', base='#1f1b24', lit='#4d4552'), 'skin*': dict(shade='#3c1a1a', base='#8a4a30', lit='#d07a42'), 'rim*': dict(shade='#6e4a22', base='#b5813a', lit='#ffd590'),
      'horn*': dict(shade='#2c1c14', base='#6e4a26', lit='#d8a050'), 'cloak': dict(shade='#3a0a12', base='#8e1420', lit='#d02a26'), 'p*': dict(shade='#1d1924', base='#352e3d', lit='#665b69')}
MD = {'*': dict(shade='#080910', base='#10121e', lit='#222a42'), 'skin*': dict(shade='#0d0c14', base='#1a1722', lit='#333650'), 'rim*': dict(shade='#17131a', base='#332a30', lit='#6c6672'),
      'horn*': dict(shade='#0e0c13', base='#241f29', lit='#59586c'), 'cloak': dict(shade='#0e070f', base='#1b0c17', lit='#2f1828'), 'p*': dict(shade='#0a0a12', base='#141624', lit='#2c3550')}


def horn(S, base, d0, d1, L, r, g, n=9):
    """a curved horn: leaves the plate along d0, bends to d1"""
    p = np.asarray(base, float); d0, d1 = unit(np.asarray(d0, float)), unit(np.asarray(d1, float)); P, Rr = [p - d0 * .12], [r]
    for i in range(n): u = (i + .5) / n; e_ = u ** 1.2; p = p + unit(d0 * (1 - e_) + d1 * e_) * L / n; P.append(p); Rr.append(max(r * (1 - ((i + 1) / n) ** 1.25), .006))
    S.chain(P, Rr, g, k=.05)


def body(pitch=.05):
    """the armour scene in body units (origin = eye point)"""
    S = D.Scene(); S.push(D.rotm(.10, pitch, 0.), (0, 0, 0))
    ck = S.g('cloak', k=.05); S.ell((-.1, -5.0, -1.75), (3.9, 3.9, .80), ck)
    for sg in (-1, 1): S.cone((sg * 1.5, -1.9, -1.2), (sg * 3.1, -5.5, -1.3), .75, 1.0, ck, k=.5)
    for sg in (-1, 1): S.ripple('cloak', (sg * 2.9, -3.6, -1.0), (1, .30 * sg, 0), 5.2, .13, 2.6, phase=.5 * sg, v=(0, 1, 0), bend=.05 * sg)
    sk = S.g('skin', k=.05); S.cone((0, -.55, -.35), (0, -1.6, -.35), .60, .78, sk)
    for sg in (-1, 1): S.cone((sg * .45, -1.05, -.40), (sg * 1.75, -1.72, -.42), .42, .50, sk, k=.15)
    # cuirass: rib cage, two hard pectoral plates, sternum groove
    cu = S.g('cuirass', k=.04); S.ell((0, -3.1, -.30), (1.72, 1.75, .98), cu); S.ell((0, -2.1, -.28), (1.55, .72, .80), cu, k=.2)
    for sg in (-1, 1):
        S.box((sg * .84, -2.58, .40), (.80, .60, .36), .30, cu, R=E.rz(sg * -9) @ E.rx(8) @ E.ry(sg * 14), k=.05, lab=2 + (sg > 0)); S.ell((sg * .46, -3.62, .52), (.40, .34, .26), cu, k=.05, lab=4 + (sg > 0)); S.ell((sg * 1.42, -3.55, .10), (.34, .80, .50), cu, R=E.rz(sg * 10), k=.06, lab=6 + (sg > 0))
    S.cone((0, -2.0, .75), (0, -4.2, .86), .055, .055, cu, k=.05, op=1)
    # raised collar: a flared shell round the neck, lower in front, with a bronze lip
    for nm, t0, t1 in (('collar', 0., 1.), ('rim_col', .86, 1.05)):
        g = S.g(nm, k=.02); ex = .035 if nm != 'collar' else 0.
        S.econe((0, -2.25, -.30), (0, -1.02, -.36), 1.22 + ex, 1.12 + ex, .84, g); S.econe((0, -2.25, -.30), (0, -.90, -.36), 1.08 - ex, .98 - ex, .82, g, op=1)
        n = unit(A3(0, .92, .40)); S.cut(A3(0, -1.47, 0) + n * .14 * (t1 - 1), n, nm)
        if t0 > 0: S.cut(A3(0, -1.47, 0) - n * .10, -n, nm)
    # arms: bare and heavy (the left one is drawn per frame with the gauntlet)
    ar = S.g('skinR', k=.05); s0 = SHOULDER * A3(-1, 1, 1); el = A3(-2.72, -3.9, .05); y = unit(el - s0); o = unit(np.cross(y, A3(0, 0, 1))); S.cone(s0, el, .60, .48, ar)
    Rm = np.c_[o, y, np.cross(o, y)]; S.ell(s0 + y * .30 + o * .02, (.74, .86, .70), ar, R=Rm, k=.05, lab=1); S.ell(s0 + y * 1.18 + A3(.14, 0, .26), (.44, .82, .42), ar, R=Rm, k=.05, lab=2); S.ell(s0 + y * 1.12 - A3(.24, 0, .05), (.46, .86, .44), ar, R=Rm, k=.05, lab=3)
    # pauldrons: three lapped plates each, bronze lips, five horns
    for sg in (-1, 1):
        c0 = SHOULDER * A3(sg, 1, 1); ax = unit(A3(sg * .72, -.69, .06)); up = unit(A3(sg * .69, .72, 0)); dp = np.cross(ax, up); Rm = np.c_[ax, up, dp]; q = 'L' if sg > 0 else 'R'
        # lames: flared conical bands lapping down the arm like roof tiles (a strap of the cuirass closes the top)
        A0, ST, LN = -.62, .47, .64; ra = lambda j: .80 - .035 * j; rb = lambda j: 1.02 - .075 * j; at = lambda u: c0 + ax * u + up * -.03
        S.ell(at(A0 + .05), (.30, .80, .84), S.g(f'p{q}c'), R=Rm); nr = f'rim_{q}c'; S.econe(at(A0 - .03), at(A0 + .05), .83, .86, 1.04, S.g(nr), side=up, cut=True); S.cut(at(A0 + .05), ax, nr); S.cut(at(A0 - .03), -ax, nr)
        for j in range(3):
            a, b = at(A0 + ST * j), at(A0 + ST * j + LN); nm = f'p{q}{j}'; S.econe(a, b, ra(j), rb(j), 1.04, S.g(nm), side=up, cut=True); S.cut(b, ax, nm)
            m0 = A0 + ST * j + LN * .52; rm = ra(j) + (rb(j) - ra(j)) * .52; S.econe(at(m0 - .035), at(m0 + .035), rm + .012, rm + .030, 1.04, S.g(f'p{q}{j}r'), side=up, cut=True); S.cut(at(m0 + .035), ax, f'p{q}{j}r')      # a hammered ridge breaks the light
            nr = f'rim_{q}{j}'; S.econe(b - ax * .085, b + ax * .03, rb(j) * 1.02, rb(j) * 1.055, 1.04, S.g(nr), side=up, cut=True); S.cut(b + ax * .03, ax, nr); S.cut(b - ax * .085, -ax, nr)
        def Rs(u):
            j = int(np.clip((u - A0) / ST, 0, 2)); return ra(j) + (rb(j) - ra(j)) * np.clip((u - A0 - ST * j) / LN, 0, 1)
        for j, (u, L, r, a0, a1) in enumerate(((-.46, .85, .125, 96, 100), (-.12, 1.35, .155, 70, 98), (.18, 1.95, .190, 46, 92), (.46, 1.45, .165, 24, 84), (.78, 1.00, .135, 4, 74))):
            b = at(u) + up * (Rs(u) - .05) + dp * (.10 * (j % 2)); dv = lambda a: A3(sg * math.cos(math.radians(a)), math.sin(math.radians(a)), .06); dr = dv(a0); horn(S, b, dr, dv(a1), L, r, S.g(f'horn{q}{j}'))
            ex_ = unit(np.cross(dr, A3(0, 0, 1))); S.ell(b + dr * .02, (r * 1.45, r * 1.45, r * .75), S.g(f'rim_h{q}{j}'), R=np.c_[ex_, np.cross(dr, ex_), dr])
    fr = S.frame(); S.pop(); return S, fr


def _spear(k=200, x0=-1.7, y0=-1.6):
    """painted detail of the cuirass (front projection, k px per unit): the bronze spearhead relief and engraved lines -> (tex, ink) RGBA"""
    w, h = int(3.4 * k), int(2.6 * k); P = lambda q: np.stack([(np.asarray(q, float)[:, 0] - x0) * k, (y0 - np.asarray(q, float)[:, 1]) * k], -1); C, I = Cel(w, h), Cel(w, h)
    sp = spl(P([(0, -3.42), (-.25, -2.66), (-.16, -2.40), (-.07, -2.32), (-.07, -1.86), (.07, -1.86), (.07, -2.32), (.16, -2.40), (.25, -2.66)]), True, corners=(0, 2, 3, 4, 5, 6, 7), n=8)
    C.fill(sp, '#ffffff'); I.line(np.vstack([sp, sp[:1]]), .035 * k, INKC, taper=(0, 0), seed=3); I.line(P([(0, -3.32), (0, -1.92)]), .022 * k, INKC, taper=(.2, .1), seed=4)
    for sg in (-1, 1):
        for d in (0., .10): I.line(spl(P([(sg * .34, -2.16 - d), (sg * .95, -2.10 - d), (sg * 1.52, -2.36 - d)]), n=10), .020 * k, INKC, taper=(.1, .4), seed=5 + sg)
        for d in (0., .09): I.line(spl(P([(sg * .22, -3.18 - d * .6), (sg * .80, -3.16 - d), (sg * 1.40, -2.86 - d)]), n=10), .022 * k, INKC, taper=(.2, .4), seed=8 + sg)
        I.line(spl(P([(sg * 1.50, -2.62), (sg * 1.18, -2.78), (sg * .62, -2.80), (sg * .30, -2.62)]), n=10), .020 * k, INKC, taper=(.3, .3), seed=11 + sg)
    return C.rgba(), I.rgba(), x0, y0, k


FIRE_D = dict(key=(.55, .74, .32), t0=.26, t1=.80, base='#ffffff', shade='#74708a', deep='#0a0a12', gain=(1.45, 1.6, 1.9), rim='#8fa2d8', rim2='#3a4a78', cool='#1c2440', cool_amt=.3, rim_amt=.55, line='#07070c', spec='#8a96b8')
FIRE_L = dict(key=(-.10, .62, .62), t0=.16, t1=.80, base='#ffffff', shade='#70586a', deep='#200c10', gain=(1.50, 1.62, 1.36), rim='#ffd890', rim2='#ff6a1e', cool='#5a1c14', cool_amt=.5, rim_amt=1.0, line='#120608', spec='#ffe8c0')


def head_layers(yaw=.24, pitch=-.13, roll=.035, s2=2.):
    """kr.kratos head (no tattoo, no scar, no beard: they are fire) in both lights -> (dark, lit) ROI at plate scale, head polygon, points (design px)"""
    s = SH * SC * s2; cx, cy = 960., 600.; out = []
    for lt, eyes in ((FIRE_D, dict(iris='#6a5a50', iris_dk='#3a3038', white='#4a4650', pupil='#15121a')), (FIRE_L, dict(iris='#fffbe0', iris_dk='#ffd27a', white='#fff3c8', pupil='#fffbe0'))):
        mt = dict(tan='#8a4a30' if lt is FIRE_L else '#211e2c', lip_tan='#5a2820' if lt is FIRE_L else '#191622', brow_g='#1a0c0c', goatee='#1a0c0c', **eyes); old = {k: KR.MAT[k] for k in mt}; KR.MAT.update(mt)
        try: d = KR.draw(cx, cy, s, yaw, pitch, roll, f=0, era='greek', skin=0., tat=0., beard='none', expr={'glare': .85, 'calm': .15}, light=lt, body=None, scar=False, lw=1.9, grit=.15, persp=.06)
        finally: KR.MAT.update(old)
        L = np.zeros((H, W, 4), f32)
        for q in d['layers']: L = hizli.kat4(L, q)
        out.append(cv2.resize(L, (int(W / s2), int(H / s2)), interpolation=cv2.INTER_AREA))
    T = lambda P: (np.asarray(P, float) - [cx, cy]) / (SC * s2) + EYE; fx = d['fx']
    pts = dict(head=T(d['head']), eyes=np.array([T(d['pts']['eyeR']), T(d['pts']['eyeL'])]), mouth=T(d['pts']['mouth']), chin=T(d['pts']['chin']), brow=float(T(fx.P(np.array([(0., .40)]), .02))[0][1]),
               line=T(fx.P(np.array([(-.60, .34), (-.50, .54), (-.33, .66), (-.12, .72), (.10, .72), (.31, .66), (.48, .54), (.58, .34)]), .02)),
               cheek=T(fx.P(np.array([(-.64, -.12), (-.61, -.32), (-.54, -.50), (-.41, -.60), (-.27, -.74), (-.12, -.80), (0., -.81), (.12, -.80), (.27, -.74), (.41, -.60), (.54, -.50), (.61, -.32), (.64, -.12)]), .02)),
               slits=[T(fx.S([(sg * .145, -.020), (sg * .20, .028), (sg * .30, .052), (sg * .405, .030), (sg * .36, -.016), (sg * .25, -.040)], .03, True, n=6)) for sg in (-1, 1)],
               stache=T(fx.P(np.array([(-.30, -.60), (-.16, -.515), (0., -.50), (.16, -.515), (.30, -.60)]), .04)))
    ox, oy = int(EYE[0] * SC - cx / s2), int(EYE[1] * SC - cy / s2); return (out[0], ox, oy), (out[1], ox, oy), pts


def make():
    """all plates of Ares -> dict (pickled by the shot)"""
    S, fr = body(); cam = D.Cam(EYE[0] * SC, EYE[1] * SC, SB * SC, .035)
    g = D.render(S, cam, (-150, -260, int(960 * SC), int(660 * SC)), lights=((.55, .78, .30, 0), (.10, 1.25, 2.1, 1)), ao=.40)
    tex, ink, x0, y0, k = _spear(); Q = g.loc(fr); cu = g.isg('cuirass').astype(f32); T = D.decal(tex, Q[..., 0], Q[..., 1], x0, y0, k)[..., 3] * cu; I = D.decal(ink, Q[..., 0], Q[..., 1], x0, y0, k) * cu[..., None]
    def paint(m):
        def fn(col, lit, hi):
            b = D.C(m['shade']) * (1 - lit[..., None]) + D.C(m['base']) * lit[..., None]; b = b * (1 - hi[..., None]) + D.C(m['lit']) * hi[..., None]; col = col * (1 - T[..., None]) + b * T[..., None]; return col * (1 - I[..., 3:4]) + I[..., :3]
        return fn
    z = SC
    L0, L1, sil = D.two_state(g, MD, ML, (0, .30, .74), (1, .10, .62), 90, 2.2, .64, paint(MD['rim*']), paint(ML['rim*']),
                              [((.55, -.8), '#7f92cc', .55, 2.2 * z, (.4, .8, 0))], [((0, -1), '#ff8a3a', .55, 3.0 * z, (0, .8, .1)), ((0, -1), '#ffd590', .75, 1.3 * z, (0, .8, .1))], near=(1, 2.2, 5.5))
    K = D.Ink(g); K.overlaps(3.0 * z, INKC, 40, d0=.06, d1=.25, sig=1.4, corner=7.); K.silhouette(sil, 4.4 * z, INKC, 41)
    R0, R1 = K.on(L0), K.on(L1); p = K.pad; gm = np.pad(np.clip(D.rim_z(g, (1, -.25), 2.8 * z, n=(.8, .2, 0)), 0, 1) * g.isg('pL*', 'pR*', 'rim_L*', 'rim_R*', 'horn*', 'rim_h*'), p)
    top = np.pad(cv2.dilate(g.isg('pL*', 'rim_L*', 'hornL*', 'rim_hL*').astype(f32), np.ones((5, 5), np.uint8)), p)
    h0, h1_, pts = head_layers()
    f16 = lambda r: (r[0].astype(np.float16), r[1], r[2])
    return dict(body0=f16(R0), body1=f16(R1), gold=f16((gm, R0[1], R0[2])), top=f16((top, R0[1], R0[2])), head0=f16(D.crop(h0)), head1=f16(D.crop(h1_)), pts=pts, shoulder=cam.px(np.array([S_w(fr, SHOULDER)]))[0] / SC)


def S_w(fr, p): R, t, sc = fr; return t + (np.asarray(p, float) * sc) @ R.T


# ------------------------------------------------------------------------------------------------ fire
FP = ('#d8400e', '#ff8a22', '#ffd27a', '#fff3c8')


def lick(root, d0, d1, L, w, t, sd, sway=.16):
    """one tapered flame: root point, start and end direction, length, root width -> closed polygon with one hooked side"""
    n = 22; v = np.linspace(0, 1, n); d = unit(np.outer(1 - v, d0) + np.outer(v, d1)); ph = 2 * math.pi * h1(sd, 3); fr = 1.35 + .7 * h1(sd, 4)
    P = np.asarray(root, float) + np.vstack([[0, 0], np.cumsum(d[:-1] * L / (n - 1), 0)]); nn = np.c_[-d[:, 1], d[:, 0]]
    P = P + nn * (sway * L * v ** 1.5 * np.sin(2 * math.pi * (.85 * v - fr * t) + ph))[:, None]
    pr = (np.minimum(1, .72 + 1.4 * v) * (1 - v) ** .72 * (1 + .55 * np.sin(math.pi * np.clip(v * 1.35, 0, 1)))) * w * .5
    k = .22 * np.sin(2 * math.pi * (1.6 * v - 1.6 * t * fr) + ph * 1.7) * (v * (1 - v) * 4)
    T = np.gradient(P, axis=0); T /= np.hypot(T[:, 0], T[:, 1])[:, None] + 1e-9; N = np.c_[-T[:, 1], T[:, 0]]
    return np.vstack([P + N * (pr * (1 + k))[:, None], (P - N * (pr * (1 - k))[:, None])[::-1]])


SMOKE = ('#0a0a12', '#141523', '#1c2036', '#283152')


def mass(C, licks, t, amt=1., ink=1.6, ol='#5a1006', heat=1.):
    """licks = [(root, d0, d1, L, w, seed)]: one flame body in nested colours with a drawn outer contour"""
    lay = []; m = lambda a, b: np.asarray(rgb(a), float) * (1 - heat) + np.asarray(rgb(b), float) * heat; ol = m('#05050a', ol)
    for (c, kl, kw) in zip([m(a, b) for a, b in zip(SMOKE, FP)], (1., .82, .56, .27), (1., .76, .46, .20)):
        Ps = [lick(np.asarray(r, float) + np.asarray(d0, float) * L * .02, d0, d1, L * kl * amt * (1 + .10 * math.sin(2 * math.pi * (1.1 + .5 * h1(sd, 1)) * t + 9 * h1(sd, 2))), w * kw, t, sd) for r, d0, d1, L, w, sd in licks]; lay.append((c, Ps))
    for i, (c, Ps) in enumerate(lay):
        if i == 0 and ink > 0:
            for P in Ps: C.line(np.vstack([P, P[:1]]), ink * 2.6, ol, taper=(0, 0), press=.1, seed=1, tremor=.1)
        for P in Ps: C.fill(P, c)
    return lay


def flames_of(pts, X, z, t, amt=1., heat=1.):
    """Ares's hair, beard and moustache at time t.  X = design px -> screen px, z = zoom, amt 0..1 (ignition).  -> (hair Cel, beard Cel)"""
    hd = pts['head']; ch = pts['chin']; hh = 2 * SH; cx = hd[:, 0].mean(); top = hd[hd[:, 1] < pts['brow']]; top = top[np.argsort(np.arctan2(top[:, 1] - (pts['brow'] + 10), top[:, 0] - cx))]
    u = np.r_[0, np.cumsum(np.hypot(*np.diff(top, axis=0).T))]; u /= u[-1]; at = lambda q: np.array([np.interp(q, u, top[:, 0]), np.interp(q, u, top[:, 1])]); inw = np.array([cx, pts['brow'] + 6])
    H_, B_ = [], []
    # hair: sweeps up and back (he faces screen right, so back = left)
    for i, (q, a0, a1, L, w) in enumerate(((.00, 200, 150, .62, .30), (.10, 178, 128, .86, .36), (.22, 155, 112, 1.02, .42), (.36, 128, 104, 1.12, .46), (.50, 108, 100, 1.16, .48), (.63, 92, 100, 1.06, .46), (.75, 74, 98, .92, .42), (.87, 52, 88, .72, .36), (.97, 20, 74, .48, .28),
                                            (.30, 142, 96, .72, .34), (.57, 100, 86, .78, .36))):
        p = at(q); p = p + (inw - p) * .16; d = lambda a: np.array([math.cos(math.radians(a)), -math.sin(math.radians(a))]); H_.append((X(p[None])[0], d(a0), d(a1), L * hh * z, w * hh * z, 31 + i))
    F_, U_ = [], []; dv = lambda a: np.array([math.cos(math.radians(a)), -math.sin(math.radians(a))])
    for i, p in enumerate(pts['line']):                                                          # front row: short licks standing on the hairline
        a0 = np.interp(i, range(8), (168, 142, 118, 102, 92, 80, 60, 34)); F_.append((X((p + dv(a0) * -5)[None])[0], dv(a0), dv(a0 * .45 + 55), (.40 + .16 * math.sin(math.pi * i / 7.) + .07 * h1(i, 77)) * hh * z, .27 * hh * z, 131 + i))
    jaw = hd[hd[:, 1] > pts['mouth'][1] - .55 * SH]; jaw = jaw[np.argsort(-((np.arctan2(jaw[:, 1] - (pts['mouth'][1] - 20), jaw[:, 0] - cx) + math.pi / 2) % (2 * math.pi)))]      # left sideburn -> chin -> right
    uj = np.r_[0, np.cumsum(np.hypot(*np.diff(jaw, axis=0).T))]; uj /= uj[-1]; aj = lambda q: np.array([np.interp(q, uj, jaw[:, 0]), np.interp(q, uj, jaw[:, 1])]); tip = ch + [6., .60 * hh]
    for i, (q, L, w, ou) in enumerate(((.03, .42, .17, .34), (.16, .50, .22, .34), (.29, .56, .25, .24), (.41, .62, .27, .10), (.50, .70, .28, .0), (.59, .62, .27, .10), (.71, .56, .25, .24), (.84, .50, .22, .34), (.97, .42, .17, .34))):
        p = aj(q); p = p + (pts['mouth'] - p) * .08; dn = unit(tip + [0, .1 * hh] - p); sd_ = np.sign(p[0] - ch[0]); s_ = unit(np.array([sd_ * ou * 1.4, 1.])); B_.append((X(p[None])[0], s_, unit(dn + [0, .35]), L * hh * z, w * hh * z, 61 + i))
    ck = pts['cheek']
    for i in (0, 12, 2, 10, 4, 8, 5, 7, 6):                                                      # the upper row: long licks from the sideburns, the cheek line and under the lip
        e = abs(i - 6) / 6.; p = ck[i]; dn = unit(np.array([ch[0] - p[0], 0.]) * .42 + [0, 60. + 60 * e]); U_.append((X((p + [0, -4])[None])[0], dn, unit(np.array([(ch[0] - p[0]) * .75, 60.])), (.40 + .06 * math.sin(i * 2.3)) * hh * z, (.125 + .035 * (1 - e)) * hh * z, 91 + i))
    m = pts['stache']; M_ = []
    for i, (a, b_, sg) in enumerate(((2, 0, -1), (2, 4, 1))): M_.append((X((m[a] + [sg * 3, -1])[None])[0], np.array([sg * .97, .10]), np.array([sg * .30, .95]), .30 * hh * z, .090 * hh * z, 81 + i))
    Ch, Cb = Cel(), Cel(); ab = .75 + .25 * amt
    mass(Ch, H_, t, amt, 1.5 * z, heat=heat); mass(Ch, F_, t + .21, amt, 1.1 * z, ol='#a83208', heat=heat)
    mass(Cb, B_, t + .37, ab, 1.4 * z, heat=heat); mass(Cb, U_, t + .55, ab, 1.0 * z, ol='#b83a08', heat=heat); mass(Cb, M_, t + .1, 1., 1.0 * z, ol='#8a2408', heat=heat)
    return Ch, Cb
