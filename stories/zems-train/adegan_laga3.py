# ############################################################ DUNIA REL: kereta yang salah melaju, semua berjalan bersamanya
VT = 25.0                                                                      # laju kereta
T_K0 = T_LOMPAT + .46                                                          # Zems mendarat di atap
ZT0 = LJ + 6.5 - JG                                                                      # letak gerbong depan saat T_K0 dikurangi rangkaian
kz = lambda T: ZT0 + 4 * JG + VT * (T - T_K0)                                  # pusat gerbong ke-0
AT = lambda T, x=0., y=0., z=0.: V(XK + x, YA + y, kz(T) - 3 * JG + z)          # titik di atap, terhadap tengah gerbong ke-3
Z_PL = [float(AT(g(7.45), 0, 0, 1.2)[2])]                                      # papan batas tinggi dilewati tepat di ketuk 7,45
Z_PALANG[:] = Z_PL


def rel(m, T, redup=0.0, lewat=()):
    seting(m, T, redup)
    if not HL.merekam():
        kereta(m, V(XK, 0, kz(T)), 7, lewat=lewat)
        angin_laju(m, T)


def angin_laju(m, T):
    """Garis angin tipis yang melesat ke belakang di samping atap."""
    q = np.random.default_rng(61).random((4, 9))
    for j in range(9):
        u = (q[0, j] + T * (1.1 + .5 * q[1, j])) % 1.0
        s = -1 if j % 2 else 1
        p = AT(T, s * (3.6 + 4.5 * q[2, j]), .4 + 4.5 * q[3, j], 24 - 48 * u)
        m.rod(p, p - V(0, 0, 4.0), .018, CAT, 89, 4)


def lompat_(m, T):
    """Zems melompat dari jembatan penyeberangan ke atap kereta yang lewat di bawahnya."""
    rel(m, T)
    u = (T - T_LOMPAT - .02) / (T_K0 - T_LOMPAT - .02)
    zems_g(m, T, GJ0, "j0", rasa=dict(marah=.1, mata=.74), angin=.5)
    debu(m, AT(T_K0), T - T_K0, 1.2, 6)


_zj = lambda T: float(AT(T_K0)[2]) + .0 * T
ZE_ = LJ + 1.5                                                                 # tepi depan jembatan penyeberangan
GJ0 = Gerak("zems",
    (T_LOMPAT - .5, dict(h=(XK, 16.24 + 1.34, ZE_ - 6.5), saku=1., lean=.25, r=("l", -.15, -1.20, -.35, .5), l=("l", .15, -1.0, .45, 0))),
    (T_LOMPAT - .1, dict(h=(XK, 16.24 + 2.6, ZE_ - 1.6), lean=.10, r=("l", -.15, -.9, .45, .2), l=("l", .15, -1.1, -.5, .9))),
    (T_LOMPAT + .10, dict(h=(XK, 16.24 + 3.1, ZE_ + 1.2), lean=-.05, r=("l", -.16, -.80, .35, .3), l=("l", .16, -1.0, -.2, .8))),
    (T_K0 - .06, dict(h=AT(T_K0 - .06, 0, 2.0, 0), lean=.05, r=("l", -.18, -1.20, .15, 0), l=("l", .18, -1.15, .0, 0))),
    (T_K0, dict(h=AT(T_K0, 0, 1.15, 0), r=("w", *AT(T_K0, -.22, 0, .15)), l=("w", *AT(T_K0, .22, 0, -.1)))),
    (T_K0 + .12, dict(h=AT(T_K0 + .12, 0, .92, 0), lean=.26, r=("w", *AT(T_K0 + .12, -.22, 0, .15)), l=("w", *AT(T_K0 + .12, .22, 0, -.1)))),
    (T_K0 + .5, dict(h=AT(T_K0 + .5, 0, 1.32, 0), lean=.02, r=("w", *AT(T_K0 + .5, -.22, 0, .15)), l=("w", *AT(T_K0 + .5, .22, 0, -.1)))),
    (T_K0 + 1.2, dict(h=AT(T_K0 + 1.2, 0, 1.34, 0), r=("w", *AT(T_K0 + 1.2, -.22, 0, .15)), l=("w", *AT(T_K0 + 1.2, .22, 0, -.1)))))
ZB3, ZZ3 = 6.2, -3.4                                                           # Brakk di depan (z+), Zems di belakang, terhadap tengah gerbong ke-3
kaki_ = lambda T, x, z, yaw, a=.22, b=.12: [(AT(T) + V(x, 0, z) + rot(yaw) @ V(s * a, 0, -s * b), None, rot(yaw)) for s in (-1, 1)]


def lawan(m, T):
    """Brakk mendarat di atap kereta dan menantang."""
    rel(m, T)
    a, b = U["fight me zems"][:2]
    u = ease(T_LAWAN - .05, T_LAWAN + .20, T)
    y = 9.0 * (1 - u) ** 2 if T < T_LAWAN + .20 else 0
    t = T - T_LAWAN - .20
    n = hantam(t, .9)
    n2 = hantam(T - (b - .50), 1.1)
    jongkok = -.42 * n
    k = ease(T_LAWAN + .25, T_LAWAN + .55, T)
    o = AT(T, 0, y, ZB3)
    brakk(m, T, o, pi, "v1", ka=tuple(lerp(V(-.70, 2.3, .5), V(-.84, 1.68, .48), k) + V(0, .12, .16) * n2), ki=tuple(lerp(V(.9, 2.2, .2), V(.90, 1.85, .62), k) + V(.05, .10, .16) * n2), jari=(None, "batu"), D=(-.20, .95, .10 + .30 * n2), bob=jongkok, lean=.05 + .2 * n + .06 * n2, nod=-.04 + .05 * n2, jet=1.2 * (1 - ease(T_LAWAN + .05, T_LAWAN + .3, T)),
          feet=[(o + rot(pi) @ V(s * .30, 0, -s * .14), None, rot(pi)) for s in (-1, 1)], rasa=dict(marah=1.0, mata=1.0, buka=bicara(T, a, b, 1.15)), angin=.5)
    debu(m, AT(T_LAWAN + .2, 0, .05, ZB3), t, 1.8, 8)


