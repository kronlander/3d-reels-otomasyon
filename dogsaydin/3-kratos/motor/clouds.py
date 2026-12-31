"""motor.clouds: painted cumulus banks.

A bank is a heap of ellipsoids (big domes in tiers, shoulders, bodies down to the ground line and several generations of
small crowns on their upper rims) splatted into a depth/normal buffer at ss x resolution.  It is lit from a broad blurred
form plus the per-dome lobes, screen-space cast shadows and crevices, then posterised into four tones whose areas follow
requested shares; dark edges melt, the foot dissolves into mist.  Sky.paint then re-states everything in small curved
gouache strokes (motor.paint.repaint) that never cross a bank's silhouette."""
import math
import numpy as np
import cv2
from numba import njit, prange

from .paint import rgb, f32, fbm, smooth, repaint, _vn
from .comp import blur


def tones(*c):
    """colours (hex or RGB triples) -> float32 (len(c), 3); banks take (lit, half, shadow, deep)"""
    return np.stack([rgb(x) for x in c]).astype(np.float32)


def _col(c):
    return rgb(c) if isinstance(c, str) else np.asarray(c, np.float32).reshape(3)


# ----------------------------------------------------------------------------------------------------------- domes
def _crown_profile(rng):
    c, w, floor = rng.uniform(.3, .7), rng.uniform(.2, .34), rng.uniform(.3, .5)
    c2, h2, w2 = rng.uniform(.1, .9), rng.uniform(.5, .8), .16

    def prof(t):
        t = np.asarray(t, np.float64)
        g1 = floor + (1 - floor) * np.exp(-((t - c) / w) ** 2)
        g2 = floor + (h2 - floor) * np.exp(-((t - c2) / w2) ** 2)
        return np.maximum(g1, g2) * np.sin(np.pi * np.clip(t, .03, .97)) ** .3
    return prof


