"""The Last War Between Ninja and Samurai (Part 1): dua sahabat dari klan Matahari dan klan Bulan diadu domba. Cerita fiksi, serius, penuh aksi.
Tempat: danau beku (0,0,0), jembatan malam (0,0,1000), sungai musim gugur (1000,0,0), benteng terbakar (-1000,0,0), kota beku (0,0,-1000), perkemahan samurai (1000,0,1000), perkemahan ninja (-1000,0,1000)."""
import sys
from functools import lru_cache
from math import cos, exp, pi, sin
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "umum"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine.animation import steps  # noqa: E402
from engine.camera import Shot  # noqa: E402
from engine.core import V, ease, eye3, lerp, roll, rot, roundmesh, tilt, unit, up  # noqa: E402
from engine.lighting import SUNS  # noqa: E402
from engine.scene import Scene  # noqa: E402
import tokoh as K_  # noqa: E402
from alam import *  # noqa: E402,F403
from tokoh import bicara  # noqa: E402
from scipy.interpolate import PchipInterpolator  # noqa: E402

SUNS.update(danau=((-0.35, 0.55, 0.76), 0.10, 0.52), danau_=((0.35, 0.55, -0.76), 0.10, 0.52), gugur=((-0.48, 0.42, 0.77), 0.62, 0.0), gugur_=((0.48, 0.42, -0.77), 0.62, 0.0), malam=((0.36, 0.55, 0.75), 0.0, 0.94), malam_=((-0.36, 0.55, -0.75), 0.0, 0.94), fajar=((0.62, 0.34, 0.70), 0.45, 0.30))
DN, JB, SG, KS, KT, KM, KN = V(0, 0, 0), V(0, 0, 1000.0), V(1000.0, 0, 0), V(-1000.0, 0, 0), V(0, 0, -1000.0), V(1000.0, 0, 1000.0), V(-1000.0, 0, 1000.0)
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


def bidang(m, c, r, bahan, v=0, n=61):
    a = np.linspace(-1, 1, n)
    a = np.sign(a) * np.abs(a) ** 1.5 * r
    X, Z = np.meshgrid(a, a)
    p = np.stack((X, 0 * X, Z), 2) + c
    if np.cross(p[1, 0] - p[0, 0], p[0, 1] - p[0, 0])[1] < 0:
        p = p[:, ::-1]
    m.add(p, bahan, v, np.broadcast_to(up, p.shape), p, False)


# ------------------------------------------------------------ dunia
BUKIT = V(0, 11.0, -66.0)                                                      # tempat biksu berdiri


def bukit_salju(m, c, r, h, benih=0, bahan=SALJU):
    a = np.linspace(0, 2 * pi, 61)[None]
    t = np.linspace(0, 1, 19)[:, None]
    q = np.random.default_rng(benih).random(4) * 6
    f = 1 + .12 * np.sin(3 * a + q[0]) + .07 * np.sin(7 * a + q[1])
    rr = r * (1 - t) * f + .01
    y = h * (.5 - .5 * np.cos(pi * np.clip(t * 1.25, 0, 1))) + 0 * a
    p = np.stack((rr * np.sin(a), y, rr * np.cos(a)), 2) + c
    n = K_.normals(p)
    if n[9, 0, 1] < 0:
        p, n = p[:, ::-1], K_.normals(p[:, ::-1])
    m.add(p, bahan, 0, n, p)


BATU = [(-19, -6, 2.6), (22, 5, 2.2), (-27, 15, 3.0), (31, -14, 2.7), (15, 27, 2.0), (-12, 31, 2.4)]
KETIK = np.random.default_rng(20)


def lautan_prajurit(m, gaya, sisi, n=950, benih=0):
    """Ribuan prajurit di kejauhan, hanya siluet."""
    r = np.random.default_rng(benih).random((3, n))
    p = np.stack((sisi * (70 + 95 * r[0]), 0 * r[0], -80 + 165 * r[1]), 1)
    def f(m_):
        w = MERAH if gaya == "sam" else NAVY
        putar(m_, V(0, 0, 0), [.50, .60, .40, .02], [0, .8, 2.1, 2.3], CAT, w, garis=0, n=6)
        m_.ball(V(0, 2.75, 0), .55, CAT, ARANG if gaya == "sam" else w, n=6, m=5)
        m_.rod(V(.6, .6, 0), V(.6, 4.4, 0), .07, PIJAR, 0 if gaya == "sam" else 4, 4)
    Cetakan(f).taruh(m, DN + p, 0 * r[0], 1.0 + .15 * r[2])


def rumah_atap():
    """Atap yang dikejar-kejar: (x, y, z, lebar, dalam, hadap)."""
    return [(-30, 7.0, 0, 13, 9, 0.0), (-16.5, 8.6, -1.2, 12, 9, .06), (-3.5, 7.4, .8, 12, 9, -.05), (10.5, 9.4, 0, 13, 9.5, 0.0), (26, 8.0, -1.0, 13, 9, .04), (41, 9.0, .5, 13, 9, 0.0)]


def jembatan_kayu(m, c, putus=0.0):
    """Jembatan lengkung merah sepanjang x dari -12 ke 12. putus = lebar celah di tengah."""
    y = lambda x: 2.2 * (1 - (x / 12.0) ** 2)
    for x in np.arange(-12, 12.01, .62):
        if abs(x) < putus:
            continue
        a = float(np.arctan(-2.2 * 2 * x / 144))
        kotak(m, c + V(x, y(x) - .12, 0), (.56, .20, 5.0), CAT, COKELAT, roll(a), .03)
    for z in (-2.35, 2.35):
        for x in np.arange(-12, 12.01, 2.0):
            if abs(x) < putus:
                continue
            t_ = 1.35 if z < 0 or abs(x) > 11 else .22                         # sisi depan hanya berbibir rendah
            m.rod(c + V(x, y(x) - .2, z), c + V(x, y(x) + t_, z), .14, CAT, MERAH, 9)
            m.rod(c + V(x, y(x) - .2, z), c + V(x, y(x) + t_, z), .18, 3, 0, 9)
            if t_ < 1:
                continue
            bola(m, c + V(x, y(x) + 1.45, z), V(.20, .20, .20), CAT, garis=.03, v=EMAS, n=11, b=8)
        for h_ in (.62, 1.15) if z < 0 else (.12,):
            xs = np.linspace(-12, 12, 25)
            for x0, x1 in zip(xs, xs[1:]):
                if min(abs(x0), abs(x1)) >= putus:
                    m.rod(c + V(x0, y(x0) + h_, z), c + V(x1, y(x1) + h_, z), .085, CAT, MERAH, 7)
                    m.rod(c + V(x0, y(x0) + h_, z), c + V(x1, y(x1) + h_, z), .120, 3, 0, 7)
    for x in (-9.5, 9.5):
        for z in (-2.0, 2.0):
            m.rod(c + V(x, -3.4, z), c + V(x, y(x) - .2, z), .28, CAT, BATA, 9)


Y_JEMB = lambda x: 2.2 * (1 - (x / 12.0) ** 2)


def dunia(m):
    # danau beku dan bukit biksu
    bidang(m, DN, 330, DANAU)
    bukit_salju(m, DN + V(0, -.4, -70), 44, 11.6, 3)
    for x, z, r, h, b in ((-120, -150, 90, 46, 5), (105, -165, 95, 54, 6), (-10, -210, 120, 70, 7), (190, -60, 80, 40, 8), (-195, -50, 85, 42, 9), (-150, 120, 80, 34, 12), (150, 125, 80, 36, 13)):
        bukit_salju(m, DN + V(x, -2, z), r, h, b)
    lautan_prajurit(m, "sam", -1, 900, 1)
    lautan_prajurit(m, "nin", 1, 900, 2)
    pohon_mati(m, DN + BUKIT + V(5.4, -.6, -3.2), 10.0, 2)
    pohon_mati(m, DN + BUKIT + V(-7.5, -1.2, -5.0), 7.0, 5)
    torii(m, DN + BUKIT + V(0, -.7, -7.0), 1.35)
    # jembatan malam
    bidang(m, JB + V(0, -3.2, 0), 330, DANAU)
    for s in (-1, 1):
        bukit_salju(m, JB + V(34 * s, -3.6, 0), 27, 4.6, 14 + s)
        bukit_salju(m, JB + V(62 * s, -3.6, -52), 40, 17, 17 + s)
    bukit_salju(m, JB + V(0, -4, -140), 90, 40, 21)
    jembatan_kayu(m, JB)
    for x, z, h, b in ((-17, -7, 8, 1), (-21, 5, 9, 3), (17, -8, 9, 4), (22, 4, 8, 6), (-28, -14, 10, 7), (29, -15, 11, 8)):
        pohon_mati(m, JB + V(x, .2, z), h, b)
    for x in (-13.6, 13.6):
        for z in (-3.4, 3.4):
            lentera(m, JB + V(x, .1, z), 1.0)
    # sungai musim gugur, jembatannya sudah putus
    bidang(m, SG + V(0, -1.6, 0), 330, SUNGAI_)
    for s in (-1, 1):
        x = np.linspace(11.5, 160, 40)
        z = np.linspace(-190, 190, 61)
        X, Z = np.meshgrid(x, z)
        tepi = 1.6 * np.sin(.09 * Z) + .9 * np.sin(.23 * Z + s)
        Y = -1.9 + 2.4 * np.clip((X - 11.5 - tepi) / 3.2, 0, 1) ** .7 + .05 * np.maximum(0, X - 26) ** 1.15
        p = np.stack((s * X, Y, Z), 2) + SG
        n = K_.normals(p, False)
        if n[5, 5, 1] < 0:
            p, n = p[:, ::-1], K_.normals(p[:, ::-1], False)
        m.add(p, GUGUR, 0, n, p, False)
    r = np.random.default_rng(31).random((3, 60))
    for j in range(60):
        s = -1 if j % 2 else 1
        x, z = 21 + 60 * r[0, j], -95 + 150 * r[1, j]
        if abs(z) < 24 and x < 36:
            x += 20
        maple(m, SG + V(s * x, .4 + .05 * max(0, x - 26) ** 1.15, z), 8 + 5 * r[2, j], j)
    jembatan_kayu(m, SG + V(0, .6, -26), 5.0)
    # benteng yang terbakar
    bidang(m, KS, 330, SALJU)
    menara_cetak(4, 0).taruh(m, np.array([KS + V(-13, 0, -26), KS + V(15, 0, -34)]), np.array([.1, -.1]), np.array([1.15, 1.0]))
    menara_cetak(2, 0).taruh(m, np.array([KS + V(-34, 0, -22), KS + V(35, 0, -20), KS + V(0, 0, -50)]), np.array([.2, -.2, 0]), np.array([1.1, 1.1, 1.4]))
    for x in np.arange(-48, 49, 12):
        kotak(m, KS + V(x, 2.2, -13), (12.2, 4.4, 1.8), CAT, KERTAS, garis=.06)
        atap(m, KS + V(x, 4.4, -13), 13.0, 3.8, 1.2, eye3, 1, .25, .99, 0.0)
    # kota: atap kejar-kejaran
    bidang(m, KT, 330, SALJU)
    for x, y, z, w, d, yw in rumah_atap():
        bubungan(m, KT + V(x, y, z), w, d, 2.6, yw, 1)
    r = np.random.default_rng(9).random((4, 46))
    for j in range(46):
        x, z = -75 + 150 * r[0, j], -16 - 60 * r[1, j]
        bubungan(m, KT + V(x, 5 + 4 * r[2, j], z), 11, 8.5, 2.6, .5 * (r[3, j] - .5), 1)
    menara_cetak(4, 1).taruh(m, np.array([KT + V(-20, 0, -58), KT + V(30, 0, -64), KT + V(6, 0, -92)]), np.array([.2, -.1, 0]), np.array([1.2, 1.4, 1.7]))
    for j, (x, z) in enumerate(((-14, 18), (4, 21), (22, 19), (40, 20))):
        bubungan(m, KT + V(x, 5.0, z), 12, 9, 2.6, .1 * (j - 1), 1)
    # perkemahan samurai
    bidang(m, KM, 330, SALJU)
    for s in (-1, 1):
        for z in (-9, -1, 7):
            obor(m, KM + V(7.5 * s, 0, z), 0.0, 1.1, 3)
    kotak(m, KM + V(0, .35, -13), (22, .7, 9), 44, .6, garis=.06)
    for x in np.linspace(-9.5, 9.5, 6):
        m.rod(KM + V(x, .7, -9.4), KM + V(x, 6.6, -9.4), .30, CAT, BATA, 11)
        m.rod(KM + V(x, .7, -9.4), KM + V(x, 6.6, -9.4), .35, 3, 0, 11)
    kotak(m, KM + V(0, 3.8, -16.5), (22, 6.4, .5), CAT, KREM, garis=.06)
    bola(m, KM + V(0, 4.3, -16.1), V(1.9, 1.9, .15), CAT, garis=.05, v=MERAH, n=33, b=17)
    atap(m, KM + V(0, 6.6, -12.5), 28, 15, 4.6, eye3, 1)
    # perkemahan ninja di kaki tebing es
    bidang(m, KN, 330, SALJU)
    r = np.random.default_rng(12).random((3, 70))
    p = np.stack((-34 + 68 * r[0], 0 * r[0], -13 - 26 * r[1]), 1)
    dinding_es(m, KN + p, np.ones(70), 4.5 + 9 * r[2], 1)
    for x, z in ((-9, -8), (9.5, -9), (-14, 3), (15, 2)):
        lentera(m, KN + V(x, 0, z), 1.15)
    torii(m, KN + V(0, 0, -10.5), 1.25)


def langit_danau(m, T, pusat=(0, 3, 0), cahaya=.04, pecah_=0.0):
    suasana(m, T, pusat, cahaya, pecah_)
    kubah(m, 0)


def bidang_barisan(sisi, n, z0, z1, x0, x1, benih):
    r = np.random.default_rng(benih).random((3, n))
    return np.stack((sisi * (x0 + (x1 - x0) * r[0] ** .8), 0 * r[0], z0 + (z1 - z0) * r[1]), 1)


# gerak lambat: (detik video, kecepatan waktu cerita). Kamera tetap berjalan normal, hanya dunia yang melambat
LAMBAT = dict(atap_b=((44.12, 1), (44.90, 1), (45.02, .28), (45.44, .28), (45.56, 1), (46.4, 1)),
              temu=((56.3, 1), (60.95, 1), (61.10, .27), (61.72, .27), (61.92, 1.12), (63.4, 1.12)),
              patah=((76.3, 1), (76.80, 1), (76.88, .28), (77.6, .28)),
              terakhir=((81.2, 1), (82.1, 1), (82.3, 1.45), (82.44, 1.3), (82.56, .20), (83.24, .20), (83.32, 1.8), (83.7, 1.8)))


@lru_cache(None)
def _tabel_waktu(nama):
    k = np.array(LAMBAT[nama], float)
    t = np.linspace(k[0, 0], k[-1, 0], 2001)
    v = PchipInterpolator(k[:, 0], k[:, 1])(t)
    return t, k[0, 0] + np.concatenate(([0], np.cumsum(.5 * (v[1:] + v[:-1]) * np.diff(t))))


def waktu(nama, T):
    """Detik video menjadi detik cerita."""
    if nama not in LAMBAT:
        return T
    t, c = _tabel_waktu(nama)
    return T if T <= t[0] else float(np.interp(T, t, c))


def detik_video(nama, C):
    """Kebalikannya: kejadian pada detik cerita C terlihat pada detik video berapa."""
    t, c = _tabel_waktu(nama)
    return C if C <= c[0] else float(np.interp(C, c, t))


def pantau(k, dasar, *kunci, berat=.8, langkah=.1, nama=""):
    """Kamera mengitari petarung yang bergerak: (detik, sudut, jarak, tinggi, naik titik lihat, lensa, miring)."""
    q = np.array(kunci, float)
    h = PchipInterpolator(q[:, 0], q[:, 1:])
    w = np.linspace(q[0, 0], q[-1, 0], int((q[-1, 0] - q[0, 0]) / langkah) + 2)
    p = np.array([np.mean([k.letak(waktu(nama, t + d))[:3] for d in np.linspace(-.28, .28, 9)], axis=0) for t in w])
    p = lerp(p.mean(0), p, berat)
    p[:, 1] = p[:, 1].min() + .55 * (p[:, 1] - p[:, 1].min())
    r = []
    for t, c in zip(w, p):
        a, R, y, n, f, b = h(t)
        a = np.deg2rad(a)
        o = dasar + c
        r.append((t, tuple(o * V(1, 0, 1) + V(R * sin(a), dasar[1] + p[:, 1].min() + y, R * cos(a))), tuple(o + V(0, n, 0)), f, b))
    return r


class Tengah:
    """Titik tengah dua petarung, untuk kamera."""

    def __init__(self, d, i=None):
        self.d, self.i = d, i

    def letak(self, T):
        a, b = self.d.f[0].letak(T), self.d.f[1].letak(T)
        return .5 * (a + b) if self.i is None else (a, b)[self.i]


def bijak(T):
    return dict(buka=bicara(T))


# ============================================================ 1. pembuka
REN_R, KAI_R = DN + V(-.95, 0, -1.0), DN + V(.95, 0, 1.0)                      # kepala mereka bersebelahan, badan berlawanan arah
YAW_R = (pi, 0.0)


def _lokal(j, p, th=pi / 2):
    """Titik dunia menjadi titik badan tokoh yang rebah (0 Ren, 1 Kaito)."""
    A = rot(YAW_R[j])
    return tilt(-th).T @ (A.T @ (np.asarray(p, float) - (REN_R, KAI_R)[j]) - V(0, .40 * th / (pi / 2), 1.9))


