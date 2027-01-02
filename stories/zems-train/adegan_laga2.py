# ############################################################ sesudah aksi 1: Brakk heran, empat puluh detik, raksasa dilepaskan
PB2 = V(-2.2, 0, 6.0)


def heran(m, T):
    """Brakk melongo; prajurit berjatuhan di sekitarnya."""
    seting(m, T)
    a, b = U["how is he still running"][:2]
    n = hantam(T - a - .05, 1.2)
    k = ease(T_HERAN + .05, T_HERAN + .3, T)
    brakk(m, T, V(0, 0, -2), pi, "h1", ka=tuple(lerp(V(-.78, 1.75, .42), V(-.88, 1.60, .46), k)), ki=tuple(lerp(V(.74, 1.3, .3), V(.96, 2.15, .55), k) + V(.04, .18, 0) * n), jari=(None, "kertas"), telapak=(None, V(0, .5, 1)), D=(-.18, .98, .06), lean=-.06 + .05 * n, nod=-.04, turn=.12 * sin(3.1 * (T - a)),
          rasa=dict(marah=.25, sedih=.1, alis=.9, mata=1.22, buka=bicara(T, a, b, 1.15)))
    if HL.merekam():
        return
    sorot((0, 3.6, -2), 1.9)
    hujan(m, T, np.array([[-3.7, 0, -.4], [3.6, 0, .6], [-4.6, 0, 3.0], [4.4, 0, 4.2], [-2.6, 0, 6], [2.4, 0, 7.5]]), np.array([a - .18, a + .52, a + .95, a + .2, a + .7, a + 1.1]), np.array([[3, 1, 2], [-2, 3, 1], [1, -3, 2], [2, 2, -3], [3, 0, 1], [-3, 1, 1.]]))


def empat(m, T):
    seting(m, T)
    a, b = U["forty seconds"][:2]
    lari(m, T, V(0, 0, 14), T_40, id="e4", nod=-.13, turn=-.08, angin=.4, rasa=dict(buka=bicara(T, a, b), alis=-.25, mata=.84, marah=0, lirik=(.35 * denyut(a - .25, a + .25, T), .65 * denyut(a - .25, a + .25, T))))


ZR = 74.0                                                                      # raksasa muncul di kanan jembatan pada z ini
RS = 1.0
PR = lambda x, y, z: V(x, y, z)


def lepas_(m, T):
    """Brakk menghentakkan tiang rambunya lalu menunjuk sungai."""
    seting(m, T)
    a, b = U["release the giant"][:2]
    u = ease(a - .10, a + .02, T) * (1 - ease(a + .10, a + .18, T))
    n = hantam(T - a - .20, 1.2)
    t_ = ease(a + .38, a + .55, T)
    brakk(m, T, V(0, 0, 2), pi, "l1", ka=(-.86, 1.62 + .42 * u - .16 * n, .42), ki=tuple(lerp(V(.74, 1.35, .3), V(1.05, 2.25, .62), t_)), jari=(None, "tunjuk"), arah=(None, V(.55, .35, .9)), D=(-.16, .98, .08), lean=.03 + .10 * n + .05 * t_, nod=-.03 + .05 * n, turn=.20 * t_,
          rasa=dict(marah=1.0, mata=1.0, buka=bicara(T, a, b, 1.15)))


def hentak_(T):
    return T - mulai("release the giant") - .20


@di_efek
def e_lepas_(T, eye):
    c = V(1.22, .08, 1.40)
    return X.cincin_suar(c, hentak_(T), 6, X.EMAS_, .4, .05, V(0, 1, 0)) + X.pukulan(c, hentak_(T), .8, X.EMAS_, 0., 16, benih=3, kilat=.35)


# ------------------------------------------------------------ raksasa: bingkai umum
def raksasa_di(m, T, c, yaw, kn, kr, **a):
    return raksasa_batu(m, np.asarray(c, float), yaw, V(*kn), V(*kr), T=T, **a)


def air(m, c, t, r, n=26, tinggi=14.0, benih=0):
    """Cipratan air: butir-butir besar dan kabut."""
    if not 0 < t < 2.4 or HL.merekam():
        return
    q = np.random.default_rng(510 + benih).random((5, n))
    a = 2 * pi * (np.arange(n) + q[0]) / n
    v = np.stack((np.sin(a) * r * (.5 + .9 * q[1]), tinggi * (.55 + .7 * q[2]), np.cos(a) * r * (.5 + .9 * q[1])), 1)
    p = np.asarray(c, float) + np.stack((np.sin(a), 0 * a, np.cos(a)), 1) * r * .55 + v * t - V(0, 9.5 * t * t, 0)
    for j in range(n):
        if p[j, 1] > YS - .5:
            s = (.35 + .75 * q[3, j]) * min(1, 6 * t)
            e = unit(v[j] - V(0, 19 * t, 0))
            bola(m, p[j], V(.55, 1.15, .55) * s, CAT, align(e), .06, (24, 89, 1)[j % 3], 9, 7)
    DEBU_KINI.append((np.asarray(c, float) + V(0, .3, 0), t * .55, 1.1 * r, 14))


