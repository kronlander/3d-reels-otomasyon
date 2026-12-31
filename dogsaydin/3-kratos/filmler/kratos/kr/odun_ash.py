"""k22 helper: the ash of the pyre falling into the palm again.  A copy of kr/el_ash.py (k5's ash) changed
for the pyre: the flakes come drifting in from the fire on the right (not straight down from the sky), more of them still glow,
and every tone is lit by the fire (warm on the side that faces it, cold blue in the shade) instead of the white winter sun.
Same heap, same lumps, same grain, so the palm reads as k5's palm again.
Drawn in SCREEN px every frame from the palm frame pf = dict(o, ex, ey, en: screen vectors per hand unit; ax, ay, n: 3-D axes),
so the lines stay crisp under the camera push.  All randomness comes from schedule() (fixed seed) and the frame number."""
import numpy as np, math, cv2
from motor import W, H, hizli
from motor.paint import rgb, f32, smooth
from motor.ink import Cel
from motor.fx_air import ASHF, _tumble
from motor.comp import blur

R0, H0 = .30, .120                     # heap radius / height, hand units: a low mound over the centre of the palm
VIEW = np.array([0., 0., 1.])
ASH = dict(top='#e2b896', lit='#b8988c', mid='#857c8c', sh='#5a6080', deep='#3c4262', rim='#ffb46e', ink='#22182a', white='#f0d8c4', coal='#1c1418')


def _tex():
    """grain textures fixed on the palm (u, v): fine, medium, large; 0..1"""
    r = np.random.default_rng(404); n = 512; out = []
    for sg in (.6, 3., 11.):
        a = cv2.GaussianBlur(r.standard_normal((n, n)).astype(f32), (0, 0), sg); a = (a - a.min()) / (a.max() - a.min() + 1e-6)
        a = np.clip((a - .5) * (2.6 if sg > 1 else 1.4) + .5, 0, 1); out.append(a.astype(f32))
    return out


TEX = _tex(); TEXS = 2 * .23 * 2.2                   # texture covers u, v in [-TEXS/2, TEXS/2] (fixed: the grain keeps its size as the heap grows)


def _sample(T, u, v):
    mx = ((u / TEXS + .5) * 511).astype(f32); my = ((v / TEXS + .5) * 511).astype(f32)
    return cv2.remap(T, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)


def schedule(av, kul, end, seed=5):
    """the flakes, deterministic: land frame, fall length, landing spot (u, v hand units in the palm), drift, size px, ember"""
    r = np.random.default_rng(seed); F = []
    first = [av + 12., av + 14.5, av + 16.5, av + 18.5]
    main = list(np.sort(r.uniform(av + 19.5, kul + 3., 22)))
    late = [kul + 6., kul + 10., end - 1., end + 4.]
    for k, L in enumerate(first + main + late):
        a = r.uniform(0, 2 * math.pi); rad = .22 * math.sqrt(r.uniform(.02, 1))
        F.append(dict(k=k, land=L, dur=r.uniform(13, 18), u=rad * math.cos(a), v=rad * math.sin(a) * .85, drift=r.uniform(60, 330), sway=r.uniform(16, 42), ph=r.uniform(0, 6.28),
                      size=r.uniform(13, 22) * (1.35 if k < 4 else 1.), spin=r.uniform(1.6, 3.4), ember=(k < 3) or (k % 3 == 1), miss=False, rot=r.uniform(0, 6.28), shade=r.uniform(0, 1)))
    for k in range(4):                                        # a few that miss the hand and fall on past it
        F.append(dict(k=100 + k, land=av + 14 + 9 * k, dur=r.uniform(15, 19), u=0., v=0., dx=r.choice([-1, 1]) * r.uniform(260, 420), drift=r.uniform(80, 300), sway=r.uniform(16, 40), ph=r.uniform(0, 6.28),
                      size=r.uniform(10, 16), spin=r.uniform(1.6, 3.4), ember=(k % 2 == 0), miss=True, rot=0., shade=r.uniform(0, 1)))
    return F


