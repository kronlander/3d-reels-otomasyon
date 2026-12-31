"""Set kit (k1 temple, k3 village): plate cache, layered 2-D camera with parallax, the Kratos stand-in bust,
light passes for a bust layer.  Everything here is deterministic."""
import os, math
import numpy as np, cv2
from motor import W, H, onbellek, hizli
from motor.paint import rgb, f32, smooth, grid
from motor.ink import Cel, spl
from motor.kit import outline, rim, shifted
from motor.comp import cam2d, blur, ease
from motor.head3 import Head

M = 48                                   # plate margin (px) on every side: plates are (H + 2M, W + 2M)
PW, PH = W + 2 * M, H + 2 * M


def cached(name, fn, refresh=False):
    """cache/<name>.npy (float16).  fn() -> array"""
    return onbellek.npy(name, fn, refresh)


class Cam2:
    """2-D stand camera for one depth layer: zoom about the frame centre + drift (px at zoom 1).
    plate(img) warps a margin plate (PH, PW); pt(P) maps plate px -> screen px; spt(P) maps screen-space (W x H design) px -> screen px."""
    def __init__(self, zoom=1., ox=0., oy=0., rot=0.):
        self.z, self.ox, self.oy, self.rot = float(zoom), float(ox), float(oy), float(rot)

    def plate(self, img, interp=cv2.INTER_LINEAR):
        return cam2d(img, PW / 2 + self.ox, PH / 2 + self.oy, self.z, self.rot, interp=interp)

    def screen(self, img, interp=cv2.INTER_LINEAR):
        """warp a full-frame design-space image (H, W) like the plate (borders reflect)"""
        return cam2d(img, W / 2 + self.ox, H / 2 + self.oy, self.z, self.rot, interp=interp)

    def spt(self, P):
        P = np.asarray(P, float); c, s = math.cos(self.rot), math.sin(self.rot)
        q = P - [W / 2 + self.ox, H / 2 + self.oy]; q = np.stack([q[..., 0] * c + q[..., 1] * s, -q[..., 0] * s + q[..., 1] * c], -1)
        return q * self.z + [W / 2, H / 2]

    def pt(self, P):
        return self.spt(np.asarray(P, float) - M)


def rig(f, n, z0=1., z1=1.05, drift=(0., 0.), e=None):
    """eased camera state at frame f: (zoom, dx, dy).  Never still: a tiny breathing term rides on the ease."""
    u = (ease(f / max(1., n - 1.)) if e is None else e(f / max(1., n - 1.)))
    br = .0015 * math.sin(f * .21) + .0009 * math.sin(f * .53 + 1.)
    return z0 + (z1 - z0) * u, drift[0] * u + 1.2 * math.sin(f * .17), drift[1] * u + .8 * math.sin(f * .13 + 2.)


def layer_cam(state, k):
    """camera for a layer at depth factor k (0 = infinitely far, 1 = the reference plane, >1 nearer)"""
    z, dx, dy = state
    return Cam2(1 + (z - 1) * k, dx * k, dy * k)


# ------------------------------------------------------------------ the Kratos stand-in
def bust_outline(cx, cy, s, yaw=0., pitch=0., roll=0., byaw=None, shoulders=1.0):
    """(head contour, body contour) for a chest-up heavy man, screen px.  Head = motor.head3 skull + face (bald), body = thick neck,
    huge trapezius, deltoids, chest down past the frame.  byaw = body yaw (default 0.55 * yaw)."""
    hd = Head(a=[(-1.0, .26), (-.96, .38), (-.86, .52), (-.72, .62), (-.56, .68), (-.36, .70), (-.12, .71), (.12, .72), (.35, .72), (.6, .69), (.8, .57), (.93, .36), (1.0, .08)], cheek=.03, socket=.05)
    hd.pose(cx, cy, s, yaw, pitch, roll, .10)
    sk = hd.skull(); fc = hd.face()
    by = .55 * yaw if byaw is None else byaw
    bd = Head(); bd.pose(cx, cy, s, by, pitch * .3, roll * .4, .06)
    k = shoulders
    half = [(.52, -.62, -.1), (.58, -.98, -.05), (.80, -1.12, -.2), (1.30, -1.30, -.35), (1.82, -1.52, -.45), (2.12, -1.78, -.35), (2.32, -2.15, -.2), (2.42, -2.7, 0.), (2.46, -3.6, 0.)]
    R = [(x * k if i > 1 else x, y, z) for i, (x, y, z) in enumerate(half)]
    L = [(-x, y, z) for x, y, z in R][::-1]
    body = bd.P3(np.array(R + [(2.46, -6, 0.), (-2.46, -6, 0.)] + L, float))
    body = spl(body, True, corners=(len(R) - 1, len(R), len(R) + 1, len(R) + 2), n=8)
    return dict(skull=sk, face=fc, body=body, head=hd, bodyh=bd)


