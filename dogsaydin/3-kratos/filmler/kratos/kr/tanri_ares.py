"""k18: the colossal Ares over a burning Greek city at night, and the tiny Kratos who drives the Blade of Olympus into him.

Ares: black-bronze plate with a ridged breastplate, spiked pauldrons, banded arms and gauntlets, a red cloak; hair and beard of fire
(drawn per frame with motor.fx_fire.flames), white-yellow burning eyes.  Lit from below by the city fires (orange planes on the
undersides, a hot rim) and from above by his own fire.  Local units: 1 = his head height, origin = the sternum (where the blade goes
in), x right, y UP; the caller's X maps local -> screen (with the recoil / fall).

Kratos: a full small figure (ash skin, red tattoo, red skirt, heavy arms) holding the giant blade; local units 1 = his head,
origin = the hilt grip, blade along +x of the pose.
"""
import math
import numpy as np, cv2
from motor import W, H
from motor.paint import rgb, f32, ramp, fbm, smooth, repaint, mottle
from motor.ink import Cel, spl, resample
from motor.kit import outline, spike
from motor.fx_core import h1, noise
from motor.fx_fire import flames
from motor import clouds
from kr.tanri_kral import cel, A, rot

INK = '#140808'
PAL = dict(armor='#2a2024', armor_lt='#5a4038', bronze='#6a4220', bronze_lt='#c08040', skin='#4a2219', skin_lt='#c0663a', cloak='#6a1010',
           cloak_lt='#b0281a', eye='#fff4c0', mouth='#2a0606', mouth_in='#ff7a2a')
FIRE = dict(rim='#d8290a', body='#ff6a1e', amber='#ffb04a', hot='#ffe070', core='#fff6c8', ink='#5a1006', dark='#2a0507', maroon='#5c0c0a')


# ------------------------------------------------------------------ plates (margin plates, world = screen at rest)
MG = 60
PW, PH = W + 2 * MG, H + 2 * MG


def _xy():
    y, x = np.mgrid[0:PH, 0:PW].astype(f32); return x - MG, y - MG


def sky():
    """night sky over a burning city: deep red-violet, smoke banks lit orange from below near the horizon"""
    x, y = _xy(); n = fbm(PH, PW, (360, 120), (1, .5), 3, aspect=2.4)
    g = ramp(np.clip((y + 30 * n) / 900., 0, 1.3), [(0, '#140a12'), (.35, '#2a1420'), (.62, '#4a1c22'), (.80, '#8a3022'), (.92, '#c8521e'), (1.0, '#e07a2a'), (1.3, '#c05a22')])
    S = clouds.Sky(PH, PW, g, light=(.0, .85, .45), seed=7, layered=False)
    T1 = ('#c8602a', '#7a2a20', '#3e1418', '#200a10'); T2 = ('#9a4022', '#5a1e1c', '#2e1016', '#18080c')
    for x0, b, w, h, T, sd in ((260, 760, 900, 380, T1, 2), (1500, 740, 1000, 420, T1, 4), (900, 560, 800, 260, T2, 6), (-60, 470, 700, 220, T2, 8), (1900, 500, 700, 240, T2, 9)):
        S.bank(x0 + MG, b + MG, w, h, T, '#6a2a20', seed=sd, detail=.9, foot=.30, rim='#ffb070', rim_amt=.9, lit=.14, half=.30)
    return S.paint(3, amt=.8).astype(f32)


