"""Kota pasar di kaki gunung Krall: jalan berbatu, rumah kayu, warung dumpling, dan gunung bertakhta benteng yang bisa terbelah dua."""
from functools import lru_cache
from math import cos, pi, sin

import numpy as np
import desa
import desa_kata  # noqa: F401
from benda import *  # noqa: F401,F403
from benda import ATAP_, KACA, LAMPION, PAPAN_, TENDA, Cetakan, kotak, lampion, rumah_kota, tempel
from engine.core import Mesh, V, align, ease, eye3, lerp, normals, roll, rot, roundmesh, tilt, unit, up
from krall import ADONAN, BAMBU_, BESI2, BESI_, KROM_, PLESTER, dumpling
from tokoh import *  # noqa: F401,F403
from tokoh import S, bola, putar

TANAH_, LANGIT_K, PENAMPANG, GUNUNG_ = 273, 274, 275, 276
GN = V(0, 0, -430.0)                                                           # pusat gunung; bidang belahannya x = 0
TG = 172.0                                                                     # tinggi gunung
WR = V(3.7, 0, -3.4)                                                           # warung dumpling, menghadap +z
LJ = 7.0                                                                       # setengah lebar jalan
papan_teks = desa.papan_teks


# ------------------------------------------------------------ gunung
def _gunung_(m):
    r, h = 150.0, TG
    a = np.linspace(0, 2 * pi, 97)
    t = np.concatenate((np.linspace(0, .86, 25), [.885, .90]))
    k = np.random.default_rng(12).random(8)
    x = (1 - t) ** 1.18 * .93 + .07
    g = 1 + (.14 * np.sin(4 * a + 6 * k[0]) + .09 * np.sin(7 * a + 6 * k[1]) + .05 * np.sin(13 * a + 6 * k[2]) + .03 * np.sin(23 * a + 6 * k[3]))[None] * (1 - t[:, None]) ** .55
    teras = 1 + .035 * np.sin(t[:, None] * 34 + 1.5 * np.sin(3 * a)[None])
    q = np.stack((r * x[:, None] * g * teras * np.sin(a), h * t[:, None] + 0 * a - 2, r * x[:, None] * g * teras * np.cos(a)), 2)
    q[0, :, 1] = -34                                                           # kaki gunung tertanam, supaya tidak terangkat saat rebah
    m.add(q, GUNUNG_, 0, normals(q), np.stack((q[..., 0], np.broadcast_to(t[:, None], q.shape[:2]), q[..., 2]), 2))
    R = r * x[-1]
    y = h * t[-1] - 2
    putar(m, V(0, y, 0), [R * .92, R * .5, .01], [0, 1.2, 1.4], GUNUNG_, 1, garis=0, n=33)
    # benteng Krall di puncak
    s = 1.0
    b = lambda c, u, v=27: kotak(m, V(0, y, 0) + s * V(*c), s * V(*u), CAT, v, eye3, .55)
    b((0, 8, 0), (17, 17, 15))
    b((0, 18.5, 0), (20, 4, 18), BESI_)
    for x_ in (-8, -2.7, 2.7, 8):
        b((x_, 22, 8), (3.2, 3.6, 2.4), 27)
        b((x_, 22, -8), (3.2, 3.6, 2.4), 27)
    for d in (-1, 1):
        b((11.5 * d, 7, 5), (6.5, 22, 6.5), 27)
        putar(m, V(11.5 * d, y + 18, 5), [.1, 5.6, .1], [0, .1, 9.5], CAT, 78, garis=.5, n=13)
    b((0, 28, -2), (8, 22, 8), 27)
    putar(m, V(0, y + 39, -2), [.1, 7.0, .1], [0, .1, 12], CAT, 78, garis=.5, n=13)
    m.box(V(0, y + 5, 7.8), V(5, 9, .6), CAT, 21)
    for d in (-1, 1):
        m.box(V(5.2 * d, y + 11, 7.8), V(1.6, 3.2, .6), CAT, 21)


@lru_cache(None)
def gunung_cetak():
    m = Mesh()
    m.eye = V(0, 0, 0)
    _gunung_(m)
    return m.pack()


def panji(m, T, c, s=1.0, R=eye3):
    """Bendera merah besar di puncak benteng."""
    m.rod(c, c + R @ V(0, 17 * s, 0), .45 * s, CAT, COKELAT, 7)
    u = np.linspace(0, 1, 9)
    q = np.array([[V(15 * s * x, (16 - 8 * y - 1.4 * x) * s, 1.5 * s * sin(6 * x - 5 * T) * x) for x in u] for y in (0, .5, 1)])
    q = q @ R.T + c
    n = normals(q, False)
    m.add(q, CAT, 78, n)
    m.add(q[:, ::-1] - .1 * n[:, ::-1], CAT, 78, -n[:, ::-1])


