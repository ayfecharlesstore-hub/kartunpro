"""A Quiet Holiday - cerita bawaan animation-engine, video utuh, narasi Indonesia.
Waktu T di setiap adegan memakai jam cerita asli (suara Inggris); PADANAN menerjemahkannya ke waktu kata Indonesia.
Adegan "flight" dan "freeze" berasal dari contoh repo (longsor.py, tidak diubah). Adegan lain dibuat di dunia yang sama."""

import importlib.util
from dataclasses import replace
from math import cos, pi, sin
from pathlib import Path

import numpy as np
from engine.animation import steps, walk
from engine.camera import Shot
from engine.characters import _hair, _material, _skull, pose
from engine.characters.presets import baker, bowler, brim, driver, flat, fur, guest, gunner, mayor, owner, waiter
from engine.characters.presets import skier as rider
from engine.core import V, align, ease, eye3, lerp, roll, rot, tilt, unit, up
from engine.effects import slab
from engine.environments import pine
from engine.scene import Scene
from scipy.interpolate import PchipInterpolator

_s = importlib.util.spec_from_file_location("longsor", Path(__file__).with_name("longsor.py"))
longsor = importlib.util.module_from_spec(_s)
_s.loader.exec_module(longsor)
base, height = longsor.base, longsor.height

AWAL = 34.6                          # awal potongan contoh repo
MENARA = V(-82, base + 12, 94)       # lantai atas menara
O = longsor.square                   # alun-alun desa sunyi
JEMBATAN = V(-41, base + 0.24, 94)
SEL = V(10.0, base, 171.0)           # tempat balok lapisan salju
JALAN = V(-67.5, base, 94.0)         # mobil parkir


def jalur(baris):
    b = np.array(baris, float)
    f = PchipInterpolator(b[:, 0], b[:, 1:])
    return lambda t: f(np.clip(t, b[0, 0], b[-1, 0]))


def bidik(nama, kunci, cahaya="alpine", pusat=(0, 0, 0), lebar=16, sd=0.18, fast=()):
    k = [(t, tuple(e), tuple(q), f, *b) for t, e, q, f, *b in kunci]
    return Shot(nama, k[0][0], k, light=cahaya, shadow=(tuple(pusat), lebar), sd=sd, fast=fast)


def M(x, y, z):
    return MENARA + V(x, y, z)


def A(x, y, z):
    return O + V(x, y, z)


def J(x, y, z):
    return V(x, base + y, z)


def L(x, y, z):
    return V(x, float(height(z)) + y, z)


def geser(shot, nama):
    """Adegan contoh repo dipindah ke waktu narasi tanpa mengubah kuncinya."""
    g = lambda r: tuple((a + AWAL, b + AWAL) for a, b in r)
    return Shot(nama, shot.start + AWAL, [(k[0] + AWAL, *k[1:]) for k in shot.keys], light=shot.light, shadow=shot.shadow, sd=shot.sd, fast=g(shot.fast), rush=g(shot.rush), rim=shot.rim)


SHOTS = [
    bidik("hook", [(0.0, M(2.5, 2.45, 6.2), M(0.55, 2.05, 0), 50), (0.60, M(2.3, 2.4, 5.8), M(0.50, 2.1, 0), 50), (1.05, M(3.0, 3.6, 9.5), M(0, 3.2, -4), 54),
                   (1.75, M(5, 9.0, 22), M(-2, 4.0, -22), 57), (2.55, M(7, 16, 37), M(-3, 0.0, -32), 57), (3.45, M(8, 18, 42), M(-3.2, -1.5, -34), 56)],
          "alpine", M(0, -8, -6), 40, 0.16, ((0.55, 1.9),)),
    bidik("lembah", [(3.30, J(-64, 27, 152), J(-80, 3, 84), 57), (4.90, J(-53, 24, 145), J(-75, 5, 84), 57), (5.90, J(-38, 20, 138), J(-9, 4, 84), 58), (6.60, J(-38, 11, 123), J(-32, 2.5, 93), 55),
                     (7.35, J(-35.6, 3.7, 104.5), J(-36.35, 2.45, 94), 49), (8.7, J(-36.0, 3.1, 101.4), J(-36.35, 2.50, 94), 47)], "alpine", JEMBATAN, 60, 0.2),
    bidik("menara", [(8.62, M(2.2, -2.6, 12.4), M(-1.25, 1.2, 1), 52), (9.3, M(2.0, -0.4, 11.0), M(-0.65, 1.55, 1), 52), (9.9, M(1.8, 2.7, 8.8), M(0.35, 1.85, 0.3), 52), (10.5, M(2.9, 3.1, 6.8), M(0.75, 1.85, 0.2), 51),
                     (11.0, M(4.9, 2.5, 4.6), M(0.60, 2.05, 0.2), 52), (11.4, M(5.9, 2.25, 2.7), M(0.35, 2.15, 0.15), 52), (11.95, M(6.1, 2.25, 2.1), M(0.30, 2.2, 0.05), 52)], "dawn", M(0, -4, 0), 24),
    bidik("sungai", [(11.80, L(-86.6, 0, 53) + up * 8.0, L(-86, 1.2, 28), 52), (13.6, L(-87.9, 0, 64.5) + up * 7.6, L(-86.8, 0.8, 42), 51)], "dawn", L(-86, 0, 40), 34),
    bidik("roti", [(13.45, J(-87.5, 4.6, 91.5), J(-91.6, 3.6, 72), 51), (14.8, J(-88.4, 3.9, 88.8), J(-91.0, 3.2, 73), 50)], "dawn", J(-92, 0, 74), 24),
    bidik("piyama", [(14.66, M(-0.9, 0.9, 10.4), M(-0.95, 1.7, 2.6), 50), (15.6, M(-0.2, 2.2, 9.6), M(-0.45, 2.0, 2.2), 50), (16.4, M(0.9, 2.75, 8.8), M(0.52, 1.95, 1.2), 50), (18.4, M(1.0, 2.6, 7.7), M(0.55, 2.05, 1.2), 49)],
          "dawn", M(0, -2, 0), 20),
    bidik("isi", [(18.26, M(6.4, 2.8, -0.1), M(-0.30, 1.95, -0.62), 47), (20.0, M(5.6, 2.6, -0.4), M(-0.35, 2.05, -0.66), 46)], "dawn", M(0, -2, 0), 20),
    bidik("sunyi", [(19.90, A(-2.4, 3.1, 9.2), A(-1.45, 3.05, 0), 51), (20.95, A(-1.6, 3.3, 8.9), A(-1.35, 3.15, 0), 51), (21.65, A(0.1, 4.1, 7.6), A(0.1, 4.55, -0.6), 48), (22.5, A(2.5, 2.7, 8.6), A(3.25, 2.35, 0), 49),
                    (23.75, A(2.9, 2.6, 7.8), A(3.35, 2.4, 0), 47)], "alpine", A(0, 0, 0), 20),
    bidik("pindah", [(23.62, J(-47.6, 3.5, 103.6), J(-47.0, 2.35, 94), 50), (25.05, J(-42.4, 3.4, 103.2), J(-42.0, 2.4, 94), 50)], "alpine", JEMBATAN, 26),
    bidik("mulus", [(24.95, L(0.2, 2.1, 45), L(-0.4, 1.6, 30), 56), (26.6, L(-0.6, 1.5, 34), L(-0.2, 1.3, 19), 57), (28.6, L(-0.2, 1.7, 21), L(0.4, 1.6, 6), 57)], "alpine", L(0, 0, 25), 34),
    bidik("belum", [(28.45, L(0.5, 0, 31) + V(0, 1.6, 7.0), L(0.15, 2.25, 31), 49), (30.05, L(0.4, 0, 31) + V(0, 1.7, 6.0), L(0.15, 2.3, 31), 48)], "alpine", L(0, 0, 31), 20),
    bidik("badai", [(29.94, J(-57, 18, 142), J(-77, 9, 92), 58, 3), (31.2, J(-65, 16.5, 127), J(-80.5, 11.5, 93), 56, -3), (31.95, J(-69, 16.0, 120), J(-81.3, 13.2, 94), 54, 2), (32.7, J(-71.5, 15.6, 115.5), J(-81.6, 14.0, 94), 51, 0)],
          "night", M(0, -8, 0), 40),
    bidik("tembak", [(32.60, M(5.0, 2.7, 4.6), M(0.15, 2.1, 0.25), 52), (33.75, M(5.3, 2.6, 4.0), M(0.05, 2.15, 0.20), 52)], "night", M(0, -2, 0), 20),
    bidik("diam", [(33.65, A(-0.2, 2.9, 10.4), A(-0.75, 2.85, 0), 54), (34.75, A(-0.5, 2.8, 9.6), A(-0.75, 2.85, 0), 53)], "night", A(0, 0, 0), 20),
    geser(longsor.flight_shot, "flight"),
    geser(longsor.freeze, "freeze"),
    bidik("lapis", [(44.95, SEL + V(-7.6, 5.4, 11.6), SEL + V(0, 1.25, 0), 45), (46.6, SEL + V(-6.4, 4.6, 11.4), SEL + V(0.1, 1.2, 0), 44), (47.8, SEL + V(-5.4, 4.0, 10.8), SEL + V(0.25, 1.1, 0), 43)], "alpine", SEL, 16),
    bidik("atap", [(47.65, JALAN + V(7.2, 4.3, 5.6), JALAN + V(0.1, 2.35, -0.5), 50), (51.6, JALAN + V(5.8, 3.9, 5.2), JALAN + V(0.0, 2.6, -0.7), 48)], "noon", JALAN, 18),
    bidik("rem", [(51.45, J(-52.6, 4.6, 99.8), J(-59.6, 2.6, 94), 48), (52.2, J(-50.4, 4.4, 99.8), J(-57.3, 2.6, 94), 48), (53.14, J(-41.8, 4.2, 99.6), J(-48.9, 2.5, 94), 49), (53.55, J(-39.9, 4.0, 98.9), J(-46.9, 2.4, 94), 48),
                  (55.7, J(-40.6, 3.7, 97.9), J(-46.6, 2.35, 94), 46)], "noon", J(-52, 0, 94), 26, 0.14, ((52.2, 53.7),)),
    bidik("disapu", [(55.60, M(3.0, 3.3, 7.8), M(1.50, 2.73, 1.0), 50), (58.0, M(3.6, 4.3, 9.4), M(1.95, 2.75, 0.1), 51)], "dawn", M(0, -8, -10), 44),
    bidik("menabung", [(57.90, V(7.2, base + 18.0, 80.6), V(9.3, base + 16.9, 74), 46), (59.3, V(5.4, base + 19.4, 84.6), V(7.9, base + 16.8, 74.5), 47), (60.6, V(4.6, base + 18.8, 84.4), V(5.45, base + 16.25, 76.8), 45),
                       (62.05, V(4.8, base + 18.4, 83.4), V(5.40, base + 16.25, 76.8), 43)], "alpine", V(8, base + 14, 76), 22),
    bidik("kembali", [(61.95, J(-36.5, 3.5, 103.8), J(-37.0, 2.4, 94), 50), (63.85, J(-42.6, 3.4, 103.2), J(-43.0, 2.4, 94), 50)], "dawn", JEMBATAN, 26),
    bidik("tali", [(63.72, M(2.80, 1.55, 3.45), M(0.50, 1.14, 0.95), 40), (65.15, M(2.70, 1.55, 3.30), M(0.52, 1.22, 1.0), 40), (65.85, M(4.0, 2.55, 6.0), M(0.50, 2.05, 1.1), 48), (68.5, M(3.8, 2.55, 5.6), M(0.50, 2.1, 1.1), 47)], "dawn", M(0, -2, 0), 20),
]


