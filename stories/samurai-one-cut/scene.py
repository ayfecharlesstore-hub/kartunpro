"""My Sword Cuts Anything, But Only Once a Day. Waktu di berkas ini = waktu video. Mesin repo tidak diubah.

Peta: gerbang terakhir di (0,0,0) membentang sepanjang z; padang bunga merah di x < 0, halaman benteng di x > 0.
Taman latihan dan kuil di (0,0,1000), kantor di (0,0,2000). Pasukan oni dan matahari terbit datang dari -x."""

import sys
from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "umum"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine.animation import steps  # noqa: E402
from engine.camera import Shot  # noqa: E402
from engine.core import V, ease, eye3, lerp, roll, rot, tilt, unit, up  # noqa: E402
from engine.scene import Scene  # noqa: E402
import tokoh as K_  # noqa: E402
from jepang import *  # noqa: E402,F403
from tokoh import bicara, melangkah, tokoh  # noqa: E402
from scipy.interpolate import PchipInterpolator  # noqa: E402
from engine.lighting import SUNS  # noqa: E402

# arah matahari cerita ini: dari sisi kamera (+z), supaya wajah terang. Berkas mesin tidak disentuh.
SUNS.update(taman=((-0.42, 0.58, 0.70), 0.0, 0.0), pagi=((-0.55, 0.36, 0.75), 0.75, 0.0), senja=((0.22, 0.42, 0.88), 0.80, 0.16), malam=((0.30, 0.62, 0.72), 0.0, 0.94), fajar_=((-0.60, 0.40, 0.70), 0.9, 0.0))

G, LT, KT = V(0, 0, 0), V(0, 0, 1000.0), V(0, 0, 2000.0)
BARAT, TIMUR = -pi / 2, pi / 2                                                 # menghadap -x, +x
MENARA = V(-27.0, 0, -15.0)                                                    # menara jaga di padang
PAG, LON = V(14.0, 0, -27.0), V(34.0, 0, -21.0)                                # pagoda, rumah lonceng
ARAH_2 = unit(V(-257.5, 0, 25.6))                                               # arah tebasan terakhir: halaman -> gunung
M1, M2 = LT + V(14, 0, -205), V(-245.0, 0, 26.0)                               # gunung hari pertama, gunung terakhir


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
    """Kamera mengitari pusat: (detik, pusat, sudut derajat, jarak, tinggi, titik lihat, lensa, miring). Sudut 0 = sisi +z, 90 = sisi +x."""
    k = np.array([np.r_[t, p, a, r, y, q, f, b] for t, p, a, r, y, q, f, b in kunci], float)
    h = PchipInterpolator(k[:, 0], k[:, 1:])
    hasil = []
    for t in np.linspace(k[0, 0], k[-1, 0], int((k[-1, 0] - k[0, 0]) / langkah) + 2):
        x = h(t)
        a = np.deg2rad(x[3])
        hasil.append((t, (x[0] + x[4] * sin(a), x[1] + x[5], x[2] + x[4] * cos(a)), tuple(x[6:9]), x[9], x[10]))
    return hasil


def di(z, *k):
    return [(t, tuple(z + V(*e)), tuple(z + V(*q)), f, *b) for t, e, q, f, *b in k]


def denyut(a, b, T):
    return sin(pi * (T - a) / (b - a)) if a < T < b else 0.0


def kw(T, *k):
    """Nilai di antara kunci (detik, nilai...), halus."""
    t = np.array([q[0] for q in k], float)
    v = np.array([np.atleast_1d(np.asarray(q[1] if len(q) == 2 else q[1:], float)) for q in k])
    x = PchipInterpolator(t, v)(np.clip(T, t[0], t[-1]))
    return float(x[0]) if x.shape == (1,) else x


def suasana(m, T, pusat=(0, 0, 0), cahaya=0.0, belahan=0.0):
    m.uniforms["glint"], m.uniforms["flash"], m.uniforms["burst"], m.uniforms["tm"] = float(belahan), cahaya, tuple(map(float, pusat)), T


def debu(m, c, t, r=2.0, n=8, umur=0.8, kuat=0.45):
    if 0 < t < umur:
        u = t / umur
        for j in range(n):
            a = 2 * pi * j / n
            m.air.emit(np.asarray(c, float) + V(r * u**0.6 * sin(a), 0.25 + 0.9 * u, r * u**0.6 * cos(a)), 0.35 + 0.35 * r * u, kuat * (1 - u), 3, j / n)


def benturan(m, c, t, benih=0, kuat=1.0, warna=3):
    """Percikan dua senjata beradu."""
    if 0 <= t < 0.9:
        percik(m, c, t, int(46 * kuat), 8.5 * kuat**0.5, benih, warna, 0.6, 0.075 * kuat**0.4, 6)
        if t < 0.22:
            kilau(m, c + 0.7 * unit(m.eye - c), 0.78 * kuat**0.5 * (1 - t / 0.22) ** 0.6, m.eye, 0.3 * benih)


def tapak(p0, arah, s, L, yaw=0.0, lebar=0.17):
    """Telapak yang benar-benar melangkah: s = jarak tempuh, L = panjang langkah."""
    arah = np.asarray(arah, float)
    return steps(s / L, lambda j, d: p0 + arah * (j + 0.5) * L + rot(yaw) @ V(lebar * d, 0, 0))


def lari_kaki(o, yaw, f, L=0.62, naik=0.38, lebar=0.18):
    return [(o + rot(yaw) @ V(lebar * d, max(0.0, sin(pi * f + (d > 0) * pi)) * naik + 0.02, cos(pi * f + (d > 0) * pi) * L), None) for d in (-1, 1)]


def kuda_kuda(o, yaw, w=0.34, z=0.36, y=0.0):
    return [(o + rot(yaw) @ V(w * d, y + 0.01, -z * d), None) for d in (-1, 1)]


def ke(a, b):
    return float(np.arctan2(b[0] - a[0], b[2] - a[2]))


# ------------------------------------------------------------ dunia
def dataran(m, c, r, n=61):
    a = np.linspace(-1, 1, n)
    a = np.sign(a) * np.abs(a) ** 1.5 * r
    X, Z = np.meshgrid(a, a)
    p = np.stack((X, 0 * X, Z), 2) + c
    if np.cross(p[1, 0] - p[0, 0], p[0, 1] - p[0, 0])[1] < 0:
        p = p[:, ::-1]
    m.add(p, TANAH, 0, np.broadcast_to(up, p.shape), p, False)


def dunia(m):
    dataran(m, G, 330)
    dataran(m, LT, 330)
    for s in (-1, 1):
        tembok_benteng(m, s)
    r = np.random.default_rng(3).random((4, 1500))                             # bunga merah di padang
    p = np.stack((-9 - 62 * r[0], 0 * r[0], 70 * (r[1] - 0.5)), 1)
    p = p[np.abs(p[:, 2]) > 4.6]
    Cetakan(bunga_merah).taruh(m, p, r[2][: len(p)] * 6, 0.9 + 0.6 * r[3][: len(p)])
    for x, z, w, a in ((52, 14, 11, -pi / 2), (50, 34, 10, -pi / 2), (30, 38, 11, pi), (12, 34, 10, pi), (56, -8, 11, -pi / 2)):
        rumah_kertas(m, V(x, 0, z), w, 6.5, 4.0, rot(a))
    for j, (x, z) in enumerate(((22, 26), (58, 6), (62, 26), (6, 24), (6, -46), (52, -36))):
        sakura(m, V(x, 0, z), 7.0 + (j % 3), j)
    for x, z in ((9, 7.5), (9, -7.5), (24, 8.5), (24, -8.5)):
        if (x, z) != (24, 8.5):
            lentera(m, V(x, 0, z), 1.15)
    # taman latihan dan kuil
    rumah_kertas(m, LT + V(-15.5, 0, -8), 11, 7, 4.4, rot(pi / 2 - 0.25))
    rumah_kertas(m, LT + V(16.5, 0, 2), 11, 7, 4.4, rot(-pi / 2 + 0.1))
    torii(m, LT + V(0, 0, -19), 1.35)
    for j, (x, z, h) in enumerate(((-9.5, -15, 7), (10, -14, 8), (-18, 5, 8), (15, 13, 7), (-13, 14, 7), (24, -10, 9), (-26, -14, 9))):
        sakura(m, LT + V(x, 0, z), h, j + 9)
    for x, z in ((-4.8, -13.8), (4.8, -13.8), (-12.5, 5), (12, 8)):
        lentera(m, LT + V(x, 0, z))
    # kantor
    kotak(m, KT + V(0, -0.1, 0), (16, 0.2, 14), CAT, JUBAH_BIRU, garis=0)
    kotak(m, KT + V(0, 3.5, -5.2), (16, 7.4, 0.3), CAT, LANGIT, garis=0.04)
    for x in (-5.4, 0.0, 5.4):
        kotak(m, KT + V(x, 4.0, -5.0), (3.9, 3.2, 0.2), CAT, KERTAS, garis=0.03)
        m.box(KT + V(x, 4.0, -4.95), (3.6, 2.9, 0.2), KACA, 0)
        m.box(KT + V(x, 4.0, -4.82), (0.10, 2.9, 0.1), CAT, KERTAS)
    kotak(m, KT + V(-7.8, 3.5, 0), (0.3, 7.4, 14), CAT, KREM, garis=0.04)
    for z, h in ((-3.2, 3.8), (-1.6, 3.8)):
        kotak(m, KT + V(-6.9, h / 2, z), (1.2, h, 1.4), CAT, ABU, garis=0.04)
        for j in range(4):
            m.box(KT + V(-6.27, 0.55 + 0.92 * j, z), (0.06, 0.10, 0.5), CAT, PERAK)


# ------------------------------------------------------------ latar yang bisa rusak
def gunung_barat(m, geser=None, miring=None):
    for c, a in ((V(-228, 0, -128), (4, 92, 74, 0.06)), (V(-250, 0, 170), (5, 100, 80, 0.05)), (V(-262, 0, -42), (7, 80, 50, 0.10))):
        tempelkan(m, *bentuk("g", *a), c)
    b = bentuk("g", 6, 92, 104, 0.07)
    if miring is not None:
        potong_miring(m, b, M2, miring)
    elif geser is None:
        tempelkan(m, *b, M2)
    else:
        potong_gunung(m, b, M2, geser, ARAH_2)


def miringkan(k, a):
    """Putaran sebesar a mengelilingi sumbu k."""
    k = unit(np.asarray(k, float))
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return eye3 + sin(a) * K + (1 - cos(a)) * K @ K


def belah_dua(m, b, o, arah, renggang, a, warna=3, panas=True, poros=None, turun=0.0):
    """Terbelah dua oleh bidang tegak yang memuat arah bilah; tiap belahan rebah ke luar sebesar a."""
    n = unit(np.cross(up, arah))
    k = np.cross(up, n)
    p = np.asarray(o if poros is None else poros, float)
    belah(m, b, p, n, (renggang * n - turun * up, miringkan(k, a), p), (-renggang * n - turun * up, miringkan(k, -a), p), warna, panas, o)


def potong_gunung(m, b, c, u, arah, panas=True):
    """Gunung terbelah dua dari kaki sampai puncak, searah tebasan. u 0..1."""
    n = unit(np.cross(up, arah))
    s = ease(0.0, 0.50, u)
    belah_dua(m, b, c, arah, 0.7 * min(1.0, 14 * u) + 3.2 * s, 0.15 * s, 3, panas)
    w = 2.2 * min(1.0, 14 * u) * (1 - ease(0.07, 0.16, u))                      # cahaya di dalam belahan
    if w > 0.05:
        q = np.array([[c - w * n, c + w * n], [c - 0.6 * w * n + V(0, 74, 0), c + 0.6 * w * n + V(0, 74, 0)]])
        for z in (q, q[:, ::-1]):
            m.add(z, PIJAR, 3, np.broadcast_to(V(*(-np.asarray(arah, float))), z.shape))


def potong_miring(m, b, c, u):
    """Gunung di belakang raksasa: terbelah pada garis miring yang sama dengan tebasannya."""
    n = unit(V(0.0, 0.80, 0.60))
    p = c + V(0, 52, 0)
    belah(m, b, p, n, (58 * u**1.7 * V(0, -0.60, 0.80) + 0.9 * min(1.0, 12 * u) * n, tilt(0.10 * u), p), DIAM, o=c)


def kastel(m, gerbang=0.0, pagoda=0.0, lonceng=0.0, sudut=0.0):
    """0 = utuh, 0..1 = sedang runtuh. sudut = menara jaga yang dihantam raksasa."""
    def jatuh(b, o, s, u, c, n, arah, putar_, warna=2):
        if u <= 0:
            tempelkan(m, *b, o, eye3, s)
        else:
            w = u * u
            t = np.asarray(arah, float) * (0.10 * min(1, 9 * u) + w)
            Q = roll(putar_ * w) if abs(arah[0]) > abs(arah[2]) else tilt(putar_ * w)
            belah(m, b, c, n, (t, Q, np.asarray(c, float)) if u < 0.985 else None, DIAM, warna, u < 0.8, o, eye3, s)
    jatuh(bentuk("gerbang"), G, 1.0, gerbang, V(0, 7.0, 0), V(0.10, 1, 0.42), V(-6, -9.5, 9), 1.0)
    jatuh(bentuk("pagoda"), PAG, 1.0, pagoda, PAG + V(0, 9.0, 0), V(-0.45, 1, 0.12), V(17, -13.5, 2), -1.2)
    jatuh(bentuk("lonceng"), LON, 1.0, lonceng, LON + V(0, 4.3, 0), V(0.65, 1, 0), V(4.5, -4.2, 3), -1.6)
    tempelkan(m, *bentuk("rumah_lonceng"), LON)
    jatuh(bentuk("pagoda"), MENARA, 0.52, sudut, MENARA + V(0, 6.0, 0), V(-0.3, 1, 0.15), V(11, -6.5, 1), -1.3, 0)
    if gerbang >= 0.985:                                                       # puing gerbang
        r = np.random.default_rng(5).random((6, 34))
        for j in range(34):
            z = 24 * (r[0, j] - 0.5)
            if abs(z) < 5.4:
                z += 6.4 * np.sign(z)
            kotak(m, V(-7 + 11 * r[1, j], 0.35 + 0.5 * r[2, j], z), V(0.8 + 2.6 * r[3, j], 0.5, 0.6 + r[4, j]), CAT, (BATA, KERTAS, JUBAH_BIRU, COKELAT)[j % 4], rot(6 * r[5, j]) @ tilt(0.7 * (r[2, j] - 0.5)), 0.04)


def panji(m, T, sisi=1):
    for j, (x, z) in enumerate(((-3.8, 12.8), (-3.8, -12.8), (-3.8, 24), (-3.8, 36))):
        umbul(m, V(x, 0, z), T, MERAH if j % 2 else BIRU, 9.0, 1.1, j)


# ------------------------------------------------------------ alat tokoh
def pahlawan(m, T, o, yaw, v, sarung=True, nyala=0.0, baju="perang", dua=True, kiri=None, utuh=1.0, sisi=None, tanpa=False, s=1.0, L=2.05, **a):
    """Si akuntan. v = (genggaman x y z, arah pedang x y z) di koordinat tokoh."""
    v = np.asarray(v, float)
    g, D = v[:3], unit(v[3:6])
    kiri = tuple(g - 0.34 * D) if dua and kiri is None else kiri
    k, H = tokoh(m, T, "akun", o, yaw, [kiri, tuple(g)], baju=baju, **a)
    A = rot(yaw)
    P = None
    if not tanpa:
        P = pedang(m, np.asarray(o, float) + A @ g, A @ D, A @ np.asarray(sisi, float) if sisi is not None else None, nyala, sarung, s, L, utuh)
    return k, H, np.asarray(o, float) + A @ g, A @ D, P


SIAGA = (0.30, 1.72, 0.72, -0.12, 0.85, 0.55)


def jend(m, T, o, yaw, v, dua=True, kiri=None, **a):
    """Jenderal oni. v = (genggaman, arah pedang) di koordinat dasarnya."""
    v = np.asarray(v, float)
    g, D = v[:3], unit(v[3:6])
    k = jenderal(m, T, o, yaw, a.pop("s", 2.6), [V(*(g - 0.34 * D)) if dua else (kiri if kiri is not None else V(-0.62, 0.72, 0.25)), V(*g)], arah=D, **a)
    return k


def asap_jenderal(m, T, k, kuat=1.0, n=10, warna=1):
    """Asap gelap merembes dari sela zirah."""
    r = np.random.default_rng(17).random((4, n))
    u = (0.55 * T * (0.7 + 0.5 * r[3]) + r[0]) % 1
    p = np.array([k["P"](0.75 * (r[1, j] - 0.5), 0.1 + 0.9 * r[2, j], -0.30 - 0.5 * u[j]) + V(0, 2.6 * u[j], 0) for j in range(n)])
    asap(m, p, 0.42 * kuat * (0.5 + u) * k["s"] / 2.6, 0.25 + 0.75 * u, warna, 3)


def sabet(m, P0, P1, pusat, a, b, T, warna=3, lebar=0.5, jejak=0.35, n=15):
    """Jejak tebasan dari arah P0 ke P1 mengitari pusat; ujungnya bergerak dari detik a sampai b."""
    if a < T < b + jejak:
        u = ease(a, b, T)
        t = np.linspace(max(0.0, u - 0.9), max(0.02, u), n)
        e = lerp(np.asarray(P0, float), np.asarray(P1, float), t[:, None])
        R = lerp(np.linalg.norm(P0), np.linalg.norm(P1), t)[:, None]
        e = unit(e)
        sabetan(m, pusat + e * R, lebar * e, 0.06 + 0.92 * ease(b, b + jejak, T), warna)


def daun_gugur(m, T, c, r=9.0, n=60, warna=MERAHMUDA, laju=0.25, h=8.0, benih=61):
    q = np.random.default_rng(benih).random((5, n))
    for j in range(n):
        t = (laju * T + q[0, j]) % 1
        p = c + V(r * (q[1, j] - 0.5) * 2 + 1.2 * sin(3 * t + 6 * q[3, j]), h * (1 - t), r * (q[2, j] - 0.5) * 2 + cos(4 * t + j))
        if np.linalg.norm(p - m.eye) > 1.0:
            segi(m, p + 0.11 * np.array([[-1, -0.6, 0], [1, -0.6, 0], [0.8, 0.7, 0], [-0.8, 0.7, 0]]) @ (rot(5 * t + j) @ tilt(6 * t + 2 * j)).T, CAT, warna)


def abu_api(m, T, c, r, n=70, warna=0, kuat=1.0, h=12.0, laju=0.4, benih=63):
    q = np.random.default_rng(benih).random((4, n))
    u = (laju * T * (0.6 + 0.8 * q[3]) + q[2]) % 1
    bara(m, c + np.stack((2 * r * (q[0] - 0.5) + 0.8 * np.sin(4 * u + 9 * q[3]), h * u, 2 * r * (q[1] - 0.5)), 1), 0.055 * kuat * np.sin(pi * u) * (0.5 + q[3]), warna)


# ------------------------------------------------------------ kerumunan tetap
def tebar(n, benih, x0, x1, z0, z1, kosong=0.0):
    r = np.random.default_rng(benih).random((2, n))
    p = np.stack((x0 + (x1 - x0) * r[0], 0 * r[0], z0 + (z1 - z0) * r[1]), 1)
    return p[np.abs(p[:, 2]) >= kosong] if kosong else p


def baris(nx, nz, dx, dz, benih, geser=0.0):
    r = np.random.default_rng(benih).random((2, nx * nz))
    i, j = np.meshgrid(np.arange(nx), np.arange(nz) - (nz - 1) / 2, indexing="ij")
    return np.stack((-dx * i.ravel() + 0.8 * dx * (r[0] - 0.5) - geser, 0 * r[0], dz * j.ravel() + 0.7 * dz * (r[1] - 0.5)), 1)


PASUKAN = baris(34, 34, 3.4, 3.6, 21)
SAMURAI = baris(5, 9, -2.6, 2.9, 22)


def melingkar(r0, r1, n, a0, a1, benih):
    r = np.random.default_rng(benih).random((2, n))
    a, R = a0 + (a1 - a0) * r[0], r0 + (r1 - r0) * r[1]
    return np.stack((R * np.sin(a), 0 * a, R * np.cos(a)), 1)


ARENA = V(-24.0, 0, 0)
PENONTON_ONI, PENONTON_SAM = melingkar(17, 34, 150, pi + 0.35, 2 * pi - 0.35, 31), melingkar(16.5, 21, 34, 0.55, pi - 0.55, 32)


def penonton(m, T, oni_=True, sam=True):
    if oni_:
        kerumunan(m, "oni", PENONTON_ONI + ARENA, TIMUR, T, 33, diam=True, pusat=ARENA)
    if sam:
        p = PENONTON_SAM + ARENA
        p = p[p[:, 0] < -5]
        kerumunan(m, "prajurit", p, BARAT, T, 34, diam=True, pusat=ARENA)
    for j, a in enumerate(np.deg2rad([25, 60, 120, 155, 205, 240, 300, 335])):
        c = ARENA + V(15.5 * sin(a), 0, 15.5 * cos(a))
        if lega(m, c, ARENA)[0]:
            obor(m, c, T, 1.25, j)


def malam_(m, T, pusat, cahaya=0.32, fajar=0.0, belahan=0.0, petir_=()):
    kilat = sum(denyut(t, t + 0.30, T) * (0.6 + 0.4 * sin(90 * T)) for t, *_ in petir_)
    suasana(m, T, pusat, cahaya + 0.25 * kilat, belahan)
    badai(m, fajar)
    for t, x, z in petir_:
        if t < T < t + 0.24:
            petir(m, V(x, 85, z), V(x + 6, 14, z + 5), 0.55, int(31 * t) % 7 + int(T * 20) % 2, 4)


# ============================================================ 1. pembuka
def raksasa_(m, T, o, yaw, s=10.5, **a):
    return oni(m, T, o, yaw, s, a.pop("warna", 0), **a)


@lru_cache(None)
def raksasa_cetak(jenis):
    a = dict(kait=dict(tangan=[V(-1.05, 1.15, 0.35), V(0.85, 1.75, 0.10)], buka=0.8, arah=V(0.5, 1, -0.2)), kaki=dict(tangan=[V(-1.05, 1.0, 0.3), V(1.0, 1.35, 0.1)], buka=0.8, arah=V(0.4, 1, 0.1), kaki=[V(-0.27, 0, -0.15), V(0.24, 0.30, 0.55)], dongak=-0.25))[jenis]
    return cetak(lambda m: oni(m, 0.0, V(0, 0, 0), TIMUR, 10.5, 0, takut=1.0, **a))


