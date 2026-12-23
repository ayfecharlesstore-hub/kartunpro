"""Tembok yang Ditertawakan Satu Desa. Waktu di dalam berkas ini selalu waktu narasi (T). Mesin repo tidak diubah."""

import sys
from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "umum"))
import desa  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
from desa import ATAP, BAMBU, HITAM, PUTIH, bentuk, kelapa, papan_teks  # noqa: E402
from engine.camera import Shot  # noqa: E402
from engine.core import Mesh, V, align, ease, eye3, lerp, normals, roll, rot, roundmesh, tilt, unit, up  # noqa: E402
from engine.scene import Scene  # noqa: E402
import tokoh as K_  # noqa: E402
from tokoh import bicara, melangkah, putar, tokoh  # noqa: E402

desa.TEKS = "PAK KADES"
LAUT, OMBAK, BETON, KEPITING, PENGGARIS, IKAN, BAJA, NISAN, PAYUNG, CAT, BELAHAN, PASIR, PANAH, TETES = range(120, 134)
MERAH, BIRU, KUNING, HIJAU, KREM, TOSCA, JINGGA, MERAHMUDA, COKELAT, GENTENG = range(10)

L0 = -0.75                   # permukaan laut biasa
ATAS = 20.0                  # tinggi tembok
KAFE = V(83.0, 0.0, -12.0)   # kafe di teluk sebelah
KUBUR = V(-1.5, 0.0, 51.0)
TERAS = (83.0, 91.0, 11.0)     # x, z, tinggi teras bukit di teluk sebelah
MODEL = V(-500.0, 0.0, 0.0)  # meja contoh gelombang
RODA = V(5.3, 2.25, 4.55)    # roda besi pintu


