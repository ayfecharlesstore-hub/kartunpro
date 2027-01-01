# ############################################################ sesudah bulan terbelah: semua menyerah, nyamuknya masih hidup
_ta = [T_BULAN + .44, T_MENDARAT - .02, T_SERAH - .02, T_KENA - .02]
buka_bulan = lambda T: lerp(.44, .66, ease(T_BULAN, T_SERAH + .6, T))
O5L = V(-7.5, YL + 1.2, -47)                                                   # bangkai kapal Brask mengapung di laut


def bangkai(m, T, dekat=False):
    """Sisa-sisa armada yang mengapung di laut."""
    if HL.merekam():
        return
    def satu(c, p, R, goy=1.0):
        a = .035 * goy
        tabur(m, c, np.asarray(p, float) + V(0, .35 * sin(1.2 * T + p[0]), 0), R @ roll(a * sin(1.1 * T + p[2])) @ tilt(a * sin(.9 * T + p[0])))
    satu(Ar.kapal(1, False), O5L, rot(.25) @ roll(.07), .0)
    satu(Bentuk(_tiang_gelondong()[0][0].b), O5L, rot(.25) @ roll(.07), 0)
    a, b = Ar.kapal_belah(*BELAH["panjang"], 1)
    satu(a, V(24, YL + 1, -78), rot(-.5) @ roll(.9))
    satu(b, V(46, YL + 1.5, -100), rot(.6) @ roll(-.8))
    for k, w in enumerate(_roti()):
        if k % 2:
            satu(w, V(-44 + 9 * k, YL - 1, -84 - 7 * (k % 3)), rot(.5 * k) @ tilt(.5 + .2 * k))
    satu(Ar.kapal_belah(*BELAH["serong"], 1)[1], V(-62, YL, -120), rot(1.0) @ roll(.2))
    satu(Ar.kapal(0), V(66, YL + 2, -150), rot(-.9) @ roll(.12))


def _langit_sisa(m, T):
    awan(m, AWAN_P[[6, 7, 8, 9, 10]] + V(0, 6, -20), AWAN_S[[6, 7, 8, 9, 10]], np.arange(5) * .7)


# ------------------------------------------------------------ semua menoleh ke bulan
def nganga(m, T):
    seting(m, T, bulan_=buka_bulan(T))
    armada_(m, T, "roti", (0, 5, 9), awan_=())
    k = ease(T_BULAN + .5, T_BULAN + .8, T)
    brask(m, T, K5 + V(.8, 0, -.4), pi, "ng", topi=0.0, ka=(-.55, 1.45, .2), ki=(.55, 1.45, .2), lean=-.16, nod=-.15, rasa=dict(mata=1.4, buka=.8))
    if not HL.merekam():
        Ar.pasukan(m, K5 + np.array([(-3.6, 0, -.6), (-2.3, 0, -2.0), (-1.1, 0, .6), (2.9, 0, .2), (4.0, 0, -1.6)]), pi, "kaku", topi=0, T=T, goyang=.01)


# ------------------------------------------------------------ Zems turun kembali ke bukit
ZM_ = BK + V(.0, 0, .3)
GMR = Pendekar([(T_MENDARAT - .5, dict(h=tuple(ZM_ + V(0, 17, -5)), yaw=.35, lean=.1, r=("l", -.20, -1.20, -.10, -.3), l=("l", .20, -1.10, .15, .1))), (T_MENDARAT + .05, dict(h=tuple(ZM_ + V(0, HZ + 1.6, -.3)))), (T_MENDARAT + .14, dict(h=tuple(ZM_ + V(0, HZ - .42, 0)), lean=.35, r=("w", *(ZM_ + V(-.30, 0, .30))), l=("w", *(ZM_ + V(.28, 0, -.30))))), (T_MENDARAT + .30, dict(h=tuple(ZM_ + V(0, HZ - .36, 0)), lean=.28)), (T_MENDARAT + .62, dict(h=tuple(ZM_ + V(0, HZ - .03, 0)), lean=.0)), (T_MENDARAT + 2, dict(h=tuple(ZM_ + V(0, HZ - .03, 0)), lean=.0))],
               [(T_MENDARAT - .5, dict(ka=(-.95, 1.60, -.05), D=(-.45, -.75, -.25))), (T_MENDARAT + .14, dict(ka=(-.92, 1.55, .35), D=(-.80, -.25, .35))), (T_MENDARAT + .6, dict(ka=(-.64, 1.42, .38), D=(-.20, -.85, .40))), (T_MENDARAT + 2, dict(ka=(-.64, 1.42, .38), D=(-.20, -.85, .40)))])


