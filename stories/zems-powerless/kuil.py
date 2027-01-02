"""Kuil batu di puncak gunung di atas lautan awan: pelataran bundar, gerbang, tiang, aula beratap dua, dan puncak-puncak jauh."""
from functools import lru_cache
from math import cos, pi, sin

import engine.renderer as ER
import moderngl as gl
import numpy as np
from benda import kotak, tempel  # noqa: F401
from engine.core import Mesh, V, align, ease, eye3, lerp, normals, roll, rot, roundmesh, tilt, unit, up
from potong import Bentuk, iris, putaran, tabur
from tokoh import CAT, HITAM, S, bola, putar

LANGIT_K, GARIS_Z, AWAN_K, LEMBAH_K, UBIN_K, TIANG_K, PENAMPANG_K, GENTING_K, TEBING_K, BULU_K = range(310, 320)
KULIT_G, LORENG, LORENG_P, PERUNGGU, KULIT_TUA, JANGGUT_G, MERAH_K, GENTING_V, PAPAN_V, TULANG_G = 76, 77, 79, 78, 72, 69, 74, 90, 73, 81
ARAH_MATAHARI = unit(V(.46, .52, .74))
PILAR_ADA = {}                                                                 # nama bidikan -> fungsi(mesh) benda yang ikut peta bayangan
YA = -15.0                                                                     # tinggi lautan awan
RP = 21.0                                                                      # jari-jari pelataran


# ------------------------------------------------------------ tambalan mesin: cahaya wajah rata, bayangan pilar, dan tokoh tanpa bayangan
if not hasattr(ER, "_code_asli"):
    ER._code_asli = ER._code

    def _code(path):
        s = ER._code_asli(path)
        ganti = ()
        if path == "model.frag":
            ganti = (("vec3 shadowTint=mix(vec3(.368,.364,.562),vec3(.432,.302,.459),dawn)", "vec3 shadowTint=mix(vec3(.84,.74,.80),vec3(.80,.66,.74),dawn)"), ("mix(vec3(1.),vec3(.698,.682,.831),band)", "mix(vec3(1.),vec3(.88,.82,.90),band)"),
                     ("shadow(shade,solar*vec4(P,1.),.00041,.00063)", "shadow(shade,solar*vec4(P+n*.10,1.),.00050,.00110)"), ("(k==20||k==31||k==44||k==68)&&n.y>.56", "(k==20||k==31||k==44||k==68||k==314)&&n.y>.56"))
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


# ------------------------------------------------------------ langit, awan, lembah
def langit_(m):
    q = roundmesh(61, 31)
    m.add(m.eye + 780 * q, LANGIT_K, 0, -q, q)


def kisi(m, x, z, f, k, v=0):
    X, Z = np.meshgrid(x, z)
    p = np.stack((X, f(X, Z), Z), 2)
    n = normals(p, False)
    if n[:, :, 1].mean() < 0:
        p, n = p[:, ::-1], normals(p[:, ::-1], False)
    m.add(p, k, v, n, p)


def _awan(x, z):
    return YA + 1.5 * np.sin(.072 * x + 1.3 * np.sin(.041 * z)) * np.sin(.063 * z + .8) + 1.0 * np.sin(.15 * x + .11 * z + 2) + .7 * np.sin(.21 * z - .13 * x)


@lru_cache(None)
def gumpal(j):
    """Awan gempal: beberapa bola yang menyatu."""
    def g(m):
        q = np.random.default_rng(30 + j)
        for i in range(9):
            a = q.uniform(0, 2 * pi)
            d = q.uniform(0, 1.0) if i else 0
            r = (1.0 if i == 0 else q.uniform(.42, .78))
            b = roundmesh(17, 11)
            p = b * V(r * 1.15, r * .72, r) + V(1.5 * d * sin(a), q.uniform(-.1, .25) * (i > 0), .9 * d * cos(a))
            m.add(p, AWAN_K, 1, normals(b), p)
    return Bentuk(g)


@lru_cache(None)
def puncak(j):
    """Gunung batu jauh bertudung salju, ukuran satuan."""
    def g(m):
        a = np.linspace(0, 2 * pi, 49)
        y = np.linspace(0, 1, 13)
        r = (1 - y) ** .85 * (1 + .25 * (1 - y)) + .015
        w = 1 + (.16 * np.sin(3 * a + j) + .11 * np.sin(5 * a + 2.3 * j) + .06 * np.sin(11 * a + j))[None] * (1.1 - y[:, None])
        p = np.stack((r[:, None] * w * np.sin(a), y[:, None] * (1 + .05 * np.sin(4 * a + j)[None] * (1 - y[:, None])), r[:, None] * w * np.cos(a)), 2)
        m.add(p, TEBING_K, 1 + j % 3, normals(p), p * V(30, 60, 30))
    return Bentuk(g)


