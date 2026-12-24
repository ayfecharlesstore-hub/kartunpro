"""I Delivered Pizza to the Demon King. Waktu di berkas ini = waktu video. Mesin repo tidak diubah.

Peta: pulau desa (0,0,0), jurang z 24..61, pulau kuburan naga (0,0,82), kastel (0,0,420), kota (600,0,0), kantor dewa (-600,0,0),
pulau kastel kecil (-200,0,0), bulan (-200,60,200), kilas balik (300,0,0)."""

import sys
from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "umum"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import desa  # noqa: E402

desa.TEKS = "PIZZA"
from desa import papan_teks  # noqa: E402
from engine.animation import steps  # noqa: E402
from engine.camera import Shot  # noqa: E402
from engine.core import Mesh, V, ease, eye3, lerp, roll, rot, tilt, unit, up  # noqa: E402
from engine.scene import Scene  # noqa: E402
import tokoh as K_  # noqa: E402
from barang import *  # noqa: E402,F403
from tokoh import S, melangkah, tokoh  # noqa: E402
from scipy.interpolate import PchipInterpolator  # noqa: E402

KT, KD, CZ, PK, BL, KB = V(600.0, 0, 0), V(-600.0, 0, 0), V(0, 0, 420.0), V(-200.0, 0, 0), V(-200.0, 60.0, 200.0), V(300.0, 0, 0)
SR = 3.4                                                                       # ukuran Raja Iblis


def bidik(nama, kunci, cahaya="noon", pusat=(0, 0, 0), lebar=30, sd=0.22, fast=(), rush=()):
    k = [np.r_[t, e, q, f, (b[0] if b else 0.0)] for t, e, q, f, *b in kunci]
    if len(k) == 3:                                                            # tiga kunci = satu lengkung mulus
        t = np.array([x[0] for x in k])
        p = np.polyfit(t - t[0], np.array(k), 2)
        d = (t[-1] - t[0]) / 4
        k = [np.polyval(p, d * j) for j in range(-3, 8)]
    for i, j, d in ((0, 1, -0.9), (-1, -2, 0.9)) if len(kunci) != 3 else ():
        laju = (k[j] - k[i]) / (k[j][0] - k[i][0])
        k.insert(0 if i == 0 else len(k), k[i] + laju * d)
    return Shot(nama, max(0, kunci[0][0]), [(float(x[0]), tuple(x[1:4]), tuple(x[4:7]), float(x[7]), float(x[8])) for x in k], light=cahaya, shadow=(tuple(map(float, pusat)), lebar), sd=sd, fast=tuple(fast), rush=tuple(rush))


def busur(*kunci, langkah=0.12):
    """Kamera mengitari pusat: (detik, pusat, sudut derajat, jarak, tinggi, titik lihat, lensa, miring). Sudut 0 = sisi +z."""
    k = np.array([np.r_[t, p, a, r, y, q, f, b] for t, p, a, r, y, q, f, b in kunci], float)
    h = PchipInterpolator(k[:, 0], k[:, 1:])
    hasil = []
    for t in np.linspace(k[0, 0], k[-1, 0], int((k[-1, 0] - k[0, 0]) / langkah) + 2):
        x = h(t)
        a = np.deg2rad(x[3])
        hasil.append((t, (x[0] + x[4] * sin(a), x[1] + x[5], x[2] + x[4] * cos(a)), tuple(x[6:9]), x[9], x[10]))
    return hasil


def denyut(a, b, T):
    return sin(pi * (T - a) / (b - a)) if a < T < b else 0.0


def kw(T, *k):
    """Nilai di antara kunci (detik, nilai...), halus."""
    t = np.array([q[0] for q in k], float)
    v = np.array([np.atleast_1d(np.asarray(q[1] if len(q) == 2 else q[1:], float)) for q in k])
    x = PchipInterpolator(t, v)(np.clip(T, t[0], t[-1]))
    return float(x[0]) if x.shape == (1,) else x


def suasana(m, T, pusat=(0, 0, 0), cahaya=0.0):
    m.uniforms["glint"], m.uniforms["flash"], m.uniforms["burst"], m.uniforms["tm"] = 0.0, cahaya, tuple(map(float, pusat)), T


def debu(m, c, t, r=2.0, n=8, umur=0.8, kuat=0.45):
    if 0 < t < umur:
        u = t / umur
        for j in range(n):
            a = 2 * pi * j / n
            m.air.emit(np.asarray(c, float) + V(r * u**0.6 * sin(a), 0.25 + 0.9 * u, r * u**0.6 * cos(a)), 0.35 + 0.35 * r * u, kuat * (1 - u), 3, j / n)


def tiang_cahaya(m, c, r, T, kuat, h=46.0, warna=3):
    """Sorot panggilan dewa dari langit."""
    if kuat < 0.02:
        return
    lingkaran_sihir(m, c + V(0, 0.06, 0), r * 1.5, T, kuat, warna)
    for j in range(16):
        a = 2 * pi * j / 16 + 0.6 * T
        q = c + V(r * sin(a), 0, r * cos(a))
        if (q - c) @ ((m.eye - c) * V(1, 0, 1)) > 0.25 * r * np.linalg.norm((m.eye - c) * V(1, 0, 1)):
            continue
        m.rod(q, q + V(0, h * kuat, 0), 0.016 + 0.03 * (0.5 + 0.5 * sin(9 * T + 2.4 * j)), PIJAR, warna, 5)
    k = np.random.default_rng(2).random((4, 90))
    u = (0.55 * T * (0.6 + k[3]) + k[2]) % 1
    a = 2 * pi * k[0] + 2 * T
    bara(m, c + np.stack((r * k[1] ** 0.5 * np.sin(a), 16 * u, r * k[1] ** 0.5 * np.cos(a)), 1), 0.07 * kuat * np.sin(pi * u), warna)


# ------------------------------------------------------------ dunia
def pohon(m, c, h, benih=0):
    m.rod(c, c + V(0, 0.55 * h, 0), 0.10 * h, 44, 0.5, 9)
    m.rod(c, c + V(0, 0.55 * h, 0), 0.10 * h + 0.05, 3, 0, 9)
    r = np.random.default_rng(benih).random((3, 5))
    for j in range(5):
        bola(m, c + h * V(0.30 * (r[0, j] - 0.5) * 2, 0.62 + 0.34 * r[1, j], 0.30 * (r[2, j] - 0.5) * 2), 0.26 * h, CAT, garis=0.05, v=(HIJAU, SAGE, EK)[j % 3] if j else HIJAU, n=17, b=11)


RUMAH = [(a, 17.0 + 1.5 * (j % 2)) for j, a in enumerate((60, 95, 130, 160, 200, 230, 265, 300))]


def dunia(m):
    laut_awan(m)
    pulau(m, V(0, 0, 0), 25, 1)
    for j, (a, r) in enumerate(RUMAH):
        a = np.deg2rad(a)
        rumah_kota(m, V(r * sin(a), 0, r * cos(a)), a + pi, 6.0, 5.4, 4.2 + 0.5 * (j % 3), j + 1, j, j + 3)
    for j, (x, z) in enumerate(((-9, 17), (9.5, 18), (20, 9), (-21, 6), (-13, 12), (13, 13))):
        pohon(m, V(x, 0, z), 4.4 + (j % 3), j)
    pulau(m, V(0, 0, 82), 22, 5, 1)
    r = np.random.default_rng(8).random((7, 34))                               # pulau-pulau yang pecah
    for j in range(34):
        s = -1 if j % 2 else 1
        c = V(s * (34 + 105 * r[0, j]), -16 + 46 * r[1, j], -60 + 500 * j / 34)
        if np.linalg.norm(c - CZ) < 74 or np.linalg.norm(c - PK) < 46 or np.linalg.norm(c - BL) < 60:
            continue
        pulau(m, c, 5 + 12 * r[2, j], j + 20, (0, 1, 0)[j % 3] if c[2] < 300 else 2)
        if j % 3 == 0:                                                         # menara patah di atasnya
            putar(m, c, [2.0, 1.8, 1.9, 0.02], [-0.5, 0.5, 5.0 + 4 * r[3, j], 5.6 + 4 * r[3, j]], BATU, 0 if c[2] < 300 else 1, roll(0.25 * (r[4, j] - 0.5)), garis=0.06, n=11)
        for i in range(5):
            q = c + V(14 * (r[5, j] - 0.5) + 5 * sin(2.1 * i + j), 5 + 4 * sin(i + j), 9 * cos(1.7 * i + j))
            kotak(m, q, V(1.6, 1.1, 1.4) * (0.5 + 0.5 * r[6, j]), BATU, 0, rot(i + j) @ tilt(i), 0.05)
    # kastel Raja Iblis
    pulau(m, CZ - V(0, 0.3, 0), 48, 9, 2, 0.8)
    putar(m, CZ, [17.6, 17.6, 17.0, 0.02], [-0.6, -0.10, 0.0, 0.0], BATU, 1, garis=0.06, n=49)
    for x, z, h, q in ((-24, 20, 30, 4.4), (24, 22, 27, 4.0), (0, 34, 42, 6.0), (-13, 30, 24, 3.2), (14, 31, 22, 3.0), (-31, -4, 20, 3.4), (31, -2, 22, 3.6)):
        menara(m, CZ + V(x, 0, z), q, h, BESI, JUBAH_UNGU if x < 5 else JUBAH_BIRU)
    for s in (-1, 1):                                                          # dinding depan; bagian tengah digambar di animate
        for j in range(4):
            x = s * (10.4 + 5.2 * j)
            kotak(m, CZ + V(x, 6.0, -23 + 0.35 * j * j), (5.2, 12, 3.0), PAPAN_, BESI, rot(-s * 0.13 * j), 0.07)
            for i in (-1, 1):
                kotak(m, CZ + V(x + 1.3 * i, 12.8, -23 + 0.35 * j * j), (1.5, 1.6, 3.0), PAPAN_, BESI, rot(-s * 0.13 * j), 0.06)
    for j, a in enumerate((35, 75, 285, 325, 110, 250)):                       # pilar patah mengelilingi arena
        a = np.deg2rad(a)
        h = (7.5, 4.0, 5.5, 8.5, 3.0, 6.5)[j]
        c = CZ + V(15.2 * sin(a), 0, 15.2 * cos(a))
        putar(m, c, [1.25, 1.25, 0.95, 0.95, 0.85, 0.02], [0, 0.7, 0.9, h, h + 0.4, h + 0.5], BATU, 1, roll(0.05 * (j - 2)), garis=0.05, n=9)
    # kota malam
    kotak(m, KT + V(0, -0.5, 0), (15.6, 1.0, 160), BATU, 2, garis=0)
    for s in (-1, 1):
        kotak(m, KT + V(s * 10.8, -0.42, 0), (6.0, 1.1, 160), BATU, 3.0, garis=0.03) if False else kotak(m, KT + V(s * 10.8, -0.42, 0), (6.0, 1.1, 160), CAT, ABU, garis=0.03)
        for j, z in enumerate(np.arange(-70, 72, 11.0)):
            if s > 0 and abs(z + 4) < 9 or s > 0 and 14 < z < 30:
                continue
            gedung(m, KT + V(s * 18.6, 0.1, z), 9.0, 11 + 5 * (j * 7 % 5), 9.6, (JUBAH_BIRU, BATA, JUBAH_ABU, UNGU, NAVY)[(j + (s > 0)) % 5], j + 40 * (s > 0))
        for z in np.arange(-64, 70, 16.0):
            q = KT + V(s * 8.6, 0, z)
            m.rod(q, q + V(0, 5.2, 0), 0.09, CAT, ARANG, 8)
            bola(m, q + V(0, 5.4, 0), 0.36, PIJAR, garis=0.03, v=3, n=13, b=9)
    kotak(m, KT + V(18.6, 4.5, -2.6), (9.0, 9.0, 13.0), CAT, BATA, garis=0.07)            # rumah pemesan
    kotak(m, KT + V(18.6, 9.2, -2.6), (9.6, 0.5, 13.6), CAT, KREM, garis=0.05)
    for z in (-6.2, 2.4):
        for y in (2.6, 6.6):
            kotak(m, KT + V(14.02, y, z), (0.2, 1.9, 1.8), CAT, KREM, garis=0.03)
            m.box(KT + V(13.95, y, z), (0.2, 1.6, 1.5), KACA, 1)
    kotak(m, KT + V(13.6, 0.22, -2.0), (1.4, 0.30, 3.4), BATU, 0, garis=0.04)
    o = KT + V(18.6, 0, 22.0)                                                  # kedai pizza
    kotak(m, o + V(0, 3.6, 0), (9.0, 7.2, 13.0), CAT, KREM, garis=0.07)
    kotak(m, o + V(-4.55, 2.35, 0), (0.25, 3.3, 10.4), CAT, MERAH, garis=0.04)
    m.box(o + V(-4.66, 2.35, 0), (0.2, 2.9, 10.0), KACA, 1)
    for j in range(13):
        q = np.array([[[-4.6, 4.75, -6.2 + 0.95 * j], [-4.6, 4.75, -5.25 + 0.95 * j]], [[-6.7, 3.85, -6.2 + 0.95 * j], [-6.7, 3.85, -5.25 + 0.95 * j]]]) + o
        for d in (1, -1):
            m.add(q if d > 0 else q[:, ::-1], CAT, MERAH if j % 2 else KERTAS, np.broadcast_to(V(-0.4 * 1, 0.9, 0) * d, q.shape))
    kotak(m, o + V(-4.75, 6.05, 0), (0.35, 2.0, 7.2), CAT, HIJAU, garis=0.05)
    papan_teks(m, o + V(-5.0, 6.05, 0), 1.5, "PIZZA", rot(-pi / 2), 0.16)
    # kantor dewa di atas awan
    putar(m, KD - V(0, 0, 0), [15.5, 16, 16, 0.02], [-1.2, -0.7, -0.02, 0.0], BATU, 3, garis=0, n=49)
    for j in range(18):
        a = 2 * pi * j / 18
        awan(m, KD + V(17.5 * sin(a), -1.2 + 0.5 * sin(3 * j), 17.5 * cos(a)), 3.4, j)
    for x, z in ((-8.5, -8), (8.5, -8), (-11, 0), (11, 0)):
        c = KD + V(x, 0, z)
        putar(m, c, [1.35, 1.35, 1.0, 0.85, 0.85, 1.0, 1.4, 1.4, 0.02], [0, 0.6, 0.9, 1.2, 9.5, 9.8, 10.2, 10.8, 10.81], BATU, 0, garis=0.05, n=17)
    # pulau kastel kecil dan pulau kilas balik
    pulau(m, PK, 24, 12, 0)
    for j, (x, z) in enumerate(((-15, 9), (15, 10), (-17, -7))):
        pohon(m, PK + V(x, 0, z), 5.0, j + 9)
    pulau(m, KB, 20, 15, 0)
    rumah_kota(m, KB + V(-9.5, 0, -8), 0.5, 6.0, 5.4, 4.4, 3, 1, 4)
    rumah_kota(m, KB + V(10, 0, -9), -0.5, 6.0, 5.4, 4.6, 5, 2, 9)
    for j, (x, z) in enumerate(((-3, -14), (4.5, -15), (-15, 2), (15.5, 1))):
        pohon(m, KB + V(x, 0, z), 5.2, j + 15)
    pulau(m, KB + V(0, 0, 130), 5.2, 17, 1)
    for j in range(14):
        a = 2 * pi * j / 14
        q = KB + V((11 + 5 * (j % 3)) * sin(a), 2.5 * sin(2.3 * j), 130 + (11 + 5 * (j % 3)) * cos(a))
        kotak(m, q, V(1.8, 1.3, 1.6) * (0.6 + 0.2 * (j % 4)), BATU, 0, rot(j) @ tilt(0.8 * j), 0.05)


# ------------------------------------------------------------ alat tokoh
def tapak(p0, arah, s, L, yaw=0.0):
    """Telapak yang benar-benar melangkah: s = jarak tempuh, L = panjang langkah. Kaki yang menapak tidak bergeser."""
    arah = np.asarray(arah, float)
    return steps(s / L, lambda j, d: p0 + arah * (j + 0.5) * L + rot(yaw) @ V(0.17 * d, 0, 0))


def kurir(m, T, o, yaw=0.0, bawa="depan", buka=0.0, ada=range(8), tangan=None, helm=True, rendah=0.0, **a):
    """Pengantar pizza. bawa: depan = dua tangan, atas = di atas telapak kiri seperti pelayan, None = tanpa kotak."""
    A = rot(yaw)
    if bawa == "depan":
        tangan = tangan or [(-0.50, 1.40, 0.66), (0.50, 1.40, 0.66)]
        c, R, s = o + A @ V(0, 1.52 + a.get("bob", 0) * 0.5, 0.98), A, 0.88
    elif bawa == "atas":
        tangan = tangan or [None, None]
        tangan = [(-1.16, 2.18 - 0.85 * rendah, 0.28 - 0.25 * rendah), tangan[1]]
        c, R, s = o + A @ V(-1.20, 2.33 - 0.85 * rendah + a.get("bob", 0) * 0.9, 0.30 - 0.25 * rendah), A @ roll(0.05 * sin(6 * T)), 0.86
    k, H = tokoh(m, T, "kurir", o, yaw, tangan, baju=None if helm else "tanpa_helm", **a)
    if bawa:
        kotak_pizza(m, c, R, s, buka, ada)
        return k, H, c
    return k, H, None


def pedang_(m, a, D, L=2.1, karat=0.0, utuh=1.0, s=1.0, benih=3):
    """Pedang; utuh < 1 = bilahnya pecah berserakan dan sedang menyatu lagi."""
    a, D = np.asarray(a, float), unit(np.asarray(D, float))
    A = align(D)
    m.rod(a - 0.24 * D * s, a + 0.18 * D * s, 0.055 * s, CAT, COKELAT, 9)
    bola(m, a - 0.28 * D * s, 0.085 * s, CAT, garis=0.018, v=KUNING, n=11, b=8)
    kotak(m, a + 0.22 * D * s, s * V(0.62, 0.10, 0.14), CAT, KUNING, A, 0.02)
    k, v = (CAT, GENTENG) if karat > 0.5 else (151, 0)
    if utuh > 0.985:
        putar(m, a + 0.26 * D * s, s * np.array([0.02, 0.135, 0.14, 0.115, 0.01]), s * np.array([0, 0.02, 0.9 * L * 0.5, 0.82 * L, L]), k, v, A, 0.24, 0.020 * s, 5)
        if karat > 0.5:
            for j in range(7):
                bola(m, a + D * s * (0.4 + 0.22 * j) + A @ V(0.05 * sin(3 * j), 0, 0.035), 0.045 * s, CAT, garis=0, v=JINGGA, n=7, b=5)
    else:
        t = [a + D * s * (0.26 + L * (j + 0.5) / 9) for j in range(9)]
        susun(m, t, utuh, benih, lambda j, q, R: segi(m, q + s * np.array([[-0.13, -0.13, 0], [0.13, -0.11, 0], [0.12 - 0.012 * j, 0.13, 0], [-0.12, 0.12, 0]]) @ (R @ A if utuh < 0.9 else A).T, k, v, 0.014), 2.6 * s, 1.6 * s)


