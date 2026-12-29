"""Kuil di atas awan: guru Shaolin tua, Lin yang muda, tongkat, perisai yin-yang, dan portal."""
from math import cos, pi, sin

import numpy as np
from raja import *  # noqa: F401,F403
from raja import lembar
from ninja import (ABU, ARANG, BATA, BESI, CAT, COKELAT, EMAS, HIJAU, HITAM, JINGGA, KERTAS, KREM, KUNING, MERAH, NAVY, PASIR_, PIJAR, RAMBUT, SAGE, UBAN, V, Cetakan, bola, ease, eye3, gong, kotak, lentera, lerp, nyala, putar, rangka_gong, roll, rot, segi, tanduk, tilt, unit, up)
from oni import AWAN, TAIJI
from pejuang import KHUSUS, _anggota, _kepala, _lilit, bebas, jauh_kepala, turun_muka
from tokoh import cepak, wajah

RUPA = dict(guru=dict(kulit=KREM, kain=JINGGA, dua=BATA, celana=BATA, muka="guru", s=1.0),
            lin=dict(kulit=PASIR_, kain=KUNING, dua=MERAH, celana=JINGGA, muka="lin", s=.94))


def tongkat(m, a, D, T, L=(1.7, 2.3), sihir=0.0):
    p, q = a - L[0] * D, a + L[1] * D
    m.rod(p, q, .050, CAT, COKELAT, 9)
    m.rod(p, q, .078, 3, 0, 9)
    for x, d in ((p, 1), (q, -1)):
        m.rod(x, x + .28 * d * D, .068, CAT, EMAS, 9)
        m.rod(x, x + .28 * d * D, .092, 3, 0, 9)
    if sihir > .03:
        for j in range(7):
            u = (j + .5) / 7
            m.ball(lerp(p, q, u) + .20 * V(sin(9 * T + 2 * j), cos(9 * T + 2 * j), 0), .055 * sihir, PIJAR if j % 2 else CAT, 7 if j % 2 else NAVY, n=7, m=5)


