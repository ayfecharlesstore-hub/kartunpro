"""Kota batu merah di tepi ngarai, restoran, dapur, bukit yang jadi ngarai, dan benda-benda suit."""
from functools import lru_cache
from math import cos, exp, pi, sin

import numpy as np
import desa
from raksasa import *  # noqa: F401,F403
from raksasa import kapsul
from benda import Cetakan, asap, bara, kilau, kotak, tempel
from tokoh import *  # noqa: F401,F403
from tokoh import S, bola, putar
from engine.core import Mesh, V, align, ease, eye3, lerp, normals, roll, rot, roundmesh, tilt, unit, up

desa.KATA = ("DINER", "BANNED", "TIES", "JUNO", "ME", "0", "412", "409")
desa.TEKS = desa.JARAK.join(desa.KATA)
desa.letak.cache_clear()
papan_teks = desa.papan_teks
TANAH, METEOR, LANGIT0, BULAN_, ASPAL, SINAR, CATUR, BUSA, LEMBAR, PITA, PIRING = 260, 261, 262, 263, 264, 265, 268, 269, 270, 271, 272
DASAR = -70.0
DP, BK, LP = V(1000.0, 0, 0), V(0, 0, 1000.0), V(-1000.0, 0, 0)               # dapur, bukit, tempat tanah dilipat
RP = V(-6.0, 0, -4.5)                                                          # restoran di kota
TR = V(30.0, 0, -12.0)                                                         # lapangan di tepi ngarai


def bibir(x):
    """z tepi ngarai dekat."""
    return -13.0 + 1.6 * np.sin(x * .09) + .9 * np.sin(x * .23 + 1) - 16.0 * S(10, 16, x) * (1 - S(44, 50, x))


def seberang(x):
    return -158.0 + 5 * np.sin(x * .05 + 1) + 2.5 * np.sin(x * .13)


def tinggi(x, z):
    a, b = bibir(x), seberang(x)
    y = np.zeros(np.broadcast(x, z).shape)
    u = a - z                                                                  # masuk ke ngarai dari sisi dekat
    y = y + DASAR * (.34 * S(0, 1.6, u) + .30 * S(7, 9.5, u) + .36 * S(17, 21, u)) * (z > (a + b) / 2)
    u = z - b
    y = y + DASAR * (.30 * S(0, 2.0, u) + .34 * S(8, 11, u) + .36 * S(20, 25, u)) * (z <= (a + b) / 2)
    y = y + 1.6 * S(40, 90, z) * np.sin(x * .06) + 1.3 * S(-175, -230, z) * (np.sin(x * .05) + 1)
    return y


def kisi(m, x, z, f, k, v=0):
    X, Z = np.meshgrid(x, z)
    Y = f(X, Z)
    p = np.stack((X, Y, Z), 2)
    n = normals(p, False)
    if n[:, :, 1].mean() < 0:
        p, n = p[:, ::-1], normals(p[:, ::-1], False)
    m.add(p, k, v, n, p)


def rapat(*b):
    return np.unique(np.concatenate([np.arange(a, c, d) for a, c, d in b]))


def mesa(m, c, r, h, benih=0):
    q = np.random.default_rng(benih).random(3)
    putar(m, c, r * np.array([1.55, 1.25, 1.02, 1.0, .93, .92, .02]), h * np.array([-.06, .22, .34, .72, .76, .99, 1.0]), TANAH, 0, rot(6 * q[0]), .72 + .4 * q[1], 0.0, 23)


def kaktus(m, o, h=3.2, benih=0):
    q = np.random.default_rng(benih).random(4)
    A = rot(6 * q[0])
    r = .13 * h
    kapsul(m, o + V(0, .02, 0), o + V(0, h, 0), r, r * .92, (CAT, SAGE if q[3] < .5 else HIJAU), .035)
    for d in (-1, 1):
        y = h * (.36 + .2 * q[1 + (d > 0)])
        a, b, c = o + V(0, y, 0), o + A @ V(d * .30 * h, y + .02 * h, 0), o + A @ V(d * .32 * h, y + (.24 + .12 * q[2]) * h, 0)
        kapsul(m, a, b, r * .62, r * .62, (CAT, SAGE if q[3] < .5 else HIJAU), .03)
        kapsul(m, b, c, r * .62, r * .55, (CAT, SAGE if q[3] < .5 else HIJAU), .03)


