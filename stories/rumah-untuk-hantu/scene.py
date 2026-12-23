"""Rumah untuk Hantu - video utuh. Waktu di dalam berkas ini selalu waktu narasi (T)."""

import sys
from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "umum"))
import desa  # noqa: E402
from desa import (ATAP, BAMBU, HIJAU, JERAMI, KARUNG, MASAK, bentuk, bulir, daun, jerami_tumpuk, kelapa, lumbung,  # noqa: E402
                  papan_teks, raw, rapat, sumbu as kisi, tinggi, bangku, berjalan, busana, juragan, karta, lurah, orang_umum, tani, warga1, warga2)
from engine.camera import Shot  # noqa: E402
from engine.core import V, align, ease, eye3, lerp, normals, roll, rot, roundmesh, tilt, triangles, unit, up  # noqa: E402
from engine.lighting import SUNS  # noqa: E402
from engine.scene import Scene  # noqa: E402
from hewan import BINTANG, BULAN, MERAH, ASAP, TANGAN, bulat, burung_hantu, kawanan_burung, kawanan_tikus, rumah_hantu, tempel, tikus, topi_satpam  # noqa: E402
from scipy.interpolate import PchipInterpolator  # noqa: E402

desa.TEKS = "KAMPUNG     SEBELAH"
SUNS["bulan"] = ((0.45, 0.62, -0.64), 0.0, 0.66)      # malam bawaan mesin, tetapi lebih terang
PANCANG = V(-11.0, 0.0, 22.5)    # tiang yang dipasangi rumah di adegan pembuka
PETAK_MALAM = (22.0, 31.5)       # petak yang padinya hilang
MERCON = V(0.0, 0.3, -73.4)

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
    k = rapat([(t, e, q, f, 0) for t, e, q, f in KAMERA], lambda w, v: (w, tuple(v[:3]), tuple(v[3:6]), v[6], v[7]))
    return Shot("kejar", 22.6, k, light="bulan", shadow=((0, 0, -32), 46), sd=0.20, fast=((26.5, 28.2), (28.8, 31.2)))


def bidik(nama, kunci, cahaya, pusat, lebar=16, sd=0.24, fast=()):
    """Kunci: detik, mata, sasaran, fov. Kunci pertama = awal adegan."""
    k = rapat([(t, e, q, f, 0) for t, e, q, f in kunci], lambda w, v: (w, tuple(v[:3]), tuple(v[3:6]), v[6], v[7]))
    return Shot(nama, kunci[0][0], k, light=cahaya, shadow=(tuple(pusat), lebar), sd=sd, fast=fast)


P, G = PANCANG, GERBANG
SHOT = kejar()
SHOTS = [
    bidik("naik", [(0.0, P + V(1.5, 2.1, -9.3), P + V(1.85, 3.62, -1), 48), (1.3, P + V(1.3, 3.2, -9.3), P + V(1.65, 4.72, -1), 48),
                   (2.7, P + V(0.9, 4.6, -8.9), P + V(1.12, 5.3, -1), 47), (5.10, P + V(0.6, 5.1, -7.7), P + V(0.95, 5.10, -1), 45)], "dusk", P + V(0, 0, 0)),
    bidik("hilang", [(5.10, (22.6, 3.3, 22.2), (22.0, 1.55, 30.6), 50), (6.9, (22.3, 2.45, 25.0), (22.0, 1.05, 31.0), 48), (8.0, (22.15, 1.65, 26.6), (22.0, 0.72, 31.0), 45)],
          "bulan", (22, 0, 31)),
    bidik("lurah", [(8.0, (0.30, 2.75, -8.2), (-0.12, 2.70, 0.3), 45), (10.95, (0.0, 2.85, -7.2), (-0.17, 2.80, 0.3), 45)], "dusk", (0, 0, 2)),
    bidik("sst", [(10.95, (-0.40, 2.75, -4.9), (0.36, 3.00, 0.3), 47), (13.75, (-0.50, 2.85, -4.2), (0.26, 3.12, 0.3), 47)], "dusk", (0, 0, 2)),
    bidik("tertawa", [(13.75, (0.9, 2.5, G + 13.2), (0.0, 3.05, G + 3.4), 47), (15.0, (0.45, 2.55, G + 12.2), (0.0, 3.05, G + 3.4), 47)], "noon", (0, 0, G + 3)),
    bidik("sumbu", [(15.0, (3.7, 1.15, -64.4), (2.3, 0.55, -68.0), 48), (15.9, (2.7, 1.10, -66.0), (1.6, 0.60, -69.7), 48),
                    (16.8, (1.9, 1.35, -67.4), (0.7, 0.95, -71.8), 48), (17.62, (1.2, 1.75, -68.3), (0.0, 1.65, -73.4), 48)], "bulan", (0, 0, -72)),
    bidik("dar", [(17.62, (0.9, 1.9, -67.0), (0.0, 2.0, -73.4), 52), (17.95, (0.8, 2.1, -65.6), (0.0, 2.6, -73.4), 54), (18.7, (0.5, 2.5, -65.2), (0.0, 5.6, -75.0), 56),
                  (19.95, (0.2, 2.9, -65.6), (0.2, 8.6, -76.0), 56)], "bulan", (0, 0, -76), 24, 0.16, ((17.62, 18.1),)),
    bidik("keluar", [(19.95, (0.95, 1.15, -14.4), (0.0, 0.62, -10.2), 46), (21.7, (0.75, 1.0, -16.6), (0.0, 0.50, -13.0), 46), (22.6, (0.6, 0.95, -17.0), (0.05, 0.42, -13.9), 45)],
          "bulan", (0, 0, -13)),
    SHOT,
    bidik("intip", [(37.6, (-0.9, 5.80, -0.9), (1.00, 5.15, 7.0), 47), (39.05, (-0.6, 5.75, -0.1), (1.05, 5.15, 7.0), 47)], "bulan", (0, 0, 7)),
    bidik("satpam", [(39.05, (1.3, 7.2, 1.9), (0.0, 7.10, 8.0), 44), (43.3, (0.5, 7.4, 2.9), (0.0, 7.10, 8.0), 43)], "bulan", (0, 0, 7)),
    bidik("telinga", [(43.3, (1.9, 7.95, 4.9), (-0.30, 7.90, 8.0), 46), (45.05, (1.35, 8.0, 4.5), (-0.22, 7.95, 8.0), 45)], "bulan", (0, 0, 7)),
    bidik("sayap", [(45.05, (2.9, 4.0, -4.6), (0.3, 4.8, 5.6), 52), (45.9, (2.9, 3.6, -7.4), (0.1, 2.75, 0.6), 54), (46.8, (2.6, 3.3, -11.6), (0.1, 3.0, -5.2), 54)], "bulan", (0, 0, 0), 20, 0.24, ((45.05, 46.8),)),
    bidik("usir", [(46.8, (0.9, 1.45, -65.4), (0.05, 0.95, -71.6), 46), (48.78, (0.5, 1.35, -66.4), (0.0, 0.85, -71.6), 45)], "bulan", (0, 0, -72)),
    bidik("topi", [(48.78, (1.4, 1.8, -64.6), (0.0, 1.12, -72.4), 49), (49.7, (0.9, 1.6, -65.8), (0.0, 0.92, -72.0), 47), (51.0, (0.4, 1.25, -67.6), (0.0, 0.80, -71.6), 43)], "bulan", (0, 0, -72)),
    bidik("musim", [(51.0, (0.6, 2.3, -60.6), (0.0, 2.9, -74.0), 50), (53.6, (0.1, 2.9, -64.4), (0.0, 3.1, -77.0), 50)], "noon", (0, 0, -74), 20),
    bidik("sewa", [(53.6, (0.9, 2.7, -64.0), (0.15, 2.95, -73.2), 46), (55.5, (0.6, 2.9, -65.0), (0.10, 3.0, -73.2), 46), (56.9, (0.45, 3.1, -67.3), (0.66, 2.85, -72.7), 42), (58.6, (0.45, 3.1, -67.7), (0.68, 2.85, -72.7), 41)],
          "noon", (0, 0, -73)),
]


