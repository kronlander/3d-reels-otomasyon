"""Kit for the northern shots (k20 cabin, k24 climb, k25 summit): plate cache, a layered 2-D camera with parallax, painted snow mountains
(a 2.5-D relief from silhouettes + ridge lines -> hard cel tones under a low sun -> gouache repaint), skies, haze.

Plates are PW x PH = (W + 2M) x (H + 2M); world (screen at camera rest) px (x, y) sits at plate px (x + M, y + M).
Everything here is deterministic; heavy plates are cached as cache/<name>.npy (float16, atomic write)."""
import os, math
import numpy as np, cv2
from scipy import ndimage
from motor import W, H, onbellek, hizli
from motor.paint import rgb, f32, smooth, fbm, ramp, repaint, mottle, grid
from motor.ink import Cel, spl, resample
from motor.comp import ease, blur

M = 64
PW, PH = W + 2 * M, H + 2 * M


def cached(name, fn, refresh=False):
    """cache/<name>.npy (float16).  fn() -> array.  Atomic: parallel workers never read a half-written file."""
    return onbellek.npy(name, fn, refresh)


def C3(c): return rgb(c) if isinstance(c, str) else np.asarray(c, f32)


def mix(a, b, t): return C3(a) * (1 - t) + C3(b) * t


# ------------------------------------------------------------------ camera
class Cam:
    """layered rostrum camera.  state = (zoom, cx, cy) in world px (the world point at the frame centre at depth 1).
    A layer at depth factor k (0 = infinitely far, 1 = the subject plane, > 1 nearer) gets zoom 1 + (z - 1) k and a pan
    scaled by k about the rest centre (W/2, H/2)."""
    def __init__(self, z, cx, cy):
        self.z, self.cx, self.cy = float(z), float(cx), float(cy)

    def M(self, k):
        z = 1 + (self.z - 1) * k; cx = W / 2 + (self.cx - W / 2) * k; cy = H / 2 + (self.cy - H / 2) * k
        return np.float32([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]])

    def pt(self, P, k=1.):
        P = np.asarray(P, float); Mm = self.M(k); return P @ Mm[:, :2].T.astype(float) + Mm[:, 2]

    def plate(self, L, k, img=None):
        """warp a plate (PH, PW, C) of depth k to the screen; C = 3 opaque (reflect border) or 4 premult RGBA composited over img"""
        Mm = self.M(k).copy(); Mm[:, 2] -= Mm[:, :2] @ np.float32([M, M])
        if img is None or L.shape[2] == 3:
            return cv2.warpAffine(L, Mm, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
        o = cv2.warpAffine(L, Mm, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        return hizli.ustune(img, o)


def glide(f, n, keys):
    """eased camera keys [(u, (z, cx, cy)), ...] with u in 0..1 of the shot; a tiny breathing term rides on it (never still)"""
    u = f / max(1., n - 1.); ks = sorted(keys)
    for (u0, a), (u1, b) in zip(ks, ks[1:]):
        if u <= u1 or (u1 == ks[-1][0]):
            t = float(ease((u - u0) / max(1e-6, u1 - u0))); v = np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t; break
    br = np.array([.0007 * math.sin(f * .19), 1.1 * math.sin(f * .13 + .7), .8 * math.sin(f * .11 + 2.1)])
    v = v + br
    return Cam(*v)


# ------------------------------------------------------------------ shapes
def jag(P, seed, amp=6., step=16., low=None):
    """angular rock silhouette: every edge broken into notched facets (edges entirely below y = low are left straight)"""
    r = np.random.default_rng(seed); out = []; P = [tuple(p) for p in np.asarray(P, float)]
    for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
        out.append((x0, y0))
        if low is not None and y0 > low and y1 > low: continue
        L = math.hypot(x1 - x0, y1 - y0); n = int(L / step)
        if n < 1: continue
        nx, ny = (y1 - y0) / L, -(x1 - x0) / L
        for k in range(1, n + 1):
            t = (k + r.uniform(-.3, .3)) / (n + 1); o = amp * (r.uniform(-.6, 1.) if r.random() < .7 else -1.6)
            out.append((x0 + (x1 - x0) * t + nx * o, y0 + (y1 - y0) * t + ny * o))
    return np.array(out, float)


def poly_mask(P, h=PH, w=PW, ss=2):
    C = Cel(w, h, ss=ss); C.fill(P if isinstance(P, list) else np.asarray(P, float), '#ffffff'); return C.rgba()[..., 3].copy()


# ------------------------------------------------------------------ painted snow mountains
SNOW = dict(lit='#fff1dc', half='#f2cfb6', shade='#8a9ac0', deep='#5f6c99', rlit='#b8876a', rhalf='#7d6470', rshade='#4b4d72', rdeep='#2c2e4c',
            seam='#3a3f66')


def relief(mask, ridges, slope=.85, tilt=.30, rough=10., streak=14., seed=0, sm=2.0, rx=None):
    """2.5-D protrusion z (px) inside `mask` from ridge lines [(x, y, h), ...] (plate px): each pixel takes the height of its
    nearest ridge point minus slope * distance (arêtes, faces both sides, gullies where two ridges' faces meet), plus a
    general tilt (lower = nearer: faces look up and hold snow), crag noise and vertical couloir streaks."""
    h, w = mask.shape; R = np.zeros((h, w), bool); Hr = np.zeros((h, w), f32)
    for rd in ridges:
        rd = np.asarray(rd, float); Q = resample(rd[:, :2], .7)
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(rd[:, :2], axis=0).T))]; sq = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]
        hq = np.interp(sq / max(sq[-1], 1e-6), s / max(s[-1], 1e-6), rd[:, 2])
        ix = np.clip(np.round(Q[:, 0]).astype(int), 0, w - 1); iy = np.clip(np.round(Q[:, 1]).astype(int), 0, h - 1)
        R[iy, ix] = True; Hr[iy, ix] = np.maximum(Hr[iy, ix], hq)
    d, (iy, ix) = ndimage.distance_transform_edt(~R, return_indices=True)
    x, y = grid(h, w)
    z = Hr[iy, ix] - slope * d.astype(f32) + tilt * y
    z = z + rough * fbm(h, w, (120, 46, 18), (1, .5, .3), seed + 1) + streak * fbm(h, w, (90, 30), (1, .5), seed + 2, aspect=.22)
    relief.d = d.astype(f32)
    return cv2.GaussianBlur(z.astype(f32), (0, 0), sm)