@di_efek
def e_lawan(T, eye):
    return X.cincin_suar(AT(T, 0, .1, ZB3), T - T_LAWAN - .2, 7, X.EMAS_, .4, .05, V(0, 1, 0))


def baik(m, T):
    """Zems menoleh ke jam, lalu setuju; tangannya keluar dari saku ke gagang pedang."""
    rel(m, T, .25 * ease(G0 - .5, G0, T))
    a, b = U["fine"][:2]
    c, d = U["ten seconds"][:2]
    r = ease(d - .25, d + .15, T)
    dy = ease(G0 - .55, G0 - .05, T)
    zems(m, T, AT(T, 0, 0, ZZ3), 0.0, id="b3", feet=kaki_(T, 0, ZZ3, 0.0), rasa=dict(buka=bicara(T, a, b) + bicara(T, c, d), mata=.80 - .12 * dy, marah=.1 + .5 * dy, alis=-.35, lirik=(.3 * denyut(c - .4, c + .1, T), .7 * denyut(c - .4, c + .1, T))), nod=-.07 + .06 * denyut(a, a + .4, T), turn=-.05, lean=.03 + .05 * r, angin=.7, daya=.9 * dy, cabut=CELAH * ease(G0 - .30, G0 - .05, T), **(dict(ka="gagang", raih=float(r)) if r > 0 else {}))


# ------------------------------------------------------------ duel: gerak di atap ditulis terhadap gerbong ke-3
class DiAtap:
    """Gerak tertulis yang ikut melaju bersama kereta."""

    def __init__(s, g_):
        s.g = g_

    def __call__(s, T):
        h_, R, kk, *x = s.g(T)
        o = AT(T)
        return (h_ + o, R, [(p + o, q) for p, q in kk], *x)


def zd(m, T, g_, id, ped=None, daya=1.0, rasa=None, **a):
    """Zems berwujud biru dengan pedang terhunus."""
    P, D = ped(T)
    return zems_g(m, T, DiAtap(g_), id, rasa=dict(dict(WAJAH_K, marah=.4), **(rasa or {})), tangan_kanan=P, lepas=True, arah_alat=D, daya=daya, angin=.8, **a)


class Rambu2:
    """Ayunan rambu Brakk: (detik, ka, D, lean, turn, x, y, z)."""

    def __init__(s, *k):
        t = np.array([q[0] for q in k], float)
        s.t = np.maximum.accumulate(t - .004 * np.arange(len(t))) + .004 * np.arange(len(t))
        s.h = PchipInterpolator(s.t, np.array([np.r_[q[1], unit(V(*q[2])), q[3], q[4], q[5]] for q in k], float))

    def __call__(s, T):
        x = s.h(np.clip(T, s.t[0], s.t[-1]))
        return dict(ka=tuple(x[:3]), D=tuple(unit(x[3:6])), lean=float(x[6]), turn=float(x[7])), V(*x[8:11])


def bd_(m, T, rb, id, yaw=pi, dua=True, lebar_=.34, maju=.22, **a):
    q, p = rb(T)
    o = AT(T, *p)
    A = rot(yaw)
    ud = ease(.05, .5, p[1])
    ft = [(o + A @ V(s * lebar_, .0 + ud * (.10 + .12 * (s > 0)), -s * maju * (1 - ud) - .25 * ud), None, A @ tilt(.5 * ud)) for s in (-1, 1)]
    a.setdefault("rasa", WAJAH_L)
    return brakk(m, T, o, yaw, id, dua=dua, feet=ft, angin=.5, **{**q, **a})


# g0-g4: empat benturan rambu lawan pedang
ZZ, ZB = -1.6, 1.9                                                             # jarak bertukar pukulan
TB_ = [g(1), g(2), g(3), g(3.5), g(4)]
RB1 = Rambu2(
    (g(-.3), (-.80, 1.9, .3), (-.25, .95, -.1), .02, .15, (0, 0, 4.6)),
    (g(.5), (-.75, 2.35, -.05), (-.55, .75, -.55), -.08, .45, (0, 0, 3.4)),
    (g(1), (-.20, 1.95, .95), (.62, .35, .78), .24, -.30, (0, 0, ZB)),
    (g(1.2), (-.10, 1.85, .95), (.75, .15, .70), .24, -.38, (0, 0, ZB)),
    (g(1.6), (.05, 2.3, .55), (.85, .55, -.15), -.02, -.35, (0, 0, ZB + .3)),
    (g(2), (-.40, 1.90, .95), (-.58, .30, .80), .22, .32, (0, 0, ZB - .1)),
    (g(2.2), (-.48, 1.82, .95), (-.72, .12, .72), .22, .40, (0, 0, ZB - .1)),
    (g(2.65), (-.30, 2.75, .10), (.0, .80, -.60), -.12, .05, (0, 0, ZB + .2)),
    (g(3), (-.28, 1.95, 1.0), (.05, .42, .92), .28, .0, (0, 0, ZB)),
    (g(3.25), (-.60, 2.1, .6), (-.70, .60, .30), .05, .30, (0, 0, ZB + .1)),
    (g(3.5), (-.25, 1.80, .98), (.66, .22, .76), .22, -.28, (0, 0, ZB)),
    (g(3.75), (.0, 2.2, .6), (.75, .65, .15), .02, -.30, (0, 0, ZB + .1)),
    (g(4), (-.45, 1.85, 1.0), (-.55, .28, .82), .25, .32, (0, 0, ZB - .1)),
    (g(4.4), (-.50, 1.8, .95), (-.70, .15, .70), .20, .38, (0, 0, ZB)))
