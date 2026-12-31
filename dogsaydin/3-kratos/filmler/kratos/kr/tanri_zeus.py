"""k19 Zeus: old and powerful, long white hair and beard, heavy white brows, gold-white eyes, a white robe over one shoulder with a
gold clasp; lightning crawling over him.

The face and bust are kr.kratos's drawing (Zeus is Kratos's father: the same heavy brow and jaw) with era='norse' (age lines,
full beard), no tattoo, no scar.  `white()` swaps the beard / brow materials of kr.kratos to white for the length of one draw
(restored afterwards; kr/kratos.py itself is not edited).  On top: the mane (behind the head) and the hair over the skull
(clipped to the head), the robe, eye glow and the crawling lightning (motor.bolt.storm).
"""
import math
import numpy as np, cv2
from motor import W, H
from motor.paint import rgb, f32, smooth
from motor.ink import Cel, spl, resample
from motor.kit import outline, spike
from motor.karakter import rim
from motor.fx_core import h1, noise, FX, glow_poly
from motor import bolt as BO
from kr import kratos as KR
from kr.tanri_kit import body_proj

WHITE = dict(beard_grey='#eeecf2', beard_lt='#ffffff', beard_dk='#8e8aa0', beard_brown='#d8d4dc', brow_n='#e4e2ea', brow_g='#e4e2ea',
             goatee='#dcdae4', goatee_hl='#ffffff')
HAIR = dict(lit='#f4f2f8', mid='#c4c0d4', dark='#7e7a98', ink='#0f1020')


class white:
    """with white(): KR.draw(...) draws white beard and brows"""
    def __enter__(self):
        self.old = {k: KR.MAT[k] for k in WHITE}; KR.MAT.update(WHITE); return self

    def __exit__(self, *e): KR.MAT.update(self.old); return False


def _poly_mask(P, shape=(H, W)):
    m = np.zeros(shape, np.uint8); cv2.fillPoly(m, [np.round(np.asarray(P) * 4).astype(np.int32)], 255, lineType=cv2.LINE_AA, shift=2); return m


