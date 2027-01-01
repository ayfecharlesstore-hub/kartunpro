# ############################################################ AKSI 1: tiap percobaan dihapus lagi oleh raja
def _berdiri(x, z, yaw=pi, s=1.0):
    """Dua telapak Zems di tanah untuk letak dan arah badan tertentu."""
    A = rot(yaw)
    a, b = V(x, 0, z) + A @ V(-.20, 0, .03), V(x, 0, z) + A @ V(.20, 0, -.05)
    return dict(r=("w", *a), l=("w", *b))


def _cincin_raja(m, h):
    w = putar_waktu(TV[0])
    if w > .05:
        cincin_waktu(m, h + V(0, .7, 0), align_z(np.asarray(m.eye, float) - h), 3.0, -9 * TV[0], w, .06)


_SIAGA_R = dict(ka=(-.90, 1.75, .46), ki=(.85, 2.0, .7), D=(-.16, 1, .2))
_TEBAS = dict(ka=(-.55, 2.55, -.10), ki=(.55, 2.35, .7), D=(-.05, .55, .85))
_TUBRUK = dict(ka=(-.62, 1.55, .25), ki=(.7, 2.0, .6), D=(.10, .05, 1))
_TERPENTAL = dict(ka=(-.95, 2.2, .75), ki=(.95, 2.2, .8), D=(-.4, 1, .1), r=("l", -.28, -.95, .70, .3), l=("l", .28, -1.02, .62, .3))
_KAGET_R = dict(buka=.75, mata=1.45, sedih=.7, senyum=-.2, marah=0)
_MARAH_R = dict(buka=.7, marah=1.0, mata=1.05, senyum=-.1)


@lru_cache(None)
def _tetes():
    from benda import Cetakan
    return Cetakan(lambda g_: bola(g_, V(0, 0, 0), V(1, 1.25, 1), 133, eye3, .22, 0, 9, 7))


def cipratan(m, c, t, n=70, v=9.0, benih=0):
    """Air yang menyembur lalu jatuh."""
    if not 0 < t < 1.6 or HL.merekam():
        return
    q = np.random.default_rng(40 + benih).random((6, n))
    a = 2 * pi * q[0]
    r = (.25 + .75 * q[1]) * v * .42
    vy = v * (.55 + .65 * q[2])
    p = np.stack((c[0] + np.sin(a) * (1.2 * q[3] + r * t), c[1] + vy * t - 8.5 * t * t, c[2] + np.cos(a) * (1.2 * q[3] + r * t)), 1)
    i = p[:, 1] > .05
    s = (.045 + .10 * q[4] ** 2) * min(1, t / .06) * (1 - .5 * min(1, t / 1.6))
    tabur(m, _tetes(), p[i], np.broadcast_to(eye3, (i.sum(), 3, 3)), s[i])


# ------------------------------------------------------------ A: tusukan dari langit, Zems menepi, raja mendarat di air mancur
A0, A1, A2 = f(0), f(1), f(2)
LAMBAT["cobaa"] = [(A0 - .4, 1), *_henti(A1, .35, .08), *_henti(A2, .30, .03, .05), (f(3) - .012, 1), *balik(f(3), f(4), 2.95 * B)]
A0, A1, A2 = (waktu("cobaa", x) for x in (A0, A1, A2))
PA = V(0, 0, -2.7)                                                             # raja mendarat
ZA = V(-1.45, 0, -1.55)                                                        # Zems menepi ke sini
ya = float(np.arctan2(PA[0] - ZA[0], PA[2] - ZA[2]))
KA_ = V(-.45, 2.35, -2.55)
AA = AM + V(0, 1.9, .2)
GAR = Gerak("tock", (A0 - .5, dict(_TEBAS, h=V(.3, 12.5, -12.0), lean=.1, D=(.05, -.35, 1))), (A0, dict(h=V(.1, 8.4, -6.6), lean=.35)), (A1 - .10, dict(h=PA + V(0, HT + 1.6, -.4), lean=.55, ka=(-.45, 2.0, .7), ki=(.35, 1.9, .9), D=(.05, -.85, .6))),
            (A1, dict(h=PA + V(0, HT - .55, 0), lean=.62, r=TAPAK(PA, -1, 1.8), l=TAPAK(PA, 1, 1.8), ka=(-.35, 1.35, .85), ki=(.35, 1.5, .8), D=(.05, -.75, .75))), (A1 + .16, dict(h=PA + V(0, HT - .50, 0), lean=.55)), (A2 - .05, dict(h=PA + V(0, HT - .22, 0), lean=.30)),
            (A2, dict(h=PA + V(.05, HT - .20, 0), lean=.30)), (A2 + .03, dict(_TERPENTAL, h=PA + V(1.1, HT + .5, -.6), lean=-.3, bank=-.7)), (A2 + .09, dict(h=lerp(PA, AA, .60) + V(0, 2.2, 0), yaw=-.6, lean=-.6, bank=-.5)), (A2 + .145, dict(h=AA, yaw=-1.2, lean=-1.0, bank=-.2)), (A2 + .24, dict(h=AA - V(0, .95, 0), yaw=-1.3, lean=-.75, bank=0., r=('l', -.3, -.45, 1.05, .8), l=('l', .3, -.45, 1.05, .8))), (A2 + 1, dict(h=AA - V(0, .80, 0))))
GAZ = Gerak("zems", (A0 - 1, dict(h=V(0, HZ, 0), yaw=pi, saku=1., **_berdiri(0, 0))), (A1 - .34, dict(h=V(0, HZ, 0))), (A1 - .18, dict(h=V(-.7, HZ - .12, -.7), lean=.1, bank=-.22, r=("l", -.17, -1.1, .15, .2))), (A1 - .03, dict(h=ZA + V(0, HZ - .10, 0), yaw=2 * pi - (2 * pi - ya) * 1.0 if ya < pi else ya, bank=.16, **_berdiri(ZA[0], ZA[2], ya))),
            (A1 + .20, dict(h=ZA + V(0, HZ, 0), bank=0.)), (A2 - .26, dict(h=ZA + V(0, HZ - .10, 0), lean=.10)), (A2 - .09, dict(h=ZA + V(.10, HZ, -.05), lean=-.10, r=("l", -.17, -.40, .50, .6))), (A2, dict(h=ZA + V(.16, HZ + .05, -.08), lean=-.55, r=("w", *KA_))), (A2 + .12, dict(h=ZA + V(.16, HZ + .05, -.08), lean=-.5)), (A2 + .36, dict(h=ZA + V(0, HZ, 0), lean=.03, r=_berdiri(ZA[0], ZA[2], ya)["r"])), (A2 + 1, dict(h=ZA + V(0, HZ, 0))))


def cobaa(m, T):
    seting(m, T)
    b = ease(A2 - .01, A2 + .02, T)
    zems_g(m, T, GAZ, "az", rasa=dict(BIASA, mata=.68))
    raja_g(m, T, GAR, "ar", kembang=1 - ease(A1 - .02, A1 + .3, T) + .8 * b * (1 - ease(A2 + .4, A2 + .5, T)), rasa=dict(_KAGET_R if b > .5 else _MARAH_R))
    _cincin_raja(m, GAR(T)[0])
    debu(m, PA + V(0, 0, .9), T - A1, 3.2, 14, .9, .5)
    hambur(m, T - A1, PA + V(0, .1, 1.2), 21, 16, 5.0, V(0, 2.5, 0), .20, 17, .1, .6, (1, 2), hilang=1.2)
    cipratan(m, AM + V(0, .8, 0), T - A2 - .15, 190, 10.0, 1)


cobaa2 = cobaa3 = cobaa4 = cobaa5 = cobaa