def badan_shaolin(gaya):
    G = RUPA[gaya]

    def gambar(m, v, T, senjata=1.0, r=None):
        r = dict(r or {})
        g = .040
        hip = np.array(v[0:3], float)
        B = rot(v[5] * .45) @ roll(v[4]) @ tilt(v[3])
        D_ = B @ rot(v[5] * .55)
        rig = r.pop('_rig', None)                                              # tubuh dari rekaman gerak
        if rig:
            B, D_ = rig['B'], rig['D']
        P = lambda x, y, z: hip + B @ V(x, y, z)
        bd = lambda x, y, z: hip + D_ @ V(x, y, z)
        for d, k in ((-1, v[6:9]), (1, v[9:12])):
            k, lutut = _anggota(m, P(.17 * d, 0, 0), k + V(0, .10, 0), rig['lutut'][d] if rig else V(.25 * d, .25, 1.0), .74, .150, (CAT, G["celana"]), True)
            for q in (.30, .52, .74, .94):                                     # balutan betis putih
                m.rod(lerp(lutut, k, q - .07), lerp(lutut, k, q + .05), .158, CAT, KERTAS, 9)
            bola(m, k + V(0, -.02, .09), V(.11, .095, .21), CAT, rig['telapak'][d] if rig else eye3, .024, ARANG, 9, 6)
        putar(m, hip, [.02, .37, .42, .40, .33], [-.12, -.06, .18, .36, .44], CAT, G["kain"], B, .88, g, 19)
        putar(m, hip, [.33, .41, .44, .28, .02], [.36, .50, .86, 1.10, 1.12], CAT, G["kain"], D_, .84, g, 21)
        putar(m, hip, [.40, .46, .46, .40], [.12, .15, .33, .36], CAT, G["dua"], B, .90, .018, 19)
        for a, w in ((0, 0), (pi, 1), (.9, 0), (-.9, 0)):                       # belahan jubah depan, belakang, samping
            u = V(.40 * sin(a), 0, .36 * cos(a))
            x = V(cos(a), 0, -sin(a))
            L = .95 if gaya == "guru" else .70
            goy = .10 * sin(4 * T + 2 * a)
            q = np.array([[P(*(u * (1 + .30 * h) + .24 * e * x * (1 + .25 * h) + V(0, .14 - L * h, (goy - .10 * w) * h))) for e in (-1, 0, 1)] for h in np.linspace(0, 1, 5)])
            lembar(m, q, CAT, G["kain"])
        for d in (1, -1):                                                      # selempang mengikuti lengkung dada dan punggung
            _lilit(m, bd, (-.30, 1.03), (.36, .38), .062, (CAT, G["dua"]), d, 13, (.33, .41, .44, .28, .02), .020)
        H = (rig['H'] if rig else rot(v[5] * .15) @ roll(v[4] * .4) @ tilt(np.clip(v[3], -.8, .8) * .45)) @ rot(r.pop("toleh", 0.0)) @ tilt(r.pop("tunduk", 0.0))
        c = P(0, 1.18, .02) + H @ V(0, .36, .05)
        m.rod(P(0, 1.02, 0), c + H @ V(0, -.40, -.02), .13, CAT, G["kulit"], 9)
        sinar, sihir = r.pop("sinar", 0.0), r.pop("sihir", 0.0)
        _kepala(m, c, H, G["kulit"])
        dasar = dict(senyum=-.10, marah=.25, mata=.85) if gaya == "guru" else dict(senyum=.0, marah=.35, mata=1.05)
        wajah(m, c, H, G["muka"], T, **{**dasar, **r})
        if gaya == "guru":
            for i in range(3):                                                 # enam titik di ubun-ubun
                for d in (-1, 1):
                    m.ball(c + H @ V(.08 * d, .50 - .035 * i, .10 + .09 * i), .024, CAT, BATA, n=7, m=5)
            for j in range(7):                                                 # janggut putih panjang
                x = (j - 3) / 3
                a = c + H @ V(.20 * x, -.36 + .05 * x * x, .36 - .06 * abs(x))
                b = c + H @ V(.12 * x + .03 * sin(3 * T + j), -1.02 + .22 * abs(x), .44) + V(0, 0, .04 * sin(2.4 * T))
                e = lerp(a, b, .5) + H @ V(0, 0, .06)
                m.rod(a, e, .070, CAT, UBAN, 7)
                m.rod(e, b, .050 - .008 * abs(x), CAT, UBAN, 7)
                m.rod(a, e, .092, 3, 0, 7)
                m.rod(e, b, .070, 3, 0, 7)
            for d in (-1, 1):                                                  # alis putih menjuntai
                q = [c + H @ V(.08 * d + .26 * d * u, .16 + .05 * sin(3 * u) - .34 * max(0, u - .55), .50 - .16 * u) for u in np.linspace(0, 1, 7)]
                for x, y in zip(q, q[1:]):
                    m.rod(x, y, .034, CAT, UBAN, 6)
            for j in range(17):                                                # tasbih
                a = 2 * pi * j / 17
                bola(m, bd(.33 * sin(a), 1.02 - .22 * (cos(a) > 0) * cos(a), .02 + .33 * cos(a)), V(.062, .062, .062), CAT, D_, .014, COKELAT, 9, 7)
        else:
            cepak(m, c, H, RAMBUT)
            bola(m, c + H @ V(0, .56, -.14), V(.20, .19, .20), CAT, H, .026, RAMBUT, 15, 10)                                                       # cepol
            putar(m, c + H @ V(0, .40, -.10), [.15, .17, .15], [0, .04, .08], CAT, MERAH, H, 1, .016, 13)
            for d in (-1, 1):                                                  # pita cepol dan poni samping
                a = c + H @ V(.06 * d, .44, -.24)
                for j in range(3):
                    b = a + .20 * unit(H @ V(.25 * d + .1 * sin(6 * T + j), -.35, -.8))
                    m.rod(a, b, .040 - .008 * j, CAT, MERAH, 6)
                    a = b
                putar(m, c + H @ V(.36 * d, .18, .30), [.10, .085, .045, .004], [-.05, .10, .26, .40], CAT, RAMBUT, np.column_stack((V(1, 0, 0), H @ unit(V(.12 * d, -1, .10)), np.cross(V(1, 0, 0), H @ unit(V(.12 * d, -1, .10))))), .7, .014, 8)
        if sinar > .02:
            for d in (-1, 1):
                bola(m, c + H @ V(.158 * d, .0, .478), V(.105, .100 * min(1, .3 + sinar), .05), PIJAR if d > 0 else CAT, H, .016, 7 if d > 0 else NAVY, 15, 9)
        tg = []
        if senjata > 0:
            z_ = turun_muka(v[15:18], v[18:21], c, H, .49, 2.3) - v[15:18]
            v = v.copy()
            if np.linalg.norm(v[12:15] - v[15:18]) < .6:
                v[12:15] += z_
            v[15:18] += z_
        for d, q in ((-1, v[12:15]), (1, v[15:18])):
            a = hip + D_ @ V(.38 * d, .90, 0)
            q, siku = _anggota(m, a, jauh_kepala(jauh_kepala(np.array(q, float), hip + D_ @ V(0, .82, 0), .54, a, .56) if d > 0 and senjata > 0 else np.array(q, float), c, .70, a, .56), rig['siku'][d] if rig else V(.55 * d, -.75, -.35), .56, .098, (CAT, G["kain"]), True, (CAT, G["kulit"]) if gaya == "guru" else (CAT, KERTAS))
            u = unit(q - siku)
            if gaya == "guru":                                                 # lengan jubah lebar
                putar(m, lerp(a, siku, .35), [.10, .15, .22, .25, .20], [0, .10, .40, .62, .63], CAT, G["kain"], np.column_stack(_basis(unit(lerp(siku, q, .45) - lerp(a, siku, .35)))), .8, .026, 13)
            m.ball(q, .125, CAT, G["kulit"], n=11, m=8)
            m.ball(q, .150, 3, 0, n=11, m=8)
            tg.append(q)
        if r is not None and senjata >= 0 and gaya == "guru" and sihir > .02:
            pass
        D = unit(np.array(v[18:21], float))
        if senjata > 0:
            D = bebas(tg[1], D, 2.3, 1.7, [(c, .62), (c + H @ V(0, .50, -.12), .26), (hip + D_ @ V(0, .82, 0), .46), (hip + D_ @ V(0, .45, 0), .44), (hip, .44)])
            tongkat(m, tg[1], D, T, sihir=sihir)
        telapak = r.get("telapak")
        return tg[1], D
    return gambar


