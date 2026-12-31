"""k18: how the colossal Ares moves.  Joint poses (body frame) keyed on the blow and the fall, blended on the sphere; the wound stays on the
path the shot gives, so the leap, the blade and the camera are untouched.

    loom (0 .. I): he leans over the city, his right hand closing down on Kratos, his left fist drawn back
    fling (I .. I+4): the chest arches round the blade, the head snaps back, both hands fly open
    fall (I+3 .. end): he topples backward and to his left, his left forearm comes down behind the roofs at I+9, the right hand grasps the sky"""
import math
import numpy as np
from scipy.spatial.transform import Rotation as Ro
from motor.el3b import pose as hp, blend as hblend
from kr.dev_mesh import rot, axes, unit, Cam

D, YH, S0 = 14., -1.55, 85.                                                     # camera distance, height of the horizon, px per unit at z = 0
Z0 = 1.06                                                                      # depth of the wound on the body
CLAW = hp(index=(4, 40, 30, 9), middle=(0, 44, 32, 1), ring=(4, 46, 32, -6), little=(10, 40, 30, -14), thumb=(-10, 4, 18, 26, 0), cup=.30)
CLAW2 = hp(index=(14, 62, 40, 6), middle=(12, 64, 42, 1), ring=(14, 64, 42, -5), little=(18, 58, 40, -10), thumb=(-2, 10, 26, 34, 0), cup=.42)
FIST = hp(index=(80, 98, 62, 0), middle=(83, 100, 62, 0), ring=(85, 100, 60, 0), little=(87, 98, 58, 0), thumb=(30, 36, 42, 50, -20), cup=.6)
OPEN = hp(index=(-14, 20, 14, 10), middle=(-16, 18, 12, 2), ring=(-12, 24, 16, -7), little=(-8, 28, 18, -16), thumb=(-16, -4, 8, 10, 0), cup=.05)
LIMP2 = hp(index=(20, 50, 34, 6), middle=(32, 62, 40, 1), ring=(42, 68, 42, -4), little=(50, 66, 42, -9), thumb=(-2, 14, 26, 32, 0), cup=.45)
LIMP = hp(index=(22, 34, 22, 5), middle=(30, 40, 26, 1), ring=(36, 44, 28, -4), little=(40, 46, 30, -9), thumb=(-4, 10, 16, 18, 0), cup=.35)


def ez(f, a, b): t = float(np.clip((f - a) / max(1e-6, b - a), 0, 1)); return t * t * (3 - 2 * t)


def eo(f, a, b, p=2.4): t = float(np.clip((f - a) / max(1e-6, b - a), 0, 1)); return 1 - (1 - t) ** p


def sdir(a, b, t):
    """blend two directions on the sphere"""
    a, b = unit(a), unit(b); c = float(np.clip(a @ b, -1, 1)); w = math.acos(c)
    return a if w < 1e-4 else (a * math.sin((1 - t) * w) + b * math.sin(t * w)) / math.sin(w)


def srot(A, B, t):
    q = Ro.from_matrix(np.asarray(A).T @ np.asarray(B)).as_rotvec(); return np.asarray(A) @ Ro.from_rotvec(q * t).as_matrix()


#            upper arm dir          forearm dir            hand (toward fingers, out of the palm)       fingers  shoulder shift       ride
KEY = {
    -1: dict(loom0=((-.82, .50, .30), (-.16, -.26, .94), ((-.10, -.50, .85), (.10, -.80, -.50)), CLAW, (.05, .06, .25), .62),
             loom1=((-.80, .46, .40), (-.10, -.44, .88), ((.00, -.78, .62), (.16, -.60, -.78)), CLAW2, (.10, .02, .35), .62),
             fling=((-.95, .20, -.16), (-.78, .54, .34), ((-.56, .78, .28), (.30, -.10, .95)), OPEN, (-.10, .08, -.10), .5),
             fall1=((-.95, -.04, .34), (-.58, .20, .80), ((-.30, .64, .70), (.34, -.62, .70)), CLAW2, (.0, .05, .10), .5),
             fall2=((-.92, -.20, .32), (-.56, .26, .80), ((-.02, .60, .80), (.30, -.74, .60)), LIMP2, (.0, .02, .12), .5)),
    1: dict(loom0=((.92, -.02, -.38), (.06, .96, .26), ((-.04, .97, .20), (-.42, -.18, .88)), FIST, (.0, .06, -.15), .45),
            loom1=((.90, .04, -.46), (.14, .96, .12), ((.04, .98, .08), (-.36, -.10, .93)), FIST, (.02, .10, -.22), .45),
            fling=((.93, .34, -.10), (.80, .56, .20), ((.66, .72, .20), (-.35, .10, .93)), OPEN, (.10, .10, -.10), .5),
            fall1=((.84, -.06, .52), (.80, -.42, .42), ((.90, -.38, .22), (-.10, -.60, .79)), OPEN, (.0, .0, .05), .4),
            fall2=((.80, .10, .55), (.86, -.34, .38), ((.94, -.30, .16), (-.10, -.60, .79)), LIMP, (.0, .0, .05), .4))}