@di_efek
def e_cobaa(T, eye):
    u = PA + V(.05, .2, 1.3)
    return X.tanah_retak(u, T - A1, X.EMAS_, 3.0, 1.0) + X.dinding_kejut(u, T - A1, X.EMAS_, 5.0, 1.2, .4) + X.pukulan(KA_, T - A2, 1.7, X.ES_, None, 34, benih=11, kilat=.35, laju=1.6) + X.cincin_suar(KA_, T - A2, 4.0, X.ES_, .26, .05)


# ------------------------------------------------------------ B: dua belas jarum jam, satu dikembalikan
B0, BT, BL, BP = f(4), f(5), f(6), f(6.36)                                       # mulai, jarum pertama, lemparan balik, raja terpaku
LAMBAT["cobab"] = [(B0 - .2, 1), (BT + .02, 1), (BT + .12, .62), (BL - .30, .62), (BL - .2, 1), *_henti(BP, .35, .06), (f(7) - .012, 1), *balik(f(7), f(8), 2.55 * B)]
B0, BT, BL, BP = (waktu("cobab", x) for x in (B0, BT, BL, BP))
PB = V(0, 0, -12.5)
DB = PB + V(0, 3.4, -.9)                                                       # pusat lingkaran jarum
WB = V(0, 8.6, -18.55)                                                         # raja terpaku di dinding menara
ZB0, ZB1 = V(0, 0, 0), V(0, 0, -3.2)
_urut = (1, 6, 10, 4, 8, 2, 11, 5, 9, 3, 0, 7)


@lru_cache(None)
def _jarum_cetak():
    from benda import Cetakan

    def g_(m):
        m.rod(V(0, -1.1, 0), V(0, .7, 0), .055, CAT, 91, 9)
        m.rod(V(0, -1.1, 0), V(0, .7, 0), .080, 3, 0, 9)
        putar(m, V(0, 0, 0), [.02, .24, .02], [.45, .75, 1.55], EMAS_, 0, eye3, .32, .03, 9)
        putar(m, V(0, -1.1, 0), [.02, .13, .13, .02], [-.10, -.04, .04, .10], EMAS_, 0, garis=.025, n=11)
    return Cetakan(g_)


def _jarum_b(T):
    """Letak dan arah dua belas jarum pada detik cerita T; None bila sudah jadi jarum yang ditangkap."""
    p, R, s = [], [], []
    for j in range(12):
        k = _urut.index(j)
        a = 2 * pi * j / 12
        u = ease(B0 + .02 + .018 * j, B0 + .16 + .018 * j, T)
        p0 = DB + 2.75 * V(sin(a), cos(a), 0)
        t0 = BT - .12 + .085 * k
        tuju = V(.62 * (-1) ** k + .25 * sin(3 * k), 1.5 + .55 * (k % 4), 0)
        t = T - t0
        if t <= 0:
            d = lerp(V(sin(a), cos(a), 0), unit(tuju + V(0, 0, 3) - p0), ease(-.22, -.05, t))
            q = p0 - .5 * d * ease(-.2, -.02, t)
        else:
            d = unit(tuju + V(0, 0, 3) - p0)
            q = p0 + d * 46 * t
        if u > .02:
            if k == 10 and T > BL - .22:                                       # jarum ke-11 ditangkap Zems
                continue
            p.append(q)
            R.append(align(unit(d)))
            s.append(u * (1 + .25 * sin(pi * u)))
    return np.array(p).reshape(-1, 3), np.array(R).reshape(-1, 3, 3), np.array(s)


def _zb(T):
    return float(kw(T, (BT - .15, 0), (BT + .05, .08), (BL - .25, 1), (99, 1)))


GBR = Gerak("tock", (B0 - .6, dict(_SIAGA_R, h=PB + V(0, HT, 0), r=TAPAK(PB, -1, 1.6), l=TAPAK(PB, 1, 1.6))), (B0 + .05, dict(h=PB + V(0, HT - .1, 0), ki=(.5, 1.6, .6))), (B0 + .26, dict(h=PB + V(0, HT + .03, 0), lean=-.14, ki=(.95, 2.75, .30), ka=(-.95, 2.1, .3))), (BT - .18, dict(h=PB + V(0, HT, 0))), (BT, dict(h=PB + V(0, HT - .05, .1), lean=.24, ki=(.45, 2.0, 1.15))), (BL + .03, dict(h=PB + V(0, HT, .1), lean=.18)),
            (BL + .085, dict(h=PB + V(0, HT, .05), lean=-.05)), (BL + .115, dict(_TERPENTAL, h=PB + V(0, HT + 1.6, -1.4), lean=-.4)), (BP, dict(h=WB, lean=.05, bank=.0, ka=(-1.05, 2.5, .3), ki=(1.05, 2.5, .3), D=(-.5, 1, .1), r=("l", -.3, -1.15, .25, .1), l=("l", .35, -1.05, -.05, .1))), (BP + .2, dict(h=WB - V(0, .15, 0), bank=.18, r=("l", -.35, -1.0, .5, .1), l=("l", .3, -1.2, -.2, .1))), (BP + .4, dict(h=WB - V(0, .12, 0), bank=-.16, r=("l", -.3, -1.2, -.2, .1), l=("l", .35, -1.0, .5, .1))), (BP + .8, dict(h=WB - V(0, .12, 0), bank=.1)))


def cobab(m, T):
    from tetap import jalan
    seting(m, T)
    u = _zb(T)
    o = lerp(ZB0, ZB1, u)
    langkah = 4.0
    tg = ease(BL - .30, BL - .22, T)                                           # tangan kanan keluar menangkap jarum
    lp = ease(BL - .03, BL + .03, T)
    tkuk = [(BT - .12 + .085 * k + .215, (-1) ** k) for k in range(12)]
    gel = sum(d * .34 * denyut(t - .09, t + .09, T) for t, d in tkuk)          # kepala dan badan miring tepat saat jarum lewat
    ka = None
    pg = (None, None)
    if T > BL - .36:
        ka = lerp(lerp(V(-.30, 1.63, .15), V(-.52, 2.15, .62), ease(BL - .36, BL - .24, T)), V(-.25, 2.0, 1.02), lp)
        ka = lerp(ka, V(-.42, 1.75, .55), ease(BL + .2, BL + .5, T))
        D_ = unit(lerp(lerp(V(-.15, .15, -1), V(-.9, .55, -.1), ease(BL - .22, BL - .08, T)), V(0, .22, 1), lp))
        if BL - .22 < T < BL + .02:
            pg = (dict(jenis="gagang", D=D_, r=.055), None)
    if u < .995:
        jalan(m, T, "zems", ZB0, pi, langkah * u, langkah=3.2 / langkah, id="bz", ka=tuple(ka) if ka is not None else None, ki=None, bank=.5 * gel, turn=-.6 * gel, pegang=pg, rasa=dict(BIASA, mata=.66))
    else:
        zems(m, T, ZB1, pi, id="bz", ka=tuple(ka) if ka is not None else None, pegang=pg, lean=.16 * denyut(BL - .05, BL + .3, T), turn=.35 * ease(BL - .22, BL - .08, T) * (1 - lp), rasa=dict(mata=.66))
    if pg[0] is not None and not HL.merekam():
        tabur(m, _jarum_cetak(), LETAK["titik"][0][None], align(rot(pi) @ D_)[None], np.array([1.0]))
    kena = ease(BL + .07, BL + .11, T)
    raja_g(m, T, GBR, "br", kembang=.6 * kena * (1 - ease(BP + .1, BP + .3, T)), jari=(None, "kertas"), rasa=dict(_KAGET_R if kena > .5 else dict(_MARAH_R, senyum=.5, buka=.6 if T > BT - .1 else .1)))
    if not HL.merekam():
        p, R, s = _jarum_b(T)
        if len(p):
            tabur(m, _jarum_cetak(), p, R, s)
        if T < BT + .2:
            cincin_waktu(m, DB - V(0, 0, .15), eye3, 2.75, 1.4 * T, ease(B0, B0 + .15, T) * (1 - ease(BT, BT + .2, T)), .05)
        x = T - BL - .02
        if x > 0:                                                              # jarum yang dikembalikan
            a_, b_ = ZB1 + V(.25, 2.3, -1.3), WB + V(-.55, 1.75, .25)
            k = min(1, x / (BP - BL - .02))
            q = lerp(a_, b_, k) + V(0, 2.2 * 4 * k * (1 - k) * .35, 0)
            tabur(m, _jarum_cetak(), (q - .9 * unit(b_ - a_))[None], align(unit(b_ - a_ + V(0, 2.5 * (1 - 2 * k), 0)))[None], np.array([1.15]))
    hambur(m, T - BP, WB + V(-.5, 1.7, -.4), 31, 10, 4.0, V(0, 1, 3), .28, 17, .1, .5, (0, 1), hilang=1.2)
    _cincin_raja(m, GBR(T)[0])


