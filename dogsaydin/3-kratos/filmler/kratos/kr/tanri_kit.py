"""Kit for k13, k18, k19: posed heavy arms for kr.kratos busts, light blends, small helpers.

kr/kratos.py draws the bust arms as straight tubes hanging from the shoulders (kr/kratos_geo.arm_mesh).  k13 needs Kratos's arms
in other poses (hanging limp, then spread wide with clenched fists for the roar), full length with big fists.  `posed_arms` swaps
kratos_geo.arm_mesh for the length of one KR.draw call (restored afterwards, nothing is edited) so the posed arms go through
the very same cel pipeline as the torso (same planes, rim, ink).  The fists are part of the tube; `fist_ink` adds knuckles.

    with posed_arms({-1: arm(-1, up, fore), 1: arm(1, up, fore)}):
        d = KR.draw(...)
"""
import math
import numpy as np, cv2
from motor import W, H, hizli
from motor.paint import rgb, f32
from motor.ink import Cel, spl
from motor.karakter import cr3
from motor.kit import outline
from kr import kratos_geo as G
from kr import kratos as KR


# ------------------------------------------------------------------ lights
def lmix(a, b, t):
    """blend two kr.kratos light dicts (names or dicts) -> dict with numbers / rgb arrays"""
    A = KR.light_of(a); B = KR.light_of(b); t = float(np.clip(t, 0, 1)); out = {}
    for k in set(A) | set(B):
        if k == 'kv': continue
        va, vb = A.get(k, B.get(k)), B.get(k, A.get(k))
        if isinstance(va, str) and va.startswith('#'): va = rgb(va)
        if isinstance(vb, str) and vb.startswith('#'): vb = rgb(vb)
        if isinstance(va, str) or isinstance(vb, str): out[k] = va if t < .5 else vb; continue
        out[k] = tuple(np.asarray(va, float) * (1 - t) + np.asarray(vb, float) * t) if np.ndim(va) else float(va) * (1 - t) + float(vb) * t
    for k in ('base', 'shade', 'deep', 'rim', 'rim2', 'cool', 'line', 'spec'):
        if k in out: out[k] = np.asarray(out[k], f32)
    return out


# ------------------------------------------------------------------ tubes
def _unit(v):
    v = np.asarray(v, float); return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


def tube(path, radii, nf=40, sq=None, flat=None):
    """mesh (ny, nf, 3) + outward normals around a 3-D centre path with radii per point.  sq: superellipse power per point (2 round,
    3 boxy), flat: (a, b) per point = scale of the two cross axes.  Same parametrisation as kratos_geo.arm_mesh."""
    P = np.asarray(path, float); r = np.asarray(radii, float); n = len(P)
    T = np.gradient(P, axis=0); T = _unit(T)
    V = np.zeros_like(P); v = np.array([0., 0., 1.]) - T[0] * T[0, 2]
    if np.linalg.norm(v) < 1e-6: v = np.array([1., 0., 0.]) - T[0] * T[0, 0]
    V[0] = _unit(v)
    for i in range(1, n):                                                   # parallel transport: no twist
        v = V[i - 1] - T[i] * (V[i - 1] @ T[i]); V[i] = _unit(v)
    U = np.cross(V, T)
    ph = np.linspace(-math.pi, math.pi, nf)[None]; s, c = np.sin(ph), np.cos(ph)
    p = np.full(n, 2.) if sq is None else np.asarray(sq, float)
    k = (np.abs(s) ** p[:, None] + np.abs(c) ** p[:, None]) ** (-1 / p[:, None])
    fa, fb = (np.ones(n), np.full(n, .92)) if flat is None else (np.asarray(flat[0], float), np.asarray(flat[1], float))
    M = P[:, None] + (r[:, None] * k * s * fa[:, None])[..., None] * U[:, None] + (r[:, None] * k * c * fb[:, None])[..., None] * V[:, None]
    N = -G._normals(M)
    if np.mean(np.sum(N * (M - P[:, None]), -1)) < 0: N = -N
    return M, N


SHOULDER = (1.98, -2.15, -.50)                                           # torso coords (x = his left for side +1)