PZ1 = Pedang2(
    (g(-.3), (-.70, 1.75, .55), (-.55, .55, .65)),
    (g(.6), (-.85, 1.55, .15), (-.75, -.15, -.45)),
    (g(1), (-.42, 2.30, .78), (.55, .80, .30)),
    (g(1.25), (-.40, 2.35, .74), (.62, .76, .22)),
    (g(1.65), (-.55, 1.55, .60), (.80, -.25, .45)),
    (g(2), (-.55, 2.25, .78), (-.50, .84, .26)),
    (g(2.25), (-.56, 2.28, .74), (-.58, .80, .18)),
    (g(2.6), (-.75, 1.50, .45), (-.70, -.30, .55)),
    (g(3), (-.35, 2.60, .72), (.80, .56, .22)),
    (g(3.25), (-.60, 1.9, .6), (.1, .4, .9)),
    (g(3.5), (-.42, 2.20, .80), (.50, .84, .28)),
    (g(3.75), (-.60, 1.8, .6), (-.2, .3, .9)),
    (g(4), (-.58, 2.20, .80), (-.48, .84, .30)),
    (g(4.4), (-.60, 2.2, .75), (-.6, .78, .2)))
_kk = lambda x, z, a=.24, b=.24: dict(r=("w", x - a, 0, z - b), l=("w", x + a, 0, z + b))
GD1 = Gerak("zems",
    (g(-.3), dict(h=(0, 1.22, ZZ3), yaw=0., lean=.10, **_kk(0, ZZ3))),
    (g(.35), dict(h=(0, 1.05, ZZ3 + .2), lean=.30, r=("l", -.18, -1.0, -.5, .7), l=("w", .2, 0, ZZ3 + .6))),
    (g(.8), dict(h=(0, 1.35, lerp(ZZ3, ZZ, .7)), lean=.25, r=("l", -.18, -.95, .5, .1), l=("l", .18, -1.05, -.45, .7))),
    (g(1), dict(h=(0, 1.16, ZZ), lean=.10, yaw=.10, **_kk(0, ZZ, .26, -.30))),
    (g(1.25), dict(h=(0, 1.14, ZZ - .25), lean=.02, **_kk(0, ZZ - .25, .26, -.30))),
    (g(2), dict(h=(0, 1.14, ZZ + .05), lean=.10, yaw=-.12, **_kk(0, ZZ + .05, .26, .30))),
    (g(2.25), dict(h=(0, 1.12, ZZ - .2), lean=.02, **_kk(0, ZZ - .2, .26, .30))),
    (g(3), dict(h=(0, 1.00, ZZ), lean=.04, yaw=.0, **_kk(0, ZZ, .32, .22))),
    (g(3.5), dict(h=(0, 1.16, ZZ), lean=.10, yaw=.10, **_kk(0, ZZ, .26, -.30))),
    (g(4), dict(h=(0, 1.14, ZZ + .05), lean=.12, yaw=-.12, **_kk(0, ZZ + .05, .26, .30))),
    (g(4.4), dict(h=(0, 1.16, ZZ), lean=.05, **_kk(0, ZZ, .26, .30))))


def duel(m, T):
    rel(m, T)
    zd(m, T, GD1, "d1z", PZ1, daya=meledak(T, G0))
    bd_(m, T, RB1, "d1b")


duel2 = duel3 = duel


@di_efek
def e_duel(T, eye):
    o = AT(T)
    d = X.pukulan(AT(G0, 0, 1.6, ZZ3) + o - AT(G0), T - G0, 2.0, X.ES_, None, 40, benih=1, kilat=.45, laju=1.6) + X.cincin_suar(o + V(0, .15, ZZ3), T - G0, 16, X.ES_, .5, .05, V(0, 1, 0))
    for k, (t, x) in enumerate(zip(TB_, (.25, -.25, 0, .25, -.25))):
        c = o + V(x, 2.95 if k != 2 else 3.3, .10)
        d += X.pukulan(c, T - t, 1.05 + .15 * (k in (0, 4)), X.EMAS_ if k % 2 else X.ES_, None, 30, benih=k, kilat=.45, laju=1.4) + X.cincin_suar(c, T - t, 7.5, X.ES_, .34, .05)
    return d


# g4-g6: Brakk terbang lalu menukik
RB2 = Rambu2(
    (g(3.8), (-.45, 1.85, 1.0), (-.55, .28, .82), .22, .30, (0, 0, ZB)),
    (g(4.3), (-.60, 2.0, .6), (-.3, .9, .1), .0, .1, (0, 1.0, ZB + .6)),
    (g(5.0), (-.35, 2.8, .2), (0, .85, -.5), -.12, 0., (0, 6.2, ZB + 1.4)),
    (g(5.45), (-.30, 2.95, .1), (0, .75, -.65), -.15, 0., (0, 6.5, ZB + 1.2)),
    (g(6), (-.28, 1.60, 1.0), (.0, -.40, .92), .40, 0., (0, .0, .9)),
    (g(6.3), (-.28, 1.52, 1.0), (.0, -.48, .88), .42, 0., (0, 0, .9)),
    (g(7), (-.40, 1.7, .9), (-.1, .2, .95), .15, 0., (0, 0, 1.0)))
