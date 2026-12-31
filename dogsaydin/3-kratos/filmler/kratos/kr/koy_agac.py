"""koy_agac: cypresses and olive trees for the burning village: dark leaf masses cut from tufts, a hard lit side towards the nearest fire with a hot
edge, trunks; a burning cypress and a charred, burning olive return the lines their flames stand on."""
import math
import numpy as np
from motor.paint import rgb
from motor.ink import spl
from .koy_kit import INK, proj, kpx, light_at


def _side(sc, p, hgt):
    """(-1 / +1, amount): which side the fires light, and how much"""
    q = np.asarray(p, float) + [0, -.3, hgt * .45]; L, R = (light_at(q + [sg * .8, 0, 0], (sg, -.45, .1), sc.Lt, sc.B) for sg in (-1, 1)); return (1, R, L) if R >= L else (-1, L, R)


LEAF = dict(deep='#0c0a09', mid='#1b1812', lit='#4a2a16', hot='#ab5520', edge='#ffa850')


def _haze(c, y):
    k = min(.55, 1 - math.exp(-max(0., y - 26.) / 95.)); return rgb(c) * (1 - k) + rgb('#4a1a1a') * k


def cypress(sc, p, hgt, wd=None, seed=0, burnt=0.):
    """p = foot (world).  Upward tufts: silhouette, inner tuft strokes, lit side with a ragged terminator, hot tips on the edge"""
    r = np.random.default_rng(seed); y = p[1]; k = kpx(y); o = proj(p); W = (wd or hgt * .115) * k; H = hgt * k; n = max(12, int(H / (8 if k > 24 else 6)))
    prof = lambda v: (np.sin(np.pi * np.clip(v * .90 + .09, 0, 1)) ** .62) * (1 - .52 * v) * 1.16; lean = lambda v: -.035 * H * v ** 2
    sg, L, L2 = _side(sc, p, hgt); C = {q: _haze(c, y) for q, c in LEAF.items()}
    def edge(s):
        P = []
        for i in range(n):                                                                # every tuft: out and up, then a notch back in
            v = i / n; w = W * prof(v); q = r.uniform(.90, 1.10); P += [(s * w * .88, v), (s * w * q, v + .55 / n), (s * w * (q + .03), v + 1.05 / n)]
        return P
    Lf, Rt = edge(-1), edge(1); P = np.array(Lf + [(0, 1.03)] + Rt[::-1]); P = np.c_[o[0] + P[:, 0] + lean(P[:, 1]), o[1] - H * (.03 + .97 * P[:, 1])]
    T = np.array([(-.07, -.1), (-.05, .08), (.05, .08), (.07, -.1)]) * [W, H] * [1.6, -1] + o; sc.card(T, y, C['deep'])
    sc.card(P, y, C['deep']); A = sc.A; A.clip(P)
    def tuft(cx, v, ln, w, col, a=1.):
        x0, y0 = o[0] + cx + lean(v), o[1] - H * v; dx = cx / max(W, 1) * .25 * ln; Q = spl(np.array([(x0 - w, y0 + ln * .25), (x0 - w * .7 + dx, y0 - ln * .35), (x0 + dx * 1.5, y0 - ln), (x0 + w * .8 + dx, y0 - ln * .3), (x0 + w, y0 + ln * .25), (x0, y0 + ln * .42)]), True, corners=(2,), n=4); A.fill(Q, col, a)
    m = int(n * 5)
    for j in range(m): v = r.uniform(.02, .95); tuft(r.uniform(-1, 1) * W * prof(v) * .9, v, H * r.uniform(.05, .10), W * r.uniform(.12, .24), C['mid'], .9)
    for s_, l_ in ((sg, L), (-sg, L2)):                                                    # hard lit side
        if l_ < .07: continue
        a = min(1., l_ * 2.2); vs = np.linspace(.0, 1., n * 3)
        for v in vs:
            w = W * prof(v)
            for j in range(4):
                q = r.uniform(.56 + .24 * (1 - a), 1.02); tuft(s_ * w * q, v + r.uniform(-.02, .02), H * r.uniform(.03, .065), W * r.uniform(.07, .13), C['lit'] if q < .84 or l_ < .22 else C['hot'], .95)
    A.unclip()
    if L > .07:
        E = np.array(Rt if sg > 0 else Lf); E = np.c_[o[0] + E[:, 0] + lean(E[:, 1]), o[1] - H * (.03 + .97 * E[:, 1])]
        for i in range(0, len(E) - 2, 3):
            if r.random() < .85: sc.K.line(E[i:i + 3], max(.9, 2.3 * k / 45), '#ffc070' if L > .35 else '#e07a38', taper=(.3, .3), seed=seed + i, alpha=min(1., .35 + 1.6 * L))
    v = np.linspace(.10, .92, 7); return np.c_[o[0] + lean(v), o[1] - H * v]


