"""k15 floor objects (no bodies, no blood): her fallen veil, the girl's wooden horse on wheels, the dropped Blades of Chaos with
their chains, the dust of his knees hitting the floor.  Drawn in the interior's world coordinates (metres, floor z = 0) through a
baskin_set.Cam3, lit by the same fire lights (baskin_set.LIGHTS_I)."""
import math
import numpy as np, cv2
from motor import W, H, hizli
from motor.paint import rgb, f32, smooth
from motor.ink import Cel, spl
from motor.kit import outline
from motor.fx_core import h1
from kr import baskin_set as S, baskin_fig as BF
from kr.oly_kratos import chain as _chain

INK = '#1a0e10'


def _tone(alb, P, N, lights, cam, steps=(.0, .30, .62), amb=1.):
    """cel tones: fire light at P with normal N quantised to three steps (shadow / mid / lit) + a hot rim when lit from behind"""
    li = S.fire_at(P, N, lights) * 1.3; li = li / (1 + .45 * li); v = float(li.mean())
    q = .30 if v < .22 else .62 if v < .5 else 1.
    c = rgb(alb) * (S.AMB * amb * 1.6 + li * (.55 + .45 * q))
    return np.clip(c, 0, 1)


# ------------------------------------------------------------------ the veil
def veil(C, cam, c0=(-.35, -.55), size=(1.0, .62), rot=.35, lights=None, seed=3, border='#2c3c70'):
    """her veil fallen on the floor: crumpled linen (folds as a height field, painted in cel tones quad by quad, far first),
    a blue border band, one end burnt black with a glowing ember front.  -> screen outline (for focus masks)"""
    lights = S.LIGHTS_I if lights is None else lights; r = np.random.default_rng(seed)
    nu, nv = 44, 28; u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv))
    ca, sa = math.cos(rot), math.sin(rot)
    # ragged outline: the cloth is not a rectangle once dropped
    wob = .06 * np.sin(u * 7 + 1.3) * (v < .08) + .05 * np.sin(v * 9 + .4) * (u > .92)
    lx = (u - .5) * size[0] * (1 + .10 * np.sin(v * 3.1)); ly = (v - .5) * size[1] + wob
    # folds: ridges running across, a big drape over a fallen tile near one end, settling to the floor at the edges
    z = (.030 * np.sin(u * 17. + 2 * np.sin(v * 4.)) ** 2 + .022 * np.sin(u * 9. + v * 5. + 1.) + .028
         + .075 * np.exp(-((u - .72) ** 2 / .012 + (v - .45) ** 2 / .05)) + .03 * np.exp(-((u - .30) ** 2 / .02 + (v - .6) ** 2 / .03)))
    z = np.clip(z * smooth(0., .10, u) * smooth(1., .90, u) ** .3 * smooth(0, .12, v) * smooth(1, .88, v) + .004, .004, None)
    X = c0[0] + lx * ca - ly * sa; Y = c0[1] + lx * sa + ly * ca
    P = np.dstack([X, Y, z])
    gx = np.gradient(z, axis=1) / (size[0] / (nu - 1)); gy = np.gradient(z, axis=0) / (size[1] / (nv - 1))
    Nn = np.dstack([-(gx * ca - gy * sa), -(gx * sa + gy * ca), np.ones_like(z)]); Nn /= np.linalg.norm(Nn, axis=2, keepdims=True)
    Q = cam(P.reshape(-1, 3)).reshape(nv, nu, 2); D = cam.depth(P.reshape(-1, 3)).reshape(nv, nu)
    burn = (u + .12 * np.sin(v * 11 + 2) + .05 * r.standard_normal(u.shape) * 0) < .16                    # the burnt end
    band = ((v > .90) | (v < .05)) & ~burn
    quads = [(D[j:j + 2, i:i + 2].mean(), j, i) for j in range(nv - 1) for i in range(nu - 1)]
    for d, j, i in sorted(quads, reverse=True):
        q = np.array([Q[j, i], Q[j, i + 1], Q[j + 1, i + 1], Q[j + 1, i]]); m = q.mean(0); q = m + (q - m) * 1.12
        Pm = P[j:j + 2, i:i + 2].reshape(-1, 3).mean(0); Nm = Nn[j:j + 2, i:i + 2].reshape(-1, 3).mean(0)
        if burn[j, i]: col = np.clip(rgb('#2a1a16') + rgb('#ff6a1e') * .25 * (h1(seed, i, j) > .8), 0, 1)
        else: col = _tone(border if band[j, i] else '#e8dcc8', Pm, Nm, lights, cam)
        C.fill(q, col)
    # ink: outline, a few fold lines along the ridges, the band edges, the burn front glowing
    edge = np.vstack([Q[0, :], Q[:, -1], Q[-1, ::-1], Q[::-1, 0]])
    lw = max(1., cam.scale((c0[0], c0[1], 0.)) / 260.)
    outline(C, edge, lw * 1.3, INK, seed, press=.3)
    for i in range(6, nu - 4, 7):
        ridge = Q[3:-3, i] + [0, -.5 * lw]; C.line(ridge, lw * .6, INK, taper=(.4, .4), seed=seed + i, alpha=.40)
    jj = int(nv * .90); C.line(Q[jj, 8:], lw * .6, INK, taper=(.2, .2), seed=seed + 40, alpha=.5)
    bi = np.argmax(~burn, axis=1); fr = np.array([Q[j, bi[j]] for j in range(nv)])
    C.line(fr, lw * 2.4, '#ff8a2a', taper=(.2, .2), seed=seed + 60, alpha=.9); C.line(fr, lw * .9, '#fff0b0', taper=(.3, .3), seed=seed + 61, alpha=.8)
    return edge, fr


