# ############################################################ pembuka dan penutup: satu adegan yang disambung di detik 0
LD = MN + V(0, 15.65, 6.45)                                                    # birai menara tempat raja melompat
JT = PJ + V(0, -.4, .85)                                                       # raja menempel di muka jam
TERBANG = dict(ka=(-.95, 2.35, -.20), ki=(.95, 2.30, .55), D=(.10, .22, 1), r=("l", -.20, -1.02, -.55, .2), l=("l", .20, -.82, .30, .1), lean=.42)
TEMPEL = dict(ka=(-1.15, 2.35, .05), ki=(1.15, 2.35, .05), D=(-.35, 1, .1), r=("l", -.62, -1.12, .05, .2), l=("l", .62, -1.12, .05, .2), lean=-.05, yaw=0., bank=.10)
TENDANG0 = V(.10, 3.15, -1.85)                                                 # tempat telapak Zems mengenai raja di pembuka
A_SEAM, A_BUKA = T_SEDOT - .06 - LAMA, T_JATUH[0] + .05
ZT = -1.15                                                                     # Zems selesai berbalik (detik terhadap sambungan)
GA_RAJA = Gerak("tock", (-2.34, dict(h=RT + V(0, HT - .55, .2), r=TAPAK(RT, -1), l=TAPAK(RT, 1), ka=(-.5, 1.5, .5), ki=(.5, 1.5, .6), lean=.2, D=(-.2, 1, .1))),
                (-2.20, dict(h=RT + V(0, HT + .9, -.6), r=("l", -.3, -1.05, .5, .3), l=("l", .3, -1.1, .55, .3), ka=(-1.0, 1.9, .75), ki=(1.0, 1.9, .8), lean=-.35)),
                (-1.72, dict(h=V(0, 9.5, -13.5), ka=(-1.0, 2.3, .8), ki=(1.0, 2.4, .8), lean=.25)), (-1.42, dict(h=LD + V(0, HT + .15, -.25), lean=.05, r=("w", LD[0] - .25, LD[1], LD[2] - .3), l=("w", LD[0] + .25, LD[1], LD[2] - .2), ka=(-.9, 1.7, .4), ki=(.8, 1.9, .5), D=(-.16, 1, .16))),
                (-1.05, dict(h=LD + V(0, HT - .50, -.20), lean=.30, ka=(-.9, 1.5, -.1), ki=(.8, 1.4, -.1))), (-.80, dict(h=LD + V(0, HT + .35, .25), lean=.15)),
                (-.45, dict(TERBANG, h=V(-.3, 16.2, -12.6), lean=.10)), (-.12, dict(h=V(-1.2, 7.7, -3.9), lean=.22)), (0, dict(h=V(-1.25, 7.3, -3.6), lean=.24)), (1.6, dict(h=V(-.7, 6.4, -3.5), lean=.32)), (T_KALAH - .5, dict(h=V(0, 5.5, -3.4), lean=.40)),
                (T_KALAH - .10, dict(h=V(.1, 4.9, -3.2), lean=.30, D=(.1, .1, 1))), (T_KALAH, dict(h=V(.1, 4.55, -2.95), lean=-.05, ka=(-1.0, 2.1, .6), ki=(1.0, 2.1, .7), r=("l", -.3, -.9, .6, .2), l=("l", .3, -.95, .7, .2))),
                (T_KALAH + .07, dict(h=V(.1, 5.2, -4.6), lean=-.35)), (T_KALAH + .24, dict(h=V(.05, 16.5, -17.6), lean=-.10, D=(-.35, 1, .1))), (T_KALAH + .30, dict(TEMPEL, h=JT)), (T_KALAH + 1.2, dict(h=JT - V(0, .35, 0))))
LAMBAT["awal_"] = [(A_SEAM, 1), *_henti(T_KALAH, .30, .10), (T_BALIK0 - .012, 1), *balik(T_BALIK0, T_BALIK0B, waktu("x", T_BALIK0) + .55), (T_JATUH[0] + .2, 0)]


def _tendang_awal(T):
    """Zems menghadap kamera; kaki kirinya menendang lurus ke belakang tanpa menoleh."""
    return _GA_ZEMS(T)


_kn, _kr = ("w", -.21, 0, .05), ("w", .21, 0, -.02)
_GA_ZEMS = Gerak("zems", (T_KALAH - .9, dict(h=(0, HZ, 0), r=_kn, l=_kr, saku=1.)), (T_KALAH - .30, dict(h=(-.03, HZ - .10, .03), lean=.10)), (T_KALAH - .12, dict(h=(-.06, HZ - .06, .05), lean=.42, l=("l", .17, -.55, -.35, -.3))),
                  (T_KALAH, dict(h=(-.08, HZ + .05, .02), lean=1.02, l=("w", *TENDANG0))), (T_KALAH + .10, dict(h=(-.08, HZ + .05, .04), lean=.98)), (T_KALAH + .34, dict(h=(-.02, HZ - .05, .02), lean=.25, l=("l", .17, -1.0, -.25, 0))), (T_KALAH + .52, dict(h=(0, HZ, 0), lean=0., l=_kr)), (T_KALAH + 1.0, dict(h=(0, HZ, 0))))