_bag = {}


def _komponen(i, n):
    k = (id(i), n)
    if k not in _bag:
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        t = i.reshape(-1, 3)
        a, b = np.concatenate((t[:, 0], t[:, 1])), np.concatenate((t[:, 1], t[:, 2]))
        _bag[k] = (i, connected_components(coo_matrix((np.ones(len(a)), (a, b)), (n, n)), directed=False)[1][t[:, 0]])
    return _bag[k][1]


@lru_cache(None)
def belahan_diam(tanda):
    """Satu sisi gunung (x*tanda >= 0) dengan penampangnya, dalam koordinat gunung; dihitung sekali."""
    v, i = gunung_cetak()
    v = np.array(v, "f4")
    i = i[: len(i) // 3 * 3]
    kel = _komponen(i, len(v))
    # garis potong tidak lurus sempurna: sedikit bergerigi seperti batu
    d = v[:, 0]
    t3 = i.reshape(-1, 3)

    def campur(a, b):
        u = (d[a] / (d[a] - d[b]))[:, None].astype("f4")
        w = v[a] + u * (v[b] - v[a])
        w[:, 9:] = v[a, 9:]
        return w
    ada = (tanda * d >= 0)[t3]
    nk = ada.sum(1)
    V_, I_, G_, K_, N = [v], [t3[nk == 3]], [], [], len(v)
    for jml in (1, 2):
        x = nk == jml
        t = t3[x]
        p = np.argmax(ada[x] if jml == 1 else ~ada[x], 1)
        a, b, e = (t[np.arange(len(t)), (p + q) % 3] for q in range(3))
        P1, P2 = campur(a, b), campur(a, e)
        L = len(t)
        i1, i2 = N + np.arange(L), N + L + np.arange(L)
        V_ += [P1, P2]
        N += 2 * L
        I_ += [np.stack((a, i1, i2), 1)] if jml == 1 else [np.stack((b, e, i2), 1), np.stack((b, i2, i1), 1)]
        isi = v[a, 9] != 3
        G_.append(np.stack((P1[isi, :3], P2[isi, :3]), 1))
        K_.append(kel[x][isi])
    w, idx = np.concatenate(V_), np.concatenate(I_)
    pk = np.unique(idx)
    peta = np.zeros(len(w), "i4")
    peta[pk] = np.arange(len(pk))
    w, idx = w[pk], peta[idx]
    g, k = np.concatenate(G_), np.concatenate(K_)
    _, k = np.unique(k, return_inverse=True)
    jml = np.bincount(k)
    pusat = np.stack([np.bincount(k, g[:, :, q].mean(1)) / jml for q in range(3)], 1)[k]
    q = np.stack((pusat, g[:, 0], g[:, 1]), 1).reshape(-1, 3)
    u = np.zeros((len(q), 11), "f4")
    u[:, :3], u[:, 6:9] = q, q
    u[:, 3] = -tanda
    u[:, 9], u[:, 10] = PENAMPANG, 0
    t = np.arange(len(q), dtype="i4").reshape(-1, 3)
    return np.concatenate((w, u)), np.concatenate((idx.ravel(), (np.concatenate((t, t[:, ::-1])) + len(w)).ravel())).astype("i4"), len(w)


def buka_gunung(T, t0):
    """(celah, sudut, turun) tiap detik: retak dulu, tertahan, lalu belahannya rebah pelan dan berat, mengendap dengan sedikit pantulan."""
    x = T - t0
    if x <= 0:
        return 0.0, 0.0, 0.0
    c = .8 * ease(0, .12, x)                                                  # retakan pertama
    u = ease(.35, 5.2, x) ** 1.25
    u2 = min(1.0, max(0.0, (x - .42) / 3.6))
    s = u2 * u2 * (3 - 2 * u2)
    s = s + .018 * np.exp(-max(0, x - 4.0) * 2.2) * sin(9 * max(0, x - 4.0)) * (x > 4.0)
    return c + 9.0 * s, .205 * s, 7.0 * s


def gunung(m, T, u=None, pijar=0.0):
    """u = None: utuh. Selain itu (celah, sudut, turun)."""
    if u is None or u[0] <= 0:
        v, i = gunung_cetak()
        v = np.array(v, "f4")
        v[:, :3] += GN
        m.v.append(v)
        m.i.append(i + m.count)
        m.count += len(v)
        panji(m, T, GN + V(0, TG * .9 + 47, -2))
        return
    celah, a, turun = u
    for d in (-1, 1):
        v, i, n0 = belahan_diam(d)
        v = np.array(v, "f4")
        R = roll(-d * a)
        poros = V(d * 16.0, 0, 0)
        v[:, :3] = (v[:, :3] - poros) @ R.T + poros + GN + V(d * celah, -turun, 0)
        v[:, 3:6] = v[:, 3:6] @ R.T
        v[n0:, 10] = pijar
        m.v.append(v)
        m.i.append(i + m.count)
        m.count += len(v)
        if d > 0:
            panji(m, T, R @ (V(0, TG * .9 + 47, -2) - poros) + poros + GN + V(d * celah, -turun, 0), 1.0, R)


def langit_(m, v=0):
    q = roundmesh(49, 25)
    m.add(m.eye + 900 * q, LANGIT_K, v, -q, q)


# ------------------------------------------------------------ warung dan isinya
def kukusan(m, c, n=3, r=.52, tutup=True, isi=True, R=eye3):
    """Tumpukan kukusan bambu; yang teratas terbuka berisi dumpling bila tutup=False."""
    for j in range(n):
        y = .30 * j
        putar(m, c + R @ V(0, y, 0), [.02, r * .98, r, r, r * .98, r * .90, r * .88, .02], [0, 0, .02, .24, .26, .26, .16, .16], CAT, BAMBU_, R, garis=.022, n=27)
        putar(m, c + R @ V(0, y, 0), [r, r * 1.025, r * 1.025, r], [.09, .10, .15, .16], CAT, COKELAT, R, garis=0, n=27)
    y = .30 * n
    if tutup:
        putar(m, c + R @ V(0, y - .02, 0), [r * 1.0, r * 1.02, r * .86, r * .4, .02], [0, .05, .15, .22, .24], CAT, BAMBU_, R, garis=.022, n=27)
        bola(m, c + R @ V(0, y + .24, 0), V(.09, .07, .09), CAT, R, .016, COKELAT, 11, 8)
    elif isi:
        for a in np.arange(4) * pi / 2 + .5:
            dumpling(m, c + R @ V(.24 * sin(a), y + .00, .24 * cos(a)), R, .19, .010)


def warung(m, o=WR, nama="DUMPLINGS"):
    P = lambda x, y, z: o + V(x, y, z)
    kotak(m, P(0, .82, 0), (4.6, 1.64, 1.5), PAPAN_, COKELAT, eye3, .04)
    kotak(m, P(0, 1.70, .06), (4.9, .14, 1.86), CAT, 64, eye3, .03)
    for x in (-1.55, 0, 1.55):                                                  # panel depan berwarna
        kotak(m, P(x, .84, .77), (1.30, 1.12, .06), CAT, (TOSCA, MERAH, TOSCA)[int(x > -1) + int(x > 1)], eye3, .024)
    for x in (-2.3, 2.3):
        for z in (-.70, .74):
            m.rod(P(x, 0, z), P(x, 4.35 if z < 0 else 3.95, z), .075, CAT, 64, 9)
            m.rod(P(x, 0, z), P(x, 4.36 if z < 0 else 3.96, z), .105, 3, 0, 9)
    # atap tenda bergaris dengan rumbai
    y0, y1, z0, z1 = 4.50, 3.78, -1.0, 1.55
    q = np.array([[P(x, lerp(y0, y1, u) - .10 * sin(pi * u), lerp(z0, z1, u)) for x in np.linspace(-2.75, 2.75, 3)] for u in np.linspace(0, 1, 5)])
    uv = np.array([[V(x * 1.0, 0, 0) for x in np.linspace(-2.75, 2.75, 3)] for u in range(5)])
    n = normals(q, False)
    if n[2, 1, 1] < 0:
        q, n, uv = q[:, ::-1], -n[:, ::-1], uv[:, ::-1]
    m.add(q, TENDA, MERAH, n, uv, False)
    m.add(q[:, ::-1] - .05 * n[:, ::-1], TENDA, MERAH, -n[:, ::-1], uv[:, ::-1], False)
    m.add(q[:, ::-1] * 1 - .06 * n[:, ::-1] + .05 * unit(q[:, ::-1] - q.mean((0, 1))), 3, n=-n[:, ::-1])
    for j in range(11):
        x = -2.5 + .5 * j
        bola(m, P(x, y1 - .10, z1 + .02), V(.25, .20, .035), CAT, eye3, .028, MERAH if j % 2 == 0 else KERTAS, 13, 8)
    for x in (-2.75, 2.75):
        m.rod(P(x, y0, z0), P(x, y1, z1), .05, CAT, 64, 7)
    papan_teks(m, P(0, 4.92, .55), .72, nama, tilt(-.05))
    for x in (-1.9, 1.9):
        m.rod(P(x, 4.35, .55), P(x, 4.6, .55), .05, CAT, 64, 7)
    for x in (-2.05, 2.05):
        lampion(m, P(x, 3.18, 1.30), .27, 0)
        m.rod(P(x, 3.45, 1.30), P(x, 3.85, 1.30), .015, 3, 0, 5)
    kukusan(m, P(-1.45, 1.77, -.10), 3)
    kukusan(m, P(-.30, 1.77, -.20), 2, tutup=False)
    kukusan(m, P(1.55, 1.77, -.05), 4)
    for j, v in enumerate((MERAH, KUNING, ARANG)):                              # botol saus
        putar(m, P(.42 + .26 * j, 1.77, .42), [.02, .09, .095, .05, .035, .035, .02], [0, 0, .24, .32, .34, .42, .43], CAT, v, garis=.014, n=13)


def meja(m, o, R=eye3, s=1.0):
    """Meja kayu tinggi berkaki satu tempat Zems makan."""
    P = lambda x, y, z: o + s * (R @ V(x, y, z))
    putar(m, P(0, 0, 0), s * np.array([.02, .42, .44, .10, .09, .10, .02]), s * np.array([0, 0, .08, .14, .8, 1.50, 1.50]), CAT, 64, R, garis=.028, n=19)
    putar(m, P(0, 1.50, 0), s * np.array([.02, .80, .84, .84, .80, .02]), s * np.array([0, 0, .03, .11, .14, .14]), CAT, COKELAT, R, garis=.03, n=33)


def piring_(m, c, r=.36, R=eye3):
    putar(m, c, [.02, r * .55, r * .98, r, r * .95, r * .5, .02], [0, .0, .07, .09, .09, .035, .03], CAT, KERTAS, R, garis=.018, n=27)
    putar(m, c, [r * .78, r * .84], [.066, .078], CAT, BIRU, R, garis=0, n=27)


def tong(m, o, s=1.0, v=COKELAT):
    putar(m, o, s * np.array([.02, .52, .60, .62, .60, .52, .02]), s * np.array([0, 0, .30, .60, .90, 1.2, 1.2]), CAT, v, garis=.035, n=21)
    for y in (.22, .92):
        putar(m, o, s * np.array([.56, .625, .625, .56]), s * np.array([y - .04, y - .03, y + .06, y + .07]), CAT, BESI_, garis=0, n=21)


def peti(m, o, yaw=0.0, s=1.0):
    kotak(m, o + V(0, .45 * s, 0), s * V(.95, .9, .95), PAPAN_, 64, rot(yaw), .03)
    for d in (-1, 1):
        kotak(m, o + V(0, .45 * s, 0) + rot(yaw) @ (s * V(0, .36 * d, 0)), s * V(1.0, .12, 1.0), CAT, COKELAT, rot(yaw), .018)


def pot(m, o, v=MERAHMUDA, benih=0):
    putar(m, o, [.02, .24, .34, .37, .30, .02], [0, 0, .42, .48, .48, .44], CAT, GENTENG, garis=.022, n=17)
    q = np.random.default_rng(benih).random((3, 9))
    for j in range(9):
        a = 6.28 * q[0, j]
        c = o + V(.24 * q[1, j] * sin(a) * 1.4, .55 + .34 * q[2, j], .24 * q[1, j] * cos(a) * 1.4)
        bola(m, c, .12, CAT, eye3, .016, HIJAU if j % 3 == 0 else v, 9, 7)


def tali_lampion(m, z, y=7.4, n=7):
    a, b = V(-LJ - .5, y, z), V(LJ + .5, y, z)
    t = np.linspace(0, 1, 15)
    q = np.array([lerp(a, b, u) - V(0, 1.1 * 4 * u * (1 - u), 0) for u in t])
    for x, w in zip(q, q[1:]):
        m.rod(x, w, .025, 3, 0, 5)
    for j in range(n):
        u = (j + .5) / n
        c = lerp(a, b, u) - V(0, 1.1 * 4 * u * (1 - u) + .42, 0)
        lampion(m, c, .27, 0, False)


def kisi(m, x, z, f, k, v=0):
    X, Z = np.meshgrid(x, z)
    Y = f(X, Z)
    p = np.stack((X, Y, Z), 2)
    n = normals(p, False)
    if n[:, :, 1].mean() < 0:
        p, n = p[:, ::-1], normals(p[:, ::-1], False)
    m.add(p, k, v, n, p)


def bukit(x, z):
    """Dataran landai di antara kota dan gunung, bukit rendah di kiri kanan."""
    j = S(30, 130, np.abs(x)) * S(-70, -150, z) + S(60, 140, np.abs(x)) * S(-20, -60, z) + S(90, 160, z)
    return j * (5 + 9 * (np.sin(x * .021 + 1) * np.sin(z * .017 + 2) + .6)) * (1 - S(-330, -400, z))


def cemara(m, o, h, benih=0):
    m.rod(o, o + V(0, .25 * h, 0), .05 * h, CAT, COKELAT, 7)
    for j, (y, r) in enumerate(((.16, .27), (.38, .22), (.60, .15))):
        putar(m, o + V(0, y * h, 0), h * np.array([.01, r, r * .96, .01]), h * np.array([.03, 0, .02, .42]), CAT, ZAMRUD if (j + benih) % 2 else HIJAU, rot(benih), garis=.012 * h, n=11)


def dunia(m):
    s = lambda *b: np.unique(np.concatenate([np.arange(a, c, d) for a, c, d in b]))
    kisi(m, s((-620, -120, 25), (-120, 120, 6), (120, 621, 25)), s((-700, -300, 25), (-300, -60, 8), (-60, 80, 5), (80, 401, 20)), bukit, TANAH_)
    for j, z in enumerate((-25.5, -16.4, -7.2, 2.4, 11.6, 21, 30.4, 40, 50, 60, 70)):
        for d in (-1, 1):
            k = 2 * j + (d > 0)
            q = np.random.default_rng(40 + k).random(4)
            rumah_kota(m, V(d * (LJ + 4.6), 0, z + .5 * d), -d * pi / 2, 7.4 + .6 * q[0], 7.6, 5.6 + 2.0 * q[1], (1, 4, 0, 5, 2, 7, 1, 3, 4, 6)[k % 10], (2, 1, 3, 2, 4)[k % 5], k)
    for z in (7, 19, 33):
        tali_lampion(m, z)
    warung(m)
    for o, s_ in ((V(-6.1, 0, -3.0), 1.0), (V(-5.6, 0, -4.4), .9), (V(6.2, 0, 6.6), 1.0), (V(-6.2, 0, 13.6), 1.0), (V(6.3, 0, -14.6), 1.0)):
        tong(m, o, s_)
    for o, a, s_ in ((V(-6.0, 0, 7.4), .2, 1.0), (V(-5.9, .9, 7.5), .5, .8), (V(-5.0, 0, 8.4), -.3, .85), (V(6.1, 0, -9.0), .3, 1.0), (V(6.1, 0, 15.8), .1, 1.1)):
        peti(m, o, a, s_)
    for j, o in enumerate((V(-6.4, 0, 1.0), V(-6.4, 0, 2.6), V(6.5, 0, 1.6), V(6.5, 0, 3.2), V(-6.4, 0, -10.5), V(6.5, 0, -19.5), V(-6.4, 0, 17.0), V(6.5, 0, 11.4))):
        pot(m, o, (MERAHMUDA, KUNING, MERAH, KERTAS)[j % 4], j)
    q = np.random.default_rng(3).random((4, 90))                                # pohon cemara di dataran
    for j in range(90):
        x, z = (24 + 150 * q[0, j]) * (1 if q[1, j] > .5 else -1), -48 - 250 * q[2, j]
        x *= 1 + .003 * abs(z)
        cemara(m, V(x, float(bukit(np.array(x), np.array(z))) - .3, z), 8 + 8 * q[3, j], j)
    for j, (x, z, r, h) in enumerate(((-330, -430, 120, 88), (330, -450, 130, 96), (-210, -560, 110, 112), (225, -570, 110, 104), (-480, -300, 110, 70), (490, -320, 120, 76))):
        a = np.linspace(0, 2 * pi, 49)
        t = np.linspace(0, 1, 13)
        g = 1 + (.14 * np.sin(5 * a + j) + .08 * np.sin(9 * a + 2 * j))[None] * (1 - t[:, None])
        w = np.stack((r * (1 - t[:, None]) ** 1.2 * g * np.sin(a), h * t[:, None] + 0 * a - 2, r * (1 - t[:, None]) ** 1.2 * g * np.cos(a)), 2)
        m.add(w + V(x, 0, z), GUNUNG_, 2, normals(w), np.stack((w[..., 0], np.broadcast_to(t[:, None], w.shape[:2]), w[..., 2]), 2))


__all__ = [n for n in dir() if not n.startswith("__")]
