"""k9 helper: the k8 baby's face with per-side expression (one brow up, eyes glancing down at the fist) for the puzzled chin rub.
Same drawing as kr.bebek_ciz.head_layers (its feature functions are imported); only the assembly is copied here so the
left and right eye/brow can take different parameters.

    D = face(hd, exL, exR, f2, seed)   exL / exR = dict(op, sc, sq, gx, gy, po)  (screen-left / screen-right eye)"""
import numpy as np, math
from motor import W, H, hizli
from motor.ink import Cel
from motor.kit import outline, contours
from motor.paint import f32
from motor.karakter import rim, rimlit
from kr import bebek_ciz as BB


def face(hd, exL, exR, pal=BB.SKIN, L=(.64, .06, .77), f2=0, seed=10, rim_amt=1., po=None, dimple=0.):
    k = hd.k
    Bk = Cel(); [BB.ear(Bk, hd, sg, pal, k, sg > 0, seed + 40 + sg) for sg in (-1, 1)]
    back = Bk.layer()
    x0, y0, col, A, n = hd.shade(L, pal, seed)
    fc = np.zeros((H, W, 4), f32); hh, ww = A.shape
    fc[y0:y0 + hh, x0:x0 + ww, :3] = col * A[..., None]; fc[y0:y0 + hh, x0:x0 + ww, 3] = A
    cs = contours(A, min_len=40); Ct = max(cs, key=len) + [x0, y0]
    X0, Y0, X1, Y1 = hd.roi(.55); C = Cel(X1 - X0, Y1 - Y0, X0, Y0)
    C.clip(Ct)
    a = np.linspace(0, 2 * math.pi, 30)[:-1]
    for sg in (-1, 1):
        cx, cy = sg * .54, -.40; E_ = [(cx + .17 * math.cos(t), cy + .085 * math.sin(t)) for t in a]
        C.fill(hd.S(E_, .01, True, n=3), pal['blush'], .30 if sg > 0 else .22)
        for i in range(3):
            u = cx - .08 + .075 * i
            C.line(hd.S([(u + .018, cy + .045), (u - .022, cy - .045)], .015), 2.0 * k, pal['blush'], taper=(.3, .3), seed=seed + 60 + i + 3 * sg, alpha=.85)
    BB.fuzz(C, hd, pal, k, f2, seed + 400)
    BB.hatch_terminator(C, hd, x0, y0, pal, k, seed + 500)
    C.unclip()
    BB.fuzz(C, hd, pal, k, f2, seed + 400, 'out')
    BB.furrow(C, hd, .5 * (exL['sc'] + exR['sc']), pal, k, seed + 70)
    for sg, e in ((-1, exL), (1, exR)): BB.eye(C, hd, sg, e, pal, k, seed + 80)
    for sg, e in ((-1, exL), (1, exR)): BB.brow(C, hd, sg, e['sc'], pal, k, seed + 90)
    BB.nose(C, hd, pal, k, seed + 100); BB.mouth(C, hd, exL['po'] if po is None else po, pal, k, seed + 110)
    outline(C, Ct, 5.6 * k, pal['line'], seed + 120, tremor=.25)
    lay = C.layer(); fc = hizli.kat4(fc, lay)
    fc = rim(fc, 7 * k, 1.5 * k, pal['cool'], .45, 3. * k)
    fc = rimlit(fc, -1., .18, pal, k, rim_amt, wide=22, hot=7)
    back = rimlit(back, -1., .18, pal, k, rim_amt * .8, wide=16, hot=6)
    return dict(back=back, face=fc, contour=Ct)
