"""Menara Raja Iblis: lift sempit berpintu dua, aneka lantai di depan pintunya, lorong lift, ruang takhta, lobi, dan menara dari luar."""
from functools import lru_cache
from math import cos, pi, sin

import engine.renderer as ER
import numpy as np
import halus as HL
from benda import kotak, tempel  # noqa: F401
from engine.core import Mesh, V, align, ease, eye3, lerp, normals, roll, rot, roundmesh, tilt, unit, up
from potong import Bentuk, iris, putaran, tabur
from tokoh import CAT, HITAM, KROM, bola, putar

# ------------------------------------------------------------ tambalan mesin: cahaya wajah rata
if not hasattr(ER, "_code_asli"):
    ER._code_asli = ER._code

    def _code(path):
        s = ER._code_asli(path)
        if path == "model.frag":
            for a, b in (("vec3 shadowTint=mix(vec3(.368,.364,.562),vec3(.432,.302,.459),dawn)", "vec3 shadowTint=mix(vec3(.86,.78,.82),vec3(.80,.66,.74),dawn)"), ("mix(vec3(1.),vec3(.698,.682,.831),band)", "mix(vec3(1.),vec3(.90,.85,.92),band)"),
                         ("vec3(.788,.786,.922),mask)", "(palette[slot+1].r>2.6*palette[slot+1].g?palette[slot+1]*vec3(.93,.9,.95):vec3(.788,.786,.922)),mask)"),      # dahi tokoh merah tetap merah
                         ("shadow(shade,solar*vec4(P,1.),.00041,.00063)", "shadow(shade,solar*vec4(P+n*.10,1.),.00050,.00110)")):
                assert a in s, a
                s = s.replace(a, b)
        return s
    ER._code = _code

GARIS_Z = 311
NYALA_K, RUANG_K, LANGIT_M, LORONG_K = 320, 321, 322, 323
LX, LZ, LT = 2.35, 1.95, 6.9                                                   # setengah lebar, setengah dalam, tinggi lift bagian dalam
PX, PT = 2.0, 6.35                                                             # setengah lebar dan tinggi bukaan pintu
TL = 8.0                                                                       # jarak antarlantai
XT, XB, XM = V(300., 0, 0), V(-300., 0, 0), V(0, 0, -900.)                     # ruang takhta, lobi, menara dari luar
DIND, DIND2, KREM_, KUN, LANT = 38, 90, 34, 94, 97
SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg"}


def angka(m, c, R, teks, h=.5, v=0, mati=True):
    """Angka tujuh ruas menyala; c = pusat, R = kerangka papan (x kanan bagi pembaca, z ke pembaca)."""
    w, r = .52 * h, .060 * h
    teks = str(teks)
    for i, t in enumerate(teks):
        o = V((i - (len(teks) - 1) / 2) * .86 * h, 0, 0)
        for s, (a, b) in dict(a=((-1, 1), (1, 1)), b=((1, 1), (1, 0)), c=((1, 0), (1, -1)), d=((-1, -1), (1, -1)), e=((-1, 0), (-1, -1)), f=((-1, 1), (-1, 0)), g=((-1, 0), (1, 0))).items():
            p, q = o + V(a[0] * w / 2, a[1] * h / 2, 0), o + V(b[0] * w / 2, b[1] * h / 2, 0)
            e = unit(q - p) * r * 1.25
            nyala_ = s in SEG[t]
            if nyala_ or mati:
                m.rod(c + R @ (p + e), c + R @ (q - e), r if nyala_ else .7 * r, NYALA_K if nyala_ else CAT, v if nyala_ else 13, 7)


