# ############################################################ alat bersama adegan
HZ = 1.36                                                                      # tinggi pinggul Zems saat berdiri
RPI = rot(pi)


def seting(m, T, redup=0.0, hari=0.0, celah=0.0, nyala=0.0, silau=0.0, pusat=(0, 0, 0)):
    """redup 0..1 = dunia meredup saat kekuatan keluar; hari = jam (0 senja, .25 malam, .6 siang, 1 senja); celah = setengah lebar jurang, nyala = cahaya birunya; silau = cahaya dari pusat (hanya bila tidak ada jurang)."""
    m.uniforms.update(glint=float(redup), tm=TV[0], normalBlend=float(hari), flash=0.0 if celah > .02 else float(silau), burst=(0.0, float(celah), float(nyala)) if celah > .02 else tuple(map(float, pusat)) if silau > 0 else (0.0, 0.0, 0.0))
    if not HL.merekam():
        langit_(m)
        if celah > .02:
            jurang(m, celah)


DEBU_KINI = []
WARNA_DEBU = (4.6, 2.55, 1.55, .8)


def debu(m, c, t, r=2.0, n=8, umur=.8, kuat=.45):
    """Debu pasir yang terangkat; t negatif = belum terjadi. Digambar sebagai efek sesudah semua benda."""
    if 0 < t < 1.3 and not HL.merekam():
        DEBU_KINI.append((np.asarray(c, float), t, .62 * r, n))


def zems(m, T, o=V(0, 0, 0), yaw=0.0, id="zems", rasa=None, **a):
    return tampil(m, T, "zems", o, yaw, id=id, rasa=dict(BIASA, **(rasa or {})), **a)


def bayangan(m, T, o=V(0, 0, 0), yaw=0.0, id="bayangan", rasa=None, larut=0.0, skala=1.0, rata=None, tepi=True, **a):
    """Bayangan yang berdiri. rata = pemetaan dari By.kupas saat masih menempel di pasir atau sedang mengelupas."""
    if rata is not None:
        return By.gambar(m, lambda g_: tampil(g_, T, "zems", V(0, 0, 0), 0.0, id=id, rasa=rasa or {}, **a), larut, rata=rata, tepi=tepi)
    if skala != 1.0:
        return By.gambar(m, lambda g_: tampil(g_, T, "zems", V(0, 0, 0), 0.0, id=id, rasa=rasa or {}, **a), larut, o=np.asarray(o, float), R=rot(yaw), skala=skala)
    return By.gambar(m, lambda g_: tampil(g_, T, "zems", np.asarray(o, float), yaw, id=id, rasa=rasa or {}, **a), larut)


def tanpa_bayang(m):
    """Yang digambar sesudah ini tidak menjatuhkan bayangan ke pasir."""
    if not HL.merekam():
        m.batas_bayang = sum(x.size for x in m.i)


def _tiga(*a):
    return np.stack(np.broadcast_arrays(*a), 2)


def sabit(m, c, R, r, t, busur_=2.2, lebar_=.55, lama=.30, daya=1.0, tebal=.10, maju=0.0, warna=None):
    """Bekas tebasan: sabit menyala di bidang xy kerangka R, pusat c, melebar ke arah +y lalu menipis. t = detik sejak tebasan."""
    if not 0 < t < lama or HL.merekam():
        return
    u = t / lama
    buka = min(1.0, u / .30)
    a = np.linspace(-busur_ / 2, -busur_ / 2 + busur_ * buka, 25)[None] * np.sign(daya)
    w = np.linspace(0, 1, 5)[:, None]
    f_ = np.sin(pi * np.clip((a * np.sign(daya) + busur_ / 2) / busur_, .0, 1)) ** .7 * (1 - u) ** .6
    rr = r + maju * t - lebar_ * r * f_ * (1 - w) * .55
    q = _tiga(rr * np.sin(a), rr * np.cos(a), tebal * r * .25 * np.sin(pi * w) * f_) @ R.T + c
    m.add(q, warna or CAHAYA, float(np.clip(.25 + .9 * (1 - u), 0, 1)), None, None, False)