CR = V(18.0, 7.2, ZR)                                                          # letak dada saat berdiri


def bangkit(m, T):
    """Sungai bergolak, raksasa batu bangkit di samping jembatan."""
    seting(m, T)
    t = T - T_BANGUN
    u = ease(T_BANGUN + .02, H0 + .15, T)
    c = CR + V(0, -24 * (1 - u) ** 1.4, 0)
    lari(m, T, V(-1.0, 0, 42), T_BANGUN, id="bz", nod=-.05, angin=.4)
    if HL.merekam():
        return
    raksasa_di(m, T, c, -pi / 2 - .75, c + V(-7.0, -3.0 + 6 * u, -7.5), c + V(3.0, -4 + 6 * u, 9.0), lean=.10, rahang=.9 * ease(H0 - .25, H0 + .1, T), tunduk=.10, mata=1.0)
    air(m, V(CR[0], YS, ZR), t, 9, 30, 21, 1)
    air(m, V(CR[0], YS, ZR), t - .28, 7, 22, 25, 2)


# ------------------------------------------------------------ h0-h4: dua hantaman di jembatan
zq = lambda T: 52.0 + VL * (T - H0)
TQ1, TQ2, TQ3 = h(2), h(3), h(4)
KQ1, KQ2 = V(1.2, 1.55, zq(h(2)) + 4.4), V(.6, 1.55, zq(h(3)) + .6 - 3.4)
loncat = lambda T: 2.5 * np.clip(4 * ((T - h(2.15)) / B) * (1 - (T - h(2.15)) / B), 0, 1) if 0 < (T - h(2.15)) / B < 1 else 0.0


def hentam(m, T):
    seting(m, T)
    y = loncat(T)
    lari(m, T, V(-.6, 0, zq(H0)), H0, id="qz", nod=-.13, angin=.45, rasa=dict(marah=.15), bob=.15 * sin((T - H0) * VL / LZ * pi) ** 2 - .05 + y)
    if HL.merekam():
        return
    zr = V(16.5, 6.6, KQ1[2] + 6)
    a1 = ease(h(.6), h(1.4), T) * (1 - ease(h(1.72), h(2), T))
    a2 = ease(h(2.1), h(2.6), T) * (1 - ease(h(2.78), h(3), T))
    kn = lerp(V(10, 6, KQ1[2]), V(12, 24, KQ1[2] + 3), a1) if T < h(1.72) else lerp(V(12, 24, KQ1[2] + 3), KQ1, ease(h(1.72), h(2), T) ** 1.5)
    kr = lerp(V(16, 2, zr[2] + 9), V(13, 25, KQ2[2] + 2), ease(h(1.9), h(2.6), T)) if T < h(2.75) else lerp(V(13, 25, KQ2[2] + 2), KQ2, ease(h(2.75), h(3), T) ** 1.5)
    kn = lerp(kn, V(9, 7, KQ1[2] + 5), ease(h(2.5), h(3.3), T))
    raksasa_di(m, T, zr, -pi / 2 - .55, kn, kr, lean=.16 + .10 * hantam(T - h(2), .8) + .12 * hantam(T - h(3), .8), rahang=.5 + .4 * max(hantam(T - h(2)), hantam(T - h(3))), tunduk=.22, toleh=-.10, tekuk=(V(-.4, .9, .2), V(.4, .9, .2)))
    for t, c, b in ((T - h(2), KQ1, 1), (T - h(3), KQ2, 2)):
        serpihan(m, t, c * V(1, 0, 1) + V(0, .3, 0), 22, 11, .62, b, (-3, 3, -2), 18, .1, 1.6, jaga=(V(-.6, 2.4 + y, zq(T)),))
        debu(m, c * V(1, 0, 1), t, 3.2, 12)


hentam2 = hentam


@di_efek
def e_hentam(T, eye):
    d = []
    for t, c, b in ((T - h(2), KQ1, 1), (T - h(3), KQ2, 2)):
        o = c * V(1, 0, 1) + V(0, .12, 0)
        d += X.pukulan(o, t, 1.7, X.EMAS_, 0., 30, benih=b, kilat=.4, laju=1.5) + X.cincin_suar(o, t, 15, X.EMAS_, .5, .05, V(0, 1, 0)) + X.tanah_retak(o, t, X.EMAS_, 5.0, 2.0)
    return d


# ------------------------------------------------------------ h4-h8: berlari naik di lengan raksasa
ZN = 96.0
CN = V(21.5, 8.2, ZN + 5)
KNN = V(1.0, 1.6, ZN)                                                          # kepalan yang menempel di jalan
_kaki = {}


