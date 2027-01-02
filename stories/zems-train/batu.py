"""Raksasa batu dari dasar sungai: bongkahan batu berlumut, mata kuning menyala, kristal toska, dan sebatang pinus di bahunya."""
from functools import lru_cache
from math import cos, pi, sin

import halus as HL
import numpy as np
from engine.core import V, align, ease, eye3, lerp, normals, roll, rot, roundmesh, tilt, unit
from kota import BATU_R, NYALA_K
from potong import Bentuk, tabur
from tokoh import CAT, bola, putar


@lru_cache(None)
def bongkah(j, v=0, garis=.030):
    """Bongkah satuan berjari-jari 1, bersudut tumpul."""
    def g(m):
        q = np.random.default_rng(400 + j).random((9, 3))
        b = roundmesh(17, 11)
        b = np.sign(b) * np.abs(b) ** .62
        for k in range(9):                                                     # dipangkas beberapa bidang supaya bersegi
            n = unit(q[k] - .5)
            d = np.maximum(0, b @ n - (.80 + .12 * q[k, 0]))
            b = b - .85 * d[..., None] * n
        nn = normals(b)
        m.add(b, BATU_R, v, nn, b * 3 + 7 * j)
        m.add(b + garis * nn, 3, n=nn)
    return Bentuk(g)


def dua_ruas(a, c, L1, L2, tekuk):
    """Siku dari dua ruas panjang L1, L2 dengan arah tekuk."""
    d = c - a
    L = np.linalg.norm(d)
    u = d / max(L, 1e-6)
    L_ = min(L, .995 * (L1 + L2))
    x = (L1 * L1 - L2 * L2 + L_ * L_) / (2 * L_)
    h = np.sqrt(max(0, L1 * L1 - x * x))
    t = np.asarray(tekuk, float)
    t = unit(t - u * (t @ u) + 1e-6)
    return a + u * x + t * h


