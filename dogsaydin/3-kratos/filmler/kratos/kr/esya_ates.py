"""k15: the small fire on the veil and what it gives off: a few living tongues rooted along the ember line, thin smoke, flakes of ash
lifting from the char, and its light on the stone.  Everything is rooted in cloth coordinates, so it travels with the burning edge."""
import math
import numpy as np, cv2
from scipy.ndimage import gaussian_filter1d
from motor import W, H, hizli
from motor.paint import rgb, f32, smooth
from motor.ink import Cel
from motor.comp import blur
from motor.fx_core import noise, h1
from motor.fx_air import _tumble
from kr import esya_kumas as K, esya_sahne as E

# tongues: (v on the ember line, height m, half width / height, phase, cycle s, sheds a lick, group)
TONGUES = [(.412, .040, .52, .9, 1.55, 0, 0), (.348, .071, .40, .0, 1.35, 1, 0), (.288, .043, .50, 1.9, 1.15, 0, 0), (.232, .054, .43, 3.6, 1.75, 1, 0), (.140, .040, .46, 2.2, 1.45, 0, 1)]
HOLE_T = (.026, .44, 4.2, 1.35)                               # one low tongue on the larger hole
LAYERS = [('#cb360a', 1.00, 1.00, .00, 0.), ('#f0690d', .86, .93, .02, .10), ('#ffb233', .60, .76, .05, .26), ('#ffe7a0', .30, .50, .09, .40)]     # colour, width, length, start above the root, lean to the lee side


def edge_u(S, v):
    """cloth u of the outermost still-woven point on row v (the ember line)"""
    j = int(np.clip(v / E.TR, 0, S.shape[0] - 1)); row = S[j]; k = np.flatnonzero(row > 0); return (k[-1] if len(k) else 0) * E.TR


def _spine(p0, h, T, ph, lean, v):
    """centre line of a tongue: an S that travels up it, the tip bending with the draught (screen px)"""
    dx = .23 * v ** 1.25 * np.sin(2 * math.pi * (.78 * v - 1.05 * T) + ph) + .07 * v ** 1.8 * np.sin(2 * math.pi * (1.5 * v - 1.85 * T) + 2.1 * ph) + lean * v ** 1.6
    return np.stack([p0[0] + dx * h, p0[1] - v * h], -1)


def _half(v, T, ph, side):
    """half width along a tongue: broad root, belly low down, a long hollow run to the point; a soft bulge climbs each side in turn"""
    b = .24 + .05 * side; r = np.where(v < b, .74 + .26 * np.sin(np.clip(v / b, 0, 1) * math.pi / 2), (1 - np.clip((v - b) / (1 - b), 0, 1) ** 1.45) ** 1.95)
    c = (1.15 * T + ph / 6.28 + .5 * (side > 0)) % 1.; g = np.exp(-((v - (.12 + .80 * c)) / np.where(v < .12 + .80 * c, .19, .135)) ** 2) * math.sin(math.pi * c) ** 1.2
    return r + .30 * g * np.clip(1 - v, 0, 1) ** .7 * smooth(.02, .38, v)


def _tongue(p0, h, w, slope, T, ph, lean, kw, kl, v0, off):
    """smooth closed outline of one colour layer of a tongue; the inner layers follow the same spine and the same bulges"""
    s = np.linspace(0, 1, 44); v = v0 + (kl - v0) * s; c = _spine(p0, h, T, ph, lean, v); t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9; n = np.c_[-t[:, 1], t[:, 0]]; m = ((1 - s) ** 1.5)[:, None]; n = n * (1 - m) + [1., 0.] * m; n /= np.linalg.norm(n, axis=1, keepdims=True)      # the foot opens sideways, no flared corners
    c = c + n * (off * (1 if math.sin(3 * ph) > 0 else -1) * w * h * (1 - s) ** .8 * np.sin(math.pi * np.clip(s + .15, 0, 1)))[:, None]; L = c - n * (_half(s, T, ph, -1) * w * h * kw)[:, None]; R_ = c + n * (_half(s, T, ph, 1) * w * h * kw)[:, None]
    L, R_ = (gaussian_filter1d(q, 2.4, axis=0, mode='nearest') for q in (L, R_)); L[-1] = R_[-1] = c[-1]
    k = np.exp(-s / .12)[:, None] * [0, 1.]; L, R_ = L + k * slope * (L[:, :1] - p0[0]), R_ + k * slope * (R_[:, :1] - p0[0])              # the root lies along the ember line
    a = np.linspace(0, math.pi, 14)[1:-1]; m = .5 * (L[0] + R_[0]); d = .5 * (R_[0] - L[0]); bot = m + np.outer(np.cos(a), d) + np.outer(np.sin(a), [0, .30 * w * h * kw])
    return np.vstack([L, R_[::-1], bot])


