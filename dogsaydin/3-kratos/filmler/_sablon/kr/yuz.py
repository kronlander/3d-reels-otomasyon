"""Baş ve yüz: üç boyutlu baş kabuğunun üstüne çizilen göz, kaş, burun, ağız, kırışık, sakal.  TASARIM buraya kahraman.py'den gelir,
bu dosyada kahramana özel renk ya da ölçü yoktur; yeni kahraman için genellikle hiç açmanız gerekmez.

Baş koordinatları: iki gözün ortası (0, 0), çene y = -1, tepe y = +1, x = kahramanın SOLU (yaw 0 iken ekranın sağı), z = bize doğru.
yaw < 0 başı ekranın soluna, yaw > 0 sağına çevirir (güvenli aralık -.65..+.65); pitch > 0 yukarı bakar; roll > 0 saat yönünde yatar."""
import math

import numpy as np

from motor.head3 import Head
from motor.ink import spl
from motor.karakter import mir
from motor.kit import spike, outline
from motor.paint import rgb
from kr.isik import isikta
from kr.sekil import yumusak, normaller, bolgeler, sekme, carp, golgele, aydinlat, islem, SIL

f32 = np.float32

# ---------------------------------------------------------------------------------------------------------------- ifadeler
# kic, kdis: kaşın iç ve dış ucu (+ yukarı) · cat: kaşların birbirine yaklaşması · kapak: göz açıklığı · kis: alt kapağın kısılması
# kapali: 1 = göz sıkıca kapalı · agiz: açıklık · aen: ağız yarı genişliği · dis: diş görünmesi · kose: + köşeler aşağı, - gülümseme
# alin, kasarasi: kırışıklar · bakisy: gözün dikey kayması · ip: dudak hırıltısı (öfke)
_AD = ('kic', 'kdis', 'cat', 'kapak', 'kis', 'kapali', 'agiz', 'aen', 'dis', 'kose', 'alin', 'kasarasi', 'bakisy', 'ip')
IFADE = dict(
    sakin=(-.010, .000, .000, .62, .24, 0., 0., .200, 0., .05, .15, .25, .000, 0.),
    kararli=(-.055, .005, .022, .56, .32, 0., 0., .200, 0., .40, .15, .80, .000, 0.),
    kaygi=(.078, -.006, .015, .86, .06, 0., .12, .185, 0., .55, .80, .45, .000, 0.),
    huzun=(.070, -.045, .030, .46, .28, 0., 0., .200, 0., .90, .80, .60, -.010, 0.),
    ofke=(-.090, .020, .045, .74, .26, 0., .10, .270, .9, .60, .30, 1., .000, .7),
    haykir=(-.070, .025, .035, .90, .12, 0., 1., .270, 1., .40, .40, .9, .000, .6),
    gulumse=(.012, .004, .000, .52, .58, 0., 0., .240, 0., -.75, .10, .0, .000, 0.),
    kapali=(-.010, -.010, .000, .0, .5, .55, 0., .200, 0., .10, .15, .20, .000, 0.))


def ifade(a, b=None, t=0.):
    """ifade('sakin') ya da ifade('sakin', 'kaygi', .4) (arası); sözlük de verilebilir: {'kapak': .9}, eksikler 'sakin'den gelir"""
    def tek(e):
        if isinstance(e, str):
            return dict(zip(_AD, IFADE[e]))
        d = dict(zip(_AD, IFADE['sakin']))
        d.update(e)
        return d
    A = tek(a)
    if b is None:
        return A
    B = tek(b)
    t = float(yumusak(0, 1, t))
    return {q: A[q] * (1 - t) + B[q] * t for q in _AD}


# ---------------------------------------------------------------------------------------------------------------- baş kabuğu
class Kafa(Head):
    """motor.head3.Head + kaş kemiği; ölçüleri TASARIM'dan alır"""

    def __init__(self, T):
        e, c, ks = T['yuz_eni'], T['cene'], T['kas_kemigi']
        self.ks = ks
        en = [(-1.0, .22 * c), (-.97, .33 * c), (-.91, .45 * c), (-.82, .55 * c), (-.70, .625 * c), (-.56, .67 * (.5 + .5 * c)), (-.40, .695),
              (-.22, .705), (0., .710), (.2, .712), (.4, .705), (.62, .675), (.8, .565), (.93, .36), (1.0, .05)]
        on = [(-1.0, .62), (-.93, .71), (-.82, .745), (-.66, .77), (-.48, .78), (-.28, .765), (-.08, .748), (.06, .755), (.2, .80), (.4, .80),
              (.6, .73), (.8, .56), (.93, .33), (1.0, .05)]
        arka = [(-1.0, .05), (-.9, .10), (-.72, .24), (-.5, .50), (-.2, .76), (.1, .88), (.4, .92), (.65, .86), (.85, .62), (.95, .34), (1.0, .05)]
        super().__init__(a=[(y, x * e) for y, x in en], f=on, b=arka, p=2.3, nose=(.12, -.06, -.42, -.49, .20 * T['burun']),
                         ear=(.700 * e, .10, -.36, -.12), cheek=.046, socket=.060)

    def _mid(self, x, y):
        def g(y0, sy, sx, a, x0=0.):
            return a * np.exp(-((y - y0) / sy) ** 2) * np.exp(-((np.abs(x) - x0) / sx) ** 2)
        return Head._mid(self, x, y) + self.ks * (g(.150, .062, .17, .045, .27) + g(.15, .05, .10, .02)) - g(.035, .045, .10, .012)


# yüzün düzlemleri: gölge kenarı bu düzlemlerin arasında kırılır (alın, şakak, elmacık, çene...), balon gibi yuvarlanmaz
_DUZLEM = [(None, .27, .30, .64, False), (.27, .66, .22, .66, True), (.05, .60, .11, .30, True), (.10, .52, -.16, .11, True),
           (None, .11, -.44, .11, False), (.24, .66, -.36, -.12, True), (.28, .64, -.68, -.36, True), (None, .28, -.76, -.44, False),
           (.30, 1.3, -1.3, -.68, True), (None, .30, -1.3, -.76, False), (.66, 1.3, -.68, .22, True)]


