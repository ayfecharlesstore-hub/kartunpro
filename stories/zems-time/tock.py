"""Raja Tock (cerita ini saja): raja waktu berjubah zamrud, mahkota roda gigi, kumis jarum jam, jam besar di dada, tombak berbentuk jarum panjang."""
from functools import lru_cache
from math import cos, pi, sin

import numpy as np
import tokoh as K
from engine.core import Mesh, V, align, eye3, lerp, normals, roll, rot, tilt, unit
from benda import Cetakan, kotak
from jam_kota import EMAS_, JAM_, KUNING_, KUNINGAN, KULIT_TOCK, PERAK_R, ZAMRUD2, ZAMRUD_, ANGGUR2
from tetap import DIAM, KULIT as KULIT_T, SKALA, juntai, lembar
from tokoh import CAT, HITAM, S, bola, muka, polos, putar

ERMIN = 34
K.SPEC["tock"] = polos("Tock", "#ffb98d", "#088577", "#088577", "#e0705a", 1.07)
K.PAKAIAN["tock"] = ((CAT, ZAMRUD_), (.90, CAT, ZAMRUD_), ("celana", .62, CAT, ERMIN), None)
K.LENGAN_KULIT["tock"] = KULIT_TOCK
SKALA["tock"] = 1.30
KULIT_T["tock"] = (CAT, KULIT_TOCK)
DIAM["tock"] = dict(ka=(-.60, 1.55, .25), ki=(.60, 1.50, .22))
KINI = dict(jam=.9, menit=5.4, nyala=.0, mahkota=1.0, tua=0, kembang=0.0, kumis=0.0)   # jam/menit = sudut jarum di dada


def cakram(m, c, R, r, v=0.0, tebal=.05):
    """Jam bulat: bingkai emas dan muka jam; R kolom z = arah hadap."""
    putar(m, c, [r * 1.10, r * 1.18, r * 1.12, r * .96], [-tebal, 0, tebal, tebal], EMAS_, 0, R @ tilt(pi / 2), 1, .018, 25)
    a = np.linspace(0, 2 * pi, 33)[None]
    u = np.linspace(0, 1, 4)[:, None]
    q = np.stack((u * np.sin(a), u * np.cos(a), 0 * u * a), 2)
    p = c + (q * r * .98 + V(0, 0, tebal * 1.02)) @ R.T
    n = np.broadcast_to(R[:, 2], p.shape)
    if normals(p, False)[1, 4] @ R[:, 2] < 0:
        p, q = p[:, ::-1], q[:, ::-1]
    m.add(p, JAM_, v, n, q, False)


def jarum(m, c, R, r, a, L, w, k=HITAM, v=0):
    Q = R @ roll(-a)
    m.box(c + Q @ V(0, .42 * L * r, 0), (w * r, L * r, .03), k, v, Q)


def jam_dada(m, c, R, r, jam, menit, nyala=0.0):
    cakram(m, c, R, r, 1 if nyala > .5 else 0)
    jarum(m, c + .065 * R[:, 2], R, r, jam, .52, .13)
    jarum(m, c + .080 * R[:, 2], R, r, menit, .80, .09)
    bola(m, c + .085 * R[:, 2], .09 * r, EMAS_, R, 0, 0, 9, 6)


def jubah(m, T, o, A, hip, B, kembang=0.0):
    u = np.linspace(-1, 1, 21)[None]
    t = np.linspace(0, 1, 13)[:, None]
    a = pi + u * lerp(.95, 1.10 + .25 * kembang, t)
    r = .40 + (.62 + .55 * kembang) * t ** 1.2 + .05 * np.cos(8 * u + 1.7 * T) * t
    L = hip[1] - o[1]
    y = 1.02 - (1.02 + L - .10) * t + (.10 * np.sin(3 * t) + .55 * t ** 2) * kembang + 0 * u
    q = np.stack((r * np.sin(a), y, r * np.cos(a) - (.26 + .5 * kembang) * t ** 2), 2)
    q = q + (t[..., None] ** 1.5) * (1.8 * K.SERET[0] + V(.05 * sin(1.9 * T) + .09 * kembang * sin(13 * T), .05 * kembang * sin(15 * T), -.10 * kembang))
    p = np.array([hip + lerp(q[i] @ B.T, q[i] @ A.T, w) for i, w in enumerate(np.minimum(1, 1.8 * t[:, 0]))])
    lembar(m, p, (CAT, ANGGUR2), (EMAS_, 0), .022, arah=np.broadcast_to(p - (hip + V(0, .3, 0)), p.shape))
    for x, w in zip(p[-1], p[-1][1:]):                                         # tepi bulu putih
        m.rod(x, w, .075, CAT, ERMIN, 8)
        m.rod(x, w, .098, 3, 0, 8)