cobab2 = cobab3 = cobab4 = cobab5 = cobab


@di_efek
def e_cobab(T, eye):
    d = X.pukulan(ZB1 + V(.25, 2.3, -1.25), T - BL - .02, .8, X.ES_, None, 18, benih=12, kilat=.3) + X.pukulan(WB + V(-.55, 1.8, .4), T - BP, 1.6, X.ES_, None, 30, benih=13, kilat=.3, laju=1.4)
    x = T - BL - .02
    if 0 < x < .3:
        d += X.garis_laju(ZB1 + V(.25, 2.3, -1.3), WB + V(-.5, 1.7, .3), x, X.ES_, .5, 26, .2, 3)
    return d


# ------------------------------------------------------------ C: roda gigi raksasa ditahan satu kaki, lalu ditendang pulang
C0, CS, CT, CH = f(8), f(9.5), f(10), f(10.75)
LAMBAT["cobac"] = [(C0 - .3, 1), *_henti(CS, .30, .08), *_henti(CT, .30, .08), (f(11) - .012, 1), *balik(f(11), f(12), 2.75 * B)]
C0, CS, CT, CH = (waktu("cobac", x) for x in (C0, CS, CT, CH))
RG = 2.55
ZC = V(0, 0, -.6)
SC = V(0, 1.45, -1.62)                                                         # telapak Zems di tepi roda


def _roda_c(T):
    """(z pusat roda, sudut putar)."""
    z1 = SC[2] - np.sqrt((RG * 1.04) ** 2 - (RG * 1.02 - SC[1]) ** 2)
    z = float(kw(T, (C0 - .6, -24.0), (C0, -18.5), (CS - .05, z1 - 1.1), (CS, z1), (CT - .01, z1 + .02), (CT + .04, z1 - .7), (CH, -17.2), (CH + .2, -16.7), (CH + .6, -16.9)))
    return z, -z / RG


def _gcr(T):
    """Raja berlari di atas roda."""
    z, a = _roda_c(T)
    fs = T * 7.5
    jt = ease(CH, CH + .5, T)
    h = V(0, 2 * RG * 1.05 + HT - .22 + .10 * abs(sin(pi * fs)), z + .1)
    panik = ease(CS - .02, CS + .08, T)
    R = tilt(.22 - .55 * panik + .22 * sin(9 * T) * panik) @ roll(.10 * sin(7 * T) * (1 + panik))
    kk = []
    for d, ph in ((-1, 0), (1, 1)):
        x = (fs + ph) % 2
        y, s_ = (0, .55 - 1.1 * x) if x < 1 else (.62 * sin(pi * (x - 1)), -.55 + 1.1 * (x - 1))
        p = V(.22 * d, 2 * RG * 1.05 - .02 + y, z + .1 + s_)
        kk.append((p, .5 * sin(pi * (x - 1)) if x > 1 else 0.0))
    if jt > 0:
        h = h + V(0, 1.6 * denyut(CH, CH + .5, T) - 5.0 * jt * jt, -1.2 * jt)
        R = tilt(-1.1 * jt) @ R
        kk = [(h + R @ (1.3 * V(.25 * d, -.95, .7)), .3) for d in (-1, 1)]
    return h, R, kk, V(-.95, 2.35 + .25 * sin(13 * T), .5), V(.95, 2.45 + .3 * sin(13 * T + 2), .5), unit(V(-.2, 1, .1)), 0.0


GCZ = Gerak("zems", (C0 - 1, dict(h=ZC + V(0, HZ, 0), yaw=pi, saku=1., **_berdiri(ZC[0], ZC[2]))), (CS - .30, dict(h=ZC + V(0, HZ, 0))), (CS - .10, dict(h=ZC + V(0, HZ - .04, .08), lean=-.12, r=("l", -.17, -.50, .55, .7))), (CS, dict(h=ZC + V(0, HZ, .10), lean=-.28, r=("w", *SC))), (CT - .17, dict(h=ZC + V(0, HZ, .10), lean=-.26)), (CT - .08, dict(h=ZC + V(0, HZ - .06, .18), lean=-.10, r=("l", -.17, -.55, .40, .7))),
            (CT, dict(h=ZC + V(0, HZ + .03, -.10), lean=-.45, r=("w", *(SC + V(0, .25, -.18))))), (CT + .10, dict(h=ZC + V(0, HZ + .03, -.12), lean=-.42)), (CT + .34, dict(h=ZC + V(0, HZ, 0), lean=0., r=_berdiri(ZC[0], ZC[2])["r"])), (CT + 2, dict(h=ZC + V(0, HZ, 0))))


@lru_cache(None)
def _roda_besar():
    from benda import Cetakan
    return Cetakan(lambda g_: G_.roda_gigi(g_, RG, .95, 16, 94, EMAS_))


def cobac(m, T):
    seting(m, T)
    z, a = _roda_c(T)
    zems_g(m, T, GCZ, "cz", rasa=dict(BIASA, mata=.68))
    takut = T > CS
    raja_g(m, T, _gcr, "cr", kembang=.5, jari=(None, "kertas"), rasa=dict(_KAGET_R if takut else dict(_MARAH_R, senyum=.8, tawa=0)))
    if not HL.merekam():
        tabur(m, _roda_besar(), np.array([[0, RG * 1.06, z]]), (rot(pi / 2) @ roll(-a))[None], np.array([1.0]))
    for j in range(5):
        t0 = C0 - .1 + .15 * j
        debu(m, V(0, 0, _roda_c(t0)[0]), T - t0, 2.0, 7, .7, .4)
        t1 = CT + .05 + .06 * j
        debu(m, V(0, 0, _roda_c(t1)[0]), T - t1, 2.0, 7, .7, .4)
    debu(m, V(0, 0, -19), T - CH, 5.0, 14, 1.0, .5)
    hambur(m, T - CH, V(0, 2.6, -19.0), 41, 26, 7.0, V(0, 2, 4), .5, 16, .1, 2.5, (0, 1), gigi=1, hilang=1.4)
    _cincin_raja(m, _gcr(T)[0])


cobac2 = cobac3 = cobac4 = cobac5 = cobac


@di_efek
def e_cobac(T, eye):
    return X.pukulan(SC + V(0, 0, -.1), T - CS, 1.2, X.EMAS_, None, 40, benih=14, kilat=.3, laju=1.6) + X.pukulan(SC + V(0, .2, -.2), T - CT, 1.8, X.ES_, None, 36, benih=15, kilat=.35, laju=1.6) + X.cincin_suar(SC, T - CT, 4.4, X.ES_, .28, .05) + X.pukulan(V(0, 3.0, -18.6), T - CH, 3.4, X.EMAS_, None, 44, benih=16, kilat=.25, laju=1.8)


