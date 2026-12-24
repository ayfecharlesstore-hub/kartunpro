"""Benda cerita I Delivered Pizza to the Demon King: pizza, skuter, Raja Iblis kaca, naga, pulau melayang, bulan, dan efek pulih/pecah."""

from functools import lru_cache
from math import cos, pi, sin

import numpy as np
from benda import *  # noqa: F401,F403
from benda import Cetakan, asap, bara, kilau, kotak, lingkaran_sihir, menara, percik, sabetan, tanduk, taruh_bebas, tempel, triangles
from tokoh import *  # noqa: F401,F403
from tokoh import S, bola, putar, tabung
from engine.core import Mesh, V, align, ease, eye3, lathe, lerp, normals, roll, rot, roundmesh, tilt, unit, up  # noqa: F401

KACA_H, SISIK, AWAN, BULAN_, PULAU, BATU, KEJU, RATA = 180, 181, 182, 183, 184, 185, 186, 187


def segi(m, q, k, v=0, garis=0.0, n=None):
    """Bidang tipis dua sisi dari titik-titik poligon cembung."""
    q = np.asarray(q, float)
    c = q.mean(0)
    N = unit(np.cross(q[1] - q[0], q[2] - q[0]))
    for s in (1, -1):
        p = np.stack((np.repeat(c[None], len(q) + 1, 0), np.concatenate((q, q[:1]))))
        p = p if s > 0 else p[:, ::-1]
        m.add(p[::-1] + 0.004 * s * N, k, v, np.broadcast_to(s * N, p.shape))
    if garis:
        for a, b in zip(q, np.roll(q, -1, 0)):
            m.rod(a, b, garis, 3, 0, 5)


# ------------------------------------------------------------ pizza
def pizza(m, c, R=eye3, s=1.0, ada=range(8)):
    """Piringan pizza mendatar; ada = nomor irisan yang masih ada."""
    P = lambda q: np.asarray(q, float) @ (s * R.T) + c
    r = np.random.default_rng(7).random((8, 3, 3))
    for j in ada:
        a = np.linspace(j, j + 1, 6) * pi / 4 + 0.02
        for rr, y, k, v in (((0.03, 0.455), 0.050, KEJU, 0), ((0.02, 0.50), -0.012, CAT, PASIR_)):
            q = np.stack([np.stack((x * np.sin(a), y + 0 * a, x * np.cos(a)), 1) for x in np.linspace(*rr, 4)])
            for d in (1, -1):
                w = q if d > 0 else q[:, ::-1]
                m.add(P(w), k, v, np.broadcast_to(d * (R @ up), w.shape), w)
        t = [V(0.475 * sin(x), 0.030, 0.475 * cos(x)) for x in a]
        for u, w in zip(t, t[1:]):
            m.rod(P(u), P(w), 0.050 * s, CAT, PASIR_, 9)
            m.rod(P(u), P(w), 0.066 * s, 3, 0, 9)
        for x in (a[0], a[-1]):                                               # sisi irisan
            m.rod(P(V(0, 0.02, 0)), P(V(0.44 * sin(x), 0.02, 0.44 * cos(x))), 0.030 * s, CAT, JINGGA, 7)
        for i, (rd, da) in enumerate(((0.17, 0.5), (0.34, 0.28), (0.35, 0.74))):
            b = (j + da) * pi / 4 + 0.05 * (r[j, i, 0] - 0.5)
            putar(m, P(V(rd * sin(b), 0.045, rd * cos(b))), s * np.array([0.062, 0.066, 0.055, 0.01]), s * np.array([0, 0.018, 0.026, 0.024]), CAT, MERAH, R, 1.0, 0.010 * s, 13)


def irisan(m, c, R=eye3, s=1.0):
    """Satu irisan; ujungnya di c, pinggirannya ke arah +z."""
    pizza(m, c, R @ rot(-pi / 8), s, (0,))


