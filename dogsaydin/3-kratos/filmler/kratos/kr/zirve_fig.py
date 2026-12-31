"""The small full-figure cels of k20 / k24 / k25 (landscape scale, 60..450 px tall).
Norse Kratos (bald, ash skin, red tattoo band on the back of the skull, grey-brown full beard, fur mantle, leather straps, the Leviathan
axe on his back: dark wood haft, pale ice-blue head), Atreus (boy, brown hair tied back, green tunic, fur collar, bow across the back),
Faye (tall, long auburn braid, green-grey cloak).  Kratos is BROAD and HEAVY: thick arms at full length down to big fists.

Parts are polygons in local units (1 unit = Kratos's head height; y DOWN; origin = ground between the feet), drawn as hard cels:
flat shade colour + a lit plane on the key side (the part minus itself shifted away from the key) + tapered ink; the whole figure then
gets a coloured rim from the key (motor.karakter.rim).  draw(parts, org, s, lt) -> (premultiplied RGBA ROI, x0, y0)."""
import math
import numpy as np, cv2
from motor.ink import Cel, spl, resample
from motor.kit import outline
from motor.paint import rgb, f32
from motor.karakter import rim as krim

MAT = dict(skin='#dcd6cc', tat='#b3161c', beard='#8a8178', beard_dk='#4e463f', fur='#5a4b40', fur_lt='#8f7d68', fur_dk='#2e2620',
           leather='#5f3d27', leather_dk='#3a2418', strap='#4a2f1f', metal='#b8a27a', kilt='#4b3a30', cloth='#6a2c24', trous='#3c3634',
           boot='#3a2b22', wrap='#6c5a48', axe='#bde4f4', axe_dk='#5f90b4', axe_hi='#f4feff', haft='#4a3020', bundle='#cdbfa6', bundle_dk='#8f8070',
           a_skin='#e0b28c', a_hair='#74482a', a_tunic='#3a573c', a_fur='#8c765a', a_belt='#4a3020', a_trous='#4a4038', a_boot='#3d2e24',
           bow='#80522e', string='#e0d8c8', quiver='#5a3a24',
           f_hair='#8a3a1e', f_cloak='#5d6b5e', f_dress='#6e5a48', f_skin='#e6c2a2', f_belt='#4a3020')

# light presets: key = screen direction TOWARD the light; fill / gain = colour multipliers of the shade / lit plane; band = lit plane
# width (units); rim, rim2 = hot edge / soft glow; rim_amt; ink colour; amb = how much of the lit colour bleeds into the shade
LIGHTS = dict(
    sunset_back=dict(key=(-.92, -.38), fill='#585a80', gain='#ffcf98', band=.09, rim='#fff0d2', rim2='#ffb86a', rim_amt=1., ink='#191426', soft=.0),
    sun_side=dict(key=(-.85, -.52), fill='#4c5282', gain='#ffd8aa', band=.12, rim='#fff2da', rim2='#ffc27a', rim_amt=.9, ink='#1a1628', soft=.0),
    door=dict(key=(0., -1.), fill='#4a5478', gain='#ffc27a', band=.10, rim='#ffe2a8', rim2='#ff9a3a', rim_amt=1., ink='#140f18', soft=.0))


def C3(c): return rgb(c) if isinstance(c, str) else np.asarray(c, f32)


def A(*p): return np.array(p, float)


def ell(cx, cy, rx, ry, n=28, rot=0., a0=0., a1=2 * math.pi):
    t = np.linspace(a0, a1, n, endpoint=(a1 - a0) < 2 * math.pi - 1e-6); c, s = math.cos(rot), math.sin(rot)
    x, y = rx * np.cos(t), ry * np.sin(t); return np.c_[cx + x * c - y * s, cy + x * s + y * c]


def limb(chain, widths, n=8, cap0=True, cap1=True):
    """a tapered capsule along the joint chain (k, 2) with full widths per joint (k,): smooth, rounded ends"""
    chain = np.asarray(chain, float); Q = spl(chain, n=n) if len(chain) > 2 else np.linspace(chain[0], chain[-1], n + 1)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(chain, axis=0).T))]; sq = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]
    wq = np.interp(sq / max(sq[-1], 1e-9), s / max(s[-1], 1e-9), widths) * .5
    T = np.gradient(Q, axis=0); T /= np.hypot(*T.T)[:, None] + 1e-9; N = np.c_[-T[:, 1], T[:, 0]]
    Lf, Rt = Q + N * wq[:, None], Q - N * wq[:, None]
    out = [Lf]
    if cap1:
        a = math.atan2(N[-1, 1], N[-1, 0]); out.append(ell(Q[-1, 0], Q[-1, 1], wq[-1], wq[-1], 9, 0., a, a - math.pi)[1:-1])
    out.append(Rt[::-1])
    if cap0:
        a = math.atan2(-N[0, 1], -N[0, 0]); out.append(ell(Q[0, 0], Q[0, 1], wq[0], wq[0], 9, 0., a, a - math.pi)[1:-1])
    return np.vstack(out)


def fringe(P, n, depth, out, seed, jit=.35):
    """turn the open polyline P into a ragged fur edge: n tufts pointing along `out` (unit, local) by depth"""
    r = np.random.default_rng(seed); Q = resample(np.asarray(P, float), max(1e-3, np.hypot(*np.diff(P, axis=0).T).sum() / (4 * n)))
    m = len(Q); o = np.asarray(out, float); pts = []
    for i in range(m):
        ph = (i % 4) / 4.; k = i // 4
        if ph == 0: pts.append(Q[i])
        elif ph == .5: pts.append(Q[i] + o * depth * r.uniform(1 - jit, 1 + jit) + r.normal(0, depth * .15, 2))
        else: pts.append(Q[i] + o * depth * .25)
    return np.array(pts)


def fist(w, ang, size, open_=0., side=1., n=10):
    """a big fist (open_=0) opening into a flat, relaxed hand (1) at wrist w; ang = forearm direction (rad, local); side flips the thumb.
    -> list of polygons (fingers as one mitten shape with separations, then the palm, then the thumb)"""
    u = np.array([math.cos(ang), math.sin(ang)]); v = np.array([-u[1], u[0]]) * side; L = size
    def tf(P): P = np.asarray(P, float); return w + P[:, :1] * u + P[:, 1:2] * v
    o = float(np.clip(open_, 0, 1)); e = o * o * (3 - 2 * o)
    if e < .04:
        return [tf(spl(A((-.06, -.44), (.40, -.50), (.70, -.36), (.80, -.05), (.74, .32), (.50, .46), (-.06, .40)), True, n=4) * L)]
    lf = .14 + .52 * e; fan = .10 * e; lift = (1 - e) * .30                          # finger length, spread, curl (toward the palm side)
    tips = []
    for k, yy in enumerate((-.30, -.11, .08, .26)):
        ln = lf * (1 - .10 * abs(k - 1.2)); yk = yy * (1 + fan * 2)
        tips.append((.54 + ln, yk + lift + (k - 1.5) * fan * .5))
    top = [(.50, -.40)]
    for k, (tx, ty) in enumerate(tips):
        top += [(tx - .05, ty - .085), (tx + .02, ty), (tx - .05, ty + .085)]
    top += [(.50, .36)]
    mit = tf(spl(A(*top), True, corners=(0, len(top) - 1), n=3) * L)
    seps = [(tf(A((.58, (tips[k][1] + tips[k + 1][1]) / 2 - .02), (tips[k][0] - .10, (tips[k][1] + tips[k + 1][1]) / 2)) * L), .7) for k in range(3)]
    palm = tf(spl(A((-.05, -.42), (.36, -.46), (.60, -.38), (.62, .05), (.58, .36), (.36, .44), (-.05, .40)), True, n=4) * L)
    th_b = np.array([.16, .40]); th_t = th_b + (.20 + .26 * e) * np.array([math.cos(.95 - .55 * e), math.sin(.95 - .55 * e)])
    thumb = tf(limb(A(th_b, th_t), np.array([.22, .16]), n=3) * L)
    return [(mit, seps), palm, thumb]


