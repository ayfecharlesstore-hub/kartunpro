"""Alat bentuk dan efek sihir dari The Demon Parade yang dipakai lagi: cetakan, api, asap, percik, rune, rumah. Mesin repo tidak diubah."""

from functools import lru_cache
from math import cos, pi, sin

import numpy as np
from engine.core import Mesh, V, align, ease, eye3, lathe, lerp, normals, roll, rot, roundmesh, tilt, triangles, unit, up
from tokoh import *  # noqa: F403
from tokoh import S, bola, putar, tabung

API, PIJAR, ASAP, RUNE, GELOMBANG, SABETAN, LAVA, MATA, LANGIT_, PETIR, ZIRAH, RETAK, LAMPION = 161, 162, 163, 164, 165, 166, 167, 168, 169, 170, 171, 172, 173
PAPAN_, TENDA, ATAP_, KACA, BULAN = 153, 154, 155, 142, 105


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

    def antara(self, lanjut, w, N):
        """Titik di antara pose ini dan pose berikutnya; w = 0..1 untuk tiap salinan. Gerak kerumunan jadi menyambung, tidak melompat antarpose."""
        a = np.repeat(self.v[None], N, 0)
        if lanjut is not None and lanjut.v.shape == self.v.shape:
            w = np.broadcast_to(np.asarray(w, "f4"), N)[:, None, None]
            a[:, :, :6] = self.v[None, :, :6] * (1 - w) + lanjut.v[None, :, :6] * w
        return a

    def taruh(self, m, p, yaw, s=1.0, lanjut=None, w=0.0):
        p, yaw, s = np.atleast_2d(p), np.atleast_1d(np.asarray(yaw, float)), np.asarray(s, float)
        N, K = len(p), len(self.v)
        yaw, s = np.broadcast_to(yaw, N), np.broadcast_to(s, N)
        c, si = np.cos(yaw), np.sin(yaw)
        a = self.antara(lanjut, w, N)
        b = a[:, :, :6].copy()
        for j, f, g in ((0, s, p), (3, np.ones(N), np.zeros((N, 3)))):
            x, y, z = b[:, :, j], b[:, :, j + 1], b[:, :, j + 2]
            a[:, :, j] = f[:, None] * (c[:, None] * x + si[:, None] * z) + g[:, :1]
            a[:, :, j + 1] = f[:, None] * y + g[:, 1:2]
            a[:, :, j + 2] = f[:, None] * (-si[:, None] * x + c[:, None] * z) + g[:, 2:3]
        m.v.append(a.reshape(-1, 11))
        m.i.append((np.arange(N, dtype="i4")[:, None] * K + self.i + m.count).ravel())
        m.count += N * K


def tempel(m, sub, o, R=eye3, s=1.0):
    """Salin bentuk yang digambar di koordinat sendiri ke dunia."""
    for v, i in zip(sub.v, sub.i):
        q = np.array(v, "f4")
        q[:, :3] = q[:, :3] @ (s * R.T) + o
        q[:, 3:6] = q[:, 3:6] @ R.T
        m.v.append(q)
        m.i.append(i + m.count)
    m.count += sub.count


# ------------------------------------------------------------ topeng iblis: 0 oni merah, 1 biru bermata besar, 2 tengkorak, 3 hijau berhidung, 4 ungu bertanduk tiga
WARNA_TOPENG = (MERAH_IBLIS, 5, TULANG, ZAMRUD, MAGENTA)
WARNA_JUBAH = (JUBAH_UNGU, JUBAH_MERAH, JUBAH_BIRU, JUBAH_ABU, JUBAH_UNGU)


def tanduk(m, a, arah, lekuk, L, r, v, n=6, sisi=8, garis=0.0):
    p = [a + L * (t * arah + t * t * lekuk) for t in np.linspace(0, 1, n)]
    for j, (x, y) in enumerate(zip(p, p[1:])):
        r0, r1 = r * (1 - j / (n - 1)) + 0.006, r * (1 - (j + 1) / (n - 1)) + 0.006
        q = lathe([r0, r1], [0, np.linalg.norm(y - x)], sisi) @ align(y - x).T + x
        m.add(q, CAT, v if j < n - 3 else KERTAS if v != KERTAS else EMAS)
        if garis:
            m.add(lathe([r0 + garis, r1 + garis], [0, np.linalg.norm(y - x)], sisi) @ align(y - x).T + x, 3)
    return p[-1]


