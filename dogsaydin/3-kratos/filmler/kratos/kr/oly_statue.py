"""k4 colossal marble gods: drawn cels (flat marble + lit plane from the storm key + deep shadows + tapered ink), split along jagged
fracture lines into big chunks that topple / burst as rigid pieces, with a dark broken face under each moving chunk.

    st = Statue('trident', x, y, S, seed)        # (x, y) = plinth bottom centre (world px), S = px per unit (figure = 8 units)
    st.setup()                                    # ROI renders (storm / flash light), chunk masks, crack paths
    st.draw(img, f, T, flash)                     # composite into img; T = camera (world -> screen) as 2x3 matrix
Local units: x right, y down, origin = feet on top of the plinth (figure stands up to y ~ -8.2)."""
import math
import numpy as np, cv2
from motor import W, H, hizli
from motor.paint import rgb, f32, smooth
from motor.ink import Cel, spl, resample
from motor.kit import outline
from motor.fx_core import h1, R

LKEY = np.array([.72, -.56]); LKEY = LKEY / np.hypot(*LKEY)          # toward the light (upper right)
PAL = dict(base='#6a6383', lit='#d5cfda', hi='#f2f4fc', deep='#433d5a', ink='#1a1626', crack='#140f1c', lip='#e8e4f0', inner='#5c5578', metal='#57506f', metal_lit='#bdb5cc', vein='#8f88a6')
FLASH = dict(base='#4a4468', lit='#fbfbff', hi='#ffffff', deep='#2a2542', ink='#0f0d1a', crack='#0e0b16', lip='#ffffff', inner='#3a3458', metal='#433d60', metal_lit='#ffffff', vein='#9a94b8')


def A(*p): return np.array(p, float)


def limb(P, Wd, n=8):
    C = spl(np.array(P, float), n=n); d = np.r_[0, np.cumsum(np.hypot(*np.diff(C, axis=0).T))]; t = d / d[-1]
    hw = np.interp(t, np.linspace(0, 1, len(Wd)), Wd); T = np.gradient(C, axis=0); T /= np.hypot(*T.T)[:, None] + 1e-9; N = np.c_[-T[:, 1], T[:, 0]]
    return np.vstack([C + N * hw[:, None], (C - N * hw[:, None])[::-1]])


def ell(cx, cy, rx, ry, n=28, rot=0.):
    a = np.linspace(0, 2 * math.pi, n, endpoint=False); c, s = math.cos(rot), math.sin(rot); x, y = np.cos(a) * rx, np.sin(a) * ry
    return np.c_[cx + x * c - y * s, cy + x * s + y * c]


