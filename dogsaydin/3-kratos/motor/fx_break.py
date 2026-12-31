"""fx_break: drawn cumulus smoke and dust (billow -> puffs), bursts, ground skirts, and thrown faceted debris.

Public: billow, puffs, smoke_burst, dust_skirt, debris.
"""
import math

import numpy as np
import cv2

from motor import W, H
from motor.fx_core import h1, R, noise, _S, _Sn, _col, _rot, _scallop, _scallops, _hv, _h2, _h3, _h4
from numba import njit

f32 = np.float32

DUST = dict(lit='#e6dccd', mid='#b7a692', dark='#7c6a62', ink='#3a2e30')
ROCK = dict(lit='#b9a99a', mid='#7d6f6c', dark='#3c3440', ink='#17131a')


# ------------------------------------------------------------------------------------------------------------ billow
def billow(t, x, y, size, seed=0, n=9, rise=.9, spread=1., life=2.0, roll=1.2, drift=0., sub=5):
    """lobes (x, y, r, lobe_seed, rot, erode) of one cumulus billow at age t seconds"""
    if t < 0 or t > life or n <= 0:
        return []
    B = _billow_nb(float(t), float(x), float(y), float(size), int(seed), int(n), float(rise), float(spread), float(life),
                   float(roll), float(drift), int(sub))
    return [(b[0], b[1], b[2], int(b[3]), b[4], b[5]) for b in B.tolist()]


@njit(cache=True)
def _billow_nb(t, x, y, size, seed, n, rise, spread, life, roll, drift, sub):
    q = t / life
    g = 1 - math.exp(-5.04 * q)
    cx = x + drift * t
    cy = y - 1.2 * rise * size * (1 - math.exp(-1.6 * q))
    sh = 1 - .55 * max(0., (q - .45) / .55) ** 1.3
    out = np.empty((n * (1 + max(sub, 0)), 6))
    m = 0
    for i in range(n):
        a = 2.399 * i + _h3(seed, i, 1)
        z = _Sn(_h3(seed, i, 2), .26, .34)
        ro = size * spread * (.12 + .58 * g * (.45 + .7 * _h3(seed, i, 3)) * (1.15 - .45 * z))
        sg = 1. if math.cos(a) >= 0 else -1.
        a2 = a + sg * roll * q * (1 - .3 * z)
        px = cx + 1.15 * ro * math.cos(a2)
        py = cy + .72 * ro * math.sin(a2) - .10 * size * q * z
        r = size * (.12 + .50 * z) * (.35 + .65 * g) * sh
        out[m, 0] = px
        out[m, 1] = py
        out[m, 2] = r
        out[m, 3] = 91 * seed + i
        out[m, 4] = 2.2 * sg * roll * q + i
        out[m, 5] = max(0., (q - .35) / .65)
        m += 1
        if z > .7:
            nc = sub
        elif z > .4 and _h3(seed, i, 12) < .6:
            nc = sub // 2
        else:
            nc = 0
        for j in range(nc):
            ca = a2 + .55 * (j - sub / 2) + 1.5 * sg * roll * q
            out[m, 0] = px + .88 * r * math.cos(ca)
            out[m, 1] = py + .88 * r * math.sin(ca)
            out[m, 2] = r * (.12 + .42 * _h4(seed, i, j, 5) ** 1.6) * sh
            out[m, 3] = 91 * seed + 13 * i + j + 7
            out[m, 4] = 3 * sg * roll * q + j
            out[m, 5] = max(0., (q - .3) / .7)
            m += 1
    key = np.empty(m)
    for k in range(m):
        key[k] = out[k, 1] - .4 * out[k, 2] + 40 * _h2(np.int64(out[k, 3]), 9)
    return out[:m][np.argsort(key, kind='mergesort')]


# ------------------------------------------------------------------------------------------------------------ puffs
def _grow(P, cx, cy, k, dx=0., dy=0.):
    return np.stack([cx + (P[:, 0] - cx) * k + dx, cy + (P[:, 1] - cy) * k + dy], 1)