def _duzlemli(G, N, e=.05, kal=.50):
    x, y = G[..., 0], G[..., 1]

    def bant(v, a, b):
        return (yumusak(a - e, a + e, v) if a is not None else 1.) * (1 - yumusak(b - e, b + e, v))
    top = N * kal
    for xa, xb, ya, yb, iki in _DUZLEM:
        m = bant(np.abs(x), xa, xb) * bant(y, ya, yb)
        for sg in ((1, -1) if iki else (0,)):
            w = m * (yumusak(-.03, .03, x * sg) if sg else 1.)
            if w.sum() < 1e-3:
                continue
            n = (N * w[..., None]).reshape(-1, 3).sum(0)
            top = top + w[..., None] * n / (np.linalg.norm(n) + 1e-9)
    return top / (np.linalg.norm(top, axis=-1, keepdims=True) + 1e-9)


_ONB = {}


def kafa(T):
    """kahramanın baş kabuğu ve ızgaraları (süreç başına bir kez hesaplanır)"""
    key = tuple(T[q] for q in ('yuz_eni', 'cene', 'burun', 'kas_kemigi'))
    if key not in _ONB:
        h = Kafa(T)
        yg, sg = h._mesh(-1, .75, 1.12, 72, 70), h._mesh(-.42, 1, 0, 64, 96)
        yn, sn = normaller(yg, (0, 0, 0)), normaller(sg, (0, 0, 0))
        _ONB[key] = (h, yg, yn, _duzlemli(yg, yn), sg, sn)
    return _ONB[key]


class Iz:
    """yüzdeki noktaları ekrana düşürür; (cx, cy) iki gözün ortası, s = göz çizgisinden çeneye kaç piksel"""

    def __init__(self, T, cx, cy, s, yaw=0., pitch=0., roll=0., dusme=0.):
        self.H, self.yg, self.yn, self.yd, self.sg, self.sn = kafa(T)
        h = self.H
        self.s, self.k, self.dusme = s, .62 * (s / 400.) ** .75, dusme            # k: çizgi kalınlığı çizim boyuyla büyür
        self.yaw, self.pitch, self.roll = yaw, pitch, roll
        h.pose(0, 0, s, yaw, pitch, roll)
        q = h.P(np.array([[0., 0.]]))[0]
        h.pose(cx - q[0], cy - q[1], s, yaw, pitch, roll)
        o, c = h.P(np.array([[0, -.50]]))[0], h.P(np.array([[0, -.95]]))[0]
        self.o, self.d = o, (c - o) / (np.hypot(*(c - o)) + 1e-9)

    def J(self, p):
        """ağız açılınca alt çeneyi aşağı taşır"""
        p = np.asarray(p, float)
        if not self.dusme:
            return p
        v = (p.reshape(-1, 2) - self.o) @ self.d / self.s
        return (p.reshape(-1, 2) + np.outer(self.dusme * yumusak(.02, .40, v) * self.s, self.d)).reshape(p.shape)

    def P3(self, Q):
        return self.H.P3(Q)

    def P(self, xy, dz=0., cene=False):
        xy = np.atleast_2d(np.asarray(xy, float))
        q = self.H.P3(np.c_[xy, self.H.z(np.clip(xy[:, 0], -.64, .64), xy[:, 1]) + dz])
        return self.J(q) if cene else q

    def N(self, xyd):
        """burun noktaları: (x, y, orta çizgiden ne kadar önde)"""
        q = np.asarray(xyd, float)
        return self.H.P3(np.c_[q[:, 0], q[:, 1], self.H.z(0 * q[:, 0], q[:, 1]) + q[:, 2]])

    def S(self, xy, dz=0., kapali=False, kose=(), n=10, cene=False):
        return spl(self.P(xy, dz, cene), kapali, kose, n)


def _yuvar(c, rx, ry=None, n=30):
    a = np.linspace(0, 2 * math.pi, n)[:-1]
    return np.c_[c[0] + rx * np.cos(a), c[1] + (rx if ry is None else ry) * np.sin(a)]


# ---------------------------------------------------------------------------------------------------------------- göz ve kaş
def _goz_yer(T):
    b = T['goz_boy']
    return .300, -.008, .152 * (.5 + .5 * b), .090 * b


def _goz(C, iz, T, sg, p, pal, k, bak, kirp):
    kapali = float(np.clip(p['kapali'], 0, 1))
    kap = max(0., p['kapak'] * (1 - kirp) * (1 - kapali))
    kis = p['kis']
    egik = float(np.clip(-p['kic'] * 9, 0, 1))
    x0, y0, w, h = _goz_yer(T)

    def q(L):
        return mir([(x0 + u * w, y0 + v * h) for u, v in L], sg)
    ust = q([(-1.06, -.22), (-.55, -.16 + .72 * kap - .40 * egik * kap), (.04, -.05 + .98 * kap - .22 * egik * kap), (.60, -.08 + .80 * kap), (1.06, -.14 + .06 * kap)])
    alt = q([(-1.06, -.22), (-.45, -.60 + .40 * kis), (.08, -.76 + .50 * kis), (.62, -.58 + .40 * kis), (1.06, -.14 + .06 * kap)])
    U, A = iz.S(ust, .004, n=8), iz.S(alt, .004, n=8)
    E = np.vstack([U, A[::-1]])
    ic = None
    if kap > .05:
        C.fill(E, pal['ak'])
        C.clip(E)
        C.fill(np.vstack([U - [0, 30 * k], (U + [0, .40 * h * iz.s])[::-1]]), pal['ak_golge'])
        ic = iz.P([(sg * x0 + bak[0] - .010 * sg, y0 + bak[1] + p['bakisy'] - .004)], .006)[0]
        C.unclip()
    return dict(E=E, U=U, A=A, ic=ic, kap=kap, kapali=kapali)


