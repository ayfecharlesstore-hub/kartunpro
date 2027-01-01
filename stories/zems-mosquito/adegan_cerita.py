# ############################################################ pembuka dan penutup: satu adegan yang disambung di detik 0
A_SEAM, A_BUKA = T_TIDUR - .06 - LAMA, T_BUKA + .05
SDR = dict(h=(0, .50, -.20), lean=-.92, r=("w", -.27, .0, 1.02), l=("w", .30, .0, 1.16), saku=1.)      # bersandar di gundukan, tangan di saku
TUNDUK0 = .46
_BERDIRI0 = dict(r=("w", -.20, 0, .58), l=("w", .20, 0, .52))
GA = Gerak("zems", (-4.4, dict(h=(0, HZ, .55), lean=.0, saku=1., **_BERDIRI0)), (-3.50, dict(h=(0, HZ, .55), lean=.02)), (-3.10, dict(h=(0, .98, .22), lean=.20, l=("w", .30, .0, 1.05))), (-2.78, dict(SDR, h=(0, .56, -.16), lean=-.55, r=("l", -.20, -.95, .75, .3))), (-2.52, dict(SDR, h=(0, .46, -.22), lean=-.99)), (-2.25, dict(SDR, lean=-.90)), (-2.0, SDR), (9, SDR))
MATA_A = lambda T: lerp(lerp(.78, .46, ease(-2.0, -1.2, T)), .85, ease(-.86, -.58, T))         # mengantuk, lalu melirik nyamuk di atas kepalanya


def zems_sandar(m, T, id, kepala=TUNDUK0, turn=0.0, rasa=None, **a):
    """Zems bersandar; mengembalikan (kepala, sumbu kepala) di dunia."""
    return zems_g(m, T, GA, id, rasa=dict(BIASA, **(rasa or {})), nod=kepala, turn=turn, **a)[:2]


BSR = 1.75                                                                     # nyamuk saat dekat kamera


def di_hidung(k, H, yaw=.9, x=.0, y=-.125):
    """Letak dan kerangka nyamuk yang berdiri dengan keenam kakinya di ujung hidung Zems. yaw = arah hadap di permukaan wajah (0 = ke dahi)."""
    q = np.asarray(K_.muka(x, y, 1.06, .0), float)
    n = unit(H @ (q * V(1, 1, 1.1)))
    z = H @ V(sin(yaw), cos(yaw), 0)
    z = unit(z - n * (z @ n))
    return k + H @ q + n * .50 * Ny.UK, np.column_stack((np.cross(n, z), n, z))


def penanda(m, p, r=.085, tebal=.0035, daya=1.0):
    """Lingkaran cahaya tipis di sekeliling nyamuk, menghadap kamera: penunjuk kecil di gambar sampul."""
    e = np.asarray(m.eye, float)
    z = unit(e - p)
    x = unit(np.cross(up, z))
    y = np.cross(z, x)
    a = np.linspace(0, 2 * pi, 33)
    c = [p + z * .05 + r * (x * cos(b) + y * sin(b)) for b in a]
    for u, v in zip(c, c[1:]):
        m.rod(u, v, tebal * daya, HANGAT, 1.0, 6)


NA = Jalur((-2.9, 4.2, 4.6, 1.5), (-2.5, 2.6, 4.1, 1.2), (-2.15, .7, 3.0, 1.0), (-1.85, -.8, 2.6, .5), (-1.55, -.4, 3.0, .0), (-1.25, .45, 2.5, .0), (-1.0, .25, 2.0, -.25), (-.80, .0, 1.70, -.50), dengung=.03)


