# ############################################################ "Now?"
def berdua(m, T, n, za=None, zr=None, ga=None, gr=None, go=None, gy=pi, zo=ZA, zy=0.0, redup=0.0, kapak_=True):
    seting(m, T, redup=redup)
    bangunan(m, n, T)
    NYALA[0], ISI_JAM[0] = 0.0, isi_menit(T)
    zems(m, T, zo, zy, n + "z", rasa=zr, **(za or {}))
    gorr(m, T, GD if go is None else go, gy, n + "g", rasa=gr, **dict(dict(D=(-.42, 1, .10), ka=(-.95, 1.72, .55), tebas=(1, 0, .2), ki=(.98, 1.35, .25), kapak_=kapak_), **(ga or {})))


def kini(m, T):
    b = bicara(T, *U["now"][:2])
    u = ease(T_KINI + .05, T_KINI + .25, T)
    berdua(m, T, "kn", dict(nod=-.22, turn=.0), dict(buka=.6 * b, mata=1.0 + .12 * u, marah=.25 * (1 - u), alis=.15 + .5 * u, senyum=-.25, lirik=(.05 * sin(9 * T), .30)))


# ############################################################ "Draw your sword!"
T_HENTAK = mulai("draw your sword") + .52


def tantang(m, T):
    b = bicara(T, *U["draw your sword"][:2])
    a = ease(T_TANTANG, T_TANTANG + .24, T)
    h = ease(T_HENTAK - .10, T_HENTAK, T)
    naik = a * (1 - h)
    lk = .09 * hantam(T - T_HENTAK, .55)
    berdua(m, T, "tt", dict(nod=-.20), dict(mata=1.15, marah=0, alis=.35, lirik=(0, .35), senyum=-.2), zo=ZA + V(0, 1.6 * lk, 0),
           ga=dict(D=(-.22, 1, .18), ka=(-.90, 1.62 + .62 * naik, .72), lean=.10 + .12 * h, ki=tuple(lerp(V(.98, 1.35, .25), V(.45, 2.15, 1.05), ease(T_HENTAK + .08, T_HENTAK + .30, T))), jari=(None, "tunjuk"), arah=(None, V(-.25, -.12, 1)), telapak=(None, V(-.4, -1, 0))), gr=dict(buka=1.1 * b, marah=1.0, mata=1.1, senyum=.2))
    debu(m, GD + V(1.6, .1, -1.4), T - T_HENTAK, 2.0, 9, .7, .5)


tantang2 = tantang


@di_efek
def e_tantang(T, eye):
    return X.cincin_suar(GD + V(1.75, .15, -1.4), T - T_HENTAK, 5, X.EMAS_, .35, .06, V(0, 1, 0)) + X.pukulan(GD + V(1.75, .25, -1.4), T - T_HENTAK, .4, X.EMAS_, .0, 14, kilat=.4)


# ############################################################ pedangnya terlalu berat
TR0, TR1 = T_RAIH + .02, T_RAIH + .36
TT1, TT2 = T_RAIH + .44, T_RAIH + 1.02                                         # menarik sekuat tenaga


def raih(m, T):
    r_ = ease(TR0, TR1, T) * (1 - ease(TT2 + .10, TT2 + .38, T))
    k = ease(TT1, TT1 + .14, T) * (1 - ease(TT2, TT2 + .06, T))
    g_ = k * sin(64 * T)
    c = .019 * k * (.6 + .4 * sin(23 * T))
    bl = ease(TT2 + .10, TT2 + .30, T)
    berdua(m, T, "rh", dict(ka="gagang" if r_ > .01 else None, raih=r_, cabut=c, bank=-.10 * k + .018 * g_, lean=-.10 * k, bob=-.06 * k + .012 * g_, nod=.10 * k, turn=.25 * k - .35 * bl),
           dict(mata=.80 + .48 * k, marah=.25 + .7 * k, senyum=-.9 * k, alis=.2 * bl, lirik=(-.75 * k + .8 * bl, .0)), gr=dict(marah=.7))