# ------------------------------------------------------------ lift
@lru_cache(None)
def dinding_lift(b):
    """b: 'kiri', 'kanan', 'atap', 'lantai', 'depan', 'belakang' (rangka pintu)."""
    def g(m):
        if b in ("kiri", "kanan"):
            d = -1 if b == "kiri" else 1
            kotak(m, V((LX + .10) * d, LT / 2, 0), (.20, LT, 2 * LZ + .2), CAT, DIND, eye3, .03)
            for z in (-1.28, 0, 1.28):                                         # panel berbingkai
                for y, h in ((1.15, 1.5), (4.40, 3.9)):
                    kotak(m, V((LX - .01) * d, y, z), (.05, h, 1.02), CAT, 61 if y > 2 else DIND2, eye3, .028)
                m.ball(V((LX - .06) * d, 5.9, z), .09, CAT, KUN, n=11, m=8)
            kotak(m, V((LX - .05) * d, 2.18, 0), (.10, .14, 2 * LZ - .1), CAT, KUN, eye3, .022)
            m.rod(V((LX - .20) * d, 2.02, -1.6), V((LX - .20) * d, 2.02, 1.6), .055, CAT, KUN, 11)
            for z in (-1.5, 0, 1.5):
                m.rod(V((LX - .20) * d, 2.02, z), V(LX * d, 2.02, z), .04, CAT, KUN, 7)
        elif b == "atap":
            kotak(m, V(0, LT + .12, 0), (2 * LX + .36, .24, 2 * LZ - .1), CAT, KREM_, eye3, 0)
            kotak(m, V(0, LT - .03, 0), (2.9, .08, 2.3), NYALA_K, 3, eye3, 0)
            kotak(m, V(0, LT - .02, 0), (3.1, .08, 2.5), CAT, KUN, eye3, .02)
        elif b == "lantai":
            kotak(m, V(0, -.15, 0), (2 * LX + .4, .26, 2 * LZ + .5), CAT, 72, eye3, .03)
            for i in range(6):
                for j in range(5):
                    kotak(m, V((i - 2.5) * .783, 0, (j - 2) * .78), (.783, .04, .78), CAT, LANT if (i + j) % 2 else 73, eye3, 0)
        else:
            z = (LZ + .10) * (1 if b == "depan" else -1)
            for d in (-1, 1):
                kotak(m, V(d * (PX + .24), LT / 2, z), (.48, LT, .24), CAT, KUN, eye3, .03)
            kotak(m, V(0, (PT + LT) / 2 + .06, z), (2 * PX, LT - PT + .12, .24), CAT, KUN, eye3, .03)
    return Bentuk(g)


@lru_cache(None)
def daun_pintu():
    """Satu daun pintu; tengahnya di x=0. Garis tepinya benda tipis, bukan tinta, supaya tidak putus-putus."""
    def g(m):
        kotak(m, V(0, PT / 2, 0), (PX, PT, .10), CAT, 73, eye3, .022)
        for d in (-1, 1):
            kotak(m, V(d * (PX / 2 - .012), PT / 2, 0), (.03, PT, .112), CAT, 21, eye3, 0)
        for y, h in ((1.35, 2.1), (4.45, 3.3)):
            for s in (1, -1):
                kotak(m, V(0, y, .050 * s), (PX - .36, h + .06, .016), CAT, 21, eye3, 0)
                kotak(m, V(0, y, .055 * s), (PX - .42, h, .03), CAT, 88, eye3, 0)
    return Bentuk(g)


@lru_cache(None)
def lambang_():
    """Lambang tanduk di daun pintu; masuk ke dalam daun saat pintunya menyelinap ke balik dinding."""
    def g(m):
        for d in (-1, 1):
            p = [V(d * (.06 + .30 * sin(1.9 * u)), 4.1 + .85 * u, 0) for u in np.linspace(0, 1, 7)]
            for i, (a, b) in enumerate(zip(p, p[1:])):
                m.rod(a, b, .075 * (1 - .13 * i), CAT, KUN, 7)
        m.ball(V(0, 4.05, 0), V(.13, .13, .07), CAT, KUN, n=11, m=8)
    return Bentuk(g)


