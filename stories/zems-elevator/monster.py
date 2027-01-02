"""Penghuni menara yang membenci Raja Vorg: setan kecil, yeti, batu lava, kembang karnivora, penghuni kantor dan bak mandi, mata raksasa, dan cacing lorong lift."""
from functools import lru_cache
from math import cos, pi, sin

import numpy as np
from engine.core import Mesh, V, align, ease, eye3, lerp, normals, roll, rot, roundmesh, tilt, unit
from menara import NYALA_K, _daun, _kerucut, kotak
from potong import Bentuk, putaran, tabur
from tetap import juntai
from tokoh import CAT, HITAM, bola, putar

#            badan, perut, mata, tanduk, anggota
JENIS = dict(hijau=(3, 35, 1, 2, 3), ungu=(41, 7, 2, 1, 41), yeti=(89, 24, 2, 0, 89), lava=(32, 32, 2, 3, 32), biru=(5, 24, 2, 0, 5), kantor=(6, 25, 1, 2, 6), jingga=(6, 25, 2, 2, 6))


@lru_cache(None)
def badan_(jenis, rasa):
    """Badan bulat berjari-jari 1, menghadap +z. rasa 0 marah, 1 kaget, 2 mengantuk."""
    w, pr, nm, td, _ = JENIS[jenis]

    def g(m):
        bola(m, V(0, 0, 0), V(1.0, .95, .90), CAT, eye3, .045, w, 27, 19)
        if jenis != "lava":
            bola(m, V(0, -.22, .24), V(.72, .66, .70), CAT, eye3, 0, pr, 21, 13)
        sudut = [(0, .30, .36)] if nm == 1 else [(-.33, .28, .25), (.33, .26, .25)]
        for x, y, r in sudut:
            z = .90 * np.sqrt(max(.05, 1 - x * x - (y / .95) ** 2))
            c = V(x, y, z - .04)
            bola(m, c, V(r, r * (1.12 if rasa == 1 else 1), .13), CAT, eye3, .030, 2 if jenis == "lava" else 15, 21, 13)
            bola(m, c + V(0, -.02 if rasa else -.03, .10), V(r, r, .2) * (.30 if rasa == 1 else .46), HITAM, eye3, 0, 0, 13, 9)
            m.ball(c + V(-.25 * r, .22 * r, .20), .15 * r, CAT, 15, n=7, m=5)
            if rasa != 1:                                                      # kelopak: miring saat marah, setengah menutup saat mengantuk
                q = roundmesh(21, 9)
                a = q[:, :, 1] > (.10 if rasa == 0 else -.05)
                s = (0 if nm == 1 else np.sign(x)) * .50 * (rasa == 0)
                R = roll(s)
                u = np.linspace(-1, 1, 15)
                t = np.linspace(0, 1, 6)[:, None]
                yy = lerp(.40 if rasa == 0 else -.02, 1.0, t) + 0 * u
                xx = u * np.sqrt(np.maximum(0, 1 - yy ** 2))
                zz = np.sqrt(np.maximum(0, 1 - xx ** 2 - yy ** 2))
                p = np.stack((1.14 * r * xx, 1.14 * r * yy, .215 * zz + .012), 2) @ R.T + c
                n_ = normals(p, False)
                if n_[3, 7] @ V(0, 0, 1) < 0:
                    p_, n_ = p[:, ::-1], normals(p[:, ::-1], False)
                else:
                    p_ = p
                m.add(p_, CAT, w, n_, None, False)
                e = p[0]
                for a_, b_ in zip(e, e[1:]):
                    m.rod(a_, b_, .026, HITAM, 0, 6)
        mw, mh = (.46, .26) if rasa == 0 else (.24, .24) if rasa == 1 else (.22, .05)
        cy = -.34
        c = V(0, cy, .90 * np.sqrt(1 - (cy / .95) ** 2) - .03)
        bola(m, c, V(mw, mh, .10), CAT, tilt(.28), .026, 13, 21, 13)
        if rasa == 0:
            bola(m, c + V(0, -.10, .045), V(.26, .11, .07), CAT, tilt(.28), 0, 46, 13, 9)
            for x, d, L in ((-.28, 1, .20), (.28, 1, .20), (-.12, -1, .13), (.12, -1, .13), (-.32, -1, .13), (.32, -1, .13)):
                y = -d * mh * np.sqrt(1 - (x / mw) ** 2)
                m.add(_kerucut(c + V(x, y * .92, .09 - .05 * d), V(0, d * L, .02), .070, 9), CAT, 81)
        if td:                                                                 # tanduk
            for d in ((-1, 1) if td != 1 else (0,)):
                p = [V(d * (.48 + .22 * u), .74 + .62 * u, -.02) + V(-.10 * d * u * u, 0, .0) for u in np.linspace(0, 1, 7)] if td != 1 else [V(0, .84 + .62 * u, .05 + .12 * u * u) for u in np.linspace(0, 1, 7)]
                juntai(m, p, .17 * np.array([1, .95, .82, .66, .46, .25, .03]), CAT, 79 if jenis != "lava" else 2, .026, 1, 13)
        if jenis == "yeti":                                                    # bulu runcing
            for y, n, L in ((.55, 9, .62), (.15, 13, .58), (-.3, 13, .50)):
                for i in range(n):
                    a = 2 * pi * (i + .5 * (y > 0)) / n
                    if cos(a) > .55 and y < .5:
                        continue
                    r = np.sqrt(1 - y * y)
                    o = V(r * sin(a), y, .9 * r * cos(a))
                    dd = unit(o + V(0, -.55, 0))
                    juntai(m, [o * .90 + dd * L * u for u in np.linspace(0, 1, 5)], .15 * np.array([1, .9, .65, .35, .03]), CAT, 89 if i % 2 else 28, .024, 1, 9)
        if jenis == "lava":
            for i in range(11):                                                # retakan menyala dan rambut api
                a, y = 2.4 * i, -.75 + .14 * i
                r = np.sqrt(max(0, 1 - y * y))
                o = V(r * sin(a), y, .9 * r * cos(a))
                if o[2] > .55 and abs(o[0]) < .6:
                    continue
                m.ball(o * .97, V(.15, .10, .15), NYALA_K, 0, n=9, m=7)
            for i, (x, L) in enumerate(((-.34, .55), (-.12, .85), (.14, .95), (.36, .6))):
                juntai(m, [V(x + .10 * sin(4 * u + i), .78 + L * u, -.05) for u in np.linspace(0, 1, 7)], .22 * np.array([.8, 1, .95, .75, .5, .26, .02]), NYALA_K, 0, .026, 1, 11)
        if jenis == "kantor":                                                  # dasi
            kotak(m, V(0, -.66, .80), (.17, .13, .10), CAT, 44, tilt(.7), .02)
            m.add(_kerucut(V(0, -1.22, .78), V(0, .55, .06), .16, 5), CAT, 44)
    return Bentuk(g)


