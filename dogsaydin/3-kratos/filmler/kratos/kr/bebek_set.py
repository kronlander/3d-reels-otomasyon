"""k8 set pieces drawn per frame through the camera: the aspis cradle (bronze rim, rivets, wool lining, crimson pillow), the swaddle
and the baby's body, the reed mat, the stool and the clay oil lamp, the out-of-focus cloak in the foreground.
Everything is authored in world px (= frame px at camera rest) and drawn with a Pen that maps world -> screen."""
import numpy as np, math
from motor import W, H
from motor.ink import Cel, spl, resample
from motor.kit import outline
from motor.paint import rgb, f32
from motor.fx_core import h1, ink_broken

INK = '#1b0d10'
BRZ = dict(spec='#fff4d6', hi='#ffd590', lit='#d9a24e', base='#b5813a', shade='#7a4f22', deep='#4c2e12', dark='#24140a')
WOOL = dict(lite='#f8e2b6', base='#dcc092', shade='#a08058', deep='#5e4632', fold='#5a4230', stripe='#9a2e1e', stripe_sh='#561812')
CRIM = dict(lite='#c4482e', base='#86221a', shade='#4e100c', deep='#2e0806')
CX, CY, RX, RY = 930., 838., 548., 206.
RI = .87                                                       # inner edge of the rim (fraction of the outer ellipse)


class Pen:
    """a Cel seen through a stand camera: world (c, z) -> screen"""
    def __init__(self, c, z, roi=None):
        self.c = np.asarray(c, float); self.z = z
        if roi is None: self.C = Cel()
        else:
            x0, y0, x1, y1 = [int(v) for v in roi]; x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(W, x1), min(H, y1)
            self.C = Cel(max(8, x1 - x0), max(8, y1 - y0), x0, y0)

    def T(self, P): return (np.asarray(P, float) - self.c) * self.z + [W / 2, H / 2]
    def fill(self, P, col, a=1.): self.C.fill(self.T(P), col, a); return self
    def line(self, P, w, col, **k): self.C.line(self.T(P), w * self.z, col, **k); return self
    def outline(self, P, w, col=INK, seed=0, **k): outline(self.C, self.T(P), w * self.z, col, seed, **k); return self
    def clip(self, P): self.C.clip(self.T(P)); return self
    def unclip(self): self.C.unclip(); return self
    def broken(self, P, w, col, seed=0, cover=.7, piece=(40, 140), alpha=1.):
        ink_broken(self.C, self.T(P), w * self.z, col, seed, cover, (piece[0] * self.z, piece[1] * self.z), alpha=alpha); return self
    def layer(self): return self.C.layer()


def E(t, s=1., dx=0., dy=0., sy=None):
    t = np.asarray(t, float); return np.c_[CX + dx + RX * s * np.cos(t), CY + dy + RY * (s if sy is None else sy) * np.sin(t)]


def lin(a, b, n): return np.linspace(a, b, n)


# ------------------------------------------------------------------------------------------------ floor
def mat(p):
    """woven reed mat under the shield, in perspective"""
    nf, ff, yn, yf = (250, 1630), (420, 1460), 1130., 690.
    Q = np.array([(ff[0], yf), (ff[1], yf), (nf[1], yn), (nf[0], yn)]); p.fill(Q, '#3a2818'); p.clip(Q)
    for i in range(44):
        u = (i + .5) / 44; a = (ff[0] + (ff[1] - ff[0]) * u, yf); b = (nf[0] + (nf[1] - nf[0]) * u, yn)
        p.line(np.array([a, b]), 2.0, '#1e140a', taper=(0, 0), press=.5, seed=i, alpha=.55, tremor=.6)
        if h1(i, 9) < .6: p.line(np.array([a, b]) + [3, 0], 1.4, '#7a5a34', taper=(.2, .3), press=.5, seed=i + 50, alpha=.35, tremor=.6)
    for j in range(6):
        v = ((j + .5) / 6.) ** 1.35; y = yf + (yn - yf) * v; x0 = ff[0] + (nf[0] - ff[0]) * v; x1 = ff[1] + (nf[1] - ff[1]) * v
        p.line(np.array([(x0, y), (x1, y)]), 4 + 4 * v, '#1a100a', taper=(0, 0), press=.5, seed=100 + j, alpha=.45, tremor=.8)
    p.unclip(); p.line(Q[[0, 1]], 3.0, '#1a1008', taper=(0, 0))
    for side in (0, 1):
        a, b = (Q[0], Q[3]) if side == 0 else (Q[1], Q[2])
        for k in range(14):
            q = a + (b - a) * (k + .5) / 14; p.line(np.array([q, q + [(-1 if side == 0 else 1) * 14, 3]]), 2.0, '#6a5030', taper=(.1, .8), seed=200 + k + side * 20, alpha=.7)
    return Q


