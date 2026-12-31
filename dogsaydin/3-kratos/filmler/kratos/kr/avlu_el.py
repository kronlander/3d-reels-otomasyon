"""k10: ARES'S GAUNTLET holding little DEIMOS, sculpted together in one scene (kr.avlu_sdf) so the fingers really
close round the boy.  Ares faces us, so the arm on the right of the picture is his LEFT: palm up, fingers toward screen right and
curling up, the thumb on the far side, rising behind the boy's back.  Deimos (about 5) sits in the palm, legs over the near edge, one
hand clutching the giant ring finger, the other reaching down to his brother.  His head is kr.cocuk_yuz.KidHead, the same as in k11.

Scene unit = 100 design px; camera origin = the hand point HD on screen."""
import math
import numpy as np, cv2
from motor import el3b as E, hizli
from motor.paint import rgb
from motor.ink import Cel, spl
from kr import avlu_sdf as D
from kr import cocuk_yuz as Y

f32 = np.float32
unit = E.unit
RIG = E.build()
KIDRIG = E.build(seg=dict(index=(.36, .235, .19), middle=(.39, .255, .20), ring=(.37, .245, .19), little=(.30, .20, .165)),
                 rad=dict(index=(.132, .120, .108, .092), middle=(.135, .122, .110, .093), ring=(.126, .114, .103, .088), little=(.112, .102, .092, .080)),
                 thumb=dict(cmc=(.220, .115, .035), seg=(.34, .27, .235), rad=(.150, .134, .120, .100), rest=(48., 24., -60.)))


def _ik(s, t, l1, l2, pole):
    """2-bone reach in 3-D: -> elbow, end (clamped).  pole = direction the elbow points to"""
    s, t = np.asarray(s, float), np.asarray(t, float); d = t - s; L = np.linalg.norm(d); u = d / (L + 1e-9); L2 = min(L, (l1 + l2) * .995); e = s + u * L2
    a = (l1 * l1 - l2 * l2 + L2 * L2) / (2 * L2); h = math.sqrt(max(0., l1 * l1 - a * a)); p = np.asarray(pole, float); p = unit(p - u * (p @ u)); return s + u * a + p * h, e


