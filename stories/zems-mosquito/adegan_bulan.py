# ############################################################ AKSI 2: seluruh armada menembak; Zems hanya mengejar nyamuknya sampai ke bulan
DAYA = 1.0


@lru_cache(None)
def _peluru_b():
    return Bentuk(lambda g_: bola(g_, V(0, 0, 0), V(1, 1, 1), CAT, eye3, .07, BAJA_T, 21, 13))


@lru_cache(None)
def _peluru_dua(j=0):
    n = ((0, 1, 0), (1, .3, 0), (-.7, 1, 0))[j]
    return iris(_peluru_b(), V(0, 0, 0), V(*n), (PEJAL, BAJA_L)), unit(V(*n))


def ekor(m, fn, T, lama=.35, r=.10, n=12, mulai=-1e9):
    """Ekor cahaya biru di belakang Zems."""
    if HL.merekam():
        return
    q = [np.asarray(fn(max(mulai, T - lama * j / n)), float) for j in range(n + 1)]
    for j, (a, b) in enumerate(zip(q, q[1:])):
        if np.linalg.norm(a - b) > 1e-3:
            u = 1 - j / n
            m.rod(a, b, r * u ** .7, CAHAYA, .4 + .6 * u, 7)


@lru_cache(None)
def _lidah():
    """Ekor api meruncing; titik nol di pangkal, memanjang ke +y sejauh 1."""
    def g_(m):
        y = np.linspace(0, 1, 7)
        r_ = np.array([.62, .98, .86, .64, .42, .20, .01])
        for j in range(6):
            putar(m, V(0, 0, 0), [r_[j], r_[j + 1]], [y[j], y[j + 1]], HANGAT, 1.0 - .13 * j, garis=0, n=11)
    return Bentuk(g_)


