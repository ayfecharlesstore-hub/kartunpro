# ############################################################ AKSI 1 (24 ketuk): duel cermin. Keduanya setangkup putar, jadi tiap gerakan sama dan bilah bertemu di tengah
MZ = dict(mata=.72, marah=.45, senyum=.05)                                     # wajah Zems saat bertarung: tenang, sedikit senang
MB = dict(mata=1.05, marah=.85, senyum=.35)


def panggung(m, T, n, lewat=(), debu_=()):
    seting(m, T)
    pilar_semua(m, T, n, lewat)
    if debu_:
        debu_pilar(m, T, n, debu_)
    tanpa_bayang(m)


# ------------------------------------------------------------ A: saling menerjang, bentrok pertama
_A = [f(0), f(1), f(2)]
LAMBAT["laju"] = [(f(0) - .4, 1), (f(1.9), 1), *_henti(f(2), .20, .16, .08, .02), (f(4), 1)]
A2_ = waktu("laju", f(2))
VL = 11.5                                                                      # laju lari
_zl = lambda t: -DJ - .05 - VL * max(0.0, A2_ - .10 - t)


def _lari(t0, t1, zf, langkah=1.9, x=.20):
    """Kunci kaki berlari: tiap langkah satu telapak menapak. Mengembalikan kunci badan."""
    k, t, n = [], t0, 0
    L = langkah / VL
    while t < t1:
        z = zf(t)
        s = 1 if n % 2 else -1
        tp, ay = ("l", "r") if s > 0 else ("r", "l")
        k.append((t, dict(h=(0, HZ - .22, z), lean=.62, **{tp: ("w", x * s, 0, z + .30), ay: ("l", -x * s, -.62, -.75, -1.1)})))
        k.append((t + .5 * L, dict(h=(0, HZ - .02, zf(t + .5 * L)), **{tp: ("l", x * s, -1.05, -.62, -.9), ay: ("l", -x * s, -.75, .70, .3)})))
        t += L
        n += 1
    return k


GLJ = Pendekar(_lari(f(0) - .4, A2_ - .26, _zl) + [(A2_ - .12, dict(h=(0, HZ + .12, -DJ - .6), lean=.10, r=("l", -.2, -.95, -.55, -.6), l=("l", .2, -.80, .45, .2))), (A2_, dict(h=(0, HZ - .22, -DJ), lean=.30, r=("w", -.28, 0, -DJ - .75), l=("w", .26, 0, -DJ + .40))), (A2_ + .10, dict(h=(0, HZ - .26, -DJ - .02), lean=.26)), (A2_ + .4, dict(h=(0, HZ - .16, -DJ - .25), lean=.10)), (A2_ + 1, dict(h=(0, HZ - .14, -DJ - .3), lean=.08))],
               [(f(0) - .4, dict(ka=(-.95, 1.62, -.30), D=(-.50, -.30, -.81))), (A2_ - .30, dict(ka=(-.95, 1.66, -.28), D=(-.50, -.20, -.84))), *kena(A2_, "silang", .18)])
DLJ = Duel("lj", GLJ, [A2_], putar_=YJ)


def laju(m, T):
    panggung(m, T, "laju", debu_=(0, 1))
    b = 1 - ease(A2_ + .1, A2_ + .5, T)
    DLJ(m, T, MZ, dict(MB, buka=.35 * b), angin=.8 * (T < A2_))
    bekas_duel(m, DLJ, T - A2_, "silang")
    for k in range(7):                                                         # debu di jejak lari
        t = f(0) + .135 * k
        for s in (1, -1):
            debu(m, DLJ.dunia(V(0, 0, s * _zl(t))), T - t, 1.5, 5, .7, .4)
    for s in (1, -1):
        debu(m, DLJ.dunia(V(0, 0, s * DJ)), T - A2_, 2.4, 9, .9, .5)


laju2 = laju3 = laju4 = laju


@di_efek
def e_laju(T, eye):
    c = DLJ.titik(A2_)
    return e_kena(c, T - A2_, 1.15, 2) + X.cincin_suar(V(0, .25, 0), T - A2_, 13, X.BAJA_, .45, .035, V(0, 1, 0)) + X.tanah_retak(V(0, .02, 0), T - A2_, X.ES_, 4.0, 1.6, 4.0)