def kotak_pizza(m, c, R=eye3, s=1.0, buka=0.0, ada=range(8), isi=True):
    P = lambda x, y, z: c + s * (R @ V(x, y, z))
    kotak(m, P(0, 0, 0), s * V(1.14, 0.13, 1.14), CAT, KERTAS, R, 0.022)
    for z in (-0.572, 0.572):
        m.box(P(0, 0, z), s * V(1.10, 0.05, 0.012), CAT, MERAH, R)
    for x in (-0.572, 0.572):
        m.box(P(x, 0, 0), s * V(0.012, 0.05, 1.10), CAT, MERAH, R)
    Q = R @ tilt(-2.0 * buka)
    h = P(0, 0.085, -0.57)
    L = lambda x, y, z: h + s * (Q @ V(x, y, z))
    kotak(m, L(0, 0.02, 0.57), s * V(1.17, 0.045, 1.17), CAT, KERTAS, Q, 0.022)
    n = Q @ up
    a = np.linspace(0, 2 * pi, 33)
    for r0, r1, v, y in ((0.0, 0.42, MERAH, 0.046), (0.0, 0.36, KERTAS, 0.050)):
        q = np.stack([np.stack((x * np.sin(a), y + 0 * a, 0.57 + x * np.cos(a)), 1) for x in (max(0.001, r0), r1)]) @ (s * Q.T) + h
        m.add(q, CAT, v, np.broadcast_to(n, q.shape))
    irisan(m, L(0, 0.055, 0.82), Q @ rot(pi), 0.95 * s) if s > 0.5 else None
    if buka > 0.03 and isi:
        pizza(m, P(0, 0.06, 0), R, s * 1.02, ada)


def skuter(m, o, yaw=0.0, s=1.0, putar_=0.0, lampu=1.0):
    A = rot(yaw)
    P = lambda x, y, z: o + s * (A @ V(x, y, z))
    for z in (-0.95, 1.05):                                                    # roda
        m.rod(P(-0.10, 0.36, z), P(0.10, 0.36, z), 0.36 * s, CAT, ARANG, 21)
        m.rod(P(-0.09, 0.36, z), P(0.09, 0.36, z), 0.39 * s, 3, 0, 21)
        m.rod(P(-0.12, 0.36, z), P(0.12, 0.36, z), 0.20 * s, CAT, PERAK, 13)
    kotak(m, P(0, 0.42, 0.05), s * V(0.56, 0.12, 1.15), CAT, MERAH, A, 0.03)
    bola(m, P(0, 0.72, -0.85), s * V(0.34, 0.38, 0.62), CAT, A, 0.03, MERAH, 21, 13)
    kotak(m, P(0, 1.12, -0.55), s * V(0.46, 0.14, 0.95), CAT, ARANG, A, 0.025)
    kotak(m, P(0, 0.85, 0.72), s * V(0.66, 0.95, 0.12), CAT, MERAH, A @ tilt(-0.20), 0.03)
    m.rod(P(0, 0.40, 1.05), P(0, 1.65, 0.62), 0.065 * s, CAT, PERAK, 9)
    m.rod(P(-0.48, 1.65, 0.58), P(0.48, 1.65, 0.58), 0.050 * s, CAT, ARANG, 9)
    bola(m, P(0, 1.50, 0.80), s * V(0.20, 0.20, 0.13), CAT, A, 0.025, KERTAS, 15, 10)
    bola(m, P(0, 1.50, 0.90), s * V(0.14, 0.14, 0.07), PIJAR, A, 0, 3, 13, 8)
    kotak(m, P(0, 1.62, -1.12), s * V(0.95, 0.80, 0.80), CAT, KERTAS, A, 0.03)
    m.box(P(0, 1.62, -1.12), s * V(0.97, 0.16, 0.82), CAT, MERAH, A)
    for d in (-1, 1):
        irisan(m, P(0.50 * d, 1.98, -1.12), A @ roll(-d * pi / 2) @ rot(pi / 2 * 0) @ tilt(pi / 2 * 0), 0.0) if False else None


# ------------------------------------------------------------ pulih dan pecah
def pulih(m, T, c, r, kuat=1.0, benih=0, n=46, cincin=True):
    """Cahaya hijau skill 'kembali seperti semula'."""
    if kuat <= 0.02:
        return
    q = np.random.default_rng(benih).random((4, n))
    u = (0.9 * T * (0.7 + 0.6 * q[1]) + q[3]) % 1
    a = 2 * pi * q[0] + 4.5 * T * (0.5 + q[2])
    w = r * (1.15 - 0.55 * u)
    bara(m, c + np.stack((w * np.sin(a), r * (1.7 * u - 0.6), w * np.cos(a)), 1), 0.055 * min(2.2, r**0.5) * kuat * np.sin(pi * u) * (0.5 + q[2]), 5)
    if cincin:
        lingkaran_sihir(m, c - V(0, 0.55 * r, 0), 1.15 * r, T, min(1.0, kuat), 5, putaran=1.4)


