"""Alam dan sihir cerita The Last War Between Ninja and Samurai: naga api, naga es, dinding es, kobaran, salju, maple, panji, atap, benteng."""
from functools import lru_cache
from math import cos, pi, sin

import numpy as np
from pejuang import *  # noqa: F401,F403
from pejuang import ES, _arah, normals
from ninja import *  # noqa: F401,F403
from ninja import (ARANG, BATA, BESI, BULU_TUA, CAT, COKELAT, EMAS, GADING, HITAM, JINGGA, KERTAS, KHEKI, KREM, KUNING, MERAH, NAVY, PIJAR, TOSCA, UBAN, Cetakan, V, atap, bara, bola, ease, eye3, kotak, lerp, nyala, percik, putar, roll, rot, roundmesh, segi, tanduk, tilt, unit, up)
from scipy.interpolate import PchipInterpolator

SALJU, DANAU, SUNGAI_, GUGUR, NAGA_, KUBAH = 231, 232, 233, 234, 235, 237


def kubah(m, jenis):
    """Langit cerita: 0 danau dua warna, 1 senja musim gugur, 2 malam bersalju, 3 fajar kelabu."""
    q = roundmesh(61, 31)
    m.add(m.eye + 330 * q, KUBAH, float(jenis), -q, q)


def salju_turun(m, T, c, r=11.0, n=120, laju=.16, h=11.0, benih=5, angin=1.4, besar=.045):
    q = np.random.default_rng(benih).random((5, n))
    u = (laju * T * (.7 + .6 * q[3]) + q[2]) % 1
    p = np.asarray(c, float) + np.stack((2 * r * (q[0] - .5) + angin * (u - .5) * 3 + .6 * np.sin(5 * u + 9 * q[4]), h * (1 - u), 2 * r * (q[1] - .5) + .5 * np.cos(4 * u + 7 * q[3])), 1)
    ok = np.linalg.norm(p - m.eye, axis=1) > 1.4
    bara(m, p[ok], (besar * (.6 + .9 * q[4]) * np.minimum(1, 8 * u * (1 - u) * 1.2))[ok], 7, False)


def bara_api(m, T, c, r=9.0, n=70, h=9.0, laju=.35, benih=8, warna=0, besar=.055):
    q = np.random.default_rng(benih).random((4, n))
    u = (laju * T * (.6 + .8 * q[3]) + q[2]) % 1
    p = np.asarray(c, float) + np.stack((2 * r * (q[0] - .5) + .8 * np.sin(4 * u + 9 * q[3]), h * u, 2 * r * (q[1] - .5)), 1)
    s = besar * np.sin(pi * u) * (.5 + q[3])
    s = s * np.clip(np.linalg.norm(p - m.eye, axis=1) / (90 * besar) - .25, 0, 1)   # mengecil di dekat lensa, tidak menjadi bola besar
    ok = s > .002
    bara(m, p[ok], s[ok], warna)


def uap(m, T, c, r, n, tebal, benih=3, s=2.2, h=3.0, warna=3):
    """Gulungan uap putih. tebal 0..1."""
    if tebal <= .02:
        return
    q = np.random.default_rng(benih).random((5, n))
    u = (.22 * T * (.6 + .8 * q[3]) + q[2]) % 1
    p = np.asarray(c, float) + np.stack((2 * r * (q[0] - .5), h * u + .4, 2 * r * (q[1] - .5)), 1)
    ok = np.linalg.norm(p - m.eye, axis=1) > 3.0
    asap(m, p[ok], (s * (.6 + .7 * q[4]) * (.5 + u))[ok], np.clip(1 - tebal * np.sin(pi * np.clip(u, .02, .98)) ** .6 * 1.0, .02, .98)[ok], warna, benih)


@lru_cache(None)
def _kristal_cetak(j):
    q = np.random.default_rng(j).random(4)
    return Cetakan(lambda m: [kristal(m, V(.18 * (i - 1), 0, .12 * sin(2.4 * i + j)), unit(V(.30 * (i - 1) + .2 * (q[0] - .5), 1, .25 * (q[1] - .5))), (.75, 1.0, .62)[(i + j) % 3], .17, 0, .03) for i in range(3)])


