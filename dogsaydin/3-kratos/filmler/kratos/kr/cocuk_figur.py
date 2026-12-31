"""k10 figures: DEIMOS (about 5) hanging from Ares's grip by his right arm, his free left arm reaching down to his brother, legs
dangling; YOUNG KRATOS (about 8) in the foreground from behind / three-quarter back, shaved head turned up toward Deimos, his
right arm stretched up, the hand open.  Cel bodies drawn in screen px; heads are kr.cocuk_yuz.KidHead (shaded per pixel).

    deimos_body(C, N, u, grip, reach, swing, pal)  -> dict(head=pt, hand=pt)     u = Deimos's head radius in px
    kratos_back(hx, hy, s, arm, L, pal, seed)      -> dict(layer, mask, hand, head)"""
import numpy as np, math
from motor import W, H, hizli
from motor.ink import Cel, spl
from motor.kit import outline
from motor.paint import rgb, f32
from kr import cocuk_yuz as Y

INK = '#17131a'
DSK = dict(skin='#c08a62', shade='#6a4434', line='#1d0e0f', tunic='#d8ccb4', tunic_sh='#7c7896', tunic_lit='#fff0d0', belt='#6a4a30')


def _limb(a, b, wa, wb, n=8, bulge=.10):
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.hypot(*d) + 1e-9; d = d / L; nn = np.array([-d[1], d[0]])
    u = np.linspace(0, 1, n)[:, None]; c = a + (b - a) * u; w = (wa + (wb - wa) * u) / 2 * (1 + bulge * np.sin(u * math.pi))
    return np.vstack([c + nn * w, (c - nn * w)[::-1]])


def limb2(C, J, Wd, col, sh, line, k, seed=0, side=1., lw=2.2):
    """one soft limb through joints J (3 points) with widths Wd (3): a single smooth outline, a shadow strip on one side"""
    J = np.asarray(J, float); L_, R_ = [], []
    for i in range(len(J)):
        d = (J[min(i + 1, len(J) - 1)] - J[max(i - 1, 0)]); d = d / (np.hypot(*d) + 1e-9); n_ = np.array([-d[1], d[0]])
        L_.append(J[i] + n_ * Wd[i] / 2); R_.append(J[i] - n_ * Wd[i] / 2)
    d0 = J[0] - J[1]; d0 /= np.hypot(*d0) + 1e-9; d1 = J[-1] - J[-2]; d1 /= np.hypot(*d1) + 1e-9
    P_ = spl(np.vstack([[J[0] + d0 * Wd[0] * .35], L_, [J[-1] + d1 * Wd[-1] * .45], R_[::-1]]), True, n=6)
    C.fill(P_, col); C.clip(P_)
    S_ = np.vstack([J[i] - side * (np.array([-(J[min(i + 1, 2)] - J[max(i - 1, 0)])[1], (J[min(i + 1, 2)] - J[max(i - 1, 0)])[0]]) / (np.hypot(*(J[min(i + 1, 2)] - J[max(i - 1, 0)])) + 1e-9)) * Wd[i] * (.1 + .6 * j)
                    for j in (0, 1) for i in (range(3) if j == 0 else range(2, -1, -1))])
    C.fill(S_, sh, .8); C.unclip(); outline(C, P_, lw * k, line, seed)
    return P_


def _ik(s, t, l1, l2, bend=1.):
    """2-bone reach: shoulder s, target t -> elbow, end (clamped to the arm's length)"""
    s, t = np.asarray(s, float), np.asarray(t, float); d = t - s; L = np.hypot(*d); L2 = min(L, (l1 + l2) * .995); dn = d / (L + 1e-9)
    e_ = s + dn * L2; a = (l1 * l1 - l2 * l2 + L2 * L2) / (2 * L2); h = math.sqrt(max(0., l1 * l1 - a * a)); nn = np.array([-dn[1], dn[0]]) * bend
    return s + dn * a + nn * h, e_


