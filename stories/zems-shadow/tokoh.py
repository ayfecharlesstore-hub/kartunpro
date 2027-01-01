"""Alat tokoh cerita Best Friends Banned from Rock Paper Scissors: wajah yang bisa bicara dan berekspresi, rambut, janggut, dan pakaian. Mesin repo tidak diubah:
warna mata dan mulut bawaan disamakan dengan kulit, lalu wajah digambar sebagai geometri di atas kepala."""

import json
from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path

import numpy as np
from desa import ATAP, HITAM, PUTIH, busana
from engine.animation import steps
from engine.characters import CharacterSpec, pose
from engine.core import V, ease, eye3, lathe, lerp, normals, roll, rot, roundmesh, tilt, unit, up
from scipy.interpolate import PchipInterpolator

CAT, ROMPI, BUNGA, BELANG, BATIK, SERAGAM = 129, 134, 135, 136, 137, 138
(MERAH, BIRU, KUNING, HIJAU, KREM, TOSCA, JINGGA, MERAHMUDA, COKELAT, GENTENG, KHEKI, NAVY, ABU, RAMBUT, RAMBUT_COKELAT, UBAN, DENIM, UNGU, MULUT, LIDAH, PASIR_, TINTA, EK, SAGE, LANGIT, GADING, BATA, SIRAP, PERAK, ARANG, LAVENDER, BULU_COKELAT, BULU_TUA, EMAS, KERTAS, MINT,
 JUBAH_UNGU, JUBAH_MERAH, JUBAH_BIRU, TEMBAGA, TULANG, MAGENTA, ZAMRUD, BESI, MERAH_IBLIS, JUBAH_ABU) = range(46)
LAKA = 195
KOTAK2, JAKET, KROM, ROMPI_RAJUT, WOL = 145, 146, 151, 152, 150
_mulut = Path(__file__).with_name("mulut.json")
SUARA = json.loads(_mulut.read_text()) if _mulut.exists() else [0.0, 0.0, 0.0]


def polos(nama, kulit, badan, kerah, pipi="#d9715a", ratio=1.05, gaya="plain", rambut="#2b1a24"):
    return CharacterSpec(nama, gaya, skin=kulit, body=badan, clothes=kerah, hair=rambut, cheek=pipi, eyes=kulit, mouth=kulit, ratio=ratio, expression="squint")


SPEC = dict(
    aku=polos("Aku", "#d99a66", "#f4f0e6", "#f4f0e6", "#b8583e", 1.06), juno=polos("Juno", "#ffdcc0", "#ffc83a", "#ffc83a", "#ff7f68", 1.05),
    wali=polos("Wali", "#8a5638", "#8f7fd6", "#8f7fd6", "#a8442e", 1.07), koki=polos("Koki", "#f0c095", "#f4f0e6", "#f4f0e6", "#d8705a", 1.08))
W = 0.36
SERET = [np.zeros(3)]                                                           # seberapa jauh rambut dan kain tertinggal, diisi halus.py


# ------------------------------------------------------------ alat gambar
def bola(m, c, r, k, Q=eye3, garis=0.028, v=0, n=19, b=12):
    r = np.broadcast_to(np.asarray(r, float), 3)
    q = roundmesh(n, b) * r
    N = unit(q / r**2) @ Q.T
    p = q @ Q.T + c
    m.add(p, k, v, N, q)
    if garis:
        m.add(p + garis * N, 3, n=N)


def putar(m, o, r, h, k, v=0, R=eye3, depth=1.0, garis=0.026, n=37):
    q = lathe(np.asarray(r, float), np.asarray(h, float), n)
    q[:, :, 2] *= depth
    p = q @ R.T + o
    N = normals(p)
    m.add(p, k, v, N, q)
    if garis:
        m.add(p + garis * N, 3, n=N)


def tabung(m, a, lekuk, b, f0, f1, r0, r1, k, v=0, garis=0.022):
    """Lengan baju atau celana: mengikuti lengkung anggota badan yang digambar mesin (m.leg)."""
    t = np.linspace(f0, f1, 12)[:, None]
    path = a + t * (b - a) + 4 * t * (1 - t) * lekuk
    ax = unit(b - a + 4 * (1 - 2 * t) * lekuk)
    x = unit(np.cross(ax, [0.0, 0.0, 1.0]))
    z = np.cross(x, ax)
    s = np.linspace(0, 2 * pi, 17)[None, :, None]
    N = x[:, None] * np.sin(s) + z[:, None] * np.cos(s)
    r = np.linspace(r0, r1, 12)
    r[0], r[-1] = r0 * 0.3, r1 * 0.05
    path = np.concatenate((path[:1], path[:1] + 0.01 * ax[:1], path[1:-1], path[-2:-1] + (path[-1:] - path[-2:-1]) * 0.98, path[-1:]))
    N = np.concatenate((N[:1], N[:1], N[1:-1], N[-1:], N[-1:]))
    r = np.concatenate(([r0 * 0.3, r0], np.linspace(r0, r1, 12)[1:-1], [r1, r1 * 0.05]))
    p = path[:, None] + r[:, None, None] * N
    m.add(p, k, v, N, np.stack(np.broadcast_arrays(r[:, None], np.linspace(0, 1, len(r))[:, None], s[:, :, 0]), 2))
    if garis:
        m.add(path[:, None] + (r[:, None, None] + garis) * N, 3, n=N)