# ------------------------------------------------------------------ designs (local units)
def design(kind):
    """-> list of parts back to front: dict(P=poly, w=lit band width (units), deep=[polys], lines=[(polyline, weight)], col=key)"""
    parts = []
    def add(P, w=.22, deep=(), lines=(), col='base', ink=1.0, closed=True):
        parts.append(dict(P=np.asarray(P, float), w=w, deep=[np.asarray(q, float) for q in deep], lines=list(lines), col=col, ink=ink, closed=closed))
    def arm(P, Wd, w=.15, lines=(), closed=False): add(limb(P, Wd), w, lines=lines, closed=closed)
    mir = lambda P: [(-x, y) for x, y in P]
    # plinth: moulded block
    add([(-1.75, 0.0), (1.75, 0.0), (1.75, 1.32), (-1.75, 1.32)], .38, deep=[[(-1.75, .24), (1.75, .24), (1.75, .36), (-1.75, .36)], [(-1.75, .3), (-1.3, .3), (-1.3, 1.32), (-1.75, 1.32)]], lines=[([(-1.55, .86), (1.5, .86)], .45)])
    add([(-1.92, -.08), (1.92, -.08), (1.86, .24), (-1.86, .24)], .3)
    add([(-1.9, 1.16), (1.9, 1.16), (1.98, 1.36), (-1.98, 1.36)], .25)
    robe = spl(A((-.96, -4.45), (-1.06, -3.4), (-1.16, -2.2), (-1.28, -1.0), (-1.36, -.08), (-1.02, .03), (-.7, -.08), (-.38, .03), (-.04, -.07), (.3, .03), (.64, -.08), (.98, .03),
                 (1.34, -.08), (1.22, -1.2), (1.12, -2.5), (1.03, -3.6), (.96, -4.45)), n=5)
    folds = [([(-.62, -4.3), (-.68, -2.5), (-.7, -.12)], .8), ([(-.3, -4.1), (-.2, -2.0), (-.04, -.12)], .7), ([(.25, -4.2), (.4, -2.2), (.64, -.12)], .8),
             ([(-1.0, -2.7), (-1.0, -1.2), (-1.02, -.02)], .5), ([(.78, -3.0), (.92, -1.5), (.98, -.02)], .5), ([(-.48, -1.6), (-.4, -.5), (-.38, -.02)], .45), ([(.16, -1.5), (.26, -.6), (.3, -.02)], .45)]
    rdeep = [[(-1.45, -4.5), (-.9, -4.5), (-1.0, .1), (-1.45, .1)], [(-.66, -3.4), (-.6, -3.4), (-.66, -.1), (-.8, -.1)], [(-.2, -2.8), (-.14, -2.8), (-.02, -.1), (-.16, -.1)], [(.42, -2.8), (.48, -2.8), (.66, -.1), (.52, -.1)]]
    torso = spl(A((-.94, -4.3), (-1.02, -5.0), (-1.18, -5.7), (-1.3, -6.15), (-1.28, -6.5), (-1.05, -6.74), (-.62, -6.88), (-.32, -7.0), (.32, -7.0), (.62, -6.88), (1.05, -6.74),
                  (1.28, -6.5), (1.3, -6.15), (1.18, -5.7), (1.02, -5.0), (.94, -4.3)), n=5)
    tl = [([(-.98, -5.86), (-.52, -5.62), (-.08, -5.7)], .8), ([(.08, -5.7), (.52, -5.62), (.98, -5.86)], .8), ([(0, -6.5), (.02, -5.3), (0, -4.62)], .5),
          ([(-.42, -5.24), (-.1, -5.18)], .45), ([(.1, -5.18), (.42, -5.24)], .45), ([(-.38, -4.86), (-.08, -4.82)], .4), ([(.08, -4.82), (.38, -4.86)], .4),
          ([(-.92, -5.4), (-.82, -5.3)], .4), ([(-.94, -5.15), (-.84, -5.05)], .4), ([(.92, -5.4), (.82, -5.3)], .4), ([(-.55, -6.62), (-.25, -6.5)], .4), ([(.55, -6.62), (.25, -6.5)], .4)]
    tdeep = [[(-1.4, -6.3), (-.78, -6.0), (-.86, -4.3), (-1.4, -4.3)], [(-.96, -5.86), (-.52, -5.62), (-.08, -5.7), (-.08, -5.56), (-.52, -5.48), (-.96, -5.7)],
             [(.08, -5.7), (.52, -5.62), (.7, -5.66), (.52, -5.54), (.08, -5.58)]]
    drape = spl(A((.55, -6.92), (1.15, -6.72), (1.22, -6.25), (.4, -5.45), (-.45, -4.75), (-1.02, -4.45), (-1.02, -4.86), (-.35, -5.16), (.25, -5.75), (.6, -6.35)), True, corners=(0, 2, 5, 6), n=5)
    dfold = [([(1.0, -6.55), (.3, -5.75), (-.6, -4.85)], .65), ([(1.1, -6.3), (.45, -5.6), (-.3, -5.0)], .5), ([(.75, -6.6), (.1, -5.85), (-.75, -4.7)], .45)]
    neck = [(-.34, -6.85), (-.3, -7.22), (.3, -7.22), (.34, -6.85)]
    head = ell(0, -7.6, .40, .50)
    fdeep = [[(-.3, -7.74), (.3, -7.74), (.28, -7.63), (.06, -7.61), (0, -7.55), (-.06, -7.61), (-.28, -7.63)], ell(-.14, -7.6, .09, .05), ell(.14, -7.6, .09, .05),
             [(-.02, -7.6), (-.08, -7.4), (0, -7.35), (-.01, -7.6)], [(-.38, -7.55), (-.2, -7.5), (-.3, -7.28), (-.4, -7.3)]]
    face = [([(.03, -7.6), (.09, -7.4), (.0, -7.35)], .45), ([(-.3, -7.64), (-.16, -7.67), (-.03, -7.63)], .4), ([(.03, -7.63), (.16, -7.67), (.3, -7.64)], .4)]
    stache = spl(A((-.25, -7.25), (-.1, -7.34), (0, -7.31), (.1, -7.34), (.25, -7.25), (.12, -7.27), (0, -7.24), (-.12, -7.27)), True, corners=(0, 4), n=4)
    blen = {'trident': -6.42, 'bolt': -6.52, 'helm': -6.66}[kind]
    beard = spl(A((-.41, -7.5), (-.36, -7.34), (-.22, -7.28), (0, -7.22), (.22, -7.28), (.36, -7.34), (.41, -7.5), (.47, -7.15), (.38, -6.86), (.17, (blen - 6.62) / 2 - .02), (0, blen),
                  (-.17, (blen - 6.62) / 2 - .02), (-.38, -6.86), (-.47, -7.15)), True, corners=(0, 6), n=5)
    bcurl = [([(x - .06, y), (x, y + .07), (x + .06, y)], .45) for y in (-7.12, -6.92, -6.74) for x in (-.24, 0, .24) if y > blen + .08] + [([(-.36, -7.3), (-.4, -7.05), (-.32, -6.86)], .45)]
    bdeep = [[(-.47, -7.15), (-.38, -6.86), (-.17, (blen - 6.62) / 2), (-.1, (blen - 6.62) / 2 + .12), (-.3, -6.95), (-.36, -7.2)]]
    hair = spl(A((-.44, -7.45), (-.48, -7.8), (-.36, -8.06), (-.12, -8.18), (.12, -8.18), (.36, -8.06), (.48, -7.8), (.44, -7.45), (.38, -7.6), (.3, -7.84), (.12, -7.92),
                 (-.12, -7.92), (-.3, -7.84), (-.38, -7.6)), True, corners=(0, 7), n=5)
    hl = [([(x - .07, y), (x, y - .06), (x + .07, y)], .45) for x, y in ((-.3, -7.95), (-.1, -8.04), (.12, -8.04), (.32, -7.95), (-.2, -8.12), (.04, -8.14))] + [([(-.42, -7.8), (-.44, -7.55)], .4)]
    feet = [[(-.74, -.12), (-.26, -.16), (-.2, .0), (-.8, .0)], [(.26, -.16), (.74, -.12), (.8, .0), (.2, .0)]]

    if kind == 'helm':                                                   # cloak behind the whole figure
        add(spl(A((-1.38, -6.62), (-1.74, -4.0), (-1.9, -1.0), (-1.46, -.18), (1.46, -.18), (1.9, -1.0), (1.74, -4.0), (1.38, -6.62)), True, corners=(3, 4), n=6), .32,
            deep=[[(-1.95, -6.6), (-1.32, -6.6), (-1.16, -.2), (-1.95, -.2)]], lines=[([(-1.56, -5.5), (-1.72, -2.5), (-1.64, -.5)], .55), ([(1.58, -5.5), (1.74, -2.5), (1.66, -.5)], .55)])
    if kind == 'trident':
        add([(1.67, .02), (1.79, .02), (1.76, -9.5), (1.68, -9.5)], .05, col='metal')          # shaft
        add(spl(A((1.26, -9.42), (2.18, -9.42), (2.12, -9.66), (1.32, -9.66)), True, corners=(0, 1, 2, 3), n=3), .07, col='metal')
        for x0, x1, tip in ((1.32, 1.27, -10.35), (1.72, 1.72, -10.7), (2.12, 2.16, -10.35)):
            add([(x0 - .06, -9.6), (x0 + .06, -9.6), (x1 + .03, tip + .25), (x1 + .16, tip + .38), (x1, tip), (x1 - .16, tip + .38), (x1 - .03, tip + .25)], .05, col='metal')
    for q in feet: add(q, .1)
    add(robe, .5, deep=rdeep, lines=folds)
    add(torso, .38, deep=tdeep, lines=tl)
    if kind != 'helm': add(drape, .2, lines=dfold, deep=[[(-1.02, -4.86), (-.35, -5.16), (-.3, -5.0), (-1.02, -4.7)]])
    if kind == 'trident':
        arm([(-1.02, -6.7), (-1.34, -6.42), (-1.5, -5.75), (-1.56, -5.05), (-1.56, -4.5), (-1.5, -3.98)], [.26, .36, .31, .24, .27, .19], lines=[([(-1.7, -5.15), (-1.52, -5.0)], .5)])
        add(ell(-1.5, -3.78, .21, .26), .09)
        arm([(1.02, -6.7), (1.34, -6.42), (1.64, -5.88), (1.88, -5.3)], [.26, .36, .32, .26])
    elif kind == 'helm':
        for sg in (-1, 1):
            arm([(1.02 * sg, -6.7), (1.34 * sg, -6.42), (1.5 * sg, -5.8), (1.52 * sg, -5.15)], [.26, .36, .32, .25]); arm([(1.52 * sg, -5.15), (1.05 * sg, -4.85), (.4 * sg, -4.62)], [.25, .27, .2], w=.1)
    else:
        arm([(1.02, -6.7), (1.34, -6.42), (1.5, -5.75), (1.62, -5.1), (1.6, -4.5), (1.55, -4.0)], [.26, .36, .32, .24, .27, .2])
        add(ell(1.55, -3.8, .21, .26), .09)
    add(neck, .1, deep=[[(-.34, -7.22), (.34, -7.22), (.34, -7.08), (-.34, -6.98)]])
    if kind == 'helm':
        add([(-.06, -4.12), (.06, -4.12), (.13, -.35), (0, -.08), (-.13, -.35)], .05, col='metal', lines=[([(0, -4.0), (0, -.5)], .4)])      # sword, point down
        add(spl(A((-.62, -4.1), (.62, -4.1), (.56, -4.24), (-.56, -4.24)), True, corners=(0, 1, 2, 3), n=3), .05, col='metal')
        add(ell(-.16, -4.6, .24, .2), .08); add(ell(.16, -4.62, .24, .2), .1)
        add(beard, .12, lines=bcurl, deep=bdeep)
        helm = spl(A((-.5, -7.0), (-.54, -7.7), (-.44, -8.06), (-.22, -8.26), (0, -8.3), (.22, -8.26), (.44, -8.06), (.54, -7.7), (.5, -7.0), (.3, -7.04), (.18, -7.32), (-.18, -7.32), (-.3, -7.04)), True, corners=(0, 8, 9, 12), n=5)
        add(helm, .16, deep=[[(-.07, -7.62), (.07, -7.62), (.05, -7.34), (-.05, -7.34)], [(-.36, -7.7), (-.07, -7.66), (-.07, -7.56), (-.34, -7.58)], [(.07, -7.66), (.36, -7.7), (.34, -7.58), (.07, -7.56)],
                             [(-.54, -7.7), (-.44, -7.7), (-.4, -7.04), (-.5, -7.0)]], col='metal', lines=[([(-.46, -7.92), (0, -8.02), (.46, -7.92)], .5), ([(-.3, -7.04), (-.36, -7.5), (-.46, -7.8)], .4)])
        for x0, hh in ((-.42, .42), (-.21, .62), (0, .82), (.21, .62), (.42, .42)):
            add([(x0 - .1, -8.06 - .02 * abs(x0)), (x0 + .1, -8.06 - .02 * abs(x0)), (x0, -8.12 - hh)], .05, col='metal')
        add(spl(A((-.52, -8.02), (.52, -8.02), (.5, -8.16), (-.5, -8.16)), True, corners=(0, 1, 2, 3), n=3), .05, col='metal')
    else:
        add(head, .14, deep=fdeep, lines=face)
        add(beard, .12, lines=bcurl, deep=bdeep)
        add(stache, .05)
        add(hair, .12, lines=hl)
    if kind == 'trident':
        arm([(1.88, -5.3), (1.82, -5.75), (1.74, -6.05)], [.26, .27, .2], w=.1)
        add(ell(1.73, -6.2, .21, .25), .09, lines=[([(1.6, -6.28), (1.86, -6.28)], .4)])
    if kind == 'bolt':
        arm([(-1.0, -6.72), (-1.34, -6.5), (-1.7, -7.05), (-1.98, -7.6)], [.26, .36, .33, .25], lines=[([(-2.12, -7.5), (-1.92, -7.28)], .5)])
        arm([(-1.98, -7.6), (-1.9, -8.3), (-1.76, -8.92)], [.25, .27, .2], w=.1, closed=True)
        bolt = A((-1.22, -11.25), (-1.5, -10.25), (-1.3, -10.16), (-1.6, -9.36), (-1.42, -9.28), (-2.0, -7.7), (-2.3, -7.1), (-1.94, -8.36), (-2.14, -8.44), (-1.86, -9.2), (-2.06, -9.3), (-1.6, -10.32), (-1.8, -10.42))
        add(bolt, .09, col='metal', lines=[([(-1.42, -10.8), (-1.64, -9.8), (-1.8, -8.9), (-2.06, -7.8)], .45)])
        add(ell(-1.74, -9.12, .23, .27), .09, lines=[([(-1.92, -9.16), (-1.58, -9.18)], .4)])
        for k in range(7):                                                # laurel wreath on the hairline
            u = (k - 3) / 3.; add(ell(u * .4, -7.88 - .1 * (1 - u * u), .09, .04, rot=u * .9 + .3), .03)
    return parts


