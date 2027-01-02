# ############################################################ lantai 100: ruang takhta
OL = XT + V(0, 0, -16 - LZ - .18)                                              # letak lift di dinding ruang takhta


def tiba(m, T):
    """Pintu terbuka di lantai 100; keduanya melangkah keluar, Vorg masih pusing."""
    seting(m, T)
    takhta(m)
    lift(m, OL, depan=ease(G1 + .22, G1 + .60, T), nomor="100", tanpa=())
    u = T - (G1 + .50)
    for_ = max(0.0, u)
    fz, fv = max(0, u) * 2.1, max(0, u - .10) * 1.75
    TP.jalan(m, T, "zems", OL + V(1.30, 0, .7), 0.0, fz, langkah=.95, id="tiz", rasa=dict(BIASA))
    TP.jalan(m, T, "vorg", OL + V(-.80, 0, .2), 0.0, fv, langkah=1.35, id="tiv", bank=.07 * sin(5 * T), rasa=dict(mata=1.15, marah=0, alis=.5, sedih=.3, senyum=-.35, lirik=(.6 * sin(7 * T), .5 * cos(7 * T))))


ZD, VD = XT + V(5.6, 0, 3), XT + V(-6.3, 0, 3)                                 # tempat berhadapan


def siap(m, T):
    b = bicara(T, *U["ready"][:2])
    seting(m, T)
    takhta(m)
    zems(m, T, ZD, -pi / 2, "spz", nod=.03, rasa=dict(buka=.65 * b, mata=.74, marah=.35, alis=-.3, senyum=.34))
    vorg(m, T, VD, pi / 2, "spv", ka=SIAGA[0], ki=SIAGA[1], jari=("batu", "batu"), rasa=dict(WAJAH_L, buka=0))


def lahir(m, T):
    b = bicara(T, *U["i was born ready"][:2])
    seting(m, T)
    takhta(m)
    m0, m1 = U["i was born ready"][:2]
    k = ease(m0 + .30, m0 + .62, T)
    k2 = ease(m0 + .80, m0 + 1.0, T)
    a = lerp(V(-.20, 1.72, .92), V(-1.10, 2.45, .25), k2)                      # menepuk dada, lalu membuka kedua tangan
    zems(m, T, ZD, -pi / 2, "lhz", rasa=dict(mata=.74, marah=.3))
    vorg(m, T, VD, pi / 2, "lhv", ka=tuple(lerp(V(-.74, 1.5, .5), a, k)), ki=tuple(lerp(V(.74, 1.5, .5), lerp(V(.35, 1.65, .90), V(1.10, 2.45, .25), k2), k)), jari=("batu", "batu"), lean=-.10 * k2, nod=-.16 * k2, bob=.03 * sin(12 * T) * k2, rasa=dict(buka=1.2 * b, mata=1.1, marah=.8, senyum=.45, alis=.1))
    if not HL.merekam() and k2 > .1:                                           # kepalan menyala
        for c in LETAK_TANGAN(m):
            bola(m, c, .46 * k2 + .03 * sin(31 * T), NYALA_K, eye3, .05, 0, 15, 11)


def LETAK_TANGAN(m):
    return []


lahir2 = lahir


@di_efek
def e_lahir(T, eye):
    m0 = U["i was born ready"][0]
    k = ease(m0 + .85, m0 + 1.1, T)
    A = rot(pi / 2)
    d = []
    for s in (-1, 1):
        c = VD + SV * (A @ V(1.10 * s, 2.50, .25))
        d += X.suar_diam(c, (1.15 + .12 * sin(27 * T + s)) * k, X.API_, .9, 1, 2 * T)
    return d + X.cincin_suar(VD + V(0, .4, 0), T - m0 - .95, 11, X.API_, .5, .05, V(0, 1, 0)) + X.tanah_retak(VD, T - m0 - .95, X.API_, 3.6, 1.6)


