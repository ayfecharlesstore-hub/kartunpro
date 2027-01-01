"""Satu cara memegang untuk semua tokoh. Gagang melintang di telapak; empat jari melingkarinya tegak lurus, bertumpuk sepanjang gagang; ibu jari menutup dari sisi lawan.
Letak pergelangan dihitung dari gagangnya, jadi tangan selalu ikut berputar bersama senjata dan tidak pernah bergeser.
Satuan tangan s = lebar kepalan. X = arah gagang di sisi ibu jari, Y = lanjutan lengan bawah, Z = arah hadap telapak. sisi = +1 tangan kanan, -1 tangan kiri."""
import pantau
from math import cos, pi, sin

import numpy as np
from engine.core import V, align, roundmesh, unit

GRS = .070                                                                     # tebal garis tinta


def kerangka(X, u, sisi):
    """Kolom X, Y, Z. u = arah lengan bawah (siku ke pergelangan)."""
    X = unit(np.asarray(X, float))
    y = np.asarray(u, float) - X * float(np.dot(u, X))
    n = np.linalg.norm(y)
    if n < 1e-3:
        y = np.cross(X, V(.3, .8, .5))
    Y = unit(y)
    return np.column_stack((X, Y, sisi * np.cross(X, Y)))


def mundur(r):
    """Letak pergelangan dari titik tengah genggaman, satuan s."""
    return V(0, -.80, -(r + .19))


def pergelangan(c, X, u, r, s, sisi):
    return c + s * (kerangka(X, u, sisi) @ mundur(r / s))


def _gumpal(m, c, r, R, bahan, garis, n=17, b=11, kotak_=.72):
    if np.linalg.det(R) < 0:
        R = R * V(-1, 1, 1)                                                    # tangan kiri: bentuknya setangkup, arah putarannya dibetulkan
    q = roundmesh(n, b)
    p = np.sign(q) * np.abs(q) ** kotak_
    N = q / np.asarray(r)
    N = N / np.linalg.norm(N, axis=2, keepdims=True)
    for g, k in ((0, bahan), (garis, (3, 0))):
        m.add(c + (p * (np.asarray(r))) @ R.T + g * (N @ R.T), *k, N @ R.T)


def _ruas(m, titik, r, bahan, garis, n=9):
    """Satu jari: ruas-ruas membulat."""
    r = np.broadcast_to(r, len(titik))
    for (a, b), x, y in zip(zip(titik, titik[1:]), r, r[1:]):
        for g, k in ((0, bahan), (garis, (3, 0))):
            d = b - a
            L = np.linalg.norm(d)
            t = np.linspace(0, 2 * pi, n + 1)
            A = align(d / max(L, 1e-6))
            q = np.array([[a + A @ V((x + g) * sin(w), 0, (x + g) * cos(w)) for w in t], [b + A @ V((y + g) * sin(w), 0, (y + g) * cos(w)) for w in t]])
            N = np.array([[A @ V(sin(w), 0, cos(w)) for w in t]] * 2)
            m.add(q, *k, N)
    for p, x in zip(titik, r):
        m.ball(p, x, *bahan, n=n + 2, m=8)
        m.ball(p, x + garis, 3, 0, n=n + 2, m=8)


XJ = (.41, .14, -.13, -.39)                                                    # telunjuk .. kelingking di sepanjang gagang
RJ = (.150, .155, .150, .132)


