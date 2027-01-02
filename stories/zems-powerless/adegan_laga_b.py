# ############################################################ AKSI 2: kekuatan kembali
class Pedang2:
    """Ayunan pedang Zems: kunci (detik, ka, D) koordinat Zems."""

    def __init__(s, *k):
        t = np.array([q[0] for q in k], float)
        s.t = np.maximum.accumulate(t - .004 * np.arange(len(t))) + .004 * np.arange(len(t))
        s.h = PchipInterpolator(s.t, np.array([np.r_[q[1], unit(V(*q[2]))] for q in k], float))

    def __call__(s, T):
        x = s.h(np.clip(T, s.t[0], s.t[-1]))
        return tuple(x[:3]), tuple(unit(x[3:6]))


WAJAH_K = dict(mata=.80, marah=.55, alis=-.35, senyum=.04)
CELAH_A = 12.0


def latar_b(m, T, n, redup=.30, celah=0.0, nyala=0.0, silau=0.0, pusat=(0, 0, 0), lewat=()):
    seting(m, T, redup=redup, celah=celah, nyala=nyala, silau=silau, pusat=pusat)
    bangunan(m, n, T, lewat)
    bekas_semua(m)
    NYALA[0], ISI_JAM[0] = 1.0, 1.0


def kilatan(m, T, t0, a, b, lama=.20, n=6, r=.07):
    """Jejak petir biru dari a ke b sesudah Zems melesat."""
    if 0 < T - t0 < lama:
        for j in range(3):
            petir(m, np.asarray(a, float) + V(0, .3 * j, 0), np.asarray(b, float) + V(0, .3 * j, 0), T + .31 * j, n, r * (1 - (T - t0) / lama) + .012, .35)


# ------------------------------------------------------------ g0-g2,5: wujud biru, kapak hancur, Gorr terdorong mundur
LAMBAT["bangkit"] = [(G0 - .2, 1), (G0, 1), (g(.10), .25), (g(.55), .25), (g(.9), 1), (G1, 1)]
wb = lambda k: waktu("bangkit", g(k))


def _geser_g(T):
    return GK + V(0, 0, -5.6) * (1 - exp(-3.2 * max(0, T - wb(0) - .02)))


def bangkit(m, T):
    t = T - wb(0)
    latar_b(m, T, "bangkit", redup=.55 * (1 - .4 * ease(.4, 1, t)))
    o = _geser_g(T)
    lj = exp(-3.2 * max(0, t))
    gorr(m, T, o, 0.0, "bgg", kapak_=False, ka=tuple(lerp(V(-.9, 2.3, .6), V(-.80, 1.55, .85), 1 - lj)), ki=tuple(lerp(V(.9, 2.3, .6), V(.80, 1.55, .85), 1 - lj)), jari=("kertas", "kertas"), arah=(V(0, 1, .4), V(0, 1, .4)), telapak=(V(0, .2, 1), V(0, .2, 1)), feet=[(o + SG * V(-.42, 0, .35), None), (o + SG * V(.42, 0, -.30), None)], lean=.30 * (1 - lj) - .30 * lj, bob=-.35 * (1 - lj) - .1, rasa=dict(buka=.9, mata=1.45, marah=0, alis=.9, sedih=.3, senyum=-.6))
    yw = pi * ease(wb(1.15), wb(1.75), T)
    q = JT - V(.02, .34, .02)
    tr = ease(wb(.75), wb(1.1), T)
    zems(m, T, ZA, yw, "bgz", ka=tuple(lerp(q, V(-.30, 1.63, .15), tr)) if tr < 1 else None, jari=("tunjuk", None) if tr < .6 else None, arah=(V(-.02, 1, -.05), None) if tr < .6 else (None, None), telapak=(V(.2, .0, 1), None) if tr < .6 else (None, None), daya=meledak(T, wb(0) + .03), rasa=WAJAH_K)
    if not HL.merekam() and t > -.02:                                          # keping kapak
        ka, D, tb = _ayun(TJ)
        R = kerangka_kapak(D, tb)
        c = GK + SG * ka
        kep, gag = kapak_pecah()
        x = (1 - exp(-1.5 * max(0, t))) / 1.5
        for i, (b, d, w) in enumerate(zip(kep, (V(-5, 7, -7), V(4, 9, -6), V(-6, 4, 2), V(6, 5, 1)), (V(5, 2, 3), V(-4, 3, 5), V(3, -6, 2), V(2, 5, -6)))):
            pc = R @ b.pusat()
            W = putaran(w * x * 1.3)[0]
            p = c + d * 1.6 * x + V(0, -6.0 * max(0, t) ** 2, 0)
            p[1] = max(p[1], .3 - pc[1])
            if t < 2.2:
                tabur(m, b, p + pc - W @ pc, W @ R)
        W = putaran(V(4, 1, 2) * x)[0]
        p = c + V(1.5, 4, -9) * x + V(0, -6.0 * max(0, t) ** 2, 0)
        p[1] = max(p[1], .2)
        tabur(m, gag, p, W @ R)
    apung(m, T, ZA, 3.0, 12, 5, ease(.0, .4, t), .30)
    debu(m, V(0, .1, 0), t - .02, 2.4, 9, .8, .5)
    debu(m, o + V(0, .1, 1.5), t - .25, 2.5, 9, .9, .5)