# ------------------------------------------------------------ D: menyelinap dari belakang, kena siku
DK = f(13)
LAMBAT["cobad"] = [(f(12) - .1, 1), *_henti(DK, .30, .05), (f(13.5) - .012, 1), *balik(f(13.5), f(14), 1.3 * B), (f(14) + .1, 0)]
DK = waktu("cobad", DK)
PD = V(0, 0, -2.05)
GDR = Gerak("tock", (f(12) - .3, dict(h=V(.15, HT - .35, -4.4), lean=.22, r=("w", -.1, 0, -4.7), l=("w", .4, 0, -3.9), ka=(-.5, 2.7, .1), ki=(.5, 2.5, .5), D=(.0, .8, .6))), (f(12) + .05, dict(h=V(.1, HT - .22, -3.7))), (f(12.5), dict(h=V(0, HT - .30, -2.7), lean=.12, r=("w", -.28, 0, -2.6), l=("w", .3, 0, -2.9), ka=(-.45, 2.95, -.1), D=(0, .9, -.3))), (DK - .05, dict(h=V(0, HT - .1, -2.35), lean=.15, ka=(-.5, 2.9, .2), D=(0, .9, .3))),
            (DK, dict(h=V(0, HT - .1, -2.4), lean=.45)), (DK + .05, dict(_TERPENTAL, h=V(0, HT + .2, -3.5), lean=.75, r=("l", -.25, -.95, .75, .2), l=("l", .25, -.95, .75, .2), ka=(-.5, 1.6, 1.1), ki=(.5, 1.6, 1.1))), (DK + .24, dict(h=V(0, .62, -7.2), lean=-.25, r=("l", -.3, -.35, 1.15, .9), l=("l", .3, -.35, 1.15, .9), ka=(-.5, 1.5, .7), ki=(.4, 1.5, .6))), (DK + .6, dict(h=V(0, .62, -8.0))))


def cobad(m, T):
    seting(m, T)
    s_ = ease(DK - .13, DK - .05, T)
    t_ = ease(DK - .05, DK + .01, T)
    b_ = ease(DK + .15, DK + .4, T)
    ka = lerp(lerp(lerp(V(-.30, 1.63, .15), V(-.34, 1.95, .72), s_), V(-.46, 1.92, -.58), t_), V(-.30, 1.63, .15), b_)
    zems(m, T, Z0, 0, id="dz", ka=tuple(ka) if 0 < s_ and b_ < 1 else None, jari=("batu", None), turn=.22 * t_ * (1 - b_), lean=-.14 * t_ * (1 - b_) + .05 * s_ * (1 - t_), nod=.06 * denyut(f(12), DK - .1, T), rasa=dict(mata=.62, buka=.45 * denyut(f(12) + .1, DK - .12, T), lirik=(-.3 * ease(DK - .2, DK - .1, T), 0)))
    k = ease(DK - .01, DK + .02, T)
    raja_g(m, T, GDR, "dr", kembang=.4 * k, rasa=dict(_KAGET_R if k > .5 else dict(senyum=.9, marah=.7, mata=1.0, buka=.1)))
    debu(m, V(0, 0, -7.0), T - DK - .22, 2.6, 10, .8, .5)
    _cincin_raja(m, GDR(T)[0])


cobad2 = cobad


@di_efek
def e_cobad(T, eye):
    c = V(-.35, 2.3, -1.15)
    return X.pukulan(c, T - DK, 1.5, X.ES_, None, 32, benih=17, kilat=.3, laju=1.5) + X.cincin_suar(c, T - DK, 3.6, X.ES_, .26, .05)


# ------------------------------------------------------------ E: gasing tombak, tersandung satu kaki
EK = f(15)
LAMBAT["cobae"] = [(f(14) - .1, 1), *_henti(EK, .35, .05), (f(15.5) - .012, 1), *balik(f(15.5), f(16), 1.3 * B), (f(16) + .1, 0)]
EK = waktu("cobae", EK)
ZE = V(-.95, 0, -1.0)
KE = V(.30, .22, -1.75)


def _ger(T):
    u = T - EK
    if u < 0:
        z = -2.1 + 11.5 * u
        sp = 2 * pi * 3.1 * (T - f(14))
        h = V(.55 + .5 * sin(5 * T), HT - .18, z)
        R = rot(sp) @ tilt(.10)
        kk = [(h * V(1, 0, 1) + rot(sp) @ V(.30 * d, .02 + .10 * (d > 0), .05), .0) for d in (-1, 1)]
        return h, R, kk, V(-.85, 1.75, .55), V(.95, 2.1, .2), unit(V(-1, .10, .25)), 0.0
    w = min(1, u / .42)
    sp = 2 * pi * 3.1 * (EK - f(14)) + 2.2 * w
    sp0 = 2 * pi * round(sp / (2 * pi))
    yaw = lerp(2 * pi * 3.1 * (EK - f(14)), sp0, ease(0, .14, u))
    z = -2.1 + 11.0 * u * (1 - .35 * w)
    h = V(.55, lerp(HT - .18, .52, w * w) + 1.0 * sin(pi * w), z)
    R = rot(yaw) @ tilt(1.55 * ease(0, .25, u))
    kk = [(h + R @ (1.3 * V(.24 * d, -1.15, -.30 - .2 * d)), -.2) for d in (-1, 1)]
    return h, R, kk, V(-1.08, 2.30, .80), V(.9, 2.8, .45), unit(V(-.55, .25, 1)), 0.0


_ye = pi
GEZ = Gerak("zems", (f(14) - .5, dict(h=ZE + V(0, HZ, 0), yaw=_ye, saku=1., **_berdiri(ZE[0], ZE[2]))), (EK - .30, dict(h=ZE + V(0, HZ, 0))), (EK - .10, dict(h=ZE + V(-.08, HZ - .07, .05), bank=.16, r=("w", KE[0] - .05, .14, KE[2] + .1))), (EK, dict(h=ZE + V(-.08, HZ - .07, .05), r=("w", *KE))), (EK + .15, dict(r=("w", *(KE + V(0, .18, .12))), h=ZE + V(-.08, HZ - .06, .05))), (EK + .5, dict(h=ZE + V(0, HZ, 0), bank=0., r=_berdiri(ZE[0], ZE[2])["r"])), (EK + 1, dict(h=ZE + V(0, HZ, 0))))


def cobae(m, T):
    seting(m, T)
    zems_g(m, T, GEZ, "ez", rasa=dict(BIASA, mata=.64, lirik=(.35, -.4)))
    k = T > EK
    raja_g(m, T, _ger, "er", kembang=.9, mentah=False, rasa=dict(_KAGET_R if k else _MARAH_R))
    for j in range(6):
        t0 = f(14) + .07 * j
        debu(m, _ger(t0)[0] * V(1, 0, 1), T - t0, 1.7, 6, .6, .4)
    debu(m, V(.55, 0, 1.2), T - EK - .36, 2.6, 10, .8, .5)
    _cincin_raja(m, _ger(T)[0])


cobae2 = cobae


@di_efek
def e_cobae(T, eye):
    return X.pukulan(KE + V(0, .15, 0), T - EK, .9, X.ES_, None, 22, benih=18, kilat=.3, laju=1.3) + X.cincin_suar(_ger(min(T, EK))[0] * V(1, 0, 1) + V(0, 1.6, 0), (T - f(14)) % (B / 2), 3.6, X.EMAS_, .22, .04, V(0, 1, 0)) * (T < EK)