def ke(w, o, yaw=0.0, s=SR):
    return rot(yaw).T @ (np.asarray(w, float) - o) / s


def singgasana(m, c, yaw=0.0, utuh=1.0):
    A = rot(yaw)
    B = [((0, 0.9, 0), (3.2, 1.8, 2.6)), ((0, 3.9, -1.15), (3.2, 4.4, 0.7)), ((-1.55, 2.3, 0.1), (0.5, 1.1, 2.4)), ((1.55, 2.3, 0.1), (0.5, 1.1, 2.4)), ((-1.1, 6.7, -1.15), (0.5, 1.7, 0.5)), ((0, 7.1, -1.15), (0.6, 2.4, 0.55)), ((1.1, 6.7, -1.15), (0.5, 1.7, 0.5))]
    for p, u in B:
        if utuh > 0.985:
            kotak(m, c + A @ V(*p), u, KACA_H, 0.3, A, 0.05)
    if utuh > 0.985:
        kotak(m, c + A @ V(0, 1.9, 0.12), (2.5, 0.26, 2.1), CAT, MAGENTA, A, 0.03)
    else:
        P = [(np.array(p) + np.array(u) * V(i, j, k) * 0.25, np.array(u) * 0.5) for p, u in B for i in (-1, 1) for j in (-1, 1) for k in ((-1, 1) if u[2] > 1 else (0,))]
        susun(m, [c + A @ p for p, _ in P], utuh, 8, lambda j, q, R: kotak(m, V(q[0], max(0.25, q[1]), q[2]), P[j][1], KACA_H, 0.5, R @ A, 0.03), 3.2, 5.5)


# ------------------------------------------------------------ 1. pembuka
def hadap(m, T):
    suasana(m, T, CZ + V(-1, 4, -4), 0.12)
    singgasana(m, CZ + V(6.5, 0, 9.0), pi)
    dinding(m, 1.0)
    o = CZ + V(1.0, 0, 0.4)
    k = raja_kaca(m, T, o, pi + 0.05, 3.7, [V(-0.95, 1.55 + 0.03 * sin(3 * T), 0.75), V(0.98, 1.50, 0.70)], noleh=0.05, dongak=-0.42, lean=0.22, buka=0.5 + 0.3 * sin(5 * T))
    kurir(m, T, CZ + V(-0.55, 0, -6.2), pi - 0.12, "depan", turn=0.05, nod=0.02, id="k1", rasa=dict(mata=1.15, alis=0.7, senyum=-0.25, lirik=(-0.55, 0.75), buka=0.10))


# ------------------------------------------------------------ 2. panggilan
PINTU = KT + V(13.98, 0.35, -2.0)


def pintu(m, buka):
    kotak(m, PINTU + V(0.02, 1.85, 0), (0.14, 3.9, 2.3), CAT, KREM, garis=0.03)
    m.box(PINTU + V(-0.06, 1.85, 0), (0.10, 3.6, 1.95), HITAM if buka > 0.05 else CAT, 0)
    if buka > 0.05:
        m.box(PINTU + V(-0.08, 1.85, 0), (0.10, 3.55, 1.9), PIJAR, 3)
    h = PINTU + V(-0.16, 1.85, 0.97)
    A = rot(-1.9 * buka)
    kotak(m, h + A @ V(0, 0, -0.97), (0.12, 3.6, 1.94), CAT, TOSCA, A, 0.03)
    bola(m, h + A @ V(-0.12, -0.1, -1.7), 0.08, CAT, garis=0.015, v=KUNING, n=9, b=7)


def skuter_parkir(m):
    skuter(m, KT + V(6.4, 0, 2.6), 0.15, 1.15)


def panggil(m, T):
    suasana(m, T, KT + V(11.0, 4, -5), 0.11 + 0.0 * ease(2.05, 2.4, T))
    naik = 0.9 * max(0.0, T - 2.42) ** 2.0 + 0.5 * max(0.0, T - 2.42)
    c = KT + V(11.4, 0.13 + naik, -2.0)
    pintu(m, ease(3.05, 3.5, T))
    skuter_parkir(m)
    tiang_cahaya(m, KT + V(11.4, 0.13, -2.0), 1.35, T, ease(2.0, 2.35, T))
    t = max(0.0, T - 2.42)
    tekan = ease(1.55, 1.75, T) * (1 - ease(1.95, 2.10, T))
    if T <= 2.42:
        kurir(m, T, c, pi / 2, "depan", tangan=[(-0.50, 1.40, 0.66), (0.50, 1.40 + 0.55 * tekan, 0.66 + 0.45 * tekan)], turn=0.35 * ease(1.95, 2.2, T), nod=-0.45 * ease(2.02, 2.3, T), id="k2", rasa=dict(senyum=0.45 * (1 - ease(1.95, 2.1, T)), mata=1.0 + 0.4 * ease(2.0, 2.2, T), alis=0.8 * ease(2.0, 2.2, T), buka=0.5 * ease(2.1, 2.3, T)))
    else:
        g = 0.35 * sin(9 * t)
        kaki = [(c + rot(pi / 2) @ V(0.20 * d, 0.10 + 0.22 * (0.5 + 0.5 * sin(10 * t + 1.6 * d)), 0.42 * sin(10 * t + 1.6 * d)), None) for d in (-1, 1)]
        kurir(m, T, c, pi / 2 + 0.9 * t, "depan", feet=kaki, bank=0.10 * sin(7 * t), turn=0.3, nod=0.35, id="k2b", rasa=dict(mata=1.5, alis=1.0, buka=0.75, senyum=-0.3, lirik=(0.2, -0.8)))
    if T > 3.15:                                                               # pemesan membuka pintu
        u = ease(3.35, 3.8, T)
        tokoh(m, T, "anak", PINTU + V(-0.9 * u + 0.1, -0.05, 0.0), -pi / 2, feet=tapak(PINTU + V(0.1, -0.05, 0), (-1, 0, 0), 0.9 * u, 0.45, -pi / 2), tangan=[(-0.45, 1.25 + 0.5 * u, 0.62 * u + 0.1), (0.45, 1.25 + 0.5 * u, 0.62 * u + 0.1)], nod=-0.55 * ease(3.7, 4.1, T), id="pm", rasa=dict(mata=1.3, alis=0.8, buka=0.35 * ease(3.7, 4.0, T), senyum=0.5 * (1 - ease(3.7, 3.9, T)), lirik=(0, 0.8 * u)))


# ------------------------------------------------------------ 3. kantor dewa
DW, KK, K2 = KD + V(-0.9, 0.30, -1.9), KD + V(1.25, 0, 2.5), KD + V(0.75, 0, 1.40)


def kantor(m, T):
    c = KD + V(-0.4, 0, -0.2)
    kotak(m, c + V(0, 1.28, 0), (4.4, 0.20, 1.7), 44, 0.85, garis=0.04)
    for x in (-1.75, 1.75):
        kotak(m, c + V(x, 0.62, 0), (0.75, 1.24, 1.4), 44, 0.55, garis=0.035)
    r = np.random.default_rng(3).random((3, 60))
    for i, (x, z, n) in enumerate(((-1.75, 0.1, 8), (3.4, -2.6, 26))):      # tumpukan berkas
        for j in range(n):
            kotak(m, c + V(x + 0.10 * (r[0, j + 20 * i] - 0.5), 1.41 * (i == 0) + 0.03 + 0.075 * j, z + 0.10 * (r[1, j + 20 * i] - 0.5)), (0.80, 0.06, 0.60), CAT, KERTAS if j % 4 else KREM, rot(0.5 * (r[2, j + 20 * i] - 0.5)), 0.012)
    for j in range(5):                                                         # berkas yang melayang
        a = 0.5 * T + 1.3 * j
        q = KD + V(5.2 * sin(a), 4.4 + 0.8 * sin(1.7 * a), -4.0 + 2.2 * cos(a))
        kotak(m, q, (0.8, 0.03, 1.05), CAT, KERTAS, rot(a) @ tilt(0.4 * sin(2 * a)), 0.015)


def potret(m, T, c, yaw):
    """Foto pahlawan sebelumnya di papan."""
    A = rot(yaw)
    P = lambda x, y, z: c + A @ V(x, y, z)
    for x in (-0.75, 0.75):
        m.rod(P(x, 0, -0.35), P(0.72 * x, 2.6, -0.05), 0.06, 44, 0.5, 8)
    kotak(m, P(0, 2.45, 0), (1.95, 2.5, 0.12), CAT, KUNING, A, 0.04)
    m.box(P(0, 2.45, 0.05), (1.66, 2.2, 0.10), CAT, LANGIT, A)
    tokoh(m, 0.6, "dulu", P(0, 1.42, 0.24), yaw, [(-0.62, 1.12, 0.10), (0.78, 2.35, 0.10)], skala=0.60, baju="muda", id="ft", rasa=dict(senyum=0.9, mata=1.0))


def dewi(m, T, rasa=None, tangan=None, papan_=True, **a):
    c = DW + V(0, 0.10 * sin(1.6 * T), 0)
    k, H = tokoh(m, T, "dewi", c, 0.42, tangan or [(-0.55, 1.62, 0.55), (0.45, 1.66, 0.62)], id="dw", feet=[(c + rot(0.42) @ V(0.17 * d, 0.02, 0.0), None) for d in (-1, 1)], rasa=rasa or dict(mata=0.62, senyum=-0.05), **a)
    if papan_:                                                                 # papan daftar
        kotak(m, c + rot(0.42) @ V(-0.10, 1.78, 0.78), (0.72, 0.95, 0.05), CAT, COKELAT, rot(0.42) @ tilt(-0.75), 0.02)
        m.box(c + rot(0.42) @ V(-0.10, 1.80, 0.755), (0.60, 0.80, 0.05), CAT, KERTAS, rot(0.42) @ tilt(-0.75))
    return k, H


def dewa(m, T):
    suasana(m, T)
    kantor(m, T)
    potret(m, T, KD + V(-3.5, 0.25, -2.9), 0.45)
    b = 0.5 if any(a < T < b for a, b in ((5.98, 6.85), (7.13, 8.2), (8.57, 9.8))) else 0.0
    tunjuk = ease(8.45, 8.75, T)
    dewi(m, T, dict(mata=0.60, senyum=-0.05, buka=b * (0.6 + 0.4 * sin(21 * T)), alis=0.4 * denyut(6.4, 7.0, T)), tangan=[tuple(lerp(V(-0.55, 1.62, 0.55), V(-1.15, 2.05, 0.10), tunjuk)), (0.45, 1.66, 0.62)], papan_=tunjuk < 0.5, turn=-0.45 * tunjuk, nod=0.12 * (1 - tunjuk))
    jatuh_ = max(0.0, 1 - (T - 5.0) / 0.35)
    kurir(m, T, KK + V(0, 2.5 * jatuh_, 0), pi + 0.42, "depan", turn=0.5 * tunjuk, id="k3a" if jatuh_ > 0 else "k3", feet=[(KK + V(0.19 * d, 2.5 * jatuh_ + 0.12 + 0.15 * (d > 0), 0.12 * d), None) for d in (-1, 1)] if jatuh_ > 0 else None, rasa=dict(mata=1.2, alis=0.6))


def jawab(m, T):
    suasana(m, T)
    kantor(m, T)
    b = 0.55 if 10.66 < T < 11.6 else 0.0
    angkat = ease(10.6, 10.95, T)
    dewi(m, T)
    o = KK
    A = rot(pi + 0.42)
    kurir(m, T, o, pi + 0.42, "depan", nod=-0.05, turn=0.10 * sin(1.5 * T), id="k4", rasa=dict(mata=1.05, alis=0.5 * denyut(10.2, 12, T), buka=b * (0.6 + 0.4 * sin(23 * T)), senyum=0.15, lirik=(0.3, 0.2)))


def iris(m, T):
    suasana(m, T)
    kantor(m, T)
    ambil, gigit = ease(12.25, 12.65, T), ease(13.0, 13.25, T)
    c = DW + V(0, 0.10 * sin(1.6 * T), 0)
    A = rot(0.42)
    maju = V(0.45, 0.20, 0.70) * ease(12.0, 12.35, T) * (1 - ease(12.75, 13.1, T))
    kx = A.T @ (K2 + rot(pi + 0.42) @ V(0, 1.70, 1.05) - c - maju)
    tg = lerp(lerp(V(0.45, 1.66, 0.62), kx, ambil), V(0.18, 2.30, 0.66), ease(12.7, 13.05, T))
    kunyah = 0.35 * abs(sin(13 * T)) if T > 13.25 else 0.7 * denyut(12.95, 13.3, T)
    b = 0.45 if 13.32 < T < 14.2 else 0
    k, H = tokoh(m, T, "dewi", c + maju, 0.42, [(-0.55, 1.62, 0.55), tuple(tg)], id="dw", feet=[(c + maju + A @ V(0.17 * d, 0.02, 0.0), None) for d in (-1, 1)], lean=0.10 * denyut(12.0, 13.0, T), rasa=dict(mata=0.62, senyum=0.25 * ease(13.3, 13.6, T), buka=max(kunyah, b)))
    if T > 12.55 and T < 13.95:
        irisan(m, c + maju + A @ (V(*tg) + V(-0.02, 0.10, -0.12 + 0.18 * gigit)), A @ tilt(-0.25 - 0.4 * gigit), 0.92)
    kurir(m, T, K2, pi + 0.42, "depan", 0.95 * ease(11.95, 12.3, T), range(8) if T < 12.5 else range(1, 8), id="k5", nod=0.15, rasa=dict(mata=1.25, alis=0.8 * ease(12.4, 12.7, T), senyum=-0.2))


def skill(m, T):
    suasana(m, T, KD + V(0.6, 2.4, 1.0), 0.16 * denyut(14.9, 16.4, T) + 0.18 * denyut(17.1, 19.0, T))
    kantor(m, T)
    tuding = ease(14.7, 15.0, T) * (1 - ease(15.9, 16.3, T))
    minum = ease(18.75, 19.15, T)
    ck = KD + V(0.95, 1.40, 0.15)                                              # cangkir di tepi meja
    tg = lerp(V(0.45, 1.66, 0.62), V(0.75, 2.10, 1.05), tuding)
    dewi(m, T, dict(mata=0.62 + 0.3 * tuding, senyum=0.2), tangan=[(-0.55, 1.62, 0.55), tuple(tg)], turn=0.15)
    a = DW + V(0, 0.1 * sin(1.6 * T), 0) + rot(0.42) @ V(*tg)
    o = KD + V(1.45, 0, 1.75)
    yaw = pi + 0.30
    A = rot(yaw)
    lihat = ease(15.5, 15.9, T) * (1 - ease(16.5, 16.8, T))
    sentuh = ease(16.75, 17.15, T) * (1 - ease(18.4, 18.8, T))
    kanan = lerp(lerp(V(0.62, 1.60, 0.62), V(0.42, 2.10, 0.80), lihat), rot(yaw).T @ (ck + V(0.05, 0.42, 0.14) - o), sentuh)
    kiri = V(-0.72, 2.42, 0.16)
    kurir(m, T, o, yaw, "atas", tangan=[None, tuple(kanan)], id="k6", nod=0.25 * (lihat + sentuh), turn=0.10, rasa=dict(mata=1.0 + 0.35 * (lihat + denyut(17.4, 19.2, T)), alis=0.7 * (lihat + denyut(17.4, 19.2, T)), buka=0.35 * denyut(17.6, 19.0, T), senyum=0.5 * ease(18.0, 18.4, T)))
    w = o + A @ kanan
    if 14.85 < T < 16.2:                                                       # skill mengalir ke tangannya
        u = np.linspace(0, 1, 36)
        q = lerp(a, w, (u[:, None] + 1.7 * T) % 1) + 0.16 * np.stack((np.sin(17 * u + 9 * T), np.cos(15 * u + 8 * T), np.sin(13 * u)), 1)
        bara(m, q, 0.055 * denyut(14.85, 16.2, T), 5)
    pulih(m, T, w, 0.42, 0.9 * max(denyut(15.1, 17.0, T), 0.0), 1, 26, False)
    utuh = ease(17.15, 18.25, T)
    P = [V(0.17 * sin(t), 0.12 + 0.17 * j, 0.17 * cos(t)) for j in range(2) for t in np.arange(6) * pi / 3]
    if utuh > 0.985:
        putar(m, ck, [0.02, 0.16, 0.18, 0.19, 0.17, 0.155, 0.02], [0, 0.0, 0.04, 0.40, 0.40, 0.30, 0.29], CAT, MERAH, garis=0.020, n=19)
        for t0, t1 in zip(np.linspace(-1.2, 1.2, 7), np.linspace(-0.8, 1.6, 7)):
            m.rod(ck + V(0.17 + 0.13 * cos(t0), 0.21 + 0.13 * sin(t0), 0), ck + V(0.17 + 0.13 * cos(t1), 0.21 + 0.13 * sin(t1), 0), 0.028, CAT, MERAH, 7)
        for j in range(3):
            u = (0.8 * T + j / 3) % 1
            m.air.emit(ck + V(0.05 * sin(5 * u + j), 0.45 + 0.6 * u, 0), 0.07 + 0.12 * u, 0.35 * (1 - u), 2, j / 3)
    else:
        susun(m, [ck + p for p in P], utuh, 6, lambda j, q, R: segi(m, V(q[0], max(ck[1] + 0.03, q[1]), q[2]) + 0.105 * np.array([[-0.8, -0.8, 0], [0.8, -0.7, 0], [0.75, 0.8, 0], [-0.8, 0.7, 0]]) @ (rot(j * pi / 3) if utuh > 0.8 else R).T, CAT, MERAH, 0.012), 0.55, 0.3)
    pulih(m, T, ck + V(0, 0.25, 0), 0.62, denyut(17.05, 18.9, T), 2, 34)


# ------------------------------------------------------------ 4. mendarat di desa
WARGA = (("ratu", -3.6, 1.9), ("pandai", 3.7, 1.2), ("kakek", 2.6, 3.4), ("anak", -1.7, 3.6), ("dewi", 99, 99))


def warga(m, T, kaget, condong, tanpa=(), rasa=None):
    for j, (n, x, z) in enumerate(WARGA[:4]):
        if n in tanpa:
            continue
        yaw = float(np.arctan2(-x, -z))
        sk = 0.72 if n == "anak" else 1.0
        tokoh(m, T, n, V(x, 0, z), yaw, [(-0.5, 1.45 + 0.75 * kaget, 0.25 + 0.2 * kaget), (0.5, 1.45 + 0.75 * kaget, 0.25 + 0.2 * kaget)], lean=0.10 * condong - 0.10 * kaget, turn=0.10 * sin(2 * T + j), skala=sk, id="w" + n, rasa=rasa or dict(mata=1.15 + 0.3 * kaget, alis=0.6, buka=0.5 * kaget, senyum=0.05))


