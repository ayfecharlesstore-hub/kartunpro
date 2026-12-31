"""Bangsa monster dan empat ras dunia: orc, troll, ogre, minotaur, harpy, goblin; elf, dwarf, valkyrie, manusia serigala; dan naga liar bersayap.
Semua memakai sikap 21 angka yang sama, dan bisa digerakkan rekaman (rasa["_rig"])."""
from functools import lru_cache
from math import cos, pi, sin

import numpy as np
from benda import Cetakan
from dosa import KULIT_PERSIK, KULIT_PUCAT, KULIT_SAWO, LILAC, MAWAR, MERAH_BARA, PLUM, TIRUS, ZAITUN
from ninja import (ABU, ARANG, BATA, BESI, CAT, COKELAT, EMAS, HIJAU, HITAM, JINGGA, KERTAS, KHEKI, KREM, KUNING, MERAH, MERAHMUDA, NAVY, PASIR_, PERAK, PIJAR, RAMBUT, SAGE, UBAN, UNGU, V, bola, ease, eye3, lerp, nyala, putar, roll, rot, tanduk, tilt, unit)
from pejuang import KHUSUS, _anggota, _arah, _bilah, _kepala, _lilit, bebas, jauh_kepala, turun_muka
from raja import lembar
from rekam import pose_klip
from tokoh import cepak, panjang, wajah

#        kulit, kain, dua, pundak(x,y), leher, dada, perut, kaki r, lengan (L, r), besar kepala
R_ = dict(
    orc=dict(kulit=22, kain=COKELAT, dua=BESI, px=.54, py=1.02, dada=.56, perut=.50, kr=.175, kL=.72, lL=.60, lr=.155, kep=1.0, s=1.18),
    troll=dict(kulit=TIRUS, kain=BATA, dua=KREM, px=.70, py=1.02, dada=.74, perut=.70, kr=.22, kL=.70, lL=.74, lr=.20, kep=1.05, s=1.75),
    ogre=dict(kulit=KULIT_SAWO, kain=PLUM, dua=KUNING, px=.66, py=.98, dada=.66, perut=.86, kr=.23, kL=.70, lL=.62, lr=.20, kep=.95, s=1.65),
    minotaur=dict(kulit=COKELAT, kain=MERAH, dua=EMAS, px=.64, py=1.06, dada=.68, perut=.50, kr=.185, kL=.74, lL=.62, lr=.180, kep=1.0, s=1.50),
    harpy=dict(kulit=KULIT_PERSIK, kain=PLUM, dua=MAWAR, px=.32, py=.94, dada=.34, perut=.27, kr=.085, kL=.74, lL=.58, lr=.072, kep=1.0, s=1.05),
    goblin=dict(kulit=HIJAU, kain=COKELAT, dua=MERAH, px=.32, py=.90, dada=.35, perut=.36, kr=.105, kL=.74, lL=.56, lr=.080, kep=1.16, s=.66),
    elf=dict(kulit=KULIT_PERSIK, kain=HIJAU, dua=KREM, px=.36, py=.92, dada=.38, perut=.31, kr=.110, kL=.74, lL=.56, lr=.086, kep=1.0, s=1.06),
    dwarf=dict(kulit=PASIR_, kain=BATA, dua=EMAS, px=.52, py=.92, dada=.55, perut=.56, kr=.190, kL=.74, lL=.56, lr=.140, kep=1.22, s=.78),
    bruna=dict(kulit=PASIR_, kain=TIRUS, dua=ABU, px=.44, py=.92, dada=.46, perut=.44, kr=.160, kL=.74, lL=.56, lr=.118, kep=1.16, s=.86),
    raja_dwarf=dict(kulit=PASIR_, kain=MERAH_BARA, dua=EMAS, px=.54, py=.92, dada=.57, perut=.60, kr=.195, kL=.74, lL=.56, lr=.140, kep=1.22, s=.92),
    valkyrie=dict(kulit=KULIT_PERSIK, kain=KERTAS, dua=EMAS, px=.40, py=.94, dada=.41, perut=.33, kr=.125, kL=.74, lL=.56, lr=.098, kep=1.0, s=1.10),
    sigrid=dict(kulit=KULIT_PERSIK, kain=KERTAS, dua=EMAS, px=.39, py=.94, dada=.40, perut=.32, kr=.122, kL=.74, lL=.56, lr=.096, kep=1.0, s=1.10),
    sorrel=dict(kulit=KULIT_PERSIK, kain=KREM, dua=EMAS, px=.35, py=.92, dada=.37, perut=.30, kr=.108, kL=.74, lL=.56, lr=.084, kep=1.0, s=1.05),
    ratu_elf=dict(kulit=KULIT_PERSIK, kain=KERTAS, dua=EMAS, px=.36, py=.92, dada=.38, perut=.30, kr=.100, kL=.645, lL=.56, lr=.086, kep=1.0, s=1.14),
    serigala=dict(kulit=12, kain=NAVY, dua=JINGGA, px=.46, py=.96, dada=.48, perut=.36, kr=.130, kL=.74, lL=.58, lr=.112, kep=1.0, s=1.10),
    raiga=dict(kulit=27, kain=MERAH, dua=KUNING, px=.44, py=.96, dada=.46, perut=.34, kr=.125, kL=.74, lL=.58, lr=.108, kep=1.02, s=1.08),
    induk=dict(kulit=28, kain=36, dua=EMAS, px=.40, py=.98, dada=.42, perut=.33, kr=.122, kL=.76, lL=.58, lr=.100, kep=1.0, s=1.22),
    singa=dict(kulit=31, kain=BATA, dua=EMAS, px=.52, py=.98, dada=.54, perut=.40, kr=.145, kL=.74, lL=.60, lr=.128, kep=1.02, s=1.20),
    raja_singa=dict(kulit=31, kain=MERAH_BARA, dua=EMAS, px=.58, py=1.0, dada=.60, perut=.46, kr=.160, kL=.76, lL=.62, lr=.140, kep=1.08, s=1.36),
    pangeran=dict(kulit=25, kain=5, dua=EMAS, px=.42, py=.94, dada=.43, perut=.34, kr=.122, kL=.74, lL=.58, lr=.104, kep=1.02, s=1.05),
    beruang=dict(kulit=14, kain=53, dua=KREM, px=.60, py=.98, dada=.64, perut=.62, kr=.185, kL=.68, lL=.60, lr=.160, kep=1.02, s=1.32),
    rusa=dict(kulit=50, kain=53, dua=KREM, px=.38, py=.96, dada=.40, perut=.33, kr=.108, kL=.78, lL=.58, lr=.090, kep=.94, s=1.14),
    kelinci=dict(kulit=KHEKI, kain=8, dua=KHEKI, px=.32, py=.90, dada=.34, perut=.34, kr=.110, kL=.70, lL=.56, lr=.082, kep=1.08, s=.86),
)


def _mata(m, c, H, x, y, z, r, w=0, marah=.35, buka=1.0, hitam=True):
    for d in (-1, 1):
        e = c + H @ V(x * d, y, z)
        Q = H @ rot(.35 * d) @ roll(marah * d)
        bola(m, e, V(r * 1.18, r * .84 * buka + .012, .05), HITAM, Q, 0, 0, 13, 8)
        bola(m, e + H @ V(0, 0, .018), V(r, r * .66 * buka + .006, .045), PIJAR, Q, 0, w, 13, 8)
        if hitam:
            bola(m, e + H @ V(-.012 * d, 0, .052), V(r * .26, r * .55 * buka + .004, .02), HITAM, Q, 0, 0, 9, 6)


def _mulut(m, c, H, y, z, w, buka, gigi=KREM, taring=(), dalam=MERAH_BARA):
    """Mulut bergerigi. buka 0..1; taring = [(x, panjang, dari bawah?)]."""
    h = .030 + .15 * buka
    x = np.linspace(-1, 1, 11)
    q = [c + H @ V(w * a, y - .5 * h + .05 * a * a * (1 - buka), z - .22 * w * a * a) for a in x]
    for i, (a, b) in enumerate(zip(q, q[1:])):
        e = .5 * h * (1 - .7 * abs(.5 * (x[i] + x[i + 1])) ** 2) + .014
        m.rod(a, b, e + .014, HITAM, 0, 8)
        if buka > .12:
            m.rod(a + H @ V(0, -.01, .022), b + H @ V(0, -.01, .022), .72 * e, CAT, dalam, 7)
    if buka > .12:
        for i in range(1, 10):
            for s in (-1, 1):
                tanduk(m, q[i] + H @ V(0, s * .48 * h, .030), H @ V(0, -s, .1), V(0, 0, 0), .055 + .03 * (i % 2), .024, gigi, 3, 5, .005)
    for a, L, bawah in taring:
        p = c + H @ V(w * a, y - (.5 * h if bawah else -.2 * h), z - .22 * w * a * a + .035)
        tanduk(m, p, H @ unit(V(.18 * np.sign(a), 1 if bawah else -1, .25)), H @ V(0, 0, -.12), L, .30 * L, gigi, 6, 8, .012)


def _bulu(m, a, arah, L, r, warna, garis=.012):
    putar(m, a, [r, 1.15 * r, .7 * r, .004], [-.05 * L, .25 * L, .68 * L, L], CAT, warna, _arah(unit(arah)), .55, garis, 7)


def kapak(m, a, D, L=1.5, s=1.0, dua=True, warna=BESI, tepi=None):
    X = unit(np.cross(D, V(.13, .2, .95)))
    m.rod(a - .55 * s * D, a + L * D, .050 * s, CAT, COKELAT, 8)
    m.rod(a - .55 * s * D, a + L * D, .074 * s, 3, 0, 8)
    for d in (-1, 1) if dua else (1,):
        o = a + (L - .28 * s) * D
        t = np.linspace(-1, 1, 9)
        luar = np.array([o + s * (.40 * w * D + d * (.50 - .15 * w * w) * X) for w in t])
        dalam = np.array([o + s * (.13 * w * D + d * .05 * X) for w in t])
        Z = unit(np.cross(D, X)) * .045 * s
        for e in (-1, 1):
            q = np.stack((dalam + e * Z, luar), 0)
            lembar(m, q, CAT, warna)
        for p, q in zip(luar, luar[1:]):
            m.rod(p, q, .030 * s, CAT if tepi is None else PIJAR, PERAK if tepi is None else tepi, 6)
        m.rod(dalam[0], luar[0], .034 * s, 3, 0, 6)
        m.rod(dalam[-1], luar[-1], .034 * s, 3, 0, 6)


def gada_kayu(m, a, D, L=1.7, r=.24):
    putar(m, a - .35 * D, [.02, .075, .09, r * .8, r, r * .9, .02], [0, .02, .5, .72 * L, L, L + .24, L + .30], CAT, COKELAT, _arah(D), 1, .03, 13)
    for i in range(9):
        b = 2.4 * i
        u = _arah(D) @ V(cos(b), 0, sin(b))
        tanduk(m, a + (.62 * L + .055 * i * L * .8) * D + r * .8 * u, u, V(0, 0, 0), .17, .05, BESI, 3, 6, .01)


def palu(m, a, D, L=1.35, s=1.0, warna=BESI):
    """Palu perang dwarf."""
    X = unit(np.cross(D, V(.13, .2, .95)))
    m.rod(a - .50 * s * D, a + L * D, .050 * s, CAT, COKELAT, 8)
    m.rod(a - .50 * s * D, a + L * D, .074 * s, 3, 0, 8)
    o = a + (L - .10 * s) * D
    _p = lambda u, r_, v, g: putar(m, o - u * X, [.01, r_, r_, .01], [0, .0, 2 * u, 2 * u], CAT, v, _arah(X), 1, g, 9)
    _p(.36 * s, .21 * s, warna, .024 * s)
    for d in (-1, 1):
        putar(m, o + (.36 * d - .045) * s * X, [.01, .245 * s, .245 * s, .01], [0, 0, .09 * s, .09 * s], CAT, EMAS, _arah(X), 1, .014 * s, 9)
    m.ball(a - .52 * s * D, .075 * s, CAT, EMAS, n=9, m=7)


def beliung(m, a, D, L=1.3, s=1.0):
    """Beliung penggali."""
    X = unit(np.cross(D, V(.13, .2, .95)))
    m.rod(a - .50 * s * D, a + L * D, .048 * s, CAT, COKELAT, 8)
    m.rod(a - .50 * s * D, a + L * D, .070 * s, 3, 0, 8)
    o = a + (L - .06) * D
    for d in (-1, 1):
        tanduk(m, o - .05 * d * X, d * X, -.55 * D, .72 * s, .085 * s, BESI, 6, 7, .018 * s)


def tombak(m, a, D, L=2.0, warna=BESI):
    m.rod(a - 1.0 * D, a + L * D, .042, CAT, COKELAT, 8)
    m.rod(a - 1.0 * D, a + L * D, .064, 3, 0, 8)
    putar(m, a + L * D, [.05, .13, .004], [-.02, .14, .55], CAT, warna, _arah(D), .35, .018, 9)


def perisai(m, c, N, r=.62, warna=KERTAS, tepi=EMAS):
    R = _arah(unit(N))
    putar(m, c, [.02, r * .7, r, r, .02], [.17, .12, 0, -.03, -.04], CAT, warna, R, 1, .024, 27)
    putar(m, c, [r * 1.02, r * 1.06, r * 1.02], [-.03, 0, .03], CAT, tepi, R, 1, .010, 27)
    bola(m, c + .17 * unit(N), V(.15, .15, .15), CAT, R, .016, tepi, 13, 9)
    for i in range(8):
        a = 2 * pi * i / 8
        m.rod(c + R @ V(.18 * sin(a), .16, .18 * cos(a)), c + R @ V(.86 * r * sin(a), .05, .86 * r * cos(a)), .022, CAT, tepi, 5)


def _rebah_busur(g, D, L, kepala, R=.60):
    """Untuk tokoh yang terlempar: kemiringan terkecil yang membuat busur dan talinya tidak masuk ke kepalanya."""
    D = unit(D)
    U0 = unit(np.cross(np.cross(D, V(0, 1, 0)), D) + 1e-6)
    n, t, baik = g - .32 * D, np.linspace(0, 1, 9)[:, None], (-9, 0)
    for x in (0, -.3, .3, -.6, .6, -.9, .9, -1.2, 1.2, -1.5, 1.5):
        U = cos(x) * U0 + sin(x) * np.cross(U0, D)
        d = float(np.linalg.norm(np.concatenate([n + t * (g + L * (e * U - .42 * D) - n) for e in (1, -1)]) - kepala, axis=1).min())
        if d > R:
            return x
        baik = max(baik, (d, x))
    return baik[1]