def gelombang_tebas(m, a, b, t, t1, R, r=3.0, r1=None, kuat=1.0, warna=None, sisa=1.0):
    """Gelombang tebasan berbentuk sabit yang melesat dari a ke b selama t1 detik; R kolom x = arah bentangnya, y = arah terbang."""
    if not 0 < t < t1 * sisa or HL.merekam():
        return
    u = t / t1
    c = lerp(np.asarray(a, float), np.asarray(b, float), u)
    rr = r + ((r1 or r) - r) * u
    s = np.linspace(-1, 1, 33)[None]
    w = np.linspace(0, 1, 5)[:, None]
    L = (1 - s * s) ** .55
    q = _tiga(rr * np.sin(1.35 * s), rr * (np.cos(1.35 * s) - .75) - rr * .34 * L * (1 - w), .05 * rr * np.sin(pi * w) * L) @ R.T + c
    m.add(q, warna or CAHAYA, .95 * kuat, None, None, False)


def kerangka_arah(d, n):
    """Kerangka untuk gelombang: y = arah terbang d, z = normal bidang n."""
    y = unit(np.asarray(d, float))
    z = np.asarray(n, float)
    z = unit(z - y * (z @ y) + 1e-9)
    return np.column_stack((np.cross(y, z), y, z))


def serpihan(m, t, c, n=18, v=7.0, besar=.5, benih=0, arah=(0, 0, 0), g_=13.0, lantai=.0, hilang=2.0, jaga=()):
    """Pecahan batu yang terlempar dan berhenti di pasir; fungsi waktu murni."""
    if not 0 < t < hilang or HL.merekam():
        return
    q = np.random.default_rng(900 + benih).random((8, n))
    a = 2 * pi * q[0]
    d = np.stack((np.cos(a) * (.3 + .7 * q[1]), .2 + .9 * q[2], np.sin(a) * (.3 + .7 * q[1])), 1) * v * (.45 + .75 * q[3])[:, None] + np.asarray(arah, float)
    c = np.asarray(c, float)
    h = c[1] - lantai - .1
    jatuh = (d[:, 1] + np.sqrt(np.maximum(0, d[:, 1] ** 2 + 2 * g_ * max(h, 0)))) / g_
    tt = np.minimum(t, jatuh)[:, None]
    p = c + d * tt - .5 * g_ * tt * tt * V(0, 1, 0)
    R = putaran((q[[5, 6, 7]].T - .5) * 15 * tt + 3 * (q[[1, 2, 3]].T - .5))
    s = besar * (.35 + .9 * q[7] ** 2) * min(1.0, t / .05) * (1 - ease(.75 * hilang, hilang, t))
    e = np.asarray(m.eye, float)
    for o_ in jaga:                                                            # pecahan di garis pandang ke muka tokoh disusutkan
        d = np.asarray(o_, float) - e
        u = np.clip(((p - e) @ d) / (d @ d), 0, 1)
        s = s * np.array([ease(1.0, 1.7, x) for x in np.linalg.norm(p - e - u[:, None] * d, axis=1)])
    for j in range(3):
        i = np.arange(n) % 3 == j
        tabur(m, G_._bongkah(20 + j), p[i], R[i], s[i])


