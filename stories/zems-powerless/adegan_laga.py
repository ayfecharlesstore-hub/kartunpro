# ############################################################ AKSI 1: semua serangan Gorr meleset karena Zems kebetulan beruntung
KOIN_R = .17


@lru_cache(None)
def _koin():
    def g(m):
        putar(m, V(0, 0, 0), np.array([.002, .92, 1.0, 1.0, .92, .002]) * KOIN_R, np.array([-.16, -.16, -.10, .10, .16, .16]) * KOIN_R, CAT, 33, garis=.016, n=25)
        putar(m, V(0, 0, 0), np.array([.002, .60, .60, .002]) * KOIN_R, np.array([-.20, -.19, .19, .20]) * KOIN_R, CAT, 2, garis=.0, n=17)
    return Bentuk(g)


def koin(m, p, R=eye3, s=1.0):
    if not HL.merekam():
        tabur(m, _koin(), np.asarray(p, float), R, s)


KOIN_T = V(-.60, 2.02, .74)                                                    # letak koin saat dipandangi: di samping bawah wajah
CUBIT = (dict(jenis="cubit", r=.030, N=(0, .1, 1)), None)


def koin_tangan(m, putar_=0.0):
    """Koin yang sedang dicubit Zems; panggil tepat sesudah menggambar Zems."""
    if not HL.merekam() and LETAK.get("titik"):
        koin(m, np.asarray(LETAK["titik"][0], float) + V(0, KOIN_R * .80, 0), rot(.25 + putar_) @ tilt(pi / 2), 1.1)


def latar_laga(m, T, n, lewat=()):
    seting(m, T)
    bangunan(m, n, T, lewat)
    v = TV[0]
    NYALA[0], ISI_JAM[0] = 0.0, isi_menit(v)


def jejak_kapak(m, T, fn, lama=.16, n=9, r0=1.9, r1=5.1, kuat=.9):
    """Sabuk putih bekas ayunan: fn(t) -> (c, R) kerangka kapak di dunia."""
    if HL.merekam():
        return
    t = np.linspace(T - lama, T, n)
    K = [fn(x) for x in t]
    w = np.linspace(0, 1, 4)[:, None, None]
    a = np.array([c + R @ V(0, LG - .1, 0) + R @ V(1.45, 0, 0) for c, R in K])[None]
    b = np.array([c + R @ V(0, LG + 1.3, 0) + R @ V(1.45, 0, 0) for c, R in K])[None]
    u = np.linspace(0, 1, n)[None, :, None] ** 1.3
    c = .5 * (a + b)
    q = c + (lerp(a, b, w) - c) * u
    for z in (1, -1):
        m.add(q[:, ::z], CAT, 89, None, None, False)


class Kapak2:
    """Ayunan dua tangan menurut kunci: (detik, ka, D, tebas) koordinat Gorr."""

    def __init__(s, *k):
        t = np.array([q[0] for q in k], float)
        s.t = np.maximum.accumulate(t - .004 * np.arange(len(t))) + .004 * np.arange(len(t))
        s.h = PchipInterpolator(s.t, np.array([np.r_[q[1], unit(V(*q[2])), unit(V(*q[3]))] for q in k], float))

    def __call__(s, T):
        x = s.h(np.clip(T, s.t[0], s.t[-1]))
        return x[:3], unit(x[3:6]), unit(x[6:9])


def gorr_k(m, T, kp, o, yaw, id, jejak=(), rasa=None, **a):
    """Gorr mengayun menurut Kapak2; jejak = [(awal, akhir)] detik saat bekas ayunan terlihat."""
    ka, D, tb = kp(T)
    x = gorr(m, T, o, yaw, id, D=D, tebas=tb, ka=ka, dua=True, jarak=a.pop("jarak", -.72), rasa=rasa, **a)
    for p, q in jejak:
        if p < T < q + .10 and not HL.merekam():
            R = rot(yaw)
            dp = KAPAK_KINI[0] - (np.asarray(o, float) + SG * (R @ ka))

            def fn(t):
                k_, D_, t_ = kp(min(t, q))
                return np.asarray(o, float) + SG * (R @ k_) + dp, kerangka_kapak(R @ D_, R @ t_)
            jejak_kapak(m, T, fn, min(.16, T - p))
    return x