def _comma(x, y, r, ls, rot, k, sg=-1.):
    """centre line, unit normals and the half-width profile of a comma wisp (sg = turning sense)"""
    ln = r * (1.5 + .9 * k)
    th = .6 * rot + 2 * math.pi * h1(ls, 12)
    v = np.linspace(0., 1., 22)
    phi = th + sg * (1.1 + .5 * k) * (v - .3)
    st = ln / 21.
    dx = np.cos(phi) * st
    dy = .8 * np.sin(phi) * st
    px = x - .5 * math.cos(th) * ln + np.r_[0., np.cumsum(dx[:-1])]
    py = y - .4 * math.sin(th) * ln + np.r_[0., np.cumsum(dy[:-1])]
    C = np.stack([px, py], 1)
    T = np.gradient(C, axis=0)
    T /= np.maximum(np.hypot(T[:, 0], T[:, 1]), 1e-9)[:, None]
    N = np.stack([T[:, 1], -T[:, 0]], 1)
    hw = .46 * r * (1 - k) ** 1.3 + .4
    prof = np.sin(math.pi * v ** .55) ** .9 * (1 + .25 * noise(6 * v, .7 * ls, 0, 1))
    return C, N, hw * np.maximum(prof, 0)


def puffs(cel, P, pal=DUST, light=(-.55, -.83), lw=2.0, seed=0, ink=True, curls=True, lit=.86, group=True, tone=1.0,
          dark=1.0):
    """hand-drawn cumulus from billow lobes: ink contour, one mid mass, one shadow mass, one lit cap, front lobes, curls"""
    lobes = [l for l in P if l[2] >= 2.5]
    if not lobes:
        return cel
    cInk, cMid, cDark, cLit = _col(pal['ink']), _col(pal['mid']), _col(pal['dark']), _col(pal['lit'])
    Lx, Ly = float(light[0]), float(light[1])
    ln_ = math.hypot(Lx, Ly) or 1.
    Lx, Ly = Lx / ln_, Ly / ln_
    A = np.array([l[:3] for l in lobes], float)
    X, Y, Rr = A[:, 0], A[:, 1], A[:, 2]
    S = np.array([l[3] for l in lobes], np.int64)
    ROT = np.array([l[4] for l in lobes], float)
    ER = np.array([l[5] for l in lobes], float)
    wgt = Rr * Rr
    c0x = float((X * wgt).sum() / wgt.sum())
    c0y = float((Y * wgt).sum() / wgt.sum())
    pr = (X - c0x) * Lx + (Y - c0y) * Ly
    E = max(float(np.percentile(np.abs(pr) + .5 * Rr, 92)), 1e-6)
    if group:
        EX = np.clip(.50 * tone + .52 * pr / E + .08 * (_hv(S, 8) - .5), 0, 1)
    else:
        EX = np.full(len(lobes), .6 * tone)
    lv = np.nonzero(ER <= .42)[0]
    bk = np.nonzero(ER > .42)[0]

    if len(lv):
        x, y, r, sd, rot, ex, er = X[lv], Y[lv], Rr[lv], S[lv], ROT[lv], EX[lv], ER[lv]
        outs = _scallops(x, y, r, sd, rot, 6 + np.floor(4 * _hv(sd, 2)), .12)
        if ink:
            k = 1 + lw * (.55 + .5 * _hv(sd, 3)) / np.maximum(r, 8.)
            gx = x[:, None] + (outs[..., 0] - x[:, None]) * k[:, None] - .35 * lw * Lx
            gy = y[:, None] + (outs[..., 1] - y[:, None]) * k[:, None] - .35 * lw * Ly
            cel.fill(list(np.stack([gx, gy], 2)), cInk)
        cel.fill(list(outs), cMid)
        cel.clip(list(outs))
        m = ex < .58 * dark
        if m.any():
            o = r[m] * (.05 + .9 * ex[m])
            cel.fill(list(_scallops(x[m] - Lx * o, y[m] - Ly * o, r[m] * (1.06 - .55 * ex[m]), sd[m] + 1, rot[m] + .4, 6, .15)),
                     cDark)
        m = ex > .44
        if m.any():
            o = r[m] * (.72 - .60 * ex[m])
            cel.fill(list(_scallops(x[m] + Lx * o, y[m] + Ly * o, r[m] * (.34 + .68 * ex[m]) * lit * (1 - .6 * er[m]),
                                    sd[m] + 3, rot[m] + .9, 7, .15)), cLit)
        first = int(math.ceil(.45 * len(lv)))
        aL = math.atan2(Ly, Lx) % (2 * math.pi)
        for q in range(first, len(lv)):
            if r[q] < 13 or h1(int(sd[q]), 4) > .62:
                continue
            O, e = outs[q], ex[q]
            cel.ctx.save()                                   # O lies inside the union, so clip to O alone (cheaper)
            cel.ctx.reset_clip()
            cel.clip(O)
            if e > .24:
                cel.fill(O, cDark if e < .52 else cMid)
            cel.fill(_scallop(x[q] + .34 * r[q] * Lx, y[q] + .34 * r[q] * Ly, r[q] * (.78 + .16 * e), int(sd[q]) + 5,
                              rot[q] + .3, 7, .14), cLit if e > .50 else cMid)
            cel.unclip()
            cel.ctx.restore()
            if ink and e > .30:
                nO = len(O)
                ci = int(round(aL / (2 * math.pi) * nO)) % nO
                hm = max(1, int(round((.14 + .18 * e) * nO)))
                idx = np.arange(ci - hm, ci + hm + 1) % nO
                cel.line(O[idx], .85 * lw, cInk, taper=(.35, .35), press=.5, seed=int(sd[q]) + 17, tremor=.2)
        cel.unclip()
        if curls:
            for q in range(len(lv)):
                if r[q] > 24 and ex[q] > .46 and h1(int(sd[q]), 5) < .35:
                    v = np.linspace(0., 1., 18)
                    an = 1.2 * rot[q] + 2 * math.pi * h1(int(sd[q]), 6) + 3.4 * v
                    rr = r[q] * (.60 - .42 * v)
                    ccx, ccy = x[q] + .15 * r[q] * Lx, y[q] + .15 * r[q] * Ly
                    cel.line(np.stack([ccx + rr * np.cos(an), ccy + rr * np.sin(an)], 1), .8 * lw, cInk, taper=(.3, .5),
                             press=.4, seed=int(sd[q]) + 23)
    for q in bk:
        x, y, r, ls, rot, er, e = X[q], Y[q], Rr[q], int(S[q]), ROT[q], ER[q], EX[q]
        k = (er - .42) / .58
        if h1(ls, 11) > .62 or r < 8:
            rad = .9 * r * (1 - k) ** 1.5
            if rad <= 3.5:
                continue
            O = _scallop(x, y, rad, ls, rot, 6, .16)
            if ink and k < .5:
                cel.fill(_grow(O, x, y, 1 + .6 * lw / rad), cInk)
            cel.fill(O, cMid if e > .4 else cDark)
        else:
            C, N, w = _comma(x, y, r, ls, rot, k)
            if ink and k < .45:
                cel.fill(np.vstack([C + N * (w + .7 * lw)[:, None], (C - N * (.55 * w + .6 * lw)[:, None])[::-1]]), cInk)
            cel.fill(np.vstack([C + N * w[:, None], (C - N * (.55 * w)[:, None])[::-1]]), cMid if e > .32 else cDark)
            if e > .34:
                sgn = 1. if float((N[:, 0] * Lx + N[:, 1] * Ly).mean()) >= 0 else -1.
                ww = w if sgn > 0 else .55 * w
                edge = C + sgn * N * ww[:, None]
                inner = C + sgn * N * (.45 * ww)[:, None]
                cel.fill(np.vstack([edge, inner[::-1]]), cLit)
    return cel


