"""Kampung Tanpa Libur - video utuh. Waktu adegan = waktu narasi. Bagian wereng memakai waktu lokal T - 27,7."""

from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path

import numpy as np
from scipy.interpolate import CubicSpline

from engine.animation import steps
from engine.camera import Shot
from engine.characters import CharacterSpec, pose
from engine.core import V, align, ease, lerp, rot, roll, roundmesh, tilt, triangles, unit, up
from engine.export import _font
from engine.scene import Scene

MUDA, HIJAU, MASAK, BULIR, ATAP, HITAM, SARUNG, BADAN, SAYAP, PUTIH, PELEPAH, BAMBU, SARUNG2, JERAMI, LOGAM, KARUNG, ORANYE, PAPAN, SARUNG3, AIR = range(80, 100)
juragan = CharacterSpec("Juragan", "plain", skin="#f3bd8b", body="#d9433f", clothes="#ffe2a0",
                        cheek="#e8735c", ratio=1.07, band=(1.03, 1.11), expression="smile")
tani = CharacterSpec("Tani", "plain", skin="#e2a673", body="#3f78a8", clothes="#f3e2b8",
                     cheek="#d9715a", ratio=1.05, expression="smile")
karta = CharacterSpec("Karta", "plain", skin="#d99a68", body="#5d9a4c", clothes="#fff0c4",
                      cheek="#cf6b55", ratio=1.06, expression="smile")
lurah = CharacterSpec("Bu Lurah", "swept", skin="#f6c699", body="#ee8a2f", clothes="#fff3c9", hair="#2b1a24",
                      cheek="#ee7a66", ratio=1.06, expression="neutral")
warga1 = CharacterSpec("Warga1", "plain", skin="#e6ae7c", body="#8d5bb0", clothes="#f7e3a6", ratio=1.05)
warga2 = CharacterSpec("Warga2", "plain", skin="#c98a5a", body="#2f9a94", clothes="#ffd98a", ratio=1.05)
OFF = 27.7                  # awal bagian wereng
B = 400.0                   # kampung Pak Karta (sawah kosong)
C = -400.0                  # deretan warung
PETAK_X, PETAK_Z = 11.0, 9.0
RUMPUN = V(0.12, 0, 3.4)      # rumpun tempat wereng pertama hinggap
HINGGAP = RUMPUN + V(0.02, 1.62, 0.13)


def raw(m, p, n, k, idx):
    """Banyak keping sekaligus: p dan n berukuran (jumlah, titik, 3)."""
    N, K = p.shape[:2]
    a = np.empty((N * K, 11), "f4")
    a[:, :3] = p.reshape(-1, 3)
    a[:, 3:6] = np.broadcast_to(n, p.shape).reshape(-1, 3)
    a[:, 6:9] = 0
    a[:, 9], a[:, 10] = k, 0
    m.v.append(a)
    m.i.append((np.arange(N, dtype="i4")[:, None] * K + idx + m.count).ravel())
    m.count += N * K


def daun(m, c, h, k, rng, nb=9, lebar=0.055, goyang=0.0):
    """Rumpun padi: c (N,3) pangkal, h (N,) tinggi."""
    N = len(c)
    c, h = np.repeat(c, nb, 0), np.repeat(h, nb) * rng.uniform(0.72, 1.08, N * nb)
    phi = rng.uniform(0, 2 * pi, N * nb)
    out = np.stack((np.sin(phi), 0 * phi, np.cos(phi)), 1)
    side = np.stack((np.cos(phi), 0 * phi, -np.sin(phi)), 1)
    lean = rng.uniform(0.12, 0.5, N * nb) * h
    s = np.array([0, 0.36, 0.72, 1.0])
    mid = (c[:, None] + out[:, None] * (0.05 + lean[:, None] * s**2)[..., None]
           + up * (h[:, None] * (s - 0.17 * s**3))[..., None])
    mid = mid + V(1, 0, 0.3) * (goyang * s**2)[None, :, None]
    w = side[:, None] * (lebar * np.array([0.7, 1, 0.75, 0.04]))[None, :, None]
    p = np.stack((mid - w, mid + w), 2).reshape(-1, 8, 3)
    raw(m, p, unit(out * 0.45 + up)[:, None], k, triangles(4, 2))


def bulir(m, c, h, rng, nb=3):
    """Malai padi yang merunduk."""
    N = len(c)
    c, h = np.repeat(c, nb, 0), np.repeat(h, nb)
    phi = rng.uniform(0, 2 * pi, N * nb)
    out = np.stack((np.sin(phi), 0 * phi, np.cos(phi)), 1)
    side = np.stack((np.cos(phi), 0 * phi, -np.sin(phi)), 1)
    s = np.linspace(0, 1, 4)
    mid = c[:, None] + out[:, None] * (0.12 + 0.5 * s)[None, :, None] + up * (
        h[:, None] * 0.93 + 0.16 * s - 0.55 * s**2)[..., None]
    w = side[:, None] * (0.075 * np.array([0.3, 1, 0.95, 0.15]))[None, :, None]
    raw(m, np.stack((mid - w, mid + w), 2).reshape(-1, 8, 3), unit(out * 0.6 + up)[:, None], BULIR, triangles(4, 2))


def bingkai(m, p, tebal=0.035, closed=True):
    """Garis tinta, sama seperti cangkang tokoh di mesin."""
    from engine.core import normals
    n = normals(p, closed)
    m.add(p + tebal * n, 3, n=n)


def bentuk(m, o, r, h, k, R=np.eye(3), n=33, depth=1.0, garis=0.03):
    from engine.core import lathe
    q = lathe(r, h, n)
    q[:, :, 2] *= depth
    p = q @ R.T + o
    m.add(p, k, uv=q)
    if garis:
        bingkai(m, p, garis)


def tinggi(x, z):
    dx = np.abs((x + PETAK_X) % PETAK_X - PETAK_X / 2)
    dz = np.abs((z + PETAK_Z / 2) % PETAK_Z - PETAK_Z / 2)
    d = np.minimum(dx, dz)
    jalan = 1 - np.clip((np.abs(z - 0.15) - 1.35) / 0.35, 0, 1)
    return np.maximum(0.3 * (1 - np.clip((d - 0.38) / 0.4, 0, 1)), 0.3 * jalan)


def sumbu(lo, hi, langkah, mula, tambah=()):
    a = {lo, hi, *tambah}
    g = mula + langkah * np.ceil((lo - mula) / langkah)
    while g < hi:
        a |= {round(float(g + d), 3) for d in (-2.4, -0.8, -0.38, 0, 0.38, 0.8, 2.4)}
        g += langkah
    return np.array(sorted(x for x in a if lo <= x <= hi))


def kelapa(m, o, h, fase):
    prev, r = o, 0.2
    for j in range(1, 8):
        u = j / 7
        p = o + V(0.09 * h * u * u * sin(fase), h * u, 0.09 * h * u * u * cos(fase))
        m.rod(prev, p + up * 0.04, r * (1.15 - 0.5 * u), 44, 0.5, 9)
        prev = p
    for j in range(11):
        a = j * 2 * pi / 11 + fase
        out, side = V(sin(a), 0, cos(a)), V(cos(a), 0, -sin(a))
        s = np.linspace(0, 1, 9)[:, None]
        L = h * 0.42 * (0.9 + 0.15 * sin(5 * j))
        mid = prev + out * L * s + up * L * (0.42 * s - 0.95 * s**2)
        w = L * 0.17 * np.sin(np.clip(s * 1.06, 0, 1) * pi) ** 0.6 * (0.75 + 0.25 * np.cos(np.arange(9) * pi))[:, None]
        q = np.stack((mid - side * w - up * w * 0.55, mid, mid + side * w - up * w * 0.55), 1)
        m.add(q, PELEPAH, uv=q, n=np.broadcast_to(unit(up + out * 0.3), q.shape))
    for j in range(4):
        m.ball(prev + V(0.2 * sin(j * 1.6), -0.2, 0.2 * cos(j * 1.6)), 0.19, 44, 0.2, n=10, m=7)


def lumbung(m, o, s=1.0, yaw=0.0):
    R = rot(yaw)

    def box(x, y, z, a, b, c, k, v=0.4, Q=np.eye(3)):
        m.box(o + R @ (s * V(x, y, z)), s * V(a, b, c), k, v, R @ Q)

    for x in (-1.5, 1.5):
        for z in (-1.2, 1.2):
            box(x, 0.8, z, 0.26, 1.9, 0.26, 44)
    box(0, 1.75, 0, 4.0, 0.22, 3.3, 44, 0.1)
    box(0, 2.95, 0, 3.4, 2.3, 2.8, 47, 0.75)
    for x in (-1.72, -0.57, 0.57, 1.72):
        box(x, 2.95, 1.43, 0.14, 2.35, 0.12, 44, 0.1)
    box(0, 2.7, 1.45, 0.95, 1.5, 0.1, 44, 0.0)
    a = np.linspace(-1, 1, 15)
    y = 4.0 + 2.3 * (1 - np.abs(a) ** 1.7)
    for d, dz in ((0, 0), (0.22, 0.12)):        # atap jerami dua lapis, melengkung
        z = np.array([-2.0 - dz, -1.9 - dz, 1.9 + dz, 2.0 + dz])
        q = np.stack([np.stack((a * (2.5 - d), y + d + (-0.1 if i in (0, 3) else 0), 0 * a + zz), 1) for i, zz in enumerate(z)])
        m.add((q * s) @ R.T + o, ATAP, uv=q, closed=False, n=None)
    for zz in (-1.95, 1.95):
        q = np.stack((np.stack((a * 2.4, 0 * a + 3.95, 0 * a + zz), 1), np.stack((a * 2.4, y, 0 * a + zz), 1)))
        m.add((q * s) @ R.T + o, ATAP, uv=q, n=np.broadcast_to(R @ V(0, 0, np.sign(zz)), q.shape))


