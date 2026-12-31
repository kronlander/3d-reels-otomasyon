"""k10 gods, colossal behind the yard wall (seen from the chest up), drawn as cel shapes lit by their own light.

ARES (screen left): black-bronze plate (ridged breastplate, gorget, round spiked pauldrons over real shoulders, banded arms, gauntlets),
a red cloak behind, a hard dark face with a heavy brow shelf and white-yellow burning eye slits; his hair and beard are real fire
(the shot runs motor.fx_fire.flames along the returned `crown` and `jaw` polylines).  His right arm (screen right) is held forward,
the gauntlet cupped palm-up with little Deimos sitting in it (hand_cup).
ATHENA (screen right): a tall woman in a draped peplos (shoulder brooches, folds), a gold scale aegis on the shoulders with a small
gorgon boss, a crested Corinthian helmet with the face visible in cool shadow inside the T-opening, a spear upright in her right hand,
a round shield with a bronze rim on her left arm.

Local units: 1 = head height, origin = sternum, x right, y UP.  X maps local -> screen px; s = px per unit (screen).
reveal r (0..1): 0 = near-black shapes with a faint moon edge, 1 = lit planes from their own fire / gold light.
    ares(f, X, s, rA, rB, wrist)  -> (Cel, pts)    wrist = local point the forearm ends at (to the cupped hand)
    hand_cup(Cb, Cf, G, h, ang, rA, rB, seed) -> pts   Cb = behind the child (far fingers), Cf = in front (palm underside, thumb)
    athena(f, X, s, rB, rA)       -> (Cel, pts)"""
import math
import numpy as np
from motor.ink import Cel, spl
from motor.kit import outline
from motor.paint import rgb

INK = '#120a0e'


def A(*p): return np.array(p, float)


def _mix(a, b, t):
    a = rgb(a) if isinstance(a, str) else np.asarray(a); b = rgb(b) if isinstance(b, str) else np.asarray(b)
    return np.clip(a * (1 - t) + b * t, 0, 1)


def cel(C, P, base, lights, s, lines=(), lw=3., seed=0, ink=INK, hi=(), outl=True):
    """flat base, a lit strip on each light's side (screen dir, width in units), highlight shapes, interior lines, ink outline"""
    P = np.asarray(P, float); C.clip(P); C.fill(P, base)
    for d2, w, col, al in lights:
        if al <= .01 or w <= 0: continue
        d2 = np.asarray(d2, float); d2 = d2 / (np.hypot(*d2) + 1e-9)
        C.fill([P, P - d2 * w * s], col, min(1., al), evenodd=True)
    for q, col, al in hi:
        if al > .01: C.fill(q, col, min(1., al))
    for ln, wt in lines: C.line(spl(np.asarray(ln, float), n=8), lw * .6 * wt, ink, taper=(.3, .5), press=.4, seed=seed + 7, tremor=.25)
    C.unclip()
    if outl: outline(C, P, lw, ink, seed=seed, press=.35, tremor=.22)


def limb(C, X, P0, P1, w0, w1, col, lights, s, lw, seed, bulge=.55, bands=(), hi=None):
    dd = P1 - P0; L_ = np.hypot(*dd); u = dd / (L_ + 1e-9); nn = A(-u[1], u[0])
    Q = X(spl(np.array([P0 + nn * w0 - u * w0 * .35, P0 + u * L_ * .5 + nn * (w0 + w1) * bulge, P1 + nn * w1, P1 + u * w1 * .45, P1 - nn * w1,
                        P0 + u * L_ * .5 - nn * (w0 + w1) * (bulge - .03), P0 - nn * w0 - u * w0 * .35]), True, n=5))
    ln = [(X(np.array([P0 + u * L_ * q - nn * w0 * .95, P0 + u * L_ * (q + .03) + nn * w0 * .95])), .8) for q in bands]
    cel(C, Q, col, lights, s, lines=ln, lw=lw, seed=seed, hi=[] if hi is None else [(X(np.array([P0 + nn * w0 * .6, P1 + nn * w1 * .6, P1 + nn * w1 * .2, P0 + nn * w0 * .2])), hi[0], hi[1])])
    return Q


def _ik(s0, t, l1, l2, bend=1.):
    d = t - s0; D = min(np.hypot(*d), (l1 + l2) * .999); u = d / (np.hypot(*d) + 1e-9)
    a = (l1 * l1 + D * D - l2 * l2) / (2 * D); hgt = math.sqrt(max(l1 * l1 - a * a, 0.))
    el = s0 + u * a + A(-u[1], u[0]) * hgt * bend
    return el, s0 + u * D