def _basis(y):
    x = np.cross(y, V(0, 0, 1))
    x = x / max(1e-6, np.linalg.norm(x)) if np.linalg.norm(x) > 1e-3 else V(1, 0, 0)
    return x, y, np.cross(x, y)


KHUSUS["guru"] = badan_shaolin("guru")
KHUSUS["lin"] = badan_shaolin("lin")


# ------------------------------------------------------------ yin-yang
def taiji(m, c, N, r, jenis=0, pecah=0.0, atas=(0, 1, 0), tebal=0.0):
    """Cakram yin-yang menghadap N. jenis 0 perisai, 1 lantai, 2 portal. pecah 0..0,9 = retak."""
    if r < .01:
        return
    N = unit(np.asarray(N, float))
    x = np.cross(np.asarray(atas, float), N)
    x = unit(x) if np.linalg.norm(x) > .05 else V(1, 0, 0)
    y = np.cross(N, x)
    a = np.linspace(0, 2 * pi, 73)
    R = np.array([.001, .25, .5, .75, .92, 1.0])
    q = R[:, None, None] * (np.sin(a)[None, :, None] * x + np.cos(a)[None, :, None] * y) * r + c
    Q = np.stack((R[:, None] * np.sin(a)[None], R[:, None] * np.cos(a)[None], 0 * R[:, None] * a[None]), 2)
    b = np.dot(np.cross(q[2, 0] - q[1, 0], q[1, 1] - q[1, 0]), N) > 0
    n = np.broadcast_to(N, q.shape)
    v = jenis + min(.97, pecah)
    m.add(q if not b else q[:, ::-1], TAIJI, v, n, Q if not b else Q[:, ::-1], False)
    if jenis != 1:
        m.add(q[:, ::-1] if not b else q, TAIJI, v, -n, Q[:, ::-1] if not b else Q, False)
        p = r * (np.sin(a)[:, None] * x + np.cos(a)[:, None] * y) + c
        for i in range(72):
            m.rod(p[i], p[i + 1], .030 * r ** .6, PIJAR, 3, 6)


