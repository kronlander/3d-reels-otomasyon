"""k14-k17: Kratos's whole upper body for the raid shots = kr.kratos (head, neck, torso, tattoo, goatee) + our own HEAVY, FULL-LENGTH arms: thick deltoid / upper arm with the elbow at the waist line, a swelling forearm,
leather bracer with gold trim, chains seared round the forearm, a big fist; optional Blade of Chaos in the fist with its chain.

kr.kratos draws straight arm tubes without hands; while we call it the tubes are swapped for a tiny hidden stub (hidden_arms()) so the
torso is its own and the arms are ours.  The arms follow the torso's 3-D pose (kr.kratos.BodyProj): the centre lines are 3-D points in
body units (1 = eye line to chin), projected, and the outlines are built around the projected line with designed widths.  The far arm is
drawn behind the torso, the near one(s) in front.  Cel: shade / mid / lit plane from the same key as the head, ink, the same rims.

    d = figure(cx, cy, s, yaw=.., pitch=.., ..., arms=dict(...), blades=None | dict(...), **kratos_kw)
    -> dict(layers, names, mask, pts, fx, bp, L, arm=[per-arm screen info: elbow, wrist, fist, blade polys ...])
"""
import math, contextlib
import numpy as np, cv2, cairo
from motor import W, H, hizli
from motor.paint import rgb, f32, smooth
from motor.ink import Cel, spl, resample
from motor.kit import outline
from motor.karakter import rim as _rim
from . import kratos as KR
from . import kratos_geo as G
from .oly_kratos import chain as _chain

INK = '#1b0d10'
GEAR = dict(leather='#4a2c22', leather_lit='#8a5a40', leather_dk='#24130f', gold='#a07a36', gold_lit='#f0c870', gold_dk='#5a3e18',
            chain='#3a3238', chain_lit='#d8c8c0', chain_hot='#ff8a3a', blade='#2a1210', blade_lit='#7a3a20', hot='#ff6a1a', core='#ffe0a0',
            grip='#3a2018', grip_lit='#7a4a30')


# ------------------------------------------------------------------ kr.kratos without its tube arms
def _stub(side, y1=-8.6, ny=44, nf=40):
    t = np.linspace(0, 1, 6)[:, None]; ph = np.linspace(-math.pi, math.pi, 8)[None]
    M = np.stack([side * .3 + .04 * np.sin(ph) + 0 * t, np.repeat(-3.0 - .2 * t, 8, 1), -.2 + .04 * np.cos(ph) + 0 * t], -1)
    return M, np.stack([np.sin(ph) + 0 * t, 0 * t + 0 * ph, np.cos(ph) + 0 * t], -1)


@contextlib.contextmanager
def hidden_arms():
    old = G.arm_mesh; G.arm_mesh = _stub
    try: yield
    finally: G.arm_mesh = old


# ------------------------------------------------------------------ palette (same maths as kr.kratos.draw)
def palette(light, skin):
    L = KR.light_of(light); sk = KR.mixc(KR.MAT['tan'], KR.MAT['ash'], skin)
    base = KR.lit(L, sk); sh = base * KR.C3(L['shade']); gain = np.array(L['gain'], f32)
    lit = np.clip(base * gain, 0, 1); deep = base * KR.C3(L['shade']) * KR.C3(L['shade']) * .95
    g = {k: KR.lit(L, v) for k, v in GEAR.items() if k not in ('hot', 'core', 'chain_hot')}
    g.update(hot=rgb(GEAR['hot']), core=rgb(GEAR['core']), chain_hot=rgb(GEAR['chain_hot']))
    return L, dict(skin=base, shade=sh, lit=lit, deep=deep, line=KR.C3(L['line']), **g)


def rims(lay, L, k, a=1., wide=24, hot=9, inplace=False):
    """kr.kratos' rim recipe (cool opposite edge, broad warm band, hot edge) on any of our layers"""
    Lc = L['kv']; ls2 = np.array([Lc[0], -Lc[1]]); n2 = np.hypot(*ls2); dx, dy = (-ls2 / n2) if n2 > 1e-3 else (0., 1.)
    amt = L['rim_amt'] * float(np.clip(1.25 - .5 * Lc[2], .4, 1.2))
    o = _rim(lay, -dx * 9 * k, 1.5 * k, L['cool'], L['cool_amt'] * .8 * a, 3. * k, None, inplace)
    o = _rim(o, dx * wide * k, dy * wide * k, L['rim2'], .62 * amt * a, 7 * k, None, True)
    return _rim(o, dx * hot * k, dy * hot * k, L['rim'], amt * a, .8, None, True)


