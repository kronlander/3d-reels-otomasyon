"""koy_kit: the painter behind the burning village (kr/koy_*.py, shot k3).

Same stand and projection as kr.set_village (metres, +X right, +Y forward, +Z up, camera at z = 7 looking level), but every flat piece
is drawn into four buffers at once, back to front:
  A  albedo (cel fills)      K  ink and hot edges      E  emission (fire seen through openings)      I  face id, not anti-aliased
Afterwards the id buffer gives each pixel its plane, so the light of the fires is worked out per pixel in the world: distance, facing and
a real shadow ray against the other houses and trees.  The light is cut into four cel tones, the fills are restated in gouache strokes
that never cross a face (motor.paint.repaint, lab = id), and the ink goes on top."""
import math
from motor import hizli
import cairo
import numpy as np, cv2
from numba import njit, prange
from motor.paint import rgb, f32, fbm, repaint, smooth
from motor.ink import Cel
from .set_kit import M, PW, PH

EYE = np.array([0., 0., 7.0]); FOC = 1100.; CX, CY = 960. + M, 470. + M
INK = '#16090d'
Q = 2                                                            # working resolution = Q x plate

# cel tones of fire light on a white wall: none, reached, lit, close
TONE = np.array([[.150, .092, .140], [.375, .160, .130], [.780, .345, .165], [1.10, .640, .300]], f32)
HAZE = rgb('#4a1a1a')


def proj(P):
    P = np.asarray(P, float); d = P - EYE
    return np.stack([CX + FOC * d[..., 0] / d[..., 1], CY - FOC * d[..., 2] / d[..., 1]], -1)


def kpx(y):
    """px per metre at distance y"""
    return FOC / max(1., float(y))


class Face:
    """a flat piece in the world: origin o, unit axes eu, ev (metres).  px(uv) -> plate px"""
    def __init__(self, sc, fid, o, eu, ev, poly=None):
        self.sc, self.id, self.o, self.eu, self.ev, self.poly = sc, fid, np.asarray(o, float), np.asarray(eu, float), np.asarray(ev, float), poly

    def w3(self, uv):
        uv = np.asarray(uv, float).reshape(-1, 2); return self.o + uv[:, :1] * self.eu + uv[:, 1:2] * self.ev

    def px(self, uv): return proj(self.w3(uv))

    def fill(self, uv, col, alpha=1.): self.sc.A.fill(self.px(uv), col, alpha); return self

    def line(self, uv, w, col=INK, taper=(.15, .15), seed=0, alpha=1., tremor=.35):
        P = self.px(uv); self.sc.K.line(P, w, col, taper=taper, seed=seed, alpha=alpha, tremor=tremor); return self

    def clip(self, uv=None):
        P = self.px(self.poly if uv is None else uv)
        for c in (self.sc.A, self.sc.K, self.sc.E): c.clip(P)
        return self

    def unclip(self):
        for c in (self.sc.A, self.sc.K, self.sc.E): c.unclip()
        return self


