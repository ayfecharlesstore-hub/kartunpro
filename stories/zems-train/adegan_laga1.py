# ############################################################ AKSI 1: seratus prajurit di jalan kota, Zems tidak berhenti berlari
def S_(a, b, x):
    u = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def acak(n, benih, a=0.0, b=1.0):
    return a + (b - a) * np.random.default_rng(benih).random(n)


def buyar(m, T, p, th, v, w, yaw=pi, siap=.45, pose="jaga", g_=22.0, lantai=0.0, s=1.0, tahan=True):
    """Prajurit berdiri, terkejut, lalu terlempar pada detik th (inf = tidak pernah). p, v, w (N,3)."""
    if HL.merekam():
        return
    th = np.asarray(th, float)
    yaw = np.broadcast_to(np.asarray(yaw, float), len(p))
    i = T < th
    if i.any():
        u = np.clip((T - th[i] + siap) / (.7 * siap), 0, 1)
        u = np.where(np.isfinite(th[i]), u * u * (3 - 2 * u), 0)
        pasukan(m, p[i] - .25 * u[:, None] * np.stack((0 * u, 0 * u, np.cos(yaw[i])), 1), yaw[i], pose=pose, ke="kaget", w=u, s=s)
    i = ~i
    if i.any():
        t = T - th[i]
        q = p[i] + V(0, .2, 0)
        vy = v[i][:, 1]
        tl = (vy + np.sqrt(np.maximum(.01, vy ** 2 + 2 * g_ * np.maximum(q[:, 1] - lantai, .01)))) / g_
        te = np.minimum(t, tl) if tahan else t
        x = jatuh(q, v[i], te, g_)
        R, c = guling(w[i], te, yaw[i])
        pasukan(m, x + c, 0., pose="terbang", s=s, R=R)


z1 = lambda T: ZW - 1.3 + VL * (T - f(1))                                      # letak Zems selama menembus barisan


def _hantam_barisan():
    """Siapa terkena dan kapan."""
    q = np.random.default_rng(31).random((6, 100))
    d = np.abs(PW[:, 0])
    kena = d < 3.3
    th = np.where(kena, f(1) + (PW[:, 2] - ZW) / VL + .035 * d, np.inf)
    th = np.where((PW[:, 2] < ZW + .9) & (d < 4.6), f(1) + .03 * d, th)
    sg = np.where(np.abs(PW[:, 0]) < .2, np.where(q[5] > .5, 1, -1), np.sign(PW[:, 0]))
    v = np.stack((sg * (5.5 + 6 * q[0]), 8.5 + 7 * q[1], 1 + 5 * q[2]), 1)
    w = np.stack((-(2 + 7 * q[3]), 5 * (q[4] - .5), -sg * (2 + 5 * q[5])), 1)
    return th, v, w


TH1, VW1, WW1 = _hantam_barisan()
GA1 = Gerak("zems",
    (f(-.4), dict(h=(0, 1.34, z1(f(-.4))), saku=1., lean=.24, r=("l", -.15, -1.20, -.35, .5), l=("l", .15, -1.0, .45, 0))),
    (f(.25), dict(h=(0, 1.70, z1(f(.25))), lean=.10, r=("l", -.15, -.80, .35, .2), l=("l", .15, -1.0, -.55, .9))),
    (f(.62), dict(h=(0, 2.25, z1(f(.62))), lean=-.25, yaw=.25, r=("l", -.15, -.55, .60, .6), l=("l", .18, -.75, .05, .5))),
    (f(1), dict(h=(0, 2.20, z1(f(1))), lean=-.62, yaw=.42, r=("l", -.05, -.62, 1.14, 1.1), l=("l", .20, -.72, -.10, .6))),
    (f(1.22), dict(h=(0, 2.10, z1(f(1.22))), lean=-.66, yaw=.45)),
    (f(1.62), dict(h=(0, 1.62, z1(f(1.62))), lean=.05, yaw=.10, r=("l", -.15, -1.10, .40, .1), l=("l", .15, -.95, -.45, .7))),
    (f(2.3), dict(h=(0, 1.34, z1(f(2.3))), lean=.24, yaw=0., r=("l", -.15, -1.15, -.35, .6), l=("l", .15, -1.05, .45, 0))))


