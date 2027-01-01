# ############################################################ alat bersama adegan
HZ, HB = 1.36, 1.36 * 1.28                                                     # tinggi pinggul Zems dan Brask saat berdiri
TP.PUNGGUNG[0] = False                                                         # sarung pedang tertancap di bukit sepanjang cerita
D_SARUNG = unit(V(.16, 1, -.10))                                               # arah sarung yang tertancap, ke atas
P_SARUNG = SARUNG_P + V(0, -.28, 0) + 2.16 * D_SARUNG                          # mulut sarung
DEPAN = V(0, 0, 1)


def seting(m, T, redup=0.0, silau=0.0, pusat=(0, 0, 0), bulan_=0.0, gunung_=1.0, langit=True):
    """redup 0..1 = dunia meredup saat kekuatan Zems keluar; bulan_, gunung_ = seberapa terbuka belahannya."""
    m.uniforms["glint"], m.uniforms["flash"], m.uniforms["burst"], m.uniforms["tm"] = float(redup), float(silau), tuple(map(float, pusat)), TV[0]
    if HL.merekam():
        return
    if langit:
        langit_(m)
        bulan(m, bulan_)
    gunung(m, gunung_)


def debu(m, c, t, r=2.0, n=8, umur=.8, kuat=.45):
    """Debu yang terangkat; t negatif = belum terjadi."""
    if 0 < t < umur and getattr(m, "air", None) is not None:
        u = t / umur
        for j in range(n):
            a = 2 * pi * j / n + .4 * r
            m.air.emit(np.asarray(c, float) + V(r * u**.6 * sin(a), .12 * r + .45 * r * u, r * u**.6 * cos(a)), .18 * r + .35 * r * u, kuat * (1 - u), 2, j / n)


def zems(m, T, o=V(0, 0, 0), yaw=0.0, id="zems", rasa=None, **a):
    return tampil(m, T, "zems", o, yaw, id=id, rasa=dict(BIASA, **(rasa or {})), **a)


def brask(m, T, o, yaw=0.0, id="brask", topi=1.0, teropong=None, **a):
    """Jenderal Brask. teropong = arah lensa (koordinat tokoh) bila tangan kanannya memegang teropong."""
    Bk.KINI["topi"] = topi
    k = tampil(m, T, "brask", o, yaw, id=id, pegang=(dict(jenis="gagang", D=unit(V(*teropong)), r=.11), None) if teropong is not None else (None, None), **a)
    Bk.KINI["topi"] = 1.0
    if teropong is not None and not HL.merekam():
        Bk.teropong(m, LETAK["titik"][0], rot(yaw) @ unit(V(*teropong)), 1.25)
    return k


def sarung_bukit(m, daya=0.0, isi=True, cabut=0.0):
    """Sarung pedang yang tertancap di samping gundukan; isi = pedangnya masih di dalam."""
    if HL.merekam():
        return
    Q = TP.sumbu_pedang(D_SARUNG, V(.1, 0, 1))
    TP._sarung(m, lambda x, y, z=0.0: P_SARUNG + Q @ V(x, y - TP.PANGKAL, z), Q, daya)
    if isi:
        TP.pedang(m, P_SARUNG + cabut * D_SARUNG, -D_SARUNG, V(.1, 0, 1), daya, min(1.0, (cabut + .05) / 2.02))


class Jalur:
    """Jalur nyamuk: kunci (detik, x, y, z) yang dihaluskan, ditambah dengung kecil ke segala arah."""

    def __init__(s, *k, dengung=.05, benih=0):
        t = np.array([q[0] for q in k], float)
        t = np.maximum.accumulate(t - .004 * np.arange(len(t))) + .004 * np.arange(len(t))
        from scipy.interpolate import Akima1DInterpolator
        s.f = Akima1DInterpolator(t, np.array([q[1:4] for q in k], float)) if len(k) > 2 else PchipInterpolator(t, np.array([q[1:4] for q in k], float))
        s.a, s.b, s.d, s.n = t[0], t[-1], dengung, benih

    def __call__(s, T):
        x = s.f(float(np.clip(T, s.a, s.b)))
        return x + s.d * V(sin(9.1 * T + s.n), sin(12.7 * T + 1 + s.n), sin(10.3 * T + 2 + s.n))

    def laju(s, T):
        return (s(T + .012) - s(T - .012)) / .024


