"""k10: ATHENA behind the yard wall, screen right: tall, calm, terrible.  Sculpted with kr.avlu_sdf: a classical
face with real planes in the shadow of a Corinthian helmet pushed up on her head (its empty eye-holes over her brow), a horsehair
crest, long hair falling from under the helmet, a gold scale aegis with a small gorgon boss over a folded peplos, a hand closed round
the spear, a round shield with an owl.  Shaded twice (moon-dark / her own white-gold light) and cached as plates; crest and hair are
separate plates so the shot can let them move."""
import math
import numpy as np, cv2
from motor import W, H
from motor import el3b as E
from motor.paint import rgb
from motor.ink import Cel, spl, resample
from motor.kit import spike
from kr import avlu_sdf as D
from kr.avlu_el import g_name

f32 = np.float32
unit = E.unit
A3 = lambda *p: np.array(p, float)
SC = 1.30
EYE = np.array([1560., 258.]); SH, SB = 90., 100.
INKC = '#0c0c18'
YAW, PITCH, ROLL = -.40, -.07, -.02

ML = {'*': dict(shade='#5a6390', base='#c9cfe6', lit='#fff6e2'), 'skin*': dict(shade='#6c6a92', base='#dccbc6', lit='#fff2dc'), 'helm*': dict(shade='#4e3c24', base='#a8843e', lit='#ffe9b0'), 'gold*': dict(shade='#5a4224', base='#bd9442', lit='#fff0bc'),
      'aeg*': dict(shade='#4a3a2a', base='#a07c38', lit='#ffe09a'), 'wood*': dict(shade='#3e3038', base='#8a6a4c', lit='#ffe2b0'), 'blade*': dict(shade='#5a6390', base='#cfd8f0', lit='#ffffff'), 'sh_face': dict(shade='#26305a', base='#4a5a90', lit='#a8b8e4'), 'hole*': dict(shade='#120f1c', base='#1a1626', lit='#2a2440')}
MD = {'*': dict(shade='#10142a', base='#1c2340', lit='#394671'), 'skin*': dict(shade='#0f1226', base='#20253f', lit='#414b72'), 'helm*': dict(shade='#0c0e1a', base='#1b1c2c', lit='#474c66'), 'gold*': dict(shade='#0f0f1a', base='#23222e', lit='#50536a'),
      'aeg*': dict(shade='#0c0d18', base='#191a28', lit='#383c54'), 'wood*': dict(shade='#0c0d16', base='#1c1a24', lit='#4a4c60'), 'blade*': dict(shade='#141a30', base='#2a3354', lit='#7f90c0'), 'sh_face': dict(shade='#0a0d1c', base='#151b34', lit='#2c3860'), 'hole*': dict(shade='#05060c', base='#07080f', lit='#0a0c16')}


def face(S):
    """her head in head3 units (eye line 0, chin -1, crown +1), inside the current transform"""
    g = S.g('skin_h', k=.04)
    S.ell((0, .30, -.12), (.68, .72, .82), g); S.ell((0, -.18, .16), (.56, .70, .60), g, k=.14)
    for sg in (-1, 1):
        S.cone((sg * .44, -.42, .10), (sg * .10, -.86, .60), .20, .115, g, k=.16)                          # jaw
        S.ell((sg * .37, -.24, .50), (.19, .13, .19), g, k=.12)                                            # cheekbone
        S.cone((sg * .08, .155, .755), (sg * .47, .175, .56), .060, .055, g, k=.09)                          # brow ridge
    S.ell((0, -.89, .60), (.145, .105, .115), g, k=.10)                                                     # chin
    for sg in (-1, 1): S.ell((sg * .275, .000, .80), (.185, .095, .150), g, k=.08, op=1); S.ell((sg * .270, -.005, .565), (.150, .125, .135), g, k=.03)     # sockets, eyeballs
    S.cone((0, .17, .755), (0, -.30, .955), .050, .062, g, k=.055); S.ell((0, -.335, .90), (.080, .055, .090), g, k=.04)      # straight Greek nose
    for sg in (-1, 1): S.ell((sg * .072, -.345, .835), (.050, .046, .070), g, k=.03)
    S.ell((0, -.545, .742), (.165, .040, .068), g, k=.045); S.ell((0, -.640, .738), (.125, .046, .066), g, k=.045); S.cone((-.14, -.592, .80), (.14, -.592, .80), .012, .012, g, k=.02, op=1)
    S.cone((0, -.55, -.10), (0, -1.75, -.34), .42, .47, S.g('skin_n', 'skin_h', k=.05))