@lru_cache(None)
def lintasan_kamera():
    return np.vstack([s.spline(np.linspace(s.keys[0][0], s.keys[-1][0], 500 if s is SHOT else 60))[:, :3] for s in SHOTS])


# ------------------------------------------------------------ dunia
def lapang(c, tinggi_padi):
    """Buang rumpun yang menghalangi kamera, jalur lari, dan halaman."""
    x, z = c[:, 0], c[:, 2]
    aman = ~((np.abs(x) < 1.35) & (z < -11.0) & (z > -62)) & ~((np.abs(x) < 6.4) & (z < -18.2) & (z > -29.2)) & (z > -61.5)
    for px, pz, r in ((PANCANG[0] + 1.6, PANCANG[2] - 0.6, 2.7), (1.6, 5.8, 1.7), (0.0, 8.0, 0.7)):      # tempat orang bekerja
        aman &= np.hypot(x - px, z - pz) > r
    k = lintasan_kamera()
    k = k[k[:, 1] < tinggi_padi + 1.0]
    for p in k[::3]:
        aman &= np.hypot(x - p[0], z - p[2]) > 1.5
    for t in np.arange(27.0, 28.7, 0.1):                       # pandangan bersih saat burung menyambar
        e, q = SHOT.spline(t)[:3][[0, 2]], np.array([0.4, -13.8])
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
    x = kisi(-71.5, 71.5, desa.PETAK_X, desa.PETAK_X / 2, (-6.2, -5.4, 5.4, 6.2))
    z = kisi(-150.0, 60.0, desa.PETAK_Z, 0.0, (-1.55, -1.2, 1.5, 1.85, -18.6, -19.4, -28.0, -28.8, -62.0, -63.5))
    X, Z = np.meshgrid(x, z)
    q = np.stack((X, tanah(X, Z), Z), 2)
    m.add(q, 20, n=-normals(q, False))
    rng = np.random.default_rng(31)
    for iz in range(-7, 8):
        for ix in range(-5, 6):
            cx, cz = ix * desa.PETAK_X, (iz + 0.5) * desa.PETAK_Z
            tepi = abs(cx) + max(0, cz - 12)
            if (tepi > 46 and not (0 < ix < 5 and 2 < iz < 7)) or (ix, iz) == (2, 3) or iz > 5 and not 0 < ix < 5:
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


def langit(m, bulan, jauh=120):
    d, s = bintang()
    q = np.array([[0, 1, 0], [1, 0, 0], [0, -1, 0], [-1, 0, 0]], float)
    kanan = unit(np.cross(d, up))
    atas = np.cross(kanan, d)
    p = m.eye + 125 * d[:, None] + s[:, None, None] * (q[None, :, :1] * kanan[:, None] + q[None, :, 1:2] * atas[:, None])
    raw(m, p, -d[:, None], BINTANG, np.array([0, 1, 2, 0, 2, 3], "i4"))
    m.ball(m.eye + jauh * unit(V(*bulan)), 0.055 * jauh, BULAN, n=33, m=21)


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


# ------------------------------------------------------------ benda
def tangga(m, a, b, lebar=0.42, sisi=None):
    """Tangga bambu dari a ke b."""
    d = unit(b - a)
    w = unit(np.cross(d, up)) if sisi is None else unit(sisi - d * (sisi @ d))
    for q in (-1, 1):
        for r, k in ((0.075, 3), (0.052, BAMBU)):
            m.rod(a + w * lebar * q - d * 0.1, b + w * lebar * q + d * 0.25, r, k, 0, 8)
    n = int(np.linalg.norm(b - a) / 0.46)
    for j in range(1, n + 1):
        c = a + d * 0.46 * j
        m.rod(c - w * lebar, c + w * lebar, 0.060, 3, 0, 8)
        m.rod(c - w * lebar * 1.02, c + w * lebar * 1.02, 0.040, BAMBU, 0, 8)


def sapu(m, tangan, arah):
    """Sapu lidi: gagang bambu, ikatan merah, lidi mekar."""
    a = unit(arah)
    m.rod(tangan - a * 0.55, tangan + a * 1.0, 0.045, BAMBU, 0, 8)
    m.rod(tangan - a * 0.57, tangan + a * 1.0, 0.068, 3, 0, 8)
    A = align(a)
    bentuk(m, tangan + a * 0.95, [0.02, 0.10, 0.12, 0.11], [0, 0.01, 0.12, 0.24], MERAH, A, 13, garis=0.02)
    bentuk(m, tangan + a * 1.16, [0.10, 0.17, 0.27, 0.33, 0.02], [0, 0.22, 0.55, 0.82, 0.86], ATAP, A, 17, garis=0.025)


def mercon(m, o, s=1.0):
    bentuk(m, o, s * V(0.01, 0.40, 0.42, 0.42, 0.40, 0.01), s * V(0, 0, 0.03, 1.50, 1.54, 1.55), MERAH, n=29, garis=0.035)
    for y in (0.18, 1.18):
        bentuk(m, o + up * y * s, s * V(0.42, 0.435, 0.435, 0.42), s * V(0, 0.01, 0.17, 0.18), 48, n=29, garis=0)


