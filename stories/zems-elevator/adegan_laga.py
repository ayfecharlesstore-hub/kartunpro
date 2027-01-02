# ############################################################ AKSI 1: satu tim, tiap beberapa ketuk pintunya terbuka di lantai lain
def tinju(T, kunci, dasar=SIAGA):
    """Tangan Vorg: kunci = (detik kena, 'ka'|'ki', titik kena). Ancang-ancang, kena, kembali."""
    ka, ki, tr, ln = V(*dasar[0]), V(*dasar[1]), 0.0, .10
    for t, s, p in kunci:
        d = T - t
        a = ease(-.24, -.10, d) * (1 - ease(-.10, -.015, d))
        h = ease(-.10, -.005, d) * (1 - ease(.06, .26, d))
        g_ = -1 if s == "ka" else 1
        x = lerp(lerp(V(*dasar[0 if s == "ka" else 1]), V(.85 * g_, 1.85, -.25), a), V(*p), h)
        if a > 0 or h > 0:
            if s == "ka":
                ka = x
            else:
                ki = x
            tr += g_ * (.45 * a - .42 * h)
            ln += .16 * h - .06 * a
    return dict(ka=tuple(ka), ki=tuple(ki), turn=tr, lean=ln, jari=("batu", "batu"))


def kamera_goyang(t, kuat=.05):
    return 1 + kuat * hantam(t)


def m_shot(m):
    return getattr(m, "shot", "") or ""


class Geser:
    """Gerak yang seluruhnya digeser d(T) di dunia."""

    def __init__(s, g_, d):
        s.g, s.d = g_, d

    def __call__(s, T):
        h, R, kk, *x = s.g(T)
        d = s.d(T)
        return (h + d, R, [(p + d, q) for p, q in kk], *x)


# ------------------------------------------------------------ f0-f5: lantai 13
def maju13(T):
    """Keduanya bertarung selangkah di luar lift, lalu melompat masuk sebelum pintunya tertutup."""
    return V(0, .30 * sin(pi * ease(f(4.1), f(4.62), T)), .95 * ease(F0 - .1, F0 + .2, T) * (1 - ease(f(4.1), f(4.62), T)))


ZB = V(-1.25, 0, 1.55)
GZ1 = Gerak("zems",
    (F0 - .3, dict(h=ZB + V(0, HZ, 0), yaw=0., saku=1., r=("w", -1.46, 0, 1.4), l=("w", -1.05, 0, 1.65))),
    (f(1) - .26, dict(h=ZB + V(0, HZ - .14, -.10), lean=.16, r=("l", -.2, -.95, -.40, -.5))),
    (f(1), dict(h=ZB + V(0, HZ + .02, .25), lean=-.50, r=("w", -1.25, 2.05, 2.75, 1.4))),
    (f(1) + .08, dict(h=ZB + V(0, HZ + .02, .28), lean=-.52)),
    (f(1) + .34, dict(h=ZB + V(0, HZ - .05, .25), lean=.05, r=("w", -1.50, 0, 1.75))),
    (f(3) - .26, dict(h=ZB + V(0, HZ - .16, .20), yaw=-.5, lean=.12)),
    (f(3), dict(h=ZB + V(0, HZ + .05, .55), yaw=.35, lean=-.40, r=("l", -.17, -1.25, -.1, 0), l=("w", -1.15, 1.75, 3.05, 1.35))),
    (f(3) + .10, dict(h=ZB + V(0, HZ + .05, .58), yaw=.40)),
    (f(3.5), dict(h=ZB + V(0, HZ - .10, .35), yaw=.0, lean=.10, l=("w", -1.0, 0, 2.2), r=("w", -1.5, 0, 1.7))),
    (f(4) - .20, dict(h=ZB + V(0, HZ + .65, .45), lean=.25, r=("l", -.2, -.75, .25, .2), l=("l", .2, -.65, .15, .2))),
    (f(4), dict(h=ZB + V(0, HZ + .85, .95), lean=-.45, r=("w", -1.35, 2.85, 3.40, 1.35), l=("w", -1.05, 2.60, 3.40, 1.35))),
    (f(4) + .08, dict(h=ZB + V(0, HZ + .85, .92), lean=-.48)),
    (f(4) + .34, dict(h=ZB + V(0, HZ + .1, .05), lean=.20, r=("l", -.2, -1.05, .15, 0), l=("l", .2, -1.0, .10, 0))),
    (f(4) + .46, dict(h=ZB + V(0, HZ - .18, -.10), lean=.15, r=("w", -1.46, 0, 1.45), l=("w", -1.05, 0, 1.65))),
    (f(5.6), dict(h=ZB + V(0, HZ, -.15), lean=.0)))