bangkit2 = bangkit3 = bangkit


@di_efek
def e_bangkit(T, eye):
    t = T - wb(0)
    c = ZA + V(0, 1.9, 0)
    return X.pukulan(JT, t, 1.5, X.ES_, None, 40, benih=4, kilat=.55, laju=2) + X.cincin_suar(c, t, 15, X.ES_, .5, .05) + X.cincin_suar(c, t - .08, 21, X.ES_, .6, .03, V(0, 1, 0)) + X.dinding_kejut(ZA, t, X.ES_, 9, 2.2, .55) + X.tanah_retak(ZA, t, X.ES_, 5.5, 2.0) + (X.suar_diam(c, 3.2 + .2 * sin(9 * T), X.ES_, .12) if t > 0 else [])


# ------------------------------------------------------------ g2,5-g6: pedang terhunus; tiga bongkahan dibelah di udara
LAMBAT["tebang"] = [(g(2.4), 1)] + [q for k in (3.5, 4.5, 5.5) for q in _henti(g(k), .30, .06)] + [(G1, 1)]
wt = lambda k: waktu("tebang", g(k))
GB = V(0, 0, -10.4)
TEB = Pedang2((wt(2.5), (-.72, 2.62, -.12), (.45, -.80, -.35)), (wt(2.9), (-.85, 2.75, .25), (-.55, .75, -.35)), (wt(3.3), (-.92, 2.75, .05), (-.70, .60, -.45)), (wt(3.5), (.02, 2.05, .95), (.25, .15, 1)), (wt(3.72), (.55, 1.35, .62), (.92, -.35, .2)),
              (wt(4.2), (.48, 1.30, .55), (.90, -.38, -.1)), (wt(4.5), (.0, 2.1, .95), (-.05, .35, 1)), (wt(4.72), (-.75, 2.75, .35), (-.72, .68, .1)),
              (wt(5.2), (-.80, 2.80, .34), (-.38, .85, -.30)), (wt(5.5), (-.05, 1.95, .98), (.05, .05, 1)), (wt(5.72), (.10, 1.15, .80), (.25, -.60, .70)), (wt(6.1), (.1, 1.2, .78), (.3, -.5, .7)))
BENDA_T = [(3.5, V(.15, 2.6, -1.9), (.85, .52, .1)), (4.5, V(-.1, 2.7, -1.9), (-.62, .78, .1)), (5.5, V(.0, 2.7, -1.9), (.10, .99, .1))]


@lru_cache(None)
def _lempar_bentuk(i):
    if i == 0:                                                                 # potongan tiang
        a, b = iris(tiang_(0), V(0, 3.0, 0), V(0, 1, 0), (PENAMPANG_K, 0))
        a, b = iris(a, V(0, 7.2, 0), V(0, 1, 0), (PENAMPANG_K, 0))
        return b.geser(V(0, -5.1, 0))
    if i == 1:                                                                 # bongkahan undakan
        return Bentuk(lambda m: [kotak(m, V(0, 0, 0), (2.7, 1.3, 1.9), TIANG_K, 1, eye3, .06), kotak(m, V(.3, .9, .1), (1.8, .6, 1.4), TIANG_K, 2, eye3, .05)])
    return Bentuk(lambda m: Kl._atap(m, V(0, -.5, 0), 2.4, 1.6, 1.1, .5))      # potongan atap


ARAH_B = (roll(1.25), roll(.25) @ rot(.5), rot(.4) @ tilt(.3))


@lru_cache(None)
def _belah_bentuk(i):
    N = ARAH_B[i].T @ unit(V(*BENDA_T[i][2]))
    return iris(_lempar_bentuk(i), V(0, 0, 0), N, (PENAMPANG_K, 0))