@lru_cache(None)
def jalur_sumbu():
    k = np.array([[2.75, 0.36, -67.6], [2.0, 0.36, -68.3], [2.1, 0.36, -69.5], [1.1, 0.36, -70.2], [1.0, 0.36, -71.4], [0.45, 0.36, -72.2], [0.45, 1.0, -72.85], [0.15, 2.05, -73.2], [0.0, 1.85, -73.4]])
    u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(k, axis=0), axis=1))]
    f = PchipInterpolator(u / u[-1], k)
    return f, f(np.linspace(0, 1, 70))


def api(m, p, t, s=1.0):
    """Nyala sumbu dan percikan."""
    g = 1 + 0.25 * sin(41 * t) + 0.15 * sin(67 * t)
    m.ball(p, 0.13 * s * g, 106, n=13, m=9)
    m.ball(p + V(0.02 * sin(30 * t), 0.13 * s, 0), (0.07 * s, 0.17 * s * g, 0.07 * s), 106, n=11, m=9)
    for j in range(16):
        u = (t * 3.1 + j * 0.618) % 1.0
        a, b = 2.4 * j + int(t * 3.1 + j * 0.618), 1.3 + 0.7 * sin(5 * j)
        m.ball(p + s * V(0.75 * u * sin(a), 1.2 * u * b - 1.5 * u * u, 0.75 * u * cos(a)), 0.030 * s * (1 - u) + 0.006, 106, n=6, m=5)


def ledakan(m, o, a, s=1.0):
    """a = umur ledakan dalam detik."""
    if not 0 <= a < 2.4:
        return
    m.uniforms["flash"] = 2.4 * np.exp(-10 * a) * 0.65
    m.uniforms["burst"] = tuple(o + up * 0.8)
    r = np.random.default_rng(77)
    if a < 0.22:
        for j in range(9):
            d = unit(r.normal(size=3))
            m.ball(o + up * 0.8 + d * s * (0.4 + 4.0 * a), s * (0.75 * (1 - a / 0.24) + 0.05), 106, n=13, m=9)
    n = 70                                                  # sobekan kertas merah
    v = np.stack((r.uniform(-4, 4, n), r.uniform(2, 8.5, n), r.uniform(-3, 4.2, n)), 1) * s
    p = o + up * 0.7 + v * (1 - np.exp(-1.7 * a)) / 1.7 + V(0, -2.4, 0) * a * a
    for j in np.flatnonzero(p[:, 1] > 0.33):
        m.box(p[j], (0.13, 0.02, 0.09), MERAH if j % 4 else 48, 0, rot(7 * a + j) @ tilt(9 * a + 2 * j))
    q = np.random.default_rng(21)
    for j in range(20):                                    # kepulan asap kartun: gumpalan kecil yang menyatu
        d, besar = unit(q.normal(size=3) * V(1.2, 0.8, 0.8)) * q.uniform(0.25, 1.0), q.uniform(0.24, 0.42)
        w = a - 0.08 - 0.004 * j
        if 0 < w < 1.0:
            r_ = s * besar * ease(0, 0.12, w) * (1 - ease(0.30, 0.95, w))
            if r_ > 0.015:
                bulat(m, o + up * s * (0.75 + 1.1 * w) + d * s * (0.35 + 0.42 * (1 - np.exp(-5 * w))), r_ * V(1, 1, 1), ASAP, garis=0.03 * min(1, 4 * r_), n=15, b=10)


def telapak(m, p, besar=0.13):
    bulat(m, p, V(besar * 1.35, besar * 0.42, besar * 1.35), TANGAN, garis=0.012)


def mata_di_lubang(m, kotak, yaw, buka, toleh=0.0):
    if buka > 0.08:
        R = rot(yaw)
        burung_hantu(m, kotak + R @ V(0, -0.15, -0.17), R, 0.98, terbang=1.0, mata_saja=True, kelopak=1 - min(1, buka), lirik=toleh)


def rumah_tiang(m):
    rumah_hantu(m, V(0, 4.7, 0), 0.0, 1.0, 4.7)


# ------------------------------------------------------------ 0-13,7 kampung Pak Karta
KARTA = dict(topi="tua", kain=desa.SARUNG3)
LURAH = dict(topi="sanggul", kain=desa.SARUNG)


def naik(m, T):
    Q = PANCANG
    kaki, puncak = Q + V(2.25, 0.0, -1.32), Q + V(0.86, 5.75, -1.32)
    d = unit(puncak - kaki)
    tangga(m, kaki, puncak, sisi=V(0.80, 0, 0.60))
    y = jalur([(-0.5, 0.35), (0.0, 0.62), (2.45, 2.55), (2.8, 2.62), (6, 2.62)])(T)[0]
    n = y / 0.40                                            # satu anak tangga per setengah siklus
    anak = lambda j: kaki + d * (0.46 * j)

    def pijak(q, sisi):
        k = np.floor((q - sisi) / 2) * 2 + sisi
        u = ease(0.35, 1.0, (q - k) / 2)
        return lerp(anak(k), anak(k + 2), u) + V(0.14, 0, -0.05) * sin(pi * u)

    q = y / (0.46 * d[1])
    tengah = kaki + d * (y / d[1])
    o = tengah + V(0.36, 0, -0.10)
    feet = [(pijak(q, j) + V(0.02, 0.05, 0.13 * (1 if j else -1) - 0.08), None) for j in (0, 1)]
    yaw = -pi / 2 - 0.42
    pasang = ease(2.50, 2.95, T)                            # rumah pindah dari kepala ke tiang
    intip = ease(3.75, 4.10, T) * (1 - ease(4.42, 4.62, T))
    tatap = ease(4.42, 4.62, T)
    kepala = o + V(0, 2.86, 0)
    di_kepala = kepala + V(-0.05, 1.62 + 0.03 * sin(9 * T), 0.0)
    kotak = lerp(di_kepala, Q + V(0, 5.4, 0), pasang) + V(0, 0.55 * sin(pi * pasang), -0.35 * sin(pi * pasang))
    m.rod(Q, Q + up * 4.62, 0.13, BAMBU, 0, 12)
    m.rod(Q, Q + up * 4.62, 0.165, 3, 0, 12)
    rumah_hantu(m, kotak, pi, 1.0, 0)
    lepas = ease(2.50, 2.86, T)
    kiri = lerp(kepala + V(0.98, 0.72, -0.10), Q + V(0.90, 4.95, -1.05), lepas) + V(0.45, 0, -0.45) * sin(pi * lepas)
    raih = pijak(q + 6.2, 1) if T < 2.5 else None
    kanan = lerp(anak(np.floor(n) + 6) + V(0.05, 0.05, 0.30), kotak + V(0.75, -0.6, 0.55), ease(2.45, 2.6, T))
    kanan = lerp(raih + V(0.05, 0.05, 0.30), kanan, ease(2.40, 2.5, T)) if raih is not None else kanan
    ketuk = 0.10 * max(0, sin(17 * (T - 3.05))) * (3.05 < T < 3.65)
    kaget = T > 4.62
    k, H = pose_karta(m, T, o, yaw, feet, [kiri + up * ketuk, kanan], -0.25 * intip - 0.85 * tatap - 0.25 * ease(3, 3.3, T) * (1 - intip) * (1 - tatap),
                      0.05 * intip - 0.10 * tatap, 0.10 * intip, "surprised" if kaget else "blink" if 1.40 < T < 1.52 else "smile", 0.02 * abs(sin(q * pi)))
    buka = (1 - ease(0.55, 0.66, T)) * (1 - 0.9 * (abs(T - 0.30) < 0.05)) + ease(4.40, 4.50, T) * (1 - 0.95 * (abs(T - 4.85) < 0.05))
    mata_di_lubang(m, kotak, pi, buka, -0.9 * ease(4.55, 4.65, T))
    # tetangga memegangi tangga
    w = Q + V(0.55, 0.0, -1.55)
    orang_umum(m, T + 2, warga1, w, pi / 2 + 0.35, "ikat", desa.SARUNG, tangan=[(-0.35, 1.7, 0.62), (0.35, 1.95, 0.60)], turn=-0.15, nod=-0.35)


