"""k15 objects, drawing core: a small software rasteriser for the drawn props (her veil, the wooden horse, the pull cord).

Meshes live in world metres.  Every frame they are projected with the shot's own 2.5-D camera (Kam: the plate camera + parallax that
follows the depth of each point, so object, cord, shadow and floor move as one), rasterised into buffers at 2x, and then drawn like a
cel: flat tones with hard edges, and ink from the depth gaps, its weight tapering where a fold runs out.  All texture and line
pressure is read in object space, so nothing boils while the camera drifts."""
import os, math
import numpy as np, cv2
from numba import njit, prange
from motor import W, H, onbellek
from motor.paint import rgb, f32, smooth

SS = 2


def cached32(name, fn):
    """float32 cache of a dict of arrays (cache/esya_<name>.npz)"""
    p = onbellek.not_al('cache/esya_%s.npz' % name)
    if os.path.exists(p):
        z = np.load(p); return {k: z[k] for k in z.files}
    a = fn(); onbellek.npz_yaz(p, **a); return {k: np.asarray(v) for k, v in a.items()}


# ------------------------------------------------------------------ camera
class Kam:
    """the shot camera for one frame: plate projection, then pan / zoom scaled by the parallax factor k = dk / depth"""
    def __init__(self, pcam, c0, cur, dk, kmin=.45):
        self.p, self.c0, self.cur, self.dk, self.kmin = pcam, np.asarray(c0, float), cur, dk, kmin

    def _view(self, P2, k):
        k = np.asarray(k, float)
        cx = self.c0[0] + (self.cur[0] - self.c0[0]) * k; cy = self.c0[1] + (self.cur[1] - self.c0[1]) * k; z = 1 + (self.cur[2] - 1) * k
        return np.stack([(P2[..., 0] - cx) * z + W / 2, (P2[..., 1] - cy) * z + H / 2], -1)

    def k(self, d): return np.maximum(self.kmin, self.dk / np.maximum(d, .2))

    def __call__(self, P):
        """world (n, 3) -> screen (n, 2)"""
        P = np.asarray(P, float); return self._view(self.p(P), self.k(self.p.depth(P)))

    def full(self, P):
        P = np.asarray(P, float); d = self.p.depth(P); return self._view(self.p(P), self.k(d)), d

    def scale(self, P):
        d = float(self.p.depth(np.asarray(P, float))); return self.p.f / d * (1 + (self.cur[2] - 1) * float(self.k(d)))

    def rows(self):
        """per screen row: the floor's plate row, parallax k and depth there (rows above the far floor keep the plate's kmin)"""
        yw = np.geomspace(.30, 40., 900) + self.p.e[1]; P = np.c_[np.full(900, self.p.e[0]), yw, np.zeros(900)]
        d = self.p.depth(P); py = self.p(P)[:, 1]; k = self.k(d)
        sy = self._view(np.c_[np.zeros(900), py], k)[:, 1]
        o = np.argsort(sy); ys = np.arange(H, dtype=float)
        PY = np.interp(ys, sy[o], py[o]); KK = np.interp(ys, sy[o], k[o]); DD = np.interp(ys, sy[o], d[o]); YW = np.interp(ys, sy[o], yw[o])
        top = ys < sy[o][0]                                                     # above the horizon of the table: the far plate
        z = 1 + (self.cur[2] - 1) * self.kmin; cy = self.c0[1] + (self.cur[1] - self.c0[1]) * self.kmin
        PY[top] = (ys[top] - H / 2) / z + cy; KK[top] = self.kmin; DD[top] = 40.; YW[top] = 40.
        return PY, KK, DD, YW

    def floor_maps(self):
        """remap grids (plate x, plate y) and world (x, y) of the floor for every screen pixel"""
        PY, KK, DD, YW = self.rows(); xs = np.arange(W, dtype=float)
        z = 1 + (self.cur[2] - 1) * KK; cx = self.c0[0] + (self.cur[0] - self.c0[0]) * KK
        mx = ((xs[None] - W / 2) / z[:, None] + cx[:, None]).astype(f32); my = np.repeat(PY[:, None], W, 1).astype(f32)
        wx = self.p.e[0] + (mx - self.p.cx) * (DD / self.p.f)[:, None]
        return mx, my, wx.astype(f32), np.repeat(YW[:, None], W, 1).astype(f32), DD


