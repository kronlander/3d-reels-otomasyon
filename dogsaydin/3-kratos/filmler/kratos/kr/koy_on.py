"""koy_on: what stands before and behind the burning village of k3: the painted night sky with the far mountains, and the broken terrace wall at the
bottom corners (blocks with chipped edges, a gap, weeds, a fallen jar, a basket), backlit by the fires: near-black faces, hot broken edges."""
import math
from motor import hizli
import numpy as np, cv2
from motor.paint import rgb, f32, smooth, fbm, ramp, repaint, grid
from motor.ink import Cel, spl
from .set_kit import M, PW, PH
from .koy_ev import ragged, blob


def sky(glows=None):
    """night sky: near-black plum above, dull red low down, warm only over the fires left and right, quiet in the middle -> RGB (PH, PW, 3)"""
    x, y = grid(PH, PW); n = fbm(PH, PW, (380, 150, 60, 24), (1, .6, .4, .22), 6, aspect=2.6); v = y / PH
    g = ramp(np.clip(v * 1.9 + .06 * n, 0, 1.2), [(0, '#0c0911'), (.30, '#170b16'), (.60, '#2b0f1c'), (.85, '#40131c'), (1.1, '#561a1a')])
    for cx, cy, rx, ry, c, a in (glows or ((330, 420, 470, 250, '#8e3416', .62), (1370, 190, 300, 170, '#a8431c', .62), (1800, 330, 420, 330, '#a03414', .62), (260, 210, 420, 190, '#7e2a16', .55), (960, 520, 420, 120, '#4a1614', .30))):
        d = np.exp(-(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2) * (1 + .12 * n)); g = g * (1 - (d * a)[..., None]) + rgb(c) * (d * a)[..., None]
    m = fbm(PH, PW, (260, 100, 40), (1, .55, .35), 8, aspect=2.4); band = smooth(-.2, .25, m + .5 * np.sin(y / 62. + x / 330.) - .15) * smooth(560, 120, y)
    g = g * (1 - .42 * band[..., None])                                                     # torn smoke veils: darker shapes, hard-ish edges
    C = Cel(PW, PH); xs = np.linspace(-60, PW + 60, 90)                                     # mountains far behind
    for b, (yb, amp, col) in enumerate(((452, 74, '#1c0d15'), (486, 48, '#230f15'))):
        top = yb - amp * (.55 * np.sin(xs / 210. + 1.3 * b) + .3 * np.sin(xs / 87. + 2 + b) + .15 * np.sin(xs / 33.)) - 40 * np.exp(-((xs - 1000 - 300 * b) / 420) ** 2); C.fill(np.vstack([np.c_[xs, top], [[PW + 60, PH], [-60, PH]]]), col)
    L = C.layer(PH, PW); g = hizli.ustune(g, L)
    return repaint(np.clip(g, 0, 1.2), (30, 14, 7), seed=4, density=.95, jit=(.004, .02, .03))


# ------------------------------------------------------------------------------------------------------------------ the wall
FACE = ['#1d1117', '#23141a', '#1a0f15', '#281719']
HOT, WARM, DIM = '#ffc27a', '#e87a34', '#8a3f22'