# ------------------------------------------------------------ f0-f3: Zems membungkuk memungut koin tepat saat kapak menyapu
LAMBAT["koin"] = [(F0 - .2, 1), (f(1.86), 1), *_henti(f(2), .30, .10)[1:], (F1, 1)]
KK = V(.52, .05, .62)                                                          # letak koin di ubin
SW = Kapak2((F0 - .2, (-.95, 1.9, .1), (-.72, .62, -.30), (.3, 0, 1)), (f(1.0), (-1.0, 2.0, -.25), (-.80, .42, -.45), (.4, 0, 1)), (waktu("koin", f(1.55)), (-.9, 1.55, .35), (-.93, .05, .30), (.35, 0, 1)),
            (waktu("koin", f(2)), (-.15, 1.52, .95), (.05, -.06, 1.0), (1, 0, 0)), (waktu("koin", f(2.4)), (.70, 1.60, .55), (.95, .05, .15), (.2, 0, -1)), (waktu("koin", f(3)), (.62, 1.80, .10), (.62, .25, -.75), (-1, 0, -.4)))


def koin_(m, T):
    latar_laga(m, T, "koin")
    w = lambda k: waktu("koin", f(k))
    lk = ease(w(.55), w(.85), T)
    bk = ease(w(1.30), w(1.80), T) * (1 - ease(w(2.75), w(3.15), T))
    jl = ease(F0 - .1, w(1.3), T)
    o = V(0, 0, lerp(7.4, 5.35, jl))
    gorr_k(m, T, SW, o, pi, "kog", [(w(1.45), w(2.5))], dict(marah=1, buka=.9 + .1 * sin(30 * T), mata=1.1, senyum=.2), lean=.16, turn=kw(T, (F0, -.3), (w(1.2), -.5), (w(2), .05), (w(2.5), .55)), bob=-.14 * ease(w(.6), w(1.4), T))
    G = KK + V(-.02, .30, -.10)
    pegang_ = T > w(2.12)
    zems(m, T, ZA, 0.0, "koz", ka=tuple(lerp(lerp(V(-.30, 1.63, .15), V(-.3, 1.2, .8), ease(w(1.25), w(1.5), T)), lerp(KK + V(0, .10, .0), KOIN_T, ease(w(2.35), w(2.95), T)), ease(w(1.40), w(1.80), T))) if T > w(1.25) else None, pegang=CUBIT if T > w(1.45) else (None, None),
         lean=1.18 * bk, bob=-.44 * bk, nod=.16 * lk * (1 - bk) - .18 * bk, turn=.18 * lk, rasa=dict(mata=.92, marah=0, alis=.3 * lk, lirik=(.45 * lk, -.7 * lk), senyum=.15 * bk))
    if not pegang_:
        koin(m, KK, rot(.4) @ tilt(.0))
    else:
        koin_tangan(m)


koin_2 = koin_3 = koin_


@di_efek
def e_koin_(T, eye):
    t = T - f(.35)
    return X.suar_diam(KK + V(0, .12, 0), .55 * max(0, sin(pi * np.clip(t / .5, 0, 1))), X.EMAS_, .9, 1, .4) if 0 < t < .5 else []


# ------------------------------------------------------------ f3-f6: kapak menghantam ujung ubin; Zems terlontar melewati sabetan berikutnya
LAMBAT["ubin"] = [(f(2.9), 1), (f(4) - .015, 1), (f(4) + .03, .45), (f(4) + .11, 1), (f(4.70), 1), (f(4.82), .38), (f(5.25), .38), (f(5.42), 1), (F1, 1)]
wu = lambda k: waktu("ubin", f(k))
UJ = V(.1, 0, 2.45)                                                            # ujung ubin yang terhantam
UB = Kapak2((f(2.8), (.62, 1.80, .10), (.62, .25, -.75), (-1, 0, -.4)), (wu(3.5), (.50, 2.72, .62), (.22, .90, -.25), (0, .2, 1)), (wu(3.80), (.12, 2.60, .84), (0, .92, .50), (0, -.5, 1)),
            (wu(4), (-.10, 1.35, .88), (.02, -.14, 1), (0, -1, -.1)), (wu(4.22), (-.10, 1.32, .88), (.02, -.14, 1), (0, -1, -.1)), (wu(4.55), (-.85, 1.35, .30), (-.90, .05, .35), (.35, -.1, 1)),
            (wu(5), (-.10, 1.05, .95), (.04, -.14, 1), (1, 0, 0)), (wu(5.4), (.75, 1.25, .5), (.95, .1, .1), (.1, 0, -1)), (wu(6), (.62, 1.8, .1), (.6, .5, -.6), (-1, 0, -.5)))


