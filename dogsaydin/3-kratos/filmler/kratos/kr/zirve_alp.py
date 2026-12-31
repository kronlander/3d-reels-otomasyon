"""The golden-sun mountain plates of k24 (the climb) and k25 (the summit above the cloud sea).  All painted (motor.clouds banks,
the zirve_kit relief mountains, motor.paint.repaint), cached as cache/zirve_*.npy.  Plate px = world px + M (zirve_kit)."""
import math
import numpy as np, cv2
from motor import W, H, hizli
from motor.paint import rgb, f32, smooth, fbm, ramp, repaint, mottle, grid
from motor.ink import Cel, spl
from motor import clouds
from motor.comp import blur, screen, shaft
from motor.karakter import rim as krim
from . import zirve_kit as Z

M, PW, PH = Z.M, Z.PW, Z.PH


def P_(pts): return np.array([(x + M, y + M) for x, y in pts], float)
def R_(pts): return np.array([(x + M, y + M, h) for x, y, h in pts], float)


# ================================================================== k25: the summit at sunset
SUN25 = (700., 548.)
HZ25 = 606.                                                    # horizon of the cloud sea


def k25_sky():
    """sky with the low sun just above the cloud sea; calm top third (only the gradient and a light gouache texture)"""
    def mk():
        g = Z.sky_grad([(0, '#56649c'), (250, '#9a9cc3'), (450, '#e6c0ab'), (HZ25, '#ffdcb0')], sun=SUN25,
                       glow=(('#ffcf96', 640, .70), ('#ffe6c0', 240, .85), ('#fff6e6', 80, 1.)), seed=3, noise=10.)
        x, y = grid(PH, PW)
        # a few thin high streaks low in the sky, away from the centre top
        for (cx, cy, w_, h_, a) in ((260, 330, 420, 9, .35), (380, 372, 300, 6, .30), (1600, 300, 380, 8, .30), (1700, 350, 300, 6, .28), (1180, 440, 520, 7, .25), (300, 470, 360, 6, .22)):
            n = fbm(PH, PW, (160, 50), (1, .5), int(cx), aspect=4.)
            m = np.exp(-((y - cy - M - 8 * n) / h_) ** 2) * np.clip(1 - np.abs((x - cx - M) / w_) ** 2, 0, 1)
            lit = np.exp(-((x - SUN25[0] - M) / 700.) ** 2)
            col = Z.mix('#b8a6c2', '#ffd9b0', .35 + .65 * lit[..., None])
            g = g * (1 - (m * a)[..., None]) + col * (m * a)[..., None]
        g = repaint(np.clip(g, 0, 1.3), (34, 16), seed=5, density=.8, jit=(.004, .010, .012), op=.55, dry=.10)
        g = blur(g, 1.2)
        # the sun disc, after the paint so it stays round and hot
        sx, sy = SUN25[0] + M, SUN25[1] + M; d = np.hypot(x - sx, y - sy)
        disc = smooth(36, 31, d)[..., None]; g = g * (1 - disc) + rgb('#fff8ea') * 1.25 * disc
        return np.clip(g, 0, 1.6)
    return Z.cached('zirve_k25_sky', mk)


