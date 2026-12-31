"""Warga kota pasar (cerita ini saja): Bibi Poa penjual dumpling, tukang roti, nelayan, gadis bunga, dan bocah, dalam pakaian musim dingin. Memakai rangka dan wajah tokoh.py."""
from math import cos, pi, sin

import numpy as np
import tokoh as K
from engine.core import V, eye3, lerp, roll, rot, tilt, unit
from krall import CELEMEK, JANGGUT2, PLESTER
from tetap import SKALA, KULIT as KULIT_T, DIAM, S
from tokoh import *  # noqa: F401,F403
from tokoh import CAT, bola, muka, polos, putar

NAMA = ("bibi", "roti", "nelayan", "bunga", "bocah")
K.SPEC.update(
    bibi=polos("Bibi", "#f0c095", "#4fae9c", "#4fae9c", "#d8705a", 1.08), roti=polos("Roti", "#8a5638", "#f4e6c8", "#f4e6c8", "#a8442e", 1.06), nelayan=polos("Nelayan", "#d99a66", "#3b6fb6", "#3b6fb6", "#b8583e", 1.05),
    bunga=polos("Bunga", "#ffdcc0", "#f08a3c", "#f08a3c", "#ff7f68", 1.05), bocah=polos("Bocah", "#e6ae7c", "#e8c53a", "#e8c53a", "#e0775a", 1.05))
K.PAKAIAN.update(
    bibi=((CAT, TOSCA), (.92, CAT, TOSCA), ("daster", .9, CAT, TOSCA), HITAM), roti=((CAT, KERTAS), (.92, CAT, KERTAS), ("celana", .93, CAT, COKELAT), HITAM), nelayan=((BELANG, 1), (.92, BELANG, 1), ("celana", .80, CAT, NAVY), "bot"),
    bunga=((CAT, JINGGA), (.92, CAT, JINGGA), ("daster", .9, CAT, JINGGA), "kets"), bocah=((CAT, KUNING), (.92, CAT, KUNING), ("celana", .92, CAT, DENIM), "kets"))
K.LENGAN_KULIT.update(bibi=49, roti=57, nelayan=55, bunga=56, bocah=55)
SKALA.update(bibi=.90, roti=1.02, nelayan=1.0, bunga=.92, bocah=.66)
KULIT_T.update(bibi=(CAT, 49), roti=(CAT, 57), nelayan=(CAT, 55), bunga=(CAT, 56), bocah=(CAT, 55))
for n in NAMA:
    DIAM[n] = dict(ka=(-.50, 1.42, .16), ki=(.50, 1.42, .16))

_dandan = K.dandan


def celemek(m, bd, v):
    K.panel(m, bd, .02, .82, .92, v)
    for d in (-1, 1):
        t = [(.17 * d, .82, .375), (.19 * d, .97, .325), (.20 * d, 1.09, .17), (.17 * d, 1.10, -.10)]
        for x, y in zip(t, t[1:]):
            m.rod(bd(*x), bd(*y), .028, CAT, v, 7)


def dandan(m, T, nama, o, yaw, k, H, B, tangan, duduk, baju_=None):
    _dandan(m, T, nama, o, yaw, k, H, B, tangan, duduk, baju_)
    if nama not in NAMA:
        return
    hip = k - B @ V(0, 1.49, .082)
    bd = lambda x, y, z: hip + B @ V(x, y, z)
    syal_(m, T, k, H, bd, B, dict(bibi=MERAH, roti=TOSCA, nelayan=JINGGA, bunga=LAVENDER, bocah=MERAH)[nama])
    if nama == "bibi":                                                         # uban bersanggul, penutup telinga
        K.cepak(m, k, H, UBAN)
        bola(m, k + H @ (V(0, .58, -.14) + .6 * K.SERET[0]), V(.24, .21, .23), CAT, H, .026, UBAN, 17, 11)
        a_ = [k + H @ V(.55 * sin(x), .56 * cos(x), 0) for x in np.linspace(-1.45, 1.45, 13)]
        for x, y in zip(a_, a_[1:]):
            m.rod(x, y, .034, CAT, MERAH, 7)
            m.rod(x, y, .050, 3, 0, 7)
        for d in (-1, 1):
            bola(m, k + H @ V(.55 * d, .03, 0), V(.10, .16, .16), RAJUT_, H, .022, MERAH, 13, 9)
        celemek(m, bd, KERTAS)
    elif nama == "roti":                                                       # kumis, topi rajut
        celemek(m, bd, MERAH)
        K.kumis(m, k, H, RAMBUT, 1.25)
        kupluk(m, k, H, KUNING, KERTAS)
    elif nama == "nelayan":                                                    # topi bulu bertelinga, janggut
        K.janggut(m, k, H, 1.05, "brewok", UBAN)
        putar(m, k, [.50, .565, .56, .46, .02], [.17, .20, .40, .53, .56], CAT, BULU_COKELAT, H, garis=.026, n=21)
        for j in range(9):
            t = -1.1 + 2.2 * j / 8
            bola(m, k + H @ V(.55 * sin(t), .27, .53 * cos(t)), .11, CAT, H, .020, KREM, 9, 7)
        for d in (-1, 1):
            bola(m, k + H @ V(.52 * d, -.02, -.03), V(.09, .24, .19), CAT, H, .022, KREM, 13, 9)
    elif nama == "bunga":                                                      # rambut panjang, topi rajut berpompom
        K.panjang(m, k, H, RAMBUT_COKELAT)
        kupluk(m, k, H, MERAHMUDA, KERTAS)
    elif nama == "bocah":
        K.ikal(m, k, H, RAMBUT)
        kupluk(m, k, H, HIJAU, KUNING, 1.08)


RAJUT_ = 283


def kupluk(m, k, H, v, v2, s=1.0):
    """Topi rajut dengan lipatan dan pompom."""
    putar(m, k, s * np.array([.545, .560, .53, .40, .16, .01]), s * np.array([.20, .30, .44, .60, .69, .70]), RAJUT_, v, H @ tilt(-.10), garis=.024, n=25)
    putar(m, k, s * np.array([.53, .595, .600, .54]), s * np.array([.15, .16, .33, .34]), RAJUT_, v2, H @ tilt(-.10), garis=.020, n=25)
    c = k + H @ (V(0, .80 * s, -.07) + .9 * K.SERET[0])
    bola(m, c, .135 * s, CAT, H, .022, v2, 13, 9)
    for j in range(7):
        a = 2 * pi * j / 7
        bola(m, c + H @ V(.09 * sin(a), .02, .09 * cos(a)), .075 * s, CAT, H, .016, v2, 9, 6)


def syal_(m, T, k, H, bd, B, v):
    """Syal rajut melingkar di leher dengan satu ujung menjuntai."""
    for y, r, t in ((1.03, .40, .10), (1.13, .37, .09)):
        putar(m, bd(0, y, .02), [.02 + r - t, r, r + .02, r, .02 + r - t], [-.09, -.05, .02, .09, .11], RAJUT_, v, B, .90, .022, 25)
    q = [bd(.20 + .03 * u, .98 - .52 * u, .40 + .02 * u) + B @ (.6 * u * u * K.SERET[0] + V(.03 * sin(2.4 * T + 3 * u) * u, 0, .02)) for u in np.linspace(0, 1, 6)]
    for x, y in zip(q, q[1:]):
        m.box(.5 * (x + y), (.20, np.linalg.norm(x - y) + .03, .07), RAJUT_, v, B)
        m.box(.5 * (x + y), (.25, np.linalg.norm(x - y) + .02, .05), 3, 0, B)


K.dandan = dandan
