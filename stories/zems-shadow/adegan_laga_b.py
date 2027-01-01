# ############################################################ jeda di antara dua duel
YT = YP + .9                                                                   # sumbu duel
JL = 2.7
ZL, BL = rot(YT) @ V(0, 0, -JL), rot(YT) @ V(0, 0, JL)


def jeda(m, T, n="jeda"):
    seting(m, T)
    pilar_semua(m, T, n)
    debu_pilar(m, T, n, (4, 5, 8, 9))
    tanpa_bayang(m)


PD = dict(lepas=True, ka=(-.78, 1.35, .30), arah_alat=(-.30, -.72, .62))       # pedang diturunkan di samping badan


def lelah(m, T):
    jeda(m, T, "lelah")
    b = bicara(T, *U["tired yet"][:2])
    nf = sin(2 * pi * 2.3 * T)                                                 # napas tersengal
    zems(m, T, ZL, YT, "ll", **PD)
    bayangan(m, T, BL, YT + pi, "lb2", ka=(-.46, 1.18, .62), ki=(.44, 1.20, .60), jari=("batu", "batu"), arah=(V(.1, -1, .2), V(-.1, -1, .2)), lean=.62 + .05 * nf, bob=-.12 + .05 * nf, nod=-.42, rasa=dict(buka=max(.9 * b, .28 + .15 * nf), marah=.35, mata=.95, senyum=.2, sedih=.25))


def seru(m, T):
    jeda(m, T, "seru")
    b = bicara(T, *U["this is fun"][:2])
    zems(m, T, ZL, YT, "sr", rasa=dict(buka=.5 * b, mata=.90, marah=.0, alis=-.05, senyum=.95, lirik=(0, .03)), turn=.05 * sin(2 * T), **PD)
    bayangan(m, T, BL, YT + pi, "sb2", lean=.3, ka=(-.46, 1.18, .62), ki=(.44, 1.2, .6))


def juga(m, T):
    jeda(m, T, "juga")
    a, c, _ = U["me too wait no"]
    b = bicara(T, a, c)
    t1, t2 = a + .36, a + .74                                                  # "Wait.", "No!"
    j = ease(a - .06, a + .05, T) * (1 - ease(t1 - .06, t1 + .03, T))          # melompat gembira
    k = ease(t1 - .04, t1 + .05, T) * (1 - ease(t2 - .05, t2 + .04, T))        # membeku
    s = ease(t2 - .05, t2 + .05, T)                                            # menyilangkan tangan
    lo = abs(sin(pi * (T - a + .06) / .22)) * j
    ka = (1 - j - k - s) * V(-.5, 1.5, .5) + j * V(-.95, 3.15, .25) + k * V(-.85, 2.45, .55) + s * V(.30, 2.10, .86)
    ki = (1 - j - k - s) * V(.5, 1.5, .5) + j * V(.95, 3.15, .25) + k * V(.85, 2.45, .55) + s * V(-.30, 2.05, .74)
    bayangan(m, T, BL + V(0, .42 * lo, 0), YT + pi, "jb", ka=tuple(ka), ki=tuple(ki), jari=("kertas" if s < .5 else "batu",) * 2, arah=(lerp(V(-.2, 1, .2), V(.9, .5, .2), s), lerp(V(.2, 1, .2), V(-.9, .5, .2), s)), telapak=(V(0, 0, 1), V(0, 0, 1)),
             lean=-.08 * j + .12 * s, rasa=dict(buka=1.1 * b, tawa=float(j > .5), senyum=1.0 * j - .6 * s, marah=1.0 * s, mata=1.05 + .55 * k, lirik=(.9 * sin(9 * (T - t1)) * k, 0)))
    zems(m, T, ZL, YT, "jz", **PD)


MT = float(T_WUJUD)


def penuh(m, T):
    """"Full power.": rambut dan mata menyala biru, batu-batu terangkat."""
    d = meledak(T, MT)
    b = bicara(T, *U["full power"][:2])
    seting(m, T, redup=.46 * ease(MT - .03, MT + .25, T))
    pilar_semua(m, T, "penuh")
    tanpa_bayang(m)
    p = ease(T_PENUH, T_PENUH + .25, T) * (1 - ease(MT - .10, MT, T))
    u = ease(MT - .05, MT + .05, T)
    zems(m, T, ZL, YT, "pn", daya=d, angin=1.2 * u, lepas=True, ka=tuple(lerp(V(*PD["ka"]), V(-.72, 1.62, .55), u)), arah_alat=tuple(unit(lerp(V(*PD["arah_alat"]), V(-.35, -.25, .90), u))), bob=-.10 * u + .05 * hantam(T - MT, .4), lean=.10 * u, rasa=dict(buka=.5 * b, mata=.90 - .55 * p, marah=.15 + .4 * u, senyum=.35))
    tg = ease(MT + .02, MT + .14, T)
    dp = ease(MT + .55, MT + .80, T)
    bayangan(m, T, BL + rot(YT) @ V(0, 0, .5 * tg), YT + pi, "pb2", ka=tuple(lerp(V(-.5, 1.5, .4), lerp(V(-.30, 2.55, .80), V(-.72, 1.62, .55), dp), tg)), ki=tuple(lerp(V(.5, 1.5, .4), lerp(V(.30, 2.55, .80), V(.66, 1.60, .30), dp), tg)), jari=("kertas" if dp < .5 else "batu", "kertas" if dp < .5 else "batu"), lean=-.20 * tg * (1 - dp) + .15 * dp, rasa=dict(marah=.9 * dp, mata=1.15, sedih=.3 * tg * (1 - dp), senyum=.9 * dp - .2), daya=dp)
    apung(m, T, ZL + rot(YT) @ V(0, 0, 1.0), 4.6, 16, 5, .9 * ease(MT + .05, MT + .9, T), .36)
    debu(m, ZL + V(0, .05, 0), T - MT, 2.0, 8, .8, .5)
    if T > MT + .05 and not HL.merekam():
        q = np.random.default_rng(int(T * 15))
        for _ in range(3):
            a = q.uniform(0, 6.28)
            petir(m, ZL + V(.4 * sin(a), q.uniform(.6, 2.8), .4 * cos(a)), ZL + V(2.2 * sin(a), q.uniform(.1, 3.4), 2.2 * cos(a)), T, 6, .022, .20)