def rebah_dua(m, T, mata=(.25, .25), tali=0, tangan=None, buka=(0, 0), toleh=(0.0, 0.0), sedih=(.3, .3), jatuh=1.0, marah=0.0, senyum=-.25):
    """Dua sahabat rebah berlawanan arah, wajah bersebelahan. tangan = titik dunia tangan bertali (Ren, Kaito). jatuh 0..1 = dari berdiri sampai rebah."""
    th = pi / 2 * jatuh
    for g, o, yaw, j in (("ren", REN_R, YAW_R[0], 0), ("kaito", KAI_R, YAW_R[1], 1)):
        v = SIKAP["rebah"].copy()
        v[2] += .012 * sin(2.2 * T + 2 * j)
        if tangan is not None and tangan[j] is not None:
            v[12:15] = _lokal(j, tangan[j])
        n0 = len(m.v)
        badan(m, v, g, True, (0, -.6, -.2), .35 * T, 0.0, dict(mata=mata[j], marah=marah, senyum=senyum, sedih=sedih[j], tali=tali, buka=buka[j], toleh=toleh[j]))
        Q = rot(yaw) @ tilt(-th)                                               # telentang
        for i in range(n0, len(m.v)):
            z = m.v[i] = np.array(m.v[i], "f4")
            z[:, :3] = z[:, :3] @ Q.T + o + rot(yaw) @ V(0, .40 * jatuh, 1.9)
            z[:, 3:6] = z[:, 3:6] @ Q.T


def pedang_jatuh(m, T, nyala_=.25):
    """Dua pedang patah tergeletak; sisa api dan esnya hampir padam."""
    for p, D, w in ((V(-2.3, .10, .75), unit(V(.35, 0, 1)), 0), (V(2.3, .10, -.75), unit(V(-.35, 0, -1)), 4)):
        bilah_patah(m, DN + p, D, w)
        if nyala_ > .05:
            if w == 0:
                nyala(m, DN + p + .7 * D, .9 * nyala_, T, 1)
            else:
                kristal(m, DN + p + .6 * D, unit(D + V(0, .5, 0)), 1.2 * nyala_, .10, 0, .016)


def jejak_akhir(m, T, k=1.0):
    """Sisa sihir serangan terakhir: api di luar tubuh Ren, kristal es di luar tubuh Kaito."""
    p = np.array([(-2.35, 1.5), (-2.75, .75), (-2.95, -.1), (-3.0, -1.0), (-3.0, -1.9), (-2.85, -2.8), (-2.45, -3.6), (-1.75, -4.15), (-.9, -4.35), (-.05, -4.15), (.6, -3.6), (1.0, -2.85), (1.15, -2.05)])
    b = np.abs(np.sin(2.7 * np.arange(13) + .6))
    p = np.stack((p[:, 0], 0 * b, p[:, 1]), 1)
    kobaran(m, T, DN + p, k * (.50 + .45 * b))
    dinding_es(m, DN - p, np.ones(13) * min(1, 2 * k), (.35 + .65 * k) * (.70 + .70 * b))


def kerumunan(m, T, jenis=("diam", "diam"), r0=9.5, r1=19.0, n=54, ke_=None, benih=4, bersih=99.0):
    """Prajurit kedua klan mengelilingi tengah danau; samurai di sisi -x, ninja di sisi +x."""
    r = np.random.default_rng(benih).random((2, n))
    a = 2 * pi * r[0]
    R = r0 + (r1 - r0) * r[1]
    p = np.stack((R * np.cos(a), 0 * R, R * np.sin(a)), 1)
    p = p[(p[:, 2] < bersih) | (np.abs(p[:, 0]) > 5.5)]
    y = np.arctan2(-p[:, 0], -p[:, 2]) if ke_ is None else ke_(p)
    k = p[:, 0] < 0
    massa(m, "sam", DN + p[k], y[k], jenis[0], T, 3)
    massa(m, "nin", DN + p[~k], y[~k], jenis[1], T, 4)


def kait(m, T):
    """Dari atas: dua sahabat terbaring di salju, api dan es padam di sekelilingnya."""
    langit_danau(m, T, DN + V(0, 5, 0), .05, .16)
    rebah_dua(m, T, (.18, .18), toleh=(.12, .12))
    pedang_jatuh(m, T, .55)
    jejak_akhir(m, T, 1.0)
    bara_api(m, T, DN + V(-4, 0, 0), 5, 60, 7)
    salju_turun(m, T, DN + V(1, 0, 0), 9, 170, .14, 12)
    kerumunan(m, T)


def senyum_bukit(m, T):
    """Di atas bukit, seseorang tersenyum menonton perang."""
    langit_danau(m, T, DN + BUKIT + V(-1.5, 3.0, 4.0), .22)
    biksu(m, T, DN + BUKIT, .20, 1.0, toleh=.10, tunduk=-.16, senyum=.35 + .85 * ease(6.0, 6.6, T), mata=.30)
    salju_turun(m, T, DN + BUKIT + V(0, -2, 3), 8, 90, .16, 9, 6)


# ============================================================ 2. dua sahabat
def ren_api(m, T):
    """Ren dari klan Matahari: rangkaian tebasan yang membakar udara."""
    suasana(m, T, KM + V(0, 3.4, 3.0), .30)
    kubah(m, 2)
    for x in (-6.0, 6.0):
        panji_klan(m, KM + V(x, 0, -6.5), T, 0, 8.0, 1.2, x)
    for s in (-1, 1):
        for z in (-9, -1, 7):
            nyala(m, KM + V(7.5 * s, 2.7, z), .55, T, int(z) + 3 * s)
    k = _kata_ren()
    k.gambar(m, T, KM, 1.15, dict(marah=.55, mata=1.0, senyum=-.2, buka=.6 * denyut(10.55, 11.0, T)))
    for q, e0, e1, w in TEB_REN:
        z = k.letak(q)
        A = rot(z[3])
        c = KM + z[:3] + V(0, 1.75, 0)
        sabet(m, A @ V(*e0), A @ V(*e1), c + A @ V(0, 0, .3), q - .10, q + .05, T, 0, .85 * w, .42)
        percik(m, c + A @ V(0, 0, 1.6), T - q, 34, 8, int(q * 10) % 50, 0, .7, .10, 5)
    t = T - 10.72
    if t > 0:
        c = KM + k.letak(10.72)[:3]
        for j in range(3):
            gelombang(m, c, .6 + 11 * max(0, t - .07 * j), 1.6, .15 + 1.1 * max(0, t - .07 * j), 0)
        a = np.linspace(0, 2 * pi, 19)[:-1]
        kobaran(m, T, c + np.stack((5.5 * min(1, 3 * t) * np.sin(a), 0 * a, 5.5 * min(1, 3 * t) * np.cos(a)), 1), 1.35 * sin(pi * min(1, .25 + t * 1.1)) * (1 - .6 * (np.cos(a) > .3)))
    bara_api(m, T, KM + V(0, 0, 1), 8, 80, 8)


TEB_REN = ((7.92, (1.9, 1.2, .3), (-1.9, -.5, 1.4), 1.0), (8.42, (-1.9, 1.0, .3), (1.9, -.4, 1.4), 1.0), (9.02, (2.1, .3, .2), (-2.1, 0, .9), 1.2), (9.70, (-1.9, -.6, .3), (1.8, 1.6, 1.0), 1.0), (10.72, (.1, 2.6, -.3), (0, -1.2, 2.1), 1.5))


@lru_cache(None)
def _kata_ren():
    p = 2 * pi
    return Pelaku([(7.2, -1.8, 0, -2.4, .3), (7.75, -1.5, 0, -1.9, .3), (7.95, -.7, 0, -.8, .1), (8.25, -.6, 0, -.6, -.1), (8.45, .3, 0, .3, -.2), (8.80, .4, 0, .4, -.2), (8.92, .4, .5, .6, -.2 - .45 * p), (9.12, .1, .2, 1.0, -.2 - p), (9.55, 0, 0, 1.0, -p), (9.72, -.2, 0, 1.4, -p),
                   (10.1, -.2, 0, 1.3, -p), (10.34, -.1, 2.0, 1.5, -p), (10.55, 0, 2.3, 1.9, -p), (10.74, 0, 0, 2.3, -p), (11.6, 0, 0, 2.3, -p)],
                  [(7.2, "siaga"), (7.72, "a_kanan"), (7.82, "a_kanan"), (7.94, "t_kanan"), (8.04, "l_kanan"), (8.22, "a_kiri"), (8.32, "a_kiri"), (8.44, "t_kiri"), (8.54, "l_kiri"), (8.80, "a_kanan"), (8.90, "a_kanan"), (9.04, "t_kanan"), (9.16, "l_kanan"), (9.42, "a_kiri"), (9.58, "a_kiri"), (9.72, "t_kiri"), (9.84, "l_kiri"),
                   (10.12, "jongkok"), (10.34, "a_atas"), (10.58, "a_atas"), (10.74, "t_atas"), (11.0, "t_atas"), (11.3, "l_atas"), (11.6, "l_atas")], "ren")


def kaito_es(m, T):
    """Kaito dari klan Bulan: melompat, melempar kristal, membekukan udara."""
    suasana(m, T, KN + V(0, 3.4, 3.0), .22)
    kubah(m, 2)
    bulan_(m, (-.18, .40, -.90), 30)
    for x in (-6.4, 6.4):
        panji_klan(m, KN + V(x, 0, -6.0), T, 1, 8.0, 1.2, x)
    k = _kata_kaito()
    k.gambar(m, T, KN, 1.1, dict(marah=.35, mata=.85, senyum=-.2))
    for q, e0, e1, w in TEB_KAI:
        z = k.letak(q)
        A = rot(z[3])
        c = KN + z[:3] + V(0, 1.75, 0)
        sabet(m, A @ V(*e0), A @ V(*e1), c + A @ V(0, 0, .3), q - .10, q + .05, T, 4, .80 * w, .42)
        percik(m, c + A @ V(0, 0, 1.6), T - q, 26, 8, int(q * 10) % 50, 4, .7, .09, 5)
    t = T - 13.92
    if t > 0:                                                                  # hunjaman: kristal menyeruak ke arah kamera
        r = np.random.default_rng(6).random((3, 34))
        a = -1.1 + 2.2 * r[0]
        d = 1.6 + 6.5 * r[1]
        p = KN + k.letak(13.92)[:3] + np.stack((d * np.sin(a) * 1.5, 0 * d, .8 + d * np.cos(a) * .55 - 3.2 * (r[1] > .5)), 1)
        ok = (np.abs(p[:, 0] - KN[0]) > 1.5) & (p[:, 2] < 2.6)
        dinding_es(m, p[ok], (t - .045 * d[ok]) / .22, .8 + 2.4 * r[2][ok], 2)
        gelombang(m, KN + k.letak(13.92)[:3], .6 + 12 * t, 1.3, .15 + 1.2 * t, 4)
    salju_turun(m, T, KN + V(0, 0, 1), 9, 130, .18, 10)


TEB_KAI = ((12.05, (-1.9, 1.0, .3), (1.9, -.4, 1.4), 1.0), (12.62, (2.1, .5, .2), (-2.1, .2, .9), 1.1), (13.15, (1.9, -.7, .2), (-1.9, -1.0, 1.3), 1.0))


@lru_cache(None)
def _kata_kaito():
    p = 2 * pi
    return Pelaku([(11.2, 3.4, 5.4, -5.0, -.5, 0.0), (11.62, 2.2, 3.2, -3.2, -.5, .85 * p), (11.82, 1.5, 0, -2.0, -.4, p), (12.0, 1.2, 0, -1.6, -.3, p), (12.08, .4, 0, -.8, -.2, p), (12.45, .3, 0, -.6, 0, p), (12.54, .1, .9, -.2, .55 * p, p), (12.72, -.3, .4, .3, p, p), (12.95, -.6, 0, .4, p + .1, p), (13.18, -.2, 0, 1.0, p, p),
                   (13.45, 0, 0, 1.0, p, p), (13.66, 0, 2.2, 1.3, p, p), (13.78, 0, 2.2, 1.5, p, p), (13.94, 0, 0, 1.8, p, p), (15.0, 0, 0, 1.8, p, p)],
                  [(11.2, "gulung"), (11.55, "gulung"), (11.80, "jongkok"), (11.92, "a_kiri"), (11.99, "a_kiri"), (12.07, "t_kiri"), (12.17, "l_kiri"), (12.42, "a_kanan"), (12.50, "a_kanan"), (12.64, "t_kanan"), (12.76, "l_kanan"), (12.96, "a_sapu"), (13.04, "a_sapu"), (13.17, "t_sapu"), (13.28, "l_sapu"),
                   (13.46, "jongkok"), (13.66, "a_atas"), (13.80, "a_atas"), (13.94, "tancap"), (14.9, "tancap")], "kaito")


def bulan_(m, arah, r=26.0):
    m.ball(m.eye + 260 * unit(V(*arah)), r, 183, 0.0, n=41, m=27)


# ------------------------------------------------------------ jembatan: masa kecil
@lru_cache(None)
def _latih():
    """Dua bocah berlatih di jembatan; tidak ada yang pernah menang."""
    return Duel([(14.5, -.5, 0, -38, 2.5, 2.2), (15.6, 0, 0, -62, 2.4, 2.2), (16.9, .3, 0, -92, 2.4, 2.2), (18.2, .1, 0, -124, 2.4, 2.2), (19.4, 0, 0, -148, 2.5, 2.2)],
                [(15.10, 0, "kanan", "tangkis"), (15.52, 1, "sapu", "lompat"), (15.98, 0, "atas", "condong"), (16.40, 1, "kiri", "tangkis"), (16.84, 1, "putar", "hindar"), (17.30, 0, "kiri", "tangkis"), (17.78, 0, "tusuk", "mundur"), (18.45, 1, "atas", "tangkis")],
                ("ren_kecil", "kaito_kecil"), (.74, .74))


def malam_jembatan(m, T, pusat, cahaya=.22):
    suasana(m, T, pusat, cahaya)
    kubah(m, 2)
    bulan_(m, (.10, .34, -.94), 27)
    salju_turun(m, T, JB + V(0, 0, 2), 11, 130, .10, 11, 7, .6)
    q = np.random.default_rng(3).random((4, 26))                               # kunang-kunang api dan es
    p = np.stack((-9 + 18 * q[0] + .6 * np.sin(1.1 * T + 9 * q[3]), 2.6 + 3.2 * q[1] + .4 * np.sin(1.7 * T + 6 * q[2]), -5 + 8 * q[2] + .5 * np.cos(1.3 * T + 5 * q[0])), 1)
    bara(m, JB + p[:13], .05 + .03 * np.sin(3 * T + 9 * q[3][:13]), 0)
    bara(m, JB + p[13:], .05 + .03 * np.sin(3 * T + 9 * q[3][13:]), 4)


def latih(m, T):
    malam_jembatan(m, T, JB + V(0, 5.0, 3.0), .30)
    r = dict(senyum=.45, marah=.05, mata=1.05)
    _latih().gambar(m, T, JB, .5, sabet, (dict(r, toleh=-.42), dict(r, toleh=.42)), .30)


def tali(m, T):
    """Satu tali merah dibelah dua, diikat di pergelangan masing-masing."""
    malam_jembatan(m, T, JB + V(0, 4.8, 3.2), .34)
    c = JB + V(0, 2.2, .3)
    pot = 20.05                                                                # detik tali putus
    ikat = ease(20.4, 21.0, T)
    adu = ease(21.9, 22.5, T)                                                  # kepalan beradu
    y = 1.62
    g = {}
    u = ease(pot - .30, pot + .05, T) - ease(20.5, 20.9, T)
    pis = c + V(-.10 + .06 * u, 1.62 * .74 + .52 - .50 * u, .50)               # pisau di tangan kanan Ren
    for i, (nm, d) in enumerate((("ren_kecil", -1), ("kaito_kecil", 1))):
        v = SIKAP["tegak"].copy()
        yaw = -d * pi / 2 + d * .42
        A = rot(yaw)
        o = c + V((.80 - .10 * adu) * d, 0, 0)
        pusat = (c + V(.16 * d * (1 + 1.6 * ease(pot, pot + .18, T)), y * .74, .42) - o) / .74          # memegang ujung tali
        angkat = (c + V(.42 * d, 1.62 * .74 + .20, .45) - o) / .74                                      # memperlihatkan tali di pergelangan
        kepal = (c + V(.11 * d, 1.74 * .74, .40) - o) / .74
        kiri = lerp(lerp(A.T @ pusat, A.T @ angkat, ikat), A.T @ kepal, adu)
        kanan = lerp(lerp(A.T @ (pusat + V(.42 * d / .74, .06, .05)), A.T @ (angkat + V(.10 * d, -.32, .05)), ikat), V(.55, 1.40, .15), adu)
        if d < 0 and T < 20.9:
            kanan = lerp(A.T @ ((pis + V(-.12, .30, 0) - o) / .74), kanan, ease(20.65, 20.9, T))
        v[12:15], v[15:18] = kiri, kanan
        v[3] = .08
        v[1] += .02 * sin(2.4 * T + i)
        _, _, _ = sosok(m, T, nm, o, yaw, v, .74, 0, 0, 0.0, dict(senyum=.45 + .25 * adu, marah=0.0, mata=1.05, alis=.15, tali=T > 20.75, tunduk=.22 * (1 - adu), lirik=(0, -.5 * (1 - adu))))
        g[d] = o + .74 * (A @ (kiri if ikat < .5 else kiri))
    if T < 20.75:                                                              # tali merah terbentang, lalu putus dan melilit
        a, b = g[-1], g[1]
        lepas = ease(pot, pot + .25, T)
        for d, p in ((-1, a), (1, b)):
            q = [lerp(p, .5 * (a + b), u) + V(0, -.05 * sin(pi * u) - .55 * lepas * u, 0) + V(-.16 * d * lepas * u, 0, 0) for u in np.linspace(0, 1, 7)]
            for x, z in zip(q, q[1:]):
                m.rod(x, z, .055, CAT, MERAH, 7)
                m.rod(x, z, .080, 3, 0, 7)
        if T < pot + .4:
            kilau(m, .5 * (a + b) + V(0, 0, .2), .55 * max(0, 1 - max(0, T - pot) / .35) * (T > pot - .06), m.eye, 1)
            u = ease(pot - .30, pot + .05, T)
            _pisau(m, pis, unit(V(.45, -1, .1)))
    if adu > .9:
        for w, d in ((0, -1), (4, 1)):
            percik(m, c + V(.05 * d, 1.74 * .74, .45), T - 22.45, 22, 4, 5 + w, w, .8, .06, 3)


