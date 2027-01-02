"""Gorr (cerita ini saja): pemburu raksasa bertudung kulit harimau, janggut hitam berkepang dengan cincin perunggu, bahu perunggu, kalung taring, dan kapak bermata dua."""
from functools import lru_cache
from math import cos, pi, sin

import numpy as np
import tokoh as K
from benda import kotak, tempel
from engine.core import Mesh, V, align, ease, eye3, lerp, normals, roll, rot, roundmesh, tilt, unit
from kuil import BULU_K, JANGGUT_G, KULIT_G, KULIT_TUA, LORENG, LORENG_P, PENAMPANG_K, PERUNGGU, TULANG_G
from potong import Bentuk, iris, putaran, tabur
from tetap import DIAM, KULIT as KULIT_T, SKALA, juntai, lembar, sumbu_pedang
from tokoh import CAT, HITAM, KROM, S, bola, muka, polos, putar, tabung

K.SPEC["gorr"] = polos("Gorr", "#d6875c", "#5c382b", "#5c382b", "#b4553c", 1.10)
K.PAKAIAN["gorr"] = ((CAT, KULIT_TUA), (.34, CAT, KULIT_TUA), ("celana", .80, CAT, JANGGUT_G), None)
K.LENGAN_KULIT["gorr"] = KULIT_G
SG = 1.95
SKALA["gorr"] = SG
KULIT_T["gorr"] = (CAT, KULIT_G)
DIAM["gorr"] = dict(ka=(-.84, 1.50, .30), ki=(.84, 1.50, .30))


_dandan, _wajah = K.dandan, K.wajah