def tebang(m, T):
    latar_b(m, T, "tebang", redup=.28)
    TG_ = [wt(k) for k, *_ in BENDA_T]
    lz = max((denyut(t - .55, t - .02, T) for t in TG_), default=0)            # Gorr melempar tiga kali
    ps = [ease(t - .62, t - .34, T) * (1 - ease(t - .30, t - .16, T)) for t in TG_]
    an = max(ps)
    gorr(m, T, GB, 0.0, "tbg", kapak_=False, ka=tuple(lerp(V(-.75, 1.9, 1.05), V(-.55, 3.05, -.15), an)), ki=tuple(lerp(V(.75, 1.9, 1.05), V(.55, 3.05, -.15), an)), jari=("kertas", "kertas"), lean=.22 - .42 * an, bob=-.1, rasa=dict(buka=1, mata=1.2, marah=.8, senyum=-.3))
    ka, D = TEB(T)
    lp = ease(wt(2.5), wt(2.9), T)
    zems(m, T, ZA, pi, "tbz", ka=ka if lp > 0 else None, lepas=True, arah_alat=D, daya=1.0, turn=kw(T, (wt(2.5), 0), (wt(3.3), -.35), (wt(3.5), .1), (wt(3.72), .4), (wt(4.2), .4), (wt(4.5), 0), (wt(4.72), -.35), (wt(5.2), -.15), (wt(5.5), .05), (wt(6), .1)), lean=.10, feet=[(V(.28, 0, .30), None), (V(-.24, 0, -.34), None)], bob=-.10, rasa=WAJAH_K)
    if not HL.merekam():
        R0 = RPI_
        for (k, p, N), t in zip(BENDA_T, TG_):
            N = unit(V(*N))
            x = T - t
            i = [q[0] for q in BENDA_T].index(k)
            if -.34 < x <= 0:
                u = 1 + x / .34
                q = lerp(GB + V(0, 6.0, 1.6), p, u) + V(0, 1.3 * sin(pi * u), 0)
                W = putaran(V(.8, .5, 1.1) * (u - 1) * 2.2)[0] @ ARAH_B[i]
                tabur(m, _lempar_bentuk(i), q, W)
            elif 0 < x < 1.1:
                a, b = _belah_bentuk(i)
                for bt, s in ((a, 1), (b, -1)):
                    W = putaran(np.cross(V(0, 0, 1), N) * s * 1.6 * x + V(.9 * x, 0, 0))[0]
                    q = p + s * N * (.10 + 5.2 * x) + V(0, .8 * x - 4.5 * x * x, 7.5 * x)
                    if np.linalg.norm(q - np.asarray(m.eye, float)) > 2.6 and q[1] > -.2:
                        tabur(m, bt, q, W @ ARAH_B[i])
            z = unit(np.cross(N, V(0, 0, 1)))
            RS = np.column_stack((z, V(0, 0, -1), np.cross(z, V(0, 0, -1))))
            sabit(m, V(0, 1.95, -.2), RS, 3.0, T - t + .05, 2.5, .36, daya=(1, -1, 1)[i], lama=.28)
            gelombang_tebas(m, V(0, 2.2, -1.4), V(0, 2.6, -12), T - t, .26, kerangka_arah(V(0, 0, -1), np.cross(V(0, 0, -1), z)), 2.2, 4.5)
    for (k, p, N), t in zip(BENDA_T, TG_):
        serpihan(m, T - t, p, 16, 6, .26, int(10 * k), (0, 2, 4), 13, jaga=(V(0, 2.7, 0),))


tebang2 = tebang3 = tebang4 = tebang


@di_efek
def e_tebang(T, eye):
    d = X.suar_diam(ZA + V(0, 1.9, 0), 3.0, X.ES_, .10)
    for k, p, N in BENDA_T:
        d += X.pukulan(p, T - wt(k), .8, X.ES_, None, 24, benih=int(k), kilat=.35, laju=1.6) + X.cincin_suar(p, T - wt(k), 6, X.ES_, .3, .04)
    return d


# ------------------------------------------------------------ g6-g8: melesat, tendangan, lalu terlontar ke langit
LAMBAT["terjang"] = [(g(5.9), 1)] + _henti(g(7), .22, .09) + [(g(8) - .02, 1), (g(8) + .03, .25), (g(8) + .16, .25), (g(8.5), 1), (G1, 1)]
wj = lambda k: waktu("terjang", g(k))
ZJ = V(0, 0, -7.9)