def jendela(m, c, w, h, R=eye3):
    kotak(m, c, (w + .24, h + .24, .12), CAT, KERTAS, R, .03)
    m.box(c + R @ V(0, 0, .06), (w, h, .06), KACA, 0, R)


def toko(m, o, w=8.0, h=4.6, d=6.0, warna=BATA, yaw=0.0, benih=0, atap=TOSCA):
    """Bangunan kota gurun dengan muka palsu."""
    R = rot(yaw)
    P = lambda x, y, z: o + R @ V(x, y, z)
    kotak(m, P(0, h / 2, 0), (w, h, d), CAT, warna, R, .05)
    kotak(m, P(0, h + .7, d / 2 - .1), (w + .5, 2.3, .35), CAT, atap, R, .05)
    kotak(m, P(0, h + 1.95, d / 2 - .1), (w + .8, .24, .5), CAT, KERTAS, R, .03)
    kotak(m, P(-.05 * w, 1.35, d / 2 + .04), (1.45, 2.7, .12), CAT, COKELAT, R, .03)
    for x in (-.34, .28):
        jendela(m, P(x * w, 1.9, d / 2 + .06), .24 * w, 1.6, R)
    kotak(m, P(0, 3.55, d / 2 + .75), (w + .1, .14, 1.6), CAT, (MERAH, KUNING, LANGIT)[benih % 3], R @ tilt(.18), .03)
    for x in (-.47, .47):
        m.rod(P(x * w, 0, d / 2 + 1.35), P(x * w, 3.4, d / 2 + 1.35), .09, CAT, KERTAS, 9)


def menara_air(m, o):
    for a in range(4):
        t = pi / 4 + a * pi / 2
        m.rod(o + V(2.1 * sin(t), 0, 2.1 * cos(t)), o + V(1.5 * sin(t), 9, 1.5 * cos(t)), .17, CAT, COKELAT, 8)
    putar(m, o, [.02, 2.6, 2.7, 2.7, 2.6, 2.9, .05], [9, 9, 9.2, 13.2, 13.4, 13.4, 15.6], CAT, GENTENG, garis=.06, n=25)
    for y in (10.2, 12.2):
        putar(m, o, [2.7, 2.78, 2.78, 2.7], [y, y + .02, y + .26, y + .28], CAT, ARANG, garis=0, n=25)


def dinding_restoran(m, o, R=eye3, isi=True):
    """Restoran tanpa atap (atapnya digambar terpisah)."""
    P = lambda x, y, z: o + R @ V(x, y, z)
    for c, u in (((-6.8, 2.1, 0), (.4, 4.2, 9)), ((6.8, 2.1, 0), (.4, 4.2, 9)), ((0, 2.1, -4.3), (14, 4.2, .4)), ((-4.6, .7, 4.3), (4.8, 1.4, .4)), ((4.6, .7, 4.3), (4.8, 1.4, .4)), ((0, 3.75, 4.3), (14, .9, .4)), ((-6.6, 2.1, 4.3), (.8, 4.2, .42)), ((6.6, 2.1, 4.3), (.8, 4.2, .42)), ((-1.9, 2.1, 4.3), (.6, 4.2, .42)), ((1.9, 2.1, 4.3), (.6, 4.2, .42))):
        kotak(m, P(*c), u, CAT, MINT, R, .05)
    for y in (.45, 1.0):
        kotak(m, P(0, y, 4.42), (14.1, .16, .3), CAT, MERAH, R, 0)
    for x in (-4.3, 4.3):
        m.box(P(x, 2.35, 4.3), (4.0, 1.9, .10), KACA, 0, R)
    m.box(P(0, .03, 0), (13.6, .06, 8.6), CATUR, 0, R)
    kotak(m, P(0, 1.3, 4.35), (3.0, 2.6, .10), CAT, JINGGA, R, .03)
    if isi:
        kotak(m, P(-1, .75, -1.2), (9, 1.5, 1.2), CAT, MERAH, R, .04)
        kotak(m, P(-1, 1.56, -1.2), (9.3, .14, 1.5), CAT, KERTAS, R, .03)
        for x in (-4.5, -2.5, -.5, 1.5):
            m.rod(P(x, 0, .4), P(x, .9, .4), .09, CAT, PERAK, 8)
            putar(m, P(x, .9, .4), [.02, .42, .44, .02], [0, .02, .20, .22], CAT, MERAH, R, garis=.03, n=17)


