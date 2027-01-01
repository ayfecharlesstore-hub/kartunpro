"""Gurun merah saat matahari terbenam: pasir beriak, pilar batu raksasa yang bisa dibelah dan rebah, jurang yang membuka, dan langit senja."""
from functools import lru_cache
from math import cos, pi, sin

import engine.renderer as ER
import moderngl as gl
import numpy as np
from benda import kotak, tempel  # noqa: F401
from engine.core import Mesh, V, align, ease, eye3, lerp, normals, roll, rot, roundmesh, tilt, unit, up
from potong import Bentuk, iris, putaran, tabur
from tokoh import CAT, HITAM, S, bola, putar

LANGIT_G, PASIR_G, BATU_P, POTONG_P, BY_BADAN, BY_TEPI, BY_TERANG, UNGU_C, JURANG_P, MATA_R = range(300, 310)
ARAH_MATAHARI = unit(V(.42, .30, .86))
BAYANG_ARAH = unit(V(-.42, 0, -.86))                                           # arah jatuhnya bayangan di pasir
PILAR_ADA = {}                                                                 # nama bidikan -> fungsi(mesh) yang menggambar pilar untuk peta bayangan


# ------------------------------------------------------------ tambalan mesin: cahaya wajah rata, bayangan pilar, dan tokoh tanpa bayangan
if not hasattr(ER, "_code_asli"):
    ER._code_asli = ER._code

    def _code(path):
        s = ER._code_asli(path)
        ganti = ()
        if path == "model.frag":
            ganti = (("vec3 shadowTint=mix(vec3(.368,.364,.562),vec3(.432,.302,.459),dawn)", "vec3 shadowTint=mix(vec3(.84,.74,.80),vec3(.80,.66,.74),dawn)"), ("mix(vec3(1.),vec3(.698,.682,.831),band)", "mix(vec3(1.),vec3(.88,.82,.90),band)"),
                     ("shadow(shade,solar*vec4(P,1.),.00041,.00063)", "shadow(shade,solar*vec4(P+n*.10,1.),.00050,.00110)"), ("(k==20||k==31||k==44||k==68)&&n.y>.56", "(k==20||k==31||k==44||k==68||k==301)&&n.y>.56"))
        for a, b in ganti:
            assert a in s, a
            s = s.replace(a, b)
        return s
    ER._code = _code
    _pilih = ER.Renderer._select

    def _select(self, shot):
        baru = shot is not self.current
        _pilih(self, shot)
        f = PILAR_ADA.get(shot.name)
        if not baru or f is None:
            return
        m = Mesh()
        m.eye = V(0, 5, 20)
        f(m)
        if not m.count:
            return
        v, i = m.pack()
        b, j = self.ctx.buffer(np.ascontiguousarray(v[:, [0, 1, 2, 9]]).astype("f4")), self.ctx.buffer(i.astype("i4"))
        a = self.ctx.vertex_array(self.depth, [(b, "3f f", "pos", "kind")], j)
        self.static.use()
        self.ctx.enable(gl.DEPTH_TEST)
        a.render()
        for x in (a, b, j):
            x.release()
    ER.Renderer._select = _select


# ------------------------------------------------------------ langit dan pasir
def langit_(m):
    q = roundmesh(61, 31)
    m.add(m.eye + 780 * q, LANGIT_G, 0, -q, q)


def tinggi(x, z):
    """Permukaan pasir: datar di tengah, bukit pasir di kejauhan."""
    x, z = np.asarray(x, float), np.asarray(z, float)
    r = np.hypot(x, z)
    b = np.sin(x * .045 + .9 * np.sin(z * .031) + .7) * np.sin(z * .052 + .6 * np.sin(x * .027) + 1.9)
    return S(26, 70, r) * (2.6 * b + 1.5 * np.sin(x * .11 + z * .06)) + S(60, 260, r) * 5.0 * np.sin(x * .016 + 1) * np.sin(z * .019 + 2.1) + .06 * np.sin(.55 * x + .21 * z) * np.sin(.38 * z)


def kisi(m, x, z, f, k, v=0):
    X, Z = np.meshgrid(x, z)
    p = np.stack((X, f(X, Z), Z), 2)
    n = normals(p, False)
    if n[:, :, 1].mean() < 0:
        p, n = p[:, ::-1], normals(p[:, ::-1], False)
    m.add(p, k, v, n, p)


