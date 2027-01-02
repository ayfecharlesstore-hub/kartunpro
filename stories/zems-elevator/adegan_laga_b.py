# ############################################################ f12-f16 gerak lambat: kedua pintu terbuka, saling memunggungi, mahkota melayang
LAMBAT["punggungan"] = [(f(11.8), 1), (f(12), .55), (f(12.3), .36), (f(15.3), .36), (f(15.62), 1), *_henti(f(16), .30, .06), (F1, 1)]
wp = lambda k: waktu("punggungan", f(k))
ZS, VS = V(-.75, 0, .95), V(.35, 0, -.85)
T_LEPAS, T_SONTEK, T_PASANG, T_KENA2 = wp(12.5), wp(13.9), wp(15.35), wp(16)
DEPAN2 = [Lempar("lava", (-1.6, 1.5, 9.0), (-.75, 2.1, 3.35), T_KENA2, T_KENA2 - wp(12.1), (-1.5, 4.5, 15), (-7, 1, 2), 1.0, 0, .55), Lempar("lava", (1.6, 1.6, 10.5), (1.25, 3.4, 4.2), T_KENA2 + .03, T_KENA2 - wp(12.0), (2.5, 5, 14), (-6, 2, 2), 1.0, 1, .6)]
BELAK2 = [Lempar("hijau", (.4, 1.5, -9.0), (.45, 3.0, -4.0), T_KENA2, T_KENA2 - wp(12.1), (1.0, 4.5, -15), (7, 1, 2), 1.05, 2, .55), Lempar("ungu", (-1.8, 1.6, -10.0), (-1.1, 2.4, -4.1), T_KENA2 + .03, T_KENA2 - wp(12.0), (-3, 5, -14), (6, 2, 2), 1.0, 3, .6)]
GZ4 = Gerak("zems",
    (wp(11.7), dict(h=ZS + V(0, HZ - .04, 0), yaw=0., saku=1., r=("w", -1.0, 0, .75), l=("w", -.52, 0, 1.15))),
    (wp(13.2), dict(h=ZS + V(0, HZ - .10, .02), lean=.10)),
    (T_SONTEK - .10, dict(h=ZS + V(0, HZ - .04, .02), lean=-.12, r=("w", -1.15, .35, .55, .2))),
    (T_SONTEK, dict(h=ZS + V(0, HZ - .02, .0), lean=-.30, r=("w", -1.60, 1.30, 1.50, 1.2))),
    (T_SONTEK + .06, dict(h=ZS + V(0, HZ - .02, .0), lean=-.32, r=("w", -1.60, 1.50, 1.46, 1.3))),
    (T_SONTEK + .28, dict(h=ZS + V(0, HZ - .05, .0), lean=.02, r=("w", -1.0, 0, .75))),
    (T_KENA2 - .17, dict(h=ZS + V(0, HZ - .16, -.05), lean=.14, r=("l", -.2, -.95, -.4, -.5))),
    (T_KENA2, dict(h=ZS + V(0, HZ + .02, .28), lean=-.50, r=("w", -.75, 2.05, 2.55, 1.4))),
    (T_KENA2 + .10, dict(h=ZS + V(0, HZ + .02, .30), lean=-.52)),
    (T_KENA2 + .5, dict(h=ZS + V(0, HZ - .03, .1), lean=.03, r=("w", -1.0, 0, .9))))


def letak_mahkota(T):
    """Mahkota: terlepas dari kepala Vorg, jatuh ke kaki Zems, disontek kembali ke kepalanya."""
    a, b, c = V(.30, 5.75, -.75), V(-1.75, 1.55, 1.50), V(.28, 5.72, -.85)
    if T < T_SONTEK:
        u = float(np.clip((T - T_LEPAS) / (T_SONTEK - T_LEPAS), 0, 1))
        return lerp(a, b, u) + V(-1.0, 2.3, .6) * 4 * u * (1 - u) * .40, putaran(V(5.5, 1.5, 3.0) * u)[0]
    u = float(np.clip((T - T_SONTEK) / (T_PASANG - T_SONTEK), 0, 1))
    return lerp(b, c, u) + V(-1.0, 2.2, .9) * 4 * u * (1 - u) * .48, putaran(V(6.283, 0, 0) * (1 - u) + V(0, 0, .12) * u)[0]