class Scene:
    def __init__(self):
        self.A, self.K, self.E = Cel(PW, PH, ss=Q), Cel(PW, PH, ss=Q), Cel(PW, PH, ss=Q)
        self.Is = cairo.ImageSurface(cairo.FORMAT_RGB24, PW * Q, PH * Q); self.Ic = cairo.Context(self.Is); self.Ic.scale(Q, Q)
        self.Ic.set_antialias(cairo.ANTIALIAS_NONE)
        self.pl = [(0., 1., 0., 1e6)]; self.kind = [1]                # id 0 = nothing

    # ---- registering and erasing
    def _reg(self, n, o, kind):
        n = np.asarray(n, float); n = n / max(1e-9, np.linalg.norm(n)); self.pl.append((n[0], n[1], n[2], float(n @ np.asarray(o, float)))); self.kind.append(kind)
        return len(self.pl) - 1

    def _id(self, P, fid):
        c = self.Ic; c.new_path()
        for i, (x, y) in enumerate(np.asarray(P).tolist()): (c.move_to if i == 0 else c.line_to)(x, y)
        c.close_path(); c.set_source_rgb((fid >> 16 & 255) / 255., (fid >> 8 & 255) / 255., (fid & 255) / 255.); c.fill()

    def _wipe(self, P):
        for C in (self.K, self.E):
            C.ctx.set_operator(cairo.OPERATOR_DEST_OUT); C.fill(P, '#000000'); C.ctx.set_operator(cairo.OPERATOR_OVER)

    # ---- pieces
    def face(self, o, eu, ev, uv, col, n=None, kind=0):
        """a lit flat piece.  kind 0 = lit by the fires, 1 = the colour is final (openings, trees, beams)"""
        eu, ev = np.asarray(eu, float), np.asarray(ev, float); n = np.cross(eu, ev) if n is None else np.asarray(n, float)
        fid = self._reg(n, o, kind); F = Face(self, fid, o, eu, ev, uv); P = F.px(uv)
        self._wipe(P); self.A.fill(P, col); self._id(P, fid); return F

    def poly3(self, P3, col, n, kind=0):
        """a lit flat piece from world points"""
        P3 = np.asarray(P3, float); fid = self._reg(n, P3[0], kind); P = proj(P3); self._wipe(P); self.A.fill(P, col); self._id(P, fid); return P

    def card(self, P, y, col, wipe=True):
        """a final-colour piece standing at distance y, given in plate px"""
        fid = self._reg((0, -1, 0), (0, y, 0), 1)
        if wipe: self._wipe(P)
        self.A.fill(P, col); self._id(P, fid); return fid

    def glow(self, P, p0, p1, stops):
        """emission over a piece (plate px)"""
        self.E.grad(P, p0, p1, stops)

    # ---- buffers
    def ids(self):
        self.Is.flush(); b = np.frombuffer(self.Is.get_data(), np.uint8).reshape(PH * Q, self.Is.get_stride())[:, :PW * Q * 4].reshape(PH * Q, PW * Q, 4)
        return (b[..., 2].astype(np.int32) << 16) | (b[..., 1].astype(np.int32) << 8) | b[..., 0].astype(np.int32)

    @staticmethod
    def raw(C):
        b = C._buf()[:, :PW * Q * 4].reshape(PH * Q, PW * Q, 4).astype(f32) / 255.; return b[..., [2, 1, 0, 3]]


# ------------------------------------------------------------------------------------------------------------------ light
@njit(cache=True, fastmath=True)
def _hit(px, py, pz, dx, dy, dz, B, skip):
    """does the segment P + t d (0 < t < 1) meet one of the turned boxes B (cx, cy, cos, sin, ha, hb, z0, z1, owner)?"""
    for k in range(B.shape[0]):
        if int(B[k, 8]) == skip: continue
        c, s = B[k, 2], B[k, 3]; qx, qy = px - B[k, 0], py - B[k, 1]
        a, b = qx * c + qy * s, -qx * s + qy * c; da, db = dx * c + dy * s, -dx * s + dy * c
        t0, t1 = .012, .985; ok = True
        for p, d, lo, hi in ((a, da, -B[k, 4], B[k, 4]), (b, db, -B[k, 5], B[k, 5]), (pz, dz, B[k, 6], B[k, 7])):
            if abs(d) < 1e-9:
                if p < lo or p > hi: ok = False; break
            else:
                u, v = (lo - p) / d, (hi - p) / d
                if u > v: u, v = v, u
                if u > t0: t0 = u
                if v < t1: t1 = v
                if t0 >= t1: ok = False; break
        if ok: return True
    return False


@njit(cache=True, fastmath=True)
def _sum(px, py, pz, nx, ny, nz, Lt, B):
    tot = 0.
    for i in range(Lt.shape[0]):
        dx, dy, dz = Lt[i, 0] - px, Lt[i, 1] - py, Lt[i, 2] - pz; d2 = dx * dx + dy * dy + dz * dz; d = math.sqrt(d2) + 1e-9
        nl = (nx * dx + ny * dy + nz * dz) / d
        if nl <= 0.: continue
        c = Lt[i, 3] * nl ** .75 / (1. + d2 / (Lt[i, 4] * Lt[i, 4]))
        if c < .012: continue
        if _hit(px + nx * .06, py + ny * .06, pz + nz * .06, dx, dy, dz, B, int(Lt[i, 5])): continue
        tot += c
    return tot


@njit(cache=True, fastmath=True, parallel=True)
def _light(ids, pl, kind, Lt, B, cx, cy, foc, ez, q, out, dep):
    h, w = ids.shape
    for y in prange(h):
        dz = -((y + .5) / q - cy) / foc
        for x in range(w):
            i = ids[y, x]
            if i == 0: dep[y, x] = 1e6; continue
            dx = ((x + .5) / q - cx) / foc; nx, ny, nz, d = pl[i, 0], pl[i, 1], pl[i, 2], pl[i, 3]
            den = nx * dx + ny + nz * dz
            if abs(den) < 1e-7: dep[y, x] = 1e6; continue
            s = (d - nz * ez) / den; dep[y, x] = s
            if kind[i] == 1 or s <= 0: continue
            if nx * dx + ny + nz * dz > 0: nx, ny, nz = -nx, -ny, -nz
            out[y, x] = _sum(dx * s, s, ez + dz * s, nx, ny, nz, Lt, B)