# ------------------------------------------------------------ B: rentetan bentrokan, lalu dua gelombang yang saling menghapus
_kb = [(3, "datar"), (3.5, "balik"), (4, "bawah"), (4.5, "atas"), (5, "silang")]
LAMBAT["rentet"] = [(f(2.5), 1)] + [q for k, _ in _kb for q in _henti(f(k), .32, .035 if k < 5 else .07, .045, .02)] + [(f(7), 1)]
TB_ = [waktu("rentet", f(k)) for k, _ in _kb]
W6 = waktu("rentet", f(6))
GRT = Pendekar([(TB_[0] - .5, dict(h=(0, HZ - .12, -DJ - .3), lean=.05, **TAPAK_(0, -DJ - .3)))] + [q for i, t in enumerate(TB_) for q in (
    (t - .10, dict(h=(0, HZ - .02 + (.18 if i == 3 else 0), -DJ - .18), yaw=(.35, -.35, .30, .0, .25)[i], lean=(.0, .0, .16, -.14, -.05)[i], bank=(.0, .0, -.10, .0, .0)[i])),
    (t, dict(h=(0, HZ - (.20, .18, .34, .14, .24)[i], -DJ), yaw=(-.22, .25, -.15, .0, -.2)[i], lean=(.16, .14, .24, .22, .30)[i], bank=0., **(dict(r=("w", -.28, 0, -DJ - .60), l=("w", .26, 0, -DJ + .42)) if i % 2 == 0 else dict(r=("w", -.26, 0, -DJ + .38), l=("w", .30, 0, -DJ - .62))))),
    (t + .06, dict(h=(0, HZ - .18, -DJ - .05))))] + [
    (TB_[4] + .18, dict(h=(0, HZ - .30, -DJ - 1.6), yaw=0., lean=.28, r=("w", -.34, 0, -DJ - 2.3), l=("w", .30, 0, -DJ - 1.2))), (W6 - .16, dict(h=(0, HZ - .26, -DJ - 2.3), yaw=.5, lean=.0, r=("w", -.34, 0, -DJ - 2.9), l=("w", .30, 0, -DJ - 1.8))), (W6, dict(h=(0, HZ - .34, -DJ - 2.1), yaw=-.35, lean=.34, l=("w", .30, 0, -DJ - 1.3))), (W6 + .4, dict(h=(0, HZ - .28, -DJ - 2.1), yaw=-.25, lean=.22))],
    [(TB_[0] - .5, SIAGA)] + [q for t, (_, j) in zip(TB_, _kb) for q in kena(t, j, .12, .07, sisa=False)] + [(W6 - .15, dict(ka=(-.95, 2.35, -.20), D=(-.75, .45, -.50))), (W6 - .04, dict(ka=(-.50, 2.15, .85), D=(-.45, .15, .88))), (W6 + .01, dict(ka=(.10, 1.90, .95), D=(.70, -.05, .70))), (W6 + .07, dict(ka=(.34, 1.75, .74), D=(.96, -.15, .05))), (W6 + .5, dict(ka=(.30, 1.70, .74), D=(.95, -.2, .1)))])
DRT = Duel("rt", GRT, TB_, putar_=YJ)
W6b = W6 + .17                                                                 # kedua gelombang bertemu


def rentet(m, T):
    panggung(m, T, "rentet", debu_=(0, 1))
    DRT(m, T, MZ, MB, angin=.4)
    for t, (_, j) in zip(TB_, _kb):
        bekas_duel(m, DRT, T - t, j)
    A = DRT.A
    for W, w in ((eye3, CAHAYA), (RPI, UNGU_C)):
        a, b = A @ W @ V(0, 2.0, -DJ - 1.2), A @ W @ V(0, 2.0, -.05)
        sabit(m, A @ W @ V(-.05, 1.95, -DJ - 1.9), A @ W @ np.column_stack((V(1, 0, 0), V(0, 0, 1), V(0, -1, 0))), 2.4, T - W6 + .05, 2.6, daya=1, lama=.28, warna=w)
        gelombang_tebas(m, a, b, T - W6 - .01, .16, kerangka_arah(b - a, A @ V(0, 1, 0)), 2.2, 2.9, warna=w)
    for s in (1, -1):
        debu(m, DRT.dunia(V(0, 0, s * (DJ + 1.2))), T - TB_[4] - .06, 2.0, 8, .8, .5)
    for k in range(4):
        debu(m, V(0, .05, 0), T - W6b - .03 * k, 2.2 + 1.4 * k, 9, .9, .5)
    serpihan(m, T - W6b, V(0, .1, 0), 24, 7, .32, 21, (0, 3, 0), 14)


rentet2 = rentet3 = rentet4 = rentet5 = rentet


@di_efek
def e_rentet(T, eye):
    d = []
    for i, (t, (_, j)) in enumerate(zip(TB_, _kb)):
        d += e_kena(DRT.titik(t), T - t, .62 + .2 * (i == 4), 3 + i)
    c = V(0, 2.0, 0)
    return d + X.pukulan(c, T - W6b, 1.7, X.ES_, 0, 34, benih=11, kilat=.45, laju=1.8) + X.pukulan(c, T - W6b, 1.5, X.UNGU_, 0, 34, benih=14, kilat=.25, laju=1.7) + X.cincin_suar(c, T - W6b, 12, X.BAJA_, .40, .035) + X.cincin_suar(V(0, .2, 0), T - W6b, 15, X.BAJA_, .45, .03, V(0, 1, 0))