def dunia(m):
    from engine.core import normals
    for geser in (0.0, B):
        x = sumbu(-93.5, 93.5, PETAK_X, PETAK_X / 2)
        z = sumbu(-135.0, 112.0, PETAK_Z, 0.0, (-1.55, -1.2, 1.5, 1.85))
        X, Z = np.meshgrid(x, z)
        q = np.stack((X + geser, tinggi(X, Z), Z), 2)
        m.add(q, 20, n=-normals(q, False))
    X, Z = np.meshgrid(np.linspace(C - 90, C + 90, 31), np.linspace(-120, 110, 31))
    q = np.stack((X, 0 * X, Z), 2)
    m.add(q, 20, n=-normals(q, False))
    rng = np.random.default_rng(11)
    for iz in range(-14, 6):
        for ix in range(-6, 7):
            cx, cz = ix * PETAK_X, (iz + 0.5) * PETAK_Z
            if abs(cx) > 24 - 1.6 * min(0, cz + 10) * 0.35:
                continue
            tahap = (ix * 2 + iz * 5) % 3
            if iz == 0:
                tahap = 0
            if iz > 1 and abs(ix) > 3:
                continue
            jauh = max(0, -cz - 25)
            if iz > 1:
                jauh = 14 * (iz - 1)
            sp = 0.62 + 0.012 * jauh
            gx, gz = np.meshgrid(np.arange(-4.6, 4.61, sp), np.arange(-3.6, 3.61, sp))
            c = np.stack((gx.ravel() + cx, 0 * gx.ravel(), gz.ravel() + cz), 1)
            c[:, [0, 2]] += rng.uniform(-0.2, 0.2, (len(c), 2))
            c = c[c[:, 2] > 1.95] if iz == 0 else c[c[:, 2] < -1.6] if iz == -1 else c
            if iz == 0:                         # beri ruang untuk rumpun utama dan kamera
                c = c[np.hypot(c[:, 0] - RUMPUN[0], c[:, 2] - RUMPUN[2]) > 0.55]
            h = rng.uniform(0.9, 1.1, len(c)) * (0.85, 1.4, 1.5)[tahap]
            daun(m, c, h, (MUDA, HIJAU, MASAK)[tahap], rng, 8 if jauh == 0 else 5, 0.055 + 0.0016 * jauh)
            if tahap == 2:
                bulir(m, c, h, rng, 3 if jauh == 0 else 2)
    for i, (px, pz, ph) in enumerate([(-9.5, -9, 9), (12, -18, 11), (-16.5, -27, 12), (16.5, -9, 10),
                                      (-27.5, -18, 12), (27.5, -36, 13), (-16.5, -54, 13), (16.5, -63, 14),
                                      (38, -72, 15), (-38, -63, 15), (-5.5, -90, 14), (27, -99, 15)]):
        kelapa(m, V(px, 0.1, pz), ph, i * 1.9)
    lumbung(m, V(-6.4, 0.2, -13.5), 1.25, 0.35)
    lumbung(m, V(7.4, 0.2, -18.0), 1.35, -0.3)
    lumbung(m, V(-13.0, 0.2, -36.0), 1.35, 0.4)
    lumbung(m, V(16.5, 0.2, -45.0), 1.4, -0.4)
    for gx, gz, r, h in [(-52, -190, 78, 62), (48, -215, 92, 74), (5, -235, 70, 45), (130, -200, 80, 40), (-140, -200, 80, 42),
                         (-200, -90, 80, 52), (205, -70, 85, 56), (-210, 30, 85, 48), (210, 60, 80, 50), (-120, 190, 85, 52), (10, 215, 95, 60), (130, 185, 80, 46)]:
        u = np.linspace(0, 1, 9)
        for geser in (0.0, B, C):
            m.shape(V(gx * (1 if geser == 0 else -0.9) + geser, -4, gz), r * (1 - u) ** 1.35 + 4 * u, h * u, 21, n=33)
    for i, (px, pz, ph) in enumerate([(-16.5, 27, 12), (5.5, 36, 13), (27.5, 27, 12), (-38, 18, 13), (38, 9, 13)]):
        kelapa(m, V(px, 0.1, pz), ph, i * 2.1)
        kelapa(m, V(B - px, 0.1, pz), ph, i * 2.1 + 1)
    kampung_karta(m)
    deret_warung(m)


def papan(m, t):
    miring = 0.0 if t < 9 else -0.15
    o = V(0, 0.25, -0.35)
    R = roll(miring)
    c = o + R @ V(0, 4.75, 0)
    for d in (-1, 1):
        m.rod(o + V(1.75 * d, -0.4, -0.12), o + R @ V(1.75 * d, 5.9, -0.12), 0.13, BAMBU, 0, 12)
    m.box(c + R @ V(0, 0, -0.02), (5.0, 2.24, 0.14), 3, 0, R)
    m.box(c, (4.86, 2.1, 0.16), 44, 0.7, R)
    m.box(c + R @ V(0, 0.48, 0.1), (4.56, 0.94, 0.06), 50, 0, R)
    m.box(c + R @ V(0, -0.48, 0.1), (4.56, 0.94, 0.06), 51, 0, R)


def wereng(m, o, s, yaw, t, kepak=0.0, naik=0.0):
    """Wereng besar untuk jarak dekat: badan cokelat, mata bulat, sayap krem."""
    R = rot(yaw) @ tilt(-naik)

    def P(x, y, z):
        return o + R @ (s * V(x, y, z))

    def bola(p, r, k, Q=R, garis=0.045):
        q = roundmesh(21, 13) * (s * np.asarray(r))
        pts = q @ Q.T + p
        m.add(pts, k, n=unit(q / (s * np.asarray(r)) ** 2) @ Q.T, uv=q)
        if garis:
            n = unit(q / (s * np.asarray(r)) ** 2) @ Q.T
            m.add(pts + s * garis * n, 3, n=n)

    bola(P(0, 0.33, -0.18), (0.27, 0.25, 0.62), BADAN)
    bola(P(0, 0.40, 0.42), (0.34, 0.30, 0.30), BADAN)
    for d in (-1, 1):
        bola(P(0.21 * d, 0.53, 0.60), (0.165, 0.185, 0.12), PUTIH, garis=0.03)
        bola(P(0.195 * d, 0.51, 0.705), (0.07, 0.09, 0.04), HITAM, garis=0)
        S = R @ rot(-0.12 * d - 0.75 * d * kepak) @ roll(-0.35 * d + d * kepak * 0.9 * sin(t * 95))
        bola(P(0.14 * d, 0.60, -0.02) + S @ (s * V(0.06 * d, 0, -0.55)), (0.19, 0.03, 0.66), SAYAP, S, 0.028)
        for j, z in enumerate((0.25, 0.0, -0.3)):
            lutut = P(0.46 * d, 0.36 - 0.12 * kepak, z + 0.1 * (1 - j))
            m.rod(P(0.2 * d, 0.27, z), lutut, 0.032 * s, 85, 0, 7)
            m.rod(lutut, P(0.50 * d, 0.02 - 0.16 * kepak, z + 0.2 * (1 - j)), 0.026 * s, 85, 0, 7)
        m.rod(P(0.09 * d, 0.66, 0.6), P(0.24 * d, 0.98 + 0.03 * sin(9 * t + d), 0.85), 0.022 * s, 85, 0, 6)


@lru_cache(None)
def cetakan():
    """Wereng kecil: badan 6 sisi, dua sayap."""
    b = roundmesh(7, 5).reshape(-1, 3) * V(0.3, 0.27, 0.62)
    w = np.array([[[0, 0.2, 0.1], [0.46 * d, 0.34, -0.2], [0.40 * d, 0.30, -0.95], [0.08 * d, 0.22, -0.8]] for d in (-1, 1)], float)
    return b, unit(b / V(0.3, 0.27, 0.62) ** 2), triangles(5, 7), w, np.array([0, 1, 2, 0, 2, 3], "i4")


def kawanan(m, p, s, yaw, t, fase, garis=False):
    if not len(p):
        return
    b, n, ib, w, iw = cetakan()
    c, si = np.cos(yaw), np.sin(yaw)
    O = 0 * c
    R = np.stack((np.stack((c, O, si), 1), np.stack((O, O + 1, O), 1), np.stack((-si, O, c), 1)), 1)
    put = lambda q: np.einsum("nij,nkj->nki", R, q) + p[:, None]
    S = s[:, None, None]
    N = np.einsum("nij,kj->nki", R, n)
    raw(m, put(S * b[None]), N, BADAN, ib)
    if garis:
        raw(m, put(S * (b + 0.07 * n)[None]), N, 3, ib)
    flap = 0.9 * np.sin(t * 80 + fase)[:, None]
    for d in range(2):
        q = np.repeat(w[d][None], len(p), 0)
        q[:, :, 1] += flap * np.abs(w[d][:, 0])[None]
        raw(m, put(S * q), np.broadcast_to(up, (len(p), 4, 3)), SAYAP, iw)


@lru_cache(None)
def data():
    r = np.random.default_rng(5)
    A, B = 380, 4200
    akhir = np.stack((r.uniform(-3.4, 3.4, A), r.uniform(0.75, 1.15, A), r.uniform(2.0, 5.6, A)), 1)
    dekat = r.random(A) < 0.18              # sebagian menempel di rumpun utama
    u = r.uniform(0.35, 1.0, A)
    phi = r.uniform(0, 2 * pi, A)
    akhir[dekat] = (RUMPUN + np.stack((0.34 * u**2 * np.sin(phi), 1.7 * u, 0.34 * u**2 * np.cos(phi)), 1))[dekat]
    awal = akhir + np.stack((r.uniform(2, 8, A), r.uniform(2, 6, A), r.uniform(-6, 1, A)), 1)
    return dict(akhir=akhir, awal=awal, mulai=r.uniform(4.55, 5.35, A), sA=r.uniform(0.07, 0.12, A), fA=r.uniform(0, 6, A),
                off=np.stack((r.normal(0, 5.2, B), np.abs(r.normal(0, 1.9, B)), r.normal(0, 7.5, B)), 1),
                lebar=r.uniform(0.7, 2.6, B), sB=r.uniform(0.12, 0.22, B), fB=r.uniform(0, 6, B))


def serangan(m, t):
    D = data()
    if 4.5 < t < 9.05:                          # seribu
        u = np.clip((t - D["mulai"]) / 0.62, 0, 1)
        u = u * u * (3 - 2 * u)
        ada = (t > D["mulai"])
        p = D["awal"] + (D["akhir"] - D["awal"]) * u[:, None]
        p = p + (np.sin(pi * u) * 0.5)[:, None] * np.stack((np.sin(9 * t + D["fA"]), np.cos(8 * t + D["fA"]), np.sin(7 * t + 2 * D["fA"])), 1)
        ada &= np.linalg.norm(p - m.eye, axis=1) > 1.3
        kawanan(m, p[ada], D["sA"][ada], D["fA"][ada], t * (1 if t < 6 else 0.2), D["fA"][ada], True)
    if 5.35 < t < 9.05:                         # sejuta
        maju = np.interp(t, [5.35, 5.9, 6.5, 7.3, 8.9], [22, 7, -6, -24, -84])
        buka = 1 + 0.55 * ease(6.2, 8.2, t) * D["lebar"]
        p = D["off"] * np.stack((buka, 1 + 0 * buka, 1 + 0.35 * (buka - 1)), 1) + V(0.5, 1.9 + 0.8 * ease(5.5, 6.3, t), maju)
        p = p + 0.35 * np.stack((np.sin(5 * t + D["fB"]), np.cos(6 * t + 3 * D["fB"]), np.sin(4 * t + 2 * D["fB"])), 1)
        jarak = np.linalg.norm(p - m.eye, axis=1)
        ada = (jarak > 3.0) & (p[:, 1] > 0.3)
        kawanan(m, p[ada], D["sB"][ada], pi + 0.5 * np.sin(D["fB"][ada] * 3), t, D["fB"][ada])


