# ############################################################ keadaan bangunan menurut detik cerita
T_GER0 = f(11.75)                                                              # gerbang mulai rebah sesudah satu tiangnya dikapak
JEJAK_TIANG = {1: (f(4.15), "tumbang", 1.2, (0, 1, 0), (.9, .5)), 2: (f(18.1), "tumbang", 1.6, (0, 1, 0), (-.9, .2))}
T_AULA = f(23.45)
UTUH_LAGI = T_TUTUP + .62


def bangunan(m, n, T, lewat=()):
    """Semua bangunan menurut yang sudah terjadi pada detik cerita T di adegan n."""
    if HL.merekam():
        return
    w = lambda t: waktu(n, t)
    baru = n in ("awal", "setahun") or T < F0 - .5
    for j in range(len(TIANG)):
        if j in lewat:
            continue
        q = None if baru else JEJAK_TIANG.get(j)
        if q and T > w(q[0]):
            tiang(m, j, T - w(q[0]), q[2], q[3], q[1], q[4])
        else:
            tiang(m, j)
    if "gerbang" not in lewat:
        gerbang(m, -1 if baru else T - w(T_GER0))
    if "aula" not in lewat:
        aula(m, -1 if baru else T - w(T_AULA))


# ############################################################ pembuka dan penutup: satu adegan yang disambung di detik 0
GD = V(0, 0, 5.8)                                                              # tempat Gorr mendarat
ZA = V(0, 0, 0)
LO0, LO1 = -2.2, T_DARAT                                                       # lompatan Gorr: puncak jauh di belakang, mendarat di depan
A_SEAM, A_BUKA = T_TUTUP - .06 - LAMA, T_PUNGGUNG + .05


YA0 = .72                                                                      # arah hadap Zems di gambar pembuka; di belakangnya langit dan tiang
AA = rot(YA0)


def letak_lompat(T):
    """Gorr melayang turun di belakang Zems (gambar pembuka)."""
    return AA @ V(kw(T, (-1.3, 3.4), (0, .95), (1.5, .80)), kw(T, (-1.3, 19), (-.9, 11.5), (-.4, 5.6), (0, 4.35), (1.5, 3.25)), kw(T, (-1.3, -17), (-.4, -5.4), (0, -4.3), (1.5, -3.6)))


def gorr_lompat(m, T, id, o=None):
    """Gorr di udara: kapak terangkat dua tangan di atas kepala, lutut menekuk."""
    o = letak_lompat(T) if o is None else o
    A = rot(YA0)
    kaki = [(o + SG * (A @ V(-.36, .46 + .03 * sin(3 * T), .40)), None, A @ tilt(.35)), (o + SG * (A @ V(.34, .06 + .03 * sin(3 * T + 1), -.30)), None, A @ tilt(.75))]
    gorr(m, T, o, YA0, id, D=(-.68, .74, -.08), tebas=(.60, .60, .5), ka=(-.98, 2.30, .78), dua=True, jarak=-.72, feet=kaki, lean=.22, bob=0, nod=.30, rasa=dict(marah=.95, mata=1.1, buka=.9 + .1 * sin(20 * T), senyum=.4))


def awal(m, T):
    """Zems di depan, wajahnya jelas; Gorr melompat turun dari langit di belakangnya."""
    h = kw(T, (-3.0, .0), (-1.9, .0), (-1.62, .25), (-1.45, .25), (-1.20, .0), (9, .0))
    seting(m, T, hari=h)
    NYALA[0] = 1.0
    if T < -1.52:                                                              # sebelum malam lewat: masih reruntuhan
        bangunan(m, "ruin", 99)
        bekas_semua(m)
    else:
        bangunan(m, "awal", 0)
    zems(m, T, ZA, YA0, "aw", turn=.03 * sin(1.1 * T), rasa=dict(mata=.82, lirik=(.0, .04), senyum=.0))
    if T > -1.15 or HL.merekam():
        gorr_lompat(m, T, "ag")


awal2 = awal


# ############################################################ "loses his powers": garis biru di pedang habis
def padam_(T):
    """Garis biru berkedip lalu padam."""
    if T < T_PADAM:
        return 1.0 - .35 * (abs(sin(31 * T)) > .8) * (T > T_PADAM - .6)
    return .0


def punggung(m, T):
    seting(m, T)
    bangunan(m, "awal", 0)
    u = float(np.clip((T - T_PADAM) / .80, 0, 1))
    NYALA[0], ISI_JAM[0] = (padam_(T), 1.0) if T < T_PADAM else (0.0, 1 - u ** .8)
    zems(m, T, ZA, 0.0, "pg", turn=-.55 * ease(T_PADAM + .25, T_PADAM + .6, T), nod=.05, rasa=dict(mata=.9, lirik=(-.5, 0)))


