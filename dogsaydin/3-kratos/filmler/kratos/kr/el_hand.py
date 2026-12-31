"""k5 helper: Kratos's Norse-era right hand, palm up, as an inked cel drawn on our own 3-D hand (motor/el3b.py), then authored
on top: HEAVY weathered build, ash skin #dcd6cc with a cold shade, the red tattoo stripe up the forearm (broken by the chain-burn
scars round the wrist), a leather bracer with two straps, a buckle and stitching, hard warm kick light from the low sun.

    d = drawing(curl=0., trem=None, S=1.06)   -> dict(rgba uint8 premultiplied ROI, ox, oy, palm=3-D frame of the cup on screen,
                                                  creases=[palm crease polylines], S, pts)
All coordinates are WORLD canvas px = screen px x S (the shot pushes in to zoom S, so the last frame is 1:1)."""
import math
import numpy as np
import cv2
from motor import el3b as E
from motor.ink import Cel

try:
    from motor import W, H
except ImportError:                      # the hand only needs the frame size
    W, H = 1920, 1080

f32 = np.float32
BLD = E.build()
OPEN = E.pose(index=(19, 25, 13, .5), middle=(22, 29, 15, 0), ring=(26, 33, 17, -.5), little=(30, 37, 19, -1.5),
              thumb=(2, 0, 14, 16, 0), wrist=(-20, 0), cup=.58)
CURL = E.pose(index=(38, 36, 17, -2.), middle=(43, 40, 19, 0), ring=(48, 45, 22, 2.5), little=(53, 48, 24, 5.5),
              thumb=(10, 7, 16, 18, 5), wrist=(-22, 0), cup=.85)
VIEW = dict(ax=(.964, .266, -.007), ay=(-.144, .512, -.847), cup=(0., .04, .27), dist=4.6, cx=900., cy=500., s=490.)
SUN = (.62, .52, -.58)            # TO the low sun: upper right, behind the hand
SKY = (.50, .78, .30)             # cel shadow light (sky, from the sun side)
THR = .36
FSH = .30
PAL = dict(skin='#dcd6cc', shade='#8e8a98', deep='#6f6c80', lit='#ebe6df', line='#121222', nail='#e4dbd0', nail_shade='#8f8a99',
           cuff='#4c3427', cuff_shade='#2a1c17', cuff_deep='#1c1311', cuff_light='#7a5640')
TAT, TAT_SH, TAT_INK = '#b3161c', '#6e0b10', '#4a070b'
SCAR, SCAR_SH, SCAR_EDGE = '#f1dfd8', '#a38e9e', '#8a6470'
STRAP, STRAP_SH, STRAP_LIT = '#2e1f19', '#1a110e', '#6d4c3a'
STEEL, STEEL_SH, STEEL_LIT = '#6c707c', '#30323c', '#e6eaf2'
WARM, WARM_LEATHER = '#ffd6a0', '#b07a50'
CUFF_Y = .64
ARM_LEN = 2.3
SC_Y = ((.15, .034), (.31, .044), (.47, .030))           # chain-burn scars: distance down the arm from the wrist, width
STRAPS = ((CUFF_Y + .035, CUFF_Y + .155), (CUFF_Y + .40, CUFF_Y + .52))
CPHI = 8.                                               # where the buckle sits round the bracer (deg from volar, + radial)

# palm lines in hand coordinates (x to the thumb, y to the fingers) on the volar surface: (points, weight)
PALM_LINES = [
    ([(-.405, .660), (-.30, .685), (-.17, .705), (-.04, .725), (.07, .755), (.15, .795), (.19, .835)], .60),        # heart line
    ([(.335, .630), (.22, .600), (.10, .565), (-.03, .530), (-.15, .500), (-.27, .470)], .58),                     # head line
    ([(.330, .645), (.24, .585), (.165, .505), (.120, .410), (.105, .310), (.115, .210), (.140, .120)], .62),        # life line
    ([(-.06, .20), (-.04, .33), (-.02, .45), (.01, .56)], .30),                                                        # fate line
    ([(-.35, .58), (-.30, .575), (-.24, .585)], .26), ([(-.37, .43), (-.31, .425)], .22),                             # hypothenar nicks
    ([(.27, .37), (.23, .44), (.22, .50)], .24), ([(.30, .24), (.25, .30)], .22),                                     # thenar wrinkles
]


