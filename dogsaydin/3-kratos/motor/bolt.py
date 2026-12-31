"""bolt: a white-violet lightning bolt with branches (zigzag tree, mitred ribbons, polygon glow).

Public: storm.
"""
import math

import numpy as np

from motor import W, H
from motor.ink import Cel
from motor.fx_core import FX, R, h1, glow_poly, _col

f32 = np.float32


def _zigzag(p0, p1, seed, jag, n):
    """a few big angular zigzags from p0 to p1, each side broken again by one refinement pass"""
    g = R(seed, 5)
    p0 = np.asarray(p0, float)
    p1 = np.asarray(p1, float)
    ch = p1 - p0
    L = math.hypot(*ch)
    if L < 1e-6:
        return np.stack([p0, p1]), L
    nrm = np.array([-ch[1], ch[0]]) / L
    m = max(1, int(n))
    fr = np.sort(np.clip((np.arange(1, m) + g.uniform(-.36, .36, m - 1)) / m, .03, .97))
    sg = np.where(np.arange(m - 1) % 2 == 0, -1., 1.)
    sg = np.where(g.random(m - 1) < .25, sg * -.4, sg)
    off = L * jag * sg * g.uniform(.25, 1., m - 1) * (1 - .25 * np.abs(2 * fr - 1))
    pts = np.vstack([p0[None], p0 + fr[:, None] * ch + off[:, None] * nrm, p1[None]])
    out = [pts[0]]
    for a, b in zip(pts[:-1], pts[1:]):
        d = b - a
        sl = math.hypot(*d)
        if sl > 1e-9:
            q = a + d * g.uniform(.3, .7) + np.array([-d[1], d[0]]) / sl * g.normal(0, .13) * sl
            out.append(q)
        out.append(b)
    return np.array(out), L


def _tree(p0, p1, wd, seed, jag, n, kids, depth, out):
    path, L = _zigzag(p0, p1, seed, jag, n)
    m = len(path)
    gw = R(seed, 9)
    v = np.arange(m) / max(1, m - 1)
    w = wd * (.55 + .65 * gw.random(m)) * np.minimum(1, .25 + 5 * v) * (1 - .62 * v)
    w[-1] = 0.
    out.append((path, w, depth))
    if kids > 0 and m >= 4:
        gb = R(seed, 11)
        ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
        for i in range(kids):
            k = int(gb.integers(1, m - 2))
            sd = 1. if gb.random() < .5 else -1.
            dr = ang + sd * gb.uniform(.35, 1.) * .75
            ln = L * gb.uniform(.14, .42) * (1 - .5 * v[k])
            q0 = path[k]
            q1 = q0 + ln * np.array([math.cos(dr), math.sin(dr)])
            _tree(q0, q1, max(1., .62 * w[k]), 13 * seed + i + 1, 1.15 * jag, max(3, int(.6 * n)),
                  max(1, kids // 2) if depth == 0 else 0, depth + 1, out)
    return out


def _cut(P, w, frac):
    """keep the first `frac` of the polyline's arc length; the cut end gets width 0"""
    if frac >= 1:
        return P, w
    d = np.r_[0., np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    s = frac * d[-1]
    k = int(np.searchsorted(d, s, side='right'))
    if k <= 0:
        return P[:1], w[:1]
    if k >= len(P):
        return P, w
    f = (s - d[k - 1]) / max(d[k] - d[k - 1], 1e-9)
    e = P[k - 1] + (P[k] - P[k - 1]) * f
    return np.vstack([P[:k], e[None]]), np.r_[w[:k], 0.]


def _length(P):
    return float(np.hypot(*np.diff(P, axis=0).T).sum()) if len(P) > 1 else 0.


def _mitre(P, w, grow):
    """mitred ribbon round a polyline with per-vertex widths; ends extended by 1.5 / 2.2 grow"""
    P = np.array(P, float)
    n = len(P)
    seg = np.diff(P, axis=0)
    sl = np.maximum(np.hypot(seg[:, 0], seg[:, 1]), 1e-9)
    dr = seg / sl[:, None]
    sn = np.stack([-dr[:, 1], dr[:, 0]], 1)
    N = np.empty((n, 2))
    N[0], N[-1] = sn[0], sn[-1]
    if n > 2:
        N[1:-1] = sn[:-1] + sn[1:]
    nl = np.hypot(N[:, 0], N[:, 1])
    N = np.where(nl[:, None] > 1e-9, N / np.maximum(nl, 1e-9)[:, None], np.r_[sn, sn[-1:]])
    cs = np.ones(n)
    if n > 2:
        cs[1:-1] = (N[1:-1] * sn[1:]).sum(1)
    mf = 1. / np.clip(cs, .42, 1.)
    hw = np.where(w > 0, w * .5 + grow, .15 * grow) * mf
    P[0] -= dr[0] * 1.5 * grow
    P[-1] += dr[-1] * 2.2 * grow
    left = P + N * hw[:, None]
    right = P - N * hw[:, None]
    return np.vstack([left, right[::-1]])


def storm(f, p0, p1, w=13., seed=0, t0=0, life=6, kids=7, jag=.15, n=9, amt=1.0, rim='#8f86ff', run=1):
    """lightning from p0 to p1 with branches -> FX(rgba, light) or None outside its life.  t0, life, run = FRAMES (fx_break counts t0 in seconds)"""
    a = f - t0
    if a < 0 or a >= life:
        return None
    dt = min(1., (a + 1) / run)
    fr = min(.85, max(0., (a - life + 3) / 3.))
    tree = _tree(np.asarray(p0, float), np.asarray(p1, float), w * (1.2 if a < 1 else .8), seed, jag, n, kids, 0, [])
    pieces = []
    for pi, (P, wd, depth) in enumerate(tree):
        if dt < 1:
            P, wd = _cut(P, wd, dt if depth == 0 else max(0., 1.5 * dt - .5))
        if len(P) < 2 or _length(P) < 4:
            continue
        if fr > 0:
            v = 0
            m = len(P)
            while v < m - 1:
                rl = 1 + int(3 * h1(seed, pi, v))
                e = min(m - 1, v + rl)
                if h1(seed, pi, v, 3) > fr:
                    q = P[v:e + 1]
                    ww = wd[v:e + 1] * (1 - .5 * fr)
                    ww[0] *= .2
                    ww[-1] = 0.
                    if len(q) >= 2 and _length(q) >= 1:
                        pieces.append((q, ww))
                v = e
        else:
            pieces.append((P, wd))
    if not pieces:
        return FX(np.zeros((H, W, 4), f32), np.zeros((H, W, 3), f32))
    outer = [_mitre(P, wd, 3.6 * min(1., float(wd.max()) / 8.)) for P, wd in pieces]
    allp = np.vstack(outer)
    x0 = max(0, int(math.floor(allp[:, 0].min())) - 3)
    y0 = max(0, int(math.floor(allp[:, 1].min())) - 3)
    x1 = min(W, int(math.ceil(allp[:, 0].max())) + 4)
    y1 = min(H, int(math.ceil(allp[:, 1].max())) + 4)
    if x1 > x0 and y1 > y0:
        C = Cel(x1 - x0, y1 - y0, x0, y0)
        rc = _col(rim)
        for O in outer:
            C.fill(O, rc)
        for P, wd in pieces:
            C.fill(_mitre(P, wd * .85, 0.), '#ffffff')
        lay = C.layer()
    else:
        lay = np.zeros((H, W, 4), f32)
    light = glow_poly([_mitre(P, wd, 3.) for P, wd in pieces], rim, (14, 90), (.7, .9), amt * (1.2 if a < 2 else .6))
    return FX(lay, light)
