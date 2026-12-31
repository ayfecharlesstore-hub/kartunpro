# ############################################################ cerita sebelum pertarungan
WARGA_ = (("bibi", V(3.1, 0, -2.6), 1), ("roti", V(-3.0, 0, -3.4), -1), ("bunga", V(-2.5, 0, -.4), -1), ("nelayan", V(2.7, 0, .7), 1), ("bocah", V(-1.7, 0, -5.2), -1))
T_SUJUD = mulai("all of you") + .10
T_BANTING = mulai("bow to me") - .10
T_GUARDS = mulai("guards") - .05
SALJU_LEMBUT = .55


def penduduk(m, T, id="w", takut=0.0, sujud=0.0, lihat=None, skip=(), miten_=False, senang=0.0, tempat=None):
    """Warga kota. takut 0..1 = menggigil; sujud 0..1 = membungkuk dalam."""
    for j, (n, o, d) in enumerate(tempat or WARGA_):
        if n in skip:
            continue
        q = (sum(map(ord, n)) % 7) / 7
        y = ke(o, VN if lihat is None else lihat)
        s = float(np.clip(1.25 * sujud - .25 * q, 0, 1))
        s = s * s * (3 - 2 * s)
        g_ = .03 * sin(25 * T + 6 * q) * takut
        k = lerp(lerp(V(.50, 1.42, .16), V(.30, 2.02 + g_, .60), takut), V(.34, .80, .95), s)
        tampil(m, T, n, o, y, id=id + n, ka=tuple(k * V(-1, 1, 1)), ki=tuple(k), jari=("batu", "batu"), lean=.05 * takut + 1.02 * s, bob=-.42 * s, nod=.45 * s,
               rasa=dict(senyum=.5 * senang - .5 * takut * (1 - senang), mata=1 + .35 * takut * (1 - s) - .75 * s, sedih=.8 * takut, buka=.35 * takut * (1 - s)))


def jalan_es(m, z0, z1, T, w=2.6):
    """Jalan membeku di bawah kaki Vorna, dari z0 (jauh) sampai z1 (dekat), dengan duri es di tepinya."""
    if z1 - z0 < .2:
        return
    n = max(3, int((z1 - z0) / .4))
    z = np.linspace(z0, z1, n)
    u = np.clip((z1 - z) / 2.2, 0, 1) ** .5
    x = np.linspace(-1, 1, 11)
    q = np.array([[V(w * a * c * (1 + .10 * sin(2.1 * b)), .025 + .05 * (1 - a * a) * c, b) for a in x] for b, c in zip(z, u)])
    from engine.core import normals
    n_ = normals(q, False)
    if n_[1, 3, 1] < 0:
        q, n_ = q[:, ::-1], -n_[:, ::-1]
    m.add(q, ES, 2, n_, q, False)
    for j in range(int((z1 - z0) / 1.7)):
        b = z0 + 1.7 * j + .4
        c = float(np.clip((z1 - b) / 3.0, 0, 1)) ** .6
        for s in (-1, 1):
            r = np.random.default_rng(10 * int(round(b * 10)) % 997 + (s > 0)).random(3)
            duri(m, V(s * (w * .98 + .25 * r[0]), 0, b + .5 * r[1]), V(.55 * s, 1, .25 * (r[2] - .5)), (.55 + .75 * r[2]) * c + .02, .20, 2, .03)


def _luncur(T):
    """Vorna meluncur di atas es buatannya."""
    return VN + V(0, 0, -30) * (1 - ease(2.55, 4.62, T) ** .75)


def tiba(m, T):
    """The Ice Queen tried."""
    seting(m, T, badai=.30 * ease(2.8, 4.2, T) * (1 - ease(6.8, 7.6, T)))
    salju_turun(m, T, 1.0, .12)
    o = _luncur(T)
    jalan_es(m, -46, o[2] + 2.0 + 2.2 * ease(T_BANTING, T_BANTING + .5, T), T)
    mk = ease(4.4, 4.8, T)
    Vo.KINI.update(miring=0, mengembang=1.0 * (1 - mk))
    ak = kw(T, (4.45, 0), (T_BANTING - .16, 1), (T_BANTING - .08, 1), (T_BANTING, 0), (99, 0))
    b = max(bicara(T, *U["bow to me"][:2]), bicara(T, *U["all of you"][:2]))
    sp = ease(T_SUJUD - .15, T_SUJUD + .15, T) * (1 - ease(7.5, 7.9, T))
    ratu(m, T, o, 0, id="vt", ka=tuple(lerp(V(-.98, 1.55, .42), V(-.88, 2.55, .60), ak)), D=lerp(V(-.30, 1, .10), V(-.12, 1, .2), ak), nyala=ak, ki=tuple(lerp(V(.70, 1.70, -.10) if mk < .5 else V(.60, 1.55, .25), V(1.0, 2.25, .75), sp)), jari=(None, "kertas"),
         lean=.12 * (1 - mk) - .06 * sp, nod=-.10 * sp, rasa=dict(marah=.9, senyum=.35 * (1 - b), buka=b, mata=.95))
    zems(m, T, Z0, pi, id="zt")
    penduduk(m, T, "t", ease(3.5, 4.2, T), ease(T_SUJUD - .05, T_SUJUD + .50, T), lihat=o, skip=("bocah",) if getattr(m, "shot", "") == "tiba2" else ())
    for j in range(6):
        debu(m, o + V((-1) ** j * 1.3, 0, -.6 - .4 * j), (T + .13 * j) % .8, 1.6 * (1 - mk) + .01, 6, .8, .45 * (1 - mk))
    debu(m, VN, T - T_BANTING, 4.0, 14, 1.0, .5)


