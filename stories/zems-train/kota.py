"""Kota modern saat senja: jalan lurus di antara gedung berjendela menyala, jembatan di atas sungai, lalu dunia rel (X = 2000) tempat kereta melaju.
Zems berlari ke arah +z. Jalan z -330..0, jembatan z 0..190."""
from functools import lru_cache
from math import cos, pi, sin

import engine.renderer as ER
import numpy as np
import halus as HL
from benda import kotak, tempel  # noqa: F401
from engine.core import Mesh, V, align, ease, eye3, lerp, normals, roll, rot, roundmesh, tilt, unit, up
from potong import Bentuk, iris, putaran, tabur
from tokoh import CAT, HITAM, KROM, bola, putar
import desa

# ------------------------------------------------------------ tambalan mesin: cahaya wajah rata
if not hasattr(ER, "_code_asli"):
    ER._code_asli = ER._code

    def _code(path):
        s = ER._code_asli(path)
        if path == "model.frag":
            for a, b in (("vec3 shadowTint=mix(vec3(.368,.364,.562),vec3(.432,.302,.459),dawn)", "vec3 shadowTint=mix(vec3(.86,.78,.82),vec3(.80,.66,.74),dawn)"), ("mix(vec3(1.),vec3(.698,.682,.831),band)", "mix(vec3(1.),vec3(.90,.85,.92),band)"),
                         ("shadow(shade,solar*vec4(P,1.),.00041,.00063)", "shadow(shade,solar*vec4(P+n*.10,1.),.00050,.00110)")):
                assert a in s, a
                s = s.replace(a, b)
        return s
    ER._code = _code

LANGIT_K, JALAN, BETON, GEDUNG, SUNGAI, BATU_R, BANTARAN, KERETA, JAUH_K = range(340, 349)
NYALA_K = 320                                                                  # 0 kuning lampu, 1 merah, 2 hijau, 3 putih hangat, 4 biru, 5 merah muda
XK = 2000.0                                                                    # letak dunia rel
YS = -17.0                                                                     # muka sungai
LJ = 6.4                                                                       # setengah lebar jalan
LG = 10.5                                                                      # muka gedung


def langit_k(m):
    q = roundmesh(61, 31)
    m.add(m.eye + 780 * q, LANGIT_K, 0, -q, q)


def datar(m, x0, x1, z0, z1, y, k, v=0, nx=2, nz=2):
    X, Z = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(z0, z1, nz))
    p = np.stack((X, 0 * X + y, Z), 2)[:, ::-1]
    n = np.broadcast_to(V(0, 1, 0), p.shape)
    if np.cross(p[0, 1] - p[0, 0], p[1, 0] - p[0, 0])[1] < 0:
        p = p[:, ::-1]
    m.add(p, k, v, n, p)


