"""k1 set: night colonnade of a war-god temple.  A tiny analytic ray-caster lays out the hall (metres, +X right, +Y forward, +Z up)
and lights a guide picture (moon through the open left colonnade, two braziers, polished floor); motor.paint.repaint turns it into a gouache
plate; architecture gets its own ink cel.  Everything is built once in setup and cached (cache/k1_*.npy)."""
import math
import numpy as np, cv2
from motor import W, H, hizli
from motor.paint import rgb, f32, smooth, fbm, ramp, repaint, mottle, flat_dabs
from motor.ink import Cel, spl
from motor.kit import outline
from motor.comp import blur
from .set_kit import M, PW, PH

EYE = np.array([.6, 0., 1.6]); FOC = 1100.; CX, CY = 860. + M, 520. + M
XL, XR, XWALL, YBACK, CZ = -3.0, 3.0, 6.2, 22.5, 9.4
COLY = [4.6 + 3.3 * j for j in range(6)]; COLYR = [6.25 + 3.3 * j for j in range(5)]; RC = .42; ZC0, ZC1 = .32, 7.62
DOOR = (6.0, 8.4, 4.3); XROOM = 9.6                                                # doorway in the right wall behind the near brazier
NEAR_BR = np.array([2.95, 3.5, 1.65]); FAR_BR = np.array([1.55, 19.3, 1.75])      # flame centres
DMOON = np.array([.62, -.30, -.72]); DMOON = DMOON / np.linalg.norm(DMOON); LMOON = -DMOON
MOONC, FIREC, FARC, AMB = rgb('#5a72b0'), rgb('#ff9d3a'), rgb('#ff8a30'), rgb('#1c1724')


def proj(P):
    """world -> plate px"""
    P = np.asarray(P, float); d = P - EYE
    return np.stack([CX + FOC * d[..., 0] / d[..., 1], CY - FOC * d[..., 2] / d[..., 1]], -1)


def rays(h=PH, w=PW, q=1):
    y, x = np.mgrid[0:h, 0:w].astype(np.float64) * q + (q - 1) * .5
    D = np.stack([(x - CX) / FOC, np.ones_like(x), -(y - CY) / FOC], -1)
    return D.reshape(-1, 3)


# ------------------------------------------------------------------ primitives
def prims():
    P = []
    P.append(('pz', 0., (-3.75, XROOM, -6, YBACK), 1, (0, 0, 1)))                 # floor
    P.append(('pz', -1.3, (-60, -3.75, -60, 200), 80, (0, 0, 1)))                # ground outside
    P.append(('pz', CZ, (-3.6, XROOM, -6, YBACK), 2, (0, 0, -1)))                 # ceiling
    y0, y1, zd = DOOR
    P.append(('box', (XWALL, -6, 0, XWALL + .5, y0, CZ), 3)); P.append(('box', (XWALL, y1, 0, XWALL + .5, YBACK, CZ), 3)); P.append(('box', (XWALL, y0, zd, XWALL + .5, y1, CZ), 3))
    P.append(('px', XROOM, (-6, YBACK, 0, CZ), 90, (-1, 0, 0)))                   # inner room, dark
    P.append(('py', YBACK, (-3.75, XROOM, 0, CZ), 4, (0, -1, 0)))                 # back wall
    for i, xa in enumerate((XL, XR)):
        P.append(('box', (xa - .62, -6, 8.05, xa + .62, YBACK, CZ), 5 + i))           # architraves
        for j, yc in enumerate(COLY if xa == XL else COLYR):
            if xa == XR and yc > 20: continue
            P.append(('cyl', (xa, yc, RC, ZC0, ZC1), 10 + 10 * i + j))
            P.append(('cyl', (xa, yc, RC * 1.33, ZC1, 7.86), 30 + 10 * i + j))
            P.append(('box', (xa - .62, yc - .62, 7.86, xa + .62, yc + .62, 8.05), 30 + 10 * i + j))
            P.append(('box', (xa - .5, yc - .5, 0., xa + .5, yc + .5, ZC0), 50 + 10 * i + j))
    P.append(('box', (-.85, 19.9, 0., 1.05, 20.9, 1.15), 70)); P.append(('box', (-1.0, 19.8, 1.15, 1.2, 21.0, 1.30), 70))
    P.append(('box', (-1.35, 19.4, 0., 1.55, 21.3, .22), 71))
    return P


def trace(O, D, P=None, skip=()):
    """nearest hit.  O (3,) or (N,3), D (N,3) -> t (N,), id (N,), normal (N,3)"""
    P = P or prims(); N = D.shape[0]; O = np.broadcast_to(np.asarray(O, float), (N, 3))
    T = np.full(N, np.inf); I = np.zeros(N, np.int32); Nn = np.zeros((N, 3))
    with np.errstate(divide='ignore', invalid='ignore'):
        for p in P:
            k = p[0]; pid = p[-2] if k in ('pz', 'px', 'py') else p[-1]
            if pid in skip: continue
            if k in ('pz', 'px', 'py'):
                a = {'pz': 2, 'px': 0, 'py': 1}[k]; c = p[1]; b = p[2]; t = (c - O[:, a]) / D[:, a]
                Q = O + D * t[:, None]; o = [i for i in range(3) if i != a]
                ok = (t > 1e-4) & (Q[:, o[0]] >= b[0]) & (Q[:, o[0]] <= b[1]) & (Q[:, o[1]] >= b[2]) & (Q[:, o[1]] <= b[3]); nn = np.array(p[4], float)
                m = ok & (t < T); T[m] = t[m]; I[m] = pid; Nn[m] = nn
            elif k == 'cyl':
                cx, cy, r, z0, z1 = p[1]; ox = O[:, 0] - cx; oy = O[:, 1] - cy; a = D[:, 0] ** 2 + D[:, 1] ** 2; b = 2 * (ox * D[:, 0] + oy * D[:, 1]); c = ox * ox + oy * oy - r * r
                disc = b * b - 4 * a * c; t = (-b - np.sqrt(np.maximum(disc, 0))) / (2 * a); z = O[:, 2] + t * D[:, 2]
                ok = (disc > 0) & (t > 1e-4) & (z >= z0) & (z <= z1); m = ok & (t < T)
                if m.any():
                    Q = O[m] + D[m] * t[m, None]; nn = np.c_[(Q[:, 0] - cx) / r, (Q[:, 1] - cy) / r, np.zeros(m.sum())]
                    T[m] = t[m]; I[m] = pid; Nn[m] = nn
            elif k == 'box':
                lo = np.array(p[1][:3]); hi = np.array(p[1][3:]); t0 = (lo - O) / D; t1 = (hi - O) / D
                tn = np.minimum(t0, t1); tf = np.maximum(t0, t1); te = tn.max(1); tx = tf.min(1); ax = tn.argmax(1)
                ok = (te <= tx) & (te > 1e-4); m = ok & (te < T)
                if m.any():
                    nn = np.zeros((m.sum(), 3)); a_ = ax[m]; nn[np.arange(len(a_)), a_] = -np.sign(D[m, a_])
                    T[m] = te[m]; I[m] = pid; Nn[m] = nn
    return T, I, Nn


