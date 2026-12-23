"""Burung hantu, tikus, rumah hantu, dan kawanan tikus. Semua dibuat dari bentuk dasar mesin animation-engine."""
from functools import lru_cache
from math import cos, pi, sin

import numpy as np
from desa import BAMBU, HITAM, raw
from engine.core import V, align, ease, eye3, lerp, normals, roll, rot, roundmesh, tilt, triangles, unit, up

BULU, WAJAH, MATA, TIKUS, TELINGA, BULAN, API, BINTANG, PARUH, BULU2, BIRU, MERAH, TANGAN, ASAP = range(100, 114)


def bulat(m, c, r, k, Q=eye3, garis=0.03, n=21, b=13, rapikan=None):
    """Bola lonjong bergaris tinta; rapikan boleh mengubah bentuknya."""
    q = roundmesh(n, b) * np.asarray(r, float)
    if rapikan is None:
        N = unit(q / np.asarray(r, float) ** 2)
    else:
        q = rapikan(q)
        N = normals(q)
    p, N = q @ Q.T + c, N @ Q.T
    m.add(p, k, n=N, uv=q)
    if garis:
        m.add(p + garis * N, 3, n=N)


def burung_hantu(m, o, R=eye3, s=1.0, terbang=0.0, kepak=0.0, buka=0.0, kelopak=0.0, toleh=0.0, cakar=0.0, mangap=0.0, mata_saja=False, miring=0.0, lirik=0.0, ekor=True):
    """o = titik dada, R = arah hadap (+z). terbang 0 tegak .. 1 badan mendatar; buka = rentang sayap; kelopak 1 = terpejam."""
    T = R @ tilt(1.25 * terbang)                 # sumbu badan
    G = 0.026 * s

    def B(x, y, z):
        return o + T @ (s * V(x, y, z))

    def badan(q):
        u = q[:, :, 1:2] / (0.62 * s)
        q = q * np.concatenate((1 - 0.20 * np.clip(-u, 0, 1), 1 + 0 * u, 1 - 0.20 * np.clip(-u, 0, 1)), 2)
        return q

    if not mata_saja:
        bulat(m, B(0, 0, 0), s * V(0.42, 0.62, 0.38), BULU, T, G, 41, 27, badan)
        bulat(m, B(0, -0.04, 0.10), s * V(0.33, 0.50, 0.31), WAJAH, T, 0, 41, 27)
        if ekor:
            bulat(m, B(0, -0.78, -0.10), s * V(0.22 + 0.10 * buka, 0.30, 0.05), BULU, T, G, 15, 9)      # ekor
    # kepala selalu menghadap ke depan
    H = R @ rot(toleh) @ roll(miring) @ tilt(0.18 * terbang)
    h = B(0, 0.62, 0.05)

    def K(x, y, z):
        return h + H @ (s * V(x, y, z))

    if not mata_saja:
        bulat(m, K(0, 0.04, -0.03), s * V(0.44, 0.41, 0.38), BULU, H, G, 25, 15)
        for d in (-1, 1):                            # wajah hati: dua bulatan pipi dan dagu
            bulat(m, K(0.155 * d, 0.05, 0.225), s * V(0.215, 0.255, 0.15), WAJAH, H @ roll(-0.30 * d), 0.014 * s, 37, 21)
        bulat(m, K(0, -0.11, 0.235), s * V(0.19, 0.20, 0.145), WAJAH, H, 0, 33, 19)
    for d in (-1, 1):
        t = max(0.05, 1 - kelopak)
        if mata_saja and kelopak > 0.9:
            continue
        bulat(m, K(0.160 * d, 0.055, 0.345), s * V(0.128, 0.128 * t, 0.065), 3, H, 0, 17, 11)
        if kelopak < 0.9:
            bulat(m, K(0.160 * d, 0.055, 0.372), s * V(0.104, 0.104 * t, 0.055), MATA, H, 0, 17, 11)
            bulat(m, K(0.150 * d + 0.045 * lirik, 0.050, 0.405), s * V(0.060, 0.064 * t, 0.038), HITAM, H, 0, 13, 9)
            bulat(m, K(0.128 * d + 0.012 + 0.045 * lirik, 0.085, 0.438), s * V(0.019, 0.021 * t, 0.012), 89, H, 0, 9, 7)
    if mata_saja:
        return h, H
    bulat(m, K(0, -0.055 - 0.02 * mangap, 0.40), s * V(0.044, 0.088, 0.055), PARUH, H @ tilt(0.25), 0.012 * s, 11, 9)
    # sayap: terlipat di sisi badan, atau terbentang dan mengepak
    for d in (-1, 1):
        lebar = s * lerp(0.52, 0.96, buka)
        ke_samping = unit(lerp(V(0.16 * d, -1, -0.10), V(d, 0.05, 0.0), buka))
        ke_belakang = unit(lerp(V(0, -0.05, -1), V(0, -1, 0.38), buka))
        ke_atas = np.cross(ke_belakang, ke_samping) * d
        W = np.column_stack((ke_samping, ke_atas, -ke_belakang))
        if np.linalg.det(W) < 0:
            W[:, 1] *= -1
        q = roundmesh(27, 17)[:, :, [1, 0, 2]] * V(1, 1, 1)      # kutub di pangkal dan ujung sayap
        x = q[:, :, 0]
        u = 0.5 + 0.5 * x
        tepi = 1 - (0.13 * np.abs(np.sin(7.5 * u * pi / 1.5)) + 0.10 * u) * (q[:, :, 2] < 0)
        chord = s * (0.36 + 0.09 * buka - 0.08 * u) * tepi
        y = 0.032 * s * q[:, :, 1] - s * 0.10 * buka * (q[:, :, 2] * 0.4) ** 2
        a = kepak * buka
        busur = np.sin(a * (0.45 + 0.9 * u)) * u * 2 * lebar
        datar = np.cos(a * (0.45 + 0.9 * u)) * u * 2 * lebar
        p = np.stack((datar, y + busur, q[:, :, 2] * chord - 0.16 * s * buka * u**2), 2)
        p = p @ W.T @ T.T + B(0.34 * d, 0.27, -0.02 - 0.05 * (1 - buka))
        N = normals(p)
        if np.mean(np.sum(N * (p - p.mean((0, 1))), 2)) < 0:
            p = p[:, ::-1]
            N = normals(p)
        for a_, b_, bahan in ((0, 9, BULU), (8, 11, BULU2), (10, 13, BULU), (12, 17, BULU2)):       # belang melintang di ujung sayap
            m.add(p[a_:b_], bahan, n=N[a_:b_])
        m.add(p + 0.020 * s * N, 3, n=N)
    for d in (-1, 1):                            # kaki dan cakar
        a = B(0.17 * d, -0.52, 0.12)
        b = lerp(B(0.17 * d, -0.70, 0.16), o + R @ (s * V(0.17 * d, -0.80, 0.34)), cakar)
        m.rod(a, b, 0.055 * s, PARUH, 0, 9)
        for j in (-1, 0, 1):
            c = b + (R if cakar > 0.3 else T) @ (s * V(0.08 * j, -0.06, 0.13))
            m.rod(b, c, 0.036 * s, PARUH, 0, 7)
            m.ball(c, 0.031 * s, HITAM, n=9, m=7)
    return h, H


