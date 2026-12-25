"""Jenderal oni: tubuh besi hitam bersendi, tanduk, gada, dan wajah yang selalu menyeringai. Memakai sikap yang sama dengan petarung lain, lalu dibesarkan."""
from math import cos, pi, sin

import numpy as np
from alam import *  # noqa: F401,F403
from ninja import (ARANG, BATA, CAT, EMAS, HITAM, JINGGA, KERTAS, KHEKI, KREM, NAVY, PIJAR, UBAN, V, bola, ease, eye3, lerp, nyala, putar, roll, rot, tanduk, tilt, unit)
from pejuang import KHUSUS, _anggota, _arah, kristal

BESI_ONI, AIR, ROBEK, LAVA_T = 238, 239, 240, 241


def keadaan(r):
    """panas 0..1, beku 0..1, retak 0..1 menjadi satu angka bahan."""
    if r.get("pecah", 0) > .01:                                                # besi hitam yang sudah retak
        return 3.0 + min(.99, r["pecah"])
    if r.get("retak", 0) > .01:
        return 2.0 + min(.99, r["retak"])
    if r.get("beku", 0) > .01:
        return 1.0 + min(.99, r["beku"])
    return min(.99, r.get("panas", 0.0))


def kepala_oni(m, c, H, T, s=1.0, r=None):
    """Kepala oni. r: buka (mulut), mata, alis, senyum_retak."""
    r = r or {}
    k = keadaan(r)
    P = lambda x, y, z: c + s * (H @ V(x, y, z))
    B = (BESI_ONI, k)
    bola(m, P(0, .02, 0), s * V(.56, .54, .52), BESI_ONI, H, .034 * s, k, 31, 21)
    bola(m, P(0, -.26, .12), s * V(.50, .34, .44), BESI_ONI, H, .034 * s, k, 27, 17)
    buka = r.get("buka", 0.0)
    for d in (-1, 1):
        bola(m, P(.56 * d, -.02, -.04), s * V(.09, .17, .12), BESI_ONI, H @ roll(-.5 * d), .022 * s, k, 11, 8)
        tanduk(m, P(.30 * d, .38, .16), H @ unit(V(.70 * d, .80, .22)), H @ V(-.55 * d, .85, -.05), (.34 if d > 0 and r.get("patah") else .98) * s, .155 * s, BATA, 10, 12, .026 * s)
        m.rod(P(.07 * d, .13, .50), P(.42 * d, .33, .38), .062 * s, *B, 8)                                 # alis tebal
        m.rod(P(.07 * d, .13, .49), P(.42 * d, .33, .37), .086 * s, 3, 0, 8)
        e = P(.225 * d, .075, .445)
        t = r.get("mata", 1.0)
        bola(m, e, s * V(.150, .098 * t + .012, .070), HITAM, H @ roll(.34 * d), 0, 0, 15, 9)
        bola(m, e + s * (H @ V(0, 0, .022)), s * V(.128, .078 * t + .008, .066), PIJAR, H @ roll(.34 * d), 0, 0, 15, 9)
        bola(m, e + s * (H @ V(-.016 * d, 0, .070)), s * V(.026, .066 * t + .006, .026), HITAM, H, 0, 0, 9, 7)
        tanduk(m, P(.27 * d, -.30, .50), H @ unit(V(.20 * d, 1, .20)), H @ V(-.10 * d, 0, -.15), .30 * s, .058 * s, KREM, 5, 9, .016 * s)     # taring
    bola(m, P(0, -.02, .53), s * V(.12, .075, .08), BESI_ONI, H, .02 * s, k, 13, 9)
    # seringai: lengkung bergigi, membuka saat bicara
    x = np.linspace(-1, 1, 13)
    atas = [P(.36 * w, -.24 + .10 * w * w, .555 - .17 * w * w) for w in x]
    bawah = [P(.34 * w, -.30 + .13 * w * w - .22 * buka * (1 - w * w), .555 - .17 * w * w) for w in x]
    for a, b, a2, b2 in zip(atas, bawah, atas[1:], bawah[1:]):
        m.rod(.5 * (a + b), .5 * (a2 + b2), .5 * float(np.linalg.norm(a - b)) + .045 * s, HITAM, 0, 8)
    z = H @ V(0, 0, .05) * s
    if buka > .06:
        for a, b, a2, b2 in zip(atas[1:-1], bawah[1:-1], atas[2:-1], bawah[2:-1]):
            m.rod(.5 * (a + b) + .5 * z, .5 * (a2 + b2) + .5 * z, .32 * float(np.linalg.norm(a - b)), PIJAR, 0, 7)
    for i, (a, b) in enumerate(zip(atas[1:-1], bawah[1:-1])):
        g = .040 * s
        m.rod(a + z, lerp(a, b, .46 if buka > .06 else .95) + z, g, PIJAR if buka <= .06 else CAT, 0 if buka <= .06 else KREM, 6)
        if buka > .06:
            m.rod(b + z, lerp(b, a, .30) + z, g * .9, CAT, KREM, 6)
    # surai putih liar
    for j in range(17):
        a = pi * (.50 + 1.0 * j / 16) + pi * .5 * 0
        w = (j - 8) / 8
        b = P(.48 * sin(1.35 * w), .30 - .20 * abs(w), -.30 - .12 * cos(1.4 * w))
        D = H @ unit(V(1.0 * w, .55 - .95 * abs(w) + .10 * sin(3 * T + j), -1.0))
        L = s * (.95 + .25 * sin(2.1 * j))
        putar(m, b, [.13 * s, .15 * s, .085 * s, .004], [-.05 * s, .22 * L, .66 * L, L], CAT, UBAN, _arah(D), .8, .020 * s, 9)
    ret = r.get("senyum_retak", 0.0)
    if ret > .02:                                                              # retakan membelah seringai
        for q in (((.10, .10), (.03, -.05), (.10, -.18), (.02, -.30), (.09, -.46)), ((.02, -.30), (-.10, -.36), (-.16, -.48)), ((.10, -.18), (.22, -.26), (.30, -.42)), ((.03, -.05), (-.10, .02), (-.16, .16))):
            n = ret * (len(q) - 1)
            for i in range(len(q) - 1):
                f = min(1.0, n - i)
                if f <= 0:
                    break
                g = lambda u: P(u[0], u[1], np.sqrt(max(.03, .335 - .9 * u[0] ** 2 - .55 * (u[1] + .05) ** 2)) + .055)
                a, b = g(q[i]), g(tuple(lerp(np.array(q[i]), np.array(q[i + 1]), f)))
                w = (.025 - .003 * i) * s
                m.rod(a, b, w, HITAM, 0, 6)
                m.rod(a + .02 * s * (H @ V(0, 0, 1)), b + .02 * s * (H @ V(0, 0, 1)), .72 * w, PIJAR, 0, 6)
    return P


