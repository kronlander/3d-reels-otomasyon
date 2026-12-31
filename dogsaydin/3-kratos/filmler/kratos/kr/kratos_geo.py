"""Kratos geometry (helper of kr/kratos.py): the head shell (head3 + heavy brow ridge), torso shell, surface bands, procedural cel planes.
Everything is authored in head3 FRONT coordinates (x right = the character's LEFT, y up, eye line y=0, chin y=-1, skull top y=+1, z toward the
viewer at yaw 0) and projected through a rotation R + head3 perspective.  Cached geometry lives in module dicts (static per process)."""
import numpy as np, math, cv2
from motor.head3 import Head
from motor.kit import contours
from motor.karakter import cr3

f32 = np.float32

# ------------------------------------------------------------------ head: broad angular jaw, square cross-sections, big skull
KA = [(-1.0, .29), (-.97, .40), (-.92, .50), (-.85, .59), (-.75, .655), (-.63, .69), (-.48, .71), (-.28, .712), (-.05, .72), (.15, .725), (.35, .722), (.6, .70), (.8, .585), (.93, .37), (1.0, .05)]
KF = [(-1.0, .66), (-.93, .74), (-.82, .765), (-.66, .78), (-.48, .785), (-.28, .77), (-.08, .75), (.06, .762), (.2, .81), (.4, .80), (.6, .73), (.8, .56), (.93, .33), (1.0, .05)]
KB = [(-1.0, .05), (-.9, .10), (-.72, .24), (-.5, .50), (-.2, .76), (.1, .88), (.4, .92), (.65, .86), (.85, .62), (.95, .34), (1.0, .05)]
PROPS = dict(a=KA, f=KF, b=KB, p=2.45, nose=(.115, -.06, -.43, -.50, .20), ear=(.705, .08, -.40, -.12), cheek=.050, socket=.085)


class KHead(Head):
    """head3.Head with Kratos' heavy supraorbital ridge and a deeper nasion"""
    def _mid(self, x, y):
        g = lambda y0, sy, sx, k, x0=0.: k * np.exp(-((y - y0) / sy) ** 2) * np.exp(-((np.abs(x) - x0) / sx) ** 2)
        return Head._mid(self, x, y) + g(.150, .062, .17, .050, .27) + g(.15, .05, .10, .022) - g(.035, .045, .10, .015)

    def relief(self, x, y):
        """front relief above the plain superellipse shell"""
        a = np.interp(y, self.yy, self.A); f = np.interp(y, self.yy, self.F); p = self.k['p']
        u = np.clip(np.abs(x) / a, 0, .999); return self.z(x, y) - f * (1 - u ** p) ** (1 / p)


def rotm(yaw, pitch, roll):
    """turn about y (yaw), then x (pitch), then the screen axis z (roll, clockwise on screen) -> one 3x3"""
    cy, sy, cp, sp, cr, sr = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll)
    turn_y = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    turn_x = np.array([[1, 0, 0], [0, cp, sp], [0, -sp, cp]])
    turn_z = np.array([[cr, sr, 0], [-sr, cr, 0], [0, 0, 1]])
    return turn_z @ (turn_x @ turn_y)


_G = {}


def head():
    if 'H' not in _G: _G['H'] = KHead(**PROPS)
    return _G['H']


def _normals(M):
    dy = np.gradient(M, axis=0); dp = np.gradient(M, axis=1); n = np.cross(dp, dy)
    return n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9)


# designed planes of the face (front coords, |x| for sided ones): the face mesh is shaded with these averaged normals blended
# over a narrow seam, so the cel tones break at plane changes (forehead/temple, brow ridge, socket, cheekbone, hollow, jaw)
FACE_PLANES = [('fore', None, .27, .30, .64, False), ('temple', .27, .66, .22, .66, True), ('ridge', .05, .60, .11, .30, True),
               ('socket', .10, .52, -.16, .11, True), ('nose', None, .11, -.44, .11, False), ('cheekbone', .24, .66, -.36, -.12, True),
               ('hollow', .28, .64, -.68, -.36, True), ('muzzle', None, .28, -.76, -.44, False), ('jaw', .30, 1.3, -1.3, -.68, True),
               ('chin', None, .30, -1.3, -.76, False), ('side', .66, 1.3, -.68, .22, True)]


