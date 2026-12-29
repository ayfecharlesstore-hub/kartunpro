"""Raja Iblis cerita ini: raksasa nila berbintik bintang, tanduknya satu bulan sabit utuh, kerah bulu putih, jubah malam. Tingginya sekitar 10 satuan lalu dikali s."""
from math import cos, pi, sin

import numpy as np
from benda import *  # noqa: F401,F403
from benda import kotak
from engine.core import Mesh, V, align, ease, eye3, lathe, lerp, normals, roll, rot, tilt, unit, up
from tokoh import *  # noqa: F401,F403
from tokoh import S, bola, putar, tangan_suit

RAJA, BAJA = 266, 267
ARAH_MUKA = 1                                                                  # urutan titik yang menghadap ke luar
KU, TD, JB, BU, EM, BB, KK = range(7)                                          # kulit, tanduk, jubah, bulu, emas, bibir, kuku


def kapsul(m, a, b, r0, r1, bahan, garis=0.07):
    d = b - a
    L = float(np.linalg.norm(d))
    putar(m, a, [.01, .62 * r0, .92 * r0, r0, r1, .92 * r1, .62 * r1, .01], [-.62 * r0, -.50 * r0, -.25 * r0, .0, L, L + .25 * r1, L + .50 * r1, L + .62 * r1], *bahan, align(d / max(L, 1e-6)), 1.0, garis, 17)


def ruas(a, b, tekuk, L):
    """Sendi dua ruas; mengembalikan (sendi, ujung)."""
    d = b - a
    n = np.linalg.norm(d)
    if n > 1.985 * L:
        b = a + d * (1.985 * L / n)
        d, n = b - a, 1.985 * L
    u = d / max(n, 1e-6)
    t = tekuk - u * (tekuk @ u)
    return a + d * .5 + unit(t + 1e-6) * np.sqrt(max(L * L - n * n / 4, 0.0)), b


def sabit(m, c, R, r, tebal, bahan, garis=0.07):
    """Bulan sabit: ujungnya ke atas."""
    t = np.linspace(-1.0, 1.0, 25)
    a = -pi / 2 + t * 2.02
    q = np.stack((r * np.cos(a), r * np.sin(a), 0 * a), 1)
    w = tebal * np.maximum(0.0, 1 - np.abs(t) ** 2.1) + 0.015
    s = np.linspace(0, 2 * pi, 15)
    k = np.stack((np.cos(a), np.sin(a), 0 * a), 1)
    p = q[:, None] + w[:, None, None] * (np.cos(s)[None, :, None] * k[:, None] + 0.72 * np.sin(s)[None, :, None] * V(0, 0, 1))
    n = np.cos(s)[None, :, None] * k[:, None] + np.sin(s)[None, :, None] * V(0, 0, 1)
    P, N = p @ R.T + c, n @ R.T
    i = 12
    if np.cross(P[i, 1] - P[i, 0], P[i + 1, 0] - P[i, 0]) @ N[i, 0] * ARAH_MUKA < 0:
        P, N, p = P[:, ::-1], N[:, ::-1], p[:, ::-1]
    m.add(P, *bahan, N, p)
    m.add(P + garis * N, 3, n=N)


