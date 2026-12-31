"""k3 ash: the gust that sweeps the frame at 'külünü', flakes that land and stay on Kratos, the top-down ash coating mask for the skin wipe.
All deterministic in f."""
import math
import numpy as np, cv2
from motor import W, H, hizli
from motor.paint import rgb, f32, smooth, fbm, grid
from motor.ink import Cel
from motor.fx_core import h1, noise, FX
from motor.fx_air import _tumble, ASHF

ASH = dict(lit='#e4ddd2', mid='#a49c96', dark='#5a5258', ink='#2a2228')


def _flake(cel, x, y, s, rx, ry, rz, stretch=(0., 0.), pal=ASH, a=1.):
    P, nz = _tumble(ASHF, x, y, s, rx, ry, rz, .3)
    if stretch[0] or stretch[1]:
        c = P - [x, y]; d = np.array(stretch, float); L = np.hypot(*d) + 1e-6; u = d / L; along = c @ u
        P = P + np.outer(np.clip(along / max(s, 1), 0, 1), d)                   # the trailing side drags behind (d points backwards)
    fc = abs(nz); cel.fill(P, pal['lit'] if fc > .55 and nz > 0 else pal['mid'] if fc > .2 else pal['dark'], a)


GUST = dict(lit='#c9bfb4', mid='#8c837e', dark='#4e464a', ink='#2a2228')
WARM = dict(lit='#e8b88e', mid='#9a7c6c', dark='#4e3a3a', ink='#2a1a1a')


_GN = None