def helmet(S):
    """a Corinthian helmet pushed up: the mask part points up and forward over her brow"""
    S.push(E.rx(-46), (0, .62, -.06)); g = S.g('helm', k=.02); r = A3(.80, .98, .96)
    S.ell((0, 0, 0), r, g); S.cone((0, .20, .93), (0, -.44, 1.00), .085, .060, g, k=.05)                          # dome, nose guard
    for sg in (-1, 1): S.cone((sg * .05, .235, .92), (sg * .58, .20, .70), .060, .045, g, k=.06); S.cone((sg * .60, -.10, .55), (sg * .20, -.98, .82), .19, .10, g, k=.12)     # brow band, cheek pieces
    S.cone((0, .55, .80), (0, .985, .10), .075, .085, g, k=.05); S.cone((0, .985, .10), (0, .70, -.72), .085, .075, g, k=.05)        # the crest holder
    S.ell((0, -.04, -.03), r - .085, g, op=1, k=.01)
    S.box((0, -.72, 1.0), (.070, .36, .45), .03, g, op=1, k=.02)
    for sg in (-1, 1): S.ell((sg * .285, .035, .98), (.205, .098, .42), g, R=E.rz(sg * 8), op=1, k=.02)
    n = unit(A3(0, -1., -.42)); S.cut(n * .56, n, 'helm', k=.02)
    S.ell((0, -.02, -.02), r - .095, S.g('hole'))
    fr = S.frame(); S.pop(); return fr


