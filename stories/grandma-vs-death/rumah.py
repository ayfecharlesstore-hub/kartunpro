"""Rumah nenek di puncak bukit berkabut: beranda, ruang dalam, dan atap datar tempat bertarung."""
from functools import lru_cache
from math import cos, pi, sin

import engine.renderer as ER
import moderngl as gl
import numpy as np
from benda import kotak, tempel  # noqa: F401
from engine.core import Mesh, V, align, ease, eye3, lerp, normals, roll, rot, roundmesh, tilt, unit, up
from potong import Bentuk, iris, putaran, tabur
from tokoh import CAT, HITAM, S, bola, putar

LANGIT_K, PIJAR_, KABUT_K, RUMPUT_K, SIRAP_K, DINDING_K, LANTAI_K, KERTAS_K, KAYU_K, JUBAH_K = range(310, 320)
PILAR_ADA = {}                                                                 # nama bidikan -> fungsi(mesh) benda yang ikut peta bayangan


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


BULAN_ARAH = unit(V(-.78, .34, .56))
XR, ZR, TR = 6.5, -10.0, 5.6                                                   # setengah lebar, dinding belakang, tinggi dinding
YD = 8.6                                                                       # tinggi dek atap
DX, DZ0, DZ1 = 5.9, -8.4, -1.6                                                 # batas dek
LUB = V(-1.6, YD, -4.6)                                                        # lubang di atap
PAL = V(3.3, YD, -6.6)                                                         # tingkap tempat Tommy naik
KAYU, KAYU_T, BATA_V, KREM_V = 31, 14, 9, 4