def awal(m, T):
    """Zems bersandar di bukit di depan bulan; nyamuk hinggap di wajahnya. T negatif = ujung akhir video."""
    x = ease(-2.95, -1.95, T)
    seting(m, T, bulan_=.66 * (1 - x) - .035 * denyut(-2.0, -1.72, T), gunung_=.9 * (1 - ease(-2.9, -1.9, T)))
    if -2.02 < T < -1.3 and not HL.merekam():                                  # kilau saat bulan menutup
        pass
    awan_armada(m, T, mana=(0, 1, 2, 3, 4, 5, 6, 7))
    d = ease(-1.0, -.75, T)
    k, H = zems_sandar(m, T, "aw", kepala=TUNDUK0 + .05 * sin(1.3 * T) * 0, rasa=dict(mata=MATA_A(T), lirik=(.5 * ease(-2.6, -2.2, T) * (1 - ease(-1.9, -1.5, T)) - .5 * ease(-1.9, -1.6, T) * (1 - ease(-1.3, -1.0, T)), .25 * ease(-2.6, -2.2, T) * (1 - d) + -.35 * d, 1.0 * d), alis=-.35, senyum=-.06))
    sarung_bukit(m)
    if HL.merekam():
        return
    g_ = ease(T_ECEPT + .1, T_ECEPT + .5, T)
    bangun = ease(T_ECEPT - .05, T_ECEPT + .30, T)                            # berdiri menatap kamera di 'Except this'
    p, R = di_hidung(k, H, lerp(.95, pi + .30 * sin(1.5 * T), ease(T_ECEPT - .25, T_ECEPT, T)))
    p, R = p + R[:, 1] * .22 * Ny.UK * bangun, R @ tilt(-.95 * bangun)
    if T > -.62:
        penanda(m, p, .088 + .006 * sin(2 * pi * T / (2 * B)), .0042, min(1.0, 1.1 * ease(-.62, -.45, T)) * (1 - ease(T_ECEPT + .1, T_ECEPT + .35, T)) + 1e-3) if T < T_ECEPT + .35 else None
    if T < -.78:
        w = ease(-1.05, -.79, T)
        q = lerp(NA(T), p, w)
        v = NA.laju(T)
        A = Ny.hadap_(v)
        u_, _, vt = np.linalg.svd(A * (1 - w) + R * w)
        Ny.jejak(m, lambda t: lerp(NA(t), p, ease(-1.05, -.79, t)), T, .50, .034)
        Ny.nyamuk(m, T, q, u_ @ vt, float(1 - ease(-.95, -.78, T)), .25, Ny.UK, rasa=dict(ngantuk=.2))
    else:                                                                      # berdiri: kaki depan digosok, badan naik turun sedikit
        c = .018 * abs(sin(9 * T)) * ease(1.0, 1.4, T) + .03 * denyut(-.80, -.55, T)
        Ny.nyamuk(m, T, p + R[:, 1] * .12 * c, R @ tilt(.10 * sin(3.1 * T) * g_), 0.0, .25, Ny.UK, rasa=dict(ngantuk=.35 + .3 * sin(1.3 * T) * (1 - g_), lirik=(.5 * sin(1.7 * T) * g_, .2), marah=.3 * g_))


awal2 = awal3 = awal4 = awal


@di_efek
def e_awal(T, eye):
    c = np.asarray(eye, float) + G_.JB * .96 * ARAH_BULAN
    return X.cincin_suar(c, T + 1.96, 210.0, X.BAJA_, .55, .03) if -1.96 < T < -1.3 else []


# ############################################################ "No.": sentilan yang meleset, gunung terbelah
LAMBAT["sentil"] = [(T_BUKA - .3, 1), (T_SENTIL - .16, 1), (T_SENTIL - .06, .45), *_henti(T_SENTIL, .25, .06), (9, 1)]
TS, TGN = waktu("sentil", T_SENTIL), waktu("sentil", T_GUNUNG)
JARI_P = V(-.10, 1.98, .44)                                                    # letak tangan kanan sebelum menyentil, koordinat badan
NS = Jalur((TS - .30, 0, 1.70, -.50), (TS - .16, .03, 1.95, -.40), (TS - .02, .28, 2.55, -.25), (TS + .15, .75, 3.15, -.1), (TS + .4, 1.35, 3.0, -.5), (TS + .7, .7, 3.7, -1.2), (TS + 1.1, -.6, 3.3, -.8), (TS + 1.5, .6, 2.9, -.2), dengung=.04)