def _tulang(T):
    """Bahu, siku, kepalan kanan raksasa di bingkai ini; sama dengan hitungan raksasa_batu."""
    A = rot(-pi / 2 - .25) @ tilt(.14)
    b = CN + A @ V(-5.1, 1.9, 0)
    e = dua_ruas(b, KNN, 6.6, 6.9, A @ V(-.15, 1, .1))
    return b, e


BN, EN = _tulang(0)
_jal = [V(-2.6, 0, ZN - 2.0), KNN + V(-.3, 1.75, -.2), KNN + .25 * (EN - KNN) + V(0, 1.95, 0), EN + V(0, 1.62, 0), lerp(EN, BN, .5) + V(0, 1.72, 0), BN + V(.4, 2.25, 0)]
_sj = np.concatenate(([0], np.cumsum([np.linalg.norm(b - a) for a, b in zip(_jal, _jal[1:])])))
_pj = PchipInterpolator(_sj, np.array(_jal))
SJ = _sj[-1]
TN0, TN1 = h(4) - .05, h(7.9)
sn = lambda T: SJ * (T - TN0) / (TN1 - TN0)
LN = 1.45


def naik(m, T):
    """Langkah kaki menapak di permukaan lengan batu."""
    seting(m, T)
    fase = sn(T) / LN
    pos = lambda s: _pj(float(np.clip(s, 0, SJ))) + (V(-.25, 0, -.97) * min(0, s) * -1 if s < 0 else 0)
    o = pos(sn(T))
    d = unit((pos(sn(T) + .6) - pos(sn(T) - .6)) * V(1, 0, 1))
    yaw = float(np.arctan2(d[0], d[2]))
    from engine.animation import steps
    k_ = rot(yaw) @ V(1, 0, 0)
    kaki = steps(fase, lambda j, s: pos((j + .5) * LN) + .15 * s * k_, contact=.62)
    naiknya = float(unit(pos(sn(T) + .8) - pos(sn(T) - .8))[1])
    tampil(m, T, "zems", o, yaw, feet=kaki, id="nz", rasa=dict(BIASA, marah=.15), lean=.26 + .30 * max(0, naiknya), bob=.12 * sin(fase * pi) ** 2 - .10, bank=.05 * cos(fase * pi), nod=-.14, angin=.45)
    if HL.merekam():
        return
    g1, g2 = T - h(6), T - h(7)
    p1, p2 = pos(sn(h(6)) - 2.6), pos(sn(h(7)) - 2.6)
    a = V(13, 24, ZN + 7)
    if T < h(6):
        kr = lerp(V(17, 5, ZN + 14), lerp(a, p1 + V(0, 1.2, 0), ease(h(5.72), h(6), T) ** 1.5), ease(h(4.4), h(5.3), T))
    elif T < h(7):
        kr = lerp(p1 + V(0, 1.2, 0), lerp(a, p2 + V(0, 1.2, 0), ease(h(6.74), h(7), T) ** 1.5), ease(h(6.1), h(6.6), T))
    else:
        kr = lerp(p2 + V(0, 1.2, 0), a + V(2, 0, 2), ease(h(7.15), h(8), T))
    sakit = max(hantam(g1, 1.0), hantam(g2, 1.0))
    raksasa_di(m, T, CN, -pi / 2 - .25, KNN, kr, lean=.14, rahang=.35 + .6 * sakit, tunduk=.18 - .2 * sakit, toleh=-.35, mata=1 + .5 * sakit, tekuk=(V(-.15, 1, .1), V(.4, .9, .2)), kepal=(1, .1))
    for t, c, b in ((g1, p1, 1), (g2, p2, 2)):
        serpihan(m, t, c, 14, 9, .5, 10 + b, (-2, 3, 0), 18, -20, 1.5, jaga=(o + V(0, 2.4, 0),))
        debu(m, c, t, 2.0, 9)


naik2 = naik


@di_efek
def e_naik(T, eye):
    pos = lambda s: _pj(float(np.clip(s, 0, SJ)))
    d = []
    for k in (6, 7):
        c = pos(sn(h(k)) - 2.6) + V(0, .3, 0)
        d += X.pukulan(c, T - h(k), 1.5, X.EMAS_, None, 26, benih=k, kilat=.4, laju=1.4) + X.cincin_suar(c, T - h(k), 9, X.EMAS_, .4, .05)
    return d


