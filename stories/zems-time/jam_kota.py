"""Alun-alun menara jam saat senja: jam lantai raksasa, menara jam, rumah kota, air mancur, dan kaki langit hangat."""
from functools import lru_cache
from math import cos, pi, sin

import numpy as np
import desa
import engine.renderer as ER
import desa_kata  # noqa: F401
from benda import *  # noqa: F401,F403
from benda import ATAP_, KACA, PAPAN_, Cetakan, kotak, lampion, rumah_kota, tempel
from engine.core import Mesh, V, align, ease, eye3, lerp, normals, roll, rot, roundmesh, tilt, unit, up
from krall import BESI2, BESI_, KROM_
from pasar import cemara, peti, pot, tong
from tokoh import *  # noqa: F401,F403
from tokoh import S, bola, putar

# Wajah diterangi rata: bayangan setengah muka bawaan mesin terlalu gelap. Berkas mesinnya sendiri tidak diubah.
if not hasattr(ER, "_code_asli"):
    ER._code_asli = ER._code

    def _code(path):
        s = ER._code_asli(path)
        if path == "model.frag":
            for a, b in (("vec3 shadowTint=mix(vec3(.368,.364,.562)", "vec3 shadowTint=mix(vec3(.84,.74,.80)"), ("mix(vec3(1.),vec3(.698,.682,.831),band)", "mix(vec3(1.),vec3(.88,.82,.90),band)"),
                         ("shadow(shade,solar*vec4(P,1.),.00041,.00063)", "shadow(shade,solar*vec4(P+n*.045,1.),.00060,.00095)")):
                assert a in s
                s = s.replace(a, b)
        return s
    ER._code = _code

LANGIT_J, TANAH_J, JAM_, KUNING_ = 284, 285, 286, 287
EMAS_, KROM2 = 171, KROM_
GUNUNG_ = 276
ZAMRUD_, ZAMRUD2, KULIT_TOCK, PERAK_R, KUNINGAN, ANGGUR2, BATA_M, BATU_K = range(90, 98)
MN = V(0, 0, -25.0)                                                            # kaki menara
RJ = 5.4                                                                       # jari-jari muka jam
PJ = MN + V(0, 21.0, 5.45)                                                     # pusat muka jam, menghadap +z
LJ = 11.0
AM = V(8.2, 0, -8.6)                                                           # air mancur


def langit_(m, pusar=0.0):
    q = roundmesh(61, 31)
    m.add(m.eye + 780 * q, LANGIT_J, float(pusar), -q, q)


def jarum_menara(m, a_menit, a_jam, patah=0.0, getar=0.0):
    """Dua jarum jam menara; sudut 0 = angka 12, searah jarum jam. patah 0..1 = jarum panjang terkulai."""
    for a, L, w, z in ((a_jam, 2.9, .30, .30), (a_menit + getar, 4.55, .22, .52)):
        R = roll(-a)                                                           # dilihat dari depan, searah jarum jam
        c = PJ + V(0, 0, z)
        m.box(c + R @ V(0, .5 * L - .5, 0), (w, L, .16), HITAM, 0, R)
        putar(m, c + R @ V(0, L - .55, 0), [.02, 2.6 * w, .02], [-.5, 0, 1.0], HITAM, 0, R, .22, 0, 9)
        m.box(c + R @ V(0, .42 * L, .09), (.40 * w, .62 * L, .06), EMAS_, 0, R)
    bola(m, PJ + V(0, 0, .56), V(.50, .50, .22), EMAS_, eye3, .05, 0, 19, 9)


def muka_jam(m, retak=0.0, terang=0):
    """Cakram muka jam menara; retak 0..1."""
    a = np.linspace(0, 2 * pi, 65)[None]
    r = np.linspace(0, 1, 9)[:, None]
    q = np.stack((r * np.sin(a), r * np.cos(a), 0 * r * a), 2)
    p = PJ + q * RJ + V(0, 0, .12)
    n = np.broadcast_to(V(0, 0, 1), p.shape)
    w = normals(p, False)
    if w[4, 10, 2] < 0:
        p, q = p[:, ::-1], q[:, ::-1]
    m.add(p, JAM_, terang + .499 * min(1, max(0, retak)), n, q, False)