# ------------------------------------------------------------ tinju bertemu; sunyi; lantai retak; keduanya melihat ke bawah
LAMBAT["tinju_"] = [(T_LARI - .3, 1), *_henti(T_TINJU, .28, .07), (T_RETAK + 2, 1)]
TT_ = waktu("tinju_", T_TINJU)


def tinju_(m, T):
    t = T - TT_
    seting(m, T, redup=.20 * (1 - ease(.1, .4, t)))
    takhta(m)
    duel(m, T, t, "tj", daya=meledak(T, TT_ - .30))
    serpihan(m, t, XT + V(0, .2, 3), 26, 10, .40, 3, (0, 4, 0), 12)


@di_efek
def e_tinju_(T, eye):
    return e_duel(T - TT_, XT + V(0, 3.15, 3), 1.25)


@lru_cache(None)
def _garis_retak():
    """Retakan dari titik tinju, menjalar ke segala arah."""
    q = np.random.default_rng(23)
    out = []
    for i in range(11):
        a = 2 * pi * i / 11 + q.uniform(-.15, .15)
        p = [V(0, 0, 0)]
        for j in range(7):
            a += q.uniform(-.38, .38)
            p.append(p[-1] + V(sin(a), 0, cos(a)) * q.uniform(.65, 1.0))
        out.append(np.array(p))
        b = a + .8
        out.append(np.array([p[3], p[3] + V(sin(b), 0, cos(b)) * .9, p[3] + V(sin(b + .3), 0, cos(b + .3)) * 1.7]))
    return out


def retakan(m, u):
    if HL.merekam() or u <= 0:
        return
    for p in _garis_retak():
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
        h = u * 6.3
        for (a, la), (b, lb) in zip(zip(p, L), zip(p[1:], L[1:])):
            if la < h:
                e = lerp(a, b, min(1, (h - la) / (lb - la)))
                m.rod(PK + a + V(0, -.005, 0), PK + e + V(0, -.005, 0), .050 * (1.25 - .12 * la), CAT, 21, 7)


def retak_(m, T):
    """Diam dengan tinju beradu; garis retak menjalar; keduanya melirik ke bawah."""
    seting(m, T)
    takhta(m)
    t = T - T_RETAK
    lk = ease(.24, .36, t)
    retakan(m, ease(.02, .50, t))
    c = XT + V(0, 3.15, 3)
    zo, vo = c + V(1.27, -3.15, .05), c + V(-2.02, -3.15, .12)
    zems(m, T, zo, -pi / 2 - .35, "rtz", ka=(-.05, 2.16, .98), ki=(.55, 1.55, -.30), jari=("batu", "batu"), arah=(V(0, 0, 1), None), telapak=(V(0, -1, 0), None), lean=.16, turn=-.38, nod=.30 * lk, feet=[(zo + V(.75, 0, .22), None), (zo + V(-.25, 0, -.24), None)], daya=1 - ease(.05, .30, t), rasa=dict(mata=.9 + .1 * lk, marah=.4 * (1 - lk), alis=.3 * lk, lirik=(.1, -.9 * lk)))
    vorg(m, T, vo, pi / 2, "rtv", ka=(-.05, 1.95, 1.06), ki=(.75, 1.45, -.25), jari=("batu", "batu"), arah=(V(0, 0, 1), None), telapak=(V(0, -1, 0), None), lean=.20, turn=.30, nod=.16 + .30 * lk, feet=[(vo + V(-1.25, 0, .45), None), (vo + V(.65, 0, -.45), None)], rasa=dict(buka=.55 * (1 - lk), mata=1.05 + .35 * lk, marah=.7 * (1 - lk), alis=.8 * lk, senyum=-.3 * lk, lirik=(-.1, -.9 * lk)))


# ------------------------------------------------------------ jatuh menembus lantai demi lantai
WARNA_L = (6, 4, 5, 1, 3, 2, 0)


