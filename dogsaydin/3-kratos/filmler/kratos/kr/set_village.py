"""k3 set: a Greek village burning at night, seen from a terrace above it (Kratos stands on the terrace, the village falls away behind him).
Metres, +X right, +Y forward, +Z up; camera on the terrace at z = 7.  White-washed houses with terracotta roofs on a slope, cypresses, a hill
village at the back, smoke banks lit orange from below.  Houses are cel faces lit by the burning ones (flat per face, ink outlines, tile
courses), painted skin on top; cached as cache/k3_*.npy.  Flames, smoke, embers, ash are per frame (kshots/k3.py)."""
import math
import numpy as np, cv2
from motor import W, H
from motor.paint import rgb, f32, smooth, fbm, ramp, repaint, mottle, flat_dabs, grid
from motor.ink import Cel, spl
from motor.kit import outline
from motor.fx_core import h1
from .set_kit import M, PW, PH

EYE = np.array([0., 0., 7.0]); FOC = 1100.; CX, CY = 960. + M, 470. + M
INK = '#1b0d10'
FIREC = rgb('#ff7a2a'); AMB = rgb('#2c1c2c'); HAZE = rgb('#7a2e22')


def proj(P):
    P = np.asarray(P, float); d = P - EYE
    return np.stack([CX + FOC * d[..., 0] / d[..., 1], CY - FOC * d[..., 2] / d[..., 1]], -1)


def ground(y):
    """the village slope: flat below the terrace, rising to the hill at the back"""
    y = np.asarray(y, float); return 1.2 * np.clip((y - 30) / 60, 0, None) ** 1.6 + .03 * y


# ------------------------------------------------------------------ layout
def layout(seed=12):
    """houses [x, y, w, d, h, ridge_axis, burning 0..1, seed, storeys, roof 'pitch'|'flat', pitch, collapsed],
    cypresses [(x, y, hgt)], fire lights [(pos3, power)]"""
    r = np.random.default_rng(seed); r2 = np.random.default_rng(seed + 101); hs = []
    rows = [16, 22, 29, 37, 46, 56, 68, 82, 98, 116]
    for j, y in enumerate(rows):
        span = y * 1.05 + 8; n = int(span * 2 / (7.5 + j * .6))
        for i in range(n):
            x = -span + (i + .5 + r.uniform(-.25, .25)) * span * 2 / n; yy = y + r.uniform(-2.5, 2.5)
            if abs(x) < 3.5 + y * .05 and y < 40: continue                               # a lane down the middle near the terrace
            if r.random() < .12: continue
            w = r.uniform(5, 8.5); d = r.uniform(4.5, 7); h = r.uniform(3.4, 5.6) * (1.25 if r.random() < .25 else 1.)
            near = y < 30; st = 1 if near or r2.random() > .45 else 2
            h = r2.uniform(2.9, 3.4) if st == 1 else r2.uniform(5.3, 6.3); w = w * (.85 if st == 2 else 1.)
            rk = 'flat' if r2.random() < .24 else 'pitch'; pitch = float(r2.choice([.16, .22, .30] if near else [.16, .24, .34, .48, .58]))
            hs.append([x, yy, w, d, h, int(r.random() < .5), 0., int(r.integers(1 << 20)), st, rk, pitch, 0])
    # chosen fires: big ones right and left in the mid-ground, a cluster on the far slope; two have lost their roofs
    def burn(px, py, k, col=0):
        j = int(np.argmin([(q[0] - px) ** 2 + (q[1] - py) ** 2 for q in hs])); hs[j][6] = k; hs[j][11] = col
        if not col: hs[j][9] = 'pitch'
        return j
    big = [burn(17, 24, 1.0, 1), burn(-18, 25, .85), burn(6, 47, .8), burn(-7, 58, .7, 1), burn(22, 70, .7), burn(-30, 84, .6), burn(10, 100, .6), burn(-12, 36, .5), burn(36, 44, .6), burn(-44, 60, .55)]
    cy_ = []
    for k in range(34):
        x = r.uniform(-70, 70); y = r.uniform(17, 100)
        if abs(x) < 4 + y * .05 and y < 35: continue
        cy_.append((x, y, r.uniform(8, 12)))
    lights = []
    for q in hs:
        if q[6] > 0: lights.append((np.array([q[0], q[1], ground(q[1]) + q[4] + 3.0]), 2.2 * q[6] * (q[2] / 6.5)))
    return hs, cy_, lights