# ------------------------------------------------------------ kilas: satu ketuk satu percobaan
def _kilas(k, cara):
    """Percobaan ke-k: raja menubruk, kena tepat di tengah ketuk, terpental ke arah yang berbeda."""
    t0, tk = f(k), f(k + .42)
    P0, P1 = V(0, 0, -6.4), V(0, 0, -2.35)
    akhir_ = dict(tinju=(V(0, 14.0, -5.5), -2.9, 0), jentik=(V(0, 1.1, -14.5), -5.6, 0), tendang=(V(9.5, 4.0, -6.0), -.4, -2.6), tampar=(V(-9.0, 2.6, -6.0), -.3, 2.8))[cara]
    gr = Gerak("tock", (t0 - .1, dict(_TUBRUK, h=P0 + V(0, HT - .1, 0), lean=.45, r=("l", -.2, -1.0, -.6, .1), l=("l", .2, -.85, .6, .3))), (t0 + .09, dict(h=lerp(P0, P1, .55) + V(0, HT + .1, 0), r=("l", -.2, -.85, .6, .3), l=("l", .2, -1.0, -.6, .1))), (tk - .01, dict(h=P1 + V(0, HT - .1, 0), lean=.42, r=("l", -.2, -1.05, -.45, .1), l=("l", .2, -1.0, .45, .3))),
               (tk + .035, dict(_TERPENTAL, h=P1 + V(0, HT + .35, -.3) + .05 * (akhir_[0] - P1), lean=-.35 if cara != "tampar" else .1, bank=.08 * akhir_[2])), (f(k + 1) + .03, dict(h=akhir_[0], lean=akhir_[1], bank=akhir_[2], yaw=0. if cara != "jentik" else .8)))
    kn = dict(h=V(0, HZ, 0), yaw=pi, saku=1., **_berdiri(0, 0))
    lk = V(.05, 2.95, -1.55)
    if cara == "tendang":
        gz = Gerak("zems", (t0 - .2, kn), (tk - .11, dict(h=V(0, HZ - .05, -.1), r=("l", -.25, -.45, .5, .6), bank=-.1)), (tk, dict(h=V(0, HZ + .06, -.15), lean=-.45, bank=-.35, yaw=pi + .5, r=("w", -.25, 2.95, -1.75))), (tk + .11, dict(h=V(0, HZ + .05, -.15), yaw=pi + .9, r=("w", .9, 2.7, -1.4))), (f(k + 1) + .05, dict(h=V(0, HZ, 0), bank=0., lean=0., yaw=pi, r=kn["r"])))
    else:
        gz = Gerak("zems", (t0 - .2, kn), (f(k + 1) + .1, dict(h=V(0, HZ, 0))))
    return t0, tk, gr, gz, cara


KILAS = dict(kilasa=_kilas(16, "tinju"), kilasb=_kilas(17, "jentik"), kilasc=_kilas(18, "tendang"), kilasd=_kilas(19, "tampar"))
for _n, (_t0, _tk, *_) in KILAS.items():
    LAMBAT[_n] = [(_t0 - .1, 1), *_henti(_tk, .28, .05, .05, .03), (_t0 + B + .1, 1)]


def _isi_kilas(nama):
    t0, tk, gr, gz, cara = KILAS[nama]

    def isi(m, T):
        seting(m, T, pusar=.35)
        u, w, x = ease(tk - .16, tk - .05, T), ease(tk - .05, tk + .01, T), ease(tk + .14, tk + .30, T)
        if cara == "tendang":
            zems_g(m, T, gz, "kz" + nama, rasa=dict(BIASA, mata=.66))
        else:
            P = V(-.30, 1.63, .15)
            a_, b_ = dict(tinju=(V(-.45, 1.45, .25), V(-.12, 2.85, .95)), jentik=(V(-.35, 2.2, .7), V(-.15, 2.45, 1.12)), tampar=(V(-1.0, 2.25, .15), V(.40, 2.45, .98)))[cara]
            ka = lerp(lerp(lerp(P, a_, u), b_, w), P, x) + (V(-.35 * sin(pi * w), 0, .1) if cara == "tampar" else 0)
            jr = dict(tinju="batu", jentik="jentik" if w < .3 else (1, .3, .2, .15, .6), tampar="kertas")[cara]
            zems(m, T, Z0, pi, id="kz" + nama, ka=tuple(ka) if 0 < u and x < 1 else None, jari=(jr, None), arah=(dict(tinju=V(.05, 1, .25), jentik=V(0, .3, 1), tampar=V(.3, .8, .5))[cara], None), telapak=(dict(tinju=V(0, .2, -1), jentik=V(0, -1, .2), tampar=V(1, 0, .2))[cara], None),
                 lean=(-.10 if cara == "tinju" else .05) * w * (1 - x), turn=.25 * w * (1 - x) * (cara == "tampar"), bob=(-.18 * u * (1 - w) + .10 * w * (1 - x)) * (cara == "tinju"), rasa=dict(mata=.64))
        k = T > tk
        raja_g(m, T, gr, "kr" + nama, kembang=.8, rasa=dict(_KAGET_R if k else _MARAH_R))
        debu(m, V(0, 0, -2.3), T - tk, 1.8, 8, .6, .4)
    return isi


def _efek_kilas(nama):
    t0, tk, gr, gz, cara = KILAS[nama]
    c = dict(tinju=V(.1, 3.1, -1.35), jentik=V(.12, 2.75, -1.45), tendang=V(-.2, 3.05, -1.9), tampar=V(-.1, 2.9, -1.4))[cara]
    return lambda T, eye: X.pukulan(c, T - tk, 1.7, X.ES_, None, 34, benih=20 + ord(nama[-1]) % 7, kilat=.32, laju=1.7) + X.cincin_suar(c, T - tk, 4.2, X.ES_, .24, .05) + X.cincin_suar(V(0, 2.5, -6.4), T - t0 + .01, 5.0, X.EMAS_, .22, .05, V(0, 0, 1))


for _n in KILAS:
    globals()[_n] = globals()[_n + "2"] = _isi_kilas(_n)
    EFEK[_n] = _efek_kilas(_n)

# ------------------------------------------------------------ waktu berhenti: raja menyelinap, tetapi Zems melirik
H0, HJ, HL_, HP = f(20), f(20.5), f(22), f(24)                                  # mulai, waktu berhenti, Zems melirik, pukulan
PH0, PH1 = V(0, 0, -7.6), V(.15, 0, -2.45)


def _langkah_h(T):
    return float(kw(T, (HJ + .12, 0), (HL_ - .12, 1), (99, 1)))


GHR = Gerak("tock", (H0 - .3, dict(_SIAGA_R, h=PH0 + V(0, HT, 0), r=TAPAK(PH0, -1, 1.5), l=TAPAK(PH0, 1, 1.5), D=(-.1, 1, .1))), (H0 + .05, dict(h=PH0 + V(0, HT + .1, 0), ka=(-.85, 2.5, .5), lean=-.15, ki=(.9, 2.6, .4))), (HJ - .05, dict(h=PH0 + V(0, HT - .35, 0), ka=(-.85, 1.35, .6), lean=.25, ki=(.9, 1.4, .5))), (HJ + .1, dict(h=PH0 + V(0, HT - .2, 0), ki=(.7, 2.0, .8))))
LANGKAH_H = 5


