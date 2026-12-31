"""Raja Iblis: bayangan bersendi berzirah, bermahkota api, berjubah compang-camping, dengan pedang raksasa. Memakai sikap yang sama dengan petarung lain, lalu dibesarkan."""
from math import cos, pi, sin

import numpy as np
from oni import *  # noqa: F401,F403
from oni import BESI_ONI
from ninja import (ARANG, BATA, BESI, CAT, EMAS, HITAM, KREM, MERAH, NAVY, PIJAR, V, bola, ease, eye3, lerp, nyala, putar, roll, rot, segi, tanduk, tilt, unit)
from pejuang import KHUSUS, _anggota, _arah

SIMPAN = {}                                                                    # letak tangan, kepala, jantung pada gambar terakhir (koordinat badan)
G_ = 5.0                                                                       # besi_oni versi bayangan: hitam, tepi membara


def lembar(m, q, bahan, v):
    """Kain dua sisi dari kisi titik (baris, kolom, 3)."""
    q = np.asarray(q, float)
    a, b = np.gradient(q, axis=0), np.gradient(q, axis=1)
    n = np.cross(a, b)
    n = n / np.maximum(1e-9, np.linalg.norm(n, axis=2, keepdims=True))
    m.add(q - .014 * n, bahan, v, -n, None, False)
    m.add((q + .014 * n)[:, ::-1], bahan, v, n[:, ::-1], None, False)


def jari(m, a, u, z, s=1.0, jepit=0.0, genggam=.0, sisi=1, hilang=0.0):
    """Tangan bercakar lima jari. jepit 1 = telunjuk dan jari tengah lurus, yang lain terlipat."""
    x = np.cross(u, z)
    x = x / max(1e-6, np.linalg.norm(x))
    bola(m, a + .05 * s * u, V(.20, .17, .22) * s, BESI_ONI, np.column_stack((x, z, np.cross(x, z))), .035 * s, G_, 15, 10)
    for j in range(4):
        lipat = lerp(genggam, 0.05 if j in (0, 1) else 1.0, jepit)
        b = a + .16 * s * u + (.115 * (j - 1.5) * s) * sisi * x
        rapat = -.115 * s * sisi * x * (j - .5) * .55 * jepit if j < 2 else 0
        d1 = unit(u * cos(1.1 * lipat) + z * sin(1.1 * lipat))
        d2 = unit(u * cos(2.4 * lipat) + z * sin(2.4 * lipat))
        c = b + .24 * s * d1 + rapat
        e = c + .17 * s * d2
        if jepit > .5 and j in (0, 1):
            SIMPAN.setdefault('patah', [0, 0])[j] = np.array((b, c, e, e + .19 * s * d2))
        if hilang > .01 and j in (0, 1):                                       # dua jari yang patah dan tumbuh kembali
            p = 1 - hilang
            c = b + .24 * s * d1 * min(1.0, max(.32, p / .6))
            m.rod(b, c, .062 * s, BESI_ONI, G_, 8)
            m.rod(b, c, .085 * s, 3, 0, 8)
            if p > .62:
                w = (p - .6) / .4
                e = c + .17 * s * d2 * w
                m.rod(c, e, .054 * s, BESI_ONI, G_, 8)
                m.rod(c, e, .076 * s, 3, 0, 8)
                tanduk(m, e, d2, V(0, 0, 0), .19 * s * w, .050 * s, KREM, 4, 7, .012 * s)
            else:
                e = c
            bola(m, e + .01 * s * d1, V(.066, .066, .066) * s, PIJAR, garis=0, v=0, n=9, b=7)
            continue
        m.rod(b, c, .062 * s, BESI_ONI, G_, 8)
        m.rod(c, e, .054 * s, BESI_ONI, G_, 8)
        m.rod(b, c, .085 * s, 3, 0, 8)
        m.rod(c, e, .076 * s, 3, 0, 8)
        tanduk(m, e, d2, V(0, 0, 0), .19 * s, .050 * s, KREM, 4, 7, .012 * s)
    b = a - .13 * s * sisi * x + .04 * s * u
    d = unit(-.7 * sisi * x + .6 * u + .5 * z)
    m.rod(b, b + .22 * s * d, .064 * s, BESI_ONI, G_, 8)
    m.rod(b, b + .22 * s * d, .088 * s, 3, 0, 8)
    tanduk(m, b + .22 * s * d, unit(d + .5 * u), V(0, 0, 0), .18 * s, .050 * s, KREM, 4, 7, .012 * s)