# ------------------------------------------------------------------ the wooden horse on wheels
def toy(C, base, sc, lights_col=('#ffb060', '#6a3a2a'), seed=5, wheel=0., tilt=.06):
    """a child's wooden horse on a four-wheeled board, side view facing left, painted red and black stripes; base = screen point
    on the floor under its middle, sc = px per cm.  wheel: rotation of the loose front wheel (radians).  -> outline points"""
    ca, sa = math.cos(tilt), math.sin(tilt)
    T = lambda pts: np.array([(base[0] + (x * ca - y * sa) * sc, base[1] - (x * sa + y * ca) * sc) for x, y in pts])
    lw = max(1.2, sc * .32); lit, sh = lights_col
    wood, wood_lit, wood_dk = rgb('#9a6a40'), rgb('#d8a066'), rgb('#4a2c1c')
    red, red_dk, blk = rgb('#a8341e'), rgb('#5a1810'), rgb('#22140e')
    out = []
    # board + far wheels (darker)
    for wx in (-7.5, 7.5):
        Wc = T([(wx + 1.0, 2.6)])[0]; Cc = Wc + np.c_[np.cos(np.linspace(0, 6.28, 16)), np.sin(np.linspace(0, 6.28, 16))] * 2.4 * sc
        C.fill(Cc, wood_dk); C.line(np.vstack([Cc, Cc[:1]]), lw, INK, taper=(0, 0), seed=seed)
    board = T([(-11, 3.2), (11, 3.2), (11, 5.4), (-11, 5.4)]); C.fill(board, wood); C.fill(T([(-11, 4.4), (11, 4.4), (11, 5.4), (-11, 5.4)]), wood_lit, .7)
    outline(C, board, lw, INK, seed + 1, press=.2); out.append(board)
    # legs (stiff, carved), body, neck + head, ears, tail of rope
    for lx in (-7.5, -4.5, 4.0, 7.0):
        L_ = T([(lx - 1.0, 5.4), (lx + 1.0, 5.4), (lx + .8, 12.5), (lx - .9, 12.5)]); C.fill(L_, wood if lx < 0 else wood * .85); outline(C, L_, lw * .8, INK, seed + 2 + int(lx))
    body = spl(T([(-10.5, 13.5), (-9., 11.5), (0., 11.0), (9.5, 11.8), (11., 14.5), (9.5, 18.5), (0., 19.2), (-8., 18.5)]), True, n=5)
    C.fill(body, red); C.clip(body)
    C.fill(body + [0, 3.2 * sc], red_dk, .8)                                                # shadow belly
    for sx in (-5.5, -1.5, 2.5, 6.5):                                                     # black painted stripes
        C.fill(T([(sx, 10.5), (sx + 1.3, 10.5), (sx + 1.6, 20.), (sx + .3, 20.)]), blk, .9)
    C.line(T([(-9, 18.2), (0, 18.8), (9, 18.0)]), lw * 2.2, rgb(lit), taper=(.3, .3), seed=seed + 9, alpha=.55)
    C.unclip(); outline(C, body, lw * 1.1, INK, seed + 10, press=.3); out.append(body)
    neck = spl(T([(-7.5, 17.0), (-9.5, 24.0), (-12.5, 28.5), (-17.5, 27.8), (-18.5, 24.5), (-14.5, 22.8), (-11.0, 17.5)]), True, n=5)
    C.fill(neck, red); C.fill(spl(T([(-14.5, 24.0), (-17.5, 25.5), (-18.3, 24.6), (-15.5, 23.2)]), True, n=4), red_dk, .9)
    C.line(spl(T([(-8.3, 18.5), (-10.0, 24.5), (-12.5, 28.0)]), n=8), lw * 2.6, blk, taper=(.1, .4), seed=seed + 11)   # painted mane
    outline(C, neck, lw * 1.1, INK, seed + 12, press=.3); out.append(neck)
    ear = T([(-12.0, 28.0), (-11.0, 31.0), (-13.4, 28.6)]); C.fill(ear, red_dk); outline(C, ear, lw * .8, INK, seed + 13)
    eye = T([(-15.4, 26.2)])[0]; C.fill(eye + np.c_[np.cos(np.linspace(0, 6.28, 10)), np.sin(np.linspace(0, 6.28, 10))] * .7 * sc, blk)
    C.line(spl(T([(11.0, 16.5), (13.5, 15.5), (15.0, 12.0), (14.5, 9.0)]), n=8), lw * 1.8, rgb('#c8b088'), taper=(.1, .6), seed=seed + 14)
    # near wheels: the back one fixed, the front one loose and still turning a little
    for wx, rot in ((7.5, .3), (-7.5, wheel)):
        Wc = T([(wx, 2.2)])[0]; a = np.linspace(0, 6.28, 20); R = 2.6 * sc
        Cc = Wc + np.c_[np.cos(a), np.sin(a)] * R; C.fill(Cc, wood); C.fill(Cc + [-.25 * R, -.25 * R], wood_lit, .5)
        C.line(np.vstack([Cc, Cc[:1]]), lw, INK, taper=(0, 0), seed=seed + 20)
        for k in range(3):
            q = rot + k * math.pi / 3; C.line(np.array([Wc - [math.cos(q) * R * .85, math.sin(q) * R * .85], Wc + [math.cos(q) * R * .85, math.sin(q) * R * .85]]), lw * .7, wood_dk, taper=(0, 0), seed=seed + 21 + k)
        C.fill(Wc + np.c_[np.cos(a), np.sin(a)] * R * .22, wood_dk)
    # the pull string, lying on the floor
    st = T([(-11, 4.0), (-15, 2.0), (-20, .6), (-26, .4), (-31, .9)]); C.line(spl(st, n=10), lw * .7, rgb('#c8b088'), taper=(.1, .5), seed=seed + 30)
    return np.vstack(out)