# ------------------------------------------------------------ h8-h12: di depan muka; raksasa memukul mukanya sendiri
CM = V(0, 0, 0) + V(21.5, 10, 130)
YM = -pi / 2 - .2
AM_ = rot(YM) @ tilt(.05)
KM = CM + AM_ @ V(0, 5.1, 1.1)                                                 # kepala
pm = lambda x, y, z: CM + AM_ @ V(x, y, z)
S1M, S2M = pm(-5.2, 4.55, .3), pm(5.2, 4.55, .2)                                # kedua bahu
TM1, TM2 = h(9), h(11)
GM1 = Gerak("zems",
    (h(7.8), dict(h=S1M + V(0, 1.30, 0), yaw=YM + .9, saku=1., r=("w", *(S1M + V(-.2, 0, -.2))), l=("w", *(S1M + V(.2, 0, .2))))),
    (h(8.55), dict(h=S1M + V(0, 1.12, 0), lean=.16)),
    (h(8.8), dict(h=lerp(S1M, S2M, .14) + V(0, 2.6, 0) + AM_ @ V(0, 0, 1.8), yaw=YM + pi / 2, lean=.05, r=("l", -.15, -.85, .35, .3), l=("l", .15, -1.1, -.35, .8))),
    (h(9), dict(h=lerp(S1M, S2M, .30) + V(0, 4.2, 0) + AM_ @ V(0, 0, 2.6), yaw=YM + 1.2, r=("l", -.18, -.60, .45, .2), l=("l", .15, -.9, .10, .5))),
    (h(9.5), dict(h=lerp(S1M, S2M, .68) + V(0, 4.2, 0) + AM_ @ V(0, 0, 2.2), yaw=YM + .9, lean=-.05)),
    (h(9.95), dict(h=S2M + V(0, 1.25, 0), yaw=YM + .2, r=("w", *(S2M + V(-.25, 0, -.1))), l=("w", *(S2M + V(.2, 0, .1))), lean=.18)),
    (h(10.3), dict(h=S2M + V(0, 1.28, 0), yaw=YM - .5, lean=.02)),
    (h(10.7), dict(h=S2M + V(0, 1.10, 0), lean=.15)),
    (h(10.98), dict(h=lerp(S2M, S1M, .12) + V(0, 4.0, 0) + AM_ @ V(0, 0, .6), lean=-.05, r=("l", -.15, -.85, .30, .3), l=("l", .15, -1.1, -.2, .8))),
    (h(11.5), dict(h=lerp(S2M, S1M, .34) + V(0, 7.4, 0), yaw=YM - .9, lean=.05)),
    (h(12.2), dict(h=lerp(S2M, S1M, .5) + V(0, 9.6, 0), yaw=YM - 1.0)))


def muka_(m, T):
    seting(m, T)
    zems_g(m, T, GM1, "mz", rasa=dict(marah=.05, mata=.70, lirik=(.3, .0)), angin=.4)
    if HL.merekam():
        return
    p1 = KM + AM_ @ V(-.2, -.1, 2.6)                                           # tinju mengenai pipinya sendiri
    p2 = pm(5.0, 4.0, .9)
    w1 = ease(h(8.1), h(8.55), T)
    u1 = ease(h(8.72), h(9), T) ** 1.6
    kr = lerp(pm(9.5, 1, 6), pm(9.8, 7, 7.5), w1)
    kr = lerp(kr, p1 + AM_ @ V(.6, 0, 1.2), u1)
    kr = lerp(kr, pm(9.5, -3, 6), ease(h(9.25), h(9.9), T))
    kn = lerp(pm(-9.5, -2, 5), pm(-7, 9.5, 8.5), ease(h(9.9), h(10.5), T))
    kn = lerp(kn, p2 + AM_ @ V(-.3, 1.2, 1.4), ease(h(10.72), h(11), T) ** 1.6)
    k1, k2 = hantam(T - h(9), 1.3), hantam(T - h(11), 1.2)
    ikut_ = float(np.clip((GM1(T)[0] - CM) @ AM_[:, 0] / 5, -1, 1))
    raksasa_di(m, T, CM - AM_ @ V(0, 0, .9) * k1, YM, kn, kr, lean=.05 - .12 * k1, toleh=.55 * ikut_ * (1 - k1) + .55 * k1, tunduk=.05 - .30 * k1 + .1 * k2, rahang=.25 + .7 * k1 + .6 * k2, mata=1 + .6 * max(k1, k2), bank=.10 * k2)
    for k, c, b in ((9, p1, 1), (11, p2, 2)):
        serpihan(m, T - h(k), c, 16, 8, .5, 20 + b, AM_ @ V(0, 3, 4), 18, -20, 1.5, jaga=(GM1(T)[0] + V(0, .9, 0),))


muka_2 = muka_


