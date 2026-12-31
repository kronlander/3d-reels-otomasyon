"""drawn smoke columns (billow lobes inked with puffs), lit from below by the fire that feeds them."""
import math
import numpy as np
from motor.fx_core import h1
from motor.fx_break import puffs, billow

LOWSMOKE = dict(lit='#ff9a4a', mid='#9a3a1e', dark='#3a1014', ink='#1c0608')
MIDSMOKE = dict(lit='#b85a34', mid='#5a2424', dark='#2a1218', ink='#140809')
HIGHSMOKE = dict(lit='#6a3a36', mid='#34202a', dark='#1c1219', ink='#0e080c')


def body(f, x0, y0, hgt, w, lean=-.6, seed=0):
    """the soft painted mass of a column under its drawn billows (premult RGBA): warm low, dark high"""
    import cv2
    from motor import W, H
    from motor.paint import rgb, f32, smooth
    from motor.fx_core import noise
    from motor.ink import Cel
    t = f / 24.; v = np.linspace(0, 1, 24); cx = x0 + lean * hgt * v * (.8 + .4 * v) + 18 * np.sin(v * 5 - t); cy = y0 - hgt * v
    hw = w * (.30 + .85 * v) * (1 + .12 * noise(v * 4 - t * .3, 1., 0, seed))
    q = 4; C = Cel(W // q, H // q, ss=1); P = np.c_[np.r_[cx - hw, (cx + hw)[::-1]], np.r_[cy, cy[::-1]]] / q
    C.fill(P, '#ffffff'); a = cv2.GaussianBlur(C.rgba()[..., 3], (0, 0), w / q * .18 + 2)
    a = cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR); Y = np.arange(H, dtype=f32)[:, None, None]
    k = np.clip((y0 - Y) / hgt, 0, 1); col = rgb('#8a3420') * (1 - smooth(0, .3, k)) + rgb('#3a1e24') * smooth(0, .3, k) * (1 - smooth(.5, 1, k)) + rgb('#20141a') * smooth(.5, 1, k)
    a = (a * .80)[..., None]; return np.dstack([col * a, a]).astype(f32)


