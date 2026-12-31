"""k10 "Kardeşin Deimos'u iki tanrı götürüyor."  THE CHILDHOOD WOUND, staged.
Night, a Spartan training yard: packed earth, a low mud-brick wall, a spear rack, a brazier.  Young Kratos (8) in the foreground
from behind, his right arm stretched up, the hand open.  Above the wall a black gauntlet the size of a man holds little Deimos (5)
up by one arm; the boy's free arm reaches down to his brother, the hands not quite meeting, the gap growing.
- "Kardeşin": the dark giants are only shapes against the clouds; a pale shaft of light falls on the boy.
- "Deimos'u": Deimos turns his face down to Kratos (the red birthmarks catch the light), calling out.
- "iki": Ares ignites: hair and beard burst into fire, eyes burn, red light floods the left of the yard.
- "tanrı": Athena blooms white-gold on the right, her face a slot of light; the yard is cut in red and gold.
- "götürüyor": the gods lift him higher; Kratos strains up on his toes.
Camera: one slow eased push with a slight crane up (never still, no snaps); parallax across sky / gods / yard / Kratos."""
import numpy as np, math, cv2
from motor import W, H, hizli
from motor.paint import rgb, f32, grid, smooth
from motor.ink import Cel
from motor.comp import blur, radial, screen, over, ease, bokeh
from motor.fx_core import put, noise, h1
from motor.fx_fire import flames, embers, PAL
from motor.fx_air import motes
from motor.kit import rim
from motor.karakter import rimlit
from kr.zaman import LEN, at
from kr.set_kit import cached, rig, layer_cam, M, PW, PH
from kr import cocuk_avlu as AV, cocuk_tanri as TN, cocuk_figur as FG, cocuk_yuz as Y
from kr import avlu_sdf as D, avlu_el as EL, avlu_kratos as KR8, avlu_ares as AR, avlu_athena as AT, avlu_set as ST

RED, RED2 = rgb('#ff5a1e'), rgb('#ffb04a')
GOLD, GOLD2 = rgb('#ffe9b0'), rgb('#cfe0ff')
MOON = rgb('#4a5f96'); BRAZ = rgb('#ff9d3a')
AFP = dict(rim='#c2340e', body='#ff5a1e', amber='#ff9a2a', hot='#ffd27a', core='#fff3c8', ink='#3a0e08', dark='#1c0506', maroon='#4a0f0c')
KH = (812., 798., 92.)                                   # young Kratos: head centre (design) and head radius


def ez(t): t = min(max(t, 0.), 1.); return t * t * (3 - 2 * t)


