"""Benda cerita I'm the Loudest Ninja in the World: hutan bambu, desa di pucuk, gong raksasa, prajurit bayangan, The Hush, dan cincin gema."""

from functools import lru_cache
from math import cos, pi, sin

import numpy as np
from jepang import *  # noqa: F401,F403
from jepang import cetak, segi, tempelkan
from benda import CAT, MATA, PIJAR, Cetakan, asap, bara, gelombang, kilau, kotak, percik, tempel
from tokoh import *  # noqa: F401,F403
from tokoh import S, bola, putar, tabung
from engine.core import Mesh, V, align, ease, eye3, lathe, lerp, normals, roll, rot, roundmesh, tilt, unit, up

BAMBU, KABUT_, GONG_, HUTAN, LANTAI_, BAYANG, STADION, MALAM_, JUBAH_H, HUSH, GEMA, AIR = 200, 201, 202, 203, 204, 205, 207, 208, 209, 210, 211, 212


# ------------------------------------------------------------ bambu
@lru_cache(None)
def bambu(jenis, warna):
    """Satu batang bambu utuh setinggi 46 dengan ranting daun; jenis = benih lengkungnya."""
    r = np.random.default_rng(jenis).random((8, 40))

    def g(m):
        y = np.arange(0, 47, 1.55)
        x = np.stack((1.6 * np.sin(0.035 * y + 6 * r[0, 0]) * y / 46, y, 1.6 * np.cos(0.030 * y + 6 * r[0, 1]) * y / 46), 1)
        x = x - x[0] * V(1, 0, 1)
        R = 0.62 * (1 - 0.50 * y / 46)
        a = np.linspace(0, 2 * pi, 10)
        d = np.stack((np.sin(a), 0 * a, np.cos(a)), 1)
        p = x[:, None] + R[:, None, None] * d[None]
        q = np.stack(np.broadcast_arrays(a[None], y[:, None], 0.0), 2)
        n = np.broadcast_to(d[None], p.shape)
        m.add(p, BAMBU, warna, n, q)
        m.add(p + 0.07 * n, 3, n=n)
        for j in range(11):                                                    # daun
            t = 12 + 34 * (j + r[1, j]) / 11
            c = np.array([np.interp(t, y, x[:, i]) for i in range(3)])
            b = 6.3 * r[2, j]
            u = unit(V(sin(b), 0.35, cos(b)))
            L = 2.2 + 2.0 * r[3, j]
            m.rod(c, c + u * L, 0.05, BAMBU, warna, 4)
            for k in range(6):
                e = unit(u + V(1.3 * (r[4, j + k] - 0.5), -0.55 - 0.5 * r[5, j + k], 1.3 * (r[6, j + k] - 0.5)))
                s = unit(np.cross(e, up))
                o = c + u * L * (0.45 + 0.11 * k)
                w = 1.5 + 0.8 * r[7, j + k]
                z = np.array([[o, o], [o + 0.45 * w * e - 0.20 * s, o + 0.45 * w * e + 0.20 * s], [o + w * e, o + w * e]])
                N = unit(np.cross(s, e))
                N = N if N[1] > 0 else -N
                h = (HIJAU, EK, SAGE)[(j + k) % 3]
                m.add(z, CAT, h, np.broadcast_to(N, z.shape))
                m.add(z[:, ::-1], CAT, h, np.broadcast_to(N, z.shape))
    return Cetakan(g)


def rumpun(m, p, benih=0, s=1.0, y=0.0, jauh=False):
    """Banyak bambu sekaligus."""
    p = np.atleast_2d(p)
    r = np.random.default_rng(benih).random((3, len(p)))
    for j in range(3):
        i = np.floor(3 * r[0]).astype(int) == j
        if i.any():
            bambu(j + 1, 2 if jauh else (0, 0, 1)[j]).taruh(m, p[i] + V(0, y, 0), 6.28 * r[1][i], s * (0.85 + 0.4 * r[2][i]))


def cincin_letak(n, r0, r1, benih, a0=0.0, a1=2 * pi):
    r = np.random.default_rng(benih).random((2, n))
    a, R = a0 + (a1 - a0) * (np.arange(n) + 0.8 * r[0]) / n, r0 + (r1 - r0) * r[1] ** 0.8
    return np.stack((R * np.sin(a), 0 * a, R * np.cos(a)), 1)


def lampion_(m, c, s=1.0, nyala_=True, warna=JINGGA):
    m.rod(c, c + V(0, 0.55 * s, 0), 0.02 * s, CAT, COKELAT, 5)
    putar(m, c - V(0, 0.42 * s, 0), s * np.array([0.02, 0.17, 0.30, 0.34, 0.30, 0.17, 0.02]), s * np.array([-0.02, 0.0, 0.12, 0.30, 0.48, 0.60, 0.62]), PIJAR if nyala_ else CAT, 3 if nyala_ else warna, garis=0.022 * s, n=15)
    for y in (-0.42, 0.18):
        putar(m, c + V(0, y * s, 0), s * np.array([0.02, 0.19, 0.19, 0.02]), s * np.array([-0.04, -0.03, 0.03, 0.04]), CAT, ARANG, garis=0, n=11)


