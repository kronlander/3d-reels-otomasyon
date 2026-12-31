"""el3b - our own 3-D hand.  A posable rig of signed-distance parts (round cones for the bones, ellipsoids for pads and
mounds, a tapered slab for the palm, elliptic cones for the forearm and the bracer), sphere-traced on the CPU (numba) into a
G-buffer, then cel-shaded with hard thresholds and inked with tapered strokes: silhouette, occlusion edges, seams between
parts that touch, and creases laid on the surface.

Coordinates
  world   x right, y up, z toward the camera (a pinhole at (0, 0, dist) looking down -z)
  screen  canvas px; Cam(cx, cy, f, dist) maps world -> screen (f = px per unit at distance 1)
  hand    the rig's frame: origin at the wrist joint, x to the thumb (radial), y to the fingers, z out of the palm (volar);
          1 unit ~ 10 cm (the middle knuckle sits at y ~ .9)
  arm     forearm frame, same origin: the arm runs down -y, z volar, x radial

    B = build(); P = pose(...); h = Hand(B, P, Rw, pos)          Rw: hand -> world rotation (3x3), pos: wrist in world
    g = render(h, cam, clip=(x0, y0, x1, y1), sky=L)             G-buffer over the projected bounds (clipped)
    g.mask g.t g.P g.N g.grp g.lab g.ao g.shadow g.hand g.arm   per pixel
    outlines(g), edges(g), h.surface(...), g.visible(...), Sheet(...).stroke(...)
"""
import math
import numpy as np
import cv2
import cairo
from numba import njit, prange

f32 = np.float32
GROUPS = ('palm', 'thumb', 'index', 'middle', 'ring', 'little', 'arm', 'cuff')
G_PALM, G_THUMB, G_ARM, G_CUFF = 0, 1, 6, 7
FINGERS = ('index', 'middle', 'ring', 'little')
LABELS = ('palm', 'thenar', 'hypothenar', 'thumb0', 'thumb1', 'thumb2',
          'index0', 'index1', 'index2', 'middle0', 'middle1', 'middle2', 'ring0', 'ring1', 'ring2', 'little0', 'little1', 'little2',
          'arm', 'cuff')
LAB = {n: i for i, n in enumerate(LABELS)}
SKIN_GROUPS = (0, 1, 2, 3, 4, 5, 6)


# ============================================================================================ small linear algebra
def unit(v):
    v = np.asarray(v, float); return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


def _c(a): return math.cos(math.radians(a))


def _s(a): return math.sin(math.radians(a))


def rx(a):
    """degrees; turns +y toward +z (flexion of a finger joint in its own frame)"""
    c, s = _c(a), _s(a); return np.array([[1., 0, 0], [0, c, -s], [0, s, c]])


def ry(a):
    """degrees; turns +z toward +x (roll about the bone)"""
    c, s = _c(a), _s(a); return np.array([[c, 0, s], [0, 1., 0], [-s, 0, c]])


def rz(a):
    """degrees; turns +x toward +y"""
    c, s = _c(a), _s(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])


def axes(x=None, y=None, z=None):
    """rotation whose columns are the given axes (two are enough; re-orthogonalised, z kept if given, then y)"""
    if z is not None and y is not None:
        z = unit(z); x = unit(np.cross(y, z)); y = np.cross(z, x)
    elif z is not None and x is not None:
        z = unit(z); y = unit(np.cross(z, x)); x = np.cross(y, z)
    elif x is not None and y is not None:
        x = unit(x); z = unit(np.cross(x, y)); y = np.cross(z, x)
    return np.c_[x, y, z]