def dinding_es(m, p, u, tinggi, benih=0):
    """Deretan kristal tumbuh. p (N,3) letak, u (N,) 0..1 tumbuh, tinggi (N,)."""
    p, u, tinggi = np.atleast_2d(p), np.atleast_1d(u), np.broadcast_to(tinggi, len(np.atleast_2d(p)))
    s = np.where(u > 0, (1 - (1 - np.clip(u, 0, 1)) ** 3) * (1 + .18 * np.sin(pi * np.clip(u, 0, 1))), 0) * tinggi
    for j in range(4):
        i = (np.arange(len(p)) % 4 == j) & (s > .05)
        if i.any():
            _kristal_cetak(j + benih % 3).taruh(m, p[i], 1.7 * np.arange(len(p))[i] + benih, s[i])


def kobaran(m, T, p, s, warna=0, benih=0):
    """Deretan lidah api."""
    for j, (c, r) in enumerate(zip(np.atleast_2d(p), np.broadcast_to(s, len(np.atleast_2d(p))))):
        if r > .04 and np.linalg.norm(c - m.eye) > 1.6:
            nyala(m, c, float(r) * (.92 + .10 * sin(11 * T + 1.7 * j)), T, j + benih, warna=warna)


# ------------------------------------------------------------ naga timur: badan panjang yang mengikuti jalur kepalanya
class Naga:
    """kunci = [(detik, x, y, z)] jalur kepala. Badan mengikuti jalur yang sama, jadi selalu meliuk."""

    def __init__(self, kunci, jenis, s=1.0, panjang=34.0):
        t = np.array([k[0] for k in kunci], float)
        self.t0, self.t1, self.jenis, self.s, self.L = t[0], t[-1], jenis, s, panjang * s
        P = PchipInterpolator(t, np.array([k[1:4] for k in kunci], float))
        self.w = np.linspace(t[0], t[-1], 1200)
        q = P(self.w)
        g = np.array([np.convolve(np.pad(q[:, i], 30, mode="edge"), np.ones(61) / 61, "valid") for i in range(3)]).T
        self.q = g
        self.d = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(g, axis=0), axis=1))))
        self.arah0 = unit(g[8] - g[0])

    def titik(self, d):
        d = np.atleast_1d(d)
        p = np.stack([np.interp(d, self.d, self.q[:, i]) for i in range(3)], 1)
        return np.where(d[:, None] < 0, self.q[0] + self.arah0 * d[:, None], p)

    def kepala(self, T):
        return self.titik(np.interp(T, self.w, self.d))[0]

    def gambar(self, m, T, dasar, buka=.6, goyang=1.0):
        s, es = self.s, self.jenis == 1
        D = float(np.interp(T, self.w, self.d))
        n = 54
        u = np.linspace(0, 1, n)
        p = self.titik(D - u * self.L)
        t = unit(-np.gradient(p, axis=0))
        x = unit(np.cross(np.broadcast_to(up, t.shape), t) + 1e-6 * V(1, 0, 0))
        y = np.cross(t, x)
        a = (.95 * goyang * s * np.minimum(1, 4 * u) * np.sin(2 * pi * (2.2 * u + .55 * T)))[:, None]
        p = p + a * x + .55 * a * y * np.cos(5 * u)[:, None] + dasar
        t = unit(-np.gradient(p, axis=0))
        x = unit(np.cross(np.broadcast_to(up, t.shape), t) + 1e-6 * V(1, 0, 0))
        y = np.cross(t, x)
        r = s * np.interp(u, [0, .05, .14, .35, .7, .93, 1], [.62, .74, .98, 1.10, .82, .30, .04])
        b = np.linspace(0, 2 * pi, 19)
        N = x[:, None] * np.sin(b)[None, :, None] + y[:, None] * np.cos(b)[None, :, None]
        q = p[:, None] + r[:, None, None] * N
        uv = np.stack(np.broadcast_arrays((u * self.L / s)[:, None], (b / (2 * pi))[None], 0.0), 2)
        d = np.dot(np.cross(q[2, 0] - q[1, 0], q[1, 1] - q[1, 0]), N[1, 0]) < 0
        balik = (lambda z: z) if d else (lambda z: z[:, ::-1])
        m.add(balik(q), NAGA_, float(self.jenis), balik(N), balik(uv))
        m.add(balik(q + .07 * s * N), 3, n=balik(N))
        for j in range(2, n - 2, 2):                                           # surai sepanjang punggung
            o = p[j] + .85 * r[j] * y[j]
            if es or self.jenis == 2 and j % 4 == 0:
                kristal(m, o, unit(y[j] - .8 * t[j]), (.55 + .95 * r[j] / s) * s, .20 * s, 0, .03 * s)
            else:
                nyala(m, o, (.42 + .62 * r[j] / s) * s, T, j, condong=tuple(-.9 * t[j]), warna=0)
        for f, L in ((.24, 1.0), (.55, .9)):                                   # empat kaki bercakar
            i = int(f * (n - 1))
            for e in (-1, 1):
                g_ = .8 * sin(2.6 * T + 3 * f + e)
                a_ = p[i] + .75 * r[i] * e * x[i] - .35 * r[i] * y[i]
                b_ = a_ + s * L * (1.0 * e * x[i] - .55 * y[i] + .5 * g_ * t[i])
                c_ = b_ + s * L * (.25 * e * x[i] - .75 * y[i] + .85 * t[i])
                for P, Q, R in ((a_, b_, .34), (b_, c_, .25)):
                    m.rod(P, Q, R * s, NAGA_, self.jenis + .5, 9)
                    m.rod(P, Q, (R + .06) * s, 3, 0, 9)
                for w in (-1, 0, 1):
                    tanduk(m, c_, unit(.9 * t[i] - .35 * y[i] + .5 * w * x[i]), V(0, 0, 0), .62 * s, .12 * s, KREM if not es else GADING, 4, 6, .03 * s)
        self._kepala(m, T, p[0], np.column_stack((x[0], y[0], t[0])), buka)
        return p[0], t[0]

    def _kepala(self, m, T, c, H, buka):
        s, es, j = self.s * 1.25, self.jenis == 1, float(self.jenis)
        P = lambda a, b, d: c + s * (H @ V(a, b, d))
        K = lambda q, r, R=H, v=j, g=.05: bola(m, q, s * np.asarray(r, float), NAGA_, R, g * s, v, 23, 15)
        K(P(0, .10, .35), (.82, .72, .95))
        K(P(0, .02, 1.45), (.56, .38, .95), v=j)
        J = H @ tilt(.70 * buka)
        q = c + s * (H @ V(0, -.36, .55))
        K(q + s * (J @ V(0, -.10, .75)), (.50, .20, .95), J, j + .5)
        if buka > .08:
            bola(m, P(0, -.20, 1.10), s * V(.42, .16, .75), PIJAR, H, 0, 4 if es else 0, 15, 9)
            bola(m, P(0, -.24, .75), s * V(.30, .20, .40), PIJAR, H, 0, 7 if es else 3, 13, 9)
        for d in (-1, 1):
            es = self.jenis == 1 or self.jenis == 2 and d > 0                  # naga gabungan: satu sisi api, satu sisi es
            for i in range(5):                                                 # taring
                z = .95 + .29 * i
                m.rod(P(.43 * d * (1 - .11 * i), -.18, z), P(.43 * d * (1 - .11 * i), -.18 - (.42 if i in (0, 3) else .24), z + .03), .055 * s, CAT, KERTAS, 6)
                m.rod(q + s * (J @ V(.38 * d * (1 - .11 * i), .02, .55 + .28 * i)), q + s * (J @ V(.38 * d * (1 - .11 * i), .24, .57 + .28 * i)), .05 * s, CAT, KERTAS, 6)
            bola(m, P(.24 * d, .22, 2.25), s * V(.12, .09, .10), HITAM, H, 0, 0, 9, 6)
            e = P(.52 * d, .48, .95)                                            # mata menyala
            bola(m, e, s * V(.24, .17, .26), HITAM, H, 0, 0, 13, 9)
            bola(m, e + s * (H @ V(.07 * d, .03, .06)), s * V(.17, .11, .19), PIJAR, H, 0, 7 if es else 3, 13, 9)
            m.rod(P(.20 * d, .66, 1.35), P(.78 * d, .92, .70), .11 * s, NAGA_, j, 9)
            a = P(.42 * d, .70, .05)                                            # tanduk rusa
            q_ = [a + s * (H @ V(.28 * d * w + .25 * d * w * w, 1.0 * w, -1.55 * w)) for w in np.linspace(0, 1, 6)]
            for i, (A, B) in enumerate(zip(q_, q_[1:])):
                m.rod(A, B, (.15 - .020 * i) * s, ES if es else CAT, 0 if es else EMAS, 8)
                m.rod(A, B, (.20 - .020 * i) * s, 3, 0, 8)
                if i in (1, 3):
                    m.rod(B, B + s * (H @ V(.45 * d, .45, .10)), .08 * s, ES if es else CAT, 0 if es else EMAS, 7)
            w_ = P(.40 * d, .02, 2.15)                                          # kumis panjang
            for i in range(9):
                z_ = w_ + s * (H @ V(d * (.36 - .02 * i), .20 * sin(5 * T - .8 * i + d), -.42 - .02 * i))
                m.rod(w_, z_, (.075 - .007 * i) * s, PIJAR, 4 if es else 3, 6)
                w_ = z_
            for i in range(5):                                                 # surai pipi
                b_, v_ = P(.70 * d, .30 - .22 * i, -.05 - .10 * i), H @ V(.75 * d, .25 - .22 * i, -1.0)
                if es:
                    kristal(m, b_, unit(v_), 1.25 * s, .20 * s, 0, .03 * s)
                else:
                    nyala(m, b_, .72 * s, T, i + 40, condong=tuple(1.1 * unit(v_)), warna=0)