def si_nyamuk(m, T, j, ke=None, besar=1.0, ekor=.50, tebal=.050, rasa=None, isi=.35, putar_=None, kuat=1.0):
    """Nyamuk di jalur j. ke = titik yang ditatapnya bila sedang melayang pelan."""
    if HL.merekam():
        return
    p, v = j(T), j.laju(T)
    R = Ny.hadap_(v)
    if ke is not None:
        w = float(np.clip((np.linalg.norm(v) - 2.0) / 4.0, 0, 1))
        z = unit(unit(np.asarray(ke, float) - p) * (1 - w) + unit(v + 1e-6) * w)
        R = Ny.hadap_(z, 1.0)
    if putar_ is not None:
        R = R @ putar_
    if ekor:
        Ny.jejak(m, j, T, ekor, max(.020, .55 * tebal * besar), kuat=kuat)
    Ny.nyamuk(m, T, p, R, 1.0, isi, Ny.UK, rasa)
    return p


def _tiga(*a):
    return np.stack(np.broadcast_arrays(*a), 2)


def sabit(m, c, R, r, t, busur_=2.2, lebar_=.55, lama=.30, daya=1.0, tebal=.10, maju=0.0):
    """Bekas tebasan: sabit biru menyala di bidang xy kerangka R, pusat c, melebar ke arah +y lalu menipis. t = detik sejak tebasan."""
    if not 0 < t < lama or HL.merekam():
        return
    u = t / lama
    buka = min(1.0, u / .30)
    a = np.linspace(-busur_ / 2, -busur_ / 2 + busur_ * buka, 25)[None] * np.sign(daya)
    w = np.linspace(0, 1, 5)[:, None]
    f = np.sin(pi * np.clip((a * np.sign(daya) + busur_ / 2) / busur_, .0, 1)) ** .7 * (1 - u) ** .6
    rr = r + maju * t - lebar_ * r * f * (1 - w) * .55
    q = _tiga(rr * np.sin(a), rr * np.cos(a), tebal * r * .25 * np.sin(pi * w) * f) @ R.T + c
    for k in (1, -1):
        m.add(q[:, ::k], CAHAYA, float(np.clip(.25 + .9 * (1 - u), 0, 1)), None, None, False)


def gelombang_tebas(m, a, b, t, t1, R, r=3.0, r1=None, kuat=1.0):
    """Gelombang tebasan berbentuk sabit yang melesat dari a ke b selama t1 detik; R kolom x = arah bentangnya, y = arah terbang."""
    if not 0 < t < t1 * 1.15 or HL.merekam():
        return
    u = t / t1
    c = lerp(np.asarray(a, float), np.asarray(b, float), u)
    rr = r + ((r1 or r) - r) * u
    s = np.linspace(-1, 1, 33)[None]
    w = np.linspace(0, 1, 5)[:, None]
    L = (1 - s * s) ** .55
    q = _tiga(rr * np.sin(1.35 * s), rr * (np.cos(1.35 * s) - .75) - rr * .34 * L * (1 - w), .05 * rr * np.sin(pi * w) * L) @ R.T + c
    for k in (1, -1):
        m.add(q[:, ::k], CAHAYA, .95 * kuat, None, None, False)


def kerangka_arah(d, n):
    """Kerangka untuk gelombang: y = arah terbang d, z = normal bidang n."""
    y = unit(np.asarray(d, float))
    z = np.asarray(n, float)
    z = unit(z - y * (z @ y) + 1e-9)
    return np.column_stack((np.cross(y, z), y, z))


