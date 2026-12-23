"""Pustaka bersama: tokoh, padi, bangunan, dan benda desa. Dipakai lebih dari satu cerita."""

from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path

import numpy as np
from scipy.interpolate import PchipInterpolator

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
    bentuk(m, o + up * 0.42 * f, [0.01, 0.53, 0.535, 0.525, 0.505, 0.48, 0.30], np.array([0, 0, 0.12, 0.5, 0.9, 1.13, 1.15]) * f,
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


def rapat(k, fungsi):
    """Kunci kasar menjadi lintasan rapat tiap 0,1 detik, dengan laju halus tanpa melampaui kunci."""
    k = np.array([list(np.ravel(np.concatenate([np.atleast_1d(np.asarray(q, float)) for q in x]))) for x in k])
    t = np.arange(k[0, 0], k[-1, 0] + 1e-6, 0.1)
    return [fungsi(w, v) for w, v in zip(t, PchipInterpolator(k[:, 0], k[:, 1:])(t))]