def kaca_pecah(m, c, t, n=40, laju=9.0, benih=0, ukuran=0.5, arah=(0, 0, 0), umur=1.6, k=KACA_H, v=0.6, berat=9.0, garis=0.012):
    """Pecahan segitiga terlempar dari c."""
    if not 0 <= t < umur:
        return
    r = np.random.default_rng(benih).random((9, n))
    for j in range(n):
        w = laju * unit(V(r[0, j] - 0.5, 0.75 * r[1, j] - 0.15, r[2, j] - 0.5)) * (0.35 + 0.9 * r[3, j]) + np.asarray(arah, float)
        q = c + w * t - V(0, berat * t * t, 0)
        if np.linalg.norm(q - m.eye) < 1.2:
            continue
        R = rot(7 * t * r[4, j] + 6 * r[5, j]) @ tilt(9 * t * r[6, j] + 5 * r[7, j])
        s = ukuran * (0.35 + 0.9 * r[8, j]) * (1 - 0.6 * max(0.0, t / umur - 0.5))
        segi(m, q + s * np.array([[-0.5, -0.4, 0], [0.55, -0.25, 0], [0.05 + 0.3 * (r[4, j] - 0.5), 0.75, 0]]) @ R.T, k, v, garis)


def susun(m, titik, u, benih, gambar, sebar=6.0, turun=5.0):
    """Potongan terbang menyatu: u 0 = berserakan, 1 = pada tempatnya. gambar(j, letak, R)."""
    r = np.random.default_rng(benih).random((6, len(titik)))
    for j, p in enumerate(titik):
        w = float(np.clip(u[j] if np.ndim(u) else u, 0, 1))
        w = w * w * (3 - 2 * w)
        x = 1 - w
        q = p + x * V(sebar * (r[0, j] - 0.5) * 2, -turun * r[1, j] + sebar * 0.5 * (r[2, j] - 0.3), sebar * (r[3, j] - 0.5) * 2) + V(0, 2.2 * sin(pi * w) * r[4, j], 0)
        gambar(j, q, rot(5 * x * (r[4, j] - 0.3)) @ tilt(6 * x * (r[5, j] - 0.4)))


# ------------------------------------------------------------ Raja Iblis berzirah kaca
def bilah_kaca(a, p, D, L, w, g=0.012, v=1.0, k=KACA_H, sisi=5):
    putar(a, np.asarray(p, float), [0.004, w * 0.75, w, w * 0.45, 0.003], [-0.12 * L, 0.0, 0.28 * L, 0.70 * L, L], k, v, align(unit(np.asarray(D, float))), 0.62, g, sisi)