def lift(m, o=(0, 0, 0), depan=0.0, belakang=0.0, nomor="1", tanpa=(), R=eye3, tekan=0.0, papan=0, padam=False):
    """depan/belakang = bukaan pintu 0..1; tanpa = bagian yang tidak digambar karena kamera di sana."""
    o = np.asarray(o, float)
    for b in ("kiri", "kanan", "atap", "lantai", "depan", "belakang"):
        if b not in tanpa:
            tabur(m, dinding_lift(b), o, R)
    for n, s, u in (("depan", 1, depan), ("belakang", -1, belakang)):
        if n not in tanpa and "pintu_" + n not in tanpa:
            for d in (-1, 1):
                x = PX / 2 + u * (PX - .10)
                tabur(m, daun_pintu(), o + R @ V(d * x, 0, s * (LZ + .08)), R, np.array([[1, 1, 1]], float))
                for q in (-1, 1):
                    tabur(m, lambang_(), o + R @ V(d * x, 0, s * (LZ + .08) + q * lerp(.10, -.02, ease(.22, .50, u))), R)
        if n not in tanpa:                                                     # papan angka di atas pintu, terbaca dari dalam
            Rp = R @ rot(pi if s > 0 else 0)
            c = o + R @ V(0, (PT + LT) / 2, s * (LZ - .10))
            kotak(m, c - R @ V(0, .02, 0), (1.5, .42, .08), CAT, 21, Rp, .02)
            angka(m, c + Rp @ V(0, 0, .07), Rp, nomor, .34, papan)
    if "panel" not in tanpa and "depan" not in tanpa:
        for d in (-1, 1):
            c = o + R @ V(d * (PX + .22), 2.9, LZ - .06)
            kotak(m, c, (.34, 1.5, .06), CAT, 82, R, .02)
            for i in range(5):
                for j in (-1, 1):
                    m.ball(c + R @ V(.075 * j, .55 - .27 * i, -.05), .052, NYALA_K, 0 if (i, j) != (0, 1) else 1, n=9, m=7)


@lru_cache(None)
def irisan_(atas):
    """Badan menara di atas dan di bawah lift, untuk gambar penampang dari samping."""
    def g(m):
        kotak(m, V(0, -7.3, 0), (2 * LX + .5, 14, 60), CAT, 43, eye3, 0)
        kotak(m, V(0, LT + .24 + atas / 2, 0), (2 * LX + .5, atas, 2 * LZ + .6), CAT, 43, eye3, 0)
        kotak(m, V(0, LT + atas + 10, 0), (2 * LX + .5, 20, 90), CAT, 43, eye3, 0)
        for y in np.arange(-13, -.6, 1.25):
            kotak(m, V(-LX - .26, y, 0), (.04, .08, 60), CAT, 13, eye3, 0)
    return Bentuk(g)


def irisan(m, atas=3.6):
    if not HL.merekam():
        tabur(m, irisan_(atas), V(0, 0, 0), eye3)


# ------------------------------------------------------------ lantai-lantai: ruang di depan pintu, z dari 2,2 ke depan
RUANG = dict(penjara=(0, 8.5, 9.0, 17), es=(1, 9.5, 10.5, 20), lava=(2, 9.5, 10.5, 20), hutan=(3, 8.5, 10, 16), mandi=(4, 6.5, 8.6, 11), kantor=(5, 6.5, 8.4, 11), balai=(6, 15, 19, 40), lobi=(9, 9.5, 10.5, 24))


def _pelat(m, a, b, c, v, nx=2, ny=2):
    """Bidang datar dari a, sisi b dan c; normal = b x c."""
    s, t = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny))
    p = a + s[..., None] * b + t[..., None] * c
    n = unit(np.cross(b, c))
    m.add(p, RUANG_K, v, np.broadcast_to(n, p.shape), p, False)