def light_v(z, sun=(-.70, -.50, .52)):
    gy, gx = np.gradient(z); L = np.asarray(sun, float); L = L / np.linalg.norm(L)
    nrm = np.sqrt(gx * gx + gy * gy + 1.)
    return ((-gx * L[0] - gy * L[1] + L[2]) / nrm).astype(f32), (-gy / nrm).astype(f32)      # N.L, up-facing (n_y up)


def cel_tones(v, up, rock, pal=SNOW, th=(.12, .42, .70), soft=.02, rth=(.10, .38, .66)):
    """hard tones: snow deep / shade / half / lit by N.L; rock (where rock > .5) in its own four tones"""
    def four(cols, t):
        c = [C3(pal[q]) for q in cols]
        o = c[0] + (c[1] - c[0]) * smooth(t[0] - soft, t[0] + soft, v)[..., None]
        o = o + (c[2] - o) * smooth(t[1] - soft, t[1] + soft, v)[..., None]
        return o + (c[3] - o) * smooth(t[2] - soft, t[2] + soft, v)[..., None]
    sn = four(('deep', 'shade', 'half', 'lit'), th); rk = four(('rdeep', 'rshade', 'rhalf', 'rlit'), rth)
    rm = smooth(.46, .54, rock)[..., None]
    return (sn * (1 - rm) + rk * rm).astype(f32)


def seams(v, mask, th=(.12, .42, .70), col='#3a3f66', amt=.35):
    """thin dark lines where the tone steps (the painted plates of the hook have them)"""
    lv = np.digitize(v, th).astype(f32); sm = np.zeros_like(lv)
    for dx, dy in ((1, 0), (0, 1)): sm = np.maximum(sm, np.abs(lv - np.roll(np.roll(lv, dy, 0), dx, 1)))
    sm = cv2.GaussianBlur(np.clip(sm, 0, 1) * (mask > .9), (0, 0), .6)
    return sm[..., None] * amt, C3(col)


