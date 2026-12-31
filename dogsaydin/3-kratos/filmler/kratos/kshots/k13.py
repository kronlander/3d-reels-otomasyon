"""k13  "Bir savaşta, hayatını savaş tanrısına adıyorsun."  Battlefield at dusk, low camera, medium close-up.  Kratos (adult, tan,
goatee, full tattoo, grit and sweat: beaten) fills the right half from the chest up, on his knees (implied: the camera is low and
the king looms over him).  The barbarian king fills the left third, dark against the bright dusk: his snarling face in profile under a
horned helm, a braided grey beard, pelts, a bare arm and a fist round the haft of an iron war hammer held up over them both.
Kratos starts head down, breathing hard (pain / grief); from "hayatını" he lifts it, then throws it back (f28-40) into a roar at
the sky.  On "tanrısına" the heavy smoke ceiling over him RIPS open: torn cloud edges glowing, molten red-gold light pouring down
through the gap in shafts, embers falling, the red light landing on his upturned face; one shake, fast decay.  Slow push.  No gore."""
import math
import numpy as np, cv2
from motor import W, H
from motor.paint import rgb, f32, smooth, grid, fbm, ramp
from motor.comp import blur, ease, shaft
from motor.kit import shake
from motor.fx_core import put, FX, h1, noise, glow_poly
from motor.fx_fire import embers
from motor.fx_air import mist, ash
from kr.zaman import LEN, LINE, START, FPS, at
from kr.set_kit import cached, over
from kr import kratos as KR
from kr import tanri_kit as TK, tanri_savas as SV, kral_sahne as KRAL

FP = dict(rim='#b8140a', body='#ff4a1a', amber='#ff8a2a', hot='#ffd27a', core='#fff3c8', ink='#3a0606', dark='#1c0506', maroon='#4a0f0c')
DUSK = dict(key=(-.86, .16, .34), t0=.10, t1=.62, base='#ecbea2', shade='#6e4a64', deep='#2c1a28', gain=(1.30, 1.10, .96), rim='#ffd6a8', rim2='#e0703a',
            cool='#4a3a66', cool_amt=.45, rim_amt=1.0, line='#1b0d10', spec='#fff0d8')
GOD = dict(key=(.22, .92, .32), t0=.06, t1=.52, base='#ffbe9e', shade='#7a2838', deep='#3a0c14', gain=(1.50, 1.06, .88), rim='#ffe6a8', rim2='#ff3a12',
           cool='#5a2242', cool_amt=.35, rim_amt=1.3, line='#1b0606', spec='#fff2d6')
KX, KY, KS = 1185., 470., 166.                              # Kratos: between the eyes (world px, untilted frame), px per unit
TILT = 230.                                                 # the plates sit this much lower: low camera, horizon near the frame bottom
RIPC, RIPA = (1230., 120.), -.18                            # the rip: centre (untilted frame), angle of its long axis


def edge_noise(n, seed, teeth=.35):
    """irregular lip profile along n samples: smooth multi-octave wander plus a few sharp teeth"""
    r = np.random.default_rng(seed); x = np.linspace(0, 1, n); o = np.zeros(n)
    for k, a in ((5, .5), (13, .3), (31, .18)):
        g = r.standard_normal(k + 3); o += a * np.interp(x * (k + 1), np.arange(k + 3), g)
    for _ in range(int(n / 9)):
        i = r.integers(1, n - 1); w = r.uniform(.8, 2.2); o += r.choice((-1, 1)) * r.uniform(.4, 1.0) * teeth * np.exp(-((np.arange(n) - i) / w) ** 2)
    return o