# ------------------------------------------------------------ C: telapak beradu telapak, keduanya terlempar ke dinding pilar
YP = float(np.arctan2(23, 7))                                                  # sumbu lewat pilar 2 dan 3: Zems terlempar ke pilar 3 (-23, -7)
LP = float(np.hypot(23, 7)) - 3.55                                             # jarak permukaan pilar dari tengah
LAMBAT["tendang"] = [(f(6.5), 1), *_henti(f(7.5), .16, .17, .08, .02), (f(9), 1)]
TD = waktu("tendang", f(7.5))
GTD = Pendekar([(TD - .5, dict(h=(0, HZ - .25, -4.2), yaw=0., lean=.5, r=("w", -.25, 0, -4.0), l=("l", .2, -.9, -.6, -.8))), (TD - .28, dict(h=(0, HZ - .30, -2.9), lean=.35, l=("w", .22, 0, -2.5), r=("l", -.2, -.95, -.6, -.9))), (TD - .12, dict(h=(0, HZ + .22, -2.0), lean=-.15, r=("l", -.16, -.45, .75, .6), l=("l", .22, -1.0, -.2, -.6))),
                (TD, dict(h=(0, HZ + .42, -1.52), yaw=.25, lean=-.55, r=("w", -.02, 1.95, -.09, 1.45), l=("l", .20, -.80, -.45, -.9))), (TD + .07, dict(h=(0, HZ + .42, -1.60), lean=-.60)), (TD + .22, dict(h=(0, HZ + 1.1, -4.6), lean=-.75, r=("l", -.20, -.95, .75, .6), l=("l", .22, -.70, .85, .5))), (TD + .8, dict(h=(0, HZ + 4.0, -12.5), lean=-.95))],
               [(TD - .5, dict(ka=(-.95, 1.7, -.2), D=(-.5, -.3, -.8))), (TD, dict(ka=(-1.05, 2.2, -.15), D=(-.75, .55, -.35))), (TD + .3, dict(ka=(-1.0, 2.4, .35), D=(-.65, .70, .30))), (TD + .8, dict(ka=(-1.0, 2.4, .35), D=(-.65, .70, .30)))])
DTD = Duel("td", GTD, putar_=YP)


def tendang(m, T):
    panggung(m, T, "tendang")
    DTD(m, T, MZ, MB, angin=.6)
    for k in range(3):
        debu(m, V(0, .05, 0), T - TD - .02 * k, 2 + 1.2 * k, 9, .8, .5)


tendang2 = tendang


@di_efek
def e_tendang(T, eye):
    c = V(0, 2.0, 0)
    return X.pukulan(c, T - TD, 1.1, X.BAJA_, None, 26, benih=21, kilat=.35, laju=1.6) + X.cincin_suar(c, T - TD, 9, X.BAJA_, .4, .04) + X.cincin_suar(c, T - TD - .02, 5, X.BAJA_, .4, .05, DTD.A @ V(0, 0, 1))


# ------------------------------------------------------------ D: mendarat di dinding pilar, menolak, bertemu di udara
LAMBAT["dinding"] = [(f(8.3), 1), (f(9), 1), (f(9.06), .45), (f(9.5), .45), (f(9.62), 1.1), (f(10.9), 1.1), *_henti(f(11), .16, .18, .07, .02), (f(12.3), 1)]
TW, TO, TU = (waktu("dinding", f(k)) for k in (9, 9.6, 11))                    # kaki menyentuh dinding, menolak, bentrok di udara
YW, YU = 7.2, 9.0                                                              # tinggi di dinding dan di titik temu
_hw = -LP + .62                                                                # pinggul saat jongkok di dinding
GDD = Pendekar([(TW - .5, dict(h=(0, 6.2, _hw + 7.5), yaw=0., lean=-1.0, r=("l", -.22, -.95, .80, .6), l=("l", .22, -.80, .90, .5))), (TW - .14, dict(h=(0, YW - .1, _hw + 2.0), lean=-1.45 + 2.9, r=("l", -.24, -1.2, .1, 0), l=("l", .24, -1.2, .1, 0)) if 0 else dict(h=(0, YW - .05, _hw + 1.9), lean=-.4, r=("l", -.26, -.90, -.75, -.9), l=("l", .26, -.90, -.75, -.9))),
                (TW, dict(h=(0, YW, _hw + .25), lean=1.15, r=("w", -.30, YW - .35, -LP + .05), l=("w", .30, YW + .15, -LP + .05))), (TW + .10, dict(h=(0, YW - .02, _hw - .02), lean=1.30)), (TO - .04, dict(h=(0, YW + .02, _hw + .02), lean=1.35)), (TO + .08, dict(h=(0, YW + .25, _hw + 1.5), lean=1.25, r=("l", -.18, -1.15, -.35, -1.1), l=("l", .18, -1.05, -.55, -1.1))),
                (TU - .16, dict(h=(0, YU - 1.0, -DJ - 3.0), lean=1.05, r=("l", -.18, -1.1, -.55, -1.1), l=("l", .18, -.75, .15, .1))), (TU, dict(h=(0, YU - 2.15 + HZ, -DJ), lean=.35, r=("l", -.20, -1.0, -.55, -.8), l=("l", .22, -.75, .40, .2))), (TU + .12, dict(h=(0, YU - 2.12 + HZ, -DJ - .05), lean=.25)), (TU + .7, dict(h=(0, YU - 3.6 + HZ, -DJ - 2.6), lean=-.1, r=("l", -.2, -1.1, .2, .2), l=("l", .2, -.9, -.3, -.3)))],
               [(TW - .5, dict(ka=(-1.0, 2.4, .35), D=(-.65, .70, .30))), (TW, dict(ka=(-1.0, 1.9, -.1), D=(-.75, .1, -.65))), (TO + .1, dict(ka=(-.95, 1.7, -.2), D=(-.5, -.3, -.8))), *[(t, dict(d, ka=tuple(d["ka"]))) for t, d in kena(TU, "silang", .18)]])