penuh2 = penuh


@di_efek
def e_penuh(T, eye):
    c = ZL + V(0, 1.9, 0)
    return X.cincin_suar(c, T - MT, 7.5, X.ES_, .5, .04) + X.cincin_suar(c, T - MT - .05, 13, X.ES_, .6, .03) + X.cincin_suar(ZL + V(0, .15, 0), T - MT, 12, X.ES_, .55, .035, V(0, 1, 0)) + X.tanah_retak(ZL, T - MT, X.ES_, 3.6, 2.2, 5.0) + (X.cincin_suar(BL + V(0, 1.9, 0), T - MT - .58, 7.0, X.UNGU_, .5, .04) if T > MT + .5 else [])


# ############################################################ AKSI 2 (24 ketuk): kekuatan penuh
MZ2 = dict(mata=.80, marah=.55, senyum=.45)
MB2 = dict(mata=1.1, marah=.8, senyum=.8)


def panggung2(m, T, n, redup=.46, lewat=(), bayang_=False, **a):
    seting(m, T, redup=redup, **a)
    pilar_semua(m, T, n, lewat)
    if not bayang_:
        tanpa_bayang(m)


class DuelGerak(Duel):
    """Duel yang pusat dan arahnya berpindah menurut waktu."""

    def __init__(s, nama, gerak, kena, cf, af):
        super().__init__(nama, gerak, kena)
        s.cf, s.af = cf, af

    def atur(s, T):
        s.c, s.A = np.asarray(s.cf(T), float), rot(float(s.af(T)))
        return s

    def __call__(s, m, T, *a, **k):
        s.atur(T)
        return super().__call__(m, T, *a, **k)

    def titik(s, k):
        s.atur(k)
        return super().titik(k)


# ------------------------------------------------------------ A: keduanya menjadi garis cahaya yang beradu di seluruh gurun
LAMBAT["sinar"] = [(f(0), 1), (g(-.2), 1), (g(4.4), 1)]
_kc = (1, 1.5, 2, 2.5, 3, 3.5, 4)
_pc = np.array([(0, 4.2, 0), (-7.5, 8.0, -7), (6.5, 11.5, -10), (11.0, 5.0, 2), (-3.0, 15.0, -4), (-10, 7.5, 4), (1, 19.0, -6)], float)
_ac = (.3, 2.1, -.8, 1.2, 3.6, .5, 2.4)
_jc = ("silang", "datar", "atas", "balik", "silang", "bawah", "silang")
_sk = {j: kena(0, j)[2][1] for j in JENIS}


def _jejak_sinar(t, sisi):
    """Letak Zems (sisi 1) atau bayangannya (-1) sebagai cahaya: di antara dua bentrokan masing-masing melengkung keluar di sisinya."""
    k = np.array([g(0)] + [g(q) for q in _kc])
    P = np.vstack((V(0, 1.6, 0), _pc))
    i = int(np.clip(np.searchsorted(k, t) - 1, 0, len(k) - 2))
    u = float(np.clip((t - k[i]) / (k[i + 1] - k[i]), 0, 1))
    u = u * u * (3 - 2 * u)
    a, b = P[i], P[i + 1]
    if i == 0:
        a = (ZL if sisi > 0 else BL) + V(0, 1.6, 0)
    d = b - a
    s = unit(np.cross(d, V(.2, 1, .1))) * sisi
    return lerp(a, b, u) + s * (4.2 + 1.5 * (i % 3)) * sin(pi * u) + V(0, 1.4 * sin(pi * u) * (i % 2), 0)


def sinar(m, T):
    panggung2(m, T, "sinar")
    t0 = g(0)
    if T < t0 + .10 or HL.merekam():
        u = ease(t0 - .2, t0 + .02, T)
        zems(m, T, ZL, YT, "sn1", daya=1, angin=1, lepas=True, ka=(-.90, 1.55, -.10), arah_alat=(-.45, -.25, -.85), lean=.45, bob=-.34 * u, rasa=MZ2)
        bayangan(m, T, BL, YT + pi, "sn2", daya=1, angin=1, lepas=True, ka=(-.90, 1.55, -.10), arah_alat=(-.45, -.25, -.85), lean=.45, bob=-.34 * u, rasa=MB2)
    if HL.merekam():
        return
    for p, w, s in ((ZL, CAHAYA, 1), (BL, UNGU_C, -1)):
        for k in range(2):
            debu(m, p, T - t0 - .03 * k, 2.4 + 1.2 * k, 8, .9, .5)
        serpihan(m, T - t0, p + V(0, .1, 0), 20, 9, .5, 41 + s, (0, 5, 0), 14)
        if T > t0:
            q = np.array([_jejak_sinar(x, s) for x in np.linspace(max(t0, T - .30), T, 22)])
            w_ = np.linspace(.01, .15, 22)
            for a, b, r in zip(q, q[1:], w_):
                m.rod(a, b, r, w, .9, 8)
            m.ball(q[-1], V(.34, .34, .34), w, 1.0, n=13, m=9)
            m.ball(q[-1], V(.2, .2, .36), BY_TERANG, 1.0, n=11, m=8)
    for i, (k, c, a, j) in enumerate(zip(_kc, _pc, _ac, _jc)):                 # sosok mereka terlihat sekejap tepat saat beradu
        t = T - g(k)
        if -.045 < t < .15:
            K, D = _sk[j]["ka"], _sk[j]["D"]
            y = JENIS[j][2]
            fn = lambda g_, r: tampil(g_, T, "zems", V(0, -y, -DJ), 0.0, id="kl%d" % i, ka=K, ki=(.66, 1.7, .2), lepas=True, arah_alat=D, lean=.25, daya=1, mentah=True, feet=[(V(-.25, -y + .55, -DJ - 1.0), None, tilt(.9)), (V(.25, -y + .9, -DJ + .2), None, tilt(.2))], rasa=r)
            kembar(m, T, fn, c, a, MZ2, MB2)