# ------------------------------------------------------------------ rasteriser
@njit(cache=True, parallel=True, fastmath=True)
def _raster(V, Z, F, U, tex, thr, su, sv, w, h, tid, zb, b1, b2, id0, bands):
    """z-buffer of triangles F (m, 3) with screen verts V (n, 2) and depth Z into tid / zb / barycentrics; where tex (burn field over
    uv) is below thr the cloth is gone"""
    th, tw = tex.shape
    use = thr > -1e8
    for b in prange(bands):
        y0b = h * b // bands; y1b = h * (b + 1) // bands
        for m in range(F.shape[0]):
            i, j, k = F[m, 0], F[m, 1], F[m, 2]
            ax, ay = V[i, 0], V[i, 1]; bx, by = V[j, 0], V[j, 1]; cx, cy = V[k, 0], V[k, 1]
            ylo = max(y0b, int(math.ceil(min(ay, by, cy) - .5))); yhi = min(y1b - 1, int(math.floor(max(ay, by, cy) - .5)))
            if ylo > yhi: continue
            xlo = max(0, int(math.ceil(min(ax, bx, cx) - .5))); xhi = min(w - 1, int(math.floor(max(ax, bx, cx) - .5)))
            if xlo > xhi: continue
            ar = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
            if abs(ar) < 1e-9: continue
            ia = 1. / ar
            for y in range(ylo, yhi + 1):
                py = y + .5
                for x in range(xlo, xhi + 1):
                    px = x + .5
                    w1 = ((px - ax) * (cy - ay) - (py - ay) * (cx - ax)) * ia
                    w2 = ((bx - ax) * (py - ay) - (by - ay) * (px - ax)) * ia
                    w0 = 1. - w1 - w2
                    if w0 < -1e-6 or w1 < -1e-6 or w2 < -1e-6: continue
                    z = w0 * Z[i] + w1 * Z[j] + w2 * Z[k]
                    if z >= zb[y, x]: continue
                    if use:
                        tu = (w0 * U[i, 0] + w1 * U[j, 0] + w2 * U[k, 0]) * su; tv = (w0 * U[i, 1] + w1 * U[j, 1] + w2 * U[k, 1]) * sv
                        tu = min(max(tu, 0.), tw - 1.001); tv = min(max(tv, 0.), th - 1.001)
                        iu = int(tu); iv = int(tv); fu = tu - iu; fv = tv - iv
                        q = (tex[iv, iu] * (1 - fu) + tex[iv, iu + 1] * fu) * (1 - fv) + (tex[iv + 1, iu] * (1 - fu) + tex[iv + 1, iu + 1] * fu) * fv
                        if q < thr: continue
                    zb[y, x] = z; tid[y, x] = id0 + m; b1[y, x] = w1; b2[y, x] = w2


@njit(cache=True, parallel=True, fastmath=True)
def _interp(tid, b1, b2, F, A, out):
    h, w = tid.shape; n = A.shape[1]
    for y in prange(h):
        for x in range(w):
            t = tid[y, x]
            if t < 0: continue
            i, j, k = F[t, 0], F[t, 1], F[t, 2]; w1 = b1[y, x]; w2 = b2[y, x]; w0 = 1. - w1 - w2
            for c in range(n): out[y, x, c] = w0 * A[i, c] + w1 * A[j, c] + w2 * A[k, c]