def atap_restoran(m, o, R=eye3, s=1.0):
    P = lambda x, y, z: o + s * (R @ V(x, y, z))
    for c, u, v in (((0, 0, 0), (14.8, .5, 10), MERAH), ((0, .38, 0), (14.2, .3, 9.4), KERTAS), ((0, -.30, 0), (14.0, .14, 9.2), KERTAS)):
        kotak(m, P(*c), s * np.array(u), CAT, v, R, .05)
    m.rod(P(-3.2, .5, 3.6), P(-3.2, 3.4, 3.6), .14 * s, CAT, PERAK, 8)
    m.rod(P(3.2, .5, 3.6), P(3.2, 3.4, 3.6), .14 * s, CAT, PERAK, 8)
    if s == 1.0:
        papan_teks(m, P(0, 3.2, 3.7), 2.2, "DINER", R)


def mobil(m, o, yaw=0.0, warna=MERAHMUDA, peyok=0.0, R=None):
    """Mobil terbuka bu wali kota; peyok 1 = gepeng."""
    R = rot(yaw) if R is None else R
    h = 1 - .62 * peyok
    P = lambda x, y, z: o + R @ V(x, y * h, z)
    kotak(m, P(0, .95, 0), (2.5, .85 * h, 6.2), CAT, warna, R, .05)
    kotak(m, P(0, 1.42, -2.2), (2.35, .30 * h, 1.7), CAT, warna, R, .04)
    kotak(m, P(0, 1.42, 2.0), (2.35, .26 * h, 2.0), CAT, warna, R, .04)
    m.box(P(0, 1.42, -.1), (2.0, .16, 2.2), CAT, JUBAH_MERAH, R)
    kotak(m, P(0, 1.75, .95), (2.2, .75 * h, .08), KACA, 0, R @ tilt(-.35), .03)
    for d in (-1, 1):
        kotak(m, P(1.12 * d, 1.75, -2.75), (.10, .6 * h, 1.0), CAT, warna, R, .03)
        for z in (-1.95, 1.95):
            c = P(1.25 * d, .55, z)
            m.rod(c - R @ V(.18, 0, 0), c + R @ V(.18, 0, 0), .55, CAT, ARANG, 19)
            m.rod(c - R @ V(.20, 0, 0), c + R @ V(.20, 0, 0), .32, CAT, KERTAS, 15)
        bola(m, P(.85 * d, 1.05, 3.10), V(.22, .22, .10), CAT, R, .03, KUNING, 13, 9)
    kotak(m, P(0, .70, 3.15), (2.6, .22, .22), CAT, PERAK, R, .03)


def bangku_putar(m, c):
    m.rod(c, c + V(0, 1.0, 0), .10, CAT, PERAK, 9)
    putar(m, c, [.02, .46, .48, .02], [0, .01, .06, .08], CAT, PERAK, garis=.03, n=19)
    putar(m, c, [.02, .52, .56, .54, .02], [1.0, 1.0, 1.08, 1.26, 1.28], CAT, KUNING, garis=.035, n=21)


def pagar_ngarai(m, x0, x1, z):
    for x in np.arange(x0, x1 + .1, 2.6):
        m.rod(V(x, 0, z), V(x, 1.35, z), .11, CAT, KERTAS, 8)
        m.rod(V(x, 0, z), V(x, 1.37, z), .145, 3, 0, 8)
    for y in (.65, 1.2):
        m.rod(V(x0, y, z), V(x1, y, z), .07, CAT, KERTAS, 7)


