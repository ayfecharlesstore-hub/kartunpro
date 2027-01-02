# ############################################################ AKSI 2: lift jatuh di lorong, Zems berwujud biru
KAIT = V(-.55, LT + 1.15, 0)                                                   # ujung kabel di atap lift


def latar_c(m, T, s, redup=.10, atas=6, bawah=8):
    seting(m, T, redup=redup)
    lorong_geser(m, s, atas, bawah)


def kabel(m, a, b, T=0.0, kendur=0.0, r=.16):
    if HL.merekam():
        return
    u = np.linspace(0, 1, 15)
    p = [lerp(np.asarray(a, float), np.asarray(b, float), x) + V(kendur * sin(pi * x), 0, .6 * kendur * sin(2 * pi * x + 3 * T)) for x in u]
    juntai(m, p, r * np.ones(15), CAT, 82, .035, 1, 9)


def percik_rel(T, o, kuat=1.0, n=3):
    """Percikan api dari empat roda rel."""
    d = []
    for i, (x, z) in enumerate(((-1, 1.1), (1, 1.1), (-1, -1.1), (1, -1.1))[:n + 1]):
        c = o + V(x * (LX + .9), LT - .6, z)
        t = (T * 3.1 + .27 * i) % .34
        d += X.garis_laju(c, c + V(.3 * x, 7, 0), t, X.API_, .7, int(16 * kuat), .22, i + int(T * 3.1))
    return d


# ------------------------------------------------------------ g0-g1,7: meledak keluar dari lubang atap
LAMBAT["tembus"] = [(G0 - .2, 1), (g(.15), 1), (g(.55), .40), (g(1.0), .40), (g(1.25), 1), (G1, 1)]
wk = lambda k: waktu("tembus", g(k))
GKL = Gerak("zems", (wk(-.3), dict(h=(1.15, 4.0, 0), yaw=.5, saku=1., r=("l", -.13, -1.30, 0, 0), l=("l", .13, -1.25, .05, 0))), (wk(.2), dict(h=(1.15, LT + .8, 0), lean=-.05)),
             (wk(.9), dict(h=(.9, LT + 3.9, .2), yaw=.9, lean=.15, r=("l", -.18, -.80, .35, .3), l=("l", .18, -1.15, -.25, -.4))), (wk(1.35), dict(h=(.4, LT + 3.3, .35), lean=.30)),
             (wk(1.75), dict(h=(.15, LT + .30 + HZ - .30, .3), lean=.35, r=("w", -.15, LT + .30, .1), l=("w", .45, LT + .30, .6))), (wk(2.5), dict(h=(.15, LT + .30 + HZ - .15, .3), lean=.2)))


def tembus(m, T):
    latar_c(m, T, 46 * (T - G0) + 20)
    o = V(.05 * sin(60 * T), .05 * sin(47 * T), 0)
    atap_luar(m, o, lubang=ease(wk(.02), wk(.22), T))
    kabel(m, o + KAIT, o + KAIT + V(.8 * sin(5 * T), 7.5, .6 * cos(6 * T)), T, 1.1)
    if T > wk(.05) or HL.merekam():
        zems_g(m, T, GKL, "tbz", daya=meledak(T, wk(.05)), rasa=WAJAH_K, angin=2.0)


@di_efek
def e_tembus(T, eye):
    c = V(1.15, LT + .8, 0)
    t = T - wk(.10)
    return X.pukulan(c, t, 1.6, X.ES_, None, 44, benih=4, kilat=.5, laju=2) + X.cincin_suar(c, t, 14, X.ES_, .5, .05, V(0, 1, 0)) + X.cincin_suar(c, t - .07, 19, X.ES_, .6, .03, V(0, 1, 0)) + percik_rel(T, V(0, 0, 0))


# ------------------------------------------------------------ g1,7-g5: pedang menancap di dinding, tangan kiri menahan kabel
LAMBAT["rem"] = [(g(1.5), 1), *_henti(g(2), .30, .08), (g(4.0), 1), (G1, 1)]
wm = lambda k: waktu("rem", g(k))
T_TANCAP, T_HENTI = wm(2), wm(4)
TCP = V(-RL + .05, LT + 5.2, .6)                                               # titik tancap pedang di dinding kiri