def serpihan(m, t, c, n=18, v=7.0, besar=.5, benih=0, arah=(0, 0, 0), g=13.0, warna=(GELADAK, KAYU_L), lantai=-99, hilang=2.0, bentuk="papan"):
    """Serpihan kayu, logam, atau rumput yang terlempar; fungsi waktu murni."""
    if not 0 < t < hilang or HL.merekam():
        return
    q = np.random.default_rng(900 + benih).random((8, n))
    a = 2 * pi * q[0]
    d = np.stack((np.cos(a) * (.3 + .7 * q[1]), .2 + .9 * q[2], np.sin(a) * (.3 + .7 * q[1])), 1) * v * (.45 + .75 * q[3])[:, None] + np.asarray(arah, float)
    p = np.asarray(c, float) + d * t - V(0, .5 * g * t * t, 0)
    o = p[:, 1] > lantai
    R = putaran((q[[5, 6, 7]].T - .5) * 15 * t + 3 * (q[[1, 2, 3]].T - .5))
    s = besar * (.4 + .8 * q[7]) * min(1.0, t / .05) * (1 - ease(.75 * hilang, hilang, t))
    for j, w in enumerate(warna):
        i = o & (np.arange(n) % len(warna) == j)
        if i.any():
            tabur(m, _keping(w, bentuk), p[i], R[i], s[i])


@lru_cache(None)
def _keping(w, bentuk):
    u = dict(papan=(.9, .12, .26), kubus=(.5, .45, .5), daun=(.08, .5, .05))[bentuk]
    return Bentuk(lambda g_: kotak(g_, V(0, 0, 0), u, CAT, w, eye3, .05))


def percik_air(m, t, c, r=4.0, n=26, benih=0, tinggi_=9.0):
    """Semburan air di laut."""
    if not 0 < t < 1.8 or HL.merekam():
        return
    q = np.random.default_rng(500 + benih).random((5, n))
    a = 2 * pi * q[0]
    p = np.stack((c[0] + np.sin(a) * r * (.4 + 1.2 * q[1] * t), c[1] + tinggi_ * (.5 + q[2]) * t - 7.5 * t * t, c[2] + np.cos(a) * r * (.4 + 1.2 * q[1] * t)), 1)
    o = p[:, 1] > YL - .4
    if o.any():
        tabur(m, _tetes(), p[o], eye3, (r * (.07 + .13 * q[3]) * (1 - .4 * t))[o])


@lru_cache(None)
def _tetes():
    return Bentuk(lambda g_: bola(g_, V(0, 0, 0), V(1, 1.2, 1), 133, eye3, .16, 0, 9, 7))


def hantam(t, lama=.35):
    """0..1..0: guncangan kecil sesudah kejadian."""
    return float(np.exp(-t / (.3 * lama)) * (t > 0)) if t < 3 * lama else 0.0


def _henti(t, laju=.35, lama=.07, pulih=.09, masuk=.05):
    """Hentakan: waktu melambat sekejap tepat saat pukulan masuk."""
    return [(t - .015, 1), (t + masuk, laju), (t + masuk + lama, laju), (t + masuk + lama + pulih, 1)]


def _hentak(t, e, q, fov, miring, e2, q2, fov2, miring2, lama=.12):
    """Kunci kamera saat pukulan masuk: tersentak ke susunan baru dalam sekejap."""
    return [(t - .01, e, q, fov, miring), (t + lama, e2, q2, fov2, miring2)]


# ------------------------------------------------------------ armada
KP = [(V(0, 3.0, -66), 0.0), (V(-27, -1.5, -58), .22), (V(28, -.5, -60), -.24), (V(-50, 7, -92), .34), (V(52, 8, -94), -.36), (V(-22, 15, -112), .12), (V(24, 17, -116), -.14), (V(-78, 2, -128), .45), (V(80, 4, -126), -.45), (V(2, 27, -152), 0.0)]


def ayun(j, T):
    """Kapal mengambang pelan."""
    return V(.25 * sin(.9 * T + j), .55 * sin(1.15 * T + 1.7 * j), 0), roll(.030 * sin(.95 * T + 2.1 * j)) @ tilt(.018 * sin(1.3 * T + j))


def letak_kapal(j, T, dp=(0, 0, 0)):
    o, y = KP[j]
    a, R = ayun(j, T)
    return o + a + np.asarray(dp, float), rot(y) @ R