def _goz_bitir(C, iz, T, sg, p, g, pal, k, seed, ink, isikli):
    """gölge düzlemlerinden sonra: iris, kapak gölgesi, kirpik çizgileri"""
    x0, y0, w, h = _goz_yer(T)
    E, U, A, ic, kap, kapali = (g[q] for q in ('E', 'U', 'A', 'ic', 'kap', 'kapali'))
    kis = p['kis']

    def q(L):
        return mir([(x0 + u * w, y0 + v * h) for u, v in L], sg)
    if ic is not None:
        C.clip(E)
        R = .053 * iz.s * T['goz_boy'] ** .5
        C.fill(_yuvar(ic, R * .94, R), pal['iris_koyu'])
        C.fill(_yuvar(ic, R * .74, R * .80), pal['iris'] * (1. if isikli else .82))
        C.fill(_yuvar(ic + [0, R * .26], R * .56, R * .45), np.clip(pal['iris'] * 1.3, 0, 1), .6)
        C.fill(_yuvar(ic, R * .34, R * .36), pal['bebek'])
        C.fill(np.vstack([U - [0, 40 * k], (U + [0, .30 * h * iz.s])[::-1]]), pal['bebek'], .42)
        C.unclip()
    if kapali > .02:                                                                # sıkılmış göz: kalın kıvrım + yelpaze
        cl = iz.S(q([(-1.1, -.30), (-.5, -.30), (.1, -.27), (.65, -.30), (1.12, -.42)]), .004)
        C.line(cl, (6.0 + 3.0 * kapali) * k, ink, taper=(.25, .2), press=.3, seed=seed + 1 + sg, alpha=min(1, kapali * 1.6))
        for i, (a, b) in enumerate((((.95, .25), (1.35, .55)), ((1.05, -.05), (1.5, .02)), ((1.0, -.55), (1.42, -.85)))):
            C.line(iz.S(q([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + .06), b]), .004), 3.0 * k, ink, taper=(.2, .6), seed=seed + 20 + i + sg * 7,
                   alpha=min(1, kapali * 1.3))
    if kap > .02:
        C.line(U, 8.0 * k, ink, taper=(.16, .10), press=.2, seed=seed + sg, tmin=.3,
               wfun=lambda t: .55 + .6 * np.sin(np.pi * np.clip(t * .85 + .12, 0, 1)))
        C.line(A, 2.4 * k, ink, taper=(.4, .25), seed=seed + 4 + sg)
        C.line(iz.S(q([(.98, -.10), (1.16, -.06), (1.30, -.14)]), .004), 3.8 * k, ink, taper=(.1, .8), seed=seed + 6 + sg)
    elif kapali <= .02:                                                             # yalnızca kırpma: tek yumuşak çizgi
        C.line(A, 5.5 * k, ink, taper=(.16, .10), press=.2, seed=seed + 4 + sg)
    C.line(iz.S(q([(-.70, .55 + .45 * kap), (.02, .74 + .52 * kap), (.80, .50 + .40 * kap)]), .01), 2.2 * k, ink, taper=(.45, .45), seed=seed + 8 + sg, alpha=.8)
    if T['yas'] > .2:                                                                # göz altı torbası
        C.line(iz.S(q([(-.60, -1.12 + .25 * kis), (.12, -1.44 + .30 * kis), (.92, -1.02 + .25 * kis)]), 0.), 2.4 * k, ink, taper=(.5, .5), seed=seed + 12 + sg,
               alpha=.8 * min(1., T['yas']))


def _kas(C, iz, T, sg, p, pal, ink, k, seed):
    gur, b0, b1, kn = T['kas_gur'], p['kic'], p['kdis'], p['cat']
    e = .8 + .5 * gur
    ust = [(.080 - kn, .150 + .040 * e + b0), (.21 - kn * .5, .182 + .050 * e + b0 * .7), (.39, .186 + .052 * e + (b0 + b1) * .4), (.545, .160 + .036 * e + b1)]
    alt = [(.585, .150 + b1), (.40, .176 + (b0 + b1) * .45), (.22, .142 + b0 * .8), (.085 - kn, .100 + b0)]
    Q = iz.S(mir(ust + alt, sg), .035, True, (0, 4, 7))
    C.fill(Q, pal['kas'])
    r = np.random.default_rng(seed + 9)
    n = 6 + int(7 * gur)
    ux, uy = np.array(ust).T
    for i in range(n):                                                            # üst kenarda dışa yatan kıllar
        u = (i + .5) / n
        xa = .10 - kn + (.44 + kn) * u
        yt = float(np.interp(xa, ux, uy))
        uz = .018 + .040 * gur * (.6 + .4 * r.random())
        q = iz.P(mir([(xa - .042, yt - .035), (xa + .040 + .030 * gur, yt + uz - .018 * u), (xa + .036, yt - .040)], sg), .045)
        C.fill(spike(q[0], q[1], q[2], .18, r.uniform(-.06, .06)), pal['kas'])
    P = iz.P(mir(ust + alt, sg), .035)
    for i in range(7):                                                            # kıl çizgileri
        u = .06 + .14 * i
        a, b = P[0] * (1 - u) + P[3] * u, P[7] * (1 - u) + P[4] * u
        d = (P[3] - P[0]) * .075
        C.line(spl([b * .75 + a * .25, (a + b) / 2 + d * .8, a + d * 1.4], n=6), 1.8 * k, pal['kas_hat'], taper=(.3, .6), seed=seed + 5 + i, alpha=.8)
    C.line(spl([P[7], P[6], P[5], P[4]], n=8), 2.8 * k, ink, taper=(.2, .5), seed=seed + sg)


# ---------------------------------------------------------------------------------------------------------------- burun, ağız, kırışıklar
def _burun_golge(iz, T, gy):
    """burnun yan düzlemi, alt yüzü ve yanağa düşen gölgesi (gy = gölge yanının işareti) -> gölge şekilleri"""
    b = T['burun']
    bx, uc, top = 1.0 + .30 * (b - .8), .165 + .035 * b, .030 * max(0., b - .9)

    def N(q):
        return iz.N(np.asarray(q, float) * [bx, 1, 1])
    yan = [(.05, .07, .05), (.058, -.12, .11), (.062, -.26, .15), (.050, -.36, uc), (.09, -.405, .12), (.16 + top, -.395, .05), (.145 + top, -.30, .06), (.11, -.18, .05), (.085, .0, .03)]
    alt = [(-.10, -.41, .12), (0, -.43 - top, uc - .02), (.10, -.41, .12), (.15, -.44, .05), (.06, -.47, .07), (0, -.48, .08), (-.06, -.47, .07), (-.14, -.44, .05)]
    dusen = [(.13, -.30), (.20, -.36), (.27, -.45), (.22, -.51), (.12, -.51), (.07, -.48), (.12, -.43)]
    return [(spl(N(mir(yan, gy)), True), 1., False), (spl(N(alt), True), .9, False), (iz.S(mir(dusen, gy), 0, True, (0,)), .8, False)]