def _laju_rem(T):
    """Geseran dinding: cepat, lalu mengerem sampai diam di T_HENTI."""
    if T < T_TANCAP:
        return 46 * (T - T_TANCAP)
    u = min(1.0, (T - T_TANCAP) / (T_HENTI - T_TANCAP))
    L = T_HENTI - T_TANCAP
    return 46 * L * (u - u * u + u ** 3 / 3)


def rem(m, T):
    s = _laju_rem(T)
    latar_c(m, T, s + 20)
    u = float(np.clip((T - T_TANCAP) / (T_HENTI - T_TANCAP), 0, 1))
    gt = (1 - u) * (T < T_HENTI)
    ay = .22 * sin(6 * (T - T_HENTI)) * exp(-2.5 * max(0, T - T_HENTI)) * (T > T_HENTI)
    o = V(-.9 + .06 * gt * sin(63 * T) + .4 * ay, -.35 * exp(-5 * max(0, T - T_HENTI)) * sin(13 * max(0, T - T_HENTI)) + .05 * gt * sin(71 * T), 0)
    Rl = roll(.05 * ay)
    atap_luar(m, o, Rl, lubang=1.0)
    h = V(-RL + 1.62, LT + 4.15 + .03 * gt * sin(80 * T), .62)                 # kaki menjejak dinding
    Rz = rot(-.15) @ roll(-.42)
    kaki = [(V(-RL + .16, LT + 3.45, .30), .0), (V(-RL + .16, LT + 2.85, 1.05), .0)]
    tg = .20 * sin(30 * T) * gt
    badan_bebas(m, T, "zems", h, Rz, [(kaki[0][0], .2), (kaki[1][0], .2)], "rmz", dict(WAJAH_K, marah=.9, mata=.85), ka=(-1.02, 2.28, .40), ki=(.72, .74 + .03 * tg, .25), jari=(None, "batu"), lepas=True, arah_alat=(-.86, .12, -.20), daya=1.0, angin=2.2 * gt, nod=.18, turn=.35)
    kabel(m, o + Rl @ KAIT, tangan_kiri_dunia(h, Rz, V(.72, .74, .25)), T, .03)
    if not HL.merekam():                                                       # parutan menyala di dinding di atas pedang
        L = min(26, _laju_rem(T))
        if L > .1:
            for k_, r in ((CAHAYA, .09), ):
                m.rod(TCP + V(.02, 0, 0), TCP + V(.02, L, 0), r, k_, .9, 7)


def tangan_kiri_dunia(h, R, q):
    return h + R @ (V(*q) - V(0, 1.36, 0))


@di_efek
def e_rem(T, eye):
    t = T - T_TANCAP
    d = X.pukulan(TCP, t, 1.3, X.ES_, None, 34, benih=7, kilat=.45)
    if 0 < t < T_HENTI - T_TANCAP:
        for j in range(3):
            d += X.garis_laju(TCP, TCP + V(1.6, 9, .5), (T * 3.7 + .33 * j) % .36, X.ES_, .9, 24, .24, j + int(3.7 * T))
        d += percik_rel(T, V(-.9, 0, 0), .8)
    return d + X.cincin_suar(V(0, LT + 3, 0), T - T_HENTI, 10, X.ES_, .4, .04)


rem2 = rem


# ------------------------------------------------------------ g5-g7: cacing raksasa bangun di bawah; g7-g8 lift ditarik ke atas
LAMBAT["bangun"] = [(g(4.3), 1), (G1, 1)]


def jalur_cacing(k, n=30, langkah=1.1, ayun_=.9, T=0.0):
    """Badan cacing naik di lorong; k = tinggi kepalanya."""
    y = k - langkah * np.arange(n)
    a = np.minimum(1, np.arange(n) / 4)
    return np.stack((ayun_ * a * np.sin(.55 * y - 3 * T * 0), y, ayun_ * a * np.cos(.43 * y)), 1)