def panggung(m, c, r, tiang=True):
    """Lantai papan bundar di sekeliling batang bambu raksasa."""
    putar(m, c, [0.02, r, r + 0.12, r + 0.12, r - 0.3, 0.02], [0.0, 0.0, -0.10, -0.42, -0.60, -0.62][::1], LANTAI_, 0, garis=0.05, n=41) if False else None
    a = np.linspace(0, 2 * pi, 49)[None]
    rr, y = np.array([0.02, 0.35 * r, 0.7 * r, r, r + 0.1, r + 0.1, 0.8 * r, 0.02])[:, None], np.array([0, 0, 0, 0, -0.06, -0.45, -0.7, -0.75])[:, None]
    p = np.stack((rr * np.sin(a), y + 0 * a, rr * np.cos(a)), 2) + c
    n = normals(p)
    if n[1, 0, 1] < 0:
        p, n = p[:, ::-1], normals(p[:, ::-1])
    n = np.array(n)
    n[:4] = up
    m.add(p, LANTAI_, 0, n)
    m.add(p + 0.05 * np.where(n == up, 0, n), 3, n=n) if False else None
    for j in range(24):                                                        # pagar tali
        b, d = 2 * pi * j / 24, 2 * pi * (j + 1) / 24
        P = lambda x, h: c + V((r - 0.25) * sin(x), h, (r - 0.25) * cos(x))
        if j % 6 != 0:
            m.rod(P(b, 0), P(b, 0.95), 0.05, CAT, COKELAT, 6)
        if j % 6 != 0 and (j + 1) % 6 != 0:
            m.rod(P(b, 0.85), (P(b, 0.62) + P(d, 0.62)) / 2, 0.028, CAT, KHEKI, 5)
            m.rod((P(b, 0.62) + P(d, 0.62)) / 2, P(d, 0.85), 0.028, CAT, KHEKI, 5)
    for j in range(8):
        b = 2 * pi * j / 8
        m.rod(c + V(0.9 * r * sin(b), -0.6, 0.9 * r * cos(b)), c + V(0, -4.5, 0), 0.12, CAT, COKELAT, 6)


def pondok(m, c, s=1.0, yaw=0.0, lampu=True):
    """Pondok bundar beratap jerami."""
    A = rot(yaw)
    P = lambda x, y, z: c + s * (A @ V(x, y, z))
    putar(m, c, s * np.array([2.0, 2.05, 2.05, 2.0]), s * np.array([0, 0.1, 2.5, 2.6]), CAT, KREM, A, garis=0.04, n=25)
    for j in range(10):
        a = 2 * pi * (j + 0.5) / 10
        m.rod(P(2.08 * sin(a), 0, 2.08 * cos(a)), P(2.08 * sin(a), 2.6, 2.08 * cos(a)), 0.085 * s, BAMBU, 1, 7)
    t = np.linspace(0, 1, 9)
    r_, h_ = s * (3.3 * (1 - t) ** 0.85 + 0.02), s * (2.2 + 2.9 * t**0.9)
    a = np.linspace(0, 2 * pi, 33)[None]
    q = np.stack((r_[:, None] * np.sin(a), h_[:, None] + 0 * a, r_[:, None] * np.cos(a)), 2)
    n = normals(q)
    if n[2, 0, 1] < 0:
        q, n = q[:, ::-1], normals(q[:, ::-1])
    m.add(q + c, LANTAI_, 1, n, q / s)
    m.add(q + c + 0.05 * n, 3, n=n)
    bola(m, P(0, 5.15, 0), 0.24 * s, CAT, garis=0.03, v=MERAH, n=11, b=8)
    kotak(m, P(0, 1.05, 1.98), s * V(1.05, 2.0, 0.22), CAT, ARANG, A, 0.05)
    kotak(m, P(0, 1.05, 2.03), s * V(0.90, 1.85, 0.20), PIJAR if lampu else CAT, 3 if lampu else COKELAT, A, 0)
    lampion_(m, P(0.95, 2.05, 2.55), 0.75 * s, lampu)