def arm(side, up, fore, Lu=3.05, Lf=2.75, fist=.70, sh=SHOULDER, thick=1.0, ny=60):
    """posed arm of side (+1 his left = +x) as (mesh, normals, joints).  up / fore = direction of upper arm / forearm in torso coords
    (x = his left, y up, z to the viewer) given for side +1 and mirrored in x for side -1.  Radii: heavy (biceps .70, forearm .62)
    and a big fist (~.66) at the end."""
    m = np.array([side, 1., 1.]); S = np.array(sh, float) * m
    u = _unit(np.asarray(up, float) * m); fo = _unit(np.asarray(fore, float) * m)
    E = S + u * Lu; Wr = E + fo * Lf; Fe = Wr + fo * .95 * fist
    # centre path: shoulder -> elbow (rounded) -> wrist -> fist end
    ctrl = np.array([S - u * .55, S + u * Lu * .5, E - u * .35, E + fo * .35, E + fo * Lf * .55, Wr, Wr + fo * .45 * fist, Fe])
    P = cr3(ctrl, 10)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = d / d[-1]
    # radius along the arc: deltoid root, biceps, elbow, forearm belly, wrist, fist, rounded end
    L = d[-1]; tw = (L - .95 * fist) / L; te = (Lu + .55) / L
    knots = [0, .05, te * .45, te * .85, te, te + .10, te + (tw - te) * .45, tw - .04, tw, tw + (1 - tw) * .35, 1.]
    rads = [.74, .78, .80, .66, .56, .64, .70, .50, .48, .70, .68]
    r = np.interp(t, knots, rads) * thick
    tc = tw + (1 - tw) * .62
    r = r * np.sqrt(np.clip((1 - t) / (1 - tc), 0, 1)) ** .8 + r * 0 * (t < tc)
    t0c = .09; r = r * np.sqrt(np.clip(t / t0c, 0, 1)) ** .6                   # rounded deltoid cap at the root
    r = np.maximum(r, .015)
    sq = np.interp(t, [0, tw - .02, tw + .05, 1], [2., 2., 3.2, 3.2])
    fa = np.interp(t, [0, tw, tw + .05, 1], [1., 1., 1.10, 1.10]); fb = np.interp(t, [0, tw, tw + .05, 1], [.92, .92, .86, .86])
    M, N = tube(P, r, nf=40, sq=sq, flat=(fa, fb))
    return M, N, dict(S=S, E=E, W=Wr, F=Fe, up=u, fore=fo, side=side)


class posed_arms:
    """with posed_arms({-1: arm(...), 1: arm(...)}): KR.draw(...) draws these arms instead of the hanging tubes"""
    def __init__(self, arms): self.arms = arms

    def __enter__(self):
        self.old = G.arm_mesh; A_ = self.arms
        def am(side, *a, **k): M, N, _ = A_[side]; return M, N
        G.arm_mesh = am; return self

    def __exit__(self, *e): G.arm_mesh = self.old; return False


def body_proj(d, yaw, pitch, roll, body_pose=None):
    """the BodyProj kr.kratos used for a draw (same defaults) -> project torso-space points"""
    by, bpi, br = body_pose if body_pose is not None else (.45 * yaw, .25 * pitch, .5 * roll)
    return KR.BodyProj(d['fx'], by, bpi, br)


def fist_ink(C, bp, J, k, ink='#1b0d10', seed=0, lit=None):
    """knuckle row, finger creases and the thumb on a tube fist (J = joints from arm())"""
    fo, side = J['fore'], J['side']; Wr, F = J['W'], J['F']
    cam = bp.cam(np.array([fo]))[0] - bp.cam(np.zeros((1, 3)))[0]
    # a cross axis on the fist facing the camera most
    up = np.array([0., 1., 0.]); a1 = _unit(np.cross(fo, up)); a2 = _unit(np.cross(fo, a1))
    best = max((a1, -a1, a2, -a2), key=lambda v: (bp.cam(np.array([v]))[0] - bp.cam(np.zeros((1, 3)))[0])[2])
    side_ax = _unit(np.cross(fo, best))
    c0 = Wr + fo * .62 + best * .50
    row = np.array([c0 + side_ax * q * .52 for q in np.linspace(-1, 1, 7)]); row = row + fo[None] * (.12 * (1 - np.linspace(-1, 1, 7) ** 2))[:, None]
    C.line(spl(bp.P3(row), n=6), 2.6 * k, ink, taper=(.2, .2), press=.3, seed=seed + 1)
    for q in (-.36, 0., .36):                                                # creases between the fingers
        a = Wr + fo * .40 + best * .55 + side_ax * q * .55; b = Wr + fo * .98 + best * .30 + side_ax * q * .55
        C.line(bp.P3(np.array([a, (a + b) / 2 + best * .05, b])), 2.0 * k, ink, taper=(.3, .5), press=.3, seed=seed + 5 + int(q * 10))
    th = np.array([Wr + fo * .18 + best * .45 - side_ax * .62, Wr + fo * .45 + best * .62 - side_ax * .30, Wr + fo * .60 + best * .60 + side_ax * .05])
    C.line(spl(bp.P3(th), n=6), 2.4 * k, ink, taper=(.2, .6), press=.3, seed=seed + 9)