def standin(cx, cy, s, yaw=0., pitch=0., roll=0., skin=1., tat=1., col0='#5c3a2c', col1='#8f8a8e', tatc='#8e1418', seed=0):
    """flat dark cel bust (stand-in for kr.kratos.draw) -> dict(layers=[premult RGBA], mask=alpha, geo=...).
    skin 0 -> col0 (tan, dark), 1 -> col1 (ash, dark): only so the k3 wipe can be judged.  A red band marks the tattoo side."""
    g = bust_outline(cx, cy, s, yaw, pitch, roll)
    c0, c1 = rgb(col0), rgb(col1); col = c0 * (1 - skin) + c1 * skin; sh = col * .62
    C = Cel(); lw = max(2., 5.0 * s / 690. * 2.2)
    C.fill(g['body'], col); C.clip(g['body'])
    hb = g['bodyh']; C.fill(hb.P3(np.array([(-3, -1.3, 0), (-.3, -1.0, 0), (.1, -1.6, .3), (-.4, -2.4, .3), (-1.4, -3.4, 0), (-3, -4, 0)])), sh)
    if tat > 0: C.fill(spl(hb.P3(np.array([(.30, -.70, .5), (.52, -.75, .5), (.62, -1.15, .5), (.80, -1.55, .4), (.70, -2.0, .4), (.42, -1.95, .5), (.44, -1.40, .5), (.30, -1.0, .5)])), True, n=6), tatc, tat)
    C.unclip(); outline(C, g['body'], lw, '#17131a', seed + 1)
    C.fill([g['skull'], g['face']], col)
    hd = g['head']; C.clip([g['skull'], g['face']])
    C.fill(hd.P3(np.array([(-1.2, 1.2, .2), (-.05, 1.2, .9), (-.12, .2, .95), (-.2, -.5, .9), (-.08, -1.2, .8), (-1.2, -1.2, 0)])), sh)
    if tat > 0: C.fill(spl(hd.P3(np.array([(.02, 1.05, .45), (.22, 1.02, .7), (.30, .40, .78), (.48, .10, .62), (.50, -.30, .52), (.40, -.80, .40), (.28, -.78, .5), (.30, -.32, .66), (.24, .14, .74), (.12, .55, .82)])), True, n=6), tatc, tat)
    for sg in (-1, 1):                                          # eye sockets + brow bar so the face reads
        q = hd.P(np.array([(sg * .14, .02), (sg * .26, .06), (sg * .42, .04), (sg * .42, -.04), (sg * .26, -.06), (sg * .14, -.04)]))
        C.fill(spl(q, True, n=5), '#1d1418', .85)
    C.fill(spl(hd.P(np.array([(-.20, -.50), (-.06, -.46), (.06, -.46), (.20, -.50), (.12, -.62), (.10, -.84), (0, -1.02), (-.10, -.84), (-.12, -.62)])), True, corners=(6,), n=5), '#141014')     # goatee
    C.unclip(); outline(C, g['face'], lw * .9, '#17131a', seed + 2); outline(C, g['skull'], lw, '#17131a', seed + 3)
    lay = C.layer()
    return dict(layers=[lay], mask=lay[..., 3].copy(), geo=g)


def light_bust(lay, key_dir=(1., -.2), key=('#ff9d3a', '#ffe0a0'), key_amt=1., fill_dir=(-1., -.3), fill='#4a5f96', fill_amt=.8, k=1.):
    """environment light on a character layer (premult RGBA): soft coloured key falloff + hard hot key edge + cool fill rim.
    key_dir / fill_dir = where the light comes FROM on screen (unit-ish), k = drawing scale (s / 230)."""
    kx, ky = key_dir; fx, fy = fill_dir
    o = rim(lay, -kx * 30 * k, -ky * 30 * k, key[0], .55 * key_amt, 8 * k)
    o = rim(o, -kx * 8 * k, -ky * 8 * k, key[1], .95 * key_amt, 1.0)
    if fill_amt > 0: o = rim(o, -fx * 10 * k, -fy * 10 * k, fill, .7 * fill_amt, 2.0 * k)
    return o


def over(img, lay, op=1.):
    return hizli.ustune(img, lay, op)