def bangun(m, T):
    latar_c(m, T, 20, redup=.05, atas=2, bawah=11)
    u = ease(g(4.6), g(6.2), T)
    bk = .12 + .88 * ease(g(5.0), g(5.45), T)
    k = lerp(-52, -16, u) + 14 * ease(g(6.2), g(7), T)
    if not HL.merekam():
        cacing(m, jalur_cacing(k, 26), bk * (.92 + .08 * sin(40 * T)), .5)


@di_efek
def e_bangun(T, eye):
    d = []
    for j in range(3):
        d += X.cincin_suar(V(0, -20 + 3 * j, 0), T - g(5.1) - .16 * j, 9, X.HIJAU_, .5, .05, V(0, 1, 0))
    return d


LAMBAT["tarik"] = [(g(6.3), 1), (G1, 1)]
T_TARIK = g(7)


def tarik(m, T):
    """Zems menyentak kabel: lift melesat ke atas melewati kamera."""
    latar_c(m, T, 20)
    t = T - T_TARIK
    an = ease(g(6.45), g(6.85), T) * (1 - ease(-.03, .08, t))
    sw = ease(-.05, .10, t)
    y = -.5 * an + (2 * t + 46 * t * t if t > 0 else 0)
    o = V(.55, y, 0)
    atap_luar(m, o, roll(.10 * sw * (t < .5)), lubang=1.0)
    h = V(-RL + 1.55, LT + 4.15 - .25 * an, .62)
    Rz = rot(.35) @ roll(-.42)
    q = lerp(V(.72, .74, .25), V(.55, 2.95, .35), sw)
    badan_bebas(m, T, "zems", h, Rz, [(V(-RL + .16, LT + 3.45, .30), .2), (V(-RL + .16, LT + 2.85, 1.05), .2)], "trz", dict(WAJAH_K, marah=.9), ka=(-1.02, 2.28, .40), ki=tuple(q), jari=(None, "batu"), lepas=True, arah_alat=(-.86, .12, -.20), daya=1.0, angin=1.2, turn=.4)
    if t < .12:
        kabel(m, o + KAIT, tangan_kiri_dunia(h, Rz, q), T, .03 + .4 * an)


@di_efek
def e_tarik(T, eye):
    t = T - T_TARIK
    return X.cincin_suar(V(.5, LT, 0), t, 12, X.ES_, .45, .05, V(0, 1, 0)) + X.cincin_suar(V(.5, LT - 2, 0), t - .08, 15, X.ES_, .5, .03, V(0, 1, 0)) + X.garis_laju(V(.5, 0, 0), V(.5, 22, 0), t, X.ES_, 3.0, 34, .35, 2)


def gepeng(m, T, t0, n0, n1, lama, id):
    """Di dalam lift yang melesat: Vorg tertekan ke lantai."""
    t = T - t0
    seting(m, T)
    gt = .05 * sin(66 * T)
    lift(m, V(gt, .6 * gt, 0), nomor=str(int(lerp(n0, n1, np.clip(t / lama, 0, 1)))), papan=1, tanpa=("depan",))
    k = ease(0, .14, t)
    a = .03 * sin(38 * T)
    o = V(.25, 0, .55)
    h = V(.15, lerp(2.4, .86, k) + a, -.35)
    R = rot(-.12) @ tilt(lerp(.6, 1.45, k))
    badan_bebas(m, T, "vorg", h, R, [(h + R @ (SV * V(-.34, -1.18, -.02)), None), (h + R @ (SV * V(.34, -1.18, -.02)), None)], id, dict(buka=.95, mata=1.3, marah=0, alis=.8, sedih=.5, senyum=-.5, lirik=(0, .3)), nod=-1.05, ka=(-1.05, 2.05, .12), ki=(1.05, 2.05, .12), jari=("kertas", "kertas"), arah=(V(-.3, 1, 0), V(.3, 1, 0)), telapak=(V(0, 0, 1), V(0, 0, 1)))


def tekan_a(m, T):
    gepeng(m, T, g(7.55), 20, 46, .5, "gp1")


