# ############################################################ AKSI 1: 28 ketuk mengejar seekor nyamuk; armada yang selalu kena
KP[5] = (KP[5][0], 0.0)                                                        # kapal tempat kejar-kejaran: lurus dan tenang
_ayun0 = ayun
ayun = lambda j, T: (V(0, 0, 0), eye3) if j == 5 else _ayun0(j, T)
K5, K1_, K2_, K4_ = KP[5][0], KP[1][0], KP[2][0], KP[4][0]
_k5 = lambda x, y, z: tuple(K5 + V(x, y, z))

# sikap tebasan: (ancang-ancang, tengah, akhir); koordinat badan, tangan kanan memegang pedang
TEBASAN = dict(
    kiri=(dict(ka=(-.92, 1.95, .10), D=(-.80, .35, -.50)), dict(ka=(-.28, 1.98, 1.00), D=(-.10, .04, 1)), dict(ka=(.34, 1.80, .82), D=(.96, -.10, .25))),
    kanan=(dict(ka=(.36, 1.95, .70), D=(.85, .45, -.10)), dict(ka=(-.25, 1.95, 1.00), D=(.05, .04, 1)), dict(ka=(-.98, 1.85, .30), D=(-.95, -.05, .15))),
    turun=(dict(ka=(-.62, 2.95, .10), D=(.14, 1, -.30)), dict(ka=(-.34, 2.15, 1.00), D=(.02, .15, 1)), dict(ka=(-.20, 1.32, .84), D=(.05, -.70, .75))),
    naik=(dict(ka=(.20, 1.35, .72), D=(.75, -.60, .30)), dict(ka=(-.25, 1.95, 1.00), D=(.05, .05, 1)), dict(ka=(-.86, 2.80, .40), D=(-.60, .85, .15))),
)


def kunci_tebas(t, jenis, a=.24, pulih=.20, **lain):
    """Kunci pose satu tebasan yang melewati tengah tepat di detik t."""
    p, q, r_ = TEBASAN[jenis]
    return [(t - a, dict(p, **lain)), (t - .065, dict(p)), (t, dict(q)), (t + .05, dict(r_)), (t + .05 + pulih, dict(r_))]


def _gabung(dasar, *bagian):
    """Gabungkan kunci badan (dasar) dan kunci tebasan menurut waktu."""
    k = sorted(list(dasar) + [q for b in bagian for q in b], key=lambda q: q[0])
    return k


class Pendekar:
    """Gerak badan dan gerak pedang ditulis terpisah supaya keduanya bisa saling mendahului."""

    def __init__(s, badan, pedang_):
        s.b, s.p = Gerak("zems", *badan), Gerak("zems", *[(t, dict(d, h=(0, 0, 0))) for t, d in pedang_])

    def __call__(s, T):
        h, R, kk, _, ki, _, sk = s.b(T)
        _, _, _, ka, _, D, _ = s.p(T)
        return h, R, kk, ka, ki, D, 0.0


def zems_p(m, T, g_, id, rasa=None, kiri_=None, daya=0.0, **a):
    """Zems dengan pedang terhunus menurut Pendekar; tangan kiri di saku kecuali diatur."""
    h, R, kk, ka, ki, D, _ = g_(T)
    r_ = badan_bebas(m, T, "zems", h, R, kk, id, dict(BIASA, **(rasa or {})), ka=tuple(ka), ki=kiri_, lepas=True, arah_alat=tuple(D), daya=daya, **a)
    return (h, R, r_)


BK = V(0, 0, -5.6)                                                             # tempat bertarung di bukit: di sisi laut gundukan


def gk(kunci):
    """Geser kunci badan ke tempat bertarung di bukit."""
    out = []
    for t, d in kunci:
        d = dict(d)
        if "h" in d:
            d["h"] = tuple(np.asarray(d["h"], float) + BK)
        for q in "rl":
            if q in d and d[q][0] == "w":
                d[q] = ("w", *(np.asarray(d[q][1:4], float) + BK))
        out.append((t, d))
    return out


gj = lambda kunci: [(q[0], *(np.asarray(q[1:4], float) + BK)) for q in kunci]
gb = lambda kunci: [(q[0], tuple(np.asarray(q[1], float) + BK), tuple(np.asarray(q[2], float) + BK), *q[3:]) for q in kunci]


def bekas(m, c, A, jenis, t, r=2.7, lama=.30, busur_=2.5):
    """Sabit cahaya bekas tebasan di depan badan berkerangka A."""
    X_, U_, F_ = A[:, 0], A[:, 1], A[:, 2]
    x, y, d = dict(kiri=(X_, F_, 1), kanan=(X_, F_, -1), turun=(unit(.6 * F_ - U_), unit(F_ + .6 * U_), 1), naik=(unit(U_ - X_), F_, 1))[jenis]
    sabit(m, np.asarray(c, float), np.column_stack((x, y, np.cross(x, y))), r, t + .035, busur_, daya=d, lama=lama)


def _peluru(t, laju=.14, lama=.26, masuk=.03, keluar=.10):
    """Waktu melambat tepat saat pedang lewat."""
    return [(t - .02, 1), (t + masuk, laju), (t + lama, laju), (t + lama + keluar, 1)]


def ikut(n, fn, *k, langkah=.05):
    """Kamera yang ikut terbang: k = (detik video, geseran letak, geseran titik lihat, lensa, miring) terhadap fn(detik cerita)."""
    t = np.array([q[0] for q in k], float)
    h = PchipInterpolator(t, np.array([np.r_[q[1], q[2], q[3], q[4]] for q in k], float))
    out = []
    for a in np.linspace(t[0], t[-1], max(4, int((t[-1] - t[0]) / langkah) + 2)):
        x, c = h(a), np.asarray(fn(waktu(n, a)), float)
        out.append((float(a), tuple(c + x[:3]), tuple(c + x[3:6]), float(x[6]), float(x[7])))
    return out


# ------------------------------------------------------------ keadaan armada sepanjang aksi
T_TIANG, T_K3, T_LARAS4, T_RING, T_ROTI = f(1.68), f(3.40), f(5.66), (f(20.55), f(19.97), f(20.27)), f(26.5)
BELAH["tinggi"] = ((0, 1.0, 0), (.10, 1, .22))
BELAH["haluan"] = ((0, 0, 4.0), (.25, .30, .92))
Z_IRIS = (-11.5, -7.2, -4.9, -.6, 3.2, 8.2, 12.0)


@lru_cache(None)
def _tiang_iris(j, y=4.6):
    z = Ar.TIANG[j][0]
    return iris(Ar.bagian(f"tiang{j}", 1), V(0, y, z), V(.34, 1, .12), tutup=Ar._tutup)


@lru_cache(None)
def _tiang_gelondong():
    """Tiang belakang kapal ke-5 dipotong miring-miring menjadi gelondong: [(potongan, pusat)]."""
    sisa, out = Ar.bagian("tiang1", 1), []
    for y, n in ((3.2, (.16, 1, 0)), (6.2, (-.45, 1, .1)), (9.2, (.4, 1, -.2)), (12.4, (-.4, 1, 0))):
        atas_, bawah_ = iris(sisa, V(0, y, Ar.TIANG[1][0]), V(*n), tutup=Ar._tutup)
        out.append(bawah_)
        sisa = atas_
    return [(b_, b_.pusat()) for b_ in out + [sisa]]


@lru_cache(None)
def _roti():
    """Kapal dipotong tipis-tipis seperti roti tawar."""
    sisa, out = [Ar.bagian(n_, 1) for n_ in ("lambung", "buritan", "meriam", "penyangga", "tiang0", "tiang1")], []
    for z in Z_IRIS:
        iris_ = []
        baru = []
        for n_, b_ in enumerate(sisa):
            if b_ is None or not len(b_.v):
                baru.append(None)
                continue
            d_, s_ = iris(b_, V(0, 0, z), V(0, 0, 1), tutup=Ar._tutup_lambung if n_ == 0 else Ar._tutup)
            iris_ += s_.b
            baru.append(d_)
        out.append(Bentuk(iris_))
        sisa = baru
    out.append(Bentuk([x for b_ in sisa if b_ is not None for x in b_.b]))
    return out


@lru_cache(None)
def _laras_iris():
    """Laras meriam jadi irisan sosis."""
    sisa, out = Bentuk(lambda g_: Ar.laras(g_, V(0, 0, 0), V(0, 1, 0), 1.0)), []
    for y in (.85, 1.22, 1.58, 1.94):
        a_, b_ = iris(sisa, V(0, y, 0), V(.25, 1, 0), (PEJAL, BAJA_L))
        out.append(b_)
        sisa = a_
    return out + [sisa]


@lru_cache(None)
def _meriam_kosong():
    def g_(m):
        for d in (-1, 1):
            for z in Ar.MERIAM_Z:
                x0 = float(Ar._penampang(z, .78, Ar.atas(z))[0]) * d
                kotak(m, V(x0, Ar.YM, z), (.5, 1.5, 1.5), CAT, KAYU_T, eye3, .05)
                m.box(V(x0 + .02 * d, Ar.YM, z), (.56, 1.12, 1.12), CAT, 21)
                kotak(m, V(x0 + .55 * d, Ar.YM + 1.0, z), (1.25, .14, 1.4), CAT, JAS, roll(.35 * d), .04)
    return Bentuk(g_)


def tiang_tumbang(m, j, T, t):
    """Kapal ke-j tanpa tiang: kedua tiang tergelincir di bidang irisannya, lalu rebah ke samping dan jatuh."""
    o, R = letak_kapal(j, T)
    tabur(m, Ar.kapal(1, False), o, R)
    Ar.putar_baling(m, o, R, TV[0])
    for q in (0, 1):
        a_, b_ = _tiang_iris(q)
        tabur(m, b_, o, R)
        u = max(0.0, t - .10 * q)
        if u > 3.2:
            continue
        c = V(0, 4.6, Ar.TIANG[q][0])
        s_ = 1.15 * (1 - exp(-9 * u))
        x = max(0.0, u - .05)
        W = roll(-1.25 * min(1.35, x * x * 6.0))                               # rebah ke +x
        p = c + V(1.5, -.50, 0) * s_ + V(6.0 * x, -14 * max(0, x - .22) ** 2, 0)
        tabur(m, a_, o + R @ (p - W @ c), R @ W)


def laras_sosis(m, j, T, t, sisi=-1):
    """Meriam di satu sisi kapal ke-j teriris satu per satu."""
    o, R = letak_kapal(j, T)
    for n_ in ("lambung", "buritan", "penyangga", "tiang0", "tiang1"):
        tabur(m, Ar.bagian(n_, 1), o, R)
    tabur(m, _meriam_kosong(), o, R)
    Ar.putar_baling(m, o, R, TV[0])
    for d in (-1, 1):
        for i, z in enumerate(Ar.MERIAM_Z[::-1]):
            x0 = float(Ar._penampang(z, .78, Ar.atas(z))[0]) * d
            c = V(x0 - .3 * d, Ar.YM, z)
            A = align(unit(V(d, .02, 0)))
            u = (t - .075 * i) if d == sisi else -1
            for k, b_ in enumerate(_laras_iris()):
                v = max(0.0, u - .035 * k)
                if k == 0 or v <= 0:
                    tabur(m, b_, o + R @ c, R @ A)
                    continue
                if v > 2.2:
                    continue
                y = .7 + .36 * k
                W = putaran(V(1.5 * (k % 2 - .5), .8, 5.0 * d) * min(v, .9))[0]
                p = c + A @ V(0, y, 0) + V(d * (.5 + 1.1 * k) * v, 2.6 * v - 9.0 * v * v, .7 * (k % 2 - .5) * v)
                tabur(m, b_, o + R @ (p - W @ A @ V(0, y, 0)), R @ W @ A)


def roti_tawar(m, j, T, t):
    """Kapal ke-j jadi irisan roti yang rebah berurutan; seorang prajurit tetap berdiri di tiap irisan."""
    o, R = letak_kapal(j, T)
    bt = (Ar.Z0,) + Z_IRIS + (Ar.Z1,)
    for k, b_ in enumerate(_roti()):
        zc = .5 * (bt[k] + bt[k + 1])
        u = max(0.0, t - .07 * (7 - k))
        buka = 1 - exp(-4.5 * max(0, t))
        x = 1 - exp(-3.0 * u)
        c = V(0, -5.0, zc)
        W = tilt(.30 * x * (1 + .06 * k)) @ roll(.05 * sin(2.2 * T + k) * x)
        q = o + R @ (c + V(0, -.5 * x - .25 * u, (zc - 1.0) * .52 * buka) - W @ c)
        tabur(m, b_, q, R @ W)
        if 0 < k < 7:
            p = V(1.6 * (k % 2 - .5), 0, zc)
            Ar.pasukan(m, q + R @ W @ p, KP[j][1], "kaku" if t > .1 else "tegak", T=T, goyang=.01)