def _burun(C, iz, T, pal, k, gy, seed, ink, p):
    """gy = gölge yanının işareti.  Yan düzlem ve alt yüz gölgede, ucu parlak, kanatlar mürekkepli"""
    b = T['burun']
    bx, uc = 1.0 + .30 * (b - .8), .165 + .035 * b

    def N(q):
        q = np.asarray(q, float) * [bx, 1, 1]
        return iz.N(q)
    top = .030 * max(0., b - .9)                                                   # iri burunda uç yuvarlaklaşır
    C.fill(spl(N(mir([(.022, -.05, .10), (.036, -.12, .125), (.040, -.19, .145), (.022, -.20, .15), (.014, -.13, .13)], -gy)), True, (0, 3)), pal['burun_acik'], .8)
    if T['yanak_guc'] > 0:                                                          # ucunda hafif kızarıklık
        C.fill(spl(N([(-.09, -.35, uc - .02), (0, -.29, uc), (.09, -.35, uc - .02), (.07, -.42, uc - .03), (0, -.44, uc - .02), (-.07, -.42, uc - .03)]), True), pal['yanak'], .45 * T['yanak_guc'])
    C.fill(_yuvar(N(np.array([(-gy * .035, -.350, uc)]))[0], .030 * iz.s, .021 * iz.s, 14), pal['parlak'], .75)
    for sg in (-1, 1):
        C.fill(spl(N(mir([(.035, -.452, .11), (.085, -.438, .09), (.105, -.458, .07), (.065, -.470, .085)], sg)), True), ink)
        C.line(spl(N(mir([(.10 + top, -.30, .09), (.155 + top, -.335, .07), (.175 + top, -.395, .055), (.148 + top, -.452, .045), (.10, -.462, .06)], sg))), 4.6 * k, ink,
               taper=(.5, .25), seed=seed + 90 + sg)
    C.line(spl(N(mir([(.072, .07, .04), (.062, -.05, .09), (.066, -.18, .13), (.075, -.27, .155)], gy))), 4.2 * k, ink, taper=(.5, .5), seed=seed + 95)
    C.line(spl(N([(-.070 - top, -.375, uc - .02), (-.042, -.425 - top * .5, uc), (0, -.442 - top, uc), (.046, -.425 - top * .5, uc), (.074 + top, -.375, uc - .02)])), 4.8 * k, ink,
           taper=(.3, .2), seed=seed + 96)
    if p['ip'] > .05:
        for i, (y, l) in enumerate(((.02, .06), (-.035, .075))):
            for sg in (-1, 1):
                C.line(spl(N(mir([(.03, y + .01, .06), (.075, y - .012, .07), (.105, y - .035, .05)], sg))), 2.6 * k, ink, taper=(.3, .5), seed=seed + 100 + i + sg, alpha=min(1, p['ip'] * 1.3))


def _agiz(C, iz, p, pal, k, seed, ink):
    aen, kose, dis, ip, ac = p['aen'], p['kose'], p['dis'], p['ip'], p['agiz']
    ym = -.625
    t = np.linspace(-1, 1, 41)
    at = np.abs(t)
    gap = .012 + dis * .050 + ac * .11
    kutu = min(1., dis + ac)
    cy = ym - kose * .060 * at ** 1.6 + .006 * (1 - t * t) - .02 * ac * at ** 2
    eu, el = 2. + 6. * kutu * (1 - .72 * ac), 2. + 4. * kutu * (1 - .72 * ac)      # öfkede köşeli, haykırırken yuvarlak ağız
    yu = cy + (ip * .045 + dis * .012) * (1 - at ** eu) ** (1 / eu)
    yl = cy - gap * (1 - at ** el) ** (1 / el)
    X = aen * t
    # alt dudak
    lo = np.c_[aen * .66 * t[::-1], ym - gap - .060 + .03 * at ** 2]
    C.fill(iz.J(iz.P(np.vstack([np.c_[X * .92, yl], lo]), .008)), pal['dudak'])
    PU, PL = iz.P(np.c_[X, yu], .01), iz.J(iz.P(np.c_[X, yl], .01))
    if gap > .03:
        Mz = np.vstack([PU, PL[::-1]])
        C.fill(Mz, pal['agiz'])
        C.clip(Mz)
        if ac > .25:
            tg = np.linspace(-.62, .62, 21)
            C.fill(np.vstack([iz.J(iz.P(np.c_[tg * aen, ym - gap * .62 + .03 * np.cos(tg * 2.2)], -.02)), iz.J(iz.P(np.c_[tg[::-1] * aen, np.full(21, ym - gap - .05)], -.02))]), pal['dil'])
        if dis > .15:
            PT = iz.P(np.c_[X, yu - .055 * dis * (1 - at ** 3)], .0)
            PB = iz.J(iz.P(np.c_[X, yl + .042 * dis * (1 - at ** 3)], .0))
            C.fill(np.vstack([PU, PT[::-1]]), pal['dis'])
            C.fill(np.vstack([PL, PB[::-1]]), pal['dis'])
            for L_ in (PT, PB):
                C.line(L_, 2.0 * k, ink, taper=(.1, .1), seed=seed + 3)
            for j, v in enumerate((-.78, -.52, -.28, 0, .28, .52, .78)):
                yy = float(np.interp(v, t, yu))
                C.line(iz.P([(aen * v, yy - .005), (aen * v * .99, yy - .046 * dis)], .0), 1.9 * k, ink, taper=(.2, .4), seed=seed + 20 + j, alpha=.8)
        C.unclip()
        C.line(PU, 4.6 * k, ink, taper=(.12, .12), press=.25, seed=seed + 1)
        C.line(PL, 5.0 * k, ink, taper=(.12, .12), press=.25, seed=seed + 2)
    else:
        C.line(PU, 5.0 * k, ink, taper=(.18, .18), press=.25, seed=seed + 1, wfun=lambda u: .7 + .5 * np.sin(np.pi * u))
    for sg in (-1, 1):
        c = float(np.interp(sg, t, cy))
        x = aen * sg
        d = -.05 if kose > 0 else .035
        C.line(iz.J(iz.S([(x - .02 * sg, c - .5 * d), (x + .02 * sg, c + .1 * d), (x + .025 * sg, c + d)], .0)), 3.2 * k, ink, taper=(.4, .5), seed=seed + 9 + sg)
    ll = ym - gap - .055
    C.line(iz.J(iz.S([(-aen * .5, ll + .012), (0, ll), (aen * .5, ll + .012)], .0)), 2.6 * k, ink, taper=(.45, .45), seed=seed + 12)