def sentil(m, T):
    b = bicara(T, *U["no"][:2])
    buka = lerp(0, .9, 1 - exp(-2.2 * max(0, T - TGN))) * (T > TGN)
    seting(m, T, gunung_=buka)
    awan_armada(m, T, mana=(0, 1, 2, 3, 4, 5, 6, 7))
    naik = ease(TS - .46, TS - .20, T) * (1 - ease(TS + .55, TS + .95, T))
    lp = ease(TS - .01, TS + .035, T)
    ka = lerp(V(-.30, 1.63, .15), V(-.30, 1.93, .84), naik) + naik * (1 - naik) * V(-.9, .1, .5)
    j = np.array(K_.SUIT["batu"]) * 0 + (np.array((.10, .0, 0, 0, .55)) * (1 - lp) + np.array((1, .15, .05, 0, .2)) * lp)
    k, H = zems_sandar(m, T, "sn", kepala=TUNDUK0 - .04 * lp * naik, ka_ganti=None, rasa=dict(buka=.5 * b, mata=.85, marah=.35, lirik=(.55 * ease(TS, TS + .15, T), -.35 + .95 * ease(TS, TS + .15, T), 1.0 * (1 - ease(TS - .02, TS + .08, T)))),
                       tangan_kanan=tuple(ka) if naik > 0 else None, jari=(tuple(j), None) if naik > .25 else None, telapak=(V(.75, .1, .55), None), arah=(V(.55, .75, .35), None) if naik > .25 else (None, None))
    sarung_bukit(m)
    if HL.merekam():
        return
    p, R = di_hidung(k, H, .95)
    w = ease(TS - .24, TS - .10, T)
    f_ = lambda t: lerp(p, NS(t), ease(TS - .24, TS - .10, t))
    if w < .02:
        Ny.nyamuk(m, T, p, R, 0.0, .25, Ny.UK, rasa=dict(ngantuk=.3))
    else:
        v = (f_(T + .01) - f_(T - .01)) / .02
        Ny.jejak(m, f_, T, .45, .034, mulai=TS - .24)
        u_, _, vt = np.linalg.svd(R * (1 - w) + Ny.hadap_(v) * w)
        Ny.nyamuk(m, T, f_(T), u_ @ vt, w, .25, besar_(T), rasa=dict(lirik=(0, .2)))
    a_ = V(0, 2.25, .0)
    c_ = P_GUNUNG + V(0, 0, 0)
    Rg = kerangka_arah(c_ - a_, V(-N_GUNUNG[1], N_GUNUNG[0], 0) * 0 + np.cross(c_ - a_, np.cross(N_GUNUNG, c_ - a_)))
    gelombang_tebas(m, a_, c_, T - TS, TGN - TS, Rg, 2.5, 110)
    percik_air(m, T - TGN - .62, GN + V(-85, 6, 40), 60, 46, 3, 62)
    serpihan(m, T - TGN, P_GUNUNG, 40, 60, 9, 4, (0, 20, 30), 30, (BATU_, BATU_L), YL, 2.5, "kubus")
    debu(m, V(0, .2, .6), T - TS, 2.0, 8, .6, .35)


besar_ = lambda T: Ny.UK
sentil2 = sentil3 = sentil4 = sentil


@di_efek
def e_sentil(T, eye):
    c = V(.02, 2.05, -.30)
    return X.pukulan(c, T - TS, .9, X.ES_, None, 24, benih=2, kilat=.35, laju=1.5) + X.cincin_suar(c, T - TS, 4.2, X.ES_, .30, .05) + X.cincin_suar(c, T - TS - .05, 9.0, X.ES_, .36, .03) + X.cincin_suar(P_GUNUNG, T - TGN, 190.0, X.ES_, .5, .04)