def henti(m, T):
    from tetap import jalan
    bk = ease(HJ - .02, HJ + .10, T) * (1 - ease(HP - .30, HP - .05, T))        # 1 = waktu berhenti
    seting(m, T, pusar=.9 * bk)
    lr = ease(HL_ - .02, HL_ + .08, T)
    an = ease(f(23), f(23.45), T)
    pk = ease(HP - .05, HP + .02, T)
    ka = None
    if an > 0:
        ka = tuple(lerp(lerp(V(-.30, 1.63, .15), V(-.62, 2.0, -.35), an), V(-.10, 2.15, 1.15), pk))
    zems(m, T, Z0, pi, id="hz", ka=ka, jari=("batu", None), arah=(V(0, .1, 1), None), turn=-.35 * an * (1 - pk), lean=-.06 * an + .22 * pk, daya=float(.9 * ease(f(23.2), f(23.7), T)), rasa=dict(mata=.78 - .1 * an, alis=-.35 + .35 * lr * (1 - an), lirik=(0, .55 * lr)))
    u = _langkah_h(T)
    if T < HJ + .12:
        raja_g(m, T, GHR, "hr", kembang=.7 * denyut(HJ - .05, HJ + .5, T), jari=(None, "kertas"), rasa=dict(_MARAH_R, senyum=.3))
    else:
        o = lerp(PH0, PH1, u)
        kg = ease(HL_ + .10, HL_ + .24, T)
        fs = LANGKAH_H * u
        ang = abs(sin(pi * fs))
        kk = []
        for d in (-1, 1):                                                      # berjingkat: satu kaki diangkat tinggi bergantian
            j = np.floor((fs - (d > 0)) / 2) * 2 + (d > 0)
            L = np.linalg.norm(PH1 - PH0) / LANGKAH_H
            x = float(np.clip(fs - j - 1, 0, 1))
            z0 = PH0[2] + L * max(0, j + .5)
            z1 = PH0[2] + L * min(LANGKAH_H, j + 2.5)
            zk = lerp(z0, z1, x * x * (3 - 2 * x))
            kk.append((V(.26 * d + .15 * (zk - PH0[2]) / (PH1[2] - PH0[2]), .75 * sin(pi * x), zk), .5 * sin(pi * x)))
        D = lerp(V(-.10, 1, .35), V(-.22, .9, .42), ease(.75, 1, u))
        raja(m, T, o, 0, D=tuple(D), ka=tuple(lerp(V(-.60, 1.75, .30), V(-.55, 1.72, .22), u) + V(0, .05 * ang, 0)), ki=tuple(lerp(V(.55, 2.35, .75), V(.85, 2.4, .55), kg)), id="hr2", jari=(None, "kertas" if kg > .3 else "tunjuk"), arah=(None, V(0, 1, .1)), telapak=(None, V(0, .2, 1)), feet=kk,
             lean=.16 - .30 * kg, bob=.07 * ang - .10 - .12 * (1 - kg), nod=.08 * (1 - kg), turn=.06 * sin(30 * T) * kg, rasa=dict(senyum=.95 * (1 - kg) - .2 * kg, mata=1.0 + .5 * kg, marah=.6 * (1 - kg), sedih=.9 * kg, buka=.30 * kg, lirik=(0, -.2)))
    if not HL.merekam() and bk > .02:
        cincin_waktu(m, V(0, .08, -4), tilt(-pi / 2), 11.0 * ease(HJ, HJ + .35, T) + .01, 0, .9 * bk, .10)
        q = np.random.default_rng(8).random((4, 46))                           # debu dan daun tergantung diam di udara
        p = np.stack((9 * (q[0] - .5), .4 + 5.0 * q[1], -7.5 + 9 * q[2]), 1)
        i = np.linalg.norm(p - m.eye, axis=1) > 2.0
        tabur(m, _tetes_emas(), p[i], np.broadcast_to(eye3, (i.sum(), 3, 3)), .05 * bk * (.6 + q[3][i]))


henti2 = henti3 = henti4 = henti5 = henti


@lru_cache(None)
def _tetes_emas():
    from benda import Cetakan
    return Cetakan(lambda g_: g_.ball(V(0, 0, 0), 1.0, KUNING_, .9, n=8, m=6))


@di_efek
def e_henti(T, eye):
    d = X.dinding_kejut(PH0, T - HJ, X.EMAS_, 16.0, 2.6, .7) + X.cincin_suar(PH0 + V(0, .3, 0), T - HJ, 16.0, X.EMAS_, .7, .04, V(0, 1, 0))
    if f(23.1) < T < HP:
        d += X.tersedot(V(.62, 2.1, .25), T, 1.5, X.ES_, 34, 2.6, benih=4, kuat=ease(f(23.1), f(23.5), T))
    return d


# ------------------------------------------------------------ lontar: satu pukulan, raja terbang membentur menara lalu jatuh
LB, LJ_, LD_ = f(25), f(26.5), f(27.35)
LAMBAT["lontar"] = [(HP - .1, 1), *_henti(HP, .16, .16, .10), *_henti(LB, .30, .12), (LJ_ - .35, 1), (LJ_ - .22, .55), (LJ_ - .02, .55), (LJ_ + .10, 1), (F1 + .1, 1)]
LB, LJ_, LD_ = (waktu("lontar", x) for x in (LB, LJ_, LD_))
TB = V(0, 11.3, -19.0)                                                         # membentur dinding di bawah jam
PL = V(0, 0, -9.0)                                                             # jatuh terduduk di sini
KP_ = V(.05, 2.45, -1.75)
DL_, DF_ = LB - HP, LJ_ + .12 - LB
GLR = Gerak("tock", (HP - .1, dict(h=PH1 + V(0, HT, 0), lean=-.12, r=TAPAK(PH1, -1, 1.5), l=TAPAK(PH1, 1, 1.5), ka=(-.55, 1.72, .22), ki=(.85, 2.4, .55), D=(-.22, .9, .42))), (HP, dict(h=PH1 + V(0, HT, 0), lean=.05)), (HP + .18 * DL_, dict(_TERPENTAL, h=PH1 + V(0, HT + .5, -1.0), lean=.35)), (HP + .55 * DL_, dict(h=V(.3, 5.6, -8.5), lean=-.75, bank=.3)), (HP + .82 * DL_, dict(h=V(.1, 9.4, -14.5), lean=-.5, bank=.1)),
            (LB, dict(h=TB, lean=.05, bank=0., ka=(-1.15, 2.35, .05), ki=(1.15, 2.35, .05), D=(-.35, 1, .1), r=("l", -.62, -1.12, .05, .2), l=("l", .62, -1.12, .05, .2))), (LB + .32 * DF_, dict(h=TB - V(0, .1, 0))), (LB + .50 * DF_, dict(h=TB - V(0, .5, -.6), lean=.5)), (LB + .82 * DF_, dict(h=V(0, 7.2, -14.5), lean=1.5, ka=(-.9, 2.6, .5), ki=(.9, 2.6, .5))), (LJ_ + .12, dict(h=V(0, 1.1, -9.4), lean=.6, r=("l", -.3, -.5, 1.0, .8), l=("l", .3, -.5, 1.0, .8))),
            (LJ_ + .20, dict(h=PL + V(0, .55, 0), lean=-.18, r=("l", -.34, -.38, 1.12, .9), l=("l", .34, -.38, 1.12, .9), ka=(-.75, 1.45, .55), ki=(.7, 1.3, .5), D=(-.5, 1, .2))), (LJ_ + .30, dict(h=PL + V(0, .78, .1), lean=-.05)), (LJ_ + .42, dict(h=PL + V(0, .55, .1), lean=-.12)), (F1 + .1, dict(h=PL + V(0, .55, .1))))