def gedung(m, c, u, warna, acak, toko=True, arah=1):
    """Gedung kotak: c = pusat alas, u = ukuran. arah = tanda x sisi yang menghadap jalan (0 = tanpa toko)."""
    c, u = np.asarray(c, float), np.asarray(u, float)
    kotak(m, c + V(0, u[1] / 2, 0), u, GEDUNG, warna + acak * .0099, eye3, .10)
    kotak(m, c + V(0, u[1] + .35, 0), (u[0] + .7, .9, u[2] + .7), CAT, (11, 36, 37, 43, 72, 38)[warna], eye3, .09)
    q = np.random.default_rng(int(acak * 97) + 7).random(8)
    if q[0] > .45:                                                             # tangki air
        o = c + V((q[1] - .5) * .5 * u[0], u[1] + .8, (q[2] - .5) * .5 * u[2])
        for a in range(4):
            e = V(cos(a * pi / 2 + .78), 0, sin(a * pi / 2 + .78))
            m.rod(o + 1.1 * e, o + 1.0 * e + V(0, 1.6, 0), .12, CAT, 43, 6)
        putar(m, o + V(0, 1.5, 0), [1.5, 1.5, .1], [0, 2.4, 3.6], CAT, 8, garis=.08, n=17)
    if q[3] > .5:
        kotak(m, c + V((q[4] - .5) * .5 * u[0], u[1] + 1.5, (q[5] - .5) * .5 * u[2]), (2.2, 1.6, 2.6), CAT, 82, eye3, .07)
    if not toko:
        return
    x = c[0] + arah * u[0] / 2
    L = u[2]
    kotak(m, V(x + arah * .10, 2.3, c[2]), (.3, 4.0, L - 1.2), CAT, (11, 75, 5, 36)[int(q[6] * 4)], eye3, .06)
    for j in (-1, 1):                                                          # etalase menyala dan pintu
        kotak(m, V(x + arah * .28, 2.35, c[2] + j * L * .25), (.12, 2.7, L * .36), NYALA_K, (0, 3)[int(q[7] * 2)], eye3, .07)
        for g in (-.09, .09):
            kotak(m, V(x + arah * .36, 2.35, c[2] + j * L * .25 + g * L), (.10, 2.7, .12), CAT, 21, eye3, 0)
    kotak(m, V(x + arah * .28, 1.9, c[2]), (.12, 3.3, 1.5), CAT, 72, eye3, .06)
    n = max(4, int(L / 1.1))                                                   # tenda toko bergaris
    wr = ((0, 34), (5, 34), (33, 34), (41, 34))[int(q[1] * 4)]
    for j in range(n):
        z = c[2] - L / 2 + .8 + (L - 1.6) * (j + .5) / n
        b = (L - 1.6) / n
        p = np.array([[V(x + arah * .2, 4.75, z - b / 2), V(x + arah * .2, 4.75, z + b / 2)], [V(x + arah * 1.5, 4.05, z - b / 2), V(x + arah * 1.5, 4.05, z + b / 2)], [V(x + arah * 1.5, 3.65, z - b / 2), V(x + arah * 1.5, 3.65, z + b / 2)]])
        nn = normals(p, False)
        if nn[0, 0, 1] < 0:
            p = p[:, ::-1]
            nn = normals(p, False)
        m.add(p, CAT, wr[j % 2], nn)
        m.add(p[:, ::-1] - V(0, .03, 0), CAT, 37, -nn[:, ::-1])
    if q[2] > .35:                                                             # papan neon tegak
        z, y, h = c[2] + (q[3] - .5) * L * .6, 7.4 + 3 * q[4], 3.6 + 2 * q[5]
        kotak(m, V(x + arah * 1.0, y, z), (1.3, h, .35), CAT, 21, eye3, .06)
        w = (1, 4, 5, 2, 0)[int(q[0] * 5)]
        for s in (-1, 1):
            for k_ in range(3):
                yk = y + (k_ - 1) * h * .29
                if (int(q[6] * 9) + k_) % 3 == 0:
                    bola(m, V(x + arah * 1.0, yk, z + .20 * s), V(.36, .36, .06), NYALA_K, eye3, 0, w, 13, 8)
                elif (int(q[6] * 9) + k_) % 3 == 1:
                    kotak(m, V(x + arah * 1.0, yk, z + .20 * s), (.72, .20, .08), NYALA_K, w, eye3, 0)
                    kotak(m, V(x + arah * 1.0, yk, z + .20 * s), (.20, .72, .08), NYALA_K, w, eye3, 0)
                else:
                    for g in (-.2, .2):
                        kotak(m, V(x + arah * 1.0, yk + g, z + .20 * s), (.74, .16, .08), NYALA_K, w, eye3, 0)


def lampu_jalan(m, o, d):
    """Tiang lampu melengkung ke arah jalan; d = tanda x arah lengan."""
    o = np.asarray(o, float)
    putar(m, o, [.34, .34, .16, .14], [0, .5, .7, 6.6], CAT, 38, garis=.05, n=13)
    p = [o + V(d * 1.9 * sin(u), 6.4 + 1.5 * sin(u) ** .8 if u else 6.4, 0) for u in np.linspace(0, pi / 2, 7)]
    for a, b in zip(p, p[1:]):
        m.rod(a, b, .12, CAT, 38, 9)
        m.rod(a, b, .17, 3, 0, 9)
    kotak(m, p[-1] + V(d * .35, -.06, 0), (1.2, .28, .62), CAT, 38, eye3, .05)
    kotak(m, p[-1] + V(d * .35, -.24, 0), (1.0, .14, .46), NYALA_K, 3, eye3, 0)