# ------------------------------------------------------------------------------------------------ the gauntlet
def gauntlet(S, h, M, pos, sc, pre='g'):
    """black-bronze plated gauntlet over the joints of an el3b hand h (built with Rw = I, pos = 0): jointed finger plates that overlap like
    scales, bronze knuckle studs, a plated back of the hand, a dark leather palm"""
    A = np.asarray(M, float); P = lambda p: np.asarray(pos, float) + A @ np.asarray(p, float) * sc; B = h.B; J = h.J
    pm = B['palm']; g0 = S.g(pre + '_palm', k=.03)
    S.hand(h, M, pos, sc * 1.0, {0: g0})
    R_ = np.c_[A[:, 0], A[:, 1], A[:, 2]]; g = S.g(pre + '_back')                                  # a plate over the back of the hand, wrapped round its
    S.box(P((-.035, .44, -.075)), (.385 * sc, .385 * sc, .150 * sc), .12 * sc, g, R=R_); S.cut(P((0, 0, .035)), A[:, 2] + .15 * A[:, 0], g_name(S, g))   # little-finger edge
    for i, y in enumerate((.43, .53)):                                                       # bronze bands across it
        g = S.g(f'{pre}_rimb{i}'); S.box(P((-.035, .44, -.075)), (.405 * sc, .42 * sc, .168 * sc), .13 * sc, g, R=R_); S.cut(P((0, 0, .050)), A[:, 2] + .15 * A[:, 0], g_name(S, g))
        S.cut(P((0, y + .020, 0)), A[:, 1], g_name(S, g)); S.cut(P((0, y - .020, 0)), -A[:, 1], g_name(S, g))
    g = S.g(pre + '_cuff'); S.econe(P((0, .10, -.01)), P((0, -.42, -.01)), .285 * sc, .390 * sc, .82, g, side=A[:, 0]); S.cut(P((0, -.40, 0)), -A[:, 1], g_name(S, g))   # flared cuff + lip
    g = S.g(pre + '_rimc'); S.econe(P((0, -.33, -.01)), P((0, -.45, -.01)), .390 * sc, .415 * sc, .82, g, side=A[:, 0], cut=True); S.cut(P((0, -.44, 0)), -A[:, 1], g_name(S, g))
    for fi, n in enumerate(E.FINGERS):
        r = B['rad'][n]; L = B['seg'][n]
        for j in range(3):
            o, R = J[f'{n}{j}']; e = J[f'{n}{j + 1}'][0] if j < 2 else J[n + '_tip'][0]; y = R[:, 1]; dz = -R[:, 2]
            g = S.g(f'{pre}_f{fi}{j}'); r0 = r[j] * (1.30 if j == 0 else 1.22); r1 = r[j + 1] * (1.30 if j < 2 else .92)
            a = o - y * r[j] * (.10 if j else .35); b = e - y * r[j + 1] * (.10 if j < 2 else .10)
            S.econe(P(a), P(b), r0 * sc, r1 * sc, .95, g, side=A @ R[:, 0], cut=True)
            if j < 2:                                                                              # a raised rim at the far end of each plate
                gr = S.g(f'{pre}_rim{fi}{j}'); S.econe(P(b - y * r[j + 1] * .34), P(b + y * .012), r1 * 1.10 * sc, r1 * 1.08 * sc, .95, gr, side=A @ R[:, 0], cut=True); S.cut(P(b + y * .03), A @ y, g_name(S, gr))
        for j, (sz) in ((0, .80), (1, .66)):                                                        # bronze studs on the knuckles
            o, R = J[f'{n}{j}']; g = S.g(f'{pre}_stud{fi}{j}'); c = o - R[:, 2] * r[j] * 1.22 + R[:, 1] * (.0 if j == 0 else -.01)
            S.ell(P(c), (r[j] * sz * sc, r[j] * sz * .95 * sc, r[j] * .52 * sc), g, R=np.c_[A @ R[:, 0], A @ R[:, 1], A @ R[:, 2]])
    rt = B['thumb']['rad']
    for j in range(1, 3):
        o, R = J[f'thumb{j}']; e = J[f'thumb{j + 1}'][0] if j < 2 else J['thumb_tip'][0]; y = R[:, 1]; g = S.g(f'{pre}_t{j}')
        S.econe(P(o - y * rt[j] * .3), P(e - y * rt[j + 1] * .1), rt[j] * 1.32 * sc, rt[j + 1] * (1.28 if j < 2 else .95) * sc, .95, g, side=A @ R[:, 0], cut=True)
        g = S.g(f'{pre}_studt{j}'); S.ell(P(o - R[:, 2] * rt[j] * 1.25), (rt[j] * .75 * sc, rt[j] * .7 * sc, rt[j] * .5 * sc), g, R=np.c_[A @ R[:, 0], A @ R[:, 1], A @ R[:, 2]])
    o0, T0 = J['thumb0']; o1, _ = J['thumb1']; g = S.g(pre + '_t0'); S.cone(P(o0 + T0[:, 1] * .10), P(o1), rt[0] * 1.15 * sc, rt[1] * 1.25 * sc, g)
    return P


def bracer(S, W_, E_, w0, w1, side, pre='b'):
    """black-bronze bracer from the wrist W_ to the elbow E_: a tapered sleeve, two raised ridges, bronze bands"""
    W_, E_ = np.asarray(W_, float), np.asarray(E_, float); y = unit(E_ - W_); L = np.linalg.norm(E_ - W_); g = S.g(pre + '_sleeve'); at = lambda q: W_ + y * L * q
    prof = lambda q: np.interp(q, [0, .15, .45, .70, 1.], [w0, w0 * 1.02, w0 * .55 + w1 * .50, w1 * 1.03, w1 * .90]); qs = np.linspace(0, 1, 7)
    for i in range(6): S.econe(at(qs[i]), at(qs[i + 1]), prof(qs[i]), prof(qs[i + 1]), .92, g, side=side, cut=(i == 0), k=.05 * (i > 0))
    for i, q in enumerate((.36, .64)):
        S.econe(at(q - .035), at(q + .035), prof(q) * 1.10, prof(q) * 1.10, .92, S.g(f'{pre}_ridge{i}'), side=side, cut=True)
        S.cut(at(q + .035), y, f'{pre}_ridge{i}')
    for i, (q, k_) in enumerate(((.93, 1.09),)):
        r = prof(q) * k_
        g = S.g(f'{pre}_band{i}'); S.econe(at(q - .035), at(q + .055), r, r, .92, g, side=side, cut=True); S.cut(at(q + .055), y, g_name(S, g))