def darat(m, T):
    seting(m, T, bulan_=buka_bulan(T), gunung_=.9)
    bangkai(m, T)
    _langit_sisa(m, T)
    zems_p(m, T, GMR, "dr", rasa=dict(mata=.66, marah=.3), daya=float(1 - ease(T_MENDARAT + .18, T_MENDARAT + .42, T)))
    debu(m, ZM_, T - T_MENDARAT - .12, 3.0, 14, .9, .5)
    if HL.merekam():
        return
    sarung_bukit(m, isi=False)


@di_efek
def e_darat(T, eye):
    return X.dinding_kejut(ZM_ + V(0, .05, 0), T - T_MENDARAT - .12, X.ES_, 4.5, .9, .4)


# ------------------------------------------------------------ "We surrender!"
R5L = rot(.25) @ roll(.07)
_o5 = lambda x, y, z: tuple(O5L + R5L @ V(x, y, z))


def serah(m, T):
    seting(m, T, bulan_=buka_bulan(T))
    bangkai(m, T)
    _langit_sisa(m, T)
    b = bicara(T, *U["we surrender"][:2])
    tr = .03 * sin(37 * T)
    brask(m, T, O5L + R5L @ V(0, 0, 3.0), .25, "sr", topi=0.0, ka=(-.60 + tr, 3.35, .15), ki=(.60 - tr, 3.35, .15), jari=("kertas", "kertas"), arah=(V(-.1, 1, .1), V(.1, 1, .1)), telapak=(V(0, 0, 1), V(0, 0, 1)), lean=.02, bank=.05 * sin(8 * T), rasa=dict(buka=b, sedih=1.0, mata=1.3, senyum=-.3, lirik=(.15 * sin(9 * T), .25)))
    if HL.merekam():
        return
    p = np.array([(-3.4, 0, 1.8), (-2.0, 0, .4), (2.0, 0, .5), (3.5, 0, 1.9), (-3.0, 0, 5.2), (3.1, 0, 5.4)])
    Ar.pasukan(m, O5L + p @ R5L.T, .25, "kaget", topi=0, T=T, goyang=.04)
    for i in (0, 3, 1):                                                        # bendera putih
        c = O5L + R5L @ (p[i] + V(.86, 2.98, .22))
        a = .30 * sin(7 * T + i)
        d = unit(V(sin(a), 1, .1))
        m.rod(c - .5 * d, c + 1.9 * d, .045, CAT, KAYU_L, 7)
        m.rod(c - .5 * d, c + 1.9 * d, .070, 3, 0, 7)
        u, v = np.meshgrid(np.linspace(0, 1, 9), np.linspace(0, 1, 5))
        x = V(cos(.3 * sin(3 * T)), 0, .3)
        q = c + 1.9 * d - (v * .85)[..., None] * d + (u * 1.25)[..., None] * x + (.16 * u * np.sin(6 * u - 9 * T))[..., None] * V(0, .3, 1)
        for k in (1, -1):
            m.add(q[:, ::k], CAT, PUTIH_B, None, None, False)


# ------------------------------------------------------------ "Did I get it?": nyamuknya lewat lagi
NKN = Jalur((T_DENGUNG - .25, *(BK + V(-2.6, 3.3, -2.2))), (T_DENGUNG + .05, *(BK + V(-1.0, 3.5, -.8))), (T_DENGUNG + .25, *(BK + V(.35, 3.85, .0))), (T_DENGUNG + .50, *(BK + V(.66, 3.45, .5))), (T_DENGUNG + .80, *(BK + V(.30, 3.70, .6))), (T_DENGUNG + 1.1, *(BK + V(-.35, 3.75, .3))), (T_DENGUNG + 1.6, *(BK + V(.3, 3.7, .4))), dengung=.05)


def kena(m, T):
    seting(m, T, bulan_=.66, gunung_=.9)
    bangkai(m, T)
    _langit_sisa(m, T)
    b = bicara(T, *U["did i get it"][:2])
    u = ease(T_DENGUNG + .05, T_DENGUNG + .35, T)                              # harapannya padam
    x = ease(T_KENA, T_KENA + .25, T)
    zems(m, T, BK, 0.0, "kn", ka=(-.62, 1.42, .40), lepas=True, arah_alat=(-.18, -.85, .42), turn=.10 * sin(1.8 * T) * (1 - u), nod=-.20 * x * (1 - u) + .06 * u, lean=-.04 * (1 - u), rasa=dict(buka=.55 * b, mata=lerp(1.05, .50, u), marah=lerp(0, .15, u), alis=lerp(.35, -.35, u), senyum=lerp(.30, -.14, u), lirik=(lerp(.25 * sin(3 * T), .5 * sin(5.5 * (T - T_DENGUNG)), u), .30 * (1 - u) + .15 * u)))
    if HL.merekam():
        return
    sarung_bukit(m, isi=False)
    if T > T_DENGUNG - .25:
        si_nyamuk(m, T, NKN, besar=1.15, ekor=.45, tebal=.038, rasa=dict(ngantuk=.6), isi=.9)


