"""KRATOS: the one place he is drawn (head3 front coordinates, hard cel planes from the key light, tapered ink with tremor,
pen hatching on the shadow edges, coloured rim from the key).  Everything a shot needs to know is documented here.

    from kr import kratos as KR
    d = KR.draw(cx, cy, s, yaw=0., pitch=0., roll=0., f=0, era='greek', skin=1., tat=1., beard='goatee', grey=0., expr='glare',
                look=(0., 0.), blink=0., light='temple', body='bust', scar=True, seed=0)
    img = KR.put(img, d)                       # composite every layer (back to front) over an RGB float frame

RETURNS dict(layers=[premultiplied float32 RGBA (1080,1920,4), back to front], mask=(1080,1920) alpha of the whole figure,
             names=[layer names], head=screen polygon of the head silhouette, pts=dict of useful screen points
             (eyeL, eyeR = the character's left/right eye centres, mouth, chin, crown, neck, chest), fx=the projector).
             Layer order: 'back' (fur collar behind the neck, Norse), 'body', 'head', 'beard'.  Layers already carry their rim light
             and the head's cast shadow on the neck; tint them with motor.kit.para / comp.over as you like before put().

COORDINATES  (cx, cy) = screen px of the point BETWEEN THE EYES (on the skin), s = px per unit, 1 unit = eye line to chin (head3).
             Skull top is ~1 unit above the eye line, shoulders ~2.3 units to each side, frame-bottom torso is drawn down to y = -8.
             yaw > 0 turns the face to screen RIGHT? no: head3 rule: yaw > 0 shows more of his RIGHT cheek (screen left side of the picture),
             i.e. yaw < 0 shows his LEFT side = the tattoo side.  pitch > 0 looks up, roll > 0 tilts clockwise on screen.
             Tested: yaw -0.9..0.9, pitch -0.3..0.3, roll -0.2..0.2, s 120 (medium shot) .. 750 (extreme close-up).

PARAMETERS
  f        frame number: only drives the slow beard/fur sway and the wet tattoo shimmer (deterministic per f).
  era      'greek' (young/adult: goatee, black brows) | 'norse' (older: weathered lines, fur mantle + leather strap on the bust).
  skin     0 = living tan #c48658 .. 1 = ash white #dcd6cc (any value in between blends).
  tat      tattoo draw-on 0..1 along its length (back of the skull -> crown -> forehead -> ringing his left eye -> cheek -> jaw -> neck
           -> left shoulder -> chest).  A tuple (a, b) draws only that stretch.  Landmarks (fractions along the band): KR.TAT
           = dict(nape, crown, brow, eye, cheek, jaw, neck, shoulder, chest, end).  While 0 < tat < 1 the leading edge is wet:
           brighter pigment, specular glints, a bead.  `wet` (float, default .055) = length of the wet zone (0 = dry).
           With body=None the band stops at the jaw (fractions above TAT['neck'] draw nothing more).
  beard    'none' | 'goatee' (black moustache joined to a pointed chin beard) | 'full' (grey-brown, long, Norse).  Any era.
  grey     0..1 beard/brow grey (full beard: 0 brown .. .55 grey-brown #8a8178 .. 1 grey).  Also fades the tattoo a little (Norse look).
  expr     'glare' | 'rage' (open roar, teeth) | 'grief' | 'pain' (eyes squeezed, teeth clenched) | 'calm', or a dict of weights
           {'pain': .3, 'glare': .7}, or a dict of raw parameters (keys in KR.KEY, missing = glare), or KR.ex(...) result.
           KR.ex(a, b, t) = smooth blend helper.  Blend freely frame to frame; nothing pops (eye shut is continuous).
  look     gaze offset (x, y) in face units, about +-.06 (x>0 = toward screen right at yaw 0).  blink 0..1 closes the lids.
  light    'temple' (warm brazier key from screen right + moon-blue fill), 'tent' (ember key from low right, nearly side-on,
           deep red-brown), 'fire' (burning village orange), 'storm' (violet-grey, white key from upper left), 'snow' (cold blue base,
           warm low sun from screen left lighting only the near cheek plane + warm rim), or a dict overriding any palette key: key=(x,y,z) camera-space direction TO the light (x right, y up,
           z toward the viewer), base/shade/deep (multipliers), gain (rgb gain of the lit plane), rim/rim2 (hot edge, soft falloff),
           cool (opposite rim), line (ink), t0/t1 (shadow / lit plane thresholds of N.L).  The key drives the shadow planes, the lit
           plane, the hatch direction, the head's cast shadow on the neck and the rim side.
  body     'bust' (neck, traps, shoulders, chest, arms; draws down to the frame bottom) or None (head only).
  scar     True: the scar through his RIGHT eyebrow down to the cheek.
  seed     ink tremor seed (keep fixed while a pose holds; change it for "boil").
  extra    lw=1. (ink weight), persp=.10, rim_amt=1., body_pose=(yaw, pitch, roll) of the torso (default .45/.25/.5 of the head's),
           mantle=None (True/False to force the Norse fur), fade=None (tattoo fade 0..1, default .22 Norse / 0 Greek),
           age=None (weathered-line amount 0..1, default 1 Norse / .25 Greek), breath=0. (0..1 opens the lips a little),
           tears=0. (0..1 wet lower lids, grief), sweat=0. (0..1 beads on brow/temple/lip), grit=.5 (0..1 dry-brush dirt in the skin),
           tat_sh=1. (brightness of the tattoo inside shadow planes; the pigment keeps its red there), snowy=0. (0..1 snow settled on
           the Norse pelts), wet=.055 (see tat).  pts also carries 'tat_front' (screen point of the wet leading edge) while drawing on.
Budget: ~1-2.5 s for a bust at s = 400 on one core (measured 1.2-2.3 s).
"""
import numpy as np, math, cv2, cairo
from motor import W, H as HH, hizli
from motor.ink import Cel, spl, resample, noise1
from motor.kit import outline, spike
from numba import njit, prange
from motor.paint import rgb, smooth, f32
from motor.karakter import rim as _rim, mir, A
from . import kratos_geo as G

# ------------------------------------------------------------------ materials (flat colours under white light)
MAT = dict(ash='#dcd6cc', tan='#c48658', tat='#b3161c', tat_edge='#6e0b10', tat_wet='#ee2a30', scar_ash='#f2dcd6', scar_tan='#e8ad92',
           lip_ash='#c9b2ae', lip_tan='#a8644c', white='#e9dfcf', iris='#f0a628', iris_dk='#7c3c08', pupil='#120b0a', teeth='#f2e8d2',
           mouth='#2c0c10', tongue='#a8454a', gum='#a43a42', goatee='#1b181c', goatee_hl='#56505e', brow_g='#1c181c', brow_n='#4e4741',
           beard_brown='#5e4636', beard_grey='#b6afa6', beard_dk='#2f2620', beard_lt='#d8d0c4', fur='#56493f', fur_lt='#94836f', fur_dk='#261f1a',
           leather='#5f3d27', leather_dk='#2d1b11', leather_lt='#94603a', metal='#c4ad7e', metal_dk='#5a4a30')

LIGHTS = dict(
    temple=dict(key=(.82, .30, .48), t0=.10, t1=.66, base='#e2c6b2', shade='#7a72a4', deep='#3a3052', gain=(1.32, 1.24, 1.12), rim='#ffe7ae', rim2='#ff9d3a',
                cool='#4a5f96', cool_amt=.55, rim_amt=1., line='#17131a', spec='#fff3d8'),
    tent=dict(key=(.86, -.30, .32), t0=.10, t1=.56, base='#c4a2a0', shade='#a4848e', deep='#3a1210', gain=(1.30, 1.42, 1.34), rim='#ffd08a', rim2='#ff6a1e',
              cool='#6a2a3a', cool_amt=.35, rim_amt=1.1, line='#1b0d10', spec='#fff0d0'),
    fire=dict(key=(.62, .08, .58), t0=.10, t1=.64, base='#ffd9b6', shade='#713b4a', deep='#2e1420', gain=(1.22, 1.10, 1.0), rim='#ffe2a2', rim2='#ff6a1e',
              cool='#3b2a5e', cool_amt=.45, rim_amt=1.1, line='#1b0d10', spec='#fff2d6'),
    storm=dict(key=(-.55, .62, .55), t0=.10, t1=.66, base='#e8e6f4', shade='#5e5e88', deep='#2a2a46', gain=(1.12, 1.16, 1.26), rim='#f2f8ff', rim2='#9fc3ff',
               cool='#6a5a96', cool_amt=.5, rim_amt=1., line='#0f1020', spec='#f4f8ff'),
    snow=dict(key=(-.90, .16, .12), t0=-.06, t1=.40, base='#ccd5e8', shade='#8a97bf', deep='#3e4a6c', gain=(1.34, 1.14, .96), rim='#fff1d2', rim2='#ffd6a0',
              cool='#9fb4dc', cool_amt=.40, rim_amt=1.15, line='#0f1020', spec='#ffffff'))

KEY = ('bin', 'bout', 'knit', 'lid', 'sq', 'shut', 'mo', 'mw', 'teeth', 'snarl', 'frown', 'nosew', 'fore', 'glab', 'flare', 'gy', 'chin', 'grief')
EXPR = dict(
    glare=dict(bin=-.070, bout=.005, knit=.030, lid=.50, sq=.34, shut=0., mo=0., mw=.215, teeth=0., snarl=0., frown=.55, nosew=.15, fore=.15, glab=.85, flare=.2, gy=.0, chin=.2, grief=0.),
    rage=dict(bin=-.095, bout=.025, knit=.050, lid=.86, sq=.18, shut=0., mo=1., mw=.29, teeth=1., snarl=1., frown=.80, nosew=1., fore=.45, glab=1., flare=1., gy=.0, chin=.0, grief=0.),
    grief=dict(bin=.075, bout=-.045, knit=.040, lid=.44, sq=.30, shut=0., mo=.0, mw=.21, teeth=0., snarl=0., frown=1., nosew=.10, fore=.85, glab=.7, flare=.3, gy=-.01, chin=1., grief=1.),
    pain=dict(bin=-.085, bout=-.020, knit=.050, lid=.0, sq=1., shut=1., mo=.06, mw=.29, teeth=1., snarl=.55, frown=.6, nosew=.85, fore=.35, glab=1., flare=.6, gy=.0, chin=.6, grief=0.),
    calm=dict(bin=-.030, bout=.0, knit=.010, lid=.60, sq=.22, shut=0., mo=0., mw=.205, teeth=0., snarl=0., frown=.30, nosew=.0, fore=.10, glab=.45, flare=.0, gy=.0, chin=.1, grief=0.))


def ex(a, b=None, t=0.):
    """expression params as a dict: ex('glare'), ex('pain', 'glare', .4) (smooth blend), ex({'pain': .3, 'glare': .7})"""
    def one(e):
        if isinstance(e, str): return dict(EXPR[e])
        if isinstance(e, dict) and e and all(k in EXPR for k in e):
            w = sum(e.values()) or 1.; return {q: sum(EXPR[k][q] * v for k, v in e.items()) / w for q in KEY}
        if isinstance(e, dict): d = dict(EXPR['glare']); d.update(e); return d
        return dict(zip(KEY, np.asarray(e, float)))
    pa = one(a)
    if b is None: return pa
    pb = one(b); t = float(np.clip(t, 0, 1)); t = t * t * (3 - 2 * t); return {q: pa[q] * (1 - t) + pb[q] * t for q in KEY}


def light_of(light):
    if isinstance(light, dict):
        L = dict(LIGHTS[light.get('base_palette', 'temple')]); L.update(light)
    else: L = dict(LIGHTS[light])
    k = np.array(L['key'], float); L['kv'] = k / np.linalg.norm(k); return L


def C3(c): return rgb(c) if isinstance(c, str) else np.asarray(c, f32)


def mixc(a, b, t): return C3(a) * (1 - t) + C3(b) * t


def lit(L, c, amt=1.):
    """material colour under the light's base multiplier"""
    m = C3(L['base']); return np.clip(C3(c) * (1 + (m - 1) * amt), 0, 1)


def with_op(cel, op, fn):
    cel.ctx.save(); cel.ctx.set_operator(op); fn(); cel.ctx.restore()


# ------------------------------------------------------------------ projector: head3 + jaw drop + anchor between the eyes
class KFX:
    def __init__(self, cx, cy, s, yaw=0., pitch=0., roll=0., drop=0., persp=.10):
        self.H = h = G.head(); self.s = s; self.k = .62 * (s / 400.) ** .75; self.drop = drop; self.yaw, self.pitch, self.roll, self.persp = yaw, pitch, roll, persp
        h.pose(0, 0, s, yaw, pitch, roll, persp); q = h.P(np.array([[0., 0.]]))[0]
        h.pose(cx - q[0], cy - q[1], s, yaw, pitch, roll, persp); self.ox, self.oy = cx - q[0], cy - q[1]
        o = h.P(A((0, -.50)))[0]; c = h.P(A((0, -.95)))[0]; self.o = o; self.d = (c - o) / (np.hypot(*(c - o)) + 1e-9); self.r = A(self.d[1], -self.d[0])

    def J(self, p):
        p = np.asarray(p, float)
        if not self.drop: return p
        sh = p.shape; p = p.reshape(-1, 2); v = (p - self.o) @ self.d / self.s
        return (p + np.outer(self.drop * smooth(.02, .40, v) * self.s, self.d)).reshape(sh)

    def P3(self, Q): return self.H.P3(Q)

    def P(self, xy, dz=0., xc=.64, jaw=False):
        xy = np.atleast_2d(np.asarray(xy, float)); x = np.clip(xy[:, 0], -xc, xc)
        q = self.H.P3(np.c_[xy, self.H.z(x, xy[:, 1]) + dz]); return self.J(q) if jaw else q

    def N(self, xyd):
        q = np.asarray(xyd, float); return self.H.P3(np.c_[q[:, 0], q[:, 1], self.H.z(0 * q[:, 0], q[:, 1]) + q[:, 2]])

    def S(self, xy, dz=0., closed=False, corners=(), n=10, jaw=False): return spl(self.P(xy, dz, jaw=jaw), closed, corners, n)


