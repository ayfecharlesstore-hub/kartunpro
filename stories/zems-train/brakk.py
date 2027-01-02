"""Kapten Brakk (cerita ini saja): kapten bertubuh besar, zirah oranye, rambut kuning rata tinggi, rahang kotak, mikrofon radio, ransel jet, dan rambu STOP sebagai senjata."""
from math import cos, pi, sin

import numpy as np
import desa
import tokoh as K
from benda import kotak, tempel
from engine.core import Mesh, V, align, ease, eye3, lerp, normals, roll, rot, roundmesh, tilt, unit
from kota import NYALA_K
from tetap import DIAM, KULIT as KULIT_T, SKALA, juntai, lembar
from tokoh import CAT, HITAM, KROM, bola, muka, polos, putar, tabung

KULIT_B, KULIT_B2, ORANYE, KRIM, TOSKA_, BIRU_T, RAMBUT_B = 50, 9, 6, 34, 5, 11, 33
K.SPEC["brakk"] = polos("Brakk", "#dc9a66", "#26335e", "#26335e", "#c9704a", 1.06)
K.PAKAIAN["brakk"] = ((CAT, BIRU_T), (.34, CAT, BIRU_T), ("celana", .80, CAT, BIRU_T), None)
K.LENGAN_KULIT["brakk"] = BIRU_T
SB = 1.42
SKALA["brakk"] = SB
KULIT_T["brakk"] = (CAT, KRIM)
DIAM["brakk"] = dict(ka=(-.74, 1.36, .24), ki=(.74, 1.36, .24))
JET = [0.0]                                                                    # 0..1 nyala ransel jet
GOSONG = [0.0]                                                                 # 1 = hangus sesudah ransel jetnya meledak
CORONG = []                                                                    # letak corong jet pada gambar terakhir, untuk efek
_dandan, _wajah = K.dandan, K.wajah


def dandan(m, T, nama, o, yaw, k, H, B, tangan, duduk, baju_=None):
    _dandan(m, T, nama, o, yaw, k, H, B, tangan, duduk, baju_)
    if nama != "brakk":
        return
    G = GOSONG[0] > .5
    OR = 29 if G else ORANYE
    A = rot(yaw)
    hip = k - B @ V(0, 1.49, .082)
    bd = lambda x, y, z: hip + B @ V(x, y, z)
    for d, (foot, toe) in zip((-1, 1), m.soles[-2:]):                          # sepatu zirah
        f = unit(toe - foot)
        x_ = unit(np.cross(V(0, 1, 0) if abs(f[1]) < .95 else V(0, 0, 1), f))
        Q = np.column_stack((x_, np.cross(f, x_), f))
        c = (foot + toe) / 2
        a, b = bd(d * .144, .06, 0), foot + V(0, .041, 0)
        lk = A @ V(.033 * d, 0, .081 + max(0.0, 1.36 - np.linalg.norm(a - b)) * .59)
        tabung(m, a, lk, b, .56, 1.0, .175, .150, CAT, OR, .018)
        tabung(m, a, lk, b, .54, .60, .190, .190, CAT, KRIM, .014)
        bola(m, c + Q @ V(0, .10, .02), V(.145, .115, .235), CAT, Q, .018, KRIM, 17, 11)
    bola(m, bd(0, .68, .02), V(.600, .500, .430), CAT, B, .024, OR, 31, 21)
    zb = lambda x, y: .02 + .43 * np.sqrt(max(0.0, 1 - (x / .60) ** 2 - ((y - .68) / .50) ** 2))
    for j, y in enumerate((.86, .73, .60)):                                    # tiga pangkat
        t = [bd(x, y - .09 * (1 - abs(x) / .19), zb(x, y) + .03) for x in np.linspace(-.19, .19, 7)]
        juntai(m, t, .030 * np.ones(7), CAT, KRIM, .012, 1, 8)
    putar(m, hip, [.44, .485, .485, .44], [.06, .08, .21, .23], CAT, TOSKA_, B, .88, .018)
    kotak(m, bd(0, .145, .44), V(.20, .15, .06), CAT, KRIM, B, .016)
    for d in (-1, 1):                                                          # kantong sabuk
        kotak(m, hip + B @ V(.30 * d, .13, .34), V(.13, .16, .11), CAT, KRIM, B @ rot(.6 * d), .016)
    # ransel jet
    CORONG.clear()
    if JET[0] >= 0:
        kotak(m, bd(0, .68, -.47), V(.50, .56, .18), CAT, 82, B, .020)
        for d in (-1, 1):
            c = bd(.24 * d, .66, -.62)
            putar(m, c, [.02, .12, .175, .175, .12, .03], [-.46, -.44, -.30, .30, .44, .50], CAT, OR, B, garis=.020, n=19)
            putar(m, c, [.180, .186, .186, .180], [.05, .06, .15, .16], CAT, KRIM, B, garis=0, n=19)
            putar(m, c, [.11, .16, .13], [-.44, -.60, -.58], CAT, 82, B, garis=.018, n=17)
            CORONG.append((c + B @ V(0, -.60, 0), -B[:, 1]))
            if JET[0] > .02:
                u = np.linspace(0, 1, 7)
                g_ = JET[0] * (1 + .16 * sin(47 * T + 2 * d))
                for w, v_, L in ((1.0, 1, 1.0), (.66, 0, .72), (.34, 3, .46)):
                    juntai(m, np.array([c + B @ V(.03 * sin(40 * T + 5 * x) * x, -.56 - 1.0 * L * g_ * x, 0) for x in u]), (.155 * w) * np.array([.80, 1.1, 1.0, .78, .55, .28, .03]), NYALA_K, v_, 0, 1, 11)
    for i, d in enumerate((-1, 1)):
        sh = bd(K.W * .92 * d, .872, .034)
        for x, y, r_, v_ in ((.50, .97, V(.275, .215, .270), OR), (.53, 1.05, V(.20, .165, .20), KRIM)):
            bola(m, bd(x * d, y, .01), r_, CAT, B @ roll(-.30 * d), .022, v_, 21, 13)
        tg = tangan[i]
        l = K.siku(B, d, tg, hip)
        tabung(m, sh, l, tg, .10, .62, .128, .110, CAT, BIRU_T, .016)
        tabung(m, sh, l, tg, .56, .95, .140, .122, CAT, OR, .016)
        tabung(m, sh, l, tg, .90, .96, .140, .138, CAT, KRIM, .010)
    kepala(m, k, H, T, G)