def fire_at(P, Nn, lights):
    out = np.zeros(3)
    for L, pw in lights:
        v = L - P; d = np.linalg.norm(v); nd = max(0., float(np.dot(Nn, v / d)))
        out += FIREC * pw / (1 + (d / 7.5) ** 2) * (.10 + .90 * nd)
    return out


def shade(alb, P, Nn, lights, depth, amb=1.15):
    c = rgb(alb) * (AMB * amb + fire_at(P, Nn, lights) * 1.35)
    k = 1 - math.exp(-max(0., depth - 20) / 90.); return np.clip(c * (1 - k) + HAZE * k * .55, 0, 1.2)


# ------------------------------------------------------------------ drawing
AMBK = dict(front=1.15, side=.62, roof=1.0, roofb=.8, gable=.9, top=1.3, inner=.45)
ORDER = dict(inner=-1, front=0, side=0, top=1, gable=1, roofb=2, roof=3)


def _jag(r, n, amt):
    d = r.uniform(.2, 1., n) * amt; d[0] = d[-1] = 0; d[1:-1] += amt * .3 * (np.arange(1, n - 1) % 2); return d


def house(C, q, lights, cel_lw=1.0):
    """one house -> fire info (ridge/interior polyline px, size px, window quads, rafters) if burning"""
    x, y, w, d, h, ax, burn, sd, st, rk, pitch, col = q
    z0 = float(ground(y)); x0, x1, y0, y1 = x - w / 2, x + w / 2, y - d / 2, y + d / 2; z1 = z0 + h
    dep = y0 - EYE[1]; k = FOC / dep; lw = max(.7, min(2.6, 2.4 * k / 60)) * cel_lw; r = np.random.default_rng(sd)
    rh = pitch * (w if ax == 0 else d) / 2 + .25
    wall = str(r.choice(['#efe3d0', '#e9dcc2', '#f3e9da', '#e0cfb4'])); roofc = '#b04a2a' if r.random() < .7 else '#9a3a26'
    vis_x = x0 if x > 0 else x1; sgx = -1. if x > 0 else 1.                          # the side wall we see faces the centre
    faces = []                                                                        # (pts, normal, albedo, kind, frame)
    nj = 8
    if col:                                                                           # collapsed: walls with broken tops, inside seen from above
        jf = _jag(r, nj, 1.4); js = _jag(r, nj, 1.2); jb = _jag(r, nj, .9)
        xs = np.linspace(x0, x1, nj); ys = np.linspace(y0, y1, nj)
        back = [(x0, y1, z0)] + [(xx, y1, z1 - jb[i]) for i, xx in enumerate(xs)] + [(x1, y1, z0)]
        faces.append((back, (0, -1, 0), '#3a2620', 'inner', None))
        ox_ = x1 if x > 0 else x0
        far = [(ox_, y0, z0)] + [(ox_, yy, z1 - js[::-1][i] * .8) for i, yy in enumerate(ys)] + [(ox_, y1, z0)]
        faces.append((far, (-sgx, 0, 0), '#3a2620', 'inner', None))
        front = [(x0, y0, z0)] + [(xx, y0, z1 - jf[i]) for i, xx in enumerate(xs)] + [(x1, y0, z0)]
        side = [(vis_x, y1, z0)] + [(vis_x, yy, z1 - js[i]) for i, yy in enumerate(ys[::-1])] + [(vis_x, y0, z0)]
    else:
        front = [(x0, y0, z0), (x0, y0, z1), (x1, y0, z1), (x1, y0, z0)]
        side = [(vis_x, y1, z0), (vis_x, y1, z1), (vis_x, y0, z1), (vis_x, y0, z0)]
    faces.append((front, (0, -1, 0), wall, 'front', (np.array([x0, y0, z0]), np.array([x1 - x0, 0, 0]), np.array([0, 0, h]))))
    a0, a1 = (np.array([vis_x, y1, z0]), np.array([0, y0 - y1, 0])) if x > 0 else (np.array([vis_x, y0, z0]), np.array([0, y1 - y0, 0]))
    faces.append((side if x > 0 else side[::-1], (sgx, 0, 0), wall, 'side', (a0, a1, np.array([0, 0, h]))))
    ridge = None
    if col:
        ridge = [(x0 + .5, (y0 + y1) / 2, z1 - .9), (x + .0, (y0 + y1) / 2 + .3, z1 - .5), (x1 - .5, (y0 + y1) / 2, z1 - .9)]
    elif rk == 'flat':
        faces.append(([(x0, y0, z1), (x0, y1, z1), (x1, y1, z1), (x1, y0, z1)], (0, 0, 1), wall, 'top', None))
        ridge = [(x0 + .6, (y0 + y1) / 2, z1 + .1), (x1 - .6, (y0 + y1) / 2, z1 + .1)]
    elif ax == 0:                                                                      # ridge along x: front slope + gable on the visible side
        yc = (y0 + y1) / 2; o = .35
        faces.append(([(x0 - o, y0 - o, z1 - .15), (x0 - o, yc, z1 + rh), (x1 + o, yc, z1 + rh), (x1 + o, y0 - o, z1 - .15)], (0, -rh, d / 2), roofc, 'roof', None))
        faces.append(([(vis_x, y0, z1), (vis_x, yc, z1 + rh), (vis_x, y1, z1)], (sgx, 0, 0), wall, 'gable', None))
        if EYE[2] > z1 + rh * .5: faces.append(([(x0 - o, yc, z1 + rh), (x0 - o, y1 + o, z1 - .15), (x1 + o, y1 + o, z1 - .15), (x1 + o, yc, z1 + rh)], (0, rh, d / 2), roofc, 'roofb', None))
        ridge = [(x0 + .3, yc, z1 + rh), (x1 - .3, yc, z1 + rh)]
    else:                                                                              # ridge along y: side slopes + gable on the front
        xc = (x0 + x1) / 2; o = .35
        faces.append(([(x0, y0, z1), (xc, y0, z1 + rh), (x1, y0, z1)], (0, -1, 0), wall, 'gable', None))
        sl = [(x1 + o, y0 - o, z1 - .15), (xc, y0 - o, z1 + rh), (xc, y1 + o, z1 + rh), (x1 + o, y1 + o, z1 - .15)]
        sr = [(x0 - o, y0 - o, z1 - .15), (xc, y0 - o, z1 + rh), (xc, y1 + o, z1 + rh), (x0 - o, y1 + o, z1 - .15)]
        faces.append((sl if x < 0 else sr, ((w / 2) if x < 0 else -(w / 2), 0, rh), roofc, 'roof', None))
        if EYE[2] > z1 + rh * .5: faces.append((sr if x < 0 else sl, (-(w / 2) if x < 0 else (w / 2), 0, rh), roofc, 'roofb', None))
        ridge = [(xc, y0 + .2, z1 + rh), (xc, y1 - .2, z1 + rh)]
    faces.sort(key=lambda fc: ORDER[fc[3]])
    polys = []; wins = []; rafters = []
    for pts, nn, alb, kind, frame in faces:
        P = np.array(pts, float); nn = np.asarray(nn, float); nn = nn / np.linalg.norm(nn); cen = P.mean(0)
        if kind != 'inner' and np.dot(EYE - cen, nn) <= 0: continue
        Q = proj(P); cs = [shade(alb, p_, nn, lights, dep, AMBK[kind]) for p_ in P]
        if kind in ('roof', 'roofb') and burn > 0: cs = [c * .7 for c in cs]
        if kind in ('front', 'side', 'gable') and burn > 0:                           # it burns inside: the wall glows up toward the eaves
            cs = [c + FIREC * rgb(alb) * burn * (.10 + .30 * np.clip((p_[2] - z0) / max(h, 1), 0, 1.3)) for c, p_ in zip(cs, P)]
        if kind == 'inner':                                                            # charred inside, the fire under it
            cs = [rgb('#2a1410') + FIREC * (.55 * (1 - np.clip((p_[2] - z0) / h, 0, 1)) ** 1.5) for p_ in P]
        lv = [float(c.sum()) for c in cs]; a_, b_ = int(np.argmax(lv)), int(np.argmin(lv))
        if lv[a_] - lv[b_] > .06 and np.hypot(*(Q[a_] - Q[b_])) > 6:                   # fire light falls off across the face
            C.grad(Q, Q[a_], Q[b_], [(0, cs[a_], 1.), (1, cs[b_], 1.)])
        else: C.fill(Q, np.mean(cs, 0))
        polys.append((Q, kind, nn, P))
        if kind in ('front', 'side'):
            o_, e1, e2 = frame; L1 = np.linalg.norm(e1); W_ = lambda u, v: o_ + e1 * u + e2 * v
            C.fill(proj(np.array([W_(0, 0), W_(0, .45 / h), W_(1, .45 / h), W_(1, 0)])), '#000000', alpha=.22)        # painted plinth
            if st == 2 and not col: C.line(proj(np.array([W_(0, .5), W_(1, .5)])), lw * .8, INK, taper=(.05, .05), seed=sd + 3, alpha=.55)
            nw = max(1, int(L1 / 2.3)); rows_ = [.95] if st == 1 else [.95, h * .5 + .8]
            top_ok = h - (1.6 if col else .3)
            for ri, zb in enumerate(rows_):
                for i in range(nw):
                    u = (i + .5) / nw + r.uniform(-.08, .08); ww = .34 / L1; v0, hh = zb / h, 1.15 / h
                    if r.random() < .30: continue
                    if ri == 0 and i == 0 and r.random() < .55 and kind == 'front': v0, hh, ww = 0., 2.0 / h, .48 / L1
                    if (v0 + hh) * h > top_ok: continue
                    wq = proj(np.array([W_(u - ww, v0), W_(u - ww, v0 + hh), W_(u + ww, v0 + hh), W_(u + ww, v0)]))
                    glow = burn > 0 and r.random() < .85
                    if glow:
                        C.grad(np.array([wq[1] + (wq[1] - wq[0]) * 1.3, wq[1], wq[2], wq[2] + (wq[2] - wq[3]) * 1.3]), (wq[1] + wq[2]) / 2, (wq[1] + wq[2]) / 2 + (wq[1] - wq[0]) * 1.3,
                               [(0, '#ffb060', .55 * burn), (1, '#ff7a2a', 0.)])                                   # fire licks the wall above the window
                        C.fill(wq, '#ff9a3a'); C.fill(np.array([wq[0], wq[0] * .6 + wq[1] * .4, wq[3] * .6 + wq[2] * .4, wq[3]]), '#ffd890')
                        if v0 > 0 and (ri == len(rows_) - 1 or r.random() < .4) and r.random() < .75: wins.append(wq)
                    else:
                        C.fill(wq, '#1a0e12' if r.random() < .7 else '#1c2234')
                    if k > 30: C.line(np.vstack([wq, wq[:1]]), lw * .8, INK, taper=(0, 0), seed=sd + i + 17 * ri)
        if kind == 'top':                                                              # flat roof: a low parapet lip
            C.line(np.vstack([Q, Q[:1]]) * .97 + Q.mean(0) * .03, lw * 1.1, '#fff2dc', taper=(0, 0), seed=sd + 5, alpha=.35)
        if kind in ('roof', 'roofb') and k > 26 and len(P) == 4:                       # tile courses
            n = max(3, int(np.linalg.norm(P[1] - P[0]) * k / 22))
            for j in range(1, n):
                a_ = Q[0] + (Q[1] - Q[0]) * j / n; b_ = Q[3] + (Q[2] - Q[3]) * j / n; m_ = max(4, int(np.hypot(*(b_ - a_)) / 9))
                tt = np.linspace(0, 1, m_ * 4 + 1); pts = a_ + (b_ - a_) * tt[:, None]; sc = np.abs(np.sin(tt * m_ * math.pi)) * min(4., k / 60 * 3.)
                C.line(pts + np.c_[np.zeros_like(sc), sc], lw * .75, '#3a1010', taper=(.05, .05), seed=sd + 50 + j, alpha=.75)
    if burn > 0 and polys and not col:                                                 # a hole in the roof with charred rafters
        for Q, kind, nn, P in polys:
            if kind != 'roof' or len(P) != 4: continue
            c = P.mean(0); a1 = P[1] - P[0]; a2 = P[3] - P[0]
            an = np.linspace(0, 2 * math.pi, 11, endpoint=False); rr = r.uniform(.55, 1.0, 11)                # burnt-through, ragged
            hole = proj(np.array([c + (a2 * .26 * math.cos(t_) + a1 * .32 * math.sin(t_)) * q_ for t_, q_ in zip(an, rr)]))
            C.fill(hole, '#2a0806'); C.fill(hole * .55 + hole.mean(0) * .45 + [0, 3], '#e0601e')
            for j in range(4):
                u = -.18 + j * .12; C.line(proj(np.array([c + a2 * u - a1 * .32, c + a2 * (u + .02) + a1 * .34])), max(1.5, lw * 2.2), '#120406', taper=(.05, .2), seed=sd + 90 + j)
    if col:                                                                            # broken beams leaning out of the shell (drawn over the flames)
        for j in range(5):
            u = .15 + .7 * j / 4 + r.uniform(-.05, .05); bx = x0 + w * u
            p0 = (bx, y0 + d * r.uniform(.4, .8), z0 + r.uniform(.6, 1.4)); p1 = (bx + r.uniform(-1.4, 1.4), y0 + d * r.uniform(.1, .5), z1 + r.uniform(.6, 2.2))
            rafters.append((proj(np.array([p0, p1])), max(1.6, k * .16)))
    for Q, kind, nn, P in polys: C.line(np.vstack([Q, Q[:1]]), lw, INK, taper=(0, 0), seed=sd + 7, alpha=.95)
    if burn > 0:
        R = proj(np.array(ridge)); big = 1.35 if col else 1.
        return dict(base=R, h=float(k * (3.0 + 2.5 * burn) * big), pos=np.array(ridge).mean(0), k=k, burn=burn, depth=dep, wins=wins, rafters=rafters, col=col)
    return None