def kait(m, T):
    """Pedang yang bisa membelah apa saja."""
    suasana(m, T, V(-22, 3, 3), 0.10)
    gunung_barat(m, miring=0.05 + 0.10 * T)
    o = V(-26.4, 0, 0.9)
    u = 0.10 + 0.9 * ease(0.0, 2.6, T)
    c = V(-52, 13.0, -2)
    b = raksasa_cetak("kait")
    n = unit(V(0, 0.80, 0.60))
    if T < 2.35:
        belah(m, b, c, n, (V(0, -3.0 * u * u, -0.4) + unit(V(0, -0.62, 0.80)) * (2.4 + 6.5 * u * u), tilt(0.35 * u * u), c), (V(0, -0.8 * u * u, 0), tilt(-0.12 * u), V(-52, 0, -2)), o=V(-52, 0, -2))
        abu_api(m, T, V(-52, 4, -2), 8, 90, 3, 2.6, 16)
    if T < 1.3:                                                                # bekas tebasan raksasa di udara
        x = np.linspace(-1, 1, 25)
        e = unit(V(0, 0.60, -0.80))
        p = V(-43.5, 12.2, -1.6) + np.outer(17 * x, e) + np.outer(3.2 * (1 - x * x), unit(V(0, -0.8, -0.6)))
        sabetan(m, p, np.broadcast_to(3.6 * unit(V(0, 0.8, 0.6)), p.shape), 0.02 + 0.93 * ease(0.15, 1.3, T), 3)
    habis = ease(2.25, 2.75, T)
    datang = ease(2.45, 3.0, T)
    if datang > 0:
        for j, (x, z, w, s) in enumerate(((-32.6, -3.0, 1, 2.3), (-34.4, 0.2, 0, 2.9), (-32.4, 3.1, 2, 2.2))):
            oni(m, T, V(x - 5.0 * (1 - datang), 0, z), TIMUR, s, w, [V(-0.8, 1.0, 0.45), V(0.75, 1.35, 0.35)], lean=0.20, dongak=-0.25, buka=0.45 + 0.3 * sin(6 * T + j), cula=1 + j % 2)
    v = kw(T, (0, 0.95, 2.35, 0.25, 0.80, 0.62, 0.10), (1.9, 0.95, 2.25, 0.30, 0.78, 0.66, 0.10), (2.6, 0.62, 1.95, 0.62, 0.05, 0.98, 0.15), (3.9, 0.55, 1.90, 0.66, 0.0, 0.98, 0.10))
    pahlawan(m, T, o, TIMUR - 0.10, v, False, 1 - habis, dua=False, kiri=(-0.62, 1.10, 0.10), turn=0.10 - 0.45 * ease(2.9, 3.25, T), id="h1", rasa=dict(senyum=0.7 - 1.3 * habis, mata=1.0 + 0.45 * datang, alis=0.3 + 0.6 * habis, lirik=(0.5 * habis - 0.9 * datang, 0.5 * habis * (1 - datang)), buka=0.25 * datang))
    if T < 2.3:
        kilau(m, o + V(1.0, 3.35, -1.9), 0.75 + 0.2 * sin(8 * T), m.eye, T)


# ============================================================ 2. dari kantor ke kuil
def kursi(m, c, yaw):
    A = rot(yaw)
    P = lambda x, y, z: c + A @ V(x, y, z)
    for j in range(5):
        a = 2 * pi * j / 5
        m.rod(P(0, 0.22, 0), P(0.55 * sin(a), 0.12, 0.55 * cos(a)), 0.05, CAT, ARANG, 7)
        bola(m, P(0.58 * sin(a), 0.08, 0.58 * cos(a)), 0.08, CAT, garis=0.012, v=ARANG, n=9, b=6)
    m.rod(P(0, 0.2, 0), P(0, 0.85, 0), 0.07, CAT, PERAK, 9)
    kotak(m, P(0, 0.95, 0), (1.05, 0.18, 1.0), CAT, BIRU, A, 0.03)
    kotak(m, P(0, 1.95, -0.50), (1.0, 1.35, 0.16), CAT, BIRU, A @ tilt(-0.08), 0.03)


def stapler(m, c, R, jepit=0.0):
    kotak(m, c, (0.13, 0.05, 0.52), CAT, ARANG, R, 0.015)
    kotak(m, c + R @ V(0, 0.13 - 0.07 * jepit, 0.02), (0.13, 0.10, 0.50), CAT, MERAH, R @ tilt(-0.22 * (1 - jepit)), 0.018)


def duduk_kantor(m, T, c, yaw, jepit=0.0, **a):
    kursi(m, c, yaw)
    o = c + rot(yaw) @ V(0, 0, 0.06)
    tg = a.pop("tangan", [(-0.45, 1.05, 0.75), (0.45, 1.40, 0.72)])
    k, H = tokoh(m, T, "akun", o, yaw, tg, 0.30, baju="kantor", feet=[(c + rot(yaw) @ V(0.20 * d, 0.0, 0.85), 0) for d in (-1, 1)], **a)
    stapler(m, o + rot(yaw) @ (V(*tg[1]) + V(0, 0.08, 0.10)), rot(yaw), jepit)
    return k, H


def meja_kantor(m, c):
    kotak(m, c + V(0, 1.42, 0), (4.4, 0.14, 1.7), 44, 0.9, garis=0.035)
    for x in (-1.9, 1.9):
        kotak(m, c + V(x, 0.68, 0), (0.30, 1.36, 1.5), 44, 0.6, garis=0.03)
    kotak(m, c + V(-1.25, 2.25, -0.2), (1.35, 0.95, 0.10), CAT, ARANG, rot(0.35), 0.03)
    m.box(c + V(-1.25, 2.25, -0.2) + rot(0.35) @ V(0, 0, 0.055), (1.18, 0.78, 0.04), CAT, LANGIT, rot(0.35))
    m.rod(c + V(-1.25, 1.5, -0.2), c + V(-1.25, 1.85, -0.2), 0.06, CAT, ARANG, 7)
    r = np.random.default_rng(3).random((3, 60))
    for i, (x, n) in enumerate(((1.60, 26), (-0.15, 2))):
        for j in range(n):
            kotak(m, c + V(x + 0.10 * (r[0, j + 26 * i] - 0.5), 1.51 + 0.072 * j, -0.15 + 0.10 * (r[1, j + 26 * i] - 0.5)), (0.72, 0.058, 0.55), CAT, KERTAS if j % 4 else KREM, rot(0.5 * (r[2, j + 26 * i] - 0.5)), 0.011)


def gerbang_sihir(m, c, r, T, buka, R=eye3, warna=3):
    lingkaran_sihir(m, c, r, T, buka, warna, R)
    q = np.random.default_rng(8).random((3, 50))
    a = 2 * pi * q[0] + 2 * T
    u = (0.9 * T + q[1]) % 1
    bara(m, c + np.stack((r * np.sin(a), 2.6 * u, r * np.cos(a)), 1) @ R.T, 0.05 * buka * np.sin(pi * u), warna)


def kantor(m, T):
    sedot = ease(5.35, 5.95, T)
    suasana(m, T, KT + V(0, 1.0, 1.6), 0.25 * ease(5.1, 5.5, T))
    meja_kantor(m, KT + V(0, 0, 0.1))
    c = KT + V(0.1, -3.2 * sedot**2, -1.35)
    j = max(denyut(4.55, 4.72, T), denyut(4.95, 5.12, T))
    kaget = ease(5.2, 5.4, T)
    duduk_kantor(m, T, c, 0.0, j, tangan=[(-0.45, 1.62 + 0.9 * kaget, 0.80), (0.45, 1.66 + 0.8 * kaget, 0.82)], id="h2", nod=0.12 * (1 - kaget), rasa=dict(mata=0.72 + 0.75 * kaget, senyum=-0.1, alis=0.9 * kaget, buka=0.75 * kaget))
    gerbang_sihir(m, KT + V(0.1, 0.03, -1.35), 2.1, T, ease(5.05, 5.4, T))


def pengawal(m, T, daftar, id0="pw", **a):
    for j, (x, z, yaw) in enumerate(daftar):
        o = LT + V(x, 0, z)
        A = rot(yaw)
        tokoh(m, T, "prajurit", o, yaw, [(-0.45, 1.35, 0.30), (0.55, 1.75, 0.40)], id=f"{id0}{j}", **a)
        p = o + A @ V(0.55, 1.75, 0.45)
        m.rod(p - V(0, 1.7, 0), p + V(0, 2.4, 0), 0.05, CAT, COKELAT, 7)
        putar(m, p + V(0, 2.4, 0), [0.03, 0.10, 0.005], [0, 0.12, 0.62], BILAH, 0.0, eye3, 0.4, 0.02, 7)


PN = LT + V(-2.1, 0, 0.6)
JAGA = ((-5.2, -2.4, 0.9), (5.0, -2.2, -0.9), (3.9, -4.6, -0.5), (-3.9, -4.8, 0.5))


def panggil(m, T):
    suasana(m, T, LT + V(0, 2, 1), 0.20 * (1 - ease(6.9, 7.6, T)))
    tempelkan(m, *bentuk("g", 6, 95, 92, 0.08), M1)
    pengawal(m, T, JAGA, rasa=dict(mata=1.25, alis=0.6, buka=0.2 * ease(6.9, 7.1, T)))
    y = max(0.0, 11.0 * (6.78 - T))
    t = T - 6.78
    lentur = max(0.0, 1 - 4 * abs(t - 0.10)) if t > -0.1 else 0
    duduk_kantor(m, T, LT + V(0, y - 0.10 * lentur, 0), 0.05, 0, id="h3", tangan=[(-0.45, 1.62 + 0.7 * (y > 0), 0.75), (0.45, 1.66 + 0.6 * (y > 0), 0.78)], turn=0.5 * sin(2.6 * (T - 7.0)) * ease(7.0, 7.3, T), rasa=dict(mata=1.4, alis=0.9, buka=0.6 * (1 - ease(7.0, 7.4, T)) + 0.1, senyum=-0.2))
    angkat = 1 - ease(6.9, 7.4, T)
    tokoh(m, T, "pendeta", PN, 0.9, [(-0.6, 1.5 + 1.2 * angkat, 0.5), (0.6, 1.5 + 1.2 * angkat, 0.5)], nod=0.15 - 0.4 * angkat, id="pd", rasa=dict(senyum=0.6, mata=1.1, alis=0.4))
    gerbang_sihir(m, LT + V(0, 0.04, 0), 2.3, T, 1 - ease(7.2, 7.9, T))
    debu(m, LT, t, 3.0, 10, 0.8)
    daun_gugur(m, T, LT + V(0, 0, -2), 10, 40)


def mohon(m, T):
    suasana(m, T, LT + V(-1, 3, 3), 0.05)
    tempelkan(m, *bentuk("g", 6, 95, 92, 0.08), M1)
    pengawal(m, T, JAGA, rasa=dict(mata=1.1))
    b = bicara(T) if 8.84 < T < 11.05 else 0.0
    tunjuk = ease(9.75, 10.1, T)
    tokoh(m, T, "pendeta", PN, 0.75, [(-0.32 - 0.3 * tunjuk, 1.72 + 0.5 * tunjuk, 0.62), (0.32 + 0.35 * tunjuk, 1.72 + 0.65 * tunjuk, 0.62)], lean=0.16 * denyut(8.2, 9.0, T), turn=0.12 * sin(3 * T), id="pd", rasa=dict(buka=b, mata=1.2, alis=0.7, sedih=0.5 * tunjuk, senyum=0.2))
    duduk_kantor(m, T, LT, 0.05, 0, id="h3", turn=-0.55, rasa=dict(mata=1.25, alis=0.7, lirik=(-0.6, 0.1), senyum=-0.1))
    daun_gugur(m, T, LT + V(0, 0, -2), 10, 40)


def jepret(m, T):
    suasana(m, T, LT + V(0, 3, 3), 0.05)
    tempelkan(m, *bentuk("g", 6, 95, 92, 0.08), M1)
    pengawal(m, T, JAGA, rasa=dict(mata=1.1))
    j = max(denyut(11.70, 11.86, T), denyut(12.02, 12.18, T))
    a = ease(11.15, 11.45, T)
    duduk_kantor(m, T, LT, 0.05, j, id="h3", tangan=[(-0.45, 1.30, 0.70), (0.36, 1.55 + 0.75 * a, 0.88)], nod=-0.02, rasa=dict(mata=1.0, senyum=-0.35, alis=0.15, lirik=(0.35 * a, 0.0)))
    daun_gugur(m, T, LT + V(0, 0, -2), 10, 40)


# ============================================================ 3. pedang dan aturannya
def beri(m, T):
    suasana(m, T, LT + V(0, 3, 2), 0.05)
    tempelkan(m, *bentuk("g", 6, 95, 92, 0.08), M1)
    ambil = ease(13.35, 13.75, T)
    p = lerp(V(-1.55, 1.72, 0.55), V(0.15, 1.70, 0.60), ambil)
    a, D = LT + p, unit(V(0.35, 0.10, 1.0))
    c = LT + V(-2.35, 0, 0.6)
    A = rot(pi / 2)
    tokoh(m, T, "pendeta", c, pi / 2, [tuple(A.T @ (LT + lerp(p, V(-1.55, 1.6, 0.5), ambil) + V(-0.05, -0.05, -0.5) - c)), tuple(A.T @ (LT + lerp(p, V(-1.55, 1.6, 0.5), ambil) + V(0.05, -0.05, 0.55) - c))], lean=0.10, nod=0.12, id="pd2", rasa=dict(senyum=0.4, mata=1.0))
    h = LT + V(1.15, 0, 0.6)
    B = rot(-pi / 2)
    tokoh(m, T, "akun", h, -pi / 2, [tuple(B.T @ (a + 0.35 * D - h)) if ambil > 0.2 else (-0.45, 1.45, 0.45), tuple(B.T @ (a - 0.3 * D - h)) if ambil > 0.2 else (0.45, 1.45, 0.45)], baju="kantor", nod=0.18, id="h5", rasa=dict(mata=1.25, alis=0.7, buka=0.2))
    pedang(m, a - 0.7 * D, D, V(0, 1, 0), 0, True)
    pengawal(m, T, JAGA[2:], "pv", rasa=dict(mata=1.1, sedih=0.5))
    daun_gugur(m, T, LT + V(0, 0, -2), 10, 40)


def aturan(m, T):
    """Satu tebasan tiap matahari terbit, setelah itu cuma tongkat berat."""
    surya = ease(14.55, 15.5, T)
    suasana(m, T, LT + V(0.6, 3.2, 2.0), 0.05 + 0.25 * denyut(14.7, 16.1, T))
    tempelkan(m, *bentuk("g", 6, 95, 92, 0.08), M1)
    o = LT + V(0, 0, 0.5)
    habis = ease(15.72, 16.05, T)
    v = kw(T, (14.0, 0.32, 1.75, 0.70, 0.35, 0.90, 0.25), (15.2, 0.42, 2.55, 0.42, 0.30, 0.95, 0.10), (15.50, 0.45, 2.60, 0.30, 0.55, 0.80, -0.25), (15.72, 0.10, 1.65, 0.85, -0.75, 0.10, 0.65), (16.2, 0.34, 1.85, 0.72, 0.30, 0.92, 0.25), (16.9, 0.62, 1.62, 0.55, 0.12, 0.99, 0.0), (17.25, 0.70, 1.52, 0.50, 0.02, -1.0, 0.05), (18.3, 0.70, 1.50, 0.50, 0.02, -1.0, 0.05)) if T < 16.9 else None
    if v is None:                                                              # dijadikan tongkat jalan
        u = ease(16.9, 17.35, T)
        th = pi * u
        v = np.r_[lerp(V(0.62, 1.62, 0.55), V(0.72, 1.98, 0.46), u), sin(th) * 0.8 + 0.02, cos(th), 0.10]
    ketuk = 0.05 * abs(sin(9 * T)) * (T > 17.4)
    v[1] += ketuk
    dua = T < 16.6
    pahlawan(m, T, o, 0.0, v, False, ease(14.6, 15.1, T) * (1 - habis), "kantor", dua, None if dua else (-0.50, 1.25, 0.10), id="h6", lean=0.06 * ease(17.2, 17.5, T), rasa=dict(mata=1.15 + 0.25 * denyut(15.0, 15.8, T) - 0.35 * ease(16.8, 17.2, T), senyum=0.4 * denyut(14.6, 15.8, T) - 0.35 * habis, alis=0.5 * denyut(14.6, 16.4, T), lirik=(0.5, 0.4 * (1 - habis))))
    sabet(m, V(0.9, 2.2, -0.3) * 1.0, V(-2.0, -0.3, 1.9), o + V(0.1, 1.75, 0.3), 15.48, 15.72, T, 3, 0.9)
    for j in range(12):                                                        # matahari kecil di belakangnya
        a = 2 * pi * j / 12 + 0.3 * T
        c = LT + V(0, 3.4 + 1.4 * surya, -2.6)
        if surya > 0.05 and habis < 0.98:
            k = surya * (1 - habis)
            m.rod(c + 1.75 * k * V(sin(a), cos(a), 0), c + 2.35 * k * V(sin(a), cos(a), 0), 0.07, PIJAR, 3, 6)
    if surya > 0.05 and habis < 0.98:
        bola(m, LT + V(0, 3.4 + 1.4 * surya, -2.7), V(1.45, 1.45, 0.12) * surya * (1 - habis), PIJAR, garis=0.0, v=3, n=33, b=17)


MJ = LT + V(0, 0, 1.2)
SM = MJ + V(0, 1.71, 0)
ARAH_1 = unit((M1 - MJ) * V(1, 0, 1))                                          # pedang, semangka, meja, dan gunung satu garis lurus
HADAP = float(np.arctan2(ARAH_1[0], ARAH_1[2]))
TEPI = unit(np.cross(up, ARAH_1))
BERDIRI = MJ - 1.95 * ARAH_1


def semangka(m, T):
    suasana(m, T, SM, 0.05)
    tempelkan(m, *bentuk("g", 6, 95, 92, 0.08), M1)
    kena = 21.30
    b = bentuk("semangka")
    t = T - kena
    if t < 0:
        tempelkan(m, *b, SM)
    else:
        u = ease(0.02, 0.45, t)
        belah_dua(m, b, SM, ARAH_1, 0.10 + 0.42 * u, 0.95 * u, -1, False, SM - V(0, 0.5, 0), 0.05 * u)
        pecah(m, SM, t, 14, 4.0, 3, 0.12, umur=0.8, v=(MERAH, MULUT), garis=0.0)
        percik(m, SM, t, 60, 6, 4, 3, 0.6, 0.07, 6)
    tempelkan(m, *bentuk("meja"), MJ)
    o = BERDIRI
    v = kw(T, (18.2, 0.30, 1.75, 0.70, 0.0, 0.90, 0.40), (19.3, 0.22, 2.75, 0.15, 0.0, 0.92, -0.38), (21.12, 0.20, 2.95, 0.05, 0.0, 0.86, -0.50), (21.32, 0.10, 1.90, 0.95, 0.0, -0.18, 0.98), (22.0, 0.10, 1.80, 0.92, 0.0, -0.22, 0.98))
    ny = ease(18.6, 19.2, T) * (1 - ease(21.75, 22.2, T))
    pahlawan(m, T, o, HADAP, v, False, ny, "kantor", sisi=(0, -1, 0.3), id="h7", nod=0.18, lean=0.10 * ease(21.1, 21.3, T), feet=kuda_kuda(o, HADAP, 0.36, 0.1), rasa=dict(mata=1.0 + 0.4 * ease(21.4, 21.6, T), senyum=0.2, alis=-0.1 + 0.9 * ease(21.4, 21.6, T), marah=0.5 * (T < 21.3), lirik=(0, -0.7)))
    sabet(m, 2.4 * up - 0.4 * ARAH_1, 2.4 * ARAH_1 - 0.2 * up, o + 1.9 * up + 0.4 * ARAH_1, 21.12, 21.32, T, 3, 0.9)
    daun_gugur(m, T, LT + V(0, 0, -2), 10, 40)


def sampai_gunung(m, T):
    """Meja ikut terbelah, lalu garis cahaya menjalar sampai ke gunung."""
    suasana(m, T, SM, 0.05)
    b = bentuk("semangka")
    u = ease(22.55, 22.95, T)
    turun = 0.85 * u * u
    belah_dua(m, b, SM, ARAH_1, 0.52 + 0.45 * u, 0.95 + 0.5 * u, -1, False, SM - V(0, 0.5, 0), 0.05 + 1.1 * turun)
    for q, w in ((1, 0), (-1, 1)):                                             # tiap belahan meja rebah pada kaki luarnya
        p = MJ + 1.3 * q * TEPI
        iris = [None, None]
        iris[w] = ((0.06 + 0.25 * u) * q * TEPI, miringkan(np.cross(up, TEPI), -0.62 * u * q), p)
        belah(m, bentuk("meja"), MJ + V(0, 1, 0), TEPI, iris[0], iris[1], 3, T < 23.2, MJ)
    debu(m, MJ, T - 22.9, 2.2, 8, 0.8)
    o = BERDIRI
    kaget = ease(24.2, 24.5, T)
    pahlawan(m, T, o, HADAP, (0.55, 1.62, 0.60, 0.25, -0.85, 0.45), False, 0.0, "kantor", False, tuple(lerp(V(-0.50, 1.35, 0.15), V(-0.42, 2.90, 0.10), ease(24.5, 24.9, T))), id="h8", turn=1.25 * (1 - ease(23.1, 23.5, T)), nod=0.12 * (1 - ease(23.0, 23.5, T)), rasa=dict(mata=1.35, alis=0.9, buka=0.35 * kaget, senyum=-0.1))
    k = ease(23.15, 24.12, T) ** 1.6                                           # tebasannya melaju lurus: meja, gapura, gunung
    jauh = float(np.linalg.norm((M1 - MJ) * V(1, 0, 1))) - 62
    if k > 0:
        x0, x1 = 1.4, lerp(1.4, jauh, k)
        padam = 1 - ease(24.35, 25.1, T)
        for lebar_, bahan, nilai, y in ((0.10 + 0.55 * k, CAT, ARANG, 0.045), ((0.14 + 0.75 * k) * padam, PIJAR, 3, 0.06)):
            if lebar_ > 0.02:
                q = np.array([[MJ + x0 * ARAH_1 - 0.10 * TEPI, MJ + x0 * ARAH_1 + 0.10 * TEPI], [MJ + x1 * ARAH_1 - lebar_ * TEPI, MJ + x1 * ARAH_1 + lebar_ * TEPI]]) + V(0, y, 0)
                for z in (q, q[:, ::-1]):
                    m.add(z, bahan, nilai, np.broadcast_to(up, z.shape))
    if 0 < k < 1:                                                              # gelombang tebasan berdiri tegak, lewat di bawah gapura
        h = 3.6 + 26 * k * k
        t_ = np.linspace(0, 1, 15)
        P = MJ + x1 * ARAH_1 + np.outer(h * t_, up) - np.outer(0.55 * h * (1 - np.sqrt(np.clip(1 - (1.0 * t_ - 0.0) ** 2, 0, 1))), ARAH_1)
        for e in (ARAH_1, TEPI):
            sabetan(m, P, np.broadcast_to((0.42 if e is ARAH_1 else 0.13) * h * e, P.shape), 0.05, 3)
        percik(m, MJ + x1 * ARAH_1 + V(0, 0.5, 0), (T * 3) % 0.5, 40, 9, int(T * 3), 3, 0.6, 0.12 + 0.3 * k, 6)
    if T > 24.12:
        potong_gunung(m, bentuk("g", 6, 95, 92, 0.08), M1, (T - 24.12) / 4.6, ARAH_1)
        percik(m, M1 - 60 * ARAH_1 + V(0, 26, 0), T - 24.12, 60, 46, 77, 3, 1.1, 1.0, 20)
        for q in (-1, 1):
            debu(m, M1 - 70 * ARAH_1 + 26 * q * TEPI, T - 24.3, 26, 8, 1.4, 0.6)
    else:
        tempelkan(m, *bentuk("g", 6, 95, 92, 0.08), M1)