def planar_normals(M, N, e=.05, keep=.45):
    x, y = M[..., 0], M[..., 1]; ax = np.abs(x)
    def band(v, a, b): return (smooth(a - e, a + e, v) if a is not None else 1.) * (1 - smooth(b - e, b + e, v))
    acc = N * keep
    for nm, xa, xb, ya, yb, sided in FACE_PLANES:
        m = band(ax, xa, xb) * band(y, ya, yb)
        for sg in ((1, -1) if sided else (0,)):
            w = m * (smooth(-.03, .03, x * sg) if sg else 1.)
            if w.sum() < 1e-3: continue
            n = (N * w[..., None]).reshape(-1, 3).sum(0); n /= np.linalg.norm(n) + 1e-9
            acc = acc + w[..., None] * n
    return acc / (np.linalg.norm(acc, axis=-1, keepdims=True) + 1e-9)


def smooth(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def head_meshes():
    """(face mesh, normals, skull mesh, normals) in head coordinates, cached"""
    if 'hm' not in _G:
        H = head(); fm = H._mesh(-1, .75, 1.12, 72, 70); sm = H._mesh(-.42, 1, 0, 64, 96)
        fn = _normals(fm); _G['hm'] = (fm, fn, sm, _normals(sm)); _G['fpn'] = planar_normals(fm, fn)
    return _G['hm']


# ------------------------------------------------------------------ implicit head shell for bands (radial snap from the centre)
C0 = np.array([0., .02, -.06])


def _tabs(H, y):
    yc = np.clip(y, -1, 1); return np.interp(yc, H.yy, H.A), np.interp(yc, H.yy, H.F), np.interp(yc, H.yy, H.B)


def head_g(P):
    H = head(); P = np.asarray(P, float); x, y, z = P[..., 0], P[..., 1], P[..., 2]; a, fz, bz = _tabs(H, y); p = H.k['p']
    d = np.where(z >= 0, fz, bz); v = (np.abs(x) / np.maximum(a, 1e-3)) ** p + (np.abs(z) / np.maximum(d, 1e-3)) ** p
    return np.where(np.abs(y) > 1, 2. + np.abs(y), v) - 1


def head_snap(P, relief=True):
    """push 3-D points radially (from C0) onto the head surface; front points get the face relief"""
    P = np.asarray(P, float); d = P - C0; d = d / (np.linalg.norm(d, axis=-1, keepdims=True) + 1e-9)
    lo = np.zeros(P.shape[:-1]); hi = np.full(P.shape[:-1], 2.2)
    for _ in range(34):
        m = (lo + hi) / 2; g = head_g(C0 + d * m[..., None]); inside = g < 0; lo = np.where(inside, m, lo); hi = np.where(inside, hi, m)
    Q = C0 + d * ((lo + hi) / 2)[..., None]
    if relief:
        H = head(); _, fz, _ = _tabs(H, Q[..., 1]); w = np.clip(Q[..., 2] / np.maximum(fz, 1e-3), 0, 1) ** .5
        Q[..., 2] = Q[..., 2] + H.relief(Q[..., 0], np.clip(Q[..., 1], -1, 1)) * w
    return Q


def grad(gfun, P, e=.006):
    P = np.asarray(P, float); n = np.zeros_like(P)
    for i in range(3):
        d = np.zeros(3); d[i] = e; n[..., i] = (gfun(P + d) - gfun(P - d)) / (2 * e)
    return n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9)