def tikus(m, o, yaw=0.0, s=1.0, t=0.0, lari=1.0, kaget=0.0, toleh=0.0, nungging=0.0, fase=0.0):
    """Tikus utama. o = titik tanah; lari 0 diam .. 1 berlari kencang."""
    f = 15.0 * t + fase
    R = rot(yaw) @ tilt(0.16 * lari * sin(f) - nungging)
    c = o + up * s * (0.30 + 0.10 * lari * max(0.0, sin(f + 0.7)))
    G = 0.022 * s

    def P(x, y, z):
        return c + R @ (s * V(x, y, z))

    bulat(m, P(0, 0.03, -0.12), s * V(0.25, 0.25, 0.44 + 0.05 * lari * sin(f)), TIKUS, R, G)
    H = R @ rot(toleh) @ tilt(-0.12 * lari * sin(f) - 0.10)
    h = P(0, 0.20, 0.34)

    def K(x, y, z):
        return h + H @ (s * V(x, y, z))

    def moncong(q):
        u = np.clip(q[:, :, 2:] / (0.32 * s), 0, 1)
        return q * np.concatenate((1 - 0.52 * u, 1 - 0.50 * u, 1 + 0.10 * u), 2)

    bulat(m, K(0, 0, 0), s * V(0.23, 0.215, 0.32), TIKUS, H, G, 23, 13, moncong)
    bulat(m, K(0, -0.015, 0.345), s * V(0.050, 0.043, 0.040), TELINGA, H, 0.010 * s, 11, 9)
    for d in (-1, 1):
        E = H @ rot(0.35 * d) @ tilt(-0.45 * lari * (0.6 + 0.4 * sin(f)))
        bulat(m, K(0.19 * d, 0.20, -0.13) + E @ (s * V(0.02 * d, 0.05, 0)), s * V(0.145, 0.155, 0.032), TIKUS, E, G, 17, 11)
        bulat(m, K(0.19 * d, 0.20, -0.10) + E @ (s * V(0.02 * d, 0.05, 0)), s * V(0.105, 0.115, 0.024), TELINGA, E, 0, 15, 9)
        g = 1 + 0.35 * kaget
        bulat(m, K(0.112 * d, 0.085, 0.135), s * g * V(0.077, 0.092, 0.060), 89, H @ rot(0.45 * d), 0.013 * s, 15, 9)
        bulat(m, K(0.118 * d, 0.080, 0.190 + 0.018 * kaget), s * V(0.034, 0.042, 0.024), HITAM, H @ rot(0.45 * d), 0, 11, 7)
        for j in (-1, 1):                        # kumis
            m.rod(K(0.06 * d, -0.03, 0.27), K(0.27 * d, -0.03 + 0.05 * j, 0.25), 0.007 * s, 3, 0, 5)
        for z, w in ((0.16, 0.0), (-0.34, pi * 0.8)):
            a = f + w + 0.5 * d
            kaki = V(0.17 * d, -0.29 * (1 - 0.0 * lari) + 0.13 * lari * max(0, sin(a)), z + 0.24 * lari * cos(a))
            pangkal = P(0.15 * d, -0.08, z)
            ujung = c + rot(yaw) @ (s * kaki)
            m.rod(pangkal, ujung, 0.045 * s, TIKUS, 0, 8)
            bulat(m, ujung, s * V(0.055, 0.035, 0.085), TELINGA, rot(yaw), 0.010 * s, 11, 7)
    if kaget > 0.2:
        bulat(m, K(0, -0.115, 0.215), s * V(0.055, 0.060, 0.040), HITAM, H, 0, 11, 7)
    u = np.linspace(0, 1, 9)                     # ekor melambai
    e = [P(0.10 * sin(f * 0.5 + 4 * a) * a, 0.02 + (0.10 + 0.22 * lari) * a, -0.50 - 0.62 * a) for a in u]
    for a, b, w in zip(e, e[1:], u):
        m.rod(a, b, s * (0.036 - 0.022 * w), TELINGA, 0, 7)
    return h, H