@di_efek
def e_muka_(T, eye):
    c1, c2 = KM + AM_ @ V(.1, 0, 2.7), pm(5.0, 4.6, 1.3)
    return X.pukulan(c1, T - h(9), 2.0, X.EMAS_, None, 34, benih=4, kilat=.45, laju=1.5) + X.cincin_suar(c1, T - h(9), 11, X.EMAS_, .45, .05) + X.pukulan(c2, T - h(11), 1.5, X.EMAS_, None, 26, benih=5, kilat=.4, laju=1.4) + X.cincin_suar(c2, T - h(11), 9, X.EMAS_, .4, .05)


# ------------------------------------------------------------ h12-h17: melayang di atas kepala; kedua telapak menepuk; tumit turun
LAMBAT["tepuk"] = [(h(11.9), 1), (h(12.1), .42), (h(12.6), .32), (h(15.1), .34), (h(15.5), 1), *_henti(h(16), .30, .08), (H1, 1)]
wh = lambda k: waktu("tepuk", h(k))
T_TP, T_TM = wh(15.35), wh(16)
HT = KM + V(0, 2.3, 0)                                                         # puncak kepala
GH1 = Gerak("zems",
    (wh(11.8), dict(h=HT + V(0, 4.2, -1.0), yaw=YM, saku=1., lean=.0, r=("l", -.15, -1.05, .10, .3), l=("l", .18, -.75, .25, .2))),
    (wh(13.2), dict(h=HT + V(0, 6.3, -.5), yaw=YM + .2, lean=-.9)),
    (wh(14.4), dict(h=HT + V(0, 7.5, .0), yaw=YM + .1, lean=-5.4, r=("l", -.15, -.95, .25, .3), l=("l", .18, -.72, .35, .2))),
    (wh(15.0), dict(h=HT + V(0, 6.6, .0), yaw=YM, lean=-6.0)),
    (T_TP, dict(h=HT + V(0, 4.3, .3), yaw=YM, lean=-6.3)),
    (T_TM - .09, dict(h=HT + V(0, 3.3, .0), yaw=YM, lean=-6.75, r=("l", -.10, -.10, 1.28, 1.3), l=("l", .18, -.85, -.25, .6))),
    (T_TM, dict(h=HT + V(0, 1.15, -.35), yaw=YM, lean=-6.05, r=("l", -.08, -1.18, .55, .3), l=("l", .20, -.70, .15, .6))),
    (T_TM + .12, dict(h=HT + V(0, 1.00, -.35), lean=-6.0)),
    (T_TM + .5, dict(h=HT + V(0, 1.25, -.2), lean=-6.28, r=("l", -.18, -1.25, .05, 0), l=("l", .18, -1.25, .05, 0))))


def tepuk(m, T):
    seting(m, T, redup=.30 * ease(wh(12.1), wh(12.5), T) * (1 - ease(wh(15.3), wh(15.5), T)))
    k = ease(wh(12.6), wh(13.2), T) * (1 - ease(wh(15.2), wh(15.45), T))
    zems_g(m, T, GH1, "hz2", rasa=dict(marah=.05 + .3 * (T > T_TM - .2), mata=.60, lirik=(.0, .1)), angin=.5)
    if HL.merekam():
        return
    u = ease(wh(12.0), T_TP, T) ** 1.4
    c = HT + V(0, 7.0, 0)
    X_ = AM_[:, 0]
    q = ease(T_TP + .1, T_TM, T)
    n = hantam(T - T_TM, 1.6)
    tr = .8 * n
    kn, kr = (lerp(c + s * X_ * (11.0 * (1 - u) + 1.75) - V(0, 5.0 * (1 - u), 0) + AM_ @ V(0, 0, 1.2), c + s * X_ * 6 + V(0, -7.5, 0) + AM_ @ V(0, 0, 3), q) for s in (-1, 1))
    dk = ease(T_TM, T_TM + .10, T)
    raksasa_di(m, T, CM - V(0, 1.5 * dk, 0), YM, kn - V(0, 1.5 * dk, 0), kr - V(0, 1.5 * dk, 0), lean=.05 + .10 * dk, tunduk=-.55 * ease(wh(12), wh(13), T) * (1 - q) + .42 * dk, rahang=.45 + .5 * dk, mata=1.1 + .7 * dk, tekuk=(V(-1, .2, .2), V(1, .2, .2)), kepal=(0, 0))
    serpihan(m, T - T_TM, HT, 24, 10, .6, 31, (0, 4, 0), 18, -20, 1.6, jaga=(GH1(T)[0] + V(0, .9, 0),))
    debu(m, HT, T - T_TM, 2.6, 12)


tepuk2 = tepuk3 = tepuk


@di_efek
def e_tepuk(T, eye):
    c = HT + V(0, 7.0, 0) + AM_ @ V(0, 0, 1.2)
    return X.pukulan(c, T - T_TP, 1.6, X.BAJA_, None, 24, benih=2, kilat=.35) + X.cincin_suar(c, T - T_TP, 12, X.BAJA_, .35, .05) + X.pukulan(HT, T - T_TM, 2.6, X.ES_, None, 46, benih=8, kilat=.45, laju=1.8) + X.cincin_suar(HT, T - T_TM, 22, X.ES_, .5, .05, V(0, 1, 0)) + X.cincin_suar(HT, T - T_TM - .05, 30, X.EMAS_, .55, .03, V(0, 1, 0))


