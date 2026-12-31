"""k4 Kratos from behind, waist-up, low camera: bare ash-white back as hard cel planes under a storm key from above-front (tops of the
skull, traps and deltoids lit, the back in cold violet shade), crevices in deep shade, tapered ink, a hard white-blue rim on the whole
silhouette.  Bald round skull from motor.head3 (yaw = pi), ears at the sides, the red band from the crown down the back of the skull,
down the left side of the neck onto the left shoulder.  Heavy arms at full length (elbow at the waist), held a little away from the
body, chains seared round the forearms; the fists reach the frame bottom and the Blades of Chaos hang below it, their ember light
coming up onto the forearms.

    lay, light = draw(f, X, s, flash=0., look=0.)     X: local units -> screen px (camera applied); s = screen px per unit
Local units: origin = centre of the head at the eye line, 1 unit = head3 unit (eye line to chin), x right, y DOWN."""
import math, cairo
import numpy as np, cv2
from motor import W, H, hizli
from motor.paint import rgb, f32
from motor.ink import Cel, spl, resample
from motor.kit import outline
from motor.head3 import Head
from motor.fx_core import h1, glow_poly
from motor.karakter import rim

LK = np.array([.30, -1.0]); LK = LK / np.hypot(*LK)                     # toward the key on screen: above, a little right
INK = '#0f1020'
PAL = dict(lit='#dcd6cc', base='#7a7390', lowc='#5f5878', deep='#433d5c', cloth='#5a2420', cloth_lit='#9a3f30', cloth_deep='#36130f', tat='#c3161c', tat_sh='#781019', tat_deep='#4e0a12',
           leather='#3a2724', leather_lit='#7a5a4c', gold='#9c7536', gold_lit='#e0b968', chain='#3d3946', chain_lit='#c2bccf',
           blade='#2a1512', hot='#ff6a1a', core='#ffd88a', rim='#eef4ff', rim2='#93acf2', ember='#ff7a2a')
HEAD = Head()


def A(*p): return np.array(p, float)


def band(P, w0, w1, n=8):
    Q = spl(np.asarray(P, float), n=n); T = np.gradient(Q, axis=0); T /= np.hypot(*T.T)[:, None] + 1e-9; N = np.c_[-T[:, 1], T[:, 0]]; hw = np.linspace(w0, w1, len(Q))[:, None]
    return np.vstack([Q + N * hw, (Q - N * hw)[::-1]])


def chain(C, P, s, link=.10, lw=1.4, pal=PAL):
    """links along polyline P (screen px): face-on rings alternating with edge-on bars"""
    Q = resample(np.asarray(P, float), link * s * .8)
    for i in range(len(Q) - 1):
        a, b = Q[i], Q[i + 1]; d = b - a; L = np.hypot(*d) + 1e-6; u = d / L; m = np.array([-u[1], u[0]]); c = (a + b) / 2
        if i % 2 == 0:
            t = np.linspace(0, 2 * math.pi, 14, endpoint=False); R_ = c + np.outer(np.cos(t) * L * .64, u) + np.outer(np.sin(t) * L * .44, m)
            C.fill(R_, pal['chain']); C.line(np.vstack([R_, R_[:1]]), lw, INK, taper=(0, 0), press=0, tremor=0)
            C.fill(c + np.outer(np.cos(t) * L * .26, u) + np.outer(np.sin(t) * L * .13, m), INK)
            C.line(c + np.outer(np.cos(t[1:6]) * L * .5, u) - np.outer(np.sin(t[1:6]) * L * .33, m), lw * .9, pal['chain_lit'], taper=(.2, .2), press=0, tremor=0)
        else:
            R_ = np.array([a - u * L * .12 + m * L * .15, b + u * L * .12 + m * L * .15, b + u * L * .12 - m * L * .15, a - u * L * .12 - m * L * .15])
            C.fill(R_, pal['chain']); C.line(np.vstack([R_, R_[:1]]), lw, INK, taper=(0, 0), press=0, tremor=0)