def busana(m, o, yaw, kepala, H, topi="caping", kain=SARUNG2, turun=0.0):
    """Sarung kotak-kotak dan tutup kepala. turun = seberapa rendah badan saat duduk."""
    R, f = rot(yaw), 1 - turun / 1.5
    dalam, o = 0.94 + 0.86 * turun, o + R @ V(0, 0, 0.20 * turun)
    bentuk(m, o + up * 0.42 * f, [0.01, 0.475, 0.48, 0.47, 0.46, 0.455, 0.30], np.array([0, 0, 0.12, 0.5, 0.9, 1.13, 1.15]) * f,
           kain, R, depth=dalam, garis=0.028)
    bentuk(m, o + up * (1.5 - turun), [0.40, 0.48, 0.488, 0.475, 0.36], [0, 0.015, 0.09, 0.16, 0.18], kain, R, depth=dalam, garis=0.024)
    if topi == "peci":
        bentuk(m, kepala, [0.488, 0.49, 0.475, 0.44, 0.40, 0.01], [0.235, 0.245, 0.36, 0.62, 0.66, 0.67], HITAM, H, depth=0.95)
        for d in (-1, 1):
            for j in range(4):
                u = j / 3
                m.ball(kepala + H @ V(d * (0.045 + 0.17 * u), -0.088 - 0.016 * u + 0.05 * u**3, 0.492 - 0.075 * u),
                       (0.05 - 0.02 * u, 0.027 - 0.01 * u, 0.03), HITAM, R=H, n=12, m=8)
    if topi == "tua":                            # Pak Karta: kumis putih dan handuk di leher
        for d in (-1, 1):
            for j in range(4):
                u = j / 3
                m.ball(kepala + H @ V(d * (0.05 + 0.17 * u), -0.10 - 0.05 * u * u, 0.492 - 0.08 * u), (0.06 - 0.02 * u, 0.042 - 0.014 * u, 0.035), PUTIH, R=H, n=12, m=8)
        bentuk(m, kepala + H @ V(0, -0.63, 0), [0.30, 0.40, 0.42, 0.39, 0.30], [0, 0.02, 0.09, 0.16, 0.18], PUTIH, H, depth=0.92, garis=0.026)
    if topi == "ikat":                           # rambut hitam dengan ikat kepala oranye
        bentuk(m, kepala, [0.50, 0.525, 0.515, 0.42, 0.22, 0.01], [0.12, 0.15, 0.27, 0.45, 0.56, 0.59], HITAM, H, garis=0.028)
        bentuk(m, kepala, [0.50, 0.545, 0.545, 0.50], [0.15, 0.16, 0.27, 0.28], ORANYE, H, garis=0.02)
    if topi in ("caping", "tua"):
        bentuk(m, kepala, [0.01, 0.88, 0.90, 0.5, 0.2, 0.02], [0.17, 0.13, 0.17, 0.45, 0.66, 0.74], ATAP, H, 37)
    if topi == "sanggul":
        q = roundmesh(23, 15) * 0.27
        p = q @ H.T + kepala + H @ V(0, 0.33, -0.46)
        m.add(p, HITAM, uv=q)
        bingkai(m, p, 0.03)
        for d in (-1, 1):
            m.ball(kepala + H @ V(0.525 * d, -0.13, 0.02), 0.05, 48, R=H, n=10, m=7)


def orang(m, t):
    if t < 9.0:
        if t > 7.2:
            return
        tunjuk = ease(0.55, 1.05, t) * (1 - ease(3.2, 3.8, t))
        kaget = t > 5.45
        o, yaw = V(1.72, 0.3, 0.75), -0.22
        tangan = lerp(o + V(-0.52, 1.45, 0.25), o + V(-0.88, 3.42 + 0.05 * sin(11 * t), 0.15), tunjuk)
        kanan = o + V(0.62, 1.95, 0.32)
        h, H = pose(m, t, juragan, o, yaw=yaw, turn=lerp(0.05, -0.5, tunjuk * ease(1.4, 1.9, t)) + 0.1 * sin(2 * t),
                    nod=-0.05 - 0.13 * tunjuk - 0.2 * kaget, hands=[tangan, kanan], bob=0.03 * sin(7 * t) * tunjuk,
                    expression="surprised" if kaget else "blink" if 2.02 < t < 2.14 else "smile")
        busana(m, o, yaw, h, H, "peci", SARUNG)
        o2 = V(-1.5, 0.3, 0.35)
        sorak = ease(1.5, 1.9, t) * (1 - ease(3.0, 3.5, t))
        g = [o2 + V((0.55 + 0.45 * sorak) * d, 1.5 + (1.95 + 0.12 * sin(13 * t + d)) * sorak, 0.3) for d in (-1, 1)]
        h, H = pose(m, t + 1, tani, o2, yaw=0.3, turn=0.25, nod=-0.08 * sorak, hands=g, bob=0.05 * abs(sin(8 * t)) * sorak,
                    expression="surprised" if kaget else "smile")
        busana(m, o2, 0.3, h, H)
        return
    u = t - 9.0
    o, yaw = V(1.0, 0.3, 1.05), -0.1
    getar = 0.012 * sin(46 * t)
    pipi = [o + V(d * 0.6 + getar, 2.72, 0.42) for d in (-1, 1)]
    h, H = pose(m, t, juragan, o, yaw=yaw, turn=0.32 * sin(3.1 * u) * ease(0, 0.3, u), nod=0.05,
                hands=pipi, bob=-0.05 + getar, expression="blink" if 0.98 < u < 1.08 else "surprised")
    busana(m, o, yaw, h, H, "peci", SARUNG)
    mendarat = ease(0.25, 0.85, u)              # satu wereng kenyang hinggap di peci
    atas = h + H @ V(0, 0.675, 0.0)
    p = lerp(atas + V(-2.2, 1.0, 0.8), atas, mendarat) + up * 0.45 * sin(pi * mendarat)
    wereng(m, p, 0.3, lerp(1.2, 0.35, mendarat), t, 1 - ease(0.9, 1, mendarat))


def tumbuh_padi(m, t):
    rng = np.random.default_rng(3)
    ayun = 0.05 * sin(2.6 * t) + 0.05 * ease(4.0, 4.12, t) * np.exp(-2.5 * max(0, t - 4.1)) * sin(22 * t)
    daun(m, RUMPUN[None], np.array([1.72]), HIJAU, rng, 17, 0.06, ayun)
    bulir(m, RUMPUN[None], np.array([1.5]), rng, 4)
    # Tangkai utama tepat di bawah titik hinggap.
    puncak = HINGGAP + V(ayun, 0.045, 0)
    m.rod(RUMPUN, lerp(RUMPUN, puncak, 0.6) + V(0, 0, -0.05), 0.035, HIJAU, 0, 8)
    m.rod(lerp(RUMPUN, puncak, 0.6) + V(0, 0, -0.05), puncak, 0.03, HIJAU, 0, 8)
    if 3.1 < t:
        s = ease(3.2, 4.12, t)
        p = lerp(HINGGAP + V(1.5, 1.35, -1.2), HINGGAP + V(ayun, 0, 0), s)
        p = p + (1 - s) * V(0.16 * sin(15 * t), 0.2 * sin(11 * t), 0)
        wereng(m, p, 0.38, 0.8 - 0.55 * sin(2.2 * (t - 4.1)) * ease(4.1, 4.4, t), t, 1 - ease(4.0, 4.14, t))
    serangan(m, t)


# ---------------------------------------------------------------- tulisan papan
KATA = ("LIBUR", "WARUNG", "PRASMANAN 24 JAM")
JARAK = "     "
TEKS = JARAK.join(KATA)


@lru_cache(None)
def letak(kata):
    """Potongan tekstur huruf mesin (2048 x 180) untuk satu kata: tengah, setengah lebar, setengah tinggi."""
    f = _font(144)
    ukuran = 144
    if f.getlength(TEKS) > 2048:
        ukuran = int(144 * 2048 / f.getlength(TEKS))
        f = _font(ukuran)
    kiri = 1024 - f.getlength(TEKS) / 2 + f.getlength(TEKS[: TEKS.index(kata)])
    L = f.getlength(kata)
    return (kiri + L / 2) / 2048 - 0.5, (L / 2 + 26) / 2048, ukuran * 0.60 / 180


def papan_teks(m, c, tinggi_papan, kata, R=np.eye(3), tebal=0.14):
    """Papan nama satu kata, huruf krem di atas biru tua."""
    zc, hz, hy = letak(kata)
    w = tinggi_papan * (hz * 2048) / (hy * 180)
    m.box(c, (w + 0.34, tinggi_papan + 0.34, tebal), 3, 0, R)
    m.box(c + R @ V(0, 0, 0.02), (w + 0.22, tinggi_papan + 0.22, tebal), 44, 0.6, R)
    q = np.array([[[sx * w / 2, sy * tinggi_papan / 2, tebal / 2 + 0.05] for sx in (-1, 1)] for sy in (-1, 1)])
    uv = np.array([[[0, sy * hy + 0.033, zc + sx * hz] for sx in (-1, 1)] for sy in (-1, 1)])
    m.add(q @ R.T + c, 37, uv=uv, n=np.broadcast_to(R @ V(0, 0, 1), q.shape))
    return w


# ---------------------------------------------------------------- latar tambahan
def jerami_tumpuk(m, o, s):
    bentuk(m, o, s * V(0.9, 1.05, 1.0, 0.7, 0.3, 0.02), s * V(0, 0.3, 0.9, 1.5, 2.0, 2.15), ATAP, n=25, garis=0.03)
    m.rod(o + up * 2.0 * s, o + up * 2.6 * s, 0.05, BAMBU, 0, 7)


def bebek(m, o, yaw):
    R = rot(yaw)
    for r, p, k in [((0.2, 0.17, 0.3), V(0, 0.24, 0), PUTIH), ((0.12, 0.13, 0.13), V(0, 0.55, 0.22), PUTIH), ((0.07, 0.03, 0.1), V(0, 0.53, 0.38), ORANYE)]:
        q = roundmesh(13, 9) * np.array(r)
        pts = q @ R.T + o + R @ p
        n = unit(q / np.array(r) ** 2) @ R.T
        m.add(pts, k, n=n, uv=q)
        m.add(pts + 0.022 * n, 3, n=n)
    m.rod(o + R @ V(0, 0.3, 0.16), o + R @ V(0, 0.52, 0.22), 0.08, PUTIH, 0, 8)


def kampung_karta(m):
    rng = np.random.default_rng(23)
    for iz in range(-12, 6):                     # tunggul jerami, sawah kosong
        for ix in range(-4, 5):
            if abs(ix) * 11 > 24 - 0.5 * min(0, iz * 9 + 10):
                continue
            sp = 0.95 + 0.012 * max(0, -iz * 9 - 20)
            gx, gz = np.meshgrid(np.arange(-4.5, 4.51, sp), np.arange(-3.5, 3.51, sp))
            c = np.stack((gx.ravel() + ix * 11 + B, 0 * gx.ravel(), gz.ravel() + (iz + 0.5) * 9), 1)
            c[:, [0, 2]] += rng.uniform(-0.15, 0.15, (len(c), 2))
            c = c[c[:, 2] > 1.95] if iz == 0 else c[c[:, 2] < -1.6] if iz == -1 else c
            daun(m, c, rng.uniform(0.22, 0.42, len(c)), JERAMI, rng, 5, 0.05 + 0.001 * max(0, -iz * 9 - 20))
    for x, z, s in [(-7.5, -7, 1.1), (6.6, -12, 1.3), (-3.6, -21, 1.3), (12, -25, 1.4), (-14, -30, 1.5), (3, -40, 1.6)]:
        jerami_tumpuk(m, V(B + x, 0, z), s)
    for i, (px, pz, ph) in enumerate([(-9.5, -15, 10), (10, -8.9, 9), (17, -30, 12), (-20, -36, 13), (-28, -18, 12), (28, -45, 14), (6, -72, 14)]):
        kelapa(m, V(B + px, 0.1, pz), ph, i * 2.3 + 1)
    lumbung(m, V(B - 8.5, 0.2, -24), 1.3, 0.3)
    lumbung(m, V(B + 9.5, 0.2, -31), 1.3, -0.4)
    for x, z, a in [(-3.3, -4.6, 0.8), (-2.7, -5.3, 1.1), (3.5, -6.3, -0.9), (13.4, -4.4, -0.7), (14.1, -5.0, -0.5)]:
        bebek(m, V(B + x, 0, z), a)