def k25_sea():
    """the cloud sea down to the frame bottom: rows of banks shrinking toward the horizon, back-lit by the sun (golden rims, lilac
    shade), a sun path of light on the tops under the sun.  -> RGBA plate"""
    def mk():
        floor = ramp(np.clip((grid(PH, PW)[1] - M - HZ25) / 480., 0, 1), [(0, '#f0cdb2'), (.3, '#c9b0bc'), (1, '#9a8cb0')])
        S = clouds.Sky(PH, PW, floor, light=(-.3, -.4, -.5), seed=13, layered=True)
        r = np.random.default_rng(4)
        rows = ((HZ25 + 4, 12, 150), (HZ25 + 14, 20, 210), (HZ25 + 32, 34, 290), (HZ25 + 62, 54, 400), (HZ25 + 106, 78, 540), (HZ25 + 180, 116, 700), (HZ25 + 290, 160, 880), (HZ25 + 430, 210, 1060))
        T = [clouds.tones('#ffe8c6', '#eab9a6', '#b89cb4', '#8e7fa0'), clouds.tones('#ffe2bc', '#dfae9f', '#a68eae', '#7a6f96'),
             clouds.tones('#fcdab2', '#d09f9c', '#927d9e', '#665c86'), clouds.tones('#f6d0aa', '#c29298', '#837194', '#554e78')]
        for k, (yb, hh, ww) in enumerate(rows):
            x = -240 + r.uniform(0, 160); ti = min(3, k // 2)
            while x < W + 280:
                dx = SUN25[0] - x; L = (float(np.clip(dx / 600., -1.2, 1.2)), -.35, -.55)
                S.bank(x + M, yb + M + r.normal(0, 3), ww * r.uniform(.8, 1.2), hh * r.uniform(.8, 1.2), T[ti], '#c4aebe', seed=40 + k * 17 + int(x) % 97,
                       detail=.4 + .05 * k, soft=.3 + k * .12, levels=2 if k < 5 else 3, pool=.25, lit=.18, half=.30, light=L, rim='#fff1d8', rim_amt=1., foot=.5)
                x += ww * r.uniform(.5, .72)
        out = S.paint(6, amt=.75)
        x, y = grid(PH, PW)
        # the floor between the banks and under them is the cloud deck itself: opaque below the horizon
        deck = smooth(HZ25 + M - 2, HZ25 + M + 6, y)
        A = np.maximum(S.A, deck); col = out * S.A[..., None] + floor * (1 - S.A[..., None])
        # sun path: the tops under the sun catch the light
        sp = np.exp(-((x - SUN25[0] - M) / (90 + .55 * np.clip(y - HZ25 - M, 0, None))) ** 2) * smooth(HZ25 + M - 4, HZ25 + M + 30, y) * np.exp(-np.clip(y - HZ25 - M, 0, None) / 330.)
        col = screen(col, (sp * S.cov * .55)[..., None] * rgb('#ffd9a0'))
        col = col + (sp * (1 - S.cov) * .18)[..., None] * rgb('#ffcf9a')
        return np.dstack([col * A[..., None], A]).astype(f32)
    return Z.cached('zirve_k25_sea', mk)


def k25_peaks():
    """far peaks standing out of the cloud sea (a massif on the left, one on the right), back-lit, deep in haze -> RGBA plate"""
    def mk():
        pal = dict(Z.SNOW, lit='#f6d2b8', half='#a88ea6', shade='#6f6894', deep='#5a5482', rlit='#b08a86', rhalf='#85708e', rshade='#655c86', rdeep='#4c466e', seam='#5e5680')
        out = np.zeros((PH, PW, 4), f32)
        for sd, sil, rid, hz in (
                (31, [(-80, 640), (20, 560), (110, 500), (180, 470), (232, 446), (270, 470), (330, 500), (395, 492), (440, 520), (520, 570), (600, 640)],
                 [[(232, 446, 70), (220, 540, 90), (200, 640, 100)], [(232, 446, 30), (20, 560, 20)], [(232, 446, 30), (395, 492, 30), (600, 640, 20)], [(395, 492, 50), (400, 640, 70)]], .60),
                (41, [(1330, 640), (1420, 590), (1500, 548), (1560, 520), (1610, 528), (1660, 492), (1706, 466), (1750, 486), (1820, 520), (1900, 560), (2040, 620), (2040, 640)],
                 [[(1706, 466, 70), (1690, 560, 90), (1680, 640, 100)], [(1706, 466, 30), (1560, 520, 25), (1330, 640, 20)], [(1706, 466, 30), (2040, 620, 20)], [(1560, 520, 50), (1540, 640, 60)]], .58)):
            S = Z.jag(P_(sil), sd, amp=3.5, step=18, low=HZ25 + M - 20)
            L = Z.mountain(S, [R_(q) for q in rid], sd, pal=pal, sun=(-.92, -.30, -.10), slope=.9, tilt=.25, rough=2.5, streak=1.5, sm=4., rockiness=.15,
                           haze='#b8a0b4', haze_amt=(440 + M, HZ25 + M, hz - .25, .85), n_gully=40, paint=(8, 4), rim=('#ffe8c8', 1.), th=(.0, .30, .62))
            out = hizli.kat4(out, L)
        return out
    return Z.cached('zirve_k25_peaks', mk)


EDGE25 = [(860, 948), (1000, 954), (1150, 952), (1300, 956), (1450, 950), (1600, 944), (1680, 930)]


def k25_summit():
    """the summit: snow plateau toward the camera (back-lit, wind ripples, a lit cornice edge), the rock flank dropping away on the
    left, a snow-capped outcrop on the right -> RGBA plate"""
    def mk():
        x, y = grid(PH, PW); X, Y = x - M, y - M
        plat = P_([(860, 948)] + EDGE25[1:] + [(1740, 880), (1810, 800), (1880, 760), (1990, 744), (2000, 1160), (560, 1160), (640, 1090), (740, 1020), (820, 970)])
        mp = Z.poly_mask(Z.jag(plat, 5, amp=2.5, step=26, low=1000 + M))
        # snow: warm grazing light near the edge, colder toward the camera; wind ripples (sastrugi)
        t = np.clip((Y - 940) / 200., 0, 1)
        col = ramp(t, [(0, '#f6d2bc'), (.25, '#d9bcc4'), (.6, '#a8a4c4'), (1, '#8d90b8')])
        rip = fbm(PH, PW, (60, 22), (1, .5), 9, aspect=5.)
        band = smooth(.25, .6, np.sin(Y * .09 + 3 * rip + X * .004) * .5 + .5) * smooth(960, 1000, Y)
        col = col * (1 - .10 * band[..., None]) + rgb('#ffe2c4') * (.10 * (1 - band) * (1 - t))[..., None]
        # the lit cornice lip along the edge (the sun is beyond it)
        ex = np.array([p[0] for p in EDGE25]); ey = np.array([p[1] for p in EDGE25]); eY = np.interp(X, ex, ey)
        lip = np.exp(-((Y - eY - 5) / 7.) ** 2) * (X > 850) * (X < 1700)
        col = col * (1 - lip[..., None] * .8) + rgb('#ffe9c8') * lip[..., None] * .8
        A = mp
        col = repaint(np.clip(col, 0, 1.2), (12, 6, 3), seed=21, lab=(mp > .5).astype(np.int32), density=1., jit=(.006, .016, .02), op=.85, dry=.12, aspect=4.)
        col = mottle(np.clip(col, 0, 1), .02, 22)
        L = np.dstack([col * A[..., None], A]).astype(f32)
        L = krim(L, 3.5, 2.2, '#ffe6c4', .9, .8)                  # sun-side rim on every top edge
        # the rock flank dropping away on the left and the snow-capped outcrop on the right: back-lit painted relief
        pal = dict(Z.SNOW, lit='#ffe2c4', half='#c4a6b6', shade='#7c7aa2', deep='#5c5a86', rlit='#a07e7e', rhalf='#6e5a74', rshade='#4a4462', rdeep='#34304c', seam='#3a3658')
        for sd, sil, rid, rk in ((9, [(540, 1170), (600, 1100), (680, 1040), (760, 992), (862, 950), (884, 992), (850, 1070), (820, 1170)],
                                  [[(862, 950, 40), (760, 1060, 60), (700, 1170, 70)], [(862, 950, 20), (560, 1150, 10)]], .45),
                                 (12, [(1630, 1010), (1690, 912), (1740, 872), (1790, 822), (1850, 784), (1905, 752), (1965, 736), (2010, 744), (2010, 1010)],
                                  [[(1965, 736, 60), (1840, 880, 80), (1740, 1010, 90)], [(1965, 736, 30), (1690, 912, 20)], [(1850, 784, 50), (1900, 1010, 70)]], .30)):
            Lr = Z.mountain(Z.jag(P_(sil), sd, amp=3.5, step=24), [R_(q) for q in rid], sd, pal=pal, sun=(-.9, -.45, .05), slope=.8, tilt=.35, rough=2., streak=1.5, sm=3.,
                            rockiness=rk - .25, rock_scale=(120, 40), n_gully=24, paint=(8, 4, 2.4), rim=('#ffe8c8', 1.), th=(.05, .36, .62))
            L = hizli.kat4(L, Lr)
        A = L[..., 3]
        # ink: the cornice edge, the outcrop, a few ripples
        C = Cel(PW, PH)
        C.line(P_(EDGE25), 2.4, '#3a3456', taper=(.1, .2), press=.4, seed=3, alpha=.7)
        for i in range(9):
            yy = 985 + i * i * 9; x0 = 900 + 60 * math.sin(i * 1.7) + i * 30; x1 = x0 + 220 + 40 * i
            C.line(spl(P_([(x0, yy), ((x0 + x1) / 2, yy - 5 - i), (x1, yy + 2)]), n=6), 1.2 + .2 * i, '#7d80aa', taper=(.4, .4), press=.4, seed=10 + i, alpha=.45)
        I = C.rgba(); L = L * (1 - I[..., 3:4]) + I * A[..., None]
        return L
    return Z.cached('zirve_k25_summit', mk)


# ================================================================== k24: the climb toward the highest peak
SUN24 = (330., 262.)
CREST24 = [(-80, 940), (140, 900), (330, 862), (500, 828), (640, 798), (780, 764), (900, 726), (1010, 680), (1110, 622), (1190, 566), (1262, 512)]


def crest24(x):
    c = np.array(CREST24, float); return np.interp(x, c[:, 0], c[:, 1])


def k24_sky():
    """golden low sun breaking through a cloud bank at the upper left, rays fanning out; cloud masses behind the peak"""
    def mk():
        g = Z.sky_grad([(0, '#4f5d92'), (300, '#8f8fb8'), (560, '#e9bfa6'), (760, '#ffd8aa')], sun=SUN24,
                       glow=(('#ffcf96', 700, .75), ('#ffe4b8', 260, .9), ('#fff6e4', 90, 1.)), seed=5, noise=14.)
        x, y = grid(PH, PW)
        S = clouds.Sky(PH, PW, g, light=(-.5, -.3, -.6), seed=17)
        T1 = clouds.tones('#ffe6c4', '#d8a8a4', '#8f7c9c', '#5f5680'); T2 = clouds.tones('#ffdcb4', '#c99a9e', '#7e6e94', '#544c76')
        # a long bank across the top left whose lower edge the sun breaks through; masses behind the peak on the right
        for (bx, by, bw, bh, T, sd) in ((120, 300, 900, 260, T1, 3), (620, 250, 760, 220, T1, 4), (1500, 520, 1100, 420, T2, 6), (1050, 470, 700, 300, T2, 7), (1900, 420, 700, 360, T2, 8)):
            dx = SUN24[0] - bx; L = (float(np.clip(dx / 500., -1.3, 1.3)), -.45, -.55)
            S.bank(bx + M, by + M, bw, bh, T, '#c9a6b0', seed=sd, detail=.8, levels=3, pool=.3, lit=.16, half=.28, light=L, rim='#fff0d6', rim_amt=1., foot=.45)
        img = S.paint(3, amt=.8)
        # the sun breaking through under the bank: hot core, then rays down-right
        sx, sy = SUN24[0] + M, SUN24[1] + M; d = np.hypot(x - sx, y - sy)
        core = np.exp(-(d / 46.) ** 2)[..., None]; img = img * (1 - core) + rgb('#fff6e8') * 1.3 * core
        for k, (a, wd, am) in enumerate(((.42, .05, .16), (.62, .07, .20), (.86, .05, .14), (1.08, .06, .15), (1.30, .04, .10), (.20, .035, .10))):
            L_ = 2600; p0 = np.array([sx, sy]); u = np.array([math.cos(a), math.sin(a)]); nrm = np.array([-u[1], u[0]])
            q = [p0 + nrm * 14, p0 - nrm * 14, p0 + u * L_ - nrm * L_ * wd, p0 + u * L_ + nrm * L_ * wd]
            m = shaft(PH, PW, q, 26, 30 + k, .5); img = screen(img, (m * am)[..., None] * rgb('#ffe2b0'))
        return np.clip(img, 0, 1.6)
    return Z.cached('zirve_k24_sky', mk)


def k24_far():
    """the far range and the valley of cloud below it, golden haze -> RGBA"""
    def mk():
        pal = dict(Z.SNOW, lit='#ffe2c2', half='#d4aeb0', shade='#9a90b4', deep='#7e7aa2', rlit='#b8948c', rhalf='#8e7894', rshade='#6e6690', rdeep='#585278', seam='#6a6290')
        out = np.zeros((PH, PW, 4), f32)
        for sd, sil, rid in ((51, [(-80, 780), (-40, 680), (40, 640), (110, 606), (170, 584), (230, 600), (300, 618), (370, 590), (440, 566), (500, 580), (570, 612), (660, 650), (760, 690), (880, 740), (900, 780)],
                              [[(440, 566, 50), (430, 680, 70), (420, 780, 80)], [(170, 584, 50), (160, 700, 70), (150, 780, 80)], [(440, 566, 30), (880, 740, 20)], [(170, 584, 30), (-40, 680, 20)],
                               [(300, 618, 30), (300, 780, 60)]]),):
            L = Z.mountain(Z.jag(P_(sil), sd, amp=4, step=18, low=760 + M), [R_(q) for q in rid], sd, pal=pal, sun=(-.80, -.45, .30), slope=.9, tilt=.25, rough=2.5, streak=1.5, sm=4.,
                           rockiness=.0, haze='#e2c0b6', haze_amt=(500 + M, 760 + M, .55, .90), n_gully=50, paint=(8, 4), rim=('#fff0d8', .9))
            out = hizli.kat4(out, L)
        # valley cloud: a soft bright floor of cloud in the gap below the range
        S = clouds.Sky(PH, PW, rgb('#e8c4b4'), light=(-.6, -.5, .3), seed=23, layered=True)
        r = np.random.default_rng(9)
        for k, (yb, hh, ww) in enumerate(((760, 60, 300), (800, 80, 380), (860, 110, 460), (940, 140, 560))):
            x = -150. + r.uniform(0, 100)
            while x < 1300:
                S.bank(x + M, yb + M + r.normal(0, 6), ww * r.uniform(.8, 1.2), hh * r.uniform(.8, 1.2), clouds.tones('#fff0dc', '#f0c8b4', '#c6a6b6', '#9a88a8'), '#e8c4b8',
                       seed=int(x) % 311 + 60 + 7 * k, detail=.5, soft=1., levels=2, pool=.4, lit=.3, half=.32, rim='#fff6e8', rim_amt=.8, foot=.5)
                x += ww * r.uniform(.5, .7)
        y = grid(PH, PW)[1]; floor = smooth(740 + M, 780 + M, y)
        fc = ramp(np.clip((y - 760 - M) / 300., 0, 1), [(0, '#e8c2b4'), (1, '#b4a2bc')])
        out = out * (1 - floor[..., None]) + np.dstack([fc, np.ones_like(y)]) * floor[..., None]
        L = S.layer(S.paint(8, amt=.6)); out = hizli.kat4(out, L)
        return out.astype(f32)
    return Z.cached('zirve_k24_far', mk)


def k24_peak():
    """the highest peak: a huge snow pyramid on the right, its left faces lit gold, the right in blue shade, a snow plume off the top -> RGBA"""
    def mk():
        sil = P_([(640, 1000), (760, 760), (860, 640), (960, 540), (1040, 452), (1110, 370), (1180, 290), (1240, 216), (1300, 152), (1336, 112), (1372, 140), (1420, 186),
                  (1490, 248), (1560, 300), (1640, 340), (1720, 372), (1800, 420), (1900, 470), (2010, 520), (2010, 1000)])
        rid = [R_([(1336, 112, 150), (1286, 250, 170), (1210, 450, 185), (1140, 640, 200), (1080, 900, 210)]),
               R_([(1336, 112, 60), (1110, 370, 50), (860, 640, 40), (640, 1000, 30)]),
               R_([(1336, 112, 60), (1560, 300, 50), (2010, 520, 30)]),
               R_([(1210, 450, 140), (1420, 600, 120), (1640, 900, 110)]),
               R_([(1286, 250, 120), (1500, 410, 100), (1800, 620, 90)]),
               R_([(1560, 300, 80), (1640, 520, 90), (1700, 900, 95)])]
        sj = Z.jag(sil, 3, amp=5, step=24, low=900 + M); sun = (-.75, -.48, .46)
        L = Z.mountain(sj, rid, 5, rockiness=-.42, n_gully=170, th=(-.04, .34, .56),
                       sun=sun, haze='#e8c6c0', haze_amt=(300 + M, 900 + M, .04, .40), paint=(10, 5, 2.6), rim=('#fff2dc', .9))
        return _rock_bands(L, sj, rid, sun)
    return Z.cached('zirve_k24_peak', mk)


RTOP24 = CREST24 + [(1340, 520), (1480, 640), (1700, 760), (2010, 860)]


def _rock_bands(L, sil, rid, sun, seed=41):
    """irregular rock bands on the k24 peak: diagonal along the faces, varied in length and thickness, broken by a few long snow
    couloirs down the fall line; fewer, bigger, warm shapes on the lit face, soft faint cool ones on the shade side"""
    m = Z.poly_mask(sil)
    r = np.random.default_rng(seed)
    def at_(a, q): return a[int(np.clip(q[1], 0, PH - 1)), int(np.clip(q[0], 0, PW - 1))]
    def noise1(n, sc):
        z_ = np.cumsum(r.normal(0, 1, n + 2 * sc)); z_ = np.convolve(z_ - z_.mean(), np.ones(sc) / sc, 'same')[sc:sc + n]
        return z_ / (np.abs(z_).max() + 1e-6)
    def ribbon(P, w):
        """an irregular rock band along P: wavy top under the snow, ragged lower edge, tapering ends -> (band, underside)"""
        n = len(P); T = np.gradient(P, axis=0); T /= np.hypot(*T.T)[:, None] + 1e-9; N = np.c_[-T[:, 1], T[:, 0]]
        N = N if N[:, 1].mean() > 0 else -N                                               # N points down the slope
        sv = np.linspace(0, 1, n); env = np.clip(np.sin(np.pi * sv), 0, 1) ** .55 * (1 + .45 * noise1(n, 7))
        jag_ = np.where(r.random(n) < .25, r.uniform(.3, .9, n), 0.)
        top = P - N * (w * .45 * env * (1 + .25 * noise1(n, 4)))[:, None]
        bot = P + N * (w * .55 * env * (1 + .5 * noise1(n, 3) + jag_))[:, None]
        mid = P + N * (w * .12 * env)[:, None]
        return np.vstack([top, bot[::-1]]), np.vstack([mid, bot[::-1]]), top
    # the two faces of the peak, split by the front arete: the sunlit face on the left, the shade side on the right
    S0 = (1336, 112); fa = [(1286, 250), (1210, 450), (1140, 640), (1080, 900)]
    faceA = P_([S0, (1300, 152), (1240, 216), (1180, 290), (1110, 370), (1040, 452), (960, 540), (860, 640), (760, 760), (640, 1000), (1080, 1000)] + fa[::-1])
    faceB = P_([S0] + fa + [(1080, 1000), (2010, 1000), (2010, 520), (1900, 470), (1800, 420), (1720, 372), (1640, 340), (1560, 300), (1490, 248), (1420, 186), (1372, 140)])
    def band_path(p, dip, half, left):
        d0 = np.array([-math.cos(dip), math.sin(dip)]) if left else np.array([math.cos(dip), math.sin(dip)]); bend = r.normal(0, .0025)
        ks = np.arange(-int(half / 6), int(half / 6) + 1)
        return np.array([p + d0 * 6. * k + np.array([-d0[1], d0[0]]) * bend * (6. * k) ** 2 / 6. for k in ks])
    Cl, Cs = Cel(PW, PH), Cel(PW, PH)
    for C, face, n, lit, yr in ((Cl, faceA, 7, True, (200, 560)), (Cs, faceB, 10, False, (250, 760))):
        fm = Z.poly_mask(face) * (m > .5); ys, xs = np.nonzero(fm[::4, ::4] > .99); ys, xs = ys * 4, xs * 4
        ok = (ys > yr[0] + M) & (ys < yr[1] + M); ys, xs = ys[ok], xs[ok]
        C.clip(face); made = 0; tries = 0
        while made < n and tries < 300:
            tries += 1; k = r.integers(len(xs)); p = np.array([xs[k], ys[k]], float)
            P = band_path(p, r.uniform(.32, .62), r.uniform(110, 300) if lit else r.uniform(70, 190), lit)
            cuts = [0] + sorted(r.integers(5, len(P) - 5, int(r.integers(0, 2 if lit else 3)))) + [len(P)]
            for a0, a1 in zip(cuts, cuts[1:]):
                Q = P[a0 + (2 if a0 else 0):a1]
                if len(Q) < 6: continue
                if lit:
                    w = r.uniform(20, 46) * (1 - .3 * ((p[1] - M) < 300))
                    band, under, top = ribbon(Q, w)
                    C.fill(band, '#7c5650'); C.fill(under, '#33283f', .9)
                    C.line(top, max(2., w * .15), '#e2b29a', taper=(.4, .5), press=.4, seed=int(r.integers(9999)), tremor=.4, alpha=.85)
                else:
                    band, under, top = ribbon(Q, r.uniform(9, 24)); C.fill(band, '#5a5884'); C.fill(under, '#46446e', .8)
            made += 1
        C.unclip()
    # long snow couloirs down the fall line: a groove (a soft shadow edge and a bright streak) that also cuts the bands
    K = Cel(PW, PH); G = Cel(PW, PH); xs_, ys_ = np.nonzero(m.T[::4, ::4] > .99); xs_, ys_ = xs_ * 4, ys_ * 4
    sel = (ys_ > 240 + M) & (ys_ < 520 + M); xs_, ys_ = xs_[sel], ys_[sel]
    for i in range(6):
        k = r.integers(len(xs_)); p = np.array([xs_[k], ys_[k]], float); side = 1. if p[0] > S0[0] + M else -1.
        d = np.array([side * r.uniform(.15, .40), 1.]); d /= np.hypot(*d); pts = [p.copy()]
        for _ in range(int(r.uniform(45, 85))):
            p = p + (d + r.normal(0, .06, 2)) * 6.
            if at_(m, p) < .9: break
            pts.append(p.copy())
        if len(pts) < 14: continue
        P = np.array(pts); w = r.uniform(10, 22)
        K.line(P, w, '#ffffff', taper=(.5, .3), press=.4, seed=i, tremor=.5)
        G.line(P + [-side * w * .45, 0], 3.2, '#6e74a4', taper=(.5, .4), press=.3, seed=i + 20, alpha=.6)
        G.line(P + [side * w * .15, 0], w * .45, '#fff6ec', taper=(.5, .4), press=.4, seed=i + 40, alpha=.5)
    cut = 1 - blur(K.rgba()[..., 3], 1.5)[..., None]
    Rl = blur(Cl.rgba(), .6) * cut; Rs = blur(Cs.rgba(), 1.8) * cut * .62
    L = L * (1 - blur(G.rgba(), 1.2)[..., 3:4] * m[..., None]) + blur(G.rgba(), 1.2) * m[..., None]
    y = grid(PH, PW)[1]; ha = (.04 + .36 * np.clip((y - 300 - M) / 600., 0, 1))[..., None]               # the same aerial haze as the plate
    for R in (Rs, Rl):
        R[..., :3] = R[..., :3] * (1 - ha) + rgb('#e8c6c0') * ha * R[..., 3:4]
        R *= m[..., None]
        L = hizli.kat4(L, R)
    a = L[..., 3:4]; col = np.clip(L[..., :3] / np.maximum(a, 1e-3), 0, 1)
    col = repaint(col, (6, 3), seed=seed + 3, lab=(m > .5).astype(np.int32), density=.9, jit=(.004, .010, .014), op=.55, dry=.08, aspect=3.6)
    return np.dstack([mottle(col, .010, seed + 4) * a, a]).astype(f32)


def k24_ridge():
    """the near ridge: a clean wind-carved snow face.  Its crest rises from the lower left to the peak's shoulder (the path): a sunlit
    top, a rounded cornice lip, blue shadow under the lip, then the face in a smooth shade gradient with a few soft sastrugi
    following the slope; footprints along the crest behind the two -> RGBA"""
    def mk():
        sil = P_(RTOP24 + [(2010, 1160), (-80, 1160)])
        m = Z.poly_mask(sil)
        x, y = grid(PH, PW); X, Y = x - M, y - M
        rt = np.array(RTOP24, float); top = np.interp(X, rt[:, 0], rt[:, 1]); d = Y - top
        sunlit = smooth(1310, 1250, X)                                                   # beyond the shoulder the edge turns from the sun
        # the face: blue shadow under the lip easing into a softer sky-lit blue lower down, a touch warmer toward the sun (left)
        face = ramp(np.clip(d / 620., 0, 1), [(0, '#55639a'), (.07, '#5f6ea2'), (.22, '#7886b8'), (.55, '#8e9ac6'), (1, '#8692c0')])
        face = face * (1 - .12 * smooth(900, -100, X)[..., None]) + rgb('#c4a8b8') * .12 * smooth(900, -100, X)[..., None]
        face = face * (1 + .025 * fbm(PH, PW, (220, 80), (1, .5), 17, aspect=.6)[..., None])
        # the shoulder's fall line splits the face into two planes: the right one turns from the light
        xl = 1262 + (Y - 512) * .10; rp = smooth(-25, 25, X - xl)[..., None] * (Y > 500)[..., None]
        face = face * (1 - .16 * rp) + rgb('#3e4a80') * .10 * rp
        # the sunlit top and the cornice lip (scalloped lower edge), only on the crest that faces the sun
        sc = 3.0 * np.sin(X / 23.) + 2.0 * np.sin(X / 9.3 + 1.)
        lit_top = (1 - smooth(6, 9, d)) * sunlit
        lip = (1 - smooth(13 + sc * .5, 17 + sc * .5, d)) * smooth(6, 9, d) * sunlit
        col = face
        col = col * (1 - lip[..., None]) + rgb('#f4d8c6') * lip[..., None]
        col = col * (1 - lit_top[..., None]) + rgb('#fff2e0') * lit_top[..., None]
        edge = (1 - smooth(4, 9, d)) * (1 - sunlit)                                       # the turned edge: a thin warm rim only
        col = col * (1 - edge[..., None] * .6) + rgb('#e8c4bc') * edge[..., None] * .6
        # sastrugi: soft wind ridges roughly parallel to the crest, a light upper lip over a soft blue shadow
        C = Cel(PW, PH); r = np.random.default_rng(23)
        for i in range(9):
            dd = r.uniform(70, 480)
            if i < 6: xa = r.uniform(-100, 760); xb = min(xa + r.uniform(220, 520), 1262 + (dd + 560 - 512) * .10 - 60)
            else: xa = r.uniform(1340, 1560); xb = xa + r.uniform(200, 380)
            if xb - xa < 120: continue
            xs = np.linspace(xa, xb, 90); ph = r.uniform(0, 6.3); amp = r.uniform(3, 8)
            ys = np.interp(xs, rt[:, 0], rt[:, 1]) + dd * (1 + .0002 * (xs - xa)) + amp * np.sin(xs / r.uniform(60, 120) + ph)
            P = np.c_[xs + M, ys + M]; t = np.linspace(0, 1, 90); fade = np.sin(np.pi * t) ** .7
            C.line(P, r.uniform(2.4, 3.8), '#b4c0e6', taper=(.45, .45), press=.3, seed=i, alpha=.75)
            C.line(P + [0, 3.6], r.uniform(3.0, 4.8), '#4a5688', taper=(.45, .45), press=.3, seed=i + 50, alpha=.42)
        S = blur(C.rgba(), 1.8); col = col * (1 - S[..., 3:4] * .85) + S[..., :3] * .85
        # footprints behind them along the crest, a trodden groove
        C = Cel(PW, PH); r = np.random.default_rng(4)
        xs = np.linspace(-60, 525, 400); C.line(np.c_[xs + M, crest24(xs) + 14.5 + M], 5., '#c8b4b8', taper=(0, .3), press=.2, alpha=.45, seed=3)
        for big, step, dy, rx, ry, x0 in ((1, 27., 15., 5.6, 2.1, 520.), (0, 17.5, 13., 3.8, 1.5, 512.)):
            px = x0 - r.uniform(4, 10); i = 0
            while px > -60:
                py = crest24(px) + dy + (1.6 if i % 2 else -1.4) * (1 + big) + r.normal(0, .5)
                C.fill(ell(px + M, py + M, rx, ry, 10), '#8a82a6', .8); C.fill(ell(px + M + .8, py + M + ry * .55, rx * .8, ry * .45, 8), '#fff4e4', .6)
                px -= step * r.uniform(.85, 1.15); i += 1
        I = C.rgba(); col = hizli.ustune(col, I)
        col = repaint(np.clip(col, 0, 1.2), (8, 4), seed=29, lab=(m > .5).astype(np.int32), density=.8, jit=(.004, .008, .010), op=.7, dry=.06, aspect=5.)
        col = mottle(np.clip(col, 0, 1), .010, 31)
        L = np.dstack([col * m[..., None], m]).astype(f32)
        return krim(L, 2.4, 2.0, '#fff0dc', .9, .6)
    return Z.cached('zirve_k24_ridge', mk)


def ell(cx, cy, rx, ry, n=12):
    t = np.linspace(0, 2 * math.pi, n, endpoint=False); return np.c_[cx + rx * np.cos(t), cy + ry * np.sin(t)]