def _veins(C, P, S, seed, col, k):
    """a few thin wandering marble veins inside part P (screen px)"""
    r = R(seed, 31); x0, y0 = P.min(0); x1, y1 = P.max(0)
    for j in range(int(r.integers(1, 4))):
        p = np.array([r.uniform(x0, x1), r.uniform(y0, y1)]); a = r.uniform(.6, 2.4); q = [p.copy()]
        for _ in range(9): a += r.normal(0, .45); p = p + np.array([math.cos(a), math.sin(a)]) * S * r.uniform(.12, .28); q.append(p.copy())
        C.line(np.array(q), 1.1 * k, col, taper=(.4, .6), press=.6, seed=seed + j, tremor=.5, alpha=.38)


def render(kind, S, ox, oy, w, h, bx, by, pal, lw=1.0, haze=0., hcol='#8d86ad', litw=2.2):
    """premult RGBA of the intact statue in its ROI: lit plane toward the key, cast shadows of every part on what is behind it,
    marble veins, tapered interior ink, a heavy silhouette ink ring, hot rim on the light side, distance haze"""
    from motor.karakter import rim
    C = Cel(w, h, ox, oy); X = lambda P: np.asarray(P, float) * S + [bx, by]
    k = S / 42.; L = LKEY; cast = -L * .2 * S + np.array([-.02, .05]) * S; drawn = []
    for i, p in enumerate(design(kind)):
        P = X(p['P']); base = pal['metal'] if p['col'] == 'metal' else pal['base']; lit = pal['metal_lit'] if p['col'] == 'metal' else pal['lit']
        if drawn: C.clip(drawn); C.fill(P + cast, pal['deep'], .8); C.unclip()
        C.fill(P, lit); C.clip(P); C.fill(P - L * p['w'] * litw * S, base)
        for q in p['deep']: C.fill(X(q), pal['deep'])
        if p['col'] != 'metal' and len(P) > 30: _veins(C, P, S, i * 13 + 5, pal['vein'], k)
        for ln, wt in p['lines']:
            Q = spl(X(ln), n=8); C.line(Q, 2.4 * k * wt * 1.3, pal['ink'], taper=(.3, .5), press=.4, seed=i * 7 + 3)
        C.unclip()
        outline(C, P, 2.3 * k * lw * p['ink'], pal['ink'], seed=i + 11, press=.35, tremor=.15, closed=p.get('closed', True))
        drawn.append(P)
    o = C.rgba(); o = rim(o, -L[0] * 3.2 * k, -L[1] * 3.2 * k, pal['hi'], .9, .7)
    a = o[..., 3]; r_ = max(1, int(round(2.4 * k))); ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r_ + 1, 2 * r_ + 1))
    ring = np.clip(cv2.GaussianBlur(cv2.dilate(a, ker), (0, 0), .6) - a, 0, 1)[..., None]
    o = o + np.concatenate([rgb(pal['ink']) * ring, ring], -1) * (1 - a[..., None])
    if haze > 0: o[..., :3] = o[..., :3] * (1 - haze) + rgb(hcol) * o[..., 3:4] * haze
    return o