# ------------------------------------------------------------------------------------------------------------ bursts
def _tq(f, step, t0):
    return math.floor(f / step) * step / 24. - t0


def smoke_burst(cel, f, cx, cy, size, seed=0, n=8, ang=(-math.pi, 0.), speed=420., life=1.8, pal=DUST, light=(-.55, -.83),
                step=2, lw=2.0, ground=False, squash=.55, lobes=8, drag=2.6, rise=.5, t0=0.):
    """a drawn cumulus explosion on twos: billows thrown out on a fan, decelerating.  t0 = start in SECONDS (frame / 24)"""
    t = _tq(f, step, t0)
    if t < 0:
        return cel
    items = []
    for i in range(n):
        a = ang[0] + (ang[1] - ang[0]) * (i + .5 + .6 * (h1(seed, i, 1) - .5)) / n
        z = _S(h1(seed, i, 2), .35, .40)
        d = speed * (.35 + .8 * h1(seed, i, 3)) * (1 - math.exp(-drag * t)) / drag
        x = cx + d * math.cos(a)
        y = cy + d * math.sin(a) * (squash if ground else 1.)
        items.append((math.sin(a), x, y, size * (.35 + .75 * z), 7 * seed + i, life * (.7 + .5 * h1(seed, i, 4))))
    items.sort(key=lambda q: q[0])
    for _, x, y, sz, sd, lf in items:
        puffs(cel, billow(t, x, y, sz, sd, lobes, rise, 1., lf), pal, light, lw, sd)
    return cel