def raja_kaca(m, T, o, yaw=0.0, s=3.2, tangan=None, kaki=None, noleh=0.0, dongak=0.0, mata=0.0, buka=0.0, lean=0.0, bob=0.0, retak=1.0, tanduk_=True, lirik=(0.0, 0.0), melayang=1.0, miring=0.0, kedip=1.0, jubah=True):
    """mata 0 = garis marah, 1 = bulat penuh harap. tangan/kaki di koordinat dasar (kiri, kanan)."""
    a = Mesh()
    a.eye = m.eye
    g = 0.030 / max(0.55, s) ** 0.55
    B = tilt(lean) @ roll(miring)
    hip = V(0, 0.98 + bob, 0)
    P = lambda x, y, z: hip + B @ V(x, y, z)
    kaki = kaki or [V(-0.24, 0, 0.04), V(0.24, 0, 0.04)]
    for d, k in zip((-1, 1), kaki):
        k = np.asarray(k, float)
        atas = P(0.17 * d, 0.0, 0)
        tabung(a, atas, V(0.05 * d, 0, 0.13), k + up * 0.12, 0, 1, 0.135, 0.085, KACA_H, retak, g)
        lutut = 0.5 * (atas + k) + V(0.05 * d, 0.06, 0.20)
        bilah_kaca(a, lutut, V(0.1 * d, 0.9, 0.55), 0.30, 0.095, g, retak)
        putar(a, k, [0.02, 0.15, 0.13, 0.10, 0.02], [0.0, 0.01, 0.12, 0.26, 0.27], KACA_H, retak, garis=g, n=6)
        bilah_kaca(a, k + V(0, 0.07, 0.10), V(0.12 * d, 0.05, 1), 0.34, 0.085, g, retak)
    putar(a, hip, [0.02, 0.20, 0.27, 0.235, 0.33, 0.45, 0.42, 0.20, 0.02], [-0.16, -0.14, 0.02, 0.20, 0.44, 0.66, 0.80, 0.92, 0.93], KACA_H, retak, B, 0.74, g, 9)
    bola(a, P(0, 0.58, 0.30), V(0.095, 0.115, 0.05), PIJAR, B, 0.020, 6, 9, 6)                                       # inti ungu di dada
    for j in range(7):                                                         # rok lempeng kaca
        t = 2 * pi * (j + 0.5) / 7
        bilah_kaca(a, P(0.25 * sin(t), 0.02, 0.20 * cos(t)), B @ V(0.55 * sin(t), -1, 0.45 * cos(t)), 0.46, 0.115, g, retak)
    for d in (-1, 1):                                                          # pelindung bahu bertingkat
        for j, (L, u) in enumerate(((0.62, 0.95), (0.50, 0.45), (0.40, 0.0))):
            bilah_kaca(a, P(0.43 * d, 0.76 - 0.06 * j, -0.02 + 0.05 * j), B @ V(1.0 * d, u, -0.10 + 0.12 * j), L, 0.125 - 0.012 * j, g, retak)
    if jubah:                                                                  # jubah sobek
        u, w = np.meshgrid(np.linspace(-1, 1, 21), np.linspace(0, 1, 11))
        ujung = 1 - 0.20 * np.abs(((u * 4.5) % 1) - 0.5) * 2 * (w > 0.9)
        q = np.stack((u * (0.36 + 0.42 * w), 0.86 - 1.68 * w * ujung, -0.30 - 0.30 * w - 0.20 * w * np.abs(np.sin(2.3 * u + 1.5 * T)) - 0.08 * (1 - u * u)), 2) @ B.T + hip
        n = normals(q, False)
        if n[5, 10, 2] > 0:
            q, n = q[:, ::-1], normals(q[:, ::-1], False)
        a.add(q, CAT, JUBAH_UNGU, n, q)
        a.add(q[:, ::-1] + V(0, 0, 0.02), CAT, MAGENTA, -n[:, ::-1], q[:, ::-1])
        a.add(q + g * 1.2 * n, 3, n=n)
    tangan = tangan or [V(-0.62, 0.85, 0.25), V(0.62, 0.85, 0.25)]
    for d, t in zip((-1, 1), tangan):
        sh = P(0.42 * d, 0.74, 0)
        t = np.asarray(t, float)
        j = np.linalg.norm(t - sh)
        tabung(a, sh, B @ V(0.13 * d, -0.08, -0.12) * max(0.2, 1.4 - j), t, 0, 0.97, 0.100, 0.080, KACA_H, retak, g)
        arah = unit(t - sh)
        A = align(arah)
        putar(a, t - 0.30 * arah, [0.09, 0.13, 0.12, 0.09], [0, 0.03, 0.20, 0.22], KACA_H, retak, A, garis=g, n=6)
        bilah_kaca(a, t - 0.22 * arah, B @ V(0.8 * d, 0.5, -0.5), 0.26, 0.07, g, retak)
        bola(a, t, 0.105, KACA_H, eye3, g, retak, 7, 5)
        for i in range(4):
            v = unit(arah + 0.62 * (A @ V(cos(1.9 * i + 0.4), 0, sin(1.9 * i + 0.4))))
            bilah_kaca(a, t + 0.05 * v, v, 0.27, 0.045, g * 0.8, retak)
    # kepala: helm panjang bersegi, wajah gelap, mata menyala
    H = B @ rot(noleh) @ tilt(-dongak)
    c = P(0, 1.16, 0.06)
    K = lambda x, y, z: c + H @ V(x, y, z)
    putar(a, P(0, 0.88, 0.0), [0.13, 0.11, 0.12], [0, 0.10, 0.20], KACA_H, retak, B, garis=g, n=7)
    putar(a, c, [0.02, 0.15, 0.225, 0.255, 0.235, 0.16, 0.02], [-0.24, -0.20, -0.06, 0.08, 0.24, 0.36, 0.42], KACA_H, retak, H, 1.02, g, 9)
    bola(a, K(0, 0.045, 0.145), V(0.175, 0.150, 0.115), HITAM, H, 0, 0, 15, 10)
    turun = 0.11 * buka
    putar(a, K(0, -0.16 - turun, 0.10), [0.02, 0.10, 0.165, 0.150], [-0.13, -0.10, 0.0, 0.05], KACA_H, retak, H, 1.0, g, 7)            # rahang
    if buka > 0.05:
        bola(a, K(0, -0.105 - 0.5 * turun, 0.165), V(0.105, 0.03 + 0.5 * turun, 0.06), PIJAR, H, 0, 6, 11, 7)
    for d in (-1, 1):
        e = V(0.082 * d, 0.055, 0.248)
        if mata < 0.5:
            bola(a, K(*e), V(0.066, 0.024 * kedip, 0.020), PIJAR, H @ roll(0.48 * d), 0, 6, 11, 7)
        else:
            r = 0.050 + 0.016 * mata
            bola(a, K(*e), V(r, r * max(0.12, kedip), 0.024), PUTIH, H, 0, 0, 15, 10)
            if kedip > 0.4:
                bola(a, K(e[0] + 0.022 * lirik[0], e[1] + 0.022 * lirik[1], e[2] + 0.020), V(0.028, 0.032, 0.012), HITAM, H, 0, 0, 11, 7)
                bola(a, K(e[0] + 0.022 * lirik[0] - 0.010, e[1] + 0.022 * lirik[1] + 0.014, e[2] + 0.030), V(0.010, 0.010, 0.005), PUTIH, H, 0, 0, 7, 5)
        bilah_kaca(a, K(0.02 * d, 0.13 - 0.02 * (mata < 0.5) + 0.05 * mata, 0.235), H @ V(d, 0.55 - 0.75 * mata, -0.45), 0.25, 0.035, g * 0.8, retak)     # alis
        if tanduk_:
            tanduk(a, K(0.17 * d, 0.26, 0.0), H @ V(1.0 * d, 0.55, -0.10), H @ V(-0.55 * d, 1.0, 0.18), 0.66, 0.085, JUBAH_UNGU, 10, 7, g)
    if tanduk_:
        for j in (-1, 0, 1):
            bilah_kaca(a, K(0.09 * j, 0.33 - 0.03 * abs(j), 0.02), H @ V(0.35 * j, 1, -0.1), 0.34 - 0.07 * abs(j), 0.055, g, retak)
    for j in range(int(9 * melayang)):                                         # pecahan kaca yang mengitari badannya
        t = 2 * pi * j / 9 + 0.7 * T
        q = P((0.95 + 0.12 * sin(3 * j)) * sin(t), 0.45 + 0.55 * sin(1.3 * T + 2.1 * j), (0.90 + 0.1 * cos(2 * j)) * cos(t))
        bilah_kaca(a, q, V(sin(j + T), cos(2 * j), sin(2 * j - T)), 0.20 + 0.05 * (j % 3), 0.05, g * 0.8, retak)
    R = rot(yaw)
    o = np.asarray(o, float)
    tempel(m, a, o, R, s)
    W = lambda p: o + s * (R @ np.asarray(p, float))
    return dict(s=s, R=R, H=R @ H, kepala=W(c), K=lambda x, y, z: W(K(x, y, z)), P=lambda x, y, z: W(P(x, y, z)), tangan=[W(t) for t in tangan], W=W)


