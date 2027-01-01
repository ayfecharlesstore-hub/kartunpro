# ############################################################ pembuka dan penutup: satu adegan yang disambung di detik 0
BD = BAYANG_ARAH
YB = float(np.arctan2(-BD[0], -BD[2]))                                         # arah hadap bayangan yang berdiri (ke Zems)
A_SEAM, A_BUKA = T_TUTUP - .06 - LAMA, T_RAKSASA + .05
T_BANGUN = -.80                                                                # bayangan raksasa mulai mengelupas; tegak penuh sebelum detik 0


def awal(m, T):
    """Zems berdiri menghadap matahari; bayangannya bangkit besar di belakangnya. T negatif = ujung akhir video: malam dan siang berkelebat."""
    h = kw(T, (-2.4, .0), (-2.0, .06), (-1.55, .30), (-1.20, .62), (-.88, 1.0), (9, 1.0))
    seting(m, T, hari=h if h < .999 else 0.0)
    pilar_semua(m, T, utuh=True)
    a = float(np.clip((T - T_BANGUN) / .62, 0, 1))
    a = a * a * (3 - 2 * a) + .07 * denyut(T_BANGUN + .50, T_BANGUN + .95, T)
    if T > T_BANGUN:
        tanpa_bayang(m)
    lk = ease(-.1, .25, T) * (1 - ease(.75, .95, T))
    zems(m, T, V(0, 0, 0), .10, "aw", turn=.04 * sin(1.1 * T), rasa=dict(mata=.80, lirik=(.55 * lk, .05), senyum=.0))
    if T > T_BANGUN - .05 or HL.merekam():
        gk = .5 * sin(2.2 * T)
        bayangan(m, T, rata=_besar(1.62, V(.50, 0, .10), a), id="ab", ka=(-1.12, 2.05 + .08 * gk, .55), ki=(1.12, 2.05 - .08 * gk, .55), jari=("kertas", "kertas"), arah=(V(-.35, .5, .8), V(.35, .5, .8)), telapak=(V(.3, -.8, .5), V(-.3, -.8, .5)), lean=.16, rasa=dict(marah=.62, mata=1.12, senyum=1.0), tepi=a > .25)


def _besar(s, dp, a):
    f_ = By.kupas(dp, BD, a, 3.2 / max(1.0, s * .8), 1.55)

    def q(p, n, t):
        out, nn = f_(p, n, t)
        c = np.asarray(dp, float) + BD * 1.55 * float(np.clip(a, 0, 1))
        return c + (out - c) * s, nn
    return q


awal2 = awal


# ############################################################ "never had a fair fight": raksasa batu melawan satu jari
LAMBAT["raksa"] = [(T_RAKSASA - .3, 1), *_henti(T_JARI, .40, .05), (T_HANCUR - .05, 1), (T_HANCUR + .04, .35), (T_HANCUR + .22, .35), (T_HANCUR + .36, 1), (9, 1)]
RJ, RH = waktu("raksa", T_JARI), waktu("raksa", T_HANCUR)
UJUNG_JARI = V(-.86, 3.72, -.12)
RK = V(.6, 0, -8.6)


