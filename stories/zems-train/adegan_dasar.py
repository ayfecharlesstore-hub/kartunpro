# ############################################################ alat bersama adegan
HZ = 1.36
NYALA = [1.0]


def seting(m, T, redup=0.0, silau=0.0, pusat=(0, 0, 0), langit=True):
    """redup = dunia meredup saat kekuatan keluar."""
    m.uniforms.update(glint=float(redup), tm=TV[0], normalBlend=0.0, flash=float(silau), burst=tuple(map(float, pusat)) if silau > 0 else (0.0, 0.0, 0.0))
    if langit and not HL.merekam():
        langit_k(m)


DEBU_KINI = []
WARNA_DEBU = (3.9, 3.5, 3.9, .85)


def debu(m, c, t, r=2.0, n=8, umur=.8, kuat=.45):
    """Debu batu yang terangkat; t negatif = belum terjadi. Digambar sebagai efek sesudah semua benda."""
    if 0 < t < 1.3 and not HL.merekam():
        DEBU_KINI.append((np.asarray(c, float), t, .62 * r, n))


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


def kerangka_arah(d, n):
    """Kerangka untuk gelombang: y = arah terbang d, z = normal bidang n."""
    y = unit(np.asarray(d, float))
    z = np.asarray(n, float)
    z = unit(z - y * (z @ y) + 1e-9)
    return np.column_stack((np.cross(y, z), y, z))


def hantam(t, lama=.35):
    return float(np.exp(-t / (.3 * lama)) * (t > 0)) if t < 3 * lama else 0.0


def _henti(t, laju=.35, lama=.07, pulih=.09, masuk=.05):
    """Hentakan: waktu melambat sekejap tepat saat pukulan masuk."""
    return [(t - .015, 1), (t + masuk, laju), (t + masuk + lama, laju), (t + masuk + lama + pulih, 1)]


def ikut(n, fn, *k, langkah=.05):
    """Kamera yang ikut: k = (detik video, geseran letak, geseran titik lihat, lensa, miring) terhadap fn(detik cerita)."""
    t = np.array([q[0] for q in k], float)
    h = PchipInterpolator(t, np.array([np.r_[q[1], q[2], q[3], q[4]] for q in k], float))
    out = []
    for a in np.linspace(t[0], t[-1], max(4, int((t[-1] - t[0]) / langkah) + 2)):
        x, c = h(a), np.asarray(fn(waktu(n, a)), float)
        out.append((float(a), tuple(c + x[:3]), tuple(c + x[3:6]), float(x[6]), float(x[7])))
    return out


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
        tabur(m, _bongkah(j), p[i], R[i], s[i])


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
        tabur(m, _bongkah(j), p[i], R[i], s[i])


def zems(m, T, o=V(0, 0, 0), yaw=0.0, id="zems", rasa=None, **a):
    return tampil(m, T, "zems", o, yaw, id=id, rasa=dict(BIASA, **(rasa or {})), **a)


VL, LZ = 8.2, 1.62                                                              # laju lari dan panjang langkah Zems


def lari(m, T, o0, t0=0.0, yaw=0.0, id="zems", v=VL, rasa=None, tambah=None, **a):
    """Zems berlari lurus dengan tangan di saku; o0 = letak pada detik t0."""
    from engine.animation import steps
    o0, A, fase = np.asarray(o0, float), rot(yaw), (T - t0) * v / LZ
    kaki = steps(fase, lambda j, d: o0 + A @ V(.15 * d, 0, (j + .5) * LZ), contact=.62)
    a.setdefault("lean", .22)
    a.setdefault("bob", .15 * sin(fase * pi) ** 2 - .05)
    a.setdefault("bank", .060 * cos(fase * pi))
    a["turn"] = a.get("turn", 0.) + .05 * cos(fase * pi)
    return tampil(m, T, "zems", o0 + A[:, 2] * fase * LZ, yaw, feet=kaki, id=id, rasa=dict(BIASA, **(rasa or {})), **a)


def sorot(p, lebar_=1.0):
    FOKUS[:] = [np.asarray(p, float), lebar_]