@lru_cache(None)
def _cetakan():
    b = roundmesh(9, 7).reshape(-1, 3) * V(0.25, 0.24, 0.46) + V(0, 0.30, -0.06)
    nb = unit((b - V(0, 0.30, -0.06)) / V(0.25, 0.24, 0.46) ** 2)
    k = roundmesh(9, 7).reshape(-1, 3)
    depan = np.clip(k[:, 2:], 0, 1)
    nk = unit(k)
    k = k * V(0.20, 0.19, 0.27) * np.concatenate((1 - 0.45 * depan, 1 - 0.45 * depan, 1 + 0 * depan), 1) + V(0, 0.46, 0.38)
    a = np.linspace(0, 2 * pi, 9)[:-1]
    telinga = np.concatenate([np.stack((0.17 * d + 0.12 * np.cos(a), 0.66 + 0.13 * np.sin(a), 0 * a + 0.26), 1) for d in (-1, 1)])
    i8 = np.array([[0, j, j + 1] for j in range(1, 7)], "i4").ravel()
    mata = np.concatenate([roundmesh(9, 6).reshape(-1, 3) * V(0.068, 0.078, 0.056) + V(0.105 * d, 0.55, 0.485) for d in (-1, 1)])
    biji = np.concatenate([roundmesh(8, 5).reshape(-1, 3) * V(0.036, 0.044, 0.034) + V(0.132 * d, 0.552, 0.518) for d in (-1, 1)])
    ekor = np.array([[-0.035, 0.30, -0.46], [0.035, 0.30, -0.46], [-0.028, 0.40, -0.78], [0.028, 0.40, -0.78], [-0.008, 0.60, -1.05], [0.008, 0.60, -1.05]], float)
    return b, nb, triangles(7, 9), k, nk, telinga, np.r_[i8, i8 + 8], mata, np.r_[triangles(6, 9), triangles(6, 9) + 54], biji, np.r_[triangles(5, 8), triangles(5, 8) + 40], ekor, triangles(3, 2)