def hand_open(C, w, d, sz, col, sh, line, k, seed=0, spread=1., curl=0.):
    """open hand at wrist w pointing along d (unit), size sz px: a palm, four rounded fingers fanned, the thumb out to the side"""
    d = np.asarray(d, float) / np.hypot(*d); nn = np.array([-d[1], d[0]])
    pts = []
    for j, (off, ln) in enumerate(((.26, .40), (.09, .47), (-.08, .45), (-.24, .36))):
        a = math.radians(off * 70 * spread); dd = d * math.cos(a) + nn * math.sin(a); base = w + d * sz * .50 + nn * off * sz * .95
        dc = dd * math.cos(curl * .8) - np.array([-dd[1], dd[0]]) * math.sin(curl * .8) * np.sign(off + 1e-3) * 0
        tip = base + dd * sz * ln * (1 - .35 * curl); pts.append((base, tip))
    for j, (base, tip) in enumerate(pts):
        fg = spl(_limb(base, tip, sz * .19, sz * .15, 8, .05), True, n=3)
        e = tip + (tip - base) / np.hypot(*(tip - base)) * sz * .05; a_ = np.linspace(0, 2 * math.pi, 12)[:-1]
        C.fill(fg, col); C.fill(np.c_[e[0] - (tip - base)[0] * .06 + sz * .075 * np.cos(a_), e[1] - (tip - base)[1] * .06 + sz * .075 * np.sin(a_)], col)
        outline(C, fg, 1.8 * k, line, seed + j)
    tb = w + nn * sz * .30 + d * sz * .12; tt = tb + (nn * .85 + d * .45) * sz * .36
    th = spl(_limb(tb, tt, sz * .21, sz * .15, 6, .05), True, n=3); C.fill(th, col); outline(C, th, 1.8 * k, line, seed + 9)
    palm = spl(np.array([w + nn * sz * .28, w + nn * sz * .38 + d * sz * .42, w + nn * .08 * sz + d * sz * .58, w - nn * sz * .34 + d * sz * .46, w - nn * sz * .28]), True, n=5)
    C.fill(palm, col); C.clip(palm); C.fill(np.array([w - nn * sz, w - nn * sz + d * sz, w - nn * sz * .05 + d * sz, w - nn * sz * .05]), sh, .8); C.unclip()
    for j, (base, tip) in enumerate(pts[1:3]):
        C.line(np.array([base - d * sz * .02, base - d * sz * .12]), 1.6 * k, line, taper=(.3, .3), seed=seed + 20 + j, alpha=.6)
    outline(C, palm, 2.0 * k, line, seed + 10)