TMD = g(6)
GD2 = Gerak("zems",
    (g(3.8), dict(h=(0, 1.16, ZZ), yaw=0., lean=.05, **_kk(0, ZZ, .26, .30))),
    (g(5.3), dict(h=(0, 1.08, ZZ), lean=-.05, **_kk(0, ZZ, .30, .26))),
    (g(5.75), dict(h=(0, .98, ZZ - .1), lean=.12, **_kk(0, ZZ, .30, .26))),
    (g(6), dict(h=(0, 2.2, ZZ - 1.2), lean=-.9, r=("l", -.16, -1.0, .35, .5), l=("l", .16, -.85, .5, .5))),
    (g(6.3), dict(h=(0, 2.75, ZZ - 2.3), lean=-3.3, r=("l", -.16, -.85, .45, .3), l=("l", .16, -.75, .5, .3))),
    (g(6.65), dict(h=(0, 1.9, ZZ - 3.3), lean=-5.7, r=("l", -.18, -1.15, .2, 0), l=("l", .18, -1.05, .2, 0))),
    (g(6.85), dict(h=(0, 1.02, ZZ - 3.6), lean=-6.05, **_kk(0, ZZ - 3.6, .28, .22))),
    (g(7.3), dict(h=(0, 1.2, ZZ - 3.6), lean=-6.28)))
PZ2 = Pedang2((g(3.8), (-.60, 2.2, .75), (-.6, .78, .2)), (g(5), (-.72, 1.7, .5), (-.5, .55, .65)), (g(5.9), (-.80, 1.7, .3), (-.7, .2, .5)), (g(6.5), (-.85, 1.8, .2), (-.85, .3, .3)), (g(7.2), (-.75, 1.65, .5), (-.6, .4, .65)))


def tukik(m, T):
    rel(m, T)
    zd(m, T, GD2, "d2z", PZ2)
    j = ease(g(4.0), g(4.2), T) * (1 - ease(g(5.95), g(6.05), T))
    bd_(m, T, RB2, "d2b", jet=1.25 * j)
    c = AT(T, 0, .05, -2.1)
    serpihan(m, T - TMD, AT(TMD, 0, .3, -2.1), 14, 8, .35, 3, (0, 3, VT - 3), 18, YA, 1.0, jaga=())
    if T > TMD and not HL.merekam():                                           # atap penyok, pelat terangkat
        u = min(1, (T - TMD) / .08)
        for s in (-1, 1):
            kotak(m, c + V(.55 * s, .22 * u, .1), (.9, .07, 1.5), KROM, 0, roll(.55 * s * u), .05)


tukik2 = tukik


@di_efek
def e_tukik(T, eye):
    o = AT(T)
    c = o + V(0, .2, -2.1)
    d = X.pukulan(c, T - TMD, 2.1, X.EMAS_, None, 40, benih=5, kilat=.45, laju=1.6) + X.cincin_suar(c, T - TMD, 15, X.EMAS_, .45, .05, V(0, 1, 0)) + X.cincin_suar(c + V(0, .8, 0), T - TMD, 8, X.ES_, .35, .05)
    return d + X.ledakan_(AT(g(4.15), 0, .1, ZB), T - g(4.15), 1.3, T, True, 2, True, .15)


# g6.8-g8.6: papan batas tinggi; Zems menunduk tanpa menoleh, Brakk tidak melihatnya
TPL = g(7.45)
GD3 = Gerak("zems",
    (g(6.5), dict(h=(0, 1.16, -2.2), yaw=0., lean=.06, **_kk(0, -2.2, .26, .28))),
    (g(7.1), dict(h=(0, 1.14, -2.2), lean=.06)),
    (g(7.35), dict(h=(0, .62, -2.25), lean=.62, **_kk(0, -2.2, .34, .30))),
    (g(7.85), dict(h=(0, .62, -2.25), lean=.60)),
    (g(8.15), dict(h=(0, 1.18, -2.2), lean=.04, **_kk(0, -2.2, .26, .28))),
    (g(9), dict(h=(0, 1.20, -2.2), lean=.02)))
PZ3 = Pedang2((g(6.5), (-.75, 1.65, .5), (-.6, .4, .65)), (g(7.3), (-.80, 1.5, .35), (-.85, -.1, .4)), (g(8), (-.80, 1.5, .35), (-.85, .0, .4)), (g(9), (-.72, 1.5, .5), (-.6, -.3, .7)))


def palang_(m, T):
    rel(m, T)
    zd(m, T, GD3, "d3z", PZ3, rasa=dict(mata=.70, marah=.1))
    t = T - TPL
    a = ease(g(6.7), g(7.1), T)
    if t < 0:
        q = dict(ka=tuple(lerp(V(-.40, 1.9, .8), V(-.34, 2.75, .25), a)), D=tuple(lerp(V(-.1, .6, .7), V(.0, .88, -.45), a)), lean=.10 - .18 * a, turn=0.)
        o = AT(T, 0, 0, 1.2)
        brakk(m, T, o, pi, "d3b", dua=True, feet=kaki_(T, 0, 1.2, pi, .34, .2), rasa=WAJAH_L, angin=.5, **q)
    else:                                                                      # tertempel di papan: ikut papan, bukan kereta
        o = V(XK, YA + .15 + .1 * hantam(t) - 1.5 * max(0, t - .5) ** 2, Z_PL[0] - .55)
        k = .05 * sin(70 * t) * np.exp(-t / .15)
        brakk(m, T, o + V(0, 0, k), pi, "d3c", ka=(-1.05, 2.35, .30), ki=(1.05, 2.35, .30), jari=(None, "kertas"), D=(-.55, .83, .05), lean=-.06, feet=[(o + V(s * .55, .15, -.1), None, rot(pi) @ tilt(.3)) for s in (1, -1)], rasa=dict(marah=0, sedih=.6, mata=1.35, buka=.55, alis=.8), nod=-.15)


palang_2 = palang_