def anggota(m, a, b, tekuk, r, v, telapak=0.0, cakar=True):
    """Lengan atau kaki melengkung dari a ke b dengan gumpalan di ujungnya."""
    c = .5 * (a + b) + tekuk
    u = np.linspace(0, 1, 8)[:, None]
    p = (1 - u) ** 2 * a + 2 * u * (1 - u) * c + u * u * b
    juntai(m, p, r * np.linspace(1.1, .85, 8), CAT, v, .030, 1, 9)
    d = unit(p[-1] - p[-3])
    bola(m, b + .10 * d, telapak or 1.7 * r, CAT, eye3, .030, v, 11, 8)
    if cakar:
        x = unit(np.cross(d, V(.1, .3, 1)))
        for s in (-1, 0, 1):
            m.add(_kerucut(b + (.10 + 1.2 * r) * d + 1.1 * r * s * x, d * 1.9 * r + .5 * s * r * x, .65 * r, 7), CAT, 81)


def setan(m, c, R, jenis="hijau", s=1.0, rasa=0, ka=(-1.25, .95, .55), ki=(1.25, .95, .55), kr=(-.42, -1.45, .1), kl=(.42, -1.45, .1), cangkir=False):
    """c = pusat badan di dunia, R = kerangkanya. Tangan dan kaki dalam koordinat badan."""
    q = Mesh()
    q.materials, q.eye, q.uniforms, q.air = m.materials, np.asarray(m.eye, float), m.uniforms, None
    v = JENIS[jenis][4]
    c, w = np.asarray(c, float), lambda p: np.asarray(c, float) + s * (R @ np.asarray(p, float))
    for d, t in ((-1, ka), (1, ki)):
        anggota(m, w((.82 * d, .05, .1)), w(t), s * (R @ V(.28 * d, -.12, .05)), .15 * s, v)
    for d, t in ((-1, kr), (1, kl)):
        anggota(m, w((.40 * d, -.75, 0)), w(t), s * (R @ V(.10 * d, 0, .22)), .17 * s, v, .30 * s, False)
    tabur(m, badan_(jenis, rasa), c, R, s)
    if cangkir:
        o = w(np.asarray(ka) + V(0, .30, .12))
        putar(m, o, np.array([.02, .24, .26, .26, .21, .20, .02]) * s, np.array([-.22, -.22, -.1, .24, .24, .12, .12]) * s, CAT, 4, R, garis=.025, n=17)


