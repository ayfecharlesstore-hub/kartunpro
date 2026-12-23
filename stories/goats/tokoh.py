"""Tokoh cerita Goats: wajah yang bisa bicara dan berekspresi, rambut, janggut, dan pakaian. Mesin repo tidak diubah:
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
(MERAH, BIRU, KUNING, HIJAU, KREM, TOSCA, JINGGA, MERAHMUDA, COKELAT, GENTENG, KHEKI, NAVY, ABU, RAMBUT, RAMBUT_COKELAT, UBAN, DENIM, UNGU, MULUT, LIDAH, PASIR_, TINTA, EK, SAGE, LANGIT, GADING, BATA, SIRAP, PERAK, ARANG, LAVENDER, BULU_COKELAT, BULU_TUA, EMAS, KERTAS, MINT) = range(36)
KOTAK2, JAKET, KROM, ROMPI_RAJUT, WOL = 145, 146, 151, 152, 150
SUARA = json.loads(Path(__file__).with_name("mulut.json").read_text())


def polos(nama, kulit, badan, kerah, pipi="#d9715a", ratio=1.05, gaya="plain", rambut="#2b1a24"):
    return CharacterSpec(nama, gaya, skin=kulit, body=badan, clothes=kerah, hair=rambut, cheek=pipi, eyes=kulit, mouth=kulit, ratio=ratio, expression="squint")


SPEC = dict(
    chief=polos("Chief", "#8d5a3a", "#c79a57", "#c79a57", "#7c3f2c", 1.05), gembala=polos("Gembala", "#f3c39c", "#d92c24", "#d92c24", "#ec8468", 1.06), tetangga=polos("Tetangga", "#f8d3b4", "#ad91d9", "#ffffff", "#f08a7c", 1.05),
    walikota=polos("Walikota", "#f0b483", "#fff3e0", "#fff3e0", "#e67c62", 1.06), foto=polos("Foto", "#d79a6a", "#ffd23f", "#ffd23f", "#cf6b55", 1.06), kru1=polos("Kru1", "#eeb98c", "#c79a57", "#c79a57", "#e67c62", 1.07),
    kru2=polos("Kru2", "#70472f", "#c79a57", "#c79a57", "#5f3022", 1.05), warga1=polos("Warga1", "#e0a878", "#3b7dd8", "#3b7dd8", "#d9715a", 1.05), warga2=polos("Warga2", "#ffd9be", "#2f9f8f", "#2f9f8f", "#ff8d8b", 1.06))
W = 0.36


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
                px, py = cx + 0.034 * lirik[0], cy + 0.030 * lirik[1] - 0.006
                ph = min(0.052, h * 0.92)
                M.keping(px, py, 0.044, ph, ph, HITAM, 0, 0.022)
                if h > 0.05:
                    M.keping(px - 0.014, py + 0.020, 0.013, 0.014, 0.014, PUTIH, 0, 0.028)
        yb = cy + 0.135 + 0.045 * alis + 0.02 * max(0, mata - 1)
        M.garis([(cx - 0.080 * d, yb - 0.045 * marah + 0.050 * sedih), (cx, yb + 0.012), (cx + 0.082 * d, yb + 0.030 * marah - 0.035 * sedih)], 0.020 if nama not in ("foto", "kru1", "gembala") else 0.014)
    if kacamata:
        hitam = kacamata == "hitam"
        for d in (-1, 1):
            if hitam:
                M.keping(0.155 * d, -0.005, 0.128, 0.085, 0.105, HITAM, 0, 0.030)
                M.keping(0.120 * d + 0.0, 0.030, 0.035, 0.018, 0.018, PUTIH, 0, 0.037, 0.5)
            else:
                M.garis([(0.155 * d + 0.125 * sin(a), -0.005 + 0.120 * cos(a)) for a in np.linspace(0, 2 * pi, 17)], 0.013, CAT, MERAH, 0.040)
        M.garis([(-0.035, 0.01), (0, 0.022), (0.035, 0.01)], 0.013, HITAM if hitam else CAT, 0 if hitam else MERAH, 0.040)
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
            bola(m, k + H @ V(rad * sin(a), y0, rad * cos(a) * 0.98), 0.105 + 0.025 * r[0, j], CAT, H, 0.022, warna, 11, 8)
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
    chief=((JAKET, 1), (0.82, JAKET, 1), ("celana", 0.95, CAT, ARANG), "bot"),
    gembala=((KOTAK2, 0), (0.62, KOTAK2, 0), ("celana", 0.95, CAT, DENIM), "bot"),
    tetangga=((ROMPI_RAJUT, 0), (0.84, CAT, KERTAS), ("celana", 0.96, CAT, KHEKI), HITAM),
    walikota=((CAT, KERTAS), (0.88, CAT, KERTAS), ("celana", 0.96, CAT, KERTAS), HITAM),
    foto=((BUNGA, 2), (0.40, BUNGA, 2), ("daster", 0, BUNGA, 2), "sandal"),
    kru1=((JAKET, 0), (0.82, JAKET, 0), ("celana", 0.95, JAKET, 0), "bot"),
    kru2=((JAKET, 0), (0.82, JAKET, 0), ("celana", 0.95, JAKET, 0), "bot"),
    warga1=((BELANG, 1), (0.40, CAT, HIJAU), ("celana", 0.55, CAT, DENIM), "sandal"),
    warga2=((CAT, MINT), (0.60, CAT, MINT), ("celana", 0.95, CAT, NAVY), HITAM),
)


def helm_api(m, k, H, warna, s=1.0):
    """Helm pemadam Amerika: tempurung berusuk, pinggiran panjang di belakang, lencana di depan."""
    putar(m, k, s * np.array([0.53, 0.56, 0.555, 0.49, 0.35, 0.16, 0.01]), s * np.array([0.150, 0.175, 0.31, 0.49, 0.605, 0.66, 0.67]), CAT, warna, H, garis=0.024 * s, n=29)
    putar(m, k + H @ (s * V(0, 0, -0.10)), s * np.array([0.01, 0.62, 0.66, 0.62, 0.01]), s * np.array([0.150, 0.145, 0.165, 0.190, 0.190]), CAT, warna, H, 1.24, 0.024 * s, 33)
    for a in np.arange(6) * pi / 3 + pi / 6:
        r = [s * V(q * sin(a), y, q * cos(a)) for q, y in ((0.555, 0.24), (0.545, 0.36), (0.475, 0.51), (0.34, 0.625), (0.10, 0.685))]
        for p, q in zip(r, r[1:]):
            m.rod(k + H @ p, k + H @ q, 0.028 * s, CAT, warna, 7)
    c = k + H @ (s * V(0, 0.36, 0.60))
    Q = H @ tilt(-0.16)
    m.box(c, s * V(0.27, 0.33, 0.05), CAT, EMAS, Q)
    m.box(c, s * V(0.32, 0.38, 0.04), 3, 0, Q)
    m.box(c + Q @ (s * V(0, 0, 0.03)), s * V(0.17, 0.05, 0.02), CAT, MERAH, Q)
    m.box(c + Q @ (s * V(0, 0, 0.03)), s * V(0.05, 0.17, 0.02), CAT, MERAH, Q)


def topi_koboi(m, k, H, warna=COKELAT):
    q = lathe(np.array([0.01, 0.55, 0.95, 0.97, 0.94, 0.52, 0.47, 0.45, 0.36, 0.20, 0.01]), np.array([0.21, 0.205, 0.20, 0.215, 0.23, 0.245, 0.30, 0.56, 0.70, 0.68, 0.64]), 41)
    r = np.hypot(q[:, :, 0], q[:, :, 2])
    luar = np.clip((r - 0.52) / 0.45, 0, 1)
    q[:, :, 1] += luar * (0.42 * (q[:, :, 0] / np.maximum(r, 1e-6)) ** 2 - 0.10)
    q[:, :, 0] *= 1 - 0.16 * luar
    p = q @ H.T + k
    n = normals(p)
    m.add(p, CAT, warna, n, q)
    m.add(p + 0.026 * n, 3, n=n)
    putar(m, k, [0.50, 0.505, 0.485], [0.255, 0.30, 0.345], CAT, MERAH, H, garis=0)


def dandan(m, nama, o, yaw, k, H, B, tangan, duduk, tua, kakiL):
    baju, lengan, bawah, sepatu = PAKAIAN[nama]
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
            lekuk = B @ V(0.108 * d, -0.18 if t[1] > hip[1] + 0.3 else -0.02, -0.127)
            tabung(m, sh, lekuk, t, 0.0, lengan[0], 0.098, 0.088, lengan[1], lengan[2])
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
                if sepatu == "bot":
                    putar(m, foot + up * 0.05, [0.09, 0.092, 0.095, 0.02], [0, 0.02, 0.26, 0.27], CAT, GENTENG, garis=0.016, n=15)
    if nama == "chief":
        kumis(m, k, H, UBAN, 1.12)
        for d in (-1, 1):
            for j in range(3):
                bola(m, k + H @ V(0.488 * d, 0.10 - 0.085 * j, 0.03), V(0.040, 0.060, 0.085), CAT, H, 0, UBAN, 9, 6)
        helm_api(m, k, H, KERTAS)
    elif nama == "gembala":
        panjang(m, k, H, GENTENG)
        topi_koboi(m, k, H)
        putar(m, k + H @ V(0, -0.60, 0), [0.30, 0.37, 0.385, 0.35, 0.28], [0, 0.02, 0.07, 0.12, 0.14], CAT, KUNING, H, 0.92, 0.018)
    elif nama == "tetangga":
        cepak(m, k, H, UBAN, 1)
        c = k + H @ V(0, -0.60, 0.36)
        for d in (-1, 1):                                                     # dasi kupu-kupu
            bola(m, c + H @ V(0.10 * d, 0, 0), V(0.10, 0.075, 0.05), CAT, H @ roll(0.2 * d), 0.016, MERAH, 11, 8)
        bola(m, c + H @ V(0, 0, 0.03), 0.045, CAT, H, 0.012, KUNING, 9, 7)
    elif nama == "walikota":
        cepak(m, k, H, KUNING, 1)
        for j in range(7):                                                    # jambul tinggi
            bola(m, k + H @ V(-0.27 + 0.09 * j, 0.47 + 0.05 * sin(pi * j / 6), 0.27 + 0.05 * sin(pi * j / 6)), V(0.11, 0.14, 0.17), CAT, H @ tilt(-0.5), 0.022, KUNING, 13, 9)
        a, b = hip + B @ V(0, 1.02, 0.31), hip + B @ V(0, 0.42, 0.36)
        m.rod(a, b, 0.060, CAT, MERAH, 9)
        bola(m, a, 0.075, CAT, B, 0.014, MERAH, 9, 7)
    elif nama == "foto":
        panjang(m, k, H, RAMBUT)
    elif nama in ("kru1", "kru2"):
        if nama == "kru2":
            janggut(m, k, H, 1.05, "brewok", RAMBUT)
        else:
            for j in range(4):
                bola(m, k + H @ V(0, -0.02 - 0.16 * j, -0.52 - 0.05 * j), V(0.13, 0.13, 0.12) * (1 - 0.13 * j), CAT, H, 0.02, RAMBUT_COKELAT, 11, 8)
        helm_api(m, k, H, KUNING)
    elif nama == "warga1":
        cepak(m, k, H, RAMBUT)
        putar(m, k, [0.505, 0.52, 0.50, 0.38, 0.20, 0.01], [0.21, 0.24, 0.40, 0.56, 0.62, 0.63], CAT, JINGGA, H, garis=0.022)
        putar(m, k + H @ V(0, 0, 0.42), [0.01, 0.33, 0.35, 0.33, 0.01], [0.215, 0.21, 0.225, 0.245, 0.25], CAT, JINGGA, H, 1.0, 0.02)
    elif nama == "warga2":
        ikal(m, k, H, GENTENG)


kain_petani = 98


def janggut_tumbuh(m, k, H, t):
    janggut(m, k, H, 1.06, "lebat" if t > 0.6 else "brewok", UBAN)


KACAMATA = dict(tetangga="biasa", walikota="hitam")


def tokoh(m, T, nama, o, yaw=0.0, tangan=None, duduk=0.0, tua=0.0, feet=None, id=None, rasa=None, dunia_tangan=None, **a):
    """Gambar satu tokoh lengkap. tangan = koordinat tokoh, rasa = isi wajah()."""
    A = rot(yaw)
    lean, bank = a.get("lean", 0.0), a.get("bank", 0.0)
    a["bob"] = a.get("bob", 0.0) - duduk
    if duduk and feet is None:
        feet = [(o + A @ V(0.19 * d, 0, 0.72), 0) for d in (-1, 1)]
    if dunia_tangan is not None:
        g = [np.asarray(q, float) for q in dunia_tangan]
    else:
        tangan = tangan or [None, None]
        g = [o + A @ (V(*q) if q is not None else V(0.50 * d, 1.42 - duduk, 0.16 + 0.02 * sin(2 * T + d))) for q, d in zip(tangan, (-1, 1))]
    k, H = pose(m, T, SPEC[nama], o, yaw=yaw, hands=g, feet=feet, id=id or nama, **a)
    B = A @ roll(bank) @ tilt(lean)
    dandan(m, nama, o, yaw, k, H, B, g, duduk, tua, None)
    wajah(m, k, H, nama, T, kacamata=KACAMATA.get(nama), kumis=nama == "chief", **(rasa or {}))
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
    k, H = tokoh(m, T, nama, o, yaw, tangan, feet=kaki, bank=0.054 * ay, **a)
    return o, k, H, [o + A @ V(*q) for q in tangan]
