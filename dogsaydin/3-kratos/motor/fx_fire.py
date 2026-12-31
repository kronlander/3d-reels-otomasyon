"""fx_fire: drawn fire (flat cel colours, licked outlines, broken ink) and rising embers.

Public: PAL, flames, embers.
"""
import math

import numpy as np
import cv2

from motor import W, H
from motor.ink import Cel, resample
from motor.fx_core import (FX, h1, noise, ink_broken, _hv, _col, _S, _leaf, _tongue, _lick_ribbon)

f32 = np.float32

PAL = dict(rim='#d8290a', body='#f2650e', amber='#fb9c22', hot='#ffe92e', core='#fffab0', ink='#641608', dark='#2a0507',
           maroon='#5c0c0a')

# width profiles over v = 0..1 (sampled once)
_V = np.linspace(0, 1, 65)
_RD = np.sqrt(np.clip(.25 + _V / .10, 0, 1))                     # rounded root
_SIDE_A = _tongue(_V, .24, 1.0) * _RD                             # fuller low belly
_SIDE_B = _tongue(_V, .34, 1.75) * _RD                            # higher belly, thinner needle
_TIP_A = _leaf(_V, .30, .55, 1.1)
_TIP_B = .9 * _leaf(_V, .42, .7, .9)
_ENV = np.sin(np.pi * _V) ** .8                                   # no licks at root and tip

# colour layers: (palette key, kw, kh, dt, off, inner)
_CLASSIC = [('rim', 1.16, 1.05, -.02, 0., False), ('body', 1.0, .93, 0., 0., False), ('hot', .62, .70, .01, .12, True),
            ('core', .30, .44, .02, .25, False)]
_HOTMODE = [('rim', 1.10, 1.04, -.02, 0., False), ('hot', 1.0, .97, 0., 0., False), ('body', .60, .74, .01, .15, True),
            ('amber', .34, .52, .02, .20, False)]


def _spine(rx, ry, th, Hc, sway, waves, T, ph, k):
    """S-curve centre line of a tongue: k points from the root along heading th, wave running up at 2.1 Hz"""
    v = np.linspace(0., 1., k)
    off = sway * Hc * v ** 1.25 * np.sin(2 * math.pi * (waves * v - 2.1 * T) + ph) \
        + .05 * Hc * v * v * math.sin(1.7 * math.pi * T + 2 * ph)
    c, s = math.cos(th), math.sin(th)
    return np.stack([rx + v * Hc * c - off * s, ry + v * Hc * s + off * c], 1)


def _stretch(P, a0, a1, k):
    """k points evenly in arc length between fractions a0 and a1 of polyline P"""
    d = np.r_[0., np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    L = d[-1]
    s = np.linspace(a0 * L, a1 * L, k)
    return np.stack([np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])], 1)


def _base_frame(base, step=6.):
    B = np.asarray(base, np.float64).reshape(-1, 2)
    Q = resample(B, step)
    if len(Q) < 2:
        Q = np.vstack([B[:1], B[:1] + [1e-3, 0]])
    d = np.r_[0., np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]
    return Q, d, d[-1]