def busur_(m, c, D, tarik=0.0, L=1.0, warna=COKELAT, miring=0.0):
    """Busur elf; D arah tembak. miring = busur direbahkan ke sisi tangan penarik supaya talinya lewat di samping wajah."""
    D = unit(D)
    U = unit(np.cross(np.cross(D, V(0, 1, 0)), D) + 1e-6)
    U = cos(miring) * U + sin(miring) * np.cross(U, D)
    q = [c + L * (1.0 * t * U - (.42 * t * t) * D) + .10 * D * cos(3 * t) for t in np.linspace(-1, 1, 15)]
    for i, (a, b) in enumerate(zip(q, q[1:])):
        r = .045 * (1.15 - abs(i - 6.5) / 9)
        m.rod(a, b, r, CAT, warna, 7)
        m.rod(a, b, r + .02, 3, 0, 7)
    n = c - (.32 + .55 * tarik) * D
    for e in (q[0], q[-1]):
        m.rod(e, n, .010, PIJAR, 7, 4)
        bola(m, e, V(.06, .06, .06), CAT, eye3, .010, EMAS, 9, 6)
    if tarik > .05:
        m.rod(n, c + .75 * D, .018, CAT, KREM, 5)
        tanduk(m, c + .72 * D, D, V(0, 0, 0), .22, .06, PERAK, 3, 6, .010)
        for s in (-1, 1):
            m.rod(n + .05 * D, n + .22 * D + .06 * s * U, .016, CAT, HIJAU, 4)
    return n


def _kepala_orc(m, c, H, T, r, G, k):
    buka = r.get("buka", 0.0)
    bola(m, c + H @ V(0, .06, -.02), V(.46, .46, .46), CAT, H, .034, k, 23, 15)
    bola(m, c + H @ V(0, -.24, .13), V(.44, .27 + .05 * buka, .38), CAT, H, .034, k, 23, 13)
    m.rod(c + H @ V(-.30, .17, .40), c + H @ V(0, .10, .47), .085, CAT, k, 9)
    m.rod(c + H @ V(.30, .17, .40), c + H @ V(0, .10, .47), .085, CAT, k, 9)
    for d in (-1, 1):
        m.rod(c + H @ V(.34 * d, .20, .40), c + H @ V(.05 * d, .09, .50), .040, HITAM, 0, 7)
        tanduk(m, c + H @ V(.44 * d, .03, -.02), H @ unit(V(d, .35, -.25)), H @ V(0, .3, 0), .42, .12, k, 6, 8, .022)
        m.ball(c + H @ V(.045 * d, -.045, .525), .026, HITAM, 0, n=6, m=5)
    bola(m, c + H @ V(0, -.03, .47), V(.11, .075, .075), CAT, H, .016, k, 13, 8)
    _mata(m, c, H, .18, .045, .42, .078, r.get("cahaya", 3), .35, r.get("mata", 1.0))
    _mulut(m, c, H, -.21, .485, .27, buka, KREM, ((-.68, .28, True), (.68, .28, True)))
    cat = r.get("cat", MERAH)
    if cat is not None:
        for d in (-1, 1):
            m.rod(c + H @ V(.25 * d, -.06, .43), c + H @ V(.36 * d, -.22, .33), .030, CAT, cat, 6)
    j = r.get("rupa", 0) % 3
    if j == 0:                                                                 # kucir hitam
        bola(m, c + H @ V(0, .48, -.08), V(.15, .12, .15), CAT, H, .02, ARANG, 13, 8)
        for i in range(4):
            _bulu(m, c + H @ V(.03 * (i - 1.5), .54, -.10), H @ V(.10 * (i - 1.5), .5 + .1 * sin(3 * T + i), -.9), .55, .085, ARANG)
    elif j == 1:                                                               # helm besi bertanduk
        putar(m, c, [.50, .53, .50, .34, .02], [.16, .20, .36, .54, .60], CAT, BESI, H, 1, .026, 21)
        for d in (-1, 1):
            tanduk(m, c + H @ V(.44 * d, .34, 0), H @ unit(V(d, .5, .1)), H @ V(-.2 * d, .9, 0), .62, .105, KREM, 8, 9, .02)
    else:                                                                      # jambul duri
        for i in range(6):
            a = -.7 + .42 * i
            tanduk(m, c + H @ V(0, .46 * cos(a), -.04 - .46 * sin(a) * .9), H @ unit(V(0, cos(a), -.2 - sin(a))), V(0, 0, 0), .34, .09, MERAH_BARA, 4, 7, .014)


def _kepala_troll(m, c, H, T, r, G, k):
    buka = r.get("buka", 0.0)
    c = c + H @ V(0, -.06, .16)
    bola(m, c + H @ V(0, .06, -.02), V(.44, .40, .42), CAT, H, .034, k, 23, 15)
    bola(m, c + H @ V(0, -.25, .13), V(.52, .28 + .05 * buka, .40), CAT, H, .034, k, 23, 13)
    q = [c + H @ V(0, .10 - .13 * t - .14 * t * t, .38 + .46 * t) for t in np.linspace(0, 1, 6)]                                                     # hidung panjang
    for i, (a, b) in enumerate(zip(q, q[1:])):
        m.rod(a, b, .10 + .018 * i, CAT, k, 9)
        m.rod(a, b, .128 + .018 * i, 3, 0, 9)
    bola(m, q[-1], V(.19, .17, .17), CAT, H, .026, KULIT_PUCAT, 13, 9)
    for d in (-1, 1):
        m.rod(c + H @ V(.34 * d, .24, .33), c + H @ V(.05 * d, .16, .41), .075, CAT, KULIT_PUCAT, 8)
        tanduk(m, c + H @ V(.42 * d, .02, 0), H @ unit(V(d, -.1, -.1)), H @ V(0, -.6, 0), .55, .15, k, 7, 8, .024)
    _mata(m, c, H, .20, .07, .39, .062, r.get("cahaya", 3), .15, r.get("mata", 1.0))
    _mulut(m, c, H, -.25, .50, .36, buka, KREM, ((-.72, .20, True), (.72, .24, True), (-.2, .13, True), (.30, .15, True)))
    for i in range(9):                                                         # rambut lumut
        a = -1.5 + 3.0 * i / 8
        _bulu(m, c + H @ V(.34 * sin(a), .38 - .10 * abs(a), -.08), H @ V(.8 * sin(a), .25 + .1 * sin(2 * T + i), -.6), .52, .11, (ZAITUN, HIJAU)[i % 2], .014)


def _kepala_ogre(m, c, H, T, r, G, k):
    buka = r.get("buka", 0.0)
    bola(m, c + H @ V(0, .02, 0), V(.44, .44, .43), CAT, H, .034, k, 23, 15)
    bola(m, c + H @ V(0, -.24, .08), V(.47, .27 + .05 * buka, .40), CAT, H, .034, k, 23, 13)
    for d in (-1, 1):
        bola(m, c + H @ V(.47 * d, -.02, -.02), V(.08, .15, .11), CAT, H @ roll(-.3 * d), .02, k, 11, 8)
        m.ball(c + H @ V(.52 * d, -.14, 0), .05, CAT, EMAS, n=9, m=7)
        m.rod(c + H @ V(.32 * d, .20 + .05 * r.get("terpikat", 0), .35), c + H @ V(.08 * d, .17 + .09 * r.get("terpikat", 0), .44), .050, CAT, HITAM_, 7)
    bola(m, c + H @ V(0, -.04, .46), V(.17, .13, .12), CAT, H, .02, KULIT_PERSIK, 13, 9)
    if r.get("terpikat", 0) > .3:                                              # mata berputar merah muda
        for d in (-1, 1):
            for rr, w, z in ((.105, 7, .40), (.078, 1, .425), (.050, 7, .445), (.024, 1, .460)):
                bola(m, c + H @ V(.18 * d, .06, z), V(rr, rr, .03), PIJAR, H @ rot(.3 * d), .012 if rr > .1 else 0, w, 15, 8)
    else:
        _mata(m, c, H, .18, .06, .40, .070, r.get("cahaya", 3), .12, r.get("mata", 1.0))
    _mulut(m, c, H, -.22, .46, .28, buka, KREM, ((-.55, .17, True), (.62, .14, True)))
    for i in range(3):
        _bulu(m, c + H @ V(.05 * (i - 1), .44, -.05), H @ V(.35 * (i - 1), 1, -.3), .34, .06, ARANG)


HITAM_ = PLUM


def _kepala_minotaur(m, c, H, T, r, G, k):
    buka = r.get("buka", 0.0)
    bola(m, c + H @ V(0, .08, -.02), V(.42, .42, .42), CAT, H, .034, k, 23, 15)
    bola(m, c + H @ V(0, -.16, .30), V(.29, .25, .36), CAT, H, .030, k, 21, 13)
    bola(m, c + H @ V(0, -.20, .52), V(.27, .19, .17), CAT, H, .026, KREM, 21, 13)
    if buka > .1:
        _mulut(m, c, H, -.33, .56, .19, buka, KERTAS)
    for d in (-1, 1):
        bola(m, c + H @ V(.11 * d, -.14, .675), V(.045, .035, .03), HITAM, H, 0, 0, 9, 6)
        tanduk(m, c + H @ V(.30 * d, .36, -.02), H @ unit(V(d, .20, .05)), H @ V(-.25 * d, 1.1, .15), 1.0, .15, KREM, 10, 11, .026)
        tanduk(m, c + H @ V(.40 * d, .14, -.05), H @ unit(V(d, -.1, -.1)), H @ V(0, -.4, 0), .34, .11, k, 5, 8, .02)
        m.rod(c + H @ V(.32 * d, .26, .30), c + H @ V(.07 * d, .15, .40), .055, CAT, ARANG, 7)
    a = np.linspace(0, 2 * pi, 13)
    q = [c + H @ V(.095 * sin(x), -.27 + .095 * cos(x), .70) for x in a]                                                                                # cincin hidung
    for x, y in zip(q, q[1:]):
        m.rod(x, y, .024, CAT, EMAS, 6)
    _mata(m, c, H, .22, .08, .34, .066, r.get("cahaya", 2), .4, r.get("mata", 1.0))
    for i in range(11):
        w = -1.3 + 2.6 * i / 10
        _bulu(m, c + H @ V(.30 * sin(w), .36 - .12 * abs(w), .10 * cos(w)), H @ V(.7 * sin(w), .3, -.7 if i % 2 else .3), .36, .10, ARANG, .014)


