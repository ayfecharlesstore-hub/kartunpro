"""Benda cerita The Demon Parade: topeng iblis, Raja Iblis, ksatria emas, kota malam, dan efek sihir. Mesin repo tidak diubah."""

from functools import lru_cache
from math import cos, pi, sin

import numpy as np
from engine.core import Mesh, V, align, ease, eye3, lathe, lerp, normals, roll, rot, roundmesh, tilt, triangles, unit, up
from tokoh import *  # noqa: F403
from tokoh import S, bola, putar, tabung

API, PIJAR, ASAP, RUNE, GELOMBANG, SABETAN, LAVA, MATA, LANGIT_, PETIR, ZIRAH, RETAK, LAMPION = 161, 162, 163, 164, 165, 166, 167, 168, 169, 170, 171, 172, 173
PAPAN_, TENDA, ATAP_, KACA, BULAN = 153, 154, 155, 142, 105


def kotak(m, c, u, k, v=0, R=eye3, garis=0.035):
    u = np.asarray(u, float)
    m.box(c, u, k, v, R)
    if garis:
        m.box(c, u + 2 * garis, 3, 0, R)


class Cetakan:
    """Satu bentuk untuk banyak benda sekaligus."""

    def __init__(self, gambar):
        m = Mesh()
        gambar(m)
        self.v, self.i = m.pack()

    def taruh(self, m, p, yaw, s=1.0):
        p, yaw, s = np.atleast_2d(p), np.atleast_1d(np.asarray(yaw, float)), np.asarray(s, float)
        N, K = len(p), len(self.v)
        yaw, s = np.broadcast_to(yaw, N), np.broadcast_to(s, N)
        c, si = np.cos(yaw), np.sin(yaw)
        a = np.repeat(self.v[None], N, 0)
        for j, f, g in ((0, s, p), (3, np.ones(N), np.zeros((N, 3)))):
            x, y, z = self.v[:, j], self.v[:, j + 1], self.v[:, j + 2]
            a[:, :, j] = f[:, None] * (c[:, None] * x + si[:, None] * z) + g[:, :1]
            a[:, :, j + 1] = f[:, None] * y + g[:, 1:2]
            a[:, :, j + 2] = f[:, None] * (-si[:, None] * x + c[:, None] * z) + g[:, 2:3]
        m.v.append(a.reshape(-1, 11))
        m.i.append((np.arange(N, dtype="i4")[:, None] * K + self.i + m.count).ravel())
        m.count += N * K


def tempel(m, sub, o, R=eye3, s=1.0):
    """Salin bentuk yang digambar di koordinat sendiri ke dunia."""
    for v, i in zip(sub.v, sub.i):
        q = np.array(v, "f4")
        q[:, :3] = q[:, :3] @ (s * R.T) + o
        q[:, 3:6] = q[:, 3:6] @ R.T
        m.v.append(q)
        m.i.append(i + m.count)
    m.count += sub.count


# ------------------------------------------------------------ topeng iblis: 0 oni merah, 1 biru bermata besar, 2 tengkorak, 3 hijau berhidung, 4 ungu bertanduk tiga
WARNA_TOPENG = (MERAH_IBLIS, 5, TULANG, ZAMRUD, MAGENTA)
WARNA_JUBAH = (JUBAH_UNGU, JUBAH_MERAH, JUBAH_BIRU, JUBAH_ABU, JUBAH_UNGU)


def tanduk(m, a, arah, lekuk, L, r, v, n=6, sisi=8, garis=0.0):
    p = [a + L * (t * arah + t * t * lekuk) for t in np.linspace(0, 1, n)]
    for j, (x, y) in enumerate(zip(p, p[1:])):
        r0, r1 = r * (1 - j / (n - 1)) + 0.006, r * (1 - (j + 1) / (n - 1)) + 0.006
        q = lathe([r0, r1], [0, np.linalg.norm(y - x)], sisi) @ align(y - x).T + x
        m.add(q, CAT, v if j < n - 3 else KERTAS if v != KERTAS else EMAS)
        if garis:
            m.add(lathe([r0 + garis, r1 + garis], [0, np.linalg.norm(y - x)], sisi) @ align(y - x).T + x, 3)
    return p[-1]


def topeng(m, c, H, jenis, mata=1.0, halus=True, s=1.0, belakang=False):
    """Topeng besar; c = tengah muka. mata 0 = padam."""
    P = lambda x, y, z: c + s * (H @ V(x, y, z))
    w = WARNA_TOPENG[jenis]
    g = 0.026 * s if halus else 0.036 * s
    n, b = (25, 15) if halus else (10, 7)
    rx, ry = ((0.44, 0.50), (0.46, 0.46), (0.41, 0.52), (0.42, 0.50), (0.47, 0.48))[jenis]
    q = roundmesh(n, b) * V(rx, ry, 0.20)
    q[:, :, 0] *= 1 - 0.16 * np.clip(-q[:, :, 1] / ry, 0, 1)
    N = unit(q / V(rx, ry, 0.20) ** 2) @ H.T
    p = s * (q @ H.T) + c
    m.add(p, CAT, w, N, q)
    m.add(p + g * N, 3, n=N)
    e = MATA if mata > 0.05 else HITAM
    warna_mata = (0, 3, 1, 0, 2)[jenis] if mata > 0.05 else 0
    z = lambda x, y: 0.20 * np.sqrt(max(0.05, 1 - (x / rx) ** 2 - (y / ry) ** 2))
    for d in (-1, 1):
        x, y = (0.18, 0.08) if jenis != 1 else (0.18, 0.06)
        r = V(0.115, 0.070, 0.04) if jenis != 1 else V(0.125, 0.125, 0.04)
        Q = H @ roll(-d * -0.38) if jenis != 1 else H
        if halus:
            bola(m, P(x * d, y, z(x, y) - 0.015), s * r * 1.32, HITAM, Q, 0, 0, 15, 9)
        bola(m, P(x * d, y, z(x, y) + 0.008), s * r, e, Q, 0, warna_mata, 13 if halus else 7, 8 if halus else 5)
        if halus and jenis in (0, 3, 4):                                       # alis tebal
            a, k = P(0.05 * d, 0.155, z(0.05, 0.155) + 0.02), P(0.33 * d, 0.30, z(0.33, 0.30) + 0.03)
            m.rod(a, k, 0.036 * s, CAT, JUBAH_MERAH if jenis == 0 else EMAS if jenis == 4 else EK, 8)
            m.ball(k, 0.036 * s, CAT, JUBAH_MERAH if jenis == 0 else EMAS if jenis == 4 else EK, n=8, m=6)
        L = ((0.50, V(0.55 * d, 0.85, 0.05), V(-0.25 * d, 0.25, 0)), (0.34, V(0.75 * d, 0.6, 0), V(0.1 * d, 0.5, 0)), (0.62, V(0.95 * d, 0.25, -0.05), V(-0.35 * d, -0.85, 0.35)), (0.40, V(0.9 * d, 0.45, -0.1), V(0.1 * d, 0.1, 0)), (0.44, V(0.65 * d, 0.75, 0), V(0.2 * d, 0.2, 0)))[jenis]
        tanduk(m, P((rx - 0.13) * d, ry * 0.68, 0.02), H @ L[1], H @ L[2], L[0] * s, 0.085 * s, (KUNING, KERTAS, KHEKI, KHEKI, EMAS)[jenis], 6 if halus else 4, 10 if halus else 5, 0.02 * s if halus else 0)
    if jenis == 4:
        tanduk(m, P(0, 0.44, 0.02), H @ V(0, 1, 0.1), H @ V(0, 0.1, 0.25), 0.42 * s, 0.09 * s, EMAS, 6 if halus else 4, 10 if halus else 5, 0.02 * s if halus else 0)
    if jenis == 3:                                                            # hidung panjang
        a = P(0, -0.02, 0.17)
        tanduk(m, a, H @ V(0, 0.05, 1), H @ V(0, -0.15, 0), 0.42 * s, 0.085 * s, ZAMRUD, 6 if halus else 4, 10 if halus else 5, 0.02 * s if halus else 0)
    elif halus:
        bola(m, P(0, -0.035, 0.20), s * V(0.055, 0.045, 0.05), CAT, H, 0.012 * s, w, 11, 7)
    y = -0.255
    lebar = (0.24, 0.13, 0.22, 0.17, 0.29)[jenis]
    bola(m, P(0, y, z(0, y) - 0.022), s * V(lebar, 0.085, 0.05), HITAM if jenis != 2 else CAT, H, 0, 0 if jenis != 2 else JUBAH_MERAH, 15 if halus else 7, 8 if halus else 5)
    for j, x in enumerate(np.linspace(-0.78, 0.78, 6 if halus else 3)):         # gigi
        xx = x * lebar
        besar = 1.6 if jenis in (0, 3) and j in (0, 5) else 1.0
        a = P(xx, y + 0.065, z(xx, y) + 0.018)
        m.add(lathe([0.032 * s * besar, 0.004], [0, 0.10 * s * besar], 6)[::1] @ align(H @ V(0, -1, 0.05)).T + a, CAT, KERTAS)
    if halus and jenis == 0:
        for d in (-1, 1):
            tanduk(m, P(0.19 * d, y - 0.03, 0.14), H @ V(0.05 * d, 1, 0.4), H @ V(0, 0, -0.2), 0.19 * s, 0.040 * s, KERTAS, 5, 8)
    if halus and jenis in (2, 4):
        for x in (-0.13, 0.0, 0.13):
            m.rod(P(x, 0.27, z(x, 0.27) + 0.012), P(x * 0.8, 0.39, z(x, 0.39) + 0.012), 0.018 * s, CAT, JUBAH_MERAH if jenis == 2 else KUNING, 6)


