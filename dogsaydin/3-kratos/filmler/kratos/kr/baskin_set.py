"""k14-k17 set: the village temple on the night of the raid (k14-k17).  One small Doric temple (metres: +X right, +Y away from the
camera, +Z up), drawn as flat cel faces lit by the fire (vertex colours from point lights, gradients across a face), ink edges, then a
gouache skin (mottle, flat dabs).  Any camera (Cam3: eye, yaw, pitch, focal), so every shot sees the same building:

    exterior: hexastyle front on a 3-step stylobate, fluted columns as dark silhouettes against the inferno inside the pronaos, the cella
              door blazing, frieze with triglyphs, the pediment, the roof burning; a stone plaza, rubble, cypresses and two burning houses
    interior: the cella floor (big worn slabs), the side walls, a fallen burning roof beam, broken roof tiles, the statue base, the door

Plates are built once per shot camera and cached by the shots (cache/k1x_*.npy).  Flames, smoke, embers are drawn per frame from the
fire lists returned here (screen polylines in plate px)."""
import math
from motor import hizli
import numpy as np, cv2
from motor.paint import rgb, f32, smooth, fbm, ramp, repaint, mottle, flat_dabs, grid
from motor.ink import Cel, spl
from motor.kit import outline
from motor.fx_core import h1

INK = '#1b0d10'
FIREC = rgb('#ff7a2a'); HOTC = rgb('#ffb45a'); AMB = rgb('#241826'); NIGHT = rgb('#1b1422')
STONE = '#9a8a7c'; STONE_D = '#6e6058'; MARBLE = '#b8aa9a'


class Cam3:
    """pinhole camera: eye (3,), yaw (rad, + turns right), pitch (rad, + looks up), focal px, principal point (cx, cy) in plate px"""
    def __init__(self, eye, yaw=0., pitch=0., f=1300., cx=960., cy=540.):
        self.e = np.asarray(eye, float); self.f, self.cx, self.cy = f, cx, cy
        cyw, syw, cp, sp = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)
        fw = np.array([syw * cp, cyw * cp, sp]); rt = np.array([cyw, -syw, 0.]); up = np.cross(rt, fw)
        self.R = np.stack([rt, up, fw])

    def cam(self, P): return (np.asarray(P, float) - self.e) @ self.R.T

    def __call__(self, P):
        q = self.cam(P); z = np.maximum(q[..., 2], .05)
        return np.stack([self.cx + self.f * q[..., 0] / z, self.cy - self.f * q[..., 1] / z], -1)

    def depth(self, P): return self.cam(P)[..., 2]

    def scale(self, P): return self.f / max(.05, float(self.depth(np.asarray(P, float))))

    def moved(self, dx=0., dy=0., dz=0.):
        """the same camera seeing the world shifted by (dx, dy, dz): place a building authored at the origin"""
        import copy
        c = copy.copy(self); c.e = self.e - np.array([dx, dy, dz]); return c


# ------------------------------------------------------------------ the temple (shared by every view)
TX, TY = 0., 0.                        # temple authored with its front centre at the origin; place it with Cam3.moved
COLX = [-5.5, -3.3, -1.1, 1.1, 3.3, 5.5]; CR0, CR1 = .58, .47; ZC0, ZC1 = 1.05, 7.25
Z_AR, Z_FR, Z_CO, Z_AP = 7.6, 8.4, 9.2, 11.7
CELLA = (TY + 3.2, TY + 15.)           # cella front wall .. back wall
LIGHTS_T = [((0., 2.4, 2.4), 3.2), ((-3.6, 2.2, 4.0), 2.0), ((3.8, 2.3, 4.5), 2.0), ((0., 3., 12.5), 1.6)]      # inside, under the roof, the roof (temple coords)


def lights_at(dx, dy, extra=()):
    return [((x + dx, y + dy, z), p) for (x, y, z), p in LIGHTS_T] + list(extra)


def fire_at(P, Nn, lights, falloff=6.5):
    out = np.zeros(3)
    for L, pw in lights:
        v = np.asarray(L) - P; d = np.linalg.norm(v) + 1e-6; nd = max(0., float(np.dot(Nn, v / d)))
        out += FIREC * pw / (1 + (d / falloff) ** 2) * (.06 + .94 * nd)
    return out


def shade_pt(alb, P, Nn, lights, cam, amb=1., haze=(30., 110.)):
    li = fire_at(P, Nn, lights) * 1.3; li = li / (1 + .45 * li)                       # soft shoulder: fire light never burns to yellow
    c = rgb(alb) * (AMB * amb + li)
    d = float(np.linalg.norm(np.asarray(P) - cam.e)); k = float(smooth(haze[0], haze[1], d)) * .55
    return np.clip(c * (1 - k) + rgb('#3a1c22') * k, 0, 1.0)