class Buf:
    """buffers over the screen rectangle [x0, x1) x [y0, y1) at SS samples per px; meshes are added one by one"""
    def __init__(self, x0=0, y0=0, x1=W, y1=H, ss=SS):
        self.x0, self.y0, self.x1, self.y1, self.ss = int(x0), int(y0), int(x1), int(y1), ss
        self.w, self.h = (self.x1 - self.x0) * ss, (self.y1 - self.y0) * ss
        self.tid = np.full((self.h, self.w), -1, np.int32); self.zb = np.full((self.h, self.w), 1e9, f32)
        self.b1 = np.zeros((self.h, self.w), f32); self.b2 = np.zeros((self.h, self.w), f32)
        self.F, self.n, self.nv, self.parts = [], 0, 0, []
        self.A = []

    def add(self, name, V, Z, F, attrs, burn=None):
        """V screen px, Z depth, attrs (n, c) float32; burn = (texture, threshold, uv (n, 2), su, sv)"""
        v = (np.asarray(V, f32) - np.array([self.x0, self.y0], f32)) * self.ss
        if burn is None: tex, thr, U, su, sv = np.zeros((2, 2), f32), -1e9, np.zeros((len(v), 2), f32), 0., 0.
        else: tex, thr, U, su, sv = burn
        F = np.ascontiguousarray(F, np.int32)
        _raster(np.ascontiguousarray(v, f32), np.ascontiguousarray(Z, f32), F, np.ascontiguousarray(U, f32), np.ascontiguousarray(tex, f32),
                float(thr), float(su), float(sv), self.w, self.h, self.tid, self.zb, self.b1, self.b2, self.n, 8)
        self.parts.append((name, self.n, self.n + len(F))); self.F.append(F + self.nv); self.A.append(np.asarray(attrs, f32)); self.n += len(F); self.nv += len(v)
        return self

    def mask(self, name):
        for q, a, b in self.parts:
            if q == name: return (self.tid >= a) & (self.tid < b)
        return np.zeros_like(self.tid, bool)

    def attrs(self):
        F = np.vstack(self.F); A = np.vstack(self.A); out = np.zeros((self.h, self.w, A.shape[1]), f32)
        _interp(self.tid, self.b1, self.b2, F, np.ascontiguousarray(A), out); return out

    def down(self, L):
        """box average of a (h, w, c) buffer back to screen px"""
        return cv2.resize(L, (self.w // self.ss, self.h // self.ss), interpolation=cv2.INTER_AREA)

    def place(self, L):
        """screen-px patch -> full frame array"""
        out = np.zeros((H, W) + L.shape[2:], f32); out[self.y0:self.y1, self.x0:self.x1] = L; return out


# ------------------------------------------------------------------ ink from depth gaps
@njit(cache=True, parallel=True, fastmath=True)
def _gaps(z, pid, g0, out):
    """occluding side of every depth gap (or part change): gap in metres, 0 elsewhere"""
    h, w = z.shape
    for y in prange(h):
        for x in range(w):
            a = z[y, x]
            if a > 1e8: continue
            m = 0.
            for d in range(4):
                xx = x + (1 if d == 0 else -1 if d == 1 else 0); yy = y + (1 if d == 2 else -1 if d == 3 else 0)
                if xx < 0 or yy < 0 or xx >= w or yy >= h: continue
                g = z[yy, xx] - a
                if g > 1e8: g = 1.
                elif pid[yy, xx] != pid[y, x] and g > -.0004: g = max(g, 2.5 * g0)
                if g > m: m = g
            if m > g0: out[y, x] = m


def ink(buf, pid, press, gmin=.004, gfull=.03, w=(1.2, 4.6), sil=None, nmin=26):
    """ink coverage (h, w) 0..1 and the label image of the nearest edge pixel.  pid = int part id per pixel (a change of part draws a
    line), press = line-pressure factor per pixel (object space), w = (thinnest, full) width in screen px, sil = extra factor where the
    line borders the background"""
    E = np.zeros_like(buf.zb); _gaps(buf.zb, pid.astype(np.int32), gmin, E)
    m = (E > 0).astype(np.uint8); nc, cl, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)                 # crumbs of line are noise, not drawing
    m = ((st[:, cv2.CC_STAT_AREA] >= nmin) & (np.arange(nc) > 0))[cl]
    if not m.any(): return np.zeros_like(E), None, None
    fm = m.astype(f32); E = np.where(m, np.minimum(E, 1.), 0); Es = cv2.GaussianBlur(np.minimum(E, gfull * 1.6), (0, 0), 5.) / np.maximum(cv2.GaussianBlur(fm, (0, 0), 5.), 1e-3)
    t = np.clip((Es - gmin) / (gfull - gmin), 0, 1) ** .75                                          # weight follows the gap, evened along the line
    ww = (w[0] + (w[1] - w[0]) * t) * press
    if sil is not None: ww = np.where(E > .9, ww * sil, ww)
    d, lab = cv2.distanceTransformWithLabels((~m).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.nonzero(m); lut_w = np.zeros(lab.max() + 1, f32); lut_i = np.zeros(lab.max() + 1, np.int32)
    lut_w[lab[ys, xs]] = ww[ys, xs]; lut_i[lab[ys, xs]] = pid[ys, xs]
    hw = lut_w[lab] * .5 * buf.ss
    return np.clip(hw - d + .5, 0, 1).astype(f32), lut_i[lab], d


# ------------------------------------------------------------------ light: shadow maps, sky visibility, planar shadows
def _basis(L):
    L = np.asarray(L, float); L = L / np.linalg.norm(L); a = np.array([0., 0., 1.]) if abs(L[2]) < .9 else np.array([1., 0., 0.])
    r = np.cross(a, L); r /= np.linalg.norm(r); return r, np.cross(L, r), L


class ShadowMap:
    """orthographic depth map from direction L (pointing to the light)"""
    def __init__(self, meshes, L, res=.0010, pad=.01):
        self.r, self.u, self.L = _basis(L); P = np.vstack([p for p, _ in meshes]); q = np.c_[P @ self.r, P @ self.u]
        self.o = q.min(0) - pad; self.res = res; s = np.ceil((q.max(0) + pad - self.o) / res).astype(int)
        z = np.full((s[1], s[0]), 1e9, f32); t = np.full(z.shape, -1, np.int32); b1 = np.zeros_like(z); b2 = np.zeros_like(z)
        for p, F in meshes:
            v = (np.c_[p @ self.r, p @ self.u] - self.o) / res
            _raster(v.astype(f32), (-(p @ self.L)).astype(f32), np.ascontiguousarray(F, np.int32), np.zeros((len(p), 2), f32), np.zeros((2, 2), f32), -1e9, 0., 0.,
                    int(s[0]), int(s[1]), t, z, b1, b2, 0, 8)
        self.z = z

    def lit(self, P, bias=.002, soft=1.):
        """1 lit .. 0 shadowed at world points (..., 3); 3x3 PCF then a steep step for a clean hard edge"""
        P = np.asarray(P, f32); sh = P.shape[:-1]; Q = P.reshape(-1, 3)
        x = ((Q @ self.r.astype(f32) - self.o[0]) / self.res - .5).astype(f32); y = ((Q @ self.u.astype(f32) - self.o[1]) / self.res - .5).astype(f32)
        d = -(Q @ self.L.astype(f32)) - bias
        n = x.size; k = int(math.ceil(n / 4096.)); pad = k * 4096 - n
        xx = np.pad(x, (0, pad), constant_values=-9).reshape(k, 4096); yy = np.pad(y, (0, pad), constant_values=-9).reshape(k, 4096)
        acc = np.zeros(n, f32)
        offs = [(0, 0)] if soft <= 0 else [(i * soft, j * soft) for i in (-1, 0, 1) for j in (-1, 0, 1)]
        for ox, oy in offs:
            s = cv2.remap(self.z, xx + f32(ox), yy + f32(oy), cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT, borderValue=1e9).reshape(-1)[:n]
            acc += (d <= s)
        return (acc / len(offs)).reshape(sh)


def sky_vis(meshes, points, n=72, seed=3, res=.003, bias=.004, zmin=.12):
    """share of the upper hemisphere (cosine weighted) that each point sees past the meshes: soft contact darkness"""
    r = np.random.default_rng(seed); out = np.zeros(len(points), f32); pts = np.asarray(points, float)
    for i in range(n):
        u = (i + .5) / n; ph = i * 2.399963; s = math.sqrt(u); L = np.array([s * math.cos(ph), s * math.sin(ph), max(zmin, math.sqrt(1 - u))]); L /= np.linalg.norm(L)
        out += ShadowMap(meshes, L, res).lit(pts, bias, 0)
    return out / n


class Yer:
    """a floor map over world [x0, x1] x [y0, y1] (top-down, res m per px) sampled back through the floor of the frame"""
    def __init__(self, x0=-.7, x1=1.5, y0=-1.15, y1=.25, res=.0015):
        self.x0, self.y0, self.res = x0, y0, res; self.w, self.h = int((x1 - x0) / res), int((y1 - y0) / res)

    def empty(self): return np.zeros((self.h, self.w), f32)

    def points(self, q=1):
        x = self.x0 + (np.arange(0, self.w, q) + .5) * self.res; y = self.y0 + (np.arange(0, self.h, q) + .5) * self.res
        X, Y = np.meshgrid(x, y); return np.stack([X, Y, np.zeros_like(X)], -1)

    def shadow(self, meshes, L=None, at=None):
        """planar shadow of the meshes for a light direction L (to the light) or a point light at `at`"""
        z = np.full((self.h, self.w), 1e9, f32); t = np.full(z.shape, -1, np.int32); b1 = np.zeros_like(z); b2 = np.zeros_like(z)
        for P, F in meshes:
            P = np.asarray(P, float)
            if at is None: q = P[:, :2] - np.outer(P[:, 2] / L[2], np.asarray(L, float)[:2]); ok = np.ones(len(P), bool)
            else:
                a = np.asarray(at, float); ok = P[:, 2] < a[2] - .012; s = a[2] / np.maximum(a[2] - P[:, 2], .012); q = a[:2] + (P[:, :2] - a[:2]) * s[:, None]
            v = (q - [self.x0, self.y0]) / self.res; f = np.ascontiguousarray(F, np.int32); f = np.ascontiguousarray(f[ok[f].all(1)])
            v = np.clip(v, -4000, 8000)
            if len(f): _raster(v.astype(f32), np.zeros(len(P), f32), f, np.zeros((len(P), 2), f32), np.zeros((2, 2), f32), -1e9, 0., 0., self.w, self.h, t, z, b1, b2, 0, 8)
        return (t >= 0).astype(f32)

    def sample(self, M, wx, wy, border=0.):
        return cv2.remap(M, ((wx - self.x0) / self.res - .5).astype(f32), ((wy - self.y0) / self.res - .5).astype(f32), cv2.INTER_LINEAR,
                         borderMode=cv2.BORDER_CONSTANT, borderValue=border)


# ------------------------------------------------------------------ meshes
def grid_faces(nu, nv):
    i = np.arange(nu * nv).reshape(nv, nu); a, b, c, d = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel()
    return np.vstack([np.c_[a, b, c], np.c_[a, c, d]]).astype(np.int32)


def vnormals(P, F):
    n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = np.zeros_like(P)
    for k in range(3): np.add.at(N, F[:, k], n)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)


def tube(C, r, m=7, cap=True):
    """a tube mesh along the 3-D polyline C (n, 3) with radius r (scalar or per point) -> P, F, N, s (arc length per vertex)"""
    C = np.asarray(C, float); n = len(C); r = np.broadcast_to(np.asarray(r, float), (n,)); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12
    a = np.cross(T[0], [0, 0, 1.]); a = a if np.linalg.norm(a) > .1 else np.cross(T[0], [1., 0, 0]); a /= np.linalg.norm(a); A_ = []
    for i in range(n):
        a = a - T[i] * np.dot(a, T[i]); a /= np.linalg.norm(a) + 1e-12; A_.append(a)
    A_ = np.array(A_); B_ = np.cross(T, A_); th = np.arange(m) / m * 2 * math.pi
    N = A_[:, None] * np.cos(th)[None, :, None] + B_[:, None] * np.sin(th)[None, :, None]; P = C[:, None] + N * r[:, None, None]
    s = np.repeat(np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))][:, None], m, 1)
    i = np.arange(n * m).reshape(n, m); j = np.roll(i, -1, 1)
    F = np.vstack([np.c_[i[:-1].ravel(), j[:-1].ravel(), j[1:].ravel()], np.c_[i[:-1].ravel(), j[1:].ravel(), i[1:].ravel()]]).astype(np.int32)
    return P.reshape(-1, 3), F, N.reshape(-1, 3), s.ravel()


