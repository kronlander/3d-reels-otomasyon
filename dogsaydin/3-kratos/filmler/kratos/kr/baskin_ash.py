"""k16 ash: the ashes of the temple leave the fire, swing round Kratos in a slow spiral (behind him, then in front, the ring tightening)
and stream INTO him; every flake that lands stays, and the ash-white spreads out from where it landed (blotches that grow and merge,
ragged, a pale powder front) until the living tan is gone.  Not k3's top-down wipe: here the whitening follows the flakes.
Everything is deterministic in f.

    V = Vortex(ref_pts, seed, n, src=(x, y), land=(f0, f1), body=(cx, cy, s), axis=(ux, uy))
        ref_pts: (m, 2) landing points in head units relative to (cx, cy) (sampled from a reference mask of the figure)
    back, front = V.flakes(f, mask)     premult RGBA: flakes (and their streaks) behind him / in front of him + the stuck ones
    M, edge = V.coat(f, mask, grain)    0 = living skin .. 1 = ash, and the powder band at the spreading front"""
import math
import numpy as np, cv2
from motor import W, H, hizli
from motor.paint import rgb, f32, smooth
from motor.ink import Cel
from motor.fx_core import h1
from motor.fx_air import _tumble, ASHF

ASH = dict(lit='#eae6e0', mid='#bfb8b2', dark='#7a7278', warm='#ffb070', ember='#ff7a2a')


def _flake(cel, x, y, s, rx, ry, rz, a=1., warm=0.):
    P, nz = _tumble(ASHF, x, y, s, rx, ry, rz, .3)
    fc = abs(nz); col = ASH['lit'] if fc > .55 and nz > 0 else ASH['mid'] if fc > .2 else ASH['dark']
    c = rgb(col) * (1 - warm) + rgb(ASH['warm']) * warm
    cel.fill(P, c, a)


def sample_landing(mask, cx, cy, s, n, seed, head_w=2.5):
    """n landing points (head units around (cx, cy)) on the figure's mask, denser on the head and shoulders"""
    r = np.random.default_rng(seed)
    ys, xs = np.nonzero(mask[::3, ::3] > .9); ys = ys * 3.; xs = xs * 3.
    u, v = (xs - cx) / s, (ys - cy) / s
    w = 1 + head_w * np.exp(-(u * u + v * v) / 2.) + .8 * np.exp(-((v - 2.6) ** 2) / 1.5)
    i = r.choice(len(u), n, replace=True, p=w / w.sum())
    return np.c_[u[i] + r.uniform(-.01, .01, n), v[i] + r.uniform(-.01, .01, n)]