def column(cel, f, x0, y0, hgt, w, lean=-.6, seed=0, n=9, lw=1.6, step=2, rate=.11, tone=1.):
    """a column of billows climbing from (x0, y0) for hgt px, widening, drifting by lean * height (negative = left), cycling up.
    Drawn far (top) to near (bottom) into cel."""
    t = (int(f) // step * step) / 24.; items = []
    for i in range(n):
        ph = (t * rate * (.8 + .4 * h1(seed, i, 1)) + (i + .5 * h1(seed, i, 2)) / n) % 1.
        y = y0 - hgt * ph; x = x0 + lean * hgt * ph * (.8 + .4 * ph) + w * .35 * (h1(seed, i, 3) - .5) * (1 + ph)
        sz = w * (.75 + 1.6 * ph) * (.85 + .3 * h1(seed, i, 4))
        age = .4 + .3 * math.sin(t * .7 + i) + .3 * ph
        pal = LOWSMOKE if ph < .22 else MIDSMOKE if ph < .55 else HIGHSMOKE
        items.append((ph, x, y, sz, pal, i))
    items.sort(key=lambda q: -q[0])
    for ph, x, y, sz, pal, i in items:
        P = billow(age_of(t, i, seed), x, y, sz, seed * 7 + i, 8, .22, .85, 4.0, 1.0, -12.)
        puffs(cel, P, pal, (.25, .97), lw * (1 - .4 * ph), seed + i, tone=tone * (1.15 - .5 * ph))
    return cel


def age_of(t, i, seed):
    return 1.2 + .5 * math.sin(t * .6 + i * 1.7 + seed)


def soft(f, cols, nz, nz2, x2, y2):
    """painted smoke columns (the d3 way): round fbm lobes rising through a leaning, widening envelope; orange undersides lit by the fire,
    dark tops that thin out into the sky with lost edges.  cols = [(x0, y0, hgt, w, lean)] screen px.
    -> (premult RGBA (H, W, 4), lobe fade (H, W)) — the fade keeps the few inked lobes in the lower half of each column"""
    import cv2
    from motor import W, H
    from motor.paint import rgb, f32, smooth
    t = f / 24.; h2, w2 = nz.shape; x, y = x2, y2
    a = cv2.remap(nz, np.mod(x + 26 * t + 6 * np.sin(y * .02 + t * .7), w2 - 1).astype(f32), np.mod(y + 50 * t, h2 - 1).astype(f32), cv2.INTER_LINEAR)
    b = cv2.remap(nz2, np.mod(x + 16 * t, w2 - 1).astype(f32), np.mod(y + 30 * t, h2 - 1).astype(f32), cv2.INTER_LINEAR)
    n = .55 * a + .6 * b
    m = np.zeros_like(x); kk = np.ones_like(x); fz = np.zeros_like(x)
    for x0, y0, hgt, w, lean in cols:
        x0, y0, hgt, w = x0 / 2, y0 / 2, hgt / 2, w / 2
        up = np.clip(y0 - y, 0, None); k = up / hgt
        ax = x0 + lean * up * (.8 + .4 * k) + 10 * np.sin(k * 5 - t * .8)
        wd = w * (.40 + 1.25 * k)
        mc = np.exp(-((x - ax) / wd) ** 2) * smooth(y0 + 8, y0 - 30, y) * (1 - smooth(.55, 1.05, k + .35 * (n - .5)))
        sel = mc > m; kk = np.where(sel, k, kk); m = np.maximum(m, mc)
        fz = np.maximum(fz, np.exp(-((x - ax) / (wd * 1.6)) ** 2) * smooth(y0 - hgt * .42, y0 - hgt * .22, y) * smooth(y0 + 30, y0 - 10, y))
    al = smooth(-.25, 1.25, n + m * 1.55 - .42) * m
    bl = cv2.GaussianBlur(al.astype(f32), (0, 0), 2.0); under = np.clip(np.roll(bl, 4, 0) - np.roll(bl, -4, 0), 0, 1) * 2.4
    kk = np.clip(kk, 0, 1)[..., None]
    lit = smooth(-1.2, 1.2, n)[..., None]                                                   # lobes nearer the fire catch more of it
    col = rgb('#b85430') * (1 - smooth(0, .40, kk)) + rgb('#6a3028') * smooth(0, .40, kk) * (1 - smooth(.40, .95, kk)) + rgb('#2a1a20') * smooth(.40, .95, kk)
    col = col * (.75 + .5 * lit) + (under[..., None] * (1 - kk) ** 1.2) * rgb('#ffa860') * 1.6 + np.exp(-kk / .12) * rgb('#ff7a30') * .6
    al = (al * (.88 - .18 * kk[..., 0]))
    up = lambda q: cv2.resize(q.astype(f32), (W, H), interpolation=cv2.INTER_LINEAR)
    A = up(al)[..., None]; out = np.dstack([up(col) * A, A]); return out, up(fz)


def lobes(cel, f, x0, y0, hgt, w, lean=-.5, seed=0, n=4, lw=1.4, rate=.09, phmax=.32):
    """a few big inked billows climbing the lower part of a column (the crisp edges inside the soft mass)"""
    t = (int(f) // 2 * 2) / 24.; items = []
    for i in range(n):
        ph = ((t * rate * (.8 + .4 * h1(seed, i, 1)) + (i + .4 * h1(seed, i, 2)) / n) % 1.) * phmax
        y = y0 - hgt * ph; x = x0 + lean * hgt * ph * (.8 + .4 * ph) + w * .45 * (h1(seed, i, 3) - .5) * (1 + ph)
        sz = w * (.95 + 1.5 * ph) * (.85 + .3 * h1(seed, i, 4))
        items.append((ph, x, y, sz, LOWSMOKE if ph < .18 else MIDSMOKE, i))
    items.sort(key=lambda q: -q[0])
    for ph, x, y, sz, pal, i in items:
        P = billow(age_of(t, i, seed), x, y, sz, seed * 7 + i, 3, .22, .85, 4.0, 1.0, -12.)
        puffs(cel, P, pal, (.25, .97), lw, seed + i, tone=1.05 - .4 * ph)
    return cel