# ------------------------------------------------------------------------------------------------ the shield
def _tone(t, tl=.12):
    v = math.cos(t - tl)
    return 'lit' if v > .62 else 'base' if v > -.05 else 'shade' if v > -.72 else 'deep'


def _ring(p, s0, s1, dy0=0., dy1=0., n=180, tl=.12, cols=BRZ, ts=(0., 2 * math.pi)):
    t = np.linspace(ts[0], ts[1], n + 1); tn = [_tone(q, tl) for q in t[:-1]]; i = 0
    while i < n:
        j = i
        while j + 1 < n and tn[j + 1] == tn[i]: j += 1
        a = t[max(0, i - 1)] if i > 0 else t[0]; tt = np.linspace(t[i], t[j + 1], max(3, j - i + 2))
        p.fill(np.vstack([E(tt, s1, dy=dy1), E(tt[::-1], s0, dy=dy0)]), cols[tn[i]]); i = j + 1


def cradle_back(p, f=0):
    """bowl, rim and rivets, the wool lining with its rim shadow, folds"""
    # bowl underside visible under the near rim
    t = lin(0, math.pi, 60); bot = np.c_[CX + RX * .985 * np.cos(t), CY + 16 + RY * np.sin(t) + 74 * np.sin(t) ** 1.6]
    B = np.vstack([E(t), bot[::-1]]); p.fill(B, BRZ['deep']); p.clip(B)
    tl = lin(0, .95, 20); p.fill(np.vstack([E(tl, dy=0), np.c_[CX + RX * .985 * np.cos(tl[::-1]), CY + 16 + RY * np.sin(tl[::-1]) + 74 * np.sin(tl[::-1]) ** 1.6]]), BRZ['shade'])
    tl = lin(.05, .62, 16); p.fill(np.vstack([E(tl, 1.0, dy=8), E(tl[::-1], .985, dy=40)]), BRZ['lit'], .9)
    p.line(E(lin(.10, .55, 12), .99, dy=22), 2.6, BRZ['hi'], taper=(.3, .3), alpha=.85)
    p.unclip(); p.outline(B, 3.2, INK, 3)
    # rim edge (thickness) on the near side
    t = lin(-.08, math.pi + .08, 70); Ed = np.vstack([E(t), E(t[::-1], dy=15)])
    p.fill(Ed, BRZ['shade']); p.clip(Ed); _ring(p, 1.0, 1.0, 0, 15, 90, .5, dict(BRZ, lit=BRZ['hi'], base=BRZ['lit'], shade=BRZ['shade'], deep=BRZ['deep']), (0, math.pi)); p.unclip()
    # the rim: tones round the ring, a hard specular streak where it faces the lamp
    _ring(p, RI, 1.0)
    for a0, a1, s, w in ((.12, .92, .935, 1.), (-.58, -.08, .95, .7)):
        tt = lin(a0, a1, 24); hw = .026 * w * np.sin(np.linspace(0, math.pi, 24)) ** .7
        p.fill(np.vstack([E(tt, s + hw), E(tt[::-1], (s - hw)[::-1])]), BRZ['hi'])
        p.fill(np.vstack([E(tt[6:18], s + hw[6:18] * .4), E(tt[6:18][::-1], (s - hw[6:18] * .4)[::-1])]), BRZ['spec'])
    for i in range(48):                                               # rivets on the middle of the rim
        a = i / 48 * 2 * math.pi + .03; q = E([a], .935)[0]; tn = _tone(a)
        tt = np.linspace(0, 2 * math.pi, 12, endpoint=False); rr = 5.0 * (1 + .25 * math.sin(a))
        p.fill(np.c_[q[0] + rr * np.cos(tt), q[1] + rr * .62 * np.sin(tt)], BRZ['dark'] if tn in ('shade', 'deep') else BRZ['shade'])
        if tn in ('lit', 'base'): p.fill(np.c_[q[0] + 1.4 + rr * .45 * np.cos(tt), q[1] - 1. + rr * .3 * np.sin(tt)], BRZ['hi'] if tn == 'lit' else BRZ['lit'])
    p.line(E(lin(0, 2 * math.pi, 160), .905), 1.6, BRZ['deep'], taper=(0, 0), alpha=.55)
    p.line(E(lin(0, 2 * math.pi, 160), .965), 1.6, BRZ['deep'], taper=(0, 0), alpha=.45)
    # inside: bronze inner wall in shadow, its lip catching the lamp, then the sheepskin
    In = E(lin(0, 2 * math.pi, 140), RI); p.fill(In, BRZ['deep']); p.clip(In)
    p.fill(np.vstack([E(lin(-3.0, -.15, 40), RI), E(lin(-.15, -3.0, 40), RI, dy=34)]), BRZ['shade'])
    p.fill(np.vstack([E(lin(-3.0, -1.6, 30), RI), E(lin(-1.6, -3.0, 30), RI * .99, dx=26, dy=30)]), BRZ['base'], .8)
    p.unclip()
    p.line(E(lin(-2.95, -.25, 60), RI * .992), 3.0, BRZ['hi'], taper=(.3, .3), press=.3, alpha=.9, seed=33)
    p.line(E(lin(-.9, .7, 40), RI * .995), 2.4, BRZ['spec'], taper=(.4, .4), alpha=.8, seed=34)
    fleece(p)
    p.line(E(lin(.15, math.pi - .15, 80), RI), 2.4, INK, taper=(.2, .2), press=.35, seed=8, alpha=.8)
    p.outline(E(lin(0, 2 * math.pi, 180)), 3.4, INK, 9)
    return In