def awal(m, T):
    """Raja melompat dari menara ke arah Zems; Zems menendangnya tanpa menoleh; waktu diputar balik. T negatif = ujung akhir video."""
    c = waktu("awal_", T)
    t1 = T_KALAH + .30
    seting(m, T, retak=max(.85 * ease(t1 - .01, t1 + .10, c), 1.0 - ease(-2.25, -1.5, T)))
    w = putar_waktu(TV[0])
    gr = GA_RAJA
    jerit = ease(-.85, -.5, c) * (1 - ease(T_KALAH - .05, T_KALAH, c))
    kena = ease(T_KALAH - .02, T_KALAH + .02, c)
    b = bicara(T - 0, *U["what happens now"][:2]) if 0 else 0
    raja_g(m, T, _Waktu(gr, c), "ar", kembang=(.55 + .45 * sin(2.1 * T) ** 2) * ease(-.8, -.3, c) * (1 - .6 * kena) + .5 * ease(-2.3, -2.1, c) * (1 - ease(-1.6, -1.4, c)),
           rasa=dict(marah=.95 * (1 - kena), buka=max(.72 * jerit, .55 * kena, .6 * ease(-2.3, -2.2, c) * (1 - ease(-1.5, -1.4, c))), mata=1.05 + .35 * kena, sedih=.7 * kena, senyum=-.1), jari=(None, "kertas"))
    # Zems
    if c < T_KALAH - .9 or T < 0:
        u = ease(-2.05, ZT, T)
        zems(m, T, Z0, pi + pi * u, id="awal", nod=-.02, rasa=dict(lirik=(.35 * ease(.9, 1.3, T) * (1 - ease(2.0, 2.3, T)), .12 * ease(.9, 1.3, T)), mata=.76, alis=-.35))
    else:
        zems_g(m, T, _Waktu(_GA_ZEMS, c), "awalg", rasa=dict(BIASA, lirik=(0, .1)))
    for a, b_ in MUNDUR[:1] + MUNDUR[-1:]:
        pass
    if w > .05:
        h, R, *_ = gr(c)
        e = np.asarray(m.eye, float)
        cincin_waktu(m, h + V(0, .9, 0), align_z(e - h), 3.3, -9 * TV[0], w, .07)
    if T < -1.0:                                                               # serpihan menara terbang kembali ke tempatnya
        x = (T + LAMA - T_SEDOT) / .80
        if x < 1:
            serpih(m, (T_SEDOT - T_RETAK - .17) * (1 - ease(-.1, .05, x)) + 2.9 * ease(-.1, .05, x) * (1 - max(0, x)) ** .8 if x < .05 else 2.9 * (1 - x) ** .8)
    hambur(m, c - t1, PJ + V(0, 0, .4), 3, 26, 7.0, V(0, 0, 4), .36, 15, .12, 7.0, (3, 1, 2), gigi=1)
    debu(m, PJ + V(0, 0, 1), c - t1, 5.0, 14, 1.0, .5)
    debu(m, Z0 + V(0, 0, -1), c - T_KALAH, 1.6, 9, .7, .4)


awal2 = awal3 = awal4 = awal5 = awal


class _Waktu:
    """Gerak yang dibaca pada detik cerita c, apa pun detik yang diminta."""

    def __init__(s, g_, c):
        s.g, s.c = g_, c

    def __call__(s, T):
        return s.g(s.c)


def align_z(d):
    """Kerangka dengan sumbu z ke arah d."""
    z = unit(np.asarray(d, float))
    x = unit(np.cross(V(0, 1, 0), z) + 1e-6)
    return np.column_stack((x, np.cross(z, x), z))


@di_efek
def e_awal(t, eye):
    c = waktu("awal_", t)
    t1 = T_KALAH + .30
    k = TENDANG0 + V(0, .1, -.3)
    d = X.pukulan(k, c - T_KALAH, 1.5, X.ES_, None, 30, benih=3, kilat=.35, laju=1.5) + X.cincin_suar(k, c - T_KALAH, 3.4, X.ES_, .28, .05)
    d += X.pukulan(JT + V(0, -1.2, .3), c - t1, 3.2, X.EMAS_, None, 46, benih=5, kilat=.10, laju=1.8) + X.cincin_suar(JT, c - t1, 9.0, X.EMAS_, .4, .04)
    return d


SEAM = [(-2.45, (-2.9, 1.9, 4.9), (0.3, 2.9, -3.5), 60, -4), (-1.9, (-2.7, 1.2, 5.4), (0.4, 6.0, -8), 64, -3), (-1.3, (-2.4, 0.95, 5.7), (0.8, 9.4, -14), 67, -2), (-0.6, (-2.1, 0.85, 5.8), (0.8, 9.2, -13), 67, -1), (0, (-1.95, 0.8, 5.8), (0.6, 7.7, -11), 61, 0), (0.5, (-1.8, 0.8, 5.7), (0.6, 7.4, -11), 60, 0.5), (1.05, (-1.65, 0.8, 5.6), (0.7, 7.1, -11), 59, 1), (1.6, (-1.5, 0.8, 5.5), (0.8, 6.8, -11), 58, 1.5)]


