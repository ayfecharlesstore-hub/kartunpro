# ############################################################ di dalam lift: letak tetap keduanya
ZP, VP = V(-1.42, 0, .72), V(.72, 0, -.34)
A_SEAM, A_BUKA = T_PULANG + .62 - LAMA, T_KILAS + .05
T_LIRIK1 = .55


def nomor_lift(T):
    """Lantai yang tertera menurut detik video."""
    if T < T_TAHU:
        return "1"
    k = [(T_TAHU, 2), (T_OH, 7), (T_ANGKA, 11), (T_TIDAK, 13)]
    return str(int(np.interp(T, [a for a, _ in k], [b for _, b in k])))


def awal(m, T):
    """Pembuka dan penutup: berdua berdesakan, menatap lurus. Satu kejadian, disambung di detik 0."""
    seting(m, T)
    ruang(m, "lobi")
    lift(m, depan=1.0, nomor="1")
    lk = ease(T_LIRIK1, T_LIRIK1 + .14, T)                                     # keduanya saling melirik
    lv = ease(-.62, -.44, T)                                                   # Vorg melirik lebih dulu: sudah terlihat di gambar sampul
    zems(m, T, ZP, .10, "az", turn=.05 * lk, rasa=dict(mata=.86, lirik=(.85 * lk, .28 * lk), marah=.25 + .25 * lk))
    vorg(m, T, VP, -.06, "av", lean=-.02, turn=-.16 * lv, nod=.10 + .05 * lv, rasa=dict(lirik=(-.85 * lv, -.40 * lv), marah=.55 + .2 * lv + .15 * lk, senyum=-.25, alis=-.1))
    if lk > .5 and not HL.merekam():                                           # petir kecil di antara kedua tatapan
        a, b = ZP + V(.50, 3.30, .55), VP + V(-.72, 4.75, .95)
        c = .5 * (a + b) + V(-.05, .05, .1)
        petir(m, a, c, T, 5, .026, .10, CAHAYA, 1.0)
        petir(m, b, c, T + .4, 5, .026, .10, NYALA_K, 1)


@di_efek
def e_awal(T, eye):
    c = V(-.33, 4.1, .9)
    return X.suar_diam(c, .55 + .10 * sin(31 * T), X.EMAS_, .55, 1, 3 * T) if T > T_LIRIK1 + .1 else []


# ############################################################ kilasan: tinju bertemu di ruang takhta, lalu puncak menara meledak
def duel(m, T, t, id, daya=1.0):
    """t = detik sejak kedua tinju bertemu (negatif: melesat mendekat). Zems dari +x, Vorg dari -x."""
    u = ease(-.34, .02, t)
    c = XT + V(0, 3.15, 3)
    md = ease(.02, .30, t)
    zo = c + V(lerp(4.7, 1.02, u) + .25 * md, -2.15 + .30 * sin(pi * u), .05)
    vo = c + V(lerp(-5.6, -1.72, u) - .30 * md, -3.15, .12)
    pk = ease(-.16, .0, t)
    zems(m, T, zo, -pi / 2 - .22, id + "z", ka=tuple(lerp(V(-.75, 1.75, -.35), V(-.05, 2.16, .98), pk)), ki=(.55, 1.55, -.30), jari=("batu", "batu"), arah=(V(0, 0, 1), None), telapak=(V(0, -1, 0), None), lean=.34, turn=lerp(-.35, -.10, pk), daya=daya, feet=[(zo + V(.85, .25, .22), None, rot(-pi / 2) @ tilt(.7)), (zo + V(-.25, .0, -.24), None)], rasa=WAJAH_K)
    vorg(m, T, vo, pi / 2, id + "v", ka=tuple(lerp(V(-.85, 1.85, -.30), V(-.05, 1.95, 1.06), pk)), ki=(.75, 1.45, -.25), jari=("batu", "batu"), arah=(V(0, 0, 1), None), telapak=(V(0, -1, 0), None), lean=.30, turn=lerp(-.40, .35, pk), feet=[(vo + V(-1.25, .0, .45), None), (vo + V(.65, 0, -.45), None)], bob=-.10, rasa=dict(WAJAH_L))
    return c