def mantel(m, T, o, A, hip, B):
    """Mantel sampai lutut, terbuka di depan, tepi emas."""
    a = np.linspace(.42, 2 * pi - .42, 37)[None]
    t = np.linspace(0, 1, 8)[:, None]
    r = .375 + .21 * t ** 1.2 + .03 * np.cos(7 * a + 1.5 * T) * t
    y = .30 - .84 * t
    q = np.stack((r * np.sin(a), y + 0 * a, .90 * r * np.cos(a)), 2) + (t[..., None] ** 2) * (1.1 * K.SERET[0])
    p = np.array([hip + lerp(q[i] @ B.T, q[i] @ A.T, .6 * u) for i, u in enumerate(t[:, 0])])
    lembar(m, p, (CAT, ZAMRUD_), (CAT, ZAMRUD2), .020, arah=np.broadcast_to(p - hip, p.shape) * V(1, 0, 1))
    for garis_ in (p[-1], p[:, 0], p[:, -1]):
        for x, w in zip(garis_, garis_[1:]):
            m.rod(x, w, .034, EMAS_, 0, 7)


def mahkota(m, c, H, s=1.0):
    R = H
    putar(m, c, s * np.array([.44, .485, .485, .44]), s * np.array([0, .01, .155, .165]), EMAS_, 0, R, 1, .020 * s, 29)
    bola(m, c + s * (R @ V(0, .13, 0)), s * V(.42, .27, .42), CAT, R, .018 * s, ANGGUR2, 19, 11)
    for j in range(10):                                                        # gigi roda
        a = 2 * pi * (j + .5) / 10
        Q = R @ rot(a)
        kotak(m, c + s * (Q @ V(0, .24, .465)), s * V(.155, .20, .075), EMAS_, 0, Q, .017 * s)
    cakram(m, c + s * (R @ V(0, .17, .50)), R @ tilt(-.06), .175 * s, 0, .035 * s)
    for a, L in ((-.95, .52), (1.05, .78)):
        jarum(m, c + s * (R @ V(0, .17, .548)), R @ tilt(-.06), .175 * s, a, L, .14)
    bola(m, c + s * (R @ V(0, .44, 0)), .075 * s, EMAS_, R, .016 * s, 0, 11, 8)


def rambut(m, k, H, T):
    K.cepak(m, k, H, PERAK_R)
    for d in (-1, 1):                                                          # ikal di kedua sisi
        for y, z, r in ((.10, -.06, .135), (-.06, -.10, .145), (-.22, -.13, .135), (.02, -.28, .150), (-.17, -.30, .150)):
            bola(m, k + H @ (V(.47 * d * (1 if z > -.2 else .82), y, z) + .35 * K.SERET[0]), r, CAT, H, .022, PERAK_R, 13, 9)
    for x, y in ((-.16, -.18), (0, -.20), (.16, -.18), (-.1, .0), (.1, .0)):
        bola(m, k + H @ (V(x, y, -.43) + .4 * K.SERET[0]), .17, CAT, H, .022, PERAK_R, 13, 9)


_dandan, _wajah = K.dandan, K.wajah


