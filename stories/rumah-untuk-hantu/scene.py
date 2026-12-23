"""Rumah untuk Hantu. Waktu di dalam berkas ini selalu waktu narasi (T).
Tahap sekarang: hanya adegan kejar-kejaran, satu gerak kamera tanpa potongan."""

import sys
from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "umum"))
import desa  # noqa: E402
from desa import (ATAP, BAMBU, HIJAU, JERAMI, KARUNG, MASAK, bentuk, bulir, daun, jerami_tumpuk, kelapa, lumbung,  # noqa: E402
                  papan_teks, raw, rapat, sumbu, tinggi)
from engine.camera import Shot  # noqa: E402
from engine.core import V, ease, eye3, lerp, normals, roll, rot, roundmesh, tilt, triangles, unit, up  # noqa: E402
from engine.lighting import SUNS  # noqa: E402
from engine.scene import Scene  # noqa: E402
from hewan import BINTANG, BULAN, burung_hantu, kawanan_tikus, rumah_hantu, tikus  # noqa: E402
from scipy.interpolate import PchipInterpolator  # noqa: E402

desa.TEKS = "KAMPUNG     SEBELAH"
SUNS["bulan"] = ((0.45, 0.62, -0.64), 0.0, 0.66)      # malam bawaan mesin, tetapi lebih terang
MULAI = 22.6                 # awal potongan uji (detik narasi)

ROOMS = V(0, 5.4, 8.0)       # rumah hantu di sawah
LUMBUNG = V(0, 0.2, -25.0)   # lumbung yang kolongnya dilewati
GERBANG = -80.0              # gerbang kampung sebelah


def jalur(baris):
    b = np.array(baris, float)
    f = PchipInterpolator(b[:, 0], b[:, 1:])
    return lambda t: f(np.clip(t, b[0, 0], b[-1, 0]))


def tanah(x, z):
    """Tinggi tanah: pematang di sawah, halaman rata di bawah lumbung dan di kampung sebelah."""
    y = tinggi(x, z)
    rata = np.clip((-62.0 - z) / 1.5, 0, 1)
    halaman = np.clip((-18.6 - z) / 0.8, 0, 1) * np.clip((z + 28.8) / 0.8, 0, 1) * np.clip((6.2 - np.abs(x)) / 0.8, 0, 1)
    return np.maximum(y, 0.3 * np.maximum(rata, halaman))


# ------------------------------------------------------------ lintasan tokoh (x, z tikus; x, y, z burung)
_lari = jalur([(28.55, 0.15, -14.0), (28.95, 0.0, -15.2), (29.65, -0.25, -19.0), (30.3, 0.15, -23.6), (30.95, 0.1, -28.6), (31.6, -0.35, -34.0),
               (32.6, 0.3, -42.0), (33.6, -0.2, -50.0), (34.6, 0.1, -58.0), (35.6, 0.0, -66.0), (36.6, 0.0, -74.0), (37.9, 0.4, -84.0)])
_terbang = jalur([(24.85, 0, 5.42, 7.3), (25.15, 0, 5.75, 6.0), (25.7, 0.1, 6.5, 2.4), (26.3, 0.2, 6.7, -2.6), (26.75, 0.2, 6.2, -6.2), (27.25, 0.25, 4.0, -9.6),
                  (27.72, 0.45, 1.35, -12.7), (28.0, 0.95, 1.0, -13.7), (28.35, 0.90, 1.15, -13.3), (28.9, 0.50, 1.35, -12.2), (29.6, 0.20, 2.2, -13.6),
                  (30.1, 0.2, 4.0, -16.0), (30.7, 0.1, 9.3, -19.2), (31.2, 0.2, 11.4, -23.4), (31.8, 0.5, 9.2, -28.8), (32.6, 0.6, 5.4, -34.0), (33.4, 0.8, 4.4, -39.0),
                  (34.1, 1.2, 5.0, -44.5), (34.8, 3.4, 8.0, -49.0), (35.6, 9.0, 12.0, -50.0)])


def pos_tikus(t):
    x, z = _lari(t)
    return V(x, float(tanah(x, z)), z)


def arah_dari(f, t, h=0.04):
    return np.asarray(f(t + h)) - np.asarray(f(t - h))