# ------------------------------------------------------------------ geometry helpers
def ribbon(C, wo, wi, sgn):
    """outline around screen centre line C (n,2): widths wo (outer side, toward sgn * normal) and wi (inner side) in px"""
    T = np.gradient(C, axis=0); T /= np.hypot(*T.T)[:, None] + 1e-9; N = np.c_[-T[:, 1], T[:, 0]] * sgn
    return C + N * wo[:, None], C - N * wi[:, None], N


def prof(u, keys):
    k = np.asarray(keys, float); return np.interp(u, k[:, 0], k[:, 1])


UP_O = [(0, .58), (.10, .76), (.24, .74), (.36, .62), (.58, .66), (.82, .56), (1., .47)]       # deltoid bulge, insertion dip, triceps
UP_I = [(0, .40), (.22, .52), (.50, .60), (.78, .52), (1., .44)]                                # biceps toward the body
FO_O = [(0, .50), (.14, .64), (.40, .58), (.72, .46), (1., .40)]                                # brachioradialis swell, then the wrist
FO_I = [(0, .46), (.20, .56), (.50, .50), (.80, .42), (1., .38)]

ARM = dict(sh=(2.02, -2.02, -.42), el=(2.52, -4.70, -.30), wr=(2.70, -6.95, -.02), spread=0., fwd=0., bend=0.)


def arm_pts(sg, a):
    """3-D joints (body units) of one arm; a = ARM overrides: spread (outward swing, units at the wrist), fwd (wrist forward), bend"""
    sh = np.array(a['sh']) * [sg, 1, 1]; el = np.array(a['el']) * [sg, 1, 1]; wr = np.array(a['wr']) * [sg, 1, 1]
    el = el + np.array([sg * a['spread'] * .45, 0, a['fwd'] * .2]); wr = wr + np.array([sg * a['spread'], a['bend'] * .6, a['fwd'] + a['bend']])
    d = wr - el; fs = wr + d / np.linalg.norm(d) * .52
    return sh, el, wr, fs


def _cel(Cv, P, pal, key2, lit_w, sh_w, s, seed, lw, base=None, lit=None, shade=None, deep=(), lines=(), closed=True, ink=True):
    """flat mid colour, a hard shadow strip on the far side from the key, a lit strip on the key side, deep crevices, ink"""
    P = np.asarray(P, float); base = pal['skin'] if base is None else base; lit = pal['lit'] if lit is None else lit; shade = pal['shade'] if shade is None else shade
    Cv.clip(P); Cv.fill(P, base)
    if sh_w > 0: Cv.fill([P, P + key2 * sh_w * s], shade, evenodd=True)                     # P minus P moved toward the key = far strip
    if lit_w > 0:
        Cv.ctx.save(); Cv._path(P + key2 * (sh_w * s)); Cv.ctx.clip()
        Cv.fill([P, P - key2 * lit_w * s], lit, evenodd=True); Cv.ctx.restore()
    for q in deep: Cv.fill(q, pal['deep'])
    for ln, wt in lines: Cv.line(ln, lw * wt, INK, taper=(.3, .55), press=.45, seed=seed + 7, tremor=.25)
    Cv.unclip()
    if ink: outline(Cv, P, lw * 1.25, INK, seed=seed, press=.35, tremor=.22, closed=closed)


