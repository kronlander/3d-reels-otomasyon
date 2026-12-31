"""k10: a small sculpt-and-ink kit.  Figures are built from signed-distance parts (round cones, ellipsoids, slabs,
boxes, rings, cutting planes, cloth ripples), sphere-traced on the CPU into a G-buffer, shaded with HARD cel tones (one shadow
shape, one lit plane, rims), and inked with motor.ink.Cel lines (silhouette > overlaps > seams > drawn creases).

It is a generalised copy of the hand tracer in motor/el3b.py (same part formats, so an el3b hand can be poured into a scene with
Scene.hand), with: any number of groups, cutting planes and rings, ripples for cloth, several shadow lights, and the head3 projection
(screen = c + s * XY / (1 - persp * Z)), so sculpted bodies line up with kr.kratos / motor.head3 heads.

Camera space: X right, Y up, Z toward the viewer; Cam(cx, cy, s, persp).  Scene keeps a transform stack (rotation, offset, scale) so
parts are written in body coordinates.  Order matters inside a group: union, subtract and intersect are applied in the order added."""
import math
import numpy as np, cv2, cairo
from numba import njit, prange
from motor import W, H, onbellek
from motor.ink import Cel, spl
from motor import el3b as E
from motor.paint import rgb

f32 = np.float32
unit = E.unit
NP_ = 26


def rotm(yaw=0., pitch=0., roll=0.):
    """same rule as motor.head3: yaw about y, then pitch about x (> 0 looks up), then roll on the screen (> 0 clockwise)"""
    cy, sy, cp, sp, cr, sr = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll)
    Y = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]); X = np.array([[1, 0, 0], [0, cp, sp], [0, -sp, cp]]); Z = np.array([[cr, sr, 0], [-sr, cr, 0], [0, 0, 1]])
    return Z @ X @ Y


class Cam:
    def __init__(self, cx, cy, s, persp=0.): self.cx, self.cy, self.s, self.p = float(cx), float(cy), float(s), float(persp)

    def px(self, P):
        P = np.asarray(P, float); g = self.s / np.maximum(1 - P[..., 2] * self.p, .2)
        return np.stack([self.cx + P[..., 0] * g, self.cy - P[..., 1] * g], -1)

    def at(self, q, z=0.):
        """camera-space point at screen px q and depth z"""
        q = np.asarray(q, float); k = (1 - z * self.p) / self.s
        return np.array([(q[0] - self.cx) * k, -(q[1] - self.cy) * k, z])