# ------------------------------------------------------------------ a Blade of Chaos lying on the floor
def floor_blade(C, cam, p, ang, length=.75, pal=None, k=1., seed=0, heat=.15, flip=1., tilt=.9):
    """a Blade of Chaos lying on the floor at p (x, y), pointing at angle ang (radians, 0 = +x), resting on its back with the flat
    tilted up by `tilt` (on rubble).  -> dict(grip=screen pt of the pommel ring, tip, g)"""
    d = np.array([math.cos(ang), math.sin(ang)]); n = np.array([-d[1], d[0]]) * flip
    ct, st_ = math.cos(tilt), math.sin(tilt)
    def to3(q):
        q = np.atleast_2d(np.asarray(q, float)); xy = np.outer(q[:, 0], d) + np.outer(q[:, 1] * ct, n)
        return np.c_[p[0] + xy[:, 0] * length, p[1] + xy[:, 1] * length, .012 + (q[:, 1] + .18) * st_ * length]
    loc = BF.blade_local()
    q3 = to3(loc['blade']); q3[:, 2] = 0.; sh = cam(q3); m_ = sh.mean(0)                       # contact shadow on the floor
    C.fill(m_ + (sh - m_) * [1.06, 1.25] + [0, 2], '#0a0404', .5)
    G = {k_: cam(to3(v)) for k_, v in loc.items()}
    G['edge'] = spl(G['edge'], n=6); G['spine'] = spl(G['spine'], corners=(3,), n=5); G['blade'] = np.vstack([G['edge'], G['spine'][1:]])
    a, b = G['g0'][0], G['tip'][0]
    bd = (b - a) / (np.hypot(*(b - a)) + 1e-6); bn = np.array([-bd[1], bd[0]])
    if np.dot(bn, G['edge'].mean(0) - G['spine'].mean(0)) < 0: bn = -bn
    G.update(bd=bd, bn=bn, L=float(np.hypot(*(b - a))), g0=a, tip=b)
    BF.draw_blade(C, G, pal, k, seed, heat)
    return dict(grip=G['pommel'].mean(0), tip=b, g=G)