def g_name(S, g): return next(n for n, i in S.names.items() if i == g)


# ------------------------------------------------------------------------------------------------ Deimos's body
U = .42                                                    # his unit (scene units): head radius = 1.22 U


def kid_hand(S, w, d, palm, right, sz, pose, name, parent=None):
    """a child's hand at wrist w: fingers along d, palm facing `palm`; right = his right hand; sz = wrist-to-fingertip length (scene units).
    -> (hand -> scene matrix, scale, el3b hand)"""
    d = unit(np.asarray(d, float)); z = np.asarray(palm, float); z = unit(z - d * (z @ d)); x = np.cross(d, z) * (1 if right else -1); M = np.c_[x, d, z]
    h = E.Hand(KIDRIG, pose, np.eye(3), (0, 0, 0)); sc = sz / 1.78; ids = {}
    ids[0] = S.g(name, parent, k=.02)
    for i in range(1, 6): ids[i] = S.g(f'{name}{i}', name, k=.05 * sc)
    S.hand(h, M, w, sc, ids); return M, sc, h


REACH = E.pose(index=(4, 10, 6, 7), middle=(2, 8, 5, 1), ring=(4, 11, 7, -5), little=(8, 14, 9, -13), thumb=(-16, -6, 2, 4, 0), cup=.15)
CLUTCH = E.pose(index=(58, 48, 30, 3), middle=(62, 50, 30, 0), ring=(64, 52, 32, -3), little=(66, 54, 34, -6), thumb=(14, 26, 24, 26, 10), cup=.7)