def _view(S):
    v = VIEW; cam = E.Cam(v['cx'] * S, v['cy'] * S, v['s'] * v['dist'] * S, v['dist'])
    return cam, E.axes(x=np.array(v['ax']), y=np.array(v['ay']))


def _pose(curl, trem):
    p = E.blend(OPEN, CURL, curl, drag=.25, order=(1, 0, 2, 3)) if curl > 0 else dict(OPEN)
    return E.tremble(p, trem, .36) if trem is not None else p


def _hand(p):
    """the rig placed so the cup of the palm sits where the shot expects it (world (0, .04, .27))"""
    cam_R = _view(1.)[1]
    h = E.Hand(BLD, p, cam_R, (0, 0, 0), cuff=dict(y=CUFF_Y, thick=.030, flare=.006), arm_len=ARM_LEN)
    X, _, _ = h.on_volar([(.02, .50)])
    return E.Hand(BLD, p, cam_R, np.array(VIEW['cup']) - X[0], cuff=h.cuff, arm_len=ARM_LEN)


def _bbox(mask, pad=3):
    """slices of the box round a mask (None if empty)"""
    ys, xs = np.nonzero(mask.any(1))[0], np.nonzero(mask.any(0))[0]
    if not len(ys): return None
    h, w = mask.shape
    return slice(max(ys[0] - pad, 0), min(ys[-1] + pad + 1, h)), slice(max(xs[0] - pad, 0), min(xs[-1] + pad + 1, w))


def _blur_in(F, m, sig):
    """blur a field inside mask m only (normalised convolution)"""
    mf = m.astype(f32); a = cv2.GaussianBlur(F * (mf[..., None] if F.ndim == 3 else mf), (0, 0), sig)
    b = cv2.GaussianBlur(mf, (0, 0), sig); b = np.maximum(b, 1e-4)
    return a / (b[..., None] if F.ndim == 3 else b)


def _clean(F, m, area=160, sig=1.1):
    """cel shape clean-up: drop islands and pinholes smaller than `area` px inside mask m, then a crisp anti-aliased edge"""
    b = (F > .5) & m
    for inv in (False, True):
        x = (~b & m) if inv else b
        n, lab, st, _ = cv2.connectedComponentsWithStats(x.astype(np.uint8), connectivity=8)
        small = np.zeros(n, bool); small[1:] = st[1:, cv2.CC_STAT_AREA] < area
        b = (b | small[lab]) if inv else (b & ~small[lab])
    s = cv2.GaussianBlur(b.astype(f32), (0, 0), sig)
    return np.clip((s - .5) * 2.2 + .5, 0, 1).astype(f32)


def _lerp(col, c, a):
    E.mix(col, E.hexc(c), np.ascontiguousarray(a, f32))


def _wfun(P, press):
    """a Cel.line width profile (callable on t 0..1 along the line) from per-point factors"""
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; s = d / max(d[-1], 1e-6)
    press = np.asarray(press, float); return lambda t: np.interp(t, s, press)


class _Pass:
    """a batch of motor.ink.Cel lines and fills over their bounding box, cut by a raster mask, laid over the sheet"""

    def __init__(self, sheet, clip=None): self.sh, self.clip, self.items = sheet, clip, []

    def line(self, P, w, col, **kw):
        P = np.asarray(P, float)
        if len(P) >= 2: self.items.append(('l', P, float(w), col, kw))

    def fill(self, P, col, alpha=1.): self.items.append(('f', np.asarray(P, float), 0., col, dict(alpha=alpha)))

    def draw(self):
        if not self.items: return
        box = self.sh._box(np.vstack([it[1] for it in self.items]), max(it[2] for it in self.items) + 4)
        if box is None: return
        x0, y0, x1, y1 = box; C = Cel(x1 - x0, y1 - y0, self.sh.ox + x0, self.sh.oy + y0, ss=2)
        for kind, P, w, col, kw in self.items:
            if kind == 'l': C.line(P, w, col, **kw)
            else: C.fill(P, col, kw['alpha'])
        L = C.rgba()
        if self.clip is not None: L *= self.clip[y0:y1, x0:x1, None]
        b = self.sh.buf[y0:y1, x0:x1]; b *= 1 - L[..., 3:4]; b += L


