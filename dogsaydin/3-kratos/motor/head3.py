"""motor.head3: a posable 3-D head shell.

The shell is a stack of horizontal superellipse slices whose half-width (x), front depth (+z) and back depth (-z) are
given as height tables.  A centre-line relief (lips, chin, brow, bridge) plus cheekbone bumps and eye-socket dents is
added on the front.  Head units: eye line y = 0, chin y = -1, crown y = +1; x = the character's left, z = toward the
viewer at rest.  `pose()` sets a rotation + weak perspective; `P3` / `P` map head points / front coordinates to screen px.
Outlines come from rasterising projected shell meshes (`_sil`).
"""
import math
import numpy as np
import cv2
from numba import njit

DEF = dict(
    a=[(-1.0, .13), (-.96, .22), (-.86, .37), (-.72, .50), (-.56, .60), (-.36, .665), (-.12, .70), (.12, .715), (.35, .72),
       (.6, .69), (.8, .55), (.93, .34), (1.0, .05)],
    f=[(-1.0, .64), (-.92, .72), (-.8, .74), (-.64, .765), (-.46, .77), (-.28, .755), (-.06, .735), (.06, .745), (.2, .80),
       (.4, .80), (.6, .73), (.8, .55), (.93, .32), (1.0, .05)],
    b=[(-1.0, .05), (-.9, .10), (-.72, .22), (-.5, .48), (-.2, .74), (.1, .88), (.4, .92), (.65, .84), (.85, .58),
       (.95, .32), (1.0, .05)],
    p=2.25,
    nose=(.10, -.06, -.41, -.47, .165),
    ear=(.715, .10, -.40, -.10),
    cheek=.030,
    socket=.035,
)

# centre-line relief: (height, height spread, width spread, amplitude)
_RELIEF = ((-.575, .050, .17, .040),     # upper lip
           (-.705, .042, .15, .036),     # lower lip
           (-.640, .020, .16, -.012),    # mouth line
           (-.795, .045, .20, -.030),    # groove under the lower lip
           (-.915, .070, .20, .030),     # chin
           (.210, .080, .42, .020),      # brow
           (.075, .070, .16, -.035))     # nasion dip

# depth of the jaw edge (where the face shell is cut open) against height
_JAW_Y = np.array([-1.0, -.995, -.96, -.90, -.82, -.72, -.60, -.46, -.30, -.20])
_JAW_Z = np.array([.64, .64, .58, .48, .32, .16, .04, -.04, -.10, -.10])

# authored ear curves, (outward, height) with t = top and b = bottom of the ear
_EAR = {
    'outer': lambda t, b: [(0, b), (.02, b - .03), (.07, b + .03), (.115, b + .16), (.15, t - .14), (.155, t - .04),
                           (.12, t + .03), (.06, t + .02), (.015, t - .05), (0, t - .12)],
    'inner': lambda t, b: [(.02, t - .07), (.06, t - .02), (.10, t - .03), (.115, t - .10), (.09, b + .20), (.05, b + .08)],
    'tragus': lambda t, b: [(.02, t - .20), (.065, t - .16), (.07, t - .26), (.035, b + .15), (.05, b + .10)],
}

_NY = 161                                              # profile samples from chin (-1) to crown (+1)
_TAPS = (1. + np.cos(np.pi * np.arange(-6, 7) / 6.)) / 12.


def _bump2(x, cx, wx, y, cy, wy):
    """separable 2-D Gaussian bump exp(-((x-cx)/wx)^2 - ((y-cy)/wy)^2), one exp per point"""
    u = (x - cx) * (1. / wx)
    v = (y - cy) * (1. / wy)
    return np.exp(-(u * u + v * v))


def _profile(table, yy):
    """table [(y, value), ...] -> linear samples at yy (ends held), smoothed by the 13-tap raised cosine"""
    t = np.asarray(table, float)
    v = np.interp(yy, t[:, 0], t[:, 1])
    padded = np.concatenate([np.full(6, v[0]), v, np.full(6, v[-1])])
    out = np.zeros_like(v)
    for j, wgt in enumerate(_TAPS):
        out += wgt * padded[j:j + len(v)]
    return out