def smoothstep(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


# ============================================================================================ proportions and poses
def build(**kw):
    """proportions of a heavy, weathered adult right hand (hand units ~ 10 cm).  Keyword overrides replace entries."""
    B = dict(
        cmc=dict(index=(.125, .11), middle=(.035, .11), ring=(-.06, .11), little=(-.15, .12)),       # metacarpal bases x, y
        mcp=dict(index=(.280, .855), middle=(.090, .885), ring=(-.100, .858), little=(-.266, .790)),   # knuckle centres x, y
        # phalanges ~ 1 : .65 : .5; the middle finger, crease to tip, about .9 of the palm (wrist crease to knuckle)
        seg=dict(index=(.425, .276, .214), middle=(.465, .302, .232), ring=(.445, .288, .222), little=(.352, .228, .186)),
        rad=dict(index=(.122, .104, .092, .076), middle=(.125, .107, .094, .077), ring=(.114, .098, .087, .072),
                 little=(.098, .085, .076, .064)),                                                      # at MCP, PIP, DIP, tip
        flat=(.92, .90, .80),                                         # thickness / width of the phalanges (the tips flatten)
        fan=dict(index=.5, middle=0., ring=-1., little=-3.5),          # rest splay of the fingers, deg toward the thumb
        twist=dict(index=6., middle=0., ring=-5., little=-12.),       # roll of each finger about itself as it flexes (per 90 deg)
        cupflex=dict(index=0., middle=3., ring=10., little=19.),       # metacarpal flexion at full cup, deg
        thumb=dict(cmc=(.220, .115, .035), seg=(.380, .300, .262), rad=(.135, .118, .106, .088), rest=(48., 24., -60.)),
        palm=dict(c=(.004, .475), hw=(.238, .342), hy=.385, hz=.056, rr=.080, skew=.02),
        thenar=dict(at=.40, off=(-.020, .0, .085), r=(.175, .275, .132)),
        hypo=dict(c=(-.262, .350, .050), r=(.128, .300, .100), tilt=-6.),
        heel=dict(c=(.0, .17, .045), r=(.13, .10, .06)),
        pad=dict(dy=.020, z=.066, r=(.100, .088, .062)),
        arm=dict(r=(.272, .315, .400, .410), y=(0., -.55, -1.65, -4.9), sq=(.62, .66, .74, .78)),
        knuckle=1.065, heavy=1.0,
    )
    for k, v in kw.items():
        if isinstance(v, dict) and isinstance(B.get(k), dict): B[k] = dict(B[k], **v)
        else: B[k] = v
    return B


def pose(index=(10, 14, 8, 0), middle=(12, 16, 9, 0), ring=(14, 18, 10, 0), little=(16, 20, 11, 0), thumb=(0, 0, 8, 6, 0),
         wrist=(0, 0), cup=.3):
    """joint angles in degrees.  finger: (mcp flex, pip flex, dip flex, spread toward the thumb);
    thumb: (adduction toward the index, palmar lift, mcp flex, ip flex, roll); wrist: (palmar flex, radial deviation); cup 0..1"""
    return dict(index=tuple(map(float, index)), middle=tuple(map(float, middle)), ring=tuple(map(float, ring)),
                little=tuple(map(float, little)), thumb=tuple(map(float, thumb)), wrist=tuple(map(float, wrist)), cup=float(cup))


def blend(a, b, t, drag=0., order=(0, 1, 2, 3)):
    """pose between a and b; with drag the fingers start one after another in `order` (finger indices)"""
    t = float(np.clip(t, 0, 1)); out = {}
    rank = {FINGERS[i]: r for r, i in enumerate(order)}
    def mix(x, y, u): return tuple(float(p + (q - p) * u) for p, q in zip(x, y))
    for n in FINGERS:
        u = np.clip((t - drag * rank[n] / 3.) / max(1e-6, 1 - drag), 0, 1); u = u * u * (3 - 2 * u)
        out[n] = mix(a[n], b[n], u)
    out['thumb'] = mix(a['thumb'], b['thumb'], t); out['wrist'] = mix(a['wrist'], b['wrist'], t)
    out['cup'] = a['cup'] + (b['cup'] - a['cup']) * t
    return out


def tremble(p, seed, amt=1.):
    """a few degrees of seeded joint jitter (a living hand on a held drawing)"""
    r = np.random.default_rng(seed); out = dict(p)
    for n in FINGERS:
        out[n] = tuple(float(v + r.normal(0, s * amt)) for v, s in zip(p[n], (1.1, 1.3, .9, .6)))
    out['thumb'] = tuple(float(v + r.normal(0, s * amt)) for v, s in zip(p['thumb'], (.8, .8, 1., 1., .6)))
    out['wrist'] = tuple(float(v + r.normal(0, s * amt)) for v, s in zip(p['wrist'], (.5, .4)))
    return out


# ============================================================================================ the rig
class _Table:
    """primitive rows for the tracer (world coordinates)"""
    NP = 24

    def __init__(self): self.rows, self.ty, self.grp, self.lab, self.k, self.op, self.bc, self.br = [], [], [], [], [], [], [], []

    def _push(self, q, ty, grp, lab, k, op, bc, br):
        self.rows.append(q); self.ty.append(ty); self.grp.append(grp); self.lab.append(LAB[lab]); self.k.append(k); self.op.append(op)
        self.bc.append(np.asarray(bc, float)); self.br.append(float(br))

    def cone(self, a, b, r1, r2, grp, lab, k=0., op=0):
        q = np.zeros(self.NP); a = np.asarray(a, float); b = np.asarray(b, float); L = max(np.linalg.norm(b - a), 1e-4)
        q[0:3] = a; q[3:6] = (b - a) / L; q[6] = r1; q[7] = max(min(r2, r1 + L * .98), r1 - L * .98); q[17] = L
        self._push(q, 0, grp, lab, k, op, (a + b) / 2, L / 2 + max(r1, r2))

    def ellip(self, c, R, r, grp, lab, k=0., op=0):
        q = np.zeros(self.NP); q[0:3] = c; q[8:17] = np.asarray(R, float).T.ravel(); q[18:21] = r
        self._push(q, 1, grp, lab, k, op, c, max(r))

    def slab(self, c, R, hw0, hw1, hy, hz, rr, skew, grp, lab, k=0., op=0):
        q = np.zeros(self.NP); q[0:3] = c; q[8:17] = np.asarray(R, float).T.ravel()
        q[18], q[19], q[20], q[21], q[22], q[23] = hw0, hw1, hy, hz, rr, skew
        self._push(q, 2, grp, lab, k, op, c, math.sqrt(max(hw0, hw1) ** 2 + hy ** 2 + hz ** 2) + rr + abs(skew) * hy)

    def econe(self, a, R, L, r1, r2, sq, grp, lab, k=0., op=0, cut=False):
        """elliptic round cone from a along the frame's +y for L; cross-section half axes r (x) and r*sq (z); cut: flat start"""
        q = np.zeros(self.NP); q[0:3] = a; q[8:17] = np.asarray(R, float).T.ravel(); q[6], q[7], q[17], q[21] = r1, r2, L, sq
        q[22] = 1. if cut else 0.
        self._push(q, 3, grp, lab, k, op, np.asarray(a) + np.asarray(R)[:, 1] * L / 2, L / 2 + max(r1, r2))

    def arrays(self, gk):
        PR = np.array(self.rows, float); n = len(PR)
        TY = np.array(self.ty, np.int64); GR = np.array(self.grp, np.int64); LB = np.array(self.lab, np.int64)
        KK = np.array(self.k, float); OP = np.array(self.op, np.int64); BC = np.array(self.bc, float)
        BR = np.array(self.br, float) + np.maximum(KK, gk[GR]) * 1.2 + .01
        return PR, TY, GR, LB, KK, OP, BC, BR


class Hand:
    """the posed rig.  Joints and frames in hand coordinates (self.J), primitives in world coordinates (self.T arrays).
    cuff: dict(y=distance down the arm where the bracer starts, thick=.04, flare=.02) or None"""
    GK = np.array([0., .075, .042, .042, .042, .042, .075, 0.])     # how each group melts into the palm
    GB = np.array([0, 1, 1, 1, 1, 1, 1, 0], np.int64)              # 1: smooth-joined to the palm group, 0: hard

    def __init__(self, B, P, Rw=np.eye(3), pos=(0, 0, 0), cuff=None, arm_len=None):
        self.B, self.P, self.Rw, self.pos = B, P, np.asarray(Rw, float), np.asarray(pos, float)
        self.cuff = cuff; self.arm_len = arm_len
        self._rig(); self._parts()

    # ---------------------------------------------------------------- frames
    def to_world(self, p):
        return np.asarray(p, float) @ self.Rw.T + self.pos

    def to_hand(self, P):
        return (np.asarray(P, float) - self.pos) @ self.Rw

    def frame(self, name):
        """(origin, R) of a joint frame in WORLD coordinates"""
        o, R = self.J[name]; return self.to_world(o), self.Rw @ R

    def _rig(self):
        B, P = self.B, self.P; J = {}; cup = P['cup']
        J['palm'] = (np.zeros(3), np.eye(3))
        wf, wd = P['wrist']; Rh_a = rx(wf) @ rz(wd)                     # hand frame seen from the arm
        J['arm'] = (np.zeros(3), Rh_a.T)
        for n in FINGERS:
            bx, by = B['cmc'][n]; mx, my = B['mcp'][n]; m, pp, dd, sp = P[n]
            Rm = rx(B['cupflex'][n] * cup); base = np.array([bx, by, 0.])
            head = base + Rm @ (np.array([mx, my, 0.]) - base)
            tw = B['twist'][n] * (m + pp) / 180.
            R0 = Rm @ rz(-(B['fan'][n] + sp)) @ rx(m) @ ry(tw)
            L1, L2, L3 = B['seg'][n]
            R1 = R0 @ rx(pp); R2 = R1 @ rx(dd)
            p1 = head + R0[:, 1] * L1; p2 = p1 + R1[:, 1] * L2; tip = p2 + R2[:, 1] * L3
            J[n + '0'], J[n + '1'], J[n + '2'], J[n + '_tip'] = (head, R0), (p1, R1), (p2, R2), (tip, R2)
            J[n + '_base'] = (base, Rm)
        ad, lift, tm, ti, roll = P['thumb']; ra, pa, ro = B['thumb']['rest']
        c = np.array(B['thumb']['cmc'], float)
        T0 = rz(-(ra - ad)) @ rx(pa + lift + 10 * cup) @ ry(ro + roll - 8 * cup)
        L1, L2, L3 = B['thumb']['seg']
        T1 = T0 @ rx(tm); T2 = T1 @ rx(ti)
        q1 = c + T0[:, 1] * L1; q2 = q1 + T1[:, 1] * L2; tip = q2 + T2[:, 1] * L3
        J['thumb0'], J['thumb1'], J['thumb2'], J['thumb_tip'] = (c, T0), (q1, T1), (q2, T2), (tip, T2)
        self.J = J

    # ---------------------------------------------------------------- primitives
    def _parts(self):
        B, P, J = self.B, self.P, self.J; T = _Table(); W = self.to_world; Rw = self.Rw; cup = P['cup']; kn = B['knuckle']
        # ---- palm group: tapered slab + thenar + hypothenar + distal pads, a shallow hollow cut out (deeper with cup)
        pm = B['palm']
        T.slab(W((pm['c'][0], pm['c'][1], 0.)), Rw, pm['hw'][0], pm['hw'][1], pm['hy'], pm['hz'], pm['rr'], pm['skew'], G_PALM, 'palm')
        c0, T0 = J['thumb0']; th = B['thenar']; L1 = B['thumb']['seg'][0]
        Rt = axes(y=T0[:, 1] * np.array([1, 1, .35]), z=np.array([0, 0, 1.]))
        cth = c0 + T0[:, 1] * L1 * th['at'] + np.array(th['off'])
        T.ellip(W(cth), Rw @ Rt, th['r'], G_PALM, 'thenar', k=.075)
        hy = B['hypo']; Rhy = rz(hy['tilt']) @ rx(4.)
        T.ellip(W((hy['c'][0], hy['c'][1], hy['c'][2] + .015 * cup)), Rw @ Rhy, hy['r'], G_PALM, 'hypothenar', k=.075)
        pd = B['pad']
        for n in FINGERS:
            o, R0 = J[n + '0']; Rb = J[n + '_base'][1]
            T.ellip(W(o + Rb @ np.array([0, pd['dy'], pd['z']])), Rw @ Rb, pd['r'], G_PALM, 'palm', k=.05)
        # carpal heel: fills between the two mounds at the base of the palm
        T.ellip(W(B['heel']['c']), Rw, B['heel']['r'], G_PALM, 'palm', k=.06)
        hz = .232 - .075 * cup
        T.ellip(W((.0, .52, hz)), Rw @ rz(-8.), (.215, .25, .125), G_PALM, 'palm', k=.07, op=1)
        # ---- thumb: metacarpal (mostly buried in the thenar), proximal, distal with a broad pad, knuckle
        rt = B['thumb']['rad']; o0, T0 = J['thumb0']; o1, T1 = J['thumb1']; o2, T2 = J['thumb2']; tip, _ = J['thumb_tip']
        T.cone(W(o0), W(o1), rt[0] * 1.05, rt[1], G_THUMB, 'thumb0', k=.03)
        T.cone(W(o1), W(o2), rt[1], rt[2], G_THUMB, 'thumb1', k=.025)
        T.econe(W(o2), Rw @ T2, float(np.linalg.norm(tip - o2)) - rt[3], rt[2], rt[3], .86, G_THUMB, 'thumb2', k=.025)
        T.ellip(W(o1 - T1[:, 2] * .010), Rw @ T1, (rt[1] * kn * 1.02, rt[1] * .95, rt[1] * kn), G_THUMB, 'thumb1', k=.02)
        Lt = B['thumb']['seg']
        T.ellip(W(o1 + T1[:, 1] * Lt[1] * .52 + T1[:, 2] * rt[1] * .30), Rw @ T1, (rt[1] * .92, Lt[1] * .38, rt[1] * .66), G_THUMB, 'thumb1', k=.03)
        T.ellip(W(o2 + T2[:, 1] * Lt[2] * .55 + T2[:, 2] * rt[2] * .32), Rw @ T2, (rt[2] * 1.02, Lt[2] * .40, rt[2] * .72), G_THUMB, 'thumb2', k=.03)
        # ---- fingers
        for gi, n in enumerate(FINGERS):
            g = 2 + gi; r = B['rad'][n]; L = B['seg'][n]
            (a0, R0), (a1, R1), (a2, R2), (tp, _) = J[n + '0'], J[n + '1'], J[n + '2'], J[n + '_tip']
            fl = B['flat']; sh = lambda Rj, r_, f_: Rj[:, 2] * r_ * (1 - f_) * .35       # flattened phalanges sit toward the pad
            T.econe(W(a0), Rw @ R0, L[0], r[0], r[1] * .97, fl[0], g, n + '0', k=.022)
            T.econe(W(a1 + sh(R1, r[1], fl[1])), Rw @ R1, L[1], r[1] * .96, r[2] * .97, fl[1], g, n + '1', k=.022)
            T.econe(W(a2 + sh(R2, r[2], fl[2])), Rw @ R2, L[2] - r[3] * fl[2], r[2] * .96, r[3], fl[2], g, n + '2', k=.022)
            for (aj, Rj, rj, nm) in ((a1, R1, r[1], n + '1'), (a2, R2, r[2], n + '2')):          # joints: a width change, a knuckle
                T.ellip(W(aj - Rj[:, 2] * .014), Rw @ Rj, (rj * kn, rj * .62, rj * kn * .93), g, nm, k=.018)
            for (aj, Rj, rj, Lj, nm, f) in ((a0, R0, r[0], L[0], n + '0', .60), (a1, R1, r[1], L[1], n + '1', .52), (a2, R2, r[2], L[2], n + '2', .58)):
                tip_ = nm[-1] == '2'
                c = aj + Rj[:, 1] * Lj * (f if not tip_ else .60) + Rj[:, 2] * rj * (.27 if not tip_ else .22)   # volar pads
                rr = (rj * (.84 if not tip_ else .86), Lj * (.36 if not tip_ else .34), rj * (.56 if not tip_ else .64))
                T.ellip(W(c), Rw @ Rj, rr, g, nm, k=.03)
        # ---- forearm (arm frame), melting into the palm at the wrist
        oa, Ra = J['arm']; Rf = Rw @ Ra @ rz(180.)          # local +y runs DOWN the arm
        ar = B['arm']; L = self.arm_len or -ar['y'][-1]
        ys = list(ar['y']); ys[-1] = -L
        for i in range(len(ys) - 1):
            T.econe(W(Ra @ np.array([0, ys[i], 0])), Rf, ys[i] - ys[i + 1], ar['r'][i], ar['r'][i + 1], (ar['sq'][i] + ar['sq'][i + 1]) / 2, G_ARM, 'arm', k=.06)
        T.ellip(W(Ra @ np.array([-.255, -.06, -.07])), Rw @ Ra, (.075, .09, .07), G_ARM, 'arm', k=.05)      # ulnar head
        T.ellip(W(Ra @ np.array([.20, -.03, .06])), Rw @ Ra, (.09, .12, .06), G_ARM, 'arm', k=.06)          # radial styloid / thenar root
        # ---- bracer: a hard leather sleeve over the arm from cuff['y'] down
        if self.cuff:
            cy0 = self.cuff['y']; th_ = self.cuff.get('thick', .042); fl = self.cuff.get('flare', .02)
            rr = lambda y: np.interp(y, [-v for v in ys], ar['r']); sqf = lambda y: np.interp(y, [-v for v in ys], ar['sq'])
            knots = [cy0] + [-v for v in ys if cy0 + .15 < -v < L - .05] + [L]
            for i in range(len(knots) - 1):
                y0_, y1_ = knots[i], knots[i + 1]; sq_ = max(sqf(y0_), sqf(y1_)) * 1.02
                T.econe(W(Ra @ np.array([0, -y0_, 0])), Rf, y1_ - y0_, rr(y0_) + th_ + (fl if i == 0 else 0), rr(y1_) + th_, sq_, G_CUFF, 'cuff', cut=(i == 0))
        self.T = T; self.A = T.arrays(self.GK)

    # ---------------------------------------------------------------- queries
    def sdf(self, P):
        """distance, group, label at world points (N, 3)"""
        P = np.ascontiguousarray(np.asarray(P, float).reshape(-1, 3)); PR, TY, GR, LB, KK, OP, BC, BR = self.A
        d = np.empty(len(P)); g = np.empty(len(P), np.int64); l = np.empty(len(P), np.int64)
        _sdf_many(P, PR, TY, GR, LB, KK, OP, self.GK, self.GB, len(GROUPS), d, g, l); return d, g, l

    def surface(self, O, D, reach=.6):
        """first surface crossing going out from points O inside the hand along directions D (world).  -> points, normals, ok"""
        O = np.ascontiguousarray(np.asarray(O, float).reshape(-1, 3)); D = np.ascontiguousarray(unit(np.asarray(D, float).reshape(-1, 3)))
        PR, TY, GR, LB, KK, OP, BC, BR = self.A; X = np.empty_like(O); N = np.empty_like(O); ok = np.zeros(len(O), np.bool_)
        _surf_many(O, D, reach, PR, TY, GR, LB, KK, OP, self.GK, self.GB, len(GROUPS), X, N, ok); return X, N, ok

    def on_volar(self, xy, lift=0.):
        """palm-side surface points under hand-local (x, y) (rays from the mid-plane along +z)"""
        xy = np.asarray(xy, float).reshape(-1, 2); O = self.to_world(np.c_[xy, np.zeros(len(xy))])
        X, N, ok = self.surface(O, np.tile(self.Rw[:, 2], (len(xy), 1)))
        return X + N * lift, N, ok

    def ring(self, name, s, ang, lift=0.):
        """surface points round a bone: joint frame `name`, distance s along it, angles (deg, 0 = volar, + toward the thumb side)"""
        o, R = self.frame(name); ang = np.radians(np.asarray(ang, float)); s = np.broadcast_to(np.asarray(s, float), ang.shape)
        C = o + np.multiply.outer(s, R[:, 1]); Dr = np.multiply.outer(np.cos(ang), R[:, 2]) + np.multiply.outer(np.sin(ang), R[:, 0])
        X, N, ok = self.surface(C, Dr); return X + N * lift, N, ok

    def extent(self):
        """spheres (centres, radii) that cover every part: the two end spheres of cones, the bounding sphere otherwise"""
        PR, TY, GR, LB, KK, OP, BC, BR = self.A; C, R = [], []
        for q, ty, bc, br in zip(PR, TY, BC, BR):
            if ty == 0:
                C += [q[0:3], q[0:3] + q[3:6] * q[17]]; R += [q[6] + .05, q[7] + .05]
            elif ty == 3:
                ax = np.array([q[11], q[12], q[13]]); C += [q[0:3], q[0:3] + ax * q[17]]; R += [q[6] + .05, q[7] + .05]
            else:
                C.append(bc); R.append(br)
        return np.array(C), np.array(R)


# ============================================================================================ distance functions (numba)
@njit(cache=True, fastmath=True, inline='always')
def _rc2(x, y, r1, r2, L):
    """2-D round cone: circles r1 at (0, 0) and r2 at (0, L), x radial >= 0, y axial; signed distance to their hull"""
    sa = (r1 - r2) / L
    ca = math.sqrt(max(1. - sa * sa, 1e-9))
    s = -x * sa + y * ca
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
    if ty == 0:
        ax = qx * q[3] + qy * q[4] + qz * q[5]
        r2 = qx * qx + qy * qy + qz * qz - ax * ax
        return _rc2(math.sqrt(max(r2, 0.)), ax, q[6], q[7], q[17])
    lx = q[8] * qx + q[9] * qy + q[10] * qz
    ly = q[11] * qx + q[12] * qy + q[13] * qz
    lz = q[14] * qx + q[15] * qy + q[16] * qz
    if ty == 1:
        ax = lx / q[18]; ay = ly / q[19]; az = lz / q[20]
        k0 = math.sqrt(ax * ax + ay * ay + az * az)
        bx = ax / q[18]; by = ay / q[19]; bz = az / q[20]
        k1 = math.sqrt(bx * bx + by * by + bz * bz)
        if k1 < 1e-9: return -min(q[18], min(q[19], q[20]))
        return k0 * (k0 - 1.) / k1
    if ty == 2:
        t = (ly + q[20]) / (2. * q[20])
        t = min(max(t, 0.), 1.)
        hw = q[18] + (q[19] - q[18]) * t
        dx = abs(lx - q[23] * ly) - hw; dy = abs(ly) - q[20]; dz = abs(lz) - q[21]
        o = math.sqrt(max(dx, 0.) ** 2 + max(dy, 0.) ** 2 + max(dz, 0.) ** 2)
        return o + min(max(dx, max(dy, dz)), 0.) - q[22]
    s = q[21]
    lz2 = lz / s
    d = _rc2(math.sqrt(lx * lx + lz2 * lz2), ly, q[6], q[7], q[17]) * min(s, 1.)
    if q[22] > 0.: d = max(d, -ly)                      # flat cut across the start (a sleeve's rim)
    return d


@njit(cache=True, fastmath=True)
def _scene(x, y, z, PR, TY, GR, LB, KK, OP, GK, GB, act, na, dg, ng):
    for g in range(ng): dg[g] = 1e9
    best = 1e9; lab = -1
    for k in range(na):
        p = act[k]
        d = _dist(x, y, z, PR[p], TY[p])
        g = GR[p]
        if OP[p] == 0:
            if d < best:
                best = d; lab = LB[p]
            dg[g] = _smin(dg[g], d, KK[p])
        else:
            dg[g] = -_smin(-dg[g], d, KK[p])
    d0 = dg[0]; tot = d0; grp = 0; gb = d0
    for g in range(1, ng):
        v = dg[g]
        if v >= 1e8: continue
        if GB[g] > 0 and d0 < 1e8: w = _smin(d0, v, GK[g])
        else: w = v
        if w < tot: tot = w
        if v < gb:
            gb = v; grp = g
    if gb >= 1e8: grp = -1
    return tot, grp, lab


@njit(cache=True, fastmath=True)
def _sdf_many(P, PR, TY, GR, LB, KK, OP, GK, GB, ng, d, g, l):
    n = PR.shape[0]; act = np.arange(n); dg = np.empty(ng)
    for i in range(P.shape[0]):
        d[i], g[i], l[i] = _scene(P[i, 0], P[i, 1], P[i, 2], PR, TY, GR, LB, KK, OP, GK, GB, act, n, dg, ng)


@njit(cache=True, fastmath=True)
def _grad(x, y, z, PR, TY, GR, LB, KK, OP, GK, GB, act, na, dg, ng, e):
    a = _scene(x + e, y - e, z - e, PR, TY, GR, LB, KK, OP, GK, GB, act, na, dg, ng)[0]
    b = _scene(x - e, y - e, z + e, PR, TY, GR, LB, KK, OP, GK, GB, act, na, dg, ng)[0]
    c = _scene(x - e, y + e, z - e, PR, TY, GR, LB, KK, OP, GK, GB, act, na, dg, ng)[0]
    d = _scene(x + e, y + e, z + e, PR, TY, GR, LB, KK, OP, GK, GB, act, na, dg, ng)[0]
    nx = a - b - c + d; ny = -a - b + c + d; nz = -a + b - c + d
    nn = math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-12
    return nx / nn, ny / nn, nz / nn


@njit(cache=True, fastmath=True)
def _surf_many(O, D, reach, PR, TY, GR, LB, KK, OP, GK, GB, ng, X, N, ok):
    n = PR.shape[0]; act = np.arange(n); dg = np.empty(ng)
    for i in range(O.shape[0]):
        ox, oy, oz = O[i, 0], O[i, 1], O[i, 2]; dx, dy, dz = D[i, 0], D[i, 1], D[i, 2]
        t0 = 0.; d0 = _scene(ox, oy, oz, PR, TY, GR, LB, KK, OP, GK, GB, act, n, dg, ng)[0]
        ok[i] = False
        if d0 > 0.: continue
        t1 = -1.
        t = 0.
        while t < reach:
            t += max(-_scene(ox + dx * t, oy + dy * t, oz + dz * t, PR, TY, GR, LB, KK, OP, GK, GB, act, n, dg, ng)[0], .003) if t > 0. else max(-d0, .003)
            dd = _scene(ox + dx * t, oy + dy * t, oz + dz * t, PR, TY, GR, LB, KK, OP, GK, GB, act, n, dg, ng)[0]
            if dd > 0.:
                t1 = t; break
            t0 = t
        if t1 < 0.: continue
        for it in range(24):
            tm = (t0 + t1) * .5
            if _scene(ox + dx * tm, oy + dy * tm, oz + dz * tm, PR, TY, GR, LB, KK, OP, GK, GB, act, n, dg, ng)[0] > 0.: t1 = tm
            else: t0 = tm
        t = (t0 + t1) * .5
        X[i, 0] = ox + dx * t; X[i, 1] = oy + dy * t; X[i, 2] = oz + dz * t
        N[i, 0], N[i, 1], N[i, 2] = _grad(X[i, 0], X[i, 1], X[i, 2], PR, TY, GR, LB, KK, OP, GK, GB, act, n, dg, ng, .0015)
        ok[i] = True


@njit(parallel=True, cache=True, fastmath=True)
def _trace(ox, oy, w, h, cx, cy, f, D, PR, TY, GR, LB, KK, OP, BC, BR, GK, GB, ng, LS, cast, T, GRP, LBL, NRM, POS, AO, SHD):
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
                b = cx_ * dx + cy_ * dy + cz_ * dz
                c = cx_ * cx_ + cy_ * cy_ + cz_ * cz_ - BR[p] * BR[p]
                disc = b * b - c
                if disc <= 0.: continue
                sq = math.sqrt(disc)
                if -b + sq <= 0.: continue
                act[na] = p; na += 1
                tn = min(tn, -b - sq); tf = max(tf, -b + sq)
            if na == 0: continue
            t = max(tn, 0.); hit = False; g = -1; lb = -1; eps = .3 / f; d = 1.
            for it in range(260):
                d, g, lb = _scene(dx * t, dy * t, D + dz * t, PR, TY, GR, LB, KK, OP, GK, GB, act, na, dg, ng)
                if d < eps * t:
                    hit = True; break
                t += d * .9
                if t > tf: break
            if not hit and t <= tf and d < 6. * eps * t: hit = True       # crawled along a soft blend: close enough
            if not hit: continue
            x = dx * t; y = dy * t; z = D + dz * t
            T[j, i] = t; GRP[j, i] = g; LBL[j, i] = lb; POS[j, i, 0] = x; POS[j, i, 1] = y; POS[j, i, 2] = z
            n0, n1, n2 = _grad(x, y, z, PR, TY, GR, LB, KK, OP, GK, GB, act, na, dg, ng, .0012)
            NRM[j, i, 0] = n0; NRM[j, i, 1] = n1; NRM[j, i, 2] = n2
            # ambient occlusion from the parts near the point
            nb = 0
            for p in range(npr):
                ex = x - BC[p, 0]; ey = y - BC[p, 1]; ez = z - BC[p, 2]
                if math.sqrt(ex * ex + ey * ey + ez * ez) - BR[p] < .26:
                    act2[nb] = p; nb += 1
            occ = 0.; wt = 1.
            for k in range(1, 6):
                hh = .028 * k + .012 * k * k
                dd = _scene(x + n0 * hh, y + n1 * hh, z + n2 * hh, PR, TY, GR, LB, KK, OP, GK, GB, act2, nb, dg, ng)[0]
                occ += max(hh - dd, 0.) * wt; wt *= .72
            AO[j, i] = occ
            # hard shadow toward the cel light
            if cast:
                sx, sy, sz = x + n0 * .006, y + n1 * .006, z + n2 * .006
                nb = 0; tf2 = 0.
                for p in range(npr):
                    cx_ = sx - BC[p, 0]; cy_ = sy - BC[p, 1]; cz_ = sz - BC[p, 2]
                    b = cx_ * LS[0] + cy_ * LS[1] + cz_ * LS[2]
                    c = cx_ * cx_ + cy_ * cy_ + cz_ * cz_ - BR[p] * BR[p]
                    disc = b * b - c
                    if disc <= 0.: continue
                    sq = math.sqrt(disc)
                    if -b + sq <= 0.: continue
                    act2[nb] = p; nb += 1; tf2 = max(tf2, -b + sq)
                s = .012; sh = 0.
                for it in range(120):
                    d = _scene(sx + LS[0] * s, sy + LS[1] * s, sz + LS[2] * s, PR, TY, GR, LB, KK, OP, GK, GB, act2, nb, dg, ng)[0]
                    if d < .0006:
                        sh = 1.; break
                    s += d * .9
                    if s > tf2: break
                SHD[j, i] = sh


# ============================================================================================ camera + G-buffer
class Cam:
    """pinhole at (0, 0, dist) looking down -z; screen x = cx + f X / (dist - Z), y = cy - f Y / (dist - Z)"""

    def __init__(self, cx, cy, f, dist):
        self.cx, self.cy, self.f, self.D = float(cx), float(cy), float(f), float(dist)

    def px(self, P):
        P = np.asarray(P, float); z = self.D - P[..., 2]
        return np.stack([self.cx + self.f * P[..., 0] / z, self.cy - self.f * P[..., 1] / z], -1)

    def depth(self, P):
        """distance from the eye (= the tracer's ray parameter t)"""
        P = np.asarray(P, float); return np.sqrt(P[..., 0] ** 2 + P[..., 1] ** 2 + (P[..., 2] - self.D) ** 2)

    def view(self, P):
        """unit vectors from the points TO the eye"""
        P = np.asarray(P, float); return unit(np.stack([-P[..., 0], -P[..., 1], self.D - P[..., 2]], -1))


class GBuf:
    """per-pixel results over an ROI of the canvas: (ox, oy) = canvas px of pixel (0, 0)"""

    def __init__(self, **kw): self.__dict__.update(kw)

    @property
    def shape(self): return self.mask.shape

    def at(self, Q):
        """integer pixel indices (row, col) of canvas points Q (N, 2) and whether they fall inside the ROI"""
        Q = np.asarray(Q, float); Q = np.where(np.isfinite(Q), Q, -1e9); i = np.floor(Q[:, 0] - self.ox).astype(int); j = np.floor(Q[:, 1] - self.oy).astype(int)
        ok = (i >= 0) & (j >= 0) & (i < self.w) & (j < self.h); return np.clip(j, 0, self.h - 1), np.clip(i, 0, self.w - 1), ok

    def visible(self, P, N=None, tol=.012, facing=.02):
        """which world points P are seen (not hidden by the hand, front-facing if normals N are given)"""
        Q = self.cam.px(P); j, i, ok = self.at(Q); d = self.cam.depth(P); vis = ok.copy()
        best = np.full(len(P), np.inf)
        for dj in (-1, 0, 1):
            for di in (-1, 0, 1):
                jj = np.clip(j + dj, 0, self.h - 1); ii = np.clip(i + di, 0, self.w - 1); best = np.minimum(best, np.where(self.mask[jj, ii], self.t[jj, ii], np.inf))
        vis &= d <= np.maximum(best, self.t[j, i]) + tol
        vis &= np.isfinite(best) | self.mask[j, i]
        if N is not None: vis &= np.einsum('ij,ij->i', N, self.cam.view(P)) > facing
        return vis, Q

    def soft(self, F, thr=0., width=1.):
        """anti-aliased step of a smooth per-pixel field F at thr: about `width` px wide using F's screen gradient"""
        F = np.ascontiguousarray(F, f32); out = np.empty_like(F); _soft(F, f32(thr), f32(width), out); return out


@njit(parallel=True, cache=True, fastmath=True)
def _soft(F, thr, width, out):
    h, w = F.shape
    for j in prange(h):
        for i in range(w):
            f = F[j, i]
            gx = (F[j, min(i + 1, w - 1)] - F[j, max(i - 1, 0)]) * .5; gy = (F[min(j + 1, h - 1), i] - F[max(j - 1, 0), i]) * .5
            g = math.sqrt(gx * gx + gy * gy)
            if not (g < .25): g = .25                        # a jump (occlusion) is not a ramp: keep the step sharp there
            v = (f - thr) / (g * width + 1e-6) + .5
            out[j, i] = min(max(v, 0.), 1.)


def _fill_pinholes(m, arrays, area=12):
    """rays that slipped past a soft blend leave 1-2 px holes: give them a neighbour's values"""
    n, lab, st, _ = cv2.connectedComponentsWithStats((~m).astype(np.uint8), connectivity=4)
    small = np.nonzero(st[1:, cv2.CC_STAT_AREA] <= area)[0] + 1
    if not len(small): return
    hole = np.isin(lab, small); hj, hi = np.nonzero(hole); h, w = m.shape
    for dj, di in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)):
        jj, ii = np.clip(hj + dj, 0, h - 1), np.clip(hi + di, 0, w - 1); ok = m[jj, ii] & hole[hj, hi]
        for A in arrays: A[hj[ok], hi[ok]] = A[jj[ok], ii[ok]]
        hole[hj[ok], hi[ok]] = False
    m |= ~hole & np.isin(lab, small)