L13 = [Lempar("hijau", (-2.0, 1.5, 8.2), (-1.25, 2.1, 3.65), f(1), .50, (-1.5, 4.5, 15), (-7, 1, 2)),
       Lempar("ungu", (.9, 1.5, 8.5), (.55, 3.0, 4.35), f(2), .52, (1.0, 3.0, 15), (-5, 4, 2), 1.05, 1),
       Lempar("hijau", (2.6, 1.5, 8.0), (1.55, 2.9, 4.3), f(2.5), .50, (4.5, 3.5, 13), (-6, -3, 2), .95, 2),
       Lempar("jingga", (-2.2, 1.6, 9.0), (-1.15, 1.9, 3.95), f(3), .52, (-3, 5, 14), (-8, 1, 1), 1.05, 3),
       Lempar("ungu", (1.6, 1.5, 8.6), (.60, 3.0, 4.35), f(3.5), .50, (1.0, 5.0, 15), (-6, 2, 3), 1.0, 4),
       Lempar("hijau", (-1.4, 1.5, 9.4), (-1.20, 2.9, 4.35), f(4), .52, (-.6, 4.5, 16), (-7, 0, 2), 1.1, 5)]
for _q in L13:
    _q.p = _q.p + V(0, 0, .95)
P13 = [(f(2), "ka", (-.10, 1.92, 1.05)), (f(2.5), "ki", (.25, 1.90, 1.05)), (f(3.5), "ka", (-.10, 1.92, 1.05)), (f(4.5), "ki", (.66, 1.75, .95))]
VB = V(.85, 0, 1.35)


def satu(m, T):
    seting(m, T)
    samping = m_shot(m) == "satu3"
    d = maju13(T)
    ruang(m, "penjara", tanpa=("kiri", "pkiri") if samping else ())
    lift(m, depan=1 - ease(f(4.45), f(4.95), T), nomor="13", papan=1, tanpa=("kiri",) if samping else ())
    if samping:
        irisan(m)
    if not HL.merekam():
        gerombol(m, T, lewat=(0, 1, 2, 4, 5), maju=-.9, teriak=.8)
        for q in L13:
            q.gambar(m, T)
    zems_g(m, T, Geser(GZ1, maju13), "s1z", rasa=dict(WAJAH_K, marah=.35))
    vorg(m, T, VB + d, .0, "s1v", bob=-.10 + .03 * sin(2 * pi * (T - F0) / B), feet=[(VB + d + V(-.55, 0, .25), None), (VB + d + V(.60, 0, -.45), None)], rasa=dict(WAJAH_L), **tinju(T, P13))


satu2 = satu3 = satu


@di_efek
def e_satu(T, eye):
    d = []
    for i, q in enumerate(L13):
        w = X.ES_ if i in (0, 3, 5) else X.EMAS_
        d += X.pukulan(q.p - V(0, 0, .75), T - q.t1, .62, w, None, 18, benih=i, kilat=.45) + X.cincin_suar(q.p, T - q.t1, 4.5, w, .28, .05)
    return d