raih2 = raih


@di_efek
def e_raih(T, eye):
    return []


# ############################################################ "You're not worth it."
def batal(m, T):
    b = bicara(T, *U["you're not worth it"][:2])
    u = ease(T_BATAL, T_BATAL + .30, T)
    berdua(m, T, "bt", dict(turn=.30 * u, nod=-.06, bank=.04 * u), dict(buka=.55 * b, mata=.66, marah=.35, alis=-.35, senyum=.05, lirik=(.35 * u, .1)))


# ############################################################ "What?!"
def apa(m, T):
    b = bicara(T, *U["what"][:2])
    u = ease(mulai("what") - .08, mulai("what") + .06, T)
    berdua(m, T, "ap", gr=dict(buka=1.25 * b, mata=1.05 + .35 * u, marah=.3, alis=.6 * u, sedih=.3 * u, senyum=-.3), ga=dict(nod=.16 - .22 * u, lean=.12 - .16 * u, D=(-.45, 1, .1)))


# ############################################################ sesudah aksi pertama: Gorr bangkit dari reruntuhan aula, Zems tidak menoleh
GR = V(.6, .55, -9.4)                                                          # Gorr di reruntuhan
ZB = V(0, 0, 0)


def lirik(m, T):
    b = bicara(T, *U["he didn't even look"][:2])
    u = ease(T_LIRIK - .1, T_LIRIK + .35, T)
    berdua(m, T, "lr", dict(nod=.10), dict(mata=.72), go=GR + V(0, -1.9 * (1 - u), 0), gy=.0,
           ga=dict(D=(-.50, .9, .25), ki=(1.02, 1.5 + .25 * b, .65), jari=(None, "kertas"), arah=(None, V(.3, .2, 1)), telapak=(None, V(0, 1, -.2)), bank=.05), gr=dict(buka=1.05 * b, mata=1.3, marah=0, alis=.7, sedih=.4, senyum=-.4))
    if not HL.merekam():                                                       # genting di atas tudungnya
        pass
    serpihan(m, T - T_LIRIK - .02, GR + V(0, 1.2, .5), 20, 5, .40, 6, (0, 4, 3), 14)


@di_efek
def e_lirik(T, eye):
    return X.debu_(GR + V(0, .3, 1.0), T - T_LIRIK, 2.4, T, 3, WARNA_DEBU, 18)


# ############################################################ "You're slow."
def lutut(T, kuat=1.0):
    """Lutut gemetar: pinggul bergetar kecil."""
    return dict(bob=-.035 * kuat + .016 * kuat * sin(58 * T), bank=.016 * kuat * sin(47 * T))


def lamban(m, T):
    b = bicara(T, *U["you're slow"][:2])
    berdua(m, T, "lb", dict(turn=.14, nod=-.05, **lutut(T, .6)), dict(buka=.5 * b, mata=.64, marah=.3, alis=-.35, lirik=(.55, .05), senyum=.10), go=V(.4, 0, -8.0 + 1.2 * ease(T_LAMBAN, T_CURIGA, T)), gy=0.0, gr=dict(marah=.2, alis=.5, mata=1.15))


# ############################################################ "Wait. Are you shaking?"
GS = V(1.5, 0, -4.55)
YGS = float(np.arctan2(-GS[0], -GS[2]))


def curiga(m, T):
    b = bicara(T, *U["wait are you shaking"][:2])
    u = ease(T_CURIGA, T_CURIGA + .45, T)
    berdua(m, T, "cr", dict(turn=.0, nod=.0, **lutut(T, 1.3)), dict(mata=1.02, marah=.0, alis=.35, senyum=-.25, lirik=(-.15, .1)), go=GS, gy=YGS,
           ga=dict(lean=.42 * u, bob=-.25 * u, nod=.25, D=(-.62, .95, -.15), ka=(-.98, 1.55, .25), ki=(.72, 1.05, .75)), gr=dict(buka=.9 * b, mata=.80, marah=.55, alis=-.3, senyum=-.15, lirik=(0, -.6)))