class Shot:
    id = 'k13'; n = LEN['k13']; finish = dict(bloom=.36, bloom_thr=.72, vig=.24, grain=.013, soft=.12, halation='#ffc0a0')

    def setup(self):
        self.sky = cached('k13_sky2', SV.sky2); self.far = cached('k13_far', SV.far); self.gr = cached('k13_ground', SV.ground); self.fg = cached('k13_fg', SV.fg)
        self.T = at('k13', 10, 'tanrısına'); self.HY = at('k13', 10, 'hayatını')
        self.x, self.y = grid()
        self.sm = fbm(H // 2, W // 2, (160, 60, 22), (1, .55, .3), 61, aspect=2.5)
        self.churn = fbm(512, 512, (90, 34, 12), (1, .5, .25), 67, aspect=1.6)
        n = 180; e = edge_noise(n + 40, 23, teeth=1.1); w = np.linspace(0, 1, 40)        # closed lip profile (ends blended)
        e[:40] = e[:40] * w + e[n:n + 40] * (1 - w); self.lip = e[:n]

    # ---------------------------------------------------------------- timing
    def god(self, f):
        g = TK.ramp_t(f, self.T - 1, self.T + 7)
        return g * (1 + .06 * math.sin(f * 1.3) + .04 * math.sin(f * 3.1 + 1))

    def cams(self, f):
        """slow eased push toward Kratos, a small tilt up as he throws his head back, breathing drift; one shake on the rip"""
        u = f / (self.n - 1.); p = .4 * u + .6 * float(ease(u)); T = self.T
        z = 1 + .05 * p; dx = 26 * p; up = 34 * TK.ramp_t(f, 26, 46) + 10 * u
        br = (1.0 * math.sin(f * .17), .7 * math.sin(f * .13 + 2.))
        sh = shake(f, 15., 7, 2.6, T) if f >= T else np.zeros(2)
        def cam(k, tl=0.): return TK.TCam(1 + (z - 1) * k, 960 + dx * k + br[0] * k - sh[0], 540 - tl - up * k + br[1] * k - sh[1])
        out = {k: cam(v, TILT) for k, v in dict(sky=.3, far=.45, gr=.7, fg=1.3).items()}
        out.update({k: cam(v) for k, v in dict(rip=.3, kr=1.0, king=1.2).items()})
        return out

    # ---------------------------------------------------------------- the rip
    def rip_poly(self, f, cam):
        a = f - (self.T - 1)
        if a < 0: return None
        gl = float(ease(min(1., a / 4.))); gs = float(ease(min(1., a / 7.))) * (1 + .05 * math.sin(f * .7))
        A_ = (540 * gl + 20) * cam.z; B_ = (128 * gs + 8) * cam.z; c = cam.spt(RIPC)
        th = np.linspace(0, 2 * math.pi, len(self.lip), endpoint=False)
        r = 1 / np.sqrt((np.cos(th) / A_) ** 2 + (np.sin(th) / B_) ** 2) * (1 + .36 * self.lip)
        ca, sa = math.cos(RIPA), math.sin(RIPA)
        P = np.c_[r * np.cos(th), r * np.sin(th)]
        return c + np.c_[P[:, 0] * ca - P[:, 1] * sa, P[:, 0] * sa + P[:, 1] * ca], c, A_, B_

    def rip(self, img, cov, f, cam):
        """cut the rip into the smoke ceiling: molten red-gold sky inside (churning, white-hot at the core), a hot lip on the torn,
        toothed cloud edges, the cloud undersides around it glowing red.  -> (img, light, (poly, c, A, B)) or (img, None, None)"""
        R_ = self.rip_poly(f, cam)
        if R_ is None: return img, None, None
        P, c, A_, B_ = R_; X, Y = self.x, self.y; t = (f // 2) / 12.
        x0, y0 = np.floor(P.min(0) - 140).astype(int); x1, y1 = np.ceil(P.max(0) + 140).astype(int)
        x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
        if x1 - x0 < 4 or y1 - y0 < 4: return img, None, None
        m = np.zeros((y1 - y0, x1 - x0), np.uint8); cv2.fillPoly(m, [np.round((P - [x0, y0]) * 4).astype(np.int32)], 255, cv2.LINE_AA, 2)
        dist = cv2.distanceTransform((m > 127).astype(np.uint8), cv2.DIST_L2, 5); dm = max(1., float(dist.max()))
        mf = m.astype(f32) / 255.
        oy, ox = int(t * 55) % 512, int(t * 31) % 512                         # the noise is not periodic: rolling it left a straight seam at row oy
        ch = np.pad(self.churn, ((oy, 0), (ox, 0)), mode='reflect')[:512, :512]  # (and column ox); mirrored fire flows in from the edge instead
        ch = cv2.resize(ch, (x1 - x0, y1 - y0))
        v = np.clip(dist / dm * .95 + .26 * (ch - .5), 0, 1)
        inside = ramp(v, [(0, '#5a0604'), (.06, '#a8140a'), (.20, '#e8300e'), (.40, '#ff6a20'), (.62, '#ffa848'), (.82, '#ffe0a0'), (1, '#fff8e8')]) * 1.25
        sub = img[y0:y1, x0:x1]; cv_ = cov[y0:y1, x0:x1]
        # torn cloud edges: a burnt dark band, then the glowing red underside of the clouds round the gap
        ring = np.clip(cv2.dilate(mf, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))) - mf, 0, 1); ring = cv2.GaussianBlur(ring, (0, 0), 3)
        sub = sub * (1 - .55 * ring[..., None]) + ring[..., None] * rgb('#4a0806') * .5
        gl = cv2.GaussianBlur(mf, (0, 0), 46) * (1 - mf)
        sub = sub + (gl * (.35 + 1.2 * cv_))[..., None] * rgb('#ff4a1a') * 1.1
        sub = sub * (1 - mf[..., None]) + inside * mf[..., None]
        lip = np.clip(cv2.dilate(mf, np.ones((5, 5), np.uint8)) - mf, 0, 1)
        sub = sub + cv2.GaussianBlur(lip, (0, 0), 1.2)[..., None] * rgb('#ffb060') * 1.3
        img = img.copy(); img[y0:y1, x0:x1] = sub
        g = TK.ramp_t(f, self.T - 1, self.T + 5)
        li = glow_poly([P], '#ff3a10', (60, 320), (.9, .8), amt=1.25 * g) + glow_poly([P], '#ffc070', (14, 70), (.7, .4), amt=.8 * g)
        if f - (self.T - 1) <= 1: li = li + glow_poly([P], '#ffffff', (90, 420), (.9, .9), amt=1.0)
        img = img + li * smooth(1080, 300, Y)[..., None] * .5
        return img, li, R_

    # ---------------------------------------------------------------- Kratos
    def pose(self, f):
        T, HY = self.T, self.HY
        b0 = max(HY + 2, T - 16); lift = TK.ramp_t(f, HY - 2, b0); back = TK.ramp_t(f, b0, b0 + 12)      # tied to the voice: 28 and 40 in the estimated cut
        t = f / 24.; bth = math.sin(2 * math.pi * t * .62); heave = 1 - .6 * back
        tr = (h1(5, f // 2) - .5) * .012 * TK.ramp_t(f, T - 2, T + 2)
        pitch = -.32 + .10 * lift + .60 * back + .02 * bth * heave + tr; yaw = -.20 + .05 * back; roll = .06 - .03 * lift - .04 * back
        e0 = KR.ex({'pain': .5, 'grief': .5}); e0['lid'] = .22; e0['mo'] = .16 + .08 * bth; e0['teeth'] = .3
        e = KR.ex(e0, 'glare', lift)
        e = KR.ex(e, 'rage', back)
        if f >= T: e['mo'] = min(1., e['mo'] + .05 * math.sin(f * 2.1))
        blink = float(np.interp(f, [9, 11, 14], [0, 1, 0]))
        bp = (-.14, -.10 + .05 * lift + .10 * back + .015 * bth * heave, .03 - .03 * back)
        up = TK.lerp3((.30, -1., .12), (.46, -1., .02), back); fo = TK.lerp3((.12, -1., .36), (.28, -1., .18), back)
        return dict(yaw=yaw, pitch=pitch, roll=roll, expr=e, blink=blink, body_pose=bp, up=up, fore=fo, back=back, lift=lift,
                    dy=26 * (1 - lift) - 14 * back + 3 * bth * heave, breath=(.5 + .5 * bth) * heave)

    def kratos(self, f, cam, god):
        p = self.pose(f); cx, cy = cam.spt((KX, KY + p['dy'])); s = KS * cam.z
        L = TK.lmix(DUSK, GOD, min(1., god))
        if True:                                                             # the bust's own heavy shoulders (as the hook's k3)
            d = KR.draw(cx, cy, s, p['yaw'], p['pitch'], p['roll'], f=f, era='greek', skin=0., tat=1., beard='goatee', expr=p['expr'], blink=p['blink'],
                        light=L, body='bust', scar=True, seed=4, body_pose=p['body_pose'], grit=1., sweat=.75 * (1 - .5 * p['back']), breath=p['breath'], persp=.10)
        return d['layers'], d, p

    # ---------------------------------------------------------------- the king (left third, closest to the camera)
    def king(self, f, cam, god):
        """sculpted and cel-painted per frame (kr/kral_sahne): snarling in profile over Kratos, the hammer held up over them both; the dusk
        behind him rims him, then the red fire from the rip; he recoils on the tear and turns his face up to it"""
        return KRAL.draw(f, cam.spt, cam.z, self.T, self.n, min(1., god))

    # ---------------------------------------------------------------- frame
    def frame(self, f):
        f = int(f); C = self.cams(f); god = self.god(f); g1 = min(1., god); t = f / 24.; X, Y = self.x, self.y; T = self.T
        sk = C['sky'].plate(self.sky, SV.M, SV.TOP); img = sk[..., :3].copy(); cov = sk[..., 3]
        if g1 > 0: img = img * (1 - .25 * g1) + (smooth(800, 0, Y) * cov * .22 * g1)[..., None] * rgb('#ff4a1a')     # the whole ceiling reddens
        img, rli, R_ = self.rip(img, cov, f, C['rip'])
        img = over(img, C['far'].plate(self.far, SV.M, SV.TOP, cv2.BORDER_CONSTANT))
        img = over(img, C['gr'].plate(self.gr, SV.M, SV.TOP, cv2.BORDER_REPLICATE))
        a = cv2.remap(self.sm, np.mod(X[::2, ::2] / 2 - 14 * t, W // 2 - 1).astype(f32), (Y[::2, ::2] / 2).astype(f32), cv2.INTER_LINEAR)
        a = cv2.resize(smooth(-.2, 1.1, a).astype(f32), (W, H)); hz = C['gr'].spt((0, SV.HZ))[1]
        band = smooth(hz - 260, hz - 40, Y) * smooth(hz + 200, hz + 40, Y)
        m = (a * band * .45)[..., None]; sc = rgb('#b0684e') * (1 - g1) + rgb('#c8402a') * g1
        img = img * (1 - m) + m * sc
        img = put(img, mist(f, seed=3, y0=hz - 60, y1=1080, col='#7a4a48' if g1 < .5 else '#8a3a30', amt=.18, speed=40., bands=4, scale=380.))
        # Kratos
        lay, d, p = self.kratos(f, C['kr'], god)
        for L in lay: img = over(img, L)
        # the rip's light pouring down: shafts onto him and the field, the red falling on his upturned face
        if R_ is not None and g1 > 0:
            P, c, A_, B_ = R_; hd = d['head'].mean(0)
            ca, sa = math.cos(RIPA), math.sin(RIPA)
            for i, (o, wsrc, tx, wdst, col, amp) in enumerate(((-.55, 36, -330, 150, '#ff5a2a', .20), (-.15, 52, -40, 230, '#ffb060', .26), (.22, 40, 150, 190, '#ff7a3a', .22),
                                                              (.55, 30, 420, 160, '#ff5a2a', .16))):
                src = c + np.array([ca, sa]) * A_ * o + np.array([-sa, ca]) * B_ * .45
                dst = np.array([hd[0] + tx * C['kr'].z, 1120.])
                q = [(src[0] - wsrc, src[1]), (src[0] + wsrc, src[1]), (dst[0] + wdst, dst[1]), (dst[0] - wdst, dst[1])]
                sh_ = shaft(H, W, q, 34, seed=i + 3, streak=.55) * amp * .7 * (1 + .15 * math.sin(f * .5 + i * 1.7))
                img = img + (sh_ * g1)[..., None] * rgb(col)
            fc = np.exp(-(((X - hd[0]) / 260.) ** 2 + ((Y - hd[1] + 40) / 220.) ** 2)) * d['mask'] if d.get('mask') is not None else 0.
            img = img + (np.asarray(fc) * .18 * g1)[..., None] * rgb('#ff6a3a')
        # the king over all of it, closest to the camera
        K = self.king(f, C['king'], god); img = over(img, K); pre = img
        # embers: drifting up from the field; after the rip, falling out of the gap
        img = put(img, embers(f, 40, 5, box=(0, 300, W, 1080), wind=(-40., -90.), pal=FP, near=.10, size=.8, life=2.6, gain=.7))
        if R_ is not None:
            c = R_[1]; bx = (int(c[0] - 420), int(c[1] - 40), int(c[0] + 420), int(c[1] + 160))
            img = put(img, embers(f - T + 1, 110, 9, box=bx, wind=(-30., 300.), pal=FP, near=.14, size=1.1, life=1.6, gain=1.3 * g1))
        img = put(img, ash(f, 50, seed=7, wind=(-70., 20.), size=(2, 8), glow=.2))
        img = pre + (img - pre) * (1 - .85 * K[..., 3:4])                     # he is nearer than they are: no ember parks on his face
        img = over(img, C['fg'].plate(self.fg, SV.M, SV.TOP, cv2.BORDER_CONSTANT))
        if f - (T - 1) in (0, 1):                                            # the split: one frame of hot light
            img = img * .85 + rgb('#ff8a5a') * (.24 if f == T - 1 else .12)
        return np.clip(img, 0, 4.).astype(f32)