def _contour(m):
    cs, _ = cv2.findContours((m > 127).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if not cs: return None
    c = max(cs, key=cv2.contourArea)[:, 0, :].astype(float)
    return resample(np.vstack([c, c[:1]]), 5.)[:-1]


def _lock(C, cen, w0, ld, k, seed, ink, lw, prof=None, strands=3, cols=None, outl=False):
    """one lock of hair along the centre line cen: tapered body, lit strip toward the light, far side dark, strand lines, ink"""
    cols = cols or HAIR; cen = np.asarray(cen, float); n = len(cen)
    tg = np.gradient(cen, axis=0); tg /= (np.hypot(tg[:, 0], tg[:, 1])[:, None] + 1e-9); nn = np.c_[-tg[:, 1], tg[:, 0]]
    u = np.linspace(0, 1, n); ww = w0 * (np.interp(u, [0, .15, .55, 1], [.75, 1., .8, .04]) if prof is None else prof(u))
    Q = np.vstack([cen + nn * ww[:, None], (cen - nn * ww[:, None])[::-1]])
    C.fill(Q, cols['mid']); C.clip(Q)
    C.fill([Q, Q - ld * max(2., .55 * w0)], cols['lit'], evenodd=True)
    C.fill(Q + ld * .9 * w0, cols['dark'], .65)
    for j in range(strands):
        o = (j - (strands - 1) / 2) / max(1, strands - 1) * 1.1
        C.line(cen + nn * (ww * o)[:, None], 1.5 * k, cols['dark'] if j % 2 == 0 else cols['lit'], taper=(.2, .7), press=.3, seed=seed + j, alpha=.8)
    C.unclip()
    if outl: outline(C, Q, lw, ink, seed=seed + 9, press=.35, tremor=.2)
    else:                                                                     # only the lower edge inked: a separation, not a slat
        C.line(cen - nn * ww[:, None] * .98, lw * .55, ink, taper=(.4, .9), press=.3, seed=seed + 9, alpha=.75)
    return Q


def hair(d, s, yaw, f, light_dir=(-.6, -.8), seed=0, wind=0.):
    """-> (mane RGBA behind the body, hair RGBA over the head, points for the lightning, lock centre lines).
    Flowing white hair in separate locks: a dark base mass over the skull (so no bald gaps), locks combed up from a high hairline over
    the crown and back, the mane falling from the back of the head past the shoulders, two locks over the near shoulder; every tip
    lifted by the storm wind (wind 0..1)."""
    fx = d['fx']; k = s / 230.; lw = 4.0 * k; ink = HAIR['ink']
    back = 1. if yaw < 0 else -1.; bx = np.array([back, 0.])
    t = (f // 2) / 12.
    ld = np.asarray(light_dir, float); ld = ld / (np.hypot(*ld) + 1e-9)
    o = fx.P(np.array([(0., 0.)]), .02)[0]; dn = fx.P(np.array([(0., -1.)]), .02)[0] - o; dn = dn / (np.hypot(*dn) + 1e-9); up = -dn
    hs = d['head']; cx_, cy_ = hs.mean(0); hw = np.ptp(hs[:, 0]) / 2; hh = np.ptp(hs[:, 1]) / 2; top_y = hs[:, 1].min()
    def gust(i, amt=1.): return (bx * .8 + up * .35) * wind * amt * (18 + 10 * math.sin(t * 2.4 + i * 1.3)) * k
    # ---- base mass over the skull: the head silhouette grown outward minus the face below the hairline and the jaw
    m = _poly_mask(hs); rad = max(2, int(.16 * s))
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * rad + 1, 2 * rad + 1)))
    ang = math.degrees(math.atan2(up[0], -up[1]))
    dome = np.zeros((H, W), np.uint8)
    cen = (cx_ + back * hw * .12, top_y + hh * .55)
    cv2.ellipse(dome, (int(cen[0] * 4), int(cen[1] * 4)), (int(hw * 1.13 * 4), int(hh * .66 * 4)), ang, 0, 360, 255, -1, cv2.LINE_AA, 2)
    m = np.maximum(m, dome)
    hl = np.array([(-.74, .34), (-.62, .54), (-.36, .66), (0., .70), (.36, .66), (.62, .54), (.74, .34)])
    H_ = fx.P(hl, .02)
    face = np.vstack([H_, H_[-1] + dn * 3 * s, H_[0] + dn * 3 * s])
    m = cv2.subtract(m, _poly_mask(face))
    sx = 1. if (fx.P(np.array([(1., 0.)]), .02)[0] - fx.P(np.array([(-1., 0.)]), .02)[0])[0] > 0 else -1.
    xb = back * sx
    a0, a1 = fx.P(np.array([(-xb * .9, .30), (xb * .9, .02)]), .02)
    if a0[0] > a1[0]: a0, a1 = a1, a0
    u_ = (a1 - a0) / (np.hypot(*(a1 - a0)) + 1e-9)
    low = np.array([a0 - u_ * 4 * s, a1 + u_ * 4 * s, a1 + u_ * 4 * s + dn * 6 * s, a0 - u_ * 4 * s + dn * 6 * s])
    m = cv2.subtract(m, _poly_mask(low)); m = cv2.GaussianBlur(m, (0, 0), 2.)
    Pm = _contour(m)
    D = Cel(); locks = []
    if Pm is not None:
        D.fill(Pm, HAIR['dark']); D.clip(Pm); D.fill([Pm, Pm - ld * 26 * k], HAIR['mid'], evenodd=True); D.unclip()
    # ---- locks combed up from the hairline over the crown and back (far side first), converging behind the crown
    Hs = spl(H_, n=6); r = np.random.default_rng(seed + 5); nl = 14; caps = []
    roots = [Hs[int((i + .5) / nl * (len(Hs) - 1))] for i in range(nl)]
    roots.sort(key=lambda q: q[0] * back)
    for i, q0 in enumerate(roots):
        v = i / (nl - 1.)                                                      # 0 = far side, 1 = the back side
        crown = np.array([cx_ + back * hw * (-.15 + .55 * v), top_y - .14 * s + abs(v - .4) * .22 * s]) + r.normal(0, 4 * k, 2)
        c1 = q0 + up * .30 * s + bx * .06 * s
        c3 = np.array([cx_ + back * hw * (1.0 + .15 * v), cy_ - hh * (.42 - .2 * v)]) + gust(i, .6)
        c4 = np.array([cx_ + back * hw * (1.30 + .2 * v + .1 * r.random()), cy_ + hh * (.05 + .3 * v)]) + gust(i, 1.2)
        cen = spl(np.array([q0, c1, crown, c3, c4]), n=8)
        locks.append(cen); caps.append(_lock(D, cen, (.13 + .04 * r.random()) * s, ld, k, seed + 100 + i * 11, ink, lw * .8,
                                             prof=lambda u: np.interp(u, [0, .14, .5, .85, 1], [.12, 1., .95, .5, .03])))
    if Pm is not None: D.line(spl(H_, n=6), lw * .7, ink, taper=(.25, .25), seed=seed + 99, alpha=.8)
    # a lock from the temple down over the ear and the side of the beard to the shoulder (drawn over the beard: its own layer)
    F_ = Cel(); tb = H_[int(np.argmax(H_[:, 0] * back))] + up * .06 * s - bx * .04 * s
    t0_ = tb + up * .55 * s + bx * .12 * s
    cen = spl(np.array([t0_, tb + bx * .02 * s, tb + dn * .9 * s - bx * .02 * s, tb + dn * 1.9 * s + bx * .20 * s + gust(20, .4), tb + dn * 2.9 * s + bx * .5 * s + gust(30, .8)]), n=10)
    locks.append(cen); fq = _lock(F_, cen, .19 * s, ld, k, seed + 200, ink, lw * .8, prof=lambda u: np.interp(u, [0, .22, .7, 1], [.05, 1., .75, .03]), strands=4)
    outline(F_, fq, lw * .9, ink, seed=seed + 201, press=.35, tremor=.2)
    frontL = F_.layer()
    U = np.zeros((H, W), np.uint8) if Pm is None else _poly_mask(Pm)            # one ink line round the whole hair silhouette
    for Q in caps: U = np.maximum(U, _poly_mask(Q))
    Uc = _contour(cv2.GaussianBlur(U, (0, 0), 1.))
    if Uc is not None: outline(D, Uc, lw, ink, seed=seed + 98, press=.35, tremor=.2)
    capL = D.layer()
    # ---- the mane: locks from the back of the head falling past the shoulder, a dark mass behind them, tips lifted by the wind
    C = Cel()
    base = np.array([(cx_ - back * hw * .2, top_y + hh * .10), (cx_ + back * hw * .9, top_y + hh * .25), (cx_ + back * hw * 1.75, cy_ + hh * .9),
                     (cx_ + back * hw * 1.95, cy_ + hh * 1.85), (cx_ + back * hw * .9, cy_ + hh * 1.9), (cx_ + back * hw * .3, cy_ + hh * .9)]) + np.array([gust(50, .5)] * 6) * np.array([[0], [0], [1], [1.4], [1], [0]])
    C.fill(spl(base, True, n=8), HAIR['dark'])
    nl = 12; mq = []
    for i in range(nl):                                                       # outer (back) locks first
        v = 1 - i / (nl - 1.)
        root = np.array([cx_ + back * hw * (.1 + .85 * v), top_y + hh * (.15 + 1.1 * v ** 1.5)])
        tip = np.array([cx_ + back * (hw * (.75 + 1.35 * v) + r.uniform(-10, 10) * k), cy_ + hh * (1.35 + .6 * v + r.uniform(-.1, .15))]) + gust(60 + i, 1.4)
        mid = (root + tip) / 2 + bx * (hw * .35 * v + 10 * k * math.sin(t * 2 + i)) + gust(70 + i, .6)
        cen = spl(np.array([root, root * .6 + mid * .4 + bx * 8 * k, mid, tip]), n=8)
        locks.append(cen); mq.append(_lock(C, cen, (.36 + .08 * r.random()) * s / 2 * 1.0, ld, k, seed + 300 + i * 7, ink, lw * .8,
                                 prof=lambda u: np.sin(np.clip(u, .08, 1) * math.pi / 2) ** .3 * (1 - u) ** .8 * 1.15 + .04))
    U = _poly_mask(spl(base, True, n=8))
    for Q in mq: U = np.maximum(U, _poly_mask(Q))
    Uc = _contour(cv2.GaussianBlur(U, (0, 0), 1.))
    if Uc is not None: outline(C, Uc, lw, ink, seed=seed + 97, press=.35, tremor=.2)
    mane = C.layer()
    pts = np.vstack([Pm] + locks) if Pm is not None else np.vstack(locks)
    return mane, capL, pts, locks, frontL