def pedang(m, a, D, sisi, L=5.4, dari=0.0, sampai=1.0, w=0.62, gagang=True):
    """Pedang lebar. dari..sampai = bagian bilah yang digambar (0 pangkal, 1 ujung)."""
    sisi = unit(sisi - D * (sisi @ D))
    z = np.cross(D, sisi)
    if gagang:
        m.rod(a - 1.1 * D, a + 0.7 * D, .17, CAT, JUBAH_MERAH, 11)
        m.rod(a - 1.1 * D, a + 0.7 * D, .24, 3, 0, 11)
        sabit(m, a + 0.95 * D, np.column_stack((sisi, D, z)), .95, .20, (RAJA, EM), .06)
        bola(m, a - 1.25 * D, .26, RAJA, garis=.06, v=EM)
    t = np.linspace(dari, sampai, 12)
    lebar = w * np.where(t > .84, np.maximum(0.02, (1 - t) / .16), 1.0) * (1 + .22 * np.sin(pi * t * .9))
    p = a + (0.8 + (L - 0.8) * t)[:, None] * D
    for g, k in ((0.0, (BAJA, 0)), (0.075, (3, 0))):
        th, lb = .11 + g, lebar + g
        ring = np.stack([p + lb[:, None] * sisi, p + th * z, p - lb[:, None] * sisi, p - th * z, p + lb[:, None] * sisi], 1)
        if g:
            ring[0] -= g * D
            ring[-1] += g * D
        for j in range(4):
            q = ring[:, j:j + 2]
            n = unit(np.cross(q[5, 1] - q[5, 0], q[6, 0] - q[5, 0]))
            luar = q[5].mean(0) - p[5]
            if n @ luar < 0:
                q, n = q[:, ::-1], -n
            uv = np.stack((np.broadcast_to(np.array([[0., 1.]]), (12, 2)), np.broadcast_to((t * L)[:, None], (12, 2)), np.zeros((12, 2))), 2)
            m.add(q, k[0], k[1], np.broadcast_to(n, q.shape), uv, False)
    for i, b in ((0, dari > 0.01), (-1, sampai < .99)):                       # permukaan potongan yang membara
        if b:
            c = p[i]
            R = np.column_stack((sisi, D, z))
            m.box(c, V(2 * lebar[i] * .98, .05, .20), BAJA, 1, R)
    return p