def raksa(m, T):
    seting(m, T)
    pilar_semua(m, T, utuh=True)
    u = ease(RJ - .24, RJ, T)
    a_ = ease(T_RAKSASA - .1, RJ - .30, T)
    A0, A1 = RK + V(-3.6, 8.6, 4.6), RK + V(-3.3, 13.6, 2.2)                   # kepalan terangkat
    KN = UJUNG_JARI + 1.50 * unit(V(-.12, .80, -.62))
    p = lerp(lerp(A0, A1, a_), KN, u * u) + V(0, .04, 0) * sin(60 * T) * (RJ < T < RH)
    G_.raksasa(m, RK, 0.0, (p, RK + V(4.6, 4.2 + .2 * sin(3 * T), 3.0)), T, T - RH, UJUNG_JARI + V(0, 0, -.5)) if not HL.merekam() else None
    n = ease(RJ - .42, RJ - .12, T) * (1 - ease(RH + .30, RH + .62, T))
    ln = ease(RH - .02, RH + .03, T)
    ka = lerp(V(-.30, 1.63, .15), V(-.84, 3.34, -.02), n) + n * (1 - n) * V(-1.5, -.2, .5)
    j = lerp(np.array((1, 0, 0, 0, .15)), np.array((1, .9, .8, .7, .9)), ln * (1 - ease(RH + .1, RH + .3, T)))
    zems(m, T, V(0, 0, 0), .08, "rk", ka=tuple(ka) if n > 0 else None, jari=(tuple(j), None) if n > .2 else None, arah=(V(-.05, 1, -.22), None) if n > .2 else (None, None), telapak=(V(.2, .2, -1), None) if n > .2 else (None, None), bob=-.05 * hantam(T - RJ, .5), turn=.10 * ease(RH + .3, RH + .7, T),
         rasa=dict(mata=.72, senyum=.0, lirik=(-.35 * ease(RJ - .3, RJ - .1, T) * (1 - ease(RH + .2, RH + .5, T)), .35 * ease(RJ - .3, RJ - .1, T) * (1 - ease(RH + .2, RH + .5, T)))))
    if HL.merekam():
        return
    for k in range(3):
        debu(m, V(0, .1, 0), T - RJ - .03 * k, 1.9 + .9 * k, 8, .65, .26)
    serpihan(m, T - RH, UJUNG_JARI + V(0, 1.4, -1.2), 42, 13, .85, 3, (0, 4, -7), 15, jaga=(V(0, 2.6, 0), V(0, 1.5, 0)))
    serpihan(m, T - RJ, UJUNG_JARI + V(0, .5, -.4), 12, 4, .26, 5, (0, 1, 0), 13, jaga=(V(0, 2.6, 0),))


raksa2 = raksa


@di_efek
def e_raksa(T, eye):
    c = UJUNG_JARI
    return X.cincin_suar(c, T - RJ, 5.0, X.BAJA_, .34, .04) + X.pukulan(c, T - RJ, .55, X.EMAS_, None, 18, benih=2, kilat=.30) + X.pukulan(c + V(0, .3, -.3), T - RH, 1.3, X.ES_, None, 34, benih=4, kilat=.45, laju=1.6) + X.cincin_suar(c + V(0, .4, -.6), T - RH, 11, X.ES_, .42, .04)


# ############################################################ "Then his shadow quit.": bayangan di pasir membuka mata
def pasir(m, T):
    seting(m, T)
    pilar_semua(m, T, utuh=True)
    b = ease(T_MATA - .30, T_MATA - .05, T)
    zems(m, T, V(0, 0, 0), .0, "ps", turn=.0, rasa=dict(mata=.8))
    if T > T_MATA - .30 or HL.merekam():
        cb = ease(mulai("then his shadow quit") + 1.25, mulai("then his shadow quit") + 1.5, T)
        kd_ = 1 - .95 * denyut(T_MATA + .42, T_MATA + .56, T)
        bayangan(m, T, rata=By.kupas(V(0, 0, 0), BD, 0.0), id="pb", larut=.95 * (1 - b), tepi=False, turn=.22 * sin(3.0 * (T - T_MATA)) * (1 - cb), rasa=dict(mata=1.25 * ease(T_MATA - .05, T_MATA + .10, T) * kd_ + .01, marah=.75 * cb, senyum=-.9 * cb, lirik=(1.1 * sin(5.0 * (T - T_MATA)) * (1 - cb), 0)))


pasir2 = pasir


# ############################################################ "I quit!": mengelupas dan berdiri
BY0 = BD * 1.35                                                                # tempat bayangan berdiri, tepat di belakang Zems