def _lontar(T):
    """Tinggi lompatan Zems karena ubinnya menjungkit."""
    u = (T - wu(4)) / (wu(5.92) - wu(4))
    return 2.75 * 4 * u * (1 - u) if 0 < u < 1 else 0.0


def ubin(m, T):
    latar_laga(m, T, "ubin")
    u = float(np.clip((T - wu(4)) / (wu(5.92) - wu(4)), 0, 1))
    y = _lontar(T)
    gorr_k(m, T, UB, V(0, 0, kw(T, (wu(3), 8.6), (wu(3.7), 8.3), (wu(4.3), 8.2), (wu(4.9), 6.6), (wu(6), 6.0))), pi, "ubg", [(wu(3.6), wu(4)), (wu(4.55), wu(5.35))], dict(marah=1, buka=.8 + .2 * sin(30 * T), mata=1.1), lean=kw(T, (wu(3), .1), (wu(3.5), -.15), (wu(4), .50), (wu(4.3), .45), (wu(5), .25), (wu(6), .1)), bob=-.20 * ease(wu(3.7), wu(4), T), turn=kw(T, (wu(4.2), 0), (wu(4.55), -.45), (wu(5), .05), (wu(5.4), .5)))
    jg = ease(wu(4), wu(4) + .07, T) * (1 - ease(wu(5.3), wu(5.7), T))
    pg = ease(f(2.95), f(3.3), T)
    kn = 1 - ease(0, .12, u) * (1 - ease(.86, 1.0, u))
    A = tilt(-.16 * sin(pi * u))
    o = V(0, y + .25 * jg * (1 - ease(.02, .2, u)), 0)
    kaki = None
    if 0 < u < 1:
        l = 1 - kn
        kaki = [(o + A @ V(d * .19, .42 * l * (1 + .2 * d), .18 * l), None, tilt(.35 * l)) for d in (-1, 1)]
    zems(m, T, o, 0.0, "ubz", ka=tuple(KOIN_T), pegang=CUBIT, nod=.12, lean=-.12 * sin(pi * u), rasa=dict(mata=.92, marah=0, alis=.15, lirik=(-.25, -.15), senyum=.25), **(dict(feet=kaki) if kaki else {}))
    koin_tangan(m, .3 * sin(3 * T))
    if not HL.merekam():                                                       # ubin menjungkit: poros di tengah
        s = .42 * jg
        W = tilt(s)
        k = V(.0, .0, 1.05)
        m_ = Mesh()
        kotak(m_, V(0, .02, 0), (1.9, .34, 3.3), TIANG_K, 1, eye3, .05)
        tempel(m, m_, k + V(0, -.12 + .48 * jg, 0), W)
    serpihan(m, T - wu(4), UJ + V(0, .2, .3), 18, 6.5, .34, 8, (0, 3, 1.5), 14)
    debu(m, UJ, T - wu(4), 2.2, 9, .7, .5)


ubin2 = ubin3 = ubin


@di_efek
def e_ubin(T, eye):
    return X.cincin_suar(UJ + V(0, .2, 0), T - wu(4), 7, X.EMAS_, .35, .05, V(0, 1, 0)) + X.pukulan(UJ + V(0, .3, 0), T - wu(4), .6, X.EMAS_, .0, 22, kilat=.4)


# ------------------------------------------------------------ f6-f12: kapak dilempar; koin menggelinding, Zems membungkuk; tiang gerbang terpotong
LAMBAT["lempar"] = [(f(5.9), 1), (f(7.75), 1), (f(7.86), .30), (f(8.30), .30), (f(8.42), 1), (F1, 1)]
wl = lambda k: waktu("lempar", f(k))
PG = V(3.05, 3.55, ZG)                                                         # titik tiang gerbang yang terkena
T_KENA = f(9)
LP_ = Kapak2((f(5.8), (-.9, 1.9, .2), (-.6, .6, -.5), (.4, 0, 1)), (wl(6.5), (-1.02, 2.35, -.45), (-.35, .55, -.75), (.3, 0, 1)), (wl(7), (-.45, 2.35, 1.05), (.15, .55, .85), (1, 0, 0)))