# ------------------------------------------------------------ wajah
_r2 = PchipInterpolator([-0.508, -0.502, -0.48, -0.435, -0.36, -0.25, -0.145, -0.06, 0.04, 0.16, 0.29, 0.43, 0.509], np.square([0, 0.094, 0.192, 0.287, 0.375, 0.455, 0.501, 0.513, 0.496, 0.464, 0.401, 0.262, 0]))


def muka(x, y, ratio=1.05, angkat=0.012):
    """Titik di permukaan depan kepala, koordinat kepala."""
    x, y = np.broadcast_arrays(np.asarray(x, float), np.clip(np.asarray(y, float), -0.50, 0.50))
    z = 0.974 * np.sqrt(np.maximum(_r2(y) - x**2, 0.0025))
    s = 0.962 * ratio / 1.05
    p = np.stack((x * s, y * 0.935, z * 0.962), -1)
    return p + angkat * unit(p * V(1, 0.8, 1.1))


class Muka:
    def __init__(self, m, k, H, ratio):
        self.m, self.k, self.H, self.ratio = m, k, H, ratio

    def keping(self, cx, cy, rx, atas, bawah, mat, v=0, angkat=0.012, miring=0.0):
        s = np.linspace(0, 2 * pi, 29)[None]
        r = np.array([0.02, 0.5, 0.82, 1.0])[:, None]
        dx, dy = r * rx * np.sin(s), r * np.cos(s)
        dy = np.where(dy > 0, dy * atas, dy * bawah)
        x, y = cx + dx * cos(miring) - dy * sin(miring), cy + dx * sin(miring) + dy * cos(miring)
        p = muka(x, y, self.ratio, angkat) @ self.H.T + self.k
        self.m.add(p, mat, v, np.broadcast_to(self.H @ unit(V(-0.1, 0.35, 1)), p.shape))

    def garis(self, xy, tebal=0.016, mat=HITAM, v=0, angkat=0.008):
        p = muka(np.array([q[0] for q in xy]), np.array([q[1] for q in xy]), self.ratio, angkat) @ self.H.T + self.k
        for a, b in zip(p, p[1:]):
            self.m.rod(a, b, tebal, mat, v, 7)
        for a in (p[0], p[-1]):
            self.m.ball(a, tebal, mat, v, n=8, m=6)


def bicara(T, kuat=1.0):
    """Bukaan mulut 0..1 dari kerasnya narasi pada detik T."""
    x = np.clip(T * 30 - 0.5, 0, len(SUARA) - 1.001)
    i = int(x)
    return kuat * (SUARA[i] + (SUARA[i + 1] - SUARA[i]) * (x - i))


def wajah(m, k, H, nama, T, buka=0.0, senyum=0.3, mata=1.0, alis=0.0, marah=0.0, sedih=0.0, lirik=(0.0, 0.0), tawa=0.0, kacamata=None, kumis=False):
    M = Muka(m, k, H, SPEC[nama].ratio)
    f = (sum(map(ord, nama)) * 0.37) % 3.1
    u = (T + f) % 2.9
    if u < 0.13 and tawa < 0.3:                                                # kedip sendiri
        mata *= abs(u / 0.065 - 1) ** 0.7
    turun = 0.035 if kumis else 0.0
    for d in (-1, 1):
        cx, cy = 0.152 * d, -0.005
        if tawa > 0.5:                                                        # mata menyipit karena tertawa
            M.garis([(cx + 0.075 * a, cy + 0.045 - 0.085 * a * a) for a in np.linspace(-1, 1, 7)], 0.017)
        elif kacamata != "hitam":
            h = 0.092 * mata
            if h < 0.018:
                M.garis([(cx + 0.075 * a, cy - 0.02 - 0.02 * (1 - a * a)) for a in np.linspace(-1, 1, 6)], 0.016)
            else:
                M.keping(cx, cy, 0.094, h + 0.013, h + 0.013, HITAM, 0, 0.010)
                M.keping(cx, cy, 0.080, h, h, PUTIH, 0, 0.016)
                px, py = cx + 0.034 * (lirik[0] - d * (lirik[2] if len(lirik) > 2 else 0)), cy + 0.030 * lirik[1] - 0.006
                ph = min(0.052, h * 0.92)
                M.keping(px, py, 0.044, ph, ph, HITAM, 0, 0.022)
                if h > 0.05:
                    M.keping(px - 0.014, py + 0.020, 0.013, 0.014, 0.014, PUTIH, 0, 0.028)
        yb = cy + 0.135 + 0.045 * alis + 0.02 * max(0, mata - 1)
        M.garis([(cx - 0.080 * d, yb - 0.045 * marah + 0.050 * sedih), (cx, yb + 0.012), (cx + 0.082 * d, yb + 0.030 * marah - 0.035 * sedih)], 0.020 if nama not in ("juno", "wali") else 0.014)
    if kacamata:
        hitam = kacamata == "hitam"
        for d in (-1, 1):
            if hitam:
                M.keping(0.155 * d, -0.005, 0.128, 0.085, 0.105, HITAM, 0, 0.030)
                M.keping(0.120 * d + 0.0, 0.030, 0.035, 0.018, 0.018, PUTIH, 0, 0.037, 0.5)
            else:
                M.garis([(0.155 * d + 0.125 * sin(a), -0.005 + 0.120 * cos(a)) for a in np.linspace(0, 2 * pi, 17)], 0.013, CAT, ARANG, 0.040)
        M.garis([(-0.035, 0.01), (0, 0.022), (0.035, 0.01)], 0.013, HITAM if hitam else CAT, 0 if hitam else ARANG, 0.040)
    y = -0.205 - turun
    if tawa > 0.3:
        w, a, b = 0.150, 0.028, 0.150 * tawa + 0.02 * sin(26 * T)
    elif buka > 0.07:
        w, a, b = 0.092 + 0.030 * senyum - 0.018 * buka, 0.020 + 0.022 * buka * (1 - max(0, senyum)), 0.022 + 0.098 * buka
    else:
        w = 0.090 + 0.025 * max(0, senyum)
        M.garis([(w * x, y + (0.075 * senyum) * (x * x - 0.4)) for x in np.linspace(-1, 1, 9)], 0.014)
        return
    M.keping(0, y, w + 0.016, a + 0.015, b + 0.016, HITAM, 0, 0.010)
    M.keping(0, y, w, a, b, CAT, MULUT, 0.016)
    if b > 0.05:
        M.keping(0, y - b * 0.62, w * 0.62, b * 0.30, b * 0.33, CAT, LIDAH, 0.022)
    if w > 0.09 and b > 0.045:
        M.keping(0, y + a * 0.25, w * 0.80, a * 0.6, min(0.026, b * 0.25), PUTIH, 0, 0.024)


