"""Dunia Part 9: arena langit para Valkyrie, laut awan, kuda bersayap, bulu, dan pedang cahaya."""
from functools import lru_cache
from math import cos, pi, sin

import numpy as np
from monster import *  # noqa: F401,F403
from monster import _bulu
from pejuang import *  # noqa: F401,F403
from pejuang import _arah, _bilah
from alam import *  # noqa: F401,F403
from shaolin import gumpalan
from benda import kuda, kotak, tanduk
from jepang import segi
from raja import lembar
from ninja import ABU, ARANG, BATA, BESI, CAT, EMAS, KERTAS, KREM, KUNING, MERAH, NAVY, PERAK, PIJAR, SAGE, UBAN, V, bola, eye3, lerp, putar, roll, rot, tilt, unit
from engine.core import ease

AWAN = 245
AR, JT, TK, SG = V(0, 0, 0), V(620, 420, 0), V(-640, 90, -200), V(640, 0, -640)   # arena, jatuh bebas, singgasana Pride, sungai
Y_AWAN = -27.0
SD = unit(V(-.30, .42, -.86))                                                  # arah matahari


def tiang_langit(m, c, h=9.0, s=1.0, puncak=0):
    """Tiang marmer berpucuk sayap emas."""
    putar(m, c, s * np.array([1.0, 1.0, .82, .82, .62, .56, .56, .80, .86, .86]), np.array([0, .4 * s, .45 * s, .8 * s, .9 * s, .5 * h, h - 1.0 * s, h - .5 * s, h - .45 * s, h]), CAT, KERTAS, garis=.06, n=19)
    for y in (.62 * s, h - .75 * s):
        putar(m, c + V(0, y, 0), s * np.array([.70, .76, .70]), [-.10 * s, 0, .10 * s], CAT, EMAS, garis=.03, n=19)
    if puncak == 0:
        bola(m, c + V(0, h + .55 * s, 0), s * V(.50, .55, .50), CAT, garis=.04, v=EMAS, n=15, b=10)
        N = unit(c * V(1, 0, 1)) if np.linalg.norm(c * V(1, 0, 1)) > 1 else V(0, 0, 1)
        X = np.cross(up_, N)
        for d in (-1, 1):
            for i in range(4):
                _bulu(m, c + V(0, h + .5 * s + .12 * i, 0) + .35 * s * d * X, unit(X * d * (.55 + .25 * i) + V(0, 1.0 - .22 * i, 0)), s * (1.9 - .30 * i), .20 * s, EMAS if i % 2 else KERTAS, .04)


up_ = V(0, 1, 0)


def pulau_batu(m, c, r, h, benih=0, hijau=True):
    """Pulau melayang: puncak datar, bawahnya meruncing."""
    q = np.random.default_rng(benih).random(8)
    a = np.linspace(0, 2 * pi, 33)
    t = np.linspace(0, 1, 9)
    R = .90 * r * np.interp(t, [0, .12, .35, .65, .88, 1], [.02, .22, .50, .80, 1.0, 1.0])
    g = 1 + .09 * np.sin(3 * a + 6 * q[0]) + .06 * np.sin(7 * a + 6 * q[1])
    from tokoh import normals
    p = np.stack((R[:, None] * g[None] * np.sin(a) + .10 * r * np.sin(5 * t + 6 * q[2])[:, None] * (1 - t)[:, None], -h * (1 - t)[:, None] + 0 * a[None], R[:, None] * g[None] * np.cos(a)), 2) + c
    n = normals(p)
    if (n[4] * (p[4] - c * V(1, 0, 1) - V(0, 0, 0))).sum() < 0:
        p = p[:, ::-1]
        n = normals(p)
    m.add(p, CAT, ABU, n)
    m.add(p + .10 * n, 3, n=n)
    bola(m, c + V(0, -.05 * r if hijau else -.105 * r, 0), V(r * 1.02, r * (.14 if hijau else .10), r * 1.02), CAT, garis=.08, v=SAGE if hijau else KERTAS, n=33, b=11)


