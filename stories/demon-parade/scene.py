"""The Demon Parade. Waktu di berkas ini selalu waktu narasi (T). Mesin repo tidak diubah.

Peta: jalan utama z -95..70 (|x| < 6,5), rumah di kiri kanan, atap kiri z < -18 dipakai kejar-kejaran, istana z -130,
alun-alun z 80..125, halaman tukang sapu x 200, bengkel topeng x 400. Iring-iringan berjalan ke +z."""

import sys
from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "umum"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import desa  # noqa: E402

desa.TEKS = "DEMON PARADE     SOUP"
from desa import papan_teks  # noqa: E402
from engine.animation import steps  # noqa: E402
from engine.camera import Shot  # noqa: E402
from engine.core import Mesh, V, ease, eye3, lerp, roll, rot, tilt, unit, up  # noqa: E402
from engine.environments import terrain  # noqa: E402
from engine.scene import Scene  # noqa: E402
import tokoh as K_  # noqa: E402
from benda import *  # noqa: E402,F403
from tokoh import S, bicara, melangkah, panci, tokoh  # noqa: E402

HALAMAN, BENGKEL = V(200.0, 0.0, 0.0), V(400.0, 0.0, 0.0)


def bidik(nama, kunci, cahaya="night", pusat=(0, 0, 0), lebar=30, sd=0.22, fast=()):
    """Kunci kamera; gerak diteruskan sedikit sebelum dan sesudah potongan supaya tidak tersentak di sambungan."""
    k = [np.r_[t, e, q, f] for t, e, q, f in kunci]
    for i, j, d in ((0, 1, -0.9), (-1, -2, 0.9)):
        laju = (k[j] - k[i]) / (k[j][0] - k[i][0])
        k.insert(0 if i == 0 else len(k), k[i] + laju * d)
    return Shot(nama, max(0, kunci[0][0]), [(float(x[0]), tuple(x[1:4]), tuple(x[4:7]), float(x[7])) for x in k], light=cahaya, shadow=(tuple(map(float, pusat)), lebar), sd=sd, fast=fast)


def denyut(a, b, T):
    """0 di luar a..b, lengkung halus di dalamnya."""
    return sin(pi * (T - a) / (b - a)) if a < T < b else 0.0


# ------------------------------------------------------------ dunia
ATAP_KIRI = [(-78.0, 6.2), (-67.6, 6.9), (-57.2, 6.3), (-46.8, 7.1), (-36.4, 6.5), (-26.0, 6.9)]      # tengah z, tinggi dinding
XA = -11.4


@lru_cache(None)
def wuwungan():
    return [(z - 5.0, z + 5.0, h + 4.37 + 0.18) for z, h in ATAP_KIRI]


def dunia(m):
    a = np.unique(np.concatenate((np.linspace(-240, 560, 90), np.linspace(-20, 20, 21))))
    z = np.linspace(-300, 260, 90)
    terrain(m, a, z, lambda x, z: 0 * x)
    for j, (zz, h) in enumerate(ATAP_KIRI):
        rumah_kota(m, V(XA, 0, zz), 0, 8.0, 8.4, h, j + 1, j, j, True)
    for j, zz in enumerate(np.arange(-12, 70, 9.4)):
        rumah_kota(m, V(-11.2, 0, zz), pi / 2, 7.6, 7.8, 6.2 + 0.9 * (j * 37 % 5) / 4, j + 3, j + 2, j + 11)
    for j, zz in enumerate(np.arange(-80, 70, 9.4)):
        rumah_kota(m, V(11.2, 0, zz), -pi / 2, 7.6, 7.8, 6.2 + 1.2 * (j * 23 % 5) / 4, j * 3 + 1, j * 2 + 1, j + 31)
    r = np.random.default_rng(5)
    for s in (-1, 1):                                                           # kota di belakang
        for j, zz in enumerate(np.arange(-90, 70, 13)):
            rumah_kota(m, V(s * (24.5 + 3 * r.random()), 0, zz + 4 * r.random()), -s * pi / 2, 8.5, 8, 9.0 + 4 * r.random(), j + 2 * (s > 0), j + s + 1, j + 50)
        for zz, h, q in ((-60, 22, 3.0), (-18, 17, 2.6), (24, 24, 3.2), (62, 18, 2.6)):
            menara(m, V(s * 38.0 + 3 * (h % 5), 0, zz + 6 * s), q, h, JUBAH_ABU, (JUBAH_UNGU, JUBAH_MERAH, JUBAH_BIRU)[h % 3])
        for zz in np.arange(-90, 71, 12):
            tiang_lampion(m, V(6.6 * s, 0, zz), s)
    for x, h, q in ((0, 40, 5.0), (-13, 29, 3.8), (13, 31, 3.8), (-25, 21, 3.2), (25, 23, 3.2)):           # istana
        menara(m, V(x, 0, -128 - abs(x) * 0.25), q, h, JUBAH_ABU, JUBAH_MERAH if x == 0 else JUBAH_UNGU)
    kotak(m, V(0, 8, -130), (54, 16, 5), PAPAN_, JUBAH_ABU, garis=0.1)
    for j in range(14):
        kotak(m, V(-26 + 4 * j, 16.9, -128), (2.0, 2.0, 2.2), PAPAN_, JUBAH_ABU, garis=0.06)
    # alun-alun dan gerbang kota
    for j, x in enumerate((-34, -25.5, -17, -8.5, 0, 8.5, 17, 25.5, 34)):
        rumah_kota(m, V(x, 0, 134 + 2 * (j % 2)), pi, 7.4, 8, 6.4 + 1.5 * (j * 7 % 4) / 3, j + 4, j + 1, j + 70)
    for s in (-1, 1):
        for j, zz in enumerate((82, 92, 102, 112, 122)):
            rumah_kota(m, V(30 * s, 0, zz), -s * pi / 2, 7.6, 8, 6.6 + (j % 3) * 0.7, j + 2 + s, j + 2, j + 90 + s)
        menara(m, V(20 * s, 0, 146), 3.6, 24, ABU, BATA)
    menara(m, V(3, 0, 158), 4.4, 34, ABU, JUBAH_BIRU)
    # halaman tukang sapu
    o = HALAMAN
    rumah_kota(m, o + V(-6.2, 0, -8.5), 0, 8, 7, 5.6, 3, 2, 5)
    rumah_kota(m, o + V(5.6, 0, -9.5), 0, 7.4, 7, 5.9, 6, 1, 8)
    for j, x in enumerate((-17, 16.5, 27)):
        rumah_kota(m, o + V(x, 0, -11), 0, 8, 7, 5.6 + j * 0.5, j, j + 2, 20 + j)
    menara(m, o + V(-1, 0, -34), 3.0, 17, ABU, BATA)
    menara(m, o + V(16, 0, -40), 3.4, 23, ABU, JUBAH_BIRU)
    for x in np.arange(-3.4, 9.6, 0.52):                                         # pagar papan di belakang
        h = 1.55 + 0.12 * sin(7 * x)
        kotak(m, o + V(x, h / 2, -3.9), (0.42, h, 0.10), 44, 0.35 + 0.25 * (sin(5 * x) > 0), garis=0.025)
    for x in (-5.4, -2.6):                                                       # tali jemuran
        m.rod(o + V(x * 1.0 - 0.6, 0, -3.0), o + V(x - 0.6, 2.9, -3.0), 0.07, 44, 0.4, 8)
    kotak(m, o + V(-1.95, 0.52, 0.10), (1.15, 0.12, 0.85), 44, 0.75)
    for x in (-0.45, 0.45):
        for z_ in (-0.3, 0.3):
            kotak(m, o + V(-1.95 + x, 0.24, 0.10 + z_), (0.10, 0.48, 0.10), 44, 0.5, garis=0.02)
    # bengkel topeng
    o = BENGKEL
    kotak(m, o + V(0, 6, -13), (44, 13, 1.0), PAPAN_, JUBAH_ABU, garis=0.05)
    for x in np.arange(-18, 19, 6.0):
        putar(m, o + V(x, 0, -11.6), [0.95, 0.95, 0.62, 0.62, 0.95, 0.95], [0, 0.5, 0.8, 8.6, 9.2, 9.8], CAT, ABU, garis=0.05, n=19)
        kotak(m, o + V(x + 3, 4.2, -12.4), (0.9, 2.6, 0.2), KACA, 1, garis=0.05)
    kotak(m, o + V(0, 10.4, -11.6), (44, 1.2, 2.4), PAPAN_, JUBAH_ABU, garis=0.05)
    kotak(m, o + V(0, 0.18, 0.9), (44, 0.36, 2.0), CAT, BESI, garis=0.04)        # ban berjalan
    for y in (0, 1, 2):
        kotak(m, o + V(0, 0.25 + 0.45 * y, -8.2 - 0.9 * y), (9 - 1.6 * y, 0.5, 5 - 1.0 * y), PAPAN_, JUBAH_MERAH, garis=0.05)


def suasana(m, T, ragam=0, B=0.0, R=0.0, pusat=(0, 0, 0), cahaya=0.0, malam=True, bln=(-0.10, 0.36, -0.93), rb=17.0):
    """ragam 0 = gelombang ungu berjari-jari R, 1 = cahaya emas yang sudah menyebar sampai R."""
    m.uniforms["glint"] = 200000.0 * ragam + 1000.0 * round(99 * min(1.0, max(0.0, B))) + min(999.0, max(0.0, R * 5))
    m.uniforms["flash"], m.uniforms["burst"] = cahaya, tuple(map(float, pusat))
    m.uniforms["tm"] = T
    if malam:
        langit(m, T)
        bulan(m, bln, rb)


@lru_cache(None)
def kisi(benih, x0, x1, z0, z1, dx=1.58, dz=1.78):
    r = np.random.default_rng(benih)
    x, z = np.meshgrid(np.arange(x0, x1 + 0.01, dx), np.arange(z0, z1, dz))
    p = np.stack((x.ravel(), 0 * x.ravel(), z.ravel()), 1)
    return p + r.uniform(-0.24, 0.24, p.shape) * V(1, 0, 1), r.uniform(-1, 1, len(p))


ORANG = 1.28                                                                  # tinggi tahanan dibanding tokoh utama


def sifat(benih, p, i):
    return np.random.default_rng(benih).random((5, len(p)))[:, i]


def massa(m, T, z0, z1, laju=1.0, t0=0.0, benih=1, buang=None, lepas=None, dongak=0, jalan=1.0, obor=0.16, x=4.75, api=1):
    """Iring-iringan ramai; mengembalikan letak orang."""
    p, r = kisi(benih, -x, x, z0, z1)
    p = p + V(0, 0, laju * (T - t0)) * (jalan > 0)
    i = np.ones(len(p), bool) if buang is None else ~buang(p[:, 0], p[:, 2])
    dekat = np.linalg.norm(p - m.eye * V(1, 0, 1), axis=1) > (2.0 if m.eye[1] < 4.0 else 0)
    i &= dekat
    lp = None if lepas is None else lepas(p[i], r[i])
    ob = barisan(m, p[i], 0.10 * r[i] + 0.05 * np.sin(1.3 * T + 9 * r[i]), T, benih, jalan, dongak, lp, obor=obor, s=ORANG, acak=sifat(benih, p, i))
    if len(ob):
        nyala(m, ob, 0.38, T, benih, warna=api)
    return p[i], r[i]


def kabut(m, T, z0, z1, n=30, benih=3, lebar=6.0, tebal=0.10):
    r = np.random.default_rng(benih).random((4, n))
    x = (r[0] * 2 - 1) * lebar + 0.8 * np.sin(0.4 * T + 9 * r[1])
    m.air.emit(np.stack((x, 0.25 + 0.4 * r[3], lerp(z0, z1, r[2])), 1), 1.5 + 1.2 * r[3], tebal, 2, r[1])


def lampion_terbang(m, T, z0, z1, n=26, benih=4, y0=7.0, y1=20.0, lebar=11.0):
    r = np.random.default_rng(benih).random((5, n))
    for j in range(n):
        c = V((r[0, j] * 2 - 1) * lebar + 0.6 * sin(0.5 * T + 9 * r[3, j]), lerp(y0, y1, r[1, j]) + 1.3 * sin(0.27 * T * (0.6 + r[4, j]) + 9 * r[2, j]), lerp(z0, z1, r[2, j]))
        if np.linalg.norm(c - m.eye) > 5:
            lampion(m, c, 0.26 + 0.16 * r[4, j], 0, False)


def jejak(T, z0, v, s, langkah=0.62, t0=0.0, x=0.0):
    """Raja Iblis berjalan ke +z; mengembalikan letak, kaki dasar, dan fase langkah."""
    L = langkah * s
    f = v * (T - t0) / L
    o = V(x, 0, z0 + v * (T - t0))
    kaki = steps(f, lambda j, d: V(x + 0.27 * d * s, 0, z0 + (j + 0.5) * L))
    return o, [((k[0] - o) * V(1, 1.6, 1)) / s for k in kaki], f


def ayun(f, tinggi=0.75):
    a = sin(pi * f)
    return [V(-0.92, tinggi, 0.18 + 0.30 * a), V(0.92, tinggi, 0.18 - 0.30 * a)]


def bekas(m, T, z0, v, s, t0=0.0, langkah=0.62, x=0.0, r=1.0):
    """Retakan lava di tiap injakan."""
    L = langkah * s
    f = v * (T - t0) / L
    for j in range(int(np.floor(f)) - 3, int(np.floor(f)) + 1):
        d = -1 if j % 2 == 0 else 1
        umur = (f - j - 0.02) * L / v
        if umur > 0:
            retak(m, V(x + 0.27 * d * s, 0.04, z0 + (j + 0.5) * L), r * 0.36 * s * min(1.0, 0.5 + 3 * umur), max(0.0, 1.0 - umur / 3.4), j)


# ------------------------------------------------------------ adegan
PR = V(5.45, 0, 51.2)


def hook(m, T):
    s = 7.0
    o, kaki, f = jejak(T, 9.0, 1.7, s)
    dekat = ease(3.3, 4.2, T)                                                  # cahaya obor menyinari wajah saat kamera mendekat
    suasana(m, T, pusat=o + up * 10 if T < 3.3 else PR + V(-1.6, 3.4, 3.2), cahaya=0.42 * (1 - ease(2.5, 3.3, T)) if T < 3.3 else 0.40 * dekat)
    massa(m, T, 13, 54, 1.0, buang=lambda x, z: (z < o[2] + 4.5) | ((x > 2.4) & (z - T > 43.0)))
    kabut(m, T, 14, 50)
    lampion_terbang(m, T, -30, 34)
    bekas(m, T, 9.0, 1.7, s)
    k = raja(m, T, o, 0.0, s, ayun(f, 0.80), kaki, noleh=0.18 * sin(0.8 * T), dongak=-0.12, buka=0.35 + 0.25 * sin(1.7 * T), pedang=0.0)
    api_raja(m, T, k)
    # tukang sapu menunggu di tepi jalan lalu memakai panci
    if T > 1.6:
        angkat, pakai = ease(4.55, 4.98, T), ease(5.02, 5.32, T)
        c = PR
        A = rot(-0.22)
        kepala = c + V(0, 2.91, 0.08)
        g = lerp(c + A @ V(0.30, 1.30, 0.62), kepala + V(0.0, 0.80, 0.02), angkat) - V(0, 0.80 * pakai, 0)
        t = 0.02 * sin(40 * T) * denyut(5.3, 5.7, T)
        td = [tuple((g + A @ V(0.62 * d, 0.02, 0.10) - c) @ A) for d in (-1, 1)]
        k_, H = tokoh(m, T, "penyapu", c, -0.22, td, turn=-0.35 * (1 - ease(3.6, 4.4, T)), nod=-0.05, id="p1", rasa=dict(alis=0.7, sedih=0.5 * (1 - angkat), marah=0.7 * angkat, mata=1.15, senyum=-0.3, lirik=(-0.7 * (1 - ease(4.0, 4.4, T)), 0.3)))
        panci(m, g if pakai < 1 else k_ + V(t, 0, 0), lerp(eye3, H, pakai) if pakai > 0 else A)
        sapu_(m, c + V(0.95, 2.1, 0.0), c + V(1.02, 0.65, 0.15))