def body():
    S = D.Scene(); k = SH / SB; S.push(D.rotm(YAW, PITCH, ROLL), (0, 0, 0), k); hf = S.frame(); face(S); hm = helmet(S); S.pop()
    S.push(D.rotm(-.14, .03, 0.), (0, .02, -.05)); bf = S.frame()
    # peplos: chest, waist, folds hanging from the shoulders; the overfold's edge at the waist
    c = S.g('cloth', k=.04); S.ell((0, -2.55, -.35), (1.42, 1.25, .78), c); S.ell((0, -4.0, -.32), (1.22, 1.5, .78), c, k=.35)
    for sg in (-1, 1): S.ell((sg * .56, -2.62, .32), (.52, .50, .42), c, k=.18); S.cone((sg * .40, -1.55, -.38), (sg * 1.55, -1.78, -.36), .34, .36, c, k=.12)
    # aegis: a scaled cape over the shoulders and breast, wavy lower edge, gorgon boss
    a = S.g('aeg', k=.03); S.ell((0, -2.22, -.34), (1.70, .98, .92), a)
    for sg in (-1, 1): S.ell((sg * 1.52, -1.86, -.32), (.58, .46, .56), a, k=.20); S.ell((sg * .56, -2.46, .34), (.55, .46, .46), a, k=.16)
    S.ell((0, -1.25, -.30), (.66, .55, .70), a, op=1, k=.06); S.cut((0, -2.86, 0), (0, -1, 0), 'aeg', k=.03)
    for sg in (-1, 1): S.ell((sg * .98, -3.02, .3), (.44, .34, 1.2), a, op=1, k=.05); S.ell((sg * 1.95, -2.62, .1), (.42, .38, 1.2), a, op=1, k=.05)
    n = S.g('gold_n', k=.02); S.ring((0, -1.40, -.26), .66, .058, n, R=E.rx(20)); b = A3(0, -2.36, .86); S.ell(b, (.27, .29, .12), S.g('gold_b')); S.ring(b, .285, .040, S.g('gold_br'), R=E.rx(90))
    for sg in (-1, 1): S.ell((sg * 1.22, -1.56, .22), (.145, .145, .08), S.g('gold_p')); S.ell((sg * 1.22, -1.56, .29), (.06, .06, .05), S.g('gold_q'))
    # her right arm (screen left): down, then up to the spear
    ar = S.g('skin_a', k=.05); s0, e0, w0 = A3(-1.70, -1.92, -.22), A3(-2.28, -3.28, .28), A3(-2.36, -2.46, .92)
    S.cone(s0, e0, .40, .30, ar); S.ell(s0 * .6 + e0 * .4 + A3(-.02, 0, .10), (.36, .62, .36), ar, k=.10); S.cone(e0, e0 * .6 + w0 * .4, .30, .30, ar, k=.05); S.cone(e0 * .6 + w0 * .4, w0, .30, .185, ar, k=.05)
    y = unit(w0 - e0); q = e0 * .25 + w0 * .75; S.econe(q, w0 - y * .02, .285, .235, 1., S.g('gold_w'), cut=True); S.cut(w0 - y * .02, y, 'gold_w')
    y2 = unit(e0 - s0); q = s0 * .42 + e0 * .58; S.econe(q, q + y2 * .20, .405, .385, 1., S.g('gold_ar'), cut=True); S.cut(q + y2 * .20, y2, 'gold_ar')
    # the spear and the hand closed round it
    sx, sz = -2.42, 1.16; sh = S.g('wood'); S.cone((sx, -8., sz), (sx, 1.95, sz), .068, .062, sh)
    bl = S.g('blade'); S.ell((sx, 2.62, sz), (.235, .80, .075), bl); S.cone((sx, 1.75, sz), (sx, 2.6, sz), .10, .03, bl, k=.03); S.cone((sx, 1.70, sz), (sx, 1.95, sz), .115, .10, S.g('gold_s'))
    hy = -2.16; hd = S.g('skin_hd', 'skin_a', k=.08); S.ell((sx - .20, hy - .02, sz - .22), (.155, .36, .24), hd); S.cone(w0, (sx - .16, hy - .22, sz - .26), .185, .19, hd, k=.08)
    for j in range(4):
        y_ = hy + .285 - j * .178; rr = (.092, .097, .092, .080)[j]; P = [(sx - .27, y_ + .02, sz - .08), (sx - .16, y_ + .01, sz + .125), (sx + .075, y_ - .005, sz + .160), (sx + .175, y_ - .01, sz + .02)]
        S.chain(P, [rr * 1.08, rr * 1.04, rr, rr * .88], S.g(f'skin_f{j}'), k=.012)
    S.chain([(sx - .10, hy + .20, sz - .30), (sx + .10, hy + .36, sz - .06), (sx + .085, hy + .475, sz + .15), (sx - .03, hy + .50, sz + .19)], [.12, .105, .092, .075], S.g('skin_t'), k=.012)
    # her left arm goes behind the shield
    S.cone((1.72, -1.92, -.22), (2.15, -3.3, .1), .40, .32, S.g('skin_l'), k=.05); S.econe((1.93, -2.62, -.03), (2.0, -2.84, .0), .41, .40, 1., S.g('gold_al'), cut=True)
    S.pop()
    # the shield: a shallow bowl with a broad rim, turned a little to the light
    Rs = D.rotm(-.34, .06, 0.); S.push(Rs, (2.38, -2.92, 1.05)); sf = S.frame(); S.ell((0, 0, 0), (1.52, 1.52, .36), S.g('sh_face')); S.cut((0, 0, -.02), (0, 0, -1), 'sh_face'); S.ring((0, 0, .0), 1.55, .150, S.g('gold_sr'), R=E.rx(90), sq=.8); S.ring((0, 0, .09), 1.40, .035, S.g('gold_sq'), R=E.rx(90)); S.pop()
    return S, dict(head=hf, helm=hm, body=bf, shield=sf)


# ------------------------------------------------------------------------------------------------ painted detail
def scales(k=150):
    """overlapping scales of the aegis (front projection) -> (fill factor map RGBA, ink RGBA)"""
    x0, y0, w, h = -2.5, -1.1, 5.0, 2.4; I, Hl = Cel(int(w * k), int(h * k)), Cel(int(w * k), int(h * k)); P = lambda x, y: ((x - x0) * k, (y0 - y) * k); dx, dy = .26, .185
    for r in range(13):
        y = -1.15 - r * dy
        for c in range(-10, 11):
            x = (c + .5 * (r % 2)) * dx; sag = .10 * (abs(x) / 1.7) ** 2; t = np.linspace(0, math.pi, 12); q = np.array([P(x + dx * .5 * math.cos(a), y - sag - dy * 1.12 * math.sin(a)) for a in t])
            I.line(q, .022 * k, INKC, taper=(.15, .15), seed=r * 31 + c, press=.2); q2 = np.array([P(x + dx * .36 * math.cos(a), y - sag - dy * .86 * math.sin(a)) for a in t[2:8]]); Hl.line(q2, .020 * k, '#ffffff', taper=(.4, .4), seed=r + c)
    return I.rgba(), Hl.rgba(), x0, y0, k


