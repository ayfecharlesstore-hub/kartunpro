# ############################################################ sesudah gurun terbelah: cahaya Zems menghapus bayangannya
OP = V(-9.0, 0, -3.0)                                                          # tempat mereka di sisi kiri jurang, tidak tertutup bayangan pilar
YO = -.35                                                                      # sumbu: Zems di sisi -z lokal, menghadap bayangannya
AO = rot(YO)
ZO, BO = OP + AO @ V(0, 0, -2.3), OP + AO @ V(0, 0, 1.2)
_o = lambda x, y, z: tuple(OP + AO @ V(x, y, z))


def sisa(m, T, redup=0.0, nyala=.35):
    seting(m, T, celah=2.6, nyala=nyala, redup=redup)
    pilar_semua(m, T)
    tanpa_bayang(m)


KH = float(mulai("the light"))


def larut_(T):
    """Seberapa banyak bayangan yang sudah terhapus cahaya."""
    return .50 * ease(G1 + .1, KH + .2, T) + .22 * ease(KH + .2, T_PADAM, T) - .72 * ease(T_PADAM + .12, T_PADAM + 1.0, T)


def cahaya(m, T):
    """"The light! I'm fading!": ia menutupi matanya, tubuhnya berlubang-lubang."""
    b = max(bicara(T, *U["the light"][:2]), bicara(T, *U["i'm fading"][:2]))
    p = ease(T_PADAM - .03, T_PADAM + .10, T)
    sisa(m, T, .30 * (1 - p), .35 + .4 * (1 - p))
    t2 = mulai("i'm fading") - .12
    w = ease(t2, t2 + .18, T)                                                  # melihat tangannya sendiri yang hilang
    gt = .02 * sin(55 * T) * (1 - p)
    bayangan(m, T, BO, YO + pi, "ch", larut=max(0.0, larut_(T)), ka=tuple(lerp(V(-.16, 2.92, .86), V(-.50, 2.30, .92), w) + V(gt, 0, 0)), ki=tuple(lerp(V(.78, 1.95, .55), V(.48, 2.18, .95), w) + V(0, gt, 0)), jari=("kertas", "kertas"), arah=(lerp(V(.5, .8, .1), V(.1, 1, .1), w), lerp(V(.3, .9, .2), V(-.1, 1, .1), w)), telapak=(lerp(V(0, .1, 1), V(.2, 0, -1), w), lerp(V(0, .1, 1), V(-.2, 0, -1), w)), lean=-.20 + .10 * w, bob=-.10, nod=.14 * w,
             rasa=dict(buka=1.1 * b, sedih=.9, mata=1.25, senyum=-.8, lirik=(.5 * sin(8 * T) * w, -.3 * w)))
    zems(m, T, ZO, YO, "cz", daya=1 - p, **PD)


cahaya2 = cahaya


@di_efek
def e_cahaya(T, eye):
    if T > T_PADAM:
        return []
    c = ZO + V(0, 1.9, 0)
    return X.suar_diam(c, 3.4 + .2 * sin(9 * T), X.ES_, .30) + X.tersedot(BO + V(0, 1.8, 0), -T, 2.4, X.UNGU_, 26, .9, benih=5, kuat=.8)


# ------------------------------------------------------------ Zems melihatnya, lalu mematikan cahayanya sendiri
def padam(m, T):
    p = ease(T_PADAM - .02, T_PADAM + .12, T)
    sisa(m, T, .30 * (1 - p), .35 + .4 * (1 - p))
    lk = ease(T_PADAM - .38, T_PADAM - .18, T)
    d = (1 - p) * (1 - .25 * abs(sin(30 * T)) * ease(T_PADAM - .12, T_PADAM, T))
    zems(m, T, ZO, YO, "pz", daya=d, turn=.0, nod=.04 * lk, rasa=dict(mata=.92, marah=.1 * (1 - lk), alis=.25 * lk, senyum=.5 * (1 - lk)), **PD)
    bayangan(m, T, BO, YO + pi, "pb3", larut=max(0.0, larut_(T)), lean=-.1)