def brakk(m, T, o=V(0, 0, 0), yaw=0.0, id="brakk", D=(.06, 1, .06), muka_=(0, 0, 1), alat=True, L=(L0, L1), papan_=1.0, dua=False, jet=0.0, gosong=0.0, rasa=None, **a):
    """Kapten Brakk. D = arah batang rambu STOP (koordinat tokoh); dua = tangan kiri ikut memegang batangnya."""
    JET[0], GOSONG[0] = float(jet), float(gosong)
    D = unit(V(*D))
    a.setdefault("ka", (-.78, 1.75, .42))
    if alat:
        q = dict(jenis="gagang", D=D, r=.062)
        if dua:
            a["ki"] = tuple(np.asarray(a["ka"], float) + (.62 if dua is True else dua) * D)
        a["pegang"] = (q, dict(q) if dua else None)
    r = tampil(m, T, "brakk", np.asarray(o, float), yaw, id=id, rasa=dict(dict(marah=.45, mata=.95, senyum=.05), **(rasa or {})), **a)
    if alat and not HL.merekam():
        p = np.asarray(TP.LETAK["titik"][0], float)
        A = rot(yaw)
        D_ = A @ D
        if dua:
            D_ = unit(np.asarray(TP.LETAK["titik"][1], float) - p)
        rambu(m, p, D_, A @ V(*muka_), L, papan_, 1.0)
    JET[0], GOSONG[0] = 0.0, 0.0
    return r


def jalur(nama, fn, t0, t1, cahaya="siang", lebar=26, pusat=None, langkah=.05, sd=.03):
    """Kamera dari fungsi: fn(t) -> (mata, titik lihat, lensa, miring); diteruskan melewati kedua potongan."""
    t0 = round(t0 * 30) / 30
    ts = np.arange(t0 - .9, t1 + .95, langkah)
    k = []
    for t in ts:
        e, q, fv, b = fn(float(t))
        k.append((float(t), tuple(map(float, e)), tuple(map(float, q)), float(np.clip(fv, 20, 86)), float(b)))
    if pusat is None:
        e, q, *_ = fn(.5 * (t0 + t1))
        pusat = (q[0], 0, q[2])
    return Shot(nama, max(0, t0), k, light=cahaya, shadow=(tuple(map(float, pusat)), lebar), sd=sd)


def antar(t, *k):
    """Kunci (detik, nilai...) untuk kamera: di antara kunci halus, di luar kunci diteruskan lurus dengan laju akhir."""
    a = np.array([q[0] for q in k], float)
    v = np.array([np.concatenate([np.atleast_1d(np.asarray(x, float)) for x in q[1:]]) for q in k])
    if len(a) == 1:
        return v[0]
    p = PchipInterpolator(a, v)
    if t < a[0]:
        return v[0] + (v[1] - v[0]) / (a[1] - a[0]) * max(t - a[0], -.5) * .8
    if t > a[-1]:
        return v[-1] + (v[-1] - v[-2]) / (a[-1] - a[-2]) * min(t - a[-1], .5) * .8
    return p(t)


def barisan(n, lebar_, jarak, maju, benih=0, acak=.22):
    """Letak n orang berbaris: (x, -jarak ke belakang)."""
    w = int(round(2 * lebar_ / jarak)) + 1
    q = np.random.default_rng(benih).random((n, 2)) - .5
    i = np.arange(n)
    x = -lebar_ + (i % w) * jarak + (i // w % 2 - .5) * jarak * .5 + acak * q[:, 0] * 2
    z = -(i // w) * maju + acak * q[:, 1] * 2
    return x, z


WAJAH_K = dict(mata=.80, marah=.55, alis=-.35, senyum=.04)
WAJAH_L = dict(marah=1.0, mata=1.05, buka=.85, senyum=.1)                       # Brakk berteriak saat bertarung


class Pedang2:
    """Ayunan pedang Zems: kunci (detik, ka, D) koordinat Zems."""

    def __init__(s, *k):
        t = np.array([q[0] for q in k], float)
        s.t = np.maximum.accumulate(t - .004 * np.arange(len(t))) + .004 * np.arange(len(t))
        s.h = PchipInterpolator(s.t, np.array([np.r_[q[1], unit(V(*q[2]))] for q in k], float))

    def __call__(s, T):
        x = s.h(np.clip(T, s.t[0], s.t[-1]))
        return tuple(x[:3]), tuple(unit(x[3:6]))