def folds(k=150):
    """the peplos: long hanging folds from under the aegis (front projection) -> (shade wedges, light ridges, ink) RGBA"""
    x0, y0, w, h = -1.9, -2.3, 3.8, 3.6; A_, B_, I = (Cel(int(w * k), int(h * k)) for _ in range(3)); P = lambda q: np.stack([(np.asarray(q, float)[:, 0] - x0) * k, (y0 - np.asarray(q, float)[:, 1]) * k], -1); r = np.random.default_rng(21)
    for i in range(12):
        u = -1.02 + 2.04 * i / 11.; top = -2.72 - .10 * r.random() - .22 * (abs(abs(u) - .5) < .22); fan = 1.0 + .16 * r.uniform(-1, 1); wd = .055 + .035 * r.random(); y = np.linspace(top, -5.6, 14); v = np.linspace(0, 1, 14); xc = u * (1 + .10 * v * fan) + .035 * np.sin(v * 5 + i * 1.7) + .10 * u * np.sin(v * 3.)
        wv = wd * np.minimum(1, v * 3.5) * (1 + .5 * v); A_.fill(np.vstack([P(np.c_[xc, y]), P(np.c_[xc + wv, y])[::-1]]), '#ffffff'); B_.fill(np.vstack([P(np.c_[xc - wv * .15, y]), P(np.c_[xc - wv * .75, y])[::-1]]), '#ffffff')
        I.line(P(np.c_[xc, y]), .020 * k, INKC, taper=(.35, .1), seed=i, press=.3)
    return A_.rgba(), B_.rgba(), I.rgba(), x0, y0, k


def owl(k=150):
    """the shield's own relief: a frontal owl over an olive branch, inside a ring of rays -> (gold mask RGBA, ink RGBA)"""
    x0, y0, w = -1.6, 1.6, 3.2; C, I = Cel(int(w * k), int(w * k)), Cel(int(w * k), int(w * k)); P = lambda q: np.stack([(np.asarray(q, float)[:, 0] - x0) * k, (y0 - np.asarray(q, float)[:, 1]) * k], -1); lw = .030 * k
    def both(p, w_=1., **kw): C.fill(p, '#ffffff'); I.line(np.vstack([p, p[:1]]), lw * w_, INKC, taper=(0, 0), press=.2, seed=3, **kw)
    el = lambda x, y, a, b, n=40: P(np.c_[x + a * np.cos(np.linspace(0, 2 * math.pi, n)[:-1]), y + b * np.sin(np.linspace(0, 2 * math.pi, n)[:-1])])
    I.line(np.vstack([el(0, 0, 1.18, 1.18, 90)] * 1 + [el(0, 0, 1.18, 1.18, 90)[:1]]), lw * .8, INKC, taper=(0, 0))
    for i in range(36): a = i * math.pi / 18; I.line(P([(1.22 * math.cos(a), 1.22 * math.sin(a)), (1.34 * math.cos(a), 1.34 * math.sin(a))]), lw * .8, INKC, taper=(.1, .4), seed=i)
    for sg in (-1, 1):                                                                                          # wings, half open
        wg = spl(P([(sg * .30, .16), (sg * .66, .22), (sg * .98, .02), (sg * .90, -.40), (sg * .66, -.74), (sg * .40, -.86), (sg * .34, -.40)]), True, corners=(0,), n=8); both(wg)
        for j in range(4): I.line(spl(P([(sg * (.46 + .12 * j), .06 - .03 * j), (sg * (.54 + .10 * j), -.28), (sg * (.44 + .10 * j), -.74 + .10 * j)]), n=8), lw * .7, INKC, taper=(.2, .4), seed=20 + j)
    both(spl(P([(-.34, .10), (.34, .10), (.40, -.40), (.22, -.88), (0, -.98), (-.22, -.88), (-.40, -.40)]), True, n=8))
    for r in range(5):
        for c in range(-2, 3): x = (c + .5 * (r % 2)) * .15; I.line(P(np.array([(x - .06, -.10 - r * .14), (x, -.17 - r * .14), (x + .06, -.10 - r * .14)])), lw * .6, INKC, taper=(.2, .2), seed=40 + r * 5 + c)
    both(spl(P([(-.44, .62), (-.30, .54), (0, .56), (.30, .54), (.44, .62), (.42, .26), (.22, .02), (0, -.06), (-.22, .02), (-.42, .26)]), True, corners=(0, 4), n=8), 1.2)
    for sg in (-1, 1): p = el(sg * .20, .30, .165, .165); I.fill(p, INKC); I.fill(el(sg * .20, .30, .118, .118), '#c89a44'); I.fill(el(sg * .20, .30, .072, .072), INKC)
    I.fill(P([(-.06, .20), (.06, .20), (0, .02)]), INKC)
    return C.rgba(), I.rgba(), x0, y0, k