FLE = dict(lite='#f2d8a8', base='#cfae80', shade='#94704a', deep='#5a3e24', line='#3a2618')


def _fl_edge(n=220):
    t = np.linspace(-math.pi, math.pi, n, endpoint=False); sn = np.sin(t)
    s = RI * (.935 + .062 * np.clip(sn, 0, 1))
    k = 1 + .030 * np.abs(np.sin(t * 26 + .4)) + .016 * np.abs(np.sin(t * 47 + 1.1)) + .010 * np.sin(t * 9)
    spill = sum(a * np.exp(-((np.angle(np.exp(1j * (t - c))) / w) ** 2)) for c, a, w in ((2.30, .075, .22), (.95, .055, .16), (-2.65, .05, .18), (1.75, .035, .12)))
    dy = 22 * np.clip(-sn, 0, 1)
    return np.c_[CX + RX * s * (k + spill) * np.cos(t), CY + dy + RY * s * (k + spill) * np.sin(t)], t


def fleece(p):
    """cream curly sheepskin lining the bowl: overlapping tufts, warmer toward the lamp, the rim's shadow on the lamp-side edge,
    a fluffy edge spilling over the inner rim"""
    F, t = _fl_edge(); p.fill(F, FLE['shade']); p.clip(F)
    r = np.random.default_rng(11); tf = []
    for i in range(620):
        a = r.uniform(-math.pi, math.pi); u = math.sqrt(r.uniform(.0, 1.)) * 1.0
        q = E([a], RI * u * .98, dy=22 * max(0., -math.sin(a)) * u)[0]; x = math.cos(a) * u
        lit = .62 * x + .22 + .30 * (h1(i, 3) - .5) - .25 * max(0., -math.sin(a)) * u
        tf.append((q[1], q, lit, i))
    tf.sort(key=lambda z: z[0]); tt = np.linspace(0, 2 * math.pi, 16, endpoint=False)
    for y, q, lit, i in tf:
        rx = 15. + 11. * h1(i, 1); ry = rx * .55; b = 1 + .14 * np.sin(tt * 3 + i) + .06 * np.sin(tt * 5 + 2 * i)
        col, sh = ((FLE['lite'], FLE['base']) if lit > .42 else (FLE['base'], FLE['shade']) if lit > .0 else (FLE['shade'], FLE['deep']))
        p.fill(np.c_[q[0] + rx * b * np.cos(tt), q[1] + ry * b * np.sin(tt)], sh)
        p.fill(np.c_[q[0] + rx * .12 + rx * .80 * b * np.cos(tt), q[1] - ry * .28 + ry * .74 * b * np.sin(tt)], col)
        arc = np.c_[q[0] + rx * np.cos(tt[1:8]), q[1] + ry * np.sin(tt[1:8])]
        p.line(arc, 1.5, FLE['line'], taper=(.4, .4), tremor=.1, seed=900 + i, alpha=.45)
        if h1(i, 4) < .6:
            c0 = q + [rx * .1, -ry * .15]; tc = np.linspace(0, 4.4, 8) + h1(i, 5) * 6; rc = np.linspace(rx * .45, rx * .15, 8)
            p.line(np.c_[c0[0] + rc * np.cos(tc), c0[1] + rc * .6 * np.sin(tc)], 1.3, sh, taper=(.3, .5), tremor=.1, seed=1300 + i, alpha=.8)
    tr = lin(-1.5, 1.5, 34); p.fill(np.vstack([E(tr, RI * 1.3), E(tr[::-1], RI * .99, dx=-34, dy=8)]), FLE['deep'], .6)
    p.fill(np.vstack([E(lin(-2.9, -.3, 30), RI * 1.3), E(lin(-.3, -2.9, 30), RI * .95, dy=30)]), FLE['deep'], .35)
    p.unclip()
    for i in range(0, len(F), 2):                                     # fuzz on the edge
        q = F[i]; d = q - [CX, CY]; d = d / (np.hypot(*d) + 1e-6); ln = 4 + 5 * h1(i, 5)
        p.line(np.array([q - d * 3, q + d * ln + [0, -1.5]]), 1.6, FLE['base'] if math.cos(t[i]) < .7 else FLE['shade'], taper=(.1, .8), tremor=0, seed=2000 + i)
    p.broken(np.vstack([F, F[:1]]), 2.2, FLE['line'], seed=41, cover=.7, piece=(30, 90), alpha=.85)
    return F


