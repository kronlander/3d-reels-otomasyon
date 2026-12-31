"""k13 barbarian king: a small distance-field sculptor (his arm, hammer, head, helm and horns are sculpted, then cel-shaded).

Same idea and the same hit loop as motor/el3b's hand tracer (whose primitive rows it accepts), with what a helmet and a hammer need:
planes that cut a group, elliptic rings, bevelled boxes.  Parts carry a group (hard edge between groups, soft melt inside one) and a
label (which piece of the drawing this is: material, ink edges).

    T = Table(); T.cone(...); T.ellip(...); ...; g = trace(T.arrays(gk, gb), cam, clip)   -> el3b.GBuf (mask, t, grp, lab, N, P, ao)"""
import math
import numpy as np
import cv2
from numba import njit, prange
from motor import el3b as E

f32 = np.float32
unit = E.unit


class Table:
    NP = 24

    def __init__(self, rows=None):
        self.rows, self.ty, self.grp, self.lab, self.k, self.op, self.bc, self.br = [], [], [], [], [], [], [], []

    def take(self, T, relabel=lambda g, l: l):
        """append another table's rows (motor.el3b._Table)"""
        self.rows += list(T.rows); self.ty += list(T.ty); self.grp += list(T.grp); self.lab += [relabel(g, l) for g, l in zip(T.grp, T.lab)]
        self.k += list(T.k); self.op += list(T.op); self.bc += list(T.bc); self.br += list(T.br)

    def _push(self, q, ty, grp, lab, k, op, bc, br):
        self.rows.append(q); self.ty.append(ty); self.grp.append(grp); self.lab.append(int(lab)); self.k.append(k); self.op.append(op)
        self.bc.append(np.asarray(bc, float)); self.br.append(float(br))

    def cone(self, a, b, r1, r2, grp, lab, k=0., op=0):
        q = np.zeros(self.NP); a = np.asarray(a, float); b = np.asarray(b, float); L = max(np.linalg.norm(b - a), 1e-4)
        q[0:3] = a; q[3:6] = (b - a) / L; q[6] = r1; q[7] = max(min(r2, r1 + L * .98), r1 - L * .98); q[17] = L
        self._push(q, 0, grp, lab, k, op, (a + b) / 2, L / 2 + max(r1, r2))

    def path(self, P, R, grp, lab, k=0.):
        """a tapered tube along the points P with radii R (chain of round cones)"""
        for a, b, r1, r2 in zip(P[:-1], P[1:], R[:-1], R[1:]): self.cone(a, b, r1, r2, grp, lab, k)

    def ellip(self, c, R, r, grp, lab, k=0., op=0):
        q = np.zeros(self.NP); q[0:3] = c; q[8:17] = np.asarray(R, float).T.ravel(); q[18:21] = r
        self._push(q, 1, grp, lab, k, op, c, max(r))

    def slab(self, c, R, hx0, hx1, hy, hz, rr, grp, lab, k=0., op=0, skew=0.):
        """rounded box: half sizes hx0 (at -hy) .. hx1 (at +hy), hy, hz, corner radius rr"""
        q = np.zeros(self.NP); q[0:3] = c; q[8:17] = np.asarray(R, float).T.ravel()
        q[18], q[19], q[20], q[21], q[22], q[23] = hx0, hx1, hy, hz, rr, skew
        self._push(q, 2, grp, lab, k, op, c, math.sqrt(max(hx0, hx1) ** 2 + hy ** 2 + hz ** 2) + rr + abs(skew) * hy)

    def econe(self, a, R, L, r1, r2, sq, grp, lab, k=0., op=0, cut=False):
        q = np.zeros(self.NP); q[0:3] = a; q[8:17] = np.asarray(R, float).T.ravel(); q[6], q[7], q[17], q[21] = r1, r2, L, sq
        q[22] = 1. if cut else 0.
        self._push(q, 3, grp, lab, k, op, np.asarray(a) + np.asarray(R)[:, 1] * L / 2, L / 2 + max(r1, r2))

    def ring(self, c, R, r, sq, hh, th, grp, lab, slope=0., rr=.015, k=0.):
        """an elliptic band round the frame's +y: radius r (x) and r*sq (z), half height hh, half thickness th; slope = dr/dy"""
        q = np.zeros(self.NP); q[0:3] = c; q[8:17] = np.asarray(R, float).T.ravel(); q[6], q[17], q[21], q[18], q[19], q[22] = r, hh, sq, th, slope, rr
        self._push(q, 4, grp, lab, k, 0, c, math.hypot(r + abs(slope) * hh + th, hh) + rr)

    def plane(self, c, n, grp, bc, br, k=0.):
        """keep only the side of the plane that n points away from (cuts everything already in the group)"""
        q = np.zeros(self.NP); q[0:3] = c; q[3:6] = unit(np.asarray(n, float))
        self._push(q, 5, grp, -1, k, 2, bc, br)

    def arrays(self, gk, gb):
        PR = np.array(self.rows, float); GR = np.array(self.grp, np.int64); KK = np.array(self.k, float); gk = np.asarray(gk, float)
        BR = np.array(self.br, float) + np.maximum(KK, gk[GR]) * 1.2 + .01
        return (PR, np.array(self.ty, np.int64), GR, np.array(self.lab, np.int64), KK, np.array(self.op, np.int64), np.array(self.bc, float), BR,
                gk, np.asarray(gb, np.int64))

    def extent(self):
        C, R = [], []
        for q, ty, bc, br, op in zip(self.rows, self.ty, self.bc, self.br, self.op):
            if op: continue
            if ty == 0: C += [q[0:3], q[0:3] + q[3:6] * q[17]]; R += [q[6] + .05, q[7] + .05]
            else: C.append(bc); R.append(br)
        return np.array(C), np.array(R)