class Fig:
    """collects parts: add(P, mat, band=None, lines=(), ink=1., z=0, deep=(), col=None)"""
    def __init__(self): self.parts = []

    def remap(self, yi, yo):
        """piecewise-linear remap of every y (proportions: longer legs etc.)"""
        def g(P): P = np.array(P, float); P[:, 1] = np.interp(P[:, 1], yi, yo); return P
        for p in self.parts:
            p['P'] = g(p['P']); p['deep'] = [g(q) for q in p['deep']]; p['hi'] = [(g(q), c) for q, c in p['hi']]; p['lines'] = [(g(q), w) for q, w in p['lines']]
        return self

    def add(self, P, mat, band=1., lines=(), ink=1., deep=(), col=None, hi=(), noink=False):
        self.parts.append(dict(P=np.asarray(P, float), mat=mat, band=band, lines=list(lines), ink=0. if noink else ink, deep=list(deep), col=col, hi=list(hi)))
        return self


def _wrap_smooth(P, k):
    if k <= .3 or len(P) < 8: return P
    r = int(3 * k) + 1; g = np.exp(-(np.arange(-r, r + 1) / k) ** 2 / 2); g /= g.sum()
    Q = np.vstack([P[-r:], P, P[:r]])
    return np.c_[np.convolve(Q[:, 0], g, 'valid'), np.convolve(Q[:, 1], g, 'valid')]


def silhouette(L, x0, y0, w, ink, seed=0):
    """one tapered ink line round the union of the figure (so it reads as one body, not segments)"""
    a8 = (L[..., 3] > .5).astype(np.uint8)
    cs, _ = cv2.findContours(a8, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    C = Cel(L.shape[1], L.shape[0], x0, y0)
    for i, c in enumerate(cs):
        if len(c) < 10: continue
        P = _wrap_smooth(c[:, 0, :].astype(float) + .5, max(.8, w * .45)) + (x0, y0)
        C.line(np.vstack([P, P[:1]]), w, ink, taper=(0, 0), press=.3, seed=seed + i, tremor=.12)
    D = C.rgba()
    return L * (1 - D[..., 3:4]) + D


def draw(fig, org, s, lt, flip=1., seed=0, lw=None, rim=True, pad=None):
    """render a Fig at screen origin org (ground point), s px per unit, light lt (dict or LIGHTS key); flip=-1 mirrors x.
    -> (premult RGBA ROI (h, w, 4), x0, y0)"""
    lt = LIGHTS[lt] if isinstance(lt, str) else lt
    org = np.asarray(org, float)
    def X(P): P = np.asarray(P, float); return org + np.c_[P[:, 0] * flip, P[:, 1]] * s
    allp = np.vstack([X(p['P']) for p in fig.parts]); pd = pad if pad is not None else int(8 + .5 * s)
    x0, y0 = np.floor(allp.min(0)).astype(int) - pd; x1, y1 = np.ceil(allp.max(0)).astype(int) + pd
    C = Cel(x1 - x0, y1 - y0, x0, y0)
    key = np.asarray(lt['key'], float); key = key / (np.hypot(*key) + 1e-9)
    fill, gain = C3(lt['fill']), C3(lt['gain']); ink = lt['ink']
    lws = lw if lw is not None else max(1.15, .075 * s)                               # silhouette pen; interior ~ .55 of it
    for i, p in enumerate(fig.parts):
        P = X(p['P']); col = C3(p['col'] if p['col'] is not None else MAT[p['mat']])
        base = np.clip(col * fill, 0, 1); lit = np.clip(col * gain, 0, 1.2)
        C.clip(P); C.fill(P, base)
        for q in p['deep']: C.fill(X(q), np.clip(base * .62, 0, 1))
        if p['band']:
            Ps = P - key * lt['band'] * p['band'] * s; C.fill([P, Ps], lit, evenodd=True)
        for q, qc in p['hi']: C.fill(X(q), np.clip(C3(MAT.get(qc, qc)) * (gain * .5 + .5), 0, 1.2))
        for ln, wt in p['lines']:
            Ln = X(ln)
            if len(Ln) >= 2: C.line(spl(Ln, n=5) if len(Ln) > 2 else Ln, max(.8, lws * .55 * wt), ink, taper=(.3, .5), press=.3, seed=seed + 31 * i + 7, tremor=.15)
        C.unclip()
        if p['ink'] > 0: outline(C, P, max(.9, lws * p['ink']), ink, seed=seed + i, press=.3, tremor=.15)
    L = C.rgba()
    if getattr(fig, 'sil', 0) > 0: L = silhouette(L, x0, y0, lws * fig.sil, ink, seed)
    if rim and lt.get('rim_amt', 0) > 0:
        k = s / 50.
        L = krim(L, -key[0] * 9 * k, -key[1] * 9 * k, lt['rim2'], .55 * lt['rim_amt'], 3.5 * k)
        L = krim(L, -key[0] * max(1.2, 2.6 * k), -key[1] * max(1.2, 2.6 * k), lt['rim'], lt['rim_amt'], .6)
    return L, int(x0), int(y0)


def put(img, L, x0, y0, op=1.):
    h, w = L.shape[:2]; H_, W_ = img.shape[:2]
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W_, x0 + w), min(H_, y0 + h)
    if xb <= xa or yb <= ya: return img
    S = L[ya - y0:yb - y0, xa - x0:xb - x0]; img[ya:yb, xa:xb] = img[ya:yb, xa:xb] * (1 - S[..., 3:4] * op) + S[..., :3] * op
    return img


# ------------------------------------------------------------------ Kratos from behind (k20 door, k25 summit)
KY_IN, KY_OUT = (-9., 0.), (-9., 0.)                                      # (kept for callers: the new figures are drawn in final proportions)


def ky(y): return float(y)


def hand_open(w, ang, L, side=1., spread=1., curl=.12):
    """an open hand at wrist w (forearm direction ang, local rad), back of the hand toward us: four spread fingers, the palm, the thumb.
    -> [(polygon, lines)] in draw order"""
    u = np.array([math.cos(ang), math.sin(ang)]); v = np.array([-u[1], u[0]]) * side
    def tf(P): P = np.asarray(P, float); return w + P[:, :1] * u * L + P[:, 1:2] * v * L
    out = []
    for k, (yy, ln, wd) in enumerate(((-.25, .46, .15), (-.085, .56, .16), (.08, .54, .155), (.235, .42, .14))):
        a = (k - 1.4) * .17 * spread; d = np.array([math.cos(a), math.sin(a)]); dc = np.array([math.cos(a + curl), math.sin(a + curl)])
        b0 = np.array([.50, yy]); m = b0 + d * ln * .52; t = m + dc * ln * .48
        out.append((tf(limb(A(b0, m, t), A(wd, wd * .92, wd * .74), n=4)), [(tf(A(m - d * .02 + np.array([-d[1], d[0]]) * wd * .3, m + np.array([d[1], -d[0]]) * wd * .3)), .5)]))
    palm = tf(spl(A((-.04, -.30), (.28, -.36), (.56, -.33), (.62, 0.), (.56, .32), (.26, .36), (-.04, .30)), True, n=3))
    out.append((palm, [(tf(A((.20, -.18), (.46, -.22))), .45), (tf(A((.20, .02), (.48, .02))), .45)]))
    th = limb(A((.10, .26), (.30, .48), (.50, .58)), A(.20, .17, .13), n=4)
    out.append((tf(th), []))
    return out