def dandan(m, T, nama, o, yaw, k, H, B, tangan, duduk, baju_=None):
    _dandan(m, T, nama, o, yaw, k, H, B, tangan, duduk, baju_)
    if nama != "tock":
        return
    A = rot(yaw)
    hip = k - B @ V(0, 1.49, .082)
    bd = lambda x, y, z: hip + B @ V(x, y, z)
    oo = np.asarray(o, float)
    jubah(m, T, oo, A, hip, B, KINI["kembang"])
    mantel(m, T, oo, A, hip, B)
    for d, (foot, toe) in zip((-1, 1), m.soles[-2:]):                          # sepatu bot hitam berujung emas
        f = unit(toe - foot)
        x_ = unit(np.cross(V(0, 1, 0) if abs(f[1]) < .95 else V(0, 0, 1), f))
        Q = np.column_stack((x_, np.cross(f, x_), f))
        c = (foot + toe) / 2
        a = bd(d * .144, .06, 0)
        b = foot + V(0, .041, 0)
        lk = A @ V(.033 * d, 0, .081 + max(0.0, 1.36 - np.linalg.norm(a - b)) * .59)
        K.tabung(m, a, lk, b, .56, 1.0, .150, .122, CAT, 91, .020)
        K.tabung(m, a, lk, b, .54, .60, .168, .168, EMAS_, 0, .016)
        bola(m, c + Q @ V(0, .095, .03), V(.118, .098, .205), CAT, Q, .020, 91, 17, 11)
        bola(m, c + Q @ V(0, .085, .155), V(.096, .076, .09), EMAS_, Q, .014, 0, 13, 9)
    putar(m, hip, K.W * np.array([1.04, 1.18, 1.18, 1.04]), [.20, .22, .33, .35], CAT, ANGGUR2, B, .88, .018, 25)
    t_ = [V(.33, 1.02, .16), V(.16, .80, .37), V(-.05, .58, .41), V(-.24, .36, .37)]
    for x, y in zip(t_, t_[1:]):
        m.rod(bd(*x), bd(*y), .060, EMAS_, 0, 9)
    jam_dada(m, bd(0, .60, .43), B, .205, KINI["jam"], KINI["menit"], KINI["nyala"])
    for j in range(17):                                                        # kerah bulu
        a = 2 * pi * j / 17
        d = (1 - cos(a)) / 2
        r = .150 + .065 * d
        c = bd(.52 * sin(a), 1.00 + .17 * d, .38 * cos(a) - .04)
        bola(m, c, V(r, .92 * r, r), CAT, B @ rot(a), .024, ERMIN, 11, 8)
        if j % 2:
            bola(m, c + B @ rot(a) @ V(0, .03, .92 * r), V(.030, .050, .020), HITAM, B @ rot(a), 0, 0, 7, 5)
    for i, d in enumerate((-1, 1)):                                            # bahu emas dan manset bulu
        t = tangan[i]
        sh = bd(K.W * .92 * d, .872, .034)
        l = K.siku(B, d, t, hip)
        c = sh + .80 * (t - sh) + 4 * .8 * .2 * l
        ax = align(unit(t - sh + 4 * (1 - 1.6) * l))
        for j in range(8):
            a = 2 * pi * j / 8
            bola(m, c + ax @ V(.085 * sin(a), 0, .085 * cos(a)), .060, CAT, ax, .014, ERMIN, 9, 6)
        K.tabung(m, sh, l, t, .58, .66, .112, .112, EMAS_, 0, .014)
    rambut(m, k, H, T)
    if KINI["mahkota"] > .5:
        mahkota(m, k + H @ (V(0, .33, -.01) + .22 * K.SERET[0]), H)


def wajah(m, k, H, nama, T, **a):
    _wajah(m, k, H, nama, T, **a)
    if nama != "tock":
        return
    b = a.get("buka", 0.0)
    for d, L, w in ((-1, .25, .060), (1, .36, .050)):                         # kumis dari dua jarum jam: kiri pendek, kanan panjang
        g = KINI["kumis"] + .10 * b
        t = np.linspace(0, 1, 9)
        q = np.array([muka(d * (.020 + L * u), -.128 - (.030 - .10 * g) * u - .012 * sin(pi * u) + .045 * u ** 3, 1.07, .052 - .012 * u) for u in t])
        r = np.interp(t, [0, .55, .72, 1], [.55 * w, .55 * w, 1.25 * w, .10 * w])
        juntai(m, q @ H.T + k, r, CAT, 21, .012, .7)
        juntai(m, (q + V(0, .002, .026)) @ H.T + k, .36 * r, EMAS_, 0, 0, .7)
    bola(m, k + H @ muka(0, -.126, 1.07, .055), .042, EMAS_, H, .012, 0, 11, 8)
    u = np.linspace(0, 1, 6)                                                   # janggut kecil runcing
    L = 1.0 if KINI["tua"] else .24
    q = np.array([V(0, -.335 - L * x, .385 - .10 * x - .05 * b) + .5 * x * K.SERET[0] for x in u])
    juntai(m, q @ H.T + k, (.12 if not KINI["tua"] else .22) * np.array([.75, 1, .9, .7, .42, .03]), CAT, PERAK_R, .022, .7)


K.dandan, K.wajah = dandan, wajah