def deimos(S, seat, neck, reach, clutch, swing=0., lean=0.):
    """his body in the scene: seat (hips), neck (base of the neck), reach / clutch = where the wrists go (scene coordinates).
    Groups: 'k_tunic', 'k_*' skin."""
    u = U; seat, N = np.asarray(seat, float), np.asarray(neck, float); up = unit(N - seat); T = np.linalg.norm(N - seat)
    fw = np.array([0, 0, 1.]); fw = unit(fw - up * (fw @ up)); rt = np.cross(up, fw); at = lambda x, y, z=0.: seat + rt * x * u + up * y * u + fw * z * u
    H_ = T / u                                                 # torso height in u
    skn = S.g('k_skin', k=.02)
    S.cone(at(0, H_ - .35, -.02), at(.0, H_ + .55, .10), .40 * u, .36 * u, skn)                                  # neck
    tun = S.g('k_tunic', k=.02)
    S.ell(at(0, .15, 0), (.74 * u, .62 * u, .62 * u), tun, R=np.c_[rt, up, fw])
    S.ell(at(0, .72 * H_, .02), (.80 * u, .85 * u, .56 * u), tun, R=np.c_[rt, up, fw], k=.22 * u)
    sh = {}
    for sg in (-1, 1):
        sh[sg] = at(sg * .86, H_ - .30, -.02); S.cone(at(sg * .25, H_ - .16, -.04), sh[sg], .27 * u, .33 * u, tun, k=.12 * u)
    S.ripple('k_tunic', at(.05, .9, .5), rt + up * .25, 5.2 / u, .055 * u, 1.05 * u, phase=.4, v=up, bend=.25)
    # legs: thighs come toward us over the edge of the palm, knees bent, the shins hang and kick a little
    ft = {}
    for sg, ph in ((-1, 0.), (1, 1.9)):
        sw = math.sin(swing * 2.4 + ph); hp = at(sg * .36, .02, .1); kn = seat + np.array([sg * (.50 + .05 * sw) + .10, -.12, 1.42]) * u; an = kn + np.array([(-.06 * sg + .16 * sw), -1.18, -.10 + .12 * math.sin(swing * 2.4 + ph + 1.)]) * u
        g = S.g(f'k_leg{sg}', k=.02); S.chain([hp, kn], [.40 * u, .31 * u], g, k=.02); S.chain([kn, kn * .55 + an * .45 + fw * -.04 * u, an], [.30 * u, .29 * u, .19 * u], g, k=.06 * u)
        S.ell(kn + fw * .03 * u, (.31 * u, .31 * u, .27 * u), g, k=.05 * u)
        toe = an + np.array([sg * .14, -.42, .34]) * u; S.cone(an + np.array([0, -.10, -.06]) * u, toe, .19 * u, .16 * u, g, k=.08 * u)           # a hanging foot
        for q in range(4): S.ell(toe + np.array([(-.13 + .10 * q) * sg, -.09 - .015 * abs(q - 1), .07]) * u, (.062 * u, .085 * u, .075 * u), g, k=.02 * u)
        # the tunic over the thigh, to just above the knee
        k_ = hp * .22 + kn * .78; S.cone(hp, k_, .56 * u, .47 * u, tun, k=.20 * u); ft[sg] = an
        ty = unit(k_ - hp); tx = unit(np.cross(ty, fw + up * .4)); tz = np.cross(tx, ty)                               # torn hem: ragged V notches of different depth
        for q, (a_, dp, wd) in enumerate(((-.9, .42, .085), (-.25, .24, .075), (.35, .55, .095), (1.05, .28, .08))):
            c_ = k_ + ty * .16 * u + (tx * math.sin(a_ + .3 * sg) * .47 + tz * math.cos(a_ + .3 * sg) * .47) * u; S.ell(c_, (wd * u, dp * u, .20 * u), tun, R=np.c_[tx, ty, tz], op=1, k=.01)
        S.ripple('k_tunic', (hp + k_) / 2 + up * .3 * u, np.array([1., .1, .0]), 6. / u, .045 * u, .85 * u, phase=.8 * sg, v=fw, bend=.2)
    # arms.  sg -1 = his right (screen left) reaches down to his brother; +1 = his left clutches the giant finger
    out = {}
    for sg, tg, pole, nm in ((-1, reach, (-.5, .5, -.4), 'R'), (1, clutch, (.5, -.7, .3), 'L')):
        el, w = _ik(sh[sg], tg, 1.20 * u, 1.15 * u, pole); g = S.g(f'k_arm{nm}', k=.03)
        S.chain([sh[sg], sh[sg] * .5 + el * .5, el], [.27 * u, .265 * u, .21 * u], g, k=.05 * u); S.chain([el, el * .6 + w * .4, w], [.215 * u, .225 * u, .155 * u], g, k=.05 * u)
        s1 = sh[sg]; ue = unit(el - s1); gs = S.g(f'k_slv{nm}', 'k_tunic', k=.10 * u)                                                                # short wide sleeve, joined to the tunic
        S.econe(s1 - ue * .10 * u, s1 + ue * .60 * u, .36 * u, .47 * u, .92, gs, side=np.cross(ue, fw) + 1e-3, k=.02); S.cut(s1 + ue * .60 * u, ue, f'k_slv{nm}')
        if sg < 0:
            sx = unit(np.cross(ue, fw)); sz = np.cross(sx, ue)
            for a_, dp in ((-.55, .40), (.10, .22), (.65, .34)): S.ell(s1 + ue * .62 * u + (sx * math.sin(a_) + sz * math.cos(a_)) * .44 * u, (.105 * u, dp * u, .18 * u), gs, R=np.c_[sx, ue, sz], op=1, k=.01)
        S.ripple(f'k_slv{nm}', s1 + ue * .35 * u, np.cross(ue, fw) + 1e-3, 6.5 / u, .035 * u, .7 * u, phase=1.1)
        out[nm] = (el, w)
    return dict(sh=sh, arm=out, up=up, fw=fw, rt=rt, at=at, foot=ft, head=at(.0, H_ + 1.12, .18))