def pillow(p, f=0):
    """a crimson wool cloak tossed over the far-left rim: soft folds on the rim, its edge sagging into the bowl,
    one end hanging over the outside of the shield with a fringe"""
    n = 44; u = np.linspace(0, 1, n); t = -3.06 + 1.40 * u
    pk = sum(a * np.exp(-((u - c) / w) ** 2) for c, a, w in ((.10, 10, .07), (.33, 18, .09), (.58, 12, .07), (.82, 15, .08)))
    top = E(t, 1.035, dy=-6) - np.c_[np.zeros(n), 10 * np.sin(np.pi * u) ** .5 + pk]
    sag = 10 * np.sin(u * 9.0 + .6) ** 2
    bot = E(t, .80 + .05 * np.sin(u * 7.0), dy=20) + np.c_[np.zeros(n), sag]
    p.fill(np.vstack([bot + [6, 4], (bot + [-4, 20])[::-1]]), FLE['deep'], .5)          # its shadow on the fleece
    P = spl(np.vstack([top, bot[::-1]]), True, (n - 1, n), n=3); p.fill(P, CRIM['base']); p.clip(P)
    p.fill(np.vstack([(top * .45 + bot * .55) + [0, 4], bot[::-1] + [0, 12]]), CRIM['shade'])
    for c, w in ((.22, 13.), (.46, 10.), (.70, 12.)):                  # fold valleys, the ridge beside each lit toward the lamp
        i = int(c * (n - 1)); a = top[i] + [0, 6]; b = bot[min(n - 1, i + 2)] + [6, 4]; m = (a + b) / 2 + [-5, 0]
        dv = b - a; nv = np.array([dv[1], -dv[0]]) / (np.hypot(*dv) + 1e-6)
        p.fill(np.array(spl([a - nv * w * .9, m - nv * w * .5, b - nv * 3, b + nv * 6, m + nv * w * .3, a + nv * w * .4], True, n=4)), CRIM['deep'], .9)
        p.fill(np.array(spl([a + nv * w * .4, m + nv * w * .3, b + nv * 6, b + nv * w * 1.3, m + nv * w * 1.4, a + nv * w * 1.5], True, n=4)), CRIM['lite'], .85)
        p.line(np.array(spl([a - nv * w * .6, m - nv * w * .2, b], n=6)), 2.2, INK, taper=(.15, .7), seed=400 + i, alpha=.8)
    p.fill(np.vstack([top, (top + [0, 12])[::-1]]), CRIM['lite'])    # turned hem along the top
    p.line(top + [0, 12], 2.0, CRIM['deep'], taper=(.1, .1), seed=411, alpha=.9)
    r = np.random.default_rng(17)                                     # wool weave
    for i in range(140):
        q = top[int(r.uniform(0, n - 1))] * (1 - (v := r.uniform(.15, .95))) + bot[int(r.uniform(0, n - 1))] * v
        p.line(np.array([q, q + [r.uniform(4, 9), r.uniform(-1.5, 1.5)]]), 1.2, CRIM['shade'], taper=(.3, .3), tremor=0, seed=3000 + i, alpha=.45)
    p.unclip(); p.outline(P, 3.0, INK, 11)
    # the end hanging over the outside of the shield, fringed
    A = top[0]; sw = 2.0 * math.sin(f * .21)
    fl = np.array(spl([A + [-4, 2], A + [-18, 40], A + [-22 + sw * .3, 78], A + [4 + sw, 96], A + [34 + sw, 90], A + [46, 60], A + [44, 22], top[3] + [0, 4]], True, n=5))
    p.fill(fl, CRIM['shade']); p.clip(fl)
    p.fill(np.array([A + [-30, 0], A + [-2, 0], A + [-8, 100], A + [-30, 100]]), CRIM['deep'])
    p.fill(np.array(spl([A + [16, 8], A + [30, 10], A + [34, 70], A + [22, 92], A + [18, 50]], True, n=4)), CRIM['base'])
    p.fill(np.array(spl([A + [28, 12], A + [40, 20], A + [40, 60], A + [33, 70]], True, n=4)), CRIM['lite'], .8)
    p.line(np.array(spl([A + [6, 10], A + [4, 50], A + [0 + sw * .5, 90]], n=6)), 2.0, INK, taper=(.2, .6), seed=430, alpha=.75)
    p.unclip(); p.outline(fl, 2.8, INK, 12)
    hb = np.array(spl([A + [-22 + sw * .3, 78], A + [4 + sw, 96], A + [34 + sw, 90]], n=6))
    for k in range(9):
        q = hb[min(len(hb) - 1, int((k + .5) / 9 * len(hb)))] + [0, -2]; ln = 18 + 10 * h1(k, 7); s2 = 2.5 * math.sin(f * .23 + k)
        P2 = np.array(spl([q, q + [s2 * .4, ln * .5], q + [s2 + 2, ln]], n=5))
        p.line(P2, 3.4, CRIM['deep'], taper=(.05, .6), seed=420 + k); p.line(P2 + [1, 0], 1.3, CRIM['lite'], taper=(.1, .8), seed=440 + k, alpha=.7)
    return P