def pedang_raja(m, a, D, T, L=3.1, api=1.0):
    """Bilah hitam bergerigi dengan urat lava."""
    s = np.cross(D, V(.20, .15, 1))
    s = s / max(1e-6, np.linalg.norm(s))
    z = np.cross(D, s)
    m.rod(a - .55 * D, a + .22 * D, .060, CAT, ARANG, 9)
    m.rod(a - .55 * D, a + .22 * D, .085, 3, 0, 9)
    bola(m, a - .60 * D, V(.10, .10, .10), PIJAR, garis=.02, v=0, n=11, b=8)
    for d in (-1, 1):
        tanduk(m, a + .24 * D, unit(d * s + .25 * D), .25 * D, .52, .10, BATA, 6, 8, .022)
    n = 13
    t = np.linspace(0, 1, n)
    w = .20 * (1 + .25 * np.sin(pi * t)) * np.where(t > .82, (1 - t) / .18, 1) + .004
    g = .05 * (np.arange(n) % 2) * (t < .85)
    k = a + (.24 + (L - .24) * t)[:, None] * D
    for d in (-1, 1):
        tepi = k + d * (w + g)[:, None] * s
        for f in (-1, 1):
            q = np.stack((k + .045 * f * z, tepi), 1)
            nn = np.broadcast_to(unit(f * z + .35 * d * s), q.shape)
            arah = np.dot(np.cross(q[1, 0] - q[0, 0], q[0, 1] - q[0, 0]), f * z) > 0
            m.add(q[:, ::-1] if arah else q, BESI_ONI, G_, nn, None, False)
        for x, y in zip(tepi, tepi[1:]):
            m.rod(x, y, .030, PIJAR, 0, 6)
            m.rod(x + .03 * d * s, y + .03 * d * s, .034, 3, 0, 6)
    for x, y in zip(k[:-1:2], k[2::2]):
        for f in (-1, 1):
            m.rod(x + .05 * f * z + .03 * s * sin(3 * x[1]), y + .05 * f * z, .022, PIJAR, 3, 5)
    if api > .05:
        for j in range(9):
            u = .5 + (L - .8) * j / 8
            nyala(m, a + u * D, (.26 + .06 * sin(11 * T + 2 * j)) * api, T, j, condong=tuple(-.4 * D + V(0, .3, 0)), warna=0)