def _leg_back(F, hip, knee, ank, W_, seed, mat='trous', boot='boot', wrap='wrap', foot=1.):
    """a heavy leg from behind: thigh, knee, calf bulge, ankle; boot with a fur cuff and crossed wraps"""
    d1 = knee - hip; d2 = ank - knee
    chain = A(hip, hip + d1 * .45, knee, knee + d2 * .32, ank)
    F.add(limb(chain, np.array([1.12, 1.02, .70, .78, .52]) * W_, n=6), mat, band=.8, ink=.5,
          lines=[(A(knee + (-.16 * W_, -.10), knee + (.16 * W_, .02)), .6), (A(hip + d1 * .2 + (.20 * W_, 0), hip + d1 * .7 + (.26 * W_, 0)), .45)],
          deep=[limb(A(hip + d1 * .15 + (.22 * W_, 0), knee + (.18 * W_, -.1)), A(.30, .16) * W_)])
    top = knee + d2 * .38; bw = .80 * W_
    sh = spl(A(top + (-bw / 2, 0), top + (bw / 2, 0), ank + (bw * .46, .02), ank + (bw * .58, .30 * foot), ank + (bw * .50, .42 * foot), ank + (-bw * .50, .42 * foot),
               ank + (-bw * .58, .30 * foot), ank + (-bw * .46, .02)), True, corners=(0, 1, 4, 5), n=4)
    F.add(sh, boot, band=.8, ink=.55, lines=[(A(top + (-bw / 2, .25), top + (bw / 2, .55)), .7), (A(top + (bw / 2, .25), top + (-bw / 2, .55)), .7),
                                             (A(top + (-bw / 2, .70), top + (bw / 2, 1.00)), .7), (A(ank + (-bw * .52, .30 * foot), ank + (bw * .52, .30 * foot)), .6)])
    cuff = A(top + (-bw * .62, .10), top + (-bw * .58, -.16), top + (0, -.20), top + (bw * .58, -.16), top + (bw * .62, .10), top + (0, .16))
    F.add(fringe(spl(cuff, True, n=4), 10, .09, (0, -1), seed, .5), 'fur', band=1., ink=.5)


