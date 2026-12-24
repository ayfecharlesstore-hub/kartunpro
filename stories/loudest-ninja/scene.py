"""I'm the Loudest Ninja in the World. Waktu di berkas ini = waktu video. Mesin repo tidak diubah.

Peta: desa di pucuk bambu (0,0,0), hutan bambu (0,0,1000), jembatan gantung (1000,0,0), kuil gong di puncak batu (-1000,0,0),
stadion (0,0,-1000), lembah sebelah (1000,0,1000), pondok pesta (-1000,0,1000). Bunyi keras selalu terlihat sebagai cincin emas."""

import sys
from functools import lru_cache
from math import cos, exp, pi, sin
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "umum"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine.animation import steps  # noqa: E402
from engine.camera import Shot  # noqa: E402
from engine.core import V, ease, eye3, lerp, roll, rot, tilt, unit, up  # noqa: E402
from engine.lighting import SUNS  # noqa: E402
from engine.scene import Scene  # noqa: E402
import tokoh as K_  # noqa: E402
from ninja import *  # noqa: E402,F403
from laga import *  # noqa: E402,F403
from tokoh import bicara, melangkah, tokoh  # noqa: E402
from scipy.interpolate import PchipInterpolator  # noqa: E402

SUNS.update(siang=((-0.42, 0.52, 0.74), 0.0, 0.0), sore_=((0.40, 0.42, 0.80), 0.72, 0.0), gelap=((0.32, 0.55, 0.77), 0.0, 0.94), gelap_=((-0.34, 0.50, -0.80), 0.0, 0.94), terbit=((-0.50, 0.40, 0.76), 0.85, 0.0))
DS, HT, JB, KG, ST, LB, PS = V(0, 0, 0), V(0, 0, 1000.0), V(1000.0, 0, 0), V(-1000.0, 0, 0), V(0, 0, -1000.0), V(1000.0, 0, 1000.0), V(-1000.0, 0, 1000.0)
BARAT, TIMUR = -pi / 2, pi / 2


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


def suasana(m, T, pusat=(0, 0, 0), cahaya=0.0, padat=0.0):
    m.uniforms["glint"], m.uniforms["flash"], m.uniforms["burst"], m.uniforms["tm"] = float(padat), cahaya, tuple(map(float, pusat)), T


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


# ------------------------------------------------------------ dunia
def bidang(m, c, r, bahan, v=0, n=61):
    a = np.linspace(-1, 1, n)
    a = np.sign(a) * np.abs(a) ** 1.5 * r
    X, Z = np.meshgrid(a, a)
    p = np.stack((X, 0 * X, Z), 2) + c
    if np.cross(p[1, 0] - p[0, 0], p[0, 1] - p[0, 0])[1] < 0:
        p = p[:, ::-1]
    m.add(p, bahan, v, np.broadcast_to(up, p.shape), p, False)


GG, RG = KG + V(0, 6.7, -9.0), 5.2                                             # pusat dan jari-jari gong
PULAU = [(V(0, 0, 0), 8.0), (V(-19, -1.0, -11), 5.4), (V(18, 1.2, -14), 5.6), (V(-3, 3.6, -30), 5.6), (V(-33, 2.0, -30), 5.0), (V(31, 4.0, -33), 5.0)]
TIANG = [JB + V(24.0 * j, 0, 0) for j in range(4)]


def tebing(m, c, r0, r1, h, benih=0, n=41):
    """Menara batu di bawah kuil."""
    a = np.linspace(0, 2 * pi, n)[None]
    y = np.linspace(0, -h, 15)[:, None]
    q = np.random.default_rng(benih)
    f = 1 + 0.10 * np.sin(5 * a + 0.35 * y) + 0.07 * np.sin(11 * a - 0.6 * y + 1) + 0.05 * np.sin(1.7 * y)
    f[0] = 1
    f[:, -1] = f[:, 0]
    r = lerp(r0, r1, np.linspace(0, 1, 15)[:, None] ** 0.8) * f
    p = np.stack((r * np.sin(a), y + 0 * a, r * np.cos(a)), 2) + c
    N = K_.normals(p)
    if N[5, 0] @ (p[5, 0] - c) < 0:
        p, N = p[:, ::-1], K_.normals(p[:, ::-1])
    m.add(p, LANTAI_, 2, N)


