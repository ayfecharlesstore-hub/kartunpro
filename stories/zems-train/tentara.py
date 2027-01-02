"""Pasukan Kapten Brakk: zirah oranye, topi kubah bersirip toska, visor hitam bermata putih, tongkat berlampu, dan perisai bundar bergambar dilarang masuk.
Semua pose bertopologi sama, jadi pose dan langkah lari dicampur halus per orang."""
from functools import lru_cache
from math import cos, pi, sin

import halus as HL
import numpy as np
from benda import tempel
from engine.core import Mesh, V, align, ease, eye3, lerp, roll, rot, tilt, unit
from kota import NYALA_K
from potong import Bentuk, putaran
from tokoh import CAT, bola, putar

ORANYE, KRIM, TOSKA_, GELAP, MERAH_P, PUTIH_P = 6, 34, 5, 11, 0, 34
NF = 12                                                                        # gambar per putaran lari (dua langkah)
LANGKAH = 1.30                                                                 # panjang satu langkah lari


def _pose(nama, f=0):
    """kaki kanan, kaki kiri, dongak telapak, tangan kanan, tangan kiri, arah tongkat, arah perisai, condong, pinggul naik, takut 0..1, angguk"""
    if nama == "lari":
        w = 2 * pi * f / NF
        kk, dd = [], []
        for d in (-1, 1):
            u = ((w + (pi if d > 0 else 0)) / (2 * pi)) % 1.0                  # 0..,36 menapak, sisanya mengayun
            if u < .36:
                z, y, q = lerp(.62, -.32, u / .36), 0., 0.
            else:
                x = (u - .36) / .64
                z, y, q = lerp(-.32, .62, ease(0, 1, x)) - .25 * sin(pi * x) * (1 - x), .78 * sin(pi * x) ** 1.1 * (1 - .35 * x), .9 * sin(pi * min(1, 1.35 * x))
            kk.append(V(.17 * d, .10 + y, z))
            dd.append(q)
        a = cos(w - .36 * pi)
        return kk[0], kk[1], dd, V(-.56, 1.95 + .18 * a, .30 - .42 * a), V(.50, 1.62 - .10 * a, .52 + .16 * a), V(-.25, .85, .45), V(.15, .05, 1), .24, .06 + .10 * sin(2 * w + .6), 0., -.12
    if nama == "jaga":
        return V(-.26, .10, -.34), V(.24, .10, .34), (0, 0), V(-.72, 2.15, .12), V(.28, 1.78, .74), V(-.30, .90, .25), V(0, .05, 1), .10, -.08, 0., -.05
    if nama == "kaget":
        return V(-.20, .10, .0), V(.20, .10, .0), (0, 0), V(-.78, 2.35, .25), V(.72, 2.1, .35), V(-.45, .90, .05), V(.5, .2, .8), -.16, -.02, 1., .10
    if nama == "terbang":
        return V(-.52, .42, .46), V(.50, .30, -.42), (-.5, .7), V(-1.02, 2.45, .10), V(1.00, 2.25, .15), V(-.5, .8, .3), V(.7, .3, .5), -.22, .0, 1., .18
    if nama == "terkam":                                                       # melompat menerkam, tongkat diangkat tinggi
        return V(-.22, .50, -.62), V(.26, .72, .34), (1.0, -.2), V(-.50, 2.95, .12), V(.55, 1.95, .55), V(.10, .82, -.50), V(.2, .1, 1), .26, .04, 0., -.16
    if nama == "sedih":
        return V(-.20, .10, .0), V(.20, .10, .0), (0, 0), V(-.52, 1.22, .18), V(.52, 1.20, .18), V(-.1, -.95, .25), V(.9, -.1, .3), .16, -.06, 1., -.30
    raise KeyError(nama)