def jembatan(m, a, b, T=0.0, lebar=1.5, kendur=1.0, putus=None, n=None):
    """Jembatan tali. putus = (posisi 0..1, detik sejak putus)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b - a)
    n = n or max(4, int(L / 0.55))
    s = unit(np.cross(up, b - a))
    ya = lambda u: lerp(a, b, u) - V(0, kendur * 4 * u * (1 - u), 0)
    A = np.column_stack((s, np.cross(unit(b - a), s), unit(b - a)))
    r = np.random.default_rng(int(L * 7)).random((3, n + 1))
    for j in range(n):
        u = (j + 0.5) / n
        p, Q = ya(u), A @ rot(0.05 * (r[0, j] - 0.5))
        if putus is not None and putus[1] > 0:
            t = putus[1] - 0.9 * abs(u - putus[0])
            if t > 0:
                p = p - V(0, 7 * t * t, 0) + s * (r[1, j] - 0.5) * 3 * t
                Q = Q @ tilt(5 * t * (r[2, j] - 0.3)) @ roll(4 * t * (r[1, j] - 0.5))
        kotak(m, p, (lebar, 0.08, 0.40), CAT, (COKELAT, KHEKI, BULU_COKELAT)[j % 3], Q, 0.022)
    for d in (-1, 1):
        x = [ya(u) + s * d * lebar * 0.5 + V(0, h, 0) for h in (0.0,) for u in np.linspace(0, 1, 13)]
        y = [q + V(0, 0.95, 0) for q in x]
        for j in range(12):
            if putus is not None and putus[1] > 0 and abs((j + 0.5) / 12 - putus[0]) < 0.09 + 0.6 * putus[1]:
                continue
            m.rod(x[j], x[j + 1], 0.035, CAT, KHEKI, 5)
            m.rod(y[j], y[j + 1], 0.040, CAT, KHEKI, 5)
            m.rod(x[j], y[j], 0.022, CAT, KHEKI, 4)
    return ya


# ------------------------------------------------------------ gong
def gong(m, c, r, T=0.0, getar=0.0, goyang=0.0):
    """Gong menghadap +z, digantung di c (pusatnya)."""
    R = tilt(goyang)
    o = c + V(0, r * 1.15, 0)
    C = o + R @ V(0, -r * 1.15, 0)
    a = np.linspace(0, 2 * pi, 65)[None]
    rr = np.array([0.001, 0.12, 0.24, 0.27, 0.50, 0.75, 0.95, 1.0, 1.0, 0.94])[:, None]
    z = np.array([0.24, 0.235, 0.17, 0.09, 0.07, 0.05, 0.02, -0.03, -0.16, -0.16])[:, None]
    e = 0.05 * getar * np.sin(18 * rr - 46 * T)
    q = np.stack((rr * np.sin(a), rr * np.cos(a), z + e + 0 * a), 2) * r
    n = normals(q, True)
    if n[4, 0, 2] < 0:
        q, n = q[:, ::-1], normals(q[:, ::-1])
    p = q @ R.T + C
    n = n @ R.T
    m.add(p, GONG_, float(min(1, getar)), n, q / r)
    m.add(p + 0.012 * r * n, 3, n=n)
    b = p[-1][::1]
    m.add(np.stack((b, np.repeat(C[None] - R @ V(0, 0, 0.16 * r), len(b), 0))), GONG_, 0.0, np.broadcast_to(R @ V(0, 0, -1), (2, len(b), 3)))
    m.add(np.stack((b, np.repeat(C[None] - R @ V(0, 0, 0.16 * r), len(b), 0)))[::-1], GONG_, 0.0, np.broadcast_to(R @ V(0, 0, -1), (2, len(b), 3)))
    for d in (-1, 1):
        m.rod(C + R @ V(0.55 * r * d, 0.80 * r, -0.08 * r), o + V(0.55 * r * d, 0.25 * r, 0), 0.02 * r, CAT, KHEKI, 7)
    return C


def rangka_gong(m, c, r):
    """Tiang dan balok penyangga gong."""
    for d in (-1, 1):
        x = 1.32 * r * d
        putar(m, V(c[0] + x, 0, c[2]), np.array([0.16, 0.16, 0.11, 0.105, 0.11, 0.02]) * r, np.array([0, 0.10 * r, 0.14 * r, c[1] + 1.35 * r, c[1] + 1.42 * r, c[1] + 1.43 * r]), CAT, BATA, garis=0.05, n=17)
        for s in (-1, 1):
            m.rod(V(c[0] + x, 0.1, c[2] + 0.55 * r * s), V(c[0] + x, 0.62 * r, c[2]), 0.05 * r, CAT, BATA, 8)
    kotak(m, V(c[0], c[1] + 1.42 * r, c[2]), (3.2 * r, 0.20 * r, 0.26 * r), CAT, BATA, garis=0.06)
    for d in (-1, 1):
        tanduk_(m, V(c[0] + 1.6 * r * d, c[1] + 1.44 * r, c[2]), V(0.8 * d, 0.7, 0), 0.34 * r, 0.10 * r)


def tanduk_(m, a, arah, L, r):
    putar(m, a, [r, r * 0.8, 0.02], [0, 0.45 * L, L], CAT, EMAS, align(unit(arah)), 1.0, 0.04, 11)


# ------------------------------------------------------------ cincin gema: suara yang terlihat
def cincin(m, c, r, tebal, R=eye3, warna=0, n=57):
    """Cincin tipis bercahaya; bidangnya xz lokal."""
    if r < 0.05 or tebal < 0.004:
        return
    a = np.linspace(0, 2 * pi, n)[None]
    b = np.linspace(0, 2 * pi, 7)[:, None]
    q = np.stack(((r + tebal * np.cos(b)) * np.sin(a), tebal * np.sin(b) + 0 * a, (r + tebal * np.cos(b)) * np.cos(a)), 2)
    N = np.stack((np.cos(b) * np.sin(a), np.sin(b) + 0 * a, np.cos(b) * np.cos(a)), 2)
    m.add(q @ R.T + c, GEMA, warna, N @ R.T)


def gema(m, c, t, R=14.0, umur=0.9, kuat=1.0, warna=0, ke=None, lapis=3):
    """Ledakan suara: tiga cincin mendatar dan satu cincin menghadap kamera. t = detik sejak bunyi."""
    if not 0 <= t < umur:
        return
    u = t / umur
    c = np.asarray(c, float)
    for j in range(lapis):
        v = u - 0.10 * j
        if v > 0:
            cincin(m, c + V(0, 0.12 + 0.04 * j, 0), R * (1 - (1 - v) ** 2.4), 0.095 * kuat * (1 - v) ** 0.8 * (1 - 0.22 * j), warna=warna)
    if ke is not None:
        z = unit(np.asarray(ke, float) - c)
        x = unit(np.cross(up, z))
        B = np.column_stack((x, z, np.cross(x, z)))
        for j in range(2):
            v = u - 0.12 * j
            if v > 0:
                cincin(m, c + V(0, 1.3, 0) - 1.3 * z, 1.2 + 0.42 * R * (1 - (1 - v) ** 2.2), 0.060 * kuat * (1 - v), B, warna)


def debur(m, c, t, r=2.0, n=9, umur=0.8, kuat=0.45, y=0.25):
    if 0 < t < umur:
        u = t / umur
        for j in range(n):
            a = 2 * pi * j / n
            m.air.emit(np.asarray(c, float) + V(r * u**0.6 * sin(a), y + 0.9 * u, r * u**0.6 * cos(a)), 0.35 + 0.35 * r * u, kuat * (1 - u), 3, j / n)


def tertelan(m, a, b, t, umur=0.9, r=2.2, n=5, warna=1):
    """Cincin suara tersedot dari a masuk ke mulut b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    B = align(unit(b - a))
    for j in range(n):
        u = (t / umur + j / n)
        if 0 <= t and u < 1.4:
            u = u % 1.0
            cincin(m, lerp(a, b, u**1.5), r * (1 - u) ** 0.8 + 0.12, 0.09 * (1 - 0.5 * u) * r / 2.2, B, warna if u > 0.35 else 0, 37)