# ------------------------------------------------------------ h17-H1: raksasa tumbang ke sungai, Zems berlari di punggungnya lalu melompat
ZB_ = 92.0
T_RB = h(18.55)                                                                # badan raksasa membentur sungai


def _tumbang(u):
    """Condong dan letak dada raksasa yang rebah melintang di jembatan; u 0..1."""
    return 1.27 * u, V(lerp(19.5, .8, u), lerp(10.0, 3.7, u ** 1.4), ZB_)


def rebah(m, T):
    """Raksasa rebah ke depan menyeberangi jembatan dan tercebur di sisi lain; Zems berlari di atas punggungnya."""
    seting(m, T)
    u = np.clip((T - h(16.7)) / (T_RB - h(16.7)), 0, 1) ** 1.9
    th, pusat = _tumbang(u)
    yw = -pi / 2
    A = rot(yw) @ tilt(th)
    lp = T - h(17.0)
    hz_ = pusat + A @ V(0, lerp(8.2, 2.0, float(np.clip(lp / .95, 0, 1))), lerp(.2, -3.0, float(np.clip(lp / .5, 0, 1))))
    hz_ = hz_ + V(0, 1.35, 0)
    l_ = np.clip((T - h(18.3)) / (1.9 * B), 0, 1)                              # lompat ke jalan jembatan
    akh = V(-.5, 1.30, ZB_ + 9.5)
    hh = lerp(hz_, akh, float(l_)) + V(0, 7.5 * 4 * l_ * (1 - l_) * .5, 0)
    fs = 9.5 * (T - h(17))
    s1, c1 = sin(fs), cos(fs)
    badan_bebas(m, T, "zems", hh, rot(-pi / 2 * (1 - l_)) @ tilt(.25 - .1 * l_), [(hh + rot(-pi / 2 * (1 - l_)) @ V(-.16, -1.18 + .35 * max(0, s1), .55 * c1 * (1 - .4 * l_)), .5 * max(0, s1)), (hh + rot(-pi / 2 * (1 - l_)) @ V(.16, -1.18 + .35 * max(0, -s1), -.55 * c1 * (1 - .4 * l_)), .5 * max(0, -s1))], "rz", rasa=dict(BIASA, marah=.1), angin=.5)
    if HL.merekam():
        return
    raksasa_batu(m, pusat, yw, pusat + A @ V(-9.0, 4 + 3 * u, 3), pusat + A @ V(9.0, 4 + 3 * u, 3), lean=th, rahang=.9, mata=1.7, tunduk=-.25, kepal=(0, 0), T=T)
    t = T - T_RB
    air(m, V(20, YS + 1, ZB_), t, 10, 30, 27, 5)
    air(m, V(-15, YS + 1, ZB_), t - .05, 7, 20, 22, 6)
    for x in (-6, 0, 6):
        serpihan(m, t + .12, V(x, .5, ZB_), 16, 12, .8, 40 + x, (0, 5, 2), 18, .1, 1.8)
        debu(m, V(x, .1, ZB_), t + .12, 2.6, 10)


@di_efek
def e_rebah(T, eye):
    c = V(0, .3, ZB_)
    return X.cincin_suar(c, T - T_RB + .1, 26, X.EMAS_, .6, .04, V(0, 1, 0)) + X.pukulan(c, T - T_RB + .1, 2.4, X.EMAS_, 0., 40, benih=6, kilat=.35, laju=1.8)


# ------------------------------------------------------------ dua puluh detik; Brakk menyalakan ransel jetnya; Zems melompat dari jembatan
def duapuluh(m, T):
    seting(m, T)
    a, b = U["twenty seconds"][:2]
    lari(m, T, V(0, 0, 106), T_20, id="d2", nod=-.13, turn=.06, angin=.5, rasa=dict(buka=bicara(T, a, b), alis=-.25, mata=.84, marah=0, lirik=(-.3 * denyut(a - .25, a + .25, T), .65 * denyut(a - .25, a + .25, T))))
    if not HL.merekam():                                                       # raksasa tergeletak melintang di jembatan
        th, c = _tumbang(1.0)
        A = rot(-pi / 2) @ tilt(th)
        raksasa_batu(m, c, -pi / 2, c + A @ V(-9, 7, 3), c + A @ V(9, 7, 3), lean=th, rahang=.5, mata=.25, tunduk=-.1, kepal=(0, 0), T=T)
    air(m, V(-13, YS + 6, ZB_), T - T_20 + .45, 9, 26, 26, 7)
    air(m, V(14, YS + 6, ZB_), T - T_20 + .40, 9, 26, 24, 8)