AWAN2 = (0, 1, 5, 6, 7, 8, 9, 10, 11)                                         # kapal ke-2 tidak tertutup
AWAN5 = (1, 2, 3, 6, 7, 9, 10, 12)                                             # tanpa awan yang menutupi kapal ke-5


def armada_(m, T, n, mana=range(10), awak=True, lewat=(), awan_=None):
    """Seluruh armada menurut apa yang sudah terjadi pada detik itu. n = nama adegan (untuk gerak lambatnya)."""
    if HL.merekam():
        return
    s = lambda ev: T - waktu(n, ev)
    if s(T_KAPAL) > 0 and 0 in mana and 0 not in lewat:
        satu_kapal(m, T, 0, "panjang", s(T_KAPAL) + .2, awak=AWAK2 if awak else None)
    for j in mana:
        if j == 0 or j in lewat:
            continue
        if j == 1 and s(T_TIANG) > 0:
            tiang_tumbang(m, 1, T, s(T_TIANG))
        elif j == 2 and s(f(24)) > 0:
            roti_tawar(m, 2, T, s(T_ROTI))
        elif j == 3 and s(T_K3) > 0:
            satu_kapal(m, T, 3, "serong", 2.4 * s(T_K3))
        elif j == 4 and s(T_LARAS4) > 0:
            laras_sosis(m, 4, T, s(T_LARAS4))
        elif j == 5 and s(f(14)) > 0:
            tabur(m, Ar.kapal(1, False), K5, eye3)
            tabur(m, Ar.bagian("tiang0", 1), K5, eye3)
            if s(f(17)) > 0:
                tabur(m, _tiang_gelondong()[0][0], K5, eye3)
            Ar.putar_baling(m, K5, eye3, TV[0])
        elif j in (6, 7, 8) and s(T_RING[j - 6]) > 0:
            satu_kapal(m, T, j, ("tinggi", "haluan", "serong")[j - 6], 3.6 * s(T_RING[j - 6]))
        else:
            satu_kapal(m, T, j)
    awan_armada(m, T, mana=awan_)


# ------------------------------------------------------------ A: dua tebasan dari bukit
AA_, AB_ = f(1), f(3)
LAMBAT["tebas"] = [(f(0) - .4, 1), *_peluru(AA_, .12, .20), *_peluru(AB_, .12, .20), (f(4) + .5, 1)]
AA_, AB_ = waktu("tebas", AA_), waktu("tebas", AB_)
_a0, _a2, _a4 = (waktu("tebas", f(k)) for k in (0, 2, 4))
GTB = Pendekar(gk([(_a0 - .6, dict(h=(0, HZ, 0), yaw=pi, lean=.05, r=("w", .24, 0, .12), l=("w", -.24, 0, -.10))), (AA_ - .22, dict(h=(0, HZ - .10, .10), yaw=pi + .35, lean=-.02)), (AA_, dict(h=(0, HZ - .16, -.12), yaw=pi - .15, lean=.20, r=("w", .34, 0, .30), l=("w", -.24, 0, -.45))), (AA_ + .09, dict(h=(0, HZ - .14, -.14), yaw=pi - .30, lean=.22)), (AA_ + .5, dict(h=(0, HZ - .06, .0), yaw=pi, lean=.06)),
                (AB_ - .30, dict(h=(0, HZ - .14, .05), lean=-.04, r=("w", .28, 0, .25), l=("w", -.24, 0, -.35))), (AB_ - .15, dict(h=(0, HZ + .42, -.05), lean=-.14, r=("l", -.2, -1.0, -.45, -.5), l=("l", .2, -.85, .25, .2))), (AB_, dict(h=(0, HZ + .05, -.35), lean=.35)), (AB_ + .06, dict(h=(0, HZ - .34, -.45), lean=.42, r=("w", .30, 0, .25), l=("w", -.24, 0, -.95))), (AB_ + .5, dict(h=(0, HZ - .18, -.4), lean=.2)), (AB_ + 1.5, dict(h=(0, HZ - .1, -.4), lean=.1))]),
               [(_a0 - .6, dict(ka=(-.46, 1.80, .75), D=(.1, .5, 1))), *kunci_tebas(AA_, "kiri", .26, .25), *kunci_tebas(AB_, "turun", .40, .3)])
NTB = Jalur(*gj([(_a0 - .4, .5, 3.1, -1.6), (_a0, -.45, 2.5, -1.9), (_a0 + .16, .35, 2.95, -2.1), (AA_ - .14, .25, 2.40, -2.15), (AA_ - .04, .12, 2.10, -2.15), (AA_ + .01, .04, 1.56, -2.15), (AA_ + .07, -.10, 1.60, -2.15), (AA_ + .20, -.55, 2.9, -2.1), (AA_ + .38, .5, 3.3, -1.9), (AB_ - .20, .10, 2.75, -2.3), (AB_ - .05, -.03, 2.50, -2.3), (AB_ + .01, .58, 2.50, -2.25), (AB_ + .08, .80, 2.72, -2.2), (AB_ + .30, .1, 3.5, -2.0), (AB_ + .6, -.8, 2.8, -1.6)]), dengung=.03)


def tebas(m, T):
    seting(m, T)
    armada_(m, T, "tebas", range(7))
    h, R, _ = zems_p(m, T, GTB, "tb", rasa=dict(mata=.68, marah=.5, lirik=(.2 * sin(5 * T), .1)))
    sarung_bukit(m, isi=False)
    si_nyamuk(m, T, NTB, ke=BK + V(0, 2.6, 0), besar=1.1, ekor=.40, tebal=.036, rasa=dict(ngantuk=.3 if abs(T - AA_) > .1 else -.1))
    if HL.merekam():
        return
    for t, j, c, tuju, N_ in ((AA_, "kiri", BK + V(0, 2.1, -.25), K1_ + V(0, 4.6, 0), V(0, 1, 0)), (AB_, "turun", BK + V(0, 2.2, -.5), KP[3][0], V(1, .15, .1))):
        bekas(m, c, rot(pi), j, T - t, 2.8, .32)
        gelombang_tebas(m, c + V(0, 0, -5.5), tuju, T - t - .03, .30, kerangka_arah(tuju - c, N_), 2.4, 15)
    debu(m, BK + V(0, 0, -.9), T - AB_ - .05, 1.8, 8, .6, .4)
    q = T - waktu("tebas", T_TIANG)
    percik_air(m, q - 1.25, K1_ + V(13, YL - K1_[1], 2), 9, 40, 5, 16)
    serpihan(m, q, K1_ + V(0, 4.8, 1.5), 16, 7, .6, 9, (4, 4, 0), 14)
    serpihan(m, T - waktu("tebas", T_K3), KP[3][0] + V(0, 2, 0), 24, 10, .9, 10, (0, 5, 0), 14)


tebas2 = tebas3 = tebas4 = tebas


@di_efek
def e_tebas(T, eye):
    a, b = T - waktu("tebas", T_TIANG), T - waktu("tebas", T_K3)
    return X.cincin_suar(K1_ + V(0, 5, 3), a, 24, X.ES_, .36, .04) + X.cincin_suar(KP[3][0] + V(0, 3, 4), b, 30, X.ES_, .40, .04) + X.pukulan(BK + V(0, 2.1, -2.9), T - AA_, .7, X.ES_, None, 20, benih=5, kilat=.25) + X.pukulan(BK + V(0, 1.5, -2.9), T - AB_, .8, X.ES_, None, 24, benih=6, kilat=.25)


# ------------------------------------------------------------ B: rentetan empat tebasan, meriam jadi irisan sosis
_sb = [f(4), f(4.5), f(5), f(5.5)]
LAMBAT["serbu"] = [(f(4) - .3, 1), *_henti(_sb[0], .30, .03, .05), *_henti(_sb[1], .30, .03, .05), *_henti(_sb[2], .30, .03, .05), *_henti(_sb[3], .30, .05, .05), (f(7), 1)]
SB_ = [waktu("serbu", t) for t in _sb]
_js = ("kanan", "turun", "naik", "kiri")
_zb = (0, -.9, -1.5, -2.3)                                                     # maju selangkah tiap tebasan
GSB = Pendekar(gk([(SB_[0] - .4, dict(h=(0, HZ, 0), yaw=pi, lean=.1, r=("w", .24, 0, .2), l=("w", -.24, 0, -.3)))] + [k for i, (t, z) in enumerate(zip(SB_, _zb)) for k in (
    (t - .11, dict(h=(0, HZ - .06, z + .35), yaw=pi + (.30, 0, -.35, .45)[i], lean=(.0, -.12, .25, .0)[i], bank=(.0, 0, .12, 0)[i])),
    (t, dict(h=(0, HZ - .20, z), yaw=pi + (-.10, 0, .05, -.15)[i], lean=(.18, .36, .02, .24)[i], bank=0., r=("w", .30, 0, z + (.55 if i % 2 else -.55)), l=("w", -.28, 0, z + (-.60 if i % 2 else .50)))),
    (t + .05, dict(h=(0, HZ - .18, z - .04))))] + [(SB_[3] + .5, dict(h=(0, HZ - .05, -2.3), lean=.1))]), [k for t, j in zip(SB_, _js) for k in kunci_tebas(t, j, .15, .03)])
NSB = Jalur(*gj([(SB_[0] - .3, -.6, 2.9, -1.7), (SB_[0] - .05, .35, 2.15, -2.0), (SB_[0] + .01, .25, 2.85, -2.1), (SB_[0] + .10, -.1, 3.05, -2.3), (SB_[1] - .04, .0, 2.55, -2.9), (SB_[1] + .01, -.62, 2.45, -2.9), (SB_[1] + .10, -.75, 2.0, -3.0), (SB_[2] - .03, .15, 2.15, -3.4), (SB_[2] + .02, .70, 2.65, -3.5), (SB_[2] + .11, .2, 3.0, -3.8), (SB_[3] - .03, -.1, 2.35, -4.25), (SB_[3] + .02, .0, 1.62, -4.35), (SB_[3] + .2, -.3, 2.8, -4.5), (SB_[3] + .6, .4, 3.1, -4.5)]), dengung=.02)


def serbu(m, T):
    seting(m, T)
    armada_(m, T, "serbu", range(7))
    zems_p(m, T, GSB, "sb", rasa=dict(mata=.70, marah=.6, lirik=(0, .1)))
    sarung_bukit(m, isi=False)
    si_nyamuk(m, T, NSB, ke=BK + V(0, 2.5, -1), besar=1.1, ekor=.34, tebal=.036, rasa=dict(ngantuk=.25))
    if HL.merekam():
        return
    for t, j, z in zip(SB_, _js, _zb):
        bekas(m, BK + V(0, 2.05, z - .1), rot(pi), j, T - t, 2.7, .28)
        debu(m, BK + V(0, 0, z), T - t, 1.2, 6, .5, .3)
        gelombang_tebas(m, BK + V(1, 2.1, z - 7), K4_ + V(-6, -1, 4), T - t - .02, .22, kerangka_arah(K4_ - BK - V(0, 2, z), dict(kiri=V(0, 1, 0), kanan=V(0, 1, 0), turun=V(1, 0, .1), naik=V(.7, .7, 0))[j]), 2.2, 9, .8)


serbu2 = serbu


def sosis(m, T):
    seting(m, T)
    armada_(m, T, "sosis", range(7))
    if HL.merekam():
        return
    o, R = letak_kapal(4, T)
    a_ = o + R @ V(-6.6, Ar.YM, 14)
    gelombang_tebas(m, a_ + V(-3, 3, 22), a_, T - T_LARAS4 + .12, .12, kerangka_arah(V(3, -3, -22), V(1, 0, 0)), 3, 4)
    for i, z in enumerate(Ar.MERIAM_Z[::-1]):
        sabit(m, o + R @ V(-6.3, Ar.YM, z), np.column_stack((V(0, -1, 0), V(-1, 0, 0), V(0, 0, -1))), 2.2, T - T_LARAS4 - .075 * i, 2.4, lama=.22)


