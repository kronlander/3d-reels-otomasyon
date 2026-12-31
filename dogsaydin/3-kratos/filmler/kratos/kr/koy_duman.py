"""koy_duman: cel-painted smoke columns for the burning village.

A column is a chain of big puffs climbing a leaning, widening axis; every puff carries a ring of smaller lobes that turn around it
(outward and down, the way a hot column rolls).  All lobes go into one depth/normal buffer, the value of a pixel comes from the fire
below it (facing x how high it is) and from the crevices, and FIXED thresholds cut it into four flat tones with hard edges.  Each puff
keeps its own seed for one life, fades in small on the axis above the flames and is worn away before the end of its climb: nothing pops,
nothing boils."""
import math
import numpy as np, cv2
from numba import njit, prange
from motor import W, H
from motor.paint import rgb, f32, _vn
from motor.fx_core import h1

# tones: near-black, body, lit, hot   (low in the column -> high)
LOW = ['#2c0f14', '#6b2419', '#c4531f', '#ff9a45']
MID = ['#170a11', '#331419', '#74301f', '#bc5c2c']
TOP = ['#110a10', '#1d1018', '#341a20', '#532826']


def _pal(c): return np.stack([rgb(q) for q in c]).astype(np.float64)


PALS = np.stack([_pal(LOW), _pal(MID), _pal(TOP)])


def lobes(t, x0, y0, hgt, w, lean=-.5, seed=0, n=24, rise=.11, r0=.52, r1=1.12, kids=7, reach=1.0):
    """-> float array (k, 12): cx, cy, z, r, spin, seed, u (0 bottom .. 1 top), parent cx, cy, r, wear, side"""
    out = []; twopi = 2 * math.pi
    for i in range(n):
        ph = t * rise + (i + .7 * (h1(seed, i, 91) - .5)) / n; c = int(math.floor(ph)); p = ph - c; sd = (seed * 131 + i * 17 + (c % 53) * 1009) & 0xffff
        q = lambda j: h1(sd, j, 7)
        u = p ** .92; up = hgt * u; ax = x0 + lean * up * (.75 + .45 * u) + w * .10 * math.sin(u * 7. - t * .7 + seed)
        R = w * (r0 + (r1 - r0) * u ** .8)                                       # half width of the column here
        fi = twopi * (.25 * q(1) + .382 * i); off = R * .66 * (.55 + .45 * q(2))
        grow = min(1., p / .20); grow = .12 * min(1., p / .02) + .88 * grow * grow * (3 - 2 * grow); off *= .25 + .75 * grow; wear = max(0., (p - .72) / .28, 1. - p / .045)
        r = R * (.52 + .24 * q(3)) * grow * (1 - .25 * wear * (p > .5))
        cx = ax + off * math.cos(fi); cy = y0 - up + R * .22 * (q(4) - .5); z = off * math.sin(fi) * .8 + 40. * u
        if r < 2: continue
        side = 1. if cx > ax else -1.
        spin = side * (.55 + .5 * q(5)) * t + twopi * q(6)
        out.append((cx, cy, z, r, spin, sd, u * reach, cx, cy, r, wear, side))
        m = kids + int(3 * q(8))
        for j in range(m):
            a = twopi * (j + .55 * (h1(sd, j, 21) - .5)) / m + spin; k = .32 + .24 * h1(sd, j, 22); el = 1.0 * h1(sd, j, 23) - .12
            d = r * (.86 - .14 * h1(sd, j, 24)); ce = math.cos(el)
            out.append((cx + d * ce * math.cos(a), cy + d * ce * math.sin(a), z + r * .85 * math.sin(el), r * k, -.6 * spin, sd * 7 + j, u * reach, cx, cy, r, wear, side))
    return np.array(out, np.float64).reshape(-1, 12)