def face(C, cam, P, nn, alb, lights, amb=1., lw=1.2, ink=True, alpha=1., seed=0):
    """one flat face (world polygon), back-face culled; fire light falls off across it (gradient between the brightest and darkest corner)"""
    P = np.asarray(P, float); nn = np.asarray(nn, float); nn = nn / np.linalg.norm(nn)
    if np.dot(cam.e - P.mean(0), nn) <= 0: return None
    if (cam.depth(P) < .2).any(): return None
    Q = cam(P); cs = [shade_pt(alb, p, nn, lights, cam, amb) for p in P]; lv = [float(c.sum()) for c in cs]
    a, b = int(np.argmax(lv)), int(np.argmin(lv))
    if lv[a] - lv[b] > .05 and np.hypot(*(Q[a] - Q[b])) > 6: C.grad(Q, Q[a], Q[b], [(0, cs[a], alpha), (1, cs[b], alpha)])
    else: C.fill(Q, np.mean(cs, 0), alpha)
    if ink: C.line(np.vstack([Q, Q[:1]]), lw, INK, taper=(0, 0), seed=seed, alpha=.9)
    return Q


def box(C, cam, x0, x1, y0, y1, z0, z1, alb, lights, lw, amb=1., seed=0, top_amb=1.2):
    out = []
    for P, nn, am in (([(x0, y0, z0), (x0, y0, z1), (x1, y0, z1), (x1, y0, z0)], (0, -1, 0), amb), ([(x0, y0, z1), (x0, y1, z1), (x1, y1, z1), (x1, y0, z1)], (0, 0, 1), top_amb),
                      ([(x0, y1, z0), (x0, y1, z1), (x0, y0, z1), (x0, y0, z0)], (-1, 0, 0), amb * .7), ([(x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0)], (1, 0, 0), amb * .7),
                      ([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], (0, 0, -1), amb * .5)):
        q = face(C, cam, P, nn, alb, lights, am, lw, seed=seed); out.append(q)
    return out


def column(C, cam, x, y, lights, lw, seed=0, back_fire=1.):
    """fluted Doric column: front half as vertical cel bands (dark against the fire behind, hot rims on both edges), capital, flutes"""
    k = cam.scale((x, y, 4.)); nb = 9; ph = np.linspace(-math.pi / 2, math.pi / 2, nb + 1)
    lights = [(L_, pw * .4) for L_, pw in lights]                                       # backlit: the fronts stay dark
    to = cam.e[:2] - np.array([x, y])
    ang = math.atan2(to[1], to[0])                                                     # direction to the camera in plan
    cols = []
    for i in range(nb):
        a0, a1 = ang + ph[i], ang + ph[i + 1]; am = (a0 + a1) / 2; n3 = np.array([math.cos(am), math.sin(am), 0.])
        P = [(x + CR0 * math.cos(a0), y + CR0 * math.sin(a0), ZC0), (x + CR1 * math.cos(a0), y + CR1 * math.sin(a0), ZC1),
             (x + CR1 * math.cos(a1), y + CR1 * math.sin(a1), ZC1), (x + CR0 * math.cos(a1), y + CR0 * math.sin(a1), ZC0)]
        edge = abs(ph[i] + (ph[i + 1] - ph[i]) / 2) / (math.pi / 2)                       # 0 facing us .. 1 at the silhouette
        Q = cam(np.array(P)); c0 = shade_pt(STONE, np.array(P).mean(0), n3, lights, cam, .9)
        rimc = c0 + HOTC * back_fire * .55 * smooth(.62, .98, edge)                        # fire behind wraps round the edges
        C.fill(Q, np.clip(rimc, 0, 1.3)); cols.append(Q)
    L_ = np.vstack([cols[0][:2], cols[-1][2:]])
    sil = np.array([cols[0][0], cols[0][1], cols[-1][2], cols[-1][3]])
    for i in range(2, nb - 1, 1):                                                          # flutes
        C.line(np.vstack([cols[i][0], cols[i][1]]), lw * .5, INK, taper=(.15, .25), seed=seed + i, alpha=.45)
    C.line(np.vstack([cols[0][0], cols[0][1]]), lw * 1.3, INK, taper=(.05, .1), seed=seed + 20); C.line(np.vstack([cols[-1][3], cols[-1][2]]), lw * 1.3, INK, taper=(.05, .1), seed=seed + 21)
    # hot rim lines on both silhouettes (the fire behind)
    for j, (p, q) in enumerate(((cols[0][0], cols[0][1]), (cols[-1][3], cols[-1][2]))):
        C.line(np.vstack([p, q]) + [(1 if j == 0 else -1) * lw * 1.2, 0], lw * 1.4, '#ffb060', taper=(.25, .1), seed=seed + 30 + j, alpha=.65 * back_fire)
    # echinus + abacus
    a = np.linspace(ang - math.pi / 2, ang + math.pi / 2, 13)
    ech = np.vstack([cam(np.c_[x + CR1 * np.cos(a), y + CR1 * np.sin(a), np.full(13, ZC1)]), cam(np.c_[x + .72 * np.cos(a[::-1]), y + .72 * np.sin(a[::-1]), np.full(13, ZC1 + .24)])])
    C.fill(ech, shade_pt(STONE, np.array([x, y, ZC1]), np.array([0, -1, -.3]), lights, cam, .8)); outline(C, ech, lw, INK, seed + 40, press=.2)
    box(C, cam, x - .78, x + .78, y - .78, y + .78, ZC1 + .24, Z_AR, STONE, lights, lw, .85, seed + 41)
    return sil