@di_efek
def e_serbu(T, eye):
    d = []
    for t, z in zip(SB_, _zb):
        d += X.pukulan(BK + V(.2, 1.5, z - 2.7), T - t, .4, X.ES_, None, 14, benih=7, kilat=.15)
    return d


@di_efek
def e_sosis(T, eye):
    o, R = letak_kapal(4, T)
    d = []
    for i, z in enumerate(Ar.MERIAM_Z[::-1]):
        d += X.pukulan(o + R @ V(-6.2, Ar.YM, z), T - T_LARAS4 - .075 * i, 1.0, X.ES_, None, 14, benih=20 + i, kilat=.25)
    return d


# ------------------------------------------------------------ C: nyamuknya hinggap di pedang; satu ketuk sunyi
TH = f(6.75)
LAMBAT["hinggap"] = [(f(6) - .1, 1), (f(8) + .5, 1)]
HG_K, HG_D = V(-.30, 2.02, 1.02), unit(V(.06, .10, 1))
GHG = Pendekar(gk([(f(6) - .2, dict(h=(0, HZ - .16, 0), yaw=pi - .15, lean=.2, r=("w", .30, 0, .5), l=("w", -.26, 0, -.5))), (f(6.5), dict(h=(0, HZ - .10, 0), yaw=pi, lean=.08)), (f(7.95), dict(h=(0, HZ - .10, .0), lean=.05)), (f(8.1), dict(h=(0, HZ - .30, .05), lean=.25))]),
               [(f(6) - .2, dict(TEBASAN["kiri"][2])), (f(6.45), dict(ka=tuple(HG_K), D=tuple(HG_D))), (f(7.97), dict(ka=tuple(HG_K), D=tuple(HG_D))), (f(8.06), dict(ka=(-.3, 2.3, .95), D=(.06, .55, .8)))])
_tip = lambda d: BK + rot(pi) @ (HG_K + V(0, 0, .0)) + (.30 + d) * (rot(pi) @ HG_D)
NHG = Jalur(*gj([(f(6) - .2, -.8, 3.2, -2.6), (f(6.2), .9, 3.4, -3.2), (f(6.45), .2, 3.5, -3.9)]), (TH - .08, *(_tip(1.35) + V(0, .5, -.1))), (TH, *(_tip(1.35) + V(0, .2, 0))), dengung=.03)


def hinggap(m, T):
    seting(m, T)
    armada_(m, T, "hinggap", range(7))
    u = ease(f(6.9), f(7.15), T)
    zems_p(m, T, GHG, "hg", rasa=dict(mata=.80 + .15 * u, marah=.35 * (1 - u), alis=-.1, lirik=(-.18 - .35 * u, .10 - .25 * u, .35 * u), senyum=-.05))
    if HL.merekam():
        return
    sarung_bukit(m, isi=False)
    p = _tip(1.35) + V(0, .030 + .46 * Ny.UK, 0) + V(0, .012 * sin(6 * T), 0)
    w = ease(TH - .10, TH, T)
    k = 1 - ease(f(7.93), f(8.0), T)
    R0 = rot(-.55 + .25 * sin(2.1 * T))
    if w * k > 0:
        q = lerp(NHG(min(T, TH)), p, w) + V(.3, 1.2, -.4) * (1 - k)
        Ny.nyamuk(m, T, q, R0 @ tilt(.10 * sin(3.0 * (T - TH)) * w), float(1 - w * k), .25, Ny.UK, rasa=dict(ngantuk=.5, lirik=(.6 * sin(2.4 * (T - TH)), 0)))
    else:
        si_nyamuk(m, T, NHG, besar=1.15, ekor=.3, tebal=.034) if T < TH else Ny.nyamuk(m, T, p + V(.3, 1.2, -.4), R0, 1.0, .25, Ny.UK)


hinggap2 = hinggap


# ------------------------------------------------------------ D: lompatan dari bukit ke armada
L0, L1 = f(8.15), f(10)
LAMBAT["lompat"] = [(f(8) - .2, 1), (f(8.7), 1), (f(8.85), .55), (f(9.3), .55), (f(9.45), 1.25), (f(9.9), 1.25), (f(10), 1), (f(10.6), 1)]
L0, L1 = waktu("lompat", L0), waktu("lompat", L1)
PD5 = K5 + V(-1.3, 0, 12.6)                                                    # mendarat di haluan kapal ke-5


def _hl(T):
    """Lintasan pinggul Zems selama melompat."""
    u = float(np.clip((T - L0) / (L1 - L0), 0, 1))
    return lerp(BK + V(0, HZ - .3, 0), PD5 + V(0, HZ - .45, 0), u) + V(3.5 * sin(pi * u), 17 * u * (1 - u) * 4 * .5, 0)


_udara = [(t, dict(h=tuple(_hl(t)))) for t in np.linspace(L0, L1, 9)]
_TERBANG = dict(lean=.95, r=("l", -.20, -1.05, -.60, -.9), l=("l", .20, -.70, .35, .2))
GLP = Pendekar([*gk([(L0 - .35, dict(h=(0, HZ - .1, 0), yaw=pi, lean=.1, r=("w", .28, 0, .35), l=("w", -.26, 0, -.3))), (L0 - .10, dict(h=(0, HZ - .48, .05), lean=.50))]), *[(t, dict(d, **(_TERBANG if 0 < i < 8 else dict(lean=.6)), **({} if i < 8 else dict(r=("w", *(PD5 + V(.45, 0, .55))), l=("w", *(PD5 + V(-.40, 0, -.55))))))) for i, (t, d) in enumerate(_udara)], (L1 + .2, dict(h=tuple(PD5 + V(0, HZ - .40, 0)), lean=.35)), (L1 + .6, dict(h=tuple(PD5 + V(0, HZ - .2, 0)), lean=.2))],
               [(L0 - .35, dict(ka=(-.5, 1.7, .7), D=(-.4, .3, .9))), (L0 + .1, dict(ka=(-.95, 1.65, -.15), D=(-.55, -.35, -.75))), (L1 - .22, dict(ka=(-.95, 1.7, -.15), D=(-.55, -.2, -.8))), (L1 - .08, dict(TEBASAN["turun"][0])), (L1, dict(TEBASAN["turun"][1])), (L1 + .05, dict(TEBASAN["turun"][2])), (L1 + 1, dict(TEBASAN["turun"][2]))])
NLP = Jalur(*[(t, *(_hl(t) + V(1.0 * sin(9 * t), 1.15 + .45 * sin(13 * t), -2.3))) for t in np.linspace(L0 - .1, L1 - .12, 11)], (L1, *(PD5 + V(.6, 3.2, -2.2))), (L1 + .2, *(PD5 + V(-.8, 3.9, -3.2))), (L1 + .5, *(PD5 + V(-1, 3.6, -5))), dengung=.02)
B5 = np.array([(-2.4, 0, z) for z in (9.2, 7.6, 6.0, 4.4, 2.8, 1.2, -.4)], float)      # barisan di geladak


def lompat(m, T):
    seting(m, T)
    armada_(m, T, "lompat", range(10), awan_=AWAN5)
    u = (T - L0) / (L1 - L0)
    zems_p(m, T, GLP, "lp", rasa=dict(mata=.72, marah=.55, buka=0), nod=-.62 * ease(-.05, .15, u) * (1 - ease(.8, .95, u)), angin=.8 if 0 < u < 1 else 0)
    if HL.merekam():
        return
    if T < L0 + .3:
        sarung_bukit(m, isi=False)
    if T > L0 - .15:
        si_nyamuk(m, T, NLP, besar=1.3, ekor=.22, tebal=.05, rasa=dict(ngantuk=.3))
    debu(m, BK, T - L0, 3.0, 12, .8, .5)
    serpihan(m, T - L0, V(0, .1, 0), 22, 6, .32, 12, (0, 4, 1), 14, (RUMPUT, RUMPUT_L), 0, 1.1, "daun") if 0 else None
    k = T - L1
    Ar.pasukan(m, K5 + B5 + V(0, .45 * max(0, sin(pi * np.clip(k / .28, 0, 1))), 0), -pi / 2 if k < 0 else 0.0, "tegak" if k < 0 else "kaget", T=T)
    debu(m, PD5, k, 2.6, 12, .7, .45)
    serpihan(m, k, PD5 + V(0, .2, 0), 14, 6, .5, 13, (0, 4, 0), 14)


lompat2 = lompat3 = lompat


@di_efek
def e_lompat(T, eye):
    d = X.dinding_kejut(BK + V(0, .05, 0), T - L0, X.ES_, 5.0, 1.0, .4) + X.pukulan(PD5 + V(0, .3, -1.6), T - L1, 1.8, X.ES_, None, 34, benih=31, kilat=.3) + X.dinding_kejut(PD5 + V(0, .1, 0), T - L1, X.ES_, 4.5, .9, .35)
    if 0 < T - L0 < .9:
        d += X.garis_laju(BK + V(0, 1.5, 0), _hl(L0 + .5), T - L0, X.ES_, 2.5, 40, .5, 4)
    return d


# ------------------------------------------------------------ E: sederet topi bulu terpangkas rata
E0, E1 = f(10.7), f(11.45)
LAMBAT["topi"] = [(f(10) - .1, 1), (f(12) + .5, 1)]
_te = lambda z: E0 + (E1 - E0) * (9.2 - z) / 9.6                               # detik pedang melewati topi di z
XE = -1.35


def _he(T):
    u = (T - E0) / (E1 - E0)
    return K5 + V(XE, HZ + 2.25 * ease(E0 - .22, E0 - .02, T) * (1 - ease(E1 + .02, E1 + .22, T)), 9.2 - 9.6 * u + .9 if 0 < u < 1 else (lerp(12.6, 10.1, ease(E0 - .3, E0, T)) if u <= 0 else lerp(.5, -2.2, ease(E1, E1 + .25, T))))


GTP = Pendekar([(f(10) - .1, dict(h=tuple(K5 + V(-1.3, HZ - .4, 12.6)), yaw=pi, lean=.35, r=("w", *_k5(-.85, 0, 13.15)), l=("w", *_k5(-1.7, 0, 12.05)))), (E0 - .28, dict(h=tuple(K5 + V(XE, HZ - .35, 12.4)), lean=.5)), *[(t, dict(h=tuple(_he(t)), lean=1.05, bank=.25, r=("l", -.2, -1.0, -.7, -.9), l=("l", .2, -.9, -.2, -.5))) for t in np.linspace(E0 - .1, E1, 9)], (E1 + .24, dict(h=tuple(K5 + V(XE, HZ - .4, -2.2)), lean=.3, bank=0., r=("w", *_k5(XE + .4, 0, -1.6)), l=("w", *_k5(XE - .35, 0, -2.8)))), (E1 + .9, dict(h=tuple(K5 + V(XE, HZ - .2, -2.2)), lean=.1))],
               [(f(10) - .1, dict(TEBASAN["turun"][2])), (E0 - .25, dict(ka=(-.5, 1.6, .7), D=(-.9, .0, .4))), (E0 - .05, dict(ka=(.42, 2.05, .55), D=(1, .55, .15))), (E1, dict(ka=(.42, 2.05, .55), D=(1, .55, .15))), (E1 + .1, dict(TEBASAN["kiri"][2])), (E1 + 1, dict(TEBASAN["kiri"][2]))])
NTP = Jalur((f(10) - .1, *_k5(-.5, 3.3, 10.5)), (E0 - .25, *_k5(-3.1, 3.9, 9.6)), *[(_te(z) - .035, *_k5(-2.4 + .45 * (-1) ** i, 4.62 + .1 * (i % 2), z)) for i, z in enumerate(B5[:, 2])], (E1 + .15, *_k5(-2.6, 5.2, -2.5)), (E1 + .5, *_k5(-1.0, 6.5, -6)), dengung=.03)


@lru_cache(None)
def _topi_atas():
    return Ar.topi_iris()[0]