PUNCAK3 = ((-50, -160, 66, 42), (54, -190, 82, 48), (2, -262, 104, 64))      # tiga puncak di utara; digambar terpisah karena nanti teriris
PUNCAK = ((-120, -190, 50, 40), (118, -215, 52, 44), (-165, -95, 58, 42), (160, -70, 52, 36), (-60, 165, 50, 34), (95, 150, 58, 38), (-190, 60, 64, 46), (200, 70, 56, 40))


# ------------------------------------------------------------ pelataran
def dunia(m):
    s = lambda *b: np.unique(np.round(np.concatenate([np.arange(a, c, d) for a, c, d in b]), 3))
    g = s((-540, -140, 40), (-140, -60, 8), (-60, 60, 4), (60, 140, 8), (140, 541, 40))
    kisi(m, g, g, _awan, AWAN_K, 0)
    kisi(m, np.linspace(-540, 540, 41), np.linspace(-540, 540, 41), lambda x, z: -70 + 5 * np.sin(.05 * x) * np.sin(.043 * z + 1), LEMBAH_K)
    for j, (x, z, h, r) in enumerate(PUNCAK):
        tabur(m, puncak(j), V(x, YA - 14, z), rot(j * 1.7), V(r, h * .78, r))
    q = np.random.default_rng(8)
    for i in range(46):                                                        # awan gempal di sekeliling
        a, d = 2 * pi * (i + q.uniform(-.3, .3)) / 46, q.uniform(44, 150)
        w = q.uniform(5, 11) * (.7 + d / 130)
        tabur(m, gumpal(i % 5), V(d * sin(a), YA + .5 + q.uniform(-1, 1.5), d * cos(a)), rot(q.uniform(0, 6)), w * V(1, .8, 1))
    r = np.r_[np.linspace(.001, RP - .6, 22), RP]
    a = np.linspace(0, 2 * pi, 97)
    p = np.stack((r[:, None] * np.sin(a), 0 * r[:, None] * a, r[:, None] * np.cos(a)), 2)
    m.add(p, UBIN_K, 0, np.broadcast_to(V(0, 1, 0), p.shape), p)
    w = 1 + .05 * np.sin(5 * a + 1) + .03 * np.sin(13 * a)                     # tebing di bawah pelataran
    for y0, y1, r0, r1, k, v in ((0, -.9, RP + .02, RP + .30, TIANG_K, 0), (-.9, -14, RP + .1, RP - 4, TEBING_K, 0), (-14, -52, RP - 4, RP + 7, TEBING_K, 0)):
        t = np.linspace(0, 1, 9)[:, None]
        rr = (r0 + (r1 - r0) * t) * (1 if k == TIANG_K else 1 + (w - 1)[None] * 2.2 + .035 * np.sin(9 * t * 3 + 4 * a))
        p = np.stack((rr * np.sin(a), y0 + (y1 - y0) * t + 0 * a, rr * np.cos(a)), 2)[::-1]
        n = normals(p)
        m.add(p, k, v, n, p)
    for i in range(36):                                                        # pagar batu rendah; sisi depan dan belakang terbuka
        b = 2 * pi * (i + .5) / 36
        if abs(cos(b)) > .955:
            continue
        o, R = V((RP - .55) * sin(b), 0, (RP - .55) * cos(b)), rot(b)
        kotak(m, o + V(0, .62, 0), (.52, 1.24, .52), TIANG_K, 2, R, .05)
        kotak(m, o + V(0, 1.32, 0), (.66, .18, .66), TIANG_K, 1, R, .04)
        c = V((RP - .55) * sin(b + pi / 36), .78, (RP - .55) * cos(b + pi / 36))
        if abs(cos(b + 2 * pi / 36)) <= .955:
            kotak(m, c, (3.3, .22, .26), TIANG_K, 1, rot(b + pi / 36), .04)


# ------------------------------------------------------------ tiang
#        sudut derajat dari +z, jarak; dua tiang terdepan dan terbelakang simetris
TIANG = [(-148, 12.5), (148, 12.5), (-112, 13.5), (112, 13.5), (-74, 14), (74, 14), (-40, 15), (40, 15)]
HT, RT_ = 9.2, .82                                                             # tinggi dan jari-jari