def robe(d, s, yaw, pitch, roll, body_pose, light, seed=0):
    """a white robe from his left shoulder diagonally across the chest, gold trim and a round clasp on the shoulder -> RGBA"""
    bp = body_proj(d, yaw, pitch, roll, body_pose); k = s / 230.; L = KR.light_of(light)
    col = KR.lit(L, '#e8e4ec'); sh = col * KR.C3(L['shade']); ink = KR.C3(L['line']); gold = KR.lit(L, '#c8a050'); goldl = KR.lit(L, '#ffe090')
    P = bp.S([(2.35, -1.55), (1.6, -1.35), (.6, -1.9), (-.6, -2.9), (-1.7, -4.0), (-2.5, -5.0), (-2.5, -8.0), (2.5, -8.0), (2.5, -2.4)], .06, True, n=6)
    C = Cel(); C.fill(P, col); C.clip(P)
    kv = L['kv']; key2 = np.array([kv[0], -kv[1]]); key2 /= (np.hypot(*key2) + 1e-9)
    C.fill(P - key2 * .9 * s, sh, .9)
    for j in range(6):                                                         # folds running down from the shoulder
        a = bp.P([(1.9 - j * .35, -1.6 - j * .25)], .06)[0]; b = bp.P([(1.2 - j * .55, -6.5)], .06)[0]
        m = (a + b) / 2 + np.array([12 * k * (j % 2 * 2 - 1), 0])
        C.line(spl(np.array([a, m, b]), n=6), 3.0 * k, ink, taper=(.3, .5), press=.4, seed=seed + j, alpha=.7)
        C.line(spl(np.array([a, m, b]), n=6) + key2 * 6 * k, 2.0 * k, sh, taper=(.3, .5), seed=seed + 10 + j, alpha=.6)
    C.unclip()
    edge = bp.S([(2.35, -1.55), (1.6, -1.35), (.6, -1.9), (-.6, -2.9), (-1.7, -4.0), (-2.5, -5.0)], .07, n=6)
    C.line(edge, 14 * k, gold, taper=(.05, .05), press=.1, seed=seed + 20); C.line(edge + key2 * 3 * k, 4 * k, goldl, taper=(.1, .1), seed=seed + 21)
    outline(C, P, 4.4 * k, ink, seed=seed + 22)
    c = bp.P([(1.75, -1.55)], .12)[0]; a_ = np.linspace(0, 2 * math.pi, 20)[:-1]; R = .30 * s
    cl = np.c_[c[0] + R * np.cos(a_), c[1] + R * .85 * np.sin(a_)]
    C.fill(cl, gold); C.fill(np.c_[c[0] + R * .55 * np.cos(a_) + key2[0] * R * .25, c[1] + R * .5 * np.sin(a_) + key2[1] * R * .25], goldl, .85); outline(C, cl, 3.4 * k, ink, seed=seed + 23)
    return C.layer()