# ------------------------------------------------------------ ninja kerumunan dan prajurit bayangan
def _ninja_badan(m, f, garis, senjata=True, warna=(JUBAH_BIRU, MERAH), mata=True, bayang=False):
    K = (BAYANG, 0) if bayang else (CAT, warna[0])
    K2 = (BAYANG, 0) if bayang else (CAT, warna[1])
    t = f * pi / 2
    lari = f < 4
    g = 0.045 if garis else 0
    lean = 0.22 if lari else (0.10 if f == 4 else 0.35)
    B = tilt(lean)
    hip = V(0, 1.36 if f != 4 else 1.22, 0)
    P = lambda x, y, z: hip + B @ V(x, y, z)
    if lari:
        kaki = [V(0.17 * d, max(0.0, 0.42 * d * sin(t)), 0.58 * d * cos(t)) for d in (-1, 1)]
        tgn = [V(-0.42, 1.75, -0.55), V(0.40, 1.80, -0.50)]
        D = unit(V(0.1, 0.35, -1))
    elif f == 4:
        kaki = [V(-0.36, 0, 0.30), V(0.36, 0, -0.30)]
        tgn = [V(-0.20, 1.85, 0.62), V(0.38, 1.80, 0.52)]
        D = unit(V(-0.35, 0.75, 0.55))
    elif f == 5:                                                               # melompat
        kaki = [V(-0.22, 0.55, -0.55), V(0.24, 0.85, 0.35)]
        tgn = [V(-0.75, 2.35, 0.30), V(0.42, 2.95, 0.10)]
        D = unit(V(0.1, 0.8, -0.6))
    else:                                                                      # menebas
        kaki = [V(-0.40, 0, -0.45), V(0.34, 0, 0.55)]
        tgn = [V(-0.55, 1.75, 0.10), V(0.30, 1.55, 0.92)]
        D = unit(V(-0.5, -0.15, 0.85))
    for d, k in zip((-1, 1), kaki):
        m.rod(P(0.15 * d, 0, 0), k + V(0, 0.08, 0), 0.125, *K, 7)
        bola(m, k + V(0, 0.08, 0.08), V(0.10, 0.09, 0.19), K[0], garis=g * 0.6, v=K[1], n=9, b=6)
        if garis:
            m.rod(P(0.15 * d, 0, 0), k + V(0, 0.08, 0), 0.165, 3, 0, 7)
    putar(m, hip, [0.02, 0.36, 0.40, 0.38, 0.24, 0.02], [-0.10, -0.04, 0.30, 0.85, 1.10, 1.12], *K, B, 0.86, g, 15)
    putar(m, hip, [0.36, 0.42, 0.42, 0.36], [0.10, 0.12, 0.26, 0.28], *K2, B, 0.88, 0, 15)
    c = P(0, 1.50, 0.06)
    bola(m, c, V(0.47, 0.50, 0.47), K[0], garis=g, v=K[1], n=19, b=13)
    for d in (-1, 1):
        p = c + V(0.05 * d, 0.12, -0.44)
        m.rod(p, p + V(0.12 * d, 0.02, -0.60), 0.055, *K2, 6)
    putar(m, c + V(0, -0.52, 0), [0.24, 0.38, 0.36, 0.22], [0, 0.05, 0.16, 0.20], *K2, garis=0, n=15)
    for d, q in zip((-1, 1), tgn):
        m.rod(P(0.36 * d, 0.86, 0), q, 0.092, *K, 7)
        m.ball(q, 0.11, *K, n=9, m=7)
        if garis:
            m.rod(P(0.36 * d, 0.86, 0), q, 0.130, 3, 0, 7)
    if mata:
        if bayang:
            for d in (-1, 1):
                bola(m, c + V(0.15 * d, 0.03, 0.43), V(0.085, 0.035, 0.04), MATA, roll(0.25 * d), 0, 2, 9, 6)
        else:
            bola(m, c + V(0, 0.04, 0.10), V(0.38, 0.13, 0.385), CAT, garis=0, v=PASIR_, n=15, b=9)
            for d in (-1, 1):
                bola(m, c + V(0.15 * d, 0.04, 0.47), V(0.040, 0.060, 0.025), HITAM, garis=0, n=8, b=6)
    if senjata:
        a = tgn[1]
        m.rod(a - 0.25 * D, a + 0.05 * D, 0.045, CAT if not bayang else BAYANG, ARANG if not bayang else 0, 6)
        q = np.array([a + 0.05 * D, a + 0.05 * D, a + 1.45 * D])
        s = unit(np.cross(D, V(1, 0.2, 0)))
        segi(m, np.array([a + 0.05 * D - 0.055 * s, a + 1.30 * D - 0.055 * s, a + 1.48 * D + 0.03 * s, a + 0.05 * D + 0.055 * s]), BAYANG if bayang else CAT, 0 if bayang else PERAK, 0.018 if garis else 0)


@lru_cache(None)
def ninja_cetak(f, w):
    return Cetakan(lambda m: _ninja_badan(m, f, True, True, (JUBAH_BIRU, (MERAH, KUNING, JINGGA, LAVENDER)[w])))


@lru_cache(None)
def bayang_cetak(f, garis):
    return Cetakan(lambda m: _ninja_badan(m, f, garis, bayang=True))


def ninja2(m, p, yaw, f, w=0, s=1.0):
    p = np.atleast_2d(p)
    f, w = np.broadcast_to(f, len(p)), np.broadcast_to(w, len(p))
    yaw, s = np.broadcast_to(np.asarray(yaw, float), len(p)), np.broadcast_to(np.asarray(s, float), len(p))
    for q in set(zip(f.tolist(), w.tolist())):
        i = (f == q[0]) & (w == q[1])
        ninja_cetak(int(q[0]), int(q[1])).taruh(m, p[i], yaw[i], s[i])