def temple_ext(Cb, C, cam, lights, lw0=1.6):
    """the front of the temple.  Cb: the inside (cella wall, blazing door, antae, pronaos floor), C: steps, columns, entablature, pediment.
    -> dict(fires=[(base polyline px, height px, kind)], glow=[(px, r px, amt)]).  Kinds: 'roof' (behind the pediment), 'door' and
    'inner' (between Cb and C), 'rake' (on the raking cornices, in front)"""
    fires = []; glow = []
    sc = cam.scale((TX, TY, 5.)); lw = max(.9, lw0 * sc / 60.)
    yi0, yi1 = CELLA
    face(Cb, cam, [(-6.4, yi0, 1.05), (-6.4, yi0, Z_AR), (6.4, yi0, Z_AR), (6.4, yi0, 1.05)], (0, -1, 0), '#6a4436', lights, .8, lw)
    door = [(-1.6, yi0 - .02, 1.05), (-1.6, yi0 - .02, 5.6), (1.6, yi0 - .02, 5.6), (1.6, yi0 - .02, 1.05)]
    D = cam(np.array(door)); Cb.grad(D, (D[0] + D[3]) / 2, (D[1] + D[2]) / 2, [(0, '#fff0b0', 1.), (.45, '#ffb040', 1.), (1, '#e05a18', 1.)])
    Cb.line(np.vstack([D, D[:1]]), lw * 1.4, INK, taper=(0, 0), seed=3)
    fires.append((cam(np.array([(-1.5, yi0 + .4, 1.1), (0, yi0 + .6, 1.1), (1.5, yi0 + .4, 1.1)])), cam.scale((0, yi0, 1.)) * 3.6, 'door'))
    glow.append((D.mean(0), np.hypot(*(D[1] - D[0])) * 1.2, 1.))
    for xw in (-6.4, 6.4):                                                                   # antae (side walls of the pronaos)
        box(Cb, cam, xw - .5, xw + .5, TY + 1.2, yi0, 1.05, Z_AR, STONE_D, lights, lw, .8, 9)
    face(Cb, cam, [(-6.9, TY + .3, Z_AR), (6.9, TY + .3, Z_AR), (6.9, yi0, Z_AR), (-6.9, yi0, Z_AR)], (0, 0, -1), '#3a2420', lights, 1.2, lw * .6)   # pronaos ceiling
    # the cella's side walls and the long side of the entablature (seen only from an angle; culled from the front)
    for sg in (-1, 1):
        face(C, cam, [(sg * 6.0, yi0, 1.05), (sg * 6.0, yi0, Z_AR), (sg * 6.0, yi1, Z_AR), (sg * 6.0, yi1, 1.05)][::sg], (sg, 0, 0), '#5a4038', lights, .9, lw, seed=7 + sg)
    # stylobate: three steps
    for j in range(3):
        z0, z1 = j * .35, (j + 1) * .35; o = (2 - j) * .5
        box(C, cam, -7.6 + j * .5, 7.6 - j * .5, TY - o, TY + 16., z0, z1, STONE, lights, lw, 1., 12 + j, top_amb=1.3)
    # columns (far first), entablature, frieze with triglyphs, cornice, pediment
    for sg in (-1, 1):                                                                       # the long sides of the entablature
        xa, xb = sorted((sg * 6.0, sg * 6.6)); xc, xd = sorted((sg * 6.0, sg * 7.0))
        box(C, cam, xa, xb, TY + 1.4, yi1, Z_AR, Z_FR, STONE, lights, lw, .75, 77 + sg)
        box(C, cam, xa, xb, TY + 1.4, yi1, Z_FR, Z_CO, '#7a6a5e', lights, lw, .7, 78 + sg)
        box(C, cam, xc, xd, TY + 1.5, yi1 + .2, Z_CO, Z_CO + .32, STONE, lights, lw, .9, 79 + sg)
    order = sorted(COLX, key=lambda x: -abs(x - cam.e[0]))
    for i, x in enumerate(order): column(C, cam, TX + x, TY + .8, lights, lw, seed=60 + i * 7)
    box(C, cam, -6.6, 6.6, TY + .2, TY + 1.4, Z_AR, Z_FR, STONE, lights, lw, .75, 80)                # architrave
    box(C, cam, -6.6, 6.6, TY + .25, TY + 1.4, Z_FR, Z_CO, '#7a6a5e', lights, lw, .7, 81)           # frieze
    for i in range(13):                                                                     # triglyphs (dark) and metopes
        x = -6.35 + i * (12.7 / 12.)
        q = face(C, cam, [(x - .28, TY + .2, Z_FR + .02), (x - .28, TY + .2, Z_CO - .04), (x + .28, TY + .2, Z_CO - .04), (x + .28, TY + .2, Z_FR + .02)], (0, -1, 0), '#3a2a28', lights, .8, lw * .8, seed=90 + i)
        if q is not None:
            for u in (-.1, .1): C.line(cam(np.array([(x + u, TY + .19, Z_FR + .08), (x + u, TY + .19, Z_CO - .1)])), lw * .6, INK, taper=(.1, .1), seed=100 + i, alpha=.7)
    box(C, cam, -7.0, 7.0, TY - .15, TY + 1.5, Z_CO, Z_CO + .32, STONE, lights, lw, .9, 82)          # cornice
    tri = [(-7.0, TY - .1, Z_CO + .32), (0., TY - .1, Z_AP), (7.0, TY - .1, Z_CO + .32)]
    T = face(C, cam, tri, (0, -1, 0), '#4a3632', lights, .75, lw * 1.2, seed=84)                      # tympanum (dark)
    inner = [(-5.9, TY, Z_CO + .55), (0., TY, Z_AP - .45), (5.9, TY, Z_CO + .55)]
    face(C, cam, inner, (0, -1, 0), '#2e2224', lights, .7, lw * .8, seed=85)
    for sg in (-1, 1):                                                                       # raking cornices
        P = [(sg * 7.15, TY - .2, Z_CO + .28), (0., TY - .2, Z_AP + .02), (0., TY - .2, Z_AP + .38), (sg * 7.35, TY - .2, Z_CO + .62)]
        face(C, cam, P, (0, -1, 0), STONE, lights, .95, lw, seed=86 + sg)
    # the roof burns: a crown of fire behind the pediment (drawn behind it), tongues along both rakes (in front), fire inside the pronaos
    for sg in (-1, 1):
        rk = np.array([(sg * 6.6, TY + .2, Z_CO + .75), (sg * 3.3, TY + .2, (Z_CO + Z_AP) / 2 + .55), (sg * .4, TY + .2, Z_AP + .40)])
        fires.append((cam(rk), sc * 1.6, 'rake'))
    for j, (yy, ww) in enumerate(((TY + 2.5, 5.5), (TY + 6., 6.5), (TY + 10., 6.))):
        P = np.array([(-ww, yy, Z_AP - 1.6 + .2 * j), (-ww * .5, yy, Z_AP - .2), (0., yy, Z_AP + .5), (ww * .5, yy, Z_AP - .2), (ww, yy, Z_AP - 1.6 + .2 * j)])
        fires.append((cam(P), cam.scale((0., yy, Z_AP)) * (8.5 - 1.5 * j), 'roof'))
    glow.append((cam(np.array([(0., TY + 4., Z_AP + 1.)]))[0], sc * 6., 1.))
    for x in (-4.4, -2.2, 0., 2.2, 4.4):                                                      # fire inside between the columns
        fires.append((cam(np.array([(x - .8, TY + 2.6, 1.1), (x + .8, TY + 2.6, 1.1)])), sc * 3.0, 'inner'))
    return dict(fires=fires, glow=glow)