def kratos_back(reach=None, open_=0., breath=0., look=0., axe=True, seed=0, stance=1.):
    """Kratos from behind, heavy and natural: ragged fur mantle over big shoulders, the V back, a belt, the leather kilt with pleats,
    weight on his right leg (screen right), heavy arms with a real elbow and forearm taper, big fists.
    reach = None (both arms hang) or (ex, ey, wx, wy): the LEFT arm (screen left) out to elbow / wrist; open_ 0..1 opens that hand.
    Final proportions (head ~1 unit, ~7.6 tall).  Sets F.hand = the open palm's centre (local units) and F.sil = silhouette ink."""
    F = Fig(); F.sil = 1.0; b = -.04 * breath; st = stance
    # --- legs: weight on the right (screen right) leg, the left eased out with a soft knee
    _leg_back(F, A(-.62, -3.86), A(-.92 - .12 * st, -2.10), A(-1.10 - .22 * st, -.40), 1.0, seed + 21)
    _leg_back(F, A(.62, -3.96), A(.66, -2.16), A(.66, -.44), 1.0, seed + 22)
    # --- kilt: dark red cloth under leather tassets, pleated, stitched hems, a little swing toward the free leg
    F.add(spl(A((-1.16, -4.14), (1.16, -4.14), (1.32, -3.50), (1.38, -2.96), (.40, -2.84), (-.50, -2.88), (-1.44, -3.00), (-1.34, -3.52)), True, corners=(0, 1, 3, 6), n=4), 'cloth', band=.7, ink=.5,
          lines=[(A((x, -4.0), (x * 1.15, -2.96)), .55) for x in (-.70, -.20, .30, .80)])
    for k, (xx, ln, tw) in enumerate(((-1.02, 1.12, -.06), (-.52, 1.24, -.03), (0., 1.30, 0.), (.52, 1.22, .03), (1.02, 1.10, .06))):
        y0 = -4.14; y1 = y0 + ln; w0, w1 = .30, .36
        P = spl(A((xx - w0, y0), (xx + w0, y0), (xx + w1 + tw * 3, y1 - .10), (xx + tw * 3 + .02, y1 + .02), (xx - w1 + tw * 3, y1 - .08)), True, corners=(0, 1), n=4)
        F.add(P, 'leather', band=.9, ink=.5, lines=[(A((xx + .02, y0 + .15), (xx + tw * 3 + .03, y1 - .14)), .5), (A((xx - w1 * .8 + tw * 3, y1 - .22), (xx + w1 * .8 + tw * 3, y1 - .24)), .4)],
              deep=[A((xx + w0 * .35, y0 + .1), (xx + w0, y0 + .1), (xx + w1 + tw * 3, y1 - .12), (xx + w1 * .4 + tw * 3, y1 - .06))])
    # --- belt with a pouch on the right hip
    F.add(spl(A((-1.20, -4.48), (1.20, -4.50), (1.22, -4.06), (-1.22, -4.04)), True, corners=(0, 1, 2, 3), n=2), 'leather_dk', band=.5, ink=.6,
          lines=[(A((-1.18, -4.30), (1.18, -4.31)), .45)])
    F.add(spl(A((.70, -4.40), (1.10, -4.40), (1.14, -3.78), (.92, -3.66), (.70, -3.78)), True, corners=(0, 1), n=3), 'leather', band=.9, ink=.55, lines=[(A((.72, -4.12), (1.12, -4.12)), .5)])
    # --- the back: V shape, lats, spine; the harness strap
    tor = spl(A((-.52, -6.52 + b), (-1.10, -6.30 + b), (-1.52, -6.06 + b), (-1.74, -5.66 + b), (-1.70, -5.16), (-1.52, -4.80), (-1.30, -4.52), (-1.18, -4.36),
                (1.18, -4.36), (1.30, -4.52), (1.52, -4.80), (1.70, -5.16), (1.74, -5.66 + b), (1.52, -6.06 + b), (1.10, -6.30 + b), (.52, -6.52 + b)), True, corners=(7, 8), n=5)
    F.add(tor, 'skin', band=1., ink=.5, lines=[(A((0., -5.0), (.03, -4.55), (0., -4.40)), .8), (A((-.55, -4.98), (-1.05, -4.62), (-1.20, -4.42)), .55),
                                               (A((.55, -4.98), (1.05, -4.62), (1.20, -4.42)), .55), (A((-.38, -4.75), (-.40, -4.45)), .45), (A((.38, -4.75), (.40, -4.45)), .45)],
          deep=[A((-.07, -5.0), (.07, -5.0), (.06, -4.40), (-.06, -4.40)), spl(A((1.70, -5.2), (1.48, -4.80), (1.24, -4.48), (1.02, -4.40), (1.18, -4.76), (1.40, -5.10)), True, n=3)])
    F.add(limb(A((1.32, -5.30), (.20, -4.86), (-1.10, -4.44)), A(.22, .22, .22)), 'strap', band=.5, ink=.5)
    # --- arms
    def arm(sg, E, Wr, open_=0.):
        S = A(sg * 1.52, -5.80 + b); d1 = E - S; d2 = Wr - E
        nrm = np.array([d1[1], -d1[0]]) / (np.hypot(*d1) + 1e-9) * sg          # outward of the upper arm
        chain = A(S, S + d1 * .45 + nrm * .06, E, E + d2 * .30, Wr)
        F.add(limb(chain, A(1.14, 1.06, .74, .84, .56), n=6), 'skin', band=1., ink=.5,
              lines=[(A(S + d1 * .25 - nrm * .18, S + d1 * .78 - nrm * .12), .5), (A(E - d1 * .08 + nrm * .08, E + d2 * .06 - nrm * .14), .55)],
              deep=[limb(A(S + d1 * .15 - nrm * .32, E - d1 * .12 - nrm * .26), A(.26, .14))])
        if sg < 0: F.add(limb(A(S + d1 * .10 + nrm * .02, E - d1 * .06 + nrm * .06), A(.20, .17)), 'tat', band=.4, ink=.3)
        u = d2 / (np.hypot(*d2) + 1e-9); nn = np.array([u[1], -u[0]]); b0, b1 = E + u * .34, Wr - u * .04
        F.add(limb(A(b0, b0 + (b1 - b0) * .5, b1), A(.92, .86, .66), cap0=False, cap1=False), 'leather', band=.9, ink=.55,
              lines=[(A(b0 + nn * .44 + u * .30, b0 - nn * .44 + u * .30), .55), (A(b1 + nn * .34 - u * .22, b1 - nn * .34 - u * .22), .55), (A(b0 + u * .05, b1 - u * .05), .35)])
        ang = math.atan2(u[1], u[0])
        if open_ > .02:
            for P, ln in hand_open(Wr + u * .02, ang, .95 * (.85 + .15 * open_), side=-sg, spread=open_):
                F.add(P, 'skin', band=.9, ink=.5, lines=ln)
            F.hand = Wr + u * .55
        else:
            for P in fist(Wr - u * .02, ang, .94, 0., side=-sg): F.add(P, 'skin', band=.9, ink=.6, lines=[(A(Wr + u * .52 + nn * .3, Wr + u * .58 - nn * .3), .45)])
    F.hand = None
    arm(1, A(1.96, -4.30 + b * .5), A(2.02, -3.02))
    if reach is None: arm(-1, A(-1.96, -4.30 + b * .5), A(-2.02, -3.02))
    else: arm(-1, A(reach[0], reach[1]), A(reach[2], reach[3]), open_)
    # --- head from behind: bald skull, the red band, the beard showing at the jaw
    hx = look * .25; hy = -7.00 + b
    for sg in (-1, 1):                                                                  # small ears, then the beard at the jaw
        F.add(spl(A((hx + sg * .50, hy - .14), (hx + sg * .63, hy - .08), (hx + sg * .64, hy + .16), (hx + sg * .55, hy + .30), (hx + sg * .48, hy + .20)), True, n=3), 'skin', band=.8, ink=.5,
              deep=[ell(hx + sg * .565, hy + .06, .035, .10, 8)])
        F.add(spl(A((hx + sg * .40, hy + .26), (hx + sg * .62, hy + .40), (hx + sg * .64, hy + .70), (hx + sg * .42, hy + .80), (hx + sg * .30, hy + .55)), True, n=3), 'beard', band=.8, ink=.5)
    F.add(spl(A((hx, hy - .62), (hx + .37, hy - .52), (hx + .54, hy - .16), (hx + .54, hy + .26), (hx + .42, hy + .58), (hx, hy + .68), (hx - .42, hy + .58), (hx - .54, hy + .26), (hx - .54, hy - .16), (hx - .37, hy - .52)), True, n=5),
          'skin', band=1.2, ink=.5, deep=[spl(A((hx + .30, hy - .48), (hx + .51, hy - .10), (hx + .47, hy + .40), (hx + .22, hy + .66), (hx + .30, hy + .20), (hx + .34, hy - .14)), True, n=4)],
          lines=[(A((hx - .16, hy + .50), (hx, hy + .56), (hx + .16, hy + .50)), .5)])
    F.add(spl(A((hx - .02, hy - .62), (hx - .22, hy - .32), (hx - .28, hy + .10), (hx - .26, hy + .56), (hx - .44, hy + .50), (hx - .51, hy + .06), (hx - .42, hy - .34), (hx - .18, hy - .60)), True, n=4),
          'tat', band=.7, ink=.3)
    # --- the fur mantle: a heavy ragged pelt over the shoulders, the collar rising round the neck, long clumped tufts at the hem
    top = A((-2.12, -5.10 + b), (-2.08, -5.84 + b), (-1.76, -6.40 + b), (-1.18, -6.60 + b), (-.58, -6.62 + b), (0., -6.56 + b), (.58, -6.62 + b), (1.18, -6.60 + b), (1.76, -6.40 + b),
            (2.08, -5.84 + b), (2.12, -5.10 + b))
    hem = A((2.12, -5.10 + b), (1.70, -5.02), (1.10, -4.92), (.40, -4.84), (-.40, -4.84), (-1.10, -4.92), (-1.70, -5.02), (-2.12, -5.10 + b))
    r = np.random.default_rng(seed + 9)
    hemf = fringe(spl(hem, n=8), 22, .30, (0, 1), seed + 4, .7)
    mant = np.vstack([fringe(spl(top, n=6), 13, .15, (0, -1), seed + 3, .6), hemf])
    F.add(mant, 'fur', band=1.4, ink=.55, lines=[(A((x + r.normal(0, .05), -6.30 + abs(x) * .16), (x * 1.04, -5.65 + abs(x) * .1), (x * 1.06 + r.normal(0, .06), -5.05 + abs(x) * .05)), .55)
                                                for x in np.linspace(-1.7, 1.7, 11)],
          deep=[spl(A((-2.0, -5.30), (-1.0, -5.12), (0., -5.04), (1.0, -5.12), (2.0, -5.30), (2.0, -4.98), (0., -4.70), (-2.0, -4.98)), True, n=4)])
    # --- the Leviathan axe on his back: leather-wrapped haft from the left hip to the right shoulder blade, the head across the mantle
    if axe:
        h0, h1 = A(-1.18, -3.86), A(1.08, -5.62); u = (h1 - h0) / np.hypot(*(h1 - h0)); v = np.array([-u[1], u[0]])   # v: down-right of the haft
        F.add(limb(A(h0 - u * .12, h1 + u * .22), A(.17, .17)), 'haft', band=.6, ink=.6, lines=[(A(h0 + u * (.2 + .16 * k) + v * .09, h0 + u * (.28 + .16 * k) - v * .09), .5) for k in range(6)])
        F.add(ell(*(h0 - u * .16), .14, .14, 10), 'metal', band=.8, ink=.6)
        def bl(a, c): return h1 + (u * a + v * c) * .92
        head = spl(np.array([bl(.42, .02), bl(.46, .30), bl(.62, .62), bl(.92, 1.06), bl(.70, 1.32), bl(.22, 1.48), bl(-.34, 1.46), bl(-.86, 1.22), bl(-1.00, .92), bl(-.66, .78),
                             bl(-.40, .56), bl(-.34, .30), bl(-.36, .02)]), True, corners=(3, 7, 8, 12, 0), n=4)
        edge = spl(np.array([bl(.92, 1.06), bl(.70, 1.32), bl(.22, 1.48), bl(-.34, 1.46), bl(-.86, 1.22), bl(-.70, 1.14), bl(-.30, 1.30), bl(.20, 1.32), bl(.60, 1.18)]), True, corners=(0, 4), n=4)
        F.add(head, 'axe', band=1.6, ink=.9, deep=[spl(np.array([bl(.30, .20), bl(.34, .56), bl(.10, .86), bl(-.24, .70), bl(-.22, .24)]), True, n=3)],
              lines=[(np.array([bl(.16, .36), bl(.02, .58), bl(-.12, .40)]), .55), (np.array([bl(.20, .70), bl(-.04, .92)]), .45), (np.array([bl(-.40, .94), bl(-.10, 1.10), bl(.30, 1.08)]), .45)])
        F.add(edge, 'axe_dk', band=.3, ink=.0)
        F.add(limb(np.array([bl(.84, 1.06), bl(.62, 1.26), bl(.20, 1.40), bl(-.32, 1.38), bl(-.80, 1.17)]), A(.05, .06, .06, .06, .05), n=3), 'axe_hi', band=0., ink=0.)
        F.add(limb(A(bl(.44, -.14), bl(-.38, -.14)), A(.30, .30)), 'metal', band=.8, ink=.6)
    return F