def moon_vis(S):
    """moonlight visibility of world points S (N,3): only the open left colonnade lets it in (columns, capitals, entablature block)."""
    S = np.asarray(S, float); out = np.ones(len(S))
    inside = S[:, 0] > XL - .62
    t = (S[:, 0] - XL) / -LMOON[0]; C = S + LMOON * t[:, None]
    blocked = inside & (C[:, 2] > ZC1 - .05)
    dxy = LMOON[:2] / np.linalg.norm(LMOON[:2])
    for yc in COLY:
        v = np.c_[XL - S[:, 0], yc - S[:, 1]]; d = np.abs(v[:, 0] * dxy[1] - v[:, 1] * dxy[0]); ahead = (v @ dxy) > 0
        blocked |= inside & ahead & (d < RC * 1.02) & (C[:, 2] > -.2)
    # the right row shades the right wall behind it
    for yc in COLYR[:-1]:
        v = np.c_[XR - S[:, 0], yc - S[:, 1]]; d = np.abs(v[:, 0] * dxy[1] - v[:, 1] * dxy[0]); ahead = (v @ dxy) > 0
        tz = S[:, 2] + LMOON[2] * ((v @ dxy) / np.hypot(*LMOON[:2]))
        blocked |= (S[:, 0] > XR + .4) & ahead & (d < RC) & (tz < ZC1)
    out[blocked] = 0.
    return out


def sky(D):
    """outside the colonnade: moonlit night, far hills, mist low.  D (N,3) -> rgb (N,3)"""
    Dn = D / np.linalg.norm(D, axis=1, keepdims=True); el = np.arcsin(np.clip(Dn[:, 2], -1, 1)); az = np.arctan2(Dn[:, 0], Dn[:, 1])
    g = ramp(np.clip(el / .7, 0, 1), [(0, '#29314c'), (.15, '#1f2640'), (.5, '#14182a'), (1, '#0d0c16')])
    cm = np.clip(Dn @ LMOON, -1, 1); g = g + (np.exp(-(1 - cm) * 7.) * .22)[:, None] * MOONC
    hill = .035 + .022 * np.sin(az * 9.0 + 1.3) + .012 * np.sin(az * 23. + .4) + .008 * np.sin(az * 51.)
    hm = smooth(hill + .004, hill - .004, el)[:, None]; g = g * (1 - hm) + hm * ramp(np.clip(-el / .2, 0, 1), [(0, '#1a2034'), (1, '#0e101a')])
    mist = np.exp(-((el - .01) / .05) ** 2)[:, None] * .45; g = g * (1 - mist) + mist * rgb('#323c5c')
    return g


def fire(Q, Nn, L, col, pw, d0):
    v = L - Q; d = np.linalg.norm(v, axis=1); l = v / d[:, None]; nd = (Nn * l).sum(1)
    cel = smooth(-.05, .25, nd) * .8 + .2 * np.clip(nd, 0, 1)
    return (pw / (1 + (d / d0) ** 2) * cel)[:, None] * col, d


def albedo(I, Q, seed=0):
    """material colour per hit"""
    n = len(I); A = np.zeros((n, 3)); x, y, z = Q[:, 0], Q[:, 1], Q[:, 2]
    st = rgb('#8d8078'); A[:] = st
    m = I == 1
    if m.any():                                                               # marble tiles: two stones, veins, slight per-tile tone
        u, v = x[m] / 1.1, y[m] / 1.1; iu, iv = np.floor(u), np.floor(v); chk = ((iu + iv) % 2 == 0)
        h = np.sin(iu * 12.9898 + iv * 78.233) * 43758.5453; h = h - np.floor(h)
        a = np.where(chk[:, None], rgb('#5e5452'), rgb('#4e4444')) * (.92 + .14 * h)[:, None]
        vein = np.abs(np.sin(u * 3.1 + 2.4 * np.sin(v * 1.7 + u * .6) + h * 6)) ** 18 * .25; A[m] = a * (1 + vein[:, None])
    m = (I == 3) | (I == 4)
    if m.any():                                                               # walls: dado, plain plaster, meander frieze, dark top
        zz = z[m]; s = np.where(I[m] == 3, y[m], x[m]); a = np.tile(rgb('#7c6a5e'), (m.sum(), 1))
        a[zz < 1.0] = rgb('#4b3530'); fr = (zz > 5.5) & (zz < 6.5); a[fr] = rgb('#7a2c1c')
        uu = (s % .5) / .5; vv = (zz - 5.5) / 1.0; key = ((uu > .15) & (uu < .3) & (vv > .2) & (vv < .8)) | ((vv > .2) & (vv < .32) & (uu > .15) & (uu < .85)) | ((uu > .7) & (uu < .85) & (vv > .32) & (vv < .62)) | ((vv > .5) & (vv < .62) & (uu > .45) & (uu < .85)) | ((uu > .45) & (uu < .58) & (vv > .42) & (vv < .62))
        sel = fr & key; a[sel] = rgb('#c79a5e'); a[(zz > 6.5)] = rgb('#4e4038'); A[m] = a
    m = I == 2
    if m.any():                                                               # coffered ceiling
        u, v = (x[m] - XL) / 1.6, y[m] / 1.6; fu, fv = u - np.floor(u), v - np.floor(v); beam = (fu < .16) | (fv < .16)
        A[m] = np.where(beam[:, None], rgb('#5a4436'), rgb('#2c2030'))
    m = (I == 5) | (I == 6)
    if m.any():
        zz = z[m]; a = np.tile(rgb('#8a7c72'), (m.sum(), 1)); a[(zz > 8.55) & (zz < 8.75)] = rgb('#6a5a52'); a[(zz > 9.0)] = rgb('#7a2c1c'); A[m] = a
    m = (I == 70) | (I == 71); A[m] = rgb('#3a2c2c')
    m = I == 80; A[m] = rgb('#2a2c36')
    m = I == 90; A[m] = rgb('#2a1e1c')
    return A


