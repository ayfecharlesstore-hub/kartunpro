"""Armada terbang Jenderal Brask: kapal layar berbaling-baling, meriam, dan prajurit berjas merah bertopi bulu tinggi. Semuanya bisa dibelah dengan potong.iris."""
from functools import lru_cache
from math import cos, pi, sin

import numpy as np
from benda import kotak
from engine.core import V, align, eye3, lerp, normals, roll, rot, tilt, unit
from malam import *  # noqa: F401,F403
from malam import (BAJA_L, BAJA_T, BULU_T, EMAS_, GELADAK, ISI_K, JAS, JAS_T, KAYU_L, KAYU_T, KULIT_P, KUNING_B, LAYAR_, LAYAR_W, PAPAN, PEJAL, TALI_)
from potong import Bentuk, iris, putaran, tabur
from tokoh import CAT, HITAM, KERTAS, bola, putar

Z0, Z1 = -16.0, 18.0                                                           # buritan dan haluan
YB = 3.1                                                                       # tinggi geladak buritan
ZB = -8.6                                                                      # tepi depan geladak buritan
TIANG = ((6.5, 15.5), (-3.2, 17.5))                                            # letak dan tinggi tiang
MERIAM_Z = (-6.4, -2.6, 1.2, 5.0, 8.8)
YM = -1.55
ROTOR = ((-8.9, 1.9, 8.0), (8.9, 1.9, 8.0), (-9.3, 1.9, -7.5), (9.3, 1.9, -7.5))


def lebar(z):
    z = np.asarray(z, float)
    return 5.0 * (1 - .96 * np.clip((z - 3) / 15, 0, 1) ** 2.3) * (1 - .22 * np.clip((-z - 5) / 11, 0, 1) ** 2)


def dalam(z):
    z = np.asarray(z, float)
    return 6.4 * (1 - .80 * np.clip((z - 5) / 13, 0, 1) ** 2.2) * (1 - .30 * np.clip((-z - 7) / 9, 0, 1) ** 2)


def atas(z):
    z = np.asarray(z, float)
    return 1.15 + 1.5 * np.clip((z - 8) / 10, 0, 1) ** 2 + (YB + .15) * (1 / (1 + np.exp((z - ZB) * 6)))


def _penampang(z, s, y1, sm=1.0):
    """Titik lambung: s -1..1 dari kiri atas lewat lunas ke kanan atas."""
    u = np.abs(s)
    y = lerp(-dalam(z), y1, u ** 1.25)
    f = np.clip((y + dalam(z)) / (dalam(z) + 1.0), 0, 1)
    x = np.sign(s) * lebar(z) * f ** .42 * (1 + .035 * np.sin(f * pi)) * sm
    return x, y