# ------------------------------------------------------------------ fracture
def hcut(y0, slope, seed, x0=-2.6, x1=2.6, step=.32, jag=.16):
    r = R(seed, 5); xs = np.arange(x0, x1 + step, step); xs = xs + np.r_[0, r.uniform(-.1, .1, len(xs) - 2), 0]
    ys = y0 + slope * xs + r.uniform(-jag, jag, len(xs)) + np.where(r.random(len(xs)) < .15, r.choice([-1, 1], len(xs)) * jag * 1.6, 0)
    return np.c_[xs, ys]


def vcut(x0, ya, yb, seed, step=.3, jag=.14, lean=0.):
    r = R(seed, 6); ys = np.arange(ya, yb + step, step); xs = x0 + lean * (ys - ya) + r.uniform(-jag, jag, len(ys))
    return np.c_[xs, ys]


PLAN = {     # horizontal cuts (y0, slope) bottom->top, vertical splits per band (x0, lean) or None, which bands move
    'trident': dict(h=[(-1.9, .10), (-4.25, -.08), (-6.7, .07), (-9.0, .0)], v=[None, (.15, .05), (-.1, -.04), (1.0, .0), None]),
    'helm': dict(h=[(-1.75, -.08), (-4.4, .07), (-6.75, -.06)], v=[None, (-.12, .04), (.1, .05), (.02, 0.)]),
    'bolt': dict(h=[(-1.7, .06), (-3.9, -.07), (-5.7, .08), (-7.25, -.06), (-8.6, .05)], v=[None, (-.2, .03), (.12, -.04), (-.05, .05), (-.9, 0.), (-1.0, .0)]),
}