def shade(O, D, P, depth_haze=True):
    """-> colour (N,3), id, t, hit point, normal"""
    T, I, Nn = trace(O, D, P); hit = np.isfinite(T); Tq = np.where(hit, T, 0.); Q = O + D * Tq[:, None]
    col = np.zeros((len(D), 3)); s = ~hit; col[s] = sky(D[s])
    h = hit
    if h.any():
        A = albedo(I[h], Q[h]); nn = Nn[h]; q = Q[h]
        mv = moon_vis(q + nn * 1e-3); nd = (nn * LMOON).sum(1); mcel = smooth(-.02, .18, nd) * .85 + .15 * np.clip(nd, 0, 1)
        L = AMB * (.50 + .25 * np.clip(nn[:, 2], 0, 1))[:, None] + (mv * mcel)[:, None] * MOONC * .80
        f1, d1 = fire(q, nn, NEAR_BR, FIREC, 2.1, 1.1); f2, d2 = fire(q, nn, FAR_BR, FARC, 1.4, 1.1)
        L = L + f1 + f2
        c = A * L
        if depth_haze:
            k = 1 - np.exp(-np.maximum(T[h] - 8, 0) / 40.); hz = ramp(np.clip(q[:, 2] / 9, 0, 1), [(0, '#2a2232'), (1, '#16121c')])
            c = c * (1 - k[:, None]) + hz * k[:, None]
        col[h] = c
    return col, I, T, Q, Nn


def guide():
    """lit guide picture of the hall at plate size + label map + depth (for repaint and haze)"""
    P = prims(); D = rays(); col, I, T, Q, Nn = shade(EYE, D, P)
    # polished floor: reflected ray, a quarter strength, Fresnel up toward grazing
    fl = I == 1
    if fl.any():
        Dr = D[fl].copy(); Dr[:, 2] *= -1; c2, I2, T2, _, _ = shade(Q[fl] + [0, 0, 1e-3], Dr, P, False)
        c2[I2 == 0] *= 2.1                                                              # the moonlit openings mirror on the polish
        gz = np.clip(-D[fl, 2] / np.linalg.norm(D[fl], axis=1), 0, 1); fr = .12 + .26 * (1 - gz) ** 3
        col[fl] = col[fl] * (1 - fr[:, None] * .5) + c2 * fr[:, None]
    img = col.reshape(PH, PW, 3).astype(f32); lab = I.reshape(PH, PW); dep = np.where(np.isfinite(T), T, 400.).reshape(PH, PW).astype(f32)
    # floor reflection is slightly rough: blur the floor area vertically
    fm = (lab == 1).astype(f32)[..., None]; bl = cv2.GaussianBlur(img, (0, 0), sigmaX=.8, sigmaY=2.5); img = img * (1 - fm) + bl * fm
    return img, lab, dep


def beams():
    """moon shafts through the gaps of the open left colonnade, drawn as comp.shaft quads from the 3-D gap geometry, fading to the floor.
    -> (PH, PW) float mask, soft streaks along each beam"""
    from motor.comp import shaft
    out = np.zeros((PH, PW), f32)
    for j in range(len(COLY) - 1):
        ya, yb = COLY[j] + RC * 1.1, COLY[j + 1] - RC * 1.1
        if ya < 5.5: continue
        A = np.array([XL, ya, 7.5]); B = np.array([XL, yb, 7.5]); tf = 7.5 / -DMOON[2]
        q = proj(np.array([A, B, B + DMOON * tf, A + DMOON * tf]))
        m = shaft(PH, PW, q, soft_px=6 + 2 * j, seed=11 + j, streak=.55)
        v = np.clip((np.mgrid[0:PH, 0:PW][0] - q[:2, 1].mean()) / max(1., q[2:, 1].mean() - q[:2, 1].mean()), 0, 1)
        out += m * (1 - .75 * v) * (.55 + .45 * (j % 2)) * (1 - .1 * j)
    return np.clip(out, 0, 1.5)


def plate():
    """gouache plate (PH, PW, 3) + label (int) + depth: the clean cel-lit guide with a light paint skin (small labelled strokes, half strength),
    pigment mottling and flat dabs.  Edges stay where the ink will be."""
    img, lab, dep = guide()
    n = fbm(PH, PW, (140, 50, 18), (1, .6, .35), 31); img = img * (1 + .04 * n[..., None])
    rp = repaint(np.clip(img, 0, 1.5), (6, 3), seed=7, lab=lab.astype(np.int32), density=1.0, jit=(.004, .012, .014), op=.85, dry=.10, aspect=3.5)
    big = np.isin(lab, (0, 2, 3, 4, 80, 90)) | (lab == 1)                         # sky, ceiling, walls, floor take more paint
    k = np.where(big, .75, .45)[..., None].astype(f32); out = img * (1 - k) + rp * k
    out = mottle(np.clip(out, 0, 1.2), .03, 12); out = flat_dabs(out, 70, 5, .03)
    return out, lab, dep