tiba2 = tiba3 = tiba4 = tiba


@di_efek
def e_tiba(T, eye):
    c = VN + V(-1.35, .1, .6)
    return X.dinding_kejut(c, T - T_BANTING, X.UNGU_, 9.0, 1.4, .55) + X.cincin_suar(c + V(0, .15, 0), T - T_BANTING, 9.0, X.UNGU_, .6, .05, V(0, 1, 0))


# ------------------------------------------------------------ sembilan kerajaan dalam bola es
T_K9 = mulai("i froze nine kingdoms")


@lru_cache(None)
def _bola_kerajaan(j):
    """Istana kecil yang beku di dalam bola es."""
    s = Mesh()
    s.eye = V(0, 2, 9)
    q = np.random.default_rng(30 + j).random(4)
    w = (54, 5, KERTAS, LAVENDER, MERAH, 9, 20, 24, 27)[j]
    kotak(s, V(0, -.16, 0), V(.62, .10, .5), SALJU_, 0, eye3, .02)
    kotak(s, V(0, .02, 0), V(.34, .30, .26), CAT, KERTAS, eye3, .018)
    for x, h in ((-.22, .42 + .2 * q[0]), (.22, .36 + .2 * q[1]), (0, .52 + .2 * q[2])):
        putar(s, V(x, -.12, 0), [.075, .075, .07], [0, h * .7, h * .7], CAT, KERTAS, garis=.014, n=9)
        putar(s, V(x, -.12, 0), [.11, .002], [h * .7, h * .7 + .22], CAT, w, garis=.014, n=9)
    return s


def kerajaan(m, T, c=VN, muncul=1.0, id=0):
    for j in range(9):
        k = float(np.clip(muncul * 1.8 - .09 * j, 0, 1))
        k = k * k * (3 - 2 * k)
        if k < .02:
            continue
        a = 2 * pi * j / 9 + .55 * T
        r = 3.1 * (.35 + .65 * k)
        p = c + V(r * sin(a), 2.45 - 1.05 * cos(a) + .22 * sin(2 * a + 1.1 * T) - .8 * (1 - k), .80 * r * cos(a))
        if np.linalg.norm(p - m.eye) < 1.7:
            continue
        tempel(m, _bola_kerajaan(j), p, rot(.8 * T + j), 1.15 * k)
        for l in range(3):                                                     # rangka bola es
            t = np.linspace(0, 2 * pi, 19)
            R = rot(.8 * T + j + pi * l / 3)
            q = [p + .56 * 1.15 * k * (R @ V(cos(x), sin(x), 0)) for x in t]
            for x, y in zip(q, q[1:]):
                m.rod(x, y, .030 * k, ES, 2, 6)
                m.rod(x, y, .046 * k, 3, 0, 6)
        for x in range(4):
            e = V(sin(1.6 * x + j), .9 * cos(2.3 * x + j), cos(1.6 * x + j))
            duri(m, p + .54 * 1.15 * k * unit(e), e, .20 * k, .055 * k, 2, .014)


