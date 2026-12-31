"""Pasukan es Vorna dan raksasa es: bongkahan es bersegi dengan inti ungu. Memakai rangka gerak dan cetakan prajurit.py; yang pecah hanya es, tidak ada orang di dalamnya."""
from functools import lru_cache
from math import cos, pi, sin

import numpy as np
import genggaman as GG
import prajurit as Pj
from benda import Cetakan, kotak, tempel
from engine.core import Mesh, V, align, eye3, lerp, roll, rot, tilt, unit
from pantau import _kepala, tongkat
from salju import ES, SALJU_, UNGU_C
from tokoh import ARANG, CAT, HITAM, bola, putar

JAMBUL = (((0, .52, .05), (-.24, .34, 0), (.24, .34, 0)), ((-.34, .46, 0), (.34, .46, 0)), ((-.40, .62, 0), (.40, .62, 0), (0, .40, .1), (-.2, .42, -.1), (.2, .42, -.1)))
L_ = 9                                                                         # ragam 9 = raksasa es
PAN = dict(tombak=(1.25, 2.05), golok=(.30, 1.65), gada=(.45, 1.45))


def bong(m, a, b, r0, r1, v=0, garis=.034, n=7, depth=1.0):
    """Bongkah es bersegi dari a ke b."""
    d = np.asarray(b, float) - a
    L = float(np.linalg.norm(d))
    putar(m, a, [.01, .70 * r0, r0, r1, .70 * r1, .01], [-.45 * r0, -.42 * r0, .08 * L, .92 * L, L + .42 * r1, L + .45 * r1], ES, v, align(d / max(L, 1e-6)), depth, garis, n)


def duri(m, a, arah, L, r, v=2, garis=.022):
    putar(m, np.asarray(a, float), [.70 * r, r, .004], [-.12 * L, .10 * L, L], ES, v, align(unit(np.asarray(arah, float))), 1.0, garis, 6)


def _alat(m, jenis, y0=-9.0, y1=9.0, pusat=0.0):
    p, q = PAN[jenis]
    o = V(0, 0, 0)
    if jenis == "tombak":
        putar(m, o, [.01, .055, .055, .01], [-p, -p, q - .5, q - .5], CAT, ARANG, garis=.022, n=9)
        putar(m, o, [.02, .17, .13, .004], [q - .62, q - .42, q - .22, q + .10], ES, 2, eye3, .55, .026, 7)
        for d in (-1, 1):
            duri(m, V(.05 * d, q - .52, 0), V(d, .45, 0), .34, .06)
    elif jenis == "golok":
        putar(m, o, [.01, .058, .058, .01], [-p, -p, .24, .24], CAT, ARANG, garis=.022, n=9)
        putar(m, o, [.02, .16, .16, .02], [.20, .21, .30, .31], ES, 1, eye3, .6, .022, 7)
        putar(m, o, [.09, .15, .19, .12, .004], [.28, .50, 1.05, 1.42, q + .12], ES, 2, eye3, .26, .028, 7)
        for y in (.62, .95, 1.25):
            duri(m, V(.12, y, 0), V(1, .5, 0), .22, .05)
    else:
        putar(m, o, [.01, .060, .060, .01], [-p, -p, .80, .80], CAT, ARANG, garis=.022, n=9)
        putar(m, o, [.10, .27, .31, .24, .06], [.72, .84, 1.08, 1.34, 1.46], ES, 2, eye3, 1, .030, 7)
        for j in range(6):
            a = pi * j / 3
            duri(m, V(.24 * sin(a), 1.08, .24 * cos(a)), V(sin(a), .1, cos(a)), .26, .07)


def _muka_es(m, c, H, rasa, besar=1.0):
    """Celah helm gelap dengan dua mata ungu menyala."""
    P = lambda x, y, z: c + besar * (H @ V(x, y, z))
    putar(m, c, besar * np.array([.40, .492, .492, .40]), besar * np.array([-.115, -.11, .15, .155]), HITAM, 0, H @ rot(pi / 8), .97, 0, 9)
    for d in (-1, 1):
        t = -.32 * d if rasa != "takut" else .30 * d
        m.box(P(.165 * d, .02, .480), besar * V(.185, .085 if rasa != "takut" else .13, .03), UNGU_C, .85, H @ roll(-t))
        m.box(P(.165 * d, .02, .490), besar * V(.09, .040, .03), UNGU_C, 1.0, H @ roll(-t))