def kepala_raja(m, c, H, T, r):
    P = lambda x, y, z: c + H @ V(x, y, z)
    bola(m, P(0, .02, 0), V(.42, .50, .43), BESI_ONI, H, .034, G_, 29, 19)
    buka = r.get("buka", 0.0)
    bola(m, P(0, -.30 - .10 * buka, .12), V(.30, .24, .33), BESI_ONI, H, .034, G_, 23, 15)
    for d in (-1, 1):                                                          # pelat pipi, tanduk lebar, mahkota duri
        tanduk(m, P(.34 * d, -.20, .10), H @ unit(V(.55 * d, -.75, .35)), H @ V(0, .2, .2), .46, .13, ARANG, 6, 8, .022)
        if d > 0 and r.get("potong", 0.0) > .5:                                # tanduk kanan terpotong: tunggul dengan inti bara
            u_ = H @ unit(V(1.0, .62, .02))
            m.rod(P(.28, .32, .04), P(.28, .32, .04) + .30 * u_, .145, CAT, BATA, 13)
            m.rod(P(.28, .32, .04), P(.28, .32, .04) + .31 * u_, .105, PIJAR, 0, 11)
        else:
            tanduk(m, P(.28 * d, .32, .04), H @ unit(V(1.0 * d, .62, .02)), H @ V(-.50 * d, .95, 0), 1.12, .150, BATA, 13, 12, .026)
        for x, L in ((.13, .78), (.30, .56)) if r.get("mahkota", 1.0) > .5 else ():
            tanduk(m, P(x * d, .42, .12 - .3 * x), H @ unit(V(.55 * d * x / .3, 1, .08)), V(0, 0, 0), L, .085, ARANG, 7, 9, .020)
        t = r.get("mata", 1.0)
        if t > .02:                                                            # mata sipit yang menyala
            for w, k, v in ((1.0, 0, 0), (.62, .035, 7)):
                bola(m, P(.185 * d, .05, .375 + k), V(.135 * w, .058 * w * min(1.3, t), .05), PIJAR, H @ roll(.38 * d), .016 if not k else 0, v, 17, 9)
    if r.get("mahkota", 1.0) > .5:
        tanduk(m, P(0, .45, .16), H @ V(0, 1, .1), V(0, 0, 0), 1.0, .095, BATA, 7, 9, .020)
    x = np.linspace(-1, 1, 10)                                                 # mulut: celah bara bergerigi
    atas = [P(.23 * w, -.21 + .05 * w * w, .425 - .10 * w * w) for w in x]
    bawah = [P(.22 * w, -.235 - .20 * buka * (1 - w * w) + .05 * w * w, .425 - .10 * w * w) for w in x]
    for a, b, a2, b2 in zip(atas, bawah, atas[1:], bawah[1:]):
        L = .5 * float(np.linalg.norm(a - b))
        m.rod(.5 * (a + b), .5 * (a2 + b2), L + .028, HITAM, 0, 7)
        m.rod(.5 * (a + b) + H @ V(0, 0, .03), .5 * (a2 + b2) + H @ V(0, 0, .03), L + .008, PIJAR, 0, 7)
    if buka > .08:
        for a, b in zip(atas[1:-1], bawah[1:-1]):
            m.rod(a + H @ V(0, 0, .045), lerp(a, b, .42) + H @ V(0, 0, .045), .022, HITAM, 0, 5)
    for j in range(15):                                                        # rambut api
        a = 2 * pi * j / 15
        if cos(a) > .75:
            continue
        nyala(m, P(.36 * sin(a), .30 + .08 * sin(2 * j), .34 * cos(a) - .05), (.36 + .10 * sin(9 * T + 2 * j)) * r.get("api", 1.0), T, j, condong=tuple(H @ V(.4 * sin(a), .3, -.8)), warna=0)