def mendarat(m, T):
    suasana(m, T)
    y = max(0.0, 34 * (20.72 - T)) if T < 20.72 else 0.0
    t = T - 20.72
    kaget = denyut(20.6, 22.0, T)
    warga(m, T, kaget, ease(22.6, 23.4, T))
    tokoh(m, T, "ksatria", V(-3.0, 0, -1.6), 1.0, [(-0.5, 1.45, 0.3), (0.5, 1.45, 0.3)], id="wks", rasa=dict(mata=1.2, alis=0.7))
    lentur = max(0.0, 1 - 4.5 * abs(t - 0.12)) if t > -0.1 else 0
    buka = 0.95 * ease(22.3, 22.8, T)
    if y > 0:
        c = V(0, y, 0)
        kurir(m, T, c, 0.0, "depan", feet=[(c + V(0.25 * d, 0.1 + 0.3 * (d > 0), 0.2 * d), None) for d in (-1, 1)], id="k7a", rasa=dict(mata=1.5, alis=1.0, buka=0.9))
        tiang_cahaya(m, V(0, 0, 0), 1.2, T, 1.0)
    else:
        kurir(m, T, V(0, 0, 0), 0.0, "depan", buka, range(1, 8), bob=-0.55 * lentur, lean=0.15 * lentur, turn=0.4 * sin(1.7 * (T - 21)) * ease(21.2, 21.6, T) * (1 - ease(22.6, 22.9, T)), id="k7", rasa=dict(mata=1.2, alis=0.5, senyum=0.3 * ease(22.3, 22.7, T) - 0.1, buka=0.1))
        tiang_cahaya(m, V(0, 0, 0), 1.2, T, 1 - ease(20.75, 21.1, T))
        debu(m, V(0, 0, 0), t, 3.4, 12, 1.0)
    if buka > 0.5:
        for j in range(4):
            u = (0.55 * T + j / 4) % 1
            m.air.emit(V(0.25 * sin(4 * u + 2 * j), 1.75 + 1.2 * u, 0.98), 0.12 + 0.25 * u, 0.30 * (1 - u), 2, j / 4)


def dipakai(m, T):
    """Seorang ksatria memakai pizza sebagai topi."""
    suasana(m, T)
    warga(m, T, 0.0, 0.0, rasa=dict(mata=1.0, tawa=0.6 * ease(25.6, 25.8, T), senyum=0.5, buka=0.2))
    o = V(0.2, 0, 0.4)
    bangga = ease(25.25, 25.6, T)
    tg = [tuple(lerp(V(-0.62, 3.25, 0.15), V(-0.72, 1.20, 0.10), bangga)), tuple(lerp(V(0.62, 3.25, 0.15), V(0.72, 1.20, 0.10), bangga))]
    k, H = tokoh(m, T, "ksatria", o, 0.15, tg, lean=-0.06 * bangga, nod=-0.10 * bangga, turn=0.25 * sin(2.6 * T) * bangga, id="ks", rasa=dict(mata=1.0, senyum=0.8 * bangga, alis=0.7, buka=0.2 * bangga))
    c = k + H @ V(0, 0.50 + 0.35 * (1 - ease(24.95, 25.10, T)), 0.02)
    Hp = H @ tilt(0.42)
    pizza(m, c, Hp, 1.55, range(1, 8))
    for j in range(5):                                                         # keju meleleh
        a = -1.0 + 0.5 * j
        L = (0.10 + 0.22 * (j * 3 % 5) / 5) * (0.4 + 0.6 * ease(25.0, 26.2, T))
        q = c + Hp @ V(0.72 * sin(a), 0.0, 0.72 * cos(a))
        m.rod(q, q - V(0, L, 0), 0.045, KEJU, 0, 8)
        m.rod(q, q - V(0, L, 0), 0.062, 3, 0, 8)
        bola(m, q - V(0, L, 0), 0.055, KEJU, garis=0.014, n=11, b=8)
    kurir(m, T, V(2.35, 0, -0.9), -0.45, "depan", 0.95, (), turn=-0.35, id="k8", rasa=dict(mata=0.75, senyum=-0.5, alis=0.1, lirik=(-0.8, 0.1))) if False else tokoh(m, T, "kurir", V(2.45, 0, -0.9), -0.55, [(-0.45, 1.40, 0.4), (0.22, 2.32, 0.60)], id="k8", nod=0.18, rasa=dict(mata=0.55, senyum=-0.5, sedih=0.4, lirik=(-0.8, 0.0)))


# ------------------------------------------------------------ 5. dunia yang rusak
def rusak(m, T):
    suasana(m, T)
    r = np.random.default_rng(31).random((6, 46))                              # reruntuhan melayang di jalur kamera
    for j in range(46):
        c = V((r[0, j] - 0.5) * 60, -8 + 34 * r[1, j] + 0.8 * sin(0.7 * T + j), 110 + 190 * r[2, j])
        if np.linalg.norm(c - m.eye) > 7:
            kotak(m, c, (0.8 + 2.6 * r[3, j]) * V(1, 0.7 + 0.4 * r[4, j], 0.9), BATU, 0, rot(0.4 * T + j) @ tilt(0.3 * T + 2 * j), 0.05)
    bulan(m, V(-52, 66, 330), 26, 0.0, V(-10, 20, 150), T)


def menara_balok(c, n=9, r=2.3, lapis=11, h=1.15):
    p, u, a = [], [], []
    for i in range(lapis):
        for j in range(n):
            t = 2 * pi * (j + 0.5 * (i % 2)) / n
            p.append(c + V(r * sin(t), h * (i + 0.5), r * cos(t)))
            a.append(t)
            u.append(V(2.15 * r * sin(pi / n), h * 0.96, 0.85))
        if i == lapis - 1:
            for j in range(0, n, 2):
                t = 2 * pi * (j + 0.5 * (i % 2)) / n
                p.append(c + V(r * sin(t), h * (i + 1.5), r * cos(t)))
                a.append(t)
                u.append(V(1.9 * r * sin(pi / n), h * 0.96, 0.85))
    return np.array(p), np.array(u), np.array(a)


def hancur(m, P, t, pusat, laju, benih, warna=0, bahan=None):
    """Susunan balok meledak menjauhi pusat setelah t = 0."""
    p, u, a = P
    r = np.random.default_rng(benih).random((4, len(p)))
    for j in range(len(p)):
        x = max(0.0, t - 0.035 * np.linalg.norm(p[j] - pusat) * 0.5)
        v = unit(p[j] - pusat + V(0, 1.2, 0)) * laju * (0.5 + 0.9 * r[0, j])
        q = p[j] + v * x - V(0, 9.5 * x * x, 0)
        if q[1] < -20 or np.linalg.norm(q - m.eye) < 2:
            continue
        kotak(m, q, u[j], *(bahan or (BATU, warna)), rot(a[j] + 5 * x * (r[1, j] - 0.5)) @ tilt(8 * x * (r[2, j] - 0.4)) @ roll(6 * x * (r[3, j] - 0.5)), 0.045)


def raja_jalan(m, T, o, yaw, v, s=SR, t0=0.0, **a):
    """Raja Iblis berjalan; v = laju."""
    L = 0.62 * s
    f = v * (T - t0) / L
    A = rot(yaw)
    kaki = [((A.T @ (k_[0] - o)) * V(1, 1.4, 1)) / s for k_ in steps(f, lambda j, d: o + A @ V(0.24 * d * s, 0, (j + 0.5) * L - v * (T - t0)))]
    return raja_kaca(m, T, o, yaw, s, kaki=kaki, bob=0.03 * abs(sin(pi * f)), **a)


KS = PK + V(0, 0, -3)
MENARA_K = [menara_balok(KS + V(x, 0, z), n, r, l) for x, z, n, r, l in ((-6.0, -2, 9, 2.0, 9), (0.2, -4.5, 10, 2.7, 13), (6.2, -2, 9, 2.0, 10))]


def kastel(m, T):
    suasana(m, T)
    kena = 31.46
    o = PK + V(4.4, 0, 6.6 - 0.0)
    x = min(1.0, max(0.0, (T - 29.35) / 1.75))
    o = PK + V(9.5 - 5.0 * x, 0, 9.5 - 4.2 * x)
    yaw = float(np.arctan2(KS[0] - o[0] + 0.5, KS[2] - 4.0 - o[2]))
    tunjuk = ease(31.05, 31.42, T)
    a = dict(tangan=[V(-0.60, 0.88, 0.25), lerp(V(0.62, 0.88, 0.25), V(0.18, 1.35, 1.02), tunjuk)], dongak=0.12 + 0.1 * ease(31.6, 32, T), buka=0.4 * denyut(31.3, 32.3, T))
    if x < 1:
        raja_jalan(m, T, o, yaw, 6.53 / 1.75, t0=29.35, **a)
    else:
        raja_kaca(m, T, o, yaw, SR, **a)
    for j, P in enumerate(MENARA_K):
        hancur(m, P, T - kena - 0.05 * abs(j - 1), KS + V(1.0, 4, 2.0), 13.0, 40 + j, 0)
        if T < kena + 0.05 * abs(j - 1):
            c = KS + V((-6.0, 0.2, 6.2)[j], 0, (-2, -4.5, -2)[j])
            h = (9, 13, 10)[j] * 1.15
            putar(m, c, [2.9 + 0.5 * (j == 1), 1.6, 0.04], [h + 1.0, h + 3.2, h + 6.5], ATAP_, (MERAH, JUBAH_BIRU, MERAH)[j], garis=0.06, n=13)
    kaca_pecah(m, KS + V(1.0, 5, 0.5), T - kena, 60, 17, 5, 1.1, umur=1.4)
    debu(m, KS, T - kena, 11, 16, 1.5, 0.4)


GN = PK + V(-2, 0, -4)


@lru_cache(None)
def balok_gunung():
    p, u, a = [], [], []
    r = np.random.default_rng(6)
    for i in range(9):
        R_ = 8.4 * (1 - i / 9.3)
        n = max(3, int(2 * pi * R_ / 2.9))
        for j in range(n):
            t = 2 * pi * (j + 0.5 * (i % 2)) / n
            p.append(GN + V(R_ * 0.80 * sin(t), 1.75 * (i + 0.4), R_ * 0.80 * cos(t)))
            u.append(V(3.4, 2.3, 3.0) * (0.85 + 0.35 * r.random()))
            a.append(t + 0.4 * r.random())
    return np.array(p), np.array(u), np.array(a)


def gunung(m, T):
    suasana(m, T)
    kena = 32.46
    p, u, a = balok_gunung()
    r = np.random.default_rng(9).random((4, len(p)))
    for j in range(len(p)):
        t = max(0.0, T - kena - 0.06 * r[0, j] - 0.010 * max(0.0, 14 - p[j][1]))
        q = p[j] + V((p[j][0] - GN[0]) * 1.2 * t, -13.0 * t * t, (p[j][2] - GN[2]) * 1.2 * t)
        if q[1] < 0.6 and p[j][1] > 0.6:
            q[1] = 0.6
        kotak(m, q, u[j], CAT, KERTAS if p[j][1] > 11 else (ABU, JUBAH_ABU, PERAK)[j % 3], rot(a[j] + 3 * t * (r[1, j] - 0.5)) @ tilt(0.25 + 4 * min(t, 0.5) * (r[2, j] - 0.4)), 0.06)
    kaget = ease(kena + 0.12, kena + 0.3, T)
    o = GN + V(9.6, 0, 6.6)
    sandar = 1 - kaget
    raja_kaca(m, T, o, 0.35, SR, [V(-1.02, 1.42 - 0.25 * kaget, 0.10 - 0.35 * sandar), V(0.55, 0.80, 0.12)], miring=0.20 * sandar - 0.28 * denyut(kena + 0.1, kena + 0.7, T), mata=1.0 if kaget > 0.5 else 0.0, noleh=-0.6 * kaget, dongak=0.05, lirik=(-0.8, 0))
    debu(m, GN, T - kena - 0.1, 14, 18, 1.4, 0.5)
    for j in range(5):
        debu(m, GN + V(7 * sin(1.3 * j), 1, 7 * cos(1.3 * j)), T - kena - 0.25, 5, 7, 1.2, 0.5)


def bulan_tos(m, T):
    """Tos dengan bulan."""
    suasana(m, T)
    kena = 34.78
    r = ease(kena - 0.02, kena + 0.18, T)
    g = 0.5 * denyut(kena, kena + 0.5, T) * sin(60 * T)
    c = BL + V(0.25 * g - 1.2 * ease(kena, kena + 0.7, T), 0, 0)
    bulan(m, c, 11.0, r, m.eye + V(-3, 0, 0), T, 0.9 * ease(kena, kena + 0.9, T))
    u = (T - 33.35) / (kena - 33.35)
    o = lerp(BL + V(21, -30, 13), BL + V(10.5, -7.4, 12.2), max(0.0, min(1.0, u)) ** 0.75) + V(0, 0, 0)
    if T > kena:
        t = T - kena
        o = o + V(5.5 * t, 3.0 * t - 11 * t * t, 0)
    ayun = ease(kena - 0.42, kena, T)
    raja_kaca(m, T, o, pi / 2 + pi + 0.75, SR, [V(-0.8, 1.2, 0.2), lerp(V(0.75, 1.85, -0.35), V(0.10, 1.75, 0.95), ayun)], [V(-0.24, 0.10, -0.25), V(0.24, 0.30, 0.30)], mata=1.0 if u > 0.3 else 0.0, buka=0.7, dongak=0.25, lean=0.12, lirik=(0, 0.4))
    kt = BL + V(3.6, 0.5, 11.0)
    kaca_pecah(m, kt, T - kena, 46, 15, 11, 1.0, (4, 2, 4), 1.4, RATA, KREM, 6)
    percik(m, kt, T - kena, 90, 15, 12, 3, 0.8, 0.20, 3)
    if 0 < T - kena < 0.45:
        kilau(m, kt + 1.5 * unit(m.eye - kt), 4.2 * (1 - (T - kena) / 0.45) ** 0.5, m.eye, 0.3)
    q = np.random.default_rng(14).random((3, 60))
    bara(m, BL + np.stack(((q[0] - 0.5) * 90, (q[1] - 0.5) * 70, -30 - 30 * q[2]), 1), 0.16 * (0.5 + q[2]), 3)


# ------------------------------------------------------------ 6. memperbaiki dunia
def lari_j(T):
    return 20.0 + 10.1 * (T - 35.35)


def jembatan(m, T):
    suasana(m, T)
    z = lari_j(T)
    zs = np.arange(24.0, 62.5, 1.45)
    for sisi in (-1, 0, 1):                                                    # lempeng batu menyusun diri di depan kakinya
        u = np.clip((z + 7.5 - zs) / 6.0, 0, 1)
        susun(m, [V(1.25 * sisi, -0.28 + 0.12 * sin(pi * (a - 24) / 38), a) for a in zs], u, 50 + sisi, lambda j, q, R: kotak(m, q, (1.20, 0.55, 1.38), BATU, 0, R, 0.045) if q[1] > -16 and np.linalg.norm(q - m.eye) > 1.6 else None, 7.5, 12.0)
    for sisi in (-1, 1):
        u = np.clip((z + 5.0 - zs[::2]) / 6.0, 0, 1)
        susun(m, [V(2.15 * sisi, 0.55, a) for a in zs[::2]], u, 60 + sisi, lambda j, q, R: kotak(m, q, (0.45, 1.15, 0.5), BATU, 0, R, 0.04) if np.linalg.norm(q - m.eye) > 1.6 else None, 7.0, 12.0)
    lk = 1.40
    f = (z - 20) / lk
    y = lambda a: 0.12 * sin(pi * (a - 24) / 38) if 24 < a < 62 else 0.0
    c = V(0, y(z), z)
    kaki = steps(f, lambda j, d: V(0.14 * d, y(20 + (j + 0.5) * lk), 20 + (j + 0.5) * lk), contact=0.69)
    ay = cos(pi * f)
    kurir(m, T, c, 0.0, "atas", tangan=[None, (0.60, 1.62 + 0.12 * ay, 0.20 - 0.42 * ay)], feet=kaki, lean=0.18, bob=0.14 * sin(pi * f) ** 2, bank=0.05 * ay, turn=0.12 * sin(2 * T), id="k9", rasa=dict(mata=1.25, alis=0.6, senyum=0.5, buka=0.45))
    for j in range(3):
        a = c + V(0, 0.15, 0.6 + 2.0 * j)
        pulih(m, T + 0.3 * j, a, 1.5, 0.85, 70 + j, 24, False)
    lingkaran_sihir(m, V(0, y(z) + 0.06, z + 0.6), 1.5, T, 0.95, 5, putaran=1.6)


PD = V(-2.2, 0, 72.0)


def pedang(m, T):
    suasana(m, T, PD + V(0, 2, 1), 0.10 * denyut(40.0, 41.6, T))
    baru = T > 40.28
    angkat = ease(40.75, 41.1, T)
    o = PD + V(0.95, 0, -0.35)
    pegang = ease(39.4, 39.75, T)
    a = lerp(PD + V(0, 1.72, 0), o + rot(-0.7) @ V(1.02, 2.50, 0.42), angkat)
    D = unit(lerp(V(0.06, -1, 0.05), V(0.18, 1, 0.12), angkat)) if angkat < 0.02 or angkat > 0.98 else unit(V(1.2 * sin(pi * angkat), -cos(pi * angkat), 0.15))
    A = rot(-0.7)
    kn = A.T @ (a - o)
    kurir(m, T, o, -0.7, "atas", tangan=[None, tuple(lerp(V(0.55, 1.5, 0.3), kn, pegang))], nod=0.20 * (1 - angkat) - 0.15 * angkat, id="k10", rasa=dict(mata=1.1 + 0.2 * angkat, alis=0.6 * angkat, senyum=0.75 * angkat, buka=0.25 * angkat))
    pedang_(m, a, D, 1.75, 0.0 if baru else 1.0)
    pulih(m, T, PD + V(0, 0.9, 0), 0.95, denyut(39.7, 41.1, T), 3, 36)
    if baru:
        t = T - 40.28
        r = np.random.default_rng(4).random((5, 26))
        for j in range(26):                                                    # karat rontok
            if t < 0.9:
                q = PD + V(0.2 * (r[0, j] - 0.5) + 2.4 * (r[1, j] - 0.5) * t, 0.2 + 1.4 * r[2, j] + 1.2 * t - 5 * t * t, 2.4 * (r[3, j] - 0.5) * t)
                if q[1] > 0:
                    kotak(m, q, 0.07 + 0.06 * r[4, j], CAT, GENTENG, rot(9 * t + j) @ tilt(7 * t), 0.01)
        kilau(m, a + D * 1.5 + 0.2 * unit(m.eye - a), 0.95 * denyut(41.0, 41.55, T), m.eye, 0.3)


# naga di kuburannya
NG = V(0, 0, 90.0)


def punggung(kunci, n=40):
    k = np.array(kunci, float)
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(k, axis=0), axis=1))]
    return PchipInterpolator(t / t[-1], k)(np.linspace(0, 1, n))


NAGA_DARAT = punggung([NG + V(*q) for q in ((0, 6.6, -5.2), (0, 6.1, -4.0), (0, 4.6, -2.4), (0, 3.5, 0.2), (0.2, 3.2, 3.6), (1.2, 2.4, 7.2), (3.6, 1.2, 10.4), (7.2, 0.6, 11.8))])


