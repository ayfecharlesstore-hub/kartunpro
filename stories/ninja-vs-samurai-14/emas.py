"""Emas kaum dwarf: koin, gunung emas, raksasa dari koin, dan kuda kayu kecil."""
from functools import lru_cache
from math import cos, pi, sin

import numpy as np
from benda import Cetakan
from ninja import CAT, COKELAT, EMAS, HITAM, KHEKI, KREM, KUNING, PIJAR, V, bola, eye3, lerp, putar, roll, rot, tanduk, tilt, unit
from pejuang import _arah, _kapsul

_up = np.array([0.0, 1, 0])


@lru_cache(None)
def _koin_cetak(w, halus=True):
    n = 12 if halus else 8

    def g(m):
        putar(m, V(0, 0, 0), [.01, .80, 1.0, 1.0, .80, .01], [-.09, -.09, -.12, .12, .09, .09], CAT, (EMAS, KUNING)[w], eye3, 1, .07 if halus else .09, n)
        if halus:
            putar(m, V(0, 0, 0), [.01, .36, .40, .01], [.10, .10, .13, .13], CAT, (KUNING, EMAS)[w], eye3, 1, 0, 6)
    return Cetakan(g)


def taruh_bebas_(m, cet, p, R, s):
    """Banyak salinan satu bentuk: letak p (N,3), putaran R (N,3,3), besar s (N)."""
    N, K = len(p), len(cet.v)
    if N == 0:
        return
    a = np.repeat(cet.v[None], N, 0)
    a[:, :, :3] = np.einsum("nij,kj->nki", R, cet.v[:, :3]) * s[:, None, None] + p[:, None]
    a[:, :, 3:6] = np.einsum("nij,kj->nki", R, cet.v[:, 3:6])
    m.v.append(a.reshape(-1, 11).astype("f4"))
    m.i.append((np.arange(N, dtype="i4")[:, None] * K + cet.i + m.count).ravel())
    m.count += N * K


def basis(N, putar_=None):
    """Kerangka (n,3,3) yang sumbu y-nya mengikuti N."""
    N = N / np.maximum(1e-9, np.linalg.norm(N, axis=1))[:, None]
    b = np.where(np.abs(N[:, 1:2]) > .9, np.array([[1.0, 0, 0]]), np.array([[0, 1.0, 0]]))
    X = np.cross(b, N)
    X /= np.maximum(1e-9, np.linalg.norm(X, axis=1))[:, None]
    Z = np.cross(X, N)
    if putar_ is not None:
        c, s = np.cos(putar_)[:, None], np.sin(putar_)[:, None]
        X, Z = c * X + s * Z, c * Z - s * X
    return np.stack((X, N, Z), 2)


def koin(m, p, N, s, putar_=None, sela=1.6):
    """Koin emas di p, muka menghadap N."""
    p, N = np.atleast_2d(np.asarray(p, float)), np.atleast_2d(np.asarray(N, float))
    s = np.broadcast_to(np.asarray(s, float), len(p))
    d = np.linalg.norm(p - m.eye, axis=1)
    ok = (d > sela) & (s > .004)
    R = basis(N, putar_)
    w = np.arange(len(p)) % 3 == 0
    for j in (0, 1):
        for h in (True, False):
            k = ok & (w == bool(j)) & ((d < 14) == h)
            taruh_bebas_(m, _koin_cetak(j, h), p[k], R[k], s[k])


def koin_terbang(m, T, asal, laju, t0, g=9.0, s=.16, lantai=None, benih=0, sela=2.2):
    """Koin berhamburan: asal (N,3), laju (N,3), t0 (N) detik lepas."""
    asal, laju = np.asarray(asal, float), np.asarray(laju, float)
    q = np.random.default_rng(benih).random((4, len(asal)))
    t = T - np.broadcast_to(np.asarray(t0, float), len(asal))
    k = t > 0
    if not k.any():
        return
    t = t[k][:, None]
    p = asal[k] + laju[k] * t - np.array([[0, .5 * g, 0]]) * t * t
    w = 5 + 9 * q[0][k]
    a, b = w * t[:, 0] + 6 * q[1][k], 6 * q[2][k]
    if lantai is not None:
        diam = p[:, 1] < lantai
        p[:, 1] = np.maximum(p[:, 1], lantai + .03)
        a = np.where(diam, 0.0, a)
    N = np.stack((np.sin(a) * np.cos(b), np.cos(a), np.sin(a) * np.sin(b)), 1)
    koin(m, p, N, s * (.8 + .5 * q[3][k]), 6 * q[1][k], sela)