def _kepala_wajah(rupa):
    def g(m, c, H, T, r, G, k):
        _kepala(m, c, H, k)
        w = {q: r[q] for q in ("buka", "senyum", "mata", "marah", "sedih", "alis", "lirik", "tawa") if q in r}
        if rupa == "harpy":
            wajah(m, c, H, "lin", T, **{**dict(senyum=-.1, mata=.95, marah=.45), **w})
            for i in range(15):                                                # rambut bulu
                a = -2.3 + 4.6 * i / 14
                _bulu(m, c + H @ V(.40 * sin(a), .30 + .12 * cos(a), -.34 * abs(cos(.5 * a)) + .16 * (abs(a) > 1.4)), H @ V(1.0 * sin(a), .55 * cos(a) + .1 * sin(3 * T + i), -.8), .62, .12, (PLUM, MAWAR, TIRUS)[i % 3], .014)
            cepak(m, c, H, PLUM)
            if r.get("ratu"):
                putar(m, c + H @ V(0, .34, 0), [.42, .45, .44], [-.02, .02, .13], CAT, EMAS, H, .95, .016, 25)
                for i in range(7):
                    a = -1.5 + 3.0 * i / 6
                    tanduk(m, c + H @ V(.43 * sin(a), .46, .41 * cos(a)), H @ unit(V(.2 * sin(a), 1, .2 * cos(a))), V(0, 0, 0), .24 + .14 * cos(a), .06, EMAS, 4, 6, .010)
                bola(m, c + H @ V(0, .40, .45), V(.055, .075, .04), PIJAR, H, .012, r.get("batu", 1), 11, 8)
        elif rupa == "goblin":
            wajah(m, c, H, "lin", T, **{**dict(senyum=-.25, mata=1.25, sedih=.5, alis=.5), **w})
            bola(m, c + H @ V(0, -.09, .53), V(.075, .065, .12), CAT, H, .018, k, 13, 9)
            for d in (-1, 1):                                                  # telinga lebar
                tl = r.get("telinga", 0.0)
                n = H @ unit(V(d, .30 - .9 * tl, -.25))
                putar(m, c + H @ V(.42 * d, .0, -.04), [.10, .19, .155, .06, .004], [-.06, .20, .45, .72, .88], CAT, k, _arah(n), .35, .024, 13)
                putar(m, c + H @ V(.42 * d, .0, .015), [.05, .12, .09, .004], [0, .20, .42, .66], CAT, KULIT_PERSIK, _arah(n), .30, 0, 11)
            for d in (-1, 1):
                tanduk(m, c + H @ V(.07 * d, -.265, .46), H @ V(0, 1, .2), V(0, 0, 0), .07, .025, KERTAS, 3, 6, .008)
            for i in range(3):
                _bulu(m, c + H @ V(.05 * (i - 1), .47, .02), H @ V(.35 * (i - 1), 1, .1), .26, .045, ARANG)
        elif rupa == "elf":
            wajah(m, c, H, "lin", T, **{**dict(senyum=.05, mata=1.0, marah=.2), **w})
            for d in (-1, 1):
                tanduk(m, c + H @ V(.46 * d, .0, -.02), H @ unit(V(d, .55 - .8 * r.get("telinga", 0), -.35)), H @ V(0, .3, 0), .48, .10, k, 6, 8, .020)
            jenis = r.get("jenis", "elf")
            rambut = {"sorrel": JINGGA, "ratu_elf": UBAN}.get(jenis, (KUNING, COKELAT, UBAN)[r.get("rupa", 0) % 3])
            if jenis == "sorrel":                                              # rambut merah bata, kepang panjang tertiup angin
                cepak(m, c, H, rambut)
                bola(m, c + H @ V(0, .02, -.15), V(.50, .47, .40), CAT, H, .022, rambut, 21, 13)
                bola(m, c + H @ V(0, -.24, -.24), V(.36, .30, .24), CAT, H, .020, rambut, 17, 11)
                for d in (-1, 1):
                    for i in range(3):
                        _bulu(m, c + H @ V((.40 + .04 * i) * d, .20 - .10 * i, .24 - .14 * i), H @ V(.35 * d, -1, .12), .50 + .08 * i, .10, rambut, .014)
                for i, (x, z, dx) in enumerate(((-.26, .38, -.5), (-.05, .46, -.15), (.18, .42, .45))):
                    _bulu(m, c + H @ V(x, .34, z), H @ V(dx, -.35, .85), .34, .10, rambut, .014)
                a = np.asarray(r.get("angin", (0, 0, 0)), float)
                p = c + H @ V(.05, .12, -.46)
                for i in range(9):                                             # kepang
                    q = p + .165 * unit(H @ V(.10 * sin(3 * T - .6 * i), -1.0, -.30 + .05 * i) + a * (.25 + .16 * i))
                    bola(m, .5 * (p + q), V(.135 - .007 * i, .115, .125 - .007 * i), CAT, eye3, .018, rambut if i % 2 else BATA, 11, 8)
                    p = q
                m.rod(p, p + .08 * unit(p - c), .075, CAT, HIJAU, 8)
                _bulu(m, p, unit(p - c) + V(0, -.3, 0), .26, .08, rambut, .012)
                for d in (-1, 1):                                              # jepit daun emas
                    for i in range(3):
                        _bulu(m, c + H @ V(.47 * d, .20 + .05 * i, .20 - .06 * i), H @ V(.6 * d, .6 + .25 * i, .45 - .5 * i), .26, .065, EMAS if i == 1 else HIJAU, .010)
                bola(m, c + H @ V(0, .30, .475), V(.040, .055, .03), PIJAR, H, .010, 5, 9, 7)
            else:
                panjang(m, c, H, rambut)
                for i in range(5):
                    _bulu(m, c + H @ V(-.5 + .25 * i, .27 + .03 * (i % 2), .10 + .32 * (1 - abs(i - 2) / 2.2)), H @ V(.2 * (i - 2), .7, .3), .20, .06, HIJAU if jenis == "elf" else EMAS, .010)
            if jenis == "ratu_elf":                                            # mahkota tanduk rusa emas
                putar(m, c, [.545, .565, .545], [.20, .235, .27], CAT, EMAS, H, .985, .012, 25)
                bola(m, c + H @ V(0, .27, .56), V(.06, .09, .035), PIJAR, H, .012, 5, 11, 8)
                for d in (-1, 1):
                    q = [c + H @ V((.26 + .34 * u + .10 * sin(3 * u)) * d, .36 + .74 * u, .12 - .22 * u) for u in np.linspace(0, 1, 7)]
                    for i, (x, y) in enumerate(zip(q, q[1:])):
                        m.rod(x, y, .046 - .005 * i, CAT, EMAS, 7)
                        m.rod(x, y, .066 - .005 * i, 3, 0, 7)
                    for i in (2, 4):
                        tanduk(m, q[i], H @ unit(V(-.35 * d, .8, .35)), V(0, 0, 0), .30, .036, EMAS, 5, 7, .010)
                        tanduk(m, q[i], H @ unit(V(.8 * d, .6, .1)), V(0, 0, 0), .24, .034, EMAS, 5, 7, .010)
        elif rupa == "dwarf":
            jenis, n = r.get("jenis", "dwarf"), int(r.get("rupa", 0))
            wajah(m, c, H, "lin", T, **{**dict(senyum=.2, mata=1.0, marah=.4), **w})
            rb = {"bruna": COKELAT, "raja_dwarf": UBAN}.get(jenis, (JINGGA, COKELAT, UBAN, ARANG)[n % 4])
            rb = r.get("rambut", rb)
            cepak(m, c, H, rb)
            helm = jenis == "dwarf" and n % 2 == 0
            if helm:
                putar(m, c, [.55, .58, .55, .38, .02], [.20, .24, .40, .56, .62], CAT, BESI, H, 1, .024, 21)
                putar(m, c, [.565, .595, .565], [.19, .24, .29], CAT, EMAS if n % 4 else PERAK, H, 1, .010, 21)
                tanduk(m, c + H @ V(0, .60, 0), H @ V(0, 1, 0), V(0, 0, 0), .22, .08, EMAS, 3, 7, .014)
            elif jenis == "dwarf":
                putar(m, c, [.55, .575, .55], [.17, .22, .28], CAT, COKELAT if n % 4 == 3 else BATA, H, .985, .012, 21)
            if jenis == "bruna":                                               # ikat kepala kulit berbatu, dua kepang panjang bergelang batu
                bola(m, c + H @ V(0, .02, -.14), V(.51, .48, .42), CAT, H, .022, rb, 21, 13)
                putar(m, c, [.548, .572, .572, .548], [.155, .165, .265, .275], CAT, TIRUS, H, .985, .014, 25)
                bola(m, c + H @ V(0, .215, .565), V(.075, .070, .035), CAT, H, .012, ABU, 7, 5)
                for i, (x, z, dx) in enumerate(((-.30, .36, -.6), (-.08, .46, -.2), (.16, .44, .4))):
                    _bulu(m, c + H @ V(x, .36, z), H @ V(dx, -.30, .85), .30, .11, rb, .014)
                a = np.asarray(r.get("angin", (0, 0, 0)), float)
                for d in (-1, 1):
                    p = c + H @ V(.47 * d, -.12, .10)
                    for i in range(8):
                        q = p + .165 * unit(H @ V(.10 * d, -1, .26 - .05 * i) + V(.05 * sin(3 * T + i), 0, 0) + a * (.15 + .14 * i))
                        bola(m, .5 * (p + q), V(.135 - .006 * i, .110, .125 - .006 * i), CAT, eye3, .018, rb if i not in (3, 6) else ABU, 11, 8)
                        p = q
                    _bulu(m, p, unit(p - c) + V(0, -.5, 0), .24, .09, rb, .012)
                for d in (-1, 1):                                              # bintik di pipi
                    for x, y in ((.22, -.10), (.29, -.13), (.26, -.06)):
                        m.ball(c + H @ V(x * d, y, .425 - .10 * (x - .22)), .013, CAT, BATA, n=5, m=4)
            elif jenis == "raja_dwarf" or n % 3 != 2:                          # janggut tebal
                L = 1.0 if jenis == "raja_dwarf" else .62
                for k_, y0 in ((9, -.30), (7, -.36)):
                    for i in range(k_):
                        a = -1.25 + 2.5 * i / (k_ - 1)
                        _bulu(m, c + H @ V(.42 * sin(a), y0 + .16 * abs(sin(a)) ** 2, .40 * cos(a)), H @ V(-.10 * sin(a), -1, .34 + .05 * sin(2.4 * T + i)), L * (1.05 - .34 * abs(sin(a))), .15, rb, .016)
                if jenis == "raja_dwarf":
                    for d in (-1, 1):
                        m.rod(c + H @ V(.17 * d, -.98, .60), c + H @ V(.17 * d, -1.08, .62), .10, CAT, EMAS, 9)
                        _bulu(m, c + H @ V(.09 * d, .155 + .055 * r.get("sedih", 0), .47), H @ V(d, .22 - .62 * r.get("sedih", 0), -.1), .26, .055, rb, .010)
            else:
                for d in (-1, 1):                                              # dua kepang tebal
                    p = c + H @ V(.42 * d, -.10, .16)
                    for i in range(6):
                        q = p + .15 * unit(H @ V(.08 * d, -1, .10) + V(.06 * sin(4 * T + i), 0, 0))
                        bola(m, .5 * (p + q), V(.115 - .008 * i, .10, .105 - .008 * i), CAT, eye3, .018, rb, 11, 8)
                        p = q
                    m.rod(p, p + V(0, -.07, 0), .07, CAT, EMAS, 8)
            if jenis == "raja_dwarf" and r.get("mahkota", 1):
                putar(m, c + H @ V(0, .26, -.02), [.50, .56, .57, .54], [-.04, .0, .16, .20], CAT, EMAS, H, .97, .020, 27)
                for i in range(9):
                    a = 2 * pi * i / 9
                    tanduk(m, c + H @ V(.54 * sin(a), .44, .52 * cos(a) - .02), H @ unit(V(.12 * sin(a), 1, .12 * cos(a))), V(0, 0, 0), .24 + .14 * (cos(a) > .9), .085, EMAS, 4, 6, .012)
                bola(m, c + H @ V(0, .34, .545), V(.075, .090, .04), CAT, H, .012, MERAH, 9, 6)
            em = r.get("emas", 0.0)                                            # mata berisi emas
            if em > .03:
                k_ = min(1.0, em)
                for d in (-1, 1):
                    e = c + H @ V(.155 * d, .0, .482)
                    Q = H @ rot(.25 * d)
                    bola(m, e, V(.118, .125, .035) * k_, CAT, Q, .014 * k_, EMAS, 17, 9)
                    bola(m, e + H @ V(0, 0, .022), V(.088, .095, .025) * k_, PIJAR, Q, 0, 3, 15, 8)
                    bola(m, e + H @ V(.025, .035, .042), V(.026, .030, .014) * k_, PIJAR, Q, 0, 7, 9, 6)
        elif rupa == "valkyrie":
            wajah(m, c, H, "lin", T, **{**dict(senyum=-.05, mata=.95, marah=.45), **w})
            sg = r.get("jenis") == "sigrid"
            rb = KREM if sg else (KUNING, COKELAT, JINGGA, RAMBUT)[int(r.get("rupa", 0)) % 4]
            a_ = np.asarray(r.get("angin", (0, 0, -.2)), float)
            if sg:                                                             # rambut pirang pucat, dua kepang di pelipis, satu kepang panjang, mahkota sayap emas
                cepak(m, c, H, rb)
                bola(m, c + H @ V(0, .03, -.15), V(.51, .48, .41), CAT, H, .022, rb, 21, 13)
                bola(m, c + H @ V(0, -.22, -.24), V(.38, .30, .24), CAT, H, .020, rb, 17, 11)
                for i, (x, z, dx) in enumerate(((-.28, .37, -.5), (-.08, .46, -.2), (.16, .44, .45))):
                    _bulu(m, c + H @ V(x, .35, z), H @ V(dx, -.30, .85), .32, .10, rb, .014)
                p = c + H @ V(0, .10, -.48)
                for i in range(9):
                    q = p + .175 * unit(H @ V(.08 * sin(3 * T - .6 * i), -1.0, -.35 + .04 * i) + a_ * (.25 + .16 * i))
                    bola(m, .5 * (p + q), V(.145 - .007 * i, .12, .135 - .007 * i), CAT, eye3, .018, rb if i % 3 else KUNING, 11, 8)
                    p = q
                _bulu(m, p, unit(p - c) + V(0, -.3, 0), .28, .09, rb, .012)
                for d in (-1, 1):
                    p = c + H @ V(.44 * d, .06, .22)
                    for i in range(4):
                        q = p + .12 * unit(H @ V(.10 * d, -1, .05) + .5 * a_)
                        bola(m, .5 * (p + q), V(.068, .075, .062), CAT, eye3, .014, rb, 9, 6)
                        p = q
                    m.rod(p, p + V(0, -.05, 0), .055, CAT, EMAS, 7)
                putar(m, c, [.548, .572, .572, .548], [.165, .175, .255, .265], CAT, EMAS, H, .985, .014, 25)
                bola(m, c + H @ V(0, .23, .565), V(.070, .100, .040), PIJAR, H, .012, 3, 11, 8)
                for d in (-1, 1):
                    for i in range(6):
                        _bulu(m, c + H @ V(.54 * d, .17 + .045 * i, .10 - .06 * i), H @ V(.42 * d, 1.0 - .20 * i, -.35 - .17 * i), .86 - .10 * i, .085, (EMAS, KERTAS)[i % 2], .016)
                m.rod(c + H @ V(.235, -.11, .428), c + H @ V(.285, -.20, .385), .009, CAT, BATA, 5)   # bekas luka lama di pipi
            else:
                panjang(m, c, H, rb)
                hl = r.get("helm", 1.0)
                if hl > .5:
                    putar(m, c, [.535, .565, .55, .38, .02], [.17, .21, .38, .56, .62], CAT, PERAK, H, 1, .024, 21)
                    putar(m, c, [.55, .58, .55], [.17, .215, .26], CAT, EMAS, H, 1, .010, 21)
                    bola(m, c + H @ V(0, .26, .56), V(.06, .09, .04), PIJAR, H, .012, 7, 11, 8)
                    for d in (-1, 1):                                          # sayap helm
                        for i in range(5):
                            _bulu(m, c + H @ V(.53 * d, .20 + .05 * i, .04 - .07 * i), H @ V(.38 * d, 1.0 - .17 * i, -.42 - .16 * i), .74 - .09 * i, .085, (KERTAS, KREM)[i % 2], .016)
                else:
                    cepak(m, c, H, rb)
    return g


def _kepala_serigala(m, c, H, T, r, G, k):
    buka = r.get("buka", 0.0)
    bola(m, c + H @ V(0, .06, -.02), V(.44, .42, .42), CAT, H, .032, k, 23, 15)
    bola(m, c + H @ V(0, -.12, .34), V(.21, .165, .34), CAT, H, .028, KERTAS, 19, 12)
    bola(m, c + H @ V(0, -.23 - .09 * buka, .30), V(.17, .085, .28), CAT, H @ tilt(.45 * buka), .022, KERTAS, 17, 9)
    bola(m, c + H @ V(0, -.05, .665), V(.075, .055, .055), HITAM, H, 0, 0, 11, 8)
    for d in (-1, 1):
        for z, L in ((.58, .10), (.44, .07)):
            tanduk(m, c + H @ V(.11 * d, -.19, z), H @ V(0, -1, .1), V(0, 0, 0), L, .028, KERTAS, 3, 6, .008)
        putar(m, c + H @ V(.27 * d, .34, -.06), [.15, .16, .10, .004], [-.05, .12, .32, .50], CAT, k, H @ _arah(unit(V(.28 * d, 1, -.1))), .5, .024, 11)
        putar(m, c + H @ V(.27 * d, .35, -.01), [.08, .09, .05, .004], [0, .12, .27, .40], CAT, KULIT_PERSIK, H @ _arah(unit(V(.28 * d, 1, -.1))), .4, 0, 9)
        m.rod(c + H @ V(.30 * d, .215 + .07 * r.get("marah", .35), .34), c + H @ V(.07 * d, .245 - .27 * r.get("marah", .35), .42), .038, CAT, ARANG, 7)
        for i in range(4):
            _bulu(m, c + H @ V(.40 * d, .02 - .12 * i, .05 - .05 * i), H @ V(.9 * d, -.25 - .15 * i, -.35), .34, .11, (k, KERTAS)[i % 2], .014)
    if buka > .12:
        bola(m, c + H @ V(0, -.20 - .02 * buka, .36), V(.135, .02 + .075 * buka, .24), HITAM, H, 0, 0, 13, 8)
    if r.get("tutup"):
        for d in (-1, 1):
            m.rod(c + H @ V(.27 * d, .05, .37), c + H @ V(.12 * d, .035, .42), .020, HITAM, 0, 6)
    else:
        _mata(m, c, H, .19, .07, .385, .066, r.get("cahaya", 3), r.get("marah", .35), r.get("mata", 1.0))
    if r.get("jenis") == "raiga":                                              # jambul biru, ikat kepala merah
        putar(m, c + H @ V(0, .20, 0), [.415, .435, .42], [-.01, .03, .10], CAT, MERAH, H @ tilt(-.10), .98, .014, 23)
        for i in range(2):
            q = [c + H @ V(.10 * (2 * i - 1) + .05 * t * sin(4 * T + 2 * i), .24 - .55 * t * t + .10 * t * sin(3 * T + 3 * t + i), -.42 - .62 * t) for t in np.linspace(0, 1, 6)]
            for x, y in zip(q, q[1:]):
                m.rod(x, y, .034, CAT, MERAH, 6)
                m.rod(x, y, .052, 3, 0, 6)
        for i in range(5):
            _bulu(m, c + H @ V(.10 * (i - 2), .40, .18 - .10 * abs(i - 2)), H @ V(.28 * (i - 2), 1, .35), .40, .10, (16, 24)[i % 2], .014)
    if r.get("jenis") == "induk":                                              # bulu tua yang anggun, manik di dahi
        bola(m, c + H @ V(0, .26, .385), V(.05, .07, .03), PIJAR, H, .012, 4, 11, 8)
        for d in (-1, 1):
            m.rod(c + H @ V(.40 * d, .30, .10), c + H @ V(.03 * d, .29, .39), .022, CAT, EMAS, 6)
    for i in range(7):
        w = -1.1 + 2.2 * i / 6
        _bulu(m, c + H @ V(.24 * sin(w), .40, -.10), H @ V(.6 * sin(w), .7, -.8), .42, .10, (ARANG, k)[i % 2], .014)