def ground_glow(C, q):
    """fire light spilling on the street in front of a burning house: stacked half-ellipses on the ground"""
    x, y, w, d, h, ax, burn, sd = q[:8]; y0 = y - d / 2; a = np.linspace(math.pi, 2 * math.pi, 28)
    for i, s_ in enumerate((1., .78, .58, .42, .28)):
        rx = (w * .5 + 6 * burn) * s_ + .5; ry = (3.5 + 5 * burn) * s_
        xs = x + rx * np.cos(a); ys = np.minimum(y0 + ry * np.sin(a) * 1.0, y0) - .05
        P = proj(np.c_[xs, ys, ground(ys) + .02]); C.fill(P, '#ff7a2a' if i < 3 else '#ffa050', alpha=.10 * burn + .03)


def cypress(C, x, y, hgt, lights):
    z0 = float(ground(y)); dep = y - EYE[1]; k = FOC / dep; wd = 1.0
    v = np.linspace(0, 1, 14); prof = wd * np.sin(np.pi * np.clip(v * .92 + .04, 0, 1)) ** .7 * (1 - .55 * v)
    L = np.c_[x - prof, np.full(14, y), z0 + v * hgt]; R_ = np.c_[x + prof, np.full(14, y), z0 + v * hgt]
    P = proj(np.vstack([L, R_[::-1]])); P = spl(P, True, corners=(13, 14), n=4)
    col = rgb('#141a16') + fire_at(np.array([x, y, z0 + hgt * .4]), np.array([0, -1., 0]), lights) * .08
    C.fill(P, col); C.line(np.vstack([P, P[:1]]), max(.7, 1.6 * k / 60), INK, taper=(0, 0), seed=int(x * 10), alpha=.9)


