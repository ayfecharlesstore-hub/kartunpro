# ############################################################ PEMBUKA: gambar pertama = gambar terakhir
ZA = -236.0                                                                    # letak Zems pada detik 0
A_SEAM, A_BUKA = T_AKHIR - LAMA, T_STASIUN
XK_, ZK_ = barisan(100, 8.2, 1.32, 1.75, 4)
zA = lambda t: ZA + VL * t


def kejaran(m, T, z, x=XK_, dz=ZK_, v=VL, jarak=4.6, rem=None):
    """Seratus prajurit mengejar; z = letak Zems."""
    if HL.merekam():
        return
    j = np.arange(len(x))
    gx = x + .16 * np.sin(1.3 * T + 1.7 * j)
    p = np.stack((gx, np.where(np.abs(gx) > LJ, .27, 0.), z - jarak + dz + .22 * np.sin(1.1 * T + 2.3 * j)), 1)
    pasukan(m, p, .05 * np.sin(1.3 * T + 1.7 * j + 1.5), fase=v * T / (2 * LANGKAH) + .37 * j, s=.97 + .05 * np.sin(5.1 * j))


def awal(m, T):
    seting(m, T)
    lari(m, T, V(0, 0, zA(0)), 0.0, rasa=dict(mata=.80, marah=.10, alis=-.25), turn=-.06, nod=-.16, angin=.35)
    kejaran(m, T, zA(T))


def e_awal(T, eye):
    return []


def kam_awal(t):
    """Gerak kamera pembuka; dipakai juga oleh penutup dengan detik negatif."""
    q = antar(t, (A_SEAM, 2.6, 2.35, 9.4, .1, 2.15, 60, 3.0), (-.55, .95, 1.75, 6.6, .02, 2.55, 58, 1.4), (0, .70, 1.62, 6.05, .0, 2.60, 58, 1.0), (.9, .15, 1.50, 5.55, -.02, 2.66, 58, 0.0), (2.2, -1.1, 1.45, 5.3, -.05, 2.66, 60, -2.6))
    z = zA(t)
    return V(q[0], q[1], z + q[2]), V(q[3], q[4], z), q[5], q[6]


# ------------------------------------------------------------ kereta terakhir menunggu di stasiun
OK2 = V(XK + 13, 0, Z_ST + 24)                                                 # gerbong depan kereta yang benar


def stasiun_(m, T):
    seting(m, T)
    if HL.merekam():
        return
    kereta(m, OK2, 5, "LAST TRAIN")
    k = .5 + .5 * sin(9 * T)                                                   # lampu peringatan pintu berkedip
    for j in range(3):
        bola(m, OK2 + V(LG_ + .12, 5.0, 8 - 8 * j), V(.14, .22, .22), NYALA_K, eye3, .05, 1 if k > .5 else 0, 9, 7)


# ------------------------------------------------------------ seratus musuh menghadang
ZW = -104.0                                                                    # baris terdepan
XW, DW = barisan(100, 6.0, 1.34, 1.55, 9, .10)
PW = np.stack((XW, 0 * XW, ZW - DW), 1)
PB = V(0, 3.0, ZW + 18.2)                                                      # Brakk di atas barikade
zH = lambda t: ZW - 33.5 + VL * (t - T_HADANG)


def barikade(m, c, w=7.0):
    """Barikade kuning hitam tempat Brakk berdiri."""
    c = np.asarray(c, float)
    kotak(m, c + V(0, 1.5, 0), (w, 3.0, 2.6), CAT, 33, eye3, .08)
    for s in (-1, 1):
        for x in np.arange(-w / 2 + .2, w / 2 - 1.0, 1.7):
            p = np.array([[c + V(x, .12, 1.32 * s), c + V(x + .75, .12, 1.32 * s)], [c + V(x + .9, 2.88, 1.32 * s), c + V(min(w / 2, x + 1.65), 2.88, 1.32 * s)]])
            if s < 0:
                p = p[:, ::-1]
            m.add(p, CAT, 21, np.broadcast_to(V(0, 0, s), p.shape))
        bola(m, c + V(s * (w / 2 - .5), 3.25, 0), V(.34, .34, .34), NYALA_K, eye3, .05, 1, 13, 9)