def _pisau(m, p, D):
    m.rod(p - .45 * D, p - .12 * D, .045, CAT, ARANG, 7)
    segi(m, np.array([p - .10 * D + V(-.05, 0, 0), p + .32 * D, p - .10 * D + V(.05, 0, 0)]), CAT, PERAK, .014)


def ayah(m, T):
    """Fajar di jembatan yang sama: dua sosok tertutup jubah, dua pedang tertancap, dua anak di ujung yang berlawanan."""
    suasana(m, T, JB + V(0, 6, 4), .06)
    kubah(m, 3)
    c = JB + V(0, 2.2, 0)
    for d, w, q in ((-1, MERAH, 0.0), (1, NAVY, pi)):
        o = c + V(1.35 * d, .02, .35 * d)
        bola(m, o + V(0, .16, 0), V(.62, .30, 1.45), CAT, rot(.25 * d), .045, w, 25, 13)                # jubah menutupi seluruh tubuh
        bola(m, o + V(-.10 * d, .24, .92), V(.40, .26, .40), CAT, rot(.25 * d), .035, w, 19, 11)
        m.rod(o + V(-.5, .30, .15), o + V(.5, .30, .15), .035, CAT, EMAS if d < 0 else KERTAS, 6)
    bilah_es(m, c + V(-1.95, 1.75, -.2), unit(V(.10, -1, .05)), T, .02)
    bilah_api(m, c + V(1.95, 1.95, .1), unit(V(-.10, -1, .05)), T, .02)
    maju = ease(23.6, 25.6, T)
    jatuh = ease(25.3, 25.9, T)
    for nm, d in (("ren_kecil", -1), ("kaito_kecil", 1)):
        x = d * lerp(8.4, 4.4, maju)
        o = JB + V(x, Y_JEMB(x), 0)
        v = lerp(SIKAP["lari"], SIKAP["lutut"], jatuh)
        if jatuh < .5:
            f = 2 * pi * (9.0 - abs(x)) / 1.7
            for e, i in ((-1, 6), (1, 9)):
                a = f + (e > 0) * pi
                v[i:i + 3] = lerp(np.array([.17 * e, .40 * max(0, sin(a)), .52 * cos(a)]), v[i:i + 3], jatuh * 2)
        v = v.copy()
        v[12:18] = lerp(np.array([-.45, 1.5, .5, .45, 1.5, .5]), np.array([-.34, .95, .62, .36, .95, .62]), jatuh)
        sosok(m, T, nm, o, -d * pi / 2 + .25 * d, v, .74, 0, 0, 0.0, dict(sedih=1.0, marah=0.0, senyum=-.7, mata=1.2, buka=.45 * jatuh, alis=.4, tunduk=.25 * jatuh))
    salju_turun(m, T, JB + V(0, 1, 2), 9, 150, .12, 10, 9, .8)


def _bisikan(m, T, dasar, klan):
    """Biksu yang sama, kata-kata yang sama, di kubu yang berbeda."""
    suasana(m, T, dasar + V(0, 4, 3.5), .30)
    kubah(m, 2)
    g, kecil = (("sam", "ren_kecil"), ("nin", "kaito_kecil"))[klan]
    for x in (-5.4, 5.4):
        panji_klan(m, dasar + V(x, 0, -5.0), T, klan, 8.0, 1.2, x)
    if klan == 0:
        for s in (-1, 1):
            nyala(m, dasar + V(7.5 * s, 2.7, -1), .55, T, 3 + s)
    u = ease(26.9, 27.25, T) if klan == 0 else ease(27.95, 28.2, T)
    biksu(m, T, dasar + V(1.15, 0, .2), -.55, 1.0, ((-.35, 1.55, .45), (.52, 1.75, .42)) if u < .01 else (tuple(lerp(V(-.35, 1.55, .45), V(-.55, 2.35, 1.05), u)), (.52, 1.75, .42)), toleh=-.25, tunduk=-.06, senyum=.25, mata=.45, bicara_=bicara(T))
    v = SIKAP["siaga2"].copy()
    v[12:18] = (-.40, 1.45, .40, .42, 1.45, .40)
    v[1] = 1.30
    marah = ease(27.4, 28.0, T) if klan == 0 else ease(28.3, 28.8, T)
    sosok(m, T, kecil, dasar + V(-.95, 0, .8), .75, v, .74, 0, 0, 0.0, dict(marah=.9 * marah, sedih=.8 * (1 - marah), senyum=-.6, mata=1.15, buka=.15))
    P = np.array([[-3.6, 0, -2.0], [-2.0, 0, -3.2], [3.4, 0, -2.2], [0.2, 0, -3.4], [5.0, 0, -3.4], [-5.2, 0, -3.6]])
    massa(m, g, dasar + P, [ke(p, V(.4, 0, .5)) for p in P], "diam", T, 5 + klan)
    salju_turun(m, T, dasar + V(0, 0, 2), 7, 70, .13, 9, 11 + klan)


def biksu_a(m, T):
    _bisikan(m, T, KM, 0)


def biksu_b(m, T):
    _bisikan(m, T, KN, 1)


def pisah(m, T):
    """Jembatan terbakar di antara mereka. Pagi itu perang dimulai."""
    suasana(m, T, JB + V(0, 4.5, 1.0), .30)
    kubah(m, 3)
    bakar = ease(28.9, 29.5, T)
    x = np.linspace(-3.4, 3.4, 13)
    kobaran(m, T, JB + np.stack((x, Y_JEMB(x) + 0 * x, 1.5 * np.sin(7 * x)), 1), bakar * (1.25 + .55 * np.sin(3.1 * x) ** 2))
    balik = ease(29.75, 30.35, T)
    for nm, d, g in (("ren_kecil", -1, "sam"), ("kaito_kecil", 1, "nin")):
        xx = d * (5.3 + 1.2 * balik)
        v = SIKAP["siaga2"].copy()
        v[1] = 1.30
        v[12:18] = (-.42, 1.40, .32, .44, 1.40, .32)
        sosok(m, T, nm, JB + V(xx, Y_JEMB(xx), .6), -d * pi / 2 + .35 * d + pi * balik * d, v, .74, 0, 0, 0.0, dict(marah=.7, sedih=.4, senyum=-.7, mata=1.1))
        P = np.array([[9.2, 0, -1.6], [9.8, 0, 1.0], [11.8, 0, -.4], [12.5, 0, 1.9], [14.6, 0, -2.2], [15.0, 0, .8], [17.0, 0, -1.0], [17.5, 0, 2.4]]) * V(d, 1, 1)
        if d < 0:
            P = np.array([[-8.6, 0, -1.7], [-10.0, 0, -1.9]])
        P[:, 1] = np.maximum(.3, Y_JEMB(P[:, 0]))
        massa(m, g, JB + P, -d * pi / 2, "siaga", T, 9 + d)
        panji_klan(m, JB + V(12.8 * d, .2, -2.8), T, int(d > 0), 8, 1.2, d, 0.0)
    bara_api(m, T, JB + V(0, 2.5, 0), 5, 90, 9, .5)
    salju_turun(m, T, JB + V(0, 1, 4), 10, 80, .12, 10, 13)


# ------------------------------------------------------------ sungai: pertempuran pertama
BEKU, BAKAR = 32.72, 34.40


def sungai_(m, T):
    """glint: 0..1 membeku dari hunjaman Kaito, 1..2 terbakar dari tebasan Ren."""
    g = .75 * ease(BEKU, BEKU + 1.1, T) if T < BAKAR else 1.0 + .70 * ease(BAKAR, BAKAR + .9, T) * (1 - .0 * T)
    pusat = SG + (V(6.5, -1.6, 0) if T < BAKAR else V(-6.5, -1.6, 0))
    suasana(m, T, pusat, .0, g)
    kubah(m, 1)
    daun_gugur(m, T, SG + V(0, 0, 3), 12, 60, JINGGA, .30, 10)
    daun_gugur(m, T, SG + V(0, 0, 1), 12, 50, MERAH, .26, 10, 62)


ANAK = .84
Y_TEPI = .35


@lru_cache(None)
def _pasukan_sungai():
    r = np.random.default_rng(17).random((4, 34))
    s = np.where(np.arange(34) % 2, 1, -1)
    z = -10 + 8 * r[1]
    return s, np.stack((s * (12.5 + 9 * r[0]), 0 * r[0] + Y_TEPI, z), 1), r[2]


def pasukan_sungai(m, T, maju=0.0):
    s, p, u = _pasukan_sungai()
    q = p - np.outer(s * maju, V(1, 0, 0))
    q[:, 1] = np.where(np.abs(q[:, 0]) < 11.5, -1.55, Y_TEPI - 1.4 * np.clip((14.5 - np.abs(q[:, 0])) / 3.0, 0, 1))
    a = s < 0
    j = "serbu" if maju > 0 else "siaga"
    massa(m, "sam", SG + q[a], TIMUR, j, T, 21)
    massa(m, "nin", SG + q[~a], BARAT, j, T, 22)


@lru_cache(None)
def _hunjam_kaito():
    return Pelaku([(30.4, 15.5, .3, .2, BARAT), (31.4, 11.8, -.4, .4, BARAT), (32.0, 9.6, -.8, .5, BARAT), (32.25, 8.6, 1.4, .5, BARAT), (32.50, 7.2, 2.4, .4, BARAT), (32.74, 6.4, -1.6, .2, BARAT), (34.0, 6.4, -1.6, .2, BARAT)],
                  [(30.4, "lari"), (31.9, "lari"), (32.08, "jongkok"), (32.32, "a_atas"), (32.56, "a_atas"), (32.74, "tancap"), (34.0, "tancap")], "kaito_kecil", ANAK)


@lru_cache(None)
def _tebas_ren():
    return Pelaku([(33.2, -15.0, .3, .4, TIMUR), (33.75, -11.8, -.3, .4, TIMUR), (33.95, -10.4, 1.2, .4, TIMUR, 0), (34.18, -8.6, 2.6, .3, TIMUR, 2 * pi), (34.42, -6.5, -1.6, .2, TIMUR, 2 * pi), (35.0, -5.6, -1.6, .2, TIMUR, 2 * pi), (35.9, -4.2, -1.6, .2, TIMUR, 2 * pi)],
                  [(33.2, "lari"), (33.72, "jongkok"), (33.90, "gulung"), (34.10, "gulung"), (34.24, "a_atas"), (34.34, "a_atas"), (34.44, "t_atas"), (34.80, "l_atas"), (35.2, "a_kanan"), (35.9, "a_kanan")], "ren_kecil", ANAK)


def beku(m, T):
    """Kaito membekukan sungai dengan satu hunjaman."""
    sungai_(m, T)
    pasukan_sungai(m, T, 4.6 * ease(30.7, 33.4, T))
    _hunjam_kaito().gambar(m, T, SG, 1.0, dict(marah=.8, senyum=-.5, mata=1.0, buka=.5 * denyut(32.5, 33.2, T)))
    if T > BEKU:
        r = np.random.default_rng(2).random((4, 74))
        d = 1.5 + 17 * r[0]
        a = 2 * pi * r[1]
        p = np.stack((6.4 + d * np.cos(a) * 1.0, 0 * d - 1.7, .2 + d * np.sin(a) * .9), 1)
        ok = (np.abs(p[:, 0]) < 10.5) & (d > 2.2) & (p[:, 2] < 2.4) & (np.abs(p[:, 2]) > .9 - .9 * (p[:, 0] > -2))
        dinding_es(m, SG + p[ok], (T - BEKU - .045 * d[ok]) / .25, .9 + 2.6 * r[2][ok], 1)
        percik(m, SG + V(6.4, -1.2, .4), T - BEKU, 70, 12, 3, 4, .9, .12, 6)
        gelombang(m, SG + V(6.4, -1.5, .2), .5 + 15 * (T - BEKU), 1.8, .1 + .95 * (T - BEKU), 4)


def bakar(m, T):
    """Ren membakar es itu."""
    sungai_(m, T)
    _hunjam_kaito().gambar(m, T, SG, 1.0, dict(marah=.8, senyum=-.5, mata=1.2))
    _tebas_ren().gambar(m, T, SG, 1.2, dict(marah=.9, senyum=-.5, mata=1.0, buka=.7 * denyut(34.2, 34.9, T)))
    r = np.random.default_rng(2).random((4, 74))
    d = 1.5 + 17 * r[0]
    a = 2 * pi * r[1]
    p = np.stack((6.4 + d * np.cos(a) * 1.0, 0 * d - 1.7, .2 + d * np.sin(a) * .9), 1)
    ok = (np.abs(p[:, 0]) < 10.5) & (d > 2.2) & (p[:, 2] < 2.4) & (np.abs(p[:, 2]) > .9 - .9 * (p[:, 0] > -2))
    leleh = np.clip((T - BAKAR - .05 * (p[:, 0] + 6.5)) / .5, 0, 1)
    dinding_es(m, SG + p[ok], 1 - .8 * leleh[ok], (.9 + 2.6 * r[2][ok]), 1)
    t = T - BAKAR
    if t > 0:
        q = np.random.default_rng(7).random((3, 60))
        x = -7 + 17 * q[0]
        api = np.clip((t - .045 * (x + 7)) / .25, 0, 1)
        zz = -8 + 11 * q[1]
        kobaran(m, T, SG + np.stack((x, 0 * x - 1.6, zz), 1), api * np.where(zz > -1.2, .5 + .5 * q[2], .9 + 1.9 * q[2]) * (np.abs(zz) > .8))
        sabet(m, V(.1, 2.8, -.3), V(1.6, -1.6, .2), SG + V(-6.2, .6, .3), BAKAR - .12, BAKAR + .04, T, 0, 1.1, .5)
        percik(m, SG + V(-5.2, -1.0, .4), t, 80, 13, 4, 0, .9, .13, 6)
        uap(m, T, SG + V(1, -1.5, -1), 9, 26, ease(.45, 1.2, t), 5, 2.0, 5.0)
    pasukan_sungai(m, T, 4.6)


@lru_cache(None)
def _duel_uap(besar):
    s = 1.0 if besar else ANAK
    g = ("ren", "kaito") if besar else ("ren_kecil", "kaito_kecil")
    return Duel([(35.0, 0, 0, -44, 3.0 * s, -1.6), (36.3, .5, .3, -86, 2.9 * s, -1.6), (37.3, .2, .1, -128, 2.7 * s, -1.6), (38.0, 0, 0, -100, 2.6 * s, -1.6), (40.6, 0, 0, -90, 2.2, -1.6)],
                [(35.42, 0, "kanan", "hindar"), (35.82, 1, "putar", "tangkis"), (36.24, 0, "atas", "condong"), (36.62, 1, "sapu", "lompat"), (37.06, 0, "kiri", "tangkis"), (37.46, 1, "atas", "tangkis")], g, (s, s), akhir=(((37.86, "a_kanan"), (37.98, "a_kanan"), (38.10, "kunci"), (40.6, "kunci")), ((37.86, "a_kiri"), (37.98, "a_kiri"), (38.10, "kunci"), (40.6, "kunci"))))


GANTI = 37.62                                                                  # di balik uap paling tebal mereka sudah dewasa


def uap_(m, T):
    """Di dalam uap, dua bayangan terus bertarung selama bertahun-tahun."""
    suasana(m, T, SG + V(0, 2.5, 2.5), .10, 1.0 + .70 * (1 - ease(36.4, 38.4, T)) if T < 38.4 else .75)
    kubah(m, 1)
    r = dict(marah=.85, senyum=-.5, mata=1.0)
    h = .42 + .38 * ease(37.95, 38.3, T)
    _duel_uap(T > GANTI).gambar(m, T, SG, 1.1, sabet, (dict(r, toleh=-h), dict(r, toleh=h)), .5)
    tebal = kw(T, (35.3, .55), (36.0, .75), (37.3, .85), (37.62, 1.0), (38.1, .75), (39.0, .15), (40.6, 0))
    uap(m, T, SG + V(0, -1.4, -9.5), 8, 34, .85 * tebal, 5, 1.25, 6.5)
    uap(m, T, SG + V(0, -2.6, 1.6), 3.4, 12, .55 * tebal, 6, .50, 1.6)
    if 37.28 < T < 38.2:                                                        # tirai uap menutup layar saat tahun-tahun berlalu
        u = denyut(37.28, 38.15, T)
        q = np.random.default_rng(9).random((3, 26))
        z = unit(SG + V(0, .4, 0) - m.eye)
        x = unit(np.cross(z, up))
        y = np.cross(x, z)
        p = m.eye + 4.6 * z + np.outer(5.2 * (q[0] - .5) + 1.2 * (T - 37.7), x) + np.outer(7.0 * (q[1] - .5), y)
        asap(m, p, 1.25 * u * (.8 + .5 * q[2]), .10 + .25 * (1 - u), 3, 4)
    q = np.random.default_rng(7).random((3, 40))
    kobaran(m, T, SG + np.stack((-9 + 18 * q[0], 0 * q[0] - 1.6, -10 + 5 * q[1]), 1), (.8 + 1.4 * q[2]) * (1 - ease(36.6, 38.0, T)))
    if T > 38.0:
        t = T - 38.12
        for w in (0, 4):
            percik(m, SG + V(0, .55, .2), t, 60, 11, 60 + w, w, .8, .10, 5)
        bara_api(m, T, SG + V(-3, -1.5, 0), 4, 40, 5)


dewasa = uap_