def kota(m):
    x = rapat((-420, -120, 12), (-120, -20, 3), (-20, 66, 1.0), (66, 150, 3), (150, 421, 12))
    z = rapat((-420, -190, 14), (-190, -128, 1.3), (-128, -56, 6), (-56, -8, .8), (-8, 40, 3), (40, 200, 10), (200, 421, 30))
    kisi(m, x, z, tinggi, TANAH)
    for j, (x_, z_, r, h) in enumerate(((-95, -240, 26, 46), (-30, -300, 34, 62), (70, -262, 24, 40), (140, -330, 44, 74), (-190, -300, 50, 58), (215, -250, 30, 44), (120, 170, 34, 50), (-60, 210, 40, 44), (20, 260, 46, 70), (-170, 90, 30, 40), (200, 60, 34, 52))):
        mesa(m, V(x_, 0, z_), r, h, j)
    for j, (x_, w, h, v, a) in enumerate(((-46, 9, 5.0, BATA, TOSCA), (-34, 8, 4.2, KREM, GENTENG), (-22.5, 8.5, 5.4, LANGIT, MERAH), (56, 9, 4.6, KUNING, UNGU), (67, 8, 5.2, MERAHMUDA, TOSCA), (79, 9, 4.4, KREM, BATA))):
        toko(m, V(x_, 0, 3.5), w, h, 6, v, 0, j, a)
    for j, (x_, w, h, v, a) in enumerate(((-40, 9, 4.6, JINGGA, NAVY), (-27, 9, 5.2, MINT, MERAH), (-13, 9, 4.4, KREM, HIJAU), (1, 8, 5.4, BATA, KERTAS), (52, 9, 5.0, LAVENDER, GENTENG), (66, 9, 4.6, KREM, MERAH))):
        toko(m, V(x_, 0, 23.5), w, h, 6, v, pi, j, a)
    dinding_restoran(m, RP)
    menara_air(m, V(52, 0, -4))
    pagar_ngarai(m, 17.5, 42.5, -28.2)
    for j, (x_, z_) in enumerate(((13, -3), (47, -9), (-3, 19.4), (46, 21), (-18, -6), (-30, -8), (60, -8), (75, -9), (-52, -5), (90, 3), (27, 40), (38, 52), (-8, 44), (10, 60))):
        kaktus(m, V(x_, 0, z_), 2.6 + 1.6 * ((j * .37) % 1), j)
    for j, (x_, z_) in enumerate(((20, -172), (44, -176), (2, -170), (66, -180), (-20, -178), (90, -172))):
        kaktus(m, V(x_, 0, z_), 5 + 2 * ((j * .37) % 1), 30 + j)


def dapur(m):
    """Bagian dalam restoran: dapur cuci piring."""
    P = lambda x, y, z: DP + V(x, y, z)
    m.box(P(0, -.03, 2), (18, .06, 18), CATUR, 0)
    for y0, y1, v in ((0, 2.2, TOSCA), (2.2, 2.45, KERTAS), (2.45, 7.0, KREM)):
        m.box(P(0, (y0 + y1) / 2, -4.0), (18, y1 - y0, .4), CAT, v)
        for d in (-1, 1):
            m.box(P(8.0 * d, (y0 + y1) / 2, 2), (.4, y1 - y0, 14), CAT, v)
    jendela(m, P(0.0, 4.2, -3.75), 4.2, 2.2)
    for x in (-5.6, 5.6):                                                      # rak piring
        for y in (3.6, 5.0):
            kotak(m, P(x, y, -3.4), (3.4, .12, .9), CAT, COKELAT, garis=.03)
            for j in range(5):
                putar(m, P(x - 1.2 + .6 * j, y + .45, -3.4), [.02, .36, .40, .02], [-.03, 0, .05, .06], PIRING, 0, roll(pi / 2 - .15), garis=.02, n=19)


