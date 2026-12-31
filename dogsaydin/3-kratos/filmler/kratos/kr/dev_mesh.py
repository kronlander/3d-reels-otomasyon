"""k18 kit (the colossal Ares): a small mesh -> G-buffer -> cel pipeline.

Everything solid on Ares below the head is a triangle mesh in body units (1 = eye line to chin, x screen right, y up, z toward the
viewer): lofted plates and tubes with (u, v), and flesh / cuirass sculpted as signed-distance blends and meshed with surface nets.
A frame is rasterised into one z-buffer (triangle id + barycentrics), shaded with hard cel tones per pixel (shadow / base / lit plane
/ fire edge, a shadow map for hard cast shadows) and inked with tapered strokes along the borders of the visible parts.

    P = part(V, T, N, uv, mat, gid)            one mesh, already posed in world units
    g = Scene(cam, parts, ...)                 raster
    g.shade(...) -> premultiplied RGBA         g.ink(C, ...)         g.visible(P3) -> bool per point
"""
import math
import numpy as np, cv2
from numba import njit, prange
from motor import W, H
from motor.paint import rgb, f32
from motor.ink import Cel, spl, resample
from motor.kit import contours


def unit(v): v = np.asarray(v, float); return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


def rot(ax, a):
    """3x3 rotation about axis x / y / z (or a vector), radians, right-handed"""
    if isinstance(ax, str): ax = dict(x=(1, 0, 0), y=(0, 1, 0), z=(0, 0, 1))[ax]
    x, y, z = unit(ax); c, s = math.cos(a), math.sin(a); C = 1 - c
    return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s], [y * x * C + z * s, c + y * y * C, y * z * C - x * s], [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])


def axes(y, z):
    """rotation with columns (x, y, z): y kept, z made orthogonal, x = y x z"""
    y = unit(y); z = np.asarray(z, float); z = unit(z - y * (z @ y)); return np.c_[np.cross(y, z), y, z]


# ==================================================================================================== meshes
class Mesh:
    """V (n, 3), T (m, 3) int, N (n, 3), uv (n, 2)"""
    __slots__ = ('V', 'T', 'N', 'uv')

    def __init__(self, V, T, N, uv=None):
        self.V = np.asarray(V, float); self.T = np.asarray(T, np.int32); self.N = np.asarray(N, float)
        self.uv = np.zeros((len(self.V), 2)) if uv is None else np.asarray(uv, float)

    def move(self, R=None, t=(0, 0, 0), s=1.):
        """rigid (or mirrored) transform -> new mesh"""
        R = np.eye(3) if R is None else np.asarray(R, float); return Mesh(self.V @ R.T * s + np.asarray(t, float), self.T, self.N @ R.T, self.uv)


def join(ms):
    o = 0; V, T, N, U = [], [], [], []
    for m in ms: V.append(m.V); T.append(m.T + o); N.append(m.N); U.append(m.uv); o += len(m.V)
    return Mesh(np.vstack(V), np.vstack(T), np.vstack(N), np.vstack(U))


def _grid_tris(n, m, keep=None):
    i, j = np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing='ij'); a = i * m + j; b = a + 1; c = a + m; d = c + 1
    if keep is not None: k = keep[:-1, :-1] & keep[1:, :-1] & keep[:-1, 1:] & keep[1:, 1:]; a, b, c, d = a[k], b[k], c[k], d[k]
    a, b, c, d = a.ravel(), b.ravel(), c.ravel(), d.ravel(); return np.vstack([np.c_[a, c, b], np.c_[b, c, d]])


def sheet(P, out=None, keep=None, wrap=False):
    """grid surface P (n, m, 3); normals oriented away from `out` (a point or (n, m, 3)); wrap: the m direction is closed (last = first)"""
    P = np.asarray(P, float); n, m = P.shape[:2]
    du = np.gradient(P, axis=0)
    if wrap: Q = np.concatenate([P[:, -2:-1], P, P[:, 1:2]], 1); dv = (Q[:, 2:] - Q[:, :-2]) / 2
    else: dv = np.gradient(P, axis=1)
    N = np.cross(dv, du); L = np.linalg.norm(N, axis=-1, keepdims=True); N = N / (L + 1e-12)
    bad = L[..., 0] < 1e-9                                                 # poles: take the neighbour ring
    if bad.any():
        for i in range(n):
            if bad[i].all():
                q = 1 if i == 0 else i - 1; N[i] = unit(N[q].mean(0))
    if out is not None:
        o = np.asarray(out, float); d = P - o
        if np.mean(np.sum(d * N, -1)) < 0: N = -N
    u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m), indexing='ij')
    return Mesh(P.reshape(-1, 3), _grid_tris(n, m, keep), N.reshape(-1, 3), np.c_[u.ravel(), v.ravel()])


