"""k20, the northern home at dusk.  Painted plates (cached cache/zirve_k20_*.npy): the dusk sky with an afterglow, snowy
mountains in alpenglow beyond a fjord, the dark snowy pine forest around a clearing, the timber house (gable front with the door,
the long side with two warm windows, a heavy snow roof, a stone chimney), a path trodden to the door, foreground pines out of focus.
The door (closed -> open), the light spill, the windows' glow, smoke and snow are per frame in kshots/k20.py.
Plate px = world px + M (zirve_kit)."""
import math
import numpy as np, cv2
from motor import W, H, hizli
from motor.paint import rgb, f32, smooth, fbm, ramp, repaint, mottle, grid
from motor.ink import Cel, spl
from motor.kit import outline
from motor.comp import blur, bokeh
from motor import clouds
from motor.karakter import rim as krim
from kr.el_forest import pine
from . import zirve_kit as Z

M, PW, PH = Z.M, Z.PW, Z.PH
INK = '#141a2a'


def P_(pts): return np.array([(x + M, y + M) for x, y in pts], float)
def R_(pts): return np.array([(x + M, y + M, h) for x, y, h in pts], float)


GROUND = 772.                      # the house stands here (world y of the front wall's foot)
DOOR = (812., 576., 902., GROUND)  # door opening x0, y0 (top), x1, y1
FRONT = (632., 1088.)              # front gable wall x0, x1
EAVE = 612.                        # front wall top (eaves)
RIDGE = (860., 392.)               # gable apex
SIDE_X1, SIDE_TOP1, SIDE_BOT1 = 1352., 600., 728.     # the far end of the long side wall (receding)
WIN = [(1150., 642., 1196., 690.), (1252., 640., 1290., 684.)]      # side windows (x0, y0, x1, y1), a bit squashed by perspective
LOFT = (836., 486., 884., 530.)


def sky():
    def mk():
        g = Z.sky_grad([(0, '#27325a'), (180, '#3e4c7c'), (330, '#6a77a6'), (430, '#c49aa6'), (500, '#f0b090')], sun=(1180, 520),
                       glow=(('#ffb88a', 640, .45), ('#ffd0a0', 220, .45)), seed=11, noise=12.)
        S = clouds.Sky(PH, PW, g, light=(.6, .7, -.2), seed=19)
        T = clouds.tones('#f2a896', '#a4789a', '#5e5884', '#3e3e66')
        for (bx, by, bw, bh, sd) in ((260, 250, 700, 120, 3), (1500, 210, 820, 150, 4), (900, 150, 600, 90, 5)):
            S.bank(bx + M, by + M, bw, bh, T, '#6a6890', seed=sd, detail=.5, tiers=2, levels=2, pool=.2, lit=.12, half=.24, rim='#ffc2a0', rim_amt=.8, foot=.5, soft=.8)
        img = S.paint(4, amt=.7)
        x, y = grid(PH, PW); r = np.random.default_rng(5)                   # the first stars, high up
        for i in range(70):
            sx, sy = r.uniform(0, PW), r.uniform(0, 300) ** 1.0
            if S.cov[int(sy), int(sx)] > .2: continue
            a = r.uniform(.2, .7) * (1 - sy / 320.)
            cv2.circle(img, (int(sx * 4), int(sy * 4)), int(r.uniform(2, 5)), (a * .9 + .1, a * .9 + .1, a + .1), -1, cv2.LINE_AA, 2)
        return np.clip(img, 0, 1.4)
    return Z.cached('zirve_k20_sky', mk)


