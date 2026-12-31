"""k15: the little girl's wooden horse, carved by hand, on four disc wheels.  Modelled once as a solid (rounded cones melted together, cm;
x = forward, y = toward the camera side, z = up, floor at z = 0), meshed with surface nets and cached; the drawing (knife facets, grain,
faded paint, char, ink) happens per pixel in object space in esya_ras buffers, so it never swims."""
import math
import numpy as np, cv2
from numba import njit, prange
from motor.paint import rgb, f32, smooth
from kr import esya_ras as R

RW = 3.0                                                     # wheel radius
AX = (7.0, -7.0)                                             # axle x, front and back
WY = 4.15                                                    # wheel centre, lateral
_L = 2.15                                                    # leg offset, lateral


def _cones():
    """(a, b, ra, rb, lateral scale, blend) rows: a, b in cm.  Order: body, neck, head, legs"""
    c = []
    def rc(a, b, ra, rb, sy=1., k=1.2): c.append(list(a) + list(b) + [ra, rb, sy, k])
    # trunk: deep chest, tucked belly, round croup
    rc((5.3, 0, 14.0), (-.6, 0, 14.45), 3.95, 3.0, .92, .8); rc((-.6, 0, 14.45), (-6.0, 0, 14.5), 3.0, 3.55, .95, 1.2)
    rc((6.9, 0, 13.6), (5.6, 0, 13.2), 2.7, 3.0, .95, 1.4)
    # neck: an arch, thin from side to side; the crest carries the curve
    rc((5.9, 0, 16.2), (8.4, 0, 20.4), 3.25, 2.45, .72, 1.6); rc((8.4, 0, 20.4), (10.6, 0, 24.0), 2.45, 1.75, .74, 1.2)
    rc((2.2, 0, 17.0), (5.9, 0, 21.6), 1.1, 1.05, .8, 2.4); rc((6.1, 0, 22.0), (9.4, 0, 25.4), 1.05, .95, .8, 1.4)
    # head: held low from an arched neck; round cheek, straight nose, small muzzle
    rc((10.9, 0, 24.3), (13.2, 0, 22.2), 1.75, 1.42, .80, .9); rc((13.2, 0, 22.2), (15.6, 0, 19.5), 1.42, 1.12, .82, .7)
    rc((12.0, 0, 22.5), (12.5, 0, 22.0), 1.95, 1.7, .74, .8); rc((14.2, 0, 19.6), (15.2, 0, 18.75), 1.0, .72, .85, .9)
    for s in (-1, 1):
        rc((10.0, s * .85, 25.4), (10.1, s * 1.15, 26.9), .62, .70, 1., .5); rc((10.1, s * 1.15, 26.9), (10.8, s * 1.30, 29.0), .70, .12, 1., .3)
        # legs: shoulder, knee, cannon, hoof on the axle; thigh, hock
        rc((5.7, s * 1.7, 12.6), (6.6, s * _L, 8.4), 2.35, 1.12, 1., 1.3); rc((6.6, s * _L, 8.4), (6.5, s * _L, 5.2), 1.12, .82, 1., .6)
        rc((6.5, s * _L, 5.2), (7.0, s * _L, 3.0), .82, 1.42, 1., .5)
        rc((-6.2, s * 1.6, 13.3), (-7.6, s * _L, 10.2), 2.9, 1.75, 1., 1.3); rc((-7.6, s * _L, 10.2), (-8.7, s * _L, 8.1), 1.75, 1.08, 1., .7)
        rc((-8.7, s * _L, 8.1), (-7.7, s * _L, 5.2), 1.08, .84, 1., .5); rc((-7.7, s * _L, 5.2), (-7.0, s * _L, 3.0), .84, 1.42, 1., .5)
    rc((-9.0, 0, 15.6), (-10.0, 0, 16.0), 1.0, .62, 1., .8)                                                                       # tail root
    return np.array(c, float)


CONES = _cones()


