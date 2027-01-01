"""Malam terang di tepi laut: bukit rumput, tebing, laut, bulan yang bisa dibelah, gunung di seberang, dan awan tempat armada bersembunyi."""
from functools import lru_cache
from math import cos, pi, sin

import engine.renderer as ER
import numpy as np
from benda import kotak, tempel  # noqa: F401
from engine.core import Mesh, V, align, ease, eye3, lerp, normals, roll, rot, roundmesh, tilt, unit, up
from potong import Bentuk, iris, putaran, tabur
from tokoh import CAT, HITAM, S, bola, putar

# Wajah diterangi rata dan kabut mesin berwarna malam. Berkas mesinnya sendiri tidak diubah.
if not hasattr(ER, "_code_asli"):
    ER._code_asli = ER._code

    def _code(path):
        s = ER._code_asli(path)
        ganti = ()
        if path == "model.frag":
            ganti = (("vec3 shadowTint=mix(vec3(.368,.364,.562)", "vec3 shadowTint=mix(vec3(.84,.74,.80)"), ("mix(vec3(1.),vec3(.698,.682,.831),band)", "mix(vec3(1.),vec3(.88,.82,.90),band)"),
                     ("shadow(shade,solar*vec4(P,1.),.00041,.00063)", "shadow(shade,solar*vec4(P+n*.045,1.),.00060,.00095)"))
        if path == "common.glsl":
            ganti = (("const vec3 air=vec3(.757,.868,1.);", "const vec3 air=vec3(.26,.46,.86);"),)
        for a, b in ganti:
            assert a in s, a
            s = s.replace(a, b)
        return s
    ER._code = _code

LANGIT_M, LAUT, RUMPUT, BULAN_K, KEJU_, ISI_K, PEJAL, AWAN_, PAPAN, HANGAT, LAYAR_, SAYAP_ = range(288, 300)
(BULU_T, NY_BADAN, NY_BELANG, KAYU_L, KAYU_T, GELADAK, JAS, JAS_T, KULIT_B, KUMIS_, KUNING_B, LAYAR_W, BATU_, BATU_L, BAJA_L, BAJA_T, RUMPUT_T, RUMPUT_L, KULIT_P, TALI_, BUNGA_, PUTIH_B) = range(68, 90)
EMAS_ = 171
YL = -19.0                                                                     # permukaan laut
ARAH_BULAN = unit(V(.02, .245, -.997))
JB, RB = 640.0, 92.0                                                           # jarak dan jari-jari bulan
N_BULAN = unit(V(.50, .86, 0.0))                                               # arah bidang belahan bulan
GN = V(-205, YL - 4, -430)                                                     # gunung di seberang
N_GUNUNG, P_GUNUNG = unit(V(.42, .90, .10)), GN + V(0, 92, 0)


# ------------------------------------------------------------ langit dan bulan
def langit_(m):
    q = roundmesh(61, 31)
    m.add(m.eye + 780 * q, LANGIT_M, 0, -q, q)


@lru_cache(None)
def _bulan():
    b = Bentuk(lambda g: g.ball(V(0, 0, 0), RB, BULAN_K, n=61, m=37))
    k = np.column_stack((unit(np.cross(N_BULAN, V(0, 0, 1))), N_BULAN, V(0, 0, 1)))
    u, l = iris(b, V(0, 0, 0), N_BULAN, (KEJU_, 0))
    for w in (u, l):                                                           # koordinat penampang mendatar supaya lubang kejunya rata
        i = w.v[:, 9] == KEJU_
        w.v[i, 6:9] = (w.v[i, :3] @ np.column_stack((k[:, 0], k[:, 2], k[:, 1]))).astype("f4")
    return b, u, l


def bulan(m, buka=0.0, arah=ARAH_BULAN, besar=1.0):
    """buka 0 = utuh; 1 = kedua belahan terpisah jauh. Letaknya selalu sejauh sama dari kamera."""
    z = -unit(np.asarray(arah, float))
    x = unit(np.cross(up, z))
    R = np.column_stack((x, np.cross(z, x), z))
    c = np.asarray(m.eye, float) + JB * unit(np.asarray(arah, float))
    b, u, l = _bulan()
    if buka <= .0005:
        tabur(m, b, c, R, besar)
        return
    t = R @ unit(np.cross(N_BULAN, V(0, 0, 1)))
    n = R @ N_BULAN
    g = float(buka)
    for w, s in ((u, 1), (l, -1)):                                             # belahan atas menggelincir turun di bidang irisan, lalu keduanya terungkit
        Q = putaran(z * s * .20 * g - x * s * .62 * g)[0]
        tabur(m, w, c + s * (n * .30 * RB * g - t * .27 * RB * g), Q @ R, besar)