def _akar(m, a, b, kuat=1.0):
    """Kaki bayangan yang masih tertarik dari bawah sepatu Zems, seperti permen karet. a = kaki bayangan, b = sol Zems."""
    if HL.merekam() or kuat <= 0:
        return
    a, b = np.asarray(a, float), np.asarray(b, float)
    b = lerp(a, b, kuat)
    d = b - a
    L = np.linalg.norm(d)
    if L < .05:
        return
    d = d / L
    s = np.cross(V(0, 1, 0), d)
    u = np.linspace(0, 1, 13)
    w = .15 + .16 * (2 * u - 1) ** 2
    for dy, lebih, k in ((.030, .035, BY_TEPI), (.042, 0.0, BY_BADAN)):
        q = np.stack([a + d * L * v + s * e * (x + lebih) + V(0, dy + (.025 if abs(e) < .9 else 0), 0) for e in (-1, -.5, 0, .5, 1) for v, x in zip(u, w)]).reshape(5, 13, 3)
        n = np.broadcast_to(V(0, 1, 0), q.shape)
        for z in (1, -1):
            m.add(q[:, ::z], k, 0, n, q, False)


def _kaki_z(yaw=0.0):
    A = rot(yaw)
    return [A @ V(.19 * d, 0, .05 * d) for d in (-1, 1)]


def lepas(m, T):
    seting(m, T)
    pilar_semua(m, T, utuh=True)
    a = float(np.clip((T - T_LEPAS - .02) / .40, 0, 1))
    a = a * a * (3 - 2 * a) + .09 * denyut(T_LEPAS + .34, T_LEPAS + .66, T)
    if T > T_LEPAS + .04:
        tanpa_bayang(m)
    b = bicara(T, *U["i quit"][:2])
    lt = ease(T_LEPAS + .22, T_LEPAS + .45, T)
    zems(m, T, V(0, 0, 0), .95, "lp", turn=-.25 * ease(akhir("i quit") - .25, akhir("i quit") + .1, T), rasa=dict(mata=.78 + .22 * ease(T_LEPAS + .5, T_LEPAS + .6, T), lirik=(.60 * ease(T_LEPAS + .40, T_LEPAS + .55, T), .0)))
    bayangan(m, T, rata=By.kupas(V(0, 0, 0), BD, a), id="lb", tepi=a > .12, ka=tuple(lerp(V(-.30, 1.63, .15), V(-1.02, 3.05, .30), lt)), ki=tuple(lerp(V(.30, 1.63, .15), V(1.02, 3.05, .30), lt)), jari=("batu", "batu"), lean=-.10 * lt + .10 * b, turn=.45 * lt, rasa=dict(buka=1.0 * b, marah=.95, mata=1.15, senyum=-.5))
    if a > .5:
        for p, q in zip(_kaki_z(YB), _kaki_z(.0)[::-1]):
            _akar(m, BY0 + p * V(1, 1, 1), q)
    debu(m, BY0 * .7, T - T_LEPAS - .05, 1.8, 9, .7, .45)


# ############################################################ "You can talk?"
def berdua(m, T, id, zyaw=0.0, zrasa=None, brasa=None, akar=1.0, bo=None, byaw=None, za=None, ba=None, zo=V(0, 0, 0), utuh=True):
    """Zems dan bayangannya berdiri berdekatan; Zems tidak punya bayangan di pasir."""
    seting(m, T)
    pilar_semua(m, T, utuh=utuh)
    tanpa_bayang(m)
    bo = BY0 if bo is None else bo
    byaw = YB if byaw is None else byaw
    zems(m, T, zo, zyaw, id + "z", rasa=zrasa, **(za or {}))
    bayangan(m, T, bo, byaw, id + "b", rasa=brasa, **(ba or {}))
    if akar > 0:
        K, Z = _kaki_z(byaw), _kaki_z(zyaw)
        if np.cos(byaw - zyaw) < 0:
            Z = Z[::-1]
        for p, q in zip(K, Z):
            _akar(m, np.asarray(bo) + p, np.asarray(zo) + q, akar)


