"""Benda cerita Goats: kambing, truk pemadam, rumah, api. Mesin repo tidak diubah."""

from functools import lru_cache
from math import cos, pi, sin

import numpy as np
from desa import papan_teks
from engine.core import Mesh, V, align, ease, eye3, lerp, roll, rot, roundmesh, tilt, triangles, unit, up
from tokoh import (ARANG, BATA, BULU_COKELAT, BULU_TUA, CAT, COKELAT, EK, EMAS, GADING, HIJAU, HITAM, KERTAS, KHEKI, KROM, KUNING, LANGIT, LIDAH, MERAH, MERAHMUDA, MINT, NAVY, PERAK, PUTIH, SAGE, SIRAP, WOL,
                   bola, putar, tabung)

TRUK, KACA, RUMPUT, SEMAK, GAUGE, DOMINO, PAPAN_, TENDA, ATAP_, API, BARA = 141, 142, 143, 144, 148, 149, 153, 154, 155, 106, 147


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


# ------------------------------------------------------------ kambing
def kambing(m, o, yaw=0.0, s=1.0, bulu=KERTAS, fase=0.0, langkah=0.0, turun=0.0, noleh=0.0, dongak=0.0, kunyah=None, naik=0.0, helm=False, mata=1.0, lirik=(0.0, 0.0), mangap=0.0, telinga=0.0, halus=True, belang=None):
    """Kambing menghadap +z, tinggi kepala sekitar 1,75. turun 0..1 = merumput, kunyah = fase mengunyah."""
    R = rot(yaw) @ tilt(-naik)
    P = lambda x, y, z: o + s * (R @ V(x, y, z))
    n, b, g = (19, 12, 0.026 * s) if halus else (9, 7, 0.030 * s)
    tua = belang if belang is not None else bulu
    muka_ = GADING if bulu == KERTAS and halus else tua
    bola(m, P(0, 0.93, -0.02), s * V(0.34, 0.37, 0.60), WOL, R, g, bulu, n, b)
    if halus:
        bola(m, P(0, 1.03, 0.36), s * V(0.27, 0.32, 0.28), WOL, R, g, bulu, n, b)
        if belang is not None:
            bola(m, P(0.17, 1.10, -0.18), s * V(0.20, 0.22, 0.27), WOL, R, 0, belang, 13, 9)
    bola(m, P(0, 1.20, -0.62), s * V(0.075, 0.15, 0.085), WOL, R @ tilt(0.5), g if halus else 0, bulu, 11 if halus else 6, 8 if halus else 4)
    ay = sin(pi * fase)
    for j, (x, z, f) in enumerate(((-1, 0.36, 1), (1, 0.36, -1), (-1, -0.38, -1), (1, -0.38, 1))):
        a = f * ay * langkah
        kaki = P(0.18 * x, 0.06 + 0.10 * max(0, f * cos(pi * fase)) * langkah, z + 0.24 * a)
        atas = P(0.19 * x, 0.78, z)
        if halus:
            tabung(m, atas, R @ V(0, 0, 0.03 * s * (1 if z > 0 else -1.5)), kaki, 0, 1, 0.105 * s, 0.062 * s, WOL, bulu, g)
            bola(m, kaki, s * V(0.075, 0.075, 0.09), HITAM, R, 0, 0, 9, 6)
        else:
            m.rod(kaki, atas, 0.075 * s, WOL, tua, 6)
    kepala = lerp(V(0, 1.66, 0.76), V(0, 0.42, 1.06), turun) + V(0, 0, 0.22 * sin(pi * turun))
    leher = V(0, 1.10, 0.42)
    h = P(*kepala)
    H = R @ rot(noleh) @ tilt(lerp(0.12, 0.85, turun) - dongak)
    d = h - P(*leher)
    if halus:
        tabung(m, P(*leher), 0.05 * s * (R @ V(0, 0, 1)), h - 0.05 * d, 0, 1, 0.215 * s, 0.150 * s, WOL, bulu, g)
    else:
        m.rod(P(*leher), h, 0.16 * s, WOL, bulu, 7)
    q = lambda x, y, z: h + s * (H @ V(x, y, z))
    bola(m, h, s * V(0.205, 0.215, 0.24), WOL, H, g, tua, n, b)
    ku = 0.0 if kunyah is None else sin(kunyah)
    buka = mangap + (0.0 if kunyah is None else 0.35 + 0.35 * cos(2 * kunyah))
    if halus:
        bola(m, q(0.055 * ku, -0.165 - 0.075 * buka, 0.215), s * V(0.110, 0.070, 0.165), WOL, H @ tilt(0.25 * buka), g, muka_, 15, 9)
        if buka > 0.25:
            bola(m, q(0.03 * ku, -0.125 - 0.035 * buka, 0.225), s * V(0.085, 0.045 * buka + 0.01, 0.165), CAT, H, 0, 18, 11, 7)
        bola(m, q(0, -0.075, 0.235), s * V(0.140, 0.115, 0.205), WOL, H, g, muka_, n, b)
        for x in (-1, 1):
            bola(m, q(0.052 * x, -0.045, 0.430), s * V(0.026, 0.018, 0.018), HITAM, H, 0, 0, 7, 5)
            e = V(0.118 * x, 0.085, 0.165)
            bola(m, q(*e), s * V(0.090, 0.095, 0.075), PUTIH, H, 0.014 * s, 0, 15, 10)
            bola(m, q(e[0] + 0.030 * lirik[0], e[1] + 0.03 * lirik[1] - 0.008, e[2] + 0.066), s * V(0.056, 0.024, 0.018), HITAM, H, 0, 0, 11, 7)
            if mata < 1:                                                       # kelopak setengah turun: wajah datar
                bola(m, q(e[0], e[1] + 0.098 * mata + 0.004, e[2] + 0.004), s * V(0.100, 0.075, 0.086), WOL, H, 0.010 * s, tua, 13, 9)
            bola(m, q(0.31 * x, 0.03 - 0.05 * telinga, -0.03), s * V(0.165, 0.048, 0.085), WOL, H @ roll(-x * (0.45 + 0.5 * telinga)), g, tua, 13, 8)
            bola(m, q(0.32 * x, 0.028 - 0.05 * telinga, 0.012), s * V(0.110, 0.028, 0.060), CAT, H @ roll(-x * (0.45 + 0.5 * telinga)), 0, MERAHMUDA, 9, 6)
            t = [V(x * (0.085 + 0.02 * j), 0.17 + 0.115 * j - 0.013 * j * j, -0.02 - 0.030 * j * j) for j in range(5)] if not helm else []
            for j, (a, c) in enumerate(zip(t, t[1:])):
                m.rod(q(*a), q(*c), s * (0.056 - 0.010 * j), CAT, KHEKI if j % 2 else COKELAT, 9)
                m.ball(q(*c), s * (0.054 - 0.010 * j), CAT, KHEKI if j % 2 else COKELAT, n=8, m=6)
        bola(m, q(0.03 * ku, -0.31 - 0.05 * buka, 0.20), s * V(0.055, 0.135, 0.050), WOL, H @ tilt(-0.25), 0.016 * s, bulu, 11, 8)
    else:
        bola(m, q(0, -0.08, 0.22), s * V(0.135, 0.125, 0.20), WOL, H, g, muka_, 8, 6)
        for x in (-1, 1):
            m.ball(q(0.125 * x, 0.075, 0.185), s * V(0.055, 0.06, 0.04), HITAM, n=6, m=5)
            m.rod(q(0.12 * x, 0.05, -0.02), q(0.42 * x, 0.0, -0.05), 0.055 * s, WOL, tua, 5)
            m.rod(q(0.09 * x, 0.15, -0.02), q(0.15 * x, 0.44, -0.24), 0.045 * s, CAT, KHEKI, 5)
    if helm:
        from tokoh import helm_api
        if halus:
            helm_api(m, q(0, 0.085, -0.02), H @ tilt(-0.12), MERAH, 0.50 * s)
        else:
            putar(m, q(0, 0.10, -0.02), 0.5 * s * np.array([0.7, 0.72, 0.54, 0.40, 0.01]), 0.5 * s * np.array([0.12, 0.17, 0.20, 0.52, 0.66]), CAT, MERAH, H, garis=0.02, n=11)
    return h, H


