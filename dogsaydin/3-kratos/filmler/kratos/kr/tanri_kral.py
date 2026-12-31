"""k13 barbarian king: a huge back-lit warrior, three-quarter to screen right, a giant war hammer cocked high over his head.
Furs (shaggy mantle, cape, fur kilt), a horned helm with a nose guard (the face stays in shadow: only two dim glints), a braided
beard, leather harness and a bronze disc on the belt.  Drawn as flat cel shapes in local units (1 = his head height, origin =
belt centre, x to screen right, y UP), each part dark with lit strips from the lights given per frame (the low dusk sun behind
him, later the god's fire from above), tapered ink, then a hard rim.

    lay = draw(f, X, s, lights=[(dir2d_to_light, width_units, colour, alpha), ...], lift=0..1, flinch=0..1, seed=0)
X: local units -> screen px (np array (n, 2)), s = px per unit.  lift raises the hammer to the apex, flinch = his recoil on the tear."""
import math
import numpy as np
from motor import W, H
from motor.paint import rgb, f32
from motor.ink import Cel, spl
from motor.kit import outline, spike
from motor.karakter import rim
from motor.fx_core import h1

INK = '#120a0c'
PAL = dict(fur='#2e221f', fur_lt='#4a3830', fur_dk='#160f10', hide='#3a2622', leather='#2a1a17', skin='#3e2a24', skin_dk='#24171a',
           metal='#3a3436', metal_lt='#6a6264', bronze='#5a3c22', bronze_lt='#a87a44', horn='#5c5046', horn_dk='#2a2420', wood='#3a2518',
           haft_lt='#6a4a30', iron='#2c2a30', iron_lt='#5a5660', beard='#1c1416')


def A(*p): return np.array(p, float)


def rot(P, c, a):
    P = np.asarray(P, float) - c; cs, sn = math.cos(a), math.sin(a)
    return np.c_[P[:, 0] * cs - P[:, 1] * sn, P[:, 0] * sn + P[:, 1] * cs] + c


def cel(C, P, base, lights, s, deep=(), lines=(), lw=3., seed=0, ink=INK, outl=True, closed=True, hi=()):
    """flat base, a lit strip on each light's side (width in units), deep shapes, interior lines, ink outline"""
    P = np.asarray(P, float); C.clip(P); C.fill(P, base)
    for d2, w, col, al in lights:
        if al <= .01 or w <= 0: continue
        d2 = np.asarray(d2, float); d2 = d2 / (np.hypot(*d2) + 1e-9)
        C.fill([P, P - d2 * w * s], col, al, evenodd=True)
    for q, col, al in hi: C.fill(q, col, al)
    for q in deep: C.fill(q, PAL['fur_dk'], .85)
    for ln, wt in lines: C.line(spl(np.asarray(ln, float), n=8), lw * .6 * wt, ink, taper=(.3, .5), press=.4, seed=seed + 7, tremor=.25)
    C.unclip()
    if outl: outline(C, P, lw, ink, seed=seed, press=.35, tremor=.22, closed=closed)