@lru_cache(None)
def ruang_(jenis):
    v, w, h, d = RUANG[jenis]
    z0 = LZ + .18

    def g(m):
        _pelat(m, V(-w, 0, z0 + d), V(2 * w, 0, 0), V(0, 0, -d), v, 9, 9)      # lantai
        _pelat(m, V(-w, h, z0), V(2 * w, 0, 0), V(0, 0, d), v, 9, 9)           # langit-langit
        _pelat(m, V(w, 0, z0 + d), V(-2 * w, 0, 0), V(0, h, 0), v, 9, 9)       # dinding jauh
        _pelat(m, V(-PX - .48, LT, z0), V(2 * PX + .96, 0, 0), V(0, h - LT, 0), v, 5, 3)
        q = np.random.default_rng(5 + v)
        if jenis == "penjara":
            for s in (-1, 1):
                for z in (5, 9.5, 14):                                         # sel berjeruji yang sudah terbuka
                    for i in range(6):
                        if not (i in (2, 3) and z != 9.5):
                            m.rod(V(s * (w - .25), .0, z - 1.5 + .6 * i), V(s * (w - .25), 6.2, z - 1.5 + .6 * i), .09, CAT, 83, 9)
                    kotak(m, V(s * (w - .25), 6.3, z), (.35, .35, 3.9), CAT, 83, eye3, .04)
                for z in (2.9, 7.3, 11.8):                                     # obor
                    c = V(s * (w - .55), 4.6, z)
                    m.rod(c - V(0, .8, 0), c, .11, CAT, 72, 9)
                    for j in range(3):
                        m.ball(c + V(0, .22 + .26 * j, 0), V(.24, .30, .24) * (1 - .25 * np.float64(j)), NYALA_K, (2, 2, 3)[j], n=11, m=8)
            for x, z in ((-3.2, 6), (3.4, 8), (-4.5, 12)):                     # rantai
                for j in range(9):
                    putar(m, V(x, h - .2 - .34 * j, z), [.13, .18, .13], [-.05, 0, .05], CAT, 82, tilt(pi / 2) @ rot(pi / 2 * (j % 2)), garis=.02, n=13)
        if jenis == "es":
            for i in range(34):
                x, z = q.uniform(-w + .6, w - .6), q.uniform(z0 + 1.5, z0 + d - .5)
                L = q.uniform(.8, 2.6)
                m.add(_kerucut(V(x, h, z), V(0, -L, 0), .28 + .12 * L), CAT, 89)
            for s in (-1, 1):
                for z in (5.5, 11, 16.5):
                    putar(m, V(s * (w - .8), 0, z), [.9, .95, .55, .50, .6, 1.0], [0, .3, 1.5, 7, 9, h], RUANG_K, 1.0, garis=.05, n=9)
        if jenis == "lava":
            for s in (-1, 1):
                for z in (5, 9, 13.5, 18):
                    L = q.uniform(2.2, 5.0)
                    m.add(_kerucut(V(s * q.uniform(5.2, 8), -.2, z), V(0, L, 0), .9), RUANG_K, 2)
                    m.add(_kerucut(V(s * q.uniform(4.5, 8), h, z + 1), V(0, -L * .8, 0), .8), RUANG_K, 2)
                _pelat(m, V(s * 6.8 - 1.5, .05, z0 + d - .5), V(3.0, 0, 0), V(0, 0, 1.5 - d), 7, 5, 9)       # sungai lava
        if jenis == "hutan":
            for i in range(30):
                x, z = q.uniform(-w + .3, w - .3), q.uniform(z0 + 3, z0 + d - .4)
                if abs(x) < 2.6 and z < 9:
                    continue
                for j in range(7):
                    a = 2 * pi * j / 7 + q.uniform(-.2, .2)
                    _daun(m, V(x, .1, z), V(sin(a), 1.1, cos(a)), q.uniform(1.6, 3.0), 84 + (i + j) % 2)
            for i in range(16):
                x, z, L = q.uniform(-w + .5, w - .5), q.uniform(z0 + 1, z0 + d - 1), q.uniform(1.5, 4)
                p = [V(x + .25 * sin(3 * u), h - L * u, z) for u in np.linspace(0, 1, 8)]
                for a, b in zip(p, p[1:]):
                    m.rod(a, b, .09, CAT, 22, 7)
        if jenis == "mandi":
            kotak(m, V(-4.4, 5.2, z0 + d - .2), (2.6, 2.6, .15), CAT, 89, eye3, .07)                         # cermin, pipa, rak handuk
            kotak(m, V(4.2, 4.6, z0 + d - .5), (2.6, .2, .7), CAT, 79, eye3, .04)
            for i, c in enumerate((7, 24, 25)):
                kotak(m, V(3.4 + .8 * i, 5.0, z0 + d - .5), (.62, .55, .5), CAT, c, eye3, .035)
            m.rod(V(2.3, 0, z0 + d - .5), V(2.3, 6.6, z0 + d - .5), .12, CAT, KUN, 9)
            m.rod(V(2.3, 6.6, z0 + d - .5), V(.9, 6.6, 9), .12, CAT, KUN, 9)
            putar(m, V(.9, 6.2, 9), [.05, .16, .55, .55], [.4, .3, .05, 0], CAT, KUN, garis=.03, n=17)
        if jenis == "kantor":
            for x, c in ((-4.6, 1), (4.6, 6)):                                 # lukisan, tanaman, dispenser air
                kotak(m, V(x, 5.0, z0 + d - .15), (2.2, 2.6, .12), CAT, KUN, eye3, .05)
                kotak(m, V(x, 5.0, z0 + d - .24), (1.8, 2.2, .08), CAT, c, eye3, .02)
                m.ball(V(x, 4.9, z0 + d - .30), (.5, .6, .06), CAT, 4, n=17, m=11)
            putar(m, V(-4.8, 0, 8.6), [.02, .55, .75, .78, .02], [0, .02, 1.2, 1.3, 1.31], CAT, 24, garis=.04, n=17)
            for j in range(9):
                a = 2 * pi * j / 9
                _daun(m, V(-4.8, 1.2, 8.6), V(.8 * sin(a), 1.3, .8 * cos(a)), 2.0, 84 + j % 2)
            kotak(m, V(4.9, 1.3, 8.9), (1.1, 2.6, 1.1), CAT, 4, eye3, .05)
            putar(m, V(4.9, 2.6, 8.9), [.2, .25, .48, .50, .02], [0, .15, .35, 1.4, 1.5], CAT, 24, garis=.04, n=17)
        if jenis == "lobi":
            for s in (-1, 1):
                for z in (8, 15, 22):
                    putar(m, V(s * (w - 1.2), 0, z), [.8, .8, .55, .5, .55, .9, .9], [0, .5, .7, 5, 9, 9.6, h], RUANG_K, 9.0, garis=.05, n=17)
                putar(m, V(s * 3.6, 0, 3.2), [.02, .42, .58, .60, .02], [0, .02, 1.0, 1.1, 1.11], CAT, KUN, garis=.04, n=17)
                for j in range(8):
                    a = 2 * pi * j / 8
                    _daun(m, V(s * 3.6, 1.0, 3.2), V(.7 * sin(a), 1.4, .7 * cos(a)), 1.5, 84 + j % 2)
            for i in range(17):                                                # tangga ke atas di dinding jauh
                x = -6.5 + .72 * i
                kotak(m, V(x, .20 + .42 * i, z0 + d - 1.9), (.74, .42, 3.4), CAT, 79 if i % 2 else 97, eye3, .035)
                kotak(m, V(x, .10 + .21 * i, z0 + d - 1.9), (.74, .20 + .42 * i, 3.1), CAT, 73, eye3, 0)
                m.rod(V(x, .4 + .42 * i, z0 + d - 3.5), V(x, 1.6 + .42 * i, z0 + d - 3.5), .05, CAT, KUN, 7)
            m.rod(V(-6.5, 1.6, z0 + d - 3.5), V(-6.5 + .72 * 16, 1.6 + .42 * 16, z0 + d - 3.5), .09, CAT, KUN, 9)
        if jenis == "balai":
            for s in (-1, 1):
                for z in (8, 15, 22, 29, 36):
                    putar(m, V(s * (w - 2.2), 0, z), [1.5, 1.5, 1.05, 1.0, 1.05, 1.6, 1.6], [0, .8, 1.1, 8, 16, 17, h], RUANG_K, 6.0, garis=.07, n=17)
                    c = V(s * (w - 3.6), 6.5, z)
                    for j in range(3):
                        m.ball(c + V(0, .40 * j, 0), V(.42, .5, .42) * (1 - .25 * np.float64(j)), NYALA_K, (5, 5, 3)[j], n=11, m=8)
    return Bentuk(g)