def kapak_terbang(T):
    """Kapak berputar mendatar dari Gorr, lewat tepat di atas punggung Zems, sampai menancap di tiang gerbang."""
    u = float(np.clip((T - wl(7)) / (wl(9) - wl(7)), 0, 1))
    u8 = (wl(8) - wl(7)) / (wl(9) - wl(7))
    P0, P1, P2 = V(.9, 4.9, 3.1), V(.05, 2.42, -.10), PG + V(-.35, .15, .55)
    p = np.array([kw(u, (0, P0[i]), (u8, P1[i]), (1, P2[i])) for i in range(3)])
    a = 2 * pi * 2.0 * (u - 1) + 2.45
    R = tilt(.10 * (1 - u)) @ rot(a) @ np.column_stack((V(0, 0, 1), V(1, 0, 0), V(0, 1, 0)))
    return p - R @ V(0, LG * .62 * (1 - u * .0), 0), R


def lempar(m, T):
    latar_laga(m, T, "lempar", ("gerbang",) if T > wl(9) else ())
    if T > wl(9) and not HL.merekam():
        _gerbang_cacat(m, T)
    o = V(0, 0, 5.35 if T < wl(9.6) else 11.0)
    lp = ease(wl(6.75), wl(7), T)
    if T < wl(7):
        gorr_k(m, T, LP_, o, pi, "lpg", (), dict(marah=1, buka=.9, mata=1.1), lean=-.12 + .42 * lp, turn=-.55 + .9 * lp, jarak=-.72)
    else:
        v = ease(wl(8.9), wl(9.4), T)
        gorr(m, T, o, pi, "lpg2", kapak_=False, ka=tuple(lerp(V(-.25, 2.1, 1.05), V(-.95, 1.5, .5), v)), ki=(.9, 1.4, .45), jari=("kertas", "kertas"), lean=.30 - .2 * v, turn=.35 * (1 - v), rasa=dict(marah=.9 * (1 - v), buka=.9 * (1 - v) + .3 * v, mata=1.1 + .3 * v, alis=.6 * v, senyum=-.2))
        if not HL.merekam():
            c, R = kapak_terbang(T)
            tabur(m, kapak_bentuk(), c, R)
    # koin terlepas, memantul, menggelinding
    j0, j1 = wl(6.9), wl(7.55)
    bk = ease(wl(7.15), wl(7.72), T) * (1 - ease(wl(9.6), wl(10.3), T))
    K0, K1 = KOIN_T + V(0, .14, 0), V(-.50, KOIN_R, .95)
    s = float(np.clip((T - j0) / (j1 - j0), 0, 1))
    ambil = T > wl(8.9)
    zems(m, T, ZA, 0.0, "lpz", ka=tuple(lerp(KOIN_T, K1 + V(0, .06, 0), bk)), pegang=CUBIT, lean=1.16 * bk, bob=-.42 * bk, nod=.20 * ease(j0, j0 + .15, T) * (1 - bk) - .15 * bk, turn=-.10 * bk, rasa=dict(mata=.95, marah=0, alis=.3, lirik=(-.35, -.75), senyum=-.05))
    if ambil:
        koin_tangan(m)
    else:
        y = lerp(K0[1], K1[1], s * s) + (.40 * abs(sin(pi * (T - j1) / .17)) * exp(-5 * (T - j1)) if T > j1 else 0)
        koin(m, V(lerp(K0[0], K1[0], s), y, lerp(K0[2], K1[2], s)), rot(.5) @ tilt(pi / 2 + 14 * s), 1.1)
    serpihan(m, T - wl(9), PG + V(0, .2, .4), 20, 5, .28, 11, (1.5, 1, 2), 13, jaga=(V(0, 2.7, 0), V(0, 1.5, 0)))
    debu(m, PG, T - wl(9), 1.6, 8, .7, .4)


def _gerbang_cacat(m, T, t=None, n="lempar"):
    """Gerbang dengan satu tiang terpotong: bergoyang, lalu rebah ke depan; kapak menancap di tiangnya."""
    g0 = waktu(n, T_GER0)
    gy = .035 * sin(13 * (T - waktu(n, T_KENA))) * exp(-.8 * max(0, T - waktu(n, T_KENA))) + .03 * ease(waktu(n, T_KENA), g0, T)
    gerbang(m, T - g0, V(0, 0, ZG)) if T > g0 else tabur_gerbang(m, gy)


def tabur_gerbang(m, s):
    W, k = tilt(s), V(0, 0, .45)
    from kuil import gerbang_, atap_gerbang_
    o = V(0, 0, ZG)
    tabur(m, gerbang_(), o + k - W @ k, W)
    tabur(m, atap_gerbang_(), o + k - W @ k, W)


lempar2 = lempar3 = lempar4 = lempar5 = lempar