def dekat_lensa(m, c, r=3.2):
    """Benda c berada di depan lensa atau menutupi garis pandang yang dekat kamera."""
    return np.linalg.norm(np.asarray(c, float) - np.asarray(m.eye, float)) < r


def _ayun(T, j, k=9.0):
    return sin(k * T + 1.7 * j), cos(k * T + 1.7 * j)


def serbu(m, T, c, yaw, jenis, s=1.0, j=0, rasa=0, naik=1.0):
    """Setan menyerbu: tangan mencakar, kaki berlari."""
    if dekat_lensa(m, c, 3.2 * s):
        return
    a, b = _ayun(T, j, 13)
    setan(m, c, rot(yaw) @ tilt(.18) @ roll(.10 * a), jenis, s, rasa, (-1.0, .75 + .55 * naik + .30 * a, .95), (1.0, .75 + .55 * naik - .30 * a, .95), (-.42, -1.35 + .20 * max(0, a), .55 * a), (.42, -1.35 + .20 * max(0, -a), -.55 * a))


def terpental(m, c, W, jenis, s=1.0, j=0):
    """Setan terlempar: anggota badan terbuka."""
    setan(m, c, W, jenis, s, 1, (-1.35, .85, -.25), (1.35, .70, -.1), (-.75, -1.25, .45), (.80, -1.15, .25))


class Lempar:
    """Lintasan setan: datang dari a ke p (detik kena t1, lama datang d), lalu terpental ke arah v sambil berputar w."""

    def __init__(s, jenis, a, p, t1, d, v, w=(6, 2, 3), skala=1.0, j=0, lompat=1.2):
        s.jenis, s.a, s.p, s.t1, s.d, s.v, s.w, s.s, s.j, s.lompat = jenis, V(*a), V(*p), t1, d, V(*v), V(*w), skala, j, lompat

    def gambar(s, m, T, yaw=pi, lantai=None):
        t = T - s.t1
        if t <= 0 and np.linalg.norm(lerp(s.a, s.p, max(0, 1 + t / s.d)) - np.asarray(m.eye, float)) < 3.4 * s.s:
            return                                                             # tepat di depan lensa
        if t <= 0:
            u = max(-.6, 1 + t / s.d)
            if u < 0:
                serbu(m, T, s.a + V(0, .06 * abs(sin(9 * T + s.j)), 0), yaw, s.jenis, s.s, s.j)
                return
            serbu(m, T, lerp(s.a, s.p, u) + V(0, s.lompat * 4 * u * (1 - u), 0), yaw, s.jenis, s.s, s.j)
        elif t < 1.6:
            c = s.p + s.v * t - V(0, 6.5 * t * t, 0)
            if np.linalg.norm(c - np.asarray(m.eye, float)) < 2.0 * s.s:
                return
            if lantai is not None:
                c[1] = max(c[1], lantai + .8 * s.s)
            terpental(m, c, putaran(s.w * t)[0] @ rot(yaw) @ tilt(-.35), s.jenis, s.s, s.j)