BANDS = (('far', 52., 1e9), ('mid', 30., 52.), ('near', 0., 30.))


def village(seed=12):
    """houses + cypresses far -> near, split into three depth bands so each band's flames sit between the right plates.
    -> (RGBA stack (PH, PW, 12): far | mid | near, fires [dict(base, h, pos, k, burn, depth, band)], lights)"""
    hs, cys, lights = layout(seed); fires = []; out = []
    items = [(q[1], 'h', q) for q in hs] + [(c[1] + .5, 'c', c) for c in cys] + [(q[1] - q[3] / 2 - .05, 'g', q) for q in hs if q[6] > 0]
    items.sort(key=lambda it: -it[0])
    for bi, (name, lo, hi) in enumerate(BANDS):
        C = Cel(PW, PH)
        for yy, kind, q in items:
            if not (lo <= yy < hi): continue
            if kind == 'h':
                fi = house(C, q, lights)
                if fi is not None: fi['band'] = bi; fires.append(fi)
            elif kind == 'g': ground_glow(C, q)
            else: cypress(C, q[0], q[1], q[2], lights)
        L = C.layer(PH, PW); a = L[..., 3:4]; col = np.clip(L[..., :3] / np.maximum(a, 1e-3), 0, 1.2)
        col = mottle(np.clip(col, 0, 1), .04, 21 + bi); col = flat_dabs(col, 80, 7 + bi, .04)
        out.append(np.dstack([col * a, a[..., 0]]))
    return np.dstack(out), fires, lights


