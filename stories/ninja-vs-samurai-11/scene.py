"""The Last War Between Ninja and Samurai (Part 11): tujuh pasukan menyerbu markas tujuh dosa, dan jebakan Pride. Cerita fiksi, serius.
Tempat: medan perang MP (0,0,0), kuil segel KL."""
import sys
from functools import lru_cache
from math import cos, exp, pi, sin
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "umum"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine.animation import steps  # noqa: E402
from engine.camera import Shot  # noqa: E402
from engine.core import V, ease, eye3, lerp, roll, rot, roundmesh, tilt, unit, up  # noqa: E402
from engine.lighting import SUNS  # noqa: E402
from engine.scene import Scene  # noqa: E402
import tokoh as K_  # noqa: E402
from alam import *  # noqa: E402,F403
from shaolin import *  # noqa: E402,F403
from dosa import *  # noqa: E402,F403
from tokoh import bicara  # noqa: E402
from rekam import *  # noqa: E402,F403
from monster import *  # noqa: E402,F403
from emas import *  # noqa: E402,F403
from jepang import kerumunan as gerombolan  # noqa: E402
from scipy.interpolate import PchipInterpolator  # noqa: E402
from engine.core import Mesh  # noqa: E402

SUNS.update(rawa=((-0.45, 0.50, 0.74), 0.15, 0.70), rawa_=((0.40, 0.50, -0.76), 0.15, 0.70), fajar4=((0.50, 0.46, 0.73), 0.30, 0.0), neraka=((-0.30, 0.42, 0.86), 0.55, 0.0), neraka_=((0.30, 0.42, -0.86), 0.55, 0.0), kuil=((0.46, 0.62, 0.64), 0.30, 0.0), kuil_=((-0.46, 0.62, -0.64), 0.30, 0.0), abu=((-0.42, 0.50, 0.75), 0.30, 0.30), abu_=((0.42, 0.50, -0.75), 0.30, 0.30), danau=((-0.35, 0.55, 0.76), 0.10, 0.52), danau_=((0.35, 0.55, -0.76), 0.10, 0.52), gugur=((-0.48, 0.42, 0.77), 0.62, 0.0), gugur_=((0.48, 0.42, -0.77), 0.62, 0.0), malam=((0.36, 0.55, 0.75), 0.0, 0.94), malam_=((-0.36, 0.55, -0.75), 0.0, 0.94), fajar=((0.62, 0.34, 0.70), 0.45, 0.30))
DN = DM = AB = V(-1000.0, 0, 0)                                                # semua pertarungan terjadi di medan abu
KL, MN = V(0, 0, 1000.0), V(0, 0, -1000.0)
BARAT, TIMUR = -pi / 2, pi / 2


# pemangkasan jeda (detik cerita yang dibuang tepat sebelum sebuah adegan) dan tambahan waktu untuk pertarungan
PANGKAS = {"seru11_": 4.033}
LAMBAT = {}
KUNCI = {}
GESER, _jalan = {}, [0.0]


def bidik(nama, kunci, cahaya="noon", pusat=(0, 0, 0), lebar=30, sd=0.22, fast=(), rush=()):
    _jalan[0] = round(_jalan[0] + PANGKAS.get(nama, 0.0), 3)                   # adegan ditulis dengan detik lama, tayang bergeser
    g = GESER[nama] = _jalan[0]
    f_ = getattr(kunci, "f", None)                                             # lengkung polinom: diteruskan sendiri melewati awal dan akhir adegan
    kunci = [(k_[0] + g, *k_[1:]) for k_ in kunci]
    fast, rush = [tuple((a + g, b + g) for a, b in x) for x in (fast, rush)]
    k = [np.r_[t, e, q, f, (b[0] if b else 0.0)] for t, e, q, f, *b in kunci]
    if len(k) == 3:                                                            # tiga kunci = satu lengkung mulus
        t = np.array([x[0] for x in k])
        p = np.polyfit(t - t[0], np.array(k), 2)
        d = (t[-1] - t[0]) / 4
        k = [np.polyval(p, d * j) for j in range(-3, 8)]
    if f_ is not None:
        t0, t1, h_ = kunci[0][0] - g, kunci[-1][0] - g, kunci[1][0] - kunci[0][0]
        k = [np.r_[t0 + d + g, f_(t0 + d)] for d in (-3 * h_, -2 * h_, -h_)] + k + [np.r_[t1 + d + g, f_(t1 + d)] for d in (h_, 2 * h_, 3 * h_)]
    for i, j, d in ((0, 1, -0.9), (-1, -2, 0.9)) if len(kunci) != 3 and f_ is None else ():
        laju = (k[j] - k[i]) / (k[j][0] - k[i][0])
        k.insert(0 if i == 0 else len(k), k[i] + laju * d)
    KUNCI[nama] = np.array([x[:7] for x in k])
    return Shot(nama, max(0, kunci[0][0]), [(float(x[0]), tuple(x[1:4]), tuple(x[4:7]), float(x[7]), float(x[8])) for x in k], light=cahaya, shadow=(tuple(map(float, pusat)), lebar), sd=sd, fast=tuple(fast), rush=tuple(rush))


def halus(k, sigma=.16, langkah=.10):
    """Kunci kamera (detik, ...) menjadi lengkung dengan percepatan yang mulus: PCHIP lalu dirata-ratakan berbobot."""
    k = np.asarray(k, float)
    h = PchipInterpolator(k[:, 0], k[:, 1:])
    d0, d1 = h.derivative()(k[0, 0]), h.derivative()(k[-1, 0])
    a, b = k[0, 0], k[-1, 0]

    def nilai(t):
        t = np.asarray(t, float)
        x = h(np.clip(t, a, b))
        return x + np.minimum(0, t - a)[:, None] * d0 + np.maximum(0, t - b)[:, None] * d1

    w = np.linspace(-3, 3, 25)
    g = np.exp(-w * w / 2)
    g /= g.sum()
    t = np.linspace(a, b, int((b - a) / langkah) + 2)
    return t, sum(e * nilai(t + sigma * z) for z, e in zip(w, g))


def busur(*kunci, langkah=0.10):
    """Kamera mengitari pusat: (detik, pusat, sudut derajat, jarak, tinggi, titik lihat, lensa, miring). Sudut 0 = sisi +z, 90 = sisi +x."""
    t_, K = halus([np.r_[t, p, a, r, y, q, f, b] for t, p, a, r, y, q, f, b in kunci], langkah=langkah)
    hasil = []
    for t, x in zip(t_, K):
        a = np.deg2rad(x[3])
        hasil.append((t, (x[0] + x[4] * sin(a), x[1] + x[5], x[2] + x[4] * cos(a)), tuple(x[6:9]), x[9], x[10]))
    return hasil


def di(z, *k):
    t, K = halus([np.r_[t, z + V(*e), z + V(*q), f, (b[0] if b else 0.0)] for t, e, q, f, *b in k], .22)
    return [(a, tuple(x[:3]), tuple(x[3:6]), x[6], x[7]) for a, x in zip(t, K)]


def denyut(a, b, T):
    return sin(pi * (T - a) / (b - a)) if a < T < b else 0.0


def kw(T, *k):
    """Nilai di antara kunci (detik, nilai...), halus."""
    t = np.array([q[0] for q in k], float)
    v = np.array([np.atleast_1d(np.asarray(q[1] if len(q) == 2 else q[1:], float)) for q in k])
    x = PchipInterpolator(t, v)(np.clip(T, t[0], t[-1]))
    return float(x[0]) if x.shape == (1,) else x


def suasana(m, T, pusat=(0, 0, 0), cahaya=0.0, padat=0.0):
    m.uniforms["glint"], m.uniforms["flash"], m.uniforms["burst"], m.uniforms["tm"] = float(padat), cahaya, tuple(map(float, pusat)), T


def debu(m, c, t, r=2.0, n=8, umur=0.8, kuat=0.45):
    if 0 < t < umur:
        u = t / umur
        for j in range(n):
            a = 2 * pi * j / n
            m.air.emit(np.asarray(c, float) + V(r * u**0.6 * sin(a), 0.25 + 0.9 * u, r * u**0.6 * cos(a)), 0.35 + 0.35 * r * u, kuat * (1 - u), 3, j / n)


def benturan(m, c, t, benih=0, kuat=1.0, warna=3):
    """Percikan dua senjata beradu."""
    if 0 <= t < 0.9:
        percik(m, c, t, int(46 * kuat), 8.5 * kuat**0.5, benih, warna, 0.6, 0.075 * kuat**0.4, 6)
        if t < 0.22:
            kilau(m, c + 0.7 * unit(m.eye - c), 0.78 * kuat**0.5 * (1 - t / 0.22) ** 0.6, m.eye, 0.3 * benih)


def tapak(p0, arah, s, L, yaw=0.0, lebar=0.17):
    """Telapak yang benar-benar melangkah: s = jarak tempuh, L = panjang langkah."""
    arah = np.asarray(arah, float)
    return steps(s / L, lambda j, d: p0 + arah * (j + 0.5) * L + rot(yaw) @ V(lebar * d, 0, 0))


def lari_kaki(o, yaw, f, L=0.62, naik=0.38, lebar=0.18):
    return [(o + rot(yaw) @ V(lebar * d, max(0.0, sin(pi * f + (d > 0) * pi)) * naik + 0.02, cos(pi * f + (d > 0) * pi) * L), None) for d in (-1, 1)]


def kuda_kuda(o, yaw, w=0.34, z=0.36, y=0.0):
    return [(o + rot(yaw) @ V(w * d, y + 0.01, -z * d), None) for d in (-1, 1)]


def ke(a, b):
    return float(np.arctan2(b[0] - a[0], b[2] - a[2]))


def sabet(m, P0, P1, pusat, a, b, T, warna=3, lebar=0.5, jejak=0.35, n=15):
    """Jejak tebasan dari arah P0 ke P1 mengitari pusat; ujungnya bergerak dari detik a sampai b."""
    if a < T < b + jejak:
        u = ease(a, b, T)
        t = np.linspace(max(0.0, u - 0.9), max(0.02, u), n)
        e = lerp(np.asarray(P0, float), np.asarray(P1, float), t[:, None])
        R = lerp(np.linalg.norm(P0), np.linalg.norm(P1), t)[:, None]
        e = unit(e)
        sabetan(m, pusat + e * R, lebar * e, 0.06 + 0.92 * ease(b, b + jejak, T), warna)


def daun_gugur(m, T, c, r=9.0, n=60, warna=MERAHMUDA, laju=0.25, h=8.0, benih=61):
    q = np.random.default_rng(benih).random((5, n))
    for j in range(n):
        t = (laju * T + q[0, j]) % 1
        p = c + V(r * (q[1, j] - 0.5) * 2 + 1.2 * sin(3 * t + 6 * q[3, j]), h * (1 - t), r * (q[2, j] - 0.5) * 2 + cos(4 * t + j))
        if np.linalg.norm(p - m.eye) > 1.0:
            segi(m, p + 0.11 * np.array([[-1, -0.6, 0], [1, -0.6, 0], [0.8, 0.7, 0], [-0.8, 0.7, 0]]) @ (rot(5 * t + j) @ tilt(6 * t + 2 * j)).T, CAT, warna)


def abu_api(m, T, c, r, n=70, warna=0, kuat=1.0, h=12.0, laju=0.4, benih=63):
    q = np.random.default_rng(benih).random((4, n))
    u = (laju * T * (0.6 + 0.8 * q[3]) + q[2]) % 1
    p = c + np.stack((2 * r * (q[0] - 0.5) + 0.8 * np.sin(4 * u + 9 * q[3]), h * u, 2 * r * (q[1] - 0.5)), 1)
    s = 0.055 * kuat * np.sin(pi * u) * (0.5 + q[3]) * np.clip(np.linalg.norm(p - m.eye, axis=1) / 5 - .25, 0, 1)   # mengecil di dekat lensa
    bara(m, p[s > .002], s[s > .002], warna)


def bidang(m, c, r, bahan, v=0, n=61):
    a = np.linspace(-1, 1, n)
    a = np.sign(a) * np.abs(a) ** 1.5 * r
    X, Z = np.meshgrid(a, a)
    p = np.stack((X, 0 * X, Z), 2) + c
    if np.cross(p[1, 0] - p[0, 0], p[0, 1] - p[0, 0])[1] < 0:
        p = p[:, ::-1]
    m.add(p, bahan, v, np.broadcast_to(up, p.shape), p, False)
BUKIT = V(0, 11.0, -66.0)
REN_R, KAI_R = DN + V(-.95, 0, -1.0), DN + V(.95, 0, 1.0)                      # kepala mereka bersebelahan, badan berlawanan arah
YAW_R = (pi, 0.0)


def bukit_salju(m, c, r, h, benih=0, bahan=SALJU):
    a = np.linspace(0, 2 * pi, 61)[None]
    t = np.linspace(0, 1, 19)[:, None]
    q = np.random.default_rng(benih).random(4) * 6
    f = 1 + .12 * np.sin(3 * a + q[0]) + .07 * np.sin(7 * a + q[1])
    rr = r * (1 - t) * f + .01
    y = h * (.5 - .5 * np.cos(pi * np.clip(t * 1.25, 0, 1))) + 0 * a
    p = np.stack((rr * np.sin(a), y, rr * np.cos(a)), 2) + c
    n = K_.normals(p)
    if n[9, 0, 1] < 0:
        p, n = p[:, ::-1], K_.normals(p[:, ::-1])
    m.add(p, bahan, 0, n, p)


def lautan_prajurit(m, gaya, sisi, n=950, benih=0):
    """Ribuan prajurit di kejauhan, hanya siluet."""
    r = np.random.default_rng(benih).random((3, n))
    p = np.stack((sisi * (70 + 95 * r[0]), 0 * r[0], -80 + 165 * r[1]), 1)
    def f(m_):
        w = MERAH if gaya == "sam" else NAVY
        putar(m_, V(0, 0, 0), [.50, .60, .40, .02], [0, .8, 2.1, 2.3], CAT, w, garis=0, n=6)
        m_.ball(V(0, 2.75, 0), .55, CAT, ARANG if gaya == "sam" else w, n=6, m=5)
        m_.rod(V(.6, .6, 0), V(.6, 4.4, 0), .07, PIJAR, 0 if gaya == "sam" else 4, 4)
    Cetakan(f).taruh(m, DN + p, 0 * r[0], 1.0 + .15 * r[2])


def jembatan_kayu(m, c, putus=0.0):
    """Jembatan lengkung merah sepanjang x dari -12 ke 12. putus = lebar celah di tengah."""
    y = lambda x: 2.2 * (1 - (x / 12.0) ** 2)
    for x in np.arange(-12, 12.01, .62):
        if abs(x) < putus:
            continue
        a = float(np.arctan(-2.2 * 2 * x / 144))
        kotak(m, c + V(x, y(x) - .12, 0), (.56, .20, 5.0), CAT, COKELAT, roll(a), .03)
    for z in (-2.35, 2.35):
        for x in np.arange(-12, 12.01, 2.0):
            if abs(x) < putus:
                continue
            t_ = 1.35 if z < 0 or abs(x) > 11 else .22                         # sisi depan hanya berbibir rendah
            m.rod(c + V(x, y(x) - .2, z), c + V(x, y(x) + t_, z), .14, CAT, MERAH, 9)
            m.rod(c + V(x, y(x) - .2, z), c + V(x, y(x) + t_, z), .18, 3, 0, 9)
            if t_ < 1:
                continue
            bola(m, c + V(x, y(x) + 1.45, z), V(.20, .20, .20), CAT, garis=.03, v=EMAS, n=11, b=8)
        for h_ in (.62, 1.15) if z < 0 else (.12,):
            xs = np.linspace(-12, 12, 25)
            for x0, x1 in zip(xs, xs[1:]):
                if min(abs(x0), abs(x1)) >= putus:
                    m.rod(c + V(x0, y(x0) + h_, z), c + V(x1, y(x1) + h_, z), .085, CAT, MERAH, 7)
                    m.rod(c + V(x0, y(x0) + h_, z), c + V(x1, y(x1) + h_, z), .120, 3, 0, 7)
    for x in (-9.5, 9.5):
        for z in (-2.0, 2.0):
            m.rod(c + V(x, -3.4, z), c + V(x, y(x) - .2, z), .28, CAT, BATA, 9)


Y_JEMB = lambda x: 2.2 * (1 - (x / 12.0) ** 2)


def langit_danau(m, T, pusat=(0, 3, 0), cahaya=.04, pecah_=0.0):
    suasana(m, T, pusat, cahaya, pecah_)
    kubah(m, 0)


@lru_cache(None)
def _tabel_waktu(nama):
    k = np.array(LAMBAT[nama], float)
    t = np.linspace(k[0, 0], k[-1, 0], 2001)
    v = PchipInterpolator(k[:, 0], k[:, 1])(t)
    return t, k[0, 0] + np.concatenate(([0], np.cumsum(.5 * (v[1:] + v[:-1]) * np.diff(t))))


MAJU = {}                                                                      # detik cerita yang dimajukan untuk satu adegan


def waktu(nama, T):
    """Detik video menjadi detik cerita."""
    if nama not in LAMBAT:
        return T
    t, c = _tabel_waktu(nama)
    return (T if T <= t[0] else float(np.interp(T, t, c))) + MAJU.get(nama, 0.0)


def detik_video(nama, C):
    """Kebalikannya: kejadian pada detik cerita C terlihat pada detik video berapa."""
    t, c = _tabel_waktu(nama)
    C = C - MAJU.get(nama, 0.0)
    return C if C <= c[0] else float(np.interp(C, c, t))


def pantau(k, dasar, *kunci, berat=.8, langkah=.1, nama="", naik=.55):
    """Kamera mengitari petarung yang bergerak: (detik, sudut, jarak, tinggi, naik titik lihat, lensa, miring)."""
    q = np.array(kunci, float)
    h = PchipInterpolator(q[:, 0], q[:, 1:])
    w = np.linspace(q[0, 0], q[-1, 0], int((q[-1, 0] - q[0, 0]) / langkah) + 2)
    p = np.array([np.mean([k.letak(waktu(nama, t + d))[:3] for d in np.linspace(-.28, .28, 9)], axis=0) for t in w])
    p = lerp(p.mean(0), p, berat)
    p[:, 1] = p[:, 1].min() + naik * (p[:, 1] - p[:, 1].min())
    r = []
    for t, c in zip(w, p):
        a, R, y, n, f, b = h(t)
        a = np.deg2rad(a)
        o = dasar + c
        r.append((t, tuple(o * V(1, 0, 1) + V(R * sin(a), dasar[1] + (p[:, 1].min() if naik < 1 else c[1]) + y, R * cos(a))), tuple(o + V(0, n, 0)), f, b))
    return r


class Tengah:
    """Titik tengah dua petarung, untuk kamera."""

    def __init__(self, d, i=None):
        self.d, self.i = d, i

    def letak(self, T):
        a, b = self.d.f[0].letak(T), self.d.f[1].letak(T)
        return .5 * (a + b) if self.i is None else (a, b)[self.i]


def _lokal(j, p, th=pi / 2, geser=0.0):
    """Titik dunia menjadi titik badan tokoh yang rebah (0 Ren, 1 Kaito)."""
    A = rot(YAW_R[j])
    return tilt(-th).T @ (A.T @ (np.asarray(p, float) - (REN_R, KAI_R)[j] - geser) - V(0, .40 * th / (pi / 2), 1.9))


def rebah_dua(m, T, mata=(.25, .25), tali=0, tangan=None, buka=(0, 0), toleh=(0.0, 0.0), sedih=(.3, .3), jatuh=1.0, marah=0.0, senyum=-.25, geser=0.0, sinar=0.0):
    """Dua sahabat rebah berlawanan arah, wajah bersebelahan. tangan = titik dunia tangan bertali (Ren, Kaito). jatuh 0..1 = dari berdiri sampai rebah."""
    th = pi / 2 * jatuh
    for g, o, yaw, j in (("ren", REN_R, YAW_R[0], 0), ("kaito", KAI_R, YAW_R[1], 1)):
        v = SIKAP["rebah"].copy()
        v[2] += .012 * sin(2.2 * T + 2 * j)
        if tangan is not None and tangan[j] is not None:
            v[12:15] = _lokal(j, tangan[j], pi / 2, geser)
        n0 = len(m.v)
        badan(m, v, g, True, (0, -.6, -.2), .35 * T, 0.0, dict(mata=mata[j], marah=marah, senyum=senyum, sedih=sedih[j], tali=tali, buka=buka[j], toleh=toleh[j], sinar=sinar))
        Q = rot(yaw) @ tilt(-th)                                               # telentang
        for i in range(n0, len(m.v)):
            z = m.v[i] = np.array(m.v[i], "f4")
            z[:, :3] = z[:, :3] @ Q.T + o + geser + rot(yaw) @ V(0, .40 * jatuh, 1.9)
            z[:, 3:6] = z[:, 3:6] @ Q.T


def pedang_jatuh(m, T, nyala_=.25):
    """Dua pedang patah tergeletak; sisa api dan esnya hampir padam."""
    for p, D, w in ((V(-2.3, .10, .75), unit(V(.35, 0, 1)), 0), (V(2.3, .10, -.75), unit(V(-.35, 0, -1)), 4)):
        bilah_patah(m, DN + p, D, w)
        if nyala_ > .05:
            if w == 0:
                nyala(m, DN + p + .7 * D, .9 * nyala_, T, 1)
            else:
                kristal(m, DN + p + .6 * D, unit(D + V(0, .5, 0)), 1.2 * nyala_, .10, 0, .016)


def kerumunan(m, T, jenis=("diam", "diam"), r0=9.5, r1=19.0, n=54, ke_=None, benih=4, bersih=99.0):
    """Prajurit kedua klan mengelilingi tengah danau; samurai di sisi -x, ninja di sisi +x."""
    r = np.random.default_rng(benih).random((2, n))
    a = 2 * pi * r[0]
    R = r0 + (r1 - r0) * r[1]
    p = np.stack((R * np.cos(a), 0 * R, R * np.sin(a)), 1)
    p = p[(p[:, 2] < bersih) | (np.abs(p[:, 0]) > 5.5)]
    y = np.arctan2(-p[:, 0], -p[:, 2]) if ke_ is None else ke_(p)
    k = p[:, 0] < 0
    massa(m, "sam", DN + p[k], y[k], jenis[0], T, 3)
    massa(m, "nin", DN + p[~k], y[~k], jenis[1], T, 4)


def bulan_(m, arah, r=26.0):
    m.ball(m.eye + 260 * unit(V(*arah)), r, 183, 0.0, n=41, m=27)


def panji_barisan(m, T, x0=13.0, maju=0.0, n=4):
    for s, k in ((-1, 0), (1, 1)):
        for j in range(n):
            c = DN + V(s * (x0 + 5 * (j % 2) - maju), 0, -20 + 11 * j)
            if np.linalg.norm(c + V(0, 5, 0) - m.eye) < 11:
                continue
            panji_klan(m, c, T, k, 8.5, 1.2, j + 7 * k)


def ledakan(m, T, c, t0, w, benih, s=1.0):
    """Ledakan sihir: api atau kristal es yang menyeruak."""
    t = T - t0
    if not 0 < t < 1.8:
        return
    percik(m, c + V(0, .8, 0), t, 60, 13 * s, benih, w, 1.0, .15 * s, 7)
    if t < .5:
        gelombang(m, c, .4 + 13 * s * t, 1.5 * s, .1 + 1.7 * t, w)
    if w == 0:
        for j in range(6):
            nyala(m, c + s * .9 * V(sin(j * 1.05), 0, cos(j * 1.05)), s * 2.3 * sin(pi * min(1, .15 + .65 * t)), T, j + benih)
    else:
        a = 2.4 * np.arange(11)
        dinding_es(m, c + np.stack((s * (.3 + .16 * np.arange(11)) * np.cos(a), 0 * a, s * (.3 + .16 * np.arange(11)) * np.sin(a)), 1), (t - .02 * np.arange(11)) / .2, s * (2.6 - .16 * np.arange(11)), benih)


def perang(m, T, r0=8.5, n=26, benih=9, zmaks=99.0, luas=13.0):
    """Pertempuran di sekeliling: pasangan samurai lawan ninja."""
    r = np.random.default_rng(benih).random((5, n))
    a = 2 * pi * (np.arange(n) + .6 * r[0]) / n
    R = r0 + luas * r[1] ** .8
    c = np.stack((R * np.cos(a), 0 * R, R * np.sin(a)), 1)
    ok = c[:, 2] < zmaks
    c, r = c[ok], r[:, ok]
    h = 2 * pi * r[2]
    d = np.stack((np.sin(h), 0 * h, np.cos(h)), 1) * 1.25
    massa(m, "sam", DN + c - d, h, np.where(r[3] > .4, "tebas", "tusuk"), T, 61)
    massa(m, "nin", DN + c + d, h + pi, np.where(r[4] > .4, "tebas", "tusuk"), T, 62)


def redup(m, T, pusat, cahaya=.06):
    """Sihir habis: abu dan salju turun pelan, pertempuran di sekeliling berjalan terus."""
    langit_danau(m, T, pusat, cahaya, .30)
    bara_api(m, T, DN, 8, 60, 9, .22)
    salju_turun(m, T, DN + V(0, 0, 1), 9, 140, .16, 9, 31)


def _penonton(m, T, r0=10.0):
    perang(m, T, r0, 30, 12, 5.0)


def matahari_(m, T, c, r):
    bola(m, c, V(r, r, r), PIJAR, garis=.05 * r, v=0, n=41, b=25)
    z = unit(m.eye - c)
    x = unit(np.cross(up, z))
    y = np.cross(z, x)
    for j in range(22):
        a = 2 * pi * j / 22 + .12 * T
        d = sin(a) * x + cos(a) * y
        nyala(m, c + .92 * r * d - .2 * r * z, .42 * r * (1 + .25 * sin(5 * T + 2.1 * j)), T, j, condong=tuple(1.8 * d - V(0, 1.4, 0)), warna=0)


def _ke_bukit(p):
    return np.arctan2(BUKIT[0] - p[:, 0], BUKIT[2] - p[:, 2])


def jejak_akhir(m, T, k=1.0):
    """Sisa sihir serangan terakhir: api di luar tubuh Ren, kristal es di luar tubuh Kaito."""
    p = np.array([(-2.35, 1.5), (-2.75, .75), (-2.95, -.1), (-3.0, -1.0), (-3.0, -1.9), (-2.85, -2.8), (-2.45, -3.6), (-1.75, -4.15), (-.9, -4.35), (-.05, -4.15), (.6, -3.6), (1.0, -2.85), (1.15, -2.05)])
    b = np.abs(np.sin(2.7 * np.arange(13) + .6))
    p = np.stack((p[:, 0], 0 * b, p[:, 1]), 1)
    kobaran(m, T, DN + p, k * (.50 + .45 * b))
    dinding_es(m, DN - p, np.ones(13) * min(1, 2 * k), (.35 + .65 * k) * (.70 + .70 * b))


def bayangan_oni(m, T, o, arah, tanduk_, cakar, s=1.0):
    """Bayangan di salju: tubuh biksu, tetapi bertanduk."""
    d = unit(V(arah[0], 0, arah[2]))
    x = V(d[2], 0, -d[0])
    P = lambda a, b: o + s * (a * x + b * d) + V(0, .035, 0)
    def isi(q):
        segi(m, np.array([P(*z) for z in q]), PIJAR if False else CAT, NAVY)
    y = lambda a, b, c, e: isi((a, b, c, e))
    g = .03 * sin(2.6 * T)
    y((-.62, -.3), (.62, -.3), (.52 + g, 3.3), (-.52 + g, 3.3))
    y((-.52 + g, 3.3), (.52 + g, 3.3), (.44 + g, 4.3), (-.44 + g, 4.3))
    c = np.linspace(0, 2 * pi, 17)
    for a, b in zip(c, c[1:]):                                                 # kepala
        isi(((g, 4.7), (g + .60 * sin(a), 4.7 + .72 * cos(a)), (g + .60 * sin(b), 4.7 + .72 * cos(b)), (g, 4.7)))
    if tanduk_ < .98:                                                          # caping memudar menjadi tanduk
        w = 1.35 * (1 - .75 * tanduk_)
        isi(((g - w, 4.75), (g + w, 4.75), (g + .1, 5.85), (g - .1, 5.85)))
    if tanduk_ > .02:
        for e in (-1, 1):
            u = np.linspace(0, tanduk_, 9)
            k = [(g + e * (.34 + .95 * sin(1.7 * v)), 5.15 + 2.1 * v ** 1.3) for v in u]
            L = [.24 * (1 - v / max(tanduk_, .05)) + .012 for v in u]
            for (a, b), (c_, d_), l0, l1 in zip(k, k[1:], L, L[1:]):
                isi(((a - l0, b), (a + l0, b), (c_ + l1, d_), (c_ - l1, d_)))
    for e in (-1, 1):                                                          # lengan dan cakar memanjang
        t = (e * (1.05 + 1.1 * cakar), 3.2 - .3 * cakar)
        isi(((e * .45, 4.05), (e * .45, 3.55), (t[0], t[1] - .13), (t[0], t[1] + .13)))
        if cakar > .05:
            for j in range(4):
                a = -.9 + .55 * j
                isi(((t[0], t[1] + .12), (t[0], t[1] - .12), (t[0] + e * .95 * cakar * cos(a), t[1] + .95 * cakar * sin(a)), (t[0] + e * .95 * cakar * cos(a), t[1] + .95 * cakar * sin(a))))


def _retak_wajah(m, c, H, u):
    """Kulit manusia itu retak; cahaya merah merembes dari dalam."""
    if u < .02:
        return
    M = K_.Muka(m, c, H, K_.SPEC["biksu"].ratio)
    for q in (((-.05, .44), (-.10, .31), (-.02, .22), (-.06, .10), (.0, .0)), ((.36, .30), (.31, .20), (.38, .10), (.33, -.02), (.39, -.12)), ((-.40, .16), (-.34, .04), (-.41, -.08), (-.35, -.18)), ((.10, .40), (.15, .30), (.08, .22))):
        x = u * (len(q) - 1)
        n = min(len(q) - 1, int(x))
        k = list(q[:n + 1])
        if n < len(q) - 1:
            k.append(tuple(lerp(np.array(q[n]), np.array(q[n + 1]), x - n)))
        M.garis(k, .020 * min(1, .4 + u), HITAM)
        M.garis(k, .010 * min(1, .4 + u), PIJAR, 0, .016)


def _tanduk_oni(m, c, H, u, s=1.0):
    if u > .03:
        for d in (-1, 1):
            tanduk(m, c + H @ V(.24 * d, .36, .26), H @ unit(V(.45 * d, .9, .35)), H @ V(-.25 * d, .55, -.1), 1.25 * u * s, .125 * min(1, .4 + u) * s, BATA, 8, 10, .024)


def sosok_oni(m, T, c, s, u):
    """Oni raksasa dari asap gelap di belakang biksu: tanduk, mata menyala, dan seringai."""
    if u < .02:
        return
    r = np.random.default_rng(77).random((4, 34))
    a = 2 * pi * r[0] + .15 * T * np.sign(r[3] - .5)
    p = c + s * np.stack((np.cos(a) * (1.4 + 1.9 * r[1]), -2.6 + 3.4 * r[2], -1.2 + .5 * np.sin(a)), 1) * V(1, u, 1)
    asap(m, p, s * (.75 + .7 * r[3]) * u, .18 + .20 * r[1], 1, 3)
    k = c + V(0, s * (1.1 * u + .10 * sin(1.7 * T)), 0)
    bola(m, k, V(1.55, 1.45, 1.2) * s * u, CAT, eye3, .05 * s, ARANG, 29, 19)
    bola(m, k + V(0, -.80, .35) * s * u, V(1.25, .85, 1.05) * s * u, CAT, eye3, .05 * s, ARANG, 25, 15)
    for d in (-1, 1):
        tanduk(m, k + s * u * V(.85 * d, 1.0, .3), unit(V(.75 * d, .75, .2)), V(-.55 * d, .8, 0), 2.6 * s * u, .34 * s * u, BATA, 10, 12, .05 * s)
        m.rod(k + s * u * V(.22 * d, .28, 1.22), k + s * u * V(1.0 * d, .72, .98), .13 * s * u, CAT, HITAM_ if "HITAM_" in globals() else NAVY, 8)
        bola(m, k + s * u * V(.58 * d, .22, 1.06), V(.36, .20, .16) * s * u, PIJAR, roll(.35 * d), .03 * s, 0, 17, 11)
        bola(m, k + s * u * V(.52 * d, .22, 1.20), V(.06, .16, .06) * s * u, HITAM, roll(.35 * d), 0, 0, 9, 7)
        tanduk(m, k + s * u * V(.55 * d, -.95, 1.28), unit(V(.12 * d, 1, .25)), V(-.1 * d, 0, -.2), .85 * s * u, .15 * s * u, KREM, 5, 9, .03 * s)
    x = np.linspace(-1, 1, 11)
    q = [k + s * u * V(.92 * w, -.78 + .30 * w * w, 1.34 - .30 * w * w) for w in x]
    for a_, b_ in zip(q, q[1:]):
        m.rod(a_, b_, .10 * s * u, PIJAR, 0, 7)


class Dua:
    """Titik tengah beberapa Pelaku, untuk kamera."""

    def __init__(self, k):
        self.k = k

    def letak(self, T):
        return np.mean([q.letak(T) for q in self.k], axis=0)
# ============================================================ gerak hidup untuk tubuh raksasa: ancang-ancang, lewat batas, lalu mengendap
class Pegas:
    """Pose dari fungsi sasaran f(T), dilewatkan pegas: pinggul bergerak dulu, dada menyusul, tangan dan kepala terakhir."""

    def __init__(self, f, a, b, cepat=2.4, redam=.52, langkah=1 / 240):
        t = np.arange(a - .8, b + .3, langkah)
        x = np.array([f(min(max(q, a), b)) for q in t])
        n = x.shape[1]
        w = np.full(n, 1.0)
        w[:3], w[3:6], w[6:12], w[12:21] = 1.25, 1.10, 1.5, .88
        w = 2 * pi * cepat * w
        z = np.full(n, redam)
        z[6:12] = .95
        lama = 2 * redam / (2 * pi * cepat)                                    # pose tujuan dimajukan supaya tidak terlambat dari suaranya
        g = max(1, int(lama / langkah))
        x = np.concatenate((x[g:], np.repeat(x[-1:], g, 0)))
        y, v = x[0].copy(), np.zeros(n)
        r = np.empty_like(x)
        for i in range(len(t)):
            v += (w * w * (x[i] - y) - 2 * z * w * v) * langkah
            y = y + v * langkah
            r[i] = y
        r[:, 7] = np.maximum(r[:, 7], 0)
        r[:, 10] = np.maximum(r[:, 10], 0)
        self.t, self.r = t, r

    def __call__(self, T):
        i = np.clip((T - self.t[0]) / (self.t[1] - self.t[0]), 0, len(self.t) - 1.001)
        k = int(i)
        return lerp(self.r[k], self.r[k + 1], i - k).copy()


def napas(v, T, kuat=1.0, benih=0.0):
    """Dada naik turun, berat badan berpindah kaki, tangan tidak pernah diam."""
    v = np.array(v, float)
    a, b = 2 * pi * .42 * T + 1.7 * benih, 2 * pi * .19 * T + 2.3 * benih
    v[0] += .050 * kuat * sin(b)
    v[1] += .028 * kuat * sin(a) - .015 * kuat * cos(2 * b)
    v[3] += .045 * kuat * sin(a + .6)
    v[4] += .040 * kuat * sin(b + .5)
    v[5] += .070 * kuat * sin(b - .4)
    for i, d in ((12, -1), (15, 1)):
        v[i:i + 3] += kuat * np.array([.045 * d * sin(a + .9), .070 * sin(a + 1.3), .060 * sin(b + 1.1 * d)])
    return v


def kunci_pose(*k):
    """Kunci (detik, pose) menjadi fungsi yang mulus."""
    t = np.array([q[0] for q in k], float)
    x = np.array([SIKAP[q[1]] if isinstance(q[1], str) else np.asarray(q[1], float) for q in k])
    h = PchipInterpolator(t, x)
    return lambda T: h(np.clip(T, t[0], t[-1]))


def pose_raja(pinggul, bungkuk, miring, puntir, kiri, kanan, kaki=((-.42, 0, .22), (.42, 0, -.26)), arah=(.1, .9, .2)):
    """Pose sang raja dengan tangan yang dituju dalam meter dari titik kakinya (sudah dibagi besarnya oleh BR)."""
    v = np.r_[np.asarray(pinggul, float), bungkuk, miring, puntir, kaki[0], kaki[1], 0, 0, 0, 0, 0, 0, np.asarray(arah, float)]
    B = rot(v[5] * .45) @ roll(v[4]) @ tilt(v[3]) @ rot(v[5] * .55)
    for d, i, q in ((-1, 12, kiri), (1, 15, kanan)):
        a = v[0:3] + V(0, .16, 0) + B @ V(.62 * d, 1.14, 0)
        v[i:i + 3] = (np.asarray(q, float) / BR - a) / 1.20 + V(.38 * d, 2.22, 0) - V(0, .14, 0)
    return v


def melangkah(v, T, laju=1.0, besar=1.0):
    """Kaki tokoh raksasa berjalan berat."""
    for d, i in ((-1, 6), (1, 9)):
        a = 2 * pi * laju * T + (d > 0) * pi
        v[i:i + 3] = (.24 * d, .26 * besar * max(0.0, sin(a)), .42 * besar * cos(a))
    v[1] += .06 * abs(sin(2 * pi * laju * T))
    v[4] += .07 * sin(2 * pi * laju * T)
    v[5] += .16 * cos(2 * pi * laju * T)
    return v