def seam(nama, geser):
    """Kamera sambungan: kunci yang sama dipakai di awal dan di akhir, jadi letak dan kecepatannya sama di kedua sisi."""
    k = [(t + geser, e, _fz(e, q, Z0, lebih=2.0), f_, b) for t, e, q, f_, b in SEAM]
    return Shot(nama, max(0.0, k[0][0] + .05 if geser else 0.0), k, light="siang", shadow=((0., 0., -3.), 30), sd=.18)


# ------------------------------------------------------------ Nobody ever remembers: es krim yang selalu jatuh
OB = V(-4.2, 0, 7.6)                                                           # bocah dan es krimnya
LAMBAT["lupa"] = [(T_JATUH[0] - .1, 1), (T_JATUH[1] - .012, 1), *balik(T_JATUH[1], T_JATUH[2], T_JATUH[1] - T_JATUH[0] - .02), (T_JATUH[2] + .03, 1), (T_JATUH[2] + 2, 1)]


def lupa(m, T):
    """Anak kecil menjatuhkan es krim, waktu mundur, lalu es krimnya jatuh lagi."""
    seting(m, T)
    t = T - T_JATUH[0]
    y_ = .55
    o = OB
    sed = ease(.22, .36, t)
    ka = V(-.34, 1.72 + .05 * sin(9 * T) * (1 - sed), .78)
    k, H, tg = tampil(m, T, "bocah", o, y_, id="bocah", ka=tuple(ka), ki=tuple(lerp(V(.45, 1.5, .4), V(.40, 2.0, .62), sed)), pegang=(dict(jenis="gagang", D=V(.05, 1, .05), r=.075), None), jari=(None, "kertas"),
                      nod=.10 + .30 * sed, lean=.10 * sed, rasa=dict(senyum=.9 - 1.6 * sed, buka=.5 * (1 - sed) + .55 * sed, sedih=sed, mata=1.0 + .35 * sed, lirik=(0, -.5 * sed)))
    if not HL.merekam():
        c = LETAK["titik"][0]
        putar(m, c, [.02, .085, .16, .15], [-.26, -.05, .24, .25], CAT, 20, garis=.016, n=15)          # corong
        for j in range(3):
            m.rod(c + V(.03 * j - .03, -.1, .09), c + V(.05 * j - .05, .2, .145), .008, CAT, 31, 5)
        u = max(0.0, t - .06)                                                   # dua gumpal es krim: miring, meluncur, jatuh
        p = c + V(0, .33, 0) + rot(y_) @ V(-.05 - 1.15 * u, 0, .10 + .75 * u) * min(1, u * 8) + V(0, .25 * u - .5 * 15 * u * u, 0)
        lt = .13
        pip = float(np.clip((lt - p[1]) / .3, 0, 1)) if p[1] < lt else 0
        p[1] = max(p[1], lt)
        a = 3.0 * min(u, .42)
        e = 1 + .8 * min(1, 4 * pip)
        for d, r, v in ((0, .18, 7), (.22, .155, 40)):
            q = p + (rot(y_) @ tilt(a)) @ V(0, d * (1 - .6 * min(1, pip * 4)), .12 * min(1, pip * 4))
            bola(m, q, V(r * e, r / e, r * e), CAT, eye3, .022, v, 15, 10)
        bola(m, p + (rot(y_) @ tilt(a)) @ V(0, .42 * (1 - .8 * min(1, pip * 4)), .2 * min(1, 4 * pip)), .06, CAT, eye3, .014, 0, 9, 7)
    for n, q, ph in (("bibi", OB + V(-2.6, 0, -2.6), 0), ("roti", OB + V(1.3, 0, -3.8), 1.3)):        # orang lain mengulang gerakan yang sama
        g_ = .5 + .5 * sin(7.5 * t + ph)
        tampil(m, T, n, q, ke(q, OB + V(1, 0, 3)), id="l" + n, ka=(-.50, 1.45, .25), ki=tuple(lerp(V(.55, 1.9, .5), V(.75, 2.55, .3), g_)), jari=(None, "kertas"), rasa=dict(senyum=.8, buka=.15))


lupa2 = lupa


def ingat_(m, T):
    """Hanya Zems yang melirik ke menara: ia ingat."""
    seting(m, T)
    u = ease(T_JATUH[2] + .30, T_JATUH[2] + .55, T)
    zems(m, T, Z0, .20, id="zi", turn=.42 * u, nod=-.10 * u, rasa=dict(lirik=(-.7 * ease(T_JATUH[2] + .12, T_JATUH[2] + .24, T) + .9 * u, .30 * u), alis=-.35 + .30 * u, mata=.78 + .08 * u))