def kepala(m, k, H, T, G):
    P = lambda x, y, z: k + H @ V(x, y, z)
    R_ = 29 if G else RAMBUT_B
    a = np.linspace(0, 2 * pi, 41)[None]                                       # sisi kepala dicukur tipis
    t = np.linspace(0, 1, 11)[:, None]
    y0 = -.16 + .44 * np.clip(np.cos(a), 0, 1) ** .6
    y = y0 + (.50 - y0) * t
    r = .535 * np.sqrt(np.maximum(1 - np.clip(y / .575, -.99, .999) ** 2, 0)) + .020
    q = np.stack((r * np.sin(a), y, r * np.cos(a)), 2)
    p = q @ H.T + k
    n = normals(p)
    m.add(p, CAT, 21 if G else 9, n, q)
    # jambul rata: kotak berhelai yang melebar ke atas
    for i, x in enumerate(np.linspace(-.27, .27, 5)):
        for j, z in enumerate(np.linspace(-.22, .30, 4)):
            g = .035 * sin(7 * T + i + 2 * j) * 0 + K.SERET[0][0] * .5
            b = P(x * .92, .36 - .35 * x * x, z * .95)
            e = P(x * 1.22 + g + (.10 * sin(9.1 * i + 5 * j) if G else 0), .80 + .045 * sin(2.3 * i + 1.7 * j) + (.10 * sin(5 * i + 3 * j) if G else 0), z * 1.12 + .04)
            juntai(m, [lerp(b, e, u) for u in (0, .3, .65, 1)], np.array([.115, .125, .118, .070 if not G else .02]), CAT, R_, .020, 1.0, 9)
    # rahang kotak
    Q = H
    b_ = roundmesh(25, 17)
    b_ = np.sign(b_) * np.abs(b_) ** .66
    nj = normals(b_)
    q = b_ * V(.420, .165, .300) * (1 - .10 * (b_[..., 1:2] < 0) * np.abs(b_[..., 1:2])) + V(0, -.405, .105)
    m.add(q @ H.T + k, CAT, KULIT_B, nj @ H.T, q)
    m.add((q + .020 * nj - V(0, .020, .006)) @ H.T + k, 3, n=nj @ H.T)
    for d in (-1, 1):
        bola(m, P(.505 * d, -.03, .0), V(.075, .115, .095), CAT, Q, .018, KULIT_B, 11, 9)                # telinga
    juntai(m, [P(0, -.45 + .04 * u, .415 - .004 * u) for u in (-1, 0, 1)], .013 * np.ones(3), HITAM, 0, 0, 1, 7)     # belahan dagu
    bola(m, P(.545, -.02, .02), V(.055, .125, .125), CAT, Q, .016, BIRU_T, 13, 9)                        # radio dan mikrofon
    juntai(m, [P(.56, -.06, .06), P(.52, -.22, .28), P(.37, -.30, .47)], .018 * np.ones(3), CAT, BIRU_T, .010, 1, 7)
    bola(m, P(.35, -.30, .49), .048, CAT, Q, .012, TOSKA_, 9, 7)
    m.rod(P(.56, .08, -.02), P(.60, .46, -.06), .016, CAT, BIRU_T, 6)
    bola(m, P(.60, .48, -.06), .034, NYALA_K, Q, .012, 1, 9, 7)
    if G:
        for x, y, r in ((-.27, -.13, .07), (.22, .12, .055), (.05, -.30, .05), (-.10, .20, .05)):       # jelaga
            bola(m, k + H @ muka(x, y, 1.06, .006), V(r, r * .8, .012), CAT, H, 0, 29, 11, 7)