def mountains():
    """the far range beyond the fjord in alpenglow (warm tops, blue shade) and the fjord water reflecting the afterglow -> RGBA"""
    def mk():
        pal = dict(Z.SNOW, lit='#f6b49a', half='#b48ea6', shade='#5c6894', deep='#45507c', rlit='#9a6a6a', rhalf='#6a5272', rshade='#3c3e62', rdeep='#2a2a48', seam='#30365a')
        out = np.zeros((PH, PW, 4), f32)
        for sd, sil, rid in ((61, [(-80, 520), (-40, 420), (60, 380), (150, 330), (230, 300), (300, 330), (380, 360), (460, 340), (540, 372), (640, 420), (720, 470), (760, 520)],
                              [[(230, 300, 60), (220, 420, 80), (210, 520, 90)], [(460, 340, 40), (450, 520, 70)], [(230, 300, 30), (-40, 420, 20)], [(230, 300, 30), (460, 340, 30), (760, 520, 20)]]),
                             (67, [(1180, 520), (1260, 470), (1330, 420), (1400, 372), (1450, 334), (1490, 302), (1540, 326), (1610, 350), (1700, 340), (1800, 380), (2040, 430), (2040, 520)],
                              [[(1490, 302, 60), (1480, 420, 80), (1470, 520, 90)], [(1700, 340, 40), (1710, 520, 70)], [(1490, 302, 30), (1260, 470, 20)], [(1490, 302, 30), (2040, 430, 20)]])):
            L = Z.mountain(Z.jag(P_(sil), sd, amp=4, step=18, low=500 + M), [R_(q) for q in rid], sd, pal=pal, sun=(.80, -.30, .30), slope=.9, tilt=.25, sm=4.,
                           rockiness=.0, haze='#7a7aa4', haze_amt=(380 + M, 520 + M, .10, .55), n_gully=50, paint=(8, 4), rim=('#ffc8a8', .7))
            out = hizli.kat4(out, L)
        # the fjord: a band of still water with the afterglow and the dark shore line
        x, y = grid(PH, PW); Y = y - M
        wm = smooth(508, 514, Y) * (1 - smooth(560, 566, Y))
        wc = ramp(np.clip((Y - 510) / 55., 0, 1), [(0, '#e8a890'), (.5, '#b08ca8'), (1, '#6a6c98')])
        ref = np.exp(-((x - M - 1180) / 260.) ** 2)[..., None] * .35
        wc = wc * (1 - ref) + rgb('#ffcca8') * ref
        st = .5 + .5 * np.sin(Y * 1.9 + fbm(PH, PW, (80, 20), (1, .5), 3, aspect=8.) * 3)
        wc = wc * (1 + .05 * (st[..., None] - .5))
        shore = smooth(500, 507, Y) * (1 - smooth(512, 516, Y))
        C = Cel(PW, PH); rr = np.random.default_rng(66)
        for tx in np.sort(rr.uniform(-60, 2000, 260)):
            ht = rr.uniform(12, 30); bx = tx + M; by = 511 + M + rr.uniform(-2, 2)
            C.fill(np.array([(bx - ht * .2, by), (bx, by - ht), (bx + ht * .2, by)]), '#2e3454')
        wl = np.dstack([wc * wm[..., None], wm])
        out = hizli.kat4(out, wl)
        out[..., :3] = out[..., :3] * (1 - shore[..., None] * .6) + rgb('#2c2e4c') * shore[..., None] * .6 * out[..., 3:4]
        T_ = blur(C.layer(PH, PW), .6); out = hizli.kat4(out, T_)
        return out.astype(f32)
    return Z.cached('zirve_k20_mtn', mk)