def chain_line(C, pts, s, pal, lw=1.2, sag=0., n=20):
    """a chain through screen points (spline), optional sag (px) in the middle"""
    P = spl(np.asarray(pts, float), n=n)
    if sag: P = P + np.c_[np.zeros(len(P)), np.sin(np.linspace(0, math.pi, len(P))) * sag]
    _chain(C, P, s, link=.10, lw=lw, pal=dict(chain=pal['chain'], chain_lit=pal['chain_lit']))


# ------------------------------------------------------------------ dust of the knees hitting the floor
def dust(f, f0, pts, scale, seed=0, col='#b89a84'):
    """puffs rolling out along the floor from each contact point (screen px), fading; plus a few grit specks thrown up.
    -> premult RGBA"""
    t = (f - f0) / 24.
    if t < 0 or t > 1.6: return None
    C = Cel(); r = np.random.default_rng(seed); a0 = (1 - smooth(.25, 1.6, t)) * smooth(0, .06, t)
    for (x, y) in pts:
        for i in range(9):
            sg = -1 if i % 2 else 1; sp = r.uniform(.4, 1.); ex = 1 - math.exp(-t * 3.2)
            cx = x + sg * scale * (.3 + 1.6 * sp * ex); cy = y - scale * (.05 + .25 * r.random() * ex)
            rr = scale * (.18 + .45 * ex) * r.uniform(.7, 1.2)
            a = np.linspace(0, 6.28, 18); P = np.c_[cx + np.cos(a) * rr * 1.5, cy + np.sin(a) * rr * .6]
            C.fill(P, col, .22 * a0)
        for i in range(10):
            vx = r.uniform(-1, 1) * scale * 2.2; vy = -r.uniform(.6, 1.6) * scale * 2.4
            px, py = x + vx * t, y + vy * t + 9.8 * scale * 1.4 * t * t
            if py > y: continue
            C.fill(np.array([(px - 1.5, py - 1.5), (px + 1.5, py - 1), (px + 1, py + 1.5), (px - 1.2, py + 1)]), '#6a5040', .9 * a0)
    L = C.layer(); L = cv2.GaussianBlur(L, (0, 0), max(1., scale * .08)); return L