# ------------------------------------------------------------ raksasa dari koin
RUAS = ("perut", "dada", "kepala", "lenganL", "hastaL", "tinjuL", "lenganR", "hastaR", "tinjuR", "pahaL", "betisL", "kakiL", "pahaR", "betisR", "kakiR")


def _sendi(a, b, tekuk, L):
    d = b - a
    n = float(np.linalg.norm(d))
    if n > 1.96 * L:
        b = a + d * (1.96 * L / n)
        d, n = b - a, 1.96 * L
    u = d / max(n, 1e-6)
    t = tekuk - u * (tekuk @ u)
    return a + .5 * d + t / max(float(np.linalg.norm(t)), 1e-6) * np.sqrt(max(L * L - n * n / 4, 0)), b


def kerangka(v):
    """Ruas tubuh di koordinat sendiri: nama -> (a, b, jari-jari a, jari-jari b)."""
    hip = np.array(v[0:3], float)
    B = rot(v[5] * .45) @ roll(v[4]) @ tilt(v[3])
    D = B @ rot(v[5] * .55)
    H = rot(v[5] * .15) @ roll(v[4] * .4) @ tilt(np.clip(v[3], -.8, .8) * .45)
    P = lambda x, y, z: hip + B @ V(x, y, z)
    Q = lambda x, y, z: hip + D @ V(x, y, z)
    r = dict(perut=(P(0, -.02, 0), Q(0, .42, 0), .46, .52), dada=(Q(0, .52, .02), Q(0, .98, 0), .60, .60))
    c = Q(0, 1.40, .10) + H @ V(0, .22, .06)
    r["kepala"] = (c + H @ V(0, -.10, .03), c + H @ V(0, .16, 0), .40, .38)
    for d, i, e in ((-1, 12, "L"), (1, 15, "R")):
        a = Q(.70 * d, 1.00, 0)
        q = a + (np.array(v[i:i + 3], float) - Q(.38 * d, .90, 0)) * 1.22
        j, q = _sendi(a, q, V(.6 * d, -.75, -.35), .70)
        u = unit(q - j)
        r["lengan" + e], r["hasta" + e], r["tinju" + e] = (a, j, .27, .20), (j, q - .10 * u, .21, .27), (q + .02 * u, q + .16 * u, .32, .30)
    for d, i, e in ((-1, 6, "L"), (1, 9, "R")):
        a = P(.26 * d, 0, 0)
        k = np.array(v[i:i + 3], float) * V(1.35, 1, 1) + V(0, .16, 0)
        j, k = _sendi(a, k, V(.25 * d, .25, 1), .74)
        r["paha" + e], r["betis" + e], r["kaki" + e] = (a, j, .29, .23), (j, k, .23, .27), (k + V(0, -.02, -.02), k + V(0, -.04, .26), .20, .17)
    return r, c, H


_BANYAK = dict(perut=95, dada=170, kepala=80, lengan=62, hasta=62, tinju=46, paha=72, betis=66, kaki=30)


@lru_cache(None)
def _benih_koin():
    q = np.random.default_rng(88)
    S, U, A, W = [], [], [], []
    for i, n in enumerate(RUAS):
        k = _BANYAK[n.rstrip("LR")]
        S += [i] * k
        U += list((np.arange(k) + .5) / k)
        A += list(2.39996 * np.arange(k) + i)
        W += list(q.random(k))
    return np.array(S), np.array(U), np.array(A), np.array(W), q.random((5, len(S)))