@lru_cache(None)
def _tombak():
    m = Mesh()
    kepala = 1.55
    m.rod(V(0, -1.55, 0), V(0, kepala, 0), .066, CAT, 91, 11)
    m.rod(V(0, -1.55, 0), V(0, kepala, 0), .088, 3, 0, 11)
    for y in (-.34, .34, 1.1):
        putar(m, V(0, 0, 0), [.07, .100, .100, .07], [y - .05, y - .04, y + .04, y + .05], EMAS_, 0, garis=.016, n=13)
    bola(m, V(0, -1.62, 0), .12, EMAS_, eye3, .022, 0, 13, 9)
    R = tilt(pi / 2)
    putar(m, V(0, kepala + .12, 0), [.10, .24, .24, .10, .10], [-.05, -.05, .05, .05, -.05], EMAS_, 0, R, 1, .024, 25)
    w = np.array([[0, .32], [.20, .72], [0, 1.72], [-.20, .72], [0, .32]])
    for z in (-1, 1):                                                          # kepala berbentuk jarum jam
        p = np.array([[V(0, kepala + .80, .085 * z)] * 5, [V(x, kepala + y, 0) for x, y in w]])
        n = normals(p, False)
        if n[:, :, 2].mean() * z < 0:
            p, n = p[:, ::-1], -n[:, ::-1]
        m.add(p, EMAS_, 0, n)
        q = np.array([[V(0, kepala + .80, .02 * z)] * 5, [V(x * 1.28, kepala + .95 + 1.10 * (y - .95), 0) for x, y in w]])
        m.add(q if z > 0 else q[:, ::-1], 3, n=np.broadcast_to(V(0, 0, z), q.shape))
    for a, b in ((-.7, .7),):
        m.box(V(0, kepala + .02, 0), (.52, .10, .12), HITAM, 0)
    return m


P_TOMBAK = (1.7, 3.3)


def tombak(m, c, D, nyala=0.0):
    """Tombak jarum jam; c = titik genggaman, D ke arah ujungnya."""
    from pantau import tongkat
    from benda import tempel
    R = align(unit(np.asarray(D, float)))
    tongkat(m, c, R[:, 1], 0, P_TOMBAK, gambar=lambda: tempel(m, _tombak(), c, R))
    if nyala > .05:
        m.rod(c + 1.9 * R[:, 1], c + 3.1 * R[:, 1], .05 + .05 * nyala, KUNING_, nyala, 8)
    return c + 3.25 * R[:, 1]