def gunung_kami(m, T):
    suasana(m, T, LT + V(2, 3, 5), 0.05)
    u = (T - 24.12) / 4.6
    potong_gunung(m, bentuk("g", 6, 95, 92, 0.08), M1, u, ARAH_1)
    for j in range(10):
        q = -1 if j % 2 else 1
        debu(m, M1 - 70 * ARAH_1 + (18 + 7 * j) * q * TEPI, 0.2 + (0.30 * T + j / 10) % 1 * 0.7, 15, 5, 1.0, 0.5)
    b = bicara(T) if 25.8 < T < 26.2 or 27.1 < T < 28.0 else 0.0
    tokoh(m, T, "aiko", LT + V(-0.75, 0, 2.6), 0.18, [(-0.10, 1.42, 0.42), (0.10, 1.50, 0.46)], id="ak", nod=0.03, rasa=dict(buka=b, mata=0.72, senyum=-0.45, marah=0.55))
    pahlawan(m, T, LT + V(1.45, 0, 0.8), -0.15, (0.42, 1.35, 0.55, 0.1, -0.95, 0.25), False, 0.0, "kantor", False, (-0.12, 2.35, 0.62), id="h9", bank=0.03 * sin(5 * T), rasa=dict(mata=1.35, alis=1.0, senyum=-0.5, buka=0.12, lirik=(-0.7, 0)))
    pengawal(m, T, ((-3.6, 0.4, 0.4), (3.9, -0.6, -0.4)), "pw9", rasa=dict(mata=1.3, buka=0.35, alis=0.7), turn=0.0)


# ============================================================ 4. latihan
def latih_aiko(m, T):
    """Tongkat lawan sarung pedang."""
    suasana(m, T, LT + V(0, 3, 2), 0.05)
    gunung_terpotong(m)
    pukul = (28.95, 29.40, 29.90, 30.45, 30.95, 31.55)
    x = kw(T, (28.5, 1.1), (29.4, 1.5), (30.45, 1.0), (31.4, 1.35), (31.6, 1.4), (32.1, 2.5), (32.4, 2.7))
    a, h = LT + V(x - 2.35, 0, 0.6), LT + V(x, 0, 0.6)
    vA, vH = np.array([0.30, 1.75, 0.70, 0.0, 0.85, 0.5]), np.array(SIAGA)
    for j, p in enumerate(pukul):
        w = ease(p - 0.22, p, T) * (1 - ease(p + 0.05, p + 0.28, T))
        d = 1 if j % 2 else -1
        vA = lerp(vA, np.array([0.12 * d, 1.95, 1.0, 0.45 * d, 0.35, 0.85]), w)
        if j < 5:
            vH = lerp(vH, np.array([0.05 * d, 1.95, 0.85, 0.75 * d, 0.65, 0.12]), w)
        else:
            vA = lerp(vA, np.array([0.05, 2.65, 0.95, 0.0, 0.30, 0.95]), w)
    jatuh = ease(31.6, 32.05, T)
    ayun = 0.10 * sin(7 * T) * (1 - jatuh)
    g, D = vA[:3], unit(vA[3:])
    A = rot(pi / 2)
    tokoh(m, T, "aiko", a, pi / 2, [tuple(g - 0.4 * D), tuple(g)], feet=kuda_kuda(a, pi / 2, 0.22, 0.34 + ayun), id="ak1", lean=0.10, rasa=dict(marah=0.6, mata=0.95, senyum=0.25 * ease(31.7, 32, T)))
    m.rod(a + A @ (g - 0.55 * D), a + A @ (g + 2.0 * D), 0.055, CAT, PASIR_, 9)
    m.rod(a + A @ (g - 0.55 * D), a + A @ (g + 2.0 * D), 0.075, 3, 0, 9)
    vH = lerp(vH, np.array([0.75, 1.0, 0.35, 0.6, -0.1, 0.6]), jatuh)
    k, H, *_ = pahlawan(m, T, h, -pi / 2, vH, True, 0, "kantor", T < 31.6, (-0.75, 1.0, 0.35) if T >= 31.6 else None, feet=kuda_kuda(h, -pi / 2, 0.24, 0.32 - ayun) if jatuh < 0.05 else [(h + V(-0.75, 0.05, 0.22 * d), None) for d in (-1, 1)], bob=-1.15 * jatuh, lean=-0.10 - 0.18 * jatuh, id="h10", rasa=dict(mata=1.25 - 0.3 * jatuh, alis=0.7, buka=0.35, senyum=-0.4, sedih=0.6 * jatuh))
    for j, p in enumerate(pukul[:-1]):
        benturan(m, LT + V(x - 1.15, 2.5, 0.7), T - p, j, 0.55)
    if jatuh > 0.2:
        bintang(m, T, k + H @ V(0, 0.75, 0))
    debu(m, h, T - 31.95, 1.8, 8, 0.8)
    daun_gugur(m, T, LT + V(0, 0, -1), 9, 60)


def bintang(m, T, c, r=0.55):
    for j in range(4):
        a = 5 * T + pi * j / 2
        kilau(m, c + V(r * sin(a), 0.06 * sin(9 * T + j), r * cos(a)), 0.17, m.eye, 2 * T)


@lru_cache(None)
def gunung_potong():
    from engine.core import Mesh
    m = Mesh()
    m.eye = V(0, 0, 0)
    potong_gunung(m, bentuk("g", 6, 95, 92, 0.08), V(0, 0, 0), 1.0, ARAH_1, False)
    return m.pack()


def gunung_terpotong(m):
    tempelkan(m, *gunung_potong(), M1)


def latih_semua(m, T):
    """Dipukul prajurit, guru tua, lalu bocah."""
    suasana(m, T, LT + V(0, 3, 4), 0.05)
    gunung_terpotong(m)
    x = kw(T, (32.3, -3.0), (32.75, -2.4), (32.95, -1.7), (33.35, -0.35), (33.62, 0.35), (34.05, 1.75), (34.25, 2.0), (34.5, 2.2))
    h = LT + V(x, 0, 2.0)
    kena = (32.80, 33.45, 34.12)
    for j, (n, px, sk) in enumerate((("prajurit", -3.35, 1.0), ("guru", -0.75, 1.0), ("bocah", 3.05, 0.74))):
        p = kena[j]
        w = ease(p - 0.20, p, T) * (1 - ease(p + 0.10, p + 0.4, T))
        o = LT + V(px, 0, 0.55)
        yaw = 0.45 if j < 2 else -0.75
        g = lerp(V(0.35, 1.8, 0.5), V(0.05, 2.1, 0.95), w)
        D = unit(lerp(V(0.2, 1, -0.2), V(0.25, 0.25, 1.0), w))
        k, H = tokoh(m, T, n, o, yaw, [tuple(g - 0.35 * D), tuple(g)], skala=sk, id="lt" + n, lean=0.12 * w, rasa=dict(marah=0.5 * (n == "prajurit"), senyum=0.5 if n != "prajurit" else 0, tawa=0.7 if n == "bocah" and T > p else 0, mata=0.8))
        A = rot(yaw)
        a = o + sk * (A @ g)
        m.rod(a - 0.4 * sk * (A @ D), a + 1.7 * sk * (A @ D), 0.05, CAT, PASIR_, 8)
        m.rod(a - 0.4 * sk * (A @ D), a + 1.7 * sk * (A @ D), 0.07, 3, 0, 8)
        benturan(m, h + V(-0.1, 3.0 if j < 2 else 1.6, -0.5), T - p, j + 5, 0.6)
    g_ = sum(denyut(p, p + 0.42, T) for p in kena)
    ph = (x + 3.0) / 0.62
    pahlawan(m, T, h, 0.35, (0.40, 1.45, 0.55, 0.3, 0.75, 0.5), True, 0, "kantor", feet=tapak(LT + V(-3.0, 0, 2.0), (1, 0, 0), x + 3.0, 0.52, 0.35), nod=0.45 * g_, bob=-0.22 * g_, bank=0.12 * g_, id="h11", rasa=dict(mata=1.2 - 0.9 * g_, alis=0.6, sedih=0.7, buka=0.4 * g_, senyum=-0.5))
    daun_gugur(m, T, LT + V(0, 0, 1), 9, 60)


def juru_masak(m, T):
    suasana(m, T, LT + V(0, 3, 4), 0.05)
    gunung_terpotong(m)
    p = 35.10
    w = ease(p - 0.16, p, T) * (1 - ease(p + 0.16, p + 0.45, T))
    o = LT + V(-1.55, 0, 1.6)
    yaw = pi / 2 - 0.45
    g = lerp(V(0.55, 1.75, 0.35), V(0.10, 2.35, 0.98), w)
    D = unit(lerp(V(0.2, 1, -0.3), V(0.0, 0.42, 0.9), w))
    tokoh(m, T, "koki", o, yaw, [(-0.60, 1.25, 0.35), tuple(g)], lean=0.10 * w, id="kk", rasa=dict(senyum=0.1, mata=0.75, marah=0.3))
    A = rot(yaw)
    a, d = o + A @ g, A @ D
    m.rod(a - 0.25 * d, a + 1.05 * d, 0.045, CAT, COKELAT, 8)                   # sendok sayur
    m.rod(a - 0.25 * d, a + 1.05 * d, 0.064, 3, 0, 8)
    bola(m, a + 1.22 * d, V(0.24, 0.19, 0.24), CAT, garis=0.022, v=PERAK, n=17, b=11)
    h = LT + V(0.55, 0, 2.1)
    j = ease(p, p + 0.3, T)
    k, H, *_ = pahlawan(m, T, h, -0.15, (0.42, 1.35, 0.50, 0.25, 0.80, 0.45), True, 0, "kantor", nod=0.30 * denyut(p, p + 0.4, T), bob=-0.18 * denyut(p, p + 0.4, T), id="h12", rasa=dict(mata=0.72 if T < p else 1.25 - 0.9 * denyut(p, p + 0.3, T), senyum=-0.55, alis=0.3, sedih=0.6, lirik=(-0.7 * j, 0)))
    benturan(m, k + H @ V(-0.1, 0.62, 0.1), T - p, 9, 0.6)
    if T > p + 0.1:
        bintang(m, T, k + H @ V(0, 0.80, 0))


# ============================================================ 5. perang
def genderang(m, T):
    suasana(m, T, V(-6, 4, 0), 0.10)
    gunung_barat(m)
    kastel(m)
    panji(m, T)
    dentum = (35.78, 36.10, 36.42, 36.74, 37.0)
    for j, (z, n) in enumerate(((-3.2, "prajurit"), (3.2, "prajurit"))):
        c = V(-6.5, 1.95, z)
        A = rot(-pi / 2)
        g_ = sum(denyut(p, p + 0.12, T) for p in dentum)
        taiko(m, c, 0.95 + 0.03 * g_, rot(0.0))
        o = V(-6.5, 0, z + (1.0 if z < 0 else -1.0) * 1.9)
        yaw = pi if z < 0 else 0.0
        w = [0.0, 0.0]
        for i, p in enumerate(dentum):
            w[i % 2] = max(w[i % 2], ease(p - 0.16, p, T) * (1 - ease(p, p + 0.16, T)))
        ta = [tuple(lerp(V(0.42 * d, 2.75, 0.35), V(0.30 * d, 1.95, 0.72), w[(d > 0) * 1])) for d in (-1, 1)]
        tokoh(m, T, n, o, yaw, ta, id=f"gd{j}", bob=-0.08 * max(w), rasa=dict(marah=0.7, buka=0.5 * g_, mata=1.1))
        B = rot(yaw)
        for t in ta:
            m.rod(o + B @ (V(*t) - V(0, 0, 0.1)), o + B @ (V(*t) + V(0, 0.05, 0.62)), 0.045, CAT, PASIR_, 7)


def maju_oni(T):
    """Letak garis depan pasukan oni pada detik T."""
    return kw(T, (36.8, -66.0), (39.4, -58.0), (42.0, -40.5), (47.5, -41.0))


def pasukan(m, T):
    suasana(m, T, V(-20, 4, 0), 0.05)
    gunung_barat(m)
    x = maju_oni(T)
    kerumunan(m, "oni", PASUKAN + V(x, 0, 0), TIMUR, T, 41, 1.7)
    for j in range(16):
        z = 7.2 * (j - 7.5)
        umbul(m, V(x - 6 - 17 * (j % 3), 0, z), T, (MERAH, ARANG, JUBAH_UNGU)[j % 3], 8.5, 1.25, j)
    for j in range(10):
        debu(m, V(x + 2, 0, 9 * (j - 4.5)), (0.9 * T + j / 10) % 1, 5, 4, 1.0, 0.35)
    # punggung dua pahlawan di depan
    pahlawan(m, T, V(-12.8, 0, -0.75), BARAT, (0.42, 1.45, 0.50, 0.15, 0.95, 0.2), True, 0, id="h13", rasa=dict(mata=1.3))
    tokoh(m, T, "aiko", V(-12.8, 0, 1.95), BARAT, [(-0.45, 1.35, 0.25), (0.42, 1.50, 0.45)], id="ak13", rasa=dict(marah=0.4))
    a = V(-12.8, 0, 1.95) + rot(BARAT) @ V(0.42, 1.5, 0.5)
    pedang(m, a, V(-0.15, 0.95, 0.1), None, 0.0)


XH = lambda T: -11.0 - 10.2 * (T - 39.4)                                       # pahlawan berlari ke arah oni


def serbu(m, T):
    suasana(m, T, V(XH(T), 4, 3), 0.08)
    gunung_barat(m)
    kastel(m)
    x = XH(T)
    f = (T - 39.4) * 5.2
    o = V(x, 0, 0)
    ay = sin(pi * f)
    pahlawan(m, T, o, BARAT, (0.55, 1.70 + 0.08 * ay, 0.35, 0.45, 0.75, -0.30), True, 0, dua=False, kiri=(-0.48, 1.65, 0.15 + 0.45 * ay), feet=lari_kaki(o, BARAT, f), lean=0.24, bob=0.12 * abs(ay), bank=0.05 * ay, id="h14", rasa=dict(marah=0.5, buka=0.75, mata=1.2, alis=0.3))
    a = V(x + 0.9, 0, 2.3)
    tokoh(m, T, "aiko", a, BARAT, [(-0.48, 1.65, 0.15 - 0.45 * ay), (0.60, 2.05, 0.30)], feet=lari_kaki(a, BARAT, f + 0.45), lean=0.26, bob=0.12 * abs(sin(pi * (f + 0.45))), id="ak14", rasa=dict(marah=0.8, buka=0.6))
    pedang(m, a + rot(BARAT) @ V(0.60, 2.05, 0.36), unit(V(0.25, 0.95, -0.35)), None, 0.0)
    p = SAMURAI + V(x + 3.2, 0, 0)
    kerumunan(m, "prajurit", p, BARAT, T, 42, 2.6)
    kerumunan(m, "oni", PASUKAN[:680] + V(maju_oni(T), 0, 0), TIMUR, T, 41, 2.6)
    for j in range(5):
        debu(m, V(x + 1.2 + 1.1 * j, 0, 1.5 * sin(3 * j)), (2.4 * T + j / 5) % 1 * 0.8, 1.4, 4, 0.8, 0.35)


C1 = V(-42.0, 0, 0)
RUSUH_O = np.concatenate((melingkar(8.5, 30, 150, 0, 2 * pi, 51),))
RUSUH_S = melingkar(8.0, 22, 44, 0, 2 * pi, 52)


def keributan(m, T, c=C1, buang=0.0):
    kerumunan(m, "oni", RUSUH_O + c, np.arctan2(-RUSUH_O[:, 0], -RUSUH_O[:, 2]) + 0.8 * np.sin(np.arange(len(RUSUH_O))), T, 53, 1.8, pusat=c)
    kerumunan(m, "prajurit", RUSUH_S + c, np.arctan2(RUSUH_S[:, 0], RUSUH_S[:, 2]) + 0.7 * np.sin(3 * np.arange(len(RUSUH_S))), T, 54, 2.0, pusat=c)
    r = np.random.default_rng(55).random((3, 9))
    for j in range(9):                                                         # percikan senjata di latar
        t = (T * 1.3 + r[0, j]) % 1
        a = 2 * pi * r[1, j]
        percik(m, c + V((10 + 6 * r[2, j]) * sin(a), 2.6, (10 + 6 * r[2, j]) * cos(a)), t * 0.7, 14, 5, j, 3, 0.5, 0.08, 6)


def perang_a(m, T):
    """Tiga oni sekaligus, hanya dengan sarung pedang."""
    suasana(m, T, C1 + V(0, 4, 0), 0.10 + 0.12 * sum(denyut(p, p + 0.25, T) for p in (42.5, 42.95, 43.7, 44.5)))
    keributan(m, T)
    kastel(m)
    gunung_barat(m)
    # oni merah: gada dari atas, ditahan, lalu dihantam perutnya
    pA = kw(T, (42.0, -3.4, 0.0), (42.5, -2.7, 0.0), (42.95, -2.7, 0.0), (43.6, -8.5, 0.6))
    ter = ease(42.95, 43.5, T)
    if T < 44.3:
        a = kw(T, (42.0, 0.35, 1.90, 0.10, 0.0, 0.9, -0.5), (42.30, 0.35, 2.05, 0.0, 0.0, 0.7, -0.8), (42.5, 0.25, 1.35, 0.75, 0.0, 0.10, 1.0), (42.9, 0.25, 1.40, 0.72, 0.0, 0.2, 1.0), (43.2, 0.9, 1.6, 0.1, 0.8, 0.6, 0.0))
        oni(m, T, C1 + V(pA[0], 1.6 * sin(pi * min(1, ter)) * (ter > 0), pA[1]), TIMUR, 2.3, 0, [V(-0.2, 1.3, 0.6) if T < 42.95 else V(-0.9, 1.5, 0.4), V(*a[:3])], arah=V(*a[3:]), buka=0.8, lean=0.15 - 0.9 * ter, takut=float(ter > 0.05), kaki=[V(-0.3, 0.3 * ter, 0.5 * ter), V(0.3, 0.45 * ter, 0.6 * ter)])
    # oni biru: ayunan mendatar, pahlawan merunduk, kakinya disapu
    tB = ease(43.72, 44.15, T)
    if T > 42.6:
        b = kw(T, (42.6, 1.0, 1.2, -0.1, 0.9, 0.2, -0.4), (43.15, 1.05, 1.15, -0.2, 0.9, 0.1, -0.5), (43.42, 0.1, 1.05, 0.9, -0.2, 0.0, 1.0), (43.6, -0.6, 1.05, 0.6, -1.0, 0.0, 0.2), (44.1, -0.6, 1.2, 0.5, -1.0, 0.4, 0.2))
        oB = C1 + V(0.8, 0, lerp(-6.5, -2.9, ease(42.6, 43.2, T)))
        oni(m, T, oB + V(-7.0 * ease(43.85, 44.5, T), 1.7 * sin(pi * tB), -1.5 * ease(43.85, 44.5, T)), 0.0, 2.2, 1, [V(-0.8, 1.0, 0.3), V(*b[:3])], arah=V(*b[3:]), buka=0.7, miring=1.45 * tB, takut=float(tB > 0.05), cula=1, kaki=[V(-0.3 + 0.5 * tB, 0.5 * tB, 0.2), V(0.3 + 0.6 * tB, 0.5 * tB, 0.1)])
    # oni hijau: dihantam dari udara
    gep = ease(44.5, 44.62, T)
    oC = C1 + V(lerp(-6.0, 3.0, ease(43.1, 44.2, T)), 0, lerp(8.0, 1.6, ease(43.1, 44.2, T)))
    if T > 43.1:
        oni(m, T, oC, BARAT, 2.35, 2, [V(-0.55, 1.75 - 0.6 * gep, 0.4), V(0.6, 1.80 - 0.7 * gep, 0.3)], buka=0.8, bob=-0.32 * gep, takut=float(T > 44.15), dongak=0.35 * (1 - gep), lean=0.1)
    # pahlawan
    p = kw(T, (42.0, 0.2, 0, 0), (42.5, 0, 0, 0), (42.95, -0.6, 0, 0), (43.35, 0.2, 0, -0.2), (43.72, 0.5, 0, -0.7), (44.0, 0.9, 0.2, 0.4), (44.25, 1.7, 3.1, 1.2), (44.5, 2.2, 3.3, 1.5), (44.8, 1.2, 0.2, 1.0))
    yaw = kw(T, (42.0, BARAT), (43.0, BARAT), (43.35, -pi), (43.8, -pi), (44.15, -pi * 1.5), (44.8, -pi * 1.5))
    v = kw(T, (42.0, *SIAGA), (42.42, 0.32, 2.60, 0.50, -1.0, 0.12, 0.10), (42.62, 0.32, 2.45, 0.50, -1.0, 0.12, 0.10), (42.78, 0.55, 1.70, 0.0, 0.5, 0.2, -0.8), (42.95, 0.10, 1.65, 1.0, -0.1, 0.1, 1.0), (43.3, 0.40, 1.50, 0.5, 0.8, 0.5, 0.2), (43.55, 0.70, 0.95, 0.2, 1.0, -0.1, 0.1), (43.74, 0.0, 0.75, 1.0, -0.4, -0.2, 0.9), (44.1, 0.30, 2.7, 0.1, 0.0, 0.8, -0.6), (44.35, 0.25, 2.9, 0.0, 0.0, 0.7, -0.75), (44.5, 0.15, 1.75, 0.95, 0.0, -0.4, 0.95), (44.8, 0.2, 1.7, 0.9, 0.0, -0.2, 1.0))
    runduk = denyut(43.15, 43.95, T)
    o = C1 + V(*p)
    kaki = kuda_kuda(o, yaw, 0.30 + 0.12 * runduk, 0.38) if p[1] < 0.15 else [(o + rot(yaw) @ V(0.22 * d, 0.45 + 0.25 * d, -0.35 * d), None) for d in (-1, 1)]
    _, _, a_, D_, _ = pahlawan(m, T, o, yaw, v, True, 0, feet=kaki, bob=-0.75 * runduk - 0.18 * denyut(42.45, 42.85, T), lean=0.12 + 0.15 * runduk, id="h15", rasa=dict(marah=0.6, mata=1.15, buka=0.35 + 0.3 * denyut(44.0, 44.6, T)))
    benturan(m, C1 + V(-0.9, 3.0, 0.1), T - 42.5, 1, 1.4)
    benturan(m, C1 + V(-2.0, 2.0, 0.0), T - 42.95, 2, 1.7)
    benturan(m, C1 + V(0.8, 0.9, -2.2), T - 43.73, 3, 1.4)
    benturan(m, C1 + V(2.7, 4.6, 1.6), T - 44.5, 4, 2.0)
    gelombang(m, oC + V(0, 0.1, 0), 0.8 + 11 * max(0, T - 44.5), 1.1, 0.15 + 2.6 * max(0, T - 44.5), 3) if T > 44.5 else None
    debu(m, oC, T - 44.52, 4, 12, 0.7)
    # Aiko di belakangnya
    aiko_tarung(m, T, C1 + V(-7.5, 0, -3.4), BARAT + 0.3)