BARIS_ALAT = (16.0, 24.0, 32.0)


def raja_(m, T):
    """Dari wajah Raja Iblis turun menyusuri terompet, genderang, dan api."""
    s = 7.0
    o, kaki, f = jejak(T, 0.0, 1.0, s, t0=6.0)
    suasana(m, T, pusat=o + up * 11, cahaya=0.45)
    tertawa = ease(6.3, 6.8, T)
    k = raja(m, T, o, 0.0, s, [V(-0.95, 0.70, 0.35), V(0.95, 0.70 + 0.55 * denyut(6.9, 8.6, T), 0.45)], kaki, noleh=0.35 * (1 - ease(6.2, 7.0, T)) - 0.05, dongak=-0.08 + 0.05 * sin(9 * T) * tertawa, buka=0.35 + 0.45 * abs(sin(7 * T)) * tertawa * (1 - ease(8.4, 8.9, T)), lirik=(0.2, -0.5))
    api_raja(m, T, k)
    z = [q + 0.6 * (T - 6.0) for q in BARIS_ALAT]
    massa(m, T, 6, 46, 0.6, 6.0, 2, buang=lambda x, zz: (zz < o[2] + 4) | ((zz > z[0] - 1.6) & (zz < z[0] + 4.6)) | ((zz > z[1] - 2.0) & (zz < z[1] + 6.6)) | ((zz > z[2] - 1.6) & (zz < z[2] + 9.0) & (np.abs(x + 1.9) < 3.3)) | ((x > 0.9) & (zz > z[0])))
    kabut(m, T, 8, 40)
    bekas(m, T, 0.0, 1.0, s, 6.0)
    lampion_terbang(m, T, -40, 20)
    tiup = denyut(8.95, 9.75, T)
    for j, x in enumerate((-3.1, -0.4)):                                        # terompet tanduk raksasa
        c = V(x, 0, z[0])
        a = Mesh()
        pawai(a, (0, 4)[j], 2.2 * T, True, 0.10, gelisah=1.0)
        tempel(m, a, c, rot(0.15), ORANG)
        p = [c + ORANG * V(0.05 + 0.10 * q, 1.40 + 1.35 * q * q + 0.06 * tiup * sin(60 * T) * q, 0.42 + 1.75 * q) for q in np.linspace(0, 1, 9)]
        for i, (u, w) in enumerate(zip(p, p[1:])):
            putar(m, u, [0.07 + 0.033 * i, 0.07 + 0.033 * (i + 1)], [0, np.linalg.norm(w - u) + 0.01], CAT, KERTAS if i % 3 else EMAS, align(w - u), garis=0.02, n=13)
        A = align(p[-1] - p[-2])
        putar(m, p[-1], [0.33, 0.50, 0.70, 0.62], [0, 0.18, 0.40, 0.37], CAT, EMAS, A, garis=0.025, n=23)
        if tiup > 0.02:
            for i in range(3):
                u = ((T - 8.95) * 1.7 + i / 3) % 1
                lingkaran = p[-1] + A[:, 1] * (0.4 + 2.2 * u)
                gelang(m, lingkaran, A, 0.45 + 0.9 * u, 0.055 * (1 - u) * tiup + 0.004, PIJAR, 1)
    c = V(-1.7, 0, z[1])                                                       # genderang
    pukul = [denyut(t - 0.10, t + 0.10, T) for t in (9.72, 9.95, 10.18, 10.41)]
    getar = 0.05 * max(denyut(t, t + 0.18, T) for t in (9.84, 10.07, 10.30, 10.53))
    B = roll(0.0) @ tilt(pi / 2 - 0.12)
    putar(m, c + V(0, 1.72, -0.1), [0.02, 1.02, 1.12, 1.20, 1.12, 1.02 + getar, 0.02], [-0.62, -0.62, -0.45, 0.0, 0.45, 0.62, 0.62 + getar], CAT, JUBAH_MERAH, B, garis=0.05, n=33)
    putar(m, c + V(0, 1.72, -0.1), [0.02, 0.98], [0.66 + getar, 0.64], CAT, TULANG, B, garis=0, n=33)
    lingk = c + V(0, 1.72, -0.1) + B @ V(0, 0.70 + getar, 0)
    m.add((np.stack((0.98 * np.sin(np.linspace(0, 2 * pi, 33)) * np.array([[0.93], [1.06]]), np.zeros((2, 33)), 0.98 * np.cos(np.linspace(0, 2 * pi, 33)) * np.array([[0.93], [1.06]])), 2)) @ B.T + lingk, CAT, EMAS)
    for x in (-1.0, 1.0):
        m.rod(c + V(x, 0.2, -0.1), c + V(x, 1.6, -0.1), 0.09, 44, 0.4, 8)
    topeng(m, lingk + V(0, 0, 0.03), eye3, 0, 1, True, 0.62)
    a = Mesh()
    pawai(a, 3, 0.0, True, 0.0)
    tempel(m, a, c + V(2.15, 0, 0.5), rot(-1.0), ORANG)
    for d in (-1, 1):
        u = pukul[0 if d < 0 else 1] + pukul[2 if d < 0 else 3]
        h = c + V(1.62, 1.75 + 0.35 * d, 1.1)
        e = lerp(h + V(-0.2, 0.85, 0.35), lingk + V(0.25 * d + 0.35, 0.25 * d, 0.10), u)
        m.rod(h, e, 0.05, 44, 0.8, 8)
        bola(m, e, 0.17, CAT, garis=0.025, v=MERAH, n=13, b=9)
    besar = 0.45 + 1.35 * ease(10.38, 10.62, T) * (1 - 0.30 * ease(10.7, 11.2, T))    # api
    for j, x in enumerate((-4.2, -1.9, 0.4)):
        c = V(x, 0, z[2] + 0.3 * (j % 2))
        putar(m, c, [0.30, 0.12, 0.12, 0.62, 0.70, 0.62, 0.02], [0, 0.15, 1.0, 1.35, 1.62, 1.60, 1.45], CAT, BESI, garis=0.035, n=23)
        nyala(m, c + V(0, 1.45, 0) + np.array([[0, 0, 0], [0.32, 0, 0.1], [-0.32, 0, 0.05], [0.05, 0, -0.25], [0.18, 0.5, 0.2], [-0.2, 0.6, 0.15], [0, 1.1, 0]]) * V(1, besar, 1), besar * np.array([1.0, 0.62, 0.66, 0.8, 0.5, 0.45, 0.6]), T, 20 + j, warna=1)
    u = np.random.default_rng(12).random((5, 70))
    w = (0.7 * T * (0.6 + u[3]) + u[4]) % 1
    bara(m, np.stack((-5.5 + 7.5 * u[0], 1.5 + (2 + 4 * besar) * w, z[2] - 1 + 2 * u[1]), 1), 0.055 * np.sin(pi * w) * min(1.0, besar), 1)


def gelang(m, c, A, R, r, k, v=0, n=33):
    """Cincin tipis, sumbu = kolom kedua A."""
    a, b = np.meshgrid(np.linspace(0, 2 * pi, n), np.linspace(0, 2 * pi, 7))
    q = np.stack(((R + r * np.cos(b)) * np.sin(a), r * np.sin(b), (R + r * np.cos(b)) * np.cos(a)), 2)
    m.add(q @ A.T + c, k, v)


XT = 5.75


def tunduk(m, T):
    """Warga berjajar menunduk; satu orang mendongak lalu lenyap."""
    s = 7.0
    o, kaki, f = jejak(T, -26.0, 2.1, s, t0=11.0, x=-0.6)
    suasana(m, T, pusat=(3.4, 3.6, 0.6), cahaya=0.34)
    k = raja(m, T, o, 0.0, s, ayun(f), kaki, dongak=-0.35, noleh=-0.5, buka=0.4)
    api_raja(m, T, k)
    bekas(m, T, -26.0, 2.1, s, 11.0, x=-0.6)
    massa(m, T, -9.5, 9, 1.0, 11.0, 4, buang=lambda x, z: (x > 2.6) | (z < o[2] + 4.5) | (z > 1.2))
    kabut(m, T, -20, 2, 20)
    lihat, hilang = ease(11.45, 11.72, T), ease(12.28, 12.80, T)
    for j, (n, z) in enumerate((("roti", 0.35), ("petani", -1.35), ("ibu", -3.05), ("pandai", -4.75), ("gadis", -6.4), ("nenek", -8.0))):
        c = V(XT - 0.12 * (j % 2), 0, z)
        yaw = -pi / 2 + 0.72
        if n == "petani":
            if hilang < 0.97:
                naik = 5.2 * hilang**2
                puntir = 5.0 * hilang**2
                gentar = 0.05 * sin(37 * T) * ease(12.2, 12.35, T)
                tokoh(m, T, n, c + V(0, naik, 0), yaw + puntir, bank=0.6 * gentar, tangan= [(-0.42 - 0.3 * hilang, 1.2 + 1.2 * hilang, 0.35), (0.42 + 0.3 * hilang, 1.2 + 1.2 * hilang, 0.35)], nod=0.42 - 0.85 * lihat, turn=-0.05, skala=1 - 0.75 * hilang, id="pt",
                      feet=[(c + V(0, naik, 0) + rot(yaw + puntir) @ V(0.17 * d, 0, 0), None if hilang > 0 else 0) for d in (-1, 1)], rasa=dict(mata=0.55 + 0.75 * lihat, alis=0.9 * lihat, buka=0.5 * ease(12.1, 12.3, T), senyum=-0.2, sedih=0.4, lirik=(0, 0.4 * lihat - 0.5 * (1 - lihat))))
            for i in range(9):                                                 # asap sihir menggulung ke atas
                u = (T - 12.12 - 0.035 * i) / 1.05
                if 0 < u < 1:
                    a = 0.7 * i + 9 * T
                    asap(m, c + V((0.75 - 0.35 * u) * cos(a), 0.3 + 0.28 * i + 3.4 * u * u, (0.75 - 0.35 * u) * sin(a)), 0.34 + 0.42 * u, 0.10 + 0.90 * u**1.5, 0, i, 2 * T)
            if 12.05 < T < 13.1:
                lingkaran_sihir(m, c + V(0, 0.05, 0), 1.25, T, ease(12.05, 12.3, T) * (1 - ease(12.75, 13.1, T)), 1)
            if T > 12.76:                                                      # topinya tertinggal
                t = min(1.0, (T - 12.76) / 0.70)
                q = c + V(-0.15 + 0.25 * sin(5 * t), 3.0 * (1 - t * t) - 0.08, 0.35 * t)
                topi_jatuh(m, q, rot(2 * t) @ tilt(0.7 * sin(9 * t) * (1 - t)))
        else:
            kecut = ease(12.45, 12.75, T)
            tokoh(m, T, n, c, yaw, [(-0.16, 1.22, 0.42), (0.16, 1.22, 0.42)], nod=0.36 + 0.14 * kecut + 0.03 * sin(2 * T + j), lean=0.10 + 0.05 * kecut, turn=0.06 * sin(1.1 * T + j), id=f"tn{j}", rasa=dict(mata=0.62, sedih=0.8, senyum=-0.6, lirik=(0.0 if j != 2 else -0.5 * kecut, -0.9)))
    for j, (x, z, b) in enumerate(((4.55, -0.55, KHEKI), (4.7, -5.6, ARANG))):   # anjing dan kucing ikut menunduk
        anjing(m, V(x, 0, z), -pi / 2 + 0.9, b, T, 0.95 if j == 0 else 0.72)


def topi_jatuh(m, c, R):
    putar(m, c, [0.01, 0.86, 0.90, 0.60, 0.50, 0.48, 0.34, 0.01], [0.10, 0.03, 0.06, 0.155, 0.185, 0.36, 0.50, 0.52], CAT, KUNING, R)
    putar(m, c, [0.505, 0.515, 0.50], [0.185, 0.23, 0.28], CAT, MERAH, R, garis=0)


def anjing(m, o, yaw, warna, T, s=1.0):
    R = rot(yaw)
    P = lambda x, y, z: o + s * (R @ V(x, y, z))
    bola(m, P(0, 0.42, -0.12), s * V(0.19, 0.23, 0.33), CAT, R @ tilt(-0.5), 0.022, warna, 17, 11)
    for x in (-1, 1):
        m.rod(P(0.10 * x, 0.42, 0.12), P(0.11 * x, 0.05, 0.16), 0.055 * s, CAT, warna, 9)
        bola(m, P(0.17 * x, 0.12, -0.28), s * V(0.09, 0.11, 0.16), CAT, R, 0.018, warna, 11, 8)
    H = R @ tilt(0.75)
    k = P(0, 0.72, 0.20)
    bola(m, k, s * V(0.18, 0.17, 0.18), CAT, H, 0.022, warna, 17, 11)
    bola(m, k + s * (H @ V(0, -0.05, 0.18)), s * V(0.09, 0.08, 0.13), CAT, H, 0.018, KERTAS, 13, 9)
    bola(m, k + s * (H @ V(0, -0.01, 0.31)), s * V(0.04, 0.03, 0.03), HITAM, H, 0, 0, 9, 6)
    for x in (-1, 1):
        bola(m, k + s * (H @ V(0.17 * x, 0.02, -0.02)), s * V(0.045, 0.14, 0.09), CAT, H @ roll(0.3 * x), 0.018, BULU_TUA if warna != ARANG else ARANG, 11, 8)
        bola(m, k + s * (H @ V(0.075 * x, 0.045, 0.145)), s * V(0.035, 0.02, 0.02), HITAM, H, 0, 0, 9, 6)
    e = [P(0, 0.30, -0.42), P(0.05 * sin(2 * T), 0.10, -0.62), P(0.12, 0.06, -0.80)]
    for a, b in zip(e, e[1:]):
        m.rod(a, b, 0.045 * s, CAT, warna, 8)


def adik_(m, T):
    """Adik ditarik asap sihir dari genggaman kakaknya."""
    s = 7.0
    suasana(m, T, pusat=(3.4, 3.4, 15.5), cahaya=0.36)
    massa(m, T, -12, 14, 1.0, 15.0, 5, buang=lambda x, z: (x > 2.2) | (z > 9.0))
    kabut(m, T, -10, 9, 20)
    c = V(5.45, 0, 12.0)
    tarik = ease(16.15, 17.35, T)
    lepas_ = ease(16.42, 16.60, T)
    o = c + V(-1.25, 0, 0.45) + V(-1.5 * tarik**1.5, 3.9 * tarik**1.6, -2.2 * tarik**1.5)
    # tangan berpegangan
    genggam = lerp(c + V(-0.70, 1.02, 0.42), o + V(0.5, 1.55, 0.1), 0.35 * (1 - lepas_) * tarik)
    a = o + V(0.42, 1.42 + 0.2 * lepas_, 0.10)
    tk = lerp(genggam, a, 0.15 * (1 - lepas_))
    raih = lerp(genggam, V(4.35, 1.95 + 0.9 * tarik, 12.35 - 0.4 * tarik), lepas_)
    A = rot(-0.35)
    tokoh(m, T, "penyapu", c, -0.35, [tuple((raih - c) @ A), tuple(lerp(V(0.5, 1.35, 0.2), V(0.30, 1.75, 0.65), lepas_))], turn=-0.25 - 0.35 * lepas_, nod=0.18 - 0.40 * tarik, lean=0.10 * lepas_, bank=0.10 * lepas_, id="p2",
          rasa=dict(mata=0.9 + 0.5 * lepas_, sedih=0.9, alis=0.7 * lepas_, buka=0.65 * lepas_, senyum=-0.5, lirik=(-0.6, 0.6 * tarik)))
    if tarik < 0.98:
        R = 0.25 + 1.3 * tarik
        tokoh(m, T, "adik", o, R, dunia_tangan=[o + rot(R) @ V(-0.50, 1.0 + 0.45 * tarik, 0.2), genggam if lepas_ < 0.5 else o + V(0.58, 1.55, 0.35)], skala=0.68, turn=0.5 * tarik, nod=-0.1, id="ad",
              feet=[(o + rot(R) @ V(0.17 * d, -0.25 * min(1, 5 * tarik) + 0.1 * sin(17 * T + 2 * d) * min(1, 4 * tarik), -0.15 * tarik), 0 if T < 16.1 else None) for d in (-1, 1)], rasa=dict(mata=1.0 + 0.4 * tarik, sedih=0.8, buka=0.7 * ease(16.2, 16.4, T), alis=0.6, senyum=-0.2, lirik=(0.6, -0.2)))
    for i in range(16):
        u = (T - 16.0 - 0.065 * i) / 1.0
        if 0 < u < 1.0:
            b = 0.9 * i + 7 * T
            q = o + V((0.75 - 0.2 * u) * cos(b), 0.15 + 0.11 * i, (0.75 - 0.2 * u) * sin(b))
            if np.linalg.norm(q - m.eye) > 2.2:
                asap(m, q, 0.24 + 0.26 * u, 0.15 + 0.85 * u, 0, i, 2 * T)
    for i in range(12):                                                        # ekor asap menuju barisan
        u = ease(16.0, 16.8, T) * (i + 1) / 12
        q = lerp(o + V(0, 0.9, 0), V(-1.5, 7.5, -2.0), i / 11) + V(0.4 * sin(5 * T + i), 0.3 * cos(4 * T + 1.7 * i), 0)
        if T > 16.0:
            asap(m, q, 0.32 + 0.05 * i, 1 - 0.75 * ease(16.0 + 0.03 * i, 16.4 + 0.03 * i, T) * (1 - ease(17.3, 17.8, T)), 0, 30 + i, T)
    if T > 16.0:
        lingkaran_sihir(m, V(o[0], 0.05, o[2]), 1.0, T, ease(16.0, 16.25, T), 1)


