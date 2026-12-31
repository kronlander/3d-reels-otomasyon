"""k14-k17 kit: plate camera with big margins, the temple fires per frame, the Blades of Chaos burning, cached plates."""
import math
import numpy as np, cv2
from motor import W, H, onbellek, hizli
from motor.paint import rgb, f32, smooth, grid
from motor.ink import Cel, spl
from motor.comp import cam2d, blur, ease
from motor.fx_core import FX, put, noise, glow_poly, h1
from motor.fx_fire import flames

FP = dict(rim='#c2340e', body='#f26a12', amber='#fb9c22', hot='#ffd27a', core='#fff3c8', ink='#3a0e08', dark='#1c0506', maroon='#4a0f0c')
BLADE_FP = dict(rim='#d02a0a', body='#ff6a10', amber='#ffa028', hot='#ffe27a', core='#fff8d0', ink='#4a1006', dark='#1c0506', maroon='#5c0c0a')


cached, cached_pk = onbellek.npy, onbellek.nesne                 # (name, fn): cache/<name>.npy as float16 / cache/<name>.pkl


class View:
    """2-D camera on a plate of size (PH, PW): (cx, cy) = plate point at the frame centre, zoom.  Layers at other depths get
    their own View through at(k) (parallax about a reference point)."""
    def __init__(self, cx, cy, zoom=1., rot=0.):
        self.cx, self.cy, self.z, self.rot = float(cx), float(cy), float(zoom), float(rot)

    def plate(self, img, interp=cv2.INTER_LINEAR):
        return cam2d(img, self.cx, self.cy, self.z, self.rot, interp=interp)

    def pt(self, P):
        P = np.asarray(P, float); c, s = math.cos(self.rot), math.sin(self.rot); q = P - [self.cx, self.cy]
        q = np.stack([q[..., 0] * c + q[..., 1] * s, -q[..., 0] * s + q[..., 1] * c], -1)
        return q * self.z + [W / 2, H / 2]

    def scale(self): return self.z


def depth_view(ref, cur, k, zk=None):
    """View of a layer at parallax factor k between the reference framing `ref` (cx, cy, z) and the current one"""
    zk = k if zk is None else zk
    return View(ref[0] + (cur[0] - ref[0]) * k, ref[1] + (cur[1] - ref[1]) * k, 1 + (cur[2] - 1) * zk)