def pose_karta(m, T, o, yaw, feet, hands, turn, nod, lean, ekspresi, bob=0.0):
    from engine.characters import pose
    k, H = pose(m, T, karta, o, yaw=yaw, feet=feet, hands=hands, turn=turn, nod=nod, lean=lean, bob=bob, expression=ekspresi)
    busana(m, o, yaw, k, H, KARTA["topi"], KARTA["kain"])
    return k, H


@lru_cache(None)
def petak():
    from engine.core import Mesh
    r = np.random.default_rng(44)
    gx, gz = np.meshgrid(np.arange(-4.5, 4.51, 0.56), np.arange(-3.5, 3.51, 0.56))
    c = np.stack((gx.ravel() + PETAK_MALAM[0], 0 * gx.ravel(), gz.ravel() + PETAK_MALAM[1]), 1)
    c[:, [0, 2]] += r.uniform(-0.17, 0.17, (len(c), 2))
    q = Mesh()
    h = r.uniform(1.25, 1.5, len(c))
    daun(q, c, h, MASAK, r, 9, 0.058)
    bulir(q, c, h, r, 3)
    a, b = (x.reshape(len(c), -1, 11) for x in q.v)
    habis = 5.35 + (c[:, 2] - PETAK_MALAM[1] + 3.6) / 7.2 * 1.25 + r.uniform(-0.12, 0.12, len(c)) + 0.10 * np.abs(c[:, 0] - PETAK_MALAM[0]) / 4.5
    akhir = np.argmin(np.hypot(c[:, 0] - PETAK_MALAM[0], c[:, 2] - 30.6))
    habis[akhir] = 7.42
    b[akhir, :, [0, 2]] = c[akhir, [0, 2]][:, None] + 0.45 * (b[akhir][:, [0, 2]].T - c[akhir, [0, 2]][:, None])
    return c, a, b, habis


def hilang(m, T):
    c, a, b, habis = petak()
    u = np.clip((T - habis) / 0.13, 0, 1)
    goyang = 0.16 * np.sin(55 * T + 3 * c[:, 0]) * np.clip((T - habis + 0.28) / 0.1, 0, 1) * (u < 1)
    for v, sisa in ((a, 0.17), (b, 0.0)):
        ada = np.ones(len(c), bool) if sisa else u < 1
        q = v[ada].copy()
        f = (1 - (1 - sisa) * u[ada])[:, None]
        q[:, :, 0] = c[ada, :1] + (q[:, :, 0] - c[ada, :1]) * (0.4 + 0.6 * f) + goyang[ada, None] * q[:, :, 1]
        q[:, :, 2] = c[ada, 2:] + (q[:, :, 2] - c[ada, 2:]) * (0.4 + 0.6 * f)
        q[:, :, 1] *= f
        p = q.reshape(-1, 8, 11)
        m.v.append(q.reshape(-1, 11).astype("f4"))
        m.i.append((np.arange(len(p), dtype="i4")[:, None] * 8 + triangles(4, 2) + m.count).ravel())
        m.count += len(p) * 8
    r = np.random.default_rng(6)
    for j in np.flatnonzero((T > habis) & (T < habis + 0.55)):              # serpihan jerami
        w = T - habis[j]
        for i in range(3):
            v = np.random.default_rng(100 * j + i).uniform(-1, 1, 3)
            p = c[j] + V(v[0] * w * 1.8, 0.8 + 2.4 * w * (1 + 0.5 * v[1]) - 5.5 * w * w, v[2] * w * 1.8)
            if p[1] > 0.05:
                e = unit(v + V(sin(9 * w), 0.3, cos(9 * w)))
                m.rod(p - 0.11 * e, p + 0.11 * e, 0.018, MASAK, 0, 5)