def ruas_tulang():
    """Potongan tulang (a, b, tebal) kerangka utuh."""
    p = NAGA_DARAT
    _, x, y = (lambda t: (t, unit(np.cross(np.broadcast_to(up, t.shape), t)), None))(unit(np.gradient(p, axis=0)))
    t = unit(np.gradient(p, axis=0))
    y = np.cross(t, x)
    r = JARI_NAGA(np.linspace(0, 1, len(p)))
    R = [(p[i], p[i + 1], 0.20 * (1.2 - i / 50)) for i in range(0, 39, 1)]
    for i in range(8, 24, 2):
        for d in (-1, 1):
            a = p[i] + 0.9 * r[i] * d * x[i] - 0.25 * r[i] * y[i]
            R += [(p[i], a, 0.10), (a, p[i] + 0.35 * r[i] * d * x[i] - 1.0 * r[i] * y[i], 0.09)]
    for bahu, siku, tgn, ujung, _ in tulang_naga(p, 0.25):
        R += [(bahu, siku, 0.15), (siku, tgn, 0.12)] + [(tgn, q, 0.08) for q in ujung]
    for i, L in ((12, 1.0), (20, 1.25)):
        for d in (-1, 1):
            a = p[i] + 0.7 * r[i] * d * x[i] - 0.5 * r[i] * y[i]
            q = V(a[0] + 0.5 * d, 0.1, a[2] + 0.4)
            R += [(a, 0.5 * (a + q) + V(0.2 * d, 0, -0.6), 0.16), (0.5 * (a + q) + V(0.2 * d, 0, -0.6), q, 0.13)]
    return R


RUAS = ruas_tulang()


def kaki_naga(m, daging):
    for a, b, t in RUAS[-8:]:
        m.rod(a, b, 0.13 + 0.26 * daging, SISIK, 0, 11)
        m.rod(a, b, 0.17 + 0.26 * daging, 3, 0, 11)
    for j in (-7, -5, -3, -1):
        b = RUAS[j][1]
        for i in (-1, 0, 1):
            tanduk(m, V(b[0], 0.16, b[2]), V(0.5 * i, -0.1, -1), V(0, 0, 0), 0.42, 0.12, TULANG, 4, 7)


SENTUH = 42.62


def tulang(m, T):
    susun_ = lambda j: float(np.clip((T - 42.95 - 0.010 * j) / 0.95, 0, 1))
    daging = ease(44.30, 44.85, T)
    raung = ease(45.05, 45.25, T) * (1 - ease(46.2, 46.5, T))
    suasana(m, T, NG + V(0, 5, -4), 0.10 * denyut(42.6, 45, T))
    r = np.random.default_rng(12).random((7, len(RUAS)))
    getar = 0.05 * raung * sin(70 * T)
    kp = NAGA_DARAT[0] + V(getar, 0, 0)
    maju = kw(T, (44.8, 0, 0, 0), (45.15, 0, -0.9, -2.2), (46.2, 0, -1.0, -2.3), (46.8, 0, -0.5, -1.8))
    if daging < 0.98:
        for j, (a, b, tb) in enumerate(RUAS):
            w = susun_(j)
            w = w * w * (3 - 2 * w)
            L = np.linalg.norm(b - a)
            q = NG + V(8.5 * (r[0, j] - 0.5), 0.15 + 0.9 * r[1, j], -3.5 + 6.5 * r[2, j])
            d = unit(V(r[3, j] - 0.5, 0.35 * (r[4, j] - 0.5), r[5, j] - 0.5)) * L * 0.5
            lompat = V(0, 3.5 * sin(pi * w), 0)
            u, v = lerp(q - d, a, w) + lompat, lerp(q + d, b, w) + lompat
            m.rod(u, v, tb, CAT, TULANG, 9)
            m.rod(u, v, tb + 0.035, 3, 0, 9)
            for z in (u, v):
                bola(m, z, tb * 1.55, CAT, garis=0.03, v=TULANG, n=9, b=6)
    w = ease(43.3, 44.2, T)                                                    # tengkorak
    kc = lerp(NG + V(-0.2, 0.75, -6.2), kp + V(0, 0.1, -0.35), w) + V(0, 1.5 * sin(pi * w), 0)
    H = rot(pi + 0.10 * (1 - w)) @ tilt(0.10 * w)
    if daging < 0.5:
        kepala_naga(m, kc, H, 1.0, 0.15 + 0.2 * w, True)
    else:
        p = NAGA_DARAT + np.asarray(maju)[None] * np.clip(1 - np.linspace(0, 1, 40) / 0.24, 0, 1)[:, None] ** 1.4
        naga(m, T, p, rot(pi) @ tilt(0.35 * raung + 0.10), 0.25 + 0.55 * ease(44.5, 45.1, T) + 0.05 * sin(9 * T), 1.0, 0.95 * raung, daging, marah=1.0, mata=0.85)
        kaki_naga(m, daging)
    pulih(m, T, NG + V(0, 2.5, -1), 6.0, denyut(42.7, 45.0, T), 5, 110)
    o = V(-0.35, 0, 81.6)
    yaw = 0.05
    tt = NG + V(-0.2, 1.25, -6.6)
    A = rot(yaw)
    sentuh = ease(42.2, 42.6, T) * (1 - ease(43.0, 43.3, T))
    kaget = ease(43.6, 44.0, T)
    angin = raung
    balik_ = ease(45.55, 45.72, T)
    yw = yaw + (pi - 0.15) * balik_
    mundur = 0.5 * kaget + 1.0 * ease(45.06, 45.42, T)
    pw = o + V(0, 0, -mundur)
    lompat = 0.32 * sin(pi * balik_)
    kurir(m, T, pw + V(0, lompat, 0), yw, "atas", feet=tapak(o, (0, 0, -1), mundur, 0.5, yaw) if balik_ <= 0 else [(pw + V(0, lompat, 0) + rot(yw) @ V(0.17 * d, 0, -0.25 * d * (1 if balik_ < 0.5 else -1)), None) for d in (-1, 1)], tangan=[None, tuple(lerp(V(0.55, 1.45, 0.3), rot(yaw).T @ (tt - o), sentuh))], lean=0.25 * sentuh - 0.28 * angin * (1 - balik_) + 0.14 * angin * balik_, nod=-0.35 * kaget * (1 - balik_), id="k11", rasa=dict(mata=1.0 + 0.5 * kaget - 0.95 * balik_, alis=0.9 * kaget, buka=0.6 * kaget * (1 - balik_), senyum=-0.4 * balik_))
    if raung > 0.1:
        q = np.random.default_rng(22).random((4, 60))                          # hembusan napas dan ludah
        u = (2.4 * T + q[0]) % 1
        mm = kp + np.asarray(maju) + V(0, -0.35, -1.8)
        bara(m, mm + np.stack(((q[1] - 0.5) * (0.6 + 4 * u), (q[2] - 0.5) * (0.6 + 4 * u) - 1.8 * u, -4.2 * u), 1), 0.026 * raung * np.sin(pi * u), 4)


# ------------------------------------------------------------ 7. terbang
def jalur(t):
    """Letak naga pada detik t (video)."""
    u = np.asarray(t, float) - 46.55
    z = 92 + 64.0 * u + 3.0 * u * u
    return np.stack((15 * np.sin(1.75 * u), 13 + 7.5 * np.sin(1.35 * u + 0.4) + 1.5 * u, z), -1)


def penunggang(m, T, p0, t0, x0, y0, s=1.0, helm=True, nama="kurir", rasa=None, tangan=None, bawa=True, yaw_=0.0, **a):
    """Duduk di pangkal leher."""
    R = np.column_stack((x0, y0, t0))
    yaw = float(np.arctan2(t0[0], t0[2])) + yaw_
    c = p0 + 0.42 * s * y0 - V(0, 0.78, 0)
    A = rot(yaw)
    kaki = [(c + A @ V(0.62 * d, 0.05, 0.45), None) for d in (-1, 1)]
    if nama == "kurir":
        return kurir(m, T, c, yaw, "atas" if bawa else None, tangan=tangan or [None, (0.72, 2.45 + 0.1 * sin(9 * T), 0.1)], feet=kaki, bob=-0.32, id="pn" + nama, helm=helm, rasa=rasa or dict(mata=1.2, alis=0.8, buka=0.8, senyum=0.8, tawa=0.0), **a)
    return tokoh(m, T, nama, c, yaw, tangan or [(-0.4, 1.4, 0.5), (0.4, 1.4, 0.5)], feet=kaki, bob=-0.32, id="pn" + nama, rasa=rasa, **a)


def terbang(m, T, k0=None):
    suasana(m, T)
    s = 1.25
    lag = np.linspace(-0.05, 0.27, 44)
    p = jalur(T - lag)
    kepak = 0.35 + 0.75 * sin(2 * pi * 1.25 * (T - 46.5))
    t = unit(jalur(T + 0.06) - jalur(T))
    x = unit(np.cross(up, t))
    belok = float(np.clip((jalur(T + 0.12)[0] - 2 * jalur(T)[0] + jalur(T - 0.12)[0]) * 1.6, -0.8, 0.8))
    H = np.column_stack((x, np.cross(t, x), t))
    p[:, 1] += 0.35 * s * np.sin(2 * pi * 1.25 * (T - 46.5) - 9 * lag) * np.linspace(0.2, 1, 44)
    tt, xx, yy, r = naga(m, T, p, H @ roll(-0.3 * belok), kepak, s, 0.25 + 0.2 * sin(2 * T), 1.0, mata=1.0, marah=0.1)
    i = 6
    penunggang(m, T, p[i] + r[i] * yy[i], -tt[i], xx[i] * -1, yy[i], s)
    a = np.random.default_rng(33).random((6, 60))
    for j in range(60):                                                        # reruntuhan yang dilewati
        z = 110 + 250 * j / 60
        c = V((a[0, j] - 0.5) * 75, -4 + 40 * a[1, j], z)
        if np.linalg.norm(c - jalur(46.55 + (z - 92) / 70)) > 9 and np.linalg.norm(c - m.eye) > 6:
            kotak(m, c, (0.9 + 2.6 * a[2, j]) * V(1, 0.7 + 0.4 * a[3, j], 0.9), BATU, 0, rot(0.4 * T + j) @ tilt(0.3 * T + 2 * j), 0.05)
    bulan(m, V(-80, 95, 520), 34, 1.0, V(0, 30, 200), T, 0.8)
    q = np.random.default_rng(35).random((3, 60))                              # garis angin
    for j in range(26):
        c = m.eye + V(26 * (q[0, j] - 0.5), 16 * (q[1, j] - 0.5), 60 * ((q[2, j] - 2.2 * T) % 1) - 8)
        m.rod(c, c + V(0, 0, 2.6), 0.022, RATA, KERTAS, 5)


# ------------------------------------------------------------ 8. kastel
@lru_cache(None)
def balok_dinding():
    p, u = [], []
    for i in range(8):
        for j in range(-4, 5):
            x = 1.95 * (j + 0.5 * (i % 2))
            if abs(x) < 7.9:
                p.append(CZ + V(x, 0.8 + 1.55 * i, -23))
                u.append(V(1.88, 1.48, 2.7))
    return np.array(p), np.array(u)


def dinding(m, utuh=1.0, t=-1.0):
    p, u = balok_dinding()
    if utuh > 0.5 and t < 0:
        for q, w in zip(p, u):
            kotak(m, q, w, BATU, 1, garis=0.05)
        return
    r = np.random.default_rng(44).random((6, len(p)))
    for j, (q, w) in enumerate(zip(p, u)):
        d = np.linalg.norm((q - CZ - V(0, 6, -23))[:2])
        x = max(0.0, t - 0.02 * d)
        if d > 5.6 and q[1] < 13:
            x *= 0.0 if d > 7.2 else 0.6
        v = V((q[0] - CZ[0]) * 1.1 + 5 * (r[0, j] - 0.5), 3 + 7 * r[1, j], 10 + 13 * r[2, j])
        c = q + v * x - V(0, 9.5 * x * x, 0)
        if c[1] < 0.5:
            c[1] = 0.5
        if np.linalg.norm(c - m.eye) > 2.4:
            kotak(m, c, w * (1 if x == 0 else 0.75), BATU, 1, rot(5 * min(x, 0.9) * (r[3, j] - 0.5)) @ tilt(7 * min(x, 0.9) * (r[4, j] - 0.4)), 0.045)


TB = 51.22


def tabrak(m, T):
    t = T - TB
    suasana(m, T, CZ + V(0, 6, -18), 0.30 * denyut(TB, TB + 0.6, T))
    dinding(m, 1.0 if t < 0 else 0.0, t)
    singgasana(m, CZ + V(4.6, 0, 7.4), pi)
    if t < 0:                                                                  # dinding bergetar sebelum ditabrak
        r = np.random.default_rng(91).random((5, 26))
        for j in range(26):
            u = T - 50.45 - 0.55 * r[0, j]
            if u > 0:
                y = max(0.12, 12.6 * (0.35 + 0.65 * r[2, j]) - 8 * u * u)
                kotak(m, CZ + V(15 * (r[1, j] - 0.5), y, -21.3 + 1.2 * r[3, j] + 1.5 * u), 0.22 + 0.35 * r[4, j], BATU, 1, rot(5 * u + j) @ tilt(4 * u), 0.03)
        for j in range(5):
            debu(m, CZ + V(3.0 * (j - 2), 11.5 - 2 * (j % 2), -21.2), T - 50.5 - 0.10 * j, 1.8, 6, 0.8, 0.5)
    s = 1.25
    u = np.linspace(-0.05, 0.45, 40)
    f = lambda a: CZ + np.stack((0.6 + 0 * a, 6.2 + 9.5 * np.maximum(0, a - TB - 0.12) ** 1.5 * 2.2, -23 + 44 * (a - TB) - 3.0), -1)
    p = f(T - u)
    if t > -0.25:
        d = unit(f(np.array(T + 0.05)) - f(np.array(T)))
        x = unit(np.cross(up, d))
        naga(m, T, p, np.column_stack((x, np.cross(d, x), d)), 0.2 + 0.7 * sin(9 * t), s, 0.8, marah=1.0)
    percik(m, CZ + V(0, 6, -21), t, 130, 18, 45, 0, 0.9, 0.16, 7, (0, 2, 9))
    for j in range(6):
        debu(m, CZ + V(6 * sin(j), 2 + 5 * cos(2 * j), -20), t, 6, 6, 1.1, 0.5)
    if t > 0.22:                                                               # melompat turun dan meluncur berhenti
        v = min(1.0, (t - 0.22) / 0.42)
        q = lerp(CZ + V(0.6, 7.5, -15), CZ + V(-0.4, 0, -6.6), v) + V(0, 2.0 * sin(pi * v), 0)
        g = ease(TB + 0.64, TB + 1.02, T)
        q = q + V(0, 0, 3.6 * g)
        diri = v >= 1
        kaki = [(q + V(0.32 * d, 0.0 if diri else 0.2 + 0.2 * d, 0.45 * d), None) for d in (-1, 1)]
        kurir(m, T, q, 0.0, "atas", tangan=[None, (0.95, 1.25, -0.1)], feet=kaki, bob=-0.42 * denyut(TB + 0.6, TB + 1.15, T), lean=-0.22 * denyut(TB + 0.6, TB + 1.1, T), id="k12", rasa=dict(mata=1.1, marah=0.5, senyum=0.2, buka=0.2))
        pedang_(m, q + V(0.95, 1.25, -0.1), V(0.5, 0.25, -1), 1.75)
        if diri and g < 1:
            for j in range(6):
                m.air.emit(q + V(0.4 * sin(5 * j), 0.15 + 0.1 * j, -0.4 - 0.35 * j), 0.25 + 0.10 * j, 0.45 * (1 - g), 3, 0.16 * j)


# ------------------------------------------------------------ 9. adu sentuhan
RO, HO = CZ + V(0, 0, 2.6), CZ + V(0, 0, -2.9)
SG = CZ + V(5.0, 0, 3.4)


def adu(m, T):
    p1, b1, p2, b2, p3 = 52.74, 53.88, 55.02, 55.95, 57.42
    suasana(m, T, CZ + V(0, 4, 0), 0.12 * (denyut(p1, p1 + 0.4, T) + denyut(p2, p2 + 0.4, T)))
    dinding(m, 0.0, 9.0) if False else reruntuh_dinding(m)
    # pedang diayunkan, ditangkap dua jari
    ayun = ease(52.3, 52.68, T) * (1 - ease(53.1, 53.5, T))
    utuh = 1.0 if T < p1 else ease(b1 - 0.35, b1 + 0.35, T)
    A = eye3
    maju = 0.95 * ease(52.3, 52.65, T) * (1 - ease(53.1, 53.6, T))
    o = HO + V(0, 0, maju)
    g = lerp(lerp(V(0.85, 1.55, 0.35), V(0.55, 2.75, -0.2), denyut(52.2, 52.62, T)), V(0.35, 2.15, 0.95), ayun)
    D = unit(lerp(V(0.35, 0.9, 0.45), V(-0.05, 0.75, 0.85), ayun))
    helm = T < p2 or T > b2 + 0.22
    kaget = denyut(p2, b2 + 0.2, T)
    kurir(m, T, o, 0.0, "atas", tangan=[None, tuple(g)], helm=helm, feet=tapak(HO, (0, 0, 1), maju, 0.475), lean=0.16 * ayun - 0.10 * denyut(p2, p2 + 0.5, T), nod=-0.18, turn=-0.75 * ease(56.6, 57.0, T), id="k13", rasa=dict(mata=1.15 + 0.35 * max(kaget, denyut(p1, b1, T)), marah=0.6 * ayun, alis=0.6 * max(kaget, denyut(p1, b1, T)), buka=0.45 * max(ayun, kaget), senyum=0.45 * (denyut(b1, p2, T) + denyut(b2, 57, T)), lirik=(-0.5 * ease(56.6, 57, T), 0.4)))
    a = o + g
    pedang_(m, a, D, 1.75, utuh=utuh)
    pulih(m, T, a + 0.9 * D, 0.95, denyut(b1 - 0.55, b1 + 0.6, T), 6, 34, False)
    k_ = o + V(0, 3.05, 0.02)
    # helm pecah lalu menyatu
    if p2 <= T < b2 + 0.22:
        u = ease(b2 - 0.40, b2 + 0.20, T)
        if T > b2 - 0.4:
            tt = [k_ + 0.60 * unit(V(sin(2.4 * j), 0.25 + 0.75 * (j % 5) / 4, cos(2.4 * j))) for j in range(16)]
            susun(m, tt, u, 15, lambda j, q, R: segi(m, q + 0.24 * np.array([[-0.8, -0.7, 0], [0.8, -0.6, 0], [0.1, 0.9, 0]]) @ R.T, CAT, KUNING if j % 5 else MERAH, 0.014), 2.4, 1.2)
        else:
            kaca_pecah(m, k_ + V(0, 0.2, 0), T - p2, 26, 7.5, 16, 0.50, (0, 1.5, -2.5), 1.0, CAT, KUNING, 8, 0.014)
    pulih(m, T, k_ + V(0, 0.1, 0), 0.9, denyut(b2 - 0.5, b2 + 0.5, T), 7, 30, False)
    # Raja Iblis
    jari = ease(52.45, 52.7, T) * (1 - ease(53.0, 53.3, T))
    sentil = ease(54.6, 54.98, T) * (1 - ease(55.2, 55.5, T))
    sandar = ease(56.75, 57.25, T)
    R_ = RO
    yaw = pi - 0.0
    kn = V(0.62, 0.90, 0.35)
    kn = lerp(kn, ke(a + 1.55 * D + V(0, 0, 0.25), R_, yaw), jari)
    kn = lerp(kn, ke(k_ + V(0, 0.55, 0.65), R_, yaw), sentil)
    kr = lerp(V(-0.62, 0.90, 0.30), ke(SG + V(-1.6, 3.0, 0.2), R_, yaw), sandar)
    lihat = ease(57.5, 57.75, T)
    raja_kaca(m, T, R_, yaw, SR, [kr, kn], noleh=-0.75 * lihat, dongak=-0.38 + 0.15 * lihat, lean=0.14 * max(jari, sentil), miring=0.13 * sandar * (1 - ease(p3, p3 + 0.2, T)) + 0.10 * denyut(p3, p3 + 0.6, T), mata=1.0 if T > 57.55 else 0.0, buka=0.35 * (denyut(p1, p1 + 0.8, T) + denyut(p2, p2 + 0.8, T)), lirik=(-0.6, -0.5))
    kaca_pecah(m, a + 1.4 * D, T - p1, 20, 7.0, 17, 0.32, (0, 1, -1), 0.9, 151, 0, 8)
    singgasana(m, SG, pi, 1.0 if T < p3 else 0.0 + 0.985 * 0.0 + max(0.0, 1 - 3.2 * (T - p3)) * 0.98)
    kaca_pecah(m, SG + V(0, 3.4, 0), T - p3, 40, 9.0, 18, 0.75, (0, 1, 0), 1.2)
    debu(m, SG, T - p3, 4, 10, 1.0)


