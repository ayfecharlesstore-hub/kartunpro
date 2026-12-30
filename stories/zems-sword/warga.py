"""Warga kota pasar (cerita ini saja): Bibi Poa penjual dumpling, tukang roti, nelayan, gadis bunga, dan bocah. Memakai rangka dan wajah tokoh.py."""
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
    bibi=((CAT, TOSCA), (.62, CAT, TOSCA), ("daster", .9, CAT, TOSCA), HITAM), roti=((CAT, KERTAS), (.50, CAT, KERTAS), ("celana", .93, CAT, COKELAT), HITAM), nelayan=((BELANG, 1), (.80, BELANG, 1), ("celana", .80, CAT, NAVY), "bot"),
    bunga=((CAT, JINGGA), (.45, CAT, JINGGA), ("daster", .9, CAT, JINGGA), "kets"), bocah=((CAT, KUNING), (.45, CAT, KUNING), ("celana", .55, CAT, DENIM), "kets"))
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
    if nama == "bibi":                                                         # sanggul uban bertusuk, celemek krem
        celemek(m, bd, KERTAS)
        K.cepak(m, k, H, UBAN)
        bola(m, k + H @ (V(0, .60, -.10) + .6 * K.SERET[0]), V(.25, .22, .25), CAT, H, .026, UBAN, 17, 11)
        m.rod(k + H @ V(-.34, .66, -.10), k + H @ V(.34, .54, -.10), .030, CAT, MERAH, 8)
        for d in (-1, 1):
            m.ball(k + H @ V(.34 * d, .60 - .06 * d, -.10), .055, CAT, KUNING, n=11, m=8)
            bola(m, k + H @ V(.505 * d, -.13, .03), .045, CAT, H, .012, EMAS, 9, 7)
    elif nama == "roti":                                                       # botak, kumis lebat, celemek
        celemek(m, bd, MERAH)
        K.kumis(m, k, H, RAMBUT, 1.25)
        putar(m, k, [.50, .515, .505, .44, .02], [.16, .18, .30, .42, .47], CAT, KERTAS, H, garis=.024)
        for j in range(6):
            a = 2 * pi * j / 6
            bola(m, k + H @ (V(.24 * sin(a), .52, .24 * cos(a)) + .5 * K.SERET[0]), .22, CAT, H, .024, KERTAS, 13, 9)
    elif nama == "nelayan":                                                    # topi jerami, janggut kambing
        K.topi_jerami(m, k, H)
        K.janggut(m, k, H, 1.05, "brewok", UBAN)
    elif nama == "bunga":                                                      # rambut panjang, bandana
        K.panjang(m, k, H, RAMBUT_COKELAT)
        putar(m, k, [.545, .565, .555], [.20, .25, .30], CAT, TOSCA, H @ tilt(-.32), garis=.014)
        celemek(m, bd, KREM)
    elif nama == "bocah":
        K.ikal(m, k, H, RAMBUT)


K.dandan = dandan
