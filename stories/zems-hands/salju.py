"""Kota pegunungan bersalju: alun-alun, rumah kayu beratap salju tebal, cemara, kolam air mancur beku, dan puncak-puncak salju tempat naga es bangkit."""
from functools import lru_cache
from math import cos, pi, sin

import numpy as np
import desa
import engine.renderer as ER
import desa_kata  # noqa: F401
from benda import *  # noqa: F401,F403
from benda import KACA, LAMPION, PAPAN_, TENDA, Cetakan, kotak, lampion, rumah_kota, tempel
from engine.core import Mesh, V, align, ease, eye3, lerp, normals, roll, rot, roundmesh, tilt, unit, up
from krall import BESI2, BESI_, KROM_
from pasar import peti, tong
from tokoh import *  # noqa: F401,F403
from tokoh import S, bola, putar

# Wajah diterangi rata: bayangan setengah muka bawaan mesin terlalu gelap untuk adegan salju. Berkas mesinnya sendiri tidak diubah.
if not hasattr(ER, "_code_asli"):
    ER._code_asli = ER._code

    def _code(path):
        s = ER._code_asli(path)
        if path == "model.frag":
            for a, b in (("vec3 shadowTint=mix(vec3(.368,.364,.562)", "vec3 shadowTint=mix(vec3(.86,.80,.86)"), ("mix(vec3(1.),vec3(.698,.682,.831),band)", "mix(vec3(1.),vec3(.86,.84,.92),band)"),
                         ("shadow(shade,solar*vec4(P,1.),.00041,.00063)", "shadow(shade,solar*vec4(P+n*.045,1.),.00060,.00095)")):  # tanah salju: tanpa garis lengkung bayangan
                assert a in s
                s = s.replace(a, b)
        return s
    ER._code = _code

TANAH_, LANGIT_S, ES, NAGA_E, SALJU_, UNGU_C, RAJUT = range(277, 284)
GUNUNG_ = 276
K_VORNA, R_VORNA, GAUN, GAUN2, BULU, BIBIR, KELOPAK, PUCAT = range(82, 90)
WR = V(4.3, 0, -3.6)                                                           # lapak sarung tangan rajut, menghadap +z
LJ = 9.0                                                                       # setengah lebar alun-alun
papan_teks = desa.papan_teks


def langit_(m, badai=0.0, belah=0.0):
    """badai 0..1 = awan salju menutup; belah 0..1 = lebar belahan awan di atas bidang x = 0."""
    q = roundmesh(61, 31)
    m.add(m.eye + 780 * q, LANGIT_S, 10 + 88 * min(1, belah) if belah > .001 else 9 * min(1, max(0, badai)), -q, q)      # di atas 99 dipakai mesin untuk hal lain


def kisi(m, x, z, f, k, v=0):
    X, Z = np.meshgrid(x, z)
    p = np.stack((X, f(X, Z), Z), 2)
    n = normals(p, False)
    if n[:, :, 1].mean() < 0:
        p, n = p[:, ::-1], normals(p[:, ::-1], False)
    m.add(p, k, v, n, p)


def bukit(x, z):
    """Rata di kota, naik bergelombang ke luar."""
    j = S(24, 120, np.abs(x)) + S(-60, -170, z) * S(14, 90, np.abs(x)) + S(60, 160, z)
    return j * (4 + 9 * (np.sin(x * .023 + 1) * np.sin(z * .019 + 2) + .7))


def gundukan(m, c, u, yaw=0.0):
    """Tumpukan salju setengah bola."""
    bola(m, c, np.asarray(u, float), SALJU_, rot(yaw), .035, 0, 21, 11)