def ink(lab, dep):
    """ink cel for the architecture (premult RGBA at plate size): column edges, flutes, capitals, plinths, entablature, tile lines, altar, frieze"""
    C = Cel(PW, PH); r = np.random.default_rng(3)
    def col_of(d): t = np.clip((d - 4) / 22, 0, 1); return (1 - t) * rgb('#0e0b10') + t * rgb('#221c28'), 1 - .35 * t
    for i, xa in enumerate((XL, XR)):
        for j, yc in enumerate(COLY if xa == XL else COLYR):
            if xa == XR and yc > 20: continue
            d = yc - EYE[1]; c, a = col_of(d); k = 1100. / d; lw = max(1.1, 3.2 * k / 240)
            for sg in (-1, 1):                                        # silhouette edges
                th = math.atan2(xa - EYE[0], yc - EYE[1]); ex = np.array([math.cos(th), -math.sin(th)]) * RC * sg
                p0 = proj((xa + ex[0], yc + ex[1], ZC0)); p1 = proj((xa + ex[0], yc + ex[1], ZC1))
                C.line(np.array([p0, (p0 + p1) / 2 + [r.normal(0, .4), 0], p1]), lw * 1.5, c, taper=(.04, .08), seed=i * 40 + j * 2 + sg, alpha=a)
            for fl in range(-3, 4):                                   # flutes, the near side only
                ang = fl / 4.2; dx = math.sin(ang) * RC; dy = -math.cos(ang) * RC
                p0 = proj((xa + dx, yc + dy, ZC0 + .1)); p1 = proj((xa + dx, yc + dy, ZC1 - .08))
                C.line(np.array([p0, p1]), lw * .5, c, taper=(.2, .3), seed=i * 99 + j * 7 + fl, alpha=a * (.55 if xa < 0 else .38))
            if xa < 0:                                                # moon rim: the edge of each left column against its opening
                th = math.atan2(xa - EYE[0], yc - EYE[1]); ex = np.array([math.cos(th), -math.sin(th)]) * RC * .93
                p0 = proj((xa - ex[0], yc - ex[1], ZC0 + .05)); p1 = proj((xa - ex[0], yc - ex[1], ZC1 - .02)); t_ = np.clip((d - 4) / 22, 0, 1)
                C.line(np.array([p0, (p0 + p1) / 2, p1]) + [lw * .9, 0], lw * 1.3, '#9fb2e6', taper=(.3, .15), seed=i * 7 + j + 1000, alpha=.62 * (1 - .6 * t_))
                q0 = proj((xa - .5, yc - .5, ZC0)); q1 = proj((xa - .5, yc + .5, ZC0))
                C.line(np.array([q0, q1]), lw * .9, '#8ea2d8', taper=(.2, .2), seed=i * 7 + j + 1100, alpha=.45 * (1 - .6 * t_))
            for z0, hw in ((ZC1, RC), (7.86, RC * 1.33)):            # capital rings
                q = np.array([proj((xa + math.sin(u) * hw, yc - math.cos(u) * hw, z0)) for u in np.linspace(-1.5, 1.5, 15)])
                C.line(q, lw, c, taper=(.1, .1), seed=j + 300 + i * 9, alpha=a)
            for (zb, ha) in ((7.86, .62), (8.05, .62), (0., .5), (ZC0, .5)):   # abacus / plinth fronts
                C.line(np.array([proj((xa - ha, yc - ha, zb)), proj((xa + ha, yc - ha, zb))]), lw * 1.1, c, taper=(.05, .05), seed=j + 400 + i * 13 + int(zb * 10), alpha=a)
            for sx in (-1, 1):
                for (za, zb, ha) in ((7.86, 8.05, .62), (0., ZC0, .5)):
                    C.line(np.array([proj((xa + sx * ha, yc - ha, za)), proj((xa + sx * ha, yc - ha, zb))]), lw * .9, c, taper=(.05, .05), seed=j + 500 + i, alpha=a)
        for zb in (8.05, 8.55, 8.75, 9.0):                             # entablature bands, long receding lines
            xe = xa + (.62 if xa < 0 else -.62)
            Pp = np.array([proj((xe, y, zb)) for y in np.linspace(3.0, YBACK, 12)])
            C.line(Pp, 2.2 if zb == 8.05 else 1.3, '#120e14', taper=(.02, .3), seed=600 + int(zb * 10) + i, alpha=.9)
    for xx in np.arange(-3.3, XWALL, 1.1):                              # tile joints receding
        Pp = np.array([proj((xx, y, 0)) for y in np.linspace(2.0, 19.3, 10)])
        C.line(Pp, 1.1, '#120e14', taper=(.0, .6), seed=int(xx * 10) + 700, alpha=.30)
    for yy in np.arange(2.2, 19.3, 1.1):
        d = yy; C.line(np.array([proj((-3.75, yy, 0)), proj((XWALL, yy, 0))]), max(.5, 1.0 * 3 / d), '#120e14', taper=(.0, .0), seed=int(yy * 10) + 800, alpha=.35 * min(1, 6 / d))
    # altar edges
    for (x0, y0, z0, x1, y1, z1) in ((-.85, 19.9, 0., 1.05, 20.9, 1.15), (-1.0, 19.8, 1.15, 1.2, 21.0, 1.30), (-1.35, 19.4, 0., 1.55, 21.3, .22)):
        q = np.array([proj((x0, y0, z0)), proj((x0, y0, z1)), proj((x1, y0, z1)), proj((x1, y0, z0))]); C.line(np.vstack([q, q[:1]]), 1.3, '#120d10', taper=(.0, .0), seed=901, alpha=.8)
    # wall: dado and frieze lines on the right wall / back wall
    y0, y1, zd = DOOR
    for zb in (1.0, 5.5, 6.5):
        for a_, b_ in ((2, y0), (y1, YBACK)):
            if zb > zd or True: C.line(np.array([proj((XWALL, y, zb)) for y in np.linspace(a_ if zb < zd else 2, b_ if zb < zd else YBACK, 8)]), 1.5, '#120e14', taper=(0, .1), seed=950 + int(zb) + int(a_), alpha=.8)
        C.line(np.array([proj((x, YBACK, zb)) for x in (XL, XWALL)]), 1.1, '#120e14', taper=(0, 0), seed=960 + int(zb), alpha=.7)
    door = np.array([proj((XWALL, y0, 0)), proj((XWALL, y0, zd)), proj((XWALL, y1, zd)), proj((XWALL, y1, 0))])
    C.line(door, 2.6, '#0e0b10', taper=(0, 0), seed=970, alpha=.95)
    C.line(np.array([proj((XWALL + .5, y1, 0)), proj((XWALL + .5, y1, zd)), proj((XWALL, y1, zd))]), 1.6, '#0e0b10', taper=(0, 0), seed=971, alpha=.9)
    for xa in (XL, XR):                                                                # architrave underside edges
        for xe in (xa - .62, xa + .62): C.line(np.array([proj((xe, y, 8.05)) for y in np.linspace(3.0, YBACK, 12)]), 1.4, '#120e14', taper=(.02, .3), seed=980 + int(xe * 10), alpha=.75)
    C.line(np.array([proj((XL, YBACK, 0)), proj((XL, YBACK, CZ))]), 1.4, '#120e14', taper=(0, 0), seed=990, alpha=.7)
    return C.layer(PH, PW)