def roda_gigi(m, r=1.0, tebal=.22, gigi=12, v=KUNINGAN, k=CAT):
    """Roda gigi di bidang xy berpusat di titik nol."""
    for z in (-1, 1):
        putar(m, V(0, 0, 0), [.34 * r, .80 * r, .86 * r, .86 * r], [0, 0, .01, .01], k, v, tilt(pi / 2 * z) @ eye3, 1, 0, 25) if 0 else None
    R = tilt(pi / 2)
    putar(m, V(0, 0, -tebal / 2), [.30 * r, .84 * r, .84 * r, .30 * r, .30 * r], [0, 0, tebal, tebal, 0], k, v, R, 1, .035 * r, 29)
    for j in range(gigi):
        Q = roll(2 * pi * j / gigi)
        kotak(m, Q @ V(0, .94 * r, 0), (.26 * r, .26 * r, tebal), k, v, Q, .03 * r)
    for j in range(4):
        Q = roll(pi / 2 * j + .4)
        m.box(Q @ V(0, .55 * r, tebal * .52), (.12 * r, .44 * r, .03), k, 93 if v != 93 else 94, Q)


@lru_cache(None)
def gigi_cetak(v=KUNINGAN):
    return Cetakan(lambda g: roda_gigi(g, 1.0, .24, 12, v, EMAS_ if v == KUNINGAN else CAT))