@njit(cache=True, fastmath=True)
def _rcone(px, py, pz, c):
    ys = c[8]; ax, ay, az = c[0], c[1] / ys, c[2]; bx, by, bz = c[3], c[4] / ys, c[5]; r1, r2 = c[6], c[7]
    py = py / ys
    bax, bay, baz = bx - ax, by - ay, bz - az; l2 = bax * bax + bay * bay + baz * baz; rr = r1 - r2; a2 = l2 - rr * rr; il2 = 1. / l2
    pax, pay, paz = px - ax, py - ay, pz - az
    y = pax * bax + pay * bay + paz * baz; z = y - l2
    qx, qy, qz = pax * l2 - bax * y, pay * l2 - bay * y, paz * l2 - baz * y; x2 = qx * qx + qy * qy + qz * qz
    y2 = y * y * l2; z2 = z * z * l2; k = (1. if rr > 0 else -1. if rr < 0 else 0.) * rr * rr * x2
    if (1. if z > 0 else -1.) * a2 * z2 > k: d = math.sqrt(x2 + z2) * il2 - r2
    elif (1. if y > 0 else -1.) * a2 * y2 < k: d = math.sqrt(x2 + y2) * il2 - r1
    else: d = (math.sqrt(x2 * a2 * il2) + y * rr) * il2 - r1
    return d * (ys if ys < 1 else 1.)


@njit(cache=True, fastmath=True)
def sd_horse(x, y, z, C):
    d = 1e9
    for i in range(C.shape[0]):
        e = _rcone(x, y, z, C[i]); k = C[i, 9]
        if d > 1e8: d = e
        else:
            h = max(k - abs(d - e), 0.) / k; d = min(d, e) - h * h * k * .25
    # hollow between the legs: the belly line is cut clean, hooves flat outside
    return d


@njit(cache=True, parallel=True, fastmath=True)
def _field(xs, ys, zs, C):
    out = np.empty((len(xs), len(ys), len(zs)), np.float32)
    for i in prange(len(xs)):
        for j in range(len(ys)):
            for k in range(len(zs)): out[i, j, k] = sd_horse(xs[i], ys[j], zs[k], C)
    return out


@njit(cache=True, parallel=True, fastmath=True)
def _grad(P, C, e):
    N = np.empty_like(P)
    for i in prange(len(P)):
        x, y, z = P[i]
        gx = sd_horse(x + e, y, z, C) - sd_horse(x - e, y, z, C); gy = sd_horse(x, y + e, z, C) - sd_horse(x, y - e, z, C)
        gz = sd_horse(x, y, z + e, C) - sd_horse(x, y, z - e, C); n = math.sqrt(gx * gx + gy * gy + gz * gz) + 1e-12
        N[i, 0], N[i, 1], N[i, 2] = gx / n, gy / n, gz / n
    return N


def surface_nets(D, o, h):
    """iso-surface 0 of the sampled field D (nx, ny, nz) -> vertices, triangles"""
    nx, ny, nz = D.shape; s = D < 0
    c = np.stack([D[i:nx - 1 + i, j:ny - 1 + j, k:nz - 1 + k] for i in (0, 1) for j in (0, 1) for k in (0, 1)], -1)
    ins = c < 0; act = ins.any(-1) & ~ins.all(-1); idx = np.full(act.shape, -1, np.int64); A = np.argwhere(act); idx[act] = np.arange(len(A)); c = c[act]
    cor = np.array([(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)], float)
    acc = np.zeros((len(A), 3)); cnt = np.zeros(len(A))
    for a in range(8):
        for b in range(a + 1, 8):
            if np.abs(cor[a] - cor[b]).sum() != 1: continue
            m = (c[:, a] < 0) != (c[:, b] < 0); t = c[m, a] / (c[m, a] - c[m, b]); acc[m] += cor[a] + (cor[b] - cor[a]) * t[:, None]; cnt[m] += 1
    V = (A + acc / cnt[:, None]) * h + np.asarray(o, float); T = []
    for ax in range(3):
        u, w = (ax + 1) % 3, (ax + 2) % 3
        sl = [slice(None)] * 3; sl[ax] = slice(0, -1); sh = [slice(None)] * 3; sh[ax] = slice(1, None)
        cr = s[tuple(sl)] != s[tuple(sh)]; E_ = np.argwhere(cr); E_ = E_[(E_[:, u] > 0) & (E_[:, w] > 0)]
        E_ = E_[(E_[:, u] < D.shape[u] - 1) & (E_[:, w] < D.shape[w] - 1)]
        inside = s[tuple(E_.T)]
        def q(du, dw):
            z = E_.copy(); z[:, u] -= du; z[:, w] -= dw; return idx[tuple(z.T)]
        a, b, c_, d = q(1, 1), q(0, 1), q(0, 0), q(1, 0)
        f = np.where(inside[:, None], np.c_[a, b, c_, d], np.c_[a, d, c_, b]); T += [f[:, [0, 1, 2]], f[:, [0, 2, 3]]]
    return V, np.vstack(T).astype(np.int32)


