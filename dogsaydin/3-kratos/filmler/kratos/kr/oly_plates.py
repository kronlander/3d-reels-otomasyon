"""k4 Olympus plates: storm-dusk sky with hanging storm deck and back-lit towers, the three-peak summit with marble terraces and a
temple edge, the cloud sea in front of the bases.  All painted (motor.paint.repaint / clouds.Sky.paint), cached in cache/k4_*.npy.
Plates are PW x PH with world (frame at p=0) pixel (x, y) at plate pixel (x - OX, y - OY)."""
import os, math
import numpy as np, cv2
from scipy import ndimage
from motor import W, H, onbellek, hizli
from motor.paint import rgb, f32, ramp, fbm, smooth, repaint, mottle
from motor.ink import Cel, spl
from motor import clouds

OX, OY = -110, -70
PW, PH = W + 220, H + 140


def _p(name):
    return onbellek.not_al(os.path.join('cache', name))


def _xy():
    y, x = np.mgrid[0:PH, 0:PW].astype(f32); return x + OX, y + OY


# ------------------------------------------------------------------ sky
HZ = 900.                                                                    # horizon (low camera looking up)


def sky():
    p, q = _p('k4_sky.npy'), _p('k4_skym.npy')
    if os.path.exists(p) and os.path.exists(q): return np.load(p).astype(f32), np.load(q).astype(f32)
    x, y = _xy(); n = fbm(PH, PW, (380, 140), (1, .5), 21, aspect=2.4)
    g = ramp(np.clip((y + 24 * n) / HZ, 0, 1.3), [(0, '#1c192e'), (.40, '#2e2946'), (.62, '#4b4668'), (.80, '#7d74a2'), (.93, '#a59cc0'), (1.0, '#c4b0c6'), (1.3, '#9a8fb2')])
    dusk = np.exp(-((x - 1480) / 640.) ** 2 - ((y - HZ + 20) / 120.) ** 2); g = g + dusk[..., None] * (rgb('#e6b6a2') - g) * .55
    S = clouds.Sky(PH, PW, g, light=(.50, -.30, -.30), seed=4)
    far = ('#8e85ae', '#655d88', '#463f66', '#302b4a')
    S.bank(520 - OX, 930 - OY, 900, 470, far, '#8a82a8', seed=2, detail=1.0, foot=.30, rim='#e6e2f4', rim_amt=1., lit=.12, half=.28)
    S.bank(1560 - OX, 925 - OY, 1000, 560, far, '#958cb2', seed=5, detail=1.0, foot=.30, rim='#f4dfe0', rim_amt=1., lit=.14, half=.28)
    base = S.paint(3, amt=.8).astype(f32)
    tm = np.clip(S.cov, 0, 1)
    # the storm ceiling: big masses painted upright, then flipped so they hang, lit undersides, dark gaps between them
    D = clouds.Sky(PH, PW, rgb('#1c192d'), light=(.30, -.78, .45), seed=9, layered=True)
    T_far = ('#9a91ba', '#655e89', '#443e66', '#2e2949'); T_mid = ('#7d75a2', '#4d476e', '#2f2a4c', '#1e1a33'); T_near = ('#635b88', '#39335a', '#221e3c', '#141224')
    B = PH + 40
    for xw, w_, h_, T, m, sd in ((420, 1100, 660, T_far, '#4a4468', 11), (1560, 1150, 640, T_far, '#4a4468', 13),
                                 (-80, 1000, 520, T_mid, '#2c2745', 21), (980, 900, 470, T_mid, '#2c2745', 22), (2040, 900, 540, T_mid, '#2c2745', 24),
                                 (300, 900, 300, T_near, '#191629', 31), (1500, 1000, 290, T_near, '#191629', 33)):
        D.bank(xw - OX, B, w_, h_, T, m, seed=sd, detail=.65, tiers=2, levels=2, pool=0., foot=.14, lit=.10, half=.26, rim='#d6d0ee', rim_amt=.8)
    L = D.layer(D.paint(5, amt=.7)); L = L[::-1].copy()
    img = hizli.ustune(base, L)
    m = np.clip(np.maximum(tm * .85, L[..., 3]), 0, 1)
    onbellek.npy_yaz(p, img.astype(np.float16)); onbellek.npy_yaz(q, m.astype(np.float16))
    return img, m


# ------------------------------------------------------------------ mountains
def _poly(P):
    return np.array([(a - OX, b - OY) for a, b in P], float)