@lru_cache(None)
def cetak(nama, f=0, rinci=1):
    k0, k1, dd, tk, tl, D, N, ln, bb, takut, ang = _pose(nama, f)
    n = 15 if rinci else 8
    gr = .032 if rinci else .055

    def ruas(m, a, b, c, r0, r1, v):
        for x, y, r in ((a, b, r0), (b, c, r1)):
            m.rod(x, y, r, CAT, v, 9 if rinci else 6)
            m.rod(x, y, r + gr, 3, 0, 9 if rinci else 6)
        m.ball(b, r0 * .98, CAT, v, n=9 if rinci else 6, m=7 if rinci else 4)

    def g(m):
        hp = V(0, 1.28 + bb, 0)
        for d, k_, q in ((-1, k0, dd[0]), (1, k1, dd[1])):
            a = hp + V(.17 * d, .02, 0)
            e = k_ + V(0, .18, -.03)
            L = np.linalg.norm(a - e)
            lt = (a + e) / 2 + V(.02 * d, .05, 1) * (.5 * np.sqrt(max(.01, 1.36 ** 2 - min(L, 1.35) ** 2)) * .92)
            ruas(m, a, lt, e, .145, .125, GELAP)
            Q = tilt(q)
            bola(m, k_ + Q @ V(0, .02, .10), V(.145, .125, .25), CAT, Q, gr, KRIM, 11 if rinci else 7, 8 if rinci else 5)
            if rinci:
                bola(m, lt + V(0, 0, .06), V(.13, .15, .11), CAT, eye3, .024, ORANYE, 9, 7)
        s = Mesh()                                                             # badan atas, diputar terhadap pinggul
        s.eye = np.array([0., 0., 1e4])
        o = V(0, -1.28, 0)
        P = lambda x, y, z: V(x, y, z) + o
        putar(s, o, [.02, .40, .44, .40], [1.14, 1.15, 1.34, 1.42], CAT, GELAP, garis=gr, n=n, depth=.86)
        putar(s, o, [.38, .50, .55, .50, .30, .02], [1.38, 1.44, 1.78, 2.08, 2.26, 2.29], CAT, ORANYE, garis=gr, n=n, depth=.86)
        if rinci:
            putar(s, o, [.44, .465, .465, .44], [1.30, 1.32, 1.42, 1.44], CAT, KRIM, garis=.016, n=n, depth=.88)
            bola(s, P(0, 1.82, .43), V(.17, .19, .07), CAT, eye3, .018, TOSKA_, 13, 8)
            s.box(P(0, 1.82, .492), (.20, .06, .04), CAT, KRIM)
        R0 = tilt(ln)
        bawa = lambda q: R0.T @ (np.asarray(q, float) - hp)
        for d, t in ((-1, bawa(tk)), (1, bawa(tl))):
            a = P(.43 * d, 2.05, 0)
            L = np.linalg.norm(a - t)
            turun = unit(V(.55 * d, -.8, -.35))
            e = unit(t - a)
            turun = unit(turun - e * (turun @ e))
            sk = (a + t) / 2 + turun * .5 * np.sqrt(max(.01, 1.16 ** 2 - min(L, 1.15) ** 2)) * .9
            ruas(s, a, sk, t, .12, .108, GELAP)
            bola(s, a + V(.05 * d, .06, 0), V(.235, .20, .235), CAT, roll(-.3 * d), gr, ORANYE, 13 if rinci else 7, 9 if rinci else 5)
            bola(s, (sk + 2.2 * t) / 3.2, .150, CAT, align(t - sk), gr * .8, ORANYE, 9 if rinci else 6, 7 if rinci else 4)
            if d < 0:                                                          # tongkat di kepalan: jari melingkari batangnya
                X = unit(R0.T @ unit(np.asarray(D, float)))
                s.rod(t - .46 * X, t + 1.02 * X, .050, CAT, 21, 8 if rinci else 5)
                s.rod(t - .46 * X, t + 1.02 * X, .050 + gr * .8, 3, 0, 8 if rinci else 5)
                bola(s, t + 1.08 * X, V(.13, .15, .13), NYALA_K, align(X), gr, 0, 11 if rinci else 6, 8 if rinci else 4)
                w = unit(np.cross(X, unit(t - sk)))
                h = np.cross(w, X)
                bola(s, t - .035 * h, V(.120, .155, .125), CAT, np.column_stack((w, X, h)), gr * .8, KRIM, 11 if rinci else 6, 8 if rinci else 4)
                if rinci:
                    for j in range(4):
                        bola(s, t + X * (-.105 + .070 * j) + .082 * h, V(.088, .040, .052), CAT, np.column_stack((w, X, h)), .013, KRIM, 9, 6)
                    bola(s, t + X * .10 + .05 * h + .09 * w, V(.045, .085, .050), CAT, np.column_stack((w, X, h)), .013, KRIM, 8, 6)
            else:                                                              # perisai dilarang masuk
                Nn = unit(R0.T @ unit(np.asarray(N, float)))
                u = unit(np.cross(V(0, 1, 0), Nn))
                Q = np.column_stack((u, Nn, np.cross(u, Nn)))                  # sumbu y = muka perisai
                bola(s, t, V(.125, .13, .125), CAT, eye3, gr * .8, KRIM, 9 if rinci else 6, 7 if rinci else 4)
                c = t + .15 * Nn
                putar(s, c, [.02, .74, .78, .74, .60, .02], [-.05, -.05, .01, .07, .085, .10], CAT, MERAH_P, Q, garis=gr * 1.2, n=25 if rinci else 11)
                B = np.column_stack((u, np.cross(Nn, u), Nn))
                s.box(c + .105 * Nn, (.98, .25, .05), CAT, PUTIH_P, B)
                if rinci:
                    putar(s, c, [.655, .735, .735, .655], [.070, .070, .088, .088], CAT, PUTIH_P, Q, garis=0, n=25)
        H = tilt(-ln + ang)                                                     # kepala
        c = P(0, 2.66, .04)
        q = lambda x, y, z: c + H @ V(x, y, z)
        bola(s, c, V(.47, .47, .47), CAT, H, gr * 1.1, KRIM, 19 if rinci else 10, 13 if rinci else 7)
        a = np.linspace(0, 2 * pi, 23 if rinci else 11)[None]                   # kubah topi
        t = np.linspace(0, 1, 8 if rinci else 5)[:, None]
        r = .535 * np.cos(t * pi / 2) + .004
        y = .10 + .47 * np.sin(t * pi / 2)
        p = np.stack((r * np.sin(a), y + 0 * a, r * np.cos(a)), 2)
        nn = unit(p - V(0, .05, 0))
        s.add(p @ H.T + c, CAT, ORANYE, nn @ H.T, p)
        s.add((p + gr * 1.2 * nn) @ H.T + c, 3, n=nn @ H.T)
        putar(s, c, [.50, .585, .585, .50], [.05, .06, .15, .16], CAT, ORANYE, H, garis=gr * .9, n=23 if rinci else 11)
        bola(s, q(0, .34, -.05), V(.070, .345, .47), CAT, H, gr, TOSKA_, 15 if rinci else 9, 9 if rinci else 6)                       # sirip toska
        bola(s, q(0, -.06, .20), V(.40, .165, .33), CAT, H, .0, 21, 17 if rinci else 9, 9 if rinci else 6)                  # visor
        for d in (-1, 1):
            ex = V(.085 + .012 * takut, .060 + .050 * takut, .030)
            bola(s, q(.155 * d, -.055, .505), ex, 15 if 0 else CAT, H @ roll((-.42 * d) * (1 - takut)), 0, 15, 11 if rinci else 7, 8 if rinci else 5)
            s.ball(q(.150 * d, -.055, .535), .026 + .006 * takut, 2, 0, n=7, m=5)
        bola(s, q(0, -.315, .385), V(.075 + .03 * takut, .018 + .085 * takut, .05), CAT, H, 0, 18, 9 if rinci else 6, 6 if rinci else 4)     # mulut
        tempel(m, s, hp, R0)
    b = Bentuk(g)
    return b.v.astype("f4"), b.i.astype("i4")