BULU = ((KERTAS, None), (KERTAS, BULU_COKELAT), (BULU_COKELAT, None), (BULU_TUA, None), (GADING, BULU_TUA))


@lru_cache(None)
def cetak_kambing(w, pose_, j, helm=False):
    b, l = BULU[w]
    return Cetakan(lambda m: kambing(m, V(0, 0, 0), 0, 1, b, j / 2, 1.0 if pose_ == 2 else 0.0, 0.95 if pose_ == 0 else 0.0, 0.25 * (j - 1.5) * (pose_ == 1), halus=False, belang=l, helm=helm))


def kawanan(m, p, yaw, T, benih=0, jalan=0.0, s=1.0, helm=0.0):
    """Banyak kambing sederhana. jalan = 0..1 bagian yang berjalan."""
    r = np.random.default_rng(benih).random((6, len(p)))
    w = (r[0] * 5).astype(int)
    pose_ = np.where(r[1] < jalan, 2, np.where(np.sin(0.9 * T + 40 * r[2]) > -0.1, 0, 1))
    j = np.where(pose_ == 2, np.floor(4.4 * T + 4 * r[3]) % 4, (4 * r[3]).astype(int)).astype(int)
    h = r[5] < helm
    p = np.array(p, float)
    p[:, 1] += np.where(pose_ == 2, 0.05 * np.abs(np.sin(8 * T + 9 * r[4])), 0.0)
    kunci = w * 100 + pose_ * 10 + j + 1000 * h
    for q in np.unique(kunci):
        i = kunci == q
        cetak_kambing(int(q % 1000 // 100), int(q % 100 // 10), int(q % 10), bool(q >= 1000)).taruh(m, p[i], yaw[i], s * (0.88 + 0.24 * r[4][i]))


# ------------------------------------------------------------ truk pemadam, menghadap +z, panjang 8
def roda_truk(m, c, R, a, r=0.66):
    Q = R @ roll(pi / 2)
    putar(m, c, [0.01, r * 0.8, r, r, r * 0.8, 0.01], [-0.24, -0.24, -0.17, 0.17, 0.24, 0.24], CAT, ARANG, Q, garis=0.03, n=25)
    for d in (-1, 1):
        putar(m, c, [0.01, 0.36, 0.36, 0.01], np.array([0.20, 0.20, 0.27, 0.29]) * d if d > 0 else np.array([-0.29, -0.27, -0.20, -0.20]), KROM, 0, Q, garis=0.015, n=17)
        for j in range(5):
            t = a + j * 2 * pi / 5
            m.ball(c + R @ V(0.29 * d, 0.21 * cos(t), 0.21 * sin(t)), 0.055, CAT, ARANG, n=7, m=5)


def truk(m, o, R=eye3, a=0.0, T=0.0, lampu=False, isi=None):
    P = lambda x, y, z: o + R @ V(x, y, z)
    K = lambda x, y, z, u, k, v=0, g=0.03, Q=eye3: kotak(m, P(x, y, z), u, k, v, R @ Q, g)
    for x in (-1, 1):
        for z in (2.55, -1.35, -2.85):
            roda_truk(m, P(1.24 * x, 0.66, z), R, a)
    K(0, 0.72, -0.1, (2.3, 0.34, 7.7), CAT, ARANG)
    K(0, 1.75, 2.62, (2.86, 1.62, 2.5), TRUK)                                   # kabin
    K(0, 2.92, 2.42, (2.74, 0.80, 2.1), TRUK, 1)
    K(0, 3.38, 2.42, (2.90, 0.16, 2.3), TRUK)
    K(0, 2.90, 3.48, (2.46, 0.72, 0.10), KACA)
    K(0, 2.90, 3.54, (0.07, 0.72, 0.05), CAT, ARANG, 0)
    for x in (-1, 1):
        K(1.39 * x, 2.90, 2.45, (0.08, 0.62, 1.55), KACA)
        K(1.44 * x, 1.72, 2.45, (0.05, 0.10, 0.36), KROM, 0, 0.012)
        K(1.445 * x, 1.32, 2.6, (0.03, 0.14, 2.5), CAT, EMAS, 0)
        K(1.68 * x, 2.75, 3.55, (0.10, 0.52, 0.26), KROM)                      # spion
        m.rod(P(1.40 * x, 2.55, 3.45), P(1.66 * x, 2.62, 3.55), 0.03, KROM, 0, 6)
    K(0, 1.52, 3.90, (1.55, 0.72, 0.08), KROM)                                  # kisi depan
    for j in range(5):
        K(-0.6 + 0.3 * j, 1.52, 3.95, (0.10, 0.60, 0.03), CAT, ARANG, 0)
    K(0, 0.92, 4.08, (3.0, 0.34, 0.42), KROM)
    for x in (-1, 1):
        Q = R @ tilt(pi / 2)
        putar(m, P(1.06 * x, 1.52, 3.86), [0.01, 0.25, 0.27, 0.24, 0.01], [0, 0, 0.10, 0.14, 0.16], KROM, 0, Q, garis=0.02, n=17)
        m.ball(P(1.06 * x, 1.52, 4.0), V(0.19, 0.19, 0.06), 46 if lampu else CAT, KERTAS, R, 13, 8)
    putar(m, P(0.0, 1.22, 4.28), [0.01, 0.22, 0.24, 0.17, 0.14, 0.10, 0.01], [0.0, 0.0, 0.02, 0.14, 0.26, 0.35, 0.36], 48, 0, R, garis=0.02, n=19)
    K(0, 1.98, -1.42, (2.86, 2.06, 5.3), TRUK)                                  # bak
    K(0, 3.06, -1.42, (2.98, 0.12, 5.42), KROM)
    for x in (-1, 1):
        K(1.445 * x, 1.32, -1.42, (0.03, 0.14, 5.3), CAT, EMAS, 0)
        for z in (0.40, -1.35, -3.10):
            K(1.45 * x, 2.16, z, (0.06, 1.16, 1.42), KROM, 0, 0.022)
            for j in range(5):
                K(1.485 * x, 1.76 + 0.2 * j, z, (0.02, 0.03, 1.36), CAT, SIRAP, 0)
        m.rod(P(1.40 * x, 3.32, 1.05), P(1.40 * x, 3.32, -3.95), 0.045, KROM, 0, 8)
        for z in (1.0, -0.6, -2.2, -3.9):
            m.rod(P(1.40 * x, 3.05, z), P(1.40 * x, 3.32, z), 0.04, KROM, 0, 7)
    for x in (-0.42, 0.42):                                                     # tangga
        m.rod(P(x, 3.72, 3.2), P(x, 3.55, -3.9), 0.065, CAT, KERTAS, 8)
    for j in range(13):
        z = 3.05 - 0.56 * j
        y = 3.72 - 0.17 * (3.2 - z) / 7.1
        m.rod(P(-0.42, y, z), P(0.42, y, z), 0.045, CAT, KERTAS, 7)
    for x, k in ((-0.85, MERAH), (0.85, NAVY)):                                 # lampu atap
        nyala = lampu and sin(9 * T + (0 if x < 0 else pi)) > 0
        putar(m, P(x, 3.46, 2.7), [0.22, 0.23, 0.18, 0.01], [0, 0.18, 0.30, 0.33], (72 if x < 0 else 46) if nyala else CAT, 0 if nyala else k, R, garis=0.02, n=17)
    papan_teks(m, P(0, 2.20, 3.92), 0.26, "FIRE", R, 0.05)
    if isi is not None:
        isi(m, P, R)


# ------------------------------------------------------------ bangunan kota kecil Amerika
def rumah(m, o, yaw=0.0, w=7.0, d=6.0, h=4.2, warna=LANGIT, atap=SIRAP, depan="teras", pintu=MERAH):
    A = rot(yaw)
    P = lambda x, y, z: o + A @ V(x, y, z)
    kotak(m, P(0, h / 2 - 0.3, 0), (w, h + 0.6, d), PAPAN_, warna, A, 0.05)
    t = 0.42 * w
    q = np.array([[[-w / 2, h, z], [w / 2, h, z]] for z in (d / 2 + 0.01,)] + [[[0, h + t, d / 2 + 0.01]] * 2])
    m.add(q @ A.T + o, PAPAN_, warna, np.broadcast_to(A @ V(0, 0, 1), q.shape))
    m.add((q * V(1, 1, -1))[:, ::-1] @ A.T + o, PAPAN_, warna, np.broadcast_to(A @ V(0, 0, -1), q.shape))
    L = np.hypot(w / 2 + 0.55, t * (w / 2 + 0.55) / (w / 2))
    for x in (-1, 1):
        kotak(m, P(x * (w / 4 + 0.13), h + t / 2 - 0.02, 0), (L, 0.20, d + 1.1), ATAP_, atap, A @ roll(-x * np.arctan2(t, w / 2)), 0.05)
        for y in ((1.75,) if h < 5 else (1.75, h - 1.3)):
            c = P(x * w * 0.30, y, d / 2 + 0.03)
            kotak(m, c, (1.35, 1.45, 0.12), CAT, KERTAS, A, 0.03)
            kotak(m, c + A @ V(0, 0, 0.05), (1.10, 1.20, 0.10), KACA, 1, A, 0)
            m.box(c + A @ V(0, 0, 0.08), (0.07, 1.2, 0.10), CAT, KERTAS, A)
            m.box(c + A @ V(0, 0, 0.08), (1.1, 0.07, 0.10), CAT, KERTAS, A)
    kotak(m, P(0, 1.25, d / 2 + 0.04), (1.35, 2.5, 0.14), CAT, pintu, A, 0.04)
    m.ball(P(0.45, 1.2, d / 2 + 0.16), 0.08, 48, 0, n=8, m=6)
    kotak(m, P(w * 0.28, h + t * 0.75, -d * 0.18), (0.75, 1.9, 0.75), 38, 0, A, 0.04)
    if depan == "teras":
        kotak(m, P(0, 0.12, d / 2 + 1.1), (w * 0.92, 0.24, 2.2), PAPAN_, KHEKI, A)
        kotak(m, P(0, 2.95, d / 2 + 1.15), (w * 0.98, 0.16, 2.5), ATAP_, atap, A @ tilt(0.16))
        for x in (-0.43, -0.16, 0.16, 0.43):
            kotak(m, P(x * w, 1.5, d / 2 + 2.1), (0.16, 2.7, 0.16), CAT, KERTAS, A, 0.025)
    elif depan == "tenda":
        kotak(m, P(0, 2.95, d / 2 + 0.8), (w * 0.86, 0.10, 1.8), TENDA, pintu, A @ tilt(0.42), 0.04)


def stasiun(m, o, pintu_buka=0.0, warna=BATA, tulisan="FIRE DEPT"):
    P = lambda x, y, z: o + V(x, y, z)
    kotak(m, P(0, 2.9, 0), (12, 6.4, 8), 38, 0, garis=0.05)
    kotak(m, P(0, 6.25, 0), (12.6, 0.35, 8.6), CAT, KERTAS, garis=0.05)
    m.box(P(0, 6.47, 0), (11.6, 0.12, 7.6), ATAP_, SIRAP)
    kotak(m, P(-3.6, 6.8, -1.2), (1.3, 0.7, 1.3), CAT, PERAK, garis=0.04)
    kotak(m, P(0.2, 6.75, 1.2), (0.8, 0.6, 0.8), CAT, PERAK, garis=0.04)
    kotak(m, P(4.3, 8.0, -0.5), (3.0, 4.0, 3.0), 38, 0, garis=0.05)                 # menara lonceng
    kotak(m, P(4.3, 10.15, -0.5), (3.5, 0.30, 3.5), CAT, KERTAS, garis=0.05)
    m.shape(P(4.3, 10.3, -0.5), [2.35, 0.02], [0, 2.3], ATAP_, SIRAP, rot(pi / 4), 5)
    putar(m, P(4.3, 8.1, 1.15), [0.01, 0.47, 0.50, 0.34, 0.26, 0.16, 0.01], [0, 0, 0.02, 0.30, 0.60, 0.78, 0.80], 48, 0, garis=0.03, n=21)
    for x in (-3.0, 1.35):
        kotak(m, P(x, 1.95, 4.02), (3.9, 4.0, 0.16), CAT, KERTAS, garis=0.04)
        kotak(m, P(x, 1.80, 4.08), (3.4, 3.7, 0.16), CAT, ARANG, garis=0)
        naik = 3.5 * pintu_buka
        for j in range(5):
            y = 0.40 + 0.72 * j + naik
            if y < 3.5:
                kotak(m, P(x, y, 4.18), (3.36, 0.66, 0.08), CAT, MERAH, garis=0.02)
                if j == 3:
                    for q in (-1, 0, 1):
                        kotak(m, P(x + 1.05 * q, y, 4.23), (0.8, 0.42, 0.05), KACA, 1, garis=0.015)
    if tulisan:
        papan_teks(m, P(-0.85, 5.05, 4.10), 0.92, tulisan, tebal=0.14)


def pohon(m, o, h=5.0, benih=0, warna=EK):
    r = np.random.default_rng(benih).random((3, 7)) - 0.5
    m.rod(o - up * 0.6, o + V(0.1 * h * r[0, 0], 0.55 * h, 0), 0.055 * h, 44, 0.3, 9)
    for j in range(6):
        c = o + h * V(0.34 * r[0, j], 0.66 + 0.30 * (r[1, j] + 0.1), 0.34 * r[2, j])
        bola(m, c, h * (0.21 + 0.07 * r[1, j]) * V(1.1, 0.85, 1.1), CAT, garis=0.05, v=warna if j % 3 else SAGE, n=13, b=9)


def menara_air(m, o):
    for x, z in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        m.rod(o + V(1.7 * x, -0.5, 1.7 * z), o + V(1.2 * x, 8.0, 1.2 * z), 0.13, CAT, PERAK, 8)
    for y in (2.6, 5.2):
        for a, b in (((-1, -1), (1, 1)), ((1, -1), (-1, 1))):
            k = 1.7 - 0.0625 * y
            m.rod(o + V(k * a[0], y - 1.2, k * a[1]), o + V(k * b[0], y + 1.2, k * b[1]), 0.05, CAT, PERAK, 6)
    putar(m, o + V(0, 8.0, 0), [0.01, 1.4, 2.2, 2.3, 2.3, 2.2, 0.1], [-0.7, -0.4, 0.1, 0.4, 2.6, 2.8, 4.1], CAT, MINT, garis=0.05, n=29)


def pagar(m, a, b, s=0.72):
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b - a)
    d = (b - a) / L
    R = rot(np.arctan2(-d[2], d[0]))
    for h in (0.42 * s, 0.95 * s):
        kotak(m, (a + b) / 2 + up * h, (L, 0.12, 0.06), CAT, KERTAS, R, 0.02)
    for j in range(int(L / 0.42) + 1):
        p = a + d * 0.42 * j
        kotak(m, p + up * 0.62 * s, (0.22, 1.24 * s, 0.08), CAT, KERTAS, R, 0.02)
        kotak(m, p + up * 1.24 * s, (0.155, 0.155, 0.075), CAT, KERTAS, R @ roll(pi / 4), 0.02)


def mawar(m, o, r=0.9, habis=0.0, benih=0):
    g = np.random.default_rng(benih).random((4, 26))
    for j in range(7):
        a = j * 2.4
        bola(m, o + r * V(0.45 * cos(a) * (j > 0), 0.55 + 0.35 * g[0, j], 0.40 * sin(a) * (j > 0)), r * V(0.44, 0.40, 0.42), CAT, garis=0.035, v=EK if j % 2 else HIJAU, n=13, b=9)
    for j in range(22):
        if g[3, j] < habis:
            continue
        th, ph = 2 * pi * g[1, j], 0.15 + 1.2 * g[2, j]
        c = o + r * V(0.92 * cos(th) * sin(ph), 0.62 + 0.62 * cos(ph), 0.88 * sin(th) * sin(ph))
        bunga(m, c, 0.13 * r / 0.9, MERAH if j % 3 else MERAHMUDA)


def bunga(m, c, r, v=MERAH):
    bola(m, c, r, CAT, garis=0.018, v=v, n=11, b=8)
    for j in range(5):
        a = j * 2 * pi / 5
        bola(m, c + r * V(0.72 * cos(a), 0.05, 0.72 * sin(a)), r * V(0.62, 0.55, 0.62), CAT, garis=0.014, v=v, n=9, b=6)


# ------------------------------------------------------------ rumput dan semak kering
def rumput(m, c, h, benih=0, nb=6, lebar=0.055, goyang=0.0, arah=(0.4, 1.0)):
    """c (N,3) pangkal rumpun. Q menyimpan pusat rumpun, supaya rumpun hilang utuh saat dimakan atau terbakar."""
    r = np.random.default_rng(benih)
    N = len(c)
    if not N:
        return
    h = np.broadcast_to(np.asarray(h, float), N)
    cc, hh = np.repeat(c, nb, 0), np.repeat(h, nb) * r.uniform(0.65, 1.1, N * nb)
    phi = r.uniform(0, 2 * pi, N * nb)
    out = np.stack((np.sin(phi), 0 * phi, np.cos(phi)), 1)
    side = np.stack((np.cos(phi), 0 * phi, -np.sin(phi)), 1)
    lean = r.uniform(0.10, 0.42, N * nb) * hh
    s = np.array([0, 0.40, 0.76, 1.0])
    g = np.broadcast_to(np.asarray(goyang, float), N)
    mid = cc[:, None] + out[:, None] * (0.05 + lean[:, None] * s**2)[..., None] + up * (hh[:, None] * (s - 0.17 * s**3))[..., None]
    mid = mid + V(arah[0], -0.25, arah[1]) * (np.repeat(g, nb)[:, None] * hh[:, None] * s**2)[..., None]
    w = side[:, None] * (lebar * np.array([0.8, 1.0, 1.15, 0.08]))[None, :, None]
    p = np.stack((mid - w, mid + w), 2).reshape(-1, 8, 3)
    M = len(p)
    a = np.empty((M * 8, 11), "f4")
    a[:, :3] = p.reshape(-1, 3)
    a[:, 3:6] = np.repeat(unit(out * 0.45 + up), 8, 0)
    a[:, 6], a[:, 8] = np.repeat(cc[:, 0], 8), np.repeat(cc[:, 2], 8)
    a[:, 7] = np.tile(np.repeat(s, 2), M)
    a[:, 9] = RUMPUT
    a[:, 10] = np.repeat(r.random(M), 8)
    m.v.append(a)
    m.i.append((np.arange(M, dtype="i4")[:, None] * 8 + triangles(4, 2) + m.count).ravel())
    m.count += M * 8


def semak(m, o, r=0.6, benih=0, garis=0.03, k=SEMAK):
    g = np.random.default_rng(benih).random((3, 6)) - 0.5
    for j in range(5):
        c = o + r * V(1.1 * g[0, j], 0.55 + 0.5 * (g[1, j] + 0.3), 1.0 * g[2, j])
        q = roundmesh(9, 7) * (r * V(0.62, 0.55, 0.60))
        n = unit(q / V(0.62, 0.55, 0.6) ** 2)
        uv = np.empty_like(q)
        uv[:, :, 0], uv[:, :, 2] = o[0], o[2]
        uv[:, :, 1] = np.clip((q[:, :, 1] + c[1] - o[1]) / (1.6 * r), 0, 1)
        m.add(q + c, k, 0, n, uv)
        if garis:
            m.add(q + c + garis * n, 3, n=n)


# ------------------------------------------------------------ api
_h = np.array([0, 0.10, 0.34, 0.74, 1.18, 1.62, 2.05])
_r = np.array([0.30, 0.50, 0.60, 0.50, 0.33, 0.17, 0.01])
_a = np.linspace(0, 2 * pi, 9)


def nyala(m, p, s, T, benih=0, condong=(0.0, 0.0, 0.0), gemuk=1.0):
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
    v[:, 9], v[:, 10] = API, 0
    m.v.append(v)
    m.i.append((np.arange(N, dtype="i4")[:, None] * 63 + triangles(7, 9) + m.count).ravel())
    m.count += N * 63


@lru_cache(None)
def _bara():
    return Cetakan(lambda m: m.ball(V(0, 0, 0), 1.0, BARA, n=5, m=4))


def bara(m, p, s):
    _bara().taruh(m, p, np.zeros(len(p)), s)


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
    m.add((q @ B.T + c)[::-1], CAT, KERTAS, np.broadcast_to(z, q.shape))