# ------------------------------------------------------------ g8,2-g12: lari tegak di dinding, cacing mengejar
LAMBAT["kejar"] = [(g(8), 1), (G1, 1)]
GIGIT = (g(9), g(10), g(11))


def _lin(T):
    """Letak Zems di lorong: berlari di satu dinding lalu melompat ke dinding seberang tepat saat digigit."""
    x = -1.0
    for i, t in enumerate(GIGIT):
        x += (-1) ** i * 2 * ease(t - .10, t + .14, T)
    return x


def kejar(m, T):
    v = 30
    latar_c(m, T, -v * (T - g(8)) + 20, atas=3, bawah=10)
    x = _lin(T)                                                                # -1 dinding kiri, 1 dinding kanan
    lp = 1 - abs(x)
    ayu = .25 * sin(1.7 * T)
    h = V(x * (RL - HZ), 1.0 + .7 * lp, .6 + ayu)
    R = roll(-pi / 2 * np.clip(x, -1, 1)) @ tilt(.0) if 0 else None
    # kerangka badan: y badan tegak lurus dinding, z badan ke atas (arah lari)
    n = unit(V(-x, .22 + .9 * lp, .0)) if abs(x) > .05 else V(0, 1, 0)
    zb = unit(V(0, 1, .25) - n * (V(0, 1, .25) @ n) + 1e-6)
    R = np.column_stack((np.cross(n, zb), n, zb)) @ tilt(.35)
    f_ = (T - g(8)) * 5.6
    kaki = []
    for d in (0, 1):
        p = (f_ + .5 * d) % 1
        q = V((-.16, .16)[d], -1.34 + .55 * max(0, sin(2 * pi * p)) ** 1.0, .72 * cos(2 * pi * p))
        q = lerp(q, V((-.2, .2)[d], -.75 - .25 * d, .15 - .4 * d), ease(.15, .6, lp))
        kaki.append((h + R @ q, .5 * sin(2 * pi * p)))
    badan_bebas(m, T, "zems", h, R, kaki, "kjz", dict(WAJAH_K), daya=1.0, angin=2.0, nod=-.55)
    if not HL.merekam():
        gg = max((denyut(t - .22, t + .22, T) for t in GIGIT), default=0)
        k = -9.0 + 6.2 * gg
        p = jalur_cacing(k, 24, T=T)
        p[:, 0] += 1.1 * _lin(T - .16) * np.exp(-np.arange(24) / 5.0)
        tutup = min((abs(T - t - .03) for t in GIGIT), default=1)
        cacing(m, p, .15 + .85 * ease(.0, .12, tutup), .5)


kejar2 = kejar


@di_efek
def e_kejar(T, eye):
    d = []
    for i, t in enumerate(GIGIT):
        c = V((-1) ** (i + 1) * 2.0, -1.2, .4)
        d += X.pukulan(c, T - t, 1.0, X.EMAS_, None, 22, benih=i, kilat=.4)
    x = _lin(T)
    return d + X.garis_laju(V(x * 3.6, -4, .6), V(x * 3.6, 3, .6), (T * 4) % .3, X.ES_, .9, 14, .22, int(4 * T))


# ------------------------------------------------------------ g12-g16 lambat: di dalam mulut cacing, pedang terhunus; g16 terbelah
LAMBAT["tebas_"] = LAMBAT["mulut_"] = [(g(11.8), 1), (g(12), .5), (g(12.4), .30), (g(15.4), .30), (g(15.7), 1), *_henti(g(16), .22, .10), (G1, 1)]
wu_ = lambda k: waktu("mulut_", g(k))
T_TEBAS = wu_(16)
PGM = Pedang2((wu_(11.5), (-.60, 2.5, -.2), (.45, -.80, -.35)), (wu_(13.0), (-.80, 2.65, .0), (-.2, .6, -.7)), (wu_(15.5), (-.95, 2.55, -.1), (-.75, .25, -.60)), (T_TEBAS - .10, (-.95, 2.35, -.05), (-.85, .05, -.5)), (T_TEBAS, (.05, 1.85, 1.0), (.25, .05, 1)), (T_TEBAS + .10, (.72, 1.60, .60), (.95, -.05, .1)), (T_TEBAS + .8, (.78, 1.5, .5), (.95, -.25, -.1)))