def letak_tiang(j):
    a, d = TIANG[j]
    return V(d * sin(np.deg2rad(a)), 0, d * cos(np.deg2rad(a)))


@lru_cache(None)
def tiang_(tambal=0):
    def g(m):
        y = np.array([0, .01, .45, .5, .62, 1.0, 3, 5, 7.4, 7.8, 7.85, 8.1, 8.15, 8.6, 8.62, 9.2, 9.21])
        r = np.array([.02, 1.28, 1.28, 1.12, 1.08, .92, .84, .80, .78, .80, .98, .98, .84, 1.06, 1.30, 1.30, .02]) * RT_ / .82
        a = np.linspace(0, 2 * pi, 29)
        p = np.stack((r[:, None] * np.sin(a), np.broadcast_to(y[:, None], (len(y), 29)), r[:, None] * np.cos(a)), 2)
        n = normals(p)
        m.add(p, TIANG_K, 3, n, p)
        m.add(p + .05 * n, 3, n=n)
        if tambal:                                                             # bekas perbaikan tahun lalu: papan dan tali
            for b, yy, h in ((.3, 4.6, 2.6), (1.25, 4.3, 2.2), (-.75, 4.9, 2.0)):
                b += tambal
                kotak(m, V(.84 * sin(b), yy, .84 * cos(b)), (.42, h, .12), CAT, PAPAN_V, rot(b), .035)
                for e in (-1, 1):
                    m.ball(V(.92 * sin(b), yy + e * (h / 2 - .22), .92 * cos(b)), .055, CAT, 28, n=7, m=5)
            for yy in (3.9, 5.3):
                putar(m, V(0, yy, 0), [.86, .97, .97, .86], [-.09, -.08, .08, .09], CAT, 40, garis=.03, n=25)
    return Bentuk(g)


@lru_cache(None)
def tiang_iris(j, y, N):
    return iris(tiang_(TAMBAL.get(j, 0)), V(0, y, 0), V(*N), (PENAMPANG_K, 0))


TAMBAL = {0: 1.0, 3: 2.6, 6: 4.4}


def tiang(m, j, t=-1.0, y=3.0, N=(.3, .9, .2), gaya="luncur", arah=None):
    """Tiang ke-j; t = detik sejak terpotong (negatif = utuh). luncur: bagian atas tergelincir lalu jatuh. tumbang: patah di y dan rebah ke arah (x, z)."""
    o = letak_tiang(j)
    if t <= 0:
        tabur(m, tiang_(TAMBAL.get(j, 0)), o, eye3)
        return
    N = unit(V(*N))
    a, b = tiang_iris(j, float(y), tuple(N))
    tabur(m, b, o, eye3)
    if gaya == "luncur":
        d = unit(V(N[0], 0, N[2]) + 1e-9)
        d = unit(d - N * (d @ N))
        d = d if d[1] < 0 else -d
        u = min(3.2 * t * t, 1.5)
        x = max(0.0, t - (1.5 / 3.2) ** .5)
        W = putaran(np.cross(V(0, 1, 0), unit(V(d[0], 0, d[2]))) * min(1.50, 1.5 * x + 3.2 * x * x))[0]
        p = V(0, y, 0) + N * .05 + d * (u + 2.2 * min(x, .9)) - V(0, 6.0 * x * x, 0)
        p[1] = max(p[1], .82 if x > .1 else 0)
        tabur(m, a, o + p - W @ V(0, y, 0), W)
    else:
        d = unit(V(arah[0], 0, arah[1]))
        s = sudut_tumbang(t)
        k = V(0, y, 0) + d * .7
        W = putaran(np.cross(V(0, 1, 0), d) * s)[0]
        tabur(m, a, o + k - V(0, 1, 0) * max(0, y - .78) * ease(.5, 1.5, s) - W @ k, W)


def sudut_tumbang(t):
    return min(pi / 2, .10 * (np.cosh(3.6 * max(t, 0)) - 1) * 1.7)


T_TUMBANG_ = float(np.arccosh((pi / 2) / .17 + 1) / 3.6)                       # detik sampai tiang rebah


# ------------------------------------------------------------ gerbang di belakang Zems: dua tiang persegi, dua palang, atap kecil. Lubangnya persis di tempat ia berdiri saat gerbang rebah ke depan
ZG = -5.4                                                                      # letak engsel; titik setinggi h jatuh di z = ZG + h
LUBANG = (3.5, 7.4)                                                            # tinggi bawah dan atas lubang