def city():
    """RGBA: the city at Ares's feet, rows of white-washed houses with terracotta roofs going back into the fire haze (front faces lit
    by the burning streets, sides dark), a temple, towers; the dark city wall in front with its battlements against the glow.
    -> (premult RGBA plate, roof points for the per-frame fires)"""
    x, y = _xy(); C = Cel(PW, PH, -MG, -MG); r = np.random.default_rng(12)
    rows = [(800, .55), (850, .70), (905, .86), (968, 1.05)]
    homes = []
    for ri, (yb, k) in enumerate(rows):
        xx = -MG - r.uniform(0, 80); haze = (len(rows) - 1 - ri) / (len(rows) - 1)
        def hz(c, h=haze): return tuple(np.clip(rgb(c) * (1 - .55 * h) + rgb('#c8521e') * .55 * h, 0, 1))
        while xx < W + MG:
            w = r.uniform(80, 150) * k; h = r.uniform(55, 95) * k; dx = 18 * k; lit = r.uniform(.6, 1.)
            yy = yb + r.uniform(-6, 6) * k
            if r.random() < .035 and ri >= 1:                                 # a temple front
                tw, th = 240 * k, 130 * k
                C.fill(np.array([(xx, yy), (xx + tw, yy), (xx + tw, yy - th), (xx, yy - th)]), hz('#3a1a16'))
                for c in range(6):
                    cx_ = xx + 14 * k + c * (tw - 28 * k) / 5.
                    C.fill(np.array([(cx_ - 7 * k, yy), (cx_ + 7 * k, yy), (cx_ + 6 * k, yy - th + 16 * k), (cx_ - 6 * k, yy - th + 16 * k)]), hz('#c8844e'))
                    C.fill(np.array([(cx_ + 1 * k, yy), (cx_ + 7 * k, yy), (cx_ + 6 * k, yy - th + 16 * k), (cx_ + 1 * k, yy - th + 16 * k)]), hz('#6a3420'))
                C.fill(np.array([(xx - 8 * k, yy - th + 16 * k), (xx + tw + 8 * k, yy - th + 16 * k), (xx + tw + 8 * k, yy - th - 4 * k), (xx - 8 * k, yy - th - 4 * k)]), hz('#a8683e'))
                C.fill(np.array([(xx - 10 * k, yy - th - 4 * k), (xx + tw + 10 * k, yy - th - 4 * k), (xx + tw / 2, yy - th - 54 * k)]), hz('#7a3a24'))
                homes.append((xx + tw / 2, yy - th - 20 * k, k)); xx += tw + 24 * k; continue
            if r.random() < .06:                                              # a tower
                tw, th = 46 * k, 170 * k
                C.fill(np.array([(xx, yy), (xx + tw, yy), (xx + tw, yy - th), (xx, yy - th)]), hz('#8a4a2e'))
                C.fill(np.array([(xx + tw * .6, yy), (xx + tw, yy), (xx + tw, yy - th), (xx + tw * .6, yy - th)]), hz('#3a1a16'))
                C.fill(np.array([(xx - 4 * k, yy - th), (xx + tw + 4 * k, yy - th), (xx + tw / 2, yy - th - 30 * k)]), hz('#6a2a1a'))
                homes.append((xx + tw / 2, yy - th, k * .6)); xx += tw + 10 * k; continue
            front = np.array([(xx, yy), (xx + w, yy), (xx + w, yy - h), (xx, yy - h)])
            side = np.array([(xx + w, yy), (xx + w + dx, yy - dx * .5), (xx + w + dx, yy - h - dx * .5), (xx + w, yy - h)])
            C.fill(front, hz(tuple(rgb('#8a4428') * lit ** 2 + rgb('#2a1210') * (1 - lit ** 2))))
            C.fill(side, hz('#3a1a16'))
            if r.random() < .75:                                              # tiled roof
                C.fill(np.array([(xx - 4 * k, yy - h), (xx + w + 4 * k, yy - h), (xx + w + dx, yy - h - dx * .5), (xx + w * .55, yy - h - h * .32), (xx + w * .45, yy - h - h * .32)]), hz('#8a2e1a'))
                C.line(np.array([(xx - 4 * k, yy - h), (xx + w + 4 * k, yy - h)]), 2.2 * k, hz('#c8603a'), taper=(0, 0), seed=int(xx))
            else:
                C.fill(np.array([(xx - 3 * k, yy - h), (xx + w + 3 * k, yy - h), (xx + w + 3 * k, yy - h - 7 * k), (xx - 3 * k, yy - h - 7 * k)]), hz('#a86a44'))
            for j in range(int(w / (30 * k))):
                if r.random() < .55:
                    wx = xx + 12 * k + j * 30 * k; wy = yy - h * .62
                    C.fill(np.array([(wx, wy), (wx + 12 * k, wy), (wx + 12 * k, wy + 17 * k), (wx, wy + 17 * k)]), '#ffb050' if r.random() < .55 else hz('#140808'), .95)
            C.line(front[[0, 3, 2, 1]], 1.6 * k, hz('#1e0c0c'), taper=(0, 0), seed=int(xx) + 1, alpha=.7)
            homes.append((xx + w / 2, yy - h, k)); xx += w + dx + r.uniform(-4, 10) * k
    # the city wall: a dark band with battlements, the top edge lit by the burning streets behind it
    yw = 992.
    C.fill(np.array([(-MG - 10, H + MG), (-MG - 10, yw), (W + MG + 10, yw - 16), (W + MG + 10, H + MG)]), '#1a0a0c')
    top = []
    for i in range(int((W + 2 * MG) / 58) + 2):
        bx = -MG + i * 58; by = yw - 16 * (bx + MG) / (W + 2 * MG)
        C.fill(np.array([(bx + 8, by + 1), (bx + 40, by + 1), (bx + 40, by - 30), (bx + 8, by - 30)]), '#1a0a0c')
        C.line(np.array([(bx + 8, by - 30), (bx + 40, by - 30)]), 2.4, '#ff8a3a', taper=(.1, .1), seed=i, alpha=.85)
    for j in range(4):
        yy = yw + 26 + j * 24; C.line(np.array([(-MG, yy), (W + MG, yy - 16)]), 1.4, '#341412', taper=(0, 0), seed=40 + j, alpha=.8)
    L = C.rgba()
    img = L[..., :3] / np.maximum(L[..., 3:4], 1e-4)
    img = repaint(np.clip(img, 0, 1), (6, 3), seed=4, mask=L[..., 3], density=1.2)
    img = mottle(img, .03, 7)
    return np.dstack([img * L[..., 3:4], L[..., 3:4]]).astype(f32), homes