def bicara_(m, T):
    """You. Show me your hands. / No. / I froze nine kingdoms! / Cool. / Guards! Break him!"""
    seting(m, T, badai=.35 * ease(T_GUARDS - .1, T_GUARDS + .5, T) * (1 - ease(17.5, 18.0, T)))
    salju_turun(m, T, SALJU_LEMBUT + .3)
    G = T_GUARDS
    mundur = ease(G + .45, F0 - .10, T)
    naik = ease(G + .50, F0 - .12, T)
    o = lerp(VN, VF, mundur) + V(0, ALAS * naik, 0)
    jalan_es(m, -46, VN[2] + 4.2, T)
    b = 0.0
    for n in ("you", "show me your hands", "i froze nine kingdoms", "guards", "break him"):
        b = max(b, bicara(T, *U[n][:2]))
    v = max(bicara(T, *U["no"][:2]), bicara(T, *U["cool"][:2]))
    tj = ease(8.05, 8.32, T) * (1 - ease(10.6, 10.95, T))
    bangga = ease(T_K9 - .15, T_K9 + .35, T) * (1 - ease(14.9, 15.4, T))
    bengong = ease(15.45, 15.7, T) * (1 - ease(16.0, 16.25, T))
    ak = kw(T, (15.95, 0), (G - .10, 1), (G - .02, 1), (G + .08, 0), (99, 0))
    tb = ease(17.0, 17.18, T)
    kaget = ease(11.1, 11.35, T) * (1 - ease(11.7, 12.0, T))
    ki = lerp(lerp(lerp(V(.60, 1.55, .25), V(.42, 2.10, 1.05), tj), V(1.05, 2.35, .55), bangga), V(.35, 2.20, 1.05), tb)
    Vo.KINI.update(miring=0, mengembang=.35 * bangga + .9 * denyut(G, G + .6, T))
    ratu(m, T, o, 0, id="vb", ka=tuple(lerp(V(-.98, 1.55, .42), V(-.88, 2.55, .60), ak)), D=lerp(V(-.30, 1, .10), V(-.12, 1, .2), ak), nyala=max(ak, .6 * bangga), ki=tuple(ki), jari=(None, "tunjuk" if max(tj, tb) > .5 else "kertas"),
         arah=(None, V(0, -.12, 1) if max(tj, tb) > .3 else None), telapak=(None, V(0, -1, 0) if max(tj, tb) > .3 else V(-.3, .6, .6) if bangga > .3 else None),
         lean=.12 * tj - .10 * bangga + .10 * tb, nod=.10 * tj - .14 * bangga, turn=.10 * sin(1.6 * T) * bangga, rasa=dict(marah=.75 + .25 * max(tj, tb) - .9 * kaget - .7 * bengong, senyum=.75 * bangga - .3 * bengong, buka=max(b, .25 * kaget), mata=1 + .35 * kaget + .30 * bengong - .10 * bangga, alis=.5 * kaget, lirik=(0, -.35 * tj)))
    kerajaan(m, T, VN, ease(T_K9 - .05, T_K9 + 1.0, T) - ease(15.7, 16.3, T))
    lh = kw(T, (12.6, 0), (13.6, 1), (15.0, 1), (15.8, .2), (16.4, 0))
    zems(m, T, Z0, pi, id="zc", turn=.35 * lh * sin(.9 * T + 1), nod=-.10 * lh + .05 * denyut(10.9, 11.5, T), lean=-.03 * denyut(10.9, 11.6, T), rasa=dict(buka=.55 * v, lirik=(.55 * sin(1.5 * T) * lh, .35 * lh), mata=.74 + .06 * lh, alis=-.35 + .25 * lh))
    kabur = ease(G + .5, 17.7, T)
    if T < 17.75:
        w = [(n, q + V(3.2 * d * kabur, 0, .8 * kabur), d) for n, q, d in WARGA_]
        penduduk(m, T, "c", 1.0, 1.0 - ease(16.35, 16.7, T), tempat=w)
    # pasukan bangkit dari salju
    if T > G + .30 and not HL.merekam():
        P_ = np.concatenate((PASUKAN + V(0, 0, 0), ))
        q = np.random.default_rng(21).random((3, len(P_)))
        t0 = G + .35 + .30 * (np.abs(P_[:, 0]) / 6) + .35 * q[0]
        u = np.clip((T - t0) / .42, 0, 1)
        e = 1 - (1 - u) ** 3 + .10 * np.sin(pi * u)
        p = P_ + V(0, 1, 0) * (-3.9 * (1 - e))[:, None]
        i = u > 0
        if i.any():
            Pj.pasukan(m, p[i], 0.0, "siaga", T, 7, dekat=9.0)
        for j in np.where(T > t0)[0]:
            debu(m, P_[j], T - t0[j], 1.7, 7, .8, .5)
    alas_es(m, naik)


for _i in range(2, 13):
    globals()[f"bicara_{_i}"] = bicara_


@di_efek
def e_bicara_(T, eye):
    c = VN + V(-1.35, .1, .6)
    return X.dinding_kejut(c, T - T_GUARDS - .06, X.UNGU_, 9.0, 1.8, .55) + X.cincin_suar(c + V(0, .15, 0), T - T_GUARDS - .06, 10.0, X.UNGU_, .6, .05, V(0, 1, 0))