def punggungan(m, T):
    seting(m, T)
    L_ = m_shot(m) != "punggungan2"
    ruang(m, "lava", 1, ("kiri", "pkiri") if L_ else ())
    ruang(m, "hutan", -1, ("kanan", "pkanan") if L_ else ())
    lift(m, depan=1.0, belakang=ease(wp(11.5), wp(12.1), T), nomor="66", tanpa=("kiri",) if L_ else ())
    if L_:
        irisan(m)
    if not HL.merekam():
        for q in DEPAN2:
            q.gambar(m, T, pi)
        for q in BELAK2:
            q.gambar(m, T, 0.0)
    zems_g(m, T, GZ4, "p2z", rasa=dict(WAJAH_K, marah=.3, lirik=(.2, .25 * ease(T_SONTEK, T_SONTEK + .1, T))))
    pk = [(T_KENA2, "ka", (-.05, 1.95, 1.06)), (T_KENA2 + .03, "ki", (.45, 1.85, .95))]
    lepas = T_LEPAS < T < T_PASANG
    MAHKOTA[0] = not lepas
    kg = ease(T_LEPAS, T_LEPAS + .06, T) * (1 - ease(T_LEPAS + .25, T_LEPAS + .45, T))
    st = hantam(T - T_PASANG, .5)
    vorg(m, T, VS, pi, "p2v", nod=.10 - .22 * kg + .12 * st, bob=-.10 - .05 * st, feet=[(VS + V(.60, 0, -.55), None), (VS + V(-.55, 0, .55), None)], rasa=dict(WAJAH_L, mata=1.05 + .3 * kg, alis=.5 * kg, buka=.55 + .3 * kg, lirik=(0, .9 * kg)), **tinju(T, pk))
    MAHKOTA[0] = True
    if lepas and not HL.merekam():
        c, R = letak_mahkota(T)
        mahkota(m, c, R @ rot(pi), SV)


punggungan2 = punggungan3 = punggungan


@di_efek
def e_punggungan(T, eye):
    t = T - T_KENA2
    a, b = V(-.75, 2.1, 2.9), V(.45, 3.1, -3.0)
    d = X.pukulan(a, t, 1.2, X.ES_, None, 34, benih=2, kilat=.5) + X.pukulan(b, t, 1.3, X.EMAS_, None, 34, benih=5, kilat=.5) + X.cincin_suar(a, t, 9, X.ES_, .4, .05, V(0, 0, 1)) + X.cincin_suar(b, t, 9, X.EMAS_, .4, .05, V(0, 0, 1))
    d += X.pukulan(V(-1.7, 1.5, 1.5), T - T_SONTEK, .45, X.EMAS_, None, 10, benih=1, kilat=.4)
    return d + X.pukulan(V(.3, 5.9, -.8), T - T_PASANG, .5, X.EMAS_, None, 12, benih=3, kilat=.4)


# ############################################################ f16-f20: pintu terbuka dan tertutup cepat di lantai-lantai ganjil
PINTU_ = [("kembang", 16.0, 17.0, "hutan", "71"), ("mandi", 17.0, 17.75, "mandi", "78"), ("kabur", 17.75, 18.5, "penjara", "13"), ("kopi", 18.5, 20.2, "kantor", "88")]


def buka_pintu(T, a, b):
    return ease(f(a) + .01, f(a) + .15, T) * (1 - ease(f(b) - .15, f(b) - .01, T))