def dobrak(m, T):
    seting(m, T)
    if m_shot(m) == "dobrak":
        zems_g(m, T, GA1, "a1z", rasa=dict(marah=.35), angin=.4)
        sorot(GA1(T)[0] + V(0, .8, 0), 1.3)
    else:
        lari(m, T, V(0, 0, z1(f(2))), f(2), id="a2z", nod=-.14, angin=.5, rasa=dict(mata=.72, marah=.2), turn=.10 * sin(pi * (T - f(2)) / B))
        sorot((0, 2.4, z1(T)), 1.2)
    i = PW[:, 0] > (-.9 if m_shot(m) == "dobrak" else -99)                     # dari samping: sisi kamera dibuka supaya Zems terlihat
    buyar(m, T, PW[i], TH1[i], VW1[i], WW1[i])
    if not HL.merekam():
        serpihan(m, T - f(1), V(0, 1.9, ZW), 10, 8, .25, 3, (0, 2, 7))


def m_shot(m):
    return getattr(m, "shot", "") or ""


@di_efek
def e_dobrak(T, eye):
    c = V(.1, 2.0, ZW + .1)
    d = X.pukulan(c, T - f(1), 1.25, X.ES_, None, 34, benih=2, kilat=.45, laju=1.3) + X.cincin_suar(c, T - f(1), 10, X.ES_, .42, .05, V(0, 0, 1)) + X.garis_laju(V(0, 2, ZW - 9), V(0, 2, ZW + 3), T - f(.2), X.BAJA_, 1.6, 26, .4, 2)
    for k, (q, s) in enumerate(((2.5, -1), (3, 1), (3.5, -1), (4, 1))):
        c = V(1.25 * s, 1.9, z1(f(q)) + .8)
        d += X.pukulan(c, T - f(q), .75, X.ES_ if k % 2 else X.EMAS_, None, 16, benih=k, kilat=.35)
    return d


dobrak2 = dobrak
# ------------------------------------------------------------ f4-f8: berlari di atas topi
ZK = -88.0                                                                     # letak topi pertama
LK = .97 * 2.0
KP = [V(.42 * (-1) ** k, 3.20, ZK + LK * k) for k in range(-1, 10)]            # topi yang diinjak, k = -1..9
TK = [f(4) + k * B / 2 for k in range(-1, 10)]
XK2, ZKK = barisan(84, 5.6, 1.45, LK, 17, .10)
PK = np.stack((XK2, 0 * XK2, ZK - 3 * LK - ZKK), 1)
for _k, _c in enumerate(KP):                                                   # satu prajurit tepat di bawah tiap injakan, tetangganya digeser
    _d = np.linalg.norm((PK - _c) * V(1, 0, 1), axis=1)
    PK[int(np.argmin(_d))] = V(_c[0], 0, _c[2])


def _gerak_topi():
    k_ = []
    for k, (c, t) in enumerate(zip(KP, TK)):
        r = k % 2 == 1                                                         # kaki kanan (x-) menginjak topi di x-
        a = ("w", c[0], c[1], c[2])
        b = ("l", .15 if r else -.15, -.72, .10, .7)
        k_.append((t, dict(h=(.45 * c[0], c[1] + 1.18, c[2] + .05), saku=1., lean=.14, bank=-.05 if r else .05, **({"r": a, "l": b} if r else {"l": a, "r": b}))))
        k_.append((t + .36 * B / 2, dict(h=(.2 * c[0], c[1] + 1.36, c[2] + .36 * LK), **({"r": a} if r else {"l": a}))))
        k_.append((t + .68 * B / 2, dict(h=(0, c[1] + 1.52, c[2] + .68 * LK), **({"r": ("l", -.15, -1.0, -.45, .8), "l": ("l", .15, -.95, .45, 0)} if r else {"l": ("l", .15, -1.0, -.45, .8), "r": ("l", -.15, -.95, .45, 0)}))))
    return Gerak("zems", *k_)