def topi(m, T):
    seting(m, T)
    armada_(m, T, "topi", (0, 3, 4, 5, 6, 7, 8, 9), awan_=AWAN5)
    zems_p(m, T, GTP, "tp", rasa=dict(mata=.70, marah=.55))
    if HL.merekam():
        return
    si_nyamuk(m, T, NTP, besar=1.35, ekor=.30, tebal=.05, rasa=dict(ngantuk=.3))
    sudah = np.array([T > _te(z) for z in B5[:, 2]])
    hadap = -pi / 2
    if (~sudah).any():
        Ar.pasukan(m, K5 + B5[~sudah], hadap, "kaget" if T < f(10.3) else "kaku", T=T)
    if sudah.any():
        Ar.pasukan(m, K5 + B5[sudah], hadap, "kaku", topi=0, T=T, goyang=.012)
    for i, z in enumerate(B5[:, 2]):
        t = T - _te(z)
        if 0 < t < 1.6:
            p = K5 + V(-2.4, Ar.Y_TOPI, z) + V(1.6 * t, .55 * ease(0, .08, t) + 3.4 * t - 8.0 * t * t, -1.2 * t)
            tabur(m, _topi_atas(), p, rot(hadap) @ putaran(V(2.0 + .8 * (i % 3), .9, -2.6) * max(0, t - .05))[0])
            sabit(m, K5 + V(-2.1, Ar.Y_TOPI + .66, z + .4), np.column_stack((V(0, 0, -1), V(-1, 0, 0), V(0, -1, 0))), 1.9, t, 2.2, lama=.20)


topi2 = topi3 = topi


@di_efek
def e_topi(T, eye):
    d = []
    for i, z in enumerate(B5[:, 2]):
        d += X.pukulan(K5 + V(-2.4, 3.7, z), T - _te(z), .8, X.ES_, None, 14, benih=40 + i, kilat=.25)
    if 0 < T - E0 < .6:
        d += X.garis_laju(K5 + V(XE, 2.8, 10), K5 + V(XE, 2.8, -2), T - E0, X.ES_, 1.4, 30, .3, 6)
    return d


# ------------------------------------------------------------ F: nyamuk di topi Jenderal Brask
FK = f(13)
LAMBAT["pangkas"] = [(f(12) - .2, 1), *_peluru(FK, .16, .16), (f(14) + .5, 1)]
FK = waktu("pangkas", FK)
_f12, _f14 = waktu("pangkas", f(12)), waktu("pangkas", f(14))
PB5 = K5 + V(.3, Ar.YB + .17, -10.6)
ZF = PB5 + V(-.15, 0, 3.0)                                                     # di udara; mendarat di geladak utama di bawahnya
DF = V(0, -Ar.YB - .17, 0)
GPK = Pendekar([(FK - .55, dict(h=tuple(ZF + V(-.5, -1.6, 6.5)), yaw=pi, lean=.7, r=("l", -.2, -1.0, -.6, -.9), l=("l", .2, -.7, .3, .2))), (FK - .30, dict(h=tuple(ZF + V(-.3, 3.1, 2.2)), lean=.25)), (FK - .12, dict(h=tuple(ZF + V(0, 3.3, .4)), yaw=pi + .4, lean=-.05)), (FK, dict(h=tuple(ZF + V(0, 2.75, -.3)), yaw=pi - .1, lean=.25, r=("l", -.25, -1.05, -.25, -.3), l=("l", .22, -.75, .45, .3))), (FK + .06, dict(h=tuple(ZF + V(0, 2.5, -.3)), yaw=pi - .35)), (FK + .26, dict(h=tuple(ZF + DF + V(0, HZ + .6, .3)), yaw=pi, lean=.1)), (FK + .36, dict(h=tuple(ZF + DF + V(0, HZ - .45, .3)), lean=.35, r=("w", *(ZF + DF + V(.35, 0, .8))), l=("w", *(ZF + DF + V(-.3, 0, -.2))))), (FK + 1, dict(h=tuple(ZF + DF + V(0, HZ - .2, .3)), lean=.15))],
               [(FK - .55, dict(ka=(-.9, 1.7, -.1), D=(-.6, -.2, -.7))), *kunci_tebas(FK, "kiri", .28, .3)])
Y_KEP = 5.02                                                                   # puncak topi Brask di atas lantainya
NPK = Jalur((FK - .7, *(PB5 + V(-2.2, 5.2, 2.4))), (FK - .52, *(PB5 + V(.5, 5.9, .8))), (FK - .38, *(PB5 + V(.05, 5.45, .25))), (FK - .05, *(PB5 + V(.0, 5.30, .25))), (FK + .015, *(PB5 + V(.1, 6.3, .3))), (FK + .09, *(PB5 + V(.5, 6.6, .4))), (FK + .35, *(PB5 + V(-1.3, 5.6, 1.2))), (FK + .7, *(PB5 + V(.6, 6.4, 2))), dengung=.02)


def pangkas(m, T):
    seting(m, T)
    armada_(m, T, "pangkas", (0, 5, 6, 7, 8, 9), awan_=AWAN5)
    u = ease(FK + .18, FK + .32, T)
    v = ease(FK + .36, FK + .5, T)
    t = T - FK
    gt = .03 * sin(38 * T) * (t < .2)
    brask(m, T, PB5, 0.0, "pk", topi=1.0 if t < 0 else 0.0, ka=tuple(lerp(V(-.30, 2.10, .78) + V(gt, 0, 0), V(-.48, 3.52, .30), v)), ki=tuple(lerp(V(.30, 2.10, .78) - V(gt, 0, 0), V(.48, 3.52, .30), v)), jari=("kertas", "kertas"), arah=(V(.25, 1, .2), V(-.25, 1, .2)), telapak=(V(.3, 0, -1), V(-.3, 0, -1)), lean=-.10 * (1 - u), rasa=dict(mata=lerp(.30 if t < 0 else .12, 1.45, u), sedih=.9, senyum=-.35, buka=.55 * (1 - u) + .25 * v, lirik=(0, .9 * v)))
    zems_p(m, T, GPK, "pz", rasa=dict(mata=.70, marah=.5, lirik=(0, .3)))
    if HL.merekam():
        return
    si_nyamuk(m, T, NPK, ke=PB5 + V(0, 5, 6), besar=1.35, ekor=.25, tebal=.045, rasa=dict(ngantuk=.45, lirik=(.4 * sin(4 * T), 0)))
    Ar.pasukan(m, PB5 + np.array([(-3.2, 0, -1.6), (3.0, 0, -1.8)]), 0.0, "kaget" if t > -.3 else "tegak", T=T)
    bekas(m, ZF + V(0, 3.45, -.6), rot(pi), "kiri", t, 2.9, .30)
    if 0 < t < 1.5:
        q = PB5 + SKALA["brask"] * V(0, 3.02, 0) + V(1.5 * t, .9 * ease(0, .1, t) + 2.6 * t - 4.2 * t * t, -.6 * t)
        tabur(m, Bk.topi_belah()[0], q, putaran(V(.6, 1.5, -2.6) * t)[0], SKALA["brask"])


pangkas2 = pangkas3 = pangkas


@di_efek
def e_pangkas(T, eye):
    return X.pukulan(PB5 + V(0, 4.6, .6), T - FK, 1.3, X.ES_, None, 26, benih=51, kilat=.3) + X.cincin_suar(PB5 + V(0, 4.6, .6), T - FK, 5.0, X.ES_, .28, .05)


# ------------------------------------------------------------ G: berlari naik di tiang, tiangnya jadi gelondongan
KP[7], KP[8] = (V(-50, 2, -142), .30), (V(12, -7, -152), -.10)
ZT5 = Ar.TIANG[1][0]
_ipj = (f(14.55), f(15.03), f(15.5), f(15.97))
LAMBAT["panjat"] = [(f(14) - .3, 1), *_henti(_ipj[1], .35, .03, .05), *_henti(_ipj[3], .35, .03, .05), (f(17) + .5, 1)]
IPJ = [waktu("panjat", t) for t in _ipj]
P0, P1 = waktu("panjat", f(14)), waktu("panjat", f(16.1))


def _yp(T):
    """Ketinggian Zems di tiang."""
    return float(kw(T, (P0 - .3, .5), (P0, 1.4), (IPJ[0], 4.6), (IPJ[1], 7.9), (IPJ[2], 11.0), (IPJ[3], 14.4), (P1, 15.6), (P1 + .30, 18.6), (P1 + .8, 18.0)))


_PPJ = Gerak("zems", *[(t, dict(d, h=(0, 0, 0))) for t, d in [(P0 - .4, dict(TEBASAN["kiri"][2]))] + [k for t, j in zip(IPJ, ("kanan", "kiri", "kanan", "kiri")) for k in kunci_tebas(t, j, .14, .03)] + [(P1 + .5, dict(TEBASAN["kiri"][2]))]])


def GPJ(T):
    y = _yp(T)
    lp = ease(P1 - .02, P1 + .28, T)                                           # melompat lepas dari puncak tiang, bersalto
    x = .10 * sin(7 * T)
    h = K5 + V(x - 1.6 * lp, y, ZT5 - .42 - 1.12 - 1.6 * lp)
    R = tilt(-1.42 * (1 - lp) - 2 * pi * lp * 1.0) @ rot(.10 * sin(9 * T))
    fs = T * 6.4
    kk = []
    for d, ph in ((-1, 0), (1, 1)):
        q = (fs + ph) % 2
        a, b = (.55 - 1.1 * q, 0) if q < 1 else (-.55 + 1.1 * (q - 1), .62 * sin(pi * (q - 1)))
        p = V(K5[0] + x + .20 * d, K5[1] + y + a, K5[2] + ZT5 - .44 - b)
        kk.append((lerp(p, h + R @ V(.22 * d, -1.0, .25 * d), lp), .5 * sin(pi * (q - 1)) if q > 1 else 0.0))
    _, _, _, ka, _, D, _ = _PPJ(T)
    return h, R, kk, ka, V(0, 0, 0), D, 0.0


NPJ = Jalur(*[(t, *(K5 + V(1.25 * sin(3.4 * pi * i / 12 + .6), _yp(t) + 1.9 + .2 * sin(2.1 * i), ZT5 - 1.5 - .4 * cos(1.7 * i)))) for i, t in enumerate(np.linspace(P0 - .3, P1 + .1, 13))], (P1 + .35, *_k5(.6, 19.8, ZT5 - 2)), (P1 + .7, *_k5(2.0, 18.4, ZT5 + 1)), dengung=.03)


def panjat(m, T):
    seting(m, T)
    armada_(m, T, "panjat", (0, 5, 6, 7, 8, 9), awan_=AWAN5)
    zems_p(m, T, GPJ, "pj", rasa=dict(mata=.70, marah=.55), nod=-.25)
    if HL.merekam():
        return
    si_nyamuk(m, T, NPJ, besar=1.35, ekor=.30, tebal=.05, rasa=dict(ngantuk=.35))
    for k, (b_, c) in enumerate(_tiang_gelondong()):
        if k == 0:
            tabur(m, b_, K5, eye3)
            continue
        t = T - IPJ[k - 1]
        s_ = (1 - exp(-10 * max(0, t))) * .30 * (-1) ** k
        u = max(0.0, T - P1 + .22 - .07 * (4 - k))                            # dari atas ke bawah, gelondongnya lepas
        W = putaran(V(.5 * (-1) ** k, .6, 1.9 * (-1) ** k) * u)[0]
        q = K5 + c + V(s_, 0, 0) + V(5.5 * (-1) ** k * u, 2.0 * u - 9.5 * u * u, 2.5 * u)
        tabur(m, b_, q - W @ c, W)
        sabit(m, K5 + V(0, (3.2, 6.2, 9.2, 12.4)[k - 1], ZT5), np.column_stack((V(1, 0, 0), V(0, 0, -1), V(0, 1, 0))), 2.6, t, 2.8, daya=(-1) ** k, lama=.24)
        serpihan(m, t, K5 + V(0, (3.2, 6.2, 9.2, 12.4)[k - 1], ZT5), 9, 5, .4, 60 + k, (0, 1, -2), 12)
    fs_ = np.array([(-2.6, 0, 2.0), (2.4, 0, 3.4), (-3.2, 0, 8.0), (1.8, 0, 9.5), (3.0, 0, -.5)])
    Ar.pasukan(m, K5 + fs_ + V(0, 0, 1) * (1.2 * np.maximum(0, T - P1 + .3))[None, None] * 4 if 0 else K5 + fs_ + V(0, 0, 4.0 * max(0, T - P1 + .2)), 0.0, "kaget" if T < P1 - .2 else "lari", topi=0, T=T)


panjat2 = panjat3 = panjat


@di_efek
def e_panjat(T, eye):
    d = []
    for k, t in enumerate(IPJ):
        d += X.pukulan(K5 + V(0, (3.2, 6.2, 9.2, 12.4)[k], ZT5 - .6), T - t, 1.0, X.ES_, None, 18, benih=60 + k, kilat=.25)
    return d


