"""Jenderal Brask (cerita ini saja): perut bundar, jas merah beremas, topi dua sudut raksasa berjambul, kumis dan cambang jingga."""
from functools import lru_cache
from math import cos, pi, sin

import numpy as np
import tokoh as K
from benda import tempel
from engine.core import Mesh, V, align, eye3, lerp, normals, roll, rot, tilt, unit
from malam import BAJA_T, BULU_T, EMAS_, JAS, JAS_T, KUMIS_, KULIT_B, KUNING_B, PEJAL
from potong import Bentuk, iris, tabur
from tetap import DIAM, KULIT as KULIT_T, SKALA, juntai, lembar
from tokoh import CAT, HITAM, KERTAS, S, bola, muka, polos, putar

K.SPEC["brask"] = polos("Brask", "#ffa880", "#eb2929", "#eb2929", "#d9543f", 1.09)
K.PAKAIAN["brask"] = ((CAT, JAS), (.90, CAT, JAS), ("celana", .60, CAT, KERTAS), None)
K.LENGAN_KULIT["brask"] = KERTAS
SKALA["brask"] = 1.28
KULIT_T["brask"] = (CAT, KERTAS)                                                # sarung tangan putih
DIAM["brask"] = dict(ka=(-.74, 1.45, .30), ki=(.74, 1.45, .30))
KINI = dict(topi=1.0, teropong=None, jambul=0.0)                               # topi: 1 utuh, 0 terpotong rata


@lru_cache(None)
def _topi():
    """Topi dua sudut; titik nol di ubun-ubun, lebar ke kiri dan kanan."""
    def g(m):
        u = np.linspace(-1, 1, 33)
        for z, k in ((.30, 1), (-.30, -1)):                                    # dua lembar yang bertemu di ujung
            t = np.linspace(0, 1, 9)[:, None]
            atas = .30 + .52 * np.cos(u * pi / 2) ** .8 - .10 * np.abs(u) ** 3
            bawah = -.06 - .03 * np.cos(u * pi) + .26 * np.abs(u) ** 2.2
            y = bawah + (atas - bawah) * t
            x = 1.16 * u + 0 * t
            zz = k * (.50 * np.sqrt(np.maximum(0, 1 - u * u)) * (1 - .62 * t) + .035)
            q = np.stack((x, y, zz + 0 * t), 2)
            q = q if k > 0 else q[:, ::-1]
            n = normals(q, False)
            m.add(q, CAT, BULU_T, n)
            m.add(q + .03 * n, 3, n=n)
            m.add(q[:, ::-1] - .02 * n[:, ::-1], CAT, BULU_T, -n[:, ::-1])
            for j in range(32):
                a, b = (q[-1, j], q[-1, j + 1])
                m.rod(a, b, .050, EMAS_, 0, 8)
                m.rod(a, b, .078, 3, 0, 8)
                m.ball(a, .050, EMAS_, 0, n=8, m=6)
        for d in (-1, 1):
            bola(m, V(1.17 * d, .30, 0), .105, EMAS_, eye3, .028, 0, 11, 8)
        R = tilt(pi / 2)                                                       # pita bundar bintang
        putar(m, V(.0, .36, .40), [.02, .24, .24, .002], [0, .01, .06, .07], CAT, JAS, R, 1, .026, 21)
        putar(m, V(.0, .36, .46), [.02, .14, .14, .002], [0, .01, .05, .07], EMAS_, 0, R, 1, .016, 17)
    return Bentuk(g)


Y_POTONG = .30


@lru_cache(None)
def topi_belah():
    return iris(_topi(), V(0, Y_POTONG, 0), V(.10, 1, 0), (PEJAL, JAS))


def jambul(m, c, R, T, s=1.0):
    for j in range(7):
        u = (j - 3) / 3
        d = R @ unit(V(.55 * u + .10 * sin(3 * T + j), 1, -.25))
        p = [c + s * (d * x * (.62 - .14 * u * u) + R @ V(.16 * u * x * x, 0, -.30 * x * x)) + .5 * x * x * K.SERET[0] for x in np.linspace(0, 1, 6)]
        juntai(m, p, s * .115 * np.array([.45, .85, 1, .95, .7, .1]), CAT, KERTAS if j % 2 else JAS, .020, .6, 9)


def topi(m, c, H, T, utuh=1.0, s=1.0):
    if utuh > .5:
        tabur(m, _topi(), c, H, s)
        jambul(m, c + s * (H @ V(0, .74, 0)), H, T, s)
    else:
        bola(m, c + s * (H @ V(0, .02, -.02)), s * V(.43, .30, .41), CAT, H, .022, KULIT_B, 21, 13)      # kepala botaknya kelihatan
        for d in (-1, 0, 1):
            juntai(m, [c + s * (H @ V(.05 * d + .12 * d * x + .05 * sin(9 * x), .30 + .22 * x - .16 * x * x * abs(d), -.02)) + .4 * x * K.SERET[0] for x in np.linspace(0, 1, 6)], s * .030 * np.array([1, 1, .9, .8, .5, .1]), CAT, KUMIS_, .012, .8, 7)
        tabur(m, topi_belah()[1], c, H, s)