@di_efek
def e_padam(T, eye):
    c = ZO + V(0, 1.9, 0)
    return X.suar_diam(c, 3.0, X.ES_, .22) if T < T_PADAM else X.cincin_suar(c, .42 - (T - T_PADAM), 5.0, X.ES_, .45, .03) if T < T_PADAM + .40 else []


# ############################################################ "You were winning. Why stop?"
def kenapa(m, T):
    b = bicara(T, *U["you were winning why stop"][:2])
    sisa(m, T)
    t2 = mulai("you were winning why stop") + .98
    w = ease(t2 - .12, t2 + .12, T)
    bayangan(m, T, BO, YO + pi, "kn", larut=max(0.0, larut_(T)), ka=tuple(lerp(V(-.52, 1.45, .25), V(-.86, 1.92, .55), w)), ki=tuple(lerp(V(.52, 1.45, .25), V(.86, 1.92, .55), w)), jari=(None if w < .5 else "kertas",) * 2, arah=(lerp(V(0, -1, .2), V(-.85, .5, .15), w), lerp(V(0, -1, .2), V(.85, .5, .15), w)), telapak=(V(0, .5, 1) * w + V(.5, 0, -.5) * (1 - w), V(0, .5, 1) * w + V(-.5, 0, -.5) * (1 - w)), bob=-.05, turn=-.10 + .16 * w, bank=.06 * w,
             rasa=dict(buka=.9 * b, sedih=.55 - .2 * w, mata=1.15, senyum=-.3))
    zems(m, T, ZO, YO, "kz", **PD)


# ############################################################ "Same time tomorrow?"
def besok(m, T):
    b = bicara(T, *U["same time tomorrow"][:2])
    sisa(m, T)
    s = ease(T_BESOK, T_BESOK + .35, T)
    u = ease(akhir("same time tomorrow") - .30, akhir("same time tomorrow") + .05, T)
    zems(m, T, ZO, YO, "bz", ka=tuple(lerp(V(-.30, 1.63, .15), V(-.20, 2.02, 1.10), u)) if u > 0 else None, jari=("batu", None), arah=(V(.1, .1, 1), None) if u > .2 else (None, None), telapak=(V(.3, -1, 0), None) if u > .2 else (None, None), rasa=dict(buka=.5 * b, mata=.90, marah=0, alis=.05, senyum=.25 + .65 * s), bank=.05 * s)
    bayangan(m, T, BO, YO + pi, "bb", rasa=dict(mata=1.1, sedih=.2))


# ############################################################ "Deal.": kepalan bertemu kepalan
TS5 = mulai("deal") + .04                                                      # kedua kepalan bersentuhan
SB = 1.40                                                                      # jarak tiap badan ke tengah


def sepakat(m, T):
    a, c, _ = U["deal"]
    b = bicara(T, a, c)
    sisa(m, T)
    u = ease(TS5 - .22, TS5, T)
    v = ease(TS5 + .10, TS5 + .32, T)
    dr = ease(c - .02, c + .18, T)                                             # lalu menunjuk, pura-pura galak

    def fn(g_, r, ekstra=0.0):
        ka = lerp(lerp(V(-.55, 1.75, .45), V(-.02, 2.02, SB - .16), u), V(-.35, 1.9, .70), v)
        if ekstra:
            ka = lerp(ka, V(-.24, 2.20, 1.02), ekstra)
        return tampil(g_, T, "zems", V(0, 0, -SB), 0.0, id="sp5" + ("b" if By.MODE[0] else "z"), ka=tuple(ka), jari=("tunjuk" if ekstra > .5 else "batu", None), arah=(V(.05, .05, 1), None), telapak=(V(.3, -1, 0), None), lean=.06 * u * (1 - v) + .10 * ekstra, rasa=r)
    rz, rb = dict(BIASA, mata=.90, marah=0, senyum=.80), dict(buka=.9 * b, senyum=.9 * (1 - dr), mata=1.05, marah=.75 * dr)
    if HL.merekam():
        fn(m, rz)
        By.MODE[0] = True
        fn(m, rb, dr)
        By.MODE[0] = False
        return
    o = OP + AO @ V(0, 0, -.5)
    sub = Mesh()
    sub.materials, sub.uniforms, sub.air, sub.eye = m.materials, m.uniforms, None, AO.T @ (np.asarray(m.eye, float) - o)
    fn(sub, rz)
    tempel(m, sub, o, AO)
    By.gambar(m, lambda g_: fn(g_, rb, dr), 0.0, o=o, R=AO @ RPI)