def flames(cel, base, h, t=0., seed=0, n=None, pal=PAL, hot=False, spread=.10, b=.20, hz=1.5, sway=.15, ink=True, lw=1.5,
           rows=2, lean=0., heights=None, lick=.55, up=-math.pi / 2, dens=1.0, waves=.95, core=True):
    """standing drawn fire along a base polyline, into `cel` in place"""
    Q, d, L = _base_frame(base)
    rows = max(1, int(rows))
    nper = int(n) if n is not None else max(3, int(L / (.20 * h) * dens))
    tongues = []
    for r in range(rows):
        bk = (rows - 1 - r) / (rows - 1) if rows > 1 else 0.
        for i in range(nper):
            up_ = (i + .5 + .55 * (h1(seed, r, i, 1) - .5) + .5 * (r % 2)) / nper
            if up_ < 0 or up_ > 1:
                continue
            z = (.22 + .82 * _S(h1(seed, r, i, 2), .24, .36)) * (1 - .22 * (1 - bk))
            if heights is not None:
                z *= float(heights(up_))
            hh = h * z
            if hh <= 1e-3:
                continue
            th = up + lean + spread * (2 * up_ - 1) + .10 * (h1(seed, r, i, 3) - .5)
            bb = h * b * (.42 + .75 * z) * (.8 + .4 * h1(seed, r, i, 4))
            sd = 101 * seed + 37 * r + i
            s = up_ * L
            rx, ry = float(np.interp(s, d, Q[:, 0])), float(np.interp(s, d, Q[:, 1]))
            tongues.append(dict(rx=rx, ry=ry, z=hh / h, hh=hh, th=th, bb=bb, sd=sd, ft=hz * (.8 + .5 * h1(sd, 8)),
                                p9=h1(sd, 9), ph=2 * math.pi * h1(sd, 3)))
    layers = _HOTMODE if hot else _CLASSIC
    if not core:
        layers = layers[:3]
    inner = []
    for key, kw, kh, dt, off, is_inner in layers:
        col = _col(pal[key])
        T = t + dt
        for q in tongues:
            x = T * q['ft'] + q['p9']
            c = math.floor(x)
            p = x - c
            cs = 31 * q['sd'] + int(c) % 97
            hL, bL = q['hh'] * kh, q['bb'] * kw
            g = min(1., p / .55)
            g = 1 - (1 - g) ** 2
            Hc = hL * (.34 + .66 * g) if p < .58 else hL * (.62 - .28 * (p - .58) / .42)
            th = q['th']
            rx = q['rx'] - off * q['bb'] * math.cos(th)
            ry = q['ry'] - off * q['bb'] * math.sin(th)
            sp = _spine(rx, ry, th, Hc, sway, waves, T, q['ph'], 22)
            hl, hr = (_SIDE_A, _SIDE_B) if h1(cs, 4) > .5 else (_SIDE_B, _SIDE_A)
            shift = .55 * q['hh'] * ((t + dt) % 4.)
            pitch = max(24., .24 * q['hh'])
            P = _lick_ribbon(sp, hl, hr, bL, cs + int(10 * kw), shift, pitch, lick, 1.4, T, _ENV, wave=.07)
            if len(P) > 2:
                cel.fill(P, col)
                if is_inner:
                    inner.append(P)
            if p > .52 and q['z'] > .45:
                k = (p - .52) / .48
                bt = .42 * bL * (1 - k) ** .7
                if bt > 1.2:
                    lg = _spine(rx, ry, th, (1.12 + .42 * k) * hL, sway, waves, T, q['ph'], 40)
                    lg = resample(lg, 4.)
                    a0 = .56 + .22 * k
                    a1 = min(.99, a0 + (.46 - .10 * k) * (1 - .55 * k))
                    if a1 > a0 and len(lg) >= 2:
                        tp = _stretch(lg, a0, a1, 20)
                        P = _lick_ribbon(tp, _TIP_A, _TIP_B, bt, cs + 5 + int(10 * kw), shift, pitch, .6 * lick, 1.4, T,
                                         _ENV, wave=.07)
                        if len(P) > 2:
                            cel.fill(P, col)
                            if is_inner:
                                inner.append(P)
    if ink:
        ic = pal['ink']
        for k, P in enumerate(inner):
            m = len(P)
            if m > 30:
                e = m // 8
                ink_broken(cel, P[e:m - e], lw, ic, seed + 3 * k, .5, (40, 150))
        for q in tongues:
            sd = q['sd']
            th = q['th']
            for j in (0, 1):
                if h1(sd, j, 61) > .5:
                    continue
                o = (h1(sd, j, 62) - .5) * .9 * q['bb']
                rx = q['rx'] - o * math.sin(th)
                ry = q['ry'] + o * math.cos(th)
                Hl = q['hh'] * (.35 + .35 * h1(sd, j, 63))
                sp = _spine(rx, ry, th, Hl, sway, waves, t, q['ph'], 20)[4:]
                cel.line(sp, .85 * lw, ic, taper=(.4, .55), seed=sd + j, tremor=.3)
    return cel


# ------------------------------------------------------------------------------------------------------------ embers
_E_A = np.linspace(0, 2 * math.pi, 18, endpoint=False)


def _blur_np(a, s):
    return cv2.GaussianBlur(a, (0, 0), max(.3, s))


def _glow_add(buf, x, y, k, amp):
    """Gaussian exp(-r^2 / (.33 k)^2) of footprint k (half-res px) added to a scalar buffer"""
    h, w = buf.shape
    if x < k or y < k or x > w - 1 - k or y > h - 1 - k:
        return
    cx, cy = int(round(x)), int(round(y))
    yy, xx = np.mgrid[cy - k:cy + k + 1, cx - k:cx + k + 1]
    s2 = (.33 * k) ** 2
    buf[cy - k:cy + k + 1, cx - k:cx + k + 1] += amp * np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / s2)