def sendiri(m, T):
    seting(m, T)
    a, b = U["i'll stop him myself"][:2]
    n = hantam(T - a - .03, 1.1)
    j = ease(a + .62, a + .95, T)
    t = max(0.0, T - (b - .12))
    y = .35 * j * (1 + .25 * sin(17 * T)) + 60 * t * t
    brakk(m, T, V(0, y, 40), pi, "s1", ka=tuple(V(-.84, 1.66, .46) + V(0, .1, .1) * n), ki=tuple(lerp(V(.30, 1.92, .78), V(.86, 1.45, .25), j)), jari=(None, "batu"), D=(-.20, .96, .14), lean=.06 * n + .04 * j, nod=-.03 - .12 * ease(b - .2, b, T), jet=1.25 * j,
          feet=[(V(.27, max(0, y - .05), 40.0), None, tilt(-.3 * j)), (V(-.27, max(0, y - .05), 39.9), None, tilt(-.3 * j))], rasa=dict(marah=1.0, mata=1.0, buka=bicara(T, a, b, 1.15)))
    debu(m, V(0, .05, 40), T - a - .66, 2.4, 12)
    debu(m, V(0, .05, 40), T - b + .10, 3.4, 14)


@di_efek
def e_sendiri(T, eye):
    b = U["i'll stop him myself"][1]
    return X.ledakan_(V(0, .1, 40), T - b + .12, 2.6, T, True, 3, True, .2)