# ############################################################ sesudah naga: kapok, lalu merajut
VK = VF + V(.2, 0, 0)
ZK = V(-1.2, 0, -18.3)


def kapok(m, T):
    """One finger? Why hide them? / They're cold."""
    seting(m, T)
    salju_turun(m, T, SALJU_LEMBUT)
    b = max(bicara(T, *U["one finger"][:2]), bicara(T, *U["why hide them"][:2]))
    v = bicara(T, *U["they're cold"][:2])
    tj = ease(ws(48.30), ws(48.6), T) * (1 - ease(ws(49.1), ws(49.4), T))
    luluh = ease(ws(51.35), ws(51.75), T)
    Vo.KINI.update(miring=1.0, mengembang=0, rok=1.0)
    y = ke(VK, ZK)
    ratu(m, T, VK, y, id="vk", ka=(-.70, 1.35, .62), tongkat=False, bob=-.72, lean=.10 - .06 * tj, nod=-.22, ki=tuple(lerp(lerp(V(.45, 1.10, .85), V(.42, 1.62, 1.10), tj), V(.22, 1.75, .62), luluh)), jari=("batu", "tunjuk" if tj > .4 else "kertas"), arah=(None, V(-.05, .12, 1) if tj > .4 else None), telapak=(None, V(0, -1, 0) if tj > .4 else None),
         rasa=dict(buka=b, sedih=.75 * (1 - luluh), marah=0, senyum=-.2 + .9 * luluh, mata=1.25 + .10 * luluh, alis=.5, lirik=(0, -.25 * ease(ws(49.4), ws(49.7), T) * (1 - luluh))))
    Vo.KINI.update(rok=0.0)
    if not HL.merekam():
        q = np.random.default_rng(5).random((4, 26))
        for j in range(26):                                                    # sisa alas es
            a = 2 * pi * q[0, j]
            r = 1.9 + 1.6 * q[1, j]
            m_ = VF + V(r * sin(a), .10, r * cos(a))
            if np.linalg.norm(m_ - ZK) > 1.1:
                tabur(m, serpihan(j % 3), m_[None], rot(9 * q[2, j])[None], np.array([.12 + .22 * q[3, j]]))
        Vo.tongkat_es(m, VF + V(-1.7, .10, 1.5), V(.9, .02, .5), T, 0, "bawah")
        Vo.tongkat_es(m, VF + V(-2.6, .16, .6), V(.5, .06, 1), T, 0, "atas")
    gigil = .012 * sin(46 * T) * denyut(ws(50.6), ws(52.2), T)
    zems(m, T, ZK + V(gigil, 0, 0), ke(ZK, VK), id="zk", bob=-.02 * denyut(ws(50.7), ws(52.0), T), nod=.12 * ease(ws(50.6), ws(50.9), T), turn=-.42 * ease(ws(50.75), ws(51.0), T), rasa=dict(buka=.55 * v, lirik=(-.6 * ease(ws(50.75), ws(51.0), T), -.2), mata=.72, alis=-.2, sedih=.25 * ease(ws(50.8), ws(51.1), T)))
    if not HL.merekam() and getattr(m, "air", None) is not None:              # napasnya mengembun
        for t0 in (ws(50.98), ws(51.62)):
            x = (T - t0) / .9
            if 0 < x < 1:
                h = ZK + rot(ke(ZK, VK) - .42) @ V(.04, 2.36 - .10 * x, .80 + .75 * x)
                for j in range(4):
                    m.air.emit(h + V(.07 * j * x, .10 * x + .05 * j * x, 0), .07 + .20 * x, .5 * (1 - x), 3, .2 * j)


kapok2 = kapok3 = kapok4 = kapok


VL = WR_ = G_.WR + V(0, 0, -.95)                                               # Vorna di belakang meja lapak


def jarum(m, c, D, L=.95):
    """Jarum rajut dari belahan tongkat es."""
    D = unit(np.asarray(D, float))
    putar(m, c, [.01, .040, .040, .004], [-.35, -.33, L - .25, L], ES, 1, align(D), 1, .018, 8)
    putar(m, c - .37 * D, [.004, .07, .07, .004], [-.07, -.03, .03, .07], UNGU_C, .6, align(D), 1, .016, 7)