def merge(parts):
    """[(P, F, ...arrays)] -> one mesh with concatenated arrays"""
    k = 0; out = [[] for _ in parts[0]]
    for q in parts:
        for c, a in enumerate(q): out[c].append(a + k if c == 1 else a)
        k += len(q[0])
    return [np.concatenate(o) for o in out]


# ------------------------------------------------------------------ object-space noise (stable texture)
@njit(cache=True)
def _hh(i, j, k, s):
    n = (i * 73856093) ^ (j * 19349663) ^ (k * 83492791) ^ (s * 2654435761)
    n = (n ^ (n >> 13)) * 1274126177; n = n & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.


@njit(cache=True, parallel=True, fastmath=True)
def vnoise3(P, sc, seed):
    """value noise 0..1 at points (n, 3) * sc (sc = 3 factors)"""
    n = P.shape[0]; out = np.empty(n, np.float32)
    for q in prange(n):
        x = P[q, 0] * sc[0]; y = P[q, 1] * sc[1]; z = P[q, 2] * sc[2]
        i = int(math.floor(x)); j = int(math.floor(y)); k = int(math.floor(z)); a = x - i; b = y - j; c = z - k
        a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); c = c * c * (3 - 2 * c); v = 0.
        for di in range(2):
            for dj in range(2):
                for dk in range(2):
                    v += (a if di else 1 - a) * (b if dj else 1 - b) * (c if dk else 1 - c) * _hh(i + di, j + dj, k + dk, seed)
        out[q] = v
    return out