# ------------------------------------------------------------ kembang karnivora
@lru_cache(None)
def _kelopak():
    def g(m):
        for j in range(8):
            a = 2 * pi * j / 8
            _daun(m, V(.7 * sin(a), .7 * cos(a), -.05), V(sin(a), cos(a), .55), 1.25, 41 if j % 2 else 7)
        bola(m, V(0, 0, -.1), V(1, 1, .7), CAT, eye3, .05, 41, 23, 15)
        bola(m, V(0, 0, .30), V(.80, .80, .36), CAT, eye3, .03, 13, 23, 13)
        for j in range(12):
            a = 2 * pi * j / 12
            m.add(_kerucut(V(.76 * sin(a), .76 * cos(a), .42), V(-.42 * sin(a), -.42 * cos(a), .25), .12, 7), CAT, 81)
        for d in (-1, 1):
            bola(m, V(.42 * d, .98, .25), V(.25, .25, .2), CAT, eye3, .03, 15, 15, 11)
            bola(m, V(.42 * d, .97, .42), V(.12, .12, .08), HITAM, eye3, 0, 0, 11, 8)
    return Bentuk(g)


def kembang(m, akar, c, R, s=1.0):
    u = np.linspace(0, 1, 14)[:, None]
    k = .5 * (akar + c) + V(1.2, .8, 1.5)
    p = (1 - u) ** 2 * akar + 2 * u * (1 - u) * k + u * u * c
    juntai(m, p, .30 * s * np.ones(14), CAT, 84, .04, 1, 11)
    for i in (4, 8):
        _daun(m, p[i], V((-1) ** i, .8, .2), 1.5 * s, 85)
    tabur(m, _kelopak(), c, R, s)


# ------------------------------------------------------------ bak mandi dan bebek karet
@lru_cache(None)
def bak_():
    def g(m):
        t = np.linspace(0, 2 * pi, 37)
        def cincin(rx, rz, y):
            return np.stack((rx * np.sin(t), 0 * t + y, rz * np.cos(t)), 1)
        q = np.stack([cincin(1.5, .8, .35), cincin(2.0, 1.15, .7), cincin(2.15, 1.3, 1.9), cincin(2.32, 1.46, 2.0), cincin(2.32, 1.46, 2.12), cincin(2.05, 1.2, 2.1), cincin(2.0, 1.1, 1.6)])
        n = normals(q)
        m.add(q, CAT, 15, n, q)
        m.add(q + .05 * n, 3, n=n)
        m.add(np.stack((cincin(.01, .01, 1.85), cincin(2.04, 1.18, 1.85))), CAT, 24, None, None, False)
        m.add(np.stack((cincin(2.04, 1.18, 1.85), cincin(.01, .01, 1.85))), CAT, 24, None, None, False)
        for x in (-1.3, 1.3):
            for z in (-.7, .7):
                m.ball(V(x, .22, z), .24, CAT, 94, n=11, m=8)
        z = np.random.default_rng(3).random((20, 3))
        for a, b, c in z:
            m.ball(V(1.7 * cos(6.3 * a) * b ** .5, 1.92, .95 * sin(6.3 * a) * b ** .5), .16 + .16 * c, CAT, 15, n=11, m=8)
    return Bentuk(g)


def bebek(m, c, R=eye3, s=1.0):
    w = lambda *q: np.asarray(c, float) + s * (R @ V(*q))
    bola(m, w(0, .12, 0), V(.24, .18, .32) * s, CAT, R, .02, 2, 15, 11)
    bola(m, w(0, .38, .16), .17 * s, CAT, R, .02, 2, 13, 9)
    bola(m, w(0, .35, .34), V(.09, .04, .08) * s, CAT, R, .014, 6, 9, 7)
    for d in (-1, 1):
        m.ball(w(.08 * d, .43, .29), .03 * s, HITAM, 0, n=7, m=5)


