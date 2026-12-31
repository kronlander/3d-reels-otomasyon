"""k18: the colossal Ares below the head: flesh, muscled cuirass, pauldrons with horns, bracers, plated gauntlets, cloak.

Body units: 1 = eye line to chin.  Body frame: origin = the wound (breastbone), x = his left = screen right, y up, z toward the viewer.
Side +1 = his left arm (screen right), -1 = his right arm (screen left).  Rigid armour is built once in local frames and posed per frame;
the flesh of the arms and the neck is sculpted and meshed again for every pose, so the muscles follow the joints.

    A = body(pose, f, crack=0.)   -> list of dev_mesh.Part (world units), info dict (joints, wound, head anchor ...)
pose = dict(R=3x3 body rotation, t=(x, y, z), arms={-1: arm dict, 1: arm dict}, wind=...), see dev_pose.py
"""
import math
import numpy as np
from motor.ink import spl, resample
from motor.karakter import cr3
from motor.el3b import build as hand_build, pose as hand_pose, Hand
from kr.dev_mesh import Mesh, Part, Sculpt, unit, rot, axes, sheet, tube, bead, horn, lump, join

SKIN, ARMOR, BRONZE, CLOTH, HORN, DARK, PLATE = range(7)
_G = {}


def cr(P, n=8): return cr3(np.asarray(P, float), n)


def interp(t, k, v): return np.interp(t, k, v)


def once(name):
    def deco(fn):
        def g(*a):
            key = (name,) + a
            if key not in _G: _G[key] = fn(*a)
            return _G[key]
        return g
    return deco


# ==================================================================================================== torso: the muscled cuirass
def _torso(cut=True):
    S = Sculpt()
    S.ell((0, -.30, -.40), (1.98, 2.05, 1.18), k=0)                                      # rib cage
    S.cone((-1.70, .92, -.42), (1.70, .92, -.42), .74, .74, k=.55)                       # shoulder girdle
    S.ell((0, -2.6, -.42), (1.42, 1.9, .98), k=.45)                                      # waist
    for sg in (-1, 1):
        S.ell((sg * 1.62, -.55, -.42), (.66, 1.45, .80), rot('z', -sg * .20), k=.22)     # latissimus, flaring under the arms
        for i in range(3): S.ell((sg * (1.52 - .09 * i), -.82 - .36 * i, .30 - .02 * i), (.44, .15, .28), rot('z', sg * .55) @ rot('y', sg * .7), k=.07)    # serratus teeth
        S.ell((sg * .98, -2.35, .12), (.52, .95, .60), rot('z', sg * .12), k=.12)        # obliques
        for i, (y, w) in enumerate(((-.90, .46), (-1.52, .45), (-2.14, .43), (-2.85, .42))): S.ell((sg * .42, y, .60 - .03 * i), (w, .33 + .06 * (i == 3), .27), rot('z', -sg * .10), k=.055)
        S.ell((sg * .93, .24, .43), (1.02, .74, .60), rot('z', sg * .16) @ rot('x', .10), k=.09)        # pectoral plates: heavy, square lower edge
        S.ell((sg * 1.02, .02, .52), (.80, .46, .52), rot('z', sg * .12), k=.12)
    if cut:
        S.ell((0, 1.95, -.18), (.92, 1.45, .84), k=.04, op='cut')                 # neckline
        for sg in (-1, 1): S.ell((sg * 2.72, .62, -.25), (.92, 1.25, 1.9), rot('z', -sg * .14), k=.04, op='cut')
    return S