# ------------------------------------------------------------ kamera: satu gerak dari mata burung sampai kampung sebelah
KAMERA = [
    # detik   mata                    sasaran              fov
    (22.60, (0.95, 4.60, -0.60), (0.00, 4.95, 8.0), 46),      # rumah kecil di atas tiang, gelap
    (23.70, (0.30, 5.15, 4.60), (0.00, 5.22, 8.0), 42),
    (24.20, (0.18, 5.30, 5.20), (0.00, 5.22, 8.0), 40),       # "terbuka": dekat sekali dengan mata
    (24.85, (0.55, 5.35, 3.00), (0.00, 5.25, 7.6), 46),       # mundur bersama lompatan
    (25.70, (1.70, 5.70, -3.00), (0.10, 6.10, 2.2), 56),      # terbang di depannya
    (26.30, (2.90, 5.70, -7.40), (0.20, 6.20, -2.6), 56),
    (26.75, (3.70, 4.90, -10.8), (0.20, 5.60, -6.2), 57),     # "menukik": kamera ikut turun
    (27.25, (3.60, 3.30, -14.4), (0.25, 3.30, -9.8), 58),
    (27.80, (2.40, 1.95, -17.2), (0.45, 0.65, -13.4), 56),    # "padi"
    (28.40, (1.10, 1.20, -17.8), (0.30, 0.42, -14.1), 54),    # "meleset": tikus terlihat
    (28.95, (0.70, 1.08, -18.7), (0.05, 0.35, -15.2), 56),    # mulai mundur di depan tikus
    (29.65, (0.45, 1.12, -22.4), (-0.20, 0.50, -19.0), 60),   # "pematang"
    (30.30, (0.25, 1.05, -27.0), (0.10, 0.48, -23.6), 62),    # "kolong"
    (30.95, (-0.30, 1.15, -32.2), (0.10, 0.55, -28.8), 62),   # keluar dari kolong
    (31.60, (-0.80, 1.65, -38.2), (-0.20, 0.45, -34.0), 60),  # "saudaranya"
    (32.60, (-1.40, 3.20, -47.6), (0.10, 0.30, -41.0), 60),   # "satu kecamatan": naik, kawanan terlihat
    (33.60, (-2.80, 5.50, -57.4), (0.10, 0.40, -47.0), 60),   # "semuanya kabur"
    (34.60, (-6.20, 6.60, -63.8), (0.00, 0.50, -54.0), 60),   # menepi, kawanan mendahului
    (35.30, (-7.60, 6.60, -66.2), (0.20, 0.60, -60.0), 60),
    (35.90, (-6.60, 6.20, -67.2), (0.20, 1.10, -70.5), 58),   # ikut menoleh ke depan
    (36.65, (-3.30, 5.30, -66.8), (0.00, 2.90, -84.0), 55),   # "Kampung sebelah": gerbang di tengah
    (37.70, (-1.60, 4.90, -68.6), (0.00, 2.80, -86.0), 53),
]


def kejar():
    k = rapat([(t - MULAI, e, q, f, 0) for t, e, q, f in KAMERA], lambda w, v: (w, tuple(v[:3]), tuple(v[3:6]), v[6], v[7]))
    return Shot("kejar", 0.0, k, light="bulan", shadow=((0, 0, -32), 46), sd=0.20, fast=((26.5 - MULAI, 28.2 - MULAI), (28.8 - MULAI, 31.2 - MULAI)))


SHOT = kejar()


@lru_cache(None)
def lintasan_kamera():
    t = np.linspace(0, KAMERA[-1][0] - MULAI, 500)
    return SHOT.spline(t)[:, :3]


# ------------------------------------------------------------ dunia
def lapang(c, tinggi_padi):
    """Buang rumpun yang menghalangi kamera, jalur lari, dan halaman."""
    x, z = c[:, 0], c[:, 2]
    aman = ~((np.abs(x) < 1.35) & (z < -11.0) & (z > -62)) & ~((np.abs(x) < 6.4) & (z < -18.2) & (z > -29.2)) & (z > -61.5)
    k = lintasan_kamera()
    k = k[k[:, 1] < tinggi_padi + 1.0]
    for p in k[::3]:
        aman &= np.hypot(x - p[0], z - p[2]) > 1.5
    for t in np.arange(27.0, 28.7, 0.1):                       # pandangan bersih saat burung menyambar
        e, q = SHOT.spline(t - MULAI)[:3][[0, 2]], np.array([0.4, -13.8])
        d = q - e
        u = np.clip(((x - e[0]) * d[0] + (z - e[1]) * d[1]) / (d @ d), 0, 0.92)
        aman &= np.hypot(x - e[0] - u * d[0], z - e[1] - u * d[1]) > 0.75
    return c[aman]