def apung(m, T, c, r, n=14, benih=3, naik=1.0, besar=.45):
    """Batu-batu yang terangkat oleh kekuatan; naik 0..1. Batu yang menutupi tokoh dari kamera disusutkan."""
    if naik <= 0 or HL.merekam():
        return
    q = np.random.default_rng(700 + benih).random((6, n))
    a = 2 * pi * (np.arange(n) + .5 * q[0]) / n
    c = np.asarray(c, float)
    rr = r * (.75 + .6 * q[1])
    p = c + np.stack((rr * np.sin(a), (.3 + 4.4 * q[2]) * naik + .15 * np.sin(2.3 * T + 6 * q[3]), rr * np.cos(a)), 1)
    R = putaran((q[[3, 4, 5]].T - .5) * (1.6 * T + 3))
    s = besar * (.3 + .8 * q[5]) * min(1, 3 * naik)
    e = np.asarray(m.eye, float)
    for y in (1.2, 2.7):
        d = c + V(0, y, 0) - e
        u = np.clip(((p - e) @ d) / (d @ d), 0, 1)
        j_ = np.linalg.norm(p - e - u[:, None] * d, axis=1)
        s = s * np.array([ease(.9, 1.6, x) for x in j_])
    s = s * np.array([ease(1.2, 2.5, x) for x in np.linalg.norm(p - e, axis=1)])
    for j in range(3):
        i = (np.arange(n) % 3 == j) & (s > .01)
        tabur(m, G_._bongkah(20 + j), p[i], R[i], s[i])


def hantam(t, lama=.35):
    return float(np.exp(-t / (.3 * lama)) * (t > 0)) if t < 3 * lama else 0.0


def _henti(t, laju=.35, lama=.07, pulih=.09, masuk=.05):
    """Hentakan: waktu melambat sekejap tepat saat pukulan masuk."""
    return [(t - .015, 1), (t + masuk, laju), (t + masuk + lama, laju), (t + masuk + lama + pulih, 1)]


def _hentak(t, e, q, fov, miring, e2, q2, fov2, miring2, lama=.12):
    """Kunci kamera saat pukulan masuk: tersentak ke susunan baru dalam sekejap."""
    return [(t - .01, e, q, fov, miring), (t + lama, e2, q2, fov2, miring2)]


# ------------------------------------------------------------ pilar menurut cerita
PUTAR_N = lambda N, j: N if j % 2 == 0 else (-N[0], N[1], -N[2])               # pasangannya diputar setengah putaran
_NI = .50 * (rot(float(np.arctan2(23, 7)) + .9) @ V(-1, 0, 0))               # puncak pilar 5 tergelincir melintang di belakang Zems di akhir duel pertama
_NI = (float(_NI[0]), .86, float(_NI[2]))
KEJADIAN_PILAR = {0: (T_TUMBANG, "rebah", 1.6, None), 1: (T_TUMBANG, "rebah", 1.6, None), 2: (f(11.2), "rebah", 7.5, (-.5, 1)), 3: (f(11.2), "rebah", 7.5, (.5, -1)),
                  4: (T_IRIS, "luncur", 23.0, _NI), 5: (T_IRIS, "luncur", 23.0, _NI), 8: (T_IRIS, "luncur", 9.0, (-.42, .88, .22)), 9: (T_IRIS, "luncur", 9.0, (-.42, .88, .22)),
                  7: (G1 - .02, "luncur", 15.0, (.50, .84, .20))}
PILAR_HILANG = {6: g(6.0)}                                                     # teriris menjadi keping di adegan panjat


def pilar_semua(m, T, n=None, lewat=(), utuh=False):
    """Semua pilar menurut apa yang sudah terjadi pada detik T. n = nama adegan (untuk gerak lambatnya); utuh = tempat lain yang masih utuh."""
    if HL.merekam():
        return
    for j in range(len(PILAR)):
        if j in lewat:
            continue
        if utuh or (j not in KEJADIAN_PILAR and j not in PILAR_HILANG):
            pilar(m, j)
            continue
        if j in PILAR_HILANG:
            if T < (waktu(n, PILAR_HILANG[j]) if n else PILAR_HILANG[j]):
                pilar(m, j)
            else:
                a, b = pilar_iris(j, 5.0, (.25, .95, .1))
                tabur(m, b, letak_pilar(j), eye3)
            continue
        t0, gaya, y, k = KEJADIAN_PILAR[j]
        t = T - (waktu(n, t0) if n else t0)
        if t0 == T_IRIS:
            t = 1.45 * (t - .20)                                               # tergelincir sesudah gelombang tebasannya lewat
        if gaya == "rebah":
            a = k if k is not None else PILAR[j][:2]
            pilar(m, j, t, y, (.06, 1, .03), "rebah", a)
        else:
            pilar(m, j, t, y, PUTAR_N(k, j), "luncur")