# ------------------------------------------------------------ benteng terbakar, kota membeku, atap
def kastel(m, T):
    """Benteng-benteng terbakar."""
    suasana(m, T, KS + V(0, 9, -10), .55)
    kubah(m, 2)
    r = np.random.default_rng(5).random((4, 60))
    def tepi(x0, z0, k, u):                                                    # api menjalar di tepi tiap atap menara
        j = np.floor(u[1] * 4)
        y = np.array([5.0, 9.9, 14.4, 18.6])[j.astype(int)] * k
        w = (8.0 - 1.1 * j) * k
        return np.stack((x0 + 2 * w * (u[0] - .5), y + .3 * u[2], z0 + w * .92 + 0 * w), 1)
    p = tepi(-13, -26, 1.15, r)
    p2 = tepi(15, -34, 1.0, r[[1, 0, 2, 3]])
    p3 = np.stack((-42 + 84 * r[0], 5.2 + .4 * r[1], -13 + 2.5 * (r[2] - .5)), 1)
    s = .9 + 1.5 * r[3]
    for q in (p, p2, p3):
        kobaran(m, T, KS + q, s, 0, 7)
    t = T - 39.98
    for j, (x, y, z, d) in enumerate(((-13, 15, -20, .25), (15, 18, -28, .62), (0, 6, -13, .95))):             # bola api jatuh menghantam
        u = (T - 39.75 - d + .55) / .55
        c = KS + V(x, y, z)
        if 0 < u < 1:
            a = lerp(c + V(-14 + 10 * j, 34, 26), c, u)
            nyala(m, a, 2.2, T, j, condong=tuple(1.4 * unit(V(-14 + 10 * j, 34, 26))))
            bola(m, a, 1.0, PIJAR, garis=0, v=3, n=15, b=10)
        elif u >= 1:
            w = (u - 1) * .55
            percik(m, c, w, 90, 20, 30 + j, 0, 1.1, .30, 7)
            pecah(m, c, w, 34, 17, 40 + j, 1.2, (0, 5, 5), 1.4, (KERTAS, BATA, ARANG))
            for i in range(5):
                nyala(m, c + V(2.4 * sin(1.3 * i), 1.2 * cos(1.3 * i), 1), 3.4 * sin(pi * min(1, .2 + 1.2 * w)), T, i)
    massa(m, "nin", KS + np.array([[-7, 0, 2], [-3, 0, -2], [3.5, 0, 1], [8, 0, -3], [-11, 0, -4], [12, 0, 3], [0.5, 0, 5]]) + V(0, 0, 6.5) * (T - 39.9), .15, "lari", T, 33)
    bara_api(m, T, KS + V(0, 0, 2), 16, 130, 16, .5, 8, 0, .11)


def kota(m, T):
    """Kota-kota lenyap ditelan es."""
    t = T - 41.15
    suasana(m, T, KT + V(0, 10, 4), .22)
    kubah(m, 2)
    r = np.random.default_rng(15).random((4, 150))
    z = -78 + 84 * r[1]
    p = np.stack((-60 + 120 * r[0], 0 * z, z), 1)
    muka_ = -80 + 105 * ease(-.15, .95, t)
    dinding_es(m, KT + p, (muka_ - z) / 9.0, 6 + 13 * r[2], 3)
    asap(m, KT + np.stack((-40 + 80 * r[0][:24], 3 + 5 * r[2][:24], muka_ + 4 * (r[3][:24] - .5)), 1), 3.2, .35 + .3 * r[1][:24], 3, 4)
    salju_turun(m, T, KT + V(0, 4, 14), 22, 170, .3, 20, 15, 6, .10)


ATAP_X = rumah_atap()


def y_atap(x):
    """Tinggi bubungan yang diinjak."""
    h = [(abs(x - a) - w * .39, y) for a, y, z, w, d, yw in ATAP_X]
    d, y = min(h)
    return y + .30 if d < .6 else None


@lru_cache(None)
def _kejar_a():
    """Ren mengejar Kaito di atas atap kota beku: lompat, tebas, tangkis, salto."""
    y1, y2, y3 = 8.90, 7.70, 9.70
    kai = Pelaku([(41.8, -19.5, y1, -1.2, TIMUR), (42.35, -14.6, y1, -1.2, TIMUR), (42.45, -13.4, y1, -1.0, TIMUR), (42.75, -9.8, y1 + 1.9, -.2, TIMUR - pi), (43.05, -6.4, y2, .6, TIMUR - 2 * pi), (43.35, -4.2, y2, .8, TIMUR - 2 * pi), (43.52, -2.9, y2, .8, TIMUR - 3 * pi), (43.95, -1.6, y2, .8, TIMUR - 3 * pi), (44.12, -.3, y2, .8, TIMUR - 3 * pi), (44.35, 1.3, y2 + 2.2, .5, TIMUR - 3 * pi, -pi), (44.62, 4.4, y2 + 2.6, .2, TIMUR - 3 * pi, -2 * pi)],
                 [(41.8, "lari"), (42.32, "lari"), (42.45, "jongkok"), (42.60, "a_kiri"), (42.70, "a_kiri"), (42.80, "t_kiri"), (42.92, "udara"), (43.05, "jongkok"), (43.20, "lari"), (43.40, "a_kiri"), (43.50, "a_kiri"), (43.60, "t_kiri"), (43.72, "tangkis"), (43.92, "tangkis"), (44.08, "jongkok"), (44.22, "gulung"), (44.5, "gulung"), (44.62, "udara")], "kaito")
    ren = Pelaku([(41.8, -24.6, 7.30, -.2, TIMUR), (41.98, -22.6, 8.8, -.6, TIMUR), (42.12, -21.0, y1, -1.2, TIMUR), (42.62, -15.4, y1, -1.2, TIMUR), (42.72, -14.2, y1, -1.1, TIMUR), (43.05, -9.6, y2 + 2.7, -.2, TIMUR, 0), (43.28, -6.8, y2 + .6, .6, TIMUR), (43.36, -6.2, y2, .8, TIMUR), (43.58, -4.9, y2, .8, TIMUR), (43.80, -3.6, y2, .8, TIMUR), (44.12, -2.4, y2, .8, TIMUR), (44.30, -.6, y2, .8, TIMUR), (44.62, 3.0, y2 + 2.4, .5, TIMUR)],
                 [(41.8, "udara"), (42.10, "jongkok"), (42.25, "lari"), (42.60, "lari"), (42.72, "jongkok"), (42.90, "a_atas"), (43.18, "a_atas"), (43.36, "t_atas"), (43.48, "l_atas"), (43.56, "tangkis"), (43.68, "a_kanan"), (43.76, "a_kanan"), (43.87, "t_kanan"), (43.98, "l_kanan"), (44.15, "lari"), (44.32, "jongkok"), (44.45, "udara"), (44.62, "a_atas")], "ren")
    return ren, kai


RUNTUH = 44.62


@lru_cache(None)
def _kejar_b():
    """Atap runtuh; keduanya beradu di udara di antara reruntuhan."""
    return Duel([(44.1, 7.0, 0, -58, 4.2, 9.7), (44.9, 10.5, .2, -86, 3.0, 9.7), (45.25, 12.2, .3, -106, 2.8, 11.4), (45.6, 13.2, .3, -126, 2.6, 11.8), (46.3, 14.6, .2, -146, 2.8, 9.4)],
                [(44.50, 0, "atas", "tangkis"), (44.92, 1, "putar", "tangkis"), (45.32, 0, "kiri", "tangkis"), (45.62, 1, "tendang", "tangkis")], ("ren", "kaito"), (1.0, 1.0))


def malam_atap(m, T, pusat):
    suasana(m, T, pusat, .26)
    kubah(m, 2)
    bulan_(m, (-.30, .30, -.90), 36)
    r = np.random.default_rng(15).random((4, 60))
    z = -70 + 50 * r[1]
    dinding_es(m, KT + np.stack((-60 + 130 * r[0], 0 * z, z), 1), np.ones(60), 6 + 13 * r[2], 3)
    x = -40 + 85 * r[3][:22]
    kobaran(m, T, KT + np.stack((x, 4 + 4 * r[2][:22], -18 - 14 * r[1][:22]), 1), 1.3 + 1.6 * r[0][:22], 0, 5)


def atap_a(m, T):
    a, b = _kejar_a()
    malam_atap(m, T, KT + V(-8 + 5 * (T - 43), 12, 4))
    r = dict(marah=.8, senyum=-.4, mata=1.0)
    a.gambar(m, T, KT, 1.2, r)
    b.gambar(m, T, KT, 1.1, dict(marah=.6, senyum=-.3, mata=.9))
    for k, q, e0, e1, w in ((b, 42.80, (-2.0, 1.0, .3), (2.0, -.4, 1.4), 4), (a, 43.36, (.1, 2.6, -.3), (0, -1.2, 2.1), 0), (b, 43.58, (-1.9, .9, .3), (1.9, -.2, 1.4), 4), (a, 43.86, (1.9, 1.1, .3), (-1.9, -.4, 1.4), 0)):
        z = k.letak(q)
        A = rot(z[3])
        sabet(m, A @ V(*e0), A @ V(*e1), KT + z[:3] + V(0, 1.75, 0) + A @ V(0, 0, .3), q - .10, q + .04, T, w, .8, .32)
    for q in (43.36, 43.58, 43.87):
        c = KT + .5 * (a.letak(q)[:3] + b.letak(q)[:3]) + V(0, 1.9, 0)
        for w in (0, 4):
            percik(m, c, T - q, 40, 11, int(100 * q) % 90 + w, w, .6, .11, 6)
        if 0 < T - q < .2:
            kilau(m, c + unit(m.eye - c), 1.5 * (1 - (T - q) / .2), m.eye, q)
    if T > 43.36:                                                              # genting beterbangan
        pecah(m, KT + V(-5.6, 8.0, .8), T - 43.36, 26, 10, 71, .7, (2, 4, 1), 1.2, (BESI, NAVY, KERTAS))
    salju_turun(m, T, KT + V(-8, 5, 4), 14, 110, .22, 12, 16, 4)


def atap_b(m, T):
    malam_atap(m, T, KT + V(11, 13, 4))
    d = _kejar_b()
    r = dict(marah=.85, senyum=-.4, mata=1.0, buka=.3)
    d.gambar(m, T, KT, 1.2, sabet, (dict(r, toleh=-.42), dict(r, toleh=.42)), .8)
    t = T - 44.92
    if t > 0:                                                                  # rumah di bawah mereka hancur
        for j in range(3):
            pecah(m, KT + V(8 + 3 * j, 8.6, .5), t - .08 * j, 30, 11, 80 + j, 1.0, (0, 6, -2), 1.1, (BESI, KERTAS, COKELAT, NAVY))
        percik(m, KT + V(10.5, 9.4, 1), t, 90, 15, 84, 0, 1.0, .15, 6)
        percik(m, KT + V(10.5, 9.4, 1), t, 60, 15, 85, 4, 1.0, .15, 6)
        gelombang(m, KT + V(10.5, 9.4, .5), .5 + 13 * t, 2.2, .1 + 1.1 * t, 0)
        gelombang(m, KT + V(10.5, 9.6, .5), .3 + 10 * t, 1.6, .1 + 1.1 * t, 4)
        kobaran(m, T, KT + np.array([[6, 8.4, -2], [8, 8.8, -2.5], [12, 8.8, -2.6], [15, 8.4, -2], [10.5, 9.0, -3]]), 1.9 * min(1, 3 * t))
    salju_turun(m, T, KT + V(12, 6, 4), 14, 110, .22, 12, 17, 4)


# ============================================================ danau beku: perang terakhir
def pasukan(m, T, jenis, maju=0.0, x0=9.0, z=(-26, 22), baris=9, kolom=13, benih=0, yaw=None):
    """Dua barisan rapi yang berhadapan. maju = seberapa jauh kedua pasukan sudah bergerak ke tengah."""
    r = np.random.default_rng(benih).random((3, baris * kolom))
    i, j = np.divmod(np.arange(baris * kolom), kolom)
    x = x0 + 2.5 * i + .7 * (r[0] - .5)
    zz = np.linspace(z[0], z[1], kolom)[j] + 1.0 * (r[1] - .5)
    for g, s, y in (("sam", -1, TIMUR), ("nin", 1, BARAT)):
        p = np.stack((s * np.maximum(1.2 + 1.5 * r[2], x - maju), 0 * x, zz), 1)
        massa(m, g, DN + p, y if yaw is None else yaw(p), jenis, T, benih + (s > 0))


def panji_barisan(m, T, x0=13.0, maju=0.0, n=4):
    for s, k in ((-1, 0), (1, 1)):
        for j in range(n):
            c = DN + V(s * (x0 + 5 * (j % 2) - maju), 0, -20 + 11 * j)
            if np.linalg.norm(c + V(0, 5, 0) - m.eye) < 11:
                continue
            panji_klan(m, c, T, k, 8.5, 1.2, j + 7 * k)


def barisan(m, T):
    """Dua klan berbaris ke danau yang membeku; langit terbelah merah dan biru."""
    langit_danau(m, T, DN + V(0, 6, 0), .06)
    pasukan(m, T, "baris", 1.9 * (T - 45.7), 9.6, (-38, 22), 8, 18)
    panji_barisan(m, T, 12.6, 1.9 * (T - 45.7), 5)
    salju_turun(m, T, DN + V(0, 6, 14), 16, 130, .16, 16, 21, 2)


def _seru(m, T, klan, a):
    """Satu klan mengangkat senjata serempak."""
    s = -1 if klan == 0 else 1
    g = ("sam", "nin")[klan]
    langit_danau(m, T, DN + V(s * 14, 5, 2), .16)
    r = np.random.default_rng(31 + klan).random((2, 70))
    i, j = np.divmod(np.arange(70), 7)
    p = np.stack((s * (10.0 + 2.6 * i + .5 * r[0]), 0 * r[0], -8 + 2.4 * j + .8 * (r[1] - .5)), 1)
    massa(m, g, DN + p, -s * pi / 2, "acung" if T > a else "siaga", T, 41 + klan)
    for j in range(5):
        panji_klan(m, DN + V(s * (14 + 6 * j), 0, -9.0 + 1.5 * (j % 2)), T, klan, 9, 1.3, j)
    w = 0 if klan == 0 else 4
    if w == 0:
        kobaran(m, T, DN + np.stack((-9.5 - 2.7 * np.arange(8), 0 * np.arange(8), 0 * np.arange(8) + 9.6), 1), .9 * ease(a, a + .4, T))
    else:
        x = 9.5 + 1.6 * np.arange(13)
        dinding_es(m, DN + np.stack((x, 0 * x, 0 * x + 9.8), 1), (T - a - .03 * np.arange(13)) / .3, 1.1 + .7 * np.sin(2.3 * x), 2)
    bara_api(m, T, DN + V(s * 15, 0, 2), 9, 80, 9, .4, 8 + klan, w)
    salju_turun(m, T, DN + V(s * 12, 0, 6), 9, 70, .16, 10, 22 + klan)


def sam10(m, T):
    _seru(m, T, 0, 49.75)


def nin10(m, T):
    _seru(m, T, 1, 51.2)


@lru_cache(None)
def _aba():
    ren = Pelaku([(52.2, -5.0, 0, .9, TIMUR), (53.0, -4.6, 0, .9, TIMUR), (53.72, -4.2, 0, .9, TIMUR), (54.2, -1.6, 0, .9, TIMUR)], [(52.2, "siaga"), (52.7, "siaga"), (52.95, "a_atas"), (53.45, "a_atas"), (53.66, "tunjuk"), (53.95, "tunjuk"), (54.1, "maju")], "ren", 1.12)
    kai = Pelaku([(52.2, 6.4, 0, 1.55, BARAT), (53.0, 6.3, 0, 1.55, BARAT), (53.72, 6.1, 0, 1.55, BARAT), (54.2, 3.4, 0, 1.55, BARAT)], [(52.2, "siaga2"), (52.8, "siaga2"), (53.05, "a_kiri"), (53.5, "a_kiri"), (53.68, "tunjuk"), (53.95, "tunjuk"), (54.1, "maju")], "kaito", 1.12)
    return ren, kai


def hadap(m, T):
    """Ren di depan pasukan Matahari, Kaito di depan pasukan Bulan."""
    langit_danau(m, T, DN + V(-4, 5, 2), .12)
    a, b = _aba()
    a.gambar(m, T, DN, 1.3, dict(marah=.8, senyum=-.5, mata=1.0, buka=.85 * ease(53.4, 53.6, T)), (1.5, 0, 0))
    b.gambar(m, T, DN, 1.3, dict(marah=.7, senyum=-.5, mata=.95), (1.5, 0, 0))
    pasukan(m, T, "siaga" if T < 53.75 else "serbu", max(0, 5 * (T - 53.75)), 11.0, (-13, 12), 7, 9, 3)
    panji_barisan(m, T, 14.0, 0, 4)
    bara_api(m, T, DN + V(-7, 0, 0), 5, 50, 7)
    salju_turun(m, T, DN + V(2, 0, 2), 9, 90, .18, 10, 24)


BENTUR = 54.95


@lru_cache(None)
def _duel_prajurit():
    """Pertarungan prajurit di dekat kamera saat dua gelombang bertemu."""
    b = []
    for j, (x, z, s, q) in enumerate(((-1.2, 3.4, -78, 55.0), (3.6, -.4, -104, 55.15), (-4.8, -1.4, -80, 55.3))):
        k = [(q + .42 * i, i % 2, ("kanan", "kiri", "atas", "sapu", "putar", "tusuk")[(i + 2 * j) % 6], ("tangkis", "tangkis", "condong", "lompat", "tangkis", "hindar")[(i + 2 * j) % 6]) for i in range(6)]
        b.append(Duel([(53.6, x, z, s, 9.0), (54.9, x, z, s, 2.8), (56.2, x + .3, z, s + 20, 2.8), (58.2, x, z, s - 6, 2.8)], k, ("sam", "nin"), (1.05, 1.05), ("maju", "maju")))
    return b