# ------------------------------------------------------------ rambut, janggut, tutup kepala
def janggut(m, k, H, ratio, jenis, warna):
    y = np.linspace(-0.505, 0.06, 44)[:, None]
    s = np.linspace(-1.75, 1.75, 61)[None]
    r = np.sqrt(np.maximum(_r2(y), 0))
    x, z = r * np.sin(s), 0.974 * r * np.cos(s)
    if jenis == "brewok":
        batas = -0.30 + 0.30 * S(0.75, 1.35, np.abs(s)) + 0.012 * np.sin(17 * s)
        tebal = 0.026
        ulur = 0.0
    elif jenis == "kambing":
        batas = -0.335 - 0.9 * np.maximum(0, np.abs(s) - 0.30) + 0.01 * np.sin(23 * s)
        tebal = 0.040
        ulur = 0.10
    else:                                                                     # lebat dan panjang
        batas = -0.29 + 0.28 * S(0.70, 1.30, np.abs(s)) + 0.015 * np.sin(13 * s)
        tebal = 0.050
        ulur = 0.17
    ada = S(0.0, 0.03, batas - y)
    p = np.stack((x * 0.962 * ratio / 1.05, np.broadcast_to(y, x.shape) * 0.935, z * 0.962), 2)
    N = unit(p * V(1, 0.9, 1))
    p = p + N * (tebal * ada - 0.05 * (1 - ada))[..., None]
    p[:, :, 1] -= ulur * ada * np.exp(-((s / 0.62) ** 2)) * S(-0.30, -0.47, y)
    q = p @ H.T + k
    n = normals(q, False)
    if (n * (N @ H.T)).sum(-1).mean() < 0:
        n, q = normals(q[:, ::-1], False), q[:, ::-1]
    m.add(q, CAT, warna, n)
    m.add(q + 0.022 * n, 3, n=n)