def _kirisik(C, iz, T, p, pal, k, seed, ink):
    yas, ka = T['yas'], p['kasarasi']
    for i, sg in enumerate((-1, 1)):
        if ka > .05:
            C.line(iz.S([(sg * .045, .23 + p['kic'] * .5), (sg * .060, .14), (sg * .044, .05)], .02), 3.4 * k, ink, taper=(.4, .5), seed=seed + 1 + i, alpha=min(1, ka))
        C.line(iz.S(mir([(.150, -.385), (.235, -.45), (.305, -.54), (.345, -.64 - .04 * p['kose'])], sg)), 3.6 * k, ink, taper=(.25, .6), seed=seed + 5 + i, alpha=.45 + .5 * yas)
        for j, (a, b) in enumerate((((.480, .035), (.59, .085)), ((.485, -.02), (.61, -.02)), ((.475, -.07), (.58, -.12)))):      # kaz ayağı
            C.line(iz.S(mir([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + .006), b], sg)), 2.4 * k, ink, taper=(.2, .65), seed=seed + 11 + j + i * 3,
                   alpha=min(1., .75 * yas + .8 * max(p['kapali'], .6 * p['kis'] if p['kose'] < 0 else 0)))
        if yas > .4:
            C.line(iz.S(mir([(.42, -.23), (.505, -.30), (.52, -.40)], sg)), 2.2 * k, ink, taper=(.5, .6), seed=seed + 50 + i, alpha=.6 * yas)
    fl = max(p['alin'], .5 * yas)
    for j, (y, wd) in enumerate(((.37, .28), (.46, .34), (.55, .28))):
        m = .03 * max(0., p['kic'] * 12) * (1 - j * .3)
        C.line(iz.S([(-wd, y - .01), (-wd * .45, y + .012 + m), (0, y + .004 + m * 1.4), (wd * .45, y + .012 + m), (wd, y - .01)], .01), 2.3 * k, ink,
               taper=(.45, .45), seed=seed + 30 + j, alpha=min(1, fl) * (.85 - .15 * j))


# ---------------------------------------------------------------------------------------------------------------- sakal, bıyık, saç
def kil_izi(iz):
    """(x, y, kalkıklık) -> ekran: yüzdeki kıl kökleri ve çenenin altından sarkan uçlar (çene düşünce birlikte iner)"""
    H_ = iz.H

    def P(pts, kalk=.04):
        pts = np.atleast_2d(np.asarray(pts, float))
        x, y = pts[:, 0], pts[:, 1]
        lf = pts[:, 2] if pts.shape[1] > 2 else np.full(len(x), kalk)
        zf = H_.z(np.clip(x, -.68, .68), np.maximum(y, -.985))
        dy = np.clip(-.97 - y, 0, 2)
        zh = (.64 - .16 * dy) * np.sqrt(np.clip(1 - (x / (.80 - .10 * dy)) ** 2, .05, 1))
        w = yumusak(1.06, .90, -y)
        z = zf * w + zh * (1 - w) + lf - .30 * yumusak(.66, .84, np.abs(x))
        q = H_.P3(np.c_[x, y, z])
        return iz.J(q) * yumusak(.60, .70, -y)[:, None] + q * (1 - yumusak(.60, .70, -y))[:, None]
    return P


def tutam(C, P, kok, uc, en, ton, pal, k, seed, bend=0., kalk=.05, uckalk=.05, tel=9, acik=False, dolgun=.15):
    """bir kıl tutamı: dolu şekil, alt yanında koyu mercek, akışı izleyen ince teller, istenirse açık renkli uç"""
    kok, uc = np.asarray(kok, float), np.asarray(uc, float)
    d = uc - kok
    n_ = np.array([-d[1], d[0]]) / (np.hypot(*d) + 1e-9)
    a, tip, b = P(np.array([(*(kok - n_ * en / 2), kalk), (*uc, uckalk), (*(kok + n_ * en / 2), kalk)]))
    S = spike(a, tip, b, dolgun, bend)
    n = len(S) // 2
    L, R = S[:n + 1], S[n:][::-1]
    m = min(len(L), len(R))
    L, R = L[:m], R[:m]
    r = np.random.default_rng(seed)
    C.fill(S, ton)
    t = np.sin(np.linspace(0, np.pi, m))[:, None] ** .6
    C.fill(np.vstack([R, (R + (L - R) * .34 * t)[::-1]]), np.clip(ton * .74, 0, 1), .8)
    if acik and m > 8:
        s0 = int(m * .45)
        tt = np.sin(np.linspace(0, np.pi, m - s0))[:, None]
        x0, x1 = L[s0:] * .75 + R[s0:] * .25, L[s0:] * .45 + R[s0:] * .55
        c = (x0 + x1) / 2
        C.fill(np.vstack([c + (x0 - c) * tt, (c + (x1 - c) * tt)[::-1]]), pal['kil_acik'], .8)
    for i in range(tel):
        u, s0, e = r.uniform(.06, .94), int(m * r.uniform(0, .22)), int(m * r.uniform(.72, 1.))
        q = (L * (1 - u) + R * u)[s0:e]
        if len(q) < 4:
            continue
        if e >= m - 2 and r.random() < .6:
            q = np.vstack([q, q[-1] + (q[-1] - q[-4]) * r.uniform(.8, 1.8)])
        C.line(q, r.uniform(.8, 1.4) * k, pal['kil_koyu'] if r.random() < .55 else pal['kil_acik'], taper=(.25, .85), press=.35, seed=seed * 7 + i, alpha=r.uniform(.30, .65))
    C.line(R, 1.9 * k, pal['murekkep'], taper=(.12, .7), press=.3, seed=seed * 5 + 2, alpha=.62)
    return S