def _block(C, r, P, sg, k=1., top=None, seed=0):
    """one ashlar block (screen polygon tl, tr, br, bl): chipped outline, worn face, lit top plane, hot broken edge"""
    P = np.asarray(P, float); B = ragged(r, P, 3.2 * k, 26 * k); c = rgb(str(r.choice(FACE))); C.fill(B, c); C.clip(B); x0, y0 = P.min(0); x1, y1 = P.max(0); w, h = x1 - x0, y1 - y0
    for _ in range(5): C.fill(blob(r, r.uniform(x0, x1), r.uniform(y0, y1), w * r.uniform(.08, .28), h * r.uniform(.08, .3)), c * r.choice([.72, 1.28, 1.5]), .55)
    sd = P[1] if sg > 0 else P[0]; q = -sg * w * .10                                       # the side plane turned to the nearer fire, warm
    C.fill(np.array([sd, [sd[0] + q * r.uniform(.5, 1.2), sd[1] + h * .12], [sd[0] + q * r.uniform(.5, 1.1), sd[1] + h * .8], [sd[0], sd[1] + h]]), '#4a2019', .75)
    for _ in range(3): x, y = r.uniform(x0, x1), r.uniform(y0, y1); C.line(np.cumsum(np.vstack([[x, y], np.c_[r.uniform(-16, 16, 4), r.uniform(4, 20, 4)] * k]), 0), 1.8 * k, '#0a0508', taper=(.1, .6), seed=seed + int(x), alpha=.9)
    for _ in range(int(14 * k)): x, y = r.uniform(x0, x1), r.uniform(y0, y1); C.fill(blob(r, x, y, r.uniform(1, 3.4), r.uniform(1, 2.6), 6), '#0c070a' if r.random() < .6 else '#4a2a26', .7)
    C.unclip(); C.line(np.vstack([B, B[:1]]), 3.0 * k, '#0a0508', taper=(.03, .03), seed=seed, tremor=.6)
    if top is not None:                                                                     # upper plane seen from above, washed by the fire
        T = np.vstack([P[0], P[0] + top[0], P[1] + top[1], P[1]]); T = ragged(r, T, 2.6 * k, 30 * k); C.fill(T, '#6b3122'); C.clip(T)
        for _ in range(4): C.fill(blob(r, r.uniform(x0, x1), P[0, 1] + top[0][1] * r.uniform(.1, .9), w * r.uniform(.1, .3), 5 * k), '#b4582c' if r.random() < .6 else '#3a1a18', .75)
        C.unclip(); C.line(np.vstack([T, T[:1]]), 2.6 * k, '#0a0508', taper=(.03, .03), seed=seed + 1, tremor=.5)
        far = np.array([P[0] + top[0], P[1] + top[1]]); m = max(4, int(w / 16)); t = np.linspace(.02, .98, m)[:, None]; e = far[0] * (1 - t) + far[1] * t + np.c_[np.zeros(m), r.uniform(-2.2, 1.6, m) * k]; C.line(e, 5.2 * k, HOT, taper=(.08, .08), seed=seed + 2, alpha=.95, tremor=.7)
        t = np.linspace(.05, .95, m)[:, None]; e = P[0] * (1 - t) + P[1] * t + np.c_[np.zeros(m), r.uniform(-1, 3, m)]; C.line(e, 2.2 * k, WARM, taper=(.2, .3), seed=seed + 3, alpha=.65, tremor=.8)


def weeds(C, r, x, y, n, hgt, sg):
    """dry grass and thistles in the joints: black blades, one glowing edge"""
    for j in range(n):
        a = r.normal(-.12, .34); h = hgt * r.uniform(.45, 1.1); x0 = x + r.uniform(-1, 1) * n * 1.9; t = np.linspace(0, 1, 7); bx = x0 + h * np.sin(a) * t + h * .22 * np.sign(a) * t ** 2.4; by = y - h * np.cos(a) * t; w = r.uniform(1.6, 3.4) * (1 - t) + .4
        C.fill(np.vstack([np.c_[bx - w, by], np.c_[bx + w, by][::-1]]), '#0d0709'); C.line(np.c_[bx + sg * w * .7, by][1:], 1.5, HOT if r.random() < .4 else WARM, taper=(.3, .3), seed=int(x0), alpha=.85)
        if r.random() < .28:
            for i in range(5): q = np.array([bx[-1] + r.uniform(-4, 4), by[-1] - i * 3.4]); C.fill(blob(r, q[0], q[1], 3.2, 4.6, 7), '#120a0b'); C.line([q + [sg * 2.4, -3], q + [sg * 3.2, 0], q + [sg * 2.4, 3]], 1.4, WARM, seed=i, alpha=.8)