def gerbang(m):
    for d in (-1, 1):
        for r, k in ((0.21, 3), (0.17, BAMBU)):
            m.rod(V(3.7 * d, 0, GERBANG), V(3.7 * d, 6.9, GERBANG), r, k, 0, 13)
        m.ball(V(3.7 * d, 4.2, GERBANG + 0.35), (0.27, 0.36, 0.27), 46, 0, n=15, m=10)
        m.rod(V(3.7 * d, 4.55, GERBANG + 0.35), V(3.7 * d, 4.9, GERBANG), 0.03, 3, 0, 6)
    for y, kata in ((6.15, "KAMPUNG"), (5.0, "SEBELAH")):
        papan_teks(m, V(0, y, GERBANG), 0.92, kata)


def karung(m, o, s=1.0, yaw=0.0):
    bentuk(m, o, s * V(0.01, 0.42, 0.52, 0.50, 0.30, 0.13, 0.22, 0.01), s * V(0, 0.02, 0.25, 0.70, 0.98, 1.06, 1.22, 1.20), KARUNG, rot(yaw), 21, garis=0.03)


def dunia(m):
    x = sumbu(-71.5, 71.5, desa.PETAK_X, desa.PETAK_X / 2, (-6.2, -5.4, 5.4, 6.2))
    z = sumbu(-150.0, 60.0, desa.PETAK_Z, 0.0, (-1.55, -1.2, 1.5, 1.85, -18.6, -19.4, -28.0, -28.8, -62.0, -63.5))
    X, Z = np.meshgrid(x, z)
    q = np.stack((X, tanah(X, Z), Z), 2)
    m.add(q, 20, n=-normals(q, False))
    rng = np.random.default_rng(31)
    for iz in range(-7, 6):
        for ix in range(-5, 6):
            cx, cz = ix * desa.PETAK_X, (iz + 0.5) * desa.PETAK_Z
            tepi = abs(cx) + max(0, cz - 12)
            if tepi > 46:
                continue
            tengah = ix == 0
            panen = tengah and cz < -29
            jenis = JERAMI if panen else MASAK if tengah or (ix + iz) % 3 == 0 else HIJAU
            sp = 0.60 + 0.013 * max(0, tepi - 8)
            gx, gz = np.meshgrid(np.arange(-4.6, 4.61, sp), np.arange(-3.6, 3.61, sp))
            c = np.stack((gx.ravel() + cx, 0 * gx.ravel(), gz.ravel() + cz), 1)
            c[:, [0, 2]] += rng.uniform(-0.2, 0.2, (len(c), 2))
            if iz == 0:
                c = c[c[:, 2] > 1.95]
            if iz == -1:
                c = c[c[:, 2] < -1.6]
            c = lapang(c, 1.5)
            if not len(c):
                continue
            if panen:
                daun(m, c, rng.uniform(0.18, 0.34, len(c)), JERAMI, rng, 5, 0.05)
                continue
            h = rng.uniform(0.9, 1.1, len(c)) * (1.35 if jenis == HIJAU else 1.42)
            daun(m, c, h, jenis, rng, 8 if tepi < 18 else 5, 0.055 + 0.0016 * tepi)
            if jenis == MASAK:
                bulir(m, c, h, rng, 3 if tepi < 18 else 2)
    lumbung(m, LUMBUNG, 1.65, 0.0)
    rumah_hantu(m, ROOMS, pi, 1.0, 5.4)
    for px, pz, y in ((-16.5, -13, 0.5), (17, -34, -0.6), (-20, -50, 0.8), (15.5, 20, 2.6)):     # rumah hantu lain di kejauhan
        rumah_hantu(m, V(px, 5.2, pz), pi + y, 0.95, 5.2)
    for i, (px, pz, ph) in enumerate([(-9.2, 11, 10), (10.5, 15, 11), (-17, 24, 12), (6.5, 27, 13), (24, 6, 12), (-27, 2, 13), (-12.5, -22, 11), (13, -20, 11),
                                      (-24, -36, 13), (25, -45, 13), (-13, -86, 11), (14, -85, 12), (-6, -107, 14), (8, -109, 13), (24, -98, 14), (-25, -100, 13)]):
        kelapa(m, V(px, 0.1, pz), ph, i * 1.9)
    lumbung(m, V(-15.5, 0.2, 13), 1.3, 2.6)
    lumbung(m, V(16, 0.2, 9), 1.3, -2.5)
    # kampung sebelah: gerbang, tiga lumbung penuh, karung berserakan
    gerbang(m)
    lumbung(m, V(-7.6, 0.3, -92), 1.45, 0.32)
    lumbung(m, V(7.6, 0.3, -92.5), 1.45, -0.32)
    lumbung(m, V(0.0, 0.3, -102), 1.6, 0.0)
    for px, pz, s in ((-3.6, -86, 1.0), (-4.5, -86.6, 1.1), (-3.9, -87.4, 0.95), (3.9, -86.4, 1.05), (4.8, -87, 1.0), (1.6, -94, 1.1), (2.6, -94.4, 1.0), (-1.8, -94.3, 1.05)):
        karung(m, V(px, 0.3, pz), s, px)
    jerami_tumpuk(m, V(-10.5, 0.3, -82.5), 1.3)
    jerami_tumpuk(m, V(10.8, 0.3, -82), 1.2)
    for px, pz in ((-5.4, -89.2), (5.5, -89.6), (0, -97.4)):
        m.ball(V(px, 4.0, pz), (0.26, 0.34, 0.26), 46, 0, n=13, m=9)
    for gx, gz, r, h in [(-52, -190, 78, 62), (48, -215, 92, 74), (5, -235, 70, 45), (-150, -110, 80, 52), (150, -90, 85, 56), (-120, 130, 85, 52), (10, 150, 95, 60), (130, 130, 80, 46)]:
        u = np.linspace(0, 1, 9)
        m.shape(V(gx, -4, gz), r * (1 - u) ** 1.35 + 4 * u, h * u, 21, n=33)


