# ############################################################ alat bersama adegan
def seting(m, T, redup=.22, silau=0.0, pusat=(0, 0, 0)):
    m.uniforms.update(glint=float(redup), tm=TV[0] + 100, normalBlend=.6, flash=float(silau), burst=tuple(map(float, pusat)) if silau > 0 else (0.0, 0.0, 0.0))
    if not HL.merekam():
        langit_(m)


def nenek(m, T, o, yaw=0.0, id="nenek", rasa=None, jr=None, **a):
    """jr = (arah jarum kanan, kiri) koordinat tokoh bila jarum di tangan; None = tangan kosong dan jarum di sanggul."""
    JARUM["tangan"] = 0.0 if jr is None else 1.0
    if jr is not None:
        a["pegang"] = tuple(None if d is None else dict(jenis="gagang", D=unit(V(*d)), r=.05) for d in jr)
    x = tampil(m, T, "nenek", o, yaw, id=id, rasa=dict(dict(mata=.95, senyum=.25, marah=.1), **(rasa or {})), **a)
    if jr is not None and not HL.merekam():
        for c, d in zip(LETAK["titik"], jr):
            if d is not None:
                e = rot(yaw) @ unit(V(*d))
                jarum(m, np.asarray(c, float) + .84 * 1.02 * e, np.asarray(c, float) - .84 * .34 * e, .84)
    return x


def nenek_g(m, T, g, id="nenek", rasa=None, jr=None, **a):
    """Nenek menurut Gerak g (badan berputar bebas); jarum searah jr di koordinat badan."""
    h, R, kk, ka, ki, _, _ = g(T)
    JARUM["tangan"] = 0.0 if jr is None else 1.0
    alat = None
    if jr is not None:
        a["pegang"] = tuple(None if d is None else dict(jenis="gagang", D=unit(V(*d)), r=.05) for d in jr)

        def alat(s, _c):
            for c, d in zip(LETAK["titik"], jr):
                if d is not None:
                    e = unit(V(*d))
                    jarum(s, np.asarray(c, float) + .84 * 1.02 * e, np.asarray(c, float) - .84 * .34 * e, .84)
    return badan_bebas(m, T, "nenek", h, R, kk, id, dict(dict(mata=.95, senyum=.15, marah=.5), **(rasa or {})), alat, ka=tuple(ka), ki=tuple(ki), **a)


def tommy(m, T, o, yaw=0.0, id="tommy", rasa=None, **a):
    return tampil(m, T, "tommy", o, yaw, id=id, rasa=dict(dict(mata=1.05, senyum=.1), **(rasa or {})), **a)


SABIT_KINI = []
GESER = dict(maut=0.0, raksasa=0.0)                                           # gagang meluncur di tangan (satuan tubuh)


def maut(m, T, o, yaw=0.0, id="maut", D=(-.15, 1, .1), tebas=(1, 0, 0), ka=(-.72, 1.75, .45), dua=False, jarak=None, rasa=None, sabit__=True, nama="maut", tinggi=.10, **a):
    """Death melayang; sabit di tangan kanan, dua=True kedua tangan. tinggi = jarak melayang."""
    D = unit(V(*D))
    p, sk = [None, None], SKALA[nama]
    if sabit__:
        p[0] = dict(jenis="gagang", D=D, r=.075)
        if dua:                                                                # dua = 0..1: tangan kiri berpindah ke gagang, tidak melompat
            if dua > .97:
                p[1] = dict(jenis="gagang", D=D, r=.075)
            a["ki"] = tuple((1 - dua) * V(*a.get("ki", (.62, 1.5, .35))) + dua * (V(*ka) + (lerp(-.5, .45, ease(.35, .75, D[2])) if jarak is None else jarak) * D))
    o = np.asarray(o, float) + V(0, tinggi * sk + .05 * sk * sin(1.9 * T), 0)
    if "feet" not in a:
        A = rot(yaw)
        a["feet"] = [(o + sk * (A @ V(.15 * d, .10 + min(0, a.get("bob", 0)), -.05)), None, A @ tilt(.5)) for d in (-1, 1)]
    k = tampil(m, T, nama, o, yaw, id=id, ka=tuple(ka), pegang=tuple(p), rasa=dict(dict(marah=.4, mata=1.0, senyum=.2), **(rasa or {})), **a)
    if sabit__ and not HL.merekam():
        x = rot(yaw) @ D
        c = np.asarray(LETAK["titik"][0], float) + sk * GESER[nama] * x
        SABIT_KINI[:] = [np.array(c), x, rot(yaw) @ V(*tebas)]
        sabit(m, c, x, SABIT_KINI[2], sk)
    return k