# ------------------------------------------------------------ Finally! We meet, boy! (dipakai dua kali, persis sama)
D1, D2 = mulai("finally") - .22, mulai("finally #2") - .22                      # detik video saat raja mendarat
SAPA = Gerak("tock", (-.30, dict(TERBANG, h=RT + V(0, 10.5, -6.5), lean=.2, D=(.05, 1, .35), ka=(-.9, 2.2, .4))), (-.02, dict(h=RT + V(0, HT + .5, -.15), lean=.1, r=("l", -.22, -1.25, .05, 0), l=("l", .22, -1.20, .1, 0))), (.05, dict(h=RT + V(0, HT - .62, 0), lean=.34, r=TAPAK(RT, -1, 1.7), l=TAPAK(RT, 1, 1.7), ka=(-.9, 1.5, .5), ki=(.9, 1.3, .5), D=(-.16, 1, .16))),
             (.22, dict(h=RT + V(0, HT - .45, 0), lean=.25)), (.42, dict(h=RT + V(0, HT + .02, 0), lean=-.16, ka=(-1.05, 2.05, .35), ki=(1.10, 2.35, .45), D=(-.30, 1, .05))), (.95, dict(h=RT + V(0, HT, 0), lean=-.12)),
             (1.28, dict(h=RT + V(0, HT, .05), lean=.05, ka=(-.90, 1.66, .46), ki=(.42, 2.0, 1.02), D=(-.16, 1, .14))), (1.90, dict(h=RT + V(0, HT, .08), lean=.08)), (2.10, dict(h=RT + V(0, HT, .14), lean=.20, ki=(.16, 1.98, 1.14))), (2.9, dict(h=RT + V(0, HT, .14), lean=.17)))


def sapa(m, T, c, D_, id):
    """Raja mendarat dan menyapa; c = detik sejak mendarat."""
    b = 0.0
    for n in ("finally", "we meet", "boy"):
        a = U[n if D_ == D1 else n + " #2"]
        b = max(b, bicara(T if 0 else c + D_, *a[:2]))
    raja_g(m, T, _Waktu(SAPA, c), id, kembang=1.0 * (1 - ease(.0, .45, c)), jari=(None, "tunjuk" if c > 1.15 else "kertas"), arah=(None, V(0, -.06, 1) if c > 1.15 else None), telapak=(None, V(0, -1, 0) if c > 1.15 else V(-.3, .6, .6)),
           rasa=dict(marah=.55, senyum=.85 * (1 - b), buka=b, mata=1.05, alis=.1))
    debu(m, RT, c, 3.0, 13, .9, .5)


LAMBAT["temu"] = [(D1 - .2, 1), *_henti(T_HI, .28, .09), (T_BALIK1 - .012, 1), *balik(T_BALIK1, T_BALIK1B, T_BALIK1 - D1 + .05)]
K1 = RT + V(.05, 2.55, .55)                                                    # telapak Zems mengenai dada raja
_zh = V(0, HZ, 0)
GZ1 = Gerak("zems", (D1 - 1, dict(h=_zh, yaw=pi, r=("w", .21, 0, .05), l=("w", -.21, 0, -.02), saku=1.)), (T_HI - .42, dict(h=_zh)), (T_HI - .26, dict(h=V(0, HZ - .16, -.35), lean=.22)), (T_HI - .10, dict(h=V(0, HZ + .35, -2.5), lean=.1, r=("l", -.17, -.35, .45, .6), l=("l", .17, -1.1, -.45, -.2))),
            (T_HI, dict(h=V(-.05, HZ + .75, -3.55), lean=-.50, r=("w", *K1), l=("l", .17, -.95, -.25, .1))), (T_HI + .12, dict(h=V(-.05, HZ + .72, -3.60), lean=-.45)), (T_HI + .40, dict(h=V(0, HZ - .22, -3.1), lean=.12, r=("w", .21, 0, -2.95), l=("w", -.21, 0, -3.1))), (T_HI + .7, dict(h=V(0, HZ, -3.1), lean=0.)), (T_HI + 2, dict(h=V(0, HZ, -3.1))))
GR1 = Gerak("tock", (T_HI - .12, dict(h=RT + V(0, HT, .14), lean=.10, r=TAPAK(RT, -1, 1.7), l=TAPAK(RT, 1, 1.7), ka=(-.90, 1.66, .46), ki=(.16, 1.98, 1.14), D=(-.16, 1, .14))), (T_HI, dict(h=RT + V(0, HT + .02, .02), lean=.16)),
            (T_HI + .05, dict(h=RT + V(0, HT + .6, -1.6), lean=-.55, r=("l", -.25, -.85, .75, .3), l=("l", .25, -.9, .8, .3), ka=(-.8, 2.2, 1.0), ki=(.8, 2.2, 1.0))), (T_HI + .20, dict(h=lerp(RT, JT, .72) + V(0, 2.6, 0), lean=-.25, D=(-.35, 1, .1))), (T_HI + .25, dict(TEMPEL, h=JT)), (T_HI + .5, dict(h=JT)), (T_HI + 1.4, dict(h=JT - V(0, .5, 0), bank=.16)))