WARUNG_X = (-3.72, 0.0, 3.72)


def deret_warung(m):
    for i, x in enumerate(WARUNG_X):
        o = V(C + x, 0, 0)
        m.box(o + V(0, 1.75, -1.9), (3.5, 3.5, 0.2), 47, 0.25 + 0.3 * i)       # dinding belakang
        for d in (-1, 1):
            m.box(o + V(1.72 * d, 1.75, -0.95), (0.16, 3.5, 2.0), 44, 0.35)
            m.rod(o + V(1.66 * d, 0, 1.05), o + V(1.66 * d, 3.35, 1.05), 0.08, BAMBU, 0, 9)
        m.box(o + V(0, 0.62, 0.05), (3.45, 1.24, 0.5), 44, 0.62)                # meja saji
        m.box(o + V(0, 1.28, 0.1), (3.6, 0.1, 0.75), 44, 0.95)
        for j in range(9):                                                     # atap kain belang
            m.box(o + V((j - 4) * 0.41, 3.52, 0.45), (0.41, 0.1, 2.0), 36, j % 2, tilt(0.22))
            m.ball(o + V((j - 4) * 0.41, 3.24, 1.42), (0.205, 0.2, 0.07), 36, j % 2, n=10, m=6)
        papan_teks(m, o + V(0, 4.45, 0.35), 0.72, "WARUNG")
        for j in range(4):                                                     # toples dan piring
            m.ball(o + V(-1.2 + 0.36 * j, 1.5, 0.0), (0.14, 0.18, 0.14), (48, ORANYE, 32, 48)[j], n=12, m=8)
        for z in (3.4,):                                                       # bangku panjang di depan
            m.box(o + V(0, 0.62, z), (2.9, 0.12, 0.5), 44, 0.8)
            for d in (-1, 1):
                m.box(o + V(1.2 * d, 0.3, z), (0.12, 0.6, 0.4), 44, 0.3)
    for x, z in ((-2.5, 8.6), (2.6, 8.0)):                                     # meja makan di depan
        o = V(C + x, 0, z)
        m.box(o + V(0, 0.95, 0), (2.7, 0.14, 1.2), 44, 0.85)
        for d in (-1, 1):
            for e in (-1, 1):
                m.box(o + V(1.15 * d, 0.47, 0.45 * e), (0.14, 0.94, 0.14), 44, 0.3)
        for j in range(3):
            c = o + V(0.8 * (j - 1), 1.02, 0.12 * (-1) ** j)
            m.shape(c, [0.01, 0.16, 0.30, 0.32, 0.01], [0, 0, 0.16, 0.2, 0.16], (LOGAM, 32, LOGAM)[j], n=25)
            m.ball(c + V(0, 0.18, 0), (0.25, 0.15, 0.25), (PUTIH, ORANYE, PUTIH)[j], n=17, m=9)
    for x, z, a in ((-0.3, 7.2, 0.7), (0.5, 9.4, -0.8), (-3.9, 11.0, 0.9), (4.0, 10.8, -0.5)):
        bebek(m, V(C + x, 0, z), a)
    for i, (px, pz, ph) in enumerate([(-8.4, -4, 9), (8.6, -5, 10), (-2, -9, 12), (3.4, -13, 13), (-14, -14, 13), (15, -18, 13)]):
        kelapa(m, V(C + px, 0, pz), ph, i * 1.7)


# ---------------------------------------------------------------- benda dan gerak
def cangkul(m, tangan, arah):
    a = unit(arah)
    ujung = tangan + a * 1.55
    m.rod(tangan - a * 0.75, ujung, 0.05, BAMBU, 0, 8)
    m.rod(tangan - a * 0.77, ujung + a * 0.02, 0.075, 3, 0, 8)
    A = align(a)
    m.box(ujung + A @ V(0, -0.05, 0.22), (0.42, 0.07, 0.55), LOGAM, 0, A)


def panci(m, o, R=np.eye(3), nasi=0.0):
    bentuk(m, o, [0.01, 0.42, 0.47, 0.48, 0.50, 0.45, 0.43, 0.40, 0.01], [0, 0, 0.07, 0.5, 0.53, 0.53, 0.45, 0.09, 0.07], LOGAM, R, 33, garis=0)
    bentuk(m, o, [0.43, 0.475, 0.485, 0.505], [-0.01, 0.07, 0.5, 0.54], LOGAM, R, 33, garis=0.03)
    for d in (-1, 1):
        m.ball(o + R @ V(0.54 * d, 0.40, 0), (0.12, 0.05, 0.11), HITAM, R=R, n=12, m=7)
    if nasi > 0:
        q = roundmesh(27, 17) * V(0.44, 0.42 * nasi, 0.44)
        q = q * (1 + 0.035 * np.sin(23 * q[:, :, :1]) * np.sin(21 * q[:, :, 2:]))
        p = q @ R.T + o + R @ V(0, 0.42, 0)
        bingkai(m, p, 0.025)
        m.add(p, PUTIH, uv=q)


def piala(m, o, R=np.eye(3)):
    bentuk(m, o, [0.01, 0.30, 0.30, 0.09, 0.08, 0.22, 0.40, 0.44, 0.47, 0.40, 0.01], [0, 0, 0.12, 0.2, 0.42, 0.55, 0.8, 1.15, 1.2, 1.2, 1.0], 48, R, 33, garis=0.03)
    for d in (-1, 1):
        a = np.linspace(-1.2, 1.2, 9)
        t = [o + R @ V(d * (0.40 + 0.26 * cos(x)), 0.86 + 0.26 * sin(x), 0) for x in a]
        for p, q in zip(t, t[1:]):
            m.rod(p, q, 0.05, 48, 0, 8)
    rng = np.random.default_rng(9)
    tengah = (o + R @ V(0, 1.05, 0))[None]
    daun(m, tengah, np.array([0.55]), MASAK, rng, 7, 0.04)
    bulir(m, tengah, np.array([0.62]), rng, 7)


def orang_umum(m, T, spec, o, yaw=0.0, topi="caping", kain=SARUNG2, duduk=0.0, tangan=None, **a):
    """Tokoh berdiri atau duduk; tangan dalam koordinat tokoh."""
    A = rot(yaw)
    h = None if tangan is None else [None if q is None else o + A @ V(*q) for q in tangan]
    a.setdefault("bob", 0.0)
    a["bob"] -= duduk
    k, H = pose(m, T, spec, o, yaw=yaw, hands=h, **a)
    busana(m, o, yaw, k, H, topi, kain, duduk)
    return k, H


def berjalan(m, T, spec, p0, p1, t0, t1, akhir, topi, kain, tangan=None, langkah=0.62, **a):
    """Berjalan dari p0 ke p1 lalu menghadap yaw akhir."""
    d = p1 - p0
    L = np.linalg.norm(d)
    yaw0 = float(np.arctan2(d[0], d[2]))
    n = max(2, round(L / langkah))
    u = min(1.0, max(0.0, (T - t0) / (t1 - t0)))
    if u >= 1:
        yaw = yaw0 + ((akhir - yaw0 + pi) % (2 * pi) - pi) * ease(t1, t1 + 0.35, T)
        return orang_umum(m, T, spec, p1, yaw, topi, kain, tangan=tangan, **a)
    A = rot(yaw0)
    f = u * n
    feet = steps(f, lambda j, s: p0 + A @ V(0.17 * s, 0, (j + 0.5) * L / n))
    a["bob"] = a.get("bob", 0) + 0.06 * sin(f * pi) ** 2
    o = p0 + d * u
    h = None if tangan is None else [o + A @ V(*q) for q in tangan]
    k, H = pose(m, T, spec, o, yaw=yaw0, feet=feet, hands=h, bank=0.05 * cos(f * pi), **a)
    busana(m, o, yaw0, k, H, topi, kain)
    return k, H


def bangku(m, o, w):
    m.box(o + V(0, 0.62, 0), (w, 0.12, 0.62), 44, 0.8)
    for d in (-1, 1):
        m.box(o + V((w / 2 - 0.2) * d, 0.3, 0), (0.14, 0.6, 0.5), 44, 0.3)


def papan_libur(m, x, naik=0.0):
    o = V(x, 0.25 + naik, -0.45)
    for d in (-1, 1):
        m.rod(o + V(1.35 * d, -0.4, -0.12), o + V(1.35 * d, 5.35, -0.12), 0.12, BAMBU, 0, 12)
    papan_teks(m, o + V(0, 4.55, 0), 1.3, "LIBUR")


# ---------------------------------------------------------------- adegan
def ikat_padi(m, p, h=1.1, k=MASAK, nb=14):
    rng = np.random.default_rng(6)
    daun(m, p[None], np.array([h]), k, rng, nb, 0.05)
    if k == MASAK:
        bulir(m, p[None], np.array([h * 0.95]), rng, 9)


def a_subur(m, T):
    """Sawah kuning siap panen dan air pancuran, sebelum semuanya berhenti."""
    x = -11.0
    angkat = ease(0.35, 0.8, T)
    o, yaw = V(x + 0.75, 0.3, 0.75), -0.15
    tg = V(-0.62, 2.0 + 0.85 * angkat + 0.06 * sin(7 * T), 0.5)
    orang_umum(m, T, karta, o, yaw, "tua", SARUNG3, tangan=[tuple(tg), (0.6, 1.95, 0.35)], bob=0.05 * abs(sin(6 * T)), turn=-0.12 + 0.2 * ease(1.2, 1.6, T), nod=-0.08,
               expression="blink" if 1.75 < T < 1.87 else "smile")
    ikat_padi(m, o + rot(yaw) @ (tg + V(0, -0.35, 0.05)), 1.35)
    for i, (dx, z, spec, topi) in enumerate([(-2.3, -3.0, tani, "caping"), (3.1, -4.6, warga1, "ikat"), (-0.7, -6.4, warga2, "caping")]):
        u = 0.5 + 0.5 * sin(6.5 * T + 2 * i)
        q = V(x + dx, 0, z)
        orang_umum(m, T + i, spec, q, 0.2 - 0.1 * dx, topi, tangan=[(-0.5, 1.6 + 0.9 * u, 0.6), (0.5, 1.7 + 0.3 * u, 0.6)], lean=0.1 * (1 - u), expression="smile")
        ikat_padi(m, q + V(-0.5, 1.35 + 0.9 * u, 0.7), 0.9)
    # pancuran bambu mengalir ke petak depan
    a, b = V(x - 2.9, 1.75, 1.6), V(x - 1.75, 1.5, 2.2)
    m.rod(a, b, 0.17, BAMBU, 0, 14)
    m.rod(a + V(0.35, -2, 0.1), a + V(0.35, 0.0, 0.1), 0.08, BAMBU, 0, 8)
    v = unit(V(1.15, 0, 0.6))
    t = np.linspace(0, 1, 9)
    pts = [b + v * 0.75 * u + V(0, -1.4 * u * u - 0.02, 0) for u in t]
    for j, (q, r) in enumerate(zip(pts, pts[1:])):
        m.rod(q, r + (r - q) * 0.15, 0.10 + 0.008 * sin(24 * T - 1.9 * j) + 0.006 * j, AIR, 0, 10)
    for j in range(7):
        f = (2.6 * T + j / 7) % 1
        m.ball(pts[-1] + V(0.45 * f * cos(2.4 * j), 0.55 * f - 0.9 * f * f + 0.05, 0.4 * f * sin(2.4 * j)), 0.07 * (1 - 0.6 * f), AIR, n=9, m=6)