def reruntuh_dinding(m):
    """Lubang di dinding setelah ditabrak naga."""
    p, u = balok_dinding()
    r = np.random.default_rng(46).random((4, len(p)))
    for j, (q, w) in enumerate(zip(p, u)):
        d = np.linalg.norm((q - CZ - V(0, 6, -23))[:2])
        if d > 6.2:
            kotak(m, q, w, BATU, 1, garis=0.05)
        elif j % 3 == 0:
            kotak(m, V(q[0] * 1.35, 0.5, CZ[2] - 21 + 5.0 * r[0, j]), w * 0.7, BATU, 1, rot(5 * r[1, j]) @ tilt(0.6 * r[2, j]), 0.045)


def makasih(m, T):
    b = 58.95
    suasana(m, T, SG + V(0, 3, 0), 0.10 * denyut(58.5, 59.8, T))
    reruntuh_dinding(m)
    utuh = ease(58.55, 59.35, T)
    singgasana(m, SG, pi, utuh)
    pulih(m, T, SG + V(0, 2.6, 0), 3.0, denyut(58.4, 59.9, T), 8, 60)
    o = SG + V(-0.6, 0, -3.3)
    sentuh = ease(58.3, 58.5, T) * (1 - ease(59.4, 59.7, T))
    kurir(m, T, o, 0.15, "atas", tangan=[None, tuple(lerp(V(0.55, 1.45, 0.3), V(0.35, 1.75, 1.0), sentuh))], turn=-0.75 * ease(59.5, 59.8, T), nod=-0.25 * ease(59.5, 59.8, T), id="k14", rasa=dict(mata=1.05, senyum=0.35, alis=0.3, lirik=(-0.5, 0.5)))
    marah = ease(61.15, 61.3, T)
    b_ = 0.55 if 60.1 < T < 60.35 or 60.7 < T < 61.0 else 0.0
    raja_kaca(m, T, RO + V(0.3, 0, 0.5), pi - 0.85, SR, [V(-0.55, 0.80, 0.30), lerp(V(0.55, 0.80, 0.30), V(0.10, 1.05, 0.55), ease(60.55, 60.8, T) * (1 - marah))], noleh=0.10, dongak=-0.30 + 0.16 * ease(60.0, 60.2, T), mata=1.0 if marah < 0.5 else 0.0, buka=b_, miring=0.10 * ease(60.0, 60.3, T) * (1 - marah), lirik=(-0.2, -0.7 + 0.5 * ease(59.9, 60.1, T)), kedip=1 - denyut(60.45, 60.62, T))


# ------------------------------------------------------------ 10. duel tanpa kata
HANTAM = (61.95, 62.55, 63.15)
BENTUR = 64.05


def duel(m, T):
    suasana(m, T, CZ + V(0, 4, 0), 0.10 + 0.30 * sum(denyut(h, h + 0.3, T) for h in HANTAM) + 0.55 * denyut(BENTUR, BENTUR + 0.55, T))
    reruntuh_dinding(m)
    singgasana(m, SG + V(4, 0, 8.5), pi)
    # pusat bergerak mundur ke arah dinding, lalu keduanya bertumbukan
    zh = kw(T, (61.4, -1.0), (61.95, -3.2), (62.55, -5.4), (63.15, -7.2), (63.5, -7.6), (BENTUR, -1.6), (64.4, -4.6), (65.1, -5.2))
    xh = kw(T, (61.4, -0.6), (61.95, -1.8), (62.55, 1.4), (63.15, -0.4), (63.5, 0.2), (BENTUR, 0.0), (65.1, -0.2))
    yh = 2.6 * denyut(63.55, BENTUR + 0.35, T)
    zr = kw(T, (61.4, 3.4), (61.95, 1.3), (62.55, -0.9), (63.15, -2.7), (63.5, -2.4), (BENTUR, 2.6), (64.4, 4.6), (65.1, 4.4))
    o, R_ = CZ + V(xh, yh, zh), CZ + V(0.15 * xh, 0, zr)
    yaw = float(np.arctan2(R_[0] - o[0], R_[2] - o[2]))
    A = rot(yaw)
    # tebasan cakar kanan, kiri, kanan
    kn, kr = V(0.75, 1.25, 0.10), V(-0.75, 1.25, 0.10)
    for h, d in zip(HANTAM, (1, -1, 1)):
        u = ease(h - 0.32, h, T)
        w = ease(h - 0.48, h - 0.30, T) * (1 - ease(h + 0.12, h + 0.40, T))
        th = lerp(1.35, -0.9, u)
        q = V(d * (0.15 + 1.0 * sin(th)), 1.15 + 0.45 * cos(th), 0.95 * max(0.15, cos(0.8 * th)))
        if d > 0:
            kn = lerp(kn, q, w)
        else:
            kr = lerp(kr, q, w)
        if h - 0.30 < T < h + 0.45:                                            # jejak cakar
            tt = np.linspace(1.35, lerp(1.35, -0.9, u), 15)
            e = np.stack((d * np.sin(tt), 0.45 * np.cos(tt), 0.95 * np.maximum(0.15, np.cos(0.8 * tt))), 1)
            for i in (-1, 0, 1):
                pts = R_ + SR * (e + V(0, 1.15 + 0.12 * i, 0)) @ rot(yaw + pi).T
                sabetan(m, pts, 0.42 * unit(e) @ rot(yaw + pi).T, 0.10 + 0.88 * ease(h, h + 0.42, T), 1)
    dorong = ease(BENTUR - 0.35, BENTUR, T) * (1 - ease(BENTUR + 0.1, BENTUR + 0.5, T))
    kn = lerp(kn, V(0.22, 1.35, 1.05), dorong)
    kr = lerp(kr, V(-0.22, 1.35, 1.05), dorong)
    f = zr * 0.55
    raja_kaca(m, T, R_, yaw + pi, SR, [kr, kn], [V(-0.28, 0.10 * max(0, sin(4 * f)), 0.25 * cos(4 * f)), V(0.28, 0.10 * max(0, -sin(4 * f)), -0.25 * cos(4 * f))], dongak=-0.30, lean=0.20 + 0.10 * dorong, buka=0.5 + 0.4 * dorong, melayang=1.0)
    # pahlawan menangkis; pedangnya pecah dan menyatu di setiap hantaman
    utuh, lengan, D = 1.0, V(0.65, 1.75, 0.65), V(0.1, 0.9, 0.5)
    for h, d in zip(HANTAM, (1, -1, 1)):
        w = ease(h - 0.22, h - 0.04, T) * (1 - ease(h + 0.18, h + 0.36, T))
        lengan = lerp(lengan, V(0.30 - 0.25 * d, 2.35, 0.85), w)
        D = lerp(D, V(0.95 * d, 0.45, 0.30), w)
        if T >= h:
            utuh = ease(h + 0.10, h + 0.42, T)
    if T > 63.5:
        w = ease(63.5, 63.75, T)
        lengan = lerp(lengan, lerp(V(0.45, 2.95, -0.25), V(0.20, 2.10, 1.0), ease(63.8, BENTUR, T)), w)
        D = lerp(D, lerp(V(0.1, 0.8, -0.7), V(0, 0.45, 1), ease(63.8, BENTUR, T)), w)
        if T > BENTUR:
            utuh = ease(BENTUR + 0.35, BENTUR + 0.75, T)
    D = unit(D)
    kena = max([denyut(h, h + 0.35, T) for h in HANTAM] + [denyut(BENTUR, BENTUR + 0.5, T)])
    fl = zh * 0.9
    kaki = [(o + A @ V(0.26 * d, 0.05 + 0.25 * max(0, d * sin(5 * fl)) if yh < 0.05 else 0.25 + 0.2 * d, 0.45 * d), None) for d in (-1, 1)]
    kurir(m, T, o, yaw, "atas", tangan=[None, tuple(lengan)], feet=kaki, bob=-0.28 * kena, lean=-0.14 * kena + 0.12, nod=-0.2, rendah=ease(63.2, 63.6, T), id="k15", rasa=dict(mata=1.05 + 0.2 * kena, marah=0.8, buka=0.35 + 0.3 * kena, senyum=-0.2))
    a = o + A @ lengan
    pedang_(m, a, A @ D, 1.85, utuh=utuh, benih=int(10 * T) % 3)
    for j, h in enumerate(HANTAM):
        t = T - h
        q = CZ + V((-1.8, 1.4, -0.4)[j], 2.7, (-2.3, -4.5, -6.3)[j])
        percik(m, q, t, 80, 11, 70 + j, 6, 0.7, 0.10, 6)
        kaca_pecah(m, q, t, 16, 8, 80 + j, 0.30, (0, 1, -2), 0.7, 151, 0, 7)
        if 0 < t < 0.35:
            kilau(m, q + 0.8 * unit(m.eye - q), 1.5 * (1 - t / 0.35) ** 0.5, m.eye, 0.4 * j)
        pulih(m, T, a + 0.9 * (A @ D), 0.9, denyut(h + 0.05, h + 0.50, T), 90 + j, 22, False)
    t = T - BENTUR
    q = CZ + V(0, 3.6, 0.2)
    percik(m, q, t, 160, 17, 74, 5, 0.9, 0.14, 5)
    percik(m, q, t, 120, 15, 75, 6, 0.9, 0.14, 5)
    if 0 < t < 0.8:
        kilau(m, q + 1.2 * unit(m.eye - q), 2.1 * (1 - t / 0.8) ** 0.6, m.eye, 0.2)
        gelombang(m, CZ + V(0, 0.1, 0), 0.8 + 20 * t, 2.0, 0.12 + 1.05 * t, 1)
        serpih(m, CZ, t, 34, 8, 76, 0.5, BESI, None, (0, 3, 0))
    retak(m, CZ + V(0, 0.06, 0), 6.0 * min(1.0, 0.2 + 5 * max(0, t)), 0.9 * (t > 0), 7)
    pulih(m, T, a + 0.9 * (A @ D), 1.0, denyut(BENTUR + 0.25, BENTUR + 0.9, T), 93, 26, False)


# ------------------------------------------------------------ 11. menara runtuh ke atas
MB = CZ + V(-12.5, 0, 3.5)
BALOK_M = menara_balok(MB, 9, 2.7, 13, 1.35)
HM = CZ + V(0.4, 0, -2.2)


def runtuhnya(T):
    """0 = tegak, 1 = tertahan di atas telapak tangan."""
    if T < 68.2:
        x = np.clip((T - 65.75) / 2.45, 0, 1)
        return float(x**2.3)
    if T < 69.25:
        return 1.0
    x = np.clip((T - 69.25) / 1.75, 0, 1)
    return float(1 - x * x * (3 - 2 * x))


def menara_runtuh(m, T):
    p, u, a = BALOK_M
    w = runtuhnya(T)
    arah = unit((HM - MB) * V(1, 0, 1))
    sb = unit(np.cross(up, arah))
    r = np.random.default_rng(55).random((6, len(p)))
    hijau = T > 69.2
    getar = 0.05 * denyut(68.15, 69.3, T)
    for j in range(len(p)):
        q = p[j] - MB
        h = q[1] / 17.5
        th = w * (1.02 + 0.10 * h)
        c, s = cos(th), sin(th)
        d = q @ arah
        dy, dd = q[1] * c - d * s, q[1] * s + d * c
        x = MB + dd * arah + (q @ sb) * sb + V(0, max(dy, 0.4), 0)
        lepas = w**2 * h * 2.3
        x = x + lepas * V(r[0, j] - 0.5, 0.9 * (r[1, j] - 0.35), r[2, j] - 0.5) * 1.6 + getar * V(sin(50 * T + j), cos(43 * T + j), 0)
        k = np.cross(sb, up)
        Q = np.column_stack((sb, up, k)) @ tilt(-th * (1 if np.dot(np.cross(up, arah), sb) > 0 else 1) * -1) @ np.column_stack((sb, up, k)).T
        jr = np.linalg.norm((x - HM) * V(1, 0, 1))
        if jr < 3.0 and w > 0.5:                                               # ruang di sekitar tukang pizza
            x[1] = max(x[1], 4.4 + 0.5 * r[3, j] + (3.0 - jr) * 0.25)
        kotak(m, x, u[j], BATU, 1, Q @ rot(a[j]) @ tilt(1.6 * lepas * (r[4, j] - 0.5)), 0.045)
    return hijau


def menara_(m, T):
    suasana(m, T, HM + V(0, 3, 0), 0.10 * denyut(65.4, 66.2, T) + 0.34 * denyut(69.1, 71.4, T))
    reruntuh_dinding(m)
    menara_runtuh(m, T)
    singgasana(m, SG + V(3, 0, 3), pi)
    tampar = ease(65.25, 65.62, T) * (1 - ease(66.1, 66.6, T))
    o = MB + V(5.4, 0, 6.2)
    yaw = float(np.arctan2(*(HM - o)[[0, 2]]))
    lihat = ease(68.6, 69.6, T)
    raja_kaca(m, T, o, yaw, SR, [V(-0.62, 0.95, 0.30), lerp(V(0.62, 0.95, 0.30), ke(MB + V(1.6, 7.6, 2.2), o, yaw) * 0.86, tampar)], noleh=0.55 * tampar, dongak=0.10 * tampar + 0.35 * lihat - 0.15, buka=0.6 * denyut(65.3, 67.5, T) + 0.5 * lihat, mata=1.0 if T > 69.45 else 0.0, lirik=(0.3, 0.7))
    kaca_pecah(m, MB + V(1.2, 7.4, 1.6), T - 65.62, 34, 9, 56, 0.6, (1, 1, 1), 0.9)
    angkat = ease(67.25, 67.75, T)
    turun = 1 - ease(70.9, 71.4, T)
    tahan = denyut(68.1, 69.3, T)
    kurir(m, T, HM, -0.55, "atas", tangan=[None, tuple(lerp(V(0.70, 1.6, 0.35), V(0.42, 3.35 - 0.10 * tahan, 0.25), angkat * turun))], nod=-0.55 * ease(66.0, 66.5, T) * (0.4 + 0.6 * turun), bob=-0.12 * tahan, lean=-0.05, id="k16", rasa=dict(mata=1.45 - 0.35 * ease(69.0, 69.4, T), alis=0.9 * (1 - ease(69.2, 69.6, T)), buka=0.55 * denyut(65.8, 68.6, T) + 0.3 * ease(69.4, 69.8, T), senyum=0.7 * ease(69.3, 69.8, T), sedih=0.4 * (1 - ease(68.4, 69.0, T)), lirik=(0, 0.8)))
    for j in range(8):
        debu(m, HM + V(5 * sin(j), 3.5, 5 * cos(j)), T - 68.15, 3.0, 5, 0.9, 0.35)
    tk = HM + rot(-0.55) @ V(0.42, 3.6, 0.25)
    if 68.2 < T < 71.6:
        k = denyut(68.2, 72.2, T)
        pulih(m, T, tk + V(0, 0.6, 0), 2.6, k, 9, 70, False)
        lingkaran_sihir(m, tk + V(0, 0.3, 0), 2.9 * ease(68.3, 69.1, T), T, 0.95, 5, putaran=1.8)
        q = np.random.default_rng(57).random((4, 120))
        u = (1.1 * T + q[3]) % 1
        a = 2 * pi * q[0]
        bara(m, tk + np.stack(((1 + 5 * u) * np.sin(a + 2 * u), 11 * u, (1 + 5 * u) * np.cos(a + 2 * u)), 1), 0.10 * k * np.sin(pi * u), 5)


# ------------------------------------------------------------ 12. pepperoni
KJ = CZ + V(0.3, 0, -4.2)                                                      # pengantar pizza terpojok
RJ = CZ + V(-0.2, 0, 1.6)
KP_ = CZ + V(1.75, 0.09, -2.9)                                                 # kotak pizza terbuka di lantai


def aroma(m, T, a, b, kuat=1.0):
    """Uap harum meliuk dari pizza ke hidung."""
    u = np.linspace(0, 1, 40)
    for f in (0.0, 1.9):
        q = lerp(a, b, u[:, None]) + np.stack((0.28 * np.sin(9 * u - 5 * T + f), 0.9 * np.sin(pi * u), 0.26 * np.cos(8 * u - 4 * T + f)), 1)
        for x, y, z in zip(q, q[1:], u):
            w = kuat * sin(pi * z) ** 0.6
            if w > 0.05:
                m.rod(x, y, 0.020 * w, PIJAR, 3, 5)
    for j in range(16):
        z = (0.55 * T + j / 16) % 1
        q = lerp(a, b, z) + V(0.28 * sin(9 * z - 5 * T), 0.9 * sin(pi * z), 0.26 * cos(8 * z - 4 * T))
        m.air.emit(q, 0.22, 0.42 * kuat * sin(pi * z), 2, j / 16)