# ============================================================================================ scene
class Scene:
    def __init__(self):
        self.rows, self.ty, self.grp, self.lab, self.k, self.op, self.bc, self.br = [], [], [], [], [], [], [], []
        self.names, self.gk, self.gp, self.rip = {}, [], [], []
        self.R, self.t, self.sc = np.eye(3), np.zeros(3), 1.
        self.stack = []; self.nlab = 0

    # ---- transform stack
    def push(self, R=None, t=(0, 0, 0), sc=1.):
        self.stack.append((self.R, self.t, self.sc)); R = np.eye(3) if R is None else np.asarray(R, float)
        self.t = self.t + self.R @ (np.asarray(t, float) * self.sc); self.R = self.R @ R; self.sc = self.sc * sc; return self

    def pop(self): self.R, self.t, self.sc = self.stack.pop(); return self

    def W(self, p): return self.t + (np.asarray(p, float) * self.sc) @ self.R.T

    def frame(self): return self.R.copy(), self.t.copy(), self.sc

    # ---- groups
    def g(self, name, parent=None, k=.05):
        """group id; parent: smooth-joined to that group with radius k (no ink seam between them), else hard"""
        if name not in self.names:
            self.names[name] = len(self.names); self.gk.append(k * self.sc); self.gp.append(-1 if parent is None else self.names[parent])
        return self.names[name]

    def _push(self, q, ty, grp, k, op, bc, br, lab):
        if isinstance(grp, str): grp = self.g(grp)
        if lab is None: lab = grp * 64
        elif lab < 64: lab = grp * 64 + lab
        self.rows.append(q); self.ty.append(ty); self.grp.append(grp); self.k.append(k * self.sc); self.op.append(op); self.lab.append(lab)
        self.bc.append(np.asarray(bc, float)); self.br.append(float(br))

    # ---- parts (body coordinates of the current transform)
    def cone(self, a, b, r1, r2, grp, k=0., op=0, lab=None):
        a, b = self.W(a), self.W(b); r1, r2 = r1 * self.sc, r2 * self.sc; q = np.zeros(NP_); L = max(np.linalg.norm(b - a), 1e-4)
        q[0:3] = a; q[3:6] = (b - a) / L; q[6] = r1; q[7] = max(min(r2, r1 + L * .98), r1 - L * .98); q[17] = L
        self._push(q, 0, grp, k, op, (a + b) / 2, L / 2 + max(r1, r2), lab)

    def chain(self, pts, rs, grp, k=.02, op=0, lab=None):
        for i in range(len(pts) - 1): self.cone(pts[i], pts[i + 1], rs[i], rs[i + 1], grp, k, op, lab)

    def ell(self, c, r, grp, R=None, k=0., op=0, lab=None):
        q = np.zeros(NP_); r = np.asarray(r, float) * self.sc; q[0:3] = self.W(c); R = self.R if R is None else self.R @ np.asarray(R, float)
        q[8:17] = R.T.ravel(); q[18:21] = r; self._push(q, 1, grp, k, op, q[0:3].copy(), max(r), lab)

    def econe(self, a, b, r1, r2, sq, grp, side=(1, 0, 0), k=0., op=0, cut=False, lab=None):
        """elliptic round cone a -> b: half axis r along `side`, r * sq across it"""
        a_, b_ = np.asarray(a, float), np.asarray(b, float); y = unit(b_ - a_); x = np.asarray(side, float); x = unit(x - y * (x @ y)); z = np.cross(x, y)
        q = np.zeros(NP_); q[0:3] = self.W(a); q[8:17] = (self.R @ np.c_[x, y, z]).T.ravel(); L = np.linalg.norm(b_ - a_) * self.sc
        q[6], q[7], q[17], q[21], q[22] = r1 * self.sc, r2 * self.sc, L, sq, 1. if cut else 0.
        self._push(q, 3, grp, k, op, (self.W(a) + self.W(b)) / 2, L / 2 + max(r1, r2) * self.sc * max(1, sq), lab)

    def box(self, c, h, rr, grp, R=None, k=0., op=0, lab=None):
        q = np.zeros(NP_); q[0:3] = self.W(c); R = self.R if R is None else self.R @ np.asarray(R, float); q[8:17] = R.T.ravel()
        h = np.asarray(h, float) * self.sc; rr = rr * self.sc; q[18:21] = np.maximum(h - rr, 1e-4); q[22] = rr
        self._push(q, 4, grp, k, op, q[0:3].copy(), float(np.linalg.norm(h)), lab)

    def ring(self, c, R0, r, grp, R=None, sq=1., k=0., op=0, lab=None):
        """torus about local y: radius R0, tube r, tube height r * sq"""
        q = np.zeros(NP_); q[0:3] = self.W(c); R = self.R if R is None else self.R @ np.asarray(R, float); q[8:17] = R.T.ravel()
        q[18], q[19], q[20] = R0 * self.sc, r * self.sc, sq; self._push(q, 6, grp, k, op, q[0:3].copy(), (R0 + r * max(1., sq)) * self.sc, lab)

    def cut(self, p, n, grp, k=0.):
        """keep only the side of the plane that n points AWAY from (n = outward normal of the cut)"""
        q = np.zeros(NP_); q[0:3] = self.W(p); q[3:6] = unit(self.R @ np.asarray(n, float)); self._push(q, 5, grp, k, 2, q[0:3].copy(), 1e6, None)

    def ripple(self, grp, c, u, freq, amp, rad, phase=0., v=(0, 0, 0), bend=0., flat=0.):
        """cloth folds: |sin| ridges across direction u (freq = ridges per unit / pi), within rad of c; bent by bend * (along v)^2"""
        g = self.names[grp]; r = np.zeros(16); r[0] = g; r[1:4] = self.W(c); r[4:7] = self.R @ unit(u); r[7] = freq / self.sc; r[8] = amp * self.sc; r[9] = rad * self.sc
        r[10] = phase; vv = np.asarray(v, float); r[11:14] = self.R @ (vv / (np.linalg.norm(vv) + 1e-9)); r[14] = bend / self.sc ** 2; r[15] = flat; self.rip.append(r)

    def hand(self, h, M, pos, sc, names, k=1., onelab=True):
        """pour a motor.el3b.Hand built with Rw = I, pos = 0 into the scene: M = hand -> scene matrix (may mirror), sc = scale;
        names = dict(el3b group index -> group name of this scene); el3b's forearm (6) / cuff (7) are left out when not in names"""
        M = np.asarray(M, float); T = h.T; S = sc * self.sc; A = self.R @ M
        P = lambda p: self.t + self.R @ (np.asarray(pos, float) * self.sc) + (A @ np.asarray(p, float)) * S
        for q0, ty, g_, lb, kk, op, bc, br in zip(T.rows, T.ty, T.grp, T.lab, T.k, T.op, T.bc, T.br):
            if g_ not in names: continue
            q = np.zeros(NP_); q[:24] = q0; q[0:3] = P(q0[0:3])
            if ty == 0: q[3:6] = A @ q0[3:6]; q[[6, 7, 17]] *= S
            else:
                q[8:17] = (A @ q0[8:17].reshape(3, 3).T).T.ravel()
                if ty == 1: q[18:21] *= S
                elif ty == 2: q[[18, 19, 20, 21, 22]] *= S                     # half widths, hy, hz, rr (skew is a slope)
                elif ty == 3: q[[6, 7, 17]] *= S
            sc_old = self.sc; self.sc = 1.; self._push(q, ty, names[g_], kk * S * k, op, P(bc), br * S, None); self.sc = sc_old
            if not onelab: self.lab[-1] = self.grp[-1] * 64 + int(lb) % 64

    def arrays(self):
        o = np.argsort(np.array(self.grp), kind='stable')
        PR = np.array(self.rows, float)[o]; TY = np.array(self.ty, np.int64)[o]; GR = np.array(self.grp, np.int64)[o]; LB = np.array(self.lab, np.int64)[o]
        KK = np.array(self.k, float)[o]; OP = np.array(self.op, np.int64)[o]; BC = np.array(self.bc, float)[o]; GK = np.array(self.gk, float); GP = np.array(self.gp, np.int64)
        RP = np.array(self.rip, float) if self.rip else np.zeros((0, 16)); ra = np.zeros(len(GK))
        for r in RP: ra[int(r[0])] = max(ra[int(r[0])], r[8])
        BR = np.array(self.br, float)[o] + np.maximum(KK, GK[GR]) * 1.2 + ra[GR] + .004
        return PR, TY, GR, LB, KK, OP, BC, BR, GK, GP, RP


# ============================================================================================ distance functions
_rc2 = E._rc2
_smin = E._smin