def ledakan(m, T, c, t0, w, benih, s=1.0):
    """Ledakan sihir: api atau kristal es yang menyeruak."""
    t = T - t0
    if not 0 < t < 1.8:
        return
    percik(m, c + V(0, .8, 0), t, 60, 13 * s, benih, w, 1.0, .15 * s, 7)
    if t < .5:
        gelombang(m, c, .4 + 13 * s * t, 1.5 * s, .1 + 1.7 * t, w)
    if w == 0:
        for j in range(6):
            nyala(m, c + s * .9 * V(sin(j * 1.05), 0, cos(j * 1.05)), s * 2.3 * sin(pi * min(1, .15 + .65 * t)), T, j + benih)
    else:
        a = 2.4 * np.arange(11)
        dinding_es(m, c + np.stack((s * (.3 + .16 * np.arange(11)) * np.cos(a), 0 * a, s * (.3 + .16 * np.arange(11)) * np.sin(a)), 1), (t - .02 * np.arange(11)) / .2, s * (2.6 - .16 * np.arange(11)), benih)


def tabrak(m, T):
    """Dua gelombang prajurit bertabrakan."""
    langit_danau(m, T, DN + V(0, 5, 2), .14)
    maju = 9.6 * ease(53.4, 55.1, T) + 1.6 * max(0, T - 55.1)
    r = np.random.default_rng(6).random((4, 220))
    x = 9.6 + 15 * r[0]
    z = -26 + 46 * r[1]
    for g, s in (("sam", -1), ("nin", 1)):
        i = slice(0, 110) if s < 0 else slice(110, 220)
        xx = np.maximum(.7 + 2.4 * r[2][i], x[i] - maju)
        zz = z[i].copy()
        depan = np.hypot(xx, zz - 1.5) < 6.2
        zz = np.where(depan & (zz > -5), np.where(zz > 3.5, zz + 9, zz - 9), zz)                           # ruang untuk pertarungan utama
        tiba = x[i] - maju < .9 + 2.4 * r[2][i]
        jenis = np.where(tiba, np.where(r[3][i] > .5, "tebas", "tusuk"), "serbu")
        massa(m, g, DN + np.stack((s * xx, 0 * xx, zz), 1), -s * pi / 2, jenis, T, 51 + (s > 0), sela=5.5)
    for d in _duel_prajurit():
        d.gambar(m, T, DN, 1.0, sabet, lebar=.34)
    for j, (x, z, q, w, s) in enumerate(((0, -5.0, BENTUR, 0, 1.6), (2.4, -9, 55.3, 4, 1.7), (-6, -8, 55.75, 4, 1.3), (6.5, -6, 56.1, 0, 1.4), (-1.5, -12, 56.5, 0, 1.8), (-8.5, -13, 56.8, 4, 1.7), (4, -4.4, 57.0, 4, 1.0))):
        ledakan(m, T, DN + V(x, 0, z), q, w, 5 + 3 * j, s)
    panji_barisan(m, T, 20.0, maju, 3)
    debu(m, DN + V(0, 0, 1), T - BENTUR, 6, 14, .9, .30)
    bara_api(m, T, DN + V(0, 0, 0), 9, 80, 9, .5)
    salju_turun(m, T, DN + V(0, 0, 4), 9, 90, .24, 9, 25, 2)


def perang(m, T, r0=8.5, n=26, benih=9, zmaks=99.0, luas=13.0):
    """Pertempuran di sekeliling: pasangan samurai lawan ninja."""
    r = np.random.default_rng(benih).random((5, n))
    a = 2 * pi * (np.arange(n) + .6 * r[0]) / n
    R = r0 + luas * r[1] ** .8
    c = np.stack((R * np.cos(a), 0 * R, R * np.sin(a)), 1)
    ok = c[:, 2] < zmaks
    c, r = c[ok], r[:, ok]
    h = 2 * pi * r[2]
    d = np.stack((np.sin(h), 0 * h, np.cos(h)), 1) * 1.25
    massa(m, "sam", DN + c - d, h, np.where(r[3] > .4, "tebas", "tusuk"), T, 61)
    massa(m, "nin", DN + c + d, h + pi, np.where(r[4] > .4, "tebas", "tusuk"), T, 62)


@lru_cache(None)
def _duel1():
    diam = lambda a: ((56.6, "tegak"), (57.4, "tegak"), (58.55, "tegak"), (59.10, a), (59.45, a))
    return Duel([(56.0, 0, 0, -52, 5.6), (58.6, 0, 0, -52, 5.2), (59.3, 0, 0, -54, 4.4), (59.95, 0, 0, -64, 3.0), (60.9, .5, .2, -118, 2.9), (61.8, -.3, .1, -186, 2.9), (62.6, 0, 0, -238, 3.0), (63.4, 0, 0, -266, 3.4)],
                [(60.02, 0, "atas", "tangkis"), (60.42, 1, "putar", "condong"), (60.80, 0, "kiri", "tangkis"), (61.18, 1, "sapu", "lompat"), (61.58, 0, "atas", "hindar"), (61.96, 1, "kanan", "tangkis"), (62.34, 0, "putar", "tangkis")], ("ren", "kaito"), (1.08, 1.08), ("tegak", "tegak"),
                (diam("siaga"), diam("siaga2")))


MARAH2 = (dict(toleh=-.42, marah=.85, senyum=-.5, mata=1.0, buka=.25), dict(toleh=.42, marah=.8, senyum=-.5, mata=.95, buka=.15))


def temu(m, T):
    """Dari langit di atas perang, kamera turun ke dua sahabat di tengahnya, lalu api melawan es."""
    langit_danau(m, T, DN + V(0, 4, 0), .11, min(.12, .02 + .03 * max(0, T - 60)))
    perang(m, T, lerp(7.0, 12.5, ease(57.0, 59.1, T)), 210, 9, luas=40.0)      # prajurit memberi ruang saat kamera turun
    r = np.random.default_rng(44).random((3, 40))
    a = 2 * pi * r[0]
    R = 17 + 40 * r[1]
    p = DN + np.stack((R * np.cos(a), 0 * R, R * np.sin(a)), 1)
    kobaran(m, T, p[:20], 1.6 + 2.2 * r[2][:20])
    dinding_es(m, p[20:], np.ones(20), 1.8 + 2.6 * r[2][20:], 2)
    for j, (x, z, q, w) in enumerate(((13, -4, 56.5, 0), (9, 17, 56.9, 4), (18, -15, 57.3, 0), (-15, 16, 57.8, 4), (15, -10, 58.3, 0), (-14, 12, 58.8, 0), (16, 9, 59.0, 4))):
        ledakan(m, T, DN + V(x, 0, z), q, w, 25 + 3 * j, 2.0)
    e, h = ease(58.6, 59.4, T), ease(58.9, 59.5, T)
    rasa = tuple(dict(M, marah=lerp(.30, M["marah"], e), sedih=.45 * (1 - e), toleh=M["toleh"] * h, buka=M["buka"] * h) for M in MARAH2)
    _duel1().gambar(m, T, DN, .3 + 1.0 * ease(58.6, 59.3, T), sabet, rasa, .66)
    for n, (q, *_r) in enumerate(_duel1().kejadian):
        c = _duel1().titik(n) * V(1, 0, 1)
        if 0 < T - q < .5:
            gelombang(m, DN + c, .5 + 12 * (T - q), .9, .15 + 1.7 * (T - q), 0 if n % 2 == 0 else 4)
    for j, (x, z, q, w) in enumerate(((2.8, -2.8, 60.8, 4), (4.6, -1.4, 61.58, 0), (4.2, 3.0, 62.34, 0))):
        ledakan(m, T, DN + V(x, 0, z), q, w, 45 + 3 * j, .8)
    bara_api(m, T, DN, 6, 60, 7, .5)
    salju_turun(m, T, DN + V(0, 0, 2), 9, 110, .2, 9, 27, 2)


# ------------------------------------------------------------ matahari dan bulan, dua naga
MTH, BLN = V(-15, 27, -40), V(16, 29, -38)


def matahari_(m, T, c, r):
    bola(m, c, V(r, r, r), PIJAR, garis=.05 * r, v=0, n=41, b=25)
    z = unit(m.eye - c)
    x = unit(np.cross(up, z))
    y = np.cross(z, x)
    for j in range(22):
        a = 2 * pi * j / 22 + .12 * T
        d = sin(a) * x + cos(a) * y
        nyala(m, c + .92 * r * d - .2 * r * z, .42 * r * (1 + .25 * sin(5 * T + 2.1 * j)), T, j, condong=tuple(1.8 * d - V(0, 1.4, 0)), warna=0)


@lru_cache(None)
def naga_api():
    return Naga([(64.35, *MTH), (64.9, -9, 23, -31), (65.5, 6, 17, -22), (66.1, 7, 9, -13), (66.7, -3, 7.0, -8), (67.6, -13, 10, -10), (69.2, -20, 14, -16), (70.3, -15, 13, -16), (71.0, -6, 9, -20), (71.7, 5, 13, -24), (72.3, 3, 20, -20), (73.0, -5.0, 14.6, -14), (73.35, -2.6, 13.4, -12), (74.4, 1, 13, -11)], 0, 1.25, 30)


@lru_cache(None)
def naga_es():
    return Naga([(68.75, 8, -9, -13), (69.05, 8, 0, -13), (69.4, 6, 9, -13), (69.9, -1, 13, -10), (70.4, 6, 14.5, -9), (71.0, 9, 11, -16), (71.7, -3, 9, -21), (72.3, -6, 17, -24), (73.0, 5.0, 14.4, -14), (73.35, 2.6, 13.4, -12), (74.4, -1, 13, -11)], 1, 1.25, 30)


def matahari(m, T):
    """Ren memanggil matahari; seekor naga api merobek langit."""
    t = ease(63.35, 64.3, T)
    langit_danau(m, T, DN + V(-3, 7, 1), .10 + .35 * t, .10)
    perang(m, T, 10.5, 22, 10)
    v = lerp(SIKAP["siaga"], SIKAP["a_atas"], ease(63.05, 63.4, T))
    v = lerp(v, SIKAP["panggil"], ease(63.5, 63.9, T))
    v = lerp(v, SIKAP["tunjuk"], ease(65.9, 66.15, T))
    v = v.copy()
    v[18:21] = lerp(unit(V(.02, .98, -.05)), SIKAP["tunjuk"][18:21], ease(65.9, 66.15, T))
    o, a, D = sosok(m, T, "ren", DN + V(-1.6, 0, 2.0), .35 + .5 * ease(65.9, 66.2, T), v, 1.1, 0, 0, 1.6, dict(marah=.8, senyum=-.4, mata=1.05, buka=.8 * denyut(63.4, 65.2, T) + .8 * denyut(65.9, 66.6, T), tunduk=-.25 * ease(63.4, 63.9, T) * (1 - ease(65.8, 66.1, T))), (0, .7, -.6))
    if t > 0:
        matahari_(m, T, DN + MTH, 9.0 * t * (1 + .03 * sin(9 * T)))
        a_ = 2 * pi * np.arange(12) / 12
        kobaran(m, T, o + np.stack((2.3 * np.sin(a_), 0 * a_, 2.3 * np.cos(a_)), 1), 1.2 * t * (1 - .55 * (np.cos(a_) > .2)))
        gelombang(m, o, .5 + 9 * max(0, T - 63.55), 1.6, .1 + .9 * max(0, T - 63.55), 0)
    if T > 64.42:
        naga_api().gambar(m, T, DN, .35 + .65 * ease(65.0, 65.3, T))
        percik(m, DN + MTH + V(3, -2, 7), T - 64.45, 90, 22, 5, 0, 1.4, .5, 8)
    bara_api(m, T, DN + V(-1, 0, 0), 9, 110, 12, .5)


def bulan(m, T):
    """Kaito memanggil bulan; seekor naga es bangkit dari danau."""
    t = ease(66.95, 67.75, T)
    buru = max(0, T - 68.85)
    langit_danau(m, T, DN + (V(1.6, 0, 2.0) if T < 68.8 else V(8, 0, -13)), .10, .10 + .30 * t)
    perang(m, T, 11.5, 20, 11)
    v = lerp(SIKAP["siaga2"], SIKAP["a_kiri"], ease(66.5, 66.8, T))
    v = lerp(v, SIKAP["panggil"], ease(66.95, 67.35, T))
    v = lerp(v, SIKAP["tancap"], ease(68.55, 68.78, T))
    o, a, D = sosok(m, T, "kaito", DN + V(1.6, 0, 2.0), -.35, v, 1.1, 0, 0, 1.5, dict(marah=.7, senyum=-.4, mata=1.0, buka=.7 * denyut(66.9, 68.2, T) + .7 * denyut(68.5, 69.2, T), tunduk=-.25 * ease(66.9, 67.3, T) * (1 - ease(68.5, 68.7, T))), (0, .6, -.6))
    if t > 0:
        c = DN + BLN
        r = 9.0 * t
        m.ball(c, r, 183, 0.0, n=49, m=31)
        bola(m, c - 3 * unit(m.eye - c), V(1.10, 1.10, 1.10) * r, PIJAR, garis=0, v=4, n=41, b=25)
        q = np.random.default_rng(8).random((2, 26))
        a_ = 2 * pi * q[0]
        R = 2.6 + 3.0 * q[1]
        z = R * np.sin(a_)
        dinding_es(m, o + np.stack((R * np.cos(a_), 0 * R, z), 1), (T - 67.2 - .10 * R) / .3, np.where(z > .8, .45, 1.4) + .8 * q[1], 1)
    if T > 68.8:
        naga_es().gambar(m, T, DN, .35 + .65 * ease(69.1, 69.4, T))
        c = DN + V(8, 0, -13)
        q = np.random.default_rng(18).random((2, 34))
        a_ = 2 * pi * q[0]
        R = 2.4 + 3.6 * q[1]
        dinding_es(m, c + np.stack((R * np.cos(a_), 0 * R, R * np.sin(a_)), 1), (T - 68.85 - .05 * R) / .22, 1.6 + 2.4 * q[1], 2)
        pecah(m, c + V(0, .5, 0), buru, 60, 17, 90, 1.3, (0, 9, 2), 1.8, (UBAN, KERTAS, LANGIT))
        percik(m, c + V(0, 1, 0), buru, 110, 17, 91, 4, 1.4, .26, 9)
        gelombang(m, c, .6 + 13 * buru, 2.4, .1 + .8 * buru, 4)
    salju_turun(m, T, DN, 10, 150, .22, 11, 28, 2)


HANCUR = 73.40


def _naga_dua(m, T):
    a, b = naga_api(), naga_es()
    besar = max(0, T - HANCUR)
    if T < HANCUR + .12:
        ra, _ = a.gambar(m, T, DN, .5 + .5 * ease(71.9, 72.3, T))
        rb, _ = b.gambar(m, T, DN, .5 + .5 * ease(71.9, 72.3, T))
        u = ease(72.45, 72.75, T) * (1 - ease(73.2, 73.4, T))
        if u > .02:
            c = .5 * (ra + rb)
            semburan(m, T, ra, c, u, 0, 1.3, 20)
            semburan(m, T, rb, c, u, 4, 1.3, 20)
            percik(m, c, (T - 72.6) % .3, 40, 16, int(T * 10), 0, .5, .22, 5)
            percik(m, c, (T - 72.45) % .3, 40, 16, int(T * 10) + 7, 4, .5, .22, 5)


def _penonton(m, T, r0=10.0):
    perang(m, T, r0, 30, 12, 5.0)


def naga_a(m, T):
    """Dua naga saling membelit di atas danau."""
    langit_danau(m, T, DN + V(0, 9, 0), .18, .40)
    _naga_dua(m, T)
    _penonton(m, T)
    matahari_(m, T, DN + MTH + V(-6, 0, -20), 9.0)
    m.ball(DN + BLN + V(6, 0, -20), 9.0, 183, 0.0, n=41, m=27)
    for g, d in (("ren", -1), ("kaito", 1)):
        v = SIKAP["tunjuk"].copy()
        v[15:18] = (.42 + .1 * sin(4 * T), 2.75, .5)
        v[18:21] = unit(V(.2 * sin(4 * T), .9, .3))
        sosok(m, T, g, DN + V(3.2 * d, 0, 4.0), pi - .55 * d, v, 1.1, 0, 0, 1.4, dict(marah=.8, mata=1.0), (0, .5, -.6))
    bara_api(m, T, DN + V(-4, 0, -3), 10, 80, 14, .5)
    salju_turun(m, T, DN + V(4, 2, -3), 11, 120, .22, 14, 29, 2)


def naga_b(m, T):
    """Napas api bertemu napas es, lalu keduanya meledak."""
    t = T - HANCUR
    langit_danau(m, T, DN + V(0, 12, -8), .20 + (1.1 * max(0, 1 - 2.6 * t) if t > 0 else 0), .40)
    _naga_dua(m, T)
    _penonton(m, T)
    c = DN + V(0, 13.4, -12)
    if t > 0:
        for j, w in enumerate((0, 4, 0, 4)):
            percik(m, c, t, 120, 20 + 5 * j, 70 + j, w, 1.6, .42, 7)
            z = unit(m.eye - c)
        for w, k in ((0, 1.0), (4, .72)):
            gelombang(m, c - V(0, 1, 0), .5 + 34 * k * t, 3.0, .05 + 1.1 * t, w)
        s = 6.5 * min(1, 6 * t) * (1 - ease(.12, .55, t))
        if s > .2:
            bola(m, c, V(s, s, s), PIJAR, garis=0, v=7, n=41, b=25)
        pecah(m, c, t, 60, 24, 95, 1.5, (0, 3, 6), 1.8, (UBAN, KERTAS, LANGIT))
    bara_api(m, T, DN + V(0, 6, -6), 14, 100, 16, .5, 8, 0, .10)
    salju_turun(m, T, DN + V(0, 6, -2), 13, 130, .22, 14, 30, 2, .08)


# ------------------------------------------------------------ baja, lalu tangan kosong
def redup(m, T, pusat, cahaya=.06):
    """Sihir habis: abu dan salju turun pelan, pertempuran di sekeliling berjalan terus."""
    langit_danau(m, T, pusat, cahaya, .30)
    bara_api(m, T, DN, 8, 60, 9, .22)
    salju_turun(m, T, DN + V(0, 0, 1), 9, 140, .16, 9, 31)