@njit(cache=True)
def _fill_tris(tris, mask, pad):
    """rasterise triangles (n, 3, 2) given in mask px: a pixel is set when its centre lies inside the triangle grown
    by `pad` px along every edge normal (so sub-pixel slivers at a fold still mark the pixels they run through)"""
    h, w = mask.shape
    ea = np.zeros(3); eb = np.zeros(3); ec = np.zeros(3)
    for t in range(tris.shape[0]):
        ar = ((tris[t, 1, 0] - tris[t, 0, 0]) * (tris[t, 2, 1] - tris[t, 0, 1])
              - (tris[t, 1, 1] - tris[t, 0, 1]) * (tris[t, 2, 0] - tris[t, 0, 0]))
        sg = 1. if ar >= 0. else -1.
        # edge half-planes a x + b y + c >= -pad, (a, b) a unit inward normal; zero-length edges impose nothing
        lo_x = 1e18; hi_x = -1e18; lo_y = 1e18; hi_y = -1e18
        for e in range(3):
            ax = tris[t, e, 0]; ay = tris[t, e, 1]
            bx = tris[t, (e + 1) % 3, 0]; by = tris[t, (e + 1) % 3, 1]
            lo_x = min(lo_x, ax); hi_x = max(hi_x, ax); lo_y = min(lo_y, ay); hi_y = max(hi_y, ay)
            dx = bx - ax; dy = by - ay; ln = math.sqrt(dx * dx + dy * dy)
            if ln < 1e-9:
                ea[e] = 0.; eb[e] = 0.; ec[e] = 0.
            else:
                ea[e] = -dy * sg / ln; eb[e] = dx * sg / ln; ec[e] = -(ea[e] * ax + eb[e] * ay)
        jx0 = max(0, int(math.floor(lo_x - pad))); jx1 = min(w - 1, int(math.ceil(hi_x + pad)))
        jy0 = max(0, int(math.floor(lo_y - pad))); jy1 = min(h - 1, int(math.ceil(hi_y + pad)))
        for iy in range(jy0, jy1 + 1):
            xl = float(jx0); xr = float(jx1); empty = False
            for e in range(3):
                a = ea[e]; rest = eb[e] * iy + ec[e] + pad          # need a x + rest >= 0
                if abs(a) < 1e-12:
                    if (a == 0. and eb[e] == 0.):
                        continue
                    if rest < 0.:
                        empty = True; break
                elif a > 0.:
                    xl = max(xl, math.ceil(-rest / a))
                else:
                    xr = min(xr, math.floor(-rest / a))
            if empty or xr < xl:
                continue
            for ix in range(int(xl), int(xr) + 1):
                mask[iy, ix] = 255