def _domes(x, base, width, height, seed, profile, detail, tiers, n, levels):
    """-> float64 (k, 5): cx, cy, z, rx, ry (screen px, z toward the viewer)"""
    rng = np.random.default_rng(seed * 7919 + 13)
    prof = profile if profile is not None else _crown_profile(rng)
    rng2 = np.random.default_rng((int(abs(x) * 131) + int(width) * 977 + int(height) * 7919 + 1) % (2 ** 31))
    big = []                                                         # (cx, cy, z, rx, ry)
    for k in range(max(1, tiers)):
        q = k / (tiers - 1) if tiers > 1 else 0.
        hh = height * (1 - .62 * q)
        m = max(2, int(round(n * (1 + .35 * q))))
        phase = rng.uniform(-.3, .3) / m
        for j in range(m):
            t = float(np.clip((j + .5) / m + phase + rng.normal(0, .18 / m), 0, 1))
            e = float(prof(t)) * rng.uniform(.78, 1.06)
            if k > 0:
                e = .55 * e + .45 * rng.uniform(.35, .95)
            top = base - hh * e
            rx = width / m * rng.uniform(.48, .86)
            ry = min(max(rx * rng.uniform(.62, .9), .42 * hh * e), .95 * hh * e + 4)
            rx = min(rx, 1.9 * ry)
            cx = x + (t - .5) * width * (1 + .05 * q)
            z = .95 * q * height + rng.normal(0, .06) * height
            big.append((cx, top + ry, z, rx, ry))
            if k == 0 and e > .55 and hh * e > 1.5 * rx:              # a tall summit: shoulders widen its sides
                for side in (-1., 1.):
                    for dlo, dhi, flo, fhi in ((.75, 1., .66, .82), (1.25, 1.7, .36, .58)):
                        d = rng2.uniform(dlo, dhi) * rx
                        fr = rng2.uniform(flo, fhi)
                        sx = rx * rng2.uniform(.62, .9)
                        sy = min(sx * rng2.uniform(.8, 1.), .5 * hh * e * fr)
                        big.append((cx + side * d, base - hh * e * fr + sy, z + rng2.uniform(.02, .16) * height, sx, sy))
    big = np.array(big, np.float64)
    out = [big]
    # bodies: fill each dome down to the ground line
    low = big[:, 1] + .4 * big[:, 4] < base
    if low.any():
        b = big[low]
        cy = b[:, 1]
        body = np.c_[b[:, 0] + rng.normal(0, .15, len(b)) * b[:, 3], (cy + base) / 2 + .1 * b[:, 4], b[:, 2] - .05 * height,
                     1.15 * b[:, 3], np.maximum(.62 * (base - cy), .5 * b[:, 4])]
        out.append(body)
    # crowns: generations of small domes on the parents' upper rims
    par = big
    kids = (9, 8, 6)
    for g in range(int(levels)):
        if len(par) == 0:
            break
        per = kids[min(g, 2)] * ((.5 + .5 * detail) if g == 0 else detail)
        cnt = np.floor(per).astype(int) + (rng.random(len(par)) < (per - math.floor(per)))
        cnt = np.asarray(cnt, np.int64)
        tot = int(cnt.sum())
        if tot == 0:
            break
        pi = np.repeat(np.arange(len(par)), cnt)
        first = np.repeat(np.cumsum(cnt) - cnt, cnt)
        idx = np.arange(tot) - first
        kk = cnt[pi].astype(np.float64)
        spread = (idx + rng.random(tot)) / kk - .5
        a = -np.pi / 2 + spread * (3.7 if g == 0 else 4.2)
        el = rng.random(tot) if g == 0 else rng.random(tot) ** 1.9
        ce = np.cos(1.2 * el)
        dx, dy, dz = np.cos(a) * ce, np.sin(a) * ce, np.sin(1.2 * el)
        P = par[pi]
        prx, pry = P[:, 3], P[:, 4]
        pm = np.minimum(prx, pry)
        f = rng.uniform(.66, .92, tot)
        s = (rng.uniform(.26, .52, tot) if g == 0 else rng.uniform(.24, .5, tot)) * (1 - .12 * g)
        crx = (.5 * prx + .5 * pm) * s * rng.uniform(.95, 1.25, tot)
        cry = (.5 * pry + .5 * pm) * s
        ch = np.c_[P[:, 0] + dx * f * prx, P[:, 1] + dy * f * pry, P[:, 2] + dz * f * pm, crx, cry]
        out.append(ch)
        par = ch[ch[:, 3] > 3.2]
    D = np.vstack(out)
    return D[(D[:, 3] > .3) & (D[:, 4] > .3)]


# ----------------------------------------------------------------------------------------------------------- splat
@njit(cache=True, parallel=True)
def _splat(D, seeds, Z, NX, NY, NZ, M, X0, Y0, ss, wob):
    """z-buffer the lumpy ellipsoids D (cx, cy, z, rx, ry) into the ss-res ROI buffers.  A pixel keeps the highest
    surface whatever the order, so row bands are filled independently (D should come nearest-first)."""
    RH, RW = Z.shape
    ext = 1. + wob
    nd = D.shape[0]
    bh = 8
    nb = (RH + bh - 1) // bh
    for band in prange(nb):
        b0 = band * bh
        b1 = min(RH - 1, b0 + bh - 1)
        for k in range(nd):
            cy = D[k, 1]
            ry = D[k, 4]
            i0 = max(b0, int(math.floor((cy - ry * ext - Y0 + .5) * ss - .5)))
            i1 = min(b1, int(math.ceil((cy + ry * ext - Y0 + .5) * ss - .5)))
            if i1 < i0:
                continue
            cx = D[k, 0]
            z = D[k, 2]
            rx = D[k, 3]
            rd = min(rx, ry)
            top = z + rd
            sd = seeds[k]
            j0 = max(0, int(math.floor((cx - rx * ext - X0 + .5) * ss - .5)))
            j1 = min(RW - 1, int(math.ceil((cx + rx * ext - X0 + .5) * ss - .5)))
            for i in range(i0, i1 + 1):
                dy = (Y0 + (i + .5) / ss - .5 - cy) / ry
                if dy * dy >= ext * ext:
                    continue
                for j in range(j0, j1 + 1):
                    if top <= Z[i, j]:
                        continue
                    dx = (X0 + (j + .5) / ss - .5 - cx) / rx
                    r2 = dx * dx + dy * dy
                    if r2 >= ext * ext:
                        continue
                    r = math.sqrt(r2)
                    if r > 1e-9:
                        ct = dx / r
                        st = dy / r
                    else:
                        ct = 1.
                        st = 0.
                    nn = .62 * _vn(.30 * ct + 11.3, .30 * st + 7.1, sd) + .38 * _vn(.73 * ct + 3.7, .73 * st + 19.2, sd + 1)
                    q = r / (1. + wob * (2. * nn - 1.))
                    if q >= 1.:
                        continue
                    nz = math.sqrt(1. - q * q)
                    zs = z + rd * nz
                    if zs > Z[i, j]:
                        Z[i, j] = zs
                        NX[i, j] = q * ct
                        NY[i, j] = q * st
                        NZ[i, j] = nz
                        M[i, j] = 1.