def render(hand, cam, clip=None, sky=(0, 1, 0), cast=True, pad=24):
    """trace the hand into a GBuf over its projected bounds (canvas px), clipped to clip=(x0, y0, x1, y1)"""
    PR, TY, GR, LB, KK, OP, BC, BR = hand.A
    C, R = hand.extent()
    Q = cam.px(C); z = cam.D - C[:, 2]; rr = cam.f * R / np.maximum(z - R, .05)
    x0, y0 = np.floor((Q[:, 0] - rr).min()) - pad, np.floor((Q[:, 1] - rr).min()) - pad
    x1, y1 = np.ceil((Q[:, 0] + rr).max()) + pad, np.ceil((Q[:, 1] + rr).max()) + pad
    if clip is not None: x0, y0, x1, y1 = max(x0, clip[0]), max(y0, clip[1]), min(x1, clip[2]), min(y1, clip[3])
    ox, oy, w, h = int(x0), int(y0), int(x1 - x0), int(y1 - y0)
    T = np.empty((h, w)); GRP = np.empty((h, w), np.int64); LBL = np.empty((h, w), np.int64)
    NRM = np.zeros((h, w, 3)); POS = np.zeros((h, w, 3)); AO = np.zeros((h, w)); SHD = np.zeros((h, w))
    LS = unit(np.asarray(sky, float))
    _trace(ox, oy, w, h, cam.cx, cam.cy, cam.f, cam.D, PR, TY, GR, LB, KK, OP, BC, BR, hand.GK, hand.GB, len(GROUPS), LS, bool(cast),
           T, GRP, LBL, NRM, POS, AO, SHD)
    m = np.isfinite(T)
    _fill_pinholes(m, (T, GRP, LBL, NRM, POS, AO, SHD))
    g = GBuf(ox=ox, oy=oy, w=w, h=h, cam=cam, hand=hand, mask=m, t=T, grp=GRP, lab=LBL, N=NRM.astype(f32), P=POS, ao=AO.astype(f32),
             shadow=SHD.astype(f32), sky=LS)
    P32 = POS.astype(f32)
    g.local = (P32 - hand.pos.astype(f32)) @ hand.Rw.astype(f32)      # hand coordinates per pixel
    oa, Ra = hand.J['arm']; g.arm = g.local @ Ra.astype(f32)          # arm coordinates per pixel (y up the arm, negative down it)
    V = -P32; V[..., 2] += f32(cam.D); V /= np.sqrt((V * V).sum(-1, keepdims=True)) + f32(1e-9); g.V = V
    return g


