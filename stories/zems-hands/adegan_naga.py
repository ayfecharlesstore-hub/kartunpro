# ############################################################ naga es, lalu satu jari
ZN = P4                                                                        # Zems berdiri di sini
KT = V(.36, 2.02, -1.0)                                                        # ujung jari saat menjentik, terhadap Zems (dunia)
LAMBAT.update(naga=[(31.0, 1), (T_JENTIK - .02, 1), (T_JENTIK + .03, .22), (T_JENTIK + .22, .22), (T_JENTIK + .32, 1), (T_BUKA - .02, 1), (T_BUKA + .06, .34), (T_BUKA + .55, .40), (T_BUKA + 1.0, 1.0), (49, 1.0)])


def salju_turun(m, T, kuat=1.0, angin=0.0, n=70):
    """Butir salju di sekitar kamera. angin 0..1 = badai: melesat mendatar."""
    if HL.merekam() or kuat <= .02:
        return
    N = int(n * kuat * (1 + 2.2 * angin))
    q = np.random.default_rng(77).random((6, 300))[:, :N]
    L = np.array([[26.0], [16.0], [26.0]])
    v = np.stack((1.0 * np.sin(6 * q[3]) + 15 * angin, -(1.1 + .8 * q[4]) - 5 * angin, .6 * np.cos(9 * q[3]) + 11 * angin))
    e = np.asarray(m.eye, float)[:, None]
    p = (q[:3] * L + v * T - e) % L - .5 * L + e + np.array([[.25], [0], [.25]]) * np.sin(1.3 * T + 6 * q[5])
    ok = (np.linalg.norm(p - e, axis=0) > 2.2) & (p[1] > 0)
    u = (.030 + .030 * q[5]) * (1 + .6 * angin)
    s = np.stack((u, u, u), 1)
    R = np.broadcast_to(eye3, (N, 3, 3))
    tabur(m, butir_salju(), p.T[ok], R[ok], s[ok])


@lru_cache(None)
def butir_salju():
    from benda import Cetakan
    return Cetakan(lambda g_: bola(g_, V(0, 0, 0), V(1, 1, 1), SALJU_, eye3, 0, 0, 7, 5))


def garis_biru(m, z, L, h, w, y0=.0):
    """Sabetan tipis tegak di bidang x = 0 yang melaju ke -z: bulan sabit yang dilihat dari belakang hanya segaris."""
    u = np.linspace(-1, 1, 15)
    d = z + L * u * u
    t = L * .55 * (1 - u * u) ** .7
    y = y0 + h * (u + 1) / 2
    for x in (-1, 1):
        q = np.stack([np.stack((0 * u + x * w * e, y, d + t * k), 1) for k, e in ((0, .15), (.35, 1), (1, .05))], 1)
        n = np.broadcast_to(V(x, 0, 0), q.shape)
        m.add(q if x < 0 else q[:, ::-1], CAHAYA, 1.0, n if x < 0 else n[:, ::-1], q, False)
    for a, b in zip(range(14), range(1, 15)):
        m.rod(V(0, y[a], d[a]), V(0, y[b], d[b]), .8 * w, CAHAYA, 1.0, 7)


def _naga(T):
    """Sikap naga pada detik cerita T; membeku di tempat sejak terkena."""
    C = lambda t: waktu("naga", t)
    A, KN = C(T_NAGA), C(T_KENA)
    t = min(T, KN)
    naik = kw(t, (A, 0), (A + .55, .42), (A + 1.25, 1), (99, 1))
    serbu = kw(t, (C(36.2), 0), (C(37.2), .55), (KN, .55))
    raung = kw(t, (C(T_RAUNG2) - .5, .12), (C(T_RAUNG2) - .1, .10), (C(T_RAUNG2) + .15, 1), (C(T_RAUNG2) + .9, .95), (C(37.2), .35), (KN - .2, .75), (KN, .70))
    lurus = ease(C(38.2), KN, t)
    tk = lerp(np.array(N_.SIKAP["tegak"], float), np.array(N_.SIKAP["lurus"], float), lurus)
    tk = lerp(tk, np.array(N_.SIKAP["lurus"], float) + np.array([[0, 0, 0], [0, 0, 0], [0, -.2, .4], [0, -.7, 1.3], [0, -1.3, 2.0]]), serbu)
    return dict(titik=tk, o=N_.ON - V(0, 84 * (1 - naik) + 90 * (1 - naik) ** 3, 0), arah=V(.10 * sin(1.2 * t) * (1 - lurus), lerp(-.10 + .45 * denyut(C(T_RAUNG2) - .5, C(T_RAUNG2) + .8, t), -.55, serbu), 1), buka=raung,
                sayap=lerp(-1.35 + 1.70 * naik, .22, lurus) + .10 * sin(1.7 * t) * (1 - lurus) + .25 * denyut(C(T_RAUNG2) - .2, C(T_RAUNG2) + 1.0, t), nyala=raung, T=t)