# ############################################################ "Nobody knows we're here!": geladak kapal utama di balik awan
K0 = KP[0][0]
GB_ = V(-2.1, 0, -1.9)                                                         # Brask di geladak tengah, di kiri garis belahan
AWAK0 = np.array([(-3.9, 0, -5.4), (-.9, 0, -5.6), (1.9, 0, -4.6), (3.6, 0, -2.2), (1.6, 0, -1.2), (3.4, 0, .9)], float)
BARIS = np.array([(s * .86, 0, z) for s in (1, -1) for z in (1.2, 3.1, 5.0, 8.2, 10.0)], float)      # dua baris berdampingan: belahan lewat tepat di sela mereka


AWAK2 = np.concatenate((BARIS[(BARIS[:, 0] > 0) | (BARIS[:, 2] > 7)], AWAK0, [(-4.1, 0, -3.3), (-.45, 0, -3.6), (-2.4, 0, -5.9)]))      # berdiri di sekitar Brask tanpa menutupinya


def di_kapal(j, T, p):
    o, R = letak_kapal(j, T)
    return o + R @ np.asarray(p, float), R


def intip(m, T):
    seting(m, T)
    b = bicara(T, *U["nobody knows we're here"][:2])
    satu_kapal(m, T, 0, rinci=1)
    o, R = di_kapal(0, T, GB_)
    satu_kapal(m, T, 1)
    satu_kapal(m, T, 2)
    t0 = mulai("nobody knows we're here")
    lh = ease(t0 - .12, t0 + .12, T)                                           # menurunkan teropong lalu berbisik
    brask(m, T, o, 0.0, "it", teropong=(.10 * lh, lerp(-.05, .50, lh), 1), ka=tuple(lerp(V(-.16, 2.32, .92), V(-.72, 1.75, .78), lh)), ki=tuple(lerp(V(.72, 1.6, .5), V(.34, 2.16, .74), lh)), jari=(None, "kertas"), arah=(None, V(-.55, .9, .1)), telapak=(None, V(-.9, 0, -.4)), lean=.10 + .06 * sin(3 * T),
          turn=.30 * sin(2.6 * (T - t0)) * lh, rasa=dict(buka=.75 * b, senyum=.6, marah=.55, mata=.95, lirik=(.9 * sin(2.6 * (T - t0) + .5) * lh, 0)))
    if not HL.merekam():
        Ar.pasukan(m, np.array([di_kapal(0, T, p)[0] for p in AWAK0]), 0, "tegak", T=T)
        q = np.array([(-6.5, -3.2, 2.5), (6.6, -3.4, 1.5), (-12.6, 1.0, -8), (12.8, .5, -9), (-3.2, -4.6, 9), (4.2, -4.9, 8), (0, 4.5, -34)]) + K0
        q[:, 0] += .7 * np.sin(.5 * T + np.arange(7))
        awan(m, q, np.array([4.2, 4.6, 5.5, 6, 4.2, 4.0, 17]), np.arange(7) * .7 * (np.arange(7) < 6))
        awan_armada(m, T, tutup_=.55, mana=(0, 1, 3, 4, 5, 6, 7, 8, 9, 10))


# ############################################################ tebasan pertama: pedang keluar, kapal terbelah di sela prajurit
LAMBAT["cabut"] = [(T_CABUT - .3, 1), *_henti(T_TEBAS, .35, .05), (T_KAPAL - .08, 1), (T_KAPAL, .30), (T_KAPAL + .16, .30), (T_KAPAL + .34, .9), (T_TAHU + 1, 1)]
TC, TT, TK = T_CABUT, waktu("cabut", T_TEBAS), waktu("cabut", T_KAPAL)
ZS = V(.0, 1.10, -1.42)                                                        # Zems berdiri di puncak gundukan, menghadap laut
_gz = lambda t, x, y, z: (t, x + ZS[0], y + ZS[1], z + ZS[2] - .55)
NC = Jalur(*(_gz(*k_) for k_ in ((TC - .3, .6, 2.9, -1.0), (TC + .05, -1.1, 2.9, -1.6), (TC + .25, -.2, 3.5, -2.0), (TT - .12, .0, 2.35, -1.9), (TT - .02, .05, 2.3, -1.9), (TT + .07, .85, 2.35, -1.8), (TT + .2, 1.25, 2.9, -1.6), (TT + .5, .5, 3.4, -1.9), (TT + .9, 1.0, 2.9, -1.4))), dengung=.03)