@di_efek
def e_sepakat(T, eye):
    c = OP + AO @ V(0, 1.98, -.5)
    return X.pukulan(c, T - TS5, .28, X.EMAS_, None, 12, benih=6, kilat=.2) + X.cincin_suar(c, T - TS5, 2.0, X.EMAS_, .3, .05)


# ############################################################ "Watch your step.": kembali menjadi bayangan di pasir; Zems melangkah hati-hati
ZP = OP + AO @ V(0, 0, -1.9)
YM = float(np.arctan2(-BD[0], -BD[2])) + .0                                    # Zems menghadap matahari; bayangannya jatuh ke belakang
TRB = T_REBAHAN + .10


def rebahan(m, T):
    b = bicara(T, *U["watch your step"][:2])
    a = 1 - float(np.clip((T - TRB) / .42, 0, 1)) ** 1.6
    seting(m, T, celah=2.6, nyala=.3)
    pilar_semua(m, T)
    if T < TRB + .40:
        tanpa_bayang(m)
    hb = 1 - ease(TRB + .36, TRB + .46, T)
    zems(m, T, ZP, YB, "rz", nod=.22 * ease(TRB + .1, TRB + .4, T), turn=.55 * ease(TRB, TRB + .3, T), rasa=dict(mata=.95, marah=0, alis=.2, senyum=.35, lirik=(.3, -.5 * ease(TRB + .1, TRB + .4, T))))
    bayangan(m, T, rata=By.kupas(ZP, BD, max(0.0, a)), id="rb5", tepi=a > .25, ka=(-.58, 1.60, .25), ki=(.58, 1.60, .25), jari=("batu", "batu"), turn=.0, rasa=dict(buka=1.0 * b, marah=.75, mata=1.15, senyum=.4, lirik=(0, .3)))
    debu(m, ZP + BD * 5, T - TRB - .38, 2.2, 8, .7, .4)


LH = T_TUTUP - T_HATI                                                          # lama adegan melangkah


def hati(m, T):
    """Zems berjinjit supaya tidak menginjak bayangannya; bayangan itu melirik dari pasir."""
    seting(m, T, celah=2.6, nyala=.3)
    pilar_semua(m, T)
    fase = np.clip((T - T_HATI) / .42, 0, 9) + .0
    from engine.animation import steps
    A = rot(YB + .0)
    L = .62
    o = ZP + A[:, 2] * fase * L
    kaki = []
    for k, (q, n, *z) in enumerate(steps(fase, lambda j, d: ZP + A @ V(.17 * d, 0, (j + .5) * L), contact=1.0)):
        q = np.array(q)
        q[1] *= 2.6                                                            # lututnya diangkat tinggi-tinggi
        kaki.append((q, n))
    gl = .10 * sin(pi * fase)
    zems(m, T, o, YB, "hz", feet=kaki, ka=(-.98, 1.95 + gl, .10), ki=(.98, 1.95 - gl, .10), jari=("kertas", "kertas"), arah=(V(-1, .1, .1), V(1, .1, .1)), telapak=(V(0, -1, .1), V(0, -1, .1)), bob=.06 * abs(sin(pi * fase)), lean=.10, nod=.34, bank=.05 * sin(pi * fase), rasa=dict(mata=1.0, marah=0, alis=.35, senyum=-.05, lirik=(.25 * sin(3 * T), -.7)))
    kd_ = 1 - .95 * denyut(T_HATI + .5, T_HATI + .64, T)
    if not HL.merekam() or True:
        bayangan(m, T, rata=By.kupas(o, BD, 0.0), id="hb", tepi=False, ka=(-.98, 1.95 + gl, .10), ki=(.98, 1.95 - gl, .10), jari=("kertas", "kertas"), arah=(V(-1, .1, .1), V(1, .1, .1)), telapak=(V(0, -1, .1), V(0, -1, .1)), rasa=dict(mata=1.15 * kd_ + .01, marah=.15, senyum=.9, lirik=(.9 * sin(4 * (T - T_HATI)), .2)))