def _kerucut(c, d, r, n=9):
    a = np.linspace(0, 2 * pi, n)
    L = np.linalg.norm(d)
    q = np.array([[V(rr * sin(x), y, rr * cos(x)) for x in a] for rr, y in ((r, 0), (.6 * r, .35 * L), (.02, L))])
    return q @ align(unit(d)).T + c


def _daun(m, o, d, L, v):
    """Daun melengkung."""
    d = np.asarray(d, float)
    s = unit(np.cross(d, V(0, 1, 0)))
    t = np.linspace(0, 1, 8)
    p = o + L * (t[:, None] * unit(d) - .55 * (t ** 2)[:, None] * V(0, 1, 0))
    w = .22 * L * np.sin(pi * t ** .8) * .8 + .01
    q = np.stack((p - w[:, None] * s, p + .06 * V(0, 1, 0), p + w[:, None] * s), 1)
    for z in (1, -1):
        m.add(q[:, ::z], CAT, v, None, None, False)


@lru_cache(None)
def dinding_ruang(jenis, b):
    """b: 'kiri', 'kanan' = dinding samping; 'pkiri', 'pkanan' = dinding di sebelah pintu lift."""
    v, w, h, d = RUANG[jenis]
    z0 = LZ + .18
    if b == "kiri":
        return Bentuk(lambda m: _pelat(m, V(-w, 0, z0 + d), V(0, 0, -d), V(0, h, 0), v, 9, 9))
    if b == "kanan":
        return Bentuk(lambda m: _pelat(m, V(w, 0, z0), V(0, 0, d), V(0, h, 0), v, 9, 9))
    x0, x1 = (-w, -PX - .48) if b == "pkiri" else (PX + .48, w)
    return Bentuk(lambda m: _pelat(m, V(x0, 0, z0), V(x1 - x0, 0, 0), V(0, h, 0), v, 5, 9))