# ------------------------------------------------------------ H: masuk ke laras meriam raksasa
HK = f(18)
LAMBAT["laras_"] = [(f(17) - .2, 1), *_henti(HK, .35, .04, .05), (f(19) + .5, 1)]
HK = waktu("laras_", HK)
_h0, _h1 = waktu("laras_", f(17)), waktu("laras_", f(19))
SM = 3.0
PM5 = K5 + V(-2.3, 1.85, 1.0)                                                  # pangkal meriam raksasa
MU = PM5 + V(0, 0, 2.34 * SM)                                                  # mulut laras
ZH = K5 + V(-2.3, 0, 11.9)
GHL = Pendekar([(HK - .55, dict(h=tuple(ZH + V(.6, 5.6, 1.6)), yaw=pi, lean=.2, r=("l", -.2, -.8, .4, .2), l=("l", .2, -1.1, -.3, -.3))), (HK - .22, dict(h=tuple(ZH + V(.1, 4.6, .9)), lean=-.15)), (HK - .05, dict(h=tuple(ZH + V(0, 2.3, .3)), lean=.35)), (HK + .03, dict(h=tuple(ZH + V(0, HZ - .42, 0)), lean=.50, r=("w", *(ZH + V(.38, 0, .55))), l=("w", *(ZH + V(-.34, 0, -.45))))), (HK + .10, dict(h=tuple(ZH + V(0, HZ - .38, 0)), lean=.4)), (HK + .30, dict(h=tuple(ZH + V(0, HZ - .06, .05)), lean=.04)), (HK + 1.5, dict(h=tuple(ZH + V(0, HZ - .05, .05)), lean=.02))],
               [(HK - .55, dict(ka=(-.9, 1.8, -.1), D=(-.5, .2, -.8))), *kunci_tebas(HK, "turun", .30, .06), (HK + .34, dict(ka=(-.55, 1.45, .55), D=(-.35, -.55, .75)))])
NHL = Jalur((HK - .62, *(MU + V(1.8, 2.0, 3.5))), (HK - .45, *(MU + V(-.7, 1.1, 2.3))), (HK - .30, *(MU + V(.2, .25, .9))), (HK - .20, *(MU + V(0, 0, -.8))), (HK - .05, *(MU + V(0, 0, -4.5))), dengung=.02)


@lru_cache(None)
def _laras_dua():
    return iris(Bentuk(lambda g_: Ar.laras(g_, V(0, 0, 0), V(0, 0, 1), SM)), V(0, 0, 0), V(1, 0, 0), (PEJAL, BAJA_L))


@lru_cache(None)
def _kereta():
    def g_(m):
        for d in (-1, 1):
            kotak(m, V(1.45 * d, -.75, 2.2), (.32, 1.15, 4.4), CAT, KAYU_T, eye3, .05)
            for z in (.7, 3.7):
                putar(m, V(1.45 * d, -1.15, z), [.05, .70, .70, .05], [-.22, -.20, .20, .22], CAT, JAS, roll(pi / 2), 1, .045, 17)
                putar(m, V(1.45 * d, -1.15, z), [.05, .22, .22, .05], [-.27, -.26, .26, .27], EMAS_, 0, roll(pi / 2), 1, 0, 11)
        kotak(m, V(0, -1.0, 2.2), (2.7, .3, 3.0), CAT, KAYU_L, eye3, .05)
    return Bentuk(g_)


def laras_(m, T):
    seting(m, T)
    armada_(m, T, "laras_", (0, 3, 5, 6, 7, 8, 9), awan_=AWAN5)
    t = T - HK
    u = ease(HK + .33, HK + .45, T)
    r_ = zems_p(m, T, GHL, "hl", rasa=dict(mata=lerp(.70, .62, u), marah=.5 * (1 - u), lirik=(.75 * u, .15 * u), senyum=-.08 * u), turn=.22 * u)
    if HL.merekam():
        return
    tabur(m, _kereta(), PM5, eye3)
    x = 1 - exp(-7 * max(0, t - .01))
    for b_, d in zip(_laras_dua(), (1, -1)):
        W = roll(-d * 1.15 * x) @ rot(d * .10 * x)
        tabur(m, b_, PM5 + V(d * (.10 * (t > 0) + 1.15 * x), .55 * sin(pi * min(1, x * 1.05)) - .25 * x, 0), W)
    Ar.pasukan(m, K5 + np.array([(1.7, 0, 1.0), (2.5, 0, 3.2), (3.0, 0, 5.4)]), (-1.1, -1.2, -1.3), "tunjuk" if t < -.25 else "kaget", topi=0, T=T)
    if T < HK - .05:
        si_nyamuk(m, T, NHL, besar=1.4, ekor=.30, tebal=.055, rasa=dict(ngantuk=.3))
    gelombang_tebas(m, MU + V(0, .6, 1.0), PM5 + V(0, .6, -14), t, .22, kerangka_arah(V(0, 0, -1), V(1, 0, 0)), 3.0, 5)
    bekas(m, ZH + V(0, 2.1, -.3), rot(pi), "turun", t, 2.9, .30)
    w = ease(HK + .14, HK + .32, T)                                            # hinggap di bahu kirinya
    if w > 0:
        h, R, (k, H) = r_
        p = h + R @ V(.52, .98, .05)
        q = lerp(p + V(1.0, 1.6, -1.2), p, w) + V(0, .35 * sin(pi * w), 0) + V(0, .46 * Ny.UK, 0) * 1.0
        Ny.nyamuk(m, T, q, R @ rot(-.9 + .25 * sin(3 * T)), float(1 - ease(.9, 1, w)), .25, Ny.UK, rasa=dict(ngantuk=.5, lirik=(.3 * sin(3 * T), 0)))


laras_2 = laras_3 = laras_


@di_efek
def e_laras_(T, eye):
    return X.pukulan(MU + V(0, .2, .2), T - HK, 1.9, X.ES_, None, 36, benih=71, kilat=.3) + X.cincin_suar(MU, T - HK, 7, X.ES_, .3, .05) + X.dinding_kejut(ZH + V(0, .06, -.8), T - HK, X.ES_, 3.5, .7, .3)


# ------------------------------------------------------------ I: tebasan berputar, tiga kapal terbelah bergantian
IK = f(19.75)
LAMBAT["cincin"] = [(f(19) - .2, 1), *_henti(IK, .30, .04, .05), (f(21) + .5, 1)]
IK = waktu("cincin", IK)
PI_ = K5 + V(14.0, 7.5, 3.0)
GCN = Pendekar([(IK - .45, dict(h=tuple(PI_ + V(-3, -7.2, 1)), yaw=pi - 1.2, lean=.4, r=("l", -.2, -1.1, -.4, -.6), l=("l", .2, -.8, .3, .2))), (IK - .20, dict(h=tuple(PI_ + V(-.6, -.8, 0)), yaw=pi, lean=.10)), (IK, dict(h=tuple(PI_), yaw=pi - 1.6, lean=.12, r=("l", -.26, -.95, -.35, -.5), l=("l", .24, -.70, .45, .3))), (IK + .12, dict(h=tuple(PI_ + V(0, .1, 0)), yaw=pi - 5.2)), (IK + .26, dict(h=tuple(PI_), yaw=pi - 4 * pi + 1.0)), (IK + .42, dict(h=tuple(PI_ - V(0, .3, 0)), yaw=-3 * pi)), (IK + 1.5, dict(h=tuple(PI_ - V(0, 3.0, 0)), yaw=-3 * pi))],
               [(IK - .45, dict(TEBASAN["kiri"][0])), (IK - .12, dict(ka=(-1.0, 1.95, .25), D=(-1, .05, .15))), (IK + .40, dict(ka=(-1.0, 1.95, .35), D=(-1, .05, .25))), (IK + 1, dict(TEBASAN["kanan"][2]))])
NCN = Jalur((IK - .5, *(PI_ + V(-2.5, -4.5, -2))), (IK - .2, *(PI_ + V(.4, 1.1, -2.6))), (IK - .03, *(PI_ + V(-.3, .7, -2.5))), (IK + .05, *(PI_ + V(-.2, 1.9, -2.5))), (IK + .25, *(PI_ + V(.7, 1.1, -2.3))), (IK + .6, *(PI_ + V(-.6, 1.6, -2.4))), dengung=.03)


def gelang(m, c, r, tebal=.3, kuat=1.0, n=73):
    """Cincin tebasan mendatar yang melebar."""
    if r <= 0 or kuat <= 0 or HL.merekam():
        return
    a = np.linspace(0, 2 * pi, n)[None]
    w = np.linspace(0, 1, 4)[:, None]
    rr = r - tebal * (1 - w) * (1.3 + .5 * np.sin(3 * a))
    q = _tiga(rr * np.sin(a), .12 * tebal * np.sin(pi * w) * np.ones_like(a), rr * np.cos(a)) + np.asarray(c, float)
    for k in (1, -1):
        m.add(q[:, ::k], CAHAYA, .95 * kuat, None, None, False)


def cincin(m, T):
    seting(m, T)
    armada_(m, T, "cincin", (0, 3, 5, 6, 7, 8, 9), awan_=AWAN5)
    zems_p(m, T, GCN, "cn", rasa=dict(mata=.70, marah=.6))
    si_nyamuk(m, T, NCN, ke=PI_ + V(0, .8, 0), besar=1.35, ekor=.28, tebal=.05, rasa=dict(ngantuk=.3))
    t = T - IK
    if t > 0 and not HL.merekam():
        gelang(m, PI_ + V(0, .6, 0), 2.3 + 150 * max(0, t - .05), .9 + 9 * t, float(1 - ease(.45, .75, t)))
        gelang(m, PI_ + V(0, .6, 0), 2.6 * min(1, t / .05), .9, float(1 - ease(.20, .34, t)))


cincin2 = cincin


@di_efek
def e_cincin(T, eye):
    d = X.cincin_suar(PI_ + V(0, .5, 0), T - IK, 9, X.ES_, .35, .04)
    for j in (6, 7, 8):
        d += X.cincin_suar(KP[j][0] + V(0, 4, 4), T - waktu("cincin", T_RING[j - 6]), 30, X.ES_, .36, .05) + X.pukulan(KP[j][0] + V(0, 1, 8), T - waktu("cincin", T_RING[j - 6]), 5.0, X.ES_, None, 24, benih=j, kilat=.25)
    return d


# ------------------------------------------------------------ J: bilah lewat setipis rambut, dalam gerak sangat lambat
LAMBAT["tipis"] = [(f(21) - .2, 1), (f(21.05), 1), (f(21.25), .085), (f(23.35), .085), (f(23.5), 1.1), (f(24) + .5, 1)]
JK = waktu("tipis", f(22.45))
PJ_ = K5 + V(7.0, 17.0, 16.0)
GTI = Pendekar([(JK - .6, dict(h=tuple(PJ_ + V(.3, -1.2, 2.2)), yaw=pi + .2, lean=.5, bank=.1, r=("l", -.2, -1.0, -.6, -.8), l=("l", .2, -.75, .35, .2))), (JK, dict(h=tuple(PJ_), yaw=pi, lean=.34, bank=.18, r=("l", -.25, -1.0, -.65, -.9), l=("l", .22, -.62, .42, .2))), (JK + .2, dict(h=tuple(PJ_ + V(-.1, .2, -.9)), yaw=pi - .4)), (JK + .7, dict(h=tuple(PJ_ + V(-.3, -1.5, -3)), yaw=pi - .8))],
               [(JK - .6, dict(ka=(-.92, 1.95, .10), D=(-.80, .35, -.50))), (JK - .12, dict(ka=(-.85, 2.0, .45), D=(-.85, .10, .35))), (JK, dict(ka=(-.32, 1.98, .98), D=(-.06, .04, 1))), (JK + .12, dict(ka=(.25, 1.9, .9), D=(.85, .0, .45))), (JK + .5, dict(TEBASAN["kiri"][2]))])


def _bilah(g_, T, d):
    """Titik di bilah pedang sejauh d dari genggaman, menurut naskah gerak."""
    h, R, _, ka, _, D, _ = g_(T)
    return h + R @ (ka - V(0, 1.36, 0) + d * D)


PN_ = _bilah(GTI, JK, 1.75)
_utip = R_TI = None