GK1 = _gerak_topi()
TKA = np.full(len(PK), np.inf)
for _c, _t in zip(KP, TK):
    TKA[int(np.argmin(np.linalg.norm((PK - _c) * V(1, 0, 1), axis=1)))] = _t


def topi_(m, T):
    seting(m, T)
    zems_g(m, T, GK1, "kz", rasa=dict(marah=.15, mata=.74), angin=.4)
    sorot(GK1(T)[0] + V(0, .8, 0), 1.1)
    if HL.merekam():
        return
    d = T - TKA
    tk = np.where(d > 0, np.exp(-np.maximum(d, 0) / .16), 0) * np.clip(d / .03, 0, 1)
    j = np.arange(len(PK))
    dz = PK[:, 2] - GK1(T)[0][2]
    lihat_ = np.clip(1 - np.abs(dz) / 7, 0, 1)
    p = PK + np.stack((0 * tk, -.42 * tk + .06 * np.abs(np.sin(7 * T + j)), 0 * tk), 1)
    pasukan(m, p, pi + .25 * np.sin(j) + np.where(dz < 0, pi * .9, 0) * lihat_ * 0, pose="jaga", ke="kaget", w=np.maximum(lihat_, tk), dekat=15)


topi_2 = topi_


@di_efek
def e_topi_(T, eye):
    d = []
    for k, (c, t) in enumerate(zip(KP, TK)):
        d += X.pukulan(c + V(0, .05, 0), T - t, .42, X.EMAS_, None, 8, benih=k, kilat=.35) + X.cincin_suar(c + V(0, .05, 0), T - t, 1.9, X.EMAS_, .22, .06, V(0, 1, 0))
    return d


# ------------------------------------------------------------ f8-f10: meluncur di bawah tongkat
ZS = -66.0
zs = lambda T: ZS + 11.0 * (T - f(8))
PS = np.array([V(s * (1.75 + .15 * (k % 2)), 0, ZS - 3 + 2.3 * k) for k in range(10) for s in (-1, 1)] + [V(s * 3.5, 0, ZS - 2 + 2.3 * k) for k in range(10) for s in (-1, 1)])
TS = f(8) + (PS[:, 2] - ZS + 1.1) / 11.0 + .05                                 # tongkat menghantam tepat sesudah Zems lewat
GS1 = Gerak("zems",
    (f(7.6), dict(h=(0, .95, zs(f(7.6))), saku=1., lean=-.55, r=("l", -.16, -1.05, .55, .3), l=("l", .16, -.95, .30, .2))),
    (f(8.1), dict(h=(0, .44, zs(f(8.1))), lean=-1.05, r=("l", -.15, -1.28, .12, -.1), l=("l", .18, -.95, .55, .3))),
    (f(9.9), dict(h=(0, .44, zs(f(9.9))), lean=-1.08, r=("l", -.15, -1.28, .10, -.1), l=("l", .18, -.97, .52, .3))),
    (f(10.4), dict(h=(0, 1.0, zs(f(10.4))), lean=-.4, r=("l", -.15, -1.0, .6, .1), l=("l", .15, -.9, -.3, .7))))


def luncur(m, T):
    seting(m, T)
    zems_g(m, T, GS1, "lz", rasa=dict(marah=.05, mata=.66, lirik=(.35, .2)), nod=.30, angin=.5)
    sorot((0, 1.2, zs(T) - .6), 1.0)
    if HL.merekam():
        return
    d = T - TS
    yaw = -np.sign(PS[:, 0]) * pi / 2
    ayun = np.where(d < 0, S_(-.45, -.10, d), 1 - S_(0., .10, d))
    dekat_ = np.abs(PS[:, 0]) < 2.5
    A = np.sign(PS[:, 0]) * np.where(dekat_, .55 * S_(-.06, .06, d) * (1 - .6 * S_(.15, .5, d)), 0)
    R = np.array([rot(y) @ tilt(a) for y, a in zip(yaw, np.abs(A))])
    pasukan(m, PS + np.stack((0 * d, .10 * ayun, 0 * d), 1), R=R, pose="jaga", ke="terkam", w=np.where(dekat_, .9 * ayun, .25 * np.abs(np.sin(6 * T + PS[:, 2]))))
    for k, o in enumerate(PS[:20]):
        if k % 2:
            debu(m, o * V(.2, 0, 1), T - TS[k], .9, 5)