def frames(C, ref=(0., 0., 1.)):
    """parallel-transport frames along a centre line: T, U (side), V (toward ref)"""
    C = np.asarray(C, float); n = len(C); T = unit(np.gradient(C, axis=0)); V = np.zeros_like(C); v = np.asarray(ref, float); v = v - T[0] * (T[0] @ v)
    if np.linalg.norm(v) < 1e-6: v = np.array([1., 0, 0]) - T[0] * T[0, 0]
    V[0] = unit(v)
    for i in range(1, n): v = V[i - 1] - T[i] * (V[i - 1] @ T[i]); V[i] = unit(v)
    return T, np.cross(T, V), V


def tube(C, r, nf=20, sq=2., flat=(1., 1.), ref=(0., 0., 1.), caps=True, mod=None):
    """lofted tube along centre line C (n, 3) with radii r (n,), super-ellipse exponent sq, cross scale flat=(side, ref) (scalars or (n,)).
    mod(t, phi) multiplies the radius (phi = 0 at +ref, positive toward +side).  Closed ends are pinched to a point."""
    C = np.asarray(C, float); n = len(C); r = np.broadcast_to(np.asarray(r, float), (n,)); T, U, V = frames(C, ref)
    ph = np.linspace(-math.pi, math.pi, nf + 1); s, c = np.sin(ph), np.cos(ph); sq = np.broadcast_to(np.asarray(sq, float), (n,))
    k = (np.abs(s)[None] ** sq[:, None] + np.abs(c)[None] ** sq[:, None]) ** (-1 / sq[:, None])
    fa = np.broadcast_to(np.asarray(flat[0], float), (n,)); fb = np.broadcast_to(np.asarray(flat[1], float), (n,))
    R = r[:, None] * k
    if mod is not None: R = R * mod(np.linspace(0, 1, n)[:, None], ph[None])
    P = C[:, None] + (R * s * fa[:, None])[..., None] * U[:, None] + (R * c * fb[:, None])[..., None] * V[:, None]
    if caps:                                                               # flat closed ends
        P = np.concatenate([np.repeat(C[:1, None], nf + 1, 1), P, np.repeat(C[-1:, None], nf + 1, 1)], 0); Cc = np.vstack([C[:1], C, C[-1:]])
    else: Cc = C
    m = sheet(P, out=Cc[:, None], wrap=True)
    if caps:
        N = m.N.reshape(n + 2, nf + 1, 3); N[0] = -T[0]; N[-1] = T[-1]
        # hard cap edges: duplicate the end rings so that the side normals stay clean
        G = m.V.reshape(n + 2, nf + 1, 3); side = sheet(G[1:-1], out=C[:, None], wrap=True)
        a = _fan(G[1], C[0], -T[0]); b = _fan(G[-2], C[-1], T[-1]); return join([side, a, b])
    return m


def _fan(ring, c, n):
    k = len(ring); V = np.vstack([ring, c[None]]); T = np.c_[np.arange(k - 1), np.arange(1, k), np.full(k - 1, k)]
    return Mesh(V, T, np.tile(n, (k + 1, 1)))


def bead(C, r, nf=8, ref=(0., 0., 1.), taper=0.):
    """a round metal bead (trim) along a curve; taper pinches both ends"""
    n = len(C); t = np.linspace(0, 1, n); rr = np.full(n, float(r))
    if taper > 0: rr = rr * np.clip(np.minimum(t, 1 - t) / taper, .15, 1) ** .6
    return tube(C, rr, nf, ref=ref, caps=False)


def horn(base, d, L, r0, bend, n=22, nf=14, flare=.35, ref=None):
    """a curved horn growing out of a plate: root `base`, direction d, length L, root radius r0, bend = vector the tip leans toward;
    the foot flares into the plate.  -> (mesh, ring curve near the root)"""
    d = unit(d); b = np.asarray(bend, float); t = np.linspace(0, 1, n); C = np.asarray(base, float) + d * (t[:, None] * L) + b * (t[:, None] ** 2.0 * L)
    r = r0 * ((1 - t) ** .80 * (1 + flare * np.exp(-t / .055))) + .004
    m = tube(C, r, nf, ref=(0., 0., 1.) if ref is None else ref, caps=False, flat=(1., .86))
    return m, C, r