def features(K, S, cam, hf, st, w, light):
    """eyes, brows, nostrils and lips drawn on the sculpted face; light = lit state (eyes burn pale gold)"""
    R, t, sc = hf; fw = R @ A3(0, 0, -1.)
    def on(P): P = np.asarray(P, float); O = t + (np.c_[P, np.full(len(P), 1.6)] * sc) @ R.T; X, ok = D.cast(S, O, fw); return X
    px = lambda P, n=8, cl=False: spl(cam.px(on(P)), cl, n=n)
    C = K.C; u = SH * SC; line = INKC
    for sg in (-1, 1):
        x = lambda v: sg * v
        up = [(x(.125), -.030), (x(.185), .040), (x(.275), .062), (x(.365), .036), (x(.430), -.012)]; lo = [(x(.125), -.030), (x(.200), -.050), (x(.290), -.056), (x(.370), -.040), (x(.430), -.012)]
        U, L = px(up), px(lo); Ep = np.vstack([U, L[::-1]]); C.fill(Ep, '#fff8dc' if light else '#4a5478'); C.clip(Ep)
        c = cam.px(on([(x(.275) - .022, .004)]))[0]; a = np.linspace(0, 2 * math.pi, 30)[:-1]; r = .064 * u
        C.fill(np.c_[c[0] + r * np.cos(a), c[1] + r * np.sin(a)], '#e8b84a' if light else '#6a78a8'); C.fill(np.c_[c[0] + r * .62 * np.cos(a), c[1] + r * .62 * np.sin(a)], '#fff6c4' if light else '#8896c4')
        C.fill(np.vstack([U - [0, 30], (U + [0, .022 * u])[::-1]]), '#8a7a9c' if light else '#141830', .55); C.unclip()
        C.line(U, .040 * u, line, taper=(.15, .10), press=.2, seed=st + sg); C.line(L[4:], .017 * u, line, taper=(.5, .2), seed=st + 3 + sg, alpha=.85)
        C.line(px([(x(.150), .085), (x(.270), .118), (x(.400), .070)]), .015 * u, line, taper=(.4, .4), seed=st + 5 + sg, alpha=.7)
        C.line(px([(x(.075), .165), (x(.200), .222), (x(.340), .228), (x(.480), .160)]), .042 * u, '#241826' if light else '#0a0b16', taper=(.10, .75), press=.15, seed=st + 7 + sg)
        C.line(px([(x(.040), -.388), (x(.075), -.375), (x(.098), -.345)]), .020 * u, line, taper=(.3, .4), seed=st + 9 + sg)
    m = [(-.172, -.600), (-.090, -.578), (-.030, -.572), (0, -.584), (.030, -.572), (.090, -.578), (.172, -.600)]; UL = px([(-.172, -.600), (-.080, -.532), (-.028, -.516), (0, -.530), (.028, -.516), (.080, -.532), (.172, -.600)]); LL = px([(-.172, -.600), (-.090, -.668), (0, -.690), (.090, -.668), (.172, -.600)]); ML_ = px(m)
    C.fill(np.vstack([UL, ML_[::-1]]), '#8c4a56' if light else '#141225'); C.fill(np.vstack([ML_, LL[::-1]]), '#c27a78' if light else '#24223c', .85)
    C.line(ML_, .026 * u, line, taper=(.15, .15), press=.3, seed=st + 13); C.line(px([(-.07, -.715), (0, -.728), (.07, -.715)]), .015 * u, line, taper=(.4, .4), seed=st + 14, alpha=.6)
    C.line(px([(-.012, -.455), (-.010, -.500)]), .012 * u, line, taper=(.4, .5), seed=st + 15, alpha=.4)