def debu_pilar(m, T, n, mana=range(10)):
    """Debu dan pecahan saat pilar membentur pasir."""
    for j in mana:
        if j not in KEJADIAN_PILAR:
            continue
        t0, gaya, y, k = KEJADIAN_PILAR[j]
        t = T - waktu(n, t0)
        o, r = letak_pilar(j), PILAR[j][3]
        if gaya == "rebah":
            d = unit(V(*((k if k is not None else PILAR[j][:2])[0:1]), 0, (k if k is not None else PILAR[j][:2])[1]))
            serpihan(m, t, o + V(0, y, 0) - d * r * .6, 14, 6, .7, j, d * 2)
            for q in (.3, .6, .9):
                debu(m, o + d * (PILAR[j][2] - y) * q, t - T_REBAH, 5.0, 9, 1.0, .55)
        else:
            serpihan(m, t, o + V(0, y, 0), 16, 7, .8, j)


# ------------------------------------------------------------ bertarung: badan dan pedang ditulis terpisah
class Pendekar:
    def __init__(s, badan, pedang_):
        s.b, s.p = Gerak("zems", *sorted(badan, key=lambda q: q[0])), Gerak("zems", *[(t, dict(d, h=(0, 0, 0))) for t, d in sorted(pedang_, key=lambda q: q[0])])

    def __call__(s, T):
        h, R, kk, _, ki, _, sk = s.b(T)
        _, _, _, ka, _, D, _ = s.p(T)
        return h, R, kk, ka, ki, D, sk


_pedang0 = TP.pedang
BILAH = [None]


def _catat_pedang(m, p, D, muka_, daya=0.0, bilah=1.0):
    BILAH[0] = (np.array(p, float), unit(np.array(D, float)))
    return _pedang0(m, p, D, muka_, daya, bilah)


TP.pedang = _catat_pedang


def zems_p(m, T, g_, id, rasa=None, daya=0.0, geser=V(0, 0, 0), kiri=False, **a):
    """Zems dengan pedang terhunus menurut Pendekar; tangan kiri di saku kecuali kiri=True."""
    h, R, kk, ka, ki, D, _ = g_(T)
    return badan_bebas(m, T, "zems", h + geser, R, kk, id, rasa or {}, ka=tuple(ka), ki=tuple(ki) if kiri else None, lepas=True, arah_alat=tuple(D), daya=daya, **a)


LB = 2.02                                                                      # panjang bilah


def _sumbu(T, g_, id):
    """Letak bilah Zems terhadap sumbu duel sesudah gerak dihaluskan: (jarak bertanda, letak sepanjang bilah, normal mendatar)."""
    b = HL.Bisu()
    b.eye, b.materials = V(0, 3, 9), []
    zems_p(b, T, g_, id)
    h, R = g_(T)[:2]
    o = h - R @ V(0, HZ, 0)
    p, D = o + R @ BILAH[0][0], R @ BILAH[0][1]
    d = np.array([D[0], D[2]])
    L = np.linalg.norm(d)
    if L < .12:
        return None
    d = d / L
    s = -(p[0] * d[0] + p[2] * d[1]) / L
    n = V(-d[1], 0, d[0])
    return float(p @ n), float(s), n