@njit(cache=True, parallel=True)
def _cast(Zh, Mh, lx, ly, lz, st, den0, out):
    """screen-space shadow: march 16 steps toward the light over the half-res depth"""
    h, w = Zh.shape
    for i in prange(h):
        for j in range(w):
            out[i, j] = 0.
            if Mh[i, j] < .5:
                continue
            z0 = Zh[i, j]
            occ = 0.
            for s in range(1, 17):
                t = s * st
                xi = int(round(j + lx * t))
                yi = int(round(i + ly * t))
                if xi < 0 or yi < 0 or xi >= w or yi >= h:
                    break
                if Mh[yi, xi] < .5:
                    continue
                o = (Zh[yi, xi] - (z0 + t * lz) - .4 * st) / (den0 + .25 * t)
                if o > occ:
                    occ = o
            out[i, j] = min(occ, 1.)


@njit(cache=True, parallel=True)
def _value(Zm, Zb, M, NX, NY, NZ, BX, BY, BZ, cast, nz, lx, ly, lz, Y0, ss, base, height, contrast, detail, shadow, v, hx, hy):
    """per-pixel value of a bank (and the stroke-direction normal, premultiplied by coverage)"""
    sh, sw = Zm.shape
    kl = contrast * (.45 + .55 * detail)
    ic = 1. / (.16 * height)
    for i in prange(sh):
        y = Y0 + (i + .5) / ss - .5
        up = (base - y) / height
        up = min(max(up, 0.), 1.2)
        for j in range(sw):
            m = M[i, j]
            bx = BX[i, j]
            by = BY[i, j]
            bz = BZ[i, j]
            ln = math.sqrt(bx * bx + by * by + bz * bz) + 1e-6
            bx /= ln
            by /= ln
            bz /= ln
            vb = bx * lx + by * ly + bz * lz
            vl = NX[i, j] * lx + NY[i, j] * ly + NZ[i, j] * lz
            t = (.8 * vb + .2 * (up - .4) + .15) / .65
            t = min(max(t, 0.), 1.)
            lzz = t * t * (3. - 2. * t)
            cav = (Zb[i, j] - Zm[i, j]) * ic
            cav = min(max(cav, -1.), 1.) * m
            c = min(max(cast[i, j], 0.), 1.)
            v[i, j] = (.62 * vb + (.14 + .34 * lzz) * (vl - .5 * vb) * kl + .30 * (up - .45) - .42 * shadow * c
                       - .07 * max(cav, 0.) + .05 * max(-cav, 0.) + .035 * nz[i, j] * (1. - .4 * lzz))
            hx[i, j] = (.5 * bx + .5 * NX[i, j]) * m
            hy[i, j] = (.5 * by + .5 * NY[i, j]) * m