def semburan(m, T, a, b, u, warna=0, s=1.0, n=26):
    """Semburan napas dari a ke b. u 0..1 = seberapa jauh sudah sampai."""
    if u <= 0:
        return
    q = np.random.default_rng(3).random((3, n))
    for j in range(n):
        z_ = (2.6 * T + q[0, j]) % 1
        w = z_ * min(1, u)
        c = lerp(a, b, w) + s * (.25 + 1.5 * w) * V(q[1, j] - .5, q[2, j] - .5, cos(9 * q[1, j]) * .5)
        r = s * (.35 + 1.25 * w) * min(1, 7 * z_) * min(1, 4 * (1 - z_))         # lidah api lahir dan padam perlahan
        if np.linalg.norm(c - m.eye) > 2.4:
            nyala(m, c, r, T, j, condong=tuple(.9 * unit(b - a)), warna=warna)


# ------------------------------------------------------------ benda dunia
def maple(m, c, h=7.0, benih=0, warna=(MERAH, JINGGA, BATA, KUNING)):
    r = np.random.default_rng(benih).random((4, 16))
    b = c + V(.25 * h * (r[0, 0] - .5), .48 * h, .2 * h * (r[1, 0] - .5))
    for x, y, t in ((c, b, .07 * h), (b, b + h * V(.24, .22, .05), .042 * h), (b, b + h * V(-.22, .24, .02), .042 * h), (b, b + h * V(.02, .28, -.18), .036 * h)):
        m.rod(x, y, t, CAT, BULU_TUA, 9)
        m.rod(x, y, t + .05, 3, 0, 9)
    for j in range(13):
        bola(m, c + h * V(.44 * (r[0, j] - .5) * 2, .60 + .36 * r[1, j], .40 * (r[2, j] - .5) * 2), h * V(.17, .12, .17) * (.8 + .5 * r[3, j]), CAT, garis=.05, v=warna[j % 7 % len(warna)], n=13, b=9)