def bayangan(m, p, yaw, f, padat=0.0, s=1.0, tampak=None):
    """Prajurit bayangan. padat 0 = asap, 0,5..1 = membatu (1 = baru saja kena suara)."""
    p = np.atleast_2d(np.asarray(p, float))
    N = len(p)
    f, padat, yaw, s = np.broadcast_to(f, N), np.broadcast_to(np.asarray(padat, float), N), np.broadcast_to(np.asarray(yaw, float), N), np.broadcast_to(np.asarray(s, float), N)
    ok = np.ones(N, bool) if tampak is None else np.asarray(tampak, bool)
    ok = ok & (np.linalg.norm(p + V(0, 1.6, 0) - m.eye, axis=1) > 1.9)
    for q in range(N):
        if not ok[q]:
            continue
        k0 = len(m.v)
        bayang_cetak(int(f[q]), bool(padat[q] >= 0.5)).taruh(m, p[q], yaw[q], s[q])
        for j in range(k0, len(m.v)):
            v = m.v[j]
            v[v[:, 9] == BAYANG, 10] = min(0.999, padat[q])


def jadi_bayang(m, n0, y, u, padat=0.0):
    """Tokoh yang sudah digambar sejak m.v[n0] berubah menjadi bayangan dari bawah ke atas; y = lantai, u 0..1."""
    if u <= 0:
        return
    h = y - 0.2 + 3.9 * u
    for j in range(n0, len(m.v)):
        v = np.array(m.v[j], "f4")
        i = v[:, 1] < h
        if u >= 1:
            garis = (v[:, 9] == 3) & i
            v[garis, :3] = m.v[j][garis][:, :3].mean(0) if garis.any() else 0
        v[i, 9], v[i, 10] = BAYANG, padat
        m.v[j] = v