def plaza(C, cam, lights, xr=(-30, 30), y0=-6., y1=TY - 1.5, lw0=1.2, seed=0):
    """worn stone slabs from the camera to the steps, lit warm toward the temple; rubble and a few charred roof tiles"""
    r = np.random.default_rng(seed + 3)
    ys = [y0]
    while ys[-1] < y1: ys.append(ys[-1] + .9 + .015 * (ys[-1] - y0) ** 1.4)
    for j in range(len(ys) - 1):
        ya, yb = ys[j], ys[j + 1]; x = xr[0] + r.uniform(-1, 0); wd = 1.4 + .04 * (yb - y0)
        while x < xr[1]:
            w_ = wd * r.uniform(.7, 1.3); P = [(x, ya, 0), (x, yb, 0), (x + w_, yb, 0), (x + w_, ya, 0)]
            if cam.depth(np.array(P)).min() > .4:
                tone = str(r.choice(['#7c6a5e', '#74625a', '#857266', '#6a5a52']))
                face(C, cam, P[::-1], (0, 0, 1), tone, [(L_, pw * .55) for L_, pw in lights], .8, max(.6, lw0 * cam.scale(np.mean(P, 0)) / 90.), seed=abs(seed + j * 31 + int(x)))
            x += w_


def cypress(C, cam, x, y, hgt, lights, seed=0):
    k = cam.scale((x, y, hgt / 2)); v = np.linspace(0, 1, 16); wd = hgt * .085
    prof = wd * np.sin(np.pi * np.clip(v * .92 + .04, 0, 1)) ** .7 * (1 - .5 * v)
    P = cam(np.vstack([np.c_[x - prof, np.full(16, y), v * hgt], np.c_[x + prof, np.full(16, y), v * hgt][::-1]]))
    P = spl(P, True, corners=(15, 16), n=4); col = rgb('#141a16') + fire_at(np.array([x, y, hgt * .4]), np.array([0, -1., 0]), lights) * .06
    C.fill(P, col); C.line(np.vstack([P, P[:1]]), max(.7, 1.4 * k / 60), INK, taper=(0, 0), seed=seed, alpha=.9)