LPEAK = [(380, 1250), (430, 1010), (480, 960), (530, 905), (575, 860), (612, 815), (640, 770), (656, 735), (664, 716), (858, 716), (870, 734), (892, 770),
         (918, 815), (950, 868), (985, 920), (1030, 975), (1080, 1250)]
CPEAK = [(880, 1250), (930, 1040), (975, 990), (1010, 945), (1040, 900), (1066, 860), (1086, 822), (1100, 795), (1108, 784), (1352, 784), (1360, 796), (1372, 818),
         (1395, 822), (1404, 838), (1540, 840), (1552, 858), (1575, 892), (1600, 935), (1640, 990), (1690, 1250)]
RPEAK = [(1420, 1250), (1460, 1030), (1500, 965), (1530, 910), (1556, 860), (1578, 812), (1592, 770), (1600, 750), (1606, 748), (1796, 748), (1804, 760), (1818, 790),
         (1840, 840), (1868, 890), (1910, 935), (1980, 970), (2040, 990), (2040, 1250)]
SPIRES = [[(1000, 1250), (1012, 990), (1026, 950), (1040, 930), (1054, 950), (1070, 1250)], [(1880, 1250), (1890, 1010), (1904, 975), (1918, 990), (1934, 1250)]]
FAR = [(-120, 1250), (-120, 925), (60, 905), (180, 918), (290, 892), (420, 912), (560, 896), (700, 905), (840, 885), (980, 902), (1180, 890), (1290, 874),
       (1420, 896), (1600, 882), (1760, 898), (1880, 876), (2040, 890), (2040, 1250)]


def _relief(mask, seed, height=1.0, crag=1.0):
    """pseudo height: distance to the edge (ridges on the medial axis) + crags -> lambert, 4 painted tones"""
    d = ndimage.distance_transform_edt(mask > .5).astype(f32)
    h = 1.6 * d ** .85 * height + crag * (12 * fbm(PH, PW, (220, 110), (1, .5), seed, aspect=.45))
    h = cv2.GaussianBlur(h, (0, 0), 1.5)
    gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8.; gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8.
    nz = np.ones_like(gx) * .55; L = np.array([.70, -.42, .50]); L /= np.linalg.norm(L)
    v = (-gx * L[0] - gy * L[1] + nz * L[2]) / np.sqrt(gx * gx + gy * gy + nz * nz)
    return v, h


def _jag(P, seed, amp=6., step=16.):
    """angular rock silhouette: every visible edge broken into notched facets"""
    r = np.random.default_rng(seed); out = []
    P = [(a - OX, b - OY) for a, b in P]
    for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
        out.append((x0, y0))
        if y0 + OY > 1080 and y1 + OY > 1080: continue
        L = math.hypot(x1 - x0, y1 - y0); n = int(L / step)
        if n < 1: continue
        nx, ny = (y1 - y0) / L, -(x1 - x0) / L
        for k in range(1, n + 1):
            t = (k + r.uniform(-.3, .3)) / (n + 1); o = amp * (r.uniform(-.6, 1.) if r.random() < .7 else -1.6)
            out.append((x0 + (x1 - x0) * t + nx * o, y0 + (y1 - y0) * t + ny * o))
    return np.array(out, float)