def n3(P, sc, seed=0):
    P = np.asarray(P, f32); s = np.broadcast_to(np.asarray(sc, float), (3,)).astype(np.float64).copy()
    return vnoise3(np.ascontiguousarray(P.reshape(-1, 3)), s, seed).reshape(P.shape[:-1])


# ------------------------------------------------------------------ per-pixel kernels of the drawing (compiled twins of plain numpy steps)
FIRE1, FIRE2, GLOSS = (np.array(rgb(c), np.float64) for c in ('#ff9440', '#ff7a24', '#ffe2a0'))


@njit(cache=True, fastmath=True)
def _sm(a, b, x):
    t = (x - a) / (b - a); t = 0. if t < 0 else 1. if t > 1 else t; return t * t * (3 - 2 * t)


@njit(cache=True, parallel=True, fastmath=True)
def tone(N, key, lit, ao, cl, bron, lens, X, alb, TB, TC, fp, fire, trans, charm, em, out):
    """flat cel tone of every pixel (0 deep .. 3 lit) from the key light, then the small fire in hard warm steps and its glow through cloth"""
    for q in prange(len(N)):
        lam = N[q, 0] * key[0] + N[q, 1] * key[1] + N[q, 2] * key[2]; lb = N[q, 0] * lens[0] + N[q, 1] * lens[1] + N[q, 2] * lens[2]; c = cl[q]
        if bron[q]: t = 3 if lb > .80 else 2 if lb > .45 else 1
        else:
            t = 1
            if lit[q]: t = 3 if lam > (.62 if c else .66) else 2 if lam > (.12 if c else .20) else 1
            if ao[q] < .30 and t == 1: t = 0
            if ao[q] < .16 and t > 1: t = 1
        dx, dy, dz = fp[0] - X[q, 0], fp[1] - X[q, 1], fp[2] - X[q, 2]; r = math.sqrt(dx * dx + dy * dy + dz * dz); nl = (N[q, 0] * dx + N[q, 1] * dy + N[q, 2] * dz) / max(r, 1e-4)
        I = fire / (1 + (r / .115) ** 2); g = I * min(1., max(0., nl * 1.15 + .12)); st = (.34 * _sm(.050, .058, g) + .42 * _sm(.155, .170, g) + .55 * _sm(.36, .385, g)) * (.45 + .55 * _sm(.1, .4, ao[q]))
        tr = trans[q] * .62 * I * min(1., max(0., -nl + .25)) * _sm(.05, .30, ao[q]); gl = _sm(.955, .975, lb) * .55 if bron[q] else 0.; k = 1 - .35 * charm[q] * (t < 2)
        for i in range(3):
            tn = TC[t, i] if c else TB[t, i]
            out[q, i] = (alb[q, i] * (tn + st * FIRE1[i] + tr * FIRE2[i]) + gl * GLOSS[i]) * k + em[q, i]