class Statue:
    def __init__(self, kind, x, y, S, seed=0, haze=0.):
        self.kind, self.x, self.y, self.S, self.seed, self.haze = kind, float(x), float(y), float(S), seed, haze
        self.bx, self.by = self.x, self.y - 1.32 * S                     # feet (local origin) in world px

    def setup(self):
        S = self.S; top = {'trident': -10.9, 'helm': -9.15, 'bolt': -11.4}[self.kind]
        self.ox = int(self.bx - 2.6 * S) - 6; self.oy = int(self.by + top * S) - 6; self.w = int(5.2 * S) + 12; self.h = int(self.y + 10 - self.oy)
        args = (self.kind, S, self.ox, self.oy, self.w, self.h, self.bx, self.by)
        self.base = render(*args, PAL, haze=self.haze + .14).astype(f32); self.flash = render(*args, FLASH, haze=0., litw=2.8).astype(f32)    # haze between flashes, hard pop on them
        # fracture paths (ROI px)
        pl = PLAN[self.kind]; X = lambda P: np.asarray(P, float) * S + [self.bx - self.ox, self.by - self.oy]
        self.hc = [X(hcut(y0, sl, self.seed * 10 + i)) for i, (y0, sl) in enumerate(pl['h'])]
        yy, xx = np.mgrid[0:self.h, 0:self.w].astype(f32)
        steps = [np.clip(yy - np.interp(xx, c[:, 0], c[:, 1]) + .5, 0, 1) for c in self.hc]      # 1 below cut i
        bands = [steps[0]] + [(1 - steps[i - 1]) * steps[i] for i in range(1, len(steps))] + [1 - steps[-1]]
        self.vc = []; self.masks = []; self.ids = []
        for b, m in enumerate(bands):
            v = pl['v'][b] if b < len(pl['v']) else None
            if v is None: self.masks.append(m); self.ids.append((b, 0)); self.vc.append(None); continue
            lo = self.hc[b - 1] if b > 0 else None; hi = self.hc[b] if b < len(self.hc) else None
            xpx = v[0] * S + self.bx - self.ox
            ya = (np.interp(xpx, hi[:, 0], hi[:, 1]) - 3) if hi is not None else 0.; yb = (np.interp(xpx, lo[:, 0], lo[:, 1]) + 3) if lo is not None else self.h
            c = vcut(0, 0, 1, self.seed * 10 + 50 + b)                     # unit then mapped
            ys = np.linspace(ya, yb, max(4, int((yb - ya) / (.3 * S)) + 2)); r = R(self.seed, b, 7); xs = xpx + v[1] * (ys - ya) + r.uniform(-.14, .14, len(ys)) * S
            vc = np.c_[xs, ys]; self.vc.append(vc)
            sv = np.clip(np.interp(yy, vc[:, 1], vc[:, 0]) - xx + .5, 0, 1)   # 1 left of split
            self.masks.append(m * sv); self.ids.append((b, -1)); self.masks.append(m * (1 - sv)); self.ids.append((b, 1))
        self.masks = [m.astype(f32) for m in self.masks]
        cent = []
        for m in self.masks:
            a = m * self.base[..., 3]; s = a.sum() + 1e-3; cent.append(((a * xx).sum() / s + self.ox, (a * yy).sum() / s + self.oy, s))
        self.cent = cent
        # crack paths with branches, (polyline ROI px, start delay 0..1, width factor)
        r = R(self.seed, 99); self.cracks = []
        for i, c in enumerate(self.hc): self.cracks.append((c if i % 2 == 0 else c[::-1], .10 * i, 1.0))
        for b, vc in enumerate(self.vc):
            if vc is not None: self.cracks.append((vc, .25 + .08 * b, .9))
        for j in range(16):
            P, d0, _ = self.cracks[int(r.integers(len(self.cracks)))]; k = int(r.integers(1, len(P) - 1)); p0 = P[k]; a = r.uniform(0, 2 * math.pi); L = r.uniform(.4, 1.1) * S
            q = [p0]
            for s_ in range(3): a += r.uniform(-.7, .7); q.append(q[-1] + np.array([math.cos(a), math.sin(a)]) * L / 3)
            self.cracks.append((np.array(q), d0 + .2 + .4 * k / len(P), .55))
        self.cache = {}

    # ---------------------------------------------------------------- per frame
    def crack_layer(self, p, pal):
        """cracks grown to progress p (0..1): ink line with a lit lip on the light side"""
        key = (round(p, 3), pal is FLASH)
        if key in self.cache: return self.cache[key]
        C = Cel(self.w, self.h, 0, 0); k = self.S / 42.
        for i, (P, d0, wf) in enumerate(self.cracks):
            q = np.clip((p - d0) / max(.05, 1 - d0) * 1.0, 0, 1) if d0 < 1 else 0
            if q <= 0: continue
            Q = resample(P, 2.); n = max(2, int(len(Q) * q)); Q = Q[:n]
            if len(Q) < 2: continue
            C.line(Q + LKEY * 1.6 * k, 1.5 * k * wf, pal['lip'], taper=(.1, .3), press=.3, seed=i, alpha=.8)
            C.line(Q, 2.6 * k * wf, pal['crack'], taper=(.08, .35), press=.5, seed=i + 40, tremor=.2)
        L = C.rgba() * (self.base[..., 3:4] > .02)
        if len(self.cache) < 64: self.cache[key] = L
        return L

    def roi(self, p, flash):
        R_ = self.base * (1 - flash) + self.flash * flash if flash > 0 else self.base
        if p > 0:
            L = self.crack_layer(p, PAL if flash < .5 else FLASH); R_ = hizli.kat4(R_, L)
        return R_

    def draw(self, img, T, p, flash, motions=None, shudder=(0., 0.), inner=None):
        """T: 2x3 world->screen.  motions: None (intact) or list of 2x3 world->world per chunk (len = len(masks))"""
        R_ = self.roi(p, flash)
        if motions is None:
            M = _cmp(T, np.float32([[1, 0, self.ox + shudder[0]], [0, 1, self.oy + shudder[1]]])); _warp_over(img, R_, M); return img
        inner_c = rgb((FLASH if flash > .5 else PAL)['inner'])
        order = sorted(range(len(self.masks)), key=lambda i: self.ids[i][0])
        for i in order:
            m = self.masks[i]; Mw = motions[i]
            if Mw is None: Mw = np.float32([[1, 0, 0], [0, 1, 0]])
            M = _cmp(T, _cmp(Mw, np.float32([[1, 0, self.ox], [0, 1, self.oy]])))
            ch = R_ * m[..., None]
            if inner is not None and inner[i] is not None:                # broken face: the chunk's own shape, pushed back, dark
                d = inner[i]; Mi = M.copy(); Mi[:, 2] += d
                a = ch[..., 3:4]; th = np.concatenate([a * inner_c, a], -1); _warp_over(img, th, Mi)
            _warp_over(img, ch, M)
        return img