def lump(c, r, n=10, m=16, half=None, R=None):
    """an ellipsoid (stud); half: keep only the cap along +z of R"""
    a = np.linspace(0, math.pi * (.5 if half else 1.), n)[:, None]; b = np.linspace(0, 2 * math.pi, m + 1)[None]; r = np.broadcast_to(np.asarray(r, float), (3,))
    q = np.stack([np.sin(a) * np.cos(b) * r[0], np.sin(a) * np.sin(b) * r[1], np.cos(a) * np.ones_like(b) * r[2]], -1); R = np.eye(3) if R is None else R
    P = q @ np.asarray(R, float).T + np.asarray(c, float); nn = unit(np.stack([q[..., 0] / r[0] ** 2, q[..., 1] / r[1] ** 2, q[..., 2] / r[2] ** 2], -1)) @ np.asarray(R, float).T
    return Mesh(P.reshape(-1, 3), _grid_tris(n, m + 1), nn.reshape(-1, 3))


# ==================================================================================================== signed-distance sculpting -> surface nets
class Sculpt:
    """a list of primitives combined in order: each one is blended (k) into, cut out of, or intersected with what is there so far"""
    def __init__(self): self.q, self.ty, self.op, self.k = [], [], [], []

    def _add(self, q, ty, k, op): self.q.append(np.pad(np.asarray(q, float), (0, 20 - len(q)))); self.ty.append(ty); self.op.append(dict(add=0, cut=1, cap=2)[op]); self.k.append(float(k)); return self

    def cone(self, a, b, r1, r2, k=.1, op='add'):
        a = np.asarray(a, float); b = np.asarray(b, float); L = max(np.linalg.norm(b - a), 1e-4); u = (b - a) / L
        r2 = max(min(r2, r1 + L * .98), r1 - L * .98); return self._add([*a, *u, r1, r2, L], 0, k, op)

    def ell(self, c, r, R=None, k=.1, op='add'):
        R = np.eye(3) if R is None else np.asarray(R, float); return self._add([*c, *R.T.ravel(), *r], 1, k, op)

    def box(self, c, h, rr=.05, R=None, k=.1, op='add'):
        R = np.eye(3) if R is None else np.asarray(R, float); return self._add([*c, *R.T.ravel(), *h, rr], 2, k, op)

    def plane(self, p, n, k=.02, op='cap'):
        """half space on the inner side of the plane (n points out)"""
        n = unit(n); return self._add([*n, float(n @ np.asarray(p, float))], 3, k, op)

    def arrays(self): return np.array(self.q), np.array(self.ty, np.int64), np.array(self.op, np.int64), np.array(self.k)

    def eval(self, P, off=0.):
        P = np.ascontiguousarray(np.asarray(P, float)); s = P.shape[:-1]; return _sd_many(P.reshape(-1, 3), *self.arrays()).reshape(s) - off

    def normal(self, P, e=.012):
        P = np.asarray(P, float); n = np.zeros_like(P)
        for i in range(3): d = np.zeros(3); d[i] = e; n[..., i] = self.eval(P + d) - self.eval(P - d)
        return unit(n)

    def mesh(self, lo, hi, h=.06, off=0., it=2, ne=.012):
        """surface nets over the box lo..hi with cell h; vertices are pulled onto the surface; -> Mesh with gradient normals"""
        lo = np.asarray(lo, float); hi = np.asarray(hi, float); n = np.ceil((hi - lo) / h).astype(int) + 1
        D = _sd_grid(lo, h, n[0], n[1], n[2], *self.arrays()) - off
        V, Q = _nets(D); V = lo + V * h
        for _ in range(it): g = self.normal(V, ne); V = V - g * np.clip(self.eval(V, off), -.5 * h, .5 * h)[:, None]
        N = self.normal(V, ne); T = np.vstack([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]) if len(Q) else np.zeros((0, 3), np.int32)
        return Mesh(V, T, N)

    def project(self, P, off=0., it=8, lift=0.):
        """pull points onto the surface along the gradient; -> points (lifted), normals"""
        P = np.array(P, float)
        for _ in range(it): P = P - self.normal(P) * np.clip(self.eval(P, off), -.12, .12)[..., None]
        N = self.normal(P); return P + N * lift, N

    def front(self, xy, z0=3., off=0., lift=0.):
        """first surface point under (x, y) seen from +z"""
        xy = np.asarray(xy, float).reshape(-1, 2); z = np.full(len(xy), z0)
        for _ in range(160): d = self.eval(np.c_[xy, z], off); z = z - np.clip(d, .0005, .25) * (d > 5e-4)
        P = np.c_[xy, z]; N = self.normal(P); return P + N * lift, N