def e_duel(t, c, kuat=1.0):
    d = X.pukulan(c, t, 1.5 * kuat, X.EMAS_, None, 36, benih=4, kilat=.55, laju=1.8) + X.cincin_suar(c, t, 15 * kuat, X.ES_, .5, .05, V(1, 0, 0)) + X.cincin_suar(c, t - .05, 20 * kuat, X.MAWAR_, .6, .03)
    return d + X.tanah_retak(c * V(1, 0, 1), t, X.EMAS_, 5.0 * kuat, 1.6)


def lantai_takhta(m, t=-1.0):
    """Lantai ruang takhta; t = detik sejak jebol."""
    if HL.merekam():
        return
    if t <= 0:
        _lantai_utuh(m)
        return
    _lantai_pecah(m, t)


def takhta(m, t=-1.0):
    if not HL.merekam():
        tabur(m, Mn.takhta_(), V(0, 0, 0), eye3)
        lantai_takhta(m, t)


@lru_cache(None)
def _lt_utuh():
    return Bentuk(lambda q: Mn._pelat(q, XT + V(-17, 0, 22), V(34, 0, 0), V(0, 0, -38), 8, 9, 9))


def _lantai_utuh(m):
    tabur(m, _lt_utuh(), V(0, 0, 0), eye3)


PK = XT + V(0, 0, 3)                                                           # pusat lubang
RL_ = 5.6


@lru_cache(None)
def _lt_pecah():
    """Lantai berlubang, dan keping-kepingnya."""
    q = np.random.default_rng(11)
    a = np.linspace(0, 2 * pi, 49)
    r = RL_ * (1 + .10 * np.sin(5 * a + 1) + .07 * np.sin(11 * a))

    def luar(m):
        w = np.linspace(0, 1, 6)[:, None]
        x, z = np.sin(a), np.cos(a)
        k = np.minimum(17 / np.maximum(1e-6, np.abs(x)), np.where(z > 0, 19, 19) / np.maximum(1e-6, np.abs(z)))
        R = lerp(r, k, w)
        p = np.stack((PK[0] + R * x, 0 * R, PK[2] + R * z), 2)
        m.add(p[::-1], RUANG_K, 8, np.broadcast_to(V(0, 1, 0), p.shape), p[::-1], False)
        b = np.stack((np.stack((PK[0] + r * x, 0 * a, PK[2] + r * z), 1), np.stack((PK[0] + r * x, 0 * a - 1.1, PK[2] + r * z), 1)))
        for s in (1, -1):
            m.add(b[:, ::s], CAT, 45, None, None, False)
    keping = []
    for i in range(22):
        b, d = 2 * pi * i / 22 * 2.4, RL_ * np.sqrt((i + .5) / 22) * .93
        keping.append((PK + V(d * sin(b), -.25, d * cos(b)), q.uniform(-1, 1, 3), q.uniform(.75, 1.35)))
    return Bentuk(luar), keping


@lru_cache(None)
def _keping(j):
    q = np.random.default_rng(80 + j)

    def g_(m):
        n = 7
        a = np.sort(q.uniform(0, 2 * pi, n)) * 0 + np.linspace(0, 2 * pi, n + 1)[:-1] + q.uniform(-.25, .25, n)
        r = q.uniform(.8, 1.25, n)
        p = np.stack((r * np.sin(a), 0 * a, r * np.cos(a)), 1)
        p = np.concatenate((p, p[:1]))
        for s, k, v in ((1, RUANG_K, 8), ):
            t = np.stack((0 * p + V(0, .25, 0), p + V(0, .25, 0)))
            m.add(t, k, v, np.broadcast_to(V(0, 1, 0), t.shape), t, False)
        t = np.stack((p + V(0, .25, 0), p - V(0, .25, 0), 0 * p - V(0, .25, 0)))
        m.add(t, CAT, 45, None, None, False)
        for x, y in zip(p, p[1:]):
            m.rod(x + V(0, .25, 0), y + V(0, .25, 0), .05, 3, 0, 6)
    return Bentuk(g_)