def lurah_adegan(m, T):
    ssst = m.shot == "sst"
    # Pak Karta
    o = V(0.80, 0.3, 0.3)
    jari = ease(11.45, 11.95, T)
    yaw = pi + 0.42 - (0.30 if ssst else 0.0)
    A = rot(yaw)
    kepala = o + V(0, 2.86, 0) + A @ V(0, 0, 0.08)
    bibir = kepala + A @ V(0.07, -0.60, 0.60)
    kanan = lerp(o + A @ V(0.62, 1.40, 0.28), bibir, jari)
    kiri = o + A @ V(-0.62, 1.40, 0.25)
    from engine.characters import pose
    k, H = pose(m, T, karta, o, yaw=yaw, hands=[kiri, kanan], turn=0.10 * sin(1.3 * T) * (1 - jari) + 0.18 * ease(13.0, 13.2, T), nod=0.05 + 0.10 * jari - 0.05 * sin(8 * T) * ease(13.15, 13.25, T),
                lean=0.04 * jari, expression="blink" if 12.55 < T < 12.68 or 9.0 < T < 9.12 else "neutral" if ssst else "smile")
    busana(m, o, yaw, k, H, "tua", desa.SARUNG3)
    if jari > 0.05:                                                       # telunjuk
        pangkal = kanan + H @ V(0, 0.05, 0.03)
        ujung = kanan + H @ V(-0.03, 0.27, 0.0)
        m.rod(pangkal, ujung, 0.062 * jari, 3, 0, 10)
        m.rod(pangkal, ujung, 0.043 * jari, TANGAN, 0, 10)
        m.ball(ujung, 0.044 * jari, TANGAN, n=11, m=8)
    # Bu Lurah masuk dari kanan layar
    akhir = V(-1.15, 0.3, 0.45)
    tunjuk = ease(9.55, 9.85, T) * (1 - ease(10.75, 11.1, T))
    yaw_l = pi - 0.50
    B = rot(yaw_l)
    if T < 9.1:
        L = [(-0.55, 1.45, 0.30), (0.62, 1.75, 0.42)]
        berjalan(m, T, lurah, V(-6.6, 0.3, 0.45), akhir, 7.7, 9.0, yaw_l, "sanggul", desa.SARUNG, tangan=L, nod=0.03)
        u = min(1.0, max(0.0, (T - 7.7) / 1.3))
        g = lerp(V(-6.6, 0.3, 0.45), akhir, u) + rot(pi / 2) @ V(0.62, 1.75, 0.42)
        sapu(m, g, V(0.10, -1, 0.05)) if T < 9.0 else sapu(m, akhir + rot(lerp(pi / 2, yaw_l, ease(9.0, 9.35, T))) @ V(0.62, 1.75, 0.42), V(0.10, -1, 0.05))
        return
    putar = lerp(pi / 2, yaw_l, ease(9.0, 9.35, T))
    B = rot(putar)
    pegang = lerp(V(0.62, 1.75, 0.42), V(0.80, 2.35, 0.15), tunjuk)
    condong = ease(12.0, 12.4, T)
    orang_umum(m, T, lurah, akhir, putar, "sanggul", desa.SARUNG, tangan=[(-0.55, 1.5 + 0.35 * tunjuk, 0.42), tuple(pegang)], turn=-0.30 * tunjuk + 0.55 * ease(10.9, 11.2, T), nod=-0.18 * tunjuk + 0.07 * sin(15 * T) * (9.7 < T < 10.66),
               lean=0.10 * condong, expression="surprised" if T > 13.25 else "blink" if 10.70 < T < 10.82 or 12.2 < T < 12.32 else "neutral")
    arah = lerp(V(0.10, -1, 0.05), V(0.28, 0.85, 0.45), tunjuk)
    sapu(m, akhir + B @ pegang, arah + V(0.9 * sin(pi * tunjuk), 0, 0))
    if ssst:
        mata_di_lubang(m, ROOMS, pi, ease(13.08, 13.2, T) * (1 - 0.95 * (abs(T - 13.5) < 0.04)), 0.0)


# ------------------------------------------------------------ 13,7-19,9 kampung sebelah
def tertawa(m, T):
    z = GERBANG + 3.4
    g = 13.0 * T
    for spec, x, yaw, topi, kain, f in ((tani, -1.40, 0.28, "caping", desa.SARUNG2, 0.0), (juragan, 0.0, 0.0, "peci", desa.SARUNG, 1.4), (warga2, 1.40, -0.28, "ikat", desa.SARUNG3, 2.7)):
        b = 0.055 * abs(sin(g * 0.75 + f))
        if x == 0:
            tangan = [(-0.42, 1.62 + b, 0.45), (0.42, 1.62 + b, 0.45)]
        else:
            s = np.sign(x)
            luar, dalam = (0.75 * s, 2.65 + 0.15 * sin(g + f), 0.55), (-0.35 * s, 1.60 + b, 0.45)
            tangan = [dalam, luar] if s > 0 else [luar, dalam]
        orang_umum(m, T + f, spec, V(x, 0.3, z + (0.35 if x == 0 else 0)), yaw, topi, kain, tangan=tangan, bob=b, nod=-0.18 + 0.10 * sin(g * 0.75 + f), lean=-0.05 + 0.05 * sin(g * 0.4 + f),
                   bank=0.05 * sin(5 * T + f), expression="squint")


def takut(m, T, seram=1.0):
    for spec, x, z, yaw, topi, kain, f in ((juragan, -1.45, -75.8, 0.30, "peci", desa.SARUNG, 0.0), (tani, 1.50, -76.3, -0.30, "caping", desa.SARUNG2, 1.7)):
        gt = 0.012 * sin(48 * T + f) * seram
        orang_umum(m, T + f, spec, V(x, 0.3, z), yaw, topi, kain, tangan=[(-0.58 + gt, 2.78, 0.22), (0.58 + gt, 2.78, 0.22)], bob=-0.05 + gt, nod=0.12, lean=-0.06,
                   turn=0.12 * sin(2.2 * T + f), expression="squint" if topi == "peci" else "blink")


def sumbu(m, T):
    f, garis = jalur_sumbu()
    u = np.interp(T, [15.0, 15.9, 16.8, 17.62], [0.06, 0.38, 0.70, 0.985])
    mercon(m, MERCON, 1.0)
    p = f(u)
    q = np.vstack([p, garis[np.linspace(0, 1, 70) > u]])
    for a, b in zip(q, q[1:]):
        m.rod(a, b, 0.050, 3, 0, 6)
        m.rod(a, b, 0.032, KARUNG, 0, 6)
    api(m, p, T, 0.72)
    takut(m, T)


@lru_cache(None)
def data_burung():
    r = np.random.default_rng(12)
    n = 120
    p = np.stack((r.uniform(-11, 11, n), r.uniform(3.0, 8.0, n), r.uniform(-95, -83, n)), 1)
    v = np.stack((0.55 * p[:, 0] + r.uniform(-2, 2, n), r.uniform(3.2, 7.5, n), r.uniform(5.0, 11.0, n)), 1)
    return p, v, r.uniform(17.68, 18.15, n), r.uniform(0.42, 0.75, n), r.uniform(0, 6.28, n)


def dar(m, T):
    a = T - 17.641
    if a < 0:
        mercon(m, MERCON, 1.0)
    ledakan(m, MERCON, a, 1.35)
    takut(m, T, 2.5)
    p, v, mulai, s, f = data_burung()
    w = np.maximum(0, T - mulai)
    q = p + v * (w - 0.35 * (1 - np.exp(-w / 0.35)))[:, None]
    q[:, 1] += 0.18 * np.sin(5 * T + f)
    ada = np.linalg.norm(q - m.eye, axis=1) > 1.5
    kawanan_burung(m, q[ada], s[ada], np.arctan2(v[:, 0], v[:, 2])[ada], np.arctan2(v[:, 1], np.hypot(v[:, 0], v[:, 2]))[ada], T, f[ada])
    # burung hantu ikut kabur melewati atas kamera
    L = jalur([(17.5, 0.2, 7.7, -80.0), (17.85, 0.2, 7.75, -80.0), (18.4, 0.0, 8.3, -77.4), (19.1, -0.5, 9.0, -72.6), (19.95, -1.6, 9.7, -67.0)])
    o = np.asarray(L(T))
    lepas = ease(17.80, 18.05, T)
    burung_hantu(m, o, rot(-0.15 * lepas) @ tilt(-0.25 * lepas), 1.05, terbang=0.9 * lepas, buka=lepas, kepak=0.85 * sin(15 * T), kelopak=0.0)


