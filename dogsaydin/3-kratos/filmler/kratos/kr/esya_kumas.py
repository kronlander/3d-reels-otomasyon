"""k15: how her veil fell.  A thin linen cloth is really dropped here once (position-based dynamics: stretch, shear, bend, self
collision, floor friction) and the settled folds are cached; nothing in this file draws.  Metres, floor z = 0."""
import math
import numpy as np
from numba import njit
from kr import esya_ras as R
from motor.paint import smooth

LU, LV = 1.30, .48                                             # cloth size (m): u along the veil, v across
DX = .0068
NU, NV = int(LU / DX) + 1, int(LV / DX) + 1


@njit(cache=True, fastmath=True)
def _solve(P, Q, nu, nv, rest_u, rest_v, ks, kb, th, steps, iters, dt, g, mu, damp, hold, hz, seed):
    n = nu * nv; V = np.zeros_like(P); cell = th * 1.02; H_ = 1 << 16; head = np.empty(H_, np.int64); nxt = np.empty(n, np.int64)
    ci = np.empty((n, 3), np.int64)
    vmax = .45 * th / dt
    for s in range(steps):
        for i in range(n):
            V[i, 2] -= g * dt
            if hz > 0 and P[i, 2] > .012:
                q = P[i, 0] * 31. + P[i, 1] * 23. + seed; w = hz * dt * min(1., P[i, 2] / .04) * (1. if s < steps * .7 else 0.)
                V[i, 0] += w * math.sin(q + s * .011); V[i, 1] += w * math.cos(q * .8 + 1.3 + s * .008)
            sp = math.sqrt(V[i, 0] ** 2 + V[i, 1] ** 2 + V[i, 2] ** 2)
            if sp > vmax:
                for c in range(3): V[i, c] *= vmax / sp
            for c in range(3): Q[i, c] = P[i, c]; P[i, c] += V[i, c] * dt
        # self collision pairs through a hash of cells
        head[:] = -1
        for i in range(n):
            a = int(math.floor(P[i, 0] / cell)); b = int(math.floor(P[i, 1] / cell)); d = int(math.floor(P[i, 2] / cell)); ci[i, 0], ci[i, 1], ci[i, 2] = a, b, d
            h = ((a * 73856093) ^ (b * 19349663) ^ (d * 83492791)) & (H_ - 1); nxt[i] = head[h]; head[h] = i
        for it in range(iters):
            fl = it % 2
            for jj in range(nv):
                j = jj if fl == 0 else nv - 1 - jj
                for ii in range(nu):
                    i = ii if fl == 0 else nu - 1 - ii
                    a = j * nu + i
                    for typ in range(6):
                        if typ == 0:
                            if i + 1 >= nu: continue
                            b = a + 1; r = rest_u[j, i]; k = 1.
                        elif typ == 1:
                            if j + 1 >= nv: continue
                            b = a + nu; r = rest_v[j, i]; k = 1.
                        elif typ == 2:
                            if i + 1 >= nu or j + 1 >= nv: continue
                            b = a + nu + 1; r = math.sqrt(rest_u[j, i] ** 2 + rest_v[j, i] ** 2); k = ks
                        elif typ == 3:
                            if i < 1 or j + 1 >= nv: continue
                            b = a + nu - 1; r = math.sqrt(rest_u[j, i - 1] ** 2 + rest_v[j, i] ** 2); k = ks
                        elif typ == 4:
                            if i + 3 >= nu: continue
                            b = a + 3; r = 3 * rest_u[j, i]; k = kb
                        else:
                            if j + 3 >= nv: continue
                            b = a + 3 * nu; r = 3 * rest_v[j, i]; k = kb
                        x = P[b, 0] - P[a, 0]; y = P[b, 1] - P[a, 1]; z = P[b, 2] - P[a, 2]; l = math.sqrt(x * x + y * y + z * z) + 1e-12
                        e = (l - r) / l * .5 * k
                        if typ >= 4 and l > r: continue
                        P[a, 0] += x * e; P[a, 1] += y * e; P[a, 2] += z * e; P[b, 0] -= x * e; P[b, 1] -= y * e; P[b, 2] -= z * e
            if it % 3 == iters % 3 or it == iters - 1:
                for i in range(n):
                    iu = i % nu; iv = i // nu
                    for da in range(-1, 2):
                        for db in range(-1, 2):
                            for dd in range(-1, 2):
                                h = (((ci[i, 0] + da) * 73856093) ^ ((ci[i, 1] + db) * 19349663) ^ ((ci[i, 2] + dd) * 83492791)) & (H_ - 1); j = head[h]
                                while j >= 0:
                                    if j > i and (abs(j % nu - iu) > 1 or abs(j // nu - iv) > 1):
                                        x = P[j, 0] - P[i, 0]; y = P[j, 1] - P[i, 1]; z = P[j, 2] - P[i, 2]; l2 = x * x + y * y + z * z
                                        if l2 < th * th:
                                            l = math.sqrt(l2) + 1e-9; e = (th - l) / l * .5
                                            P[i, 0] -= x * e; P[i, 1] -= y * e; P[i, 2] -= z * e; P[j, 0] += x * e; P[j, 1] += y * e; P[j, 2] += z * e
                                            # layers rub on each other
                                            for c in range(3):
                                                w = ((P[i, c] - Q[i, c]) - (P[j, c] - Q[j, c])) * .12; P[i, c] -= w; P[j, c] += w
                                    j = nxt[j]
            for i in range(n):
                if P[i, 2] < .002:
                    P[i, 2] = .002
                    P[i, 0] -= (P[i, 0] - Q[i, 0]) * mu; P[i, 1] -= (P[i, 1] - Q[i, 1]) * mu
        for i in range(n):
            for c in range(3): V[i, c] = (P[i, c] - Q[i, c]) / dt * damp
    return P


def start(seed=3):
    """the cloth just above the floor: a bunched heap on the left, one long end trailing to the right in a slow S; pleated, not yet folded"""
    r = np.random.default_rng(seed); u = np.linspace(0, LU, NU); v = np.linspace(-.5, .5, NV); U, V_ = np.meshgrid(u, v)
    # centre line on the floor (x, y) as a function of u, and how wide the bunched cloth is there
    ku = np.array([0., .16, .34, .52, .70, .90, 1.10, 1.30]); kx = np.array([-.075, -.050, .020, .110, .205, .315, .425, .520]); ky = np.array([-.56, -.50, -.575, -.545, -.585, -.625, -.600, -.555])
    kw = np.array([.33, .33, .31, .29, .27, .26, .25, .23])
    from scipy.interpolate import CubicSpline
    X = CubicSpline(ku, kx)(U); Y = CubicSpline(ku, ky)(U); tx = CubicSpline(ku, kx)(U, 1); ty = CubicSpline(ku, ky)(U, 1); n = np.hypot(tx, ty); wd = CubicSpline(ku, kw)(U)
    ph = r.uniform(0, 6.28, 12)
    lat = V_ * wd * (1 + .14 * np.sin(U * 13 + ph[0])) + .014 * np.sin(U * 21 + ph[1] + V_ * 5)
    P = np.stack([X - ty / n * lat, Y + tx / n * lat, np.zeros_like(X)], -1)
    # height: in the heap bunched every way; in the long end folds that run toward the lens, so the hem facing us winds in and out
    hp = smooth(.78, .30, U)
    pl = .016 * np.sin(V_ * 6.28 * 2.6 + ph[2] + 1.6 * np.sin(U * 5 + ph[3]) + U * 7) + .009 * np.sin(V_ * 6.28 * 4.7 + ph[4] + U * 11)
    bn = .042 * np.sin(U * 6.28 / .125 + ph[5] + 2.2 * np.sin(V_ * 5.1 + ph[6])) + .022 * np.sin(U * 6.28 / .073 + ph[7] + V_ * 9)
    lo = .027 * np.sin(U * 6.28 / .150 + ph[8] + 1.5 * V_ + 1.1 * np.sin(V_ * 6 + ph[9])) + .010 * np.sin(U * 6.28 / .083 + ph[10] - 4. * V_)
    P[..., 2] = .045 + pl * (.35 + .3 * hp) + bn * hp + lo * (1 - hp) + .030 * hp
    return P


def settle(seed=3, steps=1100, th=.0062, kb=.10, ks=.35, gust=9., pinch=None):
    P = start(seed); ru = np.full((NV, NU), LU / (NU - 1)); rv = np.full((NV, NU), LV / (NV - 1))
    if pinch is not None:                                               # cloth gathered by the brooch: shorter rest lengths around it
        pu, pv, pr, pa = pinch; U, V_ = np.meshgrid(np.linspace(0, LU, NU), np.linspace(0, LV, NV)); g = 1 - pa * np.exp(-((U - pu) ** 2 + (V_ - pv) ** 2) / (2 * pr * pr)); ru, rv = ru * g, rv * g
    Q = np.zeros((NU * NV, 3)); p = P.reshape(-1, 3).copy()
    p = _solve(p, Q, NU, NV, ru, rv, ks, kb, th, steps, 7, 1 / 420., 9.8, .92, .992, np.zeros(1), gust, seed)
    p = _solve(p, Q, NU, NV, ru, rv, ks, kb, th, 160, 9, 1 / 420., 9.8, .8, .90, np.zeros(1), 0., seed)
    return p.reshape(NV, NU, 3)


def fine(P, k=3):
    """smooth upsampling of the settled grid (cubic B-spline smoothing, then cubic interpolation) -> (nv, nu, 3)"""
    from scipy import ndimage as ndi
    S = np.stack([ndi.gaussian_filter(P[..., c], .85, mode='nearest') for c in range(3)], -1)
    nv, nu = P.shape[:2]; a, b = np.linspace(0, nv - 1, (nv - 1) * k + 1), np.linspace(0, nu - 1, (nu - 1) * k + 1)
    A, B = np.meshgrid(a, b, indexing='ij')
    return np.stack([ndi.map_coordinates(S[..., c], [A, B], order=3, mode='nearest') for c in range(3)], -1)