class Duel:
    """Dua petarung setangkup putar 180 derajat di sekitar sumbu tegak lewat pusat: geraknya benar-benar sama, dan kedua bilah bertemu tepat di sumbu.
    Zems di sisi -z menghadap +z. kena = [(detik, sisi pedang)], tempat bilah harus menyentuh sumbu."""

    def __init__(s, nama, gerak, kena=(), pusat=(0, 0, 0), putar_=0.0, kiri=False):
        s.n, s.g, s.kena, s.c, s.A, s.kiri = nama, gerak, list(kena), np.asarray(pusat, float), rot(putar_), kiri
        s._tanda, s._titik = {}, {}

    def _geser(s, T):
        if not s.kena or HL.merekam():
            return V(0, 0, 0)
        k = min(s.kena, key=lambda q: abs(q - T))
        if abs(k - T) > .30:
            return V(0, 0, 0)
        if k not in s._tanda:
            for d in (.07, .05, .10, .03):
                q = _sumbu(k - d, s.g, s.n)
                if q is not None and -.1 < q[1] < LB + .5:
                    s._tanda[k] = 1.0 if q[0] > 0 else -1.0
                    break
            else:
                s._tanda[k] = 1.0
        q = _sumbu(T, s.g, s.n)
        if q is None or not -.35 < q[1] < LB + .35:
            return V(0, 0, 0)
        a, b, n = q
        dalam = ease(-.35, 0, b) * (1 - ease(LB, LB + .35, b))
        x = a * s._tanda[k]
        w = exp(-((T - k) / .035) ** 2)
        mau = max(x, .030)
        mau = mau + (.030 - mau) * w
        d = (mau - x) * dalam
        d = float(np.clip(d, -.45, .45))
        return n * s._tanda[k] * d

    def dunia(s, p):
        return s.c + s.A @ np.asarray(p, float)

    def titik(s, k):
        """Tempat kedua bilah benar-benar bertemu pada detik k (di dunia)."""
        if k not in s._titik:
            if s.n not in HL._jejak.get(HL._ini[0], {}):
                return s.dunia(V(0, 2.1, 0))
            dg = s._geser(k)
            b = HL.Bisu()
            b.eye, b.materials = V(0, 3, 9), []
            zems_p(b, k, s.g, s.n, geser=dg, kiri=s.kiri)
            h, R = s.g(k)[:2]
            o = h + dg - R @ V(0, HZ, 0)
            p, D = o + R @ BILAH[0][0], R @ BILAH[0][1]
            u = -(p[0] * D[0] + p[2] * D[2]) / max(1e-6, D[0] ** 2 + D[2] ** 2)
            s._titik[k] = s.dunia(V(0, float(p[1] + np.clip(u, 0, LB) * D[1]), 0))
        return s._titik[k]

    def __call__(s, m, T, rasa_z=None, rasa_b=None, daya=0.0, daya_b=None, larut=0.0, **a):
        """Gambar keduanya. Mengembalikan letak kepala Zems di dunia."""
        dg = s._geser(T)
        f_ = lambda g_, r, d_: zems_p(g_, T, s.g, s.n, r, d_, dg, s.kiri, **a)
        if HL.merekam():
            return f_(m, rasa_z, daya)
        sub = Mesh()
        sub.materials, sub.uniforms, sub.air = m.materials, m.uniforms, None
        sub.eye = s.A.T @ (np.asarray(m.eye, float) - s.c)
        k, H = f_(sub, dict(BIASA, **(rasa_z or {})), daya)
        tempel(m, sub, s.c, s.A)
        By.gambar(m, lambda g_: f_(g_, dict(rasa_b or {}), daya if daya_b is None else daya_b), larut, o=s.c, R=s.A @ RPI)
        return s.c + s.A @ k


# sikap bertemu: (ancang-ancang, arah bilah saat kena, tinggi titik temu, jarak titik temu dari pangkal bilah)
JENIS = dict(
    silang=(dict(ka=(-.80, 2.75, -.10), D=(-.40, .80, -.45)), (.62, .60, .50), 2.15, .95),
    balik=(dict(ka=(.42, 1.95, .55), D=(.85, .40, -.35)), (-.66, .52, .54), 2.10, 1.00),
    datar=(dict(ka=(-.95, 1.95, .05), D=(-.82, .20, -.53)), (.84, .12, .52), 2.00, .95),
    bawah=(dict(ka=(-.72, 1.20, .05), D=(-.45, -.55, -.70)), (.62, -.10, .78), 1.40, 1.05),
    atas=(dict(ka=(-.92, 2.75, .20), D=(-.30, .78, -.55)), (.40, .74, .54), 2.75, .90),
)
DJ = 1.42                                                                      # jarak badan ke sumbu saat bilah bertemu