@lru_cache(None)
def raja_kecil(gaya=0, fase=0, kaget=0):
    """Raja sederhana untuk kerumunan dan kejauhan: 0 biasa, 1 bayi, 2 tua, 3 berzirah; fase 0..7 = langkah lari; kaget = mulut menganga. Tinggi 1 satuan = tinggi tokoh 3,4."""
    def g(m):
        baju = (ZAMRUD_, 7, 30, 12)[gaya]
        kepala = (1.0, 1.35, 1.0, 1.0)[gaya]
        t = (2.55, 1.75, 2.35, 2.55)[gaya]
        putar(m, V(0, 0, 0), [.02, .62, .60, .44, .40, .46, .30, .02], [.35, .35, .5, t * .48, t * .58, t * .74, t * .80, t * .82], EMAS_ if gaya == 3 else CAT, 0 if gaya == 3 else baju, garis=.035, n=17, depth=.85)
        for d in (-1, 1):
            w = 2 * pi * fase / 8 + (pi if d > 0 else 0)
            fx, fy, fz = .2 * d, .11 + (.30 * max(0, cos(w)) if fase else 0), .46 * sin(w) if fase else .0
            lt = V(.19 * d, .46 + .5 * (fy - .11), fz * .5 + .10 * (fase > 0))
            for x, y in ((V(.17 * d, .85, 0), lt), (lt, V(fx, fy, fz))):
                m.rod(x, y, .13, CAT, ERMIN, 8)
                m.rod(x, y, .158, 3, 0, 8)
            m.ball(lt, .13, CAT, ERMIN, n=8, m=6)
            bola(m, V(fx, fy, fz + .08), V(.15, .12, .25), CAT, tilt(.5 * sin(w + 1.2)) if fase else eye3, .03, 91, 11, 7)
            a, b_, c = V(.40 * d, t * .72, 0), V(.72 * d, t * .78, .12), V(.80 * d, t * .98, .34)
            for x, y in ((a, b_), (b_, c)):
                m.rod(x, y, .115, EMAS_ if gaya == 3 else CAT, 0 if gaya == 3 else baju, 8)
                m.rod(x, y, .145, 3, 0, 8)
                m.ball(y, .115, CAT, baju, n=8, m=6)
            bola(m, c + V(0, .06, .03), .15, CAT, eye3, .03, KULIT_TOCK, 10, 7)
        for j in range(9):
            a = 2 * pi * j / 9
            bola(m, V(.42 * sin(a), t * .80, .34 * cos(a)), .17, CAT, eye3, .026, ERMIN, 9, 6)
        c = V(0, t * .80 + .52 * kepala, .03)
        bola(m, c, .49 * kepala * V(1, 1.07, 1), CAT, eye3, .035, KULIT_TOCK, 17, 12)
        q = lambda x, y, z: c + kepala * V(x, y, z)
        for d in (-1, 1):
            bola(m, q(.155 * d, .03, .44), kepala * V(.095, .105, .05), 15 if 0 else CAT, eye3, .016, 15, 11, 8)
            m.ball(q(.140 * d, .03, .49), .045 * kepala, HITAM, 0, n=8, m=6)
            m.rod(q(.05 * d, .125, .48), q(.25 * d, .20, .43), .030 * kepala, CAT, PERAK_R if gaya != 1 else HITAM * 0 + 14, 6)
            if gaya != 1:
                m.rod(q(.02 * d, -.12, .50), q(.30 * d, -.08, .44), .035, HITAM, 0, 6)
                for y, z in ((.06, -.1), (-.12, -.14), (-.02, -.32)):
                    bola(m, q(.46 * d, y, z), .15, CAT, eye3, .024, PERAK_R, 8, 6)
        bola(m, q(0, -.25 if kaget else -.24, .43), kepala * (V(.13, .15, .05) if kaget else V(.11, .085, .05)), CAT, eye3, .018, 18, 10, 7)
        if gaya == 1:                                                          # bayi berdot
            putar(m, q(0, -.20, .50), [.02, .10, .10, .02], [0, .01, .05, .06], CAT, KUNING_ * 0 + 2, tilt(pi / 2), garis=.018, n=11)
            bola(m, q(0, -.20, .60), .05, CAT, eye3, .014, 0, 8, 6)
        if gaya == 2:
            juntai(m, [q(0, -.30, .40), q(0, -.55, .46), q(0, -.95, .44), q(0, -1.35, .36)], [.20, .27, .20, .02], CAT, PERAK_R, .03, .7, 9)
        bola(m, q(0, .05, -.14), kepala * V(.535, .53, .45), CAT, eye3, .03, PERAK_R, 13, 9)
        putar(m, q(0, .33, 0), kepala * np.array([.42, .47, .47, .42]), kepala * np.array([0, .01, .17, .18]), EMAS_, 0, garis=.026, n=17)
        for j in range(8):
            a = 2 * pi * (j + .5) / 8
            m.box(q(.45 * sin(a), .57, .45 * cos(a)), kepala * V(.17, .18, .08), EMAS_, 0, rot(a))
        bola(m, q(0, .48, 0), kepala * V(.40, .20, .40), CAT, eye3, 0, ANGGUR2, 11, 7)
        cakram(m, V(0, t * .58, .42), eye3, .20, 0)
        if gaya != 1:
            tb = .55 if kaget else .30 if fase else 0                              # kain jubah terangkat saat berlari atau melayang
            jb = np.array([[V(s_ * (.38 + .42 * u), t * .78 - (t * .78 - .12) * u * (1 - .35 * tb * u), -.30 - .28 * u - 1.1 * tb * u * u + .07 * u * cos(7 * s_ + 1.3 * fase) + .10 * tb * sin(6 * u + fase)) for s_ in np.linspace(-1, 1, 9)] for u in np.linspace(0, 1, 7)])
            n = normals(jb, False)
            s_ = 1 if n[2, 4, 2] < 0 else -1
            m.add(jb[:, ::s_], CAT, ANGGUR2, s_ * n[:, ::s_])
            m.add(jb[:, ::-s_] + V(0, 0, .03), EMAS_, 0, -s_ * n[:, ::-s_])
    return Cetakan(g)


@lru_cache(None)
def tombak_kecil():
    """Tombak ringan untuk kerumunan; titik nol di genggaman, ujung ke +y."""
    def g(m):
        m.rod(V(0, -1.3, 0), V(0, 1.5, 0), .066, CAT, 91, 8)
        m.rod(V(0, -1.3, 0), V(0, 1.5, 0), .095, 3, 0, 8)
        putar(m, V(0, 1.62, 0), [.02, .19, .19, .02], [-.07, -.06, .06, .07], EMAS_, 0, tilt(pi / 2), garis=.026, n=13)
        putar(m, V(0, 0, 0), [.03, .21, .02], [1.85, 2.15, 3.1], EMAS_, 0, garis=.03, n=5, depth=.4)
        bola(m, V(0, -1.34, 0), .11, EMAS_, eye3, .024, 0, 8, 6)
    return Cetakan(g)