def rajut(m, T):
    """Now the Ice Queen knits mittens."""
    seting(m, T)
    salju_turun(m, T, SALJU_LEMBUT)
    lapak(m)
    Vo.KINI.update(miring=.35, gaya="rajut", mengembang=0)
    w = 2 * pi * 3.1 * T
    k1, k2 = V(-.30, 1.92 + .05 * sin(w), .74 + .05 * cos(w)), V(.30, 1.92 - .05 * sin(w), .74 - .05 * cos(w))
    D1, D2 = V(.72, .42 + .10 * sin(w), .30), V(-.72, .42 - .10 * sin(w), .30)
    tampil(m, T, "vorna", VL + V(0, .22, 0), 0, id="vj", ka=tuple(k1), ki=tuple(k2), pegang=(dict(jenis="gagang", D=unit(D1), r=.045), dict(jenis="gagang", D=unit(D2), r=.045)), nod=.20, lean=.04 + .015 * sin(.5 * w), turn=.06 * sin(1.7 * T), rasa=dict(senyum=.8, marah=0, mata=.95, lirik=(0, -.6)))
    Vo.KINI.update(gaya="ratu")
    if not HL.merekam():
        a, b = LETAK["titik"]
        jarum(m, a, D1)
        jarum(m, b, D2)
        c = .5 * (a + b) + V(0, .30, .22)
        miten(m, c + V(0, .02, 0), rot(.12 * sin(.5 * w)) @ roll(pi), .27, 1, MERAH, KERTAS)
        s0, s1 = c + V(.12, -.10, 0), G_.WR + V(.55, 1.98, .35)                # benang ke bola wol
        q = [lerp(s0, s1, u) + V(.10 * sin(9 * u + w), -.35 * sin(pi * u), 0) for u in np.linspace(0, 1, 9)]
        for x, y in zip(q, q[1:]):
            m.rod(x, y, .020, CAT, MERAH, 6)
        bola_wol(m, s1 + V(.03 * sin(w), .0, 0), .20, MERAH, rot(2 * T) @ tilt(1.5 * T))
    for n, o, y in (("bibi", V(2.2, 0, -.4), 2.5), ("bocah", V(3.3, 0, .1), 2.9)):
        lompat = abs(sin(5.2 * T + (n == "bibi"))) * .16 * (n == "bocah")
        tampil(m, T, n, o + V(0, lompat, 0), y, id="r" + n, ka=(-.45, 2.25, .55), ki=(.45, 2.25, .55), jari=("kertas", "kertas"), rasa=dict(senyum=.9, buka=.2, tawa=0))


rajut2 = rajut3 = rajut


ZP = V(0, 0, 0)
VP = V(.95, 0, 2.15)


def pasang(m, T):
    """Too tight? / Cozy. Vorna memasangkan sarung tangan rajut di tangan Zems."""
    t = T - LAMA
    seting(m, T)
    salju_turun(m, t, SALJU_LEMBUT)
    lapak(m)
    b = bicara(T, *U["too tight"][:2])
    v = bicara(T, *U["cozy"][:2])
    tarik = denyut(ws(54.62), ws(55.0), T) + .6 * denyut(ws(55.05), ws(55.35), T)
    lepas = ease(ws(55.62), ws(55.95), T)
    kepal = .5 + .5 * sin(9 * (T - ws(55.7))) if ws(55.7) < T < ws(56.4) else 0
    ka_, ki_ = V(-.30, 1.98, .98), V(.32, 2.02, 1.02 - .05 * tarik)
    zems(m, T, ZP, -.12, id="zp", ka=tuple(ka_ + V(0, .06 * lepas * kepal, 0)), ki=tuple(ki_ + V(0, .06 * lepas * (1 - kepal), 0)), jari=("batu", "batu"), arah=(V(.05, .35, 1), V(-.05, .35, 1)), telapak=(V(.2, -1, .3), V(-.2, -1, .3)), miten=True, nod=.16 * (1 - .5 * v), bank=.02 * tarik,
         rasa=dict(buka=.55 * v, lirik=(.05, -.65 + .5 * ease(ws(55.95), ws(56.1), T)), mata=.76, senyum=.02 + .30 * lepas, alis=-.35 + .30 * lepas, marah=.15))
    s = SKALA["vorna"]
    y = ke(VP, ZP)
    A = rot(y)
    tj = ZP + rot(-.12) @ (ki_ + V(0, .02, -.18))
    lk = lambda p: (A.T @ (p - VP)) / s
    d1, d2 = lk(tj + V(.02, .20, .05)), lk(tj + V(.02, -.20, .05))
    Vo.KINI.update(miring=.35, gaya="rajut", mengembang=0)
    tampil(m, T, "vorna", VP, y, id="vp", ka=tuple(lerp(d1, V(-.42, 1.95, .45), lepas)), ki=tuple(lerp(d2, V(.42, 1.95, .45), lepas)), jari=((.5, .5, .5, .5, .6),) * 2, lean=.16 - .14 * lepas, nod=.14 - .10 * lepas, bob=-.12 * (1 - lepas), rasa=dict(buka=b, senyum=.5 + .4 * lepas, marah=0, mata=1.12, sedih=.25 * (1 - lepas), alis=.4))
    Vo.KINI.update(gaya="ratu")