class Head:
    """head-shaped shell; keyword shape parameters (see DEF), kept in `k`"""

    def __init__(self, **kw):
        self.k = dict(DEF)
        self.k.update(kw)
        self.yy = np.linspace(-1., 1., _NY)
        self.A = _profile(self.k['a'], self.yy)
        self.F = _profile(self.k['f'], self.yy)
        self.B = _profile(self.k['b'], self.yy)
        self.pose(0, 0, 1)

    # ------------------------------------------------------------------ pose / projection
    def pose(self, cx, cy, s, yaw=0., pitch=0., roll=0., persp=.10):
        self.cx, self.cy, self.s = cx, cy, s
        self.yaw, self.pitch, self.roll, self.persp = yaw, pitch, roll, persp
        cyw, syw = math.cos(yaw), math.sin(yaw)
        cp, sp = math.cos(pitch), math.sin(pitch)
        cr, sr = math.cos(roll), math.sin(roll)
        about_y = np.array([[cyw, 0., syw], [0., 1., 0.], [-syw, 0., cyw]])
        about_x = np.array([[1., 0., 0.], [0., cp, sp], [0., -sp, cp]])
        about_z = np.array([[cr, sr, 0.], [-sr, cr, 0.], [0., 0., 1.]])
        self.R = about_z @ about_x @ about_y
        return self

    def P3(self, Q):
        """head-frame points (..., 3) -> screen px (..., 2)"""
        Q = np.asarray(Q, float)
        q = Q @ self.R.T
        g = self.s / (1. - np.clip(q[..., 2] * self.persp, -.5, .5))      # perspective gain times scale
        out = np.empty(q.shape[:-1] + (2,))
        np.multiply(q[..., 0], g, out=out[..., 0])
        out[..., 0] += self.cx
        np.multiply(q[..., 1], -g, out=out[..., 1])
        out[..., 1] += self.cy
        return out

    def depth(self, Q):
        Q = np.asarray(Q, float)
        return Q @ self.R[2]

    # ------------------------------------------------------------------ the surface
    def _tab(self, arr, y):
        return np.interp(y, self.yy, arr)

    def _mid(self, x, y):
        x = np.asarray(x, float); y = np.asarray(y, float)
        out = 0.
        for y0, sy, sx, amp in _RELIEF:
            out = out + amp * _bump2(x, 0., sx, y, y0, sy)
        return out

    def _sides(self, x, y):
        """cheekbone bulge minus eye-socket dent"""
        ax = np.abs(x)
        return (1.4 * self.k['cheek'] * _bump2(ax, .44, .20, y, -.22, .13)
                - 1.3 * self.k['socket'] * _bump2(ax, .40, .24, y, .02, .10))

    def z(self, x, y):
        x = np.asarray(x, float); y = np.asarray(y, float)
        p = self.k['p']
        a = self._tab(self.A, y); f = self._tab(self.F, y)
        u = np.clip(np.abs(x) / a, 0., .999)
        return f * (1. - u ** p) ** (1. / p) + self._sides(x, y) + self._mid(x, y)

    def P(self, xy, dz=0.):
        xy = np.asarray(xy, float)
        x, y = xy[..., 0], xy[..., 1]
        Q = np.stack(np.broadcast_arrays(x, y, self.z(x, y) + dz), -1)
        return self.P3(Q)

    def facing(self, x, y):
        e = .01
        gx = (self.z(x + e, y) - self.z(x - e, y)) / (2 * e)
        gy = (self.z(x, y + e) - self.z(x, y - e)) / (2 * e)
        n = np.array([-float(gx), -float(gy), 1.])
        n /= np.linalg.norm(n)
        return float(self.R[2] @ n)

    # ------------------------------------------------------------------ meshes and outlines
    def _jaw_phi(self, y):
        """per height: the shell angle at which the face shell meets the jaw-edge depth"""
        p = self.k['p']
        zj = np.interp(y, _JAW_Y, _JAW_Z)
        D = np.maximum(np.where(zj >= 0, self._tab(self.F, y), self._tab(self.B, y)), 1e-3)
        c = np.clip(zj / D, -1., .98)
        ac = np.abs(c)
        front = np.arctan2((1. - ac ** p) ** (1. / p), ac)
        back = np.pi / 2 + np.arcsin(np.minimum(-c, 1.))
        return np.where(c >= 0, front, back)

    def _mesh(self, y0, y1, half, ny=90, nf=90):
        p = self.k['p']
        y = np.linspace(y0, y1, ny)
        if half == 0:
            phi = np.broadcast_to(np.linspace(-np.pi, np.pi, nf)[None, :], (ny, nf))
        else:
            lim = np.minimum(np.pi / 2 * half, self._jaw_phi(y))
            phi = np.linspace(-1., 1., nf)[None, :] * lim[:, None]
        sn, cs = np.sin(phi), np.cos(phi)
        r = (np.abs(sn) ** p + np.abs(cs) ** p) ** (-1. / p)
        Y = np.broadcast_to(y[:, None], (ny, nf))
        a = self._tab(self.A, y)[:, None]
        D = np.where(cs >= 0, self._tab(self.F, y)[:, None], self._tab(self.B, y)[:, None])
        X = a * sn * r
        Z = D * cs * r + np.clip(cs, 0., 1.) * (self._mid(X, Y) + self._sides(X, Y))
        return np.stack([X, np.array(Y), Z], -1)

    def _sil(self, meshes, extra=()):
        from motor.ink import resample
        from motor.kit import contours
        proj = [self.P3(M) for M in meshes]
        extra = [np.asarray(e, float).reshape(-1, 2) for e in extra if e is not None and len(e) >= 3]
        pts = [q.reshape(-1, 2) for q in proj] + extra
        allp = np.vstack(pts)
        lo = allp.min(0) - 8.
        hi = allp.max(0) + 8.
        k = min(1., max(.5, 900. / (3.2 * float(self.s))))
        w, h = (np.ceil((hi - lo) * k)).astype(int) + 1
        mask = np.zeros((h, w), np.uint8)
        for q in proj:
            m = (q - lo) * k
            a, b = m[:-1, :-1], m[:-1, 1:]
            c, d = m[1:, 1:], m[1:, :-1]
            tris = np.concatenate([np.stack([a, b, c], -2).reshape(-1, 3, 2),
                                   np.stack([a, c, d], -2).reshape(-1, 3, 2)])
            _fill_tris(np.ascontiguousarray(tris), mask, .45)
        for e in extra:
            cv2.fillPoly(mask, [np.round((e - lo) * k * 16).astype(np.int32)], 255, cv2.LINE_8, 4)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
        cs = contours(mask.astype(np.float32) / 255.)
        if not cs:
            return np.zeros((0, 2))
        c = max(cs, key=len)
        return resample(np.asarray(c, float) / k + lo, 3.0)

    def face(self, top=.75):
        extra = [self.P3(self.nose_profile())] if abs(self.yaw) > .75 else []
        return self._sil([self._mesh(-1, top, 1.12)], extra)

    def skull(self):
        return self._sil([self._mesh(-.42, 1, 0)])

    # ------------------------------------------------------------------ features
    def nose_profile(self):
        w, yt, ytip, yb, d = self.k['nose']
        zc = lambda y: float(self.z(0., y))
        ym = (yt + ytip) / 2
        rows = [(.10, zc(.10) - .01), (yt, zc(yt) + .18 * d), (ym, zc(ym) + .55 * d), (ytip + .03, zc(ytip) + .93 * d),
                (ytip, zc(ytip) + d), (ytip - .03, zc(ytip) + .82 * d), (yb, zc(yb) + .30 * d), (yb - .05, zc(yb - .05))]
        return np.array([(0., y, z) for y, z in rows])

    def ear(self, side=1):
        from motor.ink import spl
        ex, et, eb, ez = self.k['ear']
        out = {}
        for name, pts in _EAR.items():
            uv = np.asarray(pts(et, eb), float)
            Q = np.stack([side * (ex + .95 * uv[:, 0]), uv[:, 1], ez - 1.55 * uv[:, 0]], -1)
            out[name] = spl(self.P3(Q), n=6)
        out['vis'] = float(self.R[2] @ np.array([side * .84, 0., .27]))
        return out

    def jaw(self, side=1):
        y = np.array([-.30, -.46, -.60, -.72, -.82, -.90, -.96, -.995])
        x = side * self._tab(self.A, y) * np.array([1.0, 1.0, 1.0, .985, .95, .85, .62, 0.])
        z = np.array([-.10, -.04, .04, .16, .32, .48, .58, .64])
        return self.P3(np.stack([x, y, z], -1))

    def under(self):
        throat = self.P3(np.array([(.42, -.60, -.18), (0., -.68, -.12), (-.42, -.60, -.18)]))
        return np.vstack([self.jaw(-1), self.jaw(1)[::-1][1:], throat])