@njit(cache=True, fastmath=True)
def _dist(x, y, z, q, ty):
    qx = x - q[0]; qy = y - q[1]; qz = z - q[2]
    if ty == 0:
        ax = qx * q[3] + qy * q[4] + qz * q[5]; r2 = qx * qx + qy * qy + qz * qz - ax * ax
        return _rc2(math.sqrt(max(r2, 0.)), ax, q[6], q[7], q[17])
    if ty == 5: return qx * q[3] + qy * q[4] + qz * q[5]
    lx = q[8] * qx + q[9] * qy + q[10] * qz; ly = q[11] * qx + q[12] * qy + q[13] * qz; lz = q[14] * qx + q[15] * qy + q[16] * qz
    if ty == 1:
        ax = lx / q[18]; ay = ly / q[19]; az = lz / q[20]; k0 = math.sqrt(ax * ax + ay * ay + az * az)
        bx = ax / q[18]; by = ay / q[19]; bz = az / q[20]; k1 = math.sqrt(bx * bx + by * by + bz * bz)
        if k1 < 1e-9: return -min(q[18], min(q[19], q[20]))
        return k0 * (k0 - 1.) / k1
    if ty == 2:
        t = min(max((ly + q[20]) / (2. * q[20]), 0.), 1.); hw = q[18] + (q[19] - q[18]) * t
        dx = abs(lx - q[23] * ly) - hw; dy = abs(ly) - q[20]; dz = abs(lz) - q[21]
        o = math.sqrt(max(dx, 0.) ** 2 + max(dy, 0.) ** 2 + max(dz, 0.) ** 2); return o + min(max(dx, max(dy, dz)), 0.) - q[22]
    if ty == 4:
        dx = abs(lx) - q[18]; dy = abs(ly) - q[19]; dz = abs(lz) - q[20]
        o = math.sqrt(max(dx, 0.) ** 2 + max(dy, 0.) ** 2 + max(dz, 0.) ** 2); return o + min(max(dx, max(dy, dz)), 0.) - q[22]
    if ty == 6:
        s = q[20]; a = math.sqrt(lx * lx + lz * lz) - q[18]; b = ly / s; return (math.sqrt(a * a + b * b) - q[19]) * min(s, 1.)
    s = q[21]; lz2 = lz / s
    d = _rc2(math.sqrt(lx * lx + lz2 * lz2), ly, q[6], q[7], q[17]) * min(s, 1.)
    if q[22] > 0.: d = max(d, -ly)
    return d


@njit(cache=True, fastmath=True)
def _scene(x, y, z, PR, TY, GR, LB, KK, OP, GK, GP, RP, act, na, dg):
    tot = 1e9; grp = -1; lab = -1; gb = 1e9; k = 0
    while k < na:
        g = GR[act[k]]; v = 1e9; bl = 1e9; lb = -1
        while k < na and GR[act[k]] == g:
            p = act[k]; d = _dist(x, y, z, PR[p], TY[p])
            if OP[p] == 0:
                if d < bl: bl = d; lb = LB[p]
                v = _smin(v, d, KK[p])
            elif OP[p] == 1: v = -_smin(-v, d, KK[p])
            else: v = -_smin(-v, -d, KK[p])
            k += 1
        if v < .5:
            for i in range(RP.shape[0]):
                if RP[i, 0] != g: continue
                rx = x - RP[i, 1]; ry = y - RP[i, 2]; rz = z - RP[i, 3]; r2 = (rx * rx + ry * ry + rz * rz) / (RP[i, 9] * RP[i, 9])
                if r2 > 4.: continue
                al = rx * RP[i, 11] + ry * RP[i, 12] + rz * RP[i, 13]
                s = (rx * RP[i, 4] + ry * RP[i, 5] + rz * RP[i, 6] + RP[i, 14] * al * al) * RP[i, 7] + RP[i, 10]
                w = (1. - r2 * .25); w = w * w; a = abs(math.sin(s)); v -= RP[i, 8] * w * (a * (1 - RP[i, 15]) + RP[i, 15] * a * a)
        dg[g] = v
        w = v
        if GP[g] >= 0 and dg[GP[g]] < 1e8: w = _smin(dg[GP[g]], v, GK[g])
        if w < tot: tot = w
        if v < gb: gb = v; grp = g; lab = lb
    return tot, grp, lab


@njit(cache=True, fastmath=True)
def _grad(x, y, z, PR, TY, GR, LB, KK, OP, GK, GP, RP, act, na, dg, e):
    a = _scene(x + e, y - e, z - e, PR, TY, GR, LB, KK, OP, GK, GP, RP, act, na, dg)[0]
    b = _scene(x - e, y - e, z + e, PR, TY, GR, LB, KK, OP, GK, GP, RP, act, na, dg)[0]
    c = _scene(x - e, y + e, z - e, PR, TY, GR, LB, KK, OP, GK, GP, RP, act, na, dg)[0]
    d = _scene(x + e, y + e, z + e, PR, TY, GR, LB, KK, OP, GK, GP, RP, act, na, dg)[0]
    nx = a - b - c + d; ny = -a - b + c + d; nz = -a + b - c + d; nn = math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-12
    return nx / nn, ny / nn, nz / nn