# ------------------------------------------------------------ jam cerita asli <-> waktu suara Indonesia
PADANAN = np.array([
    (-5.0, -5.0), (0.0, 0.0), (0.60, 0.52), (1.35, 1.20), (1.90, 2.02), (3.30, 3.34),                       # meriam, gunung, di atas desanya
    (4.50, 4.05), (5.10, 4.70), (5.90, 5.75), (6.74, 6.75), (7.54, 7.70), (8.10, 8.40), (8.62, 9.20),       # lembah, dua desa, tiap sisi, turis, satu
    (9.30, 10.15), (9.90, 11.08), (10.50, 11.55), (11.52, 12.62), (11.78, 13.02), (12.66, 13.90), (13.45, 15.06), (13.94, 15.58), (14.64, 16.36),
    (15.18, 16.75), (15.90, 17.75), (16.46, 18.47), (17.62, 19.32), (18.26, 20.02), (18.98, 20.75), (19.88, 21.62),                       # Pak Kades, piyama, mengisi
    (20.94, 22.56), (21.58, 23.15), (22.42, 24.12), (23.14, 24.60), (23.62, 25.08), (24.95, 26.52), (27.86, 28.85), (28.47, 29.54), (29.94, 30.90),
    (30.66, 31.45), (31.94, 32.60), (32.60, 33.28), (32.96, 33.72), (33.66, 34.40), (34.60, 35.68),                                       # badai, menembak, diam
    (38.10, 38.55), (41.06, 41.45), (43.30, 43.66),                       # belokan, gunung, turun, hotel, cerobong
    (43.86, 44.20), (44.94, 45.30), (45.86, 46.10), (46.34, 46.75), (46.95, 47.72), (47.66, 48.36),                                       # lapisan, rapuh
    (48.42, 49.12), (49.24, 49.98), (49.88, 50.52), (50.62, 51.12), (51.46, 51.88), (52.10, 52.40), (53.14, 53.62), (53.55, 54.10), (54.66, 55.00), (55.60, 55.78),
    (55.97, 56.18), (57.90, 57.74), (59.30, 59.00), (60.34, 60.62), (61.14, 61.28), (61.94, 61.92),                                       # menabung, pemain ski, rem
    (62.82, 63.05), (63.72, 63.84), (65.06, 64.94), (65.20, 65.12), (65.62, 65.90), (66.26, 66.86), (66.82, 67.38), (68.40, 69.00), (80.0, 80.6)])
ke_id = PchipInterpolator(PADANAN[:, 0], PADANAN[:, 1])
_halus = np.linspace(-5, 80, 85001)
ke_asli = lambda t: float(np.interp(t, ke_id(_halus), _halus))


def pindah_jam(shot):
    p = lambda t: float(ke_id(t))
    r = lambda q: tuple((p(a), p(b)) for a, b in q)
    k = [(p(max(-4.9, x[0])), *x[1:]) for x in shot.keys]
    return Shot(shot.name, p(shot.start), k, light=shot.light, shadow=shot.shadow, sd={"sungai": 0.30, "pindah": 0.30}.get(shot.name, shot.sd), fast=r(shot.fast), rush=r(shot.rush), rim=shot.rim)


SHOTS = [pindah_jam(s) for s in SHOTS]


# ------------------------------------------------------------ benda
def meriam(m, o, yaw, angkat=0.62, mundur=0.0, s=1.0, kupluk=False):
    """Meriam kuningan di dudukan merah beroda kayu. Mengembalikan mulut laras, arah, dan pangkalnya."""
    R = rot(yaw)
    o = o - R[:, 2] * mundur
    D = R @ V(0, sin(angkat), cos(angkat))
    B = align(D)
    p = o + up * 0.98 * s
    awal = p - D * 0.78 * s
    m.shape(awal, s * V(0.01, 0.34, 0.39, 0.39, 0.35, 0.34, 0.41, 0.41, 0.34, 0.30, 0.36, 0.36, 0.29, 0.27, 0.36, 0.40, 0.37, 0.25), s * V(0, 0, 0.05, 0.17, 0.21, 0.64, 0.68, 0.80, 0.84, 1.36, 1.40, 1.50, 1.54, 2.00, 2.07, 2.19, 2.29, 2.30), 48, 0, B, 41)
    m.shape(awal, s * V(0.255, 0.24, 0.01), s * V(2.302, 2.25, 2.24), 35, 0, B, 33)
    m.ball(awal - D * 0.20 * s, 0.25 * s, 48, n=25, m=17)
    m.ball(awal - D * 0.02 * s, (0.17 * s,) * 3, 48, n=17, m=11)
    P = lambda x, y, z: o + R @ (s * V(x, y, z))
    for d in (-1, 1):
        m.box(P(0.45 * d, 0.80, -0.02), s * V(0.13, 0.74, 1.05), 36, 0, R)
        m.box(P(0.45 * d, 0.60, -0.68), s * V(0.13, 0.42, 0.75), 36, 0, R @ tilt(-0.18))
        c = P(0.66 * d, 0.56, 0.22)
        a = np.linspace(0, 2 * pi, 19)
        cincin = [c + R @ (0.55 * s * V(0, sin(v), cos(v))) for v in a]
        for u, v in zip(cincin, cincin[1:]):
            m.rod(u, v, 0.065 * s, 44, 0.45, 9)
        for v in a[:-1:2]:
            m.rod(c, c + R @ (0.52 * s * V(0, sin(v), cos(v))), 0.035 * s, 44, 0.7, 7)
        m.ball(c + R @ V(0.03 * d, 0, 0), s * V(0.10, 0.15, 0.15), 48, R=R, n=17, m=11)
    m.rod(P(-0.66, 0.56, 0.22), P(0.66, 0.56, 0.22), 0.07 * s, 35)
    m.box(P(0, 0.30, -0.95), s * V(0.80, 0.34, 0.70), 44, 0.5, R)
    mulut = awal + D * 2.30 * s
    if kupluk:                                              # meriam dibungkam dengan topi rajut
        for j in range(5):
            m.ball(mulut + D * s * (-0.16 + 0.11 * j), s * V(0.47 - 0.055 * j, 0.12, 0.47 - 0.055 * j), 53, j, B @ rot(j * 1.4), 27, 13)
        m.ball(mulut + D * 0.42 * s, 0.13 * s, 32, n=15, m=11)
    return mulut, D, awal - D * 0.42 * s