@njit(cache=True, fastmath=True, inline='always')
def _rc2(x, y, r1, r2, L):
    sa = (r1 - r2) / L; ca = math.sqrt(max(1. - sa * sa, 1e-9)); s = -x * sa + y * ca
    if s < 0.: return math.sqrt(x * x + y * y) - r1
    if s > L * ca: return math.sqrt(x * x + (y - L) * (y - L)) - r2
    return x * ca + y * sa - r1


@njit(cache=True, fastmath=True, inline='always')
def _smin(a, b, k):
    if k <= 0.: return min(a, b)
    h = max(k - abs(a - b), 0.) / k
    return min(a, b) - h * h * k * .25


@njit(cache=True, fastmath=True)
def _dist(x, y, z, q, ty):
    qx = x - q[0]; qy = y - q[1]; qz = z - q[2]
    if ty == 5: return qx * q[3] + qy * q[4] + qz * q[5]
    if ty == 0:
        ax = qx * q[3] + qy * q[4] + qz * q[5]; r2 = qx * qx + qy * qy + qz * qz - ax * ax
        return _rc2(math.sqrt(max(r2, 0.)), ax, q[6], q[7], q[17])
    lx = q[8] * qx + q[9] * qy + q[10] * qz; ly = q[11] * qx + q[12] * qy + q[13] * qz; lz = q[14] * qx + q[15] * qy + q[16] * qz
    if ty == 1:
        ax = lx / q[18]; ay = ly / q[19]; az = lz / q[20]; k0 = math.sqrt(ax * ax + ay * ay + az * az)
        bx = ax / q[18]; by = ay / q[19]; bz = az / q[20]; k1 = math.sqrt(bx * bx + by * by + bz * bz)
        if k1 < 1e-9: return -min(q[18], min(q[19], q[20]))
        return k0 * (k0 - 1.) / k1
    if ty == 2:
        t = min(max((ly + q[20]) / (2. * q[20]), 0.), 1.); hw = q[18] + (q[19] - q[18]) * t
        dx = abs(lx - q[23] * ly) - hw; dy = abs(ly) - q[20]; dz = abs(lz) - q[21]
        o = math.sqrt(max(dx, 0.) ** 2 + max(dy, 0.) ** 2 + max(dz, 0.) ** 2)
        return o + min(max(dx, max(dy, dz)), 0.) - q[22]
    s = q[21]; lz2 = lz / s; rad = math.sqrt(lx * lx + lz2 * lz2)
    if ty == 4:
        dr = abs(rad - (q[6] + q[19] * ly)) - q[18]; dh = abs(ly) - q[17]
        return (math.sqrt(max(dr, 0.) ** 2 + max(dh, 0.) ** 2) + min(max(dr, dh), 0.) - q[22]) * min(s, 1.)
    d = _rc2(rad, ly, q[6], q[7], q[17]) * min(s, 1.)
    if q[22] > 0.: d = max(d, -ly)
    return d