def nail_field(g, digit, start=.40, end=.93, half=50.):
    """signed field (units, > 0 inside) of the nail plate on the visible pixels of a digit's last segment, -1 elsewhere:
    from `start` to `end` of the segment length, within `half` degrees of the back of the finger, rounded at the cuticle"""
    h = g.hand; out = np.full(g.mask.shape, -1., f32); sel = g.mask & (g.lab == LAB[digit + '2'])
    if not sel.any(): return out
    o, R = h.frame(digit + '2'); L = float(np.linalg.norm(h.J[digit + '_tip'][0] - h.J[digit + '2'][0]))
    r = (h.B['thumb']['rad'][3] if digit == 'thumb' else h.B['rad'][digit][3])
    q = (g.P[sel] - o) @ R; s = q[:, 1] / L; a = np.degrees(np.arctan2(q[:, 0], -q[:, 2]))
    u = (s - start) / (end - start)                                   # 0 at the cuticle .. 1 at the free edge
    amax = half * np.sqrt(np.clip(u * 3.2, 0, 1))                     # a rounded cuticle
    f = np.minimum(np.minimum(s - start, end - s) * L, np.radians(amax - np.abs(a)) * r)
    out[sel] = f; return out


# ============================================================================================ line extraction
def _smooth_closed(c, sig):
    if sig <= 0 or len(c) < 5: return c
    k = int(3 * sig) + 1; x = np.arange(-k, k + 1); w = np.exp(-x * x / (2 * sig * sig)); w /= w.sum()
    cc = np.vstack([c[-k:], c, c[:k]]); return np.c_[np.convolve(cc[:, 0], w, 'valid'), np.convolve(cc[:, 1], w, 'valid')]