@di_efek
def e_lempar(T, eye):
    return X.pukulan(PG + V(0, .2, .5), T - wl(9), .8, X.EMAS_, None, 26, benih=3, kilat=.5) + X.cincin_suar(PG + V(0, .2, .5), T - wl(9), 6, X.BAJA_, .3, .05)


# ------------------------------------------------------------ f12-f16: gerbang rebah; lubangnya tepat di tempat Zems berdiri (gerak lambat)
LAMBAT["rebah"] = [(f(11.6), 1), (f(12), .55), (f(12.3), .34), (f(15.1), .44), (f(15.5), .55), (f(15.62), 1), (F1, 1)]
TG_KENA = waktu("rebah", T_GER0) + T_TUMBANG_


def rebah(m, T):
    latar_laga(m, T, "rebah", ("gerbang",))
    t = T - TG_KENA
    if not HL.merekam():
        _gerbang_cacat(m, T, n="rebah")
    zems(m, T, ZA, 0.0, "rbz", ka=tuple(KOIN_T), pegang=CUBIT, nod=.05, bob=-.10 * hantam(t, .5), rasa=dict(mata=.86 + .4 * ease(.10, .2, t), marah=0, alis=.1 + .6 * ease(.10, .2, t), lirik=(-.25 + .25 * ease(.1, .2, t), -.15 + .2 * ease(.1, .2, t)), senyum=.3 - .5 * ease(.10, .2, t)))
    koin_tangan(m, .3 * sin(3 * T))
    gorr(m, T, V(0, 0, 8.2), pi, "rbg", kapak_=False, ka=(-.75, 2.9, .3), ki=(.75, 2.9, .3), jari=("batu", "batu"), rasa=dict(marah=.3, buka=.8, mata=1.2, senyum=1.0), lean=-.1)
    for i, (x, z) in enumerate(((-3, -2.3), (3, -2.3), (-3, 2.6), (3, 2.6), (0, 3.6), (0, -3.0))):
        debu(m, V(x, .1, z), t - .012 * i, 2.6, 9, .9, .5)
    serpihan(m, t, V(0, .4, 3.6), 26, 6, .32, 12, (0, 2, 2), 13)


rebah2 = rebah3 = rebah


@di_efek
def e_rebah(T, eye):
    return X.cincin_suar(V(0, .3, 0), T - TG_KENA, 13, X.EMAS_, .5, .04, V(0, 1, 0))


# ------------------------------------------------------------ f16-f20: Gorr membabi buta; semua tebasan mengenai ubin di sekeliling Zems
LAMBAT["hujan"] = [(f(15.9), 1), (F1, 1)]
TITIK_H = [(16.0, V(-1.55, 0, .75)), (16.5, V(1.55, 0, .95)), (17.0, V(-1.0, 0, 2.05)), (17.5, V(2.05, 0, .15)), (18.0, V(-2.10, 0, .10)), (18.5, V(1.0, 0, 2.05)), (19.0, V(-1.5, 0, 1.2)), (19.5, V(1.5, 0, 1.25))]
OH = V(0, 0, 5.15)


def _kunci_hujan():
    k = [(f(15.6), V(-.75, 2.8, .35), V(-.25, .85, -.3), V(0, .2, 1))]
    for t, q in TITIK_H:
        h = RPI_ @ (q + V(0, .25, 0) - OH)                                     # titik hantam di koordinat Gorr
        D = unit(V(h[0] * .62, -.30, 1))
        tb = V(h[0] * .05, -1, -.3)
        R = kerangka_kapak(D, tb)
        c = (h - R @ V(1.55, LG, 0)) / SG
        if t > 16:
            k.append((f(t) - .145, V(.50 * np.sign(h[0]), 1.55, .95), unit(V(D[0] * 1.1, .30, 1)), V(0, 0, 1)))     # kapak lewat di depan badan, bukan lewat wajah
        k += [(f(t) - .105, lerp(c, V(.72 * np.sign(h[0]), 2.55, .80), .85), unit(D + V(0, 1.5, -.35)), V(0, 0, 1)), (f(t), c, D, tb), (f(t) + .045, c, D, tb)]
    k.append((f(20.1), V(-.78, 2.5, .35), V(-.2, 1, -.1), V(0, .2, 1)))
    return Kapak2(*k)


RPI_ = rot(pi)
KH_ = _kunci_hujan()