def teropong(m, c, D, s=1.0):
    """Teropong kuningan; c = genggaman, D ke arah lensa."""
    A = align(unit(np.asarray(D, float)))
    for r, a, b, k, v in ((.095, -.62, -.10, CAT, BULU_T), (.125, -.10, .42, EMAS_, 0), (.155, .42, .80, CAT, BULU_T)):
        putar(m, c, s * np.array([.6 * r, r, r, .6 * r]), s * np.array([a, a + .01, b - .01, b]), k, v, A, 1, .022, 17)
    for y in (-.62, -.10, .42, .78):
        putar(m, c, s * np.array([.10, .175 if y > .3 else .145, .175 if y > .3 else .145, .10]), s * np.array([y - .03, y - .03, y + .03, y + .03]), EMAS_, 0, A, 1, .018, 17)
    putar(m, c, s * np.array([.15, .0]), s * np.array([.80, .83]), CAT, 89, A, 1, 0, 17)


_dandan, _wajah = K.dandan, K.wajah


def dandan(m, T, nama, o, yaw, k, H, B, tangan, duduk, baju_=None):
    _dandan(m, T, nama, o, yaw, k, H, B, tangan, duduk, baju_)
    if nama != "brask":
        return
    A = rot(yaw)
    hip = k - B @ V(0, 1.49, .082)
    bd = lambda x, y, z: hip + B @ V(x, y, z)
    oo = np.asarray(o, float)
    for d, (foot, toe) in zip((-1, 1), m.soles[-2:]):                          # sepatu bot tinggi
        f = unit(toe - foot)
        x_ = unit(np.cross(V(0, 1, 0) if abs(f[1]) < .95 else V(0, 0, 1), f))
        Q = np.column_stack((x_, np.cross(f, x_), f))
        c = (foot + toe) / 2
        a = bd(d * .144, .06, 0)
        b = foot + V(0, .041, 0)
        lk = A @ V(.033 * d, 0, .081 + max(0.0, 1.36 - np.linalg.norm(a - b)) * .59)
        K.tabung(m, a, lk, b, .50, 1.0, .165, .125, CAT, BULU_T, .020)
        K.tabung(m, a, lk, b, .47, .55, .180, .180, CAT, JAS_T, .016)
        bola(m, c + Q @ V(0, .10, .03), V(.125, .105, .215), CAT, Q, .020, BULU_T, 17, 11)
    t = np.linspace(0, 1, 9)[:, None]                                          # ekor jas
    a = np.linspace(.78, 2 * pi - .78, 33)[None]
    r = .47 + .17 * t ** 1.3 + .035 * np.cos(6 * a + 1.5 * T) * t
    y = .36 - (.62 + .38 * ((1 - np.cos(a)) / 2) ** 2) * t
    q = np.stack((r * np.sin(a), y, .95 * r * np.cos(a)), 2) + (t[..., None] ** 2) * (1.2 * K.SERET[0])
    p = np.array([hip + lerp(q[i] @ B.T, q[i] @ A.T, .6 * u) for i, u in enumerate(t[:, 0])])
    lembar(m, p, (CAT, JAS), (CAT, JAS_T), .020, arah=np.broadcast_to(p - hip, p.shape) * V(1, 0, 1))
    for w in (p[-1], p[:, 0], p[:, -1]):
        for x, z in zip(w, w[1:]):
            m.rod(x, z, .034, EMAS_, 0, 7)
    bola(m, bd(0, .44, .10), V(.585, .535, .500), CAT, B, .028, JAS, 31, 21)     # perut
    R0 = lambda x, y_: bd(x, .44 + y_, .10 + .50 * np.sqrt(max(0, 1 - (x / .585) ** 2 - (y_ / .535) ** 2)) + .012)
    for d in (-1, 1):                                                          # kancing dan kelim emas
        g_ = [R0(.17 * d + .05 * d * (v / .4) ** 2, v) for v in np.linspace(-.36, .40, 9)]
        for x, z in zip(g_, g_[1:]):
            m.rod(x, z, .020, EMAS_, 0, 6)
        for v in (-.10, .08, .26):
            bola(m, R0(.095 * d, v), V(.042, .042, .026), EMAS_, B, .012, 0, 9, 7)
    putar(m, hip + B @ V(0, .10, .06), [.49, .54, .54, .49], [-.07, -.06, .06, .07], CAT, KERTAS, B, .90, .020, 31)       # sabuk
    m.box(bd(0, .10, .560), (.25, .19, .06), EMAS_, 0, B)
    m.box(bd(0, .10, .560), (.29, .23, .045), 3, 0, B)
    m.box(bd(0, .10, .585), (.13, .08, .03), CAT, BULU_T, B)
    for j in range(4):                                                         # bintang jasa
        c = R0(.27 + .12 * (j // 2), .13 - .17 * (j % 2)) + B @ V(0, 0, .015)
        m.box(c + B @ V(0, .055, 0), (.075, .05, .02), CAT, (KUNING_B, 1, 3, KERTAS)[j], B)
        bola(m, c, V(.048, .048, .022), EMAS_, B, .012, 0, 9, 7)
    putar(m, hip + B @ V(0, 1.00, 0), [.37, .42, .44, .38, .30], [-.05, -.02, .10, .17, .18], CAT, JAS_T, B, .92, .020, 25)   # kerah
    for y_ in (.0, .155):
        putar(m, hip + B @ V(0, 1.00, 0), [.42, .458, .458, .42], [y_ - .02, y_ - .018, y_ + .018, y_ + .02], EMAS_, 0, B, .92, 0, 25)
    for i, d in enumerate((-1, 1)):
        sh = bd(K.W * .92 * d, .872, .034)
        c = bd(.47 * d, .965, .02)
        Q = B @ roll(-.30 * d)
        bola(m, c, V(.24, .085, .22), EMAS_, Q, .022, 0, 17, 9)                # tanda pangkat berumbai
        for j in range(9):
            w = -1.35 + 2.7 * j / 8
            e = c + Q @ V(.225 * d * cos(w), -.02, .21 * sin(w))
            m.rod(e, e + Q @ V(.03 * d, -.17, 0), .030, EMAS_, 0, 7)
            m.rod(e, e + Q @ V(.03 * d, -.17, 0), .046, 3, 0, 7)
        tg = tangan[i]
        l = K.siku(B, d, tg, hip)
        K.tabung(m, sh, l, tg, .70, .88, .125, .135, CAT, JAS_T, .016)
        K.tabung(m, sh, l, tg, .68, .73, .140, .140, EMAS_, 0, .012)
    for j in range(13):                                                        # rambut jingga di tengkuk dan samping
        a = lerp(1.25, 2 * pi - 1.25, j / 12)
        for y_, r_ in ((-.02, .150), (-.20, .150)):
            bola(m, k + H @ V(.475 * sin(a), y_, .455 * cos(a) - .02) + .3 * K.SERET[0], r_, CAT, H, .022, KUMIS_, 11, 8)
    topi(m, k + H @ (V(0, .27, .0) + .22 * K.SERET[0]), H @ tilt(-.05), T, KINI["topi"])


def wajah(m, k, H, nama, T, **a):
    _wajah(m, k, H, nama, T, **a)
    if nama != "brask":
        return
    b = a.get("buka", 0.0)
    for d in (-1, 1):                                                          # kumis melengkung naik dan cambang lebat
        u = np.linspace(0, 1, 10)
        q = np.array([muka(d * (.015 + .36 * x), -.105 - .085 * sin(pi * x * .9) + .17 * x ** 2.4 + .02 * b, 1.09, .060 + .03 * x) for x in u])
        juntai(m, q @ H.T + k + .25 * (u[:, None] ** 2) * K.SERET[0], .108 * np.array([.62, .88, 1, 1, .92, .80, .64, .46, .26, .05]), CAT, KUMIS_, .020, .75)
        for y_, z_, r_ in ((.0, .22, .105), (-.13, .25, .125), (-.25, .235, .120), (-.33, .20, .095)):
            bola(m, k + H @ V(.465 * d * (1 - .25 * max(0, -y_ - .15)), y_, z_) + .2 * K.SERET[0], r_, CAT, H, .020, KUMIS_, 11, 8)
        m_ = a.get("marah", 0.0) - a.get("sedih", 0.0)                         # alis tebal
        q = np.array([muka(d * (.055 + .20 * x), .155 + .035 * sin(pi * x) + d * 0 + (.05 * x - .025) * m_ * 1.6 + .03 * (a.get("mata", 1) - 1), 1.09, .045) for x in np.linspace(0, 1, 6)])
        juntai(m, q @ H.T + k, .050 * np.array([.55, .95, 1, .95, .7, .1]), CAT, KUMIS_, .016, .7)
    bola(m, k + H @ muka(0, -.055, 1.09, .055), V(.085, .075, .07), CAT, H, .018, 19, 13, 9)           # hidung merah bulat


K.dandan, K.wajah = dandan, wajah