def naga_(m, T):
    """Naga utuh, retak, lalu terbelah dua."""
    if HL.merekam():
        return
    C = lambda t: waktu("naga", t)
    if T < C(T_NAGA) - .05:
        return
    if T < C(T_BUKA):
        q = _naga(T)
        N_.naga(m, q.pop("T"), **q, retak=kw(T, (C(T_KENA), 0), (C(T_KENA) + .12, .25), (C(T_BUKA) - .05, 1), (99, 1)))
    else:
        N_.belah(m, "kena", (T - C(T_BUKA)) * 1.35)


def _pose_kena(m, b):
    q = _naga(999)
    N_.naga(m, q.pop("T"), **q, retak=1.0, catat=b)


N_.POSE["kena"] = _pose_kena


def garis_naga(m, u):
    """Garis biru memanjat badan naga dari tanah sampai tanduknya."""
    q = _naga(999)
    f_ = PchipInterpolator(np.linspace(0, 1, 5), q["titik"])
    X_ = N_.ON + N_.SK * f_(np.linspace(0, 1, 14)) + V(0, 0, 1) * (N_.SK * np.interp(np.linspace(0, 1, 14), [0, .25, .6, 1], [2.3, 1.7, 1.2, 1.0]))[:, None]
    p = np.concatenate(([N_.ON + V(0, 0, 44), N_.ON + V(0, 8, 34)], X_))
    n = max(2, int(np.ceil(u * len(p))))
    for a, b in zip(p[:n], p[1:n]):
        m.rod(a * V(0, 1, 1), b * V(0, 1, 1), .55, CAHAYA, 1.0, 7)