# ------------------------------------------------------------ The Hush
def hush(m, T, o, yaw=0.0, s=1.7, tangan=None, buka=0.0, lean=0.0, noleh=0.0, tunduk=0.0, miring=0.0, telinga=0.0, mata=1.0, marah=1.0, bob=0.0, jubah=True):
    """Raja pemakan suara. Tinggi dasar 3,3. tangan (kiri, kanan) di koordinat dasar; buka = mulut 0..1; telinga 0 tegak, 1 terkulai."""
    a = Mesh()
    a.eye = m.eye
    B = tilt(lean) @ roll(miring)
    P = lambda x, y, z: V(0, bob, 0) + B @ V(x, y, z)
    tangan = tangan or [V(-1.05, 1.05, 0.45), V(1.05, 1.05, 0.45)]
    g = 0.020 if s > 5 else 0.028
    # jubah
    r = np.array([1.05, 1.00, 0.86, 0.74, 0.66, 0.62, 0.64, 0.58, 0.34, 0.20])
    h = np.array([-0.05, 0.10, 0.50, 0.95, 1.35, 1.70, 1.95, 2.10, 2.24, 2.28])
    k = np.linspace(0, 1, 34)
    rr, hh = np.interp(k, np.linspace(0, 1, 10), r), np.interp(k, np.linspace(0, 1, 10), h)
    q = lathe(rr, hh, 61)
    w = np.arctan2(q[:, :, 0], q[:, :, 2])
    q[:, :, 0] *= 1 + 0.07 * np.sin(8 * w + 1.5 * hh[:, None] - 1.5 * T) * S(1.7, 0.2, hh)[:, None]
    q[:, :, 2] *= (0.84 + 0.05 * np.sin(8 * w + 1.5 * hh[:, None] - 1.5 * T) * S(1.7, 0.2, hh)[:, None])
    n = normals(q)
    p = q @ B.T + V(0, bob, 0)
    a.add(p, JUBAH_H, 0, n @ B.T, q)
    i = hh > 0.62
    a.add((q + g * n)[i] @ B.T + V(0, bob, 0), 3, n=(n @ B.T)[i])
    # kerah tinggi
    t = np.linspace(0.55, 2 * pi - 0.55, 33)[None]
    u = np.linspace(0, 1, 5)[:, None]
    R_, H_ = 0.46 + 0.26 * u, 2.10 + (0.62 + 0.16 * np.cos(3 * t)) * u
    q = np.stack((R_ * np.sin(t), H_ + 0 * t, R_ * np.cos(t) * 0.92), 2)
    n = normals(q, False)
    for z in (1, -1):
        x = q if z > 0 else q[:, ::-1]
        a.add((x if z > 0 else x - 0.03 * n[:, ::-1] * V(1, 0, 1)) @ B.T + V(0, bob, 0), HUSH, 0, (z * (n if z > 0 else n[:, ::-1])) @ B.T, x)
    # kepala
    Hk = B @ rot(noleh) @ tilt(tunduk)
    c = P(0, 2.62, 0.10)
    K = lambda x, y, z: c + Hk @ V(x, y, z)
    bola(a, c, V(0.52, 0.56, 0.50), HUSH, Hk, g, 0, 37, 25)
    putar(a, K(0, 0.30, -0.05), [0.40, 0.30, 0.16, 0.05, 0.004], [0, 0.22, 0.46, 0.70, 0.86], HUSH, 0, Hk @ tilt(-0.35), 0.9, g, 19)      # pucuk tudung
    for d in (-1, 1):                                                          # telinga raksasa
        f = telinga
        e = Hk @ unit(V((0.62 + 0.5 * f) * d, 0.78 - 1.25 * f + 0.05 * sin(3 * T + d), -0.12))
        z = unit(Hk @ V(0.42 * d, 0.0, 1.0) - e * ((Hk @ V(0.42 * d, 0.0, 1.0)) @ e))
        x = np.cross(e, z)
        A = np.column_stack((x, e, z))
        b = K(0.36 * d, 0.26, 0.0)
        L = 1.30
        v_ = np.linspace(0, 1, 13)
        wd = 0.40 * np.sin(pi * np.clip(v_ * 0.86 + 0.13, 0, 1)) ** 0.75 * (1 - 0.35 * v_)
        for lap, (kk, vv, sc, dz) in enumerate(((HUSH, 0, 1.0, 0.0), (HUSH, 1, 0.70, 0.045))):
            a_ = np.linspace(-1, 1, 9)[None]
            q = np.stack((sc * wd[:, None] * a_, L * (0.05 * lap + (1 - 0.13 * lap) * v_[:, None]) + 0 * a_, 0.18 * (np.abs(a_) ** 1.6) * wd[:, None] / 0.4 + dz + 0 * a_), 2)
            n = normals(q, False)
            n = n if n[6, 4, 2] > 0 else -n
            for zz in (1, -1) if lap == 0 else (1,):
                x_ = q if zz > 0 else q[:, ::-1] - V(0, 0, 0.05)
                a.add(x_ @ A.T + b, kk, vv, (zz * (n if zz > 0 else n[:, ::-1])) @ A.T, x_)
            if lap == 0:
                tepi = np.concatenate((q[:, 0], q[::-1, -1])) @ A.T + b
                for x1, y1 in zip(tepi, tepi[1:]):
                    a.rod(x1, y1, 0.022 + g * 0.5, 3, 0, 5)
        q = b + e * 0.40 + x * 0.30 * (1 if x @ (Hk @ V(d, 0, 0)) > 0 else -1)
        for j, kk in enumerate((0, 1)):                                        # lonceng tanpa anak lonceng
            y = q + e * 0.26 * j - V(0, 0.16, 0)
            putar(a, y - V(0, 0.10, 0), [0.075, 0.065, 0.045, 0.01], [0, 0.05, 0.10, 0.12], CAT, EMAS, garis=0.010, n=11)
    for d in (-1, 1):                                                          # mata sipit menyala
        bola(a, K(0.20 * d, 0.13, 0.435), V(0.120, 0.050 * max(0.12, mata), 0.05), HITAM, Hk @ rot(0.42 * d) @ roll(0.32 * d * marah), 0, 0, 15, 9)
        bola(a, K(0.20 * d, 0.13, 0.455), V(0.095, 0.032 * max(0.12, mata), 0.05), MATA, Hk @ rot(0.42 * d) @ roll(0.32 * d * marah), 0, 2, 15, 9)
    if buka < 0.04:                                                            # mulut terjahit
        x_ = [K(0.30 * sin(1.15 * v), -0.175 + 0.018 * (-1) ** j - 0.05 * cos(1.4 * v), 0.505 * cos(0.62 * v)) for j, v in enumerate(np.linspace(-1, 1, 12))]
        for x1, y1 in zip(x_, x_[1:]):
            a.rod(x1, y1, 0.020, MATA, 1, 6)
    else:
        w_, h_ = 0.26 + 0.12 * buka, 0.05 + 0.34 * buka
        y0 = -0.17 - 0.12 * buka
        bola(a, K(0, y0, 0.36), V(w_ + 0.05, h_ + 0.05, 0.17), HITAM, Hk, 0, 0, 27, 15)
        bola(a, K(0, y0, 0.385), V(w_, h_, 0.165), CAT, Hk, 0, JUBAH_UNGU, 27, 15)
        z = Hk @ V(0, 0, 1)
        for j in range(3):
            u_ = (1.4 * T + j / 3) % 1
            cincin(a, K(0, y0, 0.56), (w_ * 0.85) * (1 - u_) + 0.01, 0.020 * (1 - 0.5 * u_), Hk @ tilt(pi / 2), 1, 25)
        for j in range(7):                                                     # gigi
            v = (j - 3) / 3
            tx = w_ * 0.88 * v
            tanduk_kecil(a, K(tx, y0 + h_ * (1 - 0.55 * v * v) * 0.98, 0.50 - 0.10 * v * v), Hk @ V(0, -1, 0.1), 0.11, 0.036, TULANG)
            if j % 2:
                tanduk_kecil(a, K(tx, y0 - h_ * (1 - 0.55 * v * v) * 0.98, 0.49 - 0.10 * v * v), Hk @ V(0, 1, 0.1), 0.10, 0.034, TULANG)
    for d, t_ in zip((-1, 1), tangan):                                         # lengan dan jari panjang
        sh = P(0.52 * d, 1.98, 0)
        t_ = np.asarray(t_, float)
        j_ = np.linalg.norm(t_ - sh)
        lk = B @ V(0.22 * d, -0.12, -0.20) * max(0.15, 1.5 - 0.6 * j_)
        tabung(a, sh, lk, t_, 0, 0.93, 0.20, 0.27, HUSH, 0, g)
        q = unit(t_ - sh)
        bola(a, t_, V(0.15, 0.15, 0.15), HUSH, garis=g, v=0, n=15, b=10)
        s_ = unit(np.cross(q, B @ V(0, 0, 1)) + 1e-6)
        for j in range(4):
            e = unit(q + 0.55 * (j - 1.5) * s_ / 1.5 * 0.9)
            m1 = t_ + e * 0.24
            m2 = m1 + unit(q + 0.35 * (B @ V(0, -0.4, 0.8)) + 0.25 * (j - 1.5) * s_) * 0.25
            a.rod(t_, m1, 0.055, HUSH, 0, 7)
            a.rod(m1, m2, 0.045, HUSH, 0, 7)
            a.ball(m1, 0.055, HUSH, 0, n=8, m=6)
            tanduk_kecil(a, m2, unit(m2 - m1), 0.13, 0.042, TULANG)
    n0 = len(m.v)
    A = rot(yaw)
    o = np.asarray(o, float)
    tempel(m, a, o, A, s)
    W_ = lambda p: o + s * (A @ np.asarray(p, float))
    def lengan(d, t):
        """Titik di atas lengan; t 0 = bahu, 1 = telapak."""
        sh, t_ = P(0.52 * d, 1.98, 0), np.asarray(tangan[0 if d < 0 else 1], float)
        lk = B @ V(0.22 * d, -0.12, -0.20) * max(0.15, 1.5 - 0.6 * np.linalg.norm(t_ - sh))
        return W_(sh + t * (t_ - sh) + 4 * t * (1 - t) * lk) + up * s * lerp(0.20, 0.27, t) * 0.96
    return dict(lengan=lengan, K=lambda x, y, z: W_(K(x, y, z)), P=lambda x, y, z: W_(P(x, y, z)), mulut=W_(K(0, -0.22, 0.60)), kepala=W_(c), tangan=[W_(t_) for t_ in tangan], W=W_, H=A @ Hk, s=s, n0=n0)