punggung2 = punggung


@di_efek
def e_punggung(T, eye):
    c = ZA + V(-.75, 2.9, -.42)
    return X.pukulan(c, T - T_PADAM, .30, X.ES_, None, 14, benih=3, kilat=.3)


# ############################################################ mencoba menjentik: hanya asap kecil
def jentik(m, T):
    seting(m, T)
    bangunan(m, "awal", 0)
    NYALA[0], ISI_JAM[0] = 0.0, isi_menit(T)
    u = ease(T_JENTIK - .55, T_JENTIK - .20, T)
    s = ease(T_JENTIK - .03, T_JENTIK + .05, T)
    j = lerp(np.array((.15, .38, .12, .10, .22)), np.array((1, .25, .1, .08, .7)), s)
    lk = ease(T_JENTIK + .28, T_JENTIK + .42, T)
    zems(m, T, ZA, .0, "jt", ka=tuple(lerp(V(-.76, 1.75, .55), V(-.92, 2.18, .70), u)), jari=(tuple(j), None), arah=(V(.12, 1, .15), None), telapak=(V(.4, .1, 1), None), turn=-.16 * lk, rasa=dict(mata=.95 + .12 * lk, marah=.2 * (1 - lk), alis=.35 * lk, senyum=-.25 * lk, lirik=(-.7 * u, .05)))


@di_efek
def e_jentik(T, eye):
    t = T - T_JENTIK
    c = ZA + V(-.93, 2.52, .80)
    return X.debu_(c, t, .24, T, 2, (1.7, 1.75, 2.0, .9), 9) if t > 0 else []


# ############################################################ "For exactly one minute.": garis mulai terisi dari ujung sarung; bayangan membesar
def semenit(m, T):
    seting(m, T)
    bangunan(m, "awal", 0)
    NYALA[0], ISI_JAM[0] = 0.0, max(.06, isi_menit(T)) + .05 * ease(4.9, 5.2, T)
    zems(m, T, ZA, 0.0, "sm", turn=.0, rasa=dict(mata=.9))


def _bayang_bulat(m, c, r, kuat=1.0):
    """Bayangan gelap di ubin: cakram pipih."""
    a = np.linspace(0, 2 * pi, 41)[None]
    s = np.array([.01, 1.0])[:, None]
    q = np.stack((c[0] + s * r * np.sin(a), 0 * s * a + .035, c[2] + s * r * np.cos(a)), 2)
    m.add(q, UBIN_K, 7, np.broadcast_to(V(0, 1, 0), q.shape), q)


def membesar(m, T):
    """Dari atas: bayangan membesar di sekitar Zems, ia mendongak."""
    seting(m, T)
    bangunan(m, "awal", 0)
    NYALA[0], ISI_JAM[0] = 0.0, isi_menit(T)
    u = ease(T_BAYANG, T_DARAT - .1, T)
    if not HL.merekam():
        _bayang_bulat(m, V(0, 0, 1.2 * u), .5 + 4.4 * u ** 1.6)
    d = ease(T_BAYANG + .45, T_BAYANG + .75, T)
    zems(m, T, ZA, 0.0, "mb", nod=-.62 * d, rasa=dict(mata=.9 + .35 * d, marah=0, alis=.5 * d, lirik=(0, .8 * d), senyum=-.2 * d))


# ############################################################ Gorr mendarat
T_TUNJUK = mulai("zems i crossed the world to fight you") + 2.66
LAMBAT["darat"] = [(T_DARAT - .5, 1), *_henti(T_DARAT, .35, .07), (99, 1)]