def ngomong(m, T):
    b = bicara(T, *U["you can talk"][:2])
    p = ease(T_NGOMONG - .05, T_NGOMONG + .35, T)
    berdua(m, T, "ng", .45 * p, dict(buka=.6 * b, mata=1.0, alis=.25 * p, marah=.0, lirik=(.55 * p, .05), senyum=-.02), dict(marah=.8, mata=1.0, senyum=-.6), za=dict(turn=.95 * p, bank=-.03 * p), ba=dict(ka=(-.42, 1.98, .50), ki=(.42, 1.90, .58), arah=(V(1, .15, .25), V(-1, .2, .2)), telapak=(V(0, -.3, -1), V(0, -.3, -1)), jari=("batu", "batu"), bob=.03 * sin(9 * T)))


# ############################################################ "You step on me! Every single day!"
ZY = YB + pi                                                                   # Zems menghadap bayangannya


def injak(m, T):
    b = bicara(T, *U["you step on me every single day"][:2])
    t = T - T_INJAK
    g1 = ease(.05, .22, t)
    tg = .10 * abs(sin(7.5 * t))                                               # jarinya menunjuk ke bawah berkali-kali
    berdua(m, T, "ij", ZY, dict(mata=1.0, alis=.1, marah=0, lirik=(0, .1)), dict(buka=1.05 * b, marah=.9 - .9 * ease(.9, 1.2, t), sedih=.9 * ease(.9, 1.2, t), mata=1.2, senyum=-.7, lirik=(.1 * sin(9 * t), -.3 * g1)),
           ba=dict(ka=tuple(lerp(V(-.42, 1.98, .5), V(-.55, 1.72 - 1.6 * tg, .72), g1)), jari=("tunjuk", "kertas"), arah=(V(.05, -1, .25), V(.5, .8, .3)), telapak=(V(.6, 0, -.6), V(-.5, .3, .8)), ki=tuple(lerp(V(.42, 1.9, .58), V(.95, 2.30 + .2 * b, .35), g1)), lean=.20 + .10 * b, bob=.05 * abs(sin(8 * t)), turn=-.95 + .10 * sin(6 * t)))


injak2 = injak


def sepatu(m, T):
    """Dekat ke sepatu Zems yang menginjak kaki bayangannya."""
    t = T - T_SEPATU
    tk = [.12 * abs(sin(pi * np.clip((t - q) / .22, 0, 1))) for q in (.10, .42, .74)]
    berdua(m, T, "sp", ZY, None, dict(marah=.5), ba=dict(ka=(-.10, .95 + sum(tk), 1.02), jari=("tunjuk", None), arah=(V(.02, -1, .18), None), telapak=(V(.3, 0, -1), None), lean=.55, bob=-.25))


# ############################################################ "Sorry.": Zems mundur selangkah, kaki bayangan terlepas
def maaf(m, T):
    b = bicara(T, *U["sorry"][:2])
    lk = ease(T_MAAF - .05, T_MAAF + .22, T)
    t1 = akhir("sorry") - .02
    u = float(np.clip((T - t1) / .20, 0, 1))                                    # melompat kecil ke samping, turun dari bayangannya
    zo = -BD * .75 * u + V(0, .9 * u * (1 - u), 0)
    berdua(m, T, "mf", ZY, dict(buka=.5 * b, mata=.92, alis=.35 * lk, marah=0, lirik=(0, -.75 * lk * (1 - .6 * u)), senyum=-.05), dict(marah=.7, mata=1.1, senyum=-.5, lirik=(0, -.2)), akar=1 - ease(t1 + .22, t1 + .34, T), za=dict(nod=.26 * lk * (1 - .6 * u), turn=-.52, **(dict(feet=[(zo + rot(ZY) @ V(x, .02, .03), None, rot(ZY) @ tilt(.25 * sin(pi * u))) for x in (-.17, .17)]) if u > 0 else {})), zo=zo, ba=dict(ka=(-.58, 1.52, .22), ki=(.58, 1.52, .22), arah=(V(.75, -.4, -.5), V(-.75, -.4, -.5)), telapak=(V(.2, .5, -1), V(-.2, .5, -1)), jari=("batu", "batu"), bob=-.10 * hantam(T - t1 - .3)))