@lru_cache(None)
def bintang():
    r = np.random.default_rng(8)
    az, el = r.uniform(-pi, pi, 260), np.arcsin(r.uniform(0.10, 0.95, 260))
    return np.stack((np.cos(el) * np.sin(az), np.sin(el), np.cos(el) * np.cos(az)), 1), r.uniform(0.10, 0.26, 260)


def langit(m):
    d, s = bintang()
    q = np.array([[0, 1, 0], [1, 0, 0], [0, -1, 0], [-1, 0, 0]], float)
    kanan = unit(np.cross(d, up))
    atas = np.cross(kanan, d)
    p = m.eye + 125 * d[:, None] + s[:, None, None] * (q[None, :, :1] * kanan[:, None] + q[None, :, 1:2] * atas[:, None])
    raw(m, p, -d[:, None], BINTANG, np.array([0, 1, 2, 0, 2, 3], "i4"))
    m.ball(m.eye + 120 * unit(V(-0.03, 0.27, -0.96)), 6.6, BULAN, n=33, m=21)


# ------------------------------------------------------------ kawanan: bergabung dari samping, lalu masuk gerbang
@lru_cache(None)
def data():
    r = np.random.default_rng(17)
    n1, n2, n3 = 3, 14, 560
    N = n1 + n2 + n3
    mulai = np.r_[31.10 + 0.14 * np.arange(n1), 31.72 + r.uniform(0, 0.40, n2), 32.25 + r.uniform(0, 1.2, n3)]
    mundur = np.r_[[0.75, 1.0, 1.75], r.uniform(1.6, 5.0, n2), 2.2 + 20.0 * r.random(n3) ** 1.25]
    lebar = np.r_[[-0.95, 0.95, 0.35], r.uniform(-2.0, 2.0, n2), r.uniform(-5.2, 5.2, n3)]
    P = np.stack((lebar, mundur), 1)                       # renggangkan supaya badan tidak bertumpuk
    for _ in range(60):
        d = P[:, None] - P[None]
        j = np.hypot(d[..., 0] / 0.62, d[..., 1] / 0.80) + np.eye(N) * 9
        P[n1:] += (d * (0.5 * np.clip(1 - j, 0, 1) / np.maximum(j, 0.05))[..., None]).sum(1)[n1:] * 0.5
        P[:, 0], P[:, 1] = np.clip(P[:, 0], -5.6, 5.6), np.maximum(P[:, 1], 0.7)
    lebar, mundur = P.T
    sisi = np.where(lebar >= 0, 1.0, -1.0)
    return dict(mulai=mulai, mundur=mundur, lebar=lebar, sisi=sisi, lama=np.r_[[0.42] * n1, [0.50] * n2, [0.85] * n3], jauh=np.r_[[3.6] * n1, [4.5] * n2, [6.5] * n3], s=r.uniform(0.72, 1.05, N), f=r.uniform(0, 6.28, N), g=r.uniform(0.5, 1.5, N))