def terjang(m, T):
    latar_b(m, T, "terjang", redup=.34)
    a, b, c = wj(6.35), wj(7), wj(8)
    u = ease(a, b - .03, T) ** 1.4
    o = lerp(ZA, ZJ, u)
    t7, t8 = T - b, T - c
    dr = .9 * (1 - exp(-9 * max(0, t7)))
    gy = 0 if t8 < 0 else 26 * t8
    Go = GB + V(0, gy, -dr)
    if t8 < 0:
        gorr(m, T, Go, 0.0, "tjg", kapak_=False, ka=tuple(lerp(V(-.80, 2.1, .9), V(-.62, 1.55, 1.25), ease(0, .08, t7))), ki=tuple(lerp(V(.80, 2.1, .9), V(.62, 1.55, 1.25), ease(0, .08, t7))), jari=("kertas", "kertas"), lean=.05 + .62 * ease(0, .06, t7), bob=-.08, nod=-.2 * ease(0, .06, t7), rasa=dict(buka=1, mata=1.35 + .2 * (t7 > 0), marah=0, alis=.9, sedih=.3, senyum=-.5))
    else:
        h = Go + V(0, 1.36 * SG, 0)
        R = tilt(-min(1.1, 4.5 * t8))
        badan_bebas(m, T, "gorr", h, R, [(h + R @ (SG * V(-.35, -1.2, .25)), .3), (h + R @ (SG * V(.35, -1.1, .05)), .3)], "tjb", dict(buka=1.1, mata=1.5, marah=0, alis=.9, sedih=.4, senyum=-.6), ka=(-1.0, 1.9, .55), ki=(1.0, 1.9, .55))
    tn = ease(b - .10, b, T) * (1 - ease(b + .16, b + .30, T))                 # tendangan lurus
    tp = ease(c - .14, c, T)                                                    # lalu tinju ke atas
    A = rot(pi)
    kk = [(o + A @ lerp(V(-.17, 0, .1), V(-.10, 1.75, 1.30), tn), None if tn < .05 else None, A @ tilt(-1.0 * tn)), (o + A @ V(.17, 0, -.12 * (1 - tn)), None, A)]
    zems(m, T, o + V(0, .55 * tp * ease(c, c + .15, T), 0), pi, "tjz", ka=tuple(lerp(V(-.75, 1.35, -.35), V(-.72, 1.25, -.45), tp)), lepas=True, arah_alat=(-.25, -.45, -.85), ki=tuple(lerp(lerp(V(.55, 1.7, .5), V(.50, 1.25, -.2), ease(c - .30, c - .14, T)), V(.16, 3.35, .62), tp)), jari=(None, "batu"), daya=1.0, lean=.42 * ease(a, a + .08, T) * (1 - ease(b - .08, b, T)) - .18 * tn - .12 * tp, feet=kk, rasa=WAJAH_K)
    kilatan(m, T, b - .05, ZA + V(0, 1.0, 0), ZJ + V(0, 1.0, .6), .30)
    for i in range(2):
        debu(m, ZA + V(0, .1, -.5), T - a - .03 * i, 2.0 + i, 8, .6, .4)
    debu(m, GB, t8, 3.4, 10, .8, .5)
    serpihan(m, t8, GB + V(0, .2, 0), 22, 9, .32, 51, (0, 5, 0), 14)


terjang2 = terjang3 = terjang


@di_efek
def e_terjang(T, eye):
    c7, c8 = GB + V(0, 3.1, .9), GB + V(0, 4.2, .4)
    return X.pukulan(c7, T - wj(7), 1.3, X.ES_, None, 34, benih=2, kilat=.5, laju=1.6) + X.cincin_suar(c7, T - wj(7), 9, X.BAJA_, .35, .05) + X.pukulan(c8, T - wj(8), 1.6, X.ES_, None, 40, benih=5, kilat=.5, laju=2) + X.cincin_suar(GB + V(0, .3, 0), T - wj(8), 13, X.ES_, .45, .04, V(0, 1, 0))


# ------------------------------------------------------------ g8-g12: di udara, Zems melesat bolak-balik; tiap ketuk satu pukulan
LAMBAT["udara"] = [(g(8), 1), (G1, 1)]
PU = V(0, 30, -6)                                                              # pusat di atas awan
K_UD = (9, 9.5, 10, 10.5, 11, 11.5)
SISI = [V(-1, .25, .5), V(1, -.1, .4), V(-.6, .8, -.3), V(.9, .5, .2), V(-1, -.4, .3), V(.2, -1, .5)]
SIK = [(-.72, .68, .1), (.9, -.2, .3), (-.2, .9, -.4), (.8, .5, .1), (-.9, -.1, .4), (.1, .9, .4)]


def _gorr_udara(T):
    """Letak dan putaran Gorr di udara; tiap pukulan mengubah arahnya."""
    p, w = PU + V(0, 2.2 * (T - g(10)), 0), V(-.35, 0, .25)
    for k, s in zip(K_UD, SISI):
        x = max(0.0, T - g(k))
        e = 1 - exp(-9 * x)
        p = p - s * .85 * e * exp(-1.1 * x)
        w = w + V(-.25 * s[1], .35 * s[0], -.95 * s[0]) * e * .8
    return p, putaran(w)[0]