@lru_cache(None)
def _lari(rinci):
    return np.stack([cetak("lari", f, rinci)[0] for f in range(NF)]), cetak("lari", 0, rinci)[1]


def taruh(m, A, I, p, R, s):
    """A (N,K,11), p (N,3), R (N,3,3), s (N,)."""
    N, K = A.shape[:2]
    a = np.array(A, "f4")
    a[:, :, :3] = np.einsum("nij,nkj->nki", R, a[:, :, :3] * s[:, None, None]) + p[:, None]
    a[:, :, 3:6] = np.einsum("nij,nkj->nki", R, a[:, :, 3:6])
    m.v.append(a.reshape(-1, 11))
    m.i.append((np.arange(N, dtype="i4")[:, None] * K + I + m.count).ravel())
    m.count += N * K


def _bagi(m, p, dekat):
    d = np.linalg.norm(p - np.asarray(m.eye, float), axis=1)
    return ((1, d < dekat), (0, d >= dekat))


FOKUS = [None, 1.0]                                                            # titik tokoh yang tidak boleh tertutup, dan lebar jalur pandangnya


def _minggir(m, p, s):
    """Prajurit yang melintas tepat di depan lensa atau di garis pandang ke tokoh mengecil sampai hilang."""
    c = p + V(0, 1.6, 0)
    e = np.asarray(m.eye, float)
    x = np.linalg.norm(c - e, axis=1)
    k = np.clip((x - 3.0) / 1.6, 0, 1)
    if FOKUS[0] is not None:
        d = np.asarray(FOKUS[0], float) - e
        L = np.linalg.norm(d)
        u = ((c - e) @ d) / L
        j = np.linalg.norm(c - e - u[:, None] * d / L, axis=1)
        b = FOKUS[1] * (.55 + .95 * np.clip(u / L, 0, 1))
        w = np.clip((j - b) / .8, 0, 1)
        w = np.where((u > 0) & (u < L - 1.1), w, 1)
        k = np.minimum(k, w)
    return s * k * k * (3 - 2 * k)