FB = [(-.33, .38, 17.), (-.17, .405, 19.), (-.04, .415, 22.), (.05, .365, 15.), (.13, .405, 20.), (.25, .415, 18.)]   # finger-base pads (u, v from the creases), size


def finger_flakes(F, av, kul, end, seed=17):
    """a few flakes that land on the finger bases (outside the heap); appended to the schedule, no mass in the heap"""
    r = np.random.default_rng(seed); lands = [av + 21., kul - 3., kul + 1., kul + 5., kul + 9., end - 3.]
    for k, ((u, v, sz), L) in enumerate(zip(FB, lands)):
        F.append(dict(k=200 + k, land=L, dur=r.uniform(13, 17), u=u, v=v, drift=r.uniform(60, 280), sway=r.uniform(16, 36), ph=r.uniform(0, 6.28),
                      size=sz * r.uniform(.95, 1.15), spin=r.uniform(1.6, 3.4), ember=False, miss=False, fb=True, zt=.006, spread=.35, rot=r.uniform(0, 6.28), shade=r.uniform(.2, 1)))
    return F


def growth(F, t, n_main=26):
    """0..~1 heap mass landed by frame t (the first + main flakes make 1)"""
    tot = sum(q['size'] ** 2 for q in F if not q['miss'] and q['k'] < n_main)
    return sum(q['size'] ** 2 * smooth(q['land'], q['land'] + 3, t) for q in F if not q['miss'] and not q.get('fb')) / tot


_r = np.random.default_rng(31)
_LUMPS = [(_r.uniform(-.7, .7), _r.uniform(-.7, .7), _r.uniform(.12, .26), _r.uniform(-.10, .14)) for _ in range(9)]


def _dims(g):
    g = min(g, 1.1); return R0 * (.45 + .55 * math.sqrt(g)), H0 * g ** .85


def _z(U, V, R, Hh):
    """low irregular powder mound: a main body, four uneven lobes, soft clods; soft feet"""
    def b(cu, cv, rr): return np.clip(1 - ((U / R - cu) ** 2 + ((V / R) / .92 - cv) ** 2) / (rr * rr), 0, 1) ** 1.6
    z = .95 * b(.05, .02, .86) + .55 * b(.50, -.20, .52) + .42 * b(-.52, .30, .46) + .34 * b(-.10, -.60, .40) + .26 * b(.36, .58, .36) + .18 * b(-.62, -.30, .30)
    for cu, cv, rr, hh in _LUMPS: z = z + hh * np.exp(-((U / R - cu) ** 2 + ((V / R) / .92 - cv) ** 2) / (rr * rr)) * np.minimum(z * 4, 1)
    return Hh * np.maximum(z, 0)


def _heap_z(u, v, g):
    """height of the mound at palm point (u, v) for growth g (hand units)"""
    if g <= 0: return np.zeros_like(np.asarray(u, float))
    R, Hh = _dims(g); return _z(np.asarray(u, float), np.asarray(v, float), R, Hh)


def frame_at(pf, u, v, z):
    return pf['o'] + np.multiply.outer(u, pf['ex']) + np.multiply.outer(v, pf['ey']) + np.multiply.outer(z, pf['en'])