# ------------------------------------------------------------------ Atreus from behind (k25)
def atreus_back(reach=None, open_=0., look=0., seed=0, rside=1):
    """the boy from behind, natural: hair tied back, fur collar, green tunic with a belt, the bow and string across his back, weight on one leg.
    local units are Kratos's (the boy ~4.6 tall).  reach = (ex, ey, wx, wy) for his RIGHT arm (screen right), or the left with rside=-1.
    Sets F.hand (open palm centre, local)."""
    F = Fig(); F.sil = 1.0; F.hand = None
    _leg_back(F, A(-.28, -1.86), A(-.36, -1.02), A(-.44, -.24), .44, seed + 21, mat='a_trous', boot='a_boot', wrap='a_belt', foot=.56)
    _leg_back(F, A(.28, -1.88), A(.30, -1.04), A(.32, -.24), .44, seed + 22, mat='a_trous', boot='a_boot', wrap='a_belt', foot=.56)
    F.add(spl(A((-.62, -3.30), (.62, -3.30), (.74, -2.40), (.84, -1.56), (.30, -1.48), (-.20, -1.52), (-.86, -1.60), (-.74, -2.40)), True, corners=(3, 6), n=4), 'a_tunic', band=1., ink=.5,
          lines=[(A((-.40, -2.20), (-.50, -1.60)), .5), (A((.10, -2.20), (.12, -1.54)), .5), (A((.50, -2.24), (.62, -1.60)), .5), (A((0., -3.1), (.02, -2.5)), .5)])
    F.add(spl(A((-.72, -2.50), (.72, -2.52), (.73, -2.30), (-.73, -2.28)), True, corners=(0, 1, 2, 3), n=2), 'a_belt', band=.5, ink=.55)
    def arm(sg, E, Wr, open_=0.):
        S = A(sg * .62, -3.12); d1 = E - S; d2 = Wr - E
        chain = A(S, S + d1 * .5, E, E + d2 * .4, Wr)
        F.add(limb(chain, A(.44, .40, .32, .34, .28), n=5), 'a_tunic', band=1., ink=.5, lines=[(A(E - d1 * .1, E + d2 * .1), .45)])
        u = d2 / (np.hypot(*d2) + 1e-9); ang = math.atan2(u[1], u[0])
        F.add(limb(A(Wr - u * .26, Wr - u * .02), A(.31, .28), cap0=False), 'a_belt', band=.6, ink=.5)
        if open_ > .02:
            for P, ln in hand_open(Wr, ang, .52 * (.85 + .15 * open_), side=-sg, spread=open_): F.add(P, 'a_skin', band=.9, ink=.5, lines=ln)
            F.hand = Wr + u * .30
        else:
            for P in fist(Wr, ang, .42, 0., side=-sg): F.add(P, 'a_skin', band=.9, ink=.6)
    for sg in (-1, 1):
        if reach is None or sg != rside: arm(sg, A(sg * .76, -2.42), A(sg * .80, -1.74))
        else: arm(sg, A(reach[0], reach[1]), A(reach[2], reach[3]), open_)
    # the bow across his back (right shoulder to left hip), string inside, and a small quiver
    b0, b1 = A(.80, -3.92), A(-.74, -1.62); mid = (b0 + b1) / 2; nrm = np.array([-(b1 - b0)[1], (b1 - b0)[0]]); nrm /= np.hypot(*nrm)
    stave = spl(A(b0 + nrm * .04, mid + nrm * .30, b1 + nrm * .04), n=8)
    F.add(limb(A(b0 + (b1 - b0) * .04, b1 - (b1 - b0) * .04), A(.035, .035)), 'string', band=0, ink=0.)
    F.add(limb(stave, np.linspace(.12, .10, len(stave)), n=1), 'bow', band=.8, ink=.6, lines=[(A(mid + nrm * .30 - (b1 - b0) * .03, mid + nrm * .30 + (b1 - b0) * .03), .9)])
    F.add(spl(A((-.36, -3.18), (-.10, -3.24), (-.08, -2.66), (-.32, -2.62)), True, corners=(0, 1, 2, 3), n=2), 'quiver', band=.8, ink=.5)
    for k in range(3): F.add(limb(A((-.30 + k * .08, -3.20), (-.33 + k * .09, -3.46)), A(.05, .03)), 'string', band=0, ink=.4)
    F.add(fringe(spl(A((-.76, -3.16), (-.50, -3.44), (0., -3.54), (.50, -3.44), (.76, -3.16), (.40, -3.02), (0., -2.98), (-.40, -3.02), (-.76, -3.16)), n=4), 16, .12, (0, -1), seed + 7, .6),
          'a_fur', band=1., ink=.5)
    hx = look * .2
    for sg in (-1, 1): F.add(ell(hx + sg * .42, -3.92, .075, .12, 10), 'a_skin', band=.8, ink=.5)
    F.add(spl(A((hx - .36, -3.70), (hx - .40, -4.00), (hx - .30, -4.30), (hx, -4.42), (hx + .30, -4.30), (hx + .40, -4.00), (hx + .36, -3.70), (hx + .20, -3.54), (hx - .20, -3.54)), True, n=4),
          'a_skin', band=1., ink=.5)
    hair = spl(A((hx, -4.46), (hx + .30, -4.36), (hx + .42, -4.08), (hx + .42, -3.86), (hx + .30, -3.76), (hx + .14, -3.80), (hx, -3.76), (hx - .14, -3.80), (hx - .30, -3.76),
                 (hx - .42, -3.86), (hx - .42, -4.08), (hx - .30, -4.36)), True, n=4)
    F.add(hair, 'a_hair', band=1.2, ink=.55, lines=[(A((hx - .28, -4.22), (hx - .12, -3.98), (hx - .05, -3.76)), .5), (A((hx + .26, -4.24), (hx + .11, -3.98), (hx + .05, -3.76)), .5),
                                                   (A((hx - .02, -4.40), (hx, -4.05)), .45)])
    F.add(limb(A((hx, -4.02), (hx + .05, -3.72), (hx + .09, -3.40), (hx + .05, -3.16)), A(.22, .19, .13, .05)), 'a_hair', band=1., ink=.55,
          lines=[(A((hx + .02, -3.90), (hx + .07, -3.40)), .4)])
    F.add(ell(hx + .01, -4.00, .13, .07, 10), 'leather', band=.6, ink=.5)
    return F