def _smooth_open(c, sig):
    if sig <= 0 or len(c) < 5: return c
    k = int(3 * sig) + 1; x = np.arange(-k, k + 1); w = np.exp(-x * x / (2 * sig * sig)); w /= w.sum()
    cc = np.vstack([np.repeat(c[:1], k, 0), c, np.repeat(c[-1:], k, 0)])
    out = np.c_[np.convolve(cc[:, 0], w, 'valid'), np.convolve(cc[:, 1], w, 'valid')]; out[0], out[-1] = c[0], c[-1]; return out


def _round_corners(c, sig, k=6, a0=.35, a1=1.0):
    """pull sharp turns of a pixel polyline onto a curve of about `sig` px radius; straight runs stay as they are"""
    n = len(c)
    if sig <= 0 or n < 2 * k + 3: return c
    i = np.arange(n); u = c - c[np.clip(i - k, 0, n - 1)]; v = c[np.clip(i + k, 0, n - 1)] - c
    nu = np.hypot(u[:, 0], u[:, 1]); nv = np.hypot(v[:, 0], v[:, 1]); ok = (nu > 1e-6) & (nv > 1e-6)
    cs = np.where(ok, (u * v).sum(1) / np.maximum(nu * nv, 1e-9), 1.)
    wt = np.clip((np.arccos(np.clip(cs, -1, 1)) - a0) / (a1 - a0), 0, 1)
    r = int(sig); wt = np.max(np.stack([np.roll(np.pad(wt, r, mode='edge'), s_)[r:-r] for s_ in range(-r, r + 1)]), 0)
    wt = _smooth_open(np.c_[wt, wt], sig * .5)[:, 0]
    return c + (_smooth_open(c, sig) - c) * wt[:, None]