def gada(m, a, D, T, k=0.0, utuh=1.0):
    """Gada besi berduri; gagangnya masih tongkat biksu dengan cincin emas."""
    m.rod(a - .75 * D, a + .55 * D, .075, CAT, COKELAT_G, 10)
    m.rod(a - .75 * D, a + .55 * D, .100, 3, 0, 10)
    if utuh > 0:
        R = _arah(D)
        putar(m, a + .45 * D, [.02, .12, .17, .30, .33, .26, .02], np.array([0, .02, .25, 1.55, 2.15, 2.32, 2.34]), BESI_ONI, k, R, 1.0, .034, 11)
        for i in range(5):
            h = .62 + .36 * i
            rr = np.interp(h, [.25, 1.55, 2.15], [.17, .30, .33])
            for j in range(6):
                b = 2 * pi * (j + .5 * (i % 2)) / 6
                u = R @ V(cos(b), 0, sin(b))
                p = a + (.45 + h) * D + rr * u
                putar(m, p, [.075, .05, .004], [-.02, .06, .20], CAT if k < .05 or k > 1.05 else PIJAR, EMAS if k < .05 or k > 1.05 else 3, _arah(u), 1.0, .012, 7)
    t = a - .92 * D
    for z in np.linspace(0, 2 * pi, 13)[:-1]:
        x = _arah(D)
        e = lambda w: t + .19 * (x @ V(sin(w), cos(w), 0))
        m.rod(e(z), e(z + .53), .032, CAT, EMAS, 6)