def tembakan(m, mulut, D, a, malam=False):
    """a = umur tembakan (detik)."""
    if not 0 <= a < 2.6:
        return
    m.uniforms.update(flash=(1.15 if malam else 0.62) * np.exp(-9 * a), burst=tuple(mulut + 0.5 * D))
    if a < 0.13:
        g = 1 - a / 0.15
        B = align(D)
        for j in range(8):
            m.shape(mulut, V(0.02, 0.24, 0.13, 0.005) * (0.6 + g), V(0, 0.18, 0.75, 1.65) * (0.7 + 2.2 * a) * (1 + 0.25 * sin(5 * j)), 52, j % 2, B @ rot(j * pi / 4) @ tilt(0.52), 9)
        m.shape(mulut, V(0.02, 0.34, 0.24, 0.005), V(0, 0.3, 1.1, 2.4) * (0.6 + 3 * a), 52, 1, B, 13)
    r = np.random.default_rng(9).random((5, 130))
    u = 1 - np.exp(-3.2 * a)
    sudut = r[0] * 2 * pi
    X = align(D)
    q = mulut + np.outer(u * (0.5 + 3.4 * r[1]), D) + (u * (0.15 + 0.95 * r[2]) * np.stack((np.cos(sudut), 0 * sudut, np.sin(sudut)))).T @ X.T + np.outer(0.35 * a * r[3], up)
    m.air.emit(q, (0.16 + 0.55 * r[4]) * (0.35 + u), 0.62 * np.exp(-1.5 * a) * ease(0, 0.05, a), 3, r[3])


def peluru(m, mulut, sasaran, a, lama=0.75, lengkung=6.0):
    if 0 < a < lama:
        u = a / lama
        c = lerp(mulut, sasaran, u) + up * lengkung * 4 * u * (1 - u)
        m.ball(c, 0.20 + 0.5 * u, 35, n=17, m=11)
        r = np.random.default_rng(4).random((4, 60))
        v = np.clip(u - 0.16 * r[0], 0, 1)
        q = lerp(mulut, sasaran, v[:, None]) + (lengkung * 4 * v * (1 - v))[:, None] * up + (r[1:4].T - 0.5) * 0.4
        m.air.emit(q, 0.10 + 0.25 * r[0] + 0.35 * u, 0.42 * (1 - r[0]), 3, r[1])


def sungai_salju(m, a, awal=16.0, akhir=61.0, lama=2.7, tebal=1.0):
    """Sungai salju kecil turun di jalur x=-86, lalu membelok ke belakang toko roti."""
    if not 0 < a < lama + 1.2:
        return
    u = min(1.0, a / lama)
    kepala = awal + (akhir - awal) * (0.25 * u + 0.75 * u * u * (2 - u))
    ekor = awal + (kepala - awal) * 0.38 * ease(0.15, 1.0, u)
    xs = lambda z: -86 + 0.9 * np.sin(0.19 * z) - 5.0 * np.clip((z - 47) / 14, 0, 1) ** 1.5
    z = np.linspace(ekor, kepala, 74)
    lebar = 1.9 * tebal * np.clip((kepala - z) / 5 + 0.55, 0, 1) * np.clip((z - ekor) / 5 + 0.35, 0, 1)
    pudar = np.clip((lama + 1.2 - a) / 0.6, 0, 1)
    for j in range(9):
        w = np.linspace(j / 9, (j + 0.93) / 9, 4) * 2 - 1
        x = xs(z)[:, None] + lebar[:, None] * w + 0.10 * np.sin(2.1 * z - 19 * a + j)[:, None]
        y = height(z)[:, None] + (0.10 + 0.42 * tebal * (1 - w**2) + 0.10 * np.sin(2.7 * z - 23 * a + 2 * j)[:, None]) * pudar
        q = np.stack((x, y, np.broadcast_to(z[:, None], x.shape)), 2)
        m.add(q, 69 if j % 2 else 60, 0.0 if j % 2 else 4.0, closed=False)
    r = np.random.default_rng(23).random((6, 1500))
    f = np.array([xs(kepala), height(kepala), kepala])
    jalan = 1 - 0.75 * ease(lama, lama + 0.7, a)
    n = 420
    sudut = r[0, :n] * 2 * pi + 3 * a
    jari = tebal * (0.5 + 2.6 * np.sqrt(r[1, :n]))
    p = f + np.stack((jari * np.cos(sudut), 0.15 + 2.1 * tebal * r[2, :n] * (1.15 - 0.28 * jari / tebal), 0.75 * jari * np.sin(sudut) - 1.0), 1)
    m.air.emit(p, tebal * (0.26 + 0.62 * r[3, :n]), 0.62 * jalan * ease(0, 0.25, a), 1, r[4, :n])
    s = 700
    zz = lerp(ekor, kepala + 0.8, r[0, n : n + s])
    hidup = (r[1, n : n + s] + 1.7 * a) % 1
    p = np.stack((xs(zz) + (r[2, n : n + s] * 2 - 1) * 2.2 * tebal, height(zz) + 0.3 + 2.4 * hidup * (1 - hidup) * (0.5 + r[3, n : n + s]) * tebal, zz + hidup), 1)
    m.air.emit(p, 0.030 + 0.075 * r[4, n : n + s] ** 2, 0.85 * jalan, 0, r[5, n : n + s])
    for i in range(14):
        c = f + V((r[0, i] * 2 - 1) * 2.0 * tebal, 0.25 + 0.6 * abs(sin(6 * a + i)), 0.9 - 1.6 * r[1, i])
        slab(m, i + 20, c, tebal * (0.16 + 0.24 * r[2, i]) * V(1.2, 0.6, 1) * jalan, rot(i) @ tilt(5 * a + i))


def koper(m, tangan, yaw, warna=0):
    R = rot(yaw)
    c = tangan - up * 0.40
    m.box(c, (0.24, 0.52, 0.72), 58, warna, R)
    m.box(c, (0.255, 0.06, 0.735), 35, 0, R)
    for y in (-0.22, 0.22):
        for z in (-0.32, 0.32):
            m.box(c + R @ V(0, y, z), (0.265, 0.10, 0.11), 48, 0, R)
    m.rod(c + R @ V(0, 0.26, -0.13), tangan + R @ V(0, 0, -0.10), 0.022, 35, 0, 7)
    m.rod(c + R @ V(0, 0.26, 0.13), tangan + R @ V(0, 0, 0.10), 0.022, 35, 0, 7)
    m.rod(tangan + R @ V(0, 0, -0.10), tangan + R @ V(0, 0, 0.10), 0.028, 35, 0, 7)


def turis_jalan(m, t, spec, asal, yaw, id, warna, cad=3.5, stride=0.82, **a):
    """Berjalan sambil membawa koper merah."""
    o = asal + rot(yaw)[:, 2] * t * cad * stride
    ayun = cos(t * cad * pi)
    R = rot(yaw)
    h = walk(m, t, spec, asal, yaw, stride, cad, id=id, **a)
    koper(m, o + R @ V(0.476, 1.52 + 0.13 * ayun**2, 0.12 + ayun * 0.48), yaw, warna)
    return h