def veil2d(C, base, sc, f=0, seed=3, lit='#ffc890', smoke=None):
    """her veil fallen on the floor, painted (the low camera sees a soft heap): cream linen in three or four folds, one fold draped
    over a broken roof tile, a blue border band with a gold line along the near edge, the right end burnt black with a glowing front
    and a thin wisp of smoke.  base = screen point on the floor under its middle, sc = px per cm.  -> outline"""
    r = np.random.default_rng(seed); t = f / 24.
    T = lambda pts: np.array([(base[0] + x * sc, base[1] - y * sc) for x, y in pts])
    lw = max(1.2, sc * .22)
    linen, lin_sh, lin_dk, lin_lit = rgb('#e6d6c0'), rgb('#a88a80'), rgb('#6e5258'), np.clip(rgb('#f6ead6') * .6 + rgb(lit) * .4, 0, 1)
    blue, blue_sh, gold = rgb('#33508e'), rgb('#1e2c52'), rgb('#d8a848')
    top = [(-30, 1.5), (-29.5, 4.), (-26, 7.), (-22, 7.8), (-18, 6.6), (-14, 7.4), (-10, 11.5), (-6, 13.2), (-2, 11.8), (2, 8.2), (6, 8.6), (10, 9.6), (14, 8.4), (19, 6.2), (24, 6.8), (28, 5.), (31.5, 2.)]
    bot = [(32, 0.), (24, -.8), (14, -.2), (4, -1.), (-6, -.4), (-16, -1.1), (-24, -.3), (-30, 0.)]
    O_ = spl(T(top + bot), True, n=6)
    C.fill(np.c_[base[0] + np.cos(np.linspace(0, 6.28, 24)) * 36 * sc, base[1] + 1 + np.sin(np.linspace(0, 6.28, 24)) * 2.6 * sc], '#120808', .5)   # contact shadow
    C.fill(O_, linen); C.clip(O_)
    # the broken tile under the high fold (its edge peeks out at the left of the fold)
    C.fill(T([(-12, 0), (-11, 9), (-4, 11), (-2, 0)]), lin_sh * .9, .55)
    # fold shadows: the side of each fold away from the fire (the fire is behind, to the right: shadows on the near-left faces)
    for (xa, ya), (xb, yb) in (((-22, 7.8), (-25, -1)), ((-6, 13.2), (-11, -1)), ((10, 9.6), (6, -1)), ((24, 6.8), (21, -1))):
        S_ = spl(T([(xa, ya), (xa - 1.5, (ya + yb) / 2 + 1), (xb, yb), (xb - 5.5, yb), (xa - 6.5, (ya + yb) / 2 - .5), (xa - 4, ya - 2.)]), True, n=5)
        C.fill(S_, lin_sh, .8)
        C.fill(spl(T([(xa - .5, ya - 1.5), (xa - 2., (ya + yb) / 2), (xb - 1, yb), (xb - 3, yb), (xa - 3.5, (ya + yb) / 2 - 1)]), True, n=5), lin_dk, .45)
    # lit crests along the top of the folds
    C.line(spl(T(top[1:-1]), n=8) + [0, sc * .6], max(1.5, sc * 1.1), lin_lit, taper=(.3, .3), seed=seed + 2, alpha=.75)
    # the border band along the near edge, a gold line in it
    bb = [(x, y) for x, y in bot[::-1]]; band = T(bb + [(x, y + 3.2 + .6 * math.sin(x * .3)) for x, y in bot])
    C.fill(spl(band, True, n=4), blue); C.fill(spl(T(bb[:4] + [(x, y + 3.2) for x, y in bot[-4:]]), True, n=4), blue_sh, .6)
    C.line(spl(T([(x, y + 1.6 + .5 * math.sin(x * .3)) for x, y in bb]), n=8), max(1., sc * .35), gold, taper=(.1, .1), seed=seed + 3, alpha=.9)
    # the burnt end: charred black, ragged, an orange front that breathes
    xs = np.linspace(-1, 17, 12); bx = 26.5 + 1.6 * np.sin(xs * .8 + 1.) + r.uniform(-1, 1, 12)
    burn = T(list(zip(bx, xs)) + [(40, 17), (40, -2), (bx[0], -2)])
    C.fill(burn, rgb('#3a2620')); C.fill(burn + [sc * 1.5, sc * .8], rgb('#1e1210'), .8)
    for x_, y_ in zip(bx[::2], xs[::2]):
        C.fill(T([(x_ + 1.2, y_ - .4), (x_ + 3.0, y_ + .3), (x_ + 2.0, y_ + 1.0)]), rgb('#3a2420'), .9)
    gl = .7 + .3 * math.sin(t * 7.1) * math.sin(t * 3.3 + 1)
    front = spl(T(list(zip(bx, xs))), n=6)
    C.line(front, max(2., sc * 1.0), np.clip(rgb('#ff6a1e') * gl, 0, 1), taper=(.3, .3), seed=seed + 4, alpha=.95)
    C.line(front, max(1., sc * .35), rgb('#fff0b0'), taper=(.4, .4), seed=seed + 5, alpha=.8 * gl)
    for i in range(6):
        e = T([(bx[2 * i] + 1.5 + r.uniform(0, 3), xs[2 * i] + r.uniform(-1, 1))])[0]
        C.fill(e + np.c_[np.cos(np.linspace(0, 6.28, 8)), np.sin(np.linspace(0, 6.28, 8))] * sc * .45, rgb('#ff8a2a'), .8 * gl)
    C.unclip()
    outline(C, O_, lw * 1.2, INK, seed, press=.3)
    for (xa, ya), (xb, yb) in (((-22, 7.8), (-25, -1)), ((-6, 13.2), (-11, -1)), ((10, 9.6), (6, -1)), ((24, 6.8), (21, -1))):
        if xa < 20: C.line(spl(T([(xa, ya - .5), (xa - 1.5, (ya + yb) / 2 + 1), (xb, yb + 2.5)]), n=8), lw * .8, INK, taper=(.4, .6), seed=seed + 8 + int(xa), alpha=.7)
    # a thin wisp of smoke from the burnt end (into its own Cel: blur it, no rim)
    if smoke is None: return O_
    C = smoke
    for j in range(3):
        ph = (t * .6 + j / 3.) % 1.
        y0 = 12 + ph * 40; x0 = 26 + 4 * math.sin(ph * 6 + j) + ph * 6
        P = T([(x0 + 2.5 * math.sin(ph * 9 + j + u * 3), y0 + u * 14) for u in np.linspace(0, 1, 8)])
        C.line(P, max(2., sc * (1.2 + 2.5 * ph)), rgb('#8a7470'), taper=(.5, .5), seed=seed + 20 + j, alpha=.22 * (1 - ph) * smooth(0, .15, ph))
    return O_