# ------------------------------------------------------------------------------------------------ hair and crest (drawn strands)
HAIR = {1: dict(back='#1c1522', base='#4a3226', lit='#a8763c', hi='#ffe2a0', line='#140c16'), 0: dict(back='#07070e', base='#10111e', lit='#22283f', hi='#43507a', line='#05050a')}
CREST = {1: dict(back='#46507e', base='#a9b3d8', lit='#eef0ff', hi='#fff8e0', line='#1a1c34'), 0: dict(back='#0c1022', base='#1b2140', lit='#36426c', hi='#6678ac', line='#07080f')}


def lock(C, P, w, pal, sd, k, hi=True):
    """one wavy lock along the screen polyline P (root -> tip), w = root width: base, a lit lens on the light side, strand lines, ink"""
    R = resample(spl(P, n=10), 3.); n = len(R); v = np.linspace(0, 1, n); T = np.gradient(R, axis=0); T /= np.hypot(T[:, 0], T[:, 1])[:, None] + 1e-9; N = np.c_[-T[:, 1], T[:, 0]]
    pr = w * .5 * np.minimum(1, .62 + 2 * v) * np.clip(1 - v, 0, 1) ** .55 * (1 + .12 * np.sin(v * 9 + sd)); q = lambda s: R + N * (pr * s)[:, None]
    B = np.vstack([q(1), q(-1)[::-1]]); C.fill(B, pal['base']); a, b = int(n * .10), int(n * .86); C.fill(np.vstack([q(-.95)[a:b], (q(-.95 + .75) * np.sin(np.linspace(0, math.pi, n))[:, None] + q(-.95) * (1 - np.sin(np.linspace(0, math.pi, n)))[:, None])[a:b][::-1]]), pal['lit'])
    if hi: c, d = int(n * .22), int(n * .52); s_ = np.sin(np.linspace(0, math.pi, d - c))[:, None]; C.fill(np.vstack([q(-.80)[c:d], (q(-.80)[c:d] * (1 - s_) + q(-.42)[c:d] * s_)[::-1]]), pal['hi'], .9)
    for i, s in enumerate((-.35, .10, .55)): C.line(q(s)[int(n * (.05 + .06 * i)):int(n * (.80 - .10 * i))], .9 * k, pal['line'], taper=(.3, .6), seed=sd + i, alpha=.7)
    C.line(q(1), 1.7 * k, pal['line'], taper=(.1, .2), seed=sd + 7); C.line(q(-1), 1.4 * k, pal['line'], taper=(.1, .2), seed=sd + 8)


def hair_layers(cam, hf, side, st):
    """locks falling from under the helmet: side 'back' (behind neck and shoulders) or 'front' (over the aegis)"""
    R, t, sc = hf; P = lambda x, y, z: cam.px(t + R @ (A3(x, y, z) * sc)); C = Cel(int(520 * SC), int(660 * SC), int(1300 * SC), 0); u = SH * SC; r = np.random.default_rng(5); pal = HAIR[st]
    if side == 'back':
        a, b = P(-.62, .10, -.3), P(.72, .10, -.3); m = (a + b) / 2; C.fill(spl(np.array([a, a + [-.30 * u, 1.0 * u], a + [-.42 * u, 2.1 * u], m + [0, 2.5 * u], b + [.62 * u, 2.2 * u], b + [.42 * u, 1.0 * u], b]), True, n=8), pal['back'])
        S_ = [(-.60, .05, -.2, -.40, 2.2, .30), (.70, .10, -.4, .62, 2.5, .34), (.66, .0, -.2, .40, 2.3, .32), (.74, .12, -.6, .86, 2.2, .30)]
    else: S_ = [(-.66, .34, .10, -.44, 2.55, .27), (-.64, .30, .20, -.20, 2.20, .22), (.74, .34, -.04, .66, 2.75, .30), (.72, .36, .08, .42, 3.05, .34), (.66, .34, .20, .16, 2.80, .28)]
    for i, (x, y, z, dx, L, w) in enumerate(S_):
        p = P(x, y, z); n = 9; ph = r.uniform(0, 6); Q = [p + [dx * u * (v ** .8) + .13 * u * math.sin(v * 8.5 + ph) * (.25 + v), L * u * v] for v in np.linspace(0, 1, n + 2)]; lock(C, np.array(Q), w * u, pal, 100 + i * 9, SC * 1.15)
    return C.rgba(), C.ox, C.oy