def hill_far():
    """the hill at the back with the upper village as flat silhouettes and lit windows -> RGBA"""
    C = Cel(PW, PH); xs = np.linspace(-80, PW + 80, 80)
    top = CY - 40 - 70 * np.exp(-((xs - 600) / 420) ** 2) - 95 * np.exp(-((xs - 1500) / 380) ** 2) + 10 * np.sin(xs / 61.)
    C.fill(np.vstack([np.c_[xs, top], [[PW + 80, CY + 260], [-80, CY + 260]]]), '#2a141c')
    r = np.random.default_rng(4)
    for i in range(70):
        x = r.uniform(0, PW); t = np.interp(x, xs, top); y = t + r.uniform(8, 60); w = r.uniform(14, 30); hh = r.uniform(9, 16)
        C.fill(np.array([[x - w / 2, y], [x - w / 2, y - hh], [x, y - hh - 6], [x + w / 2, y - hh], [x + w / 2, y]]), '#3e1c22')
        if r.random() < .3: C.fill(np.array([[x - 2, y - 7], [x + 2, y - 7], [x + 2, y - 3], [x - 2, y - 3]]), '#ff9a3a')
    return C.layer(PH, PW)


def sky():
    """night sky lit orange from below, smoke banks with burning undersides -> RGB plate"""
    x, y = grid(PH, PW); n = fbm(PH, PW, (420, 170, 70, 28), (1, .6, .4, .25), 6, aspect=2.4)
    g = ramp(np.clip(y / (CY - 20) + .05 * n, 0, 1.2), [(0, '#120d18'), (.28, '#251322'), (.50, '#5e2020'), (.68, '#a8401c'), (.84, '#e0681e'), (1.0, '#ff9a3a')])
    m = fbm(PH, PW, (300, 120, 46), (1, .55, .3), 8, aspect=2.0); band = np.exp(-((y - 150) / 200) ** 2) + .5 * np.exp(-((y - 330) / 90) ** 2)
    sm = smooth(-.1, .7, m + band * 1.2 - .75)
    b6 = cv2.GaussianBlur(sm, (0, 0), 6); under = np.clip(b6 - np.roll(b6, -26, 0), 0, 1) * 3.0; low = smooth(60, 420, y)
    sc = ramp(np.clip(low, 0, 1), [(0, '#120a10'), (.6, '#261018'), (1, '#4a1a18')])
    g = g * (1 - sm[..., None] * .9) + sc * sm[..., None] * .9
    g = g + (np.clip(under, 0, 1) * (.25 + .75 * low))[..., None] * rgb('#ff7a2a') * .55
    return repaint(np.clip(g, 0, 1.3), (34, 16, 8), seed=4, density=.9, jit=(.006, .02, .02))