def aiko_tarung(m, T, o, yaw, id="ak15"):
    u = (T * 1.55) % 1
    s = 1 if int(T * 1.55) % 2 else -1
    w = ease(0.15, 0.40, u) * (1 - ease(0.65, 0.95, u))
    g = lerp(V(0.55 * s, 2.1, 0.2), V(-0.45 * s, 1.55, 0.85), w)
    D = unit(lerp(V(0.7 * s, 0.8, -0.3), V(-0.8 * s, 0.1, 0.6), w))
    A = rot(yaw)
    tokoh(m, T, "aiko", o, yaw, [tuple(g - 0.34 * D), tuple(g)], feet=kuda_kuda(o, yaw, 0.30, 0.34), lean=0.12, turn=-0.2 * s, id=id, rasa=dict(marah=0.8, buka=0.4 * w, mata=1.0))
    P = pedang(m, o + A @ g, A @ D, None, 0.0)
    c = o + A @ V(0, 1.8, 0.2)
    q = [A @ (V(1.6 * s * cos(t), 0.35 * sin(t), 1.9 * sin(t) + 0.3)) for t in (0.2, 2.6)]
    sabet(m, q[0], q[1], c, T - u / 1.55 + 0.10, T - u / 1.55 + 0.26, T, 3, 0.5, 0.18)
    oni(m, T, o + A @ V(0.5, 0, 3.3), yaw + pi, 2.0, 3, [V(-0.8, 1.2, 0.4), V(0.75, 1.3, 0.4)], buka=0.7, lean=-0.10 * w, takut=float(w > 0.7))


JEJAK = [V(-46.5 - 2.65 * j, 0, 1.1 * sin(1.7 * j)) for j in range(6)]


def perang_b(m, T):
    """Berlari di atas kepala oni, lalu menghantam tanah."""
    kena = 46.55
    suasana(m, T, C1 + V(-18, 4, 0), 0.10 + 0.45 * denyut(kena, kena + 0.4, T))
    gunung_barat(m)
    kastel(m)
    keributan(m, T, C1 + V(-19, 0, 0))
    u = (T - 44.95) / 0.21                                                     # satu kepala tiap 0,21 detik
    j = int(np.clip(np.floor(u), 0, 5))
    f = float(np.clip(u - j, 0, 1)) if u < 6 else 1.0
    puncak = V(-64.5, 0, 0)
    H = 4.75
    for i, p in enumerate(JEJAK):                                              # oni yang jadi pijakan
        t = T - (44.95 + 0.21 * i)
        inj = denyut(0.0, 0.35, t)
        if not lega(m, p, puncak)[0]:
            continue
        oni(m, T, p, TIMUR + 0.4 * sin(2 * i), 2.0, (i + 1) % 4, [V(-0.8, 1.2, 0.35), V(0.8, 1.15, 0.35)], bob=-0.16 * inj, takut=float(t > 0), buka=0.5 + 0.3 * inj, cula=1 + i % 2, dongak=0.3 * float(t < 0))
    if u < 0:
        o = lerp(V(-43.0, 0, 0), JEJAK[0] + V(0, H, 0), ease(44.75, 44.95, T)) + V(0, 0.8 * denyut(44.7, 44.95, T), 0)
    elif u < 5:
        o = lerp(JEJAK[j], JEJAK[j + 1], f) + V(0, H + 0.75 * sin(pi * f), 0)
    else:
        w = np.clip((T - (44.95 + 1.05)) / (kena - 46.0), 0, 1)
        o = lerp(JEJAK[5] + V(0, H, 0), puncak, w) + V(0, 4 * 3.6 * w * (1 - w) - H * 0 * w, 0)
        o[1] = H * (1 - w) + 14.0 * w * (1 - w)
    di_udara = T < kena
    v = kw(T, (44.8, 0.55, 1.80, 0.2, 0.5, 0.75, -0.3), (46.0, 0.55, 1.80, 0.2, 0.5, 0.75, -0.3), (46.25, 0.2, 2.9, -0.05, 0.0, 0.6, -0.8), (46.42, 0.2, 2.9, -0.05, 0.0, 0.6, -0.8), (kena, 0.12, 1.15, 0.95, 0.0, -0.55, 0.85), (47.4, 0.12, 1.20, 0.95, 0.0, -0.5, 0.85))
    lari = u * 1.0
    kaki = lari_kaki(o, BARAT, lari, 0.55, 0.45) if u < 5 else ([(o + rot(BARAT) @ V(0.22 * d, 0.55 + 0.25 * d, -0.3 * d), None) for d in (-1, 1)] if di_udara else kuda_kuda(o, BARAT, 0.42, 0.55))
    pahlawan(m, T, o, BARAT, v, True, 0, dua=T > 46.05, kiri=None if T > 46.05 else (-0.6, 1.75, 0.3 * sin(pi * lari)), feet=kaki, lean=0.20 if di_udara else 0.30, bob=0 if di_udara else -0.55, id="h16", rasa=dict(marah=0.5, buka=0.7 if T > 46.1 else 0.3, mata=1.2, senyum=0.2))
    t = T - kena
    if t > 0:
        gelombang(m, puncak + V(0, 0.1, 0), 1.0 + 15 * t, 1.9, 0.12 + 1.35 * t, 3)
        serpih(m, puncak, t, 30, 8, 57, 0.4, COKELAT, None, (0, 3, 0))
        percik(m, puncak + V(0, 0.6, 0), t, 110, 13, 58, 3, 0.8, 0.13, 5)
        debu(m, puncak, t, 7, 16, 1.0, 0.5)
    retak(m, puncak + V(0, 0.05, 0), 5.0 * min(1.0, 0.2 + 6 * max(0.0, t)), 0.8 * (t > 0), 5)
    for i in range(14):                                                        # oni di sekelilingnya terpental
        a = 2 * pi * i / 14 + 0.2
        R0 = 3.4 + 0.7 * (i % 3)
        if V(sin(a), 0, cos(a)) @ unit((m.eye - puncak) * V(1, 0, 1)) > 0.80:
            continue
        x = max(0.0, t - 0.03 * (R0 - 3))
        e = V(sin(a), 0, cos(a))
        p = puncak + e * (R0 + 9.5 * x) + V(0, max(0.0, 8.5 * x - 9.5 * x * x), 0)
        oni(m, T, p, a + pi, 1.75, i % 4, [V(-0.75, 1.6 if x > 0 else 1.0, 0.4), V(0.75, 1.6 if x > 0 else 1.2, 0.4)], lean=-1.5 * min(1.0, 2.2 * x), takut=float(x > 0), buka=0.8, gada=x <= 0, halus=np.linalg.norm(p - m.eye) < 13, cula=1 + i % 2)


def hemat(m, T):
    """Menangkis sambil menjelaskan soal uang receh."""
    c = V(-40.0, 0, 0)
    suasana(m, T, c + V(4, 4, 2), 0.05)
    kerumunan(m, "oni", RUSUH_O + c + V(-3, 0, 0), np.arctan2(-RUSUH_O[:, 0], -RUSUH_O[:, 2]), T, 53, 1.8)
    kerumunan(m, "prajurit", RUSUH_S + c, np.arctan2(RUSUH_S[:, 0], RUSUH_S[:, 2]), T, 54, 2.0)
    gunung_barat(m)
    tangkis = (47.85, 48.65, 49.35, 50.25, 51.55)
    v = np.array([0.55, 1.65, 0.45, 0.45, 0.80, 0.10])
    ayun = 0.0
    for j, p in enumerate(tangkis):
        w = ease(p - 0.14, p, T) * (1 - ease(p + 0.10, p + 0.34, T))
        d = -1 if j % 2 else 1
        v = lerp(v, np.array([0.62 * d + 0.1, 2.55, -0.20, 0.85 * d, 0.45, -0.35]) if d > 0 else np.array([0.10, 2.75, -0.15, -0.95, 0.25, -0.2]), w)
        ayun += w
        benturan(m, c + V(-0.9, 3.1, -0.9 * d), T - p, j, 0.8)
    for j, (z, w_, d) in enumerate(((-1.9, 1, 1), (2.0, 0, -1))):              # dua oni memukul dari belakang
        w = sum(ease(p - 0.20, p, T) * (1 - ease(p + 0.06, p + 0.35, T)) for i, p in enumerate(tangkis) if (i % 2 == 0) == (d > 0))
        a = lerp(np.array([0.45, 1.85, 0.0, 0.1, 0.9, -0.4]), np.array([0.15, 1.45, 0.80, 0.0, 0.25, 1.0]), min(1, w))
        oni(m, T, c + V(-2.9, 0, z), TIMUR - 0.35 * np.sign(z) * -1, 2.05, w_, [V(-0.75, 1.0, 0.4), V(*a[:3])], arah=V(*a[3:]), buka=0.4 + 0.4 * min(1, w), lean=0.12 * min(1, w), cula=1 + j)
    koin = ease(50.35, 50.65, T) * (1 - ease(51.75, 52.0, T))
    k, H, a_, *_ = pahlawan(m, T, c, TIMUR + 0.05, v, True, 0, dua=False, kiri=tuple(lerp(V(-0.42, 1.30, 0.42), V(-0.52, 2.62, 0.72), koin)), id="h17", nod=0.02, turn=0.10 * sin(1.3 * T), rasa=dict(mata=0.85, senyum=0.15, alis=0.25, lirik=(0.0, 0.0)))
    if koin > 0.05:
        q = c + rot(TIMUR + 0.05) @ (lerp(V(-0.42, 1.30, 0.42), V(-0.52, 2.62, 0.72), koin) + V(0, 0.20, 0.06))
        R = rot(TIMUR) @ rot(6 * T) @ tilt(pi / 2)
        putar(m, q, [0.02, 0.15, 0.15, 0.02], [-0.02, -0.018, 0.018, 0.02], CAT, EMAS, R, 1.0, 0.014, 21)
        kilau(m, q + V(0.15, 0.12, -0.1), 0.16, m.eye, 2 * T)


def tunjuk(m, T):
    """Jenderal di atas bukit memberi perintah."""
    c = V(-150.0, 0, 40.0)
    suasana(m, T, c + V(6, 12, 0), 0.10)
    gunung_barat(m)
    putar(m, c - V(0, 0.5, 0), [26, 19, 11, 5.4, 0.02], [0, 3.6, 7.2, 8.0, 8.05], CAT, JUBAH_ABU, garis=0.10, n=33)
    a = ease(52.75, 53.05, T)
    v = kw(T, (52.0, 0.55, 0.75, 0.35, 0.05, -1.0, 0.1), (53.9, 0.55, 0.75, 0.35, 0.05, -1.0, 0.1))
    k = jend(m, T, c + V(0, 7.5, 0), TIMUR + 0.12, v, False, V(*lerp(V(-0.55, 0.75, 0.45), V(-0.30, 1.05, 0.95), a)), dongak=0.05, noleh=-0.05)
    asap_jenderal(m, T, k)
    for z in (-5.5, 5.5):
        umbul(m, c + V(-2.5, 6.2, z), T, ARANG, 8, 1.2, z)
    kerumunan(m, "oni", tebar(90, 61, -20, 26, -40, 40, 0) + c + V(18, 0, 0), TIMUR, T, 62, diam=True)
    if T > 53.1:                                                               # bayangan raksasa bangkit di belakang
        y = lerp(-26, -7, ease(53.05, 53.9, T))
        raksasa_(m, T, c + V(-34, y, -9), TIMUR, 13.5, tangan=[V(-1.0, 1.0, 0.4), V(0.9, 1.1, 0.4)], buka=0.6, gada=False)


# ============================================================ 6. raksasa
XR = ((53.9, -86.0), (54.45, -86.0), (55.0, -70.0), (55.6, -70.0), (56.1, -52.0), (56.6, -52.0), (57.0, -40.0), (58.9, -40.0))
INJAK = (55.0, 56.1, 57.0)
HAJAR = 57.75


def raksasa(m, T):
    g_ = sum(0.35 * denyut(p, p + 0.35, T) * sin(55 * T) for p in INJAK + (HAJAR,))
    suasana(m, T, V(-22, 8, 0), 0.05 + 0.10 * denyut(HAJAR, HAJAR + 0.5, T))
    gunung_barat(m)
    kastel(m, sudut=np.clip((T - HAJAR) / 1.5, 0, 1) if T > HAJAR else 0.0)
    x = kw(T, *XR)
    langkah = [0.0, 0.0]
    for j, (a, b) in enumerate(((54.45, 55.0), (55.6, 56.1), (56.6, 57.0))):
        langkah[j % 2] += denyut(a, b, T)
    v = kw(T, (53.9, 0.85, 1.05, 0.25, 0.3, 1.0, 0.2), (57.0, 0.85, 1.20, 0.10, 0.4, 1.0, -0.1), (57.45, 0.75, 1.85, -0.25, 0.4, 0.8, -0.6), (HAJAR, 0.25, 1.25, 0.95, 0.75, 0.05, 0.95), (58.3, -0.1, 0.95, 0.95, 0.1, -0.1, 1.0), (58.9, 0.2, 1.05, 0.7, 0.3, 0.5, 0.8))
    k = raksasa_(m, T, V(x, g_ * 0.4, 0), TIMUR, tangan=[V(-0.95, 0.85, 0.35), V(*v[:3])], arah=V(*v[3:]), kaki=[V(-0.27, 0.32 * langkah[0], 0.2 * langkah[0]), V(0.27, 0.32 * langkah[1], 0.2 * langkah[1])], buka=0.5 + 0.4 * denyut(57.2, 58.6, T) + 0.4 * denyut(54.0, 54.9, T), lean=0.10 + 0.12 * ease(57.4, HAJAR, T), dongak=-0.15, bob=-0.03 * abs(g_))
    for j, p in enumerate(INJAK):
        xx = (-70, -52, -38)[j]
        debu(m, V(xx + 3, 0.2, 2.8 * (1 if j % 2 else -1)), T - p, 9, 14, 1.0, 0.5)
        serpih(m, V(xx + 3, 0.2, 0), T - p, 14, 9, 60 + j, 0.7, COKELAT)
    t = T - HAJAR
    pecah(m, MENARA + V(0, 8, 0), t, 70, 17, 61, 1.5, (6, 3, 4), 1.3, (KERTAS, BATA, JUBAH_BIRU, COKELAT))
    debu(m, MENARA + V(0, 5, 0), t, 9, 16, 1.2, 0.5)
    kerumunan(m, "prajurit", tebar(26, 63, -24, -12, -9, 6, 2.0) + V(5 * ease(55, 58, T), 0, 0), TIMUR if T > 55.2 else BARAT, T, 64, 2.4, diam=T < 55.2, pusat=V(-38, 0, -6))
    aiko_o = V(-15.8, 0, 3.4)
    tokoh(m, T, "aiko", aiko_o, BARAT, [(-0.45, 1.6, 0.35), (0.5, 2.0, 0.3)], id="ak18", nod=-0.35 * ease(54.2, 55, T), rasa=dict(marah=0.3, mata=1.3, alis=0.6, buka=0.3))
    pedang(m, aiko_o + rot(BARAT) @ V(0.5, 2.0, 0.36), V(-0.2, 0.95, 0.1), None, 0.0)
    pahlawan(m, T, V(-14.8, 0, 6.0), BARAT, (0.42, 1.55, 0.55, 0.1, 0.9, 0.35), True, 0, id="h18", nod=-0.40 * ease(54.2, 55, T), bob=0.05 * g_, rasa=dict(mata=1.4, alis=0.8, buka=0.4))


GK = V(-21.0, 0, 3.0)                                                          # raksasa berdiri; kaki kanannya terangkat di atas Aiko
AK = GK + rot(TIMUR) @ (10.5 * V(0.24, 0, 0.62))


def balok_jatuh(m, c):
    kotak(m, c + V(0.2, 0.55, 0.1), (0.75, 0.62, 4.6), CAT, BATA, rot(0.25) @ tilt(0.10), 0.05)
    kotak(m, c + V(1.2, 0.35, -1.4), (0.6, 0.5, 3.6), CAT, COKELAT, rot(-0.7), 0.05)
    r = np.random.default_rng(66).random((4, 12))
    for j in range(12):
        kotak(m, c + V(5 * (r[0, j] - 0.5) + 1.4, 0.2, 7 * (r[1, j] - 0.5)), V(0.7, 0.35, 0.5) * (0.6 + r[2, j]), CAT, (KERTAS, BATA, JUBAH_BIRU)[j % 3], rot(6 * r[3, j]), 0.03)


def aiko_terjepit(m, T, bebas=0.0, id="ak19"):
    o = AK + V(-0.6, 0, 0)
    k, H = tokoh(m, T, "aiko", o, TIMUR + 0.35, [(-0.75, 0.75, 0.75), (0.80, 0.70, 0.55)], feet=[(o + rot(TIMUR + 0.35) @ V(0.25 * d, 0.0, -1.15), None) for d in (-1, 1)], bob=-0.95, lean=0.72, nod=-0.55, turn=0.0, id=id, rasa=dict(mata=1.35, alis=0.8, sedih=0.5, buka=0.45, lirik=(0, 0.8)))
    balok_jatuh(m, o + V(-1.0, 0, 0))
    return k


def kaki(m, T):
    turun = ease(59.0, 61.2, T)
    suasana(m, T, AK + V(4, 3, 3), 0.06)
    kastel(m, sudut=1.0)
    y = lerp(0.66, 0.30, turun)
    raksasa_(m, T, GK, TIMUR, tangan=[V(-1.05, 1.0, 0.3), V(1.0, 1.35, 0.1)], arah=V(0.4, 1, 0.1), kaki=[V(-0.27, 0, -0.15), V(0.24, y, 0.55)], buka=0.7, dongak=-0.25, takut=0.0)
    aiko_terjepit(m, T)
    kerumunan(m, "oni", tebar(70, 67, -75, -38, -45, 45, 0), TIMUR, T, 68, diam=True)
    r = np.random.default_rng(69).random((3, 26))
    for j in range(26):                                                        # tanah berjatuhan dari telapak
        t = (1.4 * T + r[0, j]) % 1
        kotak(m, AK + V(4.0 * (r[1, j] - 0.5) + 0.8, 10.5 * y * (1 - t * t), 3.0 * (r[2, j] - 0.5)), 0.10 + 0.1 * r[0, j], CAT, COKELAT, rot(5 * t + j), 0.012)


def cabut_(m, T):
    """Ibu jari mendorong pedang keluar, cahaya emas menyala."""
    o = V(-6.5, 0, -1.0)
    b = ease(61.45, 61.95, T)
    suasana(m, T, o + V(-1.6, 2.2, 0.5), 0.05 + 0.55 * b)
    kastel(m, sudut=1.0)
    yaw = BARAT
    A = rot(yaw)
    D = unit(V(0.85, 0.05, 0.45))
    g = V(-0.10 + 0.0, 1.55, 0.62)
    tokoh(m, T, "akun", o, yaw, [tuple(g + 0.85 * D * -1 + V(0.0, 0, 0.0) + D * 0.30), tuple(g + D * (0.10 + 0.55 * b))], baju="perang", feet=kuda_kuda(o, yaw, 0.36, 0.50), bob=-0.35, lean=0.28, nod=-0.12, id="h20", rasa=dict(marah=0.75, mata=1.0, senyum=-0.3))
    # sarung tertinggal di kiri, bilah keluar ke kanan
    S0 = o + A @ (g - 0.35 * D)
    d = A @ -D
    pedang(m, o + A @ (g + D * (0.10 + 0.55 * b)), d, A @ V(0, 0.3, 1), 1.0, False)
    for a_, w in ((0.0, EMAS), (0.12, BESI)):
        m.rod(S0 + a_ * d, S0 + (0.12 if w == EMAS else 2.05) * d, 0.10 if w == EMAS else 0.090, CAT, w, 13)
    m.rod(S0, S0 + 2.07 * d, 0.115, 3, 0, 13)
    if b > 0.05:
        kilau(m, o + A @ (g + D * (0.05 + 0.3 * b)) + V(-0.4, 0.1, 0), 0.45 * b, m.eye, 0.5 * T)
        abu_api(m, T, o + V(-1, 0, 0), 2.2, 60, 3, 1.0, 4.5, 1.2)


TEBAS = 62.35