@once('cuirass')
def cuirass():
    S = _torso(); m = S.mesh((-2.5, -4.6, -1.8), (2.5, 1.9, 1.35), .052)
    U = _torso(False); lines = []
    L = lambda P, w, col=None, tp=(.35, .4): lines.append((S.front(spl(P, n=10), lift=.012)[0], w, col, tp))
    for sg in (-1, 1):
        X = lambda P: [(sg * x, y) for x, y in P]
        L(X([(.10, -.44), (.50, -.60), (1.05, -.60), (1.52, -.36), (1.78, .06)]), 2.2)                     # under the breast plate
        L(X([(.16, -.32), (.52, -.47), (1.03, -.47), (1.46, -.25), (1.70, .12)]), 2.6, '#a8763a', (.15, .3))                    # engraved line following it
        L(X([(.34, .98), (.78, .78), (1.20, .80), (1.62, .62)]), 1.3)                                     # collar bone line
        L(X([(.24, .50), (.62, .60), (1.10, .62), (1.62, .44)]), 1.7, '#9a6a38', (.1, .5)); L(X([(.24, .34), (.60, .42), (1.04, .42), (1.46, .26)]), 1.3, '#8a5e34', (.1, .6))    # inlaid bronze, sweeping out from the spearhead
        L(X([(.05, -.60), (.045, -1.3), (.05, -2.3)]), 1.7)
        for y in (-1.21, -1.83, -2.47): L(X([(.06, y + .02), (.40, y - .03), (.80, y + .07)]), 1.5)
        L(X([(.90, -.66), (.96, -1.3), (.88, -2.0), (.92, -2.7)]), 1.5)
        for i in range(3): L(X([(1.10, -.98 - .37 * i), (1.34, -.92 - .37 * i), (1.62, -.70 - .37 * i)]), 1.4)
    L([(0, .98), (0, .3), (0, -.44)], 1.8)
    # neckline: a raised bronze bead where the cone cuts the plate, and the raised collar
    th = np.linspace(-math.pi, math.pi, 73); ring = []
    for a in th:
        x, z = .92 * math.sin(a), -.18 + .80 * math.cos(a); y = 2.4
        for _ in range(120): y -= min(max(float(U.eval(np.array([[x, y, z]]))[0]), .0008), .1)
        ring.append((x, max(y, .80), z))
    ring = np.array(ring); trim = [bead(ring, .055, 8, ref=(0, 1, 0))]
    up = np.array([(1.12 * math.sin(a), 0, -.14 + 1.02 * math.cos(a)) for a in th]); hgt = .30 + .42 * (1 - np.cos(th)) / 2 + .06 * np.cos(2 * th); front = np.exp(-(th / .22) ** 2); hgt = hgt * (1 - .45 * front)
    top = np.c_[up[:, 0], ring[:, 1] + hgt, up[:, 2]]; v = np.linspace(0, 1, 9)[:, None, None]; mid = ring * .5 + top * .5; mid[:, [0, 2]] *= .95
    G = ring[None] * (1 - v) ** 2 + 2 * mid[None] * v * (1 - v) + top[None] * v ** 2; col = sheet(G, out=np.array([0, 1.0, .15]), wrap=True); trim.append(bead(top, .06, 8, ref=(0, 1, 0)))
    # armholes: bronze beads on the front of the cut
    for sg in (-1, 1):
        q = np.array([(sg * x, y) for x, y in ((1.86, 1.22), (1.80, .70), (1.86, .10), (1.98, -.42))]); P = S.front(spl(q, n=12), lift=.02)[0]; trim.append(bead(P, .050, 8))
    # the spearhead relief on the breastbone
    n, k = 28, 9; t = np.linspace(0, 1, n); y = .78 - 1.46 * t; w = interp(t, [0, .10, .34, .52, .72, .78, 1.], [.010, .075, .185, .15, .055, .060, .050]); s = np.linspace(-1, 1, k)
    xy = np.stack([np.outer(w, s), np.repeat(y[:, None], k, 1)], -1); B, _ = S.front(xy.reshape(-1, 2)); B = B.reshape(n, k, 3); B[..., 2] = B[:, [0, -1], 2].min(1)[:, None] * 0 + B[..., 2].max(1)[:, None] + .03 + .085 * (1 - np.abs(s))[None] * np.minimum(1, w / .1)[:, None]
    sp = sheet(B, out=B.mean((0, 1)) - [0, 0, 5]); trim2 = join([sp])
    spine = B[:, k // 2] + [0, 0, .006]
    return dict(S=S, m=m, lines=lines, trim=join(trim), collar=col, spear=trim2, spear_line=(spine, 1.4), crossbar=lump(B[20, k // 2] + [0, 0, -.02], (.17, .055, .07)))


# ==================================================================================================== pauldron (side +1; local: origin = shoulder joint, x outward, y up, z front)
PC, PR = np.array([-.10, .04, .02]), np.array([1.30, 1.20, 1.30])


def _pp(a, b, r):
    """point on the shoulder ellipsoid: a = degrees over the shoulder from straight up toward the arm, b = degrees to the front"""
    a, b = np.radians(a), np.radians(b); return PC + np.stack([np.sin(a) * np.cos(b), np.cos(a) * np.cos(b), np.sin(b)], -1) * PR * np.asarray(r)[..., None]


@once('pauldron')
def pauldron():
    plates, trims, lines, horns, rings = [], [], [], [], []
    #        a0    a1   half-width b, radius at a0 / a1
    spec = [(-50, 26, 66, .99, 1.13), (12, 64, 68, .98, 1.10), (50, 93, 56, 1.0, 1.075)]
    for j, (a0, a1, bw, r0, r1) in enumerate(spec):
        n, m = 26, 40; u = np.linspace(0, 1, n)[:, None]; s = np.linspace(-1, 1, m)[None]; b = s * bw
        lo = a1 - 15 * np.abs(s) ** 2.2 + 5 * np.cos(s * math.pi / 2) ** 6; hi = a0 + 9 * np.abs(s) ** 2                                   # pointed lower edge, rounded corners
        a = hi + (lo - hi) * u; r = r0 + (r1 - r0) * u ** 2.2 + .030 * np.exp(-((u - .80) / .05) ** 2); P = _pp(a, np.repeat(b, n, 0), r)
        plates.append(sheet(P, out=PC))
        e = np.vstack([P[:, 0], P[-1, 1:], P[::-1, -1][1:]]) if j else np.vstack([P[:, 0], P[-1, 1:], P[::-1, -1][1:], P[0, ::-1][1:]])
        e = resample3(e, .05); trims.append(bead(e, .046, 8, ref=(0, 1, 0)))
        for q, w in ((.68, 1.3), (.16, .9)): i = int(q * (n - 1)); nn = unit(P[i] - PC); lines.append((P[i, 3:-3] + nn[3:-3] * .012, w, None, (.2, .2)))
        for q in np.linspace(-.78, .78, 5): i = int(.88 * (n - 1)); jx = int((q + 1) / 2 * (m - 1)); nn = unit(P[i, jx] - PC); rings.append(lump(P[i, jx] + nn * .01, .036, 6, 8))        # rivets
    #  five horns along the crest; the middle one longest; out and up
    for (a, b, L, r, up) in ((-34, 6, .86, .17, .42), (-9, -8, 1.24, .21, .46), (18, 6, 1.78, .25, .50), (46, -4, 1.40, .22, .62), (72, 6, 1.04, .185, .78)):
        p = _pp(np.array(a * 1.), np.array(b * 1.), np.array(1.02)); nn = unit((p - PC) / PR ** 2); d = unit(nn * .95 + np.array([.62, .02, .03 * b / 6]))
        h, C, rr = horn(p - nn * .06, d, L, r, np.array([-.10, up, .0]), flare=.55); horns.append(h)
        ring = tube(C[2:4], rr[2:4] * 1.14 + .012, 14, caps=False, flat=(1., .86)); rings.append(ring)
        T = unit(np.gradient(C, axis=0)); sd = unit(np.cross(T, [0, 0, 1.])); fr = np.cross(sd, T); fr = np.where((fr[:, 2] > 0)[:, None], fr, -fr)
        for q in range(4, 16, 3):                                                   # growth rings on the horn
            an = np.linspace(-1.2, 1.2, 9); lines.append((C[q] + rr[q] * 1.02 * (np.sin(an)[:, None] * sd[q] + np.cos(an)[:, None] * fr[q] * .88), .9, None, (.3, .3)))
    return dict(plates=plates, trims=trims, horns=horns, rings=rings, lines=lines)


def resample3(P, step):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(4, int(d[-1] / step)); s = np.linspace(0, d[-1], n); return np.stack([np.interp(s, d, P[:, i]) for i in range(3)], -1)


# ==================================================================================================== bracer (local: y from the elbow to the wrist, 0..L; z = back of the forearm; x = thumb side)
LU, LF = 2.75, 2.45                                                         # upper arm, forearm


@once('bracer')
def bracer():
    n = 30; t = np.linspace(0, 1, n); y = LF * (.13 + .85 * t); r = interp(t, [0, .06, .30, .70, .93, 1.], [.68, .64, .63, .53, .455, .50]); C = np.c_[0 * y, y, 0 * y]
    ridge = lambda q, ph: 1 + .105 * (np.exp(-((ph - .46) / .13) ** 2) + np.exp(-((ph + .46) / .13) ** 2)) * np.clip((.97 - q) / .1, 0, 1) * np.clip((q - .05) / .08, 0, 1)
    shell = tube(C, r, 44, sq=2.35, flat=(1., .96), caps=True, mod=ridge)
    def band(t0, t1, k, nf=36): q = np.linspace(t0, t1, 5); rr = np.interp(q, t, r) * k * np.array([.985, 1.01, 1.015, 1.01, .985]); return tube(np.c_[0 * q, LF * (.13 + .85 * q), 0 * q], rr, nf, sq=2.35, flat=(1., .96), caps=True)
    bands = [band(.0, .075, 1.075), band(.90, .975, 1.11), band(.40, .455, 1.125)]; studs = []
    for tt, rr in ((.037, .725), (.427, .675)):
        for a in np.linspace(-1.35, 1.35, 5): studs.append(lump((rr * math.sin(a), LF * (.13 + .85 * tt), rr * .96 * math.cos(a)), .045, 6, 8))
    # elbow cop: a pointed plate over the point of the elbow
    m, k = 16, 22; u = np.linspace(0, 1, m)[:, None]; s = np.linspace(-1, 1, k)[None]; w = 1.05 * (1 - .75 * u ** 1.6); ph = s * w; yy = LF * .17 - .66 * u + .10 * np.abs(s) ** 2 * (1 - u); rr = .74 - .10 * u ** 2 + .06 * np.sin(math.pi * u)
    P = np.stack([np.sin(ph) * rr, np.repeat(yy, 1, 1) * np.ones_like(ph), np.cos(ph) * rr * 1.02 + .03], -1); cop = sheet(P, out=np.array([0, LF * .1, 0.]))
    e = resample3(np.vstack([P[:, 0], P[-1, 1:], P[::-1, -1][1:]]), .05); bands.append(bead(e, .042, 8))
    lines = []
    for a in (-1.02, 0., 1.02):
        q = np.linspace(.12, .86, 24); rr = np.interp(q, t, r) * 1.02; lines.append((np.c_[rr * math.sin(a), LF * (.13 + .85 * q), rr * .96 * math.cos(a)], 1.1))
    return dict(shell=shell, bands=join(bands), studs=join(studs), cop=cop, lines=lines)


# ==================================================================================================== gauntlet: the el3b hand rig (joint frames) with plates instead of flesh
GS = 1.18                                                                    # hand units -> body units


class Rig(Hand):
    """only the joints of the el3b hand"""
    def _parts(self): pass


HB = hand_build(rad=dict(index=(.150, .136, .122, .10), middle=(.156, .142, .126, .10), ring=(.146, .132, .118, .096), little=(.128, .116, .104, .086)))


@once('seg')
def _seg(name, i):
    """a finger plate: bone frame, y along the bone, z to the palm; a flared lip at the root overlaps the plate before it"""
    if name == 'thumb': L = HB['thumb']['seg'][i]; r0, r1 = (.165, .150, .135, .10)[i], (.150, .135, .10, .06)[i]
    else: L = HB['seg'][name][i]; r0, r1 = HB['rad'][name][i], HB['rad'][name][i + 1]
    t = np.linspace(0, 1, 13); tip = i == 2
    r = r0 + (r1 - r0) * t; r = r * interp(t, [0, .10, .28, .75, 1], [1.17, 1.13, 1.0, .97, .93])
    if tip: r = r0 * interp(t, [0, .10, .30, .60, .82, .94, 1.0], [1.16, 1.12, .98, .84, .60, .34, .05])
    y = L * (-.05 + (1.06 if not tip else 1.16) * t); z = -.055 * r0 / .15 * np.sin(math.pi * np.clip(t, 0, 1)) + (.05 * t ** 3 if tip else 0)
    m = tube(np.c_[0 * t, y, z], r, 20, sq=2.7, flat=(1., .90), ref=(0, 0, -1.)); ln = []
    P = np.c_[0 * t[1:-1], y[1:-1], z[1:-1] - r[1:-1] * .905 - .004]; ln.append((P, .9, None, (.2, .5)))              # the ridge along the back of the plate
    return m, ln


@once('palm')
def _palm():
    t = np.linspace(0, 1, 18); y = -.10 + .96 * t; w = interp(t, [0, .15, .5, .85, 1.], [.255, .275, .325, .385, .36]); h = interp(t, [0, .2, .6, 1.], [.185, .20, .185, .150])
    m = tube(np.c_[.02 * t, y, .01 * np.ones_like(t)], np.ones_like(t), 40, sq=3.2, flat=(w, h), ref=(0, 0, -1.))
    # back plate: a shield over the metacarpals with a central ridge
    n, k = 18, 17; u = np.linspace(0, 1, n)[:, None]; s = np.linspace(-1, 1, k)[None]; wd = interp(u[:, 0], [0, .15, .7, 1.], [.20, .27, .355, .365])[:, None]
    yy = .02 + .80 * u + .07 * u * (1 - s ** 2) - .05 * (1 - u) * (1 - np.abs(s)); zz = -(.205 + .075 * (1 - np.abs(s) ** 1.7) * (1 - .25 * u)) + .02 * u
    P = np.stack([s * wd + .02 * u, yy * np.ones_like(s), zz * np.ones_like(u)], -1); plate = sheet(P, out=np.array([0, .4, .5]))
    e = np.vstack([P[:, 0], P[-1, 1:], P[::-1, -1][1:], P[0, ::-1][1:]]); trim = bead(resample3(e, .04), .026, 7, ref=(0, 0, 1.)); ridge = P[1:-1, k // 2] - [0, 0, .012]
    return m, plate, trim, [(ridge, 1.2), (P[2:-2, 3] - [0, 0, .010], .9), (P[2:-2, -4] - [0, 0, .010], .9)]


def gauntlet(sd, Rw, pos, hp, gid):
    """parts of a plated hand.  Rw: columns = (toward the thumb, toward the fingers, out of the palm) of a RIGHT hand; the left hand is
    the mirror image (x of the local hand flipped).  pos = wrist"""
    F = np.diag([1. if sd < 0 else -1., 1., 1.]); R0 = np.asarray(Rw, float); rig = Rig(HB, hp); out = []; J = rig.J; g = gid
    def put(m, mat, o=(0, 0, 0), R=np.eye(3), lines=(), seam=1.):
        nonlocal g
        M = R0 @ F; tf = lambda P: (np.asarray(P, float) @ np.asarray(R).T + o) @ M.T * GS + pos
        q = Mesh(tf(m.V), m.T, m.N @ np.asarray(R).T @ M.T, m.uv); out.append(Part(q, mat, g, lines=[(tf(l[0]), *l[1:]) for l in lines], seam=seam)); g += 1
    pm, plate, trim, pl = _palm(); put(pm, DARK); put(plate, PLATE, lines=pl); put(trim, BRONZE, seam=.6)
    # the palm: a leather glove with three sewn plates, the ball of the thumb, the outer edge, the bar under the fingers
    put(lump((.175, .27, .125), (.150, .265, .115), 14, 22), ARMOR, seam=.8); put(lump((-.165, .30, .125), (.135, .285, .105), 14, 22), ARMOR, seam=.8); put(lump((.005, .715, .105), (.315, .105, .105), 14, 26), PLATE, seam=.8)
    for n in ('thumb', 'little', 'ring', 'middle', 'index'):
        for i in range(3):
            o, R = J[n + str(i)]; m, ln = _seg(n, i); put(m, PLATE if i != 1 else ARMOR, o, R, ln)
        if n != 'thumb':                                                    # knuckle: a round guard with a bronze stud
            o, R = J[n + '0']; Rb = J[n + '_base'][1]; r = HB['rad'][n][0]; Rm = (Rb + R) / 2
            put(lump(np.zeros(3), (r * 1.10, r * 1.02, r * 1.10), 12, 18), PLATE, o - Rb[:, 2] * .03, Rb); zz = unit(-(Rm[:, 2]) + .15 * Rm[:, 1])
            put(join([lump(np.zeros(3), (r * .62, r * .62, r * .34), 8, 14), lump((0, 0, r * .2), (r * .30, r * .30, r * .62), 8, 12)]), BRONZE, o - Rb[:, 2] * .03 + zz * r * .98, axes(Rm[:, 1], zz), seam=.8)
    return out, g


# ==================================================================================================== flesh
def arm_flesh(S, E, Wr, h=.075):
    """upper arm and elbow, sculpted for this pose: deltoid (three heads), biceps, brachialis, triceps, elbow, forearm root"""
    u = unit(E - S); fo = unit(Wr - E); L = np.linalg.norm(E - S); b = fo - u * (fo @ u); nb = np.linalg.norm(b); b = unit(b) if nb > .08 else unit(np.cross(u, [0, 1., .2])); sd = np.cross(u, b); bend = float(np.clip(1 - fo @ u, 0, 1.6)) / 1.6
    Q = Sculpt(); A = lambda y, x=b, z=sd: np.c_[np.cross(unit(y), unit(x)) * 0 + np.cross(unit(y), z), unit(y), z]
    F = np.c_[b, u, np.cross(b, u)]                                           # columns: biceps side, along the bone, across
    Q.cone(S, E, .60, .44, k=0)
    Q.ell(S + u * .42, (.72, .98, .74), F, k=.10)                                # deltoid mass
    for w, a in ((.36, .42), (-.05, .60), (-.40, .40)): Q.ell(S + u * .66 + unit(b * w + np.cross(b, u) * 0) * .30 * np.sign(w or 1) * (abs(w) > .1), (.46, .74 + .1 * a, .60), F, k=.06)
    Q.ell(S + u * (L * .60) + b * (.27 + .05 * bend), (.42 + .07 * bend, .76 - .08 * bend, .46), F, k=.035)      # biceps
    Q.ell(S + u * (L * .74) + np.cross(b, u) * .24 + b * .02, (.30, .55, .30), F, k=.07)                       # brachialis
    Q.ell(S + u * (L * .74) - np.cross(b, u) * .24 + b * .02, (.30, .55, .30), F, k=.07)
    Q.ell(S + u * (L * .50) - b * .31 + np.cross(b, u) * .17, (.38, .84, .34), F, k=.03)                       # triceps, two heads
    Q.ell(S + u * (L * .50) - b * .31 - np.cross(b, u) * .17, (.38, .84, .34), F, k=.03)
    Q.ell(E - b * .06, (.44, .46, .44), F, k=.12)
    Q.cone(E, E + fo * 1.0, .47, .52, k=.10)
    c = np.cross(b, u); Q.ell(E + fo * .45 + c * .26, (.30, .72, .34), np.c_[c, fo, np.cross(c, fo)], k=.07); Q.ell(E + fo * .45 - c * .26, (.30, .72, .34), np.c_[c, fo, np.cross(c, fo)], k=.07)
    P = np.array([S, E, E + fo]); m = Q.mesh(P.min(0) - 1.15, P.max(0) + 1.15, h, ne=.03); lines = []
    # muscle lines that belong to the drawing: the deltoid's edge, the groove between biceps and triceps
    for s_ in (-1, 1):
        q = np.array([S + u * L * t + c * s_ * .62 + b * w for t, w in ((.34, .34), (.47, .16), (.56, .02), (.70, -.04), (.86, -.02))]); lines.append((Q.project(spl3(q), lift=.012)[0], 1.7))
        q = np.array([S + u * L * t + c * s_ * w + b * v for t, w, v in ((.30, .60, -.50), (.44, .66, -.22), (.52, .60, .10), (.46, .52, .42))]); lines.append((Q.project(spl3(q), lift=.012)[0], 1.4))
    return m, lines


def spl3(P, n=8): return cr3(np.asarray(P, float), n)


def neck_flesh(Hb, R=None, h=.075):
    """neck and trapezius from the collar to the skull base Hb (body frame)"""
    Q = Sculpt(); Hb = np.asarray(Hb, float); r0 = np.array([0, .75, -.45])
    Q.cone(r0, Hb, .74, .60, k=0)
    for sg in (-1, 1):
        Q.cone(r0 * .35 + Hb * .65 + [sg * .34, .12, -.28], (sg * 1.95, 1.02, -.42), .46, .40, k=.22)                    # trapezius
        Q.cone(Hb + [sg * .52, .06, .0], (sg * .20, .95, .42), .15, .15, k=.07)                                         # sternomastoid
    m = Q.mesh((-2.6, .3, -1.6), (2.6, float(Hb[1]) + .7, float(Hb[2]) + 1.0), h, ne=.03); lines = []
    return m, lines


# ==================================================================================================== cloak
def _hash(i, k): v = math.sin(i * 127.1 + k * 311.7) * 43758.5453; return v - math.floor(v)


@once('hem')
def _hem(nu):
    """torn hem: 0..1 fraction of the full length kept in every column (static: the tears belong to the cloth)"""
    u = np.linspace(0, 1, nu); h = .90 + .05 * np.sin(u * 23) + .035 * np.sin(u * 61 + 1)
    for j in range(15):
        c = (j + .2 + .6 * _hash(j, 1)) / 15.; w = .008 + .016 * _hash(j, 2); d = .10 + .30 * _hash(j, 3) ** 1.5; q = (u - c) / w; h -= d * np.clip(1 - np.abs(np.where(q > 0, q * .45, q)), 0, 1) ** 1.25
    return h


def cloak(R, t, time, lift=0., stream=1., nu=560, nv=64):
    """a sheet hung from under the pauldrons, blown out to his left (screen right): body-frame anchors, world-space fall.
    stream 0 hangs .. 1 blown; lift raises the tail (as he falls back)"""
    u = np.linspace(0, 1, nu); v = np.linspace(0, 1.0, nv)[:, None]; x0 = -2.75 + 5.5 * u; top = np.c_[x0, 1.12 - .16 * np.abs(x0) ** 1.3 * .5, -1.05 + .12 * np.abs(x0)] @ np.asarray(R).T + t
    # direction of fall per column: left columns hang and drift, right columns stream out in the hot wind
    a0 = np.radians(interp(u, [0, .25, .5, .75, 1.], [-118, -100, -86, -56, -30])); a1 = a0 + np.radians(interp(u, [0, .5, 1.], [-10, 6, 34])) * stream + np.radians(18) * lift * u
    Ln = interp(u, [0, .3, .6, .85, 1.], [6.6, 7.2, 7.4, 6.0, 5.2]); w = 2 * math.pi * .55 * time
    ang = a0 + (a1 - a0) * v ** 1.2 + .10 * stream * v * np.sin(5.2 * v - w + 3 * u); ds = Ln / (nv - 1)
    dx = np.cos(ang) * ds; dy = np.sin(ang) * ds; X = top[:, 0] + np.cumsum(dx, 0) - dx[:1]; Y = top[:, 1] + np.cumsum(dy, 0) - dy[:1]
    ph = 2 * math.pi * (7.0 * u + .35 * np.sin(4 * u)) + .8 * np.sin(2.4 * v - w * .8 + 6 * u) * v; f = np.sin(ph); f = np.sign(f) * np.abs(f) ** .75; amp = .10 + .42 * v ** .8
    Z = top[:, 2] - .30 * v * (1 + v) + amp * f + .35 * stream * v * np.sin(3.1 * v - w + 2.2 * u)
    P = np.stack([X, Y, Z], -1); i = v * _hem(nu)[None] * (nv - 1); i0 = np.minimum(i.astype(int), nv - 2); fr = (i - i0)[..., None]; j = np.arange(nu)[None]
    P = P[i0, j] * (1 - fr) + P[i0 + 1, j] * fr; return sheet(P, out=P.mean((0, 1)) - [0, 0, 60])                   # the hem cuts every column short: torn edge


# ==================================================================================================== assembly
SH = np.array([2.32, .92, -.30])                                            # shoulder joint (side +1), body frame


def body(pose, f, seed=0, flesh_h=.075, only=None):
    """-> (parts, info).  pose: R, t (body frame -> world), head (skull base in the body frame), arms[sd] = dict(E, W: elbow and wrist in the
    BODY frame (lengths are normalised), roll: bracer roll, hR: hand rotation (world, right-hand columns), hp: el3b hand pose),
    cloak = dict(...) or None"""
    R, t = np.asarray(pose['R'], float), np.asarray(pose['t'], float); w = lambda P: np.asarray(P, float) @ R.T + t; parts = []; info = dict(R=R, t=t, joints={})
    def rigid(m, Rm, o, mat, gid, lines=(), mir=False, seam=1., cast=True):
        F = np.diag([-1., 1, 1]) if mir else np.eye(3); M = np.asarray(Rm) @ F; tf = lambda P: np.asarray(P, float) @ M.T + o
        parts.append(Part(Mesh(tf(m.V), m.T, m.N @ M.T, m.uv), mat, gid, lines=[(tf(l[0]), *l[1:]) for l in lines], seam=seam, cast=cast))
    if pose.get('cloak') is not None:
        c = pose['cloak']; parts.append(Part(cloak(R, t, c['time'], c.get('lift', 0.), c.get('stream', 1.)), CLOTH, 1, cast=False))
    C = cuirass(); rigid(C['m'], R, t, ARMOR, 10, C['lines']); rigid(C['trim'], R, t, BRONZE, 11, seam=.7); rigid(C['collar'], R, t, PLATE, 12); rigid(C['spear'], R, t, BRONZE, 13, [C['spear_line']], seam=1.); rigid(C['crossbar'], R, t, BRONZE, 14)
    m, ln = neck_flesh(pose['head'], h=flesh_h); rigid(m, R, t, SKIN, 9, ln)
    for sd in (-1, 1):
        a = pose['arms'][sd]; g = 100 if sd < 0 else 200; F = np.array([sd, 1., 1.]); sj = SH * F + np.asarray(a.get('sh', (0, 0, 0)), float); S = w(sj); E = w(a['E']); E = S + unit(E - S) * LU; Wr = w(a['W']); Wr = E + unit(Wr - E) * LF
        info['joints'][sd] = (S, E, Wr)
        m, ln = arm_flesh(S, E, Wr, flesh_h); parts.append(Part(m, SKIN, g, lines=ln))
        # pauldron: follows the body, and rides up with the upper arm
        ub = (E - S) @ R * F; el = math.atan2(ub[1], max(.2, ub[0])); fr = math.atan2(ub[2], max(.6, abs(ub[0]))); k = a.get('ride', .45)
        Rp = rot('z', (el + .75) * k) @ rot('y', -fr * .35); P = pauldron(); Rw = R @ np.diag(F) @ Rp @ np.diag(np.ones(3))
        # mirrored side: body x flips, so build with the reflection in front
        for j in (2, 1, 0): rigid(P['plates'][j], Rw, S, PLATE if j != 1 else ARMOR, g + 10 + j, P['lines'][2 * j:2 * j + 2]); rigid(P['trims'][j], Rw, S, BRONZE, g + 20 + j, seam=.7)
        for j, hq in enumerate(P['horns']): rigid(hq, Rw, S, HORN, g + 30 + j, P['lines'][6 + 4 * j:10 + 4 * j])
        for j, rq in enumerate(P['rings']): rigid(rq, Rw, S, BRONZE, g + 40 + j, seam=.6)
        # bracer
        y = unit(Wr - E); u = unit(E - S); back = -(y - u * (y @ u)); back = back if np.linalg.norm(back) > .05 else np.array([0, 0, 1.]); zc = unit(back - y * (back @ y)); zc = rot(y, a.get('roll', 0.)) @ zc; Rb = axes(y, zc); B = bracer()
        rigid(B['shell'], Rb, E, ARMOR, g + 62, B['lines']); rigid(B['bands'], Rb, E, BRONZE, g + 63, seam=.8); rigid(B['studs'], Rb, E, BRONZE, g + 64, seam=0.); rigid(B['cop'], Rb, E, PLATE, g + 65)
        hp, _ = gauntlet(sd, a['hR'], Wr, a['hp'], g + 66); parts += hp
    info['wound'] = w((0, 0, 1.06)); info['w'] = w
    return parts, info


# ==================================================================================================== palette
from motor.paint import rgb


def palette(cool=0.):
    """tones per material: shadow, base, lit plane, hot (mirror plane), edge (from his own fire).  Hot and edge are light"""
    P = {SKIN: ('#3c1a1a', '#8a4a30', '#d07a42', '#f0a05a', '#ffb45e'), ARMOR: ('#0f0c12', '#1f1b24', '#4d4552', '#a8664a', '#e07a34'), PLATE: ('#120e15', '#28222d', '#574c59', '#c07a50', '#f08a3c'),
         BRONZE: ('#4a2a1c', '#b5813a', '#ffd590', '#fff0c4', '#ffdc96'), CLOTH: ('#3a0a12', '#8e1420', '#d02a26', '#e8502e', '#f0602e'), HORN: ('#1a1212', '#4a3426', '#a87446', '#f0b878', '#ffb45a'), DARK: ('#0b090d', '#17131a', '#322b36', '#5a3a30', '#b0582a')}
    pal = np.array([[rgb(c) for c in P[i]] for i in range(7)], float)
    #         t0    t1   hot   edge two  cast
    par = np.array([(.20, .62, .945, .9, 0, 1), (.14, .56, .84, 1., 0, 1), (.04, .50, .86, 1., 0, 1), (-.02, .52, .93, .5, 1, 1), (.06, .52, .88, 1., 0, 1), (.10, .60, .90, .8, 0, 1), (.14, .56, .84, 1., 0, 1)], float)
    return pal, par