# ------------------------------------------------------------------ torso: stacked superellipse slices (y down to -8), units = head units
TA = [(-8, 1.62), (-6.5, 1.56), (-5.2, 1.52), (-4.2, 1.56), (-3.55, 1.64), (-3.25, 1.98), (-2.9, 2.22), (-2.5, 2.31), (-2.15, 2.22), (-1.92, 2.04), (-1.72, 1.80), (-1.55, 1.52), (-1.38, 1.22), (-1.22, .95), (-1.08, .70), (-.95, .54), (-.8, .49), (-.45, .46)]
TF = [(-8, .80), (-6, .80), (-4.5, .84), (-3.6, .92), (-3.2, 1.0), (-2.7, 1.04), (-2.2, .92), (-1.8, .70), (-1.5, .54), (-1.2, .44), (-1.0, .40), (-.45, .40)]
TB = [(-8, .78), (-6, .78), (-4.5, .86), (-3.2, .98), (-2.4, 1.02), (-1.8, .94), (-1.5, .78), (-1.2, .56), (-1.0, .46), (-.45, .42)]
TZ = [(-8, -.50), (-4, -.55), (-2.4, -.52), (-1.7, -.42), (-1.3, -.31), (-1.0, -.25), (-.45, -.21)]
TP = 2.3


def _ti(tab, y):
    t = np.asarray(tab, float); return np.interp(y, t[:, 0], t[:, 1])


def torso_tabs(y): return _ti(TA, y), _ti(TF, y), _ti(TB, y), _ti(TZ, y)


def torso_pt(phi, y):
    a, fz, bz, z0 = torso_tabs(y); sx, cz = np.sin(phi), np.cos(phi); r = (np.abs(sx) ** TP + np.abs(cz) ** TP) ** (-1 / TP)
    return np.stack([a * sx * r, np.broadcast_to(y, np.shape(phi)) * 1., z0 + np.where(cz >= 0, fz, bz) * cz * r], -1)


def torso_z(x, y):
    """front surface depth of the torso at (x, y)"""
    a, fz, bz, z0 = torso_tabs(y); u = np.clip(np.abs(x) / a, 0, .999); return z0 + fz * (1 - u ** TP) ** (1 / TP)


def torso_g(P):
    P = np.asarray(P, float); x, y, z = P[..., 0], P[..., 1], P[..., 2]; a, fz, bz, z0 = torso_tabs(y); zz = z - z0
    return (np.abs(x) / a) ** TP + (np.abs(zz) / np.where(zz >= 0, fz, bz)) ** TP - 1


def torso_snap(P):
    P = np.asarray(P, float); a, fz, bz, z0 = torso_tabs(P[..., 1]); zz = P[..., 2] - z0
    phi = np.arctan2(P[..., 0] / a, zz / np.where(zz >= 0, fz, bz)); return torso_pt(phi, P[..., 1])


def torso_mesh(y1=-8., ny=70, nf=84):
    key = ('tm', round(y1, 1), ny, nf)
    if key not in _G:
        y = np.linspace(-.45, y1, ny)[:, None]; ph = np.linspace(-math.pi, math.pi, nf)[None]
        M = torso_pt(np.repeat(ph, ny, 0), np.repeat(y, nf, 1)); N = -_normals(M)       # rows run downward: flip
        _G[key] = (M, N)
    return _G[key]


def arm_mesh(side, y1=-8.6, ny=44, nf=40):
    """upper arm + forearm stub: a tapered tube hanging from the shoulder (side +1 = character's left = +x)"""
    key = ('am', side, round(y1, 1))
    if key not in _G:
        t = np.linspace(0, 1, ny)[:, None]; y = -2.35 + (y1 + 2.35) * t
        cx = side * (1.80 + .40 * t); cz = -.50 + .06 * t
        r = np.interp(t, [0, .10, .30, .55, .80, 1], [.46, .60, .66, .62, .52, .48])
        ph = np.linspace(-math.pi, math.pi, nf)[None]
        M = np.stack([cx + r * np.sin(ph) * 1.0, np.repeat(y, nf, 1), cz + r * np.cos(ph) * .92], -1)
        _G[key] = (M, -_normals(M))
    return _G[key]