@njit(cache=True)
def _ss(a, b, x):
    t = (x - a) / (b - a)
    t = min(max(t, 0.), 1.)
    return t * t * (3. - 2. * t)


@njit(cache=True, parallel=True)
def _colour(v, M, T, top, pd, wd, ph, wh, pl, wl, phi, whi, use_rim, band, rc, out):
    """four tones from deep up by value thresholds (+ the hot crown and the rim), premultiplied by coverage"""
    sh, sw = v.shape
    for i in prange(sh):
        for j in range(sw):
            x = v[i, j]
            k2 = _ss(pd - wd, pd + wd, x)
            k1 = _ss(ph - wh, ph + wh, x)
            k0 = _ss(pl - wl, pl + wl, x)
            kh = .7 * _ss(phi - whi, phi + whi, x)
            m = M[i, j]
            for c in range(3):
                col = T[3, c]
                col += (T[2, c] - col) * k2
                col += (T[1, c] - col) * k1
                col += (T[0, c] - col) * k0
                col += (top[c] - col) * kh
                if use_rim:
                    col += (rc[c] - col) * band[i, j]
                out[i, j, c] = col * m


def _nblur(v, m, s, mb=None):
    """mask-normalised Gaussian blur"""
    if mb is None:
        mb = blur(m, s)
    return blur(v * m, s) / np.maximum(mb, 1e-4), mb