def temu(m, T):
    """Putaran pertama: raja menyapa, Zems menjawab "Hi." dan menendangnya sampai menempel di muka jam."""
    c = T - D1
    t1 = T_HI + .25
    seting(m, T, retak=.95 * ease(t1 - .01, t1 + .10, T))
    v = bicara(T, *U["hi"][:2])
    if T < T_HI - .42:
        zems(m, T, Z0, pi, id="zs", rasa=dict(buka=.55 * v, lirik=(0, .25)), nod=-.08)
    else:
        zems_g(m, T, GZ1, "zt", rasa=dict(BIASA, mata=.70))
    w = putar_waktu(TV[0])
    if T < T_HI - .1:
        sapa(m, T, c, D1, "rs")
    else:
        b = bicara(TV[0], *U["rewind"][:2])
        k = ease(T_HI - .02, T_HI + .02, T)
        raja_g(m, T, GR1, "rt", kembang=k * (1 - ease(t1, t1 + .1, T)), jari=(None, "kertas"), rasa=dict(buka=max(b, .7 * k * (1 - ease(t1, t1 + .15, T))), mata=1.1 + .35 * k, marah=.5 * ease(t1 + .2, t1 + .4, T), sedih=.8 * k * (1 - ease(t1 + .2, t1 + .4, T)), senyum=-.2))
    if w > .05:
        h = (GR1(T) if T > T_HI - .1 else SAPA(c))[0]
        cincin_waktu(m, h + V(0, .9, 0), align_z(np.asarray(m.eye, float) - h), 3.4, -9 * TV[0], w, .07)
    hambur(m, T - t1, PJ + V(0, 0, .4), 4, 34, 7.0, V(0, 1, 4), .38, 15, .12, 7.5, (3, 1, 2), gigi=1)
    debu(m, PJ + V(0, 0, 1), T - t1, 5.5, 14, 1.0, .5)
    debu(m, V(0, 0, -3.0), T - T_HI, 2.4, 12, .8, .45)


temu2 = temu3 = temu4 = temu5 = temu6 = temu7 = temu


@di_efek
def e_temu(T, eye):
    t1 = T_HI + .25
    d = X.pukulan(K1 + V(0, 0, .1), T - T_HI, 1.9, X.ES_, None, 36, benih=6, kilat=.35, laju=1.6) + X.cincin_suar(K1, T - T_HI, 4.4, X.ES_, .3, .05)
    d += X.pukulan(JT + V(0, -1.2, .3), T - t1, 3.6, X.EMAS_, None, 50, benih=5, kilat=.10, laju=2.0) + X.cincin_suar(JT, T - t1, 11.0, X.EMAS_, .4, .04)
    return d + X.dinding_kejut(RT, T - D1, X.EMAS_, 5.0, 1.0, .4)


# ------------------------------------------------------------ putaran kedua: Zems ingat
T_BK = akhir("i do not") + .06                                                 # raja mulai mengelak
_h2 = T_KENA2
K2 = RT + V(1.05, 2.05, .9)                                                    # wajah raja sesudah mengelak ke kirinya
GR2 = Gerak("tock", (T_BK - .5, dict(h=RT + V(0, HT, .05), lean=.05, r=TAPAK(RT, -1, 1.5), l=TAPAK(RT, 1, 1.5), ka=(-.90, 1.66, .46), ki=(.62, 1.5, .5), D=(-.16, 1, .14))), (T_BK, dict(h=RT + V(-.10, HT - .08, 0))), (_h2 - .03, dict(h=RT + V(.72, HT - .80, .15), lean=.42, bank=-.42, ki=(.9, 1.7, .7), ka=(-.95, 1.9, .5), D=(-.5, 1, .1))),
            (_h2, dict(h=RT + V(.76, HT - .84, .15), lean=.44, bank=-.44)), (_h2 + .06, dict(h=RT + V(.72, HT + .2, -1.1), lean=-.7, bank=.1, r=("l", -.3, -.9, .8, .3), l=("l", .3, -1.0, .7, .3), ka=(-1.1, 2.1, .6), ki=(1.1, 2.3, .6))),
            (_h2 + .30, dict(h=RT + V(.5, 1.5, -3.6), lean=-1.35, bank=0.)), (_h2 + .42, dict(h=RT + V(.45, .55, -4.3), lean=-1.50)), (_h2 + .55, dict(h=RT + V(.45, .75, -4.7), lean=-1.52)), (_h2 + .70, dict(h=RT + V(.45, .52, -4.9), lean=-1.52)), (_h2 + 2.5, dict(h=RT + V(.45, .52, -4.9))))
GZ2 = Gerak("zems", (T_BK - 1, dict(h=_zh, yaw=pi, r=("w", .21, 0, .05), l=("w", -.21, 0, -.02), saku=1.)), (_h2 - .34, dict(h=_zh)), (_h2 - .22, dict(h=V(.2, HZ - .15, -1.2), lean=.15, l=("w", .1, 0, -1.9))), (_h2 - .10, dict(h=V(.45, HZ + .02, -2.55), lean=-.1, yaw=pi - .1, r=("l", -.17, -.40, .45, .6), l=("w", .30, 0, -2.6))),
            (_h2, dict(h=V(.55, HZ + .06, -3.05), lean=-.38, r=("w", *(K2 + V(-.05, .0, .42))))), (_h2 + .12, dict(h=V(.55, HZ + .05, -3.05), lean=-.34)), (_h2 + .36, dict(h=V(.45, HZ - .04, -2.9), lean=.04, r=("w", .62, 0, -2.75))), (_h2 + .6, dict(h=V(.45, HZ, -2.8), lean=0.)), (_h2 + 3, dict(h=V(.45, HZ, -2.8))))
LAMBAT["ingat"] = [(D2 - .1, 1), *_henti(_h2, .30, .08), (RW3[0] - .012, 1)]
for _i, _a in enumerate(RW3):                                                  # tiap "Rewind!": kembali ke sebelum kena, lalu kena lagi
    _b = (RW3 + [F0 + .02])[_i + 1]
    _kini = waktu("ingat", _a - .012)
    _tabel.cache_clear()
    _lari = (_h2 + .24 - (_h2 - .20)) / (_b - _a - .33)
    LAMBAT["ingat"] += [*balik(_a, _a + .28, _kini - (_h2 - .20)), (_a + .32, _lari), (_b - .03, _lari)]