def light_at(P, n, Lt, B):
    n = np.asarray(n, float); n = n / np.linalg.norm(n); return _sum(*[float(v) for v in P], *[float(v) for v in n], Lt, B)


def cel_tone(L, nz):
    """light amount -> weights along the four tones, hard edges with a painted wobble (nz ~ unit noise)"""
    e = L * (1 + .07 * nz)
    w = lambda a, k: np.clip((e - a) / (a * k) + .5, 0, 1)
    return w(.050, .22), w(.190, .20), w(.62, .22)


def develop(sc, Lt, B, seed=0, sizes=(9, 4.5, 2.4), paint=.75, haze0=26., hazek=95., hazemax=.62, ink_far=1.):
    """buffers -> (premult RGBA plate (PH, PW), fire share 0..1 (PH, PW), depth (PH*Q, PW*Q))"""
    ids = sc.ids(); h, w = ids.shape; L = np.zeros((h, w), f32); dep = np.full((h, w), 1e6, f32)
    pl = np.array(sc.pl, np.float64); kind = np.array(sc.kind, np.int64)
    _light(ids, pl, kind, np.ascontiguousarray(Lt, np.float64), np.ascontiguousarray(B, np.float64), CX, CY, FOC, EYE[2], float(Q), L, dep)
    A = sc.raw(sc.A); a = A[..., 3]; alb = A[..., :3] / np.maximum(a, 1e-3)[..., None]
    nz = cv2.resize(fbm(h // 2, w // 2, (90, 30, 9), (1, .5, .45), seed + 3), (w, h), interpolation=cv2.INTER_LINEAR)
    k1, k2, k3 = cel_tone(L, nz); lit = kind[ids] != 1
    T = np.empty((h, w, 3), f32)
    for c in range(3):
        t = TONE[0, c] + (TONE[1, c] - TONE[0, c]) * k1; t = t + (TONE[2, c] - t) * k2; T[..., c] = t + (TONE[3, c] - t) * k3
    T *= (.90 + .20 * np.clip(L, 0, 1.4))[..., None]                                   # a little fall-off inside a tone
    col = np.where(lit[..., None], alb * T, alb); base = np.where(lit[..., None], alb * TONE[0] * .92, alb)
    hz = np.clip(1 - np.exp(-np.clip(dep - haze0, 0, None) / hazek), 0, hazemax) * (dep < 1e5)
    col = col * (1 - hz[..., None]) + HAZE * hz[..., None]; base = base * (1 - hz[..., None]) + HAZE * hz[..., None]
    share = np.clip((col - base).sum(-1) / np.maximum(col.sum(-1), 1e-3), 0, 1)
    dn = lambda z: cv2.resize(z.astype(f32), (PW, PH), interpolation=cv2.INTER_AREA)
    a1 = dn(a); col = dn(col * a[..., None]) / np.maximum(a1, 1e-3)[..., None]; share = dn(share * a) / np.maximum(a1, 1e-3)
    if paint > 0:                                                                       # gouache, inside each face only
        g = cv2.GaussianBlur(col, (0, 0), .8); lab = np.where(kind[ids] == 2, 1, ids)[::Q, ::Q].copy(); msk = (a1 > .2).astype(f32)
        p = repaint(g, sizes, seed=seed + 1, lab=lab, mask=msk, thr=(0, .006, .010), density=.9, jit=(.006, .03, .035), op=.75, dry=.2, curve=.35)
        col = col * (1 - paint) + p * paint
    K = sc.K.layer(PH, PW); E = sc.E.layer(PH, PW)
    if ink_far < 1: K = K * ink_far
    E = E * a1[..., None]
    out = hizli.ustune(col, K); out = hizli.ustune(out, E)
    share = np.maximum(share * (1 - K[..., 3]), E[..., 3])
    return np.dstack([out * a1[..., None], a1]).astype(f32), share.astype(f32), dep


def in_front(dep, d, box):
    """anti-aliased share of plate pixels (inside box x0, y0, x1, y1) covered by something nearer than d -> uint8 patch"""
    x0, y0, x1, y1 = box; m = (dep[y0 * Q:y1 * Q, x0 * Q:x1 * Q] < d).astype(f32) * 255.
    return cv2.resize(m, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA).astype(np.uint8)