TK = HALAMAN + V(-0.55, 0, 0.55)


def kuas(m, a, b):
    m.rod(a, b, 0.032, 44, 0.8, 8)
    m.rod(lerp(a, b, 0.82), b, 0.045, CAT, PERAK, 8)
    d = unit(b - a)
    putar(m, b, [0.045, 0.060, 0.045, 0.005], [0, 0.05, 0.13, 0.20], CAT, KERTAS, align(d), garis=0.012, n=11)


def jemuran(m, T):
    o = HALAMAN
    a, b = o + V(-6.0, 2.8, -3.0), o + V(-3.2, 2.8, -3.0)
    m.rod(a, b, 0.025, CAT, KERTAS, 6)
    for j, (x, v) in enumerate(((-5.4, MERAH), (-4.6, KERTAS), (-3.8, JINGGA))):
        t = np.linspace(0, 1, 6)[:, None]
        s = np.linspace(-0.30, 0.30, 4)[None]
        q = np.stack(np.broadcast_arrays(x + s, 2.78 - 1.0 * t, -3.0 + 0.18 * np.sin(2.4 * T + j - 3 * t) * t), 2) + o
        N = np.broadcast_to(V(0, 0, 1), q.shape)
        m.add(q[::-1], CAT, v, N)
        m.add(q, CAT, v, -N)


def panci_(m, T):
    suasana(m, T, malam=False)
    jemuran(m, T)
    c = TK
    A = rot(0.10)
    angkat, pakai = ease(17.85, 18.35, T), ease(18.45, 18.92, T)
    kepala = c + V(0, 2.91, 0.08)
    g = lerp(c + A @ V(-0.55, 1.35, 0.62), kepala + V(0, 0.95, 0.02), angkat) - V(0, 0.95 * pakai, 0)
    u = float(np.interp(T, [19.35, 20.95], [0.0, 1.0]))
    cat = ease(19.15, 19.42, T)
    # ujung kuas mengikuti gambar yang sedang dicat
    kx = float(np.interp(u, [0, 0.16, 0.18, 0.32, 0.34, 0.44, 0.46, 0.54, 0.56, 0.98, 1.0], [-0.30, -0.12, 0.12, 0.32, -0.44, -0.08, 0.44, 0.08, -0.40, 0.41, 0.5]))
    ky = float(np.interp(u, [0, 0.16, 0.18, 0.32, 0.34, 0.44, 0.46, 0.54, 0.56, 0.98, 1.0], [0.10, 0.02, 0.10, 0.02, 0.36, 0.18, 0.33, 0.18, -0.10, -0.10, -0.1])) + 0.05 * sin(60 * u) * (u > 0.55)
    gel = 0.03 * sin(33 * T) * denyut(18.92, 19.25, T)
    t = [g + A @ V(-0.66, 0.0, 0.12), g + A @ V(0.66, 0.0, 0.12)]
    diam = c + A @ V(-0.50, 1.36, 0.28)
    lukis = kepala + A @ V(kx * 1.02 + 0.24, ky - 0.25, 1.02)
    selesai = ease(21.0, 21.2, T)
    t[0] = lerp(t[0], diam, ease(18.95, 19.2, T))
    t[1] = lerp(t[1], lukis, cat)
    k, H = tokoh(m, T, "penyapu", c, 0.10, dunia_tangan=t, nod=0.03 + gel, turn=0.10 * sin(1.5 * T) * (1 - cat), id="p3", rasa=dict(marah=0.75, alis=0.1, senyum=-0.35, mata=0.95, lirik=(0, 0.5 * angkat)))
    panci(m, g if pakai < 1 else k, lerp(A, H, pakai), gambar=u, sendok=1.0)
    if cat > 0.92:
        ujung = kepala + A @ V((0.655 + 0.12 * (1 - cat)) * sin(kx / 0.63), ky, (0.655 + 0.12 * (1 - cat)) * cos(kx / 0.63))
        a = t[1] + unit(t[1] - ujung) * 0.16
        kuas(m, a, ujung - 0.18 * unit(ujung - a))
    o = HALAMAN + V(-1.95, 0.58, 0.10)
    for x, v in ((-0.28, KERTAS), (0.05, MERAH)):
        putar(m, o + V(x, 0, 0.1), [0.02, 0.13, 0.14, 0.12, 0.02], [0, 0, 0.24, 0.24, 0.20], CAT, PERAK, garis=0.018, n=15)
        putar(m, o + V(x, 0, 0.1), [0.02, 0.125], [0.225, 0.22], CAT, v, garis=0, n=15)
    sapu_(m, HALAMAN + V(1.55, 2.25, -0.55), HALAMAN + V(1.35, 0.66, -0.35))


def tetangga(m, T):
    suasana(m, T, malam=False)
    c = TK
    n = HALAMAN + V(1.35, 0, 0.35)
    b = bicara(T) if 22.7 < T < 24.35 else 0.0
    malu = ease(24.0, 24.35, T)
    k, H = tokoh(m, T, "penyapu", c, 0.75, [(-0.62, 1.28, 0.25), (0.62, 1.28, 0.25)] if malu < 0.5 else [(-0.52, 1.20, 0.3), (0.52, 1.20, 0.3)], turn=0.25, nod=0.28 * malu, id="p4", rasa=dict(marah=0.4))
    panci(m, k, H)
    A = rot(-0.62)
    mangkuk = n + A @ V(0.02, 1.42, 0.62)
    tokoh(m, T, "nenek", n, -0.62, dunia_tangan=[mangkuk + A @ V(-0.24, -0.06, 0), mangkuk + A @ V(0.24, -0.06, 0)], turn=-0.10 + 0.07 * sin(2.2 * T) * (b > 0.05), nod=-0.10 + 0.10 * b, id="nn", rasa=dict(buka=b, mata=0.62 + 0.25 * ease(21.5, 21.75, T) * (1 - ease(22.3, 22.6, T)), alis=0.10 + 0.5 * denyut(21.4, 22.5, T), senyum=-0.35, lirik=(-0.35, 0.1)))
    putar(m, mangkuk, [0.10, 0.12, 0.27, 0.32, 0.31, 0.28, 0.02], [-0.12, -0.10, -0.02, 0.12, 0.13, 0.09, 0.08], CAT, 1, A, garis=0.022, n=23)
    putar(m, mangkuk, [0.02, 0.285], [0.105, 0.10], CAT, JINGGA, A, garis=0, n=23)
    for j in range(3):
        u = (0.5 * T + j / 3) % 1
        m.air.emit(mangkuk + V(0.08 * sin(5 * u + j), 0.2 + 0.7 * u, 0), 0.10 + 0.16 * u, 0.30 * (1 - u), 2, j / 3)
    for j in range(2):
        bola(m, mangkuk + A @ V(-0.10 + 0.18 * j, 0.115, 0.05), V(0.06, 0.03, 0.06), CAT, garis=0, v=EK if j else MERAH, n=9, b=6)
    kucing = HALAMAN + V(3.35, 0, 0.75)
    anjing(m, kucing, -0.5, KERTAS, T, 0.9)
    jemuran(m, T)


# ------------------------------------------------------------ ksatria emas
@lru_cache(None)
def pasukan():
    r = np.random.default_rng(9)
    x, z = np.meshgrid(np.arange(-13.6, 13.7, 2.45), np.arange(0, 31, 4.2))
    p = np.stack((x.ravel() + 1.2 * ((np.round(z / 4.2) % 2).ravel() - 0.5), 0 * x.ravel(), z.ravel()), 1) + r.uniform(-0.3, 0.3, (x.size, 3)) * V(1, 0, 1)
    return p, r.random((4, len(p)))


def ksatria_(m, T):
    suasana(m, T, malam=False)
    p, r = pasukan()
    q = p + V(0, 0, 103.5)
    w = (r[1] * 3).astype(int)
    for j in range(3):
        cetak_ksatria(0, 0.0, j).taruh(m, q[w == j], pi + 0.10 * (r[2][w == j] - 0.5), 1.0)
    angkat = ease(26.4, 26.8, T)
    for j, (x, z, bd, f) in enumerate(((0.0, 97.5, KERTAS, 0.0), (-3.1, 99.0, BULU_COKELAT, 0.4), (3.1, 99.0, KREM, 0.8))):
        yaw = pi + 0.12 * (x > 0) - 0.12 * (x < 0)
        P, R = kuda(m, V(x, 0, z), yaw, 1.0, 0.0, 0.0, True, bd, dongak=0.35 * denyut(25.2 + f, 26.4 + f, T) + 0.05 * sin(2 * T + j))
        pinggul = P(0, 1.86, -0.08)
        t = V(0.46, 0.34 + 0.55 * angkat * (j == 0), 0.30)
        ksatria(m, pinggul, R, 1.0, True, True, [V(-0.30, 0.30, 0.45), t], tombak=1, pelindung=0.0, T=T)
    for t0, c in ((26.6, V(-0.25, 3.75, 97.1)), (26.95, V(-2.8, 3.3, 98.6)), (27.25, V(3.0, 3.4, 98.6)), (25.4, V(0.3, 2.55, 96.0))):
        kilau(m, c, 0.75 * denyut(t0, t0 + 0.5, T), m.eye, 0.5 * T)
    r = np.random.default_rng(8).random((3, 30))
    for j in range(30):                                                         # panji jauh berkibar pelan
        break


TH = 30.97                                                                    # hentakan Raja Iblis
ZR = 24.0


def serbu(m, T):
    """Serbuan dari belakang pasukan; hentakan sihir melempar semuanya."""
    s = 7.0
    R = 46.0 * max(0.0, T - TH) ** 0.85
    B = float(np.interp(T, [TH - 0.02, TH, TH + 0.5, TH + 1.3], [0, 1.0, 0.8, 0.0]))
    o = V(0, 0, ZR)
    suasana(m, T, 0, B, R, o, cahaya=0.40 + 0.5 * denyut(TH, TH + 0.9, T))
    angkat = ease(29.9, 30.55, T) * (1 - S(30.86, TH, T))
    k = raja(m, T, o, 0.0, s, [V(-1.0, 0.75 + 0.7 * angkat, 0.3), V(1.0, 0.75 + 0.7 * angkat, 0.3)], [V(-0.29, 0, 0.02), V(0.29, 0.62 * angkat, 0.05 + 0.22 * angkat)], dongak=-0.05 - 0.10 * ease(TH, TH + 0.4, T), buka=0.4 + 0.5 * denyut(30.6, 31.8, T), bob=0.04 * angkat - 0.05 * denyut(TH, TH + 0.35, T))
    api_raja(m, T, k, 1.0 + 0.5 * denyut(30.4, 31.6, T))
    massa(m, T, -40, 17, 0.0, 28.0, 6, jalan=0.0)
    kabut(m, T, 20, 60, 24)
    lingkaran_sihir(m, V(0, 0.06, ZR), 15.0, T, ease(29.75, 30.75, T) * (1 - ease(32.4, 33.2, T)), 1)
    lingkaran_sihir(m, V(0, 10.0, ZR - 4.5), 12.5 * ease(29.6, 30.7, T), T, ease(29.6, 30.6, T) * (1 - ease(32.6, 33.3, T)), 1, tilt(pi / 2), 0.9)
    lingkaran_sihir(m, V(0, 0.09, ZR), 9.0, T, ease(30.0, 30.8, T) * (1 - ease(32.2, 32.9, T)), 0, putaran=-0.9)
    if T > TH:
        gelombang(m, o, 2.0 + R, 6.4 * (1 - 0.35 * ease(TH, TH + 1.1, T)), 0.95 * ease(TH + 0.35, TH + 1.25, T), 1)
        gelombang(m, o, 0.5 + 0.72 * R, 2.4, 0.95 * ease(TH + 0.2, TH + 1.0, T), 0)
        for j in range(26):
            a = 2 * pi * j / 26
            asap(m, o + V((R + 1.0) * sin(a), 1.0 + 0.7 * sin(3 * j), (R + 1.0) * cos(a)), 1.5, 0.1 + 0.95 * ease(TH, TH + 0.9, T), 0, j, T)
        retak(m, V(0.29 * s, 0.05, ZR + 0.4), 6.5 * min(1.0, 0.3 + 4 * (T - TH)), 1.0 - 0.6 * ease(31.6, 33.2, T), 3)
        r = np.random.default_rng(3).random((5, 60))                            # batu jalan terlempar
        for j in range(60):
            t = T - TH - 0.10 * r[4, j]
            if 0 < t < 1.6:
                a = 2 * pi * r[0, j]
                h = (6 + 10 * r[1, j]) * t - 12 * t * t
                if h > -0.1:
                    kotak(m, o + V((3 + (5 + 9 * r[2, j]) * t) * sin(a), h, (3 + (5 + 9 * r[2, j]) * t) * cos(a)), 0.20 + 0.30 * r[3, j], CAT, ABU, rot(5 * t + j) @ tilt(6 * t), 0.03)
    # pasukan
    p, r = pasukan()
    maju = 0.5 * 5.0 * min(1.0, max(0, T - 28.5)) ** 2 + 10.5 * max(0.0, T - 29.0) if T > 28.5 else 0
    maju = float(np.interp(T, [28.4, 28.9, 29.4, TH + 0.6], [0, 1.4, 6.6, 6.6 + 10.6 * (TH + 0.6 - 29.4)]))
    q = p * V(0.42, 1, 1.0) + V(0, 0, 60.5 - maju)
    jarak = q[:, 2] - ZR
    kena = TH + (np.maximum(0.1, p[:, 2] * 1.0 + 60.5 - float(np.interp(TH + 0.4, [28.4, 28.9, 29.4, TH + 0.6], [0, 1.4, 6.6, 6.6 + 10.6 * (TH + 0.6 - 29.4)])) - ZR) / 46.0) ** (1 / 0.85)
    jatuh = T > kena
    i = ~jatuh
    f = np.floor(6 * (2.1 * T + r[0])) % 6
    w = (r[1] * 3).astype(int)
    for a in range(6):
        for b in range(3):
            g = i & (f == a) & (w == b)
            if g.any():
                cetak_ksatria(a, 1.0 if T > 28.75 else 0.0, b).taruh(m, q[g], np.full(g.sum(), pi), 1.0)
    for j in np.nonzero(jatuh)[0]:                                              # terlempar seperti pin boling
        t = T - kena[j]
        e = V(q[j][0], 0, p[j, 2] + 60.5 - float(np.interp(kena[j], [28.4, 28.9, 29.4, TH + 0.6], [0, 1.4, 6.6, 6.6 + 10.6 * (TH + 0.6 - 29.4)])))
        sisi = 1.0 if e[0] + 2.5 * (r[2, j] - 0.5) > 0 else -1.0
        for c, (vy, vz, akhir_x, py, dasar) in enumerate(((11.5 + 6 * r[2, j], 1.5 + 5 * r[3, j], sisi * (3.0 + 3.0 * r[0, j]), 2.0, 0.28), (6.0 + 3.5 * r[3, j], 1.0 + 4 * r[2, j], sisi * (3.4 + 2.4 * r[1, j]), 1.4, 0.50))):
            tt = (vy + np.sqrt(vy * vy + 46 * (py - dasar))) / 23
            t_ = min(t, tt)
            v = e + V((akhir_x - e[0]) * t_ / tt, max(dasar, py + vy * t_ - 11.5 * t_ * t_), vz * t_)
            if np.linalg.norm(v - m.eye) < 6.5 and abs(v[0] - m.eye[0]) < 2.2:
                continue
            Q = rot(3 * t_ + j) @ tilt((7 if c == 0 else 4.5) * t_) @ roll(2.5 * t_ * (r[2, j] - 0.5))
            if t >= tt:
                Q = rot(j * 1.0) @ tilt(pi / 2 * (1 if j % 2 else -1)) if c == 0 else rot(j) @ roll(pi / 2)
            taruh_bebas(m, cetak_jatuh(0 if c == 0 else 1 + int(w[j] == 1)), v, Q)
    # helm terakhir menggelinding dan berhenti
    if T > 31.35:
        t = min(1.0, (T - 31.35) / 1.10)
        c = V(1.9 - 1.7 * (1 - (1 - t) ** 2), 0.30 + 0.9 * abs(cos(3.5 * pi * min(1.0, t * 1.2))) * (1 - t) ** 2, 56.6 + 1.5 * (1 - (1 - t) ** 2))
        Q = rot(-0.5 + 0.7 * sin(9 * t) * (1 - t)) @ roll(-7.5 * (1 - (1 - t) ** 2)) @ tilt(0.1)
        putar(m, c, 1.05 * np.array([0.20, 0.24, 0.31, 0.33, 0.30, 0.18, 0.02]), 1.05 * np.array([-0.32, -0.31, -0.18, 0.02, 0.20, 0.32, 0.35]), ZIRAH, 0, Q, garis=0.028, n=25)
        m.box(c + Q @ V(0, 0.05, 0.33), V(0.46, 0.06, 0.06), HITAM, 0, Q)
        m.box(c + Q @ V(0, -0.10, 0.325), V(0.05, 0.25, 0.06), HITAM, 0, Q)
        for j in range(5):
            u = j / 4
            bola(m, c + Q @ V(0, 0.42 + 0.16 * sin(pi * u * 0.9), 0.10 - 0.50 * u), V(0.085, 0.16, 0.13), CAT, Q, 0.028, MERAH, 11, 8)