def _wheel():
    """a disc wheel turned on a lathe: rim bevel, slightly sunk face, raised hub, the peg of the axle; axis = y, centre 0"""
    prof = np.array([(0, .98), (.40, .98), (.46, .92), (.46, .62), (1.02, .62), (1.12, .52), (1.12, .34), (2.35, .34), (2.52, .52), (2.86, .52), (3.0, .36), (3.0, -.36), (2.86, -.52), (0., -.52)])
    q = []
    for a, b in zip(prof[:-1], prof[1:]): q += [a + (b - a) * t for t in np.linspace(0, 1, 4)[:-1]] + [b - (b - a) * 1e-3]
    q = np.array(q); n = 84; th = np.linspace(0, 2 * math.pi, n + 1)[:-1]
    P = np.stack([q[:, 0:1] * np.cos(th), np.repeat(q[:, 1:2], n, 1), q[:, 0:1] * np.sin(th)], -1); m = len(q)
    i = np.arange(m * n).reshape(m, n); j = np.roll(i, -1, 1)
    F = np.vstack([np.c_[i[:-1].ravel(), i[1:].ravel(), j[1:].ravel()], np.c_[i[:-1].ravel(), j[1:].ravel(), j[:-1].ravel()]]).astype(np.int32)
    d = np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; nr, ny = -d[:, 1], d[:, 0]                # outward normal of the profile (traversed outside-in)
    N = np.stack([-nr[:, None] * -np.cos(th), np.repeat(-ny[:, None] * -1, n, 1), nr[:, None] * np.sin(th)], -1)
    N = np.stack([nr[:, None] * np.cos(th), np.repeat(ny[:, None], n, 1), nr[:, None] * np.sin(th)], -1)
    return P.reshape(-1, 3), F, N.reshape(-1, 3)


def mesh():
    """cached: horse P, F, N (cm) and one wheel"""
    def make():
        h = .15; xs = np.arange(-11.8, 17.8, h); ys = np.arange(-4.9, 4.95, h); zs = np.arange(1.0, 29.8, h)
        D = _field(xs, ys, zs, CONES); V, F = surface_nets(D, (xs[0], ys[0], zs[0]), h); N = _grad(V, CONES, .06)
        w, wf, wn = _wheel(); return dict(P=V.astype(f32), F=F, N=N.astype(f32), wP=w.astype(f32), wF=wf, wN=wn.astype(f32))
    return R.cached32('at_mesh', make)


# ------------------------------------------------------------------ string: mane, forelock, tail, the peg for the cord
def _surf(p, r):
    """push a point to distance r outside the carved surface"""
    p = np.array(p, float)
    for _ in range(4):
        n = _grad(p[None], CONES, .05)[0]; p = p + n * (r - sd_horse(p[0], p[1], p[2], CONES))
    return p, n


def _strand(p0, g, side, L, r, lift, seed):
    rr = np.random.default_rng(seed); p, n = _surf(p0, r * .7); out = [p]; w = np.array([side[0], side[1], side[2]], float); g = np.array(g, float); k = 16; st = L / k
    for i in range(k):
        t = i / k; d = w * math.exp(-t * 3.2) + g * (1 - math.exp(-t * 4)) + [.10 * math.sin(seed * 1.7 + 5 * t), 0, 0]
        d = d - n * np.dot(d, n); d /= np.linalg.norm(d) + 1e-9; p, n = _surf(out[-1] + d * st, r * .8 + lift * t * t); out.append(p)
    return np.array(out)