sinar2 = sinar3 = sinar


@di_efek
def e_sinar(T, eye):
    d = []
    for i, (k, c) in enumerate(zip(_kc, _pc)):
        d += X.pukulan(c, T - g(k), 1.5, X.ES_, None, 26, benih=50 + i, kilat=.25, laju=1.8) + X.pukulan(c, T - g(k), 1.3, X.UNGU_, None, 24, benih=60 + i, kilat=.0, laju=1.8) + X.cincin_suar(c, T - g(k), 15, X.BAJA_, .40, .025)
    for p, w in ((ZL, X.ES_), (BL, X.UNGU_)):
        d += X.cincin_suar(p + V(0, .2, 0), T - g(0), 9, w, .45, .05, V(0, 1, 0))
    return d


# ------------------------------------------------------------ B: berlari naik di dua sisi pilar tertinggi sambil mengirisnya
J6 = 6
O6, H6, R6 = letak_pilar(J6), PILAR[J6][2], PILAR[J6][3]
G4, G8 = g(4), g(8)
LAMBAT["panjat"] = [(g(3.8), 1), (G8 - .02, 1), *_henti(G8, .22, .12, .08, .02)[1:], (g(9), 1)]
TG8 = waktu("panjat", G8)
A6 = float(np.arctan2(-31, 25))                                                # sisi pilar yang menghadap ke tengah gurun
_pk = np.linspace(g(3.8), g(7.3), 9)
_yh = PchipInterpolator([g(3.6), g(4), g(5), g(6), g(7), g(7.5), g(7.9)], [-2, 2.5, 14, 26, 38, 44, H6 + 1.5])
_th = lambda t: A6 + .9 - 1.55 * (t - g(4)) / (g(7.5) - g(4))                  # naik sambil berputar


@lru_cache(None)
def _muka6():
    p = _profil(H6, R6, PILAR[J6][4])
    return p[:, 0, 1], np.hypot(p[..., 0], p[..., 2])


def _r6(y, a):
    Y, R = _muka6()
    a = np.mod(a, 2 * pi) / (2 * pi) * (R.shape[1] - 1)
    i = int(a)
    r = R[:, i] * (1 - a + i) + R[:, min(i + 1, R.shape[1] - 1)] * (a - i)
    u = np.argsort(Y)
    lokal = [np.interp(y + d, Y[u], r[u]) for d in (-.9, -.45, 0, .45, .9)]
    return float(max(lokal))


def _dinding6(t, sisi):
    """Titik di dinding, arah keluar, arah lari."""
    def q(x):
        a, y = _th(x) + (0 if sisi > 0 else pi), float(_yh(x))
        n = V(sin(a), 0, cos(a))
        return O6 + V(0, y, 0) + n * (_r6(y, a) + .10), n
    p, n = q(t)
    v = unit(q(t + .02)[0] - q(t - .02)[0])
    v = unit(v - n * (v @ n))
    return p, n, v


def _pelari(m, T, sisi, id, rasa):
    """Berlari di dinding: badan tegak lurus dinding, telapak menapak bergantian."""
    p, n, v = _dinding6(T, sisi)
    R = np.column_stack((np.cross(n, v), n, v)) @ tilt(.42)
    h = p + n * 1.12 + n * .10 * abs(sin(pi * 7.2 * T))
    F = 7.2 * T
    kaki = []
    for d, o in ((-1, 0.0), (1, .5)):
        u = (F * .5 + o) % 1.0
        x, y = (lerp(.75, -.95, u / .5), 0) if u < .5 else (lerp(-.95, .75, (u - .5) / .5), .75 * sin(pi * (u - .5) / .5))
        kaki.append((p + np.cross(n, v) * .17 * d + v * x + n * (y + .02), -1.0 * sin(pi * (u - .5) / .5) - .1 if u > .5 else 0.0))
    return badan_bebas(m, T, "zems", h, R, kaki, id, rasa, ka=(-.98, 1.30, -.10), lepas=True, arah_alat=(-.62, -.72, -.30), ki=(.55, 1.72, .40 - .5 * sin(pi * F)), daya=1, angin=1, mentah=True)


IRIS6 = [5.0, 10.5, 16.0, 21.5, 27.0, 32.5, 38.0, 43.5]


@lru_cache(None)
def _keping6():
    """Pilar 6 teriris miring-miring menjadi keping."""
    sisa, out = pilar_(J6), []
    for k, y in enumerate(IRIS6):
        N = (.25, .95, .1) if k == 0 else (.24 * cos(1.9 * k), .95, .24 * sin(1.9 * k))
        a, b = iris(sisa, V(0, y, 0), V(*N), (POTONG_P, PILAR[J6][4]))
        out.append(b)
        sisa = a
    return [(b, b.pusat()) for b in out + [sisa]]


def _pilar6(m, T, t_lepas):
    if HL.merekam():
        return
    K = _keping6()
    u = T - t_lepas
    if u <= 0:
        tabur(m, pilar_(J6), O6, eye3)
        return
    for k, (b, c) in enumerate(K):
        if k == 0:
            tabur(m, b, O6, eye3)
            continue
        x = max(0.0, u - .035 * (len(K) - k))
        q = np.random.default_rng(90 + k).random(4) - .5
        d = V(sin(2.4 * k), 0, cos(2.4 * k))
        W = putaran(np.array([q[0], .6 * q[1], q[2]]) * 2.2 * x)[0]
        p = c + d * (.9 * min(1, x / .15) + 5.5 * x) + V(0, .5 * min(1, x / .12) + 2.2 * x - 3.2 * x * x, 0)
        tabur(m, b, O6 + p - W @ c, W)