@njit(parallel=True, cache=True, fastmath=True)
def _trace(ox, oy, w, h, cx, cy, s, pp, PR, TY, GR, LB, KK, OP, BC, BR, GK, GP, RP, LS, aor, step, ZT, GRP, LBL, NRM, POS, AO, SHD):
    npr = PR.shape[0]; ng = GK.shape[0]; px = 1. / s
    for j in prange(h):
        act = np.empty(npr, np.int64); act2 = np.empty(npr, np.int64); dg = np.empty(ng)
        for i in range(w):
            ZT[j, i] = -1e9; GRP[j, i] = -1; LBL[j, i] = -1
            ux = (ox + i + .5 - cx) / s; uy = -(oy + j + .5 - cy) / s
            nn = math.sqrt(1. + pp * pp * (ux * ux + uy * uy)); dx = ux * pp / nn; dy = uy * pp / nn; dz = -1. / nn     # into the scene
            na = 0; tn = 1e9; tf = -1e9; real = 0                               # ray from z = 0: o = (ux, uy, 0)
            for p in range(npr):
                if TY[p] == 5: act[na] = p; na += 1; continue
                ax = ux - BC[p, 0]; ay = uy - BC[p, 1]; az = -BC[p, 2]; b = ax * dx + ay * dy + az * dz
                disc = b * b - (ax * ax + ay * ay + az * az - BR[p] * BR[p])
                if disc <= 0.: continue
                sq = math.sqrt(disc); act[na] = p; na += 1
                if OP[p] == 0: tn = min(tn, -b - sq); tf = max(tf, -b + sq); real += 1
            if real == 0: continue
            for g in range(ng): dg[g] = 1e9
            t = tn; hit = False; g = -1; lb = -1; d = 1.; eps = .25 * px; best = 1e9; bt = tn
            for it in range(220):
                d, g, lb = _scene(ux + dx * t, uy + dy * t, dz * t, PR, TY, GR, LB, KK, OP, GK, GP, RP, act, na, dg)
                if d < eps: hit = True; break
                if d < best: best = d; bt = t
                t += d * step
                if t > tf: break
            if not hit and best < 2.5 * eps: hit = True; t = bt; d, g, lb = _scene(ux + dx * t, uy + dy * t, dz * t, PR, TY, GR, LB, KK, OP, GK, GP, RP, act, na, dg)
            if not hit: continue
            x = ux + dx * t; y = uy + dy * t; z = dz * t
            ZT[j, i] = z; GRP[j, i] = g; LBL[j, i] = lb; POS[j, i, 0] = x; POS[j, i, 1] = y; POS[j, i, 2] = z
            n0, n1, n2 = _grad(x, y, z, PR, TY, GR, LB, KK, OP, GK, GP, RP, act, na, dg, .5 * px)
            NRM[j, i, 0] = n0; NRM[j, i, 1] = n1; NRM[j, i, 2] = n2
            nb = 0
            for p in range(npr):
                if TY[p] != 5:
                    ex = x - BC[p, 0]; ey = y - BC[p, 1]; ez = z - BC[p, 2]
                    if math.sqrt(ex * ex + ey * ey + ez * ez) - BR[p] > aor * 1.1: continue
                act2[nb] = p; nb += 1
            for q in range(ng): dg[q] = 1e9
            occ = 0.; wt = 1.
            for k in range(1, 5):
                hh = aor * k * k / 16.
                dd = _scene(x + n0 * hh, y + n1 * hh, z + n2 * hh, PR, TY, GR, LB, KK, OP, GK, GP, RP, act2, nb, dg)[0]
                occ += max(hh - dd, 0.) / hh * wt; wt *= .8
            AO[j, i] = occ / 2.95
            for l in range(LS.shape[0]):
                lx, ly, lz, far = LS[l, 0], LS[l, 1], LS[l, 2], 1e9
                if LS[l, 3] > 0.:                                               # a point light
                    lx -= x; ly -= y; lz -= z; far = math.sqrt(lx * lx + ly * ly + lz * lz) + 1e-9; lx /= far; ly /= far; lz /= far
                if n0 * lx + n1 * ly + n2 * lz <= 0.: SHD[l, j, i] = 1.; continue
                sx = x + n0 * 1.6 * px; sy = y + n1 * 1.6 * px; sz = z + n2 * 1.6 * px; nb = 0; tf2 = 0.
                for p in range(npr):
                    if TY[p] == 5: act2[nb] = p; nb += 1; continue
                    ax = sx - BC[p, 0]; ay = sy - BC[p, 1]; az = sz - BC[p, 2]; b = ax * lx + ay * ly + az * lz
                    disc = b * b - (ax * ax + ay * ay + az * az - BR[p] * BR[p])
                    if disc <= 0.: continue
                    sq = math.sqrt(disc)
                    if -b + sq <= 0.: continue
                    act2[nb] = p; nb += 1; tf2 = max(tf2, -b + sq)
                tf2 = min(tf2, far)
                for q in range(ng): dg[q] = 1e9
                t2 = 2.5 * px; sh = 0.
                for it in range(90):
                    d = _scene(sx + lx * t2, sy + ly * t2, sz + lz * t2, PR, TY, GR, LB, KK, OP, GK, GP, RP, act2, nb, dg)[0]
                    if d < .12 * px: sh = 1.; break
                    t2 += max(d * step, .4 * px)
                    if t2 > tf2: break
                SHD[l, j, i] = sh


# ============================================================================================ G-buffer
class G:
    def __init__(self, **kw): self.__dict__.update(kw)

    def at(self, Q):
        Q = np.asarray(Q, float); i = np.floor(Q[:, 0] - self.ox).astype(int); j = np.floor(Q[:, 1] - self.oy).astype(int)
        ok = (i >= 0) & (j >= 0) & (i < self.w) & (j < self.h); return np.clip(j, 0, self.h - 1), np.clip(i, 0, self.w - 1), ok

    soft = E.GBuf.soft

    def loc(self, fr, sel=None):
        """body coordinates of every pixel for a Scene.frame()"""
        R, t, sc = fr; return ((self.P - t.astype(f32)) @ R.astype(f32)) / f32(sc)

    def isg(self, *names):
        m = np.zeros(self.mask.shape, bool)
        for n in names:
            for k, v in self.S.names.items():
                if k == n or (n.endswith('*') and k.startswith(n[:-1])): m |= self.grp == v
        return m

    def visible(self, P, tol=.03):
        """which camera-space points are not hidden by the figure -> (mask, screen px)"""
        P = np.asarray(P, float); Q = self.cam.px(P); j, i, ok = self.at(Q); z = np.full(len(P), 1e9)
        for dj in (-1, 0, 1):
            for di in (-1, 0, 1):
                jj, ii = np.clip(j + dj, 0, self.h - 1), np.clip(i + di, 0, self.w - 1); z = np.minimum(z, np.where(self.mask[jj, ii], self.z[jj, ii], 1e9))
        return ok & (z < 1e8) & (P[:, 2] >= z - tol), Q