def pusaran(m, T, c, N, r, n=60, kuat=1.0, benih=3):
    """Butir terang dan gelap mengitari cakram."""
    N = unit(np.asarray(N, float))
    x = np.cross(up, N)
    x = unit(x) if np.linalg.norm(x) > .05 else V(1, 0, 0)
    y = np.cross(N, x)
    q = np.random.default_rng(benih).random((4, n))
    for j in range(n):
        a = 2 * pi * q[0, j] + (1.6 + q[1, j]) * T
        R = r * (1.02 + .22 * q[2, j] * (1 + .3 * sin(3 * T + j)))
        p = c + R * (sin(a) * x + cos(a) * y) + .10 * r * (q[3, j] - .5) * N
        if np.linalg.norm(p - m.eye) > 1.2:
            m.ball(p, .035 * r ** .5 * kuat * (.6 + q[1, j]), PIJAR if j % 2 else CAT, 7 if j % 2 else NAVY, n=6, m=5)


# ------------------------------------------------------------ gunung kuil
def tiang_batu(m, c, r, h, benih=0, pinus_=3, topi=True):
    """Pilar batu menjulang dari laut awan, puncaknya hijau."""
    q = np.random.default_rng(benih).random(8)
    t = np.linspace(0, 1, 13)
    a = np.linspace(0, 2 * pi, 31)
    R = r * (1.25 - .35 * t + .10 * np.sin(9 * t + 6 * q[0]))
    R[-1] = .01
    y = h * t
    y[-1] = h * 1.0
    g = 1 + .10 * np.sin(3 * a + 6 * q[1]) + .06 * np.sin(8 * a + 6 * q[2])
    p = np.stack((R[:, None] * g[None] * np.sin(a), y[:, None] + 0 * a[None], R[:, None] * g[None] * np.cos(a)), 2) + c
    from pejuang import normals
    n = normals(p)
    if n[5, 0] @ V(0, 0, 1) < 0:
        p = p[:, ::-1]
        n = normals(p)
    m.add(p, CAT, ABU, n)
    m.add(p + .12 * n, 3, n=n)
    for j in range(5):                                                         # lapisan batu dan lumut
        w = .15 + .17 * j
        putar(m, c + V(0, h * w, 0), r * np.array([.9, 1.02, .9]) * np.interp(w, t, R / r), [0, .35, .9], CAT, BESI if j % 2 else ABU, eye3, 1, .05, 19)
    if topi:
        bola(m, c + V(0, h, 0), V(r * .98, r * .30, r * .98), CAT, eye3, .10, SAGE, 19, 11)
    for j in range(pinus_):
        b = 2 * pi * j / max(1, pinus_) + 6 * q[3]
        pinus(m, c + V(.5 * r * sin(b), h + .2 * r, .5 * r * cos(b)), 2.2 + 2.0 * q[(4 + j) % 8] + .12 * r, j + benih)


def pinus(m, c, h, benih=0):
    """Pinus gunung: batang miring, tajuk pipih berlapis."""
    q = np.random.default_rng(benih + 50).random(6)
    A = V(.30 * (q[0] - .5), 1, .30 * (q[1] - .5))
    m.rod(c, c + h * A, .055 * h, CAT, COKELAT, 7)
    m.rod(c, c + h * A, .055 * h + .05, 3, 0, 7)
    for j in range(4):
        t = .45 + .19 * j
        w = h * (.42 - .075 * j)
        bola(m, c + h * t * A + V(.35 * w * sin(2.4 * j + 6 * q[2]), 0, .35 * w * cos(2.4 * j + 6 * q[2])), V(w, .30 * w, w), CAT, eye3, .05, HIJAU if j % 2 else SAGE, 13, 8)


def gumpalan(m, c, s, benih=0, T=0.0, warna=(KERTAS, UBAN)):
    """Awan bulat bertumpuk."""
    q = np.random.default_rng(benih).random((3, 7))
    for j in range(7):
        x = (j - 3) / 3
        bola(m, c + s * V(1.5 * x, .25 * (1 - x * x) + .12 * q[0, j], .5 * (q[1, j] - .5)), s * (.62 - .28 * x * x) * V(1.15, .72, 1), CAT, eye3, 0, warna[j % 2], 15, 10)


__all__ = [n for n in dir() if not n.startswith("__")]