def _cmp(A_, B_):
    """2x3 affine composition A o B"""
    A3 = np.vstack([A_, [0, 0, 1]]); B3 = np.vstack([B_, [0, 0, 1]]); return (A3 @ B3)[:2].astype(np.float32)


def _warp_over(img, L, M):
    """premult RGBA L (ROI) warped by M (ROI px -> screen) over img, inside the destination bbox only"""
    h, w = L.shape[:2]; c = np.array([[0, 0, 1], [w, 0, 1], [w, h, 1], [0, h, 1]], float) @ np.asarray(M, float).T
    x0, y0 = np.floor(c.min(0)).astype(int) - 2; x1, y1 = np.ceil(c.max(0)).astype(int) + 2
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if x1 - x0 < 2 or y1 - y0 < 2: return img
    Mo = np.asarray(M, np.float32).copy(); Mo[:, 2] -= [x0, y0]
    o = cv2.warpAffine(L, Mo, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    b = img[y0:y1, x0:x1]; img[y0:y1, x0:x1] = hizli.ustune(b, o)
    return img


# ------------------------------------------------------------------ motion
def rot2(a, c):
    """2x3 rotation by a about point c"""
    cs, sn = math.cos(a), math.sin(a); return np.float32([[cs, -sn, c[0] - cs * c[0] + sn * c[1]], [sn, cs, c[1] - sn * c[0] - cs * c[1]]])


def topple(st, tau, side, alpha=2.2, g=760., sep=None, spin=None, seed=0, kick=40.):
    """the upper statue leans as one body about the low corner of the first cut, pieces come loose (sep s) and fly ballistic.
    tau seconds since the break; side -1 falls left, +1 right.  -> (motions, inner offsets)"""
    if tau < 0: return None, None
    c0 = st.hc[0]; pv = (c0[0] if side < 0 else c0[-1]) + [st.ox, st.oy]
    th = lambda t: side * .5 * alpha * t * t; om = lambda t: side * alpha * t
    out, inn = [], []
    for i, (b, s) in enumerate(st.ids):
        if b == 0: out.append(None); inn.append(None); continue
        cx, cy, _ = st.cent[i]; ts = (sep[i] if sep is not None else .18 + .07 * (len(st.hc) - b) + .1 * h1(seed, i)) + .0
        sp = (spin[i] if spin is not None else (h1(seed, i, 2) - .5) * 3.2)
        slip = min(1., tau / .08) * 3.0                                   # the first split: pieces part a few px along the cracks
        sx, sy = (s * slip * 1.5, -slip * (b * .4))
        if tau < ts:
            M = rot2(th(tau), pv); M[:, 2] += [sx, sy]
        else:
            d = tau - ts; a0 = th(ts); w0 = om(ts)
            cxp = np.array([cx, cy]); P = rot2(a0, pv) @ np.r_[cxp, 1.]
            r_ = cxp - pv; ca, sa = math.cos(a0), math.sin(a0); rr = np.array([r_[0] * ca - r_[1] * sa, r_[0] * sa + r_[1] * ca]); v = w0 * np.array([-rr[1], rr[0]])
            v = v + np.array([side * kick * (.5 + h1(seed, i, 3)), -kick * .4 * h1(seed, i, 4)])
            Pn = P + v * d + np.array([0, .5 * g * d * d]); a = a0 + (w0 + sp) * d
            M = rot2(a, cxp); M[:, 2] += Pn - cxp + [sx, sy]
        out.append(M); ang = math.atan2(M[1, 0], M[0, 0])
        k = min(1., tau / .25); inn.append(np.array([-LKEY[0], -LKEY[1]]) * (3 + 7 * k) * (st.S / 42.) + [math.sin(ang) * 6 * k, 0])
    return out, inn


def burst(st, tau, origin, speed=420., g=820., seed=0, up=180., hold=.06):
    """lightning split: every loose piece is thrown out from the strike point, then falls"""
    if tau < 0: return None, None
    out, inn = [], []
    for i, (b, s) in enumerate(st.ids):
        if b == 0: out.append(None); inn.append(None); continue
        cx, cy, _ = st.cent[i]; d = np.array([cx, cy]) - origin; L = np.hypot(*d) + 1e-3; u = d / L
        t = max(0., tau - hold * h1(seed, i, 9)); v = u * speed * (.45 + .7 * h1(seed, i, 1)) * (1.25 - .4 * min(1, L / (6 * st.S))) + np.array([0, -up * h1(seed, i, 2)])
        v[0] += s * speed * .25
        P = np.array([cx, cy]) + v * t + np.array([0, .5 * g * t * t]); a = (h1(seed, i, 3) - .5) * 4.5 * t + s * .6 * t
        M = rot2(a, (cx, cy)); M[:, 2] += P - [cx, cy]; out.append(M)
        k = min(1., tau / .2); inn.append(np.array([-LKEY[0], -LKEY[1]]) * (3 + 8 * k) * (st.S / 42.))
    return out, inn