_cp = O6 + V(0, H6 + 7.5, 0)
GP8 = Pendekar([(TG8 - .5, dict(h=(0, -9.0, -5.8), lean=.2, r=("l", -.2, -1.1, -.6, -1), l=("l", .2, -.8, .3, .2))), (TG8 - .14, dict(h=(0, -1.9 + HZ, -DJ - 2.0), lean=.8)), (TG8, dict(h=(0, -2.15 + HZ, -DJ), lean=.35, r=("l", -.20, -1.0, -.55, -.8), l=("l", .22, -.75, .40, .2))), (TG8 + .15, dict(h=(0, -2.12 + HZ, -DJ - .05), lean=.25)), (TG8 + .8, dict(h=(0, -2.6 + HZ, -DJ - 1.4), lean=-.1))], [(TG8 - .5, dict(ka=(-.95, 1.55, -.1), D=(-.5, -.3, -.8))), *kena(TG8, "silang", .18)])
DP8 = Duel("p8", GP8, [TG8], pusat=_cp, putar_=A6 + .4)


def panjat(m, T):
    panggung2(m, T, "panjat", lewat=(6,))
    _pilar6(m, T, TG8 - .05)
    tL = waktu("panjat", g(7.62))
    if T < tL and not HL.merekam():
        for s, id, r, w in ((1, "pj1", MZ2, CAHAYA), (-1, "pj2", MB2, UNGU_C)):
            if s > 0:
                _pelari(m, T, s, id, dict(BIASA, **r))
            else:
                By.gambar(m, lambda g_: _pelari(g_, T, s, id, r))
    if not HL.merekam():
        for s, w, we in ((1, CAHAYA, 0), (-1, UNGU_C, 1)):                     # bekas irisan menyala melingkari pilar
            x = np.linspace(g(3.95), min(T - .03, tL), 60)
            if x[-1] > x[0]:
                q = []
                for a in x:
                    p, n, v = _dinding6(a, s)
                    q.append(p - np.cross(n, v) * 1.25 - v * .5 - n * .05)
                for i, (a, b) in enumerate(zip(q, q[1:])):
                    m.rod(a, b, .16 if T < TG8 else .16 * max(0, 1 - 3 * (T - TG8)) + 1e-3, w, .85, 6)
            for k in range(6):                                                 # debu di tiap pijakan
                t = g(4.1) + .24 * k
                p, n, v = _dinding6(t, s)
                debu(m, p, T - t, 1.9, 5, .7, .4)
    if T > TG8 - .45 or HL.merekam():
        DP8(m, T, MZ2, MB2, daya=1, angin=1)
        bekas_duel(m, Geser(DP8, -2.15), T - TG8, "silang", 2.4)


panjat2 = panjat3 = panjat


@di_efek
def e_panjat(T, eye):
    c = DP8.titik(TG8)
    d = e_kena(c, T - TG8, 1.7, 15) + X.cincin_suar(c, T - TG8, 24, X.BAJA_, .5, .025)
    for k, y in enumerate(IRIS6):
        d += X.cincin_suar(O6 + V(0, y, 0), T - TG8 + .03 - .012 * k, 13, X.ES_ if k % 2 else X.UNGU_, .40, .05, V(.24 * cos(1.9 * k), .95, .24 * sin(1.9 * k)))
    return d


# ------------------------------------------------------------ C: bertarung sambil jatuh dari langit
_kl = [(9, "atas"), (9.5, "balik"), (10, "datar"), (10.5, "silang"), (11, "bawah")]
LAMBAT["langit"] = [(g(8.2), 1)] + [q for k, _ in _kl for q in _henti(g(k), .32, .04, .045, .02)] + [(g(11.5), .8), (g(12.2), .5)]
TL_ = [waktu("langit", g(k)) for k, _ in _kl]
_tl0, _tl1 = waktu("langit", g(8.3)), waktu("langit", g(12))
_cl = lambda T: V(0, lerp(66, 44, float(np.clip((T - _tl0) / (_tl1 - _tl0), -.2, 1.3))), -2)
_al = lambda T: .6 + 2.9 * (T - _tl0)
_ml = lambda y, z, lean, r, l, **a: dict(h=(0, y - 2.15 + HZ, z), lean=lean, r=("l", *r), l=("l", *l), **a)
GLG = Pendekar([(_tl0 - .4, _ml(0, -DJ - 1.6, .1, (-.2, -1.0, .3, .3), (.2, -.8, -.4, -.5)))] + [q for i, t in enumerate(TL_) for q in (
    (t - .11, _ml(.10, -DJ - .75, (-.25, .2, .1, -.1, .5)[i], (-.2, -.95, -.55, -.8), (.22, -.70, .45, .2), yaw=(0, -.5, .5, .3, .2)[i])),
    (t, _ml((-.1, 0, .05, 0, .5)[i], -DJ, (.35, .15, .15, .32, .30)[i], (-.22, -.80, .35, .2) if i % 2 else (-.2, -1.0, -.6, -.9), (.22, -1.0, -.6, -.9) if i % 2 else (.22, -.72, .45, .3), yaw=(0, .25, -.2, -.15, -.1)[i])),
    (t + .06, _ml(0, -DJ - .10, .15, (-.2, -.95, -.3, -.6), (.22, -.85, .2, .0))))] + [(TL_[4] + .5, _ml(0, -DJ - .3, .2, (-.2, -1.0, -.5, -.8), (.22, -.75, .4, .2), yaw=0.))],
    [(_tl0 - .4, SIAGA)] + [q for t, (_, j) in zip(TL_, _kl) for q in kena(t, j, .12, .07, sisa=False)])
DLG = DuelGerak("lg", GLG, TL_, _cl, _al)