@lru_cache(None)
def _lantai_lubang(v):
    """Lantai berlubang dengan warna satu tema, dilihat saat jatuh."""
    def g_(m):
        a = np.linspace(0, 2 * pi, 41)
        r = RL_ * (1 + .09 * np.sin(5 * a + v) + .06 * np.sin(11 * a))
        w = np.linspace(0, 1, 4)[:, None]
        k = 15 / np.maximum(np.abs(np.sin(a)), np.abs(np.cos(a)))
        R = lerp(r, k, w)
        for y, s in ((.35, 1), (-.35, -1)):
            p = np.stack((R * np.sin(a), 0 * R + y, R * np.cos(a)), 2)[::-s]
            n = np.broadcast_to(V(0, s, 0), p.shape)
            m.add(p, RUANG_K, v, n, p, False)
        b = np.stack([np.stack((r * np.sin(a), 0 * a + y, r * np.cos(a)), 1) for y in (.35, -.35)])
        for s in (1, -1):
            m.add(b[:, ::s], CAT, (36, 97, 79, 24, 22, 32, 45)[WARNA_L.index(v)], None, None, False)
        for y in (.36, -.36):
            q = np.stack((r * np.sin(a), 0 * a + y, r * np.cos(a)), 1)
            for c, d in zip(q, q[1:]):
                m.rod(c, d, .07, 3, 0, 6)
        for s, (x, z, sx, sz) in enumerate(((0, 15, 30, .3), (0, -15, 30, .3), (15, 0, .3, 30), (-15, 0, .3, 30))):
            n = V(-np.sign(x), 0, -np.sign(z))
            e = V(0, 0, 1) if x else V(1, 0, 0)
            o = V(x, .35, z) - 15 * e
            c = np.cross(V(0, 1, 0), n)
            _pl = Mn._pelat
            _pl(m, V(x, .35, z) - 15 * np.cross(V(0, 1, 0), n), 30 * np.cross(V(0, 1, 0), n), V(0, 7.3, 0), v, 7, 5)
    return Bentuk(g_)


def tumpukan(m, y0=0.0, n=9, atas=0):
    """Lantai-lantai berlubang di bawah ruang takhta; y0 = geseran."""
    if HL.merekam():
        return
    k0 = int(np.floor(y0 / 8.0))
    for i in range(k0 - atas, k0 + n):
        if i < 0:
            continue
        v = WARNA_L[i % 7]
        y = -8.0 * (i + 1) + y0
        tabur(m, _lantai_lubang(v), PK + V(0, y, 0), eye3)
        if v == 4:
            setan(m, PK + V(-7.3, y + 2.75, 1.5), rot(pi / 2), "biru", .92, 1, (-.95, 1.3, .3), (.95, 1.3, .3), (-.4, -1.0, .1), (.4, -1.0, .1))
            tabur(m, bak_(), PK + V(-7.3, y + .35, 1.5), rot(pi / 2))
        if v == 5:
            setan(m, PK + V(7.2, y + 1.9, .5), rot(-pi / 2), "kantor", 1.05, 2, (-.86, .22, .98), (1.02, -.75, .25), cangkir=True)
        if v in (0, 1):
            for j, x in enumerate((-7.2, 7.2)):
                setan(m, PK + V(x, y + 1.9, -2.0 + 3 * j), rot(-np.sign(x) * pi / 2), ("hijau", "yeti")[v], 1.0, 1, (-1.0, 1.4, .4), (1.0, 1.4, .4))