def kisi_jauh(m, x0, x1, z, h, benih, yaw=0.0, dasar=-20.0, n=26):
    """Deret siluet kota jauh."""
    q = np.random.default_rng(benih).random((n, 2))
    A = rot(yaw)
    for j in range(n):
        w = (x1 - x0) / n
        c = A @ V(x0 + w * (j + .5), 0, 0) + np.asarray(z, float)
        t = h * (.35 + .9 * q[j, 0] ** 1.6)
        p = np.array([[c + A @ V(s * w * .52, y, 0) for s in (-1, 1)] for y in (dasar, t)])
        uv = np.array([[V(s * w * .52, y + 20, 0) for s in (-1, 1)] for y in (dasar, t)])
        nn = np.broadcast_to(A @ V(0, 0, 1), p.shape)
        m.add(p, JAUH_K, j, nn, uv)


def rangka_jembatan(m, z0, z1, langkah=16.0):
    """Jembatan pelengkung baja merah bata di kiri kanan jalan."""
    for d in (-1, 1):
        x = d * (LJ + 1.5)
        for z in np.arange(z0, z1, 4.0):
            kotak(m, V(x, .75, z), (.28, 1.5, .28), CAT, 75, eye3, .05)
        for y in (.55, 1.05, 1.6):
            m.box(V(x, y, (z0 + z1) / 2), (.16, .14, z1 - z0), CAT, 74, eye3)
            m.box(V(x, y, (z0 + z1) / 2), (.24, .22, z1 - z0), 3, 0, eye3)
        n = int((z1 - z0) / 62)
        for i in range(n):                                                     # lengkung besar; bentang tengah terbuka (tempat raksasa)
            if i == 1:
                continue
            a, b = z0 + i * 62.0, z0 + (i + 1) * 62.0
            p = [V(x + d * .5, 13.5 * sin(pi * u) - .5, lerp(a, b, u)) for u in np.linspace(0, 1, 17)]
            for u, (r, s) in enumerate(zip(p, p[1:])):
                e = unit(s - r)
                R = np.column_stack((V(1, 0, 0), np.cross(e, V(1, 0, 0)), e))
                m.box((r + s) / 2, (.9, 1.1, np.linalg.norm(s - r) + .2), CAT, 74, R)
                m.box((r + s) / 2, (1.1, 1.3, np.linalg.norm(s - r) + .25), 3, 0, R)
                if 0 < u:
                    m.rod(r, V(r[0], 0, r[2]), .09, CAT, 82, 6)
                    m.rod(r, V(r[0], 0, r[2]), .14, 3, 0, 6)


BENTANG = (0.0, 186.0)                                                         # z awal dan akhir jembatan


def dunia(m):
    _jalan(m)
    _rel(m)