# ------------------------------------------------------------ 19,9-22,6 tikus keluar
def keluar(m, T):
    L = jalur([(19.9, 0.0, -9.7), (20.3, 0.0, -9.9), (21.55, 0.05, -13.1), (22.0, 0.05, -13.9), (23, 0.05, -14.0)])
    x, z = L(T)
    jalan = ease(20.25, 20.5, T) * (1 - ease(21.75, 22.0, T))
    makan = ease(22.05, 22.2, T)
    lihat = 0.55 * sin(3.4 * (T - 19.9)) * (1 - ease(20.3, 20.6, T))
    # biji jatuh di depannya
    r = np.random.default_rng(3)
    for j in range(9):
        m.ball(V(0.05 + r.uniform(-0.35, 0.35), 0.05, -14.55 + r.uniform(-0.25, 0.2)), (0.05, 0.035, 0.09), desa.BULIR, R=rot(j), n=9, m=7)
    tikus(m, V(x, 0.0, z), lerp(pi, 2.2, 0.0) + 0.12 * sin(4 * T) * jalan, 1.0, 0.62 * T, 0.50 * jalan, 0.0, lihat + 0.10 * sin(16 * T) * makan, 0.22 * makan + 0.05 * sin(13 * T) * makan)


# ------------------------------------------------------------ 37,6-46,8 burung hantu si satpam
def intip(m, T):
    a, b = V(2.60, 0.0, 7.35), V(1.24, 5.7, 7.45)
    tangga(m, a, b, sisi=V(0.70, 0, 0.72))
    kaget = ease(38.20, 38.36, T)
    o = V(1.90, 2.62, 6.72) + V(0.16, 0.05, -0.10) * kaget
    yaw = -pi / 2 - 0.22
    d = unit(b - a)
    feet = [(a + d * (0.46 * j) + V(0.02, 0.05, -0.18 + 0.12 * e), None) for j, e in ((6, -1), (6, 1))]
    A = rot(yaw)
    from engine.characters import pose
    k, H = pose(m, T, lurah, o, yaw=yaw, feet=feet, hands=[o + A @ V(-0.42, 1.95 + 0.4 * kaget, 0.62), a + d * 5.1 + V(0.0, 0.0, -0.05)], lean=0.20 * (1 - kaget) - 0.05 * kaget, nod=0.02, turn=-0.05 + 0.12 * sin(5 * T) * (1 - kaget),
                bob=0.012 * sin(45 * T) * kaget, expression="surprised" if T > 38.24 else "neutral")
    busana(m, o, yaw, k, H, "sanggul", desa.SARUNG)
    mata_di_lubang(m, ROOMS, pi, ease(37.98, 38.12, T) * (1 - 0.95 * (abs(T - 38.75) < 0.05)), -0.9)


ATAP_Y = ROOMS + V(0, 2.08, 0)


def satpam(m, T):
    masuk = ease(39.05, 39.35, T)
    geleng = 0.0
    if T < 40.2:                                             # kepala berputar jauh ke samping
        geleng = 1.15 * sin(pi * ease(39.45, 40.15, T))
    lirik = ease(41.95, 42.20, T) * (1 - ease(42.85, 43.0, T))
    sergap = sin(pi * ease(42.52, 42.86, T))
    pundak = sin(pi * ease(41.45, 42.05, T))
    o = ATAP_Y + V(0, -0.9 * (1 - masuk) + 0.06 * sin(pi * masuk) - 0.55 * sergap, -0.55 * sergap + 0.02)
    R = rot(pi) @ tilt(0.75 * sergap)
    h, H = burung_hantu(m, o, R, 1.0, toleh=geleng + 0.45 * lirik * (1 - sergap), miring=0.10 * sin(2 * T) + 0.22 * pundak, buka=0.42 * pundak + 0.25 * sergap, kepak=-0.55 * pundak,
                        kelopak=1.0 if 41.05 < T < 41.17 else 0.45 * lirik * (1 - sergap) + 0.45 * ease(43.0, 43.12, T))
    jatuh = min(1.0, max(0.0, (T - 40.05) / 0.32))
    if jatuh > 0:
        pantul = 0.10 * abs(sin(12 * (T - 40.37))) * np.exp(-6 * (T - 40.37)) if T > 40.37 else 0
        topi_satpam(m, h + H @ V(0, 1.7 * (1 - jatuh**2) + pantul, 0), H, 1.0)
    # si maling di birai rumah
    if 41.55 < T < 42.72:
        x = lerp(-1.55, -0.46, ease(41.55, 42.35, T))
        tikus(m, ROOMS + V(x, 1.42 - 0.72 * abs(x), -0.55), pi / 2 + 0.35, 0.50, T, 0.45 * (1 - ease(42.2, 42.35, T)), ease(42.35, 42.45, T), 0.9 * ease(42.3, 42.4, T), 0.0)
    if 42.70 < T < 43.16:                                    # ekornya masih menjuntai dari paruh
        sisa = 1 - ease(42.92, 43.15, T)
        q = [h + H @ V(0.05 * sin(9 * T + 3 * u) * u, -0.10 - 0.55 * u * sisa, 0.44 + 0.05 * u) for u in np.linspace(0, 1, 7)]
        for a, b, w in zip(q, q[1:], range(6)):
            m.rod(a, b, 0.030 - 0.0035 * w, 104, 0, 7)


def telinga(m, T):
    o = ATAP_Y
    miring = -0.42 * ease(43.45, 43.8, T) + 0.75 * ease(44.15, 44.45, T)
    toleh = 0.35 * ease(43.45, 43.8, T) - 0.15 * ease(44.15, 44.45, T)
    h, H = burung_hantu(m, o, rot(pi), 1.0, toleh=toleh, miring=miring, kelopak=0.25 * ease(44.15, 44.4, T))
    topi_satpam(m, h, H, 1.0)
    tujuan = ATAP_Y + V(-0.42, 0.62, -0.25)                   # suara kecil dari sawah menuju telinga
    asal = tujuan + V(-1.55, -0.75, -0.35)
    arah = unit(tujuan - asal)
    y = unit(np.cross(arah, unit(m.eye - tujuan)))
    for j in range(5):
        u = (1.15 * T + j / 5) % 1.0
        c, r = lerp(asal, tujuan, u), lerp(0.58, 0.20, u)
        w = 0.034 * sin(pi * u) * ease(43.4, 43.6, T)
        if w < 0.004:
            continue
        q = [c + r * (arah * (cos(b) - 1) + y * sin(b)) for b in np.linspace(-0.95, 0.95, 13)]
        for p1, p2 in zip(q, q[1:]):
            m.rod(p1, p2, w + 0.014, 3, 0, 6)
            m.rod(p1, p2, w, 102, 0, 6)


