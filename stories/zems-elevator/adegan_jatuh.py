# ############################################################ sesudah aksi 1: pintu tertutup, musik lift lagi, lalu kabelnya putus
def sedih(m, T):
    b = bicara(T, *U["nobody ever shares my elevator"][:2])
    z = bicara(T, *U["i wonder why"][:2])
    seting(m, T)
    g0 = (.10 * exp(-5 * max(0, T - T_PUTUS)) * sin(55 * T) - .30 * ease(T_PUTUS + .02, T_PUTUS + .12, T)) * (T > T_PUTUS)
    k = T > T_PUTUS
    lift(m, V(0, g0, 0), nomor="99" if not k or int(18 * T) % 2 else "88", papan=1 if k else 0, tanpa=("depan", "pintu_depan") if m_shot(m) != "putus_" else ())
    nf = .035 * sin(7.5 * T) * (1 - ease(T_SEDIH - .2, T_SEDIH + .3, T))       # masih terengah-engah
    sd = ease(T_SEDIH - .2, T_SEDIH + .3, T) * (1 - ease(T_PUTUS, T_PUTUS + .08, T))
    hr = ease(mulai("i wonder why") - .30, mulai("i wonder why") - .05, T) * (1 - ease(T_PUTUS, T_PUTUS + .1, T))
    kg = ease(T_PUTUS, T_PUTUS + .10, T)
    zems(m, T, ZP + V(0, g0, 0), .10, "sdz", turn=.10 * hr, nod=-.10 * kg, rasa=dict(buka=.7 * z, mata=.76 + .30 * kg, marah=.1 * (1 - kg), alis=-.25 * (1 - kg) + .5 * kg, lirik=(.75 * hr, .35 * hr + .7 * kg), senyum=.10 * hr - .2 * kg))
    vorg(m, T, VP + V(0, g0, 0), -.06, "sdv", bob=nf - .06 * sd, nod=.10 + .26 * sd - .42 * kg, turn=-.18 * sd, rasa=dict(buka=.85 * b, mata=.90 + .45 * kg, marah=.1 * (1 - sd), alis=.35 * sd + .8 * kg, sedih=.85 * sd + .2 * kg, senyum=-.35 * sd - .4 * kg, lirik=(-.15 * sd, -.35 * sd + .9 * kg)))


sedih2 = sedih3 = sedih


def putus_(m, T):
    """Di atas lift: serat kabel terurai lalu putus."""
    seting(m, T)
    lorong_geser(m, -2.0, 3, 2)
    t = T - T_PUTUS
    if HL.merekam():
        return
    o = V(0, -.5 - 5.5 * max(0, t) ** 2, 0)
    atap_luar(m, o)
    a = o + V(0, LT + .9, 0)
    y = LT + 3.1
    if t < 0:
        for j in range(5):                                                     # lima serat; terurai satu per satu
            b = 2 * pi * j / 5
            r = .10 + .26 * ease(-.38 + .05 * j, -.02, t) * (j % 2)
            p = [V(r * sin(b + 2.5 * u) * sin(pi * u) + .10 * sin(b), lerp(a[1], a[1] + 14, u), r * cos(b + 2.5 * u) * sin(pi * u) + .10 * cos(b)) for u in np.linspace(0, 1, 21)]
            juntai(m, p, .085 * np.ones(21), CAT, 82, .03, 1, 7)
    else:
        for s, (q0, q1) in ((1, (a, V(0, y, 0) + o * V(0, 1, 0))), (-1, (V(0, 24, 0), V(0, y + 1.5 + 9 * t, 0)))):
            p = [lerp(q0, q1, u) + V(.9 * sin(9 * u + 20 * t) * u * u, 0, .7 * cos(7 * u + 17 * t) * u * u) for u in np.linspace(0, 1, 17)]
            juntai(m, p, .20 * np.ones(17), CAT, 82, .04, 1, 9)


@di_efek
def e_putus_(T, eye):
    c = V(0, LT + 3.0, 0)
    return X.pukulan(c, T - T_PUTUS, .9, X.API_, None, 30, benih=3, kilat=.5) + X.garis_laju(c, c + V(0, -6, 2), T - T_PUTUS, X.API_, 1.2, 20, .3, 2)