hati2 = hati
BIDIKAN_AKHIR = [
    bidik("cahaya", [(T_CAHAYA - .02, _o(-1.6, 1.9, -2.2), _o(0, 2.35, 1.2), 54, -5), (mulai("i'm fading") - .1, _o(-.9, 2.1, -1.5), _o(0, 2.35, 1.2), 51, 1), (T_PADAM - .42, _o(-.3, 2.3, -1.2), _o(0, 2.35, 1.2), 49, 3)], "senja", (-8, 0, 0), 70, .08),
    bidik("padam", [(T_PADAM - .44, _o(.95, 2.55, .15), _o(0, 2.45, -2.3), 48, 3), (T_KENAPA - .02, _o(.70, 2.55, -.15), _o(0, 2.45, -2.3), 46, 0)], "senja", (-8, 0, 0), 70, .10),
    bidik("kenapa", [(T_KENAPA - .02, _o(-2.0, 2.6, -2.6), _o(-.1, 2.15, 1.2), 52, -4), (T_KENAPA + .9, _o(-1.5, 2.55, -2.2), _o(-.1, 2.18, 1.2), 50, 0), (T_BESOK - .02, _o(-1.1, 2.5, -1.9), _o(-.1, 2.2, 1.2), 49, 2)], "senja", (-8, 0, 0), 70, .12),
    bidik("besok", [(T_BESOK - .02, _o(1.1, 2.5, .9), _o(-.05, 2.30, -2.3), 50, 4), (T_SETUJU - .02, _o(.75, 2.5, .6), _o(-.05, 2.32, -2.3), 48, 0)], "senja", (-8, 0, 0), 70, .12),
    bidik("sepakat", [(T_SETUJU - .02, _o(-7.9, 1.9, .9), _o(0, 2.0, -.5), 50, -4), (T_REBAHAN + .06, _o(-7.4, 1.9, 1.4), _o(0, 2.0, -.5), 49, 1)], "senja", (-8, 0, 0), 70, .10),
    bidik("rebahan", [(T_REBAHAN + .04, _c(ZP, 2.6, 5.6, 2.3), _c(ZP + V(0, 1.9, 0), -.75), 56, 5), (TRB + .45, _c(ZP, 2.8, 4.6, 5.0), _c(ZP + V(0, .8, 0), -1.7), 66, -3), (T_HATI - .02, _c(ZP, 2.5, 4.2, 5.4), _c(ZP + V(0, .8, 0), -1.8), 65, -3)], "senja", (-8, 0, 0), 70, .08),
    bidik("hati", [(T_HATI - .02, _c(ZP, 5.2, 2.2, 3.9), _c(ZP + V(0, .9, 0), -.8), 58, -4), (T_HATI + .8, _c(ZP, 5.6, 1.6, 3.6), _c(ZP + V(0, 1.0, 0), .2), 56, 1), (T_TUTUP - .02, _c(ZP, 5.9, 1.3, 3.4), _c(ZP + V(0, 1.1, 0), .8), 55, 3)], "senja", (-8, 0, 0), 70, .10),
]