def lambat_(nama, a, b, *blok, pulih=.45):
    """Gerak lambat di (detik, laju, lama), lalu sedikit dipercepat sehingga jam adegan kembali sama dengan jam video."""
    k = [(a, 1.0)]
    for t, v, L in blok:
        r = 1 + ((1 - v) * (L + .09)) / (pulih - .10)
        for _ in range(12):
            LAMBAT[nama] = q = [(t - .6, 1), (t - .02, 1), (t + .05, v), (t + .05 + L, v), (t + .15 + L, 1), (t + .22 + L, r), (t + .22 + L + pulih, r), (t + .32 + L + pulih, 1), (t + 2, 1)]
            _tabel_bersih()
            r += (t + 1.9 - waktu(nama, t + 1.9)) / (pulih + .08)
        k += q[1:-1]
    LAMBAT[nama] = k + [(b, 1.0)]
    _tabel_bersih()


def _tabel_bersih():
    waktu.__globals__["_tabel"].cache_clear()


class Ayun:
    """Ayunan sabit menurut kunci: (detik, ka, D, tebas) koordinat tokoh."""

    def __init__(s, *k):
        t = np.array([q[0] for q in k], float)
        s.t = np.maximum.accumulate(t - .004 * np.arange(len(t))) + .004 * np.arange(len(t))
        s.h = PchipInterpolator(s.t, np.array([np.r_[q[1], unit(V(*q[2])), unit(V(*q[3]))] for q in k], float))

    def __call__(s, T):
        x = s.h(np.clip(T, s.t[0], s.t[-1]))
        return x[:3], unit(x[3:6]), unit(x[6:9])


def maut_a(m, T, ay, o, yaw, id="maut", jejak=(), nama="maut", **a):
    """Death mengayun menurut Ayun; jejak = [(awal, akhir)] detik bekas ayunan terlihat."""
    ka, D, tb = ay(T)
    z = np.mean([ay(T + q)[1][2] for q in np.linspace(-.16, .16, 9)])           # jarak kedua tangan berubah pelan
    x = maut(m, T, o, yaw, id, D=D, tebas=tb, ka=ka, nama=nama, jarak=lerp(-.5, .45, ease(.25, .85, z)), **a)
    sk = SKALA[nama]
    for p, q in jejak:
        if p < T < q + .12 and not HL.merekam():
            R = rot(yaw)
            dp = SABIT_KINI[0] - (np.asarray(o, float) + sk * (R @ ka))
            n = 12
            t = np.linspace(max(p, T - .17), T, n)
            K = []
            for z in t:
                k_, D_, t_ = ay(min(z, q))
                K.append((np.asarray(o, float) + sk * (R @ k_) + dp, kerangka_sabit(R @ D_, R @ t_)))
            w = np.linspace(0, 1, 4)[:, None, None]
            a_ = np.array([c + sk * (Q @ V(1.0, LS + .30, 0)) for c, Q in K])[None]
            b_ = np.array([c + sk * (Q @ V(2.45, LS - .85, 0)) for c, Q in K])[None]
            u = np.linspace(0, 1, n)[None, :, None] ** 1.2
            c = .5 * (a_ + b_)
            z = c + (lerp(a_, b_, w) - c) * u
            m.add(z, PIJAR_, 0, None, None, False)
            m.add(z[:, ::-1], PIJAR_, 0, None, None, False)
    return x