def atap_luar(m, o, R=eye3, lubang=0.0, tanpa=()):
    """Lift dari luar: kotak berrusuk, roda rel, kait kabel, dan pintu darurat di atap. lubang 0..1 = pintu darurat terbuka."""
    if HL.merekam():
        return
    w = lambda *q: o + R @ V(*q)
    for s, (sx, sz, px, pz) in enumerate(((.16, 2 * LZ + .3, 1, 0), (.16, 2 * LZ + .3, -1, 0), (2 * LX + .3, .16, 0, 1), (2 * LX + .3, .16, 0, -1))):
        kotak(m, w(px * (LX + .22), LT / 2, pz * (LZ + .22)), (sx, LT, sz), CAT, DIND, R, .05)
        for y in (.2, 2.3, 4.6, LT - .1):
            kotak(m, w(px * (LX + .32), y, pz * (LZ + .32)), (sx + .06, .30, sz + .06), CAT, KUN, R, .04)
    for d in (-1, 1):
        kotak(m, w(0, 3.2, d * (LZ + .36)), (3.6, 6.0, .08), CAT, 73, R, .04)
        kotak(m, w(0, 3.2, d * (LZ + .42)), (.06, 6.0, .06), CAT, 13, R, 0)
        for e in (-1, 1):
            for y in (.6, LT - .6):
                m.ball(w(d * (LX + .75), y, e * 1.1), .32, CAT, 82, n=13, m=9)
                m.rod(w(d * (LX + .3), y, e * 1.1), w(d * (LX + .75), y, e * 1.1), .10, CAT, 83, 9)
    kotak(m, w(0, -.10, 0), (2 * LX + .7, .30, 2 * LZ + .7), CAT, 72, R, .05)
    kotak(m, w(0, LT + .12, 0), (2 * LX + .7, .30, 2 * LZ + .7), CAT, 94, R, .05)
    for z in (-1.3, 1.3):
        kotak(m, w(0, LT + .36, z), (2 * LX + .5, .24, .34), CAT, KUN, R, .04)
    kotak(m, w(1.15, LT + .30, 0), (1.5, .10, 1.5), CAT, 13, R, .04)           # lubang darurat dan tutupnya
    tp = tilt(0) @ roll(-2.1 * lubang)
    kotak(m, w(1.15, LT + .34, 0) + R @ (V(.78, 0, 0) + tp @ V(-.78, .05, 0)), (1.56, .12, 1.56), CAT, 63, R @ tp, .04)
    if "kait" not in tanpa:
        kotak(m, w(-.55, LT + .55, 0), (.9, .5, .9), CAT, 83, R, .05)
        putar(m, w(-.55, LT + .80, 0), [.12, .30, .30, .14], [0, .03, .35, .40], CAT, KUN, R, garis=.03, n=15)


# ------------------------------------------------------------ "The cable!" dan terbang melayang
JT0 = T_MELAYANG - .25                                                         # mulai melayang