# ------------------------------------------------------------------------------------------------ Deimos
def deimos_body(C, N, u, reach, up, swing=0., pal=DSK, k=1.):
    """floating, pulled up: N = base of the neck (screen px), u = head radius px; his right arm (screen left) flung up toward `up`,
    his left arm reaching down to `reach`, legs dangling and kicking.  -> dict(neck, head, hand, hip)"""
    N = np.asarray(N, float)
    sR = N + np.array([-.80, .12]) * u; sL = N + np.array([.80, .14]) * u
    hip = N + np.array([-.10 + .08 * math.sin(swing), 2.45]) * u
    tor = spl(np.array([sR + [-.12 * u, -.08 * u], N + [0, -.16 * u], sL + [.14 * u, -.04 * u], sL + [.22 * u, .9 * u], hip + [.90 * u, .40 * u], hip + [.1 * u, .55 * u],
                        hip + [-.88 * u, .34 * u], sR + [-.22 * u, .95 * u]]), True, (3, 4, 6, 7), n=6)
    for sg, ph in ((-1, 0.), (1, 1.9)):                                  # legs dangling, knees bent, kicking
        hp = hip + [sg * .40 * u, .20 * u]; sw = math.sin(swing * 2.2 + ph)
        kn = hp + np.array([sg * .10 + .35 + .30 * sw, 1.15]) * u; ft = kn + np.array([-.45 + .35 * sw, 1.15]) * u
        limb2(C, [hp, kn, ft], [.70 * u, .50 * u, .38 * u], pal['skin'], pal['shade'], pal['line'], k, 700 + int(sg * 3), -1.)
        foot = spl(np.array([ft + [-.25 * u, -.12 * u], ft + [.25 * u, -.06 * u], ft + [.36 * u, .20 * u], ft + [-.18 * u, .26 * u]]), True, n=4)
        C.fill(foot, pal['skin']); outline(C, foot, 2.0 * k, pal['line'], 720 + sg)
    C.fill(tor, pal['tunic']); C.clip(tor)
    C.fill(np.array([sR + [-u, -u], N + [-.15 * u, -u], hip + [-.15 * u, 2 * u], hip + [-2 * u, 2 * u]]), pal['tunic_sh'], .85)
    C.fill(np.array([sL + [-.1 * u, -.2 * u], sL + [.6 * u, 0], hip + [1.2 * u, .5 * u], hip + [.6 * u, .5 * u]]), pal['tunic_lit'], .7)
    C.line(np.array([hip + [-.9 * u, -.50 * u], hip + [1.0 * u, -.42 * u]]), 2.4 * k, pal['belt'], taper=(.2, .2), seed=730)
    for j in range(3): C.line(spl(np.array([N + [(-.5 + .5 * j) * u, .7 * u], hip + [(-.5 + .45 * j) * u, -.2 * u], hip + [(-.55 + .5 * j) * u, .5 * u]]), n=5), 1.6 * k, '#5a5470', taper=(.3, .5), seed=731 + j, alpha=.6)
    C.unclip(); outline(C, tor, 2.6 * k, INK, 740)
    el, w = _ik(sR, up, 1.15 * u, 1.1 * u, 1.)
    limb2(C, [sR, el, w], [.60 * u, .46 * u, .38 * u], pal['skin'], pal['shade'], pal['line'], k, 750, 1.)
    d1 = (w - el) / (np.hypot(*(w - el)) + 1e-9)
    hand_open(C, w, d1, .9 * u, pal['skin'], pal['shade'], pal['line'], k, 790, spread=1.4, curl=.35)
    el2, w2 = _ik(sL, reach, 1.2 * u, 1.15 * u, 1.)
    limb2(C, [sL, el2, w2], [.60 * u, .46 * u, .36 * u], pal['skin'], pal['shade'], pal['line'], k, 760, -1.)
    for sv, sg in ((sR, -1), (sL, 1)):                                   # cap sleeves of the tunic
        cs = spl(np.array([sv + [-.32 * u, -.14 * u], sv + [.32 * u, -.18 * u], sv + [.40 * u * sg, .42 * u], sv + [-.26 * u * sg, .46 * u]]), True, n=4)
        C.fill(cs, pal['tunic']); C.fill(cs, pal['tunic_sh'], .45 if sg < 0 else 0.); outline(C, cs, 2.2 * k, INK, 765 + sg)
    dd = (w2 - el2) / (np.hypot(*(w2 - el2)) + 1e-9)
    hand_open(C, w2, dd, .95 * u, pal['skin'], pal['shade'], pal['line'], k, 770, spread=1.1)
    return dict(neck=N, head=N + np.array([.10, -1.02]) * u, hand=w2 + dd * .9 * u, hip=hip)


