"""k8 room plate: a Spartan room at night lit by one clay lamp.  Painted gouache wall (mud plaster, ochre dado) and earth floor,
the Lambda shield and the Corinthian helmet on the wall, a spear leaning in the corner; their lamp shadows on the plaster.
World = frame px at camera rest.  The plate covers world [-OX, W+OX] x [-OY, H+OY]  (plate px = world + (OX, OY))."""
import numpy as np, math, cv2, os
from motor import W, H, onbellek
from motor.paint import rgb, f32, ramp, grid, fbm, repaint, smooth, mottle, flat_dabs
from motor.ink import Cel, spl
from motor.kit import outline, shifted, mask_of, contours
from motor.comp import blur, over

OX, OY = 150, 90
PW, PH = W + 2 * OX, H + 2 * OY
LAMP = np.array([1560., 548.])          # the flame (world), on the stool to the right of the cradle
FLOOR = 612.                             # wall / floor line (world y)
INK = '#1b0d10'
BR = dict(spec='#fff4d6', hi='#ffd590', lit='#d39a4c', base='#94642a', shade='#563412', deep='#2a170a')


def T(P): return np.asarray(P, float) + [OX, OY]


def A(*p): return np.array(p, float)


def circ(c, r, n=72, ry=None):
    t = np.linspace(0, 2 * math.pi, n, endpoint=False); return np.c_[c[0] + r * np.cos(t), c[1] + (ry or r) * np.sin(t)]


def crescent(c, r, ang, wd, span=1.45, n=40):
    """region of the disc (c, r) within wd of its edge toward angle ang (fill it clipped to the disc)"""
    t = np.linspace(ang - span, ang + span, n); d = np.array([math.cos(ang), math.sin(ang)])
    o = np.c_[c[0] + r * 1.3 * np.cos(t), c[1] + r * 1.3 * np.sin(t)]; c2 = np.asarray(c) - d * wd
    i = np.c_[c2[0] + r * np.cos(t[::-1]), c2[1] + r * np.sin(t[::-1])]
    return np.vstack([o, i])


# ------------------------------------------------------------------------------------------------ wall objects (plate px)
def lambda_shield(C, c, r):
    """bronze aspis hung flat on the wall, red Lambda; key from the lamp below right"""
    c = T(c); la = math.atan2(LAMP[1] + OY - c[1], LAMP[0] + OX - c[0])
    D = circ(c, r); C.fill(D, BR['base']); C.clip(D)
    C.fill(crescent(c, r, la + math.pi, r * .55), BR['shade']); C.fill(crescent(c, r, la + math.pi, r * .20), BR['deep'])
    C.fill(crescent(c, r, la, r * .24), BR['lit']); C.fill(crescent(c, r, la, r * .085, 1.0), BR['hi'])
    C.unclip()
    I = circ(c, r * .84); C.fill(I, BR['base']); C.clip(I)
    C.fill(crescent(c, r * .84, la + math.pi, r * .42), BR['shade'])
    C.fill(crescent(c, r * .84, la, r * .20), BR['lit'])
    lam = np.array([(0, -.64), (.54, .50), (.33, .50), (0, -.22), (-.33, .50), (-.54, .50)]) * r * .84 + c
    C.fill(lam, '#8c1812'); C.fill(crescent(c, r * .84, la + math.pi, r * .42), '#3a0a08', .55)
    C.fill(crescent(c, r * .84, la, r * .10, 1.0), BR['hi'], .9); C.fill(crescent(c, r * .84, la, r * .045, .55), BR['spec'])
    C.unclip()
    outline(C, lam, 2.2, INK, 5); outline(C, I, 2.0, INK, 6); outline(C, D, 3.4, INK, 7)
    for i in range(22):
        a = i / 22 * 2 * math.pi; p = c + r * .92 * np.array([math.cos(a), math.sin(a)]); lit = math.cos(a - la)
        C.fill(circ(p, 3.6, 10), BR['deep'] if lit < .2 else BR['shade']); C.fill(circ(p + [.8, .8], 1.6, 8), BR['hi'] if lit > .3 else BR['base'])
    return D