@di_efek
def e_luncur(T, eye):
    d = []
    for k in range(1, 20, 2):
        d += X.pukulan(V(0, .25, PS[k][2]), T - TS[k], .55, X.EMAS_, 0., 10, benih=k, kilat=.35)
    for j in range(2):
        d += X.garis_laju(V(.5 * (2 * j - 1), .1, zs(T) - 3.2), V(.3 * (2 * j - 1), .1, zs(T) - .6), .12 + .05 * sin(30 * T + j), X.BAJA_, .35, 12, .3, j)
    return d


# ------------------------------------------------------------ f10-f12: tendangan putar
ZP = -42.0
_ap = 2 * pi * (np.arange(26) + .3 * acak(26, 5)) / 26
PP = np.stack((np.sin(_ap) * (2.9 + 1.7 * (np.arange(26) % 2)), 0 * _ap, ZP + np.cos(_ap) * (2.9 + 1.7 * (np.arange(26) % 2))), 1)
YP0, YP1, TP0, TP1 = .2, .2 + 4 * pi, f(10.35), f(11.75)
yp = lambda T: YP0 + (YP1 - YP0) * ease(TP0, TP1, T)


def _kena_putar():
    t = np.linspace(TP0, TP1, 400)
    y = np.array([yp(a) for a in t]) - pi / 2                                  # kaki kanan terjulur ke sisi x- tokoh
    th = []
    for a in _ap:
        k = np.where((y > TWO(a, y[0])) & (t > f(10.6)))[0]
        th.append(t[k[0]] if len(k) else f(11.7))
    return np.array(th)


TWO = lambda a, y0: a + 2 * pi * np.ceil((y0 + 1.1 - a) / (2 * pi))
THP = _kena_putar()
VP = np.stack((np.sin(_ap) * acak(26, 6, 7, 13), acak(26, 7, 6, 12), np.cos(_ap) * acak(26, 8, 7, 13)), 1)
WP = np.stack((np.cos(_ap), 0 * _ap, -np.sin(_ap)), 1) * acak(26, 9, 4, 10)[:, None]
GP1 = Gerak("zems",
    (f(9.8), dict(h=(0, 1.20, ZP), saku=1., yaw=YP0, r=("l", -.3, -1.1, .2, 0), l=("w", .1, 0, ZP))),
    *[(t, dict(h=(.0, 1.30 + .55 * ease(f(10.3), f(10.7), t) - .5 * ease(f(11.6), f(12), t), ZP), yaw=yp(t), lean=-.05, bank=-.42 * ease(f(10.2), f(10.6), t) * (1 - ease(f(11.6), f(11.95), t)), r=("l", -1.22, -.48, .10, 0), l=("l", .16, -1.22, -.05, .2))) for t in np.linspace(f(10.45), f(11.7), 14)],
    (f(12.1), dict(h=(0, 1.30, ZP), yaw=YP1, lean=.05, bank=0., r=("w", -.25, 0, ZP - .2), l=("w", .22, 0, ZP + .2))))


def putar_(m, T):
    seting(m, T)
    zems_g(m, T, GP1, "pz", rasa=dict(marah=.35), angin=.5)
    sorot((0, 2.4, ZP), 1.3)
    buyar(m, T, PP, THP, VP, WP, yaw=_ap + pi, siap=.3, pose="terkam")


@di_efek
def e_putar_(T, eye):
    d = X.cincin_suar(V(0, 1.7, ZP), T - f(11), 11, X.ES_, .45, .05, V(0, 1, 0))
    for k in range(0, 26, 3):
        d += X.pukulan(PP[k] * V(.8, 0, 1) + V(0, 1.9, -.0) + V(0, 0, .2 * (ZP - PP[k][2])), T - THP[k], .55, X.ES_, None, 10, benih=k, kilat=.3)
    return d


