# ############################################################ lantai 13: penghuni yang membenci Vorg
GEROMBOL = [(-2.1, 7.0, "hijau", 1.0), (.3, 6.6, "ungu", 1.05), (2.4, 7.2, "hijau", .95), (-3.6, 8.9, "ungu", 1.0), (-1.1, 9.2, "jingga", 1.15), (1.3, 9.0, "hijau", 1.0), (3.7, 9.1, "ungu", 1.1), (-2.5, 11.4, "hijau", 1.15), (.2, 11.6, "ungu", 1.2), (2.7, 11.5, "jingga", 1.1), (-4.9, 11.0, "hijau", 1.0), (4.9, 11.3, "hijau", 1.0)]


def gerombol(m, T, lewat=(), maju=0.0, teriak=0.0):
    if HL.merekam():
        return
    for j, (x, z, n, s) in enumerate(GEROMBOL):
        if j not in lewat and not dekat_lensa(m, V(x, 1.5, z - 3.0 * maju), 4.2):
            a = sin(5.1 * T + 1.9 * j)
            k = V(x * (1 - .25 * maju), 1.50 * s + .10 * abs(a) + .25 * teriak * abs(sin(9 * T + j)), z - 3.0 * maju)
            w = .55 + .55 * teriak
            setan(m, k, rot(pi + .25 * np.sign(x) * min(1, abs(x) / 3) * 1.0) @ roll(.07 * a), n, s, 0, (-1.15, .35 + w + .18 * a, .75), (1.15, .35 + w - .18 * a, .75), (-.42, -1.45, .1), (.42, -1.45, .1))


def milik(m, T):
    """Pintu terbuka: dari belakang keduanya terlihat gerombolan di penjara."""
    b = bicara(T, *U["your monsters"][:2])
    seting(m, T)
    ruang(m, "penjara")
    lift(m, depan=ease(T_BUKA, T_BUKA + .50, T), nomor="13", papan=1, tanpa=("depan",) if m_shot(m) == "milik2" else ())
    if m_shot(m) == "milik" and not HL.merekam():
        gerombol(m, T, maju=.10 * ease(T_MILIKMU, T_BENCI, T), teriak=.15)
        return
    gerombol(m, T, maju=.10 * ease(T_MILIKMU, T_BENCI, T), teriak=ease(T_BENCI - .1, T_BENCI + .2, T))
    zems(m, T, ZP + V(0, 0, .35), .05, "mz", turn=.28 * ease(mulai("your monsters"), mulai("your monsters") + .25, T), rasa=dict(buka=.8 * b, mata=.95, alis=.35, marah=0, lirik=(.8, .5)))
    vorg(m, T, VP + V(0, 0, .25), .02, "mv", bob=-.10, lean=-.12, ka=(-.60, 1.9, .70), ki=(.60, 1.9, .70), jari=("kertas", "kertas"), arah=(V(0, 1, .2), V(0, 1, .2)), telapak=(V(0, 0, 1), V(0, 0, 1)), rasa=dict(mata=1.35, marah=0, alis=.9, sedih=.3, senyum=-.5))


milik2 = milik


def benci(m, T):
    b = bicara(T, *U["they hate me"][:2])
    seting(m, T)
    lift(m, depan=1.0, nomor="13", papan=1, tanpa=("depan",))
    k = ease(mulai("they hate me") + .35, mulai("they hate me") + .55, T)
    zems(m, T, ZP + V(0, 0, .35), .05, "bz", rasa=dict(mata=.78, marah=.3, lirik=(.0, 0)))
    vorg(m, T, VP + V(0, 0, .25), .02, "bv", bob=-.04, lean=.06 + .10 * k, ka=tuple(lerp(V(-.60, 1.9, .70), V(-1.05, 2.0, .55), k)), ki=tuple(lerp(V(.60, 1.9, .70), V(.80, 2.1, .85), k)), jari=("kertas", "kertas"), telapak=(V(0, .5, 1), V(0, .5, 1)), rasa=dict(buka=1.2 * b, mata=1.25, marah=.5, alis=.5, sedih=.4, senyum=-.5))


BIDIKAN_LANTAI = [
    bidik("milik", [(T_MILIKMU - .28, (-.20, 2.95, -.9), (.0, 1.25, 7), 56, 4), (mulai("your monsters") + .18, (-.10, 2.75, .9), (.0, .95, 7), 52, 1)], "dalam_"),
    bidik("milik2", [(mulai("your monsters") + .18, (-1.95, 2.55, 4.1), (-1.02, 2.80, 1.0), 50, -3), (T_BENCI, (-1.90, 2.6, 3.9), (-1.00, 2.84, 1.0), 49, -2)], "dalam"),
    bidik("benci", [(T_BENCI, (.25, 3.7, 4.4), (.70, 4.30, 0), 54, 4), (F0 - .16, (.20, 3.6, 3.9), (.70, 4.38, 0), 54, 2)], "dalam"),
]