def render(S, cam, clip=None, lights=((0, 1, 0, 0),), pad=14, ao=.25, step=.9):
    """trace scene S -> G-buffer over its projected bounds.  lights: rows (x, y, z, 0) = direction to a light, (x, y, z, 1) = its position"""
    A = S.arrays(); PR, TY, GR, LB, KK, OP, BC, BR, GK, GP, RP = A; r = (TY != 5) & (OP == 0)
    Q = cam.px(BC[r]); rr = BR[r] * cam.s / np.maximum(1 - (BC[r][:, 2] + BR[r]) * cam.p, .3)
    lo = np.floor((Q - rr[:, None]).min(0)) - pad; hi = np.ceil((Q + rr[:, None]).max(0)) + pad
    if clip is not None: lo = np.maximum(lo, clip[:2]); hi = np.minimum(hi, clip[2:])
    ox, oy = int(lo[0]), int(lo[1]); w, h = max(8, int(hi[0] - ox)), max(8, int(hi[1] - oy))
    LS = np.array([list(l) + [0.] * (4 - len(l)) for l in lights], float)
    for l in LS:
        if l[3] <= 0: l[:3] = unit(l[:3])
    ZT = np.empty((h, w)); GRP = np.empty((h, w), np.int64); LBL = np.empty((h, w), np.int64); N = np.zeros((h, w, 3)); P = np.zeros((h, w, 3)); AO = np.zeros((h, w)); SH = np.zeros((len(LS), h, w))
    _trace(ox, oy, w, h, cam.cx, cam.cy, cam.s, cam.p, *A, LS, float(ao), float(step), ZT, GRP, LBL, N, P, AO, SH)
    m = GRP >= 0; E._fill_pinholes(m, (ZT, GRP, LBL, N, P, AO) + tuple(SH))
    return G(ox=ox, oy=oy, w=w, h=h, cam=cam, S=S, mask=m, z=ZT.astype(f32), grp=GRP, lab=LBL, N=N.astype(f32), P=P.astype(f32), ao=AO.astype(f32), sh=SH.astype(f32), LS=LS)


# ============================================================================================ cel tones
def blur_in(F, m, sig):
    mf = m.astype(f32); a = cv2.GaussianBlur(F * (mf[..., None] if F.ndim == 3 else mf), (0, 0), sig); b = np.maximum(cv2.GaussianBlur(mf, (0, 0), sig), 1e-4)
    return a / (b[..., None] if F.ndim == 3 else b)


def clean(F, m, area=60, sig=.9):
    """cel shape clean-up: drop islands and pinholes under `area` px, then a crisp anti-aliased edge"""
    b = (F > .5) & m
    for inv in (False, True):
        x = (~b & m) if inv else b; n, lab, st, _ = cv2.connectedComponentsWithStats(x.astype(np.uint8), connectivity=4)
        small = np.zeros(n, bool); small[1:] = st[1:, cv2.CC_STAT_AREA] < area; b = (b | small[lab]) if inv else (b & ~small[lab])
    s = cv2.GaussianBlur(b.astype(f32), (0, 0), sig); return np.clip((s - .5) * 2.0 / max(sig, .5) + .5, 0, 1).astype(f32)


def light_dir(g, l):
    """per-pixel unit vectors to light l"""
    L = g.LS[l]
    if L[3] <= 0: return L[:3].astype(f32)
    d = L[:3].astype(f32) - g.P; return d / (np.sqrt((d * d).sum(-1, keepdims=True)) + 1e-9)


def ndl(g, L, N=None):
    N = g.N if N is None else N
    return np.einsum('ijk,ijk->ij', N, L) if np.ndim(L) == 3 else N @ np.asarray(L, f32)


def tone(g, l=0, thr=.12, sig=2., area=80, ao=.62, Ns=None, cast=True, keep=None):
    """1 lit / 0 in the hard shadow of light l (own shadow + cast shadow + deep crevices)"""
    Ns = blur_in(g.N, g.mask, sig) if Ns is None and sig > 0 else (g.N if Ns is None else Ns)
    v = ndl(g, light_dir(g, l), Ns); lit = g.soft(v - thr)
    if cast: lit = lit * np.clip(1.6 - 2.2 * blur_in(g.sh[l], g.mask, 1.0), 0, 1) if keep is None else lit * np.clip(1.6 - 2.2 * blur_in(g.sh[l] * (1 - keep), g.mask, 1.0), 0, 1)
    if ao < 1: lit = lit * g.soft(ao - blur_in(g.ao, g.mask, 1.5))
    return clean(lit, g.mask, area), v


def C(c): return rgb(c).astype(f32) if isinstance(c, str) else np.asarray(c, f32)


def table(g, mats, key):
    """per-pixel colour from materials: mats = {group name or prefix*: dict(base=.., shade=.., lit=.., deep=..)}"""
    T = np.zeros((len(g.S.names) + 1, 3), f32)
    for n, i in g.S.names.items():
        m = mats.get(n)
        if m is None:
            for k in sorted(mats, key=len, reverse=True):
                if k.endswith('*') and n.startswith(k[:-1]): m = mats[k]; break
        m = m or mats['*']; T[i] = C(m[key] if key in m else m['base'])
    return T[g.grp]