def _jalan(m):
    datar(m, -LJ, LJ, -360, BENTANG[1] + 90, 0, JALAN, 0, 2, 60)
    warna = (0, 2, 1, 5, 3, 4)
    for d in (-1, 1):
        kotak(m, V(d * (LJ + LG + 24) / 2, .11, -182), (LG + 24 - LJ, .30, 364), BETON, 1, eye3, .03)
        kotak(m, V(d * (LJ + .12), .17, -182), (.34, .36, 364), BETON, 0, eye3, .03)
        z, k = -2.5, 0
        while z > -350:
            q = np.random.default_rng(900 + k + (d > 0) * 50).random(3)
            w = (12.5, 15.0, 10.0, 17.5)[int(q[0] * 4)]
            h = 5.4 + 3.1 * int(4 + 8 * q[1] + (2 if z < -200 else 0)) + .4
            gedung(m, V(d * (LG + 7), 0, z - w / 2), (14, h, w - .02), warna[(k * 2 + (d > 0) * 3 + int(q[2] * 2)) % 6], (k * 13 % 97) / 97, True, -d)
            z -= w
            k += 1
        for z in np.arange(-340, -8, 24.0):
            lampu_jalan(m, V(d * (LJ + .9), .25, z + (6 if d > 0 else 0)), -d)
        for z in np.arange(-330, -16, 31.0):                                   # pohon jalan dan kotak surat
            o = V(d * (LJ + 2.6), .25, z + 9 * d)
            m.rod(o, o + V(0, 2.4, 0), .20, CAT, 8, 8)
            m.rod(o, o + V(0, 2.4, 0), .26, 3, 0, 8)
            for j, (a, b, c, r) in enumerate(((0, 3.6, 0, 1.35), (.7, 3.0, .4, 1.0), (-.7, 3.1, -.3, 1.0))):
                bola(m, o + V(a, b, c), V(r, r * .95, r), CAT, eye3, .07, (38, 5, 38)[j], 17, 11)
    # jembatan
    z0, z1 = BENTANG
    kotak(m, V(0, -1.2, (z0 + z1) / 2), (2 * LJ + 5, 2.3, z1 - z0), CAT, 75, eye3, .1)
    for d in (-1, 1):
        kotak(m, V(d * (LJ + 1.1), .12, (z0 + z1) / 2), (2.3, .28, z1 - z0), BETON, 1, eye3, .03)
    for z in (62, 124):
        for d in (-1, 1):
            kotak(m, V(d * 6.5, -10, z), (3, 18, 4.5), BETON, 2, eye3, .1)
    rangka_jembatan(m, z0, z1)
    datar(m, -700, 700, -2, 700, YS, SUNGAI, 0, 2, 2)
    kotak(m, V(0, -9, -1.5), (160, 17, 2.5), BETON, 1, eye3, .08)               # tepi sungai
    kotak(m, V(0, -9, z1 + 45), (700, 18.2, 90), BETON, 1, eye3, .08)
    for d in (-1, 1):
        for k in range(7):
            q = np.random.default_rng(1300 + k + 20 * (d > 0)).random(3)
            gedung(m, V(d * (19 + 17 * k), 0, z1 + 22 + 6 * q[0]), (15, 5.8 + 3.1 * int(4 + 9 * q[1]), 15), (3, 1, 0, 5, 2, 4)[int(6 * q[2])], q[0], False)
            if k:
                gedung(m, V(d * (17.5 + 15 * k), 0, -12), (15, 5.8 + 3.1 * int(4 + 7 * q[1]), 15), (3, 1, 0, 5, 2, 4)[int(6 * q[0])], q[2], False)
    kisi_jauh(m, -420, 420, V(0, 0, 420), 92, 5, pi, -17, 44)
    kisi_jauh(m, -420, 420, V(0, 0, -470), 80, 6, 0, -5, 44)


# ------------------------------------------------------------ dunia rel
Z_JEMB = 0.0                                                                   # jembatan penyeberangan di atas rel
Z_ST = 470.0                                                                   # stasiun tempat kereta yang benar menunggu


def tiang_rel(m, z):
    for d in (-1, 1):
        o = V(XK + d * 20.0, 0, z)
        putar(m, o, [.6, .6, .30, .26], [0, .8, 1.0, 14.5], CAT, 45, garis=.07, n=11)
    for y in (13.2, 14.4):
        m.box(V(XK, y, z), (40, .22, .22), CAT, 45, eye3)
        m.box(V(XK, y, z), (40.1, .34, .34), 3, 0, eye3)
    for x in np.arange(-18, 19, 4.0):
        m.rod(V(XK + x, 13.2, z), V(XK + x + 2, 14.4, z), .08, CAT, 45, 6)
    for x in (-13, 0, 13):
        m.rod(V(XK + x, 13.2, z), V(XK + x, 11.9, z), .09, CAT, 82, 6)


def palang(m, z, y=8.95, x0=-3.6, x1=3.6):
    """Papan batas tinggi bergaris kuning hitam yang menggantung rendah di atas rel."""
    for d in (-1, 1):
        o = V(XK + d * 4.6, 0, z)
        putar(m, o, [.5, .5, .24, .22], [0, .7, .9, y + 2.4], CAT, 82, garis=.06, n=11)
    m.box(V(XK, y + 2.2, z), (9.6, .3, .3), CAT, 82, eye3)
    m.box(V(XK, y + 2.2, z), (9.75, .44, .44), 3, 0, eye3)
    kotak(m, V(XK, y + .85, z), (8.6, 1.7, .5), CAT, 33, eye3, .08)
    for s in (-1, 1):
        for x in np.arange(-3.6, 3.8, 1.45):
            p = np.array([[V(XK + x - .55, y + .06, z + .262 * s), V(XK + x + .05, y + .06, z + .262 * s)], [V(XK + x + .15, y + 1.64, z + .262 * s), V(XK + x + .75, y + 1.64, z + .262 * s)]])
            if s < 0:
                p = p[:, ::-1]
            m.add(p, CAT, 21, np.broadcast_to(V(0, 0, s), p.shape))