def dandan(m, T, nama, o, yaw, k, H, B, tangan, duduk, baju_=None):
    _dandan(m, T, nama, o, yaw, k, H, B, tangan, duduk, baju_)
    if nama != "gorr":
        return
    A = rot(yaw)
    hip = k - B @ V(0, 1.49, .082)
    bd = lambda x, y, z: hip + B @ V(x, y, z)
    for d, (foot, toe) in zip((-1, 1), m.soles[-2:]):                          # bot kulit berbulu
        f = unit(toe - foot)
        x_ = unit(np.cross(V(0, 1, 0) if abs(f[1]) < .95 else V(0, 0, 1), f))
        Q = np.column_stack((x_, np.cross(f, x_), f))
        c = (foot + toe) / 2
        a = bd(d * .144, .06, 0)
        b = foot + V(0, .041, 0)
        lk = A @ V(.033 * d, 0, .081 + max(0.0, 1.36 - np.linalg.norm(a - b)) * .59)
        tabung(m, a, lk, b, .55, 1.0, .165, .140, CAT, KULIT_TUA, .018)
        tabung(m, a, lk, b, .46, .62, .190, .205, BULU_K, 0, .018)
        bola(m, c + Q @ V(0, .10, .02), V(.140, .115, .225), CAT, Q, .018, KULIT_TUA, 17, 11)
        bola(m, c + Q @ V(0, .10, .19), V(.110, .080, .070), CAT, Q, .014, PERUNGGU, 13, 9)
    bola(m, bd(0, .66, .02), V(.560, .520, .430), CAT, B, .024, KULIT_TUA, 31, 21)                          # dada bidang
    zb = lambda x, y: .02 + .43 * np.sqrt(max(0.0, 1 - (x / .56) ** 2 - ((y - .66) / .52) ** 2))
    for d in (-1, 1):                                                          # pelat dada perunggu
        u, v = np.meshgrid(np.linspace(.03, .40, 9), np.linspace(.58, .98, 8))
        q = np.array([[bd(d * x, y, zb(x, y) + .035) for x, y in zip(a_, b_)] for a_, b_ in zip(u, v)])
        n = normals(q, False)
        if n[4, 4] @ (B @ V(0, 0, 1)) < 0:
            q, n = q[:, ::-1], -n[:, ::-1]
        m.add(q, CAT, PERUNGGU, n)
        tepi = [*q[0], *q[1:, -1], *q[-1, ::-1][1:], *q[::-1, 0][1:]]
        for a_, b_ in zip(tepi, tepi[1:]):
            m.rod(a_, b_, .020, HITAM, 0, 6)
    putar(m, hip + B @ V(0, .14, .0), [.42, .475, .475, .42], [-.085, -.075, .075, .085], CAT, KULIT_TUA, B, .90, .020, 31)    # sabuk
    R = B @ tilt(pi / 2)
    putar(m, bd(0, .14, .415), [.02, .15, .15, .002], [0, .0, .05, .06], CAT, PERUNGGU, R, 1, .018, 19)
    putar(m, bd(0, .14, .470), [.02, .075, .075, .002], [0, .0, .02, .03], CAT, TULANG_G, R, 1, .012, 15)
    t = np.linspace(0, 1, 7)[:, None]                                          # rok kulit harimau
    a = np.linspace(0, 2 * pi, 41)[None]
    r = .45 + .10 * t
    y = .08 - (.36 + .07 * np.abs(np.sin(4.5 * a))) * t
    q = np.stack(((r * np.sin(a)), np.broadcast_to(y, (7, 41)), .92 * r * np.cos(a)), 2) + (t[..., None] ** 2) * K.SERET[0]
    p = np.array([hip + lerp(q[i] @ B.T, q[i] @ A.T, .5 * w) for i, w in enumerate(t[:, 0])])
    lembar(m, p, (BULU_K, 0), (CAT, KULIT_TUA), .020, arah=np.broadcast_to(p - hip, p.shape) * V(1, 0, 1))
    s = np.linspace(0, 1, 11)[:, None]                                          # jubah harimau di punggung
    b = np.linspace(-1.28, 1.28, 29)[None]
    r = .50 + .20 * s + .03 * np.sin(5 * b + 1.4 * T) * s
    q = np.stack((r * np.sin(b) * 1.12, 1.06 - (1.50 + .10 * np.cos(7 * b)) * s + 0 * b, -.86 * r * np.cos(b) - .05), 2) + (s[..., None] ** 2) * (2.0 * K.SERET[0])
    p = np.array([hip + lerp(q[i] @ B.T, q[i] @ A.T, .6 * w) for i, w in enumerate(s[:, 0])])
    lembar(m, p, (BULU_K, 0), (CAT, LORENG_P), .022, arah=np.broadcast_to(B @ V(0, 0, -1), p.shape))
    for i, d in enumerate((-1, 1)):
        sh = bd(K.W * .92 * d, .872, .034)
        bola(m, bd(.52 * d, .99, .0), V(.265, .185, .270), BULU_K, B @ roll(-.35 * d), .024, 0, 21, 13)      # bahu berbulu
        bola(m, bd(.56 * d, 1.05, .03), V(.215, .150, .215), CAT, B @ roll(-.40 * d), .022, PERUNGGU, 21, 13)
        for j in (-1, 0, 1):                                                   # taring di bahu
            c, e = bd((.62 + .02 * abs(j)) * d, 1.13, .03 + .13 * j), B @ unit(V(.75 * d, .75, .35 * j))
            juntai(m, [c + e * x * .24 for x in np.linspace(0, 1, 5)], .052 * np.array([1, .95, .75, .45, .04]), CAT, TULANG_G, .014, 1.0, 9)
        tg = tangan[i]
        l = K.siku(B, d, tg, hip)
        tabung(m, sh, l, tg, .10, .60, .135, .110, CAT, KULIT_G, .016)           # lengan berotot
        tabung(m, sh, l, tg, .58, .92, .120, .105, CAT, KULIT_TUA, .016)
        for u_ in (.62, .88):
            tabung(m, sh, l, tg, u_ - .025, u_ + .025, .128, .118, CAT, PERUNGGU, .010)
    for j in range(9):                                                         # kalung taring
        w = lerp(-1.05, 1.05, j / 8)
        c = bd(.40 * sin(w), .98 - .15 * cos(w) ** 2, .10 + .36 * cos(w))
        juntai(m, [c + B @ V(.02 * sin(w) * x, -.15 * x, .05 * x) for x in np.linspace(0, 1, 5)], .036 * np.array([1, 1, .8, .5, .05]), CAT, TULANG_G, .012, 1.0, 7)
    tudung(m, k, H, T)
    janggut(m, k, H, T)