def house(C, cam, x, y, w, d, h, lights, burn=1., seed=0):
    """a small white-washed house with a terracotta roof, burning (front + side + roof), flames returned for the shot"""
    lw = max(.7, 1.6 * cam.scale((x, y, h)) / 60.); x0, x1, y0, y1 = x - w / 2, x + w / 2, y - d / 2, y + d / 2
    sgx = 1. if cam.e[0] > x else -1.; xs_ = x1 if sgx > 0 else x0
    face(C, cam, [(x0, y0, 0), (x0, y0, h), (x1, y0, h), (x1, y0, 0)], (0, -1, 0), '#d8c8b0', lights, 1.0, lw, seed=seed)
    face(C, cam, [(xs_, y1, 0), (xs_, y1, h), (xs_, y0, h), (xs_, y0, 0)] if sgx > 0 else [(xs_, y0, 0), (xs_, y0, h), (xs_, y1, h), (xs_, y1, 0)], (sgx, 0, 0), '#c8b8a0', lights, .7, lw, seed=seed + 1)
    rh = 1.4; face(C, cam, [(x0 - .3, y0 - .3, h - .1), (x0 - .3, y, h + rh), (x1 + .3, y, h + rh), (x1 + .3, y0 - .3, h - .1)], (0, -rh, d / 2), '#8a3a26', lights, .8, lw, seed=seed + 2)
    r = np.random.default_rng(seed)
    for i in range(2):
        u = .3 + .4 * i; wq = cam(np.array([(x0 + w * u - .35, y0 - .02, 1.0), (x0 + w * u - .35, y0 - .02, 2.1), (x0 + w * u + .35, y0 - .02, 2.1), (x0 + w * u + .35, y0 - .02, 1.0)]))
        C.fill(wq, '#ff9a3a' if burn > 0 else '#1a0e12'); C.fill(np.array([wq[0], wq[0] * .6 + wq[1] * .4, wq[3] * .6 + wq[2] * .4, wq[3]]), '#ffd890' if burn > 0 else '#1a0e12')
    return (cam(np.array([(x0 + .3, y, h + rh - .1), (x1 - .3, y, h + rh - .1)])), cam.scale((x, y, h)) * 3.2 * burn, 'house')


def sky_plate(cam, PW, PH, seed=4, glow_at=None, horizon_glow=1.):
    """night sky lit from below by the fire: dark violet-black up high, maroon to orange toward the horizon behind the temple,
    big smoke banks with burning undersides (painted)"""
    x, y = grid(PH, PW); hz = cam.cy + cam.f * math.tan(math.asin(float(cam.R[2, 2])))         # horizon line (plate px)
    n = fbm(PH, PW, (420, 170, 70, 28), (1, .6, .4, .25), seed, aspect=2.2)
    t = np.clip((y - (hz - 700)) / 700. + .05 * n, 0, 1.2)
    g = ramp(t, [(0, '#0c0912'), (.45, '#161020'), (.70, '#2e1420'), (.86, '#5e2018'), (.97, '#a03c18'), (1.1, '#d0601c')])
    m = fbm(PH, PW, (320, 130, 50), (1, .55, .3), seed + 4, aspect=1.6)
    sm = smooth(-.15, .65, m - .30 + .30 * smooth(hz - 150, hz - 800, y))
    b6 = cv2.GaussianBlur(sm, (0, 0), 7); under = np.clip(b6 - np.roll(b6, -30, 0), 0, 1) * 3.0; low = smooth(hz - 900, hz - 100, y) ** 1.6
    sc = ramp(np.clip(low, 0, 1), [(0, '#100a10'), (.6, '#2a1018'), (1, '#5a1e18')])
    g = g * (1 - sm[..., None] * .85) + sc * sm[..., None] * .85
    g = g + (np.clip(under, 0, 1) * (.06 + .60 * low))[..., None] * rgb('#ff7a2a') * .5
    if glow_at is not None:
        for (gx, gy), rr, amt in glow_at:
            rr = min(rr, 420.); g = g + (np.exp(-((x - gx) ** 2 + ((y - gy) * 1.2) ** 2) / (2 * rr ** 2)) * .32 * amt * horizon_glow)[..., None] * rgb('#ff5a1a')
    return repaint(np.clip(g, 0, 1.3), (30, 14, 7), seed=seed, density=.9, jit=(.006, .02, .02))


def finish_cel(L, seed=0, dabs=.04):
    """gouache skin on a premultiplied cel layer: pigment mottle + flat dabs under the alpha"""
    a = L[..., 3:4]; col = np.clip(L[..., :3] / np.maximum(a, 1e-3), 0, 1.2)
    col = mottle(np.clip(col, 0, 1), .045, 21 + seed); col = flat_dabs(col, 80, 7 + seed, dabs)
    return np.dstack([col * a, a[..., 0]]).astype(f32)


def paint_skin(L, seed=0, sizes=(9, 4), op=.55):
    """light repaint of a cel layer (keeps ink where it is: half-strength strokes, label = alpha)"""
    a = L[..., 3:4]; col = np.clip(L[..., :3] / np.maximum(a, 1e-3), 0, 1.2)
    lab = (a[..., 0] > .5).astype(np.int32)
    rp = repaint(np.clip(col, 0, 1.2), sizes, seed=seed + 5, lab=lab, density=1.0, jit=(.004, .012, .014), op=.85, dry=.10, aspect=3.0)
    col = col * (1 - op) + rp * op
    return np.dstack([np.clip(col, 0, 1.3) * a, a[..., 0]]).astype(f32)