def hujan(m, T):
    latar_laga(m, T, "hujan")
    i = sum(T >= f(t) for t, _ in TITIK_H)
    kena_ = max((hantam(T - f(t), .32) for t, _ in TITIK_H), default=0)
    gorr_k(m, T, KH_, OH, pi, "hjg", [(f(t) - .09, f(t)) for t, _ in TITIK_H], dict(marah=1, tawa=0, buka=1, mata=.03, senyum=-.3), lean=.40, bob=-.15 + .05 * sin(2 * pi * (T - F0) / B), turn=.12 * sin(pi * (T - f(16)) / (.5 * B)))
    zems(m, T, V(0, .05 * kena_, 0), 0.0, "hjz", ka=tuple(KOIN_T), pegang=CUBIT, turn=.05 * sin(pi * (T - f(16)) / (.5 * B)), rasa=dict(mata=1.20, marah=0, alis=.65, lirik=(.75 * (1 if i % 2 else -1), .05), senyum=-.45))
    koin_tangan(m)
    for j, (t, q) in enumerate(TITIK_H):
        serpihan(m, T - f(t), q + V(0, .1, 0), 9, 5, .26, 20 + j, (q[0], 2.0, q[2] * .5), 14, hilang=1.3, jaga=(V(0, 2.7, .2),))
        debu(m, q, T - f(t), 1.2, 6, .5, .4)
        if T > f(t) and not HL.merekam():
            bekas(m, q, j)


def bekas(m, q, j, s=1.0):
    """Lubang hantaman di ubin: cekungan gelap dengan bongkahan di tepinya."""
    a = np.linspace(0, 2 * pi, 15)[None]
    w = 1 + .25 * np.sin(3 * a + j) + .15 * np.sin(5 * a + 2 * j)
    r = np.array([.01, 1.0])[:, None]
    p = np.stack((q[0] + .52 * s * r * w * np.sin(a), 0 * r * a + .045, q[2] + .74 * s * r * w * np.cos(a)), 2)
    m.add(p, CAT, 69, np.broadcast_to(V(0, 1, 0), p.shape), p)
    z = np.random.default_rng(50 + j).random((7, 4))
    for i in range(7):
        b = 2 * pi * (i + z[i, 0]) / 7
        tabur(m, Kl._bongkah(i % 3), V(q[0] + .58 * s * sin(b), .07, q[2] + .80 * s * cos(b)), putaran(6 * z[i, 1:] - 3)[0], .10 + .11 * z[i, 3])


def bekas_semua(m):
    if not HL.merekam():
        for j, (t, q) in enumerate(TITIK_H):
            bekas(m, q, j)


hujan2 = hujan3 = hujan4 = hujan


@di_efek
def e_hujan(T, eye):
    d = []
    for j, (t, q) in enumerate(TITIK_H):
        d += X.pukulan(q + V(0, .25, 0), T - f(t), .42, X.EMAS_, .0, 14, benih=j, kilat=.35)
    return d


# ------------------------------------------------------------ f20-f24: Gorr tersandung palang gerbang, terbang melewati Zems, menabrak aula
LAMBAT["sandung"] = [(f(19.9), 1), (f(21.9), 1), (f(22.02), .36), (f(22.75), .40), (f(22.9), 1), (F1 + 1.2, 1)]
ws = lambda k: waktu("sandung", f(k))
T_SAND, T_TABRAK = ws(21.5), ws(23.5)


def _jalur_s(T):
    """Gorr: berlari dari z=12 ke palang (z=3.2), tersandung, terbang, menabrak aula di z=-12."""
    if T < T_SAND:
        u = (T - ws(19.9)) / (T_SAND - ws(19.9))
        return V(0, 0, lerp(13.5, 4.4, u)), 0.0
    u = float(np.clip((T - T_SAND) / (T_TABRAK - T_SAND), 0, 1))
    return V(0, .2 + 3.35 * sin(pi * min(1, u * .80 + .05)) ** .9 - .2, lerp(4.4, -12.4, u)), u