COKELAT_G = COKELAT if "COKELAT" in globals() else KHEKI


def badan_oni(m, v, T, senjata=1.0, r=None):
    """Oni pada ukuran manusia (sosok() membesarkannya). senjata 0 = tanpa gada, 1 = gada, 2 = gagang patah."""
    r = r or {}
    k = keadaan(r)
    B_ = (BESI_ONI, k)
    g = .045
    hip = np.array(v[0:3], float) + V(0, .06, 0)
    B = rot(v[5] * .45) @ roll(v[4]) @ tilt(v[3])
    D_ = B @ rot(v[5] * .55)
    P = lambda x, y, z: hip + B @ V(x, y, z)
    bd = lambda x, y, z: hip + D_ @ V(x, y, z)
    for d, q in ((-1, v[6:9]), (1, v[9:12])):
        q, lutut = _anggota(m, P(.28 * d, 0, 0), np.array(q, float) * V(1.25, 1, 1) + V(.06 * d, .16, 0), V(.45 * d, .25, 1.0), .78, .235, B_, g)
        bola(m, q + V(0, -.04, .12), V(.21, .13, .31), BESI_ONI, eye3, g, k, 13, 9)
        for j in (-1, 0, 1):
            tanduk(m, q + V(.11 * j, -.06, .36), unit(V(.2 * j, .1, 1)), V(0, -.5, 0), .16, .050, KREM, 4, 7, .010)
        m.rod(lerp(lutut, q, .55), lerp(lutut, q, .72), .27, CAT, EMAS, 11)                                                              # gelang kaki
        m.rod(lerp(lutut, q, .53), lerp(lutut, q, .74), .29, 3, 0, 11)
    putar(m, hip, [.02, .56, .60, .56, .50], [-.16, -.10, .20, .42, .52], CAT, ARANG, B, .86, g, 23)
    putar(m, hip, [.48, .60, .72, .66, .36, .02], [.40, .62, .98, 1.20, 1.36, 1.38], BESI_ONI, k, D_, .82, g, 27)
    for d in (-1, 1):                                                          # dada dan bahu menonjol
        bola(m, bd(.27 * d, .98, .40), V(.31, .25, .18), BESI_ONI, D_, .030, k, 17, 11)
        bola(m, bd(.66 * d, 1.14, 0), V(.30, .29, .30), BESI_ONI, D_, g, k, 17, 11)
        for j in range(3):
            tanduk(m, bd((.62 + .12 * j) * d, 1.36 - .10 * j, .12 - .12 * j), D_ @ unit(V(.35 * d, 1, -.1)), V(0, 0, 0), .24, .070, EMAS, 4, 7, .014)
    for j in range(3):
        for d in (-1, 1):
            bola(m, bd(.13 * d, .72 - .15 * j, .50 - .02 * j), V(.12, .075, .06), BESI_ONI, D_, 0, k, 11, 7)
    # jubah biksu yang robek menjadi cawat, dan sabuk jingganya
    putar(m, hip, [.60, .63, .60], [.10, .20, .32], CAT, BATA, B, .88, .024, 23)
    for j in range(9):
        a = 2 * pi * j / 9
        u = V(.60 * sin(a), 0, .52 * cos(a))
        L = .74 + .20 * sin(3.1 * j)
        goyang = .10 * sin(3 * T + 1.3 * j)
        q = np.array([[P(*(u * (1 + .10 * h) + V(.19 * w * cos(a) * (1 - .5 * h), .16 - L * h, -.19 * w * sin(a) * (1 - .5 * h)))) + V(0, 0, goyang * h) for w in (-1, 0, 1)] for h in np.linspace(0, 1, 4)])
        n = np.broadcast_to(B @ unit(u), q.shape)
        m.add(q, CAT, ARANG, n, None, False)
        m.add(q[:, ::-1], CAT, ARANG, -n, None, False)
    for j in range(13):                                                        # tasbih raksasa, sisa penyamarannya
        a = 2 * pi * j / 13
        bola(m, bd(.52 * sin(a), 1.30 - .20 * (cos(a) > 0) * cos(a), .06 + .50 * cos(a)), V(.095, .095, .095), CAT, D_, .020, KHEKI if j % 4 else BATA, 11, 8)
    H = rot(v[5] * .15) @ roll(v[4] * .4) @ tilt(float(np.clip(v[3], -.8, .8)) * .45)
    H = H @ rot(r.get("toleh", 0.0)) @ tilt(r.get("tunduk", 0.0))
    c = P(0, 1.42, .16) + H @ V(0, .34, .10)
    m.rod(P(0, 1.20, .02), c, .30, *B_, 13)
    kepala_oni(m, c, H, T, 1.0, r)
    tg = []
    for d, q in ((-1, v[12:15]), (1, v[15:18])):
        a = hip + D_ @ V(.64 * d, 1.08, 0)
        q = np.array(q, float)
        q, siku = _anggota(m, a, a + (q - V(.38 * d, 2.08, 0)) * 1.22, V(.70 * d, -.60, -.35), .74, .205, B_, g)
        u = unit(q - siku)
        m.rod(lerp(siku, q, .58), lerp(siku, q, .80), .245, CAT, EMAS, 11)
        m.rod(lerp(siku, q, .56), lerp(siku, q, .82), .265, 3, 0, 11)
        bola(m, q + .06 * u, V(.205, .205, .205), BESI_ONI, eye3, g, k, 15, 10)
        x = np.cross(u, D_ @ V(0, 0, 1))
        x = x / max(1e-6, np.linalg.norm(x))
        for j in range(4):
            tanduk(m, q + .20 * u + (.085 * (j - 1.5)) * x + .06 * (D_ @ V(0, 0, 1)), unit(u + .4 * (D_ @ V(0, 0, 1))), V(0, 0, 0), .20, .048, KREM, 4, 7, .010)
        tg.append(q + .05 * u)
    a, D = tg[1], unit(np.array(v[18:21], float))
    if senjata > 0:
        gada(m, a, D, T, r.get("gada", k), 1.0 if senjata < 1.5 else 0.0)
    if r.get("bara", 0) > .02:                                                 # api yang menempel di badan
        q = np.random.default_rng(3).random((3, 26))
        for j in range(26):
            w = 2 * pi * q[0, j]
            nyala(m, bd(.62 * sin(w), .05 + 1.7 * q[1, j], .55 * cos(w)), (.30 + .30 * q[2, j]) * r["bara"], T, j)
    if r.get("salju", 0) > .02:                                                # kristal es tumbuh di badan
        q = np.random.default_rng(5).random((3, 34))
        for j in range(34):
            w = 2 * pi * q[0, j]
            u = D_ @ unit(V(sin(w), .5 - .2 * q[2, j], cos(w)))
            kristal(m, bd(.60 * sin(w), .05 + 1.55 * q[1, j], .52 * cos(w)), u, (.30 + .38 * q[2, j]) * r["salju"], .085, 0, .018)
    return a, D


KHUSUS["oni"] = badan_oni
KHUSUS["kepala_oni"] = kepala_oni
__all__ = [n for n in dir() if not n.startswith("__")]