@di_efek
def e_palang_(T, eye):
    c = V(XK, YA + 3.4, Z_PL[0] - .9)
    return X.pukulan(c, T - TPL, 1.7, X.EMAS_, None, 30, benih=7, kilat=.4, laju=1.4) + X.cincin_suar(c, T - TPL, 9, X.EMAS_, .4, .05, V(0, 0, 1))


# g8.5-g11: Brakk mengejar dengan jet; rambunya dipotong-potong
TC = [g(9.5), g(10), g(10.5)]                                                  # papan terbelah, batang, batang
PJ_ = [(L0, L1), (L0, 1.62), (L0, .78)]
RB4 = Rambu2(
    (g(8.3), (-.30, 2.6, .3), (0, .8, -.55), .30, 0., (0, 2.6, 15.5)),
    (g(9.1), (-.30, 2.7, .2), (0, .8, -.60), .12, 0., (0, 1.0, 4.2)),
    (g(9.5), (-.30, 1.95, 1.0), (.05, .50, .86), .25, 0., (0, 0, 2.1)),
    (g(9.72), (-.70, 2.15, .5), (-.65, .70, .15), .0, .35, (0, 0, 2.2)),
    (g(10), (-.30, 1.9, 1.0), (.45, .38, .80), .22, -.20, (0, 0, 2.0)),
    (g(10.22), (-.1, 2.3, .6), (.55, .75, .1), .0, -.30, (0, 0, 2.1)),
    (g(10.5), (-.42, 1.9, 1.0), (-.35, .40, .85), .22, .22, (0, 0, 2.0)),
    (g(10.8), (-.48, 2.05, .80), (-.12, .98, .12), -.02, .05, (0, 0, 2.3)),
    (g(11.3), (-.46, 2.10, .80), (-.08, .99, .10), -.04, .0, (0, 0, 2.4)))
GD4 = Gerak("zems",
    (g(8.3), dict(h=(0, 1.20, -1.5), yaw=0., lean=.03, **_kk(0, -1.5, .26, .28))),
    (g(9.3), dict(h=(0, 1.10, -1.5), lean=.10)),
    (g(9.5), dict(h=(0, 1.15, -1.3), lean=.14, yaw=.15, **_kk(0, -1.3, .28, -.30))),
    (g(10), dict(h=(0, 1.15, -1.3), lean=.14, yaw=-.15, **_kk(0, -1.3, .28, .30))),
    (g(10.5), dict(h=(0, 1.15, -1.3), lean=.14, yaw=.15, **_kk(0, -1.3, .28, -.30))),
    (g(10.9), dict(h=(0, 1.24, -1.4), lean=.0, yaw=.0, **_kk(0, -1.4, .24, .16))),
    (g(11.3), dict(h=(0, 1.28, -1.4), lean=.0)))
PZ4 = Pedang2((g(8.3), (-.72, 1.5, .5), (-.6, -.3, .7)), (g(9.25), (-.90, 1.75, .1), (-.85, .35, -.3)), (g(9.5), (-.20, 2.15, .85), (.45, .55, .70)), (g(9.68), (.15, 1.95, .70), (.92, .05, .35)), (g(10), (-.45, 2.05, .85), (-.35, .45, .82)), (g(10.18), (-.85, 1.85, .45), (-.95, .0, .25)), (g(10.5), (-.25, 2.05, .85), (.40, .40, .82)), (g(10.68), (.10, 1.85, .70), (.92, -.05, .35)), (g(11.0), (-.72, 1.5, .5), (-.6, -.4, .65)), (g(11.3), (-.72, 1.5, .5), (-.6, -.4, .65)))


def cincang(m, T):
    rel(m, T)
    zd(m, T, GD4, "d4z", PZ4, rasa=dict(mata=.72, marah=.2))
    n = sum(T >= t for t in TC)
    L = PJ_[max(0, n - 1)] if n else PJ_[0]
    jt = 1.25 * (1 - ease(g(9.3), g(9.55), T))
    kaget = ease(g(10.7), g(10.95), T)
    bd_(m, T, RB4, "d4b", jet=jt, L=L, papan_=float(n == 0), rasa=dict(WAJAH_L, marah=1 - .8 * kaget, mata=1.05 + .2 * kaget, buka=.85 - .7 * kaget, alis=.7 * kaget, lirik=(-.35 * kaget, .55 * kaget)) if kaget else WAJAH_L)
    if HL.merekam():
        return
    for k, t in enumerate(TC):                                                 # potongan yang melayang
        if T < t:
            continue
        s = T - t
        q, p = RB4(t)
        D = rot(pi) @ V(*q["D"])
        c = AT(t, *p) + 1.42 * (rot(pi) @ V(*q["ka"]))
        gr = V(0, 0, VT * s * .80) - V(0, 11 * s * s, 0)
        if k == 0:
            y = D
            z = unit(rot(pi) @ V(0, 0, 1) - y * ((rot(pi) @ V(0, 0, 1)) @ y))
            Q = np.column_stack((np.cross(y, z), y, z))
            for sg in (-1, 1):
                W = rot(2.2 * sg * s) @ roll(-5 * sg * s) @ tilt(4 * s)
                papan_stop(m, c + L1 * D + V(2.8 * sg * s, 6.5 * s, 0) + gr, W @ Q, 1.0, (.35, sg))
        else:
            a, b = PJ_[k][1], PJ_[k - 1][1] - (0 if k > 1 else .75)
            W = tilt(-9 * s) @ roll(4 * s)
            o = c + .5 * (a + b) * D + V((-2.6, 2.8)[k - 1] * s, 7 * s, 0) + gr
            e = W @ D * .5 * abs(b - a)
            for r, kk in ((.060, KROM), (.086, 3)):
                m.rod(o - e, o + e, r, kk, 0, 9)