def kisi(m, x, z, f, k, v=0):
    X, Z = np.meshgrid(x, z)
    p = np.stack((X, f(X, Z), Z), 2)
    n = normals(p, False)
    if n[len(z) // 2, len(x) // 2, 1] < 0:
        p, n = p[:, ::-1], -n[:, ::-1]
    m.add(p, k, v, n, p)


def bidang(m, a, u, v, k, w=0, nu=2, nv=2, q=None):
    """Lembar datar: sudut a, sisi u dan v; normal = u x v. q = koordinat tempel (0..1, 0..1) -> (x, y)."""
    s, t = np.linspace(0, 1, nu)[None, :, None], np.linspace(0, 1, nv)[:, None, None]
    p = np.asarray(a, float) + s * np.asarray(u, float) + t * np.asarray(v, float)
    n = np.broadcast_to(unit(np.cross(u, v)), p.shape)
    Q = p if q is None else np.stack((q[0] * np.broadcast_to(s[..., 0], p.shape[:2]), q[1] * np.broadcast_to(t[..., 0], p.shape[:2]), 0 * p[..., 0]), 2)
    d = np.cross(p[0, 1] - p[0, 0], p[1, 0] - p[0, 0])
    m.add(p, k, w, n, Q)


def langit_(m):
    q = roundmesh(61, 31)
    m.add(m.eye + 780 * q, LANGIT_K, 0, -q, q)


def bukit(x, z):
    r = np.hypot(x, .85 * (z + 4))
    return -.55 - .020 * np.maximum(0, r - 10) ** 2 + .22 * np.sin(.5 * x + 1) * np.sin(.43 * z) * np.clip((r - 9) / 4, 0, 1)


def pohon(m, o, h, benih=0, yaw=0.0):
    """Pohon tua tak berdaun."""
    g = np.random.default_rng(benih)

    def dahan(a, d, L, r, n):
        b = a + d * L * .5 + g.normal(size=3) * L * .06
        c = b + unit(d + g.normal(size=3) * .30) * L * .5
        for p, q, x in ((a, b, r), (b, c, r * .74)):
            m.rod(p, q, x, CAT, 85 - 42, 7)
            m.rod(p, q, x + .035, 3, 0, 7)
            m.ball(q, x * .9, CAT, 43, n=8, m=6)
        if n:
            for j in range(3 if n > 1 else 2):
                e = unit(d + g.normal(size=3) * .75 + V(0, .25, 0))
                dahan(lerp(b, c, .35 + .3 * j), e, L * .62, r * .55, n - 1)
    dahan(np.asarray(o, float), unit(V(.12 * sin(yaw), 1, .12 * cos(yaw))), h, h * .055, 3)


def dunia(m):
    s = np.unique(np.r_[np.arange(-460, -60, 40), np.arange(-60, 61, 3.0), np.arange(60, 461, 40)])
    kisi(m, s, s, lambda x, z: -11.5 + 1.1 * np.sin(.08 * x + np.sin(.05 * z)) * np.sin(.07 * z + 1) + .5 * np.sin(.19 * x - .13 * z), KABUT_K)
    g = np.linspace(-36, 36, 61)
    kisi(m, g, g - 4, bukit, RUMPUT_K)
    for j, (x, z, h, r) in enumerate(((-120, 130, 30, 34), (-200, 60, 40, 46), (60, 190, 36, 48), (150, -80, 34, 44), (-60, -190, 40, 52), (-170, -80, 30, 40), (110, 110, 28, 36), (20, -150, 26, 36))):      # bukit jauh yang muncul dari kabut
        a, t = np.linspace(0, 2 * pi, 33)[None], np.linspace(0, 1, 9)[:, None]
        rr = r * np.cos(t * pi / 2) * (1 + .10 * np.sin(3 * a + j))
        p = np.stack((x + rr * np.sin(a), -14 + h * np.sin(t * pi / 2) * .8 + 0 * a, z + rr * np.cos(a)), 2)
        m.add(p, RUMPUT_K, 0, normals(p), p)
    for i, (x, z, h) in enumerate(((-10.5, 4.5, 5.2), (11.5, -1.5, 6.0), (9.5, 8.5, 4.0), (-12.5, -10, 5.4), (10.5, -14, 5.0))):
        pohon(m, V(x, float(bukit(x, z)) - .3, z), h, i + 3, i * 2.0)
    for i in range(9):                                                         # jalan setapak batu
        z = 4.6 + 1.15 * i
        x = .35 * sin(1.3 * i)
        putar(m, V(x, float(bukit(x, z)) - .02, z), [.01, .52, .60, .58], [.10, .10, .04, -.10], CAT, 12, rot(i), .8, .03, 15)
    for d in (-1, 1):                                                          # pagar
        for i in range(13):
            x, z = d * (1.7 + .78 * i), 10.6
            y = float(bukit(x, z))
            kotak(m, V(x, y + .55, z), (.30, 1.3, .10), CAT, 28, roll(.05 * sin(5 * i)), .03)
        for h in (.35, .85):
            m.rod(V(d * 1.5, float(bukit(1.5, 10.6)) + h, 10.72), V(d * 11.2, float(bukit(11, 10.6)) + h, 10.72), .07, CAT, 28, 7)
    o = V(2.3, float(bukit(2.3, 9.4)), 9.4)                                     # kotak surat
    m.rod(o - V(0, .3, 0), o + V(0, 1.5, 0), .09, CAT, KAYU_T, 8)
    kotak(m, o + V(0, 1.75, 0), (.55, .50, .85), CAT, 0, rot(.3), .035)


# ------------------------------------------------------------ rumah
def _dinding_luar(m, pintu=True):
    V0 = 53
    for d in (-1, 1):                                                          # samping
        kotak(m, V(d * (XR + .08), TR / 2, ZR / 2), (.16, TR, -ZR + .3), DINDING_K, V0, garis=.04)
        for z in (-3, -7):
            jendela(m, V(d * (XR + .19), 2.9, z), rot(d * pi / 2))
        kotak(m, V(d * (XR + .05), TR / 2, .08), (.34, TR, .34), CAT, KREM_V, garis=.04)
    for a, b, y0, y1 in ((-XR, -1.25, 0, TR), (1.25, XR, 0, TR), (-1.25, 1.25, 4.35, TR)):
        kotak(m, V((a + b) / 2, (y0 + y1) / 2, .08), (b - a, y1 - y0, .16), DINDING_K, V0, garis=.0)
    kotak(m, V(0, TR / 2, ZR - .08), (2 * XR, TR, .16), DINDING_K, V0, garis=.04)
    for x in (-3.9, 3.9):
        jendela(m, V(x, 2.9, .19), eye3)
    for d in (-1, 1):                                                          # kusen pintu
        kotak(m, V(d * 1.36, 2.2, .10), (.26, 4.5, .34), CAT, KREM_V, garis=.035)
    kotak(m, V(0, 4.50, .10), (3.05, .30, .36), CAT, KREM_V, garis=.035)


def jendela(m, c, R):
    kotak(m, c, (1.75, 2.0, .05), PIJAR_, 1, R, 0)
    for x in (-.92, 0, .92):
        kotak(m, c + R @ V(x, 0, .05), (.13 if x else .08, 2.2, .14), CAT, KREM_V, R, .03)
    for y in (-1.05, 0, 1.05):
        kotak(m, c + R @ V(0, y, .05), (2.1 if y else 1.8, .13 if y else .08, .15), CAT, KREM_V, R, .03)


def daun_pintu(m, buka):
    """Pintu merah berengsel di kiri, membuka ke dalam; buka = radian."""
    R = rot(buka)
    o = V(-1.22, 0, .02)
    c = lambda x, y, z: o + R @ V(x, y, z)
    kotak(m, c(1.22, 2.16, 0), (2.40, 4.28, .14), CAT, 52, R, .03)
    for x in (.62, 1.82):
        for y, h in ((1.15, 1.5), (3.05, 1.7)):
            kotak(m, c(x, y, .0), (.86, h, .20), CAT, 0, R, .025)
    for z in (.16, -.16):
        bola(m, c(2.20, 2.05, z), .11, CAT, eye3, .02, 33)
    bola(m, c(1.22, 3.05, .14), V(.16, .20, .05), CAT, R, .02, 33)


def beranda(m, lentera=True):
    """Lantai, tiang, atap kecil, keset, lentera."""
    kotak(m, V(0, -.12, 2.3), (8.4, .24, 4.5), KAYU_K, KAYU, garis=.04)
    for i in range(3):
        kotak(m, V(0, -.22 - .16 * i, 4.75 + .42 * i), (3.4, .16, .46), KAYU_K, KAYU_T + 0, garis=.03)
    for x in (-4.0, 4.0):
        kotak(m, V(x, 2.95, 4.3), (.26, 5.9, .26), CAT, KREM_V, garis=.035)
        for y in (1.1, .35) if x < 0 else ():
            kotak(m, V(x, y, 2.2), (.10, .14, 4.2), CAT, KREM_V, garis=.03)
        for z in np.arange(.6, 4.2, .55) if x < 0 else ():
            kotak(m, V(x, .7, z), (.09, .8, .09), CAT, KREM_V, garis=.025)
    u = V(0, -.75, 5.2)
    bidang(m, V(-4.7, 6.45, -.0), V(9.4, 0, 0), u, SIRAP_K, 0, q=(9.4, 5.3))
    bidang(m, V(-4.7, 6.33, -.0) + u, V(9.4, 0, 0), -u, KAYU_K, KAYU)
    kotak(m, V(0, 5.58, 5.2), (9.5, .22, .14), CAT, KREM_V, garis=.035)
    kotak(m, V(0, .03, 1.05), (2.0, .06, 1.1), CAT, 22, garis=.02)               # keset
    for x in (-.72, -.36, 0, .36, .72):
        kotak(m, V(x, .065, 1.05), (.10, .02, .7), CAT, 23, garis=0)
    if lentera:
        c = V(2.05, 3.55, .42)
        kotak(m, c + V(0, .45, -.18), (.12, .12, .5), CAT, 43, garis=.02)
        bola(m, c, V(.20, .27, .20), PIJAR_, eye3, .03, 1, 15, 10)
        for y in (-.30, .30):
            putar(m, c + V(0, y, 0), [.01, .22, .22, .01], [-.05, -.04, .04, .05], CAT, 43, garis=.02, n=15)


def _atap(m, lubang=0.0):
    """Atap mansard: sisi miring dan dek datar. lubang 0..1 = sudah jebol."""
    e = .75
    A, Bb = V(-XR - e, TR - .15, e + .1), V(XR + e, TR - .15, ZR - e)
    for a, b, n in ((V(A[0], A[1], A[2]), V(Bb[0], A[1], A[2]), 0), (V(Bb[0], A[1], A[2]), V(Bb[0], A[1], Bb[2]), 1), (V(Bb[0], A[1], Bb[2]), V(A[0], A[1], Bb[2]), 2), (V(A[0], A[1], Bb[2]), V(A[0], A[1], A[2]), 3)):
        dek = (V(-DX, YD, DZ1), V(DX, YD, DZ1), V(DX, YD, DZ0), V(-DX, YD, DZ0))
        c, d = dek[n], dek[(n + 1) % 4]
        s, t = np.linspace(0, 1, 13)[None, :, None], np.linspace(0, 1, 5)[:, None, None]
        p = lerp(a + s * (b - a), c + s * (d - c), t)
        nn = np.broadcast_to(unit(np.cross(b - a, c - a)), p.shape)
        L, H = np.linalg.norm(b - a), np.linalg.norm(c - a)
        Q = np.stack((L * np.broadcast_to(s[..., 0], p.shape[:2]), H * (1 - np.broadcast_to(t[..., 0], p.shape[:2])), 0 * p[..., 0]), 2)
        m.add(p, SIRAP_K, 0, nn, Q)
        q = (b - a)
        kotak(m, .5 * (a + b) - V(0, .10, 0), (abs(q[0]) + .16, .22, abs(q[2]) + .16), CAT, KREM_V, garis=.03)
        q = (d - c)
        kotak(m, .5 * (c + d) + V(0, .05, 0), (abs(q[0]) + .22, .24, abs(q[2]) + .22), CAT, 43, garis=.035)
    x, z = np.linspace(-DX, DX, 48), np.linspace(DZ0, DZ1, 30)
    X, Z = np.meshgrid(x, z)
    if lubang > 0:                                                             # titik di tepi lubang ditarik ke lingkaran
        a = np.arctan2(Z - LUB[2], X - LUB[0])
        rr = 1.45 + .22 * np.sin(5 * a + 1) + .14 * np.sin(9 * a)
        d = np.hypot(X - LUB[0], Z - LUB[2])
        w = d < rr
        X, Z = np.where(w, LUB[0] + rr * np.cos(a), X), np.where(w, LUB[2] + rr * np.sin(a), Z)
    p = np.stack((X, 0 * X + YD, Z), 2)[::-1]
    n = np.broadcast_to(V(0, 1, 0), p.shape)
    Q = np.stack((p[..., 0], p[..., 2], 0 * X), 2)
    if lubang > 0:
        w = w[::-1]
        for i in range(p.shape[0] - 1):                                        # per baris, kotak yang seluruh sudutnya di dalam lubang dibuang
            j0 = 0
            kosong = w[i, :-1] & w[i, 1:] & w[i + 1, :-1] & w[i + 1, 1:]
            for j in list(np.where(kosong)[0]) + [p.shape[1] - 1]:
                if j > j0:
                    m.add(p[i:i + 2, j0:j + 1], SIRAP_K, 0, n[i:i + 2, j0:j + 1], Q[i:i + 2, j0:j + 1])
                j0 = j + 1
        g = np.random.default_rng(5)
        for i in range(22):                                                    # papan patah di tepi lubang
            a = 2 * pi * (i + g.uniform(-.3, .3)) / 22
            r = 1.45 + .22 * sin(5 * a + 1) + .14 * sin(9 * a)
            c = LUB + V((r + .05) * cos(a), .02, (r + .05) * sin(a))
            d = unit(V(-cos(a), g.uniform(.25, 1.3), -sin(a)))
            m.rod(c - .2 * d, c + d * g.uniform(.25, .75), .075, CAT, KAYU, 5)
            m.rod(c - .2 * d, c + d * g.uniform(.25, .75), .105, 3, 0, 5)
        a = np.linspace(0, 2 * pi, 41)                                         # bagian dalam lubang: cahaya hangat dari bawah
        r = 1.5 + .22 * np.sin(5 * a + 1) + .14 * np.sin(9 * a)
        p = np.array([[LUB + V(k * r_ * cos(b), -1.1, k * r_ * sin(b)) for b, r_ in zip(a, r)] for k in (.01, 1.25)])
        m.add(p, PIJAR_, 1, np.broadcast_to(V(0, 1, 0), p.shape), p)
        m.add(p[::-1], PIJAR_, 1, np.broadcast_to(V(0, 1, 0), p.shape), p)
        p = np.array([[LUB + V(r_ * cos(b), y, r_ * sin(b)) for b, r_ in zip(a, r)] for y in (-1.1, .0)])
        m.add(p, KAYU_K, KAYU, normals(p), p)
        m.add(p[:, ::-1], KAYU_K, KAYU, normals(p[:, ::-1]), p)
    else:
        m.add(p, SIRAP_K, 0, n, Q)
    c = V(4.7, YD, -3.3)                                                       # cerobong
    kotak(m, c + V(0, 1.5, 0), (1.15, 3.4, 1.15), KAYU_K, 52, garis=.05)
    kotak(m, c + V(0, 3.3, 0), (1.42, .28, 1.42), KAYU_K, 9, garis=.05)
    for d in (-.25, .25):
        putar(m, c + V(d, 3.4, 0), [.17, .19, .15], [0, .45, .46], CAT, 39, garis=.03, n=13)
    tingkap(m, 0)


def tingkap(m, buka):
    for d in (-1, 1):
        kotak(m, PAL + V(.66 * d, .10, 0), (.14, .26, 1.45), CAT, KREM_V, garis=.03)
        kotak(m, PAL + V(0, .10, .66 * d), (1.45, .26, .14), CAT, KREM_V, garis=.03)


def tutup_tingkap(m, buka):
    R = tilt(-buka)
    c = PAL + V(0, .25, -.72)
    kotak(m, c + R @ V(0, .04, .72), (1.36, .10, 1.44), CAT, 53, R, .03)
    kotak(m, c + R @ V(0, .10, .72), (.9, .06, .95), PIJAR_, 1, R, .02)


def kursi(m, o, yaw, v=KAYU):
    R = rot(yaw)
    P = lambda x, y, z: o + R @ V(x, y, z)
    kotak(m, P(0, .98, 0), (.95, .12, .90), KAYU_K, v, R, .03)
    for x in (-.40, .40):
        for z in (-.38, .38):
            kotak(m, P(x, .48, z), (.11, .96, .11), KAYU_K, v, R, .025)
        kotak(m, P(x, 1.65, -.40), (.11, 1.4, .11), KAYU_K, v, R, .025)
    for y in (1.55, 2.0):
        kotak(m, P(0, y, -.40), (.80, .22, .08), KAYU_K, v, R, .025)


MEJA = V(2.6, 0, -6.4)


def perabot(m, meja=True):
    """Isi rumah; semua menempel di tepi supaya tengahnya lega."""
    bidang(m, V(-XR, .0, 0), V(2 * XR, 0, 0), V(0, 0, ZR), LANTAI_K, 0)
    for a, u in ((V(-XR + .04, 0, 0), V(0, 0, ZR)), (V(XR - .04, 0, ZR), V(0, 0, -ZR)), (V(-XR, 0, ZR + .04), V(2 * XR, 0, 0))):
        bidang(m, a, V(0, TR, 0), u, KERTAS_K) if False else bidang(m, a, u, V(0, TR, 0), KERTAS_K)
    for a, b, y0 in ((-XR, -1.25, 0), (1.25, XR, 0), (-1.25, 1.25, 4.35)):
        bidang(m, V(b, y0, -.02), V(a - b, 0, 0), V(0, TR - y0, 0), KERTAS_K)
    bidang(m, V(-XR, TR - .02, ZR), V(2 * XR, 0, 0), V(0, 0, -ZR), KAYU_K, 20)
    for z in (-2, -5, -8):
        kotak(m, V(0, TR - .22, z), (2 * XR, .40, .36), KAYU_K, KAYU_T, garis=.03)
    for d in (-1, 1):
        kotak(m, V(d * 1.36, 2.2, -.08), (.26, 4.5, .20), CAT, KREM_V, garis=.03)
    a = np.linspace(0, 2 * pi, 49)[None]                                        # permadani bundar
    for r0, r1, v, y in ((.01, 2.7, 0, .03), (.01, 2.3, 4, .035), (.01, 1.9, 5, .04), (.01, .9, 2, .045)):
        q = np.array([r0, r1])[:, None]
        p = np.stack((-.4 + q * np.sin(a), 0 * a * q + y, -4.4 + q * np.cos(a)), 2)
        m.add(p, CAT, v, np.broadcast_to(V(0, 1, 0), p.shape), p)
    c = V(-XR + .55, 0, -5.0)                                                  # perapian di kiri
    kotak(m, c + V(0, 1.3, 0), (1.1, 2.6, 3.2), KAYU_K, 9, garis=.04)
    kotak(m, c + V(.1, 2.7, 0), (1.4, .24, 3.7), KAYU_K, KAYU, garis=.035)
    kotak(m, c + V(0, 4.2, 0), (.8, 2.8, 2.0), KAYU_K, 9, garis=.04)
    kotak(m, c + V(.52, .85, 0), (.12, 1.5, 1.9), CAT, 13, garis=.02)
    for j, (z, v) in enumerate(((-1.2, 5), (-.4, 33), (.5, 7), (1.2, 42))):       # bingkai foto
        kotak(m, c + V(.15, 3.15, z), (.08, .62, .50), CAT, KAYU_T, rot(.1), .02)
        kotak(m, c + V(.20, 3.15, z), (.06, .48, .36), CAT, v, rot(.1), 0)
    o = V(-3.2, 0, ZR + .65)                                                   # dapur di belakang
    kotak(m, o + V(0, .85, 0), (5.2, 1.7, 1.2), KAYU_K, 53, garis=.04)
    kotak(m, o + V(0, 1.78, .03), (5.4, .16, 1.34), CAT, 15, garis=.03)
    for x in (-2.0, -.9, .9, 2.0):
        kotak(m, o + V(x, .88, .61), (.85, 1.3, .06), CAT, 47, garis=.02)
        bola(m, o + V(x + .28, 1.05, .68), .06, CAT, eye3, .015, 33)
    kotak(m, o + V(0, .92, .62), (.95, 1.35, .05), CAT, 29, garis=.02)
    kotak(m, o + V(0, 4.0, -.15), (5.0, 1.3, .8), KAYU_K, 53, garis=.04)
    for x in (-1.7, -.55, .55, 1.7):
        kotak(m, o + V(x, 4.0, .27), (.95, 1.05, .06), CAT, 47, garis=.02)
    putar(m, o + V(0, 1.86, .05), [.01, .42, .46, .46, .42], [0, 0, .06, .55, .56], CAT, 0, garis=.03, n=21)      # panci
    for d in (-1, 1):
        m.rod(o + V(.44 * d, 2.25, .05), o + V(.62 * d, 2.25, .05), .06, CAT, 29, 7)
    c = V(5.2, 0, -1.9)                                                        # tv dan kursi malas
    kotak(m, c + V(.3, .55, 0), (1.0, 1.1, 1.9), KAYU_K, KAYU_T, garis=.035)
    kotak(m, c + V(.3, 1.75, 0), (1.0, 1.25, 1.6), CAT, 57, garis=.04)
    kotak(m, c + V(-.22, 1.80, .12), (.05, .92, 1.10), PIJAR_, 4, garis=.03)
    for d in (-1, 1):
        m.rod(c + V(.3, 2.35, 0), c + V(.3, 3.05, .45 * d), .025, CAT, 29, 6)
    jamdinding(m, V(.9, 3.9, ZR + .05))
    for x, y, v in ((3.6, 3.5, 5), (5.2, 3.3, 7)):
        kotak(m, V(x, y, ZR + .05), (1.1, 1.3, .08), CAT, KAYU_T, garis=.03)
        kotak(m, V(x, y, ZR + .10), (.86, 1.05, .05), CAT, v, garis=0)
        bola(m, V(x, y - .05, ZR + .14), V(.24, .28, .03), CAT, eye3, 0, 49)
    m.rod(V(0, TR, -5), V(0, 4.55, -5), .03, CAT, 29, 6)                         # lampu gantung
    putar(m, V(0, 4.1, -5), [.10, .28, .62, .60], [.50, .46, .0, -.02], CAT, 0, garis=.03, n=25)
    bola(m, V(0, 4.08, -5), .20, PIJAR_, eye3, 0, 1)
    if meja:
        perangkat_makan(m)


def jamdinding(m, c):
    R = tilt(pi / 2)
    putar(m, c, [.01, .55, .62, .62], [.12, .12, .08, 0], CAT, KAYU_T, R, 1, .03, 25)
    putar(m, c, [.01, .48, .48], [.15, .15, .10], CAT, 15, R, 1, 0, 25)
    for a, L in ((.0, .38), (2.1, .26)):
        m.rod(c + V(0, 0, .18), c + V(L * sin(a), L * cos(a), .18), .03, HITAM, 0, 6)


def perangkat_makan(m, mangkuk=True):
    o = MEJA
    putar(m, o, [.01, 1.55, 1.62, 1.55, .01], [1.50, 1.50, 1.58, 1.66, 1.66], KAYU_K, KAYU, garis=.04, n=37)
    putar(m, o, [.75, .60, .18, .15, .24], [.0, .08, .22, 1.2, 1.5], KAYU_K, KAYU_T, garis=.035, n=19)
    for a in (-2.1, 2.1):
        kursi(m, o + 1.95 * V(sin(a), 0, cos(a)) * (1 if a else 1), a + pi)


@lru_cache(None)
def _b_atap(l):
    return Bentuk(lambda m: _atap(m, l))


@lru_cache(None)
def _b_luar():
    return Bentuk(lambda m: (_dinding_luar(m), beranda(m)))


@lru_cache(None)
def _b_dalam(meja):
    return Bentuk(lambda m: perabot(m, meja))


_0 = V(0, 0, 0)


def rumah(m, pintu=0.0, dalam=True, atap=0.0, tutup=0.0, meja=False, tanpa_atap=False):
    tabur(m, _b_luar(), _0, eye3)
    if dalam:
        tabur(m, _b_dalam(meja), _0, eye3)
    if not tanpa_atap:
        tabur(m, _b_atap(float(atap > 0)), _0, eye3)
        tutup_tingkap(m, tutup)
    daun_pintu(m, pintu)