def _jari(m, titik, r, bahan, garis, n=9):
    """Satu jari utuh: tabung mulus mengikuti titik-titiknya, ujungnya membulat."""
    p = np.asarray(titik, float)
    r = np.broadcast_to(np.asarray(r, float), len(p)).astype(float)
    T = np.gradient(p, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    U = np.cross(T[0], T[len(T) // 2])
    U = U / (np.linalg.norm(U) + 1e-9) if np.linalg.norm(U) > 1e-6 else unit(np.cross(T[0], V(.3, .8, .5)))
    w = np.linspace(0, 2 * pi, n + 1)
    N = []
    for t in T:                                                                # sumbu samping tetap sebidang, jadi tabungnya tidak terpuntir
        u = unit(U - t * (U @ t) + 1e-9)
        v = np.cross(t, u)
        N.append(np.cos(w)[:, None] * u + np.sin(w)[:, None] * v)
    N = np.array(N)
    for g, k in ((0, bahan), (garis, (3, 0))):
        m.add(p[:, None] + N * (r[:, None, None] + g), *k, N)
    for i in (0, -1):
        m.ball(p[i], r[i], *bahan, n=n + 2, m=8)
        m.ball(p[i], r[i] + garis, 3, 0, n=n + 2, m=8)


SUDUT = np.array([.62, 1.15, 1.70, 2.25, 2.80, 3.35, 3.90, 4.40])              # letak ruas jari mengelilingi gagang, dari punggung ke telapak


def kepal(m, c, X, u, r, s, bahan, sisi=1, nyala=None, longgar=0.0):
    """Menggenggam batang berjari-jari r yang lewat titik c. Mengembalikan pergelangan. nyala = (bahan, v) garis menyala di punggung tangan (Zems). longgar 0..1: jari membuka.
    Keempat jari menempel rapat di gagang sepanjang lingkarannya, berjajar tanpa bersilang; ibu jari melingkar dari arah lawan di sebelah telunjuk."""
    R = kerangka(X, u, sisi)
    P = lambda x, y, z: c + s * (R @ V(x, y, z))
    q = max(.10, r / s)
    g = GRS * s
    n0 = len(getattr(m, "v", ()))
    _gumpal(m, P(-.01, -.10, -(q + .21)), s * V(.55, .56, .235), R, bahan, g)
    _gumpal(m, P(.33, -.36, -(q - .02)), s * V(.24, .30, .22), R, bahan, g, 13, 9, .9)          # pangkal ibu jari
    w = pergelangan(c, X, u, r, s, sisi)
    m.ball(w + .06 * s * (R @ V(0, 1, 0)), .285 * s, *bahan, n=12, m=9)         # sambungan telapak ke pergelangan, tanpa celah
    ukur = []
    for x, rf, pj in zip(XJ, RJ, (.97, 1.0, 1.0, .94)):
        rr = q + rf * .97                                                      # sisi dalam jari tepat menyentuh gagang
        l = longgar
        t = SUDUT * pj * (1 - .22 * l * np.linspace(0, 1, len(SUDUT)))
        k = rr * (1 + l * np.linspace(.15, .85, len(t))) + np.interp(SUDUT, [.62, 1.7], [.10, 0.0])     # buku jari sedikit menonjol
        titik = [P(x, .30, -(q + .24))] + [P(x, b * sin(a), -b * cos(a)) for a, b in zip(t, k)]
        _jari(m, titik, s * np.interp(np.linspace(0, 1, len(titik)), [0, .3, 1], [rf * 1.04, rf * .99, rf * .90]), bahan, g)
        ukur.append(titik)
    A = np.array([-.62, -1.08, -1.55, -2.02, -2.46, -2.86])                    # ibu jari melingkar dari arah lawan, sejajar dan rapat di samping telunjuk
    xi = np.array([.50, .62, .69, .70, .69, .67]) + .10 * longgar * np.linspace(0, 1, 6)
    k = (q + np.array([.27, .20, .165, .16, .155, .15])) * (1 + longgar * np.linspace(0, .9, 6))
    t = [P(.30, -.42, -(q + .16))] + [P(x, e * sin(a), -e * cos(a)) for x, a, e in zip(xi, A, k)]
    _jari(m, t, s * np.array([.20, .19, .178, .17, .165, .158, .145]), bahan, g)
    pantau.catat('genggam', m, n0, c, X, r, s, longgar, ukur, t)
    if nyala:
        m.rod(P(-.02, -.42, -(q + .46)), P(-.02, .22, -(q + .46)), .085 * s, *nyala, 8)
    return w


def cubit(m, c, O, u, ro, s, bahan, sisi=1):
    """Mencubit benda kecil berjari-jari ro di titik c: telunjuk dan jari tengah dari sisi O, ibu jari dari sisi lawannya, dua jari lain terlipat. Mengembalikan pergelangan."""
    Y = unit(np.asarray(u, float))
    Z = -np.asarray(O, float)
    Z = unit(Z - Y * (Z @ Y) + 1e-6)
    R = np.column_stack((sisi * np.cross(Y, Z), Y, Z))                         # telapak menghadap berlawanan dengan O
    P = lambda x, y, z: c + s * (R @ V(x, y, z))
    q, g = ro / s, GRS * s
    yb = -(.62 + .75 * q)                                                      # letak buku jari
    zb = -(.12 + .55 * q)
    _gumpal(m, P(-.12, yb - .46, zb), s * V(.53, .56, .235), R, bahan, g)
    for x, x1 in ((.29, .13), (.02, -.13)):
        _ruas(m, [P(x, yb, zb - .02), P(lerp_(x, x1, .5), -.12 - .10 * q, -(q * 1.02 + .30)), P(x1, .08 + .25 * q, -(q * .92 + .08))], s * np.array([.165, .155, .135]), bahan, g)
    for x in (-.25, -.50):
        _ruas(m, [P(x, yb, zb), P(x, yb + .42, zb + .22), P(x, yb + .22, zb + .62), P(x, yb - .16, zb + .55)], s * np.array([.160, .150, .145, .130]), bahan, g)
    _ruas(m, [P(.26, yb - .52, zb + .20), P(.40, yb + .02, .35 * q + .32), P(.05, .02 + .15 * q, q * .95 + .10)], s * np.array([.185, .170, .145]), bahan, g)
    return P(-.12, yb - 1.10, zb)


def lerp_(a, b, t):
    return a + (b - a) * t


def tatakan(m, c, N, u, s, bahan, sisi=1, lekuk=.16):
    """Telapak terbuka menyangga benda dari bawah. c = titik di permukaan telapak, N = arah hadap telapak. Mengembalikan pergelangan."""
    Z = unit(np.asarray(N, float))
    Y = np.asarray(u, float)
    Y = unit(Y - Z * (Y @ Z) + 1e-6)
    R = np.column_stack((sisi * np.cross(Y, Z), Y, Z))
    P = lambda x, y, z: c + s * (R @ V(x, y, z))
    g = GRS * s
    _gumpal(m, P(0, -.05, -.22), s * V(.55, .55, .22), R, bahan, g)
    for x, e, L in ((.41, .16, .92), (.14, .05, 1.0), (-.13, -.06, .95), (-.39, -.18, .78)):
        a, b = lekuk * .5, lekuk * 1.6
        p0 = V(x, .42, -.20)
        p1 = p0 + .52 * L * V(sin(e), cos(e) * cos(a), sin(a))
        p2 = p1 + .44 * L * V(sin(e), cos(e) * cos(b), sin(b))
        _ruas(m, [P(*p0), P(*p1), P(*p2)], s * np.array([.160, .150, .130]), bahan, g)
    _ruas(m, [P(.40, -.32, -.12), P(.74, -.02, .02), P(.86, .36, .16)], s * np.array([.185, .165, .140]), bahan, g)
    return P(0, -.72, -.20)


def sumpit(m, c, D, u, s, bahan, sisi=1, buka=0.0, warna=((4, 0), (4, 0)), L=(4.6, 2.2)):
    """Sepasang sumpit dijepit ibu jari, telunjuk, dan jari tengah. c = titik jepit, D = arah ujung sumpit. buka = jarak ujungnya. Mengembalikan (pergelangan, titik di antara kedua ujung)."""
    D = unit(np.asarray(D, float))
    Y = unit(np.asarray(u, float))
    Z = D - Y * (D @ Y)
    Z = unit(Z + 1e-6)
    R = np.column_stack((sisi * np.cross(Y, Z), Y, Z))
    P = lambda x, y, z: c + s * (R @ V(x, y, z))
    g = GRS * s
    d = R.T @ D
    ujung = []
    n_ = unit(V(1, .35, 0) - d * (d @ V(1, .35, 0)))
    for j, bb in enumerate((1, -1)):                                           # sumpit atas dan bawah, ujungnya berjarak buka (satuan s)
        a = V(.05, 0, 0) + .16 * bb * n_
        e = unit(L[0] * d + bb * (.5 * buka - .16) * n_)
        p, q = P(*(a - L[1] * e)), P(*(a + L[0] * e))
        m.rod(p, q, .062 * s, *warna[j], 9)
        m.rod(p, q, .062 * s + .6 * g, 3, 0, 9)
        ujung.append(q)
    yb, zb = -.62, -.62
    _gumpal(m, P(-.10, yb - .42, zb), s * V(.53, .52, .235), R, bahan, g)
    _ruas(m, [P(.30, yb, zb), P(.26, .24, -.52), P(.10, .42, .06)], s * np.array([.165, .155, .135]), bahan, g)                 # telunjuk di atas sumpit
    _ruas(m, [P(.02, yb, zb), P(-.10, .02, -.42), P(-.08, .04, .16)], s * np.array([.165, .155, .135]), bahan, g)               # jari tengah di antara keduanya
    for x in (-.25, -.50):
        _ruas(m, [P(x, yb, zb), P(x, yb + .40, zb + .24), P(x + .04, yb + .18, zb + .64), P(x + .06, yb - .16, zb + .55)], s * np.array([.160, .150, .145, .130]), bahan, g)
    _ruas(m, [P(.24, yb - .46, zb + .20), P(.48, -.52, -.05), P(.26, -.10, .22)], s * np.array([.185, .170, .150]), bahan, g)
    return P(-.10, yb - 1.02, zb), .5 * (ujung[0] + ujung[1]) - .55 * s * D


# ------------------------------------------------------------ lengan yang menyesuaikan genggaman
def lengan(a, c, X, r, s, sisi, L, hint, tepat=True):
    """Lengan dua ruas dari bahu a ke genggaman di c. Siku dipilih supaya lengan bawah tidak sejajar gagang. Mengembalikan (siku, pergelangan, u, c akhir).
    c akhir berbeda dari c bila lengannya tidak sampai."""
    X = unit(np.asarray(X, float))
    hint = np.asarray(hint, float)
    u = unit(c - a + .3 * unit(-hint))
    w = c
    F = np.deg2rad(np.linspace(-85, 85, 23))
    for _ in range(7):
        w = pergelangan(c, X, u, r, s, sisi)
        d = w - a
        n = float(np.linalg.norm(d))
        if n > 1.97 * L:
            w = a + d * 1.97 * L / n
            d, n = w - a, 1.97 * L
        e = d / max(n, 1e-6)
        h1 = unit(hint - e * (hint @ e) + 1e-6)
        h2 = np.cross(e, h1)
        k = np.sqrt(max(L * L - n * n / 4, 0))
        el = a + .5 * d + k * (np.cos(F)[:, None] * h1 + np.sin(F)[:, None] * h2)
        uu = (w - el) / L
        biaya = 9 * np.maximum(0, np.abs(uu @ X) - .35) ** 2 + .55 * F ** 2
        b = np.exp(-7 * (biaya - biaya.min()))
        f = float((b * F).sum() / b.sum())
        siku = a + .5 * d + k * (cos(f) * h1 + sin(f) * h2)
        u = unit(.5 * u + .5 * unit(w - siku))
    c2 = w - s * (kerangka(X, u, sisi) @ mundur(r / s))
    return siku, w, unit(w - siku), c2


def lengan_kedua(a, c, X, r, s, sisi, L, hint, jarak):
    """Tangan kedua di gagang yang sama, sedekat mungkin dengan jarak yang diminta sepanjang X."""
    terbaik = None
    for j in np.linspace(jarak, np.sign(jarak) * 1.12 * s, 13):
        siku, w, u, c2 = lengan(a, c + j * unit(X), X, r, s, sisi, L, hint)
        e = float(np.linalg.norm(c2 - c - j * unit(X)))
        if terbaik is None or e < terbaik[0] - 1e-4:
            terbaik = (e, siku, w, u, c + j * unit(X))
        if e < .02 * s:
            break
    return terbaik[1:], terbaik[0]


class _Kosong:
    def add(self, *a, **k):
        pass
    ball = rod = box = add


_K0 = _Kosong()
O_ = V(0, 0, 0)


def lengan_ke(a, c, gambar, L, hint):
    """Lengan dua ruas ke benda kecil di c. gambar(m, c, u) menggambar tangannya dan mengembalikan pergelangan. Hasil (siku, pergelangan, u)."""
    hint = np.asarray(hint, float)
    u = unit(c - a + .2 * unit(-hint))
    for _ in range(6):
        w = c + gambar(_K0, O_, u)
        d = w - a
        n = float(np.linalg.norm(d))
        if n > 1.97 * L:
            w = a + d * 1.97 * L / n
            d, n = w - a, 1.97 * L
        t = hint - d * (hint @ d) / max(n * n, 1e-9)
        siku = a + .5 * d + unit(t + 1e-6) * np.sqrt(max(L * L - n * n / 4, 0))
        u = unit(w - siku)
    return siku, w, u


def alat_kecil(b, s, bahan, sisi, putar_=None):
    """Fungsi gambar(m, c, u) untuk benda kecil b: jenis cubit, sangga, atau sumpit; arahnya dalam koordinat yang sama dengan lengannya."""
    A = (lambda v: np.asarray(v, float)) if putar_ is None else (lambda v: putar_ @ np.asarray(v, float))
    if b["jenis"] == "cubit":
        return lambda m, c, u: cubit(m, c, A(b.get("N", (0, 1, 0))), u, b["r"], s, bahan, sisi)
    if b["jenis"] == "sangga":
        return lambda m, c, u: tatakan(m, c, A(b.get("N", (0, 1, 0))), u, s, bahan, sisi)
    return lambda m, c, u: sumpit(m, c, A(b["D"]), u, s, bahan, sisi, b.get("buka", 0.0), b.get("warna", ((4, 0), (4, 0))))[0]