# ------------------------------------------------------------ bukit dan laut
def tinggi(x, z):
    """Permukaan bukit; tebing ke laut di sisi -z dan kedua samping."""
    x, z = np.asarray(x, float), np.asarray(z, float)
    a = S(-12.0, -17.5, z + .9 * np.sin(x * .35))
    b = S(0, 7, np.abs(x + 1.0) - 21 - .22 * np.maximum(z, 0) + 1.2 * np.sin(z * .28))
    j = 1 - (1 - a) * (1 - b)
    r = np.hypot(x, z)
    g = S(5, 16, r) * (.55 * np.sin(x * .21 + 1.3) * np.sin(z * .17 + .6) - .020 * np.maximum(0, z - 6) ** 1.25)
    return (1 - j) * g + j * (YL - 3)


def kisi(m, x, z, f, k, v=0):
    X, Z = np.meshgrid(x, z)
    p = np.stack((X, f(X, Z), Z), 2)
    n = normals(p, False)
    if n[:, :, 1].mean() < 0:
        p, n = p[:, ::-1], normals(p[:, ::-1], False)
    m.add(p, k, v, n, p)


@lru_cache(None)
def _rumpun(j):
    """Serumpun rumput tebal bergaris tinta."""
    q = np.random.default_rng(20 + j).random((5, 7))

    def g(m):
        for i in range(6):
            a, L, w = 2 * pi * (i + .6 * q[0, i]) / 6, .30 + .32 * q[1, i], .050 + .03 * q[2, i]
            d = V(sin(a), 0, cos(a))
            t = np.linspace(0, 1, 5)
            p = np.array([.07 * d + V(0, L * u, 0) + d * (.10 + .24 * q[3, i]) * u * u for u in t])
            from tetap import juntai
            juntai(m, p, w * np.array([1, .95, .75, .45, .05]), CAT, (RUMPUT_L, RUMPUT_T)[i % 3 == 0], .016, .5, 7)
    return Bentuk(g)


SANDAR = V(0, .02, -1.42)                                                      # gundukan tempat Zems bersandar
SARUNG_P = V(-1.28, 0, -.55)                                                   # sarung pedang tertancap di sebelah kanannya


def dunia(m):
    s = lambda *b: np.unique(np.round(np.concatenate([np.arange(a, c, d) for a, c, d in b]), 3))
    kisi(m, s((-40, -24, 2), (-24, 24, .75), (24, 41, 2)), s((-24, -8, .5), (-8, 8, .6), (8, 60, 2.2), (60, 101, 8)), tinggi, RUMPUT)
    kisi(m, s((-900, -200, 100), (-200, 200, 40), (200, 901, 100)), s((-880, -200, 85), (-200, 200, 40), (200, 400, 100)), lambda x, z: YL + 0 * x, LAUT)
    q = roundmesh(33, 21)                                                      # gundukan
    r = V(1.75, 1.18, 1.25)
    w = q * r * (1 + .05 * np.sin(5 * q[..., :1] + 1) * np.sin(4 * q[..., 2:] + 2))
    m.add(w + SANDAR, RUMPUT, 1, normals(w), w + SANDAR)
    g = np.random.default_rng(77)
    P = []
    while len(P) < 420:
        x, z = g.uniform(-24, 24), g.uniform(-13, 34)
        if tinggi(x, z) < -2.2 or np.hypot(x, z + .4) < 2.0 or np.hypot(x + 1.3, z + .5) < .5:
            continue
        P.append((x, float(tinggi(x, z)) - .03, z))
    P = np.array(P)
    for j in range(3):
        i = np.arange(len(P)) % 3 == j
        tabur(m, _rumpun(j), P[i], np.array([rot(a) for a in g.uniform(0, 6, i.sum())]), g.uniform(.7, 1.5, i.sum()))
    for x, z, r in ((-7.5, -7.5, 1.3), (-8.9, -6.6, .8), (8.4, -8.2, 1.5), (10.2, -7.0, .9), (-12, 3, 1.1), (12.5, 2.0, 1.4)):      # batu
        b = roundmesh(11, 8) * r * V(1.2, .8, 1.0) * (1 + .12 * np.sin(4 * roundmesh(11, 8)[..., :1] + x))
        o = V(x, float(tinggi(x, z)) + .15 * r, z)
        m.add(b + o, CAT, BATU_, normals(b), b)
        m.add(b * (1 + .05 / r) + o, 3, n=normals(b))
    for x, z, h in ((-9, 27, 6.5), (-13, 34, 8.5), (10, 30, 7.5), (15, 37, 9.5), (-3.5, 46, 9.0), (5, 50, 10), (-20, 22, 7), (19, 24, 6.5)):      # pohon bundar di punggung bukit
        o = V(x, float(tinggi(x, z)) - .3, z)
        putar(m, o, [.55, .36, .30], [0, h * .25, h * .6], CAT, KAYU_T, garis=.06, n=11)
        for a, b, c, r in ((0, .68, 0, .30), (-.16, .58, .08, .20), (.18, .60, -.04, .21), (.02, .86, .03, .20)):
            bola(m, o + h * V(a, b, c), h * r * V(1, .88, 1), CAT, eye3, .07, RUMPUT_T, 17, 11)
    for x, z, h, r in ((190, -560, 60, 90), (330, -520, 90, 130), (-420, -560, 80, 150), (60, -760, 46, 120)):      # pulau jauh
        _pulau(m, V(x, YL - 3, z), h, r, int(x))


