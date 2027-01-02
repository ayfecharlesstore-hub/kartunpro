# ############################################################ alat bersama adegan
HZ = 1.36                                                                      # tinggi pinggul Zems saat berdiri
NYALA = [0.0]                                                                  # terang garis Zems: 0 padam, 1 menyala biasa
ISI_JAM = [0.0]                                                                # 0..1: garis di sarung pedang dan goresan di dada sebagai penunjuk satu menit


def seting(m, T, redup=0.0, hari=0.0, celah=0.0, nyala=0.0, silau=0.0, pusat=(0, 0, 0)):
    """redup = dunia meredup saat kekuatan keluar; hari = jam (0 pagi, .25 malam, .6 siang); celah = setengah lebar belahan lautan awan."""
    m.uniforms.update(glint=float(redup), tm=TV[0], normalBlend=float(hari), flash=0.0 if celah > .02 else float(silau), burst=(0.0, float(celah), float(nyala)) if celah > .02 else tuple(map(float, pusat)) if silau > 0 else (0.0, 0.0, 0.0))
    if not HL.merekam():
        langit_(m)
        tiga_puncak(m)


T_IRIS_G = (20.0, 21.0, 22.0)                                                  # ketuk saat tiap puncak jauh teriris
N_IRIS_G = (unit(V(.30, .95, .04)), unit(V(-.34, .94, .04)), unit(V(.24, .97, .04)))


@lru_cache(None)
def _puncak3(j):
    x, z, h, r = PUNCAK3[j]
    R, s = rot(j * 1.7 + .4), V(r, h * .78, r)
    S_ = Bentuk([(np.concatenate([(v[:, :3] * s) @ R.T, v[:, 3:6] @ R.T, v[:, 6:]], 1), i) for v, i in puncak(j).b])
    return S_, iris(S_, V(0, .54 * h, 0), N_IRIS_G[j], (GARIS_Z, .85))


def tiga_puncak(m):
    """Tiga puncak di utara: utuh, lalu teriris di aksi kedua; tahun berikutnya utuh lagi."""
    tv = TV[0] if TV[0] >= 0 else TV[0] + LAMA
    lama = tv > T_TUTUP + .30 or tv < G0
    for j, (x, z, h, r) in enumerate(PUNCAK3):
        p = V(x, YA - 14, z)
        S_, (a, b) = _puncak3(j)
        t = -1 if lama else tv - g(T_IRIS_G[j])
        if t <= 0:
            tabur(m, S_, p, eye3)
            continue
        tabur(m, b, p, eye3)
        if t < 2.6:
            N = N_IRIS_G[j]
            d = unit(V(N[0], 0, 0) - N * N[0] * N[0])
            d = d if d[1] < 0 else -d
            s = 44 * max(0, t - .08) ** 1.6
            y = max(0, t - .8)
            tabur(m, a, p + d * s + N * min(2.2, 9 * t) - V(0, 34 * y * y, 0), putaran(np.cross(V(0, 1, 0), d) * .22 * y)[0])


def isi_menit(T):
    """Penunjuk satu menit: kosong saat kekuatannya hilang, penuh tepat di T_PENUH."""
    return float(np.clip((T - T_KOSONG) / (T_PENUH - T_KOSONG), 0, 1)) ** .9


# ------------------------------------------------------------ garis Zems yang bisa padam
_sarung0, _tampil0, _juntai0 = TP._sarung, TP.tampil, TP.juntai


def _sarung_isi(m, P, M, daya):
    """Sarung yang sama; garis birunya terisi dari ujung ke gagang menurut ISI_JAM."""
    n = len(m.v)
    _sarung0(m, P, M, daya)
    a, b = TP.UJUNG + .10, TP.PANGKAL - .12
    x = ISI_JAM[0]
    if NYALA[0] < .99 and x > .01:
        for z in (-1, 1):
            m.rod(P(.035, a, .050 * z), P(.035, a + (b - a) * x, .050 * z), .0195, CAHAYA, 9.0, 7)
            m.ball(P(.035, a + (b - a) * x, .050 * z), .026, CAHAYA, 9.0, n=8, m=6)


TP._sarung = _sarung_isi


def _dada_isi(m, t, jari, k, v=0, garis=.024, *z, **a):
    """Goresan di dada ikut terisi dari bawah ke atas."""
    _juntai0(m, t, jari, k, v, garis, *z, **a)
    if k == CAHAYA and len(t) == 13 and NYALA[0] < .99 and ISI_JAM[0] > .03:
        x = ISI_JAM[0]
        u = np.linspace(1, 1 - x, 9)
        t, r = np.asarray(t, float), np.asarray(jari, float)
        q = np.stack([np.interp(u, np.linspace(0, 1, 13), t[:, i]) for i in range(3)], 1)
        d = unit(np.cross(t[-1] - t[0], np.cross(t[-1] - t[0], t[6] - .5 * (t[0] + t[-1])) + 1e-9))
        _juntai0(m, q, np.interp(u, np.linspace(0, 1, 13), r) * 1.12 + .002, CAHAYA, 9.0, 0)