# ------------------------------------------------------------------ side views, walking to the right (k24 climb)
def _rot(P, a, c=(0., 0.)):
    P = np.asarray(P, float) - c; cs, sn = math.cos(a), math.sin(a); return np.c_[P[:, 0] * cs - P[:, 1] * sn, P[:, 0] * sn + P[:, 1] * cs] + c


def _leg(hip, ph, thigh, shin, stride=.42, lift=.75):
    """hip -> (knee, ankle) for walk phase ph (rad); angles from straight down, positive = forward (+x)"""
    a = stride * math.sin(ph); k = lift * max(0., math.sin(ph + math.pi / 2)) ** 1.5 * (math.cos(ph) > 0) + .10
    kn = hip + thigh * np.array([math.sin(a), math.cos(a)]); an = kn + shin * np.array([math.sin(a - k), math.cos(a - k)])
    return kn, an


def kratos_side(ph, lean=.12, bundle=True, seed=0):
    """Kratos in profile walking right up a slope (heavy, slow): a broad pelt over the shoulders, a deep chest, thick arms with an elbow
    and a forearm taper down to big fists, the pleated kilt, heavy thighs and boots; the bundle with her ashes on his back, the axe below
    it.  ph = walk phase."""
    F = Fig(); F.sil = 1.0; bob = -.06 * abs(math.cos(ph)); hip = A(0., -3.46 + bob)
    legs = [(ph + math.pi, 'far'), (ph, 'near')]
    arms_sw = [(.30 * math.sin(ph), 'far'), (.30 * math.sin(ph + math.pi), 'near')]
    def leg(p, far=False):
        kn, an = _leg(hip, p, 1.74, 1.66, .30, .45); dk = .62 if far else 1.
        F.add(limb(A(hip, hip + (kn - hip) * .45, kn, kn + (an - kn) * .32, an), A(1.20, 1.06, .72, .82, .56), n=5), 'trous', band=.7, ink=.5, col=C3(MAT['trous']) * dk)
        d = an - kn; d /= np.hypot(*d) + 1e-9; fwd = np.array([-d[1], d[0]]) * -1; fwd = fwd if fwd[0] > 0 else -fwd
        boot = A(an - d * .70 - fwd * .36, an - d * .70 + fwd * .34, an + d * .12 + fwd * .40, an + d * .28 + fwd * .70, an + d * .36 - fwd * .40)
        F.add(spl(boot, True, corners=(3, 4), n=3), 'boot', band=.8, ink=.5, col=C3(MAT['boot']) * dk)
        F.add(fringe(spl(A(an - d * .80 - fwd * .42, an - d * .64 + fwd * .42), n=3), 5, .10, -d, seed + int(far)), 'fur', band=.8, ink=.4, col=C3(MAT['fur']) * dk)
    def arm(sw, far=False):
        dk = .62 if far else 1.
        S = A(.14, -5.78 + bob); E = S + 1.56 * np.array([math.sin(sw), math.cos(sw)]); Wr = E + 1.34 * np.array([math.sin(sw + .28), math.cos(sw + .28)])
        F.add(limb(A(S, S + (E - S) * .45 + (.06, 0), E, E + (Wr - E) * .30, Wr), A(1.12, 1.04, .72, .84, .58), n=5), 'skin', band=1., ink=.5, col=C3(MAT['skin']) * dk)
        d = Wr - E; ang = math.atan2(d[1], d[0]); u = d / (np.hypot(*d) + 1e-9)
        F.add(limb(A(E + u * .34, Wr - u * .05), A(.88, .66), cap0=False, cap1=False), 'leather', band=.8, ink=.5, col=C3(MAT['leather']) * dk)
        for P in fist(Wr - u * .02, ang, .96, 0., side=1.): F.add(P if not isinstance(P, tuple) else P[0], 'skin', band=.9, ink=.6, col=C3(MAT['skin']) * dk)
    arm(arms_sw[0][0], True); leg(legs[0][0], True)
    # torso in profile: deep chest forward, broad back, belly, waist
    tor = spl(A((.30, -6.50 + bob), (.86, -6.10 + bob), (1.14, -5.42 + bob), (1.08, -4.70 + bob), (.86, -4.12 + bob), (.74, -3.64 + bob), (-.74, -3.64 + bob), (-.90, -4.22 + bob),
                (-1.08, -4.92 + bob), (-1.06, -5.64 + bob), (-.70, -6.24 + bob), (-.22, -6.54 + bob)), True, corners=(5, 6), n=5)
    F.add(tor, 'skin', band=1., ink=.5, lines=[(A((1.02, -5.04 + bob), (.60, -4.88 + bob), (.22, -5.08 + bob)), .6), (A((.90, -4.46 + bob), (.50, -4.36 + bob)), .45)])
    # the kilt: pleated leather over cloth, a belt
    F.add(spl(A((-.84, -3.88 + bob), (.84, -3.88 + bob), (1.00, -3.00), (.94, -2.56), (-.12, -2.48), (-1.00, -2.60), (-1.04, -3.04)), True, corners=(0, 1), n=4), 'leather', band=.8, ink=.5,
          lines=[(A((x, -3.80 + bob), (x * 1.12 + .02, -2.58)), .55) for x in (-.62, -.22, .18, .56)])
    F.add(A((-.86, -4.10 + bob), (.88, -4.10 + bob), (.90, -3.72 + bob), (-.88, -3.72 + bob)), 'leather_dk', band=.5, ink=.5)
    # the axe on his back: haft along the back, the pale-blue head behind his hip
    h0, h1 = A(-1.00, -5.94 + bob), A(-.80, -3.30 + bob); u = (h1 - h0) / np.hypot(*(h1 - h0)); v = np.array([-u[1], u[0]]); v = v if v[0] < 0 else -v
    F.add(limb(A(h0 - u * .2, h1), A(.16, .16)), 'haft', band=.6, ink=.5)
    def bl(a, c): return h1 + u * a + v * c
    F.add(spl(np.array([bl(-.40, .05), bl(-.46, .40), bl(-.72, .80), bl(-.38, 1.22), bl(.22, 1.34), bl(.56, 1.18), bl(.46, .96), bl(.30, .62), bl(.28, .30), bl(.30, .05)]),
              True, corners=(5, 9), n=4), 'axe', band=1.6, ink=.8)
    # the bundle with her ashes, tied on the upper back, a strap over the shoulder
    if bundle:
        bc = A(-1.22, -5.14 + bob)
        F.add(spl(A(bc + (.10, -.58), bc + (-.32, -.60), bc + (-.60, -.20), bc + (-.64, .32), bc + (-.42, .66), bc + (.05, .70), bc + (.32, .42), bc + (.34, -.20)), True, n=5), 'bundle', band=1.4, ink=.6,
              lines=[(A(bc + (-.47, .05), bc + (-.21, .31), bc + (.12, .31)), .6), (A(bc + (-.40, -.36), bc + (-.50, .20)), .5)])
        F.add(spl(A(bc + (-.18, -.58), bc + (-.31, -.90), bc + (-.08, -.99), bc + (.06, -.83), bc + (-.02, -.57)), True, n=3), 'bundle', band=1.2, ink=.6)
        F.add(limb(A(bc + (-.25, -.60), bc + (.02, -.62)), A(.11, .11)), 'strap', band=0, ink=.4)
        F.add(limb(A((-.58, -6.20 + bob), (.38, -5.58 + bob), (.84, -4.72 + bob)), A(.17, .17, .17)), 'strap', band=.5, ink=.5)
    # the pelt over the shoulders: a big hump from the neck over the shoulder and down the back, ragged hem
    mt = A((-1.10, -5.40 + bob), (-1.00, -6.14 + bob), (-.44, -6.60 + bob), (.22, -6.66 + bob), (.74, -6.36 + bob), (.98, -5.86 + bob))
    mb = A((.98, -5.86 + bob), (.66, -5.30 + bob), (.10, -5.06 + bob), (-.50, -4.98 + bob), (-1.10, -5.04 + bob), (-1.10, -5.40 + bob))
    F.add(np.vstack([fringe(spl(mt, n=5), 11, .15, (0, -1), seed + 3, .55), fringe(spl(mb, n=5), 12, .26, (0, 1), seed + 4, .6)]), 'fur', band=1.3, ink=.5,
          lines=[(A((x, -6.40 + bob), (x - .05, -5.30 + bob)), .5) for x in (-.70, -.25, .25)])
    # head in profile: bald skull, heavy brow, the grey-brown beard jutting forward and down
    hx, hy = .18, -7.04 + bob
    head = spl(A((hx - .02, hy - .60), (hx + .40, hy - .46), (hx + .58, hy - .12), (hx + .66, hy + .08), (hx + .58, hy + .20), (hx + .60, hy + .40), (hx + .40, hy + .55),
                 (hx - .10, hy + .52), (hx - .42, hy + .25), (hx - .48, hy - .15), (hx - .34, hy - .48)), True, corners=(3,), n=4)
    F.add(head, 'skin', band=1.2, ink=.55, deep=[ell(hx + .40, hy + .06, .07, .05, 8)], lines=[(A((hx + .30, hy - .10), (hx + .56, hy - .14)), .9)])
    F.add(spl(A((hx + .02, hy - .60), (hx - .20, hy - .55), (hx - .38, hy - .38), (hx - .30, hy - .34), (hx - .14, hy - .48), (hx + .06, hy - .53)), True, n=3), 'tat', band=.6, ink=.3)
    F.add(spl(A((hx + .12, hy + .18), (hx + .58, hy + .26), (hx + .76, hy + .64), (hx + .64, hy + 1.08), (hx + .38, hy + .98), (hx + .08, hy + .66), (hx - .04, hy + .38)), True, corners=(3,), n=4),
          'beard', band=1., ink=.6, lines=[(A((hx + .30, hy + .40), (hx + .48, hy + .80)), .5)])
    leg(legs[1][0]); arm(arms_sw[1][0])
    for p in F.parts:                                                                   # lean into the climb
        p['P'] = _rot(p['P'], lean); p['deep'] = [_rot(q, lean) for q in p['deep']]; p['hi'] = [(_rot(q, lean), c) for q, c in p['hi']]; p['lines'] = [(_rot(q, lean), w) for q, w in p['lines']]
    return F