cincang2 = cincang


@di_efek
def e_cincang(T, eye):
    d = []
    for k, t in enumerate(TC):
        c = AT(T, (.1, -.1, .1)[k], 3.1, .2)
        d += X.pukulan(c, T - t, 1.0, X.ES_, None, 22, benih=k + 3, kilat=.4) + X.cincin_suar(c, T - t, 6, X.ES_, .3, .05)
    return d


# g11-g15.5 gerak lambat: satu lintasan, satu tebasan
LAMBAT["tebas"] = [(g(10.9), 1), (g(11.1), .42), (g(11.5), .30), (g(13.1), .34), (g(13.45), 1), *_henti(g(14), .26, .09), (G1, 1)]
wg = lambda k: waktu("tebas", g(k))
T_TS = wg(14)
GD5 = Gerak("zems",
    (wg(10.8), dict(h=(0, 1.18, -4.6), yaw=0., lean=.05, **_kk(0, -4.6, .26, .30))),
    (wg(11.8), dict(h=(0, .86, -4.8), lean=.42, **_kk(0, -4.7, .30, .48))),
    (wg(13.2), dict(h=(0, .82, -4.8), lean=.48)),
    (wg(13.55), dict(h=(0, 1.10, -2.6), lean=.50, r=("l", -.16, -.75, .75, .1), l=("l", .18, -.95, -.75, .9))),
    (T_TS, dict(h=(-.55, .98, .8), lean=.46, yaw=.12, r=("l", -.18, -.72, .80, .1), l=("l", .20, -.80, -.95, .9))),
    (T_TS + .10, dict(h=(-.35, .92, 3.0), lean=.40, yaw=.05, r=("w", -.45, 0, 3.7), l=("w", .10, 0, 2.2))),
    (T_TS + .35, dict(h=(-.1, .95, 4.4), lean=.28, yaw=.0, r=("w", -.35, 0, 5.0), l=("w", .2, 0, 3.7))),
    (T_TS + .9, dict(h=(0, 1.10, 4.7), lean=.12, r=("w", -.3, 0, 5.0), l=("w", .25, 0, 4.3))))
PZ5 = Pedang2((wg(10.8), (-.72, 1.5, .5), (-.6, -.4, .65)), (wg(11.9), (-.78, 1.62, -.05), (-.55, .05, -.82)), (wg(13.2), (-.80, 1.66, -.12), (-.52, .08, -.85)), (wg(13.7), (-.85, 1.75, .30), (-.95, .15, -.10)), (T_TS, (-.35, 1.85, .85), (-.15, .05, .98)), (T_TS + .08, (.20, 1.80, .70), (.90, .05, .35)), (T_TS + .30, (.32, 1.75, .50), (.95, .10, -.20)), (T_TS + .9, (-.70, 1.5, .5), (-.6, -.4, .65)))


def tebas(m, T):
    gl = ease(wg(11.1), wg(11.6), T) * (1 - ease(wg(13.3), wg(13.6), T))
    rel(m, T, .42 * gl)
    zd(m, T, GD5, "d5z", PZ5, rasa=dict(mata=.66, marah=.5), daya=1.0 + .15 * gl)
    u = ease(wg(11.3), wg(13.3), T)
    v = np.clip((T - wg(13.35)) / (T_TS - wg(13.35)), 0, 1) ** 1.5
    s = max(0.0, T - T_TS)
    z = 8.4 - .6 * u - 7.6 * v - 3.2 * (1 - np.exp(-s / .25))
    y = .9 * ease(wg(11.2), wg(12.2), T) * (1 - .55 * v) + .25 * (s > 0) * min(1, s / .2)
    o = AT(T, .35 * v, y, z)
    p = ease(wg(13.3), wg(13.75), T)
    kg = ease(0, .12, s)
    brakk(m, T, o, pi, "d5b", alat=False, ka=tuple(lerp(lerp(V(-.72, 1.7, .5), V(-.95, 1.95, -.35), u), V(-.25, 1.95, 1.10), p)), ki=tuple(lerp(V(.72, 1.7, .5), V(.62, 1.75, .65), u)), jari=("batu", "batu"), lean=.10 + .55 * ease(wg(11.6), wg(13), T) - .45 * kg, nod=-.15 * ease(wg(11.6), wg(13), T) + .3 * kg, turn=-.35 * u * (1 - p) + .4 * p, jet=(1.1 + .5 * u) * (1 - .9 * kg) + .25 * kg * abs(sin(40 * T)),
          feet=[(o + V(sg * .22, .25 + .15 * u, .35 + .75 * u * (1 - kg)), None, rot(pi) @ tilt(.9 * u * (1 - kg))) for sg in (1, -1)], rasa=dict(WAJAH_L, mata=1.05 + .3 * kg, marah=1 - .8 * kg, buka=.9 - .5 * kg, alis=.7 * kg), angin=.6)
    if not HL.merekam():
        R = np.column_stack((V(0, 0, 1), V(1, 0, 0), V(0, 1, 0)))
        sabit(m, AT(T, -.1, 2.0, .9), R, 3.6, T - T_TS + .03, 2.9, .5, .34, 1.0, .10, 3.0)
        for j in range(3):
            if gl > .2:
                a = AT(T, .7 * cos(2.1 * j + 5 * T), .2, -4.8 + .8 * sin(2.1 * j + 5 * T))
                petir(m, a, a + V(.5 * cos(j), 2.0, .5 * sin(j)), T + .1 * j, 6, .03, .22)


tebas2 = tebas3 = tebas


