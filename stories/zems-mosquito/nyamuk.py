"""Si nyamuk: kecil, sombong, perutnya menyala merah hangat supaya selalu mudah ditemukan di layar."""
from functools import lru_cache
from math import cos, pi, sin

import numpy as np
from benda import tempel
from engine.core import Mesh, V, align, eye3, lerp, normals, roll, rot, tilt, unit, up
from malam import HANGAT, NY_BADAN, NY_BELANG, SAYAP_
from tokoh import CAT, HITAM, bola

UK = .030                                                                      # satu ukuran di seluruh video, seperti nyamuk sungguhan: lebih kecil dari titik hitam mata Zems (permintaan pengguna 1 Jan 2027)
LETAK_NY = {}                                                                  # letak terakhir, untuk kilau kecil saat jauh dari kamera


def _bilah_sayap(m, R, o, d):
    a = np.linspace(0, 2 * pi, 23)
    t = np.linspace(0, 1, 4)[:, None]
    x, y = .30 * np.sin(a) * (1 + .25 * np.cos(a)), .62 - .62 * np.cos(a)
    q = np.stack((t * x, .62 + t * (y - .62), 0 * t * x), 2)
    p = q * V(d, 1, 1) @ R.T + o
    uv = np.stack((t * np.sin(a), t * np.cos(a), 0 * t * a), 2)
    n = np.broadcast_to(R[:, 2], p.shape)
    m.add(p, SAYAP_, 0, n, uv, False)
    m.add(p[:, ::-1], SAYAP_, 0, -n, uv[:, ::-1], False)
    for i in range(22):
        m.rod(p[-1, i], p[-1, i + 1], .026, CAT, HITAM * 0 + NY_BADAN, 6)


def _badan(m, T, terbang, isi, rasa):
    h = V(0, .10, .42)                                                         # kepala
    bola(m, V(0, .02, 0), V(.25, .25, .30), CAT, tilt(-.1), .034, NY_BADAN, 17, 11)
    bola(m, h, V(.235, .225, .215), CAT, eye3, .034, NY_BADAN, 17, 11)
    for j in range(4):                                                         # perut beruas, belang, ujungnya menyala bila kenyang
        u = (j + .5) / 4
        c = V(0, -.02 - .30 * u * u, -.24 - .74 * u)
        r = (.205 + .10 * sin(pi * min(1, u * 1.05))) * (1 + .30 * isi)
        if j % 2 or j == 3:
            bola(m, c, V(r, r, .17), HANGAT, tilt(.35 * u), .032, .30 + .70 * isi, 15, 9)
        else:
            bola(m, c, V(r, r, .17), CAT, tilt(.35 * u), .032, NY_BELANG, 15, 9)
    bola(m, V(0, -.40, -1.02), V(.07, .07, .12), CAT, tilt(.5), .03, NY_BADAN, 9, 7)
    p = [h + V(0, -.04, .17), h + V(0, -.17, .52), h + V(0, -.34, .86)]        # jarum
    m.rod(p[0], p[1], .040, CAT, NY_BELANG, 8)
    m.rod(p[0], p[1], .066, 3, 0, 8)
    m.rod(p[1], p[2], .024, CAT, NY_BELANG, 8)
    m.rod(p[1], p[2], .048, 3, 0, 8)
    m.ball(p[2], .038, HANGAT, .8, n=8, m=6)
    lirik, mengantuk, marah = rasa.get("lirik", (0, 0)), rasa.get("ngantuk", 0.0), rasa.get("marah", 0.0)
    for d in (-1, 1):
        e = h + V(.150 * d, .115, .120)
        bola(m, e, V(.168, .183, .153), CAT, eye3, .026, 15, 17, 11)
        n = unit(V(-.10 * d + .45 * lirik[0], -.02 + .45 * lirik[1], 1))
        bola(m, e + n * V(.120, .130, .118), V(.062, .074, .052), HITAM, eye3, 0, 0, 11, 7)
        m.ball(e + n * V(.120, .130, .118) + V(-.020, .032, .046), .020, CAT, 15, n=7, m=5)
        L = tilt(-.30 + .62 * mengantuk + .25 * marah) @ roll(d * (.12 - .60 * marah))      # kelopak atas: sombong, setengah mengantuk
        t, s = np.meshgrid(np.linspace(0, 2 * pi, 17), np.linspace(0, .47, 6))
        q = np.stack((.178 * np.sin(s * pi) * np.sin(t), .193 * np.cos(s * pi), .163 * np.sin(s * pi) * np.cos(t)), 2) @ L.T + e
        k = normals(q)
        k = k if k[3, 4] @ (q[3, 4] - e) > 0 else None
        q = q if k is not None else q[:, ::-1]
        m.add(q, CAT, 30, normals(q))
        z = q[-1]
        for x, y in zip(z, z[1:]):
            m.rod(x, y, .016, CAT, HITAM * 0 + 21, 6)
        w = [h + V(.07 * d, .25, .08), h + V(.16 * d, .46 + .02 * sin(9 * T + d), .16), h + V(.30 * d, .56 + .03 * sin(9 * T + d), .24)]      # sungut
        for x, y in zip(w, w[1:]):
            m.rod(x, y, .022, CAT, NY_BADAN, 6)
        m.ball(w[-1], .045, CAT, NY_BELANG, n=8, m=6)
        for j, z in enumerate((.14, -.02, -.16)):                              # kaki
            g = .05 * sin(13 * T + 2 * j + d) * terbang
            s0 = V(.15 * d, -.12, z)
            lt = V((.46 + .04 * j) * d, lerp(.10, -.06, terbang) + g, z + (.20, -.02, -.24)[j])
            kk = V((.60 + .05 * j) * d * lerp(1, .78, terbang), lerp(-.46, -.56, terbang) + g, z + (.34, -.04, -.42)[j] - .16 * terbang)
            for x, y in ((s0, lt), (lt, kk)):
                m.rod(x, y, .026, CAT, NY_BADAN, 6)
                m.rod(x, y, .046, 3, 0, 6)
            m.ball(lt, .030, CAT, NY_BELANG, n=7, m=5)
            m.ball(kk, .036, CAT, NY_BELANG, n=7, m=5)