def berdua(m, T, id, rz=None, rv=None, **a):
    """Keduanya berdiri siaga menghadap pintu depan; tidak digambar bila kamera memakai mata mereka."""
    if m_shot(m) in ("mandi_", "kabur", "kopi", "kembang_") and not HL.merekam():
        return
    zems(m, T, V(-1.25, 0, .75), .06, id + "z", rasa=dict(mata=.82, **(rz or {})))
    vorg(m, T, V(.78, 0, .10), -.05, id + "v", **{**dict(ka=SIAGA[0], ki=SIAGA[1], jari=("batu", "batu"), bob=-.08, rasa=dict(WAJAH_L, **(rv or {}))), **a})


def kembang_(m, T):
    seting(m, T)
    ruang(m, "hutan")
    lift(m, depan=buka_pintu(T, 16.0, 17.0), nomor="71")
    t1 = f(16.72)
    t = T - t1
    if not HL.merekam():
        u = ease(f(16.05), t1, T)
        c = lerp(V(1.4, 5.0, 10.5), V(.50, 3.3, 5.6), u) if t < 0 else V(.50, 3.3, 5.6) + V(1.2, 3.2, 8) * (1 - exp(-7 * t)) * .8
        kembang(m, V(2.2, -.5, 11.5), c, rot(pi + .05) @ tilt(.15 * (1 - u) - 1.1 * (1 - exp(-7 * max(0, t)))) @ roll(6 * min(.4, max(0, t))), 1.75)
    berdua(m, T, "km", **tinju(T, [(t1, "ka", (-.05, 1.95, 1.06))]))


@di_efek
def e_kembang_(T, eye):
    c = V(.6, 3.2, 3.0)
    return X.pukulan(c, T - f(16.72), 1.1, X.MAWAR_, None, 30, benih=8, kilat=.5) + X.cincin_suar(c, T - f(16.72), 8, X.HIJAU_, .35, .05)


def mandi_(m, T):
    """Penghuni kamar mandi menjerit dan melempar bebek karet; mengenai dahi Vorg."""
    seting(m, T)
    ruang(m, "mandi")
    lift(m, depan=buka_pintu(T, 17.0, 17.75), nomor="78")
    t0, t1 = f(17.28), f(17.52)
    if not HL.merekam():
        o = V(.1, 0, 7.6)
        k = .06 * sin(44 * T)
        if m_shot(m) != "mandi_2":
            setan(m, o + V(k, 2.45, 0), rot(pi), "biru", .92, 1, (-.95, .85, .6) if T > t0 else (-.9, 1.5, .1), (.95, .85, .6), (-.4, -1.0, .1), (.4, -1.0, .1))
        if m_shot(m) != "mandi_2":
            tabur(m, bak_(), o, eye3)
            bola(m, o + V(k, 3.30, 0), V(.72, .34, .68), CAT, eye3, .04, 7, 19, 11)                              # topi mandi
        d0, d1 = o + V(.9, 3.5, -.6), V(.72, 5.15, 1.75)
        u = (T - t0) / (t1 - t0)
        if 0 < u < 1:
            bebek(m, lerp(d0, d1, u) + V(0, .5 * sin(pi * u), 0), rot(9 * u) @ tilt(7 * u), 1.5)
        elif u >= 1:
            t = T - t1
            bebek(m, d1 + V(-1.4, 3.2, 3.2) * t - V(0, 9 * t * t, 0), tilt(11 * t), 1.5)
    kn = hantam(T - t1, .5)
    berdua(m, T, "md", rz=dict(alis=.5, marah=0, lirik=(0, .0)), rasa=dict(mata=1.3 - .9 * kn, buka=.3 + .4 * kn, marah=0, alis=.9, senyum=-.3), nod=-.25 * kn)


@di_efek
def e_mandi_(T, eye):
    return X.pukulan(V(.72, 5.0, 1.45), T - f(17.52), .45, X.EMAS_, None, 12, benih=2, kilat=.4)