def tebas(m, T):
    """Satu tebasan membelah raksasa dari bawah ke atas."""
    t = T - TEBAS
    lepas = max(0.0, T - 63.05)
    suasana(m, T, GK + V(4, 8, 0), 0.05 + 0.50 * denyut(TEBAS - 0.05, TEBAS + 0.9, T) + 0.30 * denyut(63.0, 64.0, T))
    gunung_barat(m)
    kastel(m, sudut=1.0)
    c = GK + V(0, 12, 0)
    n = unit(V(0.0, 0.10, 1))
    if t < 0:
        raksasa_(m, T, GK, TIMUR, tangan=[V(-1.05, 1.0, 0.3), V(1.0, 1.35, 0.1)], arah=V(0.4, 1, 0.1), kaki=[V(-0.27, 0, -0.15), V(0.24, 0.30, 0.55)], buka=0.8, dongak=-0.25, takut=1.0)
    elif lepas < 1.9:
        w = lepas**2
        b = raksasa_cetak("kaki")
        gt = 0.10 * sin(70 * T) * (lepas <= 0)
        belah(m, b, c, n, (V(0, -0.8 * w, 0.18 + 1.0 * lepas + gt), tilt(min(1.35, 0.42 * w + 0.10 * lepas)), GK + V(0, 0, 3.0)), (V(0, -0.8 * w, -0.18 - 1.0 * lepas - gt), tilt(-min(1.35, 0.42 * w + 0.10 * lepas)), GK + V(0, 0, -3.0)), o=GK)
        abu_api(m, T, GK, 6, 130, 3, 3.2, 26, 0.9)
    if -0.02 < t < 0.9:                                                        # tiang cahaya tebasan
        k = 1 - max(0.0, t) / 0.9
        for w_, v_ in ((0.55, 3), (0.22, 3)):
            a = GK + V(3.4, -0.5, 0)
            m.rod(a, a + V(-2.5, 62, 0) * ease(-0.02, 0.10, t), w_ * k, PIJAR, v_, 9)
        percik(m, GK + V(3, 10, 0), max(0, t), 160, 26, 70, 3, 0.9, 0.35, 5)
    for d in (-1, 1):
        debu(m, GK + V(0, 0.5, 13 * d), lepas - 1.45, 13, 18, 1.0, 0.55)
    abu_api(m, T, GK, 14, 100, 0, 2.4 * ease(63.2, 64.2, T), 18, 0.7)
    aiko_terjepit(m, T)
    # pahlawan melesat, lalu mendarat di belakang raksasa
    u = ease(TEBAS - 0.28, TEBAS + 0.05, T)
    o = lerp(V(-7.5, 0, 1.0), V(-13.2, 0, -1.2), u)
    v = kw(T, (62.0, 0.6, 1.4, 0.2, 0.8, -0.2, -0.4), (TEBAS - 0.08, 0.6, 1.2, 0.2, 0.8, -0.4, -0.3), (TEBAS + 0.06, 0.35, 2.95, 0.55, 0.25, 0.95, 0.10), (65.2, 0.40, 2.90, 0.50, 0.30, 0.93, 0.05))
    _, _, a_, D_, _ = pahlawan(m, T, o, BARAT, v, False, 1.0, feet=kuda_kuda(o, BARAT, 0.40, 0.55), bob=-0.30, lean=0.10, nod=-0.25, id="h21", rasa=dict(marah=0.7, buka=0.6 * denyut(TEBAS - 0.2, TEBAS + 0.6, T), mata=1.1))
    sabet(m, V(-1.8, -1.2, 1.0), V(-0.8, 3.6, -0.2), o + V(-0.4, 1.8, 0), TEBAS - 0.10, TEBAS + 0.06, T, 3, 1.2, 0.5)


def abu(m, T):
    """Pedangnya padam menjadi kelabu."""
    o = V(-13.2, 0, -1.2)
    padam = ease(66.1, 66.85, T)
    suasana(m, T, o + V(-1.5, 3, 0.5), 0.05 + 0.25 * (1 - padam))
    kastel(m, sudut=1.0)
    abu_api(m, T, o + V(-3, 0, 0), 9, 110, 0, 1.0, 9, -0.22)
    v = kw(T, (65.0, 0.40, 2.60, 0.55, 0.30, 0.93, 0.05), (65.7, 0.10, 1.75, 0.80, 0.70, 0.65, 0.12), (67.5, 0.05, 1.72, 0.82, 0.74, 0.62, 0.10))
    pahlawan(m, T, o, BARAT, v, False, 1 - padam, feet=kuda_kuda(o, BARAT, 0.30, 0.2), nod=0.12, id="h22", rasa=dict(mata=1.05 + 0.35 * padam, alis=0.3 + 0.6 * padam, sedih=0.5 * padam, senyum=0.35 - 0.8 * padam, lirik=(0.3, 0.1 - 0.3 * padam)))
    ab = V(-10.8, 0, 1.7)                                                      # Aiko selamat, lengannya terluka
    tokoh(m, T, "aiko", ab, BARAT + 0.3, [(-0.10, 1.40, 0.42), (0.30, 1.55, 0.35)], id="ak22", lean=0.10, rasa=dict(mata=1.0, sedih=0.4, alis=0.4))


def dari_asap(m, T):
    """Jenderal keluar dari asap; tidak ada senjata yang mempan."""
    x = kw(T, (67.4, -44.0), (71.5, -31.5))
    suasana(m, T, V(x + 5, 6, 2), 0.12)
    gunung_barat(m)
    o = V(x, 0, 0)
    f = (x + 44) / 3.6
    A = rot(TIMUR)
    kk = [V(0.26 * d, 0.16 * max(0, sin(pi * f + (d > 0) * pi)), 0.42 * cos(pi * f + (d > 0) * pi)) for d in (-1, 1)]
    k = jend(m, T, o, TIMUR, (0.62, 0.72, 0.30, 0.55, -0.55, 0.45), False, V(-0.62, 0.72, 0.15), kaki=kk, bob=0.02 * abs(sin(pi * f)), dongak=-0.10)
    asap_jenderal(m, T, k, 1.2, 12)
    r = np.random.default_rng(71).random((4, 34))                              # tirai asap
    for lapis in range(2):
        u = (0.10 * T + r[0]) % 1
        p = np.stack((-46 + 13 * r[1] * (1 - lapis) - 4, 0.5 + 11 * r[2] * (0.4 + u), 34 * (r[3] - 0.5)), 1)
    hadang = np.abs(p[:, 2]) < 4.5
    p[hadang, 0] -= 7
    asap(m, p, 3.0 + 1.6 * r[2], 0.30 + 0.45 * u, 1, 7)
    for j, (p_, z) in enumerate(((69.75, 0.55), (70.25, -0.7), (70.75, 0.1))):  # tombak yang patah di zirahnya
        t = T - p_
        q = k["P"](z / 2.6, 0.55, 0.40)
        if -0.5 < t < 0:
            a = q + V(13 * -t, 1.2 * -t * 2, -z * 6 * t)
            m.rod(a, a + V(3.0, 0.3, 0), 0.05, CAT, COKELAT, 7)
            putar(m, a, [0.03, 0.10, 0.005], [0, 0.12, 0.6], BILAH, 0.0, align(V(-1, -0.1, 0)), 0.4, 0.02, 7)
        benturan(m, q, t, j + 20, 1.1)
        pecah(m, q, t, 12, 7, 72 + j, 0.30, (4, 1, 0), 0.9, (COKELAT, PERAK))
    abu_api(m, T, o, 10, 70, 2, 1.2, 9, 0.35)


def senyum(m, T):
    c = V(-31.5, 0, 0)
    suasana(m, T, c + V(5, 6, 2.5), 0.16)
    gunung_barat(m)
    b = bicara(T) if 72.8 < T < 74.25 else 0.0
    k = jend(m, T, c, TIMUR, (0.62, 0.72, 0.30, 0.55, -0.55, 0.45), False, V(-0.62, 0.72, 0.15), noleh=0.0, dongak=-0.04, senyum=ease(71.6, 72.1, T), buka=0.9 * b, lean=0.12)
    asap_jenderal(m, T, k, 1.2, 12)
    abu_api(m, T, c, 8, 60, 2, 1.0, 9, 0.35)


# ============================================================ 7. malam: duel pertama
def rombongan(m, T):
    """Aiko dengan lengan dibebat dan dua prajurit di sisi pahlawan."""
    for j, (n, x, z) in enumerate((("prajurit", 10.6, -3.4), ("aiko", 9.6, -1.6), ("prajurit", 10.8, 3.4))):
        o = ARENA + V(x, 0, z)
        tg = [(-0.10, 1.42, 0.45), (0.22, 1.50, 0.50)] if n == "aiko" else [(-0.45, 1.5, 0.35), (0.50, 1.7, 0.4)]
        tokoh(m, T, n, o, BARAT, tg, id=f"rb{j}", rasa=dict(mata=1.25, sedih=0.6, alis=0.6))
        if n == "aiko":
            A = rot(BARAT)
            m.rod(o + A @ V(-0.30, 2.15, 0.30), o + A @ V(0.05, 1.38, 0.46), 0.09, CAT, KERTAS, 8)


def malam(m, T):
    malam_(m, T, ARENA + V(4, 5, 5), 0.25, petir_=((74.5, -120, -40), (76.6, -140, 50)))
    kastel(m, sudut=1.0)
    penonton(m, T)
    rombongan(m, T)
    s = kw(T, (74.3, 0.0), (76.6, 0.0), (78.2, 2.8), (78.9, 3.0))
    p0 = ARENA + V(8.2, 0, 0)
    o = p0 + V(-s, 0, 0)
    pahlawan(m, T, o, BARAT, (0.42, 1.60, 0.50, 0.1, 0.92, 0.35), True, 0, feet=tapak(p0, (-1, 0, 0), s, 0.70, BARAT), id="h23", rasa=dict(mata=1.3, alis=0.7, senyum=-0.4))
    k = jend(m, T, ARENA + V(-6.5, 0, 0), TIMUR, (0.62, 0.72, 0.30, 0.45, -0.70, 0.45), False, V(-0.62, 0.72, 0.15), dongak=-0.15)
    asap_jenderal(m, T, k)


def bertahan(m, T):
    o = ARENA + V(5.2, 0, 0)
    malam_(m, T, o + V(-3.2, 3.6, 1.2), 0.42)
    penonton(m, T, False)
    rombongan(m, T)
    telan = denyut(79.55, 79.95, T)
    pahlawan(m, T, o, BARAT, (0.52, 1.42, 0.62, 0.42, 0.86, 0.25), True, 0, feet=kuda_kuda(o, BARAT, 0.32, 0.40), bob=-0.12, nod=0.02 + 0.10 * telan, id="h24", rasa=dict(mata=1.25, marah=0.35, alis=0.3, senyum=-0.45 + 0.4 * ease(79.5, 80, T), buka=0.0))


def duel_gerak(T, kunci_h, kunci_j, kunci_v, kunci_w):
    """Letak pahlawan, letak jenderal, pedang pahlawan, pedang jenderal."""
    return kw(T, *kunci_h), kw(T, *kunci_j), kw(T, *kunci_v), kw(T, *kunci_w)


J_SIAP = (0.42, 1.10, 0.45, 0.10, 0.90, 0.35)
J_ATAS = (0.20, 1.80, 0.00, 0.0, 0.75, -0.70)
J_TURUN = (0.05, 0.70, 0.95, 0.0, -0.35, 1.0)
J_KANAN = (0.85, 1.05, 0.05, 0.95, 0.10, -0.40)
J_KIRI = (-0.45, 0.95, 0.75, -0.95, 0.0, 0.45)
TAHAN_A, TAHAN_B, TAHAN_C = (0.40, 2.55, 0.55, -1.0, 0.10, 0.15), (0.45, 1.75, 0.70, 0.12, 0.95, -0.10), (-0.10, 1.80, 0.75, -0.12, 0.95, 0.0)


def babak(m, T, c, kh, kj, kv, kw_, pukul, sarung=True, utuh=1.0, sisa=True, fajar=0.0, petir_=(), cahaya=0.34, id="h30", rasa=None, lompat=None, tanpa=False, **a):
    """Satu rangkaian duel. pukul = (detik, titik, kekuatan)."""
    h, j, v, w = duel_gerak(T, kh, kj, kv, kw_)
    o, q = c + V(*h[:3]), c + V(*j[:3])
    mid = 0.5 * (o + q) + V(0, 4.0, 0)
    malam_(m, T, lerp(mid, m.eye, 0.25), cahaya + 0.16 * sum(denyut(p[0], p[0] + 0.25, T) for p in pukul), fajar, petir_=petir_)
    yh = ke(o, q) if a.get("yaw") is None else a["yaw"]
    yj = ke(q, o) if a.get("yawj") is None else a["yawj"]
    kena = max([denyut(p[0], p[0] + 0.35, T) for p in pukul] + [0.0])
    udara = h[1] > 0.12
    f = 1.1 * (h[0] + h[2])
    kaki_ = [(o + rot(yh) @ V(0.24 * d, 0.35 + 0.28 * d, -0.40 * d), None) for d in (-1, 1)] if udara else [(o + rot(yh) @ V(0.30 * d, 0.03 + 0.22 * max(0.0, d * sin(3.5 * f)), -0.42 * d + 0.15 * cos(3.5 * f)), None) for d in (-1, 1)]
    r = dict(mata=1.15 + 0.2 * kena, marah=0.55, buka=0.25 + 0.4 * kena, senyum=-0.25, alis=0.2)
    r.update(rasa or {})
    _, _, a_, D_, _ = pahlawan(m, T, o, yh, v, sarung, 0.0, feet=kaki_, bob=-0.25 * kena + (h[3] if len(h) > 3 else 0.0), lean=0.10 - 0.18 * kena + (h[4] if len(h) > 4 else 0.0), nod=-0.15, id=id, rasa=r, utuh=utuh, tanpa=tanpa, bank=h[5] if len(h) > 5 else 0.0)
    fj = 0.30 * (j[0] + j[2])
    kk = [V(0.28 * d, 0.12 * max(0.0, d * sin(3.6 * fj)) + (0.25 + 0.1 * d if j[1] > 0.2 else 0), 0.30 * d * cos(3.6 * fj) * -1 + (0.1 * d)) for d in (-1, 1)]
    k = jend(m, T, q, yj, w, True, kaki=kk, lean=0.16 + 0.10 * kena, dongak=-0.20, buka=0.45 * kena + 0.15, bob=-0.02 * kena)
    asap_jenderal(m, T, k, 1.0, 8)
    for i, (p, titik, kuat) in enumerate(pukul):
        benturan(m, c + V(*titik), T - p, 30 + i + int(p * 7) % 11, kuat, 3 if i % 2 else 0)
    return o, q, a_, D_, k


def jejak(m, k, T, a, b, P0, P1, warna=2, lebar=1.1, s=1.0):
    """Jejak golok jenderal, titik di koordinat dasarnya."""
    c = k["P"](0, 0.65, 0.1)
    R = k["R"]
    sabet(m, k["s"] * (R @ V(*P0)), k["s"] * (R @ V(*P1)), c, a, b, T, warna, lebar, 0.30, 19)


def duel_a(m, T):
    """Tiga serangan yang tak bisa ditahan: ia hanya bisa menghindar."""
    kastel(m, sudut=1.0)
    penonton(m, T)
    o, q, a, D, k = babak(m, T, ARENA,
        ((80.2, 5.2, 0, 0, 0, 0, 0), (80.75, 4.6, 0, 0, 0, 0, 0), (81.0, 4.8, 0.1, 2.6, -0.9, 0.3, 0.6), (81.3, 4.2, 0, 3.3, -0.5, 0.1, 0), (81.62, 4.0, 0, 2.4, -1.0, 0.3, 0), (81.9, 4.5, 0, 1.8, 0, 0, 0), (82.2, 5.2, 0.9, 1.6, 0, -0.2, 0), (82.6, 8.0, 0, 1.0, -0.2, 0, 0)),
        ((80.2, -4.2, 0, 0), (80.95, 0.6, 0, 0), (81.3, 0.7, 0, 0.4), (82.0, 1.2, 0, 0.8), (82.6, 3.0, 0, 0.8)),
        ((80.2, *SIAGA), (81.0, 0.55, 1.3, 0.4, 0.8, 0.4, 0.2), (81.6, 0.35, 1.2, 0.7, 0.9, 0.4, 0.1), (82.2, *TAHAN_B), (82.6, *SIAGA)),
        ((80.2, *J_SIAP), (80.65, *J_ATAS), (80.95, *J_TURUN), (81.2, *J_TURUN), (81.42, *J_KANAN), (81.68, *J_KIRI), (81.95, 0.35, 0.95, -0.25, 0.0, 0.05, 1.0), (82.18, 0.15, 0.95, 1.05, 0.0, 0.0, 1.0), (82.6, *J_SIAP)),
        ((80.95, (4.6, 0.3, 0.0), 1.6), (82.2, (4.7, 2.1, 1.4), 1.0)), petir_=((81.7, -110, 30),), id="h25")
    jejak(m, k, T, 80.68, 80.95, (0, 1.6, -0.6), (0, -0.4, 1.7))
    jejak(m, k, T, 81.42, 81.68, (1.6, 0.2, -0.3), (-1.4, 0.0, 1.1))
    t = T - 80.95
    c = ARENA + V(4.8, 0, 0)
    if t > 0:
        serpih(m, c, t, 22, 7, 81, 0.35, COKELAT, None, (0, 2, 0))
        gelombang(m, c + V(0, 0.1, 0), 0.6 + 9 * t, 0.9, 0.2 + 2.0 * t, 0)
    retak(m, c + V(0, 0.05, 0), 4.0 * min(1, 0.2 + 6 * max(0, t)), 0.8 * (t > 0), 3)


PATAH = 86.18


def duel_b(m, T):
    """Hujan tebasan, lalu sarung pedangnya hancur."""
    kastel(m, sudut=1.0)
    penonton(m, T)
    o, q, a, D, k = babak(m, T, ARENA,
        ((82.6, 6.6, 0, 1.0, 0, 0, 0), (83.0, 6.2, 0, 0.8, 0, 0, 0), (83.9, 4.8, 0, 0.4, 0, 0, 0), (84.35, 4.4, 0, 0.4, -0.2, 0, 0), (84.62, 3.4, 2.7, 0.6, 0, 0.3, 0), (84.9, 2.4, 2.4, 0.4, 0, 0.3, 0), (85.15, 2.2, 0, 0.2, -0.3, 0, 0), (85.75, 2.6, 0, 0.2, -0.45, -0.1, 0), (PATAH, 3.0, 0, 0.2, -0.3, 0, 0), (86.6, 6.8, 0, 0.2, -0.55, 0.25, 0), (87.0, 7.4, 0, 0.2, -0.5, 0.2, 0)),
        ((82.6, 1.2, 0, 0.6), (83.9, -0.6, 0, 0.3), (84.62, -1.6, 0, 0.2), (85.15, -2.2, 0, 0.1), (PATAH, -1.3, 0, 0.1), (87.0, -0.6, 0, 0.1)),
        ((82.6, *SIAGA), (82.95, *TAHAN_B), (83.2, *SIAGA), (83.42, *TAHAN_C), (83.65, *SIAGA), (83.88, *TAHAN_A), (84.2, *SIAGA), (84.6, 0.3, 2.8, 0.0, 0, 0.7, -0.7), (84.9, 0.15, 1.7, 1.0, 0, -0.1, 1.0), (85.15, *TAHAN_A), (85.8, 0.40, 2.35, 0.60, -1.0, 0.10, 0.12), (PATAH, *TAHAN_A), (86.5, 0.5, 1.2, 0.5, 0.6, 0.3, 0.6), (87.0, 0.5, 1.2, 0.5, 0.6, 0.3, 0.6)),
        ((82.6, *J_KANAN), (82.95, *J_KIRI), (83.18, *J_KIRI), (83.42, *J_KANAN), (83.62, *J_ATAS), (83.88, 0.10, 1.25, 0.90, 0.0, 0.25, 1.0), (84.30, *J_KANAN), (84.62, *J_KIRI), (84.95, *J_ATAS), (85.15, 0.10, 1.25, 0.90, 0.0, 0.25, 1.0), (85.8, 0.10, 1.10, 0.95, 0.0, 0.15, 1.0), (86.0, *J_ATAS), (PATAH, 0.08, 1.05, 0.95, 0.0, 0.05, 1.0), (86.6, *J_TURUN), (87.0, *J_TURUN)),
        ((82.95, (4.7, 2.5, 0.7), 1.1), (83.42, (4.0, 2.5, 0.6), 1.1), (83.88, (3.4, 3.2, 0.4), 1.4), (85.15, (0.9, 3.2, 0.2), 1.6), (PATAH, (1.9, 3.0, 0.2), 2.4)), sarung=T < PATAH, petir_=((84.0, -120, -60), (86.15, -100, 10)), id="h26")
    jejak(m, k, T, 82.75, 82.95, (1.5, 0.2, -0.2), (-1.2, 0.0, 1.2))
    jejak(m, k, T, 83.24, 83.42, (-1.4, 0.2, 0.6), (1.4, 0.2, 0.6))
    jejak(m, k, T, 84.38, 84.62, (1.6, -0.2, -0.3), (-1.4, -0.2, 1.1))
    jejak(m, k, T, 86.0, PATAH, (0, 1.6, -0.6), (0, 0.2, 1.8), 2, 1.5)
    if 85.15 < T < 85.8:                                                       # menahan sekuat tenaga
        percik(m, ARENA + V(1.0, 3.2, 0.2), (T * 5) % 0.45, 26, 6, int(T * 5), 3, 0.45, 0.06, 6)
    t = T - PATAH
    pecah(m, ARENA + V(2.2, 2.9, 0.2), t, 30, 9, 82, 0.42, (3, 1, 0), 1.1, (BESI, EMAS, MERAH))
    if t > 0:
        gelombang(m, ARENA + V(2.2, 0.1, 0.2), 0.8 + 13 * t, 1.2, 0.15 + 1.7 * t, 0)


# ============================================================ 8. duel kedua: atap, pagoda, tiga tebasan
BUB = 19.0                                                                     # tinggi bubungan gerbang


def di_atap(m, T):
    """Duel di bubungan gerbang, disambar petir."""
    kastel(m, sudut=1.0)
    c = V(0, BUB, 0)
    zh = kw(T, (86.95, 2.6), (87.55, 1.2), (88.1, -0.4), (88.7, -2.2), (89.1, -3.6), (89.6, -4.6))
    sh = kw(T, (86.95, 0.4), (87.2, 0.0), (89.0, 0.0), (89.25, 1.3), (89.6, 1.2))
    babak_ = babak(m, T, c,
        tuple((t, 0, 0 if t < 89.05 else 0, 0) for t in (86.95, 87.5)) if False else ((86.95, 0, 0.9, 2.6, 0, 0, 0), (87.2, 0, 0, 2.0, -0.2, 0, 0), (87.55, 0, 0, 1.2, 0, 0, 0), (88.1, 0, 0, -0.4, 0, 0, 0), (88.7, 0, 0, -2.2, -0.2, 0, 0), (89.0, 0.2, 0, -3.0, -0.4, 0, 0), (89.3, 2.2, 1.9, -4.0, 0, 0.3, 0), (89.6, 5.0, 1.6, -5.4, 0, 0.4, 0)),
        ((86.95, 0, 0, 7.4), (87.55, 0, 0, 5.2), (88.1, 0, 0, 3.6), (88.7, 0, 0, 1.7), (89.6, 0, 0, 0.8)),
        ((86.95, *SIAGA), (87.5, *TAHAN_B), (87.75, *SIAGA), (88.08, *TAHAN_C), (88.35, *SIAGA), (88.68, *TAHAN_A), (89.1, *SIAGA), (89.6, 0.6, 2.0, 0.2, 0.6, 0.7, 0.0)),
        ((86.95, *J_ATAS), (87.22, *J_KANAN), (87.5, *J_KIRI), (87.8, *J_KIRI), (88.08, *J_KANAN), (88.40, *J_ATAS), (88.68, 0.10, 1.25, 0.90, 0.0, 0.25, 1.0), (89.0, *J_KANAN), (89.25, *J_KIRI), (89.6, *J_KIRI)),
        ((87.5, (0.3, 2.5, 3.0), 1.3), (88.08, (0.3, 2.5, 1.3), 1.3), (88.68, (0.2, 3.2, -0.6), 1.9)), sarung=False, petir_=((87.45, -90, -30), (88.65, -70, 14), (89.3, -110, 60)), id="h27")
    k = babak_[4]
    jejak(m, k, T, 87.28, 87.5, (1.5, 0.2, -0.2), (-1.2, 0.0, 1.2))
    jejak(m, k, T, 87.88, 88.08, (-1.4, 0.2, 0.6), (1.4, 0.2, 0.6))
    jejak(m, k, T, 88.48, 88.68, (0, 1.6, -0.6), (0, 0.4, 1.8), 2, 1.4)
    jejak(m, k, T, 89.05, 89.25, (1.6, -0.2, -0.3), (-1.4, -0.2, 1.1))
    r = np.random.default_rng(83).random((3, 30))
    for j in range(30):                                                        # genting beterbangan
        p = (87.5, 88.08, 88.68)[j % 3]
        t = T - p
        if 0 < t < 1.2:
            kotak(m, c + V(3 * (r[0, j] - 0.5) * (1 + 5 * t), 0.2 + 4 * r[1, j] * t - 7 * t * t, (3.0, 1.3, -0.6)[j % 3] + 5 * (r[2, j] - 0.5) * t), (0.35, 0.10, 0.45), GENTING, 3, rot(6 * t + j) @ tilt(7 * t), 0.02)