def _gullies(C, mask, h, v, seed, n=260):
    """painted gullies: dark tapered runs traced downhill from random points high on the faces; a few lit ridge strokes"""
    r = np.random.default_rng(seed); gy, gx = np.gradient(cv2.GaussianBlur(h, (0, 0), 4.))
    ys, xs = np.nonzero(mask[::3, ::3] > .9); ys, xs = ys * 3, xs * 3
    for i in range(n):
        k = r.integers(len(xs)); p = np.array([xs[k], ys[k]], float)
        if p[1] + OY > 1000: continue
        pts = [p.copy()]
        for _ in range(int(r.uniform(8, 26))):
            ix, iy = int(np.clip(p[0], 0, PW - 1)), int(np.clip(p[1], 0, PH - 1)); g = np.array([gx[iy, ix], gy[iy, ix]]); g = -g / (np.hypot(*g) + 1e-6)
            d = .55 * g + .45 * np.array([0, 1.]) + r.normal(0, .18, 2); p = p + d / (np.hypot(*d) + 1e-6) * 5.; pts.append(p.copy())
            if mask[int(np.clip(p[1], 0, PH - 1)), int(np.clip(p[0], 0, PW - 1))] < .5: break
        P = np.array(pts) + [OX, OY]
        if len(P) < 4: continue
        lit = v[int(np.clip(pts[0][1], 0, PH - 1)), int(np.clip(pts[0][0], 0, PW - 1))] > .45
        C.line(P, r.uniform(1.4, 3.6), '#26213a' if not lit else '#3e3756', taper=(.15, .8), press=.4, seed=i, alpha=r.uniform(.35, .7))
        if lit and r.random() < .5: C.line(P[:len(P) // 2] + [2.2, -.5], r.uniform(1., 2.), '#c4bbd2', taper=(.2, .6), seed=i + 999, alpha=.6)


def _tones(v, cols, th=(-.05, .30, .62), soft=.035):
    c = [rgb(q) for q in cols]
    o = c[0] + (c[1] - c[0]) * smooth(th[0] - soft, th[0] + soft, v)[..., None]
    o = o + (c[2] - o) * smooth(th[1] - soft, th[1] + soft, v)[..., None]
    o = o + (c[3] - o) * smooth(th[2] - soft, th[2] + soft, v)[..., None]
    return o.astype(f32)


def _temple(C, x0, y0, w, h, lit='#c7bfcf', mid='#8f87a3', dark='#4f4864', ink='#231f30'):
    """a small Doric temple front seen from the left-front: stylobate, six columns, architrave, pediment"""
    def box(P, col): C.fill(np.array(P, float), col)
    for i in range(3):                                                  # steps
        yy = y0 - i * h * .045; ww = w * (1 - i * .03)
        box([(x0 - ww * .02 + i * 2, yy), (x0 + ww + i * 2, yy), (x0 + ww + i * 2, yy - h * .045), (x0 - ww * .02 + i * 2, yy - h * .045)], mid)
        C.line(np.array([(x0 + i * 2, yy - h * .045), (x0 + ww + i * 2, yy - h * .045)]), 1.4, lit, taper=(0, 0))
    yb = y0 - h * .135; ych = yb - h * .52
    n = 6; cw = w * .085
    for i in range(n):
        cx = x0 + w * .07 + i * (w * .86 - cw) / (n - 1)
        box([(cx, yb), (cx + cw, yb), (cx + cw * .92, ych), (cx + cw * .08, ych)], dark if i in (2,) else mid)
        box([(cx + cw * .55, yb), (cx + cw, yb), (cx + cw * .92, ych), (cx + cw * .55, ych)], lit)
        C.line(np.array([(cx + cw * .3, yb - 2), (cx + cw * .3, ych + 2)]), 1.0, dark, taper=(.1, .1))
    box([(x0 + w * .02, ych), (x0 + w * .98, ych), (x0 + w * .98, ych - h * .11), (x0 + w * .02, ych - h * .11)], mid)
    box([(x0 + w * .02, ych - h * .085), (x0 + w * .98, ych - h * .085), (x0 + w * .98, ych - h * .11), (x0 + w * .02, ych - h * .11)], lit)
    yp = ych - h * .11
    box([(x0, yp), (x0 + w, yp), (x0 + w * .5, yp - h * .24)], mid)
    box([(x0 + w * .5, yp - h * .24), (x0 + w, yp), (x0 + w * .78, yp)], lit)
    C.line(np.array([(x0, yp), (x0 + w * .5, yp - h * .24), (x0 + w, yp)]), 1.6, lit, taper=(.05, .05))
    box([(x0 + w * .16, yp - 3), (x0 + w * .84, yp - 3), (x0 + w * .5, yp - h * .19)], dark)


def _facets(mask, seed, sx=46., sy=72., rough=.6, L=(.70, -.42, .50), smooth_sig=28.):
    """flat-shaded rock facets: jittered Voronoi cells, each with one normal = smoothed peak slope + random tilt -> (v, cell id)"""
    from scipy.spatial import cKDTree
    r = np.random.default_rng(seed)
    ys, xs = np.nonzero(mask > .3)
    if len(xs) == 0: return np.zeros(mask.shape, f32), np.zeros(mask.shape, np.int32)
    x0, x1, y0, y1 = xs.min() - sx, xs.max() + sx, ys.min() - sy, ys.max() + sy
    gx_, gy_ = np.meshgrid(np.arange(x0, x1, sx), np.arange(y0, y1, sy))
    S = np.c_[gx_.ravel() + r.uniform(-.45, .45, gx_.size) * sx, gy_.ravel() + r.uniform(-.45, .45, gy_.size) * sy]
    d = ndimage.distance_transform_edt(mask > .5).astype(f32); h = cv2.GaussianBlur(1.6 * d ** .85, (0, 0), smooth_sig)
    gy, gx = np.gradient(h)
    ix = np.clip(S[:, 0].astype(int), 0, mask.shape[1] - 1); iy = np.clip(S[:, 1].astype(int), 0, mask.shape[0] - 1)
    g = np.c_[gx[iy, ix], gy[iy, ix]]; g = g / (np.hypot(*g.T)[:, None] + .05)
    N = np.c_[-g[:, 0] * .9 + r.normal(0, rough, len(S)), -g[:, 1] * .7 + r.normal(0, rough * .6, len(S)) - .15, np.full(len(S), .62)]
    N /= np.linalg.norm(N, axis=1)[:, None]; Lv = np.array(L, float); Lv /= np.linalg.norm(Lv)
    shade = N @ Lv
    T = cKDTree(S); yy, xx = np.mgrid[0:mask.shape[0], 0:mask.shape[1]]
    sel = mask > .02; _, idx = T.query(np.c_[xx[sel], (yy[sel] - 0) * (sx / sy)] if False else np.c_[xx[sel], yy[sel]], k=1)
    lab = np.zeros(mask.shape, np.int32); lab[sel] = idx + 1
    v = np.zeros(mask.shape, f32); v[sel] = shade[idx]
    return v, lab


def _rock(mm, seed, tones, th=(.02, .40, .72)):
    d = ndimage.distance_transform_edt(mm > .5).astype(f32)
    rib = fbm(PH, PW, (150, 60), (1, .45), 17 + seed, aspect=.16)
    hgt = cv2.GaussianBlur(1.9 * d ** .85, (0, 0), 5) + 10 * rib * np.clip(d / 25., 0, 1) + 5 * fbm(PH, PW, (40,), (1,), 6 + seed, aspect=.5)
    gy, gx = np.gradient(cv2.GaussianBlur(hgt, (0, 0), 1.2))
    Lk = np.array([.70, -.42, .50]); Lk /= np.linalg.norm(Lk); nz = .62
    v = (-gx * Lk[0] - gy * Lk[1] + nz * Lk[2]) / np.sqrt(gx * gx + gy * gy + nz * nz)
    rock = _tones(v, tones, th=th, soft=.012)
    lv = np.digitize(v, th[1:]).astype(f32); seam = np.zeros_like(lv)
    for dx, dy in ((1, 0), (0, 1)):
        sh = np.roll(np.roll(lv, dy, 0), dx, 1); seam = np.maximum(seam, np.abs(lv - sh))
    seam = cv2.GaussianBlur(np.clip(seam, 0, 1) * (mm > .9), (0, 0), .6)
    return rock * (1 - seam[..., None] * .4) + rgb('#141120') * seam[..., None] * .4


def _terr(C, x0, x1, y0, d, col_top, col_rise, col_lit, k=2, step=8):
    for i in range(k):
        yy = y0 + i * d; a = x0 + i * step * .6; b = x1 - i * step
        C.fill(np.array([(a, yy), (b, yy), (b + 3, yy + d * .38), (a - 3, yy + d * .38)], float), col_top)
        C.fill(np.array([(a - 3, yy + d * .38), (b + 3, yy + d * .38), (b + 4, yy + d), (a - 4, yy + d)], float), col_rise)
        C.fill(np.array([(b - 14, yy + d * .38), (b + 3, yy + d * .38), (b + 4, yy + d), (b - 12, yy + d)], float), col_lit)


def mountains():
    """-> dict(far=RGBA far range + centre peak + temple (hazy, paler), mid=RGBA the two side peaks)"""
    p, q = _p('k4_mfar.npy'), _p('k4_mmid.npy')
    if os.path.exists(p) and os.path.exists(q): return dict(far=np.load(p).astype(f32), mid=np.load(q).astype(f32))
    from motor.karakter import rim
    x, y = _xy()
    hz = smooth(840, 1010, y + 26 * fbm(PH, PW, (120, 40), (1, .5), 3))[..., None]
    # far range: flat hazy silhouettes
    Cf = Cel(PW, PH); Cf.fill(_jag(FAR, 77, amp=5, step=22), '#ffffff'); mf = Cf.rgba()[..., 3]
    far = ramp(np.clip((y - 870) / 160., 0, 1), [(0, '#6d6690'), (1, '#8a82aa')])
    # centre peak (far): pale, violet
    Cc = Cel(PW, PH); Cc.fill(_jag(CPEAK, 51), '#ffffff')
    for i, P in enumerate(SPIRES): Cc.fill(_jag(P, 60 + i), '#ffffff')
    mc = Cc.rgba()[..., 3]
    rc = _rock(mc, 1, ('#3a3456', '#4a4369', '#5f5882', '#9a91b8'))
    C = Cel(PW, PH, ox=OX, oy=OY)
    _terr(C, 1090, 1370, 784, 11, '#c2bad3', '#5b5479', '#a69dbd', k=2, step=8)
    _terr(C, 1396, 1552, 840, 10, '#bab2cc', '#5b5479', '#a69dbd', k=2, step=7)
    _temple(C, 1412, 840, 118, 136, lit='#c6bed6', mid='#837ba0', dark='#4f4870')
    for i in range(8):                                                    # a stair cut in the centre face, zig-zagging down
        t = i / 7.; xx = 1180 - 110 * t + 24 * math.sin(i * 1.7); yy = 800 + 115 * t
        C.fill(np.array([(xx - 20, yy), (xx + 20, yy), (xx + 18, yy + 5), (xx - 18, yy + 5)], float), '#aaa2bf', .9)
        C.fill(np.array([(xx - 18, yy + 5), (xx + 18, yy + 5), (xx + 17, yy + 10), (xx - 17, yy + 10)], float), '#4b4468', .9)
    det = C.rgba(); rc = hizli.ustune(rc, det); mc = np.maximum(mc, det[..., 3])
    rc = rc * (1 - .30) + rgb('#8a82ab') * .30
    rc = rc * (1 - hz * .5) + rgb('#7f77a2') * hz * .5
    imgF = far * (1 - mc[..., None]) + rc * mc[..., None]; AF = np.maximum(mf, mc)
    LF = np.dstack([mottle(imgF, .018, 5) * AF[..., None], AF]).astype(f32)
    rl = np.dstack([LF[..., :3] * mc[..., None], mc]); rl = rim(rl, -4.5, 3.2, '#e2ddf2', .8, .8); LF = LF * (1 - mc[..., None]) + rl
    # side peaks (mid): darker, crisper
    Cm = Cel(PW, PH)
    for i, P in enumerate((LPEAK, RPEAK)): Cm.fill(_jag(P, 50 + 2 * i), '#ffffff')
    mm = Cm.rgba()[..., 3]
    rm = _rock(mm, 0, ('#1a172c', '#29233d', '#3e3758', '#7a7098'))
    C = Cel(PW, PH, ox=OX, oy=OY)
    _terr(C, 652, 870, 716, 10, '#b3abc6', '#3f3858', '#968db0', k=2, step=7)
    _terr(C, 1594, 1808, 748, 10, '#b3abc6', '#3f3858', '#968db0', k=2, step=7)
    det = C.rgba(); rm = hizli.ustune(rm, det); mm = np.maximum(mm, det[..., 3])
    rm = rm * (1 - .10) + rgb('#6f6893') * .10
    rm = rm * (1 - hz * .55) + rgb('#6a628d') * hz * .55
    LM = np.dstack([mottle(rm, .02, 7) * mm[..., None], mm]).astype(f32); LM = rim(LM, -4.5, 3.2, '#d9d3ee', .85, .8)
    onbellek.npy_yaz(p, LF.astype(np.float16)); onbellek.npy_yaz(q, LM.astype(np.float16))
    return dict(far=LF, mid=LM)


# ------------------------------------------------------------------ cloud sea in front of the bases
def sea():
    p = _p('k4_sea.npy')
    if os.path.exists(p): return np.load(p).astype(f32)
    S = clouds.Sky(PH, PW, rgb('#8a82a6'), light=(.55, -.55, .30), seed=13, layered=True)
    far = clouds.tones('#bdb3cf', '#9d94b8', '#7a7298', '#5e5780'); near = clouds.tones('#a89fc0', '#80789d', '#5c557b', '#403a5c')
    r = np.random.default_rng(4)
    for k, (yb, hh, ww, T, m) in enumerate(((1010, 80, 330, far, '#9890b4'), (1050, 110, 420, far, '#8e86ab'), (1120, 150, 560, near, '#6c6590'), (1210, 190, 700, near, '#5a5378'))):
        x = -200 + r.uniform(0, 200)
        while x < PW + 200:
            S.bank(x - OX, yb - OY + r.normal(0, 8), ww * r.uniform(.8, 1.2), hh * r.uniform(.75, 1.2), T, m, seed=40 + k * 17 + int(x) % 97, detail=.55, soft=1.2 + k * .5, levels=2 if k < 2 else 3, pool=.35, lit=.18)
            x += ww * r.uniform(.55, .8)
    L = S.layer(S.paint(6, amt=.6))
    x, y = _xy(); fade = smooth(945, 1000, y + 14 * fbm(PH, PW, (90, 30), (1, .5), 2))[..., None]
    L = (L * fade).astype(f32)
    onbellek.npy_yaz(p, L.astype(np.float16)); return L