# ------------------------------------------------------------------------------------------------ the swaddled body
LE = [(-.62, .96), (-.32, 1.22), (-.02, 1.48)]                                   # left (under) flap edge, shoulder -> crossing
TE = [(.64, .95), (.32, 1.20), (.02, 1.46), (-.50, 1.78), (-1.16, 1.88)]       # top flap edge, right shoulder -> left hip


def _body_outline(hx, hy, s, br):
    lift = -5. * br; L = lambda pts: np.array([(hx + x * s, hy + y * s + lift * float(np.clip((1.7 - y) / .75, 0, 1))) for x, y in pts])
    o = L([(1.22, .99), (1.02, .91), (.62, .94), (.30, .99), (0, 1.02), (-.30, .99), (-.62, .94), (-1.02, .91), (-1.22, .99),
           (-1.31, 1.25), (-1.20, 1.62), (-.96, 1.95), (-.55, 2.18), (0, 2.25), (.55, 2.17), (.96, 1.93), (1.21, 1.60), (1.33, 1.24)])
    return spl(o, True, n=8), L


def _chev(p, q, d, w, col, a):
    nrm = np.array([-d[1], d[0]]); p.fill(np.array([q - d * w + nrm * w * .9, q, q + d * w + nrm * w * .9, q + d * w * .7 + nrm * w * 1.25, q + nrm * w * .35, q - d * w * .7 + nrm * w * 1.25]), col, a)


def _knit(p, L, s, x0, x1, y0, y1, d, seed, col, a=.28):
    r = np.random.default_rng(seed); d = np.asarray(d, float); d /= np.hypot(*d)
    for j, y in enumerate(np.arange(y0, y1, .075)):
        for x in np.arange(x0 + .05 * (j % 2), x1, .10):
            if r.random() < .3: continue
            q = L([(x + r.normal(0, .012), y + r.normal(0, .008))])[0]; _chev(p, q, d, .017 * s, col, a)


def _fold(p, L, s, pts, deep, lit, seed, w0=.045):
    A_ = np.array(spl(L(pts), n=8)); n_ = len(A_); w = np.sin(np.linspace(.15, math.pi * .85, n_)) * w0 * s
    T_ = np.gradient(A_, axis=0); T_ /= np.hypot(*T_.T)[:, None] + 1e-6; N_ = np.c_[-T_[:, 1], T_[:, 0]]
    p.fill(np.vstack([A_ - N_ * w[:, None] * .3, (A_ + N_ * w[:, None] * 1.4)[::-1]]), deep, .95)
    p.fill(np.vstack([A_ - N_ * w[:, None] * .3, (A_ - N_ * w[:, None] * 1.3)[::-1]]), lit, .9)
    p.line(A_, 2.4, WOOL['fold'], taper=(.2, .7), press=.35, seed=seed)