def cabut(m, T):
    """Pedang keluar, ditebaskan tegak lurus; nyamuknya bergeser selangkah ke samping, kapal di belakangnya terbelah memanjang di sela dua baris prajurit."""
    sb = T - TK
    seting(m, T)
    t_ = ease(TT - .07, TT + .035, T)
    a_ = ease(TC + .06, TT - .16, T)
    e_ = ease(TT + .04, TT + .30, T)
    dk = ease(TT - .20, TT - .05, T)
    if m.shot in ("cabut", "cabut2") or HL.merekam():
        ka = lerp(lerp(V(-.78, 1.50, .35), V(-.62, 2.98, .10), a_), lerp(V(-.16, 1.55, .98), V(-.34, 1.38, .72), e_), t_)
        D = unit(lerp(lerp(V(-.5, .8, .2), V(.16, 1, -.22), a_), lerp(V(.04, -.18, 1), V(.0, -.62, .9), e_), t_))
        zems(m, T, ZS, pi, "cb", ka=tuple(ka), lepas=True, arah_alat=tuple(D), lean=-.10 * a_ * (1 - t_) + .30 * t_ * (1 - .5 * e_), turn=.12 * a_ * (1 - t_), rasa=dict(mata=.72, marah=.45, lirik=(0, .1)))
        sarung_bukit(m, isi=False)
        si_nyamuk(m, T, NC, ke=ZS + V(0, 2.6, 0), besar=1.15, ekor=.35, tebal=.034, rasa=dict(ngantuk=.3))
        sabit(m, ZS + V(-.1, 1.85, -.1), np.column_stack((V(0, 0, -1), V(0, 1, 0), V(1, 0, 0))), 2.9, T - TT + .03, 2.6, daya=1, lama=.34)
        Rg = kerangka_arah(V(0, .03, -1), V(1, 0, 0))
        gelombang_tebas(m, ZS + V(0, 2.0, -2.4), K0 + V(0, 4, 0), T - TT - .02, (TK - TT) * 1.1, Rg, 2.6, 15)
        awan_armada(m, T, tutup_=.55 * (1 - ease(TT + .05, TT + .3, T)))
    if not HL.merekam():
        for j in (1, 2, 3, 4):
            satu_kapal(m, T, j)
    satu_kapal(m, T, 0, "panjang", sb, rinci=1, awak=BARIS, pose="tegak" if sb < .22 else "kaku")
    if m.shot not in ("cabut", "cabut2") and not HL.merekam():
        gelombang_tebas(m, K0 + V(0, 3.5, 22), K0 + V(0, 3.5, -30), T - TK + .13, .36, kerangka_arah(V(0, 0, -1), V(1, 0, 0)), 11, 13)
        serpihan(m, sb, K0 + V(0, 1.5, 6), 20, 8, .6, 8, (0, 5, 0), 14)
        awan_armada(m, T)


cabut2 = cabut3 = cabut4 = cabut


@di_efek
def e_cabut(T, eye):
    return X.cincin_suar(K0 + V(0, 3, 9), T - TK, 26.0, X.ES_, .40, .04) + X.garis_laju(ZS + V(0, 2, -2), K0 + V(0, 3, 0), T - TT, X.ES_, 2.2, 34, .28, 3)