def udara(m, T):
    seting(m, T, redup=.20)
    NYALA[0], ISI_JAM[0] = 1.0, 1.0
    h, R = _gorr_udara(T)
    i = max([j for j, k in enumerate(K_UD) if T >= g(k) - .11], default=0)
    k0 = g(K_UD[i])
    gy = .3 * sin(19 * T)
    badan_bebas(m, T, "gorr", h, R, [(h + R @ (SG * V(-.38, -1.15 + .2 * gy, .25)), .3), (h + R @ (SG * V(.38, -1.1 - .2 * gy, .0)), .3)], "udg", dict(buka=1, mata=1.45, marah=0, alis=.9, sedih=.3, senyum=-.6), ka=(-1.05, 2.0 + gy, .45), ki=(1.05, 2.0 - gy, .45))
    s, s1 = unit(SISI[i]), unit(SISI[(i + 1) % 6])
    x = T - k0
    d = kw(x, (-.13, 7.0), (0, 1.75), (.05, 1.75), (.14, 6.5))                  # melesat masuk, memukul, melesat lewat
    c = h + s * d if x < .05 else h + lerp(s, -s1 * 0 + V(-s[0], s[1], s[2]), ease(.05, .15, x)) * d
    yw = float(np.arctan2(-s[0], -s[2]))
    Rz = rot(yw) @ tilt(.45)
    tb = ease(-.07, .01, x)
    D0, D1 = unit(V(-.8, .5, -.4)), unit(V(.5, .1, .9))
    badan_bebas(m, T, "zems", c, Rz, [(c + Rz @ V(-.2, -1.05, -.55), .9), (c + Rz @ V(.2, -.75, .25), .5)], "udz", WAJAH_K, ka=tuple(lerp(V(-.85, 2.6, .1), V(-.05, 2.0, .95), tb)), ki=(.62, 1.5, -.15), jari=(None, "batu"), lepas=True, arah_alat=tuple(unit(lerp(D0, D1, tb))), daya=1.0)
    for j, k in enumerate(K_UD):
        y = T - g(k)
        if -.02 < y < .34 and not HL.merekam():
            s_ = unit(SISI[j])
            q = _gorr_udara(g(k))[0]
            a, b = q + s_ * 9, q - V(s_[0], -s_[1] * .2, s_[2]) * 7
            w = (1 - y / .34)
            for z in range(2):
                petir(m, a + V(0, .25 * z, 0), b + V(0, .25 * z, 0), T + .17 * z, 9, .085 * w + .01, .30)


udara2 = udara3 = udara4 = udara5 = udara6 = udara


@di_efek
def e_udara(T, eye):
    d = []
    for j, k in enumerate(K_UD):
        if 0 < T - g(k) < 1:
            q = _gorr_udara(g(k))[0] + unit(SISI[j]) * 1.0
            d += X.pukulan(q, T - g(k), .95, X.ES_, None, 24, benih=j, kilat=.35, laju=1.6) + X.cincin_suar(q, T - g(k), 7, X.BAJA_, .28, .05)
    return d


# ------------------------------------------------------------ g12-g16: diam di atas awan, pedang terangkat ke arah matahari (gerak lambat)
LAMBAT["hening"] = [(g(11.9), 1), (g(12.1), .30), (g(15.3), .30), (g(15.7), 1), (G1, 1)]
wh = lambda k: waktu("hening", g(k))
HG, HZM = V(0, 27.5, -8), V(.2, 34.0, -4.5)
HEN = Pedang2((wh(12), (-.80, 2.3, .2), (-.6, .7, .2)), (wh(13.2), (-.84, 2.85, .24), (-.10, 1, .06)), (wh(15.4), (-.84, 2.90, .20), (-.08, 1, -.06)), (wh(15.8), (-.80, 2.85, .30), (-.25, .85, -.45)), (wh(16), (-.05, 2.2, .98), (0, .05, 1)), (wh(16.3), (.0, 1.15, .75), (.05, -.75, .6)), (wh(17), (.0, 1.2, .72), (.05, -.7, .6)))


