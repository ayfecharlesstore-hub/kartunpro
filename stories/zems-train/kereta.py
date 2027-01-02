"""Kereta listrik krem merah. Titik nol: tengah gerbong di atas rel, maju ke +z; atapnya datar di y = YA."""
from functools import lru_cache

import numpy as np
import desa
from benda import kotak
from engine.core import V, eye3, rot
from kota import KERETA, NYALA_K
from potong import Bentuk, tabur
from tokoh import CAT, bola, putar

PG, LG_, YA = 24.0, 2.85, 6.6                                                  # panjang gerbong, setengah lebar, tinggi atap
JG = PG + 1.3                                                                  # jarak antargerbong


def _pelat(m, a, b, c, v, uv, nx=2):
    """Bidang a + s*b + t*c dengan Q = uv(titik)."""
    p = np.array([[a + s * b + t * c for s in np.linspace(0, 1, nx)] for t in (0, 1)], float)
    n = np.cross(b, c)
    n = n / np.linalg.norm(n)
    m.add(p, KERETA, v, np.broadcast_to(n, p.shape), np.array([[uv(x) for x in r] for r in p]))


@lru_cache(None)
def gerbong(muka=0):
    """muka 1 = lokomotif berkaca depan, 2 = tanpa alat atap."""
    def g(m):
        h, L = PG / 2, LG_
        for s in (-1, 1):
            a = V(s * L, .9, -h if s < 0 else h)
            _pelat(m, a, V(0, 0, PG if s < 0 else -PG), V(0, 5.2, 0), 0, lambda p: V(p[2] + 12, p[1] - .9 + (.0), 0))
        a = np.linspace(-1, 1, 11)                                             # atap dengan tepi membulat
        x = np.sign(a) * np.where(np.abs(a) < .8, np.abs(a) / .8 * (L - .5), L - .5 + .5 * np.sin((np.abs(a) - .8) / .2 * np.pi / 2))
        y = np.where(np.abs(a) < .8, YA, 6.1 + .5 * np.cos((np.abs(a) - .8) / .2 * np.pi / 2))
        p = np.array([[V(u, w, z) for u, w in zip(x, y)] for z in (-h, h)])[::-1]
        n = np.array([[V(0, 1, 0) if abs(q) < .79 else V(np.sign(q) * (abs(q) - .8) / .2, 1.05 - (abs(q) - .8) / .2, 0) for q in a]] * 2)
        n = n / np.linalg.norm(n, axis=2, keepdims=True)
        m.add(p, KERETA, 1, n, np.stack((p[..., 2] + 12, p[..., 1], p[..., 0]), 2))
        for s in (-1, 1):
            _pelat(m, V(-s * L, .9, s * h), V(2 * s * L, 0, 0), V(0, 5.45, 0), 2, lambda p: V(p[0], p[1] - .9, 0))
        m.box(V(0, 3.62, 0), (2 * L + .16, 5.62, PG + .16), 3, 0, eye3)        # garis tepi
        m.box(V(0, YA - .1, 0), (2 * L - .9, .42, PG + .16), 3, 0, eye3)
        kotak(m, V(0, .62, 0), (4.6, .7, PG - 1.5), CAT, 21, eye3, .05)
        for z in (-8.6, -6.4, 6.4, 8.6):                                       # roda
            for s in (-1, 1):
                putar(m, V(s * 1.45, .74, z), [.02, .60, .60, .02], [-.12, -.12, .12, .12], CAT, 82, np.column_stack((V(0, 1, 0), V(1, 0, 0), V(0, 0, 1))), garis=.05, n=17)
        kotak(m, V(0, 3.0, -h - .6), (3.4, 4.4, 1.4), CAT, 11, eye3, .06)        # sambungan
        if muka == 0:
            for z in (-9.3, 9.3):
                kotak(m, V(0, YA + .22, z), (2.2, .5, 1.5), CAT, 82, eye3, .06)
                for i in range(3):
                    kotak(m, V(0, YA + .49, z - .45 + .45 * i), (1.8, .06, .16), CAT, 12, eye3, 0)
        if muka == 1:
            kotak(m, V(0, 4.1, h + .08), (4.4, 1.9, .2), CAT, 24, eye3, .10)
            for x, w in ((-1.5, .34), (-1.0, .12), (.7, .34), (1.2, .12)):
                q = np.array([[V(x - .30, 3.2, h + .19), V(x - .30 + w, 3.2, h + .19)], [V(x + .30, 5.0, h + .19), V(x + .30 + w, 5.0, h + .19)]])
                m.add(q, CAT, 89, np.broadcast_to(V(0, 0, 1), q.shape))
            kotak(m, V(0, 4.1, h + .2), (.16, 1.9, .1), CAT, 21, eye3, 0)
            for s in (-1, 1):
                bola(m, V(s * 1.9, 1.95, h + .12), V(.42, .42, .16), NYALA_K, eye3, .07, 0, 15, 9)
            kotak(m, V(0, 1.1, h + .2), (4.9, .6, .5), CAT, 21, eye3, .06)
    return Bentuk(g)


def papan(m, c, kata, tinggi=1.0, R=eye3, menyala=True):
    """Papan tujuan: huruf terang di atas hitam."""
    zc, hz, hy = desa.letak(kata)
    w = tinggi * (hz * 2048) / (hy * 180)
    kotak(m, c, (w + .30, tinggi + .22, .20), CAT, 21, R, .07)
    q = np.array([[[sx * w / 2, sy * tinggi / 2, .125] for sx in (-1, 1)] for sy in (-1, 1)])
    uv = np.array([[[0, sy * hy + .033, zc + sx * hz] for sx in (-1, 1)] for sy in (-1, 1)])
    m.add(q @ R.T + c, 37, uv=uv, n=np.broadcast_to(R @ V(0, 0, 1), q.shape))
    return w


def kereta(m, o, n=7, kata="NOT IN SERVICE", depan=True, lewat=()):
    """Rangkaian n gerbong; o = letak pusat gerbong ke-0 (paling depan). Gerbong i berada di o - i*JG."""
    o = np.asarray(o, float)
    c = np.array([o - V(0, 0, i * JG) for i in range(n)])
    i = np.array([j for j in range(1, n) if j not in lewat], int)
    polos = [j for j in i if j in (2, 3, 4)]
    biasa = [j for j in i if j not in (2, 3, 4)]
    for k, q in ((1, [0]), (2, polos), (0, biasa)):
        if len(q):
            tabur(m, gerbong(k), c[q], eye3)
    if depan:
        papan(m, o + V(0, 5.72, PG / 2 + .18), kata, .84)
    for j in i[:4]:
        for s in (-1, 1):
            papan(m, c[j] + V(s * (LG_ + .10), 5.55, 0), kata, .80, rot(s * np.pi / 2))


__all__ = ["kereta", "gerbong", "papan", "PG", "LG_", "YA", "JG"]