def _curves(g, P, N, w, wf, seed, taper=(.35, .45), tmin=.12, min_pts=4, ok=None):
    """visible runs of a 3-D surface polyline -> [(points, width, Cel.line keywords)] (thinner where the surface turns away);
    points with ok False break the line instead of being skipped over"""
    if ok is not None:
        if not ok.any(): return [], []
        P = np.where(ok[:, None], P, P[ok][0]); N = np.where(ok[:, None], N, N[ok][0])
    vis, Q = g.visible(P, N)
    if ok is not None: vis = vis & ok
    face = np.clip(np.einsum('ij,ij->i', N, g.cam.view(P)) * 2.2, .25, 1)
    out, qs = [], []
    for a, b in E.runs(vis, min_len=min_pts):
        out.append((Q[a:b], w * wf, dict(taper=taper, press=.25, seed=seed + a, tremor=.25, tmin=tmin, wfun=_wfun(Q[a:b], face[a:b]))))
        qs.append(Q[a:b])
    return out, qs


def _lifted(dist, ok, jump=.05):
    """True where a line traced on the palm has jumped up onto something lying over it (a curled finger's base): the stretch
    between two jumps in surface height that stands higher than the palm on either side of it"""
    n = len(dist); out = np.zeros(n, bool)
    if n < 3: return out
    brk = np.r_[True, (np.abs(np.diff(dist)) > jump) | ~ok[1:] | ~ok[:-1]]; st = np.flatnonzero(brk); en = np.r_[st[1:], n]
    for a, b in zip(st, en):
        if not ok[a]: continue
        nb = [dist[a - 1]] if a > 0 and ok[a - 1] else []
        nb += [dist[b]] if b < n and ok[b] else []
        if nb and np.mean(dist[a:b]) > min(nb) + jump: out[a:b] = True
    return out


def _concave(q, hole, r=14.):
    """0..1 per point of a closed contour: how sharply it bends inward (crotches between fingers, the wrist)"""
    n = len(q); k = max(2, int(r / 1.2))
    a = np.roll(q, k, 0) - q; b = np.roll(q, -k, 0) - q
    cr = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
    area = .5 * np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1])
    sgn = np.sign(area) * (-1 if hole else 1)
    c = np.clip(sgn * cr / (np.hypot(*a.T) * np.hypot(*b.T) + 1e-6), -1, 1)
    return np.clip(c * 2.2, 0, 1)


def palm_frame(h, cam):
    return E.palm_frame(h, cam, .02, .50)