# ------------------------------------------------------------------------------------------------ Deimos's face (k11's head, frightened)
def _eye(C, hd, sg, p, pal, k, seed, big=1.10):
    """kr.cocuk_yuz.eye with the lids wide open and a smaller iris (white all round it): fear"""
    op, sad = p['op'], p['sad']; x0, y0, w, h = .355, -.10, .205 * big, .175 * big * 1.10
    E_ = lambda L: [(sg * (x0 + u_ * w), y0 + v * h) for u_, v in L]
    us = np.array([-1.0, -.60, -.02, .58, 1.0]); upv = np.array([.10, .84, 1.0, .74, .02]) * op + np.array([.02, -.3, -.42, -.3, .1]) * (1 - op); lov = np.array([.04, -.66, -.86, -.62, .10])
    U_ = hd.S(E_(zip(us, upv)), .012, n=8); Lo = hd.S(E_(zip(us, lov)), .012, n=8); Ep = np.vstack([U_, Lo[::-1]]); C.fill(Ep, pal['white']); C.clip(Ep)
    c = hd.P([(sg * x0 + p['gx'], y0 - .02 + p['gy'])], .02)[0]; R = .128 * big * hd.s; a = np.linspace(0, 2 * math.pi, 40)[:-1]; ca, sa = np.cos(a), np.sin(a)
    C.fill(np.c_[c[0] + R * ca, c[1] + R * 1.05 * sa], pal['iris']); C.fill(np.c_[c[0] + R * .74 * ca, c[1] + R * .32 + R * .52 * sa], pal['iris2'], .9); C.fill(np.c_[c[0] + R * .50 * ca, c[1] + R * .52 * sa], pal['pupil'])
    C.fill(np.vstack([U_ - [0, 30 * k], (U_ + [0, .26 * h * hd.s])[::-1]]), pal['white_sh'], .5)
    C.fill(np.c_[c[0] + R * .34 + R * .34 * ca, c[1] - R * .36 + R * .32 * sa], '#fffaf0'); C.fill(np.c_[c[0] - R * .42 + R * .15 * ca, c[1] + R * .44 + R * .14 * sa], '#fffaf0', .9)
    if p['tear'] > 0:                                                             # water standing on the lower lid
        q = Lo[int(len(Lo) * .15):int(len(Lo) * .9)]; C.line(q - [0, 3.0 * k], 7.5 * k, '#e8f4ff', taper=(.3, .3), seed=seed + 31, alpha=.85 * p['tear'])
    C.unclip()
    C.line(U_, 9.0 * k, pal['line'], taper=(.18, .10), press=.2, seed=seed + sg); C.line(Lo[int(len(Lo) * .15):], 3.2 * k, pal['crease'], taper=(.4, .3), press=.3, seed=seed + 4 + sg)
    q = U_[-1]; d = U_[-1] - U_[-4]; d = d / (np.hypot(*d) + 1e-6); C.line(np.array([q - d * 6 * k, q + d * 13 * k + [0, -3 * k]]), 5 * k, pal['line'], taper=(.1, .9), seed=seed + 7 + sg)
    C.line(hd.S(E_([(-.60, 1.22), (-.05, 1.38), (.70, 1.02)]), .02, n=8), 2.6 * k, pal['crease'], taper=(.5, .5), seed=seed + 9 + sg, alpha=.7)
    return Lo