def _telinga(m, c, H, x, y, z, arah, r, L, k, dalam, pipih=.5):
    for d in (-1, 1):
        n = H @ _arah(unit(V(arah[0] * d, arah[1], arah[2])))
        putar(m, c + H @ V(x * d, y, z), [.90 * r, r, .80 * r, .10 * r, .004], [-.05, .30 * L, .68 * L, .96 * L, L], CAT, k, n, pipih, .024, 13)
        putar(m, c + H @ V(x * d, y + .01, z + .045), [.52 * r, .62 * r, .45 * r, .004], [0, .30 * L, .62 * L, .86 * L], CAT, dalam, n, .8 * pipih, 0, 9)


def _kepala_singa(m, c, H, T, r, G, k):
    """Singa: surai tebal bergelombang, moncong lebar, mata emas."""
    buka = r.get("buka", 0.0)
    raja = r.get("jenis") == "raja_singa"
    muda = r.get("jenis") == "pangeran"
    s1, s2 = (14, 26) if raja else (26, 39) if muda else ((26, 14), (50, 14), (39, 26))[int(r.get("rupa", 0)) % 3]
    u = 1.16 if raja else .80 if muda else 1.0
    for q, (n, R, L, z, kr) in enumerate(((15, .40, .50, -.24, s1), (13, .37, .42, -.04, s2))):
        for i in range(n):
            a = 2 * pi * (i + .5 * q) / n
            w = .05 * sin(2.6 * T + 2.1 * i)
            _bulu(m, c + H @ V(R * sin(a), .02 + R * cos(a), z), H @ V(sin(a) + w, cos(a) - .10, -.34 + .30 * q), u * L * (1.18 - .25 * cos(a)), .185 * u, kr, .020)
    bola(m, c + H @ V(0, -.02, -.16), V(.52, .54, .34) * (.94 if muda else 1), CAT, H, .03, s1, 19, 12)
    bola(m, c + H @ V(0, .03, .04), V(.42, .42, .38), CAT, H, .030, k, 23, 15)
    bola(m, c + H @ V(0, .02, .36), V(.115, .17, .14), CAT, H, .018, k, 15, 10)
    for d in (-1, 1):
        bola(m, c + H @ V(.095 * d, -.14, .40), V(.135, .115, .13), CAT, H, .022, KREM, 15, 10)
    bola(m, c + H @ V(0, -.245 - .10 * buka, .33), V(.15, .080, .16), CAT, H @ tilt(.45 * buka), .022, KREM, 15, 9)
    if buka > .12:
        bola(m, c + H @ V(0, -.225 - .03 * buka, .36), V(.125, .02 + .075 * buka, .13), HITAM, H, 0, 0, 13, 8)
        for d in (-1, 1):
            tanduk(m, c + H @ V(.085 * d, -.205, .475), H @ V(0, -1, .05), V(0, 0, 0), .115, .028, KERTAS, 4, 6, .008)
    putar(m, c + H @ V(0, -.035, .525), [.004, .075, .045, .004], [-.05, .02, .05, .055], CAT, 32, H, .55, .010, 11)
    _telinga(m, c, H, .33, .33, -.02, (.75, .8, -.05), .135, .24, k, KULIT_PERSIK)
    for d in (-1, 1):
        m.rod(c + H @ V(.30 * d, .20 + .07 * r.get("marah", .30), .30), c + H @ V(.09 * d, .235 - .27 * r.get("marah", .30), .41), .036, CAT, s1, 7)
        for i in range(2):
            m.rod(c + H @ V(.14 * d, -.12 - .05 * i, .50), c + H @ V(.40 * d, -.08 - .11 * i, .44), .008, CAT, KERTAS, 4)
    if r.get("topeng"):                                                        # singa pinjaman Envy: topeng pucat menutup muka
        bola(m, c + H @ V(0, -.01, .36), V(.36, .43, .20), CAT, H, .024, KERTAS, 19, 13)
        for d in (-1, 1):
            q = [c + H @ V((.055 + .19 * t) * d, .04 + .085 * t - .05 * sin(pi * t), .555 - .08 * t * t) for t in np.linspace(0, 1, 5)]
            for x, y in zip(q, q[1:]):
                m.rod(x, y, .042, HITAM, 0, 6)
            m.ball(c + H @ V(.14 * d, .055, .572), .036, PIJAR, 5, n=8, m=6)
        return
    if r.get("tutup"):
        for d in (-1, 1):
            m.rod(c + H @ V(.27 * d, .065, .37), c + H @ V(.12 * d, .050, .42), .020, HITAM, 0, 6)
    else:
        _mata(m, c, H, .185, .075, .375, .062, r.get("cahaya", 3), r.get("marah", .30), r.get("mata", 1.0))
    if raja:                                                                   # mahkota tulang dan emas
        putar(m, c + H @ V(0, .30, .02), [.40, .42, .40], [-.03, .02, .11], CAT, EMAS, H @ tilt(.12), .95, .018, 21)
        for i in range(5):
            a = -1.1 + 2.2 * i / 4
            tanduk(m, c + H @ V(.40 * sin(a), .42, .38 * cos(a)), H @ unit(V(.3 * sin(a), 1, .25)), V(0, 0, 0), .20 + .10 * cos(a) ** 2, .050, KREM, 4, 6, .012)


def _kepala_beruang(m, c, H, T, r, G, k):
    buka = r.get("buka", 0.0)
    bola(m, c + H @ V(0, .02, 0), V(.47, .44, .44), CAT, H, .032, k, 21, 14)
    bola(m, c + H @ V(0, -.12, .36), V(.20, .16, .22), CAT, H, .024, 50, 17, 11)
    bola(m, c + H @ V(0, -.24 - .07 * buka, .32), V(.15, .07, .18), CAT, H @ tilt(.4 * buka), .020, 50, 15, 9)
    bola(m, c + H @ V(0, -.05, .565), V(.08, .055, .05), HITAM, H, 0, 0, 11, 8)
    for d in (-1, 1):
        bola(m, c + H @ V(.34 * d, .37, -.04), V(.145, .145, .075), CAT, H, .024, k, 15, 10)
        bola(m, c + H @ V(.34 * d, .37, .025), V(.085, .085, .035), CAT, H, 0, 50, 11, 8)
    _mata(m, c, H, .18, .06, .40, .052, r.get("cahaya", 3), .25, r.get("mata", 1.0))


def _kepala_rusa(m, c, H, T, r, G, k):
    buka = r.get("buka", 0.0)
    bola(m, c + H @ V(0, .06, -.02), V(.36, .40, .38), CAT, H, .030, k, 19, 13)
    bola(m, c + H @ V(0, -.12, .32), V(.17, .16, .32), CAT, H, .026, k, 17, 11)
    bola(m, c + H @ V(0, -.17 - .05 * buka, .48), V(.13, .10, .16), CAT, H, .020, KREM, 15, 9)
    bola(m, c + H @ V(0, -.07, .62), V(.07, .05, .04), HITAM, H, 0, 0, 9, 7)
    _telinga(m, c, H, .30, .24, -.08, (1, .35, -.2), .11, .38, k, KULIT_PERSIK)
    for d in (-1, 1):
        a = c + H @ V(.15 * d, .40, -.04)
        for (x, y, z), L, rr in (((.55, 1, -.15), .86, .050), ((.10, 1, .55), .40, .036)):
            tanduk(m, a, H @ unit(V(x * d, y, z)), H @ V(-.12 * d, .28, 0), L, rr, KREM, 7, 6, .014)
        b = a + .42 * (H @ unit(V(.55 * d, 1, -.15)))
        tanduk(m, b, H @ unit(V(1.0 * d, .6, .2)), H @ V(0, .3, 0), .42, .034, KREM, 5, 6, .012)
        bola(m, c + H @ V(.24 * d, .08, .27), V(.05, .075, .055), HITAM, H, 0, 0, 9, 7)
        bola(m, c + H @ V(.262 * d, .105, .305), V(.016, .02, .012), PIJAR, H, 0, 7, 7, 5)


def _kepala_kelinci(m, c, H, T, r, G, k):
    """Kelinci tua: telinga panjang yang satu terkulai, alis dan janggut putih."""
    buka = r.get("buka", 0.0)
    tua = r.get("rupa", 0) == 0
    kk = k if tua else (8, 31)[int(r.get("rupa", 0)) % 2]
    bola(m, c + H @ V(0, 0, -.02), V(.42, .42, .40), CAT, H, .030, kk, 21, 14)
    for d in (-1, 1):
        bola(m, c + H @ V(.085 * d, -.13, .36), V(.125, .105, .11), CAT, H, .020, KERTAS, 15, 10)
        for i in range(3):
            m.rod(c + H @ V(.12 * d, -.13 - .03 * i, .44), c + H @ V(.44 * d, -.08 - .08 * i, .38), .008, CAT, KERTAS, 4)
    bola(m, c + H @ V(0, -.225 - .06 * buka, .32), V(.10, .055 + .02 * buka, .11), CAT, H @ tilt(.5 * buka), .016, KERTAS, 13, 8)
    if buka > .12:
        bola(m, c + H @ V(0, -.205, .385), V(.07, .015 + .055 * buka, .06), HITAM, H, 0, 0, 11, 7)
    for d in (-1, 1):
        tanduk(m, c + H @ V(.022 * d, -.18, .455), H @ V(0, -1, 0), V(0, 0, 0), .075, .026, KERTAS, 3, 5, .006)
    bola(m, c + H @ V(0, -.045, .465), V(.050, .036, .03), CAT, H, .010, BATA, 11, 7)
    lk = r.get("telinga", 0.0)
    for d in (-1, 1):                                                          # telinga: kiri tegak, kanan patah
        a = c + H @ V(.17 * d, .32, -.04)
        u1 = unit(V(.18 * d + .04 * sin(1.7 * T + d), 1, -.18 - .5 * lk))
        p = a + H @ (.52 * u1)
        u2 = u1 if d < 0 or not tua else unit(V(.95, -.45, .25))
        q = p + H @ ((.42 if d < 0 else .40) * u2)
        for x, y, r0, r1 in ((a, p, .085, .115), (p, q, .115, .035)):
            m.rod(x, y, .5 * (r0 + r1), CAT, kk, 9)
            m.rod(x, y, .5 * (r0 + r1) + .022, 3, 0, 9)
            m.rod(x + H @ V(0, 0, .045), y + H @ V(0, 0, .045), .30 * (r0 + r1), CAT, KULIT_PERSIK, 7)
        m.ball(p, .115, CAT, kk, n=11, m=8)
        m.ball(q, .060, CAT, kk, n=9, m=7)
        e = c + H @ V(.165 * d, .055, .355)
        if r.get("tutup") or r.get("mata", 1.0) < .2:
            m.rod(e + H @ V(-.06, -.01, .02), e + H @ V(.06, -.01, .02), .018, HITAM, 0, 6)
        else:
            bola(m, e, V(.075, .080 * r.get("mata", 1.0), .05), HITAM, H, 0, 0, 13, 8)
            iri = r.get("iri", 0.0)
            bola(m, e + H @ V(.016, .024 * (1 - iri), .040), V(.020 + .030 * iri, .022 + .026 * iri, .016), PIJAR, H, 0, 5 if iri > .3 else 7, 9, 6)
        if tua:                                                                # alis putih menjuntai
            for i in range(3):
                _bulu(m, c + H @ V((.10 + .065 * i) * d, .185 - .012 * i, .375 - .03 * i), H @ V(.85 * d, -.35 - .1 * i, .25), .20, .042, KERTAS, .010)
    if tua:
        for i in range(5):                                                     # janggut
            w = -.8 + .4 * i
            _bulu(m, c + H @ V(.11 * w, -.27 - .05 * buka, .30 - .03 * abs(w)), H @ V(.35 * w, -1, .12 + .04 * sin(2 * T + i)), .40 - .10 * abs(w), .070, KERTAS, .012)


KEPALA = dict(singa=_kepala_singa, raja_singa=_kepala_singa, pangeran=_kepala_singa, beruang=_kepala_beruang, rusa=_kepala_rusa, kelinci=_kepala_kelinci, orc=_kepala_orc, troll=_kepala_troll, ogre=_kepala_ogre, minotaur=_kepala_minotaur, serigala=_kepala_serigala, **{q: _kepala_wajah(q) for q in ("harpy", "goblin", "elf", "dwarf", "valkyrie")})


def _sayap_bulu(m, a, siku, b, d, T, warna, s=1.0):
    """Sayap harpy: bulu panjang di sepanjang lengan."""
    for i in range(11):
        t = i / 10
        p = lerp(a, siku, min(1, 2 * t)) if t < .5 else lerp(siku, b, 2 * t - 1)
        u = unit(b - a)
        z = unit(np.cross(u, V(0, 0, 1)) + 1e-6)
        z = z if z[1] < 0 else -z
        arah = unit(z * (1.15 - .55 * t) + u * (.15 + 1.0 * t * t) + V(0, 0, -.25 + .06 * sin(5 * T + i)))
        L = s * (.75 + .75 * sin(pi * (.25 + .62 * t)))
        _bulu(m, p, arah, L, .115 * s, warna[i % len(warna)], .016)
        if i % 2 == 0:
            _bulu(m, p + V(0, 0, .04), arah, .52 * L, .10 * s, warna[(i + 1) % len(warna)], .012)


def sayap_punggung(m, bd, D_, T, sy, kb, ch=0.0, patah=0.0, sig=False):
    """Sepasang sayap bulu di punggung. kb = kepak (naik positif), ch = cahaya 0..1, patah = 0..1 bulu rontok dan terkulai."""
    if sy < .02:
        return
    n = 11 if sig else 9
    for d in (-1, 1):
        o = bd(.12 * d, .92, -.30)
        X = lambda a, z=-.30: D_ @ unit(V(cos(a) * d, sin(a), z))
        th = .55 + .55 * kb - 1.15 * patah * (1 if d < 0 else .8)
        siku = o + sy * .95 * X(th)
        m.rod(o, siku, .085 * sy + .01, CAT, EMAS if sig else KERTAS, 7)
        m.rod(o, siku, .115 * sy + .01, 3, 0, 7)
        for i in range(n):                                                     # bulu panjang dari ujung sampai pangkal
            u = i / (n - 1)
            if patah > .05 and (i * 7 + (d > 0) * 3) % 10 < 7.5 * patah:
                continue
            a = th + .55 - 2.05 * u + .35 * kb * (1 - u)
            p = lerp(siku, o, u * u) + .10 * (1 - u) * sy * X(th)
            L = sy * (2.15 - .30 * u - .95 * u * u) * (1 - .35 * patah)
            e = X(a, -.30 - .10 * sin(3 * T + i))
            _bulu(m, p, e, L, .15 * sy, (KERTAS, KREM)[i % 2], .018)
            if ch > .03:
                m.rod(p + .10 * L * e + D_ @ V(0, 0, .09), p + .92 * L * e + D_ @ V(0, 0, .05), .030 * ch, PIJAR, 3, 5)
        for i in range(6):                                                     # bulu penutup
            u = i / 5
            if patah > .5 and i % 2:
                continue
            a = th + .25 - 1.75 * u
            _bulu(m, lerp(siku, o, u) + D_ @ V(0, 0, .07), X(a, -.18), sy * (.98 - .22 * u), .14 * sy, (KREM, EMAS)[i % 2] if sig else (KREM, KERTAS)[i % 2], .014)