TP.juntai = _dada_isi


def _redupkan(m, n0, kuat):
    for q in m.v[n0:]:
        if len(q) and (q[:, 9] == CAHAYA).any():
            i = q[:, 9] == CAHAYA
            x = q[i, 10]
            q[i, 9], q[i, 10] = GARIS_Z, np.where(x > 8, 1.0, kuat * np.clip(.45 + .6 * x, 0, 1))


def tampil(m, T, nama, *a, **k):
    n0 = len(m.v) if hasattr(m, "v") else 0
    x = _tampil0(m, T, nama, *a, **k)
    if nama == "zems" and not HL.merekam() and NYALA[0] < .99 and k.get("daya", 0) < .02:
        _redupkan(m, n0, NYALA[0])
    return x


TP.tampil = tampil
import gerakan as GE
GE.tampil = tampil

DEBU_KINI = []
WARNA_DEBU = (4.3, 3.85, 3.75, .85)


def debu(m, c, t, r=2.0, n=8, umur=.8, kuat=.45):
    """Debu batu yang terangkat; t negatif = belum terjadi. Digambar sebagai efek sesudah semua benda."""
    if 0 < t < 1.3 and not HL.merekam():
        DEBU_KINI.append((np.asarray(c, float), t, .62 * r, n))


def zems(m, T, o=V(0, 0, 0), yaw=0.0, id="zems", rasa=None, **a):
    return tampil(m, T, "zems", o, yaw, id=id, rasa=dict(BIASA, **(rasa or {})), **a)


def gorr(m, T, o, yaw=pi, id="gorr", D=None, tebas=(1, 0, 0), ka=(-.84, 1.50, .55), dua=False, jarak=-.62, rasa=None, kapak_=True, **a):
    """Gorr dengan kapak di tangan kanan; dua=True: kedua tangan di gagang. D = arah gagang ke mata kapak, tebas = arah mata kapak (koordinat Gorr)."""
    D = unit(V(*(D if D is not None else (-.25, 1, .15))))
    p = [None, None]
    if kapak_:
        p[0] = dict(jenis="gagang", D=D, r=RG / SG)
        if dua:
            p[1] = dict(jenis="gagang", D=D, r=RG / SG)
            a["ki"] = tuple(V(*ka) + jarak * D)
    k = tampil(m, T, "gorr", np.asarray(o, float), yaw, id=id, ka=tuple(ka), pegang=tuple(p), rasa=dict(dict(marah=.55, mata=1.05, senyum=.1), **(rasa or {})), **a)
    if kapak_ and not HL.merekam():
        c, X = LETAK["titik"][0], LETAK.get("sumbu", [None])[0]
        X = rot(yaw) @ D if X is None else X
        KAPAK_KINI[:] = [np.array(c), np.array(X), rot(yaw) @ V(*tebas)]
        kapak(m, c, X, KAPAK_KINI[2])
    return k


KAPAK_KINI = []


def kuil_utuh(m, lewat=(), atap=True):
    """Seluruh bangunan yang masih utuh."""
    if HL.merekam():
        return
    for j in range(len(TIANG)):
        if j not in lewat:
            tiang(m, j)
    if "gerbang" not in lewat:
        gerbang(m)
    if "aula" not in lewat:
        aula(m)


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
        tabur(m, Kl._bongkah(j), p[i], R[i], s[i])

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
        tabur(m, Kl._bongkah(j), p[i], R[i], s[i])

def hantam(t, lama=.35):
    return float(np.exp(-t / (.3 * lama)) * (t > 0)) if t < 3 * lama else 0.0


def _henti(t, laju=.35, lama=.07, pulih=.09, masuk=.05):
    """Hentakan: waktu melambat sekejap tepat saat pukulan masuk."""
    return [(t - .015, 1), (t + masuk, laju), (t + masuk + lama, laju), (t + masuk + lama + pulih, 1)]

def _hentak(t, e, q, fov, miring, e2, q2, fov2, miring2, lama=.12):
    """Kunci kamera saat pukulan masuk: tersentak ke susunan baru dalam sekejap."""
    return [(t - .01, e, q, fov, miring), (t + lama, e2, q2, fov2, miring2)]


# ------------------------------------------------------------ pilar menurut cerita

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

def tan_(fov):
    return float(np.tan(np.deg2rad(fov) / 2))