def boy_face(hd, ex, L, pal=None, f=0, seed=20, ink=1.):
    """k11's Deimos (same head, skin, stubble and birthmark functions) with a frightened, calling face.
    ex: op, sad, gx, gy, mo (mouth open 0..1), tear 0..1  -> (back layer: ears, face layer)"""
    from motor.kit import outline, contours
    from kr import bebek_ciz as BB
    from motor import W, H
    pal = pal or Y.PAL_D; k = hd.k * ink; Bk, Fe, near = Cel(), Cel(), False
    for sg in (-1, 1):
        cz = (hd.R @ np.array([sg * .97, -.1, -.05]))[2]
        if cz > .32: near = True; BB.ear(Fe, hd, sg, pal, k, sg * L[0] > 0, seed + 40 + sg)
        else: BB.ear(Bk, hd, sg, pal, k, sg * L[0] > 0, seed + 40 + sg)
    x0, y0, col, A, ask, Q = hd.shade_local(L, pal, seed, t_sh=.16, t_li=.985); hh, ww = A.shape
    st = Y.stubble(Q); gy_, gx_ = np.gradient(st); fw = np.abs(gx_) + np.abs(gy_) + 1e-4; a = np.clip(st / fw + .5, 0, 1)[..., None] * .9; col = col * (1 - a) + col * np.asarray(pal['stub'], f32) * a
    v = Y.birthmark(hd, Q, seed + 5, 1.); gy_, gx_ = np.gradient(v); fw = np.abs(gx_) + np.abs(gy_) + 1e-4; so = np.clip((v + .010) / (.018 + 2 * fw), 0, 1)
    am = (so * .94 * (Q[..., 2] > -.6))[..., None]; mc = rgb('#6a0f1c') * (1 - ask[..., None]) + rgb('#b01a2a') * ask[..., None]; col = col * (1 - am) + mc * am
    face = np.zeros((H, W, 4), f32); face[y0:y0 + hh, x0:x0 + ww, :3] = col * A[..., None]; face[y0:y0 + hh, x0:x0 + ww, 3] = A
    Ct = max(contours(A, min_len=40), key=len) + [x0, y0]; X0, Y0, X1, Y1 = hd.roi(.55); C = Cel(X1 - X0, Y1 - Y0, X0, Y0); C.clip(Ct)
    sad, mo = ex['sad'], ex['mo']
    lows = {sg: _eye(C, hd, sg, ex, pal, k, seed + 80) for sg in (-1, 1)}
    for sg in (-1, 1):                                                            # brows pulled up in the middle
        P = hd.S(BB.mirx([(.10, .30 + .10 * sad), (.27, .34 + .03 * sad), (.48, .27 - .06 * sad)], sg), .03, n=10); C.line(P, .062 * hd.s, pal['brow'], taper=(.12, .8), press=.18, seed=seed + 90 + sg, tremor=.15, tmin=.25)
        if sad > .3: C.line(hd.S([(sg * .055, .40), (sg * .045, .30), (sg * .075, .21)], .03, n=6), 2.6 * k, pal['crease'], taper=(.4, .5), seed=seed + 97 + sg, alpha=.7)
    Y.nose(C, hd, pal, k * 1.15, seed + 100)
    w, cy = .105 + .055 * mo, -.655; dn = .05 + .030 * mo                           # the mouth: corners pulled down, open: he is calling
    up = hd.S([(-w, cy - dn), (-w * .55, cy + .010 + .015 * mo), (0, cy + .026 + .022 * mo), (w * .55, cy + .010 + .015 * mo), (w, cy - dn)], .02)
    if mo > .05:
        lo = hd.S([(-w, cy - dn), (-w * .72, cy - .045 - .115 * mo), (0, cy - .055 - .165 * mo), (w * .72, cy - .045 - .115 * mo), (w, cy - dn)], .02); Mo = np.vstack([up, lo[::-1]]); C.fill(Mo, '#34090f'); C.clip(Mo)
        C.fill(hd.S([(-w * .75, cy - .15 * mo), (0, cy - .075 * mo), (w * .75, cy - .15 * mo), (0, cy - .26 * mo)], .02, True), '#b8505a'); C.fill(np.vstack([up, (up + [0, .040 * mo * hd.s])[::-1]]), '#f4ead8'); C.unclip()
        C.line(lo, 3.4 * k, pal['line'], taper=(.3, .3), seed=seed + 2)
    C.line(up, 4.2 * k, pal['line'], taper=(.25, .25), press=.25, seed=seed + 111)
    if ex['tear'] > 0:                                                            # one bright tear track on each cheek
        for sg in (-1, 1):
            e = ex['tear']; q = hd.S([(sg * .43, -.27), (sg * .475, -.27 - .16 * e), (sg * .455, -.27 - .36 * e)], .02, n=8)
            C.line(q, .040 * hd.s, '#bcd8f4', taper=(.5, .1), press=.1, seed=seed + 60 + sg, alpha=.8); C.line(q + [-.007 * hd.s, 0], .015 * hd.s, '#ffffff', taper=(.4, .2), seed=seed + 62 + sg)
    C.unclip(); outline(C, Ct, 6.0 * k, pal['line'], seed + 120, tremor=.25)
    lay = C.layer(); face = hizli.kat4(face, lay)
    if near: le = Fe.layer(); face = hizli.kat4(face, le)
    return Bk.layer(), face


# ------------------------------------------------------------------------------------------------ the whole centre of the picture
MATS = {'*': dict(shade='#17131d', base='#2d2733', lit='#5b5163'), 'g_palm': dict(shade='#130d12', base='#2a1e22', lit='#4a3638'),
        'g_stud*': dict(shade='#4a3018', base='#b5813a', lit='#ffd590'), 'g_rim*': dict(shade='#3c2817', base='#96692f', lit='#e8b464'), 'b_band*': dict(shade='#4a3018', base='#b5813a', lit='#ffd590'),
        'a_*': dict(shade='#3c1a1a', base='#8a4a30', lit='#d07a42'),
        'k_*': dict(shade='#84462f', base='#c98a5e', lit='#eeb684'), 'k_tunic': dict(shade='#8580a4', base='#e6d8bc', lit='#fff6e4'), 'k_slv*': dict(shade='#8580a4', base='#e6d8bc', lit='#fff6e4')}