def crest_layer(cam, hm, st, part):
    """the horsehair crest: strands standing on the helmet's ridge from the brow over the crown, the tail falling behind"""
    R, t, sc = hm; P = lambda x, y, z: cam.px(t + R @ (A3(x, y, z) * sc)); C = Cel(int(620 * SC), int(760 * SC), int(1300 * SC), int(-300 * SC)); u = SH * SC; pal = CREST[st]; r = np.random.default_rng(8)
    an = np.linspace(-76, 150, 40); base = [A3(0, .99 * math.cos(math.radians(a)), -.97 * math.sin(math.radians(a))) for a in an]
    def strand(i, L, w, lean, pal_, seed):
        b = base[i] * 1.03; d = unit(base[i] * A3(1, 1 / .98, 1 / .96)); tg = A3(0, -math.sin(math.radians(an[i])), -math.cos(math.radians(an[i]))); q = np.clip((an[i] + 30) / 130., 0, 1)
        d1 = unit(d + tg * (lean + .5 * q)); g_ = R.T @ A3(0, -1, 0)
        pts = [b, b + d * L * .35, b + d * L * .60 + d1 * L * .15, b + d * L * .72 + d1 * L * .45 + g_ * L * .55 * q]; Q = np.array([P(*p) for p in pts]); lock(C, Q, w, pal_, seed, SC, hi=(seed % 3 == 0))
    sel = [i for i in range(len(an) - 1, -1, -1) if (an[i] < -26) == (part == 'front')]; r1 = r.uniform(-1, 1, len(an)); r2 = r.uniform(-1, 1, len(an))
    for i in sel: strand(i, .92 + .10 * r1[i] + .50 * np.clip((an[i] + 40) / 130, 0, 1), 30 / 90 * u, .95, dict(pal, base=pal['back'], lit=pal['base']), 200 + i * 7)
    for i in sel: strand(i, .74 + .08 * r2[i] + .55 * np.clip((an[i] + 40) / 130, 0, 1), 26 / 90 * u, .80, pal, 500 + i * 7)
    return C.rgba(), C.ox, C.oy