Z_PALANG = [0.0]                                                               # diisi jam.py


def _rel(m):
    datar(m, XK - 320, XK + 320, -260, 900, 0, BANTARAN, 0, 12, 60)
    for x in (-13, 0, 13):
        for d in (-1, 1):
            m.box(V(XK + x + d * 1.45, .22, 320), (.20, .34, 1160), CAT, 82, eye3)
            m.box(V(XK + x + d * 1.45, .20, 320), (.34, .44, 1160), 3, 0, eye3)
    for z in np.arange(-216, 860, 36.0):
        tiang_rel(m, z)
    for x in (-13, 0, 13):
        m.box(V(XK + x, 11.9, 320), (.09, .09, 1160), 3, 0, eye3)
    warna = (0, 2, 1, 5, 3, 4)
    for d in (-1, 1):
        z, k = -240.0, 0
        while z < 880:
            q = np.random.default_rng(2100 + k + 70 * (d > 0)).random(3)
            w = (15.0, 20.0, 12.5, 25.0)[int(q[0] * 4)]
            gedung(m, V(XK + d * (41 + 8 * q[2]), 0, z + w / 2), (15, 5.8 + 3.1 * int(2 + 6 * q[1]), w - 2.5), warna[(k * 5 + int(3 * q[1])) % 6], q[2], False)
            z += w
            k += 1
        kisi_jauh(m, -700, 700, V(XK + d * 230, 0, 320), 78, 9 + d, -d * pi / 2, -2, 60)
        kotak(m, V(XK + d * 27, 1.1, 320), (.5, 2.2, 1160), BETON, 1, eye3, .05)
    kisi_jauh(m, -240, 240, V(XK, 0, 905), 70, 21, pi, -2, 26)
    kisi_jauh(m, -240, 240, V(XK, 0, -262), 70, 22, 0, -2, 26)
    # jembatan tempat Zems melompat
    kotak(m, V(XK, 15.2, Z_JEMB), (80, 1.8, 2 * LJ + 3), CAT, 75, eye3, .1)
    kotak(m, V(XK, 16.16, Z_JEMB), (80, .16, 2 * LJ + 2.6), BETON, 1, eye3, 0)
    for d in (-1, 1):
        for x in np.arange(-38, 39, 4.0):
            kotak(m, V(XK + x, 16.9, Z_JEMB + d * (LJ + 1.2)), (.28, 1.5, .28), CAT, 75, eye3, .05)
        for y in (16.9, 17.6):
            m.box(V(XK, y, Z_JEMB + d * (LJ + 1.2)), (80, .15, .16), CAT, 74, eye3)
            m.box(V(XK, y, Z_JEMB + d * (LJ + 1.2)), (80, .24, .25), 3, 0, eye3)
        for x in (-24.5, 24.5):
            kotak(m, V(XK + x, 7.2, Z_JEMB + d * 4), (3, 14.4, 3), BETON, 2, eye3, .1)
    # stasiun
    for z in Z_PALANG:
        palang(m, z)
    stasiun(m, Z_ST)


def stasiun(m, z):
    """Peron di kanan rel kereta ketiga, atap, lampu, dan papan nama."""
    c = V(XK + 20.3, 0, z)
    kotak(m, c + V(0, 1.1, 0), (8.0, 2.2, 90), BETON, 0, eye3, .08)
    kotak(m, c + V(-3.7, 2.24, 0), (.6, .10, 90), BETON, 3, eye3, 0)
    for j in np.arange(-36, 37, 18.0):
        putar(m, c + V(1.5, 2.2, j), [.45, .45, .24, .22], [0, .5, .7, 7.2], CAT, 38, garis=.06, n=11)
        kotak(m, c + V(-1.0, 8.6, j + 6), (1.8, .25, .6), NYALA_K, 3, eye3, .05)
    kotak(m, c + V(0, 9.4, 0), (9.6, .5, 84), CAT, 74, eye3, .09)
    kotak(m, c + V(0, 9.85, 0), (8.4, .5, 82), CAT, 34, eye3, .07)


__all__ = [n for n in dir() if not n.startswith("__")]