def ruang(m, jenis, sisi=1, tanpa=()):
    """sisi 1 = di depan lift, -1 = di belakang (kiri dan kanannya ikut terbalik)."""
    if HL.merekam():
        return
    R = eye3 if sisi > 0 else rot(pi)
    tabur(m, ruang_(jenis), V(0, 0, 0), R)
    for b in ("kiri", "kanan", "pkiri", "pkanan"):
        if b not in tanpa:
            tabur(m, dinding_ruang(jenis, b), V(0, 0, 0), R)


# ------------------------------------------------------------ lorong lift: dinding batu, rel kuningan, lampu, pintu tiap lantai
RL = 4.3


@lru_cache(None)
def ruas_lorong(j):
    """Satu lantai lorong setinggi TL, mulai y=0."""
    def g(m):
        for a in range(4):
            R = rot(a * pi / 2)
            s, t = np.meshgrid(np.linspace(-RL, RL, 7), np.linspace(0, TL, 7))
            p = np.stack((-s, t, 0 * s - RL), 2)
            p = p @ R.T
            m.add(p, LORONG_K, j % 3, np.broadcast_to(R @ V(0, 0, 1), p.shape), p, False)
            kotak(m, R @ V(0, .0, -RL + .12), (2 * RL, .55, .3), CAT, 96 if j % 2 else 94, R, .05)
        for d in (-1, 1):
            for z in (-1, 1):
                m.rod(V(d * (RL - .55), 0, z * 1.1), V(d * (RL - .55), TL, z * 1.1), .13, CAT, 82, 9)
            kotak(m, V(d * (RL - .25), TL / 2, 2.9), (.3, .7, .7), CAT, KUN, eye3, .05)
            m.ball(V(d * (RL - .48), TL / 2, 2.9), .30, NYALA_K, 0, n=13, m=9)
            kotak(m, V(d * (RL - .25), TL / 2, -2.9), (.3, .7, .7), CAT, KUN, eye3, .05)
            m.ball(V(d * (RL - .48), TL / 2, -2.9), .30, NYALA_K, 0, n=13, m=9)
        for s in (1, -1):                                                      # pintu lantai
            for d in (-1, 1):
                kotak(m, V(d * 1.0, .28 + 3.1, s * (RL - .1)), (1.96, 6.2, .14), CAT, 73, eye3, .04)
                kotak(m, V(d * 2.2, .28 + 3.2, s * (RL - .1)), (.35, 6.6, .22), CAT, KUN, eye3, .05)
            kotak(m, V(0, 6.85, s * (RL - .1)), (4.75, .55, .24), CAT, KUN, eye3, .05)
    return Bentuk(g)