def jatuh_badan(m, T, y, id, gerak=1.0, telentang=False):
    """Keduanya jatuh berhadapan, tinju masih beradu, wajah datar lalu panik."""
    a = sin(17 * T) * gerak
    hz, hv = PK + V(1.35, y + HZ + .2, .05), PK + V(-1.95, y + HZ * SV, .12)
    Rz, Rv = rot(-pi / 2) @ tilt(.12), rot(pi / 2) @ tilt(.10 + .04 * a)
    if telentang:                                                              # jatuh telentang, muka menghadap kamera di atas
        hz, hv = PK + V(1.50, 1.5 + .15 * sin(5 * T), -.9), PK + V(-1.10, .6 + .15 * sin(4 * T + 1), -1.5)
        Rz, Rv = rot(pi + .12 * sin(3 * T)) @ tilt(-1.02), rot(pi + .10 * sin(2.3 * T)) @ tilt(-1.02 + .05 * a)
    badan_bebas(m, T, "zems", hz, Rz, [(hz + Rz @ V(-.20, -1.05, .30), .3), (hz + Rz @ V(.20, -1.20, -.10), .2)], id + "z", dict(mata=.80, marah=0, alis=.0, lirik=(0, -.3)), ka=(-.30, 1.63, .15) if gerak > .5 else (-.05, 2.16, .98), ki=(.30, 1.63, .15), angin=1.8 * gerak, jari=("batu", "batu"))
    badan_bebas(m, T, "vorg", hv, Rv, [(hv + Rv @ (SV * V(-.34, -1.02, .30 + .3 * a)), .2), (hv + Rv @ (SV * V(.34, -1.02, .30 - .3 * a)), .2)], id + "v", dict(buka=.25 + .8 * gerak, mata=1.45, marah=0, alis=.95, sedih=.3, senyum=-.5), ka=(-1.0, 2.5 + .4 * a, .35), ki=(1.0, 2.5 - .4 * a, .35), jari=("kertas", "kertas"))


def jebol(m, T):
    """Dari atas: lantai runtuh, sesaat keduanya masih di udara, lalu jatuh."""
    t = T - T_JEBOL
    seting(m, T)
    takhta(m, t + .01)
    tumpukan(m, 0.0, 8)
    jatuh_badan(m, T, -17 * max(0, t - .14) ** 1.7, "jb", ease(.10, .2, t))


@di_efek
def e_jebol(T, eye):
    return X.cincin_suar(PK + V(0, .2, 0), T - T_JEBOL, 12, X.BAJA_, .35, .04, V(0, 1, 0))


def jatuh_(m, T):
    """Kamera ikut jatuh; lantai-lantai melesat ke atas, penghuninya menonton."""
    t = T - T_JEBOL - .34
    seting(m, T)
    tumpukan(m, 62 * t + 6, 9, 2)
    jatuh_badan(m, T, 0.0, "jh", telentang=True)
    if not HL.merekam():
        L, kp = _lt_pecah()
        for i, (c, w, s) in enumerate(kp):
            q = c + V(0, -2.5 - 5 * ((i * .37) % 1) + 6 * ((i * .61) % 1), 0)
            if (abs(q[0] - XT[0]) > 3.0 or q[2] - 3 > 2.6) and q[1] < 1.5:
                tabur(m, _keping(i % 5), q, putaran(1.8 * w * (t + 1))[0], .55 * s)


@di_efek
def e_jatuh_(T, eye):
    d = []
    for j in range(3):
        d += X.garis_laju(PK + V(0, -9, 0), PK + V(0, 11, 0), (T * 3.3 + .33 * j) % .34, X.BAJA_, 4.5, 18, .24, j + int(3.3 * T))
    return d


# ############################################################ lantai 1: "Stairs?" "It's a hundred floors!"
ZL, VL = V(1.55, 0, 8.4), V(-1.15, 0, 9.0)
ATAP_L = 10.5


@lru_cache(None)
def _puing():
    """Gundukan pecahan lantai di lobi."""
    def g_(m):
        q = np.random.default_rng(31)
        for i in range(34):
            a, d = q.uniform(0, 2 * pi), q.uniform(1.2, 4.6)
            s = q.uniform(.25, .75)
            c = V(.1 + d * sin(a), .5 * s, 9.2 + .75 * d * cos(a))
            if (abs(c[0] - ZL[0]) < .8 and c[2] < 8.9) or (abs(c[0] - VL[0]) < 1.6 and c[2] < 9.2) or c[2] < 7.2:
                continue
            tabur(m, _bongkah(i % 3), c, putaran(q.uniform(-3, 3, 3))[0], s)
    return Bentuk(g_)


