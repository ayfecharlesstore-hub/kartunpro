"""Krall, panglima raksasa cerita ini: janggut karatan berkepang dua, mahkota besi berbentuk benteng, rompi bulu, bahu besi. Tingginya sekitar 10 satuan lalu dikali s.
Rangkanya dari raksasa Rock Paper Scissors, rupanya baru. gaya="jual": celemek dan topi koki kertas."""
from pantau import _kepala, tongkat
from functools import lru_cache
from math import cos, pi, sin

import numpy as np
from benda import *  # noqa: F401,F403
from benda import Cetakan, kotak, tempel
from engine.core import Mesh, V, align, ease, eye3, lerp, normals, roll, rot, tilt, unit, up
from tokoh import *  # noqa: F401,F403
from tokoh import S, bola, putar, tangan_suit
import genggaman as GG

KULIT_K, JANGGUT, JANGGUT2, ANGGUR, BESI_, BESI2, BULU_, BULU2, CELEMEK, KAIN_P, TABAR, PLESTER, ADONAN, BAMBU_ = range(68, 82)
KROM_ = 151


def kapsul(m, a, b, r0, r1, bahan, garis=.07, n=17):
    d = b - a
    L = float(np.linalg.norm(d))
    putar(m, a, [.01, .62 * r0, .92 * r0, r0, r1, .92 * r1, .62 * r1, .01], [-.62 * r0, -.50 * r0, -.25 * r0, .0, L, L + .25 * r1, L + .50 * r1, L + .62 * r1], *bahan, align(d / max(L, 1e-6)), 1.0, garis, n)


def ruas(a, b, tekuk, L):
    d = b - a
    n = np.linalg.norm(d)
    if n > 1.985 * L:
        b = a + d * (1.985 * L / n)
        d, n = b - a, 1.985 * L
    u = d / max(n, 1e-6)
    t = tekuk - u * (tekuk @ u)
    return a + d * .5 + unit(t + 1e-6) * np.sqrt(max(L * L - n * n / 4, 0.0)), b


def godam(m, a, D, sisi, s=1.0, iris=None):
    """Godam Krall: gagang kayu, kepala batu berbentuk menara benteng berikat besi. a = genggaman, D = arah kepala godam. iris: daftar (geser, putaran) per potongan bila sudah terpotong."""
    Q = np.column_stack((unit(np.cross(D, sisi)), D, unit(sisi - D * (sisi @ D))))
    if iris is None:
        tongkat(m, a, D, 0, (1.6 * s, 5.3 * s), gambar=lambda: tempel(m, _godam_utuh(), a, Q, s))
        return
    if callable(iris):                                                         # iris(j, letak potongan) -> (geser, putaran)
        iris = [(*iris(j, a + s * (Q @ V(0, y, 0))), V(0, y, 0)) for j, y in enumerate(PUSAT_IRIS)]
    for sub, (g, R, c) in zip(_godam_iris(), iris):
        tempel(m, sub, a + s * (Q @ c) + g, R @ Q, s)


def _bagian_godam(m, y0, y1, pusat):
    """Bagian godam antara tinggi y0..y1, digambar relatif terhadap pusatnya."""
    o = V(0, -pusat, 0)
    b = lambda a, c: (max(a, y0), min(c, y1))
    a, c = b(-1.5, 4.0)
    if c > a:
        m.rod(o + V(0, a, 0), o + V(0, c, 0), .17, CAT, COKELAT, 13)
        m.rod(o + V(0, a, 0), o + V(0, c, 0), .235, 3, 0, 13)
        for y in (a, c):
            m.box(o + V(0, y, 0), (.24, .02, .24), CAT, 64, eye3)
    if y0 <= -1.5 < y1:
        bola(m, o + V(0, -1.6, 0), .27, CAT, garis=.06, v=BESI_)
    for ya, yb, w, v in ((2.7, 5.3, 1.05, 27), (2.86, 3.16, 1.13, BESI_), (4.62, 4.92, 1.13, BESI_)):
        a, c = b(ya, yb)
        if c - a > .02:
            kotak(m, o + V(0, (a + c) / 2, 0), (2 * w, c - a, 2 * w * .82), CAT, v, eye3, .06)
    if y1 > 5.3:
        for x in (-.76, 0, .76):
            for z in (-.6, .6):
                kotak(m, o + V(x, 5.52, z), (.50, .48, .46), CAT, 27, eye3, .06)