# ############################################################ "Fight me!"
def tantang(m, T):
    b = bicara(T, *U["fight me"][:2])
    t = T - T_TANTANG
    u = ease(.02, .20, t)
    berdua(m, T, "tt", ZY, None, dict(buka=1.1 * b, marah=1.0, mata=1.15, senyum=-.4), akar=0, zo=-BD * 4.2, ba=dict(ka=tuple(lerp(V(-.7, 1.9, -.1), V(-.34, 2.20, 1.05), u)), jari=("tunjuk", "batu"), arah=(V(.15, .02, 1), None), telapak=(V(.3, -1, 0), None), ki=(.72, 1.62, .15), lean=-.10 + .26 * u))


# ############################################################ jentikan kembar: dua pilar tumbang
LAMBAT["jentik"] = [(T_SIAP - .2, 1), (T_JENTIK - .10, 1), (T_JENTIK, .30), (T_JENTIK + .08, .30), (T_JENTIK + .20, 1), (T_TAWA + 1, 1)]
JT, JG = waktu("jentik", T_JENTIK), waktu("jentik", T_TUMBANG)
YJ = float(np.arctan2(-14, 9))                                                 # sumbu duel sejajar dengan pasangan pilar 0 dan 1
JJ = 3.1                                                                       # jarak tiap petarung ke tengah


def kembar(m, T, fn, c=V(0, 0, 0), putar_=0.0, rz=None, rb=None, larut=0.0):
    """Gambar fn(mesh, rasa) sebagai Zems dan, diputar setengah putaran, sebagai bayangannya. fn memakai koordinat duel (Zems di sisi -z)."""
    A = rot(putar_)
    if HL.merekam():
        return fn(m, dict(BIASA, **(rz or {})))
    sub = Mesh()
    sub.materials, sub.uniforms, sub.air, sub.eye = m.materials, m.uniforms, None, A.T @ (np.asarray(m.eye, float) - c)
    fn(sub, dict(BIASA, **(rz or {})))
    tempel(m, sub, np.asarray(c, float), A)
    By.gambar(m, lambda g_: fn(g_, dict(rb or {})), larut, o=np.asarray(c, float), R=A @ RPI)


def jentik(m, T):
    seting(m, T)
    pilar_semua(m, T, "jentik")
    debu_pilar(m, T, "jentik", (0, 1))
    tanpa_bayang(m)
    n = ease(waktu("jentik", T_SIAP) + .02, JT - .18, T)
    lp = ease(JT - .015, JT + .03, T)
    mu = ease(JT + .01, JT + .22, T)

    def fn(g_, r):
        ka = lerp(V(-.30, 1.63, .15), V(-.26, 2.06, 1.02), n) + n * (1 - n) * V(-1.2, .2, .2)
        j = np.array((.10, 0, 0, 0, .55)) * (1 - lp) + np.array((1, .15, .05, 0, .2)) * lp
        return tampil(g_, T, "zems", V(0, 0, -JJ - .55 * mu), 0.0, id="jt", ka=tuple(ka) if n > 0 else None, jari=(tuple(j), None) if n > .25 else None, arah=(V(.18, .25, 1), None) if n > .25 else (None, None), telapak=(V(.6, -.7, -.1), None) if n > .25 else (None, None), lean=.05 * n - .16 * hantam(T - JT, .5), angin=.8 * hantam(T - JT, .9), rasa=r)
    kembar(m, T, fn, putar_=YJ, rz=dict(mata=.75, alis=-.3), rb=dict(marah=.8, mata=1.1, senyum=.5))
    for z in (-1, 1):
        for k in range(3):
            debu(m, rot(YJ) @ V(0, .05, z * (1.2 + 1.3 * k)), T - JT - .03 * k, 2.0 + k, 10, .8, .55)