def resample(P, step=1.5):
    P = np.asarray(P, float)
    if len(P) < 2: return P
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    if d[-1] < 1e-6: return P[:1]
    n = max(2, int(math.ceil(d[-1] / step)) + 1); s = np.linspace(0, d[-1], n)
    return np.c_[np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])]


def runs(flag, closed=False, min_len=2):
    """[(a, b)) index runs where flag is True (wrapping round if closed)"""
    f = np.asarray(flag, bool); n = len(f)
    if not f.any(): return []
    if f.all(): return [(0, n)] if not closed else [(0, n + 1)]
    if closed:
        s = int(np.argmin(f)); f2 = np.r_[f[s:], f[:s]]
        out = []
        for a, b in runs(f2, False, min_len): out.append((a + s, b + s))
        return out
    d = np.diff(np.r_[0, f.astype(np.int8), 0]); a = np.nonzero(d == 1)[0]; b = np.nonzero(d == -1)[0]
    return [(int(x), int(y)) for x, y in zip(a, b) if y - x >= min_len]


def take(C, a, b):
    n = len(C); idx = np.arange(a, b) % n; return C[idx]


def outlines(g, mask=None, sig=1.4, min_hole=60):
    """closed silhouette contours of the mask (default: the whole hand) in canvas px, smoothed; -> [(pts, is_hole)]
    (holes smaller than min_hole px are left out: slivers between touching fingers are inked as seams)"""
    m = (g.mask if mask is None else mask).astype(np.uint8)
    cs, hier = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    out = []
    for k, c in enumerate(cs):
        if len(c) < 8: continue
        if hier[0, k, 3] >= 0 and cv2.contourArea(c) < min_hole: continue
        p = c[:, 0, :].astype(float) + [g.ox + .5, g.oy + .5]
        out.append((_smooth_closed(p, sig), hier[0, k, 3] >= 0))
    return out