@njit(cache=True, fastmath=True, inline='always')
def _rcone(x, y, r1, r2, L):
    sa = (r1 - r2) / L; ca = math.sqrt(max(1. - sa * sa, 1e-9)); s = -x * sa + y * ca
    if s < 0.: return math.sqrt(x * x + y * y) - r1
    if s > L * ca: return math.sqrt(x * x + (y - L) * (y - L)) - r2
    return x * ca + y * sa - r1


@njit(cache=True, fastmath=True)
def _sd(x, y, z, Q, TY, OP, KK):
    d = 1e9
    for i in range(len(TY)):
        q = Q[i]; ty = TY[i]
        if ty == 3: e = q[0] * x + q[1] * y + q[2] * z - q[3]
        else:
            px = x - q[0]; py = y - q[1]; pz = z - q[2]
            if ty == 0:
                a = px * q[3] + py * q[4] + pz * q[5]; r2 = px * px + py * py + pz * pz - a * a
                e = _rcone(math.sqrt(max(r2, 0.)), a, q[6], q[7], q[8])
            else:
                lx = q[3] * px + q[4] * py + q[5] * pz; ly = q[6] * px + q[7] * py + q[8] * pz; lz = q[9] * px + q[10] * py + q[11] * pz
                if ty == 1:
                    ax = lx / q[12]; ay = ly / q[13]; az = lz / q[14]; k0 = math.sqrt(ax * ax + ay * ay + az * az)
                    bx = ax / q[12]; by = ay / q[13]; bz = az / q[14]; k1 = math.sqrt(bx * bx + by * by + bz * bz)
                    e = k0 * (k0 - 1.) / k1 if k1 > 1e-9 else -min(q[12], min(q[13], q[14]))
                else:
                    dx = abs(lx) - q[12]; dy = abs(ly) - q[13]; dz = abs(lz) - q[14]
                    e = math.sqrt(max(dx, 0.) ** 2 + max(dy, 0.) ** 2 + max(dz, 0.) ** 2) + min(max(dx, max(dy, dz)), 0.) - q[15]
        k = KK[i]
        if OP[i] == 0:
            h = max(k - abs(d - e), 0.) / k if k > 0 else 0.; d = min(d, e) - h * h * k * .25
        else:
            if OP[i] == 1: e = -e
            h = max(k - abs(d - e), 0.) / k if k > 0 else 0.; d = max(d, e) + h * h * k * .25
    return d


@njit(cache=True, parallel=True, fastmath=True)
def _sd_many(P, Q, TY, OP, KK):
    o = np.empty(len(P))
    for i in prange(len(P)): o[i] = _sd(P[i, 0], P[i, 1], P[i, 2], Q, TY, OP, KK)
    return o


@njit(cache=True, parallel=True, fastmath=True)
def _sd_grid(lo, h, nx, ny, nz, Q, TY, OP, KK):
    D = np.empty((nx, ny, nz), np.float32)
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz): D[i, j, k] = _sd(lo[0] + i * h, lo[1] + j * h, lo[2] + k * h, Q, TY, OP, KK)
    return D


@njit(cache=True)
def _nets(D):
    nx, ny, nz = D.shape; idx = np.full((nx - 1, ny - 1, nz - 1), -1, np.int32); cap = 4096; V = np.empty((cap, 3)); nv = 0
    for i in range(nx - 1):
        for j in range(ny - 1):
            for k in range(nz - 1):
                c = 0; sx = sy = sz = 0.; pos = 0
                for a in range(2):
                    for b in range(2):
                        for e in range(2): pos += D[i + a, j + b, k + e] > 0
                if pos == 0 or pos == 8: continue
                for a in range(2):
                    for b in range(2):
                        v0 = D[i, j + a, k + b]; v1 = D[i + 1, j + a, k + b]
                        if (v0 > 0) != (v1 > 0): t = v0 / (v0 - v1); sx += t; sy += a; sz += b; c += 1
                        v0 = D[i + a, j, k + b]; v1 = D[i + a, j + 1, k + b]
                        if (v0 > 0) != (v1 > 0): t = v0 / (v0 - v1); sx += a; sy += t; sz += b; c += 1
                        v0 = D[i + a, j + b, k]; v1 = D[i + a, j + b, k + 1]
                        if (v0 > 0) != (v1 > 0): t = v0 / (v0 - v1); sx += a; sy += b; sz += t; c += 1
                if nv == cap: cap *= 2; V2 = np.empty((cap, 3)); V2[:nv] = V[:nv]; V = V2
                V[nv, 0] = i + sx / c; V[nv, 1] = j + sy / c; V[nv, 2] = k + sz / c; idx[i, j, k] = nv; nv += 1
    qc = 4096; Q = np.empty((qc, 4), np.int32); nq = 0
    for i in range(1, nx - 1):
        for j in range(1, ny - 1):
            for k in range(1, nz - 1):
                s0 = D[i, j, k] > 0
                for ax in range(3):
                    s1 = (D[i + 1, j, k] if ax == 0 else (D[i, j + 1, k] if ax == 1 else D[i, j, k + 1])) > 0
                    if s0 == s1: continue
                    if ax == 0: a, b, c, d = idx[i, j - 1, k - 1], idx[i, j, k - 1], idx[i, j, k], idx[i, j - 1, k]
                    elif ax == 1: a, b, c, d = idx[i - 1, j, k - 1], idx[i, j, k - 1], idx[i, j, k], idx[i - 1, j, k]
                    else: a, b, c, d = idx[i - 1, j - 1, k], idx[i, j - 1, k], idx[i, j, k], idx[i - 1, j, k]
                    if a < 0 or b < 0 or c < 0 or d < 0: continue
                    if nq == qc: qc *= 2; Q2 = np.empty((qc, 4), np.int32); Q2[:nq] = Q[:nq]; Q = Q2
                    Q[nq, 0] = a; Q[nq, 1] = b; Q[nq, 2] = c; Q[nq, 3] = d; nq += 1
    return V[:nv].copy(), Q[:nq].copy()