def naga(m, T):
    """Vorna memanggil naga; Zems mengeluarkan satu tangan dan menjentik sekali."""
    C = lambda t: waktu("naga", t)
    J, W, KN, BK = C(T_JENTIK), C(T_LEWAT), C(T_KENA), C(T_BUKA)
    TK, PT = C(T_TONGKAT), C(T_PATAH)
    nm, rk = getattr(m, "shot", ""), HL.merekam()
    badai = .92 * ease(TK, C(35.7), T)
    buka = .62 * ease(BK - .02, BK + 2.2, T) ** .8 if T > BK - .02 else 0
    if T > C(T_BUKA + 4.4):
        badai, buka = 0, 0                                                     # sesudah awan habis: langit bersih
    d = kw(T, (C(38.05), 0), (C(38.45), 1), (C(g(9)), 1), (C(g(9.8)), 0))
    seting(m, T, .34 * badai * (1 - ease(BK, BK + .5, T)) + .22 * denyut(J - .12, J + .5, T), .10 * exp(-abs(T - J) / .03), tuple(ZN + KT), badai, buka)
    angin = badai * (1 - ease(BK, BK + .15, T))
    salju_turun(m, T, 1.0, .55 * angin)
    naga_(m, T)
    # Zems
    ptr = ease(C(32.2), C(33.2), T)                                            # berbalik menghadap naga
    v = max(bicara(T, *map(C, U["fine"][:2])), bicara(T, *map(C, U["one hand"][:2])))
    r = kw(T, (C(37.80), 0), (C(38.15), .30), (J - .10, 1), (C(g(8)), 1), (C(g(9.2)), 0))
    tk = ease(J - .012, J + .012, T)
    ka = lerp(V(-.30, 1.63, .15), V(-.36, 2.02, .92), r) + V(-.42 * sin(pi * min(1, r)), 0, .10 * sin(pi * min(1, r)))
    jr = tuple(lerp(np.array((.10, .30, .10, .10, .22)), np.array((1, .15, .08, .08, .55)), tk))
    dor = exp(-max(0, T - J) / .10) * (T > J)
    zems(m, T, ZN, lerp(2 * pi, pi, ptr), id="zn", ka=tuple(ka + V(0, .05 * dor, -.10 * dor)) if r > .002 else None, jari=(jr, None), arah=(V(.05, .12 + .4 * (1 - r), 1), None), telapak=(V(.25, -.95, .1), None),
         daya=float(d), angin=min(1, .75 * angin + d), lean=.04 * r - .06 * dor, nod=.10 * denyut(C(36.95), C(37.5), T), rasa=dict(buka=.55 * v, mata=.70, marah=.25 + .25 * d, alis=-.35, lirik=(0, .35 * ease(C(35), C(35.5), T) * (1 - r))))
    # Vorna
    U1, U2 = U["his hands never moved"], U["dragon"]
    b = max(bicara(T, *map(C, U1[:2])), bicara(T, *map(C, U2[:2])))
    tj = ease(C(31.75), C(32.0), T) * (1 - ease(C(33.1), C(33.4), T))
    ak = kw(T, (C(33.30), 0), (C(33.62), 1), (TK - .10, 1), (TK, 0), (99, 0))
    puas = ease(C(34.6), C(35.2), T) * (1 - ease(W - .02, W + .06, T))
    kaget = ease(W, W + .10, T)
    ngeri = ease(C(g(9)), C(g(9.6)), T)
    embus = denyut(W - .03, W + .55, T)
    Vo.KINI.update(miring=1.0 * kaget * (1 if T > W else 0), mengembang=.8 * angin * puas + 1.0 * embus)
    turun_ = ease(C(g(15.0)), C(g(16.0)), T)
    patah = T >= PT
    ka_ = lerp(V(-.98, 1.55, .42), V(-.86, 2.70, .55), ak)
    D = lerp(V(-.30, 1, .10), V(-.10, 1, .22), ak)
    ol = VF + V(0, ALAS * (1 - ease(C(g(15.0)) - .05, C(g(16.0)) - .05, T)), 0)
    getar = .02 * sin(43 * T) * ngeri
    ratu(m, T, ol + V(getar, 0, 0), .10 * (1 - kaget) + .22 * denyut(W, W + .8, T), id="vn", ka=tuple(ka_), D=D, nyala=max(ak, puas * .8) * (1 - kaget), tongkat=True if rk else not patah,
         ki=tuple(lerp(lerp(V(.56, 1.52, .22), V(.55, 2.05, .95), tj), lerp(V(.90, 2.75, .45), V(.42, 2.35, .62), ngeri), max(puas * (1 - kaget), ngeri))), jari=(None, "tunjuk" if tj > .5 else "kertas" if puas > .3 or ngeri > .3 else None),
         arah=(None, V(.0, -.10, 1) if tj > .5 else None), telapak=(None, V(0, -1, 0) if tj > .5 else None), lean=.10 * tj - .16 * puas - .12 * embus + .05 * ngeri, nod=-.22 * puas * (1 - kaget),
         rasa=dict(buka=max(b, .75 * denyut(C(34.9), C(36.6), T), .45 * kaget), marah=1.0 * (1 - kaget) * (1 - .4 * puas), senyum=.8 * puas - .2 * kaget, mata=1 + .25 * tj + .45 * kaget, sedih=.95 * kaget, tawa=0, lirik=(0, -.3 * tj)))
    if patah and not rk:                                                       # setengah tongkat masih di tangan, kepalanya jatuh
        c = LETAK["titik"][0] if LETAK.get("titik") else ol
        A_ = rot(.10)
        Vo.tongkat_es(m, c, A_ @ unit(D), T, 0, "bawah")
        x = T - PT
        y0 = (c + A_ @ unit(D) * .55)[1] - ol[1]
        ty = np.sqrt(2 * y0 / 14)
        w = min(x, ty)
        q_ = c + V(-.75 * w, -7 * w * w + (.16 * abs(sin(pi * min(1, (x - ty) / .25))) * (x < ty + .25) if x > ty else 0) - (ALAS * turun_ * 0), .55 * w)
        Vo.tongkat_es(m, q_, roll(1.75 * w / ty) @ A_ @ unit(D), T, 0, "atas")
    alas_es(m, 1 - turun_)
    debu(m, VF, T - C(g(15.3)), 3.0, 14, 1.1, .5)
    # salju longsor saat naga bangkit
    if not rk:
        for j in range(12):
            for s in (-1, 1):
                debu(m, N_.ON + V(s * (6 + 5 * (j % 5)), 2, 40 - 3 * j), T - C(T_NAGA) - .11 * j, 26 + 4 * (j % 3), 8, 2.6, .55)
        for j in range(16):
            debu(m, N_.ON + V((-1) ** j * (8 + 5 * (j % 5)), 2, 26 - 3 * (j % 4)), T - BK - 1.25 - .13 * j, 30 + 4 * (j % 3), 8, 2.6, .55)
    if J < T < KN and not rk:                                                  # garis biru melesat
        z = float(kw(T, (J, ZN[2] - 1.0), (W, VF[2] + .4), (KN, N_.ON[2] + 44)))
        h = float(kw(T, (J, .8), (J + .10, 3.2), (W, 7.5), (KN, 34)))
        garis_biru(m, z, .8 + .10 * h, h, .035 + .0045 * h)
        m.rod(V(0, .03, ZN[2] - 1.2), V(0, .03, z), .05, CAHAYA, 1.0, 6)
    if KN <= T < BK + .10 and not rk:
        garis_naga(m, ease(KN, BK - .06, T))