# ------------------------------------------------------------ barisan belakang
LAJU = 0.95
Z0 = -4.0


def iblis_adik(m, T, c, yaw, naik=0.0, padam=0.0, lepas=0.0, getar=1.0, **a):
    """Si adik di balik topeng biru; naik = topeng diangkat."""
    f = LAJU * (T - 33.0) / 0.55
    a["bank"] = a.get("bank", 0.0) + 0.016 * sin(47 * T) * getar
    a["turn"] = a.get("turn", 0.0) + 0.030 * sin(39 * T) * getar
    o = c
    feet = a.pop("feet", None)
    k, H = tokoh(m, T, "adik", o, yaw, a.pop("tangan", [(-0.17, 1.52, 0.52), (0.17, 1.52, 0.52)]), baju="jubah", skala=0.80, feet=feet, bob=a.pop("bob", 0.03 * abs(cos(pi * f))), id="iblisadik", **a)
    bola(m, k + H @ V(0, 0.02, -0.11), 0.80 * V(0.60, 0.60, 0.50), CAT, H, 0.026, JUBAH_BIRU, 25, 15) if naik < 0.02 else None
    return k, H


def langkah_kaki(T, x, z0, laju, yaw=0.0, panjang_=0.55, t0=33.0, skala=1.0):
    f = laju * (T - t0) / (panjang_ * skala)
    o = V(x, 0, z0 + laju * (T - t0))
    return o, f, [(o + (k[0] - o) * V(1, 1, 1), *k[1:]) for k in steps(f, lambda j, d: o + (V(x + 0.17 * d * skala, 0, z0 + (j + 0.5) * panjang_ * skala) - o) / skala)]


def belakang(m, T, gelap=False):
    """Kota dan jalan kosong di belakang barisan terakhir."""
    z = Z0 + LAJU * (T - 33.0)
    suasana(m, T, pusat=(-1.6, 3.6, z + 3.4), cahaya=0.36)
    kabut(m, T, z - 14, z + 5, 26, tebal=0.09)
    lampion_terbang(m, T, z - 50, z - 8, 20)
    return z


def deretan(m, T, z, tanpa=(), geser=0.0):
    """Baris-baris iblis lain di sekitar tukang sapu, digambar rinci."""
    f = LAJU * (T - 33.0) / 0.55
    for j, (x, dz, jn) in enumerate(((-3.75, 0.1, 0), (2.25, 0.15, 2), (4.05, -0.1, 4))):
        if j in tanpa:
            continue
        a = Mesh()
        pawai(a, jn, f + 0.0, True, obor=j == 2)
        tempel(m, a, V(x, 0, z + dz), rot(0.03 * sin(2 * T + j)), ORANG)
        if j == 2:
            nyala(m, V(x, 0, z + dz) + ORANG * V(0.42, 2.35, 0.34), 0.40, T, 5, warna=1)


XS, XB = 0.20, -1.65                                                          # tukang sapu, adik


def barisan_(m, T):
    z = belakang(m, T)
    deretan(m, T, z, (2,))
    masuk = float(np.interp(T, [32.9, 34.75], [0, 1]))
    masuk = float(S(0, 1, masuk))
    f = LAJU * (T - 33.0) / 0.55
    kb, Hb = iblis_adik(m, T, V(XB, 0, z), 0.0, feet=kaki_jalan(T, XB, 0.80), getar=0.7)
    topeng(m, kb + 0.80 * (Hb @ V(0, 0.0, 0.42)), Hb, 1, 1, True, 1.0)
    # menyelinap dari kanan belakang ke celah barisan
    x = lerp(4.6, XS, masuk)
    zz = z - 1.55 * (1 - masuk)
    yaw = -1.25 * denyut(33.0, 34.95, T) if T < 34.95 else 0.0
    yaw = -1.15 * (1 - float(S(34.35, 34.9, T)))
    o = V(x, 0, zz)
    jinjit = 1 - float(S(34.6, 34.95, T))
    g = 5.2 * (T - 32.9) if T < 34.85 else 5.2 * 1.55 + (T - 34.85) * LAJU / 0.55
    k, H = tokoh(m, T, "penyapu", o, yaw, [(-0.42, 1.55 + 0.1 * jinjit, 0.42), (0.42, 1.55 + 0.1 * jinjit, 0.42)] if jinjit > 0.4 else [(-0.476, 1.5, 0.10 - 0.4 * cos(pi * f)), (0.476, 1.5, 0.10 + 0.4 * cos(pi * f))], feet=kaki_jalan(T, XS, 1.0) if T > 34.95 else jalan_serong(T), lean=0.16 * jinjit, bob=0.06 * abs(sin(pi * g)), turn=0.55 * denyut(35.2, 36.3, T) * -1, id="p5" if T > 34.95 else "p5a", rasa=dict(marah=0.5))
    panci(m, k, H)


def kaki_jalan(T, x, skala=1.0, z0=None):
    """Kaki yang menjejak tanah selama barisan bergerak maju."""
    L = 0.55
    z0 = Z0 if z0 is None else z0
    f = LAJU * (T - 33.0) / L
    o = V(x, 0, z0 + LAJU * (T - 33.0))
    return steps(f, lambda j, d: o + (V(x + 0.17 * d * skala, 0, z0 + (j + 0.5) * L) - o) / skala)


def jalan_serong(T):
    """Jinjit dari samping: langkah kecil di sepanjang jalur masuk."""
    def tempat(t):
        a = float(S(0, 1, np.interp(t, [32.9, 34.75], [0, 1])))
        return V(lerp(4.6, XS, a), 0, Z0 + LAJU * (t - 33.0) - 1.55 * (1 - a))
    n = 5.2
    f = n * (T - 32.9)
    def at(j, d):
        t = 32.9 + (j + 0.5) / n
        p, q = tempat(t), tempat(t + 0.05)
        a = unit(q - p + V(1e-6, 0, 0))
        return p + 0.15 * d * V(-a[2], 0, a[0]) * -1
    return steps(f, at, lambda j: -1.15 * (1 - float(S(34.35, 34.9, 32.9 + (j + 0.5) / n))))


def gemetar(m, T):
    z = belakang(m, T)
    deretan(m, T, z)
    f = LAJU * (T - 33.0) / 0.55
    kb, Hb = iblis_adik(m, T, V(XB, 0, z), 0.0, feet=kaki_jalan(T, XB, 0.80), getar=1.0 + 0.8 * ease(38.2, 39.4, T), turn=0.25 * denyut(38.6, 40.4, T) - 0.05, nod=0.10)
    q = kb + 0.80 * (Hb @ V(0, 0.0, 0.42))
    topeng(m, q, Hb, 1, 1, True, 1.0)
    for j in range(5):                                                         # keringat takut
        u = (1.5 * T + 0.2 * j) % 1
        if T > 37.6:
            d = -1 if j % 2 else 1
            bola(m, q + Hb @ V(d * (0.50 + 0.30 * u), 0.42 + 0.35 * u - 0.7 * u * u, 0.05), 0.050 * (1 - 0.5 * u), CAT, roll(-0.6 * d), 0.012, LANGIT, 9, 7)
    toleh = ease(37.3, 37.7, T)
    k, H = tokoh(m, T, "penyapu", V(XS, 0, z), 0.0, [(-0.476, 1.5, 0.10 - 0.35 * cos(pi * f)), (0.476, 1.5, 0.10 + 0.35 * cos(pi * f))], feet=kaki_jalan(T, XS), turn=-0.72 * toleh + 0.10 * sin(1.7 * T) * (1 - toleh), nod=0.10 * toleh, bob=0.05 * abs(cos(pi * f)), id="p5", rasa=dict(marah=0.5))
    panci(m, k, H)


def topeng_(m, T):
    """Topeng diangkat, asap ungu keluar, muncul wajah adik."""
    T0 = 40.2
    z = belakang(m, T0)
    m.uniforms["tm"] = T
    deretan(m, T0, z - 2.6)
    a = V(XB + 0.15, 0, z)
    b = V(XS - 0.05, 0, z + 0.05)
    naik = ease(40.62, 41.45, T)
    kenal = ease(42.25, 42.6, T)
    buka_panci = ease(42.55, 43.0, T)
    kb, Hb = iblis_adik(m, T, a, 0.62, naik=naik, getar=1.0 - ease(41.6, 42.2, T), turn=0.12, nod=-0.16 * kenal - 0.02, tangan=[(-0.30, 1.35 + 0.25 * kenal, 0.50), (0.30 + 0.15 * kenal, 1.35 + 0.35 * kenal, 0.55)],
                       rasa=dict(mata=lerp(1.35, 1.05, kenal), alis=0.7, sedih=0.9 * (1 - 0.6 * kenal), senyum=lerp(-0.5, 1.0, kenal), buka=lerp(0.10, 0.40, kenal), lirik=(0.35, 0.45)))
    q0 = kb + 0.80 * (Hb @ V(0, 0.0, 0.42))
    q = q0 + naik * V(0.05, 0.98, 0.10)
    Q = Hb @ tilt(-0.55 * naik)
    topeng(m, q, Q, 1, 1.0 if T < 41.05 else 0.0, True, 1.0)
    A = rot(-0.80)
    tk = q + Q @ V(0.40, -0.10, 0.02)
    tk = lerp(b + A @ V(-0.40, 1.5, 0.35), tk, ease(40.2, 40.55, T))
    kiri = q + Q @ V(-0.02, -0.42, 0.10)
    dorong = lerp(b + A @ V(0.45, 1.40, 0.30), b + A @ V(0.60, 3.05, 0.35), ease(42.35, 42.6, T))
    k, H = tokoh(m, T, "penyapu", b, -0.80, dunia_tangan=[tk, dorong], turn=-0.10, nod=0.16, lean=0.05, id="p6", rasa=dict(mata=1.25, senyum=0.9, buka=0.35, sedih=0.5, alis=0.8, lirik=(-0.2, -0.4)))
    panci(m, k + H @ V(0, 0.62 * buka_panci, -0.10 * buka_panci), H @ tilt(-0.30 * buka_panci))
    for i in range(16):                                                        # sihir keluar dari topeng
        u = (T - 40.75 - 0.07 * i) / 1.35
        if 0 < u < 1:
            e = q + Q @ V(0, 0, -0.10) + V(0.45 * sin(2.4 * i + 3 * u) * (0.3 + u), 0.15 + 1.5 * u, -0.35 - 0.5 * u + 0.3 * cos(1.9 * i))
            asap(m, e, 0.13 + 0.32 * u, 0.08 + 0.92 * u, 0, i, T)
    r = np.random.default_rng(2).random((4, 26))
    u = (T - 41.0 - 0.8 * r[3]) / 1.3
    i = (u > 0) & (u < 1)
    bara(m, (kb + np.stack(((r[0] - 0.5) * 1.5, -0.3 + 1.6 * u * (0.5 + r[1]), (r[2] - 0.5) * 1.0), 1))[i], (0.030 * np.sin(pi * np.clip(u, 0, 1)))[i], 3)


def tanya(m, T):
    """Kamera meluncur di dekat kaki: semuanya sepatu manusia."""
    z = belakang(m, T)
    f = LAJU * (T - 33.0) / 0.55
    r = np.random.default_rng(6)
    for i in range(3):
        for j, x in enumerate(np.arange(-5.0, 5.1, 1.25)):
            if i == 0 and False:
                continue
            a = Mesh()
            jn = (j * 2 + i * 3) % 5
            pawai(a, jn, f + (0.0 if (i + j) % 2 else 1.0), i < 2, obor=(i == 1 and j % 3 == 0))
            c = V(x + 0.3 * (i % 2), 0, z - 1.75 * i)
            tempel(m, a, c, rot(0.0))
            sepatu(m, c, f + (0.0 if (i + j) % 2 else 1.0), (j + 2 * i) % 5) if i < 2 else None
            if i == 1 and j % 3 == 0:
                nyala(m, c + V(0.42, 2.35, 0.34), 0.34, T, j, warna=1)