# ==================================================================================================== camera
class Cam:
    """pinhole at (0, Yh, D) looking down -z.  A world point on the plane z = 0 shows at S px per unit; the horizon (camera height) sits at
    screen (px, py).  A: an extra screen-space affine 2x3 (topple, camera push).  P3 -> screen px, depth."""
    def __init__(self, S, px, py, Yh, D, A=None): self.S, self.px, self.py, self.Yh, self.D = float(S), float(px), float(py), float(Yh), float(D); self.A = None if A is None else np.asarray(A, float)

    def __call__(self, P):
        P = np.asarray(P, float); q = self.D / np.maximum(self.D - P[..., 2], .5); x = self.px + self.S * P[..., 0] * q; y = self.py - self.S * (P[..., 1] - self.Yh) * q
        s = np.stack([x, y], -1); return s if self.A is None else s @ self.A[:, :2].T + self.A[:, 2]

    def iz(self, P): return self.D / np.maximum(self.D - np.asarray(P, float)[..., 2], .5)

    def at(self, xy, z):
        """world point at depth z shown at screen xy (before the affine)"""
        q = self.D / (self.D - z); return np.array([(xy[0] - self.px) / (self.S * q), self.Yh - (xy[1] - self.py) / (self.S * q), z])


# ==================================================================================================== raster
@njit(cache=True)
def _raster(S, Z, T, w, h, zb, tb, b1, b2):
    for t in range(T.shape[0]):
        i, j, k = T[t, 0], T[t, 1], T[t, 2]
        x0, y0, x1, y1, x2, y2 = S[i, 0], S[i, 1], S[j, 0], S[j, 1], S[k, 0], S[k, 1]
        ar = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(ar) < 1e-9: continue
        ax = max(0, int(math.floor(min(x0, x1, x2) - .5))); bx = min(w - 1, int(math.ceil(max(x0, x1, x2) - .5)))
        ay = max(0, int(math.floor(min(y0, y1, y2) - .5))); by = min(h - 1, int(math.ceil(max(y0, y1, y2) - .5)))
        if ax > bx or ay > by: continue
        ia = 1. / ar
        for y in range(ay, by + 1):
            py = y + .5
            for x in range(ax, bx + 1):
                px = x + .5; u = ((px - x0) * (y2 - y0) - (x2 - x0) * (py - y0)) * ia; v = ((x1 - x0) * (py - y0) - (px - x0) * (y1 - y0)) * ia
                if u < -1e-6 or v < -1e-6 or u + v > 1.000001: continue
                z = Z[i] + u * (Z[j] - Z[i]) + v * (Z[k] - Z[i])
                if z > zb[y, x]: zb[y, x] = z; tb[y, x] = t; b1[y, x] = u; b2[y, x] = v