def raksasa(m, T, o, yaw=0.0, s=10.0, kanan=None, kiri=None, dunia=True, lean=0.0, bank=0.0, puntir=0.0, toleh=0.0, tunduk=0.0, miring=0.0, buka=0.0, mata=1.0, marah=0.6, sedih=0.0, lirik=(0.0, 0.0), senyum=0.0,
            jari_ka="batu", jari_ki="batu", R_ka=None, R_ki=None, bilah=None, utuh=1.0, kaki=None, bob=0.0, kedip=1.0, L=2.75, seret=np.zeros(3)):
    """kanan/kiri = letak pergelangan tangan (dunia, atau lokal bila dunia=False). x+ = tangan kiri tokoh di kanan layar bila ia menghadap kamera.
    bilah = arah pedang (dunia) di tangan kanan. Mengembalikan letak dunia: kepala, kanan, kiri, ujung, H."""
    o = np.asarray(o, float)
    A = rot(yaw)
    ke_l = (lambda q: (np.asarray(q, float) - o) @ A / s) if dunia else (lambda q: np.asarray(q, float))
    arah_l = (lambda d: np.asarray(d, float) @ A) if dunia else (lambda d: np.asarray(d, float))
    g = Mesh()
    hip = V(0, 4.15 + bob, 0)
    B = roll(bank) @ tilt(lean)
    D = B @ rot(puntir)
    P = lambda x, y, z: hip + B @ V(x, y, z)
    Q = lambda x, y, z: hip + D @ V(x, y, z)
    kaki = kaki or [(-.95, 0, .1), (.95, 0, .1)]
    for d, k in zip((-1, 1), kaki):                                            # kaki pendek gemuk
        k = np.asarray(k, float)
        lutut, uj = ruas(P(.72 * d, .10, 0), k + V(0, .42, 0), V(.35 * d, .2, 1), 2.12)
        kapsul(g, P(.72 * d, .10, 0), lutut, .74, .62, (RAJA, JB))
        kapsul(g, lutut, uj, .60, .46, (RAJA, KU))
        bola(g, k + V(0, .26, .38), V(.56, .36, .92), RAJA, eye3, .07, BB, 19, 12)
        for j in (-1, 0, 1):
            bola(g, k + V(.30 * j, .16, 1.18), V(.17, .16, .20), RAJA, eye3, .04, KK, 11, 8)
    # badan: buah pir lebar, jubah malam, sabuk emas
    putar(g, hip, [.05, 1.10, 1.62, 1.86, 1.84, 1.60], [-.55, -.45, .05, .75, 1.35, 2.0], RAJA, JB, B, .86, .075, 41)
    putar(g, hip, [1.60, 1.78, 1.86, 1.62, 1.00, .10], [1.85, 2.25, 2.75, 3.30, 3.62, 3.70], RAJA, JB, D, .82, .075, 41)
    putar(g, hip, [1.66, 1.93, 1.96, 1.72], [.28, .34, .82, .88], RAJA, EM, B, .87, .06, 41)
    bola(g, P(0, .58, 1.66), V(.44, .44, .16), RAJA, B, .05, TD, 21, 13)
    for j in range(17):                                                        # kerah bulu
        a = 2 * pi * j / 17
        r = .62 + .10 * sin(5.1 * j)
        bola(g, Q(1.42 * sin(a), 3.30 + .10 * cos(3 * a) - .16 * cos(a), 1.12 * cos(a)) + D @ (.30 * seret), V(r, r * .82, r * .9), RAJA, D, .07, BU, 13, 9)
    # lengan
    letak = {}
    for d, q, j_, R_, nama in ((-1, kanan, jari_ka, R_ka, "kanan"), (1, kiri, jari_ki, R_ki, "kiri")):
        a = Q(1.72 * d, 2.92, 0)
        q = ke_l(q) if q is not None else P(2.6 * d, .6 + .06 * sin(1.7 * T + d), .75)
        siku, uj = ruas(a, q, D @ V(.75 * d, -.75, -.35), L)
        kapsul(g, a, siku, .72, .60, (RAJA, JB))
        kapsul(g, siku, uj, .54, .36, (RAJA, KU))
        u = unit(uj - siku)
        putar(g, uj - .62 * u, [.42, .50, .52, .43], [0, .06, .40, .46], RAJA, EM, align(u), 1.0, .05, 23)
        if R_ is None:
            z = V(0, -1, 0) if abs(u[1]) < .75 else V(0, 0, 1)
            z = unit(z - u * (z @ u))
            R = np.column_stack((np.cross(u, z), u, z))
        else:
            R = A.T @ R_ if dunia else R_
        tangan_suit(g, uj, R, .74, j_, (RAJA, KU), 1 if np.linalg.det(R) > 0 else -1, .062)
        letak[nama] = uj + .72 * R[:, 1]
        letak["siku_" + nama] = siku
        if nama == "kanan" and bilah is not None:
            Dp = unit(arah_l(bilah))
            sisi = np.cross(Dp, V(0, 0, 1)) if abs(Dp[2]) < .9 else V(1, 0, 0)
            pedang(g, uj + .44 * R[:, 1] + .17 * R[:, 2], Dp, unit(sisi), sampai=utuh)
            letak["ujung"], letak["D"], letak["genggam"] = uj + .44 * R[:, 1] + .17 * R[:, 2] + 5.4 * Dp, Dp, uj + .44 * R[:, 1] + .17 * R[:, 2]
    # kepala
    H = rot(puntir * .4) @ roll(bank * .5 + miring) @ tilt(lean * .4) @ rot(toleh) @ tilt(tunduk)
    c = Q(0, 3.62, .28) + H @ V(0, 1.12, .25)
    K = lambda x, y, z: c + H @ V(x, y, z)
    bola(g, K(0, .10, 0), V(1.36, 1.26, 1.20), RAJA, H, .075, KU, 41, 27)
    bola(g, K(0, -.50 - .10 * buka, .20), V(1.20, .82, 1.06), RAJA, H, .075, KU, 35, 21)                                                 # rahang
    sabit(g, K(0, 2.62, -.10), H, 1.72, .40, (RAJA, TD), .075)
    for d in (-1, 1):
        bola(g, K(1.36 * d, .02, -.10), V(.16, .40, .28), RAJA, H @ roll(-.5 * d), .06, KU, 15, 10)                                       # telinga
        bola(g, K(1.42 * d, -.44, -.02) + H @ (.35 * seret), .15, RAJA, H, .04, EM, 13, 9)
        e = K(.50 * d, .16, 1.00)
        u_ = (T * .31 + .2) % 1 / .055
        t = mata * (1 if u_ >= 1 or kedip < .5 else .08 + .92 * abs(2 * u_ - 1) ** 1.6)
        bola(g, e, V(.37, .37 * max(.06, min(1.25, t)), .20), CAT, H, .055, KUNING, 25, 15)
        bola(g, e + H @ V(.15 * lirik[0], .13 * lirik[1] * t, .175), V(.135, .175 * max(.08, min(1.15, t)), .07), CAT, H, 0, TINTA, 15, 10)
        if t > .3:
            bola(g, e + H @ V(.15 * lirik[0] - .05, .13 * lirik[1] * t + .08, .235), .045, CAT, H, 0, KERTAS, 9, 7)
        yb = .56 + .10 * max(0, t - 1) - .12 * marah * (t > .3) + .10 * sedih                                                                    # alis tebal
        for j in range(6):
            x = .16 + .145 * j
            bola(g, K(x * d, yb + (x - .5) * (.55 * marah - .60 * sedih) + .05 * sin(2.2 * j), 1.10 - .085 * j), V(.17, .135, .14), RAJA, H, .05, BU, 13, 9)
        bola(g, K(.20 * d, -.20, 1.23), V(.16, .13, .12), RAJA, H, .035, KU, 13, 9)
    bola(g, K(0, -.12, 1.25), V(.24, .19, .20), RAJA, H, .05, KU, 17, 11)
    # mulut: lubang gelap dan dua taring bawah
    w, y0 = .56 + .10 * abs(senyum), -.56
    x = np.linspace(-1, 1, 13)
    lengkung = lambda u: y0 + .22 * senyum * (u * u - .4)
    dpn = lambda u, y: K(w * u, y, .20 + 1.06 * np.sqrt(max(.02, 1 - (w * u / 1.2) ** 2 - ((y + .50 + .10 * buka) / .82) ** 2)) + .035)
    if buka > .06:
        for a_, b_ in zip(x, x[1:]):
            t_ = [np.array([dpn(a_, lengkung(a_)), dpn(b_, lengkung(b_))]), np.array([dpn(a_, lengkung(a_) - .62 * buka * (1 - a_ * a_) - .02), dpn(b_, lengkung(b_) - .62 * buka * (1 - b_ * b_) - .02)])]
            q = np.array([t_[1], t_[0]])
            n = np.broadcast_to(H @ V(0, -.1, 1), q.shape)
            g.add(q + .03 * n, CAT, MULUT, n)
        bola(g, dpn(0, y0 - .44 * buka), V(.24, .12 * buka + .02, .06), CAT, H, 0, LIDAH, 13, 8)
        for u_ in np.linspace(-.7, .7, 6):
            bola(g, dpn(u_, lengkung(u_) - .05) + H @ V(0, 0, .04), V(.075, .085 * min(1, 3 * buka), .04), RAJA, H, .015, KK, 9, 7)
    for a_, b_ in zip(x, x[1:]):
        g.rod(dpn(a_, lengkung(a_)), dpn(b_, lengkung(b_)), .045, 3, 0, 7)
    for d in (-1, 1):
        b_ = dpn(.72 * d, lengkung(.72) - .30 * buka) + H @ V(0, 0, .02)
        putar(g, b_, [.13, .12, .07, .005], [-.05, .10, .30, .46], RAJA, KK, H @ roll(-.18 * d) @ tilt(.12), 1.0, .032, 13)
    for j in range(5):                                                         # janggut kepang
        r = .36 - .045 * j
        bola(g, K(0, -1.22 - .27 * j - .18 * buka, .92 - .05 * j) + H @ (.42 * (j + 1) * seret), V(r, .24, r), RAJA, H, .05, BU, 13, 9)
    bola(g, K(0, -1.22 - 1.42 - .18 * buka, .70) + H @ (2.4 * seret), V(.13, .13, .13), RAJA, H, .04, EM, 11, 8)
    # tulis ke dunia
    R0 = A if dunia else A
    tempel(m, g, o, R0, s)
    W = lambda q: o + s * (R0 @ q)
    h = {k: W(v) if k != "D" else R0 @ v for k, v in letak.items()}
    h.update(kepala=W(c), muka=W(K(0, -.1, 1.3)), H=R0 @ H, dada=W(Q(0, 2.4, 1.4)))
    return h