def crawl(f, d, s, amt=1., seed=0, collapse=None, hair_pts=None, locks=None):
    """lightning crawling along his locks of hair, over the beard and shoulders: short branching arcs, new ones every two frames.
    collapse (0..1) pulls the arcs into the eyes.  -> list of FX"""
    out = []; g = f // 2; r = np.random.default_rng(seed * 1000 + g)
    eyes = [d['pts']['eyeL'], d['pts']['eyeR']]
    ch = d['pts']['chin']; nk = d['pts'].get('neck', ch + [0, .6 * s])
    anchors = [ch + [x * s, y * s] for x, y in ((-.5, .1), (.5, .15), (-.3, .6), (.35, .7), (0, .9))]
    anchors += [nk + [x * s, y * s] for x, y in ((-2.3, .5), (-1.6, .25), (1.6, .25), (2.3, .5))]
    n = int(round((6 + 2 * amt) * (1 if collapse is None else 1 - .4 * collapse)))
    for i in range(n):
        if locks and i % 3 != 2:                                              # mostly along a lock
            L = locks[r.integers(len(locks))]; u0 = r.uniform(.05, .55); u1 = min(.98, u0 + r.uniform(.2, .4))
            a = L[int(u0 * (len(L) - 1))]; b = L[int(u1 * (len(L) - 1))]
        else:
            a = anchors[r.integers(len(anchors))]
            near = [q for q in anchors if .25 * s < np.hypot(*(q - a)) < 1.1 * s]
            b = near[r.integers(len(near))] if near else a + r.normal(0, .6 * s, 2)
        if collapse is not None and collapse > 0:
            e = eyes[i % 2]; b = b * (1 - collapse) + e * collapse; a = a * (1 - collapse * .6) + e * collapse * .6
        fxb = BO.storm(f, a, b, w=(8. + 4 * r.random()) * s / 230., seed=seed + g * 31 + i, t0=f - (f % 2), life=2, kids=4, jag=.30, n=8, amt=.30 * amt, rim='#9fb2ff')
        if fxb is not None: out.append(fxb)
    return out


