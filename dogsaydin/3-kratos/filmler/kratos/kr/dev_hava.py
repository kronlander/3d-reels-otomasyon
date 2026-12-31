"""k18: the air round the colossal Ares: what makes him a hundred metres tall.  Haze that thickens toward his waist, smoke banks lit from
below, tiny birds, smoke that leaves the dying mane, and the stone and dust where his forearm lands behind the roofs."""
import math
import numpy as np, cv2
from motor import W, H
from motor.paint import rgb, f32, smooth, fbm
from motor.ink import Cel
from motor.karakter import rim
from motor.fx_core import h1, noise
from motor.fx_break import puffs, billow, debris, dust_skirt, smoke_burst
from kr.dev_poz import ez

SMOKE = dict(lit='#6a3f36', mid='#4a2e34', dark='#38242c', ink='#120a0e')
DUST = dict(lit='#c87a4a', mid='#74432f', dark='#3e2224', ink='#1c0d10')
ROCK = dict(lit='#a85e3a', mid='#54302a', dark='#24141a', ink='#140a0c')
_G = {}


def tex():
    if 't' not in _G: q = fbm(H // 2, W, (300, 110, 42), (1, .55, .28), 55, aspect=2.6); q = q - q.mean(); _G['t'] = np.clip(q / (2.2 * q.std()), -1, 1).astype(f32)
    return _G['t']


def mirror(u, n):
    """texture coordinate folded back and forth: the noise does not tile, so a plain wrap shows a seam"""
    q = np.mod(u, 2. * n); return np.where(q > n, 2. * n - q, q).astype(f32)


def haze(body, o, Y, f):
    """distance on his lower body: the glow of the city between him and us (the hand that reaches over the roofs stays clear)"""
    z = o['g'].down((o['g'].zb * (o['g'].tb >= 0)).astype(f32)); near = smooth(1.10, 1.22, z)
    h = (.05 + .60 * smooth(450, 610, Y)) * (1 - .85 * near) * (1 - .25 * smooth(0, 1, o['ps']['a2'])); col = rgb('#8e3c26') * (1 - smooth(420, 600, Y)[..., None] * .0)
    out = body.copy(); out[..., :3] = body[..., :3] * (1 - h[..., None]) + col * h[..., None] * body[..., 3:4]; return out


def banks(img, f, X, Y, k, a):
    """two smoke banks drifting across his waist, their undersides lit by the fires"""
    T = tex(); t = f / 24.; out = img
    for y0, amp, sp, col, lt, op, sd in ((520., 44., 26., '#5a2a26', '#c0592e', .62, 0), (556., 34., -40., '#48201f', '#e0702f', .78, 190)):
        u = mirror(X + sp * t + 400 + sd * 3, W - 1); v = mirror((Y - y0) * .9 + 160 + sd, H // 2 - 1); n = cv2.remap(T, u, v, cv2.INTER_LINEAR)
        edge = y0 + amp * 1.5 * cv2.remap(T, u, np.full_like(u, 40. + sd), cv2.INTER_LINEAR); d = Y - edge; al = smooth(-6, 34, d + 26 * n) * smooth(170, 60, d) * op; c = rgb(col) + (rgb(lt) - rgb(col)) * smooth(18, 110, d + 30 * n)[..., None]
        out = out * (1 - al[..., None]) + c * al[..., None]
    return out


def birds(img, f, w, k, behind):
    """crows thrown up by the fire, wheeling round him: tiny"""
    C = Cel(); t = f / 24.
    for i in range(15):
        if (h1(i, 1) > .45) != behind: continue
        side = -1 if i % 2 else 1; cx = w[0] + side * (250 + 330 * h1(i, 2)); cy = 130 + 330 * h1(i, 3); a = 2 * math.pi * h1(i, 4) + side * t * (.9 + .6 * h1(i, 5)); rx, ry = 60 + 70 * h1(i, 6), 18 + 22 * h1(i, 7)
        x, y = cx + rx * math.cos(a), cy + ry * math.sin(a); vx = -rx * math.sin(a) * side; s = (8. + 7. * h1(i, 8)) * (1.25 if not behind else 1.) * k; fl = math.sin(2 * math.pi * (3.2 + 1.2 * h1(i, 9)) * t + 6 * h1(i, 10)); d = 1 if vx > 0 else -1
        up = .75 * fl; P = np.array([(-1.0, -.55 * up - .12), (-.52, -.62 * up - .02), (0, .0), (.52, -.62 * up - .02), (1.0, -.55 * up - .12), (.55, -.40 * up + .10), (.12, .20), (.0, .42), (-.12, .20), (-.55, -.40 * up + .10)]) * s + [x, y]; P[:, 0] += d * .25 * s * np.array([-1, .3, 0, .3, -1, -.2, 0, 0, 0, -.2])
        C.fill(P, '#140a10', 1.)
    L = rim(C.layer(), 0, -1.2, '#ff8a3a', .7, .4); return img * (1 - L[..., 3:4]) + L[..., :3]


def trail(img, shot, f):
    """smoke born at the crown while the fire dies: every puff starts where the head was and rises, so the fall leaves an arc"""
    I = shot.I
    if f < I + 5: return img
    C = Cel(W // 2, H // 2, ss=1); C0 = shot.cams(f)['ares']
    for j, fb in enumerate(np.arange(I + 5., f, 1.)):
        tq = (f - fb) / 24.; _, cam, ps = shot.pose(fb); p = C0.spt(cam(ps['eye'] + ps['R'] @ np.array([.10, .95, -.35]))); s = 34 + 92 * tq + 14 * h1(j, 3)
        P = billow(tq + .10, p[0] / 2 + 10 * (h1(j, 1) - .5) + 16 * tq, p[1] / 2 - 46 * tq, s, 90 + j, 6, 1.5, 1., 2.6, 1., 0., 2); puffs(C, P, SMOKE, (.25, .95), 1., 90 + j, ink=False, curls=False, lit=.7, tone=.95)
    L = cv2.GaussianBlur(cv2.resize(C.rgba(), (W, H), interpolation=cv2.INTER_LINEAR), (0, 0), 1.2); op = .88
    return img * (1 - L[..., 3:4] * op) + L[..., :3] * op


def impact(img, f, f0, shot):
    """stone and dust thrown up behind the near roofs where the forearm lands"""
    if f < f0: return img
    c = shot.cams(f)['v0']; st, cam, ps = shot.pose(f0); from kr import dev_ares as DA
    P = ps['R'] @ np.asarray(ps['arms'][1]['W']) + ps['t']; x = float(cam(P)[0]); y = 566.; C = Cel(); t0 = f0 / 24.
    t0 = t0 - 2.2 / 24; smoke_burst(C, f, x, y + 10, 104, 31, n=10, ang=(-math.pi * .97, -math.pi * .03), speed=560., life=2.3, pal=DUST, light=(-.3, .95), step=1, lw=1.5, lobes=7, t0=t0)
    debris(C, f, (x, y - 8), n=30, seed=8, speed=(300, 900), ang=(-math.pi * .88, -math.pi * .12), size=(3, 20), grav=1300., step=1, pal=ROCK, spread=(110, 8), light=(-.2, .85, .5), t0=t0, lw=1.3, streak='#ffb070')
    L = C.layer(); return img * (1 - L[..., 3:4]) + L[..., :3]