def badan_makhluk(jenis):
    G = R_[jenis]
    asal = jenis
    if jenis in ("sorrel", "ratu_elf"):                                        # tubuhnya elf, dandanannya sendiri
        jenis = "elf"
    if jenis in ("raiga", "induk", "singa", "raja_singa", "pangeran", "beruang", "rusa", "kelinci"):   # suku binatang memakai rangka serigala
        jenis = "serigala"
    if jenis in ("bruna", "raja_dwarf"):
        jenis = "dwarf"
    if jenis == "sigrid":
        jenis = "valkyrie"

    def gambar(m, v, T, senjata=1.0, r=None):
        r = dict(r or {})
        r["jenis"] = asal
        rig = r.pop("_rig", None)
        k = r.get("kulit", G["kulit"])
        kain, dua = r.get("kain", G["kain"]), r.get("dua", G["dua"])
        g = .038
        hip = np.array(v[0:3], float)
        B = rot(v[5] * .45) @ roll(v[4]) @ tilt(v[3])
        D_ = B @ rot(v[5] * .55)
        H = rot(v[5] * .15) @ roll(v[4] * .4) @ tilt(np.clip(v[3], -.8, .8) * .45)
        if rig:
            B, D_, H = rig["B"], rig["D"], rig["H"]
        if jenis == "troll":
            D_ = D_ @ tilt(.22)
        H = H @ rot(r.pop("toleh", 0.0)) @ tilt(r.pop("tunduk", 0.0))
        P = lambda x, y, z: hip + B @ V(x, y, z)
        bd = lambda x, y, z: hip + D_ @ V(x, y, z)
        px, py, dada, perut = G["px"], G["py"], G["dada"], G["perut"]
        # ---- kaki
        celana = KERTAS if asal == "ratu_elf" else {"harpy": KREM, "elf": COKELAT, "dwarf": ARANG, "valkyrie": KERTAS, "serigala": kain, "goblin": k, "orc": k}.get(jenis, k)
        for d, q in ((-1, v[6:9]), (1, v[9:12])):
            q, lutut = _anggota(m, P((.17 + .25 * (px - .38)) * d, 0, 0), np.array(q, float) * V(1 + .6 * (px - .38), 1, 1) + V(0, .10, 0), rig["lutut"][d] if rig else V(.25 * d, .25, 1.0), G["kL"], G["kr"], (CAT, celana), True)
            Q = rig["telapak"][d] if rig else tilt(.5 * min(1.0, q[1] - .05)) if q[1] > .12 else eye3
            f = G["kr"] / .135
            if jenis == "harpy":                                               # cakar burung
                for x in (-.5, 0, .5):
                    tanduk(m, q + V(0, -.02, 0), Q @ unit(V(x, -.12, 1)), V(0, -.3, 0), .34, .050, KUNING, 5, 7, .012)
                tanduk(m, q, Q @ V(0, -.1, -1), V(0, 0, 0), .18, .045, KUNING, 3, 7, .012)
                for i in range(5):
                    _bulu(m, lerp(P(.15 * d, -.05, 0), lutut, .15 + .17 * i) + V(.05 * sin(2 * i), 0, .05 * cos(2 * i)), unit(lutut - P(.15 * d, 0, 0)) + .25 * V(sin(2.2 * i), 0, cos(2.2 * i)), .40, .12, (kain, dua)[i % 2], .014)
            elif jenis == "minotaur":                                          # kuku belah
                for x in (-1, 1):
                    bola(m, q + Q @ V(.075 * x, -.02, .06), V(.085, .10, .17), CAT, Q, .022, ARANG, 11, 7)
                putar(m, lerp(lutut, q, .55), [.17, .27, .29, .22], [0, .10, .25, .36], CAT, ARANG, _arah(unit(q - lutut)), 1, .022, 13)
            else:
                alas = {"goblin": k, "troll": k, "ogre": k}.get(jenis, {"orc": ARANG, "elf": COKELAT, "dwarf": COKELAT, "valkyrie": EMAS, "serigala": k}.get(jenis, ARANG))
                bola(m, q + Q @ V(0, -.02, .09), V(.11 * f, .095, .20 * (1 + .4 * (f - 1))), CAT, Q, .024, alas, 11, 7)
                if jenis in ("troll", "ogre", "goblin", "serigala"):
                    for x in (-1, 0, 1):
                        tanduk(m, q + Q @ V(.055 * x * f, -.04, .22 + .06 * (f - 1)), Q @ V(.1 * x, 0, 1), V(0, -.3, 0), .10 * f, .032 * f, KREM, 3, 6, .008)
                if jenis in ("orc", "elf", "dwarf", "valkyrie"):               # sepatu dan pelindung kering
                    m.rod(lerp(lutut, q, .30), lerp(lutut, q, .95), G["kr"] * 1.16, CAT, alas if jenis != "valkyrie" else PERAK, 9)
                    m.rod(lerp(lutut, q, .28), lerp(lutut, q, .36), G["kr"] * 1.30, CAT, dua if jenis != "orc" else KREM, 9)
        # ---- badan
        badan_w = {"orc": k, "troll": k, "ogre": k, "minotaur": k, "serigala": k}.get(jenis, kain)
        putar(m, hip, [.02, perut * .86, perut, perut * .98, .72 * perut + .28 * dada], [-.12, -.05, .16, .36, .46], CAT, badan_w if jenis != "orc" else kain, B, .88, g, 23)
        putar(m, hip, [.7 * perut + .2 * dada, .55 * perut + .45 * dada, dada, .66 * dada, .02], [.34, .50, .84 * py + .02, py + .16, py + .19], CAT, badan_w, D_, .82, g, 23)
        putar(m, hip, [perut * 1.0, perut * 1.07, perut * 1.07, perut * 1.0], [.08, .12, .27, .31], CAT, dua if jenis not in ("orc", "troll", "ogre", "minotaur") else ARANG, B, .90, .018, 21)
        n_ = 9 if jenis in ("orc", "troll", "ogre", "minotaur", "goblin", "serigala") else 0
        for j in range(n_):                                                    # cawat robek
            a = 2 * pi * j / n_
            u = V(perut * 1.02 * sin(a), 0, perut * .92 * cos(a))
            L = .52 + .14 * sin(3.1 * j + 1)
            goy = .08 * sin(3 * T + 1.3 * j)
            w_ = 1.10 * perut * pi / n_
            q = np.array([[P(*(u * (1 + .14 * h) + V(w_ * w * cos(a) * (1 - .45 * h), .14 - L * h, -w_ * w * sin(a) * (1 - .45 * h)))) + V(0, 0, goy * h) for w in (-1, 0, 1)] for h in np.linspace(0, 1, 4)])
            lembar(m, q, CAT, kain)
        if jenis in ("orc", "troll", "ogre", "minotaur"):
            for d in (-1, 1):                                                  # otot dada
                bola(m, bd(.42 * dada * d, .80 * py, .62 * dada), V(.44 * dada, .34 * dada, .24 * dada), CAT, D_, .024, k, 15, 9)
            if jenis != "ogre":
                m.rod(bd(-.8 * dada, py + .02, .40 * dada), bd(.72 * dada, .32, .82 * perut), .055, CAT, ARANG if jenis != "minotaur" else MERAH, 7)                                             # sabuk dada
                m.rod(bd(-.8 * dada, py + .02, -.40 * dada), bd(.72 * dada, .32, -.82 * perut), .055, CAT, ARANG if jenis != "minotaur" else MERAH, 7)
                bola(m, bd(-.02, .68, .86 * dada), V(.11, .11, .04), CAT, D_, .016, dua, 13, 8)
        if jenis == "orc":                                                     # pelat bahu berduri
            for d in (-1, 1) if r.get("rupa", 0) % 2 == 0 else (-1,):
                bola(m, bd((px + .06) * d, py + .08, 0), V(.27, .22, .27), CAT, D_, .028, BESI, 17, 11)
                for i in range(3):
                    tanduk(m, bd((px - .02 + .12 * i) * d, py + .27 - .06 * i, 0), D_ @ unit(V((.1 + .4 * i) * d, 1, 0)), V(0, 0, 0), .26, .062, KREM, 4, 7, .012)
        elif jenis == "troll":
            for i in range(12):                                                # lumut dan batu di punggung
                a = 2.6 * i
                bola(m, bd(.52 * sin(a) * dada * 1.5, py + .06 - .05 * (i % 4), -.36 - .08 * (i % 3)), V(.19, .12, .17), CAT, D_, .018, (HIJAU, ZAITUN, SAGE)[i % 3], 11, 7)
        elif jenis == "ogre":
            bola(m, bd(0, .30, .30 * perut), V(.92 * perut, .50, .78 * perut), CAT, B, .03, k, 25, 15)
            m.ball(bd(0, .24, 1.075 * perut), .035, HITAM, 0, n=8, m=6)
            for d in (-1, 1):
                m.rod(bd(.55 * dada * d, py + .10, .30), bd(.50 * perut * d, .20, .88 * perut), .050, CAT, dua, 7)
                m.rod(bd(.55 * dada * d, py + .10, -.30), bd(.50 * perut * d, .20, -.80 * perut), .050, CAT, dua, 7)
        elif jenis == "minotaur":
            for d in (-1, 1):
                bola(m, bd((px + .02) * d, py + .08, 0), V(.28, .24, .27), CAT, D_, .028, EMAS if d < 0 else k, 17, 11)
            for i in range(13):
                a = 2 * pi * i / 13
                _bulu(m, bd(.36 * sin(a), py + .18, .30 * cos(a)), D_ @ V(.7 * sin(a), -.5, .7 * cos(a)), .44, .14, ARANG, .016)
        elif jenis == "harpy":
            for i in range(16):                                                # rok bulu
                a = 2 * pi * i / 16
                _bulu(m, P(.27 * sin(a), .16 - .04 * (i % 2), .25 * cos(a)), B @ V(.55 * sin(a), -1, .55 * cos(a)), .62 + .1 * (i % 2), .13, (PLUM, MAWAR, TIRUS)[i % 3], .016)
            for i in range(11):
                a = 2 * pi * i / 11
                _bulu(m, bd(.24 * sin(a), 1.04, .20 * cos(a)), D_ @ V(.9 * sin(a), -.35, .9 * cos(a)), .30, .11, (MAWAR, PLUM)[i % 2], .014)
        elif jenis == "goblin":
            _lilit(m, bd, (-.26, .98), (.28, .34), .045, (CAT, ARANG), 1, 11, (.7 * perut + .2 * dada, .55 * perut + .45 * dada, dada, .66 * dada, .02), .014)
            for x, y, w in ((.12, .62, MERAH), (-.14, .42, SAGE)):             # tambalan
                bola(m, bd(x, y, .305), V(.085, .085, .03), CAT, D_, .010, w, 7, 6)
        elif jenis == "elf":
            if asal == "ratu_elf":
                from dosa import _jubah
                _jubah(m, P, KERTAS, .60, .29, 1.10, T, B, 9, EMAS)
                putar(m, bd(0, 1.02, -.02), [.26, .36, .50], [-.02, .10, .26], CAT, EMAS, D_ @ tilt(-.30), .9, .016, 25)
            for a, w in ((0, 0), (pi, 1), (1.25, 0), (-1.25, 0)) if asal != "ratu_elf" else ():              # tunik daun
                for i in (-1, 0, 1):
                    b = a + .32 * i
                    _bulu(m, P(.32 * sin(b), .16, .30 * cos(b)), B @ V(.35 * sin(b), -1, .35 * cos(b)), .66, .15, ((HIJAU, SAGE) if asal == "elf" else (KREM, HIJAU))[(i + w) % 2], .016)
            if asal == "sorrel":                                               # bahu daun dan permata hijau penyembuh
                for d in (-1, 1):
                    for i in range(3):
                        _bulu(m, bd((px - .02) * d, py + .12, -.10 + .10 * i), D_ @ V(.9 * d, -.35, -.2 + .25 * i), .32, .10, (HIJAU, SAGE, HIJAU)[i], .012)
                bola(m, bd(0, .90, .345), V(.065, .085, .035), PIJAR, D_, .014, 5, 11, 8)
            if asal != "ratu_elf":                                             # tali tabung panah mengikuti lengkung dada
                for d in (1, -1):
                    _lilit(m, bd, (-.27, 1.0), (.27, .36), .036, (CAT, COKELAT), d, 11, (.7 * perut + .2 * dada, .55 * perut + .45 * dada, dada, .66 * dada, .02), .012)
            np_ = r.get("panah", 4)
            if asal != "ratu_elf":
                m.rod(bd(.24, 1.15, -.34), bd(-.22, .30, -.36), .115, CAT, COKELAT, 9)                                                                    # tabung panah
            for i in range(np_ if asal != "ratu_elf" else 0):
                m.rod(bd(.22 + .05 * (i - 1.5), 1.1, -.34), bd(.30 + .07 * (i - 1.5), 1.44, -.36), .016, CAT, KREM, 5)
                bola(m, bd(.30 + .07 * (i - 1.5), 1.42, -.36), V(.04, .09, .02), CAT, D_, .006, MERAH if i % 2 else HIJAU, 7, 5)
            q = np.array([[bd(.40 * w * (1 + .5 * h), 1.02 - .1 * h * 0, -.24) + B @ V(0, -1.45 * h, -.42 * h - .12 * h * sin(3 * T + 2 * w)) for w in np.linspace(-1, 1, 7)] for h in np.linspace(0, 1, 7)])
            lembar(m, q, CAT, {"sorrel": HIJAU, "ratu_elf": EMAS}.get(asal, ZAITUN))
        elif jenis == "dwarf":
            f = dada / .55
            z_ = {"bruna": COKELAT, "raja_dwarf": MERAH_BARA}.get(asal, (BESI, COKELAT, ARANG)[int(r.get("rupa", 0)) % 3])
            putar(m, hip, [.60 * f, .585 * f, .54 * f, .40 * f], [.34, .60, .90, 1.02], CAT, z_, D_, .84, .022, 21)                               # zirah dada
            for i in range(3):
                bola(m, bd(0, .86 - .17 * i, .52 * f), V(.075, .06, .03), CAT, D_, .012, EMAS if asal != "bruna" else ABU, 11, 7)
            for d in (-1, 1):
                bola(m, bd((px + .02) * d, py + .08, 0), V(.24, .19, .24) * (.86 if asal == "bruna" else 1), CAT, D_, .026, EMAS if asal != "bruna" else ABU, 17, 10)
            for i in range(12):
                a = 2 * pi * i / 12
                _bulu(m, bd(.32 * f * sin(a), 1.08, .26 * f * cos(a)), D_ @ V(.8 * sin(a), -.25, .8 * cos(a)), .34 * f, .13, (KREM, KERTAS)[i % 2], .016)
            if asal == "raja_dwarf":                                           # jubah raja
                q = np.array([[bd(.50 * w_ * (1 + .35 * h), 1.04, -.30 - .10 * (1 - w_ * w_)) + B @ V(0, -1.75 * h, -.30 * h - .08 * h * sin(2.2 * T + 2 * w_)) for w_ in np.linspace(-1, 1, 9)] for h in np.linspace(0, 1, 8)])
                lembar(m, q, CAT, MERAH_BARA)
            if asal == "bruna" and r.get("punggung"):                          # dua kapak tersilang di punggung
                for d in (-1, 1):
                    kapak(m, bd(.36 * d, -.02, -.60), D_ @ unit(V(-.66 * d, 1, -.10)), 1.12, .80, False, ABU)
        elif jenis == "valkyrie":
            putar(m, hip, [.36, .41, .44, .32, .20], [.34, .52, .86, 1.06, 1.12], CAT, PERAK, D_, .86, .020, 21)
            for a in np.linspace(0, 2 * pi, 10)[:-1]:                          # rok berlempeng
                q = np.array([[P(*(V(.42 * sin(a), 0, .38 * cos(a)) * (1 + .38 * h) + V(.17 * w * cos(a), .14 - .66 * h, -.17 * w * sin(a)))) for w in (-1, 0, 1)] for h in (0, .5, 1)])
                lembar(m, q, CAT, (KERTAS, EMAS)[int(a * 3) % 2])
            for d in (-1, 1):
                bola(m, bd((px + .02) * d, py + .06, 0), V(.19, .15, .19), CAT, D_, .022, EMAS, 15, 10)
            bola(m, bd(0, .80, .40), V(.09, .13, .04), PIJAR, D_, .014, 3, 11, 8)
            if asal == "sigrid":                                               # jubah biru, pelat dada emas bermatahari
                q = np.array([[bd(.36 * w_ * (1 + .45 * h), 1.04, -.28 - .06 * (1 - w_ * w_)) + B @ V(0, -1.55 * h, -.30 * h - .10 * h * sin(3.1 * T + 2 * w_)) + 1.1 * h * h * np.asarray(r.get("angin", (0, 0, -.2)), float) for w_ in np.linspace(-1, 1, 9)] for h in np.linspace(0, 1, 8)])
                lembar(m, q, CAT, NAVY)
                putar(m, hip, [.375, .425, .455, .40], [.40, .54, .84, .98], CAT, EMAS, D_, .87, .018, 21)
                for i in range(8):
                    a = 2 * pi * i / 8
                    m.rod(bd(.06 * sin(a), .78 + .06 * cos(a), .42), bd(.17 * sin(a), .78 + .17 * cos(a), .395), .020, CAT, KERTAS, 5)
            sayap_punggung(m, bd, D_, T, r.get("sayap", 1.0), r.get("kepak", .25 * sin(2.2 * T)), r.get("cahaya", 0.0), r.get("patah", 0.0), asal == "sigrid")
        elif jenis == "serigala":
            for i in range(13):
                a = 2 * pi * i / 13
                if asal not in ("singa", "raja_singa", "pangeran", "kelinci"):
                    _bulu(m, bd(.30 * sin(a), py + .14, .26 * cos(a)), D_ @ V(.75 * sin(a), -.55, .75 * cos(a)), .42, .14, (k, KERTAS)[i % 2] if asal != "beruang" else (k, 50)[i % 2], .016)
            for d in (-1, 1) if asal not in ("kelinci", "induk") else ():
                m.rod(bd(.55 * dada * d, py + .02, .50 * dada), bd(.60 * perut * d, .30, .86 * perut), .045, CAT, dua, 6)
            if asal in ("singa", "raja_singa", "beruang", "raiga"):            # pelindung bahu
                for d in (-1, 1) if asal != "raiga" else (1,):
                    bola(m, bd((px + .02) * d, py + .06, 0), V(.21, .17, .21) * (dada / .54), CAT, D_, .024, EMAS if asal == "raja_singa" else BESI if asal == "raiga" else COKELAT, 15, 10)
            if asal in ("raja_singa", "induk", "kelinci"):                     # jubah
                wj = {"raja_singa": MERAH_BARA, "induk": 36, "kelinci": 8}[asal]
                q = np.array([[bd((px + .04) * w_ * (1 + .30 * h), 1.02, -.26 - .10 * (1 - w_ * w_)) + B @ V(0, -1.55 * h, -.26 * h - .07 * h * sin(2.2 * T + 2 * w_)) for w_ in np.linspace(-1, 1, 9)] for h in np.linspace(0, 1, 8)])
                lembar(m, q, CAT, wj)
            if asal == "kelinci":                                              # kain bertambal menutup badan
                putar(m, hip, [.46, .44, .41, .38, .30, .16], [-.52, -.20, .14, .50, .84, 1.02], CAT, 8 if r.get("rupa", 0) == 0 else kain, B, .92, .026, 21)
                putar(m, hip, [.415, .425, .415], [.16, .21, .27], CAT, KHEKI, B, .94, .012, 19)
                for x, y, w_ in ((.16, .52, 53), (-.22, -.30, KHEKI)):
                    bola(m, P(x, y, .385 if y > 0 else .425), V(.085, .10, .03), CAT, B, .010, w_, 7, 6)
            if asal in ("pangeran", "induk", "singa"):                         # kalung
                for i in range(7):
                    a = -.9 + .3 * i
                    bola(m, bd(.33 * sin(a) * (dada / .43), py - .10 - .10 * cos(a), (.86 * dada) * cos(a) + .03), V(.045, .055, .035), CAT, D_, .010, (EMAS, 5)[i % 2] if asal == "pangeran" else (KREM, EMAS)[i % 2], 7, 5)
            if r.get("luka"):                                                  # tiga bekas cakar pada kain dada
                for i in (-1, 0, 1):
                    m.rod(bd(-.15 + .11 * i, .86, .84 * dada + .02), bd(.10 + .11 * i, .50, .5 * (dada + perut) * .90 + .03), .022, CAT, MERAH, 6)
            p = P(0, .02, -.30)
            jb = {"beruang": (3, .10), "rusa": (3, .08), "kelinci": (1, .15)}.get(asal)
            if jb:
                for i in range(jb[0]):
                    bola(m, p + B @ V(0, .02 * i, -.08 * i - .04), V(jb[1],) * 3 if False else V(jb[1], jb[1], jb[1]), CAT, eye3, .020, KERTAS if asal != "beruang" else k, 11, 8)
            sg = asal in ("singa", "raja_singa", "pangeran")
            for i in range(0 if jb else 8 if sg else 7):                       # ekor
                q = p + (.21 if sg else .20) * unit(B @ V(.35 * sin(4 * T - .5 * i), (-.55 + .22 * i) if sg else .10 + .12 * i, -1))
                if sg:
                    m.rod(p, q, .052, CAT, k, 7)
                    m.rod(p, q, .074, 3, 0, 7)
                    if i == 7:
                        for z_ in range(5):
                            _bulu(m, q, unit(q - p) + .55 * V(sin(1.26 * z_), cos(1.26 * z_), 0), .30, .085, (14, 26)[z_ % 2], .012)
                else:
                    e_ = .13 + .06 * sin(pi * (i + 1) / 8)
                    bola(m, .5 * (p + q), V(e_, e_, .16), CAT, eye3, .020, k if i < 5 else KERTAS, 11, 8)
                p = q
        # ---- kepala
        s = G["kep"]
        c = bd(0, py + .20, .04) + H @ V(0, .36 * s, .05)
        m.rod(bd(0, py, 0), c + H @ V(0, -.25, -.02), .15 + .16 * (px - .32), CAT, k, 9)
        n0 = len(m.v)
        KEPALA.get(asal, KEPALA[jenis])(m, c, H, T, r, G, k)
        if s != 1:
            for i in range(n0, len(m.v)):
                z = m.v[i] = np.array(m.v[i], "f4")
                z[:, :3] = (z[:, :3] - c) * s + c
        if r.get("pecahan"):
            pass
        # ---- lengan
        tg = []
        skala = (G["lL"] * 1.98 - .02) / (1.98 * .56)
        if jenis == "valkyrie" and senjata > 0:
            z_ = turun_muka(v[15:18], v[18:21], c, H, .49 * s) - v[15:18]
            v = v.copy()
            v[15:18] += z_
        for d, q in ((-1, v[12:15]), (1, v[15:18])):
            a = hip + D_ @ V(px * d, py - .02, 0)
            q = a + (np.array(q, float) - (hip + D_ @ V(.38 * d, .90, 0))) * skala
            pegang = r.get("genggam", min(1.0, 4 * r.get("bidik", 0.0)))
            if d > 0 and pegang > 0 and senjata > 0 and r.get("arah") is not None:   # tangan kanan benar-benar memegang tali busur
                q = lerp(q, tg[0] - (.36 + .55 * max(r.get("bidik", 0.0), r.get("tarikan", 0.0))) * unit(np.asarray(r["arah"], float)), pegang)
            if jenis in ("valkyrie", "dwarf", "elf") and senjata > 0:              # tanpa senjata, tangan boleh menyentuh kepala atau memegang tangan kawan
                if jenis == "valkyrie":
                    q = jauh_kepala(q, bd(0, .8 * py, 0), .86 * dada + .14, a, G["lL"])
                q = jauh_kepala(q, c, .68 * s, a, G["lL"])
            lengan = {"elf": (CAT, kain), "dwarf": (CAT, KREM), "valkyrie": (CAT, KERTAS), "harpy": (CAT, k)}.get(jenis, (CAT, k))
            bawah = {"elf": (CAT, COKELAT), "dwarf": (CAT, BESI), "valkyrie": (CAT, EMAS), "orc": (CAT, k)}.get(jenis, (CAT, k))
            q, siku = _anggota(m, a, q, rig["siku"][d] if rig else V(.55 * d, -.75, -.35), G["lL"], G["lr"], lengan, True, bawah)
            u = unit(q - siku)
            if jenis in ("orc", "minotaur", "ogre", "troll"):
                m.rod(lerp(siku, q, .52), lerp(siku, q, .84), G["lr"] * 1.18, CAT, BESI if jenis in ("orc", "troll") else EMAS, 11)
                m.rod(lerp(siku, q, .50), lerp(siku, q, .86), G["lr"] * 1.18 + .024, 3, 0, 11)
            if jenis == "harpy":
                _sayap_bulu(m, a, siku, q, d, T, (PLUM, MAWAR, TIRUS) if not r.get("ratu") else (PLUM, EMAS, MAWAR), 1.0)
            f = G["lr"] * 1.22 + .018
            m.ball(q, f, CAT, k if jenis != "dwarf" or r.get("telanjang") else COKELAT, n=11, m=8)
            m.ball(q, f + .025, 3, 0, n=11, m=8)
            if asal == "raiga":                                                # sarung besi dan tiga bilah cakar
                m.rod(lerp(siku, q, .55), q + .5 * f * u, G["lr"] * 1.22, CAT, BESI, 11)
                m.rod(lerp(siku, q, .55), q + .5 * f * u, G["lr"] * 1.22 + .022, 3, 0, 11)
                m.rod(lerp(siku, q, .58), lerp(siku, q, .66), G["lr"] * 1.34, CAT, KUNING, 11)
                X_ = unit(np.cross(u, D_ @ V(1, 0, 0)) + 1e-6)
                for i in (-1, 0, 1):
                    tanduk(m, q + .7 * f * u + .075 * i * X_, unit(u + .16 * i * X_), .25 * (D_ @ V(-d, 0, 0)), r.get("cakar", .58), .046, PERAK, 6, 6, .013)
                ls = r.get("listrik", 0.0)
                if ls > .03:                                                   # kilat merambat di antara bilah
                    kz = 5.0 * T
                    k0 = int(np.floor(kz))
                    uz = (kz - k0) ** 2 * (3 - 2 * (kz - k0))                  # bentuk kilat bergeliat, tidak berganti mendadak
                    z_ = lerp(*(np.random.default_rng(abs(k_) * 7 + (d + 1)).random((6, 5)) for k_ in (k0, k0 + 1)), uz)
                    for i in range(6):
                        p_ = q + (.15 + .85 * z_[i, 0]) * .75 * u + .16 * (z_[i, 1] - .5) * X_
                        for _ in range(3):
                            e_ = p_ + .22 * ls * unit(lerp(*(np.random.default_rng(abs(k_) * 31 + 7 * i + _ + 50 * (d + 1)).normal(size=3) for k_ in (k0, k0 + 1)), uz) + 1e-6) + .05 * u
                            m.rod(p_, e_, .020 * ls, PIJAR, 4 if (i + _) % 3 else 7, 5)
                            p_ = e_
                    for i in (-1, 0, 1):
                        m.rod(q + .8 * f * u + .075 * i * X_, q + .8 * f * u + .075 * i * X_ + .9 * r.get("cakar", .58) * unit(u + .16 * i * X_), .034 * ls, PIJAR, 4, 6)
            elif jenis in ("troll", "serigala", "harpy") and asal not in ("kelinci", "rusa"):
                for i in (-1, 0, 1):
                    tanduk(m, q + .8 * f * u, unit(u + .4 * i * unit(np.cross(u, V(0, 0, 1)) + 1e-6)), V(0, 0, 0), (1.1 * f + (.22 if jenis == "serigala" else 0)) * r.get("cakar", 1.0), .34 * f, PERAK if jenis == "serigala" else KREM, 4, 6, .010)
            tg.append(q)
        a, D = tg[1], unit(np.array(v[18:21], float))
        if senjata > 0:
            alat = r.get("alat", {"orc": "kapak", "troll": "gada", "ogre": "gada", "minotaur": "kapak2", "elf": "busur", "dwarf": "dua" if asal == "bruna" else "palu", "valkyrie": "pedang", "goblin": "tombak"}.get(jenis))
            if alat in ("kapak", "kapak2", "pedang", "golok", "gada", "tombak", "palu", "beliung", "dua"):
                D = bebas(a, D, 2.0, 1.0 if alat == "tombak" else .5, [(c, .60 * s), (bd(0, .8 * py, 0), .86 * dada), (P(0, .2, 0), perut)])
            if alat == "kapak":
                kapak(m, a, D, 1.35, .95, False)
            elif alat == "kapak2":
                kapak(m, a, D, 1.7, 1.25, True, BESI)
            elif alat == "pedang":
                _bilah(m, a, D, 1.85 if asal == 'sigrid' else 1.75, .085 if asal == 'sigrid' else .075, PERAK, 3 if r.get('cahaya', 0) > .03 or asal != 'sigrid' else 7, .020)
            elif alat == "golok":
                _bilah(m, a, D, 1.55, .13, BESI, None, .024)
            elif alat == "gada":
                gada_kayu(m, a, D, 1.7, .24)
            elif alat == "tombak":
                tombak(m, a, D, r.get("L", 2.0))
            elif alat == "palu":
                palu(m, a, D, 1.35, .95)
            elif alat == "beliung":
                beliung(m, a, D, 1.30, .95)
            elif alat == "dua":                                                # kapak kembar Bruna: mata batu, menyala saat bumi menjawab
                bm = r.get("bumi", 0.0)
                E = r.get("arah2")
                E = unit(np.asarray(E, float)) if E is not None else unit(D * V(-1, 1, 1))
                E = bebas(tg[0], E, 1.6, .5, [(c, .60 * s), (bd(0, .8 * py, 0), .86 * dada), (P(0, .2, 0), perut)])
                for x, y in ((a, D), (tg[0], E)):
                    kapak(m, x, y, 1.25, 1.0, False, ABU, 0 if bm > .3 else None)
                    if bm > .05:
                        for i in range(4):
                            w_ = 2 * pi * i / 4 + 4 * T
                            q = x + (.65 + .16 * i) * y + (.34 + .05 * i) * V(cos(w_), .4 * sin(2 * w_), sin(w_))
                            bola(m, q, V(.075, .06, .07) * bm, CAT, rot(w_), .012 * bm, KHEKI if i % 2 else ABU, 6, 5)
            elif alat == "busur":
                busur_(m, tg[0], np.asarray(r["arah"], float) if r.get("arah") is not None else unit(tg[0] - bd(0, py, 0)) if r.get("bidik") else V(0, .1, 1), r.get("bidik", 0.0), 1.05 if asal == "elf" else 1.25, COKELAT if asal == "elf" else EMAS, _rebah_busur(tg[0], V(0, .1, 1), 1.05, c) if r.get("miring", 0) is None else r.get("miring", 1.0 * min(1, 3 * r["bidik"]) if r.get("bidik") else -.30 if asal == "sorrel" else 0.0))
            if asal == "kelinci" and alat == "tongkat":                        # tongkat jalan dari akar
                z_ = V(a[0], -.01 - r.get("lantai", 0.0), a[2])
                for x, y, w_ in ((a + V(0, .30, 0), z_, .040),):
                    m.rod(x, y, w_, CAT, COKELAT, 7)
                    m.rod(x, y, w_ + .022, 3, 0, 7)
                bola(m, a + V(0, .34, .02), V(.085, .075, .10), CAT, eye3, .020, COKELAT, 11, 8)
            if jenis == "valkyrie" and r.get("perisai", 1.0) > .05:
                e = unit(tg[0] - bd(-px, py, 0))
                perisai(m, tg[0] + .14 * e, unit(np.asarray(r['hadap'], float)) if r.get('hadap') is not None else unit(e + D_ @ V(-.2, 0, .6)), .72 if asal == 'sigrid' else .62, NAVY if asal == 'sigrid' else KERTAS)
        return a, D
    return gambar