def sayap(m, T):
    L = jalur([(44.9, 0.25, 7.2, 8.2), (45.3, 0.25, 6.7, 5.0), (45.9, 0.1, 4.75, 0.4), (46.4, 0.1, 4.35, -3.6), (46.9, 0.2, 4.55, -7.6)])
    o = np.asarray(L(T))
    d = unit(arah_dari(L, T))
    turun = float(np.arctan2(-d[1], np.hypot(d[0], d[2])))
    h, H = burung_hantu(m, o, rot(pi) @ tilt(0.8 * turun) @ roll(0.05 * sin(3 * T)), 1.0, terbang=1.0, buka=1.0, kepak=0.16 + 0.05 * sin(4 * T))
    topi_satpam(m, h, H, 1.0)
    # Pak Karta tertidur, tidak mendengar apa-apa
    desa.bangku(m, V(0.0, 0.0, 0.62), 1.7)
    q = 0.10 * sin(2.4 * T)
    orang_umum(m, T, karta, V(0.0, 0.3, 0.35), pi - 0.25, "tua", desa.SARUNG3, duduk=0.62, tangan=[(-0.36, 1.10, 0.55), (0.36, 1.10, 0.55)], nod=0.32 + q, lean=0.06, bank=0.06, expression="blink")


# ------------------------------------------------------------ 46,8-51,0 petasan mengusir satpamnya
def tikus_santai(m, T, tengah=True):
    noleh = sin(pi * ease(47.35, 48.05, T))
    hasil = None
    for i, x in enumerate((-0.84, 0.0, 0.84)):
        kunyah = 0.05 * sin(17 * T + i)
        hasil_ = tikus(m, V(x, 0.3, -71.6 + 0.25 * abs(x)), -0.16 * x, 0.92, 0.5 * T + i, 0.0, 0.0, (0.9 if x <= 0 else -0.9) * noleh + 0.06 * sin(1.7 * T + i), 0.02 + kunyah * (1 - noleh), i)
        h, H = hasil_
        for j in range(3):                                   # bulir padi di mulut
            m.ball(h + H @ V(0.05 * (j - 1), -0.13 + 0.02 * sin(17 * T + i), 0.34 + 0.02 * j), (0.030, 0.030, 0.065), desa.BULIR, R=H, n=9, m=7)
        if i == 1:
            hasil = h, H
    return hasil


def usir(m, T):
    a = T - 47.06
    o = V(0.35, 0.3, -76.2)
    if a < 0:
        mercon(m, o, 1.0)
        api(m, o + up * 1.8, T, 0.9)
    ledakan(m, o, a, 1.2)
    tikus_santai(m, T)


def topi(m, T):
    a = T - 49.02
    o = V(1.9, 0.3, -75.4)
    if a < 0:
        mercon(m, o, 0.9)
        api(m, o + up * 1.6, T, 0.9)
    ledakan(m, o, a, 1.1)
    karung(m, V(0.0, 0.3, -73.7), 1.25)
    bertengger = V(0.0, 2.55, -73.7)
    L = jalur([(48.7, *bertengger), (49.10, *bertengger), (49.45, 0.25, 4.2, -73.0), (50.0, 1.6, 7.6, -70.0), (50.8, 4.0, 12.0, -64.0)])
    p = np.asarray(L(T))
    pergi = ease(49.05, 49.22, T)
    h, H = burung_hantu(m, p, rot(0.35 * pergi) @ tilt(-0.45 * pergi), 1.0, terbang=0.8 * pergi, buka=pergi, kepak=0.9 * sin(17 * T), toleh=0.5 * sin(3 * (T - 48.8)) * (1 - pergi))
    kh, KH = tikus_santai(m, T)
    lepas, tiba = 49.16, 50.10
    if T < lepas:
        topi_satpam(m, h, H, 1.0)
    else:
        u = min(1.0, (T - lepas) / (tiba - lepas))
        awal = bertengger + V(0, 0.72, 0.1)
        akhir = kh + KH @ V(0, 0.015, -0.03)
        c = lerp(awal, akhir, u) + up * 4.2 * u * (1 - u)
        goyang = roll(5.5 * (1 - u) * u) @ tilt(4 * u * (1 - u))
        pantul = 0.05 * abs(sin(14 * (T - tiba))) * np.exp(-6 * (T - tiba)) if T > tiba else 0
        topi_satpam(m, c + up * pantul, KH if u >= 1 else goyang, lerp(1.0, 0.60, u))


# ------------------------------------------------------------ 51,0-58,6 kampung sebelah ikut membangun
TIANG = ((-1.45, -72.6, 51.15), (1.45, -74.4, 51.65), (-1.75, -76.6, 52.15), (1.75, -78.2, 52.60))


def musim(m, T):
    for j, (x, z, mulai) in enumerate(TIANG):
        s = np.sign(x)
        u = min(1.0, max(0.0, (T - mulai) / 0.62))
        u = u * u * (3 - 2 * u)
        pantul = 0.05 * sin(19 * (T - mulai - 0.62)) * np.exp(-6 * (T - mulai - 0.62)) if T > mulai + 0.62 else 0
        a = -s * (1.42 * (1 - u)) + pantul
        R = roll(a)
        dasar = V(x, 0.3, z)
        tempel(m, rumah_tiang, R, dasar)
        spec, tp, kn = ((tani, "caping", desa.SARUNG2), (warga1, "ikat", desa.SARUNG), (warga2, "peci", desa.SARUNG3), (juragan, "peci", desa.SARUNG))[j]
        o = dasar + V(0.72 * s, 0, 0.45)
        pegang = dasar + R @ V(0, 1.9 if u > 0.4 else 1.3, 0)
        pegang[1] = max(pegang[1], 0.9)
        yaw = -s * 0.75
        A = rot(yaw)
        b = 0.05 * abs(sin(11 * T + j)) * (T > mulai + 0.8)
        L = [(pegang + V(0.05, 0.25, 0.12) - o) @ A, (pegang + V(0.05, -0.12, 0.12) - o) @ A]
        if s < 0:
            L = L[::-1]
        orang_umum(m, T + j, spec, o, yaw, tp, kn, tangan=[tuple(q) for q in L], lean=0.16 * (1 - u), nod=0.10 - 0.35 * u, bob=b, expression="squint" if u > 0.95 else "determined")


SEWA_KOTAK = V(-1.05, 3.75, -74.2)