@di_efek
def e_tebas(T, eye):
    c = AT(T, .2, 2.2, .2)
    return X.pukulan(c, T - T_TS, 2.2, X.ES_, None, 44, benih=9, kilat=.4, laju=1.8) + X.cincin_suar(c, T - T_TS, 16, X.ES_, .5, .04, V(0, 1, 0)) + X.garis_laju(AT(T, -.3, 1.6, -5), AT(T, -.2, 1.6, 4), T - T_TS + .12, X.ES_, .9, 34, .3, 2)


# g15.5-g18: ransel jet rusak, Brakk berputar-putar di langit lalu meledak dan jatuh
TL_ = g(17)


def _liar(T):
    """Letak Brakk yang terbang tak terkendali, terhadap atap."""
    t = (T - g(15.1)) / B
    u = np.clip(t / 1.9, 0, 1)
    return V(3.0 * sin(5.2 * u) * u ** .5, 1.0 + 9.0 * u ** .8 + 1.1 * sin(9 * u), 2.0 + 2.6 * cos(6.5 * u) - 2.0 + 1.5 * u)


def liar(m, T):
    rel(m, T)
    zems(m, T, AT(T, -.2, 0, -3.6), .0, id="l3z", feet=kaki_(T, -.2, -3.6, 0.0), lepas=True, ka=(-.70, 1.5, .5), arah_alat=(-.6, -.4, .65), daya=1 - .0, angin=.7, rasa=dict(mata=.72, marah=0, lirik=(.1, .9)), nod=-.38)
    if HL.merekam():
        return
    if T < TL_:
        p = _liar(T)
        R = rot(pi + 2.2 * sin(6 * T)) @ roll(1.1 * sin(7.3 * T)) @ tilt(9.0 * (T - g(15.1)))
        badan_brakk(m, T, AT(T, *p), R, jet=1.5 + .4 * sin(50 * T))
    else:
        t = T - TL_
        p = _liar(TL_) * (1 - ease(0, g(18) - TL_, t)) + V(.0, .9, 2.4) * ease(0, g(18) - TL_, t)
        y = lerp(float(_liar(TL_)[1]), .75, min(1, t / (g(18) - TL_)) ** 2)
        R = rot(pi) @ tilt(lerp(6.0, pi / 2, min(1, t / (g(18) - TL_))))
        badan_brakk(m, T, AT(T, p[0], y, p[2]), R, jet=-1, gosong=1)


def badan_brakk(m, T, h_, R, jet=0., gosong=0.):
    """Brakk berputar bebas; h_ = pinggul di dunia."""
    s = Mesh()
    o = np.asarray(h_, float) - R @ V(0, 1.36 * 1.42, 0)
    s.materials, s.eye, s.uniforms, s.air = m.materials, R.T @ (np.asarray(m.eye, float) - o), m.uniforms, None
    JET[0], GOSONG[0] = jet, gosong
    w = .35 * sin(31 * T)
    HL.AKTIF, a_ = False, HL.AKTIF
    tampil(s, T, "brakk", V(0, 0, 0), 0.0, id="bebas", ka=(-1.05, 2.45 + .3 * w, .3), ki=(1.05, 2.35 - .3 * w, .3), jari=("kertas", "kertas"), feet=[(V(-.55, .35 + .2 * w, .35), None, tilt(-.3)), (V(.55, .25 - .2 * w, -.25), None, tilt(.5))], rasa=dict(mata=1.35, buka=.95, sedih=.5, alis=.8, marah=0))
    HL.AKTIF = a_
    JET[0], GOSONG[0] = 0., 0.
    tempel(m, s, o, R)


liar2 = liar


@di_efek
def e_liar(T, eye):
    d = []
    for j in range(7):                                                         # jejak asap berkelok
        t = T - .045 * (j + 1)
        if g(15.2) < t < TL_:
            p = _liar(t)
            d += X.debu_(AT(T, *p) - V(0, 0, 1.2 * j), .18 + .05 * j, 1.0, T, j, (2.6, 2.4, 2.4, .8), 6)
    c = AT(T, *_liar(TL_)) + V(0, .5, 0)
    d += X.ledakan_(c, T - TL_, 3.0, T, True, 5, True, .3) + X.pukulan(c, T - TL_, 2.6, X.API_, None, 44, benih=3, kilat=.5, laju=1.8) + X.cincin_suar(c, T - TL_, 17, X.EMAS_, .5, .05)
    c2 = AT(T, 0, .1, 2.4)
    return d + X.cincin_suar(c2, T - g(18), 8, X.EMAS_, .4, .05, V(0, 1, 0)) + X.pukulan(c2, T - g(18), 1.0, X.EMAS_, None, 16, benih=6, kilat=.3)


def _atap(*k, lambat=None):
    """Kamera terhadap tengah gerbong ke-3, ikut kereta (juga saat gerak lambat)."""
    def fn(t):
        q = antar(t, *k)
        o = AT(waktu(lambat, t) if lambat else t)
        return o + V(*q[:3]), o + V(*q[3:6]), q[6], q[7]
    return fn