def strings():
    """-> list of (centre line (n, 3), radius (n,), kind) in cm; kind 0 mane, 1 forelock, 2 tail"""
    r = np.random.default_rng(5); out = []
    ax = np.array([(4.2, 0, 15.2), (5.9, 0, 17.2), (8.4, 0, 20.4), (10.4, 0, 23.6)], float); nn = 19
    for i in range(nn):
        t = (i + r.uniform(-.2, .2)) / (nn - 1) * .97; q = np.clip(t, 0, 1) * 3; j = min(2, int(q)); a = ax[j] + (ax[j + 1] - ax[j]) * (q - j)
        p = a.copy()
        while sd_horse(p[0], p[1], p[2], CONES) < 0: p = p + np.array([-.80, 0, .60]) * .08
        L = r.uniform(4.2, 5.6) * (1 - .30 * abs(t - .45)); c = _strand(p, (-.25 + r.uniform(-.12, .12), .25, -1.), (-.05, 1., .1), L, .36, r.uniform(.0, .5) ** 2 * 1.6, 100 + i)
        s = np.linspace(0, 1, len(c)); out.append((c, .37 * (1 - .55 * s ** 2.5), 0))
        if i % 2 == 0:
            c = _strand(p, (-.45, -.25, -1.), (-.35, -1., .5), L * .8, .34, r.uniform(.3, .8), 200 + i); out.append((c, .34 * (1 - .6 * np.linspace(0, 1, len(c)) ** 2), 0))
    for i in range(5):
        p = np.array([10.9, (i - 2) * .32, 25.4]); 
        while sd_horse(p[0], p[1], p[2], CONES) < 0: p = p + np.array([.45, 0, .89]) * .08
        c = _strand(p, (.62, (i - 2) * .12, -.8), (.8, (i - 2) * .15, .1), r.uniform(2.4, 3.5), .28, r.uniform(0, .4), 300 + i); out.append((c, .28 * (1 - .6 * np.linspace(0, 1, len(c)) ** 2), 1))
    from motor.karakter import cr3
    for i in range(13):
        a = i / 13. * 6.28; o = np.array([0, math.cos(a), math.sin(a)]) * (.42 if i else 0.); sp = r.uniform(.7, 1.3)
        q = np.array([(-9.6, 0, 15.9), (-10.9, 0, 16.5), (-12.4, 0, 15.6), (-13.5, 0, 12.6), (-13.7 - r.uniform(-.6, .7), 0, 9.4 + r.uniform(-.5, .5)), (-13.0 - r.uniform(-.9, 1.3), 0, 6.6 + r.uniform(-.6, 1.6))])
        q = q + o[None] * np.array([.6, .75, 1.5, 2.2, 2.4, 2.9 * sp])[:, None]; c = cr3(q, 6); s = np.linspace(0, 1, len(c)); out.append((c, .33 * (1 - .55 * s ** 3), 2))
    return out


PEG = (9.75, 0., 13.35)                                      # the cord's peg on the breast


def string_mesh():
    parts = []
    for i, (c, r, k) in enumerate(strings()):
        P, F, N, s = R.tube(c, r, 7); parts.append((P, F, N, np.c_[np.full(len(P), k), s, np.full(len(P), i), np.tile(np.arange(7) / 7., len(c))]))
    P, F, N, A = R.merge(parts); return P, F, N, A


# ------------------------------------------------------------------ drawing (per pixel, object space, cm)
@njit(cache=True, parallel=True, fastmath=True)
def _facets(X, V0, cand, SP, SN, N, mix, out, edge):
    """nearest carving plane of every pixel: shading normal leans on the normal of its cut; edge = distance to the next cut"""
    for q in prange(len(X)):
        c = cand[V0[q]]; b1 = 1e9; b2 = 1e9; i1 = 0
        for a in range(len(c)):
            s = c[a]; d = (X[q, 0] - SP[s, 0]) ** 2 * .55 + (X[q, 1] - SP[s, 1]) ** 2 + (X[q, 2] - SP[s, 2]) ** 2
            if d < b1: b2 = b1; b1 = d; i1 = s
            elif d < b2: b2 = d
        nx = N[q, 0] * (1 - mix) + SN[i1, 0] * mix; ny = N[q, 1] * (1 - mix) + SN[i1, 1] * mix; nz = N[q, 2] * (1 - mix) + SN[i1, 2] * mix
        n = math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-9; out[q, 0], out[q, 1], out[q, 2] = nx / n, ny / n, nz / n; edge[q] = math.sqrt(b2) - math.sqrt(b1)


def carve(P, N, gap=1.55, seed=4):
    """cut centres spread over the surface (gap cm apart), their normals and the 8 nearest ones of every vertex"""
    from scipy.spatial import cKDTree
    r = np.random.default_rng(seed); o = r.permutation(len(P)); keep = []; T = None; pts = P[o] * [.74, 1, 1]
    occ = np.zeros(len(P), bool); tr = cKDTree(pts)
    for i in range(len(pts)):
        if occ[i]: continue
        keep.append(i); g = gap * (.75 + .6 * r.random()) * (.55 if P[o[i], 2] > 18.5 or P[o[i], 2] < 9 else 1.); occ[tr.query_ball_point(pts[i], g)] = True
    SP, SN = P[o][keep], N[o][keep]; _, c = cKDTree(SP * [.74, 1, 1]).query(P * [.74, 1, 1], k=8); return SP.astype(f32), SN.astype(f32), c.astype(np.int32)