def _lantai_pecah(m, t):
    L, kp = _lt_pecah()
    tabur(m, L, V(0, 0, 0), eye3)
    for i, (c, w, s) in enumerate(kp):
        y = 36.0 * max(0, t - .02 * (i % 5)) ** 2
        if y < 90:
            tabur(m, _keping(i % 5), c - V(0, y, 0), putaran(1.8 * w * min(t, 2))[0], s * 1.15)


LAMBAT["kilas"] = [(T_KILAS - .4, 1), (T_KILAS + .18, 1), (T_KILAS + .24, .32), (T_KILAS + .42, .32), (T_KILAS + .58, 1), (T_KILAS + 1, 1)]
TK_ = waktu("kilas", T_KILAS + .20)


def kilas(m, T):
    t = T - TK_
    seting(m, T, redup=.25)
    takhta(m)
    duel(m, T, t, "kl")
    serpihan(m, t, XT + V(0, .2, 3), 18, 8, .35, 3, (0, 3, 0), 12)


@di_efek
def e_kilas(T, eye):
    return e_duel(T - TK_, XT + V(0, 3.15, 3), .8)


TM_ = T_MENARA + .22
PUNCAK = XM + V(0, 66, 0)


def menara_(m, T):
    """Dari luar: puncak menara meledak biru dan merah."""
    seting(m, T, langit=True)
    if not HL.merekam():
        tabur(m, Mn.luar_(), V(0, 0, 0), eye3)
    t = T - TM_
    serpihan(m, t, PUNCAK, 46, 24, 2.2, 7, (0, 10, 10), 13, lantai=-90, hilang=3)
    serpihan(m, t - .12, PUNCAK - V(0, 8, 0), 26, 20, 1.5, 9, (0, 6, 14), 13, lantai=-90, hilang=3)


@di_efek
def e_menara_(T, eye):
    t = T - TM_
    c = PUNCAK + V(0, 0, 9)
    return X.ledakan_(c, t, 8.5, T, True, 3, True, .25) + X.cincin_suar(PUNCAK, t, 62, X.ES_, .7, .05, V(0, 1, .12)) + X.cincin_suar(PUNCAK, t - .10, 84, X.MAWAR_, .8, .03, V(0, 1, .12)) + X.pukulan(c, t, 9, X.ES_, None, 40, benih=2, kilat=.35, laju=2.5)


# ############################################################ "But first, they have to share an elevator.": sunyi
def sepi(m, T):
    seting(m, T)
    ruang(m, "lobi")
    lift(m, depan=1 - ease(T_SEPI + .55, T_SEPI + 1.50, T), nomor="1", tanpa=("depan",) if T > T_SEPI + 1.55 else ())
    kd = denyut(T_SEPI + .95, T_SEPI + 1.25, T)
    zems(m, T, ZP, .10, "sz", rasa=dict(mata=.80 * (1 - .9 * kd), marah=.1, alis=-.2))
    vorg(m, T, VP, -.06, "sv", nod=.10, bob=.012 * sin(2.2 * T), rasa=dict(marah=.15, senyum=-.15, lirik=(.0, .75 * ease(T_SEPI + 1.3, T_SEPI + 1.5, T)), alis=.3))


sepi2 = sepi