INKC = '#0c0910'


def M_left(y, z):
    """hand matrix of a LEFT hand: fingers along y, palm facing z"""
    z = unit(np.array(z, float)); y = np.array(y, float); y = unit(y - z * (y @ z)); return np.c_[-np.cross(y, z), y, z]


def centre(Gs, s, shoulder, look, rise, t, reachto=None, grip=0.):
    """build the scene: Gs = screen px of the hand point, s = px per scene unit, shoulder = screen px of Ares's shoulder joint.
    -> (scene, cam, dict of points)"""
    ps = dict(index=(34, 58, 40, 2), middle=(30, 58, 40, 0), ring=(26, 56, 42, -2), little=(20, 54, 44, -5), thumb=(-10, 8, 34, 44, 0), wrist=(0, 0), cup=.5)
    b = .8 * math.sin(t * 2.1)
    for i, n in enumerate(E.FINGERS): q = ps[n]; ps[n] = (q[0] + 5 * grip + b, q[1] + 6 * grip + b * .7, q[2] + 3 * grip, q[3])
    h = E.Hand(RIG, E.pose(**ps), np.eye(3), (0, 0, 0)); M = M_left((.93, .27, .16), (-.18, .9, .42)); S = D.Scene(); cam = D.Cam(Gs[0], Gs[1], s, .04)
    pos = np.array([-1.36, -.56, -.10]); sc = 1.75; P = gauntlet(S, h, M, pos, sc)
    Wr = P((0, -.06, 0)); Sh = cam.at(shoulder, -2.4); El, _ = _ik(Sh, Wr, 2.45, 2.02, (.42, -.86, .20))
    side = M[:, 0]; bracer(S, Wr, El, .40, .56, side)
    y = unit(El - Sh); g = S.g('a_up', k=.05)                                                    # heavy bare upper arm: biceps, triceps, brachialis
    S.cone(Sh, El, .66, .50, g); up_ = np.array([0, .8, .6]); up_ = unit(up_ - y * (up_ @ y)); L_ = np.linalg.norm(El - Sh)
    S.ell(Sh + y * L_ * .52 + up_ * .26, (.50, .92, .46), g, R=np.c_[np.cross(y, up_), y, up_], k=.06, lab=2); S.ell(Sh + y * L_ * .45 - up_ * .30, (.54, 1.05, .42), g, R=np.c_[np.cross(y, up_), y, up_], k=.06, lab=3)
    S.ell(Sh + y * .25 + up_ * .05, (.86, .92, .80), g, R=np.c_[np.cross(y, up_), y, up_], k=.05, lab=4)
    seat = np.array([.02, -.10, .10]); neck = np.array([-.40 - .06 * look, .43 - .06 * look + .02 * math.sin(t * 2.6), .68 + .08 * look])
    reach = np.array([-.92 + .02 * math.sin(t * 3.1), -.80 - .16 * look + .025 * math.sin(t * 4.3), 1.02 + .06 * look]) if reachto is None else reachto
    Lt = P(h.J['little2'][0]); B = deimos(S, seat, neck, reach, Lt + np.array([-.13, .16, .20]), t * 1.3)
    e, w = B['arm']['R']; d = unit(unit(w - e) + np.array([-.02, -.55, .0])); MR, sr, hr = kid_hand(S, w, d, (.12, .15, 1.), True, 1.18 * U, E.tremble(REACH, int(t * 12) % 7, .5), 'k_hR', 'k_armR')
    tip = w + MR @ hr.J['middle_tip'][0] * sr
    e, w = B['arm']['L']; kid_hand(S, w, (.75, .10, .10), (.05, -.75, -.65), False, 1.02 * U, CLUTCH, 'k_hL', 'k_armL')
    return S, cam, dict(B=B, tip=tip, elbow=El, wrist=Wr, sh=Sh, hand=w)


def rims(g, col, lst):
    """lst: (screen direction to the light (y down), colour, amount, width px, camera direction or None)"""
    for d, c, amt, w, n in lst:
        if amt > .01: col = D.mixin(col, c, D.rim_z(g, d, w, n=n) * min(1., amt))
    return col