BELAH = dict(dua=((0, 0, 1.55), (0, 0, 1)), panjang=((0, 0, 0), (1, 0, 0)), serong=((0, 2, 0), (.28, .95, .18)), miring=((0, 1, 2), (.0, .62, .78)))


def satu_kapal(m, T, j, belah=None, t=0.0, rinci=None, baling=True, dp=(0, 0, 0), jauh=1.0, awak=None, pose="kaku"):
    """Kapal ke-j. belah = nama bidang, t = detik sejak terbelah. Mengembalikan [(letak, putaran)] tiap belahan."""
    o, R = letak_kapal(j, T, dp)
    rekam = HL.merekam()
    d = np.linalg.norm(o - m.eye)
    rinci = (1 if d < 85 else 0) if rinci is None else rinci
    if belah is None or t <= 0:
        if rekam:
            return [(o, R)]
        tabur(m, Ar.kapal(rinci), o, R)
        if baling:
            Ar.putar_baling(m, o, R, TV[0])
        if awak is not None:
            Ar.pasukan(m, o + np.asarray(awak) @ R.T, KP[j][1], pose, 1.0, rinci=rinci, R=eye3, T=T)
        return [(o, R)]
    p, N = BELAH[belah]
    a, b = Ar.kapal_belah(p, N, rinci) if not rekam else (None, None)
    n = unit(V(*N))
    x = 1 - np.exp(-1.5 * t)
    out = []
    for w, s in ((a, 1), (b, -1)):                                             # kedua belahan bergeser menjauh, terungkit, lalu turun perlahan; tetap melayang
        g_ = jauh * (.5 * min(1, t / .10) + 7.0 * x)
        W = putaran(np.cross(n, V(0, 1, 0)) * -s * .30 * x * jauh + n * s * .05 * sin(2.2 * t))[0]
        c = np.asarray(p, float)
        q = o + R @ (c + n * s * .5 * g_ - W @ c) - V(0, 2.2 * x * jauh, 0)
        out.append((q, R @ W))
        if rekam:
            continue
        tabur(m, w, q, R @ W)
        if baling:
            ada = [float((V(*r_) - c) @ n * s > 0) for r_ in Ar.ROTOR]
            Ar.putar_baling(m, q, R @ W, TV[0], ada=ada)
        if awak is not None:
            A = np.asarray(awak, float)
            i = ((A - c) @ n) * s > 0
            Ar.pasukan(m, q + A[i] @ (R @ W).T, KP[j][1], pose, 1.0, rinci=rinci, R=eye3, T=T)
    return out


AWAN_P = np.array([(-62, -9, -36), (-34, -12, -44), (-8, -13, -42), (18, -12, -44), (44, -10, -38), (72, -8, -40), (-88, 2, -78), (92, 4, -80), (-52, 24, -132), (50, 27, -136), (0, 40, -180), (-20, -14, -84), (26, -13, -88)], float)
AWAN_S = np.array([17, 16, 17, 16, 17, 18, 22, 24, 26, 26, 30, 20, 20], float)


def awan_armada(m, T, buka=0.0, tutup_=0.0, mana=None):
    """Awan di sekeliling armada. buka 0..1 = tersibak; tutup_ 0..1 = menutupi kapal (pembuka)."""
    if HL.merekam():
        return
    p = AWAN_P.copy()
    p[:, 1] += tutup_ * 15 - 4 * buka
    p[:, 0] += np.sign(p[:, 0] + .1) * 60 * buka + .8 * np.sin(.3 * T + np.arange(len(p)))
    i = slice(None) if mana is None else list(mana)
    awan(m, p[i], AWAN_S[i] * (1 + .25 * tutup_), .3 * np.arange(len(p))[i], 0)


def _fz(e, q, o, lebih=0.0):
    """Titik lihat digeser ke jarak tokoh supaya ia paling tajam."""
    e, q = np.array(e, float), np.array(q, float)
    return tuple(e + unit(q - e) * (lebih + np.linalg.norm(e - np.asarray(o, float))))


TAPAK = lambda o, d, s=1.0, z=.07: ("w", o[0] + .19 * s * d, o[1], o[2] + z * d)
