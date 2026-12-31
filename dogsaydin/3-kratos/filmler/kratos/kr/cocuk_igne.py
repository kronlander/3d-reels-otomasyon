"""k12 helpers: the tattooist's old hand holding a bronze needle in a pen grip (screen px, cel, lamp-lit), and the teen Kratos's
slimmer neck and shoulders (drawn under kr.kratos.draw(..., body=None) so the head sits on a fifteen-year-old, not the adult bust).

    hand_needle(C, tip, ang, U, lift=0., seed=0) -> dict(hand=poly)   tip = needle point, ang = needle direction FROM the tip toward
                                                                       the hand (radians, screen), U = size unit (px)
    teen_neck(C, fx, s, pal)                                         -> polygon"""
import numpy as np, math
from motor.ink import Cel, spl
from motor.kit import outline
from motor.paint import rgb

INK = '#1b0d10'
HP = dict(skin='#8a5232', shade='#4a2418', lite='#d08a58', nail='#c89a7a', sleeve='#2a1612', sleeve_lit='#6a3422', bronze='#b5813a',
          bronze_d='#5a3a16', bronze_hi='#ffd590', bone='#d8c8a8', bone_sh='#8a7860', thread='#7a1a14')


def _cap(a, b, wa, wb, n=8):
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.hypot(*d) + 1e-9; d /= L; nn = np.array([-d[1], d[0]])
    u = np.linspace(0, 1, n)[:, None]; c = a + (b - a) * u; w = (wa + (wb - wa) * u) / 2
    ea = np.array([a - d * wa * .45 + nn * wa * .3 * s for s in (1, 0, -1)]); eb = np.array([b + d * wb * .45 + nn * wb * .3 * s for s in (-1, 0, 1)])
    return spl(np.vstack([(c + nn * w), eb, (c - nn * w)[::-1], ea]), True, n=3)


def _seg(C, Q, a, b, wa, wb, pal, k, seed, lit=1., nail=False):
    """one finger segment a -> b (local units) as a soft capsule, a lit strip on the back side, a knuckle crease at b"""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.hypot(*d); d /= L; n = np.array([-d[1], d[0]])
    sh = Q(_cap(a, b, wa, wb)); C.fill(sh, pal['skin']); C.clip(sh)
    C.fill(Q(np.array([a - n * wa, b - n * wb, b - n * wb * .1, a - n * wa * .1])), pal['shade'], .75)
    C.fill(Q(np.array([a + n * wa * .5, b + n * wb * .5, b + n * wb * .28, a + n * wa * .28])), pal['lite'], .55 * lit)
    C.unclip()
    if nail:
        nl = Q(spl(np.array([b - d * .55 + n * .38 * wb, b - d * .05 + n * .40 * wb, b + d * .10 + n * .10 * wb, b - d * .50 + n * .02 * wb]), True, n=3))
        C.fill(nl, pal['nail']); outline(C, nl, 1.4 * k, pal['shade'], seed + 3)
    outline(C, sh, 2.8 * k, INK, seed)
    return sh