def tinju(m, T):
    suasana(m, T, RJ + V(0, 5, -2), 0.10 + 0.12 * denyut(71.9, 73.9, T))
    reruntuh_dinding(m)
    angkat = ease(71.95, 72.7, T)
    beku = ease(73.8, 73.95, T)
    endus = denyut(74.22, 74.64, T) + denyut(75.38, 75.78, T)
    kepal = lerp(V(0.62, 0.95, 0.30), V(0.95, 2.45, 0.15), angkat)
    getar = 0.012 * sin(55 * T) * angkat * (1 - beku)
    kepal = lerp(kepal + V(getar, getar, 0), V(0.70, 1.35, 0.25), ease(74.9, 75.5, T))
    toleh = ease(74.02, 74.35, T)
    k = raja_kaca(m, T, RJ, pi, SR, [V(-0.75, 1.0, 0.45), kepal], noleh=-0.42 * toleh, dongak=-0.42 - 0.20 * toleh + 0.10 * endus, lean=0.18 + 0.12 * toleh, buka=0.7 * angkat * (1 - beku) + 0.2, mata=1.0 if T > 74.0 else 0.0, kedip=1 - 0.9 * endus * 0.9, lirik=(-0.7, -0.8))
    if angkat > 0.1 and beku < 0.9:                                            # tenaga berkumpul di kepalan
        q = np.random.default_rng(60).random((4, 70))
        u = 1 - (1.6 * T + q[3]) % 1
        d = unit(np.stack((q[0] - 0.5, q[1] - 0.5, q[2] - 0.5), 1))
        bara(m, k["tangan"][1] + 3.2 * u[:, None] * d, 0.11 * angkat * (1 - beku) * np.sin(pi * u), 6)
    c = KJ
    kaki = [(c + V(0.26 * d, 0.0, 0.95 + 0.12 * d), None) for d in (-1, 1)]
    kurir(m, T, c, 0.0, None, tangan=[(-0.62, 1.55 - 0.1 * beku, 0.62), (0.62, 1.65 - 0.1 * beku, 0.62)], feet=kaki, bob=-1.18, lean=-0.30, nod=-0.25, turn=0.45 * ease(74.6, 74.95, T), id="k17", rasa=dict(mata=1.45 - 0.35 * beku, alis=0.9, sedih=0.7 * (1 - beku), buka=0.5 * (1 - beku), senyum=-0.4, lirik=(0.4 * toleh, 0.6)))
    kotak_pizza(m, KP_, rot(-0.5), 1.05, 0.95, range(1, 8))
    if T > 73.95:
        aroma(m, T, KP_ + V(0, 0.3, 0), k["K"](0, -0.20, 0.36), ease(73.95, 74.4, T))


def pepperoni(m, T):
    suasana(m, T, RJ + V(0, 6, -4), 0.10)
    reruntuh_dinding(m)
    singgasana(m, SG + V(3, 0, 3), pi)
    b = 0.6 * (denyut(75.81, 76.25, T) + denyut(76.55, 76.85, T) + denyut(76.85, 77.2, T))
    k = raja_kaca(m, T, RJ, pi, SR, [V(-0.35, 1.05, 0.62), V(0.35, 1.05, 0.62)], noleh=-0.42, dongak=-0.50 + 0.05 * sin(2 * T), lean=0.30, buka=b, mata=1.0 + 0.3 * ease(75.9, 76.6, T), lirik=(-0.6, -0.7), miring=0.08)
    kotak_pizza(m, KP_, rot(-0.5), 1.05, 0.95, range(1, 8))
    aroma(m, T, KP_ + V(0, 0.3, 0), k["K"](0, -0.20, 0.36), 0.9)
    for j in range(3):
        u = (0.9 * T + j / 3) % 1
        kilau(m, k["K"](0.42 * (j - 1), 0.42 + 0.10 * (j % 2), 0.3), 0.26 * denyut(0, 1, u), m.eye, j)


def tunggu(m, T):
    suasana(m, T, RJ + V(0, 5, -4), 0.08)
    reruntuh_dinding(m)
    sadar = ease(78.7, 79.0, T)
    raja_kaca(m, T, RJ + V(-1.9, 0, 0.3), pi - 0.35, SR, [V(-0.35, 1.05, 0.62), V(0.35, 1.05, 0.62)], noleh=-0.50, dongak=-0.55, lean=0.32, mata=1.3, lirik=(-0.5, -0.8), melayang=1)
    c = CZ + V(0.55, 0, -4.4)
    k, H, _ = kurir(m, T, c, pi - 0.25, None, tangan=[(-0.45, 1.45, 0.3), tuple(lerp(V(0.55, 1.45, 0.3), V(0.30, 2.28, 0.52), ease(77.75, 78.1, T) * (1 - ease(79.0, 79.3, T))))], turn=0.18 * sin(1.6 * T) - 0.55 * ease(79.3, 79.7, T), nod=0.05, id="k18", rasa=dict(mata=1.0 + 0.5 * sadar, alis=0.35 + 0.6 * sadar, marah=0.25 * (1 - sadar), buka=0.45 * sadar, senyum=-0.15, lirik=(-0.5 + 0.3 * sadar, 0.4)))
    kotak_pizza(m, KP_ + V(0.6, 0, 0.2), rot(-0.5), 1.05, 0.95, range(1, 8))


# ------------------------------------------------------------ 13. kilas balik
def datang(m, T):
    suasana(m, T, KB + V(0, 3, 1), 0.10)
    tiang_cahaya(m, KB, 1.25, T, 1 - 0.8 * ease(81.0, 81.7, T), warna=3)
    pose_ = ease(80.6, 81.0, T)
    y = max(0.0, 4.0 * (80.45 - T))
    tokoh(m, T, "dulu", KB + V(0, y, 0), 0.10, [tuple(lerp(V(-0.6, 1.5, 0.2), V(-0.62, 1.22, 0.08), pose_)), tuple(lerp(V(0.6, 1.5, 0.2), V(0.66, 3.15, 0.15), pose_))], baju="muda", feet=None if y == 0 else [(KB + V(0.2 * d, y, 0.1 * d), None) for d in (-1, 1)], lean=-0.05 * pose_, id="d1", rasa=dict(senyum=0.95, mata=1.0, alis=0.4, buka=0.25))
    for j, (n, x, z, yw) in enumerate((("ratu", -2.9, 0.9, 1.1), ("anak", 2.7, 1.2, -1.15), ("pandai", 3.4, -0.8, -1.3), ("kakek", -3.7, -0.9, 1.3))):
        u = abs(sin(4.2 * T + j))
        tokoh(m, T, n, KB + V(x, 0, z), yw, [(-0.6, 2.4 + 0.4 * u, 0.2), (0.6, 2.4 + 0.4 * u, 0.2)], bob=0.10 * u, skala=0.72 if n == "anak" else 1.0, id="v" + n, rasa=dict(tawa=0.8, senyum=0.9))
    q = np.random.default_rng(71).random((5, 60))
    for j in range(60):                                                        # taburan warna
        t = (0.35 * T + q[0, j]) % 1
        kotak(m, KB + V(9 * (q[1, j] - 0.5), 7.5 * (1 - t), 7 * (q[2, j] - 0.5) - 1), (0.16, 0.03, 0.10), RATA, (MERAH, KUNING, 5, MERAHMUDA)[j % 4], rot(9 * t + j) @ tilt(7 * t + j), 0)


def bunga_(m, c, s=1.0, warna=MERAH):
    m.rod(c, c + V(0, 0.75 * s, 0), 0.028 * s, CAT, HIJAU, 7)
    k = c + V(0, 0.80 * s, 0)
    for j in range(6):
        a = pi * j / 3
        bola(m, k + s * V(0.12 * sin(a), 0, 0.12 * cos(a)), s * V(0.085, 0.045, 0.085), CAT, garis=0.012, v=warna, n=11, b=7)
    bola(m, k, 0.075 * s, CAT, garis=0.012, v=KUNING, n=11, b=7)


def sentuh_(m, T):
    """Semua yang ia sentuh hancur dan ia tidak bisa mematikannya."""
    suasana(m, T, KB + V(0, 2, 3), 0.06)
    p1, p2, p3 = 83.10, 83.95, 84.62
    x = kw(T, (82.3, -2.6), (83.2, -2.2), (83.75, -0.2), (84.2, 0.1), (84.6, 1.5), (85.3, 1.7))
    c = KB + V(x, 0, 4.0)
    q1, q2, q3 = KB + V(-1.75, 0, 5.2), KB + V(0.75, 0, 5.1), KB + V(2.75, 0, 4.9)
    r1 = ease(82.75, 83.08, T) * (1 - ease(83.2, 83.5, T))
    r2 = ease(83.65, 83.93, T) * (1 - ease(84.05, 84.3, T))
    r3 = ease(84.35, 84.6, T) * (1 - ease(84.75, 85.0, T))
    kn = V(0.50, 1.45, 0.35)
    kn = lerp(kn, q1 + V(0, 0.95, 0) - c, r1)
    kn = lerp(kn, q2 + V(-0.1, 1.75, 0) - c, r2)
    kn = lerp(kn, q3 + V(-0.45, 1.55, -0.1) - c, r3)
    takut = ease(83.3, 84.7, T)
    akhir_ = ease(84.8, 85.1, T)
    kn = lerp(kn, V(0.30, 1.85, 0.62), akhir_)
    k, H = tokoh(m, T, "dulu", c, 0.12, [tuple(lerp(V(-0.5, 1.45, 0.3), V(-0.30, 1.85, 0.62), akhir_)), tuple(kn)], baju="muda", feet=tapak(KB + V(-2.6, 0, 4.0), (1, 0, 0), x + 2.6, 0.43, 0.12), nod=0.25 * max(r1, akhir_), turn=0.25 * r3, id="d2", rasa=dict(senyum=0.8 - 1.5 * takut, mata=1.0 + 0.4 * takut, alis=0.4 + 0.5 * takut, sedih=0.8 * takut, buka=0.4 * max(denyut(p1, p1 + 0.5, T), denyut(p2, p2 + 0.5, T), akhir_)))
    if T < p1:
        bunga_(m, q1, 1.25)
    if T < p2:                                                                 # guci
        putar(m, q2, [0.02, 0.32, 0.55, 0.50, 0.28, 0.36, 0.30, 0.02], [0, 0.0, 0.55, 1.05, 1.45, 1.70, 1.70, 1.5], CAT, 5, garis=0.03, n=21)
        putar(m, q2, [0.565, 0.565], [0.62, 0.80], CAT, KUNING, garis=0, n=21)
    if T < p3:                                                                 # gerobak buah
        kotak(m, q3 + V(0.35, 0.95, 0), (1.7, 0.55, 1.1), 44, 0.8, garis=0.03)
        for j in range(7):
            bola(m, q3 + V(0.35 - 0.6 + 0.2 * j, 1.35, 0.15 * (-1) ** j), 0.19, CAT, garis=0.02, v=(MERAH, JINGGA, HIJAU)[j % 3], n=13, b=9)
        for z in (-0.6, 0.6):
            m.rod(q3 + V(0.35, 0.42, z - 0.05), q3 + V(0.35, 0.42, z + 0.05), 0.42, 44, 0.45, 17)
    kaca_pecah(m, q1 + V(0, 0.95, 0), T - p1, 22, 5, 72, 0.28, (0, 1, 1), 1.0, CAT, MERAH, 6)
    kaca_pecah(m, q2 + V(0, 0.9, 0), T - p2, 30, 6, 73, 0.42, (0, 1, 1), 1.1, CAT, 5, 7)
    kaca_pecah(m, q3 + V(0.3, 1.1, 0), T - p3, 34, 7, 74, 0.45, (0.5, 1, 1), 1.1, CAT, COKELAT, 7)
    for j, d in enumerate((-1, 1)):                                            # tangan menyala ungu
        g = c + rot(0.12) @ (V(-0.30, 1.85, 0.62) if d < 0 else kn)
        q = np.random.default_rng(75 + j).random((4, 22))
        u = (1.2 * T + q[3]) % 1
        bara(m, g + np.stack(((q[0] - 0.5) * 0.6, 0.9 * u - 0.2, (q[1] - 0.5) * 0.6), 1), 0.045 * np.sin(pi * u) * (akhir_ if d < 0 else 0.4 + 0.6 * takut), 6)


def sendiri(m, T):
    """Sendirian di pulau kecil, kaca tumbuh menutupi badannya."""
    suasana(m, T, KB + V(0, 2.5, 131), 0.05)
    c = KB + V(0, 0, 130)
    u = ease(85.8, 87.6, T)
    kaki = [(c + V(0.25 * d, 0, 0.95), None) for d in (-1, 1)]
    k, H = tokoh(m, T, "dulu", c, 0.0, [(-0.28, 1.35, 0.72), (0.28, 1.35, 0.72)], feet=kaki, bob=-1.22, lean=0.22, nod=0.40, id="d3", rasa=dict(mata=0.75, sedih=1.0, senyum=-0.8, alis=0.2, lirik=(0, -0.6)))
    r = np.random.default_rng(77).random((6, 34))
    for j in range(34):
        a = 2 * pi * r[0, j]
        h = 0.2 + 1.7 * r[1, j]
        q = c + V(0.46 * sin(a), h * 0.95 + 0.05, 0.42 * cos(a) - 0.05)
        w = float(np.clip((u * 1.5 - 0.5 * r[2, j]), 0, 1))
        if w > 0.03 and cos(a) < 0.75 or w > 0.03 and h < 1.0:
            bilah_kaca(m, q, V(sin(a), 0.7 + 0.5 * r[3, j], cos(a)), (0.35 + 0.45 * r[4, j]) * w, 0.11 * w, 0.014, 1.0)
    q = np.random.default_rng(78).random((4, 50))
    v = (0.30 * T + q[3]) % 1
    bara(m, c + np.stack((6 * (q[0] - 0.5), -1 + 6 * v, 6 * (q[1] - 0.5)), 1), 0.05 * np.sin(pi * v) * (0.3 + u), 6)


MJ = CZ + V(-1.0, 0, 6.0)
LEDAK = (90.62, 91.12, 91.55)


def roti(m, T):
    """Raja Iblis duduk manis dengan serbet, dan rotinya meledak."""
    suasana(m, T, MJ + V(0, 3, -3), 0.10)
    singgasana(m, MJ + V(0, 0, 2.4), pi)
    kotak(m, MJ + V(0, 2.05, -2.6), (5.0, 0.22, 2.3), KACA_H, 0.2, garis=0.04)
    for x in (-2.0, 2.0):
        kotak(m, MJ + V(x, 1.0, -2.6), (0.35, 2.0, 1.6), KACA_H, 0.2, garis=0.03)
    pr = MJ + V(0, 2.18, -3.0)
    putar(m, pr, [0.02, 0.62, 0.85, 0.82, 0.02], [0, 0.0, 0.10, 0.13, 0.06], CAT, KERTAS, garis=0.022, n=25)
    j = sum(T > h for h in LEDAK)
    t0 = 88.4 if j == 0 else LEDAK[j - 1]
    ada = j < 3 and T > t0 + (0.24 if j else 0)
    h = LEDAK[min(j, 2)]
    ambil = ease(h - (0.9 if j == 0 else 0.22), h - 0.02, T) if j < 3 else 0
    if ada:                                                                    # roti lapis
        c = pr + V(0, 0.16 + 0.9 * ambil * (j == 0) * ease(h - 0.35, h, T), 0)
        for y, u, v in ((0.0, 0.18, KHEKI), (0.17, 0.07, HIJAU), (0.25, 0.07, MERAH), (0.33, 0.06, KUNING), (0.42, 0.20, KHEKI)):
            kotak(m, c + V(0, y + 0.08, 0), (0.95 + 0.10 * (u < 0.1), u, 0.80 + 0.12 * (u < 0.1)), CAT, v, rot(0.2), 0.018)
    sedih = ease(LEDAK[1], LEDAK[2] + 0.1, T)
    g = V(0.17, 1.02, 0.98)
    kn = lerp(V(0.55, 0.95, 0.62), g, ambil)
    kr = lerp(V(-0.55, 0.95, 0.62), g * V(-1, 1, 1), ambil)
    k = raja_kaca(m, T, MJ + V(0, -0.35, 1.2), pi, SR, [kr, kn], [V(-0.26, 0.10, 0.75), V(0.26, 0.10, 0.75)], bob=-0.42, dongak=-0.45, lean=0.10, mata=1.15, lirik=(0, -0.7), buka=0.45 * denyut(89.6, 90.62, T) + 0.35 * max(denyut(e, e + 0.3, T) for e in LEDAK), kedip=1 - 0.55 * sedih, miring=0.06 * sin(3 * T) * (1 - sedih), jubah=False)
    sb = k["P"](0, 0.80, 0.36)                                                 # serbet
    A = k["R"]
    segi(m, sb + SR * np.array([[-0.19, 0.02, 0], [0.19, 0.02, 0], [0.0, -0.34, 0.06]]) @ A.T, CAT, KERTAS, 0.02)
    for i, e in enumerate(LEDAK):
        c = pr + V(0, 0.45 + 0.9 * (i == 0), 0)
        for n_, (v, w) in enumerate(((KHEKI, 0.34), (HIJAU, 0.40), (MERAH, 0.26), (KUNING, 0.30))):
            kaca_pecah(m, c, T - e, 9, 7.5, 80 + 4 * i + n_, w, (0, 2.5, -1), 0.9, CAT, v, 9, 0.014)
        percik(m, c, T - e, 40, 7, 95 + i, 6, 0.5, 0.07, 6)


def marah(m, T):
    suasana(m, T, RJ + V(0, 6, -4), 0.10)
    reruntuh_dinding(m)
    singgasana(m, SG + V(3, 0, 3), pi)
    lapar = ease(92.80, 93.25, T)
    g = 0.02 * sin(48 * T) * (1 - lapar)
    raja_kaca(m, T, RJ + V(g, 0, 0), pi, SR, [lerp(V(-0.62, 0.95, 0.40), V(-0.14, 0.92, 0.42), lapar), lerp(V(0.62, 0.95, 0.40), V(0.14, 0.88, 0.42), lapar)], dongak=-0.32 - 0.12 * lapar, lean=0.18, mata=0.0 if lapar < 0.5 else 1.2, buka=0.85 * (1 - lapar), lirik=(0, -0.8))


# ------------------------------------------------------------ 14. diperbaiki
KF, RF = CZ + V(0, 0, -2.45), CZ + V(0, 0, 0.9)


def perbaiki(m, T):
    tempel_ = ease(94.0, 94.45, T)
    n = ease(95.55, 95.85, T) * (1 - ease(97.2, 97.6, T))
    suasana(m, T, CZ + V(0, 3.5, -0.8), 0.08 + 0.42 * n)
    reruntuh_dinding(m)
    singgasana(m, SG + V(3, 0, 3), pi)
    dada = RF + V(0, 4.95, -1.55)
    jongkok = ease(93.6, 94.2, T)
    k = raja_kaca(m, T, RF, pi, SR, [V(-0.62, 0.72, 0.42), V(0.62, 0.72, 0.42)], [V(-0.26, 0, 0.30), V(0.26, 0, -0.42)], bob=-0.52 * jongkok, dongak=-0.42 + 0.50 * n, lean=0.16 * (1 - n), mata=1.1, lirik=(0, -0.7 + 0.9 * n), buka=0.35 * n, retak=1.0 - 0.6 * n, melayang=1 - 0.99 * ease(95.2, 95.6, T))
    dada = k["P"](0.0, 0.58, 0.34)
    x = kw(T, (93.5, -4.3), (94.1, -2.7), (97.4, -2.55))
    c = CZ + V(0.05, 0, x)
    f = (x + 5) / 0.72
    kurir(m, T, c, 0.0, None, feet=tapak(CZ + V(0.05, 0, -4.3), (0, 0, 1), x + 4.3, 0.4375), tangan=[(-0.50, 1.45, 0.25), tuple(lerp(V(0.45, 1.6, 0.4), dada - c, tempel_))], nod=-0.28, lean=0.08 * tempel_, id="k19", rasa=dict(mata=1.0, senyum=0.35, alis=0.35, sedih=0.25))
    kotak_pizza(m, KP_ + V(0.5, 0, 0.2), rot(-0.5), 1.05, 0.95, range(1, 8))
    pulih(m, T, dada, 1.3 + 2.2 * n, max(0.7 * tempel_ * (T < 97.3), n), 20, 120, False)
    if n > 0.02:
        kilau(m, dada + 0.9 * unit(m.eye - dada), 1.7 * n * (0.9 + 0.1 * sin(20 * T)), m.eye, 0.5 * T)
        lingkaran_sihir(m, CZ + V(0, 0.06, -0.8), 6.0 * ease(95.6, 96.4, T), T, n, 5, putaran=1.2)
        lingkaran_sihir(m, dada + V(0, 0, 0.1), 3.0 * ease(95.6, 96.1, T), T, n, 5, tilt(pi / 2), -1.4)
        q = np.random.default_rng(83).random((4, 160))
        u = (1.0 * T + q[3]) % 1
        a = 2 * pi * q[0]
        bara(m, CZ + V(0, 0, -0.8) + np.stack(((5.5 - 3 * u) * np.sin(a + 3 * u), 10 * u, (5.5 - 3 * u) * np.cos(a + 3 * u)), 1), 0.09 * n * np.sin(pi * u), 5)