def raksasa_batu(m, c, yaw, kn, kr, lean=0.0, toleh=0.0, tunduk=0.0, rahang=0.0, mata=1.0, kepal=(1, 1), s=1.0, tekuk=(V(-1, -.4, 0), V(1, -.4, 0)), bank=0.0, T=0.0):
    """c = tengah dada (dunia), kn / kr = pusat kepalan kanan dan kiri (dunia). Mengembalikan kerangka: bahu, siku, kepalan, kepala."""
    if HL.merekam():
        return {}
    A = rot(yaw) @ roll(bank) @ tilt(lean)
    P = lambda x, y, z: c + s * (A @ V(x, y, z))
    isi = {}

    def t_(j, p, u, R, v=0):
        isi.setdefault((j, v), []).append((p, R, np.asarray(u, float) * s))
    t_(0, P(0, 0, 0), (4.3, 3.5, 2.9), A)                                      # dada, perut, pinggul
    t_(1, P(0, 1.6, -.4), (4.6, 2.2, 2.7), A, 1)
    t_(2, P(0, -3.8, -.2), (3.2, 2.2, 2.5), A)
    t_(3, P(0, -6.9, -.3), (3.9, 2.4, 2.9), A, 1)
    for d in (-1, 1):
        t_(4 + (d > 0), P(1.9 * d, .8, 2.1), (1.9, 1.5, 1.0), A @ rot(.25 * d), 1)
        t_(1, P(2.3 * d, -10.5, 0), (1.9, 3.4, 1.9), A)
        t_(2, P(2.5 * d, -16, .3), (2.1, 3.6, 2.2), A, 1)
    k = P(0, 5.1, 1.1)
    H = A @ rot(toleh) @ tilt(tunduk)
    q = lambda x, y, z: k + s * (H @ V(x, y, z))
    t_(5, q(0, .35, 0), (2.15, 1.9, 1.9), H, 1)                                 # kepala, alis, rahang
    t_(3, q(0, 1.15, 1.35), (2.05, .55, .85), H @ tilt(.18))
    t_(0, q(0, -1.15 - .75 * rahang, .75 + .1 * rahang), (1.75, .72, 1.35), H @ tilt(.30 * rahang), 1)
    t_(1, q(0, -.15, 1.95), (.55, .50, .45), H)
    rk = dict(kepala=k, H=H, bahu=[], siku=[], kepal=[])
    for i, (d, g) in enumerate(((-1, kn), (1, kr))):
        g = np.asarray(g, float)
        b = P(5.1 * d, 1.9, 0)
        e = dua_ruas(b, g, 6.6 * s, 6.9 * s, A @ tekuk[i])
        t_(2 + i, b, (2.3, 2.1, 2.1), A @ roll(-.3 * d), 1)
        for a_, c_, rr in ((b, e, (1.55, 1.5)), (e, g, (1.75, 1.95))):
            R = align(c_ - a_)
            n = 2
            L = np.linalg.norm(c_ - a_)
            for j in range(n):
                u = (j + .5) / n * .86 + (.10 if a_ is b else .02)
                t_((i * 2 + j + (a_ is e) * 3) % 6, lerp(a_, c_, u), (rr[j % 2], L / n / s * .58, rr[j % 2] * .95), R @ rot(j * 1.3), j % 2)
        t_(1, e, (1.45, 1.45, 1.45), A)
        R = align(g - e)                                                       # kepalan: y = arah lengan
        kp = kepal[i]
        t_(4, g, (1.9, 1.6, 1.75), R, 1)
        for j in range(4):
            x = -1.25 + .84 * j
            a1 = g + s * (R @ V(x, 1.15 + .55 * (1 - kp), 1.1 * kp - .1))
            t_(j, a1, (.47, lerp(1.05, .72, kp), .62), R @ tilt(1.1 * kp))
        t_(5, g + s * (R @ V(-1.5 * d, .3, 1.2)), (.55, .95, .55), R @ roll(.5 * d))
        rk["bahu"].append(b), rk["siku"].append(e), rk["kepal"].append(g)
    for (j, v), L in isi.items():
        tabur(m, bongkah(j, v), np.array([x[0] for x in L]), np.array([x[1] for x in L]), np.array([x[2] for x in L]) if len(L) != 3 else np.array([x[2] for x in L]))
    for d in (-1, 1):                                                          # mata menyala
        c_ = q(.82 * d, .42, 1.72)
        bola(m, c_, s * V(.50, .40, .22), CAT, H, .09 * s, 21, 15, 9)
        bola(m, c_ + s * (H @ V(0, 0, .14)), s * V(.34, .30 * mata + .02, .14), NYALA_K, H @ roll(-.25 * d * (mata < 1.15)), 0, 0, 13, 9)
    for x, y, z, L, a in ((-4.4, 3.4, -.6, 2.0, .5), (-5.6, 3.3, .2, 1.3, .9), (4.9, 3.5, -.8, 1.6, -.6)):           # kristal
        b = P(x, y, z)
        e = A @ unit(V(sin(-a) * .8, 1, -.2))
        R = align(e)
        putar(m, b, s * np.array([.34, .42, .30, .02]), s * L * np.array([-.1, .2, .75, 1.0]), NYALA_K, 4, R, garis=.07 * s, n=7)
    b = P(3.2, 3.3, -.6)                                                       # pinus kecil di bahu
    R = A
    m.rod(b - s * .5 * R[:, 1], b + s * .9 * R[:, 1], .16 * s, CAT, 8, 7)
    for j in range(3):
        putar(m, b + s * (.55 + .62 * j) * R[:, 1], s * np.array([.02, .95 - .24 * j, .02]), s * np.array([-.02, 0, 1.05]), CAT, (38, 54, 38)[j], R, garis=.07 * s, n=13)
    return rk


__all__ = ["raksasa_batu", "bongkah", "dua_ruas"]