# ------------------------------------------------------------------------------------------------ ARES
AP = dict(armor='#241c22', armor_lt='#6a4a3c', bronze='#4a2e18', bronze_lt='#d08a44', skin='#3a1a14', skin_lt='#d8703a', cloak='#4a0a0a',
          cloak_lt='#c0301a', eye='#fff6c8', mouth='#1e0606', mouth_in='#ff7a2a', night='#56648e')


def ares(f, X, s, rA, rB, wrist, seed=0):
    k = s / 130.; lw = 5.0 * k; lwi = 3.0 * k; C = Cel()
    LT = [((0, -1), .16, '#ff8a3a', .95 * rA), ((-.3, -1), .07, '#ffd080', .8 * rA), ((1, -.2), .08, '#ffe8b8', .55 * rB), ((-1, -.4), .06, AP['night'], .55 * (1 - rA))]
    LS = [((0, -1), .14, AP['skin_lt'], .95 * rA), ((0, -1), .05, '#ffd090', .9 * rA), ((-1, -.4), .05, AP['night'], .5 * (1 - rA))]
    t = (f // 2) / 12.; sw = .06 * math.sin(t * 1.7)
    cloak = X(spl(A((-1.6, .9), (-3.5 - sw, .3), (-4.4, -2.6), (-4.0, -4.6), (4.0, -4.6), (4.4 + sw, -2.4), (3.6 + sw, .4), (1.6, .9)), True, n=6))
    cel(C, cloak, AP['cloak'], [((0, -1), .22, AP['cloak_lt'], .8 * rA), ((1, 0), .1, '#ff9a6a', .4 * rB)], s, lines=[(X(A((x, .1), (x * 1.25, -4.4))), .8) for x in (-3.0, -2.1, 2.1, 3.0)], lw=lw, seed=seed + 1)
    # left arm (screen left) hangs, the gauntlet resting below the wall line
    sh = A(-2.3, .45); el = A(-2.95, -1.15); wr = A(-2.75, -2.7)
    limb(C, X, sh, el, .66, .54, AP['armor'], LT, s, lw, seed + 3, bands=(.35, .6, .85), hi=(AP['armor_lt'], .45))
    limb(C, X, el, wr, .52, .58, AP['armor'], LT, s, lw, seed + 4, bands=(.3, .55, .8), hi=(AP['armor_lt'], .45))
    # torso: ridged breastplate, ab bands
    torso = X(spl(A((-2.25, .65), (-1.0, .95), (0, 1.0), (1.0, .95), (2.25, .65), (2.1, -.6), (1.55, -1.7), (1.65, -2.6), (-1.65, -2.6), (-1.55, -1.7), (-2.1, -.6)), True, corners=(7, 8), n=6))
    cel(C, torso, AP['armor'], LT, s, lw=lw, seed=seed + 6,
        lines=[(X(A((0, .95), (0, -1.6))), 1.1), (X(A((-1.9, -.2), (-1., -.75), (0, -.6), (1., -.75), (1.9, -.2))), 1.), (X(A((-1.55, -1.5), (0, -1.75), (1.55, -1.5))), .9)],
        hi=[(X(spl(A((-1.9, .55), (-.2, .85), (-.25, -.5), (-1.0, -.65), (-1.8, -.2)), True, n=4)), AP['armor_lt'], .25 + .45 * rA),
            (X(spl(A((.25, .85), (1.9, .55), (1.7, -.1), (.3, -.45)), True, n=4)), '#ffb070', .30 * rA)])
    # right arm (screen right): shoulder -> elbow (down and out) -> wrist at the cupped hand
    sh = A(2.3, .45); el, wr = _ik(sh, np.asarray(wrist, float), 1.75, 1.75, -1.)
    limb(C, X, sh, el, .64, .52, AP['armor'], LT, s, lw, seed + 8, bands=(.35, .6, .85), hi=(AP['armor_lt'], .45))
    limb(C, X, el, wr, .50, .42, AP['armor'], LT, s, lw, seed + 9, bands=(.25, .5, .75), hi=(AP['bronze_lt'], .35 * rA + .1))
    a_ = np.linspace(0, 2 * math.pi, 18)[:-1]
    cel(C, X(np.c_[el[0] + .40 * np.cos(a_), el[1] + .40 * np.sin(a_)]), AP['bronze'], LT, s, lw=lwi, seed=seed + 10)
    # neck, gorget, head
    neck = X(spl(A((-.72, .7), (.72, .7), (.66, 1.6), (-.66, 1.6)), True, corners=(0, 1, 2, 3), n=3))
    cel(C, neck, AP['skin'], LS, s, lw=lwi, seed=seed + 12, lines=[(X(A((-.35, .9), (-.22, 1.5))), .6), (X(A((.35, .9), (.22, 1.5))), .6)])
    gor = X(spl(A((-1.35, .55), (0, .95), (1.35, .55), (1.15, .98), (0, 1.28), (-1.15, .98)), True, n=5))
    cel(C, gor, AP['bronze'], LT, s, lw=lwi, seed=seed + 13, hi=[(X(spl(A((-1.2, .62), (0, 1.0), (1.2, .62), (1.05, .78), (0, 1.08), (-1.05, .78)), True, n=4)), AP['bronze_lt'], .2 + .5 * rA)])
    hc = A(0, 2.45)
    face = X(spl(np.array([hc + (-.80, .55), hc + (-.86, -.05), hc + (-.70, -.62), hc + (-.30, -.95), hc + (0, -1.0), hc + (.30, -.95), hc + (.70, -.62), hc + (.86, -.05), hc + (.80, .55), hc + (0, .92)]), True, corners=(4,), n=6))
    cel(C, face, AP['skin'], LS, s, lw=lw, seed=seed + 14,
        hi=[(X(np.array([hc + (sg * .08, .30), hc + (sg * .80, .50), hc + (sg * .84, .40), hc + (sg * .10, .19)])), '#ffb070', .75 * rA) for sg in (-1, 1)] +
           [(X(np.array([hc + (sg * .30, -.14), hc + (sg * .74, -.08), hc + (sg * .66, -.30), hc + (sg * .36, -.28)])), '#e07a40', .55 * rA) for sg in (-1, 1)] +
           [(X(np.array([hc + (-.10, .02), hc + (.10, .02), hc + (.06, -.26), hc + (-.06, -.26)])), '#e07a40', .5 * rA)])
    for sg in (-1, 1):                                                    # heavy brow shelf, dark sockets, burning slits, cheek planes
        C.fill(X(np.array([hc + (sg * .04, .30), hc + (sg * .82, .48), hc + (sg * .80, .26), hc + (sg * .40, .14), hc + (sg * .08, .10)])), '#120606')
        C.fill(X(spl(np.array([hc + (sg * .12, .14), hc + (sg * .66, .26), hc + (sg * .66, .0), hc + (sg * .16, -.02)]), True, n=4)), '#0c0404', .9)
        e = X(np.array([hc + (sg * .18, .10), hc + (sg * .60, .18), hc + (sg * .56, .07), hc + (sg * .20, .04)]))
        C.fill(e, _mix('#3a1a14', AP['eye'], max(.2, rA)))
        C.line(X(np.array([hc + (sg * .66, -.14), hc + (sg * .44, -.56)])), lwi * .8, INK, taper=(.3, .5), seed=seed + 15 + sg)
        C.line(X(np.array([hc + (sg * .14, -.22), hc + (sg * .30, -.40)])), lwi * .7, INK, taper=(.3, .5), seed=seed + 17 + sg)
    C.line(X(np.array([hc + (-.06, .14), hc + (-.10, -.20), hc + (0, -.28), hc + (.10, -.20)])), lwi * .8, INK, taper=(.2, .4), seed=seed + 19)
    mouth = X(spl(np.array([hc + (-.34, -.50), hc + (.34, -.50), hc + (.22, -.58), hc + (-.22, -.58)]), True, n=4))
    C.fill(mouth, AP['mouth']); C.fill(X(np.array([hc + (-.2, -.53), hc + (.2, -.53), hc + (.12, -.56), hc + (-.12, -.56)])), AP['mouth_in'], .45 * rA)
    outline(C, mouth, lwi, INK, seed=seed + 20)
    # pauldrons with spikes over the shoulders
    for sg in (-1, 1):
        pc = A(sg * 2.35, .78); a_ = np.linspace(0, 2 * math.pi, 22)[:-1]
        pd = X(np.c_[pc[0] + 1.05 * np.cos(a_), pc[1] + .72 * np.sin(a_)])
        cel(C, pd, AP['armor'], LT, s, lw=lw, seed=seed + 22 + sg, lines=[(X(np.c_[pc[0] + .72 * np.cos(a_[11:19]), pc[1] + .50 * np.sin(a_[11:19])]), .8)],
            hi=[(X(np.c_[pc[0] + .95 * np.cos(a_[2:10]), pc[1] + .66 * np.sin(a_[2:10])]), AP['armor_lt'], .3 + .4 * rA)])
        for j, (ang, ln) in enumerate(((92, 1.30), (58, 1.0), (126, .95))):
            ra = math.radians(ang if sg > 0 else 180 - ang); base = pc + A(math.cos(ra) * .88, math.sin(ra) * .58)
            tip = base + A(math.cos(ra), math.sin(ra)) * ln; nn = A(-math.sin(ra), math.cos(ra)) * .21
            cel(C, X(np.array([base + nn, tip, base - nn])), AP['bronze'], LT, s, lw=lwi, seed=seed + 30 + j + sg * 5,
                hi=[(X(np.array([base + nn * .9, tip, base])), AP['bronze_lt'], .2 + .6 * rA)])
    pts = dict(eyes=[X(np.array([hc + (sg * .40, .12)]))[0] for sg in (-1, 1)], head=X(np.array([hc]))[0],
               crown=X(spl(np.array([hc + (-.88, .25), hc + (-.72, .72), hc + (-.30, .92), hc + (.30, .92), hc + (.72, .72), hc + (.88, .25)]), n=8)),
               jaw=X(spl(np.array([hc + (-.84, -.10), hc + (-.66, -.66), hc + (-.28, -.96), hc + (.28, -.96), hc + (.66, -.66), hc + (.84, -.10)]), n=8)),
               chest=X(np.array([(0., 0.)]))[0], wrist=X(np.array([wr]))[0], elbow=X(np.array([el]))[0])
    return C, pts


def _finger(C, Q, pts, w0, w1, col, LT, s, lw, seed, rA, lit_side=-1.):
    P = spl(np.asarray(pts, float), n=12); dd = np.gradient(P, axis=0); dd /= np.hypot(dd[:, 0], dd[:, 1])[:, None] + 1e-9; nn = np.c_[-dd[:, 1], dd[:, 0]]
    wv = np.linspace(w0, w1, len(P))[:, None]
    sh = Q(np.vstack([P + nn * wv, (P - nn * wv)[::-1]]))
    hs = slice(0, len(P))
    cel(C, sh, col, LT, s, lw=lw, seed=seed,
        lines=[(Q(np.array([P[i] + nn[i] * wv[i, 0] * .95, P[i] - nn[i] * wv[i, 0] * .95])), .9) for i in (len(P) // 3, 2 * len(P) // 3)],
        hi=[(Q(np.vstack([P[hs] + nn[hs] * wv[hs] * .85 * lit_side, (P[hs] + nn[hs] * wv[hs] * .25 * lit_side)[::-1]])), AP['armor_lt'], .35 + .3 * rA)])
    tip, td, tn = P[-1], dd[-1], nn[-1]
    cl = Q(np.array([tip + tn * w1 * .8, tip + td * w1 * 1.3, tip - tn * w1 * .8])); C.fill(cl, _mix('#2a1810', '#ffb070', .5 * rA)); outline(C, cl, lw * .7, INK, seed + 9)


def hand_cup(Cb, Cp, Cf, G, h, ang, rA, rB, seed=0, t=0.):
    """his gauntlet held out palm-up and CLOSING round the child, seen from the side and a little below.  Cb (behind the child): the
    little and ring fingers rising behind his back; Cp (after his body, before his legs): the thick armoured palm, cuff and knuckle
    plates; Cf (in front of his legs): the middle and index fingers curling up and over his lap and waist, the thumb crossing his
    near hip.  G = palm centre (screen), h = px per hand unit (palm ~2.9 long), ang = tilt."""
    G = np.asarray(G, float); ca, sa = math.cos(ang), math.sin(ang)
    def Q(L):
        L = np.atleast_2d(np.asarray(L, float)); return G + np.c_[L[:, 0] * ca - L[:, 1] * sa, L[:, 0] * sa + L[:, 1] * ca] * h
    k = h / 40.; lw = 3.4 * k; s = h
    LT = [((-.3, -1), .16, '#ff8a3a', rA), ((-.3, -1), .05, '#ffe08a', .9 * rA), ((1, -.3), .07, '#ffe8b8', .6 * rB), ((-1, 0), .05, AP['night'], .5 * (1 - rA)),
          ((0, 1), .07, '#ffb060', .35)]
    dark = '#140c0e'
    for j, (dx, dy, ht) in enumerate(((.30, -.32, 1.30), (.10, -.20, 1.45))):          # little + ring finger behind his back
        _finger(Cb, Q, [(1.0 + dx, dy), (1.40 + dx, dy - .20), (1.48 + dx, dy - .75), (1.18 + dx, dy - ht), (.80 + dx, dy - ht - .02)], .25, .19,
                _mix(AP['armor'], '#120a0c', .35 - .15 * j), LT, s, lw, seed + j, rA)
    palm = Q(spl(np.array([(-1.55, -.22), (-.6, -.34), (.6, -.34), (1.15, -.30), (1.35, -.02), (1.22, .34), (.4, .52), (-.6, .52), (-1.6, .40)]), True, n=6))
    cel(Cp, palm, AP['armor'], LT, s, lw=lw * 1.1, seed=seed + 20,
        lines=[(Q(np.array([(-.75, -.30), (-.70, .50)])), .9), (Q(np.array([(.05, -.32), (.10, .52)])), .8), (Q(np.array([(.75, -.32), (.75, .45)])), .8),
               (Q(spl(np.array([(-1.4, .14), (0, .22), (1.2, .10)]), n=6)), .6)],
        hi=[(Q(spl(np.array([(-1.5, -.20), (1.1, -.28), (1.1, -.12), (-1.5, -.06)]), True, n=4)), '#ffb070', .65 * rA + .1),
            (Q(spl(np.array([(-1.2, .30), (1.0, .26), (.8, .46), (-1.0, .48)]), True, n=4)), AP['bronze_lt'], .25)])
    for j, (x, y) in enumerate(((.95, -.06), (1.20, .12), (1.30, -.22))):                 # dark knuckle plates with hot edges
        a_ = np.linspace(0, 2 * math.pi, 14)[:-1]
        kp = Q(np.c_[x + .20 * np.cos(a_), y + .15 * np.sin(a_)])
        cel(Cp, kp, dark, [((-.3, -1), .07, '#ff7a2a', .9 * rA), ((1, -.3), .04, '#ffe8b8', .5 * rB)], s, lw=lw * .8, seed=seed + 25 + j)
    cuff = Q(spl(np.array([(-1.85, -.34), (-1.35, -.40), (-1.30, .56), (-1.9, .50)]), True, n=4))
    cel(Cp, cuff, AP['bronze'], LT, s, lw=lw, seed=seed + 28, hi=[(Q(np.array([(-1.8, -.32), (-1.4, -.36), (-1.4, -.18), (-1.8, -.14)])), AP['bronze_lt'], .5 * rA + .15)])
    # the middle and index fingers rise from the near knuckles and curl up and over the child's lap and waist (in front of him)
    for j, (x0, y0, top, tipx) in enumerate(((1.20, -.05, -1.30, .10), (1.00, .14, -1.05, -.05))):
        pts = [(x0, y0), (x0 + .30, y0 - .30), (x0 + .22, (y0 + top) / 2 - .05), (x0 - .15, top), ((x0 + tipx) / 2 - .2, top - .02), (tipx, top + .25)]
        _finger(Cf, Q, pts, .32, .24, AP['armor'], LT, s, lw, seed + 40 + j, rA)
        P_ = spl(np.asarray(pts, float), n=12)
        for q in (P_[4], P_[8]):                                                         # knuckle plates on the curl
            a_ = np.linspace(0, 2 * math.pi, 12)[:-1]; kq = Q(np.c_[q[0] + .17 * np.cos(a_), q[1] + .13 * np.sin(a_)])
            cel(Cf, kq, dark, [((-.3, -1), .06, '#ff7a2a', .9 * rA)], s, lw=lw * .7, seed=seed + 45 + j)
    # the thumb: from the near side of the palm up across his near hip, the tip pointing in
    _finger(Cf, Q, [(-.95, -.02), (-1.15, -.45), (-.95, -.92), (-.55, -1.08), (-.20, -.92)], .36, .27, AP['armor'], LT, s, lw, seed + 50, rA, 1.)
    a_ = np.linspace(0, 2 * math.pi, 12)[:-1]; kq = Q(np.c_[-1.05 + .18 * np.cos(a_), -.62 + .14 * np.sin(a_)])
    cel(Cf, kq, dark, [((-.3, -1), .06, '#ff7a2a', .9 * rA)], s, lw=lw * .7, seed=seed + 55)
    return dict(seat=Q([(.30, -.36)])[0], wrist=Q([(-1.75, .08)])[0], grab=Q([(1.05, -1.30)])[0])


# ------------------------------------------------------------------------------------------------ ATHENA
BP = dict(robe='#5c6680', robe_lt='#f4eedc', robe_sh='#363c58', gold='#6a5228', gold_lt='#ffe6a0', helm='#4a4030', helm_lt='#ffeab8',
          skin='#5a6684', skin_lt='#c8b8a8', skin_dk='#2c3450', crest='#6a1a14', crest_lt='#ff8a5a', spear='#5a4632', blade='#d8dce8', night='#56648e')


def athena(f, X, s, rB, rA, seed=500):
    k = s / 130.; lw = 4.6 * k; lwi = 2.8 * k; C = Cel(); t = (f // 2) / 12.
    LT = [((1, -.6), .16, BP['robe_lt'], .85 * rB), ((-1, -.2), .07, '#ffd8a0', .7 * rB), ((-1, .2), .06, '#ff8a4a', .45 * rA), ((1, -.4), .05, BP['night'], .5 * (1 - rB))]
    LG = [((1, -.6), .14, BP['gold_lt'], .9 * rB), ((-1, -.2), .06, '#ffe0a0', .7 * rB), ((-1, .2), .05, '#ff8a4a', .4 * rA), ((1, -.4), .05, BP['night'], .45 * (1 - rB))]
    gold = _mix('#2a2418', BP['gold'], .35 + .65 * rB)
    # the spear, upright in her right hand (screen left)
    sx = -2.75
    shaft = X(np.array([(sx - .07, -6.), (sx + .07, -6.), (sx + .06, 4.4), (sx - .06, 4.4)]))
    cel(C, shaft, BP['spear'], LG, s, lw=lwi, seed=seed)
    blade = X(spl(A((sx, 6.0), (sx + .32, 5.1), (sx + .14, 4.35), (sx - .14, 4.35), (sx - .32, 5.1)), True, corners=(0,), n=6))
    cel(C, blade, _mix('#2a2e3a', '#9aa0b0', .3 + .7 * rB), LG, s, lw=lwi, seed=seed + 1, lines=[(X(A((sx, 5.9), (sx, 4.45))), .8)])
    # body: peplos with the overfold, folds hanging from the brooches; arms
    body = X(spl(A((-2.0, .55), (-1.1, .85), (0, .95), (1.1, .85), (2.0, .55), (2.25, -.6), (2.1, -3.5), (-2.1, -3.5), (-2.25, -.6)), True, corners=(6, 7), n=6))
    folds = [(X(spl(A((x0, .80), (x0 * 1.1 + .1, -.6), (x0 * 1.25, -3.4)), n=6)), .9) for x0 in (-1.5, -1.0, -.45, .45, 1.0, 1.5)]
    folds += [(X(spl(A((-1.9, -1.05), (-.9, -1.25), (0, -1.15), (.9, -1.25), (1.9, -1.05)), n=8)), 1.1)]
    cel(C, body, BP['robe'], LT, s, lines=folds, lw=lw, seed=seed + 2,
        hi=[(X(spl(A((.5, .85), (1.9, .6), (2.0, -1.0), (1.1, -1.1), (.7, -.2)), True, n=5)), BP['robe_lt'], .35 * rB)])
    for sg, (el, wr) in ((-1, (A(-2.6, -1.2), A(sx + .05, -.15))), (1, (A(2.55, -1.0), A(2.1, -.2)))):
        sh = A(sg * 1.95, .45)
        limb(C, X, sh, el, .62, .48, BP['skin'], [((1, -.6), .10, BP['skin_lt'], .8 * rB), ((-1, .2), .05, '#ff8a4a', .4 * rA)], s, lwi, seed + 5 + sg)
        limb(C, X, el, wr, .48, .40, BP['skin'], [((1, -.6), .10, BP['skin_lt'], .8 * rB), ((-1, .2), .05, '#ff8a4a', .4 * rA)], s, lwi, seed + 7 + sg)
        cel(C, X(spl(np.array([el + (-.36, -.10), el + (.36, -.10), el + (.30, .45), el + (-.30, .45)]), True, n=4)), gold, LG, s, lw=lwi, seed=seed + 9 + sg)
    fist = X(spl(np.array([(sx - .30, -.45), (sx + .32, -.42), (sx + .34, .18), (sx - .32, .16)]), True, n=4))
    cel(C, fist, BP['skin'], [((1, -.6), .10, BP['skin_lt'], .8 * rB)], s, lw=lwi, seed=seed + 12, lines=[(X(A((sx - .3, -.1 + .14 * j), (sx + .3, -.1 + .14 * j))), .7) for j in range(3)])
    # the shield on her left arm (screen right), seen a little from the side
    sc = A(2.85, -.75); a_ = np.linspace(0, 2 * math.pi, 40)[:-1]
    ring = lambda r, rx=.78: X(np.c_[sc[0] + r * rx * np.cos(a_), sc[1] + r * np.sin(a_)])
    cel(C, ring(2.0), _mix('#2a2418', '#8a6a30', .3 + .7 * rB), LG, s, lw=lw, seed=seed + 14)
    cel(C, ring(1.68), _mix('#1e2030', '#5a6890', .4 + .6 * rB), LT, s, lw=lwi, seed=seed + 15, hi=[(ring(1.0), _mix('#1e2030', '#7a88b0', .5 * rB), .5)])
    for r_ in (1.30, .55): outline(C, ring(r_), lwi * .8, INK, seed + 16 + int(r_ * 10))
    cel(C, ring(.32), gold, LG, s, lw=lwi, seed=seed + 18)
    # aegis: a gold scale capelet over the shoulders, a small gorgon boss
    ae = X(spl(A((-2.15, .45), (-1.2, .92), (0, 1.02), (1.2, .92), (2.15, .45), (1.6, -.25), (.9, -.1), (0, -.55), (-.9, -.1), (-1.6, -.25)), True, n=6))
    cel(C, ae, gold, LG, s, lw=lwi, seed=seed + 20)
    C.clip(ae)
    for r in range(5):
        xs = np.linspace(-2.3, 2.3, 140); cy_ = .85 - r * .26
        C.line(X(np.c_[xs, cy_ - .11 * np.abs(np.sin((xs + (r % 2) * .14) * math.pi / .28))]), lwi * .45, INK, taper=(.05, .05), seed=seed + 30 + r, alpha=.55)
    C.unclip()
    gb = X(np.c_[.22 * np.cos(a_), -.15 + .22 * np.sin(a_)]); C.fill(gb, _mix('#2a2418', '#ffd27a', .3 + .7 * rB)); outline(C, gb, lwi * .8, INK, seed + 22)
    for sg in (-1, 1):
        br_ = X(np.c_[sg * 1.15 + .14 * np.cos(a_), .78 + .14 * np.sin(a_)]); C.fill(br_, _mix('#2a2418', '#ffd27a', .3 + .7 * rB)); outline(C, br_, lwi * .7, INK, seed + 24 + sg)
    # neck
    neck = X(spl(A((-.46, .9), (.46, .9), (.40, 1.65), (-.40, 1.65)), True, corners=(0, 1, 2, 3), n=3))
    cel(C, neck, BP['skin'], [((1, -.6), .10, BP['skin_lt'], .7 * rB), ((-1, .2), .05, '#ff8a4a', .4 * rA)], s, lw=lwi, seed=seed + 26)
    # head: a woman's face (in the cool shadow of the brim), hair falling from under the helmet; the Corinthian helmet pushed up on
    # top of her head (its empty eye-holes over her brow), the crest arching over it
    hc = A(.0, 2.35); yw = -.10
    hair = X(spl(np.array([hc + (-.78, .55), hc + (-.92, -.30), hc + (-1.05, -1.0), hc + (-.85, -1.55), hc + (-.55, -1.20), hc + (-.50, -.30),
                           hc + (.50, -.30), hc + (.55, -1.20), hc + (.85, -1.55), hc + (1.05, -1.0), hc + (.92, -.30), hc + (.78, .55)]), True, n=6))
    cel(C, hair, '#241c24', [((1, -.6), .10, '#a08060', .7 * rB), ((-1, .2), .05, '#ff8a4a', .4 * rA)], s, lw=lwi, seed=seed + 27,
        lines=[(X(np.array([hc + (sg * .70, .0), hc + (sg * .84, -.7), hc + (sg * .72, -1.3)])), .6) for sg in (-1, 1)])
    fc = X(spl(np.array([hc + (-.62, .40), hc + (.62, .40), hc + (.64, -.15), hc + (.44, -.70), hc + (.12, -.96), hc + (-.12, -.96), hc + (-.44, -.70), hc + (-.64, -.15)]), True, n=6))
    cel(C, fc, BP['skin'], [((1, -.3), .14, BP['skin_lt'], .85 * rB), ((-1, .3), .05, '#ff9a6a', .45 * rA)], s, lw=lwi, seed=seed + 29,
        hi=[(X(np.array([hc + (-.8, .40), hc + (.8, .40), hc + (.8, .08), hc + (-.8, .14)])), BP['skin_dk'], .75)])           # the brim's shadow
    for sg in (-1, 1):
        ex_ = hc + (sg * .27 + yw, .02)
        C.line(X(np.array([ex_ + (-.15, .13), ex_ + (0, .17), ex_ + (.15, .12)])), lwi * .7, '#1a1420', taper=(.3, .5), seed=seed + 31 + sg)
        eye = X(spl(np.array([ex_ + (-.15, 0), ex_ + (0, .05), ex_ + (.14, .0), ex_ + (0, -.045)]), True, n=4))
        C.fill(eye, '#b8bed0', .85); C.fill(X(np.c_[ex_[0] - .05 + .045 * np.cos(a_), ex_[1] - .005 + .045 * np.sin(a_)]), '#1a1420')
        C.fill(X(np.c_[ex_[0] - .065 + .016 * np.cos(a_), ex_[1] + .012 + .016 * np.sin(a_)]), '#ffe6a0', .4 + .6 * rB)
        C.line(X(np.array([ex_ + (-.16, .01), ex_ + (0, .055), ex_ + (.15, .01)])), lwi * .8, INK, taper=(.2, .4), seed=seed + 33 + sg)
    C.line(X(np.array([hc + (.02 + yw, -.02), hc + (.06 + yw, -.34), hc + (-.06 + yw, -.40)])), lwi * .6, INK, taper=(.2, .4), seed=seed + 35)
    C.fill(X(spl(np.array([hc + (-.15 + yw, -.60), hc + (0 + yw, -.57), hc + (.14 + yw, -.60), hc + (0 + yw, -.68)]), True, n=4)), '#7a4050', .9)
    C.line(X(np.array([hc + (-.15 + yw, -.60), hc + (.14 + yw, -.60)])), lwi * .6, INK, taper=(.2, .2), seed=seed + 36)
    Ch = Cel(); hl = [((1, -.6), .16, BP['helm_lt'], .9 * rB), ((-1, -.2), .07, '#ffe0a0', .7 * rB), ((-1, .2), .05, '#ff8a4a', .45 * rA), ((1, -.4), .05, BP['night'], .5 * (1 - rB))]
    crest = X(spl(np.array([hc + (-1.15, .75), hc + (-1.0, 1.55), hc + (-.3, 2.0), hc + (.5, 1.95), hc + (1.1, 1.45), hc + (1.2, .85), hc + (.6, 1.25), hc + (-.5, 1.28)]), True, n=6))
    cel(Ch, crest, _mix('#1e0808', BP['crest'], .4 + .6 * rB), [((1, -.6), .12, BP['crest_lt'], .8 * rB), ((-1, .2), .05, '#ff8a4a', .4 * rA)], s, lw=lwi, seed=seed + 37,
        lines=[(X(np.array([hc + (x * .95, 1.30 - .05 * abs(x)), hc + (x * 1.1, 1.85 - .35 * abs(x))])), .55) for x in np.linspace(-.9, .9, 9)])
    helm = X(spl(np.array([hc + (-.86, .30), hc + (-.80, .85), hc + (-.40, 1.25), hc + (.40, 1.25), hc + (.80, .85), hc + (.86, .30), hc + (.55, .40), hc + (.30, .26),
                           hc + (.08, .36), hc + (-.08, .36), hc + (-.30, .26), hc + (-.55, .40)]), True, corners=(0, 5), n=6))
    cel(Ch, helm, _mix('#1e1a14', BP['helm'], .4 + .6 * rB), hl, s, lw=lw, seed=seed + 38,
        lines=[(X(np.array([hc + (-.84, .56), hc + (0, .66), hc + (.84, .56)])), .8)],
        hi=[(X(spl(np.array([hc + (.10, 1.20), hc + (.66, .98), hc + (.82, .56), hc + (.40, .80)]), True, n=4)), BP['helm_lt'], .55 * rB)])
    for sg in (-1, 1):                                                    # the helmet's empty eye-holes, now over her brow
        Ch.fill(X(spl(np.array([hc + (sg * .14, .62), hc + (sg * .40, .70), hc + (sg * .60, .60), hc + (sg * .40, .52)]), True, n=4)), '#0c0a0e', .95)
    pts = dict(head=X(np.array([hc]))[0], face=X(np.array([hc + (0, -.2)]))[0], tip=X(np.array([(sx, 5.9)]))[0], shield=X(np.array([sc]))[0], chest=X(np.array([(0., 0.)]))[0])
    return C, Ch, pts