@lru_cache(None)
def _pusat_telinga():
    return np.repeat(np.array([[-0.17, 0.66, 0.26], [0.17, 0.66, 0.26]]), 8, 0)


def kawanan_tikus(m, p, s, yaw, t, fase, dekat=None):
    """Ratusan tikus: satu cetakan, masing-masing dengan langkah sendiri. dekat = tikus yang mendapat mata."""
    if not len(p):
        return
    b, nb, ib, k, nk, te, ite, ma, ima, bi, ibi, ek, iek = _cetakan()
    f = 15.0 * t + fase
    a = 0.20 * np.sin(f)
    c, si, ca, sa, O = np.cos(yaw), np.sin(yaw), np.cos(a), np.sin(a), 0 * yaw
    Ry = np.stack((np.stack((c, O, si), 1), np.stack((O, O + 1, O), 1), np.stack((-si, O, c), 1)), 1)
    Rx = np.stack((np.stack((O + 1, O, O), 1), np.stack((O, ca, -sa), 1), np.stack((O, sa, ca), 1)), 1)
    R = Ry @ Rx
    o = p + up * (s * 0.16 * np.maximum(0, np.sin(f + 0.7)))[:, None]

    def put(q, pilih=slice(None)):
        return np.einsum("nij,kj->nki", R[pilih], q) * s[pilih][:, None, None] + o[pilih][:, None]

    def arah(n, pilih=slice(None)):
        return np.einsum("nij,kj->nki", R[pilih], n)

    raw(m, put(b), arah(nb), TIKUS, ib)
    raw(m, put(k), arah(nk), TIKUS, ib)
    raw(m, put(b + 0.032 * nb), arah(nb), 3, ib)
    raw(m, put(k + 0.032 * nk), arah(nk), 3, ib)
    raw(m, put((te - _pusat_telinga()) * 1.42 + _pusat_telinga() - V(0, 0, 0.018)), arah(np.broadcast_to(V(0, 0.6, -0.6), te.shape)), 3, ite)
    raw(m, put((te - _pusat_telinga()) * 1.12 + _pusat_telinga() - V(0, 0, 0.040)), arah(np.broadcast_to(V(0, 0.6, -0.6), te.shape)), TIKUS, ite)
    raw(m, put(te), arah(np.broadcast_to(V(0, 0.2, 1), te.shape)), TELINGA, ite)
    raw(m, put(ek), arah(np.broadcast_to(up, ek.shape)), TELINGA, iek)
    if dekat is not None and dekat.any():
        raw(m, put(ma, dekat), arah(np.broadcast_to(V(0, 0.3, 1), ma.shape), dekat), 89, ima)
        raw(m, put(bi, dekat), arah(np.broadcast_to(V(0, 0.3, 1), bi.shape), dekat), HITAM, ibi)


def rumah_hantu(m, o, yaw=0.0, s=1.0, tiang=4.6, lubang=True):
    """Kotak kayu beratap pelana di atas tiang bambu. o = titik tengah kotak."""
    R = rot(yaw)

    def P(x, y, z):
        return o + R @ (s * V(x, y, z))

    if tiang:
        m.rod(o - up * tiang, o - up * 0.75 * s, 0.13 * s, BAMBU, 0, 12)
        m.rod(o - up * tiang, o - up * 0.75 * s, 0.165 * s, 3, 0, 12)
    m.box(P(0, 0, 0), s * V(1.70, 1.60, 1.50), 3, 0, R)
    m.box(P(0, 0, 0), s * V(1.62, 1.52, 1.54), 44, 0.75, R)
    for y in (-0.5, 0.0, 0.5):
        m.box(P(0, y * 0.98, 0.775), s * V(1.62, 0.035, 0.012), 44, 0.05, R)
    m.box(P(0, -0.82, 0.18), s * V(1.95, 0.10, 1.95), 44, 0.35, R)
    for d in (-1, 1):                            # atap dua sisi
        m.box(P(0.52 * d, 1.06, 0.05), s * V(1.36, 0.13, 2.02), 3, 0, R @ roll(-0.62 * d))
        m.box(P(0.52 * d, 1.075, 0.05), s * V(1.30, 0.13, 2.06), 84, 0, R @ roll(-0.62 * d))
    q = np.array([[[-0.81, 0.76, 0.765], [0.81, 0.76, 0.765]], [[-0.02, 1.36, 0.765], [0.02, 1.36, 0.765]]]) * s
    m.add(q @ R.T + o, 44, 0.6, n=np.broadcast_to(R[:, 2], q.shape), uv=q)
    if lubang:
        a = np.linspace(0, 2 * pi, 73)
        for r, z, k, v in ((0.64, 0.790, 3, 0), (0.60, 0.800, 44, 0.95), (0.52, 0.812, HITAM, 0)):
            q = np.stack([np.stack((w * r * np.sin(a), 0.02 + w * r * np.cos(a), 0 * a + z), 1) for w in (0.01, 1.0)]) * s
            m.add(q[::-1] @ R.T + o, HITAM if k == 3 else k, v, n=np.broadcast_to(R[:, 2], q.shape), uv=q)