def _lambung(m, rinci=1):
    z = np.linspace(Z0, Z1, 31 if rinci else 13)
    s = np.linspace(-1, 1, 25 if rinci else 11)
    Zz, Ss = np.meshgrid(z, s, indexing="ij")
    X, Y = _penampang(Zz, Ss, atas(Zz))
    q = np.stack((X, Y, Zz + 1.6 * np.clip((Zz - 8) / 10, 0, 1) ** 2 * np.clip((Y + 2) / 4, -.6, 1)), 2)
    n = normals(q, False)
    if n[len(z) // 2, -3, 0] < 0:
        q, n = q[:, ::-1], -n[:, ::-1]
    m.add(q, PAPAN, KAYU_L, n, q)
    m.add(q + .07 * n, 3, n=n)
    u = [q[:, 0], q[:, -1]]
    for w in u:                                                                # pagar atas emas
        for a, b in zip(w, w[1:]):
            m.rod(a, b, .17, EMAS_, 0, 7)
            if rinci:
                m.rod(a, b, .24, 3, 0, 7)
    j = np.linspace(0, 1, 5)                                                   # sisi dalam pagar
    for k in (0, -1):
        w = q[:, k]
        d = -np.sign(w[len(z) // 2, 0]) * .14
        bw = np.where(z < ZB, YB, 0) - .1
        p = np.stack([np.stack((-np.sign(d) * np.maximum(.02, lebar(z) * np.clip((lerp(bw, w[:, 1], t) + dalam(z)) / (dalam(z) + 1.0), 0, 1) ** .42 - .16), lerp(bw, w[:, 1], t), w[:, 2]), 1) for t in j], 1)
        nn = normals(p, False)
        if nn[len(z) // 2, 2, 0] * d < 0:
            p, nn = p[:, ::-1], -nn[:, ::-1]
        m.add(p, PAPAN, KAYU_T, nn, p)
    zz = np.linspace(Z0 + .1, Z1 - 3.4, 23 if rinci else 11)                     # isi kapal: pejal, geladaknya di y = 0
    s = np.linspace(-1, 1, 15)
    A, B = np.meshgrid(zz, s, indexing="ij")
    X, Y = _penampang(A, B, 0 * A, .955)
    Y = Y * .965
    p = np.stack((X, Y, A), 2)
    dk = np.stack([np.stack((lerp(p[:, -1, 0], p[:, 0, 0], t), 0 * zz, zz), 1) for t in np.linspace(0, 1, 9)], 1)
    for g, k in ((p, (PAPAN, GELADAK)),):
        w = np.concatenate((p, dk[:, 1:]), 1)
        nn = normals(w, True)
        if nn[5, 7, 1] > 0:
            w, nn = w[:, ::-1], -nn[:, ::-1]
        m.add(w, PAPAN, GELADAK, nn, w[..., [1, 0, 2]] * V(.55, .55, 1))
    nn = np.broadcast_to(V(0, 1, 0), dk.shape)                                 # papan geladak: garisnya memanjang
    m.add(dk[:, ::-1] + V(0, .02, 0) if normals(dk, False)[5, 4, 1] < 0 else dk + V(0, .02, 0), PAPAN, GELADAK, nn, (dk[:, ::-1] if normals(dk, False)[5, 4, 1] < 0 else dk)[..., [1, 0, 2]])
    w = q[0]                                                                   # dinding buritan
    c = np.stack([lerp(V(0, .5, Z0), w, t) for t in np.linspace(0, 1, 5)], 0)
    nn = np.broadcast_to(V(0, 0, -1), c.shape)
    c = c if normals(c, False)[2, 5, 2] < 0 else c[:, ::-1]
    m.add(c, PAPAN, KAYU_L, nn, c)


def _buritan(m, rinci=1):
    """Rumah buritan dengan jendela menyala dan geladak kemudi di atasnya."""
    w = float(lebar(-12)) * .97
    z = (Z0 + ZB) / 2
    kotak(m, V(0, YB / 2, z), (2 * w * .97, YB, ZB - Z0 - .1), PAPAN, KAYU_T, eye3, 0)
    kotak(m, V(0, YB + .06, z + .15), (2 * w, .22, ZB - Z0 + .5), PAPAN, GELADAK, eye3, .05)
    for x in (-3.0, 0, 3.0):
        for zz, k in ((ZB + .05, 1), (Z0 - .05, -1)):
            if x == 0 and k > 0:
                kotak(m, V(0, 1.2, zz), (1.7, 2.4, .14), CAT, JAS_T, eye3, .05)
                continue
            kotak(m, V(x, 1.55, zz), (1.45, 1.35, .12), EMAS_, 0, eye3, .05)
            m.box(V(x, 1.55, zz + .08 * k), (1.15, 1.05, .10), 173, 0)
            m.box(V(x, 1.55, zz + .14 * k), (.10, 1.05, .06), CAT, KAYU_T)
            m.box(V(x, 1.55, zz + .14 * k), (1.15, .10, .06), CAT, KAYU_T)
            if k < 0:
                kotak(m, V(x, -.9, zz), (1.25, 1.0, .12), EMAS_, 0, eye3, .05)
                m.box(V(x, -.9, zz - .08), (.95, .72, .10), 173, 0)
    for x in np.linspace(-w * .9, w * .9, 9 if rinci else 4):                  # birai depan geladak buritan
        m.rod(V(x, YB, ZB + .25), V(x, YB + .95, ZB + .25), .07, CAT, KERTAS, 7)
    kotak(m, V(0, YB + 1.02, ZB + .25), (2 * w * .94, .16, .22), EMAS_, 0, eye3, .035)
    for d in (-1, 1):                                                          # lentera buritan
        p = V(d * (w - .2), YB + 1.3, Z0 + .3)
        m.rod(p, p + V(0, 1.1, 0), .08, CAT, BAJA_T, 7)
        bola(m, p + V(0, 1.45, 0), V(.34, .44, .34), 173, eye3, .05, 0, 11, 8)
        putar(m, p + V(0, 1.85, 0), [.40, .05], [0, .28], EMAS_, 0, garis=.03, n=11)


def _layar(m, y, L, H, z, gembung=1.0, lambang=True):
    t, s = np.linspace(-1, 1, 11)[:, None], np.linspace(-1, 1, 13)[None]
    w = L * (1 - .07 * t)
    q = np.stack((w * s, y + H * t + .0 * s, z + gembung * (1 - t * t * .8) * (1 - .6 * s * s) + .25), 2)
    uv = np.stack((np.broadcast_to(s, (11, 13)), np.broadcast_to(t, (11, 13)) * H / L * 1.15, 0 * s * t), 2)
    n = normals(q, False)
    k = 1 if n[5, 6, 2] > 0 else -1
    q, uv, n = q[:, ::k], uv[:, ::k], k * n[:, ::k]
    m.add(q, LAYAR_, 0, n, uv, False)
    m.add(q[:, ::-1] - V(0, 0, .09), LAYAR_, 0, -n[:, ::-1], uv[:, ::-1], False)
    for a in (q[0], q[-1], q[:, 0], q[:, -1]):
        for x, b in zip(a, a[1:]):
            m.rod(x, b, .055, 3, 0, 5)


def _tiang(m, z, h, rinci=1):
    putar(m, V(0, 0, z), [.46, .44, .40, .30, .20, .01], [-.2, 1, h * .4, h * .75, h, h + .02], PAPAN, KAYU_L, garis=.05, n=13)
    for y, L in ((h * .30, 4.9), (h * .62, 4.5), (h * .66, 3.7), (h * .92, 3.2)):
        m.rod(V(-L, y, z + .42), V(L, y, z + .42), .15, PAPAN, KAYU_T, 8)
        m.rod(V(-L, y, z + .42), V(L, y, z + .42), .20, 3, 0, 8)
    _layar(m, h * .46, 4.5, h * .155, z + .25, 1.5)
    _layar(m, h * .79, 3.3, h * .125, z + .25, 1.1)
    putar(m, V(0, h * .625, z), [.40, .95, 1.05, .98, .98], [-.25, -.2, .55, .6, .3], PAPAN, KAYU_T, garis=.045, n=15)        # keranjang pengintai
    a = np.linspace(0, 1, 7)
    for k in (1, -1):                                                          # bendera
        q = np.array([[V(0, h + .05 + .75 * v, z - .15 - 2.1 * u) + V(.18 * sin(5 * u), 0, 0) for u in a] for v in (0, 1)])
        q = q if k > 0 else q[:, ::-1] + V(.04, 0, 0)
        m.add(q, CAT, JAS, normals(q, False), q, False)
    m.rod(V(0, h, z), V(0, h + .95, z), .07, EMAS_, 0, 6)


def _meriam(m, rinci=1):
    for d in (-1, 1):
        for z in MERIAM_Z:
            x0 = float(_penampang(z, .78, atas(z))[0]) * d
            kotak(m, V(x0 * 1.0, YM, z), (.5, 1.5, 1.5), CAT, KAYU_T, eye3, .05 if rinci else 0)
            m.box(V(x0 + .02 * d, YM, z), (.56, 1.12, 1.12), CAT, HITAM * 0 + 21)
            kotak(m, V(x0 + .55 * d, YM + 1.0, z), (1.25, .14, 1.4), CAT, JAS, roll(.35 * d), .04 if rinci else 0)
            laras(m, V(x0 - .3 * d, YM, z), V(d, .02, 0), 1.0)


def laras(m, c, D, s=1.0):
    """Laras meriam; c pangkal, D arah."""
    R = align(unit(np.asarray(D, float)))
    putar(m, c, s * np.array([.05, .40, .44, .36, .31, .29, .40, .42, .26, .24]), s * np.array([-.1, -.05, .3, .9, 1.6, 2.0, 2.05, 2.3, 2.34, 1.9]), CAT, BAJA_T, R, 1, .045, 13)
    for y in (.5, 1.2):
        putar(m, c, s * np.array([.40, .43, .43, .40]), s * np.array([y - .07, y - .06, y + .06, y + .07]), EMAS_, 0, R, 1, 0, 13)


def _penyangga(m, rinci=1):
    for x, y, z in ROTOR:
        d = 1 if x > 0 else -1
        a = V(float(lebar(z)) * d * .96, .6, z)
        for dz in (-.7, .7):
            m.rod(a + V(0, 0, dz), V(x, y - .5, z), .16, CAT, KAYU_T, 8)
            m.rod(a + V(0, 0, dz), V(x, y - .5, z), .21, 3, 0, 8)
        putar(m, V(x, y, z), [.12, .46, .52, .34, .20, .16, .05], [-1.5, -1.0, -.4, .0, .05, .45, .5], CAT, JAS, garis=.045, n=13)
        putar(m, V(x, y, z), [.50, .56, .56, .50], [-.75, -.74, -.50, -.49], EMAS_, 0, garis=0, n=13)


@lru_cache(None)
def baling():
    """Baling-baling dua daun; titik nol di poros."""
    def g(m):
        for j in range(3):
            R = rot(2 * pi * j / 3)
            kotak(m, R @ V(1.35, 0, 0), (2.3, .07, .48), CAT, KERTAS, R @ tilt(.28), .035)
            m.box(R @ V(2.35, 0, 0), (.36, .09, .50), CAT, JAS, R @ tilt(.28))
        bola(m, V(0, .05, 0), V(.28, .2, .28), EMAS_, eye3, .035, 0, 11, 8)
    return Bentuk(g)


def _tutup(k, v):
    k, v = int(round(k)), int(round(v))
    if k == PAPAN:
        return None if v == KAYU_L and False else (ISI_K, 0) if v == GELADAK else (PEJAL, GELADAK) if v in (KAYU_T,) else (PEJAL, GELADAK)
    if k == CAT and v in (BAJA_T,):
        return PEJAL, BAJA_L
    if k == EMAS_:
        return PEJAL, KUNING_B
    return None


BAG = dict(lambung=_lambung, buritan=_buritan, meriam=_meriam, penyangga=_penyangga)


@lru_cache(None)
def bagian(nama, rinci=1):
    if nama.startswith("tiang"):
        z, h = TIANG[int(nama[5])]
        return Bentuk(lambda m: _tiang(m, z, h, rinci))
    return Bentuk(lambda m: BAG[nama](m, rinci))


@lru_cache(None)
def kapal(rinci=1, tiang=True):
    b = [x for n in ("lambung", "buritan", "meriam", "penyangga") for x in bagian(n, rinci).b]
    if tiang:
        b += bagian("tiang0", rinci).b + bagian("tiang1", rinci).b
    return Bentuk(b)


_tutup_lambung = lambda k, v: None if (round(k) == PAPAN and round(v) == KAYU_L) else _tutup(k, v)


@lru_cache(None)
def kapal_belah(p, N, rinci=1, tiang=True):
    """Dua belahan kapal. Lambung luar hanya kulit; yang tertutup penampang adalah isinya, tiang, dan meriam."""
    a, b = [], []
    for n in ("lambung", "buritan", "meriam", "penyangga") + (("tiang0", "tiang1") if tiang else ()):
        x, y = iris(bagian(n, rinci), p, N, tutup=_tutup_lambung if n == "lambung" else _tutup)
        a += x.b
        b += y.b
    return Bentuk(a), Bentuk(b)


def putar_baling(m, o, R, T, s=1.0, ada=(1, 1, 1, 1), laju=17.0):
    """Keempat baling-baling sebuah kapal di letak o berputar R."""
    for j, c in enumerate(ROTOR):
        if ada[j]:
            a = laju * T * (1 if j in (0, 3) else -1) + j
            tabur(m, baling(), o + s * (R @ (V(*c) + V(0, .48, 0))), R @ rot(a), s)


# ------------------------------------------------------------ prajurit
@lru_cache(None)
def serdadu(pose="tegak", fase=0, rinci=1):
    """Prajurit tanpa topi; tinggi kepala kira-kira sama dengan Zems. tegak, kaku, kaget, lari (fase 0..7), senang."""
    def g(m):
        n = 15 if rinci else 8
        gr = .032 if rinci else .05
        lari = pose == "lari"
        putar(m, V(0, 0, 0), [.02, .44, .50, .42, .40, .42, .30, .02], [1.05, 1.05, 1.25, 1.55, 1.75, 2.05, 2.20, 2.24], CAT, JAS, garis=gr, n=n, depth=.85)
        putar(m, V(0, 0, 0), [.43, .455, .455, .43], [1.50, 1.51, 1.66, 1.67], CAT, KERTAS, garis=0, n=n, depth=.87)
        for d in (-1, 1):
            m.rod(V(-.30 * d, 1.62, .33), V(.30 * d, 2.16, .22), .050, CAT, KERTAS, 6)
            w = 2 * pi * fase / 8 + (pi if d > 0 else 0)
            fx, fy, fz = .19 * d, .11 + (.34 * max(0, cos(w)) if lari else 0), (.50 * sin(w) if lari else 0)
            if pose in ("kaku",):
                fx = .10 * d
            lt = V(.19 * d, .58 + .5 * (fy - .11), fz * .5 + .12 * lari)
            for x, y, r in ((V(.17 * d, 1.15, 0), lt, .15), (lt, V(fx, fy, fz), .135)):
                m.rod(x, y, r, CAT, KERTAS, 8)
                m.rod(x, y, r + gr, 3, 0, 8)
            m.ball(lt, .145, CAT, KERTAS, n=8, m=6)
            bola(m, V(fx, fy + .03, fz + .08), V(.14, .15, .23), CAT, tilt(.5 * sin(w + 1.2)) if lari else eye3, gr, BULU_T, 11, 7)
            a = V(.40 * d, 2.02, 0)
            if pose in ("kaget", "senang"):
                b_, c = V(.78 * d, 2.30, .10), V(.86 * d, 2.98, .22)
            elif pose == "tunjuk":                                             # menunjuk teman di sebelah kirinya sendiri
                b_, c = (V(.72, 2.06, .12), V(1.12, 2.10, .22)) if d > 0 else (V(-.58, 1.66, .02), V(-.54, 1.22, .16))
            elif lari:
                b_, c = V(.66 * d, 1.66, -.28 * sin(w)), V(.52 * d, 1.62 + .2 * abs(sin(w)), .40 - .25 * sin(w))
            elif pose == "kaku":
                b_, c = V(.50 * d, 1.62, .02), V(.47 * d, 1.14, .06)
            else:
                b_, c = V(.58 * d, 1.66, .02), V(.54 * d, 1.22, .16)
            for x, y in ((a, b_), (b_, c)):
                m.rod(x, y, .125, CAT, JAS, 8)
                m.rod(x, y, .125 + gr, 3, 0, 8)
                m.ball(y, .125, CAT, JAS, n=8, m=6)
            bola(m, a + V(.03 * d, .09, 0), V(.19, .08, .18), EMAS_, eye3, gr * .8, 0, 9, 6)
            bola(m, c + .10 * unit(c - b_), .135, CAT, eye3, gr, KERTAS, 9, 7)
        c = V(0, 2.70, .02)
        bola(m, c, .49 * V(1, 1.02, 1), CAT, eye3, gr * 1.1, KULIT_P, 19 if rinci else 10, 13 if rinci else 7)
        q = lambda x, y, z: c + V(x, y, z)
        takut = pose in ("kaku", "kaget", "tunjuk") or lari
        for d in (-1, 1):
            bola(m, q(.150 * d, .02, .425), V(.110, .125, .06) * (1.1 if takut else .95), CAT, eye3, .018, 15, 11, 8)
            lx = .05 if pose in ("kaku", "tunjuk") else 0
            m.ball(q(.140 * d + lx, .015, .485), .040 if takut else .050, HITAM, 0, n=8, m=6)
            m.rod(q(.07 * d, .20 if takut else .165, .45), q(.24 * d, .155 if takut else .18, .41), .028, CAT, KAYU_T, 6)
            bola(m, q(.49 * d, -.02, 0), V(.07, .11, .09), CAT, eye3, .02, KULIT_P, 8, 6)
        if pose == "kaku":                                                     # mulut terkatup miring dan setetes keringat
            m.rod(q(-.12, -.22, .46), q(.12, -.20, .46), .026, CAT, 21, 6)
            bola(m, q(.40, .12, .34), V(.045, .075, .045), 133, eye3, .016, 0, 8, 6)
        elif takut:
            bola(m, q(0, -.25, .415), V(.115, .135, .05), CAT, eye3, .018, 18, 11, 7)
        elif pose == "senang":
            bola(m, q(0, -.22, .43), V(.16, .10, .05), CAT, eye3, .018, 18, 11, 7)
        else:
            m.rod(q(-.10, -.22, .465), q(.10, -.22, .465), .024, CAT, 21, 6)
        if rinci:
            m.rod(q(-.40, -.34, .20), q(0, -.47, .24), .022, CAT, KUNING_B, 6)     # tali dagu
            m.rod(q(.40, -.34, .20), q(0, -.47, .24), .022, CAT, KUNING_B, 6)
    return Bentuk(g)


Y_TOPI = 2.98                                                                  # dasar topi pada prajurit setinggi 1


@lru_cache(None)
def topi_bulu(rinci=1):
    """Topi bulu tinggi; titik nol di dasarnya."""
    def g(m):
        n = 17 if rinci else 9
        a = np.linspace(0, 2 * pi, n)[None]
        t = np.linspace(0, 1, 9)[:, None]
        r = np.interp(t, [0, .12, .5, .82, .95, 1], [.46, .53, .52, .44, .27, .01]) * (1 + .035 * np.sin(7 * a + 9 * t) * (t < .97))
        q = np.stack((r * np.sin(a), 1.25 * t + 0 * a, .95 * r * np.cos(a)), 2)
        k = normals(q)
        m.add(q, CAT, BULU_T, k)
        m.add(q + (.036 if rinci else .05) * k, 3, n=k)
        bola(m, V(0, .42, .50), V(.13, .15, .05), EMAS_, eye3, .02, 0, 11, 8)
        bola(m, V(.49, .62, 0), V(.10, .30, .12), CAT, eye3, .026, JAS, 9, 7)
    return Bentuk(g)


Y_IRIS_TOPI = .66


@lru_cache(None)
def topi_iris():
    """(atas, bawah) topi bulu yang terpotong."""
    return iris(topi_bulu(), V(0, Y_IRIS_TOPI, 0), V(.12, 1, .05), (PEJAL, KULIT_P))


def pasukan(m, p, yaw=0.0, pose="tegak", s=1.0, topi=1.0, rinci=1, R=None, T=0.0, fase=None, goyang=0.0):
    """Banyak prajurit. topi 1 utuh, 0 terpotong, None tanpa topi. R (3,3) = kemiringan kapal."""
    p = np.atleast_2d(np.asarray(p, float))
    if not len(p):
        return
    yaw = np.broadcast_to(np.asarray(yaw, float), len(p))
    A = eye3 if R is None else R
    j = np.arange(len(p))
    Q = np.array([A @ rot(y) @ roll(goyang * sin(31 * T + 2.1 * i)) for i, y in zip(j, yaw)])
    if pose == "lari":
        f = (np.asarray(fase if fase is not None else 1.9 * T * 8 + 3 * j)).astype(int) % 8
        for w in range(8):
            i = f == w
            if i.any():
                tabur(m, serdadu("lari", w, rinci), p[i], Q[i], s)
    else:
        tabur(m, serdadu(pose, 0, rinci), p, Q, s)
    if topi is not None:
        c = topi_bulu(rinci) if topi > .5 else topi_iris()[1]
        tabur(m, c, p + s * Y_TOPI * Q[:, :, 1], Q, s)


__all__ = [n for n in dir() if not n.startswith("__")]