def wastafel(m, c, busa=1.0, T=0.0):
    kotak(m, c + V(0, .62, 0), (4.6, 1.24, 1.25), CAT, PERAK, garis=.05)
    m.box(c + V(0, 1.25, 0), (4.2, .06, .95), CAT, ABU)
    m.rod(c + V(0, 1.2, -.55), c + V(0, 2.35, -.55), .07, CAT, KROM_, 8)
    m.rod(c + V(0, 2.35, -.55), c + V(0, 2.30, -.05), .07, CAT, KROM_, 8)
    q = np.random.default_rng(3).random((4, 46))
    for j in range(46):
        r = (.14 + .20 * q[2, j]) * busa
        bola(m, c + V(-1.95 + 3.9 * q[0, j], 1.28 + .10 * q[3, j] + .02 * sin(3 * T + j), -.38 + .80 * q[1, j]), r, BUSA, garis=.018, n=13, b=9)


KROM_ = PERAK


def piring(m, c, R=eye3, s=.5, kotor=0.0):
    r, h = np.array([.02, .50, .72, .98, 1.0, .74, .40, .02]), np.array([.05, .05, .08, .20, .16, .02, -.02, -.02])
    from engine.core import lathe
    q = lathe(r[::-1], h[::-1], 37)
    p = s * q @ R.T + c
    n = normals(p)
    m.add(p, PIRING, kotor, n, q)
    m.add(p + .022 * n, 3, n=n)


def tumpuk(m, c, n, benih=0, s=.5):
    q = np.random.default_rng(benih).random((3, n))
    for j in range(n):
        piring(m, c + V(.09 * (q[0, j] - .5) + .10 * sin(.5 * j), .125 * j, .09 * (q[1, j] - .5)), tilt(.07 * (q[2, j] - .5)), s, 0)


# ------------------------------------------------------------ batu, bulan, kertas, gunting
@lru_cache(None)
def _batu(benih):
    q = roundmesh(41, 27)
    g = np.random.default_rng(benih).random((9, 4))
    r = np.ones(q.shape[:2])
    for a in g:
        d = unit(a[:3] - .5)
        r = np.minimum(r, (.80 + .16 * a[3]) / np.maximum(.05, q @ d))
    r = r * (1 + .05 * np.sin(7 * q[:, :, 0] + 2) * np.sin(6 * q[:, :, 1] + benih))
    return q * r[..., None]


def batu(m, c, r, R=eye3, panas=0.0, benih=0, garis=.035):
    if r < .01:
        return
    q = _batu(benih)
    p = r * q @ R.T + c
    n = normals(p)
    if (n * (p - c)).sum() < 0:
        n = -n
    m.add(p, METEOR, panas, n, q * 2.2)
    m.add(p + garis * r ** .55 * n, 3, n=n)


def meteor(m, T, c, r, arah, panas=1.0, benih=0, ekor=1.0):
    """Batu membara dengan ekor api. arah = arah geraknya."""
    c, arah = np.asarray(c, float), unit(np.asarray(arah, float))
    batu(m, c, r, rot(2.1 * T) @ tilt(2.7 * T), panas, benih)
    if ekor > .02:
        A = align(-arah)
        n = 26
        q = np.random.default_rng(benih + 50).random((4, n))
        for j in range(n):
            u = (q[0, j] + 1.6 * T) % 1
            a = 6.28 * q[1, j]
            p = c + r * (A @ V((1.0 - .75 * u) * sin(a), -.35 + 4.2 * u * ekor, (1.0 - .75 * u) * cos(a)))
            nyala(m, p, r * (.62 * (1 - u) + .08), T, j, tuple(-1.4 * arah), 1.1, 0)