def sewa(m, T):
    rumah_hantu(m, SEWA_KOTAK, 0.10, 1.0, 3.45)
    for x, z, _ in TIANG[2:]:
        tempel(m, rumah_tiang, eye3, V(x * 1.25, 0.3, z - 0.4))
    ambil = ease(55.05, 55.30, T)
    jatuh = min(1.0, max(0.0, (T - 55.66) / 0.26))
    B = rot(0.32)
    o = SEWA_KOTAK + rot(0.10) @ V(0, -0.02, 0.98)
    bungkuk = ambil * (1 - ease(56.0, 56.4, T))
    h, H = burung_hantu(m, o, B @ tilt(0.22 * bungkuk), 0.92, toleh=0.30 + 0.10 * sin(1.5 * T), miring=0.12 * sin(1.1 * T), buka=0.0, ekor=False, kelopak=1.0 if 54.45 < T < 54.57 or 57.0 < T < 57.12 else 0.0)
    topi_satpam(m, h, H, 0.92)
    # Bu Lurah
    akhir = V(1.25, 0.3, -72.9)
    yaw = -0.62
    tagih = ease(54.72, 55.0, T)
    A = rot(yaw)
    telapak_ = akhir + A @ V(-0.62, 2.12 - 0.05 * sin(pi * ease(55.9, 56.12, T)) + 0.012 * sin(3 * T), 0.92)
    if T < 54.62:
        berjalan(m, T, lurah, V(6.4, 0.3, -72.9), akhir, 53.2, 54.3, yaw, "sanggul", desa.SARUNG, tangan=[(-0.55, 1.45, 0.30), (0.62, 1.75, 0.42)], nod=0.02)
        putar = lerp(-pi / 2, yaw, ease(54.3, 54.62, T))
        u = min(1.0, max(0.0, (T - 53.2) / 1.1))
        sapu(m, lerp(V(6.4, 0.3, -72.9), akhir, u) + rot(putar) @ V(0.62, 1.75, 0.42), V(0.10, -1, 0.05))
    else:
        kiri = lerp(akhir + A @ V(-0.55, 1.45, 0.30), telapak_, tagih)
        lihat = ease(55.95, 56.15, T)
        kamera = ease(56.75, 57.0, T)
        orang_umum(m, T, lurah, akhir, yaw, "sanggul", desa.SARUNG, tangan=[tuple((kiri - akhir) @ A), (0.62, 1.75, 0.42)], turn=-0.30 * (1 - lihat) - 0.12 * lihat * (1 - kamera) + 0.62 * kamera, nod=-0.12 * (1 - lihat) + 0.24 * lihat * (1 - kamera),
                   expression="blink" if 57.25 < T < 57.40 or 58.0 < T < 58.1 else "surprised" if 56.05 < T < 56.75 else "neutral")
        sapu(m, akhir + A @ V(0.62, 1.75, 0.42), V(0.10, -1, 0.05))
        telapak(m, kiri + up * 0.02, 0.15 * tagih + 0.001)
    if T > 55.05:                                            # bayaran: satu ekor tikus
        paruh = h + H @ V(0, -0.13, 0.40)
        di_tangan = telapak_ + V(0, 0.08, 0)
        p = lerp(paruh + V(0, -0.62, 0.06), di_tangan, jatuh**2 if jatuh < 1 else 1.0)
        s = 0.52 * ease(55.05, 55.25, T)
        halo = ease(56.6, 56.85, T)
        if jatuh <= 0:
            m.rod(paruh, p + V(0, 0.36 * s / 0.52, 0), 0.018, 104, 0, 7)
        tikus(m, p, 0.25, max(s, 0.01), 0.8 * T, 0.0, 1 - ease(56.5, 56.8, T), 0.35 * sin(4 * T) * (1 - halo) * ease(55.9, 56.1, T), 0.0)


# ------------------------------------------------------------ rangkaian
def kejar_adegan(m, T):
    serak(m, T)
    pelari(m, T)
    if 26.4 < T < 31:
        padi_terjang(m, T)
    kawanan(m, T)


ISI = dict(naik=naik, hilang=hilang, lurah=lurah_adegan, sst=lurah_adegan, tertawa=tertawa, sumbu=sumbu, dar=dar, keluar=keluar, kejar=kejar_adegan, intip=intip, satpam=satpam, telinga=telinga, sayap=sayap,
           usir=usir, topi=topi, musim=musim, sewa=sewa)
BULAN_DI = dict(kejar=(-0.03, 0.27, -0.96), satpam=(-0.16, 0.20, 0.97), telinga=(-0.62, 0.22, 0.75), sayap=(-0.30, 0.31, 0.86), hilang=(-0.14, 0.085, 0.99), keluar=(-0.17, 0.22, 0.96))


def animate(m, T):
    m.uniforms["tm"] = T
    if T >= 0 and SHOTS[[s.name for s in SHOTS].index(m.shot)].light == "bulan":
        langit(m, BULAN_DI.get(m.shot, (-0.03, 0.27, -0.96)), 45 if m.shot == "hilang" else 120)
    ISI[m.shot](m, T)


scene = Scene(
    length=58.6, fps=30, audio_start=0, shots=SHOTS, world=dunia, animate=animate, cast=(karta, lurah, juragan, tani, warga1, warga2), signs=(desa.TEKS, "KAMPUNG", "SEBELAH"),
    shader=Path(__file__).with_name("malam.glsl").read_text(encoding="utf-8"),
    cues=[*[(0.15 + 0.42 * j, "step") for j in range(6)], (2.95, "thump"), (3.10, "click"), (3.47, "click"), (4.45, "chime"), (5.4, "wind"), *[(5.55 + 0.13 * j, "click") for j in range(9)], (7.43, "thump"),
          *[(7.85 + 0.3 * j, "step") for j in range(4)], (9.6, "pass"), (13.12, "chime"), (17.641, "crack"), (17.66, "thump"), (17.80, "pass"), (18.0, "wind"),
          *[(20.45 + 0.17 * j, "step") for j in range(8)], (22.2, "click"),
          (23.98, "click"), (24.95, "wind"), (26.65, "pass"), (27.90, "thump"), *[(28.7 + 0.16 * j, "step") for j in range(14)], (30.25, "pass"), (32.6, "rumble"), (34.9, "pass"), (36.65, "chime"),
          (38.05, "click"), (38.26, "pass"), (39.1, "pass"), (40.37, "thump"), (42.55, "pass"), (42.72, "click"), (43.5, "chime"), (45.1, "wind"), (47.06, "crack"), (49.02, "crack"), (49.15, "pass"), (50.10, "thump"),
          *[(a + 0.62, "thump") for _, _, a in TIANG], *[(53.4 + 0.3 * j, "step") for j in range(4)], (55.15, "click"), (55.92, "thump"), (56.7, "chime")],
)