def pohon_mati(m, c, h=7.0, benih=0, salju=True):
    r = np.random.default_rng(benih).random((3, 9))
    p = [c + V(.10 * h * sin(2.2 * u + benih), h * .62 * u, .06 * h * cos(3 * u)) for u in np.linspace(0, 1, 5)]
    for j, (a, b) in enumerate(zip(p, p[1:])):
        m.rod(a, b, (.060 - .009 * j) * h, CAT, BULU_TUA, 9)
        m.rod(a, b, (.060 - .009 * j) * h + .05, 3, 0, 9)
    for j in range(9):
        a = p[1 + j % 4]
        d = unit(V(cos(2.4 * j + benih), .75 + .5 * r[0, j], sin(2.4 * j + benih)))
        b = a + d * h * (.22 + .16 * r[1, j])
        e = b + unit(d + V(.5 * (r[2, j] - .5), .5, .4)) * h * .15
        m.rod(a, b, .020 * h, CAT, BULU_TUA, 7)
        m.rod(b, e, .011 * h, CAT, BULU_TUA, 6)
        if salju:
            m.rod(a + V(0, .02 * h, 0), b + V(0, .018 * h, 0), .015 * h, CAT, KERTAS, 6)


def panji_klan(m, c, T, klan, h=7.0, s=1.0, benih=0, yaw=0.0):
    """Panji panjang: matahari emas di atas merah, atau sabit putih di atas biru."""
    A = rot(yaw)
    m.rod(c, c + V(0, h * s, 0), .07 * s, CAT, COKELAT, 7)
    m.rod(c + V(0, h * s, 0), c + V(0, h * s, 0) + A @ V(1.4 * s, 0, 0), .05 * s, CAT, COKELAT, 6)
    u, w = np.meshgrid(np.linspace(0, 1, 5), np.linspace(0, 1, 9))
    z = .26 * s * np.sin(5 * w - 6 * T + benih) * (.2 + w)
    q = np.stack((.05 + 1.3 * s * u, h * s - 4.0 * s * w, z), 2) @ A.T + c
    n = normals(q, False)
    for e in (1, -1):
        p = q if e > 0 else q[:, ::-1]
        m.add(p, CAT, MERAH if klan == 0 else NAVY, e * (n if e > 0 else n[:, ::-1]))
    o = c + V(0, h * s - 1.25 * s, 0) + A @ V(.70 * s, 0, .26 * s * sin(5 * .31 - 6 * T + benih) * .5)
    if klan == 0:
        bola(m, o, V(.40, .40, .10) * s, CAT, A, 0, EMAS, 15, 9)
    else:
        for a in np.linspace(.7, 2 * pi - .7, 12):
            m.ball(o + A @ V(.34 * cos(a) * s, .34 * sin(a) * s, 0), .10 * s, CAT, KERTAS, n=7, m=5)


