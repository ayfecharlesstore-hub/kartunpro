"""The Town That Hired Goats as Firefighters. Waktu di berkas ini selalu waktu narasi (T). Mesin repo tidak diubah.

Peta (kamera hampir selalu melihat ke -z): plaza kota kambing z 12..70, pos pemadam z 8, bukit jelek z 2..-48 (puncak -20),
jalan z -53, kota sebelah z -56..-94, pos pemadamnya z -97, jalan z -105, bukit emas z -108..-200. Api berjalan ke +z."""

import sys
from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "umum"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import desa  # noqa: E402

desa.TEKS = "FIRE DEPT CONTRACT FIRE DANGER"
from desa import papan_teks  # noqa: E402
from engine.camera import Shot  # noqa: E402
from engine.core import Mesh, V, ease, triangles, eye3, lerp, roll, rot, tilt, unit, up  # noqa: E402
from engine.environments import terrain  # noqa: E402
from engine.scene import Scene  # noqa: E402
import tokoh as K_  # noqa: E402
from benda import *  # noqa: E402,F403
from tokoh import bicara, melangkah, tokoh  # noqa: E402

MODEL = V(500.0, 0.0, 0.0)
KEBUN = V(24.0, 0.0, 30.0)
MEJA = V(-12.5, 0.0, 4.2)