def _seg(x, z, a, b):
    """distance to segment a-b in the side plane and the parameter along it"""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; t = ((x - a[0]) * d[0] + (z - a[1]) * d[1]) / (d @ d); tc = np.clip(t, 0, 1)
    return np.hypot(x - a[0] - d[0] * tc, z - a[1] - d[1] * tc), t


MADDER, INDIGO, OCHRE, CHALK = rgb('#a03626'), rgb('#46506e'), rgb('#d9a441'), rgb('#ead9b4')


def paint_body(X, edge):
    """albedo of the carved body at object points X (n, 3): wood with grain, faded painted harness, eye, the burnt haunch -> rgb, char 0..1, ember 0..1"""
    x, y, z = X[:, 0], X[:, 1], X[:, 2]; ay = np.abs(y); n = len(x)
    big = R.n3(X, (.16, .5, .5), 3); wr = R.n3(X, (.10, .45, .45), 9); fin = R.n3(X, (.8, 2.6, 2.6), 5)
    col = rgb('#c98f56') * (1 + .16 * (big[:, None] - .5)); col = col.astype(f32)
    # year rings of the block the horse was cut from: long lines along the barrel, ovals where the cut runs through them
    ring = np.sqrt((y + 7.5) ** 2 + (z - 6.5 - .10 * x) ** 2) + 1.1 * wr + .25 * fin; fr = np.mod(ring / .82, 1.); g = smooth(.095, .03, np.minimum(fr, 1 - fr)) * smooth(.30, .50, R.n3(X, (.14, .8, .8), 12))
    col *= (1 - .34 * g)[:, None]; col *= (1 + .10 * (np.mod(np.floor(ring / .82), 2.) - .5))[:, None]
    # paint: worn off along the knife edges and in patches
    wear = smooth(.30, .46, R.n3(X, (.45, 1.1, 1.1), 21) + .30 * np.clip(edge / .5, 0, 1) - .10)
    def lay(m, c, op=.92):
        a = (np.clip(m, 0, 1) * wear * op)[:, None]; col[:] = col * (1 - a) + rgb(c) * a if isinstance(c, str) else col * (1 - a) + c * a
    E = lambda d, w=.07: smooth(w, -w, d)                                           # crisp painted edge (cm)
    # saddle cloth: indigo field, madder border, a row of ochre teeth like the border of the veil
    sx, zb = np.abs(x + .3), 12.4; dcl = np.maximum(sx - 3.5, zb - z); trunk = E(np.maximum(np.maximum(sx - 4.6, 10.5 - z), z - 19.2))
    lay(E(dcl) * trunk, INDIGO); lay(E(np.abs(dcl + .42) - .42) * trunk * (z > 9), MADDER)
    teeth = np.maximum(zb + .95 + 1.05 * (1 - 2 * np.abs(np.mod((x + .3) / 1.05, 1.) - .5)) - z, 0)
    lay(((z < zb + .98 + 1.0 * (1 - 2 * np.abs(np.mod((x + .3) / 1.0, 1.) - .5))) & (z > zb + .98) & (sx < 2.6)).astype(f32), OCHRE)
    lay(E(np.maximum(np.abs(np.abs(x + .3) - 0) - .42, z - zb)) * E(9.6 - z), MADDER)                                                # girth
    # breast band and neck strap with chalk dots
    tn = ((x - 5.2) * .52 + (z - 15.0) * .854); lay(E(np.abs(tn - 1.55 + .10 * (x - 6)) - .46) * (z > 13.2) * (x > 1.5), MADDER)
    an = np.mod((z - x * .55) / 1.05, 1.) - .5; lay(E(np.hypot(an * 1.05, tn - 1.55 + .10 * (x - 6)) - .20) * (z > 13.2) * (x > 1.5), CHALK)
    # head: axis poll -> muzzle; headstall, noseband, cheek strap
    hx, hz = 4.7, -4.8; hl = math.hypot(hx, hz); s = ((x - 11.0) * hx + (z - 24.2) * hz) / hl; c = ((x - 11.0) * -hz + (z - 24.2) * hx) / hl; head = (x + .35 * (z - 22) > 11.0) | (s > .4) & (x > 11)
    hd = head & (z > 17.5) & (s > .2)
    lay(E(np.abs(s - 4.35) - .30) * hd, MADDER); lay(E(np.abs(s - 1.15 + .1 * c) - .28) * hd, MADDER)
    dd, _ = _seg(x, z, (12.0, 22.7), (14.0, 20.7)); lay(E(dd - .20) * (ay > .45) * hd, MADDER); lay(E(np.hypot(x - 14.0, z - 20.72) - .42) * (ay > .4), OCHRE)
    # eye: chalk almond, dark pupil, painted lash line; nostril and mouth cut with the knife
    ex, ez = 12.95, 23.05; ca, sa = math.cos(-.62), math.sin(-.62); q1 = (x - ex) * ca + (z - ez) * sa; q2 = -(x - ex) * sa + (z - ez) * ca
    al = np.hypot(q1 / .78, (q2 - .10 * (q1 / .78) ** 2) / .44) - 1; side = ay > .35
    k = (E(al, .10) * side)[:, None]; col = col * (1 - k) + CHALK * k; k = (E(np.hypot(q1 + .02, q2) - .33) * side)[:, None]; col = col * (1 - k) + rgb('#24130f') * k
    k = (E(np.abs(al) * .45 - .075) * side * (q2 > -.2))[:, None]; col = col * (1 - k) + rgb('#24130f') * k
    k = (E(np.hypot((x - 16.0) , (z - 19.55) * 1.3) - .24) * (ay > .30))[:, None]; col = col * (1 - k) + rgb('#24130f') * k
    dd, t = _seg(x, z, (16.2, 18.62), (14.55, 19.05)); k = (E(dd - .085) * (ay > .15))[:, None]; col = col * (1 - k) + rgb('#2c1712') * k
    # the burnt haunch
    b = (-x - 7.1) * .30 + (z - 12.) * .070 + .75 * (R.n3(X, (.36, .42, .42), 31) - .5) + .22 * (R.n3(X, (1.3, 1.6, 1.6), 32) - .5) + .10 * np.clip(y, -3, 3)
    sc = smooth(-.42, -.05, b)[:, None]; col = col * (1 - .62 * sc) + rgb('#4a2413') * .55 * sc
    ch = (b > .05).astype(f32); cr = np.abs(np.mod(R.n3(X, (.9, 1.5, 1.5), 41) * 3.2, 1.) - .5); crack = smooth(.07, .02, cr)
    k = ch[:, None]; col = col * (1 - k) + (rgb('#2b1a17') * (1 + .5 * (fin[:, None] - .5)) * (1 - .55 * crack[:, None]) + rgb('#6a5a54') * .22 * (smooth(.62, .7, R.n3(X, (1.1, 2., 2.), 43)))[:, None]) * k
    em = smooth(.05, .012, np.abs(b - .05)) * smooth(.66, .80, R.n3(X, (.9, .9, .9), 51)) * .8 + ch * crack * smooth(.74, .86, R.n3(X, (.7, .7, .7), 52)) * .6
    return col.astype(f32), ch, em.astype(f32)