# ------------------------------------------------------------------ props (cels in plate px)
BRONZE = dict(base='#6a4422', dark='#2c1a10', lite='#c98a42', hot='#ffd590', ink='#1b0d10', coal='#5c0c0a', ember='#ff7a2a')


def bowl_geo(B, R, zr, dep=.30):
    """front rim half, back rim half and silhouette of a bronze bowl centred (B[0], B[1]) with rim height zr (world), plate px"""
    a = np.linspace(0, 2 * math.pi, 64, endpoint=False)
    rimp = proj(np.c_[B[0] + R * np.cos(a), B[1] + R * np.sin(a), np.full_like(a, zr)])
    zs = zr - dep * np.sin(np.linspace(0, math.pi / 2, 9)); rs = R * np.cos(np.linspace(0, math.pi / 2, 9)) * .92 + R * .08
    side_l = proj(np.c_[B[0] - rs, np.full_like(rs, B[1]), zs]); side_r = proj(np.c_[B[0] + rs, np.full_like(rs, B[1]), zs])
    front = proj(np.c_[B[0] + rs * 0, B[1] - rs, zs])
    bot = proj((B[0], B[1], zr - dep)); lip_l = rimp[32]; lip_r = rimp[0]
    sil = np.vstack([[lip_l], side_l[1:], [bot], side_r[1:][::-1], [lip_r]])
    sil = spl(np.vstack([lip_l, side_l[4], bot, side_r[4], lip_r]), False, n=10)
    fr = np.vstack([rimp[32:], rimp[:1]])                                             # front half (toward the camera, a in [pi, 2pi])
    return dict(rim=rimp, front=fr, sil=np.vstack([sil, fr[::-1]]), bot=bot)