def posisi_kawanan(t):
    D = data()
    depan = _lari(t)[1]
    if t > 36.6:
        depan = _lari(36.6)[1] - 8.0 * (t - 36.6)
    z = depan + D["mundur"] - 10.5 * ease(33.3, 36.3, t) * (D["jauh"] > 6)      # kawanan menyusul si tikus pertama
    u = np.clip((t - D["mulai"]) / D["lama"], 0, 1)
    u = u * u * (3 - 2 * u)
    x = D["lebar"] + D["sisi"] * D["jauh"] * (1 - u) + 0.28 * np.sin(1.7 * t * D["g"] + D["f"])
    sempit = np.clip((-66.0 - z) / 12.0, 0, 1)                 # menyempit ke gerbang
    sempit = sempit * sempit * (3 - 2 * sempit)
    sebar = np.clip((-81.5 - z) / 9.0, 0, 1)
    x = x * (1 - 0.36 * sempit + 0.8 * sebar)
    dx, dz = x - _lari(t)[0], z - depan                       # beri ruang untuk tikus utama
    x = x + np.where(dx >= 0, 1, -1) * 0.75 * np.exp(-((dx / 0.55) ** 2) - (dz / 0.9) ** 2)
    return np.stack((x, tanah(x, z), z), 1)


def kawanan(m, t):
    D = data()
    if t < 31.05:
        return
    p, q = posisi_kawanan(t), posisi_kawanan(t - 0.05)
    d = p - q
    yaw = np.arctan2(d[:, 0], d[:, 2])
    jarak = np.linalg.norm(p + V(0, 0.4, 0) - m.eye, axis=1)
    ada = (t > D["mulai"]) & (jarak > 1.6) & (p[:, 2] > -98)
    kawanan_tikus(m, p[ada], D["s"][ada], yaw[ada], t, D["f"][ada], jarak[ada] < 26)


# ------------------------------------------------------------ tokoh dalam adegan
def serak(m, t):
    if t < 24.80:                                              # masih di dalam rumah kecil
        buka = ease(23.95, 24.22, t) * (1 - 0.95 * (abs(t - 24.52) < 0.05))
        maju = ease(24.30, 24.62, t)
        dada = ROOMS + V(0.0, -0.15 + 0.02 * sin(3 * t), 0.17 - 0.42 * maju)
        burung_hantu(m, dada, rot(pi), 0.98, terbang=1.0, mata_saja=t < 24.31, kelopak=1 - buka, toleh=0.20 * ease(24.2, 24.45, t) - 0.20 * ease(24.55, 24.8, t))
        return
    o = np.asarray(_terbang(t))
    v = arah_dari(_terbang, t)
    keluar = ease(24.80, 25.12, t)
    o = lerp(ROOMS + V(0, -0.15, -0.25), o, keluar)
    kejar_ = ease(28.3, 29.0, t)
    if np.linalg.norm(v) < 1e-3:
        v = V(0, 0, -1)
    d = unit(v)
    turun = np.arctan2(-d[1], np.hypot(d[0], d[2]))            # positif = menukik
    turun = float(np.clip(turun, -0.55, 0.95)) * keluar
    yaw = pi - 0.25 * d[0] - 1.2 * ease(34.2, 35.2, t)
    layang = ease(25.45, 25.75, t) * (1 - ease(27.55, 27.75, t))  # sayap diam: tanpa suara
    lebar = ease(24.88, 25.25, t) * (1 - ease(26.62, 26.95, t) * 0.45 * (1 - ease(27.45, 27.62, t)))
    kepak = (1 - layang) * 0.75 * sin(13.0 * (t - 24.9)) + 0.12 * layang + 0.45 * ease(27.5, 27.7, t) * (1 - ease(28.0, 28.3, t))
    miring = -0.55 * ease(34.0, 34.6, t) + 0.10 * sin(1.8 * (t - 25)) * layang + 0.10 * ease(27.85, 28.05, t) * (1 - ease(28.2, 28.6, t))
    if 27.2 < t < 28.5:                                        # ujung sayap tidak menusuk ke depan kamera
        kepak = max(kepak, -0.10 - 0.65 * (1 - ease(27.2, 27.45, t) * (1 - ease(28.2, 28.5, t))))
    R = rot(yaw) @ tilt(turun * (1 - 0.5 * kejar_)) @ roll(miring)
    kedip = 1.0 if 28.42 < t < 28.52 else 0.0
    burung_hantu(m, o, R, 1.0, terbang=(1 - 0.55 * ease(27.5, 27.75, t) * (1 - ease(28.2, 28.8, t))),
                 kepak=kepak, buka=lebar, cakar=ease(27.25, 27.6, t) * (1 - ease(28.4, 28.9, t)), kelopak=kedip,
                 toleh=0.35 * sin(9 * (t - 28.1)) * ease(28.05, 28.15, t) * (1 - ease(28.45, 28.6, t)))