def mulut_(m, T):
    t = T - T_TEBAS
    latar_c(m, T, -7 * (T - wu_(12)) + 20 - 26 * max(0, t), redup=.22 if t < 0 else .12, atas=4, bawah=9)
    a = 1.15 * (T - wu_(12)) / (T_TEBAS - wu_(12))
    h = V(0, 1.1 + .5 * ease(wu_(12), wu_(13), T) + 1.0 * max(0, t), .2)
    R = rot(.6 - .6 * min(1.15, a)) @ tilt(.16)
    ka, D = PGM(T)
    badan_bebas(m, T, "zems", h, R, [(h + R @ V(-.24, -.72, .42), .4), (h + R @ V(.22, -1.12, -.30), -.5)], "mtz", dict(WAJAH_K, marah=.7), ka=ka, ki=(.78, 1.9, .35), jari=(None, "kertas"), lepas=True, arah_alat=D, daya=1.0, angin=1.0, nod=.10, turn=kw(T, (wu_(12), 0), (wu_(15.5), -.45), (T_TEBAS, .15), (T_TEBAS + .1, .45)))
    if HL.merekam():
        return
    k = -3.0 + 2.1 * ease(wu_(12), wu_(15.5), T)
    p = jalur_cacing(k, 24, ayun_=.5)
    if t <= 0:
        cacing(m, p, 1.0 - .22 * ease(wu_(14), wu_(15.6), T), .5)
        if T > wu_(13.4):
            petir(m, h + R @ V(.3, .6, -.3), V(RL - .2, 3.2, -1.2), T, 9, .017, .28)
            petir(m, h + R @ V(-.3, .2, -.3), V(-RL + .2, -.5, -1.4), T + .5, 9, .017, .28)
        return
    for j, q in enumerate(p[1::2]):                                            # ruas-ruas terlepas satu per satu
        x = max(0.0, t - .035 * j)
        s_ = (-1) ** j
        W = putaran(V(2.2 * s_, .8, 1.9 * (-1) ** (j // 2)) * x)[0]
        tabur(m, _ruas_cacing(j % 2), q + V(1.5 * s_ * min(1, 2.5 * x), -3.0 * x - 11 * x * x, .8 * (-1) ** (j // 2) * min(1, 2 * x)), W, 1 - .55 * ease(5, 12, j))
    for b, s_ in ((0, 1), (1, -1)):
        W = putaran(V(-1.6 * s_, .4, .9 * s_) * t)[0]
        tabur(m, _rahang(b), p[0] + V(.6 * s_, 1.5 * t - 10 * t * t, -3.2 * s_ * min(.8, t)), W @ rot(.5) @ tilt(s_ * .8) @ (eye3 if s_ > 0 else rot(pi)))


mulut_2 = mulut_3 = mulut_


@di_efek
def e_mulut_(T, eye):
    t = T - T_TEBAS
    c = V(0, .6, .6)
    d = X.tersedot(V(0, 2.2, .2), T, 4.5, X.ES_, 46, 1.2, benih=3, kuat=.8 * ease(wu_(13), wu_(15), T)) if t < 0 else []
    return d + X.pukulan(c, t, 2.4, X.ES_, None, 46, benih=5, kilat=.5, laju=2.0) + X.cincin_suar(c, t, 20, X.ES_, .5, .05, V(.25, 1, 0)) + X.cincin_suar(c - V(0, 6, 0), t - .08, 20, X.HIJAU_, .55, .04, V(0, 1, 0))


@di_efek
def e_tebas_(T, eye):
    return e_mulut_(T, eye)


# sabetan besar: dua sabit menyala digambar sebagai benda
def tebas_(m, T):
    mulut_(m, T)
    t = T - T_TEBAS
    sabit(m, V(0, .9, .4), np.column_stack((V(1, 0, 0), V(0, 0, 1), V(0, -1, 0))) @ roll(.25), 3.6, t, 3.0, .7, .42, 1.0)


tebas_2 = tebas_


# ------------------------------------------------------------ g17,4-g20: melesat zig-zag di dinding; g20 menendang dasar lift
K_ZIG = (17.5, 18.0, 18.5, 19.0, 19.5)
LAMBAT["zig"] = [(g(17), 1), *_henti(g(20), .25, .10), (G1, 1)]
T_TENDANG = waktu("zig", g(20))


def _zig(T):
    """Letak Zems: dari dinding ke dinding, makin tinggi, sampai dasar lift di y=22."""
    k = [(g(17.0), V(0, -4, .5))] + [(g(q), V((-1) ** i * (RL - .75), 1.5 + 3.9 * i, .6 * (-1) ** (i // 2))) for i, q in enumerate(K_ZIG)] + [(T_TENDANG, V(.0, 21.2 - .6, .0)), (T_TENDANG + 1, V(0, 21, 0))]
    return V(*[kw(T, *[(t, p[j]) for t, p in k]) for j in range(3)]), k


def zig(m, T):
    t = T - T_TENDANG
    latar_c(m, T, 12, atas=7, bawah=4, redup=.12)
    o = V(0, 22.4 + (3 * t + 40 * t * t if t > 0 else -.0), 0)
    atap_luar(m, o, lubang=1.0)
    p, k = _zig(T)
    i = max(0, sum(T >= q for q, _ in k) - 1)
    a, b = k[i][1], k[min(i + 1, len(k) - 1)][1]
    d = unit(b - a + 1e-6)
    tk = ease(T_TENDANG - .16, T_TENDANG - .03, T)
    sisi = -np.sign(a[0]) if abs(a[0]) > .5 else 1
    R = roll(-.75 * sisi * (1 - tk)) @ rot(.5 * sisi) @ tilt(.45 * (1 - tk))
    if tk > .5:                                                                # kaki ke atas: menendang
        R = rot(.4) @ tilt(pi * .92)
    h = p
    kaki = [(h + R @ V(-.18, lerp(-.95, -1.32, tk), .25 * (1 - tk)), .2), (h + R @ V(.18, lerp(-1.20, -1.30, tk), -.30 * (1 - tk)), .2)]
    badan_bebas(m, T, "zems", h, R, kaki, "zgz" if tk <= .5 else "zgw", WAJAH_K, daya=1.0, angin=1.5)
    if not HL.merekam():
        for (t0, a), (t1, b) in zip(k, k[1:]):
            kilat_(m, T, t0, t1, a, b)


def kilat_(m, T, t0, t1, a, b):
    """Jejak petir antara dua pijakan."""
    if t0 < T < t1 + .22:
        u = min(1, (T - t0) / (t1 - t0))
        r = .075 * (1 - max(0, T - t1) / .22) + .008
        for j in range(3):
            petir(m, a + V(0, .25 * j, 0), lerp(a, b, u) + V(0, .25 * j, 0), T + .31 * j, 7, r, .30)


@di_efek
def e_zig(T, eye):
    d = []
    for i, q in enumerate(K_ZIG):
        c = _zig(g(q))[0] + V((-1) ** i * .6, 0, 0)
        d += X.pukulan(c, T - g(q), .75, X.ES_, None, 18, benih=i, kilat=.45) + X.cincin_suar(c, T - g(q), 5, X.ES_, .3, .05, V(1, 0, 0))
    c = V(0, 21.9, 0)
    t = T - T_TENDANG
    return d + X.pukulan(c, t, 2.0, X.ES_, None, 44, benih=8, kilat=.5, laju=1.8) + X.cincin_suar(c, t, 17, X.ES_, .5, .05, V(0, 1, 0)) + X.cincin_suar(c, t - .07, 22, X.EMAS_, .55, .03, V(0, 1, 0))


zig2 = zig3 = zig


def tekan_b(m, T):
    gepeng(m, T, g(20.55), 50, 98, .62, "gp2")


# ------------------------------------------------------------ g22-g24: mengerem tepat di bawah langit-langit lorong
LAMBAT["puncak"] = [(g(21.8), 1), (G1, 1)]
T_PAS = g(23)


def puncak(m, T):
    """Zems berdiri di atap lift; telapaknya menahan langit-langit tepat di lantai 100."""
    u = float(np.clip((T - g(21.9)) / (T_PAS - g(21.9)), 0, 1))
    y = -24 * (1 - u) ** 2.2
    t = T - T_PAS
    y += .10 * exp(-7 * max(0, t)) * sin(26 * max(0, t))
    latar_c(m, T, 20 - 1.2, atas=1, bawah=8, redup=.06)
    o = V(0, y, 0)
    atap_luar(m, o, lubang=1.0)
    yc = LT + .30 + 3.95
    if not HL.merekam():                                                       # langit-langit lorong dengan roda katrol
        kotak(m, V(0, yc + .6, 0), (2 * RL, 1.2, 2 * RL), CAT, 45, eye3, .06)
        for d in (-1,):
            kotak(m, V(0, yc - .12, 2.6 * d), (2 * RL, .35, .5), CAT, KUN, eye3, .05)
        kotak(m, V(0, yc - .05, 0), (1.7, .14, .9), CAT, 21, eye3, .04)
    nk = ease(g(22.45), g(22.8), T) * (1 - ease(g(23.5), g(23.85), T))
    ps = T > T_PAS + .25
    zo = o + V(-.15, LT + .48, .7)
    zems(m, T, zo, .15, "pcz", ka=tuple(lerp(V(-.30, 1.63, .15), V(-.42, 3.35, .30), nk)) if nk > 0 else None, jari=("kertas", None), arah=(V(0, .35, 1), None) if nk > .4 else (None, None), telapak=(V(0, 1, 0), None) if nk > .4 else (None, None), bob=-.10 * hantam(t, .5), nod=-.35 * nk, daya=1.0 - ease(g(23.45), g(23.8), T), angin=1.8 * (1 - u), rasa=dict(WAJAH_K, lirik=(0, .5 * nk)))


@di_efek
def e_puncak(T, eye):
    t = T - T_PAS
    c = V(-.5, LT + 4.0, 1.0)
    return X.pukulan(c, t, 1.0, X.ES_, None, 26, benih=3, kilat=.4) + X.cincin_suar(c, t, 9, X.ES_, .45, .05, V(0, 1, 0)) + (percik_rel(T, V(0, 0, 0), .8) if g(22.2) < T < T_PAS else [])


BIDIKAN_JATUH_B = [
    bidik("tembus", [(G0, (3.2, LT + 8.0, 3.3), (.5, LT + .6, 0), 62, 8), (g(.9), (2.6, LT + 6.9, 3.6), (.4, LT + 3.0, 0), 62, 3), (g(1.65), (2.9, LT + 6.2, 3.9), (.2, LT + 2.0, 0), 62, -2)], "samping1", (0, LT, 0)),
    bidik("rem", [(g(1.65), (3.3, LT + 5.3, 3.6), (-3.1, LT + 4.9, .4), 60, -5), (g(2.1), (2.6, LT + 5.2, 3.7), (-3.2, LT + 5.0, .4), 58, -3), (g(2.9), (2.3, LT + 5.1, 3.7), (-3.2, LT + 4.9, .4), 58, 0)], "samping1", (0, LT, 0)),
    bidik("rem2", [(g(2.9), (3.5, LT + 12.0, 3.5), (-1.3, LT + 2.2, .2), 62, 7), (g(4.1), (3.3, LT + 10.0, 3.6), (-1.4, LT + 2.6, .2), 60, 2), (g(4.7), (3.3, LT + 9.7, 3.6), (-1.4, LT + 2.6, .2), 60, 1)], "samping1", (0, LT, 0)),
    bidik("bangun", [(g(4.7), (1.2, 4.5, 2.6), (.1, -22, .1), 66, -8), (g(6.35), (.6, 2.2, 1.8), (.05, -24, .05), 62, 4)], "samping1", (0, -10, 0)),
    bidik("tarik", [(g(6.35), (3.6, LT + 2.6, 3.7), (-1.9, LT + 3.5, .2), 64, 4), (g(7), (3.5, LT + 2.8, 3.7), (-1.8, LT + 3.7, .2), 64, 2), (g(7.55), (3.4, LT + 3.4, 3.7), (-1.5, LT + 5.4, .2), 64, -3)], "samping1", (0, LT, 0)),
    bidik("tekan_a", [(g(7.55), (.15, 1.25, 5.9), (.10, 1.9, 0), 58, -5), (g(8.2), (.12, 1.15, 5.2), (.10, 1.8, 0), 58, 3)], "dalam"),
    bidik("kejar", [(g(8.2), (.3, 9.6, 3.4), (.0, -.8, .3), 64, -6), (g(9.1), (-.2, 8.9, 3.2), (.0, -.6, .3), 64, 5), (g(10.1), (.3, 8.4, 3.4), (.0, -.4, .3), 64, -5)], "samping1", (0, 0, 0)),
    bidik("kejar2", [(g(10.1), (3.6, 4.6, 3.7), (-.9, -.6, .2), 70, 9), (g(11), (3.5, 4.2, 3.7), (-.6, -.3, .2), 68, 4), (g(12), (3.3, 4.6, 3.7), (-.3, .2, .2), 66, 0)], "samping1", (0, 0, 0)),
    bidik("mulut_", [(g(12), (2.9, 4.6, 3.6), (.0, 1.5, .1), 58, 7), (g(13.7), (.4, 4.3, 4.1), (.0, 1.6, .1), 56, 0)], "samping1", (0, 0, 0)),
    bidik("mulut_2", [(g(13.7), (-1.4, 2.7, 3.7), (-.05, 2.35, .2), 50, -5), (g(15.3), (-.7, 2.8, 3.2), (-.05, 2.45, .2), 48, 0)], "samping1", (0, 0, 0)),
    bidik("tebas_", [(g(15.3), (3.4, 3.0, 3.8), (-.1, 1.4, .0), 62, 5), (g(15.95), (3.3, 2.9, 3.8), (-.1, 1.3, .0), 60, 3)], "samping1", (0, 0, 0)),
    bidik("tebas_2", [(g(15.95), (1.7, 8.6, 3.6), (.0, .6, .1), 60, -6), (g(16.5), (1.5, 9.6, 3.6), (.0, .0, .1), 64, 0), (g(17.3), (1.3, 11.0, 3.6), (.0, -3, .1), 66, 4)], "samping1", (0, 0, 0)),
    bidik("zig", [(g(17.3), (.4, 10.5, 3.9), (.0, 1.0, .0), 64, 7), (g(18.3), (-.2, 13.5, 3.8), (.0, 5.2, .0), 64, -5), (g(18.9), (.0, 15.0, 3.8), (.0, 8.0, .0), 64, 3)], "samping1", (0, 6, 0)),
    bidik("zig2", [(g(18.9), (1.6, 6.0, 3.6), (-.1, 16.5, .0), 66, 5), (g(19.9), (1.9, 15.0, 3.7), (.0, 21.0, .0), 62, 2), (g(20.55), (2.1, 16.0, 3.8), (.0, 23.0, .0), 66, -2)], "samping1", (0, 18, 0)),
    bidik("tekan_b", [(g(20.55), (-.30, .75, 4.6), (.10, 1.9, 0), 64, 6), (g(21.9), (-.25, .80, 5.2), (.10, 2.3, 0), 64, -2)], "dalam"),
    bidik("puncak", [(g(21.9), (3.2, LT + 1.9, 3.7), (-.3, LT - 9, .3), 66, 4), (g(22.35), (3.1, LT + 1.9, 3.7), (-.3, LT - 1, .4), 66, 3), (g(23), (2.9, LT + 1.9, 3.75), (-.3, LT + 2.75, .5), 66, 2), (G1 + .06, (2.1, LT + 2.0, 3.75), (-.25, LT + 2.75, .6), 60, 0)], "samping1", (0, LT, 0)),
]