# ############################################################ "He knows we're here!", "Stay still.", "Nobody move!"
def tahu(m, T):
    seting(m, T)
    b = bicara(T, *U["he knows we're here"][:2])
    s = T - T_KAPAL + .2
    q = satu_kapal(m, T, 0, "panjang", s, rinci=1, awak=AWAK2, pose="kaget")
    o, R = q[-1]                                                                # Brask di belahan kiri
    tr = .03 * sin(40 * T)
    brask(m, T, o + R @ GB_, 0.0, "th", ka=(-.62 + tr, 2.62, .42), ki=(.62 + tr, 2.62, .42), jari=("kertas", "kertas"), arah=(V(.55, .8, .1), V(-.55, .8, .1)), telapak=(V(.8, 0, .3), V(-.8, 0, .3)), lean=-.10, bank=tr, turn=.12 * sin(17 * T), rasa=dict(buka=b, mata=1.5, sedih=.85, senyum=-.3, lirik=(.1 * sin(23 * T), .1)))
    if not HL.merekam():
        for j in (1, 3, 5):
            satu_kapal(m, T, j)
        awan_armada(m, T)


ND = Jalur((T_DIAM - .4, -.5, 3.1, 2.6), (T_DIAM - .05, .10, 2.80, 2.20), (T_DIAM + .4, .02, 2.86, 2.16), (T_DIAM + .9, .015, 2.87, 2.18), (T_DIAM + 1.4, .0, 2.885, 2.17), dengung=.008)


def diam(m, T):
    """Ujung pedang menunjuk nyamuk; ia tidak melihat armada di belakangnya."""
    seting(m, T)
    b = bicara(T, *U["stay still"][:2])
    u = ease(T_DIAM - .2, T_DIAM + .18, T)
    zems(m, T, V(0, 0, 0), 0.0, "dm", ka=tuple(lerp(V(-.62, 1.60, .55), V(-.64, 1.58, .40), u)), lepas=True, arah_alat=tuple(unit(lerp(V(-.6, .5, .6), V(.33, .42, .84), u))), turn=.05 * sin(3 * T), rasa=dict(buka=.55 * b, mata=.70, marah=.5, lirik=(.35 * sin(5.2 * (T - T_DIAM)), .25, .25)))
    si_nyamuk(m, T, ND, ke=V(0, 2.8, 9), rasa=dict(ngantuk=.35, marah=.3))
    if not HL.merekam():
        satu_kapal(m, T, 0, "panjang", T - T_KAPAL + .2)
        for j in (1, 2, 3, 4):
            satu_kapal(m, T, j)
        awan_armada(m, T)


def beku(m, T):
    """Semua membeku; hanya mata dan keringat yang bergerak."""
    seting(m, T)
    b = bicara(T, *U["nobody move"][:2])
    q = satu_kapal(m, T, 0, "panjang", T - T_KAPAL + .2, rinci=1, baling=True, awak=AWAK2, pose="kaku")
    o, R = q[-1]
    k = .010 * sin(47 * T)
    brask(m, T, o + R @ GB_, 0.0, "bk", ka=(-1.02 + k, 1.95, .62), ki=(1.02 + k, 1.95, .62), jari=("kertas", "kertas"), arah=(V(-.7, .35, .6), V(.7, .35, .6)), telapak=(V(0, -1, .3), V(0, -1, .3)), lean=.06, rasa=dict(buka=.55 * b, senyum=.55, mata=1.35, sedih=.35, marah=.2, lirik=(.9 * sin(6 * (T - T_BEKU)), 0)))
    if not HL.merekam():
        for j in (1, 2, 3, 4, 5, 6):
            satu_kapal(m, T, j)
        awan_armada(m, T)