KULIT = (KHEKI, JINGGA, BULU_COKELAT, KREM, COKELAT)
SEPATU = (GENTENG, 1, MERAH, KUNING, HIJAU)


def pawai(m, jenis, fase=0.0, halus=False, dongak=0.0, lepas=False, tengok=0.0, mata=1.0, obor=False, gelisah=0.0, rambut=0):
    """Tahanan berkostum iblis menghadap +z, tinggi 1,95. fase = jumlah langkah."""
    n = 25 if halus else 9
    g = 0.026 if halus else 0.036
    w = WARNA_JUBAH[jenis]
    ay = sin(pi * fase)
    naik = 0.05 * abs(cos(pi * fase))
    for d in (-1, 1):
        kaki = V(0.15 * d, 0.05 + 0.16 * max(0.0, d * cos(pi * fase)), 0.24 * d * ay)
        m.rod(kaki + up * 0.05, V(0.13 * d, 0.62, 0), 0.062, CAT, KULIT[(jenis + 2) % 5], n if halus else 5)
        bola(m, kaki + V(0, 0.02, 0.05), V(0.085, 0.075, 0.15), CAT, garis=g if halus else 0, v=SEPATU[jenis], n=n if halus else 7, b=9 if halus else 5)
    r, y = np.array([0.40, 0.47, 0.45, 0.35, 0.29, 0.34, 0.30, 0.02]), np.array([0.40, 0.34, 0.42, 0.78, 1.08, 1.26, 1.36, 1.40])
    q = lathe(r, y + naik, n)
    a = np.arctan2(q[:, :, 0], q[:, :, 2])
    q[:3, :, 1] += (0.045 * np.sin(5 * a + 3 * jenis))[:3]
    q[:4, :, 2] += np.array([0.05, 0.05, 0.04, 0.02])[:, None] * ay
    N = normals(q)
    m.add(q, CAT, w, N, q)
    m.add(q + g * N, 3, n=N)
    putar(m, V(0, naik, 0), [0.315, 0.325, 0.315], [0.98, 1.03, 1.08], CAT, (EMAS, KUNING, MERAH, EMAS, KERTAS)[jenis], garis=0, n=n)
    for i, d in enumerate((-1, 1)):
        sh = V(0.29 * d, 1.24 + naik, 0)
        t = V(0.44 * d, 0.92 + naik, 0.20 - 0.26 * d * ay) if not (obor and d > 0) else V(0.42, 1.36 + naik, 0.34)
        if gelisah:
            t = V(0.17 * d, 1.16 + naik + 0.02 * gelisah, 0.36)
        if halus:
            tabung(m, sh, V(0.10 * d, -0.06, -0.06), t, 0, 0.9, 0.10, 0.12, CAT, w, g)
        else:
            m.rod(sh, t, 0.095, CAT, w, 6)
        bola(m, t, 0.075, CAT, garis=g if halus else 0, v=KULIT[(jenis + 2) % 5], n=11 if halus else 6, b=8 if halus else 5)
        if obor and d > 0:
            m.rod(t - up * 0.35, t + up * 0.85, 0.035, 44, 0.4, 6)
            putar(m, t + up * 0.78, [0.02, 0.09, 0.11, 0.02], [0, 0.03, 0.15, 0.16], CAT, BESI, garis=0, n=7)
    H = rot(tengok) @ tilt(-dongak)
    c = V(0, 1.62 + naik, 0.02)
    if lepas:
        bola(m, c, V(0.31, 0.33, 0.30), CAT, H, g, KULIT[(jenis + 2) % 5], n if halus else 10, 13 if halus else 8)
        bola(m, c + H @ V(0, 0.09, -0.055), V(0.325, 0.29, 0.29), CAT, H, g, (RAMBUT, GENTENG, UBAN, KUNING, RAMBUT_COKELAT)[(jenis + rambut) % 5], n if halus else 10, 13 if halus else 8)
        for d in (-1, 1):
            bola(m, c + H @ V(0.115 * d, 0.0, 0.275), V(0.062, 0.070, 0.03), PUTIH, H, 0, 0, 7, 5)
            bola(m, c + H @ V(0.115 * d, 0.0, 0.305), V(0.032, 0.040, 0.012), HITAM, H, 0, 0, 6, 5)
        bola(m, c + H @ V(0, -0.135, 0.265), V(0.075, 0.045, 0.025), CAT, H, 0, MULUT, 7, 5)
    else:
        bola(m, c + H @ V(0, 0.02, -0.06), V(0.36, 0.40, 0.31), CAT, H, g, w, n if halus else 9, 13 if halus else 7)
        topeng(m, c + H @ V(0, 0.02, 0.21), H, jenis, mata, halus, 0.86)
    return c, H


@lru_cache(None)
def cetak_pawai(jenis, fase, dongak, lepas, obor, mata=1.0):
    return Cetakan(lambda m: pawai(m, jenis, fase / 4, False, dongak / 10, lepas, 0.0, mata, obor, rambut=fase if lepas else 0))