# ------------------------------------------------------------------ one arm
def draw_arm(Cv, bp, sg, a, pal, key2, s_unit, k, seed, fist_scale=1., blade=None, f=0, bracer=True):
    """draw one arm into Cel Cv.  bp: kr.kratos.BodyProj.  returns screen info"""
    sh, el, wr, fs = arm_pts(sg, a)
    P3 = bp.P3; lw = max(1.3, 4.6 * k)
    def unit_px(p):
        q = P3(np.array([p, p + [0, .1, 0]])); return float(np.hypot(*(q[1] - q[0]))) / .1
    us, ue, uw = unit_px(sh), unit_px(el), unit_px(wr)
    out_dir = lambda p: P3(np.array([p, p + [sg * .1, 0, 0]]))
    def side_sign(C, p):
        q = out_dir(p); o = q[1] - q[0]; T = C[-1] - C[0]; n = np.array([-T[1], T[0]]); return 1. if np.dot(n, o) > 0 else -1.
    # ---- upper arm: shoulder -> elbow, a little curve (deltoid forward)
    cu = np.array([sh, sh * .5 + el * .5 + [sg * .06, 0, .10], el]); Cu = spl(P3(cu), n=14); n = len(Cu); u = np.linspace(0, 1, n)
    sgn = side_sign(Cu, sh); su = np.interp(u, [0, 1], [us, ue])
    Lo, Li, Nu = ribbon(Cu, prof(u, UP_O) * su, prof(u, UP_I) * su, sgn)
    top = P3(np.array([sh + [-sg * .55, .22, .05], sh + [0, .45, .05], sh + [sg * .40, .30, 0]]))
    UP = np.vstack([Li[::-1][-1:], spl(np.vstack([Li[0], top, Lo[0]]), n=6)[1:-1], Lo, Li[::-1]])
    UP = spl(UP[::2], True, n=3)
    # deltoid separation and biceps line, a crevice under the deltoid on the shadow side
    dl = Cu[int(n * .36)] + Nu[int(n * .36)] * prof(.36, UP_O) * su[int(n * .36)] * .95
    dline = spl(np.vstack([Cu[1] + Nu[1] * su[1] * .1, Cu[int(n * .22)] + Nu[int(n * .22)] * su[1] * .45, dl]), n=8)
    bline = spl(np.vstack([Cu[int(n * .45)] - Nu[int(n * .45)] * su[0] * .25, Cu[int(n * .70)] - Nu[int(n * .70)] * su[0] * .30, Cu[int(n * .90)] - Nu[int(n * .9)] * su[0] * .12]), n=8)
    _cel(Cv, UP, pal, key2, .30, .42, ue, seed + 10, lw, lines=[(dline, .85), (bline, .7)])
    # ---- forearm: elbow -> wrist
    cf = np.array([el + [0, .05, 0], el * .5 + wr * .5 + [sg * .05, 0, .04], wr]); Cf = spl(P3(cf), n=14); n2 = len(Cf); v = np.linspace(0, 1, n2)
    sgf = side_sign(Cf, el); sf = np.interp(v, [0, 1], [ue, uw])
    Fo, Fi, Nf = ribbon(Cf, prof(v, FO_O) * sf, prof(v, FO_I) * sf, sgf)
    ec = spl(np.vstack([Fi[0], Cf[0] - (Cf[3] - Cf[0]) * .9, Fo[0]]), n=6)                          # rounded elbow end
    FA = np.vstack([ec, Fo[1:], Fi[::-1][:-1]])
    FA = spl(FA[::2], True, n=3)
    mline = spl(np.vstack([Cf[int(n2 * .10)] + Nf[int(n2 * .1)] * sf[0] * .30, Cf[int(n2 * .34)] + Nf[int(n2 * .34)] * sf[0] * .22, Cf[int(n2 * .55)] + Nf[int(n2 * .55)] * sf[0] * .05]), n=8)
    _cel(Cv, FA, pal, key2, .26, .40, uw, seed + 20, lw, lines=[(mline, .8)])
    Cv.line(spl(np.vstack([Fi[1] * .7 + Fo[1] * .3, Cf[1] - (Cf[3] - Cf[0]) * .2, Fi[2] * .4 + Fo[2] * .6]), n=6), lw * .9, INK, taper=(.3, .4), seed=seed + 23)   # elbow crease
    info = dict(sg=sg, el=Cf[0], wr=Cf[-1], up=UP, fa=FA, sgn=sgf, dirf=(Cf[-1] - Cf[-4]) / (np.hypot(*(Cf[-1] - Cf[-4])) + 1e-9), uw=uw)
    # ---- bracer + seared chain wraps
    if bracer:
        i0, i1 = int(n2 * .52), int(n2 * .94)
        BR = np.vstack([Fo[i0:i1 + 1] + Nf[i0:i1 + 1] * uw * .05, (Fi[i0:i1 + 1] - Nf[i0:i1 + 1] * uw * .05)[::-1]])
        _cel(Cv, BR, pal, key2, .12, .30, uw, seed + 30, lw * .9, base=pal['leather'], lit=pal['leather_lit'], shade=pal['leather_dk'])
        for j, ii in enumerate((i0 + 1, i1 - 1)):
            q = np.vstack([Fo[ii] + Nf[ii] * uw * .07, Cf[ii] + (Cf[min(ii + 1, n2 - 1)] - Cf[ii]) * .0 + Nf[ii] * uw * .0 - (Cf[ii + 1] - Cf[ii]) * .6, Fi[ii] - Nf[ii] * uw * .07])
            Cv.line(spl(q, n=6), max(1.4, .09 * uw), pal['gold'], taper=(.05, .05), press=.1, seed=seed + 33 + j)
            Cv.line(spl(q, n=6) - [0, max(.6, .02 * uw)], max(.7, .035 * uw), pal['gold_lit'], taper=(.2, .2), press=.1, seed=seed + 35 + j, alpha=.8)
        # chain coiled round the forearm above the bracer (front halves of the loops)
        for j in range(3):
            ii = int(n2 * (.26 + .09 * j)); jj = min(n2 - 1, ii + 2)
            a_ = Fo[ii] + Nf[ii] * uw * .04; b_ = Fi[jj] - Nf[jj] * uw * .04; m_ = (a_ + b_) / 2 + (Cf[min(n2 - 1, ii + 3)] - Cf[ii]) * .8
            _chain(Cv, spl(np.vstack([a_, m_, b_]), n=8), uw, link=.13, lw=max(.9, 1.1 * k * 1.4), pal=dict(chain=pal['chain'], chain_lit=pal['chain_lit']))
    # ---- fist: seen from the thumb side, palm toward the thigh; the thumb lies across the curled index finger, knuckles outward
    fc = P3(fs[None])[0]; d = info['dirf']; nn = np.array([-d[1], d[0]]); nn = nn if np.dot(nn, out_dir(fs)[1] - out_dir(fs)[0]) > 0 else -nn
    R = .56 * uw * fist_scale
    loc = lambda q: fc + d * q[1] * R + nn * q[0] * R                                                  # (across: + outward, along: + down) in fist radii
    FI = spl(np.array([loc(q) for q in [(-.74, -1.02), (-.90, -.40), (-.98, .30), (-.84, .80), (-.42, 1.06), (.12, 1.10), (.52, .98), (.84, .70),
                                         (.97, .36), (.93, .02), (1.0, -.30), (.86, -.70), (.74, -1.02)]]), True, n=5)
    thumb = [spl(np.array([loc(q) for q in [(-.92, -.52), (-.55, -.20), (-.10, .10), (.30, .22)]]), n=8),
             spl(np.array([loc(q) for q in [(-.97, .05), (-.55, .38), (-.05, .46), (.30, .36)]]), n=8)]
    nail = spl(np.array([loc(q) for q in [(.08, .14), (.30, .16), (.36, .30), (.12, .34)]]), True, n=4)
    curl = [spl(np.array([loc(q) for q in [(-.86, .62), (-.30, .78), (.30, .74), (.80, .52)]]), n=8),
            spl(np.array([loc(q) for q in [(-.40, 1.0), (.05, .93), (.50, .86)]]), n=6)]
    knk = [spl(np.array([loc(q) for q in [(.98, -.30 + .36 * j), (.80, -.18 + .36 * j), (.70, -.30 + .36 * j)]]), n=5) for j in range(3)]
    info['fist'] = FI; info['fc'] = fc; info['fd'] = d; info['fn'] = nn; info['R'] = R; info['pommel'] = loc((-.30, -.62))
    _cel(Cv, FI, pal, key2, .14, .30, uw, seed + 40, lw, lines=[(thumb[0], 1.), (thumb[1], .8)] + [(q, .8) for q in curl] + [(q, .7) for q in knk])
    Cv.fill(nail, pal['shade'], .25); Cv.line(nail[:3], lw * .55, INK, taper=(.2, .4), seed=seed + 48, alpha=.6)
    return info