def olive(sc, p, s=1., seed=0, charred=False):
    """gnarled trunk, crown of leaf clumps each with its own shade and lit cap; charred = bare black branches -> branch lines (px)"""
    r = np.random.default_rng(seed); y = p[1]; k = kpx(y) * s; o = proj(p); C = {q: _haze(c, y) for q, c in LEAF.items()}; sg, L, L2 = _side(sc, p, 3. * s); br = []
    def limb(a, b, w0, w1, bend):
        t = np.linspace(0, 1, 9)[:, None]; a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; n = np.array([-d[1], d[0]]) / max(1e-6, np.hypot(*d)); c = a + d * t + n * bend * np.sin(np.pi * t) + n * r.normal(0, .035, (9, 1)); w = w0 + (w1 - w0) * t
        P = o + np.vstack([c + n * w, (c - n * w)[::-1]]) * [k, -k]; sc.card(P, y, '#0d0506' if charred else '#1d1210')
        if L > .06: e = o + (c + n * w * .7 * (1 if (n[0] * sg) > 0 else -1)) * [k, -k]; sc.K.line(e, max(1., w0 * k * .38), '#ff9a48' if L > .3 else '#b8562a', taper=(.15, .4), seed=seed + len(br), alpha=min(.95, .3 + 1.4 * L))
        br.append(o + c * [k, -k]); return c[-1]
    j0 = limb((0, -.3), (.12 * sg, 1.05), .24, .17, .10); ends = []
    for a, ln in ((2.35, 1.25), (1.75, 1.45), (1.15, 1.35), (.62, 1.15)):
        q = limb(j0 - [0, .15], j0 + np.array([math.cos(a), math.sin(a)]) * ln, .12, .045, r.uniform(-.16, .16)); ends.append(q)
        for z in (-.45, .5): ends.append(limb(q - np.array([math.cos(a), math.sin(a)]) * ln * .35, q + np.array([math.cos(a + z), math.sin(a + z)]) * ln * .55, .05, .018, r.uniform(-.08, .08)))
    if charred: return br
    cl = [(q[0] + r.normal(0, .16), q[1] + r.uniform(-.1, .28), r.uniform(.40, .62)) for q in ends] + [(r.uniform(-1.2, 1.2), 2.35 + r.uniform(-.3, .5), r.uniform(.45, .7)) for _ in range(6)]; cl.sort(key=lambda q: -q[1])
    for i, (cx, cy, R) in enumerate(cl):
        a = np.linspace(0, 2 * math.pi, 27, endpoint=False); z = 1 + .13 * np.sin(a * 9 + i) + .08 * r.uniform(-1, 1, 27); B = np.c_[cx + R * 1.12 * z * np.cos(a), cy + R * .80 * z * np.sin(a)]; P = o + B * [k, -k]
        sc.card(P, y, C['deep']); sc.A.clip(P); sc.A.fill(P + np.array([sg * .13, -.10]) * R * k, C['mid'])
        if L > .05:
            sc.A.fill(P + np.array([sg * .62, -.34]) * R * k, C['lit'])
            if L > .16: sc.A.fill(P + np.array([sg * 1.10, -.62]) * R * k, C['hot'])
            for q in range(9): t = r.uniform(-1.3, 1.3); d = r.uniform(.55, .95); c = np.array([cx + sg * R * d * math.cos(t), cy + R * .8 * d * math.sin(t)]); Q = np.array([(-.10, 0), (0, .035), (.10, 0), (0, -.035)]) * r.uniform(.8, 1.5); f = r.uniform(-.8, .8); Q = np.c_[Q[:, 0] * math.cos(f) - Q[:, 1] * math.sin(f), Q[:, 0] * math.sin(f) + Q[:, 1] * math.cos(f)]; sc.A.fill(o + (c + Q) * [k, -k], C['edge'] if L > .3 and r.random() < .4 else C['hot'] if r.random() < .6 else C['mid'])
        sc.A.unclip(); sc.K.line(np.vstack([P, P[:1]]), max(.7, 1.2 * k / 45), INK, taper=(.1, .1), seed=seed + i, alpha=.7)
    return br