def di_pagoda(m, T):
    """Tangkap-menangkap di atap pagoda bersusun."""
    kastel(m, sudut=1.0)
    c = PAG
    # atap susun ada di y = 5, 9.75, 14.1 ; pahlawan melompat naik lalu terlempar
    o, q, a, D, k = babak(m, T, c,
        ((89.55, -9.5, 9.0, 9.0, 0, 0.3, 0), (89.85, -5.0, 6.4, 6.0, -0.3, 0, 0), (90.0, -4.4, 6.3, 5.2, -0.3, 0, 0), (90.3, -2.6, 12.4, 4.6, 0, 0.2, 0), (90.5, -1.4, 11.2, 4.6, -0.2, 0, 0), (91.0, 0.4, 11.2, 4.5, 0, 0, 0), (91.5, 1.8, 11.2, 4.4, -0.2, 0, 0), (91.72, 2.4, 11.4, 4.5, 0, -0.3, 0), (92.05, 6.0, 9.0, 8.2, 0, -0.9, 0.5)),
        ((89.55, -16, 13.0, 9.0), (90.2, -7.5, 9.0, 6.0), (90.55, -6.0, 11.4, 4.4), (90.75, -4.6, 11.1, 4.4), (91.3, -2.6, 11.1, 4.3), (92.05, -1.6, 11.1, 4.3)),
        ((89.55, 0.6, 2.0, 0.2, 0.6, 0.7, 0.0), (90.5, *SIAGA), (91.02, *TAHAN_B), (91.25, *SIAGA), (91.68, *TAHAN_C), (92.05, 0.8, 2.0, 0.0, 0.8, 0.5, 0.0)),
        ((89.55, *J_ATAS), (90.4, *J_ATAS), (90.72, *J_TURUN), (90.85, *J_KANAN), (91.02, *J_KIRI), (91.4, *J_KIRI), (91.68, *J_KANAN), (92.05, *J_KANAN)),
        ((91.02, (-1.6, 13.8, 4.6), 1.4), (91.68, (0.4, 13.6, 4.6), 2.2)), sarung=False, petir_=((90.7, -60, -70), (91.7, -30, -90)), id="h28", rasa=dict(buka=0.5))
    jejak(m, k, T, 90.5, 90.72, (0, 1.6, -0.6), (0, -0.2, 1.8), 2, 1.4)
    jejak(m, k, T, 90.86, 91.02, (1.5, 0.2, -0.2), (-1.2, 0.0, 1.2))
    jejak(m, k, T, 91.48, 91.68, (-1.5, 0.2, 0.4), (1.5, 0.3, 0.8), 2, 1.3)
    debu(m, c + V(-4.6, 11, 4.4), T - 90.74, 4, 10, 0.8, 0.5)
    pecah(m, c + V(-4.4, 11, 4.6), T - 90.74, 26, 9, 84, 0.5, (0, 3, 2), 1.0, (JUBAH_ABU, COKELAT, BATA))


POTONG = (93.55, 94.12, 94.78)
CJ = V(24.0, 0, 3.0)                                                           # jenderal di tengah halaman


def tiga_tebasan(m, T):
    """Gerbang, menara, dan lonceng, masing-masing satu tebasan."""
    u = [np.clip((T - p) / d, 0, 1) if T > p else 0.0 for p, d in zip(POTONG, (1.9, 1.7, 1.1))]
    malam_(m, T, CJ + V(4, 6, 5), 0.30 + 0.25 * sum(denyut(p, p + 0.35, T) for p in POTONG), petir_=((93.5, -90, 40), (94.7, 20, -120)))
    kastel(m, *u, sudut=1.0)
    arah = [G + V(0, 6, 0), PAG + V(0, 9, 0), LON + V(0, 4, 0)]
    yaw = kw(T, (92.0, ke(CJ, G)), (93.45, ke(CJ, G)), (93.95, ke(CJ, PAG) - 0 * pi), (94.12, ke(CJ, PAG)), (94.6, ke(CJ, LON)), (95.3, ke(CJ, LON)))
    v = kw(T, (92.0, *J_KANAN), (93.35, *J_KANAN), (POTONG[0], *J_KIRI), (93.8, *J_KIRI), (POTONG[1] + 0.0, *J_KANAN), (94.45, *J_ATAS), (POTONG[2], *J_TURUN), (95.3, *J_TURUN))
    k = jend(m, T, CJ, yaw, v, True, lean=0.12, dongak=0.05, buka=0.5)
    asap_jenderal(m, T, k)
    for j, (p, a) in enumerate(zip(POTONG, arah)):                             # bilah angin merah melesat
        t = T - p + 0.10
        if 0 < t < 0.55:
            e = unit((a - CJ) * V(1, 0, 1))
            sm = unit(np.cross(up, e))
            L = np.linalg.norm((a - CJ) * V(1, 0, 1))
            c = CJ + e * min(1.25 * L, 3 + 190 * t) + V(0, lerp(3.4, a[1], min(1, 4 * t)), 0)
            x = np.linspace(-1, 1, 17)
            w = (4 + 26 * t) * (0.6 if j == 2 else 1)
            mi = (0.42, -0.45, 0.6)[j]
            pts = c + np.outer(x * w, unit(sm + mi * up)) - np.outer(0.25 * w * x * x, e)
            sabetan(m, pts, np.broadcast_to(2.6 * unit(up - mi * sm + 0.3 * e), pts.shape), 0.05 + 0.9 * t / 0.55, 0)
        debu(m, a * V(1, 0, 1) + V(3 * (j == 1), 0.4, 0), T - p - (1.25, 1.2, 0.6)[j], (10, 11, 5)[j], 16, 1.1, 0.5)
        percik(m, a, T - p, 60, 15, 85 + j, 0, 0.8, 0.22, 6)
    # pahlawan berlari menghindar
    x = 15.0 + 4.2 * (T - 92.0)
    f = (T - 92.0) * 5.0
    o = V(x, 0, 9.5 - 1.2 * (T - 92))
    pahlawan(m, T, o, TIMUR + 0.3, (0.55, 1.6, 0.3, 0.4, 0.5, -0.6), False, 0, dua=False, kiri=(-0.5, 1.7, 0.4 * sin(pi * f)), feet=lari_kaki(o, TIMUR + 0.3, f), lean=0.28, turn=-0.5 * sin(2 * T), id="h29", rasa=dict(mata=1.4, alis=0.9, buka=0.7))


# ============================================================ 9. duel ketiga: habis tenaga
C3 = V(17.0, 0, 1.0)


def rusak_semua(m):
    kastel(m, 1.0, 1.0, 1.0, 1.0)


def duel_c(m, T):
    """Ia menahan semuanya, tetapi makin rendah."""
    rusak_semua(m)
    h = [0, -0.12, -0.28, -0.46, -0.66]
    pk = (95.65, 96.2, 96.75, 97.3)
    o, q, a, D, k = babak(m, T, C3,
        ((95.2, 2.6, 0, 0, 0, 0, 0), (95.65, 3.0, 0, 0, h[1], 0, 0), (96.2, 3.5, 0, 0, h[2], 0, 0), (96.75, 4.0, 0, 0, h[3], 0, 0), (97.3, 4.5, 0, 0, h[4], 0, 0), (97.95, 4.8, 0, 0, -0.75, 0.1, 0)),
        ((95.2, -2.2, 0, 0), (96.2, -1.2, 0, 0), (97.3, -0.2, 0, 0), (97.95, 0.2, 0, 0)),
        ((95.2, *SIAGA), (95.62, *TAHAN_B), (95.9, *TAHAN_A), (96.18, *TAHAN_C), (96.45, *TAHAN_A), (96.72, *TAHAN_A), (97.27, *TAHAN_A), (97.95, 0.40, 2.30, 0.60, -1.0, 0.05, 0.15)),
        ((95.2, *J_KANAN), (95.65, *J_KIRI), (95.9, *J_KIRI), (96.2, *J_KANAN), (96.5, *J_ATAS), (96.75, 0.10, 1.15, 0.92, 0.0, 0.15, 1.0), (97.05, *J_ATAS), (97.3, 0.10, 1.05, 0.95, 0.0, 0.05, 1.0), (97.95, 0.10, 0.98, 0.97, 0.0, 0.0, 1.0)),
        ((95.65, (1.6, 2.4, 0.1), 1.3), (96.2, (2.1, 2.3, 0.1), 1.3), (96.75, (2.4, 2.9, 0.0), 1.7), (97.3, (2.9, 2.6, 0.0), 2.0)), sarung=False, id="h31", petir_=((96.7, -120, -20),), rasa=dict(sedih=0.35, marah=0.35))
    jejak(m, k, T, 95.42, 95.65, (1.5, 0.2, -0.2), (-1.2, 0.0, 1.2))
    jejak(m, k, T, 95.98, 96.2, (-1.4, 0.2, 0.6), (1.4, 0.2, 0.6))
    jejak(m, k, T, 96.55, 96.75, (0, 1.6, -0.6), (0, 0.3, 1.8), 2, 1.3)
    jejak(m, k, T, 97.1, 97.3, (0, 1.6, -0.6), (0, 0.2, 1.8), 2, 1.4)
    for p in pk[2:]:
        retak(m, C3 + V(4.2, 0.05, 0), 3.4 * min(1, 0.2 + 6 * max(0, T - p)), 0.8 * (T > p), 4)
        debu(m, C3 + V(4.2, 0, 0), T - p, 2.6, 9, 0.7)


def duel_d(m, T):
    """Bangkit sekali lagi, lalu dilempar."""
    rusak_semua(m)
    lempar, bangun, akhir_ = 98.35, 99.35, 100.72
    t2 = np.clip((T - akhir_) / 0.95, 0, 1)
    o, q, a, D, k = babak(m, T, C3,
        ((97.9, 4.8, 0, 0, -0.75, 0.1, 0), (lempar, 5.0, 0, 0, -0.7, 0, 0), (98.6, 8.0, 1.0, 0.6, 0, -0.9, 0), (98.85, 10.0, 0, 1.0, -1.15, -0.5, 0), (99.1, 10.2, 0, 1.0, -1.1, 0.2, 0), (99.7, 10.2, 0, 1.0, -0.25, 0.25, 0.05), (100.05, 9.6, 0, 0.9, -0.1, 0.3, 0), (100.5, 5.6, 0, 0.4, 0, 0.35, 0), (akhir_, 5.0, 0.3, 0.3, 0, 0.1, 0), (101.1, 7.6, 2.6, 0.5, 0, -1.0, 0.5), (101.5, 10.4, 0.6, 0.8, -0.8, -1.2, 0.3), (101.65, 11.0, 0, 0.9, -1.25, -1.0, 0), (102.0, 11.4, 0, 0.9, -1.25, -1.0, 0)),
        ((97.9, 0.2, 0, 0), (lempar, 1.0, 0, 0), (99.3, 1.4, 0, 0.1), (100.5, 1.6, 0, 0.2), (102.0, 2.6, 0, 0.3)),
        ((97.9, 0.40, 2.30, 0.60, -1.0, 0.05, 0.15), (98.5, 0.9, 1.8, 0.1, 0.9, 0.3, 0.2), (99.1, 0.55, 1.05, 0.55, 0.1, -0.9, 0.4), (99.7, 0.50, 1.55, 0.60, 0.1, 0.6, 0.8), (100.3, 0.45, 2.3, 0.1, 0.3, 0.8, -0.5), (akhir_ - 0.05, 0.2, 2.1, 0.8, 0.0, 0.4, 0.9), (101.1, 0.9, 2.0, 0.0, 0.8, 0.5, 0.0), (102.0, 0.9, 1.6, 0.0, 0.9, 0.2, 0.0)),
        ((97.9, 0.10, 0.98, 0.97, 0.0, 0.0, 1.0), (98.1, *J_KANAN), (lempar, *J_KIRI), (98.8, *J_SIAP), (100.4, *J_KANAN), (akhir_, *J_KIRI), (101.2, *J_KIRI), (102.0, *J_SIAP)),
        ((lempar, (3.2, 2.0, 0.1), 2.0), (akhir_, (3.6, 2.6, 0.2), 3.0)), sarung=False, id="h32", tanpa=T > akhir_ + 0.02, petir_=((100.7, -60, 40),), rasa=dict(sedih=0.6, marah=0.2, mata=1.0))
    jejak(m, k, T, 98.15, lempar, (1.6, -0.1, -0.3), (-1.4, 0.0, 1.1), 2, 1.3)
    jejak(m, k, T, 100.5, akhir_, (1.6, -0.4, -0.3), (-1.4, 0.6, 1.1), 2, 1.7)
    debu(m, C3 + V(10, 0, 1), T - 98.85, 2.8, 10, 0.8)
    debu(m, C3 + V(11, 0, 0.9), T - 101.62, 3.2, 12, 0.9)
    t = T - akhir_
    if t > 0.02:                                                               # pedangnya terlepas dan berputar
        w = min(1.0, t / 0.85)
        g = lerp(C3 + V(5.0, 2.4, 0.8), PEDANG_TANAH, w) + V(0, 4.2 * w * (1 - w), 0)
        th = 11 * (1 - w)
        pedang(m, g, unit(V(cos(th) * -0.2 + 1.0 * (w >= 1), sin(th), 0.8 * cos(th))) if w < 1 else ARAH_TANAH, up, 0.0)


OH = V(28.2, 0, 1.9)                                                           # pahlawan berlutut
PEDANG_TANAH, ARAH_TANAH = V(27.5, 0.12, 3.35), unit(V(-1.0, 0.0, 0.12))
OJ = V(20.8, 0, 1.6)


def berlutut(m, T, o=OH, id="h33", nyala=0.0, **a):
    """Pahlawan bertumpu pada satu lutut menghadap -x."""
    r = a.pop("rasa", {})
    return tokoh(m, T, "akun", o, BARAT, a.pop("tangan", [(-0.55, 0.80, 0.40), (0.50, 1.00, 0.45)]), baju="perang", feet=[(o + rot(BARAT) @ V(0.26, 0.0, 0.42), None), (o + rot(BARAT) @ V(-0.26, 0.0, -0.75), None)], bob=a.pop("bob", -0.78), lean=a.pop("lean", 0.22), id=id, rasa=r, **a)


def kata_terakhir(m, T):
    malam_(m, T, OH + V(-2.5, 4.5, 3.2), 0.36, 0.0, petir_=((102.4, -120, -40),))
    rusak_semua(m)
    a = ease(103.0, 104.2, T)
    b = bicara(T) if 104.95 < T < 105.9 else 0.0
    v = lerp(np.array(J_SIAP), np.array([0.30, 1.72, 0.10, 0.05, 0.92, -0.38]), a)
    k = jend(m, T, OJ, TIMUR, v, True, lean=0.10, dongak=-0.30, buka=0.9 * b, senyum=0.7)
    asap_jenderal(m, T, k, 1.2, 12)
    berlutut(m, T, nod=-0.25 * ease(103.2, 103.8, T), bob=-0.80 + 0.02 * sin(5 * T), rasa=dict(mata=0.9, sedih=0.5, buka=0.12, senyum=-0.2))
    pedang(m, PEDANG_TANAH, ARAH_TANAH, up, 0.0)


def jam_berapa(m, T):
    pagi = ease(107.6, 109.9, T)
    malam_(m, T, OH + V(-3.0, 3.2, 1.4), 0.42, 0.5 * pagi)
    b = bicara(T) if 106.8 < T < 108.95 else 0.0
    berlutut(m, T, nod=-0.22, lean=0.12, bob=-0.80 + 0.02 * sin(5 * T), rasa=dict(mata=0.95 + 0.1 * pagi, buka=b, senyum=0.15 + 0.6 * ease(108.7, 109.2, T), alis=0.15 + 0.3 * pagi, lirik=(0.35 * ease(107.7, 108.3, T), 0.45)))
    pedang(m, PEDANG_TANAH, ARAH_TANAH, up, 0.0)


def matahari(m, y, r=58.0):
    c = V(-300, y, 2.0)
    bola(m, c, r, PIJAR, garis=0, v=3, n=37, b=23)
    return c


def sinar_pagi(m, T, y, kuat):
    c = V(-300, y, 2.0)
    for j in range(9):
        a = 2 * pi * j / 9 + 0.07 * T
        e = V(0, cos(a), sin(a))
        q = np.array([[c + 66 * e - V(-2, 0, 0) + 5 * np.cross(e, V(1, 0, 0)), c + 66 * e + V(2, 0, 0) - 5 * np.cross(e, V(1, 0, 0))], [c + (92 + 16 * (j % 2)) * e * 1.0 + 0.2 * np.cross(e, V(1, 0, 0)), c + (92 + 16 * (j % 2)) * e - 0.2 * np.cross(e, V(1, 0, 0))]])
        for z in (q, q[:, ::-1]):
            m.add(z, PIJAR, 3, np.broadcast_to(V(1, 0, 0), z.shape)) if kuat > 0.3 else None


def fajar(m, T):
    """Di belakang jenderal, matahari terbit lewat gerbang yang runtuh."""
    u = ease(110.6, 113.2, T)
    suasana(m, T, OH + V(-3, 5, 3), 0.12 + 0.12 * u)
    badai(m, 0.30 + 0.69 * u)
    rusak_semua(m)
    gunung_barat(m)
    matahari(m, lerp(-56, 38, u))
    sinar_pagi(m, T, lerp(-56, 38, u), u)
    t = ease(111.0, 111.7, T)
    k = jend(m, T, OJ, TIMUR, (0.30, lerp(1.72, 1.35, t), 0.10, 0.05, 0.92, -0.38), not t > 0.5, V(-0.75, 1.25, 0.10), noleh=2.4 * t, dongak=-0.10, lean=0.05, buka=0.5 * t)
    asap_jenderal(m, T, k, 1.0, 12)
    berlutut(m, T, nod=-0.10, rasa=dict(mata=1.0, senyum=0.5))
    pedang(m, PEDANG_TANAH, ARAH_TANAH, up, ease(112.3, 113.4, T) * 0.35)


def bangkit(m, T):
    """Cahaya pagi menjalar di sepanjang bilah."""
    u = ease(113.35, 114.35, T)
    g = ease(113.9, 114.2, T)
    n = ease(114.35, 114.9, T)
    suasana(m, T, PEDANG_TANAH + V(-1.2, 1.4, 0.6), 0.06 + 0.16 * u)
    badai(m, 0.99)
    rusak_semua(m)
    gunung_barat(m)
    matahari(m, 40)
    o = OH
    A = rot(BARAT)
    a = lerp(PEDANG_TANAH, o + A @ V(0.45, 1.95, 0.55), n)
    D = unit(lerp(ARAH_TANAH, unit(V(-0.35, 0.92, 0.1)), n))
    berlutut(m, T, tangan=[(-0.55, 0.80, 0.40), tuple(lerp(V(0.50, 1.0, 0.45), A.T @ (a - o), g))], bob=lerp(-0.80, -0.30, n), lean=lerp(0.30, 0.10, n), nod=lerp(0.10, -0.12, n), rasa=dict(marah=0.55, mata=1.0, senyum=0.25, alis=0.1))
    pedang(m, a, D, up if n < 0.5 else None, u)
    if u > 0.05:
        L = 2.0 * u
        kilau(m, a + D * (0.25 + L) + 0.15 * unit(m.eye - a), 0.40 * denyut(113.35, 115.4, T), m.eye, T)
        abu_api(m, T, a - V(0, 0.8, 0), 1.7, 70, 3, 1.1 * u, 4.5, 1.0)


LINTAS = 116.02
HA, HB = V(27.0, 0, 1.7), V(12.5, 0, 0.4)                                      # sebelum dan sesudah melesat
JB = V(20.4, 0, 1.2)


def lintas(m, T):
    """Satu gerakan, lalu hening."""
    t = T - LINTAS
    suasana(m, T, V(20, 4, 6), 0.06 + 0.60 * denyut(LINTAS - 0.04, LINTAS + 0.35, T))
    badai(m, 0.99)
    rusak_semua(m)
    gunung_barat(m)
    matahari(m, 42)
    v = kw(T, (115.4, 0.20, 1.80, 0.00, 0.0, 0.75, -0.70), (115.85, 0.20, 1.80, 0.00, 0.0, 0.75, -0.70), (LINTAS + 0.02, *J_TURUN), (118.8, *J_TURUN))
    k = jend(m, T, lerp(V(20.0, 0, 1.4), JB, ease(115.6, LINTAS, T)), TIMUR, v, True, lean=0.16, dongak=-0.05, buka=0.7 * (t < 0), kaki=[V(-0.30, 0, 0.35), V(0.30, 0, -0.20)])
    if t < 0:
        asap_jenderal(m, T, k)
    u = ease(LINTAS - 0.10, LINTAS + 0.08, T)
    o = lerp(HA, HB, u)
    h = kw(T, (115.4, 0.40, 1.95, 0.45, 0.2, 0.9, -0.2), (115.85, 0.16, 2.75, 0.02, 0.0, 0.80, -0.60), (LINTAS + 0.05, 0.14, 1.30, 0.95, 0.0, -0.10, 1.0), (118.8, 0.14, 1.25, 0.95, 0.0, -0.14, 0.99))
    pahlawan(m, T, o, BARAT, h, False, 1.0, feet=kuda_kuda(o, BARAT, 0.42, 0.75), bob=-0.55 if t < 0 else -0.62, lean=0.28, nod=0.05, dua=True, kiri=None, id="h35" + "b" * int(t > 0), rasa=dict(marah=0.5, mata=0.8 if t > 0 else 1.0, senyum=0.0))
    if -0.08 < t < 1.3:                                                        # garis tebasan sepanjang halaman
        w = (1 - max(0, t) / 1.3) ** 1.5
        th = np.deg2rad(lerp(8.0, 176.0, np.linspace(0, max(0.03, ease(-0.08, 0.05, t)), 31)))      # busur tegak dari atas ke bawah
        P = V(19.6, 0.9, 2.0) + np.stack((9.2 * np.cos(th), 7.4 * np.sin(th), 0 * th), 1)
        e = np.stack((np.cos(th), np.sin(th), 0 * th), 1)
        sabetan(m, P, 2.3 * e, 0.04 + 0.92 * ease(0.10, 1.3, t), 3)
        L = lerp(4.0, 150.0, ease(-0.02, 0.25, t))                             # tebasannya terus melaju ke barat di tanah
        q0 = V(HB[0] + 12, 0.06, 1.3)
        s_ = unit(np.cross(up, ARAH_2))
        q = np.array([[q0 - 0.10 * w * s_, q0 + 0.10 * w * s_], [q0 + L * ARAH_2 - (0.10 + 0.004 * L) * w * s_, q0 + L * ARAH_2 + (0.10 + 0.004 * L) * w * s_]])
        for z in (q, q[:, ::-1]):
            m.add(z, PIJAR, 3, np.broadcast_to(up, z.shape))
        percik(m, V(20.4, 2.6, 1.6), max(0, t), 90, 14, 90, 3, 0.9, 0.12, 5)
    daun_gugur(m, 115 + (T - 115) * (0.35 if t > 0 else 1), V(20, 0, 3), 9, 60, MERAHMUDA, 0.16, 7)
    for j in range(5):
        debu(m, lerp(HA, HB, j / 4), t, 1.6, 6, 0.8, 0.4)