for _i in range(2, 16):
    globals()[f"naga{_i}"] = naga


@di_efek
def e_naga(T, eye):
    C = lambda t: waktu("naga", t)
    J, W, KN, BK = C(T_JENTIK), C(T_LEWAT), C(T_KENA), C(T_BUKA)
    k = ZN + KT + V(0, .05, -.10)
    kl = k + .5 * unit(k - np.asarray(eye, float))
    d = X.dinding_kejut(VF + V(0, ALAS, 0), T - C(T_TONGKAT), X.UNGU_, 9.0, 2.4, .6) + X.cincin_suar(VF + V(0, ALAS + .2, 0), T - C(T_TONGKAT), 8.0, X.UNGU_, .5, .05, V(0, 1, 0))
    d += X.pukulan(kl, T - J, 1.0, X.ES_, None, 34, benih=1, kilat=.5, laju=1.8) + X.cincin_suar(k, T - J, 3.2, X.ES_, .30, .05, V(0, 0, -1)) + X.cincin_suar(k + V(0, 0, -1.2), T - J - .03, 4.6, X.ES_, .34, .04, V(0, 0, -1))
    if C(38.1) < T < J:
        d += X.tersedot(kl, T, 1.2, X.ES_, 26, 2.2, benih=3, kuat=ease(C(38.15), C(38.5), T))
    d += X.pukulan(N_.ON + V(0, 10, 44), T - KN, 26.0, X.ES_, None, 60, benih=4, kilat=.6, laju=2.6)
    d += X.pukulan(N_.ON + V(0, 62, 30), T - BK, 40.0, X.ES_, None, 70, benih=6, kilat=.6, laju=2.4) + X.cincin_suar(N_.ON + V(0, 50, 20), T - BK, 80.0, X.ES_, .8, .03)
    d += X.pukulan(VF + V(-.9, ALAS + 2.6, .5), T - C(T_PATAH), .7, X.UNGU_, None, 16, benih=9, kilat=.4)
    return d


def _fz(e, q, o=ZN, lebih=0.0):
    """Titik lihat digeser ke jarak Zems supaya ia paling tajam; lebih = beberapa satuan di belakangnya."""
    e, q = np.array(e, float), np.array(q, float)
    return tuple(e + unit(q - e) * (lebih + np.linalg.norm(e - o - V(0, 2.2, 0))))