# ------------------------------------------------------------ mata raksasa di lantai 99
@lru_cache(None)
def _muka_raksasa(rasa):
    def g(m):
        bola(m, V(0, 0, 0), V(5.6, 5.4, 4.6), CAT, eye3, .14, 95, 41, 27)
        c = V(0, 1.1, 4.05)
        bola(m, c, V(2.5, 2.5, 1.0), CAT, eye3, .12, 15, 33, 21)
        bola(m, c + V(0, 0, .62), V(1.45, 1.45, .55) * (1 if rasa == 0 else .75), CAT, eye3, .05, 2, 27, 17)
        bola(m, c + V(0, 0, 1.0), V(.55, 1.1, .25) if rasa == 0 else V(.30, .30, .25), HITAM, eye3, 0, 0, 19, 13)
        m.ball(c + V(-.6, .7, 1.05), .28, CAT, 15, n=11, m=8)
        bola(m, V(0, -2.5, 3.6), V(2.3, .9, .8) if rasa == 0 else V(1.1, 1.1, .8), CAT, tilt(.4), .09, 13, 27, 15)
        if rasa == 0:
            for x in (-1.5, -.75, 0, .75, 1.5):
                m.add(_kerucut(V(x, -1.85 - .0 * x, 4.25 - .12 * x * x), V(0, -.75, .1), .30, 9), CAT, 81)
        for d in (-1, 1):
            juntai(m, [V(d * (3.2 + 1.9 * u), 4.0 + 3.4 * u - .0, -.3) + V(-1.2 * d * u * u, 0, 0) for u in np.linspace(0, 1, 9)], .95 * np.array([1, .97, .9, .8, .68, .54, .38, .2, .03]), CAT, 79, .10, 1, 17)
        if rasa == 0:                                                          # alis tunggal marah
            juntai(m, [V(x, 3.75 - .5 * (1 - abs(x) / 2.6), 3.75 - .12 * x * x) for x in np.linspace(-2.6, 2.6, 9)], .42 * np.array([.3, .8, 1, 1, 1, 1, 1, .8, .3]), CAT, 69, .07, .8, 11)
    return Bentuk(g)


def raksasa(m, c, R, rasa=0, s=1.0):
    tabur(m, _muka_raksasa(rasa), c, R, s)


def tangan_raksasa(m, bahu, c, R, kepal=0.0, s=1.0, v=95):
    """Tangan sebesar pintu; R: y ke arah jari, z telapak. kepal 0 terbuka, 1 mengepal."""
    anggota(m, np.asarray(bahu, float), np.asarray(c, float), V(0, -1.5, 0), .75 * s, v, 1.1 * s, False)
    bola(m, c, V(1.30, 1.25, .62) * s, CAT, R, .09, v, 21, 13)
    for i, x in enumerate((-.95, -.32, .32, .95)):
        a = np.linspace(0, 1, 6)
        t = lerp(.25, 2.5, kepal) * a
        L = (1.5, 1.75, 1.7, 1.4)[i] * s
        y = np.cumsum(np.r_[0, np.cos(t[1:])]) / 5
        z = np.cumsum(np.r_[0, np.sin(t[1:])]) / 5
        p = np.array([c + R @ V(x * s * (1 + .12 * k * (1 - kepal)), .95 * s + L * yy, .1 * s + L * zz) for k, yy, zz in zip(a, y, z)])
        juntai(m, p, .36 * s * np.array([1, 1, .98, .92, .82, .55]), CAT, v, .07, 1, 11)
        d = unit(p[-1] - p[-2])
        m.add(_kerucut(p[-1], d * .75 * s, .27 * s, 9), CAT, 69)
    p = np.array([c + R @ (s * V(1.05 + .95 * u - .9 * kepal * u, -.35 + .95 * u, .25 + .8 * kepal * u)) for u in np.linspace(0, 1, 6)])
    juntai(m, p, .40 * s * np.array([1, 1, .97, .9, .8, .5]), CAT, v, .07, 1, 11)