DDD = Duel("dd", GDD, [TU], putar_=YP)
DDD.c = V(0, 0, 0)


def dinding(m, T):
    panggung(m, T, "dinding", debu_=(2, 3))
    DDD(m, T, MZ, MB, angin=.8)
    bekas_duel(m, Geser(DDD, YU - 2.15), T - TU, "silang", 2.6)
    for s in (1, -1):
        q = DDD.dunia(V(0, YW - .1, s * (LP - .2)))
        if not HL.merekam():
            for k in range(2):
                debu(m, q, T - TW - .05 * k, 2.0 + k, 9, .9, .5)
                debu(m, q, T - TO - .03, 2.8, 9, .9, .5)
        serpihan(m, T - TW, q - V(0, .9, 0), 18, 5, .32, 31 + s, DDD.A @ V(0, 2, -5 * s), 12)
        serpihan(m, T - TO, q - V(0, .9, 0), 22, 7, .42, 35 + s, DDD.A @ V(0, 2, -6 * s), 12)


class Geser:
    """Duel yang sama dengan titik temu dinaikkan."""

    def __init__(s, d, y):
        s.d, s.y, s.A = d, y, d.A

    def dunia(s, p):
        return s.d.dunia(np.asarray(p, float) + V(0, s.y, 0))


dinding2 = dinding3 = dinding


@di_efek
def e_dinding(T, eye):
    d = e_kena(DDD.titik(TU), T - TU, 1.35, 8)
    for s in (1, -1):
        q = DDD.dunia(V(0, YW - .1, s * (LP - .25)))
        d += X.cincin_suar(q, T - TW, 5.5, X.BAJA_, .35, .05, DDD.A @ V(0, 0, 1)) + X.cincin_suar(q, T - TO, 7.5, X.BAJA_, .35, .05, DDD.A @ V(0, 0, 1))
    return d


# ------------------------------------------------------------ E: kunci bilah, gerak lambat; pilar di belakang mereka rebah perlahan
LAMBAT["kunci_"] = [(f(11.4), .5), (f(12), .30), (f(15.2), .30), (f(15.8), 1), (f(17), 1)]
K12, K15 = waktu("kunci_", f(12)), waktu("kunci_", f(15.55))
_kq = kena(0, "silang")[2][1]
GKC = Pendekar([(K12 - 1, dict(h=(0, HZ - .24, -DJ), yaw=-.10, lean=.30, r=("w", -.30, 0, -DJ - .85), l=("w", .28, 0, -DJ + .36))), (K15 - .05, dict(h=(0, HZ - .28, -DJ + .05), lean=.34)), (K15 + .08, dict(h=(0, HZ - .22, -DJ - .5), lean=-.05)), (K15 + .5, dict(h=(0, HZ - .12, -DJ - 1.2), lean=.05, r=("w", -.30, 0, -DJ - 1.9), l=("w", .28, 0, -DJ - .8)))],
               [(K12 - 1, _kq), (K15 - .05, _kq), (K15 + .12, dict(ka=(-.75, 2.3, .35), D=(-.25, .85, .2))), (K15 + .6, SIAGA)])
_tk = [K12 - .6 + .03 * i for i in range(int((K15 - K12 + .55) / .03))]
DKC = Duel("kc", GKC, _tk, putar_=YP + .9)


def kunci_(m, T):
    panggung(m, T, "kunci_", debu_=(2, 3))
    s = ease(K12 + .10, K12 + .40, T)
    gt = .010 * sin(70 * T) * (T < K15)
    DKC(m, T, dict(mata=.80, marah=.25 * (1 - s), alis=-.2, senyum=.05 + .85 * s), dict(mata=1.1, marah=.8 - .5 * s, senyum=.3 + .9 * s, buka=.0), bob=gt)
    u = (T * 3.1) % 1.0


kunci_2 = kunci_