@njit(cache=True, fastmath=True)
def _scene(x, y, z, PR, TY, GR, LB, KK, OP, GK, GB, act, na, dg, ng):
    for g in range(ng): dg[g] = 1e9
    best = 1e9; lab = -1
    for k in range(na):
        p = act[k]; g = GR[p]
        if OP[p] == 0:
            d = _dist(x, y, z, PR[p], TY[p]); dg[g] = _smin(dg[g], d, KK[p])
        elif dg[g] < 1e8:
            d = _dist(x, y, z, PR[p], TY[p])
            if OP[p] == 1: dg[g] = -_smin(-dg[g], d, KK[p])
            else: dg[g] = -_smin(-dg[g], -d, KK[p])
    d0 = dg[0]; tot = d0; grp = 0; gb = d0
    for g in range(1, ng):
        v = dg[g]
        if v >= 1e8: continue
        w = _smin(d0, v, GK[g]) if (GB[g] > 0 and d0 < 1e8) else v
        if w < tot: tot = w
        if v < gb: gb = v; grp = g
    if gb >= 1e8: return 1e9, -1, -1
    return tot, grp, lab


@njit(cache=True, fastmath=True)
def _label(x, y, z, PR, TY, GR, LB, OP, act, na, grp):
    best = 1e9; lab = -1
    for k in range(na):
        p = act[k]
        if OP[p] or GR[p] != grp: continue
        d = _dist(x, y, z, PR[p], TY[p])
        if d < best: best = d; lab = LB[p]
    return lab


@njit(cache=True, fastmath=True)
def _grad(x, y, z, PR, TY, GR, LB, KK, OP, GK, GB, act, na, dg, ng, e):
    a = _scene(x + e, y - e, z - e, PR, TY, GR, LB, KK, OP, GK, GB, act, na, dg, ng)[0]
    b = _scene(x - e, y - e, z + e, PR, TY, GR, LB, KK, OP, GK, GB, act, na, dg, ng)[0]
    c = _scene(x - e, y + e, z - e, PR, TY, GR, LB, KK, OP, GK, GB, act, na, dg, ng)[0]
    d = _scene(x + e, y + e, z + e, PR, TY, GR, LB, KK, OP, GK, GB, act, na, dg, ng)[0]
    nx = a - b - c + d; ny = -a - b + c + d; nz = -a + b - c + d; nn = math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-12
    return nx / nn, ny / nn, nz / nn


@njit(parallel=True, cache=True, fastmath=True)
def _trace(ox, oy, w, h, cx, cy, f, D, PR, TY, GR, LB, KK, OP, BC, BR, GK, GB, ng, T, GRP, LBL, NRM, POS, AO):
    npr = PR.shape[0]
    for j in prange(h):
        act = np.empty(npr, np.int64); act2 = np.empty(npr, np.int64); dg = np.empty(ng)
        for i in range(w):
            T[j, i] = np.inf; GRP[j, i] = -1; LBL[j, i] = -1
            dx = (ox + i + .5 - cx) / f; dy = -(oy + j + .5 - cy) / f; dz = -1.
            nn = math.sqrt(dx * dx + dy * dy + 1.); dx /= nn; dy /= nn; dz /= nn
            na = 0; tn = 1e9; tf = 0.
            for p in range(npr):
                cx_ = -BC[p, 0]; cy_ = -BC[p, 1]; cz_ = D - BC[p, 2]
                b = cx_ * dx + cy_ * dy + cz_ * dz; disc = b * b - (cx_ * cx_ + cy_ * cy_ + cz_ * cz_ - BR[p] * BR[p])
                if disc <= 0.: continue
                sq = math.sqrt(disc)
                if -b + sq <= 0.: continue
                act[na] = p; na += 1
                if OP[p] == 0: tn = min(tn, -b - sq); tf = max(tf, -b + sq)
            if na == 0 or tf <= 0.: continue
            t = max(tn, 0.); hit = False; g = -1; eps = .3 / f; d = 1.
            for it in range(260):
                d, g, lb = _scene(dx * t, dy * t, D + dz * t, PR, TY, GR, LB, KK, OP, GK, GB, act, na, dg, ng)
                if d < eps * t: hit = True; break
                t += d * .9
                if t > tf: break
            if not hit and t <= tf and d < 6. * eps * t: hit = True
            if not hit or g < 0: continue
            x = dx * t; y = dy * t; z = D + dz * t
            T[j, i] = t; GRP[j, i] = g; LBL[j, i] = _label(x, y, z, PR, TY, GR, LB, OP, act, na, g); POS[j, i, 0] = x; POS[j, i, 1] = y; POS[j, i, 2] = z
            n0, n1, n2 = _grad(x, y, z, PR, TY, GR, LB, KK, OP, GK, GB, act, na, dg, ng, .0012)
            NRM[j, i, 0] = n0; NRM[j, i, 1] = n1; NRM[j, i, 2] = n2
            nb = 0
            for p in range(npr):
                ex = x - BC[p, 0]; ey = y - BC[p, 1]; ez = z - BC[p, 2]
                if math.sqrt(ex * ex + ey * ey + ez * ez) - BR[p] < .36: act2[nb] = p; nb += 1
            occ = 0.; wt = 1.
            for k in range(1, 6):
                hh = .034 * k + .014 * k * k
                dd = _scene(x + n0 * hh, y + n1 * hh, z + n2 * hh, PR, TY, GR, LB, KK, OP, GK, GB, act2, nb, dg, ng)[0]
                occ += max(hh - dd, 0.) * wt; wt *= .74
            AO[j, i] = occ