def barisan(m, p, yaw, T, benih=0, jalan=1.0, dongak=0, lepas=None, laju=2.2, obor=0.16, mata=1.0, s=1.0, acak=None):
    """Banyak tahanan sekaligus. lepas = susunan bool: topengnya sudah jatuh. Mengembalikan letak obor."""
    # acak = sifat tetap tiap orang; tanpa ini semua topeng teracak ulang saat jumlah orang berubah
    r = np.random.default_rng(benih).random((5, len(p))) if acak is None else acak
    j = (r[0] * 5).astype(int)
    f = np.floor(4 * (laju * T + 0.35 * r[1])) % 8 if jalan else np.where(np.arange(len(p)) % 2, 0, 4) * 0
    f = np.broadcast_to(f, len(p)).astype(int)
    lp = np.zeros(len(p), bool) if lepas is None else np.asarray(lepas)
    ob = (r[2] < obor) & ~lp
    f = np.where(lp & (jalan == 0), (r[3] * 5).astype(int), f)
    kunci = j * 1000 + f * 10 + lp * 1 + ob * 2
    besar = s * (0.93 + 0.16 * r[4])
    for q in np.unique(kunci):
        i = kunci == q
        cetak_pawai(int(q // 1000), int(q % 1000 // 10), int(dongak), bool(q % 10 & 1), bool(q % 10 & 2), mata).taruh(m, p[i], yaw[i], besar[i])
    c, si = np.cos(yaw), np.sin(yaw)
    x, z = 0.42 * besar, 0.34 * besar
    h = np.stack((c * x + si * z, 2.36 * besar, -si * x + c * z), 1) + p
    return h[ob]


def bentuk_mahkota(a, c, H, g):
    """Mahkota emas berduri; c = tengah kepala."""
    K = lambda x, y, z: c + H @ V(x, y, z)
    for j in range(5):                                                         # mahkota
        t = (j - 2) * 0.52
        p = K(0.27 * sin(t), 0.27, 0.24 * cos(t) - 0.02)
        tanduk(a, p, H @ V(0.35 * sin(t), 1, 0.35 * cos(t)), V(0, 0, 0), 0.22 if j != 2 else 0.30, 0.062, EMAS, 4, 8)
    putar(a, c, [0.285, 0.315, 0.31, 0.27], [0.19, 0.20, 0.27, 0.28], CAT, EMAS, H, 0.94, g, 33)


# ------------------------------------------------------------ Raja Iblis, tinggi dasar 2,3 (dikali s)
def raja(m, T, o, yaw=0.0, s=1.0, tangan=None, kaki=None, noleh=0.0, dongak=0.0, buka=0.0, takut=0.0, pedang=0.0, bara_=1.0, lean=0.0, sapu=False, marah=1.0, lirik=(0.0, 0.0), arah_pedang=None, bob=0.0, siang=False, mahkota=True, genggam=False):
    """tangan = [kiri, kanan] di koordinat dasar; kaki sama. Mengembalikan titik kepala dunia dan ukurannya."""
    a = Mesh()
    a.eye = m.eye
    g = 0.030 / max(0.55, s) ** 0.55
    B = tilt(lean)
    hip = V(0, 0.80 + bob, 0)
    P = lambda x, y, z: hip + B @ V(x, y, z)
    L = 1.0 * bara_
    kaki = kaki or [V(-0.27, 0.0, 0.05), V(0.27, 0.0, 0.05)]
    for d, k in zip((-1, 1), kaki):
        atas = P(0.24 * d, 0.02, 0)
        tabung(a, atas, V(0.06 * d, 0, 0.10), k + up * 0.10, 0, 1, 0.21, 0.13, LAVA, L, g)
        bola(a, k + V(0, 0.10, 0.07), V(0.17, 0.12, 0.26), CAT, garis=g, v=BESI, n=17, b=11)
        for x in (-0.09, 0, 0.09):
            tanduk(a, k + V(x, 0.07, 0.29), V(0, -0.1, 1), V(0, -0.4, 0), 0.13, 0.045, TULANG, 4, 7)
    putar(a, hip, [0.02, 0.36, 0.44, 0.50, 0.60, 0.62, 0.50, 0.26, 0.02], [-0.16, -0.14, 0.0, 0.18, 0.50, 0.68, 0.86, 0.96, 0.97], LAVA, L, B, 0.80, g, 41)
    putar(a, hip, [0.42, 0.485, 0.50, 0.48, 0.42], [-0.12, -0.10, 0.0, 0.08, 0.09], CAT, JUBAH_MERAH, B, 0.86, g, 33)   # sabuk
    putar(a, hip, [0.30, 0.52, 0.46], [-0.40, -0.36, -0.10], CAT, JUBAH_MERAH, B, 0.80, g, 33)
    bola(a, P(0, 0.0, 0.415), V(0.23, 0.21, 0.05), CAT, B, g, EMAS, 21, 13)
    bola(a, P(0, 0.0, 0.44), V(0.135, 0.125, 0.05), CAT, B, g * 0.7, TULANG, 17, 11)
    for d in (-1, 1):
        bola(a, P(0.055 * d, 0.02, 0.482), V(0.042, 0.050, 0.022), HITAM, B, 0, 0, 11, 8)
        a.rod(P(0.030 * d, -0.13, 0.475), P(0.030 * d, -0.19, 0.465), 0.026, CAT, TULANG, 7)
        bola(a, P(0.57 * d, 0.76, 0), V(0.25, 0.21, 0.25), CAT, B @ roll(-0.25 * d), g, BESI, 21, 13)              # pelindung bahu
        for j in (-1, 0, 1):
            tanduk(a, P(0.60 * d, 0.92, 0.12 * j), B @ V(0.55 * d, 0.9, 0.25 * j), B @ V(0, 0.2, 0), 0.24, 0.055, EMAS, 4, 8)
    # jubah belakang berkibar
    u, w = np.meshgrid(np.linspace(-1, 1, 19), np.linspace(0, 1, 13))
    x = u * (0.52 + 0.42 * w)
    y = 0.90 - 1.62 * w + 0.03 * np.sin(9 * u) * w
    z = -0.47 - 0.14 * w - 0.26 * w * np.abs(np.sin(2.2 * u + 1.7 * T / max(1.0, s**0.4))) - 0.10 * (1 - u * u)
    q = np.stack((x, y, z), 2) @ B.T + hip
    N = normals(q, False)
    if N[6, 9, 2] > 0:
        q, N = q[:, ::-1], -normals(q[:, ::-1], False) * -1
    a.add(q, 175, 0, N, np.stack((u, w, 0 * u), 2) if q[0, 0, 0] * u[0, 0] > 0 else np.stack((-u, w, 0 * u), 2))
    a.add(q[:, ::-1] + V(0, 0, 0.02), CAT, MERAH, -N[:, ::-1], q[:, ::-1])
    # lengan
    tangan = tangan or [V(-0.95, 0.75, 0.25), V(0.95, 0.75, 0.25)]
    for d, t in zip((-1, 1), tangan):
        sh = P(0.55 * d, 0.70, 0)
        t = np.asarray(t, float)
        j = np.linalg.norm(t - sh)
        tabung(a, sh, B @ V(0.14 * d, -0.10, -0.14) * max(0.2, 1.4 - j), t, 0, 0.97, 0.155, 0.125, LAVA, L, g)
        arah = unit(t - sh)
        A = align(arah)
        putar(a, t - 0.25 * arah, [0.13, 0.165, 0.17, 0.15], [0, 0.02, 0.14, 0.16], CAT, EMAS, A, garis=g, n=21)
        bola(a, t, 0.155, LAVA, eye3, g, L, 17, 11)
        for i in range(0 if genggam and d < 0 else 4):                         # jari bercakar
            v = unit(arah + 0.55 * (A @ V(cos(2.1 * i), 0, sin(2.1 * i)))) if d < 0 or not (pedang > 0 or sapu) else unit(V(0.4 * cos(1.6 * i), 0.1, 1))
            a.rod(t + 0.10 * v, t + 0.26 * v, 0.045, LAVA, L, 8)
            tanduk(a, t + 0.25 * v, v, V(0, -0.2, 0), 0.10, 0.045, TULANG, 4, 7)
    # kepala
    H = B @ rot(noleh) @ tilt(-dongak)
    c = P(0, 1.10, 0.20)
    K = lambda x, y, z: c + H @ V(x, y, z)
    bola(a, c, V(0.345, 0.34, 0.32), LAVA, H, g, L * 0.8, 31, 19)
    bola(a, K(0, -0.17 - 0.12 * buka, 0.10), V(0.27, 0.16, 0.25), LAVA, H, g, L * 0.8, 25, 13)                     # rahang
    for d in (-1, 1):
        ujung = tanduk(a, K(0.21 * d, 0.22, 0.02), H @ V(0.95 * d, 0.35, 0.05), H @ V(-0.25 * d, 0.95, 0.10), 0.62, 0.115, BESI, 9, 13, g)
        bola(a, K(0.36 * d, 0.02, -0.02), V(0.15, 0.06, 0.04), LAVA, H @ roll(0.55 * d), g, L * 0.5, 11, 7)
    if mahkota:
        bentuk_mahkota(a, c, H, g)
    for d in (-1, 1):
        e = V(0.135 * d, 0.035, 0.285)
        if takut < 0.5:
            bola(a, K(*e), V(0.110, 0.066, 0.05), HITAM, H @ roll(0.42 * d * marah), 0, 0, 15, 9)
            bola(a, K(e[0], e[1], e[2] + 0.025), V(0.088, 0.046, 0.042), MATA, H @ roll(0.42 * d * marah), 0, 4 if not siang else 3, 15, 9)
            bola(a, K(e[0] - 0.02 * d + 0.03 * lirik[0], e[1] - 0.004 + 0.02 * lirik[1], e[2] + 0.060), V(0.020, 0.036, 0.012), HITAM, H, 0, 0, 9, 6)
        else:
            r = 0.105 * (0.9 + 0.1 * takut)
            bola(a, K(*e), V(r, r * 1.05, 0.055), PUTIH, H, 0.014 / max(0.6, s) ** 0.5, 0, 17, 11)
            bola(a, K(e[0] + 0.045 * lirik[0], e[1] + 0.045 * lirik[1], e[2] + 0.047), V(0.040, 0.046, 0.016), HITAM, H, 0, 0, 11, 8)
            bola(a, K(e[0] + 0.045 * lirik[0] - 0.012, e[1] + 0.045 * lirik[1] + 0.018, e[2] + 0.062), V(0.012, 0.013, 0.006), PUTIH, H, 0, 0, 7, 5)
        q0, q1 = K(0.045 * d, lerp(0.075, 0.185, takut), 0.325), K(0.25 * d, lerp(0.185, 0.135, takut), 0.27)
        a.rod(q0, q1, 0.036, CAT, BESI, 9)
        for q in (q0, q1):
            a.ball(q, 0.036, CAT, BESI, n=8, m=6)
    bola(a, K(0, -0.045, 0.325), V(0.055, 0.045, 0.045), LAVA, H, g * 0.6, L * 0.5, 13, 8)
    if takut < 0.5:
        h = 0.045 + 0.13 * buka
        bola(a, K(0, -0.165 - 0.05 * buka, 0.285), V(0.205, h, 0.075), PIJAR if not siang else CAT, H, 0, 0 if not siang else MULUT, 19, 11)
        bola(a, K(0, -0.165 - 0.05 * buka, 0.272), V(0.232, h + 0.028, 0.072), HITAM, H, 0, 0, 19, 11)
        for j, x in enumerate(np.linspace(-0.165, 0.165, 6)):
            z = 0.345 - 1.0 * x * x
            a.add(lathe([0.030, 0.003], [0, 0.085 + 0.03 * (j in (0, 5))], 7) @ align(H @ V(0, -1, 0.0)).T + K(x, -0.165 - 0.05 * buka + h * 0.95, z), CAT, KERTAS)
            if j % 2:
                a.add(lathe([0.026, 0.003], [0, 0.07], 7) @ align(H @ V(0, 1, 0.0)).T + K(x - 0.03, -0.165 - 0.05 * buka - h * 0.95, z), CAT, KERTAS)
    else:
        t = np.linspace(-1, 1, 9)
        p = [K(0.095 * x, -0.175 + 0.014 * sin(7 * x + 9 * T) - 0.022 * x * x, 0.345 - 0.2 * (0.095 * x) ** 2) for x in t]
        for x, y in zip(p, p[1:]):
            a.rod(x, y, 0.014, HITAM, 0, 7)
        for d in (-1, 1):
            tanduk(a, K(0.06 * d, -0.185, 0.34), H @ V(0, 1, 0.1), V(0, 0, 0), 0.07, 0.022, KERTAS, 4, 7)
    t = np.asarray(tangan[1], float)
    if pedang > 0.02:
        D = unit(np.asarray(arah_pedang if arah_pedang is not None else V(0.15, 1, 0.35), float))
        A = align(D)
        a.rod(t - 0.22 * D, t + 0.20 * D, 0.050, CAT, JUBAH_MERAH, 9)
        a.box(t + 0.22 * D, (0.46, 0.09, 0.13), CAT, EMAS, A)
        a.box(t + 0.22 * D, (0.51, 0.14, 0.18), 3, 0, A)
        bola(a, t - 0.25 * D, 0.075, CAT, garis=g, v=EMAS, n=11, b=8)
        W = 1.75 * pedang
        w0 = np.array([0.115, 0.13, 0.12, 0.135, 0.10, 0.012])
        h0 = np.array([0.24, 0.45, 0.80, 1.15, 1.45, 1.75]) * pedang + 0.02
        for side in (1, -1):
            q = np.stack((np.stack((-w0, h0, 0 * w0), 1), np.stack((0 * w0, h0, side * 0.035 + 0 * w0), 1), np.stack((w0, h0, 0 * w0), 1)), 1)
            q = q if side > 0 else q[:, ::-1]
            a.add(q @ A.T + t, LAVA, 1.6, uv=q * 0.8, closed=False)
        a.bilah = (t, D, W)
    if sapu:
        D = unit(np.asarray(arah_pedang if arah_pedang is not None else V(-0.1, -1, 0.35), float))
        sapu_(a, t - 0.55 * D, t + 0.72 * D, 0.8)
    R = rot(yaw)
    tempel(m, a, np.asarray(o, float), R, s)
    W_ = lambda p: np.asarray(o, float) + s * (R @ np.asarray(p, float))
    return dict(kepala=W_(c), H=R @ H, bahu=[W_(P(-0.55, 0.85, 0)), W_(P(0.55, 0.85, 0))], tangan=[W_(q) for q in tangan], bilah=None if pedang <= 0.02 else (W_(t), R @ D, s * W), W=W_, dunia=lambda x, y, z: W_(P(x, y, z)), K=lambda x, y, z: W_(K(x, y, z)), s=s)


def api_raja(m, T, k, kuat=1.0, warna=2, belakang=1.0):
    """Api hitam-merah menyelimuti badan Raja Iblis."""
    s = k["s"]
    r = np.random.default_rng(6).random((4, 34))
    p, u = [], []
    for j in range(34):
        a = 2 * pi * r[0, j]
        h = r[1, j]
        p.append(k["dunia"]((0.50 + 0.18 * h) * sin(a), -0.35 + 1.25 * h, -0.22 + 0.42 * cos(a) - 0.16))
        u.append((0.20 + 0.24 * r[2, j]) * (1.0 if cos(a) < 0.35 else 0.35))
    nyala(m, np.array(p), belakang * kuat * s * np.array(u), T * 0.75, 8, (0.0, 0.05, -0.12), 0.85, warna)
    q = [k["dunia"](0.60 * d + 0.12 * i, 0.93, -0.05) for d in (-1, 1) for i in (-1, 0, 1)] + [k["K"](0.13 * i, 0.30, -0.08) for i in (-2, -1, 0, 1, 2)]
    nyala(m, np.array(q), kuat * s * np.array([0.30, 0.36, 0.30, 0.30, 0.36, 0.30, 0.22, 0.30, 0.38, 0.30, 0.22]), T * 0.85, 9, (0.0, 0.1, -0.10), 0.8, 0)


def api_pedang(m, T, k, kuat=1.0, warna=0):
    if k["bilah"] is None:
        return
    t, D, W = k["bilah"]
    u = np.linspace(0.16, 0.98, 15)
    p = t + W * u[:, None] * D
    nyala(m, p - 0.02 * k["s"] * up, kuat * k["s"] * (0.24 - 0.10 * u) * (0.9 + 0.2 * np.sin(9 * T + 5 * u)), T, 12, (0.0, 0.05, -0.1), 0.75, warna)


def sapu_(m, a, b, s=1.0):
    """Sapu lidi; ujung sapu di b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    D = unit(b - a)
    A = align(D)
    m.rod(a, b, 0.034 * s, 44, 0.8, 9)
    m.rod(a, b, 0.056 * s, 3, 0, 9)
    putar(m, b, s * np.array([0.02, 0.07, 0.10, 0.17, 0.25, 0.24, 0.02]), s * np.array([-0.02, 0.0, 0.10, 0.24, 0.62, 0.66, 0.60]), CAT, KUNING, A, 0.62, 0.024 * s, 21)
    putar(m, b, s * np.array([0.085, 0.115, 0.125]), s * np.array([0.05, 0.08, 0.14]), CAT, MERAH, A, 0.68, 0, 17)
    for j in range(7):
        x = (j - 3) / 3
        m.rod(b + A @ (s * V(0.07 * x, 0.20, 0.085)), b + A @ (s * V(0.20 * x, 0.62, 0.135)), 0.010 * s, CAT, COKELAT, 5)


# ------------------------------------------------------------ kuda dan ksatria emas, menghadap +z
def kuda(m, o, yaw=0.0, s=1.0, fase=0.0, lari=0.0, halus=True, badan=KERTAS, R=None, dongak=0.0):
    R = rot(yaw) if R is None else R
    P = lambda x, y, z: o + s * (R @ V(x, y, z))
    n, b, g = (23, 13, 0.030 * s) if halus else (9, 7, 0.042 * s)
    naik = 0.10 * lari * sin(2 * pi * fase)
    bola(m, P(0, 1.42 + naik, 0), s * V(0.42, 0.46, 0.92), CAT, R, g, badan, n, b)
    bola(m, P(0, 1.38 + naik, 0.0), s * V(0.47, 0.44, 0.86), ZIRAH, R, 0, 0, n, b)                       # kain zirah emas
    if halus:
        bola(m, P(0, 1.46 + naik, 0.62), s * V(0.38, 0.44, 0.36), CAT, R, g, badan, n, b)
        bola(m, P(0, 1.46 + naik, -0.60), s * V(0.41, 0.44, 0.40), CAT, R, g, badan, n, b)
    for j, (x, z, f) in enumerate(((-1, 0.62, 0.0), (1, 0.62, 0.14), (-1, -0.62, 0.52), (1, -0.62, 0.66))):
        a = 2 * pi * (fase + f)
        kaki = V(0.22 * x, 0.08 + 0.42 * lari * max(0.0, sin(a)), z + 0.62 * lari * cos(a))
        atas = V(0.24 * x, 1.20 + naik, z)
        lutut = (kaki + atas) / 2 + V(0, 0, (0.20 if z > 0 else -0.12) * (0.4 + lari * max(0.0, sin(a))))
        for p, q, r0, r1 in ((atas, lutut, 0.17, 0.10), (lutut, kaki, 0.095, 0.075)):
            if halus:
                putar(m, P(*p), s * np.array([0.02, r0, r1, 0.02]), s * np.array([0, 0.02, np.linalg.norm(q - p), np.linalg.norm(q - p) + 0.02]), CAT, badan, align(R @ (q - p)), garis=g, n=13)
            else:
                m.rod(P(*p), P(*q), s * (r0 + r1) / 2, CAT, badan, 5)
        bola(m, P(*kaki), s * V(0.105, 0.09, 0.12), CAT, R, 0, ARANG, 9 if halus else 6, 6 if halus else 4)
    leher0, kepala = V(0, 1.62 + naik, 0.72), V(0, 2.38 + naik + 0.1 * dongak, 1.22 - 0.1 * dongak)
    d = kepala - leher0
    if halus:
        tabung(m, P(*leher0), 0.08 * s * (R @ V(0, 0.4, -1)), P(*kepala), 0, 1, 0.30 * s, 0.19 * s, CAT, badan, g)
    else:
        m.rod(P(*leher0), P(*kepala), 0.23 * s, CAT, badan, 7)
    H = R @ tilt(0.62 - 0.4 * dongak)
    q = lambda x, y, z: P(*kepala) + s * (H @ V(x, y, z))
    bola(m, q(0, 0, 0.06), s * V(0.20, 0.22, 0.26), CAT, H, g, badan, n, b)
    bola(m, q(0, -0.06, 0.36), s * V(0.145, 0.150, 0.26), CAT, H, g, badan, n, b)
    bola(m, q(0, 0.07, 0.24), s * V(0.165, 0.145, 0.34), ZIRAH, H, g if halus else 0, 0, n, b)            # pelindung muka
    for x in (-1, 1):
        if halus:
            bola(m, q(0.165 * x, 0.045, 0.16), s * V(0.045, 0.075, 0.075), PUTIH, H, 0.012 * s, 0, 13, 9)
            bola(m, q(0.200 * x, 0.040, 0.185), s * V(0.018, 0.045, 0.045), HITAM, H, 0, 0, 9, 7)
            bola(m, q(0.075 * x, -0.06, 0.60), s * V(0.022, 0.030, 0.018), HITAM, H, 0, 0, 7, 5)
        tanduk(m, q(0.11 * x, 0.17, -0.04), H @ V(0.25 * x, 1, -0.1), V(0, 0, 0), 0.22 * s, 0.07 * s, badan, 4, 7)
    for j in range(7 if halus else 4):                                         # surai
        u = j / (6 if halus else 3)
        p = lerp(leher0, kepala + V(0, 0.16, -0.05), u) + V(0, 0.10, -0.20 - 0.10 * lari * sin(6 * u + 2 * pi * fase))
        bola(m, P(*p), s * V(0.075, 0.17, 0.17), CAT, R, g if halus else 0, MERAH, 11 if halus else 6, 7 if halus else 5)
    a, c = V(0, 1.62 + naik, -0.92), V(0, 1.30 + naik + 0.25 * lari, -1.55 - 0.2 * lari)
    tabung(m, P(*a), 0.12 * s * up, P(*c), 0, 1, 0.09 * s, 0.13 * s, CAT, MERAH, g if halus else 0)
    return P, R


def ksatria(m, o, R=eye3, s=1.0, halus=True, duduk=True, tangan=None, tombak=True, pelindung=0.0, T=0.0):
    """Ksatria berzirah emas tertutup rapat. o = pinggul."""
    P = lambda x, y, z: o + s * (R @ V(x, y, z))
    n, g = (25, 0.028 * s) if halus else (9, 0.040 * s)
    putar(m, o, s * np.array([0.02, 0.30, 0.33, 0.30, 0.37, 0.33, 0.14]), s * np.array([-0.05, -0.04, 0.10, 0.28, 0.58, 0.74, 0.82]), ZIRAH, 0, R, 0.82, g, n)
    putar(m, o, s * np.array([0.335, 0.345, 0.335]), s * np.array([0.08, 0.13, 0.18]), CAT, MERAH, R, 0.84, 0, n)
    H = P(0, 1.12, 0.03)
    putar(m, H, s * np.array([0.02, 0.24, 0.31, 0.33, 0.30, 0.18, 0.02]), s * np.array([-0.32, -0.31, -0.18, 0.02, 0.20, 0.32, 0.35]), ZIRAH, 0, R, 1.0, g, n)
    Q = R @ tilt(-0.9 * pelindung)
    m.box(H + s * (Q @ V(0, 0.05, 0.315)), s * V(0.44, 0.055, 0.06), HITAM, 0, Q)
    m.box(H + s * (Q @ V(0, -0.10, 0.310)), s * V(0.045, 0.24, 0.06), HITAM, 0, Q)
    if halus:
        for x in (-0.12, 0.12):
            for y in (-0.08, -0.15):
                m.ball(H + s * (Q @ V(x, y, 0.29)), 0.022 * s, HITAM, n=7, m=5)
    for j in range(6 if halus else 3):                                         # jambul
        u = j / (5 if halus else 2)
        bola(m, H + s * (R @ V(0, 0.40 + 0.16 * sin(pi * u * 0.9), 0.10 - 0.52 * u)), s * V(0.085, 0.16, 0.13), CAT, R, g if halus else 0, MERAH, 11 if halus else 6, 8 if halus else 5)
    tangan = tangan or [V(-0.38, 0.30, 0.42), V(0.46, 0.34, 0.30)]
    for d, t in zip((-1, 1), tangan):
        sh, t_ = P(0.36 * d, 0.62, 0), P(*t)
        bola(m, sh, s * V(0.17, 0.15, 0.17), ZIRAH, R, g if halus else 0, 0, 15 if halus else 7, 9 if halus else 5)
        if halus:
            tabung(m, sh, s * (R @ V(0.10 * d, -0.08, -0.10)), t_, 0, 1, 0.095 * s, 0.085 * s, ZIRAH, 0, g)
        else:
            m.rod(sh, t_, 0.09 * s, ZIRAH, 0, 6)
        bola(m, t_, 0.10 * s, ZIRAH, R, g if halus else 0, 0, 13 if halus else 6, 9 if halus else 5)
    for d in (-1, 1):
        lutut = P(0.42 * d, -0.30, 0.30) if duduk else P(0.17 * d, -0.42, 0.06)
        kaki = P(0.46 * d, -0.78, 0.12) if duduk else P(0.18 * d, -0.84, 0.0)
        for a, b, r in ((P(0.18 * d, 0.0, 0.05), lutut, 0.13), (lutut, kaki, 0.105)):
            m.rod(a, b, r * s, ZIRAH, 0, 13 if halus else 6)
            if halus:
                m.rod(a, b, r * s + g, 3, 0, 13)
        bola(m, kaki + s * (R @ V(0, -0.02, 0.09)), s * V(0.10, 0.085, 0.19), ZIRAH, R, g if halus else 0, 0, 13 if halus else 6, 8 if halus else 5)
    if tombak:
        t = P(*tangan[1])
        D = unit(R @ V(0.0, lerp(1.0, 0.10, 1 if tombak == 2 else 0), 0.35 if tombak != 2 else 1.0))
        m.rod(t - 0.7 * s * D, t + 2.3 * s * D, 0.040 * s, 44, 0.7, 8 if halus else 5)
        A = align(D)
        m.add((lathe([0.02, 0.11, 0.01], [0, 0.06, 0.42], 9) * s) @ A.T + t + 2.25 * s * D, KROM)
        q = np.array([[[0, 1.15, 0], [0, 1.15, 0.85]], [[0, 1.75, 0], [0, 1.45, 0.95 + 0.06 * sin(9 * T)]], [[0, 2.1, 0], [0, 2.05, 0.75]]])
        Z = R @ V(0, 0, -1)
        X = unit(Z - D * (Z @ D))
        w = np.stack([np.stack([t + s * (y * D + z * X) for _, y, z in baris]) for baris in q])
        N = np.broadcast_to(unit(np.cross(D, X)), w.shape)
        m.add(w + 0.012 * s * N, CAT, MERAH, N)
        m.add(w[:, ::-1] - 0.012 * s * N, CAT, MERAH, -N)
    return H


@lru_cache(None)
def cetak_ksatria(f, lari, w):
    def g(m):
        kuda(m, V(0, 0, 0), 0, 1, f / 6, lari, False, (KERTAS, BULU_COKELAT, KREM)[w])
        ksatria(m, V(0, 1.86 + 0.10 * lari * sin(2 * pi * f / 6), -0.08), tilt(0.12 * lari), 1.0, False, True, tombak=2 if lari else 1)
    return Cetakan(g)


@lru_cache(None)
def cetak_jatuh(j):
    if j == 0:
        return Cetakan(lambda m: ksatria(m, V(0, 0, 0), eye3, 1.0, False, False, [V(-0.75, 0.75, 0.1), V(0.75, 0.75, 0.1)], tombak=False))
    return Cetakan(lambda m: kuda(m, V(0, -1.4, 0), 0, 1, 0.3, 0.8, False, KERTAS if j == 1 else BULU_COKELAT))


def taruh_bebas(m, cetak, p, R, s=1.0):
    """Taruh satu cetakan dengan putaran bebas."""
    v = np.array(cetak.v, "f4")
    v[:, :3] = v[:, :3] @ (s * R.T) + p
    v[:, 3:6] = v[:, 3:6] @ R.T
    m.v.append(v)
    m.i.append(cetak.i + m.count)
    m.count += len(v)


# ------------------------------------------------------------ kota malam
DINDING = (KERTAS, KREM, LANGIT, MERAHMUDA, GADING, SAGE, LAVENDER, JINGGA)
ATAPNYA = (JUBAH_UNGU, SIRAP, BATA, JUBAH_BIRU, JUBAH_MERAH)


def rumah_kota(m, o, yaw=0.0, w=7.0, d=8.0, h=6.6, dinding=0, atap=0, benih=0, wuwungan=False, t=None):
    """Rumah kayu tinggi beratap curam; depan (+z) berupa segitiga atap. wuwungan = papan datar di puncak untuk dilari."""
    A = rot(yaw)
    P = lambda x, y, z: o + A @ V(x, y, z)
    r = np.random.default_rng(benih).random(24)
    c = DINDING[dinding % 8]
    kotak(m, P(0, 1.35, 0), (w, 2.7, d), PAPAN_, ABU, A, 0.05)
    kotak(m, P(0, (h + 2.7) / 2, 0), (w + 0.5, h - 2.7, d + 0.5), PAPAN_, c, A, 0.05)
    kotak(m, P(0, 2.72, 0), (w + 0.7, 0.26, d + 0.7), CAT, COKELAT, A, 0.03)
    t = 0.95 * w / 2 * 1.15 if t is None else t
    W = w + 0.5
    for z, k in ((d / 2 + 0.25, 1), (-d / 2 - 0.25, -1)):
        q = np.array([[[-W / 2, h, z], [W / 2, h, z]], [[0, h + t, z]] * 2])
        q = q if k > 0 else q[:, ::-1]
        m.add(q @ A.T + o, PAPAN_, c, np.broadcast_to(A @ V(0, 0, k), q.shape))
        for x in (-W / 2 + 0.12, -W / 6, W / 6, W / 2 - 0.12):                  # rangka kayu
            m.box(P(x, (h + 2.8) / 2, z + 0.03 * k), (0.22, h - 2.8, 0.10), CAT, COKELAT, A)
        for y in (2.95, (h + 2.8) / 2 + 0.95, h):
            m.box(P(0, y, z + 0.04 * k), (W, 0.22, 0.10), CAT, COKELAT, A)
        for x in (-1, 1):
            m.box(P(x * W / 3, (h + 2.8) / 2 - 0.55, z + 0.03 * k), (0.18, 1.9, 0.08), CAT, COKELAT, A @ roll(x * 0.75))
        m.box(P(0, h + t * 0.42, z + 0.03 * k), (0.20, t * 0.84, 0.08), CAT, COKELAT, A)
        for x, y, u, l in ((0, (h + 2.8) / 2 + 0.05, 1.25, 1.45), (-W * 0.335, (h + 2.8) / 2 + 0.35, 0.0, 0), (0, h + t * 0.30, 0.95, 1.05), (-W * 0.29, 1.55, 1.25, 1.25), (W * 0.29, 1.55, 1.25, 1.25)):
            if u:
                hidup = r[int(7 * abs(x) + 5 * y) % 24] < 0.80
                zz = z + 0.08 * k if y > 2.8 else z + (0.08 - 0.25) * k
                kotak(m, P(x, y, zz), (u + 0.22, l + 0.22, 0.12), CAT, COKELAT, A, 0.02)
                m.box(P(x, y, zz + 0.05 * k), (u, l, 0.10), KACA, 1 if hidup else 0, A)
                m.box(P(x, y, zz + 0.09 * k), (0.08, l, 0.10), CAT, COKELAT, A)
                m.box(P(x, y, zz + 0.09 * k), (u, 0.08, 0.10), CAT, COKELAT, A)
        kotak(m, P(0, 1.15, z - 0.17 * k), (1.35, 2.3, 0.14), CAT, (MERAH, TOSCA, KUNING, 1, GENTENG)[benih % 5], A, 0.03)
    for x in (-1, 1):                                                           # jendela samping
        for zz in (-d * 0.27, d * 0.27):
            y = (h + 2.8) / 2 + 0.1
            hidup = r[int(9 + 3 * x + zz) % 24] < 0.75
            kotak(m, P(x * (W / 2 + 0.03), y, zz), (0.12, 1.5, 1.3), CAT, COKELAT, A, 0.02)
            m.box(P(x * (W / 2 + 0.08), y, zz), (0.10, 1.28, 1.08), KACA, 1 if hidup else 0, A)
            m.box(P(x * (W / 2 + 0.12), y, zz), (0.10, 1.28, 0.08), CAT, COKELAT, A)
        for zz in (-d / 2, 0, d / 2):
            m.box(P(x * (W / 2 + 0.03), (h + 2.8) / 2, zz), (0.10, h - 2.8, 0.22), CAT, COKELAT, A)
        L = np.hypot(W / 2 + 0.75, t * (W / 2 + 0.75) / (W / 2))
        kotak(m, P(x * (W / 4 + 0.16), h + t / 2 - 0.10, 0), (L, 0.26, d + 1.5), ATAP_, ATAPNYA[atap % 5], A @ roll(-x * np.arctan2(t, W / 2)), 0.05)
    kotak(m, P(0, h + t + 0.06, 0), (0.95 if wuwungan else 0.34, 0.24, d + 1.6), CAT, COKELAT, A, 0.04)
    return h + t + 0.18


def cerobong(m, p, h=2.2, w=0.95):
    kotak(m, p + up * h / 2, (w, h, w), 38, 0, garis=0.05)
    kotak(m, p + up * (h + 0.08), (w + 0.25, 0.22, w + 0.25), CAT, ABU, garis=0.04)


def tiang_lampion(m, p, sisi=1, warna=0):
    m.rod(p, p + up * 4.3, 0.075, CAT, BESI, 8)
    m.rod(p + up * 4.2, p + V(-0.75 * sisi, 4.2, 0), 0.05, CAT, BESI, 7)
    lampion(m, p + V(-0.70 * sisi, 3.62, 0), 0.34)


def lampion(m, c, r=0.3, v=0, halus=True):
    bola(m, c, r * V(1, 1.15, 1), LAMPION, garis=0.03, v=v, n=15 if halus else 8, b=9 if halus else 6)
    for y in (-1.12, 1.12):
        putar(m, c + up * (r * y - 0.05), [0.02, 0.45 * r, 0.45 * r, 0.02], [0, 0, 0.10, 0.10], CAT, BESI, garis=0, n=11 if halus else 6)


def menara(m, o, r=3.0, h=22.0, warna=JUBAH_ABU, atap=JUBAH_UNGU):
    putar(m, o, [r * 1.08, r, r, r * 1.22, r * 1.22, r * 0.9], [-1, 1, h, h + 0.8, h + 2.4, h + 2.4], PAPAN_, warna, garis=0.08, n=17)
    putar(m, o, [r * 1.45, r * 0.7, 0.04], [h + 2.3, h + 5.5, h + 11.0], ATAP_, atap, garis=0.08, n=17)
    for j in range(6):
        a = j * pi / 3 + 0.3
        for y in np.arange(5.0, h, 5.5):
            m.box(o + V(r * sin(a), y, r * cos(a)), (0.9, 1.9, 0.35), KACA, 1, rot(a))


# ------------------------------------------------------------ api, asap, dan sihir
_h = np.array([0, 0.10, 0.34, 0.74, 1.18, 1.62, 2.05])
_r = np.array([0.30, 0.50, 0.60, 0.50, 0.33, 0.17, 0.01])
_a = np.linspace(0, 2 * pi, 9)


def nyala(m, p, s, T, benih=0, condong=(0.0, 0.0, 0.0), gemuk=1.0, warna=0):
    """Lidah api sebanyak len(p); s = ukuran tiap lidah."""
    p = np.atleast_2d(np.asarray(p, float))
    s = np.broadcast_to(np.asarray(s, float), len(p))
    i = s > 0.03
    p, s = p[i], s[i]
    N = len(p)
    if not N:
        return
    f = np.random.default_rng(benih).random((3, len(i)))[:, i]
    kedut = 0.82 + 0.22 * np.sin(T * (8 + 5 * f[1]) + 6.3 * f[0])
    y = _h[None] * kedut[:, None]
    x = _r[None, :, None] * np.sin(_a)[None, None] * gemuk
    z = _r[None, :, None] * np.cos(_a)[None, None] * gemuk
    ay = 0.16 * _h[None] ** 1.5 * np.sin(T * (6 + 4 * f[2])[:, None] + 6.3 * f[0][:, None] - 2.4 * _h[None])
    az = 0.13 * _h[None] ** 1.5 * np.cos(T * (5 + 4 * f[1])[:, None] + 9 * f[2][:, None] - 2.0 * _h[None])
    q = np.stack((x + (ay + condong[0] * _h[None] ** 1.4)[..., None], np.broadcast_to((y + condong[1] * _h[None])[..., None], (N, 7, 9)), z + (az + condong[2] * _h[None] ** 1.4)[..., None]), 3) * s[:, None, None, None] + p[:, None, None]
    n = unit(np.stack((np.broadcast_to(np.sin(_a), (7, 9)), np.broadcast_to(np.linspace(-0.5, 0.6, 7)[:, None], (7, 9)), np.broadcast_to(np.cos(_a), (7, 9))), 2))
    v = np.empty((N * 63, 11), "f4")
    v[:, :3] = q.reshape(-1, 3)
    v[:, 3:6] = np.tile(n.reshape(-1, 3), (N, 1))
    v[:, 6] = np.repeat(f[0] * 9, 63)
    v[:, 7] = np.tile(np.repeat(_h / 2.05, 9), N)
    v[:, 8] = 0
    v[:, 9], v[:, 10] = API, warna
    m.v.append(v)
    m.i.append((np.arange(N, dtype="i4")[:, None] * 63 + triangles(7, 9) + m.count).ravel())
    m.count += N * 63


def kilau(m, c, s, ke, putaran=0.0):
    """Bintang kilap berujung empat, menghadap kamera."""
    if s < 0.01:
        return
    z = unit(ke - c)
    x = unit(np.cross(up, z))
    B = np.column_stack((x, np.cross(z, x), z)) @ roll(putaran)
    a = np.arange(9) * pi / 4
    r = np.where(np.arange(9) % 2 == 0, 1.0, 0.16) * s
    q = np.stack((np.zeros((9, 3)), np.stack((r * np.sin(a), r * np.cos(a), 0 * a), 1)), 0)
    m.add((q @ B.T + c)[::-1], PIJAR, 3, np.broadcast_to(z, q.shape))


@lru_cache(None)
def _bara(v, halus=False):
    return Cetakan(lambda m: m.ball(V(0, 0, 0), 1.0, PIJAR, v, n=10 if halus else 5, m=7 if halus else 4))


def bara(m, p, s, warna=0, halus=True):
    """Titik cahaya melayang."""
    p = np.atleast_2d(p)
    s = np.broadcast_to(np.asarray(s, float), len(p))
    i = s > 0.004
    if i.any():
        _bara(warna, halus).taruh(m, p[i], np.zeros(i.sum()), s[i])


def asap(m, p, r, larut, warna=0, benih=0, putar_=0.0):
    """Gumpalan asap sihir; larut 0..1 = makin habis."""
    p, r = np.atleast_2d(p), np.broadcast_to(np.asarray(r, float), len(np.atleast_2d(p)))
    larut = np.broadcast_to(np.asarray(larut, float), len(p))
    q = roundmesh(19, 13)
    q = q * (1 + 0.13 * np.sin(5.1 * q[:, :, 0] + 1.0) * np.sin(4.7 * q[:, :, 1]) + 0.10 * np.sin(7.3 * q[:, :, 2] + 2.0) * np.sin(6.1 * q[:, :, 0]))[..., None]
    for j, (c, s, l) in enumerate(zip(p, r, larut)):
        if l < 0.985 and s > 0.01:
            Q = rot(1.7 * j + benih + putar_) @ tilt(0.9 * j)
            w = q @ Q.T
            m.add(w * s + c, ASAP, warna + min(0.985, max(0.0, float(l))), unit(w), q + V(j * 1.3 + benih, j * 0.7, 0))


def lingkaran_sihir(m, c, r, T, buka=1.0, warna=1, R=eye3, putaran=0.6):
    """Lingkaran rune mendatar (atau diputar R) dengan jari-jari r."""
    if buka <= 0.01:
        return
    rr = np.linspace(0, 1, 5)[:, None]
    a = np.linspace(0, 2 * pi, 49)[None]
    x, z = rr * np.sin(a), rr * np.cos(a)
    q = np.stack((x * r, 0 * x, z * r), 2) @ R.T + c
    ph = int((putaran * T * 100) % 6283)
    uv = np.stack((x, z, np.full_like(x, 10.0 * ph + min(1.05, buka * 1.05))), 2)
    n = np.broadcast_to(R @ up, q.shape)
    m.add(q, RUNE, warna, n, uv)


def gelombang(m, c, r, h, habis, warna=1, n=65):
    """Dinding gelombang sihir melingkar."""
    if habis >= 1 or r <= 0.05:
        return
    t = np.linspace(0, 1, 6)[:, None]
    a = np.linspace(0, 2 * pi, n)[None]
    rr = r + 0.35 * h * t**1.5
    q = np.stack((rr * np.sin(a), h * t + 0 * a, rr * np.cos(a)), 2) + c
    uv = np.stack((np.broadcast_to(a * r * 0.55, (6, n)), np.broadcast_to(t, (6, n)), 0 * a + 0 * t), 2)
    m.add(q, GELOMBANG, warna + min(0.98, habis), None, uv)
    m.add(q[:, ::-1], GELOMBANG, warna + min(0.98, habis), None, uv[:, ::-1])


def sabetan(m, titik_, lebar, habis, warna=0):
    """Busur api bekas tebasan. titik_ (N,3) = jalur tengah, lebar (N,3) = arah lebar."""
    N = len(titik_)
    u = np.linspace(0, 1, N)
    w = np.linspace(0, 1, 5)
    b = np.sin(pi * np.clip(u * 0.96 + 0.02, 0, 1)) ** 0.6
    q = titik_[:, None] + (w[None, :, None] - 0.5) * lebar[:, None] * b[:, None, None]
    uv = np.stack(np.broadcast_arrays(u[:, None] * 6.0, w[None], 0.0), 2)
    v = warna + min(0.98, max(0.0, habis))
    m.add(q, SABETAN, v, None, uv, False)
    m.add(q[:, ::-1], SABETAN, v, None, uv[:, ::-1], False)


def retak(m, c, r, kuat, benih=0):
    """Retakan lava di jalan bekas injakan."""
    if kuat <= 0.02:
        return
    rr = np.linspace(0, 1, 4)[:, None]
    a = np.linspace(0, 2 * pi, 25)[None]
    x, z = rr * np.sin(a), rr * np.cos(a)
    q = np.stack((x * r, 0 * x, z * r), 2) + c
    m.add(q, RETAK, float(benih), np.broadcast_to(up, q.shape), np.stack((x, z, np.full_like(x, kuat)), 2))


def petir(m, a, b, tebal=0.16, benih=0, cabang=3):
    r = np.random.default_rng(benih)
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b - a)
    p = [lerp(a, b, t) + (0 if t in (0, 1) else 1) * 0.055 * L * V(*(r.random(3) * 2 - 1)) * V(1, 0.3, 1) for t in np.linspace(0, 1, 11)]
    for x, y in zip(p, p[1:]):
        m.rod(x, y, tebal, PETIR, 0, 6)
    for j in range(cabang):
        i = 3 + 2 * j
        q = p[i]
        for k in range(3):
            e = q + 0.075 * L * V(r.random() * 2 - 1, -0.8, r.random() * 2 - 1)
            m.rod(q, e, tebal * (0.55 - 0.13 * k), PETIR, 0, 5)
            q = e


def langit(m, T):
    q = roundmesh(49, 25)
    m.add(m.eye + 235 * q, LANGIT_, 0, -q, q)


def bulan(m, arah=(-0.10, 0.36, -0.93), r=17.0):
    c = m.eye + 205 * unit(V(*arah))
    m.ball(c, r, BULAN, n=33, m=21)


def percik(m, c, t, n=70, laju=9.0, benih=0, warna=0, umur=0.9, besar=0.10, berat=9.0, arah=None):
    """Percikan api dari satu benturan; t = detik sejak benturan."""
    if not 0 <= t < umur:
        return
    r = np.random.default_rng(benih).random((5, n))
    v = unit(np.stack((r[0] * 2 - 1, r[1] * 1.6 - 0.45, r[2] * 2 - 1), 1)) * (laju * (0.35 + 0.9 * r[3]))[:, None]
    if arah is not None:
        v = v + np.asarray(arah, float)
    for j in range(3):                                                         # ekor
        u = max(0.0, t - 0.022 * j)
        q = np.asarray(c, float) + v * u - np.array([0, berat, 0]) * u * u
        bara(m, q, besar * (1 - 0.28 * j) * (0.5 + r[4]) * (1 - t / umur) ** 0.7, warna)


def serpih(m, c, t, n=30, laju=8.0, benih=0, ukuran=0.4, warna=ABU, lantai=None, arah=(0, 0, 0)):
    """Pecahan batu terlempar."""
    if t < 0 or t > 2.2:
        return
    r = np.random.default_rng(benih).random((6, n))
    for j in range(n):
        v = laju * V(r[0, j] * 2 - 1, 0.3 + r[1, j], r[2, j] * 2 - 1) + np.asarray(arah, float)
        q = np.asarray(c, float) + v * t - V(0, 10 * t * t, 0)
        if lantai is not None and q[1] < lantai:
            continue
        if np.linalg.norm(q - m.eye) > 1.6:
            kotak(m, q, ukuran * V(0.5 + r[3, j], 0.4 + 0.6 * r[4, j], 0.5 + r[5, j]), CAT, warna, rot(6 * t + j) @ tilt(7 * t + 2 * j), 0.025)