# ------------------------------------------------------------------ tattoo bands (static geometry, cached)
HEAD_BAND = [(.10, -.44, -.62), (.15, -.10, -.88), (.18, .32, -.93), (.19, .68, -.72), (.19, .91, -.33), (.19, .995, .03), (.20, .90, .40),
             (.21, .66, .70), (.225, .43, .80), (.255, .22, .82), (.31, .02, .74), (.345, -.20, .70), (.385, -.42, .62), (.44, -.62, .50),
             (.51, -.79, .34), (.53, -.93, .16)]
HEAD_HW = [.05, .085, .095, .100, .100, .100, .095, .090, .088, .125, .200, .150, .100, .095, .095, .088]
HEAD_LM = dict(nape=0, crown=5, brow=9, eye=10, cheek=12, jaw=14)
BODY_BAND = [(.34, -.78, .06), (.38, -1.02, .06), (.48, -1.24, .05), (.78, -1.46, .0), (1.15, -1.68, .0), (1.45, -1.98, .05), (1.56, -2.36, .2),
             (1.38, -2.76, .35), (1.08, -3.12, .35), (.92, -3.58, .3)]
BODY_HW = [.09, .10, .11, .12, .13, .14, .14, .13, .12, .10]
BODY_LM = dict(neck=0, shoulder=5, chest=7)


def bands():
    if 'bands' not in G._G:
        hb = G.Band(HEAD_BAND, HEAD_HW, G.head_snap, G.head_g, seed=11, step=.010, rag=.010)
        bb = G.Band(BODY_BAND, BODY_HW, G.torso_snap, G.torso_g, seed=12, step=.014, rag=.012, notch=5)
        tot = hb.L + bb.L; bh = hb.L / tot
        def lm(B, ctrl, i): q = G.head_snap(np.array([ctrl[i]])) if B is hb else G.torso_snap(np.array([ctrl[i]])); return float(B.u[np.argmin(np.linalg.norm(B.c - q, axis=1))])
        T = {k: float(lm(hb, HEAD_BAND, i) * bh) for k, i in HEAD_LM.items()}; T.update({k: float(bh + lm(bb, BODY_BAND, i) * (1 - bh)) for k, i in BODY_LM.items()}); T['end'] = 1.
        G._G['bands'] = (hb, bb, bh, T)
    return G._G['bands']


TAT = bands()[3]


def _runs(idx, ok):
    out = []; cur = []
    for i in idx:
        if ok[i]: cur.append(i)
        elif cur: out.append(cur); cur = []
    if cur: out.append(cur)
    return [np.array(r) for r in out if len(r) > 1]


def band_draw(C, B, proj, Rm, u0, u1, col, edge, k, L, seed=0, wet=.055, wetcol=None, spec=None, f=0, lsgn=1., ink=True, cap0=True, fill=True):
    """draw band B between fractions u0..u1 (its own 0..1).  proj: 3-D (band coordinates) -> screen.  Leading edge at u1 is wet:
    a ragged brush front with a finger or two, brighter pigment behind it, specular sheen and glints."""
    if u1 - u0 < .002: return None
    i0, i1 = B.at(u0), B.at(u1)
    if i1 - i0 < 2: return None
    nz = (B.n @ Rm.T)[:, 2]; ok = nz > -.10; idx = np.arange(i0, i1 + 1); open_end = u1 < .999
    def cap(i, sgn):
        w = B.w[i]; c = B.c[i]; T = B.T[i] * sgn; S = B.side[i]; rr = np.random.default_rng(seed * 7 + i // 3)
        sv = np.linspace(.92, -.92, 7); fw = .10 + .16 * np.abs(rr.standard_normal(7)); fw[rr.integers(1, 6)] += rr.uniform(.25, .55)
        q = c + S * (w * sv)[:, None] + T * (w * fw)[:, None]
        return proj(B.snap(q))
    polys = []
    for run in _runs(idx, ok):
        Lp, Rp = proj(B.left[run]), proj(B.right[run]); parts = [Lp]
        if open_end and run[-1] == i1: parts.append(cap(i1, 1))
        parts.append(Rp[::-1])
        if u0 > .001 and run[0] == i0 and cap0: parts.append(cap(i0, -1)[::-1])
        P = np.vstack(parts); polys.append(P)
        if fill: C.fill(P, col)
    if not polys: return None
    if fill and open_end and wet > 0 and ok[i1]:                                      # wet leading edge
        j0 = B.at(max(u0, u1 - wet)); run = np.arange(j0, i1 + 1); run = run[ok[run]]
        if len(run) > 2:
            Lp, Rp = proj(B.left[run]), proj(B.right[run]); cp = cap(i1, 1); P = np.vstack([Lp, cp, Rp[::-1]])
            C.ctx.save(); C._path(P); C.ctx.clip(); m = len(run); ww = (wetcol if wetcol is not None else C3(MAT['tat_wet']))
            for a in (.45, 1.):                                                    # pigment brighter toward the front
                s0 = int(m * (1 - a)); C.fill(np.vstack([Lp[s0:], cp, Rp[s0:][::-1]]), ww, .30)
            sp = spec if spec is not None else C3(L['spec'])
            for j, (off, a0, a1, wd) in enumerate(((.55, .10, .96, 2.6), (-.45, .40, .98, 1.6))):
                ii = run[int(m * a0):max(int(m * a0) + 2, int(m * a1))]
                if len(ii) < 2: continue
                q = proj(B.snap(B.c[ii] + B.side[ii] * (B.w[ii] * off * lsgn)[:, None]))
                C.line(q, wd * k * 1.6, sp, taper=(.6, .25), press=.4, seed=seed + 40 + j, alpha=.80 if j == 0 else .5)
            ph = f * .9
            for j in range(3):                                                     # glints shimmer frame to frame
                ii = run[int((m - 1) * (.60 + .38 * ((j * .37 + .13) % 1)))]; q = proj(np.array([B.c[ii] + B.side[ii] * B.w[ii] * (.55 * math.sin(j * 2.3 + ph)) * lsgn]))[0]
                a = np.linspace(0, 2 * math.pi, 12)[:-1]; rr = (2.0 + 1.4 * (j == 0)) * k * 1.6 * (.6 + .4 * abs(math.sin(ph + j)))
                C.fill(np.c_[q[0] + rr * np.cos(a), q[1] + rr * np.sin(a) * .8], sp, .9)
            C.ctx.restore()
    if ink:
        for P in (B.left, B.right):                                                # thin darker edge, lifted pen in places
            for run in _runs(idx, ok):
                q = proj(P[run]); n = len(q)
                for a, b in ((0, .38), (.42, .77), (.80, 1.)):
                    s0, s1 = int(n * a), int(n * b)
                    if s1 - s0 > 3: C.line(q[s0:s1], 1.5 * k * 1.4, edge, taper=(.3, .3), press=.4, seed=seed + s0, alpha=.85)
    return polys


# ------------------------------------------------------------------ body projector
class BodyProj:
    """torso coordinates (same units/origin as the head's rest pose) -> screen, rotating about the neck pivot; neck blends to the head"""
    PV = np.array([0., -.80, -.28])

    def __init__(self, fx, yaw, pitch, roll):
        self.fx = fx; self.Rh = fx.H.R; self.Rb = G.rotm(yaw, pitch, roll); self.qpv = self.Rh @ self.PV

    def cam(self, Q):
        Q = np.asarray(Q, float); qb = self.qpv + (Q - self.PV) @ self.Rb.T; qh = Q @ self.Rh.T
        w = smooth(-1.45, -.70, Q[..., 1])[..., None]; return qh * w + qb * (1 - w)

    def P3(self, Q):
        q = self.cam(Q); H = self.fx.H; f_ = 1 / (1 - np.clip(q[..., 2] * H.persp, -.5, .5))
        return np.stack([H.cx + q[..., 0] * f_ * H.s, H.cy - q[..., 1] * f_ * H.s], -1)

    def P(self, xy, dz=0.):
        xy = np.atleast_2d(np.asarray(xy, float)); return self.P3(np.c_[xy, G.torso_z(xy[:, 0], xy[:, 1]) + dz])

    def S(self, xy, dz=0., closed=False, corners=(), n=10): return spl(self.P(xy, dz), closed, corners, n)

    def Rn(self, N, Q):
        """rotate normals (blend head/body by height like the points)"""
        w = smooth(-1.45, -.70, np.asarray(Q)[..., 1])[..., None]; return (N @ self.Rh.T) * w + (N @ self.Rb.T) * (1 - w)


# ------------------------------------------------------------------ face parts
def _eye(C, fx, sg, p, pal, k, seed, look, blink, tat_side, Ldim):
    """one eye. sg=+1 his left (x>0), -1 his right.  returns (eye polygon, iris centre, open amount)"""
    shut = float(np.clip(p['shut'], 0, 1)); lid = max(0., p['lid'] * (1 - blink) * (1 - shut)); sq = p['sq']; ang = float(np.clip(-p['bin'] * 9, 0, 1))
    x0, y0, w, h = .300, -.008, .150, .082
    q = lambda L: mir([(x0 + u * w, y0 + v * h) for u, v in L], sg)
    up = q([(-1.06, -.22), (-.55, -.16 + .72 * lid - .40 * ang * lid), (.04, -.05 + .98 * lid - .22 * ang * lid), (.60, -.08 + .80 * lid), (1.06, -.14 + .06 * lid)])
    lo = q([(-1.06, -.22), (-.45, -.60 + .40 * sq), (.08, -.76 + .50 * sq), (.62, -.58 + .40 * sq), (1.06, -.14 + .06 * lid)])
    U, Lw = fx.S(up, .004, n=8), fx.S(lo, .004, n=8); E = np.vstack([U, Lw[::-1]]); ic = None
    if lid > .05:
        C.fill(E, pal['white']); C.clip(E)
        C.fill(np.vstack([U - A(0, 30 * k), (U + A(0, .40 * h * fx.s))[::-1]]), pal['white_sh'])
        ic = fx.P([(sg * x0 + look[0] - .012 * sg, y0 + look[1] + p['gy'] - .004)], .006)[0]; a = np.linspace(0, 2 * math.pi, 30)[:-1]; R = .046 * fx.s
        C.fill(np.c_[ic[0] + R * np.cos(a) * .92, ic[1] + R * np.sin(a)], pal['iris_dk'])
        C.fill(np.c_[ic[0] + R * .78 * np.cos(a) * .92, ic[1] + R * .78 * np.sin(a)], pal['iris'])
        C.fill(np.c_[ic[0] + R * .70 * np.cos(a) * .92, ic[1] - R * .10 + R * .56 * np.sin(a)], pal['iris_dk'], .55)
        C.fill(np.c_[ic[0] + R * .30 * np.cos(a), ic[1] + R * .32 * np.sin(a)], pal['pupil'])
        C.fill(np.vstack([U - A(0, 30 * k), (U + A(0, .22 * h * fx.s))[::-1]]), pal['lidsh'], .8)
        C.unclip()
    return E, U, Lw, ic, lid, shut, up, lo


def _eye_ink(C, fx, sg, p, pal, k, seed, E, U, Lw, lid, shut, up, lo, ink):
    x0, y0, w, h = .300, -.008, .150, .082; q = lambda L: mir([(x0 + u * w, y0 + v * h) for u, v in L], sg)
    if shut > .02:                                                                 # squeezed shut: heavy crease + fan
        cl = fx.S(q([(-1.1, -.30), (-.5, -.30 + .05 * shut), (.1, -.26 + .02 * shut), (.65, -.30), (1.12, -.46)]), .004)
        C.line(cl, (6.0 + 3.5 * shut) * k, ink, taper=(.25, .2), press=.3, seed=seed + 1 + sg, alpha=min(1, shut * 1.6) if lid < .05 else shut)
        for i, (a, b) in enumerate((((.95, .25), (1.35, .55)), ((1.05, -.05), (1.5, .02)), ((1.0, -.55), (1.42, -.85)), ((-.95, .25), (-1.2, .5)), ((.0, -.55), (.25, -.95)), ((-.5, -.55), (-.35, -.95)))):
            C.line(fx.S(q([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + .06), b]), .004), 3.4 * k, ink, taper=(.2, .6), seed=seed + 20 + i + sg * 7, alpha=min(1, shut * 1.3))
    if lid > .02:
        C.line(U, 8.4 * k, ink, taper=(.16, .10), press=.2, seed=seed + sg, wfun=lambda t: .55 + .6 * np.sin(np.pi * np.clip(t * .85 + .12, 0, 1)), tmin=.3)
        C.line(Lw, 2.6 * k, ink, taper=(.4, .25), seed=seed + 4 + sg)
        oc = fx.S(q([(.98, -.10), (1.16, -.04), (1.30, -.08)]), .004); C.line(oc, 4.2 * k, ink, taper=(.1, .8), seed=seed + 6 + sg)      # outer wing
    C.line(fx.S(q([(-.70, .62 + .45 * lid), (.02, .80 + .55 * lid), (.80, .58 + .40 * lid)]), .01), 2.4 * k, ink, taper=(.45, .45), seed=seed + 8 + sg, alpha=.9)
    C.line(fx.S(q([(-.55, -1.15 + .25 * p['sq']), (.15, -1.42 + .30 * p['sq']), (.95, -.98 + .25 * p['sq'])]), .0), 2.4 * k, ink, taper=(.5, .5), seed=seed + 12 + sg, alpha=.75)