@lru_cache(None)
def _duel_baja():
    return Duel([(73.7, 0, 0, 76, 5.0), (74.35, 0, 0, 42, 2.9), (75.3, .3, .2, -14, 2.8), (76.1, 0, 0, -62, 2.8), (76.7, 0, 0, -88, 2.6), (77.6, 0, 0, -90, 3.4)],
                [(74.42, 1, "kanan", "tangkis"), (74.80, 0, "putar", "condong"), (75.18, 1, "atas", "tangkis"), (75.56, 0, "sapu", "lompat"), (75.94, 1, "kiri", "tangkis"), (76.28, 0, "kanan", "tangkis")], ("ren", "kaito"), (1.08, 1.08), ("maju", "maju"),
                (((76.55, "a_atas"), (76.66, "a_atas"), (76.80, "t_atas"), (76.95, "kena_muka"), (77.25, "siaga2")), ((76.55, "a_kiri"), (76.68, "a_kiri"), (76.80, "t_kiri"), (76.95, "kena_muka"), (77.25, "siaga2"))))


PATAH = 76.80
LELAH = (dict(toleh=-.42, marah=.75, senyum=-.6, mata=.9, buka=.35), dict(toleh=.42, marah=.7, senyum=-.6, mata=.85, buka=.3))


def baja(m, T):
    """Sihir habis, tinggal baja."""
    redup(m, T, DN + V(0, 4, 2))
    perang(m, T, 12.5, 170, 12, luas=38.0)
    _duel_baja().gambar(m, T, DN, .02 if T < PATAH else -1, sabet, LELAH, .5)


def patah(m, T):
    """Kedua pedang patah bersamaan."""
    redup(m, T, DN + V(0, 3, 2), .06 + .5 * max(0, 1 - 6 * abs(T - PATAH - .05)))
    perang(m, T, 12.5, 170, 12, luas=38.0)
    L = _duel_baja().gambar(m, T, DN, .02 if T < PATAH else -1, sabet, LELAH, .5)
    t = T - PATAH
    c = DN + V(0, 2.25, .1)
    if t > 0:
        percik(m, c, t, 44, 10, 7, 3, .8, .055, 6)
        kilau(m, c + .8 * unit(m.eye - c), 1.0 * max(0, 1 - t / .12), m.eye, .3)
        for j in range(2):                                                     # dua ujung bilah terpental berputar
            p = c + V((-1) ** j * 2.4 * t, 4.2 * t - 5.5 * t * t, 1.3 * t)
            D = rot(.3) @ V(sin(15 * t + j * 2), cos(15 * t + j * 2), 0)
            m.rod(p - .5 * D, p + .5 * D, .055, CAT, PERAK, 6)
            m.rod(p - .5 * D, p + .5 * D, .080, 3, 0, 6)
        pecah(m, c, t, 16, 7, 8, .28, (0, 3, 3), 1.2, (PERAK, UBAN))


@lru_cache(None)
def _tinju_a():
    return Duel([(77.0, 0, 0, -44, 4.6), (77.55, 0, 0, -64, 2.5), (78.6, .4, .1, -126, 2.35), (79.7, 0, 0, -192, 2.4)],
                [(77.66, 0, "pukul", "kena_muka"), (78.04, 1, "pukul2", "kena_muka"), (78.42, 0, "pukul2", "hindar"), (78.80, 1, "pukul", "kena_muka"), (79.18, 0, "hantam", "tangkis"), (79.54, 1, "tendang", "tangkis")], ("ren", "kaito"), (1.08, 1.08), ("maju", "maju"))


@lru_cache(None)
def _tinju_b():
    return Duel([(79.3, 0, 0, -122, 2.6), (80.2, .2, 0, -70, 2.4), (80.9, 0, 0, -26, 2.3), (81.3, 0, 0, -2, 6.0), (81.8, 0, 0, 0, 6.6)],
                [(79.72, 1, "pukul", "kena_muka"), (80.08, 0, "pukul", "kena_muka"), (80.46, 1, "pukul2", "tangkis")], ("ren", "kaito"), (1.08, 1.08), (None, None),
                (((80.70, "a_pukul"), (80.80, "a_pukul"), (80.92, "t_pukul"), (81.04, "kena"), (81.25, "limbung"), (81.7, "limbung")), ((80.70, "a_pukul"), (80.80, "a_pukul"), (80.92, "t_pukul"), (81.04, "kena"), (81.25, "limbung"), (81.7, "limbung"))))


def _pukulan(m, T, d, gelegar=()):
    d.gambar(m, T, DN, 0.0, None, (dict(LELAH[0], sedih=.25), dict(LELAH[1], sedih=.25)))
    for n, (q, i, j, b) in enumerate(d.kejadian):
        c = DN + d.titik(n)
        debu(m, c * V(1, 0, 1), T - q, 1.3, 7, .5, .30)
        if 0 < T - q < .22 and b != "hindar":
            z = unit(m.eye - c)
            gelombang(m, c - V(0, .2, 0), .3 + 9 * (T - q), .30, .2 + 3.4 * (T - q), 3)


def tinju_a(m, T):
    redup(m, T, DN + V(0, 4, 2))
    perang(m, T, 12.5, 170, 12, luas=38.0)
    _pukulan(m, T, _tinju_a())


def tinju_b(m, T):
    redup(m, T, DN + V(0, 4, 2), .06 + .4 * max(0, 1 - 8 * abs(T - 80.95)))
    kerumunan(m, T, ("siaga", "siaga"), 12.0, 44.0, 170)
    d = _tinju_b()
    _pukulan(m, T, d)
    t = T - 80.93
    if t > 0:                                                                  # dua tinju bertemu, keduanya terpental
        c = DN + V(0, 2.1, 0)
        percik(m, c, t, 60, 11, 3, 3, .7, .10, 6)
        gelombang(m, DN + V(0, .1, 0), .5 + 14 * t, 1.4, .15 + 1.4 * t, 3)
        debu(m, DN, t, 3.4, 12, .8, .4)


# ------------------------------------------------------------ satu serangan terakhir
TEBAS = 82.70


@lru_cache(None)
def _terakhir():
    ren = Pelaku([(80.9, -.95, 0, 8.6, pi), (81.75, -.95, 0, 8.4, pi), (82.05, -.95, 0, 7.6, pi), (82.40, -.95, 0, 4.2, pi), (82.62, -.95, 0, 1.6, pi), (82.80, -.95, 0, -.9, pi), (83.05, -.95, 0, -2.6, pi), (83.4, -.95, 0, -2.9, pi), (85.2, -.95, 0, -2.9, pi)],
                 [(80.9, "limbung"), (81.15, "limbung"), (81.38, "jongkok"), (81.62, "jongkok"), (81.85, "a_kanan"), (82.0, "maju"), (82.42, "maju"), (82.56, "a_kanan"), (82.62, "a_kanan"), (82.72, "t_kanan"), (82.84, "l_kanan"), (83.9, "l_kanan"), (84.6, "limbung"), (85.2, "limbung")], "ren", 1.0)
    kai = Pelaku([(80.9, .95, 0, -8.6, 0), (81.75, .95, 0, -8.4, 0), (82.05, .95, 0, -7.6, 0), (82.40, .95, 0, -4.2, 0), (82.62, .95, 0, -1.6, 0), (82.80, .95, 0, .9, 0), (83.05, .95, 0, 2.6, 0), (83.4, .95, 0, 2.9, 0), (85.2, .95, 0, 2.9, 0)],
                 [(80.9, "limbung"), (81.20, "limbung"), (81.42, "jongkok"), (81.66, "jongkok"), (81.88, "a_kanan"), (82.0, "maju"), (82.42, "maju"), (82.56, "a_kanan"), (82.62, "a_kanan"), (82.72, "t_kanan"), (82.84, "l_kanan"), (83.9, "l_kanan"), (84.6, "limbung"), (85.2, "limbung")], "kaito", 1.0)
    return ren, kai


def _akhir_laga(m, T):
    w = (0 if T < 81.5 else -1 if T < 81.72 else 2 if T < 84.0 else -1)
    a, b = _terakhir()
    e = ease(82.9, 83.8, T)
    a.gambar(m, T, DN, w, dict(marah=.9 * (1 - e), senyum=-.6, mata=1.05, buka=.9 * denyut(81.9, 82.9, T), sedih=.8 * e))
    b.gambar(m, T, DN, w, dict(marah=.9 * (1 - e), senyum=-.6, mata=1.0, buka=.9 * denyut(81.9, 82.9, T), sedih=.8 * e))
    for k, g, q in ((a, 0, TEBAS), (b, 4, TEBAS)):
        if 81.70 < T < 84.0:
            z = k.letak(T)[:3]
            if T < 82.1:
                gelombang(m, DN + z, .4 + 5 * (T - 81.7), 1.0, .1 + 2.2 * (T - 81.7), g)
        if 82.05 < T < 83.3:                                                   # jejak api dan jejak es di belakang pelari
            for j in range(9):
                tt = 82.05 + .085 * j
                if T > tt + .05:
                    p = DN + k.letak(tt)[:3]
                    u = (T - tt) / .9
                    if g == 0:
                        nyala(m, p, 1.1 * max(0, sin(pi * min(1, .2 + u))), T, j)
                    else:
                        dinding_es(m, p[None], np.array([min(1, 5 * u)]), 1.2 * (1 - ease(.8, 1.3, u)), j)
        A = rot(k.letak(q)[3])
        sabet(m, A @ V(2.0, .8, .3), A @ V(-2.0, -.3, 1.4), DN + k.letak(q)[:3] * V(1, 0, 1) + V(0, 1.75, 0), q - .10, q + .05, T, g, 1.0, .6)
    if T > TEBAS:
        t = T - TEBAS
        for g in (0, 4):
            percik(m, DN + V(0, 1.7, 0), t, 90, 15, 11 + g, g, 1.1, .15, 6)
        gelombang(m, DN + V(0, .1, 0), .6 + 17 * t, 1.8, .1 + 1.1 * t, 0)
        gelombang(m, DN + V(0, .1, 0), .3 + 12 * t, 1.5, .1 + 1.1 * t, 4)


def terakhir(m, T):
    """Pedang patah menyala untuk terakhir kali."""
    redup(m, T, DN + V(0, 3, 0), .08 + 1.0 * max(0, 1 - 7 * abs(T - TEBAS - .04)))
    kerumunan(m, T, ("siaga", "siaga"), 11.0, 46.0, 190, bersih=6.0)
    _akhir_laga(m, T)


def kena_dua(m, T):
    """Hening. Keduanya kena."""
    redup(m, T, DN + V(0, 4, 0))
    kerumunan(m, T)
    _akhir_laga(m, T)


def _suasana_akhir(m, T, pusat, cahaya=.08):
    langit_danau(m, T, pusat, cahaya, .16)
    salju_turun(m, T, DN, 8, 170, .10, 8, 32, .5)
    bara_api(m, T, DN + V(-3, 0, 0), 5, 35, 5, .16)


def rebah_(m, T):
    """Mereka jatuh berdampingan."""
    _suasana_akhir(m, T, DN + V(0, 5, 0))
    u = np.clip((T - 85.05) / .85, 0, 1)
    j = u * u * (1 + .0 * u)
    j = j if u < 1 else 1 - .06 * denyut(85.9, 86.15, T)
    tg = _tangan(T) if T > 86.0 else None
    rebah_dua(m, T, (lerp(.7, .3, u), lerp(.7, .3, u)), 1, tg, jatuh=float(j), sedih=(.6, .6))
    if T > 85.6:
        pedang_jatuh(m, T, .3)
    for z in (-1, 1):
        debu(m, DN + V(.95 * z, 0, 1.0 * z), T - 85.88, 2.2, 10, .8, .4)
    jejak_akhir(m, T, .55 * ease(85.7, 86.3, T))
    kerumunan(m, T)


# ------------------------------------------------------------ tali merah
def _tangan(T):
    """Letak dua tangan bertali: tergeletak hampir bersentuhan, lalu saling menggenggam di akhir."""
    g = ease(115.7, 116.6, T)
    n = .035 * sin(2.0 * T)
    a, b = V(-.24, .17, -.20), V(.24, .17, .20)
    return DN + lerp(a, V(-.10, .52 + .3 * n, -.02), g), DN + lerp(b, V(.10, .52 + .3 * n, .02), g)


def tali2(m, T):
    """Di pergelangan keduanya, separuh tali merah yang sama."""
    _suasana_akhir(m, T, DN + V(0, 3, 0), .12)
    e = ease(88.6, 89.4, T)
    rebah_dua(m, T, (lerp(.35, .9, e), lerp(.35, .9, e)), 1, _tangan(T), toleh=(-.75 * e, -.75 * e), sedih=(.7, .7))
    pedang_jatuh(m, T, .2)
    jejak_akhir(m, T, .5)
    kerumunan(m, T)


def bisik(m, T):
    """Kaito berbisik."""
    _suasana_akhir(m, T, DN + V(1, 3, 0), .14)
    rebah_dua(m, T, (.85, .75), 1, _tangan(T), (0, .85 * bicara(T) * (91.2 < T < 93.3)), (-.75, -.75), (.5, .9))
    pedang_jatuh(m, T, .2)
    jejak_akhir(m, T, .45)
    kerumunan(m, T)


def dingin(m, T):
    """Ren membeku mendengarnya, lalu menjawab."""
    k = ease(93.75, 94.0, T)
    _suasana_akhir(m, T, DN + V(-1, 3, 0), .14)
    rebah_dua(m, T, (lerp(.85, 1.35, k), .95), 1, _tangan(T), (.85 * bicara(T) * (94.9 < T < 96.3) + .3 * denyut(93.8, 94.8, T), 0), (-.75, -.75), (.9, .8))
    pedang_jatuh(m, T, .2)
    jejak_akhir(m, T, .45)
    kerumunan(m, T)


def _ke_bukit(p):
    return np.arctan2(BUKIT[0] - p[:, 0], BUKIT[2] - p[:, 2])


def berbalik(m, T):
    """Satu demi satu, kedua pasukan berbalik."""
    langit_danau(m, T, DN + V(0, 5, 0), .10, .16)
    r = np.random.default_rng(71).random((3, 44))
    i, j = np.divmod(np.arange(44), 4)
    x = np.where(j < 2, -1, 1) * (1.7 + 2.5 * (j % 2) + .5 * r[0])
    z = 9.0 - 3.0 * i + .8 * r[1]
    p = np.stack((x, 0 * x, z), 1)
    awal = np.where(x < 0, TIMUR, BARAT) + .5 * (r[2] - .5)
    tuju = _ke_bukit(p)
    u = np.array([ease(96.7 + .13 * a + .25 * b, 97.15 + .13 * a + .25 * b, T) for a, b in zip(i, r[2])])
    tuju = np.where(x < 0, np.where(tuju < 0, tuju + 2 * pi, tuju), np.where(tuju > 0, tuju - 2 * pi, tuju))
    y = lerp(awal, tuju, u)
    k = x < 0
    massa(m, "sam", DN + p[k], y[k], "diam", T, 73)
    massa(m, "nin", DN + p[~k], y[~k], "diam", T, 74)
    biksu(m, T, DN + BUKIT, 0, 1.6)
    salju_turun(m, T, DN + V(0, 0, 5), 8, 130, .10, 9, 33, .5)
    pasukan(m, T, "diam", 0, 9.0, (-30, 14), 5, 12, 5, lambda p: np.where(p[:, 0] < 0, TIMUR, BARAT) if T < 97.6 else _ke_bukit(p))


# ------------------------------------------------------------ topeng itu bernama biksu
def bayangan_oni(m, T, o, arah, tanduk_, cakar, s=1.0):
    """Bayangan di salju: tubuh biksu, tetapi bertanduk."""
    d = unit(V(arah[0], 0, arah[2]))
    x = V(d[2], 0, -d[0])
    P = lambda a, b: o + s * (a * x + b * d) + V(0, .035, 0)
    def isi(q):
        segi(m, np.array([P(*z) for z in q]), PIJAR if False else CAT, NAVY)
    y = lambda a, b, c, e: isi((a, b, c, e))
    g = .03 * sin(2.6 * T)
    y((-.62, -.3), (.62, -.3), (.52 + g, 3.3), (-.52 + g, 3.3))
    y((-.52 + g, 3.3), (.52 + g, 3.3), (.44 + g, 4.3), (-.44 + g, 4.3))
    c = np.linspace(0, 2 * pi, 17)
    for a, b in zip(c, c[1:]):                                                 # kepala
        isi(((g, 4.7), (g + .60 * sin(a), 4.7 + .72 * cos(a)), (g + .60 * sin(b), 4.7 + .72 * cos(b)), (g, 4.7)))
    if tanduk_ < .98:                                                          # caping memudar menjadi tanduk
        w = 1.35 * (1 - .75 * tanduk_)
        isi(((g - w, 4.75), (g + w, 4.75), (g + .1, 5.85), (g - .1, 5.85)))
    if tanduk_ > .02:
        for e in (-1, 1):
            u = np.linspace(0, tanduk_, 9)
            k = [(g + e * (.34 + .95 * sin(1.7 * v)), 5.15 + 2.1 * v ** 1.3) for v in u]
            L = [.24 * (1 - v / max(tanduk_, .05)) + .012 for v in u]
            for (a, b), (c_, d_), l0, l1 in zip(k, k[1:], L, L[1:]):
                isi(((a - l0, b), (a + l0, b), (c_ + l1, d_), (c_ - l1, d_)))
    for e in (-1, 1):                                                          # lengan dan cakar memanjang
        t = (e * (1.05 + 1.1 * cakar), 3.2 - .3 * cakar)
        isi(((e * .45, 4.05), (e * .45, 3.55), (t[0], t[1] - .13), (t[0], t[1] + .13)))
        if cakar > .05:
            for j in range(4):
                a = -.9 + .55 * j
                isi(((t[0], t[1] + .12), (t[0], t[1] - .12), (t[0] + e * .95 * cakar * cos(a), t[1] + .95 * cakar * sin(a)), (t[0] + e * .95 * cakar * cos(a), t[1] + .95 * cakar * sin(a))))