kena2 = kena


# ------------------------------------------------------------ "Wait. A mosquito?"
def tunggu(m, T):
    seting(m, T, bulan_=.66)
    bangkai(m, T)
    _langit_sisa(m, T)
    b = bicara(T, mulai("wait"), akhir("a mosquito"))
    t1 = mulai("a mosquito")
    u = ease(akhir("wait") + .05, t1 - .05, T)                                 # mencondong, menyipit
    brask(m, T, O5L + R5L @ V(0, 0, 3.0), .25, "tg", topi=0.0, ka=tuple(lerp(V(-.72, 2.95, .25), V(-.95, 2.0, .55), u)), ki=tuple(lerp(V(.72, 2.95, .25), V(.34, 2.05, .95), u)), jari=("kertas", "tunjuk"), arah=(V(-.25, 1, .15), V(.0, .55, .9)), telapak=(V(.1, 0, 1), None), lean=lerp(-.02, .22, u), turn=.10 * sin(2.4 * T) * u, rasa=dict(buka=b, mata=lerp(1.2, .78, u), alis=.35 * u, sedih=.3 * (1 - u), marah=.15 * u, senyum=-.15, lirik=(.35 * sin(3.2 * T), .1)))
    if not HL.merekam():
        p = np.array([(-3.4, 0, 1.8), (-2.0, 0, .4), (2.0, 0, .5), (3.5, 0, 1.9)])
        Ar.pasukan(m, O5L + p @ R5L.T, .25, "kaku", topi=0, T=T, goyang=.01)


# ------------------------------------------------------------ "It started it.": bahu diangkat, pedang dilempar pulang ke sarungnya
T_LEMPAR = akhir("it started it") - .12
T_MASUK = T_LEMPAR + .40
ZL = V(-.15, 0, .95)
SL_ = -D_SARUNG


def mulai_(m, T):
    seting(m, T, bulan_=.66, gunung_=.9)
    bangkai(m, T)
    _langit_sisa(m, T)
    b = bicara(T, *U["it started it"][:2])
    a = ease(T_MULAI, T_MULAI + .20, T) * (1 - ease(T_LEMPAR + .1, T_LEMPAR + .45, T))
    an = ease(T_LEMPAR - .24, T_LEMPAR - .06, T) * (1 - ease(T_LEMPAR - .05, T_LEMPAR + .05, T))
    lp = ease(T_LEMPAR - .04, T_LEMPAR + .04, T)
    pulang = ease(T_LEMPAR + .12, T_LEMPAR + .40, T)
    pegang_ = T < T_LEMPAR
    ka = lerp(lerp(V(-.72, 1.45, .45), V(-.66, 1.15, .55), an), V(-.95, 2.25, .15), lp)
    ka = lerp(ka, V(-.30, 1.63, .15), pulang)
    ki = lerp(V(.30, 1.63, .15), V(.80, 1.95, .72), a)
    zems(m, T, ZL, 0.0, "ml", ka=tuple(ka) if pulang < 1 else None, ki=tuple(ki) if a > 0 else None, lepas=pegang_, arah_alat=tuple(unit(lerp(V(-.25, -.80, .45), V(-.2, -.55, .75), an))) if pegang_ else None, jari=(None if pegang_ else "kertas", "kertas"), arah=(None if pegang_ else V(-.3, 1, -.2), V(.75, .25, .5)), telapak=(None, V(-.1, 1, .1)), bob=.06 * a, turn=-.06 * a, bank=.05 * a, rasa=dict(buka=.55 * b, mata=.58, alis=.10 * a - .2, marah=.0, senyum=-.10, lirik=(.25 * (1 - ease(T_MULAI + .5, T_MULAI + .7, T)) - .4 * pulang * (1 - ease(T_MASUK + .1, T_MASUK + .3, T)), 0)))
    if HL.merekam():
        return
    x = (T - T_LEMPAR) / (T_MASUK - T_LEMPAR)
    sarung_bukit(m, isi=x >= 1, cabut=.0)
    if 0 <= x < 1:                                                             # pedang melayang berputar, lalu masuk lurus ke sarung
        a_ = ZL + V(-.95, 2.30, .15)
        q = lerp(a_, P_SARUNG + .95 * D_SARUNG, ease(0, .80, x)) + V(0, 1.5 * 4 * min(x / .8, 1) * (1 - min(x / .8, 1)) * .55, 0)
        sp = -(1 - ease(0, .78, x)) * pi                              # berputar ke arah luar, menjauhi kepala
        D = putaran(V(0, 0, 1) * sp)[0] @ SL_
        if x > .78:
            q = P_SARUNG + lerp(.95, .0, (x - .78) / .22) * D_SARUNG
            D = SL_
        TP.pedang(m, q, D, V(.1, 0, 1), 0.0, 1.0 if x < .78 else float(np.clip((x - .78) / .22 * 0 + lerp(.50, .05, (x - .78) / .22), .05, 1)))
    si_nyamuk(m, T, lambda_jalur(lambda t: ZL + V(.50 * sin(2.1 * t + 2), 3.72 + .10 * sin(3.3 * t), .15 + .25 * cos(2.1 * t))), besar=1.1, ekor=.45, tebal=.035, rasa=dict(ngantuk=.6), isi=.9)