def S(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def tanah(x, z):
    """Tinggi tanah: pantai landai ke laut (-z), dua teluk, tiga punggung bukit, dan bukit di belakang desa (+z)."""
    x, z = np.asarray(x, float), np.asarray(z, float)
    pantai = np.maximum(-0.045 * np.maximum(0, -6 - z), -9.0)
    belakang = 24 * S(62, 120, z)
    sisi = 28 * S(-26, -40, x) + 28 * S(26, 40, x) * (1 - S(47, 62, x)) + 26 * S(108, 126, x)
    sisi = sisi * S(-52, -30, z)
    riak = 1 + 0.10 * np.sin(0.23 * x + 1) * np.sin(0.19 * z) + 0.05 * np.sin(0.61 * x) * np.cos(0.53 * z)
    y = pantai + np.maximum(belakang, sisi) * riak
    d = np.hypot((x - TERAS[0]) / 1.3, z - TERAS[1])
    return y + (TERAS[2] - y) * (1 - S(11, 21, d))


KUBUR[1] = float(tanah(KUBUR[0], KUBUR[2])) + 0.12


def bidik(nama, kunci, cahaya="noon", pusat=(0, 0, 0), lebar=20, sd=0.20, fast=()):
    """Kunci kamera; gerak diteruskan sedikit sebelum dan sesudah potongan supaya tidak tersentak di sambungan."""
    k = [np.r_[t, e, q, f] for t, e, q, f in kunci]
    for i, j, d in ((0, 1, -0.9), (-1, -2, 0.9)):
        laju = (k[j] - k[i]) / (k[j][0] - k[i][0])
        k.insert(0 if i == 0 else len(k), k[i] + laju * d)
    return Shot(nama, max(0, kunci[0][0]), [(float(x[0]), tuple(x[1:4]), tuple(x[4:7]), float(x[7])) for x in k], light=cahaya, shadow=(tuple(map(float, pusat)), lebar), sd=sd, fast=fast)


def bola(m, c, r, k, Q=eye3, garis=0.028, v=0, n=19, b=12):
    r = np.broadcast_to(np.asarray(r, float), 3)
    q = roundmesh(n, b) * r
    N = unit(q / r**2) @ Q.T
    p = q @ Q.T + c
    m.add(p, k, v, N, q)
    if garis:
        m.add(p + garis * N, 3, n=N)


def bidang(m, q, k, arah, v=0, uv=None):
    """Permukaan terbuka; arah normal dipaksa searah 'arah'."""
    n = normals(q, False)
    if (n * arah).sum(-1).mean() < 0:
        n = -n
    m.add(q, k, v, n, uv)


# ------------------------------------------------------------ cetakan untuk banyak benda sekaligus
class Cetakan:
    def __init__(self, gambar):
        m = Mesh()
        gambar(m)
        self.v, self.i = m.pack()

    def taruh(self, m, p, yaw, s, R=None):
        p, yaw, s = np.atleast_2d(p), np.atleast_1d(np.asarray(yaw, float)), np.atleast_1d(np.asarray(s, float))
        N, K = len(p), len(self.v)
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


# ------------------------------------------------------------ kepiting
def kepiting(m, o, s=1.0, yaw=0.0, fase=0.0, langkah=0.0, capit=0.0, lirik=0.0, alis=0.0, halus=True):
    """Kepiting menghadap +z. fase = putaran kaki, capit 0..1 = capit terangkat, lirik = arah mata."""
    R = rot(yaw)
    P = lambda x, y, z: o + s * (R @ V(x, y, z))
    n, b, g = (21, 13, 0.03 * s) if halus else (9, 6, 0)
    bola(m, P(0, 0.46, 0), s * V(0.62, 0.34, 0.46), KEPITING, R, 0.035 * s, 0, n, b)
    if halus:
        for d in (-1, 1):
            for j in range(3):
                bola(m, P(d * (0.16 + 0.13 * j), 0.77 - 0.05 * j, -0.05 + 0.02 * j), s * V(0.045, 0.02, 0.045), CAT, R, 0, MERAHMUDA, 9, 6)
        a = np.linspace(-1, 1, 7)
        for u, w in zip(a, a[1:]):
            m.rod(P(0.15 * u, 0.40 + 0.045 * u * u, 0.455 - 0.02 * u * u), P(0.15 * w, 0.40 + 0.045 * w * w, 0.455 - 0.02 * w * w), 0.016 * s, HITAM, 0, 6)
    for d in (-1, 1):
        q = P(0.20 * d, 1.06, 0.30)
        m.rod(P(0.17 * d, 0.66, 0.26), q, 0.045 * s, KEPITING, 0, 7)
        bola(m, q, 0.165 * s, PUTIH, R, g * 0.8, 0, n, b)
        bola(m, q + s * (R @ V(0.055 * lirik, 0.01, 0.135)), s * V(0.075, 0.085, 0.05), HITAM, R, 0, 0, 11, 7)
        if halus and alis:
            m.rod(P(0.06 * d, 1.24 + 0.02 * alis, 0.42), P(0.34 * d, 1.26 + 0.09 * alis * (d > 0), 0.38), 0.022 * s, HITAM, 0, 6)
        siku = P(0.80 * d, 0.50 + 0.25 * capit, 0.34)
        ujung = P(0.86 * d, 0.62 + 0.72 * capit, 0.66 - 0.20 * capit)
        m.rod(P(0.48 * d, 0.46, 0.24), siku, 0.07 * s, KEPITING, 0, 8)
        m.rod(siku, ujung, 0.07 * s, KEPITING, 0, 8)
        C = R @ rot(-0.25 * d) @ tilt(-0.9 * capit)
        bola(m, ujung + s * (C @ V(0, 0.02, 0.16)), s * V(0.19, 0.17, 0.24), KEPITING, C, g, 0, n, b)
        for e in (-1, 1):
            bola(m, ujung + s * (C @ V(0.105 * e, 0.03, 0.44)), s * V(0.06, 0.07, 0.17), KEPITING, C @ rot(-0.35 * e), g, 0, max(9, n - 8), 7)
        for j in range(3):
            w = fase + 2.1 * j + (pi if d > 0 else 0)
            ang = langkah * max(0.0, sin(w)) * 0.22
            geser = langkah * 0.16 * cos(w)
            z = 0.18 - 0.26 * j
            lutut = P(0.86 * d + geser, 0.56 + ang, z - 0.05 * j)
            m.rod(P(0.46 * d, 0.38, z * 0.8), lutut, 0.050 * s, KEPITING, 0, 6)
            m.rod(lutut, P(1.10 * d + geser, 0.02 + ang, z - 0.10 * j), 0.036 * s, KEPITING, 0, 6)


@lru_cache(None)
def cetak_kepiting(j):
    return Cetakan(lambda m: kepiting(m, V(0, 0, 0), 1.0, 0.0, j * 2 * pi / 6, 1.0, 0.75, 0, 0, False))


def kawanan(m, p, yaw, s, fase):
    j = (np.floor(fase * 6 / (2 * pi)).astype(int)) % 6
    for k in range(6):
        if (j == k).any():
            cetak_kepiting(k).taruh(m, p[j == k], yaw[j == k], s[j == k])


# ------------------------------------------------------------ ikan, jemuran, penggaris
def ikan(m, o, R, s=1.0, garis=0.022):
    """Ikan menggantung; kepala ke bawah (-y)."""
    bola(m, o, s * V(0.17, 0.46, 0.085), IKAN, R, garis, 0, 13, 9)
    for d in (-1, 1):
        bola(m, o + R @ (s * V(0.11 * d, 0.56, 0)), s * V(0.075, 0.17, 0.035), IKAN, R @ roll(-0.55 * d), garis, 0, 9, 7)
        bola(m, o + R @ (s * V(0.05, -0.28, 0.075 * d)), s * 0.045, HITAM, R, 0, 0, 8, 6)


@lru_cache(None)
def cetak_ikan():
    return Cetakan(lambda m: ikan(m, V(0, -0.62, 0), eye3))


def jemuran(m, o, yaw=0.0, lebar=3.4, t=0.0, goyang=0.05, jumlah=7):
    R = rot(yaw)
    P = lambda x, y, z: o + R @ V(x, y, z)
    for d in (-1, 1):
        for z in (-0.42, 0.42):
            m.rod(P(d * lebar / 2, 0, z), P(d * lebar / 2, 2.35, -z * 0.10), 0.055, BAMBU, 0, 8)
    for y in (2.22, 1.98):
        m.rod(P(-lebar / 2 - 0.25, y, 0), P(lebar / 2 + 0.25, y, 0), 0.05, BAMBU, 0, 8)
    x = np.linspace(-lebar / 2 + 0.3, lebar / 2 - 0.3, jumlah)
    p = o + np.stack([x, 0 * x + 2.0, 0 * x + 0.06 + goyang * np.sin(3.1 * t + x * 1.7)], 1) @ R.T
    cetak_ikan().taruh(m, p, np.full(jumlah, yaw + 0.25) + 0.25 * np.sin(2.1 * t + 2.3 * x), np.full(jumlah, 0.92))


def penggaris(m, o, R=eye3, panjang=1.0):
    """Penggaris 15 cm; o di tengah, sumbu panjang = y."""
    w = panjang * 0.24
    m.box(o, (w + 0.05, panjang + 0.05, 0.03), 3, 0, R)
    m.box(o, (w, panjang, 0.045), CAT, KUNING, R)
    for j in range(16):
        y = -panjang / 2 + panjang * (0.03 + 0.94 * j / 15)
        g = w * (0.52 if j % 5 == 0 else 0.30)
        for d in (-1, 1):
            m.box(o + R @ V(-w / 2 + g / 2, y, 0.025 * d), (g, panjang * 0.013, 0.006), HITAM, 0, R)
    m.box(o + R @ V(w * 0.27, 0, 0.026), (panjang * 0.42, w * 0.40, 0.004), 51, 0, R @ roll(pi / 2))


# ------------------------------------------------------------ perahu dan rumah
def perahu(m, o, yaw=0.0, warna=MERAH, miring=0.0, angguk=0.0, s=1.0, layar=False, cadik=True):
    R = rot(yaw) @ roll(miring) @ tilt(angguk)
    P = lambda x, y, z: o + s * (R @ V(x, y, z))
    u = np.linspace(-1, 1, 25)[:, None]
    a = np.linspace(2 * pi, 0, 33)[None]
    w = np.clip(1 - np.abs(u) ** 2.6, 0, 1) ** 0.75
    y0 = np.cos(a)
    bawah = np.where(y0 < 0, y0 * 0.62, y0 * 0.04) * w
    q = np.stack((0.68 * w * np.sin(a), bawah + 0.62 + 0.62 * np.abs(u) ** 2.4, np.broadcast_to(2.7 * u, a.shape[:0] + (25, 33))), 2)
    p = s * q @ R.T + o
    n = normals(p)
    if (n * (p - p.mean(1, keepdims=True))).sum(-1).mean() < 0:
        n = -n
    m.add(p, CAT, warna, n, q)
    m.add(p + 0.035 * s * n, 3, n=n)
    for d in (-1, 1):
        t = [P(0.70 * d * (1 - abs(x) ** 2.6) ** 0.75, 0.70 + 0.62 * abs(x) ** 2.4, 2.7 * x) for x in np.linspace(-0.97, 0.97, 15)]
        for e, f in zip(t, t[1:]):
            m.rod(e, f, 0.05 * s, CAT, KREM, 7)
    m.box(P(0, 0.70, 0.3), s * V(1.0, 0.07, 3.0), CAT, COKELAT, R)
    if cadik:
        for d in (-1, 1):
            m.rod(P(1.75 * d, 0.22, -1.9), P(1.75 * d, 0.22, 1.9), 0.085 * s, BAMBU, 0, 9)
            for z in (-1.1, 1.1):
                m.rod(P(0, 0.80, z), P(1.75 * d, 0.24, z), 0.05 * s, BAMBU, 0, 7)
    if layar:
        m.rod(P(0, 0.6, -0.2), P(0, 4.2, -0.2), 0.06 * s, CAT, COKELAT, 8)
        r, c = np.meshgrid(np.linspace(0, 1, 9), np.linspace(0, 1, 9), indexing="ij")
        q = np.stack((0.12 + 0.5 * np.sin(pi * c) * (1 - r * 0.6), 1.2 + 2.9 * r, -0.2 + 2.2 * c * (1 - r)), 2)
        for t in (1, -1):
            bidang(m, s * q @ R.T + o, CAT, R @ V(t, 0, 0), KREM)


def rumah(m, o, yaw=0.0, warna=TOSCA, s=1.0, tiang=1.3, lebar=5.0):
    """Rumah panggung nelayan."""
    R = rot(yaw)
    P = lambda x, y, z: o + s * (R @ V(x, y, z))
    B = lambda x, y, z, a, b, c, k, v=0.4, Q=eye3: m.box(P(x, y, z), s * V(a, b, c), k, v, R @ Q)
    w, d, h = lebar, 4.0, 2.7
    for x in (-w / 2 + 0.3, 0, w / 2 - 0.3):
        for z in (-d / 2 + 0.3, d / 2 + 0.7):
            m.rod(P(x, -1.5, z), P(x, tiang + (0 if z < 0 else 2.7), z), 0.12 * s, 44, 0.4, 9)
    B(0, tiang, 0.55, w + 0.5, 0.2, d + 1.5, 44, 0.75)
    B(0, tiang + 0.1 + h / 2, 0, w, h, d, CAT, warna)
    for j in range(5):
        B(0, tiang + 0.45 + 0.54 * j, 0, w + 0.06, 0.05, d + 0.06, CAT, COKELAT)
    for x in (-w / 2, w / 2):
        for z in (-d / 2, d / 2):
            B(x, tiang + 0.1 + h / 2, z, 0.2, h, 0.2, CAT, KREM)
    for side in (1, -1):
        f = d / 2 * side
        B(-0.9, tiang + 1.15, f + 0.05 * side, 1.15, 2.1, 0.1, CAT, COKELAT)
        B(-0.9, tiang + 1.15, f + 0.10 * side, 0.92, 1.9, 0.08, CAT, KUNING)
        B(1.15, tiang + 1.55, f + 0.05 * side, 1.35, 1.15, 0.12, CAT, KREM)
        B(1.15, tiang + 1.55, f + 0.11 * side, 1.1, 0.9, 0.08, 46)
        B(1.15, tiang + 1.55, f + 0.16 * side, 0.07, 0.95, 0.06, CAT, KREM)
        B(1.15, tiang + 1.55, f + 0.16 * side, 1.15, 0.07, 0.06, CAT, KREM)
        for e in (-1, 1):
            B(1.15 + 0.93 * e, tiang + 1.55, f + 0.09 * side, 0.42, 1.15, 0.08, CAT, BIRU)
    y = tiang + 0.1 + h
    for side in (-1, 1):                                                       # atap genteng
        q = np.array([[[side * (w / 2 + 0.75), y - 0.35, z], [0, y + 1.75, z]] for z in (-d / 2 - 0.75, d / 2 + 1.35)])
        bidang(m, s * q @ R.T + o, CAT, R @ V(side, 1.4, 0), GENTENG)
        bidang(m, s * (q - V(0, 0.16, 0)) @ R.T + o, CAT, R @ V(-side, -1.4, 0), COKELAT)
        A = roll(side * -np.arctan2(2.1, w / 2 + 0.75))
        L = np.hypot(2.1, w / 2 + 0.75)
        for j in range(5):
            f = (j + 0.5) / 5
            B(side * (w / 2 + 0.75) * (1 - f), y - 0.35 + 2.1 * f + 0.05, 0.3, L / 5 + 0.06, 0.11, d + 2.2, CAT, GENTENG, A @ roll(0.05 * side))
        z = side * d / 2
        q = np.array([[[-w / 2, y, z], [w / 2, y, z]], [[-0.02, y + 1.6, z], [0.02, y + 1.6, z]]])
        bidang(m, s * q @ R.T + o, CAT, R @ V(0, 0, side), warna)
    B(0, y + 1.82, 0.3, 0.34, 0.2, d + 2.3, CAT, COKELAT)
    for j in range(4):                                                         # tangga
        B(-0.9, tiang - 0.12 - 0.33 * j, d / 2 + 1.45 + 0.3 * j, 1.2, 0.1, 0.34, 44, 0.8)


# ------------------------------------------------------------ dunia tetap
def dunia(m):
    x = np.unique(np.concatenate((np.arange(-150, 211, 6.0), np.arange(-46, 128, 2.0))))
    z = np.unique(np.concatenate((np.arange(-420, -130, 20.0), np.arange(-130, 134, 2.4), np.arange(134, 200, 10.0))))
    X, Z = np.meshgrid(x, z)
    q = np.stack((X, tanah(X, Z), Z), 2)
    m.add(q, 20, n=-normals(q, False))
    X, Z = np.meshgrid(np.linspace(-90, 90, 31) + MODEL[0], np.linspace(-120, 60, 31))
    q = np.stack((X, 0 * X, Z), 2)
    m.add(q, 20, n=-normals(q, False))
    u = np.linspace(0, 1, 9)
    for gx, gz, r, h in ((-60, 190, 90, 60), (40, 215, 95, 78), (130, 190, 90, 62), (230, 120, 90, 60), (-190, 100, 90, 58), (-190, -10, 60, 34), (250, 0, 70, 40)):
        m.shape(V(gx, -6, gz), r * (1 - u) ** 1.35 + 4 * u, h * u, 21, n=33)
    for gx, gz, r, h in ((-60, -130, 60, 34), (20, -150, 80, 48), (90, -130, 60, 30)):
        m.shape(MODEL + V(gx, -4, gz), r * (1 - u) ** 1.35 + 4 * u, h * u, 21, n=33)
    for x, z, a, w, t in ((-18, 17, 0.35, TOSCA, 1.3), (-10.5, 27, 0.15, KREM, 1.1), (12, 25, -0.2, MERAHMUDA, 1.2), (19.5, 16.5, -0.45, KUNING, 1.4), (-20, 36, 0.4, JINGGA, 1.2), (9.5, 37, 0.0, TOSCA, 1.2),
                          (21, 35, -0.35, KREM, 1.3), (-13, 44, 0.2, BIRU, 1.2), (17, 46, -0.1, KUNING, 1.2), (70, 20, 0.3, KREM, 1.2), (97, 22, -0.3, TOSCA, 1.2)):
        rumah(m, V(x, float(tanah(x, z)), z), a, w, 1.0, t)
    for i, (x, z, h) in enumerate(((-23, 9, 10), (24, 8.5, 11), (-14, 21, 9), (7.5, 30, 10), (-26, 29, 12), (26, 27, 12), (-8.5, 38, 11), (-15, 55, 11), (13, 53, 12),
                                   (66, 6, 11), (102, 2, 12), (76, 16, 10), (92, 14, 12), (105, 16, 12), (62, 28, 11), (-32, 60, 11), (-20, 66, 12), (10, 68, 11), (30, 62, 12), (71, 86, 10), (97, 84, 11))):
        kelapa(m, V(x, float(tanah(x, z)) - 0.1, z), h, i * 1.9)
    for i, (x, z, h) in enumerate(((-9, -12, 11), (10, -15, 12), (-17, -20, 13), (19, -10, 11), (3, -30, 12))):
        kelapa(m, MODEL + V(x, 0, z), h, i * 2.3)


# ------------------------------------------------------------ laut
XL = np.unique(np.concatenate(((-1600, -900, -500, -300), np.linspace(-200, 260, 31), np.linspace(-44, 126, 70), (330, 560, 960, 1700))))


def laut(m, T, L=L0, z0=-4.0, ombak=1.0, buih=0.0):
    z = np.concatenate((np.linspace(z0, z0 - 60, 41), np.linspace(z0 - 66, z0 - 160, 18), -np.geomspace(-(z0 - 185), 2200, 12)))
    X, Z = np.meshgrid(XL, z[::-1])
    y = L + ombak * (0.05 * np.sin(0.42 * Z + 1.5 * T + 0.5 * np.sin(0.2 * X)) + 0.035 * np.sin(0.31 * X - 0.27 * Z + 1.1 * T))
    q = np.stack((X, y, Z), 2)
    d = y - tanah(X, Z)
    m.add(q, LAUT, 0, -normals(q, False), np.stack((d, 0 * d, buih * np.exp(-np.maximum(0, z0 - Z) / 11.0)), 2))


def gelombang(m, T, zf, A, L, x0=-60.0, x1=62.0, lengkung=1.0, buntut=1.0):
    """Ombak besar menuju +z. zf = letak bibir, A = tinggi di atas L."""
    x = np.linspace(x0, x1, 121)
    # potongan melintang (z relatif, y relatif); s 0 = kaki depan, 0.5 = bibir, 1 = belakang
    k = np.array([[0.62, 0.0], [0.40, 0.05], [0.18, 0.18], [0.03, 0.40], [-0.02, 0.62], [0.05, 0.82], [0.20 * lengkung, 0.95], [0.31 * lengkung, 0.955], [0.26 * lengkung, 1.0], [0.08, 1.04],
                  [-0.30, 1.0], [-0.9, 0.86], [-1.9, 0.66], [-3.4, 0.45], [-5.5, 0.25], [-9.0, 0.0]])
    from scipy.interpolate import PchipInterpolator
    s0 = np.r_[np.linspace(0, 0.5, 9), np.linspace(0.5, 1, 8)[1:]]
    s = np.r_[np.linspace(0, 0.5, 27), np.linspace(0.5, 1, 20)[1:]]
    k = PchipInterpolator(s0, k)(s)
    a = A * (1 + 0.055 * np.sin(0.33 * x + 1.7 * T) + 0.035 * np.sin(0.81 * x - 2.3 * T))
    geser = 0.8 * np.sin(0.21 * x + 0.9 * T) + 0.35 * np.sin(0.67 * x - 1.6 * T)
    Zr = zf + geser * min(1, A / 6) + k[:, :1] * A * np.where(s[:, None] > 0.62, buntut, 1.0)
    Y = L + k[:, 1:] * a
    q = np.stack((np.broadcast_to(x, Y.shape), Y, Zr), 2)
    n = normals(q, False)
    if n[len(s) // 4 * 3, 60, 1] < 0:
        n = -n
    uv = np.stack((np.broadcast_to(s[:, None], Y.shape), np.broadcast_to(k[:, 1:], Y.shape), 0 * Y), 2)
    m.add(q, OMBAK, 0, n, uv)
    r = np.random.default_rng(31).random((7, 900))                           # buih dan percikan di bibir
    xx = x0 + (x1 - x0) * r[0]
    hid = (r[1] + 1.3 * T) % 1
    ay = np.interp(xx, x, a)
    az = np.interp(xx, x, geser) * min(1, A / 6) + zf
    p = np.stack((xx, L + ay * (0.97 + 0.10 * r[2]) + 0.10 * A * hid * (1 - 1.5 * hid), az + A * (0.10 + 0.26 * r[3]) + 0.10 * A * hid), 1)
    m.air.emit(p, A * (0.006 + 0.017 * r[4] ** 2), 0.95 * (1 - hid), 0, r[5])
    m.air.emit(p[:260], A * (0.03 + 0.05 * r[4, :260]), 0.16 * (1 - hid[:260]), 2, r[5, :260])
    n2 = 420
    p = np.stack((xx[:n2], L + ay[:n2] * (1.0 + 0.16 * r[2, :n2] * hid[:n2]), az[:n2] + A * (0.05 + 0.45 * r[3, :n2])), 1)
    m.air.emit(p, 0.03 + 0.06 * r[4, :n2], 0.9 * (1 - hid[:n2]), 0, r[5, :n2])


def ciprat(m, c, a, r=1.0, tinggi=3.0, lebar=(1, 1), n=240, benih=3, kabut=True):
    """Air terpercik dari titik c, umur a detik."""
    if not 0 < a < 1.5:
        return
    q = np.random.default_rng(benih).random((6, n))
    phi = 2 * pi * q[0]
    vx = np.stack((np.cos(phi) * lebar[0], 0 * phi, np.sin(phi) * lebar[1]), 1) * (r * (0.3 + 1.7 * q[1]))[:, None]
    p = c + vx * a * 1.4
    p[:, 1] += (tinggi * 2.6 * (0.35 + 0.65 * q[2])) * a - 7.5 * a * a * max(1, tinggi / 4)
    p[:, 0] += (q[5] - 0.5) * r
    m.air.emit(p, r * (0.035 + 0.07 * q[3] ** 2), 0.95 * (1 - a / 1.5), 0, q[4])
    if kabut:
        k = n // 3
        m.air.emit(p[:k], r * (0.30 + 0.7 * a) * (0.5 + q[3, :k]), 0.26 * (1 - a / 1.5) ** 1.5, 2, q[4, :k])


# ------------------------------------------------------------ tembok
def tembok(m, H=ATAS, pintu=0.0, basah=0.0, perancah=0.0, atas=True):
    """Tembok beton di z = -3.5..3.5 dengan lubang pintu di tengah. pintu 0 = terbuka, 1 = tertutup."""
    w = 40.0
    lb, tl = 3.2, 7.2
    for d in (-1, 1):
        m.box(V(d * (w + lb) / 2, H / 2 - 2, 0), (w - lb, H + 4, 7.0), BETON, basah)
        for x in np.arange(8.2, 38, 7.4):
            for z in (-1, 1):
                m.box(V(d * x, H / 2 - 2, 3.75 * z), (1.5, H + 4, 1.0), BETON, basah)
    if H > tl:
        m.box(V(0, (H + tl) / 2, 0), (2 * lb, H - tl, 7.0), BETON, basah)
        for z in (-1, 1):
            m.box(V(0, tl + 0.35, 3.62 * z), (2 * lb + 1.6, 0.9, 0.6), BETON, basah)
            for d in (-1, 1):
                m.box(V(d * (lb + 0.45), tl / 2 - 0.5, 3.62 * z), (0.9, tl + 1.0, 0.6), BETON, basah)
        y = lerp(tl + 3.6, 3.6, pintu)                                       # daun pintu baja, naik turun di sisi desa
        m.box(V(0, y, 3.72), (2 * lb + 0.5, 7.3, 0.34), 3)
        m.box(V(0, y, 3.75), (2 * lb + 0.4, 7.2, 0.40), BAJA)
        for d in (-1, 1):
            m.rod(V(d * 2.4, y + 3.5, 4.05), V(d * 2.4, tl + 8.6, 4.05), 0.06, 35, 0, 7)
            m.box(V(d * (lb + 0.42), tl + 1.2, 4.05), (0.35, 16.0 - 0.6, 0.5), 35)
        m.box(V(0, tl + 8.8, 4.05), (2 * lb + 1.6, 0.5, 0.7), 35)
    if atas:
        m.box(V(0, H + 0.08, 0), (2 * w, 0.22, 7.6), BETON)
        m.box(V(0, H + 0.62, -3.35), (2 * w, 1.05, 0.5), BETON)
        m.box(V(0, H + 1.18, -3.35), (2 * w, 0.12, 0.7), BETON)
        for x in np.arange(-38, 38.1, 3.8):
            m.rod(V(x, H + 0.1, 3.4), V(x, H + 1.1, 3.4), 0.055, CAT, KREM, 7)
        for y in (0.65, 1.1):
            m.rod(V(-38, H + y, 3.4), V(38, H + y, 3.4), 0.05, CAT, KREM, 7)
    if perancah:
        for x in np.arange(-21, 21.1, 3.5):
            if abs(x) < 3.4:
                continue
            for z in (4.6, 6.2):
                m.rod(V(x, 0, z), V(x + 0.1 * sin(x), H * perancah + 1.6, z), 0.085, BAMBU, 0, 7)
        for y in np.arange(3.2, H * perancah + 0.5, 3.2):
            for d in (-1, 1):
                for z in (4.6, 6.2):
                    m.rod(V(3.3 * d, y, z), V(21.6 * d, y + 0.12 * sin(y), z), 0.07, BAMBU, 0, 7)
                m.box(V(12.4 * d, y + 0.12, 5.4), (18.0, 0.12, 1.5), 44, 0.8)
                m.rod(V(4 * d, y - 3.0, 6.3), V(10 * d, y, 6.3), 0.06, BAMBU, 0, 7)
                m.rod(V(18 * d, y - 3.0, 6.3), V(12 * d, y, 6.3), 0.06, BAMBU, 0, 7)


def roda(m, a=0.0):
    """Roda besi pemutar pintu, menghadap desa."""
    m.box(RODA + V(0, -1.35, -0.55), (0.75, 2.1, 0.6), BETON)
    m.box(RODA + V(0, 0, -0.45), (0.9, 0.9, 0.5), CAT, BIRU)
    m.rod(RODA - V(0, 0, 0.4), RODA + V(0, 0, 0.12), 0.13, 35, 0, 10)
    u = np.linspace(0, 2 * pi, 33)
    p = [RODA + V(0.95 * cos(x), 0.95 * sin(x), 0.05) for x in u]
    for e, f in zip(p, p[1:]):
        m.rod(e, f, 0.085, CAT, MERAH, 9)
    for j in range(5):
        x = a + j * 2 * pi / 5
        m.rod(RODA + V(0, 0, 0.05), RODA + V(0.95 * cos(x), 0.95 * sin(x), 0.05), 0.055, CAT, MERAH, 8)
        q = RODA + V(0.95 * cos(x), 0.95 * sin(x), 0.05)
        m.rod(q, q + V(0, 0, 0.32), 0.06, CAT, KUNING, 8)
    bola(m, RODA + V(0, 0, 0.12), 0.18, 48, garis=0)


# ------------------------------------------------------------ kafe
def payung(m, o, warna=0, R=eye3, s=1.0):
    m.rod(o, o + s * R @ V(0, 3.5, 0), 0.06 * s, CAT, KREM, 8)
    q = [1.75, 1.72, 1.45, 0.95, 0.45, 0.02]
    h = [2.78, 2.84, 3.12, 3.38, 3.52, 3.60]
    m.shape(o, s * np.array(q), s * np.array(h), PAYUNG, warna, R, 41)
    m.shape(o, s * np.array([1.70, 0.02]), s * np.array([2.80, 3.40]), PAYUNG, warna, R, 41)
    bola(m, o + s * R @ V(0, 3.66, 0), 0.10 * s, CAT, garis=0, v=KUNING)


def kursi(m, o, R=eye3, warna=TOSCA, s=1.0):
    B = lambda x, y, z, a, b, c, v=warna, Q=eye3: m.box(o + s * R @ V(x, y, z), s * V(a, b, c), CAT, v, R @ Q)
    B(0, 0.86, 0, 0.98, 0.12, 0.92)
    for d in (-1, 1):
        for z in (-0.38, 0.38):
            B(0.40 * d, 0.42, z, 0.11, 0.84, 0.11, KREM)
        B(0.40 * d, 1.42, -0.42, 0.11, 1.1, 0.11, KREM)
    for j in range(3):
        B(0, 1.22 + 0.29 * j, -0.42, 0.86, 0.18, 0.08)


def meja(m, o, R=eye3, s=1.0, isi=True):
    m.shape(o, s * np.array([0.01, 0.85, 0.88, 0.85, 0.01]), s * np.array([1.32, 1.32, 1.39, 1.45, 1.45]), CAT, KREM, R, 33)
    m.rod(o + s * R @ V(0, 0, 0), o + s * R @ V(0, 1.33, 0), 0.09 * s, CAT, COKELAT, 9)
    m.shape(o, s * np.array([0.42, 0.40, 0.10]), s * np.array([0, 0.08, 0.14]), CAT, COKELAT, R, 21)
    if isi:
        for d in (-1, 1):                                                     # kelapa muda dengan sedotan
            c = o + s * R @ V(0.35 * d, 1.62, 0.1)
            bola(m, c, s * V(0.20, 0.21, 0.20), CAT, garis=0.02, v=HIJAU, n=13, b=8)
            m.rod(c + s * up * 0.15, c + s * V(0.12 * d, 0.48, 0.02), 0.022 * s, CAT, MERAH, 6)


def pondok(m, o, R=eye3, papan=True):
    """Bangunan kafe kecil dengan meja bar, atap jerami, dan papan nama."""
    P = lambda x, y, z: o + R @ V(x, y, z)
    B = lambda x, y, z, a, b, c, k, v=0.4, Q=eye3: m.box(P(x, y, z), (a, b, c), k, v, R @ Q)
    B(0, 1.9, -1.3, 5.2, 3.8, 0.2, CAT, TOSCA)
    for d in (-1, 1):
        B(2.6 * d, 1.9, -0.4, 0.2, 3.8, 2.0, CAT, TOSCA)
        m.rod(P(2.5 * d, 0, 1.5), P(2.5 * d, 3.9, 1.5), 0.11, BAMBU, 0, 9)
    B(0, 0.75, 1.1, 5.0, 1.5, 0.35, CAT, KREM)
    for j in range(8):
        B(-2.19 + 0.625 * j, 0.75, 1.29, 0.30, 1.42, 0.04, CAT, JINGGA)
    B(0, 1.55, 1.15, 5.4, 0.14, 0.9, 44, 0.9)
    for y in (2.1, 3.0):
        B(0, y, -1.0, 4.6, 0.1, 0.5, 44, 0.7)
        for j in range(8):
            c = P(-2.0 + 0.57 * j, y + 0.27, -1.0)
            m.shape(c, [0.10, 0.11, 0.10, 0.04, 0.04], [-0.22, 0.0, 0.10, 0.18, 0.30], CAT, (MERAH, KUNING, HIJAU, JINGGA, MERAHMUDA, BIRU, KUNING, MERAH)[j], R, 13)
    a = np.linspace(-1, 1, 13)
    for d, dz in ((0, 0), (0.25, 0.14)):
        z = np.array([-2.3 - dz, -2.2 - dz, 2.5 + dz, 2.6 + dz])
        y = 3.8 + 1.9 * (1 - np.abs(a) ** 1.5) + d
        q = np.stack([np.stack((a * (3.6 - d), y - (0.12 if i in (0, 3) else 0), 0 * a + zz), 1) for i, zz in enumerate(z)])
        bidang(m, q @ R.T + o, ATAP, R @ up, uv=q)
    q = np.stack((np.stack((a * 3.4, 0 * a + 3.82, 0 * a + 2.55), 1), np.stack((a * 3.4, 3.8 + 1.9 * (1 - np.abs(a) ** 1.5), 0 * a + 2.55), 1)))
    bidang(m, q @ R.T + o, ATAP, R @ V(0, 0, 1), uv=q)
    if papan:
        B(0, 4.35, 2.72, 3.3, 1.24, 0.12, CAT, KUNING)
        B(0, 4.35, 2.80, 3.08, 1.02, 0.08, 50)


def kafe(m, isi=True):
    m.box(KAFE + V(0, 0.18, 0), (17.0, 0.5, 9.0), 44, 0.85)
    for x in np.arange(-8, 8.1, 2.0):
        for z in (-4.2, 4.2):
            m.rod(KAFE + V(x, -2, z), KAFE + V(x, 0.4, z), 0.16, 44, 0.3, 8)
    D = KAFE + up * 0.43
    pondok(m, D + V(-5.4, 0, -1.6), rot(0.35))
    for x, z, w in ((0.6, -1.7, 0), (5.2, -1.0, 1), (2.8, 2.4, 2)):
        meja(m, D + V(x, 0, z))
        payung(m, D + V(x, 0, z), w)
        for d in (-1, 1):
            kursi(m, D + V(x + 1.45 * d, 0, z + 0.15), rot(-1.1 * d), (TOSCA, JINGGA, MERAHMUDA)[w])
    for j in range(15):                                                       # lampu gantung
        u = j / 14
        c = D + V(-2.6 + 10.6 * u, 4.1 - 1.0 * sin(pi * u), -3.9)
        bola(m, c, 0.13, 46, garis=0, n=9, b=7)
    for x in (-2.6, 8.0):
        m.rod(D + V(x, 0, -3.9), D + V(x, 4.3, -3.9), 0.08, BAMBU, 0, 8)


# ------------------------------------------------------------ tokoh
def mini(m, o, s, gambar):
    """Tokoh kecil: geometri yang baru digambar diperkecil terhadap titik o."""
    a, b, c = len(m.v), len(m.soles), len(m.contacts)
    gambar()
    for q in m.v[a:]:
        q[:, :3] = o + (q[:, :3] - o) * s
    m.soles[b:] = [(o + (e - o) * s, o + (f - o) * s) for e, f in m.soles[b:]]
    m.contacts[c:] = [(i, d, n, o + (e - o) * s, o + (f - o) * s) for i, d, n, e, f in m.contacts[c:]]


def debu(m, c, a, s=1.0, benih=0):
    """Kepulan debu tipis: mengembang lalu hilang."""
    if not 0 < a < 1:
        return
    r = np.random.default_rng(benih).random((5, 16))
    p = c + s * np.stack(((r[0] * 2 - 1) * (0.25 + 1.0 * a), 0.08 + (0.15 + 0.75 * r[1]) * a ** 0.7, (r[2] * 2 - 1) * (0.2 + 0.7 * a)), 1)
    m.air.emit(p, s * (0.14 + 0.42 * a) * (0.6 + 0.7 * r[3]), 0.62 * (1 - a) ** 1.3 * min(1, a * 8), 3, r[4])


def tongkat(m, a, b):
    m.rod(a, b, 0.05, CAT, COKELAT, 8)
    bola(m, b, 0.09, CAT, garis=0.015, v=COKELAT, n=11, b=7)


def koper(m, tangan, yaw, warna=0):
    R = rot(yaw)
    c = tangan - up * 0.40
    m.box(c, (0.24, 0.52, 0.72), 58, warna, R)
    m.box(c, (0.255, 0.06, 0.735), 35, 0, R)
    for y in (-0.22, 0.22):
        for z in (-0.32, 0.32):
            m.box(c + R @ V(0, y, z), (0.265, 0.10, 0.11), 48, 0, R)
    for z in (-0.13, 0.13):
        m.rod(c + R @ V(0, 0.26, z), tangan + R @ V(0, 0, z * 0.77), 0.022, 35, 0, 7)
    m.rod(tangan + R @ V(0, 0, -0.10), tangan + R @ V(0, 0, 0.10), 0.028, 35, 0, 7)


def jalan_koper(m, T, t, nama, asal, yaw, warna, cad=3.8, stride=0.88, **a):
    o, k, H, tg = melangkah(m, T, nama, asal, yaw, t * cad, stride, **a)
    koper(m, tg[1], yaw, warna)


def kedip(T, *kapan):
    return any(a < T < a + 0.12 for a in kapan)


def titik(x, z, dy=0.0):
    return V(x, float(tanah(x, z)) + dy, z)


# ------------------------------------------------------------ adegan
def hook(m, T):
    laut(m, T)
    tembok(m, perancah=0.80)
    perahu(m, V(-5.0, L0 - 0.12, -47.0), 1.2, KUNING, 0.04 * sin(1.4 * T), layar=True)
    perahu(m, V(12.0, L0 - 0.12, -72.0), -0.9, MERAH, 0.04 * sin(1.3 * T + 1), layar=True)
    o = V(-0.1, 0, 14.6)
    bangga = ease(0.15, 0.55, T)
    tokoh(m, T, "kades", o, 0.12, tangan=[(-0.62, 1.42, 0.10), tuple(lerp(V(0.62, 1.42, 0.10), V(0.95, 3.25, -0.05), bangga))], turn=0.10 + 0.25 * bangga, nod=-0.10 - 0.10 * bangga,
          rasa=dict(senyum=1.0, alis=0.6, buka=0.35 * bangga, mata=1.0, lirik=(0.0, 0.0)))
    for x, y, z, n, f in ((-8.0, 6.52, 5.5, "tukang", 0), (9.0, 9.72, 5.5, "pemuda", 1.3), (-14.0, 12.92, 5.5, "petani", 2.1), (6.5, 16.12, 5.5, "tukang", 0.7)):
        palu = abs(sin(5.2 * T + f))
        tokoh(m, T, n, V(x, y, z), pi - 0.5, [(-0.45, 1.5, 0.35), (0.50, 1.8 + 0.8 * palu, 0.45)], id=f"tk{x}")


def ember(m, o, s=1.0, R=eye3):
    m.shape(o, s * np.array([0.01, 0.24, 0.33, 0.35, 0.31, 0.01]), s * np.array([0, 0, 0.44, 0.48, 0.46, 0.38]), CAT, BIRU, R, 21)


def rumah_pantai(m):
    rumah(m, titik(6.5, -18.5), -0.25, TOSCA, 0.95, 1.3)


@lru_cache(None)
def sampah_laut():
    """Ikan, bintang laut, dan karang yang tertinggal di dasar."""
    r = np.random.default_rng(12).random((5, 90))
    x, z = -26 + 52 * r[0], -24 - 54 * r[1]
    return x, z, r[2] * 2 * pi, r[3], r[4]


def dasar_laut(m, T, L):
    x, z, f, b, w = sampah_laut()
    for j in range(len(x)):
        y = float(tanah(x[j], z[j]))
        if y < L + 0.05:
            continue
        if j % 5 < 2:                                                          # ikan menggelepar
            u = abs(sin(7 * T + f[j])) * (0.35 + 0.4 * b[j])
            ikan(m, V(x[j], y + 0.16 + 0.55 * u, z[j]), rot(f[j]) @ roll(pi / 2 + 0.7 * u * sin(9 * T + f[j])), 0.8, 0.02)
        elif j % 5 == 2:
            for e in range(5):
                a = e * 2 * pi / 5 + f[j]
                m.ball(V(x[j] + 0.22 * cos(a), y + 0.06, z[j] + 0.22 * sin(a)), (0.24, 0.07, 0.11), CAT, JINGGA, rot(-a), 9, 6)
        else:
            m.ball(V(x[j], y, z[j]), V(0.5 + 0.8 * b[j], 0.3 + 0.5 * w[j], 0.5 + 0.6 * w[j]), 25, 0, rot(f[j]), 11, 7)


def istana(m):
    for j, (x, h) in enumerate(((0.55, 0.42), (0.95, 0.60), (1.35, 0.40))):
        c = titik(x, -12.4 - 0.25 * (j % 2))
        m.shape(c, [0.36, 0.27, 0.27, 0.32, 0.01], [-0.1, h, h + 0.02, h + 0.12, h + 0.12], PASIR, n=17)
        m.rod(c + up * h, c + up * (h + 0.42), 0.018, BAMBU, 0, 6)
        q = np.array([[c + up * (h + 0.40), c + up * (h + 0.27)], [c + up * (h + 0.335) + V(0.20, 0, 0.02 * sin(6 + j)), c + up * (h + 0.335) + V(0.20, 0, 0)]])
        for d in (1, -1):
            bidang(m, q, CAT, V(0, 0, d), MERAH if j == 1 else KUNING)


def kecil(m, T):
    """Laut surut, kamera mengejarnya, lalu mundur bersama ombak yang mengejar bocah. Tanpa potongan."""
    surut = ease(5.55, 7.70, T)
    L = lerp(L0 + 0.32, -3.0, surut)
    zf = lerp(-70.0, -31.0, float(np.clip((T - 7.45) / 2.0, 0, 1)))
    datang = ease(7.25, 7.95, T)
    laut(m, T, L, z0=2.0)
    dasar_laut(m, T, L)
    if datang > 0:
        gelombang(m, T, zf, 0.3 + 11.4 * datang, L)
    rumah_pantai(m)
    for x, z, a, w in ((-4.2, -22.0, 0.5, MERAH), (3.6, -31.0, -0.6, KUNING), (-3.0, -44.0, 0.9, TOSCA)):
        if datang > 0 and z < zf + 6:
            continue
        y = float(tanah(x, z))
        d = ease(0, 0.45, y - L)
        perahu(m, V(x, max(L - 0.1, y - 0.02), z), a, w, lerp(0.05 * sin(2 * T + x), 0.30 if x < 0 else -0.30, d))
    istana(m)
    o = titik(-0.75, -13.2)
    lari = T - 7.55
    if lari < 0:
        balik = ease(5.72, 6.05, T)
        yaw = lerp(0.35, 1.95, balik)
        e = o + 0.64 * (rot(yaw) @ V(0.70, 1.02, 0.42))
        senang = 0.5 + 0.5 * sin(6 * T)
        mini(m, o, 0.64, lambda: tokoh(m, T, "bocah", o, yaw, [(-0.55 - 0.1 * balik, 1.5 + 0.9 * balik + 0.3 * senang * (1 - balik), 0.35), (0.70, 1.50, 0.42)], turn=lerp(0.12 * sin(2 * T), -0.55 + 0.75 * ease(6.2, 6.5, T), balik), nod=0.05, bob=0.08 * abs(sin(6 * T)) * (1 - balik),
                                       rasa=dict(mata=1.4, alis=1.0, buka=0.8, senyum=-0.2) if T > 5.75 else dict(senyum=1.0, buka=0.30, alis=0.4, lirik=(0.3, -0.5))))
        ember(m, e - V(0, 0.34, 0), 0.8)
        kepiting(m, titik(2.2, -15.0), 0.22, 0.4, 8 * T, 1.0 * (T > 6.0))
        return
    ember(m, titik(0.1, -12.7), 0.8, roll(1.3))
    f, a, yaw = lari * 5.8, 1.21 / 0.64, 0.09
    maju = rot(yaw)[:, 2]
    mini(m, o + maju * f * a * 0.64, 0.64, lambda: melangkah(m, T, "bocah", o, yaw, f, a, True, [(-0.85, 2.85 + 0.25 * sin(11 * T), 0.15), (0.85, 2.85 + 0.25 * cos(11 * T), 0.15)], 0.64, lean=0.18, nod=-0.05,
                                                               rasa=dict(mata=1.45, alis=0.6, sedih=0.8, buka=0.95 + 0.05 * sin(20 * T), senyum=-0.3)))
    for j in range(6):
        n = int(np.floor(f - j))
        if n >= 0:
            debu(m, o + maju * n * a * 0.64 + V(0.12 * (-1) ** n, 0, 0), (f - n) / 5.5, 0.5, n)


def patok(m):
    for x in (-9, -4.5, 4.5, 9):
        for z in (-6.5, -13.5):
            c = titik(x, z)
            m.rod(c, c + up * 1.1, 0.07, CAT, MERAH if x < 0 else KREM, 7)


def gulungan(m, a, b):
    m.rod(a, b, 0.11, CAT, BIRU, 13)
    d = unit(b - a)
    for c in (a, b):
        m.rod(c - 0.01 * d, c + 0.012 * d, 0.085, CAT, KREM, 13)


def minta(m, T):
    laut(m, T)
    patok(m)
    perahu(m, V(-7.5, L0 - 0.12, -33.0), 1.1, BIRU, 0.04 * sin(1.4 * T))
    perahu(m, V(9.5, L0 - 0.12, -45.0), 0.9, KUNING, 0.04 * sin(1.2 * T), layar=True)
    a = titik(-1.15, -11.0)
    naik = ease(10.20, 10.70, T) * (1 - ease(11.6, 12.1, T))
    lihat = ease(12.8, 13.1, T)
    ucap = bicara(T, 0.9) * (9.9 < T < 11.35)
    tokoh(m, T, "kades", a, 0.50, tangan=[(-0.60, 1.55, 0.35), tuple(lerp(V(0.62, 1.55, 0.35), V(0.62, 4.05 + 0.06 * sin(10 * T), 0.05), naik))], turn=lerp(0.10, 0.42, lihat) + 0.10 * naik,
          nod=-0.20 * naik + 0.06, bob=0.10 * naik, rasa=dict(buka=ucap, senyum=lerp(0.8, -0.1, ease(12.9, 13.2, T)), alis=0.9 * naik - 0.5 * lihat, marah=0.45 * lihat, mata=1.0 - 0.38 * ease(13.3, 13.5, T), lirik=(0.6 * (1 - naik), 0.6 * naik)))
    R = rot(0.50)
    gulungan(m, a + R @ V(-0.60, 1.10, 0.42), a + R @ V(-0.60, 2.15, 0.36))
    b = titik(1.25, -11.0)
    ukur = ease(12.75, 13.0, T)
    dongak = ease(10.5, 10.8, T) * (1 - ease(11.3, 11.6, T))
    yaw = -0.48
    garuk = ease(11.4, 11.7, T) * (1 - ukur)
    tg = lerp(V(-0.55, 1.45, 0.35), V(-0.98, 2.05, 0.55), ukur)
    tanya = 12.90 < T < 14.25
    tokoh(m, T, "tukang", b, yaw, tangan=[tuple(tg), (0.62 - 0.05 * sin(14 * T) * garuk, lerp(1.45, 2.95, garuk), 0.12)], turn=lerp(-0.35, -0.10, ukur) - 0.30 * ease(13.5, 13.75, T), nod=-0.24 * dongak + 0.05 * ukur, id="tukang",
          rasa=dict(buka=bicara(T) if tanya else 0.55 * dongak, senyum=0.1 if tanya else -0.15, alis=1.0 * dongak + 0.9 * ease(12.9, 13.1, T), mata=1.0 + 0.4 * dongak + 0.15 * ukur, sedih=0.5 * garuk + 0.4 * ukur, lirik=(-0.7, 0.8 * dongak - 0.1)))
    if T > 12.6:
        penggaris(m, b + rot(yaw) @ (tg + V(0, 0.45 * ukur, 0.08)), rot(0.10) @ roll(0.08 + 0.06 * sin(5 * T) * ukur), 1.15 * max(0.05, ease(12.6, 12.85, T)))


def tertawa(m, T):
    tembok(m, H=9.0, perancah=1.15, atas=False)
    for j, (n, x, z, yaw) in enumerate((("petani", -1.75, 12.2, 0.35), ("ibu", -0.05, 12.7, 0.05), ("pemuda", 1.70, 12.1, -0.35))):
        w = 13 * T + 2 * j
        tunjuk = ease(15.45, 15.72, T) if j == 2 else 0.0
        diam = tunjuk
        lipat = (1 - diam) * (0.5 + 0.5 * sin(3.1 * T + 1.7 * j))
        tg = [(-0.30, 1.50 + 0.04 * sin(w), 0.46), tuple(lerp(V(0.32 + 0.25 * lipat, 1.50 + 0.9 * lipat * (j == 1), 0.46), V(1.02, 2.95, -0.25), tunjuk))]
        tokoh(m, T, n, V(x, 0, z), yaw, tangan=tg, bob=0.075 * abs(sin(w)) * (1 - 0.8 * diam), nod=-0.22 + 0.10 * sin(w) * (1 - diam) + 0.16 * lipat, lean=0.16 * lipat - 0.05, turn=0.12 * sin(2 * T + j) + 0.25 * tunjuk, id=f"tawa{j}",
              rasa=dict(tawa=0.85 + 0.15 * sin(w)) if not diam > 0.4 else dict(buka=bicara(T), senyum=0.7, alis=0.8, marah=0.2, lirik=(0.6, 0.2)))


def kepiting_satu(m, T):
    tembok(m, H=9.0, perancah=1.15, atas=False)
    u = T - 16.7
    kepiting(m, V(0, 0, 8.4), 0.62, 0.15 + 0.1 * sin(6 * T), 14 * T, 0.5, 0.35 + 0.65 * abs(sin(9 * u)), 0.6 * sin(5 * u), 1.0)


def camar(m, T):
    for j in range(5):
        a = 0.35 * T + j * 1.3
        c = V(78 + 13 * cos(a) + 4 * j, 13 + 1.2 * j, -34 + 8 * sin(a))
        k = 0.5 * sin(9 * T + j)
        for d in (-1, 1):
            q = np.array([[c, c + V(0.9 * d, 0.55 * k + 0.25, 0.1)], [c + V(0, 0, 0.35), c + V(0.9 * d, 0.55 * k + 0.25, 0.35)]])
            q = np.concatenate((q, (q[:, 1:] + V(0.9 * d, -0.35 * k - 0.15, 0.1))), 1)
            bidang(m, q, CAT, up, KREM)


def tamu_kafe(m, T, sorak=0.0):
    D = KAFE + up * 0.43
    for j, (n, x, z, yaw) in enumerate((("turis1", 4.3, 2.55, 0.45), ("turis2", 2.05, -1.5, -0.55), ("turis3", 6.65, -0.85, -0.65))):
        tokoh(m, T, n, D + V(x, 0, z), yaw, [(-0.5, 1.75 + 0.7 * sorak, 0.45), (0.55, 2.0 + 0.9 * sorak + 0.05 * sin(7 * T + j), 0.35)], duduk=0.62, id=f"tamu{j}", rasa=dict(senyum=1.0, buka=0.45 * sorak + 0.1, alis=0.5))
    c = D + V(-2.4, 0, 1.9)                                                    # pemilik membawa nampan
    A = rot(0.35)
    t = V(0.62, 2.35, 0.45)
    tokoh(m, T, "pemilik", c, 0.35, [(-0.55, 1.45, 0.3), tuple(t)], turn=0.1 * sin(1.7 * T), id="pemilik", rasa=dict(senyum=1.0, buka=0.25, alis=0.4))
    q = c + A @ (t + V(0, 0.12, 0.05))
    m.shape(q, [0.01, 0.42, 0.45, 0.01], [0, 0, 0.05, 0.03], 48, n=25)
    for d in (-1, 1):
        bola(m, q + V(0.18 * d, 0.24, 0), V(0.16, 0.18, 0.16), CAT, garis=0.02, v=HIJAU, n=13, b=8)


def ke_kafe(m, T):
    laut(m, T, z0=2.0)
    tembok(m, perancah=0.0)
    kafe(m)
    camar(m, T)
    tamu_kafe(m, T, ease(19.6, 19.9, T))
    for x, z, w, a in ((78, -44, MERAHMUDA, 0.8), (92, -58, TOSCA, -0.9), (8, -40, MERAH, 0.7), (-14, -52, KUNING, 1.0)):
        perahu(m, V(x, L0 - 0.12, z), a, w, 0.04 * sin(1.3 * T + x), layar=True)


def pindah(m, T):
    laut(m, T, z0=2.0)
    kafe(m)
    camar(m, T)
    tamu_kafe(m, T)
    t = T - 20.6
    for j, (n, w) in enumerate((("turis2", 0), ("turis1", 1), ("turis3", 2))):
        jalan_koper(m, T, t + 0.13 * j, n, V(70.6 - 1.55 * j, 0.0, 1.2 - 0.5 * (j % 2)), pi / 2 + 0.05, w, turn=-(0.75, 0.5, 0.9)[j], id=f"pindah{j}", rasa=dict(senyum=1.0, buka=0.35 + 0.2 * sin(7 * T + j), alis=0.6))


def rak(m, T, x, goyang=0.05, **a):
    jemuran(m, V(x, ATAS + 0.19, -1.7), 0.0, 3.3, T + x, goyang, **a)


RAK = (-17.0, -12.4, -7.8, -3.2, 1.4, 6.0, 10.6, 15.2)


def jemur(m, T):
    laut(m, T)
    tembok(m)
    for x in RAK:
        rak(m, T, x)
    for x, z, w, a in ((-8, -46, KUNING, 0.9), (6, -62, MERAH, -0.8)):
        perahu(m, V(x, L0 - 0.12, z), a, w, 0.04 * sin(1.3 * T + x), layar=True)
    o = V(-0.85, ATAS + 0.19, 0.0)                                             # ibu menggantung ikan
    g = 0.5 - 0.5 * cos(2 * pi * (T - 22.6) / 1.5)
    tokoh(m, T, "ibu", o, -0.45, [(-0.55, 1.5 + 0.9 * g, 0.40), (0.55, 1.45, 0.35)], turn=0.5 - 0.6 * g, rasa=dict(senyum=0.8, alis=0.2, lirik=(-0.5, 0.5 * g)))
    ikan(m, o + rot(-0.45) @ V(-0.55, 1.05 + 0.9 * g, 0.46), rot(0.3) @ roll(0.15 * sin(4 * T)), 0.92)
    c = V(0.75, ATAS + 0.19, 0.9)
    m.shape(c, [0.01, 0.55, 0.70, 0.74, 0.66, 0.01], [0, 0, 0.42, 0.50, 0.48, 0.30], ATAP, n=25)
    for j in range(5):
        ikan(m, c + V(0.34 * cos(j * 1.3), 0.50, 0.34 * sin(j * 1.3)), rot(j * 1.3) @ roll(1.45), 0.8)


BANGKU = V(-21.0, ATAS + 0.19, 0.2)


def tempat_bangku(m, T):
    tembok(m)
    m.box(BANGKU + V(0, 0.66, -0.15), (2.9, 0.14, 0.95), CAT, COKELAT)
    for d in (-1, 1):
        m.box(BANGKU + V(1.2 * d, 0.30, -0.15), (0.16, 0.62, 0.8), CAT, COKELAT)
    rak(m, T, -16.6)
    rak(m, T, -25.6)


def menua(m, T):
    laut(m, T)
    tempat_bangku(m, T)
    perahu(m, V(-17, L0 - 0.12, -52), 0.9, MERAH, 0.04 * sin(1.3 * T), layar=True)
    o = BANGKU + V(-0.35, 0, 0.15)
    A = rot(0.35)
    t = ease(26.75, 27.35, T)
    tokoh(m, T * 0.6, "kades", o, 0.35, [(-0.42, 0.98, 0.62), (0.55, 1.35, 0.85)], duduk=0.66, tua=t, turn=0.20 - 0.35 * t, nod=0.05 + 0.06 * t, rasa=dict(senyum=0.35, mata=lerp(1.0, 0.72, t), sedih=0.5 * t, lirik=(-0.4 * t, 0.1)))
    tongkat(m, o + A @ V(0.62, 0.02, 0.98), o + A @ V(0.55, 1.45, 0.86))


def peci(m, o, R=eye3):
    bentuk(m, o - R @ V(0, 0.235, 0), [0.488, 0.49, 0.475, 0.44, 0.40, 0.01], [0.235, 0.245, 0.36, 0.62, 0.66, 0.67], HITAM, R, depth=0.95)


def pergi(m, T):
    laut(m, T)
    tempat_bangku(m, T)
    peci(m, BANGKU + V(-0.35, 0.75, -0.05), rot(0.3))
    tongkat(m, BANGKU + V(0.72, 0.03, 0.85), BANGKU + V(0.60, 1.42, 0.18))
    perahu(m, V(-15, L0 - 0.12, -60), 0.9, MERAH, 0.03 * sin(1.3 * T), layar=True)


def getar(T, a=31.15, b=33.2):
    return ease(a, a + 0.15, T) * (1 - ease(b - 0.6, b, T))


def guncang(m, T):
    g = getar(T)
    s, c = sin(47 * T), cos(39 * T)
    tembok(m)
    kaget = ease(31.12, 31.25, T)
    for j, (n, x, z, yaw) in enumerate((("petani", -1.35, 15.6, 0.45), ("pemuda", 1.40, 15.9, -0.45))):
        o = V(x + 0.05 * g * s * (-1) ** j, 0.05 * g * abs(c), z)
        ngobrol = 0.45 * abs(sin(9 * T + 2 * j)) * (1 - kaget) * (sin(2.6 * T + 3 * j) > -0.2)
        tg = [(-0.62 - 0.35 * g, 1.6 + 0.8 * g + 0.10 * g * c, 0.35), (0.62 + 0.35 * g, 1.6 + 0.8 * g - 0.10 * g * s, 0.35)]
        tokoh(m, T, n, o, yaw, tg, bob=-0.10 * g + 0.04 * g * s, bank=0.10 * g * s, lean=0.08 * g, turn=0.45 * (-1) ** j * (1 - kaget) + 0.15 * g * c, id=f"getar{j}",
              rasa=dict(mata=1.45, alis=1.1, buka=0.75 + 0.2 * s, senyum=-0.3, sedih=0.6, lirik=(0, -0.4)) if kaget > 0.5 else dict(senyum=0.8, buka=ngobrol, lirik=(0.6 * (-1) ** j, 0)))
    for j, x in enumerate((-4.3, 4.4)):
        jemuran(m, V(x + 0.07 * g * s, 0.06 * g * abs(c), 13.6), 0.25 * (-1) ** j, 3.0, 1.5 * T, 0.05 + 0.35 * g * s)
    for j, (x, z, h) in enumerate(((-2.9, 12.2, 6.3), (3.3, 12.6, 6.9))):      # dua pohon kelapa bergoyang, buahnya jatuh
        d = V(x + 0.10 * g * s, 0, z)
        kelapa(m, d, h, 1.0 + 2.0 * j + 0.10 * g * c)
        for e in range(3):
            t = max(0.0, T - 31.32 - 0.13 * e - 0.08 * j)
            y0 = h - 0.45
            p = d + V(0.55 * sin(2.1 * e + j) + 0.35 * t, y0 - 9 * t * t, 0.75 + 0.2 * e)
            if p[1] < 0.28:
                u = t - ((y0 - 0.28) / 9) ** 0.5
                p[1] = 0.28 + 0.55 * abs(sin(7 * u)) * np.exp(-3.5 * u)
            bola(m, p, V(0.27, 0.30, 0.27), CAT, garis=0.028, v=HIJAU, n=13, b=9)
    for j in range(6):
        debu(m, V(-3.2 + 1.3 * j, 0.0, 14.2 + 1.1 * (j % 3)), (T - 31.25 - 0.09 * j) / 0.75, 0.9, j)


@lru_cache(None)
def barisan():
    r = np.random.default_rng(8).random((7, 130))
    return dict(x=(r[0] * 2 - 1), z=r[1], v=0.75 + 0.5 * r[2], s=0.36 + 0.30 * r[3] ** 2, yaw=(r[4] - 0.5) * 1.5, f=r[5] * 6.3, g=r[6])


def lari_kepiting(m, T):
    g = getar(T)
    tembok(m)
    B = barisan()
    t = T - 31.5
    z = 2.0 - 17 * B["z"] + 10.5 * B["v"] * t
    sebar = 2.7 + 3.0 * np.clip((z - 3) / 14, 0, 1)
    x = B["x"] * sebar + 0.35 * np.sin(3 * t + B["f"])
    ada = z < 27
    fase = (17 * T + B["f"]) % (2 * pi)
    p = np.stack((x, 0.03 + 0.10 * np.abs(np.sin(fase)), z), 1)
    kawanan(m, p[ada], B["yaw"][ada] + 0.15 * np.sin(6 * T + B["f"][ada]), B["s"][ada], fase[ada])
    u = np.clip((T - 31.7) / 2.2, 0, 1)                                       # pemimpin barisan
    kepiting(m, V(0.35 + 0.3 * sin(4 * T), 0.05 + 0.10 * abs(sin(17 * T)), lerp(7.0, 25.5, u)), 0.72, 0.15, 17 * T, 1.0, 0.8 + 0.2 * sin(15 * T), 0.0, 0.0)
    for j in range(9):
        w = 1.9 * T + 0.11 * j
        debu(m, V(-3.4 + 0.85 * j, 0.0, 4.0 + 15 * u - 1.5 * (j % 3)), w % 1, 0.7, int(w) * 9 + j)
    o = V(3.3, 0, 17.4)
    tokoh(m, T, "ibu", o, -0.75, [(-0.9, 2.5, 0.3), (0.95, 2.4 + 0.1 * sin(9 * T), 0.3)], bob=0.14 * abs(sin(8 * T)), bank=0.04 * g, nod=0.22, turn=-0.1, id="minggir", rasa=dict(mata=1.4, alis=1.0, buka=0.8, senyum=-0.2, lirik=(-0.2, -0.8)))


SURUT = lambda T: lerp(L0, -3.55, ease(33.55, 35.4, T))


def surut(m, T):
    L = SURUT(T)
    laut(m, T, L)
    tembok(m)
    dasar_laut(m, T, L)
    for x, z, a, w in ((-9.5, -31, 0.7, KUNING), (4.0, -27.5, -0.5, MERAH), (12.5, -39, 0.9, BIRU), (-3.5, -48, 1.2, TOSCA)):
        y = float(tanah(x, z))
        d = ease(0, 0.45, y - L)
        perahu(m, V(x, max(L - 0.12, y - 0.02), z), a, w, lerp(0.05 * sin(2 * T + x), 0.32 * (1 if x < 0 else -1), d))


def gerbang_latar(m, T, L=-3.55, jauh=True):
    laut(m, T, L)
    if jauh:
        for x, z, a, w in ((-1.0, -26, 0.8, KUNING), (2.2, -40, -0.5, MERAH)):
            perahu(m, V(x, float(tanah(x, z)) - 0.02, z), a, w, 0.30)


def ingat(m, T):
    gerbang_latar(m, T)
    tembok(m)
    roda(m)
    tegas = ease(36.15, 36.35, T)
    ketuk = ease(35.95, 36.25, T) * (1 - ease(36.7, 36.95, T))
    tokoh(m, T, "penjaga", V(3.05, 0, 6.9), 0.10, [(-0.55, 1.5, 0.35), tuple(lerp(V(0.60, 1.5, 0.35), V(0.66, 2.85, 0.32), ketuk))], turn=lerp(-0.95, 0.12, ease(35.75, 36.05, T)), nod=-0.04,
          rasa=dict(mata=lerp(1.4, 1.0, tegas), alis=lerp(1.0, 0.3, tegas), buka=0.7 * (1 - ease(35.95, 36.15, T)), senyum=-0.1, marah=0.25 * tegas, lirik=(lerp(-0.7, 0.5, ease(35.95, 36.2, T)), 0.8 * ketuk)))


def pesan(m, T):
    laut(m, T)
    tembok(m)
    roda(m)
    o = V(1.15, 0, 7.4)
    larang = ease(37.85, 38.05, T) * (1 - ease(39.15, 39.4, T))
    tunjuk = ease(39.3, 39.55, T)
    jari = V(0.92, 2.62, 0.55) + larang * V(0.20 * sin(11 * T), 0.10, 0)
    tg = lerp(lerp(V(0.60, 1.55, 0.40), jari, ease(36.95, 37.3, T)), V(1.05, 2.05, 0.10), tunjuk)
    ucap = bicara(T) * (37.0 < T < 39.98)
    tokoh(m, T, "kades", o, 0.45, [(-0.55, 1.42, 0.55), tuple(tg)], tua=1.0, turn=0.30 + 0.12 * tunjuk, nod=0.05 + 0.05 * sin(6 * T) * larang, rasa=dict(buka=ucap, senyum=0.05, alis=0.5 - 0.3 * larang, marah=0.55 * larang + 0.3 * tunjuk, mata=0.9, lirik=(0.6, 0)))
    A = rot(0.45)
    q0 = o + A @ tg
    d0 = lerp(up + 0.35 * larang * V(sin(11 * T), 0, 0), A @ V(1, 0.1, 0), tunjuk)
    m.rod(q0, q0 + 0.24 * unit(d0), 0.040, 10, 0, 8)
    tongkat(m, o + A @ V(-0.62, 0.02, 0.62), o + A @ V(-0.55, 1.52, 0.55))
    k = ease(39.45, 39.65, T)
    tokoh(m, T, "penjaga", V(3.35, 0, 7.5), -0.42, [(-0.48, 1.62, 0.45), (0.48, 1.62, 0.45)], turn=-0.18 + 0.75 * k, nod=0.05 + 0.14 * max(0, sin(9 * (T - 38.4))) * (38.4 < T < 39.1), id="penjaga", rasa=dict(alis=0.5, senyum=0.15, mata=1.08, lirik=(lerp(-0.6, 0.6, k), 0)))


def sudut_roda(T):
    """Roda berputar, macet, lalu berputar deras."""
    return 4.6 * ease(40.12, 41.18, T) + 0.035 * sin(70 * T) * ease(41.2, 41.3, T) * (1 - ease(42.1, 42.25, T)) + 7.0 * max(0.0, T - 42.18) ** 1.0


def putar_roda(m, T):
    gerbang_latar(m, T)
    p = 0.22 * ease(40.12, 41.18, T)
    tembok(m, pintu=p)
    a = -sudut_roda(T)
    roda(m, a)
    o = V(3.55, 0, 5.75)
    macet = ease(41.2, 41.35, T)
    A = rot(0.62)
    def pegang(geser):                                                         # tangan mengikuti gagang, lalu berpindah ke gagang berikutnya
        x = (a + geser) % (2 * pi / 5) + pi - 0.62
        return RODA + V(0.95 * cos(x), 0.95 * sin(x), 0.30)
    kiri, kanan = pegang(0.0), pegang(0.62) + V(0.35, 0.30, 0)
    if macet > 0:
        kiri = lerp(kiri, RODA + V(-0.88, -0.30, 0.30), macet)
        kanan = lerp(kanan, RODA + V(-0.62, 0.70, 0.30), macet)
    tarik = macet * (0.5 + 0.5 * sin(13 * T)) * (1 - ease(41.75, 41.9, T)) + ease(41.9, 42.15, T)
    tg = [tuple((x - o) @ A) for x in (kiri, kanan)]
    k, H = tokoh(m, T, "penjaga", o, 0.62, tg, lean=0.10 - 0.30 * tarik, bob=-0.10 * tarik + 0.05 * sin(9 * T) * (1 - macet), turn=-0.30 + 0.12 * tarik, nod=0.08 * (1 - tarik) - 0.10 * tarik,
                 rasa=dict(mata=lerp(1.0, 0.30, macet), marah=0.5 + 0.6 * macet, alis=-0.4 * macet, buka=0.75 * tarik * macet, senyum=-0.4, lirik=(0.6, 0)))
    if macet > 0.3:
        for j in range(4):                                                     # keringat
            u = (1.6 * T + j / 4) % 1
            d = (-1) ** j
            bola(m, k + V(d * (0.55 + 0.35 * u), 0.45 + 0.35 * u - 0.7 * u * u, 0.15), (0.05, 0.075, 0.05), TETES, garis=0.012, n=9, b=6)


def naik_air(T):
    """Tinggi air di muka tembok."""
    return float(np.interp(T, [43.45, 43.75, 44.05, 44.6, 45.1, 45.45, 45.7, 46.2, 47, 50], [9.5, 10.5, 11.6, 15.0, 18.4, 19.75, 19.35, 19.55, 19.40, 19.35]))


BASAH = 1.4                                                                    # satu-satunya jemuran yang kena
KENA = 43.50                                                                   # ombak menyentuh tembok
SIRAM = 46.62                                                                  # air jatuh di jemuran


def aksi(m, T):
    """Pintu jatuh, ombak menghantam, air naik, satu jemuran basah, kepiting heran. Tanpa potongan."""
    jatuh = float(np.clip((T - 42.44) / 0.22, 0, 1)) ** 2
    if T < KENA:
        laut(m, T, -3.3)
        gelombang(m, T, lerp(-41.0, -6.0, (T - 42.2) / (KENA - 42.2)), 15.6, -3.3, -40, 40)
        L = 0.0
    else:
        L = naik_air(T)
        laut(m, T, L, z0=-3.2, ombak=1.0 + 8.0 * (1 - ease(KENA, 46.0, T)), buih=lerp(0.95, 0.32, ease(45.0, 46.6, T)))
        if T < 44.2:
            gelombang(m, T, -6.0, 4.5 * (1 - ease(43.5, 44.2, T)) + 0.02, L, -40, 40)
    tembok(m, pintu=0.22 + 0.78 * jatuh, basah=L + 0.6 if T >= KENA else 0.0)
    if T < 43.4:
        roda(m, -sudut_roda(T))
        for j in range(12):
            debu(m, V(-3.7 + 0.67 * j, 0.0, 5.0 + 0.5 * sin(5 * j)), (T - 42.64 - 0.015 * (j % 3)) / 0.62, 1.05, 40 + j)
    for j in range(13):
        ciprat(m, V(-30 + 5 * j, 10.0, -5.0), T - KENA + 0.03 - 0.02 * (j % 3), 3.6, 7.0 + 1.5 * sin(2.4 * j), (0.8, 0.35), 230, 5 + j)
    if 44.0 < T < 46.0:
        for j in range(5):
            ciprat(m, V(-14 + 4.2 * j, L, -4.4), (T - 44.0 - 0.27 * j) % 1.4, 0.9, 1.6, (1, 0.5), 70, 9 + j, False)
    g = ease(SIRAM, SIRAM + 0.05, T) * np.exp(-3.0 * max(0, T - SIRAM)) * sin(21 * (T - SIRAM))
    for x in RAK:
        rak(m, T, x, (0.05 + 0.5 * g) if x == BASAH else 0.07)
    a = (T - 46.15) / (SIRAM - 46.15)                                          # segumpal air melompat dari laut ke jemuran
    if 0 < a < 1:
        c = lerp(V(BASAH + 0.5, L, -5.4), V(BASAH, ATAS + 2.6, -1.7), a) + up * 5.0 * a * (1 - a)
        for j in range(9):
            w = j * 0.7
            bola(m, c + 0.42 * V(sin(w * 3 + 9 * T), cos(w * 2), sin(w * 5)), 0.52 - 0.04 * j, TETES, garis=0.03, n=15, b=10)
    ciprat(m, V(BASAH, ATAS + 2.2, -1.9), T - SIRAM, 1.0, 1.5, (1.3, 0.8), 120, 4, False)
    if T > SIRAM + 0.1:                                                        # menetes
        r = np.random.default_rng(7).random((4, 26))
        u = (1.15 * (T - SIRAM) + r[0]) % 1
        y = ATAS + 1.75 - 1.55 * u**2
        for j in range(26):
            bola(m, V(BASAH - 1.5 + 3.0 * r[1, j], y[j], -1.85 - 0.2 * r[2, j]), (0.042, 0.07, 0.042), TETES, garis=0.010, n=8, b=6)
    x = lerp(-2.6, -0.95, ease(44.75, 45.35, T))                               # kepiting di bibir tembok
    kaget = ease(SIRAM - 0.02, SIRAM + 0.08, T) * (1 - ease(47.5, 47.8, T))
    tanya = ease(48.50, 48.75, T)
    yaw = pi - 0.25 - 0.55 * ease(46.4, 46.6, T) * (1 - tanya) + 0.25 * tanya
    kepiting(m, V(x, ATAS + 1.24 + 0.35 * max(0, sin(9 * (T - SIRAM))) * np.exp(-4 * max(0, T - SIRAM)) * (T > SIRAM), -3.35), 0.80, yaw, 13 * T, 0.8 * ease(44.75, 44.85, T) * (1 - ease(45.25, 45.35, T)) + sin(pi * tanya),
             lerp(0.55, 0.12, ease(45.6, 45.9, T)) + 0.8 * kaget + 0.45 * ease(49.0, 49.2, T), -0.7 * ease(46.4, 46.6, T) * (1 - tanya), tanya)


# ------------------------------------------------------------ kolam contoh: kenapa ombak meninggi
MX0, MX1, MZ = -6.2, 6.0, 1.7                                                  # panjang kolam dan setengah tebalnya
MY = 3.55                                                                      # tinggi muka air di atas tanah


def dasar_model(x):
    return MY - np.interp(x, [-6.2, -1.2, 2.2, 4.6, 6.0], [3.0, 2.9, 0.85, 0.30, 0.22])


def muka_model(x, T):
    """Tinggi air: gundukan lebar dan rendah melaju cepat, lalu depannya melambat dan memendek sambil meninggi."""
    tk = [49.6, 50.6, 51.35, 52.0, 52.7, 54.0, 55.2, 56.8, 57.4, 58.4, 59.2]
    depan = np.interp(T, tk, [-9.0, -5.6, -1.6, 0.2, 0.9, 1.55, 2.0, 2.75, 3.15, 3.9, 4.1])
    lebar = np.interp(T, tk, [3.6, 3.6, 3.5, 3.4, 3.3, 2.6, 2.0, 1.45, 1.25, 1.15, 1.1])
    tinggi = np.interp(T, tk, [0.32, 0.32, 0.34, 0.38, 0.45, 0.80, 1.15, 1.75, 2.35, 3.0, 3.05])
    u = (depan - x) / lebar
    curam = np.interp(T, [52, 56.8], [0.45, 0.17])
    bentuk_ = np.where(u < 0.5, S(0, curam, u), 1 - S(0.5, 1.9, u))
    return 0.025 * np.sin(2.6 * x + 3.0 * T) + tinggi * bentuk_, depan, lebar, tinggi


def kolam(m, T):
    x = np.linspace(MX0, MX1, 161)
    e, depan, lebar, tinggi = muka_model(x, T)
    b = dasar_model(x)
    y = MY + e
    o = MODEL
    dua = lambda bawah, atas, z: np.stack((np.stack((x + o[0], bawah, 0 * x + z), 1), np.stack((x + o[0], atas, 0 * x + z), 1)))
    q = dua(b, y, MZ)
    t = np.linspace(0, 1, 9)[:, None, None]
    q9 = q[0] + (q[1] - q[0]) * t
    d = np.broadcast_to(y - q9[:, :, 1], q9.shape[:2])
    m.add(q9, BELAHAN, 0, np.broadcast_to(V(0, 0, 1), q9.shape), np.stack((0 * d + 1.5, q9[:, :, 1] - MY, -d), 2))
    zz = np.linspace(-MZ, MZ, 7)
    q = np.stack([np.stack((x + o[0], y, 0 * x + z), 1) for z in zz])
    bidang(m, q, LAUT, up, 0.0, np.stack((np.broadcast_to(y - b + 0.55, q.shape[:2]), 0 * q[:, :, 0], 0 * q[:, :, 0] + 0.5 * float(tinggi > 1.2)), 2))
    q9 = dua(0 * b + 0.15, b, MZ + 0.002)
    q9 = q9[0] + (q9[1] - q9[0]) * t
    m.add(q9, PASIR, 0, np.broadcast_to(V(0, 0, 1), q9.shape), np.stack((q9[:, :, 0] - o[0], q9[:, :, 1] - MY, 0 * q9[:, :, 0]), 2))
    q = np.stack([np.stack((x + o[0], b, 0 * x + z), 1) for z in (-MZ, MZ)])
    bidang(m, q, PASIR, up, 0, np.stack((x + 0 * q[:, :, 0], 0 * q[:, :, 0] - 0.4, 0 * q[:, :, 0]), 2))
    m.box(o + V((MX0 + MX1) / 2, 0.0, 0), (MX1 - MX0 + 0.5, 0.34, 2 * MZ + 0.5), 44, 0.85)
    for xx in (MX0 - 0.08, MX1 + 0.08):                                        # rangka kaca
        for z in (-MZ - 0.06, MZ + 0.06):
            m.rod(o + V(xx, 0, z), o + V(xx, 5.0, z), 0.07, CAT, KREM, 8)
    for xx in (-5.2, 5.0):
        for z in (-1.2, 1.2):
            m.rod(o + V(xx, -0.6, z), o + V(xx, 0.0, z), 0.14, 44, 0.3, 9)
    m.box(o + V(5.35, MY + 1.35, 0), (0.42, 3.4, 2 * MZ - 0.05), BETON)         # tembok kecil dan rumahnya
    rumah(m, o + V(7.6, 0.0, 0.0), 0.0, JINGGA, 0.42, 1.2)
    return depan, lebar, tinggi


def panah(m, c, arah, L, warna, s=1.0):
    """Panah tebal; arah +1 kanan, -1 kiri."""
    d = V(arah, 0, 0)
    R = align(d)
    for k, g in ((3, 0.06), (PANAH, 0.0)):
        m.shape(c - d * (L / 2 + g), s * np.array([0.01, 0.17 + g, 0.17 + g, 0.01]), [0, 0, L * 0.62 + g, L * 0.62 + g], k, warna, R, 21)
        m.shape(c - d * (L / 2), s * np.array([0.01, 0.40 + 1.5 * g, 0.01]), [L * 0.58 - g, L * 0.58, L + 1.6 * g], k, warna, R, 25)


def kapal_model(m, T, x):
    e, *_ = muka_model(np.array([x - 0.15, x, x + 0.15]), T)
    perahu(m, MODEL + V(x, MY + float(e[1]) - 0.10, 0.4), pi / 2 - 0.25, MERAH, 0.0, -float(np.arctan((e[2] - e[0]) / 0.3)), 0.36, layar=True, cadik=False)


def dangkal(m, T):
    depan, lebar, tinggi = kolam(m, T)
    kapal_model(m, T, -3.6)
    r = ease(54.2, 54.45, T) * (1 - ease(57.1, 57.35, T))
    if r > 0.01:
        g = 0.07 * sin(16 * T)
        panah(m, MODEL + V(depan + 0.85 + g, MY + 0.52 * tinggi + 0.45, MZ * 0.4), -1, 1.15 * r, 0, r)
    p = ease(55.35, 55.6, T) * (1 - ease(57.1, 57.35, T))
    if p > 0.01:
        for j in range(3):
            u = (1.5 * T + j / 3) % 1
            w = p * sin(pi * u) ** 0.5
            if w > 0.05:
                panah(m, MODEL + V(depan - lebar * 0.75 - 1.9 + 1.5 * u, MY - 0.55 + 0.62 * (j - 0.4), MZ + 0.35), 1, 0.95 * w, 1, 0.70 * w)
    n = ease(58.0, 58.2, T)
    if tinggi > 1.5:
        c = MODEL + V(depan - 0.35, MY + tinggi * 0.98, 0)
        r = np.random.default_rng(3).random((5, 160))
        h = (r[0] + 1.6 * T) % 1
        m.air.emit(c + np.stack((0.5 * (r[1] - 0.3), 0.35 * h, (r[2] * 2 - 1) * MZ), 1), 0.03 + 0.07 * r[3] ** 2, 0.8 * (1 - h) * (0.6 + 0.4 * n), 0, r[4])


# ------------------------------------------------------------ akhir cerita
def hanyut(m, T):
    L = 2.4
    laut(m, T, L, z0=52.0, ombak=3.0, buih=0.35)
    t = T - 58.9
    def apung(x, z, f, vx=1.5, vz=1.6):
        y = L + 0.15 * sin(2.1 * T + f) + 0.12 * sin(3.3 * T + 2 * f)
        return V(KAFE[0] + x + vx * t, y, KAFE[2] + z + vz * t), rot(0.4 * sin(0.9 * T + f) + f) @ roll(0.16 * sin(1.9 * T + f)) @ tilt(0.14 * cos(2.3 * T + f))
    c, R = apung(-3.6, 3.2, 0.0, 1.3, 0.8)
    R = rot(0.12 + 0.10 * sin(1.1 * T)) @ roll(0.13 + 0.06 * sin(1.9 * T)) @ tilt(0.10)
    pondok(m, c - R @ V(0, 2.55, 0), R)
    for j, (x, z, w) in enumerate(((3.6, 1.0, 0), (6.6, -3.0, 1), (0.6, -5.5, 2))):
        c, R = apung(x, z, 1.3 + j)
        payung(m, c - R @ V(0, 1.9, 0), w, R @ roll(0.35 * (-1) ** j), 1.0)
    for j, (x, z, w) in enumerate(((1.0, 10.6, JINGGA), (4.2, 7.4, TOSCA), (-1.9, 8.6, MERAHMUDA), (5.6, 3.6, JINGGA), (2.0, 4.0, TOSCA))):
        c, R = apung(x, z, 0.8 * j, 1.7, 1.9 if j else 1.2)
        R = rot(0.5 - 0.35 * j) @ roll(0.18 * sin(2 * T + j)) @ tilt(0.16 * cos(2.3 * T + j))
        kursi(m, c - R @ V(0, 0.62, 0), R, w)
        if j == 0:
            kepiting(m, c + R @ V(0, 0.32, 0.0), 0.45, 0.25, 0, 0, 0.45 + 0.4 * sin(8 * T), 0.4 * sin(3 * T), 0.8)
    for j in range(9):
        c, R = apung(-6 + 1.9 * j, 7.5 - 1.7 * (j % 5), 0.7 * j, 1.6, 1.7)
        m.box(c, (1.7, 0.12, 0.30), 44, 0.8, R)


BUKIT = V(83.0, 0.0, 88.0)


def selamat(m, T):
    laut(m, T, 2.2, z0=60.0, ombak=1.6, buih=0.2)
    lega = ease(61.5, 61.9, T)
    senang = ease(63.2, 63.45, T)
    for j, (nm, x, z, yaw) in enumerate((("turis1", -2.25, 0.2, 0.40), ("turis3", -0.95, -0.5, 0.12), ("pemilik", 0.40, 0.1, -0.10), ("turis2", 1.70, -0.45, -0.38))):
        o = titik(BUKIT[0] + x, BUKIT[2] + z)
        n = abs(sin(5.5 * T + j))
        tg = [(-0.42, 1.25 + 0.10 * n, 0.42), (0.42, 1.25 + 0.10 * n, 0.42)]
        tg = [tuple(lerp(V(*q), V(q[0] * (1.45 + 0.5 * senang), 1.75 + (1.1 + 0.12 * sin(12 * T + j)) * senang, 0.3), lega)) for q in tg]
        if j == 2:
            tg = [(-0.40, 1.95, 0.62), (0.40, 1.95, 0.62)]
        tokoh(m, T, nm, o, yaw, tg, id=f"bukit{j}", lean=0.18 * (1 - lega), bob=0.05 * n * (1 - lega) + 0.06 * abs(sin(10 * T + j)) * senang, nod=0.12 * (1 - lega) + (0.10 if j == 2 else 0) + (0.10 * senang if j != 2 else 0.0), turn=0.10 * sin(1.3 * T + j) - (0.2 * (j - 1.5)) * senang,
              rasa=dict(mata=1.2, buka=0.35 + 0.45 * n, senyum=-0.2, sedih=0.7, alis=0.4) if lega < 0.5 else dict(tawa=0.9) if senang > 0.5 and j != 2 else dict(senyum=1.0, buka=0.35, alis=0.6, lirik=(0, -0.5 if j == 2 else 0)))
        if j == 2:
            kepiting(m, o + rot(yaw) @ V(0, 1.98 + 0.05 * sin(6 * T), 0.72), 0.40, yaw, 0, 0, 0.5 + 0.45 * abs(sin(5 * T)), 0.0, 0.0)
    r = np.random.default_rng(14).random((5, 34))
    x, z = BUKIT[0] - 4.2 + 8.4 * r[0], BUKIT[2] + 1.3 + 3.6 * r[1]
    ada = (np.abs(x - BUKIT[0]) > 0.25)
    p = np.stack((x, tanah(x, z), z), 1)
    kawanan(m, p[ada], (r[2] - 0.5)[ada] * 1.4, 0.34 + 0.18 * r[3][ada], (5 * T * (r[4] > 0.5) + 6 * r[4])[ada] % (2 * pi))


def makam_latar(m, T):
    laut(m, T)
    tembok(m, pintu=0.0)
    o = KUBUR
    m.box(o + V(0, 0.02, 1.0), (2.3, 0.34, 4.0), NISAN)
    m.box(o + V(0, 0.22, 1.0), (1.8, 0.10, 3.4), CAT, HIJAU)
    m.box(o + V(0, 0.95, -0.72), (2.0, 1.8, 0.36), NISAN)
    bentuk(m, o + V(0, 1.83, -0.93), [0.01, 0.99, 0.99, 0.01], [0, 0, 0.34, 0.34], NISAN, tilt(pi / 2), 41, 0.62, 0.035)
    papan_teks(m, o + V(0, 1.22, -0.56), 0.44, "PAK KADES", tebal=0.06)
    peci(m, o + V(0, 2.44, -0.72), rot(0.2))
    r = np.random.default_rng(2).random((3, 40))
    for j in range(40):
        c = o + V((r[0, j] * 2 - 1) * 0.8, 0.30, 1.0 + (r[1, j] * 2 - 1) * 1.6)
        bola(m, c, (0.07, 0.04, 0.07), CAT, garis=0, v=(MERAHMUDA, KREM, MERAH)[j % 3], n=8, b=5)


def piring_ikan(m, c, R=eye3):
    m.shape(c, [0.01, 0.52, 0.60, 0.01], [0, 0, 0.09, 0.05], ATAP, n=25)
    for j in range(4):
        ikan(m, c + R @ V(-0.24 + 0.16 * j, 0.15 + 0.03 * (j % 2), 0), R @ rot(0.2 * j) @ tilt(pi / 2), 0.66)


def pelayat(m, T):
    o = KUBUR
    tunduk = ease(65.4, 65.9, T)
    haru = ease(69.9, 70.3, T)
    for j, (n, x, z, yaw) in enumerate((("ibu", -2.35, 0.6, 0.95), ("petani", -3.2, -0.9, 0.75), ("pemuda", 3.15, -0.9, -0.75), ("penjaga", 1.75, -1.7, -0.35), ("turis1", -1.75, -1.8, 0.35))):
        c = o + V(x, 0, z)
        c[1] = float(tanah(c[0], c[2]))
        tokoh(m, T, n, c, yaw, [(-0.20, 1.55, 0.50), (0.20, 1.55, 0.50)], turn=0.10 * sin(0.9 * T + j) * (1 - tunduk), nod=0.05 + 0.22 * tunduk, id=f"layat{j}",
              rasa=dict(mata=lerp(0.62, 0.95, haru), sedih=lerp(0.95, 0.35, haru), senyum=lerp(-0.45, 0.6, haru), alis=0.2, lirik=(0, lerp(-0.8, -0.4, haru))))


def akhir(m, T):
    makam_latar(m, T)
    pelayat(m, T)
    o = KUBUR
    taruh = ease(68.55, 68.95, T)
    c = o + V(2.55, 0, 1.55)
    c[1] = float(tanah(c[0], c[2]))
    yaw = -1.05
    datang_ = (T - 66.3) / 1.75
    if datang_ < 1:                                                            # tukang berjalan masuk membawa ikan
        n = 6
        arah = -1.75
        f = max(0.0, datang_) * n
        p0 = c - rot(arah)[:, 2] * n * 0.82
        if datang_ > 0:
            pos, _, _, _ = melangkah(m, T, "tukang", p0, arah, f, 0.82, tangan=[(-0.05, 1.55, 0.80), (0.52, 1.45 + 0.06 * sin(pi * f), 0.40)], nod=0.10, rasa=dict(mata=0.9, sedih=0.6, senyum=-0.2))
            piring_ikan(m, pos + rot(arah) @ V(-0.30, 1.55, 0.75), rot(0.4))
        return
    yaw = lerp(-1.75, -1.05, ease(68.05, 68.4, T))
    A = rot(yaw)
    piring = lerp(c + A @ V(-0.30, 1.55, 0.75), o + V(0.30, 0.34, 1.60), taruh)
    tancap = ease(69.55, 69.95, T)
    lepas = ease(70.05, 70.4, T)
    keluar = ease(69.1, 69.4, T)
    g0 = c + A @ V(0.55, 1.95, 0.55)
    g1 = o + V(1.42, 0.62, 0.95)
    g = lerp(g0, g1, tancap)
    kiri = lerp(piring + V(0.40, 0.0, 0.1), c + A @ V(-0.55, 1.40, 0.35), ease(69.0, 69.35, T))
    kanan = lerp(lerp(c + A @ V(0.52, 1.45, 0.40), g + V(0.06, 0.42, 0.05), keluar), c + A @ V(0.55, 1.40, 0.35), lepas)
    bungkuk = max(taruh * (1 - ease(68.95, 69.2, T)), tancap * (1 - lepas))
    tg = [tuple((x - c) @ A) for x in (kiri, kanan)]
    tokoh(m, T, "tukang", c, yaw, tg, lean=0.34 * bungkuk, bob=-0.30 * bungkuk, nod=0.12 + 0.12 * bungkuk, turn=0.10, rasa=dict(mata=0.85, sedih=0.7, senyum=lerp(-0.2, 0.7, ease(69.9, 70.3, T)), lirik=(-0.3, -0.5)))
    piring_ikan(m, piring, rot(0.4))
    if keluar > 0.05:
        penggaris(m, g, rot(0.12) @ roll(lerp(0.5, -0.03, tancap)), 1.35)
    datang = ease(70.5, 71.0, T)
    if datang > 0:
        k = lerp(o + V(-2.3, 0.10, 3.1), o + V(-0.62, 0.28, 1.75), datang)
        kepiting(m, k, 0.42, lerp(1.4, 0.10, ease(70.95, 71.15, T)), 16 * T, sin(pi * datang), 0.12 + 0.6 * ease(71.5, 71.7, T) * abs(sin(6 * T)), 0.0, 0.0)


# ------------------------------------------------------------ kamera
K, G = KAFE, KUBUR
D = MODEL[0]
SHOTS = [
    bidik("hook", [(0, (1.55, 0.85, 20.3), (0.05, 3.05, 14.6), 62), (0.75, (1.6, 1.1, 20.6), (0.05, 3.6, 14.4), 61), (1.45, (2.2, 9.5, 23.5), (0.1, 12.5, 6.0), 58), (2.2, (2.8, 25.0, 23.5), (0.0, 20.5, 0.0), 56),
                   (2.9, (3.0, 30.5, 17.0), (0.0, 17.0, -12.0), 55), (3.6, (2.0, 31.0, 8.0), (0.0, 12.0, -24.0), 55)], "noon", (0, 0, 8), 30),
    # satu gerakan: mendekati bocah, mengejar air surut, lalu mundur bersama ombak
    bidik("kecil", [(3.30, (3.2, 2.5, -6.0), (-0.1, 0.75, -13.0), 48), (5.4, (1.2, 1.35, -8.2), (-0.35, 0.85, -13.2), 46), (6.05, (1.25, 1.45, -8.6), (-0.45, 0.85, -13.8), 47), (6.5, (1.5, 1.8, -11.5), (-0.5, 0.2, -20.0), 53), (7.1, (0.9, 2.2, -21.0), (-0.4, -0.8, -36.0), 58),
                    (7.65, (0.9, 2.9, -26.5), (0.0, 1.4, -46.0), 61), (8.1, (1.4, 3.0, -20.0), (0.3, 3.2, -34.0), 62), (8.6, (1.7, 2.3, -3.2), (0.7, 2.3, -10.0), 61), (9.5, (1.6, 2.05, 6.4), (1.45, 2.2, -0.2), 62)], "noon", (0, 0, -16), 30, 0.20, ((6.2, 8.9),)),
    bidik("minta", [(9.32, (-2.6, 2.45, -5.8), (-0.75, 2.45, -11), 46), (10.3, (-1.0, 1.9, -5.0), (-0.35, 2.75, -11), 49), (10.95, (0.2, 1.15, -4.4), (0.0, 3.15, -11), 53), (11.9, (1.2, 2.2, -4.9), (0.30, 2.45, -11), 49), (13.0, (0.5, 2.5, -5.4), (0.42, 2.45, -10.9), 46),
                    (14.4, (-0.3, 2.6, -6.2), (0.62, 2.55, -10.7), 43)], "noon", (0, 0, -11), 14, 0.26),
    bidik("tertawa", [(14.35, (-2.7, 1.45, 20.4), (0.0, 2.75, 12.3), 53), (15.5, (-0.6, 1.8, 19.6), (0.15, 2.75, 12.3), 53), (16.8, (0.7, 2.1, 18.4), (0.72, 2.8, 12.2), 52)], "noon", (0, 0, 10), 18, 0.24),
    bidik("kepiting", [(16.70, (2.0, 2.0, 13.8), (0.0, 0.75, 8.4), 50), (17.1, (0.85, 0.50, 11.6), (0.0, 0.72, 8.4), 50), (17.6, (0.55, 0.36, 11.0), (0.0, 0.72, 8.4), 50)], "noon", (0, 0, 8), 14, 0.14),
    bidik("kafe", [(17.45, (-2, 27, 24), (6, 19, -4), 55), (18.1, (17, 34, 31), (30, 20, -2), 57), (18.8, (57, 39, 30), (73, 9, -9), 57), (19.7, (79, 9.5, 10.5), (81.6, 2.2, -12), 55), (20.95, (84.6, 3.2, 4.0), (82.6, 2.2, -12), 54)], "noon", (K[0], 0, K[2]), 22, 0.24),
    bidik("pindah", [(20.80, (75.6, 1.7, 7.6), (71.8, 2.2, 1.0), 51), (22.6, (77.0, 2.6, 9.4), (75.9, 2.2, 1.0), 51)], "noon", (74, 0, 0), 18),
    bidik("jemur", [(22.43, (-17.5, 27.0, 13.0), (-10.5, 20.8, -1.2), 54), (24.4, (-4.2, 23.4, 8.2), (-1.6, 21.4, -1.0), 51), (26.8, (2.6, 22.6, 6.8), (-0.2, 21.6, -0.4), 50)], "noon", (0, 20, 0), 18, 0.26),
    bidik("menua", [(26.65, (-18.6, 22.6, 7.4), (-21.2, 21.45, 0.2), 47), (27.8, (-20.4, 22.7, 6.4), (-21.2, 21.45, 0.2), 46)], "noon", (-21, 20, 0), 14),
    # bangku kosong: kamera menjauh dan naik
    bidik("pergi", [(27.65, (-20.6, 22.3, 5.4), (-21.2, 21.15, 0.2), 47), (28.5, (-19.8, 23.2, 7.6), (-21.1, 21.2, 0.2), 48), (30.1, (-15.0, 30.0, 20.0), (-20.0, 20.5, -4.0), 52)], "dawn", (-21, 20, 0), 14, 0.28),
    bidik("guncang", [(30.0, (-1.6, 2.4, 25.4), (0.0, 2.9, 15.8), 54), (31.1, (0.4, 2.3, 24.6), (0.0, 2.9, 15.8), 54), (31.5, (0.6, 1.2, 22.7), (0.0, 3.0, 15.8), 57), (32.0, (1.0, 1.0, 22.4), (0.0, 3.0, 15.8), 57)], "noon", (0, 0, 14), 16, 0.16),
    bidik("lari", [(31.95, (0.9, 1.25, 15.8), (0.3, 1.55, 8.0), 60), (33.75, (1.0, 1.55, 30.5), (0.4, 1.75, 23.5), 58)], "noon", (0, 0, 14), 20),
    # melompati tembok dan mengejar laut yang surut
    bidik("surut", [(33.65, (3.8, 25.4, -1.4), (0.6, 13.0, -16.0), 60), (34.4, (3.0, 23.0, -11.0), (0.2, 2.0, -34.0), 61), (35.6, (0.5, 11.0, -36.0), (0.0, -3.0, -64.0), 62)], "noon", (0, 0, -34), 40, 0.24),
    bidik("ingat", [(35.50, (1.2, 2.2, 14.2), (2.45, 2.45, 6.9), 48), (37.0, (3.0, 2.75, 10.6), (3.0, 2.70, 6.9), 46)], "noon", (2, 0, 5), 14),
    bidik("pesan", [(36.95, (0.2, 2.2, 14.4), (2.20, 2.40, 7.4), 48), (39.0, (2.9, 2.5, 14.2), (2.25, 2.40, 7.4), 47), (40.1, (4.6, 2.5, 13.2), (2.45, 2.40, 7.4), 47)], "dawn", (2, 0, 6), 14, 0.26),
    bidik("roda", [(40.05, (7.0, 2.7, 10.6), (4.4, 2.35, 5.5), 47), (41.1, (4.8, 2.4, 12.0), (4.25, 2.35, 5.5), 47), (41.45, (3.9, 2.1, 10.9), (4.1, 2.45, 5.5), 46), (42.4, (3.4, 1.9, 10.6), (4.1, 2.50, 5.5), 46)], "noon", (4, 0, 5), 14, 0.18),
    # satu gerakan: turun bersama pintu, terbang melewati tembok, naik bersama air, berakhir di kepiting
    bidik("aksi", [(42.35, (0.5, 4.4, 15.6), (0.0, 5.4, 4.0), 54), (42.60, (0.6, 2.6, 15.4), (0.0, 2.9, 4.0), 55), (42.80, (0.7, 2.9, 15.4), (0.0, 3.1, 4.0), 55), (42.98, (1.8, 8.5, 14.8), (0.2, 9.0, 3.4), 57), (43.26, (5.6, 23.5, 11.5), (0.8, 17.0, -2.5), 60), (43.55, (11.0, 29.0, 4.5), (-0.4, 13.8, -7.0), 61),
                   (44.1, (14.2, 27.5, -5.0), (-1.2, 14.0, -6.0), 60), (44.7, (11.8, 23.8, -11.6), (-1.6, 17.8, -4.0), 57), (45.4, (7.2, 22.9, -12.8), (-1.2, 20.4, -3.4), 55), (46.2, (3.0, 22.9, -11.8), (0.0, 21.9, -2.8), 53),
                   (46.9, (1.2, 22.8, -11.0), (0.25, 21.9, -2.6), 51), (48.0, (-0.3, 22.6, -10.2), (0.0, 21.7, -2.9), 49), (48.7, (-0.9, 22.3, -8.6), (-0.95, 21.62, -3.35), 46), (49.9, (-1.1, 22.2, -7.8), (-0.95, 21.62, -3.35), 45)], "noon", (0, 12, -2), 34, 0.17, ((42.7, 45.0),)),
    # satu gerakan mengikuti gelombang di kolam contoh
    bidik("dangkal", [(49.75, (D - 5.6, 6.2, 10.0), (D - 3.9, 3.8, 0), 48), (50.7, (D - 4.2, 5.4, 9.4), (D - 3.4, 3.75, 0), 48), (51.7, (D - 1.6, 5.1, 9.6), (D - 1.4, 3.75, 0), 48), (52.7, (D + 0.6, 5.0, 9.8), (D + 0.2, 3.75, 0), 48), (54.3, (D + 3.2, 4.8, 8.8), (D + 2.0, 3.95, 0), 47),
                      (55.4, (D + 2.0, 5.0, 9.6), (D + 1.7, 3.95, 0), 47), (56.8, (D + 0.2, 5.3, 10.6), (D + 1.7, 4.05, 0), 47), (57.6, (D + 2.6, 4.6, 10.4), (D + 2.6, 4.5, 0), 47), (59.0, (D + 6.0, 4.0, 9.4), (D + 3.6, 5.1, 0), 48)], "noon", tuple(MODEL), 14, 0.32),
    bidik("hanyut", [(58.87, (79.5, 9.6, 13.5), (81.8, 2.8, -7.0), 55), (60.0, (83.2, 6.0, 9.6), (83.0, 2.9, -5.0), 54), (61.1, (86.0, 4.6, 7.4), (84.6, 3.0, -3.0), 53)], "noon", (83, 0, -6), 20, 0.24),
    bidik("selamat", [(60.98, (79.6, 13.0, 97.0), (82.6, 13.0, 88.0), 52), (62.6, (82.9, 14.6, 98.0), (82.72, 13.0, 88.0), 50), (64.2, (85.4, 15.4, 96.6), (82.8, 13.1, 88.0), 50)], "noon", (83, 11, 88), 14, 0.26),
    # satu gerakan: turun dari atas desa, mengitari makam, berakhir di penggaris
    bidik("akhir", [(64.08, (G[0] + 7.0, 17.0, G[2] + 22.0), (G[0] - 0.5, 4.5, G[2] - 10), 54), (65.6, (G[0] + 3.2, 6.6, G[2] + 14.0), (G[0], G[1] + 2.5, G[2]), 50), (67.4, (G[0] - 1.6, G[1] + 3.2, G[2] + 11.2), (G[0] + 0.2, G[1] + 2.20, G[2]), 48), (68.6, (G[0] - 0.4, G[1] + 3.0, G[2] + 10.6), (G[0] + 1.0, G[1] + 2.0, G[2] + 0.4), 48),
                    (70.0, (G[0] + 1.6, G[1] + 2.8, G[2] + 9.4), (G[0] + 1.0, G[1] + 1.70, G[2] + 0.3), 46), (72.0, (G[0] + 0.9, G[1] + 2.0, G[2] + 7.7), (G[0] + 0.32, G[1] + 0.95, G[2] + 0.3), 43), (73.0, (G[0] + 0.72, G[1] + 1.95, G[2] + 7.4), (G[0] + 0.32, G[1] + 0.92, G[2] + 0.3), 43)], "dawn", tuple(G), 16, 0.30),
]
ISI = dict(hook=hook, kecil=kecil, minta=minta, tertawa=tertawa, kepiting=kepiting_satu, kafe=ke_kafe, pindah=pindah, jemur=jemur, menua=menua, pergi=pergi, guncang=guncang, lari=lari_kepiting, surut=surut,
           ingat=ingat, pesan=pesan, roda=putar_roda, aksi=aksi, dangkal=dangkal, hanyut=hanyut, selamat=selamat, akhir=akhir)


def animate(m, T):
    m.uniforms["tm"] = T
    ISI[m.shot](m, T)


scene = Scene(
    length=72.9, fps=30, audio_start=0, shots=SHOTS, world=dunia, animate=animate, cast=tuple(K_.SPEC.values()), signs=(desa.TEKS, "KAFE", "15 CM"),
    shader=Path(__file__).with_name("laut.glsl").read_text(encoding="utf-8"),
    cues=[  # sembilan efek bawaan mesin, dipasang di detik kejadian dan dilapis seperti contoh avalanche
        (0.35, "click"), (0.55, "thump"), (0.95, "click"), (1.35, "pass"), (2.35, "pass"), (3.0, "chime"),                                    # membangun, kamera naik
        (3.6, "step"), (4.3, "step"), (5.62, "ski"), (5.75, "pass"), (6.3, "pass"), (7.15, "click"),                                       # laut surut
        (7.85, "rumble"), (7.95, "ski"), *[(8.0 + 0.17 * j, "step") for j in range(8)], (9.1, "thump"),                                     # ombak, bocah lari
        (10.45, "pass"), (10.62, "chime"), (12.85, "click"), (13.0, "chime"), (13.9, "click"),                                              # tangan naik, penggaris
        (14.5, "step"), (14.75, "step"), (15.0, "step"), (15.6, "pass"), (16.72, "click"), (16.92, "click"), (17.12, "click"), (17.3, "click"),
        (17.9, "pass"), (18.5, "wind"), (18.6, "pass"), (19.3, "ski"), (19.75, "chime"), *[(20.9 + 0.26 * j, "step") for j in range(6)],
        (22.6, "wind"), (24.0, "wind"), (24.5, "click"), (26.0, "click"), (27.65, "pass"), (27.8, "wind"),                                  # jemuran, bangku kosong
        (31.15, "crack"), (31.15, "thump"), (31.2, "rumble"), (31.45, "thump"), (31.75, "thump"), *[(32.0 + 0.09 * j, "click") for j in range(18)], (32.3, "pass"), (33.0, "pass"),
        (33.5, "ski"), (33.7, "pass"), (34.35, "ski"), (35.2, "thump"),                                                                    # laut surut jauh, perahu kandas
        (35.95, "click"), (36.3, "chime"), (37.0, "wind"), (39.45, "click"), *[(40.2 + 0.16 * j, "click") for j in range(6)], (41.2, "crack"), (41.22, "thump"), (42.0, "click"),
        (42.4, "pass"), (42.66, "crack"), (42.66, "thump"), (42.8, "thump"), (42.9, "rumble"), (43.0, "ski"), (43.5, "crack"), (43.5, "thump"), (43.65, "thump"), (43.8, "pass"),
        (44.2, "ski"), (44.9, "pass"), (45.5, "ski"), (46.3, "pass"), (46.62, "thump"), (46.7, "ski"), (47.4, "click"), (48.55, "click"), (48.7, "click"), (49.1, "chime"),
        (50.4, "ski"), (50.9, "pass"), (54.3, "thump"), (55.45, "pass"), (56.1, "pass"), (56.9, "ski"), (58.2, "rumble"),                    # kolam contoh
        (58.9, "ski"), (59.4, "thump"), (60.2, "pass"), (61.6, "chime"), (63.2, "click"), (63.4, "click"), (64.2, "wind"),
        (68.6, "pass"), (68.95, "click"), (69.5, "pass"), (69.93, "thump"), (69.95, "click"), *[(70.55 + 0.1 * j, "click") for j in range(5)], (71.25, "chime"),
    ],
)