def raksasa_koin(m, T, o, yaw, v, s=4.6, bangun=1.0, ada=None, runtuh=None, asal=None, marah=1.0, buka=0.0, mata=1.0, silau=0.0, lantai=None):
    """Raksasa yang seluruh tubuhnya koin. bangun 0..1 = koin berdatangan dari asal; ada = {ruas: 0..1} sisa panjang ruas (yang hilang meleleh);
    runtuh = detik sejak tubuhnya bercerai-berai."""
    ruas, c, H = kerangka(v)
    R = rot(yaw)
    W = lambda x: o + s * (np.asarray(x, float) @ R.T)
    S, U, A, w_, q = _benih_koin()
    ada = ada or {}
    a = np.array([ruas[n][0] for n in RUAS])
    b = np.array([ruas[n][1] for n in RUAS])
    ra, rb = np.array([ruas[n][2] for n in RUAS]), np.array([ruas[n][3] for n in RUAS])
    sisa = np.array([ada.get(n, 1.0) for n in RUAS])
    L = np.linalg.norm(b - a, axis=1)
    u_ = (b - a) / np.maximum(L, 1e-6)[:, None]
    X = np.cross(u_, np.array([[.13, .21, .97]]))
    X /= np.linalg.norm(X, axis=1)[:, None]
    Z = np.cross(u_, X)
    # sebaran sepanjang kapsul: ujungnya setengah bola
    full = L[S] + .9 * (ra + rb)[S]
    x = U * full - .9 * ra[S]
    t = np.clip(x / np.maximum(L[S], 1e-6), 0, 1)
    r = (1 - t) * ra[S] + t * rb[S]
    luar = np.where(x < 0, -x / np.maximum(ra[S], 1e-6), np.where(x > L[S], (x - L[S]) / np.maximum(rb[S], 1e-6), 0))
    rr = r * np.sqrt(np.maximum(0, 1 - luar ** 2))
    sudut = A + .10 * np.sin(1.3 * T + 7 * w_)                                 # koin terus bergeser pelan
    rad = np.cos(sudut)[:, None] * X[S] + np.sin(sudut)[:, None] * Z[S]
    ax = np.clip(x, -.9 * ra[S], None)
    p = a[S] + u_[S] * ax[:, None] + rad * (rr * (1.0 + .05 * w_))[:, None]
    N = rad * np.sqrt(np.maximum(0, 1 - luar ** 2))[:, None] + u_[S] * (np.sign(x) * luar)[:, None] + .42 * (q[:3].T - .5)
    p, N = W(p), N @ R.T
    besar = s * (.120 + .050 * q[3])
    hid = t <= sisa[S] + 1e-6
    if runtuh is not None:                                                     # bercerai-berai: jatuh dari atas ke bawah
        lepas = .05 + .55 * (1 - np.clip((p[:, 1] - o[1]) / (3.1 * s), 0, 1)) + .18 * q[4]
        tt = np.maximum(0, runtuh - lepas)[:, None]
        arah = (p - (o + V(0, 1.4 * s, 0))) * V(1, .3, 1)
        p = p + arah * .55 * tt + np.stack((3 * (q[0] - .5), 1.5 * q[1], 3 * (q[2] - .5)), 1) * tt - np.array([[0, 8.5, 0]]) * tt * tt
        N = N + np.stack((np.sin(7 * tt[:, 0] * (1 + q[0]) + 6 * q[1]), np.cos(6 * tt[:, 0]) * 0 + .2, np.cos(7 * tt[:, 0] + 6 * q[2])), 1) * np.minimum(1, 3 * tt)
        if lantai is not None:
            p[:, 1] = np.maximum(p[:, 1], lantai)
    if bangun < 1:                                                             # koin beterbangan masuk, kaki dulu kepala terakhir
        g = np.clip((p[:, 1] - o[1]) / (3.1 * s), 0, 1)
        mulai = .62 * g + .14 * q[4]
        w = np.clip((bangun - mulai) / .24, 0, 1)
        w = w * w * (3 - 2 * w)
        p0 = asal(q) if callable(asal) else o + np.stack((14 * (q[0] - .5), .2 + 0 * q[0], 10 * (q[1] - .5) - 8), 1)
        pt = p0 * (1 - w)[:, None] + p * w[:, None]
        pu = 2 * pi * (.9 * w + q[2])
        lb = np.sin(pi * w) * (1.4 + 2.2 * q[3])
        p = pt + np.stack((lb * np.cos(pu), 2.4 * np.sin(pi * w) * (.5 + q[1]), lb * np.sin(pu)), 1)
        N = N * w[:, None] + (1 - w)[:, None] * np.stack((np.sin(9 * bangun + 6 * q[0]), .4 + 0 * w, np.cos(8 * bangun + 6 * q[1])), 1)
        hid &= w > .001
    koin(m, p[hid], N[hid], besar[hid], 6 * q[0][hid], 2.6)
    # inti di balik koin supaya tubuhnya tidak bolong
    inti = 1.0 if runtuh is None else max(0.0, 1 - 2.6 * runtuh)
    for i, n in enumerate(RUAS):
        k = sisa[i]
        y = (.5 * (a[i] + b[i])[1]) / 3.1
        w = min(1.0, max(0.0, (bangun - .62 * y - .30) / .16)) if bangun < 1 else 1.0
        f = .93 * w * inti
        if k < .04 or f < .06:
            continue
        aa, bb = W(a[i]), W(lerp(a[i], b[i], k))
        if np.linalg.norm(bb - aa) > .02 * s:
            _kapsul(m, aa, bb, s * f * ra[i], s * f * lerp(ra[i], rb[i], k), (CAT, EMAS))
    if bangun > .86 and inti > .35 and sisa[2] > .5:
        g = min(1.0, (bangun - .86) / .12) if bangun < 1 else 1.0
        G = R @ H
        k = W(c)
        for d in (-1, 1):                                                      # dua mata menyala dan alis logam
            Q = G @ rot(.34 * d)
            e = k + s * (G @ V(.18 * d, .050, .475))
            bola(m, e, s * V(.135, .100 * mata * g + .01, .06), HITAM, Q @ roll(.34 * marah * d), 0, 0, 15, 9)
            bola(m, e + s * (Q @ V(0, 0, .022)), s * V(.104, .076 * mata * g + .006, .055) * (1 + .15 * silau), PIJAR, Q @ roll(.34 * marah * d), 0, 7 if silau > .5 else 3, 13, 8)
            m.rod(k + s * (G @ V(.34 * d, .215 + .03 * marah, .44)), k + s * (G @ V(.05 * d, .165 - .05 * marah, .54)), .052 * s, CAT, KUNING, 8)
            m.rod(k + s * (G @ V(.34 * d, .215 + .03 * marah, .44)), k + s * (G @ V(.05 * d, .165 - .05 * marah, .54)), .066 * s, 3, 0, 8)
        h = .035 + .13 * buka * g
        bola(m, k + s * (G @ V(0, -.17 - .05 * buka, .475)), s * V(.215, .82 * h, .07), HITAM, G, 0, 0, 17, 9)
        if buka > .15:
            bola(m, k + s * (G @ V(0, -.18 - .05 * buka, .495)), s * V(.135, .40 * h, .060), PIJAR, G, 0, 0, 15, 8)
        for i in range(7):                                                     # mahkota piala emas
            x_ = 2 * pi * i / 7
            tanduk(m, k + s * (G @ V(.33 * sin(x_), .40, .31 * cos(x_) - .02)), G @ unit(V(.25 * sin(x_), 1, .25 * cos(x_))), V(0, 0, 0), (.24 + .10 * (i == 0)) * s * g, .085 * s, KUNING, 4, 6, .012 * s)
    return ruas, W