def mixin(col, c, a):
    c = C(c); a = np.asarray(a, f32)[..., None]; return col * (1 - a) + c * a


def fill_layer(g, col, sig=1.1, min_hole=60):
    """colour field -> premultiplied RGBA ROI with an anti-aliased, slightly smoothed silhouette; also returns the contours"""
    sil = E.outlines(g, sig=sig, min_hole=min_hole); sh = E.Sheet(g.w, g.h, g.ox, g.oy); cov = sh.poly_cov([q for q, _ in sil], evenodd=True)
    mf = g.mask.astype(f32); ext = cv2.dilate(mf, np.ones((5, 5), np.uint8))
    cx = np.where(g.mask[..., None], col, cv2.GaussianBlur(col * mf[..., None], (0, 0), 1.5) / np.maximum(cv2.GaussianBlur(mf, (0, 0), 1.5), 1e-3)[..., None])
    cov = cov * ext; return np.dstack([cx * cov[..., None], cov]).astype(f32), sil


def edges(g, d0=.03, d1=.12, sig=1.3, min_len=7, corner=8., soft_pairs=()):
    """overlap and seam lines (copy of el3b.edges for any groups): [(pts, strength, kind)].  Smooth-joined groups get no seam."""
    lab, z, grp = g.lab, g.z, g.grp; ng = len(g.S.names); HM = np.ones((ng + 1, ng + 1), bool)
    for i in range(ng):
        HM[i, i] = False
        if g.S.gp[i] >= 0: HM[i, g.S.gp[i]] = HM[g.S.gp[i], i] = False
    for a, b in soft_pairs:
        a, b = g.S.names[a], g.S.names[b]; HM[a, b] = HM[b, a] = False
    zp = np.pad(np.where(g.mask, z, -np.inf), 2, constant_values=-np.inf); lp = np.pad(lab, 2, constant_values=-1); gp = np.pad(grp, 2, constant_values=-1); out = []
    OFF = [(0, 1), (0, -1), (1, 0), (-1, 0), (0, 2), (0, -2), (2, 0), (-2, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)]
    for L in np.unique(lab[lab >= 0]):
        m = (lab == L); ys = np.flatnonzero(m.any(1)); xs = np.flatnonzero(m.any(0)); y0, x0 = max(ys[0] - 1, 0), max(xs[0] - 1, 0)
        cs, _ = cv2.findContours(m[y0:ys[-1] + 2, x0:xs[-1] + 2].astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
        for c in cs:
            if len(c) < min_len: continue
            c = c[:, 0, :] + [x0, y0]; x, y = c[:, 0] + 2, c[:, 1] + 2; t0 = zp[y, x]; g0 = gp[y, x]; occ = np.zeros(len(c)); seam = np.zeros(len(c)); bg = np.zeros(len(c), bool)
            for dy, dx in OFF:
                ln, tn, gn = lp[y + dy, x + dx], zp[y + dy, x + dx], gp[y + dy, x + dx]; oth = ln != L; bg |= oth & (ln < 0)
                jump = np.where(oth & (ln >= 0), t0 - tn, 0.); occ = np.maximum(occ, np.clip((jump - d0) / (d1 - d0), 0, 1))
                sm = oth & (ln >= 0) & HM[g0, gn] & (np.abs(tn - t0) <= d0 * 2.5) & ((ln > L) | (jump > 0)); seam = np.maximum(seam, sm.astype(float))
            s = np.maximum(occ, seam); s[bg & (occ < .5)] = 0
            if len(s) > 12:
                on = s > .04; win = lambda f, op: op(np.stack([np.roll(f, k) for k in range(-3, 4)]), axis=0); on = win(win(on, np.any), np.all); s = np.where(on & (s <= .04), np.maximum(s, .25), s)
            kind = np.where(occ >= seam, 0, 1); P = c.astype(float) + [g.ox + .5, g.oy + .5]
            for a, b in E.runs(s > .04, closed=True, min_len=min_len):
                Q = E.take(P, a, b); out.append((E._round_corners(E._smooth_open(Q, sig), corner), E.take(s, a, b), 'occ' if E.take(kind, a, b).mean() < .5 else 'seam'))
    return out


def _wf(P, press):
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; s = d / max(d[-1], 1e-6); pr = np.asarray(press, float); return lambda t: np.interp(t, s, pr)


class Ink:
    """ink over a G-buffer ROI: a Cel in screen px; lines can be clipped to the figure"""
    def __init__(self, g, pad=8): self.g = g; self.C = Cel(g.w + 2 * pad, g.h + 2 * pad, g.ox - pad, g.oy - pad); self.pad = pad

    def silhouette(self, sil, w, col, seed=0, Ld=None, thin=.55, press=.18):
        """bold outer line, thinner on the side facing screen direction Ld (toward the light; y down)"""
        for k, (q, hole) in enumerate(sil):
            if len(q) < 10: continue
            q = np.roll(q, -int(np.argmin(q[:, 0] + 2 * (g_h(self.g) - q[:, 1]))), 0); wf = None
            if Ld is not None:
                t = np.gradient(np.vstack([q[-3:], q, q[:3]]), axis=0)[3:-3]; n = np.c_[t[:, 1], -t[:, 0]]; n /= np.hypot(n[:, 0], n[:, 1])[:, None] + 1e-9
                ar = .5 * np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]); n = n * (1 if ar > 0 else -1) * (-1 if hole else 1)
                v = n @ (np.asarray(Ld, float) / np.hypot(*Ld)); pr = 1 - thin * np.clip(v, 0, 1); pr = cv2.GaussianBlur(np.r_[pr, pr, pr].reshape(-1, 1).astype(f32), (1, 0), 5).ravel()[len(pr):2 * len(pr)]; wf = _wf(q, pr)
            self.C.line(q, w, col, closed=True, press=press, seed=seed + k, tremor=.3, wfun=wf)

    def overlaps(self, w, col, seed=0, seam=.62, occ=.85, **kw):
        for k, (q, s, kind) in enumerate(edges(self.g, **kw)):
            if len(q) < 4: continue
            L = float(np.sum(np.hypot(*np.diff(q, axis=0).T))); tp = min(.3, w * 4 / max(L, 1))
            if L < 2.2 * w: continue
            self.C.line(q, w * (occ if kind == 'occ' else seam), col, taper=(tp, tp), press=.2, seed=seed + 11 + k, tremor=.25, tmin=.15, wfun=_wf(q, .4 + .6 * s))

    def curve(self, P3, w, col, seed=0, taper=(.3, .4), alpha=1., n=8, tol=.05, lift=True, min_pts=4, press=.25):
        """a drawn line through 3-D points (camera space), hidden where the figure covers it"""
        P = np.asarray(P3, float); u = np.linspace(0, 1, len(P));
        from motor.karakter import cr3
        P = cr3(P, n) if len(P) > 2 else np.linspace(P[0], P[1], 12); vis, Q = self.g.visible(P, tol)
        for a, b in E.runs(vis, min_len=min_pts): self.C.line(Q[a:b], w, col, taper=taper, press=press, seed=seed + a, tremor=.25, alpha=alpha)

    def on(self, layer):
        """layer = premultiplied RGBA ROI of the figure; -> the inked ROI, padded, as (rgba, ox, oy)"""
        p = self.pad; L = self.C.rgba(); out = np.zeros_like(L); out[p:-p, p:-p] = layer; return out * (1 - L[..., 3:4]) + L, self.g.ox - p, self.g.oy - p