def draw(S, cam, light, rim_l, mats=MATS, clip=(0, 0, 1920, 1080), lw=3., area=26, dark=0., ld=(.3, -1.), lit2=.72, sig=1.2):
    """trace, cel-shade and ink a scene -> (roi (rgba, ox, oy), G)"""
    g = D.render(S, cam, clip, lights=(tuple(light) + (0,),), ao=.16); Ns = D.blur_in(g.N, g.mask, sig)
    lit, v = D.tone(g, 0, .16, sig, area, Ns=Ns, ao=.70); hi = D.clean(g.soft(v - lit2) * lit, g.mask, area)
    col = D.table(g, mats, 'shade') * (1 - lit[..., None]) + D.table(g, mats, 'base') * lit[..., None]; col = col * (1 - hi[..., None]) + D.table(g, mats, 'lit') * hi[..., None]
    col = rims(g, col, rim_l); Ly, sil = D.fill_layer(g, col, sig=.9); ink = D.Ink(g); ink.overlaps(lw * .95, INKC, d0=.035, d1=.12, sig=1.0, corner=5.); ink.silhouette(sil, lw * 1.25, INKC, Ld=ld, thin=.45)
    return ink, Ly, g


RIGHT = ('a_', 'b_')


def picture(Gs, s, shoulder, look, rise, t, rA, rB, f=0, grip=0.):
    """the finished centre for one frame -> dict(arm = Ares's bare upper arm and bracer (behind the wall and pauldron), front = gauntlet and boy,
    ears, face = head layers, tip = screen point of the reaching fingertip, g)"""
    S, cam, P = centre(Gs, s, shoulder, look, rise, t, grip=grip); z = s / 100.; w = .8 + 1.5 * z
    rl = [((0, -1), '#aab6ee', .60, 1.7 * z, (0, 1, .2)), ((-.9, -.6), '#ff7a2a', .85 * rA, 2.4 * z, (-.6, .7, 0)), ((-.9, -.6), '#ffd08a', .85 * rA, 1.1 * z, (-.6, .7, 0)), ((1, -.35), '#ffe9b0', .95 * rB, 1.7 * z, (.8, .3, 0))]
    # the arm leaves the shaft of light: before Ares burns it belongs to the dark shape
    mx = lambda a, b, k: '#%02x%02x%02x' % tuple(int(round(np.clip(u * (1 - k) + v * k, 0, 1) * 255)) for u, v in zip(rgb(a), rgb(b)))
    mt = {k: dict(v) for k, v in MATS.items()}; gen = MATS.get('b_*', MATS['*']); src = {'a_*': (MATS.get('a_*', MATS['*']), dict(shade='#0f0e18', base='#1f1c2a', lit='#3a3c58')), 'b_*': (gen, dict(shade='#0b0c16', base='#171a2a', lit='#333c5a'))}
    for n, (hot, cold) in src.items(): mt[n] = {q: mx(cold[q], hot[q], rA) for q in ('shade', 'base', 'lit')}
    ink, Ly, g = draw(S, cam, (.15, .72, .68), rl, mats=mt, lw=w, area=int(14 * z * z)); roi = ink.on(Ly)
    am = cv2.GaussianBlur((g.isg('a_*', 'b_*')).astype(f32), (0, 0), .7); p = ink.pad; am = np.pad(cv2.dilate(am, np.ones((5, 5), np.uint8)), p)
    fm = np.pad(cv2.dilate((g.mask & ~g.isg('a_*', 'b_*')).astype(f32), np.ones((7, 7), np.uint8)), p); front = roi[0] * fm[..., None]
    hp = cam.px(P['B']['head']); lk = look
    hd = Y.KidHead(hp[0], hp[1], s * U * 1.22, .30 * (1 - lk) - .24 * lk, .25 * (1 - lk) - .20 * lk, .08 * (1 - lk) - .14 * lk + .015 * math.sin(t * 2.6))
    bk, fc = boy_face(hd, dict(op=1., sad=.45 + .55 * lk, gx=-.012 * lk + .02 * (1 - lk), gy=.03 * (1 - lk) - .05 * lk, mo=.12 + (.62 + .10 * math.sin(t * 9)) * lk, tear=min(1., .25 + max(0., lk) * .5 + .35 * rA) * lk),
                      (.05, .62, .78), f=f, ink=1.15 + .1 / z)
    return dict(all=roi, front=(front, roi[1], roi[2]), ears=bk, face=fc, tip=cam.px(P['tip']), head=hp, g=g, cam=cam, P=P)