def tanduk_bukit(m, T):
    """Senyumnya tidak berubah, tetapi bayangannya bertanduk."""
    langit_danau(m, T, DN + BUKIT + V(-1, 3.5, -4), .20)
    biksu(m, T, DN + BUKIT, .10, 1.0, toleh=-.05, tunduk=-.10, senyum=1.15, mata=.45)
    bayangan_oni(m, T, DN + BUKIT + V(0, .22, .1), V(-.35, 0, .76), ease(101.05, 102.1, T), ease(101.7, 102.5, T))
    salju_turun(m, T, DN + BUKIT + V(0, -2, 3), 8, 80, .12, 9, 34)


def _retak_wajah(m, c, H, u):
    """Kulit manusia itu retak; cahaya merah merembes dari dalam."""
    if u < .02:
        return
    M = K_.Muka(m, c, H, K_.SPEC["biksu"].ratio)
    for q in (((-.05, .44), (-.10, .31), (-.02, .22), (-.06, .10), (.0, .0)), ((.36, .30), (.31, .20), (.38, .10), (.33, -.02), (.39, -.12)), ((-.40, .16), (-.34, .04), (-.41, -.08), (-.35, -.18)), ((.10, .40), (.15, .30), (.08, .22))):
        x = u * (len(q) - 1)
        n = min(len(q) - 1, int(x))
        k = list(q[:n + 1])
        if n < len(q) - 1:
            k.append(tuple(lerp(np.array(q[n]), np.array(q[n + 1]), x - n)))
        M.garis(k, .020 * min(1, .4 + u), HITAM)
        M.garis(k, .010 * min(1, .4 + u), PIJAR, 0, .016)


def _tanduk_oni(m, c, H, u, s=1.0):
    if u > .03:
        for d in (-1, 1):
            tanduk(m, c + H @ V(.24 * d, .36, .26), H @ unit(V(.45 * d, .9, .35)), H @ V(-.25 * d, .55, -.1), 1.25 * u * s, .125 * min(1, .4 + u) * s, BATA, 8, 10, .024)


def _mata_oni(m, c, H, u):
    for d in (-1, 1):
        if u > .05:
            bola(m, c + H @ V(.175 * d, .045, .475), V(.115, .10 * u, .05), PIJAR, H, .020, 0, 13, 9)
            bola(m, c + H @ V(.175 * d, .045, .520), V(.022, .085 * u, .02), HITAM, H, 0, 0, 7, 6)


def sosok_oni(m, T, c, s, u):
    """Oni raksasa dari asap gelap di belakang biksu: tanduk, mata menyala, dan seringai."""
    if u < .02:
        return
    r = np.random.default_rng(77).random((4, 34))
    a = 2 * pi * r[0] + .15 * T * np.sign(r[3] - .5)
    p = c + s * np.stack((np.cos(a) * (1.4 + 1.9 * r[1]), -2.6 + 3.4 * r[2], -1.2 + .5 * np.sin(a)), 1) * V(1, u, 1)
    asap(m, p, s * (.75 + .7 * r[3]) * u, .18 + .20 * r[1], 1, 3)
    k = c + V(0, s * (1.1 * u + .10 * sin(1.7 * T)), 0)
    bola(m, k, V(1.55, 1.45, 1.2) * s * u, CAT, eye3, .05 * s, ARANG, 29, 19)
    bola(m, k + V(0, -.80, .35) * s * u, V(1.25, .85, 1.05) * s * u, CAT, eye3, .05 * s, ARANG, 25, 15)
    for d in (-1, 1):
        tanduk(m, k + s * u * V(.85 * d, 1.0, .3), unit(V(.75 * d, .75, .2)), V(-.55 * d, .8, 0), 2.6 * s * u, .34 * s * u, BATA, 10, 12, .05 * s)
        m.rod(k + s * u * V(.22 * d, .28, 1.22), k + s * u * V(1.0 * d, .72, .98), .13 * s * u, CAT, HITAM_ if "HITAM_" in globals() else NAVY, 8)
        bola(m, k + s * u * V(.58 * d, .22, 1.06), V(.36, .20, .16) * s * u, PIJAR, roll(.35 * d), .03 * s, 0, 17, 11)
        bola(m, k + s * u * V(.52 * d, .22, 1.20), V(.06, .16, .06) * s * u, HITAM, roll(.35 * d), 0, 0, 9, 7)
        tanduk(m, k + s * u * V(.55 * d, -.95, 1.28), unit(V(.12 * d, 1, .25)), V(-.1 * d, 0, -.2), .85 * s * u, .15 * s * u, KREM, 5, 9, .03 * s)
    x = np.linspace(-1, 1, 11)
    q = [k + s * u * V(.92 * w, -.78 + .30 * w * w, 1.34 - .30 * w * w) for w in x]
    for a_, b_ in zip(q, q[1:]):
        m.rod(a_, b_, .10 * s * u, PIJAR, 0, 7)


def topeng_(m, T):
    """Dari belakang biksu: seluruh perang di bawah adalah tontonannya."""
    langit_danau(m, T, DN + V(0, 14, -50), .12)
    biksu(m, T, DN + BUKIT + V(0, 0, 2.2), .04, 1.0, ((-.95, 2.1, .75), (.52, 1.75, .42)), toleh=.25 * sin(1.2 * T), tunduk=.10, senyum=1.2)
    r = np.random.default_rng(81).random((3, 170))
    p = np.stack((-34 + 68 * r[0], 0 * r[0], -28 + 46 * r[1]), 1)
    p = p[np.hypot(p[:, 0], p[:, 2]) > 7]
    k = p[:, 0] < 0
    massa(m, "sam", DN + p[k], _ke_bukit(p)[k], "diam", T, 83)
    massa(m, "nin", DN + p[~k], _ke_bukit(p)[~k], "diam", T, 84)
    for j in range(8):
        panji_klan(m, DN + V(-30 + 8.4 * j, 0, -14 + 9 * (j % 3)), T, int(j > 3), 9, 1.3, j)
    kobaran(m, T, DN + np.stack((-32 + 26 * r[0][:18], 0 * r[0][:18], -26 + 42 * r[2][:18]), 1), 1.4 + r[1][:18])
    dinding_es(m, DN + np.stack((6 + 26 * r[1][:26], 0 * r[0][:26], -26 + 42 * r[2][:26]), 1), np.ones(26), 2.0 + 2.2 * r[0][:26], 2)
    salju_turun(m, T, DN + BUKIT + V(0, -3, 6), 9, 80, .12, 9, 35)


def oni_(m, T):
    """Wajah manusia itu hanya kulit yang dipakai."""
    u = ease(105.6, 106.9, T)
    langit_danau(m, T, DN + BUKIT + V(0, 4, 3), .22 + .10 * u * sin(9 * T))
    lepas = ease(105.45, 106.3, T)                                             # caping terangkat angin dan jatuh ke belakang
    c, H = biksu(m, T, DN + BUKIT, .08, 1.0, toleh=.12 * sin(1.4 * T) * (1 - u), tunduk=lerp(.12, -.14, u), senyum=1.2 + .25 * u, mata=.45 * (1 - ease(106.2, 106.4, T)) + .05, topi=lepas < .02)
    if 0.02 <= lepas:
        t = T - 105.46
        o = c + H @ V(0, .14, 0) + V(1.6 * t * t, 2.6 * t - 1.6 * t * t, -4.0 * t * t)
        if o[1] > BUKIT[1] + .1:
            R = H @ tilt(.10) @ roll(-4.0 * t * t) @ tilt(-5.0 * t * t)
            putar(m, o, [.02, 1.06, 1.10, .60, .06, .02], [.0, -.12, -.08, .28, .60, .61], CAT, KHEKI, R, 1.0, .034, 37)
    _retak_wajah(m, c, H, ease(105.7, 107.0, T))
    _mata_oni(m, c, H, ease(106.3, 106.6, T))
    _tanduk_oni(m, c, H, ease(106.4, 107.3, T))
    sosok_oni(m, T, DN + BUKIT + V(0, 6.9, -6.0), 2.1, ease(107.0, 108.6, T))
    bara_api(m, T, DN + BUKIT + V(0, 0, -1), 5, 70 if T > 106 else 10, 8, .4)
    salju_turun(m, T, DN + BUKIT + V(0, -2, 3), 8, 60, .12, 9, 36)


def arah(m, T):
    """Dua puluh ribu bilah menuju satu musuh yang sama."""
    langit_danau(m, T, DN + V(0, 7, -10), .18 + .05 * sin(8 * T))
    r = np.random.default_rng(91).random((3, 420))
    p = np.stack((-24 + 48 * r[0], 0 * r[0], -30 + 46 * r[1]), 1)
    p = p[(np.abs(p[:, 0]) > 1.1) & ((p[:, 2] < 4) | (np.abs(p[:, 0]) > 4.2 + .25 * (p[:, 2] - 4)))]
    u = 110.1 + .035 * (18 - p[:, 2])                                          # bilah terangkat dari depan ke belakang
    k = p[:, 0] < 0
    jenis = np.where(T > u, "acung", "diam")
    # kedua klan sudah bercampur: samurai dan ninja berdiri bahu-membahu
    campur = r[2][:len(p)] > .5
    massa(m, "sam", DN + p[campur], _ke_bukit(p)[campur], jenis[campur], T, 93)
    massa(m, "nin", DN + p[~campur], _ke_bukit(p)[~campur], jenis[~campur], T, 94)
    for j in range(8):
        panji_klan(m, DN + V(-23 + 6.6 * j, 0, -12 + 8 * (j % 3)), T, j % 2, 9, 1.3, j)
    o = DN + BUKIT
    c, H = biksu(m, T, o, 0, 1.6, topi=False, senyum=1.4, mata=.05)
    sosok_oni(m, T, o + V(0, 10, -7), 5.2, 1.0)
    bara_api(m, T, o + V(0, -3, 0), 10, 60, 14, .3, 8, 0, .12)
    salju_turun(m, T, DN + V(0, 3, 14), 13, 130, .14, 12, 37)


def napas(m, T):
    """Mata mereka terbuka."""
    e = ease(113.7, 114.1, T)
    _suasana_akhir(m, T, DN + V(0, 3, 0), .12)
    rebah_dua(m, T, (lerp(.15, 1.0, e), lerp(.15, 1.0, e)), 1, _tangan(T), toleh=(-.75 * ease(114.3, 114.9, T),) * 2, sedih=(.35, .35), marah=.5 * ease(114.9, 115.5, T), senyum=lerp(-.25, .15, ease(115.0, 115.6, T)))
    pedang_jatuh(m, T, .2)
    jejak_akhir(m, T, .35)
    kerumunan(m, T, ke_=_ke_bukit)


def genggam(m, T):
    """Dua tangan saling menggenggam; tali merah itu bersatu, api dan es berputar bersama."""
    u = ease(116.5, 117.6, T)
    _suasana_akhir(m, T, DN + V(0, 2.2, 0), .12 + .45 * u)
    rebah_dua(m, T, (1.0, 1.0), 1, _tangan(T), toleh=(-.75, -.75), sedih=(.1, .1), marah=.7, senyum=.2)
    a, b = _tangan(T)
    c = .5 * (a + b)
    if u > 0:
        n = 13
        for w in (0, 4):                                                       # dua pita cahaya saling melilit ke langit
            f = np.arange(n) / n
            g = 2 * pi * (1.3 * f + .55 * T) + (pi if w else 0)
            R = (1.75 + 1.2 * f) * u
            p = c + np.stack((R * np.cos(g), .25 + 4.0 * f * u, R * np.sin(g)), 1)
            for j in range(n):
                if np.linalg.norm(p[j] - m.eye) > 3.4:
                    if w == 0:
                        nyala(m, p[j], (.34 - .008 * j) * u, T, j, warna=0)
                    else:
                        kristal(m, p[j], unit(V(-sin(g[j]), .7, cos(g[j]))), .50 * u, .085, 0, .016)
        kilau(m, c + .35 * unit(m.eye - c), .9 * denyut(116.5, 117.1, T), m.eye, .2)
        gelombang(m, DN, .5 + 7 * max(0, T - 116.6), .8, .1 + .75 * max(0, T - 116.6), 0)
        gelombang(m, DN, .3 + 5 * max(0, T - 116.6), .7, .1 + .75 * max(0, T - 116.6), 4)
        bara_api(m, T, DN, 4, 60, 6, .6)
        bara_api(m, T, DN, 4, 60, 6, .6, 19, 4)
    pedang_jatuh(m, T, .2 + .5 * u)
    jejak_akhir(m, T, .35 + .6 * u)
    kerumunan(m, T, ke_=_ke_bukit)