def sepatu(m, c, fase, jenis):
    """Alas kaki berbeda-beda: sandal bulu kelinci, bakiak, sepatu bot, kaus kaki belang."""
    ay = sin(pi * fase)
    for d in (-1, 1):
        k = c + V(0.15 * d, 0.05 + 0.16 * max(0.0, d * cos(pi * fase)), 0.24 * d * ay)
        if jenis == 0:                                                         # sandal kelinci
            bola(m, k + V(0, 0.05, 0.08), V(0.13, 0.10, 0.20), CAT, garis=0.022, v=MERAHMUDA, n=17, b=11)
            for x in (-1, 1):
                bola(m, k + V(0.05 * x, 0.18, 0.16), V(0.028, 0.10, 0.028), CAT, roll(-0.25 * x) @ tilt(-0.5), 0.014, MERAHMUDA, 9, 7)
                bola(m, k + V(0.04 * x, 0.10, 0.26), 0.018, HITAM, garis=0, n=7, b=5)
        elif jenis == 1:                                                       # bakiak kayu
            kotak(m, k + V(0, -0.005, 0.05), (0.20, 0.09, 0.40), 44, 0.8, garis=0.02)
            m.rod(k + V(-0.10, 0.06, 0.12), k + V(0, 0.13, 0.12), 0.022, CAT, MERAH, 7)
            m.rod(k + V(0.10, 0.06, 0.12), k + V(0, 0.13, 0.12), 0.022, CAT, MERAH, 7)
        elif jenis == 2:                                                       # kaus kaki belang
            for i in range(6):
                putar(m, k + V(0, 0.10 + 0.07 * i, 0), [0.078, 0.078], [0, 0.072], CAT, MERAH if i % 2 else KERTAS, garis=0.012, n=13)
        elif jenis == 3:                                                       # sepatu bot kuning
            bola(m, k + V(0, 0.04, 0.07), V(0.115, 0.10, 0.20), CAT, garis=0.022, v=KUNING, n=17, b=11)
            putar(m, k, [0.10, 0.105, 0.115, 0.02], [0.02, 0.06, 0.34, 0.35], CAT, KUNING, garis=0.018, n=15)


# ------------------------------------------------------------ bengkel topeng
def bengkel(m, T):
    o = BENGKEL
    suasana(m, T, 0, 0, 0, o + V(0, 6, -7), 0.55, malam=False)
    k = raja(m, T, o + V(0, 1.55, -9.0), 0.0, 3.1, [V(-0.95, 0.85, 0.45), V(0.90, lerp(0.85, 1.45, ease(49.0, 49.4, T)) - 0.35 * ease(49.72, 49.82, T), lerp(0.4, 0.75, ease(49.0, 49.4, T)))], [V(-0.27, 0, 0.05), V(0.27, 0, 0.05)], dongak=-0.15, noleh=0.10 * sin(T), buka=0.2 + 0.7 * denyut(49.55, 50.3, T))
    api_raja(m, T, k)
    lingkaran_sihir(m, o + V(0, 5.0, -10.9), 5.6, T, 1.0, 1, tilt(pi / 2))
    lingkaran_sihir(m, o + V(0, 5.0, -10.8), 3.3, T, 1.0, 0, tilt(pi / 2), -0.8)
    for x in (-4.6, 4.6):
        c = o + V(x, 0, -6.2)
        putar(m, c, [0.45, 0.16, 0.16, 0.75, 0.85, 0.75, 0.02], [0, 0.2, 1.1, 1.5, 1.85, 1.82, 1.6], CAT, BESI, garis=0.04, n=23)
        nyala(m, c + V(0, 1.7, 0) + np.array([[0, 0, 0], [0.3, 0, 0.1], [-0.3, 0, 0], [0, 0, 0.25]]), 0.9 * np.array([1, 0.7, 0.7, 0.75]), T, int(9 + x), warna=1)
    nama = ("roti", "ibu", "pandai", "gadis", "petani")
    hentak = T > 49.76
    for j, n in enumerate(nama):
        x = -3.7 + 1.85 * j
        c = o + V(x, 0.36, 1.0)
        t0 = 46.95 + 0.25 * j
        pakai = ease(t0 - 0.35, t0, T)
        kepal = 0.05 * denyut(t0, t0 + 0.25, T)
        f = (T - 49.50) / 0.52
        kaki = [(c + V(0.17 * d, 0.30 * max(0.0, d * sin(pi * f)) if 49.50 < T else 0, 0.10 * max(0.0, d * sin(pi * f)) if 49.50 < T else 0), None if T > 49.5 else 0) for d in (-1, 1)]
        k_, H = tokoh(m, T, n, c, 0.0, [(-0.50, 1.38, 0.22 - 0.35 * sin(pi * f) * (T > 49.5)), (0.50, 1.38, 0.22 + 0.35 * sin(pi * f) * (T > 49.5))], baju="jubah", nod=-0.05 - 2 * kepal, turn=0.0, feet=kaki, id=f"bk{j}", rasa=dict(mata=1.3, sedih=0.8, alis=0.7, buka=0.35, senyum=-0.4, lirik=(0, 0.6)))
        jn = (0, 4, 2, 3, 1)[j]
        dari = o + V(0.5 * (j - 2), 5.0, -10.4)
        u = min(1.0, max(0.0, (T - (t0 - 1.35)) / 1.35))
        q1 = k_ + H @ V(0, 0.0, 0.50)
        q = lerp(dari, q1 + V(0, 0.55, 1.1) * (1 - pakai), float(S(0, 0.85, u))) + V(0, 2.2 * sin(pi * min(1, u * 1.1)) * (1 - pakai), 0)
        Q = rot(2 * pi * (1 - u) * 1.0) if u < 0.8 else rot(2 * pi * 0.2 * (1 - ease(0.8, 0.95, u))) @ eye3
        if u > 0:
            topeng(m, q if pakai < 1 else q1, Q if pakai < 1 else H, jn, 1.0 if T > t0 - 0.02 else 0.0, True, 0.98)
            for i in range(7):
                w = u - 0.05 * i
                if 0 < w < 0.95 and u < 1:
                    asap(m, lerp(dari, q1, float(S(0, 0.85, w))) + V(0.1 * sin(9 * i), 2.2 * sin(pi * min(1, w * 1.1)), 0), 0.26 - 0.02 * i, 0.25 + 0.1 * i, 0, i + 7 * j, T)
        if 0 < T - t0 < 0.35:
            gelang(m, q1 + V(0, 0, 0.1), tilt(pi / 2), 0.5 + 2.2 * (T - t0), 0.05 * (1 - (T - t0) / 0.35), PIJAR, 1)
    r = np.random.default_rng(77).random((4, 60))
    u = (0.3 * T * (0.5 + r[2]) + r[3]) % 1
    bara(m, o + np.stack((-9 + 18 * r[0], 0.5 + 8 * u, -9 + 9 * r[1]), 1), 0.045 * np.sin(pi * u), 1)
    for j in range(9):                                                         # topeng lain antre di udara
        a = 0.35 * T + j * 2 * pi / 9
        q = o + V(5.6 * sin(a) + (1.6 if sin(a) > 0 else -1.6), 6.4 + 1.6 * cos(2 * a), -8.8 + 1.2 * cos(a))
        topeng(m, q, rot(0.5 * sin(T + j)), j % 5, 0.0, False, 0.8)


# ------------------------------------------------------------ satu gerakan: dari satu topeng ke seluruh barisan ke Raja Iblis
def sendiri(m, T):
    s = 7.0
    o = V(0, 0, -12.0)
    suasana(m, T, pusat=o + V(0, 10, 2), cahaya=0.42)
    k = raja(m, T, o, 0.0, s, [V(-0.98, 0.62, 0.35), V(0.98, 0.62, 0.35)], noleh=0.12 * sin(0.9 * T) * (1 - ease(55.4, 56, T)), dongak=-0.10 - 0.10 * ease(56.2, 57.0, T), buka=0.25 + 0.5 * ease(56.45, 56.8, T), lirik=(0, -0.4))
    api_raja(m, T, k, 1.0 + 0.4 * ease(55.6, 56.6, T))
    pusat = V(0.0, 0, 30.0)
    p, r = massa(m, T, -5.5, 40, 0.0, 50.0, 8, jalan=0.0, buang=lambda x, z: ((np.abs(x) < 3.3) & (z > 28.6)) | (z > 30.5))
    kabut(m, T, 0, 38, 24)
    lampion_terbang(m, T, -40, 10)
    for j, (x, dz, jn) in enumerate(((0, 0, 1), (-2.05, -0.45, 3), (2.05, -0.40, 4))):
        a = Mesh()
        pawai(a, jn, 0.0, True, 0.0, tengok=(0.55 * sin(2.6 * (T - 50.4))) if j == 0 else 0.35 * sin(2 * T + 2 * j), gelisah=1.0 if j == 0 else 0.0)
        tempel(m, a, pusat + V(x + 0.012 * sin(41 * T + j), 0, dz), eye3, ORANG)
    # setiap orang menyimpan satu cahaya kecil di dada
    q = np.concatenate((p, [pusat, pusat + V(-1.75, 0, -0.35), pusat + V(1.75, 0, -0.30)]))
    d = np.linalg.norm(q - pusat, axis=1)
    nyala_ = np.clip((T - 51.75 - 0.045 * d) / 0.4, 0, 1) * (1 - ease(55.3, 56.2, T))
    e = q + ORANG * V(0, 1.06, 0.46)
    bara(m, e, 0.17 * nyala_ * (0.9 + 0.12 * np.sin(5 * T + 3 * d)), 3)


# ------------------------------------------------------------ melawan
ZL = 20.0


def lepas(m, T):
    s = 7.0
    o = V(0.8, 0, ZL - 13.5)
    suasana(m, T, pusat=(-1.2, 3.6, ZL + 3.2), cahaya=0.36)
    k = raja(m, T, o, 0.0, s, [V(-0.95, 0.70, 0.35), V(0.95, 0.70, 0.35)], dongak=-0.3, buka=0.3)
    api_raja(m, T, k)
    massa(m, T, ZL - 8, ZL + 1.0, 0.0, 57.0, 9, jalan=0.0, buang=lambda x, z: (np.abs(x) < 2.3) & (z > ZL - 1.2))
    kabut(m, T, ZL - 9, ZL + 3, 20)
    c = V(0.35, 0, ZL)
    buka_, turun = ease(58.10, 58.72, T), ease(58.80, 59.25, T)
    A = rot(-0.12)
    kep = c + V(0, 2.91, 0.08)
    g = kep + V(0, 0.95 * buka_, 0) + turun * V(0.95, -2.2, 0.35)
    t = [lerp(c + A @ V(-0.5, 1.4, 0.2), g + A @ V(-0.66, 0, 0.12), ease(57.7, 58.05, T) * (1 - turun)), lerp(c + A @ V(0.5, 1.4, 0.2), g + A @ V(0.66 if turun < 0.5 else -0.35, 0.05, 0.12), ease(57.7, 58.05, T))]
    k_, H = tokoh(m, T, "penyapu", c, -0.12, dunia_tangan=t, turn=0.05, nod=-0.06 * turun, id="p7", rasa=dict(marah=0.85, alis=0.05, senyum=-0.15, mata=0.95, lirik=(0, 0.25 * turun)))
    panci(m, g if buka_ > 0 else k_, lerp(H, A @ roll(-0.35 * turun), min(1.0, buka_ * 2)))
    a = V(-1.35, 0, ZL - 0.25)
    ka, Ha = tokoh(m, T, "adik", a, 0.20, [(-0.42, 1.30, 0.35), (0.50, 1.55, 0.40)], baju="jubah", skala=0.80, turn=0.55 * ease(58.2, 58.5, T), nod=-0.12, id="a7", rasa=dict(mata=1.35, alis=0.8, buka=0.25 * ease(58.6, 58.9, T), senyum=0.1, sedih=0.3, lirik=(0.7, 0.4)))
    topeng(m, ka + 0.8 * (Ha @ V(0, 0.62, 0.30)), Ha @ tilt(-0.95), 1, 0.0, True, 0.95)
    if 58.55 < T < 59.4:
        kilau(m, k_ + H @ V(0.30, 0.45, 0.55), 0.5 * denyut(58.75, 59.25, T), m.eye, T)


def raung(m, T):
    """Raja Iblis meraung dan mencabut pedang api dari lingkaran sihir."""
    s = 7.0
    o = V(0, 0, 0)
    teriak = ease(59.80, 60.0, T) * (1 - ease(60.75, 61.05, T))
    cabut = ease(60.80, 61.55, T)
    tebas = ease(61.80, 62.2, T)
    suasana(m, T, 0, 0.30 * denyut(59.9, 60.7, T), 40 * max(0.0, T - 59.9), pusat=o + V(0, 11, 3), cahaya=0.42 + 0.5 * teriak + 0.25 * cabut)
    gt = lerp(lerp(V(0.98, 0.62, 0.40), V(0.50, 0.42, 0.95), ease(60.5, 60.85, T)), V(0.74, 1.50, 0.62), cabut)
    D = lerp(V(0.02, -1, 0.05), V(-0.85, 0.62, 0.25), ease(61.0, 61.5, T))
    if abs(D[1]) < 0.15:
        D = D + V(0.6, 0, 0.3)
    k = raja(m, T, o, 0.0, s, [lerp(V(-0.95, 0.66, 0.35), V(-1.15, 1.35, 0.35), teriak), gt], noleh=0.0, dongak=-0.25 + 0.55 * teriak, buka=0.25 + 0.75 * teriak + 0.05 * sin(40 * T) * teriak, lean=0.05 - 0.10 * teriak, pedang=ease(60.82, 61.35, T), arah_pedang=D)
    api_raja(m, T, k, 1.0 + 0.75 * teriak + 0.3 * cabut)
    if T > 60.85:
        api_pedang(m, T, k, 1.0)
    if teriak > 0.02:                                                          # semburan api ke langit
        c = k["K"](0, -0.20, 0.42)
        u = np.linspace(0, 1, 30)
        arah = unit(k["H"] @ V(0, 0.12, 1))
        nyala(m, c + arah * (9.5 * teriak * u)[:, None], (0.6 + 3.0 * u) * teriak * (0.75 + 0.35 * np.sin(23 * u + 31 * T)), T * 1.3, 15, (0, 0.8, 0.3), 1.0, 0)
    kaki = o + V(0.50 * s, 0.07, 0.95 * s)
    lingkaran_sihir(m, kaki, 3.6, T, ease(60.35, 60.7, T) * (1 - ease(61.7, 62.2, T)), 0, putaran=1.2)
    if 60.7 < T < 62.2:
        a = np.arange(14) * 2 * pi / 14
        nyala(m, kaki + np.stack((3.2 * np.sin(a), 0 * a, 3.2 * np.cos(a)), 1), 0.9 * denyut(60.7, 62.2, T), T, 16, warna=0)
    u = np.random.default_rng(13).random((5, 120))
    w = (0.55 * T * (0.6 + u[3]) + u[4]) % 1
    bara(m, np.stack((-9 + 18 * u[0], 0.5 + 17 * w, -5 + 12 * u[1]), 1), 0.10 * np.sin(pi * w) * (0.4 + teriak), 0)
    massa(m, T, 9.5, 15, 0.0, 59.0, 9, jalan=0.0, buang=lambda x, z: (np.abs(x - 0.6) < 3.0) | (z > 14.5))
    kabut(m, T, 4, 16, 16)
    c = V(1.55, 0, 17.6)                                                       # tukang sapu kecil di depannya
    lari = ease(61.7, 62.2, T)
    mundur = 0.10 * teriak
    k_, H = tokoh(m, T, "penyapu", c, pi + 0.25, [(-0.55 - 0.1 * teriak, 1.40 + 0.9 * teriak, 0.45), (0.55, 1.35, 0.15)], turn=0.0, nod=-0.35, lean=-0.10 * teriak + 0.05, id="p8", rasa=dict(mata=1.3))
    q = c + rot(pi + 0.25) @ V(0.62, 1.20, 0.18)
    panci(m, q, rot(pi + 0.25) @ roll(-0.2), sendok=1.0, s=0.95)


# ------------------------------------------------------------ kejar-kejaran di atap: satu gerakan
VL = 9.2
T1, T2 = 62.0, 66.45


def lari_z(T):
    return float(np.interp(T, [61.0, 62.0, 65.95, 66.25, 67.5], [-77.5, -68.3, -31.9, -30.6, -30.6]))


def atap_y(z):
    for a, b, h in wuwungan():
        if a - 0.05 <= z <= b + 0.05:
            return h
    a = [w for w in wuwungan() if w[1] < z]
    b = [w for w in wuwungan() if w[0] > z]
    return lerp(a[-1][2], b[0][2], (z - a[-1][1]) / (b[0][0] - a[-1][1])) if a and b else wuwungan()[-1][2]