# ------------------------------------------------------------------ surface bands (the tattoo)
class Band:
    """a band glued to a surface: centre control points (3-D, roughly on the surface), half-widths per control point.
    Geometry is static (head or body coordinates); per frame only projection + visibility."""
    def __init__(self, ctrl, hw, snap, gfun, seed=0, step=.012, rag=.012, notch=6):
        C = np.asarray(ctrl, float); n = 14; Q = cr3(C, n); u = np.linspace(0, len(C) - 1, len(Q)); Q = snap(Q)
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; m = max(8, int(d[-1] / step))
        s = np.linspace(0, d[-1], m); Q = np.stack([np.interp(s, d, Q[:, i]) for i in range(3)], -1); Q = snap(Q)
        w = np.interp(np.interp(s, d, u), np.arange(len(C)), np.asarray(hw, float))
        Nn = grad(gfun, Q); T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
        S = np.cross(Nn, T); S /= np.linalg.norm(S, axis=1, keepdims=True) + 1e-9
        r = np.random.default_rng(seed)
        def sn(sc):
            g = r.standard_normal(m + 8 * sc); kk = np.exp(-np.linspace(-2.5, 2.5, 4 * sc + 1) ** 2); g = np.convolve(g, kk / np.sqrt((kk ** 2).sum()), 'same')
            return np.clip(g[4 * sc: 4 * sc + m], -2.2, 2.2)
        rl = 1 + rag / max(w.mean(), 1e-3) * (sn(7) * .9 + .45 * sn(2))
        rr = 1 + rag / max(w.mean(), 1e-3) * (sn(7) * .9 + .45 * sn(2))
        for _ in range(notch):                                                     # brush flicks: a few sharp bites and spurs
            i = int(r.integers(4, m - 4)); a = r.choice((-1, 1)) * r.uniform(.12, .28); k = np.exp(-((np.arange(m) - i) / r.uniform(1.0, 2.2)) ** 2)
            if r.random() < .5: rl = rl + a * k
            else: rr = rr + a * k
        self.c, self.n, self.side, self.w, self.s, self.L = Q, Nn, S, w, s, d[-1]; self.snap = snap
        self.left = snap(Q + S * (w * rl)[:, None]); self.right = snap(Q - S * (w * rr)[:, None])
        self.u = s / d[-1]; self.T = T

    def at(self, u):
        return int(np.clip(np.searchsorted(self.u, u), 0, len(self.u) - 1))


# ------------------------------------------------------------------ procedural cel planes
def _pcontours(mask, up, P):
    """contours of a mask on an up-sampled parameter grid -> screen polylines via bilinear lookup of P (ny,nf,2)"""
    cs, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); out = []
    ny, nf = P.shape[:2]; mx = P[..., 0].astype(f32); my = P[..., 1].astype(f32)
    for c in cs:
        c = c[:, 0].astype(f32)
        if len(c) < 8: continue
        u = np.clip((c[:, 0] + .5) / up - .5, 0, nf - 1); v = np.clip((c[:, 1] + .5) / up - .5, 0, ny - 1)
        X = cv2.remap(mx, u[None], v[None], cv2.INTER_LINEAR)[0]; Y = cv2.remap(my, u[None], v[None], cv2.INTER_LINEAR)[0]
        out.append(np.c_[X, Y].astype(float))
    return out


def sil_mask(P, k, lo, m, val=255):
    """fill every quad of a projected mesh (convex fills: no even-odd holes)"""
    q = np.round((P - lo) * k * 16).astype(np.int32); Qd = np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]], 2).reshape(-1, 4, 2)
    for c in Qd: cv2.fillConvexPoly(m, c, val, cv2.LINE_8, 4)
    return m