def deimos_sit(Cb, Cf, seat, u, reach, grab, swing=0., pal=DSK, k=1., Cl=None):
    """Deimos sitting in the god's cupped palm, seen from below and in front.  seat = his hips (screen), u = head radius px.
    Cb: torso (behind the palm's front rim); Cf: the legs hanging over the rim and both arms (in front of the hand):
    the screen-left arm reaches DOWN to `reach` (his brother), the other hand holds on at `grab` (the god's finger).
    -> dict(neck, head, hand, seat)"""
    seat = np.asarray(seat, float)
    N = seat + np.array([-.22, -2.25]) * u
    sR = N + np.array([-.80, .14]) * u; sL = N + np.array([.80, .16]) * u
    tor = spl(np.array([sR + [-.10 * u, -.10 * u], N + [0, -.18 * u], sL + [.12 * u, -.06 * u], sL + [.20 * u, .85 * u], seat + [.92 * u, .10 * u], seat + [.05 * u, .32 * u],
                        seat + [-.95 * u, .08 * u], sR + [-.20 * u, .92 * u]]), True, (3, 4, 6, 7), n=6)
    Cb.fill(tor, pal['tunic']); Cb.clip(tor)
    Cb.fill(np.array([sR + [-u, -u], N + [-.10 * u, -u], seat + [-.30 * u, 2 * u], seat + [-2 * u, 2 * u]]), pal['tunic_sh'], .85)
    Cb.fill(np.array([sL + [-.1 * u, -.2 * u], sL + [.6 * u, 0], seat + [1.2 * u, .5 * u], seat + [.5 * u, .5 * u]]), pal['tunic_lit'], .7)
    Cb.line(np.array([seat + [-.92 * u, -.55 * u], seat + [.95 * u, -.48 * u]]), 2.4 * k, pal['belt'], taper=(.2, .2), seed=730)
    for j in range(3): Cb.line(spl(np.array([N + [(-.45 + .45 * j) * u, .7 * u], seat + [(-.5 + .45 * j) * u, -.6 * u], seat + [(-.55 + .5 * j) * u, .2 * u]]), n=5), 1.6 * k, '#5a5470', taper=(.3, .5), seed=731 + j, alpha=.6)
    Cb.unclip(); outline(Cb, tor, 2.6 * k, INK, 740)
    # legs: the thighs come toward us over the rim (short, foreshortened), the shins hang, knees bent, kicking a little
    Lc = Cf if Cl is None else Cl
    for sg, ph in ((-1, 0.), (1, 1.9)):
        sw = math.sin(swing * 2.4 + ph)
        hp = seat + np.array([sg * .45, -.05]) * u; kn = hp + np.array([sg * .12 + .08 * sw, .62]) * u
        ft = kn + np.array([-.10 * sg + .28 * sw, 1.15]) * u
        limb2(Lc, [hp, kn, ft], [.80 * u, .58 * u, .40 * u], pal['skin'], pal['shade'], pal['line'], k, 700 + int(sg * 3), -sg)
        foot = spl(np.array([ft + [-.26 * u, -.14 * u], ft + [.24 * u, -.08 * u], ft + [.34 * u * -sg * .3 + .1 * u, .22 * u], ft + [-.2 * u, .26 * u]]), True, n=4)
        Lc.fill(foot, pal['skin']); outline(Lc, foot, 2.0 * k, pal['line'], 720 + sg)
    hem = spl(np.array([seat + [-1.05 * u, -.35 * u], seat + [1.05 * u, -.30 * u], seat + [.95 * u, .55 * u], seat + [.1 * u, .72 * u], seat + [-.95 * u, .55 * u]]), True, (0, 1), n=6)
    Lc.fill(hem, pal['tunic']); Lc.clip(hem); Lc.fill(np.array([seat + [-2 * u, .25 * u], seat + [2 * u, .25 * u], seat + [2 * u, u], seat + [-2 * u, u]]), pal['tunic_sh'], .7)
    Lc.fill(np.array([seat + [-2 * u, -u], seat + [-.1 * u, -u], seat + [-.1 * u, u], seat + [-2 * u, u]]), pal['tunic_sh'], .45); Lc.unclip(); outline(Lc, hem, 2.4 * k, INK, 741)
    # the holding arm (screen right) and the reaching arm (screen left, down to his brother)
    el, w = _ik(sL, grab, 1.05 * u, 1.0 * u, -1.)
    limb2(Cf, [sL, el, w], [.60 * u, .46 * u, .38 * u], pal['skin'], pal['shade'], pal['line'], k, 750, 1.)
    d1 = (w - el) / (np.hypot(*(w - el)) + 1e-9)
    hand_open(Cf, w, d1, .85 * u, pal['skin'], pal['shade'], pal['line'], k, 790, spread=.6, curl=.6)
    el2, w2 = _ik(sR, reach, 1.15 * u, 1.10 * u, 1.)
    limb2(Cf, [sR, el2, w2], [.60 * u, .46 * u, .36 * u], pal['skin'], pal['shade'], pal['line'], k, 760, -1.)
    dd = (w2 - el2) / (np.hypot(*(w2 - el2)) + 1e-9)
    hand_open(Cf, w2, dd, .95 * u, pal['skin'], pal['shade'], pal['line'], k, 770, spread=1.5)
    for sv, sg in ((sR, -1), (sL, 1)):
        cs = spl(np.array([sv + [-.34 * u, -.16 * u], sv + [.34 * u, -.20 * u], sv + [.42 * u * sg, .44 * u], sv + [-.28 * u * sg, .48 * u]]), True, n=4)
        Cf.fill(cs, pal['tunic']); Cf.fill(cs, pal['tunic_sh'], .45 if sg < 0 else 0.); outline(Cf, cs, 2.2 * k, INK, 765 + sg)
    return dict(neck=N, head=N + np.array([.10, -1.02]) * u, hand=w2 + dd * .9 * u, seat=seat)