def cemara(m, o, h, benih=0):
    """Cemara bersalju: tiap tingkat hijau tua, puncaknya putih."""
    m.rod(o, o + V(0, .25 * h, 0), .045 * h, CAT, COKELAT, 7)
    for j, (y, r) in enumerate(((.14, .26), (.36, .21), (.58, .145))):
        R = rot(benih + j)
        putar(m, o + V(0, y * h, 0), h * np.array([.01, r, r * .96, .01]), h * np.array([.03, 0, .02, .40]), CAT, 54, R, garis=.010 * h, n=11)
        putar(m, o + V(0, y * h, 0), h * np.array([r * .86, r * .80, .012]), h * np.array([.055, .085, .425]), SALJU_, 0, R, garis=0, n=11)


def rumah(m, o, yaw, w, d, h, dinding, atap, benih):
    """Rumah kayu dari benda.py dengan salju di atap dan es menggantung."""
    rumah_kota(m, o, yaw, w, d, h, dinding, atap, benih)
    A = rot(yaw)
    P = lambda x, y, z: o + A @ V(x, y, z)
    W, t = w + .5, .95 * w / 2 * 1.15
    a = np.arctan2(t, W / 2)
    L = np.hypot(W / 2 + .75, t * (W / 2 + .75) / (W / 2))
    q = np.random.default_rng(900 + benih).random((3, 40))
    for x in (-1, 1):
        R = A @ roll(-x * a)
        kotak(m, P(x * (W / 4 + .16), h + t / 2 - .10, 0) + R @ V(0, .30, 0), (L - .12, .36, d + 1.3), SALJU_, 0, R, .05)
        tepi = P(x * (W / 4 + .16), h + t / 2 - .10, 0) + R @ V(x * L / 2, .10, 0)
        for j in range(9):                                                     # gumpalan salju dan es di tepi atap
            z = (d + 1.1) * ((j + .5) / 9 - .5)
            bola(m, tepi + A @ V(0, .16, z), V(.24, .20 + .08 * q[0, j], .46), SALJU_, A, .03, 0, 11, 7)
            l = .35 + .75 * q[1, j]
            putar(m, tepi + A @ V(0, .02, z + .3 * (q[2, j] - .5)), [.004, .055, .075], [-l, -.25 * l, 0], ES, 2, garis=.014, n=6)
    kotak(m, P(0, h + t + .22, 0), (.62, .30, d + 1.4), SALJU_, 0, A, .04)
    if benih % 3 == 0:
        c = P(.22 * w, h + .62 * t, -.2 * d)
        kotak(m, c + V(0, .7, 0), (.95, 2.6, .95), PAPAN_, ABU, A, .04)
        kotak(m, c + V(0, 2.12, 0), (1.2, .30, 1.2), SALJU_, 0, A, .04)


def orang_salju(m, o, s=1.0, yaw=0.0):
    A = rot(yaw)
    P = lambda x, y, z: o + s * (A @ V(x, y, z))
    for y, r in ((.55, .62), (1.38, .46), (2.02, .34)):
        bola(m, P(0, y, 0), s * r * V(1, .92, 1), SALJU_, A, .035, 0, 19, 12)
    for d in (-1, 1):
        m.ball(P(.12 * d, 2.10, .30), s * .045, HITAM, 0, n=8, m=6)
        m.rod(P(.40 * d, 1.5, 0), P(.95 * d, 1.95, .1), .035 * s, CAT, BULU_TUA, 6)
        m.rod(P(.76 * d, 1.79, .07), P(.80 * d, 2.08, .1), .025 * s, CAT, BULU_TUA, 6)
    putar(m, P(0, 2.02, .30), s * np.array([.055, .01]), s * np.array([0, .36]), CAT, JINGGA, A @ tilt(pi / 2), garis=.012, n=9)
    for y in (1.25, 1.5):
        m.ball(P(0, y, .45), s * .05, CAT, ARANG, n=8, m=6)
    putar(m, P(0, 1.72, 0), s * np.array([.28, .37, .37, .28]), s * np.array([-.06, -.03, .09, .12]), RAJUT, TOSCA, A, garis=.015, n=21)
    putar(m, P(0, 2.26, 0), s * np.array([.40, .42, .27, .26, .02]), s * np.array([0, .04, .06, .42, .43]), CAT, ARANG, A, garis=.02, n=19)