@lru_cache(None)
def gerbang_():
    def g(m):
        for d in (-1, 1):
            kotak(m, V(3.05 * d, .30, 0), (1.35, .60, 1.35), TIANG_K, 1, eye3, .05)
            kotak(m, V(3.05 * d, 4.5, 0), (.92, 8.4, .92), TIANG_K, 3, eye3, .05)
            kotak(m, V(3.05 * d, 2.95, 0), (1.10, .26, 1.10), CAT, PERUNGGU, eye3, .035)
            kotak(m, V(3.05 * d, 7.95, 0), (1.10, .26, 1.10), CAT, PERUNGGU, eye3, .035)
        kotak(m, V(0, 3.05, 0), (5.3, .74, .62), CAT, MERAH_K, eye3, .05)
        kotak(m, V(0, 8.00, 0), (8.6, .84, .74), CAT, MERAH_K, eye3, .05)
        for d in (-1, 1):
            for x in (.9, 1.9):
                m.ball(V(x * d, 3.05, .33), .13, CAT, PERUNGGU, n=11, m=8)
                m.ball(V(x * d, 3.05, -.33), .13, CAT, PERUNGGU, n=11, m=8)
    return Bentuk(g)


@lru_cache(None)
def atap_gerbang_():
    return Bentuk(lambda m: _atap(m, V(0, 8.55, 0), 5.3, 1.45, .95, .5))


def _atap(m, o, lx, lz, h, lentik, bubung=.55):
    """Atap genting melengkung: setengah lebar lx, setengah dalam lz, tinggi h, ujungnya melentik."""
    u = np.linspace(-1, 1, 37)[None]
    for s in (-1, 1):
        t = np.linspace(0, 1, 11)[:, None]                                     # 0 bubungan, 1 tepi
        x = u * (lx * (bubung + (1 - bubung) * t ** .8))
        y = h * (1 - t) ** 1.45 + lentik * np.abs(u) ** 3.2 * t
        z = s * lz * t
        p = np.stack(np.broadcast_arrays(x, y, z), 2) + o
        n = normals(p, False)
        if n[5, 18, 1] < 0:
            p = p[:, ::-1]
            n = normals(p, False)
        m.add(p, GENTING_K, 0, n, p - o)
        m.add(p[:, ::-1] - V(0, .16, 0), CAT, MERAH_K, -n[:, ::-1])
        for a, b in zip(p[-1], p[-1, 1:]):                                     # tepi atap
            m.rod(a - V(0, .08, 0), b - V(0, .08, 0), .13, CAT, PERUNGGU, 7)
            m.rod(a - V(0, .08, 0), b - V(0, .08, 0), .17, 3, 0, 7)
    for e in (-1, 1):                                                          # penutup samping
        t = np.linspace(0, 1, 9)
        q = [[V(e * lx * (bubung + (1 - bubung) * a ** .8), h * (1 - a) ** 1.45 + lentik * a, b * lz * a) + o for b in (-1, 0, 1)] for a in t]
        for a, b in zip(q, q[1:]):
            for i in (0, 1):
                w = np.array([[a[i], a[i + 1]], [b[i], b[i + 1]]])
                for z in (1, -1):
                    m.add(w[:, ::z], CAT, MERAH_K, 0 * w + V(e, 0, 0))
    a, b = o + V(-lx * bubung, h, 0), o + V(lx * bubung, h, 0)
    for r, k, v in ((.20, CAT, PERUNGGU), (.25, 3, 0)):
        m.rod(a, b, r, k, v, 10)
        for c in (a, b):
            m.ball(c + V(0, .05, 0), r * 1.45, k, v, n=11, m=8)


def gerbang(m, t=-1.0, o=V(0, 0, ZG)):
    """t = detik sejak mulai rebah ke arah +z."""
    s = sudut_tumbang(t) if t > 0 else 0.0
    W = tilt(s)
    k = V(0, 0, .45)
    p = o + k + V(0, .02, 0) * ease(.6, 1.57, s) - W @ k
    tabur(m, gerbang_(), p, W)
    if s < 1.45:                                                               # atap kecilnya hancur saat membentur ubin
        tabur(m, atap_gerbang_(), p, W)
    return s


# ------------------------------------------------------------ aula di belakang, tiga bagian supaya bisa ambruk
OA = V(0, 0, -15.2)