@njit(cache=True, fastmath=True, parallel=True)
def _raster(D, C, Z, NX, NY, NZ, U, WR, CI, x0, y0):
    """z-buffer the lumpy balls; NX.. mix the ball's own normal with its parent puff's.  C = column index per ball"""
    h, w = Z.shape; bh = 16; nb = (h + bh - 1) // bh
    for band in prange(nb):
        b0, b1 = band * bh, min(h - 1, band * bh + bh - 1)
        for k in range(D.shape[0]):
            cx, cy, z, r = D[k, 0] - x0, D[k, 1] - y0, D[k, 2], D[k, 3]; ex = r * 1.16
            i0, i1 = max(b0, int(cy - ex)), min(b1, int(cy + ex) + 1)
            if i1 < i0: continue
            j0, j1 = max(0, int(cx - ex)), min(w - 1, int(cx + ex) + 1); cs, sn = math.cos(D[k, 4]), math.sin(D[k, 4]); sd = int(D[k, 5])
            for i in range(i0, i1 + 1):
                dy = (i - cy) / r
                for j in range(j0, j1 + 1):
                    if z + r <= Z[i, j]: continue
                    dx = (j - cx) / r; d2 = dx * dx + dy * dy
                    if d2 > 1.35: continue
                    d = math.sqrt(d2) + 1e-6; ct, st = dx / d, dy / d; ca, sa = ct * cs + st * sn, -ct * sn + st * cs       # the lumps turn with the lobe
                    q = d / (1. + .07 * (2. * (.6 * _vn(1.35 * ca + 9.3, 1.35 * sa + 5.1, sd) + .4 * _vn(3.2 * ca + 3.7, 3.2 * sa + 8.2, sd + 1)) - 1.))
                    if q >= 1.: continue
                    nz = math.sqrt(1. - q * q); zz = z + r * nz
                    if zz > Z[i, j]:
                        Z[i, j] = zz; px, py = (j - D[k, 7] + x0) / D[k, 9], (i - D[k, 8] + y0) / D[k, 9]; pl = math.sqrt(px * px + py * py)
                        if pl > .98: px *= .98 / pl; py *= .98 / pl
                        pz = math.sqrt(max(0., 1. - px * px - py * py)); g = .42
                        NX[i, j] = g * q * ct + (1 - g) * px; NY[i, j] = g * q * st + (1 - g) * py; NZ[i, j] = g * nz + (1 - g) * pz
                        U[i, j] = D[k, 6]; WR[i, j] = D[k, 10]; CI[i, j] = C[k]


@njit(cache=True, fastmath=True)
def _st(a, b, x):
    t = min(max((x - a) / (b - a), 0.), 1.); return t * t * (3 - 2 * t)


@njit(cache=True, fastmath=True, parallel=True)
def _tone(Z, Zb, NX, NY, NZ, U, WR, CI, P, S, haze, x0, y0, fk, out):
    """four flat tones by fixed thresholds.  S per column: fire x, fire y, light height px, strength, opacity, haze"""
    h, w = Z.shape
    for i in prange(h):
        for j in range(w):
            if Z[i, j] < -1e8: continue
            c = CI[i, j]; u = U[i, j]; lx, ly = S[c, 0] - (j + x0), S[c, 1] - (i + y0); d = math.sqrt(lx * lx + ly * ly) + 1e-6
            n = math.sqrt(NX[i, j] ** 2 + NY[i, j] ** 2 + NZ[i, j] ** 2) + 1e-6; nx, ny, nz = NX[i, j] / n, NY[i, j] / n, NZ[i, j] / n
            f = (nx * lx + ny * ly) / d * .86 + nz * .34                                              # facing the fire below, a little toward us
            cav = min(max((Z[i, j] - Zb[i, j]) / 26., -1.), 1.)
            am = S[c, 3] * fk * 1.12 / (1. + (d / (1.25 * S[c, 2])) ** 2.1)
            v = (f + .30 * cav) * am + .16 * cav + .75 * (1. - _st(.0, .13, u))                                                       # crevices go dark
            top = .5 * (-ny) + .35 * nx + .25 * cav                                                    # high up: a faint plane from the glow of the sky
            s1 = _st(.085, .110, v); s2 = _st(.35, .385, v); s3 = _st(.72, .76, v)
            s1 = max(s1, .85 * _st(.34, .38, top) * _st(.25, .6, u))
            k = min(u * 1.9, 1.999); a = int(k); b = k - a
            wr = WR[i, j]; al = S[c, 4]
            if wr > 0: al *= 1. - _st(0., 1., wr * 1.15 - .1 * cav)
            for q in range(3):
                t0 = P[a, 0, q] * (1 - b) + P[a + 1, 0, q] * b; t1 = P[a, 1, q] * (1 - b) + P[a + 1, 1, q] * b
                t2 = P[a, 2, q] * (1 - b) + P[a + 1, 2, q] * b; t3 = P[a, 3, q] * (1 - b) + P[a + 1, 3, q] * b
                z = t0 + (t1 - t0) * s1; z += (t2 - z) * s2; z += (t3 - z) * s3
                z += (haze[q] - z) * S[c, 5]; out[i, j, q] = z * al
            out[i, j, 3] = al