def arena(m):
    """Lantai marmer bundar di atas awan; di belakangnya balai Valkyrie."""
    c = AR
    pulau_batu(m, c + V(0, -1.3, 0), 23.0, 30, 3, False)
    putar(m, c, [.1, 22.4, 23.2, 23.2, 22.6, 22.0, .1], [-1.9, -1.9, -1.5, -.32, -.10, -.02, -.02], CAT, KERTAS, garis=.09, n=73)
    for r0, r1, y, v in ((21.2, 20.4, .015, EMAS), (12.4, 12.0, .015, EMAS), (5.4, 5.1, .015, EMAS)):
        a = np.linspace(0, 2 * pi, 73)
        q = np.array([[c + V(r * sin(b), y, r * cos(b)) for b in a] for r in (r1, r0)])
        if np.cross(q[1, 0] - q[0, 0], q[0, 1] - q[0, 0])[1] < 0:
            q = q[:, ::-1]
        m.add(q, CAT, v, np.broadcast_to(up_, q.shape))
    for i in range(12):                                                        # lambang matahari: sinar emas dan biru
        a = 2 * pi * i / 12
        L, w = (11.6, .52) if i % 2 == 0 else (9.4, .34)
        D, X = V(sin(a), 0, cos(a)), V(cos(a), 0, -sin(a))
        q = np.array([c + 5.8 * D - w * X, c + 7.4 * D - 1.5 * w * X, c + L * D, c + 7.4 * D + 1.5 * w * X, c + 5.8 * D + w * X]) + V(0, .02, 0)
        q = q if np.cross(q[1] - q[0], q[2] - q[0])[1] > 0 else q[::-1]
        segi(m, q, CAT, EMAS if i % 2 == 0 else NAVY)
    for i in range(12):
        a = 2 * pi * (i + .5) / 12
        if cos(a) > .9 or cos(a) < -.9:
            continue
        tiang_langit(m, c + 21.3 * V(sin(a), 0, cos(a)), 8.6 + 1.2 * (i % 2), 1.05)
    o = c + V(0, 0, -31.0)                                                     # balai: tangga, deretan tiang, atap sayap
    pulau_batu(m, o + V(0, -.6, -2), 19.0, 26, 8, False)
    for i in range(6):
        kotak(m, o + V(0, .28 + .5 * i, 9.6 - 1.0 * i), (15 - .6 * i, .56, 1.6), CAT, KERTAS if i % 2 else KREM, garis=.04)
    kotak(m, o + V(0, 1.7, -4.2), (25, 3.3, 15.5), CAT, KERTAS, garis=.08)
    for x in (-10.2, -6.4, -2.9, 2.9, 6.4, 10.2):
        tiang_langit(m, o + V(x, 3.3, 1.9), 9.4, 1.0, 1)
    kotak(m, o + V(0, 8, -7.2), (20, 9.6, 6), CAT, UBAN, garis=.08)
    kotak(m, o + V(0, 7.6, -4.10), (4.8, 8.2, .3), CAT, NAVY, garis=.06)
    for d in (-1, 1):
        kotak(m, o + V(2.62 * d, 7.6, -4.0), (.42, 8.6, .5), CAT, EMAS, garis=.04)
    kotak(m, o + V(0, 13.2, -2.4), (25, 1.3, 13), CAT, EMAS, garis=.08)
    for z in (4.2,):                                                           # muka atap segitiga
        q = np.array([o + V(-13, 13.8, z), o + V(13, 13.8, z), o + V(0, 19.4, z)])
        segi(m, q, CAT, KERTAS, .10)
        for x, y in ((q[0], q[2]), (q[1], q[2]), (q[0], q[1])):
            m.rod(x, y, .42, CAT, EMAS, 8)
            m.rod(x, y, .50, 3, 0, 8)
    for d in (-1, 1):
        q = np.array([o + V(13 * d, 13.8, 4.2), o + V(0, 19.4, 4.2), o + V(0, 19.4, -9), o + V(13 * d, 13.8, -9)])
        segi(m, q if d > 0 else q[::-1], CAT, NAVY, .10)
        for i in range(8):                                                     # sayap raksasa di puncak balai
            _bulu(m, o + V((1.0 + .9 * i) * d, 18.2 - .35 * i, 3.4), unit(V((.35 + .16 * i) * d, 1.0 - .11 * i, .0)), 9.0 - .55 * i, .85, KERTAS if i % 2 else KREM, .09)
    bola(m, o + V(0, 16.2, 4.5), V(1.5, 1.5, .5), CAT, garis=.07, v=EMAS, n=19, b=11)
    bola(m, o + V(0, 16.2, 4.9), V(.95, .95, .35), PIJAR, garis=0, v=3, n=17, b=9)
    r = np.random.default_rng(5).random((5, 26))                               # pulau-pulau kecil dan menara di kejauhan
    for j in range(22):
        a = 2 * pi * (j + .7 * r[0, j]) / 22
        R = 52 + 120 * r[1, j]
        if cos(a) < -.86 and R < 110:
            R += 70
        p = c + V(R * sin(a), -14 + 30 * r[2, j], R * cos(a))
        s = 4 + 8 * r[3, j]
        pulau_batu(m, p, s, 1.7 * s, j + 20, j % 3 > 0)
        if j % 2 == 0:
            tiang_langit(m, p + V(.1 * s, .1 * s, 0), 6 + 5 * r[4, j], .9)
            tiang_langit(m, p + V(-.45 * s, .1 * s, .2 * s), 4 + 3 * r[4, j], .7)
        else:
            pinus_(m, p + V(.2 * s, .1 * s, 0), 3 + 3 * r[4, j], j)