@di_efek
def e_kunci(T, eye):
    c = DKC.titik(_tk[len(_tk) // 2])
    if T > K15:
        return e_kena(c, T - K15, .9, 9)
    n = int((T + 9) / .055)
    u = (T + 9) - n * .055
    return X.suar_diam(c, .55 + .10 * sin(50 * T), X.BAJA_, .55) + X.suar_diam(c, 1.3, X.ES_, .22) + X.pukulan(c, .05 + u, .30, X.EMAS_, None, 12, benih=n % 7, kilat=.0, laju=1.2)[-1:]


# ------------------------------------------------------------ F: tinju lawan tinju, lutut lawan lutut, lalu dahi lawan dahi (satu ketuk sunyi)
_kt = [f(16), f(17), f(18), f(19)]
LAMBAT["adu"] = [(f(15.3), 1)] + [q for t in _kt[:3] for q in _henti(t, .22, .06, .06, .02)] + [*_henti(_kt[3], .10, .10, .05, .02), (f(20.5), 1)]
Q1, Q2, Q3, Q4 = (waktu("adu", t) for t in _kt)
Q5 = waktu("adu", f(20))
TGK = dict(ka=(-.98, 1.62, -.25), D=(-.55, -.45, -.70))                       # pedang ditarik ke belakang
GAD = Pendekar([(Q1 - .5, dict(h=(0, HZ - .12, -2.6), yaw=.0, lean=.05, ki=(.62, 1.75, .25), r=("w", -.28, 0, -3.1), l=("w", .26, 0, -2.2))), (Q1 - .12, dict(h=(0, HZ - .20, -2.1), yaw=.75, lean=.05, ki=(.80, 1.95, -.25), l=("w", .26, 0, -1.5))), (Q1, dict(h=(0, HZ - .20, -1.52), yaw=-.35, lean=.28, ki=(.18, 2.35, 1.14))), (Q1 + .07, dict(h=(0, HZ - .20, -1.54))),
                (Q2 - .14, dict(h=(0, HZ - .12, -1.85), yaw=.0, lean=.12, ki=(.70, 1.9, .30), r=("l", -.2, -1.0, -.55, -.7), l=("w", .22, 0, -1.55))), (Q2, dict(h=(0, HZ - .06, -1.42), yaw=.25, lean=-.42, r=("w", -.02, 1.45, -.09, 1.40), l=("w", .22, 0, -1.50))), (Q2 + .07, dict(h=(0, HZ - .06, -1.45))),
                (Q3 - .15, dict(h=(0, HZ - .26, -1.95), yaw=.8, lean=.1, bank=.0, ki=(.78, 1.35, -.30), r=("w", -.28, 0, -2.5), l=("w", .26, 0, -1.4))), (Q3, dict(h=(0, HZ - .05, -1.50), yaw=-.35, lean=.05, ki=(.18, 2.75, 1.14))), (Q3 + .07, dict(h=(0, HZ - .05, -1.52))),
                (Q4 - .16, dict(h=(0, HZ - .05, -1.65), yaw=.0, lean=-.42, ki=(.66, 1.60, .05), r=("w", -.26, 0, -2.0), l=("w", .26, 0, -1.2))), (Q4, dict(h=(0, HZ - .10, -1.08), lean=.36)), (Q4 + .09, dict(h=(0, HZ - .10, -1.09), lean=.34)), (Q4 + .22, dict(h=(0, HZ - .16, -1.10), lean=-.16, ki=(.26, 2.95, .62), r=("w", -.28, 0, -2.0), l=("w", .28, 0, -1.0))), (Q5 - .03, dict(h=(0, HZ - .16, -1.12), lean=-.10, ki=(.20, 2.98, .62))), (Q5 + .4, dict(h=(0, HZ - .16, -1.7), lean=.1, ki=(.6, 1.7, .3)))],
               [(Q1 - .5, SIAGA), (Q1 - .1, TGK), (Q4 + .1, TGK), (Q4 + .3, dict(ka=(-.90, 1.42, .10), D=(-.35, -.80, .45))), (Q5, dict(ka=(-.90, 1.42, .10), D=(-.35, -.80, .45)))])
DAD = Duel("ad", GAD, putar_=YP + .9, kiri=True)


def adu(m, T):
    panggung(m, T, "adu", debu_=(2, 3))
    s = ease(Q4 + .10, Q4 + .20, T)
    a = dict(nod=.20 * ease(Q4 - .05, Q4, T) * (1 - s) - .12 * s, jari=(None, "kertas" if s > .5 else "batu"))
    if s > 0:
        a.update(arah=(None, V(-.75, .55, -.2)), telapak=(None, V(-.1, .2, -1)))
    DAD(m, T, dict(MZ, mata=lerp(.72, .42, s), marah=.45 * (1 - s), sedih=.7 * s, senyum=-.3 * s), dict(MB, mata=1.0, marah=.85 * (1 - s), sedih=1.0 * s, senyum=-.9 * s), **a)
    for t in (Q1, Q2, Q3):
        debu(m, V(0, .05, 0), T - t, 2.2, 8, .7, .4)


adu2 = adu3 = adu4 = adu


@di_efek
def e_adu(T, eye):
    d = []
    for i, (t, y) in enumerate(((Q1, 1.92), (Q2, 1.45), (Q3, 2.52), (Q4, 2.62))):
        c = V(0, y, 0)
        d += X.pukulan(c, T - t, .8 if i < 3 else .6, X.BAJA_ if i < 3 else X.EMAS_, None, 20, benih=31 + i, kilat=.35, laju=1.3) + X.cincin_suar(c, T - t, 6.5 if i < 3 else 3.2, X.BAJA_ if i < 3 else X.EMAS_, .32, .04)
    return d


# ------------------------------------------------------------ G: tebasan penutup; empat pilar teriris bersamaan, keduanya melintas dan berhenti membelakangi
LAMBAT["tutup_"] = [(f(19.8), 1), (f(21.9), 1), (f(22.02), .30), (f(22.5), .30), (f(22.7), .9), (f(24), .9), (F1 + 1.2, .9)]
V0, V1, V2, V3 = (waktu("tutup_", f(k)) for k in (20, 21, 22, 23))
XL = .95                                                                       # jarak samping saat berpapasan
GTP = Pendekar([(V0 - .2, dict(h=(-.0, HZ - .2, -2.2), yaw=0., lean=.1, r=("w", -.28, 0, -2.7), l=("w", .28, 0, -1.8))), (V0 + .16, dict(h=(-.5, HZ + .55, -5.0), lean=-.05, r=("l", -.2, -1.0, .35, .3), l=("l", .2, -.8, .5, .3))), (V0 + .34, dict(h=(-XL, HZ - .42, -7.4), lean=.55, r=("w", -XL - .3, 0, -8.2), l=("w", -XL + .28, 0, -6.9))), (V1 + .02, dict(h=(-XL, HZ - .46, -7.5), yaw=.35, lean=.55)),
                (V2 - .22, dict(h=(-XL, HZ - .25, -4.6), yaw=.2, lean=.75, r=("l", -.2, -1.0, -.7, -1.0), l=("l", .2, -.75, .6, .2))), (V2, dict(h=(-XL, HZ - .18, 0), yaw=-.25, lean=.60, r=("l", -.2, -.8, .6, .2), l=("l", .2, -1.0, -.75, -1.0))), (V2 + .22, dict(h=(-XL, HZ - .30, 4.6), yaw=-.45, lean=.45, r=("w", -XL - .25, 0, 5.1), l=("l", .2, -.9, -.7, -.9))), (V2 + .42, dict(h=(-XL, HZ - .42, 6.4), yaw=-.2, lean=.38, r=("w", -XL - .28, 0, 7.1), l=("w", -XL + .30, 0, 5.5))), (V3, dict(h=(-XL, HZ - .36, 6.6), yaw=.0, lean=.28)), (V3 + 2, dict(h=(-XL, HZ - .25, 6.6), lean=.15))],
               [(V0 - .2, SIAGA), (V0 + .3, dict(ka=(-.95, 1.55, -.28), D=(-.55, .10, -.83))), (V2 - .16, dict(ka=(-.98, 1.70, -.20), D=(-.75, .12, -.65))), (V2 - .05, dict(ka=(-.80, 1.90, .70), D=(-.85, .05, .50))), (V2 + .03, dict(ka=(-.85, 1.95, .55), D=(-.97, .10, .20))), (V2 + .10, dict(ka=(-.98, 2.10, .05), D=(-.80, .35, -.50))), (V2 + .30, dict(ka=(-.95, 2.3, -.05), D=(-.55, .70, -.45))), (V3, dict(ka=(-.90, 1.60, .25), D=(-.45, -.62, .64))), (V3 + 2, dict(ka=(-.86, 1.55, .30), D=(-.40, -.70, .60)))])
DTP = Duel("tp", GTP, putar_=YP + .9)


def tutup_(m, T):
    panggung(m, T, "tutup_", debu_=(4, 5, 8, 9))
    DTP(m, T, MZ, MB, angin=.7)
    if HL.merekam():
        return
    A = DTP.A
    for W, w in ((eye3, CAHAYA), (RPI, UNGU_C)):
        sabit(m, A @ W @ V(-XL - .1, 1.95, .3), A @ W @ np.column_stack((V(0, 0, 1), V(-1, 0, 0), V(0, -1, 0))), 2.9, T - V2 + .06, 2.8, daya=1, lama=.40, warna=w)
    for j, w in ((4, CAHAYA), (5, UNGU_C), (8, UNGU_C), (9, CAHAYA)):          # gelombang tebasan menembus pilar
        o, (t0, _, y, N) = letak_pilar(j), KEJADIAN_PILAR[j]
        d = unit(o)
        gelombang_tebas(m, d * 4 + V(0, 2.4, 0), o + d * 9 + V(0, y + 1, 0), T - V2 - .05, .30, kerangka_arah(d, V(*PUTAR_N(N, j))), 3.0, 11.0, warna=w)
    for s in (1, -1):
        for k in range(4):
            debu(m, A @ V(-XL * s, 0, s * (5.2 + .5 * k)), T - V2 - .24 - .04 * k, 1.5, 6, .6, .22)
            debu(m, A @ V(-XL * s, 0, -s * 7.6), T - V1 - .38, 2.0, 7, .7, .35)


tutup_2 = tutup_3 = tutup_4 = tutup_


@di_efek
def e_tutup_(T, eye):
    d = e_kena(V(0, 2.0, 0), T - V2, 1.2, 12)
    for j in (4, 5, 8, 9):
        o = letak_pilar(j) + V(0, KEJADIAN_PILAR[j][2], 0)
        d += X.cincin_suar(o, T - V2 - .24, 11, X.ES_ if j in (4, 9) else X.UNGU_, .45, .035)
    return d


_kj = lambda D_, *k: kd(D_, k)
BIDIKAN_LAGA = [
    bidik("laju", _kj(DLJ, (f(0) - .02, (1.5, .75, -3.2), (-.1, 1.9, -12), 46, 5), (f(1) - .02, (1.25, .70, -2.2), (-.1, 1.95, -6.2), 58, -3)), "senja", (0, 0, 0), 70, .05),
    bidik("laju2", keliling(DLJ, (f(1) - .02, 192, 2.2, .9, 2.0, 56, 3, 2.0), (f(1.72), 185, 2.6, 1.1, 2.1, 58, -3, 1.0)), "senja", (0, 0, 0), 70, .05),
    bidik("laju3", pas("laju", DLJ, keliling(DLJ, (f(1.70), -128, 6.8, 1.6, 2.1, 54, -7), (f(2) - .02, -122, 6.2, 1.6, 2.1, 52, -3), (f(2) + .10, -119, 6.0, 1.5, 2.1, 56, 6), (f(2.52), -75, 5.6, 1.5, 2.1, 54, 2))), "senja", (0, 0, 0), 70, .05),
    bidik("rentet", pas("rentet", DRT, keliling(DRT, (f(2.5), 142, 5.6, 3.0, 2.05, 54, 6), (f(3), 132, 5.2, 2.9, 2.05, 53, -2), (f(3.72), 118, 5.6, 2.7, 2.05, 54, -5))), "senja", (0, 0, 0), 70, .04),
    bidik("rentet2", pas("rentet", DRT, keliling(DRT, (f(3.70), -38, 5.3, 1.3, 2.0, 54, -6), (f(4), -46, 5.2, 1.2, 2.05, 53, 3), (f(4.72), -74, 5.9, 1.6, 2.2, 54, 5))), "senja", (0, 0, 0), 70, .04),
    bidik("rentet3", pas("rentet", DRT, keliling(DRT, (f(4.70), 58, 5.6, 2.6, 2.1, 54, 6), (f(5), 66, 5.8, 2.5, 2.1, 53, 0), (f(5.42), 78, 9.6, 2.8, 2.1, 56, -5))), "senja", (0, 0, 0), 70, .04),
    bidik("rentet4", pas("rentet", DRT, keliling(DRT, (f(5.40), 158, 9.6, 3.4, 1.7, 50, -4), (f(6), 153, 9.2, 3.3, 1.7, 49, 2), (f(6) + .17, 152, 9.1, 3.3, 1.7, 49, 2), (f(6.72), 142, 10.5, 3.6, 2.0, 53, -3))), "senja", (0, 0, 0), 70, .04),
    bidik("tendang", pas("tendang", DTD, keliling(DTD, (f(6.70), -38, 9.4, 1.5, 2.0, 54, 6), (f(7.5) - .02, -66, 7.2, 1.5, 2.2, 54, -2), (f(7.5) + .12, -69, 7.0, 1.5, 2.2, 58, 7), (f(8.0), -62, 9.0, 1.7, 2.6, 62, 2))), "senja", (0, 0, 0), 70, .04),
    bidik("tendang2", _kj(DTD, (f(7.98), (-1.6, 1.6, -7.6), (.0, 3.4, -2), 66, -5), (f(8.45), (-2.6, 2.6, -14.6), (.0, 4.6, -8), 66, 3)), "senja", (0, 0, 0), 70, .04),
    bidik("dinding", _kj(DDD, (f(8.43), (-5.4, 5.2, -LP + 7.0), (.0, 6.8, -LP + 3.2), 58, 7), (f(9), (-4.8, 5.8, -LP + 5.2), (.0, 7.2, -LP + 1.7), 54, 2), (f(9.55), (-3.9, 6.3, -LP + 5.4), (.0, 7.3, -LP + 1.8), 50, -5)), "senja", (0, 0, 0), 70, .05),
    bidik("dinding2", ikut("dinding", lambda T: DDD.dunia(RPI @ GDD(T)[0]), (f(9.53), DDD.A @ V(4.6, -.9, -3.4), DDD.A @ V(0, .1, -1.0), 56, -7), (f(9.8), DDD.A @ V(4.4, -.6, -4.4), DDD.A @ V(0, .2, -.9), 56, -2), (f(10.45), DDD.A @ V(4.6, 1.6, -4.8), DDD.A @ V(0, .5, -2.2), 64, 3)), "senja", (0, 0, 0), 70, .04),
    bidik("dinding3", pas("dinding", DDD, keliling(DDD, (f(10.43), -114, 9.0, 7.0, 8.6, 58, 8), (f(11) - .02, -116, 7.0, 8.0, 9.0, 54, -2), (f(11) + .12, -113, 6.7, 8.0, 9.0, 58, 5), (f(12) - .02, -70, 7.4, 8.4, 8.5, 56, -4)), kmaks=1.5), "senja", (0, 0, 0), 70, .04),
    bidik("kunci_", pas("kunci_", DKC, keliling(DKC, (f(12) - .02, -142, 5.0, 1.5, 2.2, 52, -7), (f(13), -96, 6.2, 1.3, 2.1, 50, -3), (f(14), -52, 5.2, 2.0, 2.2, 52, 0))), "senja", (0, 0, 0), 70, .10),
    bidik("kunci_2", [(t, tuple(DKC.dunia(V(r * sin(a), y, r * cos(a)))), tuple(DKC.dunia(V(qx, q, qz))), l, b) for u in np.linspace(0, 1, 9) for t in (lerp(f(14) - .02, f(15.5), u),) for a, r, y, q, qx, qz, l, b in ((lerp(.84, .66, u), lerp(3.35, 2.95, u), lerp(2.0, 2.15, u), 2.30, .05, lerp(-.62, -.80, u), lerp(50, 45, u), lerp(5, -2, u)),)], "senja", (0, 0, 0), 70, .10),
    bidik("adu", pas("adu", DAD, keliling(DAD, (f(15.48), -122, 6.6, 1.9, 2.0, 54, -5), (f(16) - .02, -116, 5.6, 1.8, 2.05, 52, 0), (f(16.55), -84, 5.9, 1.8, 2.05, 54, 5))), "senja", (0, 0, 0), 70, .04),
    bidik("adu2", pas("adu", DAD, keliling(DAD, (f(16.53), 122, 7.2, 1.2, 1.9, 54, 6), (f(17) - .02, 117, 6.6, 1.2, 1.95, 53, -2), (f(17.55), 92, 6.8, 1.4, 2.0, 54, -6))), "senja", (0, 0, 0), 70, .04),
    bidik("adu3", pas("adu", DAD, keliling(DAD, (f(17.53), -150, 5.6, 3.4, 2.1, 54, 5), (f(18) - .02, -144, 5.1, 3.2, 2.15, 52, 0), (f(18.55), -118, 5.4, 3.0, 2.15, 54, -4))), "senja", (0, 0, 0), 70, .04),
    bidik("adu4", pas("adu", DAD, keliling(DAD, (f(18.53), -80, 6.2, 2.6, 2.4, 50, 3), (f(19) - .02, -87, 5.4, 2.6, 2.45, 48, 0), (f(19) + .12, -88, 5.4, 2.6, 2.45, 52, -3), (f(20) - .02, -97, 7.0, 2.5, 2.3, 50, 0))), "senja", (0, 0, 0), 70, .04),
    bidik("tutup_", _kj(DTP, (f(20) - .02, (-5.6, 1.1, -3.4), (-.3, 2.2, -2.8), 58, 6), (f(20.45), (-4.9, 1.2, -2.6), (-.5, 3.3, -5.0), 62, 1), (f(21), (-3.4, .9, -3.9), (-.8, 1.7, -7.4), 54, -4), (f(21.42), (-3.9, 1.0, -1.6), (-.9, 1.8, -5.6), 56, -5)), "senja", (0, 0, 0), 70, .05),
    bidik("tutup_2", pas("tutup_", DTP, keliling(DTP, (f(21.40), -104, 9.4, 1.8, 2.1, 56, -7), (f(22) - .02, -98, 7.0, 1.8, 2.1, 54, 2), (f(22) + .10, -97, 6.9, 1.8, 2.1, 58, 6), (f(22.47), -84, 8.6, 2.0, 2.3, 60, 1))), "senja", (0, 0, 0), 70, .04),
    bidik("tutup_3", _kj(DTP, (f(22.45), (-5.6, 1.1, -13.0), (4.2, 8.0, 8), 66, -5), (f(23.3), (-5.2, 1.3, -14.5), (4.2, 8.8, 8), 64, 2)), "senja", (0, 0, 0), 70, .05),
    bidik("tutup_4", [(t, e, _fz(e, q, DTP.dunia(V(-.95, 2.5, 6.6))), l, b) for t, e, q, l, b in _kj(DTP, (f(23.28), (.9, .9, 11.5), (-3.6, 4.4, -6), 64, 5), (F1, (.8, .95, 11.3), (-3.4, 4.6, -6), 62, 1), (F1 + .05, (.8, .95, 11.3), (-3.4, 4.6, -6), 66, -3), (T_LELAH - .02, (.6, 1.1, 11.0), (-3.2, 4.5, -6), 62, -1))], "senja", (0, 0, 0), 70, .05),
]