def kabur(m, T):
    """Lantai 13 lagi: penghuninya melihat siapa yang datang, lalu lari."""
    seting(m, T)
    ruang(m, "penjara")
    lift(m, depan=buka_pintu(T, 17.75, 18.5), nomor="13", papan=1)
    if not HL.merekam():
        t = max(0.0, T - f(17.98))
        for j, (x, z, n) in enumerate(((-1.9, 7.9, "hijau"), (2.0, 8.2, "ungu"), (.1, 8.6, "jingga"), (-3.8, 9.6, "ungu"), (3.9, 9.9, "hijau"))):
            a = sin(26 * T + 2 * j)
            lari = 26 * t * t + 2 * t
            yw = pi + (pi if t > .04 * j else 0) * 1.0
            setan(m, V(x * (1 + .5 * t), 1.5 + .22 * abs(a) + .5 * max(0, .06 - abs(t - .05)) * 8, z + lari), rot(yw), n, 1.0, 1, (-1.0, 1.35, .35 + .3 * a), (1.0, 1.35, .35 - .3 * a), (-.42, -1.35 + .3 * max(0, a), .6 * a), (.42, -1.35 + .3 * max(0, -a), -.6 * a))
    berdua(m, T, "kb")


def kopi(m, T):
    """Satu ketuk sunyi: penghuni kantor dengan kopinya."""
    seting(m, T)
    ruang(m, "kantor")
    lift(m, depan=buka_pintu(T, 18.5, 20.2), nomor="88")
    u = ease(f(19.25), f(19.5), T)
    if not HL.merekam():
        setan(m, V(.05, 1.52, 7.2), rot(pi), "kantor", 1.05, 2, tuple(lerp(V(-1.05, -.05, .85), V(-.86, .22, .98), u)), (1.02, -.75, .25), cangkir=True) if m_shot(m) == "kopi" else None
    berdua(m, T, "kp", rz=dict(lirik=(.1, 0), alis=-.1), rasa=dict(mata=1.0, marah=.1, buka=0, senyum=-.1), nod=.0)


kopi2 = kopi


# ############################################################ f20-f24: mata raksasa di lantai 99; satu pukulan bersama
LAMBAT["raksasa_"] = [(f(20), 1), (f(22.2), 1), (f(22.35), .40), (f(22.8), .45), (f(22.9), 1), *_henti(f(23), .25, .08), (F1, 1)]
wr = lambda k: waktu("raksasa_", f(k))
RKS = V(.2, 7.2, 11.5)
T_R = wr(23)