def _brow(C, fx, sg, p, col, hl, ink, k, seed, bushy=0.):
    """heavy brow on the ridge: a wedge mass + hair clumps along it (bushy 0 trim .. 1 wild)"""
    b0, b1, kn = p['bin'], p['bout'], p['knit']
    pts = [(.085 - kn, .100 + b0), (.080 - kn, .190 + b0), (.21 - kn * .5, .232 + b0 * .7), (.39, .238 + (b0 + b1) * .4), (.545, .196 + b1), (.575, .166 + b1), (.40, .176 + (b0 + b1) * .45), (.22, .142 + b0 * .8)]
    Q = fx.S(mir(pts, sg), .035, True, (0, 1, 5)); C.fill(Q, col)
    r = np.random.default_rng(seed + 9); n = 6 + int(4 * bushy)
    for i in range(n):                                                            # ragged top edge: short clumps leaning out and up
        u = (i + .5) / n; xa = .10 - kn + (.44 + kn) * u
        yt = np.interp(xa, [.08, .21, .39, .55], [.185 + b0, .228 + b0 * .7, .236 + (b0 + b1) * .4, .196 + b1]); wd = .075
        tip = (xa + .035 + .025 * bushy + r.normal(0, .008), yt + .016 + .028 * bushy * r.random() - .01 * u)
        q = fx.P(mir([(xa - wd * .55, yt - .03), tip, (xa + wd * .45, yt - .035)], sg), .04)
        C.fill(spike(q[0], q[1], q[2], .18, r.uniform(-.06, .06)), col)
    P = fx.P(mir(pts, sg), .035)
    for i in range(5):
        u = .10 + .17 * i; a = P[1] * (1 - u) + P[4] * u; b = P[0] * (1 - u) + P[5] * u; m = (a + b) / 2
        C.line(spl([b * .7 + a * .3, m + (P[4] - P[1]) * .06, a + (P[4] - P[1]) * .09], n=6), 1.9 * k, hl, taper=(.3, .6), seed=seed + 5 + i, alpha=.8)
    C.line(spl([P[0], P[7], P[6], P[5]], n=8), 2.8 * k, ink, taper=(.2, .5), seed=seed + sg)
    C.line(spl([P[1], P[2], P[3], P[4]], n=8), 2.0 * k, ink, taper=(.3, .6), seed=seed + 2 + sg, alpha=.8)
    return Q


def _nose(C, fx, pal, k, ns, seed, ink, p):
    """broad boxer's nose.  ns = shadow side sign.  Side plane + underside in shadow, cast shadow on the cheek and lip,
    bridge and tip highlight on the key side, nostrils, wings"""
    N0 = fx.N; fl = p['flare']; w = p['nosew']; bx = 1.16
    N = lambda q: N0(np.asarray(q, float) * [bx, 1, 1])
    def mul(P, a=1.): with_op(C, cairo.OPERATOR_MULTIPLY, lambda: C.fill(P, pal['shade_m'], a))
    mul(spl(N(mir([(.05, .07, .05), (.058, -.12, .11), (.062, -.28, .16), (.035, -.38, .19), (.09, -.405, .12), (.16, -.40, .05), (.14, -.31, .06), (.11, -.18, .05), (.085, .0, .03)], ns)), True))
    mul(spl(N([(-.10, -.405, .12), (0, -.425, .17), (.10, -.405, .12), (.15, -.44, .05), (.06, -.465, .07), (0, -.47, .08), (-.06, -.465, .07), (-.14, -.44, .05)]), True))
    mul(fx.S(mir([(.13, -.30), (.20, -.36), (.27, -.45), (.22, -.51), (.12, -.51), (.07, -.48), (.12, -.43)], ns), 0, True, (0,)), .85)   # cast on cheek + lip
    ks = -ns
    C.fill(spl(N(mir([(.022, -.06, .10), (.036, -.12, .125), (.040, -.19, .145), (.022, -.20, .15), (.014, -.13, .13)], ks)), True, (0, 3)), pal['nose_hi'], .9)
    tc = N(np.array([(ks * .035, -.365, .19)]))[0]; a_ = np.linspace(0, 2 * math.pi, 14)[:-1]; rr = .026 * fx.s
    C.fill(np.c_[tc[0] + rr * np.cos(a_) * 1.2, tc[1] + rr * .8 * np.sin(a_)], pal['sheen'], .75)
    for sg in (-1, 1):
        C.fill(spl(N(mir([(.035, -.445, .11), (.085 + .01 * fl, -.432, .09), (.105 + .012 * fl, -.452, .07), (.065, -.462, .085)], sg)), True), ink)
        C.line(spl(N(mir([(.095, -.31, .09), (.145 + .015 * fl, -.345, .07), (.165 + .02 * fl, -.40, .055), (.14 + .01 * fl, -.452, .045), (.10, -.458, .06)], sg))), 5.0 * k, ink, taper=(.5, .25), seed=seed + 90 + sg)
    C.line(spl(N(mir([(.072, .07, .04), (.062, -.05, .09), (.066, -.20, .13), (.072, -.30, .16), (.062, -.37, .19)], ns))), 4.6 * k, ink, taper=(.5, .25), seed=seed + 95)
    C.line(spl(N([(-.060, -.375, .17), (-.038, -.418, .19), (0, -.432, .19), (.042, -.418, .19), (.064, -.375, .17)])), 4.8 * k, ink, taper=(.3, .2), seed=seed + 96)
    if w > .05:                                                                   # snarl wrinkles across the bridge
        for i, (y, l) in enumerate(((.02, .06), (-.035, .075), (-.09, .07))):
            for sg in (-1, 1): C.line(spl(N(mir([(.03, y + .01, .06), (.075, y - .012, .07), (.105, y - .035, .05)], sg))), 2.6 * k, ink, taper=(.3, .5), seed=seed + 100 + i + sg, alpha=min(1, w * 1.3))


def _mouth(C, fx, p, pal, k, seed, ink, lsd):
    """Kratos' mouth: a hard line, clenched teeth or a roar.  front coords, lower half follows the jaw (fx.J)"""
    mw, fr, te, sn, mo = p['mw'], p['frown'], p['teeth'], p['snarl'], p['mo']; ym = -.615
    t = np.linspace(-1, 1, 41); at = np.abs(t)
    gap = .012 + te * .060 + mo * .10; box = min(1., te + mo)
    cy = ym - fr * .060 * at ** 1.6 + .006 * (1 - t * t) - .02 * mo * at ** 2       # closed line: corners dig down
    eu, el = 2. + 7. * box, 2. + 5. * box; us = (1 - at ** eu) ** (1 / eu); ls = (1 - at ** el) ** (1 / el)
    yu = cy + (sn * .052 + te * .012) * us - sn * .014 * np.exp(-(t / .20) ** 2) * us                # snarl: square, an M over the canines
    yl = cy - gap * ls
    X = mw * t * (1 + .08 * te)
    PU = fx.P(np.c_[X, yu], .01); PL = fx.J(fx.P(np.c_[X, yl], .01))
    open_ = gap > .03
    if open_:
        M = np.vstack([PU, PL[::-1]]); C.fill(M, pal['mouth']); C.clip(M)
        tu = .050 + .01 * sn; tl = .046
        PT = fx.P(np.c_[X * .96, yu - tu * (1 - at ** 4)], .0)                       # upper teeth band
        C.fill(np.vstack([PU, PT[::-1]]), pal['teeth'])
        bite = ym - .040 - mo * .0; PB = fx.J(fx.P(np.c_[X * .96, np.maximum(yl + tl * (1 - at ** 4), yl)], .0))
        if mo > .25:
            tg = np.linspace(-.7, .7, 21); PT2 = fx.J(fx.P(np.c_[tg * mw, ym - gap * .62 + .03 * np.cos(tg * 2.2)], -.02))
            C.fill(np.vstack([PT2, fx.J(fx.P(np.c_[tg[::-1] * mw, np.full(21, ym - gap - .05)], -.02))]), pal['tongue'])
        C.fill(np.vstack([PL, PB[::-1]]), pal['teeth'])
        if sn > .3: C.fill(np.vstack([PU, fx.P(np.c_[X * .96, yu - .014 * sn], .0)[::-1]]), pal['gum'])
        for P_, sgn in ((PT, -1), (PB, 1)): C.line(P_, 2.0 * k, ink, taper=(.1, .1), seed=seed + 3 + sgn)
        r = np.random.default_rng(seed + 7)
        for j, v in enumerate(np.r_[-.78, -.55, -.34, -.16, 0, .17, .35, .56, .79]):
            v = v + r.normal(0, .015); yy = np.interp(v, t, yu); y2 = np.interp(v, t, yu) - tu * (1 - abs(v) ** 4)
            C.line(fx.P([(mw * v, yy - .005), (mw * v * .99, y2 + .004)], .0), (1.6 + 1.2 * (abs(v) < .1)) * k * 1.2, ink, taper=(.2, .4), seed=seed + 20 + j, alpha=.9)
            yb = np.interp(v, t, yl); C.line(fx.J(fx.P([(mw * v, yb + .004), (mw * v * .99, yb + tl * (1 - abs(v) ** 4) - .004)], .0)), 1.6 * k * 1.2, ink, taper=(.4, .2), seed=seed + 40 + j, alpha=.85)
        for sg in (-1, 1):                                                         # dark molars at the corners
            v = np.linspace(.72, 1, 8) * sg; C.fill(np.vstack([fx.P(np.c_[mw * v, np.interp(v, t, yu) + .01], 0), fx.J(fx.P(np.c_[mw * v[::-1], np.interp(v[::-1], t, yl) - .01], 0))]), pal['mouth'], .75)
        C.unclip()
        C.line(PU, 4.6 * k, ink, taper=(.12, .12), press=.25, seed=seed + 1); C.line(PL, 5.4 * k, ink, taper=(.12, .12), press=.25, seed=seed + 2)
    else:
        C.line(PU, 5.4 * k, ink, taper=(.18, .18), press=.25, seed=seed + 1, wfun=lambda u: .7 + .5 * np.sin(np.pi * u))
    for sg in (-1, 1):                                                             # corners dig in
        c = np.interp(sg * 1., t, cy); x = mw * sg * (1 + .08 * te)
        C.line(fx.J(fx.S([(x - .02 * sg, c + .03), (x + .02 * sg, c - .005), (x + .025 * sg, c - .055)], .0)), 3.6 * k, ink, taper=(.4, .5), seed=seed + 9 + sg)
    ll = ym - gap - .055; C.line(fx.J(fx.S([(-mw * .55, ll + .012), (0, ll), (mw * .55, ll + .012)], .0)), 3.0 * k, ink, taper=(.45, .45), seed=seed + 12)
    with_op(C, cairo.OPERATOR_MULTIPLY, lambda: C.fill(fx.J(fx.S([(-mw * .65, ll + .010), (0, ll - .002), (mw * .65, ll + .010), (mw * .45, ll - .045), (0, ll - .06), (-mw * .45, ll - .045)], 0, True)), pal['shade_m']))


def _lips(C, fx, p, pal):
    """lower lip colour (under the beard's lip opening)"""
    mw = p['mw']; ym = -.615; gap = .012 + p['teeth'] * .060 + p['mo'] * .10; t = np.linspace(-1, 1, 21)
    up = np.c_[mw * .92 * t, ym - gap * (1 - np.abs(t) ** 2) ** .55 - .004]; lo = np.c_[mw * .70 * t[::-1], ym - gap - .062 + .03 * np.abs(t) ** 2]
    Q = fx.J(fx.P(np.vstack([up, lo]), .008)); C.fill(Q, pal['lip'])
    with_op(C, cairo.OPERATOR_MULTIPLY, lambda: C.fill(fx.J(fx.P(np.vstack([up, np.c_[up[::-1, 0] * .9, up[::-1, 1] - .022]]), .008)), pal['shade_m'], .9))


SCAR = ([(-.235, .42), (-.255, .32), (-.275, .21), (-.29, .10)], [(-.305, -.10), (-.322, -.21), (-.345, -.32), (-.372, -.44)])


def _scar_geo(fx, sgm):
    c = np.array(sgm); n = len(c); t = np.linspace(0, 1, n); wd = .019 * np.sin(np.pi * np.clip(t * .9 + .05, 0, 1)) ** .6 + .005
    return c, wd, fx.S(c + np.c_[wd, wd * .15], .016, n=8), fx.S(c - np.c_[wd, wd * .15], .016, n=8)