def draw(f, cols, fk=1., haze='#3a1618'):
    """cols: list of dict(x, y = foot in screen px, hgt, w, lean, seed, n, rise, light = reach of the fire light px, amt, op, haze, r0, r1)
    drawn in the given order (later = nearer) -> premult RGBA (H, W, 4)"""
    t = f / 24.; Ds, Cs, S = [], [], []
    for c, q in enumerate(cols):
        D = lobes(t + 40. + 3.7 * q.get('seed', 0), q['x'], q['y'], q['hgt'], q['w'], q.get('lean', -.5), q.get('seed', 0), q.get('n', 30), q.get('rise', .11), q.get('r0', .52), q.get('r1', 1.12),
                  q.get('kids', 7), q.get('reach', 1.))
        D[:, 2] += 4000. * c; Ds.append(D); Cs.append(np.full(len(D), c, np.int64))
        S.append((q['x'], q['y'] + .45 * q.get('light', .42 * q['hgt']), q.get('light', .42 * q['hgt']), q.get('amt', 1.25), q.get('op', .96), q.get('haze', 0.)))
    D = np.vstack(Ds); C = np.concatenate(Cs); S = np.array(S, np.float64)
    o = np.argsort(-(D[:, 2] + D[:, 3]), kind='stable'); D, C = D[o], C[o]; ex = 1.2 * D[:, 3]
    x0, x1 = int(max(0, np.floor((D[:, 0] - ex).min()))), int(min(W, np.ceil((D[:, 0] + ex).max()) + 1)); y0, y1 = int(max(0, np.floor((D[:, 1] - ex).min()))), int(min(H, np.ceil((D[:, 1] + ex).max()) + 1))
    out = np.zeros((H, W, 4), f32)
    if x1 - x0 < 4 or y1 - y0 < 4: return out
    sh = (y1 - y0, x1 - x0); Z = np.full(sh, -1e9, f32); NX, NY, NZ, U, WR = (np.zeros(sh, f32) for _ in range(5)); CI = np.zeros(sh, np.int32)
    _raster(D, C, Z, NX, NY, NZ, U, WR, CI, float(x0), float(y0))
    m = (Z > -1e8).astype(f32); zz = np.where(m > 0, Z - 4000. * CI, 0.).astype(f32)
    zb = cv2.GaussianBlur(zz, (0, 0), 7.) / np.maximum(cv2.GaussianBlur(m, (0, 0), 7.), 1e-3)
    ly = np.zeros(sh + (4,), f32); Zr = np.where(m > 0, zz, -1e9).astype(f32)
    _tone(Zr, zb.astype(f32), NX, NY, NZ, U, WR, CI, PALS, S, rgb(haze).astype(np.float64), float(x0), float(y0), float(fk), ly)
    out[y0:y1, x0:x1] = cv2.GaussianBlur(ly, (0, 0), .75); return out