def a_libur(m, T):
    """Semua berhenti bekerja bersamaan pada kata 'Serentak'."""
    j = T - 3.98                                # papan jatuh dari langit pada kata 'berhenti'
    papan_libur(m, B, max(0.0, 11 * -j * 3.2) if j < 0 else 0.45 * np.exp(-5 * j) * abs(sin(11 * j)))
    kaget = 3.9 < T < 4.75
    henti = ease(3.9, 4.1, T)
    jatuh = ease(5.72, 5.95, T)
    mental = 0.12 * np.exp(-6 * max(0, T - 5.95)) * abs(sin(14 * (T - 5.95))) if T > 5.95 else 0
    ayun = (0.5 + 0.5 * sin(4.4 * T)) * (1 - henti)
    o = V(B + 1.15, 0.3, 0.85)
    h, H = orang_umum(m, T, karta, o, -0.2, "tua", SARUNG3, tangan=[(-0.55, 1.5 + 1.1 * ease(4.5, 4.9, T), 0.35), (0.62, 1.95, 0.32)],
                      turn=0.12 * sin(1.3 * T), nod=-0.06, expression="blink" if 1.9 < T < 2.02 or T > 5.95 and T < 6.2 else "smile")
    cangkul(m, o + V(0.60, 1.95, 0.40), V(0.12, 1, 0.05))
    for i, (x, z, spec, yaw) in enumerate([(-1.55, 0.55, tani, 0.35), (-3.0, -4.2, warga1, 0.5), (0.1, -5.2, warga2, -0.2),
                                           (3.1, -4.6, warga1, -0.6), (-2.0, -9.6, warga2, 0.3), (1.9, -10.6, tani, -0.3), (4.9, -11.5, warga2, -0.5), (-5.2, -11.2, tani, 0.6)]):
        q = V(B + x, 0.3 if z > -1 else 0.0, z)
        g = (0.5 + 0.5 * sin(4.4 * T + 1.7 * i)) * (1 - henti) * (0.42 if i == 0 else 1)
        lepas = ease(4.85, 5.1, T)
        y = lerp(1.35 + 1.5 * g, 1.55, henti)
        orang_umum(m, T + i, spec, q, yaw, duduk=0.92 * jatuh - mental, tangan=[(-0.32, y, 0.62), (0.32, y + 0.1, 0.62)] if lepas < 0.5 else
                   [(-0.62, 1.0, 0.45), (0.62, 1.0, 0.45)] if jatuh > 0.5 else [(-0.6, 1.4, 0.2), (0.6, 1.4, 0.2)],
                   lean=0.10 * (1 - g) * (1 - henti), bob=0.35 * sin(pi * ease(3.98, 4.3, T)), topi="ikat" if spec is warga1 else "caping",
                   kain=SARUNG if spec is warga2 else SARUNG2, expression="surprised" if kaget else "smile")
        A = rot(yaw)
        if lepas < 0.02:
            cangkul(m, q + A @ V(0.0, y + 0.05, 0.66), A @ V(-0.35 if i == 0 else 0.0, -0.55 + 1.35 * g, 0.85))
        else:                                    # cangkul rebah
            cangkul(m, q + A @ V(0.75, lerp(1.5, 0.12, lepas), 0.5), A @ V(0.15, lerp(-0.4, 0.0, lepas), 1))


def a_piala(m, T):
    x = 11.0
    tarik = 0.32 * sin(5.2 * T) * ease(7.4, 8.2, T)
    pus = V(x + tarik, 1.55 + 0.05 * sin(10 * T), 1.0)
    piala(m, pus, roll(-0.45 * tarik))
    for d, spec, topi, kain in ((-1, karta, "tua", SARUNG3), (1, juragan, "peci", SARUNG)):
        o = V(x + 1.32 * d + 0.45 * tarik, 0.3, 0.7)
        yaw = -d * 1.05
        A = rot(yaw)
        g = [A.T @ (pus + V(0.62 * d, 0.72 + 0.12 * s, 0.10 * s) - o) for s in (-1, 1)]
        orang_umum(m, T, spec, o, yaw, topi, kain, tangan=[tuple(q) for q in g], lean=-0.05 - 0.04 * d * sin(5.2 * T), turn=0.35 * d, nod=0.04,
                   expression="determined" if sin(5.2 * T) * d > -0.2 else "squint")


def bicara(T):
    """Mulut membuka per suku kata; mata tetap sama supaya tidak berkedip-kedip."""
    suku = ((14.06, 14.18, 2), (14.18, 14.36, 2), (14.36, 14.58, 2), (14.58, 14.95, 2), (15.38, 15.85, 2))
    for a, b, n in suku:
        if a <= T < b:
            return "surprised" if ((T - a) / (b - a) * n) % 1 < 0.6 else "sad"
    return "sad"


def a_panci(m, T):
    x = B + 11.0
    o = V(x + 1.15, 0.3, 0.7)
    cabut, bungkuk = ease(17.75, 18.1, T), ease(17.2, 17.6, T) * (1 - ease(17.8, 18.2, T))
    tegak = V(-0.55, 0.95 + 0.75 * (1 - bungkuk) + 1.9 * cabut, 0.55)
    orang_umum(m, T, karta, o, -0.35, "tua", SARUNG3, tangan=[tuple(tegak), (0.6, 1.5, 0.2)], duduk=0.42 * bungkuk,
               turn=lerp(-0.45, 0.2, ease(16.05, 16.4, T)) if T < 17.2 else 0.05, nod=0.16 * bungkuk - 0.05,
               expression="blink" if 16.9 < T < 17.05 else "smile")
    akar = o + rot(-0.35) @ V(-0.62, 0, 0.62)
    rng = np.random.default_rng(4)
    p = akar if cabut <= 0 else o + rot(-0.35) @ (tegak + V(-0.02, -0.55, 0.05))
    daun(m, p[None], np.array([1.0]), JERAMI, rng, 13, 0.045, 0.04 * sin(9 * T))
    if m.shot == "panci":
        balik = ease(13.55, 13.95, T) * (1 - ease(15.0, 15.4, T))
        kesal = T > 13.9
        q = V(x - 1.25, 0.3, 0.85)
        tg = [(-0.46, 1.95 - 0.30 * balik, 0.62), (0.46, 1.95 - 0.30 * balik, 0.62)]
        k, H = berjalan(m, T, lurah, V(x - 5.6, 0.3, 0.75), q, 11.6, 13.3, 0.55, "sanggul", SARUNG, tangan=tg,
                        turn=0.25 if T > 13.4 else 0, nod=0.05 * sin(13 * T) * (14.0 < T < 15.9), expression=bicara(T) if kesal else "neutral")
        u = min(1, max(0, (T - 11.6) / 1.7))
        pos = lerp(V(x - 5.6, 0.3, 0.75), q, u)
        yaw = pi / 2 + (0.55 - pi / 2) * ease(13.3, 13.65, T)
        A = rot(yaw)
        R = A @ tilt(1.35 * balik)
        panci(m, pos + A @ V(0, 1.62 - 0.12 * balik, 0.72 + 0.12 * balik), R)
        if 15.45 < T < 16.6:                    # segumpal lumpur jatuh dari tangan
            j = T - 15.45
            m.ball(pos + A @ V(0.1, max(0.12, 1.7 - 4.6 * j * j), 1.15), (0.17, 0.15 if j < 0.55 else 0.05, 0.17), BADAN, n=14, m=9)


def a_tertawa(m, T):
    for d, spec, topi, kain, yaw in ((-1, tani, "caping", SARUNG2, 0.5), (1, juragan, "peci", SARUNG, -0.4)):
        f = 10.5 * T + 0.9 * d
        ayun = sin(0.5 * f)
        o = V(1.05 * d, 0.3, 0.8)
        tepuk = 0.5 + 0.5 * sin(f)
        orang_umum(m, T + d, spec, o, yaw + 0.12 * ayun, topi, kain, bob=0.13 * abs(sin(f)) - 0.05, nod=-0.12 - 0.2 * abs(ayun), lean=0.14 * ayun - 0.04, bank=0.09 * sin(0.5 * f + 1),
                   tangan=[(-0.35, 1.72, 0.45), (0.42, 1.35 + 0.45 * tepuk, 0.5)] if d < 0 else [(-1.05, 2.3 + 0.35 * tepuk, 0.45), (0.33, 1.68, 0.46)],
                   turn=0.18 * ayun, expression="squint")


def a_tanam(m, T):
    """Barisan petani menanam tanpa henti."""
    for i, (x, z, spec, topi) in enumerate([(-20.0, -2.7, warga1, "ikat"), (-21.7, -2.9, tani, "caping"), (-23.4, -3.1, warga2, "caping"), (-20.9, -5.6, warga2, "caping"), (-22.6, -5.8, warga1, "ikat")]):
        u = abs(sin(9 * T + 0.5 * i))
        q = V(x - 0.35 * (T - 20.4), 0, z)
        orang_umum(m, T + i, spec, q, 0.1, topi, SARUNG if spec is warga2 else SARUNG2, duduk=0.42 * (1 - u), lean=0.2 * (1 - u), nod=0.12, tangan=[(-0.4, 1.35, 0.65), (0.3, 0.5 + 1.0 * u, 0.85)], expression="smile")
        ikat_padi(m, q + rot(0.1) @ V(0.3, 0.45 + 1.0 * u, 0.9), 0.55, MUDA, 6)


def a_petak(m, T):
    # Panen di petak kuning, tanam di petak sebelahnya.
    s = 0.5 + 0.5 * sin(7 * T)
    o = V(-10.4, 0.0, -2.6)
    orang_umum(m, T, tani, o, 0.1, tangan=[(-0.5, 1.75 + 0.2 * s, 0.75), (0.55, 2.2 - 0.3 * s, 0.6)], lean=0.08, expression="smile")
    rng = np.random.default_rng(6)
    ikat = o + rot(0.1) @ V(-0.5, 1.45 + 0.2 * s, 0.85)
    daun(m, ikat[None], np.array([1.1]), MASAK, rng, 14, 0.05)
    bulir(m, ikat[None], np.array([1.05]), rng, 9)
    for i, (x, z) in enumerate([(-20.6, -2.6), (-23.2, -3.4)] if T < 24.45 else []):
        u = 0.5 + 0.5 * sin(6 * T + 2 * i)
        orang_umum(m, T + i, (warga1, warga2)[i], V(x, 0.0, z), 0.25, ("ikat", "caping")[i], duduk=0.35, lean=0.16, tangan=[(-0.45, 1.3, 0.7), (0.3, 0.75 + 0.7 * u, 0.85)], nod=0.15, expression="smile")
        p = V(x, 0, z) + rot(0.25) @ V(0.3, 0.7 + 0.7 * u, 0.9)
        daun(m, p[None], np.array([0.55]), MUDA, rng, 6, 0.04)