# ------------------------------------------------------------------ the Blade of Chaos (hanging from the fist, edge outward)
def blade_local():
    """the Blade of Chaos in its own units: a along the blade (0 = guard, 1 = tip; the hilt at a < 0), b across (+ = cutting edge).
    A broad curved blade, its edge swelling toward the tip, a barbed hook on the back near the tip, a crescent guard, a wrapped grip,
    a pommel ring for the chain."""
    t = np.linspace(0, 2 * math.pi, 14, endpoint=False)
    edge = np.array([(.05, .05), (.20, .11), (.40, .17), (.60, .22), (.78, .23), (.90, .17), (.98, .08), (1.03, -.01)])
    back = np.array([(1.03, -.01), (.95, -.03), (.88, -.04), (.84, -.17), (.78, -.07), (.62, -.06), (.40, -.06), (.20, -.06), (.05, -.05)])
    return dict(edge=edge, spine=back, blade=np.vstack([edge, back[1:]]),
                hook=np.array([(.88, -.04), (.84, -.17), (.78, -.07)]),
                fuller=np.array([(.10, .01), (.35, .04), (.62, .07), (.80, .07)]),
                guard=np.array([(-.02, -.12), (.03, -.14), (.06, -.05), (.06, .06), (.05, .17), (-.01, .14), (.015, .05), (.015, -.05)]),
                grip=np.array([(-.19, -.033), (-.01, -.033), (-.01, .033), (-.19, .033)]),
                wraps=np.array([(-.15, 0.), (-.11, 0.), (-.07, 0.), (-.03, 0.)]),
                pommel=np.c_[-.225 + .042 * np.cos(t), .042 * np.sin(t)], hole=np.c_[-.225 + .018 * np.cos(t), .018 * np.sin(t)],
                tip=np.array([(1.03, -.01)]), g0=np.array([(0., 0.)]))