def helmet(C, c, u):
    """Corinthian helmet, a little turned toward the lamp: crest on a bronze holder, embossed border, eye slots with depth,
    long nose guard, cheek pieces with a seam, highlight bands; local y down, unit u px"""
    c = T(c); Q = lambda L: np.asarray(L, float) * u + c
    RD = dict(deep='#3a0606', shade='#64100c', base='#a01c14', lit='#d8402a', hi='#ff8a50')
    # crest: horsehair fan from the holder ridge, strands following the flow
    cr_o = [(.36, -.96), (.48, -1.42), (.32, -1.88), (-.10, -2.08), (-.60, -2.00), (-1.00, -1.64), (-1.20, -1.12), (-1.12, -.62)]
    cr_i = [(-.84, -.60), (-.72, -.96), (-.42, -1.18), (-.04, -1.20), (.20, -1.02)]
    CR = spl(Q(cr_o + cr_i), True, (0, 7), n=6); C.fill(CR, RD['base']); C.clip(CR)
    C.fill(Q([(-1.5, -2.4), (-.52, -2.4), (-.62, -1.6), (-.72, -1.1), (-.66, -.5), (-1.5, -.5)]), RD['shade'])
    C.fill(Q([(-1.5, -1.2), (-.95, -1.25), (-.90, -.5), (-1.5, -.5)]), RD['deep'])
    C.fill(Q([(.70, -2.4), (.14, -1.95), (.22, -1.40), (.10, -.95), (.7, -.9)]), RD['lit'])
    oo = spl(Q(cr_o), n=10); ii = spl(Q(cr_i[::-1]), n=10); r = np.random.default_rng(3)
    for i in range(90):
        v = (i + r.uniform(0, 1)) / 90; a0 = ii[int(v * (len(ii) - 1))]; o = oo[int(v * (len(oo) - 1))] + r.normal(0, 4, 2)
        m = (a0 + o) / 2 + (o - a0)[::-1] * [1, -1] * .06 * r.normal(0, 1)
        col = RD['deep'] if v > .55 else RD['shade'] if v > .25 else RD['hi']
        C.line(spl(np.array([a0 + (o - a0) * .05, m, o + (o - a0) * .08]), n=6), r.uniform(.9, 2.0), col, taper=(.25, .7), seed=i, alpha=.75)
    C.unclip()
    for i in range(0, len(oo) - 2, 2):
        p_ = oo[i]; nrm = p_ - Q([(-.35, -1.05)])[0]; nrm /= np.hypot(*nrm); q = p_ + nrm * r.uniform(7, 16) + r.normal(0, 3, 2)
        C.line(np.array([p_ - nrm * 8, (p_ + q) / 2 + r.normal(0, 2, 2), q]), r.uniform(1.8, 3.2), RD['base'] if i > len(oo) // 3 else RD['lit'], taper=(.05, .9), seed=100 + i)
    outline(C, CR, 2.4, INK, 11)
    hold = spl(Q([(-.86, -.56), (-.74, -.98), (-.42, -1.22), (-.04, -1.24), (.24, -1.04), (.20, -.94), (-.06, -1.10), (-.40, -1.08), (-.66, -.88), (-.74, -.52)]), True, n=5)
    C.fill(hold, BR['shade']); C.line(spl(Q([(-.70, -.90), (-.40, -1.14), (-.04, -1.17), (.18, -1.02)]), n=6), 2.2, BR['hi'], taper=(.3, .3), alpha=.9); outline(C, hold, 2.0, INK, 13)
    # bronze shell
    sh = [(-.78, -.05), (-.82, -.52), (-.60, -.88), (-.14, -1.06), (.34, -1.00), (.70, -.74), (.86, -.30), (.86, .14), (.80, .58), (.66, .98), (.42, 1.07),
          (.30, .88), (.27, .55), (.24, .42), (.06, .42), (.02, .55), (-.03, .90), (-.14, 1.07), (-.44, 1.03), (-.66, .82), (-.86, .64), (-.96, .46), (-.84, .22)]
    S = spl(Q(sh), True, (10, 13, 14, 17), n=6); C.fill(S, BR['base']); C.clip(S)
    C.fill(Q([(-1.2, -1.3), (-.10, -1.3), (-.22, -.7), (-.30, -.1), (-.26, .5), (-.20, 1.2), (-1.2, 1.2)]), BR['shade'])
    C.fill(Q([(-1.2, -1.3), (-.62, -1.2), (-.70, -.5), (-.74, .2), (-.60, .9), (-.50, 1.2), (-1.2, 1.2)]), BR['deep'])
    C.fill(spl(Q([(-.80, -.40), (-.74, -.10), (-.78, .30), (-.86, .30), (-.84, -.10)]), True, n=5), '#7a4a20', .9)          # reflected light band
    C.fill(spl(Q([(.40, -.96), (.72, -.70), (.85, -.25), (.84, .2), (.76, .62), (.62, .98), (.52, 1.0), (.66, .55), (.70, .05), (.64, -.45)]), True, n=6), BR['lit'])
    C.fill(spl(Q([(.50, -.90), (.78, -.52), (.84, -.10), (.72, -.30), (.58, -.68)]), True, n=6), BR['hi']); C.fill(spl(Q([(.62, -.78), (.78, -.50), (.70, -.52)]), True, n=4), BR['spec'])
    C.fill(spl(Q([(.06, -1.0), (.24, -.98), (.20, -.40), (.10, -.42)]), True, n=4), BR['lit'], .55)                       # polish band down the dome
    C.fill(spl(Q([(.70, .30), (.78, .55), (.66, .90), (.70, .52)]), True, n=5), BR['hi'])
    C.fill(circ(Q([(.18, -.80)])[0], 6, 12, 4), BR['spec'])
    # cheek pieces: seam from the eye slots down and back, lit band along the right guard's inner edge
    for sg, P in ((-1, [(-.68, .14), (-.62, .40), (-.48, .62), (-.40, .90)]), (1, [(.78, .12), (.74, .40), (.62, .66), (.56, .92)])):
        C.line(spl(Q(P), n=6), 2.0, INK, taper=(.3, .4), alpha=.75, seed=40 + sg); C.line(spl(Q(np.array(P) + [.04 * sg, -.02]), n=6), 1.6, BR['hi'] if sg > 0 else BR['shade'], taper=(.3, .4), alpha=.8, seed=42 + sg)
    C.fill(spl(Q([(.27, .50), (.31, .88), (.40, 1.02), (.36, .86), (.33, .55)]), True, n=4), BR['hi'], .9)
    # brow ridge
    br = [(-.80, -.20), (-.40, -.30), (-.02, -.16), (.14, -.10), (.30, -.18), (.62, -.26), (.84, -.16)]
    C.line(spl(Q(br), n=6), 2.4, INK, taper=(.2, .2), alpha=.85, seed=21); C.line(spl(Q(np.array(br) + [0, .06]), n=6), 2.0, BR['hi'], taper=(.3, .3), alpha=.8, seed=22)
    # the T opening with depth: dark interior, the far inner wall, the metal's thickness on the lower lip
    eyeL = [(-.70, .08), (-.46, -.08), (-.10, -.06), (.06, .05), (-.04, .21), (-.42, .24), (-.64, .18)]
    eyeR = [(.22, .05), (.34, -.07), (.64, -.06), (.80, .07), (.64, .20), (.34, .22)]
    slit = [(.06, .40), (.26, .40), (.30, 1.10), (.02, 1.10)]
    for P in (eyeL, eyeR):
        E_ = spl(Q(P), True, n=5); C.fill(E_, '#0c0604'); C.clip(E_)
        C.fill(E_ + [u * .03, u * .07], '#2a160c'); C.fill(E_ + [u * .02, u * .13], '#4a2a14')
        C.unclip()
        lo = E_[len(E_) // 2:]; C.line(lo + [0, 3], 2.0, BR['hi'], taper=(.3, .3), alpha=.85, seed=31)
        C.line(E_[:len(E_) // 2], 3.0, INK, taper=(.2, .2), seed=30)
    C.fill(Q(slit), '#0c0604'); C.fill(Q([(.06, .40), (.26, .40), (.24, .52), (.08, .52)]), '#2a160c')
    ng = spl(Q([(.04, .04), (.10, -.12), (.20, -.12), (.25, .04), (.24, .46), (.15, .50), (.05, .46)]), True, (4, 6), n=5)
    C.fill(ng, BR['base']); C.fill(spl(Q([(.15, -.08), (.21, .04), (.20, .44), (.15, .46)]), True, n=4), BR['hi']); outline(C, ng, 1.8, INK, 35)
    C.unclip()
    # embossed border following the rim of the shell
    m = (mask_of(S, PH, PW, 1) > .5).astype(np.uint8); m = cv2.erode(m, np.ones((3, 3), np.uint8), iterations=int(u * .07))
    cs = contours(m.astype(f32))
    if cs:
        B = max(cs, key=len); C.line(np.vstack([B, B[:1]]), 1.6, INK, taper=(0, 0), alpha=.55, closed=True)
        rt = B[B[:, 0] > c[0] + .2 * u]; C.line(rt + [-1.5, 0], 1.6, BR['hi'], taper=(.3, .3), alpha=.7) if len(rt) > 5 else None
    outline(C, S, 3.0, INK, 12)
    C.line(spl(Q([(.06, .42), (.24, .42)]), n=3), 2.2, INK, taper=(.1, .1))
    return S


def spear(C, butt, top, w=13.):
    """ash shaft, bronze leaf blade and butt spike; lit from the lamp on its left"""
    b, t = T(butt), T(top); d = (t - b) / np.hypot(*(t - b)); n = np.array([-d[1], d[0]])
    sh = np.array([b + n * w / 2, t + n * w / 2, t - n * w / 2, b - n * w / 2]); C.fill(sh, '#6a3e22')
    C.fill(np.array([b + n * w / 2, t + n * w / 2, t + n * w * .05, b + n * w * .05]), '#c98a50')
    C.line(np.array([b + n * w * .32, t + n * w * .32]), 2.0, '#ffd590', taper=(.3, .3), alpha=.8)
    outline(C, sh, 2.4, INK, 41)
    for k in range(3):
        p = t - d * (40 + k * 7); C.line(np.array([p + n * w * .6, p - n * w * .6]), 2.2, '#2a1a10', taper=(0, 0))
    L = 128; bw = 20; tip = t + d * L
    bl = spl(np.array([t + n * 5, t + d * L * .30 + n * bw, t + d * L * .72 + n * bw * .6, tip, t + d * L * .72 - n * bw * .6, t + d * L * .30 - n * bw, t - n * 5]), True, (3,), n=6)
    C.fill(bl, BR['base']); C.clip(bl); C.fill(np.array([t, tip, tip + n * 40, t + n * 40]), BR['lit']); C.fill(np.array([t + n * 2, tip, tip + n * 8, t + d * 30 + n * 12]), BR['hi']); C.unclip()
    C.line(np.array([t + d * 8, tip - d * 6]), 1.8, BR['deep'], taper=(.2, .4)); outline(C, bl, 2.4, INK, 42)
    sp_ = np.array([b + n * 7, b - d * 4 + n * 8, b - d * 46, b - d * 4 - n * 8, b - n * 7]); C.fill(sp_, BR['shade']); C.fill(np.array([b + n * 7, b - d * 4 + n * 8, b - d * 46]), BR['lit']); outline(C, sp_, 2.2, INK, 43)
    return sh


# ------------------------------------------------------------------------------------------------ the plate
def paint():
    x, y = grid(PH, PW); wx, wy = x - OX, y - OY
    d = np.hypot(wx - LAMP[0], (wy - LAMP[1]) * 1.08); gl = np.exp(-(d / 600.) ** 1.25)
    wall = ramp(np.clip(gl + .05 * fbm(PH, PW, (220, 70), (1, .5), 3), 0, 1), [(0, '#0f0908'), (.14, '#1d110d'), (.34, '#3c2418'), (.60, '#7a4a2e'), (.85, '#b67a48'), (1, '#d79a5c')])
    n = fbm(PH, PW, (190, 64, 22), (1, .55, .3), 5); wall = wall * (1 + .085 * n * (.35 + gl))[..., None]
    blot = smooth(.55, .75, fbm(PH, PW, (260, 90), (1, .5), 9)); wall = wall * (1 - .08 * blot * (.3 + gl))[..., None]
    dado = (wy > FLOOR - 92) & (wy <= FLOOR)
    dcol = ramp(np.clip(gl * 1.1, 0, 1), [(0, '#140806'), (.3, '#2e100b'), (.6, '#6a2618'), (1, '#a0442a')]) * (1 + .06 * n)[..., None]
    wall = np.where(dado[..., None], dcol, wall)
    gf = np.exp(-(np.hypot(wx - 1480, (wy - 760) * 2.3) / 760.) ** 1.3)
    fl = ramp(np.clip(gf + .04 * fbm(PH, PW, (180, 50), (1, .5), 7), 0, 1), [(0, '#0b0706'), (.2, '#1a110d'), (.5, '#3c2618'), (.8, '#6c4428'), (1, '#8c5a34')])
    fl = fl * (1 + .07 * fbm(PH, PW, (60, 18, 6), (1, .6, .4), 11, aspect=3.)[..., None])
    img = np.where((wy > FLOOR)[..., None], fl, wall)
    ao = np.exp(-np.abs(wy - FLOOR) / 26.) * .45; img = img * (1 - ao)[..., None]
    C = Cel(PW, PH)
    r = np.random.default_rng(4)
    for k in range(9):                                                    # mud-brick courses, faint
        yy = FLOOR - 92 - 60 * (k + 1) + OY
        C.line(np.array([(0, yy + r.normal(0, 1.5)), (PW, yy + r.normal(0, 1.5))]), 2.0, '#000000', taper=(0, 0), alpha=.22, press=.5, seed=k)
        for xx in np.arange(r.uniform(0, 140), PW, 140): C.line(np.array([(xx + (k % 2) * 70, yy), (xx + (k % 2) * 70 + r.normal(0, 2), yy + 60)]), 1.6, '#000000', taper=(.1, .1), alpha=.16, seed=int(xx) + k)
    for k in range(5):                                                    # cracks in the plaster
        p = np.array([r.uniform(700, 2000), r.uniform(80, 480)]); P = [p]
        for j in range(7): p = p + [r.normal(0, 14), r.uniform(10, 26)]; P.append(p)
        C.line(np.array(P), 1.4, '#000000', taper=(.2, .6), alpha=.35, seed=50 + k)
    C.line(np.array([(0, FLOOR - 92 + OY), (PW, FLOOR - 92 + OY)]), 4.0, '#e0a060', taper=(0, 0), alpha=.35, press=.4)
    C.line(np.array([(0, FLOOR - 88 + OY), (PW, FLOOR - 88 + OY)]), 2.4, '#000000', taper=(0, 0), alpha=.5, press=.4)
    L = C.layer(PH, PW); lm = (.25 + gl * 1.2)[..., None]; img = img * (1 - L[..., 3:4] * lm) + L[..., :3] * lm
    img = repaint(img.astype(f32), (30, 14, 7), seed=8, jit=(.008, .025, .03), op=.9, dry=.14)
    # wall objects with their lamp shadows on the plaster
    O = Cel(PW, PH)
    lambda_shield(O, (1440, 292), 146)
    helmet(O, (722, 352), 100)
    spear(O, (1812, FLOOR + 22), (1726, 128))
    peg = T([(700, 118)])[0]; O.fill(circ(peg, 13, 20, 11), '#5a3420'); O.fill(circ(peg + [3, -2], 8, 16, 6), '#a06a40'); outline(O, circ(peg, 13, 20, 11), 2.2, INK, 60)
    O.line(spl(np.array([peg + [-6, 4], peg + [-16, 40], T([(682, 200)])[0]]), n=6), 3.2, '#3a2214', taper=(.1, .1), seed=61)
    O.line(spl(np.array([peg + [8, 6], peg + [20, 44], T([(740, 168)])[0]]), n=6), 3.2, '#3a2214', taper=(.1, .1), seed=62)
    Lo = O.layer(PH, PW); a = Lo[..., 3]
    def cast(m, dx, dy, s, amt):
        return blur(shifted(m, dx, dy), s) * amt
    ms = np.zeros_like(a); x0 = int(OX + 1100)
    ms[:, :x0] = np.maximum(ms[:, :x0], cast(a, -34, -46, 12, .62)[:, :x0])
    ms[:, x0:int(OX + 1660)] = np.maximum(ms[:, x0:int(OX + 1660)], cast(a, -26, -40, 13, .66)[:, x0:int(OX + 1660)])
    ms[:, int(OX + 1660):] = np.maximum(ms[:, int(OX + 1660):], cast(a, 44, -26, 10, .66)[:, int(OX + 1660):])
    ms = ms * (wy < FLOOR + 30)
    img = img * (1 - ms[..., None]) + rgb('#0c0605') * ms[..., None] * .5
    pt = Lo[..., :3] / np.maximum(a, 1e-3)[..., None]
    pr = repaint(np.where(a[..., None] > .02, pt, img).astype(f32), (8, 4, 2.5), seed=6, jit=(.006, .02, .02), thr=(0, .012, .016), op=.7, dry=.1, mask=a)
    pt = pr * .28 + pt * .72
    lm = np.clip(.52 + 1.10 * gl, 0, 1.25)[..., None]                    # objects darken away from the lamp
    img = img * (1 - a[..., None]) + pt * a[..., None] * lm
    img = blur(img, .7)
    return img.astype(f32)


def plate(path='cache/k8_room.npy'):
    if not os.path.exists(onbellek.not_al(path)): onbellek.npy_yaz(path, paint().astype(np.float16))
    return np.load(path).astype(f32)