def sandung(m, T):
    latar_laga(m, T, "sandung")
    bekas_semua(m)
    o, u = _jalur_s(T)
    A = rot(pi)
    if T < T_SAND:
        from engine.animation import steps
        fase = (T - ws(19.9)) * 5.4
        ls = (13.5 - 4.4) / ((T_SAND - ws(19.9)) * 5.4)
        kaki = steps(fase, lambda j, d: V(-.17 * d * SG, 0, 13.5 - (j + .5) * ls), contact=.69)
        gorr(m, T, o, pi, "sdg", D=unit(V(-.25, .95, -.35)), tebas=(0, .2, 1), ka=(-.55, 2.55, .25), dua=True, jarak=-.72, feet=kaki, lean=.34, bob=.10 * sin(pi * fase) ** 2 - .05, rasa=dict(marah=1, buka=1, mata=1.1, senyum=-.1))
    elif u < 1:
        h = o + V(0, 1.75, 0)
        R = A @ tilt(lerp(.45, 1.52, ease(0, .30, u)))
        y_ = 1.05 * SG
        ay = .22 * sin(22 * T)
        kk = [(h + R @ (SG * V(-.30, -1.15 + ay, -.15)), .2), (h + R @ (SG * V(.30, -1.15 - ay, -.15)), .2)]
        D_ = unit(V(-.20, .55, .80))
        badan_bebas(m, T, "gorr", h, R, kk, "sdb", dict(buka=1.1, mata=1.45, marah=0, alis=.9, sedih=.3, senyum=-.6), ka=(-.35, 3.0, .55), ki=(.75, 3.0, .35), pegang=(dict(jenis="gagang", D=D_, r=RG / SG), None), alat=lambda s_, c: kapak(s_, c, D_, V(1, 0, 0)))
    tc = T - ws(22.45)                                                         # bayangan dan angin lewat di atas kepala Zems
    an = ease(-.18, 0, tc) * (1 - ease(.25, .7, tc))
    zems(m, T, ZA, 0.0, "sdz", ka=tuple(KOIN_T), pegang=CUBIT, angin=2.2 * an, nod=.06, rasa=dict(mata=.86, marah=0, alis=.0, lirik=(-.25, -.15), senyum=.22))
    koin_tangan(m, .3 * sin(3 * T))
    t = T - T_TABRAK
    for i, (x, z, r) in enumerate(((0, -12, 3.4), (-3.5, -13, 3.0), (3.5, -13, 3.0), (0, -10, 3.2), (-5, -11.5, 2.6), (5, -11.5, 2.6))):
        debu(m, V(x, .3, z), t - .05 - .08 * i, r, 10, 1.2, .6)
    serpihan(m, t, V(0, 3.0, -12), 46, 10, .5, 31, (0, 4, 6), 13, hilang=2.2, jaga=(V(0, 2.7, 0), V(0, 1.6, 0)))
    serpihan(m, t - .45, V(0, 3.5, -12), 30, 8, .4, 35, (0, 3, 3), 13, hilang=2.0, jaga=(V(0, 2.7, 0), V(0, 1.6, 0)))


sandung2 = sandung3 = sandung4 = sandung


@di_efek
def e_sandung(T, eye):
    t = T - T_TABRAK
    c = V(0, 3.0, -11.6)
    return X.pukulan(c, t, 1.5, X.EMAS_, None, 34, benih=6, kilat=.5, laju=1.5) + X.cincin_suar(c, t, 13, X.BAJA_, .45, .04) + X.pukulan(V(0, .9, 2.9), T - T_SAND, .5, X.EMAS_, .0, 14, kilat=.5)