def menara_jam(m):
    o = MN
    P = lambda x, y, z: o + V(x, y, z)
    w = 11.0
    kotak(m, P(0, 1.2, 0), (w + 2.2, 2.4, w + 2.2), CAT, BATU_K, eye3, .08)
    kotak(m, P(0, 2.55, 0), (w + 2.8, .5, w + 2.8), CAT, KUNINGAN, eye3, .06)
    kotak(m, P(0, 15.0, 0), (w - .6, 27.0, w - .6), PAPAN_, BATA_M, eye3, .08)
    for x in (-1, 1):
        for z in (-1, 1):
            kotak(m, P(x * (w / 2 - .3), 15.0, z * (w / 2 - .3)), (1.5, 26.6, 1.5), CAT, BATU_K, eye3, .07)
            for y in range(4, 27, 3):
                kotak(m, P(x * (w / 2 - .25), y, z * (w / 2 - .25)), (1.72, .9, 1.72), CAT, 55, eye3, .05)
    for y in (13.9, 28.3):
        kotak(m, P(0, y, 0), (w + 1.8, .75, w + 1.8), CAT, BATU_K, eye3, .07)
        kotak(m, P(0, y + .55, 0), (w + 2.5, .4, w + 2.5), CAT, KUNINGAN, eye3, .06)
    for x in np.linspace(-5.2, 5.2, 9):                                        # birai tempat raja berdiri
        m.rod(P(x, 14.6, 6.45), P(x, 15.5, 6.45), .09, CAT, BATU_K, 8)
    kotak(m, P(0, 15.55, 6.45), (11.6, .2, .34), CAT, KUNINGAN, eye3, .04)
    R = tilt(pi / 2)                                                           # bingkai jam
    putar(m, PJ + V(0, 0, -.5), [RJ + .95, RJ + 1.0, RJ + .75, RJ + .10, RJ + .02], [0, .55, .95, .95, .55], EMAS_, 0, R, 1, .09, 61)
    for j in range(12):
        a = 2 * pi * j / 12
        bola(m, PJ + V((RJ + .55) * sin(a), (RJ + .55) * cos(a), .42), V(.26, .26, .2), CAT, eye3, .04, ZAMRUD_, 11, 7)
    q = np.array([[-5.9, 0], [5.9, 0]])                                         # atap limas zamrud
    for j in range(4):
        A = rot(pi / 2 * j)
        t = np.linspace(0, 1, 9)
        b = 6.9 * (1 - t) ** 1.25 + .10
        y = 28.9 + 13.5 * t
        p = np.array([[o + A @ V(s * b_, y_, b_) for s in np.linspace(-1, 1, 5)] for b_, y_ in zip(b, y)])
        n = normals(p, False)
        if n[2, 2] @ (A @ V(0, .3, 1)) < 0:
            p, n = p[:, ::-1], -n[:, ::-1]
        m.add(p, ATAP_, ZAMRUD_, n)
        m.add(p + .07 * n, 3, n=n)
        kotak(m, o + A @ V(0, 31.4, 5.1), (2.0, 2.6, 1.4), PAPAN_, BATU_K, A, .05)
        m.box(o + A @ V(0, 31.3, 5.84), (1.1, 1.7, .1), KACA, 1, A)
        kotak(m, o + A @ V(0, 32.95, 5.1), (2.5, .35, 1.9), CAT, KUNINGAN, A, .04)
    bola(m, P(0, 42.9, 0), .62, EMAS_, eye3, .06, 0, 17, 11)
    m.rod(P(0, 43, 0), P(0, 46, 0), .09, EMAS_, 0, 8)
    for j in range(3):
        bola(m, P(0, 44 + .7 * j, 0), .26 - .05 * j, EMAS_, eye3, .04, 0, 11, 8)
    kotak(m, P(0, 4.0, 5.3), (4.2, 5.6, .8), CAT, BATU_K, eye3, .06)             # pintu
    kotak(m, P(0, 3.7, 5.72), (2.9, 4.6, .2), PAPAN_, 8, eye3, .04)
    for y in (2.4, 4.9):
        m.box(P(0, y, 5.86), (2.9, .3, .1), CAT, KUNINGAN)
    for x in (-3.4, 3.4):
        m.box(P(x, 9.2, 5.28), (1.3, 2.6, .2), KACA, 1)
        kotak(m, P(x, 7.75, 5.4), (1.9, .3, .6), CAT, BATU_K, eye3, .04)
    taruh_gigi(m, [(P(-4.1, 10.9, 5.45), 1.5, .2), (P(-2.05, 9.35, 5.45), 1.1, .5), (P(4.2, 11.0, 5.45), 1.35, .1), (P(2.4, 9.5, 5.45), .95, .35)])


def taruh_gigi(m, isi, v=KUNINGAN):
    tabur(m, gigi_cetak(v), np.array([p for p, _, _ in isi]), np.array([roll(a) for _, _, a in isi]), np.array([s for _, s, _ in isi]))


def tabur(m, cet, p, R, s):
    """Banyak salinan satu cetakan dengan putaran bebas. p (N,3), R (N,3,3), s (N,) atau (N,3)."""
    N, K = len(p), len(cet.v)
    if N == 0:
        return
    s = np.asarray(s, float)
    s = np.broadcast_to(s[:, None] if s.ndim == 1 else s, (N, 3))
    a = np.repeat(np.asarray(cet.v)[None], N, 0).astype("f4")
    a[:, :, :3] = np.einsum("nij,nkj->nki", R, a[:, :, :3] * s[:, None]) + p[:, None]
    a[:, :, 3:6] = np.einsum("nij,nkj->nki", R, a[:, :, 3:6])
    m.v.append(a.reshape(-1, 11))
    m.i.append((np.arange(N, dtype="i4")[:, None] * K + np.asarray(cet.i) + m.count).ravel())
    m.count += N * K


def putaran(w):
    """Vektor putaran (N,3) -> matriks (N,3,3)."""
    t = np.linalg.norm(w, axis=1, keepdims=True)
    k = w / np.maximum(t, 1e-9)
    K = np.zeros((len(w), 3, 3))
    K[:, 0, 1], K[:, 0, 2], K[:, 1, 0], K[:, 1, 2], K[:, 2, 0], K[:, 2, 1] = -k[:, 2], k[:, 1], k[:, 2], -k[:, 0], -k[:, 1], k[:, 0]
    s, c = np.sin(t)[:, :, None], (1 - np.cos(t))[:, :, None]
    return np.eye(3) + s * K + c * (K @ K)