def gemetar(m, T):
    """Dekat ke lutut Zems yang beradu."""
    curiga(m, T)


# ############################################################ "I'm cold."
def dingin(m, T):
    b = bicara(T, *U["i'm cold"][:2])
    u = ease(T_DINGIN - .05, T_DINGIN + .22, T)
    g_ = .018 * sin(52 * T)
    berdua(m, T, "dn", dict(ka=tuple(lerp(V(-.50, 1.7, .5), V(.10, 1.92, .58), u) + V(g_, 0, 0)), ki=tuple(lerp(V(.50, 1.7, .5), V(-.08, 1.78, .66), u) - V(g_, 0, 0)), jari=("kertas", "kertas"), arah=(V(1, .25, .1), V(-1, .3, .1)), telapak=(V(0, .1, -1), V(0, .1, -1)), turn=.12, **lutut(T, 1.2)), dict(buka=.5 * b, mata=.95, marah=0, alis=.1, senyum=-.15, lirik=(.75, .0)), go=GS, gy=YGS,
           ga=dict(lean=.40, bob=-.25, nod=.10, D=(-.62, .95, -.15), ka=(-.98, 1.55, .25), ki=(.72, 1.05, .75)), gr=dict(mata=.72, marah=.75, senyum=-.2, lirik=(0, -.3)))


# ############################################################ "You have no powers!": kapak terangkat
GK = V(.35, 0, -5.0)                                                           # tempat Gorr mengayun
KA_ANGKAT, D_ANGKAT = V(-.84, 2.75, .34), unit(V(-.26, .88, -.28))


def tahu(m, T):
    b = bicara(T, *U["you have no powers"][:2])
    u = ease(T_TAHU + .02, T_TAHU + .30, T)
    v = ease(mulai("you have no powers") + .75, mulai("you have no powers") + 1.35, T)
    berdua(m, T, "th", dict(turn=-.25 * u, **lutut(T, 1.3)), dict(mata=1.25, marah=0, alis=.65, sedih=.35, senyum=-.5, lirik=(-.5 * u, .15)), go=lerp(GS, GK, v), gy=lerp(YGS, 0, v),
           ga=dict(lean=.25 * (1 - u) - .12 * v, D=lerp(V(-.62, .95, -.15), D_ANGKAT, v), ka=lerp(V(-.98, 1.55, .25), KA_ANGKAT, v), dua=v > .55, jarak=-.80, tebas=(0, .2, 1), ki=tuple(lerp(V(.45, 1.95, 1.05), KA_ANGKAT - .80 * D_ANGKAT, v)), jari=(None, "tunjuk" if v < .4 else "batu"), arah=(None, V(-.1, -.35, 1)), telapak=(None, V(-.4, -1, 0))), gr=dict(buka=1.15 * b, marah=.9, mata=1.15, senyum=.9))


tahu2 = tahu


# ############################################################ ayunan terakhir, gerak lambat; satu jari menahannya: "Time's up."
LAMBAT["ayun"] = [(T_AYUN, 1), (T_AYUN + .12, .30), (T_JARI - .30, .30), (T_JARI - .16, 1), (T_JARI + .0, 1), (T_JARI + .06, .5), (G0, .5)]
TJ = waktu("ayun", T_JARI)
JT = V(-.36, 3.86, -.30)                                                       # ujung jari Zems di atas kepalanya


def _ayun(T):
    """Kapak turun dari belakang sampai matanya menyentuh jari Zems tepat di TJ. Mengembalikan (ka, D, tebas) koordinat Gorr (menghadap +z)."""
    u = float(np.clip((T - TJ + .55) / .55, 0, 1)) ** 2.1
    # sasaran: tepi mata kapak (x=1.62, y=LG) di JT
    D1, t1 = unit(V(-.06, .34, .94)), V(0, -1, .1)
    R1 = kerangka_kapak(D1, t1)
    C1 = (JT + V(0, .06, 0) - GK - R1 @ V(1.62, LG, 0)) / SG
    D = unit(lerp(D_ANGKAT, D1, u) + V(0, .55 * sin(pi * u), 0))
    return lerp(KA_ANGKAT, C1, u) + V(0, .25 * sin(pi * u), 0), D, lerp(V(0, .2, 1), t1, u)