mulai_2 = mulai_


@di_efek
def e_mulai_(T, eye):
    return X.pukulan(P_SARUNG, T - T_MASUK, .55, X.ES_, None, 12, benih=4, kilat=.3) + X.cincin_suar(P_SARUNG, T - T_MASUK, 1.4, X.ES_, .28, .05)


BIDIKAN_AKHIR = [
    bidik("nganga", [(T_BULAN + .44, _k5(-.9, 4.3, 6.1), _k5(.3, 6.0, -12), 60, -4), (T_MENDARAT - .02, _k5(-.5, 4.5, 5.6), _k5(.3, 6.4, -12), 57, 1)], "siang", tuple(K5), 18, .10),
    bidik("darat", gb([(T_MENDARAT - .02, (2.9, 1.0, 4.0), (.0, 3.6, 0), 56, 6), (T_MENDARAT + .14, (2.7, 1.1, 3.8), (.0, 2.1, 0), 54, 0), (T_SERAH - .02, (2.2, 1.7, 3.6), (.0, 2.4, 0), 50, -2)]), "siang", tuple(BK), 16, .08),
    bidik("serah", [(T_SERAH - .02, _o5(-2.8, 2.4, 12.0), _o5(0, 3.0, 3.0), 52, 5), (T_SERAH + .5, _o5(-1.9, 2.7, 10.6), _o5(0, 3.1, 3.0), 50, 0), (T_KENA - .02, _o5(-1.2, 2.9, 9.8), _o5(0, 3.2, 3.0), 49, -2)], "siang", tuple(O5L), 18, .10),
    bidik("kena", gb([(T_KENA - .02, (1.3, 2.0, 3.3), (.0, 2.72, 0), 46, -4), (T_KENA + .55, (.9, 2.2, 3.1), (.0, 2.74, 0), 45, 0), (T_DENGUNG + .02, (.55, 2.35, 3.0), (.0, 2.78, 0), 45, 1)]), "siang", tuple(BK), 14, .12),
    bidik("kena2", gb([(T_DENGUNG + .0, (.5, 2.4, 3.6), (.0, 3.02, 0), 52, 2), (T_TUNGGU - .02, (.15, 2.5, 3.3), (.0, 3.04, 0), 51, -2)]), "siang", tuple(BK), 14, .12),
    bidik("tunggu", [(T_TUNGGU - .02, _o5(1.7, 2.9, 9.2), _o5(.0, 3.5, 3.0), 48, -4), (mulai("a mosquito") - .1, _o5(1.1, 3.2, 8.5), _o5(.0, 3.5, 3.2), 46, 0), (T_MULAI - .02, _o5(.5, 3.4, 8.0), _o5(.0, 3.5, 3.4), 45, 2)], "siang", tuple(O5L), 16, .12),
    bidik("mulai_", [(T_MULAI - .02, tuple(ZL + V(-1.0, 2.1, 3.5)), tuple(ZL + V(.05, 2.84, 0)), 53, 4), (T_LEMPAR - .22, tuple(ZL + V(-.5, 2.2, 3.2)), tuple(ZL + V(.05, 2.88, 0)), 52, 0)], "siang", (0, 0, 0), 14, .12),
    bidik("mulai_2", [(T_LEMPAR - .24, (-3.3, 1.9, 5.3), (-.60, 2.25, .2), 54, -3), (T_TIDUR, (-3.0, 1.7, 5.0), (-.65, 1.95, .2), 52, 1)], "siang", (0, 0, 0), 14, .10),
]