# ------------------------------------------------------------ f5-f9: lantai es; yeti raksasa dan boling
YT = V(.45, 3.1, 6.3)
LAMBAT["es_"] = [(f(4.9), 1), (f(6.9), 1), *_henti(f(7), .30, .07), (f(7.5), 1), (F1, 1)]
we = lambda k: waktu("es_", f(k))


def es_(m, T):
    seting(m, T)
    ruang(m, "es", tanpa=("kiri", "pkiri"))
    lift(m, depan=ease(f(5.05), f(5.45), T), nomor="37", tanpa=("kiri",))
    irisan(m)
    t = T - we(7)
    au = ease(we(5.7), we(5.95), T) * (1 - ease(we(6.55), we(6.8), T))          # mengaum
    dd = ease(we(6.55), we(6.82), T) * (1 - ease(we(6.86), we(7.0), T))         # Vorg menarik kepala, lalu menyeruduk
    hd = ease(we(6.84), we(7.0), T) * (1 - ease(we(7.2), we(7.7), T))
    if not HL.merekam():
        if t <= 0:
            a = sin(4 * T)
            setan(m, YT + V(.04 * sin(40 * T) * au, .08 * a, .5 * (1 - ease(we(5.3), we(5.9), T)) - .15 * au), rot(pi) @ tilt(-.16 * au + .10), "yeti", 2.05, 0, (-1.15, .9 + .45 * au, .55), (1.15, .9 + .45 * au, .55), (-.42, -1.45, .1), (.42, -1.45, .1))
        else:
            terpental(m, YT + V(0, 3.0, 15) * t - V(0, 7 * t * t, 0) * (t < .9), putaran(V(-3.2, .4, 0) * t)[0] @ rot(pi) @ tilt(-.3), "yeti", 2.05)
    zems(m, T, ZB + V(-.1, 0, 1.25) * V(1, 1, ease(f(5.15), f(5.55), T)), .10, "e1z", angin=2.6 * au, turn=.25, nod=-.22, rasa=dict(mata=.70 - .30 * au, marah=.1, lirik=(.4, .5)))
    ve = VB + V(0, 0, 1.3 * ease(f(5.15), f(5.55), T))
    vorg(m, T, ve + V(0, 0, -.55 + .55 * hd), .0, "e1v", ka=tuple(lerp(V(*SIAGA[0]), V(-.95, 1.5, -.35), max(dd, hd))), ki=tuple(lerp(V(*SIAGA[1]), V(.95, 1.5, -.35), max(dd, hd))), jari=("batu", "batu"), lean=.06 - .34 * dd + .62 * hd, nod=-.30 * dd + .42 * hd, bob=-.08 - .1 * hd, feet=[(ve + V(-.55, 0, .25), None), (ve + V(.60, 0, -.75), None)], rasa=dict(WAJAH_L, buka=.5 + .5 * hd))


es_2 = es_


@di_efek
def e_es_(T, eye):
    c = V(.85, 5.0, 4.65)
    d = X.pukulan(c, T - we(7), 1.25, X.EMAS_, None, 30, benih=2, kilat=.5) + X.cincin_suar(c, T - we(7), 11, X.BAJA_, .4, .05)
    for j in range(3):
        d += X.garis_laju(V(.45, 3.0, 5.6), V(-.6, 2.8, -3), T - we(5.9) - .22 * j, X.BAJA_, 2.0, 26, .30, j)
    return d


# boling: Vorg melempar Zems, tujuh yeti kecil tersapu
LAMBAT["boling"] = [(f(7.3), 1), (f(8.25) - .02, 1), (f(8.25) + .04, .28), (f(8.25) + .16, .28), (f(8.25) + .28, 1), (F1, 1)]
TBL = waktu("boling", f(8.25))
TLP = f(7.62)
PIN = [(0, 11.5), (-1.15, 13.4), (1.15, 13.4), (-2.3, 15.3), (0, 15.3), (2.3, 15.3)]