def wajah(m, k, H, nama, T, **a):
    _wajah(m, k, H, nama, T, **a)
    if nama != "brakk":
        return
    q_ = a.get("marah", 0.0) - a.get("sedih", 0.0)
    for d in (-1, 1):
        q = np.array([muka(d * (.045 + .225 * x), .150 + .050 * x * x + (.06 * x - .03) * q_ * 1.7 + .035 * (a.get("mata", 1) - 1) + .045 * a.get("alis", 0), 1.06, .040) for x in np.linspace(0, 1, 7)])
        juntai(m, q @ H.T + k, .054 * np.array([.8, 1, 1, .95, .85, .6, .2]), CAT, 29 if GOSONG[0] > .5 else 9, .014, .7)
    bola(m, k + H @ muka(0, -.055, 1.06, .045), V(.070, .075, .070), CAT, H, .014, KULIT_B, 13, 9)


K.dandan, K.wajah = dandan, wajah

L0, L1, RR = -1.45, 2.45, 1.02                                                 # batang rambu: ujung bawah, ujung atas dari titik genggam tangan kanan, jari-jari segi delapan


def rambu(m, p, D, muka_, L=(L0, L1), kepala_=1.0, s=1.0):
    """Rambu STOP. p = titik genggam, D = arah ke kepala rambu, muka_ = arah muka rambu. kepala_ 0 = tanpa papan."""
    y = unit(np.asarray(D, float))
    z = np.asarray(muka_, float)
    z = unit(z - y * (z @ y) + 1e-6)
    Q = np.column_stack((np.cross(y, z), y, z))
    a, b = p + s * L[0] * y, p + s * L[1] * y
    for r, kk, v in ((.060, KROM, 0), (.060 + .026, 3, 0)):
        m.rod(a, b, r * s, kk, v, 11)
        m.ball(a, r * s, kk, v, n=9, m=7)
        m.ball(b, r * s, kk, v, n=9, m=7)
    if kepala_ > .5:
        papan_stop(m, b + .0 * y, Q, s)
    return Q


def papan_stop(m, c, Q, s=1.0, potong=None):
    """Papan segi delapan dua muka. potong = (sudut, sisi): hanya separuh (untuk papan yang terbelah)."""
    a = np.linspace(0, 2 * pi, 9) + pi / 8
    zc, hz, hy = desa.letak("STOP")
    R = RR * s

    def cincin(r, z):
        return np.stack((r * np.sin(a), r * np.cos(a), np.full(9, z)), 1)

    def potongan(q):
        if potong is None:
            return q
        th, sisi = potong
        n = V(cos(th), sin(th), 0) * sisi
        d = np.minimum(0, q @ n)
        return q - d[..., None] * n
    for sgn in (-1, 1):
        for r0, r1, z, k, v in ((.0, R, .050, CAT, 34), (.0, R * .91, .064, CAT, 0)):
            q = np.stack((cincin(r0, z * s), cincin(r1, z * s)))
            q = potongan(q * V(sgn, 1, sgn))
            if sgn > 0:
                q = q[:, ::-1]
            p = q @ Q.T + c
            n = np.broadcast_to(sgn * Q[:, 2], p.shape)
            if np.cross(p[1, 1] - p[1, 0], p[1, 0] - p[0, 0]) @ n[0, 0] < 0:
                p = p[:, ::-1]
            m.add(p, k, v, n)
        u = np.linspace(-1, 1, 9)
        h = .40 * s
        w = h * (hz * 2048) / (hy * 180)
        w, h = w * min(1, .84 * R / w), h
        q = np.array([[V(sgn * x * w, yy * h, sgn * .078 * s) for x in u] for yy in (-1, 1)])
        uv = np.array([[V(0, yy * hy + .033, zc + x * hz) for x in u] for yy in (-1, 1)])
        q = potongan(q)
        p = q @ Q.T + c
        m.add(p, 349, 0, np.broadcast_to(sgn * Q[:, 2], p.shape), uv)
    q = potongan(np.stack((cincin(R, -.05 * s), cincin(R, .05 * s))))
    p = q @ Q.T + c
    m.add(p, CAT, 34, np.broadcast_to(unit(q * V(1, 1, 0) + 1e-6) @ Q.T, p.shape))
    g = .075 * s
    e = potongan(np.stack([cincin(0, -.05 * s - g), cincin(R + g, -.05 * s - g), cincin(R + g, .05 * s + g), cincin(0, .05 * s + g)]))
    n = np.stack([np.tile(V(0, 0, -1), (9, 1)), unit(cincin(1, -.6)), unit(cincin(1, .6)), np.tile(V(0, 0, 1), (9, 1))])
    p = e @ Q.T + c
    if normals(p)[1, 3] @ (n[1, 3] @ Q.T) < 0:
        p, n = p[:, ::-1], n[:, ::-1]
    m.add(p, 3, n=n @ Q.T)


__all__ = ["SB", "JET", "GOSONG", "CORONG", "rambu", "papan_stop", "L0", "L1", "RR"]