def badan(m, v, rig, ragam=0, rasa="galak", alat=None, bertopi=True, rinci=True, polos_=False, dua=1.0):
    """Pengganti prajurit.badan: tubuh es. Kerangka, genggaman, dan aturan senjatanya sama."""
    rks = ragam == L_
    hip, B, D, H = np.array(v[0:3], float), rig["B"], rig["D"], rig["H"]
    P, bd = (lambda x, y, z: hip + B @ V(x, y, z)), (lambda x, y, z: hip + D @ V(x, y, z))
    g = .020 if rks else .034
    tb = 1.42 if rks else 1.0
    for d, q in ((-1, v[6:9]), (1, v[9:12])):                                  # kaki
        a = P(.19 * d * tb, -.02, 0)
        q = np.array(q, float) + V(0, .12, 0)
        e = q - a
        L = .74
        n = float(np.linalg.norm(e))
        if n > 1.97 * L:
            q = a + e * 1.97 * L / n
            e = q - a
        t = rig["lutut"][d] - unit(e) * (rig["lutut"][d] @ unit(e))
        j = a + .5 * e + unit(t + 1e-6) * np.sqrt(max(L * L - .25 * float(e @ e), 0))
        bong(m, a, lerp(a, j, .90), .165 * tb, .135 * tb, 0, g)
        bong(m, lerp(a, j, 1.04), q, .150 * tb, .165 * tb, 1, g)
        Q = rig["telapak"][d]
        putar(m, q + Q @ V(0, -.12, .08), np.array([.02, .20, .19, .10, .01]) * tb, [0, .02, .12, .22, .23], ES, 0, Q, 1.45, g, 7)
        if rinci:
            duri(m, j + .06 * unit(t + 1e-6), unit(t + 1e-6) + V(0, .5, 0), .22 * tb, .07 * tb, 2, .7 * g)
    putar(m, hip, np.array([.02, .24, .33, .30, .02]) * tb, [-.20, -.16, .02, .24, .26], ES, 1, B, .82, g, 8)
    putar(m, hip, np.array([.02, .28, .40, .50, .44, .22, .02]) * tb, [.20, .22, .46, .78, .96, 1.06, 1.07], ES, 0, D, .74, g, 9)
    putar(m, hip + D @ V(0, 0, .02), np.array([.02, .33, .47, .42, .02]) * tb, [.50, .52, .76, .93, .94], ES, 1, D, .86, g, 7)
    c0 = bd(0, .70, .42 * tb)                                                  # inti ungu
    putar(m, c0 - D @ V(0, .15, 0), [.005, .105, .005], [0, .15, .32], UNGU_C, .75, D, .75, .024, 6)
    putar(m, c0 - D @ V(0, .06, -.02), [.005, .055, .005], [0, .07, .16], UNGU_C, 1.0, D, .9, 0, 6)
    c = bd(0, 1.10, .04) + H @ V(0, .36, .05)
    kb = .92 if rks else 1.0
    putar(m, c, kb * np.array([.02, .28, .44, .46, .40, .02]), kb * np.array([-.44, -.42, -.18, .12, .34, .36]), ES, 0, H @ rot(pi / 8), .95, g, 9)
    _kepala(m, c, H, gambar=lambda: _muka_es(m, c, H, rasa, kb))
    putar(m, c, kb * np.array([.47, .53, .50, .30, .02]), kb * np.array([.13, .15, .30, .50, .52]), ES, 1, H @ rot(pi / 8), .98, g, 9)
    for x, L, z in JAMBUL[2 if rks else ragam % 2]:
        duri(m, c + kb * (H @ V(x, .40 - .35 * abs(x), z)), H @ V(1.1 * x, 1, -.15), kb * L, kb * .105, 2, .8 * g)
    if rinci:                                                                  # janggut es
        for x in ((-.16, .16) if ragam % 2 else (-.12, 0, .12)):
            duri(m, c + kb * (H @ V(x, -.30, .34)), H @ V(.2 * x, -1, .12), kb * (.30 - .5 * abs(x)), kb * .06, 2, .7 * g)
    # lengan
    tg = []
    L, s_t = (.82 if rks else .56), .180                                       # raksasa berlengan panjang seperti kera
    q0 = [np.array(v[12:15], float), np.array(v[15:18], float)]
    for i in (0, 1):
        u = q0[i] - c
        n = np.linalg.norm(u)
        if n < .84:
            q0[i] = c + .84 * unit(u + V(0, -.02, .02))
    D_ = unit(np.array(v[18:21], float))
    ada = bool(alat) and alat != "kosong"
    bh = [bd(.46 * d * tb, .88, 0) for d in (-1, 1)]
    hn = [np.asarray(rig["siku"][d], float) for d in (-1, 1)]
    hasil, jenis = [None, None], [None, None]
    rg_ = .062
    if ada and ("alat" in rig or (alat == "tombak" and rasa == "galak")):
        y_, z_ = float(np.clip((q0[1] - hip) @ D[:, 1], -.1, 1.9)), float(np.clip((q0[1] - hip) @ D[:, 2], -.5, .95))
        at = float(np.clip((y_ - .85) / .7, 0, 1))
        at = at * at * (3 - 2 * at)
        q0[1] = bd(.56 + .08 * at, .30 + .22 * y_ + .75 * at, -.06 + .50 * z_)
        D_ = unit(D @ V(-.30 - .06 * at, .16 - .75 * at + .10 * (1 - at), 1))
        if "alat" in rig:
            c_, d_, w_ = rig["alat"]
            q0[1], D_ = lerp(q0[1], bd(*c_), w_), unit(lerp(D_, D @ unit(np.asarray(d_, float)), w_))
        _bebas_ = lambda *a: a[1]
    else:
        _bebas_ = Pj._bebas
    if ada:
        bl, dp = PAN[alat]
        if "alat" in rig:
            for _ in range(2):
                e_ = q0[1] + np.clip((c - q0[1]) @ D_, -bl, dp) * D_ - c
                e_ = e_ - D_ * (e_ @ D_)
                n_ = float(np.linalg.norm(e_))
                if n_ < .72:
                    q0[1] = q0[1] + unit(e_ + .22 * D[:, 0]) * (.72 - n_)
        D_ = _bebas_(q0[1], D_, dp, bl, [(c, .80), (bd(0, .75, 0), .56), (P(0, .2, 0), .46)])
        sk, w, u, cg = GG.lengan(bh[1], q0[1], D_, rg_, s_t, -1, L, hn[1])
        hasil[1], jenis[1] = (sk, w, u, cg), "gagang"
        if alat == "tombak" and dua > 0:
            (sk2, w2, u2, c2), e = GG.lengan_kedua(bh[0], cg, D_, rg_, s_t, 1, L, hn[0], .62)
            if e < .03:
                hasil[0], jenis[0] = (sk2, w2, u2, c2), "gagang"
    for i, d in enumerate((-1, 1)):
        a = bh[i]
        if hasil[i] is None:
            q = q0[i]
            e = q - a
            n = float(np.linalg.norm(e))
            if n > 1.97 * L:
                q = a + e * 1.97 * L / n
                e = q - a
            t = hn[i] - unit(e) * (hn[i] @ unit(e))
            j = a + .5 * e + unit(t + 1e-6) * np.sqrt(max(L * L - .25 * float(e @ e), 0))
            hasil[i] = (j, q, unit(q - j), q)
        j, q, u, cg = hasil[i]
        bong(m, a, lerp(a, j, .88), .150 * tb, .120 * tb, 0, g)
        bong(m, lerp(a, j, 1.02), lerp(j, q, .92), .120 * tb, .155 * tb, 1, g)
        putar(m, a + D @ V(.02 * d, .02, 0), np.array([.02, .25, .27, .14, .01]) * tb, [-.10, -.08, .06, .20, .21], ES, 1, D @ roll(-.35 * d), .95, g, 8)      # pelindung bahu
        for e_, L__ in ((V(.45 * d, 1, 0), .34), (V(1.0 * d, .55, 0), .26)):
            duri(m, a + D @ (.10 * e_ + V(.04 * d, .10, 0)), D @ e_, L__ * tb, .085 * tb, 2, .8 * g)
        if jenis[i] == "gagang":
            GG.kepal(m, cg, D_, u, rg_, s_t, (ES, 2), -d) if rinci else bola(m, cg, .125, ES, eye3, .022, 2, 9, 7)
        else:                                                                  # kepalan bongkah
            r = .27 if rks else .145
            putar(m, q - .6 * r * u, np.array([.02, .70, 1.0, .95, .60, .02]) * r, np.array([0, .05, .5, 1.3, 1.75, 1.80]) * r, ES, 2, align(u), .92, g, 8)
        tg.append(cg)
    if rinci:                                                                  # salju tipis di bahu dan kepala
        for d in (-1, 1):
            bola(m, bh[(d + 1) // 2] + D @ V(-.06 * d, .20 * tb, -.05), V(.15, .06, .15) * tb, SALJU_, D, .4 * g, 0, 9, 6)
    if ada:
        tongkat(m, tg[1], D_, 0, PAN[alat], gambar=lambda: tempel(m, alat_es(alat), tg[1], Pj.sumbu(D_)))
    return c, H, tg, D_


@lru_cache(None)
def alat_es(jenis):
    m = Mesh()
    _alat(m, jenis)
    return m


Pj.badan = badan                                                               # semua cetakan dan gerak prajurit.py kini memakai tubuh es


# ------------------------------------------------------------ pecah
@lru_cache(None)
def serpihan(j):
    """Lima bentuk pecahan bersegi: 0-2 bongkah, 3 lempeng, 4 duri; ukurannya sekitar 1."""
    q = np.random.default_rng(60 + j).random((4, 7))

    def g(m):
        if j == 4:
            duri(m, V(0, -.5, 0), V(0, 1, 0), 1.2, .22, 2, .05)
            return
        a = np.linspace(0, 2 * pi, 7)
        r = np.array([.02, .62, .95, .70, .02])
        y = np.array([-.62, -.55, .0, .50, .58]) * (.45 if j == 3 else 1)
        p = np.stack([np.stack((R * (1 + .5 * (np.r_[q[i % 4, :6], q[i % 4, 0]] - .5)) * np.sin(a), Y + .16 * (np.r_[q[(i + 1) % 4, :6], q[(i + 1) % 4, 0]] - .5) * (0 < i < 4), R * (1 + .5 * (np.r_[q[(i + 2) % 4, :6], q[(i + 2) % 4, 0]] - .5)) * np.cos(a)), 1) for i, (R, Y) in enumerate(zip(r, y))])
        from engine.core import normals
        n = normals(p)
        m.add(p, ES, (0, 1, 2, 0)[j], n, p)
        m.add(p * 1.07, 3, n=n)
    return Cetakan(g)


def tabur(m, cet, p, R, s):
    """Banyak salinan satu cetakan dengan putaran bebas. p (N,3), R (N,3,3), s (N,) atau (N,3)."""
    N, K = len(p), len(cet.v)
    if N == 0:
        return
    s = np.asarray(s, float)
    s = np.broadcast_to(s[:, None] if s.ndim == 1 else s, (N, 3))
    a = np.repeat(np.asarray(cet.v)[None], N, 0).astype("f4")
    a[:, :, :3] = np.einsum("nij,nkj->nki", R, a[:, :, :3] * s[:, None]) + p[:, None]
    a[:, :, 3:6] = np.einsum("nij,nkj->nki", R, a[:, :, 3:6])
    m.v.append(a.reshape(-1, 11))
    m.i.append((np.arange(N, dtype="i4")[:, None] * K + np.asarray(cet.i) + m.count).ravel())
    m.count += N * K


def putaran(w):
    """Vektor putaran (N,3) -> matriks (N,3,3)."""
    t = np.linalg.norm(w, axis=1, keepdims=True)
    k = w / np.maximum(t, 1e-9)
    K = np.zeros((len(w), 3, 3))
    K[:, 0, 1], K[:, 0, 2], K[:, 1, 0], K[:, 1, 2], K[:, 2, 0], K[:, 2, 1] = -k[:, 2], k[:, 1], k[:, 2], -k[:, 0], -k[:, 1], k[:, 0]
    s, c = np.sin(t)[:, :, None], (1 - np.cos(t))[:, :, None]
    return np.eye(3) + s * K + c * (K @ K)


#            letak di badan (x, y, z), ukuran
TUBUH = np.array([(0, 2.55, .05, .40), (-.17, 2.80, 0, .24), (.17, 2.85, 0, .24), (0, 2.05, 0, .36), (-.24, 1.92, .1, .27), (.24, 1.92, .1, .27), (0, 1.62, .05, .30), (0, 1.28, 0, .27), (-.52, 2.1, 0, .25), (.52, 2.1, 0, .25), (-.60, 1.72, .15, .17),
                  (.60, 1.72, .15, .17), (-.58, 1.35, .3, .17), (.58, 1.35, .3, .17), (-.18, .95, 0, .21), (.18, .95, 0, .21), (-.18, .5, 0, .19), (.18, .5, 0, .19), (-.2, .14, .08, .19), (.2, .14, .08, .19)])


def pecah(m, t, p0, yaw, v, benih=0, s=1.10, n=16, g=17.0, lantai=0.0, alat=None, laju=1.0, habis=(2.0, 2.7), sebar=1.0):
    """Prajurit es pecah berkeping di detik t = 0 dan terlempar searah v. n = kepingan kecil tambahan."""
    if t < 0 or t > habis[1]:
        return
    q = np.random.default_rng(benih + 311).random((9, len(TUBUH) + n))
    N = len(TUBUH) + n
    lok = np.concatenate((TUBUH[:, :3], np.stack((.9 * (q[0, :n] - .5), .3 + 2.6 * q[1, :n], .7 * (q[2, :n] - .5)), 1)))
    uk = np.concatenate((TUBUH[:, 3], .05 + .11 * q[3, :n] ** 2)) * s
    c0 = np.asarray(p0, float) + s * lok @ rot(yaw).T
    ps = np.asarray(p0, float) + V(0, 1.7 * s, 0)
    luar = c0 - ps
    luar = luar / np.maximum(np.linalg.norm(luar, axis=1, keepdims=True), .2)
    v0 = np.asarray(v, float) * (.45 + .85 * q[4])[:, None] * laju + sebar * luar * (1.4 + 3.4 * q[5])[:, None] + V(0, 1, 0) * (sebar * 2.6 * q[6])[:, None]
    dasar = lantai + .42 * uk
    tl = (v0[:, 1] + np.sqrt(v0[:, 1] ** 2 + 2 * g * np.maximum(.01, c0[:, 1] - dasar))) / g
    w = np.minimum(t, tl)
    p = c0 + v0 * w[:, None] - V(0, 1, 0) * (.5 * g * w * w)[:, None]
    e = np.maximum(0, t - tl)
    pant = .22 * np.abs(np.sin(pi * np.minimum(1, e / .26))) * (e < .26) + .06 * np.abs(np.sin(pi * np.clip((e - .26) / .16, 0, 1)))
    p[:, 1] += pant * (1 + 1.5 * uk)
    p[:, [0, 2]] += v0[:, [0, 2]] * (.10 * (1 - np.exp(-6 * e)))[:, None]
    putar_ = (w + .10 * (1 - np.exp(-6 * e)))
    W = (q[[7, 8, 3]].T - .5) * 2 * V(9, 7, 9) * putar_[:, None]
    besar_ = uk * (1 - np.clip((t - habis[0] + .35 * q[2]) / (habis[1] - habis[0]), 0, 1) ** 2)
    ok = (np.linalg.norm(p - m.eye, axis=1) > 1.5 + 2 * uk) & (besar_ > .015)
    R = putaran(W)
    jn = np.where(np.arange(N) < len(TUBUH), np.arange(N) * 7 % 3, np.where(q[0] > .55, 4, 3))
    jn[[8, 9]] = 1
    for j in range(5):
        i = ok & (jn == j)
        tabur(m, serpihan(j), p[i], R[i], besar_[i] * (1.12 if j < 3 else 1.3))
    if alat:                                                                   # senjatanya terpental utuh lalu tergeletak
        qa = q[:, 0]
        va = np.asarray(v, float) * .6 + V(4 * (qa[0] - .5), 4.5 + 2 * qa[1], 3 * (qa[2] - .5))
        a0 = np.asarray(p0, float) + s * (rot(yaw) @ V(.5, 1.6, .4))
        ta = (va[1] + np.sqrt(va[1] ** 2 + 2 * g * max(.01, a0[1] - .1))) / g
        x = min(t, ta)
        a = a0 + va * x - V(0, .5 * g * x * x, 0)
        a[1] = max(a[1], lantai + .10)
        k = 1 - x / ta
        f = 6.3 * qa[5] + (9 + 6 * qa[2]) * x
        D = V(cos(3 * qa[4]) * cos(f), sin(f), sin(3 * qa[4]) * cos(f))
        if k < .25:
            D = unit(D * V(1, k / .25, 1) + 1e-6)
        if np.linalg.norm(a - m.eye) > 2.6:
            tongkat(m, a, D, 0, PAN[alat], gambar=lambda: tempel(m, alat_es(alat), a, Pj.sumbu(D), s))