def dust_skirt(cel, f, cx, cy, rx, ry, size, seed=0, n=16, pal=DUST, life=1.1, step=2, lw=1.8, light=(-.55, -.83), grow=1.0,
               front=True, back=True, t0=0.):
    """a ring of ground dust running outward round an ellipse, on twos.  t0 = start in SECONDS (frame / 24)"""
    t = _tq(f, step, t0)
    if t < 0 or t > life:
        return cel
    e = 1 - math.exp(-4.5 * t)
    items = []
    for i in range(n):
        a = 2 * math.pi * (i + .8 * h1(seed, i, 1)) / n
        s = math.sin(a)
        if (s < 0 and not back) or (s >= 0 and not front):
            continue
        k = (.25 + .85 * e) * grow * (.85 + .3 * h1(seed, i, 2))
        z = _S(h1(seed, i, 3), .30, .45)
        sd = 11 * seed + i
        items.append((s, cx + rx * k * math.cos(a), cy + ry * k * s, size * (1 + .45 * s) * (.4 + .7 * z), sd))
    items.sort(key=lambda q: q[0])
    for s, x, y, sz, sd in items:
        puffs(cel, billow(t, x, y, sz, sd, 5, .55, .9, life * (.8 + .4 * h1(sd, 1)), sub=3), pal, light, lw, sd)
    return cel


# ------------------------------------------------------------------------------------------------------------ debris
_MESH = {}


def _mesh(ms, kind):
    """convex chunk: vertices (n, 3) and planar facets [(vertex index array, unit outward normal)]"""
    key = (ms % 24, kind)
    if key in _MESH:
        return _MESH[key]
    from scipy.spatial import ConvexHull
    g = R(ms % 24, 17)
    if kind == 'cube':
        hx, hy, hz = .6, .6 * g.uniform(.7, 1.1), .6 * g.uniform(.6, 1.1)
        V = np.array([[sx * hx, sy * hy, sz * hz] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)], float)
        dec = 2
    elif kind == 'slab':
        a = np.sort(g.uniform(0, 2 * math.pi, 6))
        rr = g.uniform(.75, 1.1, 6)
        top = np.stack([1.1 * rr * np.cos(a), .9 * rr * np.sin(a), np.full(6, .16)], 1)
        bot = top * [.92, .92, -1.]
        V = np.vstack([top, bot])
        dec = 1
    else:
        D = g.normal(size=(17, 3))
        D /= np.linalg.norm(D, axis=1)[:, None]
        D *= g.uniform(.62, 1.10, 17)[:, None]
        D *= np.array([1.25, .85, .95]) * g.uniform(.75, 1.15, 3)
        V = D
        dec = 1
    hull = ConvexHull(V)
    groups = {}
    for simp, eq in zip(hull.simplices, hull.equations):
        nk = tuple(np.round(eq[:3], dec))
        gset = groups.setdefault(nk, [set(), np.zeros(3)])
        gset[0].update(int(v) for v in simp)
        gset[1] += eq[:3]
    facets = []
    for nk, (vs, nsum) in groups.items():
        nn = nsum / (np.linalg.norm(nsum) or 1.)
        facets.append((np.array(sorted(vs)), nn))
    _MESH[key] = (V, facets)
    return _MESH[key]


def _hull2(P):
    h = cv2.convexHull(np.asarray(P, np.float32).reshape(-1, 1, 2))
    return h.reshape(-1, 2).astype(np.float64)