def tudung(m, k, H, T):
    """Kepala harimau sebagai tudung: telinga, hidung di atas dahi, mata tertutup, taring menjuntai."""
    s = .30 * K.SERET[0]
    a = np.linspace(0, 2 * pi, 49)[None]
    t = np.linspace(0, 1, 15)[:, None]
    dpn = np.clip(np.cos(a), 0, 1) ** 1.2
    y0 = -.36 + .58 * dpn                                                      # tepi tudung: dahi terbuka, belakang sampai tengkuk
    y = y0 + (.64 - y0) * np.sin(t * pi / 2)
    r = .595 * np.sqrt(np.maximum(1 - np.clip((y - .02) / .625, -.99, 1) ** 2, 0)) + .012
    q = np.stack((r * np.sin(a), y, r * np.cos(a) * 1.0 + .03 * dpn), 2)
    q = np.concatenate((q[:1] * V(.92, 1, .92), q))
    p = q @ H.T + k
    n = normals(p)
    m.add(p, BULU_K, 1, n, q)
    m.add(p + .026 * n, 3, n=n)
    P = lambda x, y_, z: k + H @ V(x, y_, z)
    bola(m, P(0, .40, .50), V(.235, .135, .200), CAT, H @ tilt(.28), .022, LORENG_P, 19, 12)                # moncong
    bola(m, P(0, .505, .555), V(.235, .115, .190), BULU_K, H @ tilt(.18), .020, 0, 19, 12)
    bola(m, P(0, .475, .715), V(.085, .058, .050), CAT, H, .014, JANGGUT_G, 13, 9)                          # hidung
    for d in (-1, 1):
        for z in (0, 1):                                                       # mata harimau terpejam
            c = [P(d * (.13 + .15 * x), .535 + .045 * sin(pi * x), .530 - .15 * x * x + .02) for x in np.linspace(0, 1, 6)]
        for a_, b_ in zip(c, c[1:]):
            m.rod(a_, b_, .019, HITAM, 0, 7)
        e = P(.335 * d, .585, .08) + s                                         # telinga bulat
        bola(m, e, V(.155, .165, .070), BULU_K, H @ rot(.25 * d) @ roll(-.35 * d), .022, 0, 17, 11)
        bola(m, e + H @ V(.0, -.005, .045), V(.095, .105, .045), CAT, H @ rot(.25 * d) @ roll(-.35 * d), .010, LORENG_P, 13, 9)
        for x, L in ((.135, .17), (.235, .11)):                                # taring atas di dahi
            juntai(m, [P(x * d, .315 - L * u, .600 - .25 * abs(x) - .05 * u) for u in np.linspace(0, 1, 5)], .040 * np.array([1, .95, .75, .45, .04]), CAT, TULANG_G, .013, 1.0, 9)


def janggut(m, k, H, T):
    s = K.SERET[0]
    for d in (-1, 1):                                                          # jambang
        for y_, z_, r_ in ((-.10, .17, .100), (-.22, .20, .125), (-.34, .20, .135)):
            bola(m, k + H @ V(.455 * d * (1 - .5 * max(0, -y_ - .15)), y_, z_), r_, CAT, H, .018, JANGGUT_G, 11, 8)
    for x, y_, z_, r_ in ((-.24, -.43, .33, .155), (.24, -.43, .33, .155), (-.12, -.50, .40, .150), (.12, -.50, .40, .150), (0, -.47, .44, .140)):
        bola(m, k + H @ V(x, y_, z_), r_, CAT, H, .020, JANGGUT_G, 13, 9)
    for d, L in ((-1, .50), (0, .74), (1, .50)):                               # tiga kepang
        c = [k + H @ V(.20 * d + .04 * d * u, -.53 - L * u * .86, .42 + .05 * sin(pi * u)) + (.9 * u * u) * s for u in np.linspace(0, 1, 7)]
        for i, p in enumerate(c[:-1]):
            bola(m, p, V(.088, .078, .078) * (1 - .05 * i), CAT, H @ roll(.3 * (-1) ** i), .016, JANGGUT_G, 11, 8)
        bola(m, c[-2], V(.100, .055, .095), CAT, H, .014, PERUNGGU, 13, 8)
        bola(m, c[-1], V(.055, .085, .055), CAT, H, .014, JANGGUT_G, 11, 8)
    for d in (-1, 1):                                                          # kumis
        q = np.array([muka(d * (.03 + .26 * u), -.115 - .05 * sin(pi * u) - .16 * u * u, 1.10, .045) for u in np.linspace(0, 1, 7)])
        juntai(m, q @ H.T + k, .062 * np.array([.7, 1, 1, .92, .75, .5, .08]), CAT, JANGGUT_G, .016, .75)


def wajah(m, k, H, nama, T, **a):
    _wajah(m, k, H, nama, T, **a)
    if nama != "gorr":
        return
    m_ = a.get("marah", 0.0) - a.get("sedih", 0.0)
    for d in (-1, 1):                                                          # alis tebal
        q = np.array([muka(d * (.045 + .215 * x), .150 + .030 * sin(pi * x) + (.05 * x - .025) * m_ * 1.6 + .03 * (a.get("mata", 1) - 1) + .03 * a.get("alis", 0), 1.10, .040) for x in np.linspace(0, 1, 6)])
        juntai(m, q @ H.T + k, .046 * np.array([.6, .95, 1, .95, .7, .1]), CAT, JANGGUT_G, .014, .7)
    bola(m, k + H @ muka(0, -.055, 1.10, .045), V(.078, .070, .062), CAT, H, .016, KULIT_G, 13, 9)


