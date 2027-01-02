# ############################################################ SESUDAH AKSI 3: sampai, tetapi keretanya salah
ZZ9, ZB9 = -2.8, 2.6


def _tengkurap(T, x, z, angkat=0.0):
    """Kerangka Brakk tengkurap di atap, kepala ke arah Zems (-z)."""
    return dict(x=x, z=z, angkat=angkat)


def sampai(m, T):
    """Zems menyarungkan tangannya kembali ke saku; Brakk hangus tergeletak di belakangnya."""
    rel(m, T)
    a, b = U["made it"][:2]
    zems(m, T, AT(T, 0, 0, ZZ9), 0.0, id="n1", feet=kaki_(T, 0, ZZ9, 0.0), angin=.5, turn=-.04, nod=-.06 + .05 * denyut(a, a + .4, T), rasa=dict(buka=bicara(T, a, b), mata=.80, senyum=.16, marah=0, lirik=(.0, .65 * denyut(T_SAMPAI - .05, a + .05, T))))
    if not HL.merekam():
        telungkup(m, T, AT(T, 1.3, .62, ZB9 - 9.5), .25, 0.)


def telungkup(m, T, h_, yaw, angkat, rasa=None, tunjuk=0.0, buka=0.0):
    """Brakk hangus tengkurap bertumpu pada siku; kepala ke arah yaw. angkat 0..1 = kepala dan dada naik."""
    R = rot(yaw) @ tilt(pi / 2 - .12 - .30 * angkat)
    s = Mesh()
    o = np.asarray(h_, float) - R @ V(0, 1.36 * 1.42, 0)
    s.materials, s.eye, s.uniforms, s.air = m.materials, R.T @ (np.asarray(m.eye, float) - o), m.uniforms, None
    JET[0], GOSONG[0] = -1.0, 1.0
    HL.AKTIF, a_ = False, HL.AKTIF
    ki = lerp(V(.62, 2.55, .62), V(1.15, 2.95, .55), tunjuk)
    tampil(s, T, "brakk", V(0, 0, 0), 0.0, id="telungkup", ka=(-.62, 2.55, .62), ki=tuple(ki), jari=("kertas", "tunjuk" if tunjuk > .3 else "kertas"), arah=(V(0, 1, 0), V(.75, .6, .0) if tunjuk > .3 else V(0, 1, 0)), nod=-.95 * angkat - .1, feet=[(V(-.30, -.05, .0), None, tilt(.9)), (V(.30, -.02, -.05), None, tilt(.9))], rasa=dict(dict(mata=.9, sedih=.6, marah=0, buka=buka), **(rasa or {})))
    HL.AKTIF = a_
    JET[0], GOSONG[0] = 0., 0.
    tempel(m, s, o, R)


def salah(m, T):
    """Brakk mengangkat kepala: kereta yang salah."""
    rel(m, T)
    a, b = U["zems"][:2]
    c, d = U["this is the wrong train"][:2]
    k = ease(T_ZEMS + .02, T_ZEMS + .32, T)
    if not HL.merekam():
        telungkup(m, T, AT(T, 0, .62, 2.6), pi, k, dict(mata=.85 + .15 * k, sedih=.55), 0., bicara(T, a, b, 1.3) + bicara(T, c, d, 1.3))


@di_efek
def e_salah(T, eye):                                                           # asap tipis dari rambutnya
    d = []
    for j in range(3):
        u = (T * 1.3 + j / 3) % 1.0
        d += X.debu_(AT(T, .1 * (j - 1), 2.3 + .8 * u, -.75 - .9 * u), .12 + .55 * u, .42, T, j, (1.5, 1.4, 1.5, .55), 4)
    return d


def papan_k(m, T):
    """Papan tujuan kereta ini: NOT IN SERVICE."""
    rel(m, T)


def oh_(m, T):
    rel(m, T)
    a, b = U["oh"][:2]
    zems(m, T, AT(T, 0, 0, ZZ9), 0.0, id="n2", feet=kaki_(T, 0, ZZ9, 0.0), angin=.5, turn=.04, nod=-.03, rasa=dict(buka=bicara(T, a, b, 1.1), mata=.98, alis=.35, marah=0, senyum=-.05))


OK3 = V(XK - 13, 0, float(AT(T_AKHIR)[2]) + 13)                               # kereta yang benar: diam di rel sebelah, mukanya menghadap kita


def kereta_benar(m):
    s = Mesh()
    R = rot(pi)
    o = OK3 + V(0, 0, PG / 2)
    s.materials, s.eye, s.uniforms, s.air = m.materials, R.T @ (np.asarray(m.eye, float) - o), m.uniforms, None
    kereta(s, V(0, 0, 0), 4, "LAST TRAIN")
    tempel(m, s, o, R)


def benar(m, T):
    """Brakk menunjuk kereta yang benar di rel sebelah."""
    rel(m, T)
    a, b = U["the right one leaves in sixty seconds"][:2]
    k = ease(T_BENAR + .05, T_BENAR + .35, T)
    if HL.merekam():
        return
    kereta_benar(m)
    telungkup(m, T, AT(T, 0, .62, 2.6), pi, 1.0, dict(mata=1.05, sedih=.1, alis=.3), k, bicara(T, a, b, 1.25))


benar2 = benar
BIDIKAN_AKHIR = [
    _ja("sampai", T_SAMPAI, T_ZEMS, "rel1", (T_SAMPAI, -1.5, 2.1, ZZ9 + 6.0, .1, 2.4, ZZ9, 56, -3), (T_ZEMS, -.6, 2.35, ZZ9 + 4.5, .05, 2.6, ZZ9, 53, 0)),
    _ja("salah", T_ZEMS, T_PAPAN, "rel2_", (T_ZEMS, 1.5, 1.0, -6.4, .0, 1.45, -.2, 56, 4), (T_PAPAN, .6, 1.35, -5.3, .0, 1.55, -.2, 52, 0)),
    jalur("papan_k", lambda t: (lambda q: (V(XK, 0, kz(t) + PG / 2) + V(*q[:3]), V(XK, 0, kz(t) + PG / 2) + V(*q[3:6]), q[6], q[7]))(antar(t, (T_PAPAN, -3.4, 4.4, 11.4, .0, 5.2, 0, 54, -4), (T_OH, -2.6, 4.6, 10.4, .0, 5.3, 0, 53, -2))), T_PAPAN, T_OH, "rel1", 24),
    _ja("oh_", T_OH, T_BENAR, "rel1", (T_OH, .8, 2.45, ZZ9 + 4.1, .0, 2.62, ZZ9, 50, 2), (T_BENAR, .5, 2.5, ZZ9 + 3.7, .0, 2.66, ZZ9, 48, 0)),
    _ja("benar", T_BENAR, T_BENAR + 1.15, "rel2_", (T_BENAR, 1.9, 1.5, -5.9, -.1, 1.7, -.2, 54, 3), (T_BENAR + 1.15, 1.1, 1.7, -5.5, -.3, 1.8, -.2, 54, 0)),
    _ja("benar2", T_BENAR + 1.15, T_AKHIR, "rel2_", (T_BENAR + 1.15, 3.4, 4.2, -7.8, -6.0, 1.9, 12, 56, -3), (T_AKHIR, 1.4, 3.9, -7.0, -6.4, 1.5, 9.5, 58, 0)),
]