BIDIKAN_LAGA = [
    bidik("koin_", [(F0, (1.5, .8, -2.9), (-.35, 3.7, 5.4), 64, 4), (f(.95), (1.1, .9, -1.9), (-.3, 3.9, 5.2), 60, 2)]),
    bidik("koin_2", [(f(.95), (1.9, 1.3, 4.2), (.2, 1.75, .2), 52, -3), (f(1.55), (1.7, 1.5, 4.3), (.15, 1.7, .2), 52, -2)]),
    bidik("koin_3", [(f(1.55), (-9.2, 1.6, 1.4), (.1, 2.9, 2.3), 64, -5), (f(2.1), (-8.8, 1.5, 1.6), (.1, 2.8, 2.2), 62, -4), (f(3), (-8.4, 1.5, 2.0), (.1, 2.9, 2.3), 62, -2)]),
    bidik("ubin", [(f(3), (1.3, .7, -2.9), (-.2, 3.7, 4.4), 64, 4), (f(3.95), (1.1, .7, -2.5), (-.2, 3.2, 4.4), 64, 3)]),
    bidik("ubin2", [(f(3.95), (8.6, 1.2, 2.6), (.0, 2.9, 2.7), 66, 5), (f(4.5), (8.3, 1.4, 2.6), (.0, 3.5, 2.6), 66, 5), (f(4.75), (8.1, 1.6, 2.6), (.0, 3.7, 2.5), 66, 4)]),
    bidik("ubin3", [(f(4.75), (-1.6, 2.4, -4.2), (.1, 3.9, 1.5), 62, -5), (f(5.3), (-1.3, 2.3, -3.8), (.1, 3.8, 1.5), 60, -4), (f(6), (-1.0, 2.0, -3.4), (.0, 2.8, 1.5), 60, -2)]),
    bidik("lempar", [(f(6), (-1.2, 1.1, -2.0), (.15, 4.4, 5.3), 62, -4), (f(7), (-.9, 1.1, -1.4), (.15, 4.5, 5.2), 58, -3)]),
    bidik("lempar2", [(f(7), (.7, 1.9, 4.0), (-.15, 1.9, 0), 52, 3), (f(7.7), (.5, 1.2, 3.6), (-.2, 1.5, .1), 52, 2)]),
    bidik("lempar3", [(f(7.7), (-4.3, 1.1, 1.9), (.1, 1.9, -.1), 62, -4), (f(8.35), (-4.1, 1.2, 1.7), (.1, 2.0, -.4), 62, -5)]),
    bidik("lempar4", [(f(8.35), (-1.9, 2.0, 2.2), (2.0, 3.5, -5.2), 60, 4), (f(9.05), (-1.5, 2.1, 1.4), (2.5, 3.7, -5.2), 56, 3), (f(9.9), (-1.2, 2.1, 1.6), (1.7, 4.4, -5.2), 60, 2)]),
    bidik("lempar5", [(f(9.9), (-.35, 2.0, 4.6), (.0, 3.1, -1), 60, 2), (f(12), (-.3, 1.5, 4.0), (.0, 3.6, -1), 64, 0)]),
    bidik("rebah", [(f(12), (-4.9, 1.6, 4.4), (.2, 3.6, -1.4), 64, -5), (f(13.5), (-5.3, 1.5, 3.6), (.2, 3.3, -1.0), 64, -4)]),
    bidik("rebah2", [(f(13.5), (1.0, 15.5, 1.9), (0, .8, .1), 54, -6), (f(14.9), (.7, 13.6, 1.8), (0, .8, .1), 54, 2)]),
    bidik("rebah3", [(f(14.9), (.5, 1.8, 6.6), (.0, 2.5, -.5), 60, 2), (f(15.55), (.4, 1.9, 6.2), (.0, 2.4, -.3), 60, 1), (f(16), (.3, 2.1, 5.4), (.0, 2.45, 0), 54, 0)]),
    bidik("hujan", [(f(16) - .03, (.9, 2.2, -4.4), (-.1, 3.2, 3), 62, 4), (f(17), (.7, 2.1, -3.9), (-.1, 3.1, 3), 60, 3)]),
    bidik("hujan2", [(f(17) - .03, (1.0, 11.5, .3), (.0, .8, .9), 54, 8), (f(18), (.5, 10.2, .4), (.0, .8, .9), 54, -2)]),
    bidik("hujan3", [(f(18) + .06, (-.35, 2.0, 2.35), (.0, 2.35, 0), 60, -3), (f(19), (-.2, 2.1, 2.15), (.0, 2.4, 0), 60, 0)]),
    bidik("hujan4", [(f(19) - .03, (-6.2, 1.5, 2.0), (.1, 2.9, 2.3), 66, -5), (f(20), (-5.8, 1.5, 2.2), (.1, 2.9, 2.4), 66, -3)]),
    bidik("sandung", [(f(20), (1.1, 1.0, -2.2), (-.25, 3.1, 6), 62, 3), (f(21), (.9, 1.1, -1.6), (-.2, 3.0, 5), 60, 2)]),
    bidik("sandung2", [(f(21), (-10.4, 1.9, 3.6), (.0, 2.8, 3.2), 64, -5), (f(21.6), (-10.2, 1.9, 3.2), (.0, 3.0, 2.3), 64, -4), (f(21.95), (-9.6, 2.0, 3.0), (.0, 3.4, 1.2), 62, -4)]),
    bidik("sandung3", [(f(21.95), (-.5, 1.5, 5.6), (.0, 3.9, 0), 68, 2), (f(22.85), (-.4, 1.5, 5.0), (.0, 3.9, 0), 68, 3)]),
    bidik("sandung4", [(f(22.85), (-.9, 2.1, 6.2), (.3, 3.3, -4), 56, -2), (f(23.5), (-.8, 2.1, 5.9), (.3, 3.4, -4), 56, -2), (T_LIRIK, (-.55, 2.2, 4.9), (.25, 3.2, -4), 54, -1)]),
]