def ayun(m, T):
    nyala = ease(TJ - .06, TJ + .02, T)
    NY = nyala
    seting(m, T, redup=.38 * nyala)
    bangunan(m, "ayun", T)
    NYALA[0], ISI_JAM[0] = .98 * nyala, max(isi_menit(T_JARI - .5) + (1 - isi_menit(T_JARI - .5)) * ease(TJ - .45, TJ - .05, T), nyala)
    ka, D, tb = _ayun(T)
    gt = (.03 * sin(70 * T)) * (T > TJ)
    gorr(m, T, GK, 0.0, "ayg", D=D, tebas=tb, ka=ka + V(0, gt, 0), dua=True, jarak=-.80, lean=.34 * ease(TJ - .4, TJ, T) - .12, rasa=dict(buka=.9 * (1 - nyala) + .25 * nyala, marah=.9 * (1 - nyala), mata=1.1 + .35 * nyala, alis=.8 * nyala, senyum=.8 - 1.3 * nyala, lirik=(0, -.5)))
    r_ = ease(TJ - .22, TJ - .03, T)
    q = JT - V(.02, .34, .02)
    b = bicara(T_v(T), *U["time's up"][:2])
    L = lutut(T, 1.2 * (1 - nyala)) if nyala < 1 else {}
    zems(m, T, ZA, 0.0, "ayz", ka=tuple(lerp(V(-.30, 1.63, .15), q, r_)) if r_ > 0 else None, jari=("tunjuk", None) if r_ > .1 else None, arah=(V(-.02, 1, -.05), None) if r_ > .1 else (None, None), telapak=(V(.2, .0, 1), None) if r_ > .1 else (None, None), nod=.10 * nyala, rasa=dict(buka=.5 * b, mata=1.2 * (1 - nyala) + .66 * nyala, marah=.55 * nyala, alis=.6 * (1 - nyala) - .4 * nyala, sedih=.35 * (1 - nyala), senyum=-.4 * (1 - nyala) + .12 * nyala), **L)


_wv = np.linspace(T_AYUN - .3, G0 + .3, 1500)
_wc = np.array([waktu("ayun", x) for x in _wv])


def T_v(T):
    """Detik cerita adegan ayun -> detik video (untuk mulut)."""
    return float(np.interp(T, _wc, _wv))


ayun2 = ayun3 = ayun


@di_efek
def e_ayun(T, eye):
    c = JT
    return X.pukulan(c, T - TJ, .9, X.ES_, None, 30, benih=2, kilat=.45, laju=1.4) + X.cincin_suar(c, T - TJ, 9, X.ES_, .45, .04) + (X.suar_diam(c, .9 + .1 * sin(40 * T), X.ES_, .45) if T > TJ else [])