@lru_cache(None)
def _godam_utuh():
    m = Mesh()
    _bagian_godam(m, -9, 9, 0.0)
    return m


IRIS = (-9, .95, 1.9, 2.75, 3.55, 4.45, 9)
PUSAT_IRIS = (-.35, 1.4, 2.3, 3.15, 4.0, 5.0)


@lru_cache(None)
def _godam_iris():
    out = []
    for a, b, c in zip(IRIS, IRIS[1:], PUSAT_IRIS):
        m = Mesh()
        _bagian_godam(m, a, b, c)
        out.append(m)
    return out


def raksasa(m, T, o, yaw=0.0, s=1.1, kanan=None, kiri=None, dunia=True, lean=0.0, bank=0.0, puntir=0.0, toleh=0.0, tunduk=0.0, miring=0.0, buka=0.0, mata=1.0, marah=0.6, sedih=0.0, lirik=(0.0, 0.0), senyum=0.0,
            jari_ka="batu", jari_ki="batu", R_ka=None, R_ki=None, bilah=None, kaki=None, bob=0.0, kedip=1.0, L=2.75, seret=np.zeros(3), gaya="perang", keringat=0.0, dua=0.0, benda=None, iris=None):
    """kanan/kiri = letak pergelangan tangan (dunia, atau lokal bila dunia=False). bilah = arah godam di tangan kanan. Mengembalikan letak dunia."""
    o = np.asarray(o, float)
    A = rot(yaw)
    ke_l = (lambda q: (np.asarray(q, float) - o) @ A / s) if dunia else (lambda q: np.asarray(q, float))
    arah_l = (lambda d: np.asarray(d, float) @ A) if dunia else (lambda d: np.asarray(d, float))
    g = Mesh()
    jual = gaya == "jual"
    hip = V(0, 4.15 + bob, 0)
    B = roll(bank) @ tilt(lean)
    D = B @ rot(puntir)
    P = lambda x, y, z: hip + B @ V(x, y, z)
    Q = lambda x, y, z: hip + D @ V(x, y, z)
    kaki = kaki or [(-.95, 0, .1), (.95, 0, .1)]
    telapak = []
    for d, k in zip((-1, 1), kaki):
        k = np.asarray(k, float)
        lutut, uj = ruas(P(.72 * d, .10, 0), k + V(0, .42, 0), V(.35 * d, .2, 1), 2.12)
        kapsul(g, P(.72 * d, .10, 0), lutut, .74, .62, (CAT, BULU_ if not jual else 77))
        kapsul(g, lutut, uj, .56, .54, (CAT, COKELAT))
        u = unit(uj - lutut)
        putar(g, lerp(lutut, uj, .30), [.55, .72, .76, .60], [0, .05, .34, .42], CAT, BULU2, align(u), 1.0, .06, 23)               # tepi bulu di sepatu bot
        bola(g, k + V(0, .30, .38), V(.58, .40, .94), CAT, eye3, .07, COKELAT, 21, 13)
        bola(g, k + V(0, .30, .98), V(.46, .32, .42), KROM_, eye3, .05, 0, 17, 11)                                                  # ujung besi
        bola(g, k + V(0, .10, .40), V(.62, .13, 1.02), CAT, eye3, .05, ARANG, 21, 9)
        telapak.append((k + V(0, 0, -.35), k + V(0, 0, 1.25)))
    # badan
    putar(g, hip, [.05, 1.10, 1.62, 1.86, 1.84, 1.60], [-.55, -.45, .05, .75, 1.35, 2.0], CAT, ANGGUR, B, .86, .075, 41)
    putar(g, hip, [1.60, 1.78, 1.86, 1.62, 1.00, .10], [1.85, 2.25, 2.75, 3.30, 3.62, 3.70], CAT, ANGGUR, D, .82, .075, 41)
    a_ = np.linspace(.42, 2 * pi - .42, 41)[None]                               # rompi bulu terbuka di depan
    y_ = np.array([.62, 1.2, 2.0, 2.7, 3.25, 3.55])[:, None]
    r_ = np.array([1.98, 1.98, 1.93, 2.0, 1.78, 1.30])[:, None]
    q = np.stack((r_ * np.sin(a_), y_ + .07 * np.sin(9 * a_) * (y_ < .7), .85 * r_ * np.cos(a_)), 2)
    q = np.array([[(P if q[i, j, 1] < 1.9 else Q)(*q[i, j]) for j in range(41)] for i in range(6)])
    n = normals(q, False)
    if (n[2, 20] @ (B @ V(0, 0, -1))) < 0:
        q, n = q[:, ::-1], -n[:, ::-1]
    if not jual:
        g.add(q, CAT, BULU_, n)
        g.add(q + .07 * n, 3, n=n)
        g.add(q[:, ::-1] - .02 * n[:, ::-1], CAT, BULU_, -n[:, ::-1])
        for j in range(13):                                                    # tepi bawah berjumbai
            a = .5 + (2 * pi - 1.0) * j / 12
            bola(g, P(2.0 * sin(a), .60, 1.70 * cos(a)), V(.30, .28, .26), CAT, B, .055, BULU_, 11, 8)
    putar(g, hip, [1.66, 1.93, 1.96, 1.72], [.18, .24, .74, .80], CAT, BESI_ if not jual else ANGGUR, B, .87, .06, 41)
    if not jual:
        kotak(g, P(0, .49, 1.70), (.95, .80, .24), KROM_, 0, B, .06)             # gesper berbentuk menara
        for x in (-.32, 0, .32):
            kotak(g, P(x, .98, 1.70), (.22, .24, .24), KROM_, 0, B, .05)
        for x, y in ((-.75, 2.9), (.75, 2.9)):                                  # tali dada
            for b_ in (0,):
                t = [Q(lerp(x, -.12 * x, u), lerp(3.35, 1.0, u), 1.30 + .42 * sin(pi * min(1, u * 1.1))) for u in np.linspace(0, 1, 7)]
    else:                                                                      # celemek merah muda
        y = np.linspace(-.9, 3.05, 12)[:, None]
        w = np.interp(y, [-.9, .7, 1.6, 3.05], [1.02, 1.05, .92, .52])
        a = np.linspace(-1, 1, 21)[None] * w
        r = np.interp(y, [-.9, .05, .75, 1.35, 2.2, 2.75, 3.05], [2.24, 2.02, 2.04, 2.0, 1.90, 1.98, 1.90]) + .05
        q = np.stack((r * np.sin(a), np.broadcast_to(y, a.shape), .86 * r * np.cos(a)), 2)
        q = np.array([[(P if v[1] < 1.6 else Q)(*v) for v in b] for b in q])
        n = normals(q, False)
        if n[5, 10] @ (B @ V(0, 0, 1)) < 0:
            q, n = q[:, ::-1], -n[:, ::-1]
        g.add(q, CAT, CELEMEK, n)
        g.add(q - .03 * n + .085 * unit(q - q.mean((0, 1))), 3, n=n)
        for d in (-1, 1):
            t = [Q(.62 * d, 3.0, 1.62), Q(.78 * d, 3.45, 1.0), Q(.70 * d, 3.72, .1), Q(.45 * d, 3.6, -.8)]
            for x, y in zip(t, t[1:]):
                kapsul(g, x, y, .12, .12, (CAT, CELEMEK), .045, 9)
        for j, (x, y) in enumerate(((-.02, 1.55),)):                # gambar dumpling di celemek
            _dumpling_lokal(g, P(x + .05, y, 1.80), B @ rot(.0), .34)
    for j in range(15):                                                        # kerah bulu
        a = 2 * pi * j / 15
        r = .56 + .09 * sin(5.1 * j)
        bola(g, Q(1.36 * sin(a), 3.32 + .10 * cos(3 * a) - .16 * cos(a), 1.08 * cos(a)) + D @ (.30 * seret), V(r, r * .80, r * .9), CAT, D, .07, BULU2 if j % 3 else BULU_, 13, 9) if not jual else None
    # lengan
    letak = dict(telapak=telapak)
    # genggaman: kanan/kiri adalah titik di gagangnya bila tangan itu memegang sesuatu
    s_t, r_g = .68, .235
    benda = dict(benda or {})
    if bilah is not None:
        benda["kanan"] = dict(jenis="gagang", D=unit(arah_l(bilah)), r=r_g)
    tujuan = {}
    for d, q, nama in ((-1, kanan, "kanan"), (1, kiri, "kiri")):
        tujuan[nama] = ke_l(q) if q is not None else P(2.6 * d, .6 + .06 * sin(1.7 * T + d), .75)
    pegang = {}

    def _hint(d, c):
        """Arah siku: ke bawah saat tangan rendah, melebar ke samping saat tangan di atas bahu, supaya kepalan tidak tertutup lengannya sendiri."""
        q = ease(-.3, .7, float((c - Q(1.72 * d, 2.92, 0)) @ D[:, 1]) / L)
        return D @ lerp(V(.75 * d, -.75, -.35), V(1.0 * d, -.05, -.25), q)
    for d, nama in ((-1, "kanan"), (1, "kiri")):
        b_ = benda.get(nama)
        if b_ and b_["jenis"] == "gagang":
            D_ = unit(np.asarray(b_["D"], float))
            pegang[nama] = GG.lengan(Q(1.72 * d, 2.92, 0), tujuan[nama], D_, b_.get("r", r_g), s_t, -d, L, _hint(d, tujuan[nama]))
        elif b_:                                                               # benda kecil: dicubit, disangga, atau dengan sumpit
            pegang[nama] = GG.lengan_ke(Q(1.72 * d, 2.92, 0), tujuan[nama], GG.alat_kecil(b_, s_t, (CAT, KULIT_K), -d), L, _hint(d, tujuan[nama])) + (tujuan[nama],)
    if dua and bilah is not None:                                              # tangan kiri ikut memegang gagang; dua 0..1, atau negatif = jarak lain
        D_ = benda["kanan"]["D"]
        jarak = -1.25 if dua > 0 else dua
        (sk, w_, u_, c_), e_ = GG.lengan_kedua(Q(1.72, 2.92, 0), pegang["kanan"][3], D_, r_g, s_t, -1, L, _hint(1, pegang["kanan"][3]), jarak)
        k_ = min(1.0, abs(dua)) if dua > 0 else 1.0
        if k_ > .97:
            pegang["kiri"] = (sk, w_, u_, c_)
            benda["kiri"] = benda["kanan"]
        else:                                                                  # sedang menghampiri gagang
            c2 = lerp(tujuan["kiri"], c_, ease(0, 1, k_))
            pegang["kiri"] = GG.lengan(Q(1.72, 2.92, 0), c2, D_, r_g, s_t, -1, L, _hint(1, pegang["kanan"][3])) + (1 - k_,)
            benda["kiri"] = benda["kanan"]
    for d, j_, R_, nama in ((-1, jari_ka, R_ka, "kanan"), (1, jari_ki, R_ki, "kiri")):
        a = Q(1.72 * d, 2.92, 0)
        b_ = benda.get(nama)
        if nama in pegang:
            siku, uj, u = pegang[nama][:3]
        else:
            siku, uj = ruas(a, tujuan[nama], D @ V(.75 * d, -.75, -.35), L)
            u = unit(uj - siku)
        kapsul(g, a, siku, .72, .60, (CAT, ANGGUR if jual else KULIT_K))
        kapsul(g, siku, uj, .56, .36, (CAT, KULIT_K))
        if jual:
            putar(g, lerp(a, siku, .82), [.60, .72, .72, .60], [0, .04, .34, .40], CAT, ANGGUR, align(unit(siku - a)), 1.0, .05, 23)        # lengan digulung
        else:
            putar(g, uj - 1.45 * u, [.50, .60, .54, .50, .40], [0, .05, .70, 1.12, 1.16], CAT, BESI_, align(u), 1.0, .06, 23)              # pelindung lengan
            for y in (-1.25, -.55):
                putar(g, uj + y * u, [.52, .62, .62, .50], [0, .02, .16, .18], KROM_, 0, align(u), 1.0, .03, 23)
            sh = Q(1.86 * d, 3.02, 0)                                           # bahu besi bersusun
            bola(g, sh, V(.98, .80, .96), CAT, D @ roll(-.35 * d), .075, BESI_, 25, 15)
            bola(g, sh + D @ V(.26 * d, .30, 0), V(.74, .62, .76), KROM_, D @ roll(-.35 * d), .06, 0, 23, 13)
            for j in range(3):
                a_z = (j - 1) * .85
                tanduk(g, sh + D @ V(.66 * d, .72, .55 * sin(a_z)), D @ unit(V(.55 * d, 1, .5 * sin(a_z))), V(0, 0, 0), .62, .19, BESI_, 4, 9, .045)
        letak["siku_" + nama] = siku
        if nama in pegang:
            c_ = pegang[nama][3]
            letak[nama] = c_
            if b_["jenis"] != "gagang":
                w_ = GG.alat_kecil(b_, s_t, (CAT, KULIT_K), -d)
                w_(g, c_ + uj - w_(GG._K0, c_, u), u)                          # bila lengannya tidak sampai, tangannya ikut pergelangan
                continue
            GG.kepal(g, c_, b_["D"], u, b_.get("r", r_g), s_t, (CAT, KULIT_K), -d, longgar=pegang[nama][4] if len(pegang[nama]) > 4 else 0.0)
            letak[nama] = c_
            if nama == "kanan" and bilah is not None:
                Dp = b_["D"]
                sisi = np.cross(Dp, V(0, 0, 1)) if abs(Dp[2]) < .9 else V(1, 0, 0)
                godam(g, c_, Dp, unit(sisi), 1.0, iris)
                letak["genggam"], letak["D"], letak["ujung"] = c_, Dp, c_ + 5 * Dp
            continue
        if R_ is None:
            z = V(0, -1, 0) if abs(u[1]) < .75 else V(0, 0, 1)
            z = unit(z - u * (z @ u))
            R = np.column_stack((np.cross(u, z), u, z))
        else:
            R = A.T @ R_ if dunia else R_
        tangan_suit(g, uj, R, .68, j_, (CAT, KULIT_K), -d * (1 if np.linalg.det(R) > 0 else -1), .065)
        letak[nama] = uj + .66 * R[:, 1]
    # kepala
    H = rot(puntir * .4) @ roll(bank * .5 + miring) @ tilt(lean * .4) @ rot(toleh) @ tilt(tunduk)
    c = Q(0, 3.62, .28) + H @ V(0, 1.12, .25)
    K = lambda x, y, z: c + H @ V(x, y, z)
    _kepala(g, c, H * 2.5, gambar=lambda: bola(g, K(0, .10, 0), V(1.36, 1.26, 1.20), CAT, H, .075, KULIT_K, 41, 27))
    bola(g, K(0, -.50 - .10 * buka, .16), V(1.18, .82, 1.02), CAT, H, .075, KULIT_K, 35, 21)
    for a in np.linspace(pi - .95, pi + .95, 7):                               # rambut di tengkuk
        bola(g, K(1.10 * sin(a), -.42 - .10 * cos(3 * a), .98 * cos(a)), V(.34, .42, .30), CAT, H @ rot(a), .06, JANGGUT2 if int(9 * a) % 2 else JANGGUT, 13, 9)
    if jual:                                                                   # topi koki kertas
        putar(g, K(0, .78, -.05), [1.02, 1.16, 1.14, 1.10], [0, .03, .62, .66], CAT, KERTAS, H, .92, .06, 33)
        for j in range(7):
            a = 2 * pi * j / 7
            bola(g, K(.66 * sin(a), 1.72, .60 * cos(a) - .05) + H @ (.6 * seret), V(.62, .52, .60), CAT, H, .06, KERTAS, 15, 10)
        bola(g, K(0, 1.95, -.05) + H @ (.8 * seret), V(.70, .52, .66), CAT, H, .06, KERTAS, 15, 10)
    else:                                                                      # mahkota besi berbentuk benteng
        putar(g, K(0, .62, -.06), [1.10, 1.27, 1.24, 1.22, .90, .02], [0, .04, .72, .76, .92, 1.0], CAT, BESI_, H, .90, .07, 41)
        putar(g, K(0, .62, -.06), [1.26, 1.33, 1.33, 1.26], [.10, .13, .30, .33], KROM_, 0, H, .90, .04, 41)
        for j in range(8):
            a = 2 * pi * (j + .5) / 8
            kotak(g, K(1.10 * sin(a), 1.62, .99 * cos(a) - .06), (.52, .52, .30), CAT, BESI_, H @ rot(a), .06)
    for d in (-1, 1):
        bola(g, K(1.36 * d, .02, -.10), V(.16, .36, .26), CAT, H @ roll(-.5 * d), .06, KULIT_K, 15, 10)
        e = K(.48 * d, .14, 1.02)
        u_ = (T * .31 + .2) % 1 / .055
        t = mata * (1 if u_ >= 1 or kedip < .5 else .08 + .92 * abs(2 * u_ - 1) ** 1.6)
        bola(g, e, V(.34, .34 * max(.06, min(1.35, t)), .20), CAT, H, .055, PUTIH_, 25, 15)
        pr = .135 * (1 - .35 * max(0, t - 1) / .35)
        bola(g, e + H @ V(.15 * lirik[0], .13 * lirik[1] * t, .175), V(pr, pr * 1.2 * max(.08, min(1.0, t)), .07), CAT, H, 0, TINTA, 15, 10)
        if t > .3:
            bola(g, e + H @ V(.15 * lirik[0] - .05, .13 * lirik[1] * t + .07, .235), .045, CAT, H, 0, KERTAS, 9, 7)
        yb = .54 + .12 * max(0, t - 1) - .13 * marah * (t > .3) + .12 * sedih
        x = np.linspace(.10, .86, 9)                                           # alis tebal: satu gumpal melengkung yang meruncing keluar
        y = yb + .10 + (x - .40) * (.62 * marah - .70 * sedih) - .55 * (x - .48) ** 2
        z = 1.19 * np.sqrt(np.maximum(.05, 1 - (x / 1.36) ** 2 - ((y - .10) / 1.26) ** 2)) + .10
        z = np.maximum(z, np.where(y > .58, 1.08 * np.sqrt(np.maximum(.05, 1 - (x / 1.33) ** 2)) + .06, 0))
        q = np.array([K(*w) for w in zip(d * x, y, z)])
        r = .150 * np.sin(np.linspace(.10, 3.04, 9)) ** .45
        from tetap import juntai
        juntai(g, q, r, CAT, JANGGUT2, .05, 1.0, 15, H @ V(0, 0, 1))
    bola(g, K(0, -.16, 1.26), V(.32, .26, .27), CAT, H, .055, KULIT_K, 21, 13)
    # mulut
    w, y0 = .50 + .10 * abs(senyum), -.62
    x = np.linspace(-1, 1, 13)
    lengkung = lambda u: y0 + .22 * senyum * (u * u - .4) - .10 * sedih * (u * u)
    dpn = lambda u, y: K(w * u, y, .20 + 1.04 * np.sqrt(max(.02, 1 - (w * u / 1.2) ** 2 - ((y + .50 + .10 * buka) / .86) ** 2)) + .05)
    if buka > .06:
        for a_, b_ in zip(x, x[1:]):
            q = np.array([[dpn(a_, lengkung(a_) - .62 * buka * (1 - a_ * a_) - .02), dpn(b_, lengkung(b_) - .62 * buka * (1 - b_ * b_) - .02)], [dpn(a_, lengkung(a_)), dpn(b_, lengkung(b_))]])
            n = np.broadcast_to(H @ V(0, -.1, 1), q.shape)
            g.add(q + .03 * n, CAT, MULUT, n)
        bola(g, dpn(0, y0 - .44 * buka), V(.24, .12 * buka + .02, .06), CAT, H, 0, LIDAH, 13, 8)
        for u_ in np.linspace(-.66, .66, 5):                                    # gigi atas, satu ompong
            if abs(u_ - .33) > .05:
                bola(g, dpn(u_, lengkung(u_) - .05) + H @ V(0, 0, .04), V(.095, .095 * min(1, 3 * buka), .04), CAT, H, .015, KERTAS, 9, 7)
    for a_, b_ in zip(x, x[1:]):
        g.rod(dpn(a_, lengkung(a_)), dpn(b_, lengkung(b_)), .045, 3, 0, 7)
    jb = H @ (1.0 * seret)
    for d in (-1, 1):                                                          # kumis tebal
        for j, (x_, y_, r_) in enumerate(((.20, -.40, .24), (.48, -.44, .22), (.74, -.54, .17), (.93, -.68, .11))):
            bola(g, K(x_ * d, y_ + .05 * buka * (j < 2), 1.20 - .10 * j - .06 * j * j) + .15 * j * jb, V(r_ * 1.1, r_ * .80, r_ * .9), CAT, H @ roll(-.35 * d), .055, JANGGUT, 15, 10)
    turun = .34 * buka
    for j, (a, y_, r_) in enumerate([(a, y, r) for y, r, n, s_ in ((-.62, .34, 6, 1.45), (-1.02, .40, 6, 1.15), (-1.42, .38, 5, .80)) for a in np.linspace(-s_, s_, n)]):         # janggut lebat dari pipi ke dagu
        if y_ > -.9 and abs(a) < .72:
            continue
        w_ = turun * (1 - .5 * abs(a))
        bola(g, K(1.12 * sin(a) * (1 - .10 * (y_ < -1.2)), y_ - w_ + .06 * sin(4 * j), 1.02 * cos(a) + .06) + (.25 + .25 * (y_ < -1.2)) * jb, V(r_, r_ * 1.08, r_ * .85), CAT, H, .06, JANGGUT if (j + j // 6) % 3 else JANGGUT2, 15, 10)
    zk = 1.42 if jual else .92                                                 # penjual: kepangnya jatuh di depan celemek
    for d in (-1, 1):                                                          # dua kepang bercincin besi
        for j in range(4):
            r_ = .30 - .035 * j
            bola(g, K(.46 * d + .05 * d * j, -1.80 - .40 * j - turun, zk + (.10 * j if jual else -.02 * j)) + (.55 + .55 * j) * jb, V(r_, .27, r_), CAT, H, .055, JANGGUT if j % 2 else JANGGUT2, 13, 9)
        putar(g, K(.62 * d, -3.22 - turun, zk + (.36 if jual else -.06)) + 2.3 * jb, [.16, .22, .22, .16], [-.08, -.06, .06, .08], KROM_, 0, H, 1, .035, 15)
        bola(g, K(.64 * d, -3.44 - turun, zk + (.36 if jual else -.07)) + 2.5 * jb, V(.15, .20, .15), CAT, H, .045, JANGGUT, 11, 8)
    if keringat > .02:                                                         # butir keringat gugup
        for d, f in ((-1, 0), (1, .45), (1, .8)):
            u = (T * 1.1 + f) % 1
            bola(g, K((1.0 + .16 * u) * d, .60 - 1.2 * u * u, .82), V(.10, .15, .08) * keringat * min(1, 5 * u) * min(1, 5 * (1 - u)) + 1e-3, 133, H, .02, 0, 11, 8)
    R0 = A
    tempel(m, g, o, R0, s)
    for a, b in telapak:
        m.soles.append((o + s * (R0 @ a), o + s * (R0 @ b)))
    W = lambda q: o + s * (R0 @ q)
    h = {k: W(v) if k != "D" else R0 @ v for k, v in letak.items() if k != "telapak"}
    h.update(kepala=W(c), muka=W(K(0, -.1, 1.3)), H=R0 @ H, dada=W(Q(0, 2.4, 1.4)))
    return h


def _dumpling_lokal(m, c, R, s):
    dumpling(m, c, R, s)


def dumpling(m, c, R=eye3, s=.3, garis=None):
    """Pangsit kukus gemuk berlipit; lipatannya di atas."""
    g = .05 * s if garis is None else garis
    n = 37
    a = np.linspace(0, 2 * pi, n)
    r = np.array([.02, .70, .98, 1.02, .86, .52, .24, .20, .27, .02])
    h = np.array([-.52, -.52, -.38, -.08, .28, .52, .66, .76, .90, .86])
    lip = np.array([0, 0, 0, .02, .07, .13, .18, .16, .22, 0])
    q = np.stack([np.stack((ri * (1 + li * np.cos(9 * a + 1.2 * hi)) * np.sin(a), hi + 0 * a, ri * (1 + li * np.cos(9 * a + 1.2 * hi)) * np.cos(a)), 1) for ri, hi, li in zip(r, h, lip)])
    p = s * q @ R.T + c
    N = normals(p)
    m.add(p, CAT, ADONAN, N, q)
    if g:
        m.add(p + g * N, 3, n=N)


def botol(m, c, D, s=1.0, v=None):
    """Botol saus: c = tengah badan botol (tempat digenggam), D = arah moncong, s = jari-jari badannya."""
    R = align(unit(np.asarray(D, float)))
    putar(m, c, s * np.array([.02, .90, 1.0, 1.0, .92, .44, .40, .02]), s * np.array([-1.7, -1.7, -1.55, 1.0, 1.45, 1.95, 2.05, 2.05]), CAT, MERAH if v is None else v, R, garis=.09 * s, n=27)
    putar(m, c, s * np.array([.50, .52, .46, .12, .10, .02]), s * np.array([1.98, 2.0, 2.30, 2.95, 3.25, 3.27]), CAT, KERTAS, R, garis=.09 * s, n=21)
    putar(m, c, s * np.array([1.0, 1.03, 1.03, 1.0]), s * np.array([-.75, -.70, .50, .55]), CAT, KERTAS, R, garis=0, n=27)
    return c + 3.27 * s * unit(np.asarray(D, float))