# ------------------------------------------------------------ naga
def _bingkai(p):
    """Arah, samping, atas sepanjang tulang punggung."""
    t = unit(np.gradient(p, axis=0))
    x = unit(np.cross(np.broadcast_to(up, t.shape), t))
    return t, x, np.cross(t, x)


JARI_NAGA = PchipInterpolator([0, 0.06, 0.16, 0.27, 0.38, 0.52, 0.72, 1.0], [0.34, 0.40, 0.52, 1.02, 1.20, 0.82, 0.36, 0.04])


def tulang_naga(p, kepak, s=1.0, lipat=0.0):
    """Titik-titik sayap: [kiri, kanan] masing-masing (bahu, siku, pergelangan, [ujung jari])."""
    t, x, y = _bingkai(p)
    i = int(0.30 * (len(p) - 1))
    hasil = []
    for d in (-1, 1):
        a = 0.35 + 0.75 * kepak
        S_, D_, U_ = d * x[i], -t[i], y[i]
        arah = lambda u, w, b: unit(S_ * cos(u) + U_ * sin(u) + D_ * w) * b * s
        bahu = p[i] + 0.55 * s * S_ + 0.65 * s * U_
        siku = bahu + arah(a + 0.35, -0.25 + 0.5 * lipat, 2.5)
        tangan = siku + arah(a * 0.75 - 0.15, 0.25 + 1.4 * lipat, 2.6)
        ujung = [tangan + arah(a * 0.55 - 0.30 - 0.05 * j, w + lipat, L) for j, (w, L) in enumerate(((0.15, 4.6), (0.75, 4.2), (1.6, 3.7)))]
        pangkal = p[min(len(p) - 1, i + int(0.24 * len(p)))] + 0.45 * s * S_
        hasil.append((bahu, siku, tangan, ujung, pangkal))
    return hasil