def embers(f, n=70, seed=0, box=(0, 0, W, H), wind=(26., -150.), pal=PAL, near=.16, size=1.0, origin=None, spread=300.,
           life=2.2, swirl=40., bokeh=True, gain=1.0):
    """sparks rising from fire (cel kites + small glows) and defocused near ones as warm bokeh discs -> FX"""
    t = f / 24.
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    amber, core, rim = _col(pal['amber']), _col(pal['core']), _col(pal['rim'])
    hw, hh = W // 2, H // 2
    light = np.zeros((hh, hw, 3), f32)
    glow = np.zeros((hh, hw))
    kites = []
    wd = math.atan2(wind[1], wind[0])
    for i in range(n):
        z = h1(seed, i, 1)
        dp = z ** 2.2
        isnear = z > 1 - near
        sp = .55 + 1.1 * dp
        lf = life * (.6 + .8 * h1(seed, i, 2))
        xx = t / lf + h1(seed, i, 3)
        c = int(math.floor(xx))
        p = xx - c
        a = p * lf
        if origin is None:
            px = x0 + h1(seed, i, c, 4) * bw
            py = y0 + h1(seed, i, c, 5) * bh * 1.15
        else:
            an = 2 * math.pi * h1(seed, i, c, 4)
            rr = spread * math.sqrt(h1(seed, i, c, 5))
            px = origin[0] + rr * math.cos(an)
            py = origin[1] + .5 * rr * math.sin(an)
        x = px + wind[0] * sp * a + swirl * noise(3.3 * i, .9 * a, 0, seed) * (1 + a)
        y = py + wind[1] * sp * a + .6 * swirl * noise(5.1 * i, 1.1 * a, 4, seed)
        fade = min(1., p / .12) * min(1., (1 - p) / .35) * (.62 + .38 * math.sin(1.7 * f + 2.1 * i))
        if fade <= .02 or not (-80 <= x <= W + 80 and -80 <= y <= H + 80):
            continue
        if isnear:
            if not bokeh:
                continue
            rr = size * (10 + 34 * h1(seed, i, 6))
            asp = .72 + .28 * h1(seed, i, 7)
            ro = math.pi * h1(seed, i, 8)
            R = rr * (1 + .05 * np.cos(5 * _E_A + i) + .03 * np.sin(3 * _E_A + i))
            ex, ey = R * np.cos(_E_A), R * asp * np.sin(_E_A)
            cr, sr = math.cos(ro), math.sin(ro)
            PX = (x + ex * cr - ey * sr) * .5
            PY = (y + ex * sr + ey * cr) * .5
            m = int(math.ceil(2.4 * rr * .5)) + 2
            cx, cy = int(round(x * .5)), int(round(y * .5))
            lx0, ly0 = cx - m, cy - m
            msk = np.zeros((2 * m + 1, 2 * m + 1), np.uint8)
            pts = np.round(np.stack([PX - lx0, PY - ly0], 1) * 16).astype(np.int32)
            cv2.fillPoly(msk, [pts.reshape(-1, 1, 2)], 255, cv2.LINE_AA, 4)
            mk = msk.astype(f32) * (1 / 255.)
            g = _blur_np(mk, .06 * rr + .8)
            halo = _blur_np(mk, .42 * rr)
            gy, gx = np.mgrid[ly0:ly0 + 2 * m + 1, lx0:lx0 + 2 * m + 1]
            dd = np.hypot(gx - x * .5, gy - y * .5) / (rr * .5)
            c0 = np.exp(-(dd / .55) ** 2).astype(f32)
            val = fade * gain * (g[..., None] * amber * (.30 + .10 * h1(i, seed)) + halo[..., None] * rim * .34
                                 + (g * c0)[..., None] * core * .55)
            # paste with clipping
            sx0, sy0 = max(0, lx0), max(0, ly0)
            sx1, sy1 = min(hw, lx0 + 2 * m + 1), min(hh, ly0 + 2 * m + 1)
            if sx1 > sx0 and sy1 > sy0:
                light[sy0:sy1, sx0:sx1] += val[sy0 - ly0:sy1 - ly0, sx0 - lx0:sx1 - lx0]
        else:
            hd = wd + .7 * noise(2.2 * i, 2 * t, 8, seed)
            ln = size * (3 + 11 * dp) * (1 + .5 * h1(seed, i, 9))
            ww = size * (1 + 2.6 * dp) * (.35 + .65 * abs(math.sin(.45 * f + i)))
            ch, sh = math.cos(hd), math.sin(hd)
            K = np.array([[-ln, 0.], [-.1 * ln, -ww], [ln, 0.], [0., ww]])
            P = np.stack([x + K[:, 0] * ch - K[:, 1] * sh, y + K[:, 0] * sh + K[:, 1] * ch], 1)
            kites.append((P, amber if fade < .6 else core, min(1., 1.2 * fade)))
            if fade > .25:
                _glow_add(glow, x * .5, y * .5, int(6 + 1.6 * ln), .55 * fade * gain)
    light += glow[..., None].astype(f32) * rim
    if kites:
        allp = np.vstack([k[0] for k in kites])
        bx0 = max(0, int(math.floor(allp[:, 0].min())) - 2)
        by0 = max(0, int(math.floor(allp[:, 1].min())) - 2)
        bx1 = min(W, int(math.ceil(allp[:, 0].max())) + 3)
        by1 = min(H, int(math.ceil(allp[:, 1].max())) + 3)
        if bx1 > bx0 and by1 > by0:
            C = Cel(bx1 - bx0, by1 - by0, bx0, by0)
            for P, c, a in kites:
                C.fill(P, c, a)
            lay = C.layer()
        else:
            lay = np.zeros((H, W, 4), f32)
    else:
        lay = np.zeros((H, W, 4), f32)
    li = cv2.resize(light, (W, H), interpolation=cv2.INTER_LINEAR)
    return FX(lay, li)