def badan_y(z):
    """Lengkung lompat di antara dua atap."""
    y = np.mean([atap_y(z + d) for d in np.linspace(-0.9, 0.9, 7)])
    for (a, b, h), (c, d, g) in zip(wuwungan(), wuwungan()[1:]):
        m_ = (b + c) / 2
        y += 1.15 * max(0.0, 1 - ((z - m_) / 1.7) ** 2)
    return y


TEBAS = ((63.05, 63.45, 1), (64.05, 64.45, -1), (65.35, 65.75, 1))
ZC = -57.6                                                                     # cerobong yang terpotong


XK, SK = -0.6, 7.5


def kejar(m, T):
    s = SK
    zr = lari_z(T)
    o = V(XK, 0, zr - 11.0 + 1.2 * sin(1.1 * T))
    f = (zr + 80) / (0.60 * s)
    kaki = [((k_[0] - o) * V(1, 1.5, 1)) / s for k_ in steps(f, lambda j, d: V(XK + 0.27 * d * s, 0, -80 - 11.0 + (j + 0.5) * 0.60 * s))]
    suasana(m, T, pusat=o + V(-3, 11, 5), cahaya=0.46 + 0.35 * max(denyut(a - 0.05, b + 0.2, T) for a, b, _ in TEBAS) + 0.5 * denyut(64.72, 65.25, T), bln=(0.38, 0.31, -0.87), rb=20.0)
    # pedang mengayun dari kanan atas ke kiri bawah dan sebaliknya
    tg, D = V(0.95, 1.70, 0.20), V(0.75, 1, -0.05)
    for a, b, d in TEBAS:
        if a - 0.45 < T < b + 0.40:
            u = ease(a - 0.45, a, T) * 0.0 + ease(a, b, T)
            th = lerp(1.0, -1.75, u) if d > 0 else lerp(-1.75, 1.0, u)
            w = ease(a - 0.45, a - 0.05, T) * (1 - ease(b + 0.05, b + 0.40, T))
            tg = lerp(tg, V(0.10 + 0.95 * sin(th), 1.05 + 0.30 * cos(th), 0.70), w)
            D = unit(lerp(D, V(sin(th), 0.75 * cos(th) - 0.05, 0.42), w))
    k = raja(m, T, o, -0.10, s, [V(-0.95, 0.95 + 0.25 * sin(pi * f), 0.45), tg], kaki, noleh=-0.40, dongak=-0.05, buka=0.55 + 0.35 * sin(5 * T), lean=0.14, pedang=1.0, arah_pedang=D, bob=0.03 * abs(sin(pi * f)))
    api_raja(m, T, k, 1.15)
    api_pedang(m, T, k, 1.05)
    for a, b, d in TEBAS:                                                       # busur api bekas tebasan
        if a < T < b + 0.55:
            zt = lari_z(T) - 12.5 + 5.4
            th = np.linspace(1.0, -1.75, 21) if d > 0 else np.linspace(-1.75, 1.0, 21)
            u = ease(a, b, T)
            th = th[0] + (th - th[0]) * max(0.05, u)
            c = V(XK, 8.4, lari_z(min(T, b)) - 11.0 + 5.2)
            arah = np.stack((np.sin(th), 0.75 * np.cos(th) - 0.05, 0 * th), 1)
            sabetan(m, c + 11.4 * arah + V(0, 0, 0.6), 2.9 * unit(arah), 0.85 * ease(b - 0.02, b + 0.55, T), 0)
    # pelari
    y = badan_y(zr)
    lk = 1.32
    fr = (zr + 80) / lk
    c = V(XA, y, zr)
    berhenti = ease(65.95, 66.2, T)
    kr = steps(fr, lambda j, d: V(XA + 0.13 * d, atap_y(-80 + (j + 0.5) * lk), -80 + (j + 0.5) * lk), contact=0.69)
    di_udara = y - atap_y(zr) > 0.45
    if di_udara:
        kr = [(V(XA + 0.13 * d, y + 0.10 + 0.10 * d, zr + 0.62 * d), None) for d in (-1, 1)]
    ay = cos(pi * fr)
    A = eye3
    tgn = [(-0.62, 1.95 + 0.25 * sin(9 * T), 0.10 + 0.45 * ay), (0.58, 1.55 + 0.12 * ay, 0.30 - 0.40 * ay)]
    k_, H = tokoh(m, T, "penyapu", c, 0.0, tgn, feet=kr, lean=0.20 * (1 - berhenti), bob=0.10 * sin(pi * fr) ** 2, bank=0.05 * ay, turn=0.45 * denyut(62.6, 63.3, T) + 0.45 * denyut(64.7, 65.2, T), nod=-0.05 + 0.30 * berhenti, id="p9",
                  rasa=dict(mata=1.35, alis=0.9, buka=0.55 + 0.2 * sin(13 * T), senyum=-0.1, sedih=0.3, lirik=(0.2, 0)))
    g = c + V(*tgn[1]) + V(0.05, -0.10, 0.10)
    panci(m, g + V(0.35, -0.10, 0), roll(-0.5) @ rot(0.4), s=0.80)
    for j in range(5):                                                         # debu dan genting kecil dari injakan
        u = (fr - j * 0.5) % 2.5 / 2.5
        q = V(XA + 0.2 * sin(9 * j), 0, zr - 3.2 * u)
        q[1] = atap_y(q[2]) + 0.15 + 0.5 * u
        m.air.emit(q, 0.18 + 0.4 * u, 0.35 * (1 - u), 3, 0.2 * j)
    # cerobong terpotong
    hc = atap_y(ZC)
    cb = V(XA + 2.1, hc - 2.8, ZC)
    kotak(m, cb + up * 1.5, (1.15, 3.0, 1.15), 38, 0, garis=0.05)
    t = T - 63.27
    if t < 0:
        kotak(m, cb + up * 4.1, (1.15, 2.2, 1.15), 38, 0, garis=0.05)
        kotak(m, cb + up * 5.3, (1.45, 0.28, 1.45), CAT, ABU, garis=0.05)
    else:
        q = cb + V(-4.2 * t, 4.1 + 5.0 * t - 8.5 * t * t, 5.5 * t)
        Q = roll(2.6 * t) @ tilt(1.5 * t)
        if q[1] > -2:
            kotak(m, q, (1.15, 2.2, 1.15), 38, 0, Q, 0.05)
            kotak(m, q + Q @ V(0, 1.2, 0), (1.45, 0.28, 1.45), CAT, ABU, Q, 0.05)
        lingk = cb + up * 3.02
        kotak(m, lingk, (1.17, 0.10, 1.17), PIJAR, 0, garis=0) if t < 1.6 else None
    # ledakan genting
    for t0, zz in ((63.33, ZC), (64.30, -50.0), (65.62, -38.0)):
        t = T - t0
        if 0 < t < 1.3:
            e = V(XA + 1.6, atap_y(zz) - 1.2, zz)
            r = np.random.default_rng(int(t0 * 10)).random((6, 46))
            for j in range(46):
                v = V(-5 + 10 * r[0, j], 5 + 9 * r[1, j], -2 + 9 * r[2, j])
                q = e + v * t - V(0, 9.5 * t * t, 0) + V(0, 0, 3 * r[3, j])
                if np.linalg.norm(q - m.eye) > 1.8:
                    kotak(m, q, (0.42, 0.07, 0.34), CAT, (JUBAH_UNGU, BATA, JUBAH_MERAH)[j % 3], rot(7 * t + j) @ tilt(9 * t + 2 * j), 0.022)
            bara(m, e + np.stack((-7 + 14 * r[0], 3 + 9 * r[1], -3 + 10 * r[2]), 1) * t - np.array([0, 7.0, 0]) * t * t, 0.14 * (1 - t / 1.3), 0)
            for j in range(6):
                asap(m, e + V(-2 + 4 * r[4, j], 0.4 + 2.6 * t * r[5, j], -1 + 2 * r[3, j]) * (0.6 + t), 0.5 + 1.0 * t, 0.15 + 0.9 * t / 1.3, 1, j, T)
            nyala(m, e + np.stack((-1.6 + 3.2 * r[0, :9], 0 * r[0, :9], -1.6 + 3.2 * r[1, :9]), 1), 1.0 * (1 - t / 1.3), T, 31, warna=0)
    # petir menyambar menara
    if 64.70 < T < 65.10:
        tj = V(-9.2, 8.6, lari_z(64.72) - 14.5)
        petir(m, tj + V(3.0, 34, -5), tj, 0.24 * (1 - ease(64.92, 65.10, T)) + 0.02, 5, 3)
        bara(m, tj + (np.random.default_rng(4).random((30, 3)) - 0.5) * 9 * (T - 64.6), 0.12, 4)
    lampion_terbang(m, T, zr - 60, zr - 16, 22, 5, 14, 30, 24)


# ------------------------------------------------------------ topeng berjatuhan
PT = V(0.0, 0, 34.0)
JATUH = ((68.84, PT),)


def jatuh_t(p, r):
    """Kapan topeng seseorang jatuh: sepuluh orang terdekat dulu, lalu gelombang ke seluruh jalan."""
    d = np.hypot(p[:, 0] - PT[0], p[:, 2] - PT[2])
    u = np.argsort(np.argsort(d + 0.9 * r))
    return np.where(u < 10, 69.55 + 0.045 * u, 70.55 + 0.034 * d + 0.12 * (r + 1))


def cahaya_naik(m, T, p, t0, benih=0, besar=1.0, tinggi=9.0):
    """Tiap topeng yang jatuh melepaskan cahaya emas yang melayang naik."""
    r = np.random.default_rng(benih).random((4, len(p)))
    t = T - t0
    i = t > 0
    u = np.clip(t, 0, 9)
    y = 2.1 + (0.9 + 1.5 * r[0]) * u**1.15 + 0.6 * np.exp(-3 * u) * 0
    q = p + np.stack((0.35 * np.sin(2.2 * u + 9 * r[1]) * np.minimum(1, u), np.minimum(y, tinggi + 4 * r[2]), 0.35 * np.cos(1.9 * u + 7 * r[3]) * np.minimum(1, u)), 1)
    bara(m, q[i], (besar * (0.055 + 0.05 * r[2]) * np.minimum(1, 4 * u))[i], 3)


def topeng_lepas(m, T, p, t0, r, jenis, dekat=26.0):
    """Topeng yang sedang jatuh dan yang tergeletak."""
    for j in np.nonzero(T > t0)[0]:
        t = T - t0[j]
        q = p[j] + ORANG * V(0, 1.62, 0.32) + V(0.4 * r[j] * min(t, 0.55), -7.0 * t * t, 0.55 * min(t, 0.55))
        if q[1] < 0.10:
            q[1] = 0.10
        if np.linalg.norm(q - m.eye) < dekat and (t < 0.8 or np.linalg.norm(q - m.eye) < 13):
            cetak_topeng(int(jenis[j])).taruh(m, q, 3 * r[j], ORANG) if q[1] <= 0.10 else taruh_bebas(m, cetak_topeng_tegak(int(jenis[j])), q, rot(2 * r[j] * t) @ tilt(3.4 * t), ORANG)


@lru_cache(None)
def cetak_topeng(j):
    return Cetakan(lambda m: topeng(m, V(0, 0.05, 0), tilt(-pi / 2), j, 0.0, False, 0.86))


@lru_cache(None)
def cetak_topeng_tegak(j):
    return Cetakan(lambda m: topeng(m, V(0, 0, 0), eye3, j, 0.0, False, 0.86))


def jatuh(m, T):
    R = 0.0 if T < 68.84 else float(np.interp(T, [68.84, 69.3, 69.67, 70.4, 70.84, 72.2], [0.5, 3.5, 5.0, 7.0, 14, 62]))
    suasana(m, T, 1, 0.0 if T < 68.84 else 0.55 + 0.45 * ease(70.5, 71.4, T), R, PT + V(-0.8, 3.3, 2.8), 0.22 + 0.16 * ease(68.4, 68.8, T) - 0.38 * ease(70.0, 70.8, T))
    p, r = kisi(12, -4.7, 4.7, 0.0, 46)
    i = ~((np.abs(p[:, 0] - PT[0]) < 1.45) & (np.abs(p[:, 2] - PT[2]) < 1.35)) & ~((np.abs(p[:, 0]) < 1.7) & (p[:, 2] > PT[2]) & (p[:, 2] < PT[2] + 7.5))
    p, r = p[i], r[i]
    t0 = jatuh_t(p, r)
    ada = np.linalg.norm(p - m.eye * V(1, 0, 1), axis=1) > (1.5 if m.eye[1] < 3.4 else 0)
    pp, rr, tt = p[ada], r[ada], t0[ada]
    lp = T > tt + 0.02
    dg = 5
    yaw = 0.25 * rr - 0.15 * pp[:, 0] / 5
    ob = barisan(m, pp, yaw, T, 12, 0.0, dg, lp, obor=0.13, s=ORANG, acak=sifat(12, p, ada))
    nyala(m, ob, 0.38, T, 12, warna=1) if len(ob) else None
    topeng_lepas(m, T, pp, tt, rr, (sifat(12, p, ada)[0] * 5).astype(int))
    cahaya_naik(m, T, p, t0, 3, 1.9)
    cahaya_naik(m, T, p + V(0.5, 0, 0.4), t0 + 0.35, 5, 1.3)
    r2 = np.random.default_rng(8).random((4, 520))                              # butir cahaya tambahan
    d = 40 * r2[1]
    t = T - (70.7 + 0.034 * d + 0.5 * r2[3])
    k_ = t > 0
    bara(m, np.stack((-6.5 + 13 * r2[0], 0.8 + 3.4 * np.clip(t, 0, 9) * (0.4 + r2[2]), PT[2] + 6 - 44 * r2[1]), 1)[k_], (0.085 * np.clip(3 * t, 0, 1) * (0.5 + r2[3]))[k_], 3)
    # orang pertama: petani yang dulu mendongak
    ragu = ease(67.55, 67.75, T)
    t = T - 68.36
    c = PT
    kj, Hj = tokoh(m, T, "petani", c, 0.0, [(-0.50, 1.40, 0.25), (0.50, 1.40, 0.25)] if T < 68.9 else [(-0.50 + 0.1 * ease(68.9, 69.4, T), 1.40 + 0.25 * ease(68.9, 69.4, T), 0.45), (0.50, 1.40 + 0.25 * ease(68.9, 69.4, T), 0.45)], baju="jubah", nod=-0.34 + 0.20 * ease(68.9, 69.3, T), turn=0.28 * denyut(69.2, 70.6, T), id="pt2",
                   rasa=dict(mata=1.25, alis=0.8, senyum=0.75 * ease(69.0, 69.5, T), buka=0.25 + 0.15 * ease(69.0, 69.5, T), sedih=0.25, lirik=(0, 0.5 * (1 - ease(68.9, 69.2, T)))))
    q0 = kj + Hj @ V(0, 0.0, 0.50)
    if t < 0:
        topeng(m, q0 + V(0.012 * sin(70 * T) * ragu, -0.05, 0), Hj, 0, 1.0 if T < 68.2 else 0.0, True, 1.10)
    else:
        y = q0[1] - 5.6 * t * t
        lantai = 0.16
        pantul = 0.0
        if y < lantai:
            tj = np.sqrt((q0[1] - lantai) / 5.6)
            pantul = 0.35 * abs(sin(9 * (t - tj))) * np.exp(-6 * (t - tj))
            y = lantai + pantul
        q = V(q0[0] + 0.25 * min(t, 0.6), y, q0[2] + 0.75 * min(t, 0.6))
        topeng(m, q, rot(0.5 * min(t, 0.6)) @ tilt(-pi / 2 * min(1.0, t / 0.6) * 0.96), 0, 0.0, True, 1.10)
    if T > 68.36:
        for i in range(10):
            u = (T - 68.36 - 0.05 * i) / 1.1
            if 0 < u < 1:
                asap(m, kj + V(0.7 * sin(2.3 * i) * u, 0.2 + 1.6 * u, 0.4 * cos(2.3 * i) - 0.3), 0.12 + 0.3 * u, 0.1 + 0.9 * u, 0, i, T)
    if T > 68.84:
        cahaya_naik(m, T, np.repeat(PT[None], 7, 0) + (np.random.default_rng(3).random((7, 3)) - 0.5) * V(1.2, 0, 0.6), 68.84 + 0.10 * np.arange(7), 9, 1.0)
    # Raja Iblis di ujung jalan, masih membelakangi
    s = 7.0
    if T > 69.8:
        k = raja(m, T, V(0, 0, -14.0), pi - 0.35, s, [V(-0.95, 0.9, 0.35), V(1.0, 1.3, 0.35)], pedang=1.0)
        api_raja(m, T, k, belakang=0.0)
        api_pedang(m, T, k)