_e1, _e2, _e3 = (-1.7, .9, 3.4), (-1.5, 1.0, 2.8), (-1.2, 1.2, 2.2)
_b1, _b2, _b3 = (-1.2, .9, 3.2), (-1.0, 1.0, 3.9), (-.6, 1.3, 5.2)
_NG = (0, 25, -70)
BIDIKAN_NAGA = [
    bidik("naga", [(31.72, (-1.5, 4.5, -14.4), (-2.7, 6.0, -21.5), 50, -5), (32.4, (-1.7, 4.8, -15.0), (-2.7, 6.1, -21.5), 47, -2), (33.36, (-1.9, 5.0, -15.4), (-2.7, 6.1, -21.5), 45, 0)], "siang", (-2, 0, -20), 24, .16),
    bidik("naga2", [(33.32, (.9, 3.5, -17.0), (-2.7, 6.2, -21.5), 58, 8), (T_TONGKAT - .08, (.7, 3.6, -16.6), (-2.8, 6.4, -21.5), 58, 4), (T_TONGKAT + .06, (1.0, 3.9, -16.0), (-2.8, 5.8, -21.5), 60, 0), (34.42, (1.1, 4.1, -15.7), (-2.8, 5.9, -21.5), 60, -1)], "siang", (-2, 0, -20), 24, .07),
    bidik("naga3", [(34.38, _e1, _fz(_e1, _NG), 62, -5), (35.0, _e2, _fz(_e2, _NG), 62, -2), (35.68, _e3, _fz(_e3, (0, 27, -70)), 61, 1)], "siang", (0, 0, -8), 32, .10),
    bidik("naga4", [(35.64, (44, 30, -26), (3, 50, -94), 60, 7), (T_RAUNG2 + .1, (40, 29, -30), (3, 53, -94), 59, 3), (36.90, (30, 26, -30), (2, 50, -92), 60, -2)], "siang", (0, 0, -60), 60, .10),
    bidik("naga5", [(36.86, (.9, 2.4, -9.2), (0, 2.75, -4.6), 38, 4), (37.3, (.6, 2.5, -8.8), (0, 2.75, -4.6), 36, 1), (37.84, (.4, 2.55, -8.6), (0, 2.75, -4.6), 35, 0)], "siang_", (0, 0, -5), 20, .16),
    bidik("naga6", [(37.80, (3.1, 1.7, -7.2), (.35, 1.75, -4.8), 42, -5), (38.3, (2.8, 1.8, -7.4), (.35, 1.95, -5.0), 40, -2), (38.66, (2.5, 1.9, -7.6), (.32, 2.05, -5.2), 38, 0)], "siang_", (0, 0, -5), 20, .16),
    bidik("naga7", [(38.62, (1.8, 2.3, -7.7), (.30, 2.12, -5.4), 41, 5), (T_JENTIK, (1.6, 2.25, -7.4), (.28, 2.12, -5.5), 39, 2), (T_JENTIK + .08, (2.1, 2.4, -7.7), (.25, 2.15, -5.5), 43, -2), (g(.62), (2.3, 2.5, -7.8), (.2, 2.2, -5.4), 44, -3)], "siang_", (0, 0, -5), 20, .05),
    bidik("naga8", [(g(.60), (3.0, 4.4, -16.4), (-2.0, 5.6, -21.4), 54, 5), (T_LEWAT, (2.8, 4.5, -16.0), (-2.1, 5.7, -21.4), 54, 1), (g(1.62), (2.7, 4.6, -15.8), (-2.2, 5.8, -21.4), 53, -2)], "siang", (-1, 0, -20), 24, .06),
    bidik("naga9", [(g(1.60), (3.5, 5, -14), (0, 24, -80), 74, 7), (T_KENA, (3.8, 5, -12), (0, 31, -90), 74, 2), (g(2.95), (3.8, 6, -14), (0, 40, -95), 72, -3)], "siang", (0, 0, -60), 60, .07),
    bidik("naga10", [(g(2.92), (9, 46, -12), (0, 51, -90), 48, -6), (g(3.5), (6, 45, -14), (0, 52, -90), 45, 0), (T_BUKA + .02, (4, 45, -15), (0, 52, -90), 44, 4)], "siang", (0, 0, -60), 60, .08),
    bidik("naga11", [(T_BUKA - .01, _b1, _fz(_b1, _NG, lebih=9), 62, 3), (g(6), _b2, _fz(_b2, (0, 27, -70), lebih=9), 62, 0), (g(8.3) + .02, _b3, _fz(_b3, (0, 28, -70), lebih=9), 60, -2)], "siang", (0, 0, -8), 32, .12),
    bidik("naga12", [(g(8.3), (1.9, 2.0, -9.4), (.05, 2.0, -4.6), 44, -4), (g(9.3), (1.4, 2.1, -9.1), (.05, 2.0, -4.6), 43, -1), (g(10.4) + .02, (1.1, 2.2, -8.9), (0, 2.1, -4.6), 42, 1)], "siang_", (0, 0, -5), 20, .18),
    bidik("naga13", [(g(10.4), (-1.2, 4.9, -15.6), (-2.7, 6.1, -21.5), 48, 4), (T_PATAH, (-1.4, 5.0, -15.9), (-2.7, 6.0, -21.5), 46, 1), (g(14.4) + .02, (-1.2, 4.6, -15.0), (-2.7, 5.4, -21.5), 50, -1)], "siang", (-2, 0, -20), 24, .16),
    bidik("naga14", [(g(14.4), (1.6, 1.2, -12.4), (-2.4, 3.6, -21.5), 56, 5), (g(15.3), (1.4, 1.1, -12.8), (-2.4, 2.6, -21.5), 56, 1), (48.22, (1.2, 1.2, -13.4), (-2.4, 1.9, -21.5), 54, -1)], "siang", (-2, 0, -20), 24, .14),
]