jentik2 = jentik3 = jentik


@di_efek
def e_jentik(T, eye):
    A, t, d = rot(YJ), T - JT, []
    for z, w in ((-1, X.ES_), (1, X.UNGU_)):
        p, a_ = A @ V(.14 * -z, 2.25, z * (JJ - 1.75)), A @ V(0, 0, z)
        d += X.pukulan(p, t, .55, w, None, 18, benih=3 + z, kilat=.2) + X.cincin_suar(p - a_ * 1.2, t - .02, 2.2, w, .28, .05, a_)
        for k in range(3):                                                     # gelombang yang melewati lawan dan menghantam pilar
            d += X.cincin_suar(p - a_ * (3.5 + 3.4 * k), t - .05 - .05 * k, 3.0 + 1.6 * k, X.BAJA_, .30, .03, a_)
    return d


# ############################################################ "Ha! Same punch!" dan "Finally."
ZJ, BJ = rot(YJ) @ V(0, 0, -JJ - .55), rot(YJ) @ V(0, 0, JJ + .55)


def tawa(m, T):
    seting(m, T)
    pilar_semua(m, T)
    debu_pilar(m, T, "tawa", (0, 1))
    tanpa_bayang(m)
    b = bicara(T, *U["ha same punch"][:2])
    ha = 1 - ease(mulai("ha same punch") + .40, mulai("ha same punch") + .55, T)
    u = ease(mulai("ha same punch") + .42, mulai("ha same punch") + .60, T)
    bayangan(m, T, BJ, YJ + pi, "tw", ka=tuple(lerp(V(-.58, 1.52, .20), V(-.36, 2.16, 1.0), u)), ki=(.58, 1.52, .20), arah=(lerp(V(.75, -.4, -.5), V(.15, .1, 1), u), V(-.75, -.4, -.5)), telapak=(lerp(V(.2, .5, -1), V(.3, -1, 0), u), V(-.2, .5, -1)), jari=("tunjuk" if u > .5 else "batu", "batu"),
             lean=-.26 * ha + .16 * u, bob=.07 * abs(sin(15 * (T - T_TAWA))) * (.4 + ha), nod=-.20 * ha, rasa=dict(buka=1.1 * b, tawa=1.0 * (ha > .5), marah=.45 * u, mata=1.1, senyum=1.0))


def akhirnya(m, T):
    seting(m, T)
    pilar_semua(m, T)
    tanpa_bayang(m)
    b = bicara(T, *U["finally"][:2])
    s = ease(mulai("finally") - .05, mulai("finally") + .30, T)
    r = float(ease(T_HUNUS - .16, T_HUNUS + .20, T))
    zems(m, T, ZJ, YJ, "ak", ka="gagang" if r > 0 else None, raih=r, cabut=CELAH * ease(T_HUNUS + .18, T_HUNUS + .24, T), rasa=dict(buka=.45 * b, mata=.86, marah=.10 + .35 * r, alis=-.15, senyum=.05 + .75 * s, lirik=(.0, .05)))
    if T > T_HUNUS + .2 and not HL.merekam():
        pass