for _n in R_:
    KHUSUS[_n] = badan_makhluk(_n)
BESAR = {n: q["s"] for n, q in R_.items()}


# ------------------------------------------------------------ gerombolan: bentuk ringkas untuk jumlah besar
def _ringkas(m, jenis, v, rig, ragam=0, gerak=""):
    """Monster yang disederhanakan: siluet, tanduk atau telinga, mata menyala, senjata."""
    G = R_[jenis]
    k = {"orc": (22, ZAITUN, 22)[ragam % 3]}.get(jenis, G["kulit"])
    elf = jenis == "elf"
    dw, waras = jenis == "dwarf", ragam >= 3                                   # dwarf: ragam 3-5 = matanya sudah sadar
    ragam = ragam % 3 if dw else ragam
    vk = jenis == "valkyrie"
    sb = vk and isinstance(gerak, tuple) and gerak[0] == "serbu"               # menyerbu sambil bercahaya
    kaos = (KREM if sb else KERTAS) if vk else HIJAU if elf else (BATA, TIRUS, COKELAT)[ragam] if dw else k
    hip, B, D_, H = v[0:3], rig["B"], rig["D"], rig["H"]
    bd = lambda x, y, z: hip + D_ @ V(x, y, z)
    px, py = G["px"], G["py"]
    for d, q in ((-1, v[6:9]), (1, v[9:12])):
        a = hip + B @ V((.17 + .25 * (px - .38)) * d, 0, 0)
        q = q * V(1 + .6 * (px - .38), 1, 1) + V(0, .08, 0)
        e = q - a
        j = a + .5 * e + rig["lutut"][d] * np.sqrt(max(G["kL"] ** 2 - .25 * float(e @ e), 0))
        m.rod(a, j, G["kr"] * 1.1, CAT, KERTAS if vk else COKELAT if elf else ARANG if dw else k, 5)
        m.rod(j, q, G["kr"] * 1.1, CAT, PERAK if vk else COKELAT if elf or dw else k if jenis != "orc" else ARANG, 5)
    p, da = G["perut"], G["dada"]
    putar(m, hip, [.02, p, .55 * p + .45 * da, da, .5 * da, .02], [-.14, .10, .50, .84, py + .16, py + .19], CAT, kaos, D_, .84, .04, 9)
    putar(m, hip, [p * 1.06, p * 1.18, .8 * p], [.26, .02, -.42], CAT, SAGE if elf else (EMAS, KHEKI, EMAS)[ragam] if dw else G["kain"], B, .9, 0, 7)
    if vk:
        for d in (-1, 1):
            o = bd(.12 * d, .92, -.28)
            th = .55 + .55 * float(gerak[1] if isinstance(gerak, tuple) else 0)
            for i in range(5):
                a = th + .45 - .48 * i
                _bulu(m, o + .45 * (1 - i / 5) * (D_ @ V(cos(th) * d, sin(th), -.3)), D_ @ unit(V(cos(a) * d, sin(a), -.3)), 2.25 - .28 * i, .22, (KERTAS, KREM)[i % 2], .03)
                if sb:
                    e_ = D_ @ unit(V(cos(a) * d, sin(a), -.3))
                    m.rod(o + .45 * (1 - i / 5) * (D_ @ V(cos(th) * d, sin(th), -.3)) + D_ @ V(0, 0, .13), o + (2.0 - .26 * i) * e_ + D_ @ V(0, 0, .13), .115, PIJAR, 7 if i % 2 else 3, 5)
    c = bd(0, py + .20, .04) + H @ V(0, .34, .06)
    if jenis in ("singa", "serigala", "beruang", "rusa", "kelinci"):           # suku binatang: siluet yang mudah dibedakan
        if jenis == "singa":
            s1 = (26, 50, 39)[ragam % 3]
            for i in range(9):
                a = 2 * pi * i / 9
                _bulu(m, c + H @ V(.36 * sin(a), .36 * cos(a), -.14), H @ V(sin(a), cos(a) - .15, -.2), .52, .24, (s1, 14)[i % 2], .03)
            bola(m, c + H @ V(0, 0, -.12), V(.50, .52, .34), CAT, H, .03, s1, 9, 7)
        bola(m, c, V(.42, .42, .40), CAT, H, .035, (31, 25, 50)[ragam % 3] if jenis == "singa" else (12, 27, 28)[ragam % 3] if jenis == "serigala" else k, 9, 7)
        kk = (31, 25, 50)[ragam % 3] if jenis == "singa" else (12, 27, 28)[ragam % 3] if jenis == "serigala" else k
        bola(m, c + H @ V(0, -.13, .36), V(.17, .13, .28 if jenis in ("serigala", "rusa") else .16), CAT, H, .025, KREM if jenis != "rusa" else k, 8, 6)
        m.ball(c + H @ V(0, -.06, .64 if jenis in ("serigala", "rusa") else .53), .06, HITAM, 0, n=6, m=4)
        for d in (-1, 1):
            if jenis in ("serigala", "kelinci"):
                tanduk(m, c + H @ V(.22 * d, .28, -.04), H @ unit(V(.25 * d, 1, -.1)), V(0, 0, 0), .50 if jenis == "serigala" else .95, .15 if jenis == "serigala" else .11, kk, 3, 5, .02)
            else:
                m.ball(c + H @ V(.33 * d, .33, -.03), .13, CAT, kk, n=7, m=5)
            if jenis == "rusa":
                tanduk(m, c + H @ V(.14 * d, .36, 0), H @ unit(V(.6 * d, 1, -.1)), V(-.1 * d, .3, 0), .85, .05, KREM, 5, 5, 0)
                tanduk(m, c + H @ V(.33 * d, .72, 0), H @ unit(V(1.0 * d, .6, .1)), V(0, .3, 0), .40, .035, KREM, 3, 5, 0)
            m.ball(c + H @ V(.17 * d, .06, .39), .062, PIJAR if jenis in ("singa", "serigala") else HITAM, 3, n=6, m=4)
        s_ = (G["lL"] * 1.98 - .02) / (1.98 * .56)
        for d, q in ((-1, v[12:15]), (1, v[15:18])):
            a = hip + D_ @ V(px * d, py, 0)
            q = a + (q - (hip + D_ @ V(.38 * d, .90, 0))) * s_
            e = q - a
            q = a + e * min(1, 1.96 * G["lL"] / max(float(np.linalg.norm(e)), 1e-6))
            e = q - a
            j = a + .5 * e + rig["siku"][d] * np.sqrt(max(G["lL"] ** 2 - .25 * float(e @ e), 0))
            m.rod(a, j, G["lr"] * 1.15, CAT, kk, 5)
            m.rod(j, q, G["lr"] * 1.15, CAT, kk, 5)
            m.ball(q, G["lr"] * 1.35, CAT, kk, n=6, m=4)
            if jenis in ("singa", "serigala"):
                for i in (-1, 1):
                    tanduk(m, q, unit(unit(q - j) + .3 * i * V(0, .4, 1)), V(0, 0, 0), .34, .05, PERAK, 3, 4, 0)
            if d > 0 and ragam == 1 and gerak in ("siaga", "diam", "sorak", "jalan"):
                D = v[18:21]
                m.rod(q - .8 * D, q + 1.6 * D, .05, CAT, COKELAT, 5)
                tanduk(m, q + 1.6 * D, D, V(0, 0, 0), .42, .10, BESI, 3, 5, 0)
        if jenis != "kelinci" and jenis != "beruang":
            p = hip + B @ V(0, .02, -.3)
            m.rod(p, p + B @ V(0, .1 if jenis == "serigala" else -.25, -.75), .15 if jenis == "serigala" else .05, CAT, kk, 6)
        return
    bola(m, c, V(.46, .46, .46), CAT, H, .035, k, 9, 7)
    w = {"minotaur": 2, "goblin": 3}.get(jenis, 3)
    if dw:
        rb = (JINGGA, COKELAT, UBAN)[ragam]
        putar(m, c, [.50, .53, .44, .02], [.10, .20, .44, .58], CAT, BESI if ragam != 1 else rb, H, 1, .035, 9)
        putar(m, c + H @ V(0, -.16, .22), [.02, .20, .38, .42], [-.62, -.40, -.10, .06], CAT, rb, H, .7, .03, 9)
    if vk:
        rb = (KUNING, COKELAT, JINGGA)[ragam % 3]
        putar(m, c, [.50, .53, .43, .02], [.20, .26, .48, .60], CAT, PIJAR and PERAK, H, 1, .035, 9)
        putar(m, c, [.51, .55, .51], [.17, .22, .27], CAT, EMAS, H, 1, 0, 9)
        bola(m, c + H @ V(0, -.10, -.16), V(.52, .54, .40), CAT, H, .03, rb, 11, 8)
        putar(m, hip, [p * 1.10, p * 1.14, p * 1.10], [.28, .36, .44], CAT, EMAS, D_, .9, 0, 7)
    for d in (-1, 1):
        if vk:
            m.ball(c + H @ V(.17 * d, .0, .43), .062, HITAM, 0, n=6, m=4)
            _bulu(m, c + H @ V(.52 * d, .24, -.06), H @ V(.55 * d, .7, -.8), .55, .10, KERTAS, .02)
            continue
        if dw:
            if waras:
                m.ball(c + H @ V(.17 * d, .02, .435), .060, HITAM, 0, n=6, m=4)
            else:
                m.ball(c + H @ V(.17 * d, .02, .425), .085, PIJAR, 3, n=6, m=4)
            continue
        if elf:                                                                # rambut, telinga runcing, mata hitam
            if d < 0:
                bola(m, c + H @ V(0, .10, -.10), V(.51, .50, .46), CAT, H, .035, (KUNING, COKELAT, UBAN)[ragam % 3], 11, 8)
                bola(m, c + H @ V(0, -.32, -.24), V(.44, .46, .24), CAT, H, .03, (KUNING, COKELAT, UBAN)[ragam % 3], 9, 7)
            m.ball(c + H @ V(.17 * d, -.02, .425), .060, HITAM, 0, n=6, m=4)
            tanduk(m, c + H @ V(.44 * d, .0, 0), H @ unit(V(d, .5, -.3)), V(0, 0, 0), .46, .10, k, 3, 5, 0)
            continue
        m.ball(c + H @ V(.18 * d, .05, .42), .075, PIJAR, w, n=5, m=4)
        if jenis in ("minotaur", "orc"):
            tanduk(m, c + H @ V(.32 * d, .28 if jenis == "minotaur" else -.26, .05 if jenis == "minotaur" else .36), H @ unit(V(d if jenis == "minotaur" else .2 * d, .35 if jenis == "minotaur" else 1, .1)), H @ V(0, .8 if jenis == "minotaur" else 0, 0), .85 if jenis == "minotaur" else .26, .13 if jenis == "minotaur" else .08, KREM, 4, 5, 0)
        if jenis in ("orc", "goblin", "troll"):
            tanduk(m, c + H @ V(.40 * d, .02, 0), H @ unit(V(d, .3, -.2)), V(0, 0, 0), .42 if jenis != "goblin" else .75, .13, k, 3, 5, 0)
    s = (G["lL"] * 1.98 - .02) / (1.98 * .56)
    for d, q in ((-1, v[12:15]), (1, v[15:18])):
        a = hip + D_ @ V(px * d, py, 0)
        q = a + (q - (hip + D_ @ V(.38 * d, .90, 0))) * s
        e = q - a
        n = float(np.linalg.norm(e))
        q = a + e * min(1, 1.96 * G["lL"] / max(n, 1e-6))
        e = q - a
        j = a + .5 * e + rig["siku"][d] * np.sqrt(max(G["lL"] ** 2 - .25 * float(e @ e), 0))
        m.rod(a, j, G["lr"] * 1.1, CAT, kaos, 5)
        m.rod(j, q, G["lr"] * 1.1, CAT, COKELAT if elf else k, 5)
        if elf:
            if d < 0:
                busur_(m, q, V(0, .1, 1), 0, 1.05)
            continue
        if d > 0 and ragam < 9 and gerak not in TANPA_SENJATA:
            D = v[18:21]
            if vk:
                m.rod(q - .25 * D, q + .1 * D, .07, CAT, EMAS, 5)
                m.rod(q + .1 * D, q + 1.8 * D, .065, PIJAR, 3 if ragam % 2 else 7, 5)
                continue
            if dw:
                if gerak not in ("diam", "lutut", "duduk"):
                    m.rod(q - .4 * D, q + 1.3 * D, .06, CAT, COKELAT, 5)
                    X = unit(np.cross(D, V(.1, .2, .9)))
                    if gerak == "hantam":
                        for e_ in (-1, 1):
                            tanduk(m, q + 1.2 * D, e_ * X, -.55 * D, .70, .09, BESI, 3, 5, 0)
                    else:
                        m.rod(q + 1.22 * D - .34 * X, q + 1.22 * D + .34 * X, .20, CAT, BESI, 6)
                continue
            m.rod(q - .5 * D, q + 1.5 * D, .06, CAT, COKELAT, 5)
            if ragam % 3 == 0:
                putar(m, q + 1.5 * D, [.05, .17, .004], [0, .15, .6], CAT, BESI, _arah(D), .4, .02, 5)
            elif ragam % 3 == 1:
                bola(m, q + 1.4 * D, V(.24, .24, .24), CAT, eye3, .03, BESI, 7, 5)
            else:
                X = unit(np.cross(D, V(.1, .2, .9)))
                for e_ in (-1, 1):
                    lembar(m, np.array([[q + 1.05 * D, q + 1.35 * D], [q + .85 * D + .5 * e_ * X, q + 1.55 * D + .5 * e_ * X]]), CAT, PERAK)