def _puing_langit(m, T, n=10, y0=52, lajuy=-9.0, benih=5, rr=(9, 22), pusat=(0, 0, -2), t0=0.0):
    """Keping-keping pilar yang ikut jatuh di sekitar mereka."""
    if HL.merekam():
        return
    K = _keping6()
    q = np.random.default_rng(benih).random((6, n))
    for i in range(n):
        b, c = K[1 + i % (len(K) - 1)]
        a = 2 * pi * (i + .6 * q[0, i]) / n
        r = lerp(rr[0], rr[1], q[1, i])
        p = V(pusat[0] + r * sin(a), y0 + 26 * (q[2, i] - .35) + lajuy * (T - t0), pusat[2] + r * cos(a))
        W = putaran((q[3:6, i] - .5) * (2.2 * (T - t0) + 5))[0]
        s = .30 + .30 * q[1, i]
        tabur(m, b, p - W @ (c * s), W, s)


def langit(m, T):
    panggung2(m, T, "langit", lewat=(6,))
    DLG(m, T, MZ2, MB2, daya=1, angin=1.4)
    for t, (_, j) in zip(TL_, _kl):
        bekas_duel(m, Geser(DLG, -2.15), T - t, j)
    _puing_langit(m, T, t0=_tl0, y0=64, lajuy=-7.5)


langit2 = langit3 = langit


@di_efek
def e_langit(T, eye):
    d = []
    for i, (t, (_, j)) in enumerate(zip(TL_, _kl)):
        d += e_kena(DLG.titik(t), T - t, 1.0, 20 + i)
    DLG.atur(T)
    c = DLG.c
    return d + X.garis_laju(c + V(0, -14, 0), c + V(0, 16, 0), ((T * 1.9) % .45) + .01, X.BAJA_, 7.0, 16, .30, int(T * 1.9 / .45))


# ------------------------------------------------------------ D: bilah terkunci di langit, waktu nyaris berhenti
LAMBAT["diam"] = [(g(11.5), .5), (g(12), .30), (g(15.2), .30), (g(15.75), 1), (g(17), 1)]
D12, D15 = waktu("diam", g(12)), waktu("diam", g(15.6))
_cd = V(0, 40, -2)
GDM = Pendekar([(D12 - 1, _ml(0, -DJ, .32, (-.20, -1.0, -.55, -.8), (.22, -.75, .40, .2))), (D15, _ml(0, -DJ + .04, .36, (-.20, -1.05, -.60, -.9), (.22, -.70, .45, .2))), (D15 + .12, _ml(.3, -DJ - 2.2, -.35, (-.2, -.9, .6, .5), (.22, -.75, .75, .4))), (D15 + .6, _ml(1.0, -DJ - 9, -.6, (-.2, -.9, .6, .5), (.22, -.75, .75, .4)))],
               [(D12 - 1, _kq), (D15, _kq), (D15 + .14, dict(ka=(-.95, 2.4, .2), D=(-.6, .7, .1))), (D15 + .7, dict(ka=(-.95, 2.4, .2), D=(-.6, .7, .1)))])
_td = [D12 - .6 + .03 * i for i in range(int((D15 - D12 + .6) / .03))]
DDM = DuelGerak("dm", GDM, _td, lambda T: _cd, lambda T: .9 + .55 * (T - D12))