def mobil(m, o, yaw, salju=0.0, luncur=0.0, tepi=1.0, sopir=None, t=0.0, putar=0.0, wiper=0.0, ungkit=0.0, ekspresi=None):
    """Mobil merah kecil. salju = tebal salju di atap, luncur 0..1 = salju pindah ke kaca depan, tepi = bagian atap yang masih bersalju."""
    R = rot(yaw) @ tilt(ungkit)
    P = lambda x, y, z: o + R @ V(x, y, z)
    m.box(P(0, 0.88, 0), (2.30, 0.78, 4.70), 36, 0, R)
    m.box(P(0, 1.30, 1.62), (2.14, 0.20, 1.44), 36, 0, R)
    m.box(P(0, 1.30, -1.95), (2.14, 0.20, 0.80), 36, 0, R)
    m.box(P(0, 0.52, 0), (2.38, 0.16, 4.86), 35, 0, R)
    for z in (2.42, -2.42):
        m.box(P(0, 0.62, z), (2.44, 0.20, 0.16), 11, 0, R)
    for d in (-1, 1):
        m.box(P(1.02 * d, 1.34, -0.35), (0.14, 0.14, 2.60), 36, 0, R)
        for a, b in (((1.00, 1.36, 0.94), (0.92, 2.98, 0.42)), ((1.00, 1.36, -0.45), (0.92, 2.98, -0.45)), ((1.00, 1.36, -1.58), (0.92, 2.98, -1.24))):
            m.rod(P(a[0] * d, *a[1:]), P(b[0] * d, *b[1:]), 0.062, 36, 0, 9)
        m.ball(P(0.72 * d, 1.02, 2.37), (0.23, 0.23, 0.10), 48, R=R, n=21, m=13)
        m.ball(P(0.72 * d, 1.02, 2.42), (0.185, 0.185, 0.09), 46, R=R, n=21, m=13)
        m.ball(P(0.86 * d, 1.00, -2.37), (0.12, 0.16, 0.06), 72, 0, R, 13, 9)
        for z in (1.46, -1.46):
            W = R @ roll(-pi / 2) @ rot(putar)
            c = P(1.02 * d, 0.46, z)
            m.shape(c - W[:, 1] * 0.17, [0.01, 0.40, 0.46, 0.46, 0.40, 0.01], [0, 0, 0.05, 0.29, 0.34, 0.34], 35, 0, W, 27)
            m.ball(c + R[:, 0] * 0.17 * d, (0.05, 0.24, 0.24), 57, R=R, n=17, m=11)
            for j in range(5):
                q = R @ tilt(putar + j * 2 * pi / 5)
                m.box(c + R[:, 0] * 0.205 * d + q[:, 1] * 0.13, (0.03, 0.17, 0.06), 11, 0, q)
    m.box(P(0, 1.05, 2.36), (0.86, 0.34, 0.08), 35, 0, R)
    for y in (0.95, 1.05, 1.15):
        m.box(P(0, y, 2.41), (0.80, 0.035, 0.05), 11, 0, R)
    m.box(P(0, 3.02, -0.41), (2.02, 0.15, 1.86), 36, 0, R)
    m.box(P(0, 1.40, 0.98), (1.96, 0.08, 0.10), 35, 0, R)
    m.rod(P(-0.9, 2.96, 0.43), P(0.9, 2.96, 0.43), 0.05, 36, 0, 8)
    m.box(P(0, 1.55, -1.30), (1.80, 0.90, 0.20), 44, 0.4, R)
    if sopir is not None:
        hip = P(0, 0.80, -0.30)
        B = R @ tilt(0.05 - 0.10 * ungkit)
        head = hip + B @ V(0, 1.47, 0.09)
        who, slot = _material(m, driver, ekspresi)
        m.shape(hip, 0.36 * V(0.009, 0.54, 0.78, 0.953, 1.056, 1.01, 0.934, 0.87, 0.61, 0.001), [0, 0.003, 0.026, 0.067, 0.25, 0.53, 0.9, 1.02, 1.1, 1.136], 5, slot, B, 33, 0.84)
        _skull(m, head, B, who, driver, slot)
        _hair(m, head, B, who, slot)
        setir = P(0, 1.62, 0.52)
        S = R @ tilt(-0.9)
        a = np.linspace(0, 2 * pi, 17)
        for u, w in zip(a, a[1:]):
            m.rod(setir + S @ V(0.31 * cos(u), 0, 0.31 * sin(u)), setir + S @ V(0.31 * cos(w), 0, 0.31 * sin(w)), 0.030, 35, 0, 7)
        for d in (-1, 1):
            sh, h = hip + B @ V(0.32 * d, 0.87, 0.03), setir + S @ V(0.30 * d, 0, 0)
            m.leg(sh, (sh + h) / 2 + B @ V(0.16 * d, -0.16, 0), h, d, 0.032)
            m.ball(h, 0.085, 8, 2)
    if salju > 0.01:
        u, h = luncur, salju
        pusat = jalur([(0, 3.09, -0.41, 0.0), (0.35, 3.06, 0.35, 0.10), (0.7, 2.45, 0.98, 0.72), (1.0, 2.02, 1.12, 0.95)])(u)
        S = R @ tilt(pusat[2])
        c = P(0, pusat[0], pusat[1])
        pj = 0.98 * tepi
        nx, nz = 15, 17
        X, Z = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(-1, 1, nz))
        bulat = (1 - np.abs(X) ** 5) * (1 - np.abs(Z) ** 5)
        Y = h * (0.10 + 0.90 * bulat ** 0.55) * (1 + 0.07 * np.sin(5 * X + 2) + 0.06 * np.cos(7 * Z))
        q = np.stack((1.06 * X, Y, pj * Z - (1 - tepi) * 0.98), 2)
        m.add(q[::-1] @ S.T + c, 24, 0.6)
        e = np.random.default_rng(14).random((44, 5))
        for j, (a1, a2, a3, a4, a5) in enumerate(e):         # tepi berupa gumpalan besar kecil
            sisi, w = j % 4, (j // 4 + a1) / 11 * 2 - 1
            x, z = (1.00 * (1 if sisi == 0 else -1), pj * w) if sisi < 2 else (0.98 * w, pj * (1 if sisi == 2 else -1))
            m.ball(c + S @ V(x, h * (0.02 + 0.20 * a2), z - (1 - tepi) * 0.98), (0.16 + 0.24 * a3, 0.09 + 0.26 * h * a4, 0.16 + 0.24 * a5), 24, 0, S @ rot(3 * a1), 17, 11)
        for j in range(9):
            a1, a2, a3, a4, a5 = e[j]
            m.ball(c + S @ V(1.3 * a1 - 0.65, h * (0.80 + 0.12 * a2), pj * (1.2 * a3 - 0.6) - (1 - tepi) * 0.98), (0.30 + 0.25 * a4, 0.22 * h, 0.30 + 0.25 * a5), 24, 0, S, 17, 11)
    if wiper > 0:
        a = P(0.25, 1.52, 1.50)
        d = R @ roll(0.9 * sin(wiper)) @ tilt(0.25) @ V(0, 1, 0)
        m.rod(a, a + d * 1.25, 0.030, 35, 0, 8)
        m.rod(a + d * 0.45, a + d * 1.32, 0.045, 11, 0, 8)
    return P


# ------------------------------------------------------------ dunia
def dunia(m):
    longsor.world_mesh(m)
    z = np.linspace(12, 58, 116)                            # dinding salju di kiri kanan jalur sungai, menyambung
    for d in (-1, 1):
        pusat = -86 + 0.9 * np.sin(0.19 * z) - 5.0 * np.clip((z - 47) / 14, 0, 1) ** 1.5 + d * (3.4 + 0.22 * np.sin(0.9 * z + d))
        ujung = np.clip((z - 12) / 4, 0, 1) * np.clip((58 - z) / 4, 0, 1)
        w = np.linspace(-1, 1, 15)
        x = pusat[:, None] + (1.30 + 0.20 * np.sin(1.27 * z + 2 * d))[:, None] * w
        t = (0.62 + 0.14 * np.sin(0.71 * z + d) + 0.09 * np.sin(1.9 * z)) * ujung
        y = height(z)[:, None] - 0.12 + t[:, None] * (1 - w**2) ** 0.8
        m.add(np.stack((x, y, np.broadcast_to(z[:, None], x.shape)), 2), 24, 0.0, closed=False)
    m.shape(SEL - up * 0.4, [4.6, 4.5, 3.9, 0.01], [0, 0.30, 0.45, 0.47], 24, n=41)


# ------------------------------------------------------------ menara: anak tangga lalu lantai atas
def tapak(n):
    if n <= 0:
        a = -0.41 + 0.264 * n
        return V(3.49 * sin(a), 0.435 * n, 3.49 * cos(a)), a + pi / 2
    j = [(-1.39, 3.20), (-0.80, 2.80), (-0.15, 2.40), (0.45, 1.95), (0.98, 1.50), (1.28, 1.12), (1.30, 1.05)]
    i = int(min(n, 6))
    x, z = j[i]
    dx, dz = (j[i][0] - j[i - 1][0], j[i][1] - j[i - 1][1]) if i < 6 else (0.6, 0.3)
    return V(x, 0, z), float(np.arctan2(dx, dz)) if i < 6 else 0.75


def naik(m, t, spec, fase, akhir=99, id="naik", yaw_akhir=0.75, henti=0.0, **a):
    """Menaiki tangga menara. fase = nomor anak tangga (0 = lantai atas)."""
    fase = min(fase, akhir)
    tempat = lambda n: tapak(min(n, akhir))

    def at(n, d):
        p, y = tempat(n)
        return MENARA + p + rot(y) @ V(0.17 * d, 0, -0.10)

    kaki = steps(fase, at, heading=lambda n: tempat(n)[1], contact=0.72)
    n = int(np.floor(fase))
    (p0, y0), (p1, y1) = tempat(n), tempat(n + 1)
    u = fase - n
    y1 = y0 + (y1 - y0 + pi) % (2 * pi) - pi
    o, yaw = MENARA + lerp(p0, p1, u), lerp(y0, y1, u)
    yaw = lerp(yaw, yaw_akhir, henti)
    if henti > 0.5:
        kaki = None
    s = cos(fase * pi) * (1 - henti)
    R = rot(yaw)
    tangan = a.pop("tangan", None)
    h = [o + R @ V(0.50 * d, 1.62, 0.16 + d * s * 0.45) for d in (-1, 1)]
    if tangan is not None:
        h = [lerp(h[i], tangan[i], henti) for i in (0, 1)]
    return (*pose(m, t, spec, o, yaw, feet=kaki, hands=h, bob=0.07 * sin(fase * pi) ** 2 * (1 - henti), lean=0.12 * (1 - henti) + a.pop("lean", 0), id=id, **a), o)


MERIAM = (V(0.10, 0, -0.35), pi)


def sentak(a):
    return 0.42 * ease(0, 0.05, a) * (1 - ease(0.12, 0.75, a)) if a > 0 else 0.0


def pegang_tali(m, pangkal, tangan):
    q = [lerp(pangkal, tangan, u) - up * 0.10 * sin(pi * u) for u in np.linspace(0, 1, 8)]
    for a, b in zip(q, q[1:]):
        m.rod(a, b, 0.024, 12, 0, 7)


def penembak(m, T, boom, o=V(1.30, 0, 1.05), yaw=0.75, siap=True, turn=0.0, ekspresi=None, spec=gunner, id="gunner", nod=0.0, genggam=((-0.72, 1.30, -0.10), (0.10, 1.70, 0.62))):
    """Berdiri di samping pangkal meriam dan menarik tali tepat saat boom."""
    mulut, D, pangkal = meriam(m, MENARA + MERIAM[0], MERIAM[1], mundur=sentak(T - boom))
    tembakan(m, mulut, D, T - boom, m.shot == "tembak")
    P, R = MENARA + o, rot(yaw)
    tarik = ease(boom - 0.16, boom - 0.01, T) * (1 - ease(boom + 0.25, boom + 0.9, T))
    tangan = lerp(P + V(*genggam[0]), P + V(*genggam[1]), tarik)
    lain = P + R @ V(0.50, 1.42, 0.20)
    lain = lerp(lain, P + R @ V(0.50, 2.88, 0.05), ease(boom - 0.45, boom - 0.2, T) * (1 - ease(boom + 0.5, boom + 0.8, T)))
    kejut = ease(boom, boom + 0.05, T) * (1 - ease(boom + 0.1, boom + 0.6, T))
    h = pose(m, T, spec, P, yaw, turn=turn, nod=nod + 0.10 * kejut, lean=0.10 * kejut, bob=-0.05 * kejut, hands=[tangan, lain], id=id, expression=ekspresi)
    pegang_tali(m, pangkal, tangan)
    return h, mulut, D, pangkal, tangan


# ------------------------------------------------------------ adegan
def hook(m, T):
    boom = 0.60
    (_, _), mulut, D, _, _ = penembak(m, T, boom, turn=0.10 - 0.95 * ease(0.62, 0.9, T), ekspresi="squint" if boom - 0.06 < T < boom + 0.30 else None)
    kena = L(-86, 0, 12)
    peluru(m, mulut, kena, T - boom, 0.72, 7.0)
    m.air.powder(kena + up, (T - boom - 0.70) / 1.1, 7.0)
    sungai_salju(m, T - 1.38, 13, 54, 2.3, 2.3)


def lembah(m, T):
    p = V(-36.35, base + 0.24, 94)
    kiri, kanan = ease(7.10, 7.35, T) * (1 - ease(7.60, 7.80, T)), ease(7.62, 7.86, T) * (1 - ease(8.12, 8.35, T))
    bahu = ease(8.10, 8.35, T)
    R = rot(0.0)
    tangan = [p + V(-0.52, 1.40 + 0.55 * bahu, 0.18 + 0.15 * bahu), p + V(0.55, 1.42, 0.12)]
    pose(m, T, guest, p, 0.0, turn=-0.95 * kiri + 0.95 * kanan, nod=0.02, bank=0.05 * (kanan - kiri), hands=tangan, id="pilih", expression="surprised" if T > 8.12 else None)
    koper(m, tangan[1], 0.0, 2)
    for j, (x, arah, spec) in enumerate(((-50, 1, flat), (-56, 1, bowler), (-25, -1, fur), (-20, -1, brim))):
        turis_jalan(m, T - 3.3, spec, V(x, base + 0.24, 92.4 - 0.5 * (j % 2)), arah * pi / 2, f"lewat{j}", j % 3, 2.0, 0.72)


def menara(m, T):
    boom = 11.52
    fase = float(np.interp(T, [8.4, 10.35, 12], [-4.2, 5.0, 5.0]))
    henti = ease(10.25, 10.6, T)
    P = MENARA + tapak(5)[0]
    mulut, D, pangkal = meriam(m, MENARA + MERIAM[0], MERIAM[1], mundur=sentak(T - boom))
    tembakan(m, mulut, D, T - boom)
    tarik = ease(boom - 0.16, boom - 0.01, T)
    kiri = lerp(P + V(-0.72, 1.30, -0.10), P + V(0.15, 1.72, 0.60), tarik)
    kanan = P + rot(1.15) @ V(0.50, 1.40, 0.16)
    kejut = ease(boom, boom + 0.05, T)
    h, H, o = naik(m, T, gunner, fase, 5, "gunner", 1.15, henti, tangan=[kiri, kanan], turn=0.25 * ease(10.5, 10.8, T) - 0.55 * ease(11.05, 11.4, T), nod=0.05 + 0.08 * kejut,
                   expression="blink" if boom - 0.02 < T < boom + 0.22 else None)
    if henti > 0.4:
        pegang_tali(m, pangkal, lerp(pangkal, kiri, ease(0.4, 1.0, henti)))
    m.air.breath(h, H, T)


def sungai(m, T):
    sungai_salju(m, T - 11.35, 17, 60, 2.75, 1.15)


def roti(m, T):
    sungai_salju(m, T - 11.35, 17, 60, 2.75, 1.15)
    m.air.powder(J(-91.5, 7.2, 63.5), (T - 13.62) / 1.5, 5.2)
    m.air.powder(J(-88.0, 5.6, 63.0), (T - 13.80) / 1.4, 4.2)
    p = J(-89.4, 0, 76.6)
    lihat = ease(13.75, 13.95, T) * (1 - ease(14.25, 14.45, T))
    goyang = 0.02 * sin(38 * T) * ease(13.65, 13.8, T) * (1 - ease(14.2, 14.5, T))
    baki = p + V(0.0, 1.98, 0.72)
    pose(m, T, baker, p + up * abs(goyang), 0.12, turn=-1.05 * lihat, nod=-0.10 * lihat, hands=[baki + V(-0.42, -0.06, -0.05), baki + V(0.42, -0.06, -0.05)], id="baker",
         expression="surprised" if 13.70 < T < 14.25 else "blink" if 14.48 < T < 14.58 else "neutral")
    m.box(baki, (1.05, 0.06, 0.62), 11, 0, rot(0.12))
    for j in range(4):
        m.ball(baki + rot(0.12) @ V(-0.36 + 0.24 * j, 0.11 + abs(goyang) * 3, 0.0), (0.10, 0.10, 0.27), 48, R=rot(0.12), n=15, m=9)


def piyama(m, T):
    meriam(m, MENARA + MERIAM[0], MERIAM[1])
    P = MENARA + V(1.45, 0, 0.95)
    tatap = ease(15.7, 16.0, T) * (1 - ease(17.75, 17.95, T))
    pose(m, T, gunner, P, 0.25, turn=-0.85 * tatap, nod=0.04, id="gunner", expression="blink" if 17.98 < T < 18.10 else None)
    fase = float(np.interp(T, [14.4, 16.05, 19], [-6.2, 2.6, 2.6]))
    henti = ease(15.95, 16.25, T)
    akhir = MENARA + lerp(tapak(2)[0], tapak(3)[0], 0.6)
    w = 15 * T
    marah = ease(16.35, 16.5, T) * (1 - ease(18.1, 18.25, T))
    tunjuk = ease(17.05, 17.25, T) * (1 - ease(17.5, 17.65, T))
    R = rot(0.55)
    kiri = akhir + R @ V(-0.80, 1.75 + marah * (0.55 + 0.35 * sin(w)), 0.25)
    kanan = akhir + R @ V(0.80, 1.75 + marah * (0.55 + 0.35 * sin(w + 1.6)), 0.25)
    kanan = lerp(kanan, akhir + R @ V(0.95, 2.95, -0.55), tunjuk)
    naik(m, T, mayor, fase, 2.6, "mayor", 0.55, henti, tangan=[kiri, kanan], turn=0.38 * henti, nod=-0.05 + 0.09 * sin(13 * T) * marah, bank=0.05 * sin(9 * T) * marah,
         expression="surprised" if T > 15.0 else "neutral")


def isi(m, T):
    masuk = ease(18.82, 19.02, T)
    mulut, D, _ = meriam(m, MENARA + MERIAM[0] + up * 0.03 * sin(40 * T) * np.exp(-9 * max(0, T - 19.02)) * (T > 19.02), MERIAM[1])
    P = MENARA + V(-1.12, 0, -1.55)
    bola = lerp(P + V(0.62, 2.05, 0.30), mulut + D * 0.55 + V(0.10, 0.10, 0), ease(18.40, 18.80, T))
    bola = lerp(bola, mulut - D * 0.6, masuk)
    if masuk < 0.95:
        m.ball(bola, 0.215, 35, n=25, m=17)
    tahan = 1 - ease(18.95, 19.2, T)
    kiri, kanan = bola + V(-0.10, 0.02, 0.24), bola + V(-0.10, 0.02, -0.24)
    diam = [P + rot(pi / 2) @ V(-0.5, 1.40, 0.15), P + rot(pi / 2) @ V(0.5, 1.40, 0.15)]
    if masuk > 0:
        kiri, kanan = mulut + D * 0.15 + V(-0.10, 0.10, 0.26), mulut + D * 0.15 + V(-0.10, 0.10, -0.26)
    pose(m, T, gunner, P, pi / 2 - 0.05, turn=-0.10 * tahan + 0.10 * (1 - tahan), nod=0.22 * tahan, lean=0.10 * tahan, hands=[lerp(diam[0], kiri, tahan), lerp(diam[1], kanan, tahan)], id="gunner",
         expression="blink" if 19.45 < T < 19.58 else None)
    pose(m, T, mayor, MENARA + V(-1.35, 0, 0.42), 1.75, turn=0.35, nod=0.05, hands=None, id="mayor", expression="surprised" if T > 19.05 else "neutral")


def bibir(p, R, h=2.62):
    """Posisi tangan dengan telunjuk di bibir."""
    return p + R @ V(0.08, h, 0.62)


def telunjuk(m, tangan, H):
    m.rod(tangan, tangan + H @ V(-0.01, 0.17, 0), 0.030, 8, 2, 9)
    m.ball(tangan + H @ V(-0.01, 0.17, 0), 0.031, 8, 2, n=9, m=7)


def ssst(m, T, spec, p, yaw, id, dari=0.0, ekspresi=None, turn=0.0, jinjit=0.0):
    R = rot(yaw)
    tinggi = {"mayor": 2.45, "owner": 2.86, "waiter": 2.74}.get(spec.name, 2.62)
    u = ease(dari, dari + 0.3, T)
    kanan = lerp(p + R @ V(0.52, 1.45, 0.2), bibir(p, R, tinggi - 0.05) + up * jinjit, u)
    h, H = pose(m, T, spec, p, yaw, turn=turn, nod=0.05, bob=jinjit, hands=[p + R @ V(-0.52, 1.42 + jinjit, 0.18), kanan], id=id, expression=ekspresi)
    if u > 0.6:
        telunjuk(m, kanan, H)
    return h, H


def sunyi(m, T):
    ssst(m, T, owner, A(-2.75, 0, 1.75), 0.30, "owner", 20.0, "blink" if 20.62 < T < 20.74 else None, turn=0.12 * sin(1.2 * T))
    meriam(m, A(-0.25, 0, 1.55), 0.55, 0.50, s=0.86, kupluk=True)
    # pintu ditutup pelan-pelan dengan bantal
    tutup = ease(22.30, 23.12, T)
    engsel = A(1.36, 0.0, -1.14)
    R = rot(-1.05 * (1 - tutup))
    m.box(engsel + R @ V(1.12, 1.88, 0.06), (2.22, 3.72, 0.13), 44, 0.75, R)
    for y in (0.75, 1.9, 3.05):
        m.box(engsel + R @ V(1.12, y, 0.14), (2.0, 0.14, 0.05), 35, 0, R)
    gagang = engsel + R @ V(2.02, 1.72, 0.20)
    m.ball(gagang, 0.085, 48, n=15, m=11)
    m.box(A(2.5, 1.88, -1.17), (2.2, 3.7, 0.02), 34, 0)
    p = A(4.35, 0, 0.55)
    bantal = engsel + R @ V(2.28, 1.35, 0.10)
    m.ball(bantal, (0.42, 0.52, 0.20), 53, 0, R, 27, 17)
    lega = ease(23.18, 23.35, T)
    pose(m, T, waiter, p, -0.95 + 0.55 * lega, turn=-0.05, nod=0.10 * (1 - lega), lean=0.14 * (1 - lega), bob=0.10 * (1 - lega), hands=[gagang + V(0.02, 0.05, 0.12), p + rot(-0.7) @ V(0.55, 1.75, 0.35)], id="waiter",
         expression="blink" if T > 23.22 else "neutral")
    m.air.snow(m.eye, T, 160, 16)


BARIS = ((guest, 0), (fur, 2), (flat, 0), (bowler, 2), (brim, 1), (guest, 2), (fur, 0))


def pindah(m, T):
    t = T - 23.62
    for j, (spec, w) in enumerate(BARIS):
        turis_jalan(m, t + 0.13 * j, spec, V(-44.0 - 1.75 * j, base + 0.24, 94.6 - 0.75 * (j % 2)), pi / 2, f"rombongan{j}", w, 3.9, 0.92, turn=-(0.80, 0.45, 0.95, 0.60)[j % 4], nod=0.03)
    # Penembak dan wali desa... tidak: hanya papan desa yang ditinggalkan
    m.air.snow(m.eye, T, 160, 16)


def mulus(m, T):
    m.air.snow(m.eye, T, 220, 14)
    m.uniforms["glint"] = (T - 26.0) * 0.8


def belum(m, T):
    z = 31.0
    a, b = L(-0.95, 0, z), L(1.05, 0, z + 0.1)
    angkat = ease(28.45, 28.70, T) * (1 - ease(29.05, 29.3, T))
    tahan = ease(28.62, 28.82, T)
    kaki = [(b + V(-0.19, 0, 0), 0), (b + V(0.20, 0.42 * angkat, 0.10 + 0.62 * angkat), None if angkat > 0.02 else 0, tilt(-0.35 * angkat))]
    pose(m, T, guest, b, 0.0, turn=-0.55 * ease(28.85, 29.05, T), feet=kaki, bank=0.07 * angkat, id="turis", expression="surprised" if T > 28.80 else None)
    R = rot(0.12)
    kiri = a + R @ V(-0.52, 1.42, 0.2)
    kanan = lerp(a + R @ V(0.52, 1.45, 0.2), b + V(-0.10, 1.95, 0.62), tahan)
    pose(m, T, owner, a, 0.12, turn=0.50 * tahan * (1 - ease(29.25, 29.5, T)), nod=0.04, hands=[kiri, kanan], id="owner", expression="blink" if 29.55 < T < 29.68 else None)
    m.air.snow(m.eye, T, 160, 14)


def badai_salju(m, T, kuat=1.0):
    r = np.random.default_rng(3).random((6, 4200))
    span = 26.0
    p = np.stack((r[0] * span - 17 * T * (0.7 + 0.6 * r[3]), r[1] * span - 7.5 * T * (0.7 + 0.5 * r[4]), r[2] * span + 5 * T), 1)
    p = m.eye + (p - m.eye) % span - span / 2
    m.air.emit(p, (0.022 + 0.075 * r[5] ** 3) * kuat, 0.65 + 0.35 * r[4], 0, r[3])
    n = 150
    q = np.stack((r[0, :n] * 60 - 13 * T, r[1, :n] * 34 - 2 * T, r[2, :n] * 60 + 3 * T), 1)
    q = m.eye + (q - m.eye) % V(60, 34, 60) - V(30, 17, 30)
    jauh = np.linalg.norm(q - m.eye, axis=1)
    m.air.emit(q, 2.2 + 3.0 * r[3, :n], 0.21 * kuat * np.clip((jauh - 6) / 6, 0, 1), 1, r[4, :n])


def badai(m, T):
    meriam(m, MENARA + MERIAM[0], MERIAM[1])
    pose(m, T, gunner, MENARA + V(1.30, 0, 1.05), 0.75, lean=0.06 + 0.03 * sin(7 * T), id="gunner")
    pose(m, T, mayor, MENARA + V(-1.75, 0, 1.75), 0.55, bank=0.05 * sin(6 * T), hands=[MENARA + V(-2.15, 1.75, 1.62), MENARA + V(-2.10, 2.15, 1.68)], id="mayor", expression="surprised")
    badai_salju(m, T, 1.0 + 0.4 * ease(31.6, 32.0, T))


def tembak(m, T):
    penembak(m, T, 32.96, yaw=1.0, turn=0.10, ekspresi="squint" if 32.90 < T < 33.2 else None)
    q = MENARA + V(0.35, 0, 1.85)
    R = rot(1.05)
    pose(m, T, mayor, q, 1.05, lean=-0.06, bob=-0.05, bank=0.07 * sin(9 * T), hands=[q + R @ V(-0.62, 2.55, 0.12), q + R @ V(0.62, 2.55, 0.12)], id="mayor", expression="surprised" if T < 32.88 else "squint" if T < 33.25 else "surprised")
    badai_salju(m, T, 0.85)


def diam(m, T):
    j = 0.06 + 0.03 * sin(5 * T)
    ssst(m, T, owner, A(-2.45, 0, 1.75), 0.22, "owner", 33.2, "blink" if 34.1 < T < 34.22 else None, jinjit=j)
    ssst(m, T, waiter, A(-0.75, 0, 1.95), 0.0, "waiter", 33.2, jinjit=j)
    ssst(m, T, brim, A(0.95, 0, 1.75), -0.22, "tamu", 33.2, jinjit=j)
    for i in range(16):                                      # salju menumpuk diam-diam di depan mereka
        m.ball(A(-4.2 + 0.55 * i, 0.0, 2.75 + 0.18 * sin(3 * i)), (0.55, 0.42 + 0.16 * sin(2 * i) + 0.15 * (T - 33.65), 0.55), 24, n=17, m=11)
    badai_salju(m, T, 0.8)


LAPIS = [(44.97, 0.50, 71), (45.26, 0.46, 24), (45.50, 0.42, 69), (45.74, 0.30, 0), (46.04, 0.50, 71), (46.30, 0.44, 24)]


def lapis(m, T):
    """Potongan salju: enam lapisan jatuh bertumpuk; lapisan keempat rapuh."""
    y = 0.06
    geser_ = 0.95 * ease(46.95, 47.55, T)
    turun = 0.13 * ease(46.85, 47.10, T)
    r = np.random.default_rng(8)
    for j, (t0, h, k) in enumerate(LAPIS):
        u = np.clip((T - t0 + 0.20) / 0.20, 0, 1)
        if u <= 0:
            y += h
            continue
        jatuh = 5.0 * (1 - u * u)
        pantul = 0.10 * abs(sin(15 * (T - t0))) * np.exp(-8 * (T - t0)) if T > t0 else 0
        gepeng = 1 - 0.16 * np.exp(-14 * (T - t0)) * (T > t0)
        atas = j > 3
        dx = geser_ if atas else 0.0
        c = SEL + V(dx, y + h * gepeng / 2 + jatuh + pantul * 0.3 - (turun if atas else 0), 0)
        R = roll(-0.07 * geser_) if atas else eye3
        if k:
            w = 4.3 - 0.05 * ((j * 7) % 3)
            m.box(c, (w, h * gepeng * 0.98, 3.1), k, 0.4 * (j % 2), R)
            for s in range(9):                               # tepi atas tidak rata
                e = np.random.default_rng(31 * j + s).random(4)
                m.ball(c + R @ V(-w / 2 + w * (s + e[0]) / 9, h * 0.40, 1.50), (0.30 + 0.22 * e[1], h * (0.13 + 0.10 * e[2]), 0.10 + 0.10 * e[3]), 24, n=13, m=9)
                m.ball(c + R @ V(-w / 2 + 0.03, h * 0.40, 1.5 - 3.0 * (s + e[1]) / 9), (0.10 + 0.08 * e[3], h * (0.13 + 0.10 * e[0]), 0.28 + 0.16 * e[2]), 24, n=13, m=9)
        else:                                                # butiran rapuh
            for s in range(150):
                a, b, d = r.random(3)
                q = V((a - 0.5) * 4.15, (b - 0.5) * h * (1 - turun * 2), 1.50 - 0.55 * d) if s < 110 else V(2.05 * (1 if s % 2 else -1), (b - 0.5) * h, (a - 0.5) * 2.9)
                lepas = ease(46.90 + 0.35 * d, 47.60 + 0.2 * d, T) if s % 3 == 0 else 0.0
                q = q + V(0.30 * (a - 0.5), 0, 0.95) * lepas - up * (y + 0.05) * lepas**2 * 0.9
                m.ball(c + q, 0.085 + 0.045 * b, 73, 0, n=9, m=7)
        y += h
    puncak = SEL + V(geser_ + 0.9, y - turun + (5.0 * (1 - np.clip((T - 46.34) / 0.2, 0, 1) ** 2)), -0.3)
    if T > 46.34:
        pine(m, puncak - up * 0.12 - V(0, 0.07, 0) * geser_, 1.7, 1.0)
    if 46.85 < T:
        m.air.powder(SEL + V(2.3, 1.4, 1.2), (T - 46.92) / 0.95, 1.5)


def atap(m, T):
    sapu = [(49.22, 49.62), (49.86, 50.22)]
    tebal = 0.30
    tepi = 1 - ease(*sapu[0], T)
    if T > 49.66:
        tebal, tepi = 0.13 * ease(49.66, 49.84, T), 1 - ease(*sapu[1], T)
    P = mobil(m, JALAN, pi / 2, tebal if tepi > 0.03 else 0.0, 0.0, max(tepi, 0.03))
    kotak = JALAN + V(0.0, 0, -2.05)
    m.box(kotak + up * 0.50, (1.7, 1.0, 1.1), 44, 0.6)
    p = kotak + up * 1.0
    # sikat mendorong salju dari depan (+x) ke belakang
    x = 1.9
    for a, b in sapu:
        x = lerp(x, -1.55, ease(a, b, T))
        x = lerp(x, 1.9, ease(b + 0.02, b + 0.20, T)) if (a, b) == sapu[0] else x
    ujung = JALAN + V(x - 0.35, 3.30, -0.10)
    genggam = ease(50.38, 50.62, T)
    kanan_kerja = p + V(0.25 + 0.42 * x, 1.75, 0.62)
    tawar = p + V(1.02, 2.0, 0.85)
    kanan = lerp(kanan_kerja, tawar, genggam)
    kiri = lerp(p + V(-0.35 + 0.42 * x, 1.45, 0.55), p + V(-0.55, 1.42, 0.2), genggam)
    pose(m, T, driver, p, 0.05, turn=0.22 * x * (1 - genggam) + 0.10 * genggam, nod=0.12 * (1 - genggam) + 0.06 * genggam, hands=[kiri, kanan], id="driver",
         expression="blink" if 48.3 < T < 48.42 or 51.05 < T < 51.17 else "smile")
    if genggam < 0.5:
        a, b = kiri, ujung + V(0, 0.05, 0)
        m.rod(a, b, 0.035, 44, 0.8, 9)
        m.box(ujung, (0.14, 0.14, 2.0), 32, 0)
        m.box(ujung - up * 0.14, (0.10, 0.18, 1.95), 57, 0)
    else:
        m.ball(tawar + up * 0.17, (0.20, 0.17, 0.20), 24, n=19, m=13)
        for j in range(5):
            m.ball(tawar + V(0.11 * cos(1.3 * j), 0.10, 0.11 * sin(1.3 * j)), 0.085, 24, n=11, m=7)
    r = np.random.default_rng(5).random((5, 260))
    for i, (a, b) in enumerate(sapu):                       # salju jatuh ke belakang mobil
        u = T - a - 0.32 * r[0]
        hidup = (u > 0) & (u < 0.9)
        if hidup.any():
            q = JALAN + np.stack((-1.25 - 1.8 * u - 0.6 * r[1], 3.2 + 1.2 * u * r[2] - 4.6 * u * u, (r[3] - 0.5) * 2.0), 1)
            m.air.emit(q[hidup], (0.05 + 0.13 * r[4][hidup]) * (1.0 if i == 0 else 0.6), 0.9 * (1 - u[hidup] / 0.9), 0, r[1][hidup])
    m.air.snow(m.eye, T, 200, 16)


_mobil = jalur([(51.3, -60.0), (51.65, -59.9), (52.3, -56.8), (52.8, -52.2), (53.14, -48.7), (53.36, -47.0), (53.56, -46.4), (56, -46.4)])


def rem(m, T):
    x, x0 = float(_mobil(T)[0]), float(_mobil(T - 0.03)[0])
    laju = (x - x0) / 0.03
    ungkit = 0.075 * ease(53.16, 53.30, T) * (1 - ease(53.55, 53.85, T)) - 0.02 * ease(53.6, 53.8, T) * (1 - ease(53.9, 54.2, T))
    luncur = ease(53.55, 54.45, T) ** 1.6
    o = V(x, base + 0.24 + 0.012 * sin(31 * T) * min(1, laju / 5), 94)
    P = mobil(m, o, pi / 2, 1.12, luncur, 1.0, True, T, x / 0.46, 0.0 if T < 54.95 else 9 * (T - 54.95), ungkit,
              "surprised" if T > 53.30 else "blink" if 52.4 < T < 52.52 else "smile")
    m.air.powder(P(0, 1.9, 1.7), (T - 54.28) / 1.1, 2.4)
    m.air.powder(P(0.9, 1.3, 2.1), (T - 54.40) / 1.0, 1.7)
    if laju > 1:
        r = np.random.default_rng(12).random((5, 150))
        u = (r[0] + 2.2 * T) % 1
        q = V(x - 2.1, base + 0.3, 94) + np.stack((-laju * 0.42 * u, 0.9 * u * r[1], (r[2] - 0.5) * 2.6), 1)
        m.air.emit(q, 0.05 + 0.26 * u * r[3], 0.45 * (1 - u) * min(1, laju / 5), 1, r[4])


def disapu(m, T):
    boom = 55.97
    (_, _), mulut, D, _, _ = penembak(m, T, boom, yaw=0.75, turn=-0.75 * ease(56.1, 56.5, T), ekspresi="squint" if boom - 0.05 < T < boom + 0.3 else None)
    kena = L(-86, 0, 14)
    peluru(m, mulut, kena, T - boom, 0.55, 5.0)
    m.air.powder(kena + up, (T - boom - 0.52) / 1.0, 5.0)
    sungai_salju(m, T - boom - 0.45, 15, 57, 2.2, 1.35)


def permukaan(x, z):
    """Tinggi salju sesudah longsor di sekitar cerobong (salinan rumus slope.glsl tanpa derau halus)."""
    return base + 1.6 + 6.7 + 6.78 * ease(45, 68, z) + 0.35 * sin(0.75 * x + 0.4 * z) + 0.27 * sin(1.3 * z)


def menabung(m, T):
    m.uniforms.update(tm=8.6, front=longsor.front(8.6), normalBlend=0.95)
    for i in range(24):                                      # lingkar salju di cerobong, sama seperti contoh repo
        x, z = cos(i * 2.4), sin(i * 2.4)
        r = 0.716 / max(abs(x), abs(z))
        m.ball(V(9.6 + x * r, base + 15.32 + 0.079 * cos(i * 13.4), 74 + z * r), (0.328, 0.265 + 0.036 * sin(i * 1.99), 0.324), 24, n=14, m=8)
    ke_ski = ease(59.95, 60.35, T)

    def orang(spec, x, z, yaw, id, dalam=0.55, **a):
        p = V(x, permukaan(x, z) - dalam, z)
        return p, pose(m, T, spec, p, yaw, id=id, **a)

    orang(owner, 6.75, 75.9, lerp(0.1, -0.85, ke_ski), "owner", turn=lerp(0.55, -0.15, ke_ski), nod=0.05, expression="blink" if 58.9 < T < 59.02 or 61.45 < T < 61.57 else None)
    orang(waiter, 7.85, 75.0, lerp(-0.1, -0.95, ke_ski), "waiter", turn=lerp(0.2, -0.2, ke_ski))
    orang(fur, 4.45, 75.6, lerp(0.5, 0.45, ke_ski), "tamu1", turn=lerp(0.4, -0.2, ke_ski), expression="surprised" if T < 59.9 else None)
    orang(guest, 3.75, 74.2, lerp(0.5, 0.75, ke_ski), "tamu2", turn=lerp(0.2, 0.25, ke_ski))
    # pemain ski: terkubur sampai pinggang, ski mencuat
    p = V(5.35, permukaan(5.35, 77.6) - 1.25, 77.6)
    malu = ease(60.95, 61.2, T)
    pose(m, T, rider, p, 0.05, turn=0.75 * ease(60.45, 60.65, T) * (1 - ease(60.8, 61.0, T)) - 0.55 * ease(60.8, 61.0, T) * (1 - ease(61.2, 61.4, T)), nod=0.05 + 0.10 * malu,
         hands=[p + V(-0.62, 1.95, 0.35), lerp(p + V(0.62, 1.95, 0.35), p + V(0.62, 2.95 + 0.10 * sin(13 * T), 0.25), malu)], id="ski", expression="surprised" if T > 60.4 else "neutral")
    for d, a, b in ((-1, 0.35, 0.25), (1, -0.28, 0.1)):
        o = V(5.35 + 1.05 * d, permukaan(5.35 + 1.05 * d, 77.1) - 0.5, 77.1)
        R = roll(a) @ tilt(-pi / 2 + b)
        longsor.bindings(m, o + R @ V(0, 0, 0.55), R, d, False)
    for j in range(14):
        x = 5.35 + 0.62 * cos(j * 0.45)
        z = 77.6 + 0.55 * sin(j * 0.45)
        m.ball(V(x, permukaan(x, z) + 0.02, z), (0.26, 0.20, 0.24), 24, n=13, m=9)
    m.air.snow(m.eye, T, 260, 16)


def kembali(m, T):
    t = T - 61.95
    for j, (spec, w) in enumerate(BARIS):
        turis_jalan(m, t + 0.13 * j, spec, V(-37.4 + 1.75 * j, base + 0.24, 94.6 - 0.75 * (j % 2)), -pi / 2, f"pulang{j}", w, 3.9, 0.92, turn=(0.60, 0.95, 0.45, 0.80)[j % 4], wave=0.0)
    m.air.snow(m.eye, T, 160, 16)


def tali(m, T):
    boom = 65.20
    senyum = ease(66.1, 66.4, T)
    P = V(1.30, 0, 1.05)
    penembak(m, T, boom, P, 0.80, turn=0.12 * ease(65.6, 66.0, T), spec=mayor, id="mayor", nod=0.03, genggam=((-0.55, 1.36, 0.62), (-0.34, 1.72, 0.98)),
             ekspresi="squint" if boom - 0.04 < T < boom + 0.35 else "blink" if 66.45 < T < 66.57 or 67.75 < T < 67.87 else "neutral")
    # penembak lama beristirahat sambil minum
    q = MENARA + V(-1.15, 0, 0.75)
    m.box(q + V(-0.05, 0.42, -0.30), (0.95, 0.84, 0.80), 44, 0.5)
    minum = ease(66.55, 66.9, T) * (1 - ease(67.5, 67.8, T))
    R = rot(0.55)
    gelas = q + R @ lerp(V(0.42, 1.45, 0.55), V(0.10, 2.05, 0.60), minum)
    pose(m, T, gunner, q - up * 0.42, 0.55, turn=0.30 * (1 - minum), nod=0.05 - 0.12 * minum, feet=[(q + R @ V(-0.22, 0, 0.75), 0), (q + R @ V(0.22, 0, 0.75), 0)], hands=[q + R @ V(-0.45, 0.95, 0.45), gelas], id="gunner",
         expression="blink" if minum > 0.6 else None)
    c = gelas + R @ V(-0.16, -0.10, 0.06)
    m.shape(c, [0.01, 0.114, 0.135, 0.151, 0.152, 0.135, 0.133], [0, 0, 0.023, 0.228, 0.24, 0.24, 0.208], 13, 0, R, 24)
    m.ball(c + up * 0.212, (0.135, 0.011, 0.135), 10, 0, R, 25, 7)


ISI = dict(hook=hook, lembah=lembah, menara=menara, sungai=sungai, roti=roti, piyama=piyama, isi=isi, sunyi=sunyi, pindah=pindah, mulus=mulus, belum=belum, badai=badai, tembak=tembak, diam=diam,
           lapis=lapis, atap=atap, rem=rem, disapu=disapu, menabung=menabung, kembali=kembali, tali=tali)


def animate(m, t):
    T = ke_asli(t)
    if m.shot in ("flight", "freeze"):
        m.uniforms["tm"] = T - AWAL
        longsor.animate(m, T - AWAL)
        return
    m.uniforms.update(tm=0.0, front=longsor.front(0))
    longsor.background(m, m.air, T)
    ISI[m.shot](m, T)


scene = Scene(
    length=69.0, fps=30, audio_start=0, shots=SHOTS, world=dunia, animate=animate, cast=(rider, guest, fur, gunner, mayor, owner, waiter, baker, driver),
    signs=(longsor.scene.signs[0], "SUNYI", "TOKO ROTI"), shader=longsor.scene.shader,
    cues=sorted((float(ke_id(a)), c) for a, c in [(0.60, "crack"), (0.62, "thump"), (0.95, "pass"), (1.32, "thump"), (1.5, "rumble"), (7.2, "step"), (7.5, "step"), (8.15, "chime"),
          *[(8.70 + 0.22 * j, "step") for j in range(8)], (11.52, "crack"), (11.54, "thump"), (11.95, "ski"), (12.6, "ski"), (13.62, "thump"), (14.5, "click"),
          *[(14.75 + 0.19 * j, "step") for j in range(7)], (18.3, "click"), (19.02, "thump"), (21.6, "chime"), (23.14, "click"), *[(23.75 + 0.26 * j, "step") for j in range(5)], (24.98, "wind"), (28.8, "pass"),
          (30.0, "wind"), (31.2, "wind"), (31.94, "rumble"), (32.96, "crack"), (32.98, "thump"), (33.7, "wind"),
          *[(a + AWAL, c) for a, c in longsor.scene.cues],
          *[(t0, "thump") for t0, _, _ in LAPIS], (46.90, "crack"), (49.24, "ski"), (49.88, "ski"), (50.62, "click"), (51.9, "pass"), (53.16, "ski"), (53.7, "ski"), (54.30, "thump"), (55.0, "click"),
          (55.97, "crack"), (55.99, "thump"), (56.5, "ski"), (60.35, "chime"), *[(62.05 + 0.26 * j, "step") for j in range(6)], (65.08, "click"), (65.20, "crack"), (65.22, "thump"), (66.8, "chime")]),
)