def _scar(C, fx, pal, k, ink, seed, ink_pass=False):
    """his RIGHT eyebrow (x<0): from the forehead through the brow, then below the eye down the cheek.  The pale tissue is filled
    before the shading (so it takes the tones); ink_pass=True adds the raised ridge, an ink edge and a shadow edge on top"""
    for i, sgm in enumerate(SCAR):
        c, wd, L_, R_ = _scar_geo(fx, sgm)
        if not ink_pass:
            C.fill(np.vstack([L_, R_[::-1]]), pal['scar']); continue
        C.line(fx.S(c + np.c_[wd * .15, 0 * wd], .018, n=8), 2.2 * k, pal['scar_hi'], taper=(.45, .45), seed=seed + 5 + i, alpha=.55)
        C.line(L_, 2.2 * k, ink, taper=(.35, .35), seed=seed + i * 3, alpha=.9); C.line(R_, 2.8 * k, ink, taper=(.35, .35), seed=seed + i * 3 + 1, alpha=.45)


def _lines(C, fx, p, pal, k, seed, ink, age, era):
    """creases: glabella, forehead, nasolabial, chin, crow's feet, weathering"""
    gl, fo, nw, gr = p['glab'], p['fore'], p['nosew'], p['grief']
    for i, sg in enumerate((-1, 1)):
        if gl > .05:
            with_op(C, cairo.OPERATOR_MULTIPLY, lambda: C.fill(fx.S([(sg * .028, .225 + p['bin'] * .5), (sg * .062, .15), (sg * .052, .055), (sg * .030, .10)], .02, True), pal['shade_m'], .75 * min(1, gl)))
            C.line(fx.S([(sg * .045, .23 + p['bin'] * .5), (sg * .060, .14), (sg * .044, .05)], .02), 3.6 * k, ink, taper=(.4, .5), seed=seed + 1 + i, alpha=min(1, gl))
            C.line(fx.S([(sg * .095, .17 + p['bin'] * .5), (sg * .10, .12), (sg * .085, .07)], .02), 2.2 * k, ink, taper=(.4, .5), seed=seed + 3 + i, alpha=min(1, gl) * .7)
        C.line(fx.S(mir([(.135, -.37), (.22, -.44), (.30, -.53), (.355, -.64 - .04 * p['frown'])], sg)), (4.0 + 1.2 * p['snarl']) * k, ink, taper=(.25, .55), seed=seed + 5 + i)
        C.line(fx.S(mir([(.52, -.08), (.56, -.24), (.555, -.40)], sg)), 2.6 * k, ink, taper=(.5, .5), seed=seed + 7 + i, alpha=.6 + .3 * age)          # cheekbone
        C.line(fx.S(mir([(.47, -.52), (.50, -.66), (.47, -.80)], sg), jaw=True), 2.4 * k, ink, taper=(.5, .5), seed=seed + 9 + i, alpha=.5 + .3 * p['teeth'])   # masseter
        for j, (a, b) in enumerate((((.475, .03), (.58, .07)), ((.48, -.02), (.60, -.03)), ((.47, -.07), (.57, -.12)))):
            C.line(fx.S(mir([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + .006), b], sg)), 2.4 * k, ink, taper=(.2, .65), seed=seed + 11 + j + i * 3, alpha=.35 + .55 * max(age, p['shut']))
    fl = max(fo, .15 * age)
    for j, (y, wd) in enumerate(((.40, .30), (.50, .36), (.60, .30))):
        mid = .03 * gr * (1 - j * .3)                                                 # grief lifts the middle
        C.line(fx.S([(-wd, y - .01), (-wd * .45, y + .012 + mid), (0, y + .004 + mid * 1.4), (wd * .45, y + .012 + mid), (wd, y - .01)], .01), 2.4 * k, ink, taper=(.45, .45), seed=seed + 30 + j, alpha=min(1, fl) * (.85 - .15 * j))
    if p['chin'] > .1:                                                              # chin knot
        C.line(fx.J(fx.S([(-.10, -.86), (-.04, -.83), (.03, -.835), (.10, -.86)], .0)), 2.2 * k, ink, taper=(.4, .4), seed=seed + 40, alpha=min(1, p['chin']))
    if age > .3:
        for sg in (-1, 1):
            C.line(fx.S(mir([(.18, -.165), (.30, -.205), (.43, -.175)], sg)), 2.0 * k, ink, taper=(.5, .5), seed=seed + 50 + sg, alpha=age * .7)
            C.line(fx.S(mir([(.62, .25), (.66, .10), (.65, -.05)], sg)), 2.0 * k, ink, taper=(.5, .5), seed=seed + 54 + sg, alpha=age * .5)


# ------------------------------------------------------------------ beard
def _goatee(Bc, fx, p, pal, k, seed, ink, f, lsx, light_sh):
    """black moustache joined to a pointed chin beard (Greek). Bc = beard cel"""
    mw = p['mw']; te = p['teeth']; sn = p['snarl']; mo = p['mo']
    dz = lambda y: .035 + .10 * smooth(-.92, -1.25, y)
    def PP(pts):
        pts = np.asarray(pts, float); y = pts[:, 1]; yc = np.maximum(y, -.985); z = fx.H.z(np.clip(pts[:, 0], -.6, .6), yc) + dz(y) - .25 * np.clip(-.985 - y, 0, 1)
        q = fx.H.P3(np.c_[pts[:, 0], y, z]); low = y < -.66
        return np.where(low[:, None], fx.J(q), q)
    sw = .012 * math.sin(f * .21)
    ox = mw + .085 + .03 * te
    outer = [(0, -.455 + .012 * sn), (.09, -.448 + .01 * sn), (.19, -.475 + .01 * sn), (ox - .02, -.535), (ox + .012, -.62), (ox - .01, -.73), (ox - .06, -.86), (.20, -.98), (.12, -1.10), (.055 + sw * .3, -1.22), (sw, -1.31)]
    inner_up = [(0, -.603 + .045 * sn + .012 * te), (.10, -.605 + .04 * sn + .01 * te), (mw * .86, -.614 + .01 * sn), (mw * 1.0, -.634)]
    inner_lo = [(mw * .92, -.648 - .02 * te), (mw * .60, -.664 - .05 * te - .10 * mo), (.0, -.670 - .05 * te - .11 * mo)]
    R_ = outer; Lh = [(-x, y) for x, y in outer[::-1][1:]]
    O = PP(spl(np.array(Lh + R_), True, (0, len(Lh), 2 * len(Lh)), n=6))
    hole = np.array(inner_up + inner_lo[::-1][:-1][::-1] if False else inner_up + inner_lo)
    Hl = np.vstack([hole, [(-x, y) for x, y in hole[::-1]][1:-1]])
    HP = PP(spl(Hl, True, n=6))
    Bc.fill([O, HP], pal['goatee'], evenodd=True)
    Bc.ctx.save(); Bc._path([O, HP]); Bc.ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); Bc.ctx.clip()
    # sheen on the lit side, dark under-mass on the other
    for i in range(9):
        u = (i - 4) / 4.; x0 = u * .26
        P_ = PP(np.array([(x0 * .9, -.47), (x0 * 1.05 + .01 * lsx, -.62), (x0 * .85, -.86), (x0 * .45 + sw * .3, -1.08), (x0 * .1 + sw, -1.25)]))
        P_ = spl(P_, n=8); a0 = int(len(P_) * (.05 + .1 * (i % 3))); a1 = int(len(P_) * (.75 + .08 * (i % 2)))
        Bc.line(P_[a0:a1], (2.4 + 1.2 * (i % 2)) * k, pal['goatee_hl'], taper=(.3, .5), press=.35, seed=seed + 60 + i, alpha=.55 + .35 * (u * lsx > 0))
    for sg in (-1, 1):
        P_ = PP(np.array([(sg * .05, -.462), (sg * .15, -.47), (sg * .24, -.51), (sg * (mw + .05), -.575)])); Bc.line(spl(P_, n=8), 4.5 * k, pal['goatee_hl'], taper=(.2, .6), seed=seed + 80 + sg, alpha=.7 if sg * lsx > 0 else .35)
    hs = PP(np.array([(-lsx * .02, -.66), (-lsx * .30, -.62), (-lsx * .32, -.9), (-lsx * .12, -1.2), (0, -1.33), (lsx * .04, -1.0)]))
    with_op(Bc, cairo.OPERATOR_MULTIPLY, lambda: Bc.fill(spl(hs, True, n=6), light_sh, .8))
    Bc.ctx.restore()
    outline(Bc, O, 3.2 * k, ink, seed + 3); Bc.hole = HP
    for i in range(7):                                                              # loose points on the edge
        u = (i + .5) / 7.; j = int(u * (len(O) - 1)); e = O[j]; c = PP(np.array([(0, -.85)]))[0]; d = e - c; d = d / (np.hypot(*d) + 1e-6)
        n_ = A(-d[1], d[0]); Bc.fill(np.array([e - n_ * 5 * k, e + d * 14 * k * (1 + .5 * (i % 2)) + n_ * 3 * k, e + n_ * 5 * k]), pal['goatee'])
    return O


def beard_proj(fx):
    """(x, y[, lift]) front coords -> screen for hair on the jaw and hanging under the chin (follows the jaw drop below the mouth)"""
    Hh = fx.H
    def PB(pts, lift=.04):
        pts = np.atleast_2d(np.asarray(pts, float)); x, y = pts[:, 0], pts[:, 1]; lf = pts[:, 2] if pts.shape[1] > 2 else np.full(len(x), lift)
        zf = Hh.z(np.clip(x, -.70, .70), np.maximum(y, -.985)); dy = np.clip(-.97 - y, 0, 2)
        zh = (.64 - .16 * dy) * np.sqrt(np.clip(1 - (x / (.78 - .18 * dy)) ** 2, .05, 1))
        w = smooth(-.90, -1.06, y); z = zf * (1 - w) + zh * w + lf - .30 * smooth(.66, .84, np.abs(x))
        q = Hh.P3(np.c_[x, y, z]); jw = smooth(-.60, -.70, y)[:, None]
        return q * (1 - jw) + fx.J(q) * jw
    return PB


def _bclump(cel, a, tip, b, col, pal, k, seed, bulge=.15, bend=0., nl=8, lit_tip=False):
    """beard clump: soft fill, darker underside lens, fine strands that follow the flow and run past the tip as wisps,
    an optional lighter lit tip; only a faint ink line on the shadow edge"""
    a, tip, b = A(*a), A(*tip), A(*b); S = spike(a, tip, b, bulge, bend); n = len(S) // 2
    L_, Rr = S[:n + 1], S[n:][::-1]; m = min(len(L_), len(Rr)); L_, Rr = L_[:m], Rr[:m]; r = np.random.default_rng(seed)
    cel.fill(S, col)
    t = np.sin(np.linspace(0, np.pi, m))[:, None] ** .6; inner = Rr + (L_ - Rr) * .34 * t
    cel.fill(np.vstack([Rr, inner[::-1]]), np.clip(col * .76, 0, 1), .75)
    if lit_tip and m > 8:
        s0 = int(m * .50); mid = (L_ + Rr) / 2; tt = np.sin(np.linspace(0, np.pi, m - s0))[:, None]
        x0 = L_[s0:] * .7 + mid[s0:] * .3; x1 = mid[s0:] * .85 + Rr[s0:] * .15; c_ = (x0 + x1) / 2
        cel.fill(np.vstack([c_ + (x0 - c_) * tt, (c_ + (x1 - c_) * tt)[::-1]]), pal['beard_lt'], .7)
    for i in range(nl):
        u = r.uniform(.06, .94); s0 = int(m * r.uniform(0, .22)); e = int(m * r.uniform(.72, 1.0)); q = (L_ * (1 - u) + Rr * u)[s0:e]
        if len(q) < 4: continue
        if e >= m - 2 and r.random() < .6: d = q[-1] - q[-4]; q = np.vstack([q, q[-1] + d * r.uniform(.8, 1.8)])
        dark = r.random() < .5 + .25 * u
        cel.line(q, r.uniform(.8, 1.4) * k, pal['beard_dk'] if dark else pal['beard_lt'], taper=(.25, .85), press=.35, seed=seed * 7 + i, alpha=r.uniform(.30, .65))
    cel.line(Rr, 1.5 * k, pal['line'], taper=(.12, .75), press=.3, seed=seed * 5 + 2, alpha=.45)
    return S


def _lock(cel, PB, root, tip, wd, col, pal, k, seed, bend=0., lift=.05, tlift=.05, lines=3, hi=0., hcol=None, edge=None, bulge=.15):
    """one hair lock rooted at `root` (front coords) to `tip`, root width wd"""
    r_ = np.asarray(root, float); t_ = np.asarray(tip, float); d = t_ - r_; n_ = np.array([-d[1], d[0]]) / (np.hypot(*d) + 1e-9)
    q = PB(np.array([(*(r_ - n_ * wd / 2), lift), (*t_, tlift), (*(r_ + n_ * wd / 2), lift)]))
    return _bclump(cel, q[0], q[1], q[2], col, pal, k, seed, bulge, bend, 3 * lines, hi > .5)