def draw(f, X, s, flash=0., look=0., pitch=.12):
    pal = PAL; k = s / 96.; t = (f // 2 * 2) / 24.
    br = .018 * math.sin(t * 2.3)                                                 # breathing lifts the shoulders a hair
    def Xb(P):
        P = np.asarray(P, float).copy(); P[:, 1] -= br * np.clip((4.0 - P[:, 1]) / 3., 0, 1); return X(P)
    box = X(A((-5.0, -1.4), (5.0, 10.5))); x0, y0 = np.floor(box.min(0)).astype(int); x1, y1 = np.ceil(box.max(0)).astype(int)
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    C = Cel(x1 - x0, y1 - y0, x0, y0)
    lw_s, lw_i = 5.2 * k, 3.6 * k
    TAT = []                                                                      # tattoo band (screen), filled per part inside its clip

    def cel(P, w, deep=(), lines=(), lit=None, base=None, lw=None, closed=True, seed=0, ld=LK, tat=True, hi=(), cut=None, core=None):
        """flat lit colour, the lit plane = the strip of P toward the key (width w units), the rest in shade; crevices; tattoo; ink"""
        P = np.asarray(P, float); lit = lit or pal['lit']; base = base or pal['base']; Ps = P - ld * w * s
        C.clip(P); C.fill(P, base)                                              # shade first, the lit plane on top: no light fringe on open edges
        if tat:
            for b in TAT: C.fill(b, pal['tat_sh'])
        C.fill([P, Ps], lit, evenodd=True)
        if tat:
            C.ctx.save(); C._path([P, Ps]); C.ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); C.ctx.clip(); C.ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
            for b in TAT: C.fill(b, pal['tat'])
            C.ctx.restore()
        for q in hi: C.fill(q, lit)
        if core is not None:
            for q in core: C.fill(q, pal['lowc'])
        for q in deep: C.fill(q, pal['deep'])
        if tat and deep:
            C.clip(list(deep))
            for b in TAT: C.fill(b, pal['tat_deep'])
            C.unclip()
        for ln, wt in lines: C.line(spl(np.asarray(ln, float), n=8), lw_i * wt, INK, taper=(.3, .55), press=.45, seed=seed + 7, tremor=.25)
        C.unclip()
        if cut is None: outline(C, P, lw or lw_s, INK, seed=seed, press=.35, tremor=.22, closed=closed); return
        ok = P[:, 1] < cut; i0 = int(np.argmin(ok)) if not ok.all() else 0; Q = np.roll(P, -i0, 0); okq = np.roll(ok, -i0)
        idx = np.nonzero(okq)[0]
        if len(idx) > 2: C.line(Q[idx[0]:idx[-1] + 1], lw or lw_s, INK, taper=(.12, .12), press=.35, seed=seed, tremor=.22)

    # ---- head (pose first: the tattoo path on the skull comes from it)
    HS = 1.2                                                                      # head units per local unit
    Hh = HEAD.pose(*X(A((0., 0.)))[0], s * HS, yaw=math.pi + .30 * look, pitch=pitch, roll=-.03 * look)
    sk = Hh.skull()
    def HP(pts, z=None):                                                          # back-of-skull surface points, front coords (x his-right, y up) -> screen
        pts = np.asarray(pts, float); zz = np.interp(pts[:, 1], Hh.yy, Hh.B) * np.sqrt(np.clip(1 - (pts[:, 0] / np.interp(pts[:, 1], Hh.yy, Hh.A)) ** 2, 0, 1))
        return Hh.P3(np.c_[pts[:, 0], pts[:, 1], -zz - .01])
    # tattoo: crown -> back of skull (his left = screen left at yaw pi) -> left side of the neck -> left shoulder
    tb_head = HP(spl(A((.10, 1.02), (.14, .80), (.17, .45), (.20, .10), (.24, -.22), (.30, -.40)), n=8))
    tb_body = Xb(spl(A((-.36, .56), (-.44, .76), (-.58, .95), (-.95, 1.13), (-1.40, 1.27), (-1.85, 1.38), (-2.15, 1.48)), n=8))
    tpath = np.vstack([tb_head, tb_body]); T_ = np.gradient(tpath, axis=0); T_ /= np.hypot(*T_.T)[:, None] + 1e-9; N_ = np.c_[-T_[:, 1], T_[:, 0]]
    wv = np.interp(np.linspace(0, 1, len(tpath)), [0, .2, .55, .75, 1], [.13, .19, .21, .2, .17]) * s
    wv = wv * (1 + .04 * np.sin(np.arange(len(tpath)) * 1.7) + .03 * np.sin(np.arange(len(tpath)) * 4.1))
    TAT.append(np.vstack([tpath + N_ * wv[:, None], (tpath - N_ * wv[:, None])[::-1]]))

    # ---- torso: traps, scapulae, lats flaring under the arms, waist into the belt
    body = Xb(spl(A((-.50, -.10), (-.56, .30), (-.62, .62), (-.95, .92), (-1.40, 1.12), (-1.85, 1.30), (-2.18, 1.46), (-2.20, 2.05), (-2.12, 2.55),
                    (-2.34, 3.05), (-2.28, 3.65), (-2.02, 4.35), (-1.74, 5.10), (-1.58, 5.90), (-1.54, 6.40),
                    (1.54, 6.40), (1.58, 5.90), (1.74, 5.10), (2.02, 4.35), (2.28, 3.65), (2.34, 3.05), (2.12, 2.55), (2.20, 2.05), (2.18, 1.46), (1.85, 1.30), (1.40, 1.12),
                    (.95, .92), (.62, .62), (.56, .30), (.50, -.10)), True, corners=(14, 15), n=6))
    sg_lines = []
    for sg in (-1, 1):
        sg_lines += [((sg * .50, 1.50), (sg * .62, 2.25), (sg * .86, 3.05), (sg * 1.25, 3.02)),            # scapula medial border, inferior angle
                     ((sg * 1.25, 3.02), (sg * 1.70, 2.62), (sg * 2.02, 2.30)),                         # lateral border
                     ((sg * .55, 1.62), (sg * 1.15, 1.56), (sg * 1.85, 1.62)),                         # scapular spine
                     ((sg * 1.25, 2.38), (sg * 1.70, 2.72), (sg * 2.08, 2.78)),                         # infraspinatus / teres
                     ((sg * 1.05, 3.30), (sg * 1.60, 3.90), (sg * 2.05, 4.30)),                         # lat edge
                     ((sg * .40, 3.45), (sg * .46, 4.50), (sg * .42, 6.20)),                            # erector column
                     ((sg * .50, 4.70), (sg * .98, 5.30), (sg * .66, 6.05)),                            # lumbar fascia
                     ((sg * 1.82, 4.62), (sg * 1.62, 5.30), (sg * 1.58, 6.00)),                         # oblique
                     ((sg * .30, .80), (sg * .62, 1.18), (sg * .95, 1.36)),                             # trap fold off the neck
                     ((sg * .24, -.02), (sg * .28, .42)),                                                # neck cords
                     ((sg * .20, 3.70), (sg * .70, 2.95), (sg * 1.25, 2.10), (sg * 1.70, 1.80))]       # lower trapezius edge
    spine = [((0, .95), (.02, 2.0), (0, 3.2), (.03, 4.4), (0, 6.2))]
    deep_b = [Xb(spl(A((-.07, 1.0), (-.12, 3.0), (-.10, 6.4), (.10, 6.4), (.12, 3.0), (.07, 1.0)), True, n=5))]
    core = [Xb(spl(A((-2.6, 3.1), (-2.05, 4.38), (-1.3, 4.78), (-.62, 5.0), (0, 5.12), (.62, 5.0), (1.3, 4.78), (2.05, 4.38), (2.6, 3.1), (2.6, 6.8), (-2.6, 6.8)), True, corners=(1, 7, 8, 9, 10), n=5))]
    for sg in (-1, 1):
        deep_b += [Xb(spl(A((sg * .62, 2.3), (sg * .86, 3.05), (sg * 1.3, 3.04), (sg * .98, 3.28), (sg * .70, 2.95)), True, n=4)),                # under the inferior angle
                   Xb(spl(A((sg * 1.62, 2.74), (sg * 2.1, 2.8), (sg * 2.26, 3.4), (sg * 2.1, 4.0), (sg * 1.92, 3.4)), True, n=4)),                # lat under the arm
                   Xb(spl(A((sg * 1.95, 1.95), (sg * 2.25, 2.48), (sg * 2.40, 2.70), (sg * 2.06, 2.66), (sg * 1.86, 2.30)), True, n=4)),            # under the deltoid
                   Xb(spl(A((sg * .46, 3.5), (sg * .52, 4.5), (sg * .46, 6.4), (sg * .30, 6.4), (sg * .34, 4.5)), True, n=4))]
        core += [Xb(spl(A((sg * .55, 1.06), (sg * 1.0, 1.26), (sg * 1.5, 1.42), (sg * 1.95, 1.56), (sg * 1.88, 1.70), (sg * 1.42, 1.58), (sg * .96, 1.46), (sg * .55, 1.30)), True, n=4)),   # under the trap ridge
                 Xb(spl(A((sg * .60, 1.66), (sg * 1.2, 1.62), (sg * 1.86, 1.68), (sg * 1.82, 1.90), (sg * 1.2, 1.84), (sg * .64, 1.86)), True, n=4)),                                   # under the scapular spine
                 Xb(spl(A((sg * .40, 1.55), (sg * .50, 1.52), (sg * .63, 2.25), (sg * .86, 3.04), (sg * .70, 3.06), (sg * .48, 2.30)), True, n=4)),                                      # medial border groove
                 Xb(spl(A((sg * .08, 1.20), (sg * .26, 1.30), (sg * .30, 3.20), (sg * .40, 6.4), (sg * .10, 6.4), (sg * .10, 3.2)), True, n=4)),                                          # both sides of the spine
                 Xb(spl(A((sg * 1.25, 2.40), (sg * 1.70, 2.74), (sg * 2.08, 2.80), (sg * 2.0, 2.98), (sg * 1.62, 2.94), (sg * 1.22, 2.62)), True, n=4)),                                  # under the teres
                 Xb(spl(A((sg * 2.3, 2.9), (sg * 1.95, 3.4), (sg * 1.92, 4.35), (sg * 2.0, 4.42), (sg * 2.4, 4.4)), True, n=4))]
    hi_b = [Xb(spl(A((sg * 1.85, 1.58), (sg * 1.15, 1.52), (sg * .55, 1.58), (sg * .60, 1.66), (sg * 1.15, 1.62), (sg * 1.80, 1.68)), True, n=4)) for sg in (-1, 1)]
    cel(body, .34, deep=deep_b, lines=[(Xb(q), .95) for q in sg_lines + spine], seed=40, hi=hi_b, core=core)
    # belt and the red-brown skirt with gold trim
    sk_ = Xb(spl(A((-1.56, 6.16), (-1.78, 6.80), (-1.98, 7.60), (-2.0, 8.6), (2.0, 8.6), (1.98, 7.60), (1.78, 6.80), (1.56, 6.16)), True, corners=(3, 4), n=5))
    cel(sk_, .16, lit=pal['cloth_lit'], base=pal['cloth'], deep=[Xb(A((x - .08, 6.3), (x + .04, 6.3), (x * 1.18 + .06, 8.6), (x * 1.18 - .14, 8.6))) for x in (-1.05, -.35, .45, 1.15)],
        lines=[(Xb(A((x, 6.32), (x * 1.12, 7.2), (x * 1.2, 8.4))), .8) for x in (-1.3, -.7, 0., .7, 1.3)], seed=30, tat=False)
    C.line(Xb(spl(A((-1.60, 6.30), (0, 6.36), (1.60, 6.30)), n=5)), .09 * s, pal['gold'], taper=(.02, .02), press=.1, seed=31)
    belt = Xb(A((-1.62, 5.96), (1.62, 5.96), (1.64, 6.26), (-1.64, 6.26))); cel(belt, .06, lit=pal['leather_lit'], base=pal['leather'], lw=3.4 * k, seed=45, tat=False)
    for q in (-.9, 0., .9): C.fill(Xb(spl(A((q - .12, 6.0), (q + .12, 6.0), (q + .12, 6.22), (q - .12, 6.22)), True, n=3)), pal['gold']); C.fill(Xb(A((q - .12, 6.0), (q + .12, 6.0), (q + .12, 6.06), (q - .12, 6.06))), pal['gold_lit'])

    # ---- arms hanging, a little away from the lats, soft elbows, left and right not the same; forearm wraps, slack chains, the blades point-down
    def rot(P, c, a):
        P = np.asarray(P, float) - c; cs, sn = math.cos(a), math.sin(a); return np.c_[P[:, 0] * cs - P[:, 1] * sn, P[:, 0] * sn + P[:, 1] * cs] + c
    # Arm shapes are drawn in a short design frame and mapped to full length: elbow at the waist, wrist below the belt, fists at the
    # frame bottom (the blades hang below the frame; their glow still lights the forearms).  x is thickened about each part's centre.
    def _m(cx, sx, y0, y1, sy):
        return lambda P: np.c_[cx + (np.asarray(P, float)[:, 0] - cx) * sx, y1 + (np.asarray(P, float)[:, 1] - y0) * sy]
    UM = _m(2.59, 1.28, 2.0, 2.0, 1.65)                                           # upper arm
    FM = _m(2.85, 1.28, 3.75, 4.98, 1.45)                                         # forearm, wrap, chains on it
    HM = _m(2.85, 1.28, 5.18, float(FM(A((0., 5.18)))[0, 1]), 1.25)               # fist, slack chain, blade (from the wrist down)
    DM = _m(1.82, 1.25, 1.30, 1.30, 1.12)                                         # deltoid
    EL = FM(A((2.72, 3.80)))[0]                                                   # elbow pivot
    arms_o = []; blades = []
    for sg in (-1, 1):
        ab, bend = (.08, .03) if sg < 0 else (.03, .07)
        mx = lambda P, sg=sg: np.c_[np.asarray(P, float)[:, 0] * sg, np.asarray(P, float)[:, 1]]
        TU = lambda P, ab=ab, sg=sg, mx=mx: Xb(rot(mx(UM(P)), (sg * 2.3, 1.75), -sg * ab))
        TF = lambda P, m=FM, ab=ab, bend=bend, sg=sg, mx=mx: Xb(rot(rot(mx(m(P)), (sg * EL[0], EL[1]), sg * bend), (sg * 2.3, 1.75), -sg * ab))
        TH = lambda P, TF=TF: TF(P, HM)
        TD = lambda P, mx=mx: Xb(mx(DM(P)))
        up = TU(spl(A((2.06, 2.24), (2.74, 2.04), (3.00, 2.50), (3.12, 3.00), (3.08, 3.48), (2.98, 3.88), (2.42, 3.92), (2.30, 3.40), (2.16, 2.90), (2.06, 2.46)), True, corners=(5, 6), n=5))
        cel(up, .20, deep=[TU(spl(A((2.06, 2.46), (2.24, 2.50), (2.42, 3.10), (2.56, 3.90), (2.42, 3.92), (2.30, 3.40), (2.16, 2.90)), True, n=4)),
                          TU(spl(A((2.20, 2.50), (2.58, 2.78), (2.86, 2.50), (2.90, 2.70), (2.58, 2.98), (2.20, 2.72)), True, n=4))],
            lines=[(TU(A((2.48, 2.98), (2.62, 3.24), (2.80, 3.42))), .9), (TU(A((2.64, 3.42), (2.80, 3.60), (2.98, 3.44))), .8), (TU(A((2.30, 2.70), (2.38, 3.20))), .7)], seed=50 + sg, lw=lw_s * .92)
        fa = TF(spl(A((2.40, 3.80), (3.04, 3.68), (3.26, 4.02), (3.30, 4.50), (3.16, 5.00), (3.02, 5.22), (2.62, 5.24), (2.52, 4.80), (2.40, 4.30)), True, corners=(5, 6), n=5))
        cel(fa, .18, deep=[TF(spl(A((2.40, 3.86), (2.58, 3.90), (2.66, 4.50), (2.76, 5.22), (2.62, 5.24), (2.52, 4.80), (2.40, 4.30)), True, n=4))],
            lines=[(TF(A((2.92, 3.82), (3.08, 4.20), (3.02, 4.50))), .85), (TF(A((2.62, 3.86), (2.74, 3.98))), .7)], seed=60 + sg, lw=lw_s * .9)
        brc = TF(A((2.52, 4.52), (3.26, 4.42), (3.18, 5.04), (2.62, 5.12)))
        cel(brc, .06, lit=pal['leather_lit'], base=pal['leather'], lw=3.0 * k, seed=65 + sg, tat=False)
        for yy in (4.50, 5.04): C.line(TF(A((2.54, yy + .06), (3.22, yy - .04))), .05 * s, pal['gold'], taper=(.05, .05), press=.1, seed=int(yy * 10))
        for j in range(3):
            a_ = TF(A((2.56, 4.66 + .16 * j))); b_ = TF(A((3.22, 4.52 + .16 * j)))
            chain(C, np.vstack([a_ + (b_ - a_) * q for q in np.linspace(0, 1, 6)]), s, link=.09, lw=1.3 * k)
        fist = TH(spl(A((2.60, 5.14), (3.04, 5.12), (3.16, 5.36), (3.08, 5.66), (2.84, 5.76), (2.62, 5.62), (2.56, 5.36)), True, n=5))
        cel(fist, .15, lines=[(TH(A((2.66, 5.56), (2.86, 5.64), (3.04, 5.56))), .7), (TH(A((2.64, 5.30), (2.72, 5.44))), .6)], seed=70 + sg, lw=lw_s * .85, tat=False)
        sw = .05 * math.sin(t * 2.1 + sg * 1.3) + .03 * sg
        piv = np.array([3.28, 5.95])
        TB = lambda P, sw=sw, TH=TH: TH(rot(P, piv, -sw))
        chain(C, TB(spl(A((3.18, 4.86), (3.36, 5.20), (3.42, 5.55), (3.36, 5.82), (3.28, 5.95)), n=6)), s, link=.10, lw=1.3 * k)          # slack chain to the blade
        chain(C, TF(spl(A((3.20, 4.64), (3.40, 4.86), (3.44, 5.08), (3.30, 5.14), (3.22, 4.98)), n=6)), s, link=.09, lw=1.2 * k)          # a loose loop off the wrap
        arms_o.append((sg, fa, fist)); blades.append((sg, TB))
        dl = TD(spl(A((1.82, 1.30), (2.34, 1.36), (2.70, 1.62), (2.86, 2.04), (2.82, 2.48), (2.58, 2.76), (2.22, 2.50), (1.98, 1.98), (1.82, 1.58)), True, n=6))
        cel(dl, .34, deep=[TD(spl(A((1.98, 1.98), (2.22, 2.5), (2.58, 2.76), (2.30, 2.30), (2.10, 1.90)), True, n=4))],
            core=[TD(spl(A((2.10, 2.30), (2.6, 2.62), (2.84, 2.36), (2.82, 2.48), (2.58, 2.76), (2.22, 2.50)), True, n=4))],
            lines=[(TD(A((2.20, 1.62), (2.50, 2.0), (2.62, 2.46))), .8)], seed=80 + sg)
    # ears and skull last
    for side in (-1, 1):
        e = Hh.ear(side); P = e['outer']
        if len(P) > 3:
            cel(np.vstack([P, P[:1]]), .05, lines=[(e['inner'], .7)], seed=90 + side, lw=3.0 * k, tat=False)
    hl = [(HP(A((x, -.10), (x * 1.12, -.34))), .55) for x in (-.26, .26)]
    cel(sk, .46, lines=hl, seed=95, lw=lw_s * 1.05, cut=X(A((0., .36)))[0, 1])
    for sg in (-1, 1): C.line(Xb(spl(A((sg * .30, .42), (sg * .36, .52), (sg * .40, .64)), n=5)), lw_i * .7, INK, taper=(.3, .5), press=.4, seed=97 + sg)
    lay = C.layer()

    # ---- the blades hanging point-down beside the thighs, glowing
    C2 = Cel(x1 - x0, y1 - y0, x0, y0); gp = []; ec = []
    for sg, TB in blades:
        grip = TB(A((3.20, 5.95), (3.38, 5.95), (3.40, 6.22), (3.18, 6.22)))
        guard = TB(A((3.04, 6.20), (3.54, 6.17), (3.52, 6.31), (3.06, 6.33)))
        bl = TB(spl(A((3.12, 6.30), (3.04, 6.70), (3.10, 7.10), (3.28, 7.50), (3.44, 7.76), (3.52, 7.42), (3.54, 6.96), (3.48, 6.54), (3.44, 6.30)), True, corners=(0, 4, 8), n=5))
        edge = TB(spl(A((3.44, 7.70), (3.52, 7.32), (3.52, 6.90), (3.44, 6.40)), n=6))
        C2.fill(grip, pal['leather']); outline(C2, grip, 2.0 * k, INK, seed=3)
        C2.fill(bl, pal['blade']); C2.clip(bl); C2.fill(bl + np.array([sg * .10, -.03]) * s, '#8a2a10')
        C2.line(edge, .26 * s, pal['hot'], taper=(.3, .2), press=.3, seed=5); C2.line(edge - [sg * .04 * s, 0], .10 * s, pal['core'], taper=(.3, .3), seed=6)
        C2.unclip(); outline(C2, bl, 2.8 * k, INK, seed=9, press=.3)
        C2.fill(guard, pal['gold']); C2.fill(guard + np.array([0, -.04]) * s, pal['gold_lit'], .6); outline(C2, guard, 2.0 * k, INK, seed=4)
        gp.append(edge); ec.append((sg, TB(A((3.3, 6.7)))[0]))
    b = C2.layer(); lay = hizli.kat4(lay, b)

    # ---- rim: hard white-blue on the skull and shoulders (flash widens it); warm ember spill from the blades on forearms and lower back
    kk = 1 + 1.2 * flash
    lay = rim(lay, 0, 18 * k * kk, pal['rim2'], .50 * min(1., .6 + flash), 6 * k)
    lay = rim(lay, 0, 5.6 * k * kk, pal['rim'], 1., .5)
    lay = rim(lay, -4.2 * k * kk, 1.5 * k, pal['rim'], .9, .5)
    lay = rim(lay, 3.4 * k * kk, 1.5 * k, pal['rim'], .65, .5)
    lay = lay.copy()
    for sg, c in ec:
        x_0, x_1 = int(max(0, c[0] - 3.4 * s)), int(min(W, c[0] + 3.4 * s)); y_0, y_1 = int(max(0, c[1] - 3.4 * s)), int(min(H, c[1] + 1.6 * s))
        if x_1 <= x_0 or y_1 <= y_0: continue
        yy, xx = np.mgrid[y_0:y_1, x_0:x_1].astype(f32); em = np.exp(-(((xx - c[0]) / (2.0 * s)) ** 2 + ((yy - c[1]) / (2.2 * s)) ** 2))
        R_ = lay[y_0:y_1, x_0:x_1]
        er = rim(R_, sg * 4.5 * k, -3.0 * k, pal['ember'], 1., 1.0)
        R_[..., :3] += (er[..., :3] - R_[..., :3]) * em[..., None] * .9
        R_[..., :3] += rgb('#ff7a30') * (.30 * em)[..., None] * R_[..., 3:4]
    light = glow_poly([np.vstack([P + [-.08 * s, 0], (P + [.08 * s, 0])[::-1]]) for P in gp], '#ff6a1a', (10, 56), (.9, .6), amt=1.0)
    return lay.astype(f32), light


def crag(X, s):
    """a dark rock edge in the lower right corner, at his depth (premult RGBA)"""
    C = Cel(); k = s / 96.
    P = X(spl(A((11.1, 6.95), (12.0, 6.15), (13.4, 5.85), (15.0, 5.9), (16.8, 6.1), (18.8, 6.4), (18.8, 8.6), (10.6, 8.6)), True, corners=(6, 7), n=3))
    C.fill(P, '#2a2540'); C.clip(P); C.fill(P - LK * .18 * s, '#15121f')
    for j in range(5):
        a = X(A((12.4 + 1.3 * j, 6.0 + .1 * h1(1, j)), (12.2 + 1.3 * j + .3 * h1(2, j), 7.0 + .3 * h1(3, j)))); C.line(a, 2.0 * k, INK, taper=(.2, .6), seed=j)
    C.unclip(); outline(C, P, 4.6 * k, INK, seed=3, press=.3)
    L = C.layer(); return rim(L, 0, 3.4 * k, '#c9cdf0', .8, .7)
