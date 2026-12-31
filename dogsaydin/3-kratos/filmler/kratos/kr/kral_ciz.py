"""k13 barbarian king: the cel painter for his sculpted parts (kr/kral_sdf G-buffers).

Every material has flat tones: deep (hard shadow shape), base, a lit plane and a hot rim, for two lights that are cross-faded by the
shot: the dusk (low, behind him, screen right) and the god's fire (above right).  Lines: silhouette, overlaps, seams between pieces.
    sh = paint(g, MAT_OF, g1, lw, seed)  -> premultiplied RGBA float (g.h, g.w, 4) at (g.ox, g.oy)"""
import math
import numpy as np
import cv2
from motor import el3b as E, hizli
from motor.ink import Cel
from motor.paint import rgb

f32 = np.float32
unit = E.unit
INK = '#0c0709'
# directions TO the lights (x right, y up, z toward the camera)
DUSK_K, DUSK_R = unit(np.array([.80, -.18, .42])), unit(np.array([.62, -.22, -.76]))        # lit plane, rim (behind him)
GOD_K, GOD_R = unit(np.array([.62, .70, .34])), unit(np.array([.55, .62, -.56]))
AMB = unit(np.array([.35, .30, .88]))                                                    # where the hard shadow turns

#            deep       base       lit dusk   lit god    rim dusk   rim god
MATS = dict(
    skin=   ('#1c1113', '#3c2624', '#7a4834', '#a83822', '#ffc48c', '#ffb060'),
    skin2=  ('#170d10', '#2f1d1d', '#64392b', '#8e2e1e', '#ffc48c', '#ffb060'),
    face=   ('#2c1a19', '#5f3d33', '#a0674d', '#b84a2e', '#ffc890', '#ffb868'),
    face2=  ('#241516', '#4c2f29', '#8a5340', '#a23c28', '#ffc890', '#ffb868'),
    iron=   ('#100c0c', '#2b2321', '#6b5449', '#8a3426', '#ffd2a0', '#ffc070'),
    iron2=  ('#0c0909', '#1f1918', '#51403a', '#6e281e', '#ffc896', '#ffb060'),
    steel=  ('#181211', '#463a36', '#977a68', '#b04a30', '#ffe0b8', '#ffd890'),
    bronze= ('#1a0f0b', '#4c321e', '#9a6632', '#c0562a', '#ffdc9c', '#ffd080'),
    socket= ('#0d0608', '#150a0c', '#2a1512', '#3a100c', '#6a3a2a', '#8a3420'),
    hide=   ('#100a0a', '#24160f', '#4e3020', '#742818', '#f0a870', '#ff9a50'),
    wood=   ('#170d0a', '#3c2416', '#7a4c2a', '#9a3c1e', '#ffc88c', '#ffb868'),
    horn=   ('#1d1311', '#5e483c', '#b59070', '#b05a38', '#ffe0b4', '#ffd898'),
    eye=    ('#7a5a30', '#e8b860', '#ffe0a0', '#ffd080', '#fff0c0', '#fff0c0'),
    teeth=  ('#7a6450', '#b8a284', '#e6d0b0', '#eea878', '#ffe8c8', '#ffd8a0'),
    mouth=  ('#120406', '#1e0709', '#1e0709', '#2c0a0a', '#1e0709', '#2c0a0a'),
    hair=   ('#0c0709', '#1c1214', '#3e2822', '#60231a', '#e89a64', '#ff8a4a'))


def tones(mats, g1):
    """per material: deep, base, lit dusk, lit god, rim dusk, rim god as rows (n, 6, 3)"""
    return np.array([[rgb(c) for c in MATS[m]] for m in mats], f32)