def topi_satpam(m, h, H, s=1.0):
    """Topi satpam: biru tua, pet mengilap, lencana emas."""
    from desa import bentuk
    bentuk(m, h, s * V(0.425, 0.445, 0.45, 0.55, 0.55, 0.30, 0.01), s * V(0.20, 0.21, 0.32, 0.47, 0.50, 0.57, 0.58), BIRU, H, 41, garis=0.022 * s)
    bulat(m, h + H @ (s * V(0, 0.235, 0.36)), s * V(0.33, 0.030, 0.22), HITAM, H @ tilt(0.22), 0.014 * s, 21, 9)
    bulat(m, h + H @ (s * V(0, 0.40, 0.50)), s * V(0.085, 0.095, 0.035), 48, H, 0.014 * s, 13, 9)


@lru_cache(None)
def _cetakan_burung():
    b = roundmesh(9, 7).reshape(-1, 3) * V(0.20, 0.18, 0.50)
    w = np.array([[[0.08 * d, 0.06, 0.22], [0.08 * d, 0.06, -0.20], [0.62 * d, 0.06, 0.16], [0.60 * d, 0.06, -0.20], [1.10 * d, 0.06, -0.12], [1.08 * d, 0.06, -0.22]] for d in (-1, 1)], float)
    return b, unit(b / V(0.20, 0.18, 0.50) ** 2), triangles(7, 9), w, triangles(3, 2)


def kawanan_burung(m, p, s, yaw, naik, t, fase):
    """Burung kecil yang kabur bersamaan."""
    if not len(p):
        return
    b, n, ib, w, iw = _cetakan_burung()
    c, si, ca, sa, O = np.cos(yaw), np.sin(yaw), np.cos(-naik), np.sin(-naik), 0 * yaw
    Ry = np.stack((np.stack((c, O, si), 1), np.stack((O, O + 1, O), 1), np.stack((-si, O, c), 1)), 1)
    Rx = np.stack((np.stack((O + 1, O, O), 1), np.stack((O, ca, -sa), 1), np.stack((O, sa, ca), 1)), 1)
    R, S = Ry @ Rx, s[:, None, None]
    put = lambda q: np.einsum("nij,nkj->nki", R, np.broadcast_to(q, (len(p), *q.shape[-2:]))) * S + p[:, None]
    N = np.einsum("nij,kj->nki", R, n)
    raw(m, put(b), N, 87, ib)
    raw(m, put(b + 0.04 * n), N, 3, ib)
    f = np.sin(26 * t + fase)[:, None]
    for d in range(2):
        q = np.repeat(w[d][None], len(p), 0)
        q[:, :, 1] += 0.75 * f * np.abs(q[:, :, 0])
        raw(m, put(q), np.broadcast_to(up, q.shape), 88, iw)


def tempel(m, buat, R, o):
    """Buat bentuk di titik nol lalu putar dan pindahkan seluruhnya."""
    v, i = _simpan(buat)
    v = v.copy()
    v[:, :3] = v[:, :3] @ R.T + o
    v[:, 3:6] = v[:, 3:6] @ R.T
    m.v.append(v.astype("f4"))
    m.i.append(i + m.count)
    m.count += len(v)


@lru_cache(None)
def _simpan(buat):
    from engine.core import Mesh
    q = Mesh()
    buat(q)
    return q.pack()