def hening(m, T):
    u = ease(wh(12), wh(15.6), T)
    seting(m, T, redup=.25 + .35 * u)
    NYALA[0], ISI_JAM[0] = 1.0, 1.0
    R = rot(.3 * T) @ tilt(-1.35)
    h = HG + V(0, 1.0 - .8 * u, 0)
    gy = .10 * sin(4 * T)
    badan_bebas(m, T, "gorr", h, R, [(h + R @ (SG * V(-.38, -1.05 + gy, .35)), .3), (h + R @ (SG * V(.38, -1.15 - gy, .15)), .3)], "hng", dict(buka=.55, mata=1.55, marah=0, alis=1.0, sedih=.6, senyum=-.7, lirik=(0, .8)), ka=(-1.05, 2.1 + gy, .6), ki=(1.05, 2.1 - gy, .6))
    ka, D = HEN(T)
    c = HZM + V(0, .25 * sin(pi * u), 0)
    Rz = rot(pi) @ tilt(.10 + .30 * ease(wh(15.7), wh(16), T))
    badan_bebas(m, T, "zems", c, Rz, [(c + Rz @ V(-.2, -1.15, -.35), .7), (c + Rz @ V(.2, -.80, .25), .4)], "hnz", WAJAH_K, ka=ka, ki=(.30, 2.6, .30) if False else (.62, 1.45, -.10), jari=(None, "batu"), lepas=True, arah_alat=D, daya=1.0)
    if not HL.merekam() and T > wh(13):                                        # bilah cahaya memanjang
        L = 9.0 * ease(wh(13), wh(15.2), T)
        q = np.asarray(LETAK["titik"][0], float)
        q = c + Rz @ (q - V(0, HZ, 0)) if np.linalg.norm(q - c) > 8 else q
        A_, B_ = q + Rz @ (V(*D) * .7), q + Rz @ (V(*D) * (2.2 + L))
        for r_, v_ in ((.26, .62), (.15, 1.0), (.07, 3.0)):
            r1, Lb = r_ * (1 + .06 * sin(50 * T)), float(np.linalg.norm(B_ - A_)); ua = (B_ - A_) / Lb; Lk = min(1.5, .6 * Lb)      # pangkal cahaya meruncing ke bilah
            for j in range(30):
                m.rod(A_ + ua * Lk * j / 30, A_ + ua * Lk * (j + 1.2) / 30, max(.05, r1 * ((j + 1) / 30) ** .8), CAHAYA, v_, 11)
            m.rod(A_ + ua * Lk, lerp(A_, B_, 1 - .05 * (r_ > .1)), r1, CAHAYA, v_, 11)
        for z in range(2):
            petir(m, A_, B_, T + .2 * z, 9, .04, .32)


hening2 = hening3 = hening


@di_efek
def e_hening(T, eye):
    u = ease(wh(12.3), wh(14), T) * (1 - ease(wh(15.7), wh(15.95), T))
    c = HZM + V(-.3, 4.3, 0)
    return (X.tersedot(c, T, 6.5, X.ES_, 60, 1.0, benih=3, kuat=u) if u > .02 else []) + X.suar_diam(c, 2.6 + 2.2 * u, X.ES_, .22 + .18 * u) + X.pukulan(HG + V(0, 1.5, 0), T - wh(16), 2.2, X.ES_, None, 40, benih=7, kilat=.6, laju=2)


# ------------------------------------------------------------ g16-g20: lautan awan terbelah sampai ke ufuk
LAMBAT["belah"] = [(g(15.9), 1), (G1, 1)]


def celah_(T):
    return CELAH_A * ease(g(16.3), g(18.6), T)


def belah(m, T):
    c = celah_(T)
    latar_b(m, T, "belah", redup=.34 * (1 - ease(g(18), g(20), T)), celah=max(.03, c), nyala=1.0 - .75 * ease(g(18), g(21), T))
    if HL.merekam():
        return
    u = (T - g(16)) / (1.9 * B)
    if 0 < u < 1:                                                              # bilah raksasa menyapu lurus menjauh
        R_ = np.column_stack((V(0, 1, 0), V(0, 0, -1), V(-1, 0, 0)))
        for a_, r_, w_ in ((0, 1.0, .75), (4, .86, 3.0)):
            gelombang_tebas(m, V(0, YA + 12, -14 + a_), V(0, YA + 12, -360 + a_), T - g(16), 1.9 * B, R_, 20 * r_, 60 * r_, w_)
        z = lerp(-14, -360, u)
        for r_, v_, h_ in ((1.9, .55, 62), (1.1, 1.0, 64), (.45, 3.0, 66)):
            x = -2.2 * sin(.045 * z)
            m.rod(V(x, YA - 6, z), V(x, YA + h_ * (1 + .8 * u), z - 14), r_ * (1 + 1.6 * u), CAHAYA, v_, 11)
        p = V(-2.2 * sin(.045 * z), YA + 2, z)
        for j in range(-3, 4):
            petir(m, p, p + V(9 * j, 13 + 2 * abs(j), 26), T + .1 * j, 8, .22, 1.8)
    # Gorr terpental seperti meteor di sepanjang belahan
    v = float(np.clip((T - g(16.2)) / (3.4 * B), 0, 1))
    z = lerp(-26, -400, v)
    q = V(-2.2 * sin(.045 * z), lerp(6, 16, v) + 3 * abs(sin(7 * v)), z)
    if v < 1:
        m.ball(q, 1.5, CAT, LORENG, n=13, m=9)
        m.rod(q, q + V(.5, .6, 16 + 30 * v), .7, CAHAYA, .7, 9)