def pinus_(m, c, h, j):
    from shaolin import pinus
    pinus(m, c, h, j)


def awan_diam(m, c, n=26, r0=40, r1=130, y=(-24, -14), s=(7, 15), benih=4):
    q = np.random.default_rng(benih).random((4, n))
    for j in range(n):
        a = 2 * pi * (j + q[0, j]) / n
        R = lerp(r0, r1, q[1, j])
        gumpalan(m, c + V(R * sin(a), lerp(y[0], y[1], q[2, j]), R * cos(a)), lerp(s[0], s[1], q[3, j]), j)


def langit9(m, T, pusat, cahaya=.0, gelap=0.0):
    """Langit di atas awan; gelap 0..1 = gerhana."""
    m.uniforms["glint"], m.uniforms["flash"], m.uniforms["burst"], m.uniforms["tm"] = float(gelap), cahaya, tuple(map(float, pusat)), T
    kubah(m, 9)


def sayap_lepas(m, o, R, d, L, kb, ch=0.0, n=12, warna=(KERTAS, KREM, EMAS), nyala_=3):
    """Satu sayap besar (kuda bersayap). R = sumbu badan, d = sisi, kb = kepak."""
    X = lambda a, z: R @ unit(V(cos(a) * d, sin(a), z))
    th = .35 + .75 * kb
    siku = o + .42 * L * X(th, .15)
    m.rod(o, siku, .055 * L, CAT, warna[0], 8)
    m.rod(o, siku, .055 * L + .04, 3, 0, 8)
    for i in range(n):
        u = i / (n - 1)
        a = th + .40 * (1 - u) - .30 * kb * u - .20 * u
        z = .10 - 1.7 * u * u
        e = X(a, z)
        p = lerp(siku, o, u)
        l = L * (1.02 - .42 * u)
        _bulu(m, p, e, l, .092 * L, warna[i % 2], .030)
        if ch > .03 and i % 2 == 0:
            m.rod(p + .15 * l * e + .04 * R[:, 1], p + .9 * l * e + .04 * R[:, 1], .035 * ch, PIJAR, nyala_, 5)
    for i in range(7):
        u = i / 6
        _bulu(m, lerp(siku, o, u) + .05 * L * R[:, 1], X(th + .1 - .25 * u, .05 - 1.5 * u * u), L * (.46 - .12 * u), .085 * L, (warna[2], warna[1])[i % 2], .024)


def putaran(yaw=0.0, angguk=0.0, guling=0.0):
    return rot(yaw) @ roll(guling) @ tilt(angguk)


def kudasayap(m, T, p, yaw, angguk=0.0, guling=0.0, s=1.25, fase=0.0, ch=0.0, badan=KERTAS):
    """Kuda bersayap yang berlari di udara. p = titik di bawah perutnya. Hasil: titik pelana dan sumbunya."""
    R = putaran(yaw, angguk, guling)
    f = 1.5 * T + fase
    P, _ = kuda(m, p, 0, s, f, 1.0, True, badan, R, .55)
    kb = sin(2 * pi * f + .6)
    for d in (-1, 1):
        sayap_lepas(m, P(.36 * d, 1.72, .30), R, d, 2.9 * s, kb, ch)
    return P(0, 1.86 + .10 * sin(2 * pi * f), -.05), R


def dudukkan(P, yaw, angguk, guling, s, hip=(0, 1.0, 0)):
    """Letak kaki tokoh supaya pinggulnya tepat di titik P."""
    c = V(0, 1.35, 0)
    return P - s * (putaran(yaw, angguk, guling) @ (V(*hip) - c) + c)


def sik(pinggul=(0, 1.30, 0), condong=(0, 0), puntir=0.0, kiL=(-.20, 0, .06), kiR=(.20, 0, -.06), kiri=(-.52, 1.40, .14), kanan=(.54, 1.40, .16), arah=(.12, .9, .3)):
    return np.array([*pinggul, *condong, puntir, *kiL, *kiR, *kiri, *kanan, *unit(V(*arah))], float)