def hand_needle(C, tip, ang, U, seed=0, pal=HP, k=1.):
    """an old tattooist's hand in a pen grip, seen from the thumb side: the index finger lies along the bone handle, the thumb presses
    from the near side, the middle finger supports it from below, the last two fingers curl in; the back of the hand with veins and
    spots; a loose sleeve with folds at the wrist.  tip = needle point (screen), ang = direction from the tip toward the hand,
    U = px per unit (the handle is 6.5 units)."""
    d = np.array([math.cos(ang), math.sin(ang)]); n = np.array([-d[1], d[0]])
    if n[1] > 0: n = -n
    T0 = np.asarray(tip, float)
    def Q(P):
        P = np.atleast_2d(np.asarray(P, float)); return T0 + np.outer(P[:, 0], d) * U + np.outer(P[:, 1], n) * U
    L1, L2 = 6.0, 6.0; OFF = 4.3                      # only ~1.7 units of needle show beyond the handle
    Qh = lambda P: Q(np.atleast_2d(np.asarray(P, float)) - [OFF, 0.])
    # sleeve: loose, falling away, folds bunched at the wrist
    sl = Qh(spl(np.array([(16.0, 3.6), (19.5, 5.4), (54, 9.6), (54, -9.0), (20.0, -5.0), (16.4, -3.4), (15.4, .2)]), True, (2, 3), n=6))
    C.fill(sl, pal['sleeve']); C.clip(sl)
    C.fill(Qh(np.array([(15, 2.2), (55, 5.2), (55, 11), (15, 11)])), pal['sleeve_lit'], .9)
    for j, (x0, y0, y1) in enumerate(((17.2, 3.4, -3.2), (19.6, 4.6, -1.0), (21.8, 1.5, -4.5), (24.5, 5.5, .5), (29.0, 2.0, -5.6), (33.5, 6.6, .8))):      # the sleeve runs on past the frame edge
        C.line(Qh(spl(np.array([(x0, y0), (x0 + .9, (y0 + y1) / 2 + .4), (x0 + .4, y1)]), n=6)), 2.4 * k, '#140a08', taper=(.3, .4), seed=seed + 1 + j, alpha=.85)
    C.unclip(); outline(C, sl, 3.0 * k, INK, seed + 2)
    # the back of the hand, rising from the knuckles to the wrist
    bh = Qh(spl(np.array([(11.6, 2.9), (13.8, 3.6), (16.4, 3.4), (16.8, -2.6), (14.6, -3.3), (12.4, -2.8), (11.2, .4)]), True, n=6))
    C.fill(bh, pal['skin']); C.clip(bh)
    C.fill(Qh(np.array([(10, -.4), (18, -.4), (18, -4), (10, -4)])), pal['shade'], .8)
    C.fill(Qh(spl(np.array([(12.2, 2.9), (16.4, 3.3), (16.4, 2.4), (12.6, 2.0)]), True, n=4)), pal['lite'], .6)
    for j, (P_) in enumerate((((12.8, 2.1), (14.3, 1.5), (16.6, 1.8)), ((13.2, .6), (14.8, .9), (16.6, .2)))):          # veins
        C.line(Qh(spl(np.array(P_), n=6)), 2.2 * k, pal['shade'], taper=(.3, .3), seed=seed + 6 + j, alpha=.7)
    for j, (x, y) in enumerate(((14.0, 2.6), (15.3, 1.2), (13.4, 1.0))):                                                  # age spots
        a_ = np.linspace(0, 2 * math.pi, 9)[:-1]; C.fill(Qh(np.c_[x + .22 * np.cos(a_), y + .16 * np.sin(a_)]), pal['shade'], .45)
    C.unclip(); outline(C, bh, 3.0 * k, INK, seed + 3)
    # the last two fingers curled in under the hand (knuckles only)
    for j, (c, r) in enumerate((((12.2, -2.6), 1.0), ((13.6, -3.1), .9))):
        a_ = np.linspace(0, 2 * math.pi, 14)[:-1]; P_ = Qh(np.c_[c[0] + r * np.cos(a_), c[1] + r * .8 * np.sin(a_)])
        C.fill(P_, pal['skin']); C.fill(Qh(np.c_[c[0] + r * .9 * np.cos(a_), c[1] - .25 + r * .6 * np.sin(a_)]), pal['shade'], .7); outline(C, P_, 2.6 * k, INK, seed + 10 + j)
    # the middle finger under the handle (behind it)
    _seg(C, Qh, (11.6, -1.9), (10.0, -1.55), 1.05, .95, pal, k, seed + 20, .5)
    _seg(C, Qh, (10.0, -1.55), (8.7, -.95), .95, .85, pal, k, seed + 21, .5, nail=False)
    # needle and handle
    nd = Qh(np.array([(OFF, 0), (L1, .20), (L1, -.20)])); C.fill(nd, pal['bronze']); C.fill(Qh(np.array([(OFF, 0), (L1, .20), (L1, .03)])), pal['bronze_hi'])
    C.line(Qh(np.array([(OFF + .1, 0), (L1, -.16)])), 1.4 * k, pal['bronze_d'], taper=(.1, .1), seed=seed + 30)
    hd_ = Qh(spl(np.array([(L1, .42), (L1 + L2, .62), (L1 + L2 + .35, 0), (L1 + L2, -.62), (L1, -.42)]), True, (0, 4), n=3)); C.fill(hd_, pal['bone']); C.clip(hd_)
    C.fill(Qh(np.array([(L1, -.08), (L1 + L2 + 1, -.08), (L1 + L2 + 1, -.8), (L1, -.8)])), pal['bone_sh'])
    for j in range(5): C.line(Qh(np.array([(L1 + .25 + .26 * j, .55), (L1 + .45 + .26 * j, -.55)])), 1.8 * k, pal['thread'], taper=(.1, .1), seed=seed + 31 + j)
    C.unclip(); outline(C, hd_, 2.2 * k, INK, seed + 36)
    # index finger along the top of the handle (three segments, knuckles, the nail at the tip)
    _seg(C, Qh, (12.4, 2.5), (10.6, 1.75), 1.25, 1.12, pal, k, seed + 40)
    _seg(C, Qh, (10.6, 1.75), (9.0, 1.05), 1.12, 1.0, pal, k, seed + 41)
    _seg(C, Qh, (9.0, 1.05), (7.6, .62), 1.0, .88, pal, k, seed + 42, nail=True)
    for (x, y) in ((10.6, 2.05), (9.0, 1.35)):                                                                              # wrinkles at the joints
        for j in range(3): C.line(Qh(np.array([(x - .25 + .2 * j, y + .45), (x - .1 + .2 * j, y - .05)])), 1.4 * k, pal['shade'], taper=(.3, .3), seed=seed + 44 + j, alpha=.8)
    # the thumb from the near side
    _seg(C, Qh, (13.4, -1.0), (11.2, -.75), 1.45, 1.25, pal, k, seed + 50)
    _seg(C, Qh, (11.2, -.75), (9.4, -.42), 1.25, 1.05, pal, k, seed + 51, nail=True)
    for j in range(3): C.line(Qh(np.array([(11.05 + .2 * j, -.2), (11.2 + .2 * j, -1.2)])), 1.4 * k, pal['shade'], taper=(.3, .3), seed=seed + 55 + j, alpha=.8)
    return dict(hand=bh, grip=Qh([(L1 + 2, 0)])[0])