def sum_layers(Ls):
    o = np.zeros((H, W, 4), f32)
    for L in Ls: o = hizli.kat4(o, L, True)
    return o


def ramp_t(f, a, b):
    """eased 0..1 between frames a and b"""
    t = float(np.clip((f - a) / max(1e-6, b - a), 0, 1)); return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ a tilting stand camera over tall plates
class TCam:
    """view centre (cx, cy) in world px (world = design px of the frame at rest, y may go negative above it), zoom z about the
    frame centre.  plate(img, ox, oy) warps a plate whose pixel (u, v) is world (u - ox, v - oy)."""
    def __init__(self, z, cx, cy): self.z, self.cx, self.cy = float(z), float(cx), float(cy)

    def spt(self, P):
        P = np.asarray(P, float); return (P - [self.cx, self.cy]) * self.z + [W / 2, H / 2]

    def plate(self, img, ox, oy, border=cv2.BORDER_REFLECT_101):
        z = self.z; Mx = np.float32([[z, 0, (-ox - self.cx) * z + W / 2], [0, z, (-oy - self.cy) * z + H / 2]])
        return cv2.warpAffine(img, Mx, (W, H), flags=cv2.INTER_LINEAR, borderMode=border)


FIST = np.array([(0, -.42), (.30, -.58), (.62, -.62), (.92, -.54), (1.05, -.30), (1.08, -.05), (1.07, .20), (1.02, .45), (.86, .60), (.55, .60), (.25, .54), (0, .44)])
THUMB = np.array([(.30, -.60), (.60, -.70), (.86, -.56), (.90, -.30), (.76, -.22), (.56, -.40), (.36, -.44)])


def fist2d(C, bp, J, s, L, skin=0., seed=0, scale=1.0, flip=1.):
    """a drawn clenched fist over the tube's end: back of the hand, four curled fingers with knuckle bumps, the thumb across.
    L = kr.kratos light (light_of result).  s = px per unit of the bust.  Returns the fist polygon (screen)."""
    Wr, fo, side = J['W'], J['fore'], J['side']
    a0, a1 = bp.P3(np.array([Wr - fo * .05, Wr + fo * .6]))
    ax = a1 - a0; ln = np.hypot(*ax) + 1e-9; ax = ax / ln; nv = np.array([-ax[1], ax[0]]) * side * flip
    sz = s * 1.18 * scale
    def P(q): q = np.asarray(q, float); return a0 + np.outer(q[:, 0] * sz, ax) + np.outer(q[:, 1] * sz, nv)
    sk = KR.lit(L, KR.mixc(KR.MAT['tan'], KR.MAT['ash'], skin)); sh = sk * KR.C3(L['shade']); ink = KR.C3(L['line'])
    lite = np.clip(sk * np.array(L['gain'], f32), 0, 1)
    kv = L['kv']; key2 = np.array([kv[0], -kv[1]]); key2 = key2 / (np.hypot(*key2) + 1e-9)
    F = spl(P(FIST), True, n=6); C.fill(F, sk); C.clip(F)
    C.fill(F + key2 * -.62 * sz, sh)                                   # the half away from the key in shade
    C.fill([F, F - key2 * .16 * sz], lite, .9, evenodd=True)                 # a lit plane toward the key
    C.unclip()
    lw = max(1.4, .055 * s)
    for v in (-.30, -.02, .26):                                              # finger separations, curling round the end
        C.line(spl(P([(.70, v), (.92, v + .02), (1.04, v + .04)]), n=5), lw * .8, ink, taper=(.2, .6), press=.3, seed=seed + int(v * 50))
    kn = spl(P([(.66, -.52), (.72, -.38), (.68, -.16), (.74, .04), (.70, .24), (.76, .42), (.72, .56)]), n=5)
    C.line(kn, lw * .75, ink, taper=(.3, .3), press=.3, seed=seed + 3, alpha=.8)
    Th = spl(P(THUMB), True, n=5); C.fill(Th, sk); C.clip(Th); C.fill(Th + key2 * -.40 * sz, sh); C.unclip()
    outline(C, Th, lw * .9, ink, seed=seed + 5)
    outline(C, F, lw * 1.25, ink, seed=seed + 7)
    return F


def lerp3(a, b, t):
    """linear blend of two vectors (tuples) -> tuple"""
    return tuple(np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t)