def S(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def tanah(x, z):
    x, z = np.asarray(x, float), np.asarray(z, float)
    ax = np.abs(x)
    ada = 1 - S(250, 320, x)
    riak = np.sin(0.23 * x + 1) * np.sin(0.19 * z) + 0.5 * np.sin(0.61 * x) * np.cos(0.53 * z)
    jelek = 14 * S(-50, -27, z) * (1 - S(-17, 3, z))
    emas = 27 * S(108, 176, -z) * (0.66 + 0.34 * S(0, 42, ax))
    sisi = (15 * S(34, 84, ax) * S(-2, 8, z) + 13 * S(24, 74, ax) * S(48, 58, -z) * (1 - S(108, 150, -z))) * (1 + 0.10 * riak)
    b = jelek * (1 + 0.05 * riak) + emas * (1 + 0.06 * riak) + sisi + (34 * S(195, 310, -z) + 22 * S(100, 220, ax)) * (1 + 0.08 * riak)
    return b * ada


def titik(x, z, dy=0.0):
    return V(x, float(tanah(x, z)) + dy, z)


def bidik(nama, kunci, cahaya="noon", pusat=(0, 0, 0), lebar=20, sd=0.20, fast=()):
    """Kunci kamera; gerak diteruskan sedikit sebelum dan sesudah potongan supaya tidak tersentak di sambungan."""
    k = [np.r_[t, e, q, f] for t, e, q, f in kunci]
    for i, j, d in ((0, 1, -0.9), (-1, -2, 0.9)):
        laju = (k[j] - k[i]) / (k[j][0] - k[i][0])
        k.insert(0 if i == 0 else len(k), k[i] + laju * d)
    return Shot(nama, max(0, kunci[0][0]), [(float(x[0]), tuple(x[1:4]), tuple(x[4:7]), float(x[7])) for x in k], light=cahaya, shadow=(tuple(map(float, pusat)), lebar), sd=sd, fast=fast)


# ------------------------------------------------------------ dunia
@lru_cache(None)
def tabur_rumput():
    r = np.random.default_rng(11)
    P, H = [], []
    def isi(n, x0, x1, z0, z1, h0, h1, tolak=None):
        x, z = r.uniform(x0, x1, n), r.uniform(z0, z1, n)
        if tolak is not None:
            i = ~tolak(x, z)
            x, z = x[i], z[i]
        P.append(np.stack((x, tanah(x, z) - 0.05, z), 1))
        H.append(r.uniform(h0, h1, len(x)))
    isi(700, -40, 40, -56, -39.5, 0.75, 1.4, lambda x, z: np.abs(z + 53.5) < 3.0)
    isi(3000, -44, 44, -178, -110, 0.9, 1.7)
    isi(900, -9, 9, -168, -140, 1.0, 1.7)
    isi(1300, -8, 8, -150, -109, 1.0, 1.7)
    isi(900, -30, 30, -103, -56, 0.6, 1.2, lambda x, z: (np.abs(x) < 7.5) | ((np.abs(x) > 8.5) & (np.abs(x) < 19)))
    for z0, z1, n in ((-13, -1.9, 420), (1.8, 4.2, 120)):
        x, z = r.uniform(480, 545, n), r.uniform(z0, z1, n)
        P.append(np.stack((x, 0 * x - 0.05, z), 1))
        H.append(r.uniform(0.4, 0.9, n) * (0.7 if z0 > 0 else 1.2))
    return np.concatenate(P), np.concatenate(H)


def dunia(m):
    a = np.unique(np.concatenate((np.linspace(-240, 240, 61), np.linspace(-60, 60, 81))))
    z = np.unique(np.concatenate((np.linspace(-330, 200, 60), np.linspace(-190, 60, 150))))
    terrain(m, a, z, tanah)
    terrain(m, np.linspace(400, 640, 31), np.linspace(-150, 90, 31), lambda x, z: 0 * x + 9 * S(16, 60, -z) * (1 + 0.3 * np.sin(0.07 * x)))
    P, H = tabur_rumput()
    rumput(m, P, H, 5, 6, 0.060)
    r = np.random.default_rng(3)
    for j in range(80):
        x, zz = r.uniform(-42, 42), r.uniform(-172, -110)
        semak(m, titik(x, zz, -0.05), r.uniform(0.5, 1.0), j)
    # kota kambing
    stasiun(m, V(0, 0, 8.0))
    for j, (x, zz, yaw, w, h, c, atap, d, p) in enumerate(((-19, 20, pi / 2, 7.5, 4.2, LANGIT, SIRAP, "teras", MERAH), (-19, 31, pi / 2, 7.0, 6.4, GADING, BATA, "tenda", 3), (-19, 42, pi / 2, 8.0, 4.4, MINT, SIRAP, "teras", KUNING),
                                                          (19, 17.5, -pi / 2, 7.0, 6.2, MERAHMUDA, SIRAP, "tenda", 5), (24.5, 23.5, 0, 8.0, 4.6, KERTAS, SIRAP, "teras", 5), (19, 44, -pi / 2, 7.5, 4.4, SAGE, BATA, "teras", MERAH))):
        rumah(m, V(x, float(tanah(x, zz)), zz), yaw, w, 6.0, h, c, atap, d, p)
    menara_air(m, V(21.5, float(tanah(21.5, 7.0)), 7.0))
    for j, (x, zz, h) in enumerate(((-29, 14, 7), (-30, 27, 6), (-29, 38, 7.5), (30.5, 14, 6.5), (32, 34, 7), (30, 50, 6), (-27, 52, 7))):
        pohon(m, titik(x, zz), h, j)
    # kota sebelah
    stasiun(m, V(0, 0, -97.0))
    for j, (x, zz, yaw, w, h, c, atap, d, p) in enumerate(((-13, -86, pi / 2, 7.5, 6.6, KERTAS, SIRAP, "tenda", KUNING), (-13, -75, pi / 2, 7.0, 4.6, GADING, SIRAP, "teras", NAVY), (-13, -64, pi / 2, 7.5, 6.4, LANGIT, BATA, "tenda", MERAH),
                                                          (13, -86, -pi / 2, 7.5, 6.6, GADING, BATA, "tenda", MERAH), (13, -75, -pi / 2, 7.0, 4.6, KERTAS, SIRAP, "teras", 5), (13, -64, -pi / 2, 7.5, 6.4, LAVENDER_, SIRAP, "tenda", KUNING))):
        rumah(m, V(x, float(tanah(x, zz)), zz), yaw, w, 6.0, h, c, atap, d, p)
    # halaman tetangga
    for a_, b_ in (((19.2, 0, 32.2), (30.0, 0, 32.2)),):
        pagar(m, V(*a_), V(*b_))
    # papan bahaya api
    o = titik(5.2, -9.2)
    for x in (-1.45, 1.45):
        kotak(m, o + V(x, 1.4, -0.12), (0.24, 4.6, 0.24), 44, 0.4)
    kotak(m, o + V(0, 2.65, 0), (3.7, 2.7, 0.16), 44, 0.75, garis=0.05)
    papan_teks(m, o + V(0, 1.82, 0.10), 0.36, "FIRE DANGER", tebal=0.05)
    t = np.linspace(0, 1, 41)[None]
    q = np.stack((-1.36 * np.cos(pi * t) * np.ones((2, 1)) * np.array([[0.40], [1.0]]), 1.36 * np.sin(pi * t) * np.array([[0.40], [1.0]]), 0 * t * np.ones((2, 1))), 2) + o + V(0, 2.42, 0.13)
    m.add(q, GAUGE, 0, np.broadcast_to(V(0, 0, 1), q.shape), np.stack((np.broadcast_to(t, (2, 41)), np.array([[0.4], [1.0]]) * np.ones((1, 41)), 0 * t * np.ones((2, 1))), 2))
    # latar domino
    for j, (x, zz, h) in enumerate(((-14, -15, 7), (-7, -19, 6), (3, -17, 7.5), (12, -20, 6.5), (21, -16, 7), (30, -19, 6), (-22, -18, 7))):
        pohon(m, MODEL + V(x, float(tanah(500 + x, zz)) + 9 * float(S(16, 60, -zz)), zz), h, j + 20)


LAVENDER_ = 30


@lru_cache(None)
def bukit_kering():
    """Rumput dan semak di bukit jelek, digambar tiap bingkai supaya bayangannya ikut hilang saat dimakan."""
    r = np.random.default_rng(12)
    x, z = r.uniform(-34, 34, 2600), r.uniform(-39, 1.5, 2600)
    i = ~((np.abs(x - 5.2) < 2.6) & (z > -12.5))
    x, z = x[i], z[i]
    a = Mesh()
    rumput(a, np.stack((x, tanah(x, z) - 0.05, z), 1), r.uniform(0.75, 1.45, len(x)), 5, 6, 0.060)
    v, _ = a.pack()
    B = []
    for j in range(75):
        x, z = r.uniform(-32, 32), r.uniform(-38, -1)
        if abs(x - 5.2) < 3 and z > -12.5:
            continue
        b = Mesh()
        semak(b, titik(x, z, -0.05), r.uniform(0.5, 1.0), j)
        B.append((z, *b.pack()))
    return v.reshape(-1, 8, 11), B


def gambar_bukit(m, b=0.0):
    batas = lerp(6.0, -54.0, b)
    if batas < -39:
        return
    v, B = bukit_kering()
    a = v[v[:, 0, 8] < batas]
    N = len(a)
    m.v.append(a.reshape(-1, 11))
    m.i.append((np.arange(N, dtype="i4")[:, None] * 8 + triangles(4, 2) + m.count).ravel())
    m.count += N * 8
    for z, q, i in B:
        if z < batas:
            m.v.append(q)
            m.i.append(i + m.count)
            m.count += len(q)


def suasana(m, T, bukit=0.0, api=-999.0, semi=False, cahaya=0.0, pusat=(0, 0, 0)):
    """bukit 0..1 = bagian bukit jelek yang sudah gundul; api = letak garis api di z."""
    b = 200 if semi else round(100 * bukit)
    m.uniforms["glint"] = 1000.0 * b + max(-450.0, min(450.0, api))
    m.uniforms["flash"], m.uniforms["burst"] = cahaya, tuple(map(float, pusat))
    m.uniforms["tm"] = T
    if b < 100 and not semi and pusat is not None and m.eye[0] < 300 and m.eye[2] > -60:
        gambar_bukit(m, b / 100)


def kerumunan(n, benih, x0, x1, z0, z1, jarak, tolak=None):
    r = np.random.default_rng(benih)
    P = []
    for x, z in zip(r.uniform(x0, x1, n * 12), r.uniform(z0, z1, n * 12)):
        if tolak is not None and tolak(x, z):
            continue
        if all((x - a) ** 2 + (z - b) ** 2 > jarak**2 for a, b in P):
            P.append((x, z))
            if len(P) >= n:
                break
    P = np.array(P)
    return np.stack((P[:, 0], tanah(P[:, 0], P[:, 1]), P[:, 1]), 1), r.uniform(-1, 1, len(P))


@lru_cache(None)
def kawan(nama):
    if nama == "hook":
        return kerumunan(400, 1, -12.5, 12.5, 15.5, 60, 0.98, lambda x, z: abs(x + 0.1) < 3.6 and z < 26.5)
    if nama == "lereng":
        return kerumunan(100, 2, -24, 20, -3, 0, 0.9)
    if nama == "puncak":
        return kerumunan(26, 5, -16, 16, -34.5, -28.5, 1.5, lambda x, z: abs(x) < 3.6 or 6.6 < x < 14)
    if nama == "medali":
        return kerumunan(120, 7, -12, 12, 17, 34, 1.2, lambda x, z: z > 25 or abs(x) < 3.2 and z > 21)


# ------------------------------------------------------------ adegan
def hook(m, T):
    suasana(m, T, 0)
    p, r = kawan("hook")
    kawanan(m, p, 0.5 * r + 0.25 * np.sin(0.7 * T + 9 * r), T, 1, 0.10, helm=0.22)
    hormat = ease(0.25, 0.5, T) * (1 - ease(2.0, 2.4, T))
    bangga = ease(2.3, 2.6, T)
    tokoh(m, T, "chief", V(-1.55, 0, 16.4), 0.25, [(-0.62 - 0.1 * bangga, 1.35 + 0.05 * bangga, 0.12), tuple(lerp(V(0.55, 1.45, 0.35), V(0.42, 2.28, 0.42), hormat))], turn=0.12 * sin(1.2 * T), nod=-0.05,
          rasa=dict(senyum=0.9, alis=0.5, mata=1.05, marah=0.2 * hormat, lirik=(0.2, -0.1)))
    for j, (x, z, yaw, b, l) in enumerate(((0.35, 16.9, -0.10, KERTAS, None), (1.75, 16.5, -0.25, BULU_COKELAT, None), (3.0, 16.1, -0.4, KERTAS, BULU_COKELAT))):
        kambing(m, V(x, 0, z), yaw, 1.08, b, noleh=0.25 * sin(1.3 * T + 2 * j), kunyah=9 * T + j if j != 1 else None, helm=True, mata=0.72 if j == 0 else 0.9, telinga=0.5 * abs(sin(3 * T + j)), belang=l)


def kering(m, T):
    suasana(m, T, 0)
    p, r = kawan("hook")
    i = p[:, 2] < 40
    kawanan(m, p[i][:90], 0.5 * r[i][:90], T, 1, 0.2)
    o = titik(5.2, -9.2) + V(0, 2.42, 0.22)
    g = lerp(0.62, 0.93, ease(7.22, 7.75, T)) + 0.02 * sin(31 * T) * ease(7.6, 7.8, T)
    a = pi * (1 - g)
    ujung = o + 1.22 * V(cos(a), sin(a), 0)
    m.rod(o, ujung, 0.055, HITAM, 0, 9)
    m.ball(o, V(0.15, 0.15, 0.07), HITAM, n=13, m=8)
    for j in range(16):                                                        # daun kering terbang
        u = (0.21 * T + 0.137 * j) % 1
        c = V(-9 + 20 * u + 2 * sin(j), 0, -13 + 1.1 * j - 3 * u)
        c[1] = float(tanah(c[0], c[2])) + 1.1 + 1.4 * abs(sin(5 * u + j)) + 0.2 * (j % 4)
        bola(m, c, V(0.13, 0.02, 0.08), CAT, rot(5 * T + j) @ tilt(4 * T + j), 0.012, JINGGA_ if j % 2 else 9, 9, 5)


JINGGA_ = 6


def kontrak(m, T):
    suasana(m, T, 0)
    o = MEJA
    kotak(m, o + V(0, 1.02, 0), (2.1, 0.14, 1.1), 44, 0.7)
    for x in (-0.9, 0.9):
        for z in (-0.4, 0.4):
            kotak(m, o + V(x, 0.5, z), (0.14, 1.0, 0.14), 44, 0.5)
    sodor = ease(10.35, 10.8, T)
    gigit = ease(12.72, 12.92, T)
    kaget = ease(12.98, 13.12, T)
    kertas0 = o + V(-0.42, 1.98, 0.36)
    tangan = lerp(o + V(-1.05, 1.42, 0.50), kertas0 + V(-0.36, -0.10, 0.06), sodor)
    c = o + V(-1.72, 0, 0.05)
    A = rot(1.15)
    tokoh(m, T, "chief", c, 1.15, [tuple((o + V(-1.15, 1.25, -0.35) - c) @ A), tuple((tangan + V(0, 0.10 * sin(8 * T) * kaget, 0) - c) @ A)], turn=0.10 - 0.45 * kaget, nod=0.06, lean=0.10 * sodor * (1 - kaget), id="chief",
          rasa=dict(senyum=0.8, buka=0.25 * abs(sin(9 * T)) * (T < 11.6), alis=0.4, lirik=(0.6, -0.2)) if kaget < 0.5 else dict(mata=1.4, alis=1.0, senyum=-0.4, buka=0.12, lirik=(-0.1, 0)))
    ck = o + V(1.62, 0, 0.1)
    dekat = ease(12.40, 12.72, T)
    ck = ck - V(0.42 * dekat, 0, 0)
    ku = 15 * T if T > 12.95 else (7 * T if T < 11.9 else None)
    h, H = kambing(m, ck, -1.25, 1.12, KERTAS, belang=BULU_COKELAT, noleh=lerp(0.35, 0.10, dekat) + 0.45 * kaget, dongak=0.12, kunyah=ku, mangap=0.9 * dekat * (1 - gigit), mata=0.70, lirik=(0.3 * (1 - kaget), 0), telinga=0.4)
    if gigit < 1:
        p = lerp(o + V(-0.75, 1.16, 0.1), kertas0, sodor)
        Q = rot(0.25) @ tilt(lerp(-1.4, -0.10, sodor)) @ roll(0.06 * sin(3 * T))
        papan_kontrak(m, p, Q)
    else:
        mulut = h + 1.12 * (H @ V(0.05, -0.17, 0.42))
        q = ease(13.0, 13.9, T)
        for d in (-1, 1):
            kotak(m, mulut + 1.12 * (H @ V(0.17 * d * (1 - 0.5 * q), -0.10 + 0.03 * sin(15 * T), 0.02)), (0.24 * (1 - 0.4 * q), 0.34 * (1 - 0.45 * q), 0.02), CAT, KERTAS, H @ roll(0.35 * d + 0.12 * sin(15 * T)), 0.016)
        for j in range(9):                                                     # serpihan kertas
            t = T - 12.92 - 0.05 * j
            if 0 < t < 1.1:
                kotak(m, mulut + V(-0.5 + 0.12 * j + 0.4 * sin(j) * t, 0.5 * t - 1.9 * t * t, 0.15 + 0.3 * t * cos(2 * j)), (0.07, 0.09, 0.012), CAT, KERTAS, rot(6 * t + j) @ tilt(5 * t), 0.010)
    m.rod(o + V(0.35, 1.12, 0.30), o + V(0.62, 1.30, 0.42), 0.028, CAT, NAVY, 7)
    kambing(m, o + V(3.6, 0, -1.5), -0.7, 1.0, BULU_TUA, turun=0.0, kunyah=8 * T, mata=0.8, noleh=0.2 * sin(T))


def papan_kontrak(m, c, Q):
    kotak(m, c, (0.86, 1.16, 0.02), CAT, KERTAS, Q, 0.018)
    zc, hz, hy = desa.letak("CONTRACT")
    q = np.array([[[sx * 0.36, 0.40 + sy * 0.075, 0.034] for sx in (-1, 1)] for sy in (-1, 1)])
    m.box(c + Q @ V(0, 0.40, 0.006), (0.78, 0.19, 0.02), 35, 0, Q)
    uv = np.array([[[0, sy * hy + 0.033, zc + sx * hz] for sx in (-1, 1)] for sy in (-1, 1)])
    m.add(q @ Q.T + c, 37, uv=uv, n=np.broadcast_to(Q @ V(0, 0, 1), q.shape))
    for j in range(5):
        m.box(c + Q @ V(-0.04 * (j % 2), 0.17 - 0.12 * j, 0.008), (0.66 - 0.10 * (j % 2), 0.028, 0.012), CAT, PERAK, Q)
    m.ball(c + Q @ V(0.24, -0.44, 0.012), V(0.085, 0.085, 0.02), CAT, MERAH, Q, 13, 7)


def kebun(m, T):
    suasana(m, T, 0)
    o = KEBUN
    for j, (x, z, r) in enumerate(((-3.1, -0.2, 0.85), (-0.2, -0.7, 0.8), (1.9, -0.1, 0.95), (4.4, -0.5, 0.95))):
        mawar(m, o + V(x, 0, z), r, (0.15, 0.55, lerp(0.25, 0.9, ease(14, 18, T)), 0.1)[j], j)
    marah = ease(14.1, 14.5, T)
    b = bicara(T) if T > 15.6 else 0.0
    tunjuk = ease(15.9, 16.3, T)
    c = o + V(-1.35, 0, 0.55)
    tokoh(m, T, "tetangga", c, 0.18, [(-0.55, 1.30 + 0.05 * b, 0.36), tuple(lerp(V(0.48, 1.38, 0.38), V(0.98, 1.70 + 0.06 * sin(13 * T), 0.45), tunjuk))], turn=lerp(-0.1, -0.45, ease(15.5, 15.8, T)) + 0.55 * ease(16.3, 16.6, T), nod=0.05 * sin(9 * T) * b, id="tetangga",
          rasa=dict(marah=0.9 * marah, senyum=-0.7, buka=b, alis=0.15, mata=0.95, lirik=(-0.5 if T < 16.3 else 0.6, -0.1)))
    tokoh(m, T, "chief", o + V(-3.55, 0, 0.75), 0.75, [(-0.45, 1.35, 0.35), (0.50, 1.55 + 0.05 * sin(5 * T), 0.42)], turn=0.1, nod=0.12, id="chief2", rasa=dict(sedih=0.7, senyum=-0.25, mata=1.05, lirik=(0.6, 0), alis=0.3))
    h, H = kambing(m, o + V(3.25, 0, 0.55), -1.15, 1.10, KERTAS, belang=BULU_COKELAT, kunyah=13 * T, noleh=0.45 + 0.15 * sin(2 * T), dongak=-0.15, mata=0.72, telinga=0.4)
    bunga(m, h + 1.1 * (H @ V(0.02, -0.17, 0.50 + 0.02 * sin(13 * T))), 0.12, MERAH)
    m.rod(h + 1.1 * (H @ V(0.02, -0.17, 0.44)), h + 1.1 * (H @ V(-0.22, -0.30, 0.52)), 0.018, CAT, EK, 6)
    kambing(m, o + V(5.3, 0, 0.8), -0.75, 1.0, BULU_TUA, turun=0.35, kunyah=11 * T, mata=0.85, helm=True)
    g = ease(17.0, 17.35, T)                                                   # kambing kecil muncul dari balik semak
    kambing(m, o + V(0.45, 0.62 * g - 0.62, -1.75), -0.35, 0.95, GADING, belang=BULU_TUA, kunyah=12 * T, noleh=-0.3, mata=0.9, dongak=0.1)


def truk_x(z):
    return 10.5 * float(S(-56, -40, z))


def truk_di(m, z, T, lampu=False, isi=None, x=None):
    X = truk_x(z) if x is None else x
    a, b = titik(X, z - 2.4), titik(X if x is not None else truk_x(z + 0.5), z + 2.4)
    d = unit(b - a)
    R = rot(np.arctan2(d[0], d[2])) @ tilt(-np.arcsin(d[1]))
    truk(m, titik(X, z) * V(1, 0, 1) + up * (a[1] + b[1]) / 2, R, z / 0.66, T, lampu, isi)
    return titik(X, z) * V(1, 0, 1) + up * (a[1] + b[1]) / 2, R


def bendera(m, z, T):
    for s, k in ((-1, 0), (1, 1)):
        for j in range(11):
            u = j / 10
            c = V(lerp(-6.6, 6.6, u), 6.9 - 1.5 * 4 * u * (1 - u) + 0.06 * sin(3 * T + j), z + 1.2 * k)
            q = np.array([[[-0.30, 0.0, 0], [0.30, 0.0, 0]], [[0.0, -0.72, 0.08 * sin(4 * T + j)]] * 2])
            m.add(q[::-1] + c, CAT, (MERAH, KUNING, KERTAS, 1)[(j + k) % 4], np.broadcast_to(V(0, 0, 1), q.shape))
            m.add(q + c - V(0, 0, 0.02), CAT, MERAH, np.broadcast_to(V(0, 0, -1), q.shape))
        break


def truk_baru(m, T):
    """Truk mengilap keluar, lalu kamera naik ke bukit emas."""
    suasana(m, T, 0)
    z = lerp(-88.0, -79.5, ease(18.9, 22.6, T))
    o, R = truk_di(m, z, T, T > 21, x=0.0)
    bendera(m, -91.5, T)
    senang = ease(21.0, 21.4, T)
    tokoh(m, T, "walikota", V(-2.55, 0, -75.4), 0.35, [(-0.62, 1.40, 0.30), tuple(lerp(V(0.6, 1.5, 0.4), V(0.75, 2.45 + 0.05 * sin(7 * T), 0.1), senang))], turn=0.15 * sin(1.5 * T), nod=-0.08, id="wk", rasa=dict(senyum=1.0, buka=0.35, alis=0.5))
    for j, (n, x, zz, yaw) in enumerate((("warga2", 2.75, -76.6, -0.3), ("foto", 3.95, -77.0, -0.5), ("warga1", -3.9, -76.3, 0.5))):
        lo = abs(sin(8 * T + 2 * j)) * senang
        tokoh(m, T, n, V(x, 0, zz), yaw, [(-0.55, 1.6 + 0.9 * senang + 0.1 * lo, 0.25), (0.55, 1.6 + 0.9 * senang - 0.1 * lo, 0.25)], bob=0.10 * lo, id=f"sorak{j}", rasa=dict(tawa=0.8) if senang > 0.4 else dict(senyum=0.7, alis=0.6, mata=1.15))
    r = np.random.default_rng(8).random((5, 90))                                # konfeti
    for j in range(90):
        t = T - 20.9 - 0.9 * r[4, j]
        if 0 < t < 5:
            c = V(-7 + 14 * r[0, j] + 0.5 * sin(3 * t + j), 9.5 - 2.1 * t, -83 + 10 * r[1, j])
            if c[1] > 0:
                m.box(c, (0.17, 0.10, 0.015), CAT, (MERAH, KUNING, 1, MINT, KERTAS)[j % 5], rot(5 * t + j) @ tilt(6 * t + 2 * j))
    for t0, p in ((21.4, (1.30, 3.35, 3.4)), (22.05, (-1.3, 2.2, 3.9)), (22.7, (0.9, 0.95, 4.35))):
        kilau(m, o + R @ V(*p), 0.75 * max(0.0, sin(pi * (T - t0) / 0.55)) if 0 < T - t0 < 0.55 else 0, m.eye, 0.5 * T)


FOTO = titik(1.0, -139.0)


def foto_(m, T):
    suasana(m, T, 0)
    o = FOTO
    r = np.random.default_rng(21)
    x, z = r.uniform(-7, 8, 260), r.uniform(-9, 5.5, 260)
    i = ((x < -1.4) | (x > 3.4) | (z < -0.6)) & (z < 2.2)
    p = np.stack((o[0] + x[i], tanah(o[0] + x[i], o[2] + z[i]), o[2] + z[i]), 1)
    p = p[p[:, 2] < o[2] + 3.0]
    rumput(m, p, r.uniform(1.0, 1.7, len(p)), 9, 7, 0.06, 0.12 + 0.08 * np.sin(2.4 * T + 0.5 * p[:, 0]))
    j = ease(27.0, 27.12, T)
    tokoh(m, T, "walikota", o + V(-0.35, 0, 0.3), 0.15, [(-1.05, 2.05 + 0.1 * j, 0.1), (1.05, 2.30, 0.1)], turn=0.1, nod=-0.10, bank=0.10, id="pose", rasa=dict(senyum=1.0, buka=0.5, alis=0.7))
    c = titik(o[0] + 2.35, o[2] + 1.0)
    k, H = tokoh(m, T, "foto", c, -1.30, [(-0.26, 1.92, 0.62), (0.26, 1.92, 0.62)], nod=0.05, lean=0.10, id="ft", rasa=dict(senyum=0.6, mata=0.9))
    A = rot(-1.30)
    q = c + A @ V(0, 1.98, 0.66)
    kotak(m, q, (0.52, 0.34, 0.24), CAT, ARANG, A, 0.022)
    putar(m, q, [0.01, 0.13, 0.13, 0.01], [0.1, 0.1, 0.30, 0.30], KROM, 0, A @ tilt(pi / 2), garis=0.016, n=15)
    if 27.08 < T < 27.45:
        kilau(m, q + A @ V(0.12, 0.24, 0.2), 0.7 * sin(pi * (T - 27.08) / 0.37), m.eye, 0.3)


def gosok(m, T):
    suasana(m, T, 0)
    o, R = truk_di(m, -84.0, T, x=0.0)
    for j, (n, z, f) in enumerate((("warga2", -83.0, 0.0), ("warga1", -86.6, 1.7))):
        c = V(-2.75, 0, z)
        y = 2.05 + 0.28 * sin(15 * T + f)
        zz = 0.30 * cos(15 * T + f)
        A = rot(0.75)
        g = V(-1.62, y, z + 0.95 + zz)
        tokoh(m, T, n, c, 0.75, [(-0.55, 1.35, 0.3), tuple((g - c) @ A)][::1], turn=-0.75 + 0.1 * sin(2 * T + j), bob=0.03 * sin(15 * T + f), id=f"gosok{j}", rasa=dict(senyum=0.8, tawa=0.0, mata=0.95, alis=0.2, lirik=(0.5, 0.2)))
        bola(m, g + V(-0.02, 0, 0), V(0.05, 0.17, 0.20), CAT, garis=0.02, v=KUNING if j else MINT, n=11, b=8)
    for t0, p in ((28.45, (-1.55, 2.9, 1.2)), (29.0, (-1.5, 3.3, -3.0)), (29.5, (-1.5, 1.3, 3.4))):
        kilau(m, o + R @ V(*p), 0.85 * sin(pi * (T - t0) / 0.6) if 0 < T - t0 < 0.6 else 0, m.eye, 0.6 * T)


WAJAH = titik(-9.0, -7.5)


def kunyah_(m, T):
    suasana(m, T, 0)
    o = WAJAH
    h, H = kambing(m, o, 0.12, 1.25, KERTAS, belang=BULU_COKELAT, kunyah=8.2 * T, mata=0.62, dongak=0.06, telinga=0.9 * ease(31.0, 31.1, T) * (1 - ease(31.25, 31.45, T)), lirik=(0.0, 0.0), helm=True)
    q = h + 1.25 * (H @ V(0.05 * sin(8.2 * T), -0.17, 0.40))
    for j in range(5):
        a = -0.9 + 0.45 * j + 0.10 * sin(8.2 * T + j)
        e = q + V(0.62 * sin(a), -0.10 + 0.12 * cos(8.2 * T), 0.22 + 0.10 * cos(a))
        m.rod(q, e, 0.016, CAT, KUNING if j % 2 else KHEKI, 6)
        bola(m, e, V(0.035, 0.065, 0.035), CAT, roll(-a), 0.008, KUNING, 8, 6)
    kambing(m, titik(-6.7, -10.0), -0.5, 1.05, BULU_TUA, turun=0.0, kunyah=7 * T, mata=0.75, noleh=0.2)
    kambing(m, titik(-11.6, -10.5), 0.5, 1.05, GADING, belang=BULU_TUA, turun=0.0, kunyah=7.4 * T + 1, mata=0.75, noleh=-0.2)


def gundul(T):
    return float(np.interp(T, [31.8, 33.2, 35.2, 36.3], [0.07, 0.24, 0.47, 1.0]))


def lereng(m, T):
    b = gundul(T)
    suasana(m, T, b)
    p, r = kawan("lereng")
    zc = lerp(6.0, -54.0, b)
    z = zc + 1.0 + 2.2 * np.abs(r) + 0.6 * np.sin(3 * T + 9 * r)
    q = np.stack((p[:, 0], tanah(p[:, 0], z), z), 1)
    ok = z > -24
    kawanan(m, q[ok], pi + 0.5 * r[ok], T, 4, 0.75)
    r2 = np.random.default_rng(5).random((3, 70))                              # sisanya merumput di bagian yang sudah gundul
    zz = zc + 3 + 24 * r2[1]
    i = (zz < 1.0) & (zz > -23)
    x = -22 + 44 * r2[0]
    i &= np.abs(x - 5.2) > 2.6
    kawanan(m, np.stack((x, tanah(x, zz), zz), 1)[i], (6 * r2[2])[i], T, 6, 0.0)
    for j, (x, dz, bl, bg) in enumerate(((-14.6, 0.5, KERTAS, BULU_COKELAT), (-12.4, 1.1, BULU_COKELAT, None), (-10.2, 0.3, KERTAS, None))):
        zk = zc + dz + 0.6
        if zk > -20:
            g = titik(x, zk)
            m_ = np.arctan2(float(tanah(x, zk - 0.5) - tanah(x, zk + 0.5)), 1.0)
            kambing(m, g, pi - 0.5 + 0.5 * j, 1.05, bl, fase=5.0 * T + j, langkah=0.8, kunyah=11 * T + j, naik=0.75 * m_, belang=bg, noleh=0.9 - 0.5 * j + 0.2 * sin(3 * T + j), mata=0.85)
    # mesin rumput gagal menanjak dan merosot
    t = T - 32.55
    zm = -4.0 - 1.4 * ease(31.8, 32.6, T) + (5.2 * t * t if t > 0 else 0)
    if zm < 7:
        o = titik(-16.6, zm)
        s = np.arctan2(float(tanah(-16.6, zm - 0.5) - tanah(-16.6, zm + 0.5)), 1.0)
        R = rot(pi + (0.6 * sin(5 * max(0, t)))) @ tilt(-s)
        kotak(m, o + R @ V(0, 0.42, 0), (1.25, 0.34, 1.45), CAT, HIJAU, R)
        kotak(m, o + R @ V(0, 0.75, 0.15), (0.6, 0.35, 0.6), CAT, ARANG, R)
        for x in (-1, 1):
            for zq in (-0.55, 0.55):
                putar(m, o + R @ V(0.70 * x, 0.26, zq), [0.01, 0.25, 0.25, 0.01], [-0.09, -0.09, 0.09, 0.09], CAT, ARANG, R @ roll(pi / 2), garis=0.02, n=15)
            m.rod(o + R @ V(0.45 * x, 0.5, -0.7), o + R @ V(0.45 * x, 1.45, -1.9), 0.04, CAT, PERAK, 7)
        m.rod(o + R @ V(-0.45, 1.45, -1.9), o + R @ V(0.45, 1.45, -1.9), 0.05, CAT, ARANG, 7)
        f = o + R @ V(0, 0, -2.45)
        f[1] = float(tanah(f[0], f[2]))
        panik = ease(32.5, 32.7, T)
        A = rot(pi)
        g = [tuple((o + R @ V(0.42 * d, 1.45, -1.9) - f) @ A) for d in (1, -1)]
        tokoh(m, T, "warga1", f, pi, g, lean=0.25 * (1 - 2.2 * panik), bob=0.05 * abs(sin(16 * T)), id="mower", feet=[(f + A @ V(0.17 * d, 0, 0.1), None) for d in (-1, 1)], rasa=dict(mata=1.3))
    k = 0.95 * sin(pi * (T - 36.35) / 0.6) if 0 < T - 36.35 < 0.6 else 0
    kilau(m, titik(6, -19, 0.6), 3.2 * k, m.eye, 0.3)


def jelek(m, T):
    suasana(m, T, 1.0)
    o = V(-13.6, 0, 4.6)
    for x in (-1.9, 1.9):
        kotak(m, o + V(x, 1.9, -0.12), (0.22, 5.0, 0.22), 44, 0.4)
    kotak(m, o + V(0, 4.02, -0.02), (4.7, 1.15, 0.12), CAT, KERTAS, garis=0.05)
    m.box(o + V(0, 4.02, 0.06), (4.45, 0.92, 0.10), 50, 0)
    a = o + V(-1.75, 0, 1.6)
    tokoh(m, T, "warga2", a, 0.5, [(-0.5, 1.45, 0.3), (0.45, 2.00 + 0.05 * sin(6 * T), 0.55)], turn=0.25 + 0.2 * sin(2 * T), nod=0.05, id="j1", rasa=dict(senyum=-0.8, sedih=0.5, mata=0.7, alis=0.2, lirik=(0.6, 0.3)))
    c = o + V(1.95, 0, 1.5)
    tokoh(m, T, "foto", c, -0.35, [(-0.42, lerp(2.0, 1.45, ease(37.6, 37.9, T)), 0.55), (0.42, lerp(2.0, 1.45, ease(37.6, 37.9, T)), 0.55)], turn=-0.15, id="j2", rasa=dict(senyum=-0.5, sedih=0.4, mata=0.8, buka=0.2, lirik=(-0.4, 0.4)))
    A = rot(-0.35)
    kotak(m, c + A @ V(0, lerp(2.0, 1.45, ease(37.6, 37.9, T)), 0.62), (0.52, 0.34, 0.24), CAT, ARANG, A, 0.022)
    r = np.random.default_rng(31).random((3, 24))
    x, z = -28 + 40 * r[0], -20 + 16 * r[1]
    kawanan(m, np.stack((x, tanah(x, z), z), 1), 6 * r[2], T, 9, 0.2)
    kambing(m, titik(-11.6, -15.5), 0.2, 1.8, KERTAS, belang=BULU_COKELAT, kunyah=8 * T, mata=0.7, dongak=0.1)
    u = (T - 37.2) / 2.2                                                       # gulungan semak kering lewat
    q = V(-20 + 15 * u, 0.62 + 0.55 * abs(sin(7 * u)), 7.8)
    R = roll(-9 * u)
    bola(m, q, 0.52, CAT, R, 0.03, KHEKI, 13, 9)
    for j in range(16):
        d = R @ rot(2.4 * j) @ roll(0.7 * j) @ V(0, 1, 0)
        e = R @ rot(2.4 * j + 1.3) @ roll(0.7 * j + 0.9) @ V(0, 1, 0)
        m.rod(q + 0.56 * d, q + 0.60 * e, 0.022, CAT, COKELAT, 5)


# ------------------------------------------------------------ malam kebakaran: satu gerakan
PERCIK = titik(0.6, -160.0)


def garis(T):
    return float(np.interp(T, [42.2, 43.2, 44.0, 44.65, 45.6, 46.05, 46.6, 47.2, 48.6, 49.5, 50.4, 51.3, 60], [-160.8, -157, -149, -138, -115, -108, -100, -94, -68, -56, -47, -39.6, -39.0]))


def besar(T):
    return float(np.interp(T, [42.0, 42.6, 43.4, 44.4, 46, 49, 50.6, 51.45, 52.3, 53.1, 55.6], [0.05, 0.45, 1.4, 2.5, 2.8, 3.0, 3.3, 3.0, 1.2, 0.60, 0.45]))


def truk_z(T):
    return float(np.interp(T, [46.5, 47.0, 47.6, 48.6, 49.4, 50.2, 51.0, 52.0], [-86, -84.5, -78, -58, -44, -29, -14, -4]))


def rumah_x(x, z):
    """Tapak bangunan kota sebelah: api tidak digambar di sana."""
    return ((np.abs(np.abs(x) - 13) < 4.2) & (z > -90.5) & (z < -59.5)) | ((np.abs(x) < 7) & (z > -102) & (z < -92))


def kebakaran(m, T, F=None, h=None, lebar=52):
    F = garis(T) if F is None else F
    h = besar(T) if h is None else h
    r = np.random.default_rng(17)
    X = min(lebar, 1.0 + 4.5 * max(0.0, F + 161))
    ps, ss = [], []
    for lapis, (dz, k, n) in enumerate(((0.0, 1.0, 110), (-3.0, 0.95, 90), (-7.0, 0.75, 70))):
        x = np.linspace(-lebar, lebar, n) + r.uniform(-0.5, 0.5, n)
        z = F + dz + r.uniform(-1.4, 1.4, n) + 1.6 * np.sin(0.33 * x) - 0.0035 * x * x
        u = r.random(n)
        s = h * k * (0.55 + 0.75 * u**2) * (0.85 + 0.25 * np.sin(0.8 * x + 2.2 * T))
        s = np.where(np.abs(x) > X, 0, s)
        s = np.where(rumah_x(x, z), 0, s)
        if T > 50.9:                                                          # kehabisan makanan: satu per satu padam
            s = s * np.clip(1 - 0.5 * u * ease(51.4, 52.4, T), 0.2, 1) * np.where((u < 0.45) | (T < 52.0), 1.0, 1 - ease(52.0, 52.9, T))
        z = np.minimum(z, -38.8)
        ps.append(np.stack((x, tanah(x, z) - 0.1, z), 1))
        ss.append(s)
    n = 90
    x, z = r.uniform(-34, 34, n), F - 9 - 60 * r.random(n) ** 1.5
    s = np.where((z > PERCIK[2] - 0.6 * (F + 160)) & (np.abs(x) < X), 0.75 * r.uniform(0.4, 1.0, n) * min(1.0, h), 0) * np.where(rumah_x(x, z) | (np.abs(x) < 3.6) & (z > -97), 0, 1)
    ps.append(np.stack((x, tanah(x, z) - 0.1, z), 1))
    ss.append(s)
    nyala(m, np.concatenate(ps), np.concatenate(ss), T, 3, (0.05, 0.0, 0.16))
    n = 150                                                                    # bunga api terbang mendahului garis api
    q = r.random((5, n))
    u = (0.55 * T * (0.6 + 0.8 * q[3]) + q[4]) % 1
    x = (q[0] * 2 - 1) * min(X, 26)
    z = F - 4 + 26 * u * (0.5 + q[1])
    y = tanah(x, z) + 0.8 + h * (0.6 + 2.6 * u * q[2]) + 0.5 * np.sin(9 * u + 6 * q[0])
    e = np.stack((x, y, z), 1)
    bara(m, e, (0.03 + 0.07 * q[3] ** 2) * np.sin(pi * u) ** 0.5 * min(1.0, h) * (np.linalg.norm(e - m.eye, axis=1) > 9))
    n = 46                                                                     # asap
    q = np.random.default_rng(18).random((4, n))
    u = (0.16 * T + q[0]) % 1
    x = (q[1] * 2 - 1) * min(X, 38)
    z = F - 6 - 22 * u
    m.air.emit(np.stack((x, tanah(x, z) + 2.0 * h + 14 * u, z), 1), (3.0 + 7 * u) * min(1.0, 0.35 + 0.3 * h), 0.20 * np.sin(pi * u) * min(1.0, h), 3, q[2])


def bulan(m):
    m.ball(m.eye + 210 * unit(V(-0.05, 0.33, -0.95)), 9.0, 105, n=25, m=15)


def malam(m, T):
    F = garis(T)
    h = besar(T)
    dek = V(0.0, float(tanah(0, F)) + 1.5 * h, F + 1)
    suasana(m, T, 1.0, F if T > 42.1 else -400, cahaya=min(0.65, 0.32 * h) * (0.92 + 0.08 * sin(23 * T)) if T > 42.0 else 0.0, pusat=dek)
    bulan(m)
    if T < 45:                                                                 # rumput dekat yang ditiup angin
        r = np.random.default_rng(23)
        x, z = r.uniform(-8, 8, 420), r.uniform(-170, -150, 420)
        i = np.hypot(x - PERCIK[0], z - PERCIK[2]) > 0.5
        p = np.stack((x, tanah(x, z) - 0.05, z), 1)[i]
        angin = ease(40.4, 41.0, T)
        rumput(m, p, r.uniform(1.0, 1.8, len(p)), 12, 6, 0.06, (0.05 + 0.42 * angin) + (0.05 + 0.10 * angin) * np.sin((2 + 5 * angin) * T + 0.5 * p[:, 0] + 0.3 * p[:, 2]))
    if 41.3 < T < 42.35:                                                       # satu percikan melayang turun
        u = ease(41.3, 42.12, T)
        c = PERCIK + V(-3.4 * (1 - u) + 0.35 * sin(9 * u), 3.6 * (1 - u) ** 1.3 + 0.55, 1.4 * (1 - u))
        bara(m, c[None], np.array([0.085 + 0.02 * sin(40 * T)]))
        for j in range(1, 7):
            v = ease(41.3, 42.12, T - 0.022 * j)
            e = PERCIK + V(-3.4 * (1 - v) + 0.35 * sin(9 * v), 3.6 * (1 - v) ** 1.3 + 0.55, 1.4 * (1 - v))
            bara(m, e[None], np.array([0.06 * (1 - j / 7)]))
    if T > 42.05:
        kebakaran(m, T)
    if T > 45.0:
        z = truk_z(T)
        if z < -5:
            goyang = 0.05 * sin(31 * T) * ease(46.6, 47, T)

            def isi(m, P, R):
                q = P(0.0, 3.12, -2.0)
                yaw = np.arctan2(R[0, 2], R[2, 2])
                tokoh(m, T, "walikota", q, yaw + 0.1, [(-0.75, 2.4 + 0.15 * sin(17 * T), 0.35), (0.75, 2.4 + 0.15 * cos(15 * T), 0.35)], turn=0.25 * sin(5 * T), bob=0.06 * abs(sin(14 * T)) + goyang, id="kabur",
                      feet=[(P(0.20 * d, 3.12, -2.0), None) for d in (-1, 1)], rasa=dict(mata=1.4, buka=0.95, senyum=-0.3, sedih=0.8, alis=1.0))
            truk_di(m, z, T, True, isi)
            if T > 46.8:
                for d in (-1, 1):
                    m.air.emit(np.array([[truk_x(z) + 1.2 * d, float(tanah(truk_x(z), z - 5 - k)) + 0.5, z - 5 - 1.3 * k] for k in range(4)]), 0.7 + 0.25 * np.arange(4), 0.28, 3, 0.2 * np.arange(4) + 0.3 * d)
    if T > 48.0:
        p, r = kawan("puncak")
        kawanan(m, p, pi + 0.35 * r, T, 13, 0.0, 1.15)
        for j, (x, z, bl, bg) in enumerate(((-2.5, -34.6, KERTAS, BULU_COKELAT), (2.7, -34.9, BULU_COKELAT, None))):
            tengok = ease(52.2 + 0.5 * j, 52.6 + 0.5 * j, T)
            kambing(m, titik(x, z), pi - 0.2 + 0.5 * j, 1.25, bl, kunyah=8 * T + j, belang=bg, noleh=(2.2 if j == 0 else -2.2) * tengok, mata=0.7, helm=j == 0, telinga=0.4)


def padam(m, T):
    F = -39.0
    h = 0.34 * (1 - 0.75 * ease(54.3, 55.3, T))
    suasana(m, T, 1.0, F, cahaya=0.17, pusat=(0.0, float(tanah(0, -39)) + 0.8, -39.0))
    bulan(m)
    r = np.random.default_rng(6)
    x = np.linspace(-16, 16, 40) + r.uniform(-0.5, 0.5, 40)
    z = -39.6 + r.uniform(-1.2, 0.5, 40)
    mati = 1 - ease(0, 1, 0) * 0
    s = 0.95 * r.uniform(0.35, 1.0, 40) * np.where(np.abs(x + 0.2) < 3.4, 1 - ease(54.35, 55.1, T), 1.0)
    nyala(m, np.stack((x, tanah(x, z) - 0.05, z), 1), s, T, 5)
    for j, (n, xx, zz, yaw) in enumerate((("kru1", 0.5, -36.1, -2.55), ("kru2", 1.95, -35.2, -2.6))):
        o = titik(xx, zz)
        A = rot(yaw)
        tg = [(-0.20, 1.45, 0.72), (0.22, 1.35, 0.42)]
        tokoh(m, T, n, o, yaw, tg, turn=-0.25, nod=0.18, lean=0.08, bob=0.02 * sin(20 * T), id=f"kru{j}", rasa=dict(marah=0.4, senyum=0.2 if T < 54.8 else 0.9, mata=0.9, lirik=(-0.2, -0.5)))
        if j == 0:
            moncong = o + A @ V(-0.10, 1.42, 1.15)
            belakang = o + A @ V(0.15, 1.38, 0.2)
            m.rod(belakang, moncong, 0.075, 48, 0, 10)
    titik_ = [belakang, titik(1.6, -34.9) + up * 1.30, titik(2.6, -34.0) + up * 0.45, titik(4.0, -32.4) + up * 0.12, titik(5.0, -29.0) + up * 0.12]
    for a, b in zip(titik_, titik_[1:]):
        m.rod(a, b, 0.075, CAT, KERTAS, 8)
        m.ball(b, 0.075, CAT, KERTAS, n=8, m=6)
    if T > 53.95:                                                              # semburan air
        n = 170
        q = np.random.default_rng(12).random((5, n))
        u = (2.3 * T + q[0]) % 1
        sasar = V(lerp(-2.0, 1.2, 0.5 + 0.5 * sin(3.2 * T)), 0, -39.4)
        sasar[1] = float(tanah(sasar[0], sasar[2])) + 0.2
        c = moncong + (sasar - moncong) * u[:, None] + up * (1.5 * u * (1 - u))[:, None] + (q[1:4].T - 0.5) * (0.12 + 0.75 * u)[:, None]
        for a, b in zip(c[:110], 0.045 + 0.05 * q[4]):
            m.ball(a, b, CAT, LANGIT, n=6, m=5)
        m.air.emit(sasar + (q[1:4, :22].T - 0.5) * V(3.2, 0.8, 1.2) + up * (1.8 * u[:22, None]), 0.35 + 0.8 * u[:22], 0.30 * (1 - u[:22]), 2, q[4, :22])


def tunggu(m, T):
    suasana(m, T, 1.0, -39.0, cahaya=0.13, pusat=(1.0, 15.5, -20.0))
    bulan(m)
    r = np.random.default_rng(6)
    x, z = r.uniform(-30, 30, 70), r.uniform(-110, -41, 70)
    ok = ~(rumah_x(x, z) | (np.abs(x) < 3.6))
    nyala(m, np.stack((x, tanah(x, z), z), 1)[ok], r.uniform(0.15, 0.4, 70)[ok], T, 5)
    o = titik(-0.75, -24.0)
    b = ease(55.75, 56.0, T)
    garuk = ease(56.2, 56.5, T)
    tokoh(m, T, "chief", o, 0.12, [(-0.55, 1.35, 0.3), tuple(lerp(V(0.55, 1.45, 0.35), V(0.50, 2.45 + 0.04 * sin(17 * T), 0.10), garuk))], turn=lerp(1.0, 0.0, b), nod=0.03, id="c3", rasa=dict(mata=1.2, alis=0.8, senyum=-0.15, sedih=0.2, marah=0.15, lirik=(lerp(0.6, 0.0, b), 0)))
    kambing(m, titik(1.05, -23.6), -0.15, 1.15, KERTAS, belang=BULU_COKELAT, kunyah=8 * T, noleh=lerp(-0.9, 0.0, ease(56.5, 56.75, T)), mata=0.68, helm=True, telinga=0.4)


# ------------------------------------------------------------ domino
JARAK, NOL = 1.02, 57.95
CELAH = (23, 24, 25, 26)


def domino(m, c, a, v=0, terbakar=0.0, T=0.0, j=0, gigit=0.0):
    """Domino berdiri di c, rebah ke +x sebesar a radian, berporos di sudut kanan bawah. Di atasnya semak kering."""
    R = roll(-a)
    p = c + V(0.17, 0, 0)
    q = lambda x, y, z: p + R @ V(x - 0.17, y, z)
    A = R @ rot(pi / 2)
    if gigit < 0.99:
        kotak(m, q(0, 1.12, 0), (1.15, 2.24, 0.34), DOMINO, 0, A, 0.04)
    s = q(0, 2.22, 0)
    if gigit < 0.6:
        for i, (x, y, z, r) in enumerate(((0, 0.24, 0, 0.36), (0.05, 0.16, 0.34, 0.27), (-0.04, 0.16, -0.34, 0.27))):
            bola(m, s + R @ V(x, y, z), r * V(1, 0.9, 1), CAT, garis=0.03, v=(20 if not terbakar else (20 if terbakar < 0.5 else ARANG)) if i else (KHEKI if terbakar < 0.5 else ARANG), n=11, b=8)
    if terbakar > 0:
        g = np.random.default_rng(j).random((2, 4)) - 0.5
        nyala(m, np.stack([s + R @ V(0, 0.1, 0) + V(0.4 * g[0, i], -0.05, 0.8 * g[1, i]) for i in range(4)]), 0.62 * terbakar * V(1, 0.8, 0.9, 0.7), T, j, (0.12, 0, 0))


def domino_(m, T):
    """Barisan utuh: api merambat dari kiri ke kanan."""
    suasana(m, T, 0)
    m.uniforms["flash"], m.uniforms["burst"] = 0.10, tuple(MODEL + V(-9 + (T - NOL) * 6.3, 2.5, 0.5))
    for j in range(-4, 40):
        t = T - (NOL + JARAK * j / 6.4)
        x = -9 + JARAK * j
        a = 1.06 * min(1.0, max(0.0, t / 0.34)) ** 2
        a += 0.04 * sin(pi * min(1.0, max(0.0, (t - 0.34) / 0.2)))
        domino(m, MODEL + V(x, 0, 0), a, 0, ease(-0.05, 0.25, t), T, j + 5)


def selang(m, T):
    """Kambing mencoba memegang selang."""
    suasana(m, T, 0)
    o = V(3.0, 0, 20.5)
    h, H = kambing(m, o, -0.35, 1.2, BULU_COKELAT, noleh=0.25 + 0.05 * sin(30 * T), mata=1.0, helm=True, lirik=(0.4, -0.3) if T < 62.9 else (0, 0), kunyah=None, mangap=0.35, telinga=0.8 * ease(62.6, 62.8, T))
    q = h + 1.2 * (H @ V(0, -0.17, 0.42))
    arah = H @ V(-1, 0, 0)
    m.rod(q - 0.42 * arah, q + 0.55 * arah, 0.075, 48, 0, 10)
    m.rod(q + 0.50 * arah, q + 0.66 * arah, 0.10, 48, 0, 10)
    pts = [q - 0.42 * arah, q - 0.8 * arah - up * 0.35, V(o[0] + 1.3, 0.35, o[2] + 0.2), V(o[0] + 2.0, 0.09, o[2] - 0.6), V(o[0] + 3.6, 0.09, o[2] - 1.2)]
    for a, b in zip(pts, pts[1:]):
        m.rod(a, b, 0.07, CAT, KERTAS, 8)
        m.ball(b, 0.07, CAT, KERTAS, n=8, m=6)
    e = q + 0.66 * arah
    for j in range(7):                                                         # air cuma menetes
        u = (1.6 * T + j / 7) % 1
        c = e + V(-0.10 * u * 2, -1.55 * u * u, 0) + arah * 0.18 * u
        bola(m, c, V(0.05, 0.075, 0.05), CAT, garis=0.012, v=LANGIT, n=8, b=6)
    api_ = V(0.55, 0, 21.2)
    nyala(m, np.array([api_, api_ + V(0.35, 0, 0.1), api_ + V(-0.3, 0, -0.1)]), [0.75, 0.5, 0.55], T, 4)
    for j in range(5):
        a = j * 1.26
        m.rod(api_ + V(0.55 * cos(a), 0.08, 0.55 * sin(a)), api_ + V(-0.2 * cos(a), 0.35, -0.2 * sin(a)), 0.07, 44, 0.3, 7)
    tokoh(m, T, "gembala", V(5.7, 0, 19.0), -0.6, [(-0.42, 1.55, 0.42), (0.40, 2.35, 0.40)], turn=-0.1, nod=0.18, id="gmb", rasa=dict(mata=0.55, senyum=-0.1, sedih=0.5, lirik=(-0.4, -0.3)))
    kambing(m, V(-1.9, 0, 19.2), 0.6, 1.0, KERTAS, kunyah=8 * T, mata=0.7)


def makan(m, T):
    """Berbulan-bulan sebelumnya: kambing memakan domino di tengah barisan, lalu api sampai dan berhenti di celah."""
    suasana(m, T, 0)
    m0 = 65.25
    tiba = lambda j: m0 + JARAK * (j - 14) / 9.0
    m.uniforms["flash"], m.uniforms["burst"] = 0.10 * ease(65.0, 65.3, T), tuple(MODEL + V(min(14.0, -9 + JARAK * (14 + (T - m0) * 9.0)), 2.5, 0.5))
    for j in range(8, 40):
        x = -9 + JARAK * j
        if j in CELAH:
            g = ease(63.75 + 0.30 * (j - CELAH[0]), 64.35 + 0.30 * (j - CELAH[0]), T)
            if g < 1:
                R = eye3
                H_ = 2.24 * (1 - g)
                kotak(m, MODEL + V(x, H_ / 2, 0), (0.34, H_, 1.15), DOMINO, 1, R, 0.04)
                if g < 0.15:
                    for i, (dy, z, r) in enumerate(((0.24, 0, 0.36), (0.16, 0.34, 0.27), (0.16, -0.34, 0.27))):
                        bola(m, MODEL + V(x, H_ + dy, z), r * V(1, 0.9, 1), CAT, garis=0.03, v=20 if i else KHEKI, n=11, b=8)
                for k in range(4):
                    e = (T * 3 + k / 4) % 1
                    if 0 < g < 1:
                        kotak(m, MODEL + V(x + 0.4 * sin(7 * k), H_ + 0.5 * e - 1.6 * e * e, 0.7 + 0.5 * e), (0.10, 0.08, 0.05), CAT, KERTAS, rot(9 * e + k), 0.012)
            continue
        if j < CELAH[0]:
            t = T - tiba(j)
            akhir = 1.50 if j == CELAH[0] - 1 else 1.06
            a = akhir * min(1.0, max(0.0, t / 0.30)) ** 2
            domino(m, MODEL + V(x, 0, 0), a, 0, ease(-0.05, 0.2, t) * (1 - 0.35 * ease(66.2, 66.6, T)), T, j + 5)
        else:
            domino(m, MODEL + V(x, 0, 0), 0, 0, 0, T, j)
    for i, (j, dz, yaw, bl, bg) in enumerate(((23.85, -1.2, 0.10, KERTAS, BULU_COKELAT), (25.2, -1.2, 0.0, BULU_COKELAT, None), (26.55, -1.2, -0.15, GADING, BULU_TUA))):
        x = -9 + JARAK * j
        lihat = ease(64.95 + 0.1 * i, 65.25 + 0.1 * i, T)
        o = MODEL + V(x, 0, dz)
        y = yaw
        kambing(m, o, y, 1.12, bl, turun=0.0, dongak=-0.25 * (1 - lihat) * (0.5 + 0.5 * sin(9 * T + i)), kunyah=12 * T + i, belang=bg, mata=0.8 if T < 66 else 0.66, helm=i == 1, noleh=-0.75 * lihat * (1 - ease(66.35 + 0.08 * i, 66.6 + 0.08 * i, T)))


def selamat(m, T):
    suasana(m, T, 1.0, -39.0)
    p, r = kawan("puncak")
    kawanan(m, p + V(0, 0, 0), pi + 2 * r, T, 13, 0.0, 1.05)
    lega = ease(67.7, 67.95, T)
    for j, (n, x, z, yaw) in enumerate((("walikota", -1.9, -24.6, 0.25), ("foto", -0.45, -25.2, 0.05), ("warga2", 1.0, -24.7, -0.15), ("warga1", 2.35, -25.1, -0.35))):
        o = titik(x, z)
        lo = abs(sin(8.5 * T + 1.3 * j)) * lega
        k, H = tokoh(m, T, n, o, yaw, [(-0.42 - 0.15 * lega, 1.45 + 1.0 * lega + 0.08 * lo, 0.40 - 0.2 * lega), (0.42 + 0.15 * lega, 1.45 + 1.0 * lega - 0.08 * lo, 0.40 - 0.2 * lega)], bob=0.07 * lo, turn=0.1 * sin(2 * T + j), id=f"slm{j}",
                     rasa=dict(senyum=1.0, buka=0.4, alis=0.6, mata=1.1) if lega > 0.4 else dict(mata=1.1, sedih=0.6, alis=0.5, senyum=-0.2))
        if j == 0:                                                             # jambulnya gosong
            for q in range(5):
                bola(m, k + H @ V(-0.2 + 0.1 * q, 0.62 + 0.04 * (q % 2), 0.36), V(0.10, 0.12, 0.12), CAT, H, 0.02, ARANG, 9, 7)
            u = (0.8 * T + np.arange(6) / 6) % 1
            m.air.emit(k + np.stack((0.1 * np.sin(7 * u), 0.75 + 0.9 * u, 0.25 + 0 * u), 1), 0.10 + 0.22 * u, 0.45 * (1 - u), 3, u)
    truk_di(m, -31.5, T, x=7.6)


def pulang(m, T):
    """Musim semi: truk mengilap kembali, isinya kambing."""
    suasana(m, T, semi=True)
    z = lerp(-19.0, 25.0, float(S(68.4, 72.6, T)))
    z = float(np.interp(T, [68.0, 69.0, 70.2, 71.4, 73.0], [-20, -7, 7, 14.0, 17.0]))

    def isi(m, P, R):
        yaw = float(np.arctan2(R[0, 2], R[2, 2]))
        g = ease(70.62, 70.85, T)
        for j, (x, y, zz, t0, bl, bg) in enumerate(((-0.75, 2.60, -0.2, 0.0, KERTAS, BULU_COKELAT), (0.75, 2.60, -0.6, 0.10, BULU_COKELAT, None), (-0.6, 2.60, -1.9, 0.18, GADING, BULU_TUA), (0.7, 2.60, -2.3, 0.06, KERTAS, None), (0.0, 2.6, -3.2, 0.22, BULU_TUA, None))):
            n = ease(70.55 + t0, 70.80 + t0, T)
            if n > 0.02:
                kambing(m, P(x, y - 1.7 + 1.62 * n + 0.10 * sin(pi * min(1, n)), zz), yaw + 0.25 * sin(j * 2.1), 0.98, bl, belang=bg, kunyah=11 * T + j, noleh=0.4 * sin(1.7 * T + 2 * j), mata=0.85, helm=j in (0, 3), telinga=0.6 * abs(sin(6 * T + j)))
        # sopir: kambing di balik kaca depan
        n = ease(70.45, 70.65, T)
        c = P(0.55, 2.55 - 0.7 * (1 - n), 3.62)
        if n > 0.02:
            A = R
            bola(m, c + A @ V(0, 0.33, 0), V(0.24, 0.24, 0.10), WOL, A, 0.02, KERTAS, 15, 10)
            for d in (-1, 1):
                bola(m, c + A @ V(0.12 * d, 0.40, 0.09), V(0.085, 0.09, 0.04), PUTIH, A, 0.012, 0, 13, 9)
                bola(m, c + A @ V(0.12 * d, 0.39, 0.13), V(0.052, 0.022, 0.012), HITAM, A, 0, 0, 9, 6)
                bola(m, c + A @ V(0.32 * d, 0.36, 0.02), V(0.15, 0.045, 0.05), WOL, A @ roll(-0.4 * d), 0.016, KERTAS, 11, 7)
            bola(m, c + A @ V(0.02 * sin(11 * T), 0.20, 0.10), V(0.14, 0.11, 0.06), WOL, A, 0.016, GADING, 13, 9)
            m.rod(c + A @ V(-0.03, 0.17, 0.165), c + A @ V(0.04, 0.17, 0.165), 0.012, HITAM, 0, 6)
    truk_di(m, z, T, True, isi, x=11.0)
    r = np.random.default_rng(44).random((4, 60))                              # bunga musim semi di lereng
    x, zz = -14 + 40 * r[0], -16 + 17 * r[1]
    for a, b, c in zip(x, zz, r[2]):
        if abs(a - 11) > 2.6 and abs(a - 5.2) > 2.2:
            q = titik(a, b)
            bola(m, q + up * 0.22, V(0.17, 0.12, 0.17), CAT, garis=0.02, v=(MERAHMUDA, KUNING, KERTAS)[int(3 * c)], n=8, b=6)
    tokoh(m, T, "gembala", V(14.6, 0, 19.0), -0.75, [(-0.45, 1.45, 0.3), (0.62, 2.45 + 0.12 * sin(11 * T), 0.2)], turn=-0.3, id="gm2", rasa=dict(senyum=1.0, buka=0.35, alis=0.5))


def medali(m, T):
    suasana(m, T, semi=True)
    p, r = kawan("medali")
    kawanan(m, p, 0.45 * r, T, 7, 0.0, helm=0.15)
    o = V(0.55, 0, 24.2)
    for y, s in ((0.18, 2.3), (0.50, 1.75)):
        kotak(m, o + V(0, y, 0), (s, 0.34, s * 0.95), CAT, KERTAS if y > 0.3 else MERAH, garis=0.04)
    pasang = ease(72.9, 73.7, T)
    lepas = ease(74.1, 74.5, T)
    makan_ = ease(75.42, 75.62, T)
    c = o + V(-2.05, 0, 0.35)
    A = rot(0.95)
    dada = o + V(-0.16, 0.67 + 1.20, 0.80)
    kaget = ease(75.75, 75.9, T)
    hh, HH = kambing(m, o + V(0, 0.67, -0.05), -0.12, 1.12, KERTAS, belang=BULU_COKELAT, helm=True, mata=0.95 if T < 75.7 else 0.70, dongak=0.12 - 0.75 * sin(pi * min(1.0, max(0.0, (T - 75.2) / 0.55))), mangap=0.9 * ease(75.2, 75.35, T) * (1 - ease(75.5, 75.62, T)),
                     kunyah=13 * T if T > 75.68 else None, noleh=-0.10 + 0.10 * sin(1.5 * T), telinga=0.4 * abs(sin(4 * T)), lirik=(0, 0))
    g = lerp(c + A @ V(0.35, 1.55, 0.6), dada, pasang)
    if makan_ < 1:
        q = lerp(g, hh + 1.12 * (HH @ V(0, -0.2, 0.42)), makan_)
        for d in (-1, 1):
            kotak(m, q + V(0.055 * d, 0.20, 0.0), (0.10, 0.34, 0.03), CAT, 1 if d > 0 else MERAH, roll(0.22 * d), 0.014)
        putar(m, q, [0.01, 0.15, 0.17, 0.15, 0.01], [-0.03, -0.03, 0.0, 0.03, 0.03], CAT, EMAS, tilt(pi / 2), garis=0.018, n=19)
        kilau(m, q + V(0.06, 0.08, 0.12), 0.55 * max(0.0, sin(pi * (T - 73.75) / 0.5)) if 0 < T - 73.75 < 0.5 else 0, m.eye, 0.4)
    else:
        q = hh + 1.12 * (HH @ V(0.07, -0.19, 0.42))
        kotak(m, q + V(0.02, -0.13, 0.03), (0.09, 0.30, 0.025), CAT, MERAH, HH @ roll(0.25 + 0.15 * sin(13 * T)), 0.014)
    tangan = lerp(g + V(-0.12, 0.02, 0.08), c + A @ V(0.62, 1.42, 0.35), lepas)
    tokoh(m, T, "chief", c, 0.95, [tuple(lerp(V(-0.5, 1.4, 0.3), V(-0.30, 1.25, 0.45), lepas)), tuple((tangan - c) @ A)], turn=lerp(0.0, -0.75, ease(75.95, 76.2, T)), nod=0.10 * (1 - lepas), lean=0.10 * pasang * (1 - lepas), id="c4",
          rasa=dict(senyum=0.9, alis=0.5, sedih=0.25, lirik=(0.4, 0)) if kaget < 0.5 else dict(mata=1.35 if T < 76.2 else 0.62, alis=0.9 if T < 76.2 else 0.1, senyum=-0.35, lirik=(0.3 if T < 76.1 else 0, 0)))
    for j, (n, x, z, yaw) in enumerate((("gembala", 3.35, 23.1, -0.45), ("walikota", 4.75, 22.6, -0.55), ("tetangga", -4.3, 22.4, 0.5))):
        tepuk = abs(sin(10 * T + j)) * (T < 75.5)
        tokoh(m, T, n, V(x, 0, z), yaw, [(-0.10 - 0.18 * tepuk, 1.62, 0.55), (0.10 + 0.18 * tepuk, 1.62, 0.55)], turn=0.05 * sin(2 * T + j), id=f"tepuk{j}", rasa=dict(senyum=0.95, buka=0.3, alis=0.4) if T < 75.8 else dict(mata=1.3, alis=0.8, buka=0.25, senyum=0.2))


# ------------------------------------------------------------ kamera
D, G, W_, F_ = MODEL, KEBUN, WAJAH, FOTO
P_ = titik(5.2, -9.2)
PC = PERCIK
YK = float(tanah(0, -24))
YP = float(tanah(0, -37.5))
SHOTS = [
    bidik("hook", [(0, (0.45, 1.75, 24.6), (-0.10, 1.70, 16.0), 49), (0.7, (0.6, 1.95, 25.2), (-0.05, 1.75, 16.0), 49), (1.5, (1.6, 5.4, 30.0), (0.2, 2.0, 16.0), 53), (2.6, (2.6, 14.5, 45.0), (0.2, 1.2, 21.0), 55), (3.75, (2.8, 18.5, 53.0), (0.0, 2.2, 21.0), 55)], "noon", (0, 0, 28), 30, 0.24, ((0.8, 2.8),)),
    bidik("kering", [(3.68, (-9.0, 17.5, 44.0), (0.5, 6.0, 0.0), 54), (5.0, (-3.0, 17.8, 22.0), (3.0, 10.0, -8.0), 54), (6.2, (2.6, 14.6, 4.6), (4.8, 12.6, -9.0), 53), (7.2, (4.4, P_[1] + 3.0, -3.1), (5.2, P_[1] + 2.75, -9.2), 50), (8.4, (5.2, P_[1] + 2.75, -4.3), (5.2, P_[1] + 2.68, -9.2), 49), (9.7, (5.5, P_[1] + 2.65, -4.75), (5.2, P_[1] + 2.66, -9.2), 48)], "noon", (3, 8, 4), 30, 0.28),
    bidik("kontrak", [(9.64, (-15.8, 2.7, 12.9), (-12.6, 1.50, 4.2), 49), (11.6, (-14.0, 2.35, 12.9), (-12.5, 1.55, 4.2), 47), (12.6, (-13.0, 2.15, 12.5), (-12.55, 1.60, 4.2), 45), (13.7, (-11.9, 2.0, 12.2), (-12.55, 1.62, 4.2), 44)], "noon", tuple(MEJA), 14, 0.28),
    bidik("kebun", [(13.65, G + V(6.2, 2.0, 7.0), G + V(3.4, 1.35, 0.2), 47), (14.2, G + V(4.6, 2.05, 7.6), G + V(2.3, 1.45, 0.2), 48), (15.1, G + V(1.2, 2.1, 8.6), G + V(-1.0, 1.55, 0.3), 49), (16.2, G + V(0.0, 2.1, 8.8), G + V(-1.85, 1.55, 0.3), 49), (18.8, G + V(-1.2, 2.0, 8.6), G + V(-1.65, 1.60, 0.2), 48)], "noon", tuple(KEBUN), 14, 0.28),
    # satu gerakan: truk keluar, kamera mundur lalu naik ke bukit emas
    bidik("truk", [(18.71, (0.9, 0.95, -73.0), (0.0, 1.9, -86), 54), (20.2, (0.9, 1.15, -68.8), (0.0, 2.0, -82), 53), (21.6, (0.7, 1.7, -65.2), (0.0, 2.1, -78), 52), (22.7, (-0.8, 4.2, -65.6), (0.0, 3.0, -82), 53), (23.7, (-6.0, 12.4, -79.0), (-1.0, 6.6, -104), 55), (24.6, (-8.4, 11.2, -99.0), (-2.0, 8.0, -128), 56), (25.6, (-4.0, 7.4, -116.0), (0.0, 13.5, -146), 56), (26.7, (-0.2, 10.4, -130.0), (0.2, 18.0, -158), 55)], "noon", (0, 0, -80), 26, 0.30),
    bidik("foto", [(26.58, F_ + V(2.7, 2.4, 9.0), F_ + V(0.76, 1.7, 0.2), 45), (28.1, F_ + V(0.4, 2.2, 8.9), F_ + V(0.66, 1.75, 0.2), 45)], "noon", tuple(FOTO), 14),
    bidik("gosok", [(27.99, (-8.4, 2.3, -79.2), (-1.8, 2.0, -83.2), 48), (30.2, (-8.6, 2.2, -83.6), (-1.8, 2.0, -85.6), 48)], "noon", (0, 0, -84), 14),
    bidik("kunyah", [(30.13, W_ + V(0.55, 2.10, 4.3), W_ + V(0.05, 1.98, 0.7), 41), (31.95, W_ + V(0.35, 2.05, 3.5), W_ + V(0.08, 2.00, 0.8), 40)], "noon", tuple(WAJAH), 14),
    # satu gerakan: ikut kambing memanjat, lalu mundur sampai seluruh bukit terlihat gundul
    bidik("lereng", [(31.87, (-13.4, 5.2, 8.8), (-14.9, 3.6, -4.0), 56), (33.2, (-11.8, 11.4, 4.8), (-13.2, 8.0, -9.0), 55), (34.4, (-7.4, 18.0, 9.0), (-6.4, 10.8, -14.0), 55), (35.5, (1.4, 24.0, 30.0), (0.0, 9.0, -12.0), 54), (36.3, (1.6, 27.0, 52.0), (0.0, 8.0, -10.0), 53), (37.1, (1.7, 27.6, 57.5), (0.0, 8.0, -10.0), 53)], "noon", (0, 6, -4), 34, 0.26, ((34.2, 36.2),)),
    bidik("jelek", [(37.02, (-15.4, 1.7, 15.0), (-13.6, 2.75, 4.6), 51), (38.3, (-13.8, 2.3, 15.8), (-13.4, 3.3, 3.0), 51), (39.6, (-11.8, 4.2, 16.6), (-12.8, 5.4, -4.0), 53)], "noon", (-5, 2, 4), 18, 0.28),
    # satu gerakan sepanjang malam kebakaran
    bidik("malam", [(39.55, PC + V(-3.6, 2.6, 9.6), PC + V(-1.6, 3.4, -4.0), 52), (41.0, PC + V(-1.2, 1.9, 8.2), PC + V(-0.4, 1.9, -1.0), 50), (42.1, PC + V(0.1, 1.7, 7.0), PC + V(0.4, 0.9, 0.0), 48), (43.0, PC + V(0.0, 3.6, 12.5), PC + V(0.3, 1.0, -1.0), 54), (43.9, (0.5, 29.0, -132.0), (0.2, 17.5, -156.0), 58), (44.65, (-6.0, 21.0, -110.0), (0.0, 9.0, -140.0), 59), (45.5, (-8.0, 14.0, -88.0), (0.0, 4.0, -116.0), 59),
                    (46.5, (2.6, 8.0, -63.5), (0.2, 3.6, -92.0), 58), (47.4, (2.2, 4.4, -61.5), (0.2, 3.0, -84.0), 57), (48.4, (1.2, 6.0, -44.0), (0.6, 2.6, -68.0), 58), (49.2, (-0.6, 15.5, -29.0), (3.0, 4.2, -54.0), 59), (50.2, (-1.0, 26.5, -21.5), (0.8, 5.5, -45.0), 58), (51.4, (-0.4, 24.5, -23.5), (0.2, 7.0, -41.0), 55),
                    (52.8, (0.0, 20.6, -26.0), (0.0, 7.8, -38.6), 50), (53.95, (0.1, 19.4, -27.2), (0.0, 7.9, -38.4), 47)], "night", (0, 2, -60), 40, 0.26, ((43.0, 50.4),)),
    bidik("padam", [(53.78, (-10.8, YP + 3.2, -41.6), (0.3, YP + 2.15, -37.3), 47), (55.8, (-9.4, YP + 4.2, -38.9), (0.3, YP + 2.25, -37.2), 46)], "night", (0, YP, -42), 14),
    bidik("tunggu", [(55.66, (0.5, YK + 2.15, -17.2), (0.2, YK + 1.75, -24.0), 47), (57.5, (0.25, YK + 2.05, -18.4), (0.2, YK + 1.85, -24.0), 46)], "night", (0, YK, -24), 14),
    bidik("domino", [(57.42, D + V(-4.6, 2.9, 7.0), D + V(-11.4, 1.5, 0), 49), (58.3, D + V(-0.4, 2.9, 7.0), D + V(-7.0, 1.4, 0), 49), (59.6, D + V(8.4, 3.0, 7.0), D + V(1.8, 1.4, 0), 50), (60.8, D + V(16.4, 3.2, 7.0), D + V(9.4, 1.4, 0), 50), (61.95, D + V(24.0, 3.5, 7.0), D + V(16.8, 1.4, 0), 50)], "noon", (505, 0, 0), 26, 0.30),
    bidik("selang", [(61.84, (0.2, 2.1, 26.8), (2.0, 1.55, 20.6), 47), (63.8, (2.0, 1.8, 26.6), (2.1, 1.60, 20.6), 46)], "noon", (2, 0, 20), 14),
    bidik("makan", [(63.68, D + V(20.0, 2.9, 8.2), D + V(16.4, 1.35, 0.0), 49), (65.0, D + V(18.6, 2.7, 8.6), D + V(15.9, 1.35, 0.0), 49), (66.0, D + V(16.9, 2.4, 8.7), D + V(15.0, 1.35, 0.0), 49), (66.9, D + V(15.6, 2.3, 8.5), D + V(15.2, 1.35, 0.0), 48)], "noon", (515, 0, 0), 18, 0.28),
    bidik("selamat", [(66.78, (-1.4, YK + 2.4, -14.0), (0.15, YK + 1.6, -24.8), 48), (68.9, (0.9, YK + 2.4, -14.4), (0.3, YK + 1.65, -24.8), 47)], "dawn", (1, YK, -25), 16),
    # satu gerakan: truk turun dari bukit hijau, lalu kambing bermunculan
    bidik("pulang", [(68.81, (8.6, 5.6, 13.5), (11.0, 7.0, -8.0), 54), (69.8, (8.4, 3.2, 21.0), (11.0, 3.0, 4.0), 53), (70.6, (8.0, 3.2, 25.4), (11.0, 2.8, 11.5), 51), (71.4, (7.6, 4.6, 27.8), (11.0, 3.2, 15.0), 50), (72.4, (7.8, 5.4, 29.2), (11.0, 3.3, 17.2), 50)], "noon", (10, 2, 10), 26, 0.26),
    bidik("medali", [(72.29, (3.3, 3.0, 33.4), (-0.2, 1.8, 24.2), 47), (73.9, (1.6, 2.6, 32.6), (-0.50, 1.85, 24.2), 44), (75.4, (0.4, 2.45, 32.0), (-0.5, 1.95, 24.2), 42), (77.2, (-1.2, 2.35, 31.4), (-0.50, 1.98, 24.2), 41)], "noon", (0, 0, 24), 16, 0.42),
]
ISI = dict(hook=hook, kering=kering, kontrak=kontrak, kebun=kebun, truk=truk_baru, foto=foto_, gosok=gosok, kunyah=kunyah_, lereng=lereng, jelek=jelek, malam=malam, padam=padam, tunggu=tunggu, domino=domino_, selang=selang, makan=makan, selamat=selamat, pulang=pulang, medali=medali)


def animate(m, T):
    ISI[m.shot](m, T)


scene = Scene(
    length=77.2, fps=30, audio_start=0, shots=SHOTS, world=dunia, animate=animate, cast=tuple(K_.SPEC.values()), signs=(desa.TEKS, "UGLIEST HILL", "FIRE"),
    shader=Path(__file__).with_name("api.glsl").read_text(encoding="utf-8"),
    cues=[  # sembilan efek bawaan mesin, dipasang di detik kejadian
        (0.3, "click"), *[(0.75 + 0.13 * j, "step") for j in range(9)], (1.3, "pass"), (2.35, "chime"),                                        # hormat, kawanan
        (4.2, "wind"), (5.6, "pass"), (6.4, "wind"), (7.25, "click"), (7.5, "click"), (7.75, "thump"),                                         # jarum bahaya api
        (10.4, "pass"), (12.55, "click"), (12.92, "crack"), (13.05, "click"), (13.2, "click"), (13.35, "click"), (13.5, "chime"),              # kontrak dimakan
        *[(14.0 + 0.24 * j, "click") for j in range(6)], (16.0, "pass"), (17.15, "click"), (17.4, "click"), (17.9, "click"),
        (18.8, "rumble"), (19.4, "pass"), (21.0, "pass"), (21.45, "chime"), (22.1, "chime"), (23.2, "pass"), (24.4, "wind"), (25.6, "wind"),   # truk baru, bukit emas
        (27.1, "click"), (27.12, "chime"), (28.15, "ski"), (28.55, "ski"), (28.95, "ski"), (29.35, "ski"), (29.55, "chime"),                  # foto, menggosok
        *[(30.35 + 0.38 * j, "click") for j in range(4)], *[(31.95 + 0.12 * j, "step") for j in range(16)], (32.55, "ski"), (32.65, "pass"), (33.1, "thump"), (34.4, "pass"), (36.35, "chime"),
        (37.65, "click"), (38.0, "wind"), (38.5, "click"),                                                                                     # bukit terjelek
        (39.6, "wind"), (40.45, "wind"), (41.3, "wind"), (42.12, "click"), (42.3, "ski"), (42.75, "crack"), (43.1, "ski"), (43.4, "pass"), (43.5, "rumble"),
        (44.65, "pass"), (44.9, "rumble"), (45.6, "ski"), (46.05, "pass"), (46.35, "thump"), (46.4, "crack"), (46.8, "rumble"), (47.1, "ski"), (47.8, "pass"), (48.3, "crack"), (48.5, "rumble"),
        (49.3, "pass"), (49.8, "ski"), (50.3, "rumble"), (50.5, "crack"), (51.65, "wind"), (52.3, "ski"), (53.1, "click"),                    # api naik lalu kelaparan
        (54.0, "ski"), (54.45, "ski"), (54.9, "ski"), (55.75, "click"), (56.5, "chime"),
        *[(round(NOL + JARAK * j / 6.4 + 0.33, 2), "click") for j in range(-1, 23)], (57.7, "pass"), (59.7, "pass"),                          # domino
        (62.0, "click"), (62.35, "click"), (62.7, "click"), (63.0, "chime"),
        *[(63.85 + 0.17 * j, "click") for j in range(7)], *[(round(65.55 + 0.113 * j, 2), "click") for j in range(5)], (66.42, "thump"), (66.45, "crack"),
        (67.75, "chime"), (68.9, "rumble"), (69.4, "pass"), (70.6, "thump"), (70.7, "click"), (70.82, "click"), (70.95, "chime"),
        (73.7, "click"), (73.8, "chime"), (75.3, "pass"), (75.6, "crack"), *[(75.85 + 0.24 * j, "click") for j in range(5)],                   # medali
    ],
)