def kena(t, jenis, a=.22, pulih=.16, d=DJ, pantul=.42, sisa=True):
    """Kunci pedang satu tebasan yang bertemu di sumbu tepat pada detik t, lalu terpental."""
    p, D, y, s = JENIS[jenis]
    D = unit(V(*D))
    K = V(0, y, d) - (s + .30) * D                                             # .30 = jarak genggaman ke pangkal bilah
    q = dict(ka=tuple(K), D=tuple(D))
    P = V(*p["ka"])
    r = dict(ka=tuple(lerp(K, P, pantul)), D=tuple(unit(lerp(D, unit(V(*p["D"])), pantul))))
    return [(t - a, p), (t - .07, dict(ka=tuple(lerp(P, K, .55)), D=tuple(unit(lerp(unit(V(*p["D"])), D, .62) + V(.22 * np.sign(P[0]), 0, .42))))), (t, q), (t + .03, q), (t + .03 + .4 * pulih, r)] + [(t + .03 + pulih, r)] * sisa


TAPAK_ = lambda t, z, dz=.42, x=.24: dict(r=("w", -x, 0, z - dz), l=("w", x, 0, z + dz))
SIAGA = dict(ka=(-.62, 1.72, .62), D=(-.15, .62, .77))


def bekas_duel(m, D_, t, jenis, r=1.9, lama=.24):
    """Sabit cahaya bekas tebasan di kedua sisi: biru dan ungu."""
    if not -.07 < t < lama or HL.merekam():
        return
    p, d, y, s = JENIS[jenis]
    d0, d1 = unit(V(*p["D"])), unit(V(*d))
    n = unit(np.cross(d0, d1))
    y_ = unit(d0 + d1)
    R0 = np.column_stack((np.cross(y_, n), y_, n))
    for W, w in ((eye3, CAHAYA), (RPI, UNGU_C)):
        sabit(m, D_.dunia(W @ V(-.1, y - .2, -DJ + .5)), D_.A @ W @ R0, r, t + .07, 1.9, .30, daya=-1, lama=lama, warna=w)


def e_kena(c, t, s=.8, benih=0, lantai=None):
    """Percik saat dua bilah bertemu: kilat putih, serpih biru dan ungu."""
    if not 0 < t < 1:
        return []
    return X.pukulan(c, t, .62 * s, X.ES_, lantai, 20, benih=benih, kilat=.16, laju=2.0) + X.pukulan(c, t, .5 * s, X.UNGU_, lantai, 18, benih=benih + 3, kilat=.0, laju=2.0) + X.cincin_suar(c, t, 4.2 * s, X.BAJA_, .24, .025)


def ikut(n, fn, *k, langkah=.05):
    """Kamera yang ikut: k = (detik video, geseran letak, geseran titik lihat, lensa, miring) terhadap fn(detik cerita)."""
    t = np.array([q[0] for q in k], float)
    h = PchipInterpolator(t, np.array([np.r_[q[1], q[2], q[3], q[4]] for q in k], float))
    out = []
    for a in np.linspace(t[0], t[-1], max(4, int((t[-1] - t[0]) / langkah) + 2)):
        x, c = h(a), np.asarray(fn(waktu(n, a)), float)
        out.append((float(a), tuple(c + x[:3]), tuple(c + x[3:6]), float(x[6]), float(x[7])))
    return out