def _bola_z(T):
    """Pinggul Zems saat dilempar: dari tangan Vorg, lurus menembus barisan."""
    u = (T - TLP) / (TBL - TLP)
    return V(.25 * min(1, u) - .25, 2.15 + .55 * sin(pi * np.clip(u, 0, 1)) - .55 * np.clip(u, 0, 1), lerp(2.9, 10.3, u) if u < 1 else 10.3 + 11 * (T - TBL))


GZB = Gerak("zems", (TLP - .5, dict(h=(-.35, 2.0, 1.5), yaw=0., lean=-1.05, saku=1., r=("l", -.13, -1.25, .05, -.2), l=("l", .13, -1.15, .18, -.2))), (TLP - .12, dict(h=(-.35, 2.15, .9), lean=-1.15)), (TLP, dict(h=_bola_z(TLP), lean=-1.30)), *[(TLP + k * (TBL - TLP), dict(h=_bola_z(TLP + k * (TBL - TLP)), lean=-1.05)) for k in (.33, .66, 1.0)], (TBL + .5, dict(h=_bola_z(TBL + .5), lean=-.95)))


def boling(m, T):
    seting(m, T)
    ruang(m, "es", tanpa=("kiri", "pkiri") if m_shot(m) == "boling" else ())
    lift(m, depan=1.0, nomor="37", tanpa=("kiri",) if m_shot(m) == "boling" else ())
    if m_shot(m) == "boling":
        irisan(m)
    a = ease(TLP - .30, TLP - .10, T) * (1 - ease(TLP - .10, TLP + .01, T))
    l_ = ease(TLP - .10, TLP + .01, T)
    vorg(m, T, V(.55, 0, .7), .0, "blv", ka=tuple(lerp(lerp(V(-.55, 1.35, .75), V(-.62, 1.55, .25), a), V(-.45, 1.75, 1.05), l_)), ki=tuple(lerp(V(.45, 1.3, .8), V(.55, 1.7, .9), l_)), jari=("kertas", "kertas"), lean=-.08 * a + .26 * l_, turn=-.28 * a + .22 * l_, feet=[(V(.0, 0, .1), None), (V(1.1, 0, 1.3), None)], rasa=dict(WAJAH_L))
    zems_g(m, T, GZB, "blz", rasa=dict(WAJAH_K, mata=.78, marah=.1), angin=1.5 * ease(TLP, TLP + .1, T))
    if HL.merekam():
        return
    for j, (x, z) in enumerate(PIN):
        t = T - TBL - .035 * (z - 11.5)
        c = V(x, 1.35, z + .3)
        if t <= 0:
            q = ease(TLP, TLP + .15, T)
            setan(m, c + V(.03 * sin(40 * T + j), 0, 0), rot(pi), "yeti", .92, 1, (-1.0, .2 + 1.0 * q, .5), (1.0, .2 + 1.0 * q, .5))
        else:
            k = np.sign(x) if x else (-1) ** j * .3
            terpental(m, c + V(5.0 * k + 1.5 * x, 7.5 + j % 3, 6 - j % 2) * t - V(0, 6.5 * t * t, 0), putaran(V(-5, 2.0 * k, 4.5 * k) * t)[0] @ rot(pi), "yeti", .92)


boling2 = boling


@di_efek
def e_boling(T, eye):
    c = V(0, 1.9, 11.0)
    t = T - TBL
    return X.pukulan(c, t, 1.5, X.ES_, .0, 40, benih=5, kilat=.5, laju=1.6) + X.cincin_suar(c, t, 13, X.ES_, .45, .05) + X.garis_laju(V(0, 2.2, 3), V(0, 2.0, 12), T - TLP, X.ES_, .9, 30, .30, 3)