def padi_terjang(m, t):
    """Rumpun di titik serangan: tersibak lalu potongannya beterbangan."""
    rng = np.random.default_rng(5)
    c = np.array([[1.55, 0, -13.2], [1.75, 0, -14.1], [-1.5, 0, -13.7], [1.5, 0, -15.0], [-1.6, 0, -14.8]])
    g = 0.5 * np.exp(-3.0 * max(0, t - 27.85)) * sin(20 * (t - 27.85)) * (t > 27.85)
    daun(m, c, np.array([1.5, 1.4, 1.45, 1.4, 1.5]), MASAK, rng, 11, 0.06, g)
    bulir(m, c + V(0.5 * g, 0, 0), np.array([1.4, 1.35, 1.4, 1.35, 1.4]), rng, 4)
    a = t - 27.88
    if 0 < a < 1.3:
        n = 46
        v = np.stack((rng.uniform(-2.2, 2.2, n), rng.uniform(1.6, 4.8, n), rng.uniform(-2.4, 1.2, n)), 1)
        p = V(0.6, 0.6, -13.8) + v * a + V(0, -3.6, 0) * a * a
        for i in np.flatnonzero(p[:, 1] > 0.05):
            r = unit(v[i] + V(sin(9 * a + i), cos(8 * a + i), 0.3))
            m.rod(p[i] - 0.10 * r, p[i] + 0.10 * r, 0.018, MASAK, 0, 5)


def pelari(m, t):
    if t < 26.4:
        return
    if t < 28.55:                                              # sedang makan, lalu sadar
        kaget = ease(27.62, 27.75, t)
        loncat = 0.55 * sin(pi * ease(27.78, 28.25, t))
        o = V(0.05 - 0.25 * ease(27.78, 28.2, t), 0.0 + loncat, -14.0)
        yaw = lerp(2.2, pi, ease(27.62, 27.95, t))
        tikus(m, o, yaw, 1.0, t, 0.0, kaget, 0.18 * sin(14 * t) * (1 - kaget), 0.25 * ease(28.2, 28.5, t))
        return
    o = pos_tikus(t)
    if t < 28.95:
        o[0] = lerp(-0.20, o[0], ease(28.55, 28.95, t))
    d = arah_dari(_lari, t)
    lompat = 0.42 * sin(pi * ease(29.18, 29.62, t))            # melompati pematang
    tengok = 0.55 * ease(30.05, 30.2, t) * (1 - ease(30.4, 30.6, t))
    tikus(m, o + up * lompat, float(np.arctan2(d[0], d[1])), 1.0, t, ease(28.55, 28.75, t), 1 - 0.8 * ease(31.0, 31.4, t), tengok)


def animate(m, t):
    T = t + MULAI
    m.uniforms["tm"] = T
    langit(m)
    serak(m, T)
    pelari(m, T)
    if 26.4 < T < 31:
        padi_terjang(m, T)
    kawanan(m, T)


scene = Scene(
    length=15.0, fps=30, audio_start=MULAI, shots=[SHOT], world=dunia, animate=animate, signs=(desa.TEKS, "KAMPUNG", "SEBELAH"),
    shader=Path(__file__).with_name("malam.glsl").read_text(encoding="utf-8"),
    cues=[(a - MULAI, c) for a, c in ((23.98, "click"), (24.95, "wind"), (26.65, "pass"), (27.90, "thump"), *[(28.7 + 0.16 * j, "step") for j in range(14)],
                                      (30.25, "pass"), (32.6, "rumble"), (34.9, "pass"), (36.65, "chime"))],
)