def kisi(m, x, z, f, k, v=0):
    X, Z = np.meshgrid(x, z)
    p = np.stack((X, f(X, Z), Z), 2)
    n = normals(p, False)
    if n[:, :, 1].mean() < 0:
        p, n = p[:, ::-1], normals(p[:, ::-1], False)
    m.add(p, k, v, n, p)


def bukit(x, z):
    j = S(34, 130, np.abs(x)) + S(-60, -170, z) + S(80, 170, z)
    return j * (4 + 9 * (np.sin(x * .023 + 1) * np.sin(z * .019 + 2) + .7))


def air_mancur(m, o):
    putar(m, o, [2.7, 2.85, 2.85, 2.55, 2.40, 2.40], [0, .1, .95, 1.05, .98, .55], CAT, BATU_K, garis=.05, n=25)
    putar(m, o, [2.42, 1.2, .01], [.72, .74, .75], 133, 0, garis=0, n=25)
    putar(m, o, [.48, .38, .32, 1.05, 1.15, .95, .02], [.5, .7, 1.9, 2.25, 2.42, 2.36, 2.2], CAT, BATU_K, garis=.045, n=17)
    putar(m, o, [.24, .20, .46, .05], [2.2, 2.9, 3.1, 3.35], EMAS_, 0, garis=.03, n=13)


def air_pancur(m, o, T, kuat=1.0):
    """Air yang mengalir dari kolam atas; kuat > 1 = tersentak."""
    for j in range(8):
        a = 2 * pi * j / 8
        r0, r1 = 1.05, 1.05 + .85 * kuat
        q = [o + V((lerp(r0, r1, u)) * sin(a), 2.35 + .5 * kuat * 4 * u * (1 - u) * .35 - 1.6 * u * u, lerp(r0, r1, u) * cos(a)) for u in np.linspace(0, 1, 7)]
        for i, (x, y) in enumerate(zip(q, q[1:])):
            m.rod(x, y, .060 + .018 * sin(16 * T - 2.2 * i + j), 133, 0, 6)
            m.rod(x, y, .085 + .018 * sin(16 * T - 2.2 * i + j), 3, 0, 6)


def tiang(m, o, d=1):
    m.rod(o, o + V(0, 4.4, 0), .085, CAT, 91, 9)
    m.rod(o, o + V(0, 4.4, 0), .115, 3, 0, 9)
    putar(m, o, [.3, .3, .12], [0, .35, .5], CAT, 91, garis=.03, n=13)
    lampion(m, o + V(0, 4.9, 0), .42)


def umbul(m, a, b, n=11, benih=0):
    """Tali berbendera segitiga."""
    t = np.linspace(0, 1, 15)
    g = lambda u: lerp(a, b, u) - V(0, 1.6 * 4 * u * (1 - u), 0)
    for x, y in zip(t, t[1:]):
        m.rod(g(x), g(y), .03, 3, 0, 5)
    ax = unit((b - a) * V(1, 0, 1))
    for j in range(n):
        c = g((j + .5) / n)
        p = np.array([[c - .34 * ax, c + .34 * ax], [c - V(0, .8, 0)] * 2])
        nn = np.broadcast_to(np.cross(ax, V(0, -1, 0)), p.shape)
        m.add(p, CAT, (ZAMRUD_, KUNING, ANGGUR2)[(j + benih) % 3], nn)
        m.add(p[:, ::-1], CAT, (ZAMRUD_, KUNING, ANGGUR2)[(j + benih) % 3], -nn)