def rontok(m, T):
    """Tanduk lalu zirah berjatuhan; di dalamnya orang biasa."""
    suasana(m, T, CZ + V(0, 3, -1), 0.14)
    reruntuh_dinding(m)
    singgasana(m, SG + V(3, 0, 3), pi)
    t1, t2 = 97.62, 98.72
    if T < t2:
        k = raja_kaca(m, T, RF, pi, SR, [V(-0.62, 0.72, 0.42), V(0.62, 0.72, 0.42)], [V(-0.26, 0, 0.30), V(0.26, 0, -0.42)], bob=-0.52, dongak=-0.25, mata=1.1, retak=0.25, melayang=0, tanduk_=T < t1, lirik=(0.3 * sin(6 * T), 0.6), kedip=1 - denyut(98.2, 98.35, T))
        K = k["K"]
    for d in (-1, 1):                                                          # tanduk
        t = T - t1 - 0.10 * (d > 0)
        if t > 0:
            q = RF + V(0.9 * d + 1.6 * d * min(t, 0.75), max(0.35, 7.4 + 1.2 * t - 9 * t * t), -0.6 - 1.2 * min(t, 0.75))
            Q = roll(-d * 5.5 * min(t, 0.85)) @ rot(2 * min(t, 0.85))
            tanduk(m, q, Q @ V(1.0 * d, 0.55, -0.1), Q @ V(-0.55 * d, 1.0, 0.18), 0.66 * SR, 0.085 * SR, JUBAH_UNGU, 10, 7, 0.03)
    t = T - t2
    o = RF + V(0, 0, -0.5)
    if t > 0:
        r = np.random.default_rng(84).random((8, 64))
        for j in range(64):                                                    # keping zirah
            a = 2 * pi * r[0, j]
            h = 0.4 + 5.6 * r[1, j]
            v = V(3.2 * sin(a), 1.5 * r[2, j], 3.2 * cos(a)) * (0.4 + r[3, j])
            q = RF + V(1.1 * sin(a), h, 0.9 * cos(a)) + v * min(t, 0.9) - V(0, 9 * t * t, 0)
            henti = q[1] < 0.12
            if henti:
                q[1] = 0.12
            w = min(t, 0.75)
            segi(m, q + (0.5 + 0.7 * r[4, j]) * np.array([[-0.5, -0.4, 0], [0.55, -0.3, 0], [0.45, 0.45, 0], [-0.35, 0.6, 0]]) @ (rot(6 * r[5, j]) @ (tilt(pi / 2) if henti else tilt(7 * w * r[6, j]) @ roll(5 * w * r[7, j]))).T, KACA_H, 0.3, 0.02)
        debu(m, RF, t, 4.5, 12, 1.1, 0.4)
        goyah = 0.05 * sin(5 * T)
        tokoh(m, T, "dulu", o, pi, [(-0.55, 1.30, 0.30), (0.55, 1.30, 0.30)], lean=0.10 + goyah, bank=goyah, nod=0.12 - 0.15 * ease(99.1, 99.4, T), id="d4", rasa=dict(mata=0.75 + 0.35 * ease(99.0, 99.3, T), sedih=0.7, senyum=-0.1, alis=0.4, buka=0.15))
    kurir(m, T, CZ + V(1.3, 0, -3.2), 0.35, None, tangan=[(-0.5, 1.45, 0.3), (0.5, 1.45, 0.3)], nod=-0.20 * (T < t2), id="k20", rasa=dict(mata=1.3, alis=0.7, buka=0.35, senyum=0.2))
    kotak_pizza(m, CZ + V(3.4, 0.09, 1.2), rot(-0.6), 1.05, 0.95, range(1, 8))
    pulih(m, T, RF + V(0, 2.4, -0.4), 2.8, 0.8 * (1 - ease(97.8, 99.4, T)), 21, 60, False)


def gigit(m, T):
    suasana(m, T, CZ + V(0, 3, -4), 0.10)
    reruntuh_dinding(m)
    c = CZ + V(-0.35, 0, -0.6)
    yaw = pi
    A = rot(yaw)
    kaki = [(c + A @ V(0.30 * d, 0, 0.95), None) for d in (-1, 1)]
    dekat = ease(100.15, 100.62, T)
    kena = 100.72
    kunyah = 0.30 * abs(sin(11 * T)) if T > kena else 0.8 * denyut(100.35, 100.8, T)
    haru = ease(101.0, 101.5, T)
    y = 1.12 + 0.42 * dekat - 0.30 * ease(101.0, 101.3, T)
    tg = [(-0.20, y, 0.70), (0.20, y, 0.70)]
    k, H = tokoh(m, T, "dulu", c, yaw, tg, feet=kaki, bob=-1.18, nod=0.05 - 0.15 * haru, id="d5", rasa=dict(mata=1.1 + 0.2 * dekat - 0.45 * haru, sedih=0.5 + 0.5 * haru, alis=0.6, senyum=0.55 * haru, buka=kunyah))
    irisan(m, c + A @ V(0, y + 0.10, 0.60), A @ tilt(0.35), 1.05)
    if haru > 0.05:                                                            # air mata
        for d in (-1, 1):
            for j in range(4):
                u = (0.9 * T + j / 4 + 0.13 * d) % 1
                q = k + H @ V(0.20 * d + 0.03 * d * u, -0.10 - 0.42 * u, 0.50 - 0.05 * u)
                bola(m, q, V(0.045, 0.062, 0.045) * haru * (1 - 0.3 * u), CAT, garis=0.012, v=LANGIT, n=9, b=7)
    q = c + V(1.55, 0, -0.1)
    B = rot(yaw + 0.35)
    kurir(m, T, q, yaw + 0.35, None, tangan=[(-0.45, 1.05, 0.40), tuple(rot(yaw + 0.35).T @ (c + V(0.42, 1.55, 0.10) - q))], feet=[(q + B @ V(0.28 * d, 0, 0.95), None) for d in (-1, 1)], bob=-1.18, turn=0.35, id="k21", rasa=dict(senyum=0.7, mata=0.95, alis=0.3, lirik=(0.5, 0)))
    kotak_pizza(m, c + V(-1.5, 0.09, 0.4), rot(pi + 0.3), 0.95, 0.95, range(2, 8))


# ------------------------------------------------------------ 15. penutup
def bulan_pulih(m, T):
    suasana(m, T)
    kena = 102.98
    u = ease(kena, kena + 0.55, T)
    bulan(m, BL, 16.0, 1.0 - u, m.eye + V(-4, 0, 0), T, 0.8 * (1 - ease(kena - 0.05, kena + 0.45, T)))
    s = 1.45
    f = lambda a: BL + np.stack((24 - 19 * (a - 102.2), -3.0 + 2.0 * np.sin(1.6 * (a - 102.2)), 20.0 + 5.0 * (a - 102.98) ** 2), -1)
    lag = np.linspace(-0.05, 0.50, 40)
    p = f(T - lag)
    d = unit(f(np.array(T + 0.05)) - f(np.array(T)))
    x = unit(np.cross(up, d))
    tt, xx, yy, r = naga(m, T, p, np.column_stack((x, np.cross(d, x), d)), 0.35 + 0.65 * sin(8 * T), s, 0.2, mata=1.0)
    i = 6
    penunggang(m, T, p[i] + r[i] * yy[i], -tt[i], -xx[i], yy[i], s, tangan=[None, (1.15, 2.0, 0.0)], rasa=dict(senyum=0.9, mata=1.0, buka=0.3), bawa=False)
    i = 11
    penunggang(m, T, p[i] + r[i] * yy[i] * 0.9, -tt[i], -xx[i], yy[i], s, nama="dulu", rasa=dict(senyum=0.9, mata=1.0, tawa=0.7), tangan=[(-0.7, 2.6, 0.1), (0.7, 2.6, 0.1)])
    c = BL + V(5.5, -0.5, 14.8)
    if T > kena - 0.1:
        q = np.random.default_rng(88).random((4, 170))
        w = np.clip((T - kena) * 1.6 - 0.5 * q[3], 0, 1)
        a = 2 * pi * q[0]
        z = unit(m.eye - BL)
        e = unit(np.cross(up, z))
        g = np.cross(z, e)
        rr = 16.3 * w * (0.5 + 0.5 * q[1])
        bara(m, BL + z * np.sqrt(np.maximum(16.4**2 - rr**2, 0))[:, None] + (rr * np.cos(a))[:, None] * e + (rr * np.sin(a))[:, None] * g, 0.30 * np.sin(pi * w), 5)
    q = np.random.default_rng(14).random((3, 60))
    bara(m, BL + np.stack(((q[0] - 0.5) * 110, (q[1] - 0.5) * 80, -34 - 30 * q[2]), 1), 0.18 * (0.5 + q[2]), 3)


KE = KT + V(10.2, 0.13, 21.0)


def pulang(m, T):
    suasana(m, T, KE + V(-3.5, 3.5, 0), 0.13)
    skuter_parkir(m)
    tiang_cahaya(m, KE, 1.7, T, 1 - ease(104.75, 105.2, T))
    for j, (n, x, z) in enumerate((("kurir", -0.2, -0.75), ("dulu", 0.2, 0.85))):
        t0 = 104.45 + 0.12 * j
        y = max(0.0, 15 * (t0 - T))
        t = T - t0
        lentur = max(0.0, 1 - 4.0 * abs(t - 0.12)) if t > -0.1 else 0
        c = KE + V(x, y, z)
        kaki = [(c + V(0.1 * d, 0.15 + 0.2 * (d > 0), 0.22 * d), None) for d in (-1, 1)] if y > 0 else None
        if n == "kurir":
            kurir(m, T, c, -pi / 2 + 0.15, None, tangan=[(-0.75, 2.2 - 0.7 * (y == 0), 0.2), (0.75, 2.2 - 0.7 * (y == 0), 0.2)], feet=kaki, bob=-0.45 * lentur, id="k22" + "a" * (y > 0), rasa=dict(mata=1.2, senyum=0.6, buka=0.4))
        else:
            tokoh(m, T, "dulu", c, -pi / 2 - 0.15, [(-0.75, 2.2 - 0.7 * (y == 0), 0.2), (0.75, 2.2 - 0.7 * (y == 0), 0.2)], feet=kaki, bob=-0.45 * lentur, id="d6" + "a" * (y > 0), turn=0.4 * ease(104.9, 105.3, T), rasa=dict(mata=1.35, senyum=0.8, buka=0.5, alis=0.7))
        debu(m, KE + V(x, 0, z), t, 1.8, 8, 0.7)


def akhir(m, T):
    """Di depan kedai: tagihan yang belum dibayar."""
    suasana(m, T, KE + V(-3.5, 3, 0), 0.05)
    c = KE + V(0, 0, 0)
    mj = c + V(-0.9, 0, 1.0)
    putar(m, mj, [0.45, 0.12, 0.10, 0.12, 0.85, 0.88, 0.02], [0, 0.08, 0.5, 1.10, 1.18, 1.26, 1.27], CAT, MERAH, garis=0.03, n=29)
    pizza(m, mj + V(0.0, 1.34, 0), rot(0.3), 1.0, range(3, 8))
    # dewa melayang sambil makan, pura-pura tidak dengar
    g = c + V(-0.2, 0.40 + 0.10 * sin(1.7 * T), -1.62)
    yw = -pi / 2 + 0.75
    A = rot(yw)
    ky = 0.35 * abs(sin(12 * T))
    tokoh(m, T, "dewi", g, yw, [(-0.60, 1.35, 0.25), (0.20, 2.28, 0.68)], feet=[(g + A @ V(0.17 * d, 0.02, 0.05 * d), None) for d in (-1, 1)], turn=0.30 * ease(107.0, 107.4, T), id="dw2", rasa=dict(mata=0.8, buka=ky, senyum=0.5, lirik=(0.8 - 1.6 * ease(107.0, 107.3, T), 0.2)))
    irisan(m, g + A @ V(0.18, 2.38, 0.74), A @ tilt(-0.5), 0.95)
    # pengantar pizza menyodorkan tagihan
    o = c + V(0.15, 0, 0.0)
    yk = -pi / 2 - 0.10
    B = rot(yk)
    kesal = ease(105.7, 106.0, T)
    tg = V(0.42, 2.05, 0.72)
    kurir(m, T, o, yk, None, tangan=[(-0.68, 1.22, 0.10), tuple(tg)], turn=0.55 - 0.55 * ease(107.1, 107.5, T), nod=0.02, id="k23", rasa=dict(mata=0.72, marah=0.75 * kesal, senyum=-0.65, alis=0.0, lirik=(0.7 - 0.7 * ease(107.1, 107.5, T), 0.1)))
    n = 1.35
    w = o + B @ (V(*tg) + V(0, 0.05, 0.10))
    q = np.array([[w + B @ V(-0.20, 0, 0), w + B @ V(0.20, 0, 0)], [w + B @ V(-0.20, -0.5 * n, 0.03 * sin(5 * T)), w + B @ V(0.20, -0.5 * n, 0.03 * sin(5 * T))], [w + B @ V(-0.20, -n, 0.10 * sin(5 * T + 1)), w + B @ V(0.20, -n, 0.10 * sin(5 * T + 1))]])
    N = np.broadcast_to(B @ V(0, 0, 1), q.shape)
    m.add(q[::-1], CAT, KERTAS, N)
    m.add(q[::-1][:, ::-1] - 0.01 * N, CAT, KERTAS, -N)
    for j in range(7):
        y = -0.15 - 0.15 * j
        m.rod(w + B @ V(-0.14, y, 0.02), w + B @ V(0.14 - 0.10 * (j % 3) / 2, y, 0.02), 0.012, CAT, ARANG if j < 6 else MERAH, 6)
    # pahlawan lama makan dengan bahagia
    d_ = c + V(0.1, 0, 1.62)
    yd = -pi / 2 - 0.65
    C = rot(yd)
    tokoh(m, T, "dulu", d_, yd, [(-0.20, 2.20, 0.66), (0.62, 1.55, 0.45)], id="d7", bob=0.03 * abs(sin(6 * T)), rasa=dict(tawa=0.0, mata=0.35, senyum=0.7, buka=0.35 * abs(sin(10 * T))))
    irisan(m, d_ + C @ V(-0.18, 2.32, 0.70), C @ tilt(-0.5), 0.95)
    irisan(m, d_ + C @ V(0.62, 1.66, 0.50), C @ tilt(-0.1), 0.95)


# ------------------------------------------------------------ kamera
def di(z, *k):
    return [(t, tuple(z + V(*e)), tuple(z + V(*q)), f, *b) for t, e, q, f, *b in k]


def ikut_terbang(*k):
    """Kamera mengitari naga: (detik, sudut, jarak, tinggi, lensa, miring)."""
    x = PchipInterpolator([q[0] for q in k], np.array([q[1:] for q in k], float))
    out = []
    for t in np.linspace(k[0][0], k[-1][0], 38):
        a, r, y, f, b = x(t)
        c = jalur(t)
        a = np.deg2rad(a)
        out.append((t, tuple(c + V(r * sin(a), y, r * cos(a))), tuple(c + V(0, 1.0, 1.0)), f, b))
    return out