def tendrils(f, axis_top, axis_bot, r, n=3, seed=0):
    """helical fire ribbons from the god's fingertips down round the boy: -> (back segments, front segments) lists of (P, w)"""
    t = f / 24.; back, front = [], []
    for i in range(n):
        ph = 2 * math.pi * i / n + t * 2.6; s_ = np.linspace(0, 1, 90)
        th = ph + s_ * (2.6 + .3 * i) * math.pi
        ax = np.asarray(axis_top, float) * (1 - s_[:, None]) + np.asarray(axis_bot, float) * s_[:, None]
        rr = r * (1.25 - .65 * s_ + .25 * np.sin(s_ * math.pi)) * (1 + .08 * np.sin(s_ * 17 + t * 5 + i))
        P = ax + np.c_[rr * np.cos(th), .18 * rr * np.sin(th)]
        fr = np.sin(th) > 0
        wv = (1 - s_) ** .6 * (.4 + .6 * np.sin(np.clip(s_ * 4, 0, 1) * math.pi / 2))
        j = 0
        while j < len(s_) - 1:
            k_ = j
            while k_ + 1 < len(s_) and fr[k_ + 1] == fr[j]: k_ += 1
            if k_ - j >= 2: (front if fr[j] else back).append((P[j:k_ + 1], wv[j:k_ + 1].mean()))
            j = k_ + 1
    return back, front


# ------------------------------------------------------------------------------------------------ young Kratos from behind
KSK = dict(skin='#b8754a', shade='#4a2a22', deep='#2a1614', lite='#e8a06a', line='#120a0e', rim='#ffe2b0', rim2='#ff8a3a', cool='#3a4a7a',
           tunic='#7a2418', tunic_sh='#3a0e0c', tunic_lit='#b8462a', blush='#c87060', lip='#8a4a3a', lip_hi='#c87a62', hair='#1a100c',
           hair2='#3a2418', white='#e8dccc', white_sh='#9a8070', iris='#3a1c10', iris2='#7a4020', pupil='#0a0606', crease='#4a2418', brow='#120a08',
           stub=(.74, .76, .92), mark='#b3161c', mark_sh='#7a0c12', mark_edge='#6e0b10')