def forest():
    """the snowy clearing, the near bank of the fjord with a few pines, the dark forest masses at both sides -> RGBA (opaque below the shore)"""
    def mk():
        x, y = grid(PH, PW); X, Y = x - M, y - M
        # snow ground: the near bank under the trees, the clearing toward the camera, in cold dusk shade (darker toward us)
        gm = smooth(556, 562, Y)
        gc = ramp(np.clip((Y - 560) / 520., 0, 1), [(0, '#8c98c0'), (.25, '#8290ba'), (.6, '#6e7caa'), (1, '#56628e')])
        gc = gc * (1 + .05 * fbm(PH, PW, (140, 40), (1, .5), 4, aspect=3.)[..., None])
        sky_ = np.exp(-((X - 1180) / 520.) ** 2 - ((Y - 600) / 160.) ** 2)[..., None] * .18          # afterglow sheen on the far snow
        gc = gc * (1 - sky_) + rgb('#c8a8b8') * sky_
        img = np.dstack([gc * gm[..., None], gm]).astype(f32)
        def row(n, x0, x1, yb, hh, ww, body, sn, ss, sa, seed, blur_=0., dy=8):
            C = Cel(PW, PH); rr = np.random.default_rng(seed)
            for tx in np.sort(rr.uniform(x0, x1, n)):
                ht = rr.uniform(*hh); pine(C, tx + M, yb + rr.uniform(-dy, dy) + M, ht, ht * rr.uniform(*ww), rr, body, sn, ss, sa=sa, lean=rr.normal(0, .01))
            L = C.layer(PH, PW)
            return blur(L, blur_) if blur_ > 0 else L
        rows = ((16, 420, 700, 570, (50, 110), (.36, .46), '#33405e', '#8a98bc', '#64739c', .5, 21, .8, 6),          # sparse pines on the near bank
                (10, 1380, 1560, 570, (50, 110), (.36, .46), '#33405e', '#8a98bc', '#64739c', .5, 26, .8, 6),
                (34, -60, 430, 600, (200, 330), (.36, .44), '#28334c', '#8492b8', '#5a6a94', .5, 22, .5, 14),   # the forest masses
                (30, 1520, 2000, 600, (200, 340), (.36, .44), '#28334c', '#8492b8', '#5a6a94', .5, 23, .5, 14),
                (10, -60, 330, 700, (380, 520), (.34, .42), '#1e283a', '#7a88b0', '#4e5d86', .45, 24, 0., 10),
                (9, 1640, 2000, 690, (380, 540), (.34, .42), '#1e283a', '#7a88b0', '#4e5d86', .45, 25, 0., 10))
        for args in rows:
            L = row(*args); img = hizli.kat4(img, L)
        hz = np.exp(-((Y - 575) / 50.) ** 2)[..., None] * .3 * img[..., 3:4]          # dusk air low over the bank
        img[..., :3] = img[..., :3] * (1 - hz) + rgb('#8a8cb2') * hz
        # the trodden path from the camera to the door: a blue groove with footprints
        C = Cel(PW, PH)
        C.fill(spl(P_([(806, GROUND + 2), (910, GROUND + 2), (1030, 900), (1160, 1100), (680, 1100), (770, 900)]), True, n=6), '#5c6a98', .5)
        for i in range(16):
            t = i / 15.; px = 855 + 75 * t * t + 30 * math.sin(i * 2.1) * t; py = GROUND + 12 + 330 * t * t; sc = .5 + 1.6 * t
            C.fill(np.array([(px + M + sc * 6 * math.cos(a), py + M + sc * 2.4 * math.sin(a)) for a in np.linspace(0, 6.28, 10)]), '#4c5886', .7)
        I = C.rgba(); img = img * (1 - I[..., 3:4]) + I * img[..., 3:4]
        col = repaint(np.clip(img[..., :3] / np.maximum(img[..., 3:4], 1e-3), 0, 1.2), (10, 5, 2.6), seed=31, mask=img[..., 3], density=1., jit=(.006, .014, .018), op=.8, dry=.1, aspect=4.)
        col = mottle(np.clip(col, 0, 1), .016, 32)
        return np.dstack([col * img[..., 3:4], img[..., 3:4]]).astype(f32)
    return Z.cached('zirve_k20_forest', mk)