K.dandan, K.wajah = dandan, wajah


# ------------------------------------------------------------ kapak: titik nol = genggaman tangan kanan, +y ke arah mata kapak, x = arah tebas
LG, LP = 3.9, 2.0                                                              # panjang gagang ke kepala kapak dan ke pangkal
RG = .118                                                                      # jari-jari gagang


@lru_cache(None)
def kapak_():
    def g(m):
        m.rod(V(0, -LP, 0), V(0, LG + .55, 0), RG, CAT, 72, 13)
        m.rod(V(0, -LP, 0), V(0, LG + .55, 0), RG + .035, 3, 0, 13)
        for y in np.r_[np.arange(-.75, .76, .25)]:
            m.rod(V(-.10, y - .07, .075), V(.10, y + .07, .075), .030, CAT, LORENG_P, 6)
            m.rod(V(-.10, y + .07, -.075), V(.10, y - .07, -.075), .030, CAT, LORENG_P, 6)
        for y, r in ((-LP, .20), (LG + .62, .17)):
            bola(m, V(0, y, 0), V(r, r, r), CAT, eye3, .035, PERUNGGU, 13, 9)
        for y in (-1.1, 1.1, 2.2):
            putar(m, V(0, y, 0), [.10, .17, .17, .10], [-.07, -.06, .06, .07], CAT, PERUNGGU, garis=.03, n=17)
        kotak(m, V(0, LG, 0), (.62, 1.0, .46), CAT, PERUNGGU, eye3, .05)
        for d in (-1, 1):                                                      # dua mata kapak berbentuk bulan sabit
            t = np.linspace(-1, 1, 21)
            dalam = np.stack((.26 + .10 * np.abs(t), .42 * t), 1)
            luar = np.stack((1.62 - .42 * t * t, 1.52 * t), 1)
            for z in (-1, 1):
                u = np.linspace(0, 1, 7)
                q = np.array([[V(d * lerp(a[0], b[0], w), LG + lerp(a[1], b[1], w ** 1.25), z * .15 * (1 - w ** 1.6) + z * .004) for a, b in zip(dalam, luar)] for w in u])
                n = normals(q, False)
                if (n[3, 10] @ V(0, 0, 1)) * z < 0:
                    q = q[:, ::-1]
                    n = normals(q, False)
                m.add(q[:5], KROM, 0, n[:5], q[:5])
                m.add(q[4:], CAT, 89, n[4:], q[4:])
            e = [V(d * a, LG + b, 0) for a, b in luar]
            f = [V(d * a, LG + b, 0) for a, b in dalam]
            for L_ in (e, [f[0], *[lerp(f[0], e[0], w) * V(1, 1, 1) + V(0, .10 * sin(pi * w), 0) for w in (.25, .5, .75)], e[0]], [f[-1], *[lerp(f[-1], e[-1], w) - V(0, .10 * sin(pi * w), 0) for w in (.25, .5, .75)], e[-1]]):
                for a, b in zip(L_, L_[1:]):
                    m.rod(a, b, .042, 3, 0, 7)
                    m.ball(a, .042, 3, 0, n=7, m=5)
    return Bentuk(g)


@lru_cache(None)
def kapak_pecah():
    """Kepala kapak terbelah menjadi lima keping, gagang patah dua."""
    a, b = iris(kapak_(), V(0, LG - 1.25, 0), V(.12, 1, 0), (PENAMPANG_K, 0))
    kiri, kanan = iris(a, V(-.3, LG, 0), V(-1, .25, 0), (PENAMPANG_K, 0))
    k1, k2 = iris(kiri, V(-1, LG + .1, 0), V(.3, 1, 0), (PENAMPANG_K, 0))
    k3, k4 = iris(kanan, V(.8, LG - .15, 0), V(-.35, 1, 0), (PENAMPANG_K, 0))
    return [k1, k2, k3, k4], b


def kerangka_kapak(D, tebas):
    """Kolom: x = arah tebas (mata kapak), y = gagang, z."""
    y = unit(np.asarray(D, float))
    x = np.asarray(tebas, float)
    x = unit(x - y * (x @ y) + 1e-6)
    return np.column_stack((x, y, np.cross(x, y)))


def kapak(m, c, D, tebas):
    tabur(m, kapak_(), np.asarray(c, float), kerangka_kapak(D, tebas))