def _sakal(C, iz, T, p, pal, k, seed, ink, f, lsx):
    """tam sakal: arkada koyu sıra, yanaktan ve çeneden akan tutamlar, dudağın altında uzun tutamlar, üstte bıyık"""
    aen, ac, dis, boy, en = p['aen'], p['agiz'], p['dis'], T['sakal_boy'], T['sakal_en']
    P = kil_izi(iz)
    r = np.random.default_rng(seed + 300)
    f2 = (f // 2) * 2                                                             # ikişer karede bir sallanır (elle çizim gibi)

    def sal(i):
        return .014 * math.sin(f2 * .16 + i * 1.3)

    def Y(y):                                                                     # çenenin altında kalan kısım boya göre uzar
        return y if y > -.97 else -.97 + (y + .97) * boy
    c0, c1 = pal['kil'], pal['kil_orta']
    c2 = pal['kil'] * .72 + pal['kil_koyu'] * .28
    if T['sakal'] == 'tam':
        dis_ = [(.64, .02), (.69, -.25), (.70 * en, -.55), (.66 * en, -.88), (.54 * en, Y(-1.22)), (.36 * en, Y(-1.50)), (.16 * en, Y(-1.64)), (0, Y(-1.67))]
        ic_ = [(.585, .02), (.52, -.25), (.42, -.42), (.27, -.505), (.10, -.50), (0, -.50)]
        O = np.array(ic_[::-1] + dis_)
        C.fill(P(spl(np.vstack([O, O[::-1][1:-1] * [-1, 1]]), True, n=5), .02), c2)
        sira = []
        for x, y in ((.46, -1.00), (.32, -1.10), (.16, -1.15), (0, -1.17)):
            for sg in ((1, -1) if x else (1,)):
                sira.append(((sg * x * en, Y(y)), (sg * x * .72 * en, Y(-1.60) - .05 * (1 - x) + r.uniform(-.04, .04)), .22, c2, .02, 9))
        for i, (x, y) in enumerate(((.635, .00), (.63, -.14), (.60, -.29), (.55, -.42))):
            for sg in (1, -1):
                sira.append(((sg * x, y), (sg * x * .96, y - .36 - .03 * i), .16, (c0, c1, c2)[i % 3], .04, 8))
        for i, (x, y) in enumerate(((.62, -.52), (.56, -.66), (.47, -.78), (.36, -.88), (.24, -.94), (.12, -.97))):
            for sg in (1, -1):
                sira.append(((sg * x, y), (sg * x * .80 * en, Y(y - .56 - .05 * (i % 2))), .20, (c1, c0, c2)[(i + (sg > 0)) % 3], .06, 11))
        for i, (x, y) in enumerate(((.24, -.74), (.13, -.77), (.0, -.78))):
            for sg in ((1, -1) if x else (1,)):
                sira.append(((sg * x, y), (sg * x * .70 * en + (0. if x else .012), Y(-1.46 - .05 * (x < .05))), .17 if x else .15, c0 if i == 1 else c1, .10, 11))
        sira.sort(key=lambda q: q[0][1])
        for i, (kok, uc, w, ton, kalk, tel) in enumerate(sira):
            v = r.uniform(.88, 1.08) * (.84 if kok[1] < -1. else 1.)
            tutam(C, P, kok, (uc[0] + sal(i) + r.normal(0, .015), uc[1]), w * r.uniform(.88, 1.12), np.clip(ton * v, 0, 1), pal, k, seed + 320 + i,
                  r.uniform(-.10, .10) - .05 * np.sign(kok[0]), kalk, kalk + .04, tel, kok[0] * lsx > .10 and r.random() < .5)
        for i in range(24):                                                       # tek tek teller
            x0 = r.uniform(-.50, .50)
            y0 = r.uniform(-1.0, -.60) if abs(x0) < .38 else r.uniform(-.60, -.10)
            ln = r.uniform(.20, .40)
            q = P(np.array([(x0, y0, .11), (x0 * .95 + sal(i) * .5, y0 - ln * .5, .12), (x0 * .85 + sal(i), max(y0 - ln, Y(-1.55)), .12)]))
            C.line(spl(q, n=8), r.uniform(1.3, 2.2) * k, pal['kil_acik'] if r.random() < .5 else pal['kil_koyu'], taper=(.3, .6), press=.4, seed=seed + 380 + i, alpha=r.uniform(.35, .7))
        g = [(-(aen + .15), -.60), (0, -.58), (aen + .15, -.60), (aen + .13, -.70), (0, -.70), (-(aen + .13), -.70)]
        carp(C, P(spl(np.array(g), True, n=5), .12), pal['golge'], .8)
    # ağız açıklığı, sonra bıyık (her yanda üç tutam)
    delik = [(0, -.632), (aen * .55, -.634), (aen * .80, -.644), (aen * .60, -.664 - .04 * dis - .10 * ac), (0, -.674 - .04 * dis - .11 * ac)]
    HP = P(spl(np.array(delik + [(-x, y) for x, y in delik[::-1]][1:-1]), True, n=6), .06)
    if T['sakal'] == 'tam':
        islem(C, SIL, lambda: C.fill(HP, '#000000'))
    pala = T['biyik_boy']
    for sg in (-1, 1):
        for j, (kok, uc, w) in enumerate((((.15, -.50), (aen + .15, -.80), .15), ((.03, -.475), (aen + .08, -.69), .15), ((.10, -.48), (aen + .11, -.75), .16))):
            uc = (kok[0] + (uc[0] - kok[0]) * pala, kok[1] + (uc[1] - kok[1]) * (.55 + .45 * pala))
            tutam(C, P, (sg * kok[0], kok[1]), (sg * uc[0] + sal(j + 40), uc[1]), w, (c0, c1, c1)[j], pal, k, seed + 420 + j + sg * 3, -.22 * sg, .13, .10, 9, sg * lsx > 0)
    C.line(spl(HP[:len(HP) // 2 + 2], n=4), 2.6 * k, ink, taper=(.3, .3), seed=seed + 460)
    return HP


def _yumusat(P, n=21):
    """kapalı çizginin basamaklarını yuvarlar (hareketli ortalama)"""
    if len(P) < 3 * n:
        return P
    w = np.hanning(n + 2)[1:-1]
    Q = np.vstack([P[-n:], P, P[:n]])
    return np.stack([np.convolve(Q[:, i], w / w.sum(), 'same')[n:-n] for i in (0, 1)], -1)


def _hacim_golgesi(iz, Lc, T, t0=.12, up=5):
    """sakalın yuvarlak hacmi: çene altındaki elipsoidin ışık görmeyen yanı -> gölge şekilleri"""
    from kr.sekil import _izo
    P, R = kil_izi(iz), iz.H.R
    boy = T['sakal_boy']
    gx, gy = np.linspace(-.90, .90, 44), np.linspace(.06, -1.0 - .75 * boy, 48)
    X, Y = np.meshgrid(gx, gy)
    ay = .55 + .42 * boy
    u, v = X / .84, (Y + .32 + .45 * boy) / ay
    ic = (u * u + v * v) < 1.
    N = np.stack([u / .84, v / ay * .8, np.sqrt(np.clip(1 - u * u - v * v, .015, 1)) / .55], -1)
    N /= np.linalg.norm(N, axis=-1, keepdims=True)
    d = (N @ R.T) @ Lc
    Q = P(np.c_[X.ravel(), Y.ravel(), np.full(X.size, .10)]).reshape(len(gy), len(gx), 2)
    import cv2
    boyut = (len(gx) * up, len(gy) * up)
    D = cv2.resize(d.astype(f32), boyut, interpolation=cv2.INTER_LINEAR)
    I_ = cv2.resize(ic.astype(f32), boyut, interpolation=cv2.INTER_LINEAR)
    return [_yumusat(q) for q in _izo((D < t0) & (I_ > .5), up, Q)]


# ---------------------------------------------------------------------------------------------------------------- hepsi
def palet(T, L):
    """TASARIM renklerinin bu ışıktaki halleri"""
    ten = isikta(L, T['ten'])
    p = dict(ten=ten, golge=L['golge'], acik=L['acik'], murekkep=L['murekkep'], t0=L['t0'], t1=L['t1'])
    p['yanak'] = isikta(L, T['yanak'])
    p['dudak'] = isikta(L, T['dudak'])
    p['ak'] = isikta(L, '#efe6d8') * .94
    p['ak_golge'] = p['ak'] * L['golge'] ** .6
    p['iris'], p['iris_koyu'], p['bebek'] = isikta(L, T['goz'], .4), isikta(L, T['goz'], .4) * .34, rgb('#0f0b0e')
    p['dis'], p['agiz'], p['dil'] = isikta(L, '#efe3cc'), isikta(L, '#341017'), isikta(L, '#a8454a')
    p['kil'], p['kil_koyu'], p['kil_acik'] = isikta(L, T['kil']), isikta(L, T['kil_koyu']), isikta(L, T['kil_acik'])
    p['kil_orta'] = p['kil'] * .55 + p['kil_acik'] * .45
    p['kas'], p['kas_hat'] = isikta(L, T['kas']), isikta(L, T['kas_koyu'])
    kz = np.maximum(L['kazanc'], 1.)
    p['burun_acik'] = np.clip(ten * kz * 1.08, 0, 1)
    p['parlak'] = np.clip(ten * kz * kz * .6 + .4 * rgb('#fff6e4'), 0, 1)
    return p


def yuz_ciz(C, iz, T, L, pal, ifd, f=0, bak=(0., 0.), kirp=0., seed=0, golge_ek=None, kulak=True):
    """başı C üstüne çizer (sakal hariç) -> dict(sil=dış çizgi, gozler, lsx=ışığın yanı).
    golge_ek: başlığın alna düşen gölgesi gibi ek gölge şekilleri (ekran px)"""
    H_, k, ink = iz.H, iz.k, L['murekkep']
    R, Lc = H_.R, L['yon']
    Lh = R.T @ Lc
    lsx = 1. if Lh[0] >= 0 else -1.
    burun = [H_.P3(H_.nose_profile())] if abs(iz.yaw) > .7 else []
    sil = iz.J(H_._sil([iz.yg, iz.sg], burun))
    C.fill(H_.skull(), pal['ten'])
    for sg in ((-1, 1) if kulak else ()):
        e = H_.ear(sg)
        if e['vis'] > 0:
            C.fill(e['outer'], pal['ten'])
            C.fill(e['inner'], pal['ten'] * pal['golge'])
            C.fill(e['tragus'], pal['ten'] * pal['golge'] ** 2)
            if sg * lsx < 0:
                carp(C, e['outer'], pal['golge'])
            outline(C, e['outer'], 4.6 * k, ink, seed + 1)
            C.line(e['inner'], 3.0 * k, ink, seed=seed + 2)
    C.fill(iz.J(H_.face()), pal['ten'])
    C.clip(sil)
    if T['yanak_guc'] > 0:                                                          # rüzgârdan kızarmış yanaklar
        for sg in (-1, 1):
            q = [(sg * (.435 + .165 * math.cos(a_)), -.270 + .085 * math.sin(a_) + .02 * math.cos(a_)) for a_ in np.linspace(0, 2 * math.pi, 18)[:-1]]
            C.fill(iz.S(q, .0, True, n=4), pal['yanak'], .34 * T['yanak_guc'])
            for i in range(4):                                                      # üç dört eğik kalem çizgisi
                u = .335 + .062 * i
                C.line(iz.S([(sg * (u + .025), -.215 + .004 * i), (sg * (u - .020), -.310 + .004 * i)], .005), 3.0 * k, pal['yanak'], taper=(.3, .3), seed=seed + 60 + i, alpha=.55 * T['yanak_guc'])
    for renk_, pts in (T['boya'] or ()):                                            # yüz boyası, dövme: [(renk, [(x, y), ...]), ...]
        C.fill(iz.S(pts, .004, True, n=8), isikta(L, renk_))
    for pts in (T['yara'] or ()):                                                   # yara izi: [(x, y), ...] orta çizgisi
        c = np.asarray(pts, float)
        w = .017 * np.sin(np.pi * np.linspace(.05, .95, len(c))) ** .6 + .004
        a, b = iz.S(c + np.c_[w, w * .15], .012, n=8), iz.S(c - np.c_[w, w * .15], .012, n=8)
        C.fill(np.vstack([a, b[::-1]]), np.clip(pal['ten'] * 1.12 + .05, 0, 1))
        C.line(a, 2.0 * k, ink, taper=(.35, .35), seed=seed + 250, alpha=.8)
        C.line(b, 2.6 * k, ink, taper=(.35, .35), seed=seed + 251, alpha=.5)
    gz = {sg: _goz(C, iz, T, sg, ifd, pal, k, bak, kirp) for sg in (-1, 1)}
    # gölge, orta, ışık: üç düz ton
    parca, tam = [], []
    for G, N, D, jw in ((iz.sg, iz.sn, iz.sn, False), (iz.yg, iz.yn, iz.yd, True)):
        P = H_.P3(G)
        P = iz.J(P) if jw else P
        parca.append((P, (N @ R.T)[..., 2], (D @ R.T) @ Lc, jw))
        tam.append(N @ R.T)
    sh, li = bolgeler(parca, pal['t0'], pal['t1'], temiz=(.24 * iz.s) ** 2)
    golge = [(sh, 1., True), (golge_ek, 1., False)]
    ust = Lh[1] > -.25
    bt, bo, kn = ifd['kic'], ifd['kdis'], ifd['cat']
    for sg in (-1, 1):                                                              # göz çukuru ve elmacığın altı: elle tasarlanmış gölgeler
        g_ = sg * lsx < 0
        cuk = [(.085 - kn * .5, .10 + bt * .6), (.20, .155 + bt * .7), (.38, .165 + (bt + bo) * .45), (.53, .125 + bo * .6), (.560, .040), (.50, -.030),
               (.38, -.050), (.20, -.045), (.105, -.020)]
        cuk = iz.S(mir(cuk, sg), .012, True)
        guc = ((.95 if ust else .6) if g_ else (.60 if ust else .32)) * (.6 + .4 * T['kas_kemigi'])
        golge.append((cuk, guc, False))
        if g_:
            carp(C, cuk, pal['golge'], .28)                                         # gölge yanındaki çukur bir ton daha koyu
        if T['cukur'] > 0:
            hol = [(.30, -.355), (.44, -.318), (.60, -.352), (.625, -.45), (.575, -.60), (.545, -.47), (.46, -.395), (.35, -.385)]
            golge.append((iz.S(mir(hol, sg), .0, True, (0, 3)), (.85 if g_ else .55) * T['cukur'], False))
    golge.append((iz.S([(-.17, -.725), (0, -.745), (.17, -.725), (.12, -.785), (0, -.81), (-.12, -.785)], 0, True, cene=True), .8, False))
    golge += _burun_golge(iz, T, -lsx)
    golgele(C, golge, pal['golge'])
    aydinlat(C, li, pal['acik'])
    C.unclip()
    # mürekkep
    _burun(C, iz, T, pal, k, -lsx, seed + 200, ink, ifd)
    for sg in (-1, 1):
        _goz_bitir(C, iz, T, sg, ifd, gz[sg], pal, k, seed + 100, ink, sg * lsx > 0)
        _kas(C, iz, T, sg, ifd, pal, ink, k, seed + 150 + sg)
    _agiz(C, iz, ifd, pal, k, seed + 300, ink)
    _kirisik(C, iz, T, ifd, pal, k, seed + 400, ink)
    # gölge kenarında birkaç kalem taraması
    P, bakis, d, _ = parca[1]
    ys = iz.yg[:, 0, 1]
    cr = sekme(P, bakis, d, pal['t0'], range(2, len(ys) - 2))
    C.clip(sil)
    for ci, (ya, yb, nmax) in enumerate(((.30, .58, 4), (-.36, -.12, 5), (-.94, -.70, 4))):
        sec, gor = [], set()
        for c in cr:
            if ya < ys[c[0]] < yb and c[0] not in gor:
                j = int(np.argmin(np.hypot(*(P[c[0]] - c[1]).T)))
                if abs(iz.yg[c[0], j, 0]) < .74 and bakis[c[0], j] > .18:
                    sec.append(c)
                    gor.add(c[0])
        rg = np.random.default_rng(seed * 31 + ci * 7 + 5)
        i, n = int(rg.integers(0, 2)), 0
        while len(sec) > 1 and i < len(sec) and n < nmax:
            sat, q, dr = sec[i]
            ln = (30 + 46 * rg.random()) * k * (.55 + .45 * math.sin(math.pi * (.15 + .7 * n / max(1, nmax - 1))))
            a = math.atan2(.55, -lsx)
            dd = dr * .6 + np.array([math.cos(a), math.sin(a)]) * .4
            dd /= np.hypot(*dd)
            C.line(spl([q - dd * ln * .2, q + dd * ln * .45 + np.array([-dd[1], dd[0]]) * ln * .05, q + dd * ln]), (1.9 + .8 * rg.random()) * k, ink, taper=(.08, .8), press=.3,
                   seed=seed + 510 + sat)
            n += 1
            i += 1 + int(rg.integers(0, 3))
    C.unclip()
    outline(C, sil, 8.0 * k, ink, seed + 600, tremor=.3)
    for sg in (-1, 1):                                                              # göz parıltısı: gölge almaz
        ic, kap = gz[sg]['ic'], gz[sg]['kap']
        if ic is not None and kap > .12:
            r_ = .0145 * iz.s
            C.clip(gz[sg]['E'])
            C.fill(_yuvar(ic + [lsx * r_ * 1.2, -r_ * 1.2], r_, None, 14), '#ffffff', .95)
            C.unclip()
    return dict(sil=sil, goz=gz, lsx=lsx)