def lontar(m, T):
    C = lambda t: waktu("lontar", t)
    seting(m, T, retak=.35 * ease(LB, LB + .12, T), redup=.45 * ease(HP - .05, HP, T) * (1 - ease(HP + .15, HP + .5, T)))
    x = ease(HP + .35, HP + .75, T)
    ka = lerp(V(-.10, 2.15, 1.15), V(-.30, 1.63, .15), x)
    zems(m, T, Z0, pi, id="lz", ka=tuple(ka) if x < 1 else None, jari=("batu", None), arah=(V(0, .1 - .6 * x, 1), None), lean=.22 * (1 - x), turn=.25 * (1 - x), daya=float(.9 * (1 - ease(HP + .5, HP + 1.0, T))), angin=1 - x, rasa=dict(mata=.66, lirik=(0, .3)))
    d = T > HP
    du = ease(LJ_ + .25, LJ_ + .5, T)
    raja_g(m, T, GLR, "lr", kembang=ease(HP, HP + .1, T) * (1 - ease(LJ_, LJ_ + .2, T)), jari=(None, "kertas"), rasa=dict(buka=.75 * (1 - du) + .15, mata=1.45 - .45 * du, sedih=.7 * (1 - du), marah=.9 * du, senyum=-.3, lirik=(.4 * sin(7 * T) * denyut(LJ_ + .1, F1, T), 0)))
    debu(m, TB + V(0, 0, 1), T - LB, 5.0, 14, 1.0, .5)
    hambur(m, T - LB, TB + V(0, 0, .2), 51, 34, 10.0, V(0, 3, 4), .42, 16, .12, 3.0, (0, 1, 0), gigi=1)
    debu(m, PL, T - LJ_ - .16, 3.4, 14, 1.0, .5)
    for j in range(5):
        debu(m, V(0, 0, -2.5 - 1.6 * j), T - HP - .05 * j, 2.2, 7, .7, .35)


lontar2 = lontar3 = lontar4 = lontar5 = lontar


@di_efek
def e_lontar(T, eye):
    d = X.pukulan(KP_, T - HP, 3.0, X.ES_, None, 60, benih=5, kilat=.45, laju=2.4) + X.cincin_suar(KP_, T - HP, 9.0, X.ES_, .32, .04) + X.cincin_suar(KP_ + V(0, 0, -1.0), T - HP - .03, 6.0, X.ES_, .34, .05, V(0, 0, -1))
    return d + X.pukulan(TB + V(0, -.8, .6), T - LB, 4.0, X.EMAS_, None, 50, benih=6, kilat=.15, laju=2.0) + X.cincin_suar(TB, T - LB, 9.0, X.EMAS_, .4, .04) + X.garis_laju(KP_, TB, T - HP, X.ES_, 1.4, 34, .3, 7)


def _pr(nama, g_, t, x=0, y=0, z=0):
    """Letak pinggul raja pada detik video t, digeser; dipakai kamera."""
    return tuple(g_(waktu(nama, t))[0] + V(x, y, z))


_lt = lambda t, *d: _pr("lontar", GLR, t, *d)
_AYUN = dict(cobab=(11, .10), cobab2=(9, .07), cobac=(4, .09), cobac2=(8, .05), cobad=(11, .09), cobae=(10, .08), kilasa=(5, .04), henti2=(9, .06), henti3=(11, .09), henti5=(11, .09), lontar=(5, .04), lontar4=(10, .09))


def bidik_l(nama, kunci, *a, **k):
    """Kamera pertarungan: selain kuncinya, letaknya terus mengitari dan mendekati titik lihat searah gerak yang sudah ada."""
    if nama in _AYUN:
        sd_, dk = _AYUN[nama]
        t0, t1 = kunci[0][0], kunci[-1][0]
        pr = lambda q: (lambda d: (float(np.arctan2(d[0], d[2])), float(np.linalg.norm(d))))(V(*q[1]) - V(*q[2]))
        (a0, r0), (a1, r1) = pr(kunci[0]), pr(kunci[-1])
        sa = -1.0 if (a1 - a0 + pi) % (2 * pi) - pi < 0 else 1.0
        sr = 1.0 if r1 > r0 * 1.03 else -1.0
        out = []
        for t, e, q, *z in kunci:
            u = 2 * (t - t0) / (t1 - t0) - 1
            d = rot(np.deg2rad(sd_) * sa * u) @ (V(*e) - V(*q)) * (1 + sr * dk * u)
            out.append((t, tuple(V(*q) + d), q, *z))
        kunci = out
    return bidik(nama, kunci, *a, **k)