def mesh_sil(P, step=3.0):
    """outer contour (screen px) of a projected mesh"""
    from motor.ink import resample
    allp = P.reshape(-1, 2); lo = allp.min(0) - 6; hi = allp.max(0) + 6; k = min(1., 720. / max(1., float(max(hi - lo))))
    w, h = (np.ceil((hi - lo) * k)).astype(int) + 2; m = sil_mask(P, k, lo, np.zeros((h, w), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); cs = contours(cv2.GaussianBlur(m, (0, 0), 1.) / 255.)
    return resample(max(cs, key=len) / k + lo, step) if cs else None


def raster_regions(parts, t0, t1, up=6, clean=0.):
    """parts = [(P screen (ny,nf,2), vis (ny,nf), d (ny,nf), erase)] in painter order -> (shadow polys, lit polys) in screen px.
    shadow = facing surface with N.L < t0, lit = N.L > t1.  Iso-lines are found on the up-sampled parameter grid (smooth, sub-quad),
    then painted into one screen mask so overlapping meshes resolve front-to-back (erase=True clears what the mesh covers first)."""
    allp = np.vstack([p[0].reshape(-1, 2) for p in parts]); lo = allp.min(0) - 6; hi = allp.max(0) + 6
    k = min(1., 900. / max(float(max(hi - lo)), 1.)); w, h = (np.ceil((hi - lo) * k)).astype(int) + 2
    mS = np.zeros((h, w), np.uint8); mL = np.zeros((h, w), np.uint8)
    tr = lambda cs: [np.round((c - lo) * k * 16).astype(np.int32) for c in cs]
    for P, vis, d, erase in parts:
        ny, nf = vis.shape; V = cv2.resize(vis.astype(f32), (nf * up, ny * up), interpolation=cv2.INTER_LINEAR)
        D = cv2.resize(d.astype(f32), (nf * up, ny * up), interpolation=cv2.INTER_LINEAR); fv = V > 0
        if erase:
            cv_ = _pcontours(fv, up, P)
            if cv_: cv2.fillPoly(mS, tr(cv_), 0, cv2.LINE_AA, 4); cv2.fillPoly(mL, tr(cv_), 0, cv2.LINE_AA, 4)
        for m_, sel in ((mS, fv & (D < t0)), (mL, fv & (D > t1))):
            cs = _pcontours(sel, up, P)
            if cs: cv2.fillPoly(m_, tr(cs), 255, cv2.LINE_AA, 4)
    out = []
    for m_ in (mS, mL):
        if clean > 0: m_ = _despeckle(m_, clean * k * k)
        m_ = cv2.GaussianBlur(m_, (0, 0), .8); cs = contours(m_ / 255., min_len=16)
        out.append([c / k + lo for c in cs])
    return out


def _despeckle(m, amin):
    """drop islands and fill holes smaller than amin px (mask uint8 0/255): keeps only the designed big shapes"""
    b = (m > 127).astype(np.uint8)
    for inv in (0, 1):
        src = (1 - b) if inv else b; n, lab, st, _ = cv2.connectedComponentsWithStats(src, 8)
        small = np.nonzero(st[:, cv2.CC_STAT_AREA] < amin)[0]; small = small[small > 0]
        if inv:                                                                    # holes: components of the background not on the border
            h, w = b.shape; bd = (st[:, 0] == 0) | (st[:, 1] == 0) | (st[:, 0] + st[:, 2] >= w) | (st[:, 1] + st[:, 3] >= h); small = small[~bd[small]]
        if len(small): b[np.isin(lab, small)] = 0 if not inv else 1
    return np.where(b > 0, m.clip(128, 255), m.clip(0, 127)).astype(np.uint8)


def crossings(P, vis, d, t0, rows):
    """terminator crossing per mesh row (row indices) -> list of (row, screen point, into-shadow screen dir) for interior crossings"""
    out = []
    for i in rows:
        v = vis[i] > .05; dd = d[i] - t0; j = np.nonzero(v[:-1] & v[1:] & (np.sign(dd[:-1]) != np.sign(dd[1:])))[0]
        if not len(j): continue
        vv = np.nonzero(v)[0]
        for jj in j:
            if jj <= vv.min() + 2 or jj >= vv.max() - 3: continue
            t = dd[jj] / (dd[jj] - dd[jj + 1] + 1e-9); p = P[i, jj] * (1 - t) + P[i, jj + 1] * t
            dr = (P[i, jj + 1] - P[i, jj]) * (1 if dd[jj + 1] < dd[jj] else -1); dr = dr / (np.hypot(*dr) + 1e-9)
            out.append((i, p, dr))
    return out