def tipis(m, T):
    seting(m, T)
    armada_(m, T, "tipis", (0, 5, 6, 7, 8, 9), awak=False, awan_=AWAN5)
    u = ease(JK - .10, JK - .015, T) * (1 - ease(JK + .05, JK + .16, T))      # badan melenting ke belakang, bilah lewat di atas perutnya
    zems_p(m, T, GTI, "ti", rasa=dict(mata=.85, marah=.55, lirik=(0, -.1, .2 * u)))
    if HL.merekam():
        return
    x = max(0, T - JK - .10)
    p = PN_ + V(.05 * sin(2.2 * TV[0]), lerp(.075, -.085, u) + 6 * x * x + 1.2 * x, -.10 - 2.0 * x)
    g_ = rot(.35 * sin(1.3 * TV[0])) @ tilt(-1.30 * u + .06 * sin(3 * TV[0]))
    Ny.jejak(m, lambda t: p + V(1.4 * (JK - .1 - t) * 6, 1.2 * sin(8 * (t - JK)), 0) * (t < JK - .1), T, .2, .03) if T < JK - .05 else None
    Ny.nyamuk(m, T * 1.0 + .10 * TV[0], p, g_, 1.0, .25, Ny.UK, rasa=dict(ngantuk=.45, lirik=(0, .7 * u)))
    awan(m, PJ_ + np.array([(-9, -7, -6), (8, -9, 3), (-7, -11, 9), (13, -4, -12), (-15, -3, -14)]) + V(.4 * TV[0], 0, 0), np.array([3.2, 3.8, 3.4, 4.5, 5.0]), np.arange(5) * .8)


tipis2 = tipis


@di_efek
def e_tipis(T, eye):
    return X.garis_laju(PN_ + V(2.5, .1, .5), PN_ + V(-2.5, .1, .5), T - JK + .04, X.ES_, .5, 24, .22, 9) + X.cincin_suar(PN_, T - JK - .13, 6, X.ES_, .3, .04)


# ------------------------------------------------------------ K: kapal dipotong setipis roti, lalu gigitan
LAMBAT["roti"] = [(f(24) - .2, 1), (f(28) + .5, 1)]
_tr = [f(24.05 + .25 * k) for k in range(7)]                                   # satu lintasan tiap seperempat ketuk
O2, R2 = V(*K2_), rot(KP[2][1])


def _roti_p(T):
    """Zems melesat bolak-balik menembus kapal di tiap garis potong."""
    k = int(np.clip(np.searchsorted(_tr, T, "right") - 1, 0, 6))
    d = (-1) ** k
    u = (T - _tr[k]) / (.25 * B)
    z = Z_IRIS[k]
    z1 = Z_IRIS[min(6, k + 1)]
    x = ease(0, .80, u)
    y = ease(.70, 1, u)
    return V(-5.8 * d + 11.6 * d * x, 2.6 + 1.3 * sin(pi * u), lerp(z, z1, y)), d, u


def _hr(T):
    p, d, u = _roti_p(T)
    h = O2 + R2 @ p
    yw = KP[2][1] + d * pi / 2
    R = rot(yw) @ tilt(.95)
    kk = [(h + R @ V(-.2, -1.05, -.6), -.9), (h + R @ V(.2, -.8, .3), .2)]
    return h, R, kk, V(-.9, 1.9, .35), V(0, 0, 0), unit(V(-1, .0, .25)), 0.0


def roti(m, T):
    seting(m, T)
    armada_(m, T, "roti", (1, 2, 4, 0), awak=False, awan_=AWAN2)
    zems_p(m, T, _hr, "rt", rasa=dict(mata=.7, marah=.6), mentah=True)
    if HL.merekam():
        return
    for k, z in enumerate(Z_IRIS):                                             # garis potong menyala di geladak dan dinding
        t = T - _tr[k] - .03
        if t > 0:
            w = float(np.clip(1.15 - .45 * t, .35, 1))
            a_ = float(Ar.lebar(z)) + .12
            q = [V(-a_, -5.2, z), V(-a_ - .1, 0, z), V(-a_, 1.25, z), V(a_, 1.25, z), V(a_ + .1, 0, z), V(a_, -5.2, z)]
            q[2:4] = [V(-a_, .08, z), V(a_, .08, z)]
            for a, b in zip(q, q[1:]):
                m.rod(O2 + R2 @ a, O2 + R2 @ b, .06 * w + .02, CAHAYA, w, 6)
    si_nyamuk(m, T, lambda_jalur(lambda t: _hr(t + .035)[0] + V(0, .9 + .3 * sin(20 * t), 0)), besar=2.0, ekor=.16, tebal=.09)
    Ar.pasukan(m, O2 + np.array([(1.2 * (-1) ** k, 0, .5 * (a + b)) for k, (a, b) in enumerate(zip(Z_IRIS, Z_IRIS[1:]))]) @ R2.T, KP[2][1], "kaku", T=T, goyang=.01)


class lambda_jalur:
    def __init__(s, f_):
        s.f_ = f_

    def __call__(s, T):
        return np.asarray(s.f_(T), float)

    def laju(s, T):
        return (s(T + .012) - s(T - .012)) / .024


roti2 = roti


@di_efek
def e_roti(T, eye):
    d = []
    for k, t in enumerate(_tr):
        p = O2 + R2 @ V(0, 2.2, Z_IRIS[k])
        d += X.pukulan(p, T - t - .03, 1.5, X.ES_, None, 16, benih=80 + k, kilat=.25)
        d += X.garis_laju(O2 + R2 @ V(-8 * (-1) ** k, 2.6, Z_IRIS[k]), O2 + R2 @ V(8 * (-1) ** k, 2.6, Z_IRIS[k]), T - t, X.ES_, 1.0, 24, .14, k)
    return d


# mendarat membelakangi kapal; kapalnya baru jatuh belakangan; nyamuknya hinggap di pipi
MB = f(26.05)
GMD = Pendekar(gk([(f(25.5), dict(h=(.9, 6.5, -6), yaw=-.45, lean=.3, r=("l", -.2, -1, -.4, -.5), l=("l", .2, -.8, .4, .3))), (MB - .02, dict(h=(0, HZ + .1, -.1), lean=.1)), (MB + .05, dict(h=(0, HZ - .50, 0), lean=.42, r=("w", -.42, 0, .35), l=("w", .36, 0, -.50))), (MB + .22, dict(h=(0, HZ - .46, 0), lean=.36)), (f(26.9), dict(h=(0, HZ - .04, 0), lean=.02, yaw=-.45, r=("w", -.24, 0, .08), l=("w", .22, 0, -.12))), (f(27.3), dict(yaw=0.)), (T_SIAPA + .6, dict(h=(0, HZ - .03, 0), lean=.0))]),
               [(f(25.5), dict(TEBASAN["kiri"][0])), (MB - .03, dict(ka=(-.95, 1.9, .2), D=(-.85, .1, .2))), (MB + .06, dict(ka=(-1.0, 1.75, .25), D=(-.95, -.12, .30))), (f(26.42), dict(ka=(-1.0, 1.78, .25), D=(-.95, -.10, .30))), (f(26.52), dict(ka=(-.80, 1.50, .55), D=(-.45, -.72, .50))), (f(27.2), dict(ka=(-.62, 1.42, .40), D=(-.18, -.85, .42))), (T_SIAPA + .6, dict(ka=(-.62, 1.42, .40), D=(-.18, -.85, .42)))])
PIPI = (.235, -.135)


def pipi(k, H, s=1.5, miring=.15):
    """Letak dan kerangka nyamuk yang hinggap di pipi kiri Zems."""
    n = unit(H @ V(.55, -.05, .83))
    q = k + H @ np.asarray(K_.muka(*PIPI, 1.06, .0))
    y = n
    z = unit(H @ V(-.55, -.55, .25) - y * (y @ (H @ V(-.55, -.55, .25))))
    R = np.column_stack((np.cross(y, z), y, z))
    return q + y * .46 * Ny.UK, R


def benjol(m, k, H, s):
    """Bentol merah bekas gigitan."""
    if s > .01 and not HL.merekam():
        n = unit(H @ V(.50, -.10, .86))
        c = k + H @ np.asarray(K_.muka(*PIPI, 1.06, .0))
        bola(m, c + .035 * s * n, s * V(.095, .095, .085), CAT, H, .018, JAS, 15, 10)
        bola(m, c + s * (.105 * n + H @ V(.025, .03, 0)), s * V(.022, .022, .016), CAT, H, 0, KERTAS, 8, 6)


NMD = Jalur(*gj([(f(26.6), 1.6, 4.0, -1.0), (f(26.95), -1.2, 3.3, .2), (f(27.2), .7, 3.5, -.2), (f(27.42), 1.0, 2.9, .5), (f(27.6), .62, 2.66, .78)]), dengung=.03)
NPG = Jalur(*gj([(T_GIGIT + .30, .42, 2.60, .75), (T_GIGIT + .55, .85, 2.55, .6), (T_GIGIT + .9, .80, 3.1, -.3), (T_GIGIT + 1.3, -.3, 3.55, -.7), (T_GIGIT + 1.9, -1.0, 3.2, -.4)]), dengung=.04)
merah_ = lambda T: float(1 if T < T_WUJUD else 1 - ease(T_WUJUD, T_WUJUD + .08, T))


def gigit(m, T):
    seting(m, T)
    armada_(m, T, "roti", (1, 2, 4, 0), awak=True, awan_=AWAN2)
    b = bicara(T, *U["you bit me"][:2])
    k_ = ease(T_GIGIT - .01, T_GIGIT + .04, T)
    u = ease(T_GIGIT + .25, T_GIGIT + .55, T)
    r_ = zems_p(m, T, GMD, "md", rasa=dict(buka=.5 * b, mata=lerp(lerp(.58, 1.35, k_), .80, u), marah=lerp(.2, .75, u), alis=-.35 + .5 * k_ * (1 - u), lirik=(lerp(0, .55 * (1 - .6 * u), k_), -.12 * k_, .0), senyum=lerp(.10, -.15, k_)), turn=-.05 * k_, nod=-.10 * denyut(T_GIGIT, T_GIGIT + .3, T))
    if HL.merekam():
        return
    sarung_bukit(m, isi=False)
    h, R, (k, H) = r_
    bk = ease(T_GIGIT + .05, T_GIGIT + .30, T) * (1 + .35 * denyut(T_GIGIT + .2, T_GIGIT + .5, T))
    if T > T_GIGIT + .25:
        benjol(m, k, H, bk)
    s_ = 1.2
    p, Q = pipi(k, H, s_)
    p = p + Q[:, 1] * .19 * bk * (T > T_GIGIT + .05)                            # bentolnya membesar dan mengangkat nyamuknya
    isi = .25 + .95 * ease(T_GIGIT, T_GIGIT + .25, T)
    if T < f(27.6):
        si_nyamuk(m, T, NMD, ke=k, besar=s_, ekor=.45, tebal=.045, rasa=dict(ngantuk=.35))
    elif T < T_GIGIT + .30:
        w = ease(f(27.6), f(27.72), T)
        c = .012 * denyut(f(27.8), T_GIGIT, T) - .004 * ease(T_GIGIT - .03, T_GIGIT, T)
        Ny.nyamuk(m, T, lerp(NMD(f(27.6)), p, w) + Q[:, 1] * c, Q @ tilt(.22 * ease(T_GIGIT - .03, T_GIGIT, T)), float(1 - w), isi, Ny.UK, rasa=dict(ngantuk=.4))
    else:
        w = ease(T_GIGIT + .30, T_GIGIT + .45, T)
        v = NPG.laju(T)
        Ny.jejak(m, lambda t: lerp(p, NPG(t), ease(T_GIGIT + .30, T_GIGIT + .45, t)), T, .45, .04, mulai=T_GIGIT + .30)
        Ny.nyamuk(m, T, lerp(p, NPG(T), w), Ny.hadap_(v + V(0, 0, .5), .3), w, 1.2, Ny.UK, rasa=dict(ngantuk=.75))
    debu(m, BK, T - MB - .03, 2.0, 10, .7, .4)


gigit2 = gigit3 = gigit4 = gigit


@di_efek
def e_gigit(T, eye):
    c = BK + V(.24, 2.62, .5)
    return X.dinding_kejut(BK + V(0, .05, 0), T - MB - .03, X.ES_, 3.5, .7, .35) + X.cincin_suar(O2 + V(0, 3, 0), T - T_ROTI, 34, X.ES_, .4, .04) + X.cincin_suar(c, T - T_GIGIT, 1.5, X.API_ if hasattr(X, "API_") else X.EMAS_, .25, .06)