def body(p, hx, hy, s, br):
    """a small swaddled body: rounded shoulders, two crossed flaps (V-neck), cel folds with lit ridges, knit texture, fuzz"""
    M, L = _body_outline(hx, hy, s, br)
    p.fill(M + [-.10 * s, .07 * s], FLE['deep'], .6)                  # contact shadow on the fleece
    p.fill(M, WOOL['shade']); p.clip(M)
    le = np.array(spl(L(LE), n=8)); te = np.array(spl(L(TE), n=8))
    V = np.vstack([L([(-1.02, .80), (1.04, .80)]), te[: len(te) // 2 + 2][::-1] * 0 + te[: len(te) // 2 + 2][::-1], le[::-1][:0]])
    Vp = np.vstack([L([(-.62, .70)]), L([(.64, .70)]), np.array(spl(L(TE[:3]), n=8)), np.array(spl(L(LE), n=8))[::-1]])
    p.fill(Vp, WOOL['deep'])                                          # inner layer seen in the V
    p.fill(np.vstack([L([(-1.6, .8), (-.62, .8)]), le, L([(-1.0, 2.4), (-1.6, 2.4)])]), WOOL['base'])      # left flap
    p.fill(np.array(spl(L([(-1.5, 1.05), (-.95, 1.25), (-.80, 1.65), (-1.1, 2.0), (-1.5, 2.0)]), True, n=6)), WOOL['shade'])
    p.fill(np.vstack([le + [.02 * s, .02 * s], (le + [.10 * s, .10 * s])[::-1]]), WOOL['deep'], .7)
    p.fill(np.array(spl(L([(-1.0, .93), (-.65, .97), (-.48, 1.12), (-.80, 1.18), (-1.10, 1.10)]), True, n=6)), WOOL['lite'], .9)
    _knit(p, L, s, -1.35, -.3, .95, 1.9, (.85, .52), 31, WOOL['fold'], .32)
    TF = np.vstack([te, L([(-1.6, 1.9), (-1.6, 2.5), (1.7, 2.5), (1.7, .8)])]); p.fill(TF, WOOL['base']); p.clip(TF)
    p.fill(np.array(spl(L([(.40, 1.22), (.85, .98), (1.28, 1.05), (1.38, 1.45), (1.05, 1.58), (.55, 1.45)]), True, n=6)), WOOL['lite'])
    p.fill(np.array(spl(L([(-1.4, 1.85), (-.4, 1.95), (.4, 2.12), (.9, 2.02), (1.4, 2.3), (-1.4, 2.4)]), True, n=6)), WOOL['shade'])
    p.fill(np.vstack([te - [0, .01 * s], (te + [-.06 * s, .16 * s])[::-1]]), WOOL['shade'], .55)
    _knit(p, L, s, -1.2, 1.4, .95, 2.2, (.88, -.48), 37, WOOL['fold'], .32)
    for i, pts in enumerate((((.10, 1.66), (.62, 1.48), (1.18, 1.40)), ((-.10, 1.92), (.45, 1.80), (1.05, 1.74)), ((-.50, 2.06), (.05, 2.10), (.62, 2.04)))):
        _fold(p, L, s, pts, WOOL['shade'], WOOL['lite'], 500 + i)
    p.unclip()
    _fold(p, L, s, ((-1.22, 1.38), (-.98, 1.55), (-.72, 1.60)), WOOL['deep'], WOOL['base'], 510, .04)
    _fold(p, L, s, ((-.30, 1.08), (-.10, 1.22), (.10, 1.30)), '#2e2018', WOOL['shade'], 511, .03)
    p.unclip()
    fuzz_edge(p, M, WOOL['base'], s, 13)
    p.outline(M, 3.4, INK, 13)
    return M


def fuzz_edge(p, P, col, s, seed=0):
    P = resample(P, 5.); c = P.mean(0)
    for i in range(0, len(P), 2):
        q = P[i]; d = q - c; d = d / (np.hypot(*d) + 1e-6); ln = 3 + 4 * h1(seed, i)
        p.line(np.array([q - d * 2, q + d * ln]), 1.5, col, taper=(.1, .8), tremor=0, seed=seed * 100 + i)


def _lip(p, P, s, lit, seed):
    """soft rolled edge of a flap along P: lit top, ink under the overhang, wool fuzz"""
    T_ = np.gradient(P, axis=0); T_ /= np.hypot(*T_.T)[:, None] + 1e-6; N_ = np.c_[T_[:, 1], -T_[:, 0]]
    if N_[len(N_) // 2, 1] > 0: N_ = -N_                              # N points up (toward the head)
    w = .085 * s * np.sin(np.linspace(.12, math.pi - .12, len(P))) ** .35
    p.fill(np.vstack([P - N_ * w[:, None] * .6, (P - N_ * w[:, None] * 2.0 + [0, 4])[::-1]]), WOOL['deep'], .45)
    B = np.vstack([P + N_ * w[:, None], (P - N_ * w[:, None] * .6)[::-1]]); p.fill(B, WOOL['base'])
    p.fill(np.vstack([P + N_ * w[:, None], (P + N_ * w[:, None] * .1)[::-1]]), WOOL['lite'] if lit else WOOL['base'])
    p.line(P - N_ * w[:, None] * .6, 2.8, INK, taper=(.2, .3), press=.35, seed=seed)
    p.line(P - N_ * w[:, None] * 1.25, 3.6, WOOL['stripe'], taper=(.15, .15), press=.3, seed=seed + 2, alpha=.9)
    p.line(P - N_ * w[:, None] * 1.55, 1.6, WOOL['stripe_sh'], taper=(.15, .15), press=.3, seed=seed + 3, alpha=.8)
    p.line(P + N_ * w[:, None] * .15, 1.6, WOOL['fold'], taper=(.3, .3), seed=seed + 1, alpha=.6)
    for i in range(0, len(P), 2):
        q = P[i] + N_[i] * w[i]; p.line(np.array([q - N_[i] * 2, q + N_[i] * (3 + 3 * h1(seed, i)) + T_[i] * 1.5]), 1.4, WOOL['lite'] if lit else WOOL['base'], taper=(.1, .8), tremor=0, seed=seed * 10 + i)


def roll(p, hx, hy, s, br, f=0):
    """the flaps' rolled edges (drawn over the forearms so the fists come out from under them)"""
    M, L = _body_outline(hx, hy, s, br); p.clip(M)
    _lip(p, np.array(spl(L(LE), n=10)), s, False, 81)
    _lip(p, np.array(spl(L(TE), n=10)), s, True, 85)
    cs = L([(0, 1.06)])[0]; tt = np.linspace(0, 2 * math.pi, 30); p.fill(np.c_[cs[0] + .42 * s * np.cos(tt), cs[1] + .08 * s * np.sin(tt)], '#2a1c14', .45)
    p.unclip()
    return M


def drape(p):
    """a fold of the blanket hanging over the near rim, front left"""
    t = lin(1.80, 2.36, 16); a = E(t, RI * .97, dy=10); hem = 34 + 26 * np.sin(np.linspace(0, math.pi, 16)) ** .7 + 7 * np.sin(np.linspace(0, 9.4, 16))
    b = E(t[::-1], 1.0) + np.c_[np.zeros(16), hem[::-1]]
    D = spl(np.vstack([a, b]), True, n=5); p.fill(D, WOOL['base']); p.clip(D)
    p.fill(np.vstack([E(t, 1.0, dy=6), E(t[::-1], 1.0, dy=90)]), WOOL['shade']); p.fill(np.vstack([E(t[:6], RI * .9), E(t[:6][::-1], 1.05, dy=90)]), WOOL['deep'], .6)
    p.unclip(); p.outline(D, 3.0, INK, 21)
    for i in range(3):
        q0 = E([1.92 + .15 * i], RI * .99, dy=10)[0]; q1 = E([1.90 + .16 * i], 1.0, dy=40 + 14 * (i == 1))[0]; p.line(np.array(spl([q0, (q0 + q1) / 2 + [4, 0], q1], n=6)), 2.0, WOOL['fold'], taper=(.3, .5), seed=700 + i)


# ------------------------------------------------------------------------------------------------ stool and lamp
LAMPC = np.array([1640., 584.])
FLAME = np.array([1563., 566.])                                 # wick (flame base)


def stool(p):
    c = np.array([1640., 610.]); rx, ry, th = 106., 26., 16.
    for (x0, x1, y1, col) in ((1580, 1556, 892, '#1c100a'), (1700, 1730, 896, '#1c100a'), (1636, 1648, 918, '#24150c')):
        L = np.array([(x0 - 9, c[1] + 10), (x0 + 9, c[1] + 10), (x1 + 8, y1), (x1 - 8, y1)]); p.fill(L, col); p.line(L[[0, 3]], 2.4, '#7a4a28', taper=(.2, .4), alpha=.6); p.outline(L, 2.4, INK, int(x0))
    t = lin(0, 2 * math.pi, 60); top = np.c_[c[0] + rx * np.cos(t), c[1] + ry * np.sin(t)]
    t2 = lin(0, math.pi, 30); side = np.vstack([np.c_[c[0] + rx * np.cos(t2), c[1] + ry * np.sin(t2)], np.c_[c[0] + rx * np.cos(t2[::-1]), c[1] + th + ry * np.sin(t2[::-1])]])
    p.fill(side, '#3a2212'); p.line(np.c_[c[0] + rx * np.cos(t2[5:20]), c[1] + th * .6 + ry * np.sin(t2[5:20])], 2.0, '#a06a3a', taper=(.3, .3), alpha=.7)
    p.outline(side, 2.6, INK, 31); p.fill(top, '#7a4c2a'); p.clip(top)
    p.fill(np.c_[c[0] - 70 + 120 * np.cos(t), c[1] - 6 + 30 * np.sin(t)], '#c08450'); p.fill(np.c_[c[0] - 60 + 60 * np.cos(t), c[1] - 4 + 14 * np.sin(t)], '#e0a46a')
    for k in range(5): p.line(np.array([(c[0] - rx + 10, c[1] - 14 + k * 7), (c[0] + rx - 10, c[1] - 12 + k * 7)]), 1.4, '#4a2a16', taper=(.3, .3), alpha=.5, seed=40 + k)
    p.unclip(); p.outline(top, 2.6, INK, 32)
    p.fill(np.c_[c[0] + 10 + 48 * np.cos(t), c[1] - 2 + 10 * np.sin(t)], '#2a160c', .6)


def lamp(p):
    """Greek clay lychnos: round body, spout to the left with the wick, ring handle to the right; lit from its own flame above-left"""
    c = LAMPC
    hd = [(c[0] + 64, c[1] - 10), (c[0] + 84, c[1] - 24), (c[0] + 92, c[1] - 6), (c[0] + 80, c[1] + 6), (c[0] + 62, c[1] + 2)]
    Hd = spl(np.array(hd), True, n=6); p.fill(Hd, '#5a2414'); p.outline(Hd, 2.4, INK, 41)
    hole = spl(np.array([(c[0] + 72, c[1] - 12), (c[0] + 82, c[1] - 18), (c[0] + 84, c[1] - 8), (c[0] + 74, c[1] - 4)]), True, n=4); p.fill(hole, '#140806')
    sp = spl(np.array([(c[0] - 42, c[1] - 14), (c[0] - 70, c[1] - 20), (c[0] - 82, c[1] - 16), (c[0] - 84, c[1] - 6), (c[0] - 70, c[1] + 2), (c[0] - 40, c[1] + 8)]), True, n=6)
    t = lin(0, 2 * math.pi, 60); bd = np.c_[c[0] + 66 * np.cos(t), c[1] + 4 + 26 * np.sin(t) * np.where(np.sin(t) > 0, 1.0, .7)]
    S = [sp, bd]
    for P in S: p.fill(P, '#8a3e22')
    p.clip(bd); p.fill(np.c_[c[0] + 30 + 66 * np.cos(t), c[1] + 14 + 26 * np.sin(t)], '#4a1c10'); p.fill(np.c_[c[0] - 10 + 60 * np.cos(t), c[1] - 12 + 16 * np.sin(t)], '#d6824a')
    p.fill(np.vstack([np.c_[c[0] + 66 * np.cos(t[:31]), c[1] + 6 + 8 * np.sin(t[:31])], np.c_[c[0] + 66 * np.cos(t[30::-1]), c[1] + 13 + 9 * np.sin(t[30::-1])]]), '#1a0e0a')
    p.unclip()
    p.clip(sp); p.fill(np.array([(c[0] - 90, c[1] - 30), (c[0] - 30, c[1] - 30), (c[0] - 30, c[1] - 4), (c[0] - 90, c[1] - 8)]), '#e0904e'); p.unclip()
    p.outline(bd, 2.8, INK, 42); p.outline(sp, 2.6, INK, 43)
    tp = np.c_[c[0] + 2 + 38 * np.cos(t), c[1] - 6 + 9 * np.sin(t)]; p.fill(tp, '#b0603a'); p.fill(np.c_[c[0] + 2 + 11 * np.cos(t), c[1] - 6 + 3.4 * np.sin(t)], '#1a0a06')
    p.line(np.r_[tp, tp[:1]], 2.0, '#4a1c10', taper=(0, 0)); p.line(tp[34:52], 2.4, '#ffc078', taper=(.3, .3))
    p.fill(np.c_[FLAME[0] + 7 * np.cos(t), FLAME[1] + 4 + 3 * np.sin(t)], '#140806')
    p.line(np.array([FLAME + [-1, 4], FLAME + [1, -3]]), 2.4, '#2a1008', taper=(.2, .2))


def cloak(p):
    """crimson cloak over a bench edge, close to the lens, bottom left (blurred by the caller)"""
    o = np.array([(-140, 940), (20, 962), (160, 1000), (270, 1050), (340, 1130), (360, 1260), (-140, 1260)])
    O = spl(o, True, (0, 5, 6), n=8); p.fill(O, '#2a0806'); p.clip(O)
    p.fill(spl(np.array([(-140, 948), (60, 972), (200, 1020), (300, 1090), (330, 1160), (250, 1110), (120, 1050), (-140, 1010)]), True, n=6), '#5a140e')
    p.fill(spl(np.array([(0, 962), (140, 990), (250, 1040), (200, 1048), (80, 1006)]), True, n=6), '#a8382a')
    for i, (a, b) in enumerate((((-60, 1000), (30, 1260)), ((110, 1030), (200, 1260)))): p.line(np.array(spl([a, ((a[0] + b[0]) / 2 + 20, (a[1] + b[1]) / 2), b], n=6)), 18, '#2a0606', taper=(.3, .3), seed=i, alpha=.8)
    p.unclip()