# ------------------------------------------------------------------ set fires (temple + houses), per frame
def set_fires(f, fires, view, t_scale=1., kinds=None, amt=1., seed=0, lw=1.2, dens=1.3):
    """flames along every fire polyline of the plate (plate px -> screen via view) -> (premult RGBA, light)"""
    t = (f // 2) / 12. * t_scale; C = Cel(); glows = []
    for i, (B, hpx, kind) in enumerate(fires):
        if kinds is not None and kind not in kinds: continue
        b = view.pt(B); hp = hpx * view.z * amt * (.9 + .1 * noise(t * 3 + i, 1., 0, 3 + seed))
        if hp < 2 or (b[:, 0].max() < -200 or b[:, 0].min() > W + 200 or b[:, 1].max() < -300 or b[:, 1].min() > H + 300): continue
        big = kind in ('roof', 'rake')
        if kind == 'roof':
            ph = h1(i, seed, 5) * 6.28
            hf = lambda u, ph=ph: np.clip(.30 + .70 * np.exp(-((u - .5) / .26) ** 2) + .25 * np.sin(u * 7.3 + ph) + .14 * np.sin(u * 19. + 2 * ph), .12, 1.3)
            flames(C, b, hp, t + i * .37, 40 + i * 13 + seed, pal=FP, hot=True, rows=2, spread=.22, b=.30, hz=.8, sway=.22, lean=-.20, lw=lw * 1.2,
                   dens=dens * .55, heights=hf)
        else:
            flames(C, b, hp, t + i * .37, 40 + i * 13 + seed, pal=FP, hot=True, rows=2 if big else 1, spread=.12, b=.18 if big else .22,
                   hz=1.0 + .3 * (kind == 'inner'), sway=.17, lean=-.12, lw=lw if big else lw * .8, dens=dens)
        glows.append((b, hp))
    L = C.layer(); li = blur(L[..., :3], 12) * .5 + blur(L[..., :3], 46) * .35
    return L, li


# ------------------------------------------------------------------ the Blades of Chaos on fire
def blade_fire(f, g, heat=1., seed=0, scale=1., lean=-.06):
    """flames climbing off one blade (geometry from baskin_fig.blade_geo): tongues rise from the spine and the edge, the hottest
    near the guard; heat 0..1 lights it from the guard to the tip.  -> (premult RGBA, light)"""
    if heat <= .01: return None, None
    t = (f // 2) / 12. + seed * .31; C = Cel(); L = g['L']
    sp = g['spine'][::-1]; ed = g['edge']                                     # both from guard to tip
    n = len(ed); m = max(2, int(n * min(1., heat * 1.15)))
    hpx = L * .85 * scale * (.35 + .65 * heat)
    base = np.vstack([ed[:m]])
    flames(C, base, hpx, t, 300 + seed * 17, pal=BLADE_FP, hot=True, rows=2, spread=.20, b=.24, hz=1.7, sway=.20, lean=lean, lw=1.1, dens=1.7,
           heights=lambda u: .55 + .45 * (1 - u))
    sb = sp[:max(2, int(len(sp) * min(1., heat * 1.15)))]
    flames(C, sb, hpx * .7, t + .4, 320 + seed * 17, pal=BLADE_FP, hot=False, rows=1, spread=.22, b=.26, hz=1.9, sway=.22, lean=lean, lw=1.0, dens=1.4, core=False)
    lay = C.layer()
    li = glow_poly([np.vstack([ed, sp])], '#ff6a1a', (14, 70), (.9, .7), amt=.9 * heat) + blur(lay[..., :3], 10) * .45 * heat
    return lay, li


def ember_light(X, Y, pts, col='#ff7a2a', amt=.4):
    """warm light pools (gaussians) at screen points [(x, y, r, a)] -> light (H, W, 3)"""
    out = np.zeros((H, W), f32)
    for x, y, r, a in pts: out += (np.exp(-((X - x) ** 2 + (Y - y) ** 2) / (2 * r * r)) * a).astype(f32)
    return out[..., None] * rgb(col) * amt


# ------------------------------------------------------------------ k14: a Blade of Chaos whipping past on its burning chain
def fire_arc(f, f0, f1, path, width, seed=0, tail=.42, blade=True, sub=3):
    """the swing between frames f0..f1 along path (n, 2) screen px (sampled densely): a burning chain trailing the blade, smeared by
    motion (sub-frame copies), embers shed along the way.  -> (premult RGBA, light) or (None, None) outside the swing"""
    if f < f0 - 1 or f > f1 + 6: return None, None
    P = np.asarray(path, float); n = len(P); C = Cel(); G = Cel()
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; seg /= seg[-1]
    at_ = lambda u: np.c_[np.interp(u, seg, P[:, 0]), np.interp(u, seg, P[:, 1])]
    for k in range(sub):
        ft = f - k * .33; p = float(ease((ft - f0) / max(1., f1 - f0))) * (1 + tail) ; a_k = (1. - .28 * k)
        u1 = min(1., p); u0 = max(0., p - tail)
        if u1 - u0 < .01: continue
        uu = np.linspace(u0, u1, 40); Q = at_(uu); fade = 1. if ft <= f1 else max(0., 1 - (ft - f1) / 6.)
        G.line(Q, width * 2.4, '#ff5a14', taper=(.95, .15), seed=seed + k, alpha=.35 * a_k * fade)
        C.line(Q, width, '#ff8a26', taper=(.9, .1), seed=seed + 10 + k, alpha=.85 * a_k * fade)
        C.line(Q, width * .42, '#ffe8a0', taper=(.9, .2), seed=seed + 20 + k, alpha=.9 * a_k * fade)
        if k == 0 and blade and p <= 1.05:
            h = Q[-1]; d = Q[-1] - Q[-4]; d = d / (np.hypot(*d) + 1e-6); nn = np.array([-d[1], d[0]]); L = width * 5.5
            loc = lambda a, b: h + d * a * L + nn * b * L
            B = spl(np.array([loc(-.1, -.06), loc(.35, .10), loc(.75, .22), loc(1.0, .16), loc(.95, .02), loc(.55, -.06), loc(.1, -.10)]), True, n=4)
            C.fill(B, '#2a1410'); C.line(spl(np.array([loc(.0, .0), loc(.4, .12), loc(.78, .22), loc(1., .16)]), n=8), width * .5, '#ffd060', taper=(.2, .2), seed=seed + 30)
            C.line(np.vstack([B, B[:1]]), max(1., width * .12), '#140806', taper=(0, 0), seed=seed + 31)
    L = G.layer(); L = blur(L, width * .6); F = C.layer(); out = hizli.kat4(L, F)
    li = blur(out[..., :3], 20) * .6 + blur(out[..., :3], 70) * .5
    return out, li