def ingat(m, T):
    """Again? / You... remember? / Forty-one times. / Impossible! / You duck left. / I do not!"""
    tv = TV[0] if not HL.merekam() else T
    c = T - D2
    seting(m, T)
    w = putar_waktu(TV[0])
    Z = {n: bicara(T, *U[n][:2]) for n in ("again", "forty-one times", "you duck left")}
    v = max(Z.values())
    t4 = mulai("forty-one times")
    hit = ease(t4 - .12, t4 + .14, T) * (1 - ease(t4 + 1.05, t4 + 1.35, T))                    # empat jari dan satu jari
    tl = ease(mulai("you duck left") - .05, mulai("you duck left") + .25, T) * (1 - ease(22.3, 22.6, T))
    lelah = denyut(16.75, 17.55, T)
    if T < _h2 - .34:
        sk = 1 - hit
        ka = None if sk > .995 else tuple(lerp(V(-.48, 2.12, .72), V(-.30, 1.63, .15), sk) + V(-.25 * sin(pi * sk), 0, .1 * sin(pi * sk)))
        ki = None if sk > .995 else tuple(lerp(V(.48, 2.12, .72), V(.30, 1.63, .15), sk) + V(.25 * sin(pi * sk), 0, .1 * sin(pi * sk)))
        zems(m, T, Z0, pi, id="zq", ka=ka, ki=ki, jari=((1, 1, 1, 1, 0) if hit > .3 else None, "tunjuk" if hit > .3 else None), arah=(V(-.05, 1, .15), V(.05, 1, .15)) if hit > .3 else (None, None), telapak=(V(0, -.1, 1), V(0, -.1, 1)) if hit > .3 else (None, None),
             nod=.16 * lelah - .04, bob=-.05 * lelah, turn=-.30 * tl, bank=.05 * tl, rasa=dict(buka=.55 * v, mata=.74 - .22 * lelah, alis=-.35 + .25 * tl, lirik=(-.45 * tl, .22 - .2 * lelah)))
    else:
        zems_g(m, T, GZ2, "zr", rasa=dict(BIASA, mata=.64))
    if c < 2.88:
        sapa(m, T, c, D2, "ri")
    elif T < T_BK - .3:
        b = max(bicara(T, *U[n][:2]) for n in ("you", "remember", "impossible", "i do not"))
        kg = ease(17.35, 17.6, T)
        mr = ease(20.4, 20.55, T)
        mundur = ease(18.35, 18.8, T) * (1 - ease(20.3, 20.6, T))
        raja(m, T, RT + V(0, 0, .0 - .25 * mundur), 0, id="rq", ka=(-.90, 1.66, .46), D=(-.16, 1, .14), ki=tuple(lerp(lerp(V(.16, 1.98, 1.14), V(.42, 2.28, .66), kg), V(.95, 2.2, .7), mr)), jari=(None, "kertas" if T > 17.45 else "tunjuk"), arah=(None, V(0, -.06, 1) if T < 17.45 else None), telapak=(None, V(0, -1, 0) if T < 17.45 else None),
             lean=.17 * (1 - kg) - .14 * kg * (1 - mr) + .12 * mr, nod=-.08 * kg + .05 * mr, turn=.25 * sin(16 * T) * denyut(20.45, 21.05, T), rasa=dict(buka=max(b, .22 * kg * (1 - mr)), mata=1.05 + .42 * kg * (1 - .6 * mr), sedih=.75 * kg * (1 - mr), marah=.55 * (1 - kg) + .95 * mr, alis=.6 * kg * (1 - mr), senyum=.5 * (1 - kg) - .2, lirik=(0, 0)))
    else:
        b = max(bicara(T, *U["i do not"][:2]), *(bicara(tv, *U[f"rewind #{j}"][:2]) for j in (2, 3, 4)))
        k = ease(_h2 - .01, _h2 + .02, T)
        raja_g(m, T, GR2, "rr", kembang=.8 * k * (1 - ease(_h2 + .4, _h2 + .6, T)), jari=(None, "kertas"), rasa=dict(buka=max(b, .5 * k), marah=.95 * (1 - k), mata=1 + .4 * k, sedih=.7 * k, senyum=-.2))
    if w > .05:
        h = GR2(T)[0] if T > T_BK - .3 else SAPA(c)[0]
        cincin_waktu(m, h + V(0, .7, 0), align_z(np.asarray(m.eye, float) - h), 2.9, -9 * TV[0], w, .06)
    debu(m, RT + V(.45, 0, -4.6), T - _h2 - .40, 2.6, 12, .9, .5)


for _i in range(2, 16):
    globals()[f"ingat{_i}"] = ingat


@di_efek
def e_ingat(T, eye):
    k = K2 + V(0, .05, .35)
    return X.pukulan(k, T - _h2, 1.6, X.ES_, None, 32, benih=8, kilat=.3, laju=1.5) + X.cincin_suar(k, T - _h2, 3.6, X.ES_, .26, .05) + X.dinding_kejut(RT, T - D2, X.EMAS_, 5.0, 1.0, .4)


