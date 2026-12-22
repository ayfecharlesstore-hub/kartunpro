"""Kampung Tanpa Libur - uji adegan wereng. Waktu lokal = narasi - 27,70 detik."""

from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path

import numpy as np

from engine.camera import Shot
from engine.characters import CharacterSpec, pose
from engine.core import V, align, ease, lerp, rot, roll, roundmesh, tilt, triangles, unit, up
from engine.scene import Scene

MUDA, HIJAU, MASAK, BULIR, ATAP, HITAM, SARUNG, BADAN, SAYAP, PUTIH, PELEPAH, BAMBU, SARUNG2 = range(80, 93)
juragan = CharacterSpec("Juragan", "plain", skin="#f3bd8b", body="#d9433f", clothes="#ffe2a0",
                        cheek="#e8735c", ratio=1.07, band=(1.03, 1.11), expression="smile")
tani = CharacterSpec("Tani", "plain", skin="#e2a673", body="#3f78a8", clothes="#f3e2b8",
                     cheek="#d9715a", ratio=1.05, expression="smile")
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
    x = sumbu(-93.5, 93.5, PETAK_X, PETAK_X / 2)
    z = sumbu(-135.0, 22.0, PETAK_Z, 0.0, (-1.55, -1.2, 1.5, 1.85))
    X, Z = np.meshgrid(x, z)
    q = np.stack((X, tinggi(X, Z), Z), 2)
    from engine.core import normals
    m.add(q, 20, n=-normals(q, False))
    rng = np.random.default_rng(11)
    for iz in range(-14, 2):
        for ix in range(-6, 7):
            cx, cz = ix * PETAK_X, (iz + 0.5) * PETAK_Z
            if abs(cx) > 24 - 1.6 * min(0, cz + 10) * 0.35:
                continue
            tahap = (ix * 2 + iz * 5) % 3
            if iz == 0:
                tahap = 0
            jauh = max(0, -cz - 25)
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
    for gx, gz, r, h in [(-52, -190, 78, 62), (48, -215, 92, 74), (5, -235, 70, 45), (130, -200, 80, 40), (-140, -200, 80, 42)]:
        u = np.linspace(0, 1, 9)
        m.shape(V(gx, -4, gz), r * (1 - u) ** 1.35 + 4 * u, h * u, 21, n=33)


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


def busana(m, o, yaw, kepala, H, peci):
    """Sarung kotak-kotak, lalu peci dan kumis atau caping."""
    R = rot(yaw)
    kain = SARUNG if peci else SARUNG2
    bentuk(m, o + up * 0.42, [0.01, 0.45, 0.455, 0.44, 0.43, 0.43, 0.30], [0, 0, 0.12, 0.5, 0.9, 1.13, 1.15], kain, R, depth=0.88, garis=0.028)
    bentuk(m, o + up * 1.5, [0.40, 0.462, 0.468, 0.455, 0.36], [0, 0.015, 0.09, 0.16, 0.18], kain, R, depth=0.88, garis=0.024)
    if peci:
        bentuk(m, kepala, [0.488, 0.49, 0.475, 0.44, 0.40, 0.01], [0.235, 0.245, 0.36, 0.62, 0.66, 0.67], HITAM, H, depth=0.95)
        for d in (-1, 1):
            for j in range(4):
                u = j / 3
                m.ball(kepala + H @ V(d * (0.045 + 0.17 * u), -0.088 - 0.016 * u + 0.05 * u**3, 0.492 - 0.075 * u),
                       (0.05 - 0.02 * u, 0.027 - 0.01 * u, 0.03), HITAM, R=H, n=12, m=8)
    else:
        bentuk(m, kepala, [0.01, 0.88, 0.90, 0.5, 0.2, 0.02], [0.17, 0.13, 0.17, 0.45, 0.66, 0.74], ATAP, H, 37)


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
        busana(m, o, yaw, h, H, True)
        o2 = V(-1.5, 0.3, 0.35)
        sorak = ease(1.5, 1.9, t) * (1 - ease(3.0, 3.5, t))
        g = [o2 + V((0.55 + 0.45 * sorak) * d, 1.5 + (1.95 + 0.12 * sin(13 * t + d)) * sorak, 0.3) for d in (-1, 1)]
        h, H = pose(m, t + 1, tani, o2, yaw=0.3, turn=0.25, nod=-0.08 * sorak, hands=g, bob=0.05 * abs(sin(8 * t)) * sorak,
                    expression="surprised" if kaget else "smile")
        busana(m, o2, 0.3, h, H, False)
        return
    u = t - 9.0
    o, yaw = V(1.0, 0.3, 1.05), -0.1
    getar = 0.012 * sin(46 * t)
    pipi = [o + V(d * 0.6 + getar, 2.72, 0.42) for d in (-1, 1)]
    h, H = pose(m, t, juragan, o, yaw=yaw, turn=0.32 * sin(3.1 * u) * ease(0, 0.3, u), nod=0.05,
                hands=pipi, bob=-0.05 + getar, expression="blink" if 0.98 < u < 1.08 else "surprised")
    busana(m, o, yaw, h, H, True)
    mendarat = ease(0.25, 0.85, u)              # satu wereng kenyang hinggap di peci
    atas = h + H @ V(0, 0.675, 0.0)
    p = lerp(atas + V(-2.2, 1.0, 0.8), atas, mendarat) + up * 0.45 * sin(pi * mendarat)
    wereng(m, p, 0.3, lerp(1.2, 0.35, mendarat), t, 1 - ease(0.9, 1, mendarat))