def S(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def kumis(m, k, H, warna, s=1.0):
    for d in (-1, 1):
        c = muka(0.075 * d, -0.135, 1.05, 0.020)
        bola(m, k + H @ c, s * V(0.105, 0.040, 0.032), CAT, H @ rot(0.35 * d) @ roll(-0.28 * d), 0.014, warna, 15, 9)
        c = muka(0.165 * d, -0.165, 1.05, 0.016)
        bola(m, k + H @ c, s * V(0.045, 0.026, 0.022), CAT, H @ rot(0.6 * d) @ roll(-0.75 * d), 0.012, warna, 11, 7)


def cepak(m, k, H, warna, belah=0.0):
    a = np.linspace(0, 2 * pi, 61)[None]
    garis = 0.235 - 0.20 * (1 - np.cos(a)) / 2 - 0.10 * np.exp(-(((np.cos(a) - 0.20) / 0.20) ** 2)) + 0.018 * np.cos(7 * a)
    t = np.linspace(0, 1, 15)[:, None]
    y = garis + (0.545 - garis) * np.sin(t * pi / 2)
    r = np.sqrt(np.maximum(1 - (np.minimum(y, 0.5449) / 0.548) ** 2, 0)) * 0.545
    q = np.stack((r * np.sin(a) * 1.0, y, r * np.cos(a) * 0.985 + 0.012 * belah), 2)
    q = np.concatenate((q[:1] * V(0.9, 1, 0.9), q))
    p = q @ H.T + k
    n = normals(p)
    m.add(p, CAT, warna, n, q)
    m.add(p + 0.026 * n, 3, n=n)


def ikal(m, k, H, warna):
    r = np.random.default_rng(4).random((3, 60))
    j = 0
    for lapis, (y, rad, n) in enumerate(((0.20, 0.47, 15), (0.34, 0.41, 13), (0.45, 0.28, 9), (0.53, 0.10, 4))):
        for i in range(n):
            a = 2 * pi * (i + 0.5 * (lapis % 2)) / n
            if lapis == 0 and abs((a + pi) % (2 * pi) - pi) < 0.55:
                y0 = y + 0.075
            else:
                y0 = y - 0.10 * (1 - cos(a)) / 2
            bola(m, k + H @ (V(rad * sin(a), y0, rad * cos(a) * 0.98) + (.10 + .16 * lapis) * SERET[0]), 0.105 + 0.025 * r[0, j], CAT, H, 0.022, warna, 11, 8)
            j += 1


def panjang(m, k, H, warna):
    """Rambut panjang sebahu dengan poni."""
    s = np.linspace(0.85, 2 * pi - 0.85, 41)[None]
    t = np.linspace(0, 1, 14)[:, None]
    tepi = 1 - 0.42 * np.exp(-(((np.minimum(s - 0.85, 2 * pi - 0.85 - s)) / 0.38) ** 2))
    y = 0.36 - 1.02 * t * tepi
    r = 0.50 + 0.055 * np.sin(pi * np.minimum(1, t * 1.1)) + 0.012 * np.cos(9 * s) * t
    q = np.stack((r * np.sin(s), y + 0.02 * np.cos(9 * s) * t, r * np.cos(s) * 0.98), 2)
    p = q @ H.T + k
    n = normals(p, False)
    m.add(p, CAT, warna, n, q, False)
    m.add(p + 0.026 * n, 3, n=n)
    m.add(p[:, ::-1] - 0.01 * n[:, ::-1], CAT, warna, -n[:, ::-1])
    cepak(m, k, H, warna)
    for d, x in ((-1, -0.24), (1, 0.10), (1, 0.27)):
        bola(m, k + H @ muka(x, 0.265, 1.05, 0.015), V(0.15, 0.075, 0.05), CAT, H @ rot(1.1 * x) @ roll(-0.25 * d), 0.018, warna, 13, 8)


def helm(m, k, H, warna=KUNING):
    putar(m, k, [0.52, 0.56, 0.565, 0.50, 0.36, 0.17, 0.01], [0.155, 0.175, 0.30, 0.47, 0.585, 0.64, 0.65], CAT, warna, H)
    putar(m, k + H @ V(0, 0, 0.075), [0.01, 0.60, 0.63, 0.60, 0.01], [0.155, 0.155, 0.175, 0.195, 0.195], CAT, warna, H, 1.10)
    for x in (-0.15, 0, 0.15):
        a = [V(x, 0.47 + 0.18 * cos(1.25 * z) - 0.35 * x * x, 0.50 * sin(1.05 * z)) for z in np.linspace(-1, 1, 9)]
        for p, q in zip(a, a[1:]):
            m.rod(k + H @ p, k + H @ q, 0.035, CAT, warna, 8)


def topi_pantai(m, k, H, warna=KREM, pita=MERAH):
    putar(m, k, [0.01, 0.90, 0.93, 0.62, 0.50, 0.49, 0.42, 0.20, 0.01], [0.20, 0.15, 0.175, 0.255, 0.285, 0.44, 0.565, 0.61, 0.615], ATAP if warna is None else CAT, warna or 0, H)
    putar(m, k, [0.505, 0.515, 0.505], [0.285, 0.34, 0.395], CAT, pita, H, garis=0)


def peci(m, k, H):
    putar(m, k, [0.488, 0.49, 0.475, 0.44, 0.40, 0.01], [0.215, 0.225, 0.36, 0.62, 0.66, 0.67], HITAM, 0, H, 0.95)


# ------------------------------------------------------------ pakaian tiap tokoh
#            baju (bahan, warna), lengan (panjang, bahan, warna), bawah (jenis, panjang, bahan, warna), sepatu
PAKAIAN = dict(
    aku=((BELANG, 1), (0.42, BELANG, 1), ("celana", 0.93, CAT, NAVY), "kets"),
    juno=((CAT, KUNING), (0.55, CAT, KUNING), ("celana", 0.86, CAT, DENIM), "bot"),
    wali=((CAT, LAVENDER), (0.92, CAT, LAVENDER), ("daster", 0.9, CAT, LAVENDER), HITAM),
    koki=((CAT, KERTAS), (0.60, CAT, KERTAS), ("celana", 0.95, CAT, ABU), HITAM),
)


def syal(m, k, H, warna, T, panjang_=0.55):
    putar(m, k + H @ V(0, -0.60, 0), [0.29, 0.37, 0.40, 0.37, 0.28], [0, 0.02, 0.07, 0.13, 0.15], CAT, warna, H, 0.94, 0.020)
    s = np.linspace(0, 1, 9)
    a = np.stack((0.20 + 0.04 * s, -0.52 - panjang_ * s, 0.38 + 0.05 * np.sin(5 * s - 5 * T) * s), 1)
    for d in (0.0, 0.13):
        q = a + V(d, 0.03 * (d > 0), 0)
        p = np.stack((q - V(0.075, 0, 0), q + V(0.075, 0, 0)), 1) @ H.T + k
        n = np.broadcast_to(H @ V(0, 0.1, 1), p.shape)
        m.add(p[::-1], CAT, warna, n)
        m.add(p[::-1] - 0.02 * n + 0.022 * unit(p[::-1] - p[::-1].mean(1, keepdims=True)), HITAM, 0, n)


def sanggul(m, k, H, warna):
    cepak(m, k, H, warna)
    bola(m, k + H @ (V(0, 0.52, -0.22) + .6 * SERET[0]), V(0.24, 0.21, 0.23), CAT, H, 0.026, warna, 17, 11)
    for d in (-1, 1):
        bola(m, k + H @ V(0.42 * d, 0.16, 0.24), V(0.13, 0.17, 0.12), CAT, H @ roll(0.3 * d), 0.02, warna, 13, 9)


def topi_koki(m, k, H):
    putar(m, k, [0.50, 0.51, 0.49, 0.47, 0.02], [0.20, 0.22, 0.42, 0.45, 0.46], CAT, KERTAS, H)
    for j in range(7):
        a = 2 * pi * j / 7
        bola(m, k + H @ (V(0.27 * sin(a), 0.60, 0.27 * cos(a)) + .6 * SERET[0]), 0.24, CAT, H, 0.024, KERTAS, 13, 9)
    bola(m, k + H @ (V(0, 0.70, 0) + .9 * SERET[0]), 0.26, CAT, H, 0.024, KERTAS, 13, 9)


def topi_jerami(m, k, H):
    putar(m, k, [0.01, 0.86, 0.90, 0.60, 0.50, 0.48, 0.34, 0.01], [0.20, 0.13, 0.16, 0.255, 0.285, 0.46, 0.60, 0.62], CAT, KUNING, H)
    putar(m, k, [0.505, 0.515, 0.50], [0.285, 0.33, 0.38], CAT, MERAH, H, garis=0)


LENGAN_KULIT = dict(aku=55, juno=56, koki=49)


def dandan(m, T, nama, o, yaw, k, H, B, tangan, duduk, baju_=None):
    baju, lengan, bawah, sepatu = PAKAIAN[baju_ if baju_ in PAKAIAN else nama]
    A = rot(yaw)
    hip = k - B @ V(0, 1.49, 0.082)
    bd = lambda x, y, z: hip + B @ V(x, y, z)
    tapak = m.soles[-2:]
    r = W * np.array([0.02, 0.98, 1.10, 1.125, 1.09, 1.02, 0.96, 0.80, 0.46, 0.40])
    putar(m, hip, r, [0.10, 0.105, 0.16, 0.30, 0.55, 0.85, 1.00, 1.075, 1.125, 1.13], baju[0], baju[1], B, 0.86)
    if lengan[0] > 0:
        for i, d in enumerate((-1, 1)):
            sh = bd(W * 0.92 * d, 0.872, 0.034)
            t = tangan[i]
            lekuk = siku(B, d, t, hip)
            tabung(m, sh, lekuk, t, 0.0, lengan[0] - 0.25 * di_saku(B, d, t, hip), 0.098, 0.088, lengan[1], lengan[2])
            if LENGAN_KULIT.get(nama):                                           # lengan bawah berisi, mengecil ke pergelangan
                tabung(m, sh, lekuk, t, lengan[0] - 0.06, 0.98, 0.064, 0.047, CAT, LENGAN_KULIT[nama], 0.014)
    if bawah[0] == "sarung":
        busana(m, o, yaw, k, H, "", kain_petani, duduk)
    elif bawah[0] == "daster":
        y0 = 0.50 * (1 - duduk / 1.5)
        T_ = hip[1] + 0.32 - o[1]
        putar(m, o + A @ V(0, 0, 0.18 * duduk), [0.01, 0.55, 0.56, 0.50, 0.43, 0.385], [y0, y0, y0 + 0.05, lerp(y0, T_, 0.45), lerp(y0, T_, 0.80), T_], bawah[2], bawah[3], A, 0.92 + 0.7 * duduk)
        putar(m, hip, [0.40, 0.405, 0.40], [0.36, 0.40, 0.44], CAT, KREM, B, 0.86, 0)
    else:
        putar(m, hip, W * np.array([0.01, 0.62, 0.90, 1.05, 1.08, 1.02]), [-0.055, -0.05, 0.0, 0.08, 0.20, 0.24], bawah[2], bawah[3], B, 0.88)
        for d, (foot, toe) in zip((-1, 1), tapak):
            ankle = foot + up * 0.041
            thigh = bd(d * 0.144, 0.06, 0)
            lekuk = A @ V(0.033 * d, 0, 0.081 + max(0.0, 1.36 - np.linalg.norm(thigh - ankle)) * 0.59)
            lekuk = lekuk - 0 * up
            tabung(m, thigh, lekuk, ankle, 0.0, bawah[1], 0.135, 0.098 if bawah[1] > 0.7 else 0.125, bawah[2], bawah[3])
    if sepatu is not None:
        for d, (foot, toe) in zip((-1, 1), tapak):
            f = unit(toe - foot)
            if sepatu == "sandal":
                m.rod(foot - 0.05 * f + up * 0.012, toe + 0.03 * f + up * 0.012, 0.055, CAT, COKELAT, 9)
            else:
                Q = np.column_stack((np.cross(up, f), up, f))
                bola(m, (foot + toe) / 2 + up * 0.07, V(0.085, 0.085, 0.175), HITAM if sepatu is HITAM else CAT, Q, 0.018, GENTENG, 15, 9)
                if sepatu == "kets":
                    bola(m, (foot + toe) / 2 + up * 0.075, V(0.092, 0.080, 0.185), CAT, Q, 0.018, PUTIH_, 15, 9)
                    m.box((foot + toe) / 2 + up * 0.015, (0.17, 0.045, 0.36), CAT, MERAH if nama == "aku" else KUNING, Q)
                    for z_ in (0.02, 0.08):
                        m.rod((foot + toe) / 2 + Q @ V(-0.05, 0.148, z_), (foot + toe) / 2 + Q @ V(0.05, 0.148, z_), 0.012, CAT, ABU, 6)
                if sepatu == "bot":
                    putar(m, foot + up * 0.05, [0.09, 0.092, 0.095, 0.02], [0, 0.02, 0.26, 0.27], CAT, GENTENG, garis=0.016, n=15)
    pinggang = lambda k_, v: putar(m, hip, W * np.array([1.06, 1.17, 1.17, 1.06]), [0.10, 0.12, 0.27, 0.29], k_, v, B, 0.88, 0.018)
    kerah = lambda v, w=0.05: [m.rod(bd(0.20 * d, 1.08, 0.16), bd(-0.06 * d, 0.62, 0.375), w, CAT, v, 8) for d in (-1, 1)]
    if nama in ("aku", "juno"):
        v = TOSCA if nama == "aku" else DENIM
        panel(m, bd, 0.02, 0.80 if nama == "aku" else 0.86, 0.98 if nama == "aku" else 0.72, v)                                         # celemek atau baju monyet
        for d in (-1, 1):
            t_ = [(0.17 * d, 0.80, 0.375), (0.19 * d, 0.96, 0.325), (0.20 * d, 1.09, 0.17), (0.18 * d, 1.10, -0.10), (0.10 * d, 0.92, -0.325)]
            for x, y in zip(t_, t_[1:]):
                m.rod(bd(*x), bd(*y), 0.030, CAT, v, 7)
        if nama == "aku":
            pinggang(CAT, TOSCA)
            for d in (-1, 1):                                                  # tali celemek berkibar di belakang
                u = np.linspace(0, 1, 7)
                q = [bd(.05 * d + .16 * d * x, .20 - .42 * x + .03 * sin(3.1 * T + 4 * x + d) * x, -.36 - .07 * x) + B @ (1.6 * x * x * SERET[0]) for x in u]
                for x, y in zip(q, q[1:]):
                    m.rod(x, y, .034, CAT, TOSCA, 7)
                m.rod(bd(0, .20, -.36), bd(.17 * d, .27, -.39), .045, CAT, TOSCA, 7)
            bola(m, bd(0.16, 0.30, 0.44), V(0.10, 0.075, 0.02), CAT, B, 0.012, GADING, 11, 7)
            ikal(m, k, H, RAMBUT)
        else:
            bola(m, bd(-0.17, 0.80, 0.385), 0.034, CAT, B, 0.010, EMAS, 9, 6)
            bola(m, bd(0.17, 0.80, 0.385), 0.034, CAT, B, 0.010, EMAS, 9, 6)
            cepol(m, k, H, JINGGA, T)
            for x, y in ((-0.23, -0.10), (-0.29, -0.135), (-0.20, -0.155), (0.23, -0.10), (0.29, -0.135), (0.20, -0.155)):
                bola(m, k + H @ muka(x, y, 1.05, 0.014), V(0.014, 0.012, 0.008), CAT, H, 0, GENTENG, 7, 5)
    elif nama == "wali":
        kerah(KERTAS, 0.045)
        t_ = [lerp(np.array((-0.30, 1.02, 0.17)), np.array((0.34, 0.24, 0.33)), u) + V(0, 0, 0.105 * sin(pi * u)) for u in np.linspace(0, 1, 9)]
        for x, y in zip(t_, t_[1:]):                                            # selempang merah
            m.rod(bd(*x), bd(*y), 0.075, CAT, MERAH, 8)
        bola(m, bd(0.34, 0.24, 0.36), V(0.10, 0.10, 0.03), CAT, B, 0.014, EMAS, 13, 8)
        sanggul(m, k, H, UBAN)
        for d in (-1, 1):
            bola(m, k + H @ V(0.505 * d, -0.13, 0.03), 0.050, CAT, H, 0.012, EMAS, 9, 7)
        for j in range(9):
            a_ = pi * (j / 8 - 0.5) * 1.1
            bola(m, bd(0.24 * sin(a_), 1.10 - 0.06 * cos(a_), 0.24 * cos(a_)), 0.046, CAT, B, 0.010, KERTAS, 9, 6)
    elif nama == "koki":
        panel(m, bd, 0.02, 0.86, 0.95, KERTAS)
        topi_koki(m, k, H)
        kumis(m, k, H, BULU_TUA)


NIAT = [1.0, 1.0]                                                              # tangan kanan, kiri: 1 = memang mau di kantong; 0 = hanya kebetulan lewat di dekatnya
SAKU = [None]                                                                  # letak tangan kiri di kantong jaket (koordinat badan), None bila tidak berkantong


def di_saku(B, d, t, hip):
    """1 = tangan tepat di dalam kantong jaket, 0 = jauh dari kantong."""
    if SAKU[0] is None:
        return 0.0
    return NIAT[int(d > 0)] * (1 - float(S(0.10, 0.62, np.linalg.norm(B.T @ (np.asarray(t, float) - hip) - SAKU[0] * V(d, 1, 1)))))


def siku(B, d, t, hip):
    """Lengkung lengan. Berubah berangsur menurut letak tangan, supaya siku tidak meloncat saat tangan naik; bila tangan ke belakang badan, siku keluar ke samping."""
    q = B.T @ (np.asarray(t, float) - hip)
    naik, blk = float(S(0.10, 0.60, q[1])), float(S(0.0, 0.42, -q[2]))
    w = di_saku(B, d, t, hip)
    if w > 0:                                                                  # tangan di kantong jaket: siku menekuk ke samping
        return B @ (w * V(0.135 * d, 0.0, -0.13) + (1 - w) * V(d * (0.108 + 0.10 * blk), -0.02 - 0.16 * naik, -0.127 + 0.16 * blk))
    return B @ V(d * (0.108 + 0.10 * blk), -0.02 - 0.16 * naik, -0.127 + 0.16 * blk)


def panel(m, bd, y0, y1, a1, v):
    """Kain di depan badan: celemek atau baju monyet."""
    y = np.linspace(y0, y1, 8)[:, None]
    a = np.linspace(-1, 1, 15)[None] * a1 * (1 - 0.35 * ((y - y0) / (y1 - y0)) ** 2)
    r = W * np.interp(y, [0.0, 0.16, 0.30, 0.55, 0.85], [1.06, 1.17, 1.20, 1.16, 1.09]) + 0.012
    q = np.stack((r * np.sin(a), np.broadcast_to(y, a.shape), 0.87 * r * np.cos(a)), 2)
    p = np.array([[bd(*w) for w in b] for b in q])
    n = normals(p, False)
    if (n[3, 7] @ (bd(0, 0, 1) - bd(0, 0, 0))) < 0:
        p, n = p[:, ::-1], -n[:, ::-1]
    m.add(p, CAT, v, n)
    m.add(p + 0.020 * n + 0.022 * unit(p - p.mean((0, 1))) - 0.030 * n, 3, n=n)


def cepol(m, k, H, warna, T):
    """Rambut Juno: dua cepol tinggi dan poni."""
    cepak(m, k, H, warna)
    for d in (-1, 1):
        g = 0.012 * sin(3 * T + d)
        bola(m, k + H @ (V(0.36 * d, 0.50 + g, -0.05) + .85 * SERET[0]), V(0.215, 0.205, 0.205), CAT, H, 0.026, warna, 17, 11)
        bola(m, k + H @ V(0.285 * d, 0.40, -0.03), V(0.115, 0.060, 0.115), CAT, H @ roll(-0.7 * d), 0.014, TOSCA, 13, 8)
        bola(m, k + H @ (V(0.455 * d, 0.02, 0.15) + .35 * SERET[0]), V(0.060, 0.16, 0.075), CAT, H, 0.018, warna, 11, 8)
    for x in (-0.24, -0.04, 0.18):
        bola(m, k + H @ muka(x, 0.255, 1.05, 0.015), V(0.135, 0.075, 0.05), CAT, H @ rot(1.1 * x) @ roll(0.22), 0.018, warna, 13, 8)


# ------------------------------------------------------------ tangan yang bisa suit
SUIT = dict(batu=(0, 0, 0, 0, 0.1), kertas=(1, 1, 1, 1, 1), gunting=(1, 1, 0, 0, 0.15), hitung=(0, 0, 0, 0, 0.1))


def tangan_suit(m, p, R, s, jari, kulit=(CAT, GADING), sisi=1, garis=0.075, rapat=1.0):
    """Tangan lima jari. R kolom: x ke arah ibu jari, y ke arah ujung jari, z = telapak. jari = 5 bukaan 0..1 (telunjuk..kelingking, ibu jari)."""
    jari = SUIT[jari] if isinstance(jari, str) else jari
    P = lambda x, y, z: p + s * (R @ V(x * sisi, y, z))
    bahan, v = kulit
    g = garis * s
    bola(m, P(0, 0.45, 0), s * V(0.52, 0.55, 0.30 if s > .5 else 0.36), bahan, R, g, v, 17, 11)
    for j in range(4):
        e = float(jari[j])
        x = 0.36 - 0.24 * j
        L = (0.50, 0.55, 0.50, 0.40)[j]
        sebar = (0.26, 0.05, -0.13, -0.32)[j] * e * (1.25 if e > 0.5 and jari[2] < 0.5 else 1.0) * rapat
        a = P(x, 0.86, -0.02)
        w1, w2 = 1.55 * (1 - e), 3.0 * (1 - e)
        d1 = R @ V(sin(sebar) * sisi, cos(sebar) * cos(w1), sin(w1))
        d2 = R @ V(sin(sebar) * sisi, cos(sebar) * cos(w2), sin(w2))
        b = a + s * L * (0.62 + 0.38 * e) * d1
        c = b + s * L * (0.55 + 0.50 * e) * d2
        r = s * (0.145, 0.15, 0.145, 0.125)[j]
        for u, w in ((a, b), (b, c)):
            m.rod(u, w, r, bahan, v, 9)
            m.rod(u, w, r + g * 0.85, 3, 0, 9)
        for q in (a, b, c):
            m.ball(q, r, bahan, v, n=11, m=8)
            m.ball(q, r + g * 0.85, 3, 0, n=11, m=8)
    e = float(jari[4])
    a = P(0.42, 0.28, 0.08)
    d = lerp(V(0.10, 0.62, 0.78), V(0.86, 0.50, 0.10), e)
    b = a + s * 0.46 * (R @ (unit(d) * V(sisi, 1, 1)))
    d = lerp(V(-0.86, 0.35, 0.30), V(0.62, 0.78, 0.05), e)
    c = b + s * 0.42 * (R @ (unit(d) * V(sisi, 1, 1)))
    r = s * 0.165
    for u, w in ((a, b), (b, c)):
        m.rod(u, w, r, bahan, v, 9)
        m.rod(u, w, r + g * 0.85, 3, 0, 9)
    for q in (a, b, c):
        m.ball(q, r, bahan, v, n=11, m=8)
        m.ball(q, r + g * 0.85, 3, 0, n=11, m=8)
    return P(0, 1.0, 0)


def sarung_oven(m, p, R, s, sisi=1, kunci_=1.0, warna=MERAH):
    """Sarung tangan oven tebal dengan gembok."""
    P = lambda x, y, z: p + s * (R @ V(x * sisi, y, z))
    putar(m, P(0, -0.72, 0), s * np.array([0.02, 0.60, 0.64, 0.58, 0.02]), s * np.array([-0.02, 0, 0.16, 0.36, 0.38]), CAT, KERTAS, R, 0.8, 0.07 * s, 21)
    putar(m, P(0, -0.42, 0), s * np.array([0.02, 0.56, 0.64, 0.78, 0.80, 0.66, 0.36, 0.02]), s * np.array([-0.02, 0, 0.3, 0.8, 1.25, 1.65, 1.88, 1.92]), CAT, warna, R, 0.62, 0.07 * s, 23)
    bola(m, P(0.72, 0.52, 0.02), s * V(0.30, 0.52, 0.30), CAT, R @ roll(-0.55 * sisi), 0.07 * s, warna, 15, 10)
    bola(m, P(0.0, 0.62, 0.42), s * V(0.26, 0.26, 0.08), CAT, R, 0.0, KERTAS, 15, 9)
    if kunci_ > 0.02:                                                          # gembok kuning di pergelangan
        c = P(0, -0.42, 0.62)
        m.box(c, s * V(0.56, 0.46, 0.22), CAT, EMAS, R)
        m.box(c, s * V(0.68, 0.58, 0.18), 3, 0, R)
        t = np.linspace(0, pi, 9)
        q = [c + s * (R @ V(0.18 * cos(x), 0.22 + (0.26 + 0.22 * (1 - kunci_)) * sin(x) ** 0.6, 0)) for x in t]
        for x, y in zip(q, q[1:]):
            m.rod(x, y, 0.055 * s, CAT, PERAK, 7)
        bola(m, c + s * (R @ V(0, 0.02, 0.11)), s * V(0.07, 0.10, 0.03), CAT, R, 0, ARANG, 9, 6)


PUTIH_, EMAS_ = 15, KUNING


kain_petani = 98


def janggut_tumbuh(m, k, H, t):
    janggut(m, k, H, 1.06, "lebat" if t > 0.6 else "brewok", UBAN)


KACAMATA = {}


def tokoh(m, T, nama, o, yaw=0.0, tangan=None, duduk=0.0, baju=None, skala=1.0, feet=None, id=None, rasa=None, dunia_tangan=None, **a):
    """Gambar satu tokoh lengkap. tangan = koordinat tokoh, rasa = isi wajah(). skala < 1 untuk anak kecil."""
    o = np.asarray(o, float)
    A = rot(yaw)
    lean, bank = a.get("lean", 0.0), a.get("bank", 0.0)
    a["bob"] = a.get("bob", 0.0) - duduk
    if duduk and feet is None:
        feet = [(o + A @ V(0.19 * d, 0, 0.72), 0) for d in (-1, 1)]
    if dunia_tangan is not None:
        g = [o + (np.asarray(q, float) - o) / skala for q in dunia_tangan]
    else:
        tangan = tangan or [None, None]
        g = [o + A @ (V(*q) if q is not None else V(0.50 * d, 1.42 - duduk, 0.16 + 0.02 * sin(2 * T + d))) for q, d in zip(tangan, (-1, 1))]
    n0, c0, s0 = len(m.v), len(m.contacts), len(m.soles)
    k, H = pose(m, T, SPEC[nama], o, yaw=yaw, hands=g, feet=feet, id=id or nama, **a)
    if nama in LENGAN_KULIT:                                                   # kepalan bulat bawaan disembunyikan; tangan_suit penggantinya lebih kecil
        for q in m.v[n0:]:
            if (q[0, 9], q[0, 10]) in ((8, 2), (11, 1)) or (q[0, 9] == 8 and nama in ('zems', 'nell')):        # Zems dan Nell: rangka lengan dan kaki bawaan juga, karena sudah tertutup baju
                q[:, :3] = q[:, :3].mean(0)
    B = A @ roll(bank) @ tilt(lean)
    dandan(m, T, nama, o, yaw, k, H, B, g, duduk, baju)
    wajah(m, k, H, nama, T, kacamata=KACAMATA.get(nama), kumis=nama == "koki", **(rasa or {}))
    if skala != 1.0:
        for j in range(n0, len(m.v)):
            q = np.array(m.v[j], "f4")
            q[:, :3] = o + (q[:, :3] - o) * skala
            m.v[j] = q
        kecil = lambda p: o + (np.asarray(p, float) - o) * skala
        m.soles[s0:] = [(kecil(p), kecil(q)) for p, q in m.soles[s0:]]
        m.contacts[c0:] = [(*c[:3], kecil(c[3]), kecil(c[4])) for c in m.contacts[c0:]]
        k = kecil(k)
    return k, H


def melangkah(m, T, nama, p0, yaw, fase, langkah=0.88, lari=False, tangan=None, skala=1.0, **a):
    """Berjalan lurus dari p0; fase = jumlah langkah yang sudah ditempuh."""
    A = rot(yaw)
    o = p0 + A[:, 2] * fase * langkah * skala
    kaki = steps(fase, lambda j, d: o + (p0 + A @ V(0.17 * d * skala, 0, (j + 0.5) * langkah * skala) - o) / skala, contact=0.69 if lari else 1.0)
    ay = cos(fase * pi)
    if tangan is None:
        tangan = [(0.476 * d, 1.52 + 0.22 * lari + 0.13 * ay * ay, 0.12 + d * ay * 0.48) for d in (-1, 1)]
    a.setdefault("bob", (0.14 if lari else 0.07) * sin(fase * pi) ** 2)
    a.setdefault("lean", 0.16 if lari else 0.043)
    k, H = tokoh(m, T, nama, o, yaw, tangan, feet=kaki, bank=0.054 * ay, skala=skala, **a)
    return o, k, H, [o + skala * (A @ V(*q)) for q in tangan]