N_G = 12
GERAK_G = dict(kejar=("Sprint_Loop", 0, .60), sorak=("Idle_Rail_Call", .0, 1.0), jalan=("Walk_Loop", 0, 1.33), lari=("Jog_Fwd_Loop", 0, .933), diam=("Zombie_Idle_Loop", 0, 2.0), siaga=("Sword_Idle", 0, 1.6), lutut=("Fixing_Kneeling", 1.2, 2.6), hantam=("TreeChopping_Loop", 0, .97), tebas=("Sword_Regular_Combo", 0, 1.45), duduk=("Sitting_Idle_Loop", 0, 1.67), kosong=("Idle_Loop", 0, 2.5), kejark=("Sprint_Loop", 0, .60), naik=("Zombie_Walk_Fwd_Loop", 0, 1.333), tarik=("Push_Loop", 0, 2.667), sembah=("Fixing_Kneeling", 1.2, 2.6), kepal=("Idle_Rail_Call", 0, 1.0))
TANPA_SENJATA = ("kosong", "kejark", "naik", "tarik", "sembah", "kepal")


def _sikap_g(gerak, u):
    if gerak in ("terbang", "serbu"):                                          # kaki terjulur ke belakang, pedang ke depan
        v, rig = pose_klip("NinjaJump_Idle_Loop", .4)
        v, rig = v.copy(), dict(rig, siku={-1: V(-.7, -.5, .2), 1: V(.8, .1, -.2)}, D=eye3, B=eye3, H=tilt(-.75 if gerak == "serbu" else -.1), lutut={-1: V(0, 0, 1), 1: V(0, 0, 1)}, telapak={-1: tilt(1.1), 1: tilt(1.1)})
        v[0:6] = (0, 1.30, 0, 0, 0, 0)
        w = .06 * sin(2 * pi * u)
        v[6:9], v[9:12] = V(-.16, -.02 + w, -.22), V(.18, .16 - w, -.05)
        v[12:15], v[15:18] = v[0:3] + V(-.56, .95 + w, .62), v[0:3] + (V(.46, 2.02 + w, .42) if gerak == "serbu" else V(.80, 1.35 + w, .40))
        v[18:21] = unit(V(-.05, 1, .16)) if gerak == "serbu" else unit(V(.35, .85, .45))
        return v, rig
    if gerak in ("sorak", "kepal"):                                                       # senjata diangkat tinggi, badan memantul
        v, rig = pose_klip("Sword_Idle", .3)
        v, rig = v.copy(), dict(rig)
        h = sin(2 * pi * u)
        v[1] += .10 * max(0, h)
        for i, d in ((12, -1), (15, 1)):
            v[i:i + 3] = v[0:3] + V((.62 if d < 0 else .80) * d, 1.55 + .26 * h + .1 * d, .30)
        v[18:21] = unit(V(.15 + .2 * h, 1, .12))
        rig["siku"] = {-1: V(-.9, -.3, .2), 1: V(.9, -.3, .2)}
        rig["D"] = rig["D"] @ rot(-.6)
        rig["H"] = tilt(-.28 - .10 * h)
        return v, rig
    n, a, L = GERAK_G[gerak]
    v, rig = pose_klip(n, round(a + (L - a) * u, 4))
    if gerak == "lutut":
        rig = dict(rig, H=rig["H"] @ tilt(.35))
    return v, rig