pasang2 = pasang3 = pasang


# ############################################################ pembuka dan penutup: satu adegan yang disambung di detik 0
def _daya_awal(t):
    """t = detik terhadap sambungan (negatif = akhir video). Menyala pelan, tanpa hentakan, karena musiknya masih tenang."""
    return ease(-.75, -.10, t) * (1 - ease(2.75, 2.95, t))


def awal(m, T):
    """Naga baru bangkit di belakang Zems; kedua tangannya kembali ke saku, masih memakai sarung tangan rajut."""
    t = T
    d = _daya_awal(t)
    bd = .92 * ease(-1.75, -.75, t)
    seting(m, t, .30 * ease(-1.7, -.6, t), 0, (0, 0, 0), bd)
    salju_turun(m, t, 1.0, .50 * ease(-1.7, -.4, t))
    lapak(m)
    ms = ease(-1.70, -1.05, t)
    h1 = lerp(V(-.30, 1.98, .98), V(-.30, 1.63, .15), ms) + V(-.40 * sin(pi * ms), .02 * sin(pi * ms), 0)
    h2 = lerp(V(.32, 2.02, 1.02), V(.30, 1.63, .15), ms) + V(.40 * sin(pi * ms), .02 * sin(pi * ms), 0)
    zems(m, t, ZP, -.12, id="awal", ka=tuple(h1) if ms < 1 else None, ki=tuple(h2) if ms < 1 else None, jari=("batu", "batu"), arah=(V(.05, .35 - 1.2 * ms, 1), V(-.05, .35 - 1.2 * ms, 1)) if ms < 1 else (None, None), telapak=(V(.2, -1, .3), V(-.2, -1, .3)) if ms < 1 else (None, None), miten=True,
         daya=d, angin=min(1, .35 * bd + d), nod=.10 * (1 - ease(-1.7, -1.3, t)) - .03 * d, rasa=dict(marah=.25 + .25 * d, senyum=.30 * (1 - ease(-1.8, -1.5, t)) + .02, lirik=(.55 * ease(-1.75, -1.55, t) * (1 - ease(-.9, -.6, t)), 0), mata=.75, alis=-.35))
    if not HL.merekam() and t > -1.65:
        naik = kw(t, (-1.62, 0), (-1.1, .45), (-.35, 1), (99, 1))
        q = N_.sikap("tegak", "rendah", float(ease(-.9, .9, t)))
        N_.naga(m, t, q, o=N_.ON - V(0, 84 * (1 - naik), 0), arah=V(.05 * sin(1.1 * t), -.10 - .50 * ease(-.9, .5, t), 1), buka=.35 + .50 * ease(-.8, -.1, t) + .06 * sin(2.1 * t), sayap=-1.35 + 1.55 * naik + .06 * sin(1.6 * t), nyala=.9)
        for j in range(12):
            for s in (-1, 1):
                debu(m, N_.ON + V(s * (6 + 5 * (j % 5)), 2, 40 - 3 * j), t + 1.60 - .10 * j, 26 + 4 * (j % 3), 8, 2.0, .42)
    # Vorna bersembunyi di balik lapaknya
    sb = ease(-1.45, -1.05, t)
    Vo.KINI.update(miring=.35, gaya="rajut", mengembang=0)
    o = lerp(VP * V(1.6, 0, .6), VL + V(-.7, 0, -.2), ease(-3.2, -1.9, t))
    tampil(m, t, "vorna", o, lerp(ke(VP, ZP), -.35, ease(-3.0, -1.9, t)), id="va", ka=lerp(V(-.45, 1.9, .5), V(-.34, 2.05, .55), sb), ki=lerp(V(.45, 1.9, .5), V(.34, 2.05, .55), sb), jari=("batu", "batu"), bob=-.95 * sb, lean=.12 * sb, rasa=dict(sedih=.95 * sb, mata=1.05 + .35 * sb, buka=.12 + .30 * sb, marah=0, senyum=.3 * (1 - sb)))
    Vo.KINI.update(gaya="ratu")


awal2 = awal3 = awal


@di_efek
def e_awal(t, eye):
    return []                                                                  # pembuka tenang: tidak ada ledakan cahaya


SEAM = [(-1.95, (-1.7, 2.0, 6.4), (.15, 2.3, 0), 48, -3), (-1.35, (-1.45, 1.6, 7.0), (0, 4.4, -12), 54, -2), (-.70, (-1.2, 1.25, 7.8), (0, 9.8, -36), 60, -1), (0, (-1.0, 1.05, 8.2), (0, 14.0, -50), 62, 0), (.45, (-.88, 1.0, 8.2), (0, 14.2, -50), 62, .5), (1.1, (-.75, .95, 8.0), (0, 14.1, -50), 61.5, 1), (1.75, (-.65, .95, 7.7), (0, 13.9, -50), 61, 1.5), (2.35, (-.55, 1.0, 7.4), (0, 13.7, -50), 60.5, 2)]