# ------------------------------------------------------------ f9-f12: lantai lava
BOLA = [(f(9.75), -1.25, "z"), (f(10.5), .80, "v")]
LAVA = [Lempar("lava", (.8, 1.5, 11.0), (.75, 3.0, 4.35), f(11), .50, (.4, 3.5, 15), (-6, 2, 2), 1.05, 1), Lempar("lava", (-2.2, 1.5, 11.0), (-1.2, 2.0, 3.85), f(11.5), .52, (-3.5, 4.5, 14), (-7, 1, 3), 1.0, 2)]
PLV = [(f(10.5), "ki", (.05, 2.05, 1.02)), (f(11), "ka", (-.10, 1.92, 1.05))]
GZ3 = Gerak("zems",
    (f(8.8), dict(h=ZB + V(0, HZ, -.2), yaw=0., saku=1., r=("w", -1.46, 0, 1.2), l=("w", -1.05, 0, 1.45))),
    (f(9.75) - .24, dict(h=ZB + V(0, HZ - .12, -.3), lean=.14, r=("l", -.2, -.95, -.45, -.6))),
    (f(9.75), dict(h=ZB + V(0, HZ + .02, .05), lean=-.48, r=("w", -1.25, 2.2, 2.55, 1.4))),
    (f(9.75) + .09, dict(h=ZB + V(0, HZ + .02, .07), lean=-.50)),
    (f(9.75) + .36, dict(h=ZB + V(0, HZ - .03, .05), lean=.04, r=("w", -1.48, 0, 1.5))),
    (f(11.5) - .26, dict(h=ZB + V(0, HZ - .15, .05), yaw=.5, lean=.10)),
    (f(11.5), dict(h=ZB + V(0, HZ + .05, .40), yaw=-.45, lean=-.42, r=("w", -1.20, 1.90, 2.95, 1.35), l=("l", .17, -1.25, -.1, 0))),
    (f(11.5) + .1, dict(h=ZB + V(0, HZ + .05, .42), yaw=-.50)),
    (f(12.4), dict(h=ZB + V(0, HZ - .05, .15), yaw=.0, lean=.05, r=("w", -1.5, 0, 1.4), l=("w", -1.0, 0, 1.8))))


def bola_api(m, c, T, r=.55):
    for i, k in enumerate((1.0, .72, .45)):
        m.ball(c + V(.05 * sin(20 * T + i), 0, .0), r * k * (1.0 + .06 * sin(31 * T + i)), NYALA_K, (1, 0, 3)[i], n=15, m=11) if i == 0 else None
    bola(m, c, r * .92, NYALA_K, eye3, .05, 0, 17, 12)


def lava_(m, T):
    seting(m, T)
    ruang(m, "lava")
    lift(m, depan=ease(f(8.95), f(9.3), T), nomor="54")
    if not HL.merekam():
        for t1, x, _ in BOLA:
            u = (T - t1) / .55
            if -1 < u < 1.3:
                p = V(x, 2.55, 3.05)
                q = lerp(V(x * 2.2, 3.4, 13.5), p, 1 + u) + V(0, 1.6 * sin(pi * (1 + u)), 0) if u < 0 else p + V(x * .8, 2.2, 13) * u * .8
                bola_api(m, q, T)
        for q in LAVA:
            q.gambar(m, T)
        for j, (x, z) in enumerate(((-3.2, 12.5), (3.0, 12.0), (0, 14.5), (-4.5, 15), (4.4, 15.5))):
            serbu(m, T, V(x, 1.5 + .2 * abs(sin(6 * T + j)), z), pi, "lava", 1.05, j)
    dm = lambda T: V(0, 0, -1.45 * (1 - ease(f(8.98), f(9.34), T)))                 # maju bersama pintu yang terbuka
    vb = VB + dm(T)
    zems_g(m, T, Geser(GZ3, dm), "l1z", rasa=dict(WAJAH_K, marah=.35))
    vorg(m, T, vb, .0, "l1v", bob=-.10, feet=[(vb + V(-.55, 0, .25), None), (vb + V(.60, 0, -.45), None)], rasa=dict(WAJAH_L), **tinju(T, PLV))


lava_2 = lava_3 = lava_