def arm(sd, w):
    """w = [(key, weight 0..1)]: later keys blended over earlier ones; -> dict for dev_ares.body (elbow, wrist as directions handled there)"""
    ks = KEY[sd]; u, fo, hr, fp, sh, rd = ks[w[0][0]]; u, fo = unit(u), unit(fo); H = axes(*hr); fp = fp; sh = np.array(sh, float)
    for k, t in w[1:]:
        if t <= 0: continue
        u2, f2, h2, p2, s2, r2 = ks[k]; u = sdir(u, u2, t); fo = sdir(fo, f2, t); H = srot(H, axes(*h2), t); fp = hblend(fp, p2, t); sh = sh * (1 - t) + np.array(s2) * t; rd = rd * (1 - t) + r2 * t
    return dict(u=u, fo=fo, H=H, hp=fp, sh=sh, ride=rd)


def pose(f, I, n, wound_px, cam, spin):
    """wound_px: where the wound must sit on the design screen (before the camera move); spin: how far (radians) he has toppled on screen"""
    t = f / 24.; hit = eo(f, I, I + 5, 2.0); a1 = ez(f, I + 2, I + 9); a2 = ez(f, I + 9, n + 1); lm = ez(f, -3, I + 1); fall = ez(f, I + 3, n + 3) ** 1.5
    lean = .20 + .06 * lm - .46 * hit - .22 * a2; yaw = .13 + .03 * lm - .10 * hit; br = .012 * math.sin(t * 3.0) * (1 - hit)
    R = rot('z', -spin - .03 + .02 * lm) @ rot('x', lean + br) @ rot('y', yaw)
    z = Z0 - 1.0 * hit - 1.6 * fall; tr = cam.at(wound_px, z) - R @ np.array([0., 0., Z0])
    arms = {}
    for sd in (-1, 1):
        d = 0 if sd < 0 else .6                                                    # the raised arm reacts a beat later
        q = arm(sd, [('loom0', 1.), ('loom1', lm), ('fling', eo(f, I + d, I + 5.5 + d, 1.9)), ('fall1', ez(f, I + 3 + d, I + 9)), ('fall2', a2)])
        S = np.array([sd * 2.32, .92, -.30]) + q['sh']; E = S + q['u'] * 2.75; arms[sd] = dict(E=E, W=E + q['fo'] * 2.45, hR=R @ q['H'], hp=q['hp'], sh=q['sh'], ride=q['ride'])
    #  the head: low in front of the chest, thrown back by the blow, then lolling to the side he falls to
    eye = np.array([-.16, 2.22, 1.50]) * (1 - hit) + np.array([.06, 2.52, .82]) * hit; eye = eye * (1 - a2) + np.array([.30, 2.42, .80]) * a2
    hy = -.30 + .10 * lm * 0 + .22 * hit + .16 * a2; hpit = -.10 - .03 * lm + .40 * hit - .16 * a2; hrol = -.05 + .07 * hit + .22 * a2
    head = eye + np.array([.05, -.36, -1.02])
    return dict(R=R, t=tr, head=head, eye=R @ eye + tr, yaw=hy, pitch=hpit, roll=spin + hrol, arms=arms, cloak=dict(time=t, stream=1. - .2 * hit, lift=.5 * hit + .9 * a1), hit=hit, a1=a1, a2=a2, lm=lm)