_w0 = mulai("wait are you shaking")
BIDIKAN_CERITA = [
    bidik("kini", [(T_KINI, (.55, 2.55, 3.1), (.0, 2.72, 0), 48, 2), (T_TANTANG, (.40, 2.6, 2.6), (.0, 2.74, 0), 47, 1)]),
    bidik("tantang", [(T_TANTANG, (-1.9, 1.0, -2.6), (.35, 4.0, 5.4), 62, -4), (T_HENTAK - .02, (-1.75, 1.0, -2.3), (.35, 4.2, 5.4), 62, -4), (T_HENTAK + .10, (-1.6, .9, -1.9), (.3, 4.2, 5.4), 58, -3), (T_HENTAK + .58, (-1.45, 1.0, -1.5), (.25, 4.4, 5.4), 56, -2)]),
    bidik("tantang2", [(T_HENTAK + .58, (.4, 3.8, 1.2), (.0, 5.35, 5.6), 52, 2), (T_RAIH, (.25, 3.9, 1.7), (.0, 5.4, 5.6), 50, 1)]),
    bidik("raih", [(T_RAIH, (.9, 2.2, 4.7), (-.15, 2.35, 0), 47, 0), (TT1, (.7, 2.3, 4.2), (-.15, 2.42, 0), 46, -2), (T_BATAL, (.45, 2.4, 3.5), (-.10, 2.52, 0), 46, -3)]),
    bidik("batal", [(T_BATAL, (1.5, 2.0, 3.4), (.0, 2.5, 0), 48, 3), (T_APA, (1.15, 2.1, 3.0), (.0, 2.55, 0), 47, 2)]),
    bidik("apa", [(T_APA, (-.5, 5.2, 1.5), (0, 5.55, 5.6), 52, -3), (F0, (-.3, 5.3, 2.3), (0, 5.55, 5.6), 50, -3)]),
    bidik("lirik", [(T_LIRIK, (-1.9, 2.2, 4.3), (.85, 2.95, -3), 50, -2), (T_LAMBAN, (-1.6, 2.3, 3.9), (.90, 3.1, -3), 48, -1)]),
    bidik("lamban", [(T_LAMBAN, (-.55, 2.45, 3.5), (.12, 2.68, 0), 46, 1), (T_CURIGA, (-.45, 2.5, 3.0), (.12, 2.7, 0), 45, 1)]),
    bidik("curiga", [(T_CURIGA, (-2.5, 1.6, 4.7), (.55, 3.05, -1.5), 54, -3), (_w0 + .30, (-2.3, 1.7, 4.4), (.55, 3.0, -1.5), 54, -3)]),
    bidik("gemetar", [(_w0 + .30, (-.5, 1.15, 1.95), (.0, .80, 0), 58, 2), (_w0 + .86, (-.4, 1.1, 1.8), (.0, .82, 0), 56, 2)]),
    bidik("curiga2", [(_w0 + .86, (-1.7, 2.3, 3.9), (.55, 3.25, -1.5), 50, -2), (T_DINGIN, (-1.5, 2.4, 3.5), (.55, 3.25, -1.5), 50, -2)]),
    bidik("dingin", [(T_DINGIN, (-.9, 2.35, 4.1), (.30, 2.85, 0), 50, 1), (T_TAHU, (-.8, 2.4, 3.6), (.30, 2.9, 0), 49, 0)]),
    bidik("tahu", [(T_TAHU, (-2.3, 2.7, 4.2), (.95, 3.9, -4.2), 54, -4), (mulai("you have no powers") + .70, (-2.0, 2.7, 3.8), (.95, 4.0, -4.2), 53, -3)]),
    bidik("tahu2", [(mulai("you have no powers") + .70, (-1.9, 1.5, 5.4), (.1, 4.1, -2), 66, -3), (T_AYUN, (-1.6, 1.4, 5.0), (.1, 4.5, -2), 66, -3)]),
    bidik("ayun", [(T_AYUN, (.2, 1.5, 4.9), (.0, 4.0, -1.4), 68, 2), (T_JARI - .34, (.1, 1.5, 4.4), (.0, 4.0, -1.2), 66, 4)]),
    bidik("ayun2", [(T_JARI - .34, (-.95, 2.5, 3.5), (-.12, 2.78, 0), 50, 0), (T_JARI - .02, (-.9, 2.5, 3.3), (-.15, 2.78, 0), 50, 0), (T_JARI + .10, (-.95, 2.4, 3.9), (-.12, 2.80, 0), 54, -4), (akhir("time's up") - .02, (-.75, 2.5, 3.5), (-.10, 2.74, 0), 52, -4)]),
    bidik("ayun3", [(akhir("time's up") - .02, (-7.2, 2.3, 2.0), (.0, 3.6, -1.5), 60, -5), (G0, (-6.0, 2.2, 1.9), (.0, 3.6, -1.4), 58, -6)]),
]
curiga2 = curiga