def air_mancur(m, o):
    """Kolam batu dengan air mancur yang membeku."""
    putar(m, o, [2.3, 2.45, 2.45, 2.2, 2.05, 2.05], [0, .1, .72, .80, .74, .45], CAT, ABU, garis=.05, n=17)
    putar(m, o, [2.08, 1.2, .01], [.52, .56, .58], ES, 0, garis=0, n=17)
    putar(m, o, [.42, .34, .30, .95, 1.0, .85, .02], [.4, .6, 1.5, 1.85, 1.98, 1.95, 1.8], CAT, ABU, garis=.04, n=13)
    for j in range(10):                                                        # air yang beku saat memancar
        a = 2 * pi * j / 10
        q = [o + V((.12 + 1.05 * u) * sin(a), 1.9 + 1.5 * u * (1 - u) * 4 * .55 - .55 * u * u, (.12 + 1.05 * u) * cos(a)) for u in np.linspace(0, 1, 6)]
        for x, y in zip(q, q[1:]):
            m.rod(x, y, .070, ES, 2, 6)
            m.rod(x, y, .095, 3, 0, 6)
        putar(m, q[-1], [.004, .05, .08], [-.75 - .3 * (j % 3), -.3, .02], ES, 2, garis=.015, n=6)
    putar(m, o, [.16, .12, .01], [1.8, 2.5, 3.2], ES, 2, garis=.02, n=6)


def tiang(m, o, d=1):
    m.rod(o, o + V(0, 4.2, 0), .075, CAT, ARANG, 9)
    m.rod(o, o + V(0, 4.2, 0), .105, 3, 0, 9)
    m.rod(o + V(0, 4.1, 0), o + V(-.85 * d, 4.1, 0), .05, CAT, ARANG, 7)
    lampion(m, o + V(-.80 * d, 3.55, 0), .32)
    bola(m, o + V(0, 4.28, 0), V(.20, .13, .20), SALJU_, eye3, .02, 0, 11, 7)
    bola(m, o + V(-.80 * d, 3.96, 0), V(.24, .10, .24), SALJU_, eye3, .02, 0, 11, 7)