_pr = lambda t0, t1: tuple(AT(.5 * (t0 + t1)) * V(1, 0, 1))
_ja = lambda n, t0, t1, c, *k, lebar=22: (lambda w: jalur(n, _atap(*k, lambat=w), t0, t1, c, lebar + .5 * VT * (t1 - t0), _pr(*((waktu(w, t0), waktu(w, t1)) if w else (t0, t1)))))("tebas" if n.startswith("tebas") else None)
BIDIKAN_LAGA3 = [
    jalur("lompat_", lambda t: (lambda q: (V(XK + q[0], q[1], ZE_ + q[2]), V(XK + q[3], q[4], ZE_ + q[5]), q[6], q[7]))(antar(t, (T_LOMPAT, 7.5, 13.0, 14.5, 0, 18.0, 1.5, 58, 6), (T_LOMPAT + .28, 6.8, 12.2, 15.5, 0, 14.6, 3.0, 58, 1), (T_K0, 6.4, 10.2, 17.0, 0, 9.4, 5.0, 56, -2), (T_LAWAN, 6.0, 9.6, 20.0, 0, 8.6, 11.0, 56, -3))), T_LOMPAT, T_LAWAN, "rel1", 30, (XK, 0, ZE_ + 5)),
    _ja("lawan", T_LAWAN, T_BAIK, "rel2_", (T_LAWAN, 2.2, 1.6, ZB3 - 9.6, -.05, 3.8, ZB3, 62, 4), (T_LAWAN + .7, 1.1, 2.3, ZB3 - 8.2, .28, 3.7, ZB3, 58, 0), (T_BAIK, .7, 2.7, ZB3 - 7.4, .30, 3.85, ZB3, 56, -1)),
    _ja("baik", T_BAIK, G0, "rel1", (T_BAIK, -1.6, 2.3, ZZ3 + 5.4, .0, 2.50, ZZ3, 56, -4), (T_10, -.8, 2.45, ZZ3 + 4.6, .0, 2.58, ZZ3, 54, 0), (G0, -.3, 2.3, ZZ3 + 4.9, .0, 2.62, ZZ3, 56, 3)),
    _ja("duel", G0, g(2), "rel1", (G0, 9.4, 1.8, -4.2, .0, 2.5, -3.2, 60, 5), (g(1), 8.6, 1.6, -.6, .0, 2.8, .15, 58, 0), (g(2), 8.2, 1.9, .6, .0, 2.8, .15, 58, -3)),
    _ja("duel2", g(2), g(3), "rel2", (g(2), 2.9, 3.0, -5.6, .2, 3.1, .8, 60, 4), (g(3), 1.9, 3.3, -5.2, .0, 3.2, .8, 58, 0)),
    _ja("duel3", g(3), g(4.15), "rel1", (g(3), -6.6, 2.9, 4.6, -.1, 2.7, .2, 58, -4), (g(4.15), -6.0, 2.6, 3.8, .0, 2.8, .2, 58, 2)),
    _ja("tukik", g(4.15), g(5.45), "rel1", (g(4.15), -6.8, 1.0, -7.0, .2, 3.2, 1.2, 64, -5), (g(5.1), -6.0, .9, -7.6, .1, 5.4, 1.2, 66, 0), (g(5.45), -5.8, .9, -7.6, .0, 5.6, 1.0, 66, 1)),
    _ja("tukik2", g(5.45), g(6.9), "rel2", (g(5.45), 11.2, 3.0, -3.2, .0, 4.6, -1.2, 66, 4), (g(6), 9.6, 2.2, -3.4, .0, 2.5, -2.0, 62, 0), (g(6.9), 9.4, 2.4, -4.0, .0, 2.6, -3.0, 62, -3)),
    _ja("palang_", g(6.9), g(7.62), "rel1", (g(6.9), -2.6, 3.0, -7.0, .1, 3.0, 2.0, 60, -3), (g(7.62), -2.2, 2.7, -6.6, .1, 2.9, 2.0, 58, 0)),
    jalur("palang_2", lambda t: (V(XK - 3.4, YA + 3.2, Z_PL[0] - 8.6 + .5 * (t - g(7.62))), V(XK - .1, YA + 3.2, Z_PL[0]), 56 + 3 * (t - g(7.62)) * 0, 3), g(7.62), g(8.5), "rel2", 24, (XK, 0, Z_PL[0])),
    _ja("cincang", g(8.5), g(9.75), "rel2", (g(8.5), 3.0, 2.5, -5.8, .0, 3.0, 2.0, 60, 4), (g(9.5), 2.4, 2.9, -5.6, .0, 3.1, 1.2, 58, 0), (g(9.75), 2.2, 3.0, -5.6, .0, 3.1, 1.2, 58, 0)),
    _ja("cincang2", g(9.75), g(11), "rel1", (g(9.75), -7.6, 2.1, -1.4, .0, 2.9, .2, 58, -4), (g(10.6), -6.4, 2.5, -2.6, .0, 3.0, .7, 56, 0), (g(11), -4.6, 2.8, -4.4, .1, 3.2, 1.4, 56, 2)),
    _ja("tebas", g(11), g(12.35), "rel1", (g(11), 2.4, 1.0, -.4, -.05, 1.95, -4.7, 56, 5), (g(12.35), 1.5, 1.2, -1.2, -.05, 2.0, -4.7, 54, 1)),
    _ja("tebas2", g(12.35), g(13.45), "rel2", (g(12.35), -2.6, 2.6, -.6, .0, 3.9, 7.8, 58, -4), (g(13.45), -1.7, 2.9, .4, .0, 4.5, 7.8, 58, 0)),
    _ja("tebas3", g(13.45), g(15.2), "rel1", (g(13.45), 9.4, 1.8, -3.6, .0, 2.4, -2.6, 60, 3), (g(14.1), 11.6, 1.9, 1.0, .0, 2.5, 1.3, 60, 0), (g(15.2), 14.0, 2.6, 2.2, .0, 3.0, 1.5, 60, -3)),
    _ja("liar", g(15.2), g(16.6), "rel1", (g(15.2), -5.2, .9, -11.0, .2, 4.6, 1.0, 66, -4), (g(16.6), -3.8, .8, -11.4, .3, 6.6, 1.0, 68, 2)),
    _ja("liar2", g(16.6), T_SAMPAI, "rel2", (g(16.6), 3.8, 1.2, 12.5, .1, 6.6, .0, 66, 4), (g(17.6), 2.8, 1.5, 12.0, .1, 4.4, .0, 64, 0), (T_SAMPAI, 1.9, 2.0, 11.0, .1, 2.4, .0, 62, -2)),
]