def badan_raja(m, v, T, senjata=1.0, r=None):
    """senjata 0 = kosong, 1 = pedang di tangan kanan. r: buka, mata, jepit (tangan kiri), toleh, tunduk, kibar."""
    r = r or {}
    g, B_ = .042, (BESI_ONI, G_)
    hip = np.array(v[0:3], float) + V(0, .16, 0)
    B = rot(v[5] * .45) @ roll(v[4]) @ tilt(v[3])
    D_ = B @ rot(v[5] * .55)
    P = lambda x, y, z: hip + B @ V(x, y, z)
    bd = lambda x, y, z: hip + D_ @ V(x, y, z)
    for d, q in ((-1, v[6:9]), (1, v[9:12])):
        q, lutut = _anggota(m, P(.24 * d, 0, 0), np.array(q, float) * V(1.15, 1, 1) + V(.05 * d, .14, 0), V(.40 * d, .25, 1.0), .80, .185, B_, g)
        t = lerp(lutut, q, .5)
        a = unit(q - lutut)
        putar(m, lutut, [.02, .24, .27, .22, .26, .02], [-.12, -.08, .05, .40, .62, .63], CAT, ARANG, _arah(a), 1.0, .026, 13)                  # pelindung kaki
        tanduk(m, lutut + V(0, .02, .20), unit(V(.15 * d, .55, .9)), V(0, .5, 0), .42, .11, BATA, 6, 8, .020)
        bola(m, q + V(0, -.05, .12), V(.17, .11, .33), CAT, eye3, g, ARANG, 13, 9)
        for j in (-1, 0, 1):
            tanduk(m, q + V(.09 * j, -.06, .40), unit(V(.2 * j, .1, 1)), V(0, -.4, 0), .17, .046, KREM, 4, 7, .010)
    putar(m, hip, [.02, .40, .44, .42, .36], [-.16, -.10, .16, .34, .46], *B_, B, .82, g, 21)
    putar(m, hip, [.36, .42, .60, .62, .40, .02], [.40, .56, .92, 1.18, 1.36, 1.38], *B_, D_, .72, g, 25)
    for d in (-1, 1):
        bola(m, bd(.24 * d, .98, .33), V(.28, .24, .15), CAT, D_, .028, ARANG, 17, 11)                                                             # pelat dada
        m.rod(bd(.05 * d, 1.18, .42), bd(.42 * d, 1.08, .36), .026, PIJAR, 0, 6)
        m.rod(bd(.05 * d, .80, .45), bd(.40 * d, .90, .38), .026, PIJAR, 0, 6)
        for j in range(3):
            bola(m, bd(.12 * d, .66 - .15 * j, .36 - .02 * j), V(.115, .070, .06), *((BESI_ONI,)), D_, 0, G_, 11, 7)
        bola(m, bd(.68 * d, 1.22, -.02), V(.36, .30, .34), CAT, D_ @ roll(-.35 * d), .034, ARANG, 19, 12)                                           # pundak berduri
        putar(m, bd(.68 * d, 1.22, -.02), [.40, .43, .40], [-.12, -.07, -.02], CAT, EMAS, D_ @ roll(-.35 * d), .95, .018, 19)
        for j in range(3):
            tanduk(m, bd((.56 + .20 * j) * d, 1.48 - .09 * j, -.02), D_ @ unit(V((.15 + .30 * j) * d, 1, -.12)), D_ @ V(.1 * d, 0, 0), .62 - .10 * j, .095, BATA, 7, 9, .020)
    bola(m, bd(0, .98, .46), V(.10, .12, .05), PIJAR, D_, .022, 0, 13, 9)                                                                          # jantung bara
    bola(m, bd(0, .98, .50), V(.055, .07, .04), PIJAR, D_, 0, 7, 11, 7)
    putar(m, hip, [.46, .50, .46], [.04, .13, .24], CAT, EMAS, B, .86, .024, 21)
    for j in range(8):                                                         # rok zirah
        a = 2 * pi * (j + .5) / 8
        u = V(.47 * sin(a), 0, .41 * cos(a))
        L = .62 + .10 * (j % 2)
        x = V(cos(a), 0, -sin(a))
        q = np.array([[P(*(u * (1 + .34 * h) + .19 * w * x * (1 - .10 * h) + V(0, .12 - L * h, 0))) for w in (-1, 0, 1)] for h in np.linspace(0, 1, 4)])
        lembar(m, q, CAT, ARANG if j % 2 else BATA)
        m.rod(q[-1, 0], q[-1, 2], .024, CAT, EMAS, 5)
    # jubah besar compang-camping dari pundak
    k = r.get("kibar", .35)
    nb, nk = 9, 13
    w, h = np.meshgrid(np.linspace(-1, 1, nk), np.linspace(0, 1, nb))
    ujung = 1 - .10 * (np.arange(nk) % 2) - .10 * np.sin(2.3 * np.arange(nk)) ** 2
    q = np.zeros((nb, nk, 3))
    for i in range(nb):
        for j in range(nk):
            u, z = w[i, j], h[i, j] * ujung[j]
            ayun = sin(3.4 * T - 4.0 * z + 1.7 * u)
            o = bd(.66 * u, 1.34 - .10 * u * u, -.30 - .10 * (1 - u * u))
            q[i, j] = o + B @ V(.55 * u * z, 0, 0) + V(0, -2.55 * z * (1 - .55 * k), 0) + rot(v[5]) @ V(.10 * ayun * z, .22 * k * ayun * z, -.35 * z - 2.1 * k * z ** 1.3)
    lembar(m, q, CAT, MERAH if r.get("jubah_terang") else BATA)
    H = rot(v[5] * .15) @ roll(v[4] * .4) @ tilt(float(np.clip(v[3], -.8, .8)) * .45) @ rot(r.get("toleh", 0.0)) @ tilt(r.get("tunduk", 0.0))
    c = P(0, 1.52, .10) + H @ V(0, .40, .06)
    m.rod(P(0, 1.26, .0), c, .20, *B_, 11)
    kepala_raja(m, c, H, T, r)
    tg = []
    for d, q in ((-1, v[12:15]), (1, v[15:18])):
        a = hip + D_ @ V(.62 * d, 1.14, 0)
        q = np.array(q, float) + V(0, .14, 0)
        q, siku = _anggota(m, a, a + (q - V(.38 * d, 2.22, 0)) * 1.20, V(.70 * d, -.60, -.35), .74, .150, B_, g)
        u = unit(q - siku)
        putar(m, lerp(siku, q, .25), [.02, .19, .23, .20, .02], [-.02, 0, .12, .44, .46], CAT, ARANG, _arah(u), 1.0, .024, 13)
        tanduk(m, lerp(siku, q, .30), unit(V(.8 * d, .2, -.5) - .5 * u), V(0, 0, 0), .36, .075, BATA, 6, 8, .018)
        z = D_ @ V(0, -.45, .9) if d < 0 else D_ @ V(0, 0, 1)
        z = unit(z - u * (z @ u) + 1e-6)
        jp = r.get("jepit", 0.0) if d < 0 else 0.0
        if r.get("hancur", 0) > .5:                                              # kedua tangan sudah hancur: tinggal pangkal yang membara
            bola(m, q - .02 * u, V(.17, .17, .17), PIJAR, garis=.03, v=0, n=13, b=9)
            bola(m, q + .05 * u, V(.11, .11, .11), PIJAR, garis=0, v=7, n=11, b=7)
        else:
            jari(m, q, u, z, 1.0, jp, .85 if d > 0 and senjata > 0 else r.get("genggam", .25), d, r.get("hilang", 0.0) if d < 0 else 0.0)
        tg.append(q + .10 * u)
        SIMPAN['jari' if d < 0 else 'jari_'] = q + .60 * u
        SIMPAN['pundak' if d < 0 else 'pundak_'], SIMPAN['siku' if d < 0 else 'siku_'] = a, siku
    SIMPAN.update(kiri=tg[0], kanan=tg[1], kepala=c, H=H, jantung=bd(0, .98, .46), bahu_=bd(.68, 1.22, -.02), dada=D_)
    a, D = tg[1], unit(np.array(v[18:21], float))
    if senjata > 0:
        pedang_raja(m, a, D, T, api=r.get("api_pedang", 1.0))
    return a, D


def raja_(m, T, o, yaw, v, senjata=0.0, r=None, s=10.0):
    """Gambar Raja Iblis dan kembalikan letak dunia: kiri, kanan, kepala, jantung, depan, D."""
    from pejuang import sosok
    o, a, D = sosok(m, T, "raja", o, yaw, v, s, 0, 0, senjata, r or {})
    Q, c = rot(yaw), V(0, 1.35, 0)
    w = {k: o + s * (Q @ (SIMPAN[k] - c) + c) for k in ("kiri", "kanan", "kepala", "jantung", "jari", "siku", "siku_", "pundak", "pundak_", "bahu_", "jari_")}
    if 'patah' in SIMPAN and np.ndim(SIMPAN['patah'][1]):
        w['patah'] = [o + s * ((q - c) @ Q.T + c) for q in SIMPAN['patah']]
    return dict(w, dada=Q @ SIMPAN["dada"], D=D, depan=Q @ SIMPAN["H"] @ V(0, 0, 1), H=Q @ SIMPAN["H"])


KHUSUS["raja"] = badan_raja
__all__ = [n for n in dir() if not n.startswith("__")]