def house():
    """the timber house: big cel shapes painted in gouache (walls, roof snow, chimney), then the crisp details on top (log seams, the
    door, the warm windows, icicles, ink).  The door is drawn closed here; the per-frame door goes over it.  -> RGBA"""
    def mk():
        fx0, fx1 = FRONT; ov = 38
        def T(*p): return P_(p)
        side = T((fx1, EAVE), (SIDE_X1, SIDE_TOP1), (SIDE_X1, SIDE_BOT1), (fx1, GROUND))
        front = T((fx0, GROUND), (fx0, EAVE), RIDGE, (fx1, EAVE), (fx1, GROUND))
        roof_side = T((RIDGE[0] + 4, RIDGE[1] - 8), (fx1 + ov, EAVE + 14), (SIDE_X1 + 30, SIDE_TOP1 + 4), (SIDE_X1 - 60, RIDGE[1] + 10))
        snow_side = spl(T((RIDGE[0] - 2, RIDGE[1] - 20), (fx1 + ov + 6, EAVE - 2), (fx1 + ov + 2, EAVE + 14), (fx1 + 60, EAVE + 18), (SIDE_X1 - 20, SIDE_TOP1 + 6),
                          (SIDE_X1 + 34, SIDE_TOP1 + 2), (SIDE_X1 + 30, SIDE_TOP1 - 14), (SIDE_X1 - 64, RIDGE[1] - 4)), True, corners=(0, 7), n=5)
        lip = spl(T((fx1 + ov + 2, EAVE + 10), (fx1 + 60, EAVE + 16), (SIDE_X1 - 20, SIDE_TOP1 + 4), (SIDE_X1 + 32, SIDE_TOP1), (SIDE_X1 + 30, SIDE_TOP1 + 10),
                      (SIDE_X1 - 20, SIDE_TOP1 + 16), (fx1 + 60, EAVE + 26), (fx1 + ov, EAVE + 22)), True, n=4)
        cx0, cx1, ctop, cbot = 1186., 1236., 352., 476.
        chim = T((cx0, cbot), (cx0, ctop), (cx1, ctop - 4), (cx1, cbot - 6))
        boards, bsnow = [], []
        for sg in (-1, 1):
            e0 = np.array((RIDGE[0], RIDGE[1] - 6)); e1 = np.array(((fx0 - ov) if sg < 0 else (fx1 + ov), EAVE + 16))
            boards.append(T(tuple(e0), tuple(e1), tuple(e1 + (0, 18)), tuple(e0 + (0, 18))))
            bsnow.append(spl(T(tuple(e0 + (0, -16)), tuple(e1 + (-sg * 8, -10)), tuple(e1 + (-sg * 6, 4)), tuple(e0 + (0, 2))), True, n=4))
        bank_l = spl(T((fx0 - 40, GROUND + 14), (fx0 - 10, GROUND - 22), (DOOR[0] - 40, GROUND - 14), (DOOR[0] - 8, GROUND + 2), (DOOR[0] - 20, GROUND + 16)), True, n=5)
        bank_r = spl(T((DOOR[2] + 18, GROUND + 14), (DOOR[2] + 6, GROUND - 6), (fx1 - 30, GROUND - 26), (fx1 + 20, GROUND - 10), (SIDE_X1 - 60, SIDE_BOT1 - 14),
                       (SIDE_X1 + 40, SIDE_BOT1 + 10), (SIDE_X1 + 30, GROUND + 26), (fx1, GROUND + 24)), True, n=5)
        # ---- 1: the big shapes, painted
        C = Cel(PW, PH)
        C.fill(side, '#3a2c2e'); C.fill(front, '#4a3832')
        C.fill(roof_side, '#2a2430'); C.fill(snow_side, '#aab6d8'); C.fill(lip, '#8492bc')
        C.fill(chim, '#4a4862'); C.fill(T((cx1 - 15, cbot - 5), (cx1 - 15, ctop - 3), (cx1, ctop - 4), (cx1, cbot - 6)), '#6e6684')     # lit by the afterglow (right)
        C.fill(spl(T((cx0 - 22, cbot + 10), (cx0 - 4, cbot - 12), (cx1 + 4, cbot - 18), (cx1 + 24, cbot + 2), (cx1 + 10, cbot + 12)), True, n=4), '#aab6d8')
        for b, sn in zip(boards, bsnow): C.fill(b, '#3a2a26'); C.fill(sn, '#bcc6e4')
        C.fill(spl(T((cx0 - 6, ctop + 2), (cx0 + 8, ctop - 12), (cx1 - 6, ctop - 14), (cx1 + 6, ctop - 2), (cx1 + 2, ctop + 6), (cx0, ctop + 8)), True, n=4), '#c4cee8')
        C.fill(bank_l, '#7e8cb8'); C.fill(bank_r, '#7a88b4')
        L = C.rgba()
        col = np.clip(L[..., :3] / np.maximum(L[..., 3:4], 1e-3), 0, 1)
        col = repaint(col, (8, 4), seed=41, mask=L[..., 3], density=1., jit=(.005, .012, .016), op=.75, dry=.1, aspect=3.5)
        col = mottle(col, .018, 42)
        L = np.dstack([col * L[..., 3:4], L[..., 3:4]]).astype(f32)
        # ---- 2: crisp details on top
        C = Cel(PW, PH)
        C.clip(T((fx1 + 1, EAVE + 24), (SIDE_X1, SIDE_TOP1 + 16), (SIDE_X1, SIDE_BOT1 - 10), (fx1 + 1, GROUND - 14)))
        for k in range(1, 12):
            t = k / 11.; y0 = EAVE + (GROUND - EAVE) * t; y1 = SIDE_TOP1 + (SIDE_BOT1 - SIDE_TOP1) * t
            C.line(T((fx1, y0), (SIDE_X1, y1)), 2.2, '#20171a', taper=(0, 0), press=.3, seed=k, tremor=.4)
            C.line(T((fx1, y0 + 4.5), (SIDE_X1, y1 + 3.5)), 1.5, '#5e4a42', taper=(.1, .1), press=.3, seed=k + 50, alpha=.55)
        C.unclip()
        C.clip(T((fx0 + 1, GROUND - 14), (fx0 + 1, EAVE + 18), (RIDGE[0], RIDGE[1] + 28), (fx1 - 1, EAVE + 18), (fx1 - 1, GROUND - 14)))
        for k in range(30):
            yy = GROUND - 2 - k * 12.6
            C.line(T((fx0 - 10, yy), (fx1 + 10, yy)), 2.3, '#241a1a', taper=(0, 0), press=.3, seed=k + 100, tremor=.4)
            C.line(T((fx0 - 10, yy - 5), (fx1 + 10, yy - 5)), 1.5, '#6a544a', taper=(.1, .1), press=.3, seed=k + 150, alpha=.5)
        C.unclip()
        for sg, xx in ((-1, fx0), (1, fx1)):                                    # log ends at the front corners
            for k in range(11):
                yy = GROUND - 8 - k * 12.6
                q = np.array([(xx + M + sg * 4 + 6.5 * math.cos(a), yy + M + 5.6 * math.sin(a)) for a in np.linspace(0, 6.28, 12)])
                C.fill(q, '#6e5646'); C.fill(q[3:9], '#4a3a32')
        dx0, dy0, dx1, dy1 = DOOR                                                # door frame + the closed door (planks)
        C.fill(T((dx0 - 10, dy1), (dx0 - 10, dy0 - 12), (dx1 + 10, dy0 - 12), (dx1 + 10, dy1)), '#2e2222')
        C.fill(T((dx0, dy1), (dx0, dy0), (dx1, dy0), (dx1, dy1)), '#3a2a24')
        for k in range(1, 4): C.line(T((dx0 + (dx1 - dx0) * k / 4, dy0 + 2), (dx0 + (dx1 - dx0) * k / 4, dy1 - 2)), 1.6, '#1e1414', taper=(0, 0))
        outline(C, T((dx0 - 10, dy1), (dx0 - 10, dy0 - 12), (dx1 + 10, dy0 - 12), (dx1 + 10, dy1)), 2.6, INK, 7)
        def window(q, bars):
            C.fill(q, '#2a1c18'); c = q.mean(0); inner = c + (q - c) * .82
            C.fill(inner, '#ffb04e'); C.fill(c + (q - c) * .45 + (0, 2), '#ffd890', .8)
            for b in bars: C.line(b, 2.6, '#2a1c18', taper=(0, 0))
            outline(C, q, 2.6, INK, 9)
        a0, b0, a1, b1 = LOFT
        window(T((a0, b0), (a1, b0), (a1, b1), (a0, b1)), [T(((a0 + a1) / 2, b0), ((a0 + a1) / 2, b1))])
        for i, (a0, b0, a1, b1) in enumerate(WIN):
            window(T((a0, b0), (a1, b0 - 3), (a1, b1 - 3), (a0, b1)), [T(((a0 + a1) / 2, b0 - 1), ((a0 + a1) / 2, b1 - 1)), T((a0, (b0 + b1) / 2), (a1, (b0 + b1) / 2 - 3))])
            C.fill(spl(T((a0 - 7, b1 + 1), (a1 + 7, b1 - 2), (a1 + 5, b1 + 6), (a0 - 5, b1 + 8)), True, n=3), '#b4c0e0')     # snow on the sill
        for k in range(10):                                                          # icicles along the eave
            t = (k + .5) / 10; ex = fx1 + ov + (SIDE_X1 + 30 - fx1 - ov) * t; ey = EAVE + 24 + (SIDE_TOP1 + 12 - EAVE - 24) * t; ln = 9 + 14 * ((k * 37) % 7) / 7
            C.fill(T((ex - 2.6, ey), (ex + 2.6, ey), (ex, ey + ln)), '#cad6f0')
        for sg in (-1, 1): C.line(T((RIDGE[0], RIDGE[1] - 4), (RIDGE[0] + sg * 24, RIDGE[1] - 36), (RIDGE[0] + sg * 16, RIDGE[1] - 48)), 6., '#3a2a26', taper=(.1, .5), press=.2, seed=30 + sg)
        C.clip(chim)
        for k in range(5):
            yy = ctop + 16 + k * 20; C.line(T((cx0, yy), (cx1, yy - 3)), 1.3, '#2a283e', taper=(0, 0), alpha=.7)
            for j in range(3):
                xx = cx0 + 8 + (k % 2) * 8 + j * 16; C.line(T((xx, yy), (xx, yy + 20)), 1.1, '#2a283e', taper=(0, 0), alpha=.6)
        C.unclip()
        C.line(T((cx0, cbot - 14), (cx0, ctop), (cx1, ctop - 4), (cx1, cbot - 18)), 2.6, INK, taper=(.3, .3), seed=33)
        for xx, y0 in ((fx0, EAVE + 18), (fx1, EAVE + 18)): C.line(T((xx, y0), (xx, GROUND - 18)), 3.0, INK, taper=(.15, .4), seed=int(xx))
        C.line(T((SIDE_X1, SIDE_TOP1 + 16), (SIDE_X1, SIDE_BOT1 - 16)), 2.6, INK, taper=(.15, .4), seed=44)
        outline(C, snow_side, 2.4, '#283050', 42)
        rr = np.random.default_rng(71)                                           # firewood stacked against the wall, right of the door
        for row_ in range(6):
            yy = GROUND - 7 - row_ * 12.2; n_ = 10 - (row_ >= 4) * (row_ - 3) * 2
            for j in range(n_):
                xx = 956 + (row_ % 2) * 6 + j * 12.4 + (row_ >= 4) * (row_ - 3) * 12
                r_ = rr.uniform(5.2, 6.6); q = np.array([(xx + M + r_ * math.cos(a), yy + M + r_ * .92 * math.sin(a)) for a in np.linspace(0, 6.28, 12)])
                C.fill(q, Z.mix('#9a7a5c', '#6e5440', rr.uniform(0, 1))); C.fill(q[2:9] * .55 + q.mean(0) * .45, '#5a4232', .7)
                outline(C, q, 1.3, '#2a1c18', 60 + row_ * 13 + j)
        C.fill(spl(T((948, GROUND - 66), (990, GROUND - 76), (1050, GROUND - 76), (1092, GROUND - 58), (1084, GROUND - 52), (1040, GROUND - 64), (990, GROUND - 64), (952, GROUND - 56)), True, n=4), '#b4c0e0')
        D = C.rgba(); L = hizli.kat4(L, D)
        L = krim(L, -2.5, 3., '#c8b8d8', .5, .8)                                   # the afterglow on the upper edges
        Y = np.arange(PH, dtype=f32)[:, None, None] - M                              # the banked snow melts into the ground: no cut-out edge
        return (L * (1 - smooth(GROUND - 2, GROUND + 24, Y))).astype(f32)
    return Z.cached('zirve_k20_house', mk)


def foreground():
    """big out-of-focus pines at the frame edges and a snow mound at the bottom: the dark frame around the warm house -> RGBA"""
    def mk():
        r = np.random.default_rng(14)
        C = Cel(PW, PH)
        pine(C, -40 + M, 1250 + M, 1300, 560, r, '#121a28', '#6e7ca6', '#46547e', sa=.5)
        pine(C, 2010 + M, 1230 + M, 1250, 520, r, '#121a28', '#6e7ca6', '#46547e', sa=.5)
        C.fill(spl(P_([(-80, 1160), (-80, 1010), (260, 990), (520, 1040), (700, 1100), (760, 1160)]), True, n=6), '#6a78a2')
        C.fill(spl(P_([(1380, 1160), (1460, 1070), (1700, 1020), (2010, 1000), (2010, 1160)]), True, n=6), '#66749e')
        L = C.layer(PH, PW)
        return bokeh(L, 9., 1.)
    return Z.cached('zirve_k20_fg', mk)