def animate(m, t):
    m.uniforms["tm"] = t
    papan(m, t)
    orang(m, t)
    if t < 9:
        rng = np.random.default_rng(3)
        ayun = 0.05 * sin(2.6 * t) + 0.05 * ease(4.0, 4.12, t) * np.exp(-2.5 * max(0, t - 4.1)) * sin(22 * t)
        daun(m, RUMPUN[None], np.array([1.72]), HIJAU, rng, 17, 0.06, ayun)
        bulir(m, RUMPUN[None], np.array([1.5]), rng, 4)
        # Tangkai utama tepat di bawah titik hinggap.
        puncak = HINGGAP + V(ayun, -0.02, 0)
        m.rod(RUMPUN, lerp(RUMPUN, puncak, 0.6) + V(0, 0, -0.05), 0.035, HIJAU, 0, 8)
        m.rod(lerp(RUMPUN, puncak, 0.6) + V(0, 0, -0.05), puncak, 0.03, HIJAU, 0, 8)
        if 3.1 < t:
            s = ease(3.2, 4.12, t)
            p = lerp(HINGGAP + V(1.5, 1.35, -1.2), HINGGAP + V(ayun, 0, 0), s)
            p = p + (1 - s) * V(0.16 * sin(15 * t), 0.2 * sin(11 * t), 0)
            wereng(m, p, 0.38, 0.8 - 0.55 * sin(2.2 * (t - 4.1)) * ease(4.1, 4.4, t), t, 1 - ease(4.0, 4.14, t))
        serangan(m, t)


terbang = Shot(
    "serangan", 0,
    [
        (-0.5, (-0.9, 2.9, 10.3), (0.0, 3.2, 0.0), 54),
        (1.1, (-0.4, 2.95, 9.6), (0.1, 3.55, 0.0), 53),
        (2.75, (-0.2, 3.0, 9.1), (0.0, 3.75, 0.0), 51),
        (3.75, (0.55, 2.2, 6.35), tuple(HINGGAP + V(0.05, 0.05, 0)), 44),
        (4.6, (0.42, 2.02, 5.75), tuple(HINGGAP + V(0.0, 0.1, 0)), 42),
        (5.35, (0.3, 3.1, 8.6), (0.05, 1.9, 1.6), 53),
        (6.1, (0.0, 6.2, 10.6), (-0.3, 2.2, -5.0), 57),
        (7.0, (1.2, 10.5, 5.0), (0.0, 0.6, -14.0), 59),
        (8.1, (1.6, 11.5, -6.0), (-0.6, 0.4, -29.0), 60),
        (9.4, (1.0, 11.8, -17.0), (-1.0, 0.6, -44.0), 60),
    ],
    light="noon", shadow=((0, 0, -14), 34), sd=0.27, fast=((3.0, 3.9), (4.8, 7.4)),
)
gagal = Shot(
    "kering", 9.0,
    [
        (8.6, (-0.45, 3.0, 9.2), (0.25, 3.02, 0.6), 50),
        (10.0, (-0.1, 3.05, 7.9), (0.4, 2.9, 0.8), 49),
        (11.0, (0.0, 3.1, 7.5), (0.45, 2.87, 0.8), 49),
    ],
    light="noon", shadow=((0, 0, -14), 34), sd=0.34,
)

scene = Scene(
    length=10.5, fps=30, audio_start=27.7, shots=[terbang, gagal], world=dunia, animate=animate,
    cast=(juragan, tani), signs=("", "KAMPUNG", "TANPA LIBUR"),
    shader=(Path(__file__).with_name("sawah.glsl")).read_text(encoding="utf-8"),
    cues=[(1.0, "click"), (2.5, "chime"), (4.12, "click"), (4.8, "wind"), (5.0, "pass"), (5.55, "rumble"),
          (5.95, "pass"), (9.0, "thump"), (9.85, "click")],
)