# ------------------------------------------------------------ cacing raksasa penghuni lorong lift
RC = 2.7


@lru_cache(None)
def _ruas_cacing(j):
    def g(m):
        bola(m, V(0, 0, 0), V(RC, 1.25, RC), CAT, eye3, .10, (42, 3)[j % 2], 29, 13)
        for i in range(5):
            a = 2 * pi * i / 5 + .6 * j
            m.add(_kerucut(V(.93 * RC * sin(a), 0, .93 * RC * cos(a)), V(.8 * sin(a), .35, .8 * cos(a)), .34, 9), CAT, 2)
    return Bentuk(g)


@lru_cache(None)
def _rahang(b):
    """Setengah kepala: kubah ke arah +y, engsel di x=0; b 0 atas (bermata), 1 bawah."""
    def g(m):
        th = np.linspace(0, pi, 21)[None]                                      # kubah setengah: z >= 0
        ph = np.linspace(0, pi / 2, 11)[:, None]
        y = 3.6 * np.sin(ph) + 0 * th
        r = RC * 1.12 * np.cos(ph) ** .7
        q = np.stack((r * np.cos(th), y, r * np.sin(th)), 2)
        n = normals(q, False)
        if (n[4, 10] @ V(0, 0, 1)) < 0:
            q, n = q[:, ::-1], -n[:, ::-1]
        m.add(q, CAT, 42, n, q)
        m.add(q + .10 * n, 3, n=n)
        m.add(q[:, ::-1] - .12 * n[:, ::-1], CAT, 46, -n[:, ::-1])
        for s in (-1, 1):                                                      # gigi di tepi
            for i, a in enumerate(np.linspace(.12, 1.25, 7)):
                o = V(s * RC * 1.05 * cos(a) ** .7, 3.6 * sin(a), .10)
                m.add(_kerucut(o, V(-.30 * s, .1, -1.05 if i % 2 else -.75), .24, 9), CAT, 81)
        if b == 0:
            for s in (-1, 1):
                for (x, yy, rr) in ((1.1, 1.35, .62), (1.85, .55, .38)):
                    z = RC * 1.12 * np.sqrt(max(.05, (1 - (yy / 3.6) ** 2) ** .7 - (x / (RC * 1.12)) ** 2))
                    c = V(s * x, yy, z)
                    bola(m, c, V(rr, rr, .5 * rr), CAT, tilt(-.25), .06, 2, 19, 13)
                    bola(m, c + V(-.06 * s, .02, .36 * rr), V(.20 * rr, .62 * rr, .24 * rr), HITAM, tilt(-.25), 0, 0, 13, 9)
    return Bentuk(g)


def cacing(m, p, buka=.5, putar_=0.0, terang=True):
    """p: titik-titik badan dari kepala (p[0]) ke ekor. Kepala menghadap p[0]-p[1]."""
    p = np.asarray(p, float)
    d = unit(p[0] - p[1])
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    for j, s in enumerate(np.arange(1.0, L[-1], 1.75)):
        c = np.array([np.interp(s, L, p[:, i]) for i in range(3)])
        e = np.array([np.interp(s - .3, L, p[:, i]) for i in range(3)]) - np.array([np.interp(s + .3, L, p[:, i]) for i in range(3)])
        k = 1 - .55 * ease(.6 * L[-1], L[-1], s)
        tabur(m, _ruas_cacing(j % 2), c, align(unit(e)) @ rot(.5 * j), k)
    A = align(d) @ rot(putar_)
    bola(m, p[0] - .2 * d, V(RC, 1.2, RC) * .98, CAT, A, 0, 46, 21, 11)
    for b, s in ((0, 1), (1, -1)):
        R = A @ tilt(s * (.06 + .80 * buka)) @ (eye3 if s > 0 else rot(pi))
        tabur(m, _rahang(b), p[0] + 0 * d, R)


__all__ = [n for n in dir() if not n.startswith("__")]