@njit(cache=True, parallel=True, fastmath=True)
def compose(slot, col, em, tid, pid, own, inkm, m1, m2, isv, inkc, r1, r2, ss, outL, outE):
    """rim light, ink and split into two layers (0 veil, 1 toy), box-averaged to screen px; ink fades where the ember line glows"""
    h, w = outL.shape[1], outL.shape[2]; f = 1. / (ss * ss)
    for y in prange(h):
        for x in range(w):
            for j in range(ss):
                for i in range(ss):
                    yy, xx = y * ss + j, x * ss + i; s = slot[yy, xx]; hot = 0.; ly = 1; ka = 0.
                    if s >= 0:
                        ly = 0 if isv[pid[yy, xx]] else 1; hot = min(1., max(em[s, 0], em[s, 1], em[s, 2]) * 1.4); ka = 1.
                    ik = inkm[yy, xx] * .94 * (1 - hot); lk = (0 if isv[own[yy, xx]] else 1) if ik > 0 else ly
                    if ka > 0:
                        k = 1 - ik if lk == ly else 1.
                        a, b = .75 * m1[yy, xx], .70 * m2[yy, xx]
                        for c in range(3): outL[ly, y, x, c] += ((col[s, c] * (1 - a) + r1[c] * a) * (1 - b) + r2[c] * b) * k * f; outE[y, x, c] += em[s, c] * f
                        outL[ly, y, x, 3] += k * f
                    if ik > 0:
                        for c in range(3): outL[lk, y, x, c] += inkc[c] * ik * f
                        outL[lk, y, x, 3] += ik * f