def dunia(m):
    s = lambda *b: np.unique(np.concatenate([np.arange(a, c, d) for a, c, d in b]))
    kisi(m, s((-640, -120, 26), (-120, 120, 8), (120, 641, 26)), s((-700, -300, 25), (-300, -60, 10), (-60, 80, 8), (80, 401, 20)), bukit, TANAH_J)
    menara_jam(m)
    rm = [(-1, -36), (1, -36.5), (-1, -25.5), (1, -26), (-1, -14.5), (1, -15), (-1, -4), (1, -4.4), (-1, 6.6), (1, 6.4), (-1, 17.4), (1, 17), (-1, 28), (1, 28.4), (-1, 39), (1, 39)]
    for k, (d, z) in enumerate(rm):
        q = np.random.default_rng(310 + k).random(4)
        rumah_kota(m, V(d * (LJ + 5.0), 0, z), -d * pi / 2, 7.6 + .8 * q[0], 8.0, 5.6 + 3.0 * q[1], (4, 6, 3, 0, 5, 1, 2, 4, 7, 3)[k % 10], (3, 2, 4, 1, 0)[k % 5], k)
    for d in (-1, 1):                                                          # rumah di kiri kanan menara
        rumah_kota(m, V(d * 12.6, 0, -34.0), 0, 8.2, 8.0, 7.5, (6, 3)[d > 0], (2, 4)[d > 0], 60 + d)
    for z, d in ((-12.6, -1), (-12.6, 1), (6.4, -1), (6.4, 1), (17.4, -1), (17.4, 1)):
        tiang(m, V(d * (LJ - .6), 0, z), d)
    for j, (a, b) in enumerate(((V(-5.5, 13.2, -19.3), V(5.5, 13.2, -19.3)), (V(-11.2, 9.2, 12), V(11.2, 8.8, 9)), (V(-11.2, 9.4, 24), V(11.2, 9.2, 27)))):
        umbul(m, a, b, 13, j)
    air_mancur(m, AM)
    for o, sz in ((V(-9.4, 0, -9.4), 1.0), (V(9.6, 0, 3.6), .9), (V(-9.8, 0, 9.4), 1.1)):
        tong(m, o, sz)
    peti(m, V(-9.7, 0, -7.8), .4, 1.1)
    for j, o in enumerate((V(-9.6, 0, 1.0), V(-9.6, 0, 2.3), V(9.7, 0, 10.2), V(-6.8, 0, -18.2), V(6.8, 0, -18.2))):
        pot(m, o, (TOSCA, JINGGA, 95, 90, 90)[j], j)
    for o, h in ((V(-8.6, 0, -21.0), 6.4), (V(8.6, 0, -21.0), 6.8), (V(-10.0, 0, 23), 6.0), (V(10, 0, 22.4), 5.6)):
        cemara(m, o, h, int(h * 7))
    for j, (x, z, r, h) in enumerate(((-210, -330, 150, 84), (225, -340, 150, 92), (-70, -470, 130, 70), (85, -480, 130, 64), (-380, -360, 150, 80), (400, -370, 160, 84), (-300, 250, 150, 70), (300, 260, 150, 76))):
        a = np.linspace(0, 2 * pi, 49)
        t = np.linspace(0, 1, 13)
        g = 1 + (.16 * np.sin(5 * a + j) + .10 * np.sin(9 * a + 2 * j) + .06 * np.sin(17 * a + j))[None] * (1 - t[:, None])
        w = np.stack((r * (1 - t[:, None]) ** 1.15 * g * np.sin(a), h * t[:, None] + 0 * a - 2, r * (1 - t[:, None]) ** 1.15 * g * np.cos(a)), 2)
        m.add(w + V(x, 0, z), GUNUNG_, 2, normals(w), np.stack((w[..., 0], np.broadcast_to(.58 * t[:, None], w.shape[:2]), w[..., 2]), 2))