def _full_beard(Bc, fx, p, pal, k, seed, ink, f, lsx, grey, light_sh):
    """Norse: full grey-brown beard from layered clumps (roger.mane style): deep back row, jaw and cheek clumps flowing to the
    chin, long chin clumps under the lip with a darker streak at the centre, the moustache over the mouth on top.
    Shadow under the moustache is painted here; the round volume shading is applied by draw() (beard_shade)"""
    mw = p['mw']; mo = p['mo']; te = p['teeth']; PB = beard_proj(fx); r = np.random.default_rng(seed + 300); tw = (f // 2) * 2
    sw = lambda i: .016 * math.sin(tw * .16 + i * 1.3)
    c0, c1, c2 = pal['beard'], pal['beard_hl'], pal['beard'] * .80 + pal['beard_dk'] * .20; cdk = pal['beard'] * .45 + pal['beard_dk'] * .55
    hi_of = lambda x: .25 + .45 * float(smooth(-.35, .45, x * lsx))
    base = [(.64, .06), (.70, -.25), (.70, -.55), (.62, -.88), (.48, -1.22), (.30, -1.50), (.12, -1.66), (0, -1.70)]
    top = [(.58, .06), (.50, -.25), (.40, -.42), (.25, -.50), (.10, -.49), (0, -.49)]
    O = np.array(top[::-1] + base); O = np.vstack([O, O[::-1][1:-1] * [-1, 1]])
    OP = PB(spl(O, True, n=5), .02); Bc.fill(OP, c2)
    rows = []                                                                       # (root, tip, width, colour, lift, lines)
    for x, y in ((.44, -1.02), (.30, -1.12), (.15, -1.17), (0, -1.19)):             # deep back row: the bottom of the beard
        for sg in ((1, -1) if x else (1,)):
            rows.append(((sg * x, y), (sg * x * .45, -1.64 - .06 * (1 - x / .5) + r.uniform(-.04, .04)), .22, c2, .02, 4))
    for i, (x, y) in enumerate(((.64, .02), (.63, -.14), (.60, -.29), (.55, -.42))):   # sideburn / cheek
        for sg in (1, -1):
            rows.append(((sg * x, y), (sg * x * .88, y - .40 - .04 * i), .17, (c0, c1, c2)[i % 3], .04, 3))
    for i, (x, y) in enumerate(((.62, -.52), (.56, -.66), (.47, -.78), (.36, -.88), (.24, -.94), (.12, -.97))):   # jaw line
        for sg in (1, -1):
            rows.append(((sg * x, y), (sg * x * .58, y - .58 - .05 * (i % 2)), .20, (c1, c0, c2)[(i + (sg > 0)) % 3], .06, 4))
    for i, (x, y) in enumerate(((.24, -.74), (.13, -.77), (.0, -.78))):               # under the lip: long chin clumps, dark centre streak
        for sg in ((1, -1) if x else (1,)):
            col = cdk if x < .05 else (c0 if i == 1 else c1)
            rows.append(((sg * x, y), (sg * x * .45 + (.0 if x else .012), -1.48 - .05 * (x < .05)), .17 if x else .15, col, .10, 4))
    rows.sort(key=lambda q: q[0][1])                                                # lower roots first, higher roots lie on top
    for i, (rt, tp, wd, col, lift, nl) in enumerate(rows):
        tp = (tp[0] + sw(i) + r.normal(0, .015), tp[1])
        vv = r.uniform(.84, 1.10) * (.80 if rt[1] < -1.0 else 1.); lt_ = .9 if (rt[0] * lsx > .12 and r.random() < .40) else 0.
        _lock(Bc, PB, rt, tp, wd * r.uniform(.88, 1.12), np.clip(col * vv, 0, 1), pal, k, seed + 320 + i, r.uniform(-.10, .10) - .05 * np.sign(rt[0]), lift, lift + .04, nl, lt_)
    for i in range(30):                                                             # loose strands, grey and dark
        x0 = r.uniform(-.50, .50); y0 = r.uniform(-1.05, -.55) if abs(x0) < .38 else r.uniform(-.60, -.05); ln = r.uniform(.22, .48)
        P_ = PB(np.array([(x0, y0, .11), (x0 * .9 + sw(i) * .5, y0 - ln * .5, .12), (x0 * .72 + sw(i), y0 - ln, .12)]))
        Bc.line(spl(P_, n=8), r.uniform(1.3, 2.4) * k, pal['beard_lt'] if r.random() < .35 + .4 * grey else pal['beard_dk'], taper=(.3, .6), press=.4, seed=seed + 380 + i, alpha=r.uniform(.35, .7))
    ums = [(-(mw + .15), -.60), (-.10, -.575), (0, -.58), (.10, -.575), (mw + .15, -.60), (mw + .13, -.70), (.10, -.69), (0, -.70), (-.10, -.69), (-(mw + .13), -.70)]
    with_op(Bc, cairo.OPERATOR_MULTIPLY, lambda: Bc.fill(PB(spl(np.array(ums), True, n=5), .12), light_sh, .85))      # under the moustache
    hole = [(0, -.630), (mw * .55, -.632), (mw * .80, -.642), (mw * .60, -.662 - .04 * te - .09 * mo), (0, -.672 - .04 * te - .10 * mo)]
    Hp = PB(spl(np.array(hole + [(-x, y) for x, y in hole[::-1]][1:-1]), True, n=6), .06)
    with_op(Bc, cairo.OPERATOR_CLEAR, lambda: Bc.fill(Hp, '#000000'))
    for sg in (-1, 1):                                                              # moustache: three clumps a side over the mouth
        for j, (rt, tp, wd) in enumerate((((.15, -.50), (mw + .17, -.80), .15), ((.03, -.47), (mw + .09, -.68), .15), ((.10, -.475), (mw + .13, -.74), .16))):
            _lock(Bc, PB, (sg * rt[0], rt[1]), (sg * tp[0] + sw(j + 40), tp[1]), wd, (c0, c1, c1)[j], pal, k, seed + 420 + j + sg * 3, -.22 * sg, .13, .10, 3, hi_of(sg * .3) + .15)
    Bc.line(spl(Hp[:len(Hp) // 2 + 2], n=4), 2.6 * k, ink, taper=(.3, .3), seed=seed + 460); Bc.hole = Hp
    return OP


def beard_shade(fx, Rm, Lc, t0=.12, up=5):
    """round volume of the beard (ellipsoid under the jaw) -> shadow polygons in screen px for its N.L < t0"""
    PB = beard_proj(fx); gx = np.linspace(-.86, .86, 44); gy = np.linspace(.08, -1.76, 48); X, Y = np.meshgrid(gx, gy)
    ax, ay, cy_ = .80, 1.02, -.78; u = X / ax; v = (Y - cy_) / ay; inside = (u * u + v * v) < 1.
    z = np.sqrt(np.clip(1 - u * u - v * v, .015, 1)); N = np.stack([u / ax, v / ay * .8, z / .55], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)
    d = (N @ Rm.T) @ Lc; P = PB(np.c_[X.ravel(), Y.ravel(), np.full(X.size, .10)]).reshape(len(gy), len(gx), 2)
    D = cv2.resize(d.astype(f32), (len(gx) * up, len(gy) * up), interpolation=cv2.INTER_LINEAR); I = cv2.resize(inside.astype(f32), (len(gx) * up, len(gy) * up), interpolation=cv2.INTER_LINEAR)
    return G._pcontours((D < t0) & (I > .5), up, P)


# ------------------------------------------------------------------ the bust
def _body(Bd, Bk, bp, fx, pal, L, k, seed, ink, era, tat_range, f, mantle, lsx_b, sh_m, lite_c, Lc, t0, t1, frame_bottom):
    """torso + arms (Bd), fur collar behind (Bk).  returns tattoo polys"""
    ylo = max(-8., min(-2.0, frame_bottom - .3))
    M, N = G.torso_mesh(); Ps = bp.P3(M); Nc = bp.Rn(N, M); sel = M[:, 0, 1] >= ylo - .3
    arms = []
    for sd in (-1, 1):
        Ma, Na = G.arm_mesh(sd); arms.append((float(bp.cam(Ma.reshape(-1, 3)).mean(0)[2]), sd, Ma, Na))
    arms.sort()
    skin = pal['skin']
    def silh(P_): return G.mesh_sil(P_)
    def shade_part(Mm, Nn, P_):
        Ncc = bp.Rn(Nn, Mm); return G.raster_regions([(P_, Ncc[..., 2], Ncc @ Lc, False)], t0, t1)
    order = [arms[0], arms[1], ('torso',)]
    TS = None
    for it in order:
        if it[0] == 'torso':
            P_ = Ps[sel]; Mm, Nn = M[sel], N[sel]
        else:
            _, sd, Mm, Nn = it; P_ = bp.P3(Mm)
        S_ = silh(P_)
        if S_ is None: continue
        Bd.fill(S_, skin); Bd.clip(S_)
        if it[0] == 'torso':
            TS = S_
            if tat_range is not None: tat_range(Bd)
        sh, li = shade_part(Mm, Nn, P_)
        if sh: with_op(Bd, cairo.OPERATOR_MULTIPLY, lambda: Bd.fill(sh, pal['shade_m'], evenodd=True))
        if li: with_op(Bd, cairo.OPERATOR_COLOR_DODGE, lambda: Bd.fill(li, lite_c, evenodd=True))
        if it[0] == 'torso':
            # anatomy accents
            for sg in (-1, 1):
                with_op(Bd, cairo.OPERATOR_MULTIPLY, lambda: Bd.fill(bp.S(mir([(.10, -2.95), (.6, -3.05), (1.25, -2.98), (1.75, -2.82), (1.85, -3.05), (1.2, -3.32), (.5, -3.30), (.08, -3.18)], sg), .0, True), pal['shade_m'], .85))
            Bd.unclip()
            for sg in (-1, 1):
                Bd.line(bp.S(mir([(.40, -.70), (.30, -1.10), (.13, -1.55)], sg), .02), 3.4 * k, ink, taper=(.3, .4), seed=seed + 600 + sg)          # sternomastoid
                Bd.line(bp.S(mir([(.14, -1.62), (.50, -1.60), (.95, -1.66), (1.42, -1.66)], sg), .02), 3.2 * k, ink, taper=(.35, .5), seed=seed + 604 + sg)   # clavicle
                Bd.line(bp.S(mir([(.06, -2.20), (.10, -2.75), (.30, -3.12), (.85, -3.20), (1.45, -3.05), (1.90, -2.80)], sg), .02), 4.2 * k, ink, taper=(.15, .5), seed=seed + 608 + sg)   # pec
                Bd.line(bp.S(mir([(1.30, -1.75), (1.55, -2.20), (1.75, -2.72)], sg), .02), 3.4 * k, ink, taper=(.4, .5), seed=seed + 612 + sg)    # delt
                Bd.line(bp.S(mir([(.62, -1.18), (1.0, -1.38), (1.45, -1.52)], sg), .02), 2.4 * k, ink, taper=(.5, .5), seed=seed + 616 + sg, alpha=.7)  # trap edge
                if ylo < -3.6:
                    for j, y in enumerate((-3.75, -4.35, -4.95)):
                        Bd.line(bp.S(mir([(.06, y), (.32, y - .05), (.55, y + .02)], sg), .02), 2.8 * k, ink, taper=(.3, .5), seed=seed + 620 + j + sg * 5)
                    Bd.line(bp.S(mir([(.95, -3.4), (1.05, -4.2), (1.0, -5.2)], sg), .02), 3.0 * k, ink, taper=(.4, .4), seed=seed + 630 + sg)
            Bd.line(bp.S([(0, -2.25), (0, -2.75), (.0, -3.1)], .02), 2.4 * k, ink, taper=(.5, .5), seed=seed + 640, alpha=.7)
            if ylo < -3.6: Bd.line(bp.S([(0, -3.4), (.01, -4.3), (0, -5.3)], .02), 2.6 * k, ink, taper=(.4, .4), seed=seed + 641)
            Bd.line(bp.S([(-.05, -1.02), (0, -1.07), (.05, -1.02)], .03), 2.6 * k, ink, taper=(.4, .4), seed=seed + 642, alpha=.8)   # adam's apple
        else:
            Bd.unclip()
        outline(Bd, S_, 4.6 * k, ink, seed + 650 + (0 if it[0] == 'torso' else it[1] * 3))
    return TS


def _mantle(Bk, Bf, bp, pal, k, seed, ink, f, lsx, sh_m, snowy=0.):
    """Norse fur mantle: collar rising behind the neck (Bk, behind everything), pelts over both shoulders + leather strap (Bf)"""
    r = np.random.default_rng(seed + 700); tw = (f // 2) * 2; sw = lambda i: .02 * math.sin(tw * .17 + i * 1.7)
    fp = dict(pal, strand=pal['fur_dk'], beard_lt=pal['fur_lt'])
    def PBb(pts):
        pts = np.atleast_2d(np.asarray(pts, float)); return bp.P3(np.c_[pts[:, 0], pts[:, 1], G.torso_z(pts[:, 0], pts[:, 1]) + pts[:, 2]])
    def PBk(pts):                                                                   # behind the neck: z from the back of the torso
        pts = np.atleast_2d(np.asarray(pts, float)); return bp.P3(np.c_[pts[:, 0], pts[:, 1], -.80 + 0 * pts[:, 2]])
    shc = lambda c, x: c * (sh_m if x * lsx < -.2 else 1.)
    # ---- collar behind the neck: a dark mass with fur tufts standing along its top
    from motor.karakter import clump
    def tuft(cel, root, tip, wd, col, sd, proj, lines=3, hi=0., bend=0., bulge=.22, hl=None):
        r_ = np.asarray(root, float); t_ = np.asarray(tip, float); d = (t_ - r_)[:2]; n_ = np.array([-d[1], d[0]]) / (np.hypot(*d) + 1e-9)
        q = proj(np.array([(*(r_[:2] - n_ * wd / 2), r_[2]), tuple(t_), (*(r_[:2] + n_ * wd / 2), r_[2])]))
        cp = dict(hair=col, hl=hl if hl is not None else pal['fur_dk'], hi=pal['fur_lt'], line=ink)
        return clump(cel, q[0], q[1], q[2], cp, k, sd, bulge, bend, lines, hi, None, 2.0, None, None)
    shc = lambda c, x: c * (sh_m if x * lsx < -.2 else 1.)
    arc = [(-1.30, -1.50), (-1.10, -1.10), (-.80, -.80), (-.42, -.62), (0, -.56), (.42, -.62), (.80, -.80), (1.10, -1.10), (1.30, -1.50)]
    Q = spl(PBk(np.c_[np.array(arc), np.zeros(len(arc))]), False, n=4)
    Q = np.vstack([Q, PBk(np.array([(1.2, -1.8, 0), (0, -2.0, 0), (-1.2, -1.8, 0)]))]); Bk.fill(Q, pal['fur_dk'] * .7 + pal['fur'] * .3)
    A_ = np.array(arc); cs_ = np.r_[0, np.cumsum(np.hypot(*np.diff(A_, axis=0).T))]
    for i in range(17):
        u = (i + r.uniform(.1, .9)) / 17 * cs_[-1]; x, y = np.interp(u, cs_, A_[:, 0]), np.interp(u, cs_, A_[:, 1]); ln = r.uniform(.14, .30); wd = r.uniform(.14, .24)
        out = np.array([x * .35, .9]); out /= np.hypot(*out); tp = (x + out[0] * ln + sw(i) * .5, y + out[1] * ln, 0.)
        tuft(Bk, (x, y - .10, 0.), tp, wd * .7, shc(pal['fur'] * (.8 + .2 * r.random()), x), seed + 712 + i, PBk, 2, .3 if x * lsx > 0 else 0., r.uniform(-.25, .25), .10)
    # ---- leather strap: his right shoulder (screen left at yaw 0) across the chest to his left ribs
    c = [(-1.55, -1.62), (-1.05, -2.05), (-.40, -2.55), (.30, -3.05), (.95, -3.55), (1.45, -3.95)]
    up = bp.S([(x + .12, y + .14) for x, y in c], .06); lo = bp.S([(x - .12, y - .14) for x, y in c], .06)
    P_ = np.vstack([up, lo[::-1]]); Bf.fill(P_, pal['leather']); Bf.clip(P_)
    with_op(Bf, cairo.OPERATOR_MULTIPLY, lambda: Bf.fill(np.vstack([lo, bp.S([(x - .02, y - .03) for x, y in c], .06)[::-1]]), sh_m))
    Bf.line(bp.S([(x + .07, y + .08) for x, y in c], .065), 2.2 * k, pal['leather_lt'], taper=(.2, .2), seed=seed + 740, alpha=.8)
    for j in range(len(c) * 3):
        u = j / (len(c) * 3 - 1.); p_ = np.array(c[0]) + (np.array(c[-1]) - np.array(c[0])) * u
        Bf.line(bp.S([(p_[0] + .085, p_[1] + .095), (p_[0] + .11, p_[1] + .07)], .066), 1.6 * k, pal['leather_dk'], taper=(.2, .2), seed=seed + 750 + j, alpha=.8)
    Bf.unclip(); Bf.line(up, 3.0 * k, ink, taper=(.1, .1), seed=seed + 770); Bf.line(lo, 3.0 * k, ink, taper=(.1, .1), seed=seed + 771)
    BQ = bp.S([(-.05, -2.95), (.25, -2.80), (.42, -3.05), (.12, -3.22)], .09, True, (0, 1, 2, 3)); Bf.fill(BQ, pal['metal'])
    Bf.fill(bp.S([(.03, -2.96), (.24, -2.86), (.33, -3.03), (.13, -3.13)], .10, True, (0, 1, 2, 3)), pal['leather_dk']); outline(Bf, BQ, 2.6 * k, ink, seed + 772)
    # ---- pelts over the shoulders: a dark mass under three layers of overlapping tufts (back fringe, body, top ridge), snow on top
    for sg in (-1, 1):
        top = np.array([(.52, -.96), (.82, -1.13), (1.18, -1.36), (1.58, -1.62), (1.98, -1.92), (2.30, -2.28), (2.46, -2.68)])
        bot = np.array([(2.40, -3.00), (2.02, -2.78), (1.64, -2.45), (1.30, -2.08), (1.00, -1.80), (.74, -1.56), (.54, -1.30)])
        Bm = np.vstack([top + [0, .02], bot]); pts = np.c_[Bm[:, 0] * sg, Bm[:, 1], np.full(len(Bm), .16)]
        Q = spl(PBb(pts), True, n=3); Bf.fill(Q, pal['fur_dk'] * .75 + pal['fur'] * .25)
        sh_side = sg * lsx < -.0; tone = lambda c, f_=1.: np.clip(c * (sh_m if sh_side else 1.) * f_, 0, 1)
        ct = np.r_[0, np.cumsum(np.hypot(*np.diff(top, axis=0).T))]; cb = np.r_[0, np.cumsum(np.hypot(*np.diff(bot[::-1], axis=0).T))]
        def along(u, v):                                                            # u 0..1 along the shoulder, v 0 top .. 1 bottom edge
            a_ = np.array([np.interp(u * ct[-1], ct, top[:, 0]), np.interp(u * ct[-1], ct, top[:, 1])])
            b_ = np.array([np.interp(u * cb[-1], cb, bot[::-1, 0]), np.interp(u * cb[-1], cb, bot[::-1, 1])])
            return a_ * (1 - v) + b_ * v, (b_ - a_) / (np.hypot(*(b_ - a_)) + 1e-9)
        lay = []
        tg0 = lambda dn: np.array([-dn[1], dn[0]])
        for i in range(17):                                                         # back fringe: long tufts hanging over chest and arm
            u = (i + r.uniform(.1, .9)) / 17; p0, dn = along(u, .66); ln = r.uniform(.34, .62) * (.8 + .4 * r.random()); d_ = dn + tg0(dn) * r.uniform(-.35, .35)
            lay.append((0, p0, p0 + d_ / np.hypot(*d_) * ln + np.array([sw(i) * .6, 0]), r.uniform(.11, .19), tone(pal['fur'], .62 + .18 * r.random()), 3))
        for i in range(24):                                                         # body: medium tufts across the band
            u = r.uniform(.02, .98); v = r.uniform(.18, .56); p0, dn = along(u, v); ln = r.uniform(.26, .48); d_ = dn + tg0(dn) * r.uniform(-.45, .45)
            lay.append((1, p0, p0 + d_ / np.hypot(*d_) * ln, r.uniform(.10, .18), tone(pal['fur'] * (1 - .25 * r.random()) + pal['fur_lt'] * .25 * r.random(), .9 + .15 * r.random()), 3))
        for i in range(14):                                                         # top ridge: short tufts lying along the shoulder line
            u = r.uniform(.03, .97); p0, dn = along(u, r.uniform(.14, .30)); ad = top[-1] - top[0]; ad = ad / np.hypot(*ad); up_ = -dn * r.uniform(.05, .30) + ad * r.uniform(.7, 1.1)
            ln = r.uniform(.14, .28); lay.append((2, p0, p0 + up_ / np.hypot(*up_) * ln, r.uniform(.10, .17), tone(pal['fur'] * .65 + pal['fur_lt'] * .35, 1.), 2))
        lay.sort(key=lambda q: (q[0], -q[1][1]))
        for j, (ly, p0, p1, wd, col, nl) in enumerate(lay):
            tuft(Bf, (sg * p0[0], p0[1], .18 + .02 * ly), (sg * p1[0], p1[1], .18 + .02 * ly), wd, col, seed + 790 + j + sg * 60, PBb, nl,
                 (.45 if (ly == 2 and not sh_side) else .2 if not sh_side else 0.), r.uniform(-.30, .30), .10, pal['fur_lt'] if (ly == 2 and not sh_side) else pal['fur_dk'])
        if snowy > 0:                                                               # soft lumps of snow on the upward faces only
            rs = np.random.default_rng(seed + 900 + sg)
            for i in range(int(2 + 5 * snowy)):
                u = rs.uniform(.08, .92); p0, dn = along(u, .12); rx, ry = rs.uniform(.08, .16), rs.uniform(.035, .06)
                a_ = np.linspace(0, 2 * math.pi, 18)[:-1]; wob = 1 + .16 * np.sin(a_ * 3 + i) + .08 * np.sin(a_ * 5 + 2 * i)
                lo_ = np.where(np.sin(a_) < 0, .55, 1.); x_ = p0[0] + rx * np.cos(a_) * wob; y_ = p0[1] + .02 + ry * np.sin(a_) * wob * lo_
                B_ = PBb(np.c_[sg * x_, y_, np.full(len(a_), .26)]); Bp = spl(B_, True, n=4); Bf.fill(Bp, pal['snow'])
                Bf.fill(spl(PBb(np.c_[sg * (p0[0] + rx * .8 * np.cos(a_)), p0[1] + .005 + ry * .30 * np.sin(a_), np.full(len(a_), .26)]), True, n=4), pal['snow'] * sh_m, .55)
                Bf.line(Bp[len(Bp) // 2:], 1.7 * k, ink, taper=(.3, .3), seed=seed + 960 + i + sg * 9, alpha=.55)

def zig(curve, n, L, ref, r, up=0., flow=.35):
    """tufted edge along a curve (front coords): n curved tufts (kit.spike) pushed outward (away from ref), varied lengths,
    all flicking the same way (flow = sideways lean along the curve); returns the edge polyline"""
    c = resample(spl(np.asarray(curve, float), n=8), .006); m = len(c); out = [c[:1]]
    cuts = np.sort(np.r_[0, r.uniform(.04, .96, n - 1), 1]); cuts = (cuts * .5 + np.linspace(0, 1, n + 1) * .5)
    for i in range(n):
        a = int(cuts[i] * (m - 1)); b = int(cuts[i + 1] * (m - 1))
        if b - a < 2: continue
        mid = (a + b) // 2; t = c[min(m - 1, b)] - c[a]; tl = np.hypot(*t) + 1e-9; nn = np.array([-t[1], t[0]]) / tl
        if np.dot(nn, c[mid] - np.asarray(ref)) < 0: nn = -nn
        ln = r.uniform(*L) * (1.5 if r.random() < .18 else 1.); d = nn + np.array([0., up]) + t / tl * flow; d /= np.hypot(*d)
        tip = c[mid] * .3 + c[b] * .7 + d * ln
        S = spike(c[a], tip, c[b], r.uniform(.10, .22), r.uniform(-.25, .05) * np.sign(flow + 1e-9))
        out.append(S[1:])
    out.append(c[-1:]); return np.vstack(out)


# ------------------------------------------------------------------ pixel loops of draw (float32, the arithmetic of the line quoted)
@njit(cache=True, parallel=True)
def _kir(face, D, grit):
    """ga = D.a face.a .5 grit;  face.rgb = face.rgb (1 - ga) + D.rgb / max(D.a, 1e-3) ga face.a"""
    bir = f32(1); yari = f32(.5); alt = f32(1e-3)
    for y in prange(face.shape[0]):
        for x in range(face.shape[1]):
            d = D[y, x, 3]
            if d == 0: continue
            fa = face[y, x, 3]; ga = d * fa * yari * grit; k = bir - ga; b = max(d, alt)
            for c in range(3): face[y, x, c] = face[y, x, c] * k + D[y, x, c] / b * ga * fa


@njit(cache=True, parallel=True)
def _boyun(bod, cs, sh):
    """m = clip((cs - .45) 6, 0, 1) (bod.a > 0);  bod.rgb = bod.rgb (1 - m) + bod.rgb sh m"""
    bir = f32(1); sifir = f32(0); e = f32(.45); alti = f32(6)
    for y in prange(bod.shape[0]):
        for x in range(bod.shape[1]):
            if not bod[y, x, 3] > 0: continue
            m = min(max((cs[y, x] - e) * alti, sifir), bir)
            if m == 0: continue
            k = bir - m
            for c in range(3): bod[y, x, c] = bod[y, x, c] * k + bod[y, x, c] * sh[c] * m


@njit(cache=True, parallel=True)
def _sakal(bl, m, ks):
    """bl.rgb = bl.rgb (1 - m ks .9)"""
    bir = f32(1); d = f32(.9)
    for y in prange(bl.shape[0]):
        for x in range(bl.shape[1]):
            v = m[y, x]
            if v == 0: continue
            for c in range(3): bl[y, x, c] *= bir - v * ks[c] * d


@njit(cache=True, parallel=True)
def _delik(o, bl, hm):
    """o = where(hm > .01, bl, o)"""
    e = f32(.01)
    for y in prange(o.shape[0]):
        for x in range(o.shape[1]):
            if hm[y, x] > e:
                for c in range(4): o[y, x, c] = bl[y, x, c]


# ------------------------------------------------------------------ main
def draw(cx, cy, s, yaw=0., pitch=0., roll=0., f=0, era='greek', skin=1., tat=1., beard='goatee', grey=0., expr='glare', look=(0., 0.), blink=0.,
         light='temple', body='bust', scar=True, seed=0, lw=1., persp=.10, rim_amt=1., body_pose=None, mantle=None, fade=None, age=None, wet=.055,
         breath=0., tears=0., sweat=0., grit=.5, tat_sh=1., snowy=0., **kw):
    L = light_of(light); p = ex(expr); norse = era == 'norse'
    age = (1. if norse else .25) if age is None else age; fade = (.22 if norse else 0.) if fade is None else fade; mantle = norse if mantle is None else mantle
    fx = KFX(cx, cy, s, yaw, pitch, roll, .17 * p['mo'] + .02 * breath, persp); Hd = fx.H; k = fx.k * lw; ink = L['line']; Rm = Hd.R
    Lc = L['kv']; Lh = Rm.T @ Lc; lsx = 1. if Lh[0] >= 0 else -1.                                                  # light side in head x
    t0, t1 = L['t0'], L['t1']
    # ---- palette for this light
    sk = mixc(MAT['tan'], MAT['ash'], skin); pal = dict(skin=lit(L, sk), shade_m=C3(L['shade']), deep=lit(L, sk) * C3(L['deep']), lite=np.clip(1 - 1 / np.maximum(np.array(L['gain'], f32), 1.), 0, .95))
    pal['tat'] = lit(L, mixc(MAT['tat'], sk, fade)); pal['tat_edge'] = lit(L, mixc(MAT['tat_edge'], sk, fade * .6)); pal['tat_wet'] = lit(L, MAT['tat_wet'], .5)
    pal['scar'] = lit(L, mixc(mixc(MAT['scar_tan'], MAT['scar_ash'], skin), sk, .35)); pal['lip'] = lit(L, mixc(mixc(MAT['lip_tan'], MAT['lip_ash'], skin), sk, .45))
    pal['white'] = lit(L, MAT['white']) * .92; pal['white_sh'] = pal['white'] * C3(L['shade']); pal['lidsh'] = pal['white_sh'] * .75
    pal['iris'] = lit(L, MAT['iris'], .4); pal['iris_dk'] = lit(L, MAT['iris_dk'], .4); pal['pupil'] = C3(MAT['pupil'])
    pal['teeth'] = lit(L, MAT['teeth']); pal['mouth'] = C3(MAT['mouth']) * C3(L['base']); pal['tongue'] = lit(L, MAT['tongue']); pal['gum'] = lit(L, MAT['gum'])
    bcol = mixc(MAT['beard_brown'], MAT['beard_grey'], grey)
    pal['goatee'] = lit(L, mixc(MAT['goatee'], bcol, grey * .8)); pal['goatee_hl'] = lit(L, mixc(MAT['goatee_hl'], MAT['beard_lt'], grey * .6))
    pal['beard'] = lit(L, bcol); pal['beard_dk'] = lit(L, MAT['beard_dk']); pal['beard_lt'] = lit(L, MAT['beard_lt']); pal['beard_hl'] = lit(L, mixc(bcol, MAT['beard_lt'], .45))
    pal['brow'] = lit(L, mixc(MAT['brow_g'], mixc(MAT['brow_n'], MAT['beard_grey'], grey * .5), 1. if norse else grey)); pal['brow_hl'] = lit(L, mixc('#3a3540', MAT['beard_lt'], grey * .6))
    for q in ('fur', 'fur_lt', 'fur_dk', 'leather', 'leather_dk', 'leather_lt', 'metal'): pal[q] = lit(L, MAT[q])
    pal['snow'] = lit(L, '#f4f7ff')
    pal['strand'] = pal['beard_dk']; pal['line'] = C3(ink)
    gain = np.array(L['gain'], f32); pal['nose_hi'] = np.clip(pal['skin'] * gain * 1.10, 0, 1)
    pal['sheen'] = np.clip(mixc(np.clip(pal['skin'] * gain * gain, 0, 1), L['spec'], .45), 0, 1)
    pal['tat_sh'] = np.clip(mixc(C3('#7a0c12') * C3(L['base']) ** .25, pal['skin'] * C3(L['shade']), fade * .6) * tat_sh, 0, 1)
    pal['scar_hi'] = np.clip(pal['scar'] * 1.12 + .04, 0, 1)
    pal['bounce'] = np.clip(1 - 1 / np.array(L.get('bounce', (1.10, 1.07, 1.06)), f32), 0, .9)
    lite_c = pal['lite']
    # ---- tattoo ranges
    hb, bb, bh, _ = bands(); ta, tb = (0., float(tat)) if np.ndim(tat) == 0 else (float(tat[0]), float(tat[1]))
    th0, th1 = np.clip(ta / bh, 0, 1), np.clip(tb / bh, 0, 1); tb0, tb1 = np.clip((ta - bh) / (1 - bh), 0, 1), np.clip((tb - bh) / (1 - bh), 0, 1)
    hproj = lambda Q: fx.J(Hd.P3(Q)); lsg_band = lsx
    # ---- body
    layers, names = [], []
    bp = None; pts = {}
    if body:
        by, bpi, br = body_pose if body_pose is not None else (.45 * yaw, .25 * pitch, .5 * roll)
        bp = BodyProj(fx, by, bpi, br)
        fb = (Hd.cy - HH) / s - .3                                              # frame bottom in rough body units
        Bk = Cel(); Bd = Cel(); Bf = Cel()
        def tat_body(cel):
            if tb1 > tb0 and tb1 > 0: band_draw(cel, bb, bp.P3, bp.Rb, tb0, tb1, pal['tat'], pal['tat_edge'], k, L, seed + 30, wet if tb1 < 1 else 0, pal['tat_wet'], f=f, lsgn=lsx)
        TS = _body(Bd, Bk, bp, fx, pal, L, k, seed, ink, era, tat_body, f, mantle, lsx, pal['shade_m'], lite_c, Lc, t0, t1, fb)
        if mantle: _mantle(Bk, Bd, bp, pal, k, seed, ink, f, lsx, pal['shade_m'], snowy)
        # under-jaw shading on the neck
        un = fx.J(Hd.under()); Bd.clip(TS) if TS is not None else None
        with_op(Bd, cairo.OPERATOR_MULTIPLY, lambda: Bd.fill(un, pal['shade_m']))
        if TS is not None: Bd.unclip()
        back = Bk.layer(); bod = Bd.layer()
        pts['neck'] = bp.P([(0, -1.6)])[0]; pts['chest'] = bp.P([(0, -2.6)])[0]
    # ---- head
    fm, fn, sm, sn = G.head_meshes()
    nose = [Hd.P3(Hd.nose_profile())] if abs(yaw) > .7 else []
    sil = fx.J(Hd._sil([fm, sm], nose)); F = fx.J(Hd.face()); skl = Hd.skull()
    C = Cel()
    C.fill(skl, pal['skin'])
    for sg in (-1, 1):
        e = Hd.ear(sg)
        if e['vis'] > 0:
            C.fill(e['outer'], pal['skin']); C.fill(e['inner'], pal['skin'] * C3(L['shade'])); C.fill(e['tragus'], pal['skin'] * C3(L['shade']) * C3(L['shade']))
            if sg * lsx < 0: with_op(C, cairo.OPERATOR_MULTIPLY, lambda: C.fill(e['outer'], pal['shade_m']))
            outline(C, e['outer'], 4.8 * k, ink, seed + 1); C.line(e['inner'], 3.2 * k, ink, seed=seed + 2); C.line(e['tragus'], 2.8 * k, ink, seed=seed + 3)
    C.fill(F, pal['skin'])
    C.clip(sil)
    hpolys = band_draw(C, hb, hproj, Rm, th0, th1, pal['tat'], pal['tat_edge'], k, L, seed + 20, wet if 0 < th1 < 1 else 0, pal['tat_wet'], f=f, lsgn=lsx, ink=False)
    if scar: _scar(C, fx, pal, k, ink, seed + 250)
    _lips(C, fx, p, pal)
    eyes = {}
    for sg in (-1, 1): eyes[sg] = _eye(C, fx, sg, p, pal, k, seed + 100, look, blink, sg > 0, None)
    # ---- cel planes: smooth normals on the skull, designed planes on the face (FACE_PLANES); three tones: shadow / mid / lit
    fpn = G._G['fpn']; parts = []; partsS = []
    for M_, N_, Np_, jw in ((sm, sn, sn, False), (fm, fn, fpn, True)):
        P_ = Hd.P3(M_)
        if jw: P_ = fx.J(P_)
        Nc = N_ @ Rm.T; parts.append((P_, Nc[..., 2], (Np_ @ Rm.T) @ Lc, jw)); partsS.append((P_, Nc[..., 2], Nc, jw))
    shP, liP = G.raster_regions(parts, t0, t1, clean=(.24 * s) ** 2)
    MUL = cairo.OPERATOR_MULTIPLY; SCR = cairo.OPERATOR_COLOR_DODGE; shadows = []
    def mul(P, a=1., eo=False, tat_a=1.):
        if P is None or len(P) == 0: return
        with_op(C, MUL, lambda: C.fill(P, pal['shade_m'], a, evenodd=eo)); shadows.append((P, a * tat_a, eo))
    if shP: mul(shP, 1., True)
    up = Lh[1] > -.25; bt = p['bin']; kn = p['knit']; bo = p['bout']
    for sg in (-1, 1):                                                              # deep sockets under the heavy brow ridge
        sock = [(.075 - kn * .5, .10 + bt * .6), (.20, .165 + bt * .7), (.38, .178 + (bt + bo) * .45), (.53, .13 + bo * .6), (.565, .035), (.51, -.06),
                (.38, -.092), (.20, -.08), (.095, -.04)]
        mul(fx.S(mir(sock, sg), .012, True), (.95 if up else .72) * (1. if sg * lsx < 0 else .70), tat_a=.0)
        cap = [(.08 - kn * .5, .112 + bt * .6), (.22, .162 + bt * .7), (.40, .168 + (bt + bo) * .45), (.575, .118 + bo * .6), (.50, .062), (.33, .074 + .03 * p['lid']), (.16, .052)]
        mul(fx.S(mir(cap, sg), .014, True), .80 if up else .50, tat_a=.0)
        hol = [(.30, -.355), (.44, -.318), (.60, -.352), (.625, -.45), (.575, -.60), (.545, -.47), (.46, -.395), (.35, -.385)]    # hook under the cheekbone
        mul(fx.S(mir(hol, sg), .0, True, (0, 3)), .85 if sg * lsx < 0 else .55)
    mul(fx.S([(-.17, -.715), (0, -.735), (.17, -.715), (.12, -.775), (0, -.80), (-.12, -.775)], 0, True, jaw=True), .85)     # under the lower lip
    if hpolys:                                                                      # the tattoo stays a deep red in every shadow, never brown
        C.ctx.set_fill_rule(cairo.FILL_RULE_WINDING); C.clip(hpolys)
        for P, a, eo in shadows:
            if a > 0: C.fill(P, pal['tat_sh'], a, evenodd=eo)
        C.unclip()
    if liP: with_op(C, SCR, lambda: C.fill(liP, lite_c, evenodd=True))
    # soft bounce inside the shadow side (stepped airbrush), then a crisp specular sheen on the crown and brow ridge on the key side
    Bv = np.array([-Lc[0], -.40, .45]); Bv /= np.linalg.norm(Bv)
    if shP:
        C.ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); C.clip(shP)
        for thr in (.42, .62):
            _, bP = G.raster_regions([(P_, vz, Nc @ Bv, jw) for (P_, vz, Nc, jw) in partsS], -9., thr, clean=(.16 * s) ** 2)
            if bP: with_op(C, SCR, lambda: C.fill(bP, pal['bounce'], evenodd=True))
        C.unclip()
    Hv = Lc + np.array([0., 0., 1.]); Hv /= np.linalg.norm(Hv)
    for (ya, yb, xa, di, dj, al) in ((.34, 9., 0., 2.2, 2.6, .38), (.14, .28, .12, .9, 3.6, .35)):
        best = None
        for (P_, vz, Nc, jw), M_ in zip(partsS, (sm, fm)):
            yv, xv = M_[..., 1], np.abs(M_[..., 0]); ok_ = (yv > ya) & (yv < yb) & (xv > xa) & (vz > .30)
            if not ok_.any(): continue
            dd = np.where(ok_, Nc @ Hv, -9.); i, j = np.unravel_index(int(np.argmax(dd)), dd.shape)
            if best is None or dd[i, j] > best[0]: best = (dd[i, j], P_, i, j)
        if best is not None and best[0] > .70:
            _, P_, i, j = best; a_ = np.linspace(0, 2 * math.pi, 24)[:-1]
            u = np.clip(j + dj * np.cos(a_), 0, P_.shape[1] - 1).astype(f32); v = np.clip(i + di * np.sin(a_), 0, P_.shape[0] - 1).astype(f32)
            X = cv2.remap(P_[..., 0].astype(f32), u[None], v[None], cv2.INTER_LINEAR)[0]; Y = cv2.remap(P_[..., 1].astype(f32), u[None], v[None], cv2.INTER_LINEAR)[0]
            C.fill(spl(np.c_[X, Y].astype(float), True), pal['sheen'], al * float(smooth(.70, .85, best[0])))
    C.unclip()
    # ---- ink
    C.clip(sil); band_draw(C, hb, hproj, Rm, th0, th1, pal['tat'], C3(ink) * .55 + pal['tat_sh'] * .45, k, L, seed + 20, 0, f=f, lsgn=lsx, fill=False); C.unclip()
    _nose(C, fx, pal, k, -lsx, seed + 200, ink, p)
    if scar: _scar(C, fx, pal, k, ink, seed + 250, True)
    for sg in (-1, 1):
        E, U, Lw, ic, lid, shut, up_, lo_ = eyes[sg]
        if ic is not None and lid > .05:
            C.clip(E); a_ = np.linspace(0, 2 * math.pi, 30)[:-1]; R_ = .046 * fx.s; gl = .92 if sg * lsx > 0 else .78
            C.fill(np.c_[ic[0] + R_ * .80 * np.cos(a_) * .92, ic[1] + R_ * .80 * np.sin(a_)], pal['iris'] * gl, .95)
            C.fill(np.c_[ic[0] + R_ * .62 * np.cos(a_) * .92, ic[1] + R_ * .25 + R_ * .45 * np.sin(a_)], np.clip(pal['iris'] * 1.25, 0, 1), .55)
            C.fill(np.c_[ic[0] + R_ * .30 * np.cos(a_), ic[1] + R_ * .32 * np.sin(a_)], pal['pupil'])
            C.fill(np.vstack([U - A(0, 40 * k), (U + A(0, .30 * .082 * fx.s))[::-1]]), pal['pupil'], .45)
            C.unclip()
        _eye_ink(C, fx, sg, p, pal, k, seed + 100, E, U, Lw, lid, shut, up_, lo_, ink)
        _brow(C, fx, sg, p, pal['brow'], pal['brow_hl'], ink, k, seed + 150 + sg, .8 if norse else .2)
    if scar:                                                                        # the scar splits his right brow
        c = np.array([(-.245, .27), (-.27, .19), (-.29, .11)]); wd = .017
        C.fill(np.vstack([fx.S(c + [wd, 0], .04), fx.S(c - [wd, 0], .04)[::-1]]), pal['scar'] * (.62 if lsx > 0 else .92))
        C.line(fx.S(c + [wd, 0], .04), 1.6 * k, ink, taper=(.3, .3), seed=seed + 270); C.line(fx.S(c - [wd, 0], .04), 1.6 * k, ink, taper=(.3, .3), seed=seed + 271)
    _mouth(C, fx, p, pal, k, seed + 300, ink, lsx)
    _lines(C, fx, p, pal, k, seed + 400, ink, age, era)
    if tears > 0:
        for sg in (-1, 1): C.line(fx.S(mir([(.19, -.085), (.31, -.10), (.43, -.075)], sg), .01), 3.2 * k, '#f4f6ff', taper=(.3, .3), seed=seed + 480 + sg, alpha=tears)
    # pen hatching: a few strokes only where the core shadow edge turns (temple, cheekbone, jaw), uneven spacing and length
    P_, vz, d_, _ = parts[1]; ys = fm[:, 0, 1]
    cr = G.crossings(P_, vz, d_, t0, list(range(2, len(ys) - 2))); C.clip(sil)
    for ci, (ya, yb, nmax) in enumerate(((.30, .58, 4), (-.36, -.12, 5), (-.94, -.70, 4))):
        sel, seen = [], set()
        for c in cr:
            if not (ya < ys[c[0]] < yb) or c[0] in seen: continue
            j = int(np.argmin(np.hypot(*(P_[c[0]] - c[1]).T)))
            if abs(fm[c[0], j, 0]) < .74 and vz[c[0], j] > .18: sel.append(c); seen.add(c[0])
        if len(sel) < 2: continue
        rg = np.random.default_rng(seed * 31 + ci * 7 + 5); i = int(rg.integers(0, 2)); n_ = 0
        while i < len(sel) and n_ < nmax:
            row, q, dr = sel[i]; u = n_ / max(1, nmax - 1); hang = math.atan2(.55, -lsx)
            Lh_ = (30 + 46 * rg.random()) * k * (.55 + .45 * math.sin(math.pi * (.15 + .7 * u))); dd = dr * .6 + A(math.cos(hang), math.sin(hang)) * .4; dd /= np.hypot(*dd)
            C.line(spl([q - dd * Lh_ * .2, q + dd * Lh_ * .45 + A(-dd[1], dd[0]) * Lh_ * .05, q + dd * Lh_]), (2.0 + .8 * rg.random()) * k, ink, taper=(.08, .8), press=.3, seed=seed + 510 + row)
            n_ += 1; i += 1 + int(rg.integers(0, 3))
    C.unclip()
    outline(C, sil, 8.6 * k, ink, seed + 600, tremor=.3)
    if sweat > 0:                                                                  # beads on the brow, temple, lip (glossy, after shading)
        rs = np.random.default_rng(91)
        for i in range(26):
            x, y = rs.uniform(-.55, .55), rs.uniform(.22, .62) if i < 18 else rs.uniform(-.52, -.42)
            if i >= 22: x, y = rs.choice((-1, 1)) * rs.uniform(.58, .66), rs.uniform(-.1, .3)
            if rs.random() > sweat * 1.2: continue
            if Hd.facing(x, y) < .15: continue
            c_ = fx.P([(x, y)], .008)[0]; R_ = (.012 + .012 * rs.random()) * s; a_ = np.linspace(0, 2 * math.pi, 16)[:-1]
            Q = np.c_[c_[0] + R_ * .8 * np.cos(a_), c_[1] + R_ * np.sin(a_) * np.where(np.sin(a_) > 0, 1.25, .85)]
            C.fill(Q, pal['skin'] * (.9 if x * lsx > 0 else .62), .85); C.line(np.vstack([Q, Q[:1]])[8:], 1.6 * k, ink, taper=(.3, .3), seed=i, alpha=.75)
            C.fill(np.c_[c_[0] + lsx * R_ * .3 + R_ * .22 * np.cos(a_), c_[1] - R_ * .35 + R_ * .26 * np.sin(a_)], '#fff6e8', .95)
    face = C.layer()
    if grit > 0:                                                                   # dry-brush grit in the skin (as roger.py's dirt)
        from motor.karakter import dirt
        rg = np.random.default_rng(seed + 7); st = []
        for (x, y, n_, ln) in ((-.42, -.28, 5, .13), (.40, -.30, 5, .13), (-.30, .32, 4, .15), (.22, .44, 4, .16), (-.38, -.80, 3, .12), (.35, -.82, 3, .11), (.0, .62, 4, .2), (.5, .1, 3, .1), (-.5, .1, 3, .1)):
            for _ in range(n_):
                a_ = 1.9 + rg.normal(0, .35); q = A(x + rg.normal(0, .07), y + rg.normal(0, .05)); dd = A(math.cos(a_), math.sin(a_)) * ln * rg.uniform(.4, 1)
                st.append((fx.J(fx.P([q - dd / 2, q, q + dd / 2])), rg.uniform(6, 20) * k))
        D = dirt(HH, W, st, '#%02x%02x%02x' % tuple(int(v * 255) for v in np.clip(pal['deep'], 0, 1)), seed, .30); _kir(face, D, f32(grit))
    # wet catchlights in the eyes (not shaded)
    Ce = Cel(ss=1)
    for sg in (-1, 1):
        ic = eyes[sg][3]
        if ic is not None and eyes[sg][4] > .12:
            a = np.linspace(0, 2 * math.pi, 14)[:-1]; R = .046 * s * .26; Ce.fill(np.c_[ic[0] - R * 1.1 * lsx * -1 + R * np.cos(a), ic[1] - R * 1.3 + R * np.sin(a)], '#ffffff', .95)
    face = hizli.kat4(face, Ce.layer(), True)
    # ---- beard
    bl = None; hole_ = None
    if beard and beard != 'none':
        fn_ = (lambda c: _goatee(c, fx, p, pal, k, seed + 800, ink, f, lsx, pal['shade_m'])) if beard == 'goatee' else (lambda c: _full_beard(c, fx, p, pal, k, seed + 800, ink, f, lsx, grey, pal['shade_m']))
        wocc = float(smooth(.12, .55, abs(yaw))) if beard == 'full' else 0.      # the goatee sits on the front of the chin: never hide its far half
        if wocc < .01:
            Bc = Cel(); fn_(Bc); bl = Bc.layer(); hole_ = getattr(Bc, 'hole', None)
        else:                                                                       # far half hides behind the face and the near half
            PB = beard_proj(fx); fsx = 1. if yaw >= 0 else -1.; cl = PB(np.c_[np.zeros(26), np.linspace(.3, -2.2, 26), np.full(26, .06)])
            sx = float(np.sign(PB(np.array([(fsx * .4, -.6)]))[0, 0] - PB(np.array([(0., -.6)]))[0, 0]) or 1.)
            ext = np.vstack([cl[:1] - [0, 3000], cl, cl[-1:] + [0, 3000]])
            Bn, Bf_ = Cel(), Cel(); hole_ = None
            Bn.clip(np.vstack([ext, (ext - [sx * 6000, 0])[::-1]])); fn_(Bn); Bn.unclip()
            Bf_.clip(np.vstack([ext, (ext + [sx * 6000, 0])[::-1]])); fn_(Bf_); Bf_.unclip()
            nl, fl_ = Bn.layer(), Bf_.layer(); q = 4; occ = np.maximum(face[..., 3], nl[..., 3])
            sm_ = cv2.resize(occ, (W // q, HH // q), interpolation=cv2.INTER_AREA); rr_ = max(1, int(.05 * s / q))
            sm_ = cv2.dilate(sm_, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * rr_ + 1, 2 * rr_ + 1))); occ = cv2.resize(sm_, (W, HH), interpolation=cv2.INTER_LINEAR)
            fl_ = fl_ * (1 - wocc * (1 - np.clip(occ, 0, 1)))[..., None]; bl = hizli.kat4(fl_, nl); hole_ = getattr(Bn, 'hole', None)
    # ---- light: rims + cast shadow of the head on the neck
    ls2 = np.array([Lc[0], -Lc[1]]); n2 = np.hypot(*ls2); dx, dy = (-ls2 / n2) if n2 > 1e-3 else (0., 1.)
    amt = L['rim_amt'] * rim_amt * float(np.clip(1.25 - .5 * Lc[2], .4, 1.2))
    def rl(lay, a=1., wide=24, hot=9):
        for a_ in ((-dx * 9 * k, 1.5 * k, L['cool'], L['cool_amt'] * .8 * a, 3. * k), (dx * wide * k, dy * wide * k, L['rim2'], .62 * amt * a, 7 * k), (dx * hot * k, dy * hot * k, L['rim'], amt * a, .8)): lay = _rim(lay, *a_, inplace=True)      # into lay: every layer given here is ours
        return lay
    face = rl(face)
    if bl is not None and beard == 'full':                                         # round volume: far side and underneath in shadow
        bs = beard_shade(fx, Rm, Lc, L['t0'] + .04)
        if bs:
            Cs = Cel(ss=1); Cs.fill(bs, '#ffffff', evenodd=True); m = cv2.GaussianBlur(Cs.layer()[..., 3], (0, 0), 1.2 * k + .5)[..., None]
            _sakal(bl, m[..., 0], 1 - pal['shade_m'])
    if bl is not None:
        if beard != 'none' and hole_ is not None:                                   # no rim light inside the lip opening
            Ch = Cel(ss=1); Ch.fill(hole_, '#ffffff'); hm = cv2.dilate(Ch.layer()[..., 3], np.ones((3, 3), np.uint8), iterations=max(1, int(6 * k)))
            o = bl.copy(); o[..., 3] = np.maximum(o[..., 3], hm); o = rl(o, .9, 12, 5); _delik(o, bl, hm); bl = o
        else: bl = rl(bl, .9, 12, 5)
    if body:
        ha = face[..., 3].copy()
        if bl is not None: ha = hizli.enbuyuk(ha, bl)
        off = -ls2 / max(n2, 1e-3) * .30 * s * float(np.clip(1 - Lc[2] * .6, .3, 1))
        if ls2[1] < .15 * n2:                                                      # light from above: the jaw shades the neck
            cs = cv2.warpAffine(ha, np.float32([[1, 0, off[0] * .6], [0, 1, abs(off[1]) * .6 + .16 * s]]), (W, HH)); cs = cv2.GaussianBlur(cs, (0, 0), 1.2 + .004 * s)
            _boyun(bod, cs, pal['shade_m'])
        bod = rl(bod, .8)
        if mantle: back = rl(back, .7, 18, 6)
        layers += [back, bod]; names += ['back', 'body']
    layers.append(face); names.append('head')
    if bl is not None: layers.append(bl); names.append('beard')
    mask = np.zeros((HH, W), f32)
    for l_ in layers: mask = hizli.enbuyuk(mask, l_)
    if 0 < th1 < 1: pts['tat_front'] = hproj(hb.c[hb.at(th1)][None])[0]
    elif 0 < tb1 < 1 and body: pts['tat_front'] = bp.P3(bb.c[bb.at(tb1)][None])[0]
    pts.update(eyeL=fx.P([(.30, 0)])[0], eyeR=fx.P([(-.30, 0)])[0], mouth=fx.P([(0, -.62)])[0], chin=fx.J(fx.P([(0, -1.0)]))[0], crown=Hd.P3(np.array([(0, 1., 0)]))[0])
    return dict(layers=layers, mask=mask, names=names, head=sil, pts=pts, fx=fx)


def put(img, d, op=1.):
    for l_ in d['layers']: img = hizli.ustune(img, l_, op)
    return img