def seam(nama, geser):
    """Kamera sambungan: kunci yang sama dipakai di awal dan di akhir, jadi letak dan kecepatannya sama di kedua sisi."""
    k = [(t + geser, e, _fz(e, q, ZP, lebih=1.5), f_, b) for t, e, q, f_, b in SEAM]
    return Shot(nama, max(0.0, k[0][0] if geser else 0.0), k, light="siang", shadow=((0., 0., -1.), 30), sd=.20)


BIDIKAN_CERITA = [
    seam("awal", 0.0),
    bidik("awal2", [(1.92, (-2.3, 1.7, 3.4), (-.25, 1.62, .1), 36, -4), (2.4, (-2.0, 1.7, 3.2), (-.25, 1.62, .1), 34, -1), (2.98, (-1.8, 1.72, 3.1), (-.22, 1.64, .1), 33, 1)], "siang", (0, 0, 0), 18, .16),
    bidik("tiba", [(2.94, (1.6, .55, -5.6), (0, 2.6, -20), 62, 6), (3.6, (1.3, .7, -4.4), (0, 2.7, -14), 60, 2), (4.34, (1.0, .9, -3.6), (0, 2.8, -10), 58, 0)], "siang", (0, 0, -10), 28, .10),
    bidik("tiba2", [(4.30, (-1.7, 2.0, -3.6), (-.1, 3.0, -9.2), 52, -5), (T_BANTING - .05, (-1.5, 2.0, -4.1), (-.15, 3.1, -9.2), 50, -2), (T_BANTING + .10, (-1.7, 2.1, -3.7), (-.15, 3.0, -9.2), 52, 0), (6.48, (-1.0, 2.5, -4.9), (-.1, 3.2, -9.2), 46, 1)], "siang", (0, 0, -8), 24, .09),
    bidik("tiba3", [(6.44, (3.0, 1.9, 5.4), (-.2, 2.0, -4.6), 58, 5), (T_SUJUD + .2, (2.9, 2.0, 5.0), (-.2, 1.9, -4.6), 57, 2), (7.38, (2.6, 2.4, 4.4), (-.1, 1.9, -4.4), 56, 0)], "siang", (0, 0, -3), 24, .12),
    bidik("tiba4", [(7.34, (2.4, 5.0, -10.4), (0, 1.0, -1.8), 58, -5), (7.8, (2.1, 4.6, -9.9), (0, 1.2, -1.6), 56, -1), (8.16, (1.9, 4.4, -9.6), (0, 1.3, -1.5), 55, 0)], "siang_", (0, 0, -3), 26, .16),
    bidik("bicara_", [(8.12, (.9, 2.9, -4.7), (.05, 3.35, -9.2), 44, 4), (8.5, (.8, 3.0, -5.0), (.05, 3.4, -9.2), 42, 1), (9.14, (.7, 3.1, -5.3), (.05, 3.45, -9.2), 40, 0)], "siang", (0, 0, -8), 20, .14),
    bidik("bicara_2", [(9.10, (-1.9, 2.6, 2.6), (.15, 2.7, -7.5), 50, -4), (9.9, (-1.7, 2.5, 2.2), (.15, 2.8, -7.5), 48, -1), (10.72, (-1.6, 2.5, 2.0), (.15, 2.8, -7.5), 47, 0)], "siang", (0, 0, -5), 24, .20),
    bidik("bicara_3", [(10.68, (.7, 2.5, -4.6), (0, 2.75, 0), 38, 4), (11.2, (.5, 2.55, -4.2), (0, 2.75, 0), 36, 1), (11.72, (.4, 2.6, -4.0), (0, 2.75, 0), 35, 0)], "siang_", (0, 0, 0), 18, .18),
    bidik("bicara_4", [(11.68, (-1.0, 2.0, -3.6), (0, 3.1, -9.2), 50, -6), (12.5, (-.8, 2.0, -3.0), (0, 3.2, -9.2), 54, -2), (13.32, (-.5, 2.1, -2.4), (0, 3.2, -9.2), 57, 0)], "siang", (0, 0, -8), 24, .14),
    bidik("bicara_5", busur((13.28, VN, 52, 6.4, 6.2, (0, 2.8, -9.2), 54, 6), (14.0, VN, 30, 6.0, 4.6, (0, 2.9, -9.2), 54, 2), (14.94, VN, 6, 5.6, 3.6, (0, 3.0, -9.2), 54, -1)), "siang", (0, 0, -8), 24, .16),
    bidik("bicara_6", [(14.90, (-.9, 2.6, -4.4), (0, 2.75, 0), 38, -4), (15.4, (-.6, 2.6, -4.0), (0, 2.75, 0), 36, -1), (15.88, (-.5, 2.6, -3.8), (0, 2.75, 0), 35, 0)], "siang_", (0, 0, 0), 18, .16),
    bidik("bicara_7", [(15.84, (1.5, 1.6, -4.4), (-.1, 3.2, -9.2), 54, 6), (T_GUARDS + .02, (1.4, 1.6, -4.6), (-.15, 3.2, -9.2), 54, 3), (T_GUARDS + .16, (1.7, 1.7, -4.1), (-.15, 3.0, -9.2), 57, 0), (16.94, (1.8, 1.8, -3.7), (-.1, 3.0, -9.6), 58, -1)], "siang", (0, 0, -8), 26, .08),
    bidik("bicara_8", [(16.90, (-2.6, 1.2, 5.0), (0, 2.9, -10), 60, -5), (17.4, (-2.3, 1.1, 4.8), (0, 3.4, -12), 60, -1), (18.03, (-1.8, 1.0, 4.7), (0, 3.6, -13), 59, 1)], "siang", (0, 0, -9), 30, .10),
    bidik("kapok", [(ws(48.18), (2.6, 2.9, -16.6), (-1.7, 1.9, -20.2), 52, 4), (ws(48.8), (2.3, 2.8, -16.8), (-1.75, 1.9, -20.2), 50, 1), (ws(49.36), (2.1, 2.8, -16.9), (-1.8, 1.9, -20.2), 49, 0)], "siang", (-2, 0, -20), 22, .20),
    bidik("kapok2", [(ws(49.32), (.6, 2.4, -18.2), (-2.15, 2.15, -21.5), 48, -4), (ws(49.9), (.45, 2.35, -18.4), (-2.15, 2.2, -21.5), 46, -1), (ws(50.60), (.3, 2.3, -18.5), (-2.15, 2.2, -21.5), 45, 0)], "siang", (-2, 0, -20), 20, .18),
    bidik("kapok3", [(ws(50.56), (.6, 2.4, -22.3), (-1.15, 2.7, -18.3), 40, 3), (ws(51.1), (.4, 2.45, -22.0), (-1.15, 2.72, -18.3), 38, 0), (ws(51.60), (.3, 2.5, -21.9), (-1.15, 2.72, -18.3), 37, 0)], "siang_", (-1, 0, -19), 18, .20),
    bidik("kapok4", [(ws(51.56), (.2, 2.3, -18.0), (-2.15, 2.2, -21.5), 44, -2), (ws(51.9), (.1, 2.25, -18.2), (-2.15, 2.2, -21.5), 42, 0), (ws(52.18), (0, 2.2, -18.3), (-2.15, 2.2, -21.5), 41, 1)], "siang", (-2, 0, -20), 20, .18),
    bidik("rajut", [(ws(52.14), (1.4, 3.6, 5.8), (4.0, 3.2, -3.8), 54, -5), (ws(52.8), (1.9, 3.2, 4.6), (4.1, 3.0, -4.0), 52, -2), (ws(53.44), (2.4, 3.0, 3.6), (4.2, 2.9, -4.2), 50, 0)], "siang", (3, 0, -3), 22, .20),
    bidik("rajut2", [(ws(53.40), (5.9, 2.9, .4), (4.25, 2.75, -4.5), 42, 4), (ws(54.0), (5.6, 2.9, 0), (4.25, 2.75, -4.5), 40, 1), (ws(54.58), (5.3, 2.95, -.3), (4.25, 2.8, -4.5), 39, 0)], "siang", (3, 0, -3), 20, .18),
    bidik("pasang", [(ws(54.54), (-2.9, 2.6, 4.4), (.35, 2.35, .9), 46, -4), (ws(55.1), (-2.7, 2.6, 4.2), (.35, 2.4, .9), 44, -1), (ws(55.70), (-2.5, 2.6, 4.1), (.3, 2.4, .8), 43, 0)], "siang", (0, 0, 0), 20, .20),
    bidik("pasang2", [(ws(55.66), (-.6, 2.5, 5.0), (0, 2.45, 0), 42, 3), (ws(56.1), (-.7, 2.45, 5.0), (0, 2.45, 0), 41, 1), (ws(56.56), (-.9, 2.4, 5.1), (0, 2.4, 0), 41, 0)], "siang", (0, 0, 0), 20, .20),
    seam("awal3", LAMA),
]