def raksasa_(m, T):
    seting(m, T)
    s_ = m_shot(m)
    smp = s_ == "raksasa_3"
    ruang(m, "balai", tanpa=("kiri", "pkiri") if smp else ())
    gc = .07 * hantam(T - wr(21), .8) * sin(60 * T)
    lift(m, V(gc, gc * .6, 0), depan=ease(f(20.2), f(20.5), T) * (1 - ease(wr(23.62), wr(23.95), T)), nomor="99", tanpa=("kiri",) if smp else ())
    if smp:
        irisan(m, 12.2)
    t = T - T_R
    if not HL.merekam():
        cm = ease(wr(20.3), wr(20.9), T)
        c = RKS + V(0, .12 * sin(3 * T), 2.5 * (1 - cm)) if t < 0 else RKS + V(0, 2.0 * t, 30 * t) - V(0, 3.5 * t * t, 0)
        raksasa(m, c, rot(pi) @ tilt(.10 if t < 0 else -min(1.3, 2.2 * t)), 0 if t < 0 else 1)
        a = ease(wr(20.6), wr(21), T)                                          # tangannya menutup pintu, lalu mengepal
        kp = ease(wr(21.2), wr(21.7), T)
        mu = ease(wr(21.7), wr(22.2), T) * (1 - ease(wr(22.55), wr(22.98), T))
        g0 = lerp(V(6.5, 9.5, 9.0), V(.2, 3.3, 4.9 + 3.6 * mu), a)
        if t > 0:
            g0 = g0 + V(.5, 1.5, 24) * t
        if s_ == "raksasa_2":
            g0 = g0 + V(30, 0, 30)
        if s_ != "raksasa_4":                                                 # kamera di depan pintu: lengannya sudah terlempar, jangan melintas di lensa
            tangan_raksasa(m, c + V(-4.8, -2.2, 1.0) * V(-1, 1, 1), g0, np.column_stack((V(1, 0, 0), V(0, 1, 0), V(0, 0, 1))) @ rot(pi) @ tilt(-.15 * kp), kp if t < 0 else 1 - ease(0, .15, t), 1.15)
        for s in (-1, 1):
            serpihan(m, t - .75, V(s * 9, 7, 30), 20, 9, .8, 4 + s, (0, 3, -3), 13)
    ln = ease(wr(21.35), wr(21.55), T) * (1 - ease(wr(21.9), wr(22.05), T))    # saling melirik
    an = ease(wr(22.05), wr(22.5), T)
    kn = ease(wr(22.82), wr(22.99), T)
    kb = ease(wr(23.25), wr(23.6), T)                                          # melompat masuk lagi sebelum pintu tertutup
    mj = ease(wr(21.75), wr(22.1), T) * (1 - kb)
    lp = V(0, .55 * sin(pi * ease(wr(22.72), wr(23.1), T)) + .5 * sin(pi * kb), 1.55 * mj + .95 * kn * (1 - kb))
    kn = kn * (1 - kb)
    an = an * (1 - kb)
    z0 = V(-1.15, 0, .95) + lp
    ps = lambda A_, B_, C_: tuple(lerp(lerp(V(*A_), V(*B_), an), V(*C_), kn))
    if s_ == "raksasa_" and not HL.merekam():
        return
    zems(m, T, z0, .05, "r1z", ka=ps((-.30, 1.63, .15), (-.80, 1.75, -.45), (-.02, 2.35, .98)) if an > 0 else None, jari=("batu", None), arah=(V(0, 0, 1), None) if an > .3 else (None, None), telapak=(V(0, -1, 0), None) if an > .3 else (None, None), lean=-.10 * an + .42 * kn, turn=.45 * ln - .40 * an + .62 * kn, nod=-.12 * (1 - kn), rasa=dict(WAJAH_K, lirik=(.8 * ln, .6 * ln), senyum=.04 + .25 * ln))
    v0 = V(.80, 0, .40) + lp * 1.0
    vorg(m, T, v0, -.03, "r1v", ka=ps((-.62, 1.95, .78), (-.90, 1.85, -.40), (-.15, 2.0, 1.06)), ki=(.62, 1.75, .60), jari=("batu", "batu"), lean=.05 - .08 * an + .34 * kn, turn=-.40 * ln - .42 * an + .70 * kn, nod=-.18 * (1 - ln) * (1 - kn) + .22 * ln, rasa=dict(WAJAH_L, mata=1.2 - .15 * an, lirik=(-.7 * ln, -.7 * ln), buka=.9 * max(an, .25 * (1 - ln))))


raksasa_2 = raksasa_3 = raksasa_


@di_efek
def e_raksasa_(T, eye):
    c = V(.05, 3.3, 4.6)
    t = T - T_R
    return X.pukulan(c, t, 2.4, X.ES_, None, 44, benih=6, kilat=.5, laju=1.8) + X.pukulan(c, t, 1.9, X.EMAS_, None, 40, benih=9, kilat=.4, laju=1.6) + X.cincin_suar(c, t, 20, X.ES_, .5, .05, V(0, 0, 1)) + X.cincin_suar(c, t - .05, 28, X.EMAS_, .55, .03, V(0, 0, 1)) + X.ledakan_(V(0, 6, 38), t - .80, 6, T, False, 3, True, .2)