def kepala_naga(m, c, H, s=1.0, buka=0.0, tengkorak=False, mata=1.0, lirik=(0, 0), marah=0.0, T=0.0):
    P = lambda x, y, z: c + s * (H @ V(x, y, z))
    k, v = (CAT, TULANG) if tengkorak else (SISIK, 0)
    b = lambda q, r, kk=k, vv=v, R=H, g=0.035: bola(m, q, s * np.asarray(r, float), kk, R, g * s, vv, 21, 13)
    b(P(0, 0.05, 0), (0.62, 0.55, 0.72))
    b(P(0, -0.02, 0.85), (0.44, 0.30, 0.72))
    J = H @ tilt(0.62 * buka)
    q = c + s * (H @ V(0, -0.26, 0.15))
    b(q + s * (J @ V(0, -0.10, 0.62)), (0.40, 0.17, 0.74), R=J)
    if buka > 0.08:
        b(P(0, -0.22, 0.60), (0.33, 0.12, 0.55), CAT, MULUT, g=0)
        b(q + s * (J @ V(0, 0.03, 0.62)), (0.24, 0.07, 0.52), CAT, LIDAH, J, 0)
    for d in (-1, 1):
        for j in range(4):
            z = 0.55 + 0.26 * j
            for (A, y0, a_) in ((None, -0.20, -1),):
                pt = P(0.33 * d * (1 - 0.10 * j), -0.22, z)
                m.add(lathe([0.060 * s, 0.004], [0, 0.20 * s], 7) @ align(H @ V(0, -1, 0.1)).T + pt, CAT, KERTAS)
        bola(m, P(0.17 * d, 0.17, 1.42), s * V(0.075, 0.06, 0.06), HITAM, H, 0, 0, 9, 6)
        tanduk(m, P(0.34 * d, 0.40, -0.20), H @ V(0.35 * d, 0.75, -0.9), H @ V(0, 0.4, -0.1), 1.15 * s, 0.15 * s, TULANG if not tengkorak else KREM, 8, 9, 0.03 * s)
        tanduk(m, P(0.55 * d, 0.02, -0.25), H @ V(1.0 * d, 0.1, -0.8), H @ V(0, 0.2, 0), 0.55 * s, 0.10 * s, TULANG, 6, 7, 0.03 * s)
        if tengkorak:
            bola(m, P(0.40 * d, 0.16, 0.42), s * V(0.16, 0.18, 0.14), HITAM, H, 0, 0, 13, 9)
        else:
            e = V(0.38 * d, 0.30, 0.42)
            bola(m, P(*e), s * V(0.22, 0.25 * mata, 0.20), PUTIH, H, 0.028 * s, 0, 17, 11)
            bola(m, P(e[0] + 0.10 * d + 0.06 * lirik[0], e[1] + 0.02 + 0.06 * lirik[1], e[2] + 0.13), s * V(0.085, 0.13 * mata, 0.09), HITAM, H, 0, 0, 13, 9)
            bola(m, P(e[0] + 0.13 * d - 0.03 + 0.06 * lirik[0], e[1] + 0.08 + 0.06 * lirik[1], e[2] + 0.20), s * V(0.03, 0.035, 0.03), PUTIH, H, 0, 0, 7, 5)
            m.rod(P(0.12 * d, 0.50 - 0.05 * marah, 0.62), P(0.60 * d, 0.55 + 0.14 * marah, 0.35), 0.07 * s, SISIK, 0, 9)
    if not tengkorak:
        for j in range(4):
            tanduk(m, P(0, 0.52 - 0.05 * j, 0.25 - 0.28 * j), H @ V(0, 1, -0.6), V(0, 0, 0), (0.30 + 0.03 * j) * s, 0.09 * s, JINGGA, 4, 7, 0.025 * s)