# ------------------------------------------------------------------ the exterior plate for one camera
def far_band(C, cam, lights, seed=0, x_span=(-90, 90), y_far=(55, 95)):
    """the rest of the village and the hills at the horizon: dark hill line, house silhouettes, a few burning (flames returned), cypresses"""
    r = np.random.default_rng(seed + 11); fires = []
    xs = np.linspace(x_span[0] * 2, x_span[1] * 2, 90); yh = 180.
    zt = 9 + 6 * np.sin(xs / 37. + 1.) + 4 * np.sin(xs / 13. + 2.) + 2 * np.sin(xs / 5.)
    P = cam(np.vstack([np.c_[xs, np.full(90, yh), zt], [[xs[-1], yh, -30], [xs[0], yh, -30]]])); C.fill(P, '#24121a')
    items = []
    for i in range(46):
        x = r.uniform(*x_span); y = r.uniform(*y_far); items.append((y, 'h', x))
    for i in range(16):
        x = r.uniform(*x_span); y = r.uniform(y_far[0] - 15, y_far[1]); items.append((y, 'c', x))
    items.sort(key=lambda q: -q[0])
    for y, kind, x in items:
        q = cam.cam(np.array([x, y, 2.]))
        if q[2] < 1 or abs(q[0] / q[2]) > 1.4: continue
        if kind == 'h':
            burn = 1. if r.random() < .22 else 0.
            fi = house(C, cam, x, y, r.uniform(5, 8), r.uniform(5, 7), r.uniform(3, 5.5), lights, burn, seed=abs(int(x * 10)) + 7)
            if burn: fires.append(fi)
        else: cypress(C, cam, x, y, r.uniform(8, 12), lights, seed=abs(int(x * 10)))
    return fires


def rubble(C, cam, lights, n=40, seed=0, area=((-8, 8), (-1.5, 9))):
    """broken roof tiles and stone bits on the plaza (terracotta shards, a few dark)"""
    r = np.random.default_rng(seed + 21)
    for i in range(n):
        x = r.uniform(*area[0]); y = r.uniform(*area[1]); s_ = r.uniform(.12, .45); a = r.uniform(0, math.pi)
        pts = [(x + s_ * math.cos(a + t) * r.uniform(.6, 1.), y + s_ * .6 * math.sin(a + t) * r.uniform(.6, 1.), 0.02) for t in np.linspace(0, 2 * math.pi, 6, endpoint=False)]
        top = [(p[0], p[1], .08 + .06 * r.random()) for p in pts]
        if cam.depth(np.array(top)).min() < .5: continue
        col = '#8a3a26' if r.random() < .6 else '#5a4a44'
        Q = cam(np.array(top)); C.fill(Q, shade_pt(col, np.mean(top, 0), np.array([0, 0, 1.]), lights, cam, 1.1))
        C.line(np.vstack([Q, Q[:1]]), max(.6, cam.scale(np.mean(top, 0)) / 110.), INK, taper=(0, 0), seed=seed + i, alpha=.8)


def ext_plate(cam, PW, PH, place=(0., 14.), extra=(), seed=0, sky_seed=4):
    """-> dict(far=RGB (sky, hills, the rest of the village), back=premult RGBA (inside the pronaos), front=premult RGBA (plaza, rubble,
    steps, columns, entablature, pediment), fires, glow) at (PH, PW)"""
    tcam = cam.moved(*place); lights = lights_at(*place, extra)
    Cf = Cel(PW, PH); ffires = far_band(Cf, cam, lights, seed)
    Cb = Cel(PW, PH); Cs = Cel(PW, PH)
    plaza(Cs, cam, lights, xr=(-40, 40), y0=cam.e[1] + .6, y1=place[1] + 30, seed=seed)
    rubble(Cs, cam, lights, 46, seed, area=((-9, 9), (cam.e[1] + 1.5, place[1] - 1.2)))
    llocal = [((x - place[0], y - place[1], z), pw) for (x, y, z), pw in lights]
    info = temple_ext(Cb, Cs, tcam, llocal)
    sky = sky_plate(cam, PW, PH, sky_seed, glow_at=info['glow'])
    F = finish_cel(Cf.layer(PH, PW), seed + 1); far = hizli.ustune(sky, F)
    return dict(far=far.astype(f32), back=finish_cel(Cb.layer(PH, PW), seed + 3), front=finish_cel(Cs.layer(PH, PW), seed + 2),
                fires=info['fires'] + ffires, glow=info['glow'])


# ------------------------------------------------------------------ the interior: inside the burning cella (k14 background, k15)
LIGHTS_I = [((0., 13.2, 1.4), 3.0), ((-4.8, 8., 2.2), 2.4), ((4.6, 10.5, 2.2), 2.2), ((-.6, 6.2, .9), 2.8), ((0., 10., 6.2), 2.0)]
IN_X, IN_Y, IN_Z = 5.6, 14., 6.6                      # half width, back wall, ceiling (floor at z 0, the cella door behind the camera)