_dp = lambda n, a, b, x=0.0: bidik(n, [(f(a), (x - .55, 2.2, 8.6), (-.18, 3.25, .5), 60, 4 if x > 0 else -4), (f(b), (x - .45, 2.3, 8.0), (-.18, 3.30, .5), 58, 2 if x > 0 else -2)], "dalam")
_bl = lambda n, a, b, y=2.4: bidik(n, [(f(a), (-.45, 3.3, -1.75), (.05, y, 6), 66, 3), (f(b), (-.40, 3.2, -1.2), (.05, y, 6), 62, 1)], "dalam_")
BIDIKAN_LAGA_B = [
    bidik("punggungan", [(f(12), (-13.0, 2.3, 1.6), (0, 3.2, .1), 60, -4), (f(13.7), (-10.6, 2.0, -.4), (0, 3.35, .05), 60, 0)], "samping2"),
    bidik("punggungan2", [(f(13.7), (1.1, 1.0, 6.2), (-.60, 3.0, .6), 60, -5), (f(15.0), (.8, 1.2, 5.8), (-.35, 3.8, .3), 60, -2)], "dalam"),
    bidik("punggungan3", [(f(15.0), (-12.0, 1.8, -.3), (0, 3.2, .1), 61, 3), (f(16), (-10.9, 1.7, .3), (0, 3.2, .1), 61, 0), (f(16.3), (-12.2, 1.8, .2), (0, 3.2, .1), 64, -2)], "samping2"),
    bidik("kembang_", [(f(16.3), (-.10, 3.2, 1.5), (.40, 3.35, 7), 64, 4), (f(16.72), (.05, 3.15, 1.4), (.45, 3.3, 7), 62, 1)], "dalam_"),
    bidik("kembang_2", [(f(16.72), (-1.9, 2.1, 6.4), (.40, 3.5, .8), 60, -5), (f(17), (-1.6, 2.1, 6.9), (.35, 3.5, .8), 62, -2)], "dalam"),
    bidik("mandi_", [(f(17), (-.20, 3.0, -.9), (.05, 2.7, 7.6), 58, 3), (f(17.42), (-.15, 3.0, 1.3), (.05, 2.6, 7.6), 58, 1)], "dalam_"),
    bidik("mandi_2", [(f(17.42), (-.25, 2.7, 7.4), (-.18, 3.45, .5), 60, -3), (f(17.75), (-.22, 2.8, 6.8), (-.15, 3.5, .5), 60, -1)], "dalam"),
    bidik("kabur", [(f(17.75), (-.20, 3.0, -.9), (.05, 2.2, 7.6), 58, -3), (f(18.5), (-.15, 3.0, 1.2), (.05, 2.0, 9), 58, 0)], "dalam_"),
    bidik("kopi", [(f(18.5), (-.20, 2.6, -.9), (.0, 2.05, 6), 54, 0), (f(19.2), (-.15, 2.5, .6), (.0, 2.0, 6), 50, 0)], "dalam_"),
    bidik("kopi2", [(f(19.2), (-.40, 2.5, 7.0), (-.30, 3.30, .5), 60, 0), (f(20.2), (-.38, 2.55, 6.8), (-.30, 3.32, .5), 60, 0)], "dalam"),
    bidik("raksasa_", [(f(20.2), (-.20, 2.6, -.9), (.15, 5.6, 11), 64, 5), (f(21), (-.1, 2.3, 2.0), (.15, 6.6, 11), 66, 2), (f(21.3), (-.1, 2.3, 1.4), (.15, 5.2, 9), 64, 0)], "dalam_"),
    bidik("raksasa_2", [(f(21.3), (-.50, 2.2, 7.3), (-.25, 3.35, .5), 60, -4), (f(22.35), (-.45, 2.3, 7.5), (-.22, 3.40, .5), 60, 0)], "dalam"),
    bidik("raksasa_3", [(f(22.35), (-14.4, 2.2, 5.0), (0, 4.4, 4.7), 64, 4), (f(23.05), (-14.0, 2.1, 5.2), (0, 4.5, 5.0), 64, 2), (f(23.55), (-14.4, 3.2, 4.6), (0, 5.0, 9), 66, 0)], "samping2", (0, 0, 4), 26),
    bidik("raksasa_4", [(f(23.55), (-.55, 2.4, 9.0), (-.10, 3.3, .5), 60, 3), (F1 + .35, (-.45, 2.4, 8.4), (-.10, 3.3, .5), 60, 0)], "dalam"),
]
raksasa_4 = raksasa_
kembang_2 = kembang_
mandi_2 = mandi_