def g_h(g): return g.oy + g.h


def paste(img, roi, a=1.):
    """composite (rgba, ox, oy) over an RGB frame or a premultiplied RGBA canvas, in place"""
    L, ox, oy = roi; h, w = img.shape[:2]; x0, y0, x1, y1 = max(0, ox), max(0, oy), min(w, ox + L.shape[1]), min(h, oy + L.shape[0])
    if x1 <= x0 or y1 <= y0: return img
    s = L[y0 - oy:y1 - oy, x0 - ox:x1 - ox] * f32(a); b = img[y0:y1, x0:x1]; b *= 1 - s[..., 3:4]; b += s[..., :b.shape[2]]; return img


def full(roi):
    out = np.zeros((H, W, 4), f32); return paste(out, roi)


# ============================================================================================ painted decals
def decal(tex, u, v, x0, y0, k):
    """sample texture tex (h, w, 4 premultiplied, y down) whose pixel (i, j) = (u, v) = (x0 + i / k, y0 - j / k)"""
    mx = ((u - x0) * k - .5).astype(f32); my = ((y0 - v) * k - .5).astype(f32)
    return cv2.remap(tex.astype(f32), mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)


def rim_n(g, d, a=.35, b=.62, Ns=None, area=30):
    """normal-based rim: faces turned to direction d (camera space) and away from the eye -> crisp 0..1 mask, also on inner overlaps"""
    Ns = g.N if Ns is None else Ns; d = unit(np.asarray(d, float)).astype(f32); V = np.dstack([g.P[..., 0] * -g.cam.p, g.P[..., 1] * -g.cam.p, np.ones_like(g.z)]); V /= np.sqrt((V * V).sum(-1, keepdims=True))
    nv = (Ns * V).sum(-1); return clean(g.soft(Ns @ d - a) * g.soft(b - nv), g.mask, area)