# ------------------------------------------------------------------ Ares
def ares(f, X, s, up=1., down=1., burn=1., eyes=1., arms=0., seed=0, crack=0., hurt=0.):
    """-> (body RGBA, fire RGBA, eye/wound light points).  up / down = strength of the light from his fire above / the city below,
    burn = fire-hair size (0 out .. 1 .. 1.6 flare), eyes = eye glow, arms 0 raised in a roar .. 1 flung back, hurt 0..1 face."""
    k = s / 130.; lw = 5.2 * k; lwi = 3.2 * k; C = Cel()
    LT = [((0, 1), .16, '#d8602a', .9 * down), ((0, -1), .12, '#ffb060', .8 * up), ((1, .2), .06, '#ff8a3a', .6 * down)]
    t = (f // 2) / 12.
    # cloak behind: wide, billowing to both sides
    sw = .08 * math.sin(t * 2.)
    cloak = X(spl(A((-1.6, .9), (-3.4 - sw, .2), (-4.6, -2.6), (-4.2 - sw, -5.6), (-1.5, -6.2), (1.5, -6.2), (4.4 + sw, -5.4), (4.8, -2.4), (3.6 + sw, .4), (1.6, .9)), True, n=6))
    cel(C, cloak, PAL['cloak'], [((0, 1), .25, PAL['cloak_lt'], .9 * down)], s, lines=[(X(A((x, -.2), (x * 1.3, -5.6))), .8) for x in (-3.0, -2.0, 2.0, 3.0)], lw=lw, seed=seed + 1)
    # arms: armoured, raised in a roar (arms=0) -> flung out wide as he reels (arms=1); big gauntlet fists
    from kr.tanri_kit import FIST, THUMB
    for sg in (-1, 1):
        q = arms
        sh = A(sg * 2.25, .55); el = A(sg * (3.55 + .45 * q), 1.55 - 1.2 * q); wr = A(sg * (3.30 + 1.75 * q), 3.05 - 2.05 * q)
        for P0, P1, w0, w1, sd in ((sh, el, .86, .70, 3), (el, wr, .66, .78, 4)):
            dd = P1 - P0; L_ = np.hypot(*dd); u = dd / L_; nn = A(-u[1], u[0])
            Q = X(spl(np.array([P0 + nn * w0 - u * w0 * .3, P0 + u * L_ * .5 + nn * (w0 + w1) * .53, P1 + nn * w1, P1 + u * w1 * .3, P1 - nn * w1, P0 + u * L_ * .5 - nn * (w0 + w1) * .51, P0 - nn * w0 - u * w0 * .3]), True, n=5))
            cel(C, Q, PAL['armor'], LT, s, lw=lw, seed=seed + sd * 7 + sg, lines=[(X(np.array([P0 + u * L_ * q_ - nn * w0 * .95, P0 + u * L_ * (q_ + .04) + nn * w0 * .95])), .8) for q_ in (.3, .55, .8)],
                hi=[(X(np.array([P0 + nn * w0 * .55, P1 + nn * w1 * .55, P1 + nn * w1 * .25, P0 + nn * w0 * .25])), PAL['armor_lt'], .45)])
        a_ = np.linspace(0, 2 * math.pi, 18)[:-1]                               # elbow cop
        cel(C, X(np.c_[el[0] + .42 * np.cos(a_), el[1] + .42 * np.sin(a_)]), PAL['bronze'], LT, s, lw=lwi, seed=seed + 30 + sg)
        dd = wr - el; u = dd / np.hypot(*dd); nn = A(-u[1], u[0]) * sg
        fx = lambda Q, u=u, nn=nn, wr=wr: X(wr + np.outer(np.asarray(Q)[:, 0] * 1.05, u) + np.outer(np.asarray(Q)[:, 1] * 1.05, nn))
        Fq = spl(fx(FIST), True, n=6); cel(C, Fq, PAL['armor'], LT, s, lw=lw, seed=seed + 40 + sg,
                                           lines=[(fx(np.array([(.70, v), (.95, v + .02), (1.05, v + .04)])), .8) for v in (-.30, -.02, .26)] + [(fx(np.array([(.66, -.52), (.72, -.2), (.70, .2), (.72, .56)])), .9)],
                                           hi=[(fx(np.array([(.62, -.5), (.78, -.5), (.80, .5), (.64, .5)])), PAL['bronze_lt'], .7)])
        cel(C, spl(fx(THUMB), True, n=5), PAL['armor'], LT, s, lw=lwi, seed=seed + 44 + sg)
    # legs / armoured skirt down into the city
    for sg in (-1, 1):
        P = X(spl(A((sg * .3, -3.6), (sg * 1.75, -3.6), (sg * 1.95, -6.0), (sg * 1.85, -8.5), (sg * .55, -8.5), (sg * .4, -6.0)), True, corners=(0, 1, 3, 4), n=5))
        cel(C, P, PAL['armor'], LT, s, lw=lw, seed=seed + 50 + sg, lines=[(X(A((sg * .5, -5.2 - j * .8), (sg * 1.85, -5.0 - j * .8))), .7) for j in range(4)])
    skirt = X(spl(A((-2.0, -2.5), (2.0, -2.5), (2.35, -4.6), (-2.35, -4.6)), True, corners=(0, 1, 2, 3), n=3))
    cel(C, skirt, PAL['bronze'], LT, s, lw=lw, seed=seed + 55, lines=[(X(A((x, -2.6), (x * 1.15, -4.5))), .9) for x in (-1.4, -.7, 0., .7, 1.4)])
    # torso: ridged breastplate, ab bands, belt
    torso = X(spl(A((-2.25, .65), (-1.0, .95), (0, 1.0), (1.0, .95), (2.25, .65), (2.1, -.6), (1.55, -1.7), (1.65, -2.6), (-1.65, -2.6), (-1.55, -1.7), (-2.1, -.6)), True, corners=(7, 8), n=6))
    cel(C, torso, PAL['armor'], LT, s, lw=lw, seed=seed + 60,
        lines=[(X(A((0, .95), (0, -1.6))), 1.1), (X(A((-1.9, -.2), (-1., -.75), (0, -.6), (1., -.75), (1.9, -.2))), 1.), (X(A((-1.55, -1.5), (0, -1.75), (1.55, -1.5))), .9), (X(A((-1.6, -2.1), (1.6, -2.1))), .9)],
        hi=[(X(spl(A((-1.9, .55), (-.2, .85), (-.25, -.5), (-1.0, -.65), (-1.8, -.2)), True, n=4)), PAL['armor_lt'], .55)])
    belt = X(A((-1.75, -2.35), (1.75, -2.35), (1.85, -2.75), (-1.85, -2.75)))
    cel(C, belt, PAL['bronze'], LT, s, lw=lwi, seed=seed + 61)
    # neck, head (a hard angular face), pauldrons with spikes
    neck = X(spl(A((-.75, .7), (.75, .7), (.70, 1.55), (-.70, 1.55)), True, corners=(0, 1, 2, 3), n=3))
    cel(C, neck, PAL['skin'], LT, s, lw=lwi, seed=seed + 62, lines=[(X(A((-.35, .9), (-.25, 1.45))), .6), (X(A((.35, .9), (.25, 1.45))), .6)])
    gor = X(spl(A((-1.35, .55), (0, .95), (1.35, .55), (1.15, .95), (0, 1.25), (-1.15, .95)), True, n=5))
    cel(C, gor, PAL['bronze'], LT, s, lw=lwi, seed=seed + 66, hi=[(X(spl(A((-1.2, .62), (0, 1.0), (1.2, .62), (1.05, .78), (0, 1.08), (-1.05, .78)), True, n=4)), PAL['bronze_lt'], .55)])
    hc = A(0, 2.45)
    face = X(spl(np.array([hc + (-.78, .62), hc + (-.84, .0), hc + (-.66, -.62), hc + (0, -1.0), hc + (.66, -.62), hc + (.84, 0), hc + (.78, .62), hc + (0, .9)]), True, corners=(3,), n=6))
    cel(C, face, PAL['skin'], [((0, 1), .14, PAL['skin_lt'], .9 * down), ((0, -1), .10, '#ffc080', .9 * up)], s, lw=lw, seed=seed + 63)
    br = .12 * hurt
    for sg in (-1, 1):                                                       # heavy brows, burning eyes, cheek planes
        C.fill(X(np.array([hc + (sg * .08, .24 + br * .5), hc + (sg * .74, .44 - br), hc + (sg * .72, .28 - br), hc + (sg * .1, .10 + br * .5)])), '#1a0a0a')
        e = X(np.array([hc + (sg * .18, .10), hc + (sg * .60, .20 - br * .6), hc + (sg * .58, .07), hc + (sg * .20, .02)]))
        C.fill(e, PAL['eye'] if eyes > .3 else '#3a1a14', max(.35, min(1., eyes)))
        C.line(X(np.array([hc + (sg * .62, -.12), hc + (sg * .42, -.52)])), lwi * .8, INK, taper=(.3, .5), seed=seed + 64 + sg)
    mo = .22 + .22 * hurt
    mouth = X(spl(np.array([hc + (-.36, -.40), hc + (.36, -.40), hc + (.26, -.40 - mo), hc + (-.26, -.40 - mo)]), True, n=4))
    C.fill(mouth, PAL['mouth']); C.fill(X(np.array([hc + (-.2, -.48), hc + (.2, -.48), hc + (.12, -.34 - mo), hc + (-.12, -.34 - mo)])), PAL['mouth_in'], .7 * burn ** .5)
    outline(C, mouth, lwi, INK, seed=seed + 65)
    C.fill(X(np.array([hc + (-.08, .02), hc + (.08, .02), hc + (.14, -.24), hc + (-.14, -.24)])), '#3a1810', .8)
    for sg in (-1, 1): C.fill(X(np.array([hc + (sg * .30, -.12), hc + (sg * .70, -.05), hc + (sg * .62, -.5), hc + (sg * .34, -.36)])), '#2a120e', .55)
    for sg in (-1, 1):
        pc = A(sg * 2.3, .72); a_ = np.linspace(0, 2 * math.pi, 22)[:-1]
        pd = X(np.c_[pc[0] + 1.0 * np.cos(a_), pc[1] + .70 * np.sin(a_)])
        cel(C, pd, PAL['armor'], LT, s, lw=lw, seed=seed + 70 + sg, lines=[(X(np.c_[pc[0] + .7 * np.cos(a_[2:9]), pc[1] + .48 * np.sin(a_[2:9])]), .8)],
            hi=[(X(np.c_[pc[0] + .9 * np.cos(a_[3:9]), pc[1] + .62 * np.sin(a_[3:9])]), PAL['armor_lt'], .5)])
        for j, (ang, ln) in enumerate(((95, 1.25), (60, 1.0), (128, .95))):   # spikes
            ra = math.radians(ang if sg > 0 else 180 - ang); base = pc + A(math.cos(ra) * .85, math.sin(ra) * .55)
            tip = base + A(math.cos(ra), math.sin(ra)) * ln; nn = A(-math.sin(ra), math.cos(ra)) * .2
            cel(C, X(np.array([base + nn, tip, base - nn])), PAL['bronze'], LT, s, lw=lwi, seed=seed + 80 + j + sg * 5)
    body = C.layer()
    # fire: hair (a crown of flames rising off the skull) and beard (flames rising round the jaw); per frame, on twos
    F = Cel(); hb = burn
    if hb > .02:
        crown = X(spl(np.array([hc + (-.86, .30), hc + (-.66, .80), hc + (0, .98), hc + (.66, .80), hc + (.86, .30)]), n=8))
        hp = 2.1 * s * hb
        flames(F, crown, hp, t, seed + 101, pal=FIRE, hot=True, rows=2, spread=.30, b=.22, hz=1.3, sway=.18, lw=1.6 * k, dens=1.2)
        jaw = X(spl(np.array([hc + (-.82, -.05), hc + (-.62, -.66), hc + (0, -1.04), hc + (.62, -.66), hc + (.82, -.05)]), n=8))
        flames(F, jaw, .9 * s * hb, t + .3, seed + 107, pal=FIRE, hot=True, rows=1, spread=.2, b=.26, hz=1.5, sway=.2, lw=1.4 * k, dens=1.1,
               heights=lambda v: .45 + .55 * math.sin(math.pi * v))
    fire = F.layer()
    pts = dict(eyes=[X(np.array([hc + (sg * .40, .12)]))[0] for sg in (-1, 1)], head=X(np.array([hc]))[0], sternum=X(np.array([(0., 0.)]))[0])
    return body, fire, pts


# ------------------------------------------------------------------ tiny Kratos with the Blade of Olympus
KPAL = dict(skin='#dcd6cc', skin_sh='#8a6a70', tat='#c3161c', cloth='#8a2a20', cloth_sh='#4a1210', leather='#3a2220', gold='#c89a48', gold_lt='#ffe0a0',
            blade='#e8e2d0', blade_sh='#9a907a', edge='#ffffff')


def kratos_small(Xk, Xs, s, pose=0., seed=0, lk=(0, -1), glow=0., dark=False):
    """-> RGBA of the small Kratos (ash skin, red tattoo, red-brown skirt, leather bracers, dark boots).
    Xk: blade-aligned frame (1 unit = his head, origin = the grip, +x along the blade, y up); Xs: same origin, screen-aligned (y up).
    pose 0 = flying in profile behind the thrust, arms driving the blade forward; 1 = hanging off the hilt seen from behind, arms raised.
    Heavy, full-length arms: thick upper arms and forearms, big fists on the grip.  lk = screen direction toward the key light."""
    b = float(np.clip(pose, 0, 1)); k = s / 26.; lw = max(1.6, 2.7 * k); C = Cel()
    LEAP = dict(head=(-2.05, 1.50), neck=(-2.55, 1.05), sh=(-2.80, .45), sh2=(-2.45, .90), el=(-1.80, -.40), el2=(-1.35, .15), hip=(-5.10, .45),
                kn1=(-6.05, -.45), ft1=(-7.45, .05), kn2=(-6.25, 1.05), ft2=(-7.65, 1.55))
    HANG = dict(head=(-.20, -1.85), neck=(-.20, -2.40), sh=(-1.40, -2.75), sh2=(1.05, -2.60), el=(-1.80, -1.15), el2=(1.50, -1.05), hip=(-.20, -5.35),
                kn1=(-.85, -6.95), ft1=(-.65, -8.55), kn2=(.55, -6.85), ft2=(.95, -8.40))
    J = {q: Xk(np.array([LEAP[q]]))[0] * (1 - b) + Xs(np.array([HANG[q]]))[0] * b for q in LEAP}
    F1, F2 = Xk(np.array([(-.75, 0.)]))[0], Xk(np.array([(.05, 0.)]))[0]
    lk = np.asarray(lk, float); lk = lk / (np.hypot(*lk) + 1e-9)
    LT = [(lk, .24, '#fff0de', .95), (-lk, .20, '#6a4a56', .75), ((0., 1.), .10, '#ff8a3a', .6 * (1 - .5 * b))]
    SK = '#bca4a0'
    if dark:                                                               # against the fire: a dark shape, a hot edge toward the light
        LT = [(lk, .13, '#ffa050', .95), (-lk, .10, '#ff5a1a', .55), ((0., 1.), .07, '#ff7a2a', .6)]; SK = '#2c2024'
    def cap(P0, P1, w0, w1, bul=.55):
        d = P1 - P0; L_ = np.hypot(*d) + 1e-9; u = d / L_; nn = np.array([-u[1], u[0]]); w0, w1 = w0 * s, w1 * s
        return spl(np.array([P0 + nn * w0 - u * w0 * .45, P0 + u * L_ * .45 + nn * (w0 + w1) * bul, P1 + nn * w1, P1 + u * w1 * .6, P1 - nn * w1,
                             P0 + u * L_ * .45 - nn * (w0 + w1) * bul, P0 - nn * w0 - u * w0 * .45]), True, n=5)
    def arm(Sh, El, Fi, sd):
        Fe = Fi - (Fi - El) / (np.hypot(*(Fi - El)) + 1e-9) * .30 * s
        cel(C, cap(Sh, El, .50, .40), SK, LT, s, lw=lw, seed=seed + sd)                                   # thick upper arm
        cel(C, cap(El, Fe, .42, .38, .58), SK, LT, s, lw=lw, seed=seed + sd + 1)                          # forearm
        d = Fe - El; u = d / (np.hypot(*d) + 1e-9); nn = np.array([-u[1], u[0]]); m = El + d * .42     # leather bracer, gold rim
        br = np.array([m + nn * .44 * s, Fe + nn * .40 * s, Fe - nn * .40 * s, m - nn * .44 * s])
        cel(C, br, KPAL['leather'], [(lk, .12, '#8a5a40', .9)], s, lw=lw * .8, seed=seed + sd + 2)
        C.line(np.array([m + nn * .44 * s, m - nn * .44 * s]), .14 * s, KPAL['gold'], taper=(0, 0), seed=seed + sd + 3)
        a_ = np.linspace(0, 2 * math.pi, 16)[:-1]
        cel(C, np.c_[Sh[0] + .52 * s * np.cos(a_), Sh[1] + .48 * s * np.sin(a_)], SK, LT, s, lw=lw, seed=seed + sd + 4)   # deltoid
    def leg(Hp, Kn, Ft, sd, sgn):
        cel(C, cap(Hp, Kn, .56, .40), SK, LT, s, lw=lw, seed=seed + sd)
        cel(C, cap(Kn, Ft, .40, .28, .6), SK, LT, s, lw=lw, seed=seed + sd + 1)
        d = Ft - Kn; u = d / (np.hypot(*d) + 1e-9); nn = np.array([-u[1], u[0]]); m = Kn + d * .45      # boot wraps
        cel(C, np.array([m + nn * .38 * s, Ft + nn * .32 * s + u * .1 * s, Ft - nn * .32 * s + u * .1 * s, m - nn * .38 * s]), '#2a1a18', [(lk, .1, '#6a4030', .9)], s, lw=lw * .8, seed=seed + sd + 2)
        ft = np.array([Ft - nn * .3 * s, Ft + u * .35 * s - nn * .25 * s, Ft + u * .35 * s + sgn * np.array([1., 0.]) * .55 * s, Ft + nn * .3 * s])
        cel(C, ft, '#2a1a18', [], s, lw=lw * .8, seed=seed + sd + 3)
    leg(J['hip'], J['kn2'], J['ft2'], 10, -1)
    arm(J['sh2'], J['el2'], F2, 20)
    # torso: broad chest tapering to the waist; the red tattoo running from the near shoulder down the side
    sm = (J['sh'] + J['sh2']) / 2; ax = J['hip'] - sm; La = np.hypot(*ax); a = ax / (La + 1e-9); n = np.array([-a[1], a[0]])
    ch = sm + a * La * .22
    T = spl(np.array([ch + n * 1.15 * s - a * .35 * s, ch + n * 1.05 * s + a * .55 * s, J['hip'] + n * .66 * s, J['hip'] + a * .25 * s, J['hip'] - n * .66 * s,
                      ch - n * 1.0 * s + a * .55 * s, ch - n * 1.1 * s - a * .35 * s, sm - a * .45 * s]), True, n=5)
    cel(C, T, SK, LT, s, lw=lw, seed=seed + 30, lines=[(np.array([ch + a * .9 * s - n * .1 * s, J['hip'] - a * .5 * s]), .6)])
    C.clip(T); tl = spl(np.array([J['sh'] + a * .1 * s, J['sh'] + a * .9 * s + (sm - J['sh']) * .3, ch + a * 1.6 * s - n * .25 * s, J['hip'] - a * .4 * s + n * .1 * s]), n=6)
    C.line(tl, .36 * s, KPAL['tat'], taper=(.15, .5), press=.2, seed=seed + 31); C.unclip()
    # skirt + gold belt
    sk = np.array([J['hip'] - a * .35 * s + n * .72 * s, J['hip'] + a * 1.05 * s + n * 1.0 * s, J['hip'] + a * 1.2 * s, J['hip'] + a * 1.05 * s - n * 1.0 * s, J['hip'] - a * .35 * s - n * .72 * s])
    cel(C, sk, KPAL['cloth'], [(lk, .14, '#c8503a', .9), (-lk, .14, KPAL['cloth_sh'], .8)], s, lw=lw, seed=seed + 32,
        lines=[(np.array([J['hip'] + a * .1 * s + n * x * s, J['hip'] + a * 1.05 * s + n * x * 1.3 * s]), .7) for x in (-.35, .3)])
    C.line(np.array([J['hip'] - a * .32 * s + n * .74 * s, J['hip'] - a * .32 * s - n * .74 * s]), .22 * s, KPAL['gold'], taper=(0, 0), seed=seed + 33)
    leg(J['hip'], J['kn1'], J['ft1'], 40, 1 if b < .5 else -1)
    if b >= .5: arm(J['sh'], J['el'], F1, 60)
    # head: bald ash skull, the red band over the crown; in profile a dark goatee and brow
    hd = J['head']; up = hd - J['neck']; up = up / (np.hypot(*up) + 1e-9); fw = np.array([up[1], -up[0]])
    if (Xk(np.array([(1., 0.)]))[0] - Xk(np.zeros((1, 2)))[0]) @ fw < 0: fw = -fw
    a_ = np.linspace(0, 2 * math.pi, 18)[:-1]; R = .52 * s
    Hd = np.array([hd + up * R * math.sin(t) * 1.05 + fw * R * math.cos(t) * .92 for t in a_])
    cel(C, np.vstack([J['neck'] - fw * .3 * s - up * .2 * s, J['neck'] + fw * .3 * s - up * .2 * s, hd + fw * .3 * s, hd - fw * .3 * s]), SK, LT, s, lw=lw, seed=seed + 50)
    cel(C, Hd, SK, LT, s, lw=lw, seed=seed + 51)
    C.clip(Hd)
    band_p = np.array([hd + fw * R * .55 + up * R * .75, hd + up * R * 1.05, hd - fw * R * .6 + up * R * .7, hd - fw * R * 1.0 + up * R * .1])
    band_b = np.array([hd + up * R * 1.05, hd + up * R * .3, hd - up * R * .4, hd - up * R * 1.0])
    C.line(spl(band_p * (1 - b) + band_b * b, n=6), .32 * s, KPAL['tat'], taper=(.1, .1), press=.1, seed=seed + 52)
    if b < .6:
        al = 1 - b / .6
        C.fill(np.array([hd + fw * R * .95 - up * R * .25, hd + fw * R * .75 - up * R * 1.05, hd + fw * R * .3 - up * R * .9, hd + fw * R * .55 - up * R * .3]), '#1b181c', al)
        C.line(np.array([hd + fw * R * .35 + up * R * .28, hd + fw * R * .92 + up * R * .18]), .16 * s, '#1b181c', taper=(.2, .2), seed=seed + 53, alpha=al)
    C.unclip()
    if b < .5: arm(J['sh'], J['el'], F1, 60)
    a2 = np.linspace(0, 2 * math.pi, 14)[:-1]
    for j, c in enumerate((F1, F2)):                                                                     # two big fists on the grip
        cel(C, np.c_[c[0] + .42 * s * np.cos(a2), c[1] + .38 * s * np.sin(a2)], SK, LT, s, lw=lw, seed=seed + 70 + j,
            lines=[(np.array([c + np.array([-.15, -.3]) * s, c + np.array([-.2, .3]) * s]), .6)])
    return C.layer()


def blade(X, s, glow=1., seed=0, inside=0.):
    """-> (RGBA, polygon of the blade) : the Blade of Olympus along +x from the grip; inside = length (units) already in the target"""
    k = s / 26.; C = Cel(); lw = max(1.4, 2.4 * k)
    L_ = 9.0; tip = L_ - inside
    grip = X(A((-1.2, .16), (.6, .16), (.6, -.16), (-1.2, -.16)))
    C.fill(grip, KPAL['leather']); outline(C, grip, lw, INK, seed=seed)
    pom = X(np.c_[-1.35 + .3 * np.cos(np.linspace(0, 6.28, 12)), .3 * np.sin(np.linspace(0, 6.28, 12))]); C.fill(pom, KPAL['gold']); outline(C, pom, lw, INK, seed=seed + 1)
    guard = X(spl(A((.6, 1.1), (1.0, 1.3), (1.15, .3), (1.15, -.3), (1.0, -1.3), (.6, -1.1), (.85, 0)), True, n=4))
    C.fill(guard, KPAL['gold']); C.fill(X(A((.7, 1.0), (1.05, 1.2), (1.1, .2), (.8, .1))), KPAL['gold_lt'], .8); outline(C, guard, lw, INK, seed=seed + 2)
    if tip > 1.3:
        bl = X(np.array([(1.15, .55), (min(tip, L_ - .9), .50), (tip, 0.) if inside < .01 else (tip, .45), (tip, -.45) if inside > .01 else (min(tip, L_ - .9), -.50), (1.15, -.55)]))
        C.fill(bl, KPAL['blade']); C.fill(X(np.array([(1.15, -.05), (min(tip, L_ - .9), -.05), (tip, 0.), (min(tip, L_ - .9), -.5), (1.15, -.55)])), KPAL['blade_sh'])
        C.line(X(np.array([(1.3, .02), (tip - .3, .02)])), lw * 1.2, KPAL['edge'], taper=(.1, .4), seed=seed + 4)
        outline(C, bl, lw, INK, seed=seed + 3)
    else:
        bl = None
    return C.layer(), bl


# ================================================================== k18: Ares built on the kr.kratos bust
"""Ares: the face, skull, torso and posed arms are kr.kratos's bust (its hard cel planes and ink), with Ares's materials swapped in
for the length of one draw (dark bronze skin, white-gold burning eyes; kr/kratos.py itself is not edited), lit from BELOW by the
burning city.  Over it: a sculpted black-bronze muscle cuirass (pecs and ab plates catching the fire on their lower edges, gold
trim), spiked pauldrons, bronze bracers, a red cloak behind.  The fire hair and beard are drawn by the shot along the returned
skull / jaw lines (after the topple transform, so the flames keep rising)."""
from kr import kratos as KR
from kr import tanri_kit as TK
from motor.ink import spl as _spl

ARES_MAT = dict(tan='#6e4232', lip_tan='#4a2018', brow_g='#140a0a', brow_n='#140a0a', goatee='#140a0a')
EYES_ON = dict(iris='#fff4b8', iris_dk='#ffd860', white='#fff0c4', pupil='#fff8d8')
EYES_OFF = dict(iris='#6a4a2a', iris_dk='#2a1810', white='#b8a898', pupil='#120b0a')
FIRE_BELOW = dict(key=(.20, -.78, .58), t0=.08, t1=.60, base='#ffb47a', shade='#56222c', deep='#1c0810', gain=(1.42, 1.04, .84), rim='#ffd890', rim2='#ff5a1a',
                  cool='#3a1832', cool_amt=.40, rim_amt=1.25, line='#140608', spec='#ffe8c0')
BR = dict(base='#2a2024', plate='#342628', lit='#c8682e', hot='#ffb060', deep='#140c0e', gold='#a87a3c', gold_lt='#ffd27a', red='#8a1812', red_sh='#3a0808', red_lt='#e0502a')


class mat:
    """with mat({...}): kr.kratos materials patched for one draw, restored after"""
    def __init__(self, d): self.d = d
    def __enter__(self): self.old = {k: KR.MAT[k] for k in self.d}; KR.MAT.update(self.d); return self
    def __exit__(self, *e): KR.MAT.update(self.old); return False


def _plate(C, P, base, lit, key2, w, ink, lw, seed, deep=None, wd=None):
    """a hard cel plate: flat base, the strip toward the light lit (the fire is below: the lower edges catch it), optional far-side shade, ink"""
    P = np.asarray(P, float); C.clip(P); C.fill(P, base)
    C.fill([P, P - key2 * w], lit, evenodd=True)
    if deep is not None: C.fill(P + key2 * wd, deep, .7)
    C.unclip(); outline(C, P, lw, ink, seed=seed, press=.35, tremor=.2)


def _contig(hs, keep):
    """the contiguous run of polygon points where keep is True (the polygon is closed: roll so the run does not wrap)"""
    if keep.all() or not keep.any(): return hs[keep]
    i0 = int(np.argmin(keep)); hs = np.roll(hs, -i0, 0); keep = np.roll(keep, -i0)
    idx = np.nonzero(keep)[0]; return hs[idx[0]:idx[-1] + 1]


def god(f, cx, cy, s, yaw=-.12, pitch=0., roll=0., expr='rage', arm_up=(.80, .55, .05), arm_fore=(.25, 1., .10), body_pose=None, light=FIRE_BELOW,
        eyes=1., crack=0., seed=0):
    """-> dict(rgba, hair=skull polyline, jaw=jaw polyline, eyes=[2], wound=screen point, cuirass=polygon, head=head polygon)"""
    bpose = body_pose if body_pose is not None else (.4 * yaw, .2 * pitch, .5 * roll)
    A_ = {sd: TK.arm(sd, arm_up, arm_fore, thick=1.32) for sd in (-1, 1)}
    em = {k: '#%02x%02x%02x' % tuple(int(round(255 * v)) for v in np.clip(KR.mixc(EYES_OFF[k], EYES_ON[k], float(np.clip(eyes, 0, 1))), 0, 1)) for k in EYES_ON}
    with mat({**ARES_MAT, **em}), TK.posed_arms(A_):
        d = KR.draw(cx, cy, s, yaw, pitch, roll, f=f, era='greek', skin=0., tat=0., beard='none', expr=expr, light=light, body='bust', scar=False,
                    seed=seed, body_pose=bpose, grit=.25, persp=.06, rim_amt=1.2)
    bp = TK.body_proj(d, yaw, pitch, roll, bpose); L = KR.light_of(light); k = s / 100.; lw = 4.2 * k; ink = BR['deep']
    kv = L['kv']; key2 = np.array([kv[0], -kv[1]]); key2 /= (np.hypot(*key2) + 1e-9)
    lay = dict(zip(d['names'], d['layers']))
    # ---- cloak behind, billowing out past the shoulders, its lower folds lit by the fire
    Ck = Cel()
    cl = bp.S([(-2.2, -1.55), (-3.4, -2.2), (-4.6, -4.4), (-5.6, -7.6), (-5.0, -10.5), (5.0, -10.5), (5.6, -7.6), (4.6, -4.4), (3.4, -2.2), (2.2, -1.55)], -.9, True, n=6)
    _plate(Ck, cl, BR['red'], BR['red_lt'], key2, .55 * s, ink, lw, seed + 1, deep=BR['red_sh'], wd=1.4 * s)
    Ck.clip(cl)
    for j, x in enumerate((-4.2, -3.0, 3.0, 4.2)):
        Ck.line(bp.S([(x * .62, -2.2), (x * .86, -5.5), (x, -10.0)], -.9, n=6), 3.0 * k, ink, taper=(.3, .4), seed=seed + 2 + j, alpha=.8)
    Ck.unclip()
    cloak = Ck.layer()
    # ---- cuirass: a sculpted black-bronze muscle plate
    Ca = Cel()
    cu = [(-1.70, -1.80), (-.75, -2.05), (0., -2.18), (.75, -2.05), (1.70, -1.80), (2.10, -2.55), (2.00, -4.10), (1.70, -5.60), (1.55, -8.40), (-1.55, -8.40), (-1.70, -5.60), (-2.00, -4.10), (-2.10, -2.55)]
    CU = bp.S(cu, .14, True, n=6)
    _plate(Ca, CU, BR['base'], BR['lit'], key2, .30 * s, ink, lw * 1.1, seed + 10)
    Ca.clip(CU)
    for sg in (-1, 1):                                                       # pec plates
        pe = bp.S([(sg * .10, -2.30), (sg * .95, -2.20), (sg * 1.80, -2.55), (sg * 1.85, -3.35), (sg * 1.10, -3.90), (sg * .12, -3.70)], .18, True, n=6)
        _plate(Ca, pe, BR['plate'], BR['lit'], key2, .26 * s, ink, lw * .8, seed + 11 + sg)
        Ca.fill(bp.S([(sg * .2, -3.55), (sg * 1.05, -3.75), (sg * 1.7, -3.3), (sg * 1.6, -3.55), (sg * 1.05, -3.9), (sg * .2, -3.72)], .19, True, n=4), BR['hot'], .55)
        for r_, (y0, y1) in enumerate(((-4.20, -5.05), (-5.30, -6.20), (-6.45, -7.45))):   # ab plates: rounded, narrowing down
            x0, x1 = sg * .14, sg * (1.05 - .10 * r_); xm = (x0 + x1) / 2
            ab = bp.S([(x0, y0 + .02), (xm, y0 + .10), (x1, y0 - .04), (x1 - sg * .06, (y0 + y1) / 2), (x1 - sg * .14, y1 + .04), (xm, y1 - .06), (x0, y1 + .02)], .16 - .01 * r_, True, n=5)
            _plate(Ca, ab, BR['plate'], BR['lit'], key2, .20 * s, ink, lw * .7, seed + 20 + r_ * 2 + sg)
        Ca.line(bp.S([(sg * 1.55, -3.6), (sg * 1.75, -5.2), (sg * 1.45, -7.9)], .12, n=6), 2.6 * k, BR['hot'], taper=(.3, .4), seed=seed + 30 + sg, alpha=.6)
    Ca.line(bp.S([(0, -2.2), (0, -3.9), (0, -8.3)], .17, n=6), 2.8 * k, ink, taper=(.2, .2), seed=seed + 33)
    Ca.unclip()
    for edge, sd in ((cu[:5], 40), (cu[4:7], 41), ([cu[0], cu[12], cu[11]], 42)):          # gold trim: neckline and armholes
        e = bp.S(edge, .16, n=6); Ca.line(e, 9 * k, BR['gold'], taper=(.05, .05), press=.1, seed=seed + sd); Ca.line(e - key2 * 2.5 * k, 3 * k, BR['gold_lt'], taper=(.1, .1), seed=seed + sd + 5)
    # the wound: cracks of light from the sternum across the plate (no blood)
    wnd = bp.P([(0., -2.8)], .2)[0]
    if crack > 0:
        r = np.random.default_rng(seed + 9); Ca.clip(CU)
        for j in range(11):
            a0 = r.uniform(0, 2 * math.pi); ln = r.uniform(1.4, 3.6) * s * crack; P = [wnd]
            for q in range(6): a0 += r.uniform(-.55, .55); P.append(P[-1] + np.array([math.cos(a0), math.sin(a0)]) * ln / 6)
            P = np.array(P); Ca.line(P, 10 * k, '#ff7a2a', taper=(.05, .95), seed=seed + 60 + j); Ca.line(P, 3.4 * k, '#fff6d8', taper=(.05, .95), seed=seed + 80 + j)
        Ca.unclip()
    # ---- pauldrons (layered spiked plates over the shoulders) and bracers
    for sd in (-1, 1):
        J = A_[sd][2]; S3, E3, W3, u3 = J['S'], J['E'], J['W'], J['up']
        c = bp.P3(np.array([S3 + u3 * .35 + np.array([0, .25, .1])]))[0]; ax = bp.P3(np.array([S3 + u3 * 1.6]))[0] - c; ax = ax / (np.hypot(*ax) + 1e-9)
        nx = np.array([-ax[1], ax[0]]); nx = nx if nx[1] < 0 else -nx                # the side of the plate facing up
        for j, (sc_, off) in enumerate(((1.25, .55), (1.12, .15), (1.0, -.25))):
            R = sc_ * s; a_ = np.linspace(0, math.pi, 18)
            P = np.vstack([c + ax * off * s + ax * np.cos(a_)[:, None] * R + nx * np.sin(a_)[:, None] * R * .78, [c + ax * off * s - ax * R * .9]])
            _plate(Ca, P, BR['plate'] if j else BR['base'], BR['lit'], key2, .22 * s, ink, lw * .9, seed + 100 + sd * 10 + j)
            Ca.line(P[:18] + nx * 3 * k, 5 * k, BR['gold'], taper=(.1, .1), seed=seed + 110 + sd * 10 + j, alpha=.9)
        for j, (o, ln) in enumerate(((-.60, 1.25), (0., 1.65), (.60, 1.2))):           # spikes
            b0 = c + ax * o * s + nx * .70 * s; tip = b0 + (nx * .9 + ax * o * .6) / np.hypot(*(nx * .9 + ax * o * .6)) * ln * s
            S_ = spike(b0 - ax * .17 * s, tip, b0 + ax * .17 * s, .05, 0., 10)
            _plate(Ca, S_, '#5a3a24', BR['hot'], key2, .07 * s, ink, lw * .8, seed + 130 + sd * 10 + j)
        e = bp.P3(np.array([E3 + (W3 - E3) * .28]))[0]; w = bp.P3(np.array([W3 + (W3 - E3) * .02]))[0]
        dd = w - e; u = dd / (np.hypot(*dd) + 1e-9); nn = np.array([-u[1], u[0]]); wd = .78 * s
        brc = np.array([e + nn * wd * 1.05, w + nn * wd * .95, w - nn * wd * .95, e - nn * wd * 1.05])
        _plate(Ca, brc, BR['plate'], BR['lit'], key2, .20 * s, ink, lw * .9, seed + 150 + sd)
        for q in (e, w): Ca.line(np.array([q + nn * wd * 1.06, q - nn * wd * 1.06]), 8 * k, BR['gold'], taper=(0, 0), seed=seed + 160 + sd)
    with mat(ARES_MAT):                                                        # big clenched fists over the tube ends
        for sd in (-1, 1): TK.fist2d(Ca, bp, A_[sd][2], s, L, skin=0., seed=seed + 170 + sd, scale=1.12)
    armour = Ca.layer()
    rgba = TK.sum_layers([cloak] + [lay[n_] for n_ in ('back', 'body') if n_ in lay] + [armour] + [lay[n_] for n_ in ('head', 'beard') if n_ in lay])
    # skull line (above the brows) and the jaw line (below the mouth) for the fire
    hs = d['head']; fx = d['fx']
    yb = fx.P(np.array([(0., .42)]), .02)[0][1]; yj = fx.P(np.array([(0., -.45)]), .02)[0][1]
    hair = _contig(hs, hs[:, 1] < yb); jaw = _contig(hs, hs[:, 1] > yj)
    return dict(rgba=rgba, hair=hair, jaw=jaw, eyes=[d['pts']['eyeL'], d['pts']['eyeR']], wound=wnd, cuirass=CU, head=hs, d=d)