def kd(D_, kunci):
    """Kunci kamera dalam koordinat duel -> dunia."""
    return [(q[0], tuple(D_.dunia(q[1])), tuple(D_.dunia(q[2])), *q[3:]) for q in kunci]


def _fz(e, q, o, lebih=0.0):
    """Titik lihat digeser ke jarak tokoh supaya ia paling tajam."""
    e, q = np.array(e, float), np.array(q, float)
    return tuple(e + unit(q - e) * (lebih + np.linalg.norm(e - np.asarray(o, float))))


def petir(m, a, b, T, n=7, r=.05, goyang=.5, bahan=None, kuat=1.0):
    """Petir bergerigi dari a ke b, berubah 15 kali per detik."""
    if HL.merekam():
        return
    q = np.random.default_rng(int(T * 15) * 7 + n).normal(size=(n + 1, 3)) * goyang
    q[0] = q[-1] = 0
    p = np.asarray(a, float) + np.linspace(0, 1, n + 1)[:, None] * (np.asarray(b, float) - a) + q
    for x, y in zip(p, p[1:]):
        m.rod(x, y, r, bahan or CAHAYA, kuat, 6)


def keliling(D_, *k):
    """Kamera mengitari duel: (detik, sudut derajat dari sisi bayangan, jarak, tinggi, tinggi titik lihat, lensa, miring[, geser sepanjang sumbu]). 90 = dari samping."""
    out = []
    K = np.array([[*q, *([0.0] * (8 - len(q)))] for q in k], float)
    t = np.linspace(K[0, 0], K[-1, 0], max(3, int((K[-1, 0] - K[0, 0]) / .07) + 2))
    h = PchipInterpolator(K[:, 0], K[:, 1:])
    for a in t:
        s_, r, y, q, l, b, z = h(a)
        s_ = np.deg2rad(s_)
        out.append((float(a), tuple(D_.dunia(V(r * sin(s_), y, z + r * cos(s_)))), tuple(D_.dunia(V(0, q, z))), float(l), float(b)))
    return out


def pas(n, D_, kunci, batas=.60, kepala=True, kmaks=2.6):
    """Mundurkan dan geser kamera secukupnya supaya kepala KEDUA petarung selalu ada di layar. kunci = hasil keliling() atau kd()."""
    K = np.array([np.r_[q[0], q[1], q[2], q[3], q[4]] for q in kunci], float)
    t = np.linspace(K[0, 0], K[-1, 0], max(6, int((K[-1, 0] - K[0, 0]) / .04) + 2))
    X_ = PchipInterpolator(K[:, 0], K[:, 1:])(t)
    hasil = []
    for a, x in zip(t, X_):
        h, R = D_.g(waktu(n, float(a)))[:2]
        z = h + R @ V(0, .95, 0)
        P = [D_.dunia(z), D_.dunia(RPI @ z)]
        e, q = x[:3].copy(), x[3:6].copy()
        f = tan_(x[6]) * .5625
        for _ in range(4):
            d = unit(q - e)
            r = unit(np.cross(d, (0, 1, 0)))
            k = 1.0
            while k < kmaks:
                E_ = q + k * (e - q)
                u = [((p - E_) @ r) / max(.3, (p - E_) @ d) / f for p in P]
                if max(u) - min(u) < 2 * batas and min((p - E_) @ d for p in P) > 1.6:
                    break
                k += .03
            e = q + k * (e - q)
            c = .5 * (max(u) + min(u)) * f * np.linalg.norm(q - e)
            e, q = e + .75 * c * r, q + .75 * c * r
        hasil.append(np.r_[e, q])
    Y = np.array(hasil)
    from scipy.ndimage import gaussian_filter1d
    Y = gaussian_filter1d(Y, 1.6, axis=0, mode="nearest")
    return [(float(a), tuple(y[:3]), tuple(y[3:]), float(x[6]), float(x[7])) for a, y, x in zip(t, Y, X_)]


def tan_(fov):
    return float(np.tan(np.deg2rad(fov) / 2))