beku2 = beku
_k0 = lambda x, y, z: tuple(K0 + V(x, y, z))
_zs = lambda x, y, z: tuple(ZS + V(x, y, z))
_JN = json.loads(Path(__file__).with_name("letak_ny.json").read_text())           # letak nyamuk yang terukur (ukur_ny4.py), untuk kamera dekat
ny_ = lambda t: V(*(np.interp(t, _JN["t"], np.array(_JN["p"])[:, i]) for i in range(3)))
BIDIKAN_CERITA = [
    bidik("awal", [(t, tuple(lerp(V(-.13, 2.13, .90), V(-.07, 1.91, .74), w)), tuple(lerp(V(-.07, 1.99, -1.0), V(-.03, 1.645, -1.0), w)), lerp(61, 60, w), lerp(-2, 0, w)) for t in np.linspace(0, T_ECEPT - .02, 16)
                   for w in (.80 * ease(.08, .60, t) + .20 * ease(.3, T_ECEPT, t),)], "siang", (0, 0, 0), 16, .06),                       # wajah naik supaya teks jatuh di jaket, bukan di mata
    bidik("awal2", [(t, tuple(PH_ + d * unit(lerp(V(.04, -.03, 1), V(.28, -.10, .70), w))), tuple(PH_ + V(0, -.10 * d, 0)), 50, lerp(3, -3, w)) for t in np.linspace(T_ECEPT, T_BUKA - .02, 13) for PH_ in (ny_(t),) for w in (ease(T_ECEPT - .1, T_ECEPT + .85, t) * .88 + .12 * (t - T_ECEPT) / (T_BUKA - T_ECEPT),) for d in (exp(lerp(np.log(1.0), np.log(.185), w)),)], "siang", (0, 0, 0), 12, .03),
    bidik("sentil", [(T_BUKA - .02, (.16, 1.90, .78), (.01, 1.52, -1.0), 48, -2), (T_BUKA + .35, (.10, 1.88, .63), (.0, 1.52, -1.0), 47, 1), (T_SENTIL - .28, (.05, 1.86, .53), (.0, 1.52, -1.0), 47, 2)], "siang", (0, 0, 0), 14, .12),
    bidik("sentil2", [(T_SENTIL - .30, (-1.35, 1.75, .95), (-.08, 1.66, -.62), 47, 6), *_hentak(T_SENTIL, (-1.25, 1.75, .95), (-.06, 1.72, -.62), 45, 2, (-1.6, 1.6, 1.6), (.02, 2.05, -.6), 55, -5), (T_SENTIL + .24, (-1.65, 1.6, 1.75), (.12, 2.25, -.6), 56, -4)], "siang", (0, 0, 0), 14, .05),
    bidik("sentil3", [(T_SENTIL + .22, (3.6, 2.3, 5.0), (-95, 40, -215), 52, 5), (T_GUNUNG, (3.3, 2.4, 4.6), (-100, 50, -215), 47, -1), (T_GUNUNG + .6, (3.0, 2.5, 4.2), (-102, 46, -215), 44, -2), (T_AWAN - .02, (2.8, 2.6, 3.9), (-103, 40, -215), 43, -3)], "siang", (0, 0, 0), 22, .08),
    bidik("intip", [(T_AWAN - .02, _k0(-3.6, 3.4, 8.5), _k0(-1.9, 3.7, -1.4), 48, 6), (T_AWAN + .55, _k0(-3.0, 3.5, 4.4), _k0(-2.05, 3.75, -1.6), 46, 0), (T_CABUT - .02, _k0(-2.4, 3.6, 3.1), _k0(-2.1, 3.75, -1.6), 44, -3)], "siang", tuple(K0), 22, .14),
    bidik("cabut", [(T_CABUT - .02, (-2.1, 2.1, 1.3), (-.9, 2.3, -.5), 44, 7), (T_CABUT + .2, (-1.9, 2.0, .6), (-.6, 2.6, -.3), 48, 2), (T_TEBAS - .24, (-1.6, 1.7, -2.6), (.0, 2.1, .5), 54, -2)], "siang_", (0, 0, 0), 14, .06) if 0 else
    bidik("cabut", [(T_CABUT - .02, _zs(-2.3, .5, -3.9), _zs(.1, 2.5, 0), 56, 7), (T_TEBAS - .12, _zs(-1.7, .3, -3.9), _zs(.1, 2.9, 0), 58, 2), *_hentak(T_TEBAS, _zs(-1.6, .3, -3.9), _zs(.05, 2.8, 0), 56, 0, _zs(-1.9, .1, -4.4), _zs(.0, 2.2, 0), 64, -7), (T_TEBAS + .14, _zs(-1.9, .1, -4.6), _zs(.0, 2.2, 0), 65, -7)], "siang_", (0, 0, 0), 14, .05),
    bidik("cabut2", [(T_TEBAS + .12, _zs(1.3, 2.4, 5.2), (.0, 4.1, -20), 60, 5), (T_KAPAL - .03, _zs(1.1, 2.6, 4.2), (.0, 4.4, -30), 48, -1)], "siang", (0, 0, 0), 22, .06),
    bidik("cabut3", [(T_KAPAL - .05, _k0(.0, 4.4, 15.5), _k0(0, 2.2, 1), 58, -4), (T_KAPAL + .25, _k0(.0, 4.7, 15.2), _k0(0, 1.9, 1), 60, 0), (T_KAPAL + .74, _k0(.0, 5.6, 15.0), _k0(0, .6, 1), 66, 4)], "siang", tuple(K0), 24, .08),
    bidik("tahu", [(T_TAHU - .02, _k0(-1.5, 6.2, 17.0), _k0(-3.2, 2.0, -1.9), 58, -8), (T_TAHU + .16, _k0(-3.1, 4.2, 9.0), _k0(-5.0, 1.3, -1.9), 54, -3), (T_TAHU + .32, _k0(-4.6, 1.9, 3.1), _k0(-5.5, 1.05, -1.9), 50, 1), (T_DIAM - .02, _k0(-5.0, 1.7, 2.1), _k0(-5.7, 1.15, -1.9), 47, 3)], "siang", tuple(K0), 24, .08),
    bidik("diam", [(t, e, tuple(V(*e) + .45 * unit(V(-.03, 2.62, 0) - V(*e))), l, b) for t, e, l, b in ((T_DIAM - .02, (.20, 2.98, 2.90), 52, 5), (T_DIAM + .4, (.14, 2.94, 2.66), 51, 1), (T_BEKU - .02, (.10, 2.92, 2.54), 50, -1))], "siang", (0, 0, 0), 16, .12),
    bidik("beku", [(T_BEKU - .02, _k0(-4.9, 2.4, 4.4), _k0(-5.9, .7, -1.9), 52, 4), (akhir("nobody move"), _k0(-5.3, 2.1, 3.5), _k0(-5.95, .7, -1.9), 50, 0)], "siang", tuple(K0), 22, .12),
    bidik("beku2", [(akhir("nobody move") + .02, _k0(4, 10, 30), _k0(0, 1, -3), 58, -4), (F0 + .0, _k0(3, 10.5, 33), _k0(0, 1, -3), 60, -2)], "siang", tuple(K0), 40, .15),
]
_KT = np.array([(T_TIDUR - .3, 2.05, 1.45, 7.6, .12, 3.55, -1.5, 56.5, 4.6), (T_TIDUR, 1.9, 1.5, 7.2, .1, 3.4, -1.5, 56, 4), (T_TIDUR + 1.2, 1.2, 1.7, 5.4, .0, 2.35, -1.0, 54, 1), (LAMA - 1.15, .02, 1.90, 2.45, -.10, 1.76, -1.0, 58, -2), (LAMA - .68, -.10, 2.02, 1.35, -.08, 1.80, -1.0, 60, -2), (LAMA - .16, -.13, 2.13, .90, -.07, 1.99, -1.0, 61, -2), (LAMA + .3, -.13, 2.13, .90, -.07, 1.99, -1.0, 61, -2)])
_kt = PchipInterpolator(_KT[:, 0], _KT[:, 1:])
BIDIKAN_TUTUP = [bidik("awal9", [(t, tuple(x[:3]), tuple(x[3:6]), x[6], x[7]) for t in np.linspace(T_TIDUR, LAMA, 34) for x in (_kt(t),)], "siang", (0, 0, 0), 16, .07)]