def rim_z(g, d2, w, jump=.10, soft=.5, n=None, a=-.05):
    """edge light with depth: 1 where the picture w px further toward the light (screen direction d2, y down) is background or lies
    `jump` units behind.  Works on inner overlaps too.  n = optional camera direction the surface must not turn away from"""
    d = np.asarray(d2, float); d = d / np.hypot(*d) * w; z = np.where(g.mask, g.z, -1e3).astype(f32); M = np.float32([[1, 0, d[0]], [0, 1, d[1]]])
    zs = cv2.warpAffine(z, M, (g.w, g.h), flags=cv2.INTER_NEAREST | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    m = ((z - zs) > jump) & g.mask
    if n is not None: m &= (g.N @ unit(np.asarray(n, float)).astype(f32)) > a
    m = cv2.GaussianBlur(m.astype(f32), (0, 0), soft + .35); return np.clip((m - .5) * 1.6 / (soft + .35) + .5, 0, 1).astype(f32) * g.mask


# ============================================================================================ gods: one drawing, two lights
def two_state(g, md, ml, dark=(0, .10, .60), litk=(1, .06, .72), area=80, sig=2., ao=.62, over_d=None, over_l=None, rimd=None, riml=None, near=None):
    """cel-shade one G-buffer twice with identical shapes of drawing: md / ml = material tables of the dark (moonlit) and the lit state;
    dark / litk = (light index, shadow threshold, lit-plane threshold); over_* = fn(col, lit, hi) -> col for painted detail.
    -> (premultiplied dark ROI, premultiplied lit ROI, silhouette contours)"""
    Ns = blur_in(g.N, g.mask, sig); out = []
    for mats, (l, t0, t1), fn, rl in ((md, dark, over_d, rimd), (ml, litk, over_l, riml)):
        lit, v = tone(g, l, t0, 0, area, Ns=Ns, ao=ao)
        fall = 1. if near is None or l != near[0] else np.clip(1 - (np.sqrt(((g.P - np.array(g.LS[l][:3], f32)) ** 2).sum(-1)) - near[1]) / near[2], 0, 1)
        hi = clean(g.soft(v * fall - t1) * lit, g.mask, area)
        col = table(g, mats, 'shade') * (1 - lit[..., None]) + table(g, mats, 'base') * lit[..., None]; col = col * (1 - hi[..., None]) + table(g, mats, 'lit') * hi[..., None]
        if fn is not None: col = fn(col, lit, hi)
        for d2, c, a, w, n in (rl or ()): col = mixin(col, c, rim_z(g, d2, w, n=n) * a)
        L, sil = fill_layer(g, col.astype(f32), sig=1.2); out.append(L)
    return out[0], out[1], sil


def crop(roi, pad=2):
    """trim an (rgba, ox, oy) ROI to its content"""
    L, ox, oy = roi; ys = np.flatnonzero((L[..., 3] > 0).any(1)); xs = np.flatnonzero((L[..., 3] > 0).any(0))
    y0, y1, x0, x1 = max(ys[0] - pad, 0), ys[-1] + pad + 1, max(xs[0] - pad, 0), xs[-1] + pad + 1; return L[y0:y1, x0:x1], ox + x0, oy + y0


# ============================================================================================ points on the sculpture
@njit(cache=True, fastmath=True)
def _cast(O, V, reach, PR, TY, GR, LB, KK, OP, GK, GP, RP, X, ok):
    n = PR.shape[0]; act = np.arange(n); dg = np.empty(GK.shape[0])
    for i in range(O.shape[0]):
        t = 0.; ok[i] = False
        for g in range(len(dg)): dg[g] = 1e9
        for it in range(300):
            d = _scene(O[i, 0] + V[i, 0] * t, O[i, 1] + V[i, 1] * t, O[i, 2] + V[i, 2] * t, PR, TY, GR, LB, KK, OP, GK, GP, RP, act, n, dg)[0]
            if d < .0015: ok[i] = True; break
            t += d * .85
            if t > reach: break
        for q in range(3): X[i, q] = O[i, q] + V[i, q] * t


def cast(S, O, V, reach=6.):
    """first surface points met going from points O along direction V (camera space) -> points, ok"""
    PR, TY, GR, LB, KK, OP, BC, BR, GK, GP, RP = S.arrays(); O = np.ascontiguousarray(np.asarray(O, float).reshape(-1, 3)); V = np.ascontiguousarray(np.broadcast_to(unit(np.asarray(V, float)), O.shape).copy())
    X = np.empty_like(O); ok = np.zeros(len(O), np.bool_); _cast(O, V, float(reach), PR, TY, GR, LB, KK, OP, GK, GP, RP, X, ok); return X, ok


def place(roi, sc, cam, disp=None, shape=(1080, 1920)):
    """put a plate ROI (rgba, ox, oy; drawn at sc plate px per design px) on screen through cam (.z, .ox, .oy: motor-style stand camera).
    disp = (a, b, c, d, e, f)?  a 2x3 design-space affine applied first.  -> premultiplied full frame"""
    L, ox, oy = roi; h, w = shape; T0 = np.array([[1 / sc, 0, (ox + .5) / sc], [0, 1 / sc, (oy + .5) / sc], [0, 0, 1.]]); D_ = np.eye(3) if disp is None else np.vstack([np.asarray(disp, float), [0, 0, 1.]])
    p = cam.spt(np.array([[0., 0.], [1., 0.], [0., 1.]])); C_ = np.array([[p[1][0] - p[0][0], p[2][0] - p[0][0], p[0][0]], [p[1][1] - p[0][1], p[2][1] - p[0][1], p[0][1]], [0, 0, 1.]])
    A = C_ @ D_ @ T0; A[:2, 2] -= .5 * 0; return cv2.warpAffine(np.asarray(L, f32), A[:2].astype(np.float32), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)


def about(cx, cy, sx=1., sy=1., rot=0., tx=0., ty=0., sh=0.):
    """design-space affine: scale / rotate / shear (x += sh * (y - cy)) about (cx, cy), then translate"""
    c, s = math.cos(rot), math.sin(rot); R = np.array([[c * sx, -s * sy + sh], [s * sx, c * sy]]); o = np.array([cx, cy]); return np.c_[R, o - R @ o + [tx, ty]]


def swayed(roi, sc, root, t, amp, k=.010, lift=0., ph=0.):
    """bend a hanging / standing plate (hair, crest): sideways travelling wave that grows with distance from the root height (design px)"""
    L, ox, oy = roi; h, w = L.shape[:2]; y = (np.arange(h, dtype=f32) + oy) / sc - root; g = np.clip(np.abs(y) / 150., 0, 1.6) ** 1.5; dx = amp * sc * g * (np.sin(k * y * 1.0 - 2.1 * t + ph) + .35 * np.sin(k * 2.3 * y - 3.3 * t + ph * 2)) + lift * sc * g
    p = int(abs(amp) * sc * 3 + abs(lift) * sc * 2) + 2; Lp = cv2.copyMakeBorder(np.asarray(L, f32), 0, 0, p, p, cv2.BORDER_CONSTANT); mx = np.arange(w + 2 * p, dtype=f32)[None] - dx[:, None]; my = np.repeat(np.arange(h, dtype=f32)[:, None], w + 2 * p, 1)
    return cv2.remap(Lp, mx.astype(f32), my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT), ox - p, oy


def plates(name, fn):
    """pickle cache for dicts of plates: cache/<name>.pkl"""
    d = onbellek.nesne(name, fn); return {k: ((v[0].astype(f32), v[1], v[2]) if isinstance(v, tuple) else v) for k, v in d.items()}