belah2 = belah3 = belah


@di_efek
def e_belah(T, eye):
    return X.cincin_suar(V(0, YA + 4, -26), T - g(16), 60, X.ES_, .7, .03)


# ------------------------------------------------------------ g20-g24: puncak-puncak jauh ikut teriris, puncaknya tergelincir satu per satu
LAMBAT["gunung"] = [(g(19.9), 1), (G1 + .6, 1)]
GN = [(V(x, YA - 14, z), r, h, k, N) for (x, z, h, r), k, N in zip(PUNCAK3, T_IRIS_G, N_IRIS_G)]


AYG = Pedang2((g(19.7), (-.92, 2.75, .05), (-.70, .60, -.45)), (g(20), (.02, 2.05, .95), (.25, .15, 1)), (g(20.3), (.55, 1.35, .62), (.92, -.35, .2)), (g(20.75), (.48, 1.35, .50), (.90, -.30, -.15)), (g(21), (.0, 2.1, .95), (-.05, .35, 1)), (g(21.3), (-.75, 2.70, .35), (-.80, .55, .1)),
              (g(21.75), (-.90, 2.70, .05), (-.80, .45, -.45)), (g(22), (.02, 2.05, .95), (.20, .05, 1)), (g(22.35), (.55, 1.45, .62), (.95, -.20, .2)), (g(24), (.50, 1.40, .60), (.92, -.28, .2)))


def gunung(m, T):
    c = CELAH_A
    latar_b(m, T, "gunung", redup=.34, celah=c, nyala=.35, lewat=("aula",))
    zems(m, T, V(0, 0, -18.6), pi, "gnz", ka=AYG(T)[0], lepas=True, arah_alat=AYG(T)[1], daya=1.0, turn=.35 * sin(pi * (T - g(20)) / B), feet=[(V(.30, 0, -18.35), None), (V(-.26, 0, -18.95), None)], bob=-.10, rasa=WAJAH_K)
    if HL.merekam():
        return
    for p, r, h, k, N in GN:                                                   # garis cahaya irisan
        t = T - g(k)
        if 0 < t < .34:
            q = p + V(0, .54 * h, r * .42)
            e = unit(np.cross(N, V(0, 0, 1)))
            w = 1 - t / .34
            m.rod(q - e * 110, q + e * 110, 1.8 * w + .05, CAHAYA, .6, 9)
            m.rod(q - e * 110, q + e * 110, .8 * w + .03, CAHAYA, 3.0, 9)


gunung2 = gunung3 = gunung


@di_efek
def e_gunung(T, eye):
    d = []
    for j, (p, r, h, k, N) in enumerate(GN):
        q = p + V(0, .54 * h, r * .45)
        d += X.pukulan(q, T - g(k), 9, X.ES_, None, 20, benih=j, kilat=.4) + X.cincin_suar(q, T - g(k), 60, X.BAJA_, .5, .04)
    return d + X.cincin_suar(V(0, 20, -230), T - G1, 170, X.EMAS_, .6, .03) + X.pukulan(V(0, 26, -230), T - G1, 16, X.EMAS_, None, 30, benih=9, kilat=.7)


def _pu(T):
    return _gorr_udara(T)[0]


def _ikut_u(a, b, e0, e1, q=(0, .6, 0), lensa=(58, 58), miring=(0, 0)):
    """Kamera di udara mengitari Gorr."""
    return [(float(t), tuple(PU + V(*lerp(V(*e0), V(*e1), u)) + V(0, 2.2 * (t - g(10)), 0)), tuple(.6 * _pu(t) + .4 * (PU + V(0, 2.2 * (t - g(10)), 0)) + V(*q)), lerp(*lensa, u), lerp(*miring, u)) for t, u in zip(np.linspace(a, b, 7), np.linspace(0, 1, 7))]