def parapet():
    """the terrace wall in front of the camera, at the bottom corners (behind Kratos): dark stone face, coping blocks of uneven height,
    their front edges catching the fire -> RGBA"""
    C = Cel(PW, PH); yb = 4.2; zt = 5.55; r = np.random.default_rng(2)
    face = proj(np.array([(-12, yb, zt), (12, yb, zt), (12, yb, 2.0), (-12, yb, 2.0)])); C.fill(face, '#1a1014')
    x = -12.
    while x < 12:
        bw = r.uniform(.7, 1.3); dz = r.uniform(-.05, .07); z = zt + dz
        top = proj(np.array([(x, yb, z), (x + bw, yb, z), (x + bw, yb + .6, z), (x, yb + .6, z)]))
        fr = proj(np.array([(x, yb, z), (x + bw, yb, z), (x + bw, yb, z - .32), (x, yb, z - .32)]))
        C.fill(fr, '#3a2226'); C.fill(top, '#7a4632' if r.random() < .7 else '#5a3428')
        C.line(proj(np.array([(x + .05, yb, z), (x + bw - .05, yb, z)])), 2.4, '#ffb070', taper=(.2, .2), seed=int(x * 10), alpha=.75)
        outline(C, top, 1.8, INK, int(x * 10) + 1); outline(C, fr, 1.8, INK, int(x * 10) + 2)
        for k in range(2):                                                             # stones in the face below
            sx = x + r.uniform(0, bw); C.line(proj(np.array([(sx, yb, z - .32), (sx + r.uniform(-.1, .1), yb, z - r.uniform(.8, 1.4))])), 1.4, INK, taper=(.1, .3), seed=int(sx * 50))
        x += bw
    for zz in (zt - 1.1, zt - 1.9): C.line(proj(np.array([(-12, yb, zz), (12, yb, zz)])), 1.2, INK, taper=(0, 0), seed=int(zz * 10), alpha=.6)
    return C.layer(PH, PW)