def mengecil(T):
    return float(np.exp(np.interp(T, [73.35, 74.75], [np.log(7.0), np.log(0.44)])))


def balik(m, T):
    """Raja Iblis berbalik, cahaya mengepungnya, ia mengecil sampai selutut."""
    s = mengecil(T)
    kecil = ease(73.35, 74.6, T)
    o = V(0, 0, -14.0)
    suasana(m, T, 1, 0.9, 80, o + V(-0.4, 2.6, 3.4), cahaya=0.75 * ease(73.8, 74.6, T))
    yaw = lerp(pi - 0.35, 0.0, ease(72.0, 72.62, T))
    kaget = ease(72.62, 72.9, T)
    lihat = ease(74.95, 75.2, T)
    naik = ease(75.55, 75.8, T)
    k = raja(m, T, o, yaw, s, [lerp(V(-0.95, 0.9, 0.35), V(-0.62, 0.62, 0.48), kecil), lerp(V(1.0, 1.3, 0.35), V(0.62, 0.62, 0.48), kecil)], noleh=0.30 * sin(3.2 * (T - 72.7)) * kaget * (1 - ease(74.3, 74.7, T)), dongak=lerp(-0.12, 0.10, kaget) * (1 - lihat) - 0.62 * lihat * (1 - naik) + 0.42 * naik,
             buka=0.4 * (1 - kaget), takut=1.0 if T > 72.66 else 0.0, pedang=1.0 - ease(72.8, 73.3, T), bara_=1.0 - 0.88 * kecil, lirik=(0.5 * sin(5 * T) * kaget * (1 - lihat), -0.7 * lihat * (1 - naik) + 0.5 * naik))
    api_raja(m, T, k, max(0.0, 1.0 - 1.05 * ease(72.7, 74.4, T)), belakang=0.0)
    api_pedang(m, T, k, 1 - ease(72.7, 73.1, T))
    n = 240                                                                    # cahaya berputar mengepung
    r = np.random.default_rng(15).random((5, n))
    u = np.clip((T - 71.6 - 0.9 * r[4]) / 1.3, 0, 1)
    h = r[0]
    jari = lerp(1.35, 0.95, r[1]) * (0.95 * s + 0.35) * (1 + 1.6 * (1 - u))
    a = 2 * pi * r[2] + (2.2 + 1.2 * r[3]) * (T - 71.5)
    y = (0.15 + 2.35 * h) * s + 0.2
    besar = (0.10 + 0.08 * r[3]) * min(1.0, 0.16 + 0.12 * s) * np.minimum(1, 3 * u) * (1 - 0.75 * ease(74.6, 75.3, T))
    q = o + np.stack((jari * np.sin(a), y, jari * np.cos(a)), 1)
    aman = np.linalg.norm(q - m.eye, axis=1) > 1.2
    bara(m, q[aman], besar[aman], 3)
    t = np.linspace(0, 1, 60)                                                   # pita cahaya
    for d in (0, pi):
        aa = 5.5 * t + 3.4 * T + d
        rr = (0.95 * s + 0.35)
        q = o + np.stack((rr * np.sin(aa), (0.1 + 2.3 * t) * s, rr * np.cos(aa)), 1)
        w = 0.055 * s**0.6 * np.sin(pi * t) * ease(72.6, 73.2, T) * (1 - ease(74.9, 75.4, T))
        bara(m, q, w, 3)
    lingkaran_sihir(m, o + V(0, 0.05, 0), 1.25 * s + 0.5, T, ease(72.9, 73.4, T) * (1 - ease(75.0, 75.6, T)), 3)
    # orang-orang tanpa topeng di sekelilingnya
    p, rr = kisi(14, -4.7, 4.7, -30, 6)
    d = np.hypot(p[:, 0], p[:, 2] + 14.0)
    depan = (np.abs(p[:, 0]) < 1.2 + 0.24 * (p[:, 2] + 14)) & (p[:, 2] > -13)
    lega = np.hypot(p[:, 0] - m.eye[0], p[:, 2] - m.eye[2]) > (2.0 if m.eye[1] < 3.6 else 0)
    i = (d > 6.0) & ~depan & ~((np.abs(p[:, 0]) < 3.2) & (p[:, 2] < -14) & (p[:, 2] > -18.2)) & lega
    yaw_ = np.arctan2(-p[i, 0], -14.0 - p[i, 2])
    barisan(m, p[i], yaw_, T, 14, 0.0, 0, np.ones(i.sum(), bool), s=ORANG, acak=sifat(14, p, i))
    r2 = np.random.default_rng(18).random((4, 160))
    u = (0.10 * T + r2[3]) % 1
    bara(m, np.stack((-7 + 14 * r2[0], 1 + 14 * u, -34 + 40 * r2[1]), 1), 0.055 * np.sin(pi * u) * (0.6 + r2[2]), 3)
    if T > 73.5:                                                               # mereka mendekat lalu menatap ke bawah
        for j, (nm, x, z, y_, sk, bj, n) in enumerate((("penyapu", -1.20, -15.35, 1.0, 1.0, None, 4), ("adik", 1.12, -15.25, -1.0, 0.80, "jubah", 4), ("petani", 2.35, -16.6, -1.0, 1.0, "jubah", 3), ("nenek", -2.45, -16.7, 1.0, 1.0, None, 3))):
            f = n * float(np.interp(T, [73.75 + 0.05 * j, 74.95 + 0.05 * j], [0, 1]))
            L = 0.80 * sk
            p0 = V(x, 0, z) - rot(y_)[:, 2] * n * L
            sampai = ease(74.8, 75.1, T)
            melangkah(m, T, nm, p0, y_, f, 0.80, False, None if sampai < 0.5 else [(-0.60, 1.32, 0.14), (0.60, 1.32, 0.14)], sk, baju=bj, nod=0.10 + 0.34 * sampai, turn=(-0.55 if y_ > 0 else 0.55) * sampai, id=f"bl{j}",
                      rasa=dict(marah=0.35 if j != 1 else 0.0, alis=0.4, mata=0.95, senyum=0.15 if j else -0.1, lirik=(0, -0.8 * sampai)))


# ------------------------------------------------------------ setahun kemudian
def akhir(m, T):
    suasana(m, T, malam=False)
    v = 0.85
    dz = v * (T - 76.0)
    for z in np.arange(-26, 40, 6.5):                                          # umbul-umbul
        for j in range(15):
            u = j / 14
            c = V(lerp(-6.9, 6.9, u), 6.6 - 1.4 * 4 * u * (1 - u) + 0.05 * sin(3 * T + j), z)
            q = np.array([[[-0.34, 0.0, 0], [0.34, 0.0, 0]], [[0.0, -0.78, 0.10 * sin(4 * T + j)]] * 2])
            m.add(q[::-1] + c, CAT, (MERAH, KUNING, UNGU, 5, JINGGA)[j % 5], np.broadcast_to(V(0, 0, 1), q.shape))
    papan_teks(m, V(0, 6.55, -7.0), 1.15, "DEMON PARADE", tebal=0.18)
    f = v * (T - 76.0) / 0.55
    p, r = kisi(21, -4.6, 4.6, 6.5, 27)
    p = p + V(0, 0, dz)
    lega = np.linalg.norm(p - m.eye * V(1, 0, 1), axis=1) > 2.2
    i = lega & (np.abs(p[:, 0]) > 2.7) & ((p[:, 0] < 0) | (p[:, 2] > 12.5 + dz))
    barisan(m, p[i], 0.2 * r[i], T, 21, 1.0, 0, (np.arange(len(p)) % 3 != 0)[i], obor=0.0, s=ORANG, acak=sifat(21, p, i))
    kk = lambda x, z0, sk=1.0: steps(f, lambda j, d: V(x, 0, z0 + dz) + (V(x + 0.17 * d * sk, 0, z0 + (j + 0.5) * 0.55) - V(x, 0, z0 + dz)) / sk)
    lo = abs(sin(pi * f))
    z0 = 9.0
    k_, H = tokoh(m, T, "penyapu", V(-0.95, 0, z0 + dz), 0.0, [(-0.80, 2.35 + 0.12 * lo, 0.10), (0.55, 1.95, 0.35)], feet=kk(-0.95, z0), bob=0.05 * lo, turn=0.12 * sin(2 * T), id="p10", rasa=dict(tawa=0.8))
    panci(m, k_ + H @ V(0, 0.60, -0.16), H @ tilt(-0.42))
    ka, Ha = tokoh(m, T, "adik", V(0.75, 0, z0 + 0.3 + dz), 0.0, [(-0.55, 1.95, 0.35), (0.80, 2.35 + 0.12 * (1 - lo), 0.10)], feet=kk(0.75, z0 + 0.3, 0.75), skala=0.75, bob=0.07 * (1 - lo), turn=-0.15 * sin(2 * T), id="a10", rasa=dict(tawa=0.9))
    topeng(m, ka + 0.75 * (Ha @ V(0, 0.58, 0.28)), Ha @ tilt(-1.0), 1, 0.0, True, 0.90)
    kn, Hn = tokoh(m, T, "nenek", V(-2.55, 0, z0 - 0.4 + dz), 0.0, [(-0.24, 1.42, 0.62), (0.24, 1.42, 0.62)], feet=kk(-2.55, z0 - 0.4), bob=0.02 * lo, id="n10", rasa=dict(senyum=0.8, mata=0.8))
    mk = V(-2.55, 1.46, z0 + 0.24 + dz)
    putar(m, mk, [0.10, 0.12, 0.27, 0.32, 0.31, 0.28, 0.02], [-0.12, -0.10, -0.02, 0.12, 0.13, 0.09, 0.08], CAT, 1, garis=0.022, n=23)
    putar(m, mk, [0.02, 0.285], [0.105, 0.10], CAT, JINGGA, garis=0, n=23)
    # Raja Iblis kecil paling belakang, menyapu
    zd = 1.6 + dz
    c = V(0.15, 0, zd)
    ay = sin(5.6 * T)
    fk = v * (T - 76.0) / 0.30
    kaki = [(q[0] - c) / 0.62 for q in steps(fk, lambda j, d: V(0.15 + 0.17 * d, 0, 1.6 + (j + 0.5) * 0.30))]
    keluh = ease(80.35, 80.6, T)
    k = raja(m, T, c, 0.12, 0.62, [V(-0.30 + 0.16 * ay, 0.92, 0.62), V(0.12 + 0.22 * ay, 0.62, 0.70)], kaki, noleh=0.10 * ay * (1 - keluh), dongak=-0.22 + 0.42 * keluh, takut=1.0, bara_=0.35, sapu=False, lirik=(0.0, -0.7 + 1.3 * keluh), siang=True)
    a, b = k["tangan"][0], k["tangan"][1]
    D = unit(b - a)
    ujung = c + V(0.45 * ay + 0.35, 0.40, 1.02)
    sapu_(m, a - 0.25 * unit(ujung - a), ujung, 0.72)
    r = np.random.default_rng(25).random((4, 150))                              # konfeti beterbangan dan tergeletak
    for j in range(150):
        t = (0.24 * T + r[2, j]) % 1
        q = V(-5.5 + 11 * r[0, j] + 0.4 * sin(5 * t + j), 8.5 * (1 - t), -6 + 34 * r[1, j])
        if np.linalg.norm(q - m.eye) > 1.6:
            m.box(q, (0.15, 0.09, 0.012), CAT, (MERAH, KUNING, UNGU, 5, KERTAS)[j % 5], rot(5 * t * 3 + j) @ tilt(18 * t + 2 * j))
    r = np.random.default_rng(26).random((3, 190))
    x, z = -5.5 + 11 * r[0], -8 + 36 * r[1]
    bersih = (np.abs(x - 0.4) < 1.0) & (z < zd + 0.9)
    for j in np.nonzero(~bersih)[0]:
        m.box(V(x[j], 0.03, z[j]), (0.16, 0.012, 0.10), CAT, (MERAH, KUNING, UNGU, 5, KERTAS)[j % 5], rot(6 * r[2, j]))
    for j in range(16):                                                        # tumpukan konfeti di depan sapu
        q = ujung + V(0.10 * cos(2.4 * j) * (0.4 + 0.06 * j) + 0.1, -0.33 + 0.012 * (j % 4), 0.22 + 0.10 * sin(2.4 * j))
        m.box(q, (0.16, 0.012, 0.10), CAT, (MERAH, KUNING, UNGU, 5, KERTAS)[j % 5], rot(2.0 * j) @ tilt(0.3 * sin(j)))
    for j in range(26):                                                        # segenggam konfeti jatuh ke kepalanya
        t = T - 80.28 - 0.012 * j
        if t > 0:
            q = k["kepala"] + V(0.36 * sin(2.4 * j) * (0.4 + 0.02 * j), 1.5 - 3.0 * t * t, 0.10 + 0.26 * cos(2.4 * j))
            q[1] = max(q[1], k["kepala"][1] + 0.17 + 0.05 * cos(2.4 * j) if j % 3 else 0.03)
            m.box(q, (0.11, 0.012, 0.08), CAT, (MERAH, KUNING, UNGU, 5, KERTAS)[j % 5], rot(2.0 * j + 3 * min(t, 0.5)) @ tilt(0.4 * sin(j)))
    if keluh > 0:
        for j in range(4):
            u = (T - 80.55 - 0.10 * j) / 0.9
            if 0 < u < 1:
                m.air.emit(k["K"](0.05 * j - 0.1, -0.16, 0.45) + V(0.10 * (j - 1.5) * u, 0.25 * u, 0.4 * u), 0.05 + 0.13 * u, 0.7 * (1 - u), 3, 0.2 * j)


# ------------------------------------------------------------ kamera
def kejar_kamera(t, c):
    """Pandangan di tengah-tengah antara pelari dan Raja Iblis."""
    zr = lari_z(t)
    a, b = unit(V(XA, 13.0, zr) - c), unit(V(XK, 11.6, zr - 11.0) - c)
    return tuple(c), tuple(c + 13 * unit(0.44 * a + 0.56 * b))