def teen_neck(C, fx, s, pal, k=1., yaw=-.8, seed=0):
    """a fifteen-year-old's neck and shoulders under the head (fx = the head's projector), cel shaded: the sterno-mastoid as one
    shadow plane from behind the ear to the pit of the throat, the trapezius slope to the shoulder ball (lit top, shadow under), the
    collarbone; an exomis (Spartan work tunic) over the far shoulder, its edge running across the chest.  pal: skin/shade/lite/line"""
    P = lambda L: fx.P3(np.asarray(L, float))
    sk, sh, ln, li = pal['skin'], pal['shade'], pal['line'], pal['lite']
    deep = np.clip(np.asarray(sh) * .72, 0, 1)
    sho = spl(P([(-.70, -.50, -.30), (-.80, -1.15, -.40), (-1.45, -1.50, -.62), (-2.05, -1.80, -.72), (-2.45, -2.30, -.7), (-2.5, -3.9, -.7), (2.5, -3.9, -.5), (2.45, -2.30, -.5),
                 (2.10, -1.80, -.45), (1.45, -1.48, -.30), (.82, -1.15, -.18), (.70, -.50, -.20)]), True, (4, 5, 6, 7), n=6)
    C.fill(sho, sk); C.clip(sho)
    C.fill(P([(-3, -.3, -.5), (-.15, -.3, -.5), (-.05, -1.55, -.3), (-.6, -2.0, -.4), (-3, -2.2, -.6)]), sh)                      # the back of the neck + far side in shadow
    C.fill(spl(P([(.62, -.55, -.1), (.30, -1.10, .05), (.02, -1.58, .12), (.30, -1.60, .1), (.72, -1.15, -.05)]), True, n=5), sh, .9)  # sterno-mastoid shadow plane
    C.fill(spl(P([(1.55, -1.70, -.3), (2.25, -1.95, -.4), (2.45, -2.45, -.45), (2.0, -2.60, -.3), (1.55, -2.20, -.2)]), True, n=5), li, .85)   # the shoulder ball, lit top
    C.fill(spl(P([(1.55, -2.45, -.2), (2.45, -2.55, -.45), (2.5, -3.2, -.45), (1.7, -3.0, -.2)]), True, n=5), deep, .7)                     # ... and its underside
    C.line(spl(P([(.80, -1.18, -.18), (1.30, -1.45, -.28), (1.95, -1.78, -.40)]), n=6), 3.0 * k, ln, taper=(.3, .6), seed=seed + 1, alpha=.75)       # trapezius slope
    C.line(spl(P([(.10, -1.68, .15), (.70, -1.80, .08), (1.40, -1.86, -.08)]), n=6), 2.6 * k, ln, taper=(.4, .5), seed=seed + 2, alpha=.65)          # collarbone
    C.line(spl(P([(1.55, -2.15, -.25), (1.75, -2.65, -.25), (1.65, -3.2, -.2)]), n=6), 2.4 * k, ln, taper=(.4, .5), seed=seed + 3, alpha=.55)        # deltoid front edge
    ex = spl(P([(-.95, -1.25, -.40), (-.40, -1.75, .05), (.40, -2.30, .10), (1.10, -2.95, -.05), (1.40, -3.9, -.2), (-2.6, -3.9, -.6), (-2.5, -2.2, -.7), (-1.8, -1.6, -.6)]), True, (4, 5), n=6)
    C.fill(ex, pal.get('cloth', '#9a3422')); C.clip(ex)
    C.fill(P([(-3, -1.9, -.6), (-1.2, -1.9, -.4), (-.6, -4, -.2), (-3, -4, -.6)]), pal.get('cloth_sh', '#5a1c12'), .9)
    C.fill(spl(P([(-.9, -1.3, -.4), (-.3, -1.8, .05), (.5, -2.4, .1), (.1, -2.6, .1), (-.6, -2.0, -.2)]), True, n=5), '#d8643a', .7)
    for j, (a_, b_) in enumerate((((-.6, -1.6), (.1, -3.8)), ((-.2, -2.0), (.6, -3.8)), ((-1.3, -1.7), (-1.0, -3.8)))):
        C.line(spl(P([(a_[0], a_[1], 0), ((a_[0] + b_[0]) / 2 + .15, (a_[1] + b_[1]) / 2, 0), (b_[0], b_[1], -.1)]), n=6), 2.8 * k, '#3a0e08', taper=(.3, .5), seed=seed + 10 + j, alpha=.8)
    C.unclip()
    C.line(spl(P([(-.95, -1.25, -.40), (-.40, -1.75, .05), (.40, -2.30, .10), (1.10, -2.95, -.05), (1.40, -3.9, -.2)]), n=10), .045 * s, '#5a1a10', taper=(.1, .1), seed=seed + 14, alpha=.95)   # the hem
    outline(C, ex, 3.0 * k, ln, seed + 15)
    C.unclip(); outline(C, sho, 3.6 * k, ln, seed + 8)
    return sho