@lru_cache(None)
def puing(j):
    """Bongkah batu, bata, dan keping muka jam untuk serpihan."""
    q = np.random.default_rng(160 + j).random((4, 7))

    def g(m):
        if j == 3:                                                             # keping muka jam
            a = np.array([0, 1.9, 3.4, 5.0, 2 * pi])
            p = np.array([[V(.9 * (.6 + .6 * q[0, i % 4]) * sin(x) * s_, .9 * (.6 + .6 * q[0, i % 4]) * cos(x) * s_, 0) for i, x in enumerate(a)] for s_ in (0, 1)])
            for z in (-1, 1):
                n = np.broadcast_to(V(0, 0, z), p.shape)
                w = p + V(0, 0, .07 * z)
                m.add(w if normals(w, False)[0, 1, 2] * z > 0 else w[:, ::-1], JAM_, 0, n, p * .25 + V(.1, .2, 0), False)
            t = np.linspace(0, 1, 5)
            for x, y in zip(p[1], p[1][1:]):
                m.rod(x, y, .09, HITAM, 0, 6)
            return
        a = np.linspace(0, 2 * pi, 7)
        r, y = np.array([.02, .62, .95, .70, .02]), np.array([-.62, -.55, .0, .50, .58])
        p = np.stack([np.stack((R * (1 + .5 * (np.r_[q[i % 4, :6], q[i % 4, 0]] - .5)) * np.sin(a), Y + .16 * (np.r_[q[(i + 1) % 4, :6], q[(i + 1) % 4, 0]] - .5) * (0 < i < 4), R * (1 + .5 * (np.r_[q[(i + 2) % 4, :6], q[(i + 2) % 4, 0]] - .5)) * np.cos(a)), 1) for i, (R, Y) in enumerate(zip(r, y))])
        n = normals(p)
        m.add(p, CAT, (BATA_M, BATU_K, 55)[j], n, p)
        m.add(p * 1.09, 3, n=n)
    return Cetakan(g)


def hambur(m, t, c, benih=0, n=26, v=8.0, arah=V(0, 0, 0), besar=.5, g=15.0, lantai=.12, sebar=1.0, jenis=(0, 1, 2), hilang=99.0, gigi=0):
    """Puing terlempar dari titik c; fungsi waktu murni sehingga bisa diputar mundur."""
    if t <= 0 or t > hilang:
        return
    q = np.random.default_rng(700 + benih).random((8, n))
    a, e = 2 * pi * q[0], q[1]
    d = np.stack((np.cos(a) * (.35 + .65 * e), .25 + .9 * q[2], np.sin(a) * (.35 + .65 * e)), 1) * v * (.45 + .75 * q[3])[:, None] + arah
    p0 = c + sebar * (q[[4, 5, 6]].T - .5)
    vy, y0 = d[:, 1], p0[:, 1] - lantai
    tl = (vy + np.sqrt(np.maximum(0, vy * vy + 2 * g * np.maximum(y0, 0)))) / g
    tt = np.minimum(t, tl)
    y = lantai + np.maximum(0, y0 + vy * tt - .5 * g * tt * tt)
    s2 = np.clip((t - tl) / .28, 0, 1)
    y = y + .25 * besar * np.sin(pi * s2) * (t > tl)
    k = tt + .22 * (1 - np.exp(-4 * np.maximum(0, t - tl)))
    p = np.stack((p0[:, 0] + d[:, 0] * k, y, p0[:, 2] + d[:, 2] * k), 1)
    R = putaran((q[[5, 6, 7]].T - .5) * 15 * k[:, None] + 3 * (q[[1, 2, 3]].T - .5))
    s = besar * (.35 + .8 * q[7]) * min(1.0, t / .05)
    i = np.arange(n)
    for j, w in enumerate(jenis):
        o = i % len(jenis) == j
        if gigi:
            o &= i % 4 != 0
        tabur(m, puing(w), p[o], R[o], s[o])
    if gigi:
        o = i % 4 == 0
        tabur(m, gigi_cetak(), p[o], R[o], s[o] * .9)


__all__ = [n for n in dir() if not n.startswith("__")]