def obrol(m, T):
    """Percakapan canggung; pintu tertutup, keduanya menghadap pintu."""
    b1, b2, b3 = (bicara(T, *U[k][:2]) for k in ("which floor", "that's my floor", "oh you're zems"))
    z1, z2 = (bicara(T, *U[k][:2]) for k in ("one hundred", "i know"))
    seting(m, T)
    lift(m, nomor=nomor_lift(T), tanpa=("pintu_depan", "depan"))
    tj = ease(T_TANYA - .1, T_TANYA + .22, T) * (1 - ease(T_LANTAIKU + .25, T_LANTAIKU + .7, T))                                 # jari melayang di depan tombol
    th = ease(mulai("oh you're zems") + .30, mulai("oh you're zems") + .62, T)  # Vorg menyadari, menoleh pelan lalu cepat kembali
    kb = ease(akhir("oh you're zems") + .05, akhir("oh you're zems") + .22, T)
    th = th * (1 - kb)
    zems(m, T, ZP, .10, "sz", turn=.0, rasa=dict(mata=.80, buka=.75 * (z1 + z2), marah=.1, alis=-.2, lirik=(.75 * ease(T_OH + .55, T_OH + .7, T) * (1 - ease(T_ANGKA + .1, T_ANGKA + .2, T)), .1)))
    vorg(m, T, VP, -.06, "sv", ki=tuple(lerp(V(.74, 1.36, .24), V(.62, 1.95, 1.05), tj)), jari=(None, "tunjuk" if tj > .3 else None), arah=(None, V(.1, .25, 1)) if tj > .05 else (None, None), telapak=(None, V(-1, 0, 0)) if tj > .05 else (None, None),
         turn=.10 * tj - .62 * th, nod=.10 + .22 * th + .10 * tj, rasa=dict(buka=1.0 * (b1 + b2 + b3), marah=.05, alis=.25 + .5 * th, mata=.95 + .22 * th, senyum=.10 - .35 * th - .2 * kb, lirik=(-.55 * ease(T_SERATUS, T_SERATUS + .2, T) * (1 - th), -.25 * tj - .55 * th + .7 * kb)))


obrol2 = obrol3 = obrol4 = obrol5 = obrol


def papan_(m, T):
    """Papan angka: 11, 12, 13, lalu lift berhenti."""
    seting(m, T)
    n = "11" if T < T_ANGKA + .22 else "12" if T < T_ANGKA + .42 else "13"
    k = .05 * exp(-9 * max(0, T - T_ANGKA - .46)) * sin(50 * T) * (T > T_ANGKA + .46)
    lift(m, V(0, k, 0), nomor=n, papan=1 if n == "13" else 0)


def panik(m, T):
    """Vorg menekan tombol tutup berkali-kali; Zems diam saja."""
    b = bicara(T, *U["no not floor thirteen"][:2])
    seting(m, T)
    bu = ease(T_BUKA, T_BUKA + .55, T)
    lift(m, depan=bu, nomor="13", papan=1, tanpa=("depan",))
    m0 = mulai("no not floor thirteen")
    k = ease(m0 + .30, m0 + .55, T)
    pk = k * (.5 + .5 * sin(38 * T))
    zems(m, T, ZP + V(0, 0, .0), .10, "pz", turn=.25 * ease(m0 + .5, m0 + .8, T), nod=-.12 * ease(m0 + .5, m0 + .8, T), rasa=dict(mata=.82, lirik=(.7 * k, .5 * k), marah=0, alis=.1))
    vorg(m, T, VP, lerp(-.06, .30, k), "pv", ki=tuple(lerp(V(.74, 1.9, .6), V(.74, 1.78, 1.00) + V(0, 0, .22) * pk, k)), ka=tuple(lerp(V(-.9, 2.7, .7), V(-.35, 1.9, .95), k)), jari=("kertas", "tunjuk"), arah=(None, V(.15, .05, 1)), telapak=(None, V(-1, 0, 0)), lean=.10 + .10 * k, turn=.16 * k - .25 * ease(m0 + 1.05, m0 + 1.35, T),
         nod=.20 * k, rasa=dict(buka=1.15 * b, mata=1.35, marah=0, alis=.95, sedih=.3, senyum=-.45, lirik=(.5 * k - .9 * ease(m0 + 1.05, m0 + 1.3, T), -.3 * k)))