@lru_cache(None)
def karung():
    r = np.random.default_rng(8)
    d = []
    for lap in range(5):
        for j in range(6 - lap):
            d.append((-3.0 + 1.0 * j + 0.5 * lap + r.uniform(-0.08, 0.08), 0.42 + 0.72 * lap, r.uniform(-0.15, 0.15), r.uniform(-0.3, 0.3)))
    return d


def a_lumbung(m, T):
    dasar = V(-6.4, 0.2, -13.5)
    R = rot(0.35)
    for i, (x, y, z, a) in enumerate(karung()):
        mulai = 26.15 + 0.045 * i if i < 11 else 27.05 + 0.04 * (i - 11)
        if T < mulai:
            continue
        j = T - mulai
        jt = max(0.0, 2.6 - 13 * j * j) if j < 0.45 else 0.0
        pipih = 1 - 0.22 * np.exp(-9 * max(0, j - 0.44)) * (j > 0.44)
        p = dasar + R @ V(x + 0.3, y + jt + 0.75, 3.9 + z)
        q = roundmesh(17, 11) * V(0.55, 0.42 * pipih, 0.42)
        A = R @ rot(a)
        n = unit(q / V(0.55, 0.42, 0.42) ** 2) @ A.T
        m.add(q @ A.T + p, KARUNG, n=n, uv=q)
        m.add(q @ A.T + p + 0.03 * n, 3, n=n)
        m.ball(p + A @ V(0.56, 0.05, 0), (0.12, 0.14, 0.12), KARUNG, R=A, n=10, m=7)
    orang_umum(m, T, juragan, dasar + R @ V(1.35, 0.1, 5.6), 0.0, "peci", SARUNG, tangan=[(-0.9, 2.35 + 0.1 * sin(12 * T), 0.35), (0.9, 2.35 - 0.1 * sin(12 * T), 0.35)],
               bob=0.08 * abs(sin(9 * T)), nod=-0.08, expression="smile")


def a_kokbisa(m, T):
    o = V(B, 0.3, 0.8)
    geleng = 0.22 * sin(9 * (T - 38.5)) * ease(38.4, 38.6, T) * (1 - ease(39.0, 39.3, T))
    orang_umum(m, T, lurah, o, 0.0, "sanggul", SARUNG, tangan=[(-0.50, 1.62, 0.6), (0.50, 1.62, 0.6)], turn=geleng, nod=0.03, bob=0.05 * ease(38.45, 38.6, T), expression="surprised")
    panci(m, o + V(0, 1.28, 0.68))


def tirai(m, i, tutup):
    """Pintu gulung satu warung, 0 buka dan 1 tutup."""
    o = V(C + WARUNG_X[i], 0, 0)
    if tutup < 1:
        m.box(o + V(0, 2.3, -1.75), (3.1, 1.85, 0.08), 46)
    n = 9
    for j in range(n):
        y = 3.28 - (j + 0.5) * 0.215 * max(0.12, tutup)
        m.box(o + V(0, y, 0.42), (3.28, 0.2 * max(0.2, tutup), 0.09), PAPAN, j % 2)
    m.box(o + V(0, 3.28 - n * 0.215 * max(0.12, tutup), 0.45), (3.3, 0.08, 0.12), HITAM)


TAMU = ((tani, "caping", SARUNG2), (warga1, "ikat", SARUNG), (warga2, "caping", SARUNG2))


def mangkuk(m, p, isi):
    m.shape(p, [0.01, 0.14, 0.27, 0.29, 0.25, 0.01], [0, 0, 0.17, 0.21, 0.19, 0.12], LOGAM, n=25)
    if isi > 0.05:
        m.ball(p + V(0, 0.18, 0), (0.23, 0.17 * isi, 0.23), PUTIH, n=17, m=9)


def tamu_duduk(m, T, i, x, rupa="blink", bangun=0.0, isi=1.0, makan=True, turn=0.0):
    """Duduk di bangku menghadap penonton sambil makan."""
    spec, topi, kain = TAMU[i]
    u = (0.5 + 0.5 * sin(9 * T + 2 * i)) * makan
    o = V(C + x, 0, 3.62 + 0.68 * bangun)
    orang_umum(m, T + i, spec, o, 0.0, topi, kain, duduk=0.72 * (1 - bangun), tangan=[(-0.2, 1.42 + 0.72 * bangun, 0.72), (0.26, 1.5 + 0.55 * u, 0.72)], nod=0.08 * u, turn=turn,
               expression="neutral" if makan and u > 0.75 else rupa)
    mangkuk(m, o + V(-0.2, 1.42 + 0.72 * bangun, 0.86), isi)


def tamu_jalan(m, T, i, x0, x1, t0, t1, rupa):
    spec, topi, kain = TAMU[i]
    p0, p1 = V(C + x0, 0, 4.3), V(C + x1, 0, 4.3)
    berjalan(m, T, spec, p0, p1, t0, t1, pi / 2 if x1 > x0 else -pi / 2, topi, kain, turn=-0.75, expression=rupa, tangan=[(-0.45, 1.8, 0.45), (0.45, 1.8, 0.45)], langkah=0.8)


def a_tutup(m, T):
    for i in range(3):
        tirai(m, i, ease(41.38, 41.62, T))
    pergi = 42.4
    for i, x in enumerate(WARUNG_X):
        x = x * 0.86
        if T < pergi:
            habis = 1 - ease(41.0, 41.6, T)
            toleh = 1.1 * ease(41.62, 41.75, T) * (1 - ease(41.95, 42.1, T))
            tamu_duduk(m, T, i, x, "blink" if T < 41.62 else "surprised" if T < 42.0 else "sad", ease(42.1, 42.38, T), habis, T < 41.4, toleh)
        else:
            tamu_jalan(m, T, i, x, x + 5.6, pergi, pergi + 2.6, "sad")


def a_pindah(m, T):
    tirai(m, 0, 1.0)
    tirai(m, 1, ease(45.05, 45.25, T))
    tirai(m, 2, 1 - ease(45.05, 45.25, T))
    for i in range(3):
        a = 0.98 * (i - 1)
        datang, pindah, tiba = 44.2 + 0.05 * i, 45.4, 45.95 + 0.04 * i
        if T < datang:
            tamu_jalan(m, T, i, a - 5.2, a, 43.2, datang, "smile")
        elif T < pindah:
            bangun = max(1 - ease(datang, datang + 0.2, T), ease(45.2, 45.38, T))
            tamu_duduk(m, T, i, a, "blink" if T < 45.08 else "surprised", bangun, 1.0, T < 45.05)
        elif T < tiba:
            tamu_jalan(m, T, i, a, a + 3.72, pindah, tiba, "smile")
        else:
            tamu_duduk(m, T, i, a + 3.72, "blink", 1 - ease(tiba, tiba + 0.2, T))


def a_begitu(m, T):
    t = T - 40
    rng = np.random.default_rng(3)
    daun(m, RUMPUN[None], np.array([1.72]), HIJAU, rng, 17, 0.06, 0.04 * sin(2.6 * t))
    bulir(m, RUMPUN[None], np.array([1.5]), rng, 4)
    m.rod(RUMPUN, HINGGAP + V(0, 0.045, 0), 0.034, HIJAU, 0, 8)
    angguk = 0.16 * abs(sin(7.5 * (T - 46.9))) * ease(46.85, 46.95, T) * (1 - ease(47.45, 47.6, T))
    wereng(m, HINGGAP, 0.38, 0.35, T, 0, -angguk)


def a_lapar(m, T):
    papan_libur(m, B)
    o = V(B + 0.05, 0.0, 4.6)
    tengok = 0.75 * sin(3.4 * (T - 47.9)) * (1 - ease(49.0, 49.2, T))
    rebah = ease(49.3, 49.55, T)
    if rebah < 0.5:
        wereng(m, o + up * 0.02, 0.85, 0.3 + tengok, T, 0)
    else:                                        # rebah kelaparan, kaki ke atas
        k = m.count, len(m.v)
        wereng(m, V(0, 0, 0), 0.85, 0, T, 0)
        Q = rot(0.75) @ roll(pi * 0.93)
        for a in m.v[k[1]:]:
            a[:, :3] = a[:, :3] @ Q.T + o + V(0, 0.52, 0)
            a[:, 3:6] = a[:, 3:6] @ Q.T


def a_prasmanan(m, T):
    o = V(0, 0.25, -0.35)
    for d in (-1, 1):
        m.rod(o + V(1.9 * d, -0.4, -0.12), o + V(1.9 * d, 5.0, -0.12), 0.13, BAMBU, 0, 12)
    papan_teks(m, o + V(0, 4.55, 0), 0.62, "PRASMANAN 24 JAM")
    for d in (-1, 1):
        for j in range(7):
            a = j / 6
            m.ball(o + V(d * 2.35 * a, 5.18 - 0.22 * sin(pi * a) + 0.1, 0.12), 0.09, 46, n=8, m=6)
    m.box(V(0, 1.16, 2.75), (5.0, 0.14, 1.5), 44, 0.85)
    for d in (-1, 1):
        for e in (-1, 1):
            m.box(V(2.3 * d, 0.55, 2.75 + 0.6 * e), (0.16, 1.1, 0.16), 44, 0.3)
    rng = np.random.default_rng(12)
    for i, x in enumerate((-1.75, -0.6, 0.6, 1.75)):
        c = V(x, 1.23, 3.08)
        m.shape(c, [0.01, 0.30, 0.46, 0.48, 0.01], [0, 0, 0.09, 0.12, 0.08], LOGAM, n=29)
        sisa = 1 - 0.75 * ((0.55 * T + 0.37 * i) % 1)      # isi piring berkurang lalu diisi lagi
        q = roundmesh(21, 13) * V(0.36, 0.26 * sisa, 0.36)
        q = q * (1 + 0.06 * np.sin(17 * q[:, :, :1]) * np.sin(19 * q[:, :, 2:]))
        bingkai(m, q + c + V(0, 0.1, 0), 0.022)
        m.add(q + c + V(0, 0.1, 0), BULIR, uv=q)
        u = 0.5 + 0.5 * sin(10 * T + 1.7 * i)
        wereng(m, V(x, 1.42 + 0.10 * (1 - u), 2.22), 0.58, 0.12 * sin(3 * T + i), T, 0, -0.24 * u)
        if u > 0.5:                                        # remah beterbangan saat menggigit
            for j in range(4):
                f = (4 * T + 0.25 * j) % 1
                m.ball(c + V(0.4 * f * cos(1.7 * j + i), 0.4 + 0.9 * f - 1.2 * f * f, 0.3 * f * sin(1.7 * j)), 0.04, BULIR, n=7, m=5)
    for i, (x, z, y, k) in enumerate([(-2.1, 0.5, 1.7, 0.42), (2.1, 0.4, 1.75, 0.42)]):
        c = V(x, 0.0, z)
        daun(m, c[None], np.array([y + 0.1]), HIJAU, rng, 12, 0.06)
        m.rod(c, c + V(0, y, 0), 0.03, HIJAU, 0, 7)
        lompat = abs(sin(7.2 * T + 1.3 * i))
        wereng(m, c + V(0, y + 0.3 * lompat, 0), k, 0.5 * sin(1.9 * T + i), T, lompat, 0.1 * lompat)
    r = np.random.default_rng(77)
    n = 420
    p0 = np.stack((r.uniform(-6, 6, n), r.uniform(1.0, 6.5, n), r.uniform(-12, 3.5, n)), 1)
    f = r.uniform(0, 6, n)
    p = p0 + 0.5 * np.stack((np.sin(2.4 * T + f), 0.6 * np.sin(3.1 * T + 2 * f), np.cos(2.2 * T + f)), 1)
    ada = np.linalg.norm(p - m.eye, axis=1) > 2.6
    kawanan(m, p[ada], r.uniform(0.08, 0.14, n)[ada], (2.4 * T + f)[ada], T, f[ada])