def veil_layer(cam, path, width=.30, lights=None, seed=3, f=0, burn_len=.10, glow=1.):
    """her veil lying spread on the floor: a long linen strip following `path` (floor xy points, the burnt end first), long soft
    pleats along it, two bunched folds across it, the edges curling a little, a blue border with a gold thread along both edges that
    follows every fold, the trailing far end narrowing; the near end burnt away raggedly, charred, with a glowing front.
    Flat region colours (crisp) x a smooth light field (the fire light per quad relative to a flat cloth, blurred inside the cloth),
    inked outline and fold lines.  -> (premult RGBA, additive glow RGB)"""
    lights = S.LIGHTS_I if lights is None else lights; r = np.random.default_rng(seed); t_ = f / 24.
    P = spl(np.asarray(path, float), n=12); seg = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; Lp = seg[-1]
    nt, ns = 120, 18; tt = np.linspace(0, 1, nt); ss = np.linspace(-1, 1, ns)
    cut = .018 * (1.2 + np.sin(ss * 9. + 2.) + .5 * np.sin(ss * 23. + 1.))                     # the burnt-away end, ragged
    T, Sg = np.meshgrid(tt, ss, indexing='ij'); T = cut[None, :] + (1 - cut[None, :]) * T
    cx = np.interp(T * Lp, seg, P[:, 0]); cy = np.interp(T * Lp, seg, P[:, 1])
    t0 = np.interp(tt * Lp, seg, P[:, 0]); t1 = np.interp(tt * Lp, seg, P[:, 1])
    tx, ty = np.gradient(t0), np.gradient(t1); nl = np.hypot(tx, ty) + 1e-9; tx, ty = tx / nl, ty / nl
    TX, TY = np.interp(T, tt, tx), np.interp(T, tt, ty); NX, NY = -TY, TX
    wd = width / 2 * (1 - .58 * smooth(.50, 1., T)) * (1 + .10 * np.sin(T * 11 + 1))             # narrowing toward the trailing end
    X = cx + NX * wd * Sg; Y = cy + NY * wd * Sg
    Z = (.004 + .010 * (.5 + .5 * np.sin(Sg * 4.6 + T * 6.5 + .8)) ** 2 * (1 - .5 * Sg ** 2)                 # long pleats
         + .020 * np.exp(-((T - .36) / .06) ** 2) * (1 - .55 * Sg ** 2)                                    # bunched folds across
         + .026 * np.exp(-((T - .66) / .07) ** 2) * (1 - .45 * (Sg + .3) ** 2)
         + .008 * np.abs(Sg) ** 4 * (1.2 + np.sin(T * 13)))                                                  # the edges curling
    dT = Lp / (nt - 1); dS = np.maximum(wd, 1e-3) * 2 / (ns - 1)
    gt = np.gradient(Z, axis=0) / dT; gs = np.gradient(Z, axis=1) / dS
    N3 = np.dstack([-(gt * TX + gs * NX), -(gt * TY + gs * NY), np.ones_like(Z)]); N3 /= np.linalg.norm(N3, axis=2, keepdims=True)
    P3 = np.dstack([X, Y, Z]); Q = cam(P3.reshape(-1, 3)).reshape(nt, ns, 2); D = cam.depth(P3.reshape(-1, 3)).reshape(nt, ns)
    # light per quad, relative to a flat cloth there
    Pm = (P3[:-1, :-1] + P3[1:, :-1] + P3[1:, 1:] + P3[:-1, 1:]) / 4; Nm = (N3[:-1, :-1] + N3[1:, :-1] + N3[1:, 1:] + N3[:-1, 1:]) / 4
    lit = np.zeros(Pm.shape[:2]); fl = np.zeros(Pm.shape[:2])
    for Lq, pw in lights:
        v = np.asarray(Lq, float) - Pm; dd = np.linalg.norm(v, axis=2) + 1e-6; w_ = pw / (1 + (dd / 6.5) ** 2)
        lit += w_ * (.06 + .94 * np.clip((Nm * v).sum(2) / dd, 0, None)); fl += w_ * (.06 + .94 * np.clip(v[..., 2] / dd, 0, None))
    V = lit / (fl + 1e-6) * (.88 + .24 * smooth(.0, .025, Pm[..., 2]))
    Tm, Sm = (T[:-1, :-1] + T[1:, 1:]) / 2, (Sg[:-1, :-1] + Sg[1:, 1:]) / 2
    bf = cut[None, :-1] * 0 + Tm - (cut[None, :-1] + burn_len * (1 + .25 * np.sin(Sm * 5 + 1) + .1 * np.sin(Sm * 13 + 3)))
    lin, blu, gold = rgb('#e8d2b2'), rgb('#3a5aa2'), rgb('#d8a848')
    Cb, Cs, Ci, Cg = Cel(), Cel(ss=1), Cel(), Cel(ss=1)
    quads = sorted(((D[i:i + 2, j:j + 2].mean(), i, j) for i in range(nt - 1) for j in range(ns - 1)), reverse=True)
    for d, i, j in quads:
        q = np.array([Q[i, j], Q[i + 1, j], Q[i + 1, j + 1], Q[i, j + 1]]); m = q.mean(0); q = m + (q - m) * 1.12
        a_s = abs(Sm[i, j]); b_ = bf[i, j]
        col = gold if .84 < a_s < .89 else (blu if a_s > .78 else lin)
        if b_ < .06:                                                                             # scorched, then charred
            k = float(smooth(-.04, .06, b_)); col = col * (.35 + .65 * k) * (1 - .4 * (1 - k)) + rgb('#4a2a18') * .2 * (1 - k)
            if b_ < 0: col = rgb('#1c1210') * (1 + .5 * h1(seed, i, j)) + rgb('#4a2418') * float(smooth(-.05, 0., b_))
        Cb.fill(q, np.clip(col, 0, 1)); Cs.fill(q, (float(np.clip(V[i, j] / 2, 0, 1)),) * 3)
    lw = max(1., cam.scale((P[len(P) // 2, 0], P[len(P) // 2, 1], 0.)) / 320.)
    E1, E2 = Q[:, 0], Q[:, -1]
    edge = np.vstack([E1, Q[-1, :], E2[::-1], Q[0, ::-1]])
    outline(Ci, edge, lw * 1.2, INK, seed, press=.3)
    for i in (int(nt * .36), int(nt * .66)):                                                     # crests of the bunched folds
        Ci.line(Q[i, 3:-3], lw * .7, INK, taper=(.5, .5), seed=seed + i, alpha=.35)
    for j in (5, 9, 12):                                                                         # a few pleat lines along it
        i0 = int(nt * (.20 + .05 * (j % 3))); i1 = int(nt * (.80 - .06 * (j % 2)))
        Ci.line(Q[i0:i1, j], lw * .5, INK, taper=(.6, .6), seed=seed + 40 + j, alpha=.22)
    # the glowing front along the burn, embers in the char
    bi = np.array([int(np.argmax(bf[:, j] > 0)) for j in range(ns - 1)])
    fr = np.array([(Q[bi[j], j] + Q[bi[j], j + 1]) / 2 for j in range(ns - 1)]); fr = spl(fr, n=4)
    gl = (.75 + .25 * math.sin(t_ * 7.1) * math.sin(t_ * 3.3 + 1)) * glow
    Ci.line(fr, lw * 2.2, np.clip(rgb('#ff5a14') * (.6 + .4 * gl), 0, 1), taper=(.3, .3), seed=seed + 60, alpha=.9)
    Ci.line(fr, lw * .9, rgb('#ffd27a'), taper=(.4, .4), seed=seed + 61, alpha=.9 * gl)
    Cg.line(fr, lw * 7., rgb('#ff6a1e'), taper=(.2, .2), seed=seed + 63, alpha=.8 * gl)
    for k in range(10):
        j = int(r.integers(1, ns - 2)); e = Q[max(0, bi[j] - int(r.integers(0, 4))), j] + r.normal(0, lw, 2)
        tw = .5 + .5 * math.sin(t_ * (5 + k) + k * 1.7); rr = lw * (.9 + .8 * h1(seed, k, 5))
        o = e + np.c_[np.cos(np.linspace(0, 6.28, 8)), np.sin(np.linspace(0, 6.28, 8))] * rr
        Ci.fill(o, rgb('#ffb050'), .9 * gl * tw); Cg.fill(o * 1 + 0, rgb('#ff7a2a'), .6 * gl * tw)
    B = Cb.layer(); Ls = Cs.layer(); A = Ls[..., 3]
    b = BF.bbox(A > 0, 24)
    y0, y1, x0, x1 = b; sg = 2.2 * lw + 3.
    Vf = cv2.GaussianBlur(Ls[y0:y1, x0:x1, 0], (0, 0), sg) / (cv2.GaussianBlur(A[y0:y1, x0:x1], (0, 0), sg) + 1e-4) * 2.
    mul = np.array([.46, .38, .46], f32) + (1 - np.array([.46, .38, .46], f32)) * smooth(.30, .88, Vf)[..., None]
    add = (smooth(1.08, 1.5, Vf) * .22)[..., None] * rgb('#ffe2b0')
    sub = B[y0:y1, x0:x1]; sub[..., :3] = sub[..., :3] * mul + add * sub[..., 3:4]
    I = Ci.layer(); B = hizli.kat4(B, I)
    G = cv2.GaussianBlur(Cg.layer()[..., :3], (0, 0), 4. * lw)
    return B, G