def darat(m, T):
    seting(m, T)
    bangunan(m, "awal", 0)
    NYALA[0], ISI_JAM[0] = 0.0, isi_menit(T)
    td = waktu("darat", T_DARAT)
    t = T - td
    g1, g2 = ease(.34, .72, t), ease(.55, .80, t)
    b = bicara(T, *U["zems i crossed the world to fight you"][:2])
    if t < 0:
        o = V(0, max(0, 46 * -t * (1 + .2 * -t)), GD[2])
        gorr_d = dict(feet=[(o + SG * V(-.5, .25, -.2), None, rot(pi) @ tilt(.3)), (o + SG * V(.5, .1, .1), None, rot(pi) @ tilt(.3))], lean=.15, bob=-.1)
    else:
        o = GD
        gorr_d = dict(feet=[(o + SG * V(.46, 0, -.18), None), (o + SG * V(-.46, 0, .10), None)], lean=.62 * (1 - g1) - .06 * g1, bob=-.62 * (1 - g1) * min(1, t / .06 + .2))
    tj = ease(T_TUNJUK - .05, T_TUNJUK + .16, T)                                # menunjuk tepat di "fight you"
    D = lerp(V(-.95, .42, .35), V(-.42, 1, .10), g1)
    ka = lerp(V(-1.02, 1.15, .50), V(-.95, 1.72, .55), g1)
    gorr(m, T, o, pi, "dg", D=D, tebas=lerp(V(.5, 1, 0), V(1, 0, .2), g1), ka=ka, ki=tuple(lerp(lerp(V(.80, 1.0, .75), V(.98, 1.35, .25), g1), V(.34, 2.12, 1.20), tj)), jari=(None, "tunjuk" if tj > .3 else "batu"), arah=(None, V(-.18, -.28, 1)) if tj > .05 else (None, None), telapak=(None, V(-.4, -1, 0)) if tj > .05 else (None, None), turn=-.18 * (1 - tj) * g1 * sin(2.6 * t) + .10 * tj, rasa=dict(buka=1.05 * b, marah=.85, mata=1.1, senyum=.5), nod=-.45 * (1 - g1), **gorr_d)
    k = .10 * hantam(t, .6)
    zems(m, T, ZA + V(0, k, 0), 0.0, "dz", bob=-.10 * hantam(t, .5), nod=-.30, rasa=dict(mata=1.15, marah=0, alis=.3, lirik=(0, .5)))
    if not HL.merekam() and t > 0:
        for i in range(3):
            debu(m, GD + V(0, .1, 0), t - .03 * i, 3.0 + 1.4 * i, 9, .8, .5)
        serpihan(m, t, GD + V(0, .1, 0), 22, 7, .42, 4, (0, 2, 0), 14)


darat2 = darat3 = darat4 = darat


@di_efek
def e_darat(T, eye):
    t = T - waktu("darat", T_DARAT)
    return X.cincin_suar(GD + V(0, .3, 0), t, 9, X.EMAS_, .4, .05, V(0, 1, 0)) + X.tanah_retak(GD, t, X.EMAS_, 4.2, 1.2)


_a = lambda x, y, z: tuple(AA @ V(x, y, z))
BIDIKAN_AWAL = [
    bidik("awal", [(0, _a(-.30, 1.10, 5.2), _a(.20, 3.62, 0), 68, -3), (T_PUNGGUNG, _a(-.15, 1.2, 4.7), _a(.20, 3.72, 0), 65, -1)]),
    bidik("punggung", [(T_PUNGGUNG, (-1.9, 3.0, -4.6), (-.15, 2.5, 0), 46, 3), (T_PADAM, (-1.55, 2.85, -3.9), (-.15, 2.45, 0), 44, 2), (T_JENTIK - .52, (-1.35, 2.8, -3.6), (-.15, 2.4, 0), 43, 2)]),
    bidik("jentik", [(T_JENTIK - .52, (-.55, 2.6, 4.5), (-.18, 2.42, 0), 46, 0), (4.92, (-.35, 2.55, 3.8), (-.18, 2.42, 0), 44, 0)]),
    bidik("semenit", [(4.92, (1.5, 1.15, -2.5), (.42, 1.30, -.3), 42, -4), (T_BAYANG + .30, (1.0, 1.5, -2.7), (.15, 1.8, -.3), 44, -3)]),
    bidik("membesar", [(T_BAYANG + .30, (1.5, 13.5, 3.2), (0, .8, .6), 50, 8), (T_DARAT - .18, (.6, 11.0, 3.0), (0, 1.2, .4), 50, 0)]),
    bidik("darat", [(T_DARAT - .18, (2.7, .75, -4.4), (-.55, 3.5, 5), 62, 3), (T_DARAT + .03, (2.7, .70, -4.2), (-.55, 3.1, 5), 62, 3), (8.05, (2.5, .9, -3.6), (-.45, 3.8, 5), 60, 2)]),
    bidik("darat2", [(8.05, (2.3, 4.0, .6), (-.1, 5.3, 5.8), 54, 3), (mulai("zems i crossed the world to fight you") + 1.85, (1.6, 4.4, 1.3), (-.05, 5.4, 5.8), 50, 1)]),
    bidik("darat3", [(mulai("zems i crossed the world to fight you") + 1.85, (-11.9, 1.9, 1.9), (0, 3.55, 2.85), 67, -2), (T_TUNJUK - .12, (-11.5, 2.0, 1.9), (0, 3.5, 2.85), 66, -1)]),
    bidik("darat4", [(T_TUNJUK - .12, (1.3, 2.2, .3), (-.55, 4.5, 5.6), 62, 4), (T_TUNJUK + .14, (1.0, 2.5, .7), (-.65, 4.75, 5.6), 62, 5), (T_KINI, (.9, 2.6, .95), (-.65, 4.8, 5.6), 61, 4)]),
]


def e_awal(t, eye):
    return []