def sample(g, F, Q, default=0.):
    """field F (h, w[, c]) at canvas points Q, nearest hit pixel within 2 px"""
    j, i, ok = g.at(Q); m = g.mask
    jj, ii = j.copy(), i.copy(); good = m[j, i] & ok
    for dj, di in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1), (0, 2), (0, -2), (2, 0), (-2, 0)):
        if good.all(): break
        j2 = np.clip(j + dj, 0, g.h - 1); i2 = np.clip(i + di, 0, g.w - 1); f = ~good & m[j2, i2]
        jj[f], ii[f] = j2[f], i2[f]; good |= f
    v = F[jj, ii]
    if v.ndim == 1: v = np.where(good, v, default)
    return v, good


def edges(g, d0=.02, d1=.075, hard=None, sig=1.2, min_len=6, corner=0.):
    """interior ink edges as [(pts canvas px, strength 0..1 per point, kind)]: kind 'occ' where a part lies in front of
    another (depth jump d0..d1 world units), 'seam' between hard-joined groups that touch (pairs in `hard`)"""
    lab, t, grp = g.lab, g.t, g.grp; h, w = lab.shape
    if hard is None: hard = {(a, b) for a in range(2, 6) for b in range(2, 6) if a != b} | {(a, 7) for a in range(7)} | {(7, a) for a in range(7)}
    HM = np.zeros((len(GROUPS) + 1, len(GROUPS) + 1), bool)
    for a_, b_ in hard: HM[a_, b_] = True
    tp = np.pad(np.where(g.mask, t, np.inf), 2, constant_values=np.inf); lp = np.pad(lab, 2, constant_values=-1); gp = np.pad(grp, 2, constant_values=-1)
    out = []
    OFF = [(0, 1), (0, -1), (1, 0), (-1, 0), (0, 2), (0, -2), (2, 0), (-2, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)]
    for L in np.unique(lab[lab >= 0]):
        m = (lab == L).astype(np.uint8)
        cs, _ = cv2.findContours(m, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
        for c in cs:
            if len(c) < min_len: continue
            c = c[:, 0, :]; x, y = c[:, 0] + 2, c[:, 1] + 2; t0 = tp[y, x]; g0 = gp[y, x]
            occ = np.zeros(len(c)); seam = np.zeros(len(c)); bg = np.zeros(len(c), bool)
            for dy, dx in OFF:
                ln = lp[y + dy, x + dx]; tn = tp[y + dy, x + dx]; gn = gp[y + dy, x + dx]; other = ln != L
                bg |= other & (ln < 0)
                jump = np.where(other & (ln >= 0), tn - t0, 0.)
                occ = np.maximum(occ, np.clip((jump - d0) / (d1 - d0), 0, 1))
                hp = HM[g0, gn]
                sm = other & (ln >= 0) & hp & (np.abs(tn - t0) <= d0 * 2.5) & ((ln > L) | (jump > 0))
                seam = np.maximum(seam, sm.astype(float))
            s = np.maximum(occ, seam); s[bg & (occ < .5)] = 0
            if len(s) > 12:                                   # close pinholes in a run, drop flecks
                on = s > .04; win = lambda f, op: op(np.stack([np.roll(f, k) for k in range(-3, 4)]), axis=0)
                on = win(win(on, np.any), np.all)
                s = np.where(on & (s <= .04), np.maximum(s, .25), s)
            kind = np.where((occ >= seam) | (g0 == G_CUFF) | (gp[y, x] == G_CUFF), 0, 1)
            P = c.astype(float) + [g.ox + .5, g.oy + .5]
            for a, b in runs(s > .04, closed=True, min_len=min_len):
                Q = take(P, a, b); S = take(s, a, b); K = take(kind, a, b)
                out.append((_round_corners(_smooth_open(Q, sig), corner), S, 'occ' if K.mean() < .5 else 'seam'))
    return out


# ============================================================================================ drawing surface
def hexc(c):
    c = c.lstrip('#'); return np.array([int(c[i:i + 2], 16) / 255. for i in (0, 2, 4)], f32)


@njit(cache=True, fastmath=True)
def _splat(cov, ox, oy, P, Wd):
    """max-union coverage of a polyline of round-cone segments (P canvas px, Wd full widths)"""
    h, w = cov.shape
    for k in range(P.shape[0] - 1):
        ax, ay, bx, by = P[k, 0], P[k, 1], P[k + 1, 0], P[k + 1, 1]
        r1 = Wd[k] * .5; r2 = Wd[k + 1] * .5
        if r1 < .05 and r2 < .05: continue
        L = math.sqrt((bx - ax) ** 2 + (by - ay) ** 2)
        rm = max(r1, r2) + 1.5
        x0 = int(math.floor(min(ax, bx) - rm - ox)); x1 = int(math.ceil(max(ax, bx) + rm - ox))
        y0 = int(math.floor(min(ay, by) - rm - oy)); y1 = int(math.ceil(max(ay, by) + rm - oy))
        x0 = max(x0, 0); y0 = max(y0, 0); x1 = min(x1, w - 1); y1 = min(y1, h - 1)
        if L < 1e-6:
            ux, uy = 1., 0.
        else:
            ux, uy = (bx - ax) / L, (by - ay) / L
        Lc = max(L, abs(r1 - r2) * 1.02 + 1e-4)
        for j in range(y0, y1 + 1):
            py = j + oy + .5 - ay
            for i in range(x0, x1 + 1):
                px = i + ox + .5 - ax
                along = px * ux + py * uy; across = abs(-px * uy + py * ux)
                d = _rc2(across, along, r1, r2, Lc)
                c = min(max(.5 - d, 0.), 1.)
                if c > cov[j, i]: cov[j, i] = c


def hatch(mask, ox, oy, gap=20., ang=1.1, length=60., seed=0, keep=.7, min_len=10.):
    """pen hatching inside a boolean mask (ROI px; ox, oy = canvas px of pixel (0, 0)): parallel dashes `gap` px apart at angle
    `ang` (rad), each up to `length` px, a random `keep` fraction of them.  -> list of canvas polylines"""
    h, w = mask.shape; r = np.random.default_rng(seed); out = []
    d = np.array([math.cos(ang), math.sin(ang)]); nrm = np.array([-d[1], d[0]])
    c = np.array([w / 2, h / 2]); R = math.hypot(w, h) / 2
    for off in np.arange(-R, R, gap):
        s = np.arange(-R, R, 1.5); P = c + nrm * (off + r.uniform(-.2, .2) * gap) + np.outer(s, d)
        ii, jj = P[:, 0].astype(int), P[:, 1].astype(int); ok = (ii >= 0) & (jj >= 0) & (ii < w) & (jj < h)
        inside = np.zeros(len(P), bool); inside[ok] = mask[jj[ok], ii[ok]]
        for a, b in runs(inside):
            t = a + int(r.uniform(0, length / 1.5))
            while t < b - 2:
                e = min(b, t + int(r.uniform(.55, 1.) * length / 1.5))
                if (e - t) * 1.5 >= min_len and r.random() < keep: out.append(P[t:e] + [ox, oy])
                t = e + int(r.uniform(.3, .9) * length / 1.5)
    return out


def _noise1(n, seed, scale):
    """smooth 1-D noise, n samples, about one bump per `scale` samples, -1..1"""
    r = np.random.default_rng(seed); m = max(3, int(n / max(scale, 1)) + 3); v = r.uniform(-1, 1, m)
    x = np.linspace(0, m - 2.0001, n); i = x.astype(int); f = x - i; f = f * f * (3 - 2 * f); return v[i] * (1 - f) + v[i + 1] * f


@njit(parallel=True, cache=True, fastmath=True)
def _over_c(buf, y0, x0, r, g_, b, cov, alpha):
    h, w = cov.shape
    for j in prange(h):
        for i in range(w):
            a = cov[j, i] * alpha
            if a <= 0.: continue
            q = buf[y0 + j, x0 + i]
            q[0] = q[0] * (1 - a) + r * a; q[1] = q[1] * (1 - a) + g_ * a; q[2] = q[2] * (1 - a) + b * a; q[3] = q[3] * (1 - a) + a


@njit(parallel=True, cache=True, fastmath=True)
def _over_img(buf, y0, x0, col, cov, alpha):
    h, w = cov.shape
    for j in prange(h):
        for i in range(w):
            a = cov[j, i] * alpha
            if a <= 0.: continue
            q = buf[y0 + j, x0 + i]
            for c in range(3): q[c] = q[c] * (1 - a) + col[j, i, c] * a
            q[3] = q[3] * (1 - a) + a


@njit(parallel=True, cache=True, fastmath=True)
def mix(col, c, a):
    """col += (c - col) * a in place (col (h, w, 3), c (3,), a (h, w))"""
    h, w = a.shape
    for j in prange(h):
        for i in range(w):
            t = a[j, i]
            if t <= 0.: continue
            for k in range(3): col[j, i, k] += (c[k] - col[j, i, k]) * t


class Sheet:
    """premultiplied RGBA float32 ROI in canvas px (ox, oy = canvas px of pixel (0, 0)); raster fills, ink strokes, cairo polygons.
    Every operation works only on the bounding box it touches."""

    def __init__(self, w, h, ox=0, oy=0):
        self.w, self.h, self.ox, self.oy = int(w), int(h), int(ox), int(oy)
        self.buf = np.zeros((self.h, self.w, 4), f32)

    def _box(self, pts, pad):
        """pixel box (x0, y0, x1, y1) of canvas points + pad, clipped to the sheet; None if empty"""
        P = np.asarray(pts, float).reshape(-1, 2)
        x0 = max(int(math.floor(P[:, 0].min() - pad)) - self.ox, 0); y0 = max(int(math.floor(P[:, 1].min() - pad)) - self.oy, 0)
        x1 = min(int(math.ceil(P[:, 0].max() + pad)) - self.ox, self.w); y1 = min(int(math.ceil(P[:, 1].max() + pad)) - self.oy, self.h)
        return (x0, y0, x1, y1) if x1 > x0 and y1 > y0 else None

    def over(self, col, cov, alpha=1., box=None):
        """paint colour (3,) or (h, w, 3) with coverage (h, w) 0..1 over the sheet (cov/col sized to box if box is given)"""
        x0, y0 = (0, 0) if box is None else box[:2]; cov = np.ascontiguousarray(cov, f32); col = np.asarray(col, f32)
        if col.ndim == 1: _over_c(self.buf, y0, x0, float(col[0]), float(col[1]), float(col[2]), cov, float(alpha))
        else: _over_img(self.buf, y0, x0, np.ascontiguousarray(col), cov, float(alpha))

    def poly_cov(self, polys, evenodd=True, box=None):
        """anti-aliased coverage of canvas polygons over the sheet (or over box)"""
        x0, y0, x1, y1 = box if box is not None else (0, 0, self.w, self.h); w, h = x1 - x0, y1 - y0
        s = cairo.ImageSurface(cairo.FORMAT_A8, w, h); c = cairo.Context(s); c.translate(-self.ox - x0, -self.oy - y0)
        c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD if evenodd else cairo.FILL_RULE_WINDING)
        for P in polys:
            P = np.asarray(P, float)
            if len(P) < 3: continue
            c.move_to(*P[0])
            for q in P[1:]: c.line_to(*q)
            c.close_path()
        c.fill(); s.flush()
        a = np.ndarray((h, s.get_stride()), np.uint8, s.get_data())[:, :w]
        return a.astype(f32) / 255.

    def fill(self, polys, col, alpha=1., clip=None, evenodd=True):
        if isinstance(polys, np.ndarray) and polys.ndim == 2: polys = [polys]
        polys = [np.asarray(p, float) for p in polys if len(p) >= 3]
        if not polys: return
        box = self._box(np.vstack(polys), 2)
        if box is None: return
        cv = self.poly_cov(polys, evenodd, box)
        if clip is not None: cv = cv * clip[box[1]:box[3], box[0]:box[2]]
        self.over(hexc(col) if isinstance(col, str) else col, cv, alpha, box)

    def line_cov(self, strokes, box=None):
        """coverage of strokes [(P, widths)] (canvas px) over the sheet (or over box)"""
        x0, y0, x1, y1 = box if box is not None else (0, 0, self.w, self.h)
        cov = np.zeros((y1 - y0, x1 - x0), f32)
        for P, Wd in strokes:
            if len(P) >= 2: _splat(cov, float(self.ox + x0), float(self.oy + y0), np.ascontiguousarray(P, float), np.ascontiguousarray(Wd, float))
        return cov

    def ink(self, strokes, col, alpha=1., clip=None):
        strokes = [(P, Wd) for P, Wd in strokes if len(P) >= 2]
        if not strokes: return
        box = self._box(np.vstack([P for P, _ in strokes]), max(float(np.max(Wd)) for _, Wd in strokes) + 3)
        if box is None: return
        cv = self.line_cov(strokes, box)
        if clip is not None: cv = cv * clip[box[1]:box[3], box[0]:box[2]]
        self.over(hexc(col) if isinstance(col, str) else col, cv, alpha, box)

    def rgba(self): return self.buf


