"""k13 barbarian king: the acting and the assembly.  Everything is redrawn on every frame at screen resolution: the arm and hammer
(kral_kol), the pelts (kral_kil), the head (kral_bas), the beard and braids.

    L = draw(f, spt, z, T, n, g1, ss)   spt: the king's drawing px -> screen px (the shot's camera), z its zoom, T = the frame of the rip,
                                         g1 = strength of the god's fire 0..1   -> premultiplied RGBA (1080, 1920, 4)"""
import math
import numpy as np
import cv2
from motor import W, H, hizli
from motor import el3b as E
from motor.ink import Cel
from motor.karakter import rim
from kr import kral_kol as KK, kral_bas as KB, kral_ciz as KZ, kral_kil as KL

f32 = np.float32
ARM_MAT = ['skin'] * 10 + ['hide', 'iron', 'steel', 'bronze', 'wood', 'hide', 'iron', 'iron2', 'steel', 'iron2', 'steel', 'iron2', 'hide']
ARM_SMOOTH = [(a, b) for a in range(7) for b in range(7) if a == 0 or b == 0 or a == b]
ARM_LINES = [(KK.DEL, KK.TRI), (KK.DEL, KK.BIC), (KK.BIC, KK.TRI)]


def ease(f, a, b):
    t = float(np.clip((f - a) / max(1e-6, b - a), 0, 1)); return t * t * (3 - 2 * t)


def pose(f, T, n):
    """the acting, in the king's drawing px / degrees"""
    t = f / 24.; br = math.sin(2 * math.pi * .42 * t - .6)                              # breath
    up = ease(f, -14, T - 6)                                                            # the hammer goes up with the voice, slower as it gets there
    tr = (math.sin(2 * math.pi * 3.1 * t) + .6 * math.sin(2 * math.pi * 5.3 * t + 1.3)) * (.35 + .65 * up)     # the load shakes in his arm
    jerk = ease(f, T, T + 4) * (1 - .45 * ease(f, T + 7, T + 26)); see = ease(f, T + 1, T + 9)               # the recoil, then the look up
    dy = -5. * br
    sh = np.array([387. - 10 * jerk, 800. + dy]); el = np.array([175. - 16 * jerk + 6 * (1 - up), 552. - 22 * up + dy * .8 + .6 * tr])
    wr = np.array([335. - 24 * jerk + 10 * (1 - up), 330. - 38 * up - 6 * jerk + dy * .6 + 1.3 * tr]); ang = math.radians(4.6 + 3.4 * up + 7. * jerk + .35 * tr)
    arm = dict(sh=(*sh, -.5), el=(*el, .75), wr=(*wr, -.05), haft=(math.cos(ang), math.sin(ang), -.08), roll=.42 + .05 * jerk)
    head = dict(pos=(502. - 16 * jerk, 506. + dy * .8 - 4 * see, .2), yaw=68. - 3 * jerk, pitch=-9. + 2. * br + 23. * see, roll=1.5 * jerk, jaw=.90 + .06 * br + .30 * jerk - .10 * see)
    return dict(arm=arm, head=head, br=br, dy=dy, jerk=jerk, see=see, t=t)


def _lay(img, g, L, ss, a=3):
    """premultiplied patch of a G-buffer over the canvas"""
    y0, x0 = max(0, g.oy), max(0, g.ox); s = L[y0 - g.oy:, x0 - g.ox:][:max(0, img.shape[0] - y0), :max(0, img.shape[1] - x0)]
    r = img[y0:y0 + s.shape[0], x0:x0 + s.shape[1]]; r *= 1 - s[..., a:a + 1]; r += s


def _edge(L, S, g1):
    """a thin hot line where he ends against the sky"""
    if g1 < .62: L = rim(L, -3.6 * S, -2.2 * S, '#ffc48c', .85 * (1 - 1.6 * g1), .7)
    if g1 > .01: L = rim(L, -3.4 * S, 3.4 * S, '#ff9a4e', .90 * g1, .7)
    return L