Z = lambda t, d=0.0: Z0 + LAJU * (t - 33.0) + d                                 # barisan belakang pada detik t
H_ = HALAMAN
B_ = BENGKEL
SHOTS = [
    bidik("hook", [(0, (1.3, 4.5, 36.2), (0.0, 6.7, 14.0), 57), (0.7, (1.5, 4.9, 37.0), (0.0, 6.8, 14.5), 57), (2.0, (2.4, 8.2, 45.0), (0.1, 6.6, 16.0), 56), (3.2, (3.2, 6.8, 54.6), (0.9, 4.9, 22.0), 55), (4.2, (4.5, 2.9, 58.0), (4.35, 3.0, 48.0), 52), (5.1, (4.75, 2.7, 57.8), (4.75, 2.85, 48.0), 50), (6.2, (4.9, 2.6, 57.4), (4.85, 2.8, 48.0), 49)], pusat=(0, 0, 25), lebar=48, sd=0.24, fast=((0.9, 3.8),)),
    bidik("raja", [(6.1, (4.2, 15.6, 14.5), (0.2, 13.0, 0.4), 54), (7.3, (2.6, 14.6, 17.0), (0.0, 12.0, 1.0), 54), (8.1, (2.8, 8.4, 23.6), (-0.9, 7.0, 6.0), 55), (8.9, (2.2, 3.2, 25.4), (-1.5, 3.6, 14.0), 54), (9.65, (1.9, 2.7, 33.4), (-1.5, 3.1, 24.0), 54), (10.35, (1.7, 2.9, 42.2), (-1.7, 4.1, 32.0), 54), (11.3, (1.9, 3.1, 45.6), (-1.7, 4.4, 34.0), 54)], pusat=(0, 0, 18), lebar=42, fast=((7.6, 10.5),)),
    bidik("tunduk", [(11.18, (2.55, 2.15, 3.9), (5.5, 1.95, -1.4), 50), (12.4, (2.35, 2.05, 3.5), (5.4, 2.25, -1.7), 51), (13.3, (2.35, 1.9, 2.6), (5.4, 1.85, -2.6), 51), (15.75, (2.45, 1.75, -1.6), (5.4, 1.75, -6.2), 50)], pusat=(3, 0, -4), lebar=24, sd=0.30),
    bidik("adik", [(15.68, (2.6, 2.3, 17.9), (4.7, 1.80, 12.0), 50), (16.7, (3.9, 2.05, 18.6), (4.4, 2.1, 12.0), 51), (17.8, (5.2, 1.85, 18.7), (4.0, 2.75, 11.8), 52)], pusat=(3, 0, 10), lebar=22, sd=0.34),
    bidik("panci", [(17.72, H_ + V(-2.6, 2.3, 6.2), H_ + V(-0.62, 2.45, 0.5), 47), (19.4, H_ + V(-0.7, 2.6, 5.7), H_ + V(-0.50, 2.66, 0.5), 45), (21.2, H_ + V(1.4, 2.9, 4.9), H_ + V(-0.42, 2.72, 0.5), 44)], "dusk", tuple(HALAMAN), 22, 0.48),
    bidik("tetangga", [(21.12, H_ + V(-1.7, 2.45, 7.1), H_ + V(0.42, 2.25, 0.4), 48), (22.9, H_ + V(0.0, 2.55, 6.7), H_ + V(0.55, 2.30, 0.4), 47), (24.7, H_ + V(1.8, 2.65, 6.3), H_ + V(0.45, 2.30, 0.4), 48)], "dusk", tuple(HALAMAN), 22, 0.45),
    bidik("ksatria", [(24.62, (-3.6, 1.5, 91.4), (-0.4, 2.85, 98.0), 52), (26.2, (-1.2, 1.7, 90.6), (0.0, 2.9, 98.5), 52), (27.2, (1.4, 4.0, 88.4), (0.2, 3.0, 100.0), 53), (28.6, (2.8, 9.4, 84.6), (0.2, 2.2, 106.0), 54)], "dusk", (0, 0, 108), 36, 0.28),
    bidik("serbu", [(28.52, (4.8, 6.2, 97.5), (0.0, 5.0, 50.0), 56), (29.4, (4.0, 6.6, 90.0), (0.0, 5.0, 40.0), 57), (30.2, (3.2, 9.6, 80.0), (0.0, 5.8, 30.0), 58), (30.95, (2.4, 12.6, 72.0), (0.0, 5.4, 26.0), 59), (31.55, (1.6, 11.2, 69.0), (0.1, 4.6, 32.0), 58), (32.2, (1.0, 3.4, 65.0), (0.15, 3.6, 40.0), 54), (33.35, (0.6, 1.70, 63.4), (0.15, 3.2, 42.0), 53)], pusat=(0, 0, 45), lebar=46, sd=0.22, fast=((28.8, 32.4),)),
    bidik("barisan", [(33.25, (3.6, 2.7, Z(33.25, 8.6)), (2.3, 2.05, Z(33.25, -0.5)), 52), (34.7, (1.7, 2.55, Z(34.7, 7.4)), (0.35, 2.0, Z(34.7, -0.2)), 51), (36.45, (0.2, 2.45, Z(36.45, 7.0)), (-0.60, 2.0, Z(36.45)), 51)], pusat=(0, 0, 0), lebar=26, sd=0.28),
    bidik("gemetar", [(36.38, (-2.7, 2.35, Z(36.38, 7.2)), (-0.72, 2.05, Z(36.38)), 49), (38.2, (-1.9, 2.25, Z(38.2, 6.9)), (-0.74, 2.02, Z(38.2)), 49), (40.3, (-0.9, 2.2, Z(40.3, 6.6)), (-0.72, 2.0, Z(40.3)), 49)], pusat=(0, 0, 2), lebar=24, sd=0.34),
    bidik("topeng", [(40.22, (1.0, 2.35, Z(40.2, 6.2)), (-0.66, 2.20, Z(40.2)), 49), (41.9, (-0.6, 2.3, Z(40.2, 6.0)), (-0.64, 2.34, Z(40.2)), 49), (43.65, (-2.2, 2.25, Z(40.2, 5.7)), (-0.46, 2.50, Z(40.2)), 50)], pusat=(0, 0, 3), lebar=22, sd=0.45),
    bidik("tanya", [(43.58, (-4.5, 0.85, Z(43.58, 2.7)), (-3.1, 0.08, Z(43.58, 0.0)), 47), (45.1, (-1.25, 0.86, Z(45.1, 2.7)), (-0.4, 0.10, Z(45.1, 0.0)), 47), (46.65, (2.0, 0.90, Z(46.65, 2.7)), (2.3, 0.14, Z(46.65, 0.0)), 47)], pusat=(0, 0, 8), lebar=22, sd=0.60),
    bidik("bengkel", [(46.55, B_ + V(-4.8, 3.3, 10.2), B_ + V(-1.2, 3.1, 0.0), 53), (48.0, B_ + V(-1.6, 3.0, 9.4), B_ + V(-0.2, 3.0, 0.0), 53), (49.4, B_ + V(1.4, 2.8, 9.8), B_ + V(0.2, 3.3, -1.0), 53), (50.45, B_ + V(2.5, 2.7, 10.4), B_ + V(0.3, 3.4, -1.0), 53)], pusat=(400, 0, -3), lebar=24, sd=0.30),
    bidik("sendiri", [(50.35, (0.75, 2.45, 34.9), (0.02, 1.95, 30.0), 45), (51.6, (0.25, 2.4, 35.1), (0.0, 1.75, 30.0), 45), (52.7, (0.4, 3.6, 38.2), (0.0, 1.9, 28.0), 49), (53.7, (1.6, 9.5, 42.0), (0.0, 2.2, 20.0), 55), (54.7, (1.4, 13.6, 36.0), (0.0, 6.4, 2.0), 55), (55.7, (0.9, 14.6, 22.0), (0.0, 12.2, -10.0), 53), (56.7, (0.3, 14.2, 11.8), (0.0, 12.8, -10.5), 51), (57.6, (0.0, 14.1, 9.4), (0.0, 12.8, -10.5), 50)], pusat=(0, 0, 12), lebar=40, sd=0.27, fast=((52.6, 56.6),)),
    bidik("lepas", [(57.52, (2.1, 2.0, ZL + 6.0), (-0.28, 2.45, ZL), 49), (58.5, (0.6, 1.88, ZL + 6.0), (-0.34, 2.54, ZL), 50), (59.45, (-0.9, 1.75, ZL + 5.9), (-0.38, 2.62, ZL), 50)], pusat=(0, 0, ZL - 6), lebar=24, sd=0.45),
    bidik("raung", [(59.38, (4.4, 1.60, 23.8), (0.5, 7.4, 3.0), 59), (62.1, (-1.2, 2.10, 24.8), (-0.1, 8.6, 3.0), 61)], pusat=(0, 0, 4), lebar=30, sd=0.40),
    bidik("kejar", [(t, *kejar_kamera(t, V(*c)), f) for t, c, f in ((61.98, (-17.8, 13.4, -58.6), 58), (62.7, (-16.6, 13.8, -51.2), 58), (63.5, (-15.4, 13.6, -43.8), 58), (64.4, (-14.4, 14.2, -35.6), 58), (65.2, (-13.4, 15.2, -28.0), 58), (66.0, (-12.8, 14.6, -20.6), 57), (66.5, (-12.6, 14.2, -20.0), 56))], pusat=(-4, 6, -46), lebar=42, sd=0.24, fast=((62.0, 66.0),)),
    bidik("jatuh", [(66.38, (0.6, 10.4, 46.6), (0.0, 1.0, 32.0), 52), (67.4, (0.5, 4.8, 42.0), (0.0, 1.75, 33.6), 48), (68.3, (0.35, 2.55, 40.0), (0.0, 1.85, 34.0), 46), (69.2, (0.1, 2.4, 40.0), (0.0, 1.70, 34.0), 47), (69.9, (-0.4, 4.0, 41.8), (0.0, 1.6, 32.0), 50), (70.8, (-1.2, 9.6, 46.0), (0.0, 3.0, 20.0), 55), (72.0, (-1.2, 14.4, 45.0), (0.0, 6.4, 6.0), 56)], pusat=(0, 0, 25), lebar=36, sd=0.25, fast=((66.5, 68.0), (69.8, 71.6))),
    bidik("balik", [(71.93, (2.2, 15.4, 5.5), (0.0, 12.6, -14.0), 53), (73.0, (1.0, 14.6, 4.2), (0.0, 12.2, -14.0), 52), (73.9, (0.4, 8.2, 1.4), (0.0, 5.4, -14.0), 52), (74.6, (0.1, 2.8, -5.6), (0.0, 0.95, -14.0), 51), (75.2, (-0.05, 1.85, -8.3), (0.0, 0.62, -14.0), 50), (76.15, (-0.15, 1.7, -8.8), (0.0, 0.60, -14.0), 49)], pusat=(0, 0, -10), lebar=34, sd=0.24, fast=((73.0, 74.8),)),
    bidik("akhir", [(76.08, (0.9, 3.3, 21.4), (-0.6, 2.9, 9.0), 55), (77.2, (1.5, 2.8, 18.4), (-0.3, 2.35, 9.8), 53), (78.0, (3.2, 2.5, 13.8), (0.6, 1.5, 5.8), 52), (78.8, (2.6, 1.9, 9.6), (0.35, 0.72, 4.2), 49), (80.0, (1.4, 1.6, 9.4), (0.30, 0.62, 5.1), 46), (81.8, (0.6, 1.5, 10.6), (0.28, 0.68, 6.4), 44)], "noon", (0, 0, 900), 10, 0.27),
]
ISI = dict(hook=hook, raja=raja_, tunduk=tunduk, adik=adik_, panci=panci_, tetangga=tetangga, ksatria=ksatria_, serbu=serbu, barisan=barisan_, gemetar=gemetar, topeng=topeng_, tanya=tanya, bengkel=bengkel, sendiri=sendiri, lepas=lepas, raung=raung, kejar=kejar, jatuh=jatuh, balik=balik, akhir=akhir)


def animate(m, T):
    ISI[m.shot](m, T)


scene = Scene(
    length=81.6, fps=30, audio_start=0, shots=SHOTS, world=dunia, animate=animate, cast=tuple(K_.SPEC.values()), signs=(desa.TEKS, "DEMON PARADE", "SOUP"),
    shader=Path(__file__).with_name("sihir.glsl").read_text(encoding="utf-8"),
    cues=[  # sembilan efek bawaan mesin, dipasang di detik kejadian
        (0.05, "rumble"), *[(round(0.25 + 0.455 * j, 2), "step") for j in range(7)], (1.0, "pass"), (1.55, "thump"), (2.0, "wind"), (4.6, "pass"), (5.3, "thump"), (5.32, "chime"),                  # pawai, panci
        (6.35, "rumble"), (7.0, "thump"), (7.9, "pass"), (8.95, "wind"), (9.02, "rumble"), *[(t, "thump") for t in (9.84, 10.07, 10.30, 10.53)], (10.42, "ski"), (10.45, "crack"),                  # terompet, genderang, api
        (11.5, "click"), (12.05, "wind"), (12.28, "ski"), (12.34, "pass"), (12.45, "crack"), (13.45, "click"), (14.4, "thump"),                                                                        # diambil
        (16.0, "wind"), (16.2, "ski"), (16.5, "pass"), (16.8, "rumble"),
        (17.9, "click"), (18.3, "pass"), (18.9, "thump"), (18.93, "click"), *[(t, "ski") for t in (19.45, 19.7, 19.95, 20.2)], *[(round(20.3 + 0.09 * j, 2), "click") for j in range(6)], (20.98, "chime"),
        (21.8, "click"), (24.05, "click"), (24.3, "chime"),
        (24.75, "wind"), (25.4, "chime"), (26.6, "chime"), (26.95, "chime"), (27.25, "chime"), (27.5, "pass"),                                                                                        # ksatria
        *[(round(28.75 + 0.12 * j, 2), "step") for j in range(18)], (28.8, "rumble"), (29.5, "pass"), (30.1, "wind"), (30.5, "ski"),
        (30.97, "thump"), (30.97, "crack"), (30.98, "rumble"), (31.05, "pass"), (31.15, "ski"), *[(round(31.3 + 0.13 * j, 2), ("click", "thump", "crack")[j % 3]) for j in range(8)], (32.05, "click"), (32.25, "click"), (32.42, "click"),
        *[(round(33.45 + 0.19 * j, 2), "click") for j in range(6)], *[(round(35.0 + 0.58 * j, 2), "step") for j in range(9)], (36.6, "wind"), *[(round(38.3 + 0.11 * j, 2), "click") for j in range(12)],     # menyelinap, gemetar
        (40.6, "ski"), (40.75, "wind"), (41.1, "crack"), (42.3, "chime"), (42.6, "click"),                                                                                                             # topeng dibuka
        *[(round(43.8 + 0.58 * j, 2), "step") for j in range(5)], (44.0, "wind"), (46.05, "chime"),
        (46.7, "rumble"), *[(round(46.95 + 0.25 * j, 2), k) for j in range(5) for k in ("click", "thump")], (49.1, "wind"), (49.76, "thump"), (49.78, "step"), (49.8, "rumble"),
        (50.7, "click"), (51.1, "click"), (51.9, "chime"), (52.9, "pass"), (53.4, "wind"), (55.6, "rumble"), (56.6, "thump"), (56.62, "crack"),                                                         # seribu orang, satu iblis
        (58.1, "click"), (58.4, "pass"), (58.75, "chime"),
        (59.8, "crack"), (59.85, "rumble"), (59.95, "wind"), (60.2, "ski"), (60.75, "rumble"), (60.95, "ski"), (61.35, "crack"), (61.45, "pass"),                                                      # raungan, pedang
        *[(round(62.05 + 0.22 * j, 2), "step") for j in range(18)], (62.1, "rumble"), *[(round(a - 0.02, 2), "pass") for a, _, _ in TEBAS], *[(round(a + 0.05, 2), "ski") for a, _, _ in TEBAS],
        *[(t, k) for t in (63.30, 64.30, 65.62) for k in ("crack", "thump")], (63.4, "rumble"), (64.70, "crack"), (64.72, "thump"), (64.75, "rumble"), (65.7, "rumble"), (66.2, "wind"),
        (67.6, "click"), (68.1, "click"), (68.36, "ski"), (68.80, "thump"), (68.82, "click"), (69.0, "chime"), *[(round(69.72 + 0.045 * j, 2), "click") for j in range(10)], (70.2, "chime"),
        (70.7, "pass"), *[(round(70.85 + 0.05 * j, 2), "click") for j in range(18)], (70.9, "ski"), (71.0, "chime"), (71.4, "chime"),                                                                 # topeng berjatuhan
        (72.1, "rumble"), (72.6, "thump"), (73.0, "chime"), (73.4, "wind"), (73.45, "ski"), (73.9, "chime"), (74.7, "pass"), (74.85, "click"), (75.25, "chime"),
        (76.15, "pass"), (76.3, "chime"), *[(round(76.4 + 0.30 * j, 2), "step") for j in range(6)], (77.6, "pass"), *[(round(78.35 + 0.56 * j, 2), "ski") for j in range(5)], (80.62, "chime"), (80.8, "wind"),
    ],
)