def stroke(P, w, taper=(.3, .3), press=None, seed=0, wobble=.4, wvar=.12, closed=False, step=1.6, tmin=.0, tpx=None):
    """a hand-inked stroke: (points, widths) ready for Sheet.ink.  taper = fraction of the length that thins each end
    (capped at tpx px if given); press = per-point width factors (same length as P, resampled along); wobble px, wvar = width noise"""
    P = np.asarray(P, float)
    if len(P) < 2: return P, np.zeros(len(P))
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; Ltot = d[-1]
    if Ltot < 1e-3: return P[:1], np.zeros(1)
    n = max(2, int(math.ceil(Ltot / step)) + 1); s = np.linspace(0, Ltot, n)
    Q = np.c_[np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])]
    wf = np.ones(n) if press is None else np.interp(s, d, np.asarray(press, float))
    if not closed:
        t0, t1 = taper; L0, L1 = t0 * Ltot, t1 * Ltot
        if tpx is not None: L0, L1 = min(L0, tpx), min(L1, tpx)
        e0 = np.clip(s / max(L0, 1e-6), 0, 1) if L0 > 0 else np.ones(n); e1 = np.clip((Ltot - s) / max(L1, 1e-6), 0, 1) if L1 > 0 else np.ones(n)
        wf = wf * (tmin + (1 - tmin) * np.sin(np.minimum(e0, e1) * math.pi / 2) ** .9)
    if wvar > 0: wf = wf * (1 + wvar * _noise1(n, seed, 40 / step))
    if wobble > 0 and n > 3:
        tg = np.gradient(Q, axis=0); tg /= np.hypot(tg[:, 0], tg[:, 1])[:, None] + 1e-9; nm = np.c_[-tg[:, 1], tg[:, 0]]
        Q = Q + nm * (wobble * _noise1(n, seed + 77, 60 / step))[:, None]
    if closed: Q = np.vstack([Q, Q[:1]]); wf = np.r_[wf, wf[:1]]
    return Q, np.maximum(w * wf, 0)


# ============================================================================================ palm frame
def palm_frame(hand, cam, u0=.02, v0=.50, e=.05):
    """the cup of the palm on screen: o = screen point of the palm surface at hand (u0, v0); ex, ey, en = screen px per unit along
    the palm's tangent axes (x to the thumb, y to the fingers) and its normal; ax, ay, n = those axes in world; P = the point"""
    X, N, ok = hand.on_volar([(u0, v0)]); P = X[0]; n = unit(N[0])
    ax = unit(hand.Rw[:, 0] - n * (hand.Rw[:, 0] @ n)); ay = np.cross(n, ax)
    J = lambda v: (cam.px(P + v * e) - cam.px(P - v * e)) / (2 * e)
    return dict(o=cam.px(P), ex=J(ax), ey=J(ay), en=J(n), n=n, P=P, ax=ax, ay=ay)