def brazier(C, pos, R=.42, zr=1.15, lw=2.2, legs=True, seed=0, part='body'):
    """a bronze tripod brazier drawn into Cel C (plate px).  part='body': three splayed legs with paw feet, a ring, a deep bowl with a hard lit
    plane, engraved bands, the glowing inside and the coal mound.  part='lip': only the thick front lip (composited OVER the flames)."""
    P = BRONZE; B = np.asarray(pos, float); g = bowl_geo(B, R, zr, .30); s = 1100. / (B[1] - EYE[1])
    def lipring(a0, a1, n=33):
        a = np.linspace(a0, a1, n)
        out = proj(np.c_[B[0] + R * 1.04 * np.cos(a), B[1] + R * 1.04 * np.sin(a), np.full(n, zr)]); inn = proj(np.c_[B[0] + R * .95 * np.cos(a), B[1] + R * .95 * np.sin(a), np.full(n, zr)])
        face = proj(np.c_[B[0] + R * 1.04 * np.cos(a), B[1] + R * 1.04 * np.sin(a), np.full(n, zr - .05)])
        return out, inn, face
    if part == 'lip':                                                                  # front half of the rim: top of the ring + its outer face
        out, inn, face = lipring(math.pi, 2 * math.pi)
        fc = np.vstack([out, face[::-1]]); C.fill(fc, P['dark']); C.line(face, lw * .8, P['ink'], taper=(.1, .1), seed=seed + 44, alpha=.9)
        top = np.vstack([out, inn[::-1]]); C.fill(top, P['base'])
        C.line(inn, lw * 1.1, P['hot'], taper=(.2, .2), seed=seed + 41)
        outline(C, np.vstack([top[:len(out)], face[::-1]]), lw * 1.0, P['ink'], seed + 42)
        return dict(base=g['front'])
    if legs:
        for k, a in enumerate((math.pi * .5 + .55, math.pi * .5 - .55, -math.pi * .5)):     # back-right, back-left, front
            top = (B[0] + R * .62 * math.cos(a), B[1] + R * .62 * math.sin(a), zr - .12); foot = (B[0] + R * .95 * math.cos(a), B[1] + R * .95 * math.sin(a), 0.)
            kn = (B[0] + R * .66 * math.cos(a), B[1] + R * .66 * math.sin(a), zr * .45)
            q = proj(np.array([top, kn, foot])); sk = 1100. / (B[1] + R * math.sin(a) - EYE[1]); w0 = .075 * sk; w1 = .055 * sk
            q = spl(q, n=8); T = np.gradient(q, axis=0); T /= np.hypot(*T.T)[:, None] + 1e-9; Nn = np.c_[-T[:, 1], T[:, 0]]; u = np.linspace(0, 1, len(q))[:, None]; wd = (w0 + (w1 - w0) * u) / 2
            leg = np.vstack([q + Nn * wd, (q - Nn * wd)[::-1]]); col = P['dark'] if k < 2 else P['base']
            C.fill(leg, col)
            if k == 2: C.fill(np.vstack([q + Nn * wd * .9, (q + Nn * wd * .1)[::-1]]), P['lite'])
            outline(C, leg, lw * .9, P['ink'], seed + k)
            f = proj(foot); ps = .09 * sk; paw = spl(np.array([f + [-ps, 0], f + [-ps * .9, -ps * .8], f + [-ps * .3, -ps * 1.25], f + [ps * .3, -ps * 1.25], f + [ps * .9, -ps * .8], f + [ps, 0]]), True, corners=(0, 5), n=5)
            C.fill(paw, col); outline(C, paw, lw * .8, P['ink'], seed + 10 + k)
            for e in (-.35, .35): C.line(np.array([f + [e * ps, 0], f + [e * ps * .9, -ps * .6]]), lw * .6, P['ink'], seed=seed + 12 + k)
        ang = np.linspace(math.pi * 1.05, math.pi * 1.95, 24)
        ring = proj(np.c_[B[0] + R * .68 * np.cos(ang), B[1] + R * .68 * np.sin(ang), np.full(24, zr * .42)])
        C.line(ring, lw * 2.4, P['base'], taper=(.05, .05), seed=seed + 20); C.line(ring + [0, lw * .9], lw * .7, P['ink'], taper=(.05, .05), seed=seed + 21); C.line(ring - [0, lw * .9], lw * .6, P['ink'], taper=(.05, .05), seed=seed + 22, alpha=.7)
    # bowl: dark bronze, one hard lit plane on the camera-right side (fire spill + the other brazier), engraved bands
    C.fill(g['sil'], P['dark']); C.clip(g['sil'])
    lit = proj(np.c_[B[0] + np.r_[R * .30, R * .38, R * .62, R * 1.3, R * 1.3], np.full(5, B[1] - R), np.r_[zr + .05, zr - .12, zr - .32, zr - .32, zr + .05]])
    C.fill(spl(lit, True, corners=(3, 4), n=6), '#5a3418')
    for dz in (.06, .13, .19):
        ang = np.linspace(math.pi * 1.03, math.pi * 1.97, 20); rr = R * math.cos(math.asin(min(.95, dz / .30))) * .92 + R * .08
        band = proj(np.c_[B[0] + rr * np.cos(ang), B[1] + rr * np.sin(ang), np.full(20, zr - dz)])
        C.line(band, lw * .8, P['ink'], taper=(.15, .15), seed=seed + 30 + int(dz * 100), alpha=.85)
        C.line(band - [0, lw * .8], lw * .5, P['lite'], taper=(.2, .2), seed=seed + 33 + int(dz * 100), alpha=.6)
    C.unclip()
    out_b, inn_b, _ = lipring(0, math.pi)                                                    # back half of the rim ring, lit by the coals
    C.fill(np.vstack([out_b, inn_b[::-1]]), P['base']); C.line(out_b, lw * .9, P['ink'], taper=(.1, .1), seed=seed + 45)
    C.fill(g['rim'], '#3a0a08')                                                        # inside: back wall glowing, coals
    back = g['rim'][:33]; dy = (g['rim'][16][1] - g['rim'][48][1])
    C.fill(np.vstack([back, back[::-1] + [0, dy * .45]]), '#c85a1c'); C.fill(np.vstack([back[4:29], back[4:29][::-1] + [0, dy * .2]]), '#ffb04a')
    mound = proj(np.c_[B[0] + R * .86 * np.cos(np.linspace(math.pi, 2 * math.pi, 20)), B[1] + R * .55 * np.sin(np.linspace(math.pi, 2 * math.pi, 20)) + R * .1, np.full(20, zr + .02)])
    top = proj((B[0], B[1], zr + .10)); C.fill(spl(np.vstack([mound, [top]]), True, n=6), '#2a0807')
    outline(C, g['sil'], lw * 1.3, P['ink'], seed + 40)
    return dict(base=g['front'], top=proj((B[0], B[1], zr + .05)), px=s)