BIDIKAN_LAGA = [
    bidik_l("cobaa", [(F0 - .02, (-3.0, .7, 5.2), (0, 5.6, -5.0), 66, -8), (f(.7), (-2.7, .6, 4.6), (-.2, 3.4, -3.0), 62, -2), *_hentak(f(1), (-2.6, .6, 4.5), (-.3, 2.2, -2.4), 58, 0, (-2.9, .5, 5.2), (-.3, 2.3, -2.4), 66, 5), (f(1.35), (-2.6, .7, 4.8), (-.3, 2.3, -2.3), 60, 3)], "siang", (0, 0, -3), 26, .06),
    bidik_l("cobaa2", [(f(1.33), (.9, 1.3, 4.4), (-.3, 2.3, -2.2), 54, 6), *_hentak(f(2), (.3, 1.4, 3.9), (-.2, 2.3, -2.2), 50, 2, (-.3, 1.0, 4.6), (.4, 2.5, -2.4), 62, -5), (f(2.42), (-.5, 1.1, 4.8), (1.6, 2.9, -3.6), 62, -6)], "siang", (0, 0, -3), 24, .06),
    bidik_l("cobaa3", [(f(2.40), (10.4, 2.1, -2.4), (8.7, 2.5, -8.7), 58, 7), (f(2.9), (10.8, 1.9, -1.8), (8.9, 2.5, -8.8), 60, -3), (f(3.5), (10.6, 2.0, -2.0), (7.9, 3.3, -8.4), 60, 3)], "siang", (6, 0, -8), 22, .07),
    bidik_l("cobaa4", [(f(3.48), (-5.8, 2.8, 4.4), (1.4, 3.2, -4.2), 60, 5), (f(4.02), (-4.2, 1.0, 5.0), (.2, 5.8, -6.0), 64, -6)], "siang", (0, 0, -4), 30, .07),
    bidik_l("cobab", [(f(4) - .01, (-2.6, 1.4, -5.6), (0, 3.2, -12.8), 62, 8), (f(4.5), (-1.6, 1.8, -5.0), (0, 3.4, -12.8), 58, 0), (f(5.05), (-1.0, 2.0, -4.6), (0, 3.3, -12.8), 60, -5)], "siang", (0, 0, -11), 26, .08),
    bidik_l("cobab2", [(f(5.03), (2.5, 2.1, -6.9), (0, 2.35, -.7), 50, -6), (f(5.5), (2.0, 2.0, -7.4), (0, 2.3, -1.5), 46, 0), (f(6.02), (1.4, 2.0, -7.4), (.1, 2.3, -3.1), 46, 6)], "siang_", (0, 0, -2), 22, .07),
    bidik_l("cobab3", [(f(6.0), (-1.5, 2.6, -.6), (0, 4.6, -12.0), 62, -7), (f(6.3), (-1.3, 3.4, -4.6), (0, 7.2, -17.0), 58, -2), *_hentak(f(6.42), (-1.5, 6.6, -9.4), (0, 8.8, -18.6), 50, 1, (-1.9, 6.4, -9.0), (0, 9.0, -18.6), 58, 5), (f(7.35), (-1.2, 7.0, -10.6), (0, 9.3, -18.6), 46, 1)], "siang", (0, 0, -16), 30, .06),
    bidik_l("cobab4", [(f(7.33), (4.6, 1.1, 2.6), (0, 5.2, -11.0), 62, 6), (f(8.02), (3.4, 1.0, 2.9), (0, 3.8, -11.0), 60, -4)], "siang", (0, 0, -8), 32, .08),
    bidik_l("cobac", [(f(8), (-2.5, .9, 4.6), (0, 3.9, -12), 60, -7), (f(8.9), (-2.1, .8, 4.0), (0, 3.9, -9), 60, 0), (f(9.35), (-1.9, .8, 3.9), (0, 3.9, -6), 64, 4)], "siang", (0, 0, -6), 32, .08),
    bidik_l("cobac2", [(f(9.33), (10.2, 1.6, -1.6), (0, 4.1, -3.0), 66, 5), *_hentak(f(9.5), (9.8, 1.6, -1.6), (0, 4.0, -2.8), 62, 2, (10.2, 1.2, -1.4), (0, 4.2, -2.8), 70, -4), *_hentak(f(10), (9.9, 1.6, -1.8), (0, 4.0, -2.9), 62, 1, (10.3, 1.1, -1.4), (0, 4.2, -3.6), 72, 5), (f(10.22), (10.2, 1.1, -2.2), (0, 4.3, -5.0), 72, 4)], "samping", (0, 0, -3), 26, .05),
    bidik_l("cobac3", [(f(10.20), (-3.6, 3.4, 1.8), (0, 4.6, -10), 62, 7), (f(10.6), (-3.0, 3.6, -2.6), (0, 5.2, -15), 58, 0), *_hentak(f(10.85), (-1.8, 3.7, -5.0), (0, 5.0, -17), 54, -2, (-2.2, 3.4, -4.0), (0, 4.8, -17), 64, 5), (f(11.45), (-1.6, 3.8, -5.0), (0, 4.6, -16), 58, 0)], "siang", (0, 0, -12), 34, .07),
    bidik_l("cobac4", [(f(11.43), (5.0, 1.0, 3.2), (0, 3.8, -6.0), 62, 5), (f(12.02), (4.2, .9, 3.8), (0, 4.2, -10.0), 62, -3)], "siang", (0, 0, -6), 32, .07),
    bidik_l("cobad", [(f(12), (-3.5, 1.6, 4.9), (-.05, 2.85, -1.6), 54, -5), (f(12.7), (-3.2, 1.7, 4.5), (-.05, 2.85, -1.6), 52, -1), *_hentak(f(13), (-3.2, 1.7, 4.4), (-.05, 2.85, -1.6), 50, 1, (-3.6, 1.2, 4.9), (.0, 2.5, -2.6), 60, -5), (f(14.01), (-3.3, 1.4, 4.6), (.0, 2.5, -2.4), 56, 0)], "siang", (0, 0, -2), 24, .07),
    bidik_l("cobae", [(f(14), (-7.2, 2.5, -6.2), (.2, 1.9, -3.2), 54, 6), (f(14.8), (-6.4, 2.1, -5.2), (.0, 1.8, -1.9), 54, 1), *_hentak(f(15), (-6.0, 2.0, -4.8), (.0, 1.7, -1.5), 50, 0, (-6.4, 1.3, -4.6), (.1, 1.7, -.7), 60, -5), (f(16.01), (-6.6, 1.5, -4.4), (.2, 1.7, -.4), 60, 3)], "siang_", (0, 0, -1), 24, .07),
    *[bidik_l(n, [(f(k), e, q, 54, r), *_hentak(waktu("x", f(k + .42)), tuple(lerp(V(*e), V(*q), .08)), q, 49, r * .3, tuple(lerp(V(*e), V(*q), -.08)), q2, 62, -r), (f(k + 1) + .01, tuple(lerp(V(*e), V(*q), -.05)), q2, 60, -.5 * r)], li, (0, 0, -3), 24, .05) for n, k, e, q, q2, r, li in (
        ("kilasa", 16, (8.8, 1.6, .2), (0, 2.6, -1.3), (0, 3.9, -1.9), 6, "samping"), ("kilasb", 17, (-3.2, 2.6, 4.2), (0, 2.5, -2.4), (0, 2.3, -3.6), -6, "siang"), ("kilasc", 18, (-6.4, 1.4, -4.6), (0, 2.5, -1.6), (.6, 2.8, -1.8), 7, "siang_"), ("kilasd", 19, (2.8, 1.4, 4.6), (0, 2.6, -2.2), (-.8, 2.7, -3.0), -7, "siang"))],
    bidik_l("henti", [(H0, (-2.0, .8, -1.6), (0, 3.2, -7.6), 60, 7), (HJ - .03, (-1.7, .8, -2.0), (0, 3.0, -7.6), 58, 2), (HJ + .12, (-2.0, 1.0, -1.2), (0, 3.2, -7.6), 66, -3), (f(21.05), (-1.7, 1.2, -1.0), (0, 3.1, -6.8), 62, -1)], "siang", (0, 0, -6), 28, .07),
    bidik_l("henti2", [(f(21.03), (6.2, 2.3, 3.0), (-.1, 2.6, -2.7), 54, -5), (f(21.5), (5.7, 2.4, 2.6), (-.1, 2.6, -2.1), 52, -2), (f(22.0), (5.2, 2.5, 2.2), (-.1, 2.6, -1.5), 51, 1)], "siang", (0, 0, -2), 24, .12),
    bidik_l("henti3", [(f(21.98), (-2.2, 2.55, -2.9), (.0, 2.70, 0), 42, -3), (f(22.3), (-2.0, 2.6, -2.7), (.0, 2.72, 0), 39, 0), (f(22.62), (-1.95, 2.6, -2.65), (.0, 2.72, 0), 38, 1)], "siang_", (0, 0, 0), 18, .12),
    bidik_l("henti4", [(f(22.60), (2.3, 3.1, 1.3), (.15, 3.6, -2.5), 50, 5), (f(22.9), (2.1, 3.2, 1.0), (.15, 3.65, -2.5), 47, 0), (f(23.22), (2.0, 3.3, .8), (.15, 3.7, -2.5), 45, -2)], "siang", (0, 0, -2), 18, .10),
    bidik_l("henti5", [(f(23.20), (4.2, 2.0, -3.9), (.3, 2.3, .0), 52, 6), (f(23.6), (3.7, 2.1, -3.7), (.3, 2.35, .0), 47, 1), (HP - .01, (3.3, 2.1, -3.6), (.25, 2.4, -.2), 44, -3)], "siang_", (0, 0, 0), 20, .07),
    bidik_l("lontar", [(HP - .02, (8.0, 1.9, .0), (.05, 2.7, -1.0), 50, -3), (HP + .12, (8.6, 1.3, .4), (.05, 2.9, -1.2), 62, 6), (HP + .30, (8.1, 1.3, .1), (.05, 2.9, -1.3), 58, 3)], "samping", (0, 0, -2), 24, .05),
    bidik_l("lontar2", [(HP + .28, (-2.0, 2.0, 3.2), (.1, 5.0, -8), 66, -8), (f(25) - .03, (-1.8, 6.2, -5.4), (.1, 10.6, -18.5), 60, -1), (f(25) + .10, (-2.2, 6.4, -4.6), (0, 11.6, -18.9), 68, 6), (f(25) + .50, (-1.8, 7.0, -6.4), (0, 11.6, -18.9), 60, 2)], "siang", (0, 0, -14), 34, .06),
    bidik_l("lontar3", [(f(25) + .48, (3.4, 1.0, -4.6), (0, 8.0, -15.0), 62, 7), (f(26.5) - .05, (3.0, .9, -4.4), (0, 3.6, -11.0), 58, 2), (f(26.5) + .18, (3.0, .9, -4.2), (0, 1.6, -9.2), 60, -4), (f(27.3), (2.3, 1.2, -4.9), (0, 1.9, -9.0), 54, 0)], "siang", (0, 0, -9), 26, .07),
    bidik_l("lontar4", [(f(27.28), (-1.3, 1.3, -5.7), (0, 2.1, -9.0), 46, -5), (f(27.7), (-1.1, 1.5, -6.1), (0, 2.2, -9.0), 43, -1), (F1 + .16, (-.9, 1.6, -6.3), (0, 2.25, -9.0), 42, 1)], "siang", (0, 0, -9), 20, .10),
]