def sobek(z):
    return .55 * np.sin(.31 * z) + .28 * np.sin(.83 * z + 1) + .12 * np.sin(2.1 * z + 2)


def dunia(m):
    s = lambda *b: np.unique(np.round(np.concatenate([np.arange(a, c, d) for a, c, d in b]), 3))
    g = s((-420, -120, 30), (-120, -40, 5), (-40, 40, 1.25), (40, 120, 5), (120, 421, 30))
    kisi(m, g, g, tinggi, PASIR_G)
    for x, z, h, r, b in ((-150, -230, 74, 42, 1), (95, -250, 96, 34, 2), (190, -170, 66, 50, 3), (10, -330, 70, 62, 4), (-250, -90, 88, 46, 5), (-70, -190, 52, 15, 6), (52, -175, 60, 13, 7), (240, 40, 80, 48, 8), (-230, 130, 72, 52, 9), (130, 210, 60, 30, 10), (-120, 240, 66, 34, 11)):
        tabur(m, _mesa(b), V(x, float(tinggi(x, z)) - 3, z), rot(b * 1.3), V(r, h, r))
    q = np.random.default_rng(5)
    n = 0
    while n < 70:                                                              # batu kecil bertebaran
        x, z = q.uniform(-60, 60, 2)
        if np.hypot(x, z) < 9:
            continue
        n += 1
        r = q.uniform(.12, .55)
        tabur(m, _kerikil(n % 3), V(x, float(tinggi(x, z)) + .1 * r, z), rot(q.uniform(0, 6)), r)


@lru_cache(None)
def _kerikil(j):
    def g(m):
        q = roundmesh(11, 8)
        b = q * V(1.25, .72, 1) * (1 + .16 * np.sin(4 * q[..., :1] + 2 * j) * np.sin(3 * q[..., 2:] + j))
        m.add(b, BATU_P, j, normals(b), b)
        m.add(b * 1.07, 3, n=normals(b))
    return Bentuk(g)


@lru_cache(None)
def _mesa(b):
    """Gunung batu jauh berdinding tegak, ukuran satuan."""
    def g(m):
        a = np.linspace(0, 2 * pi, 49)
        y = np.array([0, .10, .22, .30, .31, .55, .80, .97, 1.0, 1.0])
        r = np.array([1.35, 1.10, .96, .90, .84, .80, .78, .76, .70, .02])
        w = 1 + (.12 * np.sin(3 * a + b) + .07 * np.sin(7 * a + 2.1 * b) + .035 * np.sin(17 * a + b))[None]
        p = np.stack((r[:, None] * w * np.sin(a), y[:, None] + .012 * np.sin(9 * a + b)[None] * (y[:, None] > .5), r[:, None] * w * np.cos(a)), 2)
        m.add(p, BATU_P, b, normals(p), p * V(30, 60, 30))
    return Bentuk(g)


# ------------------------------------------------------------ pilar dekat: berpasangan setangkup putar 180 derajat
#        x, z, tinggi, jari-jari, benih
PILAR = [(14, -9, 25, 3.0, 1), (-14, 9, 25, 3.0, 1), (23, 7, 33, 3.8, 2), (-23, -7, 33, 3.8, 2), (9.5, -27, 38, 4.4, 3), (-9.5, 27, 38, 4.4, 3), (31, -25, 50, 6.0, 4), (-31, 25, 50, 6.0, 4), (-26, -23, 30, 4.2, 5), (26, 23, 30, 4.2, 5)]


def _profil(h, r, b, n=33):
    """Permukaan pilar: kaki melebar, pinggang ramping, lapisan batu bertingkat, topi sedikit lebih lebar."""
    q = np.random.default_rng(40 + b)
    y, k = [-1.5, 0, .05 * h], [1.75, 1.55, 1.22]
    u = .11
    while u < .93:
        d = q.uniform(.05, .10)
        w = .80 + .20 * (2 * u - .95) ** 2 + q.uniform(-.06, .06)
        y += [u * h, (u + d - .008) * h]
        k += [w * .93, w * 1.05]
        u += d
    y += [.955 * h, .985 * h, h, h]
    k += [1.16, 1.14, .98, .02]
    a = np.linspace(0, 2 * pi, n)
    w = 1 + (.10 * np.sin(3 * a + b) + .06 * np.sin(5 * a + 2 * b) + .03 * np.sin(11 * a + b))[None]
    y, k = np.array(y), np.array(k)
    g = .5 * np.sin(2 * a + b)[None] * ((y > .1 * h) & (y < .97 * h))[:, None]
    R = r * k[:, None] * w
    return np.stack((R * np.sin(a), y[:, None] + g, R * np.cos(a)), 2)