TUNGGANG = sik((0, 1.0, 0), (.10, 0), 0, (-.52, .28, .22), (.52, .28, .22), (-.30, 1.35, .62), (.78, 2.05, .15), (.10, .95, -.10))
TUNGGANG2 = sik((0, 1.0, 0), (.18, 0), -.5, (-.52, .28, .22), (.52, .28, .22), (-.34, 1.30, .60), (.05, 1.55, 1.05), (-.75, .15, .65))
TUNGGANG0 = sik((0, 1.0, 0), (-.05, 0), .8, (-.52, .28, .22), (.52, .28, .22), (-.30, 1.30, .60), (.80, 2.35, -.25), (.35, .60, -.72))
LAYANG = sik((0, 1.30, 0), (.06, 0), .15, (-.18, -.04, -.22), (.20, .22, .02), (-.62, 1.55, .40), (.66, 1.45, .30), (.30, .55, .70))
TERJUN = sik((0, 1.30, 0), (0, 0), 0, (-.14, -.10, -.14), (.16, -.02, -.10), (-.50, 1.95, .35), (.34, 2.65, .30), (.0, 1, .12))
JATUH = sik((0, 1.30, 0), (-.30, .10), .2, (-.42, .42, .42), (.36, .66, .52), (-.95, 2.15, .45), (.95, 2.30, .35), (.6, .7, .3))
GANTUNG = sik((0, 1.30, 0), (.10, .05), .1, (-.12, -.06, -.10), (.18, .08, -.16), (-.60, 2.92, .16), (.62, 1.05, .20), (.2, -.9, .2))


def sosok_(m, T, n, p, yaw, angguk, guling, v, s=1.05, senjata=1.0, r=None, hembus=(0, -.2, -.8)):
    return sosok(m, T, n, p, yaw, v, s, angguk, guling, senjata, r, hembus)


def gema_awan(m, T, c, laju, n=34, r0=9.0, r1=46.0, tinggi=90.0, benih=3, s=(2.2, 7.0)):
    """Awan yang melesat ke atas melewati orang yang jatuh. laju = jarak tempuh jatuh (bukan kecepatan)."""
    q = np.random.default_rng(benih).random((5, n))
    for j in range(n):
        a = 2 * pi * q[0, j]
        R = lerp(r0, r1, q[1, j] ** .7)
        y = (q[2, j] * tinggi + laju) % tinggi - .5 * tinggi
        p = c + V(R * sin(a), y, R * cos(a))
        if np.linalg.norm(p - m.eye) > 7 + 1.6 * lerp(s[0], s[1], q[3, j]):
            gumpalan(m, p, lerp(s[0], s[1], q[3, j]) * min(1, 3.0 * (1 - abs(y) / (.5 * tinggi))) + .05, j)


def bulu_jatuh(m, T, c, r=6.0, n=26, h=10.0, laju=.10, benih=7, merah=0.0, naik=False, s=.42):
    """Bulu putih melayang turun, berayun."""
    q = np.random.default_rng(benih).random((6, n))
    u = (laju * T * (.7 + .6 * q[3]) + q[2]) % 1
    for j in range(n):
        y = h * (u[j] if naik else 1 - u[j])
        p = c + V(2 * r * (q[0, j] - .5) + .8 * sin(4 * u[j] * pi + 6 * q[4, j]), y, 2 * r * (q[1, j] - .5) + .6 * cos(4 * u[j] * pi + 5 * q[5, j]))
        if np.linalg.norm(p - m.eye) > 1.8:
            a = 5 * u[j] * pi + 6 * q[4, j]
            e = unit(V(cos(a), .35 * sin(1.7 * a), sin(a)))
            L = s * (.7 + .6 * q[5, j]) * min(1, 9 * u[j] * (1 - u[j]))
            if L > .05:
                _bulu(m, p, e, L, .15 * L, KERTAS if j % 3 else KREM, .010)
                if q[4, j] < merah:
                    _bulu(m, p + .62 * L * e, e, .42 * L, .11 * L, MERAH, .006)


__all__ = ['AR', 'JT', 'TK', 'SG', 'Y_AWAN', 'SD', 'tiang_langit', 'pulau_batu', 'arena', 'pinus_', 'awan_diam', 'langit9', 'sayap_lepas', 'putaran', 'kudasayap', 'dudukkan', 'sik', 'TUNGGANG', 'TUNGGANG2', 'TUNGGANG0', 'LAYANG', 'TERJUN', 'JATUH', 'GANTUNG', 'sosok_', 'gema_awan', 'bulu_jatuh']