def nyamuk(m, T, p, R=eye3, terbang=1.0, isi=.35, s=UK, rasa=None, kepak=1.0):
    """p = pusat badan; R kolom z = arah hadap; terbang 0 = hinggap (telapak .46 s di bawah pusat)."""
    LETAK_NY["p"], LETAK_NY["shot"] = np.asarray(p, float), m.shot
    q = Mesh()
    q.eye, q.uniforms, q.air, q.materials = m.eye, m.uniforms, None, m.materials
    _badan(q, T, terbang, isi, rasa or {})
    a = (.55 + .75 * sin(2 * pi * 12.3 * T)) * kepak * terbang + .18 * (1 - terbang)
    for d in (-1, 1):
        W = tilt(-.95 - .35 * (1 - terbang)) @ roll(-d * (.45 + a))
        _bilah_sayap(q, W, V(.10 * d, .22, -.02), d)
    tempel(m, q, np.asarray(p, float), R, s)
    d = np.linalg.norm(np.asarray(m.eye, float) - p)                           # dari jauh tubuhnya terlalu kecil: yang tampak titik cahayanya
    LETAK_NY["jauh"] = float(np.clip((d - 2.6) / 1.6, 0, 1)) * (1 if terbang > .5 else 0)
    if LETAK_NY["jauh"] > 0:
        m.ball(np.asarray(p, float), .0040 * d * LETAK_NY["jauh"], HANGAT, 1.0, n=9, m=7)


def hadap_(v, tegak=.55):
    """Kerangka terbang menurut kecepatan; badannya tidak pernah terlalu menukik."""
    v = np.asarray(v, float)
    z = unit(V(v[0], tegak * v[1], v[2]) + V(0, 0, 1e-4))
    x = unit(np.cross(up, z) + 1e-6)
    return np.column_stack((x, np.cross(z, x), z))


def jejak(m, f, T, lama=.50, r=.050, n=16, mulai=-1e9, kuat=1.0):
    """Ekor cahaya hangat di belakang nyamuk; f(T) = letaknya."""
    t = [max(mulai, T - lama * j / n) for j in range(n + 1)]
    q = [np.asarray(f(x), float) for x in t]
    eye = np.asarray(m.eye, float)
    for j, (a, b) in enumerate(zip(q, q[1:])):
        if np.linalg.norm(a - b) > 1e-4:
            u = 1 - j / n
            r = float(np.clip(.0030 * np.linalg.norm(a - eye), .0022, .22))     # garis tipis yang tebalnya di layar selalu sama
            m.rod(a, b, r * u ** .8 * kuat, HANGAT, .62 + .38 * u, 6)
            m.ball(b, r * (u - 1 / n if u > 1 / n else 0) ** .8 * kuat + 1e-4, HANGAT, .62 + .38 * u, n=6, m=5)