def kratos_back(hx, hy, s, reach, L=(.85, .15, .35), yaw=math.pi - .55, pitch=-.38, roll=.06, seed=800, tiptoe=0.):
    """young Kratos seen from behind: shaved head turned up-right (his right ear and the edge of his cheek and angry brow show),
    a red-brown tunic, the right arm stretched up to `reach` with the hand open.  -> dict(body, head, hand) premult layers + points"""
    k = s / 300. * 2.2
    pal = KSK
    C = Cel()
    sy = hy + 1.30 * s - tiptoe * .25 * s
    nk = spl(np.array([(hx - .40 * s, hy + .55 * s), (hx - .44 * s, sy), (hx + .52 * s, sy), (hx + .44 * s, hy + .55 * s)]), True, n=5)
    sR = np.array([hx + 1.30 * s, sy + .05 * s - .35 * s * tiptoe]); sL = np.array([hx - 1.35 * s, sy + .30 * s])
    back = spl(np.array([(hx - .5 * s, sy - .12 * s), sL + [-.10 * s, -.05 * s], sL + [-.55 * s, .55 * s], (hx - 2.1 * s, H + 60), (hx + 2.2 * s, H + 60),
                         sR + [.55 * s, .85 * s], sR + [.35 * s, -.10 * s], sR + [-.10 * s, -.32 * s], (hx + .5 * s, sy - .14 * s)]), True, (3, 4), n=6)
    # neck
    C.fill(nk, pal['skin']); C.clip(nk); C.fill(np.array([(hx - .6 * s, hy), (hx + .05 * s, hy), (hx - .05 * s, sy + 10), (hx - .6 * s, sy + 10)]), pal['shade']); C.unclip()
    outline(C, nk, 3.2 * k, pal['line'], seed)
    # back in the tunic: shadow side left (moon), brazier-lit plane right, folds, the shoulder knot
    C.fill(back, pal['tunic']); C.clip(back)
    C.fill(np.array([(hx - 3 * s, sy - s), (hx + .15 * s, sy - s), (hx - .05 * s, H + 80), (hx - 3 * s, H + 80)]), pal['tunic_sh'])
    C.fill(spl(np.array([sR + [-.2 * s, .2 * s], sR + [.5 * s, .6 * s], sR + [.55 * s, 2.0 * s], sR + [.05 * s, 1.4 * s]]), True, n=5), pal['tunic_lit'], .9)
    for j, (a, b) in enumerate((((hx - .9 * s, sy + .6 * s), (hx - 1.1 * s, H + 40)), ((hx + .3 * s, sy + .5 * s), (hx + .5 * s, H + 40)), ((hx + 1.0 * s, sy + .9 * s), (hx + 1.4 * s, H + 40)))):
        C.line(spl(np.array([a, ((a[0] + b[0]) / 2 + .1 * s, (a[1] + b[1]) / 2), b]), n=6), 3.0 * k, pal['tunic_sh'], taper=(.3, .3), seed=seed + 10 + j, alpha=.8)
    C.unclip()
    C.line(spl(np.array([(hx - .30 * s, sy + .05 * s), (hx + .3 * s, sy + .20 * s), sR + [-.1 * s, .25 * s]]), n=6), 2.6 * k, pal['tunic_sh'], taper=(.3, .3), seed=seed + 14)
    nl = spl(np.array([(hx - .62 * s, sy - .02 * s), (hx - .10 * s, sy + .22 * s), (hx + .55 * s, sy + .12 * s), (hx + .70 * s, sy - .06 * s)]), n=8)   # the tunic's neckline hem
    C.line(nl, .16 * s, pal['tunic_sh'], taper=(.2, .2), seed=seed + 15, alpha=.9)
    C.line(nl + [0, .10 * s], 2.4 * k, pal['line'], taper=(.2, .2), seed=seed + 16, alpha=.8)
    kn = sL + [.20 * s, -.02 * s]                                                         # the shoulder knot on the left shoulder
    C.fill(spl(np.array([kn + [-.22 * s, -.10 * s], kn + [.20 * s, -.14 * s], kn + [.24 * s, .12 * s], kn + [-.18 * s, .16 * s]]), True, n=4), pal['tunic_sh'])
    for j in range(3): C.line(spl(np.array([kn + [.0, .1 * s], kn + [(-.3 + .3 * j) * s, .55 * s], kn + [(-.4 + .35 * j) * s, .95 * s]]), n=5), 2.2 * k, pal['tunic_sh'], taper=(.3, .5), seed=seed + 17 + j, alpha=.8)
    outline(C, back, 4.0 * k, pal['line'], seed + 1)
    body = C.layer()
    # the raised right arm and open hand (drawn over the back)
    A_ = Cel()
    s1 = sR + [-.05 * s, .10 * s]; dv = np.asarray(reach, float) - s1; dl = np.hypot(*dv)
    reach = s1 + dv / dl * min(dl, .94 * 2.9 * s)                         # never locked straight: the elbow always shows
    el, w = _ik(s1, reach, 1.50 * s, 1.40 * s, 1.)
    s0 = sR + [-.05 * s, .15 * s]
    J = np.array([s0, el, w]); du_ = (el - s0) / np.hypot(*(el - s0)); dv_ = (w - el) / np.hypot(*(w - el))
    Jm = np.array([s0, s0 + (el - s0) * .55, el, el + (w - el) * .35, w])                   # biceps swell, elbow, forearm swell, wrist
    limb2(A_, Jm[[0, 2, 4]], [.98 * s, .62 * s, .46 * s], pal['skin'], pal['shade'], pal['line'], k * 1.5, seed + 20, -1., lw=2.3)
    mus = spl(np.array([el + (s0 - el) * .15 + np.array([-du_[1], du_[0]]) * .26 * s, s0 + (el - s0) * .45 + np.array([-du_[1], du_[0]]) * .40 * s, s0 + (el - s0) * .80 + np.array([-du_[1], du_[0]]) * .30 * s]), n=6)
    A_.line(mus, 2.4 * k, pal['shade'], taper=(.3, .3), seed=seed + 23, alpha=.7)
    eb = el + np.array([dv_[1], -dv_[0]]) * .30 * s                                            # the point of the elbow
    A_.line(spl(np.array([eb - du_ * .12 * s, eb, eb + dv_ * .14 * s]), n=5), 2.6 * k, pal['line'], taper=(.3, .3), seed=seed + 24, alpha=.8)
    A_.line(spl(np.array([el + dv_ * .25 * s + np.array([-dv_[1], dv_[0]]) * .12 * s, el + dv_ * .85 * s + np.array([-dv_[1], dv_[0]]) * .16 * s]), n=4), 2.2 * k, pal['shade'], taper=(.3, .3), seed=seed + 25, alpha=.6)
    du = (el - s0) / np.hypot(*(el - s0)); nu = np.array([-du[1], du[0]])
    sl = spl(np.array([s0 - du * .35 * s + nu * .62 * s, s0 + du * .62 * s + nu * .55 * s, s0 + du * .70 * s - nu * .52 * s, s0 - du * .30 * s - nu * .70 * s]), True, (1, 2), n=5)
    A_.fill(sl, pal['tunic']); A_.clip(sl); A_.fill(np.array([s0 - du * s + nu * s * .05, s0 + du * s + nu * s * .05, s0 + du * s + nu * s, s0 - du * s + nu * s]), pal['tunic_sh']); A_.unclip()
    outline(A_, sl, 3.0 * k, pal['line'], seed + 30)
    dd = (w - el) / (np.hypot(*(w - el)) + 1e-9)
    hand_open(A_, w, dd, 1.20 * s, pal['skin'], pal['shade'], pal['line'], k * 1.3, seed + 40, spread=1.75)
    arm = A_.layer()
    # head (back three-quarter): no face, the right ear, the stubble, a hint of the furrowed brow at the cheek edge
    hd = Y.KidHead(hx, hy, s, yaw, pitch, roll, Y.KRATOS8)
    x0, y0, col, A, ask, Q = hd.shade_local(L, pal, seed, t_sh=.10, t_li=.80)
    st = Y.stubble(Q); gy_, gx_ = np.gradient(st); fw = np.abs(gx_) + np.abs(gy_) + 1e-4; a_st = np.clip(st / fw + .5, 0, 1)[..., None] * .9
    col = col * (1 - a_st) + col * np.asarray(pal['stub'], f32) * a_st
    hh, ww = A.shape; face = np.zeros((H, W, 4), f32); face[y0:y0 + hh, x0:x0 + ww, :3] = col * A[..., None]; face[y0:y0 + hh, x0:x0 + ww, 3] = A
    from motor.kit import contours
    from kr import bebek_ciz as BB
    Ct = max(contours(A, min_len=40), key=len) + [x0, y0]
    E = Cel(); Fe = Cel()
    for sg in (-1, 1):                                                  # ears seen from behind: the back of the shell, one crease
        q = hd.P3(np.array([(sg * .90, .02, -.28), (sg * 1.10, .00, -.40), (sg * 1.16, -.16, -.42), (sg * 1.08, -.32, -.34), (sg * .92, -.34, -.22)]))
        cz = (hd.R @ np.array([sg * 1.0, -.15, -.3]))[2]
        if cz > .5: continue
        O = spl(q, True, n=5); tgt = Fe if cz < -.1 else E
        tgt.fill(O, pal['skin']); tgt.fill(spl(q[[0, 1, 2, 3]] * .55 + q.mean(0) * .45, True, n=4), pal['shade'], .8)
        tgt.line(spl(q[1:4] * .7 + q.mean(0) * .3, n=4), 2.4 * hd.k * 1.1, pal['crease'], taper=(.3, .3), seed=seed + 52 + sg)
        outline(tgt, O, 3.6 * hd.k * 1.1, pal['line'], seed + 50 + sg)
    C2 = Cel(); C2.clip(Ct)
    br = hd.S(BB.mirx([(.10, .20), (.26, .25), (.44, .22)], -1), .05, n=8)              # his right brow, peeking past the cheek
    C2.line(br, .07 * s, pal['brow'], taper=(.1, .8), press=.2, seed=seed + 60)
    C2.unclip()
    outline(C2, Ct, 4.6 * k, pal['line'], seed + 61, tremor=.25)
    lay = C2.layer(); face = hizli.kat4(face, lay)
    le = Fe.layer(); face = hizli.kat4(face, le)
    return dict(body=body, arm=arm, ears=E.layer(), head=face, hand=w + dd * .9 * s, hd=hd)