class Vortex:
    def __init__(self, ref, seed=7, n=260, n_orbit=150, src=(420., 640.), land=(12, 38), body=(1180., 330., 150.), axis=(.5, 2.2),
                 spin=1., h_range=(-1.4, 4.6)):
        self.seed, self.src, self.land, self.body = seed, np.array(src, float), land, body
        r = np.random.default_rng(seed); cx, cy, s = body; N = n + n_orbit; self.n = N; self.nl = n
        self.U = np.vstack([ref[r.integers(0, len(ref), n)], r.uniform(-1, 1, (n_orbit, 2))])   # landing points (head units)
        q = np.clip(np.linspace(0, 1, n) + r.uniform(-.5, .5, n) / n, 0, 1)
        self.tl = np.r_[land[0] + (land[1] - land[0]) * q ** 1.1, r.uniform(60, 150, n_orbit)]   # landing frames; the orbiters never land
        self.T = np.r_[r.uniform(22, 34, n), r.uniform(120, 200, n_orbit)]                      # frames on the spiral
        self.Ta = r.uniform(14, 24, N)                                                          # frames from the fire to the spiral
        self.turns = np.r_[r.uniform(.9, 1.5, n), r.uniform(1.6, 3., n_orbit)] * spin
        self.th = r.uniform(0, 2 * math.pi, N); self.sz = r.uniform(.55, 1.45, N) ** 1.6
        self.R0 = np.r_[r.uniform(1.9, 3.1, n), r.uniform(2.3, 3.6, n_orbit)]
        self.h0 = r.uniform(*h_range, N)                                                       # orbit height (head units below the eyes)
        self.ax = np.array(axis, float); self.rot = r.uniform(0, 6.28, (N, 3)); self.wr = r.uniform(.15, .35, (N, 3))
        self.warm = (r.random(N) < .4) * r.uniform(.3, .8, N); self.jit = r.uniform(-1, 1, (N, 2))

    def pos(self, f):
        """-> xy (N, 2) px, z (N,) (+1 in front of him .. -1 behind), visible alpha (N,), landed (N,) bool, frames since landing"""
        cx, cy, s = self.body; tau = self.tl - f; landed = tau <= 0
        u = np.clip(tau / self.T, 0, 1)
        ang = self.th + self.turns * 2 * np.pi * u
        R = self.R0 * u ** .85
        Lx, Ly = self.U[:, 0], self.U[:, 1]
        c = u ** .6; ccx = Lx * (1 - c) + self.ax[0] * c; ccy = Ly * (1 - c) + self.h0 * c
        x = ccx + R * np.cos(ang); y = ccy - .30 * R * np.sin(ang)                           # camera below the ring: its near half is higher
        z = np.sin(ang) * np.clip(u * 4, 0, 1) + (1 - np.clip(u * 4, 0, 1))                  # the last approach always comes from the front
        P = np.c_[cx + x * s, cy + y * s]
        e = np.clip((tau - self.T) / self.Ta, 0, 1); e = e * e * (3 - 2 * e)                  # before the spiral: rising out of the fire
        S = np.c_[self.src[0] + self.jit[:, 0] * 60 + 30 * np.sin(tau * .2 + self.th), self.src[1] - 40 * self.jit[:, 1] - (1 - e) * 120]
        P = P * (1 - e[:, None]) + S * e[:, None]
        vis = np.clip(1 - (tau - self.T - self.Ta) / 6., 0, 1) * (.65 + .35 * (1 - e))
        return P, z, vis, landed, -tau

    def flakes(self, f, mask, op=1., powder=None):
        """-> (behind RGBA, in front RGBA incl. the stuck flakes clipped to the mask).  Soft grey-white flakes (a little defocus, the
        ones behind him softer), short soft trails, and a fine powder riding the same spiral (powder = a second Vortex, drawn as dots)"""
        cx, cy, s = self.body; Cb, Cf, Cs, Tb, Tf = Cel(), Cel(), Cel(), Cel(), Cel(); k_ = s / 150.
        P, z, vis, landed, since = self.pos(f); P1 = self.pos(f - 1.)[0]
        for i in range(self.n):
            x, y = P[i]
            if not (-60 < x < W + 60 and -60 < y < H + 60): continue
            if landed[i]:
                if i >= self.nl or since[i] > 10: continue
                if mask[min(H - 1, max(0, int(y))), min(W - 1, max(0, int(x)))] < .5: continue
                a = (1 - since[i] / 10.) * op; sz = (5. + 6. * self.sz[i]) * k_
                _flake(Cs, x, y, sz, *(self.rot[i] + .02 * min(since[i], 3)), a=.9 * a)
                continue
            if vis[i] <= .01: continue
            front = z[i] > 0; dsc = .8 + .3 * z[i]; sz = (7. + 11. * self.sz[i]) * dsc * k_
            t = f * self.wr[i]
            if np.hypot(*(P[i] - P1[i])) > 5:                                                  # a short soft trail
                (Tf if front else Tb).line(np.array([P1[i] * .6 + P[i] * .4, P[i]]), sz * .55, ASH['mid'], taper=(.9, .2), alpha=.22 * vis[i] * op, seed=i)
            _flake(Cf if front else Cb, x, y, sz, *(self.rot[i] + t), a=(.95 if front else .75) * vis[i] * op, warm=self.warm[i] * .5)
        B = cv2.GaussianBlur(Cb.layer(), (0, 0), 1.8 * k_) + cv2.GaussianBlur(Tb.layer(), (0, 0), 3. * k_)
        F = cv2.GaussianBlur(Cf.layer(), (0, 0), .7 * k_); Tl = cv2.GaussianBlur(Tf.layer(), (0, 0), 2.5 * k_); F = F + Tl * (1 - F[..., 3:4])
        if powder is not None:                                                                  # fine powder: soft dots
            Q, zq, vq, lq, _ = powder.pos(f); ok = (~lq) & (vq > .05) & (Q[:, 0] > 0) & (Q[:, 0] < W - 1) & (Q[:, 1] > 0) & (Q[:, 1] < H - 1)
            for front, Lr in ((False, B), (True, F)):
                sel = ok & ((zq > 0) == front); buf = np.zeros((H, W), f32)
                np.add.at(buf, (Q[sel, 1].astype(int), Q[sel, 0].astype(int)), (vq[sel] * (.9 if front else .6)).astype(f32))
                buf = cv2.GaussianBlur(buf, (0, 0), 1.3 * k_) * 6. * k_ * k_; a_ = np.clip(buf, 0, .8)[..., None]
                Lr[..., :3] = Lr[..., :3] * (1 - a_) + rgb('#ddd6d0') * a_; Lr[..., 3:4] = Lr[..., 3:4] + a_ * (1 - Lr[..., 3:4])
        S = Cs.layer() * mask[..., None]; F = hizli.kat4(F, S)
        B[..., :3] *= .85
        return B, F

    def coat(self, f, mask, grain=None, q=4):
        """whitening spreading from every landed flake: blotches that grow with the time since landing, ragged, then a final fill"""
        cx, cy, s = self.body; h, w = H // q, W // q; acc = np.zeros((h, w), f32)
        P, z, vis, landed, since = self.pos(f)
        for i in np.flatnonzero(landed[:self.nl]):
            x, y = P[i] / q; k = since[i]
            r = s * (.07 + .042 * k ** .8) / q * (.75 + .5 * h1(self.seed, i, 9))
            R = int(r * 2.4) + 2; x0, x1, y0, y1 = max(0, int(x) - R), min(w, int(x) + R + 1), max(0, int(y) - R), min(h, int(y) + R + 1)
            if x1 <= x0 or y1 <= y0: continue
            yy, xx = np.mgrid[y0:y1, x0:x1].astype(f32)
            acc[y0:y1, x0:x1] += np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (r * r))
        g = cv2.resize(acc, (W, H), interpolation=cv2.INTER_LINEAR)
        fill = float(smooth(self.land[1] - 6, self.land[1] + 4, f))                          # the last tan gives way
        v = g + 1.6 * fill; base = smooth(.22, .90, v); edge = base * (1 - base) * 4.          # a wide soft front
        m = base if grain is None else np.clip(base + .30 * grain * edge, 0, 1)                # powdery, not a paint edge
        if grain is not None: edge = edge * np.clip(grain * .6 + .2, 0, 1)
        return m.astype(f32), edge.astype(f32)