def asap_kaki(m, T, o, r, n=9, benih=0, h=0.6):
    """Asap gelap bergulung di sekitar kaki."""
    a = 2 * pi * np.arange(n) / n + 0.4 * T
    u = (0.35 * T + np.arange(n) * 0.37) % 1
    p = np.stack((r * (0.8 + 0.5 * u) * np.sin(a), h * (0.4 + u), r * (0.8 + 0.5 * u) * np.cos(a)), 1) + o
    asap(m, p, 0.30 * r * (0.7 + 0.5 * u), 0.30 + 0.62 * u, 1, benih)


# ------------------------------------------------------------ alat musik dan perabot
def stik(m, g, D, s=1.0, nyala_=0.0):
    D = unit(np.asarray(D, float))
    a, b = g - 0.16 * s * D, g + 0.72 * s * D
    k = (PIJAR, 3) if nyala_ > 0.5 else (CAT, KUNING)
    m.rod(a, b, 0.032 * s, *k, 8)
    m.rod(a, b, 0.050 * s, 3, 0, 8)
    bola(m, b, V(0.050, 0.050, 0.050) * s, k[0], garis=0.014 * s, v=k[1], n=11, b=8)
    return b


def tambur(m, c, R=eye3, s=1.0):
    """Snare drum marching band; kulitnya menghadap +y lokal."""
    putar(m, c, s * np.array([0.02, 0.46, 0.46, 0.02]), s * np.array([-0.24, -0.24, 0.24, 0.24]), CAT, KERTAS, R, 1.0, 0.024 * s, 29)
    putar(m, c, s * np.array([0.462, 0.470, 0.470, 0.462]), s * np.array([-0.15, -0.14, 0.14, 0.15]), CAT, MERAH, R, 1.0, 0, 29)
    for y in (-0.25, 0.19):
        putar(m, c, s * np.array([0.47, 0.505, 0.505, 0.47]), s * np.array([y, y + 0.01, y + 0.05, y + 0.06]), CAT, EMAS, R, 1.0, 0.014 * s, 29)
    for j in range(8):
        a, b = 2 * pi * j / 8, 2 * pi * (j + 0.5) / 8
        for x, y in ((a, b), (b, a + pi / 4)):
            ya, yb = (0.2, -0.2) if x == a else (-0.2, 0.2)
            m.rod(c + s * (R @ V(0.485 * sin(x), ya, 0.485 * cos(x))), c + s * (R @ V(0.485 * sin(y), yb, 0.485 * cos(y))), 0.012 * s, CAT, EMAS, 5)


def tunggul(m, c, r=1.0, h=1.6, benih=0):
    """Potongan bambu raksasa berongga: genderang alam."""
    a = np.linspace(0, 2 * pi, 29)[None]
    rr = np.array([1.06, 1.0, 1.0, 1.05, 1.0, 1.0, 0.86, 0.84, 0.02])[:, None] * r
    y = np.array([0, 0.1, 0.46 * h, 0.5 * h, 0.54 * h, h, h, 0.86 * h, 0.85 * h])[:, None]
    q = np.stack((rr * np.sin(a), y + 0 * a, rr * np.cos(a)), 2)
    n = normals(q)
    uv = np.stack(np.broadcast_arrays(a, y * 1.0 + benih, 0.0), 2)
    if n[2, 0] @ q[2, 0] < 0:
        n, q, uv = normals(q[:, ::-1]), q[:, ::-1], uv[:, ::-1]
    m.add(q + c, BAMBU, 1, n, uv)
    m.add(q + c + 0.04 * n, 3, n=n)
    putar(m, c + V(0, h - 0.05, 0), [0.02, 0.86 * r, 0.02], [0.0, 0.0, 0.01], CAT, KREM, garis=0, n=25)


def gulungan(m, c, R=eye3, s=1.0, buka=1.0, cahaya=0.0):
    """Gulungan kertas ajaib."""
    L = 0.75 * buka
    for d in (-1, 1):
        m.rod(c + s * (R @ V(-0.48, L * d, 0)), c + s * (R @ V(0.48, L * d, 0)), 0.085 * s, CAT, MERAH, 11)
        m.rod(c + s * (R @ V(-0.48, L * d, 0)), c + s * (R @ V(0.48, L * d, 0)), 0.105 * s, 3, 0, 11)
        for e in (-1, 1):
            bola(m, c + s * (R @ V(0.54 * e, L * d, 0)), 0.095 * s, CAT, garis=0.014 * s, v=EMAS, n=11, b=8)
    q = np.array([[-0.40, -L, 0], [0.40, -L, 0], [0.40, L, 0], [-0.40, L, 0]]) * s @ R.T + c
    segi(m, q, PIJAR if cahaya > 0.5 else CAT, 3 if cahaya > 0.5 else KREM, 0.016 * s)
    for j in range(5):
        y = 0.52 * L * (j - 2) / 1.3
        w = 0.24 if j % 2 else 0.30
        for z in (-0.02, 0.02):
            m.rod(c + s * (R @ V(-w, y, z)), c + s * (R @ V(w * (0.4 + 0.3 * (j % 3)), y, z)), 0.022 * s, CAT, ARANG, 5)