@lru_cache(None)
def jenderal_cetak():
    v = np.array(J_TURUN, float)
    D = unit(v[3:])
    return cetak(lambda m: jenderal(m, 118.8, JB, TIMUR, 2.6, [V(*(v[:3] - 0.34 * D)), V(*v[:3])], [V(-0.30, 0, 0.35), V(0.30, 0, -0.20)], lean=0.16, dongak=-0.05, bilah=0.0))


BP, ZP, LP = 120.45, 121.05, 122.45


def satu(m, T):
    """Pedangnya. Zirahnya."""
    suasana(m, T, JB + V(5, 5, 3), 0.10 + 0.35 * denyut(BP, BP + 0.4, T) + 0.5 * denyut(ZP, ZP + 0.7, T))
    badai(m, 0.99)
    rusak_semua(m)
    gunung_barat(m)
    matahari(m, 42)
    A = rot(TIMUR)
    v = np.array(J_TURUN, float)
    D = A @ unit(v[3:])
    g = JB + 2.6 * (A @ v[:3])
    s = 2.6 * 0.78
    jatuh = max(0.0, T - ZP - 0.12)
    g = g - V(0, min(g[1] - 0.25, 4.9 * jatuh**2), 0)
    golok(m, g, D, A @ V(0, -1, -0.3), s, 0.42 if T > BP else 1.0)
    if T > BP:                                                                 # ujung golok terlepas
        t = T - BP
        q = g + D * s * 1.45 + V(0.4 * t, 0.3 * t - 4.9 * t * t, 0)
        q[1] = max(q[1], 0.15)
        golok_ujung(m, q, tilt(0) @ rot(0) @ (D if t < 0.02 else unit(D + V(0, -1.4 * min(t, 0.7), 1.2 * min(t, 0.7)))), s)
        benturan(m, g + D * s * 1.3, t, 5, 1.8)
    u = max(0.0, T - ZP)
    c = JB + V(0, 3.25, 0)                                                     # terbelah di dada: zirahnya kosong, isinya asap
    if u <= 0:
        tempelkan(m, *jenderal_cetak())
    else:
        w = 1.7 * max(0.0, u - 0.12)
        belah_dua(m, jenderal_cetak(), V(0, 0, 0), V(-1, 0, 0), 0.05 + 0.40 * w, 0.25 * w * (1 + w), 3, True, JB)        # lurus dari helm sampai kaki: zirahnya kosong, isinya asap
        r = np.random.default_rng(91).random((3, 16))
        x = np.clip(u * 0.9 - 0.3 * r[0], 0, 1.4)
        asap(m, c + np.stack((1.6 * (r[1] - 0.5) - 1.5 * x, 0.2 + 5.5 * x, 2.0 * (r[2] - 0.5)), 1), 0.5 + 1.3 * x, 0.10 + 0.62 * x, 1, 9)
        percik(m, c, u, 120, 13, 92, 3, 1.0, 0.13, 5)


def golok_ujung(m, c, D, s):
    e = unit(np.cross(D, V(0, 0, 1)) + 1e-6)
    z = np.cross(D, e)
    L = 1.55 * s
    q = np.array([c - 0.12 * s * e, c + 0.12 * s * e, c + 0.10 * s * e + 0.8 * L * D, c - 0.02 * s * e + L * D, c - 0.12 * s * e + 0.7 * L * D])
    segi(m, q, CAT, BESI, 0.02 * s)
    m.rod(c - 0.12 * s * e, c + 0.12 * s * e, 0.03 * s, PIJAR, 3, 6)


def badai_belah(m, T):
    """Langit terbelah dua."""
    w = 0.02 * ease(122.15, 122.4, T) + 0.35 * ease(LP, 124.0, T)
    suasana(m, T, HB + V(4, 5, 0), 0.10 + 0.25 * ease(122.4, 123.4, T), w)
    badai(m, 0.99)
    kastel(m, 1.0, 1.0, 1.0, 1.0)
    gunung_barat(m)
    matahari(m, 43)
    pahlawan(m, T, HB, BARAT, kw(T, (121.8, 0.14, 1.25, 0.95, 0.0, -0.14, 0.99), (122.3, 0.55, 2.0, 0.45, 0.5, 0.85, 0.0), (124, 0.50, 2.0, 0.45, 0.4, 0.92, 0.0)), False, 1.0, dua=False, kiri=(-0.55, 1.35, 0.10), nod=-0.45 * ease(122.2, 122.7, T), id="h36", rasa=dict(mata=1.3, senyum=0.3))
    abu_api(m, T, HB + V(-3, 0, 0), 9, 90, 3, 1.0, 11, 0.4)


def gunung_lagi(m, T):
    """Maaf... satu gunung lagi."""
    u = max(0.0, (T - 124.0) / 4.4)
    suasana(m, T, HB + V(3, 4, 2), 0.06, 0.60)
    badai(m, 0.99)
    kastel(m, 1.0, 1.0, 1.0, 1.0)
    gunung_barat(m, u + 0.001)
    matahari(m, 44)
    s_ = unit(np.cross(up, ARAH_2))
    for j in range(8):
        debu(m, M2 - 66 * ARAH_2 + (14 + 8 * j) * (-1 if j % 2 else 1) * s_, 0.2 + (0.35 * T + j / 8) % 1 * 0.7, 16, 5, 1.0, 0.5)
    o = HB + V(3.0, 0, 0)
    toleh = ease(124.05, 124.35, T)
    b = 0.0
    pahlawan(m, T, o, TIMUR - 0.35, (0.55, 1.45, 0.45, 0.35, -0.80, 0.35), False, 1 - ease(124.6, 125.6, T), dua=False, kiri=tuple(lerp(V(-0.55, 1.35, 0.15), V(-0.20, 2.95, -0.25), ease(124.5, 124.9, T))), turn=-0.55 * (1 - ease(125.4, 125.7, T)), nod=0.05, id="h37", rasa=dict(mata=1.35 - 0.4 * ease(125.5, 125.8, T), alis=0.9, senyum=-0.55, buka=0.10, sedih=0.4, lirik=(-0.8 * (1 - ease(125.4, 125.7, T)), 0)))


# ============================================================ 10. penutup
def kabur(m, T):
    suasana(m, T, V(-60, 4, 0), 0.05, 0.64)
    badai(m, 0.99)
    gunung_barat(m, 0.75)
    matahari(m, 45)
    p = baris(12, 16, 3.2, 3.2, 95)
    kerumunan(m, "oni", p + V(-44 - 11 * (T - 126.7), 0, 0), BARAT, T, 96, 3.2, takut=True)
    for j in range(9):
        debu(m, V(-44 - 11 * (T - 126.7), 0, 5 * (j - 4)), (1.6 * T + j / 9) % 1 * 0.8, 3, 4, 0.8, 0.4)


PS = LT + V(-1.9, 0, -2.6)


def tawaran(m, T):
    """Pintu pulang ke kantor, tetapi ia memilih tinggal."""
    suasana(m, T, LT + V(0, 3, 3), 0.05)
    gunung_terpotong(m)
    tutup = ease(130.35, 130.62, T)
    c = PS + V(0, 2.5, 0)
    R = rot(0.42) @ tilt(pi / 2)
    B = rot(0.42)
    k = 1 - tutup
    if k > 0.03:
        a = np.linspace(0, 2 * pi, 41)
        q = np.stack((np.zeros((41, 3)), np.stack((2.05 * k * np.sin(a), 2.05 * k * np.cos(a), 0 * a), 1)))
        m.add((q @ B.T + c)[::-1], CAT, LANGIT, np.broadcast_to(B @ V(0, 0, 1), q.shape))
        for i in range(41 - 1):
            m.rod(c + B @ q[1, i], c + B @ q[1, i + 1], 0.12, PIJAR, 3, 7)
        lingkaran_sihir(m, c + B @ V(0, 0, 0.03), 2.6 * k, T, 1.0, 3, R)
        for x, n in ((0.75, 15), (-0.15, 21)):                                 # tumpukan kertas menunggu di balik pintu
            for j in range(int(n * min(1, k * 1.2))):
                kotak(m, c + B @ V((x + 0.05 * sin(5 * j)) * k, (-1.45 + 0.13 * j) * k, 0.10), V(0.80, 0.105, 0.10) * k, CAT, KERTAS if j % 4 else KREM, B @ roll(0.04 * sin(3 * j)), 0.012)
        kotak(m, c + B @ V(-1.10 * k, -0.4 * k, 0.10), V(0.7, 0.55, 0.08) * k, CAT, ARANG, B, 0.02)
        for j in range(4):                                                     # kertas tertiup keluar
            t = (0.7 * T + j / 4) % 1
            segi(m, c + B @ V(1.2 * sin(3 * j) * t, 0.8 * sin(5 * t + j) - 1.2 * t, 0.3 + 2.6 * t) + 0.34 * np.array([[-1, -0.7, 0], [1, -0.7, 0], [1, 0.7, 0], [-1, 0.7, 0]]) @ (rot(6 * t + j) @ tilt(5 * t)).T, CAT, KERTAS, 0.010)
    tawar = 1 - ease(129.9, 130.3, T)
    tokoh(m, T, "pendeta", LT + V(-4.6, 0, -1.6), 0.55, [(-0.45, 1.4, 0.35), tuple(lerp(V(0.45, 1.4, 0.35), V(0.95, 2.05, 0.25), tawar))], id="pd3", rasa=dict(senyum=0.5, mata=1.1))
    o = LT + V(1.35, 0, 0.7)
    lihat = 1 - ease(130.6, 130.95, T)
    kepal = ease(130.05, 130.35, T) * (1 - ease(130.55, 130.8, T))             # menutup pintu dengan ujung sarung
    pahlawan(m, T, o, -0.25, lerp(np.array([0.50, 1.30, 0.45, 0.30, 0.85, 0.30]), np.array([-0.20, 1.90, 0.40, -0.75, 0.35, -0.60]), kepal), True, 0, dua=False, kiri=(-0.50, 1.35, 0.20), turn=-0.95 * lihat, id="h38", rasa=dict(mata=1.0 + 0.25 * lihat, senyum=-0.35 * lihat + 0.75 * (1 - lihat), alis=0.4 * lihat, lirik=(-0.5 * lihat, 0)))
    tokoh(m, T, "aiko", LT + V(3.4, 0, -0.3), -0.45, [(-0.12, 1.42, 0.45), (0.12, 1.50, 0.48)], id="ak38", rasa=dict(mata=0.95, senyum=0.1 + 0.6 * ease(130.6, 131, T), alis=0.2))
    daun_gugur(m, T, LT + V(0, 0, 0), 9, 50)


KS = LT + V(-1.5, 0, 1.4)
HK = LT + V(1.75, 0, 1.4)


def toples_(m, c, s=1.0, R=eye3):
    putar(m, c, s * np.array([0.02, 0.30, 0.34, 0.34, 0.27, 0.25, 0.02]), s * np.array([0, 0.0, 0.05, 0.52, 0.62, 0.66, 0.66]), CAT, MINT, R, 1.0, 0.022 * s, 27)
    for j in range(9):                                                         # acar plum merah menempel di kaca
        a = 2 * pi * j / 9
        bola(m, c + s * (R @ V(0.27 * sin(a), 0.15 + 0.15 * (j % 3), 0.27 * cos(a))), 0.095 * s, CAT, garis=0.0, v=MERAH, n=11, b=8)
    putar(m, c + s * (R @ V(0, 0.64, 0)), s * np.array([0.02, 0.31, 0.32, 0.31, 0.02]), s * np.array([0, 0.0, 0.08, 0.17, 0.18]), CAT, EMAS, R, 1.0, 0.022 * s, 27)


def kaisar(m, T):
    """Kaisar datang sendiri, wajahnya genting."""
    suasana(m, T, LT + V(0, 3, 4), 0.05)
    gunung_terpotong(m)
    s = kw(T, (131.2, 1.5), (133.3, 4.2), (139, 4.2))
    p0 = KS + V(-4.2, 0, 0)
    o = p0 + V(s, 0, 0)
    berat = ease(134.0, 134.4, T)
    tokoh(m, T, "kaisar", o, pi / 2, [(-0.30, 1.45 + 0.1 * berat, 0.55), (0.30, 1.45 + 0.1 * berat, 0.55)], feet=tapak(p0, (1, 0, 0), s, 0.70, pi / 2), nod=0.16 * berat, id="ks", rasa=dict(mata=0.95, sedih=0.6, alis=0.2, senyum=-0.35))
    kain = o + rot(pi / 2) @ V(0, 1.38 + 0.1 * berat, 0.72)
    putar(m, kain - V(0, 0.10, 0), [0.45, 0.44, 0.42, 0.41, 0.37, 0.12, 0.02], [-0.05, 0.10, 0.45, 0.74, 0.96, 1.03, 1.04], CAT, UNGU, garis=0.024, n=23)
    for j, z in enumerate((-1.9, -3.1)):
        w = p0 + V(s - 1.6 - 1.1 * j, 0, z)
        tokoh(m, T, "prajurit", w, pi / 2, [(-0.45, 1.4, 0.3), (0.45, 1.4, 0.3)], feet=tapak(p0 + V(-1.6 - 1.1 * j, 0, z), (1, 0, 0), s, 0.70, pi / 2), id=f"kp{j}", rasa=dict(mata=1.0, sedih=0.4))
        umbul(m, w + V(-0.5, 0, -0.5), T, KUNING, 5.0, 0.9, j)
    siap = ease(134.75, 135.15, T)
    pahlawan(m, T, HK, -pi / 2, lerp(np.array([0.42, 1.40, 0.50, 0.15, 0.90, 0.30]), np.array([0.05, 1.55, 0.72, -0.55, 0.55, 0.35]), siap), True, 0, "kantor" if False else "perang", True, id="h39", nod=0.10 * denyut(133.0, 134.0, T), rasa=dict(mata=1.05, marah=0.45 * siap, alis=0.3, senyum=-0.1))
    tokoh(m, T, "aiko", LT + V(3.9, 0, 0.1), -pi / 2 + 0.25, [(-0.45, 1.4, 0.3), (0.45, 1.4, 0.3)], id="ak39", rasa=dict(mata=1.1, marah=0.2))
    daun_gugur(m, T, LT + V(0, 0, 0), 9, 50)


def toples(m, T):
    suasana(m, T, LT + V(0, 3, 4), 0.05)
    gunung_terpotong(m)
    tarik = 0.5 + 0.5 * sin(16 * T)
    tarik_kain = ease(136.62, 137.02, T)
    usaha = ease(137.08, 137.22, T) * (1 - ease(137.60, 137.85, T))
    sodor = ease(137.75, 138.10, T)
    o = KS
    c = o + rot(pi / 2) @ lerp(V(0, 1.42 + 0.02 * tarik * usaha, 0.66), V(0, 1.52, 1.05), sodor)
    buka_kain = 1 - ease(137.02, 137.14, T)
    puncak_ = V(0, 1.40 + 1.02, 0.66)                                          # ujung atas kain
    kain_g = puncak_ + V(0.45 * tarik_kain**3, 1.08 * tarik_kain, 0.50 * tarik_kain**4)
    if T < 137.75:                                                             # kain ungu ditarik ke atas, lalu jatuh di belakangnya
        A = rot(pi / 2)
        lepas = max(0.0, T - 137.06)
        q = o + A @ (kain_g + V(5.5 * lepas, 1.2 * lepas - 9.0 * lepas**2, 0.8 * lepas))
        w = tarik_kain
        if q[1] > 0.3:
            putar(m, q - V(0, lerp(1.02, 0.86, w), 0), np.array([0.45, 0.44, 0.42, 0.41, 0.37, 0.12, 0.02]) * lerp(1.0, 0.55, ease(0.75, 1.0, w)), np.array([-0.05, 0.10, 0.45, 0.74, 0.96, 1.03, 1.04]) * lerp(1.0, 0.85, w), CAT, UNGU, tilt(0.5 * w * sin(9 * T)), garis=0.024, n=23)
    tokoh(m, T, "kaisar", o, pi / 2, [tuple(rot(pi / 2).T @ (c - o) + V(-0.32, 0.25, 0)), tuple(lerp(rot(pi / 2).T @ (c - o) + V(0.26, lerp(0.75, 0.25, sodor), 0), kain_g, buka_kain))], bank=0.04 * sin(32 * T) * usaha, nod=0.12 * usaha, id="ks2", rasa=dict(mata=0.45 + 0.6 * sodor, marah=0.6 * usaha, sedih=0.8 * sodor, senyum=-0.5, buka=0.12 * usaha))
    toples_(m, c, 1.05, roll(0.08 * sin(32 * T) * usaha))
    n = ease(138.35, 138.7, T)
    pahlawan(m, T, HK, -pi / 2, lerp(np.array([0.05, 1.55, 0.72, -0.55, 0.55, 0.35]), np.array([0.35, 2.55, 0.30, 0.15, 0.95, -0.25]), n), n < 0.3, n, dua=True, id="h40", turn=0.75 * denyut(136.9, 138.4, T), rasa=dict(mata=0.72, senyum=-0.45 + 0.7 * n, alis=0.05, marah=0.3 * n, lirik=(0.6 * denyut(136.9, 138.4, T), 0)))
    tokoh(m, T, "aiko", LT + V(3.9, 0, 0.1), -pi / 2 + 0.25, [(-0.45, 1.4, 0.3), (0.18, 2.75, 0.62)], id="ak40", nod=0.15, rasa=dict(mata=0.35, senyum=-0.3))
    daun_gugur(m, T, LT + V(0, 0, 0), 9, 50)