def lorong_geser(m, s, atas=6, bawah=8):
    """Dinding lorong bergeser s ke atas (s negatif: ke bawah); tokohnya tetap di dekat y=0."""
    if HL.merekam():
        return
    k = int(np.floor(-s / TL))
    for i in range(k - bawah, k + atas + 1):
        tabur(m, ruas_lorong(i % 6), V(0, i * TL + s, 0), eye3)
    for y in ((k - bawah) * TL + s, (k + atas + 1) * TL + s):                  # ujung lorong tenggelam dalam gelap
        kotak(m, V(0, y, 0), (2 * RL, .2, 2 * RL), CAT, 43, eye3, 0)


def lorong(m, y, atas=7, bawah=7, lewat=()):
    """Lorong di sekitar tinggi y."""
    k = int(np.floor(y / TL))
    for i in range(k - bawah, k + atas + 1):
        if i not in lewat:
            tabur(m, ruas_lorong(i % 6), V(0, i * TL, 0), eye3)


# ------------------------------------------------------------ dunia tetap: ruang takhta, lobi, menara dari luar
def _ruang_besar(m, c, w, h, z0, z1, v, tanpa_lantai=None):
    a = lambda x, y, z: c + V(x, y, z)
    d = z1 - z0
    _pelat(m, a(-w, h, z0), V(2 * w, 0, 0), V(0, 0, d), v, 9, 9)
    _pelat(m, a(-w, 0, z1), V(0, 0, -d), V(0, h, 0), v, 9, 9)
    _pelat(m, a(w, 0, z0), V(0, 0, d), V(0, h, 0), v, 9, 9)
    _pelat(m, a(w, 0, z1), V(-2 * w, 0, 0), V(0, h, 0), v, 9, 9)
    for x0, x1 in ((-w, -PX - .48), (PX + .48, w)):
        _pelat(m, a(x0, 0, z0), V(x1 - x0, 0, 0), V(0, h, 0), v, 5, 9)
    _pelat(m, a(-PX - .48, LT, z0), V(2 * PX + .96, 0, 0), V(0, h - LT, 0), v, 5, 3)


@lru_cache(None)
def takhta_():
    return Bentuk(_takhta)


@lru_cache(None)
def luar_():
    return Bentuk(_luar)


def dunia(m):
    kotak(m, V(0, -4000, 0), (1, 1, 1), CAT, 4)