def pasukan(m, p, yaw=0.0, fase=None, pose="jaga", ke=None, w=0.0, s=1.0, R=None, dekat=17.0):
    """Banyak prajurit. fase (N,) = lari (dua langkah per satuan 1); selain itu pose tetap. ke + w = campuran menuju pose lain. R mengganti putaran."""
    if HL.merekam():
        return
    p = np.atleast_2d(np.asarray(p, float))
    N = len(p)
    if not N:
        return
    if R is None:
        R = np.array([rot(y) for y in np.broadcast_to(np.asarray(yaw, float), N)])
    R = np.broadcast_to(R, (N, 3, 3))
    s = np.broadcast_to(np.asarray(s, float), N)
    w = np.broadcast_to(np.asarray(w, float), N)
    s = _minggir(m, p, s)
    ada = s > .02
    for rinci, i in _bagi(m, p, dekat):
        i = i & ada
        if not i.any():
            continue
        if fase is not None:
            F, I = _lari(rinci)
            x = (np.broadcast_to(np.asarray(fase, float), N)[i] % 1.0) * NF
            a = x.astype(int) % NF
            u = (x - np.floor(x))[:, None, None]
            A = F[a] * (1 - u) + F[(a + 1) % NF] * u
        else:
            F, I = cetak(pose, 0, rinci)
            A = np.broadcast_to(F, (int(i.sum()), *F.shape))
        if ke is not None:
            G = cetak(ke, 0, rinci)[0]
            u = w[i][:, None, None]
            A = A * (1 - u) + G * u
            A[:, :, 9:] = F.reshape(-1, *F.shape[-2:])[0][:, 9:]
        taruh(m, A, I, p[i], R[i], s[i])


def jatuh(p0, v, t, g=20.0):
    """Letak peluru: p0 (N,3), v (N,3), t (N,) >= 0."""
    t = np.broadcast_to(np.asarray(t, float), len(p0))[:, None]
    return p0 + v * t - .5 * g * t * t * V(0, 1, 0)


def guling(w, t, yaw=0.0, pusat=1.5):
    """Putaran bebas di sekitar pusat badan: (R, geseran letak)."""
    t = np.asarray(t, float)
    Y = np.array([rot(y) for y in np.broadcast_to(np.asarray(yaw, float), len(w))])
    R = np.einsum("nij,njk->nik", putaran(np.asarray(w, float) * np.broadcast_to(t, len(w))[:, None]), Y)
    c = V(0, pusat, 0)
    return R, c - np.einsum("nij,j->ni", R, c)


__all__ = ["FOKUS", "pasukan", "jatuh", "guling", "LANGKAH", "cetak"]