def gullies(C, mask, z, v, seed, n=200, ox=0., oy=0., dark='#3d4470', lit='#fff6e8', wmax=3.2, alpha=(.30, .6), ymax=None):
    """painted runs traced downhill (dark in shade, a few lit ridge flicks) into Cel C (screen = plate - (ox, oy))"""
    r = np.random.default_rng(seed); gy, gx = np.gradient(cv2.GaussianBlur(z, (0, 0), 3.))
    h, w = mask.shape; ys, xs = np.nonzero(mask[::3, ::3] > .95); ys, xs = ys * 3, xs * 3
    if not len(xs): return
    for i in range(n):
        k = r.integers(len(xs)); p = np.array([xs[k], ys[k]], float)
        if ymax is not None and p[1] > ymax: continue
        pts = [p.copy()]
        for _ in range(int(r.uniform(6, 22))):
            ix, iy = int(np.clip(p[0], 0, w - 1)), int(np.clip(p[1], 0, h - 1)); g = np.array([gx[iy, ix], gy[iy, ix]])
            g = -g / (np.hypot(*g) + 1e-6); dd = .45 * g + .55 * np.array([0, 1.]) + r.normal(0, .16, 2)
            p = p + dd / (np.hypot(*dd) + 1e-6) * 5.; pts.append(p.copy())
            if mask[int(np.clip(p[1], 0, h - 1)), int(np.clip(p[0], 0, w - 1))] < .5: break
        P = np.array(pts) - [ox, oy]
        if len(P) < 4: continue
        vv = v[int(np.clip(pts[0][1], 0, h - 1)), int(np.clip(pts[0][0], 0, w - 1))]
        if vv < .5: C.line(P, r.uniform(1.2, wmax), dark, taper=(.15, .8), press=.4, seed=i, alpha=r.uniform(*alpha))
        elif r.random() < .35: C.line(P[:max(3, len(P) // 2)], r.uniform(1., 2.), lit, taper=(.2, .6), seed=i + 999, alpha=.5)


def mountain(sil, ridges, seed, pal=SNOW, sun=(-.70, -.50, .52), slope=.85, tilt=.30, rough=1.5, streak=1.2, rockiness=-.2, rock_scale=(90, 30),
             th=(-.02, .42, .70), haze=None, haze_amt=0., n_gully=160, paint=(10, 5, 2.6), low=None, rim=('#fff0d8', .9), lw=0., sm=7.0, dens=1.0, strata=None):
    """-> premultiplied RGBA plate (PH, PW, 4) of one painted snow massif.  sil = silhouette polygon (plate px), ridges = [(x, y, h)...].
    rockiness: how much bare rock shows on steep / shaded faces.  haze = colour mixed in by haze_amt (aerial perspective)."""
    from motor.karakter import rim as _rim
    m = poly_mask(sil)
    z = relief(m, ridges, slope, tilt, rough, streak, seed, sm)
    v, up = light_v(z, sun)
    rn = fbm(PH, PW, rock_scale, (1, .5), seed + 7, aspect=.28)                       # streaky rock bands down the faces
    rib = np.exp(-relief.d / 14.)                                                       # bare rock along the aretes
    rock = rockiness + .30 * rn + .45 * rib * (.6 + .4 * rn) - .9 * np.clip(up - .25, 0, 1) + .18 * (v < th[1])
    if strata is not None:                                                              # slanted rock bands, broken by snow couloirs
        amp, period, slant, y0s, y1s = strata; xg, yg = grid(PH, PW)
        ph = (yg + slant * xg + fbm(PH, PW, (180, 70), (1, .5), seed + 13) * period * .45) / period
        band = smooth(.42, .62, .5 + .5 * np.sin(2 * np.pi * ph)) * smooth(y0s, y0s + 80, yg) * (1 - smooth(y1s - 80, y1s, yg))
        cou = smooth(.35, .75, fbm(PH, PW, (110, 40), (1, .4), seed + 14, aspect=.10))            # vertical snow chutes
        rock = rock + amp * band * (1 - cou) * (1 - np.clip(up - .30, 0, 1) * 2.5)
    col = cel_tones(v, up, rock, pal, th)
    sa, sc = seams(v, m, th, pal['seam']); col = col * (1 - sa) + sc * sa
    C = Cel(PW, PH); gullies(C, m, z, v, seed + 3, n_gully, dark=pal['seam']); G = C.rgba(); col = hizli.ustune(col, G)
    if haze is not None:
        if isinstance(haze_amt, tuple):                                                # (y0, y1, a0, a1): haze thickening toward the base
            y0_, y1_, a0_, a1_ = haze_amt; hy = np.clip((grid(PH, PW)[1] - y0_) / (y1_ - y0_), 0, 1); ha = (a0_ + (a1_ - a0_) * hy)[..., None]
            col = col * (1 - ha) + C3(haze) * ha
        elif haze_amt > 0: col = col * (1 - haze_amt) + C3(haze) * haze_amt
    lab = (m > .5).astype(np.int32)
    if paint: col = repaint(np.clip(col, 0, 1.2), paint, seed=seed + 11, lab=lab, density=dens, jit=(.006, .016, .02), op=.85, dry=.12, aspect=3.6)
    col = mottle(np.clip(col, 0, 1), .018, seed + 5)
    L = np.dstack([col * m[..., None], m]).astype(f32)
    if rim and rim[1] > 0:
        Lx, Ly = sun[0], sun[1]; nn = math.hypot(Lx, Ly)
        L = _rim(L, -Lx / nn * 3.2, -Ly / nn * 3.2, rim[0], rim[1], .8)
    if lw > 0:
        C = Cel(PW, PH); from motor.kit import outline
        outline(C, sil, lw, pal['seam'], seed + 9, press=.3, tremor=.2); O = C.rgba(); O[..., :3] *= .9
        L = L * (1 - O[..., 3:4] * .6) + O * .6
    return L


def sky_grad(stops, sun=None, glow=(('#ffd6a0', 520, .8), ('#fff4e0', 140, 1.)), seed=0, noise=18.):
    """vertical gradient (plate px) + round sun glows: stops [(y_world, col)...]"""
    x, y = grid(PH, PW); yy = y - M + noise * fbm(PH, PW, (380, 140), (1, .5), seed, aspect=2.4)
    t = np.clip((yy - stops[0][0]) / (stops[-1][0] - stops[0][0]), 0, 1)
    img = ramp(t, [((s - stops[0][0]) / (stops[-1][0] - stops[0][0]), c) for s, c in stops])
    if sun is not None:
        sx, sy = sun[0] + M, sun[1] + M; d = np.sqrt((x - sx) ** 2 + ((y - sy) * 1.25) ** 2)
        for c, r, a in glow:
            g = np.exp(-(d / r) ** 1.4)[..., None] * a; img = img * (1 - g) + C3(c) * g
    return img.astype(f32)