@di_efek
def e_lava_(T, eye):
    d = []
    for i, (t1, x, s) in enumerate(BOLA):
        d += X.pukulan(V(x, 2.55, 3.0), T - t1, .8, X.API_, None, 24, benih=i, kilat=.45)
    for i, q in enumerate(LAVA):
        d += X.pukulan(q.p - V(0, 0, .75), T - q.t1, .75, X.API_, None, 24, benih=3 + i, kilat=.45) + X.cincin_suar(q.p, T - q.t1, 5, X.EMAS_, .28, .05)
    return d


BIDIKAN_LAGA = [
    bidik("satu", [(F0 - .16, (2.3, 1.7, 9.0), (-.35, 2.7, 1.9), 62, 5), (f(1), (1.9, 1.5, 8.0), (-.55, 2.6, 2.1), 60, 2), (f(1.45), (1.9, 1.6, 8.3), (-.30, 2.7, 2.1), 62, 0)], "dalam"),
    bidik("satu2", [(f(1.45), (-2.7, 1.25, 9.4), (.05, 3.1, 2.3), 62, -6), (f(2.5), (-2.3, 1.35, 8.8), (.10, 3.2, 2.3), 62, -3), (f(2.9), (-2.1, 1.4, 9.1), (.05, 3.1, 2.3), 62, 0)], "dalam"),
    bidik("satu3", [(f(2.9), (-7.9, 2.0, 4.3), (0, 2.9, 3.4), 66, 4), (f(4), (-7.6, 1.9, 4.2), (0, 3.1, 3.3), 66, 2), (f(5), (-7.9, 2.1, 2.0), (0, 2.9, 1.3), 66, -1)], "samping2"),
    bidik("es_", [(f(5), (-8.0, 2.3, 4.7), (.2, 3.3, 4.2), 68, -4), (f(6.45), (-7.0, 2.0, 4.9), (.2, 3.5, 4.5), 68, -1)], "samping2"),
    bidik("es_2", [(f(6.45), (-6.6, 2.5, 5.2), (.6, 4.2, 4.2), 60, 5), (f(7), (-6.2, 2.6, 5.2), (.6, 4.3, 4.6), 58, 4), (f(7.4), (-7.0, 2.6, 5.8), (.6, 4.0, 5.8), 64, 2)], "samping2"),
    bidik("boling", [(f(7.4), (-7.3, 2.2, 5.0), (.2, 2.6, 2.7), 69, -3), (f(7.72), (-7.2, 2.1, 5.6), (.0, 2.5, 4.6), 67, -2), (f(7.95), (-7.0, 2.0, 8.2), (.0, 2.3, 8.0), 67, -1), (f(8.25), (-7.0, 1.9, 11.2), (.0, 2.3, 11.2), 62, 1), (f(8.55), (-7.2, 1.9, 11.9), (.0, 2.6, 12.0), 69, 2), (f(9), (-7.3, 1.9, 15.0), (.0, 3.0, 15.4), 71, 0)], "samping2", (0, 0, 11), 32),
    bidik("lava_", [(f(9), (2.5, 1.7, 8.6), (-.35, 2.8, 1.6), 62, 5), (f(9.75), (2.0, 1.5, 7.4), (-.55, 2.7, 1.6), 60, 2), (f(10.2), (2.0, 1.6, 7.7), (-.30, 2.8, 1.6), 62, 0)], "dalam"),
    bidik("lava_2", [(f(10.2), (-1.8, 1.25, 8.2), (.40, 3.2, 1.6), 62, -6), (f(11), (-1.4, 1.3, 7.8), (.35, 3.3, 1.6), 61, -3), (f(11.3), (-1.3, 1.3, 7.7), (.30, 3.3, 1.6), 61, -2)], "dalam"),
    bidik("lava_3", [(f(11.3), (2.7, 1.7, 7.6), (-.70, 2.7, 1.6), 60, 5), (f(12), (2.3, 1.7, 7.1), (-.65, 2.8, 1.6), 60, 1)], "dalam"),
]