def melayang(m, T):
    """Lift jatuh bebas: semua yang di dalamnya melayang. Vorg panik, Zems tenang."""
    b = bicara(T, *U["the cable"][:2])
    z = bicara(T, *U["hold on"][:2])
    gt = .035 * sin(61 * T)
    R = roll(.05 * sin(3.1 * T))
    seting(m, T)
    n = str(int(np.clip(99 - 30 * (T - T_KABEL), 10, 99)))
    lift(m, V(gt, 0, 0), nomor=n, papan=1, tanpa=("depan",), R=R)
    u = ease(T_KABEL + .15, T_MELAYANG + .45, T)
    br = ease(G0 - .30, G0 - .04, T)
    if not HL.merekam():                                                       # garis lampu lorong melintas di celah pintu
        pass
    zo = ZP + V(-.02, .55 * u + .05 * sin(2.6 * T), .0)
    kk = [(zo + V(-.17 - .04 * u, -.02, -.20 * u), None, rot(.1) @ tilt(.45 * u)), (zo + V(.17 + .03 * u, .10 * u, .15 * u), None, rot(.1) @ tilt(.25 * u))]
    zems(m, T, zo, .10, "mlz", feet=kk, angin=1.6 * u, turn=.25 * ease(T_TAHAN, T_TAHAN + .2, T) * (1 - br), nod=.04, daya=meledak(T, G0 - .10) if T > G0 - .12 else 0.0, rasa=dict(buka=.7 * z, mata=.74, marah=.15 + .3 * br, alis=-.25, lirik=(.5 * ease(T_TAHAN, T_TAHAN + .2, T) * (1 - br), 0), senyum=.12 * ease(mulai("hold on"), mulai("hold on") + .3, T)))
    if u < .02:
        vorg(m, T, VP, -.06, "mlv", nod=-.45, ka=(-.95, 2.1, .6), ki=(.95, 2.1, .6), jari=("kertas", "kertas"), rasa=dict(buka=1.15 * b, mata=1.4, marah=0, alis=.95, sedih=.2, senyum=-.5, lirik=(-.1, .9)))
    else:                                                                      # Vorg berputar pelan, tangan kaki mendayung
        s = 2.35 * ease(T_KABEL + .15, T_TAHAN + .5, T)
        h = V(.62, 1.36 * SV + 1.05 * u + .08 * sin(3 * T), -.25)
        Rv = roll(-.95 * s * .5) @ rot(-.10 + .25 * s) @ tilt(-.28 * u)
        a = sin(15 * T)
        badan_bebas(m, T, "vorg", h, Rv, [(h + Rv @ (SV * V(-.34, -1.02, .30 + .30 * a)), .2), (h + Rv @ (SV * V(.34, -1.02, .30 - .30 * a)), .2)], "mlw", dict(buka=max(1.15 * b, .75 * (T > T_MELAYANG)), mata=1.45, marah=0, alis=.95, sedih=.3, senyum=-.5, lirik=(-.3, .3)), ka=(-1.0, 1.9 + .45 * a, .55), ki=(1.0, 1.9 - .45 * a, .55), jari=("kertas", "kertas"))


melayang2 = melayang3 = melayang


@di_efek
def e_melayang(T, eye):
    t = T - (G0 - .10)
    c = ZP + V(0, 2.4, .2)
    return (X.suar_diam(c, 1.6, X.ES_, .16) + X.cincin_suar(c, t, 7, X.ES_, .4, .05)) if t > 0 else []


BIDIKAN_JATUH = [
    bidik("sedih", [(F1 + .35, (-.50, 2.3, 6.9), (-.30, 3.34, 0), 62, 0), (T_SEDIH, (-.48, 2.35, 6.6), (-.30, 3.38, 0), 61, 0)], "dalam"),
    bidik("sedih2", [(T_SEDIH, (.35, 3.7, 4.3), (.66, 4.24, 0), 51, 3), (T_HERAN, (.40, 3.8, 3.8), (.66, 4.30, 0), 49, 1)], "dalam"),
    bidik("sedih3", [(T_HERAN, (-1.62, 2.45, 3.9), (-1.28, 2.76, .7), 47, -2), (T_PUTUS - .26, (-1.56, 2.5, 3.6), (-1.28, 2.78, .7), 46, -1)], "dalam"),
    bidik("putus_", [(T_PUTUS - .26, (2.0, LT + 1.4, 3.6), (-.1, LT + 2.9, 0), 58, 5), (T_KABEL, (2.1, LT + 1.0, 3.7), (-.1, LT + 2.6, 0), 60, 2)], "samping1"),
    bidik("melayang", [(T_KABEL, (.30, 3.5, 4.4), (.62, 4.35, 0), 56, -5), (T_MELAYANG, (.10, 3.2, 5.0), (.40, 4.2, 0), 60, -2)], "dalam"),
    bidik("melayang2", [(T_MELAYANG, (-.60, 2.3, 6.9), (-.28, 3.55, 0), 62, 5), (T_TAHAN, (-.55, 2.5, 6.5), (-.28, 3.65, 0), 62, -4)], "dalam"),
    bidik("melayang3", [(T_TAHAN, (-1.72, 2.9, 3.9), (-1.30, 3.28, .7), 48, -4), (G0, (-1.62, 3.0, 3.3), (-1.34, 3.32, .7), 46, 2)], "dalam"),
]