@lru_cache(None)
def pilar_(j):
    x, z, h, r, b = PILAR[j]

    def g(m):
        p = _profil(h, r, b)
        if j % 2:                                                              # pasangannya diputar setengah putaran
            p = p @ rot(pi).T
        nn = normals(p)
        m.add(p, BATU_P, b, nn, p)
        m.add(p + .10 * nn, 3, n=nn)
    return Bentuk(g)


def letak_pilar(j):
    x, z = PILAR[j][:2]
    return V(x, 0, z)


@lru_cache(None)
def pilar_iris(j, y, N, t=0):
    return iris(pilar_(j), V(0, y, 0), V(*N), (POTONG_P, PILAR[j][4]))


def pilar(m, j, t=-1.0, y=10.0, N=(.3, .9, .2), gaya="luncur", arah=None, kecil=1.0):
    """Pilar ke-j. t = detik sejak terbelah di tinggi y dengan normal bidang N (negatif = utuh).
    luncur: puncaknya tergelincir di bidang irisan, lalu jatuh dan miring. rebah: patah di y dan tumbang ke arah (x, z)."""
    o = letak_pilar(j)
    if t <= 0:
        tabur(m, pilar_(j), o, eye3)
        return
    N = unit(V(*N))
    a, b = pilar_iris(j, float(y), tuple(N))
    tabur(m, b, o, eye3)
    h = PILAR[j][2]
    if gaya == "luncur":
        d = unit(V(N[0], 0, N[2]) * 1.0 + 1e-9)
        d = unit(d - N * (d @ N))                                              # arah turun di bidang irisan
        d = d if d[1] < 0 else -d
        s = 2.1 * t * t * 1.9
        lepas = PILAR[j][3] * 1.5
        u = min(s, lepas)
        x = max(0.0, t - (lepas / 4.0) ** .5)
        if x > 2.4:
            return
        W = putaran(np.cross(V(0, 1, 0), unit(V(d[0], 0, d[2]))) * .75 * x * x)[0]
        c = V(0, y, 0)
        p = c + N * .10 + d * (u + 4.5 * x) - V(0, 9.0 * x * x, 0)
        p[1] = max(p[1], -h)
        tabur(m, a, o + p - W @ c, W)
    else:                                                                      # tumbang seperti pohon; berhenti di pasir
        d = unit(V(arah[0], 0, arah[1]))
        sudut = min(1.50, .10 * (np.cosh(2.6 * t) - 1) * 1.6)
        r = PILAR[j][3] * .85
        k = V(0, y, 0) + d * r                                                 # engsel di tepi patahan
        W = putaran(np.cross(V(0, 1, 0), d) * sudut)[0]
        p = k - V(0, 1, 0) * max(0, y - r * .4) * ease(.5, 1.5, sudut)
        tabur(m, a, o + p - W @ k, W)
    return


def sudut_rebah(t):
    return min(1.50, .10 * (np.cosh(2.6 * t) - 1) * 1.6)


T_REBAH = float(np.arccosh(1.50 / .16 + 1) / 2.6)                              # detik sampai pilar membentur pasir


def jurang(m, w, L=70.0, dalam=34.0):
    """Dinding jurang di sepanjang sumbu z; w = setengah lebar. Pasirnya dibuka oleh shader dengan burst.y = w."""
    if w <= .02:
        return
    z = np.linspace(-L - 5, L + 5, 111)
    b = w * (1 - np.clip((np.abs(z) - 35) / 40, 0, 1) ** 2 * (3 - 2 * np.clip((np.abs(z) - 35) / 40, 0, 1)))
    y = np.array([0, -.6, -2, -5, -10, -18, -dalam])
    k = np.array([0, .04, -.10, .06, -.05, .1, -.35])
    for s in (-1, 1):
        g = np.stack([np.stack((s * b * (1 + k_) - sobek(z) + s * .25 * np.sin(1.3 * z + y_) * (y_ < -1), np.minimum(tinggi(s * b - sobek(z), z), .3) + y_, z), 1) for y_, k_ in zip(y, k)])
        nn = normals(g, False)
        if (nn[2, :, 0] * -s).mean() < 0:
            g = g[:, ::-1]
            nn = normals(g, False)
        m.add(g, JURANG_P, 1 + s, nn, g)
    g = np.stack([np.stack((s * b * .8 - sobek(z), 0 * z - dalam + 1.5, z), 1) for s in (1, -1)])
    m.add(g, JURANG_P, 1, np.broadcast_to(V(0, 1, 0), g.shape), g)