# ------------------------------------------------------------ "Who bit him?!": semua menunjuk teman di sebelahnya
PS5 = K5 + V(-.6, 0, 1.6)
BS5 = np.array([(x, 0, -2.0) for x in (-3.8, -2.35, -.9, .9, 2.35, 3.8)], float)


def siapa(m, T):
    seting(m, T)
    armada_(m, T, "roti", (0, 3, 5, 6, 7, 8, 9), awan_=AWAN5)
    b = bicara(T, *U["who bit him"][:2])
    g_ = .05 * sin(36 * T) * b
    lb = m.shot != "siapa2" or HL.merekam()
    if lb:
        brask(m, T, PS5, 0.0, "sp", topi=0.0, ka=(-1.00 + g_, 2.75 + .2 * b, .45), ki=(1.00 + g_, 2.75 + .2 * b, .45), lean=.06 + .14 * b, turn=.2 * sin(8 * T), rasa=dict(buka=1.1 * b, marah=1.1, mata=1.15, senyum=-.3, lirik=(.5 * sin(9 * T), 0)))
    if not HL.merekam():
        Ar.pasukan(m, K5 + BS5 + V(0, .10 * abs(sin(14 * T)), 0) * np.ones((6, 1)) * (np.arange(6) % 2)[:, None], .0, "tunjuk", topi=0, T=T, goyang=.03)


siapa2 = siapa


# ------------------------------------------------------------ "Last chance.": wujud kekuatan keluar
def daya_(T):
    return meledak(T, T_WUJUD)


def akhir_(m, T):
    d = daya_(T)
    b = bicara(T, *U["last chance"][:2])
    seting(m, T, redup=.55 * min(1, d), silau=.35 * denyut(T_WUJUD - .02, T_WUJUD + .16, T), pusat=BK + V(0, 2, 0))
    armada_(m, T, "roti", (0, 1, 2, 3, 4, 5, 6), awak=False)
    u = ease(T_WUJUD - .05, T_WUJUD + .15, T)
    k, H, _ = zems(m, T, BK, 0.0, "ak", ka=tuple(lerp(V(-.62, 1.42, .40), V(-.95, 1.62, .42), u)), lepas=True, arah_alat=tuple(unit(lerp(V(-.18, -.85, .42), V(-.75, -.55, .35), u))), daya=d, angin=1.2 * min(1, d), lean=.03 - .08 * denyut(T_WUJUD, T_WUJUD + .4, T), rasa=dict(buka=.5 * b, mata=.62, marah=.85, senyum=-.1, lirik=(.18 * sin(3 * T) * (1 - u), .12)))
    if HL.merekam():
        return
    benjol(m, k, H, merah_(T))
    nj = lambda_jalur(lambda t: BK + V(.9 * sin(2.6 * t + 1) + .2, 2.9 + .25 * sin(3.9 * t), 1.9 + .3 * cos(2.6 * t)))
    si_nyamuk(m, T, nj, ke=BK + V(0, 2.7, 8), besar=1.1, ekor=.45, tebal=.035, rasa=dict(ngantuk=.6), isi=1.1)
    debu(m, BK, T - T_WUJUD, 5.0, 16, .9, .5)


akhir_2 = akhir_3 = akhir_


@di_efek
def e_akhir_(T, eye):
    c = BK + V(0, .05, 0)
    t = T - T_WUJUD
    return X.tanah_retak(c, t, X.ES_, 3.4, 2.4) + X.dinding_kejut(c, t, X.ES_, 9.0, 2.2, .6) + X.pukulan(BK + V(0, 1.6, -.4), t, 2.6, X.ES_, None, 44, benih=91, kilat=.35, laju=1.6) + X.cincin_suar(BK + V(0, 1.8, 0), t, 16, X.ES_, .5, .04)


# ------------------------------------------------------------ "Fire everything!"
LAMBUNG6 = [V(0, 0, 0), eye3]


def tembak(m, T):
    seting(m, T)
    armada_(m, T, "roti", (0, 3, 5, 7, 8, 9), awan_=AWAN5)
    if not HL.merekam():
        LAMBUNG6[:] = satu_kapal(m, T, 6, "tinggi", 3.6 * (T - waktu("roti", T_RING[0])))[-1]   # bagian bawah, yang bermeriam
    b = bicara(T, *U["fire everything"][:2])
    t0, t1 = U["fire everything"][:2]
    a = ease(t0 - .1, t0 + .1, T)
    c = ease(t0 + .52, t0 + .64, T)                                            # lengan kanan diayun turun: tembak
    if m.shot == "tembak" or HL.merekam():
        brask(m, T, PS5, 0.0, "tm", topi=0.0, ka=tuple(lerp(lerp(V(-.7, 1.7, .5), V(-.72, 3.25, .15), a), V(-.42, 2.1, 1.25), c)), ki=(.85, 1.75, .35), jari=("tunjuk", None), lean=.02 + .20 * c, rasa=dict(buka=1.1 * b, marah=1.2, mata=1.1, senyum=-.3))
        if not HL.merekam():
            Ar.pasukan(m, K5 + BS5[[0, 1, 4, 5]], 0.0, "kaget", topi=0, T=T)
    elif not HL.merekam():                                                      # awak berjajar di belakang meriam kapal 6
        o, R = LAMBUNG6
        Ar.pasukan(m, o + np.array([(-4.3, 0, z) for z in (-4.6, -1.9, .8, 3.5)]) @ R.T, KP[6][1] - pi / 2, "tegak", T=T)


tembak2 = tembak


@di_efek
def e_tembak(T, eye):
    if T < T_TEMBAK + .7:
        return []
    o, R = LAMBUNG6
    u = ease(T_TEMBAK + .7, G0, T)
    return [q for z in Ar.MERIAM_Z for q in X.suar_diam(o + R @ V(-6.5, Ar.YM, z), .5 + 1.1 * u, X.API_, .9 * u)]