def naga(m, T, p, H, kepak=0.0, s=1.0, buka=0.0, daging=1.0, lipat=0.0, **kep):
    """p = titik punggung dari leher (0) ke ekor; H = arah kepala; daging 0 = kerangka, 1 = utuh."""
    p = np.asarray(p, float)
    t, x, y = _bingkai(p)
    n = len(p)
    u = np.linspace(0, 1, n)
    r = JARI_NAGA(u) * s
    w = max(0.02, daging)
    if daging > 0.05:
        b = np.linspace(0, 2 * pi, 17)
        N = x[:, None] * np.sin(b)[None, :, None] + y[:, None] * np.cos(b)[None, :, None]
        q = p[:, None] + (r * w)[:, None, None] * N
        uv = np.stack(np.broadcast_arrays(u[:, None], np.cos(b)[None], (b / (2 * pi))[None]), 2)
        d = -1 if np.dot(np.cross(q[1, 0] - q[0, 0], q[0, 1] - q[0, 0]), N[0, 0]) < 0 else 1
        balik = (lambda z: z) if d < 0 else (lambda z: z[:, ::-1])
        m.add(balik(q), SISIK, 0, balik(N), balik(uv))
        m.add(balik(q + 0.05 * s * N), 3, n=balik(N))
        for j in range(1, n - 1, max(1, n // 18)):                             # sirip punggung
            tanduk(m, p[j] + r[j] * w * 0.9 * y[j], unit(y[j] + 0.7 * t[j]), V(0, 0, 0), (0.30 + 0.42 * r[j] / s) * s * w, 0.13 * s * w, JINGGA, 4, 7, 0.025 * s)
    for (bahu, siku, tgn, ujung, pangkal) in tulang_naga(p, kepak, s, lipat):
        tb = 0.17 * s if daging > 0.5 else 0.11 * s
        kk, vv = (SISIK, 0) if daging > 0.5 else (CAT, TULANG)
        for a_, b_, z in ((bahu, siku, 1.0), (siku, tgn, 0.8), *((tgn, q_, 0.5) for q_ in ujung)):
            m.rod(a_, b_, tb * z, kk, vv, 9)
            m.rod(a_, b_, tb * z + 0.035 * s, 3, 0, 9)
        if daging > 0.05:                                                      # selaput
            tepi = [ujung[0], ujung[1], ujung[2], pangkal]
            for a_, b_ in zip(tepi, tepi[1:]):
                f = np.linspace(0, 1, 7)[:, None]
                luar = a_ + f * (b_ - a_)
                luar = luar + (tgn - luar) * (0.20 * np.sin(pi * f))
                pusat = tgn if b_ is not pangkal else tgn + np.minimum(1, 1.0 * f) * (bahu - tgn)
                dalam = np.broadcast_to(pusat, luar.shape)
                g = np.linspace(0, 1, 5)[:, None, None]
                q = dalam[None] + g * w * (luar - dalam)[None]
                n_ = normals(q, False)
                uv = np.stack(np.broadcast_arrays(f[None, :, 0], g[:, :, 0], 0 * f[None, :, 0]), 2)
                m.add(q, SISIK, 2, n_, uv, False)
                m.add(q[:, ::-1], SISIK, 2, -n_[:, ::-1], uv[:, ::-1], False)
    if daging > 0.5:                                                           # kaki terlipat
        for f_, L in ((0.30, 1.0), (0.50, 1.25)):
            i = int(f_ * (n - 1))
            for d in (-1, 1):
                a_ = p[i] + 0.70 * r[i] * d * x[i] - 0.55 * r[i] * y[i]
                b_ = a_ + s * L * (0.35 * d * x[i] - 0.75 * y[i] + 0.55 * t[i])
                m.rod(a_, b_, 0.24 * s, SISIK, 0, 9)
                m.rod(a_, b_, 0.275 * s, 3, 0, 9)
                for j in (-1, 0, 1):
                    tanduk(m, b_, unit(-0.5 * y[i] - 0.8 * t[i] + 0.4 * j * x[i]), V(0, 0, 0), 0.34 * s, 0.08 * s, TULANG, 4, 6)
    kepala_naga(m, p[0] - 0.35 * s * t[0], H, s, buka, daging < 0.5, **kep)
    return t, x, y, r


# ------------------------------------------------------------ dunia langit
def pulau(m, c, r, benih=0, ragam=0, tinggi=1.0):
    """Pulau melayang; permukaan datarnya di c."""
    a = np.linspace(0, 2 * pi, 49)
    q = np.random.default_rng(benih).random(6)
    rr = np.array([0.02, 0.16, 0.34, 0.60, 0.86, 1.02, 1.04, 0.98, 0.70, 0.02])
    h = r * tinggi * np.array([-1.30, -1.16, -0.86, -0.52, -0.24, -0.10, -0.03, 0.0, 0.0, 0.0])
    g = 1 + 0.10 * np.sin(3 * a + 6 * q[0]) + 0.07 * np.sin(5 * a + 6 * q[1]) + 0.04 * np.sin(9 * a + 6 * q[2])
    g[-1] = g[0]
    x = r * rr[:, None] * (1 + (g[None] - 1) * np.array([0, 1, 1.4, 1.2, 1, 1, 1, 1, 1, 0])[:, None])
    y = h[:, None] + r * 0.05 * np.sin(7 * a[None] + 3 * np.arange(10)[:, None]) * (np.arange(10)[:, None] < 6)
    p = np.stack((x * np.sin(a), y, x * np.cos(a)), 2) + c
    n = normals(p)
    m.add(p, PULAU, ragam, n, p - c)
    m.add(p + 0.07 * n, 3, n=n)


def laut_awan(m, y=-34.0, L=420, n=70, x0=0.0, z0=150.0):
    a = np.linspace(-1, 1, n)
    a = np.sign(a) * np.abs(a) ** 1.4 * L
    X, Z = np.meshgrid(a, a)
    Y = y + 4.5 * np.sin(X * 0.045 + 1.3 * np.sin(Z * 0.03)) * np.cos(Z * 0.05) + 2.0 * np.sin(X * 0.11 + Z * 0.09)
    p = np.stack((X + x0, Y, Z + z0), 2)
    n_ = normals(p, False)
    if n_[5, 5, 1] < 0:
        p, n_ = p[:, ::-1], normals(p[:, ::-1], False)
    m.add(p, AWAN, 0, n_, p, False)


def awan(m, c, s, benih=0, v=3):
    r = np.random.default_rng(benih).random((4, 7))
    for j in range(7):
        q = c + s * V(1.7 * (r[0, j] - 0.5) * 2, 0.35 * r[1, j], 0.8 * (r[2, j] - 0.5))
        bola(m, q, s * (0.55 + 0.45 * r[3, j]) * V(1, 0.72, 0.9), BATU, garis=0.0, v=v, n=17, b=11)


def bulan(m, c, r, retak=0.0, ke=None, T=0.0, pecahan=0.0):
    """Bulan besar; ke = titik yang dihadapi muka bertelapak. pecahan 0..1 = keping yang terlepas."""
    z = unit((np.asarray(ke, float) if ke is not None else m.eye) - c)
    x = unit(np.cross(up, z))
    R = np.column_stack((x, np.cross(z, x), z))
    q = roundmesh(49, 33)
    p = q * r @ R.T + c
    m.add(p, BULAN_, retak, q @ R.T, q)
    m.add(p + 0.012 * r * (q @ R.T), 3, n=q @ R.T)
    if pecahan > 0.01:
        w = np.random.default_rng(3).random((6, 16))
        for j in range(16):
            a = 2 * pi * w[0, j]
            d = unit(V(cos(a) * (0.6 + 0.5 * w[1, j]), sin(a) * (0.6 + 0.5 * w[1, j]), 0.55 + 0.5 * w[2, j]))
            b = c + R @ d * r * (1.02 + pecahan * (0.35 + 0.8 * w[3, j])) + V(0, 0.02 * r * sin(0.8 * T + j), 0)
            u = r * (0.05 + 0.09 * w[4, j])
            kotak(m, b, u * V(1, 0.8, 0.9), RATA, KREM, rot(0.3 * T + j) @ tilt(j), 0.10 * u)


def gedung(m, o, w, h, d, warna, benih=0):
    kotak(m, o + V(0, h / 2, 0), (w, h, d), CAT, warna, garis=0.07)
    kotak(m, o + V(0, h + 0.15, 0), (w + 0.5, 0.35, d + 0.5), CAT, ABU, garis=0.05)
    r = np.random.default_rng(benih)
    for y in np.arange(3.6, h - 1.2, 2.5):
        for sisi in (-1, 1):
            for z in np.arange(-d / 2 + 1.1, d / 2 - 0.6, 2.0):
                m.box(o + V(sisi * (w / 2 + 0.02), y, z), (0.12, 1.45, 1.05), KACA, 1 if r.random() < 0.62 else 0)
        for x in np.arange(-w / 2 + 1.1, w / 2 - 0.6, 2.0):
            m.box(o + V(x, y, -d / 2 - 0.02), (1.05, 1.45, 0.12), KACA, 1 if r.random() < 0.62 else 0)
            m.box(o + V(x, y, d / 2 + 0.02), (1.05, 1.45, 0.12), KACA, 1 if r.random() < 0.62 else 0)