# ------------------------------------------------------------ kamera
SHOTS = [
    bidik("kait", [(0, (-19.9, 1.7, 2.6), (-28.6, 4.0, 0.62), 63, -3), (1.6, (-20.0, 1.8, 2.1), (-28.6, 4.0, 0.42), 62, 0), (2.5, (-21.0, 2.1, 1.1), (-28.2, 3.9, 0.1), 57, 0), (3.95, (-21.6, 2.2, 0.6), (-28.2, 3.3, 0.0), 53, 1)], "senja", (-28, 0, 0), 24, 0.24),
    bidik("kantor", di(KT, (3.9, (2.9, 3.4, 5.0), (0.1, 2.0, -0.7), 48, 1), (5.0, (1.9, 3.3, 4.6), (0.1, 2.0, -0.8), 47, 0), (5.85, (1.2, 3.8, 4.4), (0.1, 1.5, -0.9), 50, -2)), "taman", tuple(KT + V(0, 0, 30)), 12, 0.28),
    bidik("panggil", di(LT, (5.85, (1.6, 1.7, 9.8), (0, 5.2, 0), 55, 3), (6.7, (1.2, 1.9, 9.6), (-0.2, 2.7, 0), 53, 0), (8.1, (0.1, 2.2, 8.6), (-0.7, 2.1, 0), 51, -1)), "taman", tuple(LT), 20, 0.24),
    bidik("mohon", di(LT, (8.05, (0.5, 2.5, 6.6), (-1.35, 2.45, 0.6), 46, 1), (11.2, (0.1, 2.5, 5.6), (-1.45, 2.55, 0.6), 44, -1)), "taman", tuple(LT), 20, 0.28),
    bidik("jepret", di(LT, (11.15, (0.5, 2.5, 5.2), (0.12, 2.35, 0.5), 45, 0), (11.8, (0.4, 2.45, 4.7), (0.14, 2.35, 0.5), 44, 0), (12.5, (0.35, 2.4, 4.4), (0.15, 2.35, 0.5), 43, 0)), "taman", tuple(LT), 20, 0.28),
    bidik("beri", di(LT, (12.45, (-1.0, 2.7, 10.2), (-0.6, 2.2, 0.5), 49, 1), (13.3, (-0.7, 2.6, 9.7), (-0.6, 2.2, 0.5), 48, 0), (14.0, (-0.3, 2.5, 9.0), (-0.4, 2.2, 0.5), 47, -1)), "taman", tuple(LT), 20, 0.28),
    bidik("aturan", di(LT, (13.95, (-1.3, 1.7, 7.4), (0.1, 2.9, 0.4), 50, -2), (15.2, (-0.4, 1.6, 7.0), (0.1, 3.0, 0.4), 50, 0), (16.6, (0.7, 2.2, 6.6), (0.1, 2.3, 0.5), 47, 0), (18.25, (1.2, 2.4, 6.2), (0.15, 2.1, 0.5), 46, 1)), "taman", tuple(LT), 20, 0.26),
    bidik("semangka", busur(*[(t, SM, a, r, y, LT + V(x_, y_, z_), f, b) for t, a, r, y, x_, y_, z_, f, b in ((18.2, -146, 6.6, 1.2, 0.0, 2.15, 2.1, 48, 1), (19.8, -134, 6.4, 0.9, 0.0, 2.1, 2.2, 47, 0), (21.1, -122, 6.8, 0.7, 0.0, 2.1, 2.0, 47, 0), (22.0, -108, 7.6, 1.0, 0.2, 2.2, 1.4, 49, -1))]), "taman", tuple(LT), 20, 0.26),
    bidik("sampai_gunung", di(LT, (21.95, (-6.6, 2.8, 6.0), (0.2, 1.7, 1.2), 50, 0), (22.8, (-5.6, 3.2, 8.4), (0.4, 1.8, 0.2), 51, 0), (23.5, (-3.7, 4.6, 11.6), (1.6, 4.4, -16), 55, -1), (24.2, (-2.6, 5.4, 13.0), (3.2, 8.6, -40), 58, 0), (25.55, (-2.2, 5.8, 13.8), (3.4, 9.6, -40), 58, 1)), "taman", tuple(LT), 24, 0.26, ((22.8, 24.3),)),
    bidik("gunung_kami", di(LT, (25.5, (0.2, 2.3, 9.4), (0.35, 3.5, 0.0), 50, 0), (27.0, (0.1, 2.3, 8.9), (0.3, 3.4, 0.0), 49, 0), (28.55, (0.0, 2.4, 8.3), (0.2, 3.2, 0.0), 48, 0)), "taman", tuple(LT), 20, 0.30),
    bidik("latih_aiko", di(LT, (28.5, (-2.4, 1.9, 8.4), (0.2, 2.1, 0.6), 50, -2), (29.9, (0.6, 2.0, 8.6), (0.3, 2.1, 0.6), 50, 0), (31.4, (3.2, 2.2, 7.8), (0.4, 2.1, 0.6), 50, 2), (32.35, (4.0, 2.3, 7.2), (1.0, 1.8, 0.6), 50, 1)), "pagi", tuple(LT), 20, 0.24),
    bidik("latih_semua", di(LT, (32.3, (-2.2, 2.4, 8.8), (-2.6, 2.2, 1.6), 47, 0), (33.4, (0.0, 2.4, 8.8), (-0.3, 2.1, 1.6), 47, 0), (34.5, (2.2, 2.3, 8.6), (1.9, 2.0, 1.6), 47, 0)), "taman", tuple(LT), 20, 0.26),
    bidik("juru_masak", di(LT, (34.45, (0.6, 2.6, 7.4), (-0.35, 2.35, 1.8), 45, 1), (35.75, (0.3, 2.6, 6.7), (-0.3, 2.35, 1.8), 44, 0)), "taman", tuple(LT), 20, 0.28),
    bidik("genderang", [(35.7, (-19.5, 1.5, 3.4), (-5.5, 4.6, 0.0), 54, -3), (36.3, (-18.8, 1.7, 1.8), (-5.5, 4.8, 0.0), 54, 0), (36.9, (-18.0, 1.9, 0.2), (-5.5, 5.0, 0.0), 54, 2)], "senja", (-8, 0, 0), 22, 0.24),
    bidik("pasukan", [(36.85, (-5.6, 2.5, 0.7), (-40, 4.2, 0.7), 52, 0), (38.0, (-5.2, 5.6, 0.9), (-46, 2.6, 0.5), 55, 1), (39.45, (-4.6, 10.5, 1.2), (-52, 0.0, 0.0), 58, 2)], "senja", (-14, 0, 0), 26, 0.26),
    bidik("serbu", busur(*[(t, V(XH(t), 0, 0.8), a, r, y, V(XH(t) + dx, ya, 1.0), f, b) for t, a, r, y, dx, ya, f, b in ((39.4, -66, 7.2, 2.3, 1.0, 2.4, 54, -5), (40.2, -50, 7.8, 1.9, 0.6, 2.5, 56, -2), (41.0, -18, 10.0, 1.9, -0.3, 2.5, 58, 2), (42.05, 12, 13.4, 3.0, -3.0, 2.5, 60, 4))]), "senja", (-28, 0, 0), 34, 0.20, ((39.5, 42.0),)),
    bidik("perang_a", busur((42.0, C1, 28, 11.4, 2.4, C1 + V(-1.0, 2.6, 0), 56, 3), (42.6, C1, 48, 10.4, 2.0, C1 + V(-1.0, 2.6, 0), 56, 0), (43.3, C1, 80, 10.6, 2.0, C1 + V(0.3, 2.2, -0.8), 56, -3), (44.0, C1 + V(0.8, 0, 0.5), 112, 11.0, 1.7, C1 + V(1.2, 2.8, 0.6), 57, -2), (44.5, C1 + V(1.2, 0, 0.8), 130, 11.2, 1.7, C1 + V(1.8, 3.4, 1.0), 58, 2), (44.85, C1 + V(1.2, 0, 0.8), 138, 11.6, 2.0, C1 + V(1.8, 3.0, 1.0), 58, 3)), "senja", tuple(C1), 26, 0.16, ((42.0, 44.8),), ((42.4, 43.1), (44.3, 44.7))),
    bidik("perang_b", [(44.8, (-46.0, 6.6, 10.6), (-45.3, 5.6, 0), 55, 3), (45.4, (-50.4, 5.8, 10.8), (-50.6, 5.8, 0), 56, 0), (46.0, (-56.0, 4.0, 11.4), (-58.6, 6.0, 0), 57, -2), (46.5, (-58.4, 1.9, 11.8), (-64.0, 3.8, 0), 58, -4), (47.45, (-59.0, 2.8, 13.4), (-64.5, 3.2, 0), 59, -2)], "senja", (-55, 0, 0), 30, 0.18, ((44.9, 46.6),), ((46.4, 46.9),)),
    bidik("hemat", [(47.4, (-34.6, 2.6, 0.9), (-40.4, 2.95, 0.0), 47, 1), (49.8, (-35.0, 2.6, 0.2), (-40.4, 2.95, 0.0), 46, 0), (52.1, (-35.4, 2.6, -0.5), (-40.4, 2.95, 0.0), 45, -1)], "senja", (-40, 0, 0), 22, 0.28),
    bidik("tunjuk", di(V(-150, 0, 40), (52.05, (10.5, 9.4, 4.8), (-0.5, 11.2, 0), 50, 3), (53.0, (11.4, 8.6, 3.2), (-1.0, 11.8, -0.6), 53, 0), (53.95, (12.6, 7.6, 1.6), (-3.0, 13.6, -2.0), 57, -2)), "senja", (-146, 8, 40), 24, 0.24),
    bidik("raksasa", [(53.9, (-8.5, 1.5, 8.5), (-42, 10.0, -4.0), 60, -3), (55.4, (-8.0, 1.4, 10.0), (-40, 11.0, -6.0), 61, 0), (57.0, (-7.0, 1.4, 13.0), (-34, 12.6, -9.0), 63, 2), (57.75, (-6.6, 1.5, 15.0), (-32, 12.0, -10.0), 64, 4), (58.95, (-6.4, 1.9, 17.0), (-31, 10.4, -10.0), 64, 3)], "senja", (-22, 0, -4), 40, 0.24, ((57.2, 58.0),), ((57.7, 58.3),)),
    bidik("kaki", di(AK, (58.9, (9.0, 0.9, 4.6), (-0.4, 3.6, 0.0), 58, 4), (60.0, (8.2, 0.8, 3.4), (-0.4, 3.2, 0.0), 57, 1), (61.2, (7.2, 0.7, 2.4), (-0.4, 2.6, 0.0), 56, -2)), "senja", tuple(AK), 24, 0.26),
    bidik("cabut_", [(61.1, (-11.6, 2.2, 1.6), (-6.7, 2.2, -0.8), 44, 2), (61.6, (-11.2, 2.1, 0.9), (-6.7, 2.15, -0.8), 43, 0), (62.1, (-10.8, 2.0, 0.3), (-6.7, 2.1, -0.8), 42, -2)], "dusk", (-7, 0, 0), 18, 0.24),
    bidik("tebas", [(62.05, (-3.4, 1.5, 14.5), (-13.0, 7.2, 1.0), 63, -4), (62.7, (-3.4, 1.5, 14.0), (-14.0, 9.4, 1.4), 65, 0), (63.6, (-3.8, 1.8, 12.4), (-14.6, 9.2, 1.6), 66, 2), (65.15, (-4.2, 2.6, 11.0), (-14.6, 7.0, 1.4), 65, 0)], "senja", (-18, 0, 0), 40, 0.22, ((62.1, 62.8),), ((62.3, 62.8),)),
    bidik("abu", [(65.1, (-18.4, 2.2, 1.2), (-12.9, 2.7, -0.7), 47, 2), (66.2, (-18.0, 2.4, 0.2), (-12.9, 2.55, -0.8), 45, 0), (67.5, (-17.4, 2.5, -0.6), (-12.9, 2.5, -0.9), 44, 0)], "dusk", (-13, 0, 0), 18, 0.28),
    bidik("dari_asap", [(67.45, (-20.5, 1.4, 4.2), (-41, 4.6, 0), 52, -2), (69.0, (-20.8, 1.3, 3.0), (-37.5, 4.5, 0), 53, 0), (71.5, (-20.6, 1.3, 1.4), (-31.8, 4.4, 0), 55, 1)], "senja", (-34, 0, 0), 26, 0.28),
    bidik("senyum", [(71.45, (-24.6, 3.9, 2.6), (-30.6, 5.35, 0), 46, -2), (72.8, (-25.2, 4.0, 1.9), (-30.6, 5.4, 0), 44, 0), (74.4, (-25.9, 4.1, 1.3), (-30.6, 5.45, 0), 42, 1)], "senja", (-31, 0, 0), 22, 0.30),
    bidik("malam", di(ARENA, (74.35, (21, 13.5, 17), (0.5, 4.2, 0), 57, -4), (76.0, (18.5, 8.0, 15.5), (0, 3.4, 0), 55, 0), (77.6, (16.5, 3.8, 11.0), (0.6, 3.2, 0), 54, 0), (78.85, (14.6, 2.8, 7.2), (0.6, 3.1, 0), 53, 1)), "malam", tuple(ARENA), 30, 0.28),
    bidik("bertahan", di(ARENA, (78.8, (0.6, 2.5, 1.9), (5.3, 2.6, 0.0), 45, 1), (80.25, (0.9, 2.5, 0.6), (5.3, 2.6, 0.0), 43, -1)), "malam", tuple(ARENA), 22, 0.28),
    bidik("duel_a", busur((80.2, ARENA + V(2, 0, 0.8), 20, 12.8, 2.6, ARENA + V(1.6, 3.3, 0.6), 56, -3), (80.95, ARENA + V(2.6, 0, 1.0), 40, 11.6, 1.6, ARENA + V(2.4, 3.2, 1.0), 57, 0), (81.7, ARENA + V(2.6, 0, 1.0), 62, 11.6, 1.8, ARENA + V(2.6, 3.0, 1.2), 57, 3), (82.65, ARENA + V(4.2, 0, 1.0), 74, 13.0, 2.6, ARENA + V(4.4, 3.0, 1.0), 57, 2)), "malam", tuple(ARENA), 26, 0.18, ((80.2, 82.6),), ((80.8, 81.3),)),
    bidik("duel_b", busur((82.6, ARENA + V(3.6, 0, 0.6), -18, 12.2, 2.4, ARENA + V(3.6, 3.2, 0.6), 56, 3), (83.9, ARENA + V(2.4, 0, 0.4), 28, 11.2, 1.7, ARENA + V(2.2, 3.2, 0.4), 57, 0), (84.7, ARENA + V(1.2, 0, 0.3), 62, 11.4, 1.6, ARENA + V(1.0, 3.7, 0.3), 58, -3), (85.6, ARENA + V(0.4, 0, 0.2), 100, 10.2, 2.0, ARENA + V(0.6, 3.4, 0.2), 55, -2), (PATAH, ARENA + V(0.8, 0, 0.2), 122, 10.6, 1.8, ARENA + V(1.0, 3.2, 0.2), 57, 0), (87.0, ARENA + V(3.0, 0, 0.2), 140, 13.0, 2.4, ARENA + V(3.2, 2.8, 0.2), 58, 3)), "malam", tuple(ARENA), 26, 0.17, ((82.6, 87.0),), ((86.1, 86.5),)),
    bidik("di_atap", [(86.95, (15.5, 20.4, 9.5), (0, 21.9, 4.6), 56, 5), (87.7, (15.5, 20.2, 6.6), (0, 21.9, 3.0), 56, 1), (88.5, (14.6, 20.0, 2.6), (0, 22.0, 0.9), 56, -3), (89.1, (14.2, 20.4, -1.6), (0.5, 21.8, -1.2), 57, -4), (89.6, (15.6, 21.2, -4.8), (2.5, 21.6, -2.6), 58, -2)], "malam", (0, 18, 0), 30, 0.20, ((87.0, 89.5),), ((88.6, 89.0),)),
    bidik("di_pagoda", di(PAG, (89.55, (-6.0, 6.8, 24.0), (-5.4, 11.0, 6.0), 58, -5), (90.3, (-3.4, 8.6, 20.0), (-3.2, 13.0, 4.6), 58, -1), (91.0, (-0.6, 10.6, 17.6), (-1.6, 13.6, 4.4), 57, 2), (91.7, (2.6, 11.4, 17.0), (-0.2, 13.4, 4.4), 57, 4), (92.1, (4.2, 10.6, 18.0), (1.6, 12.4, 5.0), 58, 3)), "malam", tuple(PAG + V(0, 8, 4)), 28, 0.20, ((89.6, 92.0),), ((90.65, 91.0),)),
    bidik("tiga_tebasan", [(92.05, (41.0, 3.4, 19.0), (14.0, 6.6, 1.5), 58, -3), (93.5, (40.4, 3.6, 18.0), (10.0, 7.6, -1.5), 60, 0), (94.1, (41.0, 3.8, 17.6), (15.0, 8.4, -12.0), 61, 2), (94.75, (42.2, 3.8, 17.4), (28.0, 6.4, -15.0), 60, 2), (95.25, (42.6, 3.8, 17.2), (30.0, 5.6, -15.0), 60, 0)], "malam", tuple(CJ), 40, 0.20, ((93.4, 94.9),)),
    bidik("duel_c", busur((95.2, C3 + V(1.6, 0, 0), 28, 11.0, 2.5, C3 + V(0.9, 3.0, 0), 55, -3), (96.2, C3 + V(1.8, 0, 0), 52, 10.0, 1.8, C3 + V(1.2, 2.9, 0), 55, 0), (97.2, C3 + V(2.4, 0, 0), 74, 9.4, 1.6, C3 + V(1.8, 3.0, 0), 55, 2), (98.0, C3 + V(2.8, 0, 0), 84, 9.2, 1.8, C3 + V(2.4, 2.9, 0), 55, 1)), "malam", tuple(C3), 24, 0.18, ((95.2, 97.9),)),
    bidik("duel_d", di(C3, (97.95, (7.4, 2.0, 11.8), (3.6, 2.9, 0), 56, -3), (98.8, (10.4, 1.9, 13.4), (6.2, 2.6, 0.4), 58, 0), (99.8, (12.0, 1.7, 12.8), (6.6, 2.6, 0.6), 57, 1), (100.7, (11.0, 1.9, 12.6), (5.6, 3.1, 0.3), 58, -2), (101.95, (13.6, 1.8, 12.8), (10.6, 2.4, 0.8), 58, 2)), "malam", tuple(C3 + V(5, 0, 0)), 26, 0.20, ((98.2, 98.9), (100.5, 101.6)), ((100.65, 101.1),)),
    bidik("kata_terakhir", [(101.95, (34.0, 1.6, 5.6), (23.2, 3.7, 0.9), 55, 3), (103.8, (33.6, 1.5, 4.2), (22.8, 3.9, 1.2), 55, 0), (106.4, (32.2, 1.5, 2.4), (22.2, 4.2, 1.7), 54, -2)], "malam", tuple(OH), 24, 0.30),
    bidik("jam_berapa", di(OH, (106.35, (-4.6, 2.1, 1.9), (0.0, 1.95, 0.0), 45, 0), (108.0, (-4.0, 2.05, 1.4), (0.0, 1.95, 0.0), 43, 0), (109.9, (-3.4, 2.0, 0.9), (0.0, 1.95, 0.0), 41, 0)), "malam", tuple(OH), 18, 0.30),
    bidik("fajar", [(109.85, (33.6, 2.6, 4.4), (20.0, 4.5, 1.6), 52, 0), (111.4, (34.6, 2.8, 3.8), (19.0, 4.9, 1.6), 54, 0), (113.4, (36.0, 3.1, 3.0), (17.0, 5.4, 1.7), 56, 0)], "senja", tuple(OH), 30, 0.30),
    bidik("bangkit", [(113.3, (24.0, 1.2, 6.8), (26.4, 0.7, 2.8), 44, -3), (114.1, (24.0, 1.4, 6.4), (26.7, 0.9, 2.7), 44, 0), (114.8, (23.6, 2.2, 5.8), (27.6, 2.2, 2.0), 46, 1), (115.45, (23.4, 2.4, 5.2), (27.8, 2.6, 2.0), 46, 1)], "fajar_", tuple(OH), 18, 0.24),
    bidik("lintas", [(115.4, (19.4, 1.7, 19.0), (20.2, 3.4, 1.4), 52, -2), (116.0, (18.6, 1.8, 19.4), (18.6, 3.4, 1.4), 55, 0), (117.4, (17.0, 2.0, 19.8), (16.6, 3.3, 1.2), 58, 0), (118.8, (16.6, 2.1, 19.4), (16.4, 3.3, 1.2), 57, 0)], "fajar_", (18, 0, 1), 28, 0.24),
    bidik("satu", [(118.75, (31.0, 2.7, 12.4), (24.0, 2.7, 0.7), 55, 2), (120.4, (30.4, 2.2, 11.0), (24.5, 2.0, 0.7), 55, 0), (121.0, (30.4, 2.4, 9.0), (22.4, 2.9, 1.0), 55, 0), (121.9, (31.0, 2.6, 6.4), (20.8, 3.1, 1.2), 57, -1)], "fajar_", tuple(JB), 22, 0.20),
    bidik("badai_belah", [(121.85, (19.6, 1.3, 1.8), (6.0, 6.0, 1.5), 60, 0), (122.8, (19.8, 1.1, 1.4), (6.0, 9.4, 1.2), 64, 0), (124.0, (20.4, 1.1, 1.0), (6.0, 11.0, 1.1), 66, 0)], "fajar_", tuple(HB), 22, 0.26),
    bidik("gunung_lagi", [(123.95, (21.6, 2.3, 0.6), (13.0, 4.0, 1.4), 47, 0), (125.4, (21.2, 2.4, 0.4), (13.0, 3.9, 1.2), 46, 0), (126.8, (20.6, 2.5, 0.2), (13.0, 3.7, 1.0), 45, 0)], "fajar_", tuple(HB), 20, 0.30),
    bidik("kabur", [(126.75, (-34, 3.6, 7), (-70, 5.4, 4), 54, 2), (127.25, (-35, 4.4, 5), (-74, 5.4, 4.5), 55, 0), (127.8, (-36, 5.4, 3), (-78, 5.4, 5), 56, -1)], "fajar_", (-50, 0, 0), 30, 0.24),
    bidik("tawaran", di(LT, (127.75, (0.4, 2.9, 12.8), (-1.2, 2.5, -0.6), 51, 1), (129.6, (0.7, 2.7, 12.0), (-1.0, 2.5, -0.4), 50, 0), (131.3, (1.6, 2.5, 7.6), (1.2, 2.4, 0.3), 46, -1)), "taman", tuple(LT), 20, 0.28),
    bidik("kaisar", di(LT, (131.25, (-3.0, 2.3, 11.6), (-1.6, 2.5, 1.0), 50, -1), (133.4, (-0.4, 2.4, 11.4), (0.1, 2.35, 1.2), 49, 0), (136.4, (0.4, 2.5, 10.2), (0.15, 2.3, 1.3), 47, 1)), "taman", tuple(LT), 20, 0.28),
    bidik("toples", di(LT, (136.35, (0.1, 2.5, 7.4), (-0.85, 2.15, 1.3), 45, 0), (137.35, (0.2, 2.5, 7.2), (-0.75, 2.2, 1.3), 45, 0), (138.1, (0.35, 2.55, 9.4), (0.05, 2.45, 1.3), 47, 0), (139.4, (0.5, 2.6, 10.8), (0.2, 2.8, 1.3), 48, 0)), "taman", tuple(LT), 20, 0.30),
]
ISI = {s.name: globals()[s.name] for s in SHOTS}


def animate(m, t):
    ISI[m.shot](m, t)


CUES = [                                                                       # isyarat bawaan mesin; ski, wind, rumble tidak dipakai (terdengar seperti desis)
    (0.05, "thump"), (2.60, "chime"), (3.95, "click"), (4.60, "thump"), (5.0, "thump"), (5.40, "chime"), (6.78, "thump"), (6.9, "click"), (9.0, "step"),
    (11.72, "click"), (12.04, "click"), (13.40, "chime"), (14.95, "chime"), (17.32, "thump"), (18.7, "step"), (19.0, "step"),
    (20.95, "pass"), (21.30, "thump"), (22.92, "thump"), (23.35, "pass"), (24.12, "crack"), (26.0, "click"),
    *[(p, k) for p in (28.95, 29.40, 29.90, 30.45, 30.95, 31.55, 32.80, 33.45, 34.12) for k in ("click",)], (31.95, "thump"), (35.10, "thump"), (35.10, "chime"),
    *[(t, "thump") for t in (35.78, 36.10, 36.42, 36.74, 39.42)], *[(round(39.5 + 0.21 * j, 2), "step") for j in range(12)],
    (42.5, "thump"), (42.95, "crack"), (43.3, "pass"), (43.73, "thump"), (44.52, "thump"), *[(round(44.95 + 0.21 * j, 2), "step") for j in range(6)], (46.1, "pass"), (46.55, "thump"), (46.55, "crack"),
    (50.45, "chime"), (51.85, "click"), (53.1, "thump"), (55.0, "thump"), (56.1, "thump"), (57.0, "thump"), (57.75, "crack"), (59.0, "pass"),
    (61.6, "chime"), (62.35, "crack"), (62.35, "thump"), (64.35, "thump"), (64.35, "crack"), (66.4, "click"), (68.45, "step"), (69.35, "step"),
    (69.75, "crack"), (70.25, "crack"), (70.75, "crack"), (72.0, "thump"), (74.35, "thump"), (79.6, "click"),
    *[(t, "crack") for t in (80.95, 82.2, 83.88, 85.15, 86.18, 88.68, 91.68, 97.3, 98.35, 100.72)], *[(t, "thump") for t in (82.2, 86.18, 88.68, 91.68, 98.85, 101.62)],
    (86.9, "pass"), (89.5, "pass"), (93.6, "crack"), (94.15, "crack"), (94.85, "thump"), (99.4, "step"), (99.7, "step"),
    (103.7, "chime"), (108.95, "click"), (111.05, "chime"), (112.6, "step"), (113.0, "step"), (114.35, "chime"),
    (115.75, "pass"), (116.02, "crack"), (116.02, "thump"), (120.45, "crack"), (121.05, "crack"), (121.1, "thump"), (122.45, "thump"), (122.45, "crack"),
    (124.6, "click"), (125.3, "thump"), *[(round(126.8 + 0.16 * j, 2), "step") for j in range(6)], (127.85, "chime"), (130.6, "click"), (130.62, "thump"),
    *[(round(131.4 + 0.42 * j, 2), "step") for j in range(5)], (134.1, "thump"), (135.0, "click"), (136.70, "pass"), (137.15, "click"), (137.35, "click"), (137.55, "click"), (137.80, "thump"), (138.4, "pass"), (138.7, "chime")]
scene = Scene(length=139.3, fps=30, music=0.0, audio_start=0, shots=SHOTS, world=dunia, animate=animate, cast=tuple(K_.SPEC.values()),
              shader=Path(__file__).with_name("negeri.glsl").read_text(encoding="utf-8"), cues=sorted(CUES))