def trace(A, ext, cam, clip=None, pad=10):
    """A = Table.arrays(...), ext = Table.extent() -> GBuf over the projected bounds (canvas px), clipped to clip"""
    PR, TY, GR, LB, KK, OP, BC, BR, GK, GB = A; C, R = ext
    Q = cam.px(C); z = cam.D - C[:, 2]; rr = cam.f * R / np.maximum(z - R, .05)
    x0, y0 = np.floor((Q - rr[:, None]).min(0)) - pad; x1, y1 = np.ceil((Q + rr[:, None]).max(0)) + pad
    if clip is not None: x0, y0, x1, y1 = max(x0, clip[0]), max(y0, clip[1]), min(x1, clip[2]), min(y1, clip[3])
    ox, oy, w, h = int(x0), int(y0), int(x1 - x0), int(y1 - y0)
    T = np.empty((h, w)); G = np.empty((h, w), np.int64); L = np.empty((h, w), np.int64)
    N = np.zeros((h, w, 3)); P = np.zeros((h, w, 3)); AO = np.zeros((h, w))
    _trace(ox, oy, w, h, cam.cx, cam.cy, cam.f, cam.D, PR, TY, GR, LB, KK, OP, BC, BR, GK, GB, len(GK), T, G, L, N, P, AO)
    m = np.isfinite(T); E._fill_pinholes(m, (T, G, L, N, P, AO))
    return E.GBuf(ox=ox, oy=oy, w=w, h=h, cam=cam, hand=None, mask=m, t=T, grp=G, lab=L, N=N.astype(f32), P=P, ao=AO.astype(f32))


@njit(cache=True, fastmath=True)
def _snap(O, Dr, PR, TY, GR, LB, KK, OP, GK, GB, ng, reach, X, N, ok):
    n = PR.shape[0]; act = np.arange(n); dg = np.empty(ng)
    for i in range(O.shape[0]):
        ok[i] = False; t = 0.
        for it in range(160):                                               # march in from outside
            d = _scene(O[i, 0] + Dr[i, 0] * t, O[i, 1] + Dr[i, 1] * t, O[i, 2] + Dr[i, 2] * t, PR, TY, GR, LB, KK, OP, GK, GB, act, n, dg, ng)[0]
            if d < .0015: ok[i] = True; break
            t += d * .9
            if t > reach: break
        for c in range(3): X[i, c] = O[i, c] + Dr[i, c] * t
        if ok[i]: N[i, 0], N[i, 1], N[i, 2] = _grad(X[i, 0], X[i, 1], X[i, 2], PR, TY, GR, LB, KK, OP, GK, GB, act, n, dg, ng, .0015)


def snap(A, O, Dr, reach=3.):
    """first surface points met from O along Dr (world) -> points, normals, ok"""
    PR, TY, GR, LB, KK, OP, BC, BR, GK, GB = A; O = np.ascontiguousarray(np.asarray(O, float).reshape(-1, 3))
    Dr = np.ascontiguousarray(np.broadcast_to(unit(np.asarray(Dr, float)), O.shape).copy()); X = np.empty_like(O); N = np.zeros_like(O); ok = np.zeros(len(O), np.bool_)
    _snap(O, Dr, PR, TY, GR, LB, KK, OP, GK, GB, len(GK), float(reach), X, N, ok); return X, N, ok