def atreus_side(ph, lean=.10, seed=0):
    """the boy in profile walking right, quicker steps; bow across his back"""
    F = Fig(); F.sil = 1.0; bob = -.05 * abs(math.cos(ph)); hip = A(0., -1.80 + bob)
    def leg(p):
        kn, an = _leg(hip, p, .92, .86, .38, .55)
        F.add(limb(A(hip, kn, an), A(.44, .34, .30)), 'a_trous', band=.7)
        d = an - kn; d /= np.hypot(*d) + 1e-9; fwd = np.array([1., 0.])
        F.add(spl(A(an - d * .20 - fwd * .14, an - d * .20 + fwd * .14, an + d * .10 + fwd * .34, an + d * .14 - fwd * .18), True, corners=(2, 3), n=3), 'a_boot', band=.7)
    def arm(sw):
        S = A(.04, -3.12 + bob); E = S + .78 * np.array([math.sin(sw), math.cos(sw)]); Wr = E + .66 * np.array([math.sin(sw + .3), math.cos(sw + .3)])
        F.add(limb(A(S, E, Wr), A(.36, .30, .28)), 'a_tunic', band=1.)
        d = Wr - E; ang = math.atan2(d[1], d[0])
        for P in fist(Wr, ang, .40, 0., side=1.): F.add(P if not isinstance(P, tuple) else P[0], 'a_skin', band=.9, ink=.8)
    arm(.40 * math.sin(ph)); leg(ph + math.pi)
    # bow behind him
    b0, b1 = A(-.05, -3.62 + bob), A(-.62, -1.92 + bob)
    F.add(limb(spl(A(b0, (b0 + b1) / 2 + (-.26, -.08), b1), n=6), np.full(13, .09), n=1), 'bow', band=.8, ink=.7)
    F.add(limb(A(b0, b1), A(.03, .03)), 'string', band=0, ink=0.)
    F.add(spl(A((.20, -3.42 + bob), (.42, -3.10 + bob), (.46, -2.40 + bob), (.50, -1.72 + bob), (-.46, -1.72 + bob), (-.48, -2.50 + bob), (-.42, -3.10 + bob), (-.20, -3.42 + bob)), True, corners=(3, 4), n=4),
          'a_tunic', band=1.)
    F.add(A((-.47, -2.48 + bob), (.47, -2.48 + bob), (.47, -2.30 + bob), (-.47, -2.30 + bob)), 'a_belt', band=.5)
    F.add(fringe(spl(A((-.45, -3.18 + bob), (-.25, -3.46 + bob), (.15, -3.50 + bob), (.42, -3.22 + bob)), n=4), 7, .08, (0, -1), seed + 7), 'a_fur', band=1.)
    hx, hy = .06, -3.92 + bob
    F.add(spl(A((hx + .32, hy - .05), (hx + .40, hy + .12), (hx + .30, hy + .38), (hx, hy + .42), (hx - .10, hy + .20)), True, n=3), 'a_skin', band=1.)
    F.add(spl(A((hx, hy - .44), (hx + .30, hy - .34), (hx + .38, hy - .06), (hx + .10, hy + .02), (hx - .06, hy + .30), (hx - .34, hy + .18), (hx - .40, hy - .16), (hx - .26, hy - .40)), True, n=4),
          'a_hair', band=1.2)
    F.add(limb(A((hx - .34, hy - .08), (hx - .52, hy + .10), (hx - .58, hy + .40)), A(.15, .12, .06)), 'a_hair', band=.8, ink=.7)
    leg(ph); arm(.40 * math.sin(ph + math.pi))
    for p in F.parts:
        p['P'] = _rot(p['P'], lean); p['deep'] = [_rot(q, lean) for q in p['deep']]; p['hi'] = [(_rot(q, lean), c) for q, c in p['hi']]; p['lines'] = [(_rot(q, lean), w) for q, w in p['lines']]
    return F