def diam(m, T):
    panggung2(m, T, "diam", lewat=(6,), redup=.46 + .2 * ease(D12, D12 + .3, T))
    u = ease(D12 + .25, D15, T)
    DDM(m, T, dict(MZ2, mata=.85), dict(MB2, mata=1.15), daya=1, angin=.8, larut=.16 * u * (.6 + .4 * sin(23 * T)) * (T < D15))
    _puing_langit(m, T, t0=D12, y0=40, lajuy=-.8, benih=8, rr=(7, 17))
    if HL.merekam() or T > D15:
        return
    c = DDM.titik(_td[len(_td) // 2])
    q = np.random.default_rng(int(T * 24))
    for k in range(7):
        a = unit(q.normal(size=3))
        petir(m, c, c + a * q.uniform(2.2, 5.0), T + .07 * k, 7, .035, .28, CAHAYA if k % 2 else UNGU_C)


diam2 = diam


@di_efek
def e_diam(T, eye):
    c = DDM.titik(_td[len(_td) // 2])
    if T > D15:
        return X.pukulan(c, T - D15, 2.4, X.ES_, None, 40, benih=70, kilat=.6, laju=2.0) + X.pukulan(c, T - D15, 2.2, X.UNGU_, None, 40, benih=72, kilat=.2, laju=2.0) + X.cincin_suar(c, T - D15, 30, X.BAJA_, .5, .03)
    n = int((T + 9) / .12)
    u = (T + 9) - n * .12
    return X.suar_diam(c, .9 + .15 * sin(40 * T), X.BAJA_, .6) + X.suar_diam(c, 2.6, X.UNGU_, .18) + X.cincin_suar(c, .02 + 1.6 * u, 8.5, X.ES_ if n % 2 else X.UNGU_, .30, .03) + X.tersedot(c, T, 3.4, X.ES_, 26, 1.1, benih=3, kuat=.7)


# ------------------------------------------------------------ E: dua bilah cahaya raksasa, lalu gurun terbelah
XB = 9.0                                                                       # jarak tiap petarung ke tengah
LAMBAT["besar"] = [(g(15.8), 1), *_henti(g(16), .35, .07, .07, .02), (g(20), 1), (g(21.9), 1), (g(22), .5), (g(23.8), .5), (g(24), 1), (G1 + .3, .45), (G1 + 1.5, .6)]
B16, B18, B20, B22, B24 = (waktu("besar", g(k)) for k in (16, 18, 20, 22, 24))
GBS = Pendekar([(B16 - .5, dict(h=(0, 9.0, -XB + 2), lean=-.2, r=("l", -.2, -1.0, .2, .2), l=("l", .2, -.8, .3, .3))), (B16, dict(h=(0, HZ - .42, -XB), lean=.45, r=("w", -.34, 0, -XB - .7), l=("w", .32, 0, -XB + .45))), (B16 + .12, dict(h=(0, HZ - .52, -XB), lean=.50)), (B16 + .55, dict(h=(0, HZ - .30, -XB), lean=.10)), (B20 - .2, dict(h=(0, HZ - .34, -XB), lean=-.12)), (B20 + .25, dict(h=(0, HZ - .22, -XB), lean=.05)), (B22, dict(h=(0, HZ - .40, -XB + .15), lean=.35, r=("w", -.34, 0, -XB - .9), l=("w", .32, 0, -XB + .65))), (B24, dict(h=(0, HZ - .46, -XB + .2), lean=.42)), (B24 + .2, dict(h=(0, HZ - .30, -XB - .3), lean=-.05)), (B24 + 1.5, dict(h=(0, HZ - .25, -XB - .4), lean=.0))],
               [(B16 - .5, dict(ka=(-.95, 2.5, .1), D=(-.5, .8, .1))), (B16, dict(ka=(-.72, 1.25, .60), D=(-.45, -.15, .88))), (B16 + .5, dict(ka=(-.55, 1.9, .55), D=(-.20, .75, .60))), (B18, dict(ka=(-1.04, 2.62, .35), D=(-.05, 1, .05))), (B20, dict(ka=(-1.06, 2.70, .20), D=(-.06, .95, -.30))), (B22 - .25, dict(ka=(-.98, 2.66, .50), D=(-.02, .98, .18))), (B22, dict(ka=(-.32, 2.45, .72), D=(.02, .905, .425))), (B24, dict(ka=(-.30, 2.38, .76), D=(.02, .89, .455))), (B24 + .25, dict(ka=(-.30, 2.5, .6), D=(.02, .95, .30))), (B24 + 1.5, dict(ka=(-.5, 1.9, .6), D=(-.1, .7, .7)))])
DBS = Duel("bs", GBS, putar_=pi / 2)                                           # Zems di sisi -x; jurang membuka di sepanjang sumbu z


def _panjang_bilah(T):
    return 2.02 + 30 * ease(B18 - .35, B18 + .55, T) * (1 - ease(B24 + .02, B24 + .22, T))


def bilah_cahaya(m, p, D, L, w, T, garis):
    """Bilah cahaya raksasa: inti putih, badan berwarna, ujung lancip."""
    if L < 2.3 or HL.merekam():
        return
    D = unit(D)
    e = unit(np.asarray(m.eye, float) - (p + .5 * L * D))
    s = unit(np.cross(D, e))
    u = np.linspace(0, 1, 49)
    for lebar, dep, k, v in ((.050, .0, w, .35), (.032, .06, w, 1.0), (.014, .12, BY_TERANG, 1.0)):
        r = L * lebar * np.minimum(1, 6 * u + .25) * np.where(u > .86, np.sqrt(np.maximum(0, (1 - u) / .14)), 1) * (1 + .035 * np.sin(17 * u - 30 * T))
        q = np.stack([p + D * L * x + s * y * z + e * dep * (1 + .02 * L) for z in (-1, -.5, 0, .5, 1) for x, y in zip(u, r)]).reshape(5, 49, 3)
        m.add(q, k, v, np.broadcast_to(e, q.shape), None, False)


def besar(m, T):
    c_ = ease(B24 - .01, B24 + .30, T)
    panggung2(m, T, "besar", celah=2.6 * c_ + .0, nyala=1.0 * (T > B24) * (1 - .55 * ease(B24 + .4, B24 + 1.1, T)), redup=.46 + .2 * ease(B18, B20, T) * (1 - c_), silau=0)
    L = _panjang_bilah(T)
    DBS(m, T, dict(MZ2, mata=.85, buka=.0), dict(MB2, buka=.55 * ease(B20, B22, T)), daya=1, angin=1.2)
    if HL.merekam():
        return
    h, R = GBS(T)[:2]
    b = HL.Bisu()
    b.eye, b.materials = V(0, 3, 9), []
    zems_p(b, T, GBS, "bs")
    o = h - R @ V(0, HZ, 0)
    p, D = o + R @ BILAH[0][0], R @ BILAH[0][1]
    for W, w in ((eye3, CAHAYA), (RPI, UNGU_C)):
        bilah_cahaya(m, DBS.dunia(W @ p), DBS.A @ W @ D, L, w, T, None)
    for s in (1, -1):
        q = DBS.dunia(V(0, 0, s * XB))
        for k in range(3):
            debu(m, q, T - B16 - .03 * k, 3.0 + 1.8 * k, 10, .9, .5)
        serpihan(m, T - B16, q + V(0, .1, 0), 24, 9, .5, 51 + s, (0, 5, 0), 14, jaga=(q + V(0, 2.8, 0), q + V(0, 1.6, 0)))
        apung(m, T, q, 4.0, 12, 7 + s, ease(B18 - .5, B20, T) * (1 - ease(B24, B24 + .3, T)), .42)
    for z in range(-40, 41, 10):
        debu(m, V(-float(sobek(z)), .1, z), T - B24 - .006 * abs(z), 6.0, 8, 1.0, .5)
    for i, z in enumerate(np.linspace(-36, 40, 13)):
        serpihan(m, T - B24 - .006 * abs(z), V(-float(sobek(z)), .3, z), 7, 11, .95, 55 + i, (0, 9, 0), 17, 0, 2.4)


besar2 = besar3 = besar4 = besar5 = besar


def _silang_bilah(T):
    """Tempat kedua bilah raksasa bersilang."""
    if "bs" not in HL._jejak.get("besar", {}):
        return V(0, 13, 0)
    T = min(T, B24)
    h, R = GBS(T)[:2]
    b = HL.Bisu()
    b.eye, b.materials = V(0, 3, 9), []
    zems_p(b, T, GBS, "bs")
    o = h - R @ V(0, HZ, 0)
    p, D = o + R @ BILAH[0][0], R @ BILAH[0][1]
    return V(0, float(p[1] - p[2] / max(.05, D[2]) * D[1]), 0)


@di_efek
def e_besar(T, eye):
    d = []
    for s, w in ((1, X.UNGU_), (-1, X.ES_)):
        q = DBS.dunia(V(0, .1, s * XB))
        d += X.cincin_suar(q, T - B16, 12, w, .5, .04, V(0, 1, 0)) + X.tanah_retak(q, T - B16, w, 4.2, 3.2, 5.0 + s)
        if B18 - .3 < T < B24:
            d += X.tersedot(q + V(0, 2.5, 0), T, 4.0, w, 22, 1.3, benih=4 + s, kuat=.8)
    c = _silang_bilah(T)
    if B22 - .02 < T < B24 + .8:
        n = int((T + 9) / .10)
        u = (T + 9) - n * .10
        if T < B24:
            d += X.cincin_suar(c, .02 + 1.5 * u, 26, X.ES_ if n % 2 else X.UNGU_, .30, .025) + X.suar_diam(c, 4.5 + .6 * sin(45 * T), X.BAJA_, .7) + X.pukulan(c, T - B22, 4.0, X.BAJA_, None, 40, benih=80, kilat=.5, laju=2.4)
        else:
            d += X.pukulan(c, T - B24, 9.0, X.ES_, None, 60, benih=82, kilat=.9, laju=2.6) + X.cincin_suar(c, T - B24, 70, X.ES_, .7, .03)
    d += X.cincin_suar(V(0, .4, 0), T - B24, 46, X.ES_, .7, .03, V(0, 1, 0))
    return d


def _ikut_sinar(*k):
    """Kamera mengejar titik tengah kedua cahaya."""
    from scipy.ndimage import gaussian_filter1d
    x = np.arange(g(-.5), g(4.6), 1 / 60)
    q = gaussian_filter1d(np.array([.5 * (_jejak_sinar(a, 1) + _jejak_sinar(a, -1)) for a in x]), 7, axis=0, mode="nearest")
    for b in _kc:                                                              # tepat saat beradu, titik temunya di tengah gambar
        w = np.exp(-(np.where(x < g(b) + .06, x - g(b), np.maximum(0, x - g(b) - .06)) / .08) ** 2)[:, None]
        q = q * (1 - .9 * w) + .9 * w * _pc[_kc.index(b)]
    h = PchipInterpolator([a[0] for a in k], [[*a[1], a[2]] for a in k])
    out = []
    for a in np.linspace(k[0][0], k[-1][0], 40):
        c, e = np.array([np.interp(a, x, q[:, i]) for i in range(3)]), h(a)
        p = c + e[:3]
        p[1] = max(p[1], .8)
        out.append((float(a), tuple(p), tuple(c), 58, float(e[3])))
    return out


_kt2 = lambda *k: [(q[0], tuple(rot(YT) @ V(*q[1])), tuple(rot(YT) @ V(*q[2])), *q[3:]) for q in k]
BIDIKAN_LAGA_B = [
    bidik("lelah", _kt2((T_LELAH - .02, (-1.5, 1.35, -2.1), (-.25, 1.95, 1.2), 52, -5), (T_SERU - .02, (-.9, 1.45, -1.3), (-.22, 1.95, 1.2), 50, 2)), "senja", (0, 0, 0), 70, .10),
    bidik("seru", _kt2((T_SERU - .02, (.95, 2.6, .25), (-.12, 2.38, -JL), 50, 3), (T_JUGA - .02, (.62, 2.55, -.15), (-.10, 2.40, -JL), 47, -1)), "senja", (0, 0, 0), 70, .10),
    bidik("juga", _kt2((T_JUGA - .02, (.7, 1.4, -1.3), (.0, 2.35, JL), 55, 5), (T_JUGA + .5, (.45, 1.6, -.9), (.0, 2.35, JL), 53, -3), (T_PENUH - .02, (.15, 2.0, -.15), (.0, 2.35, JL), 52, 0)), "senja", (0, 0, 0), 70, .08),
    bidik("penuh", _kt2((T_PENUH - .02, (-.50, 2.55, -.05), (.0, 2.50, -JL), 48, -3), (T_WUJUD - .05, (-.28, 2.6, -.55), (.0, 2.55, -JL), 46, 1), (T_WUJUD + .10, (-.35, 2.4, -.35), (0, 2.5, -JL), 52, 5), (T_WUJUD + .36, (-.45, 2.3, .25), (0, 2.45, -JL), 54, 3)), "senja", (0, 0, 0), 70, .05),
    bidik("penuh2", _kt2((T_WUJUD + .34, (-10.6, 1.3, -5.9), (0, 2.1, 0), 57, -6), (G0 - .02, (-9.6, 1.1, -6.8), (0, 2.2, 0), 56, 3)), "senja", (0, 0, 0), 70, .06),
    bidik("sinar", _kt2((G0 - .02, (-8.6, .8, -3.8), (0, 2.0, 0), 54, 6), (g(.40), (-10.0, 1.3, -4.4), (0, 3.2, 0), 60, -4)), "senja", (0, 0, 0), 70, .04),
    bidik("sinar2", _ikut_sinar((g(.38), (3, .6, 15), 7), (g(1.5), (1, 1.5, 11.5), -2), (g(2.28), (-3, 2.5, 11.5), -5)), "senja", (0, 0, 0), 70, .05),
    bidik("sinar3", _ikut_sinar((g(2.26), (5, -2.0, 11), 6), (g(3), (2, -1.5, 11.5), 0), (g(4) - .02, (-2, .5, 15), -6)), "senja", (0, 0, 0), 70, .05),
    bidik("panjat", [(t, tuple(O6 + V(0, max(1.2, y + 2.0 - 9 * w), 0) + (21 - 3 * w) * V(sin(a), 0, cos(a))), tuple(O6 + V(0, y + lerp(1.2, 2.5, w), 0)), 62, lerp(7, -4, w)) for w in np.linspace(0, 1, 14) for t in (lerp(G4 - .02, g(5.45), w),) for a, y in ((_th(t) + lerp(.10, .02, w) * pi, float(_yh(t + .12))),)], "senja", tuple(O6), 70, .05),
    bidik("panjat2", [(t, tuple(p + n * 4.6 + up * (7.0 - 1.5 * w) - np.cross(up, n) * (2.8 - 1.2 * w)), tuple(p + n * .9 + up * .5), 62, lerp(-10, 5, w)) for w in np.linspace(0, 1, 12) for t in (lerp(g(5.43), g(7.05), w),) for p, n, v in (_dinding6(t, -1),)], "senja", tuple(O6), 70, .05),
    bidik("panjat3", [(g(7.03), tuple(_cp + DP8.A @ V(-21, -4.5, -7)), tuple(_cp + V(0, -6.0, 0)), 56, 7), (G8 - .02, tuple(_cp + DP8.A @ V(-11.5, -2.2, -3.4)), tuple(_cp + V(0, -1.4, 0)), 54, -2), (G8 + .10, tuple(_cp + DP8.A @ V(-11.0, -2.2, -3.0)), tuple(_cp + V(0, -1.4, 0)), 58, 6), (g(8.5), tuple(_cp + DP8.A @ V(-12.5, -3.0, -1.5)), tuple(_cp + V(0, -3.2, 0)), 62, 2)], "senja", tuple(O6), 70, .05),
    bidik("langit", ikut("langit", lambda T: _cl(T), (g(8.48), V(5.2, 2.6, 4.6), V(0, -.1, 0), 58, 9), (g(9), V(4.4, 1.6, 4.2), V(0, -.1, 0), 54, 0), (g(9.72), V(2.0, 1.4, 5.8), V(0, -.1, 0), 54, -7)), "senja", (0, 0, 0), 70, .04),
    bidik("langit2", ikut("langit", lambda T: _cl(T), (g(9.70), V(-3.6, 4.8, -3.4), V(0, -.5, 0), 56, -8), (g(10.0), V(-3.9, 4.4, -3.0), V(0, -.5, 0), 55, 0), (g(10.72), V(-4.6, 3.6, -1.8), V(0, -.4, 0), 56, 7)), "senja", (0, 0, 0), 70, .04),
    bidik("langit3", ikut("langit", lambda T: _cl(T), (g(10.70), V(3.0, -3.0, 4.9), V(0, .2, 0), 56, 6), (g(11), V(2.6, -2.8, 4.9), V(0, .2, 0), 55, -2), (g(12) - .02, V(.8, -1.2, 6.4), V(0, .0, 0), 54, -6)), "senja", (0, 0, 0), 70, .04),
    bidik("diam", [(t, tuple(_cd + V(r * sin(a), y, r * cos(a))), tuple(_cd + V(0, .1, 0)), l, b) for u in np.linspace(0, 1, 11) for t in (lerp(g(12) - .02, g(14.3), u),) for a, r, y, l, b in ((lerp(.95, 2.3, u), lerp(7.8, 5.6, u), lerp(-1.2, 1.4, u), 52, lerp(-6, 4, u)),)], "senja", (0, 0, 0), 70, .10),
    bidik("diam2", [(t, tuple(_cd + V(r * sin(a), y, r * cos(a))), tuple(_cd + V(0, .25, 0)), l, b) for u in np.linspace(0, 1, 9) for t in (lerp(g(14.28), g(15.95), u),) for a, r, y, l, b in ((lerp(3.1, 3.7, u), lerp(4.9, 5.5, u), lerp(1.9, .6, u), 52, lerp(5, -3, u)),)], "senja", (0, 0, 0), 70, .08),
    bidik("besar", [(g(15.93), (-4.5, 1.2, -39), (0, 6.5, 0), 60, -4), (g(16) - .0, (-4.2, 1.2, -38), (0, 6.0, 0), 59, 0), (g(16) + .12, (-4.1, 1.1, -37.6), (0, 5.8, 0), 62, 5), (g(16.74), (-3.2, 1.0, -34), (0, 5.2, 0), 60, 2)], "senja", (0, 0, 0), 70, .05),
    bidik("besar2", [(g(16.72), (-XB + 4.9, .7, -2.6), (-XB, 3.0, 0), 58, 6), (g(18.55), (-XB + 3.6, .5, -2.9), (-XB + .1, 3.9, 0), 64, -3)], "senja", (0, 0, 0), 70, .06),
    bidik("besar3", [(g(18.53), (XB - 4.4, .7, 2.6), (XB, 3.0, 0), 58, -6), (g(19.9), (XB - 3.6, .5, 2.9), (XB - .1, 3.9, 0), 64, 3)], "senja", (0, 0, 0), 70, .06),
    bidik("besar4", [(g(19.88), (2.5, 3.0, -44), (0, 14.5, 0), 61, 5), (g(22) - .02, (.8, 2.6, -40), (0, 14.0, 0), 60, 0), (g(22) + .14, (.7, 2.6, -39.5), (0, 14.0, 0), 63, -4), (g(23.95), (-.4, 2.2, -36), (0, 13.0, 0), 60, 2)], "senja", (0, 0, 0), 70, .05),
    bidik("besar5", [(G1 - .02, (-.4, 2.8, -33), (0, 12.0, 0), 58, 2), (G1 + .14, (-.3, 6.0, -35), (0, 9.0, 0), 64, -5), (T_CAHAYA - .02, (.6, 17.0, -38), (0, 2.5, 0), 58, -1)], "senja", (0, 0, 0), 70, .05),
]