def blade_geo(info, ang=.55, length=2.5, f=0):
    """screen polygons of the blade held in this fist (edge outward), swung out by ang (radians) from the forearm line.
    -> dict of polygons + bd/bn (blade direction / toward the edge on screen), L (px), g0 (guard), tip"""
    d = info['fd']; nn = info['fn']; R = info['R']; uw = info['uw']
    c, s_ = math.cos(ang), math.sin(ang); out = nn
    bd = d * c + out * s_
    bn = np.array([-bd[1], bd[0]]); bn = bn if np.dot(bn, out) > 0 else -bn
    g0 = info['fc'] + d * R * .80; L = length * uw
    m = lambda q: g0 + np.outer(q[:, 0], bd) * L + np.outer(q[:, 1], bn) * L
    g = {k_: m(v) for k_, v in blade_local().items()}
    g['edge'] = spl(g['edge'], n=6); g['spine'] = spl(g['spine'], corners=(3,), n=5); g['blade'] = np.vstack([g['edge'], g['spine'][1:]])
    g.update(bd=bd, bn=bn, L=L, g0=g['g0'][0], tip=g['tip'][0])
    return g


def draw_blade(Cv, g, pal, k, seed, heat=1., hilt=True, body=None):
    """dark steel heating to orange from the spine to a white-hot edge; gold crescent guard, wrapped grip, pommel ring; ink.
    hilt=False: the blade body only (to lay it again over its own flames); body: heat of the flat (default = heat), lower keeps
    the steel dark between the glowing edges"""
    lw = max(1.2, 3.4 * k); L = g['L']; h = float(np.clip(heat, 0, 1)); bd, bn = g['bd'], g['bn']
    hb = h if body is None else float(np.clip(body, 0, 1))
    # hilt: pommel ring, grip with wraps (behind the guard)
    if hilt:
        Cv.fill(g['pommel'], pal['gold']); Cv.fill(g['hole'], INK); outline(Cv, g['pommel'], lw * .7, INK, seed + 1)
        Cv.fill(g['grip'], pal['grip']); outline(Cv, g['grip'], lw * .7, INK, seed + 2)
        for w_ in g['wraps']:
            Cv.line(np.array([w_ - bn * L * .035 - bd * L * .012, w_ + bn * L * .035 + bd * L * .012]), lw * .6, INK, taper=(0, 0), seed=seed + 3, alpha=.7)
    # blade body: gradient across, the edge hotter
    BL = g['blade']; sp_c = g['spine'].mean(0); ed_c = g['edge'].mean(0)
    cold_s, cold_e = rgb('#2c2428'), rgb('#5a4440'); hot_s, hot_e = rgb('#4a140c'), rgb('#ff6a18')
    cs = cold_s * (1 - hb) + hot_s * hb; ce = cold_e * (1 - hb) + hot_e * hb
    Cv.grad(BL, sp_c, ed_c, [(0, cs, 1.), (.55, cs * .5 + ce * .5, 1.), (1, ce, 1.)])
    Cv.clip(BL)
    Cv.line(g['fuller'], max(1., L * .022), np.clip(cs * .6, 0, 1), taper=(.3, .4), seed=seed + 4, alpha=.9)               # the groove
    Cv.line(g['fuller'] + bn * L * .018, max(1., L * .010), np.clip(ce * 1.2, 0, 1), taper=(.3, .4), seed=seed + 5, alpha=.6)
    e = g['edge']
    Cv.line(e - bn * L * .02, L * .07, np.clip(rgb('#ff7a20') * (.25 + .75 * h) + rgb('#6a5048') * (1 - h), 0, 1), taper=(.2, .1), press=.2, seed=seed + 6)
    Cv.line(e - bn * L * .008, L * .028, np.clip(rgb('#ffe08a') * h + rgb('#a89088') * (1 - h), 0, 1), taper=(.3, .2), seed=seed + 7, alpha=.5 + .5 * h)
    Cv.line(g['spine'][2:-1] + bn * L * .015, L * .018, np.clip(rgb('#ff8a30') * h + rgb('#7a6a66') * (1 - h), 0, 1), taper=(.3, .3), seed=seed + 8, alpha=.6)
    Cv.unclip(); outline(Cv, BL, lw, INK, seed + 9, press=.3)
    Cv.line(g['hook'], lw * .8, INK, taper=(.2, .3), seed=seed + 10)
    if not hilt: return
    # the guard last (over the blade root)
    G_ = spl(g['guard'], True, corners=(0, 4), n=4)
    Cv.fill(G_, pal['gold']); Cv.fill(G_ - bd * L * .012, pal['gold_lit'], .5); outline(Cv, G_, lw * .8, INK, seed + 11)