@lru_cache(None)
def aula_(b):
    def g(m):
        if b == 0:                                                             # undakan, lantai
            for i, (w, d) in enumerate(((11.6, 7.2), (10.9, 6.5), (10.2, 5.8))):
                kotak(m, V(0, .28 + .5 * i, 0), (w, .5, d), TIANG_K, 1 + i % 2, eye3, .05)
        elif b == 1:                                                           # tiang merah, dinding, pintu
            for x in (-4.4, -2.0, 2.0, 4.4):
                for z in (2.2, -2.2):
                    putar(m, V(x, 1.5, z), [.02, .40, .40, .34, .34, .02], [0, .01, .3, .32, 4.4, 4.41], CAT, MERAH_K, garis=.045, n=17)
            kotak(m, V(0, 3.7, -1.0), (9.0, 4.4, .3), CAT, 97, eye3, .04)
            kotak(m, V(0, 3.35, -.8), (3.0, 3.7, .2), CAT, KULIT_TUA, eye3, .05)
            for d in (-1, 1):
                kotak(m, V(.72 * d, 3.3, -.66), (1.28, 3.4, .12), CAT, MERAH_K, eye3, .04)
                m.ball(V(.28 * d, 3.2, -.52), .13, CAT, PERUNGGU, n=11, m=8)
                kotak(m, V(3.2 * d, 3.9, -.8), (1.5, 1.7, .12), CAT, KULIT_TUA, eye3, .04)
            kotak(m, V(0, 6.05, 0), (10.0, .6, 5.4), CAT, MERAH_K, eye3, .05)
            kotak(m, V(.3, 5.2, 2.55), (2.6, .5, .1), CAT, PAPAN_V, roll(.10), .035)      # papan tambalan
        elif b == 2:
            _atap(m, V(0, 6.3, 0), 7.4, 4.7, 1.9, 1.15, .62)
        else:
            kotak(m, V(0, 8.35, 0), (5.6, 1.5, 2.8), CAT, 97, eye3, .05)
            for x in (-2.6, -.9, .9, 2.6):
                kotak(m, V(x, 8.35, 1.45), (.34, 1.5, .2), CAT, MERAH_K, eye3, .04)
            _atap(m, V(0, 9.1, 0), 5.2, 3.1, 2.0, 1.0, .5)
            putar(m, V(0, 11.0, 0), [.02, .5, .55, .3, .42, .12, .02], [0, .1, .35, .55, .9, 1.5, 1.9], CAT, PERUNGGU, garis=.05, n=17)
    return Bentuk(g)


def aula(m, t=-1.0):
    """t = detik sejak ambruk: dinding amblas, lalu kedua atap jatuh bertumpuk miring."""
    for b in range(4):
        d, W = V(0, 0, 0), eye3
        if t > 0 and b:
            x = max(0.0, t - (0, 0, .03, .12)[b])
            jatuh = min(13 * x * x, (0, 4.3, 4.35, 5.6)[b])
            s = min(1.0, jatuh / (4.3, 4.3, 4.35, 5.6)[b])
            mantul = .22 * exp_(-5 * max(0, x - .8)) * abs(sin(11 * max(0, x - .8)))
            d = V((0, .2, -.3, .7)[b] * s, -jatuh + mantul, (0, 0, .2, .5)[b] * s)
            W = roll((0, 0, -.07, .17)[b] * s) @ tilt((0, 0, .05, -.06)[b] * s)
            if b == 1:
                tabur(m, aula_(1), OA + d + V(0, 1.5 * s, 0) * 0, W, V(1, max(.05, 1 - .93 * s), 1)) if s < .98 else None
                continue
            c = V(0, 6.3 if b == 2 else 7.6, 0)
            tabur(m, aula_(b), OA + d + c - W @ c, W)
            continue
        tabur(m, aula_(b), OA, W)


def exp_(x):
    return float(np.exp(x))


@lru_cache(None)
def _bongkah(j):
    q = np.random.default_rng(60 + j).random(6)

    def g(m):
        b = roundmesh(9, 7)
        b = np.sign(b) * np.abs(b) ** .55
        b = b * (1 + .13 * np.sin(5 * b[..., :1] + 6 * q[0]) * np.sin(4 * b[..., 1:2] + 6 * q[1]))
        nn = normals(b)
        m.add(b, TIANG_K, j % 3, nn, b * 2)
        m.add(b + .06 * nn, 3, n=nn)
    return Bentuk(g)


__all__ = [n for n in dir() if not n.startswith("__")]