def jar(C, r, cx, cy, s, ang):
    """a big amphora lying on the wall, belly stove in: pointed foot, shoulders, neck, lip, two handles; shards beside it"""
    ca, sa = math.cos(ang), math.sin(ang); R = lambda P: np.array([cx, cy]) + np.c_[np.asarray(P, float)[:, 0] * ca - np.asarray(P, float)[:, 1] * sa, np.asarray(P, float)[:, 0] * sa + np.asarray(P, float)[:, 1] * ca] * s
    pr = np.array([(-1.24, .06), (-1.08, .15), (-.74, .36), (-.28, .50), (.12, .50), (.44, .38), (.64, .17), (.90, .13), (1.02, .21), (1.12, .21)]); up = spl(np.c_[pr[:, 0], -pr[:, 1]], n=7); lo = spl(pr, n=7)
    for sg in (1, -1): H = R(spl(np.array([(.94, .13 * sg), (1.00, .36 * sg), (.78, .52 * sg), (.42, .38 * sg)]), n=9)); C.line(H, .125 * s, '#0b0609', taper=(0, 0)); C.line(H, .075 * s, '#8a4326' if sg < 0 else '#2c1416', taper=(0, 0))
    B = R(np.vstack([up, lo[::-1]])); C.fill(B, '#74351f'); C.clip(B)
    C.fill(R(spl(np.array([(-1.3, .0), (-.7, .07), (-.1, .12), (.45, .08), (.9, .03), (1.2, .04), (1.2, .8), (-1.3, .8)]), True, corners=(5, 6, 7, 0), n=5)), '#2a1215')                          # hard shadow under the belly
    C.fill(R(np.vstack([up, (up * [1, .66])[::-1]])), '#df7e40')                                              # lit back
    for x, w in ((.34, .05), (.24, .025), (-.62, .05)): C.fill(R([(x, -.7), (x + .05, 0), (x, .7), (x + w, .7), (x + w + .05, 0), (x + w, -.7)]), '#1a0b0d', .85)
    C.unclip(); hole = R([(-.58, -.02), (-.50, -.20), (-.33, -.26), (-.24, -.36), (-.05, -.33), (.10, -.20), (.17, -.21), (.21, -.02), (.12, .07), (.14, .17), (-.08, .22), (-.20, .16), (-.36, .21), (-.44, .08)]); C.fill(hole, '#0c0609'); C.line(np.vstack([hole[7:], hole[:1]]), 3.0, WARM, taper=(.1, .1), seed=4, tremor=.5)
    for a, b, c in (((-.50, -.20), (-.64, -.24), (-.70, -.34)), ((.21, -.02), (.34, .02), (.42, -.10)), ((-.08, .22), (-.02, .32), (-.08, .44))): C.line(R([a, b, c]), 2.2, '#0c0609', taper=(0, .6), seed=3)
    C.line(np.vstack([B, B[:1]]), 3.2, '#0a0508', taper=(.02, .02), seed=5); C.line(R(up)[3:-2], 3.6, HOT, taper=(.15, .15), seed=6)
    for x, y, z in ((-.25, .60, .17), (.10, .66, .12), (-.62, .58, .10), (.34, .60, .08)):
        T = R([(x, y)])[0] + np.array([(-1, .3), (-.5, -.6), (.6, -.8), (1, .2), (.1, .5)]) * z * s * r.uniform(.8, 1.2, (5, 1)); C.fill(T, '#5a2a1c'); C.fill(T[[0, 1, 2, 3]], '#b45f32'); C.line(np.vstack([T, T[:1]]), 2, '#0a0508', seed=1); C.line(T[[0, 1, 2]], 2.2, HOT, seed=2, alpha=.9)


def wheel(C, r, cx, cy, R, sg):
    """a broken cart wheel leaning on the wall: solid felloes, spokes (two snapped), hub; black with hot edges against the fire"""
    q = lambda rr, a: np.c_[cx + rr * .90 * np.cos(a), cy + rr * np.sin(a) + .06 * rr * np.cos(a)]
    a0, a1 = -.35, 2 * math.pi - 1.05                                                         # part of the rim is gone, upper right
    for i, a in enumerate(np.linspace(0, 2 * math.pi, 9)[:-1] + .12):
        gone = i in (7,); ln = .52 if i in (6, 0) and gone else (.50 if i == 7 else .86); p0, p1 = q(.14 * R, np.array([a]))[0], q(ln * R, np.array([a]))[0]; d = (p1 - p0) / np.hypot(*(p1 - p0)); n = np.array([-d[1], d[0]]); w0, w1 = .060 * R, .040 * R
        T = [p0 + n * w0, p1 + n * w1] + ([p1 + d * R * .10 + n * w1 * .2, p1 + d * R * .02, p1 + d * R * .07 - n * w1 * .6] if i == 7 else []) + [p1 - n * w1, p0 - n * w0]; C.fill(T, '#24110f'); C.line(np.array(T), 2.0, '#0a0508', taper=(.02, .02), seed=i)
        e = n if n[1] < 0 else -n; C.line(np.array([p0 + e * w0, p1 + e * w1]), 2.8, HOT if i in (3, 4, 0) else WARM, taper=(.1, .2), seed=i + 20, alpha=.9)
    a = np.linspace(a0, a1, 70); O, I = q(R, a), q(.79 * R, a); jag = np.array([(.0, .0), (.05, .03), (-.02, .06), (.04, .10)]); end = O[-1] * (1 - np.linspace(0, 1, 5)[1:-1, None]) + I[-1] * np.linspace(0, 1, 5)[1:-1, None] + r.uniform(-7, 7, (3, 2)); st = I[0] * (1 - np.linspace(0, 1, 5)[1:-1, None]) + O[0] * np.linspace(0, 1, 5)[1:-1, None] + r.uniform(-7, 7, (3, 2))
    F = np.vstack([O, end, I[::-1], st]); C.fill(F, '#2c1512'); C.clip(F)
    C.fill(np.vstack([q(R, a), q(.93 * R, a)[::-1]]), '#150b0d')                              # iron tyre
    for b in np.linspace(a0, a1, 9)[1:-1]: C.line(np.vstack([q(.80 * R, np.array([b])), q(.93 * R, np.array([b + .03]))]), 2.6, '#0a0508', seed=int(b * 10))
    C.unclip(); C.line(np.vstack([F, F[:1]]), 2.6, '#0a0508', taper=(.02, .02), seed=2)
    for src, sel, w_, c_ in ((O, np.sin(a) < .25, 3.8, HOT), (I, np.sin(a) > .15, 3.0, WARM)):      # hot edges, run by run
        ix = np.flatnonzero(sel)
        for run in np.split(ix, np.flatnonzero(np.diff(ix) > 1) + 1):
            if len(run) > 3: C.line(src[run], w_, c_, taper=(.15, .15), seed=5, alpha=.95)
    H = q(.17 * R, np.linspace(0, 2 * math.pi, 22, endpoint=False)); C.fill(H, '#3a1a14'); C.fill(q(.08 * R, np.linspace(0, 2 * math.pi, 14, endpoint=False)), '#0a0508'); C.line(np.vstack([H, H[:1]]), 2.6, '#0a0508', seed=7); C.line(H[11:22], 2.6, HOT, taper=(.2, .2), seed=8)