def draw(f, spt, z, T, n, g1, ss=1., cw=1060):
    P = pose(f, T, n); t = P['t']; S = z * ss; lw = 3.9 * S; w, h = int(round(cw * ss)), int(round(H * ss)); clip = (-6, -6, w + 6, h + 6)
    X = lambda q: spt(np.asarray(q, float)) * ss
    def cam(M): c = X(np.array([[M.CX, M.CY]]))[0]; return E.Cam(c[0], c[1], M.FPX * M.D * S, M.D)
    img = np.zeros((h, w, 4), f32)
    a = KK.kol(**P['arm']); g = KK.SD.trace(a.A, a.ext, cam(KK), clip); _lay(img, g, KZ.paint(g, ARM_MAT, g1, lw, ARM_SMOOTH, ARM_LINES, seed=3, tex=KK.tex(a)), ss)
    C = Cel(w, h, 0, 0, ss=2); KL.hammer_marks(C, a, g, S, lw * .42, g1); KL.arm_marks(C, a, g, S, lw * .42, g1); L = C.rgba(); img = hizli.kat4(img, L, True)
    b = KB.Bas(**P['head']); cb = cam(KB); g = KB.SD.trace(b.A, b.ext, cb, clip); F = {}
    ph = KZ.paint(g, KB.MAT, g1, lw, [], [], seed=5, dthr=.0, aothr=.17, kthr=(.54, .56), tex=KB.tex(b), rimw=1.3); nk = g.grp == KB.GNK; _lay(img, g, ph * nk[..., None], ss)              # the neck goes under the pelts
    C = Cel(w, h, 0, 0, ss=2); dy = P['dy']
    Xm = lambda q: X(np.asarray(q, float) + np.array([-8. * P['jerk'], dy]) + (np.asarray(q, float) - KL.NECK) * (-.004 * P['br']) * [1, 0])
    KL.draw_mantle(C, Xm, S, t, g1, lw * .42); KL.baldric(C, Xm, S, g1, lw * .42, t); L = C.rgba(); img = hizli.kat4(img, L, True)
    hd = np.zeros_like(img); r_ = max(3, int(round(5 * S))); own = cv2.dilate((g.mask & ~nk).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (r_ | 1, r_ | 1)))[..., None]; _lay(hd, g, ph * own, ss)
    C = Cel(w, h, 0, 0, ss=2); KL.face_lines(C, b, g, cb.px, S, lw * .42, g1); KL.iron_marks(C, b, g, cb.px, S, lw * .42, g1); KL.eye(C, b, cb.px, S, g1, lw * .42, look=(4., 10. * P['see'])); KL.brow(C, b, cb.px, S, g1, lw * .42); L = C.rgba(); hd = hizli.kat4(hd, L, True); img = hizli.kat4(img, hd, True)
    C = Cel(w, h, 0, 0, ss=2); KL.mane(C, b, cb.px, S, t, g1, lw * .42); L = C.rgba(); hm = np.zeros((h, w, 1), f32)              # his hair comes out from under the helm and behind the cheek plate
    _lay(hm, g, (g.mask & np.isin(g.grp, (KB.GH, KB.GB, KB.GN, KB.GR, KB.GC))).astype(f32)[..., None], ss, 0); L = L * (1 - cv2.GaussianBlur(hm, (0, 0), .7 * ss)[..., None]); img = hizli.kat4(img, L, True)
    C = Cel(w, h, 0, 0, ss=2); KL.draw_beard(C, b, cb.px, S, t, g1, lw * .42); L = C.rgba(); img = hizli.kat4(img, L, True)
    img = _edge(img, S, g1)                                                             # one back-lit contour round the whole man
    if ss != 1.: img = cv2.resize(img, (cw, H), interpolation=cv2.INTER_AREA)
    out = np.zeros((H, W, 4), f32); out[:, :cw] = img[:, :cw]; return out