def lobi_(m, T):
    seting(m, T)
    ruang(m, "lobi")
    if not HL.merekam():
        tabur(m, _puing(), V(0, 0, 0), eye3)
    t = T - T_DARAT
    b = bicara(T, *U["stairs"][:2])
    k = bicara(T, *U["it's a hundred floors"][:2])
    jt = max(0.0, -t)
    y = 30 * jt
    im = hantam(t, .6)
    tj = ease(mulai("stairs") - .12, mulai("stairs") + .14, T) * (1 - ease(T_KELUH + .6, T_KELUH + 1.0, T))
    zems(m, T, ZL + V(0, y, 0), pi + .15, "lbz", feet=[(ZL + V(.17, y, .02), None), (ZL + V(-.17, y, -.04), None)], bob=-.28 * im, lean=.10 * im, turn=.28 * ease(mulai("stairs") - .1, mulai("stairs") + .15, T), ka=tuple(lerp(V(-.30, 1.63, .15), V(-.80, 2.05, .30), tj)) if tj > .01 else None, jari=("jempol_", None) if tj > .3 else None, arah=(V(-.3, 1, -.35), None) if tj > .2 else (None, None), telapak=(V(.9, .1, .3), None) if tj > .2 else (None, None), rasa=dict(buka=.65 * b, mata=.78, marah=.0, alis=.05, lirik=(.55 * ease(mulai("stairs") - .1, mulai("stairs") + .1, T), .15)))
    g1 = ease(T_KELUH - .05, T_KELUH + .25, T)
    v0 = VL + V(0, y * 1.0, 0)
    kl = abs(sin(7.5 * T)) * g1
    vorg(m, T, v0, pi - .18, "lbv", bob=-1.02 - .10 * im, lean=-.10 + .22 * g1, feet=[(v0 + V(.95, .18, -2.25), None, rot(pi - .18) @ tilt(-.75)), (v0 + V(-.75, .18, -2.35), None, rot(pi - .18) @ tilt(-.75))],
         ka=tuple(lerp(V(-.95, .62, -.15), V(-.85, 1.75 + .25 * kl, .75), g1)), ki=tuple(lerp(V(.95, .62, -.15), V(.85, 1.75 + .25 * kl, .75), g1)), jari=("kertas", "kertas"), telapak=(V(0, .6, 1), V(0, .6, 1)) if g1 > .3 else (None, None), turn=-.30 * ease(mulai("stairs"), mulai("stairs") + .25, T) * (1 - .5 * g1), nod=-.05 + .12 * g1,
         rasa=dict(buka=1.1 * k, mata=1.05 - .2 * (1 - g1) + .25 * g1, marah=.2 * g1, alis=.3 + .4 * g1, sedih=.55, senyum=-.55, lirik=(-.5 * (1 - g1), .1)))
    for j, x in enumerate((-2.2, 0, 2.2)):
        debu(m, V(x, .1, 9.0), t - .02 * j, 3.0, 10, 1.0, .5)
    serpihan(m, t, V(.1, .3, 9.6), 22, 6, .30, 12, (0, 3, 3), 13, jaga=(V(1.55, 2.8, 8.4), V(-1.15, 3.0, 8.8), V(.2, 2.0, 8.5)))


lobi_2 = lobi_


def kembali(m, T):
    """Dari belakang: keduanya berjalan masuk ke lift yang sama."""
    t = T - T_PULANG
    seting(m, T)
    ruang(m, "lobi")
    lift(m, depan=ease(T_PULANG - .25, T_PULANG + .12, T), nomor="1")
    TP.jalan(m, T, "zems", V(-1.10, 0, 5.3), pi, 2.0 * t, langkah=1.0, id="kbz2", rasa=dict(BIASA))
    TP.jalan(m, T, "vorg", V(.72, 0, 5.9), pi, 1.7 * t, langkah=1.4, id="kbv2", nod=.28, lean=.10, rasa=dict(sedih=.5))