def gust(f, t0, n=520, specks=1900, seed=5, dur=10., speed=240., y0=20., y1=1080.):
    """a wall of ash blown right -> left from frame t0: dust streaks, small ragged flakes (some lit warm by the fires), a few big defocused
    near ones, and a torn dusty veil riding behind the front, which crosses the frame in `dur` frames, then thins.
    -> (FX far+mid flakes + speed streaks, RGBA near flakes + streaks (blurred), veil alpha (H, W), dense front alpha (H, W))"""
    global _GN
    k = f - t0
    if k < -2: return None, None, None, None
    xf = W + 160 - k * (W + 320) / dur
    cel = Cel(); near = Cel(W // 2, H // 2, ss=2); dust = np.zeros((H, W), np.uint8)
    def place(i, sd):
        z = h1(sd, i, 1); d = 1000 * h1(sd, i, 2) ** 1.5; yy = y0 + (y1 - y0) * h1(sd, i, 3)
        x = xf + d + 50 * noise(i * .7, k * .08, 1, sd)
        slow = max(0., (W + 200 - x) / (W + 400)); x -= 300 * slow * slow * (k / dur) * (.5 + z)
        y = yy + 110 * (k / dur) * (.4 + z) + 34 * noise(i * 1.3, k * .1, 3, sd)
        life = 1 - smooth(dur * .9, dur * 2.6, k - d / 300.)
        return z, x, y, life
    for i in range(specks):
        z, x, y, life = place(i, seed + 40)
        if life <= .02 or not (-40 < x < W + 40 and -40 < y < H + 40): continue
        ln = (2 + 12 * z * h1(seed, i, 9)) * (1.1 - .6 * min(1., max(0., k - dur) / dur)); a = int(255 * life * (.15 + .5 * z) * (.4 + .6 * h1(seed, i, 10)))
        an = -.12 + .5 * (h1(seed, i, 11) - .5); r_ = .6 + 1.6 * z * h1(seed, i, 12)
        cv2.ellipse(dust, (int(x * 16), int(y * 16)), (int((r_ + ln) * 16), int(r_ * 16)), math.degrees(an), 0, 360, a, -1, cv2.LINE_AA, 4)
    for i in range(n):
        z, x, y, life = place(i, seed)
        if life <= .02 or not (-60 < x < W + 60 and -60 < y < H + 60): continue
        s = (2.2 + 6.5 * z ** 2) * (1 + .3 * h1(seed, i, 4)); v = speed * (.7 + .6 * z)
        rx, ry, rz = k * .5 * (1 + h1(seed, i, 5)) + i, k * .37 + i * 2.1, k * .2 + i * 1.3
        pal = WARM if h1(seed, i, 6) < .25 else GUST
        if z > .955: _flake(near, x / 2, y / 2, s * 2.2, rx, ry, rz, (v * .14, 0), pal=GUST, a=.75 * life)
        else: _flake(cel, x, y, s, rx, ry, rz, (v * .06 * (.5 + z), 0), pal=pal, a=(.6 + .4 * z) * life)
    # speed streaks riding the sheet: long thin dashes, densest at the front, gone as it thins
    sb = np.zeros((H, W), np.uint8); sf = np.zeros((H, W), np.uint8); fade = 1 - smooth(dur * .8, dur * 1.9, k)
    if fade > 0:
        for i in range(260):
            q = lambda j: h1(seed + 70, i, j); d = 1200 * q(1) ** 2; y = 10 + 1060 * q(2) + 70 * (k / dur) * q(6)
            x = xf + d - 40; ln = (90 + 300 * q(3)) * (1 - .45 * d / 1200)
            if x > W + 20 or x + ln < -20: continue
            a = int(255 * min(1., (.30 + .50 * q(4)) * fade * (1 - d / 1400)))
            cv2.line(sf if i % 5 == 0 else sb, (int(x * 4), int(y * 4)), (int((x + ln) * 4), int((y - ln * .07) * 4)), a, 1 + int(2.5 * q(5)), cv2.LINE_AA, 2)
    def streaks(u8, col):
        a = cv2.GaussianBlur(u8.astype(f32) / 255., (0, 0), sigmaX=2.5, sigmaY=.7)[..., None]; return np.dstack([a * rgb(col), a])
    L = cel.layer(); a = dust.astype(f32)[..., None] / 255.; L = L * (1 - a) + np.dstack([a * rgb('#9c9088'), a])
    S_ = streaks(sb, '#b4a89e'); L = hizli.kat4(L, S_)
    # the sheet: a dense ragged front, streaked along the wind, thinning behind it and with time
    if _GN is None: _GN = fbm(H // 4, W // 2, (90, 30, 10), (1, .5, .3), seed + 3, aspect=7.0)
    X, Y = grid(H // 4, W // 4); xs = X * 4.; ys = Y * 4.
    nz = cv2.remap(_GN, np.mod((xs - xf) / 4. + 40, W // 2 - 1).astype(f32), Y.astype(f32), cv2.INTER_LINEAR)
    xr = xf + 90 * nz
    band = smooth(xr - 50, xr + 40, xs) * (1 - smooth(xf + 600, xf + 1700, xs)) * (1 - smooth(dur * 1.0, dur * 2.4, k))
    amp = .55 + .40 * (1 - smooth(xf + 80, xf + 650, xs))
    veil = np.clip(band * smooth(-1.0, .8, nz + .2 * np.sin(ys / 90. + k * .3)), 0, 1) * amp
    dense = np.clip(band * (1 - smooth(xf + 150, xf + 750, xs)) * smooth(-1.2, .6, nz), 0, 1)
    up = lambda q: cv2.resize(q.astype(f32), (W, H), interpolation=cv2.INTER_LINEAR)
    nl = cv2.GaussianBlur(near.layer(H // 2, W // 2), (0, 0), 2.6); nl = cv2.resize(nl, (W, H), interpolation=cv2.INTER_LINEAR)
    S_ = streaks(sf, '#d0c4b8'); nl = hizli.kat4(nl, S_)
    return FX(L, None), nl, up(veil), up(dense)


def ash_fall(f, n=110, seed=2, size=(3, 10), wind=(-46., 62.)):
    """grey ash falling like snow: tumbling ragged flakes, the nearest few soft, a quarter still glowing at the rim (light) -> FX"""
    from motor.fx_air import ash
    return ash(f, n, seed, wind=wind, size=size, glow=.22, pal=dict(lit='#cbc2b8', mid='#8a817c', dark='#4c4448', ink='#221c20'), near=5)


STICK = dict(lit='#e2dbd2', mid='#8e8680', dark='#4a4246', ink='#221c20')


def stuck_flakes(f, mask, cx, cy, s, t_land=(36, 75), n=170, seed=9, gust_t0=33., dur=10.):
    """flakes that fly in on the gust (or fall later) and stay on him.  Placement in head units around (cx, cy, s) so they ride with him;
    only those whose landing point is on his mask are drawn.  -> premult RGBA layer (clipped to the mask)"""
    cel = Cel(); hits = 0
    for i in range(n):
        u = -2.3 + 4.6 * h1(seed, i, 1); v = -2.9 + 4.0 * h1(seed, i, 2) ** .8
        if h1(seed, i, 8) < .45: u *= .35; v = -.1 + 1.3 * (h1(seed, i, 2) - .5) * 2      # more on the head and face
        tl = t_land[0] + (t_land[1] - t_land[0]) * h1(seed, i, 3) ** 1.3
        if i % 3 == 0: tl = gust_t0 + 5 + 7 * h1(seed, i, 4)                              # a third come with the gust
        px, py = cx + u * s, cy - v * s
        if not (0 <= int(px) < W and 0 <= int(py) < H) or mask[int(py), int(px)] < .6: continue
        k = f - tl; sz = (2.6 + 5.5 * h1(seed, i, 5) ** 2) * s / 230.
        if k < -6: continue
        if k < 0:                                                                          # in flight, from the right on the wind
            x = px - k * 34; y = py + k * 6 + 3 * math.sin(k + i); a = .9
            _flake(cel, x, y, sz * 1.2, k * .4 + i, k * .3 + i, i * 1.3, (20, 0), pal=STICK, a=a); continue
        rot = i * 1.3 + .15 * min(k, 3)
        _flake(cel, px + .5 * min(k, 2), py + .4 * min(k, 3), sz, i * .9 + .6, i * 2.1 + .3, rot, pal=STICK, a=.95)
        hits += 1
    L = cel.layer()
    return L


_GR = {}


def grain(seed=3):
    """ash grain for the coat front: clumps of ~3 px over a fine 1 px tooth, zero mean, about unit spread (cached per seed)"""
    if seed not in _GR:
        r = np.random.default_rng(seed + 100)
        a = cv2.resize(r.standard_normal((H // 3 + 2, W // 3 + 2)).astype(f32), (W + 6, H + 6), interpolation=cv2.INTER_CUBIC)[:H, :W]
        b = cv2.GaussianBlur(r.standard_normal((H, W)).astype(f32), (0, 0), .6)
        g = .75 * a / (a.std() + 1e-6) + .45 * b / (b.std() + 1e-6); _GR[seed] = (g / g.std()).astype(f32)
    return _GR[seed]


def coat_mask(f, f0, f1, cx, cy, s, seed=3):
    """ash coating settling top-down over him: 0 = living skin, 1 = ash.  Ragged front with grain, a few runs ahead.
    -> (mask (H, W), front band (H, W) for the powder edge)"""
    if f < f0: return None, None
    e = float(np.clip((f - f0) / max(1., f1 - f0), 0, 1)); e = e * e * (3 - 2 * e)
    top = cy - 1.25 * s; bot = H + 80; yf = top + (bot - top) * e
    xs = np.arange(W, dtype=f32)
    rag = (noise(xs / (s * .55), 1.3, f * .02, seed) * .10 + noise(xs / (s * .18), 4.1, f * .05, seed) * .045) * s
    runs = np.zeros(W, f32)
    for j in range(9):
        c = cx + (h1(seed, j, 1) - .5) * 4.0 * s; w = s * (.04 + .06 * h1(seed, j, 2)); runs += np.exp(-((xs - c) / w) ** 2) * s * (.08 + .22 * h1(seed, j, 3))
    front = (yf + rag + runs)[None, :]
    Y = np.arange(H, dtype=f32)[:, None]; b = .05 * s + 6
    g = grain(seed)
    m = np.clip(((front - Y) / b + .5 + g * .42 - .5) * 2.2 + .5, 0, 1)
    if e >= 1: m = np.ones_like(m)
    band = np.exp(-((Y - front) / (b * 1.6)) ** 2) * (e < 1)
    return m.astype(f32), band.astype(f32)