# ------------------------------------------------------------------ belt and the red-brown skirt (on the torso surface)
def belt_skirt(Cv, bp, pal, k, seed, f=0, y0=-5.55):
    """leather belt with gold plates at y0, the pteruges skirt below it (strips with gold hems), on the torso's front surface"""
    lw = max(1.2, 4.0 * k); t = (f // 2) * 2 / 24.
    def band(ya, yb, xa=-1.75, xb=1.75, dz=.06, n=14):
        xs = np.linspace(xa, xb, n); up = bp.P(np.c_[xs, np.full(n, ya)], dz); lo = bp.P(np.c_[xs, np.full(n, yb)], dz); return np.vstack([up, lo[::-1]])
    # skirt: five broad panels of dark red-brown cloth, folds, a gold hem; the side panels first
    cloth, cl_lit, cl_dk = KR.lit(pal['_L'], '#6a2018'), KR.lit(pal['_L'], '#a8442e'), KR.lit(pal['_L'], '#2e0e0a')
    xs = np.array([-1.86, -1.12, -.38, .38, 1.12, 1.86])
    for j in np.argsort(-np.abs((xs[:-1] + xs[1:]) / 2)):
        xa, xb = xs[j] - .05, xs[j + 1] + .05; xm = (xa + xb) / 2; fl = 1 + .07 * abs(xm); sw = .025 * math.sin(t * 1.7 + j)
        yb = -9.4 + .25 * math.sin(j * 2.1)
        P = np.vstack([bp.P(np.c_[[xa, xb], [y0 - .30, y0 - .30]], .08), bp.P(np.c_[[xb * fl + sw, xm * fl + sw + .05, xa * fl + sw], [yb, yb - .12, yb]], .16)])
        Cv.fill(P, cloth); Cv.clip(P)
        side = bp.P(np.array([[xb, -7.]]), .1)[0] - bp.P(np.array([[xa, -7.]]), .1)[0]
        Cv.fill(P + side * .58, cl_dk, .85)
        x_ = xa + (xb - xa) * .55; Cv.line(bp.P(np.c_[[x_, x_ * fl + .03, x_ * fl], [y0 - .6, -7.4, yb + .3]], .12), lw * .7, INK, taper=(.3, .5), seed=seed + 50 + j * 3, alpha=.5)
        hem = bp.P(np.c_[np.linspace(xa * fl, xb * fl, 6) + sw, np.full(6, yb + .22)], .16)
        Cv.line(hem, max(1.2, .07 * pal['_s']), pal['gold'], taper=(.05, .05), press=.1, seed=seed + 70 + j)
        Cv.unclip(); outline(Cv, P, lw * .9, INK, seed + j, press=.3)
    # belt: leather band, gold rim lines, three gold plates
    B = band(y0, y0 - .42, -1.70, 1.70, .10)
    Cv.fill(B, pal['leather']); Cv.clip(B); Cv.fill(band(y0 - .26, y0 - .5, -1.8, 1.8, .10), pal['leather_dk']); Cv.unclip(); outline(Cv, B, lw, INK, seed + 20)
    for yy in (y0 - .05, y0 - .37):
        Cv.line(bp.P(np.c_[np.linspace(-1.68, 1.68, 12), np.full(12, yy)], .11), max(1.2, .05 * pal['_s']), pal['gold'], taper=(.05, .05), press=.1, seed=seed + 30 + int(yy * 10))
    for q in (-1.05, 0., 1.05):
        G_ = bp.P(np.array([(q - .20, y0 - .02), (q + .20, y0 - .02), (q + .20, y0 - .40), (q - .20, y0 - .40)]), .13)
        Cv.fill(G_, pal['gold']); Cv.fill(G_ + (G_[2] - G_[1]) * .45, pal['gold_dk'], .7); Cv.fill(G_ * .7 + G_.mean(0) * .3, pal['gold_lit'], .5); outline(Cv, G_, lw * .8, INK, seed + 40 + int(q * 10))



# ------------------------------------------------------------------ kneeling legs (tall kneel: thighs straight down, knees on the floor)
TH_O = [(0, 1.10), (.35, 1.06), (.75, .90), (1., .84)]
TH_I = [(0, .92), (.45, .88), (.80, .76), (1., .74)]


def kneel_legs(Cv, bp, pal, key2, k, seed, spread=0., floor_y=-10.95):
    """both thighs from under the skirt to the knees resting on the floor (floor_y in body units), far one first"""
    P3 = bp.P3; lw = max(1.3, 4.6 * k); out = []
    def unit_px(p):
        q = P3(np.array([p, p + [0, .1, 0]])); return float(np.hypot(*(q[1] - q[0]))) / .1
    order = sorted((-1, 1), key=lambda sg: float(bp.cam(np.array([[sg * 1.1, -9., .5]]))[0, 2]))
    for sg in order:
        hip = np.array([sg * .80, -6.4, .15]); kn = np.array([sg * (1.0 + spread), floor_y + .80, .60])
        uk = unit_px(kn); uh = unit_px(hip)
        cl = np.array([hip, hip * .5 + kn * .5 + [sg * .06, 0, .18], kn]); Cc = spl(P3(cl), n=14); n = len(Cc); u = np.linspace(0, 1, n)
        T = Cc[-1] - Cc[0]; nrm = np.array([-T[1], T[0]]); o = P3(np.array([kn, kn + [sg * .1, 0, 0]])); sgn = 1. if np.dot(nrm, o[1] - o[0]) > 0 else -1.
        su = np.interp(u, [0, 1], [uh, uk])
        Lo, Li, Nu = ribbon(Cc, prof(u, TH_O) * su, prof(u, TH_I) * su, sgn)
        kc = P3(np.array([kn + [0, -.42, .30]]))[0]; dn = (Cc[-1] - Cc[-3]); dn = dn / (np.hypot(*dn) + 1e-9)
        cap = spl(np.vstack([Lo[-1], Lo[-1] + dn * uk * .40, kc + dn * uk * .52 + Nu[-1] * uk * .45, kc + dn * uk * .62, kc + dn * uk * .52 - Nu[-1] * uk * .45, Li[-1] + dn * uk * .40, Li[-1]]), n=5)
        TH = np.vstack([Lo, cap[1:-1], Li[::-1]])
        quad = spl(np.vstack([Cc[int(n * .25)] + Nu[int(n * .25)] * su[0] * .35, Cc[int(n * .60)] + Nu[int(n * .6)] * su[0] * .20, Cc[int(n * .86)] - Nu[int(n * .86)] * su[0] * .05]), n=8)
        pat = spl(np.vstack([kc - Nu[-1] * uk * .26 - dn * uk * .05, kc + dn * uk * .22, kc + Nu[-1] * uk * .26 - dn * uk * .05]), n=8)
        _cel(Cv, TH, pal, key2, .28, .40, uk, seed + 10 + sg, lw, lines=[(quad, .7)])
        Cv.clip(TH)                                                                      # inner shadow plane down the thigh, the kneecap
        inner = np.vstack([Li[:int(n * .9)], (Li - Nu * su[:, None] * .38)[:int(n * .9)][::-1]])
        Cv.fill(spl(inner[::2], True, n=3), pal['shade'], .55)
        a_ = np.linspace(0, 2 * math.pi, 16); kcap = kc + dn * uk * .16
        cap_o = kcap + np.outer(np.cos(a_), Nu[-1] * uk * .36) + np.outer(np.sin(a_), dn * uk * .30)
        Cv.fill(cap_o, pal['lit'], .55); Cv.fill(cap_o + dn * uk * .12, pal['shade'], .35)
        Cv.unclip()
        Cv.line(kcap + np.outer(np.cos(a_[1:8]), Nu[-1] * uk * .36) + np.outer(np.sin(a_[1:8]), dn * uk * .30), lw * .8, INK, taper=(.3, .3), seed=seed + 30 + sg, alpha=.7)
        Cv.line(pat, lw * .7, INK, taper=(.3, .4), seed=seed + 33 + sg, alpha=.6)
        out.append(dict(knee=kc + dn * uk * .62, u=uk, poly=TH))
    return out

# ------------------------------------------------------------------ the whole figure
def figure(cx, cy, s, yaw=0., pitch=0., roll=0., f=0, skin=1., light='fire', arms=None, arm_l=None, arm_r=None, blades=None, seed=3,
           body_pose=None, arms_order='behind', skirt=True, fist_scale=1., legs=None, cut=None, arms_front=None, blades_over=False, **kw):
    """kr.kratos head/torso + our arms.  arm_l / arm_r = ARM overrides for his left (+x) / right (-x) arm.
    blades = None or dict(ang=(right, left), length=, heat=) -> blades in both fists.
    arms_order: 'behind' (both arms behind the torso layer: clean shoulders for front views) | 'auto' (the far one behind, the near in front)"""
    with hidden_arms():
        d = KR.draw(cx, cy, s, yaw, pitch, roll, f=f, skin=skin, light=light, body='bust', seed=seed, body_pose=body_pose, **kw)
    by, bpi, br = body_pose if body_pose is not None else (.45 * yaw, .25 * pitch, .5 * roll)
    bp = KR.BodyProj(d['fx'], by, bpi, br); k = d['fx'].k * kw.get('lw', 1.)
    L, pal = palette(light, skin); pal['_L'] = L; pal['_s'] = s
    Lc = L['kv']; key2 = np.array([Lc[0], -Lc[1]]); key2 = key2 / (np.hypot(*key2) + 1e-9)
    infos = []; back = Cel(); front = Cel(); bld = Cel(); sk = Cel()
    torso_z = float(bp.cam(np.array([[0., -3.5, 0.]]))[0, 2])
    order = []
    for sg, ov in ((-1, arm_r), (1, arm_l)):
        a = dict(ARM); a.update(arms or {}); a.update(ov or {})
        z = float(bp.cam(np.array([arm_pts(sg, a)[1]]))[0, 2]); order.append((z, sg, a))
    order.sort()
    for i_, (z, sg, a) in enumerate(order):
        behind = arms_order == 'behind' or (arms_order == 'auto' and i_ == 0 and z < torso_z - .3)
        if arms_front is not None: behind = sg not in arms_front
        Cv = back if behind else front
        info = draw_arm(Cv, bp, sg, a, pal, key2, s, k, seed * 10 + (sg + 1) * 50, fist_scale=fist_scale, f=f); info['behind'] = behind
        if blades is not None:
            j = 0 if sg < 0 else 1; ang = blades.get('ang', (.55, .55))[j]
            g = blade_geo(info, ang, blades.get('length', 2.5), f); info['blade'] = g
            draw_blade(bld, g, pal, k, seed + 90 + j, blades.get('heat', 1.))
        infos.append(info)
    if skirt: belt_skirt(sk, bp, pal, k, seed + 300, f)
    lay_b = rims(back.layer(), L, k, .8, inplace=True); lay_f = rims(front.layer(), L, k, .9, inplace=True); lay_x = bld.layer(); lay_s = rims(sk.layer(), L, k, .6, inplace=True)
    names = list(d['names']); layers = list(d['layers']); i = names.index('body')
    if cut is not None:                                                                  # the bust tube ends under the skirt
        yc = float(bp.P(np.array([[0., cut]]))[0, 1]); yy = np.arange(H, dtype=f32)[:, None, None]
        layers[i] = layers[i] * np.clip((yc - yy) / 6. + .5, 0, 1)
    knees = None; lay_l = np.zeros((H, W, 4), f32)
    if legs == 'kneel':
        lg = Cel(); knees = kneel_legs(lg, bp, pal, key2, k, seed + 500); lay_l = rims(lg.layer(), L, k, .7, inplace=True)
    if blades_over:                                                                      # raised blades: over the torso, under the fist
        layers = layers[:i] + [lay_b] + layers[i:i + 1] + [lay_l, lay_s, lay_x, lay_f] + layers[i + 1:]
        names = names[:i] + ['arm_back'] + names[i:i + 1] + ['legs', 'skirt', 'blades', 'arm_front'] + names[i + 1:]
    else:
        layers = layers[:i] + [lay_x, lay_b] + layers[i:i + 1] + [lay_l, lay_s, lay_f] + layers[i + 1:]
        names = names[:i] + ['blades', 'arm_back'] + names[i:i + 1] + ['legs', 'skirt', 'arm_front'] + names[i + 1:]
    mask = np.zeros((H, W), f32)
    for l_ in layers: mask = hizli.enbuyuk(mask, l_)
    return dict(layers=layers, names=names, mask=mask, pts=d['pts'], fx=d['fx'], bp=bp, L=L, pal=pal, arms=infos, head=d['head'], k=k, knees=knees)


def put(img, d, op=1.):
    for l_ in d['layers']: img = hizli.ustune(img, l_, op)
    return img


def bbox(m, pad=0):
    """(y0, y1, x0, x1) of m > 0 (grown by pad), None if empty"""
    r = np.flatnonzero(m.any(1)); c = np.flatnonzero(m.any(0))
    if not len(r): return None
    return max(0, r[0] - pad), min(m.shape[0], r[-1] + 1 + pad), max(0, c[0] - pad), min(m.shape[1], c[-1] + 1 + pad)


def flat(d, skip=()):
    """all layers (but skip) flattened into one premultiplied RGBA; works inside the figure's bounding box"""
    o = np.zeros((H, W, 4), f32); b = bbox(d['mask'] > 0)
    if b is None: return o
    y0, y1, x0, x1 = b; sub = o[y0:y1, x0:x1]
    for l_, n_ in zip(d['layers'], d['names']):
        if n_ not in skip: hizli.kat4(sub, l_[y0:y1, x0:x1], True)
    return o


# ------------------------------------------------------------------ k14: the eyes turn (kr.kratos' eye materials, swapped only for one draw)
from contextlib import contextmanager


@contextmanager
def red_eyes(amt):
    """while drawing: irises blood-red and glowing, whites bloodshot (amt 0..1).  kr.kratos.MAT is restored afterwards."""
    keep = {k_: KR.MAT[k_] for k_ in ('iris', 'iris_dk', 'white', 'pupil')}
    a = float(np.clip(amt, 0, 1))
    try:
        if a > 0:
            KR.MAT['iris'] = KR.mixc(keep['iris'], '#ff3012', a); KR.MAT['iris_dk'] = KR.mixc(keep['iris_dk'], '#6a0606', a)
            KR.MAT['white'] = KR.mixc(keep['white'], '#d8806a', a * .75); KR.MAT['pupil'] = KR.mixc(keep['pupil'], '#2a0202', a)
        yield
    finally:
        KR.MAT.update(keep)