def kuda_kayu(m, o, R, s=1.0, usang=1.0):
    """Mainan kuda kayu kecil buatan tangan, beroda."""
    P = lambda x, y, z: o + s * (R @ V(x, y, z))
    bola(m, P(0, .34, 0), s * V(.135, .135, .25), CAT, R, .018 * s, COKELAT, 17, 11)
    _kapsul_ = lambda a, b, r0, r1, v: (m.rod(a, b, r0, CAT, v, 9), m.rod(a, b, r0 + .016 * s, 3, 0, 9))
    _kapsul_(P(0, .38, .18), P(0, .66, .30), .085 * s, .07 * s, COKELAT)
    bola(m, P(0, .68, .37), s * V(.085, .085, .16), CAT, R @ tilt(.45), .016 * s, COKELAT, 13, 9)
    for d in (-1, 1):
        tanduk(m, P(.045 * d, .75, .30), R @ V(.1 * d, 1, -.1), V(0, 0, 0), .10 * s, .03 * s, COKELAT, 3, 6, .008 * s)
        bola(m, P(.082 * d, .70, .38), s * V(.012, .020, .020), HITAM, R, 0, 0, 7, 5)
        for z in (-.15, .15):
            _kapsul_(P(.075 * d, .28, z), P(.085 * d, .08, z), .042 * s, .042 * s, COKELAT)
    for i in range(6):                                                         # surai dan ekor dari tali
        a = P(0, .78 - .075 * i, .26 - .035 * i)
        m.rod(a, a + s * (R @ V(.0, -.02, -.10)), .026 * s, CAT, KREM, 6)
    m.rod(P(0, .40, -.24), P(0, .20, -.36), .034 * s, CAT, KREM, 7)
    putar(m, P(0, .455, 0), [.02 * s, .105 * s, .115 * s, .02 * s], [0, 0, .025 * s, .03 * s], CAT, (170 if False else KHEKI), R, 1, .008 * s, 13)
    for y, z in ((.04, 0),):
        _kapsul_(P(0, y + .03, -.24), P(0, y + .03, .26), .050 * s, .05 * s, KHEKI)
    for d in (-1, 1):
        for z in (-.17, .19):
            putar(m, P(.10 * d, .045, z), [.01, .075 * s, .075 * s, .01], [-.022 * s, -.022 * s, .022 * s, .022 * s], CAT, KREM, R @ roll(pi / 2), 1, .010 * s, 13)


__all__ = ["koin", "koin_terbang", "raksasa_koin", "kerangka", "kuda_kayu", "RUAS", "basis", "taruh_bebas_"]