def clean(F, m, area):
    """drop islands and pinholes of a 0..1 mask smaller than `area` px, keep its anti-aliased edge"""
    b = (F > .5) & m; out = F
    for inv in (False, True):
        x = (~b & m) if inv else b
        n, lab, st, _ = cv2.connectedComponentsWithStats(x.astype(np.uint8), connectivity=8)
        small = np.zeros(n, bool); small[1:] = st[1:, cv2.CC_STAT_AREA] < area
        s = small[lab]
        if s.any():
            s = cv2.dilate(s.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0; out = np.where(s, 1. if inv else 0., out)
    return out.astype(f32)


def blur_in(F, m, sig):
    mf = m.astype(f32); a = cv2.GaussianBlur(F * (mf[..., None] if F.ndim == 3 else mf), (0, 0), sig); b = np.maximum(cv2.GaussianBlur(mf, (0, 0), sig), 1e-4)
    return a / (b[..., None] if F.ndim == 3 else b)


def groups_blur(N, grp, m, sig):
    """smooth the normals inside each group only (crisp between pieces)"""
    out = N.copy()
    for q in np.unique(grp[m]):
        k = m & (grp == q); ys, xs = np.nonzero(k.any(1))[0], np.nonzero(k.any(0))[0]; p = int(3 * sig) + 2
        sl = (slice(max(0, ys[0] - p), ys[-1] + p + 1), slice(max(0, xs[0] - p), xs[-1] + p + 1)); kk = k[sl]
        out[sl][kk] = blur_in(N[sl], kk, sig)[kk]
    return out / np.maximum(np.linalg.norm(out, axis=-1, keepdims=True), 1e-6)


def seams(g, smooth_pairs, d0=.03, d1=.10, lab_lines=(), min_len=8, sig=1.6):
    """interior ink lines [(pts canvas px, strength per point, kind)]: 'occ' a piece in front of another, 'seam' two hard groups touching,
    'form' soft label borders listed in lab_lines (muscle against muscle)"""
    lab, t, grp = g.lab, g.t, g.grp; out = []; nl = int(lab.max()) + 2; LL = np.zeros((nl + 1, nl + 1), bool)
    for a, b in lab_lines:
        if a < nl and b < nl: LL[a, b] = LL[b, a] = True
    ng = int(grp.max()) + 2; SM = np.zeros((ng + 1, ng + 1), bool)
    for a, b in smooth_pairs:
        if a < ng and b < ng: SM[a, b] = SM[b, a] = True
    tp = np.pad(np.where(g.mask, t, np.inf), 2, constant_values=np.inf); lp = np.pad(lab, 2, constant_values=-1); gp = np.pad(grp, 2, constant_values=-1)
    key = np.where(g.mask, grp * 1000 + lab, -1)
    OFF = [(0, 1), (0, -1), (1, 0), (-1, 0), (0, 2), (0, -2), (2, 0), (-2, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)]
    for K in np.unique(key[key >= 0]):
        G0, L0 = divmod(int(K), 1000); cs, _ = cv2.findContours((key == K).astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
        for c in cs:
            if len(c) < min_len: continue
            c = c[:, 0, :]; x, y = c[:, 0] + 2, c[:, 1] + 2; t0 = tp[y, x]
            occ, seam, form = np.zeros(len(c)), np.zeros(len(c)), np.zeros(len(c)); bg = np.zeros(len(c), bool)
            for dy, dx in OFF:
                ln, tn, gn = lp[y + dy, x + dx], tp[y + dy, x + dx], gp[y + dy, x + dx]; oth = (ln != L0) | (gn != G0); on = oth & (ln >= 0)
                bg |= oth & (ln < 0); jump = np.where(on, np.where(np.isfinite(tn), tn, t0) - t0, 0.)
                occ = np.maximum(occ, np.clip((jump - d0) / (d1 - d0), 0, 1))
                near = on & (np.abs(jump) <= d0 * 2) & ((ln > L0) | (jump > 0))
                seam = np.maximum(seam, (near & (gn != G0) & ~SM[G0, gn]) * 1.); form = np.maximum(form, (near & LL[L0, ln]) * .8)
            s = np.maximum(np.maximum(occ, seam), form); s[bg & (occ < .5)] = 0
            if len(s) > 12:
                win = lambda q, op: op(np.stack([np.roll(q, k) for k in range(-4, 5)]), axis=0); on = win(win(s > .04, np.any), np.all); s = np.where(on & (s <= .04), .25, s)
            kind = np.where(occ >= np.maximum(seam, form), 0, np.where(seam >= form, 1, 2)); P = c.astype(float) + [g.ox + .5, g.oy + .5]
            for a, b in E.runs(s > .04, closed=True, min_len=min_len):
                Q, S_, kd = E.take(P, a, b), E.take(s, a, b), E.take(kind, a, b)
                out.append((E._smooth_open(Q, sig), S_, ('occ', 'seam', 'form')[int(np.bincount(kd, minlength=3).argmax())]))
    return out


def wfun(P, w):
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; s = d / max(d[-1], 1e-6); w = np.asarray(w, float)
    return lambda t: np.interp(t, s, w)


def paint(g, mats, g1, lw, smooth_pairs=(), lab_lines=(), seed=0, sig=2.0, tex=None, amt_rim=1., ink=INK, post=None, noink=(), rimw=1., dthr=.10, aothr=.115, kthr=(.66, .62)):
    """mats: list indexed by label -> material name.  g1 0 dusk .. 1 the god's fire.  tex(g, col, fields): draw surface texture before the
    ink; post(cel, g, fields): extra ink on top.  -> premultiplied RGBA over the G-buffer's box"""
    m = g.mask; lab = np.clip(g.lab, 0, len(mats) - 1); T = tones(mats, g1)
    V = -g.P.astype(f32); V[..., 2] += f32(g.cam.D); V /= np.linalg.norm(V, axis=-1, keepdims=True) + 1e-9
    N = groups_blur(g.N, g.grp, m, sig).astype(f32); d = lambda L: N @ L.astype(f32); nv = np.einsum('ijk,ijk->ij', N, V)
    ao = blur_in(g.ao, m, 1.6)
    deep = np.maximum(g.soft(dthr - d(AMB)), g.soft(ao - aothr))
    kd = clean(g.soft(d(DUSK_K) - kthr[0]) * g.soft(.085 - ao), m, 40 * lw); kg = clean(g.soft(d(GOD_K) - kthr[1]) * g.soft(.085 - ao), m, 40 * lw)
    rd = clean(g.soft(d(DUSK_R) - .10 / rimw) * g.soft(.46 - nv), m, 12 * lw); rg = clean(g.soft(d(GOD_R) - .10 / rimw) * g.soft(.50 - nv), m, 12 * lw)
    deep = clean(deep, m, 40 * lw)
    # the back light is a rim: on a flat face turned to it only the border stays hot, the rest is a lit plane
    key = np.where(m, g.grp * 64 + g.lab, -1); b = np.zeros(m.shape, np.uint8); b[1:-1, 1:-1] = ((key[1:-1, 1:-1] == key[1:-1, 2:]) & (key[1:-1, 1:-1] == key[2:, 1:-1]) & m[1:-1, 1:-1])
    dt = cv2.distanceTransform(b, cv2.DIST_L2, 3); nr = np.clip(rimw * 3.4 * lw - dt + .5, 0, 1).astype(f32)
    kd = np.maximum(kd, rd * (1 - nr)); kg = np.maximum(kg, rg * (1 - nr)); rd = rd * nr; rg = rg * nr
    col = T[:, 1][lab].copy()
    def mix(c, a, lab=None): hizli.karistir(col, c, a, lab)
    F = dict(deep=deep, kd=kd, kg=kg, rd=rd, rg=rg, N=N, nv=nv, ao=ao, T=T, lab=lab, mix=mix, g1=g1)
    if tex is not None: tex(g, col, F)
    mix(T[:, 2], kd * (1 - .93 * g1), lab); mix(T[:, 3], kg * g1, lab)
    mix(T[:, 0], deep * (1 - .55 * np.maximum(kd * (1 - g1), kg * g1)), lab)
    mix(T[:, 4], rd * amt_rim * max(0., 1 - 1.25 * g1), lab); mix(T[:, 5], rg * amt_rim * g1, lab)
    mf = m.astype(f32); sil = E.outlines(g, sig=1.2, min_hole=40); Sh = E.Sheet(g.w, g.h, g.ox, g.oy); cov = Sh.poly_cov([q for q, _ in sil], True)
    ext = cv2.dilate(mf, np.ones((5, 5), np.uint8))
    colx = np.where(m[..., None], col, cv2.GaussianBlur(col * mf[..., None], (0, 0), 1.5) / np.maximum(cv2.GaussianBlur(mf, (0, 0), 1.5), 1e-3)[..., None])
    a = (cov * ext)[..., None]; out = np.concatenate([colx * a, a], -1).astype(f32)
    C = Cel(g.w, g.h, g.ox, g.oy, ss=2)
    if post is not None: post(C, g, F)
    for k, (q, s_, kind) in enumerate(seams(g, smooth_pairs, lab_lines=lab_lines)):
        if len(q) < 5: continue
        Lq = float(np.sum(np.hypot(*np.diff(q, axis=0).T))); tp = min(.35, 6 * lw / max(Lq, 1)); w = dict(occ=.80, seam=.62, form=.55)[kind]
        C.line(q, lw * w, ink, taper=(tp, tp) if kind != 'form' else (.4, .5), press=.2, seed=seed + 11 + int(q[0, 0]) % 7, tremor=.2, tmin=.12, wfun=wfun(q, .4 + .6 * s_), alpha=1. if kind != 'form' else .85)
    F['cel'] = C
    lit = np.maximum(rd * (1 - g1), rg * g1)
    for k, (q, hole) in enumerate(sil):
        q = np.roll(q, -int(np.argmin(q[:, 0] - q[:, 1])), 0); lv, _ = E.sample(g, cv2.GaussianBlur(lit, (0, 0), 2.), q, 0.)
        pr = cv2.GaussianBlur((1. - .72 * np.clip(lv * 1.6, 0, 1)).reshape(-1, 1).astype(f32), (1, 0), 6).ravel() if len(q) > 24 else np.ones(len(q))
        C.line(q, lw, ink, closed=True, press=.14, seed=seed + k, tremor=.2, wfun=wfun(q, pr))
    I = C.rgba(); return out * (1 - I[..., 3:4]) + I


# ------------------------------------------------------------------ worn iron, cut into flat patches (noise tied to the object's own axes)
_TX = {}


def _noise():
    if 'n' not in _TX:
        from motor.paint import fbm
        n = fbm(512, 512, (70, 26, 9), (1, .6, .35), 31); m = cv2.flip(n, 1); n = np.vstack([np.hstack([n, m]), cv2.flip(np.hstack([n, m]), 0)])          # mirrored: tiles without a seam
        _TX['n'] = ((n - n.mean()) / (n.std() + 1e-6)).astype(f32)
    return _TX['n']


def grain(u, v, k=150.):
    """the noise plate at object coordinates (units), about +-1"""
    return cv2.remap(_noise(), np.mod(np.asarray(u, f32) * k + 341., 1023.).astype(f32), np.mod(np.asarray(v, f32) * k + 127., 1023.).astype(f32), cv2.INTER_LINEAR)


def wear(g, col, F, labs, u, v, border=None, amt=1.):
    """worn iron on the pieces `labs`: darker rust-brown patches, lighter rubbed ones, and rubbed borders where border (units from the edge) is small"""
    m = (np.isin(g.lab, labs) & g.mask).astype(f32); n = grain(u, v); n2 = grain(v + 1.7, u + .6, 260.); so = lambda q: np.clip(q / .10 + .5, 0, 1).astype(f32)
    g1 = F['g1']; lt = rgb('#5d4d44') * (1 - g1) + rgb('#6a3c30') * g1; F['mix'](rgb('#1c1210'), so(n - 1.15) * m * .50 * amt); F['mix'](lt, so(-n - 1.25) * m * .38 * amt)
    if border is not None: F['mix'](rgb('#8a7060') * (1 - g1) + rgb('#a0583e') * g1, np.clip((.030 + .024 * n2 - border) / .012 + .5, 0, 1).astype(f32) * m * .8 * amt)