def statue_layer(x0=.15, y0=22.25, z0=.9, hgt=7.4, seed=0):
    """the war god on the back wall, premult RGBA at plate size.  Corinthian helmet with a crest, muscled cuirass, strap skirt, greaves,
    a cloak falling off his right shoulder, spear upright, the big round shield on his left arm (screen right).
    Every part is a dark bronze cel with one hard lit plane and a hot edge from the far brazier (lower right), a faint moon rim on the left,
    then ink and folds.  Haze is added by the caller."""
    from motor.kit import rim
    from motor.ink import Cel as _Cel
    s = hgt; Q = lambda L: proj(np.array([(x0 + u * s, y0, z0 + v * s) for u, v in L]))
    allp = Q([(-.42, -.05), (.45, 1.12)]); x_a, y_b = allp[0]; x_b, y_a = allp[1]
    ox, oy = int(x_a) - 30, int(y_a) - 30; rw, rh = int(x_b - x_a) + 60, int(y_b - y_a) + 60
    br = proj((FAR_POS[0], FAR_POS[1], FAR_ZR + .4)); yy, xx = np.mgrid[oy:oy + rh, ox:ox + rw].astype(f32)
    where = np.clip(1.4 / (1 + ((xx - br[0]) ** 2 + (yy - br[1]) ** 2) / 220. ** 2), .40, 1.)
    DK, LT, HOT, MOON, INK_ = '#140c0b', '#b06a2c', '#ffc878', '#56689e', '#070506'
    acc = np.zeros((rh, rw, 4), f32)
    def put_part(P, base=DK, lit=LT, w=10., hot=3.2, details=None, lit_amt=1., plane=None):
        C = _Cel(rw, rh, ox, oy); C.fill(P, base)
        if plane is not None: C.clip(P); C.fill(plane, '#3e2414'); C.unclip()          # one hard bronze plane turned to the fire
        L = C.rgba()
        L = rim(L, -w, -w * .35, lit, lit_amt, .6, where); L = rim(L, -w * .45, -w * .15, '#e0954a', lit_amt * .8, .5, where); L = rim(L, -hot, -hot * .3, HOT, .9, .5, where ** 1.5); L = rim(L, 2.2, .8, MOON, .30, .7)
        K = _Cel(rw, rh, ox, oy); outline(K, P, 1.7, INK_, seed + len(P))
        if details: details(K)
        for M_ in (L, K.rgba()): acc[:] = hizli.kat4(acc, M_)
    sp = lambda L, c=(): spl(Q(L), True, corners=c, n=6)
    # cloak behind, hanging from the right shoulder (screen left), long folds
    cloak = sp([(-.20, .75), (-.27, .72), (-.31, .60), (-.335, .44), (-.33, .30), (-.29, .22), (-.25, .26), (-.22, .36), (-.205, .52), (-.18, .66)])
    def cloak_folds(K):
        for j, (a, b, c) in enumerate((((-.25, .72), (-.29, .52), (-.31, .30)), ((-.22, .70), (-.25, .50), (-.27, .27)), ((-.28, .68), (-.315, .48), (-.32, .33)))):
            K.line(spl(Q([a, b, c]), n=8), 1.4, INK_, taper=(.15, .6), seed=seed + 60 + j)
    put_part(cloak, '#160d0f', '#4a2a1e', 8., 2.5, cloak_folds)
    legL = sp([(-.165, 0), (-.175, .12), (-.15, .25), (-.16, .37), (-.03, .37), (-.04, .24), (-.06, .12), (-.075, 0)], (0, 7))
    legR = sp([(.045, 0), (.06, .12), (.045, .25), (.025, .37), (.15, .38), (.155, .26), (.17, .12), (.15, 0)], (0, 7))
    def greaves(K, u0):
        for v in (.06, .25): K.line(Q([(u0 - .045, v), (u0 + .045, v + .005)]), 1.3, INK_, taper=(.2, .2), seed=seed + int(v * 100) + int(u0 * 100))
        K.line(spl(Q([(u0 - .02, .24), (u0, .21), (u0 + .02, .24)]), n=6), 1.2, INK_, taper=(.2, .2), seed=seed + 7 + int(u0 * 100))
    put_part(legL, details=lambda K: greaves(K, -.11)); put_part(legR, details=lambda K: greaves(K, .10), w=14.)
    skirt = Q([(-.165, .29), (.17, .29), (.14, .45), (-.135, .45)])
    def straps(K):
        for k in range(9):
            u = -.15 + k * .037; K.line(Q([(u * .9, .445), (u, .30)]), 1.1, INK_, taper=(.05, .1), seed=seed + 80 + k)
        K.line(Q([(-.14, .43), (.145, .43)]), 1.4, INK_, taper=(.05, .05), seed=seed + 89)
    put_part(skirt, '#1a1012', '#5a3420', 9., 2.8, straps)
    torso = sp([(-.13, .44), (-.15, .53), (-.165, .61), (-.20, .68), (-.235, .725), (-.17, .765), (-.06, .775), (.06, .775), (.17, .765), (.235, .725), (.20, .68), (.165, .61), (.15, .53), (.135, .44)], (0, 13))
    def anatomy(K):
        for sg in (-1, 1): K.line(spl(Q([(sg * .015, .675), (sg * .07, .650), (sg * .135, .665), (sg * .16, .70)]), n=8), 1.4, INK_, taper=(.2, .4), seed=seed + 90 + sg)
        K.line(Q([(0, .70), (0, .48)]), 1.2, INK_, taper=(.1, .5), seed=seed + 93)
        for k, v in enumerate((.60, .55, .50)):
            for sg in (-1, 1): K.line(spl(Q([(sg * .012, v + .01), (sg * .055, v), (sg * .085, v + .015)]), n=6), 1.0, INK_, taper=(.2, .4), seed=seed + 94 + k * 2 + sg, alpha=.8)
    put_part(torso, w=16., details=anatomy, plane=Q([(.02, .80), (.30, .80), (.30, .40), (.07, .40), (.05, .55), (.09, .66)]))
    for sg in (-1, 1): put_part(sp([(sg * .17, .77), (sg * .245, .755), (sg * .27, .71), (sg * .235, .68), (sg * .18, .71)]), w=7.)
    spear = Q([(-.305, -.03), (-.305, 1.06)])
    C = _Cel(rw, rh, ox, oy); C.line(spear, 4.0, '#1a1210', taper=(0, 0), seed=seed + 20); C.line(spear + [1.6, 0], 1.2, '#7a4a2a', taper=(.1, .1), seed=seed + 21)
    C.fill(sp([(-.305, 1.13), (-.325, 1.08), (-.315, 1.05), (-.295, 1.05), (-.285, 1.08)], (0,)), '#3a2618'); M_ = C.rgba(); acc[:] = hizli.kat4(acc, M_)
    put_part(sp([(-.22, .735), (-.265, .66), (-.285, .575), (-.255, .565), (-.235, .63), (-.19, .70)]), w=6.)
    put_part(sp([(-.285, .575), (-.30, .615), (-.29, .64), (-.265, .63), (-.255, .565)]), w=5.)
    put_part(Q([(-.32, .61), (-.29, .605), (-.288, .645), (-.32, .65)]), w=4.)
    put_part(Q([(-.04, .76), (.04, .76), (.038, .805), (-.038, .805)]), w=5.)
    helm = sp([(-.05, .79), (-.072, .845), (-.072, .90), (-.052, .94), (0, .955), (.052, .94), (.072, .90), (.072, .845), (.05, .79), (.02, .80), (.015, .845), (-.015, .845), (-.02, .80)], (0, 8, 9, 10, 11, 12))
    def face_t(K):
        K.fill(Q([(-.052, .858), (-.012, .855), (-.010, .80), (.010, .80), (.012, .855), (.052, .858), (.048, .874), (-.048, .874)]), '#030203')
        K.line(spl(Q([(-.07, .905), (0, .925), (.07, .905)]), n=8), 1.2, INK_, taper=(.2, .2), seed=seed + 31)
    crest = sp([(-.03, .945), (-.055, 1.0), (-.025, 1.05), (0, 1.062), (.025, 1.05), (.055, 1.0), (.03, .945)])
    tail = sp([(-.04, 1.02), (-.10, 1.0), (-.135, .93), (-.13, .86), (-.11, .87), (-.10, .93), (-.06, .985)])
    put_part(tail, '#1c0808', '#5a1c12', 5., 2.)
    put_part(crest, '#1c0808', '#6a2214', 6., 2., lambda K: [K.line(spl(Q([(u * .5, .95), (u, 1.03)]), n=5), .9, INK_, taper=(.1, .3), seed=seed + 40 + i, alpha=.8) for i, u in enumerate((-.04, -.015, .015, .04))])
    put_part(helm, w=9., details=face_t, plane=Q([(.01, .97), (.09, .97), (.09, .78), (.03, .78), (.025, .86)]))
    a = np.linspace(0, 2 * math.pi, 60)
    sh = Q(np.c_[.21 + .215 * np.cos(a), .53 + .23 * np.sin(a)])
    def shield_d(K):
        K.line(Q(np.c_[.21 + .18 * np.cos(a), .53 + .193 * np.sin(a)]), 1.5, INK_, taper=(0, 0), seed=seed + 50)
        K.fill(Q(np.c_[.215 + .055 * np.cos(a), .53 + .06 * np.sin(a)]), '#1a1010'); K.line(Q(np.c_[.215 + .055 * np.cos(a), .53 + .06 * np.sin(a)]), 1.2, INK_, taper=(0, 0), seed=seed + 51)
        for k in range(8):
            t0 = k / 8 * 2 * math.pi; K.line(Q([(.215 + .07 * math.cos(t0), .53 + .075 * math.sin(t0)), (.215 + .165 * math.cos(t0 + .12), .53 + .177 * math.sin(t0 + .12))]), 1.0, INK_, taper=(.2, .4), seed=seed + 52 + k, alpha=.7)
    put_part(sh, '#160e0e', '#9a5c2a', 22., 4.5, shield_d, plane=Q(np.c_[.25 + .215 * np.cos(a), .50 + .23 * np.sin(a)]))
    plinth = Q([(-.36, -.12), (.36, -.12), (.36, 0), (-.36, 0)]); put_part(plinth, '#140e10', '#3a2a24', 6., 1.5)
    out = np.zeros((PH, PW, 4), f32); y0_, x0_ = max(0, oy), max(0, ox); out[y0_:oy + rh, x0_:ox + rw] = acc[y0_ - oy:, x0_ - ox:]
    return out