SHOTS = [
    bidik("hadap", di(CZ, (0, (-1.7, 1.35, -13.2), (0.15, 4.5, -3.0), 56, -2), (0.8, (-0.6, 1.3, -12.8), (0.2, 4.6, -3.0), 55, 0), (1.55, (0.7, 1.25, -12.2), (0.25, 4.7, -3.0), 54, 2)), "dusk", tuple(CZ), 26, 0.22),
    bidik("panggil", di(KT, (1.50, (12.9, 2.2, -7.2), (11.6, 2.35, -1.8), 50, 1), (2.15, (11.4, 2.0, -7.6), (11.5, 2.5, -1.8), 50, 0), (3.0, (8.4, 1.4, -7.4), (11.7, 3.3, -1.9), 55, -3), (3.7, (6.0, 2.4, -4.6), (11.8, 4.2, -1.9), 58, 1), (4.4, (5.6, 7.0, -1.0), (11.5, 6.6, -1.9), 60, 4), (5.2, (6.6, 14.5, 1.6), (11.4, 12.0, -1.9), 58, 2)), "dusk", tuple(KT + V(10, 0, -2)), 24, 0.24, ((2.2, 4.8),)),
    bidik("dewa", di(KD, (5.15, (0.6, 3.2, 9.6), (0.25, 2.5, -1.0), 50, 2), (6.4, (0.2, 2.9, 8.4), (0.0, 2.45, -1.2), 49, 0), (7.6, (-0.2, 2.6, 5.6), (-0.8, 2.6, -1.9), 47, 0), (8.5, (0.2, 2.6, 4.9), (-1.6, 2.65, -2.2), 48, 0), (9.65, (0.5, 2.6, 4.4), (-2.3, 2.7, -2.4), 48, -1)), "noon", tuple(KD), 16, 0.30),
    bidik("jawab", di(KD, (9.6, (0.5, 2.5, -1.3), (1.2, 2.35, 2.5), 48, 1), (11.0, (0.4, 2.45, -0.9), (1.2, 2.4, 2.5), 46, 0), (12.1, (0.3, 2.4, -0.6), (1.2, 2.4, 2.5), 45, -1)), "noon", tuple(KD), 16, 0.30),
    bidik("iris", di(KD, (12.05, (6.6, 2.9, 0.9), (0.15, 2.15, 0.35), 51, 1), (12.9, (6.1, 2.8, 0.4), (0.0, 2.25, 0.0), 50, 0), (13.6, (4.6, 2.75, 1.5), (-0.7, 2.6, -1.7), 45, 0), (14.6, (3.6, 2.7, 1.8), (-0.8, 2.65, -1.9), 43, -1)), "noon", tuple(KD), 16, 0.28),
    bidik("skill", di(KD, (14.5, (5.6, 3.1, -0.9), (0.95, 2.2, 0.75), 53, 2), (15.8, (5.0, 2.9, -1.4), (1.1, 2.15, 1.0), 51, 0), (17.0, (3.6, 2.6, -2.0), (1.2, 1.95, 0.9), 50, -1), (18.4, (2.6, 2.5, -2.4), (1.2, 2.0, 0.9), 50, -1), (19.85, (1.6, 2.5, -2.8), (1.25, 2.1, 1.0), 50, 0)), "noon", tuple(KD), 16, 0.30),
    bidik("mendarat", [(19.8, (3.6, 3.4, 11.8), (0, 6.6, 0), 56, 3), (20.6, (2.6, 2.3, 10.8), (0, 3.4, 0), 55, 0), (21.2, (0.6, 2.1, 9.6), (0, 2.0, 0), 53, -2), (22.6, (-2.6, 2.4, 7.4), (0, 1.9, 0.2), 51, -1), (24.0, (-1.8, 3.3, 5.3), (0, 1.9, 0.6), 50, 1), (25.0, (-0.6, 3.7, 4.6), (0, 1.9, 0.7), 50, 2)], "noon", (0, 0, 0), 22, 0.24, ((19.9, 21.2),)),
    bidik("dipakai", [(24.95, (-2.2, 2.4, 6.6), (0.5, 2.75, 0.2), 48, 1), (25.8, (-0.9, 2.5, 6.0), (0.6, 2.75, 0.2), 47, 0), (26.45, (0.2, 2.6, 5.5), (0.8, 2.75, 0.2), 47, -1)], "noon", (0, 0, 0), 22, 0.26),
    bidik("rusak", [(26.4, (22, 14, 96), (4, 14, 150), 60, 6), (27.3, (12, 9, 130), (-10, 20, 200), 61, 2), (28.2, (-4, 14, 168), (-20, 28, 250), 61, -5), (29.4, (-14, 22, 206), (-34, 42, 300), 60, -3)], "noon", (0, 0, 150), 60, 0.24, ((26.4, 29.4),)),
    bidik("kastel", di(PK, (29.35, (17.5, 3.0, 17.0), (3.0, 7.0, 0.0), 57, 3), (30.4, (13.0, 2.6, 19.5), (1.4, 7.2, -1.0), 57, 0), (31.4, (6.5, 2.4, 21.0), (0.6, 7.2, -2.0), 57, -3), (32.4, (0.5, 3.6, 21.5), (0.6, 7.0, -2.0), 58, -2)), "noon", tuple(PK), 30, 0.22),
    bidik("gunung", di(PK, (32.35, (-9.0, 3.2, 23.5), (1.6, 7.4, -2.0), 57, -2), (32.9, (-6.6, 3.4, 22.8), (2.2, 6.4, -1.0), 57, 0), (33.4, (-4.0, 3.8, 22.0), (3.4, 5.6, 0.0), 56, 2)), "noon", tuple(PK), 30, 0.18),
    bidik("bulan_tos", di(BL, (33.3, (13, -8, 49), (8, -6, 0), 57, 6), (34.0, (10, -2, 46), (6.5, -3.0, 0), 56, 2), (34.75, (7.4, 0.6, 42.5), (4.6, -0.8, 0), 55, 0), (35.4, (4, 2.2, 39.5), (2.4, 0.0, 0), 55, -4)), "dawn", tuple(BL), 30, 0.18, ((33.5, 34.7),)),
    bidik("jembatan", [(t, (x, y, lari_j(t) + dz), (0, ya, lari_j(t) + da), f, b) for t, x, y, dz, ya, da, f, b in ((35.35, 5.0, 2.6, -7.0, 1.6, 2.6, 58, 5), (36.2, 8.6, 3.4, 0.5, 1.5, 1.9, 58, 2), (37.1, 7.2, 2.0, 7.5, 1.6, 0.8, 57, -3), (38.1, 1.6, 1.7, 9.6, 1.9, 0.0, 55, 0), (39.35, -4.6, 3.4, 7.4, 1.7, 0.0, 55, 4))], "noon", (0, 0, 42), 34, 0.20, ((35.4, 39.2),)),
    bidik("pedang", di(PD, (39.3, (1.6, 1.7, 5.6), (0.35, 1.7, 0.0), 49, -2), (40.3, (0.2, 1.7, 5.2), (0.4, 1.8, 0.0), 47, 0), (41.0, (-1.2, 1.4, 5.2), (0.7, 2.5, 0.0), 50, 2), (41.6, (-2.0, 1.2, 5.3), (0.8, 2.9, 0.0), 51, 3)), "noon", tuple(PD), 16, 0.24),
    bidik("tulang", [(41.55, (-5.2, 2.2, 78.6), (0.2, 1.5, 83.8), 50, -2), (42.6, (-4.4, 2.0, 77.4), (0.0, 1.8, 84.0), 51, 0), (43.4, (-5.6, 2.2, 74.4), (0, 4.0, 86.0), 56, 2), (44.3, (-3.2, 1.6, 71.8), (0, 5.0, 86.0), 59, 0), (45.0, (0.6, 1.3, 73.0), (0, 4.6, 84.0), 60, -2), (45.6, (1.9, 1.3, 74.0), (0.1, 4.2, 82.0), 60, -2), (46.6, (1.6, 1.4, 74.4), (0.1, 4.0, 82.0), 59, 0)], "noon", (0, 0, 86), 26, 0.22, ((43.0, 45.3),)),
    bidik("terbang", ikut_terbang((46.55, 195, 19, 4.0, 58, 6), (47.4, 165, 18, 10.0, 59, 8), (48.2, 110, 18, 10.5, 59, 2), (49.0, 40, 18, -1.5, 60, -8), (49.8, 10, 21, 5.0, 60, -5), (50.55, -40, 25, 9.0, 60, 3)), "noon", (0, 10, 200), 80, 0.16, ((46.6, 50.5),)),
    bidik("tabrak", di(CZ, (50.5, (5.4, 3.2, 7.5), (0.2, 5.6, -20), 60, -3), (51.2, (4.0, 2.6, 5.6), (0.2, 5.6, -20), 60, 0), (51.7, (2.4, 1.7, 3.0), (-0.2, 4.0, -14), 60, 4), (52.3, (1.2, 1.7, 2.4), (-0.4, 2.0, -8), 56, 1)), "dusk", tuple(CZ - V(0, 0, 8)), 30, 0.17, ((51.0, 52.1),)),
    bidik("adu", busur((52.25, CZ, 116, 13.0, 3.2, CZ + V(0, 4.0, 0.2), 58, -2), (53.4, CZ, 106, 12.8, 2.7, CZ + V(0, 3.9, -0.2), 57, 0), (54.8, CZ, 102, 12.2, 3.0, CZ + V(0, 3.9, -0.5), 57, 1), (56.0, CZ, 114, 12.6, 3.3, CZ + V(0.2, 3.9, -0.5), 57, 1), (57.2, CZ + V(1.5, 0, 0), 150, 12.4, 3.2, CZ + V(2.2, 3.7, 2.0), 56, 1), (58.35, CZ + V(2, 0, 0.5), 172, 12.6, 3.0, CZ + V(2.6, 3.5, 2.6), 55, 0)), "dusk", tuple(CZ), 26, 0.24, ((56.0, 57.4),)),
    bidik("makasih", di(CZ, (58.3, (6.6, 2.6, -7.6), (3.6, 3.2, 2.8), 55, 1), (59.4, (5.2, 2.7, -7.0), (2.4, 4.2, 3.0), 54, 0), (60.2, (4.2, 4.2, -4.4), (0.9, 6.0, 2.8), 50, -1), (61.45, (3.8, 5.0, -3.0), (0.8, 6.3, 2.8), 48, -2)), "dusk", tuple(CZ), 26, 0.24),
    bidik("duel", busur((61.4, CZ + V(0, 0, 0.5), 60, 11.0, 2.6, CZ + V(0, 3.6, 0.6), 58, 4), (62.0, CZ + V(0, 0, -1.5), 100, 10.5, 1.8, CZ + V(0, 3.4, -1.0), 58, 7), (62.6, CZ + V(0, 0, -3.2), 145, 10.0, 2.4, CZ + V(0, 3.2, -3.0), 58, 1), (63.2, CZ + V(0, 0, -4.5), 200, 9.6, 3.4, CZ + V(0, 3.0, -4.8), 58, -7), (63.7, CZ + V(0, 0, -3.6), 245, 12.2, 1.9, CZ + V(0, 3.7, -3.9), 59, -4), (BENTUR, CZ + V(0, 0, 0), 270, 13.0, 1.7, CZ + V(0, 4.0, -0.5), 59, 0), (64.6, CZ, 288, 14.4, 3.4, CZ + V(0, 3.6, -0.6), 60, 4), (65.1, CZ, 300, 15.0, 4.4, CZ + V(0, 3.4, -0.8), 60, 3)), "dusk", tuple(CZ), 28, 0.15, ((61.4, 65.0),), ((61.8, 63.4), (63.7, 64.3))),
    bidik("menara_", di(CZ, (65.05, (6.0, 1.5, -10.5), (-5.0, 6.5, 0.6), 60, -4), (66.0, (4.4, 1.3, -10.2), (-4.4, 7.4, 0.4), 62, -2), (67.2, (2.6, 1.1, -8.6), (-1.8, 5.6, -1.0), 62, 2), (68.2, (1.8, 1.1, -7.6), (0.0, 3.9, -2.2), 59, 0), (69.1, (2.6, 1.2, -7.2), (0.2, 3.6, -2.2), 56, -2), (69.9, (5.0, 1.8, -9.0), (-2.6, 6.0, -0.6), 61, -4), (70.9, (7.4, 3.4, -11.4), (-5.4, 8.0, 1.4), 62, 1), (71.8, (7.6, 4.6, -12.0), (-5.0, 7.6, 1.4), 61, 3)), "dusk", tuple(CZ - V(4, 0, 0)), 30, 0.20, ((66.5, 68.3), (69.3, 71.0))),
    bidik("tinju", di(CZ, (71.75, (4.4, 1.3, -10.0), (-0.5, 4.4, 0.0), 58, 4), (72.8, (3.0, 1.0, -9.8), (-0.6, 4.7, 0.0), 58, 1), (73.9, (2.2, 1.3, -9.8), (-0.4, 4.3, -0.4), 57, 0), (75.0, (1.4, 1.9, -9.8), (0.3, 3.9, -0.8), 56, -1), (75.75, (1.2, 2.1, -9.6), (0.4, 4.0, -0.8), 55, -1)), "dusk", tuple(CZ), 24, 0.24),
    bidik("pepperoni", di(CZ, (75.65, (2.6, 4.6, -7.2), (0.1, 6.2, -0.4), 47, 1), (76.7, (2.0, 4.9, -6.3), (0.0, 6.25, -0.4), 45, 0), (77.7, (1.5, 5.1, -5.7), (0.0, 6.3, -0.4), 44, 0)), "dusk", tuple(CZ), 24, 0.30),
    bidik("tunggu", di(CZ, (77.65, (2.3, 2.3, -10.4), (-0.1, 3.5, -3.8), 53, 1), (78.9, (1.7, 2.3, -9.8), (-0.1, 3.5, -3.8), 52, 0), (80.15, (1.1, 2.4, -9.2), (-0.1, 3.5, -3.8), 51, -1)), "dusk", tuple(CZ), 24, 0.30),
    bidik("datang", di(KB, (80.1, (4.6, 1.8, 8.4), (0, 3.2, 0), 53, 3), (81.2, (1.6, 1.6, 8.6), (0, 2.6, 0), 52, 0), (82.4, (-1.6, 1.9, 8.2), (0, 2.4, 0), 51, -2)), "dawn", tuple(KB), 20, 0.26),
    bidik("sentuh_", di(KB, (82.3, (-2.3, 2.0, 11.0), (-2.1, 1.35, 4.6), 49, 1), (83.2, (-1.8, 2.0, 11.0), (-1.75, 1.35, 4.6), 49, 0), (83.9, (0.3, 2.0, 11.0), (0.2, 1.35, 4.6), 49, 0), (84.6, (2.5, 2.0, 11.0), (2.3, 1.35, 4.6), 49, 0), (85.3, (2.0, 2.1, 9.2), (1.8, 1.9, 4.2), 46, -1)), "dawn", tuple(KB), 20, 0.26),
    bidik("sendiri", di(KB + V(0, 0, 130), (85.2, (1.6, 2.4, 5.4), (0, 1.5, 0), 47, 0), (86.6, (3.0, 2.8, 7.0), (0, 1.3, 0), 49, 1), (88.4, (5.4, 4.2, 11.0), (0, 0.9, 0), 52, 3)), "dusk", tuple(KB + V(0, 0, 130)), 18, 0.30),
    bidik("roti", di(CZ, (88.35, (2.2, 4.4, -5.8), (-0.9, 4.6, 5.6), 50, 1), (90.0, (0.6, 4.2, -5.0), (-1.0, 4.4, 5.4), 48, 0), (91.2, (-0.8, 4.2, -4.6), (-1.0, 4.4, 5.4), 47, 0), (92.1, (-1.8, 4.3, -4.4), (-1.0, 4.5, 5.4), 46, -1)), "dusk", tuple(CZ + V(0, 0, 4)), 22, 0.28),
    bidik("marah", di(CZ, (92.05, (-2.8, 3.6, -8.0), (-0.2, 5.6, 0.4), 50, -3), (92.8, (-1.6, 3.7, -7.0), (-0.2, 5.5, 0.4), 48, 0), (93.6, (-0.8, 3.8, -6.6), (-0.2, 5.3, 0.4), 47, 1)), "dusk", tuple(CZ), 24, 0.24),
    bidik("perbaiki", busur((93.55, CZ + V(0, 0, -1.0), 278, 10.8, 2.6, CZ + V(0, 3.5, -1.5), 55, 2), (94.6, CZ + V(0, 0, -1.0), 268, 10.2, 2.6, CZ + V(0, 3.5, -1.0), 54, 0), (95.6, CZ + V(0, 0, -1.0), 250, 10.4, 2.4, CZ + V(0, 3.6, -0.8), 55, -3), (96.6, CZ + V(0, 0, -1.0), 224, 11.2, 2.8, CZ + V(0, 3.8, -0.8), 56, -3), (97.4, CZ + V(0, 0, -1.0), 206, 11.6, 3.4, CZ + V(0, 3.8, -0.8), 56, 0)), "dusk", tuple(CZ), 26, 0.24, ((95.2, 97.2),)),
    bidik("rontok", di(CZ, (97.35, (-4.2, 2.6, -10.4), (0.0, 3.9, 0.2), 53, -2), (98.5, (-2.6, 2.3, -9.2), (0.1, 3.2, 0.0), 51, 0), (99.55, (-1.4, 2.1, -7.0), (0.2, 2.1, 0.0), 48, 1)), "dusk", tuple(CZ), 24, 0.26),
    bidik("gigit", di(CZ, (99.5, (-1.6, 2.0, -5.6), (0.2, 1.75, -0.7), 47, -1), (100.8, (-0.9, 1.9, -4.9), (0.0, 1.75, -0.7), 45, 0), (102.5, (0.1, 1.9, -4.6), (0.0, 1.8, -0.7), 45, 1)), "dusk", tuple(CZ), 20, 0.30),
    bidik("bulan_pulih", di(BL, (102.4, (18, -5, 52), (9, -1, 0), 57, 5), (103.0, (11, -2, 50), (4, 0, 0), 57, 0), (103.85, (1, 3, 49), (-3, 0.5, 0), 57, -5)), "dawn", tuple(BL), 36, 0.18, ((102.5, 103.8),)),
    bidik("pulang", di(KE, (103.8, (-8.2, 1.7, 4.6), (0, 4.4, 0), 56, 3), (104.6, (-7.6, 1.6, 2.6), (0, 2.4, 0), 53, 0), (105.65, (-6.8, 1.8, 0.4), (0, 2.1, 0), 51, -1)), "dusk", tuple(KE), 20, 0.24),
    bidik("akhir", di(KE, (105.6, (-10.2, 2.4, -2.6), (0.0, 1.95, -0.05), 50, -1), (107.0, (-9.9, 2.4, -0.8), (0.0, 1.95, 0.0), 49, 0), (108.7, (-9.3, 2.4, 0.8), (0.0, 1.95, 0.0), 48, 1)), "noon", tuple(KE), 20, 0.30),
]
ISI = {s.name: globals()[s.name] for s in SHOTS}


def animate(m, t):
    ISI[m.shot](m, t)


CUES = [                                                                       # isyarat bawaan mesin; ski, wind, rumble tidak dipakai (terdengar seperti desis)
    (0.05, "thump"), (1.60, "click"), (2.10, "chime"), (3.35, "click"), (5.20, "thump"), (5.25, "step"), (8.45, "click"), (12.0, "click"), (12.62, "pass"), (13.10, "click"),
    (14.9, "chime"), *[(round(17.55 + 0.09 * j, 2), "click") for j in range(8)], (18.30, "chime"), (19.05, "click"),
    (20.1, "pass"), (20.72, "thump"), (22.35, "click"), (25.75, "chime"),
    *[(round(29.63 + 0.56 * j, 2), "thump") for j in range(3)], (31.05, "pass"), (31.46, "thump"), (32.46, "crack"), *[(round(32.7 + 0.13 * j, 2), "thump") for j in range(5)],
    (34.4, "pass"), (34.80, "thump"),
    *[(round(36.30 + 0.2772 * j, 3), "step") for j in range(8)], *[(round(36.42 + 0.2772 * j, 2), "click") for j in range(8)],
    (39.5, "click"), (40.28, "chime"), (40.75, "pass"), (41.08, "chime"), (43.25, "chime"), *[(round(43.2 + 0.11 * j, 2), "click") for j in range(10)], (45.05, "thump"),
    (46.6, "pass"), (48.2, "pass"), (49.8, "pass"), (51.22, "thump"), (51.22, "crack"), (51.88, "thump"), (51.9, "step"),
    (52.35, "pass"), (53.9, "chime"), (54.95, "click"), (55.95, "chime"), (57.42, "thump"), (57.6, "thump"), (58.9, "click"), (59.35, "chime"), (59.36, "thump"),
    (61.45, "pass"), *[(h, k) for h in HANTAM for k in ("thump", "crack")], (63.75, "pass"), (BENTUR, "thump"), (BENTUR, "crack"),
    (65.35, "pass"), (65.62, "crack"), (68.18, "thump"), (69.25, "chime"), (71.0, "thump"), (71.05, "click"), (72.0, "pass"),
    (80.45, "thump"), (80.8, "chime"), (82.3, "chime"), (84.62, "crack"), *[(round(85.9 + 0.17 * j, 2), "click") for j in range(10)],
    (89.9, "click"), (90.62, "thump"), (91.12, "thump"), (91.55, "thump"),
    (94.4, "click"), (95.74, "chime"), (96.3, "chime"), (98.02, "thump"), (98.12, "thump"), (98.05, "click"), (100.72, "click"), (100.84, "click"), (101.6, "chime"),
    (102.6, "pass"), (103.1, "chime"), (104.15, "chime"), (104.45, "thump"), (104.57, "thump"), (105.8, "click"), (107.2, "click"),
]
scene = Scene(length=108.7, fps=30, music=0.0, audio_start=0, shots=SHOTS, world=dunia, animate=animate, cast=tuple(K_.SPEC.values()), signs=(desa.TEKS, "PIZZA"),
              shader=Path(__file__).with_name("langit.glsl").read_text(encoding="utf-8"), cues=sorted(CUES))