def asap_ekor(m, a, b, r=.16, kuat=.35):
    """Ekor api di belakang peluru, dari a meruncing ke b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b - a)
    dekat = a + (b - a) * np.clip((m.eye - a) @ (b - a) / max(L * L, 1e-9), 0, 1)   # api yang menutupi kamera tidak digambar
    if L > 1e-3 and np.linalg.norm(m.eye - dekat) > 1.25 * r + 1.0:
        tabur(m, _lidah(), a, align(unit(b - a)), np.array([[1.25 * r, L, 1.25 * r]]))


def armada2(m, T, n, mana=range(10), awan_=None, awak=False):
    """Armada sesudah aksi 1 (semua sudah terpotong)."""
    armada_(m, T, "roti", mana, awak, awan_=awan_)


# ------------------------------------------------------------ A: seluruh meriam ditembakkan; Zems hanya melihat nyamuk
LAMBAT["hujan"] = [(g(0) - .2, 1), (g(2) + .5, 1)]
_rp = np.random.default_rng(41).random((8, 54))
_AS = np.array([KP[int(q * 7)][0] for q in _rp[0]]) + np.stack((-7 + 14 * _rp[1], -3 + 5 * _rp[2], 2 + 10 * _rp[3]), 1)
_SS = np.stack((np.sign(_rp[4] - .5) * (1.25 + 6.5 * np.abs(_rp[4] - .5) * 2), .5 + 5.5 * _rp[5], np.full(54, 2.0)), 1) + BK      # lewat di kanan kirinya
_TT = g(.55) + 1.5 * B * _rp[6]                                                # detik lewat di samping Zems


def hujan(m, T):
    seting(m, T)
    armada2(m, T, "hujan", range(9))
    nj = lambda_jalur(lambda t: BK + V(.75 * sin(5.1 * t), 3.72 + .14 * sin(7.3 * t), -.9 + .25 * cos(5.1 * t)))
    p = nj(T)
    zems(m, T, BK, pi, "hj", ka=(-.85, 1.60, .45), lepas=True, arah_alat=(-.65, -.50, .45), daya=DAYA, angin=.8, turn=-.25 * sin(5.1 * T), lean=.04, rasa=dict(mata=.66, marah=.7, lirik=(-.5 * sin(5.1 * T), .75 + .1 * sin(7.3 * T), .10)))
    if HL.merekam():
        return
    si_nyamuk(m, T, nj, ke=BK + V(0, 3.0, 0), besar=1.15, ekor=.35, tebal=.036, rasa=dict(ngantuk=.45), isi=.7)
    u = (T - (_TT - .85)) / .85                                                # 0 di laras, 1 di samping Zems
    for i in np.where((u > 0) & (u < 1.35))[0]:
        f_ = lambda x: lerp(_AS[i], _SS[i], x) + V(0, 9 * x * (1 - x) * (x < 1), 0)
        if f_(u[i])[1] < .2 and u[i] > 1:
            continue
        tabur(m, _peluru_b(), f_(u[i]), eye3, .48)
        asap_ekor(m, f_(u[i] - .003), f_(u[i] - .045), .36)


hujan2 = hujan
_LD = [(V(x, 0, z), t) for x, z, t in ((-4.5, 3.0, .9), (4.2, 2.0, 1.1), (-7.0, 6.0, 1.3), (6.5, 5.0, 1.45), (-3.0, 7.5, 1.65), (3.0, 8.0, 1.8), (8.0, 1.0, .75))]


@di_efek
def e_hujan(T, eye):
    d = []
    for j in range(9):
        o, R = letak_kapal(j, T)
        t = T - g(0) - .035 * ((3 * j) % 9)
        d += X.pukulan(o + R @ V(-5 * np.sign(o[0] + .1), -1.5, 5), t, 4.5, X.API_, None, 16, benih=j, kilat=.5)
        d += X.pukulan(o + R @ V(3, -1.0, 12), t - .06, 3.5, X.API_, None, 10, benih=j + 9, kilat=.5)
    for i, (p, k) in enumerate(_LD):
        d += X.ledakan_(BK + p, T - g(k), 1.5, T, benih=i, cahaya=.25)
    return d


# ------------------------------------------------------------ B: berlari di atas peluru
LAMBAT["pijak"] = [(g(2) - .2, 1), (g(4) + .5, 1)]
_tp = np.array([g(2.0 + .25 * k) for k in range(10)])
_PP = np.array([BK + V((-1) ** k * .9 + .3 * sin(k), 1.0 + 1.55 * k, -3.0 - 4.6 * k) for k in range(10)])      # tempat pijakan


def _hp(T):
    k = int(np.clip(np.searchsorted(_tp, T, "right") - 1, 0, 8))
    u = float(np.clip((T - _tp[k]) / (_tp[k + 1] - _tp[k]), 0, 1.3))
    return lerp(_PP[k], _PP[k + 1], u) + V(0, HZ + .35 + 1.0 * 4 * u * (1 - u) * .55, 0), k, u


def _gpj(T):
    h, k, u = _hp(T)
    R = rot(pi - .25 * (-1) ** k * sin(pi * u)) @ tilt(.62)
    kk = []
    for d in (-1, 1):
        depan = (d > 0) == (k % 2 == 0)                                        # kaki yang menapak bergantian
        menapak = _PP[k] + V(.05 * d, .50, 0)
        ayun_ = h + R @ V(.2 * d, -.78, .62)
        belakang = h + R @ V(.2 * d, -1.0, -.72)
        if depan:
            p = lerp(menapak, belakang, ease(.12, .42, u))
        else:
            p = lerp(lerp(belakang, ayun_, ease(0, .5, u)), _PP[k + 1] + V(.05 * d, .50, 0), ease(.72, 1, u))
        kk.append((p, -.3 if not depan else -.7))
    return h, R, kk, V(-.95, 1.65, -.10 + .1 * sin(9 * T)), V(0, 0, 0), unit(V(-.55, -.30, -.70)), 0.0


def pijak(m, T):
    seting(m, T)
    armada2(m, T, "pijak", range(7))
    zems_p(m, T, _gpj, "pi", rasa=dict(mata=.66, marah=.7), daya=DAYA, nod=-.35)
    if HL.merekam():
        return
    si_nyamuk(m, T, lambda_jalur(lambda t: _hp(t)[0] + V(.7 * sin(8 * t), 1.25 + .35 * sin(11 * t), -2.0)), besar=1.35, ekor=.22, tebal=.05, rasa=dict(ngantuk=.4), isi=.7)
    ekor(m, lambda t: _hp(t)[0] + V(0, .2, .4), T, .22, .10)
    for k in range(10):                                                        # peluru yang dipijak: datang, tertahan, lalu terhempas ke bawah
        t = T - _tp[k]
        if -.9 < t < 1.2:
            p = _PP[k] + (V(0, 0, 34 * t) if t < 0 else V(0, -9 * t - 14 * t * t, 6 * t))
            tabur(m, _peluru_b(), p, eye3, .50)
            asap_ekor(m, p, p - V(0, 0, 1.6) if t < 0 else p + V(0, 1.2, -.6), .26, .6)
    q = np.random.default_rng(7).random((4, 26))
    z = -70 + ((34 * (T - g(2)) + 80 * q[2]) % 80)
    x = np.sign(q[0] - .5) * (3.0 + 16 * np.abs(q[0] - .5))
    P = np.stack((x, 2 + 22 * q[1], z), 1)
    tabur(m, _peluru_b(), P, eye3, .50)
    for a in P:
        asap_ekor(m, a, a - V(0, 0, 2.2), .22, .5)


pijak2 = pijak


@di_efek
def e_pijak(T, eye):
    d = []
    for k in range(10):
        d += X.pukulan(_PP[k] + V(0, .55, 0), T - _tp[k], .9, X.ES_, None, 14, benih=k, kilat=.25) + X.cincin_suar(_PP[k] + V(0, .4, 0), T - _tp[k], 2.6, X.ES_, .26, .05, V(0, 1, 0))
    return d


# ------------------------------------------------------------ C: peluru dibelah satu per satu, nyamuknya menumpang di atasnya
_tc = [g(4.5), g(5), g(5.5), g(6), g(6.5), g(7), g(7.5)]
_jc = ("kiri", "kanan", "turun", "naik", "kiri", "turun", "kanan")
LAMBAT["belah"] = [(g(4) - .2, 1)] + [q for t in _tc for q in _henti(t, .32, .03, .05)] + [(g(8) + .5, 1)]
_tc = [waktu("belah", t) for t in _tc]
QC = V(0, 18, -48)
_hq = lambda T: QC + V(.5 * sin(2.3 * T), .30 * sin(3.1 * T), -5.0 * (T - g(4)))
_bd = []
for _i, (_t, _j) in enumerate(zip(_tc, _jc)):
    _bd += [(_t - .10, dict(h=tuple(_hq(_t - .10) + V(0, .1, .3)), yaw=pi + (.35 if _j == "kiri" else -.35 if _j == "kanan" else 0), lean=.30)), (_t, dict(h=tuple(_hq(_t)), yaw=pi, lean=.52)), (_t + .05, dict(h=tuple(_hq(_t + .05) - V(0, .1, .2)), yaw=pi + (-.3 if _j == "kiri" else .3 if _j == "kanan" else 0)))]
GBL = Pendekar([(g(4) - .3, dict(h=tuple(_hq(g(4) - .3)), yaw=pi, lean=.5, r=("l", -.22, -1.0, -.55, -.7), l=("l", .20, -.70, .35, .2)))] + _bd + [(_tc[-1] + .8, dict(h=tuple(_hq(_tc[-1] + .8)), yaw=pi))], [(g(4) - .3, dict(TEBASAN["kiri"][0]))] + [k for t, j in zip(_tc, _jc) for k in kunci_tebas(t, j, .15, .03)])
_arahc = [V(.25, .1, 0), V(-.3, .15, 0), V(.1, .35, 0), V(0, -.1, 0), V(-.2, .2, 0), V(.2, 0, 0), V(0, .25, 0)]


def _bola_c(i, T):
    """Letak peluru ke-i: meluncur ke arah Zems, terbelah 2,4 di depannya."""
    return _hq(_tc[i]) + V(0, .75, -2.5) + _arahc[i] + V(0, 0, 30 * (T - _tc[i]))


def belah(m, T):
    seting(m, T)
    armada2(m, T, "belah", range(9))
    zems_p(m, T, GBL, "bl", rasa=dict(mata=.66, marah=.7), daya=DAYA, nod=-.30)
    if HL.merekam():
        return
    for i, t0 in enumerate(_tc):
        t = T - t0
        p = _bola_c(i, T)
        if t < 0:
            if t > -1.6:
                tabur(m, _peluru_b(), p, eye3, .62)
                asap_ekor(m, p - V(0, 0, .3), p - V(0, 0, 3.2), .5, .6)
        elif t < .9:
            j = dict(kiri=0, kanan=0, turun=1, naik=2)[_jc[i]]
            (a, b), n = _peluru_dua(j)
            for w, s in ((a, 1), (b, -1)):
                v = n * s * (1.2 * min(1, t / .05) + 9.0 * t)
                tabur(m, w, _bola_c(i, t0) + V(0, 0, 16 * t) + v - V(0, 4 * t * t, 0), putaran(np.cross(n, V(0, 0, 1)) * s * 2.2 * t)[0], .62)
        bekas(m, _hq(t0) + V(0, .75, -.1), rot(pi), _jc[i], t, 2.7, .28)
    # nyamuk: menumpang di peluru ke-4, lalu pindah ke peluru berikutnya
    def jn(t):
        for i in (2, 3, 4, 5, 6):
            if t < _tc[i] - .03:
                a = _bola_c(i, t) + V(0, .80, 0)
                if i == 2:
                    return lerp(_hq(t) + V(.9 * sin(8 * t), 1.5 + .3 * sin(9 * t), -2.6), a, ease(_tc[1] + .02, _tc[1] + .14, t))
                return lerp(_bola_c(i - 1, _tc[i - 1] - .03) + V(0, .80, 0), a, ease(_tc[i - 1] - .03, _tc[i - 1] + .08, t)) + V(0, 1.1 * denyut(_tc[i - 1] - .03, _tc[i - 1] + .08, t), 0)
        return _hq(t) + V(.6 * sin(8 * t), 2.2, -2.8)
    L_ = lambda_jalur(jn)
    duduk = _tc[1] + .14 < T < _tc[6] - .03 and not any(t - .03 < T < t + .08 for t in _tc[2:6])
    if duduk:
        Ny.nyamuk(m, T, L_(T), rot(.25 * sin(5 * T)), 0.0, .7, Ny.UK, rasa=dict(ngantuk=.5))
    else:
        si_nyamuk(m, T, L_, ke=_hq(T) + V(0, 1, 0), besar=1.6, ekor=.18, tebal=.05, rasa=dict(ngantuk=.4), isi=.7)
    q = np.random.default_rng(17).random((4, 30))
    c = _hq(T)
    P = np.stack((c[0] + np.sign(q[0] - .5) * (4.5 + 18 * np.abs(q[0] - .5)), c[1] - 8 + 18 * q[1], c[2] - 45 + ((30 * T + 60 * q[2]) % 60)), 1)
    tabur(m, _peluru_b(), P, eye3, .6)
    for a in P:
        asap_ekor(m, a - V(0, 0, .4), a - V(0, 0, 2.4), .28, .5)


belah2 = belah3 = belah


@di_efek
def e_belah(T, eye):
    d = []
    for i, t0 in enumerate(_tc):
        d += X.pukulan(_bola_c(i, t0), T - t0, 1.3, X.ES_ if i % 2 else X.API_, None, 26, benih=30 + i, kilat=.25, laju=1.4)
    return d


# ------------------------------------------------------------ D: peluru berhenti di udara, satu putaran membelah semuanya
DK_ = g(9)
LAMBAT["pusar"] = [(g(8) - .2, 1), (g(8.1), 1), (g(8.25), .10), (g(8.72), .10), (g(8.82), 1), *_henti(DK_, .22, .06, .06), (g(10) + .5, 1)]
DK_ = waktu("pusar", DK_)
PD_ = V(0, 24, -66)
_rd = np.random.default_rng(23).random((6, 46))
_ad, _jd, _yd = 2 * pi * _rd[0], 3.6 + 7.5 * _rd[1] ** .8, -1.6 + 3.4 * _rd[2]
_BD = np.stack((_jd * np.sin(_ad), _yd + .8, _jd * np.cos(_ad)), 1)
GPR = Pendekar([(DK_ - .6, dict(h=tuple(PD_ + V(0, -1.2, 1.5)), yaw=pi, lean=.35, r=("l", -.24, -.95, -.45, -.6), l=("l", .22, -.66, .42, .25))), (DK_ - .12, dict(h=tuple(PD_ + V(0, -.05, 0)), yaw=pi + .6, lean=.10)), (DK_, dict(h=tuple(PD_), yaw=pi - 1.6, lean=.14)), (DK_ + .12, dict(h=tuple(PD_ + V(0, .1, 0)), yaw=pi - 5.4)), (DK_ + .26, dict(h=tuple(PD_ + V(0, .05, 0)), yaw=pi - 4 * pi + 1.0)), (DK_ + .42, dict(h=tuple(PD_), yaw=-3 * pi)), (DK_ + 1.5, dict(h=tuple(PD_ + V(0, .2, -1)), yaw=-3 * pi))],
               [(DK_ - .6, dict(TEBASAN["kiri"][0])), (DK_ - .10, dict(ka=(-1.0, 1.95, .25), D=(-1, .05, .15))), (DK_ + .40, dict(ka=(-1.0, 1.95, .35), D=(-1, .05, .25))), (DK_ + 1, dict(TEBASAN["kanan"][2]))])
NPR = Jalur((DK_ - .6, *(PD_ + V(1.6, .6, -2.5))), (DK_ - .3, *(PD_ + V(-.6, 1.2, -2.7))), (DK_ - .04, *(PD_ + V(.2, .8, -2.6))), (DK_ + .05, *(PD_ + V(.2, 2.1, -2.5))), (DK_ + .3, *(PD_ + V(.9, 2.8, -2.2))), (DK_ + .8, *(PD_ + V(-.4, 3.8, -3))), dengung=.03)


def pusar(m, T):
    seting(m, T)
    armada2(m, T, "pusar", range(9))
    zems_p(m, T, GPR, "pr", rasa=dict(mata=.64, marah=.75), daya=DAYA)
    si_nyamuk(m, T, NPR, ke=PD_ + V(0, .9, 0), besar=1.45, ekor=.25, tebal=.05, rasa=dict(ngantuk=.45), isi=.7)
    if HL.merekam():
        return
    t = T - DK_
    gelang(m, PD_ + V(0, .6, 0), 2.3 + 46 * max(0, t), 1.0 + 3 * max(0, t), float(1 - ease(.30, .50, t)) * (t > 0))
    gelang(m, PD_ + V(0, .6, 0), 2.6 * min(1, max(0, t) / .05), .9, float(1 - ease(.18, .32, t)) * (t > 0))
    masuk = np.minimum(0, T - (DK_ - .30))                                     # sebelumnya peluru mengerumun ke arahnya
    for i, p in enumerate(_BD):
        q = PD_ + p * (1 - 2.6 * masuk * (1 if True else 0))
        u = t - (_jd[i] - 2.3) / 46
        if np.linalg.norm(q - m.eye) < 3.2:
            continue
        if u < 0:
            tabur(m, _peluru_b(), q, eye3, .62)
            if masuk < 0:
                a = p / np.linalg.norm(p)
                asap_ekor(m, q + .4 * a, q + 2.0 * a, .3, .5)
        elif u < 1.1:
            (a, b), n = _peluru_dua(0)
            for w, s in ((a, 1), (b, -1)):
                v = V(0, s * (.45 * min(1, u / .04) + 2.6 * u) - 7.0 * u * u, 0) + p * V(1, 0, 1) / _jd[i] * 3.5 * u
                tabur(m, w, q + v, putaran(V(cos(3 * i), 0, sin(3 * i)) * s * 2.4 * u)[0], .62)


pusar2 = pusar


@di_efek
def e_pusar(T, eye):
    t = T - DK_
    d = X.cincin_suar(PD_ + V(0, .6, 0), t, 16, X.ES_, .5, .05) + X.pukulan(PD_ + V(0, .6, 0), t, 1.5, X.ES_, None, 30, benih=3, kilat=.3, laju=1.8)
    for i in range(0, 46, 5):
        d += X.pukulan(PD_ + _BD[i], t - (_jd[i] - 2.3) / 46, .8, X.ES_, None, 10, benih=i, kilat=.25)
    return d


# ------------------------------------------------------------ E: menembus layar; lubangnya berbentuk Zems
EN, EZ = g(10.3), g(11)
LAMBAT["lubang"] = [(g(10) - .2, 1), *_henti(EZ, .35, .05, .05), (g(12) + .5, 1)]
EN, EZ = waktu("lubang", EN), waktu("lubang", EZ)
OL = V(-3, 27, -86)                                                            # pusat layar; kamera di sisi -z


def _siluet(a):
    """Jari-jari lubang berbentuk Zems (rambut runcing, lengan, kaki, pedang) menurut sudut dari dada."""
    k = np.deg2rad([0, 8, 14, 20, 27, 34, 41, 49, 57, 66, 78, 92, 104, 116, 132, 146, 156, 163, 170, 176, 180])
    ki = np.array([2.02, 1.72, 2.05, 1.66, 1.98, 1.50, 1.72, 1.18, .74, .62, .60, .62, .66, .70, .72, 1.05, 1.75, 2.05, 1.95, 1.20, .95])
    kr = np.array([2.02, 1.72, 2.05, 1.66, 1.98, 1.50, 1.72, 1.18, .74, .66, 1.15, 2.85, 2.95, 1.25, .76, 1.05, 1.75, 2.05, 1.95, 1.20, .95])      # sisi pedang
    a = (a + pi) % (2 * pi) - pi
    return np.where(a >= 0, np.interp(a, k, kr), np.interp(-a, k, ki))


def layar_lubang(m, o, t, tn, L=5.6, H=5.2):
    """Layar dengan lubang; t = detik sejak Zems menembusnya, tn = sejak nyamuk."""
    n = 181
    a = np.linspace(-pi, pi, n)
    c, s_ = np.cos(a), np.sin(a)
    luar = np.minimum(L / np.maximum(1e-6, np.abs(s_)), H / np.maximum(1e-6, np.abs(c)))
    dalam_ = _siluet(a) if t > 0 else np.full(n, .0)
    w = np.linspace(0, 1, 7)[:, None]
    r_ = dalam_ + (luar - dalam_) * w
    x, y = r_ * s_, r_ * c
    gb = .9 * (1 - (x / L) ** 2) * (1 - .6 * (y / H) ** 2) + .25 * np.exp(-max(t, 0) * 4) * np.sin(9 * np.hypot(x, y) - 26 * max(t, 0)) * (t > 0) * (1 - np.clip(np.abs(y) / H, 0, 1) ** 4) * (1 - np.clip(np.abs(x) / L, 0, 1) ** 4)
    for k, d in ((1, 0), (-1, .04)):
        q = np.stack((x, y, gb + d), 2)[:, ::k] + o
        N_ = np.broadcast_to(V(0, 0, -k), q.shape)
        uv = np.stack((-x / L, y / H * 1.15, 0 * x), 2)[:, ::k]
        m.add(q, LAYAR_, 0, N_, uv, False)
    if t > 0:
        p = np.stack((r_[0] * s_, r_[0] * c, .9 + 0 * c), 1) + o
        for u, v in zip(p, p[1:]):
            m.rod(u, v, .055, 3, 0, 5)
    for y_ in (-H, H):
        m.rod(o + V(-L - .7, y_, .2), o + V(L + .7, y_, .2), .24, PAPAN, KAYU_T, 9)
        m.rod(o + V(-L - .7, y_, .2), o + V(L + .7, y_, .2), .31, 3, 0, 9)
    if tn > 0:                                                                 # lubang bekas nyamuk: cuma sebesar jarum
        c_ = o + V(2.7, 2.2, .52)
        for dx, dy, rx, ry, mr in ((0, 0, .045, .045, 0),):
            a_ = np.linspace(0, 2 * pi, 15)[None]
            k_ = np.array([0.01, 1])[:, None]
            X_, Y_ = k_ * rx * np.cos(a_), k_ * ry * np.sin(a_)
            q = np.stack((dx + X_ * cos(mr) - Y_ * sin(mr), dy + X_ * sin(mr) + Y_ * cos(mr), 0 * X_ - .03), 2) + c_
            for g1 in (1, -1):
                m.add(q[:, ::g1], HITAM, 0, np.broadcast_to(V(0, 0, -1), q.shape), q, False)


GLB = Pendekar([(EZ - .5, dict(h=tuple(OL + V(0, -.35, 16)), yaw=pi, lean=.15, r=("l", -.30, -1.15, .05, .1), l=("l", .30, -1.15, -.05, .1))), (EZ, dict(h=tuple(OL + V(0, -.35, .6)))), (EZ + .16, dict(h=tuple(OL + V(.9, .2, -4.5)), lean=.35)), (EZ + .32, dict(h=tuple(OL + V(3.2, 2.2, -10)), lean=.7)), (EZ + 1, dict(h=tuple(OL + V(9, 8, -30))))],
               [(EZ - .5, dict(ka=(-.98, 1.85, .30), D=(-1, .0, .10))), (EZ + .1, dict(ka=(-.98, 1.85, .30), D=(-1, .0, .10))), (EZ + .3, dict(ka=(-.9, 1.7, .0), D=(-.7, -.2, -.5))), (EZ + 1, dict(ka=(-.9, 1.7, .0), D=(-.7, -.2, -.5)))])
NLB = Jalur((EN - .4, *(OL + V(1.5, 1.5, 10))), (EN, *(OL + V(2.7, 2.2, .6))), (EN + .12, *(OL + V(2.0, 2.0, -3.0))), (EN + .25, *(OL + V(-.3, 1.3, -4.2))), (EZ + .05, *(OL + V(.4, .6, -5.0))), (EZ + .22, *(OL + V(3.0, 2.6, -9))), (EZ + .8, *(OL + V(9, 9, -28))), dengung=.03)


def lubang(m, T):
    seting(m, T)
    armada2(m, T, "lubang", (0, 1, 3, 4, 5))
    zems_p(m, T, GLB, "lb", rasa=dict(mata=.64, marah=.7), daya=DAYA)
    si_nyamuk(m, T, NLB, besar=1.5, ekor=.25, tebal=.05, rasa=dict(ngantuk=.45), isi=.7)
    if HL.merekam():
        return
    layar_lubang(m, OL, T - EZ, T - EN)
    for x in (-3, 3):
        m.rod(OL + V(x, 5.2, .2), OL + V(x * .2, 9.5, .6), .05, CAT, TALI_, 5)
    m.rod(OL + V(0, -14, .7), OL + V(0, 11, .7), .36, PAPAN, KAYU_L, 11) if T < EZ - 9 else None


lubang2 = lubang


@di_efek
def e_lubang(T, eye):
    return X.pukulan(OL + V(0, 0, -.2), T - EZ, 2.4, X.ES_, None, 34, benih=5, kilat=.25, laju=1.4) + X.pukulan(OL + V(2.7, 2.2, .3), T - EN, .5, X.API_, None, 10, benih=6, kilat=.3)


# ------------------------------------------------------------ F: lewat di antara barisan; semuanya berputar seperti gasing
FL = g(12.5)
LAMBAT["gasing"] = [(g(12) - .2, 1), (g(14) + .5, 1)]
_hf = lambda T: K5 + V(.9, 2.3, 1.6 + 46 * (T - FL))
GGS = Pendekar([(t, dict(h=tuple(_hf(t)), yaw=0.0, lean=1.0, r=("l", -.2, -1.05, -.6, -.9), l=("l", .2, -.8, .2, .1))) for t in np.linspace(FL - .5, FL + .9, 8)], [(FL - .5, dict(ka=(-.95, 1.7, -.1), D=(-.5, -.2, -.8))), (FL + .9, dict(ka=(-.95, 1.7, -.1), D=(-.5, -.2, -.8)))])


def _putar_gasing(t, n=5.0, lama=1.0):
    return 2 * pi * n * (1 - (1 - float(np.clip(t / lama, 0, 1))) ** 2.2) if t > 0 else 0.0


def gasing(m, T):
    seting(m, T)
    armada2(m, T, "gasing", (0, 3, 5, 6, 7, 8), awan_=AWAN5)
    t = T - FL
    a = _putar_gasing(t, 4, .78)
    px = ease(.66, .80, t)
    brask(m, T, PS5 + V(-.6, 0, 0), a, "gs", topi=0.0, mentah=True, ka=tuple(lerp(V(-1.05, 2.0, .45), V(-.95, 2.5, .3), ease(0, .1, t) * (1 - px))), ki=tuple(lerp(V(.85, 1.75, .35), V(.95, 2.5, .3), ease(0, .1, t) * (1 - px))), jari=("kertas", "kertas"), lean=.03, bank=.10 * sin(13 * t) * px + .05 * sin(11 * t) * (t > 0), rasa=dict(mata=1.3, sedih=.5 * (t > 0), buka=.35 * (t > 0), marah=.5 * (t <= 0), senyum=-.2, lirik=(.5 * sin(16 * t) * (t > 0), .3 * cos(16 * t) * (t > 0))))
    zems_p(m, T, GGS, "gz", rasa=dict(mata=.64, marah=.7), daya=DAYA, nod=-.4)
    if HL.merekam():
        return
    si_nyamuk(m, T, lambda_jalur(lambda s: _hf(s + .12) + V(.5 * sin(15 * s), .9, 0)), besar=1.5, ekor=.16, tebal=.06, isi=.7)
    ekor(m, lambda s: _hf(s) + V(0, .1, -.6), T, .14, .14)
    for i, p in enumerate(BS5):
        s = t + .04 + .01 * i
        Ar.pasukan(m, K5 + p + V(0, 0, 0), _putar_gasing(s, 4 + i % 2, .70 + .04 * i) * (-1) ** i, "kaget", topi=0, T=T)
        q = s - .0
        if 0 < q < 1.0 and False:
            pass


gasing2 = gasing


@di_efek
def e_gasing(T, eye):
    t = T - FL
    d = X.garis_laju(K5 + V(.9, 2.6, -14), K5 + V(.9, 2.6, 16), t + .22, X.ES_, 1.6, 40, .4, 2)
    for p, r_ in ((PS5 + V(-.6, .1, 0), 2.2), (K5 + V(-2.3, .1, -2), 1.6), (K5 + V(2.3, .1, -2), 1.6)):
        d += X.dinding_kejut(p, t, X.ES_, r_, .8, .5)
    return d


# ------------------------------------------------------------ G: melesat ke atas menembus awan
LAMBAT["naik_"] = [(g(14) - .2, 1), (g(16) + .5, 1)]
_hn = lambda T: V(2.0 * sin(1.7 * (T - g(14))), 24 + 92 * (T - g(14)) ** 1.15 if T > g(14) else 24 + 30 * (T - g(14)), -100 - 6 * (T - g(14)))
GNK = Pendekar([(t, dict(h=tuple(_hn(t)), yaw=pi + 3.2 * (t - g(14)), lean=.18, bank=.12 * sin(6 * t), r=("l", -.20, -1.20, -.25, -.9), l=("l", .20, -.80, .25, -.2))) for t in np.linspace(g(14) - .3, g(16) + .4, 12)], [(g(14) - .3, dict(ka=(-.95, 1.55, -.10), D=(-.30, -.85, -.35))), (g(16) + .4, dict(ka=(-.95, 1.55, -.10), D=(-.30, -.85, -.35)))])
YAW_ = 66.0                                                                    # tinggi lapisan awan


def naik_(m, T):
    seting(m, T)
    if T < g(15.2):
        armada2(m, T, "naik_", range(10), awan_=())
    zems_p(m, T, GNK, "nk", rasa=dict(mata=.66, marah=.7, lirik=(0, .4)), daya=DAYA, nod=-.45, angin=1)
    if HL.merekam():
        return
    si_nyamuk(m, T, lambda_jalur(lambda s: _hn(s) + V(.9 * sin(9 * s), 3.0 + .4 * sin(7 * s), .8 * cos(9 * s))), besar=1.6, ekor=.20, tebal=.06, rasa=dict(ngantuk=.4), isi=.7)
    ekor(m, lambda s: _hn(s) - V(0, 1.2, 0), T, .30, .16)
    c = _hn(g(15.1))
    u = max(0, T - g(15.1))
    a = np.linspace(0, 2 * pi, 11)[:-1]
    for r_, n_, sk in ((7, 10, 4.2), (14, 10, 6.5), (23, 10, 9)):
        q = np.stack((c[0] + (r_ + 9 * (1 - exp(-4 * u)) * 7 / r_) * np.sin(a + r_), np.full(10, YAW_ - 1.5 - .1 * r_) + 2.0 * denyut(0, .5, u), c[2] + (r_ + 9 * (1 - exp(-4 * u)) * 7 / r_) * np.cos(a + r_)), 1)
        awan(m, q, np.full(10, sk), a)
    if u < .12:
        awan(m, np.array([[c[0], YAW_ - 1.5, c[2]]]), np.array([4.6 * (1 - u / .12)]), 0)


naik_2 = naik_


@di_efek
def e_naik_(T, eye):
    c = _hn(g(15.1))
    return X.cincin_suar(V(c[0], YAW_, c[2]), T - g(15.1), 15, X.ES_, .5, .04, V(0, 1, 0)) + X.garis_laju(_hn(T) - V(0, 12, 0), _hn(T) + V(0, 8, 0), .12 + .1 * ((3 * T) % 1), X.ES_, 3.0, 30, .3, int(6 * T) % 9)


# ------------------------------------------------------------ H: empat kali berpapasan di atas awan
_th = [g(17), g(18), g(19), g(20)]
LAMBAT["papas"] = [(g(16) - .2, 1)] + [q for t in _th[:3] for q in _peluru(t, .22, .09, .02, .05)] + [(g(20) + .5, 1)]
TH4 = [waktu("papas", t) for t in _th]
H0 = V(0, 86, -110)
_CH = [H0 + V(*q) for q in ((0, 0, 0), (3, 4, -3), (-2, 8, -5), (0, 12, -8))]
_DH = [unit(V(*q)) for q in ((1, .25, 0), (-.9, .35, .15), (.8, .5, -.2), (-.3, 1, 0))]


def _khg(s_, jauh, lepas):
    """Kunci lintasan: melesat lewat titik temu, memutar jauh, kembali."""
    k = []
    for i, (t, c, d) in enumerate(zip(TH4, _CH, _DH)):
        k += [(t - .085, c - d * jauh * s_ * .55 + lepas), (t, c + lepas), (t + .085, c + d * jauh * s_ * .55 + lepas)]
        if i < 3:
            m_ = .5 * (c + _CH[i + 1]) + d * jauh * s_ * .9 + V(0, .6, 2.0 * (-1) ** i)
            k.append((.5 * (t + TH4[i + 1]), m_ + lepas))
    return [(TH4[0] - .46, _CH[0] + V(-5.6, -4.2, 1.5) + lepas), (TH4[0] - .22, _CH[0] + V(-5.4, -.6, .5) + lepas)] + k


_kz = _khg(1, 7.0, V(0, 0, 0))
_yh = [pi / 2 if d[0] > 0 else -pi / 2 for d in _DH]
_jh = ("kiri", "naik", "kanan", "turun")
GPP = Pendekar([(t, dict(h=tuple(p), r=("l", -.22, -1.0, -.60, -.8), l=("l", .20, -.72, .35, .2), lean=.75, yaw=_yh[0])) for t, p in _kz[:2]] + [(t + .0005 * i, dict(h=tuple(p), yaw=_yh[min(3, i // 4)], lean=(.55, .35, .55, .9)[i % 4] if i % 4 < 4 else .6)) for i, (t, p) in enumerate(_kz[2:])], [(TH4[0] - .46, dict(TEBASAN["kiri"][0]))] + [k for t, j in zip(TH4, _jh) for k in kunci_tebas(t, j, .16, .06)])
_kn_ = [(t, _CH[i] + unit(np.cross(_DH[i], V(0, 0, 1))) * (.15 if k == 0 else .95 if k == 1 else .6) + V(0, .95, 0) + _DH[i] * (1.9 - .0 * k) + V(0, 0, .15)) for i, t0 in enumerate(TH4[:3]) for k, t in enumerate((t0 - .05, t0 + .01, t0 + .07))]
NPP = Jalur((TH4[0] - .46, *(H0 + V(-4.2, -1.8, 1.8))), (TH4[0] - .25, *(H0 + V(-3.4, 2.4, .8))), *[(t, *p) for t, p in _kn_], (TH4[3] - .1, *(_CH[3] + V(.5, .5, .5))), (TH4[3] + .3, *(_CH[3] + V(-1, 4, 0))), dengung=.03)


def awan_lewat(m, pusat, T, v, n=9, benih=1, jarak=(16, 46), tinggi_=16, s=(2.6, 5.2), panjang_=110):
    """Gumpalan awan yang melesat lewat di belakang tokoh."""
    if HL.merekam():
        return
    q = np.random.default_rng(benih).random((5, n))
    v = np.asarray(v, float)
    d = unit(v)
    sisi = unit(np.cross(d, V(0, 1, 0)))
    x = (q[0] * panjang_ + np.linalg.norm(v) * T) % panjang_ - panjang_ / 2
    p = np.asarray(pusat, float) + x[:, None] * d - (jarak[0] + (jarak[1] - jarak[0]) * q[1])[:, None] * sisi + (tinggi_ * (q[2] - .5))[:, None] * V(0, 1, 0)
    awan(m, p, s[0] + (s[1] - s[0]) * q[3], 6.28 * q[4])


def papas(m, T):
    seting(m, T)
    zems_p(m, T, GPP, "pp", rasa=dict(mata=.64, marah=.75), daya=DAYA, nod=-.15)
    si_nyamuk(m, T, NPP, besar=1.6, ekor=.34, tebal=.07, rasa=dict(ngantuk=.4), isi=.7)
    if HL.merekam():
        return
    ekor(m, lambda t: GPP(t)[0] + V(0, .3, 0), T, .30, .13)
    awan_lantai(m, H0 - V(0, 18, 0), T)
    i_ = int(np.clip(np.searchsorted(TH4, T - .25), 0, 3))
    sg = 1 if _DH[i_][0] > 0 else -1
    awan_lewat(m, _CH[i_] + V(0, 2, 0), TV[0], V(-75.0 * sg, -8, 0), 13, 3 + i_, (11, 34) if m.shot not in ("papas3", "papas5") else (-34, -11), 20, (2.2, 4.6), 90)
    for i, t0 in enumerate(TH4):
        h, R, *_ = GPP(t0)
        bekas(m, h + V(0, .6, 0), rot(_yh[i]), _jh[i], T - t0, 2.9, .30)


papas2 = papas3 = papas4 = papas5 = papas6 = papas7 = papas


def awan_lantai(m, c, T, n=34, luas=95, benih=5):
    """Hamparan awan di bawah."""
    q = np.random.default_rng(benih).random((4, n))
    a, r_ = 2 * pi * q[0], luas * (.12 + .88 * q[1] ** .6)
    p = np.stack((c[0] + r_ * np.sin(a), c[1] - 3 + 4 * q[2], c[2] + r_ * np.cos(a) * 1.0), 1)
    awan(m, p, 9 + 9 * q[3], a)


@di_efek
def e_papas(T, eye):
    d = []
    for i, t0 in enumerate(TH4):
        c = _CH[i] + _DH[i] * 1.9 + V(0, .9, 0)
        d += X.pukulan(c, T - t0, 1.8, X.ES_ if i % 2 else X.API_, None, 30, benih=50 + i, kilat=.3, laju=1.7) + X.cincin_suar(c, T - t0, 7.5, X.ES_, .32, .05)
    return d


# ------------------------------------------------------------ I: bayangan hitam di depan bulan, lalu ayunan yang membelahnya
T_AYUN = g(25.5)
LAMBAT["luna"] = [(g(20) - .2, 1), (g(20.1), 1), (g(20.35), .09), (g(23.6), .09), (g(23.9), .8), (g(24.1), 1), *_peluru(T_AYUN, .15, .16), (g(28) + .5, 1)]
LA, LB, LH = waktu("luna", g(22)), waktu("luna", T_AYUN), waktu("luna", T_BULAN)
L0_ = V(0, 104, -130)                                                          # tempat melayang di depan bulan
GLN = Pendekar([(LA - .5, dict(h=tuple(L0_ + V(-5.5, -3.0, 0)), yaw=pi / 2, lean=.65, r=("l", -.22, -1.0, -.60, -.8), l=("l", .20, -.70, .38, .2))), (LA, dict(h=tuple(L0_ + V(-1.15, 0, 0)), yaw=pi / 2 + .05, lean=.42, r=("l", -.24, -.95, -.66, -.9), l=("l", .22, -.60, .50, .2))), (LA + .20, dict(h=tuple(L0_ + V(.6, .6, .3)), yaw=pi / 2 + .5, lean=.3)),
                (LB - .42, dict(h=tuple(L0_ + V(.3, 1.2, 1.5)), yaw=pi + .25, lean=-.10)), (LB - .10, dict(h=tuple(L0_ + V(.2, 1.5, 1.6)), yaw=pi + .35, lean=-.18)), (LB, dict(h=tuple(L0_ + V(0, 1.2, .9)), yaw=pi - .1, lean=.38, r=("l", -.28, -.95, -.55, -.7), l=("l", .24, -.62, .48, .3))), (LB + .06, dict(h=tuple(L0_ + V(0, 1.1, .7)), yaw=pi - .35, lean=.45)), (LB + .6, dict(h=tuple(L0_ + V(0, .7, .6)), yaw=pi - .15, lean=.15)), (LB + 3, dict(h=tuple(L0_ + V(0, -1, .6)), yaw=pi)) ],
               [(LA - .5, dict(ka=(-.95, 1.75, .0), D=(-.55, .1, -.7))), (LA - .05, dict(ka=(-.60, 2.55, .40), D=(-.30, .90, .20))), (LA + .15, dict(ka=(-.35, 2.2, .95), D=(.0, .35, 1))), (LB - .42, dict(ka=(-.95, 2.2, -.05), D=(-.75, .5, -.45))), (LB - .09, dict(ka=(-.98, 2.45, -.10), D=(-.62, .72, -.35))), (LB, dict(ka=(-.28, 2.02, 1.0), D=(-.05, .05, 1))), (LB + .05, dict(ka=(.34, 1.55, .80), D=(.85, -.45, .30))), (LB + 3, dict(ka=(.30, 1.50, .78), D=(.80, -.50, .35)))])
_LN = L0_ + V(0, 2.1, -2.6)
NLN = Jalur((LA - .5, *(L0_ + V(4.5, 3.2, 0))), (LA - .05, *(L0_ + V(1.55, 1.15, 0))), (LA + .05, *(L0_ + V(1.25, 1.2, 0))), (LA + .22, *(L0_ + V(-.9, 2.6, -1))), (LB - .40, *(_LN + V(.3, .6, 0))), (LB - .12, *_LN), (LB - .02, *(_LN + V(.02, .0, 0))), (LB + .03, *(_LN + V(.95, .1, .1))), (LB + .12, *(_LN + V(1.15, .2, .1))), (LB + .6, *(_LN + V(.9, .5, .2))), (LB + 3, *(_LN + V(.5, .8, .4))), dengung=.02)
_DB = ARAH_BULAN
_AB0 = L0_ + V(0, 1.9, -1.0)


def luna(m, T):
    t = T - LH
    seting(m, T, bulan_=.0 if t < 0 else lerp(0, .46, 1 - exp(-6.5 * t)))
    zems_p(m, T, GLN, "ln", rasa=dict(mata=.64, marah=.75), daya=DAYA)
    si_nyamuk(m, T, NLN, ke=L0_ + V(0, 2, 2), besar=1.5, ekor=.30, tebal=.045, rasa=dict(ngantuk=.45), isi=.7)
    if HL.merekam():
        return
    awan_lantai(m, L0_ - V(0, 30, 0), T, benih=8)
    if m.shot in ("luna2", "luna3", "luna4", "luna7", "luna8"):
        awan_lewat(m, L0_ + V(0, 1, 0), TV[0], V(-60.0, 3, 0), 13, 12, (-30, -10) if m.shot == "luna3" else (10, 30), 17, (2.0, 4.2), 90)
    if m.shot == "luna5":                                                      # awan di sepanjang jalan ke bulan
        q_ = np.random.default_rng(31).random((4, 44))
        an = 2 * pi * q_[0]
        awan(m, L0_ + V(0, 7, 0) + np.stack((np.sin(an) * (6.5 + 9 * q_[1]), np.cos(an) * (6.0 + 9 * q_[1]), -40 - 150 * q_[2]), 1), 2.4 + 3.2 * q_[3], an)
    bekas(m, L0_ + V(0, 1.75, .6), rot(pi), "turun", T - LB, 2.9, .30, 2.2) if False else bekas(m, L0_ + V(0, 1.75, .6), rot(pi), "kiri", T - LB, 2.9, .30)
    u = (T - LB - .04) / (LH - LB - .04)                                       # sabit raksasa terbang ke bulan
    if 0 < u < 1:
        n = np.cross(N_BULAN, _DB)
        gelombang_tebas(m, _AB0, _AB0 + _DB * 560, T - LB - .04, LH - LB - .04, kerangka_arah(_DB, N_BULAN), 2.7, 105)


luna2 = luna3 = luna4 = luna5 = luna6 = luna


@di_efek
def e_luna(T, eye):
    c = np.asarray(eye, float) + 560 * ARAH_BULAN
    return X.pukulan(L0_ + V(.0, 1.7, -2.2), T - LB, 1.6, X.ES_, None, 34, benih=61, kilat=.3, laju=1.6) + X.cincin_suar(L0_ + V(0, 1.7, -2.0), T - LB, 9, X.ES_, .35, .05) + X.pukulan(c, T - LH, 42, X.ES_, None, 30, benih=62, kilat=.15) + X.cincin_suar(c, T - LH, 190, X.ES_, .55, .035)


_ck = lambda c, x, y, z: tuple(np.asarray(c, float) + V(x, y, z))
_ln = lambda x, y, z: tuple(L0_ + V(x, y, z))
_hp4 = lambda T: GPP(T)[0]
_kb = lambda j, x, y, z: tuple(_hq(g(j)) + V(x, y, z))
BIDIKAN_BULAN = [
    bidik("hujan", gb([(g(0), (-2.1, 2.9, 4.9), (2.6, 5.0, -30), 58, -6), (g(.5), (-1.9, 2.8, 4.5), (2.4, 4.4, -30), 56, 0), (g(1.02), (-1.6, 2.7, 4.1), (2.0, 3.8, -30), 60, 5)]), "siang", tuple(BK), 20, .05),
    bidik("hujan2", gb([(g(1), (1.6, 1.8, -5.0), (.0, 2.72, 0), 56, 7), (g(1.5), (.7, 1.95, -4.7), (.0, 2.78, 0), 53, 0), (g(2.02), (-.2, 2.1, -4.3), (.0, 2.84, 0), 52, -5)]), "siang_", tuple(BK), 18, .05),
    bidik("pijak", ikut("pijak", lambda T: _hp(T)[0], (g(2), (5.6, .2, -2.8), (0, .2, -.9), 60, -9), (g(2.6), (5.2, -.6, -3.6), (0, .3, -.9), 57, 0), (g(3.02), (4.2, -1.2, -4.4), (0, .3, -.8), 60, 8)), "siang_", tuple(_PP[4]), 40, .05),
    bidik("pijak2", ikut("pijak", lambda T: _hp(T)[0], (g(3), (-2.2, 2.6, 4.9), (.3, .9, -3.0), 62, 8), (g(3.5), (-1.0, 3.0, 4.6), (.1, .9, -3.0), 60, 0), (g(4.02), (.9, 2.6, 4.9), (0, .8, -3.0), 64, -8)), "siang", tuple(_PP[7]), 40, .05),
    bidik("belah", ikut("belah", _hq, (g(4), (3.9, .2, -4.4), (-.3, .8, -1.1), 58, 9), (g(4.9), (2.6, .0, -5.4), (-.1, .9, -1.2), 54, 0), (g(5.72), (.3, .2, -6.3), (.0, .9, -1.0), 54, -7)), "siang_", tuple(QC), 30, .05),
    bidik("belah2", ikut("belah", _hq, (g(5.70), (-1.5, 2.3, 4.0), (.1, 1.1, -5), 54, -8), (g(6.3), (-1.3, 2.1, 3.6), (.1, 1.1, -5), 52, 0), (g(6.82), (-.9, 2.1, 3.4), (.0, 1.1, -5), 54, 5)), "siang", tuple(QC - V(0, 0, 6)), 30, .05),
    bidik("belah3", ikut("belah", _hq, (g(6.80), (-5.2, .8, -2.2), (0, .8, -1.5), 56, 8), (g(7.4), (-4.8, .4, -3.4), (0, .8, -1.5), 54, 0), (g(8.02), (-4.2, .0, -4.2), (0, .9, -1.2), 56, -8)), "samping_", tuple(QC - V(0, 0, 8)), 30, .05),
    bidik("pusar", gbp(PD_, busur((g(8), (0, 0, 0), 150, 7.4, 2.2, (0, .7, 0), 58, 8), (g(8.5), (0, 0, 0), 190, 7.0, 2.6, (0, .6, 0), 56, 0), (g(8.78), (0, 0, 0), 212, 6.4, 2.2, (0, .6, 0), 54, -4))), "siang_", tuple(PD_), 24, .05),
    bidik("pusar2", gbp(PD_, busur((g(8.76), (0, 0, 0), 20, 10.5, 7.0, (0, .6, 0), 52, 0), (g(9), (0, 0, 0), 12, 10.2, 7.2, (0, .6, 0), 52, 2), (g(9.15), (0, 0, 0), 2, 12.5, 7.8, (0, .4, 0), 60, -6), (g(10.02), (0, 0, 0), -24, 13.5, 7.6, (0, .6, 0), 58, -3))), "siang", tuple(PD_), 30, .05),
    bidik("lubang", [(g(10), _ck(OL, 2.6, .2, -10.5), _ck(OL, .5, .5, 0), 62, 7), (g(10.6), _ck(OL, 1.6, .3, -10.0), _ck(OL, .5, .5, 0), 58, 1), (g(10.98), _ck(OL, .9, .2, -9.8), _ck(OL, .2, .2, 0), 56, -1), (g(11.12), _ck(OL, .6, -.2, -10.8), _ck(OL, .2, .2, 0), 62, -5), (g(11.4), _ck(OL, .4, .0, -10.2), _ck(OL, .2, .2, 0), 58, -3), (g(12.02), _ck(OL, .1, .2, -8.6), _ck(OL, .2, .1, 0), 54, 0)], "siang_", tuple(OL), 22, .05),
    bidik("gasing", [(g(12), _k5(-3.6, 1.6, 8.4), _k5(-.6, 3.0, .6), 56, -8), (g(12.5), _k5(-3.1, 1.6, 7.7), _k5(-.6, 2.9, .6), 54, -1), (g(12.68), _k5(-2.9, 1.3, 8.4), _k5(-.6, 2.9, .6), 62, 6), (g(13.3), _k5(-2.2, 1.9, 7.2), _k5(-.8, 2.9, .6), 56, 2), (g(14.02), _k5(-1.6, 2.5, 6.0), _k5(-1.0, 3.1, 1.0), 52, -2)], "siang", tuple(K5), 18, .06),
    bidik("naik_", ikut("naik_", _hn, (g(14), (2.6, 5.4, -3.4), (0, .6, 0), 62, -12), (g(14.5), (1.0, 6.0, -3.6), (0, .7, 0), 60, 2), (g(15.0), (-1.6, 5.6, -3.4), (0, .7, 0), 62, 14)), "siang_", tuple(_hn(g(14.6))), 60, .05),
    bidik("naik_2", [(g(14.98), _ck(V(0, YAW_, -110), 7, 8.5, 27), _ck(V(0, YAW_, -110), 1, 2.0, 0), 56, 6), (g(15.2), _ck(V(0, YAW_, -110), 6.6, 8.5, 26), _ck(V(0, YAW_, -110), 1, 7.0, 0), 58, 0), (g(15.6), _ck(V(0, YAW_, -110), 6.0, 8.6, 25), _ck(V(0, YAW_, -110), 1, 20, 0), 60, -4), (g(16.02), _ck(V(0, YAW_, -110), 5.6, 9.0, 24), _ck(V(0, YAW_, -110), 1, 32, 0), 62, -6)], "siang", (0, YAW_, -106), 60, .05),
    bidik("papas", [(g(16), _ck(H0, -7.0, -3.6, 5.6), _ck(H0, -4.8, -.8, 0), 62, 12), (g(16.5), _ck(H0, -4.0, -1.6, 6.0), _ck(H0, -4.0, .4, 0), 60, 4), (g(16.92), _ck(H0, -.3, -1.2, 6.4), _ck(H0, .5, .9, 0), 52, 0), (g(17.06), _ck(H0, .9, -1.3, 5.4), _ck(H0, 1.1, .9, 0), 58, -9), (g(17.24), _ck(H0, 1.4, -1.1, 5.8), _ck(H0, 1.5, 1.0, 0), 56, -7)], "siang", tuple(H0), 26, .05),
    bidik("papas5", ikut("papas", _hp4, (g(17.22), (-3.4, 1.8, 2.2), (1.6, .8, 0), 62, 9), (g(17.5), (-2.9, 1.3, -2.6), (1.4, .9, 0), 60, 0), (g(17.74), (1.6, 1.5, -4.2), (.2, .9, 0), 60, -11)), "siang_", tuple(H0), 30, .05),
    bidik("papas2", [(g(17.72), _ck(_CH[1], -6.2, 1.8, 5.4), _ck(_CH[1], .4, .9, 0), 58, -8), (g(17.94), _ck(_CH[1], -4.6, 1.2, 4.6), _ck(_CH[1], -.9, 1.0, 0), 52, 0), (g(18.08), _ck(_CH[1], -3.9, .3, 5.0), _ck(_CH[1], -1.2, 1.1, 0), 60, 9), (g(18.24), _ck(_CH[1], -4.1, .2, 5.3), _ck(_CH[1], -1.5, 1.3, 0), 58, 7)], "siang", tuple(_CH[1]), 26, .05),
    bidik("papas6", ikut("papas", _hp4, (g(18.22), (3.6, -1.6, -2.0), (-1.4, .9, 0), 62, -10), (g(18.5), (2.6, -.6, 3.0), (-1.0, .9, 0), 60, 0), (g(18.74), (-1.8, .8, 4.3), (.0, .9, 0), 60, 11)), "siang", tuple(H0), 30, .05),
    bidik("papas3", [(g(18.72), _ck(_CH[2], 2.6, 3.9, -5.8), _ck(_CH[2], -.2, .8, 0), 60, 9), (g(18.94), _ck(_CH[2], 3.3, 2.8, -4.6), _ck(_CH[2], .9, 1.0, 0), 52, 0), (g(19.08), _ck(_CH[2], 3.6, 1.6, -5.0), _ck(_CH[2], 1.2, 1.1, 0), 60, -9), (g(19.24), _ck(_CH[2], 3.9, 1.3, -5.4), _ck(_CH[2], 1.5, 1.4, 0), 58, -7)], "siang_", tuple(_CH[2]), 26, .05),
    bidik("papas7", ikut("papas", _hp4, (g(19.22), (-3.0, -1.8, 3.2), (.9, 1.0, 0), 64, 10), (g(19.52), (-.6, -2.6, 4.4), (.0, 1.6, 0), 62, -6)), "siang", tuple(H0), 30, .05),
    bidik("papas4", [(g(19.5), _ck(_CH[3], 5, -6.5, 9), _ck(_CH[3], .5, -2.5, 0), 64, 10), (g(19.8), _ck(_CH[3], 3, -5.5, 8.5), _ck(_CH[3], .2, .5, 0), 60, 0), (g(20.02), _ck(_CH[3], 1.5, -5.0, 8), _ck(_CH[3], 0, 2.0, 0), 60, -8)], "siang", tuple(_CH[3]), 30, .05),
    bidik("luna", [(g(20), tuple(L0_ + V(0, .9, 0) - 25 * ARAH_BULAN + V(3.2, .2, 0)), _ln(.3, .9, 0), 33, 9), (g(20.6), tuple(L0_ + V(0, .9, 0) - 24 * ARAH_BULAN + V(1.2, .1, 0)), _ln(.1, .9, 0), 27, 3), (g(21.3), tuple(L0_ + V(0, .9, 0) - 23 * ARAH_BULAN + V(-1.6, .0, 0)), _ln(.0, .9, 0), 25, -5)], "siang", tuple(L0_), 14, .05),
    bidik("luna7", gbp(L0_, busur((g(21.28), (1.1, 1.0, 0), 118, 2.3, .5, (1.2, 1.15, 0), 50, 9), (g(21.8), (1.1, 1.0, 0), 62, 2.1, .35, (1.15, 1.18, 0), 46, 0), (g(22.3), (1.0, 1.0, 0), 8, 2.5, .2, (.9, 1.2, 0), 48, -8))), "siang", tuple(L0_), 12, .05),
    bidik("luna8", ikut("luna", NLN, (g(22.28), tuple(-.34 * ARAH_BULAN + V(.10, .0, 0)), (.0, .03, 0), 48, -8), (g(22.75), tuple(-.26 * ARAH_BULAN + V(-.05, .0, 0)), (.0, .02, 0), 46, 4)), "siang", tuple(L0_), 12, .06),
    bidik("luna2", gbp(L0_, busur((g(22.73), (.2, 1.2, 0), -58, 6.4, -.6, (.4, 1.2, 0), 46, 10), (g(23.2), (.2, 1.2, 0), 0, 5.8, .4, (.35, 1.25, 0), 44, 0), (g(23.7), (.2, 1.2, .3), 52, 5.8, .9, (.2, 1.4, 0), 46, -6), (g(24.02), (.1, 1.2, .6), 78, 6.2, .9, (.1, 1.7, 0), 50, -8))), "siang", tuple(L0_), 14, .06),
    bidik("luna3", [(g(24), _ln(-5.2, .4, -4.2), _ln(.2, 2.2, .5), 58, -10), (g(24.7), _ln(-3.4, 1.0, -5.8), _ln(.3, 2.4, .5), 52, -3), (g(25.2), _ln(-2.3, 1.3, -6.2), _ln(.35, 2.5, .5), 50, 0), (g(25.47), _ln(-2.0, 1.4, -6.3), _ln(.35, 2.4, .5), 49, 2), (g(25.62), _ln(-1.6, .9, -7.2), _ln(.4, 2.0, .3), 60, -7), (g(25.9), _ln(-1.5, .9, -7.2), _ln(.4, 2.0, .3), 58, -6)], "siang_", tuple(L0_), 14, .05),
    bidik("luna4", [(g(25.88), _ln(4.6, .6, 4.2), _ln(.3, 2.5, -4), 62, 12), (g(26.3), _ln(2.6, 1.6, 5.6), _ln(.1, 3.0, -6), 52, 3), (g(27.0), _ln(1.0, 2.2, 7.6), _ln(.1, 3.7, -9), 42, -4)], "siang", tuple(L0_), 16, .05),
    bidik("luna5", [(g(26.98), _ln(4, 5, -36), tuple(L0_ + 600 * ARAH_BULAN), 56, -16), (g(27.5), _ln(1, 7, -130), tuple(L0_ + 640 * ARAH_BULAN), 46, -2), (g(28) - .01, _ln(0, 9, -225), tuple(L0_ + 640 * ARAH_BULAN), 34, 4), (g(28) + .14, _ln(0, 9, -215), tuple(L0_ + 640 * ARAH_BULAN), 48, -6), (T_BULAN + .46, _ln(0, 9, -222), tuple(L0_ + 640 * ARAH_BULAN), 42, -1)], "siang", tuple(L0_), 30, .05),
]