def tembok(m, T, ayun=0.0, tinggal=None):
    """Seratus prajurit berperisai menghadap Zems (ke arah -z)."""
    if HL.merekam():
        return
    i = np.ones(100, bool) if tinggal is None else tinggal
    j = np.arange(100)[i]
    b = .05 * np.abs(np.sin(5.2 * T + .7 * (j % 10))) + ayun * .28 * np.maximum(0, np.sin(13 * T - .5 * (j // 10)))
    pasukan(m, PW[i] + np.stack((0 * b, b, 0 * b), 1), pi + .05 * np.sin(1.7 * j), pose="jaga", ke="terkam", w=.55 * ayun * np.maximum(0, np.sin(13 * T - .5 * (j // 10))))


def hadang(m, T):
    seting(m, T)
    z = zH(T)
    lari(m, T, V(0, 0, zH(T_HADANG)), T_HADANG, id="hz", nod=-.05, angin=.3)
    tembok(m, T)
    if not HL.merekam():
        barikade(m, V(0, 0, PB[2]))
    u = ease(T_HADANG + .2, T_HADANG + .9, T)
    brakk(m, T, PB, pi, "hb", ka=tuple(lerp(V(-.78, 1.75, .42), V(-.82, 2.35, .35), u)), D=(-.05, 1, .05), rasa=dict(marah=.8))


def permisi(m, T):
    seting(m, T)
    u = mulai("excuse me")
    lari(m, T, V(0, 0, ZW - 16.5), T_PERMISI, id="pz", turn=.10, nod=-.13 + .05 * denyut(u, u + .4, T), angin=.35, rasa=dict(buka=bicara(T, *U["excuse me"][:2]), alis=.25 * denyut(u - .1, u + .6, T) - .2, mata=.86, marah=0))
    if not HL.merekam():
        kejaran(m, T, ZW - 16.5 + VL * (T - T_PERMISI), jarak=6.5)


def brakka(m, T):
    """Brakk mengangkat rambu STOP di depan pasukannya."""
    seting(m, T)
    a, b = U["nobody gets past my army"][:2]
    n = max(hantam(T - a - .02, 1.1), hantam(T - (b - .52), 1.3))
    u = ease(a - .12, a + .10, T)
    brakk(m, T, PB, pi, "b1", ka=tuple(lerp(V(-.80, 1.60, .42), V(-.80, 1.72, .62), u) + V(-.02, .14, .16) * n), ki=tuple(lerp(V(.74, 1.5, .3), V(.92, 1.95, .62), u) + V(.1, .14, .1) * n), jari=(None, "batu"), D=(-.20, .95, .22 + .34 * n), lean=.05 + .09 * n, nod=-.02 + .05 * n, turn=-.05,
          rasa=dict(marah=.9, mata=1.02 + .08 * n, buka=bicara(T, a, b, 1.1)))
    if not HL.merekam():
        barikade(m, V(0, 0, PB[2]))
        tembok(m, T, ease(a, a + .25, T))


BIDIKAN_CERITA = [
    jalur("awal", kam_awal, 0, T_STASIUN, "depan", 24, (0, 0, zA(1.0) - 6)),
    jalur("stasiun_", lambda t: (lambda q: (OK2 + V(*q[:3]), OK2 + V(*q[3:6]), q[6], q[7]))(antar(t, (T_STASIUN, -8.5, 2.6, 31, .4, 4.3, 12, 60, -5), (2.75, -3.6, 3.7, 22.5, .1, 4.9, 12, 54, -1), (T_HADANG, -1.7, 4.7, 21.0, .0, 5.35, 12, 50, 0))), T_STASIUN, T_HADANG, "depan"),
    jalur("hadang", lambda t: (lambda q: (V(q[0], q[1], zH(t) + q[2]), V(q[3], q[4], lerp(zH(t), ZW + 8, q[5])), q[6], q[7]))(antar(t, (T_HADANG, 1.5, 1.7, -6.0, 0, 3.0, .45, 60, 4), (T_HADANG + 1.0, 1.2, 4.6, -7.6, 0, 2.6, .8, 62, 1), (T_PERMISI, .2, 7.4, -9.0, 0, 2.2, .95, 63, 0))), T_HADANG, T_PERMISI, "depan_", 32, (0, 0, ZW - 6)),
    jalur("permisi", lambda t: (lambda q: (V(q[0], q[1], ZW - 16.5 + VL * (t - T_PERMISI) + q[2]), V(q[3], q[4], ZW - 16.5 + VL * (t - T_PERMISI)), q[5], q[6]))(antar(t, (T_PERMISI, 1.15, 2.35, 4.7, .02, 2.62, 54, 2), (T_BRAKK1, .75, 2.40, 4.2, .0, 2.66, 52, 0))), T_PERMISI, T_BRAKK1, "depan", 18),
    jalur("brakka", lambda t: (lambda q: (PB + V(*q[:3]), PB + V(*q[3:6]), q[6], q[7]))(antar(t, (T_BRAKK1, 1.9, 1.0, -9.4, .55, 3.7, 0, 60, -4), (T_BRAKK1 + .9, 1.1, 1.9, -7.9, .50, 3.95, 0, 58, -1), (F0, .5, 2.6, -6.9, .45, 4.15, 0, 56, 1))), T_BRAKK1, F0, "depan_", 20),
    jalur("awal9", lambda t: kam_awal(t - LAMA), T_AKHIR, LAMA, "depan", 24, (0, 0, zA(1.0) - 6)),
]