# ------------------------------------------------------------ f12-f16 gerak lambat: semuanya menerkam sekaligus
LAMBAT["kepung"] = [(f(11.9), 1), (f(12.15), .40), (f(12.6), .30), (f(15.0), .32), (f(15.35), 1), (f(16), 1), (f(18.2), 1)]
wk = lambda k: waktu("kepung", f(k))
ZC = -24.0
NK = 30
_ak = 2 * pi * (np.arange(NK) + .5 * acak(NK, 15)) / NK
_rk = 7.2 + 2.2 * (np.arange(NK) % 2) + acak(NK, 16)
T_LK = wk(12.2)
T_TB = wk(15.25)                                                               # semuanya bertabrakan di tengah
T_JK = wk(16)                                                                  # Zems mendarat di atas tumpukan
GC1 = Gerak("zems",
    (wk(11.8), dict(h=(0, 1.12, ZC), saku=1., r=("w", -.24, 0, ZC - .1), l=("w", .24, 0, ZC + .1), lean=.10)),
    (wk(12.5), dict(h=(0, .98, ZC), lean=.14)),
    (wk(12.95), dict(h=(0, 1.75, ZC), lean=-.02, r=("l", -.15, -1.28, -.1, .8), l=("l", .15, -1.15, .1, .6))),
    (wk(14.0), dict(h=(0, 5.2, ZC), lean=.05, r=("l", -.15, -1.1, .05, .3), l=("l", .18, -.72, .25, .2))),
    (wk(15.25), dict(h=(0, 6.5, ZC), lean=.12, r=("l", -.15, -1.0, .05, .3), l=("l", .18, -.62, .30, .2))),
    (T_JK - .12, dict(h=(0, 5.2, ZC), lean=-.1, r=("l", -.15, -1.28, .05, 0), l=("l", .15, -1.28, .05, 0))),
    (T_JK, dict(h=(0, 3.5, ZC), lean=.10, r=("l", -.18, -1.05, .05, 0), l=("l", .18, -1.05, .05, 0))),
    (T_JK + .12, dict(h=(0, 1.9, ZC), lean=.20, r=("l", -.25, -.95, .05, 0), l=("l", .25, -.95, .05, 0))),
    (T_JK + .25, dict(h=(0, .98, ZC), lean=.24, r=("w", -.34, 0, ZC), l=("w", .34, 0, ZC + .1))),
    (T_JK + .9, dict(h=(0, 1.25, ZC), lean=.05)))


def _terkam(T):
    """Letak 30 prajurit yang melompat ke tengah lalu menumpuk."""
    u = np.clip((T - T_LK - .05 * acak(NK, 18)) / (T_TB - T_LK), 0, 1)
    r = _rk * (1 - u) + (.75 + .9 * acak(NK, 19)) * u
    y = (2.1 + 1.3 * acak(NK, 20)) * 4 * u * (1 - u) * .9 + u ** 3 * (.2 + 2.2 * acak(NK, 21))
    return np.stack((np.sin(_ak) * r, y, ZC + np.cos(_ak) * r), 1), u


VK = np.stack((np.sin(_ak) * acak(NK, 22, 5, 15), acak(NK, 23, 11, 22), np.cos(_ak) * acak(NK, 24, 5, 15)), 1)
WK = np.stack((np.cos(_ak), 0 * _ak, -np.sin(_ak)), 1) * acak(NK, 25, 4, 9)[:, None]


def kepung(m, T):
    seting(m, T, redup=.30 * ease(wk(12.1), wk(12.5), T) * (1 - ease(wk(15.2), wk(15.5), T)))
    lh = ease(wk(13.2), wk(13.8), T) * (1 - ease(wk(15.3), wk(15.6), T))
    zems_g(m, T, GC1, "cz", rasa=dict(marah=.05, mata=.62 + .1 * lh, lirik=(.5 * lh * sin(2.5 * T), -.5 * lh)), nod=.34 * lh - .05, angin=.6)
    if HL.merekam():
        return
    sorot(GC1(T)[0] + V(0, .7, 0), 1.3)
    p, u = _terkam(min(T, T_JK))
    if T < T_JK:
        tb = np.clip((T - T_TB) / .12, 0, 1)
        R = np.array([rot(a + pi) @ tilt(.25 + .9 * b * (1 - q)) @ roll(1.2 * q * sin(3 * i)) for i, (a, b, q) in enumerate(zip(_ak, u, np.broadcast_to(tb, NK)))])
        pasukan(m, p, R=R, pose="terkam", ke="terbang", w=tb)
    else:
        t = T - T_JK
        x = jatuh(p + V(0, .2, 0), VK, np.full(NK, t), 22.)
        R, c = guling(WK, np.full(NK, t), _ak + pi)
        i = x[:, 1] > -1
        pasukan(m, (x + c)[i], R=R[i], pose="terbang")
    debu(m, V(0, .1, ZC), T - T_JK - .1, 4.0, 14)
    serpihan(m, T - T_JK - .1, V(0, .2, ZC), 16, 9, .45, 6, (0, 2, 0))