# ------------------------------------------------------------------ front views in the doorway (k20), back-lit by the warm room
def _face(F, cx, cy, rx, ry, mat, hair, seed, fem=True):
    """a small front face: skin oval with a shade side, eyes, brows, nose and mouth as ink ticks, hair cap over the forehead"""
    e = ry * .06
    F.add(spl(A((cx, cy - ry), (cx + rx * .92, cy - ry * .55), (cx + rx, cy), (cx + rx * .62, cy + ry * .78), (cx, cy + ry), (cx - rx * .62, cy + ry * .78),
                (cx - rx, cy), (cx - rx * .92, cy - ry * .55)), True, n=4), mat, band=.5,
          deep=[spl(A((cx + rx * .35, cy - ry * .9), (cx + rx, cy - ry * .2), (cx + rx * .62, cy + ry * .8), (cx + rx * .2, cy + ry), (cx + rx * .55, cy + ry * .1)), True, n=3)],
          lines=[(A((cx - rx * .62, cy - ry * .06), (cx - rx * .22, cy - ry * .04)), 1.0), (A((cx + rx * .22, cy - ry * .04), (cx + rx * .62, cy - ry * .06)), 1.0),
                 (A((cx - rx * .66, cy - ry * .30), (cx - rx * .20, cy - ry * .34)), .7), (A((cx + rx * .20, cy - ry * .34), (cx + rx * .66, cy - ry * .30)), .7),
                 (A((cx + rx * .04, cy + ry * .08), (cx + rx * .12, cy + ry * .34)), .55), (A((cx - rx * .26, cy + ry * .58), (cx + rx * .26, cy + ry * .56)), .6)])
    F.add(spl(A((cx - rx * 1.04, cy - ry * .05), (cx - rx * 1.02, cy - ry * .72), (cx, cy - ry * 1.14), (cx + rx * 1.02, cy - ry * .72), (cx + rx * 1.04, cy - ry * .05),
                (cx + rx * .70, cy - ry * .52), (cx + rx * .10, cy - ry * .60), (cx - rx * .55, cy - ry * .48)), True, n=4), hair, band=1.)


def faye_front(hand=0., seed=0):
    """Faye facing us in the doorway: tall, green-grey cloak, auburn hair with a long braid over her right shoulder (screen left),
    the left hand (screen right) rising to the door edge as it opens"""
    F = Fig()
    F.add(spl(A((-.62, -5.30), (.62, -5.30), (.98, -3.60), (1.22, -1.20), (1.30, 0.), (-1.30, 0.), (-1.22, -1.20), (-.98, -3.60)), True, corners=(3, 4, 5, 6), n=5), 'f_cloak', band=.8,
          lines=[(A((-.30, -3.6), (-.42, -.2)), .6), (A((.36, -3.4), (.48, -.2)), .6)])
    F.add(spl(A((-.40, -5.30), (.40, -5.30), (.58, -3.40), (.70, -.05), (-.70, -.05), (-.58, -3.40)), True, corners=(3, 4), n=4), 'f_dress', band=.6,
          lines=[(A((0., -3.3), (.04, -.1)), .5)])
    F.add(A((-.56, -3.66), (.56, -3.66), (.58, -3.46), (-.58, -3.46)), 'f_belt', band=.4)
    F.add(limb(A((-.72, -5.18), (-1.05, -4.20), (-1.30, -3.40)), A(.36, .30, .26)), 'f_cloak', band=.8)
    F.add(ell(-1.34, -3.30, .16, .14, 10), 'f_skin', band=.6, ink=.7)
    hy = -4.4 - .7 * hand
    F.add(limb(A((.72, -5.18), (1.10, -4.55 + .2 * hand), (1.30, hy)), A(.36, .30, .26)), 'f_cloak', band=.8)
    F.add(ell(1.33, hy - .10, .15, .17, 10), 'f_skin', band=.6, ink=.7)
    F.add(A((-.15, -5.62), (.15, -5.62), (.17, -5.24), (-.17, -5.24)), 'f_skin', band=.6, ink=.6)
    F.add(spl(A((0., -6.64), (.44, -6.46), (.54, -6.04), (.56, -5.50), (.48, -5.12), (.30, -5.30), (-.30, -5.40), (-.46, -5.62), (-.52, -6.04), (-.44, -6.46)), True, n=4), 'f_hair', band=1.)
    _face(F, 0., -6.0, .29, .37, 'f_skin', 'f_hair', seed)
    br = [(-.38, -5.62), (-.52, -5.20), (-.58, -4.70), (-.54, -4.20), (-.50, -3.70), (-.48, -3.40)]
    F.add(limb(A(*br), A(.30, .28, .26, .22, .17, .10)), 'f_hair', band=1., lines=[(A((p[0] - .11, p[1] - .07), (p[0] + .11, p[1] + .07)), .6) for p in br[1:-1]])
    return F


def atreus_front(lean=0., seed=0):
    """the boy facing us in the doorway: brown hair swept back, green tunic, fur collar, the bow stave over his shoulder"""
    F = Fig()
    F.add(limb(A((.78, -4.78), (.30, -3.20), (-.30, -2.00), (-.86, -1.22)), A(.10, .11, .11, .09)), 'bow', band=.6, ink=.8)      # stave behind him
    for sg in (-1, 1):
        F.add(limb(A((sg * .26, -1.75), (sg * .28, -.85), (sg * .28, -.22)), A(.42, .34, .30)), 'a_trous', band=.6)
        F.add(spl(A((sg * .04, -.55), (sg * .50, -.55), (sg * .56, 0.), (sg * .02, 0.)), True, corners=(2, 3), n=3), 'a_boot', band=.6)
    F.add(spl(A((-.62, -3.30), (.62, -3.30), (.74, -2.30), (.80, -1.62), (-.80, -1.62), (-.74, -2.30)), True, corners=(3, 4), n=4), 'a_tunic', band=.8,
          lines=[(A((0., -3.0), (0., -2.42)), .5)])
    F.add(A((-.70, -2.42), (.70, -2.42), (.72, -2.22), (-.72, -2.22)), 'a_belt', band=.4)
    for sg in (-1, 1):
        F.add(limb(A((sg * .66, -3.16), (sg * .80, -2.42), (sg * .84, -1.80)), A(.34, .30, .28)), 'a_tunic', band=.8)
        F.add(ell(sg * .86, -1.70, .14, .14, 10), 'a_skin', band=.6, ink=.7)
    F.add(fringe(spl(A((-.74, -3.18), (-.50, -3.42), (0., -3.50), (.50, -3.42), (.74, -3.18), (.40, -3.06), (0., -3.02), (-.40, -3.06), (-.74, -3.18)), n=4), 14, .10, (0, -1), seed + 7), 'a_fur', band=1.)
    F.add(limb(A((.50, -3.40), (-.60, -1.62)), A(.05, .05)), 'string', band=0., ink=.5)                                          # the bowstring across his chest
    F.add(spl(A((0., -4.42), (.38, -4.28), (.45, -3.96), (.38, -3.70), (-.38, -3.70), (-.45, -3.96), (-.38, -4.28)), True, n=4), 'a_hair', band=1.)
    _face(F, 0., -3.88, .27, .32, 'a_skin', 'a_hair', seed, fem=False)
    for p in F.parts:
        if lean: p['P'] = _rot(p['P'], lean); p['deep'] = [_rot(q, lean) for q in p['deep']]; p['lines'] = [(_rot(q, lean), w) for q, w in p['lines']]
    return F


def backlit(L, k, col_hot='#ffe2a8', col_glow='#ff9a3a', amt=1.):
    """a figure lit from straight behind: warm rims on both sides and the top"""
    if amt <= .01: return L
    for dx, dy in ((7, 2), (-7, 2), (0, 7)):
        L = krim(L, dx * k, dy * k, col_glow, .45 * amt, 2.5 * k)
    for dx, dy in ((2.2, .6), (-2.2, .6), (0, 2.2)):
        L = krim(L, dx * k, dy * k, col_hot, .9 * amt, .5)
    return L