def _drop(p, h, bend, k):
    """a detached lick: a long drop, round below, its tail drawn out in a small S by the draught"""
    s = np.linspace(0, 1, 30); q = np.clip(s / .22, 0, 1); w = .215 * h * k * np.sqrt(q * (2 - q)) * np.clip(1 - (s - .22) / .78, 0, 1).clip(0, 1) ** 1.5
    x = h * (bend * s ** 1.6 + .10 * np.sin(s * 5.2) * (1 - s)); c = np.c_[p[0] + x, p[1] - h * (s * (.55 + .45 * k) + .10 * (1 - k))]; t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9; n = np.c_[-t[:, 1], t[:, 0]]
    return np.vstack([c - n * w[:, None], (c + n * w[:, None])[::-1]])


def fire(f, X, S, G, kam, z, roi, amp=1., lw=1.):
    """-> premultiplied RGBA of the tongues, drawn on twos, hidden where a nearer fold covers their roots.  Every tongue keeps its place on
    the ember line, its phase and its width, so it is the same flame from drawing to drawing; its foot fades so the ember line shows"""
    T = (f // 2) / 12.; u0, vh, _, r1, _ = E.HOLES[0]; items = []
    for v, h, w, ph, cy, shed, g in TONGUES:
        vs = np.clip(np.linspace(v - .030, v + .030, 7), .004, K.LV - .004); us = np.array([edge_u(S, q) for q in vs]); P = X.at_uv(G, np.full(7, float(np.median(us))) * .5 + us * .5, vs); items.append((P, h, w, ph, cy, shed, g))
    h, w, ph, cy = HOLE_T; items.append((X.at_uv(G, K.LU - u0 + np.linspace(-.012, .012, 7), np.full(7, vh + r1 * .55)), h, w, ph, cy, 0, 2))
    Z = np.full((H, W), 1e9, f32); Z[roi[1]:roi[3], roi[0]:roi[2]] = z; out = np.zeros((H, W, 4), f32); grp = {}
    for P, h, w, ph, cy, shed, g in items:
        q, d = kam.full(P + [0, 0, .0015]); sc = kam.scale(P[3]); p0 = q.mean(0); dq = q[-1] - q[0]; slope = float(np.clip(dq[1] / dq[0], -.30, .30)) if abs(dq[0]) > 3 else 0.
        c = (T / cy + ph / 6.28) % 1.; s = float(smooth(.30, 1., c)) if c > .22 else 1 - float(smooth(0., .22, c))                          # it grows, sheds its tip, sinks back, grows again
        hp = h * sc * amp * (.80 + .30 * s + .05 * math.sin(2 * math.pi * 1.6 * T + 1.7 * ph)); grp.setdefault(g, []).append((float(d.mean()), p0, hp, w * h * sc * amp / hp, slope, ph, cy, shed, c, h * sc * amp))
    for g, L in sorted(grp.items(), key=lambda a: -max(q[0] for q in a[1])):
        x0 = int(max(0, min(q[1][0] - q[9] * 1.1 for q in L))); x1 = int(min(W, max(q[1][0] + q[9] * 1.1 for q in L))); y0 = int(max(0, min(q[1][1] - q[9] * 2.3 for q in L))); y1 = int(min(H, max(q[1][1] + q[9] * .5 for q in L)))
        if x1 <= x0 or y1 <= y0: continue
        yy = np.arange(y0, y1, dtype=f32)[:, None]; xx = np.arange(x0, x1, dtype=f32)[None]; M = [np.zeros((y1 - y0, x1 - x0), f32) for _ in LAYERS]
        for d, p0, hp, w, sl, ph, cy, shed, c, hb in L:
            up = (p0[1] + sl * np.clip(xx - p0[0], -w * hp, w * hp) - yy) / hp; foot = smooth(-.06, .20, up) * .94; hid = cv2.GaussianBlur((Z[y0:y1, x0:x1] < d - .016).astype(f32), (0, 0), .8)
            for i, (col, kw, kl, v0, off) in enumerate(LAYERS):
                C = Cel(x1 - x0, y1 - y0, x0, y0, ss=3); C.fill(_tongue(p0, hp, w, sl, T, ph, -.08, kw, kl, v0, off), '#ffffff'); m = C.rgba()[..., 3] * foot * (1 - hid)
                if shed and c < .46:                                                                                                       # the tip it has just let go: rises, bends, shrinks
                    k = c / .46; tip = _spine(p0, hb * 1.08, T, ph, -.08, np.array([.86]))[0]; hd = hb * .52 * (1 - k) ** .7
                    if hd * kw > 5 and i < 3:
                        C = Cel(x1 - x0, y1 - y0, x0, y0, ss=3); C.fill(_drop(tip + [hb * (.09 * math.sin(4.2 * k + ph) - .07 * k), -hb * .32 * k], hd, .34 * math.sin(2 * math.pi * 1.05 * T + ph + .8), kw), '#ffffff'); m = np.maximum(m, C.rgba()[..., 3] * (1 - hid))
                M[i] = np.maximum(M[i], m)
        Lg = np.zeros((y1 - y0, x1 - x0, 4), f32)
        for (col, *_), m in zip(LAYERS, M): Lg = Lg * (1 - m[..., None]) + np.dstack([rgb(col) * m[..., None], m])
        o = out[y0:y1, x0:x1]; out[y0:y1, x0:x1] = hizli.kat4(o, Lg)
    return out


# ------------------------------------------------------------------ smoke
SMOKE = [(.30, .024, 0., .27, .62), (.13, .018, 2.1, .22, .50), (.40, .015, 4.4, .18, .40)]


def smoke(f, X, S, G, kam, fk=1.):
    """thin drawn ribbons of smoke that rise from the char, curl and widen (premult RGBA): soft body, one firmer edge"""
    t = f / 24.; q = 2; lay = np.zeros((H // q, W // q), f32); edge = np.zeros_like(lay)
    for v, w0, ph, al, hh in SMOKE:
        p0 = X.at_uv(G, edge_u(S, v) - .004, v)[0] if np.ndim(v) else X.at_uv(G, np.array([edge_u(S, v)]), np.array([v]))[0]
        s = np.linspace(0, 1, 44); rise = hh * .62 * s
        dx = .017 * np.sin(s * 15. - t * 3.4 + ph) * s ** .5 + .050 * s * np.sin(s * 8.5 - t * 2.1 + ph * 1.7) - .045 * s ** 1.4; P = np.c_[p0[0] + dx, np.full(44, p0[1]), p0[2] + .02 + rise]
        c = kam(P) / q; sc = kam.scale(p0) / q; wd = (w0 * (.10 + .9 * s ** .8) * (1 + .55 * np.sin(s * 12 - t * 3.3 + ph * 2)) * sc * .5)
        T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-6; N = np.c_[-T[:, 1], T[:, 0]]; a = al * smooth(0, .07, s) * (1 - s) ** 1.3
        for i in range(43):
            pl = np.array([c[i] + N[i] * wd[i], c[i + 1] + N[i + 1] * wd[i + 1], c[i + 1] - N[i + 1] * wd[i + 1], c[i] - N[i] * wd[i]])
            m = np.zeros_like(lay, np.uint8); x0, y0 = np.floor(pl.min(0)).astype(int) - 1; x1, y1 = np.ceil(pl.max(0)).astype(int) + 2
            x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W // q, x1), min(H // q, y1)
            if x1 <= x0 or y1 <= y0: continue
            pt = np.round((pl - [x0, y0]) * 16).astype(np.int32); m = np.zeros((y1 - y0, x1 - x0), np.uint8); cv2.fillConvexPoly(m, pt, 255, cv2.LINE_AA, 4)
            lay[y0:y1, x0:x1] = np.maximum(lay[y0:y1, x0:x1], m * (a[i] / 255.))
        e = c + N * wd[:, None]
        for i in range(43): cv2.line(edge, tuple(np.round(e[i] * 16).astype(int).tolist()), tuple(np.round(e[i + 1] * 16).astype(int).tolist()), float(a[i] * .8), 1, cv2.LINE_AA, 4)
    al = cv2.GaussianBlur(lay, (0, 0), 2.2) + cv2.GaussianBlur(edge, (0, 0), 1.0) * .8; al = cv2.resize(al, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    return np.dstack([al * rgb('#c9b2a4'), al]).astype(f32)


# ------------------------------------------------------------------ flakes of burnt cloth
_FL = np.array([(-1., -.2), (-.55, -.75), (.1, -.5), (.6, -.85), (1., -.1), (.55, .35), (.7, .8), (-.05, .5), (-.6, .85), (-.75, .25)])


def flakes(f, X, S, G, kam, n=30, seed=7):
    """burnt flakes that come loose, glow at the rim, turn over in the hot air and go grey (premult RGBA, light)"""
    C = Cel(); g = np.zeros((H // 4, W // 4), f32); t = f / 24.
    for i in range(n):
        life = 1.5 + 1.3 * h1(seed, i, 1); x = t / life + h1(seed, i, 2); c = int(x); p = x - c; a = p * life
        v = .03 + .40 * h1(seed, i, c, 3); p0 = X.at_uv(G, np.array([edge_u(S, v) + .02 * h1(seed, i, c, 4)]), np.array([v]))[0]
        w = np.array([(.030 * math.sin(a * 2.6 + i) + .05 * (h1(seed, i, c, 5) - .5)) * a - .035 * a, .02 * (h1(seed, i, c, 6) - .5) * a, (.115 + .10 * h1(seed, i, c, 7)) * a + .01])
        q = kam((p0 + w)[None])[0]; s = (.0020 + .0048 * h1(seed, i, 8) ** 2) * kam.scale(p0) * min(1., p * 8) * (1 - .45 * p)
        if s < .5: continue
        A = _FL * (1 + .25 * np.sin(i * 3.1 + np.arange(10) * 2.2))[:, None]; P = _tumble(A, q[0], q[1], s, a * (2.1 + h1(i, 9)) + i, a * 2.7 + 2 * i, a * 1.6 + i, .25)[0]
        hot = max(0., 1 - p * 2.4); op = min(1., (1 - p) * 3)
        if hot > 0: C.fill(P + np.array([.30, .34]) * s, '#ff8a2a', hot * op); cv2.circle(g, (int(q[0] / 4), int(q[1] / 4)), max(1, int(s / 2)), float(hot * op), -1, cv2.LINE_AA)
        C.fill(P, tuple(rgb('#2a1a18') * (1 - p) + rgb('#8d7d76') * p), min(1., op))
    return C.layer(), cv2.resize(cv2.GaussianBlur(g, (0, 0), 2.2), (W, H), interpolation=cv2.INTER_LINEAR)[..., None] * rgb('#ff6a1c') * .8


# ------------------------------------------------------------------ the stone floor under them
def floor_light(X, kam, u, fk, amp, img, mark=1.):
    """the frame's floor pixels lit by the small fire and darkened by contact, cast shadows, soot; img = finished floor (H, W, 3)"""
    mx, my, wx, wy, dd = kam.floor_maps(); y0 = int(np.searchsorted(-dd, -3.2)); s = slice(y0, H); wx, wy = wx[s], wy[s]; F = X.fl; Y = X.yer; g = lambda k, b=0.: Y.sample(F[k], wx, wy, b)
    fp = X.fire_at(u); r2 = (wx - fp[0]) ** 2 + (wy - fp[1]) ** 2 + .0022; pool = .0052 / r2 ** .82
    pool = .42 * np.clip(pool, 0, 2.4) + .30 * smooth(.070, .082, pool) + .45 * smooth(.21, .24, pool)
    sf = Y.sample(X.fshadow(u), wx, wy, 0.)
    ao = np.clip(g('ao', 1.), 0, 1); sh = g('sh'); near = smooth(3.0, 1.5, dd[s])[:, None]; m = lambda a: 1 - near * (1 - a)
    k = m(g('det', 1.)) * (1 - mark * near * .55 * g('cr')) * (1 - .62 * near * sh) * m(np.clip(.18 + .95 * ao ** 1.15, 0, 1)) * (1 - .55 * near * g('soot'))
    out = img.copy(); lit = 1.10 + pool[..., None] * rgb('#ff9a4a') * 2.3 * amp * fk * (1 - .80 * sf[..., None]) * (.35 + .65 * ao[..., None])
    out[s] = img[s] * k[..., None] * lit + rgb('#ff7a2a') * (.050 * amp * fk * pool * (1 - .8 * sf) * ao * near)[..., None]; return out


# ------------------------------------------------------------------ the dust his knees throw out
def dust(f, f0, pts, scale, seed=0):
    """low rolling dust from each contact point (screen px): clumped lobes that run out along the stone, lit on top by the fires, torn thin
    as they slow down (premult RGBA)"""
    t = (f - f0) / 24.
    if t < 0 or t > 1.7: return None
    from motor.fx_core import noise_img
    r = np.random.default_rng(seed); ex = 1 - math.exp(-t * 3.0); a0 = float((1 - smooth(.20, 1.7, t)) * smooth(0, .05, t)); M_, L_ = Cel(ss=1), Cel(ss=1); th = np.linspace(0, 2 * math.pi, 41)[:-1]
    for x, y in pts:
        for i in range(22):
            sg = -1 if i % 2 else 1; q = r.uniform(.05, 1.) ** .7; cx = x + sg * scale * (.25 + 2.15 * q * ex) * r.uniform(.85, 1.1); R_ = scale * (.10 + .30 * ex) * (.45 + .75 * q) * r.uniform(.6, 1.15)
            cy = y - R_ * .30 - scale * .10 * r.random() * ex; ph, k = r.uniform(0, 6.28), int(r.integers(5, 8)); w = 1 + .13 * np.abs(np.sin(th * k * .5 + ph + t * 1.3 * sg))
            P = np.c_[cx + np.cos(th) * R_ * 1.35 * w, np.minimum(cy + np.sin(th) * R_ * .72 * w, y + R_ * .10)]; M_.fill(P, '#ffffff'); L_.fill((P - [cx, cy]) * [.80, .62] + [cx - sg * 0 - .18 * R_, cy - .22 * R_], '#ffffff')
    m, l = M_.layer()[..., 3], L_.layer()[..., 3]; s = scale * .045; m, l = cv2.GaussianBlur(m, (0, 0), 1.2 + s), cv2.GaussianBlur(l, (0, 0), 1.2 + s) * m
    n = noise_img(H, W, 70., z=t * .9, seed=seed + 5, octs=3); n = (n - n.min()) / (n.max() - n.min() + 1e-6); a = m * a0 * np.clip(1.25 - (.35 + 1.0 * t) * (1.2 - n) * 1.25, 0, 1) * .85
    c = rgb('#7d5a4a') * (1 - l[..., None]) + rgb('#d3a47e') * l[..., None]; return np.dstack([c * a[..., None], a]).astype(f32)