def a_bersama(m, T):
    papan_libur(m, B)
    bangku(m, V(B, 0.3, 0.45), 4.3)
    sorak = ease(58.85, 59.05, T)
    for d, spec, topi, kain in ((-1, karta, "tua", SARUNG3), (1, juragan, "peci", SARUNG)):
        o = V(B + 1.42 * d, 0.3, 0.75)
        tos = ease(55.3, 55.55, T) * (1 - ease(56.2, 56.5, T))
        dalam, luar = V(-0.40 * d, 1.05, 0.5), V(0.55 * d, 1.05, 0.45)
        dalam = lerp(dalam, V(-1.30 * d, 2.45, 0.35), tos)
        dalam, luar = lerp(dalam, V(-0.55 * d, 2.75, 0.4), sorak), lerp(luar, V(0.8 * d, 2.75, 0.3), sorak)
        g = [tuple(dalam), tuple(luar)] if d > 0 else [tuple(luar), tuple(dalam)]
        orang_umum(m, T + d, spec, o, 0.0, topi, kain, duduk=0.72, tangan=g, turn=-0.4 * d * (tos + ease(56.6, 57.0, T) * 0.6), nod=-0.05,
                   bob=0.07 * abs(sin(10 * T)) * sorak, expression="blink" if 54.4 < T < 54.52 else "smile")
    for i, (x, z, spec) in enumerate([(-3.1, -4.4, warga1), (3.0, -4.7, warga2), (-1.9, -9.8, tani), (2.1, -10.4, warga1)]):
        orang_umum(m, T + i, spec, V(B + x, 0, z), -0.1 * x, "ikat" if spec is warga1 else "caping", SARUNG if spec is warga2 else SARUNG2, duduk=0.92, tangan=[(-0.62, 1.0, 0.45), (0.62, 1.0, 0.45)], expression="smile")
    if T > 56.0:
        p0, p1 = V(B - 4.6, 0.3, 2.45), V(B, 0.0, 2.55)
        p0 = V(B - 4.6, 0.0, 2.55)
        u = min(1, max(0, (T - 56.1) / 1.6))
        buka = ease(58.75, 59.0, T) * (1 - ease(60.86, 60.98, T))
        tg = [(-0.50, 1.72, 0.62), (0.50, 1.72, 0.62)]
        berjalan(m, T, lurah, p0, p1, 56.1, 57.7, 0.0, "sanggul", SARUNG, tangan=tg, nod=0.04, bob=-0.06 * sin(pi * ease(60.86, 61.1, T)),
                 expression="surprised" if 60.3 < T < 60.95 else "blink" if T > 57.75 else "neutral")
        yaw = pi / 2 * (1 - ease(57.7, 58.05, T))
        pos = lerp(p0, p1, u) + rot(yaw) @ V(0, 1.37, 0.72)
        panci(m, pos, rot(yaw), 1.0)
        if buka < 1:                             # tutup panci terbuka pada kata 'nasi'
            c = pos + V(3.0 * buka**1.5, 0.55 + 1.9 * buka, 0)
            bentuk(m, c, [0.01, 0.52, 0.52, 0.40, 0.12, 0.01], [0, 0, 0.05, 0.36, 0.47, 0.48], LOGAM, rot(yaw) @ roll(-1.3 * buka), garis=0.03)
            m.ball(c + rot(yaw) @ roll(-1.3 * buka) @ V(0, 0.53, 0), 0.085, HITAM, n=12, m=8)
        else:
            for d in (-1, 1):
                m.air.smoke(pos + V(0.42 * d, 0.62, 0), T + d, 0.2)
        if T > 59.75:                            # wereng terakhir mencoba mencicipi, lalu kabur
            puncak = pos + V(0.02, 0.83, 0.12)
            masuk, kabur = ease(59.75, 60.25, T), ease(60.8, 61.3, T)
            q = lerp(puncak + V(1.7, 1.1, 0.5), puncak, masuk) + V(0, 0.35 * sin(pi * masuk), 0)
            q = q + kabur * V(-2.6, 1.5 + 0.25 * sin(20 * T), 0.6)
            wereng(m, q, 0.36, lerp(-0.7, 0.15, masuk) - 1.5 * kabur, T, 1 - ease(60.2, 60.27, T) + (1 if kabur > 0 else 0))


POTONG = [(0.0, a_subur), (2.4, a_libur), (6.45, a_piala), (11.9, a_panci), (18.9, a_tertawa), (20.33, a_tanam), (21.85, a_petak), (26.0, a_lumbung), (27.85, None),
          (38.25, a_kokbisa), (39.55, a_tutup), (43.45, a_pindah), (46.65, a_begitu), (47.85, a_lapar), (50.2, a_prasmanan), (53.65, a_bersama)]


def animate(m, T):
    m.uniforms["tm"] = T
    isi = {n: f for (_, f), n in zip(POTONG, URUT)}
    if m.shot in ("serangan", "kering"):
        t = T - OFF
        t = min(t, 8.999) if m.shot != "kering" else max(t, 9.0)
        papan(m, t)
        orang(m, t)
        if t < 9:
            tumbuh_padi(m, t)
    else:
        isi[SAMA.get(m.shot, m.shot)](m, T)


URUT = ("subur", "libur", "piala", "panci", "tertawa", "tanam", "petak", "lumbung", "serangan", "kokbisa", "tutup", "pindah", "begitu", "lapar", "prasmanan", "bersama")
SAMA = {"senyum": "panci", "nasi": "bersama", "makan": "prasmanan"}


def rapat(k, fungsi):
    """Kunci kasar menjadi lintasan rapat tiap 0,1 detik, supaya kamera tidak pernah berhenti di satu kunci."""
    k = np.array([list(np.ravel(np.concatenate([np.atleast_1d(np.asarray(q, float)) for q in x]))) for x in k])
    t = np.arange(k[0, 0], k[-1, 0] + 1e-6, 0.1)
    return [fungsi(w, v) for w, v in zip(t, CubicSpline(k[:, 0], k[:, 1:], bc_type="natural")(t))]


def kitar(nama, mulai, pusat, kunci, lebar=30, z=-10, fast=()):
    """Mengitari titik pusat. Kunci: detik, sudut, jarak, tinggi mata, sasaran (x, y, z dari pusat), fov, miring."""
    px, pz = pusat

    def f(w, v):
        a, r, y, ax, ay, az, fov, m = v
        a = a * pi / 180
        return (w, (px + r * sin(a), y, pz + r * cos(a)), (px + ax, ay, pz + az), fov, m)

    return Shot(nama, mulai, rapat(kunci, f), light="noon", shadow=((px, 0, z), lebar), sd=0.12, fast=fast)


def luncur(nama, mulai, x, kunci, lebar=30, z=-10, fast=()):
    """Terbang bebas. Kunci: detik, mata, sasaran, fov, miring."""

    def f(w, v):
        return (w, (v[0] + x, v[1], v[2]), (v[3] + x, v[4], v[5]), v[6], v[7])

    return Shot(nama, mulai, rapat(kunci, f), light="noon", shadow=((x, 0, z), lebar), sd=0.12, fast=fast)