# ------------------------------------------------------------ raksasa batu yang menantang Zems di pembuka
@lru_cache(None)
def _bongkah(j):
    q = np.random.default_rng(60 + j).random(6)

    def g(m):
        b = roundmesh(13, 9)
        b = np.sign(b) * np.abs(b) ** .70
        b = b * (1 + .10 * np.sin(5 * b[..., :1] + 6 * q[0]) * np.sin(4 * b[..., 1:2] + 6 * q[1]))
        nn = normals(b)
        m.add(b, BATU_P, j % 5, nn, b * 4)
        m.add(b + .045 * nn, 3, n=nn)
    return Bentuk(g)


BONGKAH = dict(dada=((0, 7.2, 0), (3.0, 2.5, 2.1)), perut=((0, 4.5, 0), (2.0, 1.5, 1.6)), kepala=((0, 10.4, .8), (1.35, 1.15, 1.2)), bahu_r=((-3.5, 8.6, 0), (1.5, 1.4, 1.4)), bahu_l=((3.5, 8.6, 0), (1.5, 1.4, 1.4)), paha_r=((-1.35, 2.6, 0), (1.05, 1.5, 1.1)), paha_l=((1.35, 2.6, 0), (1.05, 1.5, 1.1)), kaki_r=((-1.5, .8, .3), (1.35, .9, 1.6)), kaki_l=((1.5, .8, .3), (1.35, .9, 1.6)))


def raksasa(m, o, yaw, tinju, T, hancur=-1.0, pusat=None, s=1.0):
    """Raksasa batu setinggi 11 satuan. tinju = (kanan, kiri) letak kepalan di dunia; hancur = detik sejak meledak menjadi bongkahan."""
    R = rot(yaw)
    o = np.asarray(o, float)
    B = [(o + s * (R @ V(*c)), s * V(*u), j) for j, (c, u) in enumerate(BONGKAH.values())]
    for j, (q, n) in enumerate(zip(tinju, ("bahu_r", "bahu_l"))):
        a = o + s * (R @ V(*BONGKAH[n][0]))
        q = np.asarray(q, float)
        d = q - a
        for u, r in ((.36, 1.0), (.66, .95)):
            B.append((a + d * u + V(0, -.5 * sin(pi * u), 0) * s, s * r * V(1, 1, 1), 9 + j))
        B.append((q, s * 1.65 * V(1, .92, 1), 11 + j))
    c0 = np.asarray(pusat if pusat is not None else o + V(0, 5, 0), float)
    for i, (p, u, j) in enumerate(B):
        W = R @ rot(.5 * sin(i * 2.1)) @ roll(.3 * sin(i * 1.3))
        if hancur > 0:
            q = np.random.default_rng(80 + i).random(4) - .5
            d = unit(p - c0 + V(3 * q[0], 2.5, 3 * q[1]))
            lj = (26 - 1.1 * np.linalg.norm(p - c0)) * (.8 + .5 * q[2])
            x = (1 - np.exp(-2.2 * hancur)) / 2.2
            p = p + d * lj * x - V(0, 6.5 * hancur * hancur, 0)
            W = putaran(np.array([q[1], q[2], q[3]]) * 14 * hancur)[0] @ W
            u = u * (1 - .35 * min(1, hancur * 3))
            if p[1] < .4 * u[1]:
                p[1] = .4 * u[1]
        tabur(m, _bongkah(j), p, W, u)
    if hancur <= 0:                                                            # mata menyala di kepala
        k = o + s * (R @ V(*BONGKAH["kepala"][0]))
        for d in (-1, 1):
            bola(m, k + s * (R @ V(.50 * d, .10, 1.02)), s * V(.27, .20, .22), HITAM and CAT, R, .03, 13, 13, 9) if 0 else m.ball(k + s * (R @ V(.50 * d, .10, 1.06)), s * V(.26, .17, .20), MATA_R, 1.0, R, n=13, m=9)
            m.box(k + s * (R @ V(.50 * d, .36, 1.16)), s * V(.72, .20, .34), BATU_P, 2, R @ roll(-.35 * d))


__all__ = [n for n in dir() if not n.startswith("__")]