def bulan(m, c, r, R=eye3, setengah=0.0, serpih_=0.0, T=0.0):
    """setengah 1 = belahan kanan hilang."""
    q = roundmesh(61, 41)
    f = lambda Y, Z: .02 + .09 * np.sin(6.0 * Y + 1) + .06 * np.sin(10.0 * Z + 5 * Y) + .05 * np.sin(17 * Y + 3)
    p = q.copy()
    if setengah > .5:
        x = np.minimum(q[:, :, 0], f(q[:, :, 1], q[:, :, 2]))
        dalam = q[:, :, 0] > x + 1e-6
        p[:, :, 0] = x
        n = unit(q @ R.T)
        P = r * p @ R.T + c
        m.add(P, BULAN_, 0, n, q)
        t = np.linspace(-1, 1, 41)
        s_ = np.linspace(0, 1, 21)
        # muka patahan
        a = np.linspace(0, 2 * pi, 61)
        yy, zz = s_[:, None] * np.sin(a)[None], s_[:, None] * np.cos(a)[None]
        xx = f(yy, zz)
        b = np.sqrt(np.maximum(0, 1 - np.minimum(1, xx) ** 2))
        F = np.stack((xx + .006, yy * b, zz * b), 2)
        PF = r * F @ R.T + c
        nn = normals(PF, False)
        if (nn @ (R @ V(1, 0, 0))).mean() < 0:
            PF, F, nn = PF[:, ::-1], F[:, ::-1], normals(PF[:, ::-1], False)
        m.add(PF, BULAN_, 1, nn, F)
    else:
        m.add(r * q @ R.T + c, BULAN_, 0, q @ R.T, q)


JARING = 9.4                                                                   # sisi keping aspal


def kado(m, c, u, T, pita=1.0, isi=True, R=eye3):
    """Aspal berbentuk jaring kubus melipat membungkus meteor. u = 0 rata di tanah, 1 tertutup."""
    L = JARING
    u1, u2 = ease(0, .72, u), ease(.50, 1.0, u)
    P = lambda q: c + R @ np.asarray(q, float)

    def keping(o, R_, v=1):
        R2 = R @ R_
        q = np.array([[[x * L / 2, 0, z * L / 2] for z in (-1, 1)] for x in (-1, 1)])
        for y, n, w in ((.14, 1, 2.0), (-.14, -1, float(v))):                   # dalam tanah, luar aspal bergaris
            p = (q + V(0, y, 0)) @ R2.T + P(o)
            nn = np.broadcast_to(R2 @ V(0, n, 0), p.shape)
            m.add(p[:, ::-1] if n < 0 else p, ASPAL, w, nn, q[:, ::-1] if n < 0 else q)
        m.box(P(o), (L + .10, .34, L + .10), 3, 0, R2)
        m.box(P(o), (L, .26, L), CAT, ARANG, R2)
    a = u1 * pi / 2
    keping(V(0, .16, 0), eye3)
    for d in (-1, 1):
        keping(V(0, .16 + L / 2 * sin(a), d * (L / 2 + L / 2 * cos(a))), tilt(-d * a), 1)
        keping(V(d * (L / 2 + L / 2 * cos(a)), .16 + L / 2 * sin(a), 0), roll(d * a) @ rot(pi / 2), 1)
    # tutup: tersambung ke keping belakang
    b = u2 * pi / 2
    e = V(0, .16 + L * sin(a), -(L / 2 + L * cos(a)))                          # tepi atas keping belakang
    arah = V(0, sin(a + b), -cos(a + b))
    keping(e + L / 2 * arah, tilt(a + b), 1)
    if pita > .01:
        s = pita
        t = P(V(0, L + .5, 0))
        for d in (-1, 1):                                                      # pita besar
            for v, k in ((0, 1.0),):
                bola(m, t + R @ V(1.9 * d * s, 1.0 * s, 0), s * V(1.75, .95, .85), PITA, R @ roll(.38 * d), .09, 0, 23, 15)
                bola(m, t + R @ V(1.9 * d * s, 1.0 * s, .55 * s), s * V(.95, .42, .45), CAT, R @ roll(.38 * d), 0, TINTA, 15, 9)
            kapsul(m, t + V(0, .3, 0), t + R @ V(2.3 * d * s, -.1, 1.9 * s), .34 * s, .42 * s, (PITA, 0), .07)
        bola(m, t + V(0, .85 * s, 0), s * .85, PITA, garis=.09, v=0, n=19, b=13)
    if pita > .01:
        for d in (-1, 1):                                                      # pita melingkar
            for q, u_ in (((d * (L / 2 + .2), L / 2 + .1, 0), (.14, L + .3, 1.0)), ((0, L / 2 + .1, d * (L / 2 + .2)), (1.0, L + .3, .14))):
                m.box(P(q), u_, PITA, 0, R)
        m.box(P((0, L + .36, 0)), (L + .5, .12, 1.0), PITA, 0, R)
        m.box(P((0, L + .37, 0)), (1.0, .12, L + .5), PITA, 0, R)