@lru_cache(None)
def menara_cetak(tingkat, warna):
    def f(m):
        y = 0.0
        for j in range(tingkat):
            w = 11.0 - 2.0 * j
            h = 4.2 - .35 * j
            kotak(m, V(0, y + h / 2, 0), (w, h, w), CAT, KERTAS if warna == 0 else UBAN, garis=.07)
            for z in (-1, 1):
                for x in (-.28, 0, .28):
                    m.box(V(x * w, y + .55 * h, z * (w / 2 + .05)), (.95, .42 * h, .12), PIJAR if warna == 0 else ES, 0)
                    m.box(V(z * (w / 2 + .05), y + .55 * h, x * w), (.12, .42 * h, .95), PIJAR if warna == 0 else ES, 0)
                m.box(V(0, y + .12, z * (w / 2 + .06)), (w, .28, .16), CAT, BATA if warna == 0 else BESI)
            atap(m, V(0, y + h, 0), w + 4.6, w + 4.6, 2.1 if j < tingkat - 1 else 3.6, eye3, 1, punggung=.52 if j < tingkat - 1 else .10)
            y += h + 1.0
    return Cetakan(f)


def bubungan(m, c, w, d, h=2.6, yaw=0.0, warna=0):
    """Rumah beratap yang bisa diinjak; c = titik di bubungan atap."""
    R = rot(yaw)
    b = c - V(0, h, 0)
    kotak(m, b - V(0, 3.2, 0), (w - 3.0, 6.4, d - 3.0), CAT, KREM if warna == 0 else UBAN, R, .06)
    for z in (-1, 1):
        for x in np.linspace(-.38, .38, 4):
            m.box(b - V(0, 2.6, 0) + R @ V(x * w, 0, z * (d / 2 - 1.44)), (1.2, 1.7, .12), PIJAR if warna == 0 else ES, 0, R)
    atap(m, b, w, d, h, R, 1, punggung=.78)


__all__ = [n for n in dir() if not n.startswith("__")]
