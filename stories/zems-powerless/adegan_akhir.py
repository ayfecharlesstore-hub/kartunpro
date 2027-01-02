# ############################################################ "You were bluffing the whole time?!": Gorr melayang menjauh
def _lay(T):
    return V(0, 34 + 3.0 * sin(.9 * (T - T_LAYANG)), -60 - 30 * (T - T_LAYANG))


def layang(m, T):
    b = bicara(T, *U["you were bluffing the whole time"][:2])
    seting(m, T, celah=CELAH_A, nyala=.2)
    h = _lay(T)
    R = rot(.25 * sin(1.6 * T)) @ roll(.45 * (T - T_LAYANG) - .55) @ tilt(.12)
    gy = .22 * sin(11 * T)
    badan_bebas(m, T, "gorr", h, R, [(h + R @ (SG * V(-.40, -.98 + gy, .50)), -.3), (h + R @ (SG * V(.40, -1.05 - gy, .40)), -.3)], "ly", dict(buka=1.15 * b + .05, mata=1.35, marah=.15, alis=.8, sedih=.2, senyum=-.4), ka=(-.95, 2.1 + gy, .80), ki=(.95, 2.1 - gy, .80), jari=("kertas", "kertas"))
    if not HL.merekam():
        q = np.random.default_rng(3)
        for i in range(12):                                                    # awan melintas
            x, y, z = q.uniform(-1, 1, 3)
            p = V(26 * x + 9 * np.sign(x), 32 + 20 * y, h[2] - 26 + ((70 * z - 46 * T) % 90))
            tabur(m, gumpal(i % 5), p, rot(3 * y), 2.2 + 1.6 * abs(z))


layang2 = layang


@di_efek
def e_layang(T, eye):
    h = _lay(T)
    d = []
    for k in range(6):
        t = (T * 1.7 + k / 6) % 1
        d += X.garis_laju(h + V(0, 0, -16), h + V(0, 0, 20), t * .5, X.BAJA_, 9.0, 16, .32, k)
    return d


# ############################################################ "Pretty much.": kembali tenang di tengah reruntuhan
ZE = V(0, 0, 0)


def santai(m, T):
    b = bicara(T, *U["pretty much"][:2])
    seting(m, T, celah=CELAH_A, nyala=.15)
    bangunan(m, "ruin", 99)
    bekas_semua(m)
    NYALA[0], ISI_JAM[0] = 1.0, 1.0
    zems(m, T, ZE, .10, "sn", bank=.03, rasa=dict(buka=.5 * b, mata=.66, marah=.25, alis=-.35, senyum=.30, lirik=(.25, .1)))


# ############################################################ "Then I'll be back next year!": Gorr tersangkut di puncak jauh
PJ = V(17, -14.0, 74)                                                          # puncak tempat ia tersangkut


@lru_cache(None)
def _puncak_g():
    S_ = Bentuk([(np.concatenate([v[:, :3] * V(13, 26, 13), v[:, 3:]], 1), i) for v, i in puncak(3).b])
    return iris(S_, V(0, 23.2, 0), V(.06, 1, .05), (PENAMPANG_K, 0))[1]


def jauh(m, T):
    b = bicara(T, *U["then i'll be back next year"][:2])
    seting(m, T, celah=CELAH_A, nyala=.1)
    bangunan(m, "ruin", 99)
    bekas_semua(m)
    NYALA[0], ISI_JAM[0] = 1.0, 1.0
    if not HL.merekam():
        tabur(m, _puncak_g(), PJ, eye3)
    o = PJ + V(0, 20.7, 0)
    k = .5 + .5 * sin(13 * T)
    gorr(m, T, o, pi + .20, "jh", kapak_=False, ka=(-.70, 2.75 + .35 * k, .45), ki=(.95, 1.45, .2), jari=("batu", "batu"), lean=.06, bob=.05 * abs(sin(6.5 * T)), rasa=dict(buka=1.1 * b, marah=.8, mata=1.1, senyum=.6))
    zems(m, T, ZE, .05, "jz", rasa=dict(mata=.7))


jauh2 = jauh


# ############################################################ "Please don't."
def jangan(m, T):
    b = bicara(T, *U["please don't"][:2])
    seting(m, T, celah=CELAH_A, nyala=.1)
    bangunan(m, "ruin", 99)
    bekas_semua(m)
    NYALA[0], ISI_JAM[0] = 1.0, 1.0
    zems(m, T, ZA, YA0, "jg", nod=.06, rasa=dict(buka=.45 * b, mata=.58, marah=0, alis=-.1, sedih=.35, senyum=-.25))


AWAL_SEAM = A_SEAM + LAMA
BIDIKAN_AKHIR = [
    bidik("layang", ikut("layang", _lay, (T_LAYANG, (-3.0, -.6, 9.8), (.2, .9, 0), 58, 6), (T_LAYANG + 1.15, (-1.6, .2, 9.0), (.1, 1.0, 0), 57, 1))),
    bidik("layang2", ikut("layang", _lay, (T_LAYANG + 1.15, (2.6, 1.2, 7.4), (.1, 1.4, 0), 58, -5), (T_SANTAI - .32, (2.8, 1.5, 9.5), (.1, 1.2, 0), 58, -8), (T_SANTAI, (3.6, 2.4, 20), (.1, 1.0, 0), 58, -10))),
    bidik("santai", [(T_SANTAI, (-.9, 2.25, 4.3), (.0, 2.55, 0), 48, -1), (T_JAUH, (-.75, 2.3, 3.8), (.0, 2.58, 0), 47, 0)]),
    bidik("jauh", [(T_JAUH, (.95, 2.6, -4.6), (2.35, 5.0, 22), 50, 2), (T_JAUH + 1.0, (.90, 2.65, -4.3), (2.4, 5.1, 22), 46, 1)]),
    bidik("jauh2", [(T_JAUH + 1.0, (15.0, 9.6, 63.6), (17, 11.9, 74), 52, -3), (T_JANGAN, (15.5, 9.9, 64.8), (17, 12.0, 74), 50, -2)]),
    bidik("jangan", [(T_JANGAN, _a(-.35, 2.35, 3.9), _a(.05, 2.62, 0), 48, -1), (AWAL_SEAM, _a(-.33, 2.2, 4.2), _a(.08, 2.75, 0), 50, -1)]),
    bidik("awal9", [(AWAL_SEAM, _a(-.33, 2.2, 4.2), _a(.08, 2.75, 0), 50, -1), (LAMA - .95, _a(-.32, 1.5, 5.1), _a(.16, 3.35, 0), 62, -2), (LAMA, _a(-.30, 1.10, 5.2), _a(.20, 3.62, 0), 68, -3)]),
]
awal9 = awal