BIDIKAN_LAGA_B = [
    bidik("bangkit", [(G0, (-.5, 2.1, 4.9), (-.1, 2.95, 0), 56, -3), (g(.15), (-.55, 2.0, 5.6), (-.1, 3.05, 0), 62, -5), (g(.95), (-.4, 2.3, 4.6), (-.08, 2.9, 0), 54, -2)]),
    bidik("bangkit2", [(g(.95), (-8.6, 2.2, -3.0), (.0, 3.1, -7.4), 64, 4), (g(1.7), (-8.2, 2.1, -4.6), (.0, 3.1, -9.2), 62, 3)]),
    bidik("bangkit3", [(g(1.7), (1.3, .9, 4.6), (-.15, 3.3, -3), 62, -3), (g(2.6), (1.0, 1.1, 3.7), (-.15, 3.2, -3), 60, -2)]),
    bidik("tebang", [(g(2.6), (.9, 2.4, -3.9), (.0, 2.6, 0), 52, 3), (g(3.2), (.7, 2.5, -3.5), (.0, 2.65, 0), 52, 2)]),
    bidik("tebang2", [(g(3.2), (9.0, 2.0, -.3), (.0, 2.9, -1.2), 62, 5), (g(4.1), (8.2, 2.0, -.5), (.0, 2.9, -.9), 60, 3)]),
    bidik("tebang3", [(g(4.1), (1.7, 1.6, 5.0), (.0, 3.1, -3), 66, -5), (g(5.05), (1.3, 1.7, 4.4), (.0, 3.0, -3), 64, -3)]),
    bidik("tebang4", [(g(5.05), (-8.2, 1.5, -2.6), (.0, 2.9, -1.6), 62, 4), (g(6.1), (-7.2, 1.6, -2.8), (.0, 2.8, -1.1), 58, 2)]),
    bidik("terjang", [(g(6.1), (.8, 1.0, 3.6), (.0, 2.7, -4), 60, 3), (g(6.75), (.5, 1.1, 1.6), (.0, 2.8, -6), 66, 4)]),
    bidik("terjang2", [(g(6.75), (-8.9, 2.2, -7.6), (.0, 3.3, -8.9), 62, -5), (g(7.05), (-8.7, 2.1, -7.8), (.0, 3.3, -9.1), 61, -6), (g(7.7), (-8.2, 2.2, -7.7), (.0, 3.4, -9.1), 61, -4)]),
    bidik("terjang3", [(g(7.7), (1.5, .9, -4.9), (-.2, 3.9, -10), 66, 6), (g(8.05), (1.6, .9, -4.7), (-.2, 4.4, -10), 68, 7), (g(8.75), (1.6, 1.0, -4.3), (-.3, 11.0, -10.4), 72, 5)]),
    bidik("udara", _ikut_u(g(8.75), g(9.55), (-6.5, 1.0, 9.0), (-5.0, 1.6, 9.6), lensa=(58, 56), miring=(-7, -3))),
    bidik("udara2", _ikut_u(g(9.55), g(10.3), (8.6, -2.6, 7.0), (7.4, -2.0, 8.2), lensa=(58, 58), miring=(7, 4))),
    bidik("udara3", _ikut_u(g(10.3), g(11.0) - .03, (-2.0, 7.0, 9.2), (-.8, 6.4, 9.6), lensa=(58, 58), miring=(-5, 0))),
    bidik("udara4", _ikut_u(g(11.0) - .03, g(12), (-7.6, -3.2, 7.4), (-5.6, -2.2, 9.4), lensa=(60, 62), miring=(-6, 4))),
    bidik("hening", [(g(12), (-9.5, 27.0, 8.5), (.2, 31.5, -6), 58, -4), (g(13.5), (-8.2, 26.6, 9.0), (.2, 31.8, -6), 56, -2)]),
    bidik("hening2", [(g(13.5), (1.8, 33.9, -9.2), (.10, 35.7, -4.5), 54, 4), (g(14.8), (1.4, 34.0, -8.8), (.10, 35.2, -4.5), 52, 2)]),
    bidik("hening3", [(g(14.8), (-3.0, 41.5, 2.2), (.1, 30.2, -7.2), 62, 6), (g(15.75), (-2.4, 40.8, 1.6), (.1, 30.0, -7.2), 60, 4), (g(16.25), (-2.2, 42.0, 2.4), (.1, 29.0, -7.5), 64, 2)]),
    bidik("belah", [(g(16.25), (5.5, 13.0, 8.0), (.0, 1.0, -70), 66, 3), (g(18), (3.5, 17.0, 3.0), (-1.0, -4.0, -70), 66, 0)]),
    bidik("belah2", [(g(18), (2.0, 54, -8), (-1, -15, -46), 62, -4), (g(20), (1.0, 62, -16), (-1, -15, -60), 62, 0)]),
    bidik("gunung", [(g(20), (-.75, 3.8, -12.3), (-6.0, 8.2, -60), 62, 3), (g(20.95), (-.45, 3.9, -13.0), (-4.6, 8.8, -60), 58, 1)]),
    bidik("gunung2", [(g(20.95), (.75, 3.7, -12.4), (7.0, 8.4, -60), 62, -3), (g(21.9), (.45, 3.8, -13.1), (6.6, 9.0, -60), 56, -1)]),
    bidik("gunung3", [(g(21.9), (0, 13, -78), (2, 22, -240), 56, -3), (g(24), (1, 14, -92), (2, 24, -240), 52, 0), (T_LAYANG, (1, 15, -96), (2, 25, -240), 51, 0)]),
]