# ------------------------------------------------------------------ cached layers
FAR_POS, FAR_R, FAR_ZR = (1.55, 19.3), .44, 1.30
NEAR_POS, NEAR_R, NEAR_ZR = (2.95, 3.5), .48, 1.18


def build_bg():
    """gouache plate + inked architecture + statue + far brazier body -> RGB (PH, PW)"""
    from motor.kit import rim
    from .set_kit import cached
    pk = cached('k1_paint', lambda: np.dstack(plate()))
    out, lab, dep = pk[..., :3].copy(), np.round(pk[..., 3]).astype(np.int32), pk[..., 4]
    I = ink(lab, dep); out = hizli.ustune(out, I)
    # statue (behind the altar) and the far brazier, lit: warm from the far fire (screen right), cool moon rim (left)
    L = statue_layer(); vis = np.isin(lab, (2, 4)).astype(f32); vis = cv2.GaussianBlur(vis, (0, 0), .7)[..., None]; L = L * vis
    yy = np.arange(PH, dtype=f32)[:, None, None]; top = proj((0, 22.25, 8.5))[1]; bot = proj((0, 22.25, 1.0))[1]
    hz = .16 + .34 * np.clip((bot - yy) / (bot - top), 0, 1) ** 1.3                            # sinks into the haze toward the top
    L[..., :3] = L[..., :3] * (1 - hz) + rgb('#22181c') * L[..., 3:4] * hz
    out = hizli.ustune(out, L)
    C = Cel(PW, PH); brazier(C, FAR_POS, FAR_R, FAR_ZR, lw=1.1, seed=70); brazier(C, FAR_POS, FAR_R, FAR_ZR, lw=1.1, seed=70, part='lip')
    L = C.layer(PH, PW); L = rim(L, 1.6, .4, '#5a72b0', .5, .6); out = hizli.ustune(out, L)
    return out


def build_fg():
    """near brazier: body and front lip as premultiplied RGBA plate layers stacked (PH, PW, 8); moon rim on the left edge"""
    from motor.kit import rim
    C = Cel(PW, PH); brazier(C, NEAR_POS, NEAR_R, NEAR_ZR, lw=2.4, seed=10)
    L = C.layer(PH, PW); L = rim(L, 4.0, 1.5, '#6a84c4', .55, 1.2); L = rim(L, -5.0, 3.0, '#ff9d3a', .35, 2.0)
    C = Cel(PW, PH); brazier(C, NEAR_POS, NEAR_R, NEAR_ZR, lw=2.4, seed=10, part='lip')
    return np.dstack([L, C.layer(PH, PW)])


def fire_geo():
    """fire bases (plate px) and size of both braziers, recomputed cheaply each setup"""
    out = {}
    for k, (pos, R, zr) in (('near', (NEAR_POS, NEAR_R, NEAR_ZR)), ('far', (FAR_POS, FAR_R, FAR_ZR))):
        a = np.linspace(math.pi * 1.08, math.pi * 1.92, 11)
        fr = proj(np.c_[pos[0] + R * .80 * np.cos(a), pos[1] + R * .25 * np.sin(a), np.full(11, zr + .05)])
        out[k] = dict(base=fr, px=1100. / (pos[1] - EYE[1]), floor=proj((pos[0], pos[1], 0.)), top=proj((pos[0], pos[1], zr)))
    return out