def dunia(m):
    s = lambda *b: np.unique(np.concatenate([np.arange(a, c, d) for a, c, d in b]))
    kisi(m, s((-640, -120, 26), (-120, 120, 6), (120, 641, 26)), s((-700, -300, 25), (-300, -60, 8), (-60, 80, 5), (80, 401, 20)), bukit, TANAH_)
    rm = [(-1, -26), (1, -26.5), (-1, -16.5), (1, -17), (-1, -7), (1, -7.4), (-1, 2.6), (1, 2.4), (-1, 12.4), (1, 12), (-1, 22), (1, 22.4), (-1, 32), (1, 32), (-1, 42), (1, 42), (-1, 52), (1, 52)]
    for k, (d, z) in enumerate(rm):
        q = np.random.default_rng(140 + k).random(4)
        x = LJ + 4.6 - 1.4 * (abs(z + 6) > 14)
        rumah(m, V(d * x, 0, z), -d * pi / 2, 7.2 + .8 * q[0], 7.6, 5.2 + 2.2 * q[1], (4, 1, 7, 0, 5, 1, 2, 4, 6, 3)[k % 10], (3, 2, 4, 1, 0)[k % 5], k)
        gundukan(m, V(d * (x - 4.4), -.12, z + 2.6 * (q[2] - .5)), (1.0, .55, 2.2 + q[3]))
    for z, d in ((-11.8, -1), (-11.8, 1), (7.6, -1), (7.6, 1), (17.4, -1), (17.4, 1), (27, -1), (27, 1)):
        tiang(m, V(d * (LJ - 1.6), 0, z), d)
    air_mancur(m, V(-6.6, 0, -8.2))
    orang_salju(m, V(7.0, 0, 5.4), 1.0, -1.9)
    for o, h in ((V(-7.6, 0, 5.2), 5.2), (V(7.9, 0, -12.6), 5.6), (V(-8.0, 0, -21.6), 6.4), (V(7.8, 0, 17.2), 5.4), (V(-7.9, 0, 17.0), 6.0)):
        cemara(m, o, h, int(h * 7))
        gundukan(m, o + V(0, -.1, 0), (1.0, .32, 1.0))
    for o in (V(7.6, 0, -1.0), V(-7.8, 0, -1.4), V(7.6, 0, 9.4)):
        tong(m, o, 1.0)
        bola(m, o + V(0, 1.22, 0), V(.56, .20, .56), SALJU_, eye3, .03, 0, 15, 8)
    q = np.random.default_rng(3).random((4, 150))                               # hutan cemara di lereng
    for j in range(150):
        x, z = (26 + 170 * q[0, j]) * (1 if q[1, j] > .5 else -1), -46 - 230 * q[2, j]
        cemara(m, V(x, float(bukit(np.array(x), np.array(z))) - .3, z), 9 + 9 * q[3, j], j)
    for j, (x, z, r, h) in enumerate(((-190, -330, 150, 118), (205, -340, 150, 126), (-60, -470, 130, 96), (75, -480, 130, 92), (-370, -360, 150, 108), (390, -370, 160, 112), (-300, 250, 150, 90), (300, 260, 150, 96))):
        a = np.linspace(0, 2 * pi, 49)
        t = np.linspace(0, 1, 15)
        g = 1 + (.16 * np.sin(5 * a + j) + .10 * np.sin(9 * a + 2 * j) + .06 * np.sin(17 * a + j))[None] * (1 - t[:, None])
        w = np.stack((r * (1 - t[:, None]) ** 1.15 * g * np.sin(a), h * t[:, None] + 0 * a - 2, r * (1 - t[:, None]) ** 1.15 * g * np.cos(a)), 2)
        m.add(w + V(x, 0, z), GUNUNG_, 2, normals(w), np.stack((w[..., 0], np.broadcast_to(.45 + .55 * t[:, None], w.shape[:2]), w[..., 2]), 2))


# ------------------------------------------------------------ benda rajut
def miten(m, p, R, s, sisi=1, warna=MERAH, manset=KERTAS):
    """Sarung tangan rajut. R kolom: x ke ibu jari, y ke ujung jari, z telapak; p = pangkal telapak; s = besar tangan."""
    P = lambda x, y, z: p + s * (R @ V(x * sisi, y, z))
    putar(m, P(0, -.55, 0), s * np.array([.42, .52, .52, .44]), s * np.array([-.04, 0, .42, .46]), RAJUT, manset, R, .82, .06 * s, 21)
    putar(m, P(0, -.10, 0), s * np.array([.02, .46, .56, .66, .67, .56, .32, .02]), s * np.array([-.02, 0, .22, .62, 1.0, 1.34, 1.55, 1.60]), RAJUT, warna, R, .66, .06 * s, 23)
    bola(m, P(.60, .52, .04), s * V(.24, .44, .25), RAJUT, R @ roll(-.55 * sisi), .06 * s, warna, 15, 10)


def bola_wol(m, c, r, warna, R=eye3):
    bola(m, c, r, RAJUT, R, .03, warna, 17, 11)
    for a in (0, 1.05, 2.1):
        t = np.linspace(0, 2 * pi, 15)
        q = [c + R @ rot(a) @ tilt(.5) @ (1.02 * r * V(cos(x), sin(x), 0)) for x in t]
        for x, y in zip(q, q[1:]):
            m.rod(x, y, .035 * r + .008, RAJUT, warna, 5)