@lru_cache(None)
def _acak(n, r0, r1, benih, a0=0.0, a1=2 * pi):
    r = np.random.default_rng(benih).random((3, n))
    a = a0 + (a1 - a0) * r[0]
    R = np.sqrt(r0 * r0 + (r1 * r1 - r0 * r0) * r[1])
    return np.stack((R * np.sin(a), 0 * R, R * np.cos(a)), 1), r[2]


def prajurit(m, p, yaw, jenis, T, benih=0, u=None, sela=6.5):
    """Samurai dan ninja berbaur."""
    if len(p) == 0:
        return
    k = (np.arange(len(p)) % 2 == 0) if u is None else u > .5
    yaw, jenis = np.broadcast_to(yaw, len(p)), np.broadcast_to(np.asarray(jenis), len(p))
    massa(m, "sam", p[k], yaw[k], jenis[k], T, 101 + benih, sela=sela)
    massa(m, "nin", p[~k], yaw[~k], jenis[~k], T, 102 + benih, sela=sela)


def hadap_ke(p, c):
    return np.arctan2(c[0] - p[:, 0], c[2] - p[:, 2])


def lawan(p, c, v=1.0):
    d = p - c
    d[:, 1] = 0
    return v * d / np.maximum(1e-6, np.linalg.norm(d, axis=1))[:, None]


def salju_perang(m, T, c, n=110, r=10, laju=.18):
    salju_turun(m, T, c, r, n, laju, 11, 41, 1.6)


def debu_besar(m, T, c, t, r=16.0, n=20, warna=3, umur=1.9, benih=4):
    if 0 < t < umur:
        a = 2 * pi * np.arange(n) / n
        u = t / umur
        q = np.random.default_rng(benih).random((2, n))
        R = r * (1 - (1 - u) ** 2.4) * (.75 + .4 * q[0])
        p = c + np.stack((R * np.sin(a), 1.2 + 2.6 * u * (.6 + q[1]), R * np.cos(a)), 1)
        ok = np.linalg.norm(p - m.eye, axis=1) > 6
        asap(m, p[ok], ((1.5 + 2.6 * u) * (.7 + .5 * q[1]))[ok] * r / 16, .20 + .78 * u ** .8, warna, benih)


def pasang_barisan(m, T, jenis="siaga", n=250, r0=13, r1=52, benih=64, kosong=0.0):
    p, u = _acak(n, r0, r1, benih, -2.0, 2.0)
    q = ON + p
    if kosong:                                                                 # lorong kosong menuju Ren dan Kaito
        ok = np.abs(q[:, 0]) > kosong
        q = q[ok]
    prajurit(m, q, hadap_ke(q, ON), jenis, T, 7)


TEKAD = (dict(marah=.95, senyum=-.6, mata=1.0, buka=.15), dict(marah=.9, senyum=-.6, mata=.95, buka=.12))


def _ubah(dasar, **k):
    v = SIKAP[dasar].copy()
    for a, b in k.items():
        i, j = dict(pinggul=(0, 3), condong=(3, 5), puntir=(5, 6), kakiL=(6, 9), kakiR=(9, 12), kiri=(12, 15), kanan=(15, 18), arah=(18, 21))[a]
        v[i:j] = b
    return v


def tangan_ke(v, o, yaw, s, p, kanan=True):
    """Arahkan satu tangan tepat ke titik dunia p."""
    v[(15 if kanan else 12):(18 if kanan else 15)] = rot(yaw).T @ ((np.asarray(p, float) - o) / s)
    return v


def semprot(m, T, c, t, n=16, s=1.0):
    """Tiang-tiang air menyembur dari celah es."""
    r = np.random.default_rng(5).random((4, n))
    for j in range(n):
        t0 = .10 + .55 * r[0, j]
        w = (t - t0) / .9
        if 0 < w < 1:
            a = 2 * pi * r[1, j]
            R = 5 + 24 * r[2, j]
            o = c + V(R * sin(a), -.6, R * cos(a))
            h = s * (4 + 7 * r[3, j]) * 4 * w * (1 - w)
            if np.linalg.norm(o - m.eye) > 7:
                asap(m, o + np.stack([V(0, h * k / 3, 0) for k in range(4)]), s * np.array([1.0, .85, .75, .95]) * (1 - .4 * w), .25 + .6 * w, 3, j)


def aura(m, T, o, w, u, s=1.0):
    """Cahaya kekuatan baru di sekeliling satu tokoh."""
    a = 2 * pi * np.arange(9) / 9 + .8 * T
    for j, z in enumerate(a):
        p = o + s * V(.75 * sin(z), .15 + .28 * (j % 3), .75 * cos(z))
        if np.linalg.norm(p - m.eye) > 2.4:
            nyala(m, p, .42 * u * s, T, j, warna=0) if w == 0 else kristal(m, p, unit(V(.3 * sin(z), 1, .3 * cos(z))), .62 * u * s, .09, 0, .016)


BANGKIT = (dict(marah=.45, senyum=-.05, mata=1.05, sinar=1.0), dict(marah=.4, senyum=-.05, mata=1.0, sinar=1.0))


def _spiral(t0, t1, c, r0, r1, y0, y1, putaran, a0, n=26):
    k = []
    for x in np.linspace(0, 1, n):
        a = a0 + 2 * pi * putaran * x
        r = lerp(r0, r1, x)
        k.append((t0 + (t1 - t0) * x, c[0] + r * sin(a), lerp(y0, y1, x), c[2] + r * cos(a)))
    return k


def penunggang(m, T, p, D, w=1.0, sikap=("siaga", "siaga2"), rasa=None, senjata=1.4):
    """Ren dan Kaito berdiri di kepala naga."""
    yaw = float(np.arctan2(D[0], D[2]))
    x = rot(yaw) @ V(1, 0, 0)
    for i, (n, d) in enumerate((("ren", -1), ("kaito", 1))):
        o = p + V(0, 1.35, 0) + .85 * d * x - .6 * D
        sosok(m, T, n, o, yaw, sikap[i], 1.0, 0, 0, senjata, dict(BANGKIT[i], **(rasa or {})), (0, .1, -1.4))
        aura(m, T, o, 0 if d < 0 else 4, .7 * w)


def pedang_satu(m, a, D, T, L=5.0, s=1.0):
    """Pedang yang satu sisinya api dan satu sisinya es."""
    D = unit(D)
    x = unit(np.cross(D, V(0, 0, 1)) + 1e-6)
    m.rod(a - .55 * s * D, a + .30 * s * D, .062 * s, CAT, ARANG, 9)
    m.rod(a - .55 * s * D, a + .30 * s * D, .086 * s, 3, 0, 9)
    bola(m, a + .32 * s * D, V(.20, .05, .20) * s, CAT, _arah_(D), .016 * s, EMAS, 15, 7)
    if L > .05:
        q = np.array([a + .34 * s * D - .075 * s * x, a + (L * .92) * D - .070 * s * x, a + L * D, a + (L * .92) * D + .070 * s * x, a + .34 * s * D + .075 * s * x])
        m.rod(a + .34 * s * D, a + L * .96 * D, .085 * s, PIJAR, 7, 9)
        m.rod(a + .34 * s * D, a + L * .96 * D, .115 * s, 3, 0, 9)
        n = max(3, int(L * 3 / s))
        for j in range(n):
            u = .5 * s + (L - .6 * s) * j / n
            p = a + u * D
            if np.linalg.norm(p - m.eye) < 1.6:
                continue
            nyala(m, p - .08 * s * x, (.42 + .10 * sin(9 * T + j)) * s, T, j, condong=tuple(-.7 * x + .5 * D), warna=0)
            kristal(m, p + .06 * s * x, unit(x + .8 * D), (.55 + .12 * (j % 3)) * s, .10 * s, 0, .016 * s)


def _arah_(d):
    from pejuang import _arah
    return _arah(d)




# ############################################################ wilayah para monster: malam hijau toska, jamur raksasa, tulang purba
MONS_T = 248
KAWAH = [(-16.5 + 5.5 * j, (0, 1.6, -1.2, 1.4, -.8, 1.0, 0)[j]) for j in range(7)]   # letak jatuh tujuh dosa


@lru_cache(None)
def _jamur_raksasa(j):
    r = np.random.default_rng(40 + j).random(6)

    def g(m):
        b = .10 * (r[0] - .5)
        tk = [V(b * sin(2.2 * t) * 3, 1.0 * t, b * cos(3 * t)) for t in np.linspace(0, 1, 7)]
        for i, (x, y) in enumerate(zip(tk, tk[1:])):
            m.rod(x, y, .085 - .006 * i, CAT, (TIRUS, KULIT_PUCAT)[j % 2], 11)
            m.rod(x, y, .100 - .006 * i, 3, 0, 11)
        c = tk[-1]
        putar(m, c, [.02, .30, .50, .47, .30, .12, .02], [-.06, -.10, -.03, .08, .20, .27, .29], CAT, (PLUM, MAWAR, UNGU, NAVY)[j % 4], tilt(.12 * (r[1] - .5)) @ roll(.2 * (r[2] - .5)), 1, .014, 27)
        for i in range(11):
            a = 2 * pi * i / 11 + r[3]
            R = .18 + .24 * ((i * .618) % 1)
            bola(m, c + V(R * sin(a), .235 - .62 * R * R * 1.25, R * cos(a)), V(.035, .020, .035) * (.7 + r[4]), PIJAR, garis=0, v=(5, 4, 1)[j % 3], n=9, b=6)
        for i in range(12):
            a = 2 * pi * i / 12
            m.rod(c + V(.10 * sin(a), -.05, .10 * cos(a)), c + V(.42 * sin(a), -.045, .42 * cos(a)), .008, PIJAR, (5, 4, 1)[j % 3], 4)
    return Cetakan(g)


@lru_cache(None)
def _pohon_bengkok(j):
    r = np.random.default_rng(70 + j).random((3, 12))

    def cabang(m, a, d, L, t, n, k):
        for i in range(4):
            b = a + d * L / 4
            m.rod(a, b, t, CAT, PLUM, 8)
            m.rod(a, b, t + .012, 3, 0, 8)
            a, t = b, t * .84
            d = unit(d + .34 * V(r[0, (k + i) % 12] - .5, .25 * r[1, (k + i) % 12], r[2, (k + i) % 12] - .5) * 2)
            if n and i in (1, 2, 3):
                for s in (-1, 1):
                    if (k + i + s) % 3:
                        cabang(m, a, unit(d + V(s * .9, .2, .7 * (r[2, i] - .5))), L * .55, t * .7, n - 1, k + 3 * i + s)
        if n == 0:
            m.ball(a, .030, PIJAR, (5, 4)[k % 2], n=7, m=5)
    return Cetakan(lambda m: cabang(m, V(0, -.03, 0), V(.12 * (r[0, 0] - .5), 1, 0), .8, .075, 2, j))


def wilayah_monster(m):
    bidang(m, MN, 330, MONS_T)
    r = np.random.default_rng(3).random((5, 420))
    x, z = 230 * (r[0] - .5), 210 * (r[1] - .5)
    ok = (np.abs(x) < 46) & (z > -13) & (z < 26)
    ok |= (np.abs(x) < 20) & (z > 20) & (z < 70)
    p, r = np.stack((x, 0 * x, z), 1)[~ok], r[:, ~ok]
    for j in range(8):
        i = np.arange(len(p)) % 16 == j
        _jamur_raksasa(j).taruh(m, MN + p[i], 2 * pi * r[2][i], 2.2 + 17 * r[3][i] ** 3)
        i = np.arange(len(p)) % 16 == 8 + j
        if j < 5:
            _pohon_bengkok(j).taruh(m, MN + p[i], 2 * pi * r[2][i], 6 + 9 * r[3][i])
    for j, (x, z, h, w) in enumerate(((-70, -110, 62, 17), (-30, -140, 84, 22), (22, -120, 58, 16), (64, -135, 92, 24), (104, -90, 60, 18), (-112, -70, 70, 20), (0, -190, 110, 34))):
        q = [w * (1 - .92 * t ** .8) * (1 + .16 * sin(9 * t + j)) for t in np.linspace(0, 1, 9)]                                                   # menara batu melengkung
        putar(m, MN + V(x, -2, z), q, list(np.linspace(0, h, 9)), CAT, (NAVY, TIRUS)[j % 2], tilt(.05) @ roll(.10 * (-1) ** j), 1, .25, 13)
    for s in range(7):                                                         # rusuk raksasa mahluk purba
        for d in (-1, 1):
            a = MN + V(-58 + 7.0 * s, -1, -26 - 2 * s)
            q = [a + V(0, 17 * sin(t), d * (9.5 * cos(t) - 1.0)) * (1 - .055 * abs(s - 3)) for t in np.linspace(0, 1.45, 8)]
            for i, (u, w) in enumerate(zip(q, q[1:])):
                m.rod(u, w, .95 - .09 * i, CAT, GADING, 9)
                m.rod(u, w, 1.12 - .09 * i, 3, 0, 9)


def langit_monster(m, T, pusat, cahaya=.03):
    suasana(m, T, pusat, cahaya, 0)
    kubah(m, 7)


def bulan_dua(m, T):
    """Dua bulan di langit wilayah monster."""
    for d, r, w in ((V(-.38, .52, -.76), 17.0, KREM), (V(.46, .74, -.50), 8.0, MINT)):
        bola(m, m.eye + 300 * unit(d), V(r, r, r), PIJAR, garis=0, v=7, n=31, b=19) if False else m.ball(m.eye + 300 * unit(d), r, CAT, w, n=31, m=21)


# ############################################################ negeri para monster: tiap bangsa punya tempatnya sendiri
OR, TR, HP, MT, DR, OG, PR, KL = (V(x, 0, -1000.0) for x in (1500.0, 3000.0, 4500.0, 6000.0, 7500.0, 9000.0, 10500.0, 0.0))
KL = V(0, 0, 1000.0)
SUNS.update(api_=((-0.52, 0.44, 0.73), 0.45, 0.45), fajar5=((0.62, 0.34, 0.70), 0.75, 0.0), gua=((0.30, 0.72, 0.62), 0.50, 0.25), senja5=((-0.70, 0.36, 0.62), 0.85, 0.0), gurun=((0.55, 0.55, 0.62), 0.45, 0.0), padang=((-0.40, 0.62, 0.68), 0.15, 0.0), rawa5=((0.42, 0.52, 0.74), 0.40, 0.35), lembah=((-0.46, 0.46, 0.76), 0.60, 0.15), malam5=((0.35, 0.60, 0.72), 0.10, 0.75), kuil5=((0.46, 0.42, 0.78), 0.55, 0.0))


def langit_(m, T, jenis, pusat, cahaya=.02):
    suasana(m, T, pusat, cahaya, 0)
    kubah(m, jenis)


def _lingkar(n, r0, r1, benih, bolong=()):
    """Titik acak di gelang r0..r1; bolong = [(sudut tengah, setengah lebar)] yang dikosongkan."""
    q = np.random.default_rng(benih).random((3, n))
    a = 2 * pi * q[0]
    R = np.sqrt(r0 * r0 + (r1 * r1 - r0 * r0) * q[1])
    ok = np.ones(n, bool)
    for c, w in bolong:
        ok &= np.abs((a - c + pi) % (2 * pi) - pi) > w
    return np.stack((R * np.sin(a), 0 * R, R * np.cos(a)), 1)[ok], q[2][ok]


# ------------------------------------------------------------ perkemahan orc
@lru_cache(None)
def _tenda_kulit(j):
    def g(m):
        n = 9
        a = np.linspace(0, 2 * pi, n)
        for s, v in ((1, (COKELAT, KHEKI, BATA)[j % 3]),):
            q = np.array([[((1 - .93 * h) * (1.9 + .12 * sin(3 * b)) * sin(b), 2.9 * h, (1 - .93 * h) * (1.9 + .12 * sin(3 * b)) * cos(b)) for b in a] for h in np.linspace(0, 1, 5)])
            N = K_.normals(q)
            if (N[2] * q[2]).sum() < 0:
                q, N = q[:, ::-1], K_.normals(q[:, ::-1])
            m.add(q, CAT, v, N)
            m.add(q + .05 * N, 3, n=N)
        for i in range(6):
            b = 2 * pi * i / 6
            m.rod(V(1.95 * sin(b), -.1, 1.95 * cos(b)), V(-.42 * sin(b), 3.55, -.42 * cos(b)), .07, CAT, COKELAT, 6)
        segi(m, np.array([(-.55, 0, 1.92), (.55, 0, 1.92), (.10, 1.75, .85), (-.10, 1.75, .85)]), CAT, HITAM_T, 0)
        for d in (-1, 1):
            tanduk(m, V(.8 * d, 1.1, 1.2), unit(V(d, .5, .5)), V(0, .6, 0), .8, .11, KREM, 6, 8, .02)
    return Cetakan(g)


HITAM_T = ARANG


def tengkorak(m, c, R, s=1.0, tanduk_=True):
    bola(m, c, s * V(.34, .32, .36), CAT, R, .03 * s, KREM, 15, 10)
    bola(m, c + s * (R @ V(0, -.26, .16)), s * V(.22, .16, .22), CAT, R, .026 * s, KREM, 13, 8)
    for d in (-1, 1):
        bola(m, c + s * (R @ V(.13 * d, -.02, .30)), s * V(.085, .10, .06), HITAM, R, 0, 0, 9, 6)
        if tanduk_:
            tanduk(m, c + s * (R @ V(.26 * d, .16, 0)), R @ unit(V(d, .3, 0)), R @ V(0, .9, 0), .75 * s, .10 * s, GADING, 7, 8, .02 * s)


def api_unggun(m, T, c, s=1.0, benih=0):
    if np.linalg.norm(c + V(0, 1, 0) - m.eye) < 5.0 * s:                       # jangan menutup lensa
        return
    for i in range(6):
        a = 2 * pi * i / 6 + .3
        m.rod(c + s * V(.62 * sin(a), .05, .62 * cos(a)), c + s * V(-.12 * sin(a), .75, -.12 * cos(a)), .10 * s, CAT, ARANG if i % 2 else COKELAT, 7)
    for i in range(5):
        a = 2.4 * i
        nyala(m, c + s * V(.22 * sin(a), .28, .22 * cos(a)), s * (1.0 + .35 * (i == 0)), T, benih + i)
    bara_api(m, T, c, .9 * s, 14, 4.5 * s, .5, 40 + benih, 0, .05)


API_OR = [(-13.5, -8.0, 1.6), (5.6, -17.0, 1.6), (-12.5, 9.5, 1.4), (12.9, 9.0, 1.4), (0, -15.5, 1.9)]


def perkemahan_orc(m):
    bidang(m, OR, 330, MONS_T, 1.0)
    p, r = _lingkar(44, 23.5, 34.5, 5, ((0, .26),))
    for j in range(3):
        i = np.arange(len(p)) % 3 == j
        _tenda_kulit(j).taruh(m, OR + p[i], hadap_ke(p[i], V(0, 0, 0)), 1.1 + .5 * r[i])
    for i in range(96):                                                        # pagar kayu runcing
        a = 2 * pi * i / 96
        if abs((a + pi) % (2 * pi) - pi) < .10:
            continue
        c = OR + 37 * V(sin(a), 0, cos(a))
        u = unit(V(-.10 * sin(a) + .05 * sin(7 * i), 1, -.10 * cos(a)))
        h = 4.6 + .7 * sin(3.7 * i)
        m.rod(c - .2 * u, c + h * u, .42, CAT, COKELAT if i % 3 else BATA, 7)
        tanduk(m, c + h * u, u, V(0, 0, 0), 1.0, .42, KREM if i % 4 == 0 else COKELAT, 3, 7, .03)
    for d in (-1, 1):                                                          # gerbang taring
        q = [OR + V(d * (4.4 - 3.3 * sin(1.35 * t)), 8.6 * t, 37) for t in np.linspace(0, 1, 9)]
        for i, (a, b) in enumerate(zip(q, q[1:])):
            m.rod(a, b, .85 - .085 * i, CAT, GADING, 9)
            m.rod(a, b, .98 - .085 * i, 3, 0, 9)
    for i, (x, z) in enumerate(((-18.5, -10), (18.5, -10.5), (-19.5, 5), (19.8, 5.5))):                                                                      # totem
        c = OR + V(x, 0, z)
        for j in range(3):
            putar(m, c + V(0, 1.5 * j, 0), [.55, .72, .72, .5], [0, .15, 1.2, 1.5], CAT, (COKELAT, BATA, COKELAT)[j], garis=.04, n=13)
            for d in (-1, 1):
                bola(m, c + rot(hadap_ke(V(x, 0, z)[None], V(0, 0, 0))[0]) @ V(.24 * d, .85 + 1.5 * j, .66), V(.14, .12, .06), PIJAR, garis=.02, v=0, n=9, b=6)
        tengkorak(m, c + V(0, 4.95, 0), rot(hadap_ke(V(x, 0, z)[None], V(0, 0, 0))[0]), 1.5)
    for i in range(30):                                                        # lingkaran batu gelanggang
        a = 2 * pi * i / 30
        bola(m, OR + V(15.6 * sin(a), .10, 15.6 * cos(a)), V(.42, .32, .36), CAT, rot(2 * i), .03, ABU if i % 2 else BESI, 11, 7)
    for j, (x, z, h, w) in enumerate(((-70, -100, 46, 40), (0, -130, 62, 52), (76, -104, 50, 42), (-120, -40, 44, 36), (122, -30, 44, 38), (-100, 60, 40, 36), (100, 70, 38, 34))):
        putar(m, OR + V(x, -2, z), [w, .62 * w, .30 * w, .02], [0, .4 * h, .75 * h, h], CAT, (NAVY, TIRUS)[j % 2], garis=.2, n=11)


# ------------------------------------------------------------ gua emas troll
def gua_troll(m):
    bidang(m, TR, 60, MONS_T, 6.0, 41)
    n, k = 37, 13                                                              # dinding gua, dilihat dari dalam
    a = np.linspace(0, 2 * pi, n)
    q = np.array([[TR + V((27 * cos(e) + 1.6 * sin(5 * b + 3 * e)) * sin(b), 23 * sin(e) + .9 * sin(4 * b + 7 * e) - 1, (27 * cos(e) + 1.6 * sin(4 * b + 2)) * cos(b)) for b in a] for e in np.linspace(0, pi / 2, k)])
    N = K_.normals(q)
    if (N[4] * (q[4] - TR)).sum() > 0:
        q, N = q[:, ::-1], K_.normals(q[:, ::-1])
    L = unit(V(.30, .72, .62))
    for i in range(k - 1):                                                     # langit-langitnya berlubang: cahaya jatuh tepat di gunung emas
        for j in range(n - 1):
            d = unit(q[i:i + 2, j:j + 2].mean((0, 1)) - TR - V(0, 2, -7))
            if d @ L < .905:
                m.add(q[i:i + 2, j:j + 2], CAT, NAVY, N[i:i + 2, j:j + 2])
    r = np.random.default_rng(6).random((4, 70))
    for i in range(70):                                                        # stalaktit dan stalagmit
        b = 2 * pi * r[0, i]
        if i % 2:
            R = 6 + 17 * r[1, i]
            if unit(V(R * sin(b), 20, R * cos(b) + 7)) @ L > .84:
                continue
            y = 23 * np.sqrt(max(0, 1 - (R / 27) ** 2)) - .5
            tanduk(m, TR + V(R * sin(b), y, R * cos(b)), V(.05, -1, .02), V(0, 0, 0), 3 + 5 * r[2, i], .7 + .6 * r[3, i], TIRUS if i % 4 == 1 else NAVY, 6, 8, .07)
        elif abs((b + pi) % (2 * pi) - pi) > .5:
            R = 17 + 7 * r[1, i]
            tanduk(m, TR + V(R * sin(b), -.4, R * cos(b)), V(.04, 1, .03), V(0, 0, 0), 2 + 5 * r[2, i], .8 + .7 * r[3, i], TIRUS if i % 4 else NAVY, 6, 8, .07)
    for i in range(12):                                                        # kristal cahaya di dinding
        b = 2 * pi * i / 12 + .2
        kristal(m, TR + V(22.5 * sin(b), 3.5 + 5 * abs(sin(2.1 * i)), 22.5 * cos(b)), unit(V(-sin(b), .5, -cos(b))), 2.4, .5, 0, .05)