@njit(cache=True, parallel=True, fastmath=True)
def _shade(tb, b1, b2, T, V, N, MT, SV, PAL, PAR, L, F, FR, sm, smM, bias, vz, out, tone):
    """tones: 1 shadow, 2 base, 3 lit plane.  PAL[mat, tone(shadow, base, lit, hot, edge)], PAR[mat] = (t0, t1, hot threshold, edge amount)
    L key direction, F fire point above, FR its reach; sm the shadow map (nearest depth along L), smM world -> map px + depth"""
    h, w = tb.shape; sh, sw = sm.shape
    for y in prange(h):
        for x in range(w):
            t = tb[y, x]
            if t < 0: continue
            i, j, k = T[t, 0], T[t, 1], T[t, 2]; u = b1[y, x]; v = b2[y, x]; q = 1. - u - v
            nx = N[i, 0] * q + N[j, 0] * u + N[k, 0] * v; ny = N[i, 1] * q + N[j, 1] * u + N[k, 1] * v; nz = N[i, 2] * q + N[j, 2] * u + N[k, 2] * v
            l = math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-9; nx /= l; ny /= l; nz /= l
            X = V[i, 0] * q + V[j, 0] * u + V[k, 0] * v; Y = V[i, 1] * q + V[j, 1] * u + V[k, 1] * v; Zz = V[i, 2] * q + V[j, 2] * u + V[k, 2] * v
            m = MT[t]; dx = -X; dy = vz[1] - Y; dz = vz[2] - Zz; l = math.sqrt(dx * dx + dy * dy + dz * dz); dx /= l; dy /= l; dz /= l
            nv = nx * dx + ny * dy + nz * dz
            if nv < 0 and PAR[m, 4] > 0: nx, ny, nz, nv = -nx, -ny, -nz, -nv
            nl = nx * L[0] + ny * L[1] + nz * L[2]
            # cast shadow: 3x3 lookups around the point pushed off the surface
            px = X + nx * bias; py = Y + ny * bias; pz = Zz + nz * bias; mx = smM[0, 0] * px + smM[0, 1] * py + smM[0, 2] * pz + smM[0, 3]; my = smM[1, 0] * px + smM[1, 1] * py + smM[1, 2] * pz + smM[1, 3]
            md = smM[2, 0] * px + smM[2, 1] * py + smM[2, 2] * pz + bias; c = 0.
            for a in range(-2, 3):
                for b in range(-2, 3):
                    ix = int(mx + a * 1.6); iy = int(my + b * 1.6)
                    if 0 <= ix < sw and 0 <= iy < sh and sm[iy, ix] > md: c += 1.
            cast = c > 12.5 and PAR[m, 5] > 0
            jt = SV[i] * q + SV[j] * u + SV[k] * v                                     # painted value: + lighter, - darker
            nl += jt
            tn = 1
            if nl > PAR[m, 0] and not cast: tn = 3 if nl > PAR[m, 1] else 2
            r, g, bb = PAL[m, tn - 1, 0], PAL[m, tn - 1, 1], PAL[m, tn - 1, 2]
            if tn == 3 and nl > PAR[m, 2]: r, g, bb = PAL[m, 3, 0], PAL[m, 3, 1], PAL[m, 3, 2]       # planes that look straight into the fires
            # his own fire above: a hard warm edge on grazing planes that face it
            fx = F[0] - X; fy = F[1] - Y; fz = F[2] - Zz; fl = math.sqrt(fx * fx + fy * fy + fz * fz) + 1e-9; nf = (nx * fx + ny * fy + nz * fz) / fl
            e = PAR[m, 3] * max(0., 1. - fl / FR)
            if e > .12 and nf > .25 and nv < .16 + .42 * e: r, g, bb = PAL[m, 4, 0], PAL[m, 4, 1], PAL[m, 4, 2]
            out[y, x, 0] = r; out[y, x, 1] = g; out[y, x, 2] = bb; out[y, x, 3] = 1.; tone[y, x] = tn


class Part:
    """a posed mesh in world units.  mat: index into the palette, gid: ink group (borders between groups are inked), sv: painted
    value per vertex (added to N.L), lines: [(P3 (n, 3), width, colour or None)] drawn on the surface where visible"""
    def __init__(self, m, mat, gid, sv=None, lines=(), cast=True, seam=1.): self.m, self.mat, self.gid, self.sv, self.lines, self.cast, self.seam = m, int(mat), int(gid), sv, list(lines), cast, seam