_c = lambda p, d, s=0.0, y=0.0, A=None: tuple(np.asarray(p, float) + d * -BD + s * np.cross(up, -BD) + V(0, y, 0))      # kamera terhadap garis bayangan: d ke arah matahari, s ke samping
_MB = BY0 + V(0, 2.62, 0)                                                      # muka bayangan saat berdiri
_MZ = V(0, 2.62, 0)
_J = lambda x, y, z: tuple(rot(YJ) @ V(x, y, z))
BIDIKAN_CERITA = [
    bidik("awal", [(0, (-.25, 2.0, 5.9), (.06, 2.95, 0), 56, 2), (.35, (-.23, 2.0, 5.8), (.06, 2.95, 0), 55.5, 1.5), (T_RAKSASA - .02, (.0, 2.05, 5.1), (.06, 2.98, 0), 54, -1)], "senja", (0, 0, 0), 70, .06),
    bidik("raksa", [(T_RAKSASA - .02, (2.5, .9, 6.9), (.1, 5.0, -2), 64, -5), (T_JARI - .18, (1.7, .8, 6.1), (-.1, 4.3, -2), 64, 2), *_hentak(T_JARI, (1.6, .8, 6.0), (-.1, 4.2, -2), 62, 2, (1.1, 1.3, 4.9), (-.2, 3.4, -1), 56, -4), (T_HANCUR - .02, (.7, 1.5, 4.5), (-.2, 3.25, -1), 53, -3)], "senja", (0, 0, 0), 70, .05),
    bidik("raksa2", [*_hentak(T_HANCUR, (.7, 1.5, 4.5), (-.2, 3.25, -1), 55, -3, (.4, 1.5, 6.6), (-.1, 4.2, -2), 66, 4), (T_HANCUR + .4, (.2, 1.7, 7.0), (.0, 4.0, -2), 65, 3), (T_PASIR - .02, (-.1, 2.0, 6.0), (.0, 3.1, -1), 56, 0)], "senja", (0, 0, 0), 70, .05),
    bidik("pasir", [(T_PASIR - .02, _c((0, 0, 0), 4.6, 2.2, 6.4), _c((0, .3, 0), -2.0, .3), 58, -6), (T_MATA - .1, _c((0, 0, 0), 2.6, 1.4, 7.0), _c((0, .2, 0), -4.0, .1), 54, -2), (T_LEPAS - .55, _c((0, 0, 0), -2.6, .7, 5.4), _c((0, 0, 0), -7.7, .0), 48, 3), (T_LEPAS - .02, _c((0, 0, 0), -3.4, .5, 4.6), _c((0, 0, 0), -7.9, .0), 46, 5)], "senja", (0, 0, 0), 70, .10),
    bidik("lepas", [(T_LEPAS - .02, _c((0, 0, 0), 2.9, 5.4, 1.5), _c((0, 1.5, 0), -2.3), 58, 6), (T_LEPAS + .40, _c((0, 0, 0), 2.3, 4.5, 1.8), _c((0, 2.15, 0), -1.05), 58, -4), (T_NGOMONG - .02, _c((0, 0, 0), 2.1, 3.7, 2.0), _c((0, 2.25, 0), -1.0), 58, -2)], "senja", (0, 0, 0), 70, .07),
    bidik("ngomong", [(T_NGOMONG - .02, (2.75, 2.5, 1.25), (-.10, 2.30, -.42), 52, 4), (T_NGOMONG + .5, (2.45, 2.5, 1.0), (-.10, 2.32, -.40), 50, 1), (T_INJAK - .02, (2.25, 2.5, .85), (-.08, 2.32, -.38), 49, -2)], "senja", (0, 0, 0), 70, .12),
    bidik("injak", [(T_INJAK - .02, _c(_MB, 1.85, -1.85, .12), _c(_MB, .25, .10, -.34), 56, -7), (T_INJAK + .25, _c(_MB, 1.55, -1.60, .08), _c(_MB, .25, .10, -.32), 54, 3), (T_SEPATU - .02, _c(_MB, 1.45, -1.45, .05), _c(_MB, .22, .10, -.30), 53, 5)], "senja", (0, 0, 0), 70, .07),
    bidik("sepatu", [(T_SEPATU - .02, _c((0, 0, 0), .15, 2.7, .95), _c((0, .28, 0), -.60), 46, 7), (T_MAAF - .02, _c((0, 0, 0), -.05, 2.2, .75), _c((0, .24, 0), -.62), 44, 2)], "senja", (0, 0, 0), 70, .10),
    bidik("maaf", [(T_MAAF - .02, _c((0, 0, 0), -2.5, 2.1, 2.7), _c((0, 2.1, 0), -.05, .12), 52, -5), (akhir('sorry'), _c((0, 0, 0), -2.2, 2.0, 2.55), _c((0, 2.05, 0), .05, .12), 52, 0), (T_TANTANG - .02, _c((0, 0, 0), -1.9, 2.9, 2.0), _c((0, 1.95, 0), .25, .0), 56, 2)], "senja", (0, 0, 0), 70, .10),
    bidik("tantang", [(T_TANTANG - .02, _c(_MB, 3.4, -.9, -.9), _c(_MB, 0, .1, -.35), 58, 8), (T_TANTANG + .20, _c(_MB, 2.15, -.35, -.45), _c(_MB, 0, .1, -.22), 56, -3), (T_SIAP - .02, _c(_MB, 1.95, -.25, -.40), _c(_MB, 0, .1, -.20), 54, -5)], "senja", (0, 0, 0), 70, .05),
    bidik("jentik", [(T_SIAP - .02, _J(-15.8, 1.2, 2.4), _J(0, 2.9, 0), 53, 4), (T_JENTIK - .03, _J(-14.6, 1.3, 1.2), _J(0, 2.8, 0), 51, -2)], "senja", (0, 0, 0), 70, .08),
    bidik("jentik2", [(T_JENTIK - .05, _J(.95, 2.75, -5.6), _J(-.3, 2.7, 2), 52, 3), *_hentak(T_JENTIK, _J(.95, 2.75, -5.6), _J(-.3, 2.7, 2), 52, 3, _J(1.1, 2.5, -6.8), _J(-.5, 4.1, 4), 66, -3), (T_JENTIK + .46, _J(1.15, 2.4, -7.1), _J(-.5, 4.3, 4), 66, -2)], "senja", (0, 0, 0), 70, .05),
    bidik("jentik3", [(T_JENTIK + .44, _J(-1.1, 2.4, 6.7), _J(.5, 4.3, -4), 66, 3), (T_TAWA - .02, _J(-1.15, 2.3, 7.3), _J(.5, 4.1, -4), 66, 2)], "senja", (0, 0, 0), 70, .05),
    bidik("tawa", [(T_TAWA - .02, _J(-1.6, 1.0, .6), _J(0, 2.45, 3.6), 58, -7), (T_TAWA + .6, _J(-.7, 1.35, .4), _J(0, 2.45, 3.6), 55, 2), (T_AKHIRNYA - .02, _J(-.25, 1.75, .9), _J(0, 2.5, 3.6), 52, 4)], "senja", (0, 0, 0), 70, .09),
    bidik("akhirnya", [(T_AKHIRNYA - .02, _J(.75, 2.35, -1.05), _J(0, 2.42, -3.65), 46, 3), (T_HUNUS, _J(.45, 2.35, -1.45), _J(0, 2.45, -3.65), 44, 0), (F0 - .02, _J(-.35, 2.5, -1.15), _J(-.25, 2.62, -3.65), 52, -6)], "senja", (0, 0, 0), 70, .09),
]
BIDIKAN_TUTUP = [bidik("awal9", [(T_TUTUP - .02, (1.9, 1.35, 7.9), (.10, 2.45, 0), 55, 6), (T_TUTUP + .9, (.65, 1.70, 6.8), (.08, 2.75, 0), 55.5, 4), (LAMA - .25, (-.21, 1.99, 5.94), (.06, 2.95, 0), 56, 2.2), (LAMA, (-.25, 2.0, 5.9), (.06, 2.95, 0), 56, 2), (LAMA + .3, (-.25, 2.0, 5.9), (.06, 2.95, 0), 56, 2)], "senja", (0, 0, 0), 70, .08)]


@di_efek
def e_awal(T, eye):
    return []
