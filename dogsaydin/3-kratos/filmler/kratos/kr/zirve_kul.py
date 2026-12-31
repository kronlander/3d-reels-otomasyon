"""Her ash on the wind (k25).  A deterministic particle stream: every particle has a release frame, a source hand, a
leftward wind speed with gusts, a slow rise and a growing turbulence; position is a closed-form function of its age, so any frame
can be drawn alone.  Back-lit by the low sun the ash is PALE and glows: most of it is fine dust (soft dots), some small tumbling
flakes (motor.fx_air ASHF) in light grey-white with a warm rim, all of it warming and brightening as it crosses the sun, over a soft
dusty plume.  No dark chunks.  The stream thins out as the release rate falls and the oldest ash fades."""
import math
import numpy as np, cv2
from motor import W, H, hizli
from motor.paint import rgb, f32
from motor.ink import Cel
from motor.fx_air import ASHF, _tumble, _splat
from motor.karakter import rim as krim

PAL = dict(lit='#f6eee8', mid='#ddd3d2', back='#c6bcc2', hot='#fff2d8', warm='#ffd29a', plume='#e4d8d6')


class Stream:
    def __init__(self, r0, r1, n=3400, seed=7, top=400.):
        """r0..r1 = frames over which the hands let it go (the rate falls off toward r1); top = highest world y a particle may reach"""
        r = np.random.default_rng(seed); self.n = n; self.top = top
        u = r.random(n); self.t0 = r0 + (r1 - r0) * (1 - np.sqrt(1 - u)) ** 1.25           # most released early
        self.src = (r.random(n) < .30).astype(int)                                          # 0 = Kratos, 1 = the boy
        self.v0 = r.uniform(140, 280, n); self.acc = r.uniform(30, 100, n); self.up = r.uniform(25, 85, n)
        self.ph = r.uniform(0, 6.28, (n, 4)); self.w = r.uniform(.8, 2.4, (n, 2)); self.amp = r.uniform(.5, 1.3, n)
        q = r.random(n)
        self.size = np.where(q < .70, r.uniform(.9, 1.9, n), np.where(q < .97, r.uniform(2.2, 4.0, n), r.uniform(4.2, 6.0, n)))
        self.dust = self.size < 2.0
        self.spin = r.uniform(1.5, 4.5, n); self.rot = r.uniform(0, 6.28, (n, 3)); self.bend = r.uniform(0, .4, n)
        self.life = r.uniform(2.4, 4.6, n); self.near = r.random(n) < .38
        self.off = r.normal(0, 1, (n, 2)) * [9, 5]

    def pos(self, f, hands):
        """world positions (n, 2), age (s) and visibility 0..1 at frame f"""
        a = (f - self.t0) / 24.; ok = a >= 0; a = np.maximum(a, 0)
        h = np.asarray(hands, float)[self.src]
        gust = 1 + .25 * np.sin(.9 * (f / 24.) + self.ph[:, 3])
        x = h[:, 0] + self.off[:, 0] - (self.v0 * a + .5 * self.acc * a * a) * gust
        tb = (10 + 46 * a) * self.amp
        x = x + tb * .45 * np.sin(self.w[:, 0] * a * 2.2 + self.ph[:, 0])
        y = h[:, 1] + self.off[:, 1] - self.up * a + tb * .55 * np.sin(self.w[:, 1] * a * 2.0 + self.ph[:, 1]) + 8 * a * a * (self.amp - .9)
        y = np.maximum(y, self.top + 40 * np.sin(x * .004 + self.ph[:, 2]))                  # keep the calm sky clear
        vis = ok * np.clip(a / .12, 0, 1) * np.clip((self.life - a) / 1.2, 0, 1) * (1 - .35 * np.clip(a / self.life, 0, 1))
        return np.c_[x, y], a, vis

    @staticmethod
    def _field(sun, h=H, w=W, s=1):
        """sun proximity 0..1 on a (h, w) grid of step s"""
        ys = (np.arange(h, dtype=f32) * s)[:, None]; xs = (np.arange(w, dtype=f32) * s)[None, :]
        return np.exp(-((xs - sun[0]) ** 2 + (ys - sun[1]) ** 2) / (300. ** 2))

    def draw(self, img, f, hands, cam, sun, layer='near'):
        """composite the far or near half of the ash (and with 'far' the soft dusty plume) over img; hands are SCREEN points this
        frame, converted back to world through cam so the stream lives in the world"""
        Mi = cv2.invertAffineTransform(cam.M(1.)); hw = np.asarray(hands, float) @ Mi[:, :2].T + Mi[:, 2]
        P, a, vis = self.pos(f, hw); S = cam.pt(P, 1.); z = cam.z
        G = self._field(sun)[..., None]
        pale, hot, warm = rgb(PAL['lit']), rgb(PAL['hot']), rgb(PAL['warm'])
        if layer == 'far':                                                                  # the soft dusty plume behind everything
            ok = vis > .02
            if ok.any():
                k = np.nonzero(ok)[0]; buf = np.zeros((H // 4, W // 4))
                _splat(buf, S[k, 0] / 4, S[k, 1] / 4, (vis[k] * (.016 + .012 * self.amp[k])).astype(np.float64), (2.0 + 5.5 * a[k]) ** 2,
                       (4 + 6 * a[k]).astype(np.int64) + 2, 2.)
                pl = cv2.resize(cv2.GaussianBlur(buf.astype(f32), (0, 0), 1.4), (W, H), interpolation=cv2.INTER_LINEAR)
                pl = np.clip(pl, 0, .4)[..., None]
                col = rgb(PAL['plume']) * (1 - G) + warm * G
                img = img * (1 - pl * .5) + col * pl * .5 + pl * G * hot * .12            # dust over the sun glows a little
        sel = (vis > .02) & (self.near if layer == 'near' else ~self.near)
        if not sel.any(): return img
        # fine dust: soft pale dots, brighter and warmer near the sun
        d = np.nonzero(sel & self.dust)[0]
        if len(d):
            buf = np.zeros((H, W))
            sz = self.size[d] * z * (1.2 if layer == 'near' else .9)
            _splat(buf, S[d, 0], S[d, 1], (vis[d] * .8).astype(np.float64), (sz * .7) ** 2, (sz * 1.8).astype(np.int64) + 2, 3.)
            al = np.clip(buf.astype(f32), 0, 1)[..., None]
            col = pale * (1 - .5 * G) + hot * .5 * G
            img = img * (1 - al) + col * al + al * G * warm * .2
        # flakes: small tumbling ash shapes, light grey-white, warm-rimmed on the sun side, glowing as they cross it
        idx = np.nonzero(sel & ~self.dust)[0]
        if not len(idx): return img
        x0, y0 = np.floor(S[idx].min(0)).astype(int) - 30; x1, y1 = np.ceil(S[idx].max(0)).astype(int) + 30
        x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(W, x1), min(H, y1)
        if x1 - x0 < 4 or y1 - y0 < 4: return img
        C = Cel(x1 - x0, y1 - y0, x0, y0); glow = []
        lit, mid, back = rgb(PAL['lit']), rgb(PAL['mid']), rgb(PAL['back'])
        t = f / 24.
        for i in idx:
            sz = self.size[i] * z * (1.2 if self.near[i] else .9) * (.6 + .4 * min(1., a[i] / .4))
            Q, nz = _tumble(ASHF, S[i, 0], S[i, 1], sz, self.rot[i, 0] + self.spin[i] * t, self.rot[i, 1] + .7 * self.spin[i] * t, self.rot[i, 2] + .3 * t, self.bend[i])
            g = math.exp(-((S[i, 0] - sun[0]) ** 2 + (S[i, 1] - sun[1]) ** 2) / 300. ** 2)
            c = lit if nz > .15 else (mid if nz > -.45 else back)
            c = c * (1 - .55 * g) + hot * .55 * g
            C.fill(Q, np.clip(c, 0, 1), float(min(1., vis[i] * 1.05)))
            glow.append((S[i, 0], S[i, 1], vis[i] * (.05 + .30 * g) * (.6 + .4 * abs(math.sin(t * 5 + i))), sz))
        L = C.rgba()
        L = krim(L, 1.1 * z, .5 * z, PAL['warm'], .85, .4)                                 # warm rim on the side toward the sun
        if layer == 'near': L = cv2.GaussianBlur(L, (0, 0), .6)
        sub = img[y0:y1, x0:x1]; img[y0:y1, x0:x1] = hizli.ustune(sub, L)
        gl = np.array(glow); buf = np.zeros((H // 2, W // 2))
        _splat(buf, gl[:, 0] / 2, gl[:, 1] / 2, gl[:, 2].astype(np.float64), (gl[:, 3] * .9) ** 2, (gl[:, 3] * 1.5).astype(np.int64) + 2, 2.)
        li = cv2.resize(cv2.GaussianBlur(buf.astype(f32), (0, 0), .8), (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
        return img + li * warm * .6