class Shot:
    id = 'k10'; n = LEN['k10']
    finish = dict(bloom=.42, bloom_thr=.70, vig=.26, grain=.014, soft=.14, halation='#ffc8a0', grade=('#0a0a18', (1.0, .98, 1.02), '#ffe6c0', .22), sat=1.04)

    def setup(self):
        self.sky = cached('k10_sky', AV.sky); self.yd = cached('avlu_yard', ST.yard); self.dn = cached('k10_dens', AV.dens)
        self.fD = at('k10', 8, "Deimos"); self.fI = at('k10', 8, 'iki'); self.fT = at('k10', 8, 'tanrı'); self.fG = at('k10', 8, 'götürüyor')
        self.ar = D.plates('avlu_ares', AR.make); self.at_ = D.plates('avlu_athena', AT.make)
        self.X, self.Y = grid()

    # ------------------------------------------------------------ timing
    def beats(self, f):
        rA = ez((f - (self.fI - 1)) / 6.); rB = ez((f - (self.fT - 1)) / 7.)
        look = ez((f - (self.fD - 2)) / 7.)
        rise = 46 * ez(f / (self.n - 1.)) + 74 * ez((f - (self.fG - 4)) / (self.n - self.fG + 4))
        strain = ez((f - (self.fG - 2)) / 12.) + .25 * ez((f - (self.fI)) / 8.)
        return rA, rB, look, rise, strain

    def frame(self, f):
        t = f / 24.; rA, rB, look, rise, strain = self.beats(f)
        # camera: a slow push all shot, then through "götürüyor" it keeps pushing and drifts up toward the gap between the brothers'
        # hands (eased in and out, still moving on the last frame), ending about 1.34x
        u0 = ease(f / (self.n - 1.)); f0 = self.fG - 5; v = min(max((f - f0) / (self.n - 1. - f0), 0.), 1.)
        pu = .72 * v * v * (3 - 2 * v) + .28 * v * v
        z = 1.0 + .035 * u0 + (1.34 - 1.035) * pu
        st = (z, -12. * u0 * (1 - pu) - 34. * pu + 1.2 * math.sin(f * .17), -24. * u0 * (1 - pu) - 95. * pu + .8 * math.sin(f * .13 + 2.))
        cS, cG, cY, cB, cK = layer_cam(st, .35), layer_cam(st, .72), layer_cam(st, .86), layer_cam(st, 1.0), layer_cam(st, 1.32)
        X, Y_ = self.X, self.Y
        fk = 1 + .07 * noise(t * 4.3, 3., 0, 5) + .04 * noise(t * 11, 1., 0, 6)            # brazier flicker
        ff = 1 + .10 * noise(t * 5.1, 7., 0, 3)                                         # god-fire flicker
        # ---------------- sky + the gods' light in the clouds
        img = cS.plate(self.sky)
        dn = cS.plate(self.dn)
        mG = lambda P: cG.spt(P)
        aH = mG(np.array([[450., 100.]]))[0]; bH = mG(np.array([[1495., 130.]]))[0]
        ga = radial(aH[0], aH[1] + 60, 900, 760, 1.5); gb = radial(bH[0], bH[1] + 40, 900, 760, 1.5)
        img = img + ((.10 + .9 * dn) * ga * rA * ff)[..., None] * RED * .55 + ((.10 + .9 * dn) * gb * rB)[..., None] * GOLD * .50
        # the pale shaft on the boy (before the reveal it is the only light up there)
        g0 = cB.spt(np.array([[975., 300. - rise]]))[0]
        col_ = np.exp(-((X - g0[0] - (Y_ - g0[1]) * .06) / (120 + .10 * np.clip(g0[1] - Y_, 0, None))) ** 2) * smooth(g0[1] + 420, g0[1] - 60, Y_)
        img = img + (col_ * (.16 + .10 * rB))[..., None] * rgb('#d8dcff') * (1 + .5 * dn[..., None])
        # ---------------- gods: Ares (left) holding his cupped gauntlet forward, Athena (right)
        br = 3 * math.sin(t * 1.3)
        HD = np.array([1030., 392. - rise])                                          # the cupped hand (design px)
        P, Q = self.ar, self.at_; z_ = cG.z
        # Ares: plates sculpted once in two lights (moon-dark, his own fire); breathing = a slow swell about the wall line
        Ab = D.about(390, 640, 1 + .0012 * br, 1 + .0022 * br); hr = .010 * math.sin(t * .9 + .6) + .018 * ez((f - (self.fG - 4)) / 14.); Ah = D.about(400, 400, rot=hr, ty=-br * .55, tx=1.5 * math.sin(t * .7))
        mix = lambda n, r, M_: D.place(P[n + '0'], AR.SC, cG, M_) * (1 - r) + D.place(P[n + '1'], AR.SC, cG, M_) * r if 0 < r < 1 else D.place(P[n + ('1' if r >= 1 else '0')], AR.SC, cG, M_)
        body = mix('body', rA, Ab); gold = D.place((np.repeat(P['gold'][0][..., None], 4, 2),) + P['gold'][1:], AR.SC, cG, Ab)[..., 0]
        body[..., :3] += (gold * rB * .5)[..., None] * (GOLD - body[..., :3])
        top = np.clip(D.place((np.repeat(P['top'][0][..., None], 4, 2),) + P['top'][1:], AR.SC, cG, Ab)[..., 0], 0, 1)[..., None]
        head = mix('head', rA, Ah); ap = lambda M_, q: np.asarray(q, float) @ M_[:, :2].T + M_[:, 2]; XH = lambda q: mG(ap(Ah, q))
        sho = mG(ap(Ab, P['shoulder'][None]))[0]
        # a low warm glow behind him separates the armour from the clouds once he burns
        am = body[..., 3]; img = img + (np.clip(blur(am, 34.) * 1.25 - .3 * am, 0, 1) * rA * ff)[..., None] * RED * .34
        img = over(img, body)
        G = cB.spt(HD[None])[0]; CE = EL.picture(G, 100 * cB.z, sho, look, rise, t, rA, rB, f, ez((f - (self.fG - 2)) / 10.))
        D.paste(img, CE['all']); img = over(img, body * top); img = over(img, head)
        # hair, beard, moustache: before "iki" a dark smoulder with the same silhouette, then they burst into fire
        Ce = Cel()
        for q in P['pts']['slits']: Ce.fill(XH(q), rgb('#3a1410') * (1 - rA) + rgb('#fffbe0') * rA); Ce.line(np.vstack([XH(q), XH(q)[:1]]), 2.0 * z_, rgb('#7a2414') * (1 - rA) + rgb('#ffb04a') * rA, taper=(0, 0))
        Le = Ce.layer(); img = over(img, Le)
        Ch, Cb1 = AR.flames_of(P['pts'], XH, z_, t * (1.0), .62 + .38 * rA + .16 * math.sin(math.pi * min(max((f - self.fI) / 12., 0.), 1.)), 1 - (1 - rA) ** 3)
        Lh, Lb1 = Ch.layer(), Cb1.layer(); img = over(img, Lb1); img = over(img, Lh)
        if rA > .01:
            fl = (Lh[..., :3] + Lb1[..., :3] * (1 - Lh[..., 3:4])) * rA; img = img + blur(fl, 16) * .14 + blur(fl, 64) * .34 * ff
        for e in P['pts']['eyes']:
            e = XH(e[None])[0]; img = img + (radial(e[0], e[1], 30 * z_, 17 * z_, 2.) * (.06 + .75 * rA) * ff)[..., None] * rgb('#ffb04a') + (radial(e[0], e[1], 84 * z_, 52 * z_, 2.) * .26 * rA * ff)[..., None] * RED2
        ahead = XH(np.array([[400., 200.]]))[0]
        # Athena: same method; crest and hair are separate plates that move
        lift = 5. * rB * (1 - .45 * ez((f - self.fT - 6) / 20.)); Bb = D.about(1560, 640, 1 + .0010 * br, 1 - .0016 * br, rot=.0035 * math.sin(t * .8 + 2.)); r_ = rB
        def plate(n, sw=None):
            g_ = lambda k: D.place(Q[f'{n}{k}'] if sw is None else D.swayed(Q[f'{n}{k}'], AT.SC, sw[0], t, sw[1], lift=sw[2] * lift, ph=sw[3]), AT.SC, cG, Bb)
            return g_(0) if r_ <= 0 else (g_(1) if r_ >= 1 else g_(0) * (1 - r_) + g_(1) * r_)
        red = D.place((np.repeat(Q['red'][0][..., None], 4, 2),) + Q['red'][1:], AT.SC, cG, Bb)[..., 0]
        LA = np.zeros((H, W, 4), f32)
        for n, sw in (('hairb', (300., 5., 2.2, 0.)), ('crest', (150., 2.5, 1., 1.)), ('body', None), ('hairf', (300., 3.6, 1.4, .8)), ('crestf', (150., 2.0, 1., 1.))):
            q = plate(n, sw)
            if n == 'body': q[..., :3] += (red * rA * (.55 - .25 * rB))[..., None] * (RED2 - q[..., :3]) * q[..., 3:4]                        # Ares's fire on her near edge
            LA = hizli.kat4(LA, q)
        mb = LA[..., 3]; img = img + (np.clip(blur(mb, 40.) * 1.3 - .3 * mb, 0, 1) * rB)[..., None] * GOLD * .50
        img = over(img, LA)
        for e in Q['pts']['eyes']:
            e = mG(ap(Bb, e[None]))[0]; img = img + (radial(e[0], e[1], 17 * z_, 9 * z_, 2.) * (.05 + .28 * rB))[..., None] * GOLD
        # ---------------- the yard (albedo x light)
        yd = cY.plate(self.yd)
        alb, al, topm, front, grd, rk = yd[..., :3], yd[..., 3], yd[..., 4], yd[..., 5], yd[..., 6], yd[..., 7] * 0
        bz = cB.spt(np.array([AV.BRAZ]))[0]; bfire = bz + [0, -160 * cB.z]
        lb = radial(bfire[0], bfire[1], 900, 650, 1.6) * 1.05 * fk + radial(bz[0], bz[1], 380, 160, 1.4) * .6 * fk
        wl = cY.spt(np.array([[0., AV.WALL_BASE]]))[0][1]
        beyond = smooth(wl + 30, wl + 220, Y_)                                          # light over the wall reaches the ground past its shadow
        la = (topm * 1.6 + grd * beyond * .55 + rk * .5) * smooth(1350, 200, X) * rA * ff
        lbb = (topm * 1.6 + grd * beyond * .50 + rk * .4) * smooth(650, 1700, X) * rB
        lt = MOON * .55 + lb[..., None] * BRAZ * 1.1 + la[..., None] * RED * 1.0 + lbb[..., None] * GOLD * .95
        lt = lt * (1 - .35 * front[..., None] * (1 - lb[..., None]))
        Lyd = np.dstack([alb * lt * al[..., None], al])
        img = over(img, Lyd)
        rs, Lr = ST.rack(cY.spt, cY.z, rA * ff, rB, fk); img = img * (1 - .55 * rs[..., None]); img = over(img, Lr)
        # ---------------- the gauntlet with Deimos in it (one sculpted scene, kr.avlu_el)
        gn = 1 + .16 * max(rA, rB)                                                # the shaft holds on the boy while the gods burn: he stays the clearest thing
        fr_, fx0, fy0 = CE['front']; km = CE['g'].isg('k_*').astype(f32); p_ = (fr_.shape[0] - km.shape[0]) // 2; km = np.pad(km, p_)[..., None]
        D.paste(img, (np.concatenate([fr_[..., :3] * (1 + (gn - 1) * km), fr_[..., 3:]], -1).astype(f32), fx0, fy0))
        up_ = np.array([gn, gn, gn, 1.], f32)
        lit = lambda L_: rim(rim(L_ * up_, 3 * cB.z, 2, RED2, .8 * rA, .8), -3 * cB.z, 1.5, GOLD, .9 * rB, .8)
        img = over(img, lit(CE['ears'])); img = over(img, lit(CE['face']))
        # ---------------- brazier and its fire
        Cb = Cel(); base, rc = AV.brazier(Cb, bz, cB.z)
        Lb = Cb.layer(); Lb = rim(Lb, 3, 2, RED2, .4 * rA, 1.5); Lb = rim(Lb, -3, 2, GOLD, .5 * rB, 1.5); img = over(img, Lb)
        Cf = Cel(); flames(Cf, base, 150 * cB.z, t, 5, pal=PAL, hot=False, rows=2, spread=.12, b=.20, hz=1.4, sway=.15, lw=1.4, dens=1.3)
        Lf = Cf.layer(); img = put(img, Lf); img = img + blur(Lf[..., :3], 12) * .6 + blur(Lf[..., :3], 46) * .35
        # ---------------- young Kratos (foreground, from behind)
        kh = cK.spt(np.array([KH[:2]]))[0]; s = KH[2] * cK.z
        dh = CE['tip']; sk = s
        tgt = kh + sk * np.array([1.12 - .10 * strain, -(.96 + .10 * look + .40 * strain)])       # the wrist, straining up beside his head right under his brother's hand
        S_, cam_, pt = KR8.build(kh[0], kh[1] - 8 * strain, sk, tgt, strain, look, t)
        rl = [((-.9, -.5), '#ff6a1e', .9 * rA * ff, .05 * sk, (-.7, .5, 0)), ((-.9, -.5), '#ffd08a', .9 * rA, .018 * sk, (-.7, .5, 0)), ((.95, -.3), '#ffb060', .9 * fk, .030 * sk, (.8, .2, 0)),
              ((.2, -1), '#ffe9b0', .9 * rB, .02 * sk, (.1, .8, 0)), ((0, -1), '#8a9ae0', .5 * (1 - rA), .016 * sk, (0, 1, 0))]
        K, gK = KR8.draw(S_, cam_, pt, (.80, .30, .52), rl, lw=3.2 * cK.z); D.paste(img, K)
        self.gap = (dh, cam_.px(pt['tip']))
        # ---------------- air: brazier embers, Ares's sparks, motes in the shaft
        img = put(img, embers(f, 40, 7, box=(int(bz[0] - 140), int(bz[1] - 420), int(bz[0] + 120), int(bz[1] - 140)), wind=(-20., -130.), near=.10, size=1.0, life=2.0, gain=fk))
        if rA > .01:
            ah = ahead
            img = put(img, embers(f, 60, 19, box=(int(ah[0] - 200), int(ah[1] - 260), int(ah[0] + 220), int(ah[1] + 80)), wind=(30., -160.), near=.08, size=1.1, life=1.6, gain=rA * ff))
        img = img + motes(f, 80, 13, np.clip(col_ * 2.2, 0, 1), '#e8ecff', (4., -10.), 1.3, .7)
        return np.clip(img, 0, 4).astype(f32)