panik2 = panik


BIDIKAN_AWAL = [
    bidik("awal", [(0, (-.42, 1.95, 6.30), (-.24, 3.30, 0), 63, -2), (T_LIRIK1, (-.44, 2.10, 5.90), (-.28, 3.42, 0), 62, -1), (T_KILAS, (-.46, 2.30, 5.40), (-.36, 3.56, 0), 61, 2)], "dalam"),
    bidik("kilas", [(T_KILAS, tuple(XT + V(1.6, 1.2, -6.6)), tuple(XT + V(-.3, 3.2, 3)), 62, -7), (T_KILAS + .22, tuple(XT + V(1.0, 1.3, -5.6)), tuple(XT + V(-.35, 3.4, 3)), 58, -4), (T_MENARA, tuple(XT + V(.4, 1.6, -6.6)), tuple(XT + V(-.4, 3.6, 3)), 62, -2)], "dalam_", XT),
    bidik("menara_", [(T_MENARA, tuple(XM + V(16, 20, 84)), tuple(XM + V(0, 50, 0)), 52, -6), (T_SEPI, tuple(XM + V(20, 14, 98)), tuple(XM + V(0, 52, 0)), 56, -3)], "luar", XM, 60),
    bidik("sepi", [(T_SEPI, (-.15, 1.9, 8.6), (-.05, 3.20, 0), 62, 0), (T_SEPI + 1.55, (-.12, 2.05, 6.9), (-.05, 3.28, 0), 62, 0)], "dalam"),
    bidik("sepi2", [(T_SEPI + 1.55, (-1.15, 2.75, 4.2), (-.98, 2.62, .7), 50, 0), (T_TANYA, (-1.12, 2.80, 3.8), (-.98, 2.64, .7), 49, 0)], "dalam"),
    bidik("obrol", [(T_TANYA, (.95, 3.55, 4.55), (.85, 4.28, 0), 52, 2), (T_SERATUS, (.88, 3.65, 4.15), (.80, 4.34, 0), 51, 1)], "dalam"),
    bidik("obrol2", [(T_SERATUS, (-1.72, 2.45, 3.5), (-1.30, 2.72, .4), 47, -2), (T_LANTAIKU, (-1.66, 2.5, 3.2), (-1.28, 2.74, .4), 46, -1)], "dalam"),
    bidik("obrol3", [(T_LANTAIKU, (.30, 4.0, 4.1), (.66, 4.42, 0), 50, 3), (T_TAHU, (.34, 4.1, 3.75), (.66, 4.46, 0), 49, 2)], "dalam"),
    bidik("obrol4", [(T_TAHU, (-1.25, 2.3, 3.3), (-1.34, 2.74, .4), 46, 0), (T_OH, (-1.25, 2.4, 3.05), (-1.34, 2.77, .4), 45, 0)], "dalam"),
    bidik("obrol5", [(T_OH, (-.42, 2.7, 5.9), (-.36, 3.58, 0), 57, 0), (T_ANGKA, (-.42, 2.8, 5.5), (-.38, 3.62, 0), 56, 0)], "dalam"),
    bidik("papan_", [(T_ANGKA, (.35, 4.9, -1.2), (.0, 6.45, 1.9), 46, 4), (T_TIDAK, (.25, 5.0, -.9), (.0, 6.48, 1.9), 42, 2)], "dalam_"),
    bidik("panik", [(T_TIDAK, (.55, 3.5, 4.1), (.70, 4.45, 0), 56, -4), (mulai("no not floor thirteen") + .72, (.35, 3.6, 4.4), (.80, 4.25, 0), 60, -2)], "dalam"),
    bidik("panik2", [(mulai("no not floor thirteen") + .72, (-.60, 2.4, 6.5), (-.36, 3.38, 0), 61, 3), (T_MILIKMU - .28, (-.56, 2.5, 6.1), (-.36, 3.42, 0), 61, 1)], "dalam"),
]