_x = lambda x, y, z: tuple(XT + V(x, y, z))
BIDIKAN_AKHIR = [
    bidik("tiba", [(G1 + .06, _x(-.5, 1.5, -8.6), _x(.15, 3.1, -16), 60, 4), (T_SIAP, _x(-.4, 1.7, -7.2), _x(.15, 3.1, -14.5), 60, 1)], "dalam", XT + V(0, 0, -14)),
    bidik("siap", [(T_SIAP, _x(2.1, 2.35, 2.2), _x(5.6, 2.76, 3.0), 46, -4), (T_LAHIR, _x(2.5, 2.45, 2.3), _x(5.6, 2.80, 3.0), 45, -2)], "samping2", XT),
    bidik("lahir", [(T_LAHIR, _x(-1.3, 2.4, 1.9), _x(-6.3, 4.15, 3.0), 50, 4), (mulai("i was born ready") + .72, _x(-1.7, 2.5, 2.0), _x(-6.3, 4.25, 3.0), 50, 3)], "samping1", XT),
    bidik("lahir2", [(mulai("i was born ready") + .72, _x(.9, 1.0, 1.0), _x(-6.3, 3.9, 3.0), 56, -5), (T_LARI, _x(.3, 1.1, 1.2), _x(-6.3, 4.0, 3.0), 56, -3)], "samping1", XT),
    bidik("tinju_", [(T_LARI, _x(1.6, 1.5, -12.6), _x(-.4, 3.1, 3), 62, -6), (T_TINJU, _x(1.2, 1.3, -6.6), _x(-.35, 3.3, 3), 58, -3), (T_RETAK, _x(.9, 1.5, -7.4), _x(-.35, 3.4, 3), 62, 0)], "dalam_", XT),
    bidik("retak_", [(T_RETAK, _x(.2, 4.4, -5.8), _x(-.30, 2.4, 3), 56, 0), (T_JEBOL, _x(.1, 4.8, -5.4), _x(-.30, 2.2, 3), 56, 0)], "dalam_", XT),
    bidik("jebol", [(T_JEBOL, _x(1.6, 15.5, -4.2), _x(-.2, 0, 3.2), 56, 7), (T_JEBOL + .42, _x(1.0, 13.5, -2.6), _x(-.2, -4, 3.2), 58, -4)], "dalam_", XT),
    bidik("jatuh_", [(T_JEBOL + .42, _x(.3, 11.0, 1.4), _x(.05, 0, 2.6), 62, -8), (T_DARAT - .04, _x(-.2, 9.6, 1.5), _x(.05, 0, 2.6), 62, 7)], "dalam_", XT),
    bidik("lobi_", [(T_DARAT - .04, (.5, 1.8, 1.6), (.35, 2.2, 9), 60, -5), (T_DARAT + .18, (.5, 2.1, 2.0), (.40, 2.2, 9), 58, -1), (T_KELUH, (.5, 2.3, 2.3), (.42, 2.25, 9), 57, 0)], "dalam_", (0, 0, 9)),
    bidik("lobi_2", [(T_KELUH, (-.6, 2.1, 4.7), (-1.0, 2.75, 9), 52, 4), (T_PULANG, (-.7, 2.3, 4.2), (-1.0, 2.85, 9), 51, 1)], "dalam_", (0, 0, 9)),
    bidik("kembali", [(T_PULANG, (-.35, 2.6, 14.5), (-.10, 3.1, 2), 58, 2), (A_SEAM + LAMA, (-.45, 2.6, 13.0), (-.12, 3.2, 0), 57, 0)], "dalam", (0, 0, 5)),
    bidik("awal9", [(A_SEAM + LAMA, (-.50, 2.3, 12.4), (-.15, 3.5, 0), 56, 0), (LAMA - .75, (-.44, 1.95, 7.2), (-.24, 3.32, 0), 62, -2), (LAMA, (-.42, 1.95, 6.30), (-.24, 3.30, 0), 63, -2)], "dalam"),
]
awal9 = awal