def wall():
    """-> premult RGBA (PH, PW, 4)"""
    C = Cel(PW, PH); r = np.random.default_rng(5); o = np.array([M, M])
    R3, R2 = 992, 884                                                                      # row lines
    def row(x0, x1, y0, y1, sg, wmin, wmax, seed, holes=(), tops=None):
        x = x0; i = 0
        while x < x1:
            w = r.uniform(wmin, wmax)
            if not any(a < x + w / 2 < b for a, b in holes): yy = y0 + r.uniform(-3, 4); _block(C, r, np.array([(x, yy), (x + w - 4, yy + r.uniform(-3, 3)), (x + w - 5, y1 - 3), (x + 2, y1 - 3)]) + o, sg, 1., tops(x + w / 2) if tops else None, seed + i * 7)
            x += w; i += 1
    C.fill(np.array([(-60, R2 + 14), (520, R2 + 14), (520, 1200), (-60, 1200)]) + o, '#0c0709'); C.fill(np.array([(1290, R2 + 14), (2000, R2 + 14), (2000, 1200), (1290, 1200)]) + o, '#0c0709')
    dp = lambda x: ((26 - .012 * (x - 900) * 1., -30.), (26 - .012 * (x - 900) - 0, -30.))
    tp = lambda x: ((np.array([(960 - x) * .035, -30.])), (np.array([(960 - x) * .035, -30.])))
    L_h, R_h = ((196, 432),), ((1452, 1610),)                                               # gaps where the coping is gone
    row(-40, 520, R3, 1140, 1, 120, 190, 100); row(1300, 1980, R3, 1140, -1, 120, 190, 200)
    row(-80, 520, R2, R3, 1, 110, 170, 300, tops=lambda x: tp(x) if L_h[0][0] - 40 < x < L_h[0][1] + 30 else None); row(1310, 1980, R2, R3, -1, 110, 170, 400, tops=lambda x: tp(x) if R_h[0][0] - 40 < x < R_h[0][1] + 40 else None)
    row(-70, 470, 806, R2, 1, 130, 210, 500, L_h, tp); row(1330, 1990, 806, R2, -1, 130, 210, 600, R_h, tp)
    for x, y, s, a in ((246, 862, 58, .25), (330, 872, 40, -.4), (1500, 866, 50, -.2), (1572, 874, 34, .5)):                # fallen pieces lying in the gaps
        Pq = np.array([(-1, -.55), (.7, -.7), (1, .5), (-.8, .6)]) * s; c, q = math.cos(a), math.sin(a); Pq = np.c_[Pq[:, 0] * c - Pq[:, 1] * q, Pq[:, 0] * q + Pq[:, 1] * c] + [x, y] + o; _block(C, r, Pq, 1 if x < 900 else -1, .8, (np.array([6, -14.]), np.array([4, -14.])), int(x))
    weeds(C, r, 214 + M, 884 + M, 9, 74, 1); weeds(C, r, 396 + M, 868 + M, 11, 66, 1); weeds(C, r, 1448 + M, 872 + M, 10, 62, -1); weeds(C, r, 1880 + M, 790 + M, 12, 84, -1); weeds(C, r, 30 + M, 992 + M, 7, 46, 1); weeds(C, r, 1700 + M, 992 + M, 7, 40, -1)
    jar(C, r, 118 + M, 746 + M, 82, .10); wheel(C, r, 1772 + M, 712 + M, 92, -1)
    return C.layer(PH, PW)