def beam(C, cam, p0, p1, w, h, alb, lights, lw, seed=0, z0=0., z1=None):
    """a squared timber from p0 to p1 (floor xy); its bottom at z0 (p0 end) .. z1 (p1 end)"""
    z1 = z0 if z1 is None else z1
    p0, p1 = np.array(p0, float), np.array(p1, float); d = p1 - p0; d /= np.linalg.norm(d); n = np.array([-d[1], d[0]])
    a0, a1, b0, b1 = p0 + n * w / 2, p1 + n * w / 2, p0 - n * w / 2, p1 - n * w / 2
    V = lambda p, z: (p[0], p[1], z)
    faces = [([V(a0, z0 + h), V(a1, z1 + h), V(b1, z1 + h), V(b0, z0 + h)], (0, 0, 1)),
             ([V(a0, z0), V(a1, z1), V(a1, z1 + h), V(a0, z0 + h)], (n[0], n[1], 0)),
             ([V(b0, z0), V(b0, z0 + h), V(b1, z1 + h), V(b1, z1)], (-n[0], -n[1], 0)),
             ([V(a0, z0), V(a0, z0 + h), V(b0, z0 + h), V(b0, z0)], (-d[0], -d[1], 0)),
             ([V(a1, z1), V(b1, z1), V(b1, z1 + h), V(a1, z1 + h)], (d[0], d[1], 0))]
    out = []
    for P, nn in faces:
        q = face(C, cam, P, nn, alb, lights, .8, lw, seed=seed)
        if q is not None: out.append(q)
    return out


def statue(C, cam, x, y, lights, lw, seed=0):
    """the cult statue at the back: a pedestal and a robed goddess with a shield and a spear, dark bronze against the fire"""
    box(C, cam, x - 1.1, x + 1.1, y - .7, y + .7, 0., 1.1, STONE_D, lights, lw, .8, seed)
    z0 = 1.1; P = lambda pts: cam(np.array([(x + u, y, z0 + v) for u, v in pts]))
    robe = P([(-.55, 0), (-.42, 1.6), (-.36, 2.6), (-.30, 2.95), (.30, 2.95), (.38, 2.6), (.44, 1.6), (.58, 0)])
    head = P([(-.17, 2.95), (-.20, 3.25), (-.10, 3.45), (.10, 3.45), (.20, 3.25), (.17, 2.95)])
    helm = P([(-.22, 3.30), (-.05, 3.75), (.25, 3.62), (.20, 3.32)])
    shield = P([(.30 + .5 * math.cos(t), 1.35 + .62 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 18, endpoint=False)])
    bronze = shade_pt('#4a3a2c', np.array([x, y, 2.5]), np.array([0, -1., 0]), lights, cam, .7)
    for Q in (robe, head, helm):
        C.fill(spl(Q, True, n=4), bronze); C.line(np.vstack([Q, Q[:1]]), lw, INK, taper=(0, 0), seed=seed + 3)
    C.fill(shield, bronze * 1.15); C.line(np.vstack([shield, shield[:1]]), lw, INK, taper=(0, 0), seed=seed + 4)
    sp = P([(-.62, -.1), (-.62, 4.3)]); C.line(sp, lw * 2.2, '#2a2018', taper=(0, .2), seed=seed + 5)
    C.line(P([(-.66, 4.05), (-.62, 4.45), (-.58, 4.05)]), lw * 2, '#2a2018', taper=(0, 0), seed=seed + 6)
    for Q in (robe, shield):                                                           # fire behind: hot edges
        C.line(np.vstack([Q, Q[:1]]) + [1.2 * lw, 0], lw * 1.3, '#ffb060', taper=(.2, .2), seed=seed + 7, alpha=.5)