def gunting_cahaya(m, c, R, L, buka, kuat=1.0):
    """Dua bilah cahaya. R kolom: x = arah buka, y = arah potong, z = sumbu engsel. buka radian."""
    if kuat <= .02:
        return
    for d in (-1, 1):
        a = d * buka / 2
        u, w = R @ V(sin(a), cos(a), 0), R @ V(cos(a), -sin(a), 0)
        z = R @ V(0, 0, 1)
        n = 9
        t = np.linspace(0, 1, n)
        lb = L * .055 * kuat * np.where(t > .55, (1 - t) / .45, 1) + .003 * L
        p = c + (t * L)[:, None] * u + .012 * L * d * z
        for f in (-1, 1):
            q = np.stack((p - d * .012 * L * w, p + d * lb[:, None] * w), 1)
            nn = np.broadcast_to(f * z, q.shape)
            ok = np.cross(q[1, 0] - q[0, 0], q[0, 1] - q[0, 0]) @ (f * z) > 0
            uv = np.stack((np.broadcast_to(np.array([[0., 1.]]), (n, 2)), np.broadcast_to((t * 6)[:, None], (n, 2)), np.zeros((n, 2))), 2)
            m.add(q[:, ::-1] if ok else q, SINAR, kuat, nn, uv, False)
        # gagang: cincin
        s = np.linspace(0, 2 * pi, 21)
        g = c - .20 * L * u + d * 0 * w
        k = [g + .075 * L * (cos(x) * w + 1.3 * sin(x) * u) for x in s]
        for x, y in zip(k, k[1:]):
            m.rod(x, y, .014 * L * kuat, SINAR, kuat, 6)
        m.rod(c, c - .11 * L * u, .02 * L * kuat, SINAR, kuat, 6)
    bola(m, c, .032 * L * kuat, SINAR, garis=0, v=1)


def papan_larangan(m, o, yaw=0.0, naik=1.0):
    """Papan larangan suit: tiga tangan dicoret."""
    R = rot(yaw)
    P = lambda x, y, z: o + R @ V(x, y, z)
    for x in (-1.7, 1.7):
        m.rod(P(x, -1, 0), P(x, 2.2, 0), .13, CAT, COKELAT, 9)
    kotak(m, P(0, 3.55, 0), (6.0, 3.5, .22), CAT, KERTAS, R, .06)
    kotak(m, P(0, 3.55, .06), (5.6, 3.1, .20), CAT, KREM, R, 0)
    for j, n in enumerate(("batu", "kertas", "gunting")):
        q = P(-1.75 + 1.75 * j, 3.42, .30)
        tangan_suit(m, q, R @ rot(pi) if n != "batu" else R @ rot(pi), .56, n, (CAT, JINGGA), -1 if j else 1, .09)
    papan_teks(m, P(0, 4.72, .22), .62, "BANNED", R)
    s = np.linspace(0, 2 * pi, 41)
    for x, y in zip(s, s[1:]):
        m.rod(P(2.55 * cos(x), 3.65 + 1.32 * sin(x), .62), P(2.55 * cos(y), 3.65 + 1.32 * sin(y), .62), .13, CAT, MERAH, 7)
    m.rod(P(-1.85, 2.72, .64), P(1.85, 4.58, .64), .13, CAT, MERAH, 8)


def langit_(m, v=0):
    q = roundmesh(49, 25)
    m.add(m.eye + 700 * q, LANGIT0, v, -q, q)


__all__ = [n for n in dir() if not n.startswith("__")]