kepung2 = kepung3 = kepung


@di_efek
def e_kepung(T, eye):
    c = V(0, .15, ZC)
    t = T - T_JK - .08
    return X.pukulan(V(0, 2.0, ZC), T - T_JK, 2.2, X.ES_, None, 44, benih=6, kilat=.45, laju=1.8) + X.cincin_suar(c, t, 22, X.ES_, .55, .05, V(0, 1, 0)) + X.dinding_kejut(c, t, X.ES_, 11, 2.6, .6) + X.tanah_retak(c, t, X.ES_, 5.5, 2.2) + X.pukulan(V(0, 1.8, ZC), T - T_TB, 1.0, X.EMAS_, None, 20, benih=3, kilat=.35)


# ------------------------------------------------------------ f18-F1: keluar dari debu, prajurit berjatuhan di belakang
ZL = -14.0
NH = 34
_qh = np.random.default_rng(77).random((6, NH))
PH = np.stack((-7 + 14 * _qh[0], 0 * _qh[0], ZL - 16 + 20 * _qh[1]), 1)
TH = f(17.8) + 1.15 * _qh[2] * 1.0
WH = (_qh[3:6].T - .5) * 9


def hujan(m, T, p, t0, w, tinggi=11.0, g_=22.0):
    """Prajurit berjatuhan dari langit, memantul sekali, lalu tergeletak."""
    if HL.merekam():
        return
    tj = np.sqrt(2 * tinggi / g_)
    t = T - t0
    i = t > -tj
    t, p, w = t[i], p[i], w[i]
    y = np.where(t < 0, -.5 * g_ * (t + tj) ** 2 + tinggi, np.maximum(0, 4.2 * np.maximum(t, 0) - .5 * g_ * np.maximum(t, 0) ** 2))
    te = np.minimum(t, .38)
    R, c = guling(w, te + .6, 0., 1.4)
    R2, c2 = guling(np.tile(V(-pi / 2, 0, 0), (len(t), 1)), np.ones(len(t)), 6.3 * np.abs(w[:, 0]), .5)
    k = np.array([ease(.10, .38, a) for a in t])[:, None, None]
    Q = np.array([_orto(a) for a in R * (1 - k) + R2 * k])
    pasukan(m, p + np.stack((0 * y, y + .25, 0 * y), 1) + (c * (1 - k[:, :, 0]) + c2 * k[:, :, 0]), R=Q, pose="terbang")


def _orto(M):
    u, _, v = np.linalg.svd(M)
    return u @ v


def lolos(m, T):
    seting(m, T)
    lari(m, T, V(0, 0, ZL), f(18), id="oz", nod=-.15, angin=.5, rasa=dict(mata=.70, marah=.05))
    sorot((0, 2.4, ZL + VL * (T - f(18))), 1.3)
    hujan(m, T, PH, TH, WH)
    if not HL.merekam():
        for k in range(0, NH, 3):
            debu(m, PH[k], T - TH[k], 1.3, 6)


@di_efek
def e_lolos(T, eye):
    d = []
    for k in range(0, NH, 4):
        d += X.pukulan(PH[k] + V(0, .2, 0), T - TH[k], .7, X.EMAS_, 0., 10, benih=k, kilat=.3)
    return d