def _chunk(cel, x, y, s, rx, ry, rz, light, pal, lw, ms, kind='rock'):
    """a faceted 3-D chunk: mid silhouette, lit / mid / dark facets, ridge ticks, cracks, inked silhouette"""
    V, facets = _mesh(ms, kind)
    M = _rot(rx, ry, rz)
    Vr = V @ M.T
    k = s / (1 - .125 * Vr[:, 2])
    P2 = np.stack([x + Vr[:, 0] * k, y + Vr[:, 1] * k], 1)
    sil = _hull2(P2)
    cLit, cMid, cDark, cInk = _col(pal['lit']), _col(pal['mid']), _col(pal['dark']), _col(pal['ink'])
    cel.fill(sil, cMid)
    vis = []
    for fi, (idx, nn) in enumerate(facets):
        nr = M @ nn
        if nr[2] > .02:
            vis.append((float(Vr[idx, 2].mean()), fi, idx, nr))
    vis.sort(key=lambda q: q[0])
    polys = []
    for _, fi, idx, nr in vis:
        if len(idx) < 3:
            continue
        Pf = _hull2(P2[idx])
        if len(Pf) < 3:
            continue
        sh = float(nr @ light)
        cel.fill(Pf, cLit if sh > .42 else (cMid if sh > -.05 else cDark))
        polys.append((fi, Pf))
    if s > 7:
        if s > 14:
            for fi, Pf in polys:
                m = len(Pf)
                for e in range(m):
                    a, b = Pf[e], Pf[(e + 1) % m]
                    if h1(ms, fi, int(a[0])) < .12:
                        cel.line(np.stack([a, b]), .5 * lw, cInk, taper=(.1, .6), seed=ms + 13 * fi + e)
        if s > 30:
            for fi, Pf in polys:
                if h1(ms, fi, 77) < .33:
                    a = Pf[0]
                    cen = Pf.mean(0)
                    end = a + .8 * (cen - a)
                    d = end - a
                    nrm = np.array([-d[1], d[0]])
                    mid = a + .5 * d + nrm * (h1(ms, fi, 78) - .5) * .35
                    cel.line(np.stack([a, mid, end]), .45 * lw, cInk, taper=(.1, .5), seed=ms + 7 * fi)
        from motor.kit import outline
        outline(cel, sil, lw, cInk, ms, press=.4, tremor=.15)
    return cel


def debris(cel, f, origin, n=30, seed=0, speed=(260, 1100), ang=(-math.pi, 0.), size=(5, 60), grav=1500., step=2, pal=ROCK,
           kind='rock', spin=7., spread=(30, 10), light=(-.5, -.75, .45), floor=None, drag=.5, trails=True, t0=0., lw=2.2,
           streak='#cfc4b8', cubes=0.):
    """thrown faceted chunks (few big, many small), ballistic with drag, tumbling, on twos.  t0 = start in SECONDS (frame / 24)"""
    t = _tq(f, step, t0)
    if t < 0:
        return cel
    Lv = np.asarray(light, float)
    Lv = Lv / (np.linalg.norm(Lv) or 1.)
    D = (1 - math.exp(-drag * t)) / drag if drag else t
    ed = math.exp(-drag * t) if drag else 1.
    ox, oy = origin
    items = []
    for i in range(n):
        u = [h1(seed, i, q) for q in range(10)]
        z = _S(u[1], .12, .30)
        a = ang[0] + (ang[1] - ang[0]) * u[2]
        v = (speed[0] + (speed[1] - speed[0]) * u[3]) * (1.25 - .45 * z)
        x = ox + 2 * (u[4] - .5) * spread[0] + v * math.cos(a) * D
        y = oy + 2 * (u[5] - .5) * spread[1] + v * math.sin(a) * D + .5 * grav * t * t
        s = size[0] + (size[1] - size[0]) * z * z
        if floor is not None and y > floor - .4 * s:
            y = floor - .4 * s - abs(math.sin(9 * t + i)) * .5 * s * math.exp(-3 * t)
        if not (-200 <= x <= W + 200 and -300 <= y <= H + 200):
            continue
        w = spin * (.3 + 1.2 * u[6]) * (1.3 - z)
        rot = (2 * w * t * (u[7] - .5) + i, w * t + 2.1 * i, w * t * (u[8] - .5) + .7 * i)
        vel = (v * math.cos(a) * ed, v * math.sin(a) * ed + grav * t)
        items.append((z, i, x, y, s, rot, vel, 'cube' if u[9] < cubes else kind))
    items.sort(key=lambda q: q[0])
    for z, i, x, y, s, rot, vel, kd in items:
        sp = math.hypot(*vel)
        if trails and sp > 350 and s < size[1] / 2:
            dx, dy = vel[0] / sp, vel[1] / sp
            bl = min(.05 * sp, 110.)
            cel.fill(np.array([[x - .5 * s * dy, y + .5 * s * dx], [x + .5 * s * dy, y - .5 * s * dx],
                               [x - dx * bl, y - dy * bl]]), streak, .45)
        _chunk(cel, x, y, s, rot[0], rot[1], rot[2], Lv, pal, lw if s > 12 else .6 * lw, 7 * seed + i, kd)
    return cel