@lru_cache(None)
def _cetak_g(jenis, gerak, f, ragam, dekat):
    v, rig = _sikap_g(gerak, f / N_G)
    if jenis == "valkyrie":
        kp = .75 * sin(2 * pi * f / N_G) if gerak in ("terbang", "serbu") else .15 * sin(2 * pi * f / N_G)
        if dekat:
            return Cetakan(lambda m: KHUSUS[jenis](m, v, 2 * pi * f / N_G / 3, 1.0, dict(_rig=rig, rupa=ragam, kepak=kp, buka=.6 if gerak == "serbu" else .05, mata=1.0, marah=.7, cahaya=1.0 if gerak == "serbu" else 0.0)))
        return Cetakan(lambda m: _ringkas(m, jenis, v, rig, ragam, (gerak, kp)))
    if dekat and jenis == "dwarf":
        return Cetakan(lambda m: KHUSUS[jenis](m, v, 2 * pi * f / N_G / 3, 0 if gerak in ("diam", "lutut", "duduk") else 1.0, dict(_rig=rig, rupa=(0, 1, 5)[ragam % 3], emas=1.0 if ragam < 3 else 0.0, senyum=.9 if ragam < 3 else .2, marah=0, buka=.5 if gerak == "sorak" else 0, alat="beliung" if gerak == "hantam" else "palu")))
    if dekat:
        return Cetakan(lambda m: KHUSUS[jenis](m, v, 2 * pi * f / N_G / 3, 0.0 if gerak in TANPA_SENJATA else 1.0, dict(_rig=rig, rupa=ragam, buka=.85 if gerak in ("sorak", "kejark", "kepal") else .15, mata=.9 if gerak != "lutut" else .5, alat=("kapak", "tombak", "golok")[ragam % 3] if jenis == "orc" else {"goblin": "tombak"}.get(jenis, None) or R_ and None or None) if jenis in ("orc", "goblin") else dict(_rig=rig, rupa=ragam + (1 if jenis == "kelinci" else 0), kulit={"serigala": (12, 27, 28), "singa": (31, 25, 50)}.get(jenis, (R_[jenis]["kulit"],) * 3)[ragam % 3], buka=.85 if gerak in ("sorak", "kejar") else .15, alat={"serigala": "tombak", "singa": "tombak"}.get(jenis) if ragam == 1 and gerak in ("siaga", "diam", "sorak", "jalan") else None)))
    return Cetakan(lambda m: _ringkas(m, jenis, v, rig, ragam, gerak))


def bala(m, jenis, p, yaw, gerak, T, benih=0, s=None, dekat=13.0, sela=3.0, laju=1.0, waras=False):
    """Banyak monster sekaligus; yang dekat kamera rinci."""
    p = np.atleast_2d(np.asarray(p, float))
    N = len(p)
    if N == 0:
        return
    yaw = np.broadcast_to(np.asarray(yaw, float), N)
    q = np.random.default_rng(benih + 31).random((3, max(N, 1)))
    s = (BESAR[jenis] if s is None else s) * (.92 + .18 * q[1])
    d = np.linalg.norm(p + V(0, 1.5, 0) - m.eye, axis=1)
    ok = d > sela
    L = GERAK_G[gerak][2] - GERAK_G[gerak][1] if gerak != "sorak" else .62
    fz = N_G * (laju * T / L * (.92 + .16 * q[2]) + q[0])
    f, wz = np.floor(fz).astype(int) % N_G, fz - np.floor(fz)                    # wz = letak di antara dua pose
    w = (3 * q[1] * .999).astype(int) + (3 if waras else 0)
    dk = d < dekat
    for z in set(zip(f[ok].tolist(), w[ok].tolist(), dk[ok].tolist())):
        i = ok & (f == z[0]) & (w == z[1]) & (dk == z[2])
        _cetak_g(jenis, gerak, z[0], z[1], z[2]).taruh(m, p[i], yaw[i], s[i], _cetak_g(jenis, gerak, (z[0] + 1) % N_G, z[1], z[2]), wz[i])


# ------------------------------------------------------------ naga liar bersayap
def naga_liar(m, T, o, Q, s=1.0, warna=(MERAH_BARA, KREM), kepak=0.0, tidur=0.0, buka=.3, leher=0.0, sayap=1.0, ekor=0.0, rebah=0.0):
    """Naga liar. o = letak badan, Q = arah (z depan, y atas). kepak = sudut sayap, tidur 0..1 = mata menutup dan tubuh lemas."""
    w1, w2 = warna
    P = lambda x, y, z: o + s * (Q @ V(x, y, z))
    lem = tidur
    # tulang punggung: ekor -> badan -> leher -> kepala
    t = np.linspace(0, 1, 27)
    X = np.zeros((27, 3))
    for i, u in enumerate(t):
        if u < .42:
            a = (.42 - u) / .42
            X[i] = (.55 * a * a * sin(2.0 * T + 3 * a) * (1 - lem) + ekor * a * a, .05 * a - (.9 - .42 * rebah) * lem * a * a + .35 * a * a * (1 - lem), -1.1 - 4.2 * a)
        elif u < .66:
            a = (u - .42) / .24
            X[i] = (0, .10 * sin(pi * a), -1.1 + 2.2 * a)
        else:
            a = (u - .66) / .34
            X[i] = (leher * a * a, (.1 + 1.5 * sin(1.3 * a)) * a * (1 - lem) - (1.3 - .78 * rebah) * lem * a * a, 1.1 + 1.9 * a + .5 * lem * a)
    r = np.interp(t, [0, .15, .42, .55, .66, .80, 1], [.03, .16, .62, .86, .62, .36, .28])
    X = np.array([P(*x) for x in X])
    D = unit(np.gradient(X, axis=0))
    A = unit(np.cross(np.broadcast_to(Q @ V(0, 1, 0), D.shape), D) + 1e-6)
    C = np.cross(D, A)
    b = np.linspace(0, 2 * pi, 17)
    N = A[:, None] * np.sin(b)[None, :, None] + C[:, None] * np.cos(b)[None, :, None]
    q = X[:, None] + s * r[:, None, None] * N
    nn = N
    if np.dot(np.cross(q[2, 0] - q[1, 0], q[1, 1] - q[1, 0]), N[1, 0]) > 0:
        q, nn = q[:, ::-1], N[:, ::-1]
    m.add(q, CAT, w1, nn)
    m.add(q + .05 * s * nn, 3, n=nn)
    for i in range(9, 26):                                                     # perut dan duri punggung
        m.ball(X[i] - .30 * s * r[i] * C[i], .80 * s * r[i], CAT, w2, n=11, m=8)
    for i in range(1, 26):
        tanduk(m, X[i] + .88 * s * r[i] * C[i], unit(C[i] - .6 * D[i]), V(0, 0, 0), s * (.20 + .42 * r[i]), s * (.05 + .11 * r[i]), w2, 3, 6, .02 * s)
    H = np.column_stack((A[-1], C[-1], D[-1])) @ tilt(.55 * (1 - lem) + .1 - .45 * rebah)
    c = X[-1]
    K = lambda x, y, z: c + s * (H @ V(x, y, z))
    bola(m, K(0, .06, .22), s * V(.40, .34, .46), CAT, H, .034 * s, w1, 19, 13)
    bola(m, K(0, 0, .70), s * V(.27, .19, .42), CAT, H, .030 * s, w1, 19, 12)
    J = H @ tilt(.55 * buka)
    bola(m, K(0, -.16, .30) + s * (J @ V(0, -.05, .34)), s * V(.24, .10, .42), CAT, J, .026 * s, w1, 17, 10)
    if buka > .15:
        bola(m, K(0, -.12, .62), s * V(.19, .06, .30), CAT, H, 0, MERAH_BARA if w1 != MERAH_BARA else KULIT_PERSIK, 13, 7)
    for d in (-1, 1):
        for z in (.55, .78, .98):
            tanduk(m, K(.20 * d * (1.25 - .35 * z), -.08, z), H @ V(0, -1, .1), V(0, 0, 0), .15 * s, .04 * s, KERTAS, 3, 5, .008 * s)
        tanduk(m, K(.22 * d, .28, .02), H @ unit(V(.35 * d, .6, -1)), H @ V(0, .3, 0), .85 * s, .12 * s, KREM, 7, 8, .024 * s)
        e = K(.26 * d, .17, .46)
        if tidur > .5:
            m.rod(e + s * (H @ V(.03 * d, 0, -.12)), e + s * (H @ V(-.01 * d, -.04, .12)), .030 * s, HITAM, 0, 6)
        else:
            bola(m, e, s * V(.06, .09, .12), HITAM, H, 0, 0, 11, 7)
            bola(m, e + s * (H @ V(.03 * d, 0, 0)), s * V(.05, .07 * (1 - tidur), .09), PIJAR, H, 0, 3, 11, 7)
        bola(m, K(.09 * d, .10, 1.08), s * V(.03, .025, .03), HITAM, H, 0, 0, 7, 5)
        # sayap: tiga jari dan selaput
        a0 = P(.45 * d, .45, .55)
        ang = kepak - .9 * lem
        u1 = Q @ unit(V(d * cos(ang), sin(ang) + .15, .10))
        siku = a0 + 1.7 * s * sayap * u1
        ang2 = .55 * kepak - .25 - .6 * lem
        ujung = [siku + s * sayap * L * (Q @ unit(V(d * cos(ang2) * x, sin(ang2) * x + .1 * (1 - x), z))) for L, x, z in ((3.0, 1.0, .10), (2.9, .92, -.42), (2.5, .62, -.85), (2.0, .20, -1.1))]
        for p_, q_, rr in ((a0, siku, .15), *[(siku, z, .085) for z in ujung]):
            m.rod(p_, q_, rr * s, CAT, w1, 7)
            m.rod(p_, q_, (rr + .035) * s, 3, 0, 7)
        tepi = [*ujung, P(.40 * d, .20, -1.0)]
        for z0, z1 in zip(tepi, tepi[1:]):
            g_ = []
            for v_ in np.linspace(0, 1, 5):
                e_ = lerp(z0, z1, v_) - .30 * sin(pi * v_) * (lerp(z0, z1, v_) - siku)
                g_.append([lerp(siku if z1 is not tepi[-1] or v_ < 1 else a0, e_, h) for h in np.linspace(0, 1, 5)])
            lembar(m, np.array(g_), CAT, PLUM if w1 != PLUM else TIRUS)
        for z, f in ((.55, 1), (-.75, 1.15)):                                  # kaki
            a_ = P(.48 * d, -.30, z)
            b_ = a_ + s * f * (Q @ V((.18 + .3 * rebah) * d, -.50 + .30 * rebah, .20 - .3 * lem))
            c_ = b_ + s * f * (Q @ V((.02 + .3 * rebah) * d, -.50 + .28 * rebah, -.16 - .2 * lem + .7 * rebah))
            for p_, q_, rr in ((a_, b_, .20), (b_, c_, .13)):
                m.rod(p_, q_, rr * s, CAT, w1, 8)
                m.rod(p_, q_, (rr + .035) * s, 3, 0, 8)
            for x in (-1, 0, 1):
                tanduk(m, c_, Q @ unit(V(.4 * x, -.35, 1)), V(0, 0, 0), .28 * s, .06 * s, KREM, 3, 5, .014 * s)
    return c, H


__all__ = ["palu", "beliung", "R_", "BESAR", "bala", "naga_liar", "kapak", "gada_kayu", "tombak", "perisai", "busur_", "badan_makhluk"]