def lapak(m, o=WR, nama="MITTENS"):
    """Lapak kayu bertenda ungu milik Ratu Es sesudah kapok."""
    P = lambda x, y, z: o + V(x, y, z)
    kotak(m, P(0, .82, 0), (4.6, 1.64, 1.5), PAPAN_, COKELAT, eye3, .04)
    kotak(m, P(0, 1.70, .06), (4.9, .14, 1.86), CAT, 64, eye3, .03)
    for x in (-1.55, 0, 1.55):
        kotak(m, P(x, .84, .77), (1.30, 1.12, .06), CAT, (GAUN, LAVENDER, GAUN)[int(x > -1) + int(x > 1)], eye3, .024)
    for x in (-2.3, 2.3):
        for z in (-.70, .74):
            m.rod(P(x, 0, z), P(x, 4.90 if z < 0 else 4.50, z), .075, CAT, 64, 9)
            m.rod(P(x, 0, z), P(x, 4.91 if z < 0 else 4.51, z), .105, 3, 0, 9)
    y0, y1, z0, z1 = 5.05, 4.33, -1.0, 1.55
    xs = np.linspace(-2.75, 2.75, 3)
    q = np.array([[P(x, lerp(y0, y1, u) - .10 * sin(pi * u), lerp(z0, z1, u)) for x in xs] for u in np.linspace(0, 1, 5)])
    uv = np.array([[V(x, 0, 0) for x in xs] for u in range(5)])
    n = normals(q, False)
    if n[2, 1, 1] < 0:
        q, n, uv = q[:, ::-1], -n[:, ::-1], uv[:, ::-1]
    m.add(q, TENDA, GAUN, n, uv, False)
    m.add(q[:, ::-1] - .05 * n[:, ::-1], TENDA, GAUN, -n[:, ::-1], uv[:, ::-1], False)
    for j in range(11):
        x = -2.5 + .5 * j
        bola(m, P(x, y1 - .10, z1 + .02), V(.25, .20, .035), CAT, eye3, .028, GAUN if j % 2 == 0 else KERTAS, 13, 8)
    R = tilt(np.arctan2(y0 - y1, z1 - z0))
    kotak(m, P(0, .5 * (y0 + y1) + .12, .5 * (z0 + z1) - .1), (5.3, .22, 2.2), SALJU_, 0, R, .04)
    for x in (-2.75, 2.75):
        m.rod(P(x, y0, z0), P(x, y1, z1), .05, CAT, 64, 7)
    papan_teks(m, P(0, 5.57, .75), .72, nama, tilt(-.05))
    for x in (-1.6, 1.6):
        m.rod(P(x, 4.90, .75), P(x, 5.25, .75), .05, CAT, 64, 7)
    for d in (-1, 1):                                                          # jemuran sarung tangan di kedua sisi, tidak melintang di depan wajah
        a, b = P(2.3 * d, 3.62, .80), P(1.30 * d, 4.30, 1.10)
        t = np.linspace(0, 1, 7)
        g = [lerp(a, b, u) - V(0, .30 * 4 * u * (1 - u), 0) for u in t]
        for x, y in zip(g, g[1:]):
            m.rod(x, y, .018, 3, 0, 5)
        for j, u in enumerate((.22, .55)):
            c = lerp(a, b, u) - V(0, .30 * 4 * u * (1 - u), 0)
            miten(m, c - V(0, .20, 0), rot(.2 * (-1) ** j) @ roll(pi), .27, (-1) ** j, TOSCA if d < 0 else KUNING)
    for x, z, r, v in ((-1.9, .3, .27, TOSCA), (-1.45, .05, .24, KUNING), (1.9, .25, .28, MERAH), (1.42, .0, .22, HIJAU), (1.7, -.25, .24, JINGGA), (-1.75, -.25, .22, MERAHMUDA)):
        bola_wol(m, P(x, 1.77 + r, z), r, v, rot(x))


__all__ = [n for n in dir() if not n.startswith("__")]