_k1 = lambda x, y, z: tuple(K1_ + V(x, y, z))
_kn = lambda j, x, y, z: tuple(KP[j][0] + V(x, y, z))
_pb = lambda x, y, z: tuple(PB5 + V(x, y, z))
_k2 = lambda x, y, z: tuple(O2 + R2 @ V(x, y, z))
gbp = lambda p, kunci: [(q[0], tuple(np.asarray(q[1], float) + p), tuple(np.asarray(q[2], float) + p), *q[3:]) for q in kunci]
_hlv = lambda T: _hl(T)
_TN = _tip(1.35) - BK + V(0, .09, 0)                                             # letak nyamuk di ujung pedang, dari tempat laga
BIDIKAN_LAGA = [
    bidik("tebas", gb([(f(0), (-3.4, 2.9, -4.4), (.1, 2.5, -.9), 54, 9), (f(.8), (-2.4, 1.7, -4.9), (.0, 2.3, -1.0), 50, 2), *_hentak(f(1), (-2.2, 1.6, -4.9), (.0, 2.2, -1.1), 49, 0, (-1.5, 1.3, -5.2), (.0, 2.05, -1.1), 56, -6), (f(1.48), (-.6, 1.2, -5.3), (.0, 2.1, -1.1), 52, -8)]), "siang_", tuple(BK + V(0, 0, -1)), 15, .05),
    bidik("tebas2", [(f(1.46), _k1(17, 15, 31), _k1(0, 7, 0), 52, 6), (f(1.68), _k1(16, 14, 29), _k1(0, 7, 0), 50, 1), (f(1.9), _k1(17, 12, 29), _k1(3, 6, 0), 56, -4), (f(2.5), _k1(20, 9, 27), _k1(6, 2, 0), 60, -8)], "siang", tuple(K1_), 36, .06),
    bidik("tebas3", gb([(f(2.48), (3.9, 1.0, -3.6), (-.1, 2.6, -.9), 56, -8), (f(2.9), (3.3, 1.1, -3.9), (-.1, 2.7, -1.0), 54, -2), *_hentak(f(3), (3.2, 1.1, -3.9), (.0, 2.5, -1.1), 52, 0, (2.9, .8, -4.6), (.1, 2.0, -1.2), 62, 6), (f(3.36), (1.9, .9, -5.2), (.15, 2.2, -1.2), 58, 8)]), "siang_", tuple(BK + V(0, 0, -1)), 15, .05),
    bidik("tebas4", [(f(3.34), _kn(3, 18, 11, 46), _kn(3, 0, 7, 0), 54, -6), (f(3.5), _kn(3, 17, 10, 42), _kn(3, 0, 6, 0), 52, 0), (f(4.02), _kn(3, 20, 7, 38), _kn(3, 2, 2, 0), 62, 6)], "siang", tuple(KP[3][0]), 38, .06),
    bidik("serbu", gb(busur((f(4) - .01, (0, 0, -1.2), 205, 4.6, 1.5, (0, 2.3, -1.0), 54, 8), (f(4.5), (0, 0, -1.7), 168, 4.3, 1.3, (0, 2.25, -1.6), 52, 0), (f(5.02), (0, 0, -2.2), 128, 4.4, 1.6, (0, 2.25, -2.1), 54, -7))), "siang_", tuple(BK + V(0, 0, -2)), 15, .05),
    bidik("serbu2", gb(busur((f(5), (0, 0, -2.6), 288, 4.7, 2.6, (0, 2.3, -2.5), 54, -7), (f(5.62), (0, 0, -3.0), 222, 4.5, 1.4, (0, 2.2, -3.0), 56, 7))), "samping_", tuple(BK + V(0, 0, -2.5)), 15, .05),
    bidik("sosis", [(f(5.56), _kn(4, -17, 1.5, 16), _kn(4, -5, -1.4, 5), 52, 7), (f(6.35), _kn(4, -17.5, -.5, 11), _kn(4, -6, -2.4, 1), 56, -5)], "samping_", tuple(KP[4][0]), 24, .06),
    bidik("hinggap", gb([(f(6.33), (4.4, 2.2, -5.4), (.2, 2.75, -2.1), 52, 6), (f(6.75), (3.5, 2.5, -5.3), (.25, 2.6, -2.2), 48, 1), (f(7.0), (3.0, 2.6, -5.2), (.25, 2.55, -2.2), 46, -1)]), "siang_", tuple(BK + V(0, 0, -1)), 15, .07),
    bidik("hinggap2", [(t, tuple(ny_(t) + V(lerp(-.16, -.03, w), lerp(.13, .065, w), lerp(-.55, -.25, w))), tuple(ny_(t) + V(-.01, lerp(.07, .035, w), 0)), 50, lerp(-4, 3, w)) for t in np.linspace(f(6.98), f(8.0), 9) for w in (ease(f(6.9), f(7.7), t),)], "siang_", tuple(BK + V(0, 0, -1)), 13, .05),
    bidik("lompat", gb([(f(7.98), (1.6, 1.3, 3.9), (0, 2.2, -1.0), 60, -4), (f(8.15), (1.7, 1.2, 4.1), (.1, 2.2, -2.0), 62, 0), (f(8.32), (1.8, 1.2, 4.4), (.6, 6.0, -12), 70, 7), (f(8.66), (1.7, 1.3, 4.2), (1.5, 9.0, -30), 60, 3)]), "siang", tuple(BK), 18, .05),
    bidik("lompat2", ikut("lompat", _hlv, (f(8.64), (2.6, .6, -4.6), (0, 1.0, -.4), 54, -12), (f(9.0), (.4, 1.7, -5.0), (.1, 1.1, -.5), 50, 0), (f(9.70), (-2.7, .9, -3.9), (.0, 1.0, -.4), 54, 13)), "siang_", tuple(_hl(.5 * (L0 + L1))), 60, .05),
    bidik("lompat3", [(f(9.68), _k5(3.3, 1.5, 6.4), tuple(_hl(waktu("lompat", f(9.72)))), 64, 7), (f(9.88), _k5(3.2, 1.6, 6.6), tuple(_hl(waktu("lompat", f(9.90))) + V(0, .8, 0)), 60, 2), *_hentak(f(10), _k5(3.2, 1.6, 6.8), _k5(-1.5, 2.0, 12.0), 56, 0, _k5(3.4, 1.2, 6.0), _k5(-1.6, 1.7, 11.4), 66, -6), (f(10.42), _k5(3.1, 1.4, 6.4), _k5(-1.6, 1.9, 11.3), 60, -3)], "siang_", tuple(K5 + V(0, 0, 8)), 20, .05),
    bidik("topi", [(f(10.40), _k5(-9.9, 4.6, 8.4), _k5(-2.0, 3.0, 7.4), 62, 5), (f(10.95), _k5(-9.9, 4.5, 5.6), _k5(-2.0, 3.1, 4.6), 61, 0), (f(11.50), _k5(-9.7, 4.3, 2.6), _k5(-2.0, 3.1, 1.6), 59, -5)], "samping_", tuple(K5 + V(0, 0, 4)), 20, .05),
    bidik("topi2", [(f(11.48), _k5(-5.3, 3.5, 10.6), _k5(-2.6, 2.6, 5.0), 50, 6), (f(12.02), _k5(-4.9, 3.0, 8.9), _k5(-2.5, 2.6, 4.0), 46, -2)], "samping_", tuple(K5 + V(0, 0, 4)), 18, .07),
    bidik("pangkas", [(f(12), _pb(-1.9, 4.6, 5.6), _pb(.1, 3.9, 0), 48, -7), (f(12.6), _pb(-1.3, 4.2, 4.5), _pb(.05, 4.1, 0), 46, 0), (f(12.82), _pb(-1.2, 4.1, 4.6), _pb(.05, 4.2, .2), 50, 2)], "siang", tuple(PB5), 14, .07),
    bidik("pangkas2", [(f(12.80), _pb(-6.2, 5.4, 2.2), _pb(0, 4.5, 1.2), 52, 8), *_hentak(f(13), _pb(-5.8, 5.0, 2.6), _pb(.1, 4.5, 1.1), 48, 2, _pb(-5.2, 4.4, 3.4), _pb(.2, 4.6, 1.0), 56, -6), (f(13.60), _pb(-4.2, 4.0, 4.2), _pb(.2, 4.7, .8), 52, -8)], "samping_", tuple(PB5), 16, .05),
    bidik("pangkas3", [(f(13.58), _pb(.9, 3.5, 2.75), _pb(0, 3.85, 0), 62, 5), (f(14.02), _pb(.4, 3.6, 2.6), _pb(0, 4.0, 0), 60, -2)], "siang", tuple(PB5), 14, .08),
    bidik("panjat", ikut("panjat", lambda T: GPJ(T)[0], (f(14) - .02, (4.6, 2.2, -2.2), (.0, .7, -.5), 63, -9), (f(14.3), (4.8, .8, -2.4), (.0, .8, -.55), 62, -4), (f(14.6), (4.8, -.6, -2.6), (.0, 1.0, -.6), 60, 0), (f(15.14), (4.0, -1.2, -3.6), (.0, 1.0, -.6), 63, 9)), "siang_", tuple(K5 + V(0, 8, ZT5)), 24, .05),
    bidik("panjat2", ikut("panjat", lambda T: GPJ(T)[0], (f(15.12), (-2.9, 4.2, -2.6), (.2, .6, .4), 62, -14), (f(15.6), (-1.0, 4.7, -3.0), (.2, .7, .4), 60, -2), (f(16.12), (2.2, 4.2, -2.7), (.1, .9, .4), 64, 12)), "siang_", tuple(K5 + V(0, 8, ZT5)), 24, .05),
    bidik("panjat3", [(f(16.10), _k5(9.5, 7.5, -19), _k5(.2, 13.5, ZT5), 58, 7), (f(16.5), _k5(8.8, 7.0, -18), _k5(0, 10.0, ZT5), 60, 0), (f(17.02), _k5(8.2, 6.6, -17.5), _k5(0, 5.0, ZT5), 60, -6)], "siang_", tuple(K5 + V(0, 6, 0)), 30, .06),
    bidik("laras_", [(f(16.98), _k5(3.6, 3.3, 14.6), _k5(-2.0, 2.5, 6.5), 58, 6), (f(17.45), _k5(3.0, 3.0, 14.2), _k5(-2.0, 2.3, 7.5), 52, 0), (f(17.78), _k5(2.8, 3.4, 14.0), _k5(-2.0, 2.9, 8.6), 56, -3)], "siang", tuple(K5 + V(-1, 0, 7)), 20, .06),
    bidik("laras_2", [(f(17.76), _k5(-9.2, 5.2, 13.4), _k5(-2.3, 3.6, 10.3), 54, -7), *_hentak(f(18), _k5(-9.0, 4.8, 12.8), _k5(-2.3, 2.6, 10.0), 50, 0, _k5(-9.0, 4.0, 13.6), _k5(-2.3, 2.0, 9.6), 60, 6), (f(18.46), _k5(-8.4, 4.2, 13.8), _k5(-2.3, 2.0, 9.6), 56, 2)], "samping_", tuple(K5 + V(-1, 0, 9)), 20, .05),
    bidik("laras_3", [(f(18.44), _k5(-3.7, 2.9, 8.5), _k5(-2.60, 2.6, 11.9), 49, -5), (f(18.75), _k5(-3.5, 2.9, 8.6), _k5(-2.68, 2.62, 11.9), 46, -1), (f(19.02), _k5(-3.3, 2.9, 8.7), _k5(-2.70, 2.65, 11.9), 44, 1)], "siang_", tuple(ZH), 14, .10),
    bidik("cincin", [(f(19), tuple(PI_ + V(-3.4, -2.6, -5.6)), tuple(PI_ + V(-.6, .3, 0)), 60, 9), (f(19.5), tuple(PI_ + V(-1.0, -1.0, -6.0)), tuple(PI_ + V(0, .8, -.6)), 54, 0), (f(19.74), tuple(PI_ + V(.4, -.6, -5.9)), tuple(PI_ + V(0, .9, -.6)), 52, -3), (f(19.98), tuple(PI_ + V(1.6, .6, -6.6)), tuple(PI_ + V(0, .7, -.4)), 62, -8)], "siang_", tuple(PI_), 16, .05),
    bidik("cincin2", [(f(19.96), _k5(2, 21, 4), tuple(KP[7][0] + V(6, 6, 0)), 56, 8), (f(20.10), _k5(2.5, 21, 3.5), tuple(KP[7][0] + V(4, 5, 0)), 54, 3), (f(20.36), _k5(3.5, 21, 3), tuple(KP[8][0] + V(0, 6, 0)), 54, 0), (f(20.70), _k5(5, 21, 2), tuple(KP[6][0] + V(0, 4, 0)), 56, -5), (f(21.02), _k5(5.5, 21, 1), tuple(KP[6][0] + V(0, 3, 0)), 60, -8)], "siang", tuple(K5 + V(0, 0, -20)), 90, .05),
    bidik("tipis", gbp(PN_, busur((f(21), (0, 0, .8), 250, 5.0, .3, (0, .1, 1.3), 52, 10), (f(21.3), (0, 0, .6), 232, 3.9, -.2, (0, .05, 1.0), 48, 4), (f(22.1), (0, 0, .5), 190, 3.3, -.3, (0, .05, .9), 46, -2), (f(22.52), (0, 0, .5), 168, 3.2, .1, (0, .05, .8), 46, -5))), "siang_", tuple(PJ_), 14, .05),
    bidik("tipis2", gbp(PN_, busur((f(22.50), (0, -.04, -.1), 78, .44, -.02, (0, -.02, -.1), 50, 6), (f(23.1), (0, -.04, -.1), 104, .33, -.05, (0, -.03, -.1), 50, 0), (f(23.42), (0, -.04, -.1), 118, .42, -.05, (0, .0, -.1), 52, -4), (f(24), (0, 0, -.1), 132, 2.2, .0, (0, .5, -.1), 60, -10))), "samping", tuple(PJ_), 14, .05),
    bidik("roti", [(f(23.98), _k2(-4.2, 4.3, 7.5), _k2(.3, 2.3, -6), 62, 8), (f(24.6), _k2(-3.9, 4.2, 9.0), _k2(.2, 2.3, -4), 60, 0), (f(25.02), _k2(-3.6, 4.2, 10.5), _k2(0, 2.3, -2), 60, -6)], "siang", tuple(K2_), 34, .06),
    bidik("roti2", [(f(25.0), _k2(7.5, 4.6, 20), _k2(0, 2.2, 3), 60, -8), (f(25.5), _k2(6.0, 4.6, 22), _k2(0, 2.2, 6), 58, 0), (f(26.0), _k2(4.5, 5.0, 24), _k2(0, 2.2, 8), 60, 7)], "siang", tuple(K2_), 34, .06),
    bidik("gigit", gb([(f(25.98), (-4.3, 1.0, 4.0), (-1.0, 3.2, 0), 64, -7), (f(26.15), (-4.2, 1.0, 3.9), (-1.0, 2.4, 0), 60, -1), (f(26.5), (-4.1, 1.4, 3.8), (-1.05, 2.5, 0), 58, 0), (f(27.05), (-3.9, 1.7, 3.7), (-1.0, 2.5, 0), 57, 3)]), "siang", tuple(BK), 16, .07),
    bidik("gigit2", [(t, tuple(lerp(BK + V(lerp(-.9, -.35, ease(f(27), f(28.5), t)), 2.85, 3.2), q + dk * unit(V(.62, .12, .80)), w)), tuple(lerp(BK + V(.17, 2.74, 0), q + V(-.02, .02, 0), w)), 46, lerp(4, -4, w) - 6 * denyut(T_GIGIT + .02, T_GIGIT + .3, t))
                     for t in np.r_[np.linspace(f(27.03), T_GIGIT + .10, 9), np.linspace(T_GIGIT + .14, T_GIGIT + .42, 6)] for q in (ny_(max(t, 26.35)),) for w in (ease(f(27.1), f(27.75), t) * (1 - ease(T_GIGIT + .10, T_GIGIT + .30, t)),) for dk in (lerp(.40, .22, ease(f(27.6), T_GIGIT, t)),)], "siang", tuple(BK), 14, .04),
    bidik("gigit3", gb([(T_GIGIT + .40, (.25, 2.55, 3.3), (.05, 2.62, 0), 42, 3), (T_GIGIT + .9, (.15, 2.58, 2.9), (.04, 2.64, 0), 41, 0), (T_SIAPA - .02, (.05, 2.60, 2.55), (.03, 2.66, 0), 41, -2)]), "siang", tuple(BK), 14, .12),
    bidik("siapa", [(T_SIAPA - .02, _k5(-2.6, 3.0, 7.6), _k5(-.6, 3.4, 1.6), 50, -7), (T_SIAPA + .2, _k5(-1.9, 3.1, 6.2), _k5(-.6, 3.4, 1.6), 50, -1), (T_SIAPA + .50, _k5(-1.5, 3.2, 5.7), _k5(-.55, 3.5, 1.6), 50, 2)], "siang", tuple(K5), 16, .08),
    bidik("siapa2", [(T_SIAPA + .48, _k5(-3.6, 2.9, 3.6), _k5(-2.9, 2.35, -2.0), 50, 5), (T_AKHIR - .02, _k5(2.6, 2.9, 3.6), _k5(2.6, 2.35, -2.0), 50, -5)], "siang", tuple(K5), 16, .06),
    bidik("akhir_", gb([(T_AKHIR - .02, (1.7, 1.8, 3.1), (.0, 2.62, 0), 46, 5), (T_AKHIR + .4, (1.3, 1.9, 2.8), (.0, 2.66, 0), 44, 1), (T_WUJUD - .02, (1.0, 2.0, 2.6), (.0, 2.68, 0), 42, 1)]), "siang", tuple(BK), 14, .10),
    bidik("akhir_2", gb([(T_WUJUD - .03, (-3.1, 1.5, 1.9), (.0, 2.3, 0), 50, 3), (T_WUJUD + .10, (-4.2, .9, 2.5), (.0, 2.4, 0), 62, -6), (T_TEMBAK - .02, (-3.8, 1.0, 2.5), (.0, 2.4, 0), 58, -3)]), "siang", tuple(BK), 18, .06),
    bidik("tembak", [(T_TEMBAK - .03, _k5(2.2, 2.2, 7.2), _k5(-.7, 3.3, 1.6), 52, 8), (T_TEMBAK + .5, _k5(1.4, 2.0, 6.0), _k5(-.7, 3.4, 1.6), 52, 1), (T_TEMBAK + .74, _k5(1.0, 1.9, 5.9), _k5(-.7, 3.1, 1.6), 58, -4)], "siang", tuple(K5), 16, .07),
    bidik("tembak2", [(T_TEMBAK + .72, _kn(6, -17, 1.2, 20), _kn(6, -5, -1.0, 3), 50, 7), (G0 + .0, _kn(6, -13, -.6, 12), _kn(6, -6, -1.4, -4), 52, -5)], "samping_", tuple(KP[6][0]), 26, .07),
]