def debu(m, c, t, r=2.0, n=8, kuat=.45):
    if 0 < t < 1.3 and not HL.merekam():
        DEBU_KINI.append((np.asarray(c, float), t, .62 * r, n))


@lru_cache(None)
def _papan(j):
    g = np.random.default_rng(60 + j)
    L, w = g.uniform(.5, 1.1), g.uniform(.14, .26)
    return Bentuk(lambda m: kotak(m, V(0, 0, 0), (L, .07, w), KAYU_K, 31 if j % 2 else 14, eye3, .025) if j < 3 else kotak(m, V(0, 0, 0), (.42, .06, .36), CAT, 36, eye3, .025))


def serpihan(m, t, c, n=18, v=7.0, besar=1.0, benih=0, arah=(0, 0, 0), g_=13.0, lantai=.0, hilang=2.0):
    """Papan dan sirap yang terlempar; fungsi waktu murni."""
    if not 0 < t < hilang or HL.merekam():
        return
    q = np.random.default_rng(900 + benih).random((8, n))
    a = 2 * pi * q[0]
    d = np.stack((np.cos(a) * (.3 + .7 * q[1]), .2 + .9 * q[2], np.sin(a) * (.3 + .7 * q[1])), 1) * v * (.45 + .75 * q[3])[:, None] + np.asarray(arah, float)
    c = np.asarray(c, float)
    jatuh = (d[:, 1] + np.sqrt(np.maximum(0, d[:, 1] ** 2 + 2 * g_ * max(c[1] - lantai - .1, 0)))) / g_
    tt = np.minimum(t, jatuh)[:, None]
    p = c + d * tt - .5 * g_ * tt * tt * V(0, 1, 0)
    R = putaran((q[[5, 6, 7]].T - .5) * 15 * tt + 3 * (q[[1, 2, 3]].T - .5))
    s = besar * (.5 + .8 * q[7]) * min(1.0, t / .05) * (1 - ease(.75 * hilang, hilang, t)) * np.array([ease(1.8, 5.2, x) for x in np.linalg.norm(p - np.asarray(m.eye, float), axis=1)])
    for j in range(4):
        i = np.arange(n) % 4 == j
        tabur(m, _papan(j), p[i], R[i], s[i])


def hantam(t, lama=.35):
    return float(np.exp(-t / (.3 * lama)) * (t > 0)) if t < 3 * lama else 0.0


def _henti(t, laju=.35, lama=.07, pulih=.09, masuk=.05):
    return [(t - .015, 1), (t + masuk, laju), (t + masuk + lama, laju), (t + masuk + lama + pulih, 1)]


def jiwa(m, T, c, r, n=10, benih=0, s=.10, naik=1.2):
    """Bara jiwa toska yang melayang naik di sekitar Death."""
    if HL.merekam():
        return
    q = np.random.default_rng(benih).random((5, n))
    for j in range(n):
        u = (T * (.25 + .3 * q[0, j]) + q[1, j]) % 1
        a = 2 * pi * q[2, j] + .8 * T * (q[3, j] - .5)
        p = np.asarray(c, float) + V(r * (.5 + .6 * q[4, j]) * sin(a), naik * u, r * (.5 + .6 * q[4, j]) * cos(a))
        m.ball(p, s * sin(pi * u) * (.5 + q[3, j]) * ease(1.4, 4.0, np.linalg.norm(p - np.asarray(m.eye, float))), PIJAR_, 0, n=12, m=8)


def kat(teks):
    return U[teks][1], U[teks][2]


def bc(T, *teks):
    """Mulut menurut satu atau beberapa potong kalimat."""
    return max(bicara(TV[0], *kat(x)) for x in teks)