def _pulau(m, o, h, r, benih):
    a = np.linspace(0, 2 * pi, 33)
    t = np.linspace(0, 1, 9)[:, None]
    g = 1 + (.16 * np.sin(5 * a + benih) + .10 * np.sin(9 * a + 2 * benih))[None] * (1 - t)
    w = np.stack((r * (1 - t) ** .85 * g * np.sin(a), h * t ** 1.1 + 0 * a, r * (1 - t) ** .85 * g * np.cos(a)), 2)
    n = normals(w)
    m.add(w + o, AWAN_ if 0 else CAT, BATU_, n, w)


# ------------------------------------------------------------ gunung di seberang
@lru_cache(None)
def _gunung():
    def g(m):
        a = np.linspace(0, 2 * pi, 57)
        t = np.linspace(0, 1, 17)[:, None]
        b = 1 + (.13 * np.sin(5 * a + .7) + .08 * np.sin(11 * a + 2) + .05 * np.sin(19 * a))[None] * (1 - t) ** .6
        r, h = 118, 190
        w = np.stack((r * (1 - t) ** .92 * b * np.sin(a), h * t ** 1.12 + 0 * a, r * (1 - t) ** .92 * b * np.cos(a)), 2)
        w[-1] = V(0, h, 0)
        m.add(w, CAT, BATU_, normals(w), w)
        q = w * V(1.012, 1, 1.012) + V(0, 1.6, 0)                              # salju di puncak, tepinya berlekuk
        y0 = .60 + .07 * np.sin(6 * a) + .05 * np.sin(13 * a + 1)
        u = np.linspace(0, 1, 7)[:, None]
        tt = y0[None] + (1 - y0[None]) * u
        bb = 1 + (.13 * np.sin(5 * a + .7) + .08 * np.sin(11 * a + 2) + .05 * np.sin(19 * a))[None] * (1 - tt) ** .6
        q = np.stack((r * 1.04 * (1 - tt) ** .92 * bb * np.sin(a), h * tt ** 1.12 + 1.2, r * 1.04 * (1 - tt) ** .92 * bb * np.cos(a)), 2)
        m.add(q, CAT, PUTIH_B, normals(q), q)
    return iris(Bentuk(g), P_GUNUNG - GN, N_GUNUNG, (PEJAL, BATU_L))


def gunung(m, buka=0.0):
    """buka 0 = utuh; makin besar makin jauh puncaknya meluncur turun di bidang irisan."""
    a, b = _gunung()
    t = unit(V(-N_GUNUNG[1], N_GUNUNG[0], 0)) * V(-1, -1, 1)
    t = t if t[1] < 0 else -t
    g = float(buka)
    tabur(m, b, GN, eye3)
    tabur(m, a, GN + t * 62 * g + N_GUNUNG * 7 * min(1, 6 * g), putaran(V(0, 0, -.16 * g * np.sign(t[0]) * -1))[0] if g > 0 else eye3)


# ------------------------------------------------------------ awan
@lru_cache(None)
def _awan(j):
    q = np.random.default_rng(300 + j).random((5, 12))

    def g(m):
        for i in range(9):
            x = (i - 4) / 4
            r = (.52 - .24 * x * x) * (.75 + .5 * q[0, i])
            b = roundmesh(17, 11)
            b = b * r * (1 + .07 * np.sin(6 * b[..., :1] + 9 * q[1, i]) * np.sin(5 * b[..., 1:2] + 3))
            o = V(1.15 * x + .2 * (q[2, i] - .5), .26 * (q[3, i] - .3) + .18 * (1 - x * x), .5 * (q[4, i] - .5))
            m.add(b + o, AWAN_, 0, normals(b), b)
    return Bentuk(g)


def awan(m, p, s, yaw=0.0, j=0):
    """Gumpalan awan; p (N,3), s (N,) atau (N,3)."""
    p = np.atleast_2d(np.asarray(p, float))
    i = np.arange(len(p))
    s = np.broadcast_to(np.asarray(s, float), len(p)) if np.ndim(s) < 2 else np.asarray(s)
    yaw = np.broadcast_to(yaw, len(p))
    for w in range(4):
        o = (i + j) % 4 == w
        if o.any():
            tabur(m, _awan(w), p[o], np.array([rot(a) for a in yaw[o]]), s[o])


__all__ = [n for n in dir() if not n.startswith("__")]