def make():
    S, fr = body(); cam = D.Cam(EYE[0] * SC, EYE[1] * SC, SB * SC, .035); z = SC
    g = D.render(S, cam, (int(1180 * SC), int(-260 * SC), int(2000 * SC), int(660 * SC)), lights=((.35, .85, .30, 0), (-.52, .66, .56, 0)), ao=.40)
    I_a, H_a, ax, ay, ak = scales(); O_c, O_i, ox, oy, ok = owl(); Qb, Qs = g.loc(fr['body']), g.loc(fr['shield']); ma, ms = g.isg('aeg').astype(f32)[..., None], g.isg('sh_face').astype(f32)[..., None]
    IA = D.decal(I_a, Qb[..., 0], Qb[..., 1], ax, ay, ak) * ma; HA = D.decal(H_a, Qb[..., 0], Qb[..., 1], ax, ay, ak)[..., 3:4] * ma; OC = D.decal(O_c, Qs[..., 0], Qs[..., 1], ox, oy, ok)[..., 3:4] * ms; OI = D.decal(O_i, Qs[..., 0], Qs[..., 1], ox, oy, ok) * ms
    F_a, F_b, F_i, fx_, fy_, fk_ = folds(); mc = g.isg('cloth').astype(f32)[..., None]; dF = lambda q: D.decal(q, Qb[..., 0], Qb[..., 1], fx_, fy_, fk_) * mc; FA, FB, FI = dF(F_a)[..., 3:4], dF(F_b)[..., 3:4], dF(F_i)[..., 3:4]
    Qh = g.loc(fr['head']); shd = g.soft((Qh[..., 1] - (-.105 + .10 * np.abs(Qh[..., 0]) + .03 * np.sin(Qh[..., 0] * 9))) * 1.0) * g.isg('skin_h')
    def paint(mg, hl, a, mc_):
        def fn(col, lit, hi):
            col = col * (1 - FB * lit[..., None] * .8) + D.C(mc_['lit']) * FB * lit[..., None] * .8; col = col * (1 - FA) + D.C(mc_['shade']) * FA; col = col * (1 - FI * .7) + D.C(INKC) * FI * .7
            if a > .5: col = col * (1 - shd[..., None]) + D.C('#574f7c') * shd[..., None]
            b = D.C(mg['shade']) * (1 - lit[..., None]) + D.C(mg['base']) * lit[..., None]; b = b * (1 - hi[..., None]) + D.C(mg['lit']) * hi[..., None]; col = col * (1 - OC) + b * OC; col = col * (1 - OI[..., 3:4]) + OI[..., :3] * (1. if a > .5 else .10)
            col = col * (1 - HA * lit[..., None] * a) + D.C(hl) * HA * lit[..., None] * a; return col * (1 - IA[..., 3:4] * .85) + IA[..., :3] * .85
        return fn
    L0, L1, sil = D.two_state(g, MD, ML, (0, .30, .78), (1, .14, .80), 70, 1.9, .62, paint(MD['gold*'], '#50536a', .4, MD['*']), paint(ML['gold*'], '#ffe9b0', .75, ML['*']),
                              [((.35, -.9), '#8fa4e0', .60, 2.0 * z, (.3, .8, 0))], [((-.6, -.8), '#fffbe8', .85, 1.6 * z, (-.5, .7, 0)), ((1, -.2), '#ffe9b0', .80, 2.4 * z, (.8, .2, 0))])
    out = {}
    for st, L in ((0, L0), (1, L1)):
        K = D.Ink(g); K.overlaps(2.7 * z, INKC, 40, d0=.05, d1=.22, sig=1.3, corner=6.); features(K, S, cam, fr['head'], 60, 1., st == 1); K.silhouette(sil, 4.0 * z, INKC, 41); R = K.on(L)
        cf = crest_layer(cam, fr['helm'], st, 'front'); cr = crest_layer(cam, fr['helm'], st, 'back'); hb = hair_layers(cam, fr['head'], 'back', st); hf_ = hair_layers(cam, fr['head'], 'front', st)
        hg = np.pad(cv2.dilate(g.isg('helm', 'hole').astype(np.uint8), np.ones((5, 5), np.uint8)), K.pad).astype(f32); dy, dx = hf_[2] - R[2], hf_[1] - R[1]; hh, ww = hf_[0].shape[:2]
        M_ = cv2.warpAffine(hg, np.float32([[1, 0, -dx], [0, 1, -dy]]), (ww, hh)); hf_ = (hf_[0] * (1 - M_[..., None]), hf_[1], hf_[2])
        out[f'body{st}'] = (R[0].astype(np.float16), R[1], R[2])
        for n, q in (('crest', cr), ('crestf', cf), ('hairb', hb), ('hairf', hf_)): q = D.crop(q); out[f'{n}{st}'] = (q[0].astype(np.float16), q[1], q[2])
    p = K.pad; out['red'] = (np.pad(D.rim_z(g, (-1, .1), 2.6 * z, n=(-.8, .1, 0)), p).astype(np.float16), R[1], R[2])
    hm = np.pad(cv2.GaussianBlur(g.isg('helm', 'hole', 'skin_h').astype(f32), (0, 0), .8), p); out['headm'] = (hm.astype(np.float16), R[1], R[2])
    Rh, t, sc = fr['head']; e = lambda x: cam.px(t + Rh @ (A3(x, 0, .72) * sc)) / SC; out['pts'] = dict(eyes=np.array([e(-.27), e(.27)]), head=cam.px(t + Rh @ (A3(0, .3, 0) * sc)) / SC, tip=cam.px(np.array([[-2.42, 3.4, 1.16]]))[0] / SC)
    return out