def burung(m, c, arah, T, s=0.5, warna=KERTAS, benih=0):
    f = sin(15 * T + 2.1 * benih)
    z = unit(np.asarray(arah, float))
    x = unit(np.cross(up, z))
    y = np.cross(z, x)
    A = np.column_stack((x, y, z))
    P = lambda a, b, d: c + s * (A @ V(a, b, d))
    bola(m, c, s * V(0.16, 0.15, 0.36), CAT, A, 0.03 * s, warna, 11, 8)
    bola(m, P(0, 0.12, 0.34), 0.15 * s, CAT, garis=0.03 * s, v=warna, n=10, b=7)
    m.rod(P(0, 0.10, 0.46), P(0, 0.07, 0.62), 0.05 * s, CAT, JINGGA, 5)
    for d in (-1, 1):
        q = np.array([P(0.08 * d, 0.06, 0.18), P(0.55 * d, 0.10 + 0.38 * f, 0.10), P(1.05 * d, 0.10 + 0.72 * f, -0.18), P(0.45 * d, 0.06 + 0.25 * f, -0.25), P(0.08 * d, 0.04, -0.14)])
        segi(m, q, CAT, warna, 0.018 * s)


def jangkrik(m, c, T, s=1.0, yaw=0.0, bunyi=0.0):
    """Jangkrik bermata besar yang menggesek sayap."""
    A = rot(yaw)
    P = lambda x, y, z: c + s * (A @ V(x, y, z))
    bola(m, P(0, 0.42, -0.15), s * V(0.26, 0.24, 0.52), CAT, A @ tilt(-0.12), 0.024 * s, HIJAU, 21, 13)
    bola(m, P(0, 0.56, 0.42), s * V(0.27, 0.27, 0.25), CAT, A, 0.024 * s, HIJAU, 21, 13)
    for d in (-1, 1):
        bola(m, P(0.15 * d, 0.66, 0.58), 0.105 * s, PUTIH, garis=0.014 * s, n=13, b=9)
        bola(m, P(0.15 * d, 0.665, 0.665), 0.050 * s, HITAM, garis=0, n=9, b=7)
        e = 0.16 * sin(60 * T) * bunyi
        q = np.array([P(0.05 * d, 0.66, 0.15), P((0.24 + e) * d, 0.70 + 0.12 * bunyi, -0.10), P((0.22 + e) * d, 0.62 + 0.18 * bunyi, -0.72), P(0.04 * d, 0.64, -0.62)])
        segi(m, q, CAT, SAGE, 0.014 * s)
        a, b, e_ = P(0.20 * d, 0.36, -0.25), P(0.46 * d, 0.98, -0.48), P(0.44 * d, 0.02, -0.80)
        for x, y in ((a, b), (b, e_)):
            m.rod(x, y, 0.050 * s, CAT, EK, 7)
            m.rod(x, y, 0.068 * s, 3, 0, 7)
        for z in (0.05, 0.30):
            m.rod(P(0.18 * d, 0.34, z), P(0.42 * d, 0.02, z + 0.08), 0.028 * s, CAT, EK, 6)
        g_ = [P(0.08 * d + 0.16 * d * u, 0.80 + 0.50 * u - 0.12 * u * u, 0.55 + 0.45 * u + 0.05 * sin(7 * T + d)) for u in np.linspace(0, 1, 6)]
        for x, y in zip(g_, g_[1:]):
            m.rod(x, y, 0.014 * s, CAT, EK, 5)


def bantal(m, c, u, R=eye3, v=KERTAS):
    q = roundmesh(25, 17)
    q = np.sign(q) * np.abs(q) ** 0.55 * np.asarray(u, float) / 2
    q = q * (1 - 0.10 * (np.abs(q / (np.asarray(u, float) / 2)) ** 4).sum(2, keepdims=True) * 0.4)
    p = q @ R.T + c
    n = normals(p)
    if (n * (p - c)).sum(2).mean() < 0:
        n, p = normals(p[:, ::-1]), p[:, ::-1]
    m.add(p, CAT, v, n)
    m.add(p + 0.024 * n, 3, n=n)


def malam_langit(m, fajar=0.0):
    q = roundmesh(61, 31)
    m.add(m.eye + 330 * q, MALAM_, float(np.clip(fajar, 0, 1)), -q, q)


def kue(m, c, s=1.0, R=eye3):
    for r, y, h, v in ((0.62, 0, 0.30, MERAHMUDA), (0.44, 0.30, 0.26, KERTAS), (0.27, 0.56, 0.22, MERAHMUDA)):
        putar(m, c + s * (R @ V(0, y, 0)), s * np.array([0.02, r, r + 0.02, r, 0.02]), s * np.array([0, 0.0, h * 0.5, h, h + 0.005]), CAT, v, R, 1.0, 0.022 * s, 29)
        for j in range(9):
            a = 2 * pi * j / 9
            bola(m, c + s * (R @ V(r * sin(a), y + h, r * cos(a))), 0.07 * s, CAT, garis=0.012 * s, v=KERTAS if v == MERAHMUDA else MERAH, n=9, b=7)
    m.rod(c + s * (R @ V(0, 0.78, 0)), c + s * (R @ V(0, 1.02, 0)), 0.030 * s, CAT, TOSCA, 7)
    bola(m, c + s * (R @ V(0, 1.09, 0)), s * V(0.04, 0.07, 0.04), PIJAR, garis=0, v=3, n=9, b=7)