def _takhta(m):
    _ruang_besar(m, XT, 17, 20, -16, 22, 8)                                    # takhta: lantainya digambar tersendiri karena nanti jebol
    for s in (-1, 1):
        for z in (-12, -5, 2, 9, 16):
            o = XT + V(s * 14.2, 0, z)
            putar(m, o, [1.5, 1.5, 1.05, 1.0, 1.05, 1.6, 1.6], [0, .8, 1.1, 8, 17, 18, 20], RUANG_K, 8.0, garis=.07, n=17)
            m.rod(o + V(-s * .9, 5.3, 0), o + V(-s * 1.4, 5.55, 0), .09, CAT, 13, 9)                             # dudukan obor
            putar(m, o + V(-s * 1.4, 5.5, 0), [.10, .34, .44], [0, .22, .62], CAT, KUN, garis=.05, n=15)
            for j in range(3):
                m.ball(o + V(-s * 1.4, 6.4 + .42 * j, 0), V(.42, .5, .42) * (1 - .25 * np.float64(j)), NYALA_K, (0, 0, 3)[j], n=11, m=8)
            kotak(m, XT + V(s * 16.9, 10.5, z + 3.5), (.15, 9, 3.0), NYALA_K, 6, eye3, 0)                    # jendela tinggi berwarna
            for y in (7.5, 10.5, 13.5):
                kotak(m, XT + V(s * 16.8, y, z + 3.5), (.2, .25, 3.0), CAT, 75, eye3, .03)
            kotak(m, XT + V(s * 16.8, 10.5, z + 3.5), (.2, 9, .25), CAT, 75, eye3, .03)
    for i in range(3):                                                         # panggung dan takhta
        kotak(m, XT + V(0, .3 + .5 * i, 18 + .8 * i), (11 - 2 * i, .6, 7 - 1.6 * i), CAT, (95, 2, 95)[i], eye3, .05)
    o = XT + V(0, 1.6, 19.6)
    kotak(m, o + V(0, 1.0, 0), (3.6, 2.0, 2.2), CAT, 75, eye3, .06)
    kotak(m, o + V(0, 4.0, 1.0), (3.6, 7.5, .6), CAT, 75, eye3, .06)
    kotak(m, o + V(0, 4.0, .64), (2.7, 6.2, .2), CAT, 63, eye3, .04)
    for d in (-1, 1):
        kotak(m, o + V(1.9 * d, 2.2, 0), (.5, 2.6, 2.2), CAT, KUN, eye3, .05)
        p = [o + V(d * (1.3 + 1.5 * sin(2.0 * u)), 7.6 + 3.2 * u, 1.0) for u in np.linspace(0, 1, 9)]
        for i, (a, b) in enumerate(zip(p, p[1:])):
            m.rod(a, b, .42 * (1 - .105 * i), CAT, 79, 11)
            m.rod(a, b, .42 * (1 - .105 * i) + .06, 3, 0, 11)


def _luar(m):
    o = XM
    a = np.linspace(0, 2 * pi, 9)
    for i in range(14):
        r, y = 9.5 - .30 * i, 8.0 * i - 46
        putar(m, o + V(0, y, 0), [r, r, r + .9, r + .9, r - .1], [0, 6.4, 6.7, 7.7, 8.0], CAT, 36 if i % 2 else 45, rot(.39), garis=.12, n=9)
        for j in range(8):
            b = 2 * pi * j / 8 + .39 + pi / 8
            kotak(m, o + V((r * .93) * sin(b), y + 3.2, (r * .93) * cos(b)), (1.5, 3.2, .5), NYALA_K, 0 if (i * 3 + j) % 4 else 5, rot(b), .10)
    y = 8.0 * 14 - 46
    putar(m, o + V(0, y, 0), [6.2, 8.0, 8.0, 6.5], [0, 2, 4.0, 4.2], CAT, 45, rot(.39), garis=.12, n=9)
    for j in range(8):
        b = 2 * pi * j / 8 + .39
        m.add(_kerucut(o + V(7.0 * sin(b), y + 4, 7.0 * cos(b)), V(.5 * sin(b), 5.5, .5 * cos(b)), .9), CAT, 79)


def langit_m(m):
    q = roundmesh(61, 31)
    m.add(m.eye + 780 * q, LANGIT_M, 0, -q, q)


@lru_cache(None)
def _bongkah(j):
    q = np.random.default_rng(60 + j).random(6)

    def g(m):
        b = roundmesh(9, 7)
        b = np.sign(b) * np.abs(b) ** .55
        b = b * (1 + .13 * np.sin(5 * b[..., :1] + 6 * q[0]) * np.sin(4 * b[..., 1:2] + 6 * q[1]))
        nn = normals(b)
        m.add(b, CAT, (36, 45, 30)[j % 3], nn, b * 2)
        m.add(b + .06 * nn, 3, n=nn)
    return Bentuk(g)


__all__ = [n for n in dir() if not n.startswith("__")]