def paint_wheel(Xw, side):
    """a disc wheel at its own (turning) coordinates: ring grain, madder rim, four painted petals, a split -> rgb"""
    x, z = Xw[:, 0], Xw[:, 2]; r = np.hypot(x, z); a = np.arctan2(z, x); P3 = np.c_[x, z, np.full(len(x), side * 3.)]
    w = R.n3(P3, (.5, .5, 1.), 61); col = np.tile(rgb('#c18a50'), (len(x), 1)).astype(f32) * (1 + .14 * (w[:, None] - .5))
    ring = np.hypot(x - .35, z + .25) + .30 * w; fr = np.mod(ring / .52, 1.); col *= (1 - .30 * smooth(.16, .06, np.minimum(fr, 1 - fr)) * (r < 2.45))[:, None]
    wear = smooth(.20, .34, R.n3(P3, (1.1, 1.1, 1.), 62))
    def lay(m, c): k = (np.clip(m, 0, 1) * wear * .92)[:, None]; col[:] = col * (1 - k) + c * k
    lay(smooth(2.44, 2.52, r), MADDER)
    pet = np.abs(np.mod(a / (math.pi / 2), 1.) - .5) * 2; lay(smooth(.06, -.06, np.hypot((r - 1.75) / .66, (pet) * 1.75 * .785 / .44) - 1), MADDER)
    lay(smooth(.05, -.05, np.hypot(x - 1.75, z) - .24), CHALK)
    k = (smooth(.075, .02, np.abs(z - .10 * np.sin(x * 3.) - .02)) * (x > 1.1))[:, None]; col = col * (1 - k) + rgb('#2c1712') * k
    k = (r < .42)[:, None] * .45; return (col * (1 - k)).astype(f32)