class Scene:
    def __init__(self, cam, parts, ss=2, box=None, pad=8):
        """box = (x0, y0, x1, y1) screen px to draw (default: the parts' bounds inside the frame)"""
        self.cam, self.parts, self.ss = cam, parts, ss; off = 0; V, T, N, G, M, SV = [], [], [], [], [], []
        for p in parts:
            V.append(p.m.V); N.append(p.m.N); T.append(p.m.T + off); off += len(p.m.V); G.append(np.full(len(p.m.T), p.gid, np.int32)); M.append(np.full(len(p.m.T), p.mat, np.int32))
            SV.append(np.zeros(len(p.m.V)) if p.sv is None else np.broadcast_to(np.asarray(p.sv, float), (len(p.m.V),)))
        self.V = np.vstack(V); self.N = np.vstack(N); self.T = np.vstack(T).astype(np.int32); self.G = np.concatenate(G); self.M = np.concatenate(M); self.SV = np.concatenate(SV)
        S = cam(self.V)
        if box is None:
            lo, hi = S.min(0) - pad, S.max(0) + pad; box = (max(0, int(lo[0])), max(0, int(lo[1])), min(W, int(hi[0]) + 1), min(H, int(hi[1]) + 1))
        self.box = tuple(int(v) for v in box); x0, y0, x1, y1 = self.box; self.w, self.h = max(8, (x1 - x0) * ss), max(8, (y1 - y0) * ss)
        self.Z = cam.iz(self.V); self.zb = np.zeros((self.h, self.w), np.float64); self.tb = np.full((self.h, self.w), -1, np.int32)
        self.b1 = np.zeros((self.h, self.w), f32); self.b2 = np.zeros((self.h, self.w), f32)
        _raster((S - [x0, y0]) * ss, self.Z, self.T, self.w, self.h, self.zb, self.tb, self.b1, self.b2)
        self.gb = np.where(self.tb >= 0, self.G[np.maximum(self.tb, 0)], -1)

    # ---------------------------------------------------------------- light
    def shadow_map(self, L, res=2600):
        L = unit(L); u = unit(np.cross([0., 0., 1.] if abs(L[2]) < .9 else [0., 1., 0.], L)); v = np.cross(L, u); keep = np.concatenate([np.full(len(p.m.T), p.cast) for p in self.parts])
        q = np.c_[self.V @ u, self.V @ v]; lo = q.min(0) - .1; k = (res - 2) / max((q.max(0) - lo).max() + .1, 1e-6); sm = np.full((res, res), -1e9)
        tb = np.full((res, res), -1, np.int32); b = np.zeros((res, res), f32); _raster((q - lo) * k, self.V @ L, self.T[keep], res, res, sm, tb, b, b.copy())
        return sm, np.array([[*(u * k), -lo[0] * k], [*(v * k), -lo[1] * k], [*L, 0.]])

    def shade(self, PAL, PAR, L, fire=(0., 9., 0.), reach=6., bias=.05, eye=None):
        L = unit(L).astype(float); sm, M4 = self.shadow_map(L); out = np.zeros((self.h, self.w, 4), f32); self.tone = np.zeros((self.h, self.w), np.uint8)
        eye = np.array([0., self.cam.Yh, self.cam.D]) if eye is None else eye
        _shade(self.tb, self.b1, self.b2, self.T, self.V, self.N, self.M, self.SV, np.asarray(PAL, float), np.asarray(PAR, float), L, np.asarray(fire, float), float(reach), sm, M4, float(bias), eye, out, self.tone)
        return self.down(out)

    def down(self, a):
        """ss buffer -> full-frame premultiplied layer"""
        x0, y0, x1, y1 = self.box; r = cv2.resize(a, (self.w // self.ss, self.h // self.ss), interpolation=cv2.INTER_AREA); o = np.zeros((H, W) + a.shape[2:], f32); o[y0:y0 + r.shape[0], x0:x0 + r.shape[1]] = r; return o

    # ---------------------------------------------------------------- queries
    def visible(self, P, tol=.012):
        """is a surface point the front-most thing at its pixel?"""
        s = (self.cam(P) - self.box[:2]) * self.ss; z = self.cam.iz(P); x = np.clip(s[:, 0].astype(int), 0, self.w - 1); y = np.clip(s[:, 1].astype(int), 0, self.h - 1)
        ins = (s[:, 0] >= 0) & (s[:, 0] < self.w) & (s[:, 1] >= 0) & (s[:, 1] < self.h); return ins & (self.zb[y, x] <= z * (1 + tol))

    # ---------------------------------------------------------------- ink
    def ink(self, C, col='#120a0e', sil=3.6, inner=2.4, seam=1.5, seed=0, gap=.02, min_len=5., alpha=1., lines=True, k=1.):
        """tapered strokes along the borders of the ink groups: the nearer side owns a border; weight by what lies behind it"""
        ss = self.ss; x0, y0, x1, y1 = self.box; gb, zb = self.gb, self.zb; h, w = gb.shape; from motor.ink import Cel as _C
        seams = {p.gid: p.seam for p in self.parts}
        from scipy.ndimage import find_objects
        for g, ob in enumerate(find_objects(gb + 1), 0):
            if ob is None: continue
            a0, b0, a1, b1 = max(0, ob[1].start - 4), max(0, ob[0].start - 4), min(w, ob[1].stop + 4), min(h, ob[0].stop + 4); m = (gb[b0:b1, a0:a1] == g).astype(np.uint8)
            cs, _ = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
            cs = sorted(cs, key=len, reverse=True); nr = 0                                      # stable numbering: the same line keeps its seed from frame to frame
            for ci, c in enumerate(cs):
                c = c.reshape(-1, 2).astype(float) + [a0, b0]; n = len(c)
                if n < 14: continue
                pad = 6; e = np.vstack([c[-pad:], c, c[:pad]]); ker = np.hanning(2 * pad + 3)[1:-1]; ker = ker / ker.sum(); q = np.c_[np.convolve(e[:, 0], ker, 'same'), np.convolve(e[:, 1], ker, 'same')][pad:-pad]
                t = np.roll(q, -3, 0) - np.roll(q, 3, 0); t = t / (np.hypot(*t.T)[:, None] + 1e-9); nn = np.c_[-t[:, 1], t[:, 0]]
                def look(d):
                    p = np.round(q + nn * d).astype(int); i = (p[:, 0] >= 0) & (p[:, 0] < w) & (p[:, 1] >= 0) & (p[:, 1] < h); px, py = np.clip(p[:, 0], 0, w - 1), np.clip(p[:, 1], 0, h - 1)
                    return np.where(i, gb[py, px], -2), np.where(i, zb[py, px], 0.)
                ga, za = look(2.6); gc, zc = look(-2.6); inn = np.where(ga == g, 1, np.where(gc == g, -1, 0)); go = np.where(inn == 1, gc, ga); zo = np.where(inn == 1, zc, za); zi = np.where(inn == 1, za, zc)
                edge = (c[:, 0] <= 1) | (c[:, 0] >= w - 2) | (c[:, 1] <= 1) | (c[:, 1] >= h - 2)
                cls = np.zeros(n, int)                                                       # 0 none, 1 silhouette, 2 overlap, 3 seam
                cls[(go == -1) & (inn != 0)] = 1; other = (go >= 0) & (go != g) & (inn != 0); dz = (zi - zo) / np.maximum(zi, 1e-6)
                cls[other & (dz > gap)] = 2; cls[other & (np.abs(dz) <= gap) & (go < g)] = 3; cls[edge] = 0
                cls = _debounce(cls, 9)
                for a, b, kd in _runs(cls):
                    P = q[np.arange(a, b) % n] / ss + [x0, y0]; L = np.sum(np.hypot(*np.diff(P, axis=0).T))
                    if L < min_len: continue
                    wd = (sil, inner, seam * seams.get(int(g), 1.))[kd - 1] * k
                    if wd <= 0: continue
                    nr += 1
                    C.line(P, wd, col, taper=(.14, .14), press=.3, seed=seed + int(g) * 13 + nr, tremor=.18, tmin=.4, alpha=alpha)
        if lines:
            for pi, p in enumerate(self.parts):
                for li, ln in enumerate(p.lines): self.draw3(C, ln[0], ln[1] * k, ln[2] if len(ln) > 2 and ln[2] is not None else col, seed + pi * 17 + li, taper=ln[3] if len(ln) > 3 else (.35, .4))
        return C

    def draw3(self, C, P3, w, col, seed=0, taper=(.35, .4), tol=.014, alpha=1.):
        """a surface line, only where it is visible"""
        P3 = np.asarray(P3, float); v = _debounce(self.visible(P3, tol).astype(int), 3); s = self.cam(P3)
        for a, b, kd in _runs(v, closed=False):
            if b - a >= 4: C.line(s[a:b], w, col, taper=taper, press=.35, seed=seed, tremor=.2, alpha=alpha)


def _debounce(c, k):
    """majority vote in a window of k along a closed label sequence: removes flicker of single points"""
    n = len(c)
    if n < k: return c
    vals = np.unique(c); idx = (np.arange(n)[:, None] + np.arange(-(k // 2), k // 2 + 1)[None]) % n; w = c[idx]; cnt = np.stack([(w == v).sum(1) for v in vals], 1); return vals[np.argmax(cnt, 1)]


def _runs(c, closed=True):
    """runs of equal non-zero labels -> [(start, end, label)]; closed sequences may wrap (end > n)"""
    n = len(c); ch = np.nonzero(c != np.roll(c, 1))[0] if closed else np.nonzero(np.r_[True, c[1:] != c[:-1]])[0]
    if len(ch) == 0: return [(0, n + 1, int(c[0]))] if c[0] else []
    out = []
    for i, a in enumerate(ch):
        b = ch[i + 1] if i + 1 < len(ch) else (ch[0] + n if closed else n)
        if c[a]: out.append((int(a), int(b) + (1 if closed else 0), int(c[a])))
    return out