def int_plate(cam, PW, PH, seed=15, beam_at=((-4.0, 6.8), (-.4, 9.4))):
    """-> dict(back=RGB (walls, ceiling, statue, floor), front=premult RGBA (columns, fallen beam, rubble), fires, glow, lights)"""
    L = LIGHTS_I; lw0 = 1.4; Cb = Cel(PW, PH); Cf = Cel(PW, PH); fires = []
    lwf = lambda P: max(.7, lw0 * cam.scale(np.mean(np.asarray(P, float), 0)) / 70.)
    # back: the sky through the burnt roof, walls, the ceiling's cross beams, the floor
    Cb.fill(np.array([(0, 0), (PW, 0), (PW, PH), (0, PH)], float), '#1a0c10')
    W_ = [(-IN_X, IN_Y, 0), (-IN_X, IN_Y, IN_Z), (IN_X, IN_Y, IN_Z), (IN_X, IN_Y, 0)]
    face(Cb, cam, W_, (0, -1, 0), '#7a5444', L, .9, lwf(W_), seed=seed)
    for sg in (-1, 1):
        P = [(sg * IN_X, cam.e[1] - 1, 0), (sg * IN_X, cam.e[1] - 1, IN_Z), (sg * IN_X, IN_Y, IN_Z), (sg * IN_X, IN_Y, 0)]
        face(Cb, cam, P if sg < 0 else P[::-1], (-sg, 0, 0), '#6e4a3e', L, .85, lwf(P), seed=seed + 1 + sg)
        for yy in np.arange(1.5, IN_Y, 2.6):                                                 # dark frieze band + pilasters on the side walls
            Q = [(sg * (IN_X - .02), yy, 0), (sg * (IN_X - .02), yy, IN_Z), (sg * (IN_X - .02), yy + .5, IN_Z), (sg * (IN_X - .02), yy + .5, 0)]
            face(Cb, cam, Q if sg < 0 else Q[::-1], (-sg, 0, 0), '#5e3e34', L, .8, lwf(Q), seed=seed + 5 + int(yy))
    Cl = [(-IN_X, cam.e[1] - 1, IN_Z), (IN_X, cam.e[1] - 1, IN_Z), (IN_X, IN_Y, IN_Z), (-IN_X, IN_Y, IN_Z)]
    face(Cb, cam, Cl, (0, 0, -1), '#2a1812', L, .6, lwf(Cl), seed=seed + 9)
    hole = cam(np.array([(-3.2, 6.5, IN_Z), (2.8, 6.0, IN_Z), (3.4, 12.5, IN_Z), (-2.6, 12.8, IN_Z)]))
    Cb.grad(hole, hole[:2].mean(0), hole[2:].mean(0), [(0, '#5a2016', 1.), (.6, '#c0501c', 1.), (1, '#ff9a3a', 1.)])
    for yy in (2., 4.6, 7.2, 9.8, 12.4):                                                    # charred cross beams under the ceiling
        box(Cb, cam, -IN_X, IN_X, yy - .25, yy + .25, IN_Z - .55, IN_Z, '#3a2a22', L, lwf([(0, yy, IN_Z)]), .7, seed + 20 + int(yy))
    plaza(Cb, cam, L, xr=(-IN_X, IN_X), y0=cam.e[1] + .42, y1=IN_Y, seed=seed)
    for x in (-4.2, 4.2):                                                                   # wall fires (hangings, furniture)
        fires.append((cam(np.array([(x, 3.5 + 6 * (x > 0), 0.), (x * .98, 6. + 6 * (x > 0), 0.), (x * .96, 8.5 + 4 * (x > 0), 0.)])), cam.scale((x, 7., 1.)) * 2.4, 'wall'))
    fires.append((cam(np.array([(-4.5, IN_Y - .4, 0.), (-1.6, IN_Y - .5, 0.), (1.6, IN_Y - .5, 0.), (4.5, IN_Y - .4, 0.)])), cam.scale((0, IN_Y, 1.)) * 3.0, 'wall'))
    fires.append((cam(np.array([(-2.6, 9.5, IN_Z - .2), (0., 9.0, IN_Z), (2.4, 9.6, IN_Z - .2)])), cam.scale((0, 9.3, IN_Z)) * 2.6, 'roof'))
    # front: rubble, the statue, interior columns (far first), the fallen burning beam
    rubble(Cf, cam, L, 70, seed, area=((-IN_X + .4, IN_X - .4), (cam.e[1] + 2.2, IN_Y - 1)))
    items = [(12.6, 'statue', None)] + [(y, 'col', x) for x in (-3.6, 3.6) for y in (5.2, 9.4)] + [(np.mean([beam_at[0][1], beam_at[1][1]]), 'beam', None)]
    ccam = cam.moved(0., 0., -1.05)
    for y, kind, x in sorted(items, key=lambda q: -q[0]):
        if kind == 'statue': statue(Cf, cam, 0., 12.6, L, lwf([(0, 12.6, 2)]), seed + 40)
        elif kind == 'col': column(Cf, ccam, x, y, [((a, b, c + 1.05), p) for (a, b, c), p in L], lwf([(x, y, 3)]), seed=seed + 50 + int(y * 3 + x))
        else:
            (x0, y0), (x1, y1) = beam_at
            beam(Cf, cam, (x0, y0), (x1, y1), .55, .52, '#3e2c24', L, lwf([((x0 + x1) / 2, (y0 + y1) / 2, .2)]), seed + 60, z0=0., z1=1.3)
            E = cam(np.array([(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, .52 + 1.3 * u) for u in np.linspace(.08, .95, 9)]))
            for j in range(3):                                                              # glowing cracks in the charred top
                Cf.line(E + [0, 2 * j - 2], max(1., lwf([(x0, y0, 0)]) * .8), '#ff7a2a', taper=(.4, .4), seed=seed + 70 + j, alpha=.7)
            fires.append((E, cam.scale(((x0 + x1) / 2, (y0 + y1) / 2, .5)) * .9, 'beam'))
    fires.append((cam(np.array([(-.9, 12.6, 1.12), (0., 12.4, 1.12), (.9, 12.6, 1.12)])), cam.scale((0, 12.6, 2.)) * 2.2, 'statue'))
    back = finish_cel(Cb.layer(PH, PW), seed + 1)
    return dict(back=back[..., :3].astype(f32), front=finish_cel(Cf.layer(PH, PW), seed + 2), fires=fires, glow=[(hole.mean(0), 500., 1.)])