def heap(pf, g, t, sky, sun, k=1.):
    """the mound as a premultiplied RGBA ROI: (layer, ox, oy, alpha) or None.  Per pixel: (u, v) on the palm by inverting the palm frame
    (with the height parallax), cel tones broken by grain (sun-lit warm grey top, cool blue-grey shade), a grainy soft edge, no closed outline"""
    if g < .05: return None
    R, Hh = _dims(g); o, ex, ey, en = pf['o'], pf['ex'], pf['ey'], pf['en']
    cs = frame_at(pf, np.array([-1.5, 1.5, 1.5, -1.5]) * R, np.array([-1.5, -1.5, 1.5, 1.5]) * R, np.zeros(4)); cs = np.vstack([cs, cs + en * Hh * 1.6])
    x0, y0 = np.floor(cs.min(0)) - 6; x1, y1 = np.ceil(cs.max(0)) + 6; ox, oy, ww, hh = int(x0), int(y0), int(x1 - x0), int(y1 - y0)
    yy, xx = np.mgrid[0:hh, 0:ww].astype(f32); dx = xx + ox - o[0]; dy = yy + oy - o[1]
    Mi = np.linalg.inv(np.array([[ex[0], ey[0]], [ex[1], ey[1]]], float))
    def uv(zl):
        qx, qy = dx - zl * en[0], dy - zl * en[1]; return (Mi[0, 0] * qx + Mi[0, 1] * qy).astype(f32), (Mi[1, 0] * qx + Mi[1, 1] * qy).astype(f32)
    # march each pixel's view ray down from above the mound: higher z is nearer the lens here, so the first crossing is the visible surface
    gg = np.linspace(-1.2, 1.2, 41) * R; zmax = float(_z(*np.meshgrid(gg, gg), R, Hh).max()) * 1.02 + 1e-5
    hi = np.full(dx.shape, zmax, f32); lo = np.zeros(dx.shape, f32); found = np.zeros(dx.shape, bool)
    for lv in np.linspace(zmax, 0, 18)[1:]:
        U, V = uv(lv); hit = ~found & (_z(U, V, R, Hh) >= lv); lo[hit] = lv; found |= hit; hi[~found] = lv
    for _ in range(4):
        mid = (hi + lo) * .5; U, V = uv(mid); up = _z(U, V, R, Hh) >= mid; lo = np.where(up, mid, lo); hi = np.where(up, hi, mid)
    z = lo; U, V = uv(z)
    e = R * .03; zu = (_z(U + e, V, R, Hh) - _z(U - e, V, R, Hh)) / (2 * e); zv = (_z(U, V + e, R, Hh) - _z(U, V - e, R, Hh)) / (2 * e)
    N = np.dstack([-zu, -zv, np.ones_like(zu)]); N /= np.linalg.norm(N, axis=-1, keepdims=True)
    loc = lambda d: np.array([np.dot(d, pf['ax']), np.dot(d, pf['ay']), np.dot(d, pf['n'])], f32)
    Ls, Lu = loc(np.asarray(sky, float) / np.linalg.norm(sky)), loc(np.asarray(sun, float) / np.linalg.norm(sun))
    val = N @ Ls; sv = N @ Lu; zn = z / max(Hh, 1e-6)
    nf, nm, nl = (_sample(T, U, V) for T in TEX)
    A = np.clip((zn - .035) / .10 + (nm - .5) * 1.2 + (nf - .5) * .9, 0, 1) * (zn > .004)
    vv = val + (nm - .5) * .12 + (nf - .5) * .10 + (nl - .5) * .08
    col = np.empty(A.shape + (3,), f32); col[:] = rgb(ASH['sh'])
    col[vv > .30] = rgb(ASH['mid']); col[vv > .52] = rgb(ASH['lit']); col[vv > .72] = rgb(ASH['top']); col[vv < -.05] = rgb(ASH['deep'])
    warm = np.clip((sv - .10) * 2.5, 0, 1) * np.clip(1 - zn * 1.4, 0, 1) * (nf > .35); col = col + (rgb(ASH['rim']) - col) * (warm * .55)[..., None]
    col = col * (1 + (nf - .5) * .26 + (nm - .5) * .06)[..., None]
    lay = np.dstack([col * A[..., None], A])
    # at most a broken thin line on the shadow side
    C = Cel(ww, hh, ox, oy); cs_, _ = cv2.findContours((A > .5).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if cs_:
        c0 = max(cs_, key=len)[:, 0].astype(float) + [ox, oy]
        if len(c0) > 40:
            c0 = cv2.GaussianBlur(c0.reshape(-1, 1, 2).astype(f32), (1, 9), 0).reshape(-1, 2).astype(float)
            ctr = c0.mean(0); nrm = c0 - ctr; nrm /= np.hypot(nrm[:, 0], nrm[:, 1])[:, None] + 1e-6; shd = nrm @ np.array([-.96, .28]) > .30
            r = np.random.default_rng(int(t) // 2); n = len(c0); a = 0
            while a < n:
                b = a + int(r.integers(10, 30))
                if shd[a:min(b, n)].mean() > .8: C.line(c0[a:min(b, n)], 1.5 * k, ASH['ink'], taper=(.4, .4), press=.5, seed=a, tremor=.6, alpha=.55)
                a = b + int(r.integers(6, 20))
        L2 = C.rgba(); lay = hizli.kat4(lay, L2)
    return lay, ox, oy, A


def lumps(C, pf, F, t, g, k=1.):
    """landed flakes and crumbs lying on the heap surface"""
    sc = np.hypot(*pf['ex'])
    for q in F:
        if q['miss'] or t < q['land']: continue
        r = np.random.default_rng(1000 + q['k']); s = q['size'] / sc * .85
        for c in range(3):
            if c == 0: u, v, sz = q['u'], q['v'], s
            else: sp = q.get('spread', 1.); u, v, sz = q['u'] + r.normal(0, .07 * sp), q['v'] + r.normal(0, .06 * sp), s * r.uniform(.30, .60)
            z = float(_heap_z(np.array(u), np.array(v), g)) + .004
            a = q['rot'] + c * 2.1; ca, sa = math.cos(a), math.sin(a); sh = ASHF * [1., .75]
            uu = u + (sh[:, 0] * ca - sh[:, 1] * sa) * sz; vv = v + (sh[:, 0] * sa + sh[:, 1] * ca) * sz
            P = frame_at(pf, uu, vv, np.full(len(uu), z))
            tone = (q['shade'] + .37 * c) % 1.
            if q.get('fb'):                                   # on the bare skin: darker greys, a soft contact shadow and a firmer edge so they read
                colr = ASH['coal'] if tone < .22 else ASH['sh'] if tone < .55 else ASH['mid'] if tone < .85 else ASH['lit']
                C.fill(P + [-2.5 * k, 3. * k], '#2a2e48', .35); C.fill(P, colr, .95); C.line(np.vstack([P, P[:1]]), 1.1 * k, ASH['ink'], taper=(0, 0), press=.3, seed=q['k'] * 3 + c, tremor=.2, alpha=.55)
                continue
            colr = ASH['white'] if tone > .90 else ASH['coal'] if tone < .14 else ASH['top'] if tone > .62 else ASH['lit'] if tone > .38 else ASH['sh']
            C.fill(P, colr, .90); C.line(np.vstack([P, P[:1]]), .9 * k, ASH['ink'], taper=(0, 0), press=.3, seed=q['k'] * 3 + c, tremor=.2, alpha=.18)


def ember_state(F, t, die):
    """[(flake, intensity 0..1)] embers sitting in the heap"""
    out = []
    for q in F:
        if not q['ember'] or q['miss'] or t < q['land']: continue
        e = smooth(q['land'], q['land'] + 2, t) * (1 - smooth(die[0] + 4 * (q['k'] % 3), die[1] - 2 * (q['k'] % 2), t))
        fl = .78 + .22 * math.sin(t * 1.7 + q['k']) * math.sin(t * .63 + q['k'] * 2.3)
        if e > .01: out.append((q, e * fl))
    return out


def embers(C, L, pf, F, t, g, die, k=1.):
    """draw the embers on the cel and their light into L (H, W, 3 additive)"""
    sc = np.hypot(*pf['ex'])
    for q, e in ember_state(F, t, die):
        z = float(_heap_z(np.array(q['u']), np.array(q['v']), g)) + .006
        p = frame_at(pf, np.array(q['u']), np.array(q['v']), np.array(z)); s = q['size'] * .55
        a = np.linspace(0, 2 * math.pi, 9, endpoint=False) + q['rot']; rr = s * (1 + .3 * np.sin(a * 3 + q['k']))
        P = np.c_[p[0] + np.cos(a) * rr, p[1] + np.sin(a) * rr * .6]
        C.fill(P, '#3a2420', .85); C.fill((P - p) * .62 + p, '#a8401c', .85 * e); C.fill((P - p) * .30 + p + [0, -1], '#f08a44', .80 * e ** 1.5)
        x, y = int(p[0]), int(p[1]); R_ = int(16 * k + 30 * e)
        if R_ < x < W - R_ and R_ < y < H - R_:
            yy, xx = np.mgrid[-R_:R_ + 1, -R_:R_ + 1]; d2 = (xx ** 2 + (yy * 1.4) ** 2).astype(f32)
            L[y - R_:y + R_ + 1, x - R_:x + R_ + 1] += (np.exp(-d2 / (2 * (5 * k) ** 2)) * .55 + np.exp(-d2 / (2 * (R_ * .45) ** 2)) * .16)[..., None] * rgb('#ff6a22') * e


def falling(C, L, pf, F, t, k=1., sun_side=np.array([.96, -.28])):
    """flakes in the air.  their target is the heap surface (or past the hand for the misses)"""
    for q in F:
        t0 = q['land'] - q['dur']
        if t < t0 or (t >= q['land'] and not q['miss']): continue
        p = (t - t0) / q['dur']
        if q['miss']:
            T = pf['o'] + [q['dx'], 0]; T = np.array([T[0], H + 80.]); p2 = p
        else:
            T = frame_at(pf, np.array(q['u']), np.array(q['v']), np.array(q.get('zt', .03))); p2 = p
        y0 = -40.; p2 = min(p2, 1.)
        y = y0 + (T[1] - y0) * (p2 if q['miss'] else 1 - (1 - p2) ** 1.35)
        x = T[0] + q['drift'] * (1 - p2) ** 1.2 + q['sway'] * math.sin(q['ph'] + p2 * math.pi * 2.3) * (1 - p2) ** .7
        if q['miss'] and p >= 1: continue
        tt = t / 24.; flat = smooth(.70, 1., p) if not q['miss'] else 0.
        rx = (q['spin'] * tt * 2.2 + q['ph']) * (1 - flat) + flat * .9; ry = (q['spin'] * tt * 1.4 + q['k']) * (1 - flat) + flat * .25; rz = q['spin'] * tt * .8 + q['rot']
        P, nz = _tumble(ASHF, x, y, q['size'], rx, ry, rz, .25)
        fc = abs(nz); col = ASH['lit'] if (fc > .55 and nz > 0) else ASH['mid'] if fc > .22 else ASH['sh']
        if q['shade'] < .15: col = ASH['coal']
        C.fill(P, col, .96); C.line(np.vstack([P, P[:1]]), 1.2 * k, ASH['ink'], taper=(0, 0), press=.2, seed=q['k'], tremor=.15, alpha=.7)
        ctr = P.mean(0); d = P - ctr; lit = (d / (np.hypot(d[:, 0], d[:, 1])[:, None] + 1e-6)) @ sun_side
        i0 = int(np.argmax(lit)); seg = np.vstack([P, P])[i0 - 2 + len(P): i0 + 3 + len(P)]
        C.line(seg, 1.6 * k, ASH['rim'], taper=(.3, .3), seed=q['k'] + 7, alpha=.85)
        if q['ember']:
            e = (1 - .75 * p) * (.7 + .3 * math.sin(t * 2.1 + q['k']))
            C.line(np.vstack([P, P[:1]])[: len(P) // 2 + 1], 1.8 * k, '#ff8a3a', taper=(.4, .4), seed=q['k'] + 3, alpha=.9 * e)
            X, Y, R_ = int(ctr[0]), int(ctr[1]), int(14 * k)
            if R_ < X < W - R_ and R_ < Y < H - R_:
                yy, xx = np.mgrid[-R_:R_ + 1, -R_:R_ + 1]; L[Y - R_:Y + R_ + 1, X - R_:X + R_ + 1] += np.exp(-(xx ** 2 + yy ** 2) / (2 * (4.5 * k) ** 2)).astype(f32)[..., None] * rgb('#ff6a22') * .7 * e


def grains(C, pf, g, k=1.):
    """dark grains and pale specks on the heap surface (texture of burnt powder)"""
    if g < .08: return
    R, Hh = _dims(g); r = np.random.default_rng(91); n = 360
    a = r.uniform(0, 2 * math.pi, n); rr = R * .95 * np.sqrt(r.uniform(0, 1, n)); u, v = rr * np.cos(a), rr * np.sin(a) * .92
    z = _heap_z(u, v, g) + .003; P = frame_at(pf, u, v, z); sz = r.uniform(.7, 2.0, n) * k; tone = r.uniform(0, 1, n); vis = r.uniform(0, 1, n) < min(1., g)
    for i in np.nonzero(vis)[0]:
        q = np.array([[P[i, 0] - sz[i], P[i, 1]], [P[i, 0], P[i, 1] - sz[i] * .7], [P[i, 0] + sz[i], P[i, 1]], [P[i, 0], P[i, 1] + sz[i] * .7]])
        C.fill(q, ASH['coal'] if tone[i] < .55 else ASH['white'] if tone[i] > .85 else ASH['deep'], .8)


def dust(C, pf, g, k=1.):
    """powder spread on the palm round the heap and a few grains on it"""
    if g < .05: return
    R, Hh = _dims(g); r = np.random.default_rng(77); n = int(240 * min(g, 1.))
    a = r.uniform(0, 2 * math.pi, 240)[:n]; rr = R * (.75 + .60 * r.uniform(0, 1, 240) ** .7)[:n]
    u, v = rr * np.cos(a), rr * np.sin(a) * .92; P = frame_at(pf, u, v, np.zeros(n) + .003); sz = (r.uniform(.8, 2.6, 240) * k)[:n]; tone = r.uniform(0, 1, 240)[:n]
    for i in range(n):
        q = np.array([[P[i, 0] - sz[i], P[i, 1]], [P[i, 0], P[i, 1] - sz[i] * .7], [P[i, 0] + sz[i], P[i, 1]], [P[i, 0], P[i, 1] + sz[i] * .7]])
        C.fill(q, ASH['coal'] if tone[i] < .25 else ASH['sh'] if tone[i] < .7 else ASH['mid'], .85)


def crease_dust(C, pf, creases, g, k=1.):
    """ash dusting that spills into the palm creases near the heap: thin grey seams and specks along the lines"""
    if g < .15: return
    R, _ = _dims(g); rs = R * np.hypot(*pf['ex']); o = pf['o']; r = np.random.default_rng(55)
    for j, Q in enumerate(creases):
        if len(Q) < 3: continue
        d = np.hypot(Q[:, 0] - o[0], Q[:, 1] - o[1]); w_ = np.clip(1 - (d - rs * .75) / (rs * 1.35), 0, 1) * min(1., (g - .15) * 1.6)
        if w_.max() < .05: continue
        for a in range(0, len(Q) - 3, 3):
            if w_[a] < .05: continue
            C.line(Q[a:a + 4], 2.8 * k * (.5 + .5 * w_[a]), '#8a8792', taper=(.3, .3), press=.5, seed=j * 50 + a, tremor=.5, alpha=.75 * w_[a])
            for _ in range(int(4 * w_[a]) + 1):
                p = Q[a] + r.normal(0, 2.2 * k, 2); s_ = r.uniform(.6, 1.7) * k
                C.fill(np.array([[p[0] - s_, p[1]], [p[0], p[1] - s_ * .7], [p[0] + s_, p[1]], [p[0], p[1] + s_ * .7]]), ASH['coal'] if r.random() < .4 else ASH['sh'], .8 * w_[a])