def drawing(curl=0., trem=None, S=1.06, res=None, w=6.6, seed=5):
    """one inked drawing of the hand (world canvas px).  curl 0 open .. 1 holding; trem = seed of a few degrees of joint tremor"""
    p = _pose(curl, trem); h = _hand(p); cam, _ = _view(S)
    WW, WH = int(round(W * S)), int(round(H * S))
    sky = E.unit(np.array(SKY)); sun = E.unit(np.array(SUN))
    g = E.render(h, cam, clip=(-60, -80, WW + 60, WH), sky=sky, cast=True, pad=int(w * 3))      # a margin past the canvas top
    m = g.mask; grp = g.grp; hh_, ww_ = m.shape
    skin = m & (grp >= 0) & (grp <= 6); cuff = m & (grp == 7); arm = m & (grp == 6)
    u = float(np.hypot(*E.palm_frame(h, cam)['ex']))                      # px per hand unit near the palm
    xy = g.local; ya = g.arm[..., 1]; xa = g.arm[..., 0]; za = g.arm[..., 2]; down = -ya
    # ---------------------------------------------------------------- light fields
    big = (m & ((grp == 0) | (grp == 6) | (grp == 7))).astype(f32)                 # broad forms get broader cel shapes
    Ns = E.unit(_blur_in(g.N, m, 3.4) * (1 - big[..., None]) + _blur_in(g.N, m, 9.) * big[..., None]).astype(f32)
    v = Ns @ sky.astype(f32); vs = Ns @ sun.astype(f32); nv = np.einsum('ijk,ijk->ij', Ns, g.V)
    sh = _blur_in(g.shadow, m, 1.3)
    ao = _blur_in(g.ao, m, 2.0)
    lit = g.soft(v - THR) * np.clip(1.6 - 2.2 * sh, 0, 1)                   # 1 lit, 0 in the cel shadow
    tc = float(E.smoothstep(.25, .85, curl)); fing = (m & (grp >= 2) & (grp <= 5)).astype(f32)
    lit *= np.maximum(g.soft(.055 + .10 * tc * fing - ao), arm | cuff)     # crevices fall into the shade (closing fingers crowd each
    if tc > 0:                                                              # other's light: only their deep folds go dark); and they
        lit = np.maximum(lit, g.soft(vs - .12) * fing * tc * np.clip(1.6 - 2.2 * sh, 0, 1) * g.soft(.10 - ao))  # turn their backs
    # the cup of the palm holds a shadow (art direction): a soft-edged oval in hand coordinates, kept where the form turns away
    # a shallow cup: lit across its floor, its shadow a crescent on the wall under the sun (the thumb side, light comes from +x)
    pb = _bbox(m & (grp == 0))
    if pb is not None:
        pm = m[pb] & (grp[pb] == 0); X_, Y_ = xy[pb][..., 0], xy[pb][..., 1]
        ell = lambda cx, cy, rx, ry: 1 - np.sqrt(((X_ - cx) / rx) ** 2 + ((Y_ - cy) / ry) ** 2)
        floor = ell(-.03, .555, .245, .215)
        cres = np.minimum(floor, -ell(-.03 - .115, .555 - .015, .245, .215)) + .03 * np.sin(np.arctan2(Y_ - .55, X_) * 4)
        pal_lit = g.soft(v[pb] - (THR - .26)) * np.clip(1.6 - 2.2 * sh[pb], 0, 1) * g.soft(.075 - ao[pb])      # the palm faces the sky
        lit[pb] = np.where(pm, pal_lit, lit[pb])
        lit[pb] *= 1 - g.soft(np.where(pm, cres, -1.))
    deep = g.soft((ao - .10) * 4) * ((grp <= 1) | (xy[..., 1] < 1.02))     # crevices: palm and finger roots
    hi = g.soft(_blur_in(v, m, 4.) - .90) * lit * (grp <= 1) * (xy[..., 1] < .85)        # lit plane of the heel and mounds
    # far side of the forearm: a wider cel shadow (art direction)
    farm = arm & (v < THR + FSH) & (za < .05) & (down > .02)
    lit = np.where(farm, np.minimum(lit, g.soft(-(v - THR - FSH))), lit)
    lit = _clean(lit, m, 700); deep = _clean(deep, m, 300); hi = _clean(hi, m, 300)
    # kick light of the low sun: grazing faces turned to the sun, in a band inside the silhouette
    dt = cv2.distanceTransform(np.pad(m, 1).astype(np.uint8), cv2.DIST_L2, 3)[1:-1, 1:-1]
    kick = _clean(g.soft(vs - .30) * g.soft(.60 - nv) * g.soft(.10 * u - dt, 0, 2.), m, 90)
    # ---------------------------------------------------------------- colour
    col = np.zeros((hh_, ww_, 3), f32); col[:] = E.hexc(PAL['skin'])
    col[cuff] = E.hexc(PAL['cuff'])
    sk = skin.astype(f32); cf = cuff.astype(f32)
    _lerp(col, PAL['lit'], hi * sk * .9)
    _lerp(col, PAL['shade'], (1 - lit) * sk)
    _lerp(col, PAL['deep'], deep * sk * .55)
    _lerp(col, PAL['cuff_shade'], (1 - lit) * cf)
    _lerp(col, PAL['cuff_deep'], deep * cf * .45)
    # forearm marks, worked out only inside the box round the arm and the bracer
    ab = _bbox(arm | cuff)
    tat = np.zeros(m.shape, f32); strap = np.zeros(m.shape, f32); scar = np.zeros(m.shape, f32)
    if ab is not None:
        dn, xa_, za_, arm_, cuff_, lit_ = down[ab], xa[ab], za[ab], arm[ab], cuff[ab], lit[ab]
        # tattoo: a red band of even width up the volar face of the forearm, a ragged squared end under the scars
        xc = -.075 + .010 * np.sin(dn * 3.1)
        hw = .108 * (1 + .012 * np.sin(dn * 37 + 1) + .010 * np.sin(dn * 89 + 2) + .006 * np.sin(dn * 173))
        yend = .17 + .008 * np.sin(xa_ * 90 + 1) + .006 * np.sin(xa_ * 211) + .004 * np.sin(xa_ * 397)
        tf = np.minimum(np.minimum(hw - np.abs(xa_ - xc), dn - yend), za_ + .02)
        tat[ab] = g.soft(np.where(arm_, tf, -1.)) * arm_
        # chain-burn scars: paler bands round the wrist, following its circumference
        scf = np.full(dn.shape, -1., f32)
        for k, (y0, wd) in enumerate(SC_Y):
            ww = wd * (.5 + .5 * np.clip(.85 + .25 * np.sin(xa_ * 23 + k * 2.1) + .15 * np.sin(xa_ * 57 + k), 0, 1.2))
            scf = np.maximum(scf, ww * .5 - np.abs(dn - y0 - .006 * np.sin(xa_ * 13 + k)))
        scar[ab] = g.soft(np.where(arm_ | (skin[ab] & (xy[ab][..., 1] < .05)), scf, -1.)) * skin[ab]
        # straps on the bracer
        phi = np.arctan2(xa_, -za_); stf = np.full(dn.shape, -1., f32)
        for a, b in STRAPS:
            skw = .025 * np.sin(phi + .4); stf = np.maximum(stf, np.minimum(dn - a - skw, b + skw - dn))
        strap[ab] = g.soft(np.where(cuff_, stf, -1.)) * cuff_
        cs = col[ab]
        _lerp(cs, TAT, tat[ab] * lit_); _lerp(cs, TAT_SH, tat[ab] * (1 - lit_))
        _lerp(cs, SCAR, scar[ab] * lit_ * .36); _lerp(cs, SCAR_SH, scar[ab] * (1 - lit_) * .36)
        _lerp(cs, STRAP, strap[ab] * lit_); _lerp(cs, STRAP_SH, strap[ab] * (1 - lit_))
        col[ab] = cs
    # nails: the thumb's shows along its edge, the fingers' only once they curl
    nails = np.zeros(m.shape, f32)
    for dg in E.FINGERS + ('thumb',):
        nf = E.nail_field(g, dg)
        if (nf > 0).any(): nails = np.maximum(nails, g.soft(nf))
    nails = _clean(nails, m, 40)
    _lerp(col, PAL['nail'], nails * lit); _lerp(col, PAL['nail_shade'], nails * (1 - lit))
    # warm kick light: skin, leather
    _lerp(col, WARM, kick * sk * .82); _lerp(col, WARM_LEATHER, kick * cf * .75)
    # each finger catches the sun along its upper-right edge, so curled fingers stay separate shapes (not one grey mass)
    sep = np.zeros(m.shape, f32); d_ = 6
    for gi in (2, 3, 4, 5):
        Mg = m & (grp == gi); up = np.zeros_like(Mg); up[d_:, :-d_] = Mg[:-d_, d_:]          # is the point up-right of me this finger?
        sep = np.maximum(sep, (Mg & ~up & (dt > 3)).astype(f32))
    sep = _clean(cv2.GaussianBlur(sep, (0, 0), .8) * 1.4, m, 60) * (1 - lit) * (grp >= 2) * (grp <= 5)
    _lerp(col, PAL['skin'], sep * .9); _lerp(col, WARM, sep * kick * .5)
    # ---------------------------------------------------------------- sheet: fill under the silhouette
    C = E.Sheet(ww_, hh_, g.ox, g.oy)
    sil = E.outlines(g, sig=1.3, min_hole=150)                     # specks of sky between touching fingers are filled in
    cov = C.poly_cov([q for q, _ in sil], evenodd=True)
    mf = m.astype(f32); ext = cv2.dilate(mf, np.ones((5, 5), np.uint8))
    colx = np.where(m[..., None], col, cv2.GaussianBlur(col * mf[..., None], (0, 0), 1.5) / np.maximum(cv2.GaussianBlur(mf, (0, 0), 1.5), 1e-3)[..., None])
    C.over(colx, np.maximum(cov, 0) * ext)
    # ---------------------------------------------------------------- ink (motor.ink.Cel lines; silhouette > edges > creases)
    ln = PAL['line']; skinc = skin.astype(f32) * cov
    K = _Pass(C, skinc)
    # weathering: a few pen hatches in the deep shade of the palm heel and the far side of the wrist
    hm = (lit < .2) & skin & ((grp == 0) | (arm & (down < .45))) & (v < THR - .12) & (dt > 6)
    hm = cv2.erode(hm.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    for k, q in enumerate(E.hatch(hm, g.ox, g.oy, gap=.040 * u, ang=1.1, length=.12 * u, seed=77, keep=.55)):
        K.line(q, w * .26, ln, taper=(.35, .45), press=.3, seed=seed + 900 + k, tremor=.3, alpha=.5)
    # creases: finger joints (fewer as the hand closes: the skin folds in, out of sight), thumb, palm lines, wrist
    cr, palm_cr = [], []
    rc = np.random.default_rng(41)                                  # crease variety is fixed per hand (not per boil)
    for fi, nm in enumerate(E.FINGERS):
        L0 = BLD['seg'][nm][0]; fl = p[nm]; f1 = min(1, fl[1] / 45); f2 = min(1, fl[2] / 30)
        rings = [(nm + '1', -.006, (-40, 34), .46 + .10 * f1), (nm + '1', .020, (-22, 16), .26 * (1 - curl)),
                 (nm + '2', .002, (-30, 28), .38 + .06 * f2), (nm + '0', L0 * .30, (-44, 40), .40 * (1 - .4 * curl))]
        if nm in ('middle', 'ring'): rings.append((nm + '0', L0 * .35, (-18, 24), .22 * (1 - curl)))
        for k, (fr, s_, (a0, a1), wf) in enumerate(rings):
            a0 += rc.uniform(-8, 6); a1 += rc.uniform(-6, 8); tilt = rc.uniform(-.012, .012); bow = rc.uniform(-.008, .004); wv = rc.uniform(.85, 1.1)
            if wf < .08: continue
            ang = np.linspace(a0, a1, 15); x = np.linspace(-1, 1, 15)
            X, N, ok = h.ring(fr, s_ + tilt * x + bow * (1 - x * x), ang)
            st, qs = _curves(g, X[ok], N[ok], w, wf * wv, seed + 300 + fi * 40 + k * 7, taper=(.45, .45))
            cr += st
            if fr.endswith('0') and k == 3: palm_cr += qs
    for fr, s_, span, wf in (('thumb2', .004, 56, .46), ('thumb1', .03, 50, .40), ('thumb1', .06, 36, .26)):
        ang = np.linspace(-span, span, 15); X, N, ok = h.ring(fr, s_, ang)
        st, _ = _curves(g, X[ok], N[ok], w, wf, seed + 500 + len(cr)); cr += st
    for k, (pts, wf) in enumerate(PALM_LINES):
        q = E.resample(np.array(pts), .012); X, N, ok = h.on_volar(q)
        ok &= ~_lifted(np.linalg.norm(X - h.to_world(np.c_[q, np.zeros(len(q))]), axis=1), ok)   # a finger base curled over the
        st, qs = _curves(g, X, N, w, wf, seed + 600 + k * 13, taper=(.4, .5), tmin=.06, ok=ok); cr += st; palm_cr += qs   # line hides it
    for s_, span, wf in ((.035, 52, .40), (-.02, 40, .28)):                          # wrist creases
        ang = np.linspace(-span, span, 25); X, N, ok = h.ring('arm', s_, ang)
        st, _ = _curves(g, X[ok], N[ok], w, wf, seed + 700 + len(cr)); cr += st
    for q, wd, kw in cr: K.line(q, wd, ln, **kw)
    for k, (q, _) in enumerate(E.outlines(g, nails > .5, sig=1.0, min_hole=10 ** 9)):        # nail plates
        if len(q) > 12: K.line(q, w * .28, ln, closed=True, press=.3, seed=seed + 1200 + k, tremor=.2, alpha=.85)
    r = np.random.default_rng(seed + 3)                             # scar edges: one thin broken line in each band, round the arm
    for k, (y0, wd) in enumerate(SC_Y):
        ang = np.linspace(-175, 175, 140); X, N, ok = h.ring('arm', -(y0 + wd * .22), ang)
        vis, Q = g.visible(X, N); vis &= ok
        for a_, b_ in E.runs(vis, min_len=5):
            a = a_ + int(r.integers(0, 4))
            while a < b_ - 3:
                b = min(a + int(r.integers(6, 15)), b_)
                K.line(Q[a:b], w * .20, SCAR_EDGE, taper=(.35, .35), press=.4, seed=seed + 400 + k * 37 + a, tremor=.4, alpha=.75)
                a = b + int(r.integers(2, 6))
    K.draw()
    T_ = _Pass(C, arm.astype(f32))                                  # tattoo: a dark-red ink edge
    for k, (q, _) in enumerate(E.outlines(g, tat > .5, sig=1.0)):
        T_.line(q, w * .30, TAT_INK, closed=True, press=.5, seed=seed + 60 + k, tremor=.7, alpha=.95)
    T_.draw()
    # bracer: straps with a worn light edge, stitching along the rim, the buckle, rivets
    B_ = _Pass(C, cuff.astype(f32))
    so = E.outlines(g, strap > .5, sig=1.0)
    for k, (q, _) in enumerate(so): B_.line(q[::2] + [0, 2.2], w * .22, STRAP_LIT, taper=(.4, .4), press=.4, seed=seed + 95 + k, tremor=.4, alpha=.6)
    for k, (q, _) in enumerate(so): B_.line(q, w * .42, ln, closed=True, press=.3, seed=seed + 90 + k, tremor=.3)
    ang = np.linspace(-175, 175, 140); X, N, ok = h.ring('arm', -(CUFF_Y + .035), ang, lift=.004)
    vis, Q = g.visible(X, N, tol=.02); vis &= ok
    for k in range(0, len(Q) - 1, 2):
        if vis[k] and vis[k + 1]: B_.line(np.array([Q[k], Q[k] * .45 + Q[k + 1] * .55]), w * .30, '#c9a77c', taper=(.2, .2), press=.2, seed=k, tremor=.1, alpha=.9)
    _buckle(B_, g, h, w)
    B_.draw()
    # silhouette (bold, heavier on the shadow side, thinner in the sun) and the inner edges (lighter), drawn last
    M = _Pass(C)
    gap = cv2.dilate(cv2.distanceTransform((~m).astype(np.uint8), cv2.DIST_L2, 5), np.ones((13, 13), np.uint8))   # half-width of the
    for k, (q, hole) in enumerate(sil):                                                              # background near each point
        q = np.roll(q, -int(np.argmin(np.hypot(q[:, 0] - g.ox, q[:, 1] - (g.oy + g.h)))), 0)   # start at a fixed place: the line's
        lv, _ = E.sample(g, v, q, 0.); sv, _ = E.sample(g, vs, q, 0.)                          # jitter then stays put as it boils
        j_, i_, _ = g.at(q); gw = np.clip(gap[j_, i_] / (w * 1.1), .15, 1.)                      # slits between fingers: thin, never a pool
        press = (1.18 - .30 * np.clip(lv, 0, 1) - .75 * np.clip(sv - .05, 0, .8)) * (1 - .30 * _concave(q, hole))
        press = np.minimum(press, cv2.GaussianBlur(gw.reshape(-1, 1).astype(f32), (1, 0), 2).ravel() if len(gw) > 8 else gw)
        press = cv2.GaussianBlur(press.reshape(-1, 1).astype(f32), (1, 0), 5).ravel() if len(press) > 20 else press
        M.line(q, w * 1.05, ln, closed=True, press=.16, seed=seed + k, tremor=.25, wfun=_wfun(q, press))
    for k, (q, s_, kind) in enumerate(E.edges(g, d0=.02, d1=.08, sig=3., corner=15.)):          # occlusion edges and seams between parts that touch
        if len(q) < 4: continue
        lv, _ = E.sample(g, v, q, 0.); Lq = float(np.sum(np.hypot(*np.diff(q, axis=0).T)))
        press = (.35 + .65 * s_) * (1.05 - .25 * np.clip(lv, 0, 1)); tp = min(.3, w * 5 / max(Lq, 1))
        M.line(q, w * (.66 if kind == 'occ' else .46), ln, taper=(tp, tp), press=.2, seed=seed + 11 + k, tremor=.25, tmin=.1, wfun=_wfun(q, press))
    M.draw()
    # ---------------------------------------------------------------- out
    pf = palm_frame(h, cam)
    pts = {n: cam.px(h.to_world(h.J[n + '_tip'][0])) for n in E.FINGERS + ('thumb',)}
    pts['wrist'] = cam.px(h.to_world(np.zeros(3)))
    L = C.rgba()
    return dict(rgba=np.clip(L * 255 + .5, 0, 255).astype(np.uint8), ox=g.ox, oy=g.oy, palm=pf, S=S, creases=palm_cr, pts=pts)


def _cuff_pt(h, down, ang, lift=.0):
    X, N, ok = h.ring('arm', -np.asarray(down, float), np.asarray(ang, float)); return X + N * lift, N, ok


def _buckle(B_, g, h, w):
    """a steel buckle on the near strap, three rivets on the far one (on the bracer's ink pass)"""
    a0 = CPHI; ln = PAL['line']
    yl = (STRAPS[0][0] + STRAPS[0][1]) / 2
    ang = np.array([a0 - 7.5, a0 + 7.5, a0 + 7.5, a0 - 7.5, a0]); dn = np.array([yl - .072, yl - .072, yl + .072, yl + .072, yl])
    X, N, ok = _cuff_pt(h, dn, ang, .03)
    vis, Q = g.visible(X, N, tol=.08); Q = Q[:4]
    if ok.all() and vis[4]:
        inner = Q * .62 + Q.mean(0) * .38
        B_.fill(Q, STEEL); B_.fill(inner, STRAP_SH)
        B_.line(np.vstack([Q, Q[:1]]), w * .45, ln, taper=(0, 0), press=.2, seed=7, tremor=.2)
        B_.line(np.vstack([inner, inner[:1]]), w * .25, ln, taper=(0, 0), press=.2, seed=9, tremor=.2, alpha=.8)
        B_.line(np.array([Q[0] * .9 + Q[3] * .1, Q[0] * .1 + Q[3] * .9]), w * .35, STEEL_LIT, taper=(.3, .3), seed=8, alpha=.8)
    yl = (STRAPS[1][0] + STRAPS[1][1]) / 2; rr = w * 1.05
    for k, pp in enumerate((a0 - 17., a0, a0 + 17.)):
        X, N, ok = _cuff_pt(h, [yl], [pp], .02); vis, Q = g.visible(X, N, tol=.06)
        if not (ok.all() and vis.all()): continue
        c = Q[0]; a = np.linspace(0, 2 * math.pi, 18, endpoint=False); Ev = np.c_[c[0] + np.cos(a) * rr, c[1] + np.sin(a) * rr * .8]
        B_.fill(Ev, STEEL); B_.fill(Ev * .55 + (c + [rr * .2, rr * .2]) * .45, STEEL_SH)
        B_.line(np.vstack([Ev, Ev[:1]]), w * .3, ln, taper=(0, 0), press=0, seed=20 + k, tremor=0)


# ============================================================================================ the fur of the mantle
def mantle(seed=7):
    """the fur edge of his mantle entering at the bottom-right corner (layout px, premultiplied RGBA, sharp: defocus it in the shot).
    a dark mass of thin wavy tufts; the low sun behind lights a warm fringe along the outer hairs"""
    from motor.ink import Cel
    from motor.kit import spike
    C = Cel(); r = np.random.default_rng(seed)
    edge = lambda t: np.array([1590 + 350 * t + 22 * math.sin(t * 9), 1130 - 360 * max(t, 0.) ** .85 + 80 * min(t, 0.)])
    body = np.vstack([[edge(t) for t in np.linspace(0, 1, 30)], [(1960, 760), (1960, 1130), (1560, 1130)]])
    C.fill(body, '#1d1719')
    cols = ('#211a1c', '#2b2224', '#362b2b', '#433634', '#52433d')
    for layer in range(5):
        for i in range(90):
            t = r.uniform(-.1, 1.1); p = edge(t) + np.array([r.uniform(-10, 80), r.uniform(-10, 100)]) * (2.0 - layer * .45)
            nrm = np.array([-.58, -.81]) + r.normal(0, .38, 2); nrm /= np.hypot(*nrm); L = r.uniform(45, 115) * (.8 + .1 * layer)
            tip = p + nrm * L; side = np.array([-nrm[1], nrm[0]]); wd = L * r.uniform(.07, .13); bend = r.normal(0, .30)
            Sp = spike(p - side * wd, tip, p + side * wd, .10, bend)
            C.fill(Sp, cols[min(4, layer + int(r.integers(0, 2)))])
            lit = float(np.clip(.4 + .9 * (nrm @ np.array([.62, -.78])), 0, 1))
            n_ = len(Sp) // 2
            if layer >= 3 and lit > .25:
                C.line(Sp[n_ // 2: n_ + 1], 1.6 + 2.2 * lit, '#ffd09a', taper=(.8, .05), press=.4, seed=i, alpha=.30 + .60 * lit)
                C.line(Sp[n_: n_ + n_ // 2], 1.2 + 1.4 * lit, '#e8a874', taper=(.05, .8), press=.4, seed=i + 500, alpha=.25 + .45 * lit)
    return C.layer()
