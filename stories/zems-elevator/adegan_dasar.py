# ############################################################ alat bersama adegan
HZ = 1.36
NYALA = [1.0]


def seting(m, T, redup=0.0, silau=0.0, pusat=(0, 0, 0), langit=False):
    """redup = dunia meredup saat kekuatan keluar."""
    m.uniforms.update(glint=float(redup), tm=TV[0], normalBlend=0.0, flash=float(silau), burst=tuple(map(float, pusat)) if silau > 0 else (0.0, 0.0, 0.0))
    if langit and not HL.merekam():
        langit_m(m)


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


def vorg(m, T, o=V(0, 0, 0), yaw=0.0, id="vorg", rasa=None, **a):
    return tampil(m, T, "vorg", np.asarray(o, float), yaw, id=id, rasa=dict(dict(marah=.35, mata=.95, senyum=.05), **(rasa or {})), **a)


class Pukul:
    """Tangan dan badan Vorg menurut kunci: (detik, ka, ki, turn, lean, bob)."""

    def __init__(s, *k):
        t = np.array([q[0] for q in k], float)
        s.t = np.maximum.accumulate(t - .004 * np.arange(len(t))) + .004 * np.arange(len(t))
        s.h = PchipInterpolator(s.t, np.array([np.r_[q[1], q[2], q[3], q[4], q[5]] for q in k], float))

    def __call__(s, T):
        x = s.h(np.clip(T, s.t[0], s.t[-1]))
        return dict(ka=tuple(x[:3]), ki=tuple(x[3:6]), turn=float(x[6]), lean=float(x[7]), bob=float(x[8]))


WAJAH_K = dict(mata=.80, marah=.55, alis=-.35, senyum=.04)
WAJAH_L = dict(marah=1.0, mata=1.05, buka=.85, senyum=.1)                       # Vorg berteriak saat bertarung
SIAGA = ((-.62, 1.95, .78), (.62, 1.95, .78))                                  # kuda-kuda tinju Vorg


class Pedang2:
    """Ayunan pedang Zems: kunci (detik, ka, D) koordinat Zems."""

    def __init__(s, *k):
        t = np.array([q[0] for q in k], float)
        s.t = np.maximum.accumulate(t - .004 * np.arange(len(t))) + .004 * np.arange(len(t))
        s.h = PchipInterpolator(s.t, np.array([np.r_[q[1], unit(V(*q[2]))] for q in k], float))

    def __call__(s, T):
        x = s.h(np.clip(T, s.t[0], s.t[-1]))
        return tuple(x[:3]), tuple(unit(x[3:6]))