@lru_cache(None)
def _gunung_emas_cetak():
    def g(m):
        n, k = 49, 15
        a = np.linspace(0, 2 * pi, n)
        q = np.array([[((1 - h ** 1.15) * (9.0 + .5 * sin(4 * b)) * sin(b), 7.4 * h ** .92 + .12 * sin(9 * b + 11 * h), (1 - h ** 1.15) * (7.6 + .5 * cos(5 * b)) * cos(b)) for b in a] for h in np.linspace(0, .995, k)])
        N = K_.normals(q)
        if (N[4] * (q[4] - V(0, 1, 0))).sum() < 0:
            q, N = q[:, ::-1], K_.normals(q[:, ::-1])
        m.add(q, CAT, EMAS, N)
        m.add(q + .06 * N, 3, n=N)
        r = np.random.default_rng(4).random((6, 620))
        for i in range(620):                                                   # koin dan permata
            h, b = r[0, i] ** 1.3 * .97, 2 * pi * r[1, i]
            p = V((1 - h ** 1.15) * 9.0 * sin(b), 7.4 * h ** .92, (1 - h ** 1.15) * 7.6 * cos(b))
            R = rot(b) @ tilt(.9 + .8 * (r[2, i] - .5)) @ roll(1.2 * (r[3, i] - .5))
            if i % 19 == 0:
                bola(m, p + .1 * unit(p), V(.20, .26, .20), PIJAR, R, .03, (2, 4, 5, 1)[i // 19 % 4], 7, 5)
            else:
                s = .22 + .10 * r[4, i]
                putar(m, p + .06 * unit(p), [.01, s, s, .01], [-.03, -.03, .03, .03], CAT, KUNING if i % 3 else EMAS, R, 1, .014, 11)
        for i, (h, b, s) in enumerate(((.25, .5, 1), (.12, -.7, 1.2), (.45, 2.8, 1), (.2, -2.2, 1.1), (.35, 1.5, .9))):                                 # piala dan peti
            p = V((1 - h ** 1.15) * 9 * sin(b), 7.4 * h ** .92, (1 - h ** 1.15) * 7.6 * cos(b))
            putar(m, p, [.02, .34, .10, .08, .10, .42, .50, .46, .02], np.array([0, .02, .10, .40, .55, .72, 1.10, 1.12, .8]) * s, CAT, KUNING, tilt(.4 * sin(3 * i)) @ roll(.5 * cos(2 * i)), 1, .02, 17)
    return Cetakan(g)


# ------------------------------------------------------------ tebing harpy
def _sarang(m, c, r, benih=0):
    q = np.random.default_rng(benih).random((3, 46))
    for i in range(46):
        a = 2 * pi * i / 46 * 3
        y = .16 + .22 * (i // 16)
        p = c + V(r * (1 + .06 * (i // 16)) * sin(a), y, r * (1 + .06 * (i // 16)) * cos(a))
        d = unit(V(cos(a), .5 * (q[0, i] - .5), -sin(a)) + .35 * V(q[1, i] - .5, 0, q[2, i] - .5))
        m.rod(p - .55 * r * d, p + .55 * r * d, .075, CAT, (COKELAT, KHEKI, BATA)[i % 3], 5)
        m.rod(p - .55 * r * d, p + .55 * r * d, .105, 3, 0, 5)
    putar(m, c, [.02, r * .95, r * 1.0], [.05, .10, .5], CAT, KHEKI, garis=0, n=21)


def tebing_harpy(m):
    bidang(m, HP + V(0, -46, 0), 330, AWAN)
    tiang_batu(m, HP + V(0, -40, 0), 8.6, 39.6, 3, 0, False)
    putar(m, HP + V(0, -.62, 0), [.1, 8.4, 8.6, 8.2, .1], [-.8, -.8, .2, .58, .60], CAT, ABU, garis=.08, n=37)
    _sarang(m, HP + V(0, 0, -1.6), 2.9, 1)
    r = np.random.default_rng(15).random((5, 34))
    for j in range(34):
        a = 2 * pi * (j + .6 * r[0, j]) / 34
        R = 24 + 110 * r[1, j] ** 1.2
        if abs((a + pi) % (2 * pi) - pi) < .25 and R < 60:
            continue
        h = 28 + 34 * r[3, j]
        tiang_batu(m, HP + V(R * sin(a), -46, R * cos(a)), 3.5 + 5 * r[2, j], h, 20 + j, j % 3, j % 2 == 0)
        if R < 62 and j % 2:
            _sarang(m, HP + V(R * sin(a), -46 + h + .2, R * cos(a)), 2.0, j)
    for x, z, h in ((-6.4, -4.5, 5.2), (6.2, -5.2, 6.0), (-7.0, 2.5, 3.2)):    # duri batu berhias bulu
        tanduk(m, HP + V(x, -.3, z), unit(V(.12 * np.sign(x), 1, 0)), V(0, 0, 0), h, .75, TIRUS, 7, 9, .06)


# ------------------------------------------------------------ gurun benteng minotaur
def gurun(m):
    bidang(m, MT, 330, MONS_T, 2.0)
    for j, (x, z, h, w) in enumerate(((-90, -90, 40, 34), (-34, -150, 56, 46), (54, -140, 48, 42), (112, -70, 42, 30), (-130, 10, 36, 30), (134, 30, 38, 28))):                                                                                                 # gunung meja
        putar(m, MT + V(x, -2, z), [w, .86 * w, .80 * w, .84 * w, .74 * w, .70 * w, .02], [0, .25 * h, .5 * h, .55 * h, .85 * h, h, h + .1], CAT, BATA if j % 2 else MERAH_BARA, garis=.2, n=15)
    p, r = _lingkar(90, 26, 130, 9)
    for q, s in zip(p, r):
        bola(m, MT + q, (.5 + 1.8 * s) * V(1, .7, .9), CAT, rot(9 * s), .05, BATA if s > .5 else MERAH_BARA, 9, 6)
    putar(m, MT, [21.5, 22.4, 20.5], [-.3, .5, -.1], CAT, MERAH_BARA, garis=.06, n=61)                                                                 # bibir kawah bekas benteng


@lru_cache(None)
def _benteng():
    """Bagian-bagian benteng: [(letak, sudut, Cetakan)] agar bisa tercabut satu per satu."""
    def dinding(m):
        kotak(m, V(0, 2.2, 0), (5.2, 4.4, 1.6), CAT, KHEKI, garis=.06)
        for i in range(4):
            kotak(m, V(-1.95 + 1.3 * i, 4.8, 0), (.72, .9, 1.7), CAT, KREM, garis=.05)
        for i in range(7):
            kotak(m, V(-2.0 + 1.5 * (i % 3) + .5 * (i // 3), .8 + 1.1 * (i // 3), .82), (.9, .5, .06), CAT, BATA, garis=.02)

    def menara_(m):
        putar(m, V(0, 0, 0), [2.2, 2.0, 1.9, 2.5, 2.5, .1], [0, 1, 7.2, 7.8, 8.8, 8.81], CAT, KHEKI, garis=.07, n=21)
        for i in range(8):
            a = 2 * pi * i / 8
            kotak(m, V(2.2 * sin(a), 9.2, 2.2 * cos(a)), (.8, .9, .6), CAT, KREM, rot(a), .05)
        for d in (-1, 1):
            tanduk(m, V(1.7 * d, 8.9, .8), unit(V(d, .5, .2)), V(-.2 * d, 1.1, 0), 3.0, .42, KREM, 8, 9, .05)
        kotak(m, V(0, 5.2, 1.95), (.8, 1.5, .1), HITAM, 0, garis=.03)
        m.rod(V(0, 8.8, 0), V(0, 13.0, 0), .09, CAT, COKELAT, 6)
        segi(m, np.array([(0, 12.8, 0), (2.4, 12.3, .3), (0, 11.4, 0)]), CAT, MERAH, .03)

    def gerbang(m):
        for d in (-1, 1):
            kotak(m, V(2.3 * d, 3.2, 0), (1.7, 6.4, 2.2), CAT, KHEKI, garis=.06)
        kotak(m, V(0, 6.6, 0), (7.2, 1.7, 2.4), CAT, BATA, garis=.06)
        tengkorak(m, V(0, 8.6, .4), eye3, 3.4)
        for i in range(5):
            m.rod(V(-1.2 + .6 * i, 0, .1), V(-1.2 + .6 * i, 5.6, .1), .12, CAT, BESI, 7)

    def balai(m):
        for i, (w, h) in enumerate(((9.5, 3.4), (7.0, 3.0), (4.4, 2.8))):
            y = (0, 3.4, 6.4)[i]
            kotak(m, V(0, y + .5 * h, 0), (w, h, w), CAT, (KHEKI, KREM, BATA)[i], garis=.07)
            for x in (-.3, 0, .3):
                kotak(m, V(x * w, y + .5 * h, .5 * w + .03), (.12 * w, .5 * h, .06), HITAM, 0, garis=.03)
        for d in (-1, 1):
            tanduk(m, V(1.7 * d, 9.0, 0), unit(V(d, .4, 0)), V(-.2 * d, 1.1, 0), 4.6, .62, EMAS, 9, 10, .06)
    A, B, C, D = (Cetakan(g) for g in (dinding, menara_, gerbang, balai))
    out = [(V(0, 0, 0), 0.0, D), (V(0, 0, 14.5), 0.0, C)]
    for i in range(16):
        a = 2 * pi * (i + .5) / 16
        if abs((a + pi) % (2 * pi) - pi) < .25:
            continue
        out.append((14.5 * V(sin(a), 0, cos(a)), a, B if i % 4 == 1 else A))
    return out


# ------------------------------------------------------------ padang tinggi naga
def padang_naga(m):
    bidang(m, DR, 330, MONS_T, 3.0)
    for j, (x, z, r, h) in enumerate(((-34, -40, 26, 9), (30, -52, 32, 12), (-6, -84, 40, 16), (62, -20, 24, 8), (-66, -8, 26, 9), (-60, -110, 46, 40), (20, -150, 60, 66), (84, -110, 46, 44))):
        n = 31
        a, t = np.linspace(0, 2 * pi, n), np.linspace(0, 1, 11)
        q = np.array([[DR + V(r * (1 - u) * (1 + .07 * sin(3 * b + j)) * sin(b), h * (.5 - .5 * cos(pi * min(1, 1.1 * u))) - .3, z * 0 + r * (1 - u) * cos(b)) + V(x, 0, z) for b in a] for u in t])
        N = K_.normals(q)
        if (N[4] * (q[4] - DR - V(x, 0, z))).sum() < 0:
            q, N = q[:, ::-1], K_.normals(q[:, ::-1])
        m.add(q, MONS_T if h < 20 else CAT, 3.0 if h < 20 else (TIRUS, NAVY)[j % 2], N, q)
    p, r = _lingkar(60, 14, 90, 21)
    for i, (q, s) in enumerate(zip(p, r)):
        if q[2] > 6 and abs(q[0]) < 14:
            continue
        if i % 3 == 0:
            tanduk(m, DR + q - V(0, .2, 0), unit(V(.3 * (s - .5), 1, .2)), V(0, 0, 0), 2.5 + 4 * s, .7 + .5 * s, (ABU, BESI)[i % 2], 5, 7, .06)
        else:
            pinus(m, DR + q, 3.5 + 3 * s, i)


# ------------------------------------------------------------ rawa ogre
def rawa_ogre(m):
    bidang(m, OG, 330, MONS_T, 4.0)
    p, r = _lingkar(230, 9, 100, 31, ((0, .28), (pi, .16)))
    for j in range(8):
        i = np.arange(len(p)) % 12 == j
        _jamur_raksasa((1, 5, 9)[j % 3] if j < 6 else j).taruh(m, OG + p[i], 6 * r[i], 1.8 + 11 * r[i] ** 2)
        i = np.arange(len(p)) % 12 == 8 + j
        if j < 4:
            _pohon_bengkok(j).taruh(m, OG + p[i], 6 * r[i], 5 + 6 * r[i])


# ------------------------------------------------------------ lembah batu dengan batu tertinggi
TAKHTA = PR + V(0, 19.0, -6.0)                                                 # tempat Kesombongan duduk


def lembah_batu(m):
    bidang(m, PR, 330, MONS_T, 5.0)
    c = PR + V(0, 0, -6)
    a, t = np.linspace(0, 2 * pi, 25), np.linspace(0, 1, 13)                    # batu tertinggi: pilar bersudut
    R = np.interp(t, [0, .1, .35, .7, .93, 1], [7.4, 5.8, 4.0, 3.1, 3.5, 3.3])
    q = np.array([[c + V(R[i] * (1 + .10 * sin(5 * b + 2 * u) + .06 * sin(11 * b)) * sin(b), 19.0 * u - .02, R[i] * (1 + .10 * sin(4 * b - 3 * u)) * cos(b)) for b in a] for i, u in enumerate(t)])
    N = K_.normals(q)
    if (N[6] * (q[6] - c - V(0, 9, 0))).sum() < 0:
        q, N = q[:, ::-1], K_.normals(q[:, ::-1])
    m.add(q, CAT, BESI, N)
    m.add(q + .10 * N, 3, n=N)
    putar(m, c + V(0, 18.9, 0), [.02, 3.35, 3.5, 3.2], [.10, .10, 0, -.3], CAT, NAVY, garis=.05, n=25)
    o = TAKHTA + V(0, .1, -.9)                                                 # takhta batu di puncak
    kotak(m, o + V(0, .55, 0), (2.0, 1.1, 1.3), CAT, NAVY, garis=.05)
    for j in range(7):
        x = (j - 3) / 3
        tanduk(m, o + V(.9 * x, .9, -.55), unit(V(.35 * x, 1, -.12)), V(0, 0, 0), 3.4 - 1.5 * abs(x), .32, (PLUM, EMAS)[j % 2], 6, 7, .04)
    for d in (-1, 1):
        kotak(m, o + V(1.05 * d, 1.15, .1), (.3, .7, 1.2), CAT, EMAS, garis=.04)
    p, r = _lingkar(70, 60, 170, 41, ((0, .25),))
    for i, (x, s) in enumerate(zip(p, r)):
        tanduk(m, PR + x - V(0, 1, 0), unit(V(.25 * sin(5 * i), 1, .2 * cos(3 * i))), V(0, 0, 0), 14 + 34 * s, 5 + 6 * s, (NAVY, TIRUS)[i % 2], 7, 8, .2)
    for d in (-1, 1):                                                          # rusuk raksasa mengapit lembah
        for s in range(6):
            b0 = PR + V(d * (26 + 1.5 * s), -1, 24 - 13 * s)
            w = [b0 + V(-d * 9 * (1 - cos(z)), 17 * sin(z), 0) for z in np.linspace(0, 1.5, 8)]
            for i, (x, y) in enumerate(zip(w, w[1:])):
                m.rod(x, y, 1.0 - .10 * i, CAT, GADING, 9)
                m.rod(x, y, 1.2 - .10 * i, 3, 0, 9)


# ------------------------------------------------------------ kuil di atas awan, dan batu segelnya
def kuil5(m):
    bidang(m, KL + V(0, -30, 0), 330, AWAN)
    r = np.random.default_rng(12).random((5, 40))
    for j in range(30):
        a = 2 * pi * (j + .7 * r[0, j]) / 30
        R = 62 + 130 * r[1, j] ** 1.2
        if cos(a) > 0 and abs(sin(a)) < .42:
            continue
        if j % 5 == 0:
            R = 50 + 10 * r[1, j]
        tiang_batu(m, KL + V(R * sin(a), -36, R * cos(a)), 7 + 9 * r[2, j], 30 + 46 * r[3, j], j, 3)
    tiang_batu(m, KL + V(0, -40.6, 0), 24.0, 40, 77, 0, False)
    putar(m, KL + V(0, -.62, 0), [.1, 24.6, 24.6, 24.0, 24.0, .1], [-1.6, -1.6, .10, .12, .60, .60], CAT, ABU, garis=.10, n=61)
    putar(m, KL + V(0, -.02, 0), [.1, 23.6, 23.9], [.0, .0, -.05], CAT, KREM, garis=0, n=61)
    taiji(m, KL + V(0, .02, 0), up, 11.5, 1, 0, atas=(0, 0, -1))
    for j in range(40):
        a, b = 2 * pi * j / 40, 2 * pi * (j + 1) / 40
        if abs(sin(a)) < .22 and cos(a) > 0:
            continue
        c = KL + 23.3 * V(sin(a), 0, cos(a))
        kotak(m, c + V(0, .75, 0), (.55, 1.5, .55), CAT, KERTAS, rot(a), .04)
        bola(m, c + V(0, 1.65, 0), V(.34, .30, .34), CAT, garis=.03, v=MERAH, n=11, b=8)
        if abs(sin(b)) < .22 and cos(b) > 0:
            continue
        e = KL + 23.3 * V(sin(b), 0, cos(b))
        for h in (.55, 1.15):
            m.rod(c + V(0, h, 0), e + V(0, h, 0), .11, CAT, MERAH, 7)
            m.rod(c + V(0, h, 0), e + V(0, h, 0), .15, 3, 0, 7)
    o = KL + V(0, 0, -17.5)
    kotak(m, o + V(0, .45, -1), (22, .9, 9.6), CAT, ABU, garis=.06)
    dinding_(m, o + V(0, 3.5, -1.6), (16, 5.2, 6), eye3, 7)
    for x in (-9.4, -5.6, -3.0, 3.0, 5.6, 9.4):
        putar(m, o + V(x, .9, 2.8), [.55, .55, .42, .42, .02], [0, .3, .4, 5.6, 5.61], CAT, MERAH, garis=.05, n=15)
    kotak(m, o + V(0, 3.2, 1.55), (4.6, 4.6, .2), CAT, BATA, garis=.05)
    atap(m, o + V(0, 6.6, -.4), 25.5, 13.5, 3.6, eye3, 0, punggung=.62)
    dinding_(m, o + V(0, 11.0, -.8), (11.5, 2.4, 4.6), eye3, 5)
    atap(m, o + V(0, 12.2, -.8), 17.5, 10.5, 3.8, eye3, 0, punggung=.55)
    kotak(m, o + V(0, 5.6, 3.25), (3.6, 1.2, .2), CAT, EMAS, garis=.05)
    v, i = bentuk("pagoda")
    tempelkan(m, v, i, KL + V(-33, -9, -24), eye3, 1.15)
    tiang_batu(m, KL + V(-33, -46, -24), 12.5, 37, 78, 2)
    for a in (.62, -.62, 2.3, -2.3, 1.45, -1.45):
        lentera(m, KL + 20.4 * V(sin(a), 0, cos(a)), 1.25)
    for x, z, h, b in ((-19, -9, 8, 1), (19.5, -3, 6.5, 2), (-20, 5, 5.5, 3), (17.5, 9.5, 5, 4)):
        pinus(m, KL + V(x, 0, z), h, b)
    p = BT5 - V(0, .0, 0)                                                      # alas batu segel
    putar(m, p, [4.4, 4.4, 4.0, 4.0, 3.4, 3.4, .02], [0, .30, .32, .60, .62, .90, .90], CAT, KREM, garis=.05, n=37)
    for i in range(8):                                                         # rantai doa dan patok merah
        a = 2 * pi * (i + .5) / 8
        c = p + V(4.0 * sin(a), .3, 4.0 * cos(a))
        kotak(m, c + V(0, .6, 0), (.34, 1.3, .34), CAT, MERAH, rot(a), .03)
        bola(m, c + V(0, 1.35, 0), V(.22, .20, .22), CAT, garis=.02, v=EMAS, n=11, b=8)


BT5 = KL + V(0, 0, -5.5)


@lru_cache(None)
def _batu_cetak():
    def g(m):
        n, k = 25, 9
        a = np.linspace(0, 2 * pi, n)
        q = np.zeros((k, n, 3))
        for i, h in enumerate(np.linspace(0, 1, k)):
            R = (1 - .22 * h) * (1 - max(0, h - .72) / .28 * .75) ** .8
            w = 1 + .05 * np.sin(4 * a + 2 * h) + .04 * np.sin(7 * a - 5 * h)
            q[i] = np.stack((2.5 * R * w * np.sin(a), 0 * a + 6.0 * h, 1.7 * R * w * np.cos(a)), 1)
        N = K_.normals(q)
        if (N[4] * (q[4] - V(0, 3, 0))).sum() < 0:
            q, N = q[:, ::-1], K_.normals(q[:, ::-1])
        m.add(q, CAT, BESI, N)
        m.add(q + .07 * N, 3, n=N)
        bola(m, V(0, 5.6, 0), V(1.05, .55, .75), CAT, garis=.05, v=BESI, n=17, b=9)
    return Cetakan(g)


RETAKAN = (((0, 5.6), (.35, 4.9), (.05, 4.3), (.42, 3.6)), ((-1.7, 4.6), (-1.15, 4.2), (-1.25, 3.6), (-.7, 3.2)), ((1.75, 1.2), (1.2, 1.7), (1.35, 2.3), (.75, 2.6)), ((-1.2, .5), (-.75, 1.1), (-.95, 1.8), (-.35, 2.3)), ((.9, 5.0), (1.25, 4.3), (1.0, 3.8), (1.5, 3.1)))


def batu5(m, T, c, s=1.0, retak_=0.0, bara_=0.0, nyala_=.5, w_=0):
    """Batu segel raja iblis. retak_ 0..5 = banyaknya retakan, bara_ = cahaya merah yang bernapas dari dalam."""
    _batu_cetak().taruh(m, np.asarray(c)[None], np.array([0.0]), s)
    P = lambda x, y, z: c + s * V(x, y, z)
    z_ = lambda x, y: 1.70 * np.sqrt(max(.02, 1 - (x / (2.5 * (1 - .22 * y / 6))) ** 2)) * (1 - .22 * y / 6) * (1 - max(0, y / 6 - .72) / .28 * .75) ** .8 + .06
    taiji(m, P(0, 3.1, 1.74), V(0, .10, 1), 1.25 * s, 1, 0)
    cincin(m, P(0, 3.1, 1.80), 1.36 * s, .05 * s, tilt(pi / 2 - .10), 0)
    if nyala_ > .05:
        for j in range(8):
            a = 2 * pi * j / 8 + .4 * T
            m.ball(P(1.62 * sin(a), 3.1 + 1.62 * cos(a), 1.75), .05 * nyala_ * s, PIJAR, 7, n=7, m=5)
    for i, q in enumerate(RETAKAN):
        u = min(1.0, retak_ - i)
        if u <= .02:
            continue
        x = u * (len(q) - 1)
        n = min(len(q) - 1, int(x))
        k = list(q[:n + 1])
        if n < len(q) - 1:
            k.append(tuple(lerp(np.array(q[n]), np.array(q[n + 1]), x - n)))
        for a, b in zip(k, k[1:]):
            m.rod(P(*a, z_(*a)), P(*b, z_(*b)), .085 * s, HITAM, 0, 6)
            m.rod(P(*a, z_(*a) + .05), P(*b, z_(*b) + .05), .048 * s, PIJAR, w_, 6)
    if bara_ > .02:                                                            # napas merah di sela lingkaran
        for j in range(13):
            a = 2 * pi * j / 13
            m.ball(P(1.36 * sin(a), 3.1 + 1.36 * cos(a), 1.78), .10 * bara_ * s, PIJAR, w_, n=7, m=5)
        cincin(m, P(0, 3.1, 1.78), 1.36 * s, .085 * bara_ * s, tilt(pi / 2 - .10), w_)


def awan_(m, T, n=16, r0=34, r1=74, y=-15.0, laju=.35, pusat=None):
    q = np.random.default_rng(71).random((4, n))
    o = KL if pusat is None else pusat
    for j in range(n):
        a = 2 * pi * q[0, j] + .015 * laju * 3 * T
        R = r0 + (r1 - r0) * q[1, j]
        c = o + V(R * sin(a), y + 7 * q[2, j], R * cos(a))
        if np.linalg.norm(c - m.eye) > 16:
            gumpalan(m, c, 4.5 + 5.5 * q[3, j], j, T)


def cincin(m, c, r, tebal, R, w=0, n=49):
    a = np.linspace(0, 2 * pi, n)
    q = c + r * (np.sin(a)[:, None] * R[:, 0] + np.cos(a)[:, None] * R[:, 2])
    for x, y in zip(q, q[1:]):
        m.rod(x, y, tebal, PIJAR if w >= 0 else CAT, max(0, w), 6)


def dunia(m):
    wilayah_monster(m)
    perkemahan_orc(m)
    gua_troll(m)
    tebing_harpy(m)
    gurun(m)
    padang_naga(m)
    rawa_ogre(m)
    lembah_batu(m)
    kuil5(m)


# ############################################################ alat Part 7
import vfx as X  # noqa: E402
from scipy.ndimage import gaussian_filter1d  # noqa: E402

EFEK = {}                                                                      # efek ledakan tiap adegan: nama -> fungsi(T, eye)


def di_efek(f):
    EFEK[f.__name__[2:]] = f
    return f


KHAS = (
    _ubah("tegak", condong=(-.10, 0), kiri=(-.62, 1.10, -.10), kanan=(.62, 1.75, .55)),
    _ubah("siaga", pinggul=(0, .92, .05), condong=(.16, 0), kiri=(-1.15, 1.35, .55), kanan=(1.15, 1.35, .55)),
    _ubah("tegak", condong=(.10, 0), kiri=(-.42, 1.45, .85), kanan=(.42, 1.45, .85)),
    _ubah("tegak", condong=(.22, .10), puntir=.35, kiri=(-.30, 1.95, .60), kanan=(.55, .80, .40)),
    _ubah("tegak", pinggul=(.05, 1.0, 0), condong=(-.04, .08), puntir=-.25, kiri=(-.45, .95, .30), kanan=(.50, 1.80, .62)),
    _ubah("tegak", condong=(-.12, 0), kiri=(-1.12, .95, .60), kanan=(1.12, .95, .60)),
    _ubah("tegak", pinggul=(0, 1.0, 0), condong=(.05, .18), kiri=(-.42, 1.75, .25), kanan=(.42, .70, .45)),
)


def dosa5(m, T, j, o, yaw=0.0, s=1.0, r=None, v=None, kuat=.9):
    """Satu dosa berdiri dengan pose khasnya, bernapas."""
    v = napas(KHAS[j] if v is None else v, T, kuat, j)
    rr = dict(mata={6: .24, 4: .72, 0: .62}.get(j, .9), toleh=.08 * sin(.9 * T + j))
    if j == RAKUS:
        rr["perut"] = .25 + .4 * abs(sin(1.7 * T))
    if j == MURKA:
        rr["buka"] = .25
    rr.update(r or {})
    return sosok(m, T, f"dosa{j}", o + V(0, (.55 + .10 * sin(1.7 * T)) if j == MALAS else 0, 0), yaw, v, TINGGI[j] * s, 0, 0, 0, rr)


def _garis(*k):
    p = PchipInterpolator([q[0] for q in k], np.array([q[1:] for q in k], float))
    return lambda T: p(np.clip(T, k[0][0], k[-1][0]))


GN, KT, TH, MT8, BP = (V(x, 0, -1000.0) for x in (-1500.0, 0.0, 1500.0, 3000.0, -3000.0))
SUNS.update(kepung8=((-0.40, 0.46, 0.79), 0.70, 0.40), malam8=((-0.46, 0.44, 0.77), 0.45, 0.55), kota8=((0.36, 0.62, 0.70), 0.55, 0.18), kota8_=((-0.36, 0.62, -0.70), 0.55, 0.18), harta8=((-0.38, 0.60, 0.70), 0.62, 0.10), harta8_=((0.38, 0.60, -0.70), 0.62, 0.10), harta8k=((0.74, 0.52, 0.42), 0.62, 0.12), tambang8=((0.44, 0.58, 0.68), 0.50, 0.28), tempa8=((0.60, 0.50, 0.62), 0.70, 0.0), gelap8=((-0.30, 0.66, 0.68), 0.05, 0.55), tidur8=((-0.34, 0.52, 0.78), 0.20, 0.95), fajar8=((-0.52, 0.44, 0.73), 0.45, 0.0), fajar8_=((0.52, 0.44, -0.73), 0.45, 0.0), kenang8=((0.55, 0.50, 0.66), 0.95, 0.0))
TIGA_ = ("ren", "kaito", "lin")


def jalur(*k):
    """Jalur tokoh: (detik, x, z, hadap)."""
    return _garis(*k)


def aktor(gaya, klip, lintasan, naik=None, s=1.05, halus=.12):
    """Satu petarung: klip = [(mulai, rekaman, detik awal, kecepatan)], lintasan = [(detik, x, z, hadap)], naik = [(detik, tinggi)]."""
    p = _garis(*lintasan)
    y = None if naik is None else _garis(*naik)
    return Rekaman([(*k, p) for k in klip], gaya, s, halus, None if y is None else (lambda T: float(y(T)[0])))


def _ujung6(r, T):
    c = r.__dict__.setdefault("_uj", {})
    if T not in c:
        c[T] = r.tangan(T)
    return c[T]


def tebas6(m, T, dasar, r, q, warna, L=1.5, s=1.05, dari=.12, sampai=.05, lebar=.62):
    """Tebasan yang mengikuti ujung senjata sebenarnya."""
    if q - dari < T < q + .5:
        u = ease(q - dari, q + sampai, T)
        if u < .05:
            return
        t_ = np.linspace(q - dari + (dari + sampai) * max(0, u - .9), q - dari + (dari + sampai) * u, 21)
        g = [_ujung6(r, round(float(t), 4)) for t in t_]
        d = gaussian_filter1d(np.array([x[1] for x in g]), 1.2, axis=0, mode="nearest")
        p = gaussian_filter1d(np.array([x[0] for x in g]), 1.2, axis=0, mode="nearest") + dasar
        pudar = .06 + .92 * ease(q + sampai, q + .34, T)
        sabetan(m, p + 1.12 * L * s * d, lebar * s * d, pudar, warna)
        sabetan(m, p + .78 * L * s * d, .20 * s * d, pudar, 7)


def tanda(m, T, o, w=7):
    """Tetes keringat dan uap napas untuk tokoh yang kelelahan."""
    for j in range(3):
        z = (.8 * T + .33 * j) % 1
        m.ball(o + V(.45 * sin(2.1 * j), 2.6 + .5 * z, .45 * cos(2.1 * j)), .05 * (1 - z), PIJAR, w, n=6, m=4)


# ------------------------------------------------------------ gerbang kuil

def _nib(m, T, o, yaw, klip, t, r=None, s=.80, v=None):
    a, rig = pose(klip if isinstance(klip, dict) else cuplik(klip, t))
    if v is not None:
        a = v(a)
    return sosok(m, T, "goblin", o, yaw, a, s, 0, 0, 0, dict(dict(telinga=.55, sedih=.4, mata=1.2), _rig=rig, **{}) | (r or {}))


def bertiga6(m, T, dasar, letak, yaw, klip="Idle_Loop", t=None, rasa=(None, None, None), senjata=(.02, .02, 1.0), s=1.05):
    """Ren, Kaito, Lin; letak = [(x, z), ...]."""
    for i, n in enumerate(TIGA_):
        o = dasar + V(letak[i][0], 0, letak[i][1])
        if np.linalg.norm(o + V(0, 1.6, 0) - m.eye) < 1.5:
            continue
        k = klip[i] if isinstance(klip, (tuple, list)) else klip
        y = yaw[i] if isinstance(yaw, (tuple, list)) else yaw
        main(m, T, n, o, y, k, (T if t is None else t) + .7 * i, s, senjata[i], rasa[i])


def pintu_hitam(m, T, c, u, buka=1.0, s=1.0):
    """Pintu batu hitam menembus lantai lalu terbuka."""
    if u < .02 or s < .02:
        return
    h = 6.4 * u * s
    w = 1.22 * s
    for d in (-1, 1):
        kotak(m, c + V((w + .27 * s) * d, h / 2, 0), (.54 * s, h, .9 * s), CAT, ARANG, garis=.05)
        for j in range(3):
            tanduk(m, c + V((w + .35 * s) * d, h, 0) + V(.12 * d * j, -.8 * j * u * s, 0), unit(V(.5 * d, 1 - .3 * j, 0)), V(.2 * d, .2, 0), 1.0 * s * u, .18 * s, PLUM, 5, 6, .02)
        for j in range(4):
            m.rod(c + V((w + .02) * d, h * (.12 + .22 * j), .46 * s), c + V((w + .46 * s) * d, h * (.20 + .22 * j), .47 * s), .035 * s, PIJAR, 1, 5)
    kotak(m, c + V(0, h, 0), (2 * w + 1.3 * s, .75 * s, 1.0 * s), CAT, ARANG, garis=.05)
    pecahan(m, c + V(0, h + .15, .55 * s), eye3, T, 7, 1.6 * s)
    a = np.linspace(0, 2 * pi, 25)
    q = np.array([[c + V(w * x, h / 2 * (1 + y) - .02, .0) for x in np.linspace(-1, 1, 5)] for y in np.linspace(-1, .97, 5)])
    n = np.broadcast_to(V(0, 0, 1), q.shape)
    m.add(q, HITAM, 0, n, None, False)
    m.add(q[:, ::-1] - V(0, 0, .12), HITAM, 0, -n, None, False)
    for j in range(5):                                                         # pusaran ungu di dalamnya
        z = (.35 * T + .2 * j) % 1
        r_ = (1 - z) * w * .95 * buka
        if r_ > .05:
            p = [c + V(r_ * sin(b + 3 * z), h * .47 + r_ * 1.55 * cos(b + 3 * z) * min(1, h / 5), .05 + .01 * j) for b in np.linspace(0, 1.5 * pi, 15)]
            for x, y in zip(p, p[1:]):
                m.rod(x, y, .05 * (1 - z) + .015, PIJAR, 1, 5)


def patung_dwarf(m, c, yaw, s):
    R = rot(yaw)
    P = lambda x, y, z: c + s * (R @ V(x, y, z))
    putar(m, P(0, 0, 0), s * np.array([1.9, 1.9, 1.5, 1.6, 1.75, 1.5, .7, .02]), s * np.array([0, .3, .4, 1.8, 2.8, 3.6, 4.1, 4.15]), CAT, BESI, R, .8, .10, 17)
    bola(m, P(0, 4.65, .1), s * V(.85, .85, .85), CAT, R, .10, BESI, 17, 11)
    putar(m, P(0, 4.75, 0), s * np.array([.98, 1.0, .8, .35, .02]), s * np.array([0, .15, .65, 1.0, 1.1]), CAT, ARANG, R, 1, .10, 17)
    for i in range(5):                                                         # janggut
        tanduk(m, P(.32 * (i - 2), 4.35, .75), R @ unit(V(.05 * (i - 2), -1, .12)), V(0, 0, 0), (2.2 - .3 * abs(i - 2)) * s, .30 * s, ABU, 6, 8, .06)
    for d in (-1, 1):
        m.rod(P(1.6 * d, 3.2, 0), P(1.35 * d, 2.1, 1.0), .42 * s, CAT, BESI, 9)
        m.rod(P(1.35 * d, 2.1, 1.0), P(.15 * d, 2.4, 1.6), .36 * s, CAT, BESI, 9)
    m.rod(P(0, 0, 1.75), P(0, 4.0, 1.75), .16 * s, CAT, COKELAT, 9)
    for d in (-1, 1):
        kotak(m, P(.42 * d, 3.5, 1.75), (.85 * s, .62 * s, .16 * s), CAT, ABU, R, .08)
        kotak(m, P(1.02 * d, 3.5, 1.75), (.52 * s, 1.30 * s, .20 * s), CAT, ABU, R, .08)


GG = GN + V(0, 5.8, -150.0)                                                    # ambang gerbang


def daun_pintu(m, T, buka, getar=0.0):
    """Dua daun pintu raksasa berengsel di sisi. buka 0 = tertutup rapat, 1 = terbuka lebar."""
    for d in (-1, 1):
        a = buka * (pi / 2 - .22)
        R = rot(a * d)
        e = GG + V(12.7 * d, 0, 1.4 + getar)
        P = lambda x, y, z: e + R @ V(-x * d, y, z)
        kotak(m, P(6.3, 17.6, 0), (12.6, 35.2, 1.6), CAT, BATA, R, .2)
        for y in (3.5, 13, 22.5, 32):
            kotak(m, P(6.3, y, 0), (12.9, 1.6, 2.2), CAT, EMAS, R, .12)
            for k in range(4):
                bola(m, P(1.6 + 3.1 * k, y, 1.25), V(.42, .42, .3), CAT, R, .07, KUNING, 9, 6)
        for k in range(3):                                                     # pahatan kapak dan gunung
            x, y = 6.3, 8.2 + 9.5 * k
            for p, q in (((-3.2, -2.6), (0, 2.6)), ((0, 2.6), (3.2, -2.6)), ((-1.6, -2.6), (0, .2)), ((0, .2), (1.6, -2.6))):
                m.rod(P(x + p[0], y + p[1], .95), P(x + q[0], y + q[1], .95), .30, CAT, KHEKI, 6)
                m.rod(P(x + p[0], y + p[1], .95), P(x + q[0], y + q[1], .95), .42, 3, 0, 6)
        putar(m, P(11.6, 17.6, 1.0), [.02, 1.0, 1.15, .9, .02], [0, 0, .3, .6, .62], CAT, EMAS, R @ tilt(pi / 2), 1, .1, 17)


def gunung_dwarf(m):
    bidang(m, GN, 330, MONS_T, 3.0)
    n, k = 81, 25                                                              # gunung utama
    r = np.random.default_rng(12).random(12) * 6
    for cx, cz, W, HH, b in ((0, -205, 118, 128, 0), (-125, -215, 90, 84, 1), (128, -220, 96, 92, 2), (-60, -250, 90, 112, 3), (70, -255, 90, 104, 4)):
        a = np.linspace(0, 2 * pi, n)[None]
        t = np.linspace(0, 1, k)[:, None]
        f = 1 + .16 * np.sin(5 * a + r[b]) + .10 * np.sin(9 * a + r[b + 3]) * (1 - .3 * t) + .06 * np.sin(17 * a + 9 * t)
        R = W * (1 - t) ** .85 * f + .02
        y = HH * t ** 1.12 + 3.5 * np.sin(6 * a + 11 * t) * t * (1 - t) * 2
        p = np.stack((R * np.sin(a), y + 0 * a, R * np.cos(a)), 2) + GN + V(cx, -6, cz)
        if b == 0:                                                             # ceruk gerbang: dinding depan dibuat rata
            u = np.abs(p[..., 0] - GN[0]) < 56
            v = (p[..., 1] - GN[1] < 62) & u & (p[..., 2] > GG[2] - 6)
            p[..., 2] = np.where(v, GG[2] - 6, p[..., 2])
        N = K_.normals(p)
        if N[4, 0] @ V(0, 0, 1) < 0:
            p, N = p[:, ::-1], K_.normals(p[:, ::-1])
        m.add(p[:16], CAT, (BESI, NAVY, NAVY, TIRUS, NAVY)[b], N[:16], None, False)
        m.add(p[15:], CAT, KERTAS, N[15:], None, False)
        m.add(p + .35 * N, 3, n=N)
    kotak(m, GG + V(0, 23, -4), (64, 60, 6), CAT, BESI, garis=.3)              # muka gerbang yang dipahat
    for d in (-1, 1):
        for w, x in ((5.0, 15.5), (4.0, 21.5)):
            kotak(m, GG + V(x * d, 20, 0), (w, 42, 5), CAT, ABU if w > 4.5 else BESI, garis=.2)
            kotak(m, GG + V(x * d, 41.5, 0), (w + 1.6, 3, 6.4), CAT, KHEKI, garis=.2)
            kotak(m, GG + V(x * d, .8, 0), (w + 1.6, 3, 6.4), CAT, KHEKI, garis=.2)
        for i in range(6):
            m.rod(GG + V(15.5 * d - 1.6, 6 + 5.4 * i, 2.7), GG + V(15.5 * d + 1.6, 8.6 + 5.4 * i, 2.7), .28, PIJAR, 3, 6)
            m.rod(GG + V(15.5 * d + 1.6, 6 + 5.4 * i, 2.7), GG + V(15.5 * d - 1.6, 8.6 + 5.4 * i, 2.7), .28, PIJAR, 3, 6)
        patung_dwarf(m, GG + V(33 * d, 0, 9), -.18 * d, 5.4)
    putar(m, GG + V(0, 44.5, 1), [.02, 7, 7.4, 6.6, .02], [0, 0, 1.0, 1.8, 1.9], CAT, EMAS, tilt(pi / 2), 1, .2, 33)
    for a in range(8):
        w = 2 * pi * a / 8
        m.rod(GG + V(2.0 * sin(w), 44.5 + 2.0 * cos(w), 3.0), GG + V(5.6 * sin(w), 44.5 + 5.6 * cos(w), 2.8), .45, CAT, BATA, 7)
    q = np.array([[GG + V(x, y, -.6) for x in np.linspace(-12.8, 12.8, 5)] for y in np.linspace(0, 36, 5)])  # balairung emas di dalam
    m.add(q, CAT, BATA, np.broadcast_to(V(0, 0, 1), q.shape), None, False)
    for i, (rx, ry, w) in enumerate(((12.4, 33, (CAT, JINGGA)), (10.4, 28, (CAT, EMAS)), (8.0, 22, (CAT, KUNING)), (5.2, 15.5, (PIJAR, 3)))):
        a = np.linspace(0, pi, 33)                                             # cahaya berlapis dari balik gunung emas
        q = np.array([[GG + V(k * rx * cos(b), k * ry * sin(b), -.5 + .30 * i) for b in a] for k in (.02, .5, 1)])
        if np.cross(q[1, 1] - q[0, 1], q[1, 2] - q[1, 1])[2] < 0:
            q = q[:, ::-1]
        m.add(q, *w, np.broadcast_to(V(0, 0, 1), q.shape), None, False)
    for d in (-1, 1):                                                          # tiang di dalam balairung
        for i, x in enumerate((11.6, 8.8)):
            kotak(m, GG + V(x * d, 14 - 1.5 * i, .4 - .3 * i), (1.6 - .4 * i, 28 - 3 * i, .8), CAT, COKELAT, garis=.1)
    kotak(m, GG + V(0, -3.0, 3.6), (76, 6.0, 9.4), CAT, KHEKI, garis=.12)      # pelataran di depan pintu
    for i in range(12):                                                        # tangga
        kotak(m, GG + V(0, -.2 - .5 * i, 9 + 2.2 * i), (30 + 1.2 * i, 1.0, 2.4), CAT, KREM if i % 2 else KHEKI, garis=.08)
    r = np.random.default_rng(30).random((4, 260))
    for i in range(100):
        a = r[0, i + 80] * 2 - 1
        x, z = 150 * a, -20 - 105 * r[1, i + 80]
        if abs(x) < 15 + .05 * abs(z):
            continue
        pinus(m, GN + V(x, -.3, z), 9 + 9 * r[2, i + 80], i)
    for i in range(16):                                                        # jalan batu menuju gerbang
        kotak(m, GN + V(.8 * sin(i), .02, -8 - 7.4 * i), (5.5, .12, 5.2), CAT, KHEKI, rot(.1 * sin(2 * i)), .05)


# ############################################################ alat adegan hutan yang terbakar
from monster import BESAR, _cetak_g  # noqa: E402

WAR = "dosa1"
W_BUKA = _ubah("tegak", condong=(-.30, 0), kiri=(-1.42, 1.95, .40), kanan=(1.42, 1.95, .40))
W_DIAM = _ubah("siaga", pinggul=(0, 1.14, .05), condong=(.20, 0), kiri=(-1.15, 1.30, .55), kanan=(1.15, 1.30, .55))
W_KUMPUL = _ubah("siaga", pinggul=(0, .96, .0), condong=(.52, 0), kiri=(-.72, 1.25, .75), kanan=(.72, 1.25, .75))


def langit7_(m, T, pusat, cahaya=.03, jenis=4, malam=0.0):
    suasana(m, T, pusat, cahaya, malam)
    kubah(m, jenis)


_RND7 = np.random.default_rng(17).random((5, 60, 9))


def api_tanah7(m, T, c, r0, r1, n=22, benih=3, s=1.0, kuat=1.0):
    q = np.random.default_rng(benih).random((3, n))
    a, R = 2 * pi * q[0], r0 + (r1 - r0) * q[1]
    p = c + np.stack((R * np.sin(a), 0 * a, R * np.cos(a)), 1)
    h = s * (.8 + 1.5 * q[2]) * kuat
    ok = np.linalg.norm(p + V(0, .6, 0) - m.eye, axis=1) > 5.0 + 2.6 * h
    nyala(m, p[ok], h[ok], .8 * T, benih, warna=0)


def asap7(m, T, c=None, n=14, r0=40, r1=80, y0=26, naik=60):
    """Kepulan asap hitam bergaris tinta di atas hutan."""
    for i in range(n):
        z = (.05 * T + .618 * i) % 1
        a = 2.4 * i
        R = r0 + (r1 - r0) * ((.37 * i) % 1)
        q = c + V(R * sin(a) + 14 * z, y0 + naik * z, R * cos(a))
        if np.linalg.norm(q - m.eye) < 24:
            continue
        for j in range(3):
            b = 1.9 * j + i
            e = (3.5 + 8 * z) * (1 - z) ** .25 + .05
            bola(m, q + e * V(.9 * sin(b), .5 * cos(2 * b), .6 * cos(b)), e * V(1, .85, .9), CAT, rot(b), .22, (ARANG, PLUM, NAVY)[j], 13, 9)


@lru_cache(None)
def gerak_wrath(nama, *k):
    """Rangkaian pose raksasa yang berpegas: ancang-ancang, lewat batas, mengendap."""
    f = kunci_pose(*[(t, POSE_W[p] if p in POSE_W else p) for t, p in k])
    return Pegas(f, k[0][0], k[-1][0], 1.5, .55)


POSE_W = dict(buka=W_BUKA, diam=W_DIAM, kumpul=W_KUMPUL)


def wrath_(m, T, o, yaw, v, s, r=None, kuat=.7):
    rr = dict(marah=1.0, mata=1.0, buka=.35, senyum=-.5)
    rr.update(r or {})
    return sosok(m, T, WAR, o, yaw, napas(v, .8 * T, kuat, 1), s, 0, 0, 0, rr)


def tumbuh(*k):
    """Besar Wrath: (detik mulai, besar sesudahnya). Tiap lompatan sedikit melewati batas lalu mengendap."""
    def f(T):
        s = k[0][1]
        for (t0, b), (_, a) in zip(k[1:], k):
            u = np.clip((T - t0) / .55, 0, 1)
            s = a + (b - a) * (1 - (1 - u) ** 3 * cos(2.4 * pi * u)) if T > t0 else s
        return float(s)
    return f


def taruh_R(m, cet, p, R, s):
    """Banyak salinan satu bentuk dengan putaran bebas."""
    N, K = len(p), len(cet.v)
    c0 = np.array([0, 1.35, 0])
    a = np.repeat(cet.v[None], N, 0)
    a[:, :, :3] = np.einsum("nij,kj->nki", R, cet.v[:, :3] - c0) * s[:, None, None] + (s[:, None] * c0 + p)[:, None]
    a[:, :, 3:6] = np.einsum("nij,kj->nki", R, cet.v[:, 3:6])
    m.v.append(a.reshape(-1, 11).astype("f4"))
    m.i.append((np.arange(N, dtype="i4")[:, None] * K + cet.i + m.count).ravel())
    m.count += N * K


def bala_lempar(m, jenis, p0, yaw, th, v0, T, gerak="lari", maju=0.0, benih=0, s=None, dekat=13.0, g=13.0, putar_=6.0, ref=None, sela=3.0, laju=1.0):
    """Gerombolan yang berlari lalu terlempar pada detik th masing-masing, jatuh, dan tetap terbaring di tanah."""
    N = len(p0)
    yaw = np.broadcast_to(np.asarray(yaw, float), N)
    ref = T if ref is None else ref
    q = np.random.default_rng(benih + 31).random((3, N))
    d = np.stack((np.sin(yaw), 0 * yaw, np.cos(yaw)), 1)
    ph = p0 + d * (maju * (np.minimum(T, th) - ref_awal(ref)))[:, None]
    ok = T < th
    if ok.any():
        bala(m, jenis, ph[ok], yaw[ok], gerak, T, benih, s, dekat, sela, laju)
    k = ~ok
    if not k.any():
        return
    t, vv, p = (T - th)[k], v0[k], ph[k]
    tl = 2 * vv[:, 1] / g
    w = np.minimum(t, tl)
    x = p + vv * w[:, None] - np.stack((0 * w, .5 * g * w * w, 0 * w), 1)
    x += (vv * V(1, 0, 1)) * (.22 * (1 - np.exp(-4 * np.maximum(0, t - tl))))[:, None]
    put = np.round(putar_ * tl / (2 * pi) + .25) - .25                          # berhenti terlentang
    ang = 2 * pi * put * np.where(tl > 0, w / np.maximum(tl, .01), 1)
    S = (BESAR[jenis] if s is None else s) * (.92 + .18 * q[1][k])
    x[:, 1] = np.maximum(x[:, 1], 0) - .98 * S * np.clip((t / np.maximum(tl, .01) - .75) / .25, 0, 1)
    ya = yaw[k]
    c, si = np.cos(ya), np.sin(ya)
    ca, sa = np.cos(-ang), np.sin(-ang)
    O, I = 0 * ca, 1 + 0 * ca
    Ry = np.stack((np.stack((c, O, si), 1), np.stack((O, I, O), 1), np.stack((-si, O, c), 1)), 1)
    Rx = np.stack((np.stack((I, O, O), 1), np.stack((O, ca, -sa), 1), np.stack((O, sa, ca), 1)), 1)
    R = Ry @ Rx
    dd = np.linalg.norm(x + V(0, 1.2, 0) - m.eye, axis=1)
    rg = (3 * q[1][k] * .999).astype(int)
    f = (12 * q[0][k]).astype(int) % 12
    for z in set(zip(f.tolist(), rg.tolist(), (dd < dekat).tolist())):
        i = (f == z[0]) & (rg == z[1]) & ((dd < dekat) == z[2]) & (dd > sela)
        if i.any():
            taruh_R(m, _cetak_g(jenis, "sorak", z[0], z[1], z[2]), x[i], R[i], S[i])


def ref_awal(x):
    return x


def panah_(m, p, D, T=0.0, L=1.35, s=1.0, api=0.0, es=0.0, putar_=0.0):
    """Anak panah; ujungnya di p. Bisa membawa api dan es sekaligus."""
    D = unit(np.asarray(D, float))
    x = unit(np.cross(D, V(.03, 1, .02)))
    y = np.cross(x, D)
    a = p - L * s * D
    m.rod(a, p - .1 * s * D, .026 * s, CAT, KREM, 7)
    m.rod(a, p - .1 * s * D, .044 * s, 3, 0, 7)
    tanduk(m, p - .20 * s * D, D, V(0, 0, 0), .34 * s, .085 * s, PERAK if api + es < .1 else EMAS, 4, 7, .014 * s)
    for i in range(3):
        w = 2 * pi * i / 3
        u = cos(w) * x + sin(w) * y
        q = np.array([a + .02 * s * D, a + .30 * s * D, a + .24 * s * D + .10 * s * u, a - .06 * s * D + .12 * s * u])
        segi(m, q, CAT, HIJAU if i else MERAH)
        segi(m, q[::-1], CAT, HIJAU if i else MERAH)
    if api > .03:
        for j in range(6):
            w = putar_ + 1.05 * j
            q = p - s * (.10 + .15 * j) * D + .10 * s * (cos(w) * x + sin(w) * y)
            nyala(m, q, .22 * s * api * (1 - .07 * j), T, j, condong=tuple(-1.0 * D), gemuk=.9, warna=0)
    if es > .03:
        for j in range(6):
            w = putar_ + 1.05 * j + pi
            q = p - s * (.08 + .16 * j) * D + .07 * s * (cos(w) * x + sin(w) * y)
            kristal(m, q, unit(cos(w) * x + sin(w) * y + 1.2 * D), .34 * s * es, .060 * s, 0, .012 * s)


def hujan_panah(m, T, A, B, t0, lama=.55, busur_t=1.6, tancap=None):
    """Tembakan serentak: A titik asal (N,3), B titik sasaran (N,3), t0 detik lepas tiap panah. Sesudah kena, panah habis terbakar."""
    for i, (a, b, t) in enumerate(zip(A, B, np.broadcast_to(t0, len(A)))):
        u = (T - t) / lama
        if not 0 < u < 1.9:
            continue
        f = lambda w: lerp(a, b, w) + V(0, busur_t * 4 * w * (1 - w), 0)
        if u < 1:
            p = f(u)
            if np.linalg.norm(p - m.eye) > 1.5:
                panah_(m, p, f(u + .01) - f(u - .01), T, 1.25)
        else:
            nyala(m, b, .62 * (1 - (u - 1) / .9), T, i, warna=0)


# ############################################################ kota di dalam gunung
def _tiang_dwarf(m, c, h, w=2.6, warna=ABU, rune=3):
    """Tiang persegi berpahat, berlapis cincin kuningan dan rune menyala."""
    kotak(m, c + V(0, h / 2, 0), (w, h, w), CAT, warna, garis=.09)
    for y, k in ((.7, 1.45), (h * .30, 1.12), (h * .62, 1.12), (h - .9, 1.5)):
        kotak(m, c + V(0, y, 0), (w * k, 1.3 if k > 1.3 else .55, w * k), CAT, KHEKI if k > 1.3 else EMAS, garis=.07)
    if rune is not None:
        for e in range(4):
            R = rot(e * pi / 2)
            P = lambda x, y: c + R @ V(x, y, w / 2 + .06)
            for j, y in enumerate((h * .40, h * .50)):
                m.rod(P(-.35 * w / 2.6 * 1.6, y), P(0, y + .9), .09, PIJAR, rune, 5)
                m.rod(P(0, y + .9), P(.35 * w / 2.6 * 1.6, y), .09, PIJAR, rune, 5)
                if j:
                    m.rod(P(0, y - .4), P(0, y + .9), .09, PIJAR, rune, 5)


def muka_satu(m, q, bahan, v, N, garis=.10):
    """Bidang satu sisi menghadap N dengan garis tepi; tidak berkedip seperti bidang dua sisi yang jauh dari kamera."""
    q = np.asarray(q, float)
    k = q[[0, 1, 3, 2]].reshape(2, 2, 3)
    if np.cross(k[1, 0] - k[0, 0], k[0, 1] - k[0, 0]) @ N < 0:
        k = k[:, ::-1]
    m.add(k, bahan, v, np.broadcast_to(np.asarray(N, float), k.shape), None, False)
    for a, b in zip(q, np.roll(q, -1, 0)):
        if np.linalg.norm(b - a) > .01:
            m.rod(a, b, garis, CAT, ARANG, 5)


def _muka_rumah(m, c, R, benih=0):
    """Muka rumah dwarf yang dipahat di dinding batu: pintu bundar, jendela menyala, balkon."""
    q = np.random.default_rng(benih).random(8)
    P = lambda x, y, z: c + R @ V(x, y, z)
    w, h = 6.4 + 1.6 * q[0], 7.0 + 3.0 * q[1]
    kotak(m, P(0, h / 2, .2), (w, h, 1.6), CAT, (ABU, KHEKI, BATA, TIRUS)[benih % 4], R, .08)
    atap_ = [P(-w / 2 - .6, h, 1.2), P(w / 2 + .6, h, 1.2), P(0, h + 2.6 + q[2], 1.2)]
    muka_satu(m, np.array([atap_[0], atap_[1], atap_[2], atap_[2]]), CAT, (BATA, COKELAT, NAVY)[benih % 3], R @ V(0, 0, 1), .10)
    kotak(m, P(0, h, .7), (w + 1.4, .5, 2.2), CAT, COKELAT, R, .06)
    putar(m, P(0, 1.7, 1.0), [.02, 1.45, 1.62, 1.45, .02], [0, 0, .10, .2, .2], CAT, COKELAT, R @ tilt(pi / 2), 1, .06, 21)
    putar(m, P(0, 1.7, 1.17), [.02, 1.20, .02], [0, .04, .06], CAT, (HIJAU, MERAH_BARA, NAVY)[benih % 3], R @ tilt(pi / 2), 1, .05, 21)
    m.ball(P(.7, 1.7, 1.35), .13, CAT, EMAS, n=9, m=6)
    for x in (-w * .30, w * .30):
        for y in (h * .52, h * .80):
            if (benih + int(10 * x)) % 5 == 0:
                continue
            putar(m, P(x, y, 1.0), [.02, .78, .92, .78, .02], [0, 0, .06, .12, .12], CAT, COKELAT, R @ tilt(pi / 2), 1, .05, 15)
            putar(m, P(x, y, 1.13), [.02, .68, .02], [0, .02, .03], CAT, KUNING if q[4] > .3 else JINGGA, R @ tilt(pi / 2), 1, 0, 15)
            m.rod(P(x, y - .66, 1.22), P(x, y + .66, 1.22), .06, CAT, COKELAT, 5)
            m.rod(P(x - .66, y, 1.22), P(x + .66, y, 1.22), .06, CAT, COKELAT, 5)


def lampu_gantung(m, c, y1, s=1.0, w=3):
    """Lentera besi dwarf yang tergantung pada rantai."""
    m.rod(c + V(0, .8 * s, 0), V(c[0], y1, c[2]), .05, CAT, ARANG, 5)
    putar(m, c, s * np.array([.02, .42, .50, .50, .42, .10]), s * np.array([-.72, -.70, -.60, .46, .56, .80]), CAT, ARANG, garis=.04 * s, n=9)
    for i in range(6):
        a = 2 * pi * i / 6
        kotak(m, c + .47 * s * V(sin(a), -.05 / .47, cos(a)), (.30 * s, .72 * s, .06 * s), PIJAR, w, rot(a), .02 * s)


def _petak(m, x0, x1, z0, z1, c, bahan, v, n=25):
    X, Z = np.meshgrid(np.linspace(x0, x1, n), np.linspace(z0, z1, n))
    p = np.stack((X, 0 * X, Z), 2) + c
    if np.cross(p[1, 0] - p[0, 0], p[0, 1] - p[0, 0])[1] < 0:
        p = p[:, ::-1]
    m.add(p, bahan, v, np.broadcast_to(up, p.shape), p, False)


def _bidang_tegak(m, a, b, y0, y1, N, v, n=9):
    """Dinding datar dari a ke b, muka ke arah N."""
    t, y = np.meshgrid(np.linspace(0, 1, n), np.linspace(y0, y1, n))
    p = np.asarray(a, float) + t[..., None] * (np.asarray(b, float) - a) + y[..., None] * up
    if np.cross(p[1, 0] - p[0, 0], p[0, 1] - p[0, 0]) @ N < 0:
        p = p[:, ::-1]
    m.add(p, CAT, v, np.broadcast_to(np.asarray(N, float), p.shape), None, False)


def kota_dwarf(m):
    """Jalan raya bawah tanah: rumah-rumah dipahat di kedua sisi, tiang raksasa, lampu gantung."""
    _petak(m, -34, 34, -120, 34, KT, MONS_T, 8.0, 41)
    _petak(m, -2.6, 2.6, -120, 34, KT + V(0, .03, 0), CAT, MERAH_BARA, 9)     # permadani jalan
    for d in (-1, 1):
        for z0, z1 in ((-120, 34),):
            m.rod(KT + V(2.75 * d, .05, z0), KT + V(2.75 * d, .05, z1), .16, CAT, EMAS, 5)
        _bidang_tegak(m, KT + V(17 * d, 0, 34), KT + V(17 * d, 0, -120), 0, 44, V(-d, 0, 0), NAVY)
        for i in range(12):
            z = 26 - 12.5 * i
            _muka_rumah(m, KT + V(16.2 * d, 0, z), rot(-d * pi / 2), 3 * i + (d > 0))
            _muka_rumah(m, KT + V(16.6 * d, 15.5, z + 3), rot(-d * pi / 2), 5 * i + 2 * (d > 0) + 1)
            kotak(m, KT + V(15.2 * d, 14.6, z), (4.2, .7, 12.5), CAT, KHEKI, garis=.08)                                                           # jalan setapak lantai dua
            m.rod(KT + V(13.3 * d, 15.9, z - 6.2), KT + V(13.3 * d, 15.9, z + 6.2), .10, CAT, EMAS, 5)
            _tiang_dwarf(m, KT + V(10.4 * d, 0, z - 6.2), 30, 2.4, ABU if i % 2 else BESI)
            if i % 2 == 0:
                lampu_gantung(m, KT + V(6.4 * d, 7.6, z), 30, 1.5)
    kotak(m, KT + V(0, 37, -43), (40, 2, 160), CAT, ARANG, garis=.1)
    for i in range(13):                                                        # rusuk langit-langit
        z = 32 - 12.5 * i
        kotak(m, KT + V(0, 31.4, z - 6.0), (26, 2.6, 2.6), CAT, BESI, garis=.1)
    for d in (-1, 1):                                                          # gerbang dalam menuju ruang harta
        patung_dwarf(m, KT + V(7.4 * d, 0, -104), -.1 * d, 3.6)
    kotak(m, KT + V(0, 20, -118), (40, 44, 3), CAT, BESI, garis=.2)
    a = np.linspace(0, pi, 27)
    for i, (r_, h_, v_) in enumerate(((7.6, 18, (CAT, BATA)), (6.4, 15.6, (CAT, JINGGA)), (4.8, 12, (CAT, KUNING)), (3.0, 8, (PIJAR, 3)))):
        q = np.array([[KT + V(k * r_ * cos(b), k * h_ * sin(b), -116.4 + .7 * i) for b in a] for k in (.02, .5, 1)])
        if np.cross(q[1, 1] - q[0, 1], q[1, 2] - q[1, 1])[2] < 0:
            q = q[:, ::-1]
        m.add(q, *v_, np.broadcast_to(V(0, 0, 1), q.shape), None, False)


# ---- ruang harta: gunung emas di atas panggung yang ditopang satu pilar
LUB, R_LUB = TH + V(0, 0, -22.0), 17.0                                         # lantai yang nanti runtuh
Y_PG, R_PG = 7.2, 11.6                                                         # panggung harta
_N_JURING = 18


def ruang_harta(m):
    a = np.linspace(0, 2 * pi, 73)                                             # lantai berlubang di sekeliling pilar
    q = np.array([[LUB + V(R * sin(b), 0, R * cos(b)) for b in a] for R in (R_LUB, 20, 24, 29, 35, 42, 50, 58, 66, 74)])
    if np.cross(q[1, 0] - q[0, 0], q[0, 1] - q[0, 0])[1] < 0:
        q = q[:, ::-1]
    m.add(q, MONS_T, 8.0, np.broadcast_to(up, q.shape), q, False)
    q = np.array([[LUB + V((R_LUB + .0) * sin(b), y, (R_LUB + .0) * cos(b)) for b in a] for y in np.linspace(-70, 0, 8)])   # dinding jurang
    N = -(q - LUB) * V(1, 0, 1) / R_LUB
    if (np.cross(q[1, 0] - q[0, 0], q[0, 1] - q[0, 0]) * N[0, 0]).sum() < 0:
        q, N = q[:, ::-1], N[:, ::-1]
    m.add(q, CAT, NAVY, N, None, False)
    for i in range(26):                                                        # batu-batu menonjol di dinding jurang
        b, y = 2.4 * i, -4 - 2.5 * i
        kotak(m, LUB + V(16.4 * sin(b), y, 16.4 * cos(b)), (3.4, 2.4, 2.2), CAT, (BESI, ARANG)[i % 2], rot(b) @ roll(.3 * sin(i)), .08)
    putar(m, LUB, [R_LUB, R_LUB + .5, R_LUB + .5], [.10, .10, -.1], CAT, EMAS, garis=.05, n=73)
    n, k = 49, 15                                                              # kubah batu dilihat dari dalam
    c = TH + V(0, 0, -8)
    a = np.linspace(0, 2 * pi, n)
    q = np.array([[c + V((60 * cos(e) + 1.2 * sin(5 * b + 3 * e)) * sin(b), 56 * sin(e) - 1, (60 * cos(e) + 1.2 * sin(4 * b)) * cos(b)) for b in a] for e in np.linspace(0, pi / 2, k)])
    N = K_.normals(q)
    if (N[4] * (q[4] - c)).sum() > 0:
        q, N = q[:, ::-1], K_.normals(q[:, ::-1])
    m.add(q, CAT, NAVY, N, None, False)
    for i in range(14):                                                        # tiang raksasa dan busur di keliling ruangan
        b = 2 * pi * (i + .5) / 14
        p = c + V(40 * sin(b), 0, 40 * cos(b))
        _tiang_dwarf(m, p, 27, 4.2, ABU if i % 2 else BESI)
        e = c + V(40 * sin(b + 2 * pi / 14), 0, 40 * cos(b + 2 * pi / 14))
        w = [lerp(p, e, t) + V(0, 27 + 4.5 * sin(pi * t), 0) for t in np.linspace(0, 1, 7)]
        for x, y in zip(w, w[1:]):
            m.rod(x, y, 1.1, CAT, KHEKI, 6)
        lampu_gantung(m, c + V(33 * sin(b + .22), 11, 33 * cos(b + .22)), 30, 2.2)
    for i in range(14):                                                        # panji kaum dwarf dan urat emas di dinding
        b = 2 * pi * i / 14
        R = rot(b + pi)
        p = c + V(50 * sin(b), 20, 50 * cos(b))
        P = lambda x, y, z=0: p + R @ V(x, y, z)
        kotak(m, P(0, 1.0, -.2), (6.4, 16.0, .4), CAT, (MERAH_BARA, TIRUS)[i % 2], R, .12)
        kotak(m, P(0, -6.6, -.1), (6.7, .5, .6), CAT, EMAS, R, .08)
        for x, y, x1, y1 in ((-1.9, -2, 0, 4.5), (0, 4.5, 1.9, -2), (-1.0, -2, 0, 1.4), (0, 1.4, 1.0, -2)):
            m.rod(P(x, y, .2), P(x1, y1, .2), .28, CAT, EMAS, 6)
    for i, (x, z, s) in enumerate(((-24, 2, .40), (25, -2, .44), (-27, -16, .5), (28, -20, .5), (-20, 18, .30), (22, 17, .32), (-22, -40, .5), (22, -42, .5), (0, -45, .5))):
        _gunung_emas_cetak().taruh(m, (TH + V(x, -.1, z))[None], np.array([1.3 * i]), s)


@lru_cache(None)
def _juring(j):
    """Satu potong lantai bundar di sekitar pilar, dengan bagian dalam dan luar."""
    b0, b1 = 2 * pi * j / _N_JURING, 2 * pi * (j + 1) / _N_JURING

    def g(k):
        r0, r1 = ((3.0, 9.6), (9.6, R_LUB - .05))[k]
        c = V(.5 * (r0 + r1) * sin(.5 * (b0 + b1)), 0, .5 * (r0 + r1) * cos(.5 * (b0 + b1)))

        def f(m):
            b = np.linspace(b0, b1, 6)
            A = np.array([[V(R * sin(x), 0, R * cos(x)) - c for x in b] for R in (r0, r1)])
            if np.cross(A[1, 0] - A[0, 0], A[0, 1] - A[0, 0])[1] < 0:
                A = A[:, ::-1]
            w = ((KHEKI, ABU), (BESI, ABU))[k][j % 2]
            m.add(A, CAT, w, np.broadcast_to(up, A.shape), None, False)
            t = A * .90 + V(0, .012, 0)
            m.add(t, CAT, (ABU, KHEKI)[(j + k) % 2] if k else (BATA, KHEKI)[j % 2], np.broadcast_to(up, A.shape), None, False)
            for R in (r0, r1):                                                 # tebal lempeng
                q = np.array([[V(R * sin(x), y, R * cos(x)) - c for x in b] for y in (-1.5, 0)])
                n = V(sin(.5 * (b0 + b1)), 0, cos(.5 * (b0 + b1))) * (1 if R == r1 else -1)
                if np.cross(q[1, 0] - q[0, 0], q[0, 1] - q[0, 0]) @ n < 0:
                    q = q[:, ::-1]
                m.add(q, CAT, BESI, np.broadcast_to(n, q.shape), None, False)
            for x in (b0, b1):
                q = np.array([[V(R * sin(x), y, R * cos(x)) - c for R in np.linspace(r0, r1, 4)] for y in (-1.5, 0)])
                n = V(cos(x), 0, -sin(x)) * (1 if x == b1 else -1)
                if np.cross(q[1, 0] - q[0, 0], q[0, 1] - q[0, 0]) @ n < 0:
                    q = q[:, ::-1]
                m.add(q, CAT, BESI, np.broadcast_to(n, q.shape), None, False)
        return c, f
    return tuple((c, Cetakan(f)) for c, f in (g(0), g(1)))


def pita(m, x, y, N, w0, w1, bahan, v):
    """Pita tipis menempel di permukaan bernormal N, untuk retakan."""
    s = np.cross(N, y - x)
    s = s / max(np.linalg.norm(s), 1e-6)
    q = np.array([[x - w0 * s, x + w0 * s], [y - w1 * s, y + w1 * s]])
    if np.cross(q[1, 0] - q[0, 0], q[0, 1] - q[0, 0]) @ N < 0:
        q = q[:, ::-1]
    m.add(q, bahan, v, np.broadcast_to(np.asarray(N, float), q.shape), None, False)


def lantai_harta(m, T, t0=None, retak_=0.0):
    """Lempeng lantai. t0 = detik lantai mulai runtuh; potongan dekat pilar jatuh lebih dulu."""
    for j in range(_N_JURING):
        for k, (c, cet) in enumerate(_juring(j)):
            q = abs(sin(3.7 * j + 1.9 * k))
            t = -1 if t0 is None else T - t0 - (.02 + .22 * q if k == 0 else .22 + .34 * q)
            if t <= 0:
                g = V(0, -.10 * retak_ * q, 0)
                cet.taruh(m, (LUB + c + g)[None], np.array([0.0]), 1.0)
            else:
                y = -7.5 * t * t - 1.0 * t
                if y > -75:
                    R = rot(.3 * t * (q - .5)) @ _arah_(unit(V((q - .5) * 1.6 * t, 1, .9 * t * (abs(sin(5.1 * j)) - .5))))
                    taruh_bebas_(m, cet, (LUB + c + V(0, y, 0))[None], R[None], np.array([1.0]))
    if retak_ > .02 and (t0 is None or T < t0 + .12):                          # retakan menjalar dari pilar
        for j in range(11):
            b = 2 * pi * j / 11 + .2
            n = 6
            L = 14.5 * min(1.0, retak_ * (1.0 + .3 * sin(4 * j)))
            w = [LUB + V((2.6 + L * i / n) * sin(b + .16 * sin(3 * i + j)), .05, (2.6 + L * i / n) * cos(b + .16 * sin(3 * i + j))) for i in range(n + 1)]
            for i, (x, y) in enumerate(zip(w, w[1:])):
                pita(m, x, y, up, .24 * (1 - i / 7), .24 * (1 - (i + 1) / 7), HITAM, 0)
                pita(m, x + V(0, .02, 0), y + V(0, .02, 0), up, .10 * (1 - i / 7), .10 * (1 - (i + 1) / 7), PIJAR, 0)


def pilar_harta(m, T, hancur=None, retak_=0.0, turun=0.0, miring=0.0, emas=1.25, getar=0.0):
    """Pilar tunggal, panggung, dan gunung emas di atasnya. hancur = detik sejak dihantam."""
    g = V(getar * sin(47 * T), 0, getar * cos(41 * T))
    if hancur is None:
        putar(m, LUB + g + V(0, -1.4, 0), [3.4, 3.4, 2.7, 2.5, 2.5, 2.7, 3.9, 4.4], [0, 2.0, 2.4, 3.2, 5.6, 6.2, 7.4, 7.6], CAT, ABU, garis=.10, n=17)
        for y, r_ in ((2.0, 2.72), (3.9, 2.72)):
            putar(m, LUB + g + V(0, y, 0), [r_, r_ + .12, r_], [-.22, 0, .22], CAT, EMAS, garis=.05, n=17)
        for j in range(8):
            b = 2 * pi * j / 8
            P = lambda x, y: LUB + g + V((2.62) * sin(b + x), y, 2.62 * cos(b + x))
            m.rod(P(-.10, 2.55), P(0, 3.35), .07, PIJAR, 3, 5)
            m.rod(P(0, 3.35), P(.10, 2.55), .07, PIJAR, 3, 5)
        for j in range(18):                                                    # retakan pilar
            if retak_ * 18 > j:
                b = -.80 + 1.6 * ((.618 * j) % 1)
                b += (0, pi / 2)[j % 2]                                        # sisi depan dan sisi yang ditebas
                z_ = b + np.cumsum(.20 * (np.random.default_rng(100 + j).random(7) - .5) + .05 * (-1) ** np.arange(7))
                w = [LUB + g + V(2.80 * sin(z_[i]), 1.0 + .9 * ((.37 * j) % 1) + (.42 + .16 * abs(sin(3 * i + j))) * i, 2.80 * cos(z_[i])) for i in range(6)]
                for i, (x, y) in enumerate(zip(w, w[1:])):
                    n_ = unit((x - LUB) * V(1, 0, 1))
                    pita(m, x, y, n_, .21 * (1 - i / 7), .21 * (1 - (i + 1) / 7), HITAM, 0)
                    pita(m, x + .02 * n_, y + .02 * n_, n_, .10 * (1 - i / 7), .10 * (1 - (i + 1) / 7), PIJAR, 0)
    o = LUB + g + V(0, -turun, 0)
    R = tilt(miring) @ roll(.6 * miring)
    if turun < 70:
        P = lambda x, y, z: o + R @ V(x, y, z)
        putar(m, P(0, 6.0, 0), [.02, 4.0, R_PG - .6, R_PG, R_PG, .02], [0, 0, .5, .8, 1.25, 1.26], CAT, KHEKI, R, 1, .10, 41)
        for i in range(16):                                                    # rusuk emas di bawah panggung
            a = 2 * pi * i / 16
            m.rod(P(4.1 * sin(a), 6.0, 4.1 * cos(a)), P((R_PG - .7) * sin(a), 6.42, (R_PG - .7) * cos(a)), .20, CAT, EMAS if i % 2 else BESI, 6)
            if i % 2:
                m.ball(P(7.8 * sin(a), 6.05, 7.8 * cos(a)), .24, PIJAR, 3, n=8, m=6)
        putar(m, P(0, 7.0, 0), [R_PG, R_PG + .22, R_PG], [-.25, 0, .25], CAT, EMAS, R, 1, .05, 41)
        if emas > .05:
            taruh_bebas_(m, _gunung_emas_cetak(), P(0, Y_PG - .1, 0)[None], R[None], np.array([emas]))


def takhta_emas(m, c, R=eye3):
    P = lambda x, y, z: c + R @ V(x, y, z)
    kotak(m, P(0, .45, 0), (1.9, .9, 1.5), CAT, UNGU, R, .05)
    kotak(m, P(0, 1.75, -.72), (2.1, 3.1, .34), CAT, EMAS, R, .05)
    for d in (-1, 1):
        kotak(m, P(1.02 * d, 1.05, .05), (.30, .55, 1.6), CAT, EMAS, R, .04)
        bola(m, P(1.02 * d, 1.45, .8), V(.24, .24, .24), CAT, R, .03, KUNING, 11, 8)
        tanduk(m, P(.86 * d, 3.2, -.72), R @ V(.25 * d, 1, 0), V(0, 0, 0), 1.0, .24, KUNING, 5, 7, .03)
    bola(m, P(0, 3.5, -.72), V(.36, .42, .22), CAT, R, .04, MERAH, 9, 6)


# ---- tambang emas
def tambang(m):
    bidang(m, MT8, 70, MONS_T, 6.0, 41)
    a = np.linspace(-1.35, 1.35, 41)
    y = np.linspace(0, 40, 17)
    q = np.array([[MT8 + V((34 + 2.2 * sin(3 * b + h * .3) + 1.5 * sin(7 * b - .4 * h) - .22 * h) * sin(b), h - 1, 14 - (40 + 2.2 * sin(4 * b + .5 * h) - .25 * h) * cos(b)) for b in a] for h in y])
    N = K_.normals(q)
    if N[4, 20] @ V(0, 0, 1) < 0:
        q, N = q[:, ::-1], K_.normals(q[:, ::-1])
    m.add(q, CAT, BATA, N, None, False)
    r = np.random.default_rng(3).random((5, 150))
    for i in range(150):                                                       # bongkah emas di dinding
        j, k = int(3 + 34 * r[0, i]), int(1 + 13 * r[1, i] ** 1.3)
        p, n_ = q[k, j], N[k, j]
        s = .35 + 1.1 * r[2, i] ** 2
        bola(m, p + .2 * s * n_, s * V(1, .8, .9), CAT, rot(6 * r[3, i]) @ tilt(3 * r[4, i]), .05, KUNING if i % 3 else EMAS, 7, 5)
    for h, z in ((7.0, -15.5), (14.0, -18.0)):                                 # dua teras kayu
        for i in range(17):
            x = -24 + 3 * i
            zz = z + .012 * x * x
            kotak(m, MT8 + V(x, h, zz), (2.95, .4, 4.6), CAT, COKELAT if i % 2 else KHEKI, garis=.05)
            if i % 2 == 0:
                m.rod(MT8 + V(x, -.5, zz + 1.8), MT8 + V(x, h, zz + 1.8), .20, CAT, COKELAT, 7)
    for i, (x, z) in enumerate(((-11, 2), (10, 4), (-15, -7), (16, -8), (2, -11))):   # kereta tambang penuh emas
        c = MT8 + V(x, 0, z)
        R = rot(.5 * sin(3 * i))
        kotak(m, c + V(0, .95, 0), (2.0, 1.1, 1.4), CAT, BESI, R, .06)
        _gunung_emas_cetak().taruh(m, (c + V(0, 1.3, 0))[None], np.array([i]), .105)
        for d in (-1, 1):
            for e in (-1, 1):
                putar(m, c + R @ V(.65 * d, .28, .78 * e), [.02, .3, .3, .02], [-.08, -.08, .08, .08], CAT, ARANG, R @ tilt(pi / 2), 1, .04, 13)
    for i in range(7):
        lampu_gantung(m, MT8 + V(-18 + 6 * i, 5.6 + 2 * (i % 2), -8 + 5 * (i % 2)), 34, 1.1)


# ---- bengkel tempa
def bengkel(m):
    c = BP
    _petak(m, -16, 16, -12, 16, c, MONS_T, 8.0, 21)
    _bidang_tegak(m, c + V(-14, 0, -9), c + V(14, 0, -9), 0, 14, V(0, 0, 1), BATA)
    for d in (-1, 1):
        _bidang_tegak(m, c + V(12 * d, 0, -9), c + V(12 * d, 0, 16), 0, 14, V(-d, 0, 0), COKELAT)
    for i in range(30):                                                        # batu dinding
        x, y = -11.5 + 4.1 * (i % 6) + (i // 6 % 2) * 1.6, 1.0 + 2.3 * (i // 6)
        if abs(x) > 3.6 or y > 7.5:
            kotak(m, c + V(x, y, -8.9), (3.4, 1.8, .4), CAT, (BESI, ABU, KHEKI)[(i * 7) % 3], garis=.06)
    kotak(m, c + V(0, 5.8, -8.2), (7.6, 2.2, 2.6), CAT, BESI, garis=.08)       # tungku
    for d in (-1, 1):
        kotak(m, c + V(3.0 * d, 2.4, -8.2), (1.6, 4.8, 2.6), CAT, ABU, garis=.08)
    kotak(m, c + V(0, 9.6, -8.5), (4.0, 6.0, 1.8), CAT, BESI, garis=.08)
    kotak(m, c + V(0, 2.4, -8.9), (4.6, 4.8, .3), HITAM, 0, garis=0)
    kotak(m, c + V(0, .5, -7.8), (4.6, 1.0, 1.8), CAT, ARANG, garis=.05)
    putar(m, LND + V(0, -1.05, 0), [.75, .85, .62, .62, .02], [0, .15, .4, .62, .63], CAT, COKELAT, garis=.05, n=15)                              # landasan
    kotak(m, LND + V(0, -.28, 0), (.72, .32, .55), CAT, ARANG, garis=.04)
    kotak(m, LND + V(0, -.08, 0), (1.75, .26, .74), CAT, BESI, garis=.05)
    tanduk(m, LND + V(.85, -.10, 0), V(1, .06, 0), V(0, 0, 0), .75, .20, BESI, 5, 9, .04)
    putar(m, c + V(-4.6, 0, -3.4), [.75, .88, .92, .84, .02], [0, .3, .8, 1.35, 1.36], CAT, COKELAT, garis=.05, n=17)                            # tong air
    putar(m, c + V(-4.6, 1.30, -3.4), [.02, .78, .02], [0, .04, .05], CAT, LANGIT, garis=0, n=17)
    for i in range(5):                                                         # rak kapak
        kapak(m, c + V(6.2 + 1.05 * i, 2.7, -8.4), V(0, 1, 0), 1.3, .85, i % 2 == 0, (PERAK, BESI)[i % 2])
    kotak(m, c + V(8.3, 2.5, -8.5), (6.4, .3, .5), CAT, COKELAT, garis=.04)
    kotak(m, c + V(-9.2, 5.4, -8.8), (3.6, 4.2, .3), CAT, COKELAT, garis=.08)  # jendela fajar
    kotak(m, c + V(-9.2, 5.4, -8.62), (3.0, 3.6, .1), PIJAR, 7, garis=0)
    m.rod(c + V(-9.2, 3.5, -8.5), c + V(-9.2, 7.3, -8.5), .10, CAT, COKELAT, 5)
    m.rod(c + V(-10.8, 5.4, -8.5), c + V(-7.6, 5.4, -8.5), .10, CAT, COKELAT, 5)


LND = BP + V(0, 1.10, -.3)


def dunia(m):
    gunung_dwarf(m)
    kota_dwarf(m)
    ruang_harta(m)
    tambang(m)
    bengkel(m)


# ############################################################ alat adegan Part 8
def dekat_(m, o, r=1.9, h=1.6):
    return np.linalg.norm(np.asarray(o, float) + V(0, h, 0) - m.eye) < r


def orang(m, T, n, o, yaw, klip="Idle_Loop", t=None, r=None, senjata=None, s=None, v=None, sela=1.8):
    """Satu tokoh dari rekaman gerak: ren, kaito, lin, sorrel, nib, bruna, raja, atau dwarf."""
    if dekat_(m, o, sela, 1.6 if n not in ("nib",) else 1.0):
        return None
    w, rig = pose(klip if isinstance(klip, dict) else cuplik(klip, T if t is None else t))
    if v is not None:
        w = v(w.copy())
    elif n == "sorrel" and klip != "Walk_Loop":                                # busur tegak di samping depan, tidak pernah melewati wajah
        w = w.copy()
        w[12:15] = w[0:3] + V(-.62, .22 + .02 * sin(2 * T), .66)
        w[15:18] = w[0:3] + V(.56, -.12, .24)
    g = {"nib": "goblin", "raja": "raja_dwarf"}.get(n, n)
    s = s or {"nib": .84, "raja": .92, "bruna": .88, "dwarf": .82}.get(n, 1.05)
    d = {"ren": .02, "kaito": .02, "lin": 1.0, "sorrel": 1.0}.get(n, 0) if senjata is None else senjata
    rr = dict(_rig=rig)
    if n == "sorrel":
        rr.update(arah=(0, .10, 1), angin=(.15, 0, .2), panah=5)
    if n == "nib":
        rr.update(telinga=.35, sedih=.35, mata=1.2)
    rr.update(r or {})
    if n != "bruna":
        rr.pop("punggung", None)
    return sosok(m, T, g, o, yaw, w, s, 0, 0, d, rr)


LIMA_ = ("ren", "kaito", "lin", "sorrel", "nib")


def rombongan8(m, T, c, letak, yaw, klip="Idle_Loop", laju=1.0, r=None, sela=2.0, kecuali=()):
    for i, n in enumerate(LIMA_):
        if n in kecuali:
            continue
        x, z = letak[i]
        y = yaw[i] if isinstance(yaw, (tuple, list)) else yaw
        orang(m, T, n, c + V(x, 0, z), y, klip, laju * T + .37 * i, dict(marah=.25, mata=1.0) | ((r(i) if callable(r) else r) or {}), sela=sela)


def _tegak_lin(q):
    """Tongkat Lin tegak di sampingnya, tidak menyapu teman."""
    q[15:18], q[18:21] = q[0:3] + V(.66, .30, .40), unit(V(.20, 1, .20))
    return q


def _pedang_turun(q):
    """Pedang di sisi badan, ujungnya ke bawah depan."""
    q[15:18], q[18:21] = q[0:3] + V(.62, -.14, .22), unit(V(.34, -.72, .55))
    return q


def malam8_(m, T, pusat, cahaya=.06, jenis=2, glint=0.0):
    suasana(m, T, pusat, cahaya, glint)
    kubah(m, jenis)


def debu_emas(m, T, c, r=9, n=46, h=7, benih=5, laju=.10, s=.045):
    q = np.random.default_rng(benih).random((4, n))
    z = (laju * T + q[0]) % 1
    p = np.asarray(c, float) + np.stack((2 * r * (q[1] - .5) + .6 * np.sin(1.1 * T + 9 * q[3]), h * z, 2 * r * (q[2] - .5) + .6 * np.cos(.9 * T + 7 * q[3])), 1)
    for a, w in zip(p, z):
        if np.linalg.norm(a - m.eye) > 1.6:
            m.ball(a, .003 + s * sin(pi * w), PIJAR, 3, n=6, m=4)


def bingkai(nama, orang, *kunci, lensa=58, longgar=.9, rmin=6.0, rmaks=30.0, langkah=.12, isi=.80, naik=0.0, dasar=None):
    """Kamera mengitari beberapa tokoh sekaligus; jaraknya dihitung supaya semuanya selalu utuh di layar.
    orang = [(fungsi T -> letak kaki dunia, tinggi tokoh atau fungsi T, (mulai, selesai) detik cerita atau None)]; kunci = (detik, sudut, tinggi kamera, miring)."""
    q = np.array(kunci, float)
    sd, tk, mr = (PchipInterpolator(q[:, 0], q[:, i]) for i in (1, 2, 3))
    ts = np.arange(q[0, 0], q[-1, 0] + langkah, langkah)
    C, R, H = [], [], []
    tv = np.tan(np.deg2rad(lensa) / 2) * isi
    th = np.tan(np.deg2rad(lensa) / 2) * 9 / 16 * isi
    for t in ts:
        T = waktu(nama, float(t))
        p = [(np.asarray(f(T), float), h(T) if callable(h) else h) for f, h, w in orang if w is None or w[0] <= T <= w[1]]
        A = np.array([x for x, _ in p])
        hh = np.array([h for _, h in p])
        lo, hi = A[:, 1].min(), (A[:, 1] + hh).max()
        c = np.r_[.5 * (A[:, 0].min() + A[:, 0].max()), .5 * (lo + hi), .5 * (A[:, 2].min() + A[:, 2].max())]
        a = np.deg2rad(sd(t))
        f, s = V(-sin(a), 0, -cos(a)), V(cos(a), 0, -sin(a))
        r = rmin
        while r < rmaks:
            ok = all(abs((x - c) @ s) + longgar * .30 * h <= th * ((x - c) @ f + r) and abs(x[1] - c[1]) <= tv * ((x - c) @ f + r) and abs(x[1] + h - c[1]) <= tv * ((x - c) @ f + r) for x, h in p)
            if ok:
                break
            r += .1
        C.append(c); R.append(r); H.append(hi - lo)
    from scipy.ndimage import maximum_filter1d
    g = max(1.0, .22 / langkah)
    C = gaussian_filter1d(np.array(C), 1.3 * g, axis=0, mode="nearest")
    R = gaussian_filter1d(maximum_filter1d(np.array(R), int(2 * g) + 1), g, mode="nearest")
    k = []
    for t, c, r in zip(ts, C, R):
        a = np.deg2rad(sd(t))
        y0 = 0.0 if dasar is None else dasar
        k.append((float(t), (c[0] + r * sin(a), y0 + float(tk(t)), c[2] + r * cos(a)), (c[0], c[1] + naik, c[2]), lensa, float(mr(t))))
    return k


def kaki_(r, dasar):
    return lambda T: dasar + r.letak(T)[:3]



def _ikut(f, *k):
    """Kamera yang ikut sesuatu yang berjalan: f(T) = titik acuannya."""
    return [(t, tuple(f(t) + V(*e)), tuple(f(t) + V(*q)), fv, b) for t, e, q, fv, b in di(V(0, 0, 0), *k)]


def batu_naik(m, T, c, u, n=34, r0=1.4, r1=6.5, h=4.2, benih=9):
    """Batu-batu terangkat dari lantai mengikuti kekuatan bumi."""
    q = np.random.default_rng(benih).random((5, n))
    for i in range(n):
        w = ease(.55 * q[4, i], .55 * q[4, i] + .45, u)
        if w < .02:
            continue
        a, R = 2 * pi * q[0, i] + .35 * T * w, r0 + (r1 - r0) * q[1, i]
        p = c + V(R * sin(a), (.3 + h * q[2, i]) * w + .10 * sin(2.4 * T + 6 * q[3, i]), R * cos(a))
        s = .12 + .34 * q[3, i] ** 2
        if np.linalg.norm(p - m.eye) > 4.4 + s:
            bola(m, p, s * V(1, .85, .9), CAT, rot(2 * T + i) @ tilt(T + 2 * i), .035, (ABU, KHEKI, BESI)[i % 3], 6, 5)


# ############################################################ alat dari Part 9 dan 10
import monster as M_  # noqa: E402
from langit import *  # noqa: E402,F403
from pejuang import _bilah as _bilah_  # noqa: E402
from monster import _bulu, _cetak_g, GERAK_G  # noqa: E402
from raja import jari as jari_raja  # noqa: E402
YE, TANAH10 = .02, 10.0


def atan2_(x, z):
    return float(np.arctan2(x, z))


def bidang_tanah(m, o, xs, zs, tinggi, v=TANAH10):
    X, Z = np.meshgrid(np.asarray(xs, float), np.asarray(zs, float))
    q = np.stack((X, tinggi(X, Z), Z), -1) + o
    n = K_.normals(q, False)
    if n[2, 2, 1] < 0:
        q = q[:, ::-1]
        n = K_.normals(q, False)
    m.add(q, 248, v, n, q, False)


def panji10(m, c, T, suku, h=5.6, s=1.0, benih=0):
    """Panji suku: kain bercap telapak."""
    w, w2 = (MERAH_BARA, EMAS) if suku == 0 else (NAVY, 28)
    m.rod(c - V(0, .3, 0), c + V(0, h, 0), .055 * s, CAT, 14, 6)
    d = 1 if suku == 0 else -1
    q = np.array([[c + V(d * 1.5 * s * u, h - .15 - 1.7 * s * z * (1 - .12 * u), .22 * s * u * sin(3.4 * T - 4 * u + benih) + .10 * u * z) for u in np.linspace(0, 1, 9)] for z in np.linspace(0, 1, 4)])
    lembar(m, q, CAT, w)
    k = lambda u, z: c + V(d * 1.5 * s * u, h - .15 - 1.7 * s * z, .22 * s * u * sin(3.4 * T - 4 * u + benih) + .10 * u * z)
    for z_ in (.05, -.05):
        bola(m, k(.50, .58) + V(0, 0, z_), s * V(.24, .20, .02), CAT, garis=0, v=w2, n=11, b=6)
        for i in range(4):
            bola(m, k(.26 + .16 * i, .30 - .07 * (i in (1, 2))) + V(0, 0, z_), s * V(.085, .11, .02), CAT, garis=0, v=w2, n=8, b=5)
    tanduk(m, c + V(0, h, 0), up, V(0, 0, 0), .5 * s, .09 * s, KREM, 4, 6, .01)


HEWAN = ("singa", "raja_singa", "pangeran", "serigala", "raiga", "induk", "beruang", "rusa", "kelinci")


def hewan(m, T, j, o, yaw, klip="Idle_Loop", t=None, r=None, senjata=0.0, v=None, s=1.0, sela=1.6, salto=0.0, guling=0.0, bungkuk=0.0):
    """Satu suku binatang dari rekaman gerak. Tangan bisa diubah lewat v(sikap)."""
    if dekat_(m, o, sela, 1.6 * M_.BESAR[j]):
        return None
    w, rig = pose(klip if isinstance(klip, dict) else cuplik(klip, T if t is None else t))
    w = w.copy()
    if bungkuk:
        rig = dict(rig, D=rig["D"] @ tilt(bungkuk))
    if v is not None:
        w = v(w)
    return sosok(m, T, j, o, yaw, w, s * M_.BESAR[j], salto, guling, senjata, dict(dict(_rig=rig), **(r or {})))


def hewan_v(m, T, j, o, yaw, v, r=None, senjata=0.0, s=1.0, salto=0.0, guling=0.0):
    """Satu suku binatang dari sikap yang ditulis sendiri."""
    v = SIKAP[v].copy() if isinstance(v, str) else np.asarray(v, float)
    return sosok(m, T, j, o, yaw, v, s * M_.BESAR[j], salto, guling, senjata, r or {})


def kabut_iri(m, T, c, t, s=1.0, benih=0, umur=.9):
    """Kepulan hijau saat Envy berganti wujud."""
    if 0 < t < umur:
        u = t / umur
        q = np.random.default_rng(500 + benih).random((3, 13))
        p = np.asarray(c, float) + np.stack((s * (.3 + 1.6 * u ** .6) * np.sin(6.28 * q[0]) * (.4 + .6 * q[1]), s * (.2 + 1.9 * q[2] * min(1, 3 * u) + .9 * u), s * (.4 + 1.5 * u ** .6) * np.cos(6.28 * q[0]) * (.4 + .6 * q[1])), 1)
        asap(m, p, s * (.24 + .30 * q[1]) * min(1, 6 * u) * (1 - .3 * u), np.clip(.04 + .94 * u ** 1.2, .02, .98) * np.ones(13), 5, benih)
        bara(m, p + V(0, .3 * s, 0), s * .11 * (1 - u) * (.4 + q[2]), 5)


@lru_cache(None)
def _batu_merah(j):
    q = np.random.default_rng(80 + j).random((5, 6))

    def g(m):
        for i in range(3 + j % 3):
            a = 2.2 * i + j
            R = .42 * (i > 0)
            r = (.62 - .11 * i) * (.8 + .4 * q[0, i])
            bola(m, V(R * sin(a), r * .55 + (.45 * i if j % 2 else .1 * i), R * cos(a)), V(r, r * (.62 + .25 * q[1, i]), r * .9), CAT, rot(6 * q[2, i]) @ roll(.3 * (q[3, i] - .5)), .035, (26, 9, 50)[(i + j) % 3], 9, 6)
    return Cetakan(g)


def sigrid(m, T, p, yaw, v, angguk=0.0, guling=0.0, senjata=1.0, r=None, rig=None, s=1.10):
    rr = dict(marah=.5, mata=1.0, senyum=-.15)
    rr.update(r or {})
    if rig is not None:
        rr["_rig"] = rig
    return sosok(m, T, "sigrid", p, yaw, v, s, angguk, guling, senjata, rr)


def bidik_bilah(w, o, yaw, ag, gl, s, sasar, k):
    """Arahkan senjata sikap w ke satu titik di dunia, sebanyak k."""
    if k <= 0:
        return w
    w = w.copy()
    Q = rot(yaw) @ roll(gl) @ tilt(ag)
    g = np.asarray(o, float) + s * (Q @ (w[15:18] - V(0, 1.35, 0)) + V(0, 1.35, 0))
    w[18:21] = unit(lerp(w[18:21], Q.T @ unit(np.asarray(sasar, float) - g), k))
    return w


def segel_(m, T, retak, bara_):
    m.uniforms["glint"], m.uniforms["flash"], m.uniforms["burst"], m.uniforms["tm"] = 0.0, .02 + .05 * bara_, tuple(BT5 + V(0, 3.5, 3)), T
    kubah(m, 2)
    awan_(m, T)
    batu5(m, T, BT5 + V(0, .90, 0), 1.0, retak, bara_, .5 * (1 - .8 * bara_), 2)


GU = BT5 + V(-1.5, .0, 4.95)


def _guru(m, T, mundur=0.0, takut=0.0, r=None):
    def v(w):
        w[12:15] = lerp(w[12:15], w[0:3] + V(-.44, .52 + .75 * mundur, .48 + .2 * mundur), takut)
        w[15:18] = lerp(w[15:18], w[0:3] + V(.44, .35 + .85 * mundur, .40 + .2 * mundur), mundur)
        return w
    o = GU + V(-.12 * takut - .10 * mundur, 0, .28 * takut + 1.3 * mundur)
    orang(m, T, "guru", o, pi - .28, "Idle_Loop", T, dict(dict(mata=lerp(.8, 1.3, takut), sedih=.5 * takut, senyum=-.35, buka=.25 * takut, tunduk=.02), **(r or {})), 0, None, v, sela=1.0)


C_MATA = BT5 + V(0, 4.0, 2.02)


def mata_raja(m, T, c, u, s=1.0, lirik=(0.0, 0.0), R=eye3, kelopak=1.0):
    """Mata raksasa yang terbuka di celah batu. u 0..1 lebar celah."""
    if u < .02:
        return
    a = np.linspace(-1, 1, 25)
    g = 1 + .16 * np.sin(17 * a) + .10 * np.sin(31 * a + 1)
    w, h = 1.62 * s * (.35 + .65 * u), .80 * s * u * kelopak
    atas = h * (1 - np.abs(a) ** 1.7) * g
    bawah = -.86 * h * (1 - np.abs(a) ** 1.7) * (2 - g)
    P = lambda x, y, z: c + R @ V(x, y, z)
    N = R @ V(0, 0, 1)

    def isi(k, z, bahan, v):
        q = np.array([[P(w * k * x, y1 * k, z) for x, y1 in zip(a, bawah)], [P(w * k * x, 0, z) for x in a], [P(w * k * x, y2 * k, z) for x, y2 in zip(a, atas)]])
        m.add(q, bahan, v, np.broadcast_to(N, q.shape), q, False)
    isi(1.10, 0.0, PIJAR, 2)
    isi(1.0, .03, HITAM, 0)
    # selaput mata, iris berlapis, pupil celah; semuanya dipotong kelopak
    for r_, z, bahan, v in ((.95, .06, PIJAR, 2), (.62, .09, PIJAR, 0), (.46, .11, PIJAR, 3)):
        r1 = r_ * s * .86
        x0, y0 = lirik[0] * s, lirik[1] * s
        t = np.linspace(-1, 1, 19)
        qa, qb = [], []
        for x in t:
            X = x0 + r1 * x
            y = r1 * np.sqrt(max(0, 1 - x * x))
            lim = lambda f: float(np.interp(X / w, a, f, left=0, right=0)) * .93
            qa.append(P(X, min(y0 + y, max(lim(atas), 0)), z)); qb.append(P(X, max(y0 - y, min(lim(bawah), 0)), z))
        q = np.array([qb, qa])
        m.add(q, bahan, v, np.broadcast_to(N, q.shape), q, False)
    y1, y2 = float(np.interp(lirik[0] * s / w, a, bawah)) * .90, float(np.interp(lirik[0] * s / w, a, atas)) * .90
    k = np.array([[P(lirik[0] * s + d * .10 * s * (1 - abs(z) ** 2), lerp(y1, y2, .5 + .5 * z), .14) for z in np.linspace(-1, 1, 11)] for d in (1, -1)])
    m.add(k, HITAM, 0, np.broadcast_to(N, k.shape), k, False)
    m.add(k[::-1], HITAM, 0, np.broadcast_to(N, k.shape), k, False)


def _retak_besar(m, T, c, u):
    """Retakan merah menjalar dari sudut mata ke seluruh batu."""
    q = np.random.default_rng(88).random((14, 6, 2))
    for i in range(14):
        a = 2 * pi * i / 14 + .3 * q[i, 0, 0]
        p = V(1.5 * cos(a), .55 * sin(a), 0)
        L = u * (1.3 + 1.3 * q[i, 1, 0])
        for j in range(5):
            b = a + 1.5 * (q[i, j, 1] - .5)
            e = p + L / 5 * V(cos(b), sin(b), 0)
            z0 = lambda k: .06 - .16 * (abs(k[0]) / 2.0) ** 3 - .05 * max(0, k[1])
            m.rod(c + V(p[0], p[1], z0(p)), c + V(e[0], e[1], z0(e)), .070 * (1 - .13 * j), HITAM, 0, 6)
            m.rod(c + V(p[0], p[1], z0(p) + .05), c + V(e[0], e[1], z0(e) + .05), .040 * (1 - .13 * j), PIJAR, 2, 5)
            p = e




GL10 = V(0, -400.0, 0)


def _kepala_envy(o, yaw, v, s, tunduk=0.0):
    """Pusat dan sumbu kepala Envy di dunia."""
    v = np.asarray(v, float)
    c0 = V(0, 1.35, 0)
    B = rot(v[5] * .45) @ roll(v[4]) @ tilt(v[3])
    H = rot(v[5] * .15) @ roll(v[4] * .4) @ tilt(np.clip(v[3], -.8, .8) * .45) @ tilt(tunduk)
    c = v[0:3] + B @ V(0, 1.16, .02) + H @ V(0, .36, .05)
    return o + s * (rot(yaw) @ (c - c0) + c0), rot(yaw) @ H


def pasukan(m, p, yaw, angguk, T, gerak="terbang", benih=0, s=1.1, dekat=12.0, guling=0.0, sela=2.6, laju=1.0):
    """Banyak Valkyrie di udara; tiap orang punya arah dan anggukan sendiri."""
    p = np.atleast_2d(np.asarray(p, float))
    N = len(p)
    if N == 0:
        return
    yaw, angguk, guling = (np.broadcast_to(np.asarray(x, float), N) for x in (yaw, angguk, guling))
    q = np.random.default_rng(benih + 31).random((3, N))
    d = np.linalg.norm(p + V(0, 1.5, 0) - m.eye, axis=1)
    f = (12 * (laju * 1.5 * T * (.92 + .16 * q[2]) + q[0])).astype(int) % 12
    w = (3 * q[1] * .999).astype(int)
    R = np.array([putaran(a, b, c) for a, b, c in zip(yaw, angguk, guling)])
    S = s * (.94 + .12 * q[1])
    for z in set(zip(f.tolist(), w.tolist(), (d < dekat).tolist())):
        i = (f == z[0]) & (w == z[1]) & ((d < dekat) == z[2]) & (d > sela)
        if i.any():
            taruh_R(m, _cetak_g("valkyrie", gerak, z[0], z[1], z[2]), p[i], R[i], S[i])


def arah_ke(a, b):
    """Hadap dan anggukan supaya badan yang terjun menuju b."""
    d = np.asarray(b, float) - np.asarray(a, float)
    return float(np.arctan2(d[0], d[2])), float(np.arctan2(np.hypot(d[0], d[2]), d[1]))


def bilah_emas(m, a, D, s=1.0, L=2.35):
    """Pedang Pride: tipis, putih emas."""
    D = unit(D)
    _bilah_(m, a, D, L * s, .050 * s, KERTAS, 3, .018)
    bola(m, a - .40 * s * D, V(.085, .085, .085) * s, CAT, eye3, .012, EMAS, 9, 7)


def pride(m, T, o, yaw, v, r=None, pedang=1.0, s=1.0, rig=None, angguk=0.0):
    rr = dict(mata=.62, senyum=.12, marah=.6)
    rr.update(r or {})
    if rig is not None:
        rr["_rig"] = rig
    x = sosok(m, T, "dosa0", o, yaw, v, TINGGI[0] * s, angguk, 0, 0, rr)
    if pedang > .5:
        bilah_emas(m, x[1], x[2], s)
    return x


# ############################################################ Part 11: medan perang di depan markas tujuh dosa
SUNS.update(fajar11=((0.46, 0.44, 0.77), 0.80, 0.0), fajar11_=((-0.46, 0.44, 0.77), 0.80, 0.0), lawan11=((-0.44, 0.52, 0.73), 0.70, 0.36), lawan11_=((0.44, 0.52, 0.73), 0.70, 0.36), balik11=((0.40, 0.50, -0.77), 0.60, 0.42), balik11_=((-0.40, 0.50, -0.77), 0.60, 0.42), gelap11=((-0.42, 0.55, 0.72), 0.30, 0.72), gelap11_=((0.42, 0.55, -0.72), 0.30, 0.72), segel10=((0.40, 0.55, 0.73), 0.25, 0.92))
MP = V(0, 0, 0)
Z_T, H_T = -62.0, 12.0                                                         # tembok markas
BLK = V(0, 15.4, -58.6)                                                        # balkon tempat Pride berdiri
W_DOSA = (7, 2, 3, 5, 1, 0, 4)


def tanah11(x, z):
    x, z = np.asarray(x, float), np.asarray(z, float)
    d = np.clip((np.hypot(x * .8, z + 10) - 46) / 60, 0, 1)
    gn = np.clip((-z - 74) / 60, 0, 1)                                         # kaki gunung di belakang markas
    return d * (2.6 * np.sin(.05 * x + .7) * np.cos(.043 * z)) + 14 * gn * gn + .0


@lru_cache(None)
def _garis_mata(nama):
    k = KUNCI[nama]
    t = np.linspace(k[0, 0], k[-1, 0], 24)
    return np.column_stack([np.interp(t, k[:, 0], k[:, j]) for j in range(1, 7)])


def lapang(nama, p, r=2.4, f=.8, tinggi=1e9):
    """True bagi letak yang tidak menghalangi kamera adegan ini (garis mata ke titik pandang tetap kosong)."""
    k = _garis_mata(nama)
    k = k[k[:, 1] < tinggi]
    p = np.atleast_2d(np.asarray(p, float))[:, [0, 2]]
    a, d = k[:, [0, 2]], f * (k[:, [3, 5]] - k[:, [0, 2]])
    u = np.clip(np.einsum("nkj,kj->nk", p[:, None] - a[None], d) / np.maximum((d * d).sum(1), 1e-6), 0, 1)
    return (np.linalg.norm(p[:, None] - a[None] - u[..., None] * d[None], axis=2) > r).all(1)


def di_medan(p):
    p = np.atleast_2d(np.asarray(p, float)).copy()
    p[:, 1] = tanah11(p[:, 0], p[:, 2])
    return p


@lru_cache(None)
def _monster_jauh(j):
    """Monster paling sederhana untuk lautan sejuta: badan, tanduk, dua mata."""
    def g(m):
        k = (22, 38, 14, 18)[j]
        w, h = ((.55, 2.0), (.80, 2.9), (.62, 2.3), (.45, 1.6))[j]
        putar(m, V(0, 0, 0), [w * .8, w * 1.1, w * .9, .02], [0, .45 * h, .72 * h, .80 * h], CAT, k, garis=0, n=6)
        m.ball(V(0, .88 * h, .1), .44 * w / .55, CAT, k, n=6, m=4)
        for d in (-1, 1):
            m.ball(V(.17 * d * w / .55, .90 * h, .48 * w / .55), .085 * w / .55, PIJAR, 2 if j % 2 else 0, n=4, m=3)
            if j != 3:
                tanduk(m, V(.24 * d * w / .55, 1.02 * h, 0), unit(V(.7 * d, 1, 0)), V(0, 0, 0), .5, .11, KREM, 2, 4, 0)
        m.rod(V(w * 1.2, .4 * h, .2), V(w * 1.4, 1.35 * h, .1), .05, CAT, 14, 4)
    return Cetakan(g)


def lautan_monster(m, p, yaw, benih=0, s=1.0):
    r = np.random.default_rng(benih).random((3, len(p)))
    for j in range(4):
        i = (r[0] * 4).astype(int) == j
        if i.any():
            _monster_jauh(j).taruh(m, p[i], np.broadcast_to(yaw, len(p))[i] + .5 * (r[1][i] - .5), s * (.85 + .4 * r[2][i]))


def _menara_dosa(m, c, h, w, warna, condong=0.0):
    """Menara runcing seperti gigi mahkota, dengan batu menyala di puncaknya."""
    x = V(condong, 1, 0)
    x = x / np.linalg.norm(x)
    q = c
    for i, (r0, r1) in enumerate(((1.0, .86), (.92, .70), (.76, .46), (.50, .20))):
        e = q + x * h * .24
        m.rod(q, e, w * .5 * (r0 + r1), CAT, (ARANG, PLUM)[i % 2], 9)
        m.rod(q, e, w * .5 * (r0 + r1) + .16, 3, 0, 9)
        m.rod(e - .5 * x, e + .3 * x, w * r0 * 1.08, CAT, BESI, 9)
        q = e
    tanduk(m, q, x, V(0, 0, 0), h * .20, w * .26, KREM, 5, 7, .06)
    bola(m, q + x * .4, V(w * .42, w * .55, w * .42), PIJAR, garis=.08, v=warna, n=11, b=8)
    for y in (.25, .42):
        kotak(m, c + x * h * y + V(0, 0, w * .82), (w * .34, h * .07, .3), HITAM, 0, garis=0)
        kotak(m, c + x * h * y + V(0, 0, w * .90), (w * .20, h * .05, .2), PIJAR, warna, garis=0)


def markas(m):
    """Markas tujuh dosa: tembok hitam, tujuh menara membentuk mahkota, gunung di belakangnya."""
    for i in range(25):
        x = -96 + 8 * i
        if abs(x) < 5:
            continue
        kotak(m, V(x, H_T / 2 - 1, Z_T - .10 * abs(x) + .3 * (i % 2)), (8.4, H_T + 2, 3.4), CAT, (ARANG, 29, PLUM)[i % 3], garis=.10)
        for k in (-1, 1):
            kotak(m, V(x + 2.1 * k, H_T + .9, Z_T - .10 * abs(x) + .9), (2.2, 2.0, 1.5), CAT, ARANG, garis=.08)
        for k in range(2):
            tanduk(m, V(x - 2 + 4 * k, H_T * (.45 + .2 * (i % 2)), Z_T - .10 * abs(x) + 1.8), unit(V(0, .5, 1)), V(0, .4, 0), 2.2, .30, KREM, 5, 6, .04)
    for d in (-1, 1):                                                          # gerbang
        kotak(m, V(5.4 * d, 8, Z_T + .6), (3.6, 18, 5.4), CAT, ARANG, garis=.12)
        tanduk(m, V(5.4 * d, 17, Z_T + .6), unit(V(.5 * d, 1, .1)), V(-.35 * d, .5, 0), 8.0, 1.2, KREM, 9, 9, .08)
    kotak(m, V(0, 13.6, Z_T + .8), (14.5, 3.0, 5.8), CAT, 29, garis=.12)
    kotak(m, V(0, 6, Z_T + .2), (7.4, 12.5, .6), HITAM, 0, garis=0)
    for i in range(4):
        m.rod(V(-2.7 + 1.8 * i, 0, Z_T + .8), V(-2.7 + 1.8 * i, 12, Z_T + .8), .22, CAT, BESI, 6)
    kotak(m, V(0, 15.2, -59.4), (11.0, .5, 5.6), CAT, ARANG, garis=.08)        # balkon
    for i in range(7):
        kotak(m, V(-4.8 + 1.6 * i, 16.0, -56.9), (.4, 1.2, .4), CAT, EMAS, garis=.04)
    m.rod(V(-5.2, 16.6, -56.9), V(5.2, 16.6, -56.9), .16, CAT, EMAS, 7)
    for i, (x, h, c) in enumerate(((0, 46, 0), (-13, 38, 1), (13, 38, 2), (-26, 32, 4), (26, 32, 5), (-39, 27, 6), (39, 27, 3))):
        _menara_dosa(m, V(x, -1, -74 - .10 * abs(x)), h, 4.4 - .03 * abs(x), W_DOSA[c], .0045 * x)
    for x, z, r, h, j in ((0, -190, 88, 78, 0), (-95, -170, 66, 52, 1), (100, -180, 74, 58, 2), (-190, -190, 90, 64, 3), (200, -200, 96, 70, 4)):
        n = 13
        a = np.linspace(0, 2 * pi, n)
        q = np.array([[V(x + r * u * (1 + .12 * sin(5 * b + j) + .07 * sin(9 * b)) * sin(b), -4 + h * (1 - u) ** 1.25, z + r * u * (1 + .1 * sin(4 * b + 2 * j)) * cos(b)) for b in a] for u in (1, .72, .48, .26, .10, .0)])
        N = K_.normals(q)
        if N[2, 3] @ (q[2, 3] - V(x, 0, z)) < 0:
            q = q[:, ::-1]
            N = K_.normals(q)
        m.add(q, CAT, 21, N, q)


def _letak_lautan():
    r = np.random.default_rng(404).random((3, 5200))
    x, z = 250 * (r[0] - .5), Z_T + 3.5 + 34 * r[1] ** 1.15
    ok = ~((np.abs(x) < 11) & (z > -46)) & ~((np.abs(x) < 26) & (z > -40)) & (z + .10 * np.abs(x) < 200) & (z > Z_T - .10 * np.abs(x) + 3)
    return di_medan(np.stack((x[ok], 0 * x[ok], z[ok]), 1))


LAUTAN = _letak_lautan()


def medan_dosa(m):
    xs = np.unique(np.concatenate((np.linspace(-260, -60, 21), np.linspace(-60, 60, 49), np.linspace(60, 260, 21))))
    zs = np.unique(np.concatenate((np.linspace(-240, -70, 18), np.linspace(-70, 50, 49), np.linspace(50, 240, 20))))
    bidang_tanah(m, MP, xs, zs, tanah11)
    markas(m)
    lautan_monster(m, LAUTAN, 0.0, 5)
    q = np.random.default_rng(77).random((4, 90))
    x, z = 210 * (q[0] - .5), 70 - 105 * q[1]
    ok = (np.abs(x) > 15) & ~((np.abs(x) < 24) & (z > 0))
    p = di_medan(np.stack((x, 0 * x, z), 1))
    for j in range(6):
        i = ok & (np.arange(90) % 6 == j)
        _batu_merah(j).taruh(m, p[i] - V(0, .2, 0), 6 * q[2][i], .7 + 2.2 * q[3][i] ** 2)
    for i in range(16):
        d = -1 if i % 2 else 1
        if d > 0 and 34 - 7.5 * i > 4:
            continue
        pohon_mati(m, di_medan([(d * (24 + 6 * (i // 2) + 3 * sin(i)), 0, 34 - 7.5 * i)])[0], 7 + 3 * ((i * 7) % 4) / 3, i, False)


def dunia(m):
    medan_dosa(m)
    kuil5(m)


def langit11(m, T, pusat=(0, 3, 0), cahaya=.03, jalan=0.0, badai=0.0):
    """jalan 0..60 = panjang jalan api dan es dari pusat ke arah -z; badai 0..1 menutup fajar."""
    m.uniforms["glint"], m.uniforms["flash"], m.uniforms["burst"], m.uniforms["tm"] = float(np.clip(jalan / 60, 0, 1)), cahaya, tuple(map(float, pusat)), T
    kubah(m, 11 + .89 * badai)


# ------------------------------------------------------------ biksu Shaolin untuk barisan
@lru_cache(None)
def _cetak_biksu(gerak, f, ragam, dekat):
    from monster import _sikap_g
    v, rig = _sikap_g(gerak, f / 12)
    v = v.copy()
    if gerak in ("siaga", "jalan", "kejar", "lari"):
        v[15:18], v[18:21] = v[0:3] + V(.62, .35, .40), unit(V(.22, 1, .18))
    B, D_, H = rig["B"], rig["D"], rig["H"]
    n, b = (15, 10) if dekat else (8, 6)

    def g(m):
        hip = v[0:3]
        kn = (JINGGA, KUNING, 39)[ragam]
        for d, q in ((-1, v[6:9]), (1, v[9:12])):
            a = hip + B @ V(.17 * d, 0, 0)
            q = q + V(0, .09, 0)
            e = q - a
            j = a + .5 * e + rig["lutut"][d] * np.sqrt(max(.55 - .25 * float(e @ e), 0))
            m.rod(a, j, .15, CAT, BATA, n // 2 + 1); m.rod(j, q, .14, CAT, KERTAS, n // 2 + 1)
            m.ball(q + V(0, 0, .06), .13, CAT, ARANG, n=7, m=5)
        putar(m, hip, [.46, .44, .40, .02], [-.62, -.10, .30, .34], CAT, kn, B, .9, .03, n)
        putar(m, hip, [.38, .43, .42, .26, .02], [.28, .52, .86, 1.10, 1.13], CAT, kn, D_, .84, .03, n)
        putar(m, hip, [.43, .46, .43], [.12, .20, .30], CAT, BATA, B, .92, 0, n)
        c = hip + D_ @ V(0, 1.13, .03) + H @ V(0, .34, .05)
        bola(m, c, V(.45, .48, .45), CAT, H, .032, (KREM, PASIR_, KULIT_SAWO)[ragam], n, b)
        for d in (-1, 1):
            m.ball(c + H @ V(.16 * d, .0, .43), .055, HITAM, 0, n=6, m=4)
            m.rod(c + H @ V(.08 * d, .12, .43), c + H @ V(.25 * d, .17, .39), .022, HITAM, 0, 4)
            for i in range(2 if dekat else 0):
                m.ball(c + H @ V(.07 * d, .40 - .07 * i, .24 + .07 * i), .025, CAT, BATA, n=5, m=4)
            q = v[12:15] if d < 0 else v[15:18]
            a = hip + D_ @ V(.38 * d, .92, 0)
            e = q - a
            q = a + e * min(1, 1.1 / max(float(np.linalg.norm(e)), 1e-6))
            e = q - a
            j = a + .5 * e + rig["siku"][d] * np.sqrt(max(.32 - .25 * float(e @ e), 0))
            m.rod(a, j, .13, CAT, kn, n // 2 + 1); m.rod(j, q, .11, CAT, KREM, n // 2 + 1)
            m.ball(q, .12, CAT, KREM, n=7, m=5)
            if d > 0:
                D = unit(v[18:21])
                m.rod(q - 1.35 * D, q + 1.75 * D, .055, CAT, COKELAT, 6)
                m.rod(q + 1.50 * D, q + 1.78 * D, .075, CAT, EMAS, 6)
    return Cetakan(g)


def biksu_bala(m, p, yaw, gerak, T, benih=0, s=1.05, dekat=13.0, sela=2.6, laju=1.0):
    p = np.atleast_2d(np.asarray(p, float))
    if not len(p):
        return
    yaw = np.broadcast_to(np.asarray(yaw, float), len(p))
    q = np.random.default_rng(benih + 9).random((2, len(p)))
    d = np.linalg.norm(p + V(0, 1.5, 0) - m.eye, axis=1)
    L = GERAK_G[gerak][2] - GERAK_G[gerak][1] if gerak != "sorak" else .62
    f = (12 * (laju * T / L + .35 * q[0])).astype(int) % 12
    w = (3 * q[1] * .999).astype(int)
    for z in set(zip(f.tolist(), w.tolist(), (d < dekat).tolist())):
        i = (f == z[0]) & (w == z[1]) & ((d < dekat) == z[2]) & (d > sela)
        if i.any():
            _cetak_biksu(gerak, *z).taruh(m, p[i], yaw[i], s)


SUKU7 = ("sam", "nin", "biksu", "elf", "dwarf", "valk", "binatang")
WARNA7 = (MERAH, NAVY, JINGGA, HIJAU, BATA, KERTAS, 31)


def bala7(m, suku, p, yaw, gerak, T, benih=0, dekat=11.0, sela=2.6, laju=1.0):
    """Satu dari tujuh pasukan. gerak: jalan, kejar, siaga, sorak, diam."""
    p = np.atleast_2d(np.asarray(p, float))
    if not len(p):
        return
    if suku in ("sam", "nin"):
        massa(m, suku, p, yaw, {"jalan": "baris", "kejar": "serbu", "siaga": "siaga", "sorak": "acung", "diam": "diam"}[gerak], T * laju, benih, 1.05, dekat, None, sela)
    elif suku == "biksu":
        biksu_bala(m, p, yaw, gerak, T, benih, 1.05, dekat, sela, laju)
    elif suku == "valk":
        pasukan(m, p + V(0, 3.6, 0) + .5 * np.sin(1.7 * T + p[:, :1]) * V(0, 1, 0), yaw, .55 if gerak in ("jalan", "kejar") else .05, T, "terbang", benih, 1.1, dekat, 0.0, sela)
    elif suku == "binatang":
        i = np.arange(len(p)) % 2 == 0
        y = np.broadcast_to(np.asarray(yaw, float), len(p))
        bala(m, "singa", p[i], y[i], gerak, T, benih, None, dekat, sela, laju)
        bala(m, "serigala", p[~i], y[~i], gerak, T, benih + 1, None, dekat, sela, laju)
    else:
        bala(m, suku, p, yaw, gerak if not (suku == "elf" and gerak == "sorak") else "siaga", T, benih, None, dekat, sela, laju, suku == "dwarf")


def blok(c, nx, nz, dx=1.9, dz=2.1, benih=0, acak=.35):
    """Barisan persegi; c = tengah baris terdepan (menghadap -z)."""
    r = np.random.default_rng(benih + 900).random((2, nz, nx)) - .5
    X, Z = np.meshgrid(np.arange(nx) - .5 * (nx - 1), np.arange(nz))
    p = np.stack((c[0] + dx * X + acak * r[0], 0 * X, c[2] + dz * Z + acak * r[1]), -1).reshape(-1, 3)
    return di_medan(p) if abs(c[0]) + abs(c[2]) > 40 else p + V(0, c[1], 0)


def panji7(m, c, T, j, h=6.6, s=1.3, benih=0):
    """Panji tujuh pasukan: kain warna pasukan dengan cakram terang."""
    w = WARNA7[j]
    m.rod(c - V(0, .3, 0), c + V(0, h, 0), .055 * s, CAT, 14, 6)
    k = lambda u, z: c + V(1.5 * s * u, h - .15 - 1.7 * s * z * (1 - .10 * u), .22 * s * u * sin(3.4 * T - 4 * u + benih))
    lembar(m, np.array([[k(u, z) for u in np.linspace(0, 1, 9)] for z in np.linspace(0, 1, 4)]), CAT, w)
    for z_ in (.05, -.05):
        bola(m, k(.5, .5) + V(0, 0, z_), s * V(.36, .36, .02), CAT, garis=0, v=EMAS if j not in (5,) else 1, n=13, b=6)
    tanduk(m, c + V(0, h, 0), up, V(0, 0, 0), .5 * s, .09 * s, EMAS, 4, 6, .01)


# ------------------------------------------------------------ gerombolan monster
JENIS_M = ("orc", "goblin", "troll", "ogre", "minotaur")


def gerombolan11(m, p, yaw, gerak, T, benih=0, dekat=11.0, sela=3.0, bobot=(5, 3, 1, 1, 2), laju=1.0):
    """Campuran monster rinci."""
    p = np.atleast_2d(np.asarray(p, float))
    r = np.random.default_rng(benih + 71).random(len(p))
    b = np.cumsum(np.array(bobot) / sum(bobot))
    j = np.searchsorted(b, r)
    y = np.broadcast_to(np.asarray(yaw, float), len(p))
    for k, n in enumerate(JENIS_M):
        i = j == k
        if i.any():
            bala(m, n, p[i], y[i], gerak, T, benih + k, None, dekat, sela, laju)


def lempar11(m, p0, yaw, th, v0, T, benih=0, bobot=(5, 3, 0, 0, 2), gerak="kejar", maju=0.0, dekat=12.0, ref=None, sela=2.6):
    """Monster yang terlempar pada detiknya masing-masing lalu tergeletak."""
    r = np.random.default_rng(benih + 71).random(len(p0))
    b = np.cumsum(np.array(bobot) / sum(bobot))
    j = np.searchsorted(b, r)
    y = np.broadcast_to(np.asarray(yaw, float), len(p0))
    for k, n in enumerate(JENIS_M):
        i = j == k
        if i.any():
            bala_lempar(m, n, p0[i], y[i], np.asarray(th)[i], np.asarray(v0)[i], T, gerak, maju, benih + k, None, dekat, 13.0, 6.0, ref, sela)


def lembut(kunci, pangkat=4):
    """Satu lengkung polinom untuk seluruh adegan: tidak ada sentakan di antara kunci."""
    k = np.array([np.r_[t, e, q, f, b] for t, e, q, f, b in kunci], float)
    c, d = k[:, 0].mean(), .5 * (k[-1, 0] - k[0, 0])
    p = np.polyfit((k[:, 0] - c) / d, k[:, 1:], pangkat)
    f = lambda s: np.array(np.polyval(p, (s - c) / d))
    h = _Lengkung((s, tuple(f(s)[:3]), tuple(f(s)[3:6]), f(s)[6], f(s)[7]) for s in np.linspace(k[0, 0], k[-1, 0], int(round((k[-1, 0] - k[0, 0]) / .1)) + 1))
    h.f = f
    return h


class _Lengkung(list):
    pass


# ############################################################ adegan 1: tujuh pasukan berbaris
def cuplikan11_(m, T):
    """Layar cuplikan; gambarnya diganti potongan video Part 10 saat render."""
    suasana(m, T, GL10, 0.0, 0.0)
    q = roundmesh(25, 13)
    m.add(m.eye + 30 * q, HITAM, 0, -q, q)


_X7 = np.array([-7.2, 7.2, -21.0, 21.0, -35.5, 35.5, 0.0])                      # letak tengah tiap pasukan


def tujuh(m, T, gerak="jalan", z0=9.0, laju=1.25, nz=10, nx=4, dekat=9.0, sela=2.4, luar=True):
    """Ketujuh pasukan berjajar menghadap markas (-z)."""
    z = z0 - laju * T
    for j, s in enumerate(SUKU7):
        if s == "valk":
            r = np.random.default_rng(60).random((3, 26))
            p = np.stack((60 * (r[0] - .5), 8.5 + 6 * r[1], z - 6 + 26 * r[2]), 1)
            pasukan(m, p + .5 * np.sin(1.7 * T + p[:, :1]) * V(0, 1, 0), pi, .55, T, "terbang", 6, 1.1, dekat, 0.0, sela)
            continue
        if j > 3 and not luar:
            continue
        x = {"sam": -4.3, "nin": 4.3, "biksu": -12.9, "elf": 12.9, "dwarf": -21.5, "binatang": 21.5}[s]
        p = di_medan(blok(V(x, 0, z), nx, nz, 1.95, 2.3, j))
        bala7(m, s, p, pi, gerak, T, j, dekat, sela)
        for i in (0, nx - 1):
            c = p[i] + V(.8, 0, .8)
            if np.linalg.norm(c + V(0, 4, 0) - m.eye) > 4:
                panji7(m, c, T, j, 6.2, 1.35, i)


def seru11_(m, T):
    """Tujuh pasukan berbaris menuju markas tujuh dosa."""
    langit11(m, T, (0, 0, 0))
    tujuh(m, T)


def _baris(m, T, suku, pemimpin, t0, nx=5, nz=7, laju=1.5, dx=1.9):
    """Satu pasukan berbaris ke arah kamera, pemimpinnya di depan."""
    z = 7.0 - laju * (T - t0)
    p = blok(V(0, 0, z), nx, nz, dx, 2.2, 3)
    bala7(m, suku, p, pi, "jalan", T, 7, 13)
    j = SUKU7.index(suku)
    for x in (-1, 1):
        panji7(m, V(x * (dx * nx / 2 + .8), 0, z + 1.0), T, j, 6.4, 1.5, x)
    pemimpin(V(0, 0, z - 2.6))
    r = np.random.default_rng(j).random((2, 40))                               # pasukan lain memenuhi latar
    q = np.stack((np.where(r[0] < .5, -1, 1) * (13 + 26 * np.abs(2 * r[0] - 1)), 0 * r[0], z + 4 + 34 * r[1]), 1)
    bala7(m, SUKU7[(j + 1) % 5 if (j + 1) % 5 != j else 0], q, pi, "jalan", T, 20 + j, 5)


_KW = dict(marah=.55, mata=1.0, senyum=-.15)


def sam11_(m, T):
    langit11(m, T)
    _baris(m, T, "sam", lambda o: orang(m, T, "ren", o, pi, "Walk_Loop", T, _KW, 1.0, None, _pedang_turun), 5.1)


def nin11_(m, T):
    langit11(m, T)
    _baris(m, T, "nin", lambda o: orang(m, T, "kaito", o, pi, "Walk_Loop", T, _KW, 1.0, None, _pedang_turun), 6.2)


def biksu11_(m, T):
    langit11(m, T)
    _baris(m, T, "biksu", lambda o: orang(m, T, "lin", o, pi, "Walk_Loop", T, _KW, 1.0, None, _tegak_lin), 7.2)


def elf11_(m, T):
    langit11(m, T)
    _baris(m, T, "elf", lambda o: orang(m, T, "sorrel", o, pi, "Walk_Loop", T, dict(_KW, panah=5), 1.0), 8.4)


def dwarf11_(m, T):
    langit11(m, T)
    _baris(m, T, "dwarf", lambda o: orang(m, T, "bruna", o, pi, "Walk_Loop", T, _KW, 1.0), 9.65, 6, 7, 1.4, 1.7)


def valk11_(m, T):
    """Para Valkyrie melintas rendah di atas kepala."""
    langit11(m, T)
    z = 5.5 - 6.0 * (T - 10.9)
    r = np.random.default_rng(61).random((3, 26))
    p = np.stack((22 * (r[0] - .5), 4.2 + 7.5 * r[1], z + 3 + 26 * r[2]), 1)
    ok = (np.abs(p[:, 0]) > 2.6) | (p[:, 2] > z + 9)
    pasukan(m, p[ok] + .4 * np.sin(1.9 * T + p[ok][:, :1]) * V(0, 1, 0), pi, .85, T, "serbu", 6, 1.1, 14, 0, 3.0)
    o = V(0, 4.6 + .25 * sin(2 * T), z)
    P, _ = kudasayap(m, T, o - V(0, 1.4, 0), pi, .05, .06 * sin(1.4 * T), 1.35, .15, .6, KERTAS)
    sigrid(m, T, dudukkan(P, pi, .05, 0, 1.10), pi, TUNGGANG, .05, 0, 1.0, dict(sayap=0, cahaya=1.0, angin=(0, .3, -1.4), perisai=1.0, buka=.3))
    q = np.random.default_rng(5).random((2, 60))
    bala7(m, "sam", np.stack((40 * (q[0] - .5), 0 * q[0], 2 + 46 * q[1] - 1.25 * (T - 10.9)), 1), pi, "jalan", T, 3, 9, 4.0)


def binatang11_(m, T):
    langit11(m, T)

    def kepala(o):
        hewan(m, T, "raiga", o + V(-1.25, 0, 0), pi, "Walk_Loop", T, dict(marah=.6, mata=1.05, buka=.25, listrik=.8))
        hewan(m, T, "raja_singa", o + V(1.45, 0, .3), pi, "Walk_Loop", T + .3, dict(marah=.6, mata=1.05, buka=.3))
    _baris(m, T, "binatang", kepala, 12.2, 4, 6, 1.5, 2.5)


# ############################################################ adegan 2: sejuta monster
def _barisan_monster(z=-13.0, nx=16, nz=7, dx=2.5, dz=2.7, benih=3):
    return blok(V(0, 0, z - dz * (nz - 1)), nx, nz, dx, dz, benih, .8)


BM = _barisan_monster()
_ENAM_POS = (("ren", -1.1, 0.0), ("kaito", 1.1, .1), ("lin", -3.2, .9), ("sorrel", 3.2, .9), ("bruna", 5.0, 1.6), ("nib", -4.9, 1.7))


def pahlawan11(m, T, c, yaw=pi, klip="Idle_Loop", r=None, kecuali=(), sela=1.8, senjata=True, k=1.0):
    for i, (n, x, z) in enumerate(_ENAM_POS):
        if n in kecuali:
            continue
        x, z = k * x, k * z
        q = rot(yaw - pi) @ V(x, 0, z)
        orang(m, T, n, c + q, yaw, klip, T + .37 * i, dict(dict(marah=.6, mata=1.0), **(r or {})), {"bruna": 1.0, "ren": 1.0, "kaito": 1.0}.get(n) if senjata else (None if n in ("lin", "sorrel") else 0), None,
              {"lin": _tegak_lin, "ren": _pedang_turun, "kaito": _pedang_turun}.get(n) if klip in ("Idle_Loop", "Walk_Loop") else None, sela)


def tunggu11_(m, T):
    """Yang menunggu mereka."""
    langit11(m, T, (0, 0, -10), .03, 0, .10)
    pahlawan11(m, T, V(0, 0, 3.0))
    gerombolan11(m, BM, 0, "siaga", T, 4, 9, 3)
    hewan(m, T, "raiga", V(-7.0, 0, 3.4), pi, "Sword_Idle", T, dict(listrik=.4))


def sejuta11_(m, T):
    """Satu juta monster."""
    langit11(m, T, (0, 0, -10), .05, 0, .25)
    gerombolan11(m, BM, 0, "sorak", T, 4, 12, 2.6)
    q = np.random.default_rng(8).random((3, 70))                              # raksasa di belakang
    p = np.stack((150 * (q[0] - .5), 0 * q[0], -33 - 18 * q[1]), 1)
    bala(m, "ogre", di_medan(p), 0, "sorak", T, 9, None, 9, 3)
    for i in range(9):
        c = V(-28 + 7 * i, 0, -30 - 2 * (i % 3))
        m.rod(c, c + V(0, 9, 0), .10, CAT, COKELAT, 6)
        k = lambda u, z: c + V(2.4 * u, 8.8 - 3.0 * z * (1 - .15 * u), .3 * u * sin(3.2 * T - 4 * u + i))
        lembar(m, np.array([[k(u, z) for u in np.linspace(0, 1, 8)] for z in np.linspace(0, 1, 4)]), CAT, (ARANG, BATA, PLUM)[i % 3])


# ############################################################ adegan 3: "Charge!"
RN11 = V(0, 0, 1.5)
TCH = 22.0


def _ren_angkat(T, a, b):
    k = ease(a, b, T)

    def v(w):
        w[15:18] = lerp(w[0:3] + V(.62, -.14, .22), w[0:3] + V(.46, 1.62, .30), k)
        w[18:21] = unit(lerp(V(.34, -.72, .55), V(.10, 1, .16), k))
        return w
    return v


def ren11_(m, T):
    """Demi semua yang sudah pergi. Serbu!"""
    langit11(m, T, tuple(RN11), .03 + .10 * denyut(TCH - .15, TCH + .4, T))
    b = bicara(T)
    k = ease(TCH - .55, TCH - .02, T)
    orang(m, T, "ren", RN11, pi, "Idle_Loop", T, dict(marah=.35 + .6 * k, sedih=.35 * (1 - k), mata=lerp(.15, 1.05, ease(18.85, 19.6, T)), senyum=-.25, buka=max(.85 * b, k * .9 * (T < 22.4)), tunduk=.16 * (1 - ease(19.0, 20.0, T)), sinar=k), 1.0, None, _ren_angkat(T, TCH - .55, TCH - .02))
    if k > .1:
        aura(m, T, RN11, 0, k)
    for i, (n, x, z) in enumerate((("kaito", 2.3, 1.7), ("lin", -2.3, 1.8), ("sorrel", 4.1, 3.0), ("bruna", -4.0, 2.9))):
        orang(m, T, n, RN11 + V(x, 0, z), pi, "Idle_Loop", T + i, dict(marah=.5 + .3 * k, buka=.7 * k), {"bruna": 1.0, "kaito": 1.0}.get(n), None, {"lin": _tegak_lin, "kaito": _pedang_turun}.get(n))
    for j, (s, x) in enumerate((("sam", -4.6), ("nin", 4.6), ("biksu", -12.6), ("elf", 12.6))):
        p = blok(V(x, 0, 6.6), 4, 6, 1.9, 2.2, j)
        bala7(m, s, p, pi, "sorak" if T > TCH and s != "elf" else "siaga", T, j, 8)
        panji7(m, p[1] + V(.8, 0, .8), T, j, 6.2, 1.4, j)


def serbu11_(m, T):
    """Semua pasukan berlari ke arah kita."""
    langit11(m, T, (0, 0, 0), .05)
    z = 3.0 - 7.2 * (T - 22.45)
    pahlawan11(m, T, V(0, 0, z), pi, "Sprint_Loop", dict(marah=.95, buka=.8), (), 1.6, True, 1.05)
    for j, (s, x) in enumerate((("sam", -5.0), ("nin", 5.0), ("biksu", -13.6), ("dwarf", 13.6))):
        p = blok(V(x, 0, z + 4.0), 5, 7, 1.95, 2.3, j)
        bala7(m, s, p, pi, "kejar", T, j, 12)
        panji7(m, p[1] + V(.9, 0, .8), T, j, 6.2, 1.4, j)
    hewan(m, T, "raiga", V(-7.4, 0, z + .8), pi, "Sprint_Loop", T, dict(marah=.9, buka=.8, listrik=1.2))
    r = np.random.default_rng(61).random((3, 18))
    p = np.stack((34 * (r[0] - .5), 6.5 + 6 * r[1], z + 4 + 22 * r[2]), 1)
    pasukan(m, p, pi, .95, T, "serbu", 6, 1.1, 10, 0, 3.0)


TBT = 23.86                                                                    # dua gelombang bertemu
_MB = blok(V(0, 0, -20.0), 13, 6, 2.1, 2.4, 11, .7)


def bentrok11_(m, T):
    """Dua gelombang bertabrakan."""
    k = denyut(TBT - .06, TBT + .30, T)
    langit11(m, T, (0, 0, -1), .04 + .10 * k)
    v0 = 8.0
    zk = -1.0 + v0 * max(0, TBT - T) - 1.6 * max(0, T - TBT)                   # garis depan kita
    for j, (s, x) in enumerate((("dwarf", -8.5), ("nin", 0.0), ("sam", 8.5))):
        p = blok(V(x, 0, zk + 1.2), 4, 5, 2.0, 2.4, j)
        bala7(m, s, p, pi, "kejar", T, j, 12)
        panji7(m, p[9] + V(.9, 0, .8), T, j if s != "dwarf" else 4, 6.2, 1.4, j)
    p = _MB.copy()
    b = np.arange(len(p)) // 13                                                # blok(): baris 0 paling jauh
    p[:, 2] = -1.6 - 2.3 * (5 - b) + .5 * np.sin(5 * p[:, 0]) - v0 * max(0, TBT - T)
    d = b >= 4
    r = np.random.default_rng(3).random((3, d.sum()))
    v = np.stack((5 * (r[0] - .5), 5.0 + 4.5 * r[1], -4.5 - 4 * r[2]), 1)
    q = p[d].copy()
    q[:, 2] = -1.6 - 2.3 * (5 - b[d]) + .5 * np.sin(5 * q[:, 0]) - v0 * max(0, TBT - T)
    if T < TBT:
        gerombolan11(m, p, 0, "kejar", T, 6, 12)
    else:
        lempar11(m, q, 0, TBT + .03 + .10 * (5 - b[d]) + .10 * r[0], v, T, 6, (5, 3, 0, 0, 2), "kejar", 0.0, 12)
        gerombolan11(m, p[~d] + V(0, 0, .8 * min(1, T - TBT)), 0, "hantam", T, 7, 12)


@di_efek
def e_bentrok11_(T, eye):
    d = []
    for i, (x, w) in enumerate(((-7.5, X.API_), (-2.5, X.ES_), (3.0, X.EMAS_), (8.0, X.API_))):
        d += X.pukulan(V(x, 1.7, -1.6), T - TBT - .03 * i, 2.0, w, 0, 60, benih=i, kilat=.22, laju=1.6)
    return d + X.dinding_kejut(V(0, .06, -1.4), T - TBT, X.EMAS_, 11, 1.8, .7) + X.debu_(V(-4, .1, -2), T - TBT, 3.2, T, 1) + X.debu_(V(5, .1, -2), T - TBT - .05, 3.2, T, 2)


# ############################################################ adegan 4: Sigrid, Bruna, Raiga
def cincin_musuh(c, r0, r1, n, benih):
    r = np.random.default_rng(benih).random((3, n))
    a, R = 2 * pi * (np.arange(n) + .6 * r[0]) / n, r0 + (r1 - r0) * r[1]
    d = np.stack((np.sin(a), 0 * a, np.cos(a)), 1)
    return c + R[:, None] * d, a + pi, d, r


TSG = 25.62                                                                    # Sigrid menghantam tanah
SGP = V(0, 0, -5.6)
LAMBAT.update(sigrid11_=((24.3, 1), (25.55, 1), (25.68, .35), (26.10, .45), (26.35, 1), (27.1, 1)))


_SH = _ubah("t_hantam", kanan=(.84, .85, .62), arah=(.70, -.15, .80))


def sigrid11_(m, T):
    """Sigrid menukik dari matahari."""
    k = denyut(TSG - .05, TSG + .35, T)
    langit11(m, T, tuple(SGP), .05 + .16 * k)
    A = V(2.2, 21, 27)
    u = np.clip((T - 24.2) / (TSG - 24.2), 0, 1)
    p, yaw, ag, r, d = SGP + V(0, 0, 0), pi, 0.0, {}, None
    if T < TSG:
        p = lerp(A, SGP + V(0, .6, 0), u ** 1.15)
        yaw, ag = arah_ke(A, SGP)
        a = 1 - ease(TSG - .16, TSG, T)
        v = lerp(_SH, _ubah("udara", pinggul=(0, 1.35, 0), kiri=(-.42, 2.1, .30), kanan=(.40, 2.55, .25), arah=(0, 1, .05)), a)
        sigrid(m, T, p, yaw, v, ag * a * .92, 0, 1.0, dict(sayap=.9, kepak=-.75, marah=.95, buka=.8, cahaya=1.6, angin=(0, .8, -1.2), perisai=1.0))
        for i in range(8):                                                     # ekor cahaya matahari
            w = 2 * pi * i / 8 + 3 * T
            q = p + V(.7 * cos(w), 1.6, .7 * sin(w))
            e = lerp(p, A, .10 + .10 * u) + V(.2 * cos(w), 1.6, .2 * sin(w))
            if min(np.linalg.norm(q - m.eye), np.linalg.norm(e - m.eye)) > 2.5:
                m.rod(q, e, .045, PIJAR, 3 if i % 2 else 7, 5)
    else:
        b = ease(TSG + .30, TSG + .75, T)
        v = lerp(_SH, _ubah("tegak", kiri=(-.60, 1.35, .45), kanan=(.62, 2.35, .20), arah=(.20, 1, .05)), b)
        v = v.copy()
        v[15:18] += 4 * b * (1 - b) * V(.30, .10, .25)
        sigrid(m, T, SGP, pi, v, 0, 0, 1.0, dict(sayap=1.0, kepak=.55 * b - .3, marah=.9, buka=.7 * (1 - .5 * b), cahaya=1.6 - .5 * b, perisai=1.0))
        retak(m, SGP + V(0, .04, 0), 5.0 * ease(TSG, TSG + .14, T), 1.4, 3)
        serpih(m, SGP, T - TSG, 34, 9.5, 3, .22, 26, 0.0)
    q, a, dr, z = cincin_musuh(SGP, 2.6, 7.4, 34, 12)
    ok = lapang("sigrid11_", q, 1.9, 1.0)
    q, a, dr, z = q[ok], a[ok], dr[ok], z[:, ok]
    v = dr * (6.0 + 3 * z[0])[:, None] + V(0, 1, 0) * (5.5 + 4 * z[2])[:, None]
    lempar11(m, q, a, TSG + .02 + .035 * np.linalg.norm(q - SGP, axis=1), v, T, 8, (5, 3, 0, 0, 2), "siaga", 0, 11, None, 1.9)
    gerombolan11(m, SGP + V(0, 0, 0) + np.stack((np.linspace(-14, 14, 12), np.zeros(12), 11 + 2 * np.sin(np.arange(12))), 1), pi, "siaga", T, 9, 6)


@di_efek
def e_sigrid11_(T, eye):
    t = T - TSG
    c = SGP + V(0, .8, 0)
    if t < 0:
        u = np.clip((T - 24.2) / (TSG - 24.2), 0, 1)
        return X.suar_diam(lerp(V(2.2, 21, 27), SGP + V(0, 2, 0), u ** 1.15), 9 - 6 * u, X.EMAS_, .55)
    return X.pukulan(c, t, 3.6, X.EMAS_, 0, 110, benih=3, kilat=.32, laju=1.5) + X.dinding_kejut(SGP + V(0, .06, 0), t, X.EMAS_, 11, 3.0, .8) + X.cincin_suar(c + V(0, .4, 0), t - .03, 7, X.EMAS_, .7, .05, V(0, 1, 0)) + X.tanah_retak(SGP + V(0, .05, 0), t, X.EMAS_, 4.6, 4, 3) + X.debu_(SGP, t, 3.0, T, 1)


TBR = 27.62                                                                    # kapak Bruna menghantam
BRP = V(-.2, 0, -5.0)
LAMBAT.update(bruna11_=((26.8, 1), (27.55, 1), (27.66, .35), (27.92, .5), (28.15, 1), (29.5, 1)))


def _celah(T):
    """Panjang celah tanah yang sudah terbuka, ke arah -z."""
    return 26.0 * ease(TBR + .02, TBR + 1.15, T) ** .8 if T > TBR + .02 else 0.0


def bruna11_(m, T):
    """Bruna membelah tanah."""
    k = denyut(TBR - .05, TBR + .35, T)
    langit11(m, T, tuple(BRP), .04 + .12 * k)
    u = np.clip((T - 26.85) / (TBR - 26.85), 0, 1)
    p = BRP + V(0, 3.0 * 4 * u * (1 - u) * .8 + 1.2 * (1 - u) ** 2, 3.0 * (1 - u))
    a, b = ease(26.9, 27.2, T), ease(TBR - .17, TBR, T)
    v = lerp(lerp(SIKAP["udara"], SIKAP["a_hantam"], a), SIKAP["t_hantam"], b)
    D = unit(lerp(V(.25, .9, -.2), V(.25, -.35, 1), b))
    v = v.copy()
    v[18:21] = D
    c = ease(28.4, 28.9, T)
    v = lerp(v, _ubah("siaga", arah=(.35, .9, .2)), c)
    D = unit(lerp(D, V(.35, .9, .2), c))
    v[18:21] = D
    sosok(m, T, "bruna", p, pi, v, .98, 0, 0, 1.0, dict(marah=.95, buka=.85 * (T < 28.3), mata=1.0, bumi=1.0, arah2=D * V(-1, 1, 1)))
    L = _celah(T)
    q = np.random.default_rng(21).random((5, 40))
    if L > .5:                                                                 # mulut celah yang menyala dan lempeng batu di tepinya
        n = 24
        z = np.linspace(0, L, n)
        x = .9 * np.sin(.55 * z) + .35 * np.sin(1.9 * z)
        w = (.30 + 1.15 * np.minimum(1, z / 5)) * np.clip((L - z) / 4, 0, 1)
        for f, y, bh, wr in ((1.25, .05, HITAM, 0), (1.0, .07, PIJAR, 0), (.62, .09, PIJAR, 3)):
            kiri = np.stack((BRP[0] + x - f * w, 0 * z + y, BRP[2] - 1.3 - z), 1)
            kanan = np.stack((BRP[0] + x + f * w, 0 * z + y, BRP[2] - 1.3 - z), 1)
            g = np.array([kiri, kanan])
            m.add(g, bh, wr, np.broadcast_to(V(0, 1, 0), g.shape), g, False)
        for i in range(40):
            zi = 24.5 * (i + .5) / 40
            e = ease(zi, zi + 3.0, L)
            if e < .03:
                continue
            d = -1 if i % 2 else 1
            xi = .9 * sin(.55 * zi) + .35 * sin(1.9 * zi) + d * (1.5 + .5 * q[0, i])
            h = (1.1 + 1.6 * q[1, i]) * e
            c_ = V(BRP[0] + xi, .35 * h - .25, BRP[2] - 1.3 - zi)
            if np.linalg.norm(c_ - m.eye) > 2.4:
                kotak(m, c_, (.9 + .5 * q[2, i], h, 1.0), CAT, (12, 50, 26)[i % 3], rot(.8 * (q[3, i] - .5)) @ roll(-d * (.30 + .35 * q[4, i])), .05)
    r = np.random.default_rng(31).random((4, 46))                              # monster di atas garis celah terlempar
    x0, z0 = 4.6 * (r[0] - .5) * 2, BRP[2] - 4.0 - 20 * r[1]
    pz = np.stack((x0, 0 * x0, z0), 1)
    zi = BRP[2] - 1.3 - z0
    th = TBR + .02 + 1.13 * np.clip(zi / 26, 0, 1) ** 1.25 + .04
    vv = np.stack((np.sign(x0) * (2.5 + 3 * r[2]), 6.0 + 4.5 * r[3], 1.5 * (r[2] - .5)), 1)
    lempar11(m, pz, 0, th, vv, T, 13, (5, 3, 0, 0, 2), "kejar", 0.0, 12)
    w = np.random.default_rng(32).random((3, 54))
    sx = np.where(w[0] < .5, -1, 1) * (6.8 + 12 * w[2])
    gerombolan11(m, np.stack((sx, 0 * sx, -9 - 22 * w[1]), 1), 0, "siaga" if T > TBR else "sorak", T, 14, 9)


@di_efek
def e_bruna11_(T, eye):
    t = T - TBR
    c = BRP + V(0, .1, -1.3)
    d = X.pukulan(c, t, 2.6, X.EMAS_, 0, 80, benih=4, kilat=.24) + X.tanah_retak(c, t, X.EMAS_, 3.6, 5, 7) + X.dinding_kejut(c, t, X.EMAS_, 8, 2.0, .7)
    for i in range(5):
        d += X.debu_(c + V(0, 0, -4.5 * i - 2), t - .15 - .19 * i, 2.4, T, i)
    return d


TRG = (30.02, 30.80, 31.42)                                                    # tiga sambaran cakar


def _zr(T):
    return float(PchipInterpolator([29.2, TRG[0], TRG[1], TRG[2], 32.8], [-.2, -4.6, -8.6, -11.8, -16.5])(T))


def raiga11_(m, T):
    """Kilat Raiga melompat dari cakar ke cakar."""
    f = [denyut(q - .24, q + .28, T) for q in TRG]
    langit11(m, T, (0, 0, _zr(T)), .04 + .14 * max(f))
    kj = "Sprint_Loop"

    def v(w):
        w[15:18] = lerp(w[15:18], w[0:3] + V(.10, 1.05, 1.02), min(1, 1.6 * max(f[0], f[2])))
        w[12:15] = lerp(w[12:15], w[0:3] + V(-.10, 1.05, 1.02), min(1, 1.6 * f[1]))
        return w
    o = V(.7 * sin(1.7 * (T - 29.4)), .9 * (denyut(TRG[1] - .35, TRG[1] + .25, T)), _zr(T))
    a = hewan(m, T, "raiga", o, pi, kj, 1.15 * T, dict(marah=.95, buka=.85, mata=1.15, listrik=1.6), v=v, bungkuk=.22)
    kawan = [(-3.3, 1.6, "singa"), (3.3, 2.2, "serigala"), (-5.8, -.6, "serigala"), (5.6, -.2, "singa"), (-2.2, 4.6, "serigala"), (2.4, 5.2, "singa")]
    tg = [o + V(0, 2.4, -1.2)]
    for i, (x, z, n) in enumerate(kawan):
        q = o * V(0, 0, 1) + V(x, 0, z)
        h = denyut(TRG[0] + .18 * i, TRG[0] + .18 * i + .7, T) if i < 6 else 0

        def w_(w, h=h):
            w[15:18] = lerp(w[15:18], w[0:3] + V(.20, 1.0, .98), min(1, 1.5 * h))
            return w
        hewan(m, T + .13 * i, n, q, pi, kj, 1.1 * T + .2 * i, dict(marah=.9, buka=.8, mata=1.05), v=w_, bungkuk=.2)
        tg.append(q + V(.2, 2.35, -1.1))
    s_ = int(T * 16)
    urut = [0, 1, 3, 2, 4, 6, 5]                                               # kilat berpindah dari cakar ke cakar
    maju = np.clip((T - TRG[0] + .10) / .17, 0, 40)
    for i in range(6):
        if i < maju < i + 7:
            p, q = tg[urut[i]], tg[urut[i + 1]]
            if min(np.linalg.norm(p - m.eye), np.linalg.norm(q - m.eye)) > 2.0:
                petir(m, p, q, .055, s_ * 7 + i, 1)
                m.ball(q, .16 + .06 * sin(40 * T + i), PIJAR, 4, n=8, m=6)
    r = np.random.default_rng(41).random((4, 44))
    x0, z0 = 15 * (r[0] - .5), -3.5 - 19 * r[1]
    pz = np.stack((x0, 0 * x0, z0), 1)
    th = np.interp(z0 + 2.4, [_zr(t) for t in np.linspace(32.7, 29.3, 40)], np.linspace(32.7, 29.3, 40)) + .10 * r[2]
    vv = np.stack((1.0 * x0 + 4 * (r[2] - .5), 5.0 + 4 * r[3], -5.0 - 4 * r[2]), 1)
    ok = lapang("raiga11_", pz, 1.35, .3)
    pz, th, vv = pz[ok], th[ok], vv[ok]
    lempar11(m, pz, 0, np.maximum(th, 29.0), vv, T, 15, (5, 3, 0, 0, 1), "kejar", 0.0, 12)
    for i in range(0, len(pz), 2):                                               # kilat menyambar monster yang terlempar
        t = T - th[i]
        if 0 < t < .30:
            q = pz[i] + vv[i] * t + V(0, 1.4 - 6.5 * t * t, 0)
            if np.linalg.norm(q - m.eye) > 2.4:
                petir(m, tg[1 + i % 6] if i % 4 else tg[0], q, .05, s_ * 3 + i, 1)


@di_efek
def e_raiga11_(T, eye):
    d = []
    for i, q in enumerate(TRG):
        c = V(.7 * sin(1.7 * (q - 29.4)), 2.0 + .4 * (i == 1), _zr(q) - 1.6)
        d += X.pukulan(c, T - q, 2.4, X.KILAT_, None, 80, benih=i, kilat=.24, laju=1.6) + X.cincin_suar(c, T - q - .02, 4.4, X.KILAT_, .5, .05)
    return d


# ---- api dan es membuka jalan
OW = V(0, 0, -35.0)                                                            # tempat Wrath berdiri


def _zj(T):
    """Jarak lari Ren dan Kaito."""
    return float(PchipInterpolator([32.4, 34.8, 36.6, 38.2], [6.0, -5.2, -13.0, -16.8])(T))


def jalan11_(m, T):
    """Api dan es membelah lautan monster menjadi sebuah jalan."""
    z = _zj(T)
    L = 7.0 - z + 4.5 + 15 * ease(35.7, 37.2, T)
    langit11(m, T, (0, 0, 7.0), .05, L)
    lr = 1 - ease(37.2, 37.6, T)
    kj = campur(cuplik("Sword_Idle", T), cuplik("Sprint_Loop", 1.05 * T), lr)
    g = dict(marah=.95, buka=.7, mata=1.05, sinar=1.0)

    def v(d):
        def f(w):                                                              # senjata menyapu ke depan bawah, menuang api dan es
            w[15:18] = w[0:3] + V(.55 + .15 * sin(7 * T), .30 + .12 * sin(5 * T + d), .75)
            w[18:21] = unit(V(.35, -.38, 1))
            return w
        return f
    orang(m, T, "ren", V(-1.55, 0, z), pi, kj, None, g, 1.0, None, v(0), 1.6)
    orang(m, T, "kaito", V(1.55, 0, z + .3), pi, kj, None, g, 1.0, None, v(2), 1.6)
    n = 26
    q = np.random.default_rng(51).random((3, 2 * n))
    for i in range(2 * n):                                                     # tepi jalan: kobaran di kiri, kristal di kanan
        d = -1 if i < n else 1
        zi = 6.4 - 41 * ((i % n) + .4 * q[0, i]) / n
        u = ease(7.0 - L + 3.0, 7.0 - L, zi) if False else ease(0, 3.0, zi - (7.0 - L))
        if u < .04:
            continue
        p = V(d * (5.0 + .5 * q[1, i]), 0, zi)
        if np.linalg.norm(p + V(0, 1, 0) - m.eye) < 3.2:
            continue
        if d < 0:
            nyala(m, p, (1.3 + .9 * q[2, i]) * u, T, i, warna=0)
        else:
            for k in range(3):
                kristal(m, p + V(.35 * (k - 1), 0, .3 * sin(k + i)), unit(V(.35 + .3 * (k - 1), 1, .25 * sin(3 * i + k))), (1.5 + 1.1 * q[2, i]) * u * (1 - .2 * k), .22 * u, 0, .03)
    r = np.random.default_rng(52).random((4, 64))                              # monster di jalur itu tersapu ke samping
    x0, z0 = 9.4 * (r[0] - .5), 1.0 - 27 * r[1]
    pz = np.stack((x0, 0 * x0, z0), 1)
    tt = np.linspace(38.2, 32.4, 60)
    th = np.interp(z0 + 3.6, [_zj(t) - 15 * ease(35.7, 37.2, t) for t in tt], tt) + .06 * r[2]
    s = np.where(x0 < 0, -1, 1)
    vv = np.stack((s * (6.0 + 3 * r[2]), 5.0 + 4 * r[3], -1.0 - 3 * r[2]), 1)
    ok = lapang("jalan11_", pz, 1.7, .0)
    pz, th, vv = pz[ok], th[ok], vv[ok]
    lempar11(m, pz, 0, th, vv, T, 16, (5, 3, 0, 0, 1), "kejar", 0.0, 12, None, 3.0)
    w = np.random.default_rng(53).random((3, 150))
    sx = np.where(w[0] < .5, -1, 1) * (7.0 + 17 * w[2])
    p = np.stack((sx, 0 * sx, 3 - 34 * w[1]), 1)
    ok = lapang("jalan11_", p, 2.2, .3)
    gerombolan11(m, p[ok], -np.sign(sx[ok]) * pi / 2 * .6, "siaga", T, 17, 8, 2.0)
    if T > 34.0:
        wrath_(m, T, OW, 0, W_KUMPUL, 4.6, dict(buka=.2, tunduk=.3), .6)


@di_efek
def e_jalan11_(T, eye):
    d = []
    for i, q in enumerate((33.1, 33.8, 34.5, 35.2, 35.9)):
        x = (-3.2, 3.2)[i % 2]
        d += X.pukulan(V(x, 1.2, _zj(q) - 3.6), T - q, 2.2, (X.API_, X.ES_)[i % 2], 0, 60, benih=i, kilat=.18, laju=1.5)
    return d


def _tepi_jalan(m, T, z0=-14.0, z1=-31.0, nama=None):
    """Jalan yang sudah terbuka: kobaran di kiri, kristal di kanan, monster menonton di belakangnya."""
    q = np.random.default_rng(54).random((3, 24))
    for i in range(24):
        d = -1 if i % 2 else 1
        p = V(d * (5.2 + .5 * q[1, i]), 0, lerp(z0, z1, (i // 2 + .4 * q[0, i]) / 12))
        if np.linalg.norm(p + V(0, 1, 0) - m.eye) < 3.4 or (nama and not lapang(nama, p, 1.6)[0]):
            continue
        if d < 0:
            nyala(m, p, 1.2 + .8 * q[2, i], T, i, warna=0)
        else:
            for k in range(3):
                kristal(m, p + V(.35 * (k - 1), 0, .3 * sin(k + i)), unit(V(.35 + .3 * (k - 1), 1, .25 * sin(3 * i + k))), (1.4 + 1.0 * q[2, i]) * (1 - .2 * k), .22, 0, .03)
    w = np.random.default_rng(55).random((3, 90))
    sx = np.where(w[0] < .5, -1, 1) * (7.4 + 15 * w[2])
    p = np.stack((sx, 0 * sx, -12 - 24 * w[1]), 1)
    ok = lapang(nama, p, 3.0) if nama else p[:, 0] < 1e9
    gerombolan11(m, p[ok], -np.sign(sx[ok]) * pi / 2 * .5, "sorak", T, 18, 8, 2.0)


# ############################################################ adegan 5: Wrath
W_TAWA = _ubah("tegak", condong=(-.22, 0), kiri=(-1.10, 1.05, .55), kanan=(1.10, 1.05, .55))
POSE_W["tawa"] = W_TAWA


def _bilah_tegak(w):
    """Pedang siaga tegak di samping badan."""
    w[15:18], w[18:21] = w[0:3] + V(.66, .30, .40), unit(V(.34, 1, .16))
    return w


def wrath11_(m, T):
    """Di ujung jalan itu, berdirilah Wrath."""
    langit11(m, T, (0, 0, 7.0), .04 + .10 * denyut(39.0, 39.7, T), 42)
    v = gerak_wrath("ujung11", (37.4, "kumpul"), (38.5, "kumpul"), (39.15, "buka"), (41.5, "buka"))(T)
    k = ease(38.6, 39.2, T)
    wrath_(m, T, OW, 0, v, 4.6, dict(buka=.2 + .75 * denyut(38.9, 40.6, T), tunduk=.35 - .30 * k, mata=lerp(.3, 1.1, ease(38.2, 38.7, T))))
    for x, n in ((-2.0, "ren"), (2.0, "kaito")):
        orang(m, T, n, V(x, 0, -17.6), pi, "Sword_Idle", T + x, dict(marah=.9), 1.0, None, _bilah_tegak, 1.4)
    _tepi_jalan(m, T, -17, -31, "wrath11_")
    api_tanah7(m, T, OW, 6.5, 10, 14, 5)


@di_efek
def e_wrath11_(T, eye):
    t = T - 39.05
    return X.dinding_kejut(OW + V(0, .06, 0), t, X.API_, 15, 4.0, .9) + X.cincin_suar(OW + V(0, 8, 3), t, 12, X.API_, .7, .05) + X.debu_(OW + V(0, 0, 4), t, 4.0, T, 2) + (X.tersedot(OW + V(0, 7, 3), T, 7, X.API_, 60, 1.5, kuat=.9 * denyut(38.3, 39.1, T)) if 38.3 < T < 39.1 else [])


# tiga ejekan, tiga pukulan, tiga kali tumbuh
P1, P2, P3, P4 = 41.98, 43.42, 44.95, 45.62
S_W = tumbuh((30, 4.6), (P1 + .16, 5.0), (P2 + .16, 5.5), (P3 + .10, 6.0), (P4 + .10, 6.6), (46.62, 8.2), (47.55, 10.5), (48.62, 14.5), (49.55, 19.0), (50.55, 27.0))


def _gw():
    return gerak_wrath("pukul11", (40.6, "buka"), (P1 - .22, "buka"), (P1 + .10, "kena_muka"), (P1 + .60, "tawa"), (P2 - .2, "tawa"), (P2 + .10, "kena_muka"), (P2 + .55, "buka"), (P3 - .1, "buka"), (P3 + .10, "kena_muka"), (P3 + .42, "tawa"), (P4, "tawa"), (P4 + .12, "kena_muka"), (46.5, "kumpul"), (46.95, "kumpul"), (47.45, "buka"), (47.9, "kumpul"), (48.55, "buka"), (49.0, "kumpul"), (49.5, "buka"), (49.95, "kumpul"), (50.6, "buka"), (52, "buka"))


def _luar(q, sudut, n, r0=17.0, jauh=2.0, tinggi=8.4, s=4.8, naik_=None):
    """Satu penyerang melompat, menebas dada Wrath pada detik q, lalu terpental kembali."""
    a = sudut
    x, z = np.sin(a), np.cos(a)
    y = a + pi
    R = .62 * s + jauh
    return aktor(n, [(q - 1.6, "Sprint_Loop", 0, 1.3), (q - .72, "NinjaJump_Start", .1, 1.0), (q - .42, "Sword_Attack_RM", 0, 1.0), (q + .35, "NinjaJump_Idle_Loop", 0, 1), (q + .95, "NinjaJump_Land", 0, 1), (q + 1.3, "Sword_Idle", 0, 1)],
                 [(q - 1.6, r0 * x, r0 * z, y), (q - .70, (R + 5.5) * x, (R + 5.5) * z, y), (q, R * x, R * z, y), (q + .95, (R + 9) * x, (R + 9) * z, y), (q + 3, (R + 9.2) * x, (R + 9.2) * z, y)],
                 [(q - 1.6, 0), (q - .70, 0), (q - .05, tinggi), (q + .10, tinggi), (q + .95, 0), (q + 3, 0)])


@lru_cache(None)
def _serang11():
    return dict(ren=_luar(P1, -.42, "ren"), kaito=_luar(P2, .45, "kaito", tinggi=9.2, s=5.4), ren2=_luar(P3, .35, "ren", tinggi=10.2, s=5.9), kaito2=_luar(P4, -.40, "kaito", tinggi=11.4, s=6.4))


def _arena_wrath(m, T, badai=0.0, siapa=("ren", "kaito"), nama=None):
    k = max(denyut(q - .05, q + .28, T) for q in (P1, P2, P3, P4))
    langit11(m, T, (0, 0, 7.0), .04 + .10 * k, 42, badai)
    s = S_W(T)
    h = denyut(P1 + .3, P1 + .75, T) + denyut(P2 + .35, P2 + .9, T) + denyut(P3 + .3, P3 + .7, T)
    b = bicara(T)
    tw = ease(P1 + .4, P1 + .7, T)
    wrath_(m, T, OW, 0, _gw()(T), s, dict(buka=max(.20, 1.0 * b, .8 * h), senyum=-.4 + 1.1 * tw, tunduk=.22 - .10 * h, mata=1.05))
    g = dict(marah=.95, buka=.7, mata=1.05, senyum=-.4, sinar=1.0)
    A = _serang11()
    for n, q, w in (("ren", P1, 0), ("kaito", P2, 4), ("ren2", P3, 0), ("kaito2", P4, 4)):
        if n in siapa and q - 1.6 < T:
            A[n].gambar(m, T, OW, 1.0, g)
            tebas6(m, T, OW, A[n], q, w, 3.0, 1.05, .16, .06, 1.0)
    _tepi_jalan(m, T, -14, -30, nama)
    return s


def benci11_(m, T):
    """Hate me."""
    _arena_wrath(m, T, 0, ("ren",), "benci11_")


def pukul11_(m, T):
    """Hit me."""
    _arena_wrath(m, T, .1, ("kaito",), "pukul11_")
    if T > 42:
        orang(m, T, "ren", OW + V(-5.6, 0, 13.0), pi - .4, "Sword_Idle", T, dict(marah=.9, buka=.2), 1.0)


def besar11_(m, T):
    """Make me bigger."""
    _arena_wrath(m, T, .2, ("ren2", "kaito2"), "besar11_")


def _efek_pukul(T, L):
    d = []
    A = _serang11()
    for i, (n, q, w) in enumerate((("ren", P1, X.API_), ("kaito", P2, X.ES_), ("ren2", P3, X.API_), ("kaito2", P4, X.ES_))):
        if n not in L:
            continue
        o = A[n].letak(q)[:3]
        c = OW + o * V(.62, 1, .62) + V(0, 1.6, 0)
        d += X.pukulan(c, T - q, 3.4, w, None, 90, benih=i, kilat=.30, laju=1.5) + X.cincin_suar(c, T - q - .03, 6, w, .6, .04)
        d += X.dinding_kejut(OW + V(0, .06, 0), T - q - .16, X.API_, 12 + 2 * i, 3.0, .8, i)
    return d


@di_efek
def e_benci11_(T, eye):
    return _efek_pukul(T, ("ren",))


@di_efek
def e_pukul11_(T, eye):
    return _efek_pukul(T, ("kaito",))


@di_efek
def e_besar11_(T, eye):
    return _efek_pukul(T, ("ren2", "kaito2"))


TUMB = (46.62, 47.55, 48.62, 49.55, 50.55)


def tumbuh11_(m, T):
    """Lebih tinggi dari tembok. Lebih tinggi dari gunung."""
    k = max(denyut(q - .05, q + .3, T) for q in TUMB)
    langit11(m, T, (0, 0, 7.0), .03 + .06 * k, 42, .3 + .4 * ease(47, 51, T))
    s = S_W(T)
    h = max(denyut(q, q + .75, T) for q in TUMB)
    wrath_(m, T, OW - V(0, 0, .12 * (s - 6.6)), 0, _gw()(T), s, dict(buka=.25 + .75 * h, senyum=.5, tunduk=.24, mata=1.1), .6)
    r = np.random.default_rng(71).random((3, 60))                              # penyerang kecil terus memukul kakinya
    for i, (n, x, z) in enumerate((("sam", -9, 10.5), ("nin", 9.5, 12.0), ("dwarf", 0, 15.0))):
        p = blok(OW + V(x, 0, z), 5, 4, 2.0, 2.2, i, .8)
        bala7(m, n, p, pi, "siaga" if i % 2 else "sorak", T, i, 8)
    pahlawan11(m, T, V(9.5, 0, 0), pi + .22, "Sword_Idle", dict(marah=.3, mata=1.25, buka=.35, tunduk=-.22), (), 2.0)
    gerombolan11(m, np.stack((np.where(r[0] < .5, -1, 1) * (15 + 18 * r[1]), 0 * r[0], -12 - 20 * r[2]), 1), 0, "sorak", T, 19, 8, 3.4)
    for i, q in enumerate(TUMB):
        t = T - q
        if 0 < t < 1.6:
            serpih(m, OW + V(0, .3, 3), t, 26, 9 + 2 * i, 40 + i, .5 + .12 * i, ARANG, 0.0, (0, 1, 0))


@di_efek
def e_tumbuh11_(T, eye):
    d = []
    for i, q in enumerate(TUMB):
        s = S_W(q + .5)
        d += X.dinding_kejut(OW + V(0, .06, 0), T - q, X.API_, 12 + 4 * i, 3 + 1.2 * i, .9, i) + X.cincin_suar(OW + V(0, 1.7 * s, .5 * s), T - q, 1.6 * s, X.API_, .7, .05) + X.debu_(OW + V(0, 0, 4), T - q, 4 + i, T, i)
    return d


# ############################################################ adegan 6: satu anak panah tanpa amarah
SP = V(0, 0, 30.0)                                                             # tempat Sorrel berdiri
LP = SP + V(-1.05, 0, .35)                                                      # Lin di sampingnya
S_R = 27.0
OR = OW - V(0, 0, .12 * (S_R - 6.6))
DADA = OR + S_R * V(0, 1.98, .40)                                              # titik di dada Wrath


def _raksasa(m, T, v=None, r=None, s=S_R, kuat=.5):
    return wrath_(m, .6 * T, OR, 0, W_BUKA if v is None else v, s, dict(dict(buka=.6, senyum=.3, tunduk=.24, mata=1.05), **(r or {})), kuat)


def _latar_raksasa(m, T, badai=.7, api=True):
    langit11(m, T, (0, 0, 7.0), .03, 42, badai)
    r = np.random.default_rng(81).random((3, 130))
    x = np.where(r[0] < .5, -1, 1) * (3.5 + 26 * r[1])
    p = np.stack((x, 0 * x, 24 - 42 * r[2]), 1)
    for j, s in enumerate(("sam", "nin", "dwarf", "elf")):
        q = p[np.arange(130) % 4 == j]
        bala7(m, s, q, pi, "siaga", T, 60 + j, 7, 3.0)


def sorrel11_(m, T):
    """Sorrel. Tarik napas saja. Aku ingat."""
    langit11(m, T, tuple(SP), .03, 0, .15)
    g = 1.6 * (1 - ease(53.2, 54.3, T))
    h = ease(54.5, 54.9, T)
    v = _ubah("tegak", kiri=(-.40, 1.22, .55), kanan=(.36, 1.05, .46), arah=(.3, .9, .2))
    v = napas(v, 1.4 * T, 1.0)
    q = g * .020
    v[12:15] += q * V(sin(43 * T), cos(39 * T), sin(35 * T))
    v[15:18] += q * V(cos(41 * T), sin(47 * T), cos(37 * T))
    tutup = ease(53.3, 53.7, T) * (1 - ease(54.3, 54.55, T))
    b = bicara(T)
    sosok(m, T, "sorrel", SP, pi, v, 1.05, 0, 0, 1.0, dict(arah=(0, .10, 1), panah=5, sedih=.75 * (1 - ease(53.4, 54.4, T)), marah=.10 * h, mata=max(.05, 1.15 * (1 - tutup)), senyum=-.30 + .45 * h, buka=.85 * b if T > 54.3 else .12 * (1 - ease(53, 53.6, T)),
                                                               tunduk=.12 - .16 * h, toleh=-.42 * denyut(52.0, 53.5, T), angin=(.25 + .15 * sin(2 * T), .1, .35)))
    w, rig = pose(cuplik("Idle_Loop", T))
    w = w.copy()
    w[15:18], w[18:21] = w[0:3] + V(.62, .28, .34), unit(V(.22, 1, .12))
    yaw = pi - .55
    w = tangan_ke(w, LP, yaw, 1.05, SP + V(-.40, 1.92, .10), False)
    sosok(m, T, "lin", LP, yaw, w, 1.05, 0, 0, 1.0, dict(_rig=rig, marah=0, sedih=.12, mata=1.0, senyum=.18, tunduk=.02, buka=.85 * b if T < 54.2 else 0))
    p = blok(SP + V(0, 0, 4.2), 7, 5, 2.0, 2.2, 5)
    bala7(m, "elf", p[np.abs(p[:, 0]) > .5], pi, "siaga", T, 66, 7)
    if T > 53.2:
        k = ease(53.2, 54.2, T)
        daun_gugur(m, .5 * T, SP + V(0, -1, 0), 5, 22, HIJAU, .10, 7, 71) if k > 0 else None


def _pose_bidik(T, k=1.0):
    """Membidik naik ke dada raksasa."""
    d = unit(DADA - (SP + V(0, 2.0, 0)))
    e = float(np.arcsin(d[1]))
    v = _ubah("siaga", pinggul=(0, 1.24, 0), condong=(-.16, 0), puntir=.85, kiri=(.34, 1.62 + .98 * sin(e), .98 * cos(e)), kanan=(.60, 1.66, .06))
    v[6:9], v[9:12] = V(-.26, 0, .36), V(.30, 0, -.34)
    v0 = _ubah("tegak", kiri=(-.40, 1.22, .55), kanan=(.36, 1.05, .46))
    w = lerp(v0, v, k)
    w[12:15] += 4 * k * (1 - k) * V(-.42, -.05, .30)                           # busur diayun di luar badan, tidak lewat wajah
    return napas(w, .8 * T, .5)


def _titik_busur(v):
    c = SP + 1.05 * (rot(pi) @ (v[12:15] - V(0, 1.35, 0)) + V(0, 1.35, 0))
    return c, unit(DADA - c)


LPS = 59.12                                                                    # panah dilepas


def _sorrel_bidik(m, T, r=None):
    k = ease(56.12, 56.62, T)
    mr = ease(55.90, 56.20, T)
    tarik = ease(56.4, 57.3, T)
    v = _pose_bidik(T, k)
    c, D = _titik_busur(v)
    lps = T > LPS
    if lps:
        v = v.copy()
        v[15:18] += .30 * ease(LPS, LPS + .12, T) * V(.5, .1, -.8)
    sosok(m, T, "sorrel", SP, pi, v, 1.05, 0, 0, 1.0, dict(dict(rupa=0, panah=0, miring=mr, genggam=1.0, tarikan=.72 * tarik * (not lps), bidik=.02 + (0 if lps else .70 * tarik), arah=tuple(lerp(V(0, .1, 1), rot(pi).T @ D, k)), marah=0, sedih=0, mata=1.0, senyum=.06, angin=(.30, .1, .35)), **(r or {})))
    p = c + (.62 + .22 * (1 - tarik) + 1.15 * (1 - ease(56.25, 56.75, T))) * D
    if k > .5 and not lps:
        panah_(m, p, D, T, 1.55, 1.12)
    return p, D


def bidik11_(m, T):
    """Satu anak panah."""
    langit11(m, T, tuple(SP), .03, 0, .15)
    p, D = _sorrel_bidik(m, T, dict(tunduk=-.10))
    q = blok(SP + V(0, 0, 4.6), 7, 4, 2.0, 2.2, 5)
    bala7(m, "elf", q[np.abs(q[:, 0]) > .5], pi, "siaga", T, 66, 7)
    orang(m, T, "lin", LP + V(-1.0 * ease(55.9, 56.6, T), 0, 1.1 * ease(55.9, 56.6, T)), pi - .3, "Idle_Loop", T, dict(marah=0, senyum=.15), 1.0, None, _tegak_lin)
    daun_gugur(m, .5 * T, SP + V(0, -1, 0), 5, 26, HIJAU, .10, 7, 71)


@di_efek
def e_bidik11_(T, eye):
    c, D = _titik_busur(_pose_bidik(T, 1.0))
    p = c + .75 * D
    k = ease(56.5, 57.2, T)
    return X.suar_diam(p, .8, X.BAJA_, .45 * k) + X.cincin_suar(p, T - 57.0, 1.7, X.BAJA_, .8, .04, D)


def _pita_angin(m, f, L, n=4, r=.35, langkah=.6, k=1.0, T=0.0, k_=.8):
    """Pita angin berpilin di belakang panah; f(x) = titik x meter di belakang ujungnya, sumbu a, b."""
    for h in range(n):
        g = lambda x: f(x)[0] + (r + .05 * x) * (cos(k_ * x - 13 * T + 2 * pi / n * h) * f(x)[1] + sin(k_ * x - 13 * T + 2 * pi / n * h) * f(x)[2])
        for i in range(int(L / langkah)):
            a, b = g(langkah * i), g(langkah * (i + 1))
            if np.linalg.norm(a - m.eye) > 1.2:
                m.rod(a, b, .09 * k * (1 - i * langkah / L) + .004, PIJAR, (7, 4, 5, 7)[h % 4], 5)


def lepas11_(m, T):
    """Sama sekali tanpa amarah."""
    _latar_raksasa(m, T)
    _raksasa(m, T, r=dict(buka=.25 + .5 * abs(sin(5 * T)) * (T < 59)))
    p, D = _sorrel_bidik(m, T)
    t = T - LPS
    if t > 0:
        q = p + 34 * t ** 1.1 * D
        x = unit(np.cross(D, up)); y = np.cross(x, D)
        if np.linalg.norm(q - m.eye) > 1.5:
            panah_(m, q, D, T, 1.55, 1.4)
            L = min(9.0, np.linalg.norm(q - p))
            if L > .7:
                _pita_angin(m, lambda s_: (q - s_ * D, x, y), L, 3, .18, .4, .5, T)
    orang(m, T, "lin", LP + V(-.9, 0, .2), pi, "Idle_Loop", T, dict(marah=0), 1.0, None, _tegak_lin, 2.2)
    for x_, n in ((-3.4, "ren"), (-4.9, "kaito")):
        orang(m, T, n, SP + V(x_, 0, -2.2 + .5 * x_), pi, "Idle_Loop", T + x_, dict(marah=.3), 1.0, None, _pedang_turun, 2.2)


@di_efek
def e_lepas11_(T, eye):
    c, D = _titik_busur(_pose_bidik(T, 1.0))
    p = c + .7 * D
    t = T - LPS
    return X.cincin_suar(p, t, 3.0, X.BAJA_, .5, .05, D) + X.cincin_suar(p, t - .06, 4.6, X.HIJAU_, .6, .04, D) + (X.suar_diam(p, .9, X.BAJA_, .4) if t < 0 else [])


TBS = 60.86                                                                    # panah menembus dada
LAMBAT.update(tembus11_=((60.2, 1), (60.78, 1), (60.92, .14), (61.22, .18), (61.38, 1), (62.1, 1)))
_AP = SP + V(0, 2.6, -.9)


def _panah11(T):
    """Letak panah selama terbang dari busur ke dada."""
    u = (T - 59.25) / (TBS - 59.25)
    p = lambda w: lerp(_AP, DADA, w) + V(0, 3.0 * 4 * w * (1 - w), 0)
    return p(u), unit(p(u + .01) - p(u - .01))


def terbang11_(m, T):
    """Panah itu melesat ke dada sang raksasa."""
    langit11(m, T, (0, 0, 7.0), .03, 42, .75)
    _raksasa(m, T, r=dict(buka=.35, senyum=.1))
    q, D = _panah11(T)
    x = unit(np.cross(D, up)); y = np.cross(x, D)
    panah_(m, q, D, T, 1.7, 1.7, 0, 0, 9 * T)
    _pita_angin(m, lambda s_: (q - (s_ + .8) * D, x, y), 9.0, 4, .24, .5, .6, T)


@di_efek
def e_terbang11_(T, eye):
    q, D = _panah11(T)
    return X.suar_diam(q - .3 * D, 1.4, X.BAJA_, .40) + X.garis_laju(q - 14 * D, q + 22 * D, T - 59.3, X.BAJA_, 6.0, 16, 1.3, 3)


_RW = lambda T: ease(TBS + .25, TBS + .9, T)
W_SAKIT = _ubah("tegak", pinggul=(0, 1.26, 0), condong=(.10, 0), kiri=(-.85, 1.15, .35), kanan=(.10, 1.95, .66))


def tembus11_(m, T):
    """Panah itu menembus dada Wrath, setenang bisikan."""
    langit11(m, .5 * T, (0, 0, 7.0), .04 + .06 * denyut(TBS - .02, TBS + .3, T), 42, .75)
    k = _RW(T)
    _raksasa(m, T, lerp(W_BUKA, W_SAKIT, k), dict(buka=.35 * (1 - k) + .20, marah=1 - .9 * k, sedih=.55 * k, senyum=.1 - .2 * k, mata=1.0 + .25 * k, tunduk=.24 + .18 * k))
    q, D = _panah11(T)
    x = unit(np.cross(D, up)); y = np.cross(x, D)
    if T < TBS + .10:
        panah_(m, q, D, T, 1.7, 5.0)
        _pita_angin(m, lambda s_: (q - (s_ + 3) * D, x, y), 20.0, 3, .8, .4, 2.6, T)
    if T > TBS:
        u = ease(TBS, TBS + .14, T)
        N = unit(V(0, .15, 1))
        c = DADA + .4 * N
        m.ball(c, 1.5 * u, PIJAR, 7, n=19, m=12)
        for r, w, z in ((2.2, 4, .3), (3.0, 5, .5), (3.8, 7, .6)):
            cincin(m, c + z * N, r * u, .24, tilt(pi / 2 - .15), w, 41)
        g = ease(TBS + .12, TBS + .95, T)
        for i in range(13):                                                    # retakan cahaya putih menjalar di dadanya
            a = 2 * pi * i / 13 + .3
            b = [c + S_R * V((.06 + .50 * s) * sin(a + .5 * sin(5 * s + i)), (.06 + .46 * s) * cos(a + .5 * sin(5 * s + i)), .02 - .30 * s * s) for s in np.linspace(0, g, 7)]
            for p0, p1 in zip(b, b[1:]):
                m.rod(p0, p1, .30, PIJAR, 4 if i % 2 else 5, 6)
                m.rod(p0, p1, .15, PIJAR, 7, 5)


@di_efek
def e_tembus11_(T, eye):
    t = T - TBS
    N = V(0, .15, 1)
    return X.cincin_suar(DADA + 2 * N, t, 17, X.BAJA_, .8, .04, N) + X.cincin_suar(DADA + 2 * N, t - .06, 11, X.HIJAU_, .7, .035, N) + (X.suar_diam(DADA + 1.6 * N, 9, X.BAJA_, .5) if t > 0 else [])


# ---- raksasa itu tumbang
TJT = 63.30                                                                    # tubuhnya menghantam tanah
YJ = -1.62                                                                     # badannya berputar lalu jatuh telentang ke kanan


def _letak_jatuh(yaw, a, s=S_R):
    """Letak supaya telapak kaki tetap di OR saat badan rebah sebesar a (radian ke belakang)."""
    c = V(0, 1.35, 0)
    Q = rot(yaw) @ tilt(-a)
    return OR - s * (c - Q @ c) + V(0, .46 * s * sin(a) ** 2, 0)


V_REBAH = _ubah("tegak", pinggul=(0, 1.30, 0), condong=(0, 0), kiri=(-.92, .92, .02), kanan=(.92, .92, .02), kakiL=(-.30, 0, .04), kakiR=(.30, 0, .04)) if True else None


def _wrath_jatuh(m, T, api=1.0, r=None):
    yaw = YJ * ease(61.55, 62.45, T)
    u = np.clip((T - 62.05) / (TJT - 62.05), 0, 1)
    a = pi / 2 * u ** 2.4
    if T > TJT:
        a = pi / 2 - .05 * np.exp(-5 * (T - TJT)) * abs(sin(9 * (T - TJT)))
    v = lerp(W_SAKIT, V_REBAH, ease(61.9, 62.9, T))
    x = sosok(m, .6 * T, WAR, _letak_jatuh(yaw, a), yaw, v, S_R, -a, 0, 0, dict(dict(marah=.1, sedih=.55, mata=lerp(1.1, .35, ease(61.8, 63.2, T)), buka=.25, senyum=-.1, api=api), **(r or {})))
    return x


def jatuh11_(m, T):
    """Dan raksasa itu tumbang."""
    k = denyut(TJT - .03, TJT + .5, T)
    langit11(m, T, (0, 0, 7.0), .03 + .06 * k, 42, .75)
    _wrath_jatuh(m, T)
    r = np.random.default_rng(82).random((3, 90))
    x = np.where(r[0] < .5, -1, 1) * (3.0 + 24 * r[1])
    for j, s in enumerate(("sam", "nin", "dwarf")):
        i = np.arange(90) % 3 == j
        bala7(m, s, np.stack((x[i], 0 * x[i], 22 - 30 * r[2][i]), 1), pi, "siaga", T, 60 + j, 7, 3.0)
    pahlawan11(m, T, V(0, 0, 26.0), pi, "Idle_Loop", dict(marah=.1, mata=1.2), (), 1.8)
    if T > TJT:
        t = T - TJT
        for i in range(9):
            serpih(m, V(6 + 8 * i, .5, -33 + 5 * sin(2 * i)), t - .03 * i, 12, 12, 50 + i, .8, (ARANG, KHEKI)[i % 2], 0.0)


@di_efek
def e_jatuh11_(T, eye):
    t = T - TJT
    d = X.dinding_kejut(V(32, .1, -36), t, X.EMAS_, 52, 9.0, 1.1, 3)
    for i in range(7):
        d += X.debu_(V(-2 + 11 * i, .5, -29 + 3 * sin(3 * i)), t - .02 * i, 9.0, T, i)
    return d


def mati11_(m, T):
    """Untuk pertama kalinya dalam perang ini, sebuah dosa mati."""
    api = 1 - ease(64.5, 66.6, T)
    langit11(m, T, (0, 0, 7.0), .03, 42, .75 - .45 * ease(64.4, 67, T))
    _wrath_jatuh(m, 64.5 + .2 * (T - 64.5) if T > 64.5 else T, api, dict(mata=.35 * (1 - ease(65.4, 66.4, T)) + .02, sedih=.25, buka=.10))
    r = np.random.default_rng(83).random((4, 26))                              # bara terakhir naik dari dadanya
    if T > 64.5:
        bara_api(m, .6 * T, V(66, 20, -34), 22, 90, 26, .12, 8, 0, .16 * (.35 + .65 * api))
    for i, (n, x, z) in enumerate((("ren", 83.6, -9.0), ("kaito", 86.0, -9.4), ("sorrel", 88.6, -8.4), ("lin", 81.4, -8.0))):
        orang(m, T, n, di_medan([(x, 0, z)])[0], pi + .45, "Idle_Loop", T + i, dict(marah=.05, mata=1.15), 1.0 if n not in ("sorrel",) else None, None, {"lin": _tegak_lin, "sorrel": None}.get(n, _pedang_turun))
    q = np.random.default_rng(84).random((3, 40))
    bala7(m, "nin", di_medan(np.stack((60 + 44 * q[0], 0 * q[0], -11 - 6 * q[1]), 1)[np.abs(60 + 44 * q[0] - 85) > 6.5]), pi + .4, "diam", T, 5, 8, 4)


def sorak11_(m, T):
    """Tujuh pasukan bersorak."""
    langit11(m, T, (0, 0, 0), .05)
    for i, (n, x, z) in enumerate((("ren", -1.0, .2), ("kaito", 1.05, .1), ("lin", -2.9, 1.2), ("bruna", 2.9, 1.2))):
        a = ease(67.95 + .1 * i, 68.25 + .1 * i, T)

        def v(w, a=a, i=i):
            h = .16 * abs(sin(6.2 * T + i))
            w[15:18] = lerp(w[15:18], w[0:3] + V(.50, 1.60 + h, .20), a)
            w[18:21] = unit(lerp(w[18:21], V(.22, 1, .10), a))
            return w
        y = .32 * abs(sin(6.2 * T + i)) * a
        orang(m, T, n, V(x, y, z), pi, "Idle_Loop", T + i, dict(marah=-.2, senyum=.95, buka=.75 * a, mata=.95), {"bruna": 1.0, "ren": 1.0, "kaito": 1.0, "lin": 1.0}[n], None, v)
    hewan(m, T, "raja_singa", V(-4.9, 0, 2.6), pi, "Idle_Rail_Call", T, dict(senyum=.4, buka=.8, mata=1.0))
    for j, (s, x) in enumerate((("sam", -4.4), ("nin", 4.4), ("biksu", -12.6), ("dwarf", 12.6))):
        p = blok(V(x, 0, 4.8), 4, 7, 2.0, 2.2, j)
        p[:, 1] += .22 * np.abs(np.sin(6 * T + 3 * p[:, 0])) * ease(68, 68.4, T)
        bala7(m, s, p, pi, "sorak", T, j, 9)
        panji7(m, p[1] + V(.9, 0, .8), T, j, 6.2, 1.4, j)
    r = np.random.default_rng(61).random((3, 16))
    pasukan(m, np.stack((34 * (r[0] - .5), 7 + 5 * r[1] + .6 * np.sin(3 * T + 6 * r[2]), 6 + 20 * r[2]), 1), pi, .1, T, "terbang", 6, 1.1, 10, 0, 3.0)
    daun_gugur(m, .8 * T, V(0, 1, 1), 9, 60, KUNING, .22, 10, 72)


# ############################################################ adegan 7: Pride bertepuk tangan
def _tepuk(T, k=1.0):
    """Tepukan pelan; bunyinya pada TPK."""
    d = min([abs(T - q) for q in TPK] + [.4])
    b = .045 + .50 * min(1, d / .22) ** 1.3 * k
    v = _ubah("tegak", condong=(-.06, 0), kiri=(-b, 1.62, .66), kanan=(b, 1.66, .66), arah=(.3, -1, .1))
    return napas(v, T, .5)


TPK = (70.55, 71.02, 71.49, 71.96, 72.43)


def balkon11_(m, T, badai=.9, cahaya=.03):
    langit11(m, T, tuple(BLK), cahaya, 0, badai)


def tepuk11_(m, T):
    """Hanya Pride yang bertepuk tangan."""
    balkon11_(m, T)
    pride(m, T, BLK, 0, _tepuk(T), dict(senyum=.55, marah=.35, mata=.75, tunduk=.10, mahkota=True), 0)
    r = np.random.default_rng(85).random((3, 260))
    x = 70 * (r[0] - .5)
    for j, s in enumerate(("sam", "nin", "dwarf", "biksu", "elf")):
        i = np.arange(260) % 5 == j
        bala7(m, s, np.stack((x[i], 0 * x[i], 4 + 34 * r[1][i]), 1), pi, "diam" if s in ("sam", "nin", "dwarf") else "siaga", T, 60 + j, 5, 3.0)


_VB = _ubah("tegak", condong=(-.10, 0), kiri=(-.62, 1.10, -.10), kanan=(.62, 1.12, .30), arah=(.25, -.95, .25))


def indah11_(m, T):
    """Indah. Itu satu."""
    balkon11_(m, T)
    b = bicara(T)
    k = ease(74.95, 75.4, T)
    v = napas(lerp(_tepuk(min(T, 72.8), 1.0) if T < 72.8 else lerp(_tepuk(72.8), _VB, ease(72.8, 73.4, T)), _ubah("tegak", condong=(-.08, 0), kiri=(-.62, 1.10, -.10), kanan=(.46, 1.98, .62), arah=(0, 1, 0)), k), T, .6)
    pride(m, T, BLK, .10 * sin(.8 * T), v, dict(senyum=.50, marah=.35, mata=lerp(.45, .85, ease(74.6, 75.1, T)), buka=.8 * b, tunduk=-.06 + .10 * k, toleh=.12 * sin(1.1 * T), mahkota=T < 73.0), 0)


def _bawah_balkon(m, T, c=V(0, 0, -20), sorak=False):
    """Pasukan di belakang para pahlawan, menghadap markas."""
    r = np.random.default_rng(86).random((3, 90))
    x = np.where(r[0] < .5, -1, 1) * (1.0 + 15 * r[1])
    for j, s in enumerate(("sam", "nin", "biksu", "dwarf", "elf")):
        i = np.arange(90) % 5 == j
        bala7(m, s, c + np.stack((x[i], 0 * x[i], 5 + 18 * r[2][i]), 1), pi, "siaga", T, 60 + j, 8, 3.0)


CK = V(0, 0, -20.0)


def satu_apa11_(m, T):
    """Satu apa?"""
    langit11(m, T, tuple(CK), .03, 0, .35)
    b = bicara(T)
    orang(m, T, "kaito", CK, pi, "Idle_Loop", T, dict(marah=.35, sedih=.15, mata=1.05, senyum=-.2, buka=.9 * b, tunduk=-.14), 1.0, None, _pedang_turun)
    orang(m, T, "ren", CK + V(-1.9, 0, .5), pi - .1, "Idle_Loop", T, dict(marah=.35, mata=1.05, tunduk=-.14, toleh=.35 * ease(77.0, 77.4, T)), 1.0, None, _pedang_turun)
    _bawah_balkon(m, T, CK)


def tanya11_(m, T):
    """Kalian tidak pernah bertanya, siapa kami sebenarnya?"""
    balkon11_(m, T)
    b = bicara(T)
    k = ease(79.2, 79.9, T)
    v = napas(lerp(_VB, _ubah("tegak", condong=(.16, 0), kiri=(-1.02, 1.62, .42), kanan=(1.02, 1.62, .42), arah=(1, -.2, .3)), k), T, .6)
    pride(m, T, BLK + V(0, 0, .5 * k), 0, v, dict(senyum=.35, marah=.45, mata=.8, buka=.8 * b, tunduk=.10 * k), 0)


# ---- wujud di langit: tujuh kepingan satu raja
RJ = V(0, 8, -128)
S_J = 27.0
_VJ = pose_raja((0, 1.25, 0), .02, 0, 0, (-1.15, 1.55, .35), (1.15, 1.55, .35)) if "BR" in globals() else _ubah("tegak", kiri=(-1.05, 1.15, .35), kanan=(1.05, 1.15, .35))


def _raja_langit(m, T, muncul, bangun=0.0, luka=0.0):
    """Bayangan raja iblis menjulang di balik menara markas."""
    y = lerp(-46, 0, muncul)
    return raja_(m, .7 * T, RJ + V(0, y, 0), 0, napas(_VJ, .7 * T, .5), 0, dict(mata=.02 + 1.1 * bangun, buka=.45 * bangun, tunduk=.22, kibar=.5), S_J)


def _kepingan(m, T, t0, w=None, sampai=1.0, jantung=None):
    """Tujuh cahaya dari puncak menara terbang ke dada sang raja."""
    P = [V(x, h + 2, -74 - .10 * abs(x)) for x, h in ((0, 46), (-13, 38), (13, 38), (-26, 32), (26, 32), (-39, 27), (39, 27))]
    out = []
    for i, a in enumerate(P):
        u = ease(t0 + .16 * i, t0 + .16 * i + 1.5, T) * sampai
        b = jantung + 6.5 * V(sin(2 * pi * i / 7 + .5 * T), cos(2 * pi * i / 7 + .5 * T), .5) * (1 - .55 * ease(.8, 1, u))
        c = .5 * (a + b) + V(.5 * a[0], 16, 14)
        f = lambda s: (1 - s) ** 2 * a + 2 * s * (1 - s) * c + s * s * b
        k = W_DOSA[(0, 1, 2, 4, 5, 6, 3)[i]]
        q = f(u)
        m.ball(q, 1.5, PIJAR, k, n=13, m=9)
        m.ball(q, .8, PIJAR, 7, n=9, m=6)
        s_ = np.linspace(max(0, u - .30), u, 27)
        for j, (x, y) in enumerate(zip(s_, s_[1:])):
            if y - x > 1e-4:
                m.rod(f(x), f(y), .10 + .034 * j, PIJAR, k, 7)
        out.append(q)
    return out


def kepingan11_(m, T):
    """Kami adalah kepingan dirinya."""
    langit11(m, T, (0, 0, -30), .03, 0, 1.0)
    w = _raja_langit(m, T, ease(80.9, 82.4, T), 0)
    _kepingan(m, T, 81.2, jantung=w["jantung"] + V(0, 0, 3))
    for i in range(14):
        a = 2 * pi * i / 14
        asap(m, RJ + np.array([V(46 * sin(a) + 6 * sin(k + i), 2 + 9 * k + 3 * sin(.8 * T + i), 24 + 10 * cos(a)) for k in range(3)]), np.array([11., 9, 7]), .35, 1, i)


def sembuh11_(m, T):
    """Lukai kami, dan ia pulih."""
    langit11(m, T, (0, 0, -30), .03, 0, 1.0)
    w = _raja_langit(m, T, 1.0, 0)
    J = w["jantung"] + V(0, 0, 3)
    Q = _kepingan(m, T, 78.0, jantung=J)
    H = (84.55, 84.95, 85.35)                                                  # tiga kali kepingan dipukul, tiga kali nadinya menguat
    n = np.random.default_rng(87).random((9, 5, 2))
    for i in range(9):                                                         # luka lama di dadanya menutup
        a = 2 * pi * i / 9
        L = 13 * (1 - ease(85.0 + .06 * i, 86.6, T))
        p = J + V(0, 0, -.4)
        for j in range(5):
            e = p + L / 5 * V(sin(a + 1.4 * (n[i, j, 0] - .5)), cos(a + 1.4 * (n[i, j, 0] - .5)), -.12 * j)
            if L > .5:
                m.rod(p, e, .55 * (1 - .15 * j), PIJAR, 4, 5)
            p = e
    for i, q in enumerate(H):
        k = denyut(q, q + .5, T)
        if k > .02:
            z = Q[(1, 4, 2)[i]]
            m.ball(z, 1.6 + 1.8 * k, PIJAR, 7, n=11, m=8)
    b = .5 + .5 * sum(denyut(q + .1, q + .7, T) for q in H) + .5 * ease(86, 86.8, T)
    m.ball(J, 2.0 + 1.2 * b, PIJAR, 0, n=17, m=11)
    m.ball(J, 1.2 + .8 * b, PIJAR, 7, n=13, m=9)


@di_efek
def e_sembuh11_(T, eye):
    J = RJ + S_J * V(0, 2.35, .6)
    d = []
    for i, q in enumerate((84.55, 84.95, 85.35, 86.2)):
        d += X.cincin_suar(J, T - q - .12, 20 + 5 * i, X.API_, .8, .04, V(0, 0, 1))
    return d


JL = V(54, 24.5, -34)                                                          # dada bangkai Wrath


def bangun11_(m, T):
    """Bunuh kami, dan ia terbangun: cahaya merah lepas dari bangkai Wrath."""
    k = ease(87.2, 87.9, T)
    langit11(m, T, (0, 0, 7.0), .03 + .08 * denyut(87.5, 88.2, T), 42, .85)
    _wrath_jatuh(m, 64.5, 0, dict(mata=.02, buka=.1))
    u = np.clip((T - 87.5) / 1.5, 0, 1.4)
    f = lambda s: JL + V(-26 * s, 15 * sin(min(pi / 2, 2.2 * s)) + 2 * s, 40 * s * s + 4 * s)
    q = f(u)
    m.ball(JL, 3.2 * k * (1 - ease(87.9, 88.8, T)) + .01, PIJAR, 2, n=15, m=10)
    if u > 0 and np.linalg.norm(q - m.eye) > 3.5:
        m.ball(q, 1.7, PIJAR, 2, n=15, m=10)
        m.ball(q, .9, PIJAR, 7, n=11, m=8)
    s_ = np.linspace(max(0, u - .42), u, 15)
    for j, (x, y) in enumerate(zip(s_, s_[1:])):
        if y > x and min(np.linalg.norm(f(x) - m.eye), np.linalg.norm(f(y) - m.eye)) > 3.0:
            m.rod(f(x), f(y), .10 + .085 * j, PIJAR, 2, 7)
    bara_api(m, .8 * T, JL + V(0, -2, 6), 26, 120, 30, .16, 8, 2, .15)
    for i, (n, x, z) in enumerate((("ren", 31.6, -6.0), ("kaito", 33.8, -6.4), ("sorrel", 36.0, -5.6), ("lin", 29.6, -5.2))):
        orang(m, T, n, V(x, 0, z), lerp(pi - .7, pi - .3, ease(88.2, 89.4, T)), "Idle_Loop", T + i, dict(marah=.05, sedih=.35, mata=1.3, buka=.25, tunduk=-.22 * ease(87.8, 88.8, T)), 1.0 if n != "sorrel" else None, None, {"lin": _tegak_lin, "sorrel": None}.get(n, _pedang_turun))


@di_efek
def e_bangun11_(T, eye):
    t = T - 87.5
    s = np.clip(t / 1.5, 0, 1.4)
    q = JL + V(-26 * s, 15 * sin(min(pi / 2, 2.2 * s)) + 2 * s, 40 * s * s + 4 * s)
    return (X.suar_diam(q, 6.0, X.API_, .7) + X.suar_diam(q, 2.6, X.BAJA_, .7) if t > 0 else []) + X.pukulan(JL + V(0, 3, 0), t, 8.0, X.API_, None, 110, benih=3, kilat=.22, laju=1.4) + X.cincin_suar(JL + V(0, 4, 0), t, 24, X.API_, .9, .05, V(0, 1, 0)) + (X.tersedot(JL + V(0, 2, 0), T, 14, X.API_, 90, 1.5, kuat=ease(86.9, 87.4, T)) if T < 87.5 else [])


def buka11_(m, T):
    """Dan ia terbangun: dua mata menyala di langit."""
    k = ease(89.72, 90.0, T)
    langit11(m, T, (0, 0, -30), .03 + .08 * denyut(89.7, 90.3, T), 0, 1.0)
    w = _raja_langit(m, T, 1.0, k)
    _kepingan(m, T, 78.0, jantung=w["jantung"] + V(0, 0, 3))
    m.ball(w["jantung"] + V(0, 0, 3), 2.6 + .6 * sin(7 * T), PIJAR, 0, n=17, m=11)


@di_efek
def e_buka11_(T, eye):
    c = RJ + S_J * V(0, 3.25, .55)
    return X.cincin_suar(c, T - 89.75, 30, X.API_, .9, .04, V(0, 0, 1)) + X.cincin_suar(c, T - 89.87, 20, X.API_, .8, .04, V(0, 0, 1))


# ############################################################ adegan 8: kebenaran
CL = V(4.0, 0, -20.0)


def lin11_(m, T):
    """Jadi setiap kali kita menang..."""
    langit11(m, T, tuple(CL), .03, 0, .55)
    b = bicara(T)
    k = ease(91.3, 92.6, T)
    orang(m, T, "lin", CL, pi, "Idle_Loop", T, dict(marah=-.1, sedih=.45 + .4 * k, mata=1.1 + .2 * k, senyum=-.3, buka=.85 * b, tunduk=.10 - .10 * k, toleh=.22 * sin(1.3 * T)), 1.0, None, _tegak_lin)
    orang(m, T, "sorrel", CL + V(1.9, 0, .7), pi + .35, "Idle_Loop", T, dict(sedih=.6, mata=1.25, marah=0, buka=.2 * k), None)
    orang(m, T, "bruna", CL + V(-2.0, 0, .9), pi - .3, "Idle_Loop", T, dict(sedih=.5, mata=1.2, marah=0), 1.0)
    _bawah_balkon(m, T, CL)


def bebaskan11_(m, T):
    """Kalian membebaskannya."""
    balkon11_(m, T, 1.0)
    b = bicara(T)
    k = ease(94.9, 95.4, T)
    v = napas(_ubah("tegak", condong=(.20 + .06 * k, 0), kiri=(-.55, 1.12, .50), kanan=(.55, 1.12, .50), arah=(.2, -1, .1)), T, .5)
    pride(m, T, BLK + V(0, 0, .9), 0, v, dict(senyum=.45 + .5 * k, marah=.55, mata=.72 + .25 * k, buka=.75 * b, tunduk=.10), 0)


# ---- enam dosa keluar dari asap
RK = V(0, 0, -8.0)                                                             # para pahlawan terkepung di sini
_E6 = ((0, 0.0, 0.0), (3, -1.75, 1.0), (4, 1.75, .9), (5, -3.5, 2.4), (2, 3.3, 2.2), (6, .75, 3.6))


def enam11_(m, T):
    """Enam dosa melangkah keluar dari asap."""
    langit11(m, T, tuple(RK), .03, 0, 1.0)
    z = lerp(-27.0, -17.5, ease(95.7, 99.4, T) * .4 + .6 * np.clip((T - 95.7) / 3.7, 0, 1))
    for i, (j, x, d) in enumerate(_E6):
        o = V(x, 0, z - d)
        h = ease(96.0 + .16 * i, 96.8 + .16 * i, T)
        w, rig = pose(cuplik("Walk_Formal_Loop" if j == 0 else "Walk_Loop", .85 * T + .4 * i))
        if j == 0:
            pride(m, T, o, 0, w, dict(senyum=.45, marah=.45, mata=.3 + .6 * h), 1.0, 1.0, rig)
        elif j == 6:
            dosa5(m, T, j, o, 0, 1.0, dict(mata=.2 + .3 * h))
        else:
            sosok(m, T, f"dosa{j}", o, 0, w, TINGGI[j], 0, 0, 0, dict(_rig=rig, mata=.3 + .7 * h, marah=.6, **(dict(lepas=1) if j == 3 else {})))
    r = np.random.default_rng(91).random((4, 13))
    for i in range(13):                                                        # dinding asap yang mereka tinggalkan
        g = 1 - .75 * ease(96.2 + .1 * i, 98.6 + .1 * i, T)
        c = V(16 * (r[0, i] - .5), 0, -22.5 - 6 * r[1, i])
        if g > .05:
            asap(m, c + np.array([V(1.3 * sin(k + i + .5 * T), .7 + 1.7 * k + .4 * sin(T + i), 1.0 * cos(2 * k + i)) for k in range(4)]), np.array([1.9, 2.0, 1.7, 1.2]) * g, .12 + .5 * (1 - g), 1, i)
    p = np.stack((44 * (r[2] - .5), 0 * r[2], -30 - 6 * r[3]), 1)
    gerombolan11(m, p, 0, "siaga", T, 21, 5)


def _lingkaran(m, T, R, n=44, baris=7, gerak="jalan", dekat=8.0, nama=None, benih=0):
    """Monster mengepung dari segala arah."""
    for k in range(baris):
        N = int(n * (R + 2.5 * k) / 14)
        r = np.random.default_rng(benih + 200 + k).random((2, N))
        a = 2 * pi * (np.arange(N) + .7 * r[0]) / N
        q = RK + (R + 2.6 * k + .8 * r[1])[:, None] * np.stack((np.sin(a), 0 * a, np.cos(a)), 1)
        ok = lapang(nama, q, 2.0, 0.0, 6.0) if nama else np.ones(N, bool)
        gerombolan11(m, q[ok], a[ok] + pi, gerak, T, 30 + k + benih, dekat, 2.2, (5, 3, .8, .5, 2))


_K6 = (("ren", 0.0), ("kaito", 1.05), ("lin", 2.1), ("sorrel", 3.14), ("bruna", 4.19), ("raiga", 5.24))


def _punggung(m, T, turun=0.0, gemetar=0.0, R=1.75, r=None, sela=1.5):
    """Enam pahlawan berdiri saling membelakangi. turun = senjata mulai merendah."""
    for i, (n, a) in enumerate(_K6):
        yaw = pi + a
        o = RK + R * V(sin(yaw), 0, cos(yaw))

        def v(w, i=i, n=n):
            g = .016 * gemetar * V(sin(41 * T + i), sin(37 * T + 2 * i), cos(43 * T))
            if n in ("ren", "kaito", "lin"):
                w[15:18] = lerp(w[0:3] + V(.62, .50, .50), w[0:3] + V(.62, -.10, .40), turun) + g
                w[18:21] = unit(lerp(V(.30, .95, .25), V(.34, -.62, .62), turun) if n != "lin" else V(.22, 1, .18))
            elif n == "sorrel":
                w[12:15] = w[0:3] + V(-.55, .55 - .3 * turun, .62) + g
                w[15:18] = w[0:3] + V(.50, .30 - .3 * turun, .30)
            return w
        e = dict(marah=.55 * (1 - turun), sedih=.55 * turun, mata=1.05 + .15 * turun, senyum=-.35)
        if n == "raiga":
            hewan(m, T, n, o, yaw, "Sword_Idle", T, dict(marah=.5, listrik=.9 * (1 - .8 * turun)), sela=sela)
        else:
            orang(m, T, n, o, yaw, "Sword_Idle", T + .3 * i, dict(e, **(r or {})), {"bruna": 1.0, "ren": 1.0, "kaito": 1.0, "lin": 1.0}.get(n), None, v if n != "bruna" else None, sela)


def kepung11_(m, T):
    """Sejuta monster menutup lingkaran."""
    langit11(m, T, tuple(RK), .03, 0, 1.0)
    R = lerp(13.5, 6.4, ease(98.9, 102.0, T) * .5 + .5 * np.clip((T - 98.9) / 3.1, 0, 1))
    _punggung(m, T)
    _lingkaran(m, T, R, 40, 8, "jalan", 7, "kepung11_")
    q = np.random.default_rng(92).random((2, 1500))                            # lautan di luarnya
    a, r = 2 * pi * q[0], R + 23 + 40 * q[1]
    p = RK + r[:, None] * np.stack((np.sin(a), 0 * a, np.cos(a)), 1)
    ok = p[:, 2] > -46
    lautan_monster(m, di_medan(p[ok]), a[ok] + pi, 7)


def takut11_(m, T):
    """Dan tak seorang pun berani mengayunkan pedang."""
    langit11(m, T, tuple(RK), .03, 0, 1.0)
    _punggung(m, T, ease(102.9, 104.6, T), 1.0 - .6 * ease(104, 105, T), 1.75, dict(tunduk=.04))
    _lingkaran(m, T, 8.6 - .8 * ease(102, 105.4, T), 40, 6, "siaga", 9, "takut11_", 0)


# ############################################################ adegan 9: jauh di sana, segelnya terbuka
TSL = 108.56                                                                   # segel pecah
TMT = 111.12                                                                   # mata terbuka
TC = 112.62                                                                    # cakar menerjang


def jauh11_(m, T):
    """Jauh dari sana, segel itu terbuka."""
    t = T - TSL
    b = ease(106.4, TSL, T)
    m.uniforms["glint"], m.uniforms["flash"], m.uniforms["burst"], m.uniforms["tm"] = 0.0, .02 + .06 * b + .12 * denyut(-.02, .4, t), tuple(BT5 + V(0, 3.5, 3)), T
    kubah(m, 2)
    awan_(m, T)
    g = .035 * b * (T < TSL + .6)
    c = BT5 + V(g * sin(61 * T), .90 + g * sin(53 * T + 1), 0)
    batu5(m, T, c, 1.0, lerp(3.4, 4.9, b), .55 + .45 * b, .1, 2)
    u = np.clip((T - 105.6) / 1.35, 0, 1)                                      # cahaya merah dari Wrath tiba lebih dulu
    if u < 1:
        f = lambda s: lerp(BT5 + V(16, 30, 46), C_MATA + V(0, 0, .6), s) + V(-6 * sin(pi * s), 0, 0)
        q = f(u ** .8)
        s_ = np.linspace(max(0, u ** .8 - .22), u ** .8, 11)
        for j, (x, y) in enumerate(zip(s_, s_[1:])):
            if y > x and np.linalg.norm(f(y) - m.eye) > 1.5:
                m.rod(f(x), f(y), .02 + .028 * j, PIJAR, 2, 7)
        if np.linalg.norm(q - m.eye) > 1.5:
            m.ball(q, .36, PIJAR, 2, n=11, m=8)
    _retak_besar(m, T, C_MATA + (c - BT5 - V(0, .9, 0)), ease(106.85, TSL + .1, T))
    _guru(m, T, ease(.05, .6, t), ease(105.8, 106.4, T))
    if t > 0:
        k = ease(0, .22, t)
        lubang11(m, T, k)
        serpih(m, C_MATA, t, 34, 6.8, 21, .34, 27, .3, (0, 0, 2.0))
        serpih(m, C_MATA, t, 20, 5.2, 22, .22, 4, .3, (0, 0, 1.6))
    bara_api(m, T, BT5 + V(0, 1, 2), 3.4, 60, 7, .35, 4, 2, .06)


def lubang11(m, T, k):
    """Celah gelap bergerigi di badan segel."""
    n = 26
    a = np.linspace(0, 2 * pi, n)
    r = (1 + .16 * np.sin(7 * a) + .10 * np.sin(13 * a + 1))[:, None]
    for w, z, bh, v in ((1.14, .16, PIJAR, 2), (1.0, .20, PIJAR, 9)):
        q = C_MATA + k * w * r * np.stack((1.55 * np.cos(a), 1.35 * np.sin(a), 0 * a), 1) + V(0, 0, z)
        g = np.array([np.broadcast_to(C_MATA + V(0, 0, z), q.shape), q])
        m.add(g[::-1], bh, v, np.broadcast_to(V(0, 0, 1), g.shape), g, False)
        m.add(g, bh, v, np.broadcast_to(V(0, 0, 1), g.shape), g, False)


@di_efek
def e_jauh11_(T, eye):
    t = T - TSL
    d = X.pukulan(C_MATA + V(0, 0, .4), t, 2.6, X.API_, None, 80, benih=4, kilat=.14, laju=1.4) + X.dinding_kejut(BT5 + V(0, .95, 1.5), t, X.API_, 9, 1.8, .8) + X.cincin_suar(C_MATA + V(0, 0, .5), t, 5, X.API_, .7, .05, V(0, 0, 1))
    u = np.clip((T - 105.6) / 1.35, 0, 1) ** .8
    if u < 1:
        d += X.suar_diam(lerp(BT5 + V(16, 30, 46), C_MATA + V(0, 0, .6), u) + V(-6 * sin(pi * u), 0, 0), 2.0, X.API_, .6)
    return d


def mata11_(m, T):
    """Dan sesuatu di dalamnya membuka mata."""
    t = T - TMT
    m.uniforms["glint"], m.uniforms["flash"], m.uniforms["burst"], m.uniforms["tm"] = 0.0, .03 + .10 * denyut(-.02, .35, t), tuple(BT5 + V(0, 4.0, 4.0)), T
    kubah(m, 2)
    awan_(m, T)
    batu5(m, T, BT5 + V(0, .90, 0), 1.0, 4.9, 1.0, .1, 2)
    _retak_besar(m, T, C_MATA, 1.0)
    lubang11(m, T, 1.0)
    _guru(m, T, 1, 1)
    k = ease(TMT, TMT + .30, t + TMT) * (1 - .9 * denyut(TMT + .62, TMT + .80, T))
    l = float(PchipInterpolator([-1, .34, .50, .66, 1.0, 1.12, 3], [0, 0, .20, .20, .20, 0, 0])(t))
    for d in (-1, 1):                                                          # dua mata miring di dalam gelap
        mata_raja(m, T, C_MATA + V(.68 * d, .12, .24), k, .40, (l, 0), roll(.30 * d))
    bara_api(m, T, BT5 + V(0, 1, 2), 3.4, 70, 7, .35, 4, 2, .06)


@di_efek
def e_mata11_(T, eye):
    return X.cincin_suar(C_MATA + V(0, .1, .5), T - TMT, 6, X.API_, .7, .05, V(0, 0, 1)) + X.dinding_kejut(BT5 + V(0, .95, 1.5), T - TMT, X.API_, 9, 1.6, .8)


def cakar11_(m, T):
    """Cakar raja iblis menerjang keluar ke arah kita."""
    t = T - TC
    m.uniforms["glint"], m.uniforms["flash"], m.uniforms["burst"], m.uniforms["tm"] = 0.0, .05 + .12 * denyut(-.03, .3, t), tuple(BT5 + V(0, 4.0, 4.5)), T
    kubah(m, 2)
    awan_(m, T)
    batu5(m, T, BT5 + V(.05 * sin(71 * T), .90, 0), 1.0, 4.9, 1.0, .1, 2)
    _retak_besar(m, T, C_MATA, 1.0)
    lubang11(m, T, 1.0 + .22 * ease(0, .16, t))
    _guru(m, T, 1, 1)
    for d in (-1, 1):
        mata_raja(m, T, C_MATA + V(.78 * d, .42, .24), 1.0, .42, (0, 0), roll(.30 * d))
    if t > .02:
        u = ease(0, .30, t)
        q = C_MATA + V(.10 * u, -.25 - .1 * u, lerp(-.6, 4.7, u ** .8) + .35 * max(0, t - .3))
        a = C_MATA + V(0, -.35, -.5)
        m.rod(a, q, .42, CAT, ARANG, 13)
        m.rod(a, q, .49, 3, 0, 13)
        for i in range(6):
            w = 2 * pi * i / 6
            m.rod(lerp(a, q, .15) + .43 * V(cos(w), sin(w), 0), lerp(a, q, .9) + .43 * V(cos(w + .8), sin(w + .8), 0), .03, PIJAR, 0, 5)
        jari_raja(m, q, V(0, .06, 1), V(0, -1, .06), 2.6, 0, lerp(.02, .42, ease(.35, .8, t)), 1)
        serpih(m, C_MATA, t, 22, 9.5, 31, .30, 27, .2, (0, 0, 3.0))
        serpih(m, C_MATA, t, 16, 8.0, 32, .20, 4, .2, (0, 0, 2.0))


@di_efek
def e_cakar11_(T, eye):
    return X.pukulan(C_MATA + V(0, 0, .5), T - TC, 2.6, X.API_, None, 90, benih=6, kilat=.2, laju=1.8)


def tamat11_(m, T):
    """Gelap. Dua mata masih menatap sebentar."""
    suasana(m, T, GL10, 0.0, 0.0)
    q = roundmesh(25, 13)
    m.add(m.eye + 30 * q, PIJAR, 9, -q, q)
    u = ease(113.95, 114.10, T) * (1 - ease(114.75, 114.88, T))
    for d in (-1, 1):
        mata_raja(m, T, GL10 + V(1.05 * d, .9, 0), u, .62, (0, 0), roll(.30 * d))


SERU = _ikut(lambda t: V(0, 0, 9.0 - 1.25 * t), (0, (3.5, 3.6, 25), (0, 5.0, 6), 60, 3), (1.4, (2.6, 9.5, 28), (0, 4.0, 0), 60, 1), (3.2, (.8, 25, 37), (0, 1.0, -14), 60, 0), (5.16, (0, 38, 42), (0, 1.0, -20), 60, -1))
def _B(t0, a, b, h=(1.35, 1.6), f=(52, 50), y=2.35, w=2):
    return _ikut(lambda t: V(0, 0, 4.4 - 1.5 * (t - t0)), (t0, (a[0], h[0], a[1]), (0, y, .8), f[0], w), (t0 + .7, tuple(lerp(V(a[0], h[0], a[1]), V(b[0], h[1], b[1]), .58)), (0, y, .8), lerp(f[0], f[1], .6), 0), (t0 + 1.4, (b[0], h[1], b[1]), (0, y, .8), f[1], -w))
S1 = (
    bidik("cuplikan11_", di(GL10, (0, (0, .9, 8.4), (0, .9, 0), 46, 0), (2, (0, .9, 8.3), (0, .9, 0), 46, 0), (4.1, (0, .9, 8.2), (0, .9, 0), 46, 0)), "segel10", tuple(GL10), 12, .06),
    bidik("seru11_", lembut(SERU), "lawan11", (0, 0, 2), 80, .03),
    bidik("sam11_", _B(5.1, (-3.2, -5.2), (-1.4, -4.2)), "balik11", (0, 0, 4), 26, .05),
    bidik("nin11_", _B(6.2, (3.4, -5.0), (1.6, -4.2)), "balik11_", (0, 0, 4), 26, .05),
    bidik("biksu11_", _B(7.2, (-.6, -5.6), (-1.6, -4.2), (3.4, 2.4), (52, 50)), "balik11", (0, 0, 4), 26, .05),
    bidik("elf11_", _B(8.4, (3.8, -4.4), (2.0, -4.6), (1.3, 1.9)), "balik11_", (0, 0, 4), 26, .05),
    bidik("dwarf11_", _B(9.65, (-2.6, -4.6), (-.8, -4.4), (.8, 1.1), (54, 52), 1.7), "balik11", (0, 0, 4), 26, .05),
    bidik("valk11_", di(MP, (10.85, (-3.6, 2.0, -5.0), (0, 5.2, 5), 60, 6), (11.5, (-2.8, 2.0, -7.6), (0, 5.4, 1.6), 60, 1), (12.25, (-1.4, 2.1, -10.6), (0, 5.4, -2.6), 60, -4)), "balik11", (0, 3, 2), 34, .05),
    bidik("binatang11_", _B(12.2, (2.2, -7.0), (.2, -6.6), (1.2, 1.7), (58, 56), 2.6), "balik11_", (0, 0, 4), 28, .05),
)
S2 = (
    bidik("tunggu11_", di(MP, (14.4, (.6, 2.0, 8.2), (0, 2.5, -8), 58, 2), (15.3, (.3, 2.5, 8.9), (0, 2.6, -10), 58, 0), (16.2, (0, 3.2, 9.8), (0, 2.8, -14), 58, -1)), "lawan11", (0, 0, -6), 40, .05),
    bidik("sejuta11_", lembut(di(MP, (16.15, (1.0, 1.6, -8.0), (-.6, 2.4, -14), 60, 4), (17.1, (.6, 4.2, -6.0), (0, 2.0, -20), 60, 2), (18.0, (.2, 12, -1.5), (0, 3.0, -30), 60, 0), (18.9, (0, 20, 4), (0, 6.0, -44), 60, -1))), "lawan11_", (0, 0, -22), 60, .04),
    bidik("ren11_", lembut(di(RN11, (18.85, (.9, 1.9, -3.0), (0, 2.25, 0), 44, 3), (20.3, (.4, 1.9, -2.7), (0, 2.3, 0), 44, 1), (21.4, (.0, 1.7, -3.2), (0, 2.5, 0), 48, 0), (22.0, (-.3, 1.2, -4.6), (0, 3.0, 0), 56, -2), (22.5, (-.4, 1.1, -5.0), (0, 3.1, 0), 57, -2))), "balik11", (0, 0, 3), 26, .06),
    bidik("serbu11_", _ikut(lambda t: V(0, 0, 3.0 - 7.2 * (t - 22.45)), (22.45, (1.6, 1.1, -8.2), (0, 2.5, 3), 62, -4), (23.0, (.9, 1.2, -7.4), (0, 2.5, 3), 62, 0), (23.4, (.2, 1.3, -6.9), (0, 2.5, 3), 62, 3)), "balik11", (0, 0, 0), 40, .05),
    bidik("bentrok11_", di(MP, (23.35, (24, 7.4, 2.0), (2, 1.2, -1.2), 60, -4), (23.9, (22, 7.0, .8), (2, 1.4, -1.8), 60, 0), (24.42, (20.6, 7.2, 0), (2, 1.6, -2.4), 60, 3)), "lawan11_", (0, 0, -1), 36, .05),
)
S3 = (
    bidik("sigrid11_", di(MP, (24.36, (3.6, 1.0, -14.0), (.6, 13.5, 4), 62, 6), (25.1, (3.2, 1.0, -13.4), (.3, 8.6, -1), 62, 2), (TSG, (2.8, 1.2, -12.8), (0, 2.6, -5.0), 62, -2), (26.98, (1.9, 1.6, -13.2), (0, 2.6, -5.4), 60, -4)), "balik11_", (0, 0, -6), 26, .05),
    bidik("bruna11_", lembut(di(MP, (26.92, (-3.6, 1.8, 2.8), (.2, 3.4, -6.5), 58, 4), (27.6, (-3.9, 1.8, 2.4), (.2, 2.6, -7.6), 58, 1), (28.3, (-3.6, 3.4, 1.8), (-.4, 1.9, -11), 58, -1), (29.44, (-3.0, 5.6, 2.0), (-.6, .8, -14), 58, -3))), "lawan11", (0, 0, -12), 40, .05),
    bidik("raiga11_", lembut(_ikut(lambda t: V(0, 0, _zr(t)), (29.38, (2.0, 1.5, -7.0), (0, 2.3, 0), 56, -4), (30.4, (1.0, 1.7, -7.4), (0, 2.3, 0), 58, 0), (31.4, (-.8, 2.9, -8.4), (0, 2.0, 1), 60, 2), (32.68, (-2.2, 5.4, -9.4), (0, 1.6, 2), 60, 4))), "balik11", (0, 0, -8), 34, .05),
    bidik("jalan11_", lembut(_ikut(lambda t: V(0, 0, _zj(t)), (32.62, (2.6, 1.6, -5.6), (0, 2.3, .5), 58, -4), (33.7, (5.4, 3.6, -1.4), (0, 1.9, -1.2), 58, -1), (35.0, (3.6, 6.8, 7.2), (0, 1.4, -5), 60, 1), (36.3, (.4, 9.6, 11.0), (0, 1.0, -11), 60, 0), (37.72, (0, 7.0, 10.0), (0, 2.6, -13), 60, 0))), "lawan11_", (0, 0, -14), 46, .04),
    bidik("wrath11_", lembut(di(MP, (37.66, (.5, 1.5, -10.4), (0, 4.0, -30), 58, 3), (39.2, (.2, 1.4, -12.0), (0, 6.8, -32), 59, 1), (41.08, (0, 1.4, -13.4), (0, 8.2, -33), 60, -1))), "lawan11", (0, 0, -24), 50, .04),
)
S4 = (
    bidik("benci11_", lembut(di(OW, (41.02, (2.5, 6.0, 17), (.4, 12.8, 0), 56, 4), (42.0, (2.9, 6.0, 17), (.2, 13.0, 0), 56, 0), (42.72, (2.8, 6.0, 17.6), (.1, 13.2, 0), 57, -2))), "lawan11", tuple(OW), 40, .04),
    bidik("pukul11_", lembut(di(OW, (42.66, (-10.5, 2.2, 21), (0, 11.0, 0), 60, -5), (43.6, (-9.4, 2.2, 22), (0, 11.5, 0), 60, -1), (44.36, (-8.4, 2.2, 23), (0, 12.0, 0), 60, 2))), "lawan11", tuple(OW), 44, .04),
    bidik("besar11_", lembut(di(OW, (44.3, (4.0, 8.0, 20), (0, 14.5, 0), 54, 3), (45.2, (3.0, 8.4, 21.5), (0, 16.5, 0), 56, 0), (46.32, (1.5, 9.0, 24), (0, 18.5, 0), 58, -3))), "lawan11_", tuple(OW), 44, .04),
    bidik("tumbuh11_", lembut(di(MP, (46.26, (13, 2.6, 6), (0, 16, -34), 62, 5), (48.0, (15, 2.8, 14), (0, 22, -36), 62, 2), (49.8, (13, 3.4, 34), (0, 32, -40), 62, 0), (51.78, (11, 4.0, 52), (0, 40, -46), 62, -2))), "lawan11", (0, 0, -20), 80, .03),
)
SHOTS = S1 + S2 + S3 + S4
S5 = (
    bidik("sorrel11_", lembut(di(SP, (51.72, (-1.9, 2.0, -5.0), (-.45, 2.1, 0), 46, -3), (52.9, (-1.4, 2.1, -4.5), (-.42, 2.15, 0), 45, -1), (54.3, (-.4, 2.15, -3.9), (-.14, 2.2, 0), 44, 0), (55.95, (.3, 2.15, -3.5), (.0, 2.25, 0), 42, 2))), "balik11", tuple(SP), 20, .07),
    bidik("bidik11_", lembut(di(SP, (55.9, (-2.7, 1.5, -4.2), (0, 2.3, -.2), 50, -3), (56.8, (-2.5, 1.6, -3.6), (-.1, 2.5, -.3), 48, 0), (57.75, (-2.2, 1.9, -3.0), (-.1, 2.6, -.3), 45, 2))), "balik11", tuple(SP), 20, .07),
    bidik("lepas11_", lembut(di(SP, (57.7, (1.7, 1.2, 5.0), (-.1, 8.4, -12), 64, 3), (58.6, (1.4, 1.2, 4.4), (-.1, 9.0, -12), 64, 0), (59.34, (1.2, 1.3, 4.8), (0, 9.4, -12), 64, -2))), "lawan11", (0, 0, 22), 40, .04),
    bidik("terbang11_", _ikut(lambda t: _panah11(t)[0], (59.3, (1.7, -.7, 5.6), (0, .5, -4), 62, -6), (59.9, (1.3, -.3, 6.4), (0, .5, -4), 64, 0), (60.32, (.8, .2, 7.6), (0, .4, -4), 66, 6)), "lawan11", (0, 0, -20), 70, .04),
    bidik("tembus11_", lembut(di(DADA, (60.28, (15, -9, 33), (0, 3.0, 0), 58, 5), (60.95, (12, -7, 31), (0, 3.4, 0), 57, 1), (61.98, (7, -4, 29), (0, 5.0, 0), 56, -3))), "lawan11", tuple(DADA), 60, .04),
    bidik("jatuh11_", lembut(di(MP, (61.93, (8, 2.4, 44), (4, 33, -36), 64, -3), (62.7, (14, 3.4, 54), (18, 28, -36), 65, 0), (63.4, (24, 5.4, 66), (32, 20, -36), 66, 2), (64.36, (32, 7.6, 74), (43, 15, -36), 66, 1))), "lawan11", (20, 0, 0), 100, .03),
    bidik("mati11_", lembut(di(MP, (64.32, (104, 44, 24), (66, 13, -33), 58, 3), (66.0, (105, 41, 28), (66, 13, -33), 57, 1), (67.96, (106, 36, 33), (67, 13, -33), 56, -1))), "fajar11", (74, 0, -16), 80, .03),
    bidik("sorak11_", lembut(di(MP, (67.92, (.5, 1.2, -4.6), (0, 2.5, 1), 58, -4), (69.0, (-.4, 1.8, -6.0), (0, 2.6, 1), 59, 0), (70.42, (-1.2, 3.6, -9.0), (0, 2.6, 2), 60, 3))), "balik11", (0, 0, 2), 32, .05),
)
S6 = (
    bidik("tepuk11_", lembut(di(BLK, (70.38, (-4.6, 2.5, -1.4), (.5, 1.75, 1.0), 54, -3), (71.5, (-4.7, 2.4, 1.6), (.2, 1.85, .4), 52, 0), (72.86, (-3.1, 2.3, 4.4), (0, 1.95, .2), 50, 3))), "gelap11", tuple(BLK), 18, .05),
    bidik("indah11_", lembut(di(BLK, (72.82, (1.5, 2.0, 5.2), (0, 2.35, 0), 45, 3), (74.6, (.9, 2.1, 4.5), (0, 2.4, 0), 44, 0), (76.95, (.2, 2.2, 3.8), (.05, 2.45, 0), 43, -2))), "gelap11", tuple(BLK), 14, .07),
    bidik("satu_apa11_", di(CK, (76.9, (-.9, 1.9, -3.6), (-.2, 2.3, 0), 46, -3), (77.6, (-.6, 1.95, -3.2), (-.15, 2.35, 0), 45, 0), (78.4, (-.3, 2.0, -2.9), (-.1, 2.35, 0), 45, 2)), "balik11", tuple(CK), 22, .07),
    bidik("tanya11_", lembut(di(BLK, (78.36, (-2.9, 1.2, 6.8), (0, 2.6, 0), 50, -4), (79.7, (-1.9, 1.1, 6.6), (0, 2.6, 0), 51, 0), (81.1, (-.8, 1.0, 6.8), (0, 3.0, 0), 53, 3))), "gelap11", tuple(BLK), 16, .06),
    bidik("kepingan11_", lembut(di(MP, (81.06, (0, 5, 14), (0, 27, -80), 64, -2), (82.5, (0, 7, 7), (0, 34, -80), 64, 0), (84.32, (0, 10, -2), (0, 40, -84), 64, 2))), "gelap11", (0, 0, -40), 90, .03),
    bidik("sembuh11_", lembut(di(RJ, (84.28, (-12, 50, 104), (0, 64, 0), 58, 4), (85.5, (-5, 52, 96), (0, 66, 0), 57, 0), (87.06, (4, 54, 86), (0, 69, 0), 56, -3))), "gelap11", tuple(RJ), 120, .03),
    bidik("bangun11_", lembut(di(MP, (87.02, (27, 13, 17), (47, 15, -30), 62, 4), (88.0, (28, 12, 15), (46, 20, -28), 62, 1), (88.86, (29.4, 11, 13), (39, 26, -20), 64, -2))), "lawan11", (33, 0, -8), 50, .04),
)
S7 = (
    bidik("buka11_", lembut(di(RJ, (88.82, (-4, 62, 74), (0, 82, 0), 56, -3), (89.6, (-2, 66, 66), (0, 84, 0), 55, 0), (90.68, (1, 70, 56), (0, 85, 0), 54, 2))), "gelap11", tuple(RJ), 120, .03),
    bidik("lin11_", lembut(di(CL, (90.64, (.9, 2.0, -4.1), (.1, 2.15, 0), 46, -3), (91.9, (.4, 2.05, -3.6), (.05, 2.2, 0), 45, 0), (93.24, (0, 2.1, -3.2), (0, 2.2, 0), 45, 2))), "balik11", tuple(CL), 20, .07),
    bidik("bebaskan11_", lembut(di(BLK, (93.2, (-1.6, 1.8, 6.0), (0, 2.3, .9), 46, 3), (94.6, (-.8, 1.9, 5.3), (0, 2.35, .9), 45, 0), (95.94, (0, 2.0, 4.8), (0, 2.35, .9), 44, -2))), "gelap11", tuple(BLK), 14, .07),
    bidik("enam11_", lembut(di(MP, (95.9, (-1.6, 1.0, -11.0), (0, 4.0, -24), 60, -3), (97.4, (-.6, 1.0, -9.4), (0, 3.6, -22), 60, 0), (98.98, (.3, 1.1, -7.2), (0, 3.0, -18), 60, 2))), "lawan11", (0, 0, -18), 34, .05),
    bidik("kepung11_", lembut(di(RK, (98.94, (2.0, 4.2, 6.6), (0, 1.8, 0), 60, 4), (99.9, (4.4, 12, 9.0), (0, .8, 0), 60, 2), (101.0, (3.6, 24, 11), (0, 0, 0), 60, 0), (102.14, (0, 38, 12), (0, 0, 0), 60, -3))), "gelap11", tuple(RK), 50, .04),
    bidik("takut11_", lembut(busur((102.1, RK, 205, 6.9, 2.4, RK + V(0, 2.0, 0), 52, 3), (103.4, RK, 176, 6.7, 2.1, RK + V(0, 1.95, 0), 52, 1), (105.46, RK, 140, 6.4, 1.8, RK + V(0, 2.0, 0), 52, -2)), 3), "balik11", tuple(RK), 26, .06),
)
S8 = (
    bidik("jauh11_", lembut(di(BT5, (105.42, (7.5, 7.0, 17), (-1.0, 4.2, 0), 58, 3), (106.6, (4.2, 4.2, 12.6), (-.6, 3.8, 1.0), 55, 1), (107.9, (1.6, 3.0, 10.6), (-.3, 3.6, 1.4), 52, 0), (109.24, (.9, 2.9, 10.0), (-.3, 3.7, 1.4), 51, -1))), "segel10", tuple(BT5 + V(0, 0, 2)), 22, .07),
    bidik("mata11_", lembut(di(BT5, (109.2, (-1.2, 3.2, 9.8), (-.2, 3.8, 1.4), 50, -2), (110.4, (-.6, 3.6, 8.2), (0, 3.95, 1.8), 48, 0), (112.64, (.1, 3.95, 6.4), (0, 4.0, 2.0), 46, 3))), "segel10", tuple(BT5 + V(0, 0, 2)), 16, .08),
    bidik("cakar11_", di(BT5, (112.6, (.2, 4.1, 11.0), (0, 4.0, 2.0), 52, 0), (113.1, (.1, 4.1, 10.6), (0, 4.1, 2.0), 56, -2), (113.66, (0, 4.1, 10.9), (0, 4.2, 2.0), 58, 2)), "segel10", tuple(BT5 + V(0, 3, 3)), 16, .07),
    bidik("tamat11_", di(GL10, (113.62, (0, .9, 8.4), (0, .9, 0), 46, 0), (114.6, (0, .9, 7.8), (0, .9, 0), 46, 0), (115.95, (0, .9, 7.4), (0, .9, 0), 46, 0)), "segel10", tuple(GL10), 12, .06),
)
SHOTS = S1 + S2 + S3 + S4 + S5 + S6 + S7 + S8


ISI = {s.name: globals()[s.name] for s in SHOTS}


def animate(m, t):
    ISI[m.shot](m, waktu(m.shot, t - GESER[m.shot]))


_BATAS = sorted((s.start if hasattr(s, "start") else s[1], s.name) for s in SHOTS)


def _efek(t, eye):
    n = [b for a, b in _BATAS if a <= max(t, 0) + 1e-6][-1]                    # sampel kabur gerak gambar pertama bisa jatuh sebelum detik 0
    t = max(t, 0)
    return EFEK[n](waktu(n, t - GESER[n]), eye) if n in EFEK else []


X.pasang(_efek)
CUES = [(0.45, "crack"), (2.86, "thump"), (26.03, "thump"), (27.89, "thump"), (29.65, "thump"), (31.65, "thump"), (34.05, "thump"), (34.83, "thump"), (35.45, "thump"), (37.13, "thump"), (37.83, "thump"), (38.53, "thump"), (39.23, "thump"), (39.93, "thump"), (41.78, "thump"), (43.08, "thump"), (46.01, "thump"), (47.45, "thump"), (48.98, "thump"), (49.65, "thump"), (50.7, "thump"), (51.63, "thump"), (52.7, "thump"), (53.63, "thump"), (54.63, "thump"), (63.15, "pass"), (67.33, "crack"), (67.33, "thump"), (88.7, "thump"), (89.1, "thump"), (89.5, "thump"), (90.35, "thump"), (91.53, "thump"), (93.81, "thump"), (112.59, "crack"), (112.59, "thump"), (115.15, "thump"), (116.65, "crack"), (116.65, "thump")]   # ski, wind, rumble tidak dipakai (desis)


scene = Scene(length=119.93, fps=30, music=0.0, audio_start=0, shots=SHOTS, world=dunia, animate=animate, cast=tuple(K_.SPEC[k] for k in ("ren", "kaito", "guru", "lin")), shader=(Path(__file__).resolve().parent / "salju.glsl").read_text(encoding="utf-8"), cues=CUES)