def chest(d, s, yaw, pitch, roll, body_pose, light, seed=0):
    """pectoral and collarbone planes on the bare chest from the storm key (upper left): the lit upper pec plane, the shade band under
    the pec, collarbones with a lit ridge, the sternum and the deltoid split -> RGBA (under the robe)"""
    bp = body_proj(d, yaw, pitch, roll, body_pose); k = s / 230.; L = KR.light_of(light)
    sk = KR.lit(L, KR.mixc(KR.MAT['tan'], KR.MAT['ash'], .35)); sh = sk * KR.C3(L['shade']); ink = KR.C3(L['line'])
    lite = np.clip(sk * np.array(L['gain'], f32) * 1.06, 0, 1)
    C = Cel()
    for sg in (-1, 1):
        pec = bp.S([(sg * .12, -2.15), (sg * 1.0, -2.0), (sg * 1.85, -2.35), (sg * 2.0, -3.15), (sg * 1.25, -3.75), (sg * .15, -3.6)], .08, True, n=6)
        upl = bp.S([(sg * .2, -2.22), (sg * 1.0, -2.08), (sg * 1.78, -2.42), (sg * 1.55, -2.78), (sg * .95, -2.62), (sg * .25, -2.72)], .09, True, n=5)
        C.fill(upl, lite, .55)
        under = bp.S([(sg * .15, -3.55), (sg * 1.2, -3.72), (sg * 2.0, -3.15), (sg * 2.05, -3.55), (sg * 1.25, -4.15), (sg * .15, -3.95)], .07, True, n=5)
        C.fill(under, sh, .62)
        C.line(bp.S([(sg * 2.0, -3.1), (sg * 1.25, -3.75), (sg * .2, -3.6)], .08, n=6), 3.2 * k, ink, taper=(.3, .3), press=.4, seed=seed + 2 + sg, alpha=.85)
        cb = bp.S([(sg * .28, -1.78), (sg * .95, -1.62), (sg * 1.75, -1.52)], .09, n=6)
        C.line(cb + np.array([0, 4 * k]), 6 * k, sh, taper=(.2, .4), seed=seed + 5 + sg, alpha=.6)
        C.line(cb - np.array([0, 3 * k]), 3.5 * k, lite, taper=(.2, .4), seed=seed + 7 + sg, alpha=.8)
        C.line(cb, 2.6 * k, ink, taper=(.3, .4), press=.4, seed=seed + 9 + sg, alpha=.8)
        C.line(bp.S([(sg * 1.85, -1.75), (sg * 2.15, -2.4), (sg * 2.1, -3.0)], .06, n=6), 2.6 * k, ink, taper=(.3, .5), seed=seed + 11 + sg, alpha=.7)
    C.line(bp.S([(0, -2.1), (0, -2.9), (0, -3.7)], .09, n=6), 2.6 * k, ink, taper=(.3, .5), seed=seed + 13, alpha=.75)
    C.line(bp.S([(0, -3.9), (0, -4.6), (0, -5.4)], .08, n=6), 2.2 * k, ink, taper=(.3, .5), seed=seed + 14, alpha=.5)
    lay = C.layer()
    return lay * (d['layers'][d['names'].index('body')][..., 3:4] > .5)