def _sama(nama, geser):
    """Tiga susunan kamera sapaan yang dipakai persis sama di kedua putaran."""
    return lambda t: t + geser


def _bidik_sapa(a, b, D_):
    return [bidik(a, [(D_ - .28 if D_ == D2 else D_ - .05, (1.5, .55, .9), (0, 4.6, -6.6), 62, 7), (D_ + .10, (1.3, .6, -.2), (0, 2.4, -5.6), 58, 3), (D_ + .55, (1.1, .9, -.9), (0, 3.2, -5.6), 54, 0), (D_ + 1.16, (.9, 1.1, -1.1), (0, 3.25, -5.6), 52, -1)], "siang", (0, 0, -5), 24, .10),
            bidik(b, [(D_ + 1.12, (-2.55, 3.1, 2.3), (.45, 2.9, -5.4), 48, -4), (D_ + 2.0, (-2.4, 3.05, 1.9), (.42, 2.95, -5.4), 46, -1), (D_ + 2.9, (-2.3, 3.0, 1.6), (.40, 3.0, -5.4), 44, 1)], "siang", (0, 0, -4), 24, .14)]


_BV = T_BALIK1B
BIDIKAN_CERITA = [
    seam("awal", 0.0),
    bidik("awal2", [(1.55, (-2.3, 2.2, -1.9), (-.3, 7.9, -5.4), 60, -8), (2.2, (-2.0, 2.3, -1.3), (-.1, 7.2, -4.8), 56, -3), (2.72, (-1.7, 2.5, -.9), (0, 6.6, -4.3), 54, 2)], "siang", (0, 0, -3), 26, .10),
    bidik("awal3", [(2.68, (9.6, 1.7, .6), (-.05, 3.35, -1.6), 52, 5), (T_KALAH - .06, (8.8, 1.7, .4), (-.05, 3.35, -1.6), 51, 2), *_hentak(T_KALAH, (8.7, 1.7, .4), (-.05, 3.35, -1.6), 49, 2, (9.2, 1.1, .9), (-.05, 3.6, -2.0), 60, -5), (T_KALAH + .30, (9.4, 1.0, 1.0), (0, 4.6, -3.4), 64, -6)], "siang", (0, 0, -2), 26, .07),
    bidik("awal4", [(T_KALAH + .28, (-3.2, 15.5, -4.5), (0, 17.5, -19), 60, -8), (T_KALAH + .55, (-2.6, 16.5, -5.4), (0, 20.0, -19.5), 60, 3), (T_BALIK0 + .30, (-2.2, 17.0, -6.0), (0, 20.4, -19.5), 56, 1)], "siang", (0, 0, -18), 34, .09),
    bidik("awal5", [(T_BALIK0 + .28, (3.6, 1.0, 6.4), (.1, 6.6, -6), 62, 7), (T_BALIK0 + 1.3, (2.6, 1.0, 6.8), (.1, 9.4, -12), 64, 2), (T_BALIK0B + .06, (1.8, 1.0, 7.0), (.1, 10.6, -16), 64, -2), (T_JATUH[0] - .02, (1.7, 1.0, 7.0), (.1, 10.6, -16), 63, -2)], "siang", (0, 0, -6), 34, .10),
    bidik("lupa", [(T_JATUH[0] - .03, (-3.2, 1.5, 11.3), (-4.25, 1.35, 7.7), 46, 4), (T_JATUH[1], (-3.3, 1.3, 11.0), (-4.25, 1.15, 7.8), 45, 1), (T_JATUH[2] - .0, (-3.5, 1.4, 10.9), (-4.25, 1.3, 7.7), 45, -1), (T_JATUH[2] + .46, (-3.5, 1.2, 11.0), (-4.25, 1.0, 7.9), 44, -2)], "siang", (-4, 0, 7), 20, .16),
    bidik("ingat_", [(T_JATUH[2] + .44, (.9, 2.45, 4.6), (.02, 2.68, 0), 38, 4), (T_JATUH[2] + .75, (.7, 2.5, 4.2), (.02, 2.70, 0), 36, 1), (D1 - .04, (.55, 2.55, 3.9), (.02, 2.72, 0), 35, -1)], "siang", (0, 0, 0), 20, .16),
    *_bidik_sapa("temu", "temu2", D1),
    bidik("temu3", [(D1 + 2.86, (.7, 2.5, -4.3), (0, 2.72, 0), 38, 3), (T_HI - .36, (.5, 2.55, -3.9), (0, 2.72, 0), 36, 0), (T_HI - .28, (.5, 2.55, -3.9), (0, 2.68, -.1), 37, 0)], "siang_", (0, 0, 0), 20, .16),
    bidik("temu4", [(T_HI - .32, (-8.2, 1.7, -2.4), (0, 2.4, -3.2), 56, -6), *_hentak(T_HI, (-8.0, 1.7, -3.6), (0, 2.5, -4.2), 52, -2, (-8.6, 1.1, -3.2), (0, 3.0, -4.8), 63, 5), (T_HI + .17, (-8.7, 1.0, -3.0), (0, 4.5, -6.5), 66, 6)], "siang", (0, 0, -4), 24, .06),
    bidik("temu5", [(T_HI + .15, (2.6, 14.6, -6.6), (0, 17.0, -19), 62, 8), *_hentak(T_TEMPEL, (2.2, 16.4, -8.2), (0, 19.6, -19.5), 54, 3, (2.8, 16.0, -6.4), (0, 20.2, -19.5), 62, -4), (12.62, (1.6, 17.8, -9.6), (0, 20.6, -19.5), 46, -1), (T_BALIK1 + .02, (1.2, 18.6, -11.0), (0, 21.0, -19.5), 42, 1), (T_BALIK1 + .14, (1.2, 18.0, -10.0), (0, 20.6, -19.5), 46, 1)], "siang", (0, 0, -18), 34, .08),
    bidik("temu6", [(T_BALIK1 + .12, (4.6, 1.2, 3.6), (0, 7.4, -9.5), 66, 6), (.5 * (T_BALIK1 + _BV), (4.0, 1.1, 3.8), (0, 4.8, -6.5), 62, 0), (_BV - .25, (3.2, 1.0, 3.2), (0, 4.6, -6.5), 62, -4)], "siang", (0, 0, -5), 30, .08),
    *_bidik_sapa("ingat", "ingat2", D2),
    bidik("ingat3", [(D2 + 2.86, (-.8, 2.4, -4.4), (0, 2.66, 0), 38, -4), (17.2, (-.6, 2.5, -4.0), (0, 2.66, 0), 36, -1), (17.70, (-.5, 2.5, -3.8), (0, 2.68, 0), 35, 0)], "siang_", (0, 0, 0), 18, .16),
    bidik("ingat4", [(17.66, (.9, 2.9, -.9), (.05, 3.35, -5.6), 46, 4), (18.3, (.6, 3.1, -1.7), (.05, 3.5, -5.7), 42, 0), (19.06, (.4, 3.3, -2.6), (.03, 3.6, -5.8), 40, -3)], "siang", (0, 0, -5), 20, .14),
    bidik("ingat5", [(19.02, (1.3, 2.1, -4.6), (0, 2.45, 0), 44, 5), (19.7, (1.0, 2.2, -4.4), (0, 2.5, 0), 42, 1), (20.36, (.8, 2.3, -4.2), (0, 2.52, 0), 41, -1)], "siang_", (0, 0, 0), 20, .16),
    bidik("ingat6", [(20.32, (-1.3, 1.7, -1.2), (0, 3.3, -5.6), 54, -7), (20.7, (-1.1, 1.8, -1.6), (0, 3.4, -5.6), 52, -2), (21.16, (-.9, 1.9, -1.9), (0, 3.4, -5.6), 50, 1)], "siang", (0, 0, -5), 20, .12),
    bidik("ingat7", [(21.12, (.6, 2.55, -3.9), (0, 2.72, 0), 37, 3), (21.7, (.3, 2.6, -3.7), (0, 2.72, 0), 35, 0), (22.36, (.1, 2.6, -3.5), (0, 2.72, 0), 34, -2)], "siang_", (0, 0, 0), 18, .16),
    bidik("ingat8", [(22.32, (1.2, 2.9, -1.0), (.05, 3.25, -5.6), 48, 5), (22.7, (1.0, 2.9, -1.2), (.05, 3.3, -5.6), 46, 1), (23.06, (.9, 2.9, -1.3), (.05, 3.25, -5.6), 46, 0)], "siang", (0, 0, -5), 20, .12),
    bidik("ingat9", [(23.02, (8.6, 1.6, -1.6), (.4, 2.2, -3.4), 54, 5), *_hentak(_h2, (7.8, 1.6, -2.6), (.6, 2.1, -3.9), 51, 2, (8.4, 1.1, -2.2), (.5, 2.3, -4.4), 61, -5), (RW3[0] + .02, (8.2, 1.0, -2.6), (.5, 1.8, -5.2), 57, -3)], "siang", (0, 0, -4), 22, .06),
    bidik("ingat10", [(RW3[0], (-1.5, 1.2, -1.0), (.6, 2.0, -6.2), 58, -8), (RW3[0] + .32, (-1.3, 1.6, -1.2), (.5, 2.5, -5.4), 54, -2), (RW3[1] + .02, (-1.6, 1.0, -.6), (.6, 2.0, -6.0), 62, 5)], "siang", (0, 0, -5), 22, .06),
    bidik("ingat11", [(RW3[1], (4.2, 5.4, -3.4), (.4, 1.6, -5.4), 54, 8), (RW3[1] + .32, (3.6, 4.8, -2.4), (.4, 2.0, -4.6), 52, 0), (RW3[2] + .02, (4.2, 5.6, -2.8), (.4, 1.4, -5.6), 60, -6)], "siang", (0, 0, -5), 22, .06),
    bidik("ingat12", [(RW3[2], (-4.6, .6, .6), (.3, 2.3, -5.0), 56, -9), (RW3[2] + .30, (-4.0, .8, -.2), (.5, 2.5, -4.8), 52, 0), (F0 - .02, (-4.3, .6, -1.2), (.6, 2.1, -5.1), 62, 8)], "siang", (0, 0, -4), 24, .06),
    Shot("awal9", max(0.0, T_SEDOT), seam("x", LAMA).keys, light="siang", shadow=((0., 0., -3.), 30), sd=.18),
]