def shag(C, edge, s, col, n=14, L=.35, seed=0, ink=INK, lw=2., out=(0., -1.), dark=None):
    """a shaggy fur fringe of spikes along a screen polyline, pointing roughly along `out` (screen dir)"""
    from motor.ink import resample
    E = resample(np.asarray(edge, float), max(2., np.hypot(*np.ptp(edge, 0)) / max(1, n)))
    o = np.asarray(out, float); o = o / (np.hypot(*o) + 1e-9)
    for i in range(len(E) - 1):
        a, b = E[i], E[i + 1]; m = (a + b) / 2; ln = L * s * (.6 + .8 * h1(seed, i, 1))
        tip = m + o * ln + np.array([(h1(seed, i, 2) - .5) * ln * .5, 0])
        S = spike(a - (b - a) * .25, tip, b + (b - a) * .25, .18, (h1(seed, i, 3) - .5) * .4, 8)
        C.fill(S, col if (dark is None or i % 3) else dark)
        C.line(S[: len(S) // 2 + 1], lw * .55, ink, taper=(.1, .4), press=.3, seed=seed + i)


def limb(C, P0, P1, w0, w1, col, lights, X, s, lw, seed, bulge=.55, lines=True):
    """a thick tapered limb segment P0 -> P1 (local units) as one cel shape"""
    dd = P1 - P0; L_ = np.hypot(*dd); u = dd / (L_ + 1e-9); nn = A(-u[1], u[0])
    Q = X(spl(np.array([P0 + nn * w0 - u * w0 * .35, P0 + u * L_ * .5 + nn * (w0 + w1) * bulge, P1 + nn * w1, P1 + u * w1 * .55, P1 - nn * w1,
                        P0 + u * L_ * .5 - nn * (w0 + w1) * (bulge - .03), P0 - nn * w0 - u * w0 * .35]), True, n=5))
    cel(C, Q, col, lights, s, lw=lw, seed=seed, lines=[(X(np.array([P0 + u * L_ * .3 + nn * w0 * .25, P0 + u * L_ * .7 + nn * w1 * .1])), .6)] if lines else ())
    return Q


def draw(f, X, s, lights, lift=1., flinch=0., seed=0, glint=1.):
    """-> premultiplied RGBA layer (H, W, 4).  X maps local units (y up) to screen px (perspective is the caller's)."""
    t = (f // 2 * 2) / 24.; k = s / 110.; lw = 4.8 * k; lwi = 3.0 * k
    br = .025 * math.sin(t * 2.1); sway = .05 * math.sin(t * 1.3); C = Cel()
    def LT(scale=1.): return [(d, w * scale, c, a) for d, w, c, a in lights]
    # pose: both hands high over the helm gripping the haft, the hammer head above and behind (lift 0 = still rising)
    hands = A(1.05 + .25 * (1 - lift) + .15 * flinch, 5.35 + .65 * lift - .20 * flinch)
    ang = math.radians(110 + 10 * lift - 12 * flinch); dvec = A(math.cos(ang), math.sin(ang)); nvec = A(-dvec[1], dvec[0])
    head_c = hands + dvec * 2.55
    sh_f, sh_n = A(-1.45, 2.75 + br), A(1.55, 2.65 + br)
    el_f = A(-1.75 + .15 * (1 - lift), 4.25 + .45 * lift); el_n = A(2.75 - .1 * lift + .1 * flinch, 4.05 + .55 * lift)
    # --- cape behind, trailing to screen left in the wind
    cape = X(spl(A((-1.6, 2.7), (-2.4, 1.6), (-3.0 - sway, -.4), (-3.5 - 2 * sway, -2.9), (-2.3, -3.25), (-1.2, -3.0), (-.6, -1.2), (-.4, .8), (-.6, 2.4)), True, n=6))
    cel(C, cape, PAL['hide'], LT(.6), s, lines=[(X(A((-1.9, 1.6), (-2.5, -.6), (-2.9, -2.6))), .8), (X(A((-1.3, .9), (-1.7, -1.4), (-1.6, -2.7))), .7)], lw=lw, seed=seed + 1)
    shag(C, X(A((-3.5 - 2 * sway, -2.9), (-2.9, -3.15), (-2.3, -3.25), (-1.7, -3.1), (-1.2, -3.0))), s, PAL['hide'], n=9, L=.35, seed=seed + 2, lw=lw, out=(0, 1))
    # --- far arm (his right), raised behind the head
    limb(C, sh_f, el_f, .78, .64, PAL['skin_dk'], LT(.5), X, s, lw, seed + 11)
    limb(C, el_f, hands + A(-.15, -.05), .64, .50, PAL['skin_dk'], LT(.5), X, s, lw, seed + 12)
    # --- legs to the frame bottom, fur wraps
    for sg, x0, x1, sd in ((-1, -.85, -1.55, 3), (1, .55, 1.35, 4)):
        P = X(spl(A((x0 - .75, -.2), (x0 + .75, -.2), (x1 + .66, -2.5), (x1 + .60, -5.2), (x1 - .60, -5.2), (x1 - .70, -2.5)), True, corners=(0, 1, 3, 4), n=5))
        cel(C, P, PAL['fur'] if sg < 0 else PAL['hide'], LT(.8), s, lines=[(X(A((x1 - .55, -2.6 + j * .45), (x1 + .55, -2.85 + j * .45))), .7) for j in range(4)], lw=lw, seed=seed + sd)
        for j in range(4):                                                   # leather bindings crossing the leg wraps
            ya = -2.2 - j * .7; C.line(X(A((x1 - .62, ya), (x1 + .6, ya - .45))), lwi * 1.3, PAL['leather'], taper=(.1, .1), seed=seed + sd * 10 + j)
            C.line(X(A((x1 - .62, ya + .05), (x1 + .6, ya - .40))), lwi * .5, '#6a4a3a', taper=(.2, .2), seed=seed + sd * 10 + j + 5, alpha=.7)
    # --- fur kilt with a ragged hem
    kilt = X(spl(A((-1.8, .25), (1.75, .25), (2.05, -1.0), (2.1, -1.75), (-2.0, -1.8), (-2.05, -.9)), True, corners=(0, 1, 3, 4), n=5))
    cel(C, kilt, PAL['fur'], LT(.9), s, lines=[(X(A((x, .1), (x * 1.1, -1.6))), .8) for x in (-1.2, -.5, .3, 1.1)], lw=lw, seed=seed + 5)
    shag(C, X(A((-2.0, -1.8), (-.6, -1.85), (.8, -1.8), (2.1, -1.75))), s, PAL['fur'], n=12, L=.40, seed=seed + 6, lw=lw, out=(0, 1), dark=PAL['fur_dk'])
    rk = np.random.default_rng(seed + 66)
    for j in range(34):                                                      # fur texture: short lighter tufts
        x0, y0 = rk.uniform(-1.8, 1.9), rk.uniform(-1.6, .1); C.line(X(A((x0, y0), (x0 + rk.uniform(-.1, .1), y0 - rk.uniform(.25, .5)))), lwi * .7, PAL['fur_lt'], taper=(.2, .8), seed=seed + 200 + j, alpha=.55)
    # --- torso: barrel chest and belly (front = screen right), harness, belt with a bronze disc
    yb = br
    torso = X(spl(A((-1.6, .2), (-1.95, 1.3), (-2.0, 2.4 + yb), (-1.2, 2.85 + yb), (.4, 2.9 + yb), (1.85, 2.6 + yb), (2.25, 1.7), (2.3, .9), (1.85, .2)), True, corners=(0, 8), n=6))
    cel(C, torso, PAL['skin'], LT(1.), s, deep=[X(spl(A((-1.6, .25), (-1.90, 1.3), (-1.4, 1.9), (-1.2, .9)), True, n=4))],
        lines=[(X(A((.4, 2.4), (1.2, 2.15), (2.0, 2.25))), 1.), (X(A((.6, 1.5), (1.5, 1.15), (2.15, 1.35))), .9), (X(A((-.2, 2.4), (-.1, 1.4), (.1, .6))), .7)], lw=lw, seed=seed + 7)
    cel(C, X(A((-1.5, 2.7), (-1.05, 2.75), (2.0, .55), (1.7, .35))), PAL['leather'], LT(.3), s, lw=lwi, seed=seed + 8)
    belt = X(spl(A((-1.8, -.25), (1.95, -.25), (2.05, .45), (-1.75, .45)), True, corners=(0, 1, 2, 3), n=3))
    cel(C, belt, PAL['leather'], LT(.3), s, lw=lwi, seed=seed + 9)
    a_ = np.linspace(0, 2 * math.pi, 26)[:-1]; disc = X(np.c_[1.1 + .44 * np.cos(a_) * .8, .10 + .44 * np.sin(a_)])
    cel(C, disc, PAL['bronze'], LT(.5) + [((-.5, -1), .10, PAL['bronze_lt'], .8)], s, lw=lwi, seed=seed + 10, lines=[(X(np.c_[1.1 + .26 * np.cos(a_[3:12]) * .8, .10 + .26 * np.sin(a_[3:12])]), .7)])
    # --- fur mantle over the shoulders
    mant = X(spl(A((-2.7, 2.0), (-2.95, 2.75), (-2.3, 3.35), (-1.0, 3.55), (.5, 3.45), (1.8, 3.2), (2.65, 2.6), (2.5, 1.95), (1.3, 2.15), (0., 2.25), (-1.4, 2.1)), True, n=6))
    cel(C, mant, PAL['fur'], LT(1.1), s, deep=[X(spl(A((-2.1, 2.1), (-1.2, 2.2), (0, 2.35), (1.2, 2.25), (2.3, 2.05), (2.1, 2.4), (0, 2.7), (-2.2, 2.5)), True, n=4))],
        lines=[(X(A((x, 3.2), (x + .15, 2.45))), .7) for x in (-1.9, -1.1, -.3, .6, 1.5)], lw=lw, seed=seed + 15)
    shag(C, X(A((-2.7, 2.0), (-1.4, 2.05), (0., 2.2), (1.3, 2.1), (2.5, 1.95))), s, PAL['fur'], n=14, L=.45, seed=seed + 16, lw=lw, out=(.1, 1), dark=PAL['fur_dk'])
    shag(C, X(A((-2.95, 2.75), (-2.3, 3.35), (-1.0, 3.55), (.5, 3.45), (1.8, 3.2), (2.65, 2.6))), s, PAL['fur'], n=13, L=.34, seed=seed + 17, lw=lw, out=(0, -1))
    for j in range(40):
        x0 = rk.uniform(-2.5, 2.4); y0 = rk.uniform(2.2, 3.3)
        C.line(X(A((x0, y0), (x0 + rk.uniform(-.12, .12), y0 - rk.uniform(.2, .45)))), lwi * .7, PAL['fur_lt'], taper=(.2, .8), seed=seed + 300 + j, alpha=.6)
    # --- head: braided beard, the face in shadow under the brim, horned helm with a nose guard
    hc = A(.40, 3.95 + br)
    beard = X(spl(np.array([hc + (-.45, -.25), hc + (.6, -.20), hc + (.8, -.75), hc + (.6, -1.55), hc + (.3, -1.95), hc + (.05, -1.45), hc + (-.35, -.9)]), True, n=6))
    cel(C, beard, PAL['beard'], LT(.5), s, lines=[(X(np.array([hc + (.1 + .15 * j, -.4), hc + (.15 + .1 * j, -1.3)])), .7) for j in range(3)], lw=lw, seed=seed + 18)
    for j, (bx, by) in enumerate(((.2, -1.5), (.5, -1.4))):
        cel(C, X(np.array([hc + (bx - .09, by), hc + (bx + .09, by), hc + (bx + .06, by - .75), hc + (bx - .06, by - .75)])), PAL['beard'], LT(.3), s, lw=lwi, seed=seed + 19 + j)
        C.fill(X(np.array([hc + (bx - .1, by - .35), hc + (bx + .1, by - .35), hc + (bx + .1, by - .45), hc + (bx - .1, by - .45)])), PAL['bronze_lt'], .9)
    face = X(spl(np.array([hc + (-.55, .25), hc + (.68, .3), hc + (.78, -.25), hc + (.48, -.45), hc + (-.4, -.35)]), True, n=5))
    cel(C, face, PAL['skin_dk'], LT(.25), s, lw=lw, seed=seed + 21)
    for ex in (.15, .53):
        e = hc + (ex, .02); a2 = np.linspace(0, 2 * math.pi, 10)[:-1]
        C.fill(X(np.c_[e[0] + .07 * np.cos(a2), e[1] + .035 * np.sin(a2)]), '#e0a060', .6 * glint)
    for sg, root, mid, tip, sd in ((-1, hc + (-.45, .45), hc + (-1.6, .55), hc + (-1.8, 1.6), 22), (1, hc + (.78, .5), hc + (1.7, .75), hc + (1.8, 1.8), 23)):
        cv = spl(np.array([root, mid, tip]), n=10); T = np.gradient(cv, axis=0); T /= np.hypot(*T.T)[:, None] + 1e-9; Nn = np.c_[-T[:, 1], T[:, 0]]
        wv = np.linspace(.32, .02, len(cv))[:, None]; P = X(np.vstack([cv + Nn * wv, (cv - Nn * wv)[::-1]]))
        cel(C, P, PAL['horn'], LT(.35), s, lines=[(X(np.array([cv[i] + Nn[i] * wv[i, 0], cv[i] - Nn[i] * wv[i, 0]])), .6) for i in (3, 6, 9, 12)], lw=lw, seed=seed + sd)
    helm = X(spl(np.array([hc + (-.64, .12), hc + (-.62, .55), hc + (-.25, .95), hc + (.32, 1.0), hc + (.75, .72), hc + (.84, .18)]), True, corners=(0, 5), n=6))
    cel(C, helm, PAL['metal'], LT(.5), s, lw=lw, seed=seed + 24, lines=[(X(np.array([hc + (.05, .97), hc + (.12, .15)])), .8)],
        hi=[(X(np.array([hc + (-.3, .86), hc + (.25, .96), hc + (.2, .84), hc + (-.25, .76)])), PAL['metal_lt'], .5)])
    cel(C, X(np.array([hc + (-.72, .05), hc + (.92, .10), hc + (.92, .26), hc + (-.70, .22)])), PAL['metal'], LT(.2), s, lw=lwi, seed=seed + 25)
    cel(C, X(np.array([hc + (.42, .2), hc + (.58, .2), hc + (.55, -.40), hc + (.46, -.44)])), PAL['metal'], LT(.2), s, lw=lwi, seed=seed + 26)
    # --- the hammer: haft from the pommel past the hands up to a huge iron head
    p0 = hands - dvec * 1.0; p1 = head_c
    cel(C, X(np.array([p0 + nvec * .17, p1 + nvec * .17, p1 - nvec * .17, p0 - nvec * .17])), PAL['wood'], LT(.25), s, lw=lwi, seed=seed + 13,
        hi=[(X(np.array([p0 + nvec * .02, p1 + nvec * .02, p1 + nvec * .11, p0 + nvec * .11])), PAL['haft_lt'], .5)])
    cel(C, X(np.array([p0 + nvec * .22 - dvec * .1, p0 + nvec * .22 + dvec * .15, p0 - nvec * .22 + dvec * .15, p0 - nvec * .22 - dvec * .1])), PAL['iron'], LT(.2), s, lw=lwi, seed=seed + 31)
    hb = [head_c + dvec * .80 + nvec * 1.60, head_c + dvec * 1.02 + nvec * 1.10, head_c + dvec * 1.02 - nvec * 1.10, head_c + dvec * .80 - nvec * 1.60,
          head_c - dvec * .80 - nvec * 1.60, head_c - dvec * 1.02 - nvec * 1.10, head_c - dvec * 1.02 + nvec * 1.10, head_c - dvec * .80 + nvec * 1.60]
    spk = [head_c + dvec * 1.0 - nvec * .14, head_c + dvec * 1.8, head_c + dvec * 1.0 + nvec * .14]
    cel(C, X(np.array(spk)), PAL['iron'], LT(.3), s, lw=lwi, seed=seed + 32)
    cel(C, X(np.array(hb)), PAL['iron'], LT(.45), s, lw=lw * 1.1, seed=seed + 14,
        lines=[(X(np.array([head_c + dvec * 1.02 + nvec * .6, head_c - dvec * 1.02 + nvec * .6])), .9), (X(np.array([head_c + dvec * 1.02 - nvec * .65, head_c - dvec * 1.02 - nvec * .65])), .9)],
        hi=[(X(np.array([head_c + dvec * .80 + nvec * 1.60, head_c + dvec * 1.02 + nvec * 1.10, head_c - dvec * 1.02 + nvec * 1.10, head_c - dvec * .80 + nvec * 1.60])), PAL['iron_lt'], .6)])
    # --- near arm (his left) up to the haft, fur bracer, fists round the haft
    limb(C, sh_n, el_n, .80, .64, PAL['skin'], LT(.8), X, s, lw, seed + 27)
    limb(C, el_n, hands + A(.1, -.05), .64, .50, PAL['skin'], LT(.8), X, s, lw, seed + 28)
    bra = el_n + (hands - el_n) * .5; dd = hands - el_n; u = dd / np.hypot(*dd); nn = A(-u[1], u[0])
    cel(C, X(np.array([bra + nn * .66 - u * .35, bra + nn * .58 + u * .45, bra - nn * .58 + u * .45, bra - nn * .66 - u * .35])), PAL['fur'], LT(.4), s, lw=lwi, seed=seed + 29)
    a2 = np.linspace(0, 2 * math.pi, 16)[:-1]
    for j, hpos in enumerate((hands - dvec * .40, hands + dvec * .12)):
        fist = X(np.c_[hpos[0] + .40 * np.cos(a2) * 1.15, hpos[1] + .36 * np.sin(a2)])
        cel(C, fist, PAL['skin'] if j else PAL['skin_dk'], LT(.5), s, lw=lw, seed=seed + 30 + j, lines=[(X(np.array([hpos + (-.25, .15), hpos + (.05, .27), hpos + (.3, .15)])), .7)])
    return C.layer()


# ------------------------------------------------------------------ k13: the king as a corner shape
def _fur(C, P, base, dark, light, seed, k, flow=(0., 1.), n=None, L=(16, 40)):
    """painted fur inside polygon P: base fill, then many short tapered strokes along `flow` in darker and lighter tones"""
    P = np.asarray(P, float); C.clip(P); C.fill(P, base)
    x0, y0 = P.min(0); x1, y1 = P.max(0); r = np.random.default_rng(seed)
    n = n or int(np.clip((x1 - x0) * (y1 - y0) / (260 * k * k), 40, 900))
    fl = np.asarray(flow, float); fl = fl / (np.hypot(*fl) + 1e-9)
    for i in range(n):
        q = np.array([r.uniform(x0, x1), r.uniform(y0, y1)]); ln = r.uniform(*L) * k
        d = fl + r.normal(0, .25, 2); d = d / (np.hypot(*d) + 1e-9); bend = np.array([-d[1], d[0]]) * r.uniform(-.25, .25) * ln
        S = np.array([q, q + d * ln * .5 + bend, q + d * ln])
        C.line(spl(S, n=4), r.uniform(1.6, 3.4) * k, dark if r.random() < .62 else light, taper=(.25, .9), press=.3, seed=seed + i, alpha=r.uniform(.5, .9))
    C.unclip()


def corner(f, Pt, z, lift=1., flinch=0., seed=0):
    """k13: only a part of the king, filling the upper-left corner, dark against the bright dusk: the fur mantle over his
    shoulder, the horned helm at the frame edge, his huge arm raised with a fur bracer, the war hammer up against the sky.
    Pt: world px (n, 2) -> screen px; z = camera zoom (px scale).  lift 0..1 raises the arm to the top, flinch = recoil on the tear.
    -> premultiplied RGBA (no rim: the shot adds the rims from its lights)"""
    k = z; lw = 4.4 * k; C = Cel(); r = np.random.default_rng(seed)
    t = (f // 2) / 12.; sw = 4 * math.sin(t * 1.7)
    ang = math.radians(-16 * (1 - lift) + 5 * flinch)                        # the whole arm rotates about the shoulder
    SH = A(330, 610)
    def R_(P): return Pt(rot(np.asarray(P, float), SH, ang))
    # mantle: the fur over shoulder and back, shaggy top edge
    M_ = A((-60, 1140), (-60, 470), (40, 440), (150, 455), (250, 505), (345, 575), (420, 680), (465, 820), (495, 980), (515, 1140)) + A(0, sw)
    Mp = Pt(spl(M_, True, n=6))
    _fur(C, Mp, '#2a1a16', '#110a0a', '#5a3626', seed + 1, k, flow=(.35, 1.), n=700)
    shag(C, Pt(M_[1:9]), 46 * k, PAL['fur'], n=26, L=.55, seed=seed + 2, lw=lw * .8, out=(.75, -.65), dark=PAL['fur_dk'])
    outline(C, Mp, lw, INK, seed=seed + 3)
    # helm at the frame edge: iron dome, bronze band, a big curved horn up and out (the far horn hidden)
    hc = A(105, 390) + A(0, sw * .6)
    a_ = np.linspace(math.pi * .95, math.pi * 2.05, 30)
    dome = np.vstack([np.c_[hc[0] + 130 * np.cos(a_), hc[1] + 112 * np.sin(a_)], [hc + (130, 40), hc + (-135, 40)]])
    Hp = Pt(dome); C.clip(Hp); C.fill(Hp, PAL['iron']); C.fill(Pt(np.c_[hc[0] + 130 * np.cos(a_) + 18, hc[1] + 112 * np.sin(a_) + 22]), '#1a1618', .9)
    C.fill(Pt(np.array([hc + (-140, 0), hc + (140, 0), hc + (140, 40), hc + (-140, 40)])), PAL['bronze'])
    for j in range(5):
        c = hc + (-100 + 50 * j, 20); C.fill(Pt(np.c_[c[0] + 7 * np.cos(a_ * 2), c[1] + 7 * np.sin(a_ * 2)]), PAL['bronze_lt'], .8)
    C.unclip(); outline(C, Hp, lw, INK, seed=seed + 4)
    hn = spl(np.array([hc + (95, -40), hc + (170, -95), hc + (215, -175), hc + (205, -250), hc + (180, -285)]), n=10)
    tg = np.gradient(hn, axis=0); tg /= np.hypot(*tg.T)[:, None] + 1e-9; nn = np.c_[-tg[:, 1], tg[:, 0]]; wd = np.linspace(30, 2, len(hn))
    Hn = Pt(np.vstack([hn + nn * wd[:, None], (hn - nn * wd[:, None])[::-1]]))
    C.clip(Hn); C.fill(Hn, PAL['horn_dk']); 
    for j in range(6):
        u = .12 + .13 * j; i0 = int(u * (len(hn) - 1)); C.line(Pt(np.array([hn[i0] + nn[i0] * wd[i0], hn[i0] - nn[i0] * wd[i0]])), 2.2 * k, '#4a3e34', taper=(.2, .2), seed=seed + 40 + j)
    C.unclip(); outline(C, Hn, lw * .9, INK, seed=seed + 5)
    # the arm: upper arm up-right to the elbow, forearm back up to the fist; huge, with a fur bracer; skin in deep shadow
    EL = A(565, 470); WR = A(505, 285); FI = A(490, 220)
    def seg(P0, P1, w0, w1, sd):
        d = P1 - P0; Ln = np.hypot(*d); u = d / Ln; n_ = A(-u[1], u[0])
        Q = spl(np.array([P0 + n_ * w0 - u * w0 * .3, P0 + u * Ln * .45 + n_ * (w0 + w1) * .58, P1 + n_ * w1, P1 + u * w1 * .5, P1 - n_ * w1,
                          P0 + u * Ln * .45 - n_ * (w0 + w1) * .56, P0 - n_ * w0 - u * w0 * .3]), True, n=6)
        Qp = R_(Q); C.clip(Qp); C.fill(Qp, PAL['skin_dk']); C.fill(R_(Q + n_ * w0 * .55), '#1a1012', .7); C.unclip(); outline(C, Qp, lw, INK, seed=seed + sd)
        return Q
    seg(SH + A(-10, 20), EL, 92, 78, 10)
    C.line(R_(spl(np.array([SH + (40, -10), SH + (120, -95), EL + (-30, 10)]), n=6)), 2.6 * k, INK, taper=(.3, .5), seed=seed + 11, alpha=.8)   # biceps line
    seg(EL, WR, 76, 64, 12)
    d = WR - EL; u = d / np.hypot(*d); n_ = A(-u[1], u[0]); m0 = EL + d * .25
    Br = np.array([m0 + n_ * 92, WR + n_ * 80 + u * 10, WR - n_ * 80 + u * 10, m0 - n_ * 92])
    _fur(C, R_(Br), '#2a1a16', '#110a0a', '#5a3626', seed + 13, k, flow=tuple(-u), n=220, L=(12, 28))
    shag(C, R_(np.array([m0 + n_ * 92, m0 - n_ * 92])), 30 * k, PAL['fur'], n=8, L=.5, seed=seed + 14, lw=lw * .7, out=tuple(R_(np.array([m0 - u * 50]))[0] - R_(np.array([m0]))[0]), dark=PAL['fur_dk'])
    outline(C, R_(Br), lw, INK, seed=seed + 15)
    C.line(R_(np.array([WR + n_ * 82, WR - n_ * 82])), 9 * k, PAL['bronze'], taper=(0, 0), seed=seed + 16)
    # the haft through the fist, up and out to the hammer head against the sky
    hu = A(.58, -.82); hu = hu / np.hypot(*hu); hn_ = A(-hu[1], hu[0])
    p0 = FI - hu * 200; p1 = FI + hu * 165
    haft = np.array([p0 + hn_ * 19, p1 + hn_ * 17, p1 - hn_ * 17, p0 - hn_ * 19])
    C.fill(R_(haft), PAL['wood']); outline(C, R_(haft), lw * .9, INK, seed=seed + 17)
    for j in range(6):
        c = FI - hu * (120 + 14 * j); C.line(R_(np.array([c + hn_ * 21, c - hn_ * 21 - hu * 8])), 6 * k, PAL['leather'], taper=(0, 0), seed=seed + 18 + j)
    C.fill(R_(np.c_[p0[0] - hu[0] * 20 + 26 * np.cos(a_ * 2), p0[1] - hu[1] * 20 + 26 * np.sin(a_ * 2)]), PAL['bronze'])
    hc2 = p1 + hu * 70
    head = np.array([hc2 - hu * 85 - hn_ * 175, hc2 - hu * 85 + hn_ * 150, hc2 - hu * 55 + hn_ * 172, hc2 + hu * 55 + hn_ * 172, hc2 + hu * 85 + hn_ * 150,
                     hc2 + hu * 85 - hn_ * 175, hc2 + hu * 45 - hn_ * 205, hc2 - hu * 45 - hn_ * 205])
    Hh = R_(head); C.clip(Hh); C.fill(Hh, PAL['iron']); C.fill(R_(head + hu * 30 - hn_ * 20), '#161418', .8)
    for o in (-110, 0, 110):
        C.fill(R_(np.array([hc2 - hu * 90 + hn_ * (o - 16), hc2 + hu * 90 + hn_ * (o - 16), hc2 + hu * 90 + hn_ * (o + 16), hc2 - hu * 90 + hn_ * (o + 16)])), PAL['bronze'], .9)
    C.unclip(); outline(C, Hh, lw * 1.1, INK, seed=seed + 25)
    sp = R_(np.array([hc2 + hn_ * 170 - hu * 40, hc2 + hn_ * 300, hc2 + hn_ * 170 + hu * 40])); C.fill(sp, PAL['iron']); outline(C, sp, lw * .9, INK, seed=seed + 26)
    # the fist over the haft
    fc = FI; Fq = np.c_[fc[0] + 72 * np.cos(a_ * 2), fc[1] + 62 * np.sin(a_ * 2)]
    Fp = R_(Fq); C.clip(Fp); C.fill(Fp, PAL['skin_dk']); C.unclip(); outline(C, Fp, lw, INK, seed=seed + 27)
    for j, v in enumerate((-30, -5, 20, 44)):
        C.line(R_(np.array([fc + (-50, v), fc + (-10, v - 6), fc + (40, v - 2)])), 2.6 * k, INK, taper=(.3, .5), seed=seed + 30 + j, alpha=.8)
    L = C.layer()
    return L