SHOTS = (
    bidik("kait", busur(*[(t, DN, a, r, y, DN + V(0, .3, 0), f, b) for t, a, r, y, f, b in ((0, 28, 3.4, 8.6, 50, -4), (2.4, 78, 4.2, 8.0, 50, 0), (4.75, 132, 5.6, 7.0, 53, 4))]), "danau", tuple(DN), 18, .24),
    bidik("senyum_bukit", di(DN + BUKIT, (4.7, (4.4, 1.0, 7.4), (-.1, 3.2, 0), 47, 0), (6.0, (2.6, 1.2, 5.6), (0, 3.05, .1), 43, 0), (7.4, (1.5, 1.5, 4.5), (0.05, 2.95, .2), 40, 0)), "danau", tuple(DN + BUKIT), 18, .26),
    bidik("ren_api", pantau(_kata_ren(), KM, (7.35, -118, 7.6, 1.5, 2.1, 55, -4), (8.6, -58, 7.6, 1.3, 2.1, 55, 0), (10.0, 4, 7.6, 1.4, 2.2, 56, 0), (11.4, 52, 9.6, 2.2, 2.2, 57, 3)), "malam", tuple(KM), 22, .20, ((7.5, 11.0),), ((10.72, 11.05),)),
    bidik("kaito_es", pantau(_kata_kaito(), KN, (11.35, 92, 9.2, 1.7, 2.3, 57, 5), (12.4, 44, 7.6, 1.4, 2.1, 55, 0), (13.6, -12, 7.8, 1.6, 2.2, 56, -2), (14.85, -56, 9.4, 2.8, 2.0, 57, -4)), "malam", tuple(KN), 22, .20, ((11.4, 14.2),), ((13.92, 14.2),)),
    bidik("latih", pantau(Tengah(_latih()), JB, (14.8, 56, 9.0, 2.2, .35, 46, 3), (16.9, -2, 8.2, 1.5, .45, 45, 0), (18.95, -56, 8.8, 2.2, .40, 46, -3)), "malam", tuple(JB + V(0, 2, 0)), 18, .24, ((14.9, 18.8),)),
    bidik("tali", di(JB, (18.9, (1.8, 4.3, 7.6), (0, 3.55, .3), 40, 1), (20.1, (.8, 4.0, 6.0), (0, 3.45, .3), 37, 0), (21.6, (-.5, 4.1, 6.4), (0, 3.65, .3), 38, 0), (23.65, (-1.5, 4.2, 6.8), (0, 3.7, .3), 38, -1)), "malam", tuple(JB + V(0, 2, 0)), 14, .28),
    bidik("ayah", di(JB, (23.6, (-13.6, 6.6, 3.2), (0, 2.5, 0), 44, 0), (25.4, (-10.6, 5.6, 2.9), (.3, 2.6, 0), 45, 0), (26.75, (-9.2, 4.6, 2.6), (.6, 2.8, 0), 46, 0)), "fajar", tuple(JB + V(0, 2, 0)), 20, .26),
    bidik("biksu_a", di(KM, (26.7, (-1.2, 2.2, 7.6), (.35, 2.5, 0), 45, 0), (28.0, (-.4, 2.3, 6.8), (.35, 2.5, 0), 44, 0)), "malam", tuple(KM), 16, .27),
    bidik("biksu_b", di(KN, (27.95, (-.4, 2.3, 6.8), (.35, 2.5, 0), 44, 0), (28.525, (0, 2.35, 6.4), (.35, 2.525, 0), 43.5, 0), (29.1, (.4, 2.4, 6.0), (.35, 2.55, 0), 43, 0)), "malam", tuple(KN), 16, .27),
    bidik("pisah", di(JB, (29.05, (-10.4, 4.0, 2.4), (0, 3.0, .2), 50, 0), (29.75, (-10.8, 4.3, 2.3), (0, 3.2, .2), 51, 0), (30.75, (-12.2, 4.9, 2.2), (0, 3.3, .2), 52, 0)), "fajar", tuple(JB + V(0, 2, 0)), 26, .22),
    bidik("beku", pantau(_hunjam_kaito(), SG, (30.7, 74, 15.0, 15.5, .2, 57, 4), (31.6, 36, 9.6, 5.2, 1.4, 56, 1), (32.45, 10, 8.8, 2.3, 2.3, 57, 0), (32.74, 2, 8.4, 2.2, 1.3, 56, -1), (33.75, -28, 13.5, 6.4, .3, 58, -3)), "gugur", tuple(SG), 28, .20, ((30.8, 33.6),), ((32.74, 33.1),)),
    bidik("bakar", pantau(_tebas_ren(), SG, (33.7, -52, 8.6, 2.6, 1.9, 57, -4), (34.4, -14, 8.6, 2.3, 1.3, 57, 0), (35.35, 22, 12.4, 4.2, .6, 58, 3)), "gugur", tuple(SG), 28, .20, ((33.8, 35.2),), ((34.42, 34.8),)),
    bidik("uap_", pantau(Tengah(_duel_uap(False)), SG, (35.3, 46, 8.0, .5, 1.7, 55, 4), (36.3, 4, 7.2, .3, 1.7, 55, 0), (37.4, -44, 6.8, .4, 1.8, 54, -4), (38.05, -34, 6.5, .5, 1.9, 53, -2)), "gugur", tuple(SG), 24, .20, ((35.4, 38.0),)),
    bidik("dewasa", busur((38.0, SG, -34, 7.4, 1.0, SG + V(0, .75, 0), 50, -2), (39.0, SG, -4, 6.2, .9, SG + V(0, .85, 0), 47, 0), (39.95, SG, 24, 5.8, .9, SG + V(0, .9, 0), 45, 2)), "gugur", tuple(SG), 16, .25),
    bidik("kastel", di(KS, (39.9, (-8, 4.0, 22), (-4, 10, -20), 60, -4), (41.2, (3, 6.4, 19), (2, 11, -22), 61, 2)), "malam", tuple(KS), 40, .20, ((39.9, 41.2),), ((40.1, 41.0),)),
    bidik("kota", di(KT, (41.15, (14, 24, 30), (0, 6, -30), 58, 4), (42.15, (4, 19, 24), (-6, 7, -20), 58, 0)), "malam", tuple(KT), 40, .20, ((41.15, 42.1),)),
    bidik("atap_a", di(KT, (42.1, (-23.0, 12.0, 10.6), (-17.6, 10.6, -1), 57, -4), (42.8, (-12.0, 11.6, 11.4), (-11.0, 10.6, -.4), 58, 0), (43.5, (-3.6, 10.4, 9.8), (-4.4, 9.7, .6), 57, 2), (44.15, (2.4, 10.2, 10.2), (-1.3, 9.9, .6), 57, 3)), "malam", tuple(KT + V(-8, 7, 0)), 26, .20, ((42.1, 44.1),)),
    bidik("atap_b", pantau(Tengah(_kejar_b()), KT, (44.12, 48, 9.6, 2.4, 1.9, 57, 5), (44.95, 0, 9.2, 2.0, 2.2, 58, 0), (45.8, -58, 9.8, 4.2, 2.0, 58, -5), nama="atap_b"), "malam", tuple(KT + V(11, 8, 0)), 26, .20, ((44.2, 45.8),), ((44.92, 45.3),)),
    bidik("barisan", busur((45.75, DN + V(0, 0, -6), 14, 38, 6.5, DN + V(0, 4.0, -10), 55, -3), (47.4, DN + V(0, 0, -6), -2, 34, 10.0, DN + V(0, 3.8, -11), 56, 0), (49.15, DN + V(0, 0, -6), -24, 31, 15.0, DN + V(-.5, 3.4, -9), 57, 4)), "danau", tuple(DN), 44, .18),
    bidik("sam10", di(DN, (49.1, (-2.6, 1.5, 6.4), (-13, 2.9, -2), 55, 4), (49.9, (-3.6, 1.8, 7.0), (-13.5, 3.1, -2), 56, 1), (50.65, (-5.4, 2.9, 8.0), (-14.5, 3.2, -2), 57, -2)), "danau", tuple(DN + V(-14, 0, 0)), 30, .2),
    bidik("nin10", di(DN, (50.6, (5.4, 2.9, 8.0), (14.5, 3.2, -2), 57, 2), (51.5, (3.6, 1.8, 7.0), (13.5, 3.1, -2), 56, -1), (52.45, (2.6, 1.5, 6.4), (13, 2.9, -2), 55, -4)), "danau", tuple(DN + V(14, 0, 0)), 30, .2),
    bidik("hadap", di(DN, (52.4, (10.8, 3.3, 3.6), (-5, 2.3, 0), 48, 3), (53.3, (10.2, 3.1, 3.4), (-5, 2.3, .1), 45, 0), (54.05, (9.2, 2.9, 3.2), (-5, 2.2, .2), 43, -3)), "danau", tuple(DN + V(0, 0, 0)), 26, .22, (), ((53.6, 54.05),)),
    bidik("tabrak", busur((54.0, DN, 2, 13.8, 1.5, DN + V(0, 2.6, 0), 58, 4), (54.85, DN, -22, 12.4, 2.8, DN + V(0, 2.2, 0), 57, 0), (55.6, DN, -66, 21.0, 19.0, DN + V(0, 1.2, 0), 57, -2), (56.38, DN, -118, 32.0, 43.0, DN + V(0, 0, 0), 57, -3)), "danau", tuple(DN), 46, .16, ((54.2, 56.3),), ((54.95, 55.2),)),
    bidik("temu", pantau(Tengah(_duel1()), DN, (56.35, 242, 32.0, 43.0, .2, 57, -3), (57.3, 182, 24.0, 28.0, .8, 57, -2), (58.45, 110, 12.0, 8.6, 1.8, 54, 0), (59.6, 44, 10.4, 1.9, 2.0, 55, 3), (60.5, -6, 9.6, 3.6, 1.9, 55, 0), (61.25, -52, 9.2, 1.0, 2.5, 56, -3), (61.85, -90, 9.6, 3.4, 2.0, 55, 0), (62.5, -128, 10.4, 7.4, 1.7, 55, 2), (63.05, -160, 11.4, 5.2, 1.9, 56, 3), nama="temu"), "danau", tuple(DN), 34, .18, ((56.4, 62.9),)),
    bidik("matahari", busur((63.0, DN + V(-1.6, 0, 2), 92, 7.2, 1.3, DN + V(-1.6, 2.6, 1.5), 56, 5), (63.5, DN + V(-1.6, 0, 1.8), 66, 8.2, 1.1, DN + V(-2.0, 3.6, .2), 59, 3), (64.25, DN + V(-1.6, 0, 1), 24, 10.4, .9, DN + V(-4.4, 7.8, -8), 64, 0), (65.4, DN + V(-1.6, 0, 1), 2, 11.6, 1.0, DN + V(-2.4, 7.6, -8), 64, -2), (66.55, DN + V(-1.6, 0, 1), -24, 12.0, 1.3, DN + V(-.4, 6.0, -6), 62, -3)), "danau", tuple(DN), 26, .2, ((63.1, 64.2),), ((64.45, 64.8), (65.9, 66.5))),
    bidik("bulan", busur((66.5, DN + V(1.6, 0, 2), -92, 7.2, 1.3, DN + V(1.6, 2.6, 1.5), 56, -5), (67.0, DN + V(1.6, 0, 1.8), -66, 8.2, 1.1, DN + V(2.0, 3.6, .2), 59, -3), (67.8, DN + V(1.6, 0, 1), -24, 10.4, .9, DN + V(4.4, 7.6, -8), 64, 0), (68.9, DN + V(1.6, 0, 1), 0, 11.6, 1.0, DN + V(4.8, 5.6, -8), 63, 2), (70.15, DN + V(1.6, 0, 1), 26, 12.4, 1.5, DN + V(2.4, 7.4, -8), 63, 3)), "danau", tuple(DN), 26, .2, ((66.6, 67.6),), ((68.85, 69.4),)),
    bidik("naga_a", busur((70.1, DN + V(0, 0, -10), -44, 28, 2.0, DN + V(0, 9.0, -10), 62, -5), (71.2, DN + V(0, 0, -10), -4, 29, 2.8, DN + V(0, 10.4, -11), 62, 0), (72.25, DN + V(0, 0, -10), 36, 29, 4.4, DN + V(0, 12.0, -13), 61, 5)), "danau", tuple(DN), 34, .18, ((70.1, 72.2),)),
    bidik("naga_b", busur((72.2, DN + V(0, 0, -13), 34, 26, 9.0, DN + V(-.2, 15.2, -15), 60, 4), (73.3, DN + V(0, 0, -12), 0, 22.6, 9.6, DN + V(0, 13.6, -12), 60, 0), (74.05, DN + V(0, 0, -12), -24, 26, 11.0, DN + V(0, 13.0, -12), 62, -4)), "danau", tuple(DN), 34, .18, ((72.3, 73.4),), ((73.4, 74.0),)),
    bidik("baja", pantau(Tengah(_duel_baja()), DN, (74.0, 166, 20.0, 27.0, .6, 56, -3), (74.8, 114, 10.8, 7.0, 1.8, 55, 0), (75.55, 66, 9.0, 1.4, 2.0, 54, 1), (76.35, 14, 9.4, 3.2, 1.9, 54, 3)), "danau", tuple(DN), 28, .2, ((74.1, 76.3),)),
    bidik("patah", busur((76.3, DN, -14, 7.2, 1.7, DN + V(0, 2.3, 0), 50, -2), (76.8, DN, 2, 6.4, 1.6, DN + V(0, 2.4, 0), 48, 0), (77.35, DN, 40, 7.0, 3.0, DN + V(0, 2.4, 0), 50, 4)), "danau", tuple(DN), 18, .24, (), ((76.8, 77.0),)),
    bidik("tinju_a", pantau(Tengah(_tinju_a()), DN, (77.3, 38, 8.8, 1.3, 2.0, 53, 3), (78.4, -24, 8.0, 5.6, 1.8, 52, 0), (79.55, -92, 8.0, 1.5, 2.0, 53, -3)), "danau", tuple(DN), 20, .22, ((77.4, 79.5),)),
    bidik("tinju_b", busur((79.5, DN, -20, 7.8, 1.5, DN + V(.1, 2.0, 0), 52, 3), (80.4, DN, 32, 7.8, 4.6, DN + V(.1, 1.8, 0), 51, 0), (81.25, DN, 78, 11.4, 6.4, DN + V(0, 1.2, 0), 55, -3)), "danau", tuple(DN), 22, .22, ((79.6, 81.2),), ((80.93, 81.2),)),
    bidik("terakhir", busur((81.2, DN, -8, 21.0, 24.0, DN + V(0, .4, 0), 55, 3), (81.95, DN, 2, 17.0, 9.0, DN + V(-.1, 1.0, 0), 54, 0), (82.5, DN, 28, 12.4, 1.8, DN + V(0, 1.8, 0), 54, 0), (82.85, DN, 52, 11.0, 1.4, DN + V(0, 1.9, 0), 52, 0), (83.15, DN, 72, 9.8, 1.5, DN + V(0, 1.8, 0), 54, -1), (83.45, DN, 86, 12.8, 2.4, DN + V(0, 1.6, 0), 56, -2)), "danau", tuple(DN + V(0, 0, 2)), 28, .2, ((81.9, 83.4),), ((83.16, 83.4),)),
    bidik("kena_dua", busur((83.4, DN, 60, 13.0, 2.3, DN + V(0, 1.6, 0), 55, -1), (84.2, DN, 46, 12.2, 2.6, DN + V(0, 1.6, 0), 54, 0), (85.05, DN, 34, 11.4, 3.2, DN + V(0, 1.4, 0), 53, 1)), "danau", tuple(DN), 22, .22),
    bidik("rebah_", busur((85.0, DN, 34, 9.2, 4.2, DN + V(0, 1.2, 0), 52, 1), (85.9, DN, 62, 6.4, 6.6, DN + V(0, .5, 0), 51, 0), (87.05, DN, 96, 3.6, 7.4, DN + V(0, .3, 0), 48, -2)), "danau", tuple(DN), 18, .24, (), ((85.88, 86.2),)),
    bidik("tali2", busur((87.0, DN + V(.35, 0, 0), 84, 1.5, 6.1, DN + V(.40, .3, 0), 46, -2), (90.25, DN + V(.3, 0, 0), 108, 1.5, 5.4, DN + V(.36, .3, 0), 45, 3)), "danau", tuple(DN), 12, .3),
    bidik("bisik", di(DN, (90.2, (-1.7, 1.9, 2.3), (.55, .55, .10), 44, -2), (91.8, (-1.4, 1.7, 2.0), (.55, .55, .10), 42, 0), (93.65, (-1.2, 1.5, 1.7), (.6, .55, .10), 41, 1)), "danau", tuple(DN), 12, .3),
    bidik("dingin", di(DN, (93.6, (1.7, 1.9, -2.3), (-.55, .55, -.10), 44, 2), (94.4, (1.35, 1.6, -1.9), (-.6, .55, -.10), 40, 0), (96.45, (1.2, 1.45, -1.6), (-.6, .55, -.10), 40, -1)), "danau_", tuple(DN), 12, .3, (), ((93.8, 94.1),)),
    bidik("berbalik", di(DN, (96.4, (0, 1.9, 13.5), (0, 3.2, -8), 54, 0), (97.7, (0, 2.9, 9.0), (0, 4.6, -20), 54, 0), (99.0, (0, 5.2, 4.0), (0, 8.6, -34), 52, 0)), "danau", tuple(DN), 32, .2),
    bidik("tanduk_bukit", di(DN + BUKIT, (98.95, (.9, 2.6, 5.4), (0, 2.7, 0), 44, 0), (100.4, (1.3, 3.4, 6.8), (-.1, 2.5, .2), 46, 0), (101.6, (1.4, 6.8, 9.6), (-1.0, .8, 2.2), 50, -2), (103.05, (1.2, 8.6, 10.6), (-1.2, .3, 2.8), 51, -3)), "danau_", tuple(DN + BUKIT), 20, .22),
    bidik("topeng_", di(DN + BUKIT, (103.0, (1.9, 4.8, -4.6), (-.5, 1.0, 12), 58, 2), (104.0, (.6, 4.6, -4.0), (-.3, .8, 12), 58, 0), (105.05, (-.9, 4.4, -3.6), (0, .8, 12), 58, -2)), "danau_", tuple(DN + V(0, 0, -36)), 60, .15),
    bidik("oni_", di(DN + BUKIT, (105.0, (.9, 2.3, 4.4), (0, 3.0, .2), 42, 0), (106.4, (.4, 2.5, 3.2), (0, 3.05, .3), 40, 0), (107.4, (.3, 1.6, 5.4), (0, 4.2, -.6), 52, 0), (109.75, (-.6, .9, 9.4), (0, 6.4, -2), 60, -2)), "danau", tuple(DN + BUKIT), 24, .22, (), ((107.0, 107.8),)),
    bidik("arah", di(DN, (109.7, (0, 2.6, 17), (0, 6.5, -20), 54, 0), (111.4, (2.0, 5.0, 14), (0, 9.5, -34), 52, 1), (113.25, (0, 9.0, 10.0), (0, 14, -52), 48, 0)), "danau", tuple(DN + V(0, 0, -4)), 44, .16),
    bidik("napas", busur((113.2, DN + V(.4, 0, 0), 66, 2.4, 5.2, DN + V(.35, .3, 0), 50, 2), (116.15, DN + V(.3, 0, 0), 98, 1.4, 4.3, DN + V(.38, .4, 0), 45, -1)), "danau", tuple(DN), 12, .3),
    bidik("genggam", busur((116.1, DN + V(.3, 0, 0), 98, 1.4, 4.0, DN + V(.35, .45, 0), 45, 0), (117.3, DN + V(.2, 0, .1), 84, 2.4, 5.0, DN + V(.35, .5, .1), 48, 0), (119.8, DN, 34, 6.2, 8.4, DN + V(.5, .2, .8), 54, 4)), "danau", tuple(DN), 16, .26),
)
ISI = {s.name: globals()[s.name] for s in SHOTS}


def animate(m, t):
    ISI[m.shot](m, waktu(m.shot, t))


CUES = [                                                                       # isyarat bawaan mesin; ski, wind, rumble tidak dipakai (terdengar seperti desis)
    (10.34, "pass"), (10.74, "thump"), (11.45, "pass"), (11.82, "step"), (13.7, "pass"), (13.94, "thump"), (15.12, "click"), (15.52, "pass"),
    (16.01, "pass"), (16.42, "click"), (16.87, "pass"), (17.32, "click"), (17.83, "pass"), (18.2, "step"), (18.47, "click"), (20.03, "click"),
    (20.6, "click"), (21.0, "click"), (22.45, "chime"), (22.45, "thump"), (25.85, "step"), (30.8, "step"), (31.05, "step"), (31.3, "step"),
    (31.55, "step"), (31.8, "step"), (32.05, "step"), (32.28, "pass"), (32.74, "crack"), (32.74, "thump"), (33.95, "pass"), (34.42, "thump"),
    (35.45, "pass"), (35.84, "click"), (36.27, "pass"), (36.62, "pass"), (37.08, "click"), (37.48, "click"), (38.12, "thump"), (40.0, "thump"),
    (40.37, "thump"), (40.7, "thump"), (42.15, "step"), (42.31, "step"), (42.47, "step"), (42.63, "step"), (43.36, "thump"), (44.52, "click"),
    (44.92, "crack"), (44.92, "thump"), (44.94, "click"), (54.95, "crack"), (54.95, "thump"), (55.18, "pass"), (55.32, "click"), (55.44, "click"),
    (55.57, "pass"), (55.75, "pass"), (55.87, "pass"), (56.01, "click"), (56.16, "click"), (56.26, "pass"), (60.04, "click"), (60.45, "pass"),
    (60.82, "click"), (61.6, "pass"), (62.15, "pass"), (62.48, "click"), (62.82, "click"), (68.78, "crack"), (68.78, "thump"), (71.4, "pass"),
    (72.1, "pass"), (73.42, "crack"), (73.42, "thump"), (74.44, "click"), (74.83, "pass"), (75.2, "click"), (75.56, "pass"), (75.96, "click"),
    (76.3, "click"), (76.82, "crack"), (76.82, "thump"), (77.68, "thump"), (78.06, "thump"), (78.45, "pass"), (78.82, "thump"), (79.2, "thump"),
    (79.56, "thump"), (79.74, "thump"), (80.1, "thump"), (80.48, "thump"), (80.94, "thump"), (81.45, "click"), (82.05, "step"), (82.19, "step"),
    (82.33, "step"), (82.47, "step"), (82.92, "crack"), (82.92, "thump"), (85.88, "thump"), (96.8, "step"), (97.07, "step"), (97.34, "step"),
    (97.61, "step"), (97.88, "step"), (98.15, "step"), (105.5, "pass"), (107.1, "thump"), (116.5, "chime"), (116.5, "thump"),
]


scene = Scene(length=119.8, fps=30, music=0.0, audio_start=0, shots=SHOTS, world=dunia, animate=animate, cast=tuple(K_.SPEC[k] for k in ("ren", "kaito", "biksu")), shader=(Path(__file__).resolve().parent / "salju.glsl").read_text(encoding="utf-8"), cues=CUES)