HX, HY, HZ = HINGGAP
shots = [
    kitar("subur", 0.0, (-10.6, 0.75), [(-0.4, -36, 6.6, 1.9, (-0.1, 2.5, 0), 54, -5), (0.6, -14, 6.4, 2.2, (0, 2.5, 0), 54, -2), (1.5, 14, 5.8, 2.7, (0.1, 2.55, 0), 53, 2), (2.1, 32, 5.1, 3.1, (0.2, 2.6, 0), 53, 5), (2.7, 52, 4.8, 3.4, (0.2, 2.6, 0), 53, 7)], z=-6),
    kitar("libur", 2.4, (B, 0.6), [(2.0, -58, 8.6, 2.4, (0, 2.9, 0), 54, 6), (3.2, -26, 8.4, 2.1, (0, 3.1, 0), 54, 3), (3.95, -8, 8.4, 1.8, (0, 3.6, 0), 55, -3), (4.6, 10, 8.6, 2.6, (0, 3.2, 0), 54, -2),
                                   (5.4, 28, 10.6, 5.4, (0, 2.1, -1.5), 55, 0), (6.0, 38, 13.0, 8.6, (0, 1.4, -3), 56, 3), (6.9, 54, 14.5, 10.5, (0, 1.0, -4), 57, 5)]),
    kitar("piala", 6.45, (11.0, 0.9), [(6.0, -42, 8.6, 3.6, (0, 2.5, 0), 50, 5), (7.0, 0, 7.8, 2.7, (0, 2.45, 0), 50, 2), (7.9, 58, 7.2, 2.3, (0, 2.45, 0), 51, -3), (8.7, 130, 7.0, 2.7, (0, 2.45, 0), 51, -5), (9.35, 210, 7.0, 3.2, (0, 2.4, 0), 51, -3),
                                       (9.95, 304, 6.9, 2.7, (0, 2.4, 0), 50, 2), (10.7, 350, 6.7, 2.2, (0, 2.45, 0), 50, 4), (11.5, 382, 6.5, 2.0, (0, 2.45, 0), 49, 1), (12.3, 405, 6.4, 2.4, (0, 2.45, 0), 49, -3)], z=0, fast=((6.6, 11.8),)),
    kitar("panci", 11.9, (B + 11.0, 0.75), [(11.5, -56, 8.2, 2.0, (0.1, 2.45, 0), 50, -6), (12.6, -26, 7.8, 2.3, (-0.2, 2.45, 0), 50, -2), (13.6, 0, 7.0, 2.7, (-0.1, 2.45, 0), 50, 2), (14.6, 20, 6.2, 2.5, (-0.15, 2.45, 0), 50, 3), (15.5, 38, 5.8, 2.1, (-0.2, 2.4, 0), 50, 0), (16.5, 62, 5.6, 2.6, (-0.1, 2.4, 0), 50, -4)]),
    kitar("senyum", 16.05, (B + 12.15, 0.7), [(15.6, 48, 5.4, 2.0, (0, 2.7, 0), 50, 5), (16.6, 12, 4.2, 2.2, (0, 2.75, 0), 50, 1), (17.3, -14, 4.2, 2.6, (-0.05, 2.55, 0), 50, -2), (17.85, -34, 5.0, 1.8, (-0.15, 2.35, 0), 51, -5), (18.4, -50, 5.6, 1.4, (-0.1, 2.8, 0), 52, -3), (19.3, -72, 6.2, 2.2, (0, 2.8, 0), 52, 2)]),
    kitar("tertawa", 18.9, (0.0, 0.8), [(18.4, -52, 6.6, 1.7, (0, 2.55, 0), 51, -7), (19.3, -14, 6.0, 1.7, (0, 2.6, 0), 51, -2), (20.0, 18, 5.8, 2.3, (0, 2.6, 0), 51, 4), (20.8, 50, 5.8, 3.0, (0, 2.6, 0), 51, 8)]),
    kitar("tanam", 20.33, (-21.9, -3.2), [(19.9, 62, 7.6, 4.0, (0.2, 2.0, 0), 52, 6), (20.8, 28, 7.0, 2.9, (0, 2.0, 0), 52, 2), (21.5, 0, 6.6, 2.4, (-0.2, 2.0, 0), 52, -2), (22.3, -36, 6.4, 2.8, (-0.4, 2.0, 0), 52, -6)]),
    luncur("petak", 21.85, 0.0, [(21.4, (-5.2, 2.8, 3.0), (-10.6, 2.0, -2.8), 53, -4), (22.3, (-10.0, 3.0, 3.6), (-11.4, 2.0, -3.0), 53, 2), (23.1, (-17.6, 3.0, 3.6), (-20.8, 1.9, -3.0), 53, 6), (23.9, (-22.4, 3.0, 3.0), (-21.9, 1.9, -3.4), 53, 0),
                                 (24.7, (-26.0, 6.4, -0.5), (-19.5, 1.4, -8.0), 55, -7), (25.4, (-23.0, 11.5, -7.0), (-13.0, 0.8, -18.0), 57, -8), (26.4, (-14.0, 14.5, -14.0), (-3.0, 0.8, -28.0), 58, -3)], fast=((22.3, 26.0),)),
    kitar("lumbung", 26.0, (-5.06, -9.84), [(25.6, 78, 12.0, 7.6, (0, 3.2, 0), 52, 6), (26.5, 46, 10.0, 4.6, (0, 3.3, 0), 52, 2), (27.2, 20, 8.8, 3.2, (0, 3.5, 0), 53, -2), (28.3, -18, 8.4, 2.6, (0, 3.7, 0), 53, -6)], z=-14),
    luncur("serangan", 27.85, 0.0, [(27.3, (-6.6, 2.2, 6.6), (0.1, 3.0, 0.2), 54, -6), (28.6, (-3.4, 2.2, 8.4), (0.0, 3.3, 0.1), 54, -2), (29.8, (0.6, 2.0, 9.2), (0.0, 3.5, 0.0), 53, 2), (30.7, (3.0, 2.1, 8.0), (0.1, 3.0, 1.0), 50, 4),
                                    (31.4, (2.7, 2.1, 5.9), (HX, HY + 0.08, HZ), 44, 2), (32.1, (1.2, 1.95, 5.6), (HX, HY + 0.08, HZ), 42, 0), (32.7, (-0.9, 2.1, 6.1), (HX, HY + 0.15, HZ - 0.4), 45, -3), (33.3, (-2.6, 3.4, 8.4), (0.0, 2.0, 0.6), 53, -6),
                                    (34.0, (-1.0, 6.4, 10.0), (0.0, 1.8, -5.0), 57, -4), (34.7, (2.6, 9.0, 4.6), (0.4, 0.8, -13.0), 59, 4), (35.4, (3.4, 8.8, -5.0), (-0.6, 0.6, -24.0), 60, 8), (36.0, (1.0, 7.4, -15.0), (-3.0, 0.6, -33.0), 60, 3), (36.9, (-3.4, 8.6, -29.0), (-2.0, 0.6, -52.0), 60, -7)],
           lebar=34, z=-14, fast=((30.6, 31.6), (32.4, 36.7))),
    kitar("kering", OFF + 9.0, (0.8, 0.8), [(36.3, -54, 8.6, 1.9, (0, 3.2, 0), 52, -8), (37.1, -20, 7.8, 2.2, (0, 3.1, 0), 52, -3), (37.8, 12, 7.2, 2.5, (0, 3.1, 0), 51, 3), (38.7, 50, 7.0, 3.0, (0, 3.1, 0), 51, 8)], lebar=34, z=-14),
    kitar("kokbisa", 38.25, (B, 0.8), [(37.8, -56, 7.0, 1.9, (0, 2.7, 0), 48, -7), (38.5, -16, 5.2, 2.3, (0, 2.7, 0), 48, -2), (39.0, 8, 4.6, 2.7, (0, 2.7, 0), 48, 2), (39.9, 48, 4.6, 3.2, (0, 2.7, 0), 48, 7)]),
    luncur("tutup", 39.55, C, [(39.1, (0.4, 3.0, 8.8), (-2.6, 2.0, 3.2), 52, 5), (40.1, (-3.6, 2.7, 9.0), (-2.2, 2.0, 3.0), 52, 1), (40.9, (-7.4, 2.9, 10.2), (-1.2, 2.2, 1.5), 53, -4), (41.6, (-8.6, 3.7, 12.6), (-0.4, 2.2, 0.8), 55, -5),
                               (42.4, (-5.0, 4.4, 14.4), (0.2, 1.9, 1.5), 55, -1), (43.1, (0.6, 3.8, 13.2), (1.8, 1.9, 3.0), 54, 3), (43.9, (6.4, 3.0, 11.4), (3.8, 2.0, 3.0), 53, 6)], z=0, lebar=20),
    luncur("pindah", 43.45, C, [(43.0, (-7.0, 2.3, 9.4), (-1.6, 2.3, 3.4), 50, -6), (44.0, (-3.6, 2.4, 10.4), (-0.2, 2.1, 3.0), 50, -2), (44.8, (0.2, 2.7, 10.2), (0.1, 1.95, 3.0), 50, 2), (45.3, (2.2, 2.7, 10.2), (0.7, 2.0, 3.0), 50, 4),
                                (45.9, (3.4, 2.5, 10.4), (3.0, 2.1, 3.0), 50, 1), (46.5, (6.2, 2.5, 10.0), (3.8, 1.95, 3.0), 50, -4), (47.1, (9.0, 2.7, 9.0), (3.9, 1.95, 3.0), 50, -7)], z=0, lebar=20),
    kitar("begitu", 46.65, (HX, HZ), [(46.2, -62, 3.6, 1.9, (0, 1.78, 0), 43, -8), (46.9, -20, 2.9, 1.9, (0, 1.78, 0), 43, -2), (47.4, 12, 2.6, 2.1, (0, 1.76, 0), 43, 3), (48.2, 58, 2.7, 2.5, (0, 1.75, 0), 43, 8)]),
    kitar("lapar", 47.85, (B + 0.05, 4.6), [(47.4, 74, 5.8, 3.4, (0, 0.45, 0), 50, 7), (48.4, 26, 4.7, 1.8, (0, 0.42, 0), 50, 2), (49.2, -12, 4.2, 1.3, (0, 0.4, 0), 50, -3), (49.7, -34, 4.3, 2.0, (0, 0.35, 0), 50, -3), (50.7, -74, 4.8, 4.0, (0, 0.3, 0), 50, 3)]),
    kitar("makan", 50.2, (0.0, 2.5), [(49.8, -58, 7.4, 2.9, (0, 1.75, 0), 50, -6), (50.7, -20, 5.8, 2.4, (0, 1.75, 0), 50, -2), (51.3, 8, 5.2, 2.3, (0, 1.75, 0), 50, 3), (52.2, 48, 5.6, 2.8, (0, 1.75, 0), 50, 7)]),
    kitar("prasmanan", 51.76, (0.0, 1.2), [(51.3, 48, 9.0, 1.9, (0, 2.6, 0), 54, 6), (52.3, 14, 8.8, 2.3, (0, 2.6, 0), 55, 1), (53.1, -14, 9.6, 3.6, (0, 2.4, 0), 55, -3), (54.1, -46, 11.4, 6.4, (0, 2.0, 0), 55, -6)]),
    kitar("bersama", 53.65, (B, 0.8), [(53.2, -64, 10.0, 6.4, (0, 2.2, 0), 52, -6), (54.3, -32, 8.4, 3.6, (0, 2.5, 0), 52, -2), (55.2, -6, 7.4, 2.0, (0, 2.8, 0), 52, 2), (56.0, 18, 7.6, 1.8, (0, 2.75, 0), 52, 3), (56.8, 34, 8.2, 2.4, (0, 2.5, 0.4), 52, 0),
                                       (57.6, 24, 8.4, 3.0, (0, 2.3, 0.8), 51, -3), (58.6, -6, 8.0, 3.4, (0, 2.3, 1.2), 51, -4)]),
    kitar("nasi", 58.2, (B, 2.6), [(57.8, -46, 7.0, 2.6, (0, 2.0, 0), 48, -6), (58.7, -14, 5.6, 3.1, (0, 1.95, 0), 48, -2), (59.4, 10, 5.0, 3.2, (0, 1.95, 0), 48, 2), (60.1, 28, 4.8, 2.7, (0, 1.95, 0), 48, 4), (60.7, 20, 4.7, 2.3, (0, 1.95, 0), 48, 1), (61.2, -4, 5.4, 2.7, (0, 2.0, 0), 49, -3), (62.3, -48, 8.0, 4.8, (0, 2.1, 0), 51, -4)]),
]

scene = Scene(
    length=61.8, fps=30, shots=shots, world=dunia, animate=animate,
    cast=(juragan, tani, karta, lurah, warga1, warga2), signs=(TEKS, "KAMPUNG", "TANPA LIBUR"),
    shader=(Path(__file__).with_name("sawah.glsl")).read_text(encoding="utf-8"),
    cues=[(0.5, "click"), (1.3, "wind"), (3.99, "thump"), (4.95, "click"), (5.9, "thump"), (9.92, "chime"), *[(11.7 + 0.34 * j, "step") for j in range(5)], (13.9, "click"), (15.95, "thump"),
          (18.0, "pass"), (22.8, "pass"), *[(26.6 + 0.09 * j, "click") for j in range(5)], (27.5, "thump"),
          *[(OFF + a, c) for a, c in ((1.0, "click"), (2.5, "chime"), (4.12, "click"), (4.8, "wind"), (5.0, "pass"), (5.55, "rumble"), (5.95, "pass"), (9.0, "thump"), (9.85, "click"))],
          (38.6, "chime"), (41.6, "thump"), (42.55, "step"), (42.95, "step"), (43.65, "step"), (43.95, "step"), (45.28, "click"), (45.55, "pass"),
          (46.9, "click"), (49.5, "thump"), (51.8, "chime"), (55.52, "click"), *[(56.2 + 0.32 * j, "step") for j in range(5)], (58.95, "chime"), (59.95, "pass"), (60.27, "click"), (60.95, "thump"), (61.1, "pass")],
)