KULIT = (KHEKI, JINGGA, BULU_COKELAT, KREM, COKELAT)
SEPATU = (GENTENG, 1, MERAH, KUNING, HIJAU)


# ------------------------------------------------------------ Raja Iblis, tinggi dasar 2,3 (dikali s)
def api_pedang(m, T, k, kuat=1.0, warna=0):
    if k["bilah"] is None:
        return
    t, D, W = k["bilah"]
    u = np.linspace(0.16, 0.98, 15)
    p = t + W * u[:, None] * D
    nyala(m, p - 0.02 * k["s"] * up, kuat * k["s"] * (0.24 - 0.10 * u) * (0.9 + 0.2 * np.sin(9 * T + 5 * u)), T, 12, (0.0, 0.05, -0.1), 0.75, warna)


def sapu_(m, a, b, s=1.0):
    """Sapu lidi; ujung sapu di b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    D = unit(b - a)
    A = align(D)
    m.rod(a, b, 0.034 * s, 44, 0.8, 9)
    m.rod(a, b, 0.056 * s, 3, 0, 9)
    putar(m, b, s * np.array([0.02, 0.07, 0.10, 0.17, 0.25, 0.24, 0.02]), s * np.array([-0.02, 0.0, 0.10, 0.24, 0.62, 0.66, 0.60]), CAT, KUNING, A, 0.62, 0.024 * s, 21)
    putar(m, b, s * np.array([0.085, 0.115, 0.125]), s * np.array([0.05, 0.08, 0.14]), CAT, MERAH, A, 0.68, 0, 17)
    for j in range(7):
        x = (j - 3) / 3
        m.rod(b + A @ (s * V(0.07 * x, 0.20, 0.085)), b + A @ (s * V(0.20 * x, 0.62, 0.135)), 0.010 * s, CAT, COKELAT, 5)


# ------------------------------------------------------------ kuda dan ksatria emas, menghadap +z
def kuda(m, o, yaw=0.0, s=1.0, fase=0.0, lari=0.0, halus=True, badan=KERTAS, R=None, dongak=0.0):
    R = rot(yaw) if R is None else R
    P = lambda x, y, z: o + s * (R @ V(x, y, z))
    n, b, g = (23, 13, 0.030 * s) if halus else (9, 7, 0.042 * s)
    naik = 0.10 * lari * sin(2 * pi * fase)
    bola(m, P(0, 1.42 + naik, 0), s * V(0.42, 0.46, 0.92), CAT, R, g, badan, n, b)
    bola(m, P(0, 1.38 + naik, 0.0), s * V(0.47, 0.44, 0.86), ZIRAH, R, 0, 0, n, b)                       # kain zirah emas
    if halus:
        bola(m, P(0, 1.46 + naik, 0.62), s * V(0.38, 0.44, 0.36), CAT, R, g, badan, n, b)
        bola(m, P(0, 1.46 + naik, -0.60), s * V(0.41, 0.44, 0.40), CAT, R, g, badan, n, b)
    for j, (x, z, f) in enumerate(((-1, 0.62, 0.0), (1, 0.62, 0.14), (-1, -0.62, 0.52), (1, -0.62, 0.66))):
        a = 2 * pi * (fase + f)
        kaki = V(0.22 * x, 0.08 + 0.42 * lari * max(0.0, sin(a)), z + 0.62 * lari * cos(a))
        atas = V(0.24 * x, 1.20 + naik, z)
        lutut = (kaki + atas) / 2 + V(0, 0, (0.20 if z > 0 else -0.12) * (0.4 + lari * max(0.0, sin(a))))
        for p, q, r0, r1 in ((atas, lutut, 0.17, 0.10), (lutut, kaki, 0.095, 0.075)):
            if halus:
                putar(m, P(*p), s * np.array([0.02, r0, r1, 0.02]), s * np.array([0, 0.02, np.linalg.norm(q - p), np.linalg.norm(q - p) + 0.02]), CAT, badan, align(R @ (q - p)), garis=g, n=13)
            else:
                m.rod(P(*p), P(*q), s * (r0 + r1) / 2, CAT, badan, 5)
        bola(m, P(*kaki), s * V(0.105, 0.09, 0.12), CAT, R, 0, ARANG, 9 if halus else 6, 6 if halus else 4)
    leher0, kepala = V(0, 1.62 + naik, 0.72), V(0, 2.38 + naik + 0.1 * dongak, 1.22 - 0.1 * dongak)
    d = kepala - leher0
    if halus:
        tabung(m, P(*leher0), 0.08 * s * (R @ V(0, 0.4, -1)), P(*kepala), 0, 1, 0.30 * s, 0.19 * s, CAT, badan, g)
    else:
        m.rod(P(*leher0), P(*kepala), 0.23 * s, CAT, badan, 7)
    H = R @ tilt(0.62 - 0.4 * dongak)
    q = lambda x, y, z: P(*kepala) + s * (H @ V(x, y, z))
    bola(m, q(0, 0, 0.06), s * V(0.20, 0.22, 0.26), CAT, H, g, badan, n, b)
    bola(m, q(0, -0.06, 0.36), s * V(0.145, 0.150, 0.26), CAT, H, g, badan, n, b)
    bola(m, q(0, 0.07, 0.24), s * V(0.165, 0.145, 0.34), ZIRAH, H, g if halus else 0, 0, n, b)            # pelindung muka
    for x in (-1, 1):
        if halus:
            bola(m, q(0.165 * x, 0.045, 0.16), s * V(0.045, 0.075, 0.075), PUTIH, H, 0.012 * s, 0, 13, 9)
            bola(m, q(0.200 * x, 0.040, 0.185), s * V(0.018, 0.045, 0.045), HITAM, H, 0, 0, 9, 7)
            bola(m, q(0.075 * x, -0.06, 0.60), s * V(0.022, 0.030, 0.018), HITAM, H, 0, 0, 7, 5)
        tanduk(m, q(0.11 * x, 0.17, -0.04), H @ V(0.25 * x, 1, -0.1), V(0, 0, 0), 0.22 * s, 0.07 * s, badan, 4, 7)
    for j in range(7 if halus else 4):                                         # surai
        u = j / (6 if halus else 3)
        p = lerp(leher0, kepala + V(0, 0.16, -0.05), u) + V(0, 0.10, -0.20 - 0.10 * lari * sin(6 * u + 2 * pi * fase))
        bola(m, P(*p), s * V(0.075, 0.17, 0.17), CAT, R, g if halus else 0, MERAH, 11 if halus else 6, 7 if halus else 5)
    a, c = V(0, 1.62 + naik, -0.92), V(0, 1.30 + naik + 0.25 * lari, -1.55 - 0.2 * lari)
    tabung(m, P(*a), 0.12 * s * up, P(*c), 0, 1, 0.09 * s, 0.13 * s, CAT, MERAH, g if halus else 0)
    return P, R


def taruh_bebas(m, cetak, p, R, s=1.0):
    """Taruh satu cetakan dengan putaran bebas."""
    v = np.array(cetak.v, "f4")
    v[:, :3] = v[:, :3] @ (s * R.T) + p
    v[:, 3:6] = v[:, 3:6] @ R.T
    m.v.append(v)
    m.i.append(cetak.i + m.count)
    m.count += len(v)


# ------------------------------------------------------------ kota malam
DINDING = (KERTAS, KREM, LANGIT, MERAHMUDA, GADING, SAGE, LAVENDER, JINGGA)
ATAPNYA = (JUBAH_UNGU, SIRAP, BATA, JUBAH_BIRU, JUBAH_MERAH)


def rumah_kota(m, o, yaw=0.0, w=7.0, d=8.0, h=6.6, dinding=0, atap=0, benih=0, wuwungan=False, t=None):
    """Rumah kayu tinggi beratap curam; depan (+z) berupa segitiga atap. wuwungan = papan datar di puncak untuk dilari."""
    A = rot(yaw)
    P = lambda x, y, z: o + A @ V(x, y, z)
    r = np.random.default_rng(benih).random(24)
    c = DINDING[dinding % 8]
    kotak(m, P(0, 1.35, 0), (w, 2.7, d), PAPAN_, ABU, A, 0.05)
    kotak(m, P(0, (h + 2.7) / 2, 0), (w + 0.5, h - 2.7, d + 0.5), PAPAN_, c, A, 0.05)
    kotak(m, P(0, 2.72, 0), (w + 0.7, 0.26, d + 0.7), CAT, COKELAT, A, 0.03)
    t = 0.95 * w / 2 * 1.15 if t is None else t
    W = w + 0.5
    for z, k in ((d / 2 + 0.25, 1), (-d / 2 - 0.25, -1)):
        q = np.array([[[-W / 2, h, z], [W / 2, h, z]], [[0, h + t, z]] * 2])
        q = q if k > 0 else q[:, ::-1]
        m.add(q @ A.T + o, PAPAN_, c, np.broadcast_to(A @ V(0, 0, k), q.shape))
        for x in (-W / 2 + 0.12, -W / 6, W / 6, W / 2 - 0.12):                  # rangka kayu
            m.box(P(x, (h + 2.8) / 2, z + 0.03 * k), (0.22, h - 2.8, 0.10), CAT, COKELAT, A)
        for y in (2.95, (h + 2.8) / 2 + 0.95, h):
            m.box(P(0, y, z + 0.04 * k), (W, 0.22, 0.10), CAT, COKELAT, A)
        for x in (-1, 1):
            m.box(P(x * W / 3, (h + 2.8) / 2 - 0.55, z + 0.03 * k), (0.18, 1.9, 0.08), CAT, COKELAT, A @ roll(x * 0.75))
        m.box(P(0, h + t * 0.42, z + 0.03 * k), (0.20, t * 0.84, 0.08), CAT, COKELAT, A)
        for x, y, u, l in ((0, (h + 2.8) / 2 + 0.05, 1.25, 1.45), (-W * 0.335, (h + 2.8) / 2 + 0.35, 0.0, 0), (0, h + t * 0.30, 0.95, 1.05), (-W * 0.29, 1.55, 1.25, 1.25), (W * 0.29, 1.55, 1.25, 1.25)):
            if u:
                hidup = r[int(7 * abs(x) + 5 * y) % 24] < 0.80
                zz = z + 0.08 * k if y > 2.8 else z + (0.08 - 0.25) * k
                kotak(m, P(x, y, zz), (u + 0.22, l + 0.22, 0.12), CAT, COKELAT, A, 0.02)
                m.box(P(x, y, zz + 0.05 * k), (u, l, 0.10), KACA, 1 if hidup else 0, A)
                m.box(P(x, y, zz + 0.09 * k), (0.08, l, 0.10), CAT, COKELAT, A)
                m.box(P(x, y, zz + 0.09 * k), (u, 0.08, 0.10), CAT, COKELAT, A)
        kotak(m, P(0, 1.15, z - 0.17 * k), (1.35, 2.3, 0.14), CAT, (MERAH, TOSCA, KUNING, 1, GENTENG)[benih % 5], A, 0.03)
    for x in (-1, 1):                                                           # jendela samping
        for zz in (-d * 0.27, d * 0.27):
            y = (h + 2.8) / 2 + 0.1
            hidup = r[int(9 + 3 * x + zz) % 24] < 0.75
            kotak(m, P(x * (W / 2 + 0.03), y, zz), (0.12, 1.5, 1.3), CAT, COKELAT, A, 0.02)
            m.box(P(x * (W / 2 + 0.08), y, zz), (0.10, 1.28, 1.08), KACA, 1 if hidup else 0, A)
            m.box(P(x * (W / 2 + 0.12), y, zz), (0.10, 1.28, 0.08), CAT, COKELAT, A)
        for zz in (-d / 2, 0, d / 2):
            m.box(P(x * (W / 2 + 0.03), (h + 2.8) / 2, zz), (0.10, h - 2.8, 0.22), CAT, COKELAT, A)
        L = np.hypot(W / 2 + 0.75, t * (W / 2 + 0.75) / (W / 2))
        kotak(m, P(x * (W / 4 + 0.16), h + t / 2 - 0.10, 0), (L, 0.26, d + 1.5), ATAP_, ATAPNYA[atap % 5], A @ roll(-x * np.arctan2(t, W / 2)), 0.05)
    kotak(m, P(0, h + t + 0.06, 0), (0.95 if wuwungan else 0.34, 0.24, d + 1.6), CAT, COKELAT, A, 0.04)
    return h + t + 0.18


def cerobong(m, p, h=2.2, w=0.95):
    kotak(m, p + up * h / 2, (w, h, w), 38, 0, garis=0.05)
    kotak(m, p + up * (h + 0.08), (w + 0.25, 0.22, w + 0.25), CAT, ABU, garis=0.04)


def tiang_lampion(m, p, sisi=1, warna=0):
    m.rod(p, p + up * 4.3, 0.075, CAT, BESI, 8)
    m.rod(p + up * 4.2, p + V(-0.75 * sisi, 4.2, 0), 0.05, CAT, BESI, 7)
    lampion(m, p + V(-0.70 * sisi, 3.62, 0), 0.34)


def lampion(m, c, r=0.3, v=0, halus=True):
    bola(m, c, r * V(1, 1.15, 1), LAMPION, garis=0.03, v=v, n=15 if halus else 8, b=9 if halus else 6)
    for y in (-1.12, 1.12):
        putar(m, c + up * (r * y - 0.05), [0.02, 0.45 * r, 0.45 * r, 0.02], [0, 0, 0.10, 0.10], CAT, BESI, garis=0, n=11 if halus else 6)


def menara(m, o, r=3.0, h=22.0, warna=JUBAH_ABU, atap=JUBAH_UNGU):
    putar(m, o, [r * 1.08, r, r, r * 1.22, r * 1.22, r * 0.9], [-1, 1, h, h + 0.8, h + 2.4, h + 2.4], PAPAN_, warna, garis=0.08, n=17)
    putar(m, o, [r * 1.45, r * 0.7, 0.04], [h + 2.3, h + 5.5, h + 11.0], ATAP_, atap, garis=0.08, n=17)
    for j in range(6):
        a = j * pi / 3 + 0.3
        for y in np.arange(5.0, h, 5.5):
            m.box(o + V(r * sin(a), y, r * cos(a)), (0.9, 1.9, 0.35), KACA, 1, rot(a))


# ------------------------------------------------------------ api, asap, dan sihir
_h = np.array([0, 0.10, 0.34, 0.74, 1.18, 1.62, 2.05])
_r = np.array([0.30, 0.50, 0.60, 0.50, 0.33, 0.17, 0.01])
_a = np.linspace(0, 2 * pi, 9)


def nyala(m, p, s, T, benih=0, condong=(0.0, 0.0, 0.0), gemuk=1.0, warna=0):
    """Lidah api sebanyak len(p); s = ukuran tiap lidah."""
    p = np.atleast_2d(np.asarray(p, float))
    s = np.broadcast_to(np.asarray(s, float), len(p))
    i = s > 0.03
    p, s = p[i], s[i]
    N = len(p)
    if not N:
        return
    f = np.random.default_rng(abs(int(benih))).random((3, len(i)))[:, i]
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
    v[:, 9], v[:, 10] = API, warna
    m.v.append(v)
    m.i.append((np.arange(N, dtype="i4")[:, None] * 63 + triangles(7, 9) + m.count).ravel())
    m.count += N * 63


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
    m.add((q @ B.T + c)[::-1], PIJAR, 3, np.broadcast_to(z, q.shape))


@lru_cache(None)
def _bara(v, halus=False):
    return Cetakan(lambda m: m.ball(V(0, 0, 0), 1.0, PIJAR, v, n=10 if halus else 5, m=7 if halus else 4))


def bara(m, p, s, warna=0, halus=True):
    """Titik cahaya melayang."""
    p = np.atleast_2d(p)
    s = np.broadcast_to(np.asarray(s, float), len(p))
    i = s > 0.004
    if i.any():
        _bara(warna, halus).taruh(m, p[i], np.zeros(i.sum()), s[i])


def asap(m, p, r, larut, warna=0, benih=0, putar_=0.0):
    """Gumpalan asap sihir; larut 0..1 = makin habis."""
    p, r = np.atleast_2d(p), np.broadcast_to(np.asarray(r, float), len(np.atleast_2d(p)))
    larut = np.broadcast_to(np.asarray(larut, float), len(p))
    q = roundmesh(19, 13)
    q = q * (1 + 0.13 * np.sin(5.1 * q[:, :, 0] + 1.0) * np.sin(4.7 * q[:, :, 1]) + 0.10 * np.sin(7.3 * q[:, :, 2] + 2.0) * np.sin(6.1 * q[:, :, 0]))[..., None]
    for j, (c, s, l) in enumerate(zip(p, r, larut)):
        if l < 0.985 and s > 0.01:
            Q = rot(1.7 * j + benih + putar_) @ tilt(0.9 * j)
            w = q @ Q.T
            m.add(w * s + c, ASAP, warna + min(0.985, max(0.0, float(l))), unit(w), q + V(j * 1.3 + benih, j * 0.7, 0))


def lingkaran_sihir(m, c, r, T, buka=1.0, warna=1, R=eye3, putaran=0.6):
    """Lingkaran rune mendatar (atau diputar R) dengan jari-jari r."""
    if buka <= 0.01:
        return
    rr = np.linspace(0, 1, 5)[:, None]
    a = np.linspace(0, 2 * pi, 49)[None]
    x, z = rr * np.sin(a), rr * np.cos(a)
    q = np.stack((x * r, 0 * x, z * r), 2) @ R.T + c
    ph = int((putaran * T * 100) % 6283)
    uv = np.stack((x, z, np.full_like(x, 10.0 * ph + min(1.05, buka * 1.05))), 2)
    n = np.broadcast_to(R @ up, q.shape)
    m.add(q, RUNE, warna, n, uv)


def gelombang(m, c, r, h, habis, warna=1, n=65):
    """Dinding gelombang sihir melingkar."""
    if habis >= 1 or r <= 0.05:
        return
    t = np.linspace(0, 1, 6)[:, None]
    a = np.linspace(0, 2 * pi, n)[None]
    rr = r + 0.35 * h * t**1.5
    q = np.stack((rr * np.sin(a), h * t + 0 * a, rr * np.cos(a)), 2) + c
    uv = np.stack((np.broadcast_to(a * r * 0.55, (6, n)), np.broadcast_to(t, (6, n)), 0 * a + 0 * t), 2)
    m.add(q, GELOMBANG, warna + min(0.98, habis), None, uv)
    m.add(q[:, ::-1], GELOMBANG, warna + min(0.98, habis), None, uv[:, ::-1])


def sabetan(m, titik_, lebar, habis, warna=0):
    """Busur api bekas tebasan. titik_ (N,3) = jalur tengah, lebar (N,3) = arah lebar."""
    N = len(titik_)
    u = np.linspace(0, 1, N)
    w = np.linspace(0, 1, 5)
    b = np.sin(pi * np.clip(u * 0.96 + 0.02, 0, 1)) ** 0.6
    q = titik_[:, None] + (w[None, :, None] - 0.5) * lebar[:, None] * b[:, None, None]
    uv = np.stack(np.broadcast_arrays(u[:, None] * 6.0, w[None], 0.0), 2)
    v = warna + min(0.98, max(0.0, habis))
    m.add(q, SABETAN, v, None, uv, False)
    m.add(q[:, ::-1], SABETAN, v, None, uv[:, ::-1], False)


def retak(m, c, r, kuat, benih=0):
    """Retakan lava di jalan bekas injakan."""
    if kuat <= 0.02:
        return
    rr = np.linspace(0, 1, 4)[:, None]
    a = np.linspace(0, 2 * pi, 25)[None]
    x, z = rr * np.sin(a), rr * np.cos(a)
    q = np.stack((x * r, 0 * x, z * r), 2) + c
    m.add(q, RETAK, float(benih), np.broadcast_to(up, q.shape), np.stack((x, z, np.full_like(x, kuat)), 2))


def petir(m, a, b, tebal=0.16, benih=0, cabang=3):
    """benih pecahan = bentuk di antara dua kilat, jadi kilat bergeliat dan tidak berganti mendadak."""
    k = int(np.floor(benih))
    f = float(benih) - k
    f = f * f * (3 - 2 * f)
    q = lerp(np.random.default_rng(abs(k)).random((60, 3)), np.random.default_rng(abs(k + 1)).random((60, 3)), f) if f > 0 else np.random.default_rng(abs(k)).random((60, 3))
    urut = iter(q)

    class r:
        random = staticmethod(lambda n=None: next(urut) if n == 3 else next(urut)[0])
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b - a)
    p = [lerp(a, b, t) + (0 if t in (0, 1) else 1) * 0.055 * L * V(*(r.random(3) * 2 - 1)) * V(1, 0.3, 1) for t in np.linspace(0, 1, 11)]
    for x, y in zip(p, p[1:]):
        m.rod(x, y, tebal, PETIR, 0, 6)
    for j in range(cabang):
        i = 3 + 2 * j
        q = p[i]
        for k in range(3):
            e = q + 0.075 * L * V(r.random() * 2 - 1, -0.8, r.random() * 2 - 1)
            m.rod(q, e, tebal * (0.55 - 0.13 * k), PETIR, 0, 5)
            q = e


def langit(m, T):
    q = roundmesh(49, 25)
    m.add(m.eye + 235 * q, LANGIT_, 0, -q, q)


def bulan(m, arah=(-0.10, 0.36, -0.93), r=17.0):
    c = m.eye + 205 * unit(V(*arah))
    m.ball(c, r, BULAN, n=33, m=21)


def percik(m, c, t, n=70, laju=9.0, benih=0, warna=0, umur=0.9, besar=0.10, berat=9.0, arah=None):
    """Percikan api dari satu benturan; t = detik sejak benturan."""
    if not 0 <= t < umur:
        return
    r = np.random.default_rng(benih).random((5, n))
    v = unit(np.stack((r[0] * 2 - 1, r[1] * 1.6 - 0.45, r[2] * 2 - 1), 1)) * (laju * (0.35 + 0.9 * r[3]))[:, None]
    if arah is not None:
        v = v + np.asarray(arah, float)
    for j in range(3):                                                         # ekor
        u = max(0.0, t - 0.022 * j)
        q = np.asarray(c, float) + v * u - np.array([0, berat, 0]) * u * u
        bara(m, q, besar * (1 - 0.28 * j) * (0.5 + r[4]) * (1 - t / umur) ** 0.7, warna)


def serpih(m, c, t, n=30, laju=8.0, benih=0, ukuran=0.4, warna=ABU, lantai=None, arah=(0, 0, 0)):
    """Pecahan batu terlempar."""
    if t < 0 or t > 2.2:
        return
    r = np.random.default_rng(benih).random((6, n))
    for j in range(n):
        v = laju * V(r[0, j] * 2 - 1, 0.3 + r[1, j], r[2, j] * 2 - 1) + np.asarray(arah, float)
        q = np.asarray(c, float) + v * t - V(0, 10 * t * t, 0)
        if lantai is not None and q[1] < lantai:
            continue
        if np.linalg.norm(q - m.eye) > 1.6:
            kotak(m, q, ukuran * V(0.5 + r[3, j], 0.4 + 0.6 * r[4, j], 0.5 + r[5, j]), CAT, warna, rot(6 * t + j) @ tilt(7 * t + 2 * j), 0.025)