def _down(a, ss):
    if ss == 1:
        return a
    h, w = a.shape[:2]
    return cv2.resize(a, (w // ss, h // ss), interpolation=cv2.INTER_AREA)


# ----------------------------------------------------------------------------------------------------------- shading
def _shade(D, X0, Y0, RW, RH, base, height, T, mist, light, seed, ss, detail, lit=.22, half=.32, deep=.10, foot=.42,
           soft=0., rim=None, rim_amt=0., shadow=.85, wob=.1, lost=.8, contrast=1.0):
    """shade one bank inside the ROI (X0, Y0, RW, RH in screen px) -> colour (RH, RW, 3), alpha, angle at 1x"""
    sh, sw = RH * ss, RW * ss
    Z = np.full((sh, sw), -1e9, np.float32)
    NX = np.zeros((sh, sw), np.float32)
    NY = np.zeros((sh, sw), np.float32)
    NZ = np.zeros((sh, sw), np.float32)
    M = np.zeros((sh, sw), np.float32)
    seeds = (np.arange(len(D), dtype=np.int64) * 7 + seed * 1013 + 17)
    order = np.argsort(-(D[:, 2] + np.minimum(D[:, 3], D[:, 4])), kind='stable')     # nearest tops first: early rejects
    _splat(np.ascontiguousarray(D[order]), seeds[order], Z, NX, NY, NZ, M, float(X0), float(Y0), float(ss), float(wob))
    Zm = np.where(M > 0, Z, np.float32(0.))
    lx, ly, lz = light
    # big form: blurred depth and normal
    sz = max(3., .06 * height * ss)
    Zb, _ = _nblur(Zm, M, sz)
    nb = [None, None, None]
    mb = None
    for c, A in enumerate((NX, NY, NZ)):
        nb[c], mb = _nblur(A, M, sz * 1.1, mb)
    # cast shadows on the half-res depth (depth in half-res px)
    hh_, hw_ = max(1, sh // 2), max(1, sw // 2)
    Mh = cv2.resize(M, (hw_, hh_), interpolation=cv2.INTER_AREA)
    Zh = cv2.resize(Zm * M, (hw_, hh_), interpolation=cv2.INTER_AREA) / np.maximum(Mh, 1e-4) * (ss / 2.)
    lxy = math.hypot(lx, ly)
    ux, uy = (lx / lxy, ly / lxy) if lxy > 1e-6 else (0., -1.)
    st = max(2., .045 * height * ss / 2.)
    occ = np.zeros((hh_, hw_), np.float64)
    _cast(np.ascontiguousarray(Zh, np.float64), np.ascontiguousarray(Mh, np.float64), ux, uy, float(lz), st,
          .10 * height * ss / 2., occ)
    occ = blur(occ.astype(np.float32), max(.8, height * ss / 2. * (.018 + .012 * soft)))
    cast = cv2.resize(occ, (sw, sh), interpolation=cv2.INTER_LINEAR)
    cast = np.clip(cast, 0, 1)
    # value: broad form, lobes, height in the mass, cast shadow, crevices, pigment noise
    nz_ = fbm(sh, sw, (46 * ss, 17 * ss, 7 * ss), (1, .6, .4), seed + 5)
    v = np.empty((sh, sw), np.float32)
    hxs = np.empty((sh, sw), np.float32)
    hys = np.empty((sh, sw), np.float32)
    _value(Zm, Zb, M, NX, NY, NZ, nb[0], nb[1], nb[2], cast, nz_, float(lx), float(ly), float(lz), float(Y0), float(ss),
           float(base), float(height), float(contrast), float(detail), float(shadow), v, hxs, hys)
    ys = (Y0 + (np.arange(sh, dtype=np.float32) + .5) / ss - .5)[:, None]
    up = np.clip((base - ys) / height, 0, 1.2) * np.ones((1, sw), np.float32)
    if soft > 0:
        v, _ = _nblur(v, M, 1.6 * soft * ss)
    # tones by quota
    smp = (M[::3, ::3] > .5) & (up[::3, ::3] > .55 * foot)
    pool = v[::3, ::3][smp]
    if pool.size < 16:
        pool = v[M > .5]
    if pool.size == 0:
        pool = np.zeros(1, np.float32)
    p_hi, p_lit, p_half, p_deep = np.percentile(pool, [100 - 38 * lit, 100 * (1 - lit), 100 * (1 - lit - half), 100 * deep])
    sd = max(1e-3, p_lit - p_half)
    T = np.asarray(T, np.float32)

    band = np.zeros((1, 1), np.float32)
    rc = np.zeros(3, np.float32)
    if rim_amt > 0:                                                  # silver lining on the sun side
        d = 2.2 * ss
        sm = cv2.warpAffine(M, np.float32([[1, 0, -ux * d], [0, 1, -uy * d]]), (sw, sh), flags=cv2.INTER_LINEAR,
                            borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        band = np.clip(M - sm, 0, 1) * smooth(.25, .6, up) * smooth(-.6, .9, nz_)
        band = (blur(band.astype(np.float32), .7 * ss) * M * np.float32(rim_amt)).astype(np.float32)
        rc = (_col(rim) if rim is not None else np.minimum(1.05 * T[0], 1)).astype(np.float32)
    cm = np.empty((sh, sw, 3), np.float32)
    w1 = (.30 + .12 * soft) * sd
    w0 = (.13 + .12 * soft) * sd
    _colour(v, M, T, np.minimum(1.06 * T[0], 1).astype(np.float32), float(p_deep), .55 * sd, float(p_half), w1,
            float(p_lit), w0, float(p_hi), .2 * sd, rim_amt > 0, band, rc, cm)
    # down to 1x (coverage-weighted colour)
    a1 = _down(M, ss)
    k1 = np.maximum(a1, 1e-4)
    col = _down(cm, ss) / k1[..., None]
    v1 = _down(v * M, ss) / k1
    hx = _down(hxs, ss)
    hy = _down(hys, ss)
    ang = (np.arctan2(hy, hx) + np.pi / 2).astype(np.float32)
    # dark-side edges melt, lit edges stay sharp
    nl = fbm(RH, RW, (60, 24), (1, .5), seed + 8)
    ls = lost * smooth(p_half + .35 * sd, p_half - .7 * sd, v1 + .35 * sd * nl)
    if soft > 0:
        ls = np.maximum(ls, .12 * soft)
    ls = np.clip(ls, 0, 1).astype(np.float32)
    s2 = max(1.5, .022 * height) + 2 * soft
    a = a1 * (1 - ls) + np.minimum(a1, np.clip(2 * blur(a1, s2) - .75, 0, 1)) * ls
    # the foot dissolves into mist
    fn = fbm(RH, RW, (.5 * height + 12, .2 * height + 6), (1, .5), seed + 12, aspect=3.2)
    y1 = (Y0 + np.arange(RH, dtype=np.float32))[:, None]
    fd = smooth(base - 1.15 * foot * height, base - .08 * foot * height, y1 + .045 * height * fn) ** 1.1
    col = col + (_col(mist) - col) * fd[..., None].astype(np.float32)
    a = a * (1 - smooth(base - .35 * foot * height, base + 1, y1 + .035 * height * fn))
    return col.astype(np.float32), np.clip(a, 0, 1).astype(np.float32), ang


# ----------------------------------------------------------------------------------------------------------- the sky
class Sky:
    """painting that cumulus banks are laid into, farthest first"""

    def __init__(self, h, w, sky, light=(-.62, -.70, .36), seed=0, layered=False):
        self.h, self.w = int(h), int(w)
        if not isinstance(sky, str) and np.ndim(sky) == 3:
            self.img = np.array(sky, np.float32, copy=True)[..., :3]
        else:
            self.img = np.empty((self.h, self.w, 3), np.float32)
            self.img[:] = _col(sky)
        self.layered = bool(layered)
        self.A = np.zeros((self.h, self.w), np.float32) if layered else np.ones((self.h, self.w), np.float32)
        self.cov = np.zeros((self.h, self.w), np.float32)
        self.ang = fbm(self.h, self.w, (200,), (1,), seed + 3)
        self.ang *= np.float32(.06)
        self.lab = np.zeros((self.h, self.w), np.int32)
        self.soft = np.zeros((self.h, self.w), np.float32)
        L = np.asarray(light, np.float64)
        self.light = L / max(np.linalg.norm(L), 1e-9)
        self.seed = seed
        self.k = 0

    # ---- compositing
    def _put(self, c, a, x0, y0):
        """straight colour c (rh, rw, 3) with alpha a at screen (x0, y0); returns the clipped slices or None"""
        rh, rw = a.shape
        X0, Y0 = max(0, x0), max(0, y0)
        X1, Y1 = min(self.w, x0 + rw), min(self.h, y0 + rh)
        if X1 <= X0 or Y1 <= Y0:
            return None
        ss_ = (slice(Y0, Y1), slice(X0, X1))
        ls_ = (slice(Y0 - y0, Y1 - y0), slice(X0 - x0, X1 - x0))
        aa = a[ls_]
        cc = c[ls_] if c.ndim == 3 else np.broadcast_to(c, aa.shape + (3,))
        img = self.img[ss_]
        if self.layered:
            A = self.A[ss_]
            An = A + aa - A * aa
            k = np.where(An > 1e-4, aa / np.maximum(An, 1e-4), 0.)
            img += (cc - img) * k[..., None]
            self.A[ss_] = An
        else:
            img += (cc - img) * aa[..., None]
        return ss_, ls_

    def mist(self, y, x, w, h, col, amt=.5, seed=0):
        """a wide flat noisy band of col centred at (x, y)"""
        y0, y1 = int(math.floor(y - 2 * h)), int(math.ceil(y + 2 * h)) + 1
        x0, x1 = int(math.floor(x - .75 * w)), int(math.ceil(x + .75 * w)) + 1
        y0, y1 = max(0, y0), min(self.h, y1)
        x0, x1 = max(0, x0), min(self.w, x1)
        if y1 <= y0 or x1 <= x0:
            return self
        n = fbm(y1 - y0, x1 - x0, (1.2 * h + 6, .5 * h + 4), (1, .5), seed + 1, aspect=4)
        yy = (np.arange(y0, y1, dtype=np.float32) - y)[:, None]
        xx = (np.arange(x0, x1, dtype=np.float32) - x)[None, :]
        g = np.exp(-(yy / (.8 * h) + .22 * n) ** 2) * np.clip(1 - np.abs(xx / (.62 * w)) ** 2.4, 0, 1)
        a = np.clip(g * amt * (1 + .18 * n), 0, 1) * np.clip(1.6 * (2 - np.abs(yy) / h), 0, 1)
        self._put(_col(col), a.astype(np.float32), x0, y0)
        return self

    def bank(self, x, base, width, height, T, mist, seed=0, profile=None, detail=1.0, tiers=3, n=5, levels=3, ss=2,
             pool=.5, light=None, op=1.0, **kw):
        """one cumulus mass standing on y = base, centred at x"""
        T = np.asarray(tones(*T) if isinstance(T, (tuple, list)) and len(T) and isinstance(T[0], str) else T, np.float32)
        L = self.light if light is None else np.asarray(light, np.float64) / max(np.linalg.norm(light), 1e-9)
        D = _domes(float(x), float(base), float(width), float(height), int(seed), profile, float(detail), int(tiers),
                   int(n), int(levels))
        ss = max(1, int(ss))
        ext = 1. + float(kw.get('wob', .1))                             # lumpy outlines reach out to (1 + wob) radii
        X0 = int(math.floor(min((D[:, 0] - ext * D[:, 3]).min(), x - width / 2) - 12))
        X1 = int(math.ceil(max((D[:, 0] + ext * D[:, 3]).max(), x + width / 2) + 12))
        Y0 = int(math.floor((D[:, 1] - ext * D[:, 4]).min() - 12))
        Y1 = int(math.ceil(base + 4))
        X0, X1 = max(X0, -40), min(X1, self.w + 40)
        Y0, Y1 = max(Y0, -40), min(Y1, self.h + 40)
        self.k += 1
        if X1 - X0 >= 4 and Y1 - Y0 >= 4:
            c, a, ang = _shade(D, X0, Y0, X1 - X0, Y1 - Y0, float(base), float(height), T, mist, L, int(seed), ss,
                               float(detail), **kw)
            a = a * float(op)
            r = self._put(c, a, X0, Y0)
            if r is not None:
                ss_, ls_ = r
                aa = a[ls_]
                np.maximum(self.cov[ss_], aa, out=self.cov[ss_])
                self.ang[ss_] = np.where(aa > .3, ang[ls_], self.ang[ss_])
                self.lab[ss_] = np.where(aa > .5, self.k, self.lab[ss_])
                self.soft[ss_] = np.where(aa > .5, float(kw.get('soft', 0.)), self.soft[ss_])
        if pool > 0:
            self.mist(base - .02 * height, x, 1.15 * width, .30 * height, mist, pool, seed + 50)
        return self

    # ---- the gouache pass
    def paint(self, seed=1, sizes=(13, 6.5, 3.4), amt=.8, jit=(.004, .012, .010), thr=(0, .010, .014), density=1.05, op=.85,
              mask=None, **kw):
        """small curved strokes along the lobes, never crossing a bank edge; returns a new image (img unchanged)"""
        ang = self.ang + .22 * fbm(self.h, self.w, (70,), (1,), seed + 1)
        args = dict(seed=seed, angle=ang.astype(np.float32), lab=self.lab, thr=thr, density=density, aspect=3.4, jit=jit,
                    op=op, dry=.14, curve=.7, bristle=.03, mask=mask)
        args.update(kw)
        out = repaint(self.img, sizes, **args)
        k = (amt * (1 - .35 * np.clip(self.soft / 3., 0, 1)))[..., None]
        return (self.img * (1 - k) + out * k).astype(np.float32)

    def layer(self, painted=None):
        """premultiplied RGBA (h, w, 4)"""
        c = self.img if painted is None else np.asarray(painted, np.float32)
        return np.dstack([c * self.A[..., None], self.A]).astype(np.float32)