def _ikutz(fz, *k):
    """Kamera yang berjalan bersama Zems: kunci (detik, mata xyz, lihat xyz, lensa, miring), z terhadap fz(t)."""
    def fn(t):
        q = antar(t, *k)
        z = fz(t)
        return V(q[0], q[1], z + q[2]), V(q[3], q[4], z + q[5]), q[6], q[7]
    return fn


_kc = lambda *k: (lambda t: (lambda q: (V(q[0], q[1], ZC + q[2]), V(q[3], q[4], ZC + q[5]), q[6], q[7]))(antar(t, *k)))
BIDIKAN_LAGA1 = [
    jalur("dobrak", _ikutz(z1, (F0, -8.0, 1.5, 1.4, .2, 2.1, .2, 62, -5), (f(1), -7.6, 1.3, 1.6, .2, 2.3, .25, 60, -2), (f(2), -8.0, 1.7, 2.6, .2, 2.5, .6, 64, 2)), F0, f(2), "kiri", 24, (0, 0, ZW)),
    jalur("dobrak2", _ikutz(z1, (f(2), 2.2, 5.2, 7.6, .0, 2.9, .8, 56, 5), (f(3), .2, 5.4, 7.2, .0, 2.9, .8, 56, 0), (f(4), -2.0, 5.0, 7.4, .0, 2.9, .8, 56, -4)), f(2), f(4), "depan", 24, (0, 0, ZW + 12)),
    jalur("topi_", _ikutz(lambda t: float(GK1(t)[0][2]), (f(4), 6.2, 4.6, 3.4, .0, 4.5, .4, 60, 4), (f(6), 5.2, 4.2, 4.6, .0, 4.8, .2, 58, 0)), f(4), f(6), "kanan", 22, (0, 0, ZK + 5)),
    jalur("topi_2", _ikutz(lambda t: float(GK1(t)[0][2]), (f(6), -.9, 10.4, 5.4, .0, 5.0, .3, 62, -6), (f(8), .9, 9.2, 6.2, .0, 5.1, .2, 60, 5)), f(6), f(8), "depan", 22, (0, 0, ZK + 12)),
    jalur("luncur", _ikutz(zs, (f(8), .55, .55, 4.6, .05, 1.25, -.8, 64, -6), (f(9), .9, .75, 4.0, .0, 1.15, -.6, 62, -2), (f(10), 1.05, .95, 3.7, .0, 1.1, -.6, 60, 3)), f(8), f(10), "depan", 20, (0, 0, ZS + 8)),
    jalur("putar_", lambda t: (lambda q: (V(q[0], q[1], ZP + q[2]), V(0, q[3], ZP), q[4], q[5]))(antar(t, (f(10), 3.6, 4.8, 8.6, 1.7, 60, 4), (f(11), 1.0, 4.2, 9.2, 1.9, 58, 0), (f(12), -1.6, 5.0, 10.4, 2.3, 62, -3))), f(10), f(12), "depan", 22),
    jalur("kepung", _kc((f(12), -5.4, 1.3, 9.0, 0, 2.5, 0, 62, -4), (f(14), -2.4, 1.1, 8.2, 0, 4.3, 0, 62, 0)), f(12), f(14), "depan", 22),
    jalur("kepung2", _kc((f(14), 1.5, 11.0, 5.4, 0, 6.2, -.2, 60, 5), (f(15.5), .8, 12.0, 5.0, 0, 7.0, -.2, 60, 1)), f(14), f(15.5), "depan", 22),
    jalur("kepung3", _kc((f(15.5), 4.0, 2.4, 13.6, 0, 4.4, 0, 60, 3), (f(16.3), 3.0, 2.2, 14.6, 0, 4.6, 0, 62, 1), (f(18), 1.0, 2.6, 16.0, 0, 5.4, 0, 64, -2)), f(15.5), f(18), "depan", 26),
    jalur("lolos", _ikutz(lambda t: ZL + VL * (t - f(18)), (f(18), -1.2, 1.3, 7.4, .0, 2.6, 0, 62, -4), (f(20), .3, 1.5, 5.4, .0, 2.65, 0, 56, 0)), f(18), T_HERAN, "depan", 24, (0, 0, ZL - 2)),
]