def dunia(m):
    # desa di pucuk bambu
    bidang(m, DS + V(0, -17, 0), 330, KABUT_)
    for j, (c, r) in enumerate(PULAU):
        panggung(m, DS + c, r)
        if j:
            bambu(1 + j % 3, 0).taruh(m, DS + c * V(1, 0, 1) + V(0, -17, -0.55 * r), 1.3 * j, 1.55)
            pondok(m, DS + c + V(0.4, 0, -0.2), 0.86, 0.25 * (j % 3 - 1))
    bambu(2, 0).taruh(m, DS + V(-1.5, -17, -6.4), 0.4, 1.9)
    pondok(m, DS + V(3.6, 0, -4.4), 0.92, -0.35)
    for a, b in ((0, 1), (0, 2), (1, 3), (2, 3), (1, 4), (2, 5)):
        p, q = PULAU[a], PULAU[b]
        d = unit((q[0] - p[0]) * V(1, 0, 1))
        jembatan(m, DS + p[0] + d * (p[1] - 0.2), DS + q[0] - d * (q[1] - 0.2), kendur=1.1)
    p = cincin_letak(120, 34, 120, 3)
    p = p[(p[:, 2] < 6) | (np.abs(p[:, 0]) > 0.9 * p[:, 2] + 12)]
    p = p[(np.abs(p[:, 0] + 12) > 7) | (p[:, 2] > 0)]                          # pandangan ke air terjun
    rumpun(m, DS + p, 4, 1.25, -17)
    for x, y, z in ((-5.2, 3.6, -4.0), (-2.2, 4.4, -5.6), (6.8, 3.5, -1.2), (-6.9, 3.2, 1.2)):
        lampion_(m, DS + V(x, y, z), 1.0)
        m.rod(DS + V(x, y + 0.5, z), DS + V(x, y + 3.5, z), 0.02, CAT, COKELAT, 4)
    # lantai hutan
    bidang(m, HT, 330, HUTAN, 0)
    rumpun(m, HT + cincin_letak(210, 19.5, 92, 11), 12, 1.0)
    for x, z in ((-13, -9), (12, -11), (15, 6), (-15, 5)):
        lentera(m, HT + V(x, 0, z), 1.0)
    # jembatan gantung menuju kuil
    bidang(m, JB + V(30, -17, 0), 330, KABUT_)
    for j, c in enumerate(TIANG):
        panggung(m, c, 3.0)
        bambu(1 + j % 3, 0).taruh(m, c + V(0, -17, -1.9), 0.7 * j, 1.6)
    p = cincin_letak(120, 26, 110, 21) * V(1, 1, 1) + V(30, 0, 0)
    p = p[np.abs(p[:, 2]) > 13]
    p = p[(p[:, 2] < 0) | (p[:, 2] > 34)]
    rumpun(m, JB + p, 22, 1.2, -17)
    # kuil gong
    bidang(m, KG + V(0, -30, 0), 330, KABUT_)
    a = np.linspace(0, 2 * pi, 65)[None]
    rr = np.array([0.02, 5, 10, 14.0, 14.6, 14.6, 15.4, 15.4])[:, None]
    y = np.array([0, 0, 0, 0, -0.1, -0.7, -0.7, -1.4])[:, None]
    q = np.stack((rr * np.sin(a), y + 0 * a, rr * np.cos(a)), 2) + KG
    n = K_.normals(q)
    if n[1, 0, 1] < 0:
        q, n = q[:, ::-1], K_.normals(q[:, ::-1])
    m.add(q, LANTAI_, 3, n)
    tebing(m, KG + V(0, -1.3, 0), 15.2, 21, 30, 5)
    rangka_gong(m, GG, RG)
    for b in (0.75, 1.55, 2.35, -0.75, -1.55, -2.35):
        lentera(m, KG + V(12.7 * sin(b), 0, 12.7 * cos(b)), 1.15)
    p = cincin_letak(130, 32, 120, 31)
    rumpun(m, KG + p[(p[:, 2] < 10)], 32, 1.0, -36)
    # stadion
    bidang(m, ST, 200, STADION)
    r = np.random.default_rng(8).random((3, 900))
    for j in range(7):
        kotak(m, ST + V(0, 0.9 + 1.5 * j, -17 - 2.0 * j), (90, 1.8 + 0.0 * j, 2.0), CAT, NAVY if j % 2 else ABU, garis=0.04)
    for w, v in enumerate((MERAH, KUNING, KERTAS, LANGIT, JINGGA)):
        i = np.floor(5 * r[2]) == w
        b = np.floor(7 * r[1][i])
        Cetakan(lambda m_: (bola(m_, V(0, 0.55, 0), V(0.42, 0.55, 0.35), CAT, garis=0.05, v=v, n=9, b=6), bola(m_, V(0, 1.35, 0), 0.34, CAT, garis=0.05, v=(PASIR_, COKELAT, BULU_COKELAT)[w % 3], n=9, b=6))).taruh(m, ST + np.stack((86 * (r[0][i] - 0.5), 1.8 + 1.5 * b, -17 - 2.0 * b), 1), 0 * b, 1.0)
    for x in (-24, 24):
        m.rod(ST + V(x, 0, -32), ST + V(x, 26, -32), 0.35, CAT, ABU, 9)
        kotak(m, ST + V(x, 27, -32), (8, 4, 0.8), CAT, BESI)
        for i in range(8):
            bola(m, ST + V(x - 2.9 + 1.95 * (i % 4), 26 + 1.9 * (i // 4), -31.4), 0.75, PIJAR, garis=0, v=3, n=11, b=8)
    # lembah sebelah
    bidang(m, LB, 330, TANAH_)
    pondok(m, LB + V(-5.0, 0, -7.5), 1.1, 0.35, False)
    rumpun(m, LB + V(-28, 0, -34) + 30 * np.random.default_rng(6).random((26, 3)) * V(3.0, 0, 0.8), 7, 0.55)
    for j in range(5):
        sakura(m, LB + V(-34 + 17 * j, 0, -30 - 4 * (j % 2)), 8, j + 3)
    # pondok pesta
    a = np.linspace(-0.5, 0.5, 2)
    kotak(m, PS + V(0, -0.1, 0), (22, 0.2, 18), LANTAI_, 0, garis=0)
    kotak(m, PS + V(0, 8.0, -6.2), (30, 16.4, 0.3), CAT, JUBAH_BIRU, garis=0)
    for x in np.linspace(-10, 10, 9):
        m.rod(PS + V(x, 0, -5.95), PS + V(x, 14, -5.95), 0.20, BAMBU, 1, 9)
    for y in (1.2, 5.6):
        m.rod(PS + V(-11, y, -5.8), PS + V(11, y, -5.8), 0.13, BAMBU, 1, 8)
    for j in range(17):                                                        # bendera kecil
        x0, x1 = -8 + j, -7.15 + j
        h = lambda x: 5.0 - 1.1 * (1 - (x / 8.5) ** 2)
        segi(m, PS + np.array([[x0, h(x0), -5.4], [x1, h(x1), -5.4], [(x0 + x1) / 2, h(x0) - 0.75, -5.4]]), CAT, (MERAH, KUNING, TOSCA, MERAHMUDA)[j % 4], 0.02)
    for x, y, z in ((-5.5, 5.2, -3), (0, 5.7, -4), (5.5, 5.2, -3)):
        lampion_(m, PS + V(x, y, z), 1.25)


TANAH_ = 190


# ------------------------------------------------------------ alat tokoh
def dru(m, T, o, yaw, kiri=(-0.55, 1.55, 0.55), kanan=(0.55, 1.55, 0.55), dk=(0.25, 0.75, 0.6), dn=(-0.25, 0.75, 0.6), stik_=True, nyala_=0.0, **a):
    """Si drummer. kiri/kanan = letak tangan, dk/dn = arah stik, semuanya di koordinat tokoh."""
    a.setdefault("id", "dru")
    k, H = tokoh(m, T, "drum", o, yaw, [tuple(kiri), tuple(kanan)], **a)
    A = rot(yaw)
    g = [np.asarray(o, float) + A @ np.asarray(q, float) for q in (kiri, kanan)]
    uj = [stik(m, q, A @ np.asarray(d, float), 1.0, nyala_) for q, d in zip(g, (dk, dn))] if stik_ else g
    return k, H, uj


def pukul(T, ketuk, cepat=0.11):
    """Ayunan stik 0 (terangkat) .. 1 (kena), bergantian tangan. Hasil (kiri, kanan, detik sejak ketukan terakhir)."""
    ketuk = np.asarray(ketuk)
    j = int(np.searchsorted(ketuk, T, "right")) - 1
    lalu = T - ketuk[j] if j >= 0 else 9.0
    nanti = ketuk[j + 1] - T if j + 1 < len(ketuk) else 9.0
    w = [0.0, 0.0]
    if j >= 0:
        w[j % 2] = max(w[j % 2], 1 - ease(0.02, 0.20, lalu))
    if j + 1 < len(ketuk):
        w[(j + 1) % 2] = max(w[(j + 1) % 2], ease(cepat, 0.0, nanti) if nanti < cepat else 0.0)
    return w[0], w[1], lalu


def goyang(T, a, b, lalu, kuat=1.0):
    """Tubuh ikut menabuh: bahu berayun ke tangan yang memukul, badan memantul, kepala mengangguk."""
    p = exp(-8 * max(0.0, lalu))
    return dict(turn=0.42 * kuat * (b - a), bank=0.10 * kuat * (a - b), nod=0.05 + 0.22 * kuat * p, bob=-0.17 * kuat * p)


def gendang(w, tinggi=1.45, maju=0.75, sisi=0.36):
    """Tangan dan arah stik untuk memukul ke bawah di depan badan."""
    d = 1.0
    g = lambda s, u: (sisi * s, lerp(tinggi + 1.05, tinggi, u), lerp(maju - 0.25, maju, u))
    r = lambda s, u: tuple(lerp(V(0.25 * s, 0.95, -0.15), V(-0.22 * s, -0.10, 1.0), u))
    return g(-1, w[0]), g(1, w[1]), r(-1, w[0]), r(1, w[1])


def padat_ketuk(lalu, lama=0.34):
    """Bayangan membatu sesaat sesudah bunyi."""
    return 0.5 + 0.499 * exp(-7 * lalu) if 0 <= lalu < lama else 0.0


def pasukan(m, T, p, yaw, f, mati, padat, benih=0, s=1.0, tampak=None, terbang=None):
    """Prajurit bayangan; mati[j] = detik ia pecah (pada bunyi)."""
    p = np.atleast_2d(p)
    mati = np.broadcast_to(np.asarray(mati, float), len(p))
    hidup = T < mati
    ok = hidup if tampak is None else hidup & tampak
    yaw, f, s = np.broadcast_to(yaw, len(p)), np.broadcast_to(f, len(p)), np.broadcast_to(s, len(p))
    if ok.any():
        bayangan(m, p[ok], yaw[ok], f[ok], padat, s[ok])
    for j in np.nonzero(~hidup)[0]:
        t = T - mati[j]
        if t < 1.1:
            arah = V(0, 2.0, 0) if terbang is None else np.asarray(terbang[j], float)
            pecah(m, p[j] + V(0, 1.7 * s[j], 0), t, 20, 9.0, benih + j, 0.62, arah, 1.1, (ARANG, JUBAH_UNGU, LAVENDER))
            if t < 0.6:
                percik(m, p[j] + V(0, 1.7, 0), t, 18, 8, benih + j, 3, 0.6, 0.09, 6)


def raksasa(m, T, o, yaw, s, ke=(None, None), **a):
    """The Hush besar; ke = letak telapak tangan di dunia (kiri, kanan)."""
    A = rot(yaw)
    t = [None if q is None else tuple(A.T @ (np.asarray(q, float) - o) / s) for q in ke]
    bawa = [V(-1.05, 1.05, 0.45), V(1.05, 1.05, 0.45)]
    return hush(m, T, o, yaw, s, [V(*x) if x is not None else y for x, y in zip(t, bawa)], **a)


def suara_lepas(m, T, c, t0, n=14, benih=0, r=6.0, laju=9.0, tinggi=5.0):
    """Suara curian yang bebas: burung dan bola emas terbang keluar."""
    q = np.random.default_rng(benih).random((6, n))
    for j in range(n):
        t = T - t0 - 0.9 * q[0, j]
        if 0 < t < 3.0:
            a = 6.28 * q[1, j]
            d = unit(V(sin(a), 0.35 + 0.9 * q[2, j], cos(a)))
            p = np.asarray(c, float) + d * laju * t * (0.6 + 0.7 * q[3, j]) + V(0, 0.5 * sin(4 * t + j), 0)
            if np.linalg.norm(p - m.eye) < 2.0:
                continue
            if j % 3 == 0:
                burung(m, p, d * V(1, 0.4, 1), T, 0.9 + 0.5 * q[4, j], (KERTAS, KUNING, TOSCA)[j // 3 % 3], j)
            else:
                bara(m, np.array([p - 0.10 * laju * d * u for u in range(3)]), np.array([0.24, 0.16, 0.09]) * (0.6 + 0.7 * q[5, j]), 3)


def hutan_malam(m, T, pusat=HT, cahaya=0.10, fajar=0.0):
    suasana(m, T, pusat, cahaya)
    malam_langit(m, fajar)


KG_ = lambda x, y, z: KG + V(x, y, z)
O_BESAR = KG + V(0, -21.0, 25.0)                                               # The Hush raksasa berdiri di tepi kuil


# ============================================================ 1. pembuka
def kait(m, T):
    """Satu pukulan, seluruh pasukan bayangan pecah."""
    hutan_malam(m, T, KG_(0, 5, 2), 0.16 + 0.30 * exp(-3 * T))
    t = T + 0.42
    for j in range(4):
        u = t * 0.85 - 0.22 * j
        if 0 < u < 1.6:
            cincin(m, KG_(0, 3.2, 2.5 + 2.4 * j), 3.2 + 7.5 * u, 0.17 * (1 - u / 1.6), tilt(pi / 2))
    L = 1.35 * max(0.0, 1 - (T / 0.75) ** 2)                                   # masih melayang di gambar pertama
    o = KG_(0, L, 0.6)
    turun = ease(0.35, 0.75, T)
    lihat = ease(2.6, 2.95, T)
    ka, kn = lerp(V(-0.95, 2.95, 0.10), V(-0.62, 1.35, 0.50), turun), lerp(V(0.95, 2.95, 0.10), V(0.62, 1.35, 0.50), turun)
    kn = lerp(kn, V(0.62, 2.35, 0.35), lihat)
    kaki = [(o + V(0.55, 0.15 + 0.35 * (L > 0.05), 0.25 * (1 - turun)), None), (o + V(-0.60, 0.02 + 0.65 * min(1, L), -0.15), None)] if L > 0.02 else kuda_kuda(o, pi, 0.42, 0.12)
    dru(m, T, o, pi, tuple(ka), tuple(kn), tuple(lerp(V(-0.45, 0.9, 0.2), V(0.1, -0.4, 1), turun)), tuple(lerp(lerp(V(0.45, 0.9, 0.2), V(-0.1, -0.4, 1), turun), V(-0.75, 0.55, 0.1), lihat)), nyala_=1.0 if T < 1.2 else 0.0, feet=kaki, nod=-0.06, lean=0.04,
        rasa=dict(buka=max(0.75 * (T < 0.5), bicara(T) if T > 0.5 else 0), senyum=0.75, mata=1.25 - 0.25 * turun, alis=0.6 - 0.3 * turun, marah=0.0))
    gema(m, o * V(1, 0, 1), T - 0.72, 15, 0.9, 1.1)
    debu(m, o * V(1, 0, 1), T - 0.72, 3.0, 10)
    letak = np.array([[-3.4, 1.0, -1.6], [3.5, 1.5, -1.9], [-5.6, 2.4, -3.6], [5.7, 0.9, -3.2], [-2.6, 3.4, -4.6], [3.0, 4.1, -4.8], [-6.8, 0.2, -0.6], [6.9, 0.4, -0.9]]) * V(1, 1, -1)
    p = KG + letak * V(1, 1, 1) + np.outer(np.full(8, min(T, 0.5) * 3.0), V(0, 0.4, 0)) + letak * V(0.35, 0, 0) * min(T, 0.6)
    pasukan(m, T, p, np.arctan2(-letak[:, 0], -letak[:, 2]) + 0.4, np.array([5, 6, 5, 5, 5, 5, 6, 6]), 0.16 + 0.07 * np.arange(8), 0.80, 40)
    g = 0.4 * sin(9 * T) * exp(-0.8 * T)
    raksasa(m, T, KG + V(g, -18.5, 25), pi, 11.5, (KG + V(7.2 + g, 13.2, 19.5), KG + V(-7.2 + g, 13.2, 19.5)), buka=0.85, telinga=0.62, mata=0.35, marah=-0.8, tunduk=0.05, lean=-0.06, miring=0.05 * sin(9 * T))


# ============================================================ 2. dari marching band ke desa ninja
def seragam_band(m, T, o, fase, id_, nama="band", mata=1.0, dongak=0.0):
    A = rot(0.0)
    w = pukul(T, 5.0 + 0.27 * np.arange(20))
    k1, k2, d1, d2 = gendang(w, 1.42, 0.62, 0.22)
    o2, k, H, tg = melangkah(m, T, nama, o, 0.0, fase, 0.62, tangan=[k1, k2], id=id_, nod=-dongak, rasa=dict(senyum=0.8, mata=mata, alis=0.3 + 0.5 * dongak, buka=0.3 * dongak))
    for g, d in zip((k1, k2), (d1, d2)):
        stik(m, o2 + V(*g), V(*d))
    tambur(m, o2 + V(0, 1.18, 0.66), tilt(0.22), 1.05)
    return o2, k, H


def pawai(m, T):
    """Pertunjukan di stadion, lalu gulungan ajaib jatuh dari langit."""
    suasana(m, T, ST + V(0, 4, 3), 0.05 + 0.35 * ease(7.5, 8.05, T))
    f = (T - 5.0) * 2.0
    lihat = ease(7.35, 7.6, T)
    for j, (x, z) in enumerate(((-2.9, -1.4), (2.9, -1.4), (-1.5, -3.6), (1.5, -3.6))):
        seragam_band(m, T, ST + V(x, 0, z), f, f"bd{j}")
    isap = ease(7.72, 8.12, T)
    if isap <= 0:
        o, k, H = seragam_band(m, T, ST, f, "dru", "drum", 1.0 + 0.4 * lihat, 0.45 * lihat)
    else:
        o = ST + V(0, 0, 0.62 * (7.72 - 5.0) * 2.0)
        n0 = len(m.v)
        dru(m, T, V(0, 0, 0), 0.0, (-0.95, 2.6, 0.1), (0.95, 2.6, 0.1), (-0.5, 0.8, 0), (0.5, 0.8, 0), feet=[(V(-0.4, 0.25, -0.2), None), (V(0.4, 0.05, 0.25), None)], rasa=dict(buka=0.9, mata=1.45, alis=1.0, senyum=-0.1))
        tambur(m, V(0, 1.18, 0.66), tilt(0.22 + 2 * isap), 1.05)
        Q, z = roll(5.0 * isap) @ eye3, 1 - 0.93 * isap                        # tersedot berputar ke dalam gulungan
        c = o + V(0, 5.4, 1.2)
        for j in range(n0, len(m.v)):
            v = np.array(m.v[j], "f4")
            v[:, :3] = lerp(o, c, isap) + z * ((v[:, :3] - V(0, 1.7 * isap, 0)) @ Q.T)
            v[:, 3:6] = v[:, 3:6] @ Q.T
            m.v[j] = v
        m.soles.clear()
        m.contacts.clear()
    c = ST + V(0, lerp(11.5, 5.4, ease(6.95, 7.6, T)), 0.62 * min(7.72 - 5.0, T - 5.0) * 2.0 + 1.2)
    if T > 6.95:
        gulungan(m, c, rot(0.3 * sin(4 * T)) @ tilt(-0.30), 1.7, lerp(0.35, 1.0, ease(7.3, 7.65, T)), float(T > 7.55))
        for j in range(4):
            u = (1.5 * T + j / 4) % 1
            if T > 7.45:
                cincin(m, c + V(0, 0, 0.2), 2.6 * (1 - u) + 0.2, 0.07 * u + 0.02, tilt(pi / 2 - 0.3))
        percik(m, c, T - 7.55, 60, 7, 5, 3, 0.8, 0.09, 3)


TIBA = 10.62
NINJA_TIBA = [(-3.4, 0.9, 0, 10.55), (3.3, 0.4, 1, 10.80), (-2.0, -2.9, 2, 11.02), (5.1, -1.5, 3, 11.20), (-5.3, -1.6, 1, 11.32), (1.7, -3.4, 0, 11.45)]


def tiba(m, T):
    """Jatuh dari langit ke desa di pucuk bambu; para ninja mendarat tanpa bunyi."""
    suasana(m, T, DS + V(0, 3, 2), 0.05)
    t = T - TIBA
    y = max(0.0, 30 * (TIBA - T) + 2 * (TIBA - T) ** 2)
    o = DS + V(0, y, 1.0)
    pus = ease(TIBA, TIBA + 0.12, T) * (1 - ease(TIBA + 0.35, TIBA + 0.8, T))
    if y > 0:
        a = 5 * T
        dru(m, T, o, 0.3 * sin(3 * T), (-0.95, 2.4 + 0.2 * sin(a), 0.2), (0.95, 2.4 - 0.2 * sin(a), 0.1), (-0.5, 0.8, 0), (0.5, 0.8, 0), feet=[(o + V(-0.5, 0.35, -0.3), None), (o + V(0.45, 0.12, 0.3), None)], rasa=dict(buka=0.9, mata=1.45, alis=1.0, senyum=-0.2))
    else:
        dru(m, T, o, 0.0, (-0.85, 1.25 + 0.3 * pus, 0.35), (0.85, 1.25 + 0.3 * pus, 0.35), (-0.3, 0.1, 1), (0.3, 0.1, 1), feet=kuda_kuda(o, 0, 0.42, 0.1), bob=-0.62 * pus - 0.04, turn=0.75 * sin(3.4 * (T - 11.0)) * ease(11.0, 11.2, T), rasa=dict(mata=1.4, alis=0.8, senyum=-0.15, buka=0.12))
    tambur(m, DS + V(1.35, max(0.26, y * 1.1 + 0.26 + 0.7 * abs(sin(9 * t)) * exp(-5 * max(0, t)) * (t > 0)), 1.9), tilt(0.9 * y / 10) @ roll(0.1 * y), 1.05)
    debu(m, DS + V(0, 0, 1), t, 2.6, 10, 0.7, 0.35)
    gulungan(m, DS + V(0, 13 - 3 * ease(8.1, 9, T), 1.0), tilt(pi / 2), 2.2, 1.0, 1.0) if T < 9.6 else None
    for x, z, w, mendarat in NINJA_TIBA:
        u = ease(mendarat - 0.42, mendarat, T)
        if T > mendarat - 0.42:
            p = DS + V(x, 0, z) + (1 - u) * V(0.9 * x, 9.0, 0.6 * z - 3) + V(0, 1.6 * sin(pi * u), 0)
            ninja2(m, p, ke(V(x, 0, z), V(0, 0, 1)), 5 if u < 1 else 4, w)


BOOM1 = 12.72


def langkah(m, T):
    """Satu langkah kecil. Bunyinya seperti meriam."""
    suasana(m, T, DS + V(0, 1, 1), 0.05 + 0.55 * denyut(BOOM1, BOOM1 + 0.35, T))
    t = T - BOOM1
    o = DS + V(0, 0, 1.0)
    a = ease(12.15, 12.45, T) * (1 - ease(12.55, BOOM1, T))
    maju = ease(12.2, BOOM1, T)
    g = 0.16 * exp(-4 * max(0, t)) * sin(38 * t) * (t > 0)
    c = o + V(0, g, 0.30 * maju)
    dru(m, T, c, 0.0, (-0.70, 1.45 + 0.25 * a, 0.35), (0.70, 1.45 + 0.25 * a, 0.35), (-0.3, 0.2, 1), (0.3, 0.2, 1), feet=[(o + V(-0.19, 0.0, 0), None), (o + V(0.19, 0.62 * a, 0.62 * maju), None)],
        rasa=dict(mata=1.0 + 0.5 * (t > 0), alis=0.2 + 0.8 * (t > 0), senyum=-0.1, buka=0.15 * (t > 0)))
    gema(m, o + V(0.19, 0, 0.62), t, 20, 1.2, 1.7, ke=m.eye)
    gema(m, o + V(0.19, 0, 0.62), t - 0.22, 17, 1.1, 1.1)
    debu(m, o + V(0.19, 0, 0.7), t, 3.4, 12, 0.9)
    for j, (x, z, w, _) in enumerate(NINJA_TIBA):                              # semua ninja terpental
        u = max(0.0, t - 0.02 * j - 0.03)
        d = unit(V(x, 0, z - 1.0))
        p = DS + V(x, 0, z) + d * 2.0 * ease(0, 0.45, u) + V(0, max(0.0, 5.2 * u - 9.5 * u * u), 0)
        n0 = len(m.v)
        ninja2(m, V(0, 0, 0), ke(V(x, 0, z), V(0, 0, 1)), 5 if u > 0 else 4, w)
        jatuh = ease(0.12, 0.52, u) * 1.35
        k = miring_(np.cross(up, d), jatuh)
        for i in range(n0, len(m.v)):
            v = m.v[i]
            v[:, :3] = v[:, :3] @ k.T + p + V(0, 0.32 * jatuh, 0)
            v[:, 3:6] = v[:, 3:6] @ k.T
    for j in range(9):                                                         # burung kabur
        q = np.random.default_rng(j).random(4)
        if t > 0:
            p = DS + V(-9 + 18 * q[0], 5 + 3 * q[1], -8) + V(8 * (q[2] - 0.5), 7 + 3 * q[3], 1.5) * t
            burung(m, p, V(q[2] - 0.5, 0.7, 0.1), T, 0.8, KERTAS, j)
    lampion_(m, DS + V(2.2, max(0.45, 4.2 - 5.5 * max(0, t - 0.25) ** 2 * 1.6), 2.0), 0.9)
    tambur(m, DS + V(1.35 + 0.2 * (t > 0), 0.26, 1.9), eye3, 1.05)


def miring_(k, a):
    k = unit(np.asarray(k, float))
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return eye3 + sin(a) * K + (1 - cos(a)) * K @ K


GARUK = (16.55, 17.05, 17.55, 18.0)


def hadiah(m, T):
    """Semua geraknya sekeras drum: menggaruk hidung pun begitu."""
    suasana(m, T, DS + V(0, 2.6, 1.5), 0.05 + 0.3 * sum(denyut(g, g + 0.2, T) for g in GARUK))
    o = DS + V(0, 0, 1.2)
    lalu = min([T - g for g in GARUK if T >= g] or [9])
    n = ease(16.2, 16.5, T)
    gosok = 0.05 * sin(2 * pi * (T - 16.55) / 0.5) * n
    g = 0.05 * exp(-6 * lalu) * sin(50 * lalu)
    lihat = 1 - ease(15.9, 16.3, T)
    dru(m, T, o + V(0, g, 0), 0.0, tuple(lerp(V(-0.60, 1.45, 0.45), V(-0.42, 2.05, 0.62), lihat)), tuple(lerp(lerp(V(0.60, 1.45, 0.45), V(0.42, 2.05, 0.62), lihat), V(0.20 + gosok, 2.72, 0.74), n)), stik_=False,
        nod=0.16 * lihat, rasa=dict(mata=1.15 + 0.35 * (lalu < 0.25), alis=0.5, senyum=-0.05, lirik=(0.5 * sin(2.2 * (T - 14.5)) * lihat, -0.7 * lihat), buka=0.10))
    for q in GARUK:
        gema(m, o + V(0, 0.4, 0), T - q, 9, 0.7, 0.6, ke=m.eye, lapis=1)
    for j, (x, z) in enumerate(((-2.8, -1.6), (2.7, -2.0))):                   # dua ninja menutup telinga
        p = DS + V(x, 0, z)
        tokoh(m, T, ("ninja", "ninjab")[j], p + V(0, 0.4 * g, 0), ke(p, o) * 0.35, [(-0.52, 2.86, 0.12), (0.52, 2.86, 0.12)], id=f"tl{j}", bob=-0.10 - 0.15 * (lalu < 0.3), nod=0.1, rasa=dict(mata=0.25 if lalu < 0.3 else 1.2, sedih=0.7, alis=0.3))
    tambur(m, DS + V(1.9, 0.26, 1.6), eye3, 1.05)


SZ = DS + V(1.15, 0, 1.9)


def suzu_datang(m, T):
    """Master Suzu, ninja terhebat, menilai kiriman langit."""
    suasana(m, T, DS + V(0, 2.4, 1.5), 0.05)
    s = kw(T, (19.0, 0.0), (20.5, 2.6), (30, 2.6))
    p0 = SZ + V(2.6, 0, 0)
    o = p0 - V(s, 0, 0)
    b = bicara(T) if T > 21.7 else 0.0
    toleh = ease(23.3, 23.55, T)
    tokoh(m, T, "suzu", o, lerp(BARAT + 0.45, BARAT + 0.15, ease(20.2, 20.6, T)), [(-0.18, 1.35, -0.32), (0.18, 1.35, -0.32)] if T < 21.8 else [(-0.18, 1.35, -0.32), (0.30, 1.85 + 0.06 * sin(6 * T), 0.60)], skala=0.72, id="sz", feet=[(o + (np.asarray(f, float) - o) / 0.72 * 1.0, None) for f, _ in tapak(p0, (-1, 0, 0), s, 0.45, BARAT, 0.12)] if False else None,
          bob=0.05 * abs(sin(7 * s)), nod=-0.30, turn=0.55 * toleh, rasa=dict(buka=b, mata=0.62, alis=-0.1, senyum=-0.35, marah=0.25))
    d = DS + V(-1.05, 0, 1.0)
    dru(m, T, d, 0.42, (-0.55, 1.35, 0.40), (0.55, 1.35, 0.40), stik_=False, nod=0.20, turn=0.15, rasa=dict(mata=1.15, alis=0.5, sedih=0.6 * ease(23.6, 24.0, T), senyum=0.25 - 0.55 * ease(23.6, 24.2, T), lirik=(0.5, -0.6)))
    for j, (x, z) in enumerate(((-3.8, -2.6), (-1.6, -3.4), (2.8, -3.0))):
        q = DS + V(x, 0, z)
        tokoh(m, T, ("ninja", "ninjac", "ninjab")[j], q, 0.1 * (1 - j), [(-0.45, 1.35, 0.3), (0.45, 1.35, 0.3)], id=f"nk{j}", nod=0.05 + 0.10 * denyut(24.4, 24.9, T), rasa=dict(mata=0.9, senyum=0))


# ------------------------------------------------------------ latihan jadi senyap
def sepatu_empuk(m, T):
    suasana(m, T, DS + V(0, 2, 1.5), 0.05 + 0.35 * sum(denyut(q, q + 0.2, T) for q in (26.72, 27.22)))
    s = kw(T, (25.1, 0.0), (28.2, 1.6))
    p0 = DS + V(-1.5, 0, 1.8)
    o = p0 + V(s, 0, 0)
    f = tapak(p0, (1, 0, 0), s, 0.80, TIMUR)
    dru(m, T, o, TIMUR - 0.55, (-0.85, 1.75, 0.2), (0.85, 1.75, 0.2), stik_=False, feet=f, lean=0.10, nod=0.22, rasa=dict(mata=0.9, senyum=-0.2, alis=0.3, sedih=0.3, lirik=(0, -0.7)))
    for q, _ in f:                                                             # sandal berbulu raksasa
        q = np.asarray(q, float) + V(0.10, 0.17, 0)
        bola(m, q, V(0.42, 0.22, 0.27), CAT, garis=0.03, v=MERAHMUDA, n=21, b=13)
        for d in (-1, 1):
            bola(m, q + V(0.25, 0.20, 0.10 * d), V(0.05, 0.16, 0.05), CAT, roll(-0.3), 0.018, MERAHMUDA, 9, 7)
            bola(m, q + V(0.36, 0.10, 0.09 * d), 0.030, HITAM, garis=0, n=7, b=5)
    for q in (26.72, 27.22):
        gema(m, o + V(0.3, 0, 0), T - q, 12, 0.8, 1.1, ke=m.eye)
    tokoh(m, T, "suzu", DS + V(2.6, 0, 0.2), BARAT + 0.6, [(-0.42, 1.5, 0.3), (0.10, 2.35, 0.55)], skala=0.72, id="sz2", nod=0.12, rasa=dict(mata=0.45, senyum=-0.6, alis=-0.2, sedih=0.2))


def bantal_(m, T):
    q0 = 28.05
    suasana(m, T, DS + V(0, 2, 1.5), 0.05 + 0.45 * denyut(q0, q0 + 0.25, T))
    o = DS + V(0, 0, 1.2)
    a = 0.13 * sin(8 * T)
    k, H, _ = dru(m, T, o, 0.0, (-1.35, 1.75, 0.15), (1.35, 1.75, 0.15), stik_=False, bank=a * 0.5, feet=kuda_kuda(o, 0, 0.50, 0.0), rasa=dict(mata=1.1, senyum=-0.45, alis=0.2, sedih=0.5))
    B = roll(a * 0.5)
    for x, y, z, u, r, v in ((0, 1.65, 0.62, (1.25, 1.05, 0.55), 0, KERTAS), (0, 1.65, -0.55, (1.25, 1.05, 0.55), 0, LANGIT), (-0.78, 1.55, 0.05, (0.55, 1.15, 0.9), 0.15, MERAHMUDA), (0.78, 1.55, 0.05, (0.55, 1.15, 0.9), -0.15, KUNING), (-0.45, 0.62, 0.28, (0.62, 0.85, 0.50), 0.1, LAVENDER), (0.45, 0.62, 0.28, (0.62, 0.85, 0.50), -0.1, KERTAS)):
        bantal(m, o + B @ V(x, y, z), u, B @ roll(r), v)
    bantal(m, o + V(0, 0.10, 0.15), (1.7, 0.34, 1.1), eye3, TOSCA)
    for y in (1.35, 1.95):
        putar(m, o + V(0, y, 0.03), [0.90, 0.93, 0.93, 0.90], [0, 0.01, 0.05, 0.06], CAT, KHEKI, B, 1.02, 0.012)
    gema(m, o + V(0, 0.3, 0), T - q0, 13, 0.8, 1.2, ke=m.eye)
    r = np.random.default_rng(3).random((5, 26))
    for j in range(26):                                                        # bulu bantal
        t = T - q0
        if t > 0:
            p = o + V(4.0 * (r[0, j] - 0.5) * min(1, 2.5 * t) * 1.6, 1.4 + 2.6 * r[1, j] * min(1, 3 * t) - 0.5 * t, 1.0 + 1.8 * (r[2, j] - 0.3) * min(1, 2 * t))
            bola(m, p, V(0.05, 0.13, 0.015), CAT, roll(6 * r[3, j] + 2 * t) @ rot(5 * r[4, j]), 0.008, KERTAS, 7, 5)
    tokoh(m, T, "suzu", DS + V(2.7, 0, 0.0), -0.75, [(-0.1, 2.62, 0.45), (0.1, 2.62, 0.45)], skala=0.72, id="sz3", nod=0.15, rasa=dict(mata=0.2, senyum=-0.6, sedih=0.3))


def jinjit(m, T):
    """Sebulan berjinjit di jembatan gantung."""
    suasana(m, T, DS + V(-9, 1, -5), 0.05)
    a, b = PULAU[0], PULAU[1]
    d = unit((b[0] - a[0]) * V(1, 0, 1))
    p, q = DS + a[0] + d * (a[1] - 0.2), DS + b[0] - d * (b[1] - 0.2)
    ya = lambda u: lerp(p, q, u) - V(0, 1.1 * 4 * u * (1 - u), 0) + V(0, 0.05, 0)
    u = 0.62 - 0.10 * (T - 28.4)
    yaw = float(np.arctan2(*(p - q)[[0, 2]]))
    o = ya(u)
    f = 2.6 * (T - 28.4)
    kaki = [(o + rot(yaw) @ V(0.11 * s, 0.02 + 0.16 * max(0, sin(pi * f + (s > 0) * pi)), 0.26 * cos(pi * f + (s > 0) * pi)), None) for s in (-1, 1)]
    dru(m, T, o, yaw, (-0.55, 2.35, 0.45), (0.55, 2.35, 0.45), stik_=False, feet=kaki, bob=0.10 + 0.03 * sin(2 * pi * f), lean=0.12, rasa=dict(mata=1.25, senyum=-0.2, alis=0.5, sedih=0.4, lirik=(0.3 * sin(5 * T), -0.4)))
    o2 = ya(u + 0.24)
    langkah2 = [(o2 + rot(yaw) @ V(0.09 * s, 0.02 + 0.13 * max(0, sin(pi * f + (s < 0) * pi)), 0.22 * cos(pi * f + (s < 0) * pi)), None) for s in (-1, 1)]
    tokoh(m, T, "suzu", o2, yaw, [(-0.18, 1.35, -0.3), (0.18, 1.35, -0.3)], skala=0.72, id="sz4", feet=langkah2, rasa=dict(mata=0.5, senyum=-0.2))


BERSIN = 30.86


def bersin(m, T):
    """Hidungnya gatal. Seluruh lembah ikut mendengar."""
    suasana(m, T, DS + V(0, 3, 2), 0.05 + 0.6 * denyut(BERSIN, BERSIN + 0.4, T))
    o = DS + V(0, 0, 1.2)
    a = ease(30.1, 30.75, T) * (1 - ease(30.80, BERSIN, T))
    b = ease(30.80, BERSIN, T)
    t = T - BERSIN
    dru(m, T, o, 0.0, (-0.75 - 0.2 * a, 1.55 + 0.5 * a - 0.2 * b, 0.35 - 0.5 * b), (0.75 + 0.2 * a, 1.55 + 0.5 * a - 0.2 * b, 0.35 - 0.5 * b), stik_=False, nod=-0.42 * a + 0.40 * b, lean=-0.14 * a + 0.36 * b, rasa=dict(mata=0.55 - 0.5 * b if a + b > 0.2 else 1, buka=0.55 * a + 1.0 * b * (t < 0.4), senyum=-0.2, alis=0.9 * a, sedih=0.6))
    c = o + V(0, 2.6, 0.9)
    for j in range(5):
        u = (t - 0.10 * j) / 1.3
        if 0 < u < 1:
            cincin(m, c + V(0, 0.4 * u, 3.0 * u), 26 * u**0.8, 0.17 * (1 - u) * min(1, 4 * u), tilt(pi / 2 - 0.25))
            cincin(m, o + V(0, 0.15, 0), 34 * u**0.75, 0.15 * (1 - u))
    if t > 0:
        percik(m, c, t, 40, 11, 9, 5, 0.6, 0.07, 5, V(0, 0, 9))
    for x, z, n_ in ((-3.3, -2.2, "ninja"), (3.0, -2.6, "ninjac")):
        q = DS + V(x, 0, z)
        dorong = ease(0.02, 0.35, t)
        tokoh(m, T, n_, q + V(0.8 * np.sign(x) * dorong, 0.5 * sin(pi * min(1, max(0, t) / 0.35)), -1.4 * dorong), 0, [(-0.5, 1.4 + 1.2 * dorong, 0.2), (0.5, 1.4 + 1.2 * dorong, 0.2)], id=f"bs{n_}", lean=-0.5 * dorong, rasa=dict(mata=1.0 + 0.5 * dorong, alis=0.6 * dorong))


def permisi(m, T):
    """Orang di lembah sebelah menjawab dengan sopan."""
    suasana(m, T, LB + V(0, 2, 0), 0.05 + 0.20 * denyut(32.0, 32.4, T))
    o = LB + V(0.6, 0, 0)
    g = 0.10 * exp(-3 * max(0, T - 32.0)) * sin(34 * T) * (T > 32.0)
    k, H = tokoh(m, T, "petani", o + V(g, 0, 0), 0.25 - 0.55 * ease(32.0, 32.3, T), [(-0.42, 1.55, 0.50), (0.62, 1.70, 0.35)], id="pt", nod=0.10 * denyut(33.4, 33.9, T) - 0.05, rasa=dict(buka=bicara(T) if 33.3 < T < 34.1 else 0.0, mata=1.0 + 0.4 * denyut(32.0, 32.8, T), alis=0.5 * ease(32.0, 32.2, T), senyum=0.35, lirik=(-0.6 * ease(32.0, 32.3, T), 0.2)))
    m.rod(o + V(0.80, 0.05, 0.35), o + V(0.72, 3.1, 0.12), 0.045, CAT, COKELAT, 8)                        # cangkul
    kotak(m, o + V(0.72, 3.12, 0.32), (0.34, 0.06, 0.46), CAT, PERAK, tilt(0.5), 0.02)
    for j in range(3):
        u = (T - 31.75 - 0.16 * j) / 0.9
        if 0 < u < 1:
            cincin(m, LB + V(lerp(-32, 14, u), 5, -10), 9 + 3 * j, 0.22 * sin(pi * u), roll(pi / 2))
    for j in range(5):
        x = V(-3.8 + 1.6 * j, 0, -3.0 - 0.7 * (j % 2))
        for i in range(5):
            segi(m, LB + x + np.array([[0, 0, 0], [0.55 * sin(1.26 * i), 0.42, 0.55 * cos(1.26 * i)], [0.75 * sin(1.26 * i + 0.3), 0.30, 0.75 * cos(1.26 * i + 0.3)]]), CAT, HIJAU, 0.016)
        bola(m, LB + x + V(0, 0.22, 0), V(0.30, 0.26, 0.30), CAT, garis=0.024, v=KERTAS, n=13, b=9)       # lobak


def aturan(m, T):
    """Satu-satunya larangan: jangan pernah memukul Gong Agung."""
    suasana(m, T, KG_(0, 4, 2), 0.06)
    gong(m, GG, RG, T, 0.0, 0.0)
    balok_pemukul(m, 0.0)
    o = KG_(-1.2, 0, 3.0)
    ny = ease(35.6, 35.9, T) * (1 - ease(37.0, 37.3, T))
    dru(m, T, o, pi - 0.25, (-0.55, 1.35, 0.35), tuple(lerp(V(0.55, 1.35, 0.35), V(0.42, 2.25, 0.95), ny)), stik_=False, turn=-0.9 * ease(36.9, 37.2, T), nod=-0.25 + 0.2 * ease(36.9, 37.2, T), rasa=dict(mata=1.3, senyum=0.5 - 0.6 * ease(36.5, 37, T), alis=0.6, lirik=(0.3, 0.4)))
    p = KG_(0.75, 0, 3.4)
    te = 1 - ease(36.0, 36.35, T)
    tokoh(m, T, "suzu", p, pi + 0.75, [(-0.18, 1.35, -0.3), tuple(lerp(V(0.55, 2.35, 0.75), V(0.35, 1.7, 0.55), te))], skala=0.72, id="sz5", turn=0.2, nod=-0.15, rasa=dict(mata=0.75, marah=0.7, senyum=-0.6))


def balok_pemukul(m, z, goyang=0.0):
    """Balok pemukul gong yang digantung; z = geseran sepanjang sumbu z."""
    c = KG_(0, 2.55, 0.2 + z)
    for d in (-1.1, 1.1):
        a = KG_(0, 13.6, 0.2 + d)
        m.rod(c + V(0, 0.3, d), a, 0.06, CAT, KHEKI, 7)
    for x in (-1.6, 1.6):                                                      # dua balok menjulur dari rangka gong
        kotak(m, KG_(x, 13.9, -3.0), (0.42, 0.42, 12.4), CAT, BATA, garis=0.05)
    for zz in (-0.9, 1.3):
        kotak(m, KG_(0, 13.6, zz), (4.2, 0.36, 0.36), CAT, BATA, garis=0.05)
    m.rod(c - V(0, 0, 3.2), c + V(0, 0, 2.6), 0.42, CAT, COKELAT, 19)
    m.rod(c - V(0, 0, 3.2), c + V(0, 0, 2.6), 0.47, 3, 0, 19)
    putar(m, c - V(0, 0, 3.2), [0.02, 0.44, 0.48, 0.44, 0.02], [-0.25, -0.22, 0.0, 0.22, 0.25], CAT, KERTAS, tilt(pi / 2), garis=0.03, n=21)
    for zz in (-1.1, 1.1, 2.2):
        putar(m, c + V(0, 0, zz), [0.43, 0.46, 0.46, 0.43], [-0.12, -0.10, 0.10, 0.12], CAT, EMAS, tilt(pi / 2), garis=0.02, n=21)
    return c


# ============================================================ 3. malam The Hush datang
def senyap(m, T):
    """Jangkrik berbunyi, lalu mendadak diam. Lentera padam satu per satu."""
    hutan_malam(m, T, HT + V(0, 1, 0), 0.10)
    c = HT + V(0, 0, 0)
    bunyi = 1.0 if T < 40.30 else 0.0
    takut = ease(40.30, 40.5, T)
    m.rod(c + V(-1.7, 0.0, 0.1), c + V(1.8, 0.35, -0.1), 0.34, BAMBU, 1, 15)
    m.rod(c + V(-1.7, 0.0, 0.1), c + V(1.8, 0.35, -0.1), 0.37, 3, 0, 15)
    jangkrik(m, c + V(0.05, 0.52 - 0.06 * takut, 0), T, 0.62, 0.55 - 0.3 * takut, bunyi)
    for j in range(3):
        u = (2.6 * T + j / 3) % 1
        if bunyi:
            cincin(m, c + V(-0.1, 1.15, -0.1), 0.15 + 0.9 * u, 0.022 * (1 - u), tilt(pi / 2 - 0.2) @ roll(0.3))
    for j, x in enumerate((-4.6, 4.2, -9.5, 9.0)):                             # lentera yang padam
        lampion_(m, HT + V(x, 3.4, -9 - 1.5 * j), 1.3, T < 40.45 + 0.17 * j, ABU)
    asap_kaki(m, T, HT + V(0, 0, -11), 7 * ease(40.4, 41.5, T) + 0.1, 11, 3, 1.4) if T > 40.4 else None


BARISAN = np.array([[-3.2, 0, -7.6], [3.4, 0, -7.2], [-5.6, 0, -9.6], [5.9, 0, -9.0], [-1.6, 0, -10.4], [2.0, 0, -10.8], [-8.2, 0, -7.4], [8.6, 0, -7.2], [-4.2, 0, -12.6], [4.6, 0, -12.6], [-10.6, 0, -10.6], [10.8, 0, -10.8], [0.2, 0, -13.6], [-7.4, 0, -13.4], [7.8, 0, -13.8]])


def raja_datang(m, T):
    """The Hush keluar dari gelap, pasukan bayangannya bangkit dari tanah."""
    hutan_malam(m, T, HT + V(0, 4, -4), 0.10)
    z = kw(T, (41.4, -15.0), (43.9, -9.0), (47.4, -7.6))
    o = HT + V(0, 0, z)
    angkat = ease(43.9, 44.8, T)
    dengar = ease(43.15, 43.4, T) * (1 - ease(43.9, 44.2, T))
    hush(m, T, o, 0.0, 2.05, [V(-1.05 - 0.25 * angkat, 1.0 + 0.75 * angkat, 0.45), V(1.05 + 0.25 * angkat, 1.0 + 0.75 * angkat, 0.45)] if dengar < 0.05 else [V(-1.05, 1.0, 0.45), tuple(lerp(V(1.05, 1.0, 0.45), V(0.95, 2.75, 0.35), dengar))],
         noleh=0.20 * sin(1.4 * T) * (1 - angkat), tunduk=0.12, mata=1.1, bob=0.05 * sin(2 * T))
    asap_kaki(m, T, o, 2.6, 10, 1)
    muncul = 43.95 + 0.10 * np.arange(len(BARISAN))
    for j, p in enumerate(BARISAN):
        u = ease(muncul[j], muncul[j] + 0.7, T)
        if u > 0:
            bayangan(m, HT + p - V(0, 3.2 * (1 - u), 0), 0.06 * p[0] * -0.4, 4, 0.0, 1.05)
            if u < 1:
                asap(m, HT + p + V(0, 0.4, 0), 0.9 * (1 - 0.4 * u), 0.35 + 0.5 * u, 1, j)


def korban(m, T):
    """Penjaga berteriak; suaranya ditelan, lalu ia sendiri menjadi bayangan."""
    hutan_malam(m, T, HT + V(0, 3, 0), 0.12)
    o = HT + V(-1.7, 0, 0.8)
    n0 = len(m.v)
    u = ease(48.15, 49.05, T)
    k, H = tokoh(m, T, "ninjac", o, 1.05, [(-0.50, 2.35, 0.55), (0.50, 2.35, 0.55)], baju="buka", id="kb", lean=-0.18, feet=kuda_kuda(o, 1.05, 0.34, 0.1), rasa=dict(buka=0.95 * (1 - u), mata=1.45, alis=0.9, senyum=-0.2))
    jadi_bayang(m, n0, 0.0, u)
    h = hush(m, T, HT + V(2.3, 0, -0.6), BARAT + 0.45, 1.9, [V(-0.95, 1.9, 0.95), V(0.95, 1.6, 0.8)], buka=ease(47.4, 47.75, T), tunduk=0.28, lean=0.12)
    asap_kaki(m, T, HT + V(2.3, 0, -0.6), 2.2, 9, 4)
    tertelan(m, k + H @ V(0, -0.2, 0.55), h["mulut"], T - 47.45, 1.2, 1.5)
    bayangan(m, HT + BARISAN[:9] + V(0, 0, 1.5), 0.0, 4, 0.0)


LOMPAT = [(-6.0, 3.0, 0, 49.75), (5.6, 2.2, 1, 49.9), (-2.6, 1.0, 2, 50.05), (2.4, 0.2, 3, 50.2), (-8.0, 0.4, 1, 50.3), (8.2, -0.4, 0, 50.42)]


@lru_cache(None)
def _penerjun():
    r = []
    for j, (x, z, w, d) in enumerate(LOMPAT):                                  # jatuh, mendarat rendah, lari, lalu menerkam
        a = 51.00 + 0.10 * j
        z = z + 2.2
        jalur = [(d - 0.75, 1.35 * x, 13, z + 1.0, pi), (d - 0.35, 1.18 * x, 10.4, z + 0.8, pi), (d, x, 0, z, pi), (d + 0.16, x, 0, z - 0.1, pi), (a, 0.86 * x, 0, -1.6 - 0.2 * j, pi), (a + 0.30, 0.80 * x, 2.0, -3.2 - 0.2 * j, pi), (a + 0.58, 0.76 * x, 0, -4.6 - 0.2 * j, pi), (52.6, 0.76 * x, 0, -5.0 - 0.2 * j, pi)]
        r.append(Pelaku(jalur, [(d - 0.75, "udara"), (d - 0.10, "udara"), (d + 0.05, "jongkok"), (d + 0.16, "jongkok"), (d + 0.36, "lari"), (a - 0.12, "maju"), (a + 0.12, "a_atas"), (a + 0.36, "a_atas"), (a + 0.50, "t_atas"), (a + 0.62, "l_atas")], w))
    return r


def terjun(m, T):
    """Para ninja terjun dari pucuk bambu, mendarat, lalu menerkam barisan bayangan."""
    hutan_malam(m, T, HT + V(0, 4, 0), 0.14)
    t = T - 49.4
    p = BARISAN + V(0, 0, 0.4 + 1.55 * t)
    bayangan(m, HT + p, 0.0, 0, 0.0, 1.05)
    hush(m, T, HT + V(0, 0, -11), 0.0, 2.1, tunduk=0.1)
    for (x, z, w, d), k in zip(LOMPAT, _penerjun()):
        if T > d - 0.75:
            q, _, _ = k.gambar(m, T, HT)
            if T < d:
                m.rod(q + V(0, 2, 0.4), q + V(0, 2, 0.4) + V(0.05 * x, 3.4, 0.2), 0.05, PIJAR, 4, 5)
            debu(m, HT + V(x, 0, z + 2.2), T - d, 1.2, 6, 0.5, 0.25)
    daun_gugur(m, T, HT + V(0, 0, 1), 9, 46, HIJAU, 0.55, 11)


def lintasan(T, *k):
    return kw(T, *k)


SERANG1 = (52.45, 52.85, 53.20, 53.55, 53.95, 54.35)


@lru_cache(None)
def _duel_serang():
    """Tiga duel sekaligus: ninja sempurna, tetapi tiap tebasan lewat begitu saja."""
    N, B = 0, 1
    a = Duel([(52.0, 0.0, 1.0, 118, 3.0), (53.3, 0.3, 0.9, 82, 2.8), (54.9, -0.2, 0.7, 40, 3.0)],
             [(52.45, N, "kanan", "tembus"), (52.85, B, "sapu", "lompat"), (53.20, N, "atas", "tembus"), (53.55, B, "kiri", "hindar"), (53.95, N, "putar", "tembus"), (54.35, B, "tusuk", "mundur")], (0, None))
    b = Duel([(52.0, -4.4, -2.6, 60, 3.0), (54.9, -4.0, -2.0, 118, 3.0)],
             [(52.40, B, "atas", "condong"), (52.85, N, "kiri", "tembus"), (53.20, N, "kanan", "tembus"), (53.65, B, "kanan", "hindar"), (54.05, N, "tendang", "tembus"), (54.45, B, "putar", "mundur")], (1, None))
    c = Duel([(52.0, 4.6, -2.8, 128, 3.0), (54.9, 4.2, -2.2, 70, 3.0)],
             [(52.55, N, "sapu", "tembus"), (52.98, B, "tusuk", "condong"), (53.38, N, "tusuk", "tembus"), (53.80, B, "sapu", "lompat"), (54.25, N, "atas", "tembus"), (54.68, N, "kiri", "tembus")], (2, None))
    return a, b, c


def bilah(m, g, D, L=1.55):
    s = unit(np.cross(D, V(0.2, 0.3, 1)))
    segi(m, np.array([g - 0.055 * s, g + (L - 0.2) * D - 0.055 * s, g + L * D + 0.03 * s, g + 0.055 * s]), CAT, PERAK, 0.018)
    m.rod(g - 0.30 * D, g + 0.03 * D, 0.050, CAT, ARANG, 8)
    m.rod(g + 0.03 * D, g + 0.07 * D, 0.120, CAT, EMAS, 10)


def serang(m, T):
    """Ninja dan bayangan saling serang; setiap tebasan sempurna, setiap tebasan sia-sia."""
    hutan_malam(m, T, HT + V(0, 3, -1), 0.13)
    for k in _duel_serang():
        k.gambar(m, T, HT, 0.0, sabet)
    bayangan(m, HT + BARISAN[4:] + V(0, 0, 0.4), 0.0, 4, 0.0, 1.05)
    hush(m, T, HT + V(0, 0, -12.5), 0.0, 2.2, tunduk=0.1)


@lru_cache(None)
def _duel_atas():
    r = []
    for j, (x0, x1, y, z, t0, w) in enumerate(((-9, 7, 5.2, 1.5, 54.65, 1), (9, -7, 7.0, -0.5, 55.10, 0), (-8, 8, 4.2, 0.8, 55.65, 2), (8, -6, 6.0, 2.0, 56.10, 3))):
        a, b = (TIMUR, BARAT) if x1 > x0 else (BARAT, TIMUR)
        n = Pelaku([(t0 - 0.05, x0, y - 1.5, z, a, 0.0), (t0 + 0.20, lerp(x0, x1, 0.30), y + 1.0, z, a, 0.4), (t0 + 0.42, lerp(x0, x1, 0.55), y + 1.3, z, a, 2 * pi + 0.25), (t0 + 0.60, lerp(x0, x1, 0.75), y + 0.6, z, a, 2 * pi), (t0 + 0.92, x1, y - 2.2, z, a, 2 * pi)],
                   [(t0 - 0.05, "udara"), (t0 + 0.14, "gulung"), (t0 + 0.26, "gulung"), (t0 + 0.35, ("a_kanan", "a_atas", "a_kiri", "a_kanan")[j]), (t0 + 0.47, ("t_kanan", "t_atas", "t_kiri", "t_kanan")[j]), (t0 + 0.58, ("l_kanan", "l_atas", "l_kiri", "l_kanan")[j]), (t0 + 0.85, "udara")], w)
        xm, s = lerp(x0, x1, 0.62), np.sign(x0 - x1)
        q = Pelaku([(t0 - 0.35, xm - 4.2 * s, y - 2.6, z, b, 0.0), (t0 + 0.05, xm - 1.6 * s, y + 0.2, z, b, 0.0), (t0 + 0.42, xm - 0.1 * s, y - 0.2, z, b, 0.0), (t0 + 0.80, xm + 2.0 * s, y - 0.9, z, b, 0.5), (t0 + 1.25, xm + 4.6 * s, y - 5.0, z, b, 0.2)],
                   [(t0 - 0.35, "udara"), (t0 + 0.10, "a_atas"), (t0 + 0.30, "a_atas"), (t0 + 0.42, "t_atas"), (t0 + 0.56, "condong"), (t0 + 0.80, "udara")], None, 1.05)
        r.append((n, q, x0, x1, y, z, t0))
    return r


def serang_atas(m, T):
    """Dari pohon ke pohon: melompat, berguling di udara, menebas; bayangan balas menerkam."""
    hutan_malam(m, T, HT + V(0, 6, 0), 0.14)
    for j, (n, b, x0, x1, y, z, t0) in enumerate(_duel_atas()):
        s = np.sign(x1 - x0)
        if t0 - 0.05 < T < t0 + 0.92:
            q, _, _ = n.gambar(m, T, HT)
            u = (T - t0) / 0.75
            m.rod(q + V(0, 1.6, 0), q + V(-2.6 * s, 1.6 - 1.6 * cos(pi * u), 0), 0.045, PIJAR, 4, 5)
            c = HT + n.letak(t0 + 0.44)[:3]
            sabet(m, V(-2.0 * s, 1.2, 0), V(2.0 * s, -1.4, 0.3), c + V(0, 1.6, 0), t0 + 0.33, t0 + 0.47, T, 4, 0.5, 0.25)
        if t0 - 0.35 < T < t0 + 1.25:
            k, _, _ = b.gambar(m, T, HT)
            v = (T - t0 - 0.42) / 0.5
            if 0 < v < 1:
                asap(m, np.array([k + V(1.2 * v, 2.2, 0), k + V(-1.2 * v, 1.4, 0), k + V(0, 1.9 + v, 0.3)]), 0.55, 0.3 + 0.65 * v, 1, j)
    bayangan(m, HT + BARISAN + V(0, 0, 3), 0.0, 4, 0.0, 1.05)
    daun_gugur(m, T, HT + V(0, 2, 1), 8, 40, HIJAU, 0.5, 12)


PENAMPAR = Pelaku([(56.9, 0, 0, 0, -pi / 2), (57.4, 0, 0, 0, -pi / 2), (58.2, 0.10, 0, -0.10, -pi / 2), (58.95, 0.20, 0, -0.10, -pi / 2 - 0.2), (59.22, -0.45, 0, 0.0, -pi / 2 + 0.2), (60.2, -0.20, 0, 0, -pi / 2)],
                  [(56.9, "siaga2"), (57.5, "siaga"), (58.3, "kaget"), (58.70, "siaga"), (58.98, "a_kiri"), (59.08, "a_kiri"), (59.22, "t_kiri"), (59.36, "l_kiri"), (59.9, "siaga")], None, 1.15)


TEMBUS = 57.55


def tembus(m, T):
    """Pelan-pelan: bilahnya lewat seperti menembus asap, lalu ninja itu terlempar."""
    hutan_malam(m, T, HT + V(0, 3, 0), 0.14)
    u = kw(T, (56.95, 0.0), (57.35, 0.18), (58.75, 0.86), (59.0, 1.0), (61, 1.0))
    c = HT + V(0.9, 0, 0)
    balas = ease(59.05, 59.22, T)
    t = T - 59.22
    lempar = max(0.0, t)
    o = HT + V(-1.35, 0, 0.3) + V(-7.5 * ease(0, 0.7, t), max(0.0, 4.2 * lempar - 7.0 * lempar**2), 0)
    g = lerp(V(0.85, 2.05, 0.35), V(-0.55, 1.55, 1.05), u)
    D = unit(lerp(V(0.95, 0.35, 0.30), V(-0.60, 0.10, 0.95), u))
    A = rot(TIMUR)
    n0 = len(m.v)
    tokoh(m, T, "ninja", o, TIMUR, [tuple(g - 0.2 * D), tuple(g)], id="tb" + "x" * int(t > 0), lean=0.12 - 0.7 * ease(0, 0.3, t), feet=kuda_kuda(o, TIMUR, 0.36, 0.42) if t <= 0 else [(o + V(0.5, 0.5, -0.2), None), (o + V(0.7, 0.8, 0.2), None)], rasa=dict(mata=1.0 + 0.5 * ease(58.5, 58.9, T), marah=0.6 * (T < 58.6), alis=0.8 * ease(58.5, 58.9, T)))
    bilah(m, o + A @ g, A @ D, 1.9)
    if t > 0:                                                                  # terpental berputar
        Q, pus = roll(1.9 * ease(0, 0.75, t)), o + V(0, 1.6, 0)
        for i in range(n0, len(m.v)):
            v = m.v[i]
            v[:, :3] = (v[:, :3] - pus) @ Q.T + pus
            v[:, 3:6] = v[:, 3:6] @ Q.T
        m.contacts.clear()
    PENAMPAR.gambar(m, T, c)
    for i in range(7):
        v = np.clip((u - 0.25 - 0.06 * i) / 0.55, 0, 1)
        if 0 < v < 1:
            asap(m, c + V(0.2 - 0.3 * v, 1.4 + 0.22 * i, 0.5 - 1.6 * v), 0.34, 0.25 + 0.72 * v, 1, i)
    sabet(m, V(1.6, 0.8, 0.3), V(-1.9, 0.3, 0.6), c + V(0, 1.7, 0), 59.06, 59.22, T, 1, 0.55, 0.3)
    bayangan(m, HT + BARISAN[:8] + V(1.5, 0, 0.5), 0.0, 4, 0.0, 1.05)


RANTING = 62.06


@lru_cache(None)
def _duel_latar():
    """Di belakang Dru pertempuran masih berlangsung."""
    r = []
    J = (("kanan", "tembus"), ("sapu", "lompat"), ("atas", "tembus"), ("kiri", "hindar"), ("putar", "tembus"), ("tusuk", "condong"))
    for i, (x, z, s0, s1, w) in enumerate(((-2.6, -4.2, 70, 125, 0), (2.4, -4.8, 120, 60, 1), (5.4, -2.6, 60, 110, 2))):
        r.append(Duel([(60.0, x, z, s0, 3.0), (62.6, x + 0.4, z, s1, 3.0)], [(60.25 + 0.13 * i + 0.40 * n, n % 2, *J[(n + 2 * i) % 6]) for n in range(5)], (w, None)))
    return r


def menyelinap(m, T):
    """Dru mengendap-endap pergi. Lalu ranting itu."""
    hutan_malam(m, T, HT + V(0, 1, 5), 0.13)
    f = min(1.6 * (T - 60.1), 3.05)
    p0 = HT + V(-2.2, 0, 5.2)
    s = 0.72 * f
    o = p0 + V(s, 0, 0)
    t = T - RANTING
    beku = t > -0.12
    dru(m, T, o, TIMUR - 0.35, (-0.42, 2.35, 0.55), (0.42, 2.35, 0.55), (0.1, 1, -0.2), (-0.1, 1, -0.2), feet=[(q, None) for q, _ in tapak(p0, (1, 0, 0), s, 0.72, TIMUR, 0.12)], bob=0.02 + 0.05 * abs(sin(pi * f)), lean=0.14, turn=-0.5 * sin(2.2 * (T - 60.2)) * (not beku), rasa=dict(mata=1.0 + 0.5 * beku, alis=0.4 + 0.6 * beku, senyum=-0.25, lirik=(0.8 * sin(2.2 * (T - 60.2)) * (not beku), 0)))
    r = p0 + V(0.72 * 3.0 + 0.1, 0.06, 0.12)
    if t < 0:
        m.rod(r + V(-0.45, 0, -0.1), r + V(0.5, 0.05, 0.12), 0.045, CAT, BULU_TUA, 7)
    else:
        for d in (-1, 1):
            m.rod(r + V(0.02 * d, 0.25 * t, 0), r + V(0.5 * d, 0.35 + 0.6 * t, 0.1 * d), 0.045, CAT, BULU_TUA, 7)
    gema(m, r, t, 24, 1.1, 1.5, ke=m.eye)
    x = BARISAN[:10] + V(2, 0, -3)
    bayangan(m, HT + x[4:], 0.0, 4, 0.0, 1.05)
    for k in _duel_latar():
        k.gambar(m, T, HT, padat_ketuk(T - PADAT1), sabet)


PADAT1 = 62.42


@lru_cache(None)
def _duel_padat():
    a = Duel([(62.2, -0.6, 1.6, 100, 3.0), (64.3, -0.5, 1.5, 62, 2.7), (66.4, -0.4, 1.5, 50, 2.7)], [(62.62, 1, "kanan", "hindar"), (63.10, 0, "kiri", "tembus"), (63.62, 1, "sapu", "lompat"), (64.30, 0, "putar", "pecah")], (1, None), akhir=((65.0, "kaget"), (65.35, "kaget"), (65.62, "a_kanan"), (65.75, "a_kanan"), (65.88, "t_kanan"), (66.05, "l_kanan"), (66.3, "siaga")))
    b = Duel([(62.2, -4.6, -1.2, 70, 3.0), (66.4, -4.2, -1.0, 110, 3.0)], [(62.75, 0, "atas", "tembus"), (63.25, 1, "tusuk", "condong"), (63.80, 0, "kanan", "tangkis"), (64.75, 0, "tendang", "kena")], (0, None))
    c = Duel([(62.2, 4.2, -1.4, 120, 3.0), (66.4, 4.0, -1.2, 80, 3.0)], [(62.60, 1, "kiri", "hindar"), (63.15, 0, "sapu", "tembus"), (63.95, 1, "atas", "tangkis"), (65.15, 0, "tendang", "kena")], (2, None))
    return a, b, c


def membatu(m, T):
    """Gelombang bunyi ranting menyapu: sedetik penuh, semua bayangan menjadi padat."""
    hutan_malam(m, T, HT + V(0, 3, 2), 0.13 + 0.4 * denyut(PADAT1, PADAT1 + 0.4, T))
    R = 26 * (1 - (1 - np.clip((T - PADAT1) / 1.6, 0, 1)) ** 1.6)
    s0 = HT + V(0, 0, 8.0)
    for j in range(3):
        if 0 < R - 1.1 * j < 25:
            cincin(m, s0 + V(0, 0.15, 0), R - 1.1 * j, 0.20 * (1 - 0.25 * j), warna=0, n=81)
            cincin(m, s0 + V(0, 1.7, 0), R - 1.1 * j - 0.4, 0.08, warna=0, n=81)
    P = BARISAN + V(0, 0, 3.6)
    kena = lambda q: PADAT1 + 1.6 * (1 - (1 - np.minimum(np.linalg.norm((HT + q - s0) * V(1, 0, 1), axis=-1) / 26, 0.99)) ** (1 / 1.6))
    keras = lambda k: 0.5 + 0.499 * exp(-1.6 * (T - k)) if k < T < 65.75 else 0.0
    bayangan(m, HT + P, 0.0, np.where(np.arange(len(P)) % 3 == 0, 6, 4), np.array([keras(k) for k in kena(P)]), 1.05)
    for d, q in zip(_duel_padat(), (V(-0.6, 0, 1.6), V(-4.6, 0, -1.2), V(4.2, 0, -1.4))):
        letak = d.gambar(m, T, HT, keras(float(kena(q))), sabet)
        if T >= d.mati[1]:
            pasukan(m, T, [letak[1]], 0, 6, d.mati[1], 0.9, 71)
        for t0, i, jenis, balas in d.kejadian:                                 # kali ini pukulannya kena benda keras
            if balas in ("kena", "pecah"):
                benturan(m, letak[1] + V(0, 1.8, 0), T - t0, 72, 1.4)


def perintah(m, T):
    """Suzu mengerti lebih dulu."""
    hutan_malam(m, T, HT + V(0, 2.4, 7), 0.13)
    d, s = HT + V(-1.0, 0, 6.2), HT + V(0.95, 0, 6.6)
    b = bicara(T) if T < 67.9 or 69.1 < T < 70.85 else 0.0
    toleh = ease(69.0, 69.25, T)
    tj = ease(69.95, 70.15, T)
    tokoh(m, T, "suzu", s, lerp(0.15, BARAT + 0.55, 0.3 + 0.6 * toleh), [(-0.35, 1.5, 0.4), tuple(lerp(V(0.35, 1.5, 0.4), V(0.25, 2.15, 1.0), tj))], skala=0.72, id="sz6", nod=-0.18 * toleh, rasa=dict(buka=b, mata=0.85 + 0.3 * tj, marah=0.45, senyum=0.35 * tj - 0.1))
    dru(m, T, d, 0.30, (-0.50, 1.40, 0.45), (0.50, 1.40, 0.45), (0.2, 0.4, 1), (-0.2, 0.4, 1), turn=0.45, nod=0.12, rasa=dict(mata=1.25 - 0.2 * tj, alis=0.6, senyum=-0.1 + 0.6 * ease(70.3, 70.8, T), lirik=(0.6, -0.4)))
    bayangan(m, HT + BARISAN[:12] + V(0, 0, 2 + 0.6 * (T - 66)), 0.0, np.floor(4 * (0.7 * T + np.arange(12) * 0.3)).astype(int) % 4, 0.0, 1.05)
    ninja2(m, HT + np.array([[-4.5, 0, 2.5], [4.6, 0, 2.2], [0.3, 0, 1.6]]), pi, 4, [0, 1, 2])


def akhirnya(m, T):
    """Akhirnya, sesuatu yang memang keahliannya."""
    hutan_malam(m, T, HT + V(0, 2.4, 3), 0.14)
    o = HT + V(0, 0, 1.6)
    r = ease(71.05, 71.35, T) * 0.35 - ease(71.35, 71.65, T) * 0.70 + ease(71.65, 71.85, T) * 0.35
    a = 22 * (T - 71.6)
    w = ease(71.55, 71.75, T) * (1 - ease(72.55, 72.8, T))
    putar_ = lambda s: tuple(lerp(V(-0.2 * s, 0.7, 0.7), V(s * sin(a), cos(a), 0.1), w))
    dru(m, T, o, 0.0, (-0.66, 1.75, 0.50), (0.66, 1.75, 0.50), putar_(-1), putar_(1), bank=0.0, turn=r, lean=0.04, feet=kuda_kuda(o, 0, 0.44, 0.05), bob=-0.06, rasa=dict(mata=0.95, marah=0.35, senyum=0.85 * ease(70.95, 71.3, T), alis=0.2, buka=0.0))
    bayangan(m, HT + BARISAN[:13] + V(0, 0, 1.5), 0.0, 4, 0.0, 1.05)


# ------------------------------------------------------------ pertempuran berirama
TB = 73.55 + 0.50 * np.arange(18)                                              # ketukan bas
TS = np.sort(np.concatenate((TB, TB[:-1] + 0.25)))                             # stik


def irama(m, T, c, skala=1.0):
    for q in TB:
        if 0 <= T - q < 0.9:
            gema(m, c, T - q, 24 * skala, 0.75, 1.15 * skala, lapis=2)


def lalu_ketuk(T):
    j = np.searchsorted(TB, T, "right") - 1
    return T - TB[j] if j >= 0 else 9.0


def sinar_ketuk(T):
    return 0.13 + 0.28 * exp(-7 * lalu_ketuk(T))


@lru_cache(None)
def _duel_ketuk():
    """Tiap bunyi drum membuat bayangan padat, dan tepat saat itulah para ninja menghantam."""
    a = Duel([(73.2, -4.0, -5.4, 80, 3.0), (75.8, -3.2, -5.0, 120, 3.0)], [(73.75, 1, "atas", "condong"), (74.05, 0, "kanan", "tangkis"), (74.55, 0, "putar", "pecah")], (0, None))
    b = Duel([(73.2, 2.6, -6.0, 110, 3.0), (75.8, 2.0, -5.4, 62, 3.0)], [(73.62, 0, "kiri", "tembus"), (74.05, 1, "kanan", "tangkis"), (74.50, 1, "sapu", "lompat"), (75.05, 0, "atas", "pecah")], (1, None))
    c = Duel([(73.2, -7.0, -7.4, 60, 3.0), (75.8, -5.4, -6.8, 100, 3.0)], [(73.90, 1, "kiri", "hindar"), (74.55, 0, "kanan", "tangkis"), (75.05, 1, "atas", "condong"), (75.55, 0, "tendang", "pecah")], (2, None))
    d = Duel([(73.2, 6.2, -7.2, 120, 3.0), (75.8, 5.0, -6.2, 80, 3.0)], [(73.80, 1, "tusuk", "mundur"), (74.55, 0, "sapu", "tangkis"), (75.02, 1, "kanan", "hindar"), (75.55, 0, "putar", "pecah")], (3, None))
    return a, b, c, d


def genderang_bambu(m, T):
    """Dru menabuh tunggul bambu raksasa."""
    c = HT + V(0.0, 0, 0.0)
    hutan_malam(m, T, HT + V(0, 3, 0), sinar_ketuk(T))
    a, b, lalu = pukul(T, TS)
    o = HT + V(-1.1, 0, -2.9)
    k1, k2, d1, d2 = gendang((a, b), 1.55, 0.95, 0.62)
    dru(m, T, o, 0.0, k1, k2, d1, d2, feet=kuda_kuda(o, 0, 0.42 + 0.06 * sin(2 * pi * T), 0.05), lean=0.12, **goyang(T, a, b, lalu), rasa=dict(mata=1.0, marah=0.4, senyum=0.8, buka=0.35 * exp(-5 * lalu_ketuk(T))))
    for x, z, r, h_ in ((-2.5, -1.6, 1.15, 1.05), (0.3, -1.6, 1.05, 1.15)):
        tunggul(m, HT + V(x, 0, z), r, h_, x)
    irama(m, T, HT + V(-1.0, 0.2, -1.2))
    P = BARISAN[4:] * V(0.85, 1, 0.75) + V(-0.6, 0, -2.6) + V(0, 0, 0.7 * (T - 73.3))
    bayangan(m, HT + P, 0.0, 4, padat_ketuk(lalu_ketuk(T)), 1.05)
    for d in _duel_ketuk():
        letak = d.gambar(m, T, HT, padat_ketuk(lalu_ketuk(T)), sabet)
        if T >= d.mati[1]:
            pasukan(m, T, [letak[1]], 0, 6, d.mati[1], 0.9, 80 + int(10 * d.mati[1]) % 97, 1.05)


PUTAR_S = TB[4:9]


SUDUT_S = (2.2, 4.97, 8.0, 10.4)
MATI_S = tuple(float(q) for q in TB[5:9])
#            detik rel, kaki kiri,        kaki kanan,        tangan kiri,      tangan kanan,     condong, tinggi, putar, turun
JURUS = (((-.30, -.20, 0, .25, .22, 0, -.25, -.45, 1.75, .45, .50, 1.65, .40, .10, 0, 0, -.12), (-.12, -.24, 0, -.10, .20, .85, .25, -.70, 1.90, .10, .60, 1.90, .10, -.10, 0, 0, 0), (.02, -.20, 0, -.10, .10, 2.35, 1.55, -.95, 1.95, -.35, .80, 1.75, -.40, -.62, .10, 0, .05), (.14, -.22, 0, -.06, .22, .70, .55, -.65, 1.80, .30, .60, 1.70, .20, -.10, 0, 0, 0)),
         ((-.26, -.40, 0, .35, .40, 0, -.35, -.30, 1.10, .60, .70, 1.20, .30, .60, 0, 0, -.45), (-.10, -.20, .55, .20, .24, .15, -.20, -.90, 2.10, .20, .90, 2.10, .10, .10, .45, 3.6, 0), (.02, -.10, 2.05, 1.60, .22, .45, -.35, -1.00, 2.00, .20, 1.00, 1.90, -.30, -.45, .70, 6.28, 0), (.15, -.24, .10, .45, .24, 0, -.30, -.60, 1.70, .40, .60, 1.70, .30, .05, .05, 6.28, -.10)),
         ((-.28, -.36, 0, .15, .36, 0, -.15, -.50, .90, .40, .50, .90, .40, .55, 0, 6.28, -.50), (-.10, -.20, .90, .30, .20, .95, .30, -.70, 2.40, .10, .70, 2.40, .10, .10, .95, 6.28, 0), (.02, -.16, 1.75, 1.60, .16, 1.85, 1.60, -.95, 2.05, -.40, .95, 2.05, -.40, -.70, 1.00, 6.28, 0), (.17, -.34, .05, .20, .34, 0, -.20, -.70, 1.10, .50, .70, 1.10, .50, .40, .0, 6.28, -.40)),
         ((-.24, -.40, 0, .45, .40, 0, -.45, -.50, 1.70, .55, .75, 1.75, -.35, .05, 0, 6.28, -.25), (-.08, -.40, 0, .30, .40, 0, -.55, -.55, 1.75, .40, .72, 1.85, -.45, -.10, 0, 6.28, -.20), (.02, -.46, 0, .85, .42, 0, -.75, -.70, 1.60, -.25, .10, 1.95, 1.30, .40, 0, 6.28, -.38), (.10, -.46, 0, .85, .42, 0, -.75, -.70, 1.60, -.25, .10, 1.95, 1.25, .36, 0, 6.28, -.36)))


@lru_cache(None)
def _musuh_suzu():
    r = []
    for j, (a, q) in enumerate(zip(SUDUT_S, MATI_S)):                          # mengepung, mengangkat pedang, menyerbu, lalu dihantam
        h = lambda t, R, da=0.0: (t, R * sin(a + da), 0, R * cos(a + da), a + da + pi)
        x = ("atas", "kanan", "tusuk", "kiri")[j]
        r.append(Pelaku([h(75.4, 3.9, 0.15), h(q - 0.50, 3.5, 0.05), h(q - 0.28, 3.5), h(q - 0.10, 2.3), h(q, 2.15), h(q + 0.1, 2.15)], [(75.4, "siaga"), (q - 0.60, "siaga2"), (q - 0.34, "a_" + x), (q - 0.22, "a_" + x), (q - 0.09, "t_" + x), (q, "l_" + x)], None, 1.0))
    return r


def suzu_menari(m, T):
    """Suzu bertarung tangan kosong: tendangan tinggi, tendangan putar, tendangan ganda, dorongan telapak."""
    c = HT + V(0, 0, 1.0)
    hutan_malam(m, T, c + V(0, 2, 0), sinar_ketuk(T))
    irama(m, T, HT + V(0, 0.2, -3.5))
    for j, (k, q) in enumerate(zip(_musuh_suzu(), MATI_S)):
        if T < q:
            k.gambar(m, T, c, padat_ketuk(lalu_ketuk(T)))
        else:
            p = k.letak(q)[:3]
            pasukan(m, T, [c + p], 0, 6, q, 0.9, 100 + j, 1.0, None, [unit(p) * 9 + V(0, 2.5, 0)])
            benturan(m, c + 0.8 * p + V(0, 1.9, 0), T - q, 110 + j, 1.3)
    kunci = [(q + v[0], *v[1:]) for q, J in zip(MATI_S, JURUS) for v in J]
    x = kw(T, (75.3, *JURUS[0][0][1:]), *kunci)
    ia = [(75.3, SUDUT_S[0] - 0.9, 0.2)]
    for a, q in zip(SUDUT_S, MATI_S):
        ia += [(q - 0.24, a - 0.10, 0.35), (q, a, 0.95), (q + 0.10, a, 0.95)]
    k, R = kw(T, *ia)
    o = c + V(R * sin(k), x[13], R * cos(k))
    yaw = k + x[14]
    A = rot(yaw)
    tokoh(m, T, "suzu", o, yaw, [tuple(x[6:9]), tuple(x[9:12])], skala=0.72, id="sz7", lean=x[12], bob=x[15], feet=[(o + A @ x[0:3], None), (o + A @ x[3:6], None)], rasa=dict(mata=0.9, marah=0.65, senyum=0.35))
    for q, a in zip(MATI_S, SUDUT_S):
        sabet(m, rot(a) @ V(-2.2, -0.2, 0.6), rot(a) @ V(1.8, 0.5, 1.9), c + V(0, 1.6, 0), q - 0.11, q + 0.02, T, 3, 0.5, 0.25)
    bayangan(m, HT + BARISAN + V(0, 0, 0.5), 0.0, 4, padat_ketuk(lalu_ketuk(T)), 1.05)


@lru_cache(None)
def _penyapu():
    """Tiga ninja melesat; tiap ketukan satu tebasan lain: rendah, melompat berputar, dari atas."""
    r, X = [], lambda t: -11 + 9.5 * (t - 77.6)
    pola = (("kanan", "kiri", "atas", "kanan", "kiri"), ("putar", "sapu", "kanan", "putar", "sapu"), ("kiri", "atas", "putar", "sapu", "atas"))
    for j, (dx, dz) in enumerate(((0.6, 0.0), (-1.2, -2.3), (-1.5, 2.3))):
        jalur, sikap, put = [(77.3, X(77.3) + dx, 0, dz, TIMUR, 0.0)], [(77.3, "lari")], 0.0
        for n, q in enumerate(TB[8:13]):
            x = pola[j][n]
            y = 1.25 if x in ("putar", "atas") else 0.0
            y0 = 2 * pi if x == "putar" else 0.0
            jalur += [(q - 0.20, X(q - 0.20) + dx, 0, dz, TIMUR - put, 0.0), (q - 0.04, X(q - 0.04) + dx, y, dz, TIMUR - put - 0.6 * y0, 0.0), (q + 0.14, X(q + 0.14) + dx, 0, dz, TIMUR - put - y0, 0.0)]
            put += y0
            x = "kanan" if x == "putar" else x
            sikap += [(q - 0.17, "a_" + x), (q - 0.09, "a_" + x), (q + 0.02, "t_" + x), (q + 0.12, "l_" + x), (q + 0.24, "lari")]
        r.append(Pelaku(jalur, sikap, j))
    return r


@lru_cache(None)
def _korban_sapu():
    X = lambda t: -11 + 9.5 * (t - 77.6)
    r = []
    for j, q in enumerate(float(TB[9 + i // 2]) for i in range(8)):
        z, d = (-1.3, 1.3)[j % 2], ("atas", "kanan", "tusuk", "kiri", "sapu")[(3 * j) % 5]
        r.append((q, Pelaku([(q - 1.6, X(q) + 4.4, 0, 1.5 * z, BARAT), (q - 0.45, X(q) + 3.2, 0, z, BARAT), (q - 0.05, X(q) + 1.7, 0, z, BARAT), (q + 0.1, X(q) + 1.6, 0, z, BARAT)], [(q - 1.6, "siaga"), (q - 0.75, "maju"), (q - 0.34, "a_" + d), (q - 0.20, "a_" + d), (q - 0.05, "t_" + d), (q + 0.1, "l_" + d)], None, 1.05)))
    return r


def rantai(m, T):
    """Tiga ninja menyapu barisan, ketukan demi ketukan, kamera berlari bersama."""
    x = lambda t: -11 + 9.5 * (t - 77.6)
    c = HT + V(x(T), 0, 0)
    hutan_malam(m, T, c + V(0, 2, 0), sinar_ketuk(T))
    irama(m, T, HT + V(-6, 0.2, 3.0))
    pd = padat_ketuk(lalu_ketuk(T))
    for j, (q, k) in enumerate(_korban_sapu()):
        if T < q:
            k.gambar(m, T, HT, pd)
        else:
            p = HT + k.letak(q)[:3]
            pasukan(m, T, [p], 0, 6, q, 0.9, 120 + j, 1.05, None, [V(7, 3, 0)])
            benturan(m, p + V(0, 1.8, 0), T - q, 130 + j, 1.1)
    for k in _penyapu():
        k.gambar(m, T, HT)
    for n, q in enumerate(TB[9:13]):
        for i in (-1, 1):
            sabet(m, V(-0.5, 1.3 * (-1) ** n, 2.2 * i), V(1.6, -1.0 * (-1) ** n, -2.2 * i), HT + V(x(q) + 1.2, 1.7, 0), q - 0.10, q + 0.02, T, 3, 0.45, 0.25)
    bayangan(m, HT + BARISAN * V(1.2, 1, 1) + V(0, 0, 2), 0.0, 4, pd, 1.05)


HENTAK = TB[16]


#           detik, tangan kiri, tangan kanan, hadap, geser, langkah, puntir, turun
LAGA_DRU = ((79.55, -.60, 1.5, .6, .60, 1.5, .6, 0, 0, 0, 0, 0), (79.78, -.75, 2.3, .1, -.10, 2.4, .5, -.35, -.10, .6, .75, -.18), (79.94, -.80, 2.5, -.1, -.20, 2.5, .3, -.45, -.15, .8, .90, -.22), (80.07, -.30, 1.7, .9, 1.15, 1.75, .60, .75, .45, 1.0, -.60, -.30), (80.18, -.40, 1.6, .8, 1.10, 1.6, .30, .85, .45, 1.0, -.80, -.24),
            (80.33, -.05, 2.3, .5, .85, 2.3, .1, .45, .10, -.5, -.80, -.20), (80.44, .10, 2.4, .3, .80, 2.5, -.1, .50, .05, -.7, -.90, -.22), (80.57, -1.15, 1.8, .60, .30, 1.7, .9, -.80, -.45, -1.0, .65, -.32), (80.68, -1.05, 1.6, .30, .40, 1.6, .8, -.70, -.35, -.8, .70, -.30), (80.80, -.62, 1.2, .55, .62, 1.2, .55, 0, 0, 0, 0, -.30))


@lru_cache(None)
def _penyerang_dru():
    r = []
    for q, d, x in ((float(TB[13]), 1, "atas"), (float(TB[14]), -1, "kanan")):
        r.append((q, d, Pelaku([(79.4, 6.2 * d, 0, -1.5, -pi / 2 * d), (q - 0.32, 3.4 * d, 0, 0.3, -pi / 2 * d), (q - 0.05, 2.1 * d, 0, 0.7, -pi / 2 * d), (q + 0.1, 2.0 * d, 0, 0.7, -pi / 2 * d)], [(79.4, "maju"), (q - 0.45, "maju"), (q - 0.30, "a_" + x), (q - 0.17, "a_" + x), (q - 0.02, "t_" + x), (q + 0.1, "l_" + x)], None, 1.05)))
    return r


def hentakan(m, T):
    """Dru melompat dan menghentak: satu gelombang besar, seluruh barisan pecah."""
    hutan_malam(m, T, HT + V(0, 3, 0), sinar_ketuk(T) + 0.6 * exp(-3 * max(0, T - HENTAK)) * (T > HENTAK))
    u = np.clip((T - 80.75) / (HENTAK - 80.75), 0, 1)
    y = 4.6 * 4 * u * (1 - u) if T < HENTAK else 0.0
    o = HT + V(0, y, 0.5)
    mendarat = ease(HENTAK, HENTAK + 0.08, T)
    for q in TB[12:16]:
        gema(m, HT + V(0, 0.1, 0.5), T - q, 12, 0.6, 0.9, lapis=2)
    a, b, _ = pukul(T, TB)
    siap = 1 - mendarat
    angk = ease(80.7, 80.95, T)
    kiri, kanan = lerp(V(-0.62, 1.6 + 0.7 * (1 - a), 0.6), lerp(V(-0.62, 1.05, 0.65), V(-0.90, 2.95, -0.05), siap), angk), lerp(V(0.62, 1.6 + 0.7 * (1 - b), 0.6), lerp(V(0.62, 1.05, 0.65), V(0.90, 2.95, -0.05), siap), angk)
    kaki = [(o + V(-0.42, 0.25 + 0.2 * u, -0.35), None), (o + V(0.42, 0.65, 0.30), None)] if y > 0.05 else kuda_kuda(o * V(1, 0, 1), 0, 0.50, 0.0)
    v = kw(T, *LAGA_DRU)                                                       # menyapu dua penyerang dengan stik
    lagi = 1 - angk
    if y > 0.05:
        yaw = 2 * pi * ease(0.1, 0.85, u)
        kaki = [(o + rot(yaw) @ (q - o), None) for q, _ in kaki]
    else:
        yaw = v[6] * lagi if T < HENTAK else 0.0
        o = o + V(v[7], 0, 0) * lagi if T < HENTAK else o
        if T < 80.75:
            kiri, kanan = lerp(kiri, v[0:3], lagi), lerp(kanan, v[3:6], lagi)
            lw = v[8] * lagi
            kaki = [(o + rot(yaw) @ V(-0.50, 0, 0.42 * lw), None), (o + rot(yaw) @ V(0.50, 0, -0.42 * lw), None)]
    dru(m, T, o, yaw, tuple(kiri), tuple(kanan), (0.1, 0.3 - 0.9 * mendarat, 1), (-0.1, 0.3 - 0.9 * mendarat, 1), nyala_=float(T > HENTAK - 0.4), feet=kaki, turn=(v[9] * lagi if T < 80.75 else 0.0), lean=0.14 * lagi * (T < 80.75), bob=(v[10] * lagi if T < 80.75 else 0.0) - 0.55 * mendarat * (1 - ease(HENTAK + 0.25, HENTAK + 0.6, T)), rasa=dict(mata=1.1, marah=0.6, senyum=0.7, buka=0.8 * (u > 0.5) * (T < HENTAK + 0.35)))
    for j in range(3):
        gema(m, HT + V(0, 0.1, 0.5), T - HENTAK - 0.09 * j, 30, 1.1, 1.8)
    debu(m, HT + V(0, 0, 0.5), T - HENTAK, 4.5, 14, 0.9)
    for q, sisi, k in _penyerang_dru():
        if T < q:
            k.gambar(m, T, HT, padat_ketuk(lalu_ketuk(T)))
        else:
            c = HT + k.letak(q)[:3]
            pasukan(m, T, [c], 0, 6, q, 0.9, 90 + int(sisi), 1.05, None, [V(8 * sisi, 3.5, 0)])
            benturan(m, c + V(-0.4 * sisi, 1.9, 0), T - q, 95, 1.5)
            sabet(m, V(-1.6 * sisi, 0.6, 1.4), V(1.9 * sisi, 0.2, 0.6), HT + V(0, 1.7, 0.5), q - 0.10, q + 0.03, T, 3, 0.45, 0.24)
    r = cincin_letak(26, 5.2, 14.5, 44)
    r = r[(r[:, 2] < 6)]
    mati = HENTAK + 0.012 * np.linalg.norm(r, axis=1) * 2.2
    pd = padat_ketuk(lalu_ketuk(T)) if T < HENTAK - 0.02 else 0.95
    pasukan(m, T, HT + r * (1.55 - 0.29 * (min(T, HENTAK) - 79.6)), np.arctan2(-r[:, 0], -r[:, 2]), np.floor(4 * (1.6 * T + np.arange(len(r)) * 0.3)).astype(int) % 4, mati, pd, 140, 1.05, None, r * 0.9 + V(0, 2.5, 0))


# ============================================================ 4. suara yang ditelan
def telan(m, T):
    """The Hush membuka mulut; semua cincin emas berbelok masuk ke dalamnya."""
    buka = ease(83.45, 84.1, T)
    hutan_malam(m, T, HT + V(0, 3, 0), 0.16 * (1 - 0.6 * ease(84.4, 85.0, T)))
    o = HT + V(-0.95, 0, 3.4)
    raja = HT + V(1.6, 0, -6.5)
    sorak = 1 - ease(83.0, 83.4, T)
    dru(m, T, o, 2.75, (-0.75, 1.5 + 1.2 * sorak * (0.8 + 0.2 * sin(12 * T)), 0.35), (0.75, 1.5 + 1.2 * sorak * (0.8 + 0.2 * cos(12 * T)), 0.35), (-0.2, 0.9, 0.3), (0.2, 0.9, 0.3), turn=-0.2, rasa=dict(mata=1.3, senyum=0.6))
    h = hush(m, T, raja, -0.18, 2.5, [V(-1.35, 1.7, 0.85), V(1.35, 1.7, 0.85)], buka=buka * (0.92 + 0.08 * sin(30 * T)), lean=0.10 * buka, tunduk=0.10, mata=1.2)
    asap_kaki(m, T, raja, 3.0, 10, 5)
    for j, (x, z, y) in enumerate(((-1.6, 4.2, 1.2), (-6.0, 1.5, 1.6), (5.2, 2.5, 1.4), (0.5, 1.0, 0.5))):
        a = HT + V(x, y, z)
        t = T - 83.9 - 0.12 * j
        if t < 0:
            u = (1.4 * T + 0.3 * j) % 1
            cincin(m, a * V(1, 0, 1) + V(0, 0.15, 0), 0.5 + 4.5 * u, 0.11 * (1 - u))
        else:
            tertelan(m, a, h["mulut"], t, 0.75, 1.9, 5)
    ninja2(m, HT + np.array([[-5.2, 0, 0.8], [5.8, 0, 1.4], [3.4, 0, 3.4], [-3.8, 0, 3.0]]), [2.6, -2.6, 3.0, 3.0], 4, [0, 1, 2, 3])


BISU = (85.98, 87.95)


def bisu(m, T):
    """Hentakan tanpa bunyi, teriakan tanpa bunyi."""
    hutan_malam(m, T, HT + V(0, 2.4, 5), 0.07)
    o = HT + V(0, 0, 4.6)
    a = ease(85.5, 85.8, T) * (1 - ease(85.85, BISU[0], T))
    teriak = ease(87.45, 87.7, T) * (1 - ease(88.3, 88.6, T))
    ulang = denyut(86.65, 86.95, T) + denyut(87.0, 87.3, T)
    cek = ease(86.1, 86.4, T) * (1 - ease(87.3, 87.5, T))
    dru(m, T, o, 0.0, (-0.66 - 0.35 * teriak, 1.5 + 0.35 * a - 0.2 * teriak, 0.42 - 0.3 * teriak), (0.66 + 0.35 * teriak, 1.5 + 0.35 * a - 0.2 * teriak, 0.42 - 0.3 * teriak), (0.1, 0.2, 1), (-0.1, 0.2, 1), lean=0.16 * teriak, nod=0.30 * cek - 0.22 * teriak,
        feet=[(o + V(-0.22, 0, 0), None), (o + V(0.26, 0.85 * a + 0.30 * ulang, 0.30 * a), None)], rasa=dict(buka=1.0 * teriak, mata=1.15 + 0.3 * cek - 0.75 * teriak, alis=0.6 * cek, sedih=0.6 * (1 - teriak), senyum=-0.35, marah=0.3 * teriak, lirik=(0, -0.7 * cek)))
    for q in (BISU[0], 86.95, 87.3):
        debur(m, o + V(0.26, 0, 0.2), T - q, 0.7, 5, 0.5, 0.25, 0.05)
    hush(m, T, HT + V(3.4, 0, -6.0), -0.30, 2.5, [V(-1.2, 1.5, 0.7), V(1.2, 1.5, 0.7)], buka=0.55 + 0.1 * sin(7 * T), tunduk=0.12, mata=0.8)
    bayangan(m, HT + BARISAN[:10] + V(0, 0, 0.5), 0.0, 4, 0.0, 1.05)


def tumbuh(m, T):
    """Semakin banyak suara ditelan, semakin tinggi ia."""
    hutan_malam(m, T, HT + V(0, 2, 6), 0.09)
    s = kw(T, (89.4, 2.5), (90.3, 3.0), (91.1, 5.6), (91.9, 10.5), (92.9, 15.0)) + 0.15 * sin(9 * T)
    raja = HT + V(0.5, 0, kw(T, (89.4, -9.0), (91.0, -13.0), (92.9, -24.0)))
    h = hush(m, T, raja, 0.0, s, [V(-1.35, 1.35 + 0.25 * sin(2 * T), 0.6), V(1.35, 1.35 + 0.25 * cos(2 * T), 0.6)], buka=0.95, tunduk=0.10, mata=1.2, lean=0.06)
    asap_kaki(m, T, raja, 1.3 * s, 14, 6, 0.5 * s)
    for j in range(4):
        a = 1.6 * j + 0.4
        tertelan(m, HT + V(14 * sin(a), 1.5, 9 * cos(a) - 4), h["mulut"], (T - 89.6 - 0.2 * j), 1.0, 1.7, 4)
    d = HT + V(-1.0, 0, 6.0)
    dru(m, T, d, pi + 0.15, (-0.60, 1.35, 0.35), (0.60, 1.35, 0.35), (0.1, -0.2, 1), (-0.1, -0.2, 1), nod=-0.45 * ease(90.2, 91.8, T), lean=-0.08, rasa=dict(mata=1.4))
    tokoh(m, T, "suzu", HT + V(1.1, 0, 6.3), pi - 0.15, [(-0.40, 1.35, 0.3), (0.40, 1.35, 0.3)], skala=0.72, id="sz8", nod=-0.45 * ease(90.2, 91.8, T), rasa=dict(mata=1.0))
    ninja2(m, HT + np.array([[-4.0, 0, 3.0], [4.4, 0, 2.6], [-5.8, 0, 5.0]]), pi, 4, [0, 1, 2])


SATU2 = (93.0, 93.75, 94.35)


def jadi_asap(m, T):
    """Satu per satu temannya berubah."""
    hutan_malam(m, T, HT + V(0, 2.4, 3), 0.08)
    for j, (x, z, n_) in enumerate(((-2.7, 0.6, "ninja"), (0.1, -0.5, "ninjab"), (2.8, 0.6, "ninjac"))):
        o = HT + V(x, 0, z + 2)
        n0 = len(m.v)
        u = ease(SATU2[j], SATU2[j] + 0.75, T)
        k, H = tokoh(m, T, n_, o, 0.12 * (1 - j), [(-0.42, 1.55 + 0.9 * u * (1 - u) * 4 * 0.5, 0.45), (0.42, 1.55 + 0.9 * u * (1 - u) * 2, 0.45)], id=f"ja{j}", feet=kuda_kuda(o, 0, 0.3, 0.1), nod=-0.1 * u, rasa=dict(mata=1.35, alis=0.8, sedih=0.7))
        jadi_bayang(m, n0, 0.0, u)
        if 0.02 < u < 0.98:
            tertelan(m, k, HT + V(6, 22, -20), T - SATU2[j], 1.0, 0.8, 3)
        if u > 0.9:
            for d in (-1, 1):
                bola(m, k + H @ V(0.15 * d, 0.02, 0.50), V(0.085, 0.035, 0.04), MATA, H @ roll(0.25 * d), 0, 2, 9, 6)
    asap_kaki(m, T, HT + V(0, 0, -1.5), 3.6, 11, 7, 0.4)
    bayangan(m, HT + BARISAN + V(0, 0, 2), 0.0, 4, 0.0, 1.05)


SUZU_HILANG = 95.95


def suzu_hilang(m, T):
    """Bahkan Master Suzu. Isyarat terakhirnya: menunjuk ke puncak."""
    hutan_malam(m, T, HT + V(0, 2.2, 6), 0.09)
    s, d = HT + V(0.95, 0, 5.8), HT + V(-1.05, 0, 5.6)
    n0 = len(m.v)
    u = ease(SUZU_HILANG, SUZU_HILANG + 1.05, T)
    tj = ease(95.25, 95.5, T)
    k, H = tokoh(m, T, "suzu", s, BARAT + 0.75, [(-0.35, 1.35, 0.35), tuple(lerp(V(0.35, 1.45, 0.4), V(0.75, 3.0, 0.15), tj))], skala=0.72, id="sz9", nod=-0.16, rasa=dict(mata=1.0, marah=0.15, sedih=0.5, senyum=0.12))
    jadi_bayang(m, n0, 0.0, u * 0.80 if u < 1 else 1.0)
    if 0.02 < u < 0.98:
        tertelan(m, k, HT + V(5, 20, -16), T - SUZU_HILANG, 1.1, 0.7, 3)
    raih = ease(96.0, 96.35, T)
    dru(m, T, d, TIMUR - 0.55, (-0.50, 1.40, 0.45), tuple(lerp(V(0.50, 1.40, 0.45), V(0.25, 1.75, 1.05), raih)), (0.2, 0.3, 1), (-0.1, 0.3, 1), nod=0.18, lean=0.10 * raih, rasa=dict(mata=1.35, alis=0.7, sedih=0.9, senyum=-0.5, buka=0.25 * raih))
    asap_kaki(m, T, s, 1.4 * u + 0.05, 8, 8)
    bayangan(m, HT + BARISAN[:12] + V(0, 0, 3.5), 0.0, 4, 0.0, 1.05)


def tekad(m, T):
    """Hanya satu benda yang lebih berisik darinya."""
    hutan_malam(m, T, HT + V(0, 2.5, 6), 0.11)
    o = HT + V(0, 0, 5.4)
    g = ease(98.75, 99.0, T)
    lihat = ease(97.35, 97.7, T) * (1 - ease(98.7, 98.95, T))
    lari = ease(99.85, 100.2, T)
    dru(m, T, o + V(1.8 * lari, 0, 0.2 * lari), 0.15 + 1.1 * lari, tuple(lerp(V(-0.55, 1.35, 0.42), V(-0.36, 1.80, 0.62), g)), tuple(lerp(V(0.55, 1.35, 0.42), V(0.36, 1.80, 0.62), g)), tuple(lerp(V(0.1, 0.0, 1), V(0.35, 0.95, 0.1), g)), tuple(lerp(V(-0.1, 0.0, 1), V(-0.35, 0.95, 0.1), g)),
        nod=-0.34 * lihat + 0.08 * g, turn=0.35 * lihat, lean=0.18 * lari, rasa=dict(mata=1.2 - 0.25 * g, marah=0.85 * g, alis=0.6 * lihat, sedih=0.4 * (1 - g), senyum=-0.25 + 0.2 * g, lirik=(0.4 * lihat, 0.8 * lihat)))
    bayangan(m, HT + BARISAN + V(0, 0, 1.5 + 1.2 * (T - 97)), 0.0, np.floor(4 * (0.8 * T + np.arange(15) * 0.3)).astype(int) % 4, 0.0, 1.05)


# ------------------------------------------------------------ kejar-kejaran tanpa suara
PUTUS = 102.35


def jembatan_kejar(m, T):
    """Berlari di jembatan gantung; tangan raksasa menghantam di belakangnya."""
    x = -1.5 + 10.2 * (T - 100.15)
    ya = {}
    for j in range(3):
        a, b = TIANG[j] + V(2.8, 0, 0), TIANG[j + 1] - V(2.8, 0, 0)
        ya[j] = jembatan(m, a, b, T, 1.7, 1.3, (0.45, T - PUTUS) if j == 0 and T > PUTUS else None)

    def tinggi(x_):
        for j in range(3):
            a, b = 24.0 * j + 2.8, 24.0 * (j + 1) - 2.8
            if a < x_ < b:
                u = (x_ - a) / (b - a)
                return -1.3 * 4 * u * (1 - u) + 0.05
        return 0.0
    o = JB + V(x, tinggi(x), 0)
    suasana(m, T, o + V(0, 3, 2), 0.10)
    malam_langit(m)
    f = 3.1 * (T - 100.15)
    guncang = 0.35 * exp(-3 * (T - PUTUS)) * sin(25 * (T - PUTUS)) if T > PUTUS else 0
    o = o + V(0, guncang * 0.5, 0)
    ay = cos(pi * f)
    dru(m, T, o, TIMUR, (-0.42, 1.75, 0.55 * ay), (0.42, 1.75, -0.55 * ay), (0, 0.8, 0.6), (0, 0.8, 0.6), feet=lari_kaki(o, TIMUR, f, 0.72, 0.55), lean=0.26, bob=0.10 * sin(pi * f) ** 2, turn=-0.75 * denyut(101.2, 101.9, T), rasa=dict(mata=1.3, marah=0.3, buka=0.45, senyum=-0.2, alis=0.4))
    for j in range(9):
        xs = x - 3.6 - 1.5 * j - 0.5 * sin(3 * T + j)
        z = 0.45 * (-1) ** j
        jatuh = 0.0
        if T > PUTUS and 2.8 < xs < 21.2:
            jatuh = 7.5 * max(0.0, T - PUTUS - 0.05 * abs(xs - 12) / 4) ** 2
        if xs > -2.5 and jatuh < 15:
            bayangan(m, JB + V(xs, tinggi(xs) - jatuh, z), TIMUR, int(4 * 3.0 * T + j) % 4 if jatuh < 0.1 else 5, 0.0, 1.0)
    # raksasa di kejauhan dengan telapak yang menghantam
    u = kw(T, (100.1, 0.0), (101.7, 0.15), (102.1, 0.35), (PUTUS, 1.0), (103.0, 1.0), (104, 0.8))
    tangan = JB + V(12.0, lerp(24.0, -1.0, u), lerp(-10.0, 0.0, u))
    raksasa(m, T, JB + V(8 + 0.30 * x, -27, -46), 0.10, 14.0, (JB + V(-14 + 0.3 * x, 9, -36), tangan), buka=0.35, lean=0.20, tunduk=0.10, mata=1.2)
    if T > PUTUS:
        serpih(m, JB + V(12, -0.5, 0), T - PUTUS, 34, 9, 31, 0.5, COKELAT)
        debu(m, JB + V(12, 0, 0), T - PUTUS, 5, 12, 0.9)


def tangga(m, T):
    """Dru menerobos naik ke kuil; di belakangnya The Hush berdiri menutupi bulan."""
    hutan_malam(m, T, KG_(0, 4, 6), 0.11)
    s = kw(T, (103.35, 0.0), (104.6, 6.0), (105.95, 11.2))
    o = KG_(0, 0, 13.2 - s)
    f = s / 0.95
    ay = cos(pi * f)
    dru(m, T, o, pi, (-0.42, 1.75, 0.55 * ay), (0.42, 1.75, -0.55 * ay), (0, 0.8, 0.6), (0, 0.8, 0.6), feet=lari_kaki(o, pi, f, 0.70, 0.5), lean=0.24, bob=0.08 * sin(pi * f) ** 2, rasa=dict(mata=1.25, marah=0.6, buka=0.35, senyum=-0.1))
    y = kw(T, (103.35, -30.0), (104.4, -18.0), (106, -13.5))
    raksasa(m, T, KG + V(0, y, 27), pi, 12.0, (KG + V(12.5, y + 27.5, 16.0), KG + V(-12.5, y + 27.5, 16.0)), buka=0.2, lean=0.12, tunduk=0.18, mata=1.25)
    for j in range(6):
        p = KG_(-5.5 + 2.2 * j, 0, 13.0 - max(0.0, 5.0 * (T - 104.2)))
        if T > 104.1:
            bayangan(m, p, pi, int(4 * 2.4 * T + j) % 4, 0.0, 1.0)


KENA_GONG = 108.28


def ayun(m, T):
    """Seluruh tenaganya pada balok pemukul."""
    hutan_malam(m, T, KG_(0, 4, -2), 0.12 + 0.8 * denyut(KENA_GONG, KENA_GONG + 0.5, T))
    z = kw(T, (105.9, 0.0), (106.25, 0.2), (107.35, 3.4), (107.75, 3.6), (108.1, 0.0), (KENA_GONG, -3.35), (108.6, -2.6), (109, -2.2))
    g = max(0.0, T - KENA_GONG)
    if T < 107.72:
        raksasa(m, T, KG + V(-3.0, -13.5, 27), pi, 12.0, (KG + V(9.5, 14, 16.0), KG + V(-15.5, 14, 16.0)), buka=0.2, lean=0.14, tunduk=0.18, mata=1.25)
    gong(m, GG, RG, T, exp(-1.2 * g) if g > 0 else 0.0, -0.14 * exp(-2 * g) * cos(7 * g) if g > 0 else 0.0)
    c = balok_pemukul(m, z)
    o = KG_(1.15, 0, c[2] - KG[2] + 1.6)
    v = 1.0 if T > 107.7 else -0.6
    f = z / 0.8
    dru(m, T, o, pi, (-0.10, 2.35, 0.15), (0.45, 2.35, 0.75), stik_=False, feet=kuda_kuda(o, pi, 0.36, 0.45 * (1 if v > 0 else -0.6)), lean=0.34 * ease(107.7, 107.95, T) - 0.20 * ease(106.3, 107.2, T) * (1 - ease(107.6, 107.8, T)), bob=-0.15, rasa=dict(mata=0.8, marah=0.9, senyum=-0.3, buka=0.6 * ease(107.8, 108.0, T)))
    for j in range(4):
        u = (g - 0.10 * j) / 0.9
        if 0 < u < 1:
            cincin(m, GG + V(0, 0, 0.6 + 0.8 * j), RG * (0.6 + 2.4 * u), 0.30 * (1 - u), tilt(pi / 2))
    percik(m, KG_(0, 2.6, -8.4), g if g > 0 else -1, 60, 12, 21, 3, 0.8, 0.12, 6)


def gong_kena(m, T):
    ayun(m, T)


TELAN2 = 109.35


TOPI = KG_(2.9, 0, 1.9)                                                        # tempat topi Dru jatuh


def topi_jatuh(m, T):
    """Topi terlepas saat Dru dihantam, berputar di udara, lalu tergeletak di lantai sampai akhir."""
    t = T - 111.16
    if t <= 0 or T > 124.0:                                                    # sejak "bebas" letaknya di luar bingkai
        return
    u = min(1.0, t / 0.86)
    p = lerp(KG_(1.6, 3.0, -2.6), TOPI + V(0, 0.54, 0), u) + V(0, 2.6 * 4 * u * (1 - u), 0)
    v = max(0.0, t - 0.86)
    if 0 < v < 0.3:
        p = p + V(0, 0.45 * sin(pi * v / 0.3), 0)
    K_.topi_band(m, p, rot(0.6 + 5.0 * u) @ roll(1.50 * u + 2 * pi * u), 0.0)


def telan_gong(m, T):
    """Bunyi terbesar di dunia pun ditelannya."""
    hutan_malam(m, T, KG_(0, 5, 2), 0.14 * (1 - 0.5 * ease(109.6, 110.2, T)))
    g = T - KENA_GONG
    isap = ease(TELAN2, 110.1, T)
    gong(m, GG, RG, T, exp(-1.0 * g) * (1 - isap), 0.05 * sin(7 * g) * (1 - isap))
    balok_pemukul(m, -2.4 + 1.0 * ease(108.5, 110, T))
    kibas = ease(111.05, 111.28, T)
    oR = KG + V(0.5, -14.5, 27)
    h = raksasa(m, T, oR, pi, 12.0, (KG + V(13, 13.0, 15), KG + V(lerp(-13, 7, kibas), lerp(12, 2.4, sin(pi * min(1, kibas * 0.6))), lerp(15, 1.5, kibas))), buka=0.25 + 0.75 * ease(109.2, 109.5, T) * (1 - ease(110.5, 110.8, T)), lean=0.20, tunduk=0.15, mata=1.2)
    for j in range(5):
        t = g - 0.18 * j
        if t > 0:
            r = RG * (0.8 + 1.5 * min(t, 1.0))
            u = ease(TELAN2 + 0.10 * (4 - j), TELAN2 + 0.65 + 0.10 * (4 - j), T)
            if u < 1:
                p = lerp(GG + V(0, 0, 1.0 + 1.2 * j), h["mulut"], u**1.3)
                cincin(m, p, r * (1 - u) + 0.3, 0.24 * (1 - 0.5 * u), tilt(pi / 2), 1 if u > 0.45 else 0)
    t = max(0.0, T - 111.16)
    o = KG_(1.6, 0, -2.6) + V(3.0 * ease(0, 0.6, t), max(0.0, 5.5 * t - 9 * t * t), 4.0 * ease(0, 0.6, t))
    kaget = ease(109.8, 110.1, T)
    if t <= 0:
        dru(m, T, o, 0.35, (-0.60, 1.30, 0.40), (0.60, 1.30, 0.40), stik_=False, nod=-0.35 * kaget, lean=-0.05, rasa=dict(mata=1.1 + 0.4 * kaget, alis=0.8, sedih=0.7 * kaget, senyum=0.4 - 0.9 * kaget))
    else:
        topi_jatuh(m, T)
        dru(m, T, o, 0.35, (-0.9, 2.2, 0.2), (0.9, 2.3, 0.2), stik_=False, baju="polos", lean=-0.95 * ease(0, 0.4, t), nod=-0.4, feet=[(o + V(-0.3, 0.5 * (o[1] > 0.1), 0.9), None), (o + V(0.3, 0.3 * (o[1] > 0.1), 0.9), None)], rasa=dict(mata=0.3, senyum=-0.6, buka=0.6))


# ------------------------------------------------------------ satu bunyi yang tersisa
JT = np.array([115.98, 116.95, 117.80, 118.62, 119.42, 120.20, 120.95, 121.66, 122.33, 122.95, 123.50, 123.98])
BARING = KG_(0.6, 0, 1.2)
JARI = BARING + V(0.0, 0.95, 0.10)


def lalu_jantung(T):
    j = np.searchsorted(JT, T, "right") - 1
    return T - JT[j] if j >= 0 else 9.0


def terbaring(m, T, rasa, **a):
    """Dru telentang, kepala ke arah gong; topinya tergeletak di dekatnya."""
    topi_jatuh(m, T)
    o = BARING
    a.setdefault("kiri", (-0.95, 0.35, -0.75))
    a.setdefault("kanan", (0.95, 0.35, -0.75))
    return dru(m, T, o, 0.0, a.pop("kiri"), a.pop("kanan"), stik_=False, baju="polos", lean=-1.40, bob=-1.04, nod=-0.95, feet=[(o + V(-0.36, 0.05, 1.25), None), (o + V(0.36, 0.05, 1.25), None)], rasa=rasa, **a)


def jantung(m, T, kuat=1.0):
    """Detak yang terlihat dari dada."""
    l = lalu_jantung(T)
    c = BARING + V(0.02, 0.86, -0.42)
    d = exp(-6 * l)
    a = np.linspace(0, 2 * pi, 25)
    s = 0.0135 * (1 + 0.60 * d) * kuat
    q = np.stack((16 * np.sin(a) ** 3, 0 * a, -(13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a))), 1) * s
    segi(m, c + V(0, 0.02, 0) + q[:-1], PIJAR, 3 if d > 0.35 else 0)
    return c, l


def tangan_tekan(T, oR):
    """Telapak kanan The Hush menekan Dru dari samping; telapak kiri bertumpu di lantai."""
    return KG + V(9.5, 0.9, 7.0), BARING + V(-2.7, 1.75, 1.5)


def tindih(m, T):
    """Ditekan ke lantai; The Hush mendekat untuk menikmati kesunyian."""
    hutan_malam(m, T, KG_(0, 3, 3), 0.10)
    dekat = kw(T, (111.9, 0.0), (112.8, 0.15), (114.6, 1.0), (117, 1.05))
    oR = KG + V(1.4, lerp(-13.0, -10.6, dekat), lerp(25.0, 21.5, dekat))
    dengar = ease(115.35, 115.75, T)
    raksasa(m, T, oR, pi, 7.5, tangan_tekan(T, oR), buka=0.0, lean=lerp(0.25, 0.62, dekat), tunduk=lerp(0.0, 0.30, dekat), noleh=0.55 * dengar, telinga=-0.10 * dengar, mata=1.0 - 0.55 * ease(114.2, 114.6, T) + 0.75 * dengar, marah=1 - 1.3 * dengar)
    gong(m, GG, RG, T)
    terbaring(m, T, dict(mata=1.25, sedih=0.8, alis=0.5, senyum=-0.6, buka=0.12))
    debu(m, BARING, T - 112.05, 3.0, 10, 0.7, 0.4)
    if T > JT[0]:
        c, l = jantung(m, T)
        cincin(m, c + V(0, 0.1, 0), 0.4 + 4.0 * l, 0.07 * max(0, 1 - l), warna=0)


def detak(m, T):
    """Jantungnya."""
    hutan_malam(m, T, KG_(0, 2, 1), 0.10 + 0.25 * exp(-5 * lalu_jantung(T)))
    oR = KG + V(1.4, -10.6, 21.5)
    raksasa(m, T, oR, pi, 7.5, tangan_tekan(T, oR), buka=0.0, lean=0.62, tunduk=0.30, noleh=0.4, mata=1.5, marah=-0.4)
    terbaring(m, T, dict(mata=1.2, sedih=0.4, alis=0.4 + 0.3 * ease(117.6, 118.2, T), senyum=-0.3 + 0.4 * ease(117.8, 118.5, T), lirik=(0, -0.8)))
    c, l = jantung(m, T, 1.15)
    for j in range(2):
        u = l - 0.13 * j
        if 0 < u < 0.8:
            cincin(m, c + V(0, 0.12, 0), 0.35 + 4.6 * u, 0.075 * (1 - u / 0.8), warna=0)


def menjalar(m, T):
    """Setiap detak, tubuh The Hush membatu: jari, tangan, lengan, dada, wajah."""
    j = np.searchsorted(JT, T, "right") - 1
    tahap = np.array([0.0, 0.0, 0.8, 1.5, 2.3, 3.2, 4.2, 5.3, 6.8, 9.0, 13.0, 22.0, 40.0]) / 72
    a, b = tahap[max(0, j)], tahap[min(len(tahap) - 1, max(0, j) + 1)]
    g = lerp(a, b, ease(0.0, 0.35, lalu_jantung(T)))
    suasana(m, T, BARING + V(-2.0, 1.4, 1.2), 0.02, max(0.0001, g))
    malam_langit(m)
    oR = KG + V(1.4, -10.6, 21.5)
    kaget = ease(121.5, 122.0, T)
    raksasa(m, T, oR + V(0, 0.8 * kaget, 0.9 * kaget), pi, 7.5, tangan_tekan(T, oR), buka=0.35 * ease(123.0, 123.4, T), lean=0.62 - 0.10 * kaget, tunduk=0.30 - 0.2 * kaget, noleh=0.4 * (1 - kaget), mata=1.0 + 0.6 * kaget, marah=0.4 - 1.4 * kaget, telinga=0.5 * kaget)
    gong(m, GG, RG, T)
    senyum = ease(122.6, 123.3, T)
    terbaring(m, T, dict(mata=1.1, marah=0.4 * senyum, alis=0.3, senyum=-0.1 + 0.8 * senyum, lirik=(0, -0.5)))
    c, l = jantung(m, T, 1.1)
    for i in range(3):
        u = l - 0.10 * i
        if 0 < u < 0.8:
            cincin(m, c + V(0, 0.12, 0), 0.4 + 9.0 * u, 0.075 * (1 - u / 0.8), warna=0)
    bayangan(m, KG + np.array([[-6.5, 0, -3], [7.5, 0, -3.5], [-9, 0, 1], [9.6, 0, 0], [-4.5, 0, -6]]), [0.9, -1.0, 1.3, -1.4, 0.6], 4, 0.0, 1.0)


# ============================================================ 5. drum solo
def _ketuk_solo():
    t, k = 126.0, []
    while t < 141.0:
        k.append(t)
        t += lerp(0.44, 0.115, ease(126.0, 139.5, t))
    return np.array(k)


SOLO = _ketuk_solo()
LEPAS = 125.30


def lalu_solo(T):
    j = np.searchsorted(SOLO, T, "right") - 1
    return T - SOLO[j] if j >= 0 else 9.0


def retak_(T):
    """Parahnya retakan tubuh The Hush, 1..2 untuk uniform padat."""
    j = np.searchsorted(SOLO, T, "right")
    return 1.02 + 0.93 * (j / len(SOLO)) ** 0.8


def silau(T):
    return 0.10 + 0.22 * exp(-9 * lalu_solo(T))


def bebas(m, T):
    """Pukulan pertama memecahkan jari yang menindihnya."""
    t = T - LEPAS
    suasana(m, T, JARI + V(0, 1.6, 1.6), 0.10 + 0.5 * denyut(LEPAS, LEPAS + 0.4, T), 1.0 + 0.10 * (t > 0))
    malam_langit(m)
    gong(m, GG, RG, T)
    kiri, kanan = tangan_tekan(T, None)
    ang = ease(0.0, 0.5, t)
    raksasa(m, T, KG + V(1.4, -10.6 - 2.0 * ang, 21.5 + 2.0 * ang), pi, 7.5, (kiri, kanan + V(-6.0, 9.0, 5.0) * ang), buka=0.5 * ang, lean=0.60 - 0.40 * ang, tunduk=0.12, mata=1.6, marah=-1.0, telinga=0.5)
    if t < 0:
        siap = ease(124.65, 125.05, T) * (1 - ease(125.15, LEPAS, T))
        terbaring(m, T, dict(mata=1.0, marah=0.5, senyum=0.95, alis=0.2), kanan=tuple(lerp(V(0.95, 0.35, -0.75), V(0.75, 0.75, -0.95), siap)), kiri=tuple(lerp(V(-0.95, 0.35, -0.75), V(-0.75, 0.75, -0.95), siap)))
        jantung(m, T, 1.0)
    else:
        u = np.clip(t / 0.62, 0, 1)
        o = BARING + V(0, 2.3 * 4 * u * (1 - u), 0.2 * u)
        ber = ease(0.0, 0.35, t)
        put = -2 * pi * ease(0.02, 0.58, t)
        n0 = len(m.v)
        g = ease(0.35, 0.6, t)
        dru(m, T, o, 0.0, tuple(lerp(V(-0.95, 1.6, 0.2), V(-0.62, 1.70, 0.55), g)), tuple(lerp(V(0.95, 1.6, 0.2), V(0.62, 1.70, 0.55), g)), (0.3, 0.8, 0.5), (-0.3, 0.8, 0.5), stik_=t > 0.45, nyala_=1.0, baju="polos",
            feet=[(o + V(-0.30, 0.5 * (u < 1) * ber, 0.35), None), (o + V(0.34, 0.8 * (u < 1) * ber, 0.10), None)], rasa=dict(mata=1.0, marah=0.65, senyum=0.95, buka=0.0))
        if u < 1:
            Q, c = tilt(put), o + V(0, 1.6, 0)
            for i in range(n0, len(m.v)):
                v = m.v[i]
                v[:, :3] = (v[:, :3] - c) @ Q.T + c
                v[:, 3:6] = v[:, 3:6] @ Q.T
            m.contacts.clear()
        for d in (-1, 1):                                                      # stik terbang kembali ke tangannya
            if t < 0.45:
                w = t / 0.45
                stik(m, lerp(BARING + V(3.0 * d, 0.1, 1.5), BARING + V(0.62 * d, 2.4, 0.7), w) + V(0, 2.2 * sin(pi * w), 0), V(sin(20 * T), cos(20 * T), 0.2), 1.0, 1.0)
    pecah(m, BARING + V(-0.8, 1.2, 0.8), t, 46, 13, 201, 0.75, (0, 4, 3), 1.3, (LAVENDER, JUBAH_UNGU, ARANG))
    percik(m, JARI, t if t > 0 else -1, 80, 13, 202, 3, 0.8, 0.13, 7)
    for j in range(3):
        gema(m, BARING, t - 0.1 * j, 16, 0.8, 1.5, ke=m.eye if j == 0 else None)


O_SOLO = KG + V(3.0, -15.5, 23.0)


def raja_solo(m, T, tanganL, tanganR, **a):
    g = 0.06 * exp(-10 * lalu_solo(T)) * sin(70 * lalu_solo(T))
    a.setdefault("buka", 0.55 + 0.35 * sin(5 * T))
    return raksasa(m, T, a.pop("o", O_SOLO) + V(g * 4, 0, g * 3), pi, 10.0, (tanganL, tanganR), mata=a.pop("mata", 1.4), marah=a.pop("marah", -0.8), telinga=a.pop("telinga", 0.55 + 0.25 * sin(8 * T)), **a)


@lru_cache(None)
def _bekas():
    return _letak(127.72, "lengan")


def naik_lengan(m, T):
    """Berlari naik di lengan raksasa; tiap langkah satu tabuhan, tiap tabuhan satu retakan."""
    u = kw(T, (126.2, 0.98), (127.2, 0.74), (129.2, 0.28), (130.4, 0.04), (131, 0.0))
    kaget = 0.0
    tR = KG + V(-7.5, 1.6 + 1.6 * ease(127, 130, T) - 0.30 * exp(-7 * lalu_solo(T)), 1.5)
    suasana(m, T, KG_(-2, 6, 8), silau(T), retak_(T))
    malam_langit(m)
    gong(m, GG, RG, T)
    kejut = exp(-7 * lalu_solo(T))
    lom = np.clip((T - 128.02) / 0.62, 0, 1)
    hantam_ = _bekas() - KG                                                    # telapak menghantam tempat Dru berdiri setengah detik lalu
    kiri_ = kw(T, (126.0, 13.0, 9.0, 6.0), (127.5, 9.0, 17.0, 3.0), (128.02, 4.0, 20.0, 4.0), (128.34, *(hantam_ + V(0, 1.2, 0))), (128.52, *(hantam_ + V(0, 1.2, 0))), (129.2, 10.0, 14.0, 4.0), (130.9, 13.0, 10.0, 6.0))
    h = raja_solo(m, T, KG + V(*kiri_), tR, lean=0.30, tunduk=0.10, noleh=-0.45 + 0.1 * sin(3 * T), miring=0.05 * kejut, telinga=-0.15)
    p, q = h["lengan"](1, u), h["lengan"](1, max(0.0, u - 0.05))
    arah = unit((q - p) * V(1, 0.0, 1) + 1e-6)
    yaw = float(np.arctan2(arah[0], arah[2]))
    a, b, l = pukul(T, SOLO, 0.09)
    k1, k2, d1, d2 = gendang((a, b), 1.05, 0.75, 0.40)
    j = np.searchsorted(SOLO, T, "right")
    f = j + min(1.0, l / 0.25)
    kaki = [(p + rot(yaw) @ V(0.18 * d, max(0.0, sin(pi * f + (d > 0) * pi)) * 0.45, cos(pi * f + (d > 0) * pi) * 0.45), None) for d in (-1, 1)]
    if 0 < lom < 1:
        o = p + V(0, 3.6 * 4 * lom * (1 - lom), 0)
        yaw += 2 * pi * ease(0.05, 0.95, lom)
        kaki = [(o + rot(yaw) @ V(-0.26, 0.85, -0.35), None), (o + rot(yaw) @ V(0.28, 1.15, 0.45), None)]
        p = o
    gy = goyang(T, a, b, l, 1.1)
    dru(m, T, p, yaw, k1, k2, d1, d2, nyala_=1.0, baju="polos", feet=kaki, lean=0.30, **{**gy, "bob": -0.10 + 0.6 * gy["bob"] * (lom in (0.0, 1.0))}, rasa=dict(mata=1.0, marah=0.6, senyum=0.8, buka=0.3))
    if T > 128.34:
        percik(m, _bekas() + V(0, 0.8, 0), T - 128.34, 60, 13, 360, 3, 0.7, 0.13, 7)
        pecah(m, _bekas() + V(0, 0.8, 0), T - 128.34, 26, 11, 361, 0.7, (0, 4, -2), 1.0, (LAVENDER, JUBAH_UNGU, ARANG))
    for i, t0 in enumerate(SOLO):
        t = T - t0
        if 0 <= t < 0.7:
            uu = kw(t0, (126.2, 0.98), (127.2, 0.74), (129.2, 0.28), (130.4, 0.04), (131, 0.0))
            c = h["lengan"](1, uu)
            gema(m, c, t, 7, 0.55, 0.9, lapis=2)
            percik(m, c, t, 16, 7, 300 + i, 3, 0.5, 0.10, 6)
            pecah(m, c, t, 7, 6, 320 + i, 0.40, (0, 3, 0), 0.7, (LAVENDER, JUBAH_UNGU))
            suara_lepas(m, T, c, t0, 3, 340 + i, laju=7)


TEPUK = 132.15


@lru_cache(None)
def _puncak():
    return _letak(TEPUK, "kepala")


def di_kepala(m, T):
    """Di puncak kepala The Hush: tiap retakan melepaskan satu suara."""
    suasana(m, T, KG_(3, 9, 8), silau(T) + 0.05, retak_(T))
    malam_langit(m)
    g = 0.25 * sin(4.2 * T) * (1 - 0.9 * denyut(TEPUK - 0.9, TEPUK + 0.6, T))
    pk = _puncak() - KG

    def tepuk(d):
        jauh = V(-10.5 * d, -1.5 + 1.5 * sin(3 * T + d), -3.5)
        siap = V(-9.5 * d, 1.5, -2.0)
        x = kw(T, (130.7, *jauh), (TEPUK - 0.55, *siap), (TEPUK - 0.28, *(siap * V(1.12, 1.2, 1))), (TEPUK, *V(-2.2 * d, 1.3, -0.6)), (TEPUK + 0.16, *V(-3.2 * d, 1.5, -0.8)), (TEPUK + 0.8, *jauh), (133.6, *jauh))
        return KG + pk + x
    h = raja_solo(m, T, tepuk(-1), tepuk(1), lean=0.18, miring=0.02 * sin(3.1 * T), noleh=g * 0.6)
    p = h["K"](0.0, 0.50, 0.12)
    a, b, l = pukul(T, SOLO, 0.09)
    k1, k2, d1, d2 = gendang((a, b), 1.00, 0.75, 0.42)
    lom = np.clip((T - TEPUK + 0.26) / 0.72, 0, 1)
    p0, n0, kaki = p, len(m.v), kuda_kuda(p, pi, 0.42, 0.10)
    if 0 < lom < 1:
        p = p + V(0, 4.2 * 4 * lom * (1 - lom), 0)
        kaki = [(p + V(0.24, 0.95, -0.30), None), (p + V(-0.24, 1.15, 0.25), None)]
    dru(m, T, p, pi, k1, k2, d1, d2, nyala_=1.0, baju="polos", feet=kaki, lean=0.30, **{**goyang(T, a, b, l), "bob": -0.35 - 0.10 * exp(-9 * l)}, rasa=dict(mata=1.0, marah=0.5, senyum=0.95, buka=0.5 * exp(-6 * l)))
    if 0 < lom < 1:                                                            # salto di atas tepukan
        Q, pus = tilt(-2 * pi * ease(0.05, 0.95, lom)), p + V(0, 1.6, 0)
        for i in range(n0, len(m.v)):
            v = m.v[i]
            v[:, :3] = (v[:, :3] - pus) @ Q.T + pus
            v[:, 3:6] = v[:, 3:6] @ Q.T
        m.contacts.clear()
    p = p0
    if T > TEPUK:
        tk = p + V(0, 1.6, -0.6)
        percik(m, tk, T - TEPUK, 60, 13, 440, 3, 0.7, 0.13, 7)
        pecah(m, tk, T - TEPUK, 30, 11, 441, 0.7, (0, 3, -2), 1.0, (LAVENDER, JUBAH_UNGU, ARANG))
        kilau(m, tk + V(0, 0, -2.0), 1.5 * max(0, 1 - (T - TEPUK) / 0.25), m.eye, 1)
    for i, t0 in enumerate(SOLO):
        t = T - t0
        if 0 <= t < 1.3 and t0 > 130.3:
            gema(m, p, t, 11, 0.6, 0.8, ke=m.eye, lapis=1)
            percik(m, p, t, 14, 9, 400 + i, 3, 0.5, 0.11, 6)
            suara_lepas(m, T, h["K"](0.4 * (-1) ** i, 0.1, 0.45), t0, 5, 420 + i, laju=10)


KEMBALI = 133.95


def kawan(m, T):
    """Suara yang bebas mengembalikan teman-temannya, dan mereka ikut menyerang tepat di ketukan."""
    suasana(m, T, KG_(0, 4, 3), silau(T), retak_(T))
    malam_langit(m)
    gong(m, GG, RG, T)
    naik = 5.0 * ease(134.9, 136.7, T)
    tR = KG + V(-5.5 + 1.0 * sin(3 * T), 2.0 + 6.5 * abs(sin(1.9 * (T - 134.2))), 4.5)
    h = raja_solo(m, T, KG + V(9.5, 3.5 + 5.0 * abs(sin(1.7 * (T - 133.6))), 5.0), tR, lean=0.24, tunduk=0.12, noleh=0.12 * sin(4 * T) * (T < 134.9), miring=sum(d * 0.13 * exp(-5 * (T - q)) * (T > q) for q, d in ((135.32, 0.2), (135.67, 1), (136.02, -1), (136.37, 0.3))))
    p = h["K"](0.0, 0.50, 0.12)
    a, b, l = pukul(T, SOLO, 0.07)
    k1, k2, d1, d2 = gendang((a, b), 1.00, 0.75, 0.42)
    dru(m, T, p, pi, k1, k2, d1, d2, nyala_=1.0, baju="polos", feet=kuda_kuda(p, pi, 0.42, 0.10), lean=0.30, **{**goyang(T, a, b, l), "bob": -0.35 - 0.10 * exp(-9 * l)}, rasa=dict(marah=0.5, senyum=0.9))
    u = 1 - ease(KEMBALI, KEMBALI + 0.55, T)
    kelompok = (("suzu", -0.5, 0.4, 0.72, 134.9, h["K"](0.0, -0.22, 0.70)), ("ninja", -2.7, 1.0, 1.0, 135.25, h["K"](0.40, 0.04, 0.56)), ("ninjab", 1.7, 1.0, 1.0, 135.6, h["K"](-0.40, 0.04, 0.56)), ("ninjac", 3.6, 0.6, 1.0, 135.95, h["K"](0.0, 0.26, 0.60)))
    for i, (n_, x, z, s, t0, tuju) in enumerate(kelompok):
        v = np.clip((T - t0) / 0.42, 0, 1)
        o = lerp(KG_(x, 0, z), np.asarray(tuju) + V(0, -1.0, -1.6), v) if v < 1 else lerp(np.asarray(tuju) + V(0, -1.0, -1.6), KG_(x * 1.1, 0, z + 1.5), ease(0, 0.62, T - t0 - 0.42))
        o = o + V(0, 1.6 * sin(pi * v) + 1.8 * sin(pi * np.clip((T - t0 - 0.42) / 0.62, 0, 1)), 0)
        n0 = len(m.v)
        udara = 0 < v < 1 or 0 < T - t0 - 0.42 < 0.62
        yaw = ke(KG_(x, 0, z), KG + V(tuju[0] - KG[0], 0, 8))
        A, balik = rot(yaw), np.clip((T - t0 - 0.42) / 0.62, 0, 1)
        an = ease(0.0, 0.40, v) * (1 - ease(0.70, 0.98, v))                    # ancang-ancang di udara, lalu menghantam
        hn = ease(0.70, 0.98, v) * (1 - ease(0.05, 0.6, balik))
        sadar = ease(KEMBALI + 0.4, KEMBALI + 0.7, T) * (1 - ease(134.7, 134.85, T))
        nap = 0.05 * sin(6 * T + i)
        tg = lerp(lerp(np.array([[-.10, 1.72 + nap, .70], [.30, 1.84 + nap, .60]]), np.array([[.30, 2.65, -.05], [.58, 2.85, -.25]]), an), np.array([[-.38, 1.30, .88], [-.12, 1.24, 1.05]]), hn)
        tg = lerp(tg, np.array([[-.55, 2.2, .4], [.55, 2.2, .4]]), sadar)
        if n_ == "suzu":
            kk = lerp(np.array([[-.20, .55, -.35], [.20, 1.05, .45]]), np.array([[-.20, .75, -.30], [.12, 1.85, 1.65]]), hn)
            tg = lerp(np.array([[-.55, 1.6, .45], [.60, 1.7, .35]]), np.array([[-.95, 2.0, -.3], [.95, 2.0, -.4]]), max(an, hn))
        else:
            kk = lerp(np.array([[-.22, .80, -.45], [.24, 1.05, .45]]), np.array([[-.30, .55, -.70], [.28, .70, .80]]), hn)
        lebar_ = 0.12 * sin(5 * T + i) * (1 - sadar)
        kaki = [(o + A @ q, None) for q in kk] if udara else [(o + A @ V(-0.36, 0, 0.36 + lebar_), None), (o + A @ V(0.36, 0, -0.32 + lebar_), None)]
        k, H = tokoh(m, T, n_, o, yaw, [tuple(tg[0]), tuple(tg[1])], skala=s, id=f"kw{i}", feet=kaki, lean=0.10 - 0.30 * an + 0.45 * hn, turn=0.7 * an - 0.6 * hn, bob=-0.16 * (not udara) + nap, rasa=dict(mata=1.2, marah=0.6, senyum=0.5, buka=0.7 * hn))
        if n_ != "suzu" and T > KEMBALI + 0.5:
            bilah(m, o + A @ tg[1], A @ unit(lerp(lerp(V(-.3, .85, .45), V(.30, .50, -.80), an), V(-.50, -.35, .80), hn)))
        if 0 < balik < 1:                                                      # salto pulang
            Q, pus = miring_(A[:, 0], -2 * pi * ease(0.05, 0.95, balik)), o + V(0, 1.4 * s, 0)
            for q_ in range(n0, len(m.v)):
                v_ = m.v[q_]
                v_[:, :3] = (v_[:, :3] - pus) @ Q.T + pus
                v_[:, 3:6] = v_[:, 3:6] @ Q.T
            m.contacts.clear()
        jadi_bayang(m, n0, 0.0, u, 0.0)
        gema(m, KG_(x, 0, z), T - KEMBALI - 0.1 * i, 5, 0.6, 0.9, lapis=2)
        q = np.asarray(tuju, float)
        if T > t0 + 0.40:
            percik(m, q, T - t0 - 0.42, 50, 12, 500 + i, 3, 0.7, 0.14, 7)
            pecah(m, q, T - t0 - 0.42, 22, 11, 510 + i, 0.8, (0, 3, -2), 1.0, (LAVENDER, JUBAH_UNGU, ARANG))
            kilau(m, q + V(0, 0, -2.5), 3.2 * max(0, 1 - (T - t0 - 0.42) / 0.25), m.eye, i)
    for i, t0 in enumerate(SOLO):
        t = T - t0
        if 0 <= t < 0.6:
            gema(m, p, t, 11, 0.6, 1.3, ke=m.eye, lapis=2)
        if 0 <= t < 3 and i % 3 == 0 and t0 > 132.5:
            suara_lepas(m, T, h["K"](0.4 * (-1) ** i, 0.1, 0.45), t0, 5, 420 + i, laju=10)


def makin_cepat(m, T):
    """Wajah Dru, stik yang tak lagi terlihat, retakan di mana-mana."""
    suasana(m, T, KG_(3, 9, 8), silau(T) + 0.08, retak_(T))
    malam_langit(m)
    h = raja_solo(m, T, KG + V(12.0, 11.0 + 2 * sin(9 * T), 9.0), KG + V(-8.0, 11.0 + 2 * cos(9 * T), 8.0), lean=0.16, miring=0.012 * sin(9 * T), buka=0.95, telinga=0.8)
    p = h["K"](0.0, 0.50, 0.12)
    a, b, l = pukul(T, SOLO, 0.06)
    k1, k2, d1, d2 = gendang((a, b), 1.02, 0.78, 0.40)
    dru(m, T, p, pi, k1, k2, d1, d2, nyala_=1.0, baju="polos", feet=kuda_kuda(p, pi, 0.42, 0.10), lean=0.32, **{**goyang(T, a, b, l), "bob": -0.35 - 0.10 * exp(-9 * l)}, rasa=dict(mata=1.05, marah=0.75, senyum=0.9, buka=0.55))
    for i, t0 in enumerate(SOLO):
        t = T - t0
        if 0 <= t < 0.55 and t0 > 135.5:
            gema(m, p, t, 13, 0.55, 0.55, ke=m.eye, lapis=1)
            percik(m, p + V(0, 0.3, -0.6), t, 10, 10, 600 + i, 3, 0.45, 0.10, 6)
        if 0 <= t < 2 and i % 3 == 0 and t0 > 135:
            suara_lepas(m, T, p - V(0, 3, 0), t0, 5, 620 + i, laju=14)


LONCAT = 140.10


def puncak(m, T):
    """Makin keras: lompatan setinggi bulan sebelum pukulan penutup."""
    suasana(m, T, KG_(3, 12, 8), silau(T) + 0.10, retak_(T))
    malam_langit(m)
    bulan_(m)
    h = raja_solo(m, T, KG + V(12.0, 6.0, 9.0), KG + V(-8.0, 6.0, 8.0), lean=0.10, buka=0.95, tunduk=-0.35 * ease(140.1, 140.7, T), telinga=0.9)
    p0 = h["K"](0.0, 0.50, 0.12)
    u = np.clip((T - LONCAT) / 1.4, 0, 1)
    p = p0 + V(-0.5 * u, 15.0 * (1 - (1 - u) ** 2.6), 2.0 * u)
    if T < LONCAT:
        a, b, l = pukul(T, SOLO, 0.05)
        k1, k2, d1, d2 = gendang((a, b), 1.02, 0.78, 0.40)
        dru(m, T, p, pi, k1, k2, d1, d2, nyala_=1.0, baju="polos", feet=kuda_kuda(p, pi, 0.42, 0.10), lean=0.32, **{**goyang(T, a, b, l), "bob": -0.35 - 0.10 * exp(-9 * l)}, rasa=dict(marah=0.7, senyum=0.9))
    else:
        n0 = len(m.v)
        dru(m, T, p, pi, (-0.80, 2.95, -0.10), (0.80, 2.95, -0.10), (0.35, 0.8, -0.5), (-0.35, 0.8, -0.5), nyala_=1.0, baju="polos", feet=[(p + V(0.30, 0.75, 0.55), None), (p + V(-0.30, 0.25, 0.65), None)], lean=-0.18, rasa=dict(mata=1.0, marah=0.8, senyum=0.7, buka=0.7))
        c = p + V(0, 3.6, 0.3)
        for j in range(5):
            v = (2.2 * T + j / 5) % 1
            cincin(m, c, 7.0 * (1 - v) + 0.3, 0.10 * v + 0.02, tilt(pi / 2) @ roll(0.5 * j), 0)
        bara(m, c, 0.55 * ease(LONCAT, LONCAT + 0.8, T) * (1 + 0.15 * sin(40 * T)), 3)
    for i, t0 in enumerate(SOLO):
        t = T - t0
        if 0 <= t < 0.5 and t0 > 138.5:
            gema(m, p0, t, 13, 0.55, 0.6, lapis=1)
        if 0 <= t < 2 and i % 4 == 0 and t0 > 138:
            suara_lepas(m, T, p0 - V(0, 3, 0), t0, 5, 660 + i, laju=14)


def bulan_(m, arah=(0.10, 0.42, 0.90), r=38.0):
    c = m.eye + 260 * unit(V(*arah))
    m.ball(c, r, 183, 0.0, n=41, m=27)


HANTAM = 142.55


def hantam(m, T):
    """Ditendang dari belakang, kepala The Hush menghantam gong."""
    t = T - HANTAM
    jat = ease(142.02, HANTAM, T) ** 1.7
    suasana(m, T, KG_(0, 6, -4), 0.12 + 1.0 * denyut(HANTAM, HANTAM + 0.7, T), min(1.97, retak_(T) + 0.1 * (t > 0)))
    malam_langit(m)
    getar = exp(-0.8 * t) if t > 0 else 0.0
    gong(m, GG, RG, T, getar, -0.16 * exp(-1.6 * max(0, t)) * cos(6 * t) * (t > 0))
    o = KG + V(0, lerp(-15.5, -13.8, jat), lerp(20.0, 15.6, jat))
    s = 10.0
    lean = lerp(0.06, 0.86, jat)
    h = raksasa(m, T, o, pi, s, (KG + V(lerp(12, 9.0, jat), lerp(6, 4.0, jat), lerp(8, 1, jat)), KG + V(lerp(-6, -5.0, jat), lerp(15, 9.0, jat), lerp(26, 18, jat))), buka=0.95, lean=lean, tunduk=lerp(-0.2, -0.35, jat), mata=1.7, marah=-1.0, telinga=0.25)
    b = h["K"](0.0, 0.25, -0.62)                                               # tengkuk
    v = ease(141.45, 142.02, T)
    p = lerp(b + V(-1.0, 13.0, 9.0), b + V(0, 0.2, 0.6), v) if T < 142.02 else b + V(0, 0.4 + 2.5 * max(0, t), 0.6 + 2 * max(0, t))
    dru(m, T, p, pi, (-0.90, 2.60, -0.35), (0.90, 2.60, -0.35), (0.1, 0.6, -0.8), (-0.1, 0.6, -0.8), nyala_=1.0, baju="polos", lean=-0.55, bob=-0.2, feet=[(p + V(0.16, 0.95, -1.05), None), (p + V(-0.16, 0.90, -1.05), None)], rasa=dict(mata=0.9, marah=0.9, buka=0.9, senyum=0.3))
    if v < 1:
        for d in (-1, 1):
            m.rod(p + V(0.3 * d, 1.5, 0.3), p + V(0.3 * d, 1.5, 0.3) + unit(V(-1.0, 13.0, 9.0)) * 6.0 * v, 0.07, PIJAR, 3, 6)
    if T > 142.02:
        percik(m, b, T - 142.02, 60, 14, 700, 3, 0.7, 0.16, 6)
    for j in range(5):
        u = (t - 0.09 * j) / 1.0
        if 0 < u < 1:
            cincin(m, GG + V(0, 0, 0.8 + 0.8 * j), RG * (0.7 + 3.4 * u), 0.42 * (1 - u), tilt(pi / 2))
    if t > 0:
        percik(m, GG + V(0, 0, 1), t, 110, 19, 701, 3, 1.0, 0.20, 5)
        pecah(m, h["kepala"], t, 40, 15, 702, 1.2, (0, 4, 3), 1.2, (LAVENDER, JUBAH_UNGU, ARANG))


tendang = hantam


def ambyar(m, T):
    """Tubuh The Hush pecah menjadi semua suara yang pernah ia curi."""
    t = T - 143.55
    suasana(m, T, KG_(0, 6, 4), 0.15 + 0.9 * denyut(143.5, 144.4, T), 1.97)
    malam_langit(m, 0.45 * ease(143.6, 145.8, T))
    g = T - HANTAM
    gong(m, GG, RG, T, exp(-0.5 * g), 0.10 * exp(-0.8 * g) * cos(6 * g))
    if t < 0:
        s = 10.0 * (1 + 0.03 * sin(60 * T))
        raksasa(m, T, KG + V(0, -15.0, 20.0), pi, s, (KG + V(9, 9, 6), KG + V(-9, 9, 6)), buka=0.95, lean=0.15, tunduk=-0.3, mata=1.7, marah=-1.0, telinga=0.95)
    else:
        for j, y in enumerate((-4.0, 2.0, 7.0, 11.0)):
            pecah(m, KG + V(0, y, 17.0 - 0.3 * y), t, 44, 21, 720 + j, 2.1, (0, 5, -4), 2.0, (LAVENDER, JUBAH_UNGU, ARANG, JUBAH_BIRU), CAT, 5.0, 0.03)
            suara_lepas(m, T, KG + V(0, y, 14), 143.5, 26, 740 + j, laju=17)
            percik(m, KG + V(0, y, 15), t, 60, 24, 760 + j, 3, 1.3, 0.34, 3)
        for j in range(5):
            u = (t - 0.13 * j) / 1.7
            if 0 < u < 1:
                cincin(m, KG_(0, 1.0 + 2.2 * j, 13), 5 + 75 * u**0.8, 0.30 * (1 - u))
    p = KG_(-1.0, 0, 1.0) + V(0, max(0.0, 7.0 - 12 * (T - 143.35) ** 2), 0)
    tiba_ = p[1] < 0.05
    dru(m, T, p, 0.25, (-0.72, 1.5, 0.35), (0.72, 1.5, 0.35), (-0.2, 0.2, 1), (0.2, 0.2, 1), baju="polos", nyala_=1.0, feet=kuda_kuda(p, 0.25, 0.42, 0.1) if tiba_ else [(p + V(-0.3, 0.3, 0), None), (p + V(0.3, 0.5, 0.2), None)], bob=-0.35 * denyut(144.1, 144.7, T), nod=-0.15, rasa=dict(mata=1.3, senyum=0.7, alis=0.6, buka=0.4))
    for i, (n_, x, z, s) in enumerate((("suzu", 1.7, 0.2, 0.72), ("ninja", -4.6, -0.8, 1.0), ("ninjab", 4.4, -0.6, 1.0))):
        q = KG_(x, 0, z)
        tokoh(m, T, n_, q, 0.1, [(-0.55, 1.5 + 1.0 * ease(144.2, 144.6, T), 0.3), (0.55, 1.5 + 1.0 * ease(144.2, 144.6, T), 0.3)], skala=s, id=f"am{i}", nod=-0.2, rasa=dict(mata=1.3, senyum=0.7, alis=0.5))


# ============================================================ 6. dunia bersuara lagi
def sungai(m, T):
    """Fajar: air terjun mengalir lagi, burung-burung pulang ke desa."""
    suasana(m, T, DS + V(0, 6, -8), 0.05)
    c = DS + V(-13, 0, -62)
    a = ease(146.9, 148.3, T)
    for x, z, r, h, y in ((-14, -9, 9, 40, 24), (0, -13, 10, 48, 31), (15, -9, 9, 40, 20)):
        tebing(m, c + V(x, y - 1, z), 0.72 * r, 1.25 * r, h, int(x) + 20)
        bola(m, c + V(x, y - 1, z), V(0.76 * r, 2.4, 0.76 * r), CAT, garis=0.08, v=SAGE, n=25, b=13)
    if a > 0.01:
        y0, y1 = 18.0, lerp(18.0, -17.0, a)
        X, Y = np.meshgrid(np.linspace(-3.4, 3.4, 9), np.linspace(0, 1, 15))
        yy = lerp(y0, y1, Y)
        q = np.stack((X * (1 + 0.25 * Y), yy, 3.4 + 2.6 * np.sqrt(np.clip(Y, 0, 1)) + 0.25 * np.sin(2 * X + 3 * T)), 2) + c
        n = K_.normals(q, False)
        uv = np.stack((X, yy, 0 * X), 2)
        for z in (1, -1):
            m.add(q if z > 0 else q[:, ::-1], AIR, 0, z * (n if z > 0 else n[:, ::-1]), uv if z > 0 else uv[:, ::-1])
        for j in range(12):
            u = (1.3 * T + j / 12) % 1
            m.air.emit(c + V(-5 + 10 * ((j * 0.37) % 1), y1 + 1.5 + 2.5 * u, 7.5), 2.2 + 1.5 * u, 0.5 * (1 - u) * a, 3, j / 12)
    for j in range(22):
        q = np.random.default_rng(50 + j).random(5)
        s = (T - 145.6) * (7 + 4 * q[0])
        d = unit(V(-0.18 + 0.3 * (q[1] - 0.5), 0.02, -1))
        p = DS + V(-9 + 9 * (q[2] - 0.5), 8.5 + 5 * (q[3] - 0.5), 16 + 8 * q[4]) + d * s
        if np.linalg.norm(p - m.eye) > 5.0:
            burung(m, p, d, T, 0.80, (KERTAS, KUNING, TOSCA, KERTAS)[j % 4], j)
    for j in range(16):
        q = np.random.default_rng(90 + j).random(4)
        p = DS + V(20 * (q[0] - 0.5), 4 + 8 * q[1], 6 - 60 * ((0.28 * (T - 145.5) + q[2]) % 1))
        bara(m, np.array([p, p + V(0, 0, 0.4)]), np.array([0.16, 0.10]), 3)


def sorak(m, T):
    """Seluruh desa bersorak sekeras-kerasnya."""
    suasana(m, T, DS + V(0, 3, 2), 0.05)
    lom = lambda f: max(0.0, sin(2 * pi * (1.9 * T + f))) * 0.45
    o = DS + V(0, 0, 0.8)
    dru(m, T, o + V(0, 0.8 + lom(0) * 0.7, 0), 0.0, (-0.85, 2.75, 0.1), (0.85, 2.75, 0.1), (-0.2, 0.9, 0.2), (0.2, 0.9, 0.2), baju="polos", feet=[(o + V(-0.6, 1.45 + 0.7 * lom(0), 0.45), None), (o + V(0.6, 1.45 + 0.7 * lom(0), 0.45), None)], bob=-0.05, rasa=dict(tawa=0.9))
    for d in (-1, 1):                                                          # dipanggul dua ninja
        q = o + V(1.05 * d, 0, -0.15)
        tokoh(m, T, ("ninja", "ninjac")[d > 0], q + V(0, 0.4 * lom(0), 0), 0.1 * d, [(-0.5, 2.3, 0.1), (0.5, 2.3, 0.1)], baju="buka", id=f"pg{d}", rasa=dict(tawa=0.9 if int(3 * T + d) % 2 else 0.7))
    r = np.random.default_rng(12).random((4, 26))
    P = np.stack((-6.6 + 13.2 * r[0], 0 * r[0], -5.4 + 5.0 * r[1]), 1)
    P = P[(np.abs(P[:, 0]) > 1.9) | (P[:, 2] < -2.0)]
    P[:, 1] = [lom(x) for x in r[2][: len(P)]]
    ninja2(m, DS + P, 0.3 * (r[3][: len(P)] - 0.5), 5, np.arange(len(P)) % 4, 0.95)
    s = DS + V(2.7, 0, 2.3)
    tokoh(m, T, "suzu", s + V(0, lom(0.4) * 0.8, 0), -0.35, [(-0.6, 2.75, 0.1), (0.6, 2.75, 0.1)], skala=0.72, id="sz10", rasa=dict(tawa=1.0))
    daun_gugur(m, T, DS + V(0, 1, 1.5), 7, 90, KUNING, 0.35, 8, 5)
    daun_gugur(m, T, DS + V(0, 1, 1.5), 7, 60, MERAHMUDA, 0.30, 8, 6)
    daun_gugur(m, T, DS + V(0, 1, 1.5), 7, 60, TOSCA, 0.33, 8, 7)


def resmi(m, T):
    """Ikat kepala ninja dari Master Suzu."""
    suasana(m, T, DS + V(0, 2, 2), 0.05)
    o = DS + V(-0.85, 0, 1.6)
    pas = ease(152.05, 152.3, T)
    tunduk_ = 1 - ease(152.4, 152.8, T)
    dru(m, T, o, TIMUR - 0.55, (-0.30, 1.10, 0.45), (0.30, 1.10, 0.45), stik_=False, baju="resmi" if pas > 0.5 else "polos", bob=-0.62 * tunduk_, feet=kuda_kuda(o, TIMUR - 0.55, 0.26, 0.45 * tunduk_), nod=0.32 * tunduk_, rasa=dict(mata=0.9 + 0.3 * (1 - tunduk_), senyum=0.75, sedih=0.25, alis=0.4))
    s = DS + V(0.75, 0, 1.75)
    tg = lerp(V(0.0, 1.55, 0.60), V(0.0, 2.55, 1.25), ease(151.5, 152.0, T) * (1 - ease(152.35, 152.7, T)))
    tokoh(m, T, "suzu", s, BARAT + 0.45, [tuple(tg + V(-0.35, 0, 0)), tuple(tg + V(0.35, 0, 0))], skala=0.72, id="sz11", nod=-0.12, rasa=dict(senyum=0.7, mata=0.75, sedih=0.2))
    for j, (x, z) in enumerate(((-3.6, -1.6), (3.4, -1.8), (-1.6, -2.8), (1.6, -3.0))):
        tokoh(m, T, ("ninja", "ninjab", "ninjac", "ninja")[j], DS + V(x, 0, z), -0.08 * x, [(-0.16, 1.75, 0.62), (0.16, 1.75, 0.62)], baju="buka", id=f"rs{j}", nod=0.12 * sin(6 * T + j), rasa=dict(senyum=0.8))
    daun_gugur(m, T, DS + V(0, 1, 1.5), 6, 40, KUNING, 0.30, 7, 8)


def misi(m, T):
    """Pagi berikutnya: gulungan tugas rahasia."""
    suasana(m, T, DS + V(0, 2.4, 2), 0.05 + 0.1 * denyut(154.6, 155.2, T))
    o = DS + V(0, 0, 1.4)
    buka = ease(154.0, 154.35, T)
    g = V(0, 1.72, 0.80)
    dru(m, T, o, 0.0, tuple(g + V(-0.62, 0.02, -0.05)), tuple(g + V(0.62, 0.02, -0.05)), stik_=False, baju="resmi", nod=0.20 - 0.2 * ease(154.75, 155.0, T), rasa=dict(mata=1.1 + 0.25 * ease(154.7, 155, T), lirik=(0, -0.75 * (1 - ease(154.7, 154.95, T))), senyum=0.4 + 0.5 * ease(154.6, 155.0, T), alis=0.4))
    gulungan(m, o + g + V(0, 0, 0.12), tilt(-0.55), 0.95, lerp(0.30, 0.85, buka), 0.0)
    u = ease(153.1, 153.55, T)
    ninja2(m, lerp(DS + V(1.9, 0, 0.2), DS + V(5.5, 7.5, -3.0), ease(153.5, 153.95, T)) + V(0, 1.2 * denyut(153.5, 153.95, T), 0), -0.5, 4 if T < 153.5 else 5, 1) if T < 153.95 else None


LEDAK = 156.62


def pesta(m, T):
    """Tugasnya: pesta kejutan. Berjinjit membawa kue di antara teman yang bersembunyi."""
    suasana(m, T, PS + V(0, 3, 1), 0.08 + 0.7 * denyut(LEDAK, LEDAK + 0.3, T))
    t = T - LEDAK
    f = 2.4 * (T - 155.3)
    p0 = PS + V(-2.1, 0, 1.6)
    s = 0.62 * min(f, 3.0)
    o = p0 + V(s, 0, 0)
    A = TIMUR - 0.55
    dru(m, T, o, A, (-0.45, 1.62, 0.62), (0.45, 1.62, 0.62), stik_=False, baju="resmi", feet=[(q, None) for q, _ in tapak(p0, (1, 0, 0), s, 0.62, TIMUR, 0.12)], bob=0.06 + 0.04 * abs(sin(pi * f)), lean=-0.06, rasa=dict(mata=1.15, senyum=0.35, alis=0.6, lirik=(0.6 * sin(3 * T), 0)))
    kue(m, o + rot(A) @ V(0, 1.68, 0.92) + V(0, 2.2 * max(0, t) - 3 * max(0, t) ** 2, 0), 0.95)
    gema(m, o + V(0.2, 0, 0), t, 22, 0.9, 1.6, ke=m.eye)
    debu(m, o, t, 3.0, 10)
    for j, (x, z, n_) in enumerate(((-4.7, -2.2, "ninja"), (3.6, -1.8, "ninjab"), (5.3, -2.8, "ninjac"))):
        kotak(m, PS + V(x, 0.70, z + 0.75), (1.7, 1.4, 1.1), CAT, (COKELAT, BATA, BULU_COKELAT)[j])
        y = 0.35 * ease(0, 0.2, t)
        tokoh(m, T, n_, PS + V(x, y, z), -0.12 * x, [(-0.45, 1.75, 0.45), (0.45, 1.75, 0.45)], baju="buka", id=f"ps{j}", bob=-0.55, rasa=dict(mata=1.0 + 0.4 * (t > 0), senyum=0.6 * (t < 0), alis=0.4))
    s_ = PS + V(1.6, 0, -2.6)
    kotak(m, PS + V(1.6, 0.65, -1.55), (2.6, 0.16, 1.2), CAT, COKELAT)
    for d in (-1, 1):
        m.rod(PS + V(1.6 + 1.1 * d, 0, -1.55), PS + V(1.6 + 1.1 * d, 0.6, -1.55), 0.09, CAT, COKELAT, 8)
    tokoh(m, T, "suzu", s_, -0.2, [(-0.16, 2.45, 0.45), (0.16, 2.60, 0.50)], skala=0.72, id="sz12", rasa=dict(mata=0.9, senyum=0.5))


def bubar(m, T):
    """Hasilnya."""
    suasana(m, T, PS + V(0, 3, 1), 0.08)
    r = np.random.default_rng(77).random((6, 70))

    def belepotan(k, H, benih, n=9):
        q = np.random.default_rng(benih).random((4, n))
        for j in range(n):
            x, y = 0.72 * (q[0, j] - 0.5), 0.66 * (q[1, j] - 0.42)
            bola(m, k + H @ K_.muka(x, y, 1.05, 0.020), V(0.10, 0.085, 0.045) * (0.7 + 0.8 * q[2, j]), CAT, H, 0.014, (MERAHMUDA, KERTAS)[j % 2], 13, 8)
    o = PS + V(0, 0, 1.3)
    kd = 1.0
    k, H, _ = dru(m, T, o, 0.0, (-0.45, 1.55, 0.60), (0.45, 1.55, 0.60), stik_=False, baju="resmi", rasa=dict(mata=0.85, senyum=-0.15, alis=0.1, lirik=(0.75 * ease(158.55, 158.7, T) - 0.75 * ease(158.0, 158.15, T) * (1 - ease(158.5, 158.6, T)), 0)))
    putar(m, o + V(0, 1.60, 0.85), [0.02, 0.62, 0.66, 0.02], [0, 0.0, 0.05, 0.06], CAT, KERTAS, garis=0.02, n=25)                      # piring kosong
    belepotan(k, H, 1, 5)
    for j, (x, z, n_) in enumerate(((-3.4, -0.6, "ninja"), (3.3, -0.7, "ninjab"), (-1.75, -1.6, "ninjac"))):
        q = PS + V(x, 0, z)
        k, H = tokoh(m, T, n_, q, -0.10 * x, [(-0.45, 1.35, 0.3), (0.45, 1.35, 0.3)], baju="buka", id=f"bb{j}", rasa=dict(mata=0.55 if int(T * 1.7 + j) % 3 else 1.0, senyum=-0.45))
        belepotan(k, H, 10 + j, 13)
    q = PS + V(1.75, 0, -0.5)
    k, H = tokoh(m, T, "suzu", q, -0.15, [(-0.18, 1.35, -0.3), (0.18, 1.35, -0.3)], skala=0.72, id="sz13", rasa=dict(mata=0.45, senyum=-0.55, marah=0.2))
    n0 = len(m.v)
    belepotan(V(0, 0, 0), H, 30, 14)
    for i in range(n0, len(m.v)):
        m.v[i][:, :3] = m.v[i][:, :3] * 0.72 + k
    for j in range(46):                                                        # krim di dinding
        x, y = -10 + 20 * r[0, j], 0.8 + 5.5 * r[1, j]
        bola(m, PS + V(x, y - 0.10 * (T - 157) * r[3, j], -5.70), V(0.36, 0.32, 0.08) * (0.4 + 0.9 * r[2, j]), CAT, garis=0.02, v=(MERAHMUDA, KERTAS)[j % 2], n=13, b=8)
    for j in range(24):
        bola(m, PS + V(-7 + 14 * r[4, j], 0.04, -3 + 6.5 * r[5, j]), V(0.30, 0.05, 0.24) * (0.5 + 0.8 * r[2, j]), CAT, garis=0.015, v=(MERAHMUDA, KERTAS)[j % 2], n=13, b=7)
    t = T - 158.62                                                             # sisa kue jatuh dari langit-langit
    y = max(3.92, 8.5 - 9.8 * max(0.0, t + 0.62) ** 2 * 1.4) if T > 158.0 else 9
    if T > 158.0:
        kue(m, o + V(0.02, y - 0.45, 0.05), 0.55, roll(0.12))


# ------------------------------------------------------------ kamera
def _letak(T, jenis):
    """Letak Dru di atas tubuh The Hush pada detik T, dipakai kamera."""
    from engine.core import Mesh
    m = Mesh()
    m.eye, m.uniforms, m.air = V(0, 0, 0), {}, type("U", (), {"emit": lambda *a: None})()
    if jenis == "lengan":
        h = raja_solo(m, T, KG + V(14.0, 7.0, 7.0), KG + V(-7.5, 1.6 + 1.6 * ease(127, 130, T), 1.5), lean=0.30, tunduk=0.10, noleh=-0.45)
        return h["lengan"](1, kw(T, (126.2, 0.98), (127.2, 0.74), (129.2, 0.28), (130.4, 0.04), (131, 0.0)))
    return raja_solo(m, T, KG + V(12.0, 8.0, 9.0), KG + V(-8.0, 8.0, 8.0), lean=0.17 if T < 139 else 0.10)["K"](0.0, 0.50, 0.12)


def ikut(jenis, *k):
    """Kunci kamera (detik, geser mata, geser titik lihat, lensa, miring) relatif terhadap Dru."""
    return [(t, tuple(_letak(t, jenis) + V(*e)), tuple(_letak(t, jenis) + V(*q)), f, *b) for t, e, q, f, *b in k]


SHOTS = [
    bidik("kait", di(KG, (0, (-0.7, 1.3, -10.2), (0, 5.0, 1.0), 62, 2), (1.5, (-0.5, 1.5, -9.4), (0, 4.7, 1.0), 60, 0), (2.7, (-0.8, 2.2, -6.6), (-0.1, 3.0, 0.4), 51, -1), (5.05, (-0.9, 2.3, -5.6), (-0.1, 2.85, 0.4), 48, 0)), "gelap_", tuple(KG), 26, 0.24, ((0.0, 0.8),)),
    bidik("pawai", di(ST, (5.0, (-3.6, 1.6, 9.6), (0.2, 2.6, -1.5), 54, -2), (6.4, (-1.6, 2.0, 9.4), (0.1, 2.9, 0.5), 53, 0), (7.4, (0.6, 2.2, 10.6), (0.0, 3.8, 2.6), 55, 1), (8.15, (0.9, 2.4, 12.0), (0.0, 4.4, 3.2), 56, 0)), "sore_", tuple(ST), 24, 0.24),
    bidik("tiba", di(DS, (8.1, (15, 27, 34), (-1, 4, -10), 56, 3), (9.3, (9, 15, 25), (0, 5, -5), 56, 0), (10.4, (3.4, 5.0, 14.5), (0, 4.4, 0), 57, -1), (11.0, (2.6, 3.4, 11.8), (0, 2.8, 0), 56, 0), (12.05, (1.8, 2.8, 11.2), (0.0, 2.7, 0), 54, 0)), "siang", tuple(DS), 26, 0.22, ((9.4, 10.8),)),
    bidik("langkah", di(DS, (12.0, (1.6, 0.8, 5.4), (0.1, 0.12, 1.4), 38, 0), (12.6, (1.5, 0.8, 5.4), (0.15, 0.20, 1.4), 40, 0), (13.1, (1.3, 2.6, 11.6), (0.0, 3.2, 0.4), 56, 2), (14.55, (0.9, 3.0, 12.8), (0.0, 3.4, 0.2), 56, 0)), "siang", tuple(DS), 24, 0.26, ((12.6, 13.2),), ((12.72, 13.2),)),
    bidik("hadiah", di(DS, (14.5, (-1.0, 2.5, 8.2), (0.0, 2.5, 0.6), 49, 1), (16.8, (0.1, 2.6, 7.2), (0.05, 2.65, 0.8), 47, 0), (19.05, (1.0, 2.6, 6.8), (0.0, 2.6, 0.9), 47, -1)), "siang", tuple(DS), 20, 0.26),
    bidik("suzu_datang", di(DS, (19.0, (0.9, 1.7, 10.6), (0.4, 2.35, 1.2), 50, 0), (21.6, (0.5, 1.75, 9.4), (0.05, 2.35, 1.3), 48, 0), (23.4, (0.2, 1.9, 8.8), (-0.05, 2.4, 1.3), 47, 0), (25.25, (-0.1, 2.0, 8.4), (-0.15, 2.45, 1.3), 46, 0)), "siang", tuple(DS), 20, 0.27),
    bidik("sepatu_empuk", di(DS, (25.2, (-1.4, 1.5, 9.8), (0.3, 2.2, 1.2), 50, -2), (27.65, (0.5, 1.3, 9.8), (0.8, 2.2, 1.2), 50, 0)), "siang", tuple(DS), 20, 0.25),
    bidik("bantal_", di(DS, (27.6, (-0.7, 2.2, 9.4), (0.45, 2.4, 0.8), 49, 1), (28.45, (-0.3, 2.2, 8.8), (0.45, 2.4, 0.8), 49, 0)), "siang", tuple(DS), 20, 0.25),
    bidik("jinjit", di(DS, (28.4, (-3.5, 2.6, 3.6), (-11.6, 1.0, -6.8), 50, 1), (30.15, (-4.6, 2.2, 2.6), (-11.0, 1.2, -6.4), 47, 0)), "siang", tuple(DS + V(-11, 0, -6)), 20, 0.25),
    bidik("bersin", di(DS, (30.1, (0.5, 2.7, 6.2), (0.0, 2.8, 1.2), 46, 0), (30.8, (0.4, 2.7, 6.0), (0.0, 2.8, 1.2), 46, 0), (31.05, (1.5, 7.0, 16.0), (0.0, 3.2, 0.0), 56, 1), (31.45, (3.0, 13.0, 25.0), (0.0, 2.0, -3.0), 58, 2)), "siang", tuple(DS), 26, 0.24, ((30.85, 31.4),), ((30.86, 31.3),)),
    bidik("permisi", di(LB, (31.4, (1.6, 2.4, 9.0), (0.2, 2.6, 0.0), 49, -1), (33.0, (1.1, 2.5, 7.4), (0.3, 2.6, 0.0), 46, 0), (34.45, (0.9, 2.5, 6.6), (0.35, 2.6, 0.0), 45, 0)), "siang", tuple(LB), 22, 0.27),
    bidik("aturan", di(KG, (34.4, (-4.6, 1.4, 13.6), (0.2, 4.6, -4), 58, -2), (36.6, (-2.0, 1.7, 12.2), (0.1, 4.6, -4), 57, 0), (37.4, (0.2, 3.4, 14.0), (0.0, 5.0, -5), 56, 0), (39.05, (1.6, 6.8, 17.6), (0.0, 5.0, -6), 55, 1)), "sore_", tuple(KG), 26, 0.24),
    bidik("senyap", di(HT, (39.0, (1.7, 1.25, 3.5), (0.0, 0.78, 0.0), 44, 1), (40.3, (1.3, 1.25, 3.2), (0.0, 0.80, 0.0), 43, 0), (41.45, (0.5, 1.5, 4.2), (0.0, 1.5, -2.0), 48, 0)), "gelap", tuple(HT), 18, 0.20),
    bidik("raja_datang", di(HT, (41.4, (1.8, 1.1, 5.2), (0.0, 3.6, -11), 50, 2), (43.6, (0.9, 1.3, 4.2), (0.0, 4.0, -9), 50, 0), (45.4, (-1.2, 2.2, 6.4), (0.0, 3.8, -8.5), 54, 0), (47.45, (-3.0, 3.4, 7.6), (0.0, 3.6, -8.5), 55, -1)), "gelap", tuple(HT + V(0, 0, -6)), 24, 0.22),
    bidik("korban", di(HT, (47.4, (0.2, 2.0, 9.2), (0.35, 3.1, 0.0), 52, 1), (48.4, (-0.3, 2.1, 8.6), (0.25, 3.0, 0.0), 51, 0), (49.45, (-0.9, 2.2, 8.0), (0.0, 2.9, 0.0), 50, -1)), "gelap", tuple(HT), 20, 0.24),
    bidik("terjun", di(HT, (49.4, (4.5, 1.3, 11.5), (0.0, 8.6, -1.0), 62, 4), (50.2, (3.0, 1.5, 11.0), (0.0, 4.4, -2.0), 61, 1), (51.0, (0.8, 2.4, 10.2), (0.0, 2.9, -4.0), 58, -2), (52.3, (-1.6, 3.0, 9.0), (0.0, 2.6, -5.0), 57, 0)), "gelap", tuple(HT + V(0, 0, -2)), 26, 0.20, ((49.4, 51.6),)),
    bidik("serang", busur(*[(t, HT + V(0, 0, 0), a, r, y, HT + V(0, 2.5, -0.4), f, b) for t, a, r, y, f, b in ((52.2, -34, 9.6, 1.8, 56, -4), (53.2, -4, 8.6, 1.5, 57, 0), (54.65, 42, 9.2, 2.6, 57, 4))]), "gelap", tuple(HT), 24, 0.20, ((52.3, 54.6),)),
    bidik("serang_atas", di(HT, (54.6, (-3.0, 1.8, 11.4), (0.5, 6.6, 0.0), 62, -5), (55.6, (0.4, 3.0, 11.6), (0.0, 7.0, 0.0), 62, 1), (57.0, (3.2, 4.4, 11.0), (0.0, 6.4, 0.0), 61, 5)), "gelap", tuple(HT), 24, 0.20, ((54.7, 56.9),)),
    bidik("tembus", di(HT, (56.95, (0.0, 2.2, 6.6), (-0.1, 2.5, 0.0), 50, 0), (58.6, (0.7, 2.2, 6.2), (0.1, 2.5, 0.0), 49, 1), (59.05, (0.5, 2.3, 7.0), (0.0, 2.6, 0.0), 51, 0), (60.15, (-0.2, 2.6, 9.6), (-0.8, 2.6, 0.0), 54, -2)), "gelap", tuple(HT), 20, 0.24, ((59.1, 59.7),), ((59.22, 59.5),)),
    bidik("menyelinap", di(HT, (60.1, (0.4, 1.9, 12.8), (-1.3, 2.1, 4.6), 48, 0), (61.4, (0.8, 1.5, 11.9), (-0.4, 1.9, 5.0), 47, 0), (61.95, (0.9, 1.1, 11.4), (-0.1, 1.75, 5.2), 47, 0), (62.45, (0.9, 1.4, 12.2), (0.0, 2.1, 5.0), 50, 0)), "gelap", tuple(HT + V(0, 0, 4)), 20, 0.25, (), ((62.06, 62.4),)),
    bidik("membatu", di(HT, (62.4, (0.6, 5.4, 14.6), (0.0, 2.6, -2.0), 58, 2), (63.4, (-0.4, 3.6, 11.8), (0.0, 2.5, -2.0), 57, 0), (64.3, (-1.4, 2.3, 8.4), (-0.4, 2.4, 0.6), 53, -1), (66.25, (-1.7, 2.4, 9.2), (-0.2, 2.5, 0.0), 54, 0)), "gelap", tuple(HT), 24, 0.22, ((62.4, 63.4),)),
    bidik("perintah", di(HT, (66.2, (1.0, 1.75, 14.4), (-0.05, 2.3, 6.2), 46, 0), (68.6, (0.5, 1.8, 13.8), (-0.05, 2.3, 6.2), 45, 0), (71.0, (0.1, 1.9, 13.2), (-0.05, 2.35, 6.2), 44, 0)), "gelap", tuple(HT + V(0, 0, 6)), 18, 0.27),
    bidik("akhirnya", di(HT, (70.95, (0.7, 1.3, 7.6), (0.0, 2.6, 1.4), 47, -2), (72.0, (0.2, 1.4, 6.9), (0.0, 2.6, 1.4), 46, 0), (73.35, (-0.4, 1.5, 6.2), (0.0, 2.7, 1.4), 45, 1)), "gelap", tuple(HT), 18, 0.26),
    bidik("genderang_bambu", busur(*[(t, HT + V(-0.8, 0, -1.5), a, r, y, HT + V(-0.7, 2.7, -1.0), f, b) for t, a, r, y, f, b in ((73.3, -30, 7.6, 1.7, 53, -4), (74.4, 4, 8.0, 2.1, 54, 0), (75.65, 40, 9.2, 3.0, 56, 4))]), "gelap", tuple(HT), 24, 0.20, ((73.4, 75.6),)),
    bidik("suzu_menari", busur(*[(t, HT + V(0, 0, 1.0), a, r, y, HT + V(0, 1.75, 1.0), f, b) for t, a, r, y, f, b in ((75.6, 30, 8.4, 3.2, 51, 4), (76.6, 8, 7.8, 2.6, 51, 0), (77.65, -40, 8.4, 2.2, 51, -4))]), "gelap", tuple(HT), 22, 0.20, ((75.7, 77.6),)),
    bidik("rantai", di(HT, (77.6, (-7.0, 1.7, 9.6), (-9.0, 2.5, 0), 57, -4), (78.6, (0.0, 1.8, 9.4), (1.0, 2.6, 0), 57, 0), (79.65, (8.0, 2.4, 9.8), (7.6, 2.6, 0), 58, 4)), "gelap", tuple(HT), 26, 0.20, ((77.6, 79.6),)),
    bidik("hentakan", di(HT, (79.6, (-1.8, 1.4, 9.4), (0.0, 2.9, 0.5), 54, -3), (80.8, (-0.6, 1.2, 9.6), (0.0, 4.4, 0.5), 56, 0), (HENTAK, (0.0, 1.8, 10.0), (0.0, 3.2, 0.5), 57, 0), (82.15, (0.8, 6.4, 14.4), (0.0, 2.0, -0.5), 58, 2)), "gelap", tuple(HT), 28, 0.20, ((80.8, 82.0),), ((81.55, 82.05),)),
    bidik("telan", di(HT, (82.1, (0.0, 2.2, 13.0), (0.1, 3.2, -1.0), 55, 0), (83.4, (0.3, 2.3, 12.4), (0.3, 3.4, -2.0), 54, 0), (84.5, (0.6, 2.4, 11.0), (0.8, 3.8, -4.0), 53, 1), (85.45, (0.8, 2.5, 10.2), (1.1, 4.1, -5.0), 52, 1)), "gelap", tuple(HT), 24, 0.22),
    bidik("bisu", di(HT, (85.4, (0.4, 2.1, 11.4), (0.2, 2.25, 4.2), 47, 0), (87.3, (0.1, 2.2, 10.8), (0.15, 2.3, 4.2), 46, 0), (89.45, (-0.3, 2.3, 10.2), (0.1, 2.4, 4.2), 46, 0)), "gelap", tuple(HT + V(0, 0, 3)), 20, 0.27),
    bidik("tumbuh", di(HT, (89.4, (0.9, 1.0, 11.8), (0.2, 4.6, -4.0), 57, 0), (90.8, (0.4, 0.95, 12.2), (0.2, 8.4, -6.0), 62, -1), (92.95, (0.0, 0.9, 12.8), (0.2, 14.5, -9.0), 68, -2)), "gelap", tuple(HT), 30, 0.22),
    bidik("jadi_asap", di(HT, (92.85, (-2.2, 1.9, 12.6), (-0.6, 2.5, 2.0), 51, 0), (94.1, (0.0, 2.0, 12.2), (0.1, 2.5, 2.0), 50, 0), (95.25, (2.0, 2.1, 12.2), (0.6, 2.5, 2.0), 50, 0)), "gelap", tuple(HT), 20, 0.24),
    bidik("suzu_hilang", di(HT, (95.2, (0.7, 1.6, 12.8), (0.0, 2.3, 5.6), 46, 0), (97.35, (0.2, 1.6, 12.2), (0.0, 2.3, 5.6), 45, 0)), "gelap", tuple(HT + V(0, 0, 5)), 18, 0.27),
    bidik("tekad", di(HT, (97.3, (-1.6, 1.9, 10.6), (0.0, 2.6, 5.2), 47, 1), (98.8, (-0.6, 2.1, 10.2), (0.0, 2.6, 5.2), 45, 0), (100.2, (0.3, 2.2, 10.2), (0.35, 2.5, 5.2), 46, -1)), "gelap", tuple(HT + V(0, 0, 4)), 20, 0.26),
    bidik("jembatan_kejar", [(t, tuple(JB + V(x + dx, y, z)), tuple(JB + V(x + ax, ay, 0)), f, b) for t, x, dx, y, z, ax, ay, f, b in ((100.15, -1.5, 5.5, 2.6, 10.0, 0.0, 2.8, 56, 3), (101.2, 9.2, 6.2, 2.2, 9.6, -0.6, 3.0, 57, 0), (102.3, 20.4, 3.0, 3.0, 11.6, -1.6, 4.2, 62, -3), (103.4, 31.6, 1.0, 4.4, 12.0, -1.4, 4.0, 60, 0))], "gelap", tuple(JB + V(16, 0, 0)), 34, 0.20, ((100.2, 103.3),), ((102.35, 102.8),)),
    bidik("tangga", di(KG, (103.35, (2.6, 1.9, 1.5), (0.0, 3.4, 12.0), 58, 2), (104.6, (1.8, 1.6, -1.6), (0.0, 7.0, 12.0), 63, 0), (105.95, (1.0, 1.4, -5.6), (0.0, 9.0, 12.0), 64, -2)), "gelap_", tuple(KG), 28, 0.22),
    bidik("ayun", di(KG, (105.9, (6.4, 1.6, -7.0), (0.6, 3.4, 3.0), 57, 2), (107.0, (5.8, 1.5, -7.0), (0.8, 3.5, 4.0), 56, 0), (107.75, (5.0, 1.6, -7.2), (0.8, 3.4, 3.4), 56, -2)), "gelap_", tuple(KG), 24, 0.22),
    bidik("gong_kena", di(KG, (107.72, (6.6, 2.0, 11.0), (0.6, 4.6, -3.0), 57, 0), (108.2, (6.2, 2.2, 9.0), (0.4, 5.0, -5.0), 58, 1), (108.6, (6.6, 2.6, 10.6), (0.2, 5.2, -5.0), 60, -2)), "gelap", tuple(KG), 24, 0.21, ((107.8, 108.5),), ((108.28, 108.6),)),
    bidik("telan_gong", di(KG, (108.55, (3.4, 2.4, -7.4), (0.2, 7.4, 12.0), 65, -2), (109.8, (3.0, 2.1, -7.2), (0.2, 8.4, 12.0), 65, 0), (110.9, (2.6, 2.2, -7.0), (0.8, 5.6, 9.0), 62, 0), (112.0, (2.4, 2.4, -7.0), (2.0, 3.0, 5.0), 58, 2)), "gelap_", tuple(KG), 30, 0.21, ((111.0, 111.9),), ((111.16, 111.5),)),
    bidik("tindih", di(KG, (111.95, (4.6, 1.5, -5.4), (0.9, 3.0, 3.0), 56, 2), (114.0, (4.2, 1.4, -5.4), (0.8, 3.3, 3.0), 55, 0), (115.9, (3.6, 1.35, -5.2), (0.8, 3.2, 3.0), 53, -1), (116.7, (3.4, 1.35, -5.1), (0.8, 3.0, 3.0), 52, -1)), "gelap_", tuple(KG), 26, 0.24),
    bidik("detak", di(KG, (116.65, (1.5, 4.6, 3.2), (0.62, 0.8, -0.55), 44, 0), (117.7, (1.2, 4.4, 2.9), (0.62, 0.8, -0.60), 42, 0), (118.85, (0.9, 4.2, 2.6), (0.62, 0.8, -0.65), 41, 0)), "gelap", tuple(KG), 14, 0.26),
    bidik("menjalar", di(KG, (118.8, (3.6, 5.6, -6.6), (0.2, 2.5, 2.2), 58, 0), (120.6, (4.8, 6.2, -7.8), (0.0, 3.6, 3.2), 61, 0), (122.6, (4.0, 6.0, -8.2), (0.5, 4.0, 3.6), 62, 0), (124.05, (2.6, 5.4, -7.6), (0.7, 3.4, 3.0), 60, 0)), "gelap_", tuple(KG), 26, 0.22),
    bidik("bebas", di(KG, (124.0, (3.4, 1.6, 4.4), (0.5, 1.1, 0.2), 44, 0), (125.25, (3.0, 1.5, 4.0), (0.5, 1.1, 0.2), 43, 0), (125.6, (3.6, 1.5, 7.0), (0.4, 3.2, 0.6), 56, 2), (126.25, (3.2, 1.7, 6.6), (0.5, 2.7, 0.8), 52, 0)), "gelap", tuple(KG), 20, 0.24, ((125.3, 125.9),), ((125.30, 125.7),)),
    bidik("naik_lengan", ikut("lengan", (126.2, (-8.0, 2.4, -7.0), (1.8, 1.8, 1.0), 57, 4), (127.6, (-8.6, 3.2, -8.0), (2.2, 1.6, 1.4), 58, 0), (129.2, (-7.4, 4.0, -9.6), (2.2, 1.4, 1.0), 58, -2), (130.9, (-5.4, 3.4, -11.0), (1.8, 1.8, 0.0), 58, 0)), "gelap_", tuple(KG + V(0, 0, 6)), 32, 0.21, ((126.3, 130.8),)),
    bidik("di_kepala", ikut("kepala", *[(t, (r * sin(np.deg2rad(a)), y, r * cos(np.deg2rad(a))), (0, ya, 0), f, b) for t, a, r, y, ya, f, b in ((130.8, 216, 12.5, 2.2, 0.0, 56, -3), (131.7, 196, 12.0, 1.2, 0.3, 58, 0), (132.15, 183, 12.6, 1.0, 1.3, 59, 0), (132.7, 168, 12.0, 0.8, 0.1, 57, 1), (133.45, 148, 12.5, 1.8, 0.0, 56, 3))]), "gelap_", tuple(KG + V(0, 0, 10)), 32, 0.21, ((130.9, 133.3),)),
    bidik("kawan", di(KG, (133.4, (-3.6, 1.6, -6.8), (0.0, 3.8, 3.0), 62, -2), (134.8, (-0.6, 1.5, -7.2), (0.3, 5.4, 5.0), 65, 0), (136.75, (3.8, 1.9, -7.0), (0.6, 5.6, 5.0), 65, 3)), "gelap_", tuple(KG), 32, 0.21, ((134.8, 136.6),)),
    bidik("makin_cepat", ikut("kepala", (136.7, (3.4, 1.6, -7.4), (0, 1.55, 0), 50, 3), (138.0, (0.8, 1.7, -7.0), (0, 1.65, 0), 46, 0), (139.25, (-1.6, 1.8, -6.0), (0, 1.8, 0), 43, -3)), "gelap_", tuple(KG + V(0, 0, 14)), 30, 0.22, ((136.8, 139.2),)),
    bidik("puncak", ikut("kepala", (139.2, (-1.6, -2.4, -11.5), (0, 0.8, 0), 56, -2), (140.1, (-1.4, -2.6, -11.5), (0, 2.6, 0), 57, 0), (140.9, (-1.0, 6.4, -11.0), (-0.3, 13.2, 1.0), 55, 2), (141.55, (-0.6, 11.0, -10.0), (-0.5, 16.8, 2.0), 50, 1)), "gelap_", tuple(KG + V(0, 0, 14)), 40, 0.21, ((140.1, 141.2),)),
    bidik("tendang", di(KG, (141.45, (-7.0, 23.0, 43.0), (-0.8, 22.5, 28.0), 59, -4), (141.8, (-8.0, 19.5, 40.0), (-0.2, 15.0, 23.0), 57, 0), (142.02, (-8.5, 17.5, 37.5), (0.0, 12.6, 20.0), 56, 0), (142.22, (-9.0, 17.0, 37.5), (0.0, 11.5, 15.0), 57, 2)), "gelap", tuple(KG), 40, 0.20, ((141.5, 142.2),), ((142.02, 142.2),)),
    bidik("hantam", di(KG, (142.17, (-23.0, 6.0, 9.0), (0.0, 10.0, 11.0), 63, -2), (142.55, (-23.0, 5.0, 9.0), (0.0, 7.4, -3.2), 58, 2), (143.55, (-24.5, 5.4, 10.0), (0.0, 7.8, -2.8), 60, 0)), "gelap", tuple(KG), 34, 0.20, ((142.17, 143.0),), ((142.55, 143.1),)),
    bidik("ambyar", di(KG, (143.5, (1.4, 2.0, -7.0), (0.0, 7.4, 12.0), 62, 0), (144.5, (0.6, 2.4, -7.6), (0.0, 7.0, 12.0), 63, 0), (145.8, (-0.2, 3.0, -8.2), (0.0, 5.6, 10.0), 62, 0)), "gelap_", tuple(KG), 30, 0.21),
    bidik("sungai", di(DS, (145.75, (-7.0, 12.0, 24.0), (-9.0, 5.0, -20.0), 58, 3), (147.4, (-8.4, 8.6, 12.0), (-11.0, 3.0, -40.0), 55, 0), (149.75, (-9.4, 7.4, 2.0), (-12.8, 2.4, -58.0), 51, -2)), "terbit", tuple(DS + V(-6, 0, -6)), 34, 0.22, ((146.0, 149.6),)),
    bidik("sorak", di(DS, (149.7, (-1.6, 2.2, 10.8), (0.0, 3.0, 0.0), 57, -2), (150.6, (0.2, 2.6, 10.2), (0.0, 3.2, 0.0), 57, 0), (151.55, (1.6, 3.2, 10.6), (0.0, 3.2, 0.0), 57, 2)), "terbit", tuple(DS), 24, 0.24),
    bidik("resmi", di(DS, (151.5, (0.5, 1.9, 7.8), (0.0, 2.1, 1.4), 48, 0), (153.15, (0.0, 2.0, 7.0), (-0.1, 2.2, 1.4), 47, 0)), "terbit", tuple(DS), 18, 0.27),
    bidik("misi", di(DS, (153.1, (-0.9, 2.5, 7.4), (0.1, 2.5, 1.2), 47, 0), (155.4, (-0.2, 2.5, 6.4), (0.0, 2.55, 1.3), 45, 0)), "siang", tuple(DS), 18, 0.27),
    bidik("pesta", di(PS, (155.35, (-0.8, 2.6, 12.0), (-0.3, 2.7, 0.0), 53, 0), (156.4, (-0.1, 2.5, 11.6), (0.0, 2.7, 0.0), 53, 0), (157.0, (0.0, 2.6, 12.2), (0.0, 2.9, 0.0), 55, 0)), "siang", tuple(PS + V(0, 0, 40)), 12, 0.25, (), ((156.62, 156.95),)),
    bidik("bubar", di(PS, (156.95, (0.0, 2.3, 9.4), (0.0, 2.55, 0.4), 52, 0), (158.3, (0.0, 2.35, 8.4), (0.0, 2.6, 0.6), 50, 0), (159.6, (0.0, 2.4, 7.8), (0.0, 2.65, 0.7), 49, 0)), "siang", tuple(PS + V(0, 0, 40)), 12, 0.26),
]
ISI = {s.name: globals()[s.name] for s in SHOTS}


def animate(m, t):
    ISI[m.shot](m, t)


CUES = [                                                                       # isyarat bawaan mesin; ski, wind, rumble tidak dipakai (terdengar seperti desis)
    (0.02, "thump"), (0.02, "crack"), (0.72, "thump"), (2.75, "chime"), (4.95, "chime"), *[(round(5.0 + 0.54 * j, 2), "step") for j in range(5)], (7.3, "chime"), (7.75, "pass"),
    (9.6, "pass"), (10.62, "thump"), *[(t, "click") for t in (10.80, 11.02, 11.20, 11.32, 11.45)], (12.72, "thump"), (12.72, "crack"), (13.5, "click"), *[(t, "thump") for t in GARUK],
    (19.4, "step"), (19.9, "step"), (20.4, "step"), (22.95, "click"), (24.45, "click"), (26.72, "thump"), (27.22, "thump"), (28.05, "thump"), (28.6, "step"), (29.0, "step"), (29.4, "step"),
    (30.86, "thump"), (30.86, "crack"), (32.0, "click"), (36.1, "click"), (37.0, "click"), *[(round(40.45 + 0.17 * j, 2), "click") for j in range(4)],
    (43.95, "thump"), (47.5, "pass"), *[(t, "pass") for t in (49.6, 49.95, 50.3)], *[(t, "click") for t in (52.85, 53.55, 54.35)], (55.0, "pass"), (55.9, "pass"), (59.2, "pass"),
    *[(round(60.3 + 0.42 * j, 2), "step") for j in range(4)], (62.06, "crack"), (62.06, "click"), (64.3, "crack"), (69.05, "click"), (71.6, "pass"),
    *[(float(q), "thump") for q in TB[:17]], *[(float(q), "crack") for q in TB[2:13]], (80.8, "pass"), (81.55, "crack"),
    (86.7, "click"), (91.9, "thump"), (98.95, "click"), *[(round(100.2 + 0.16 * j, 2), "step") for j in range(20)], (102.35, "thump"), (102.35, "crack"),
    *[(round(103.5 + 0.2 * j, 2), "step") for j in range(11)], (107.75, "pass"), (108.28, "thump"), (108.28, "crack"), (111.05, "pass"), (111.18, "thump"), (112.05, "thump"),
    (125.30, "crack"), (125.30, "thump"), (125.75, "chime"), *[(float(q), "click") for q in SOLO[::2]], *[(t, "crack") for t in (135.32, 135.67, 136.02, 136.37)],
    (127.95, "pass"), (131.95, "pass"), (140.1, "pass"), (141.0, "chime"), (141.6, "pass"), (142.02, "thump"), (142.02, "crack"), (142.55, "thump"), (142.55, "crack"), (143.55, "crack"), (143.8, "chime"), (144.4, "chime"), (145.0, "chime"),
    (146.4, "chime"), (148.9, "chime"), (149.4, "chime"), (152.2, "chime"), (153.55, "pass"), (154.1, "click"), *[(round(155.35 + 0.42 * j, 2), "step") for j in range(3)], (156.62, "thump"), (156.62, "crack"), (158.05, "click"), (158.62, "thump")]
scene = Scene(length=159.5, fps=30, music=0.0, audio_start=0, shots=SHOTS, world=dunia, animate=animate, cast=tuple(K_.SPEC.values()),
              shader=Path(__file__).with_name("rimba.glsl").read_text(encoding="utf-8"), cues=sorted(CUES))