_ikz = lambda f_, *k: _ikutz(f_, *k)
_kr = lambda o, *k: (lambda t: (lambda q: (o + V(*q[:3]), o + V(*q[3:6]), q[6], q[7]))(antar(t, *k)))
BIDIKAN_LAGA2 = [
    jalur("heran", _kr(V(0, 0, -2), (T_HERAN, 2.2, 1.9, -8.6, -.05, 3.5, 0, 60, 4), (T_HERAN + .8, 1.0, 2.5, -7.4, .15, 3.7, 0, 56, 1), (T_40, .5, 2.8, -6.6, .2, 3.8, 0, 55, -1)), T_HERAN, T_40, "depan_", 22),
    jalur("empat", _ikutz(lambda t: 14 + VL * (t - T_40), (T_40, -1.5, 2.0, 5.3, .05, 2.5, 0, 56, -4), (T_LEPAS, -.5, 2.3, 4.1, .0, 2.62, 0, 52, 0)), T_40, T_LEPAS, "depan", 20, (0, 0, 18)),
    jalur("lepas_", _kr(V(0, 0, 2), (T_LEPAS, -2.6, 1.5, -9.0, .25, 3.4, 0, 60, -4), (T_BANGUN, -1.2, 2.2, -7.6, .3, 3.7, 0, 57, 0)), T_LEPAS, T_BANGUN, "depan_", 20),
    jalur("bangkit", _ikutz(lambda t: 42 + VL * (t - T_BANGUN), (T_BANGUN, -5.0, 2.2, -8.6, 9.0, 3.4, 18, 68, 5), (H0 + .2, -5.6, 1.5, -10.0, 9.5, 7.8, 17, 72, 0)), T_BANGUN, H0, "depan_", 34, (4, 0, 60)),
    jalur("hentam", _ikutz(zq, (H0, -5.6, 1.5, -10.0, 10.0, 8.0, 17, 73, 3), (h(1.3), -5.8, 1.4, -10.4, 9.0, 8.2, 14, 76, -2), (h(2), -5.0, 1.6, -9.4, 4.0, 5.2, 8, 72, 0), (h(2.35), -4.8, 1.9, -9.4, 3.2, 4.6, 8, 72, 2)), H0, h(2.35), "depan_", 34, (2, 0, KQ1[2])),
    jalur("hentam2", _ikutz(zq, (h(2.35), 2.2, 1.9, 9.6, -.1, 3.4, 0, 62, 4), (h(3), .9, 1.7, 8.4, -.2, 3.3, 0, 62, 0), (h(4), -1.2, 1.8, 7.6, -.3, 3.0, 0, 60, -3)), h(2.35), h(4), "depan", 30, (0, 0, KQ2[2])),
    jalur("naik", lambda t: (lambda o, q: (o + V(*q[:3]), o + V(*q[3:6]), q[6], q[7]))(_pj(float(np.clip(sn(t), 0, SJ))), antar(t, (h(4), -7.5, 2.2, -5.5, 1.8, 2.6, .8, 64, -4), (h(5.3), -5.6, 3.6, -7.2, 2.4, 3.0, .8, 64, 0), (h(6.25), -4.6, 4.4, -8.0, 2.6, 2.8, .8, 66, 3))), h(4), h(6.25), "depan_", 30, (6, 0, ZN)),
    jalur("naik2", lambda t: (lambda o, q: (o + V(*q[:3]), o + V(*q[3:6]), q[6], q[7]))(_pj(float(np.clip(sn(t), 0, SJ))), antar(t, (h(6.25), 5.4, 4.6, -6.6, -.6, 2.0, .5, 62, 4), (h(7), 6.0, 5.2, -5.6, -.9, 1.7, .5, 64, 0), (h(8), 5.6, 4.8, -6.4, -.3, 2.4, .5, 62, -3))), h(6.25), h(8), "depan_", 30, (10, 0, ZN)),
    jalur("muka_", lambda t: (lambda q: (pm(*q[:3]), pm(*q[3:6]), q[6], q[7]))(antar(t, (h(8), -4.0, 7.4, 16.5, -3.3, 7.2, 0, 60, 4), (h(9), .8, 7.4, 16.0, -.1, 7.9, 0, 60, 0), (h(10), 2.4, 7.0, 16.0, 1.2, 7.2, 0, 60, -3))), h(8), h(10), "emasm", 30),
    jalur("muka_2", lambda t: (lambda q: (pm(*q[:3]), pm(*q[3:6]), q[6], q[7]))(antar(t, (h(10), 10.5, 8.8, 10.5, 3.2, 7.2, .4, 62, -5), (h(10.7), 9.4, 9.2, 11.8, 3.2, 8.4, .6, 62, -2), (h(11.2), 8.4, 9.8, 12.8, 2.8, 10.6, .6, 62, 0), (h(12), 6.2, 11.0, 14.0, 1.8, 13.6, .6, 64, 3))), h(10), h(12), "emasm", 30),
    jalur("tepuk", lambda t: (lambda q: (HT + AM_ @ V(*q[:3]), HT + AM_ @ V(*q[3:6]), q[6], q[7]))(antar(t, (h(12), 4.2, 2.2, 11.5, 0, 4.2, 0, 62, 5), (h(14), 1.8, 4.4, 11.5, 0, 5.4, 0, 62, 0), (h(15.4), -.6, 4.8, 11.0, 0, 5.8, 0, 62, -2))), h(12), h(14.3), "emasm", 30),
    jalur("tepuk2", lambda t: (lambda q: (HT + AM_ @ V(*q[:3]), HT + AM_ @ V(*q[3:6]), q[6], q[7]))(antar(t, (h(14.3), -2.6, 4.4, 9.4, 0, 7.6, 0, 62, -4), (h(15.1), -1.8, 4.0, 9.8, 0, 7.0, 0, 62, 0), (h(15.5), -1.4, 3.6, 10.2, 0, 6.2, 0, 62, 2))), h(14.3), h(15.5), "emasm", 30),
    jalur("tepuk3", lambda t: (lambda q: (HT + AM_ @ V(*q[:3]), HT + AM_ @ V(*q[3:6]), q[6], q[7]))(antar(t, (h(15.5), 5.0, -1.0, 14.0, 0, 1.6, 0, 62, 4), (h(16), 4.4, -1.4, 13.2, 0, .6, 0, 58, 0), (h(17), 4.0, -1.0, 14.6, 0, .2, 0, 64, -3))), h(15.5), h(17), "emasm", 30),
    jalur("rebah", lambda t: (lambda q: (V(*q[:3]), V(*q[3:6]), q[6], q[7]))(antar(t, (h(17), -5.0, 2.0, ZB_ + 21, 8, 10.5, ZB_, 68, -5), (h(18.5), -3.4, 2.2, ZB_ + 20, 1.0, 5.6, ZB_, 64, 0), (T_20, -1.4, 2.4, ZB_ + 18.5, -.3, 3.4, ZB_ + 6, 62, 2))), h(17), T_20, "depan", 34, (0, 0, ZB_)),
    jalur("duapuluh", _ikutz(lambda t: 106 + VL * (t - T_20), (T_20, 1.6, 1.9, 5.6, .05, 2.5, 0, 58, 4), (T_SENDIRI, .5, 2.3, 4.1, .0, 2.62, 0, 52, 0)), T_20, T_SENDIRI, "depan", 20, (0, 0, 110)),
    jalur("sendiri", lambda t: (lambda q: (V(*q[:3]) + V(0, 0, 40), V(*q[3:6]) + V(0, 0, 40), q[6], q[7]))(antar(t, (T_SENDIRI, 1.9, 1.9, -8.4, .3, 3.7, 0, 58, 4), (T_SENDIRI + 1.3, .8, 2.3, -7.4, .3, 3.9, 0, 56, 0), (T_LOMPAT, .6, 1.5, -8.4, .2, 5.4, 0, 64, -2))), T_SENDIRI, T_LOMPAT, "depan_", 20),
]
