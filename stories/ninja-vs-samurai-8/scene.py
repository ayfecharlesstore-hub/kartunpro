"""The Last War Between Ninja and Samurai (Part 8): kota dwarf yang dikuasai emas. Ren, Kaito, Lin, Sorrel, dan Nib melawan Greed dan raksasa koinnya, sampai Bruna meruntuhkan harta ayahnya. Cerita fiksi, serius.
Tempat: gerbang gunung (-1500,0,-1000), jalan raya kota bawah tanah (0), ruang harta (1500), tambang (3000), bengkel tempa (-3000)."""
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
PANGKAS = {}
LAMBAT = {}
GESER, _jalan = {}, [0.0]


def bidik(nama, kunci, cahaya="noon", pusat=(0, 0, 0), lebar=30, sd=0.22, fast=(), rush=()):
    _jalan[0] = round(_jalan[0] + PANGKAS.get(nama, 0.0), 3)                   # adegan ditulis dengan detik lama, tayang bergeser
    g = GESER[nama] = _jalan[0]
    kunci = [(k_[0] + g, *k_[1:]) for k_ in kunci]
    fast, rush = [tuple((a + g, b + g) for a, b in x) for x in (fast, rush)]
    k = [np.r_[t, e, q, f, (b[0] if b else 0.0)] for t, e, q, f, *b in kunci]
    if len(k) == 3:                                                            # tiga kunci = satu lengkung mulus
        t = np.array([x[0] for x in k])
        p = np.polyfit(t - t[0], np.array(k), 2)
        d = (t[-1] - t[0]) / 4
        k = [np.polyval(p, d * j) for j in range(-3, 8)]
    for i, j, d in ((0, 1, -0.9), (-1, -2, 0.9)) if len(kunci) != 3 else ():
        laju = (k[j] - k[i]) / (k[j][0] - k[i][0])
        k.insert(0 if i == 0 else len(k), k[i] + laju * d)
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
        i, j = dict(pinggul=(0, 3), condong=(3, 5), puntir=(5, 6), kiri=(12, 15), kanan=(15, 18), arah=(18, 21))[a]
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


def batu5(m, T, c, s=1.0, retak_=0.0, bara_=0.0, nyala_=.5):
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
            m.rod(P(*a, z_(*a) + .05), P(*b, z_(*b) + .05), .048 * s, PIJAR, 0, 6)
    if bara_ > .02:                                                            # napas merah di sela lingkaran
        for j in range(13):
            a = 2 * pi * j / 13
            m.ball(P(1.36 * sin(a), 3.1 + 1.36 * cos(a), 1.78), .10 * bara_ * s, PIJAR, 0, n=7, m=5)
        cincin(m, P(0, 3.1, 1.78), 1.36 * s, .085 * bara_ * s, tilt(pi / 2 - .10), 0)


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
    m.add(q[:, ::-1], HITAM, 0, -n, None, False)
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


def gunung_pintu(m, s=1.12):
    _gunung_emas_cetak().taruh(m, (GG + V(0, -.1, -1.2))[None], np.array([0.0]), s)


# ---- seribu tahun gerbang itu tidak pernah terbuka
BATU8 = ((-.20, -5.6, 21.5), (.62, 6.5, 14.0), (1.45, -3.5, 27.0), (2.45, 7.5, 24.0), (3.25, -6.0, 13.0))   # (detik kena, x, y)
RAM8 = (1.02, 2.12, 3.20, 4.28)


def _maju_ram(T):
    """0 = kepala balok menyentuh pintu; positif = mundur."""
    q = min((x for x in RAM8 if x >= T - .02), default=RAM8[-1] + 1.1)
    u = 1 - (q - T) / 1.08
    return 6.0 * (1 - u ** 3.2) if u < .97 else 0.0 if u > .985 else .25


def kepung8_(m, T):
    """Pasukan demi pasukan menghantam gerbang itu. Tidak pernah terbuka."""
    k = max([0.0] + [np.exp(-7 * (T - q)) for q in RAM8 if T >= q] + [.8 * np.exp(-6 * (T - q[0])) for q in BATU8 if T >= q[0]])
    malam8_(m, T, GG + V(0, 10, 6), .05 + .16 * k, 4)
    daun_pintu(m, T, 0.0, .10 * k * sin(60 * T))
    r = np.random.default_rng(4).random((4, 230))
    x, z = 62 * (r[0] - .5), 22 + 40 * r[1] ** .9
    ok = np.abs(x) > 3.6
    p = np.stack((x, 0 * x, z), 1)[ok]
    tg = lambda z_: np.clip(-(z_ - 8.0) * .228, -5.8, 0)                       # pasukan berdiri di tangga dan halaman
    p[:, 1] = tg(p[:, 2])
    bala(m, "orc", GG + p, pi, "sorak", T, 5, 1.25, 19.0, 7.5)
    b = _maju_ram(T)
    e = GG + V(0, 2.9, 2.9 + b)
    m.rod(e + V(0, 0, 1.2), e + V(0, -.6, 17), 1.05, CAT, COKELAT, 13)
    m.rod(e + V(0, 0, 1.2), e + V(0, -.6, 17), 1.17, 3, 0, 13)
    putar(m, e, [.02, .75, 1.35, 1.25, .02], [0, .12, .8, 1.9, 1.92], CAT, BESI, tilt(pi / 2), 1, .08, 17)
    for d in (-1, 1):
        tanduk(m, e + V(.8 * d, .7, 1.2), unit(V(.8 * d, .7, -.5)), V(0, .3, -.5), 2.2, .34, KREM, 7, 8, .05)
    for i in range(6):
        for d in (-1, 1):
            o = e + V(2.1 * d, 0, 2.6 + 2.5 * i)
            o = V(o[0], GG[1] + tg(o[2] - GG[2]) if o[2] - GG[2] > 8 else GG[1], o[2])
            if not dekat_(m, o, 3.0):
                w, rig = pose(cuplik("Sprint_Loop" if b > .3 else "Push_Loop", 1.1 * T + .11 * i))
                w = w.copy()
                w[12:15], w[15:18] = V(-.3 - .3 * d, 2.1, .45), V(.3 - .3 * d, 2.1, .45)
                sosok(m, T, "orc", o, pi, w, 1.22, 0, 0, 0, dict(_rig=rig, rupa=i, buka=.8, mata=1.0))
    for i, (q, x, y) in enumerate(BATU8):                                      # batu api dari pelontar
        u = (T - q + 1.25) / 1.25
        A, B = GG + V(1.7 * x + 9 * (-1) ** i, 2, 74), GG + V(x, y, 2.6)
        if 0 < u < 1:
            c = lerp(A, B, u) + V(0, 17 * 4 * u * (1 - u) * .6, 0)
            if np.linalg.norm(c - m.eye) > 5:
                bola(m, c, V(1.3, 1.15, 1.25), CAT, rot(5 * T) @ tilt(4 * T), .10, ARANG, 9, 7)
                for j in range(7):
                    nyala(m, c - .35 * j * unit(B - A + V(0, 20 * (1 - 2 * u), 0)) * 1.6, 2.5 - .26 * j, T, j + i, condong=tuple(-1.2 * unit(B - A)), warna=0)
        serpih(m, B, T - q, 26, 13, i, .75, ARANG, GG[1], (0, .2, 1.0)) if 0 < T - q < 1.7 else None
    for i in range(9):                                                         # obor
        c = GG + V(-28 + 7 * i, -5.6, 36 + 3 * (i % 3))
        if not dekat_(m, c, 5, 4):
            obor(m, c, T, 1.7, i)
    abu_api(m, T, GG + V(0, -5, 24), 26, 70, 0, 1.6, 26, .3, 11)


@di_efek
def e_kepung8_(T, eye):
    d = []
    for i, q in enumerate(RAM8):
        d += X.pukulan(GG + V(0, 3, 3.0), T - q, 5.5, X.API_, GG[1], 60, arah=(0, .3, 1), benih=i, kilat=.35, laju=1.8) + X.dinding_kejut(GG + V(0, .1, 5), T - q, X.API_, 13, 2.6, .6, i)
    for i, (q, x, y) in enumerate(BATU8):
        d += X.ledakan_(GG + V(x, y, 3.6), T - q, 6.4 if i == 0 else 4.4, T, True, i, True, .25)
    return d


# ---- malam ini terbuka lebar
def buka8_(m, T):
    """Malam ini gerbang itu terbuka, dan cahaya emas tumpah keluar."""
    malam8_(m, T, GG + V(0, 8, 14), .20 + .02 * sin(2 * T), 2)
    daun_pintu(m, T, .30 + .70 * ease(4.5, 6.1, T))
    gunung_pintu(m)
    z = 41 - 2.3 * (T - 4.6)
    for i, (n, x, dz) in enumerate((("ren", -1.9, 0), ("kaito", 1.9, .3), ("lin", .1, 1.4), ("sorrel", 3.7, 1.9), ("nib", -3.2, 1.9))):
        orang(m, T, n, GN + V(x, 0, GG[2] - GN[2] + z + dz), pi, "Walk_Loop", 1.15 * T + .3 * i, dict(marah=.3), sela=2.4)
    for d in (-1, 1):                                                          # penjaga tersenyum di kedua sisi tangga
        for i in range(5):
            o = GG + V((12.6 + .6 * i) * d, -.2 - .5 * (2.4 * i), 10 + 5.0 * i)
            if dekat_(m, o, 3):
                continue
            v = napas(_ubah("tegak", kiri=(-.55, .95, .1), kanan=(.75, 2.2 + .12 * sin(5 * T + i), .25)), T, .6, i)
            sosok(m, T, "dwarf", o, -d * (pi / 2 - .75), v, 1.25, 0, 0, 0, dict(rupa=i + (d > 0) * 2, emas=.9, senyum=1.0, marah=0))
    debu_emas(m, T, GG + V(0, -3, 22), 12, 70, 14, 5, .12, .13)
    for i in range(6):
        c = GG + V((-1) ** i * (15 + 2 * (i // 2)), -5.7, 34 + 4 * (i // 2))
        if not dekat_(m, c, 5, 3):
            obor(m, c, T, 1.3, i)


@di_efek
def e_buka8_(T, eye):
    k = ease(4.5, 6.0, T)
    return X.suar_diam(GG + V(0, 14, 4), 34, X.EMAS_, .10 + .10 * k) + X.debu_(GG + V(-9, -.5, 12), T - 4.7, 4, T, 1) + X.debu_(GG + V(9, -.5, 12), T - 4.7, 4, T, 2)


# ---- semua orang tersenyum
_BR8 = [(d * (2.75 + .30 * (i % 2)), 14.0 - 1.45 * i, d) for i in range(26) for d in (-1, 1)]


def _barisan_senyum(m, T, mata=0.0, sela=1.9, toleh=None, dari=0, z0=0.0, buka_=.0):
    """Dwarf berjajar di kedua sisi jalan, semuanya tersenyum sama persis."""
    P = np.array([(x, 0, z + z0) for x, z, _ in _BR8])
    d_ = np.linalg.norm(KT + P + V(0, 1.4, 0) - m.eye, axis=1)
    for i, (x, z, d) in enumerate(_BR8):
        o = KT + V(x, 0, z + z0)
        if d_[i] > 15 or d_[i] < sela:
            continue
        y = -d * (pi / 2 - buka_)
        a = 0.0
        if toleh is not None:
            a = ke(o, toleh) - y
            a = float(np.clip((a + pi) % (2 * pi) - pi, -.95, .95))
        v = napas(_ubah("tegak", kiri=(-.50, 1.02, .22), kanan=(.50, 1.02, .22)), .7 * T, .5, i)
        sosok(m, T, "dwarf", o, y, v, .86 + .05 * sin(5 * i), 0, 0, 0, dict(rupa=(7 * i) % 12, senyum=1.0, marah=0, sedih=0, mata=1.12, toleh=a, emas=mata))
    j = d_ > 15
    bala(m, "dwarf", KT + P[j], np.array([-q[2] * pi / 2 for q in _BR8])[j], "diam", .6 * T, 7, .86, 0, 2, waras=mata < .5)
    q = np.random.default_rng(6).random((3, 70))                               # penduduk lain di belakang barisan
    p = np.stack((np.where(q[0] > .5, 1, -1) * (4.6 + 3.2 * q[1]), 0 * q[0], 16 - 62 * q[2] + z0), 1)
    bala(m, "dwarf", KT + p, -np.sign(p[:, 0]) * pi / 2, "diam", .6 * T, 9, .86, 0, 4, waras=mata < .5)


def senyum8_(m, T):
    """Dan semua orang di dalam tersenyum."""
    malam8_(m, T, KT + V(0, 5, -4), .05, 2)
    z = 9.0 - 1.9 * (T - 7.7)
    _barisan_senyum(m, T, 0.0, 1.7, m.eye * V(1, 0, 1), buka_=.62)             # mata mereka mengikuti para tamu
    debu_emas(m, T, KT + V(0, .5, z - 4), 7, 40, 7, 6)


SB8 = KT + V(0, 0, -2.0)


def sambut8_(m, T):
    """Selamat datang, sahabat!"""
    malam8_(m, T, SB8 + V(0, 3, 3), .06, 2)
    _barisan_senyum(m, T, 0.0, 1.9, SB8 + V(0, 0, 5), 0, -4.0)
    b = bicara(T) if T < 11.95 else 0
    g = ease(10.35, 10.75, T) * (1 - .35 * ease(12.0, 12.6, T))
    v = napas(lerp(_ubah("tegak", kiri=(-.50, 1.02, .22), kanan=(.50, 1.02, .22)), _ubah("tegak", condong=(-.12, 0), kiri=(-1.05, 1.62, .52), kanan=(1.05, 1.62, .52)), g), T, .9)
    sosok(m, T, "dwarf", SB8, 0, v, .95, 0, 0, 0, dict(rupa=0, rambut=UBAN, senyum=1.0, marah=0, mata=1.15, buka=b, tunduk=-.06, emas=0))
    for d in (-1, 1):
        w = napas(_ubah("tegak", kiri=(-.50, 1.02, .22), kanan=(.50, 1.02, .22)), T, .6, d)
        sosok(m, T, "dwarf", SB8 + V(1.75 * d, 0, -.9), -.16 * d, w, .88, 0, 0, 0, dict(rupa=5 + d, senyum=1.0, marah=0, mata=1.12, tunduk=-.05, buka=.6 * b))
    debu_emas(m, T, SB8 + V(0, .5, 1), 5, 30, 5, 8)


def mata8_(m, T):
    """Tetapi di setiap mata, sesuatu berwarna emas menyala."""
    malam8_(m, T, SB8 + V(0, 2.5, 3), .05 + .10 * ease(14.2, 15.4, T), 2)
    k = ease(14.15, 14.9, T)
    _barisan_senyum(m, T, k, 1.9, SB8 + V(0, 0, 5), 0, -4.0)
    v = napas(_ubah("tegak", kiri=(-.62, 1.20, .40), kanan=(.62, 1.20, .40)), .8 * T, .5)
    sosok(m, T, "dwarf", SB8, 0, v, .95, 0, 0, 0, dict(rupa=0, rambut=UBAN, senyum=1.0, marah=.0, mata=1.15, tunduk=-.05 + .10 * k, emas=k))
    for d in (-1, 1):
        w = napas(_ubah("tegak", kiri=(-.50, 1.02, .22), kanan=(.50, 1.02, .22)), T, .6, d)
        sosok(m, T, "dwarf", SB8 + V(1.75 * d, 0, -.9), -.16 * d, w, .88, 0, 0, 0, dict(rupa=5 + d, senyum=1.0, marah=0, mata=1.12, tunduk=-.05 + .10 * k, emas=ease(14.35 + .12 * d, 15.0, T)))
    debu_emas(m, T, SB8 + V(0, .5, 1), 5, 40, 5, 8)


@di_efek
def e_mata8_(T, eye):
    k = ease(14.2, 14.9, T)
    c = SB8 + .95 * V(0, 2.75, .62)
    d = []
    for s_ in (-1, 1):
        d += X.suar_diam(c + V(.18 * s_, 0, 0), .50, X.EMAS_, .10 * k)
    return d


# ---- lihat tangan mereka
NB8 = KT + V(-1.2, 0, -30.0)


def nib8_(m, T):
    """Nib menarik lengan baju Lin. Lihat tangan mereka."""
    malam8_(m, T, NB8 + V(.6, 2, 0), .05, 2)
    _barisan_senyum(m, T, 1.0, 2.2, None, 0, -30.0)
    b = bicara(T) if T > 18.6 else 0
    tr = ease(16.75, 17.1, T)
    ty = .10 * sin(16 * T) * denyut(17.0, 18.3, T)
    u = ease(17.9, 18.5, T)
    o = NB8 + V(.95, 0, 0)

    def v_(w):
        w[3] += .34 * u
        w[12:15] = lerp(w[12:15], V(-.56, 1.30 + ty, .45), tr)
        w[15:18], w[18:21] = V(.66, 1.42, .30), unit(V(.10, 1, .04))
        return w
    a = orang(m, T, "lin", o, -.75, "Idle_Loop", T, dict(marah=.10, sedih=.2, mata=1.1, toleh=.35 - .75 * ease(17.5, 17.9, T), tunduk=.12 + .22 * u, sihir=0), v=v_, sela=1.2)
    tk = o + 1.05 * (rot(-.75) @ V(-.56, 1.10 + ty, .42))
    n_ = NB8 + V(-.55, 0, .55)

    def w_(w):
        a_ = raih(w.copy(), n_, 1.05, .84, tk, "goblin", True, pose(cuplik("Idle_Loop", T))[1]["D"])[15:18]
        w[15:18] = lerp(w[15:18], a_, tr)
        w[12:15] = lerp(w[12:15], V(-.22, 1.95, .55), ease(18.3, 18.7, T))
        return w
    orang(m, T, "nib", n_, 1.05, "Idle_Loop", T, dict(buka=b, sedih=.75, mata=1.35, telinga=.55, senyum=-.5, toleh=-.25 + .55 * ease(18.3, 18.8, T), tunduk=-.22 * (1 - u) - .06), v=w_, sela=1.0)
    for i, (n, x, z) in enumerate((("ren", 2.1, -3.2), ("kaito", 3.6, -4.2), ("sorrel", -1.9, -3.8))):
        orang(m, T, n, NB8 + V(x, 0, z), pi, "Walk_Loop", T + i, dict(marah=.2))
    debu_emas(m, T, NB8, 5, 30, 5, 9)


# ---- tangan yang berdarah
GL8 = MT8 + V(0, 0, 3.0)


def _luka_tangan(m, T, c, s=1.0, benih=0):
    """Perban lusuh dan goresan merah di tangan yang terus menggali."""
    for i in range(4):
        w = 2 * pi * i / 4 + benih
        p = c + s * V(.17 * sin(w), .05 * cos(2 * w), .17 * cos(w))
        m.rod(p - s * V(0, .07, 0), p + s * V(.03, .08, 0), .024 * s, CAT, MERAH, 6)
    for i in range(3):
        y = -.10 + .09 * i
        q = [c + s * V(.205 * sin(w), y + .02 * sin(3 * w), .205 * cos(w)) for w in np.linspace(0, 2 * pi, 13)]
        for a, b in zip(q, q[1:]):
            m.rod(a, b, .030 * s, CAT, KREM if i != 1 else MERAHMUDA, 5)


def _penggali(m, T, o, yaw, i=0, s=.88, fase=0.0, r=None, sela=1.7, luka=True):
    if dekat_(m, o, sela, 1.2):
        return
    t = T + fase
    v, rig = pose(cuplik("TreeChopping_Loop", t))
    a = sosok(m, T, "dwarf", o, yaw, v, s, 0, 0, 1.0, dict(dict(_rig=rig, rupa=i, alat="beliung", emas=1.0, senyum=.95, marah=0, sedih=.25, mata=1.1, telanjang=1), **(r or {})))
    if luka:
        R = rot(yaw)
        for q, d in ((v[15:18], 1), (v[12:15], -1)):
            G = 1.0
            h = v[0:3] + rig["D"] @ V(.52 * d, .90, 0) + (q - (v[0:3] + rig["D"] @ V(.38 * d, .90, 0))) * G
            _luka_tangan(m, T, o + s * (R @ (h - V(0, 1.35, 0)) + V(0, 1.35, 0)), s, i)


@lru_cache(None)
def _letak_gali():
    q = np.random.default_rng(12).random((3, 210))
    p, y = [], []
    for i in range(210):
        if i < 118:
            a = -1.25 + 2.5 * q[0, i]
            R = 26 + 5 * q[1, i]
            p.append((R * sin(a), 0, 14 - (R + 5) * cos(a)))
            y.append(pi - a)
        elif i < 160:
            x = -23 + 46 * q[0, i]
            p.append((x, 7.2, -16.2 + .012 * x * x))
            y.append(pi)
        else:
            x = -20 + 40 * q[0, i]
            p.append((x, 14.2, -18.6 + .012 * x * x))
            y.append(pi)
    return np.array(p), np.array(y)


def gali8_(m, T):
    """Tangan mereka berdarah. Mereka menggali berminggu-minggu, dan tidak ada yang bisa berhenti."""
    malam8_(m, T, GL8 + V(0, 3, -4), .05, 2)
    _penggali(m, T, GL8, .35, 0, .95, .0, dict(rambut=UBAN), 1.0)
    batu = GL8 + V(.45, .0, 1.45)
    bola(m, batu + V(0, .35, 0), V(.95, .62, .75), CAT, rot(.4), .05, BATA, 11, 8)
    for i in range(6):
        bola(m, batu + V(.6 * sin(1.1 * i), .55 + .15 * sin(2 * i), .5 * cos(1.1 * i)), V(.20, .16, .18), CAT, rot(i), .03, KUNING, 7, 5)
    f = ((T / .97 + .42) % 1)                                                  # percik saat beliung kena
    for i in range(7):
        t = f * .97 * .9
        a = 2.1 * i + 3 * int(T / .97 + .42)
        p = batu + V(0, .8, .3) + V(1.7 * sin(a), 2.6 + .8 * cos(3 * a), 1.2 * cos(a)) * t - V(0, 5, 0) * t * t
        if t < .7 and p[1] > 0:
            bola(m, p, V(.06, .05, .06) * (1.2 - t), CAT, rot(9 * t), .01, KUNING if i % 2 else BATA, 6, 4)
    P, y = _letak_gali()
    bala(m, "dwarf", MT8 + P, y, "hantam", T, 3, .84, 11.0, 4.0)
    for i, (x, z, a) in enumerate(((-3.4, -3.0, 2.6), (3.6, -2.4, -2.7), (-6.4, 1.2, 2.2), (6.8, .6, -2.3), (1.4, -5.6, 3.1), (-1.9, -7.2, 3.4))):
        o = GL8 + V(x, 0, z)
        if i == 1:                                                             # satu orang roboh, lalu bangkit dan menggali lagi
            j = ease(23.0, 23.45, T) * (1 - ease(24.1, 24.7, T))
            v, rig = pose(campur(cuplik("TreeChopping_Loop", T + .3), cuplik("Fixing_Kneeling", 1.6), j))
            if not dekat_(m, o, 1.8, 1.2):
                sosok(m, T, "dwarf", o, a, v, .88, 0, 0, 1.0 if j < .3 else .5, dict(_rig=rig, rupa=1, alat="beliung", emas=1, senyum=.9, marah=0, sedih=.5, tunduk=.35 * j))
        else:
            _penggali(m, T, o, a, i + 2, .88, .37 * i, None, 2.0)
    debu_emas(m, T, GL8 + V(0, 0, -6), 12, 60, 12, 10, .08, .07)


@di_efek
def e_gali8_(T, eye):
    d = []
    for k in range(6):
        q = (k + 21 - .42 - .05) * .97
        d += X.pukulan(GL8 + V(.35, .85, 1.1), T - q, .45, X.EMAS_, 0, 12, benih=k, kilat=.15, lebar=.8)
    return d
# ############################################################ babak 2: ruang harta dan raksasa koin
PCK = LUB + V(0, Y_PG + 9.0, 0)                                                # puncak gunung emas (besar 1,25)
SR8 = PCK + V(0, .35, 1.0)                                                     # tempat Greed


def harta_(m, T, pusat, cahaya=.05, emas=1.25, t0=None, retak_=0.0, takhta=True, lantai=True, hancur=None, turun=0.0, miring=0.0, getar=0.0, debu_n=60):
    malam8_(m, T, pusat, cahaya, 2)
    if lantai:
        lantai_harta(m, T, t0, retak_)
    pilar_harta(m, T, hancur, retak_, turun, miring, emas, getar)
    if takhta:
        takhta_emas(m, LUB + V(0, Y_PG + 7.35 * emas - .55 - turun, 0))
    if debu_n:
        debu_emas(m, T, np.asarray(pusat, float) * V(1, 0, 1) + V(0, .5, 0), 13, debu_n, 11, 12, .07, .06)


def serakah(m, T, o, yaw=0.0, r=None, v=None, s=1.5):
    if dekat_(m, o, 1.6):
        return None
    return dosa5(m, T, SERAKAH, o, yaw, s, dict(dict(senyum=.8, buka=0), **(r or {})), v, .8)


_KR8 = np.random.default_rng(31).random((3, 150))
_ak, _rk = -2.35 + 4.7 * _KR8[0], 20.0 + 13 * _KR8[1]
KERUM8 = LUB + np.stack((_rk * np.sin(_ak), 0 * _ak, _rk * np.cos(_ak)), 1)


def penyembah(m, T, gerak="lutut", sela=3.0, lorong=0.0, waras=False, jumlah=150):
    p = KERUM8[:jumlah]
    ok = np.abs(p[:, 0] - TH[0]) > lorong
    bala(m, "dwarf", p[ok], hadap_ke(p[ok], LUB), gerak, T, 13, .84, 12.0, sela, waras=waras)


def harta8_(m, T):
    """Di bawah kota, di atas gunung emas, duduklah Greed."""
    harta_(m, T, LUB + V(0, 14, 8), .10)
    penyembah(m, T, "lutut", 3.5)
    v = _ubah("tegak", pinggul=(0, 1.0, 0), condong=(-.06, 0), kiri=(-1.0, 1.28, .52), kanan=(1.0, 1.28, .52))
    serakah(m, T, SR8 + V(0, -.25, -.55), 0, dict(tunduk=.16), v)
    for i in range(40):                                                        # koin mengalir turun dari gunung
        z = (.16 * T + i / 40) % 1
        a = 2.4 * i
        R = .8 + 10.4 * z
        p = LUB + V(R * sin(a), Y_PG + 9.25 * (1 - z ** 1.05) + .15, .85 * R * cos(a))
        koin(m, p, V(sin(9 * z + i), 1, cos(7 * z + i)), .26, None, 4)


@di_efek
def e_harta8_(T, eye):
    return X.suar_diam(LUB + V(0, 13, 3), 16, X.EMAS_, .10)


def serakah8_(m, T):
    """Aku tidak pernah menyerang mereka. Aku memberi mereka semua yang mereka mau."""
    harta_(m, T, SR8 + V(0, 2, 2), .06, debu_n=30)
    b = bicara(T) if 29.4 < T < 31.95 or 32.8 < T < 34.95 else 0
    g = ease(32.7, 33.4, T)
    h = ease(29.4, 29.9, T) * (1 - g)
    v = lerp(_ubah("tegak", pinggul=(0, 1.0, 0), kiri=(-1.0, 1.28, .52), kanan=(1.0, 1.28, .52)), _ubah("tegak", pinggul=(0, 1.02, 0), condong=(.10, .04), kiri=(-1.0, 1.28, .52), kanan=(.42, 1.55, .85)), h)
    v = lerp(v, _ubah("tegak", pinggul=(0, 1.04, .05), condong=(.02, 0), kiri=(-1.15, 1.72, .62), kanan=(1.15, 1.72, .62)), g)
    a = serakah(m, T, SR8 + V(0, -.25, -.55), .02, dict(buka=b, tunduk=.10 + .05 * sin(1.3 * T), senyum=.7 + .2 * g, toleh=.16 * sin(.8 * T)), v)
    if a is not None and g < .98:                                              # sekeping koin menari di atas jarinya
        z = (T * 1.3) % 1
        p = a[1] + V(0, .25 + 1.1 * 4 * z * (1 - z), .10)
        koin(m, p, V(sin(9 * T), .15, cos(9 * T)), .15 * (1 - g), None, 1.0)
    if g > .02:                                                                # lalu koin menghujani kedua tangannya
        for i in range(34):
            z = (.9 * T + .37 * i) % 1
            x = (-1) ** i * (1.55 + .35 * sin(3.1 * i))
            p = SR8 + V(x, 5.2 - 4.6 * z, .75 + .3 * cos(2.3 * i))
            koin(m, p, V(sin(8 * T + i), .3, cos(7 * T + i)), .12 * g, None, 1.6)


JNT8 = 35.98


def jentik8_(m, T):
    """Ia menjentikkan jari."""
    t = T - JNT8
    k = np.exp(-6 * max(0, t)) * (t > 0)
    harta_(m, T, SR8 + V(0, 2, 2), .06 + .16 * k, getar=.05 * ease(JNT8, 36.5, T), debu_n=30)
    u = ease(35.0, 35.55, T)
    v = lerp(_ubah("tegak", pinggul=(0, 1.04, .05), kiri=(-1.0, 1.28, .52), kanan=(1.05, 1.5, .55)), _ubah("tegak", pinggul=(0, 1.04, .05), condong=(-.03, -.03), kiri=(-.95, 1.05, .30), kanan=(.62, 2.30, .85)), u)
    v[15:18] += V(.02, -.10, .06) * denyut(JNT8 - .03, JNT8 + .16, T)
    a = serakah(m, T, SR8 + V(0, -.25, -.55), .02, dict(senyum=.95, tunduk=.04, marah=.7, buka=.35 * ease(36.1, 36.5, T), mata=1.0), v)
    if a is not None:
        percik(m, a[1] + V(0, .25, .1), t, 26, 4, 3, 3, .6, .04, 4)
    for i in range(60):                                                        # koin di sekelilingnya mulai melayang naik
        q = abs(sin(12.9 * i)), abs(sin(7.7 * i)), abs(sin(4.3 * i))
        w = ease(36.05 + .25 * q[2], 37.0 + .25 * q[2], T)
        p = SR8 + V(7 * (q[0] - .5), -.4 - 1.4 * abs(q[0] - .5) * 2 + 3.0 * w * (.4 + q[1]), -1.0 + 3.6 * q[1])
        koin(m, p, V(sin(6 * w + i), 1.2 - w, cos(6 * w + i)), .15, None, 1.8)


@di_efek
def e_jentik8_(T, eye):
    c = SR8 + V(0, -.25, -.55) + 1.5 * V(.62, 2.45, .9)
    return X.cincin_suar(c, T - JNT8, 3.6, X.EMAS_, .6, .04) + X.pukulan(c, T - JNT8, .8, X.EMAS_, None, 18, benih=2, kilat=.25)


# ---- lalu emas itu berdiri
RK8 = TH + V(0, 0, -11.5)
S_RK = 4.4
BGN8 = (37.05, 40.35)


@lru_cache(None)
def _pegas8(nama, *k):
    f = kunci_pose(*[(t, POSE_R[p] if p in POSE_R else p) for t, p in k])
    return Pegas(f, k[0][0], k[-1][0], 1.45, .55)


POSE_R = dict(
    berat=_ubah("siaga", pinggul=(0, 1.16, .04), condong=(.16, 0), kiri=(-1.05, 1.05, .45), kanan=(1.05, 1.05, .45)),
    raung=_ubah("tegak", pinggul=(0, 1.22, 0), condong=(-.28, 0), kiri=(-1.35, 1.85, .45), kanan=(1.35, 1.85, .45)),
    lahir=_ubah("jongkok", pinggul=(0, .86, 0), condong=(.55, 0), puntir=0, kiri=(-.75, .75, .70), kanan=(.75, .75, .70)),
    kumpul=_ubah("siaga", pinggul=(0, 1.0, 0), condong=(.42, 0), kiri=(-.65, 1.15, .75), kanan=(.65, 1.15, .75)),
    angkat=_ubah("a_hantam", pinggul=(0, 1.26, -.12), condong=(-.22, 0)),
    gebuk=_ubah("t_hantam", pinggul=(0, .92, .34)),
    hadang=_ubah("siaga", pinggul=(0, 1.10, 0), condong=(.06, 0), puntir=.5, kiri=(-.9, 1.2, .5), kanan=(.55, 1.95, .95)),
    rebut=_ubah("siaga", pinggul=(0, .98, .20), condong=(.40, 0), puntir=-.5, kiri=(-.95, 1.35, .30), kanan=(.30, .95, 1.25)),
)


def _asal_koin(q):
    """Koin berasal dari lereng gunung emas."""
    a = -1.15 + 2.3 * q[0]
    R = 5 + 6.4 * q[1]
    return LUB + np.stack((R * np.sin(a), Y_PG + 9.0 * (1 - q[1]) * .9, .85 * R * np.cos(a)), 1)


def _koin_mengalir(m, T, a, b, n=150, benih=3):
    """Arus koin dari gunung ke tempat raksasa itu terbentuk."""
    if not a < T < b + .6:
        return
    q = np.random.default_rng(benih).random((5, n))
    z = (T - a - q[0] * (b - a)) / .9
    k = (z > 0) & (z < 1)
    if not k.any():
        return
    q, z = q[:, k], z[k]
    p0 = _asal_koin(q)
    p1 = RK8 + np.stack((5 * (q[2] - .5), 1.0 + 7 * q[3], 3 * (q[4] - .5)), 1)
    p = p0 * (1 - z)[:, None] + p1 * z[:, None] + np.stack((0 * z, 5 * 4 * z * (1 - z) * .5, 0 * z), 1)
    koin(m, p, np.stack((np.sin(9 * z + 6 * q[0]), .4 + 0 * z, np.cos(8 * z + 6 * q[1])), 1), .42, None, 4)


def _kelima(m, T, letak, klip="Sword_Idle", r=None, sela=2.2, yaw=pi, kecuali=(), nyala_=1.0):
    """Lima sekawan bersiaga menghadap raksasa."""
    for i, n in enumerate(LIMA_):
        if n in kecuali:
            continue
        x, z = letak[i]
        o = TH + V(x, 0, z)
        def tegak_(w):
            w[15:18], w[18:21] = V(.62, 1.55, .42), unit(V(.22, 1, .30))
            return w
        k = "Crouch_Idle_Loop" if n == "nib" else "Idle_Shield_Loop" if n == "sorrel" else klip
        orang(m, T, n, o, yaw, k, T + .4 * i, dict(dict(marah=.75, mata=1.1, senyum=-.5), **((r(i) if callable(r) else r) or {})), {"ren": nyala_, "kaito": nyala_, "lin": 1.0, "sorrel": 1.0}.get(n, 0), v=tegak_ if n == "lin" else None, sela=sela)


SIAP8 = ((-3.6, 7.6), (3.4, 7.8), (-6.2, 9.2), (6.0, 9.4), (-1.7, 8.8))


def bangkit8_(m, T):
    """Dan emas itu berdiri."""
    g = float(np.clip((T - BGN8[0]) / (BGN8[1] - BGN8[0]), 0, 1))
    k = max(0, 1 - 5 * abs(T - 40.62))
    harta_(m, T, RK8 + V(0, 7, 4), .07 + .10 * k, 1.25 - .35 * ease(37.0, 40.2, T), getar=.07 * (1 - ease(40.2, 40.8, T)), debu_n=40)
    serakah(m, T, LUB + V(0, Y_PG + 7.35 * (1.25 - .35 * ease(37.0, 40.2, T)) + .0, .45), 0, dict(senyum=1.0, tunduk=.12, buka=.4 * ease(39, 39.4, T)), _ubah("tegak", kiri=(-1.10, 1.75 + .4 * g, .5), kanan=(1.10, 1.75 + .4 * g, .5)))
    v = _pegas8("bangkit", (36.5, "lahir"), (38.9, "lahir"), (39.8, "berat"), (40.35, "kumpul"), (40.72, "raung"), (41.5, "raung"))(T)
    raksasa_koin(m, T, RK8, 0, v, S_RK, g if g < .999 else 1.0, asal=_asal_koin, buka=.95 * ease(40.45, 40.7, T), marah=1, silau=k)
    _koin_mengalir(m, T, 37.0, 39.6)
    _kelima(m, T, SIAP8, r=lambda i: dict(tunduk=-.30 * ease(38, 39.5, T), buka=.3 * ease(38, 38.6, T)), nyala_=.02 + .98 * ease(40.0, 40.5, T))
    penyembah(m, T, "lutut", 4.5, 7.5)


@di_efek
def e_bangkit8_(T, eye):
    d = X.suar_diam(RK8 + V(0, 6, 1), 11, X.EMAS_, .08 + .16 * denyut(37.4, 40.6, T))
    if 37.1 < T < 40.2:
        d += X.tersedot(RK8 + V(0, 5, 1), T, 9, X.EMAS_, 70, 1.3, kuat=.8 * denyut(37.1, 40.2, T))
    for i, q in enumerate((38.1, 39.0, 39.8)):
        d += X.debu_(RK8 + V((-1) ** i * 2.2, 0, 1), T - q, 2.6, T, i) + X.dinding_kejut(RK8 + V(0, .06, 0), T - q, X.EMAS_, 9 + 2 * i, 1.6, .6, i)
    return d + X.dinding_kejut(RK8 + V(0, .06, 0), T - 40.62, X.EMAS_, 24, 3.6, .9, 5) + X.cincin_suar(RK8 + V(0, 11, 3), T - 40.62, 9, X.EMAS_, .7, .05)


# ---- raksasa dari setiap koin yang mereka punya
PJK8 = (42.30, 43.55)


def _jalan_raksasa(T):
    """Dua langkah berat maju."""
    v = POSE_R["berat"].copy()
    z = 0.0
    for i, (q, d) in enumerate(zip(PJK8, (0, 1))):
        a, b = ease(q - .85, q - .25, T), ease(q - .25, q, T)
        j = 6 + 3 * d
        v[j + 1] += .95 * a * (1 - b)
        v[j + 2] += .45 * a - .15 * b if T < q else 0
        v[4] += (.10 if d == 0 else -.10) * a * (1 - b)
        v[5] += (.30 if d == 0 else -.30) * a * (1 - ease(q, q + .5, T))
        v[1] -= .16 * np.exp(-6 * max(0, T - q)) * (T > q)
        z += 1.9 * ease(q - .75, q, T)
    return v, z


def raksasa8_(m, T):
    """Raksasa dari setiap koin yang mereka punya."""
    k = max([0.0] + [np.exp(-7 * (T - q)) for q in PJK8 if T > q])
    harta_(m, T, RK8 + V(0, 6, 6), .06 + .08 * k, .90, debu_n=40, getar=.05 * k)
    v, z = _jalan_raksasa(T)
    raksasa_koin(m, T, RK8 + V(0, 0, z), 0, napas(v, .7 * T, .7), S_RK, buka=.35 + .25 * sin(2 * T), marah=1)
    n = len(SIAP8)
    mundur = .9 * ease(PJK8[0], PJK8[0] + .5, T) + .9 * ease(PJK8[1], PJK8[1] + .5, T)
    _kelima(m, T, [(x, z_ + mundur) for x, z_ in SIAP8], r=dict(tunduk=-.32))
    koin_terbang(m, T, RK8 + V(0, 0, 4.5) + _acak(40, .3, 2.4, 5)[0] + V(0, .2, 0), lawan(_acak(40, .3, 2.4, 5)[0], V(0, 0, 0), 5.0) + V(0, 6, 0), PJK8[0], 13, .20, 0.0, 3, 3)
    koin_terbang(m, T, RK8 + V(0, 0, 6.5) + _acak(40, .3, 2.4, 6)[0] + V(0, .2, 0), lawan(_acak(40, .3, 2.4, 6)[0], V(0, 0, 0), 5.5) + V(0, 6, 0), PJK8[1], 13, .20, 0.0, 4, 3)


@di_efek
def e_raksasa8_(T, eye):
    d = X.suar_diam(RK8 + V(0, 8, 2), 10, X.EMAS_, .07)
    for i, (q, x, z) in enumerate(((PJK8[0], -1.4, 3.6), (PJK8[1], 1.4, 5.6))):
        c = RK8 + V(x, .05, z)
        d += X.dinding_kejut(c, T - q, X.EMAS_, 14, 2.6, .7, i) + X.tanah_retak(c, T - q, X.API_, 4.0, 3, i) + X.debu_(c, T - q, 3.0, T, i)
    return d


# ---- Ren melelehkan lengannya. Lengan itu tumbuh lagi.
LAMBAT.update(ren8_=((44.4, 1), (45.12, 1), (45.20, .20), (45.95, .20), (46.05, 1), (47.6, 1)))
_w8r = lambda t: waktu("ren8_", t)
LEL8, TMB8 = _w8r(45.16), _w8r(46.62)


@lru_cache(None)
def _ren8():
    q = LEL8
    return aktor("ren", [(43.5, "Sprint_Loop", 0, 1.3), (q - .72, "NinjaJump_Start", .1, 1.1), (q - .43, "Sword_Attack_RM", 0, 1), (q + .42, "Sword_Regular_C", .1, 1), (q + 1.0, "Sword_Idle", 0, 1)],
                 [(43.5, -5.6, 13.6, 2.7), (q - .70, -4.9, 7.6, 2.6), (q, -3.7, 3.3, 2.7), (q + .55, -.8, 4.4, 1.6), (q + 1.0, 2.0, 5.6, 3.4), (49, 2.1, 5.8, 3.5)],
                 [(43.5, 0), (q - .70, 0), (q - .06, 6.6), (q + .10, 6.5), (q + .85, 0), (49, 0)])


def ren8_(m, T):
    """Ren melelehkan lengannya. Lengan itu tumbuh lagi."""
    k = max(0, 1 - 5 * abs(T - LEL8))
    harta_(m, T, RK8 + V(0, 6, 6), .06 + .26 * k, .90, debu_n=30)
    o = RK8 + V(0, 0, 3.8)
    v = _pegas8("ren", (43.5, "berat"), (LEL8 - .5, "hadang"), (LEL8, "hadang"), (LEL8 + .35, "kena_muka"), (TMB8 - .1, "berat"), (TMB8 + .30, "rebut"), (50, "raung"))(T)
    # lengan kanan raksasa (sisi kiri layar) putus dan meleleh, lalu koin baru mengalir naik
    p = 1.0 if T < LEL8 else max(1 - ease(LEL8, LEL8 + .10, T), ease(TMB8 - .28, TMB8 + .22, T))
    e = "L"
    ada = {"lengan" + e: min(1, .25 + 2.2 * p), "hasta" + e: float(np.clip(2.4 * p - .75, 0, 1)), "tinju" + e: float(np.clip(3.2 * p - 2.2, 0, 1))}
    ruas, W = raksasa_koin(m, T, o, 0, v, S_RK, ada=ada, buka=.3 + .6 * denyut(LEL8, LEL8 + .9, T) + .6 * ease(TMB8, TMB8 + .2, T), marah=1)
    a, b, c = W(ruas["hastaL"][0]), W(ruas["hastaL"][1]), W(ruas["tinjuL"][1])
    t = T - LEL8
    if t > 0:                                                                  # emas cair jatuh bergumpal
        for i in range(26):
            q = abs(sin(9.1 * i)), abs(sin(5.3 * i)), abs(sin(3.7 * i))
            tt = max(0, t - .10 * q[0])
            x = lerp(a, c, i / 25) + V(1.6 * (q[0] - .5), 1.5 * q[1], 1.5 * (q[2] - .3)) * tt - V(0, 6.5, 0) * tt * tt
            r_ = (.62 - .25 * q[2]) * (1 - .10 * tt)
            if x[1] > .12:
                bola(m, x, r_ * V(1, 1 + 1.4 * min(1, tt), 1), PIJAR, garis=.06, v=0 if i % 3 else 3, n=11, b=8)
            else:
                z = min(1, (tt - .9) / .5) if tt > .9 else .1
                bola(m, V(x[0], .05, x[2]), V(1.5 * r_ * (.6 + z), .10, 1.3 * r_ * (.6 + z)), CAT if tt > 1.3 else PIJAR, garis=.03, v=KUNING if tt > 1.3 else 3, n=13, b=6)
        if t < 1.4:
            nyala(m, W(ruas["lenganL"][0]) + .35 * (a - W(ruas["lenganL"][0])), 2.4 * (1 - t / 1.4), T, 3, warna=0)
    n = 120                                                                    # koin baru naik membentuk lengan
    q = np.random.default_rng(5).random((5, n))
    z = (T - (TMB8 - .55) - .5 * q[0]) / .42
    h = (z > 0) & (z < 1)
    if h.any():
        z, q = z[h], q[:, h]
        p0 = o + np.stack((-6 + 5 * (q[1] - .5), .1 + 0 * z, 3 + 5 * (q[2] - .5)), 1)
        p1 = lerp(W(ruas["lenganL"][1]), c, q[3][:, None])
        koin(m, p0 * (1 - z)[:, None] + p1 * z[:, None] + np.stack((1.2 * np.sin(7 * z + 6 * q[4]), 0 * z, 1.2 * np.cos(7 * z + 6 * q[4])), 1), np.stack((np.sin(9 * z), .5 + 0 * z, np.cos(8 * z + q[4])), 1), .46, None, 3)
    r = _ren8()
    r.gambar(m, T, RK8 + V(0, 0, 3.8), 1.0, dict(marah=.95, buka=.6, mata=1.05, senyum=-.5, sinar=1.0))
    tebas6(m, T, RK8 + V(0, 0, 3.8), r, LEL8, 0, 3.2, 1.05, .16, .06, 1.1)
    _kelima(m, T, [(x, z_ + 1.8) for x, z_ in SIAP8], r=dict(tunduk=-.32), kecuali=("ren",))


@di_efek
def e_ren8_(T, eye):
    c = RK8 + V(-3.4, 6.6, 5.6)
    d = X.pukulan(c, T - LEL8, 3.6, X.API_, None, 80, benih=2, kilat=.40, laju=1.5) + X.cincin_suar(c, T - LEL8 - .02, 6.0, X.API_, .6, .04)
    d += X.debu_(RK8 + V(-4.5, 0, 6), T - LEL8 - 1.0, 2.4, T, 1, (2.0, 1.5, .8, 1))
    return d + X.cincin_suar(RK8 + V(-4.5, 5, 6.5), T - TMB8 - .1, 4.6, X.EMAS_, .5, .06)


# ---- Kaito membekukan kakinya. Ia lepas.
LAMBAT.update(kaito8_=((47.3, 1), (51.36, 1), (51.44, .18), (52.20, .18), (52.30, 1), (53.5, 1)))
_w8k = lambda t: waktu("kaito8_", t)
BKU8, LPS8, HTM8 = 48.42, 49.98, _w8k(51.40)
_kris = np.random.default_rng(19).random((4, 46))


@lru_cache(None)
def _kaito8():
    q = BKU8
    return aktor("kaito", [(46.8, "Sprint_Loop", 0, 1.4), (q - .62, "Sword_Attack_RM", 0, 1.15), (q + .35, "Crouch_Idle_Loop", 0, 1), (LPS8 + .1, "Sword_Block", 0, 1), (HTM8 - .55, "Roll_RM", .15, 1.3), (HTM8 + .03, "Hit_Knockback_RM", 0, .7), (HTM8 + 1.0, "Crouch_Idle_Loop", 0, 1)],
                 [(46.8, 2.9, 10.4, -2.9), (q - .6, 2.2, 7.6, -2.8), (q, 1.6, 6.4, -2.9), (LPS8, 1.6, 6.5, -2.9), (HTM8 - .6, 2.2, 7.6, -2.9), (HTM8, 3.0, 8.8, -2.8), (HTM8 + .9, 6.4, 14.0, -2.7), (54, 6.5, 14.2, -2.7)],
                 [(46.8, 0), (HTM8, 0), (HTM8 + .40, 2.8), (HTM8 + .9, 0), (54, 0)])


@lru_cache(None)
def _ren8b():
    return aktor("ren", [(46.8, "Sword_Idle", 0, 1), (HTM8 - .9, "Sprint_Loop", 0, 1.3), (HTM8 - .3, "Sword_Block", 0, 1), (HTM8 + .03, "Hit_Knockback_RM", 0, .7), (HTM8 + 1.0, "Crouch_Idle_Loop", 0, 1)],
                 [(46.8, -4.6, 9.4, 2.8), (HTM8 - .9, -4.6, 9.4, 2.8), (HTM8, -2.6, 7.6, 2.8), (HTM8 + .95, -6.4, 14.4, 2.7), (54, -6.6, 14.8, 2.7)],
                 [(46.8, 0), (HTM8, 0), (HTM8 + .42, 3.4), (HTM8 + .95, 0), (54, 0)])


def kaito8_(m, T):
    """Kaito membekukan kakinya. Raksasa itu lepas, lalu menghantam."""
    k = max(0, 1 - 5 * min(abs(T - BKU8), abs(T - HTM8)))
    harta_(m, T, RK8 + V(0, 5, 8), .06 + .22 * k, .90, debu_n=30, getar=.10 * np.exp(-3 * max(0, T - HTM8)) * (T > HTM8))
    o = RK8 + V(0, 0, 3.8)
    v = _pegas8("kaito", (46.5, "berat"), (47.9, "a_sapu"), (BKU8 + .1, "berat"), (49.3, "kumpul"), (LPS8 - .12, "kumpul"), (LPS8 + .15, "raung"), (LPS8 + .55, "raung"), (HTM8 - .35, "angkat"), (HTM8 - .16, "angkat"), (HTM8, "gebuk"), (HTM8 + .6, "gebuk"), (55, "berat"))(T)
    es = ease(BKU8, BKU8 + .35, T) * (T < LPS8)
    if es > 0:                                                                 # berontak di dalam es
        v[4] += .05 * sin(31 * T) * ease(48.9, 49.6, T)
        v[0] += .03 * sin(27 * T) * ease(48.9, 49.6, T)
    raksasa_koin(m, T, o, 0, v, S_RK, buka=.35 + .6 * denyut(LPS8 - .1, LPS8 + .9, T) + .5 * ease(HTM8 - .4, HTM8 - .1, T), marah=1, silau=1.0 * (T > HTM8 - .2))
    if es > .02:                                                               # kristal es merayap naik di kedua kakinya
        ruas, _ = kerangka(v)[0], 0
        for i in range(46):
            d = "LR"[i % 2]
            q = _kris[:, i]
            w = float(np.clip((es - .75 * q[0]) / .25, 0, 1))
            a, b = ruas["kaki" + d][0], ruas["paha" + d][1]
            x = 2 * pi * q[1]
            p = o + S_RK * (lerp(a, b, q[0]) + .22 * V(sin(x), 0, cos(x)))
            if w > .02 and np.linalg.norm(p - m.eye) > 3:
                kristal(m, p, unit(V(sin(x), .55 + .6 * q[2], cos(x))), (1.7 + 1.5 * q[3]) * w, .42 * w, 0, .035)
        jl = np.linspace(0, 1, 9)
        dinding_es(m, V(TH[0], 0, TH[2]) + np.stack((1.6 + 0 * jl, 0 * jl, lerp(5.6, -5.0, jl)), 1), np.clip((es * 1.4 - jl) / .3, 0, 1), .9 + .5 * jl, 4)
    t = T - LPS8
    if 0 < t < 1.9:                                                            # es meledak
        for d in (-1, 1):
            pecah(m, o + V(1.6 * d, 2.2, .8), t, 46, 11, 5 + d, .60, (0, .3, .5), 1.7, LANGIT)
    g = dict(marah=.95, buka=.5, mata=1.1, senyum=-.5, sinar=1.0)
    ka = _kaito8()
    ka.gambar(m, T, TH, 1.0, g)
    tebas6(m, T, TH, ka, BKU8, 4, 2.6, 1.05, .16, .06, .9)
    _ren8b().gambar(m, T, TH, 1.0, g)
    h = ease(HTM8 - .5, HTM8 - .15, T)
    mun = 2.4 * ease(HTM8 + .02, HTM8 + .55, T)
    for i, (n, x, z) in enumerate((("lin", .3, 12.6), ("sorrel", 5.2, 13.6), ("nib", -3.4, 14.2))):
        orang(m, T, n, TH + V(x, 0, z + mun), pi, campur(cuplik("Idle_Shield_Loop", T + i), cuplik("Crouch_Idle_Loop", T + i), h), None, dict(marah=.6, mata=1.2, senyum=-.5, buka=.3 * h, tunduk=-.2))
    p, u = _acak(80, .5, 3.6, 7)
    c = o + V(0, .3, 6.2)
    koin_terbang(m, T, c + p, lawan(p, V(0, 0, 0), 7.0) + V(0, 7, 0) * (.5 + u)[:, None], HTM8, 14, .24, 0.0, 6, 3)


@di_efek
def e_kaito8_(T, eye):
    c = TH + V(1.4, .5, 5.2)
    d = X.pukulan(c, T - BKU8, 2.6, X.ES_, 0, 60, benih=3, kilat=.35) + X.dinding_kejut(c * V(1, 0, 1) + V(0, .06, 0), T - BKU8, X.ES_, 10, 2.0, .7)
    o = RK8 + V(0, 0, 3.8)
    for e in (-1, 1):
        d += X.pukulan(o + V(1.6 * e, 2.4, 1), T - LPS8, 3.2, X.ES_, 0, 50, benih=5 + e, kilat=.28)
    c = o + V(0, .06, 6.0)
    t = T - HTM8
    return d + X.dinding_kejut(c, t, X.EMAS_, 26, 4.6, .9, 7) + X.tanah_retak(c, t, X.API_, 6.6, 4, 5) + X.pukulan(c + V(0, .8, 0), t, 4.0, X.EMAS_, 0, 90, benih=8, kilat=.32, laju=1.7) + X.debu_(c, t, 3.4, T, 4) + X.debu_(c + V(2, 0, 1), t - .05, 3.0, T, 6)


# ---- para dwarf mengangkat palu
TG8 = TH + V(0, 0, 13.0)


@lru_cache(None)
def _dwarf_palu():
    r = np.random.default_rng(21).random((3, 4000))
    a = -1.0 + 2.0 * r[0]
    R = 5.0 + 14 * r[1] ** 1.2
    p = np.stack((R * np.sin(a), 0 * a, R * np.cos(a)), 1)
    ambil = []
    for i in range(len(p)):                                                    # jarak antar dwarf cukup untuk mengangkat palu tanpa mengenai tetangga
        if all(np.linalg.norm(p[i] - p[j]) > (2.05 if np.linalg.norm(p[i]) < 13 else 1.4) for j in ambil):
            ambil.append(i)
        if len(ambil) >= 120:
            break
    return p[ambil], r[2][ambil]


def palu8_(m, T):
    """Di belakang mereka, para dwarf mengangkat palu."""
    malam8_(m, T, TG8 + V(0, 3, 4), .05, 2)
    lantai_harta(m, T)
    p, u = _dwarf_palu()
    t0 = 53.95 + .55 * u + .02 * p[:, 2]
    y = hadap_ke(p, V(0, 0, 0))
    d = np.linalg.norm(TG8 + p + V(0, 1.4, 0) - m.eye, axis=1)
    n = 0
    for i in np.argsort(d):
        if d[i] < 2.2:
            continue
        if n >= 17 or d[i] > 13:
            break
        n += 1
        h = ease(t0[i], t0[i] + .45, T)
        v = napas(lerp(_ubah("tegak", kiri=(-.55, 1.0, .25), kanan=(.86, 1.05, .30), arah=(.42, 1, .10)), _ubah("siaga", pinggul=(0, 1.2, 0), condong=(-.08, 0), puntir=0, kiri=(-.62, 1.35, .42), kanan=(1.02, 2.40, .16), arah=(.16, 1, -.06)), h), T, .7, i)
        sosok(m, T, "dwarf", TG8 + p[i], y[i], v, .86, 0, 0, 1.0, dict(rupa=int(12 * u[i]), emas=1.0, senyum=1.0, marah=0, alat="palu" if i % 4 else "kapak", tunduk=.06))
        d[i] = 99
    k = d < 90
    a = T > t0
    bala(m, "dwarf", TG8 + p[k & ~a], y[k & ~a], "siaga", .5 * T, 3, .86, 0, 2.2)
    bala(m, "dwarf", TG8 + p[k & a], y[k & a], "sorak", T, 3, .86, 0, 2.2)
    for i, (n_, x, z) in enumerate((("ren", -1.75, .3), ("kaito", 1.75, .1), ("lin", .0, 1.2), ("sorrel", 3.4, .8), ("nib", -3.3, .2))):
        w = ease(54.75 + .10 * i, 55.35 + .10 * i, T)                            # mereka berbalik
        orang(m, T, n_, TG8 + V(x, 0, z), pi * (1 - w) + .001, "Crouch_Idle_Loop" if i < 2 else "Idle_Shield_Loop", T + i, dict(marah=.4, sedih=.3, mata=1.25, buka=.25, senyum=-.5), v=_tegak_lin if n_ == "lin" else None, sela=1.9)


# ---- mereka tidak boleh melukainya
KR8 = TH + V(0, 0, 12.0)
DORONG8 = (56.42, 57.55, 58.55)
LAMBAT.update(kerubut8_=((55.5, 1), (58.50, 1), (58.58, .20), (59.30, .20), (59.42, 1), (60.5, 1)))
_w8d = lambda t: waktu("kerubut8_", t)
SAPU8 = _w8d(58.54)


@lru_cache(None)
def _kerubut8():
    """Dwarf menyerbu dari segala arah; tiga gelombang, masing-masing ditahan tanpa dilukai."""
    r = np.random.default_rng(33).random((5, 64))
    a = 2 * pi * r[0]
    R = 7.5 + 8 * r[1]
    p = np.stack((R * np.sin(a), 0 * a, R * np.cos(a)), 1)
    T_ = SAPU8
    ren = aktor("ren", [(55, "Sword_Idle", 0, 1), (56.15, "Sword_Block", .1, 1.2), (56.75, "Sword_Regular_C", .2, 1.2), (57.4, "Sword_Block", .1, 1.2), (57.9, "Crouch_Idle_Loop", 0, 1), (T_ + .1, "Sword_Idle", 0, 1)], [(55, -1.5, .9, -.6), (56.4, -1.7, 1.2, -.7), (57.4, -1.6, .7, -1.5), (58.2, -1.2, .4, -1.2), (62, -1.2, .4, -1.0)])
    kaito = aktor("kaito", [(55, "Sword_Idle", .4, 1), (56.0, "Sword_Regular_A", 0, 1), (56.5, "Sword_Block", .1, 1.2), (57.3, "Roll_RM", .1, 1.5), (58.0, "Crouch_Idle_Loop", 0, 1), (T_ + .1, "Sword_Idle", 0, 1)], [(55, 1.5, .9, .6), (56.4, 1.8, 1.0, .8), (57.3, 1.8, .9, 1.4), (58.0, 1.2, .3, 1.2), (62, 1.2, .3, 1.0)])
    lin = aktor("lin", [(55, "Sword_Idle", .8, 1), (57.2, "Sword_Regular_A", 0, 1), (T_ - .62, "TreeChopping_Loop", .55, 1.0), (T_ + .30, "Sword_Regular_C", .1, 1)], [(55, 0, -1.2, pi), (57.2, .1, -1.2, pi), (T_ - .7, 0, -.3, 1.0), (T_ + .05, 0, 0, -3.6), (T_ + .8, 0, 0, -5.2), (62, 0, 0, -5.6)], [(55, 0), (T_ - .55, 0), (T_ - .15, 1.6), (T_, 0), (62, 0)])
    return ren, kaito, lin, p, a, r


def kerubut8_(m, T):
    """Mereka hanya bisa menahan: lawan mereka adalah orang-orang yang harus diselamatkan."""
    k = max(0, 1 - 5 * abs(T - SAPU8))
    malam8_(m, T, KR8 + V(0, 2.5, 0), .05 + .20 * k, 2)
    lantai_harta(m, T)
    pilar_harta(m, T, None, 0, 0, 0, .90)
    v = _pegas8("rubut", (55, "berat"), (57.2, "angkat"), (58.0, "angkat"), (59, "berat"), (62, "raung"))(T)
    raksasa_koin(m, T, RK8 + V(0, 0, 2.6), 0, napas(v, T, .8), S_RK, buka=.6, marah=1)
    ren, kaito, lin, p, a, r = _kerubut8()
    g = dict(marah=.55, sedih=.25, buka=.45, mata=1.15, senyum=-.5)
    ren.gambar(m, T, KR8, 1.0, dict(g, sinar=.5))
    kaito.gambar(m, T, KR8, 1.0, dict(g, sinar=.5))
    lin.gambar(m, T, KR8, 1.0, dict(g, sihir=ease(SAPU8 - .6, SAPU8, T)))
    tebas6(m, T, KR8, lin, SAPU8, 7, 2.9, 1.05, .22, .10, 1.0)
    orang(m, T, "sorrel", KR8 + V(2.7, 0, -.9), .9, "Idle_Shield_Loop", T, dict(marah=.4, sedih=.3, mata=1.2))
    orang(m, T, "nib", KR8 + V(-2.95, 0, -.6), -2.0, "Crouch_Idle_Loop", T, dict(sedih=.8, mata=1.4, telinga=.7))
    # gerombolan merapat, palunya berayun
    mj = 5.4 * ease(55.4, 57.9, T)
    R0 = np.linalg.norm(p, axis=1)
    R = np.maximum(R0 - mj * (.8 + .4 * r[2]), 3.7 + .055 * np.arange(64))
    q = p * (R / R0)[:, None]
    y = a + pi
    serbu = R0 - mj * (.8 + .4 * r[2]) > 3.7 + .055 * np.arange(64)
    th = np.where(R < 6.5, SAPU8 + .02 + .05 * R, 99.0)
    lempar = T > th
    bala(m, "dwarf", KR8 + q[serbu & ~lempar], y[serbu & ~lempar], "lari", T, 3, .86, 10.0, 5.0, 1.2)
    bala(m, "dwarf", KR8 + q[~serbu & ~lempar], y[~serbu & ~lempar], "tebas", T, 3, .86, 10.0, 5.0, 1.2)
    if lempar.any():                                                           # sapuan Lin mendorong mereka mundur, jatuh terduduk
        t = (T - th)[lempar]
        w = np.clip(t / .55, 0, 1)
        d = q[lempar] / R[lempar][:, None]
        x = q[lempar] + d * (3.6 * (1 - (1 - w) ** 2))[:, None] + np.stack((0 * w, 1.5 * 4 * w * (1 - w), 0 * w), 1)
        x[:, 1] -= .52 * w
        bala(m, "dwarf", KR8 + x, y[lempar], "duduk", T, 3, .86, 10.0, 5.0)
    if k > 0 or T > SAPU8:
        t = T - SAPU8
        if 0 < t < .9:
            taiji(m, KR8 + V(0, .07, 0), up, .5 + 6.5 * ease(0, .35, t), 1, 2.0 * T)


@di_efek
def e_kerubut8_(T, eye):
    ren, kaito, *_ = _kerubut8()
    d = X.suar_diam(RK8 + V(0, 8, 3), 9, X.EMAS_, .06)
    for i, (q, c) in enumerate(((56.35, V(-2.6, 1.9, 2.3)), (56.72, V(2.9, 2.0, 1.9)), (57.55, V(-2.9, 1.8, .9)))):
        d += X.pukulan(KR8 + c, T - q, 1.5, X.EMAS_, 0, 26, benih=i, kilat=.30)
    t = T - SAPU8
    return d + X.dinding_kejut(KR8 + V(0, .06, 0), t, X.EMAS_, 13, 2.6, .8, 3) + X.cincin_suar(KR8 + V(0, 1.4, 0), t, 6.5, X.rupa_warna((1, .95, .85)), .6, .05, (0, 1, 0)) + X.debu_(KR8, t - .05, 3.0, T, 3)
# ############################################################ babak 3: Bruna dan ayahnya
from monster import R_ as RM_  # noqa: E402


def raih(v, o, yaw, s, p, gaya="bruna", kanan=True, D=None):
    """Tangan tokoh dwarf tepat berada di titik dunia p (untuk pose tanpa rekaman)."""
    G = RM_[gaya]
    D = rot(v[5] * .45) @ roll(v[4]) @ tilt(v[3]) @ rot(v[5] * .55) if D is None else D
    d = 1 if kanan else -1
    q = rot(yaw).T @ ((np.asarray(p, float) - o) / s)
    hip = np.array(v[0:3], float)
    k = (G["lL"] * 1.98 - .02) / (1.98 * .56)
    i = 15 if kanan else 12
    v[i:i + 3] = hip + D @ V(.38 * d, .90, 0) + (q - hip - D @ V(G["px"] * d, G["py"] - .02, 0)) / k
    return v


KG8 = TH + V(8.6, 0, 5.0)                                                      # tempat raja
BR8 = TH + V(-12.0, 0, 11.0)
T_DW = _ubah("tegak", kiri=(-.52, 1.02, .22), kanan=(.52, 1.02, .22))


def _raksasa_jauh(m, T, o=None, yaw=0.0, v=None, **k):
    raksasa_koin(m, T, RK8 + V(0, 0, 2.6) if o is None else o, yaw, napas(POSE_R["berat"] if v is None else v, .8 * T, .8), S_RK, buka=.6, marah=1, **k)


_LR8 = np.random.default_rng(71).random((4, 46))


def bruna8_(m, T):
    """Hanya satu orang yang matanya tidak berwarna emas: Bruna, putri sang raja."""
    harta_(m, T, BR8 + V(1, 3, 2), .05, .9, debu_n=40, takhta=False)
    _raksasa_jauh(m, T)
    q = _LR8                                                                   # gerombolan berlari melewatinya
    x = -17 + ((q[0] * 34 + 5.6 * (T - 59)) % 34)
    d = np.where(q[1] > .5, 1, -1)
    z = d * (1.55 + 5.5 * q[2])
    p = BR8 + np.stack((x, 0 * x, z), 1)
    bala(m, "dwarf", p, pi / 2, "lari", T, 6, .86, 12.0, 2.3, 1.3)
    a = ease(61.6, 62.3, T)
    h = ease(63.0, 63.7, T)
    hr = BR8 + V(.66, 1.28 + .02 * sin(2 * T), .04)
    v = napas(T_DW, .8 * T, .5)
    v = raih(v, BR8, pi / 2, .88, lerp(BR8 + V(.30, .95, -.45), hr + V(-.02, .02, -.22), h))
    v = raih(v, BR8, pi / 2, .88, lerp(BR8 + V(.30, .95, .45), hr + V(-.02, .02, .22), h), kanan=False)
    sosok(m, T, "bruna", BR8, pi / 2, v, .88, 0, 0, 0, dict(punggung=1, marah=.25 * a, sedih=.65 - .45 * a, mata=1.05, senyum=-.2, tunduk=.20 * (1 - a) + .20 * h - .02, toleh=-.10 * (1 - a), angin=(-.25, 0, .1), emas=0))
    if h > .02:
        kuda_kayu(m, hr, rot(.35), .74 * h)


def jalan8_(m, T):
    """Ia berjalan lurus menembus pertempuran."""
    harta_(m, T, TH + V(0, 4, 4), .05, .9, debu_n=30)
    x = -4.2 + 2.35 * (T - 64.25)
    o = TH + V(x, 0, 4.6)
    # raksasa melangkah tepat di belakangnya
    v = POSE_R["berat"].copy()
    q = 65.55
    a, b = ease(q - .95, q - .28, T), ease(q - .28, q, T)
    v[10] += .95 * a * (1 - b)
    v[11] += .55 * a
    v[1] -= .16 * np.exp(-6 * max(0, T - q)) * (T > q)
    v[5] = -.25 * a * (1 - ease(q, q + .5, T))
    raksasa_koin(m, T, TH + V(-2.6, 0, -7.4), .15, napas(v, .8 * T, .6), S_RK, buka=.6, marah=1)
    w, rig = pose(cuplik("Walk_Loop", 1.25 * (T - 64)))
    sosok(m, T, "bruna", o, pi / 2, w, .88, 0, 0, 0, dict(_rig=rig, punggung=1, marah=.45, mata=1.0, senyum=-.35, angin=(-.45, 0, 0), tunduk=.02, emas=0))
    # para sahabat menahan palu di kiri kanannya
    g = dict(marah=.55, sedih=.2, buka=.45, mata=1.15, senyum=-.5, sinar=.5)
    for n, c, y, klip, t in (("ren", V(-3.7, 0, 7.4), -1.2, "Sword_Block", .55), ("kaito", V(4.8, 0, 2.3), 1.3, "Sword_Block", .55), ("lin", V(-.8, 0, .9), 1.2, "Sword_Idle", T), ("sorrel", V(-6.4, 0, 3.6), .4, "Idle_Shield_Loop", T)):
        orang(m, T, n, TH + c, y, klip, t + .05 * sin(7 * T), g, sela=3.0)
    for i, (c, y, r_) in enumerate(((V(-6.0, 0, 8.2), 1.9, 1), (V(6.4, 0, 2.7), -1.8, 4), (V(7.0, 0, 7.5), -1.9, 6), (V(1.0, 0, 1.2), -1.8, 3), (V(-6.8, 0, 6.6), 1.7, 9))):
        if not dekat_(m, TH + c, 2.6):
            v, rig = pose(cuplik("Sword_Regular_Combo", (.9 * T + .4 * i) % 1.45))
            sosok(m, T, "dwarf", TH + c, y, v, .86, 0, 0, 1.0, dict(_rig=rig, rupa=r_, emas=1, senyum=1.0, marah=0, alat="palu"))
    r = np.random.default_rng(5).random((2, 50))
    p = TH + np.stack((-13 + 28 * r[0], 0 * r[0], -3.5 + 3.2 * r[1] - 5 * (r[1] > .6)), 1)
    k = np.abs(p[:, 0] - TH[0] + 2.6) > 4.4
    bala(m, "dwarf", p[k], pi * (r[0][k] > .5), "tebas", T, 8, .86, 9.0, 4.0, 1.1)
    c = TH + V(-1.3, 0, -5.0)
    s_, u = _acak(40, .4, 2.4, 5)
    koin_terbang(m, T, c + s_, lawan(s_, V(0, 0, 0), 4.6) + V(0, 6, 0) * (.5 + u)[:, None], q, 13, .20, 0.0, 3, 3)


@di_efek
def e_jalan8_(T, eye):
    c, t = TH + V(-1.3, .05, -4.8), T - 65.55
    return X.dinding_kejut(c, t, X.EMAS_, 11, 2.2, .6, 1) + X.debu_(c, t, 2.6, T, 2) + X.tanah_retak(c, t, X.API_, 3.6, 3, 2) + X.pukulan(TH + V(-4.5, 2.0, 7.7), T - 64.75, 1.3, X.EMAS_, 0, 22, benih=1, kilat=.25) + X.pukulan(TH + V(5.6, 2.0, 2.6), T - 66.1, 1.3, X.EMAS_, 0, 22, benih=2, kilat=.25)


# ---- kuda kayu kecil di tangan sang raja
S_RJ, S_BN = .98, .88
BK8 = KG8 + V(-1.60, 0, .10)
TGN8 = KG8 + V(-.80, 1.42, .28)                                                # telapak tangan raja


def _raja(m, T, v, yaw, r, palu_=None):
    a = sosok(m, T, "raja_dwarf", KG8, yaw, v, S_RJ, 0, 0, 0, dict(dict(marah=0, mata=1.0), **r))
    return a


def _kerja_belakang(m, T, jumlah=46):
    """Pertempuran masih berlangsung di belakang mereka."""
    r = np.random.default_rng(15).random((3, jumlah))
    p = TH + np.stack((-6 + 24 * r[0], 0 * r[0], -7.5 + 8 * r[1]), 1)
    k = np.linalg.norm(p - KG8, axis=1) > 3.0
    bala(m, "dwarf", p[k], 6.2 * r[2][k], "tebas", T, 8, .86, 0, 3.0, 1.0)
    _raksasa_jauh(m, T, RK8 + V(-3.0, 0, 0), .30)


def kuda8_(m, T):
    """Bruna meletakkan kuda kayu kecil di tangan ayahnya."""
    harta_(m, T, KG8 + V(-1, 2.5, 3), .05, .9, debu_n=26)
    _kerja_belakang(m, T)
    dt = ease(66.9, 67.5, T)                                                   # ia sampai di depan ayahnya
    taruh_ = ease(67.7, 68.7, T)
    lepas = ease(68.95, 69.35, T)
    th = 1 - ease(67.4, 68.3, T)                                               # palu yang terangkat perlahan turun
    o = BK8 + V(-1.6 * (1 - dt), 0, 0)
    v = napas(_ubah("tegak", condong=(.04, 0), kiri=(-.52, 1.02, .22), kanan=(.52, 1.02, .22)), T, .5)
    ph = lerp(KG8 + V(-.55, 2.35 + .06 * sin(5 * T), -.95), KG8 + V(-.38, 1.05, -.72), 1 - th)
    v = raih(v, KG8, -pi / 2, S_RJ, ph, "raja_dwarf", False) if False else raih(v, KG8, -pi / 2, S_RJ, ph, "raja_dwarf", False)
    v = raih(v, KG8, -pi / 2, S_RJ, lerp(KG8 + V(-.42, 1.02, .52), TGN8 + V(0, -.12, 0), ease(67.55, 68.2, T)), "raja_dwarf")
    _raja(m, T, v, -pi / 2, dict(senyum=.95 - 1.1 * ease(68.3, 69.2, T), emas=1.0, tunduk=.10 + .22 * ease(68.2, 69.0, T), buka=.0, sedih=.35 * ease(68.6, 69.4, T)))
    Dp = unit(lerp(V(.35, 1, -.15), V(-.10, -1, -.10), 1 - th))
    if th > .5:
        palu(m, ph, unit(V(.45, 1, -.25)), 1.35, .95)
    else:
        palu(m, ph + V(0, .10, 0), unit(lerp(V(.45, 1, -.25), V(-.30, 1, -.35), 1)), 1.35, .95) if False else palu(m, ph, unit(V(.45 - .2 * (1 - 2 * th), 1, -.25 - .45 * (1 - 2 * th))), 1.35, .95)
    hr = lerp(o + V(.50, 1.18, .12), TGN8 + V(0, .0, 0), taruh_)
    w = napas(T_DW, T, .5, 2)
    j = cuplik("Walk_Loop", 1.2 * T)
    if dt < .98:
        w2, rig = pose(campur(j, cuplik("Idle_Loop", T), ease(67.2, 67.5, T)))
        w[0:3], w[6:12] = w2[0:3], w2[6:12]
    tk = hr + V(-.16, .10, .10)
    tl = hr + V(-.16, .10, -.14)
    w = raih(w, o, pi / 2, S_BN, lerp(tk, o + V(.32, .98, .46), lepas), kanan=False)
    w = raih(w, o, pi / 2, S_BN, lerp(tl, o + V(.32, .98, -.46), lepas))
    sosok(m, T, "bruna", o, pi / 2, w, S_BN, 0, 0, 0, dict(punggung=1, marah=0, sedih=.75, mata=1.08, senyum=-.1, tunduk=.10 - .22 * ease(68.8, 69.3, T), angin=(-.15, 0, .05), emas=0))
    kuda_kayu(m, hr, rot(pi / 2 + .15), .66)
    debu_emas(m, T, KG8, 4, 24, 4, 8)


@di_efek
def e_kuda8_(T, eye):
    return X.suar_diam(TGN8 + V(0, .25, 0), .9, X.EMAS_, .10 * ease(68.6, 69.3, T))


# ---- benda pertama yang pernah dibuat untuknya
KN8 = BP + V(.6, 0, 3.4)


def kenang8_(m, T):
    """Kenangan: sang raja muda memberikan kuda kayu itu kepada Bruna kecil."""
    malam8_(m, T, KN8 + V(-1, 2, 2), .16, 5)
    k = ease(70.2, 70.9, T)
    y = -pi / 2 + .45
    v = napas(_ubah("lutut", condong=(.16, 0), kiri=(-.50, 1.0, .5), kanan=(.50, 1.0, .5)), T, .6)
    s1, s2 = .95, .56
    o1 = KN8 + V(.95, 0, 0)
    hr = lerp(o1 + V(-.55, .95, .30), KN8 + V(-.42, .86, .22), k)
    for d, kn in ((-1, False), (1, True)):
        v = raih(v, o1, y, s1, hr + V(.12, .04, .13 * d), "raja_dwarf", kn)
    sosok(m, T, "raja_dwarf", o1, y, v, s1, 0, 0, 0, dict(mahkota=0, rambut=COKELAT, senyum=.95, marah=0, sedih=.25, mata=.95, tunduk=.14, emas=0))
    l = .13 * abs(sin(2 * pi * 1.5 * (T - 69.6))) * (1 - .8 * ease(70.6, 71.2, T))
    o2 = KN8 + V(-.92, l, .10)
    y2 = pi / 2 - .35
    w = napas(_ubah("tegak", condong=(-.06, 0), kiri=(-.45, 1.9, .5), kanan=(.45, 1.9, .5)), 1.4 * T, .6, 3)
    for d, kn in ((-1, False), (1, True)):
        w = raih(w, o2, y2, s2, lerp(hr + V(-.35, .20, .20 * d), hr + V(-.14, .05, -.10 * d), k), "bruna", kn)
    sosok(m, T, "bruna", o2, y2, w, s2, 0, 0, 0, dict(senyum=1.0, tawa=.75 * ease(70.7, 71.0, T), buka=.45 * (1 - k), mata=1.2, marah=0, tunduk=-.10, angin=(0, .3 * l, 0), emas=0))
    kuda_kayu(m, hr, rot(.25), .62)
    for i in range(12):                                                        # serutan kayu di lantai
        a = 2.4 * i
        segi(m, KN8 + V(1.6 * sin(a) + .3, .04, .7 + .9 * cos(a)) + .11 * np.array([[-1, 0, -.4], [1, 0, -.4], [1, .15, .4], [-1, .12, .4]]) @ rot(a).T, CAT, (KREM, KHEKI)[i % 2])
    abu_api(m, T, BP + V(0, .8, -7.2), 1.6, 40, 0, 1.2, 5, .35, 4)
    debu_emas(m, T, KN8, 4, 40, 4, 3, .06, .05)


@di_efek
def e_kenang8_(T, eye):
    d = X.suar_diam(BP + V(0, 2.2, -7.4), 7, X.API_, .16 + .02 * sin(7 * T))
    return d + X.suar_diam(BP + V(-9, 5.4, -8), 6, X.EMAS_, .10)


# ---- berapa harga yang satu ini?
def tanya8_(m, T):
    harta_(m, T, KG8 + V(-1, 2.5, 3), .05, .9, debu_n=26)
    b = bicara(T) if T < 73.75 else 0
    w = napas(T_DW, T, .6, 2)
    w = raih(w, BK8, pi / 2, S_BN, BK8 + V(.55, 1.20 + .03 * sin(3 * T), .34), kanan=False)
    w = raih(w, BK8, pi / 2, S_BN, BK8 + V(.40, 1.05, -.42))
    sosok(m, T, "bruna", BK8, pi / 2, w, S_BN, 0, 0, 0, dict(punggung=1, buka=b, marah=0, sedih=.85, mata=1.15, senyum=-.15, tunduk=-.10, toleh=-.06, angin=(-.12, 0, .05), emas=0))
    v = napas(T_DW, T, .4)
    v = raih(v, KG8, -pi / 2, S_RJ, TGN8 + V(0, -.12, 0), "raja_dwarf")
    if not dekat_(m, KG8, .9, 1.9):
        _raja(m, T, v, -pi / 2, dict(senyum=0, emas=1.0, tunduk=.25))
    kuda_kayu(m, TGN8, rot(pi / 2 + .15), .66)
    r = np.random.default_rng(16).random((3, 40))
    p = TH + np.stack((-11 + 14 * r[0], 0 * r[0], -4 + 15 * r[1]), 1)
    bala(m, "dwarf", p, 6.2 * r[2], "tebas", T, 8, .86, 0, 3.5, 1.0)
    debu_emas(m, T, BK8, 4, 24, 4, 8)


PDM8 = (76.55, 77.75)


def tatap8_(m, T):
    """Ia menatapnya lama. Lalu emas di matanya padam."""
    k = 1 - ease(*PDM8, T)
    harta_(m, T, KG8 + V(-1, 2.5, 3), .04, .9, debu_n=20)
    g = ease(74.6, 75.6, T)
    hr = lerp(TGN8, KG8 + V(-.88, 1.72, .22), g)
    v = napas(_ubah("tegak", condong=(.04 + .06 * g, 0), kiri=(-.52, 1.02, .22), kanan=(.52, 1.02, .22)), T, .5)
    v[15:18] += 0
    v = raih(v, KG8, -pi / 2, S_RJ, hr + V(.02, -.12, .02), "raja_dwarf")
    v = raih(v, KG8, -pi / 2, S_RJ, lerp(KG8 + V(-.38, 1.05, -.6), hr + V(.04, .14, -.18), ease(75.2, 76.2, T)), "raja_dwarf", False)
    z = ease(77.4, 78.1, T)
    gt = .02 * sin(34 * T) * denyut(76.3, 77.7, T)
    a = _raja(m, T, v, -pi / 2, dict(senyum=-.25 + .35 * z, emas=k, sedih=.55 + .45 * (1 - k), tunduk=.26 - .06 * z + gt, buka=.22 * denyut(76.5, 77.6, T), mata=1.0 + .1 * (1 - k)))
    kuda_kayu(m, hr, rot(.75), .66)
    c = KG8 + S_RJ * V(-.62, 2.60, 0)                                          # emas keluar dari matanya sebagai debu
    if PDM8[0] < T < PDM8[1] + 1.6:
        for i in range(46):
            q = abs(sin(12.9 * i)), abs(sin(7.7 * i)), abs(sin(4.3 * i))
            t = T - PDM8[0] - 1.1 * q[0]
            if 0 < t < 1.3:
                p = c + V(-.05 - .5 * t * q[1], .05 + .35 * t + .3 * t * t, .16 * (-1) ** i + .55 * t * (q[2] - .5) * 2)
                m.ball(p, .032 * (1 - t / 1.3) * (.5 + q[1]), PIJAR, 3, n=6, m=4)
    if T > 77.75:                                                              # setetes air mata
        for d in (-1, 1):
            u = ((T - 77.75 - .2 * (d > 0)) / .9)
            if 0 < u < 1:
                bola(m, KG8 + S_RJ * V(-.665 + .02 * u, 2.50 - .42 * u, .20 * d), V(.030, .042, .030), PIJAR, eye3, 0, 7, 9, 7)


@di_efek
def e_tatap8_(T, eye):
    c = KG8 + S_RJ * V(-.60, 2.60, 0)
    return X.suar_diam(c, .8, X.EMAS_, .14 * (1 - ease(*PDM8, T))) + X.cincin_suar(c, T - PDM8[1] + .1, 1.5, X.EMAS_, .8, .03)


# ---- pilar di bawah hartanya
def pilar8_(m, T):
    """Ia menunjuk pilar di bawah hartanya. Greed berhenti tersenyum."""
    harta_(m, T, LUB + V(3, 6, 8), .06, .9, debu_n=30)
    y = ke(KG8, LUB)
    u = ease(78.5, 78.95, T)
    v = napas(_ubah("tegak", condong=(.06, 0), kiri=(-.52, 1.02, .22), kanan=(.52, 1.02, .22)), T, .5)
    v = raih(v, KG8, y, S_RJ, lerp(KG8 + V(-.4, 1.1, -.2), KG8 + rot(y) @ V(1.25, 2.50, 1.05), u), "raja_dwarf")
    if not dekat_(m, KG8, 1.15, 1.8):
        _raja(m, T, v, y, dict(marah=.8, senyum=-.4, emas=0, sedih=0))
    ob = KG8 + rot(y) @ V(-1.75, 0, .5)
    if not dekat_(m, ob, 1.5, 1.6):
        sosok(m, T, "bruna", ob, y, napas(T_DW, T, .5, 2), S_BN, 0, 0, 0, dict(punggung=1, marah=.5, angin=(.1, 0, .2), emas=0))
    _raksasa_jauh(m, T, RK8 + V(-11.0, 0, 0), .7)
    k = ease(79.9, 80.2, T)                                                    # Greed sadar
    serakah(m, T, LUB + V(0, Y_PG + 7.35 * .9, .45), .35, dict(senyum=.9 - 1.5 * k, buka=.6 * k, mata=1.0 + .35 * k, marah=0, tunduk=.10, alis=.8 * k), _ubah("tegak", pinggul=(0, 1.0, 0), condong=(-.10 * k, 0), kiri=(-1.0, 1.28 + .5 * k, .52), kanan=(1.0, 1.28 + .5 * k, .52)))


def perintah8_(m, T):
    """Hancurkan. Semuanya."""
    harta_(m, T, KG8 + V(-1, 2.5, 3), .05, .9, debu_n=26)
    _kerja_belakang(m, T, 40)
    b = bicara(T) if T < 82.2 else 0
    y = -pi / 2 + .75
    k = ease(81.45, 81.65, T)
    v = napas(_ubah("tegak", condong=(.03 + .05 * k, 0), kiri=(-.60, 1.12, .30), kanan=(.52, 1.02, .22)), T, .6)
    hr = KG8 + rot(y) @ V(.30, 1.42, .60)                                      # kuda kayu didekap di dada
    v = raih(v, KG8, y, S_RJ, hr + rot(y) @ V(.16, .06, -.06), "raja_dwarf")
    v = raih(v, KG8, y, S_RJ, lerp(hr + rot(y) @ V(-.20, .10, .0), KG8 + rot(y) @ V(-.85, 1.55, .55), k * (1 - ease(82.5, 82.9, T))), "raja_dwarf", False)
    _raja(m, T, v, y, dict(marah=.85, buka=b, senyum=-.2, emas=0, sedih=.1, tunduk=-.02 + .05 * k, toleh=-.25))
    kuda_kayu(m, hr, rot(y + 1.2), .60)
    a = ease(82.25, 82.6, T)
    o = BK8 + V(-.45, 0, .75)
    w = napas(T_DW, T, .5, 2)
    w = lerp(w, _ubah("tegak", kiri=(-.42, 2.05, -.12), kanan=(.42, 2.05, -.12)), ease(82.5, 82.95, T))
    sosok(m, T, "bruna", o, pi / 2 - .85, w, S_BN, 0, 0, 0, dict(punggung=1, marah=.25 + .4 * a, sedih=.3 * (1 - a), senyum=.25 * a, mata=1.05, tunduk=.10 * denyut(82.2, 82.7, T) - .02, toleh=.45 * (1 - a), angin=(-.1, 0, .05), emas=0))


# ---- Bruna mengangkat kedua kapaknya
ST8 = LUB + V(4.75, 0, .0)                                                     # titik pijak saat menebas pilar
RS8 = LUB + V(-3.2, 0, 11.4)                                                   # raksasa mengejar dari samping
B_ANGKAT = _ubah("siaga", pinggul=(0, 1.22, -.06), condong=(-.22, 0), puntir=0, kiri=(-1.02, 2.45, -.05), kanan=(1.02, 2.45, -.05), arah=(.46, .85, -.30))
B_SIAP = _ubah("siaga", pinggul=(0, 1.06, .0), condong=(.10, 0), puntir=0, kiri=(-.72, 1.30, .38), kanan=(.72, 1.30, .38), arah=(.30, .75, .60))
B_TEBAS = _ubah("t_hantam", pinggul=(0, .92, .30), kiri=(-.40, 1.22, 1.12), kanan=(.40, 1.22, 1.12), arah=(-.20, .10, 1))
POSE_B = dict(lebar=_ubah("siaga", pinggul=(0, 1.12, 0), condong=(-.06, 0), puntir=0, kiri=(-1.20, 1.90, .20), kanan=(1.20, 1.90, .20), arah=(.90, .55, .05)), angkat=B_ANGKAT, siap=B_SIAP, tebas=B_TEBAS, tahan=_ubah("t_hantam", pinggul=(0, .96, .22), condong=(.42, 0), kiri=(-.44, 1.10, 1.02), kanan=(.44, 1.10, 1.02), arah=(-.18, .05, 1)))


@lru_cache(None)
def _pegas_b(nama, *k):
    f = kunci_pose(*[(t, POSE_B[p] if p in POSE_B else p) for t, p in k])
    return Pegas(f, k[0][0], k[-1][0], 2.3, .62)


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


def _getar(T, a=85.35, b=87.0):
    return ease(a, a + .3, T) * (1 - .7 * ease(b - .6, b, T))


def angkat8_(m, T):
    """Bruna mengangkat kedua kapaknya, dan gunung bergetar."""
    g = _getar(T)
    harta_(m, T, LUB + V(3, 5, 2), .06 + .05 * g, .9, getar=.07 * g, debu_n=30)
    v = _pegas_b("angkat", (82.6, "siap"), (83.25, "siap"), (83.62, "lebar"), (84.10, "angkat"), (88, "angkat"))(T)
    v = napas(v, 1.3 * T, .5)
    v[0] += .012 * sin(50 * T) * g
    o = ST8 + V(3.6, 0, .4)
    u = ease(83.5, 85.6, T)
    sosok(m, T, "bruna", o, -pi / 2, v, .95, 0, 0, 1.0, dict(bumi=u, marah=.75, mata=1.05 + .15 * u, senyum=-.35, buka=.35 * ease(85.3, 85.6, T), tunduk=-.05, angin=(.3 * u, 1.0 * u, 0), emas=0))
    batu_naik(m, T, o, u)
    _raksasa_jauh(m, T, RS8 + V(-1.5, 0, 3.5), 2.1, _pegas8("noleh", (82.6, "raung"), (84.6, "raung"), (85.6, "berat"), (86.7, "rebut"), (90, "rebut"))(T))
    r = np.random.default_rng(8).random((4, 60))                               # debu dan kerikil rontok dari langit-langit
    for i in range(60):
        t = T - 85.45 - 1.5 * r[0, i]
        if 0 < t < 2.2:
            p = LUB + V(-9 + 24 * r[1, i], 17 - 5 * t * t, -10 + 20 * r[2, i])
            if p[1] > .1 and np.linalg.norm(p - m.eye) > 3:
                bola(m, p, (.10 + .22 * r[3, i]) * V(1, .8, .9), CAT, rot(6 * t + i), .02, (BESI, ABU)[i % 2], 6, 5)
    k = ease(85.4, 85.7, T)
    serakah(m, T, LUB + V(.07 * g * sin(47 * T), Y_PG + 7.35 * .9, .45), .9, dict(senyum=-.6, buka=.5 * k, mata=1.3, marah=0, alis=.9), _ubah("tegak", pinggul=(0, 1.0, 0), condong=(.10 * k * sin(20 * T), 0), kiri=(-1.0, 1.7, .52), kanan=(1.0, 1.7, .52)))


@di_efek
def e_angkat8_(T, eye):
    o = ST8 + V(3.6, 0, .4)
    d = X.cincin_suar(o + V(0, .15, 0), T - 84.15, 5.0, X.EMAS_, .7, .05, (0, 1, 0)) + X.dinding_kejut(o + V(0, .05, 0), T - 85.42, X.EMAS_, 16, 2.2, .9, 3)
    for i in range(3):
        d += X.debu_(o + V(3.4 * sin(2.1 * i + 2.2), 0, 3.4 * cos(2.1 * i + 2.2)), T - 85.45 - .25 * i, 1.3, T, i)
    return d


# ---- satu tebasan
LAMBAT.update(hantam8_=((87.5, 1), (88.20, 1), (88.28, .16), (89.15, .16), (89.27, 1), (90.2, 1)))
TBS8 = waktu("hantam8_", 88.36)


def hantam8_(m, T):
    """Satu tebasan ke pilar."""
    t = T - TBS8
    k = np.exp(-6 * max(0, t)) * (t > 0)
    harta_(m, T, LUB + V(4, 3, 2), .06 + .16 * k, .9, retak_=.45 * ease(TBS8, TBS8 + .55, T), getar=.10 * k, debu_n=20)
    v = _pegas_b("tebas", (86.5, "angkat"), (TBS8 - .16, "angkat"), (TBS8, "tebas"), (TBS8 + .5, "tahan"), (93, "tahan"))(T)
    u = ease(TBS8 - .62, TBS8 - .02, T)
    y = 1.25 * 4 * u * (1 - u) * .8
    o = lerp(ST8 + V(3.6, 0, .4), ST8, u) + V(0, y, 0)
    a = sosok(m, T, "bruna", o, -pi / 2, v, .95, 0, 0, 1.0, dict(bumi=1.0, marah=1.0, buka=.75 * (1 - ease(TBS8 + .3, TBS8 + .6, T)), mata=1.05, senyum=-.5, tunduk=-.05, angin=(1.1 * (1 - ease(TBS8 + .2, TBS8 + .7, T)), .3, 0), emas=0))
    batu_naik(m, T, ST8 + V(1.8, 0, .2), 1 - ease(TBS8, TBS8 + .5, T), 26, 1.6, 5.0, 3.6)
    c = LUB + V(2.75, 1.35, 0)
    if t > 0:
        serpih(m, c, t, 34, 8, 3, .30, ABU, 0.05, (.5, .7, .7))
        percik(m, c, t, 60, 10, 5, 3, .8, .07, 6)
    for i, q in enumerate((-.02, .02)):                                        # jejak tebasan kedua kapak
        d = (-1) ** i
        sabet(m, V(.9, 2.6, .55 * d), V(-2.2, -.3, .30 * d), o + V(0, 1.7, 0), TBS8 - .16, TBS8 + .02, T, 3, .42, .34)
    vr = _pegas8("kejar", (86.5, "rebut"), (TBS8 - .1, "rebut"), (TBS8 + .5, "berat"), (93, "berat"))(T)
    _raksasa_jauh(m, T, RS8 + V(-1.0, 0, 1.5), 2.0, vr)


@di_efek
def e_hantam8_(T, eye):
    c, t = LUB + V(2.9, 1.35, 0), T - TBS8
    d = X.pukulan(c, t, 3.6, X.EMAS_, 0, 100, arah=(1, .4, 0), benih=6, kilat=.24, laju=1.8) + X.cincin_suar(c, t - .01, 6.5, X.rupa_warna((1, .95, .85)), .7, .05, (1, .1, 0))
    return d + X.dinding_kejut(LUB + V(2, .06, 0), t, X.EMAS_, 18, 3.0, .9, 4) + X.debu_(LUB + V(1.6, 0, 3.6), t - .06, 2.0, T, 3)


def retak8_(m, T):
    """Hening. Retakan merayap naik di pilar."""
    k = ease(89.9, 90.75, T)
    harta_(m, T, LUB + V(2, 6, 4), .05, .9, retak_=.45 + .55 * k, getar=.03 * k, debu_n=30)
    r = np.random.default_rng(18).random((4, 40))
    for i in range(40):                                                        # kerikil dan koin jatuh satu-satu
        t = T - 89.6 - 1.6 * r[0, i]
        if 0 < t < 1.6:
            a = -1.2 + 2.4 * r[1, i]
            p = LUB + V(R_PG * .97 * sin(a), 7.0 - 4.9 * t * t, R_PG * .97 * cos(a))
            if p[1] > 0 and np.linalg.norm(p - m.eye) > 2:
                koin(m, p, V(sin(9 * t + i), .5, cos(8 * t + i)), .26, None, 2) if i % 2 else bola(m, p, .16 * V(1, .8, .9), CAT, rot(5 * t), .02, ABU, 6, 5)


def sadar8_(m, T):
    """Greed sadar gunung emasnya akan jatuh."""
    k = ease(90.75, 91.7, T)
    g = V(.05 * k * sin(47 * T), 0, .05 * k * cos(41 * T))
    harta_(m, T, SR8 + V(0, 1, 2), .05, .9, retak_=1.0, getar=.05 * k, debu_n=16)
    s = ease(90.95, 91.2, T)
    o = LUB + g + V(0, Y_PG + 7.35 * .9, .45)
    serakah(m, T, o, .10, dict(senyum=-.7, buka=.65 * s, mata=1.0 + .35 * s, marah=0, alis=1.0 * s, tunduk=.38 - .10 * s, sedih=.7 * s, toleh=.25 * sin(3.0 * T)), _ubah("tegak", pinggul=(0, 1.0, 0), condong=(.14, .05 * sin(9 * T)), kiri=(-1.0, 1.35 + .55 * s, .62), kanan=(1.0, 1.35 + .55 * s, .62)))
    for i in range(26):                                                        # koin mulai meluncur dari puncak
        z = (.9 * (T - 90.7) + .13 * i) % 1 * k
        a = 2.4 * i
        p = o + V((1.0 + 2.6 * z) * sin(a), -.15 - 2.0 * z + .2 * sin(pi * z), (1.0 + 2.6 * z) * cos(a))
        koin(m, p, V(sin(9 * T + i), .8, cos(8 * T + i)), .18, None, 1.6)
# ############################################################ babak 4: jatuh, tidur, pagi, dan bulu putih
RT8 = 91.93
PT8 = 1.15                                                                     # besar pintu hitam di dasar jurang


def _raksasa_jatuh(T, t0):
    t = max(0.0, T - t0)
    return .9 * t * t * 5.2


def runtuh8_(m, T):
    """Lantai terbuka. Raksasa itu jatuh."""
    t = T - RT8
    k = np.exp(-4 * max(0, t)) * (t > 0)
    tr = 4.6 * max(0, t - .20) ** 2 if t > .2 else 0.0                          # gunung emas ikut turun
    malam8_(m, T, LUB + V(0, 2, 0), .06 + .14 * k, 2)
    lantai_harta(m, T, RT8 - .05, 1.0)
    mir = .34 * ease(0, 1.3, t)
    em = .9 if t < .3 else max(.55, .9 - .20 * (t - .3))
    pilar_harta(m, T, None if t < .02 else t, 1.0, tr, mir, em, .05)
    if t > 0:                                                                  # pilar pecah berkeping-keping
        r = np.random.default_rng(3).random((6, 46))
        for i in range(46):
            a = 2 * pi * r[0, i]
            p0 = V(2.5 * sin(a) * r[5, i], .4 + 5.6 * r[1, i], 2.5 * cos(a) * r[5, i])
            p = LUB + p0 + V(3.4 * sin(a), 1.4 * r[2, i], 3.4 * cos(a)) * t - V(0, 6.5, 0) * t * t
            if p[1] > -66:
                kotak(m, p, (.7 + .9 * r[3, i], .6 + .8 * r[4, i], .8), CAT, (ABU, BESI, KHEKI)[i % 3], rot(3 * t + i) @ tilt(4 * t * r[2, i] + i), .06)
        n = 220                                                                # hujan koin
        q = np.random.default_rng(4).random((6, n))
        a, R = 2 * pi * q[0], 11.5 * np.sqrt(q[1])
        asal = LUB + np.stack((R * np.sin(a), Y_PG + 1.0 + 5.0 * (1 - R / 12), R * np.cos(a)), 1)
        laju = np.stack((3.0 * np.sin(a) * q[2], 1 + 5 * q[3], 3.0 * np.cos(a) * q[2]), 1)
        koin_terbang(m, T, asal, laju, RT8 + .15 + .9 * q[4], 9.5, .26, None, 6, 3.0)
    # raksasa terhuyung, mencakar udara, lalu jatuh
    tj = RT8 + .62
    y = _raksasa_jatuh(T, tj)
    v = _pegas8("jatuh", (91, "berat"), (RT8, "berat"), (RT8 + .45, "kena_muka"), (tj + .35, "raung"), (97, "raung"))(T)
    if y < 72:
        g = .10 * ease(tj - .4, tj + 1.6, T)
        raksasa_koin(m, T, LUB + V(-1.0 + 1.0 * g, -y, 7.0 - 14 * g), 2.4 + .8 * g, v, S_RK, buka=.9, marah=.2, mata=1.25)
    if y < 1 or tr < 40:
        serakah(m, T, LUB + V(0, -tr, 0) + (tilt(mir) @ roll(.6 * mir)) @ V(0, Y_PG + 7.35 * em - .25, .45), .7, dict(buka=.8, mata=1.4, marah=0, sedih=.8, senyum=-.6, alis=1), _ubah("tegak", pinggul=(0, 1.0, 0), condong=(-.3, .3 * sin(7 * T)), kiri=(-1.0, 2.1 + .3 * sin(13 * T), .4), kanan=(1.0, 2.1 + .3 * cos(13 * T), .4)))
    # Bruna melompat mundur ke tepi yang aman
    u = ease(RT8 - .05, RT8 + .95, T)
    A, B = ST8, LUB + V(19.6, 0, 2.6)
    o = lerp(A, B, u) + V(0, 4.6 * 4 * u * (1 - u) * .62, 0)
    if u < .98:
        w, rig = pose(campur(cuplik("NinjaJump_Start", .25 + .3 * u), cuplik("NinjaJump_Idle_Loop", T), ease(.1, .4, u)))
    else:
        w, rig = pose(campur(cuplik("NinjaJump_Land", max(0, T - RT8 - .95)), cuplik("Sword_Idle", T), ease(RT8 + 1.5, RT8 + 1.9, T)))
    sosok(m, T, "bruna", o, -pi / 2, w, .95, 0, 0, 1.0, dict(_rig=rig, marah=.6, mata=1.1, senyum=-.3, angin=(-.9 * (1 - u), .5 * (1 - u), 0), emas=0))
    # semua orang berhenti di tepi, melihat ke bawah
    r = np.random.default_rng(23).random((3, 90))
    a = 2 * pi * r[0]
    R = 18.7 + 5 * r[1]
    p = np.stack((R * np.sin(a), 0 * a, R * np.cos(a)), 1)
    k_ = np.linalg.norm(LUB + p - B, axis=1) > 1.8
    bala(m, "dwarf", LUB + p[k_], (a + pi)[k_], "diam", T, 8, .86, 14.0, 3.0)
    for i, (n, b) in enumerate((("ren", .10), ("kaito", -.14), ("lin", .34), ("sorrel", -.38), ("nib", .22))):
        c = LUB + V(18.4 * sin(b), 0, 18.4 * cos(b))
        orang(m, T, n, c, b + pi, "Crouch_Idle_Loop" if n == "nib" else "Idle_Shield_Loop" if n == "sorrel" else "Sword_Idle", T + i, dict(mata=1.2, buka=.3, tunduk=.25, marah=.1), sela=2.6)


@di_efek
def e_runtuh8_(T, eye):
    t = T - RT8
    d = X.ledakan_(LUB + V(0, 2.4, 0), t, 6.5, T, False, 3, False, .35) + X.dinding_kejut(LUB + V(0, .06, 0), t, X.EMAS_, 26, 4.0, 1.0, 5)
    for i in range(6):
        a = 1.05 * i
        d += X.debu_(LUB + V(13 * sin(a), -.5, 13 * cos(a)), t - .15 - .1 * i, 5.0, T, i)
    return d


# ---- Greed jatuh, masih meraih koin, sampai pintu hitam tertutup di belakangnya
def _jatuh_y(T):
    return -6.0 - 14.2 * (T - 95.4)


PTY8 = -62.0
TTP8 = 99.62                                                                   # daun pintu membanting tertutup


def pintu_rebah(m, T, c, buka, tutup, s):
    """Pintu hitam rebah di dasar jurang, menghadap ke atas, dengan dua daun pintu yang bisa tertutup."""
    n0 = len(m.v)
    pintu_hitam(m, T, V(0, 0, 0), 1.0, buka, s)
    w, h = 1.22 * s, 6.4 * s
    q = np.array([[V(x, y, .035) for x in np.linspace(-w, w, 5)] for y in np.linspace(0, h, 5)])   # muka lubang satu sisi, supaya tidak berkedip
    m.add(q, HITAM, 0, np.broadcast_to(V(0, 0, 1), q.shape), None, False)
    for d in (-1, 1):
        a = (1 - tutup) * 1.95 * d
        R = rot(a)
        e = V(w * d, 0, .50 * s)
        kotak(m, e + R @ V(-.5 * w * d, h / 2, .06 * s), (w, h, .22 * s), CAT, PLUM, R, .05 * s)
        for y in (.18, .5, .82):
            kotak(m, e + R @ V(-.5 * w * d, h * y, .20 * s), (w * 1.0, .42 * s, .12 * s), CAT, ARANG, R, .04 * s)
        for i in range(3):
            tanduk(m, e + R @ V(-.5 * w * d, h * (.18 + .32 * i), .24 * s), R @ V(0, 0, 1), V(0, 0, 0), .55 * s, .16 * s, ARANG, 4, 6, .02 * s)
    for i in range(n0, len(m.v)):
        z = m.v[i] = np.array(m.v[i], "f4")
        p = z[:, :3] - V(0, h / 2, 0)
        z[:, :3] = p @ tilt(-pi / 2).T + c
        z[:, 3:6] = z[:, 3:6] @ tilt(-pi / 2).T


def jatuh8_(m, T):
    """Greed jatuh, tangannya masih meraih koin, sampai pintu hitam tertutup."""
    suasana(m, T, LUB + V(0, _jatuh_y(min(T, 99.0)) + 3, 0), .07, 0)
    kubah(m, 2)
    y = _jatuh_y(T)
    dasar = LUB + V(0, PTY8, 0)
    # dasar jurang: batu gelap dan cahaya ungu
    putar(m, dasar + V(0, -1.6, 0), [.02, R_LUB + .5], [0, 0], CAT, PLUM, garis=0, n=33)
    for i in range(18):
        a = 2.4 * i
        R = 9.5 + 6 * abs(sin(3 * i))
        kristal(m, dasar + V(R * sin(a), -1.6, R * cos(a)), unit(V(.4 * sin(a), 1, .4 * cos(a))), 2.5 + 3 * abs(sin(5 * i)), .7, 0, .06) if False else tanduk(m, dasar + V(R * sin(a), -1.7, R * cos(a)), unit(V(-.3 * sin(a), 1, -.3 * cos(a))), V(0, 0, 0), 3.0 + 4 * abs(sin(5 * i)), 1.1, ARANG, 4, 7, .06)
    tt = ease(TTP8 - .55, TTP8, T) ** 2.2
    pintu_rebah(m, T, dasar, 1.0 - tt, tt, 2.6)
    # Greed terlentang di udara
    s = TINGGI[SERAKAH] * 1.25
    p = LUB + V(.5 * sin(1.7 * T), y, .4 * cos(1.4 * T))
    if y > PTY8 - 5 and tt < .8:
        e = [1.25 + .35 * sin(9 * T + d) for d in (0, 2)]
        v = _ubah("udara", pinggul=(0, 1.35, 0), condong=(.10, 0), puntir=.25 * sin(3 * T), kiri=(-.70, 1.9 + .3 * sin(8 * T), e[0]), kanan=(.70, 1.9 + .3 * cos(9 * T), e[1]))
        v[6:9], v[9:12] = V(-.35, .35 + .2 * sin(10 * T), .45), V(.35, .35 + .2 * cos(10 * T), .45)
        sosok(m, T, f"dosa{SERAKAH}", p - V(0, 1.35, 0), .25 * sin(.9 * T) + pi * 0, v, s, -pi / 2 + .30, 0, 0, dict(buka=.65, mata=1.35, marah=0, sedih=.6, alis=1.0, senyum=-.5, lirik=(.6 * sin(5 * T), .3)))
    n = 170                                                                    # koin berjatuhan bersamanya
    q = np.random.default_rng(41).random((6, n))
    a = 2 * pi * q[0] + .3 * T
    R = 1.3 + 7.5 * np.sqrt(q[1])
    yy = y + (q[2] - .42) * 30 + (1.6 * q[3] - .8) * (T - 95.4)
    P = LUB + np.stack((R * np.sin(a), yy, R * np.cos(a)), 1)
    k = (yy > PTY8 + 1) & (np.linalg.norm(P - m.eye, axis=1) > 2.6) & (yy > -66)
    w = 4 + 6 * q[4]
    if k.any():
        koin(m, P[k], np.stack((np.sin(w * T + 6 * q[5]), np.cos(w * T + 6 * q[5]), np.sin(5 * T + 6 * q[0])), 1)[k], (.17 + .10 * q[3])[k], None, 2.6)
    t = T - TTP8
    if t > 0:                                                                  # sisa koin memantul di atas pintu yang tertutup
        r = np.random.default_rng(9).random((5, 40))
        z = np.maximum(0, t - 1.0 * r[0])
        h = np.abs(np.cos(5.5 * z)) * 3.0 * np.exp(-2.6 * z) + 1.95
        jt = np.where(t < 1.0 * r[0], 22 * (1.0 * r[0] - t), 0)
        P = dasar + np.stack((5.4 * (r[1] - .5), h + jt - .0, 9 * (r[2] - .5)), 1)
        koin(m, P, np.stack((np.sin(9 * z), 1.2 + 0 * z, np.cos(8 * z)), 1) * np.exp(-z)[:, None] + V(0, 1, 0), .24, None, 2.0)
    serpih_ = 0 < t < 1.0
    if serpih_:
        serpih(m, dasar + V(0, 1.8, 0), t, 20, 9, 5, .35, ARANG, None, (0, 1, 0))


@di_efek
def e_jatuh8_(T, eye):
    c = LUB + V(0, PTY8 + 1.8, 0)
    t = T - TTP8
    d = X.suar_diam(c, 9, X.UNGU_, .16 * (1 - ease(TTP8 - .4, TTP8, T)) + .03)
    return d + X.dinding_kejut(c, t, X.UNGU_, 17, 2.4, .8, 3) + X.cincin_suar(c + V(0, .3, 0), t, 12, X.UNGU_, .8, .06, (0, 1, 0)) + X.debu_(c + V(0, -1, 4), t, 5, T, 2) + X.debu_(c + V(3, -1, -3), t - .04, 5, T, 4)


# ---- malam itu mereka miskin, dan akhirnya mereka tidur
TD8 = KT + V(0, 0, -44.0)


@lru_cache(None)
def _letak_tidur():
    r = np.random.default_rng(29).random((4, 150))
    p, y = [], []
    for i in range(150):
        x = (-1 if i % 2 else 1) * (1.7 + 6.2 * r[0, i] ** 1.4)
        z = 7.0 - 1.02 * (i // 2) + .4 * r[1, i]
        p.append((x, 0, z)), y.append((-pi / 2 if x > 0 else pi / 2) + 1.1 * (r[2, i] - .5) + (.7 if x < 0 else -.7) * -.6)
    return np.array(p), np.array(y), r


def _tidur(m, T, n, o, yaw, i=0, s=None, r=None, miring=.0, sela=1.6):
    """Tidur sambil duduk: kepala terkulai, dada naik turun."""
    if dekat_(m, o, sela, .8):
        return
    w, rig = pose(cuplik("Sitting_Idle_Loop", .3 + .1 * i))
    w, rig = w.copy(), dict(rig)
    a = sin(2 * pi * .22 * T + 1.3 * i)
    rig["D"] = rot(0) @ rig["D"] @ tilt(.05 + .045 * a) @ roll(miring)
    rig["H"] = rig["D"] @ tilt(.02 + .05 * a) @ roll(1.1 * miring + .10 * sin(2.3 * i))
    for j, d in ((12, -1), (15, 1)):                                           # tangan terkulai di pangkuan
        w[j:j + 3] = V(.24 * d, .98 + .02 * a, .62)
    dn = {"nib": "goblin", "raja": "raja_dwarf"}.get(n, n)
    s = s or {"nib": .84, "raja": .96, "bruna": .88, "dwarf": .86}.get(n, 1.05)
    return sosok(m, T, dn, o - V(0, .50 * s, 0), yaw, w, s, 0, 0, 0, dict(dict(_rig=rig, mata=.0, marah=0, sedih=.12, senyum=.45, emas=0), **(r or {})))


def tidur8_(m, T):
    """Malam itu kaum dwarf miskin. Dan akhirnya, mereka tidur."""
    malam8_(m, T, TD8 + V(0, 2.4, 3), .05, 2)
    p, y, r = _letak_tidur()
    d = np.linalg.norm(TD8 + p + V(0, 1, 0) - m.eye, axis=1)
    for i in np.argsort(d)[:34]:
        if d[i] > 15:
            break
        if d[i] < 3.6:
            continue
        _tidur(m, T, "dwarf", TD8 + p[i], y[i], i, None, dict(rupa=int(12 * r[3, i]), telanjang=1), .22 * (-1) ** i)
        if d[i] < 6 and d[i] > 1.6:
            for e in (-1, 1):                                                  # perban di tangan mereka
                q = TD8 + p[i] - V(0, .43, 0) + .86 * (rot(y[i]) @ V(.24 * e, 1.0, .72))
                _luka_tangan(m, T, q, .0) if False else None
    j = d > 15
    bala(m, "dwarf", TD8 + p[j] - V(0, .43, 0), y[j], "duduk", .4 * T, 3, .86, 0, 2.0, waras=True)
    _tidur(m, T, "raja", TD8 + V(-1.05, 0, 2.6), .42, 3, None, dict(telanjang=1), .10)          # sang raja dan putrinya tidur bersandar
    _tidur(m, T, "bruna", TD8 + V(.12, 0, 2.75), .10, 5, None, dict(punggung=0), .34)
    kuda_kayu(m, TD8 + V(-.70, .52, 3.55), rot(.9), .62)
    for i, q in enumerate(((-.9, 3.1), (.3, 3.3), (-2.6, 1.2), (2.4, 1.6))):   # napas tidur: gelembung kecil naik
        for k in range(2):
            z = (.28 * T + .5 * k + .23 * i) % 1
            a = TD8 + V(q[0] + .25 * sin(5 * z), 2.0 + 1.3 * z, q[1])
            if np.linalg.norm(a - m.eye) > 1.5:
                m.ball(a, .012 + .075 * sin(pi * z) ** .8, PIJAR, 7, n=9, m=7)


@di_efek
def e_tidur8_(T, eye):
    return X.suar_diam(TD8 + V(-6.4, 7.6, -1.0), 5, X.API_, .10) + X.suar_diam(TD8 + V(6.4, 7.6, -1.0), 5, X.API_, .10)


# ---- tiga senjata baru
KT8_ = (106.95, 107.62)


def _tiga_senjata(m, T, u):
    """Pedang api, pedang es, dan tongkat, tertancap di balok batu."""
    c = BP + V(0, 0, 1.55)
    kotak(m, c + V(0, .22, 0), (3.7, .44, .8), CAT, BESI, garis=.05)
    kotak(m, c + V(0, .46, 0), (3.4, .10, .62), CAT, EMAS, garis=.03)
    bilah_api(m, c + V(-1.25, 2.45, 0), V(0, -1, 0), T, .10 + .9 * u)
    bilah_es(m, c + V(1.25, 2.25, 0), V(0, -1, 0), T, .10 + .9 * u)
    from shaolin import tongkat
    tongkat(m, c + V(0, 1.9, -.05), V(0, 1, 0), T, sihir=u)
    for i in (-1, 0, 1):                                                       # ukiran batu Bruna di pangkalnya
        bola(m, c + V(1.25 * i, .56, .30), V(.12, .07, .10), CAT, eye3, .02, (JINGGA, TOSCA, KUNING)[i + 1], 9, 6)


def tempa8_(m, T):
    """Menjelang pagi, Bruna selesai menempa tiga senjata baru."""
    k = max([0.0] + [np.exp(-7 * (T - q)) for q in KT8_ if T >= q])
    malam8_(m, T, BP + V(0, 2, 1), .08 + .14 * k, 5)
    u = ease(108.15, 108.75, T)
    v = _pegas_b("tempa", (105.5, "tA"), (KT8_[0] - .16, "tA"), (KT8_[0], "tB"), (KT8_[0] + .12, "tB"), (KT8_[1] - .18, "tA"), (KT8_[1], "tB"), (KT8_[1] + .20, "tB"), (108.3, "tC"), (111, "tC"))(T)
    o = BP + V(-.10, 0, -1.55)
    v = napas(v, T, .5)
    a = sosok(m, T, "bruna", o, .06, v, .92, 0, 0, 0, dict(marah=.35 * (1 - u), senyum=-.1 + .75 * u, mata=1.0, tunduk=.22 * (1 - u) - .04 * u, emas=0, telanjang=1))
    D = unit(v[18:21])
    palu(m, a[1], unit(rot(.06) @ D), .95, .75)
    if T < 108.0:                                                              # sepotong logam membara di landasan
        kotak(m, LND + V(-.1, .09, .02), (1.1, .07, .16), PIJAR, 0, garis=.02)
    for q in KT8_:
        percik(m, LND + V(.0, .15, .05), T - q, 44, 7.5, 3, 0, .7, .055, 7)
    abu_api(m, T, BP + V(0, .8, -7.2), 1.8, 50, 0, 1.3, 5, .4, 4)
    for i in range(5):
        nyala(m, BP + V(-1.6 + .8 * i, .9, -7.7), 1.5 + .3 * sin(3 * i), T, i, warna=0)


TMP_A = _ubah("siaga", pinggul=(0, 1.2, 0), condong=(-.06, 0), puntir=.2, kiri=(-.42, 1.22, .72), kanan=(.72, 2.62, -.05), arah=(.15, .75, -.65))
TMP_B = _ubah("siaga", pinggul=(0, 1.08, .06), condong=(.26, 0), puntir=-.15, kiri=(-.42, 1.15, .75), kanan=(.32, 1.50, .92), arah=(-.12, .02, 1))
TMP_C = _ubah("tegak", condong=(-.04, 0), kiri=(-.80, 1.18, .30), kanan=(.72, 1.55, .45), arah=(.12, 1, .05))
POSE_B.update(tA=TMP_A, tB=TMP_B, tC=TMP_C)


@di_efek
def e_tempa8_(T, eye):
    d = X.suar_diam(BP + V(0, 2.0, -7.4), 7, X.API_, .16 + .02 * sin(7 * T))
    for i, q in enumerate(KT8_):
        d += X.pukulan(LND + V(0, .15, .05), T - q, 1.4, X.API_, 0, 30, benih=i, kilat=.3)
    return d


# ---- ia mengambil kapaknya dan ikut
IK8 = GG + V(0, 0, 0)


def _tinggi_tangga(z):
    """Permukaan pelataran, anak tangga, lalu tanah di depan gerbang."""
    if z < 7.6:
        return 0.0
    if z > 34.4:
        return -5.8
    n = max(0.0, (z - 7.8) / 2.2)                                              # anak tangga ke-i; pindah anak tangga dihaluskan
    i, f = int(n), n % 1
    return .3 * ease(7.6, 8.0, z) - .5 * min(11, i + ease(.72, 1.0, f))


def balairung_pagi(m):
    """Balairung di balik gerbang, tanpa cahaya emas lagi: tiang batu, panji, dan lentera."""
    kotak(m, GG + V(0, 17.6, .40), (25.4, 35.4, .5), CAT, NAVY, garis=0)
    for i, x in enumerate((-10.6, -6.4, 6.4, 10.6)):
        _tiang_dwarf(m, GG + V(x, 0, 1.4), 22, 1.5, ABU if i % 3 else BESI)
    a = np.linspace(0, pi, 13)
    for r_, v, w in ((6.4, 12.5, KHEKI), (5.4, 11.3, EMAS)):
        q = [GG + V(r_ * cos(b), v * sin(b) ** .8 + .2, .9) for b in a]
        for x, y in zip(q, q[1:]):
            m.rod(x, y, .42 if w == KHEKI else .16, CAT, w, 6)
    for x, w in ((-8.5, MERAH_BARA), (8.5, TIRUS), (0, BATA)):
        y0, y1, b = (16, 7, 1.2) if x else (10.6, 4.2, 1.6)
        kotak(m, GG + V(x, .5 * (y0 + y1), .9), (2 * b, y0 - y1, .24), CAT, w, garis=.06)
        h = .5 * (y0 + y1)
        for p, q in (((-.75, -1.3), (0, 1.5)), ((0, 1.5), (.75, -1.3))):
            m.rod(GG + V(x + p[0], h + p[1], 1.08), GG + V(x + q[0], h + q[1], 1.08), .13, CAT, EMAS, 6)
    for x in (-3.6, 3.6):
        lampu_gantung(m, GG + V(x, 6.2, 2.0), 30, 1.0)


def _pagi(m, T, pusat, cahaya=.02):
    suasana(m, T, pusat, cahaya, 0)
    kubah(m, 8)
    balairung_pagi(m)


def ikut8_(m, T):
    """Bruna mengambil kedua kapaknya dan mengikuti mereka keluar."""
    _pagi(m, T, GG + V(0, 0, 14), .03)
    daun_pintu(m, T, 1.0)
    z = 14.8 + 2.2 * (T - 109.7)
    for i, (n, x, dz) in enumerate((("ren", -1.65, .6), ("kaito", 1.65, .4), ("lin", 3.0, -.8), ("sorrel", -3.0, -.6), ("nib", -2.35, -1.7))):
        o = GG + V(x, _tinggi_tangga(z + dz), z + dz)
        orang(m, T, n, o, 0, "Walk_Loop", 1.15 * T + .3 * i, dict(marah=0, senyum=.5, mata=1.0, toleh=.0, sedih=0), senjata={"ren": .35, "kaito": .35}.get(n), v={"ren": _pedang_turun, "kaito": _pedang_turun}.get(n), sela=2.4)
    zb = 5.2 + 3.1 * max(0, T - 110.5)
    a = ease(110.0, 110.45, T) * (1 - ease(110.75, 111.1, T))
    o = GG + V(.25, _tinggi_tangga(zb), zb)
    jl = ease(110.75, 111.05, T)
    if not dekat_(m, o, 2):
        w, rig = pose(campur(cuplik("Idle_Loop", T), cuplik("Jog_Fwd_Loop", T), jl))
        w = w.copy()
        if a > .01:                                                            # kedua kapak terangkat dari lantai ke bahu
            for j, d in ((12, -1), (15, 1)):
                w[j:j + 3] = lerp(w[j:j + 3], V(.66 * d, 1.75, .35), a)
            w[18:21] = unit(V(.22, 1, -.25))
        sosok(m, T, "bruna", o, 0, w, .92, 0, 0, 1.0 if T < 110.95 else 0, dict(_rig=rig, senyum=.75, marah=0, mata=1.1, punggung=1 if T >= 110.95 else 0, angin=(0, .1, -.5 * jl), emas=0))
    # ayahnya dan seluruh kaum melambai dari gerbang
    lam = lambda i, f=5.0: _ubah("tegak", kiri=(-.52, 1.0, .2), kanan=(.72, 2.35 + .12 * sin(f * T + i), .25 + .14 * cos(f * T + i)))
    sosok(m, T, "raja_dwarf", GG + V(-1.9, 0, 3.4), .15, napas(lam(0), T, .5), 1.0, 0, 0, 0, dict(senyum=.6, sedih=.3, marah=0, mata=1.0, emas=0))
    for i in range(16):
        x = (-1) ** (i + 1) * (1.9 + 1.15 * ((i + (i % 2 == 0) * 2) // 2))
        sosok(m, T, "dwarf", GG + V(x, 0, 3.2 + .7 * sin(2.1 * i)), -.05 * x, napas(lam(i, 5 + .3 * (i % 3)), T, .6, i), .92, 0, 0, 0, dict(rupa=i, senyum=.8, marah=0, emas=0, telanjang=1, buka=.3 * (i % 3 == 0)))
    q = np.random.default_rng(3).random((2, 60))
    p = GG + np.stack((23 * (q[0] - .5), 0 * q[0], -.2 + 2.0 * q[1]), 1)
    bala(m, "dwarf", p, 0.0, "diam", T, 4, .90, 0, 3, waras=True)
    daun_gugur(m, T, GG + V(0, -3, 20), 15, 40, MERAHMUDA, .10, 14)


# ---- bulu putih dari langit yang cerah
BU8 = GN + V(0, .0, -82.0)
JTH8 = 115.25


def bulu_besar(m, p, R, s=1.0, merah=1.0):
    """Bulu putih besar yang ujungnya merah."""
    n = 15
    t = np.linspace(0, 1, n)
    lk = lambda u: V(0, .10 * sin(pi * u), 0)                                  # melengkung sedikit
    w = .17 * np.sin(pi * np.clip(t * .94 + .03, 0, 1)) ** .62 * (1 - .25 * t)
    P = lambda x, y, z: p + s * (R @ V(x, y, z))
    for d in (-1, 1):
        q = np.array([[P(d * w[i] * h, lk(t[i])[1] + .035 * h, -.62 + 1.30 * t[i] - .10 * h) for h in (0, .5, 1)] for i in range(n)])
        lembar(m, q[:10], CAT, KERTAS)                                         # putih, lalu ujung merah; keduanya hanya bertemu di satu garis
        lembar(m, q[9:], CAT, MERAH if merah else KERTAS)
    x = [P(0, lk(u)[1] + .012, -.92 + 1.60 * u) for u in np.linspace(0, 1, 9)]
    for a, b in zip(x, x[1:]):
        m.rod(a, b, .017 * s, CAT, KREM, 6)
        m.rod(a, b, .030 * s, 3, 0, 6)


def _lintas_bulu(T):
    """Letak dan arah bulu yang melayang turun berayun."""
    u = float(np.clip((T - 112.2) / (JTH8 - 112.2), 0, 1))
    y = .08 + 15.0 * (1 - u) ** 1.25
    a = 5.2 * (T - 112.2)
    k = min(1.0, (1 - u) * 3)
    p = BU8 + V(1.7 * k * sin(.62 * a), y, 2.5 + 1.0 * k * cos(.5 * a))
    R = rot(.9 + .5 * k * sin(.4 * a)) @ roll(.75 * k * cos(.62 * a)) @ tilt(.45 * k * sin(.62 * a))
    return p, R


def _rombongan_pagi(m, T, atas=0.0, bawah=0.0, buka=0.0, sela=1.9, jalan=0.0):
    L = (("ren", -2.62, -.7), ("kaito", 1.30, .4), ("lin", .42, -1.0), ("sorrel", 2.35, -.7), ("nib", .02, 1.0), ("bruna", -1.22, .5))
    for i, (n, x, z) in enumerate(L):
        o = BU8 + V(x, 0, z - jalan)
        if dekat_(m, o, sela, 1.5):
            continue
        k = campur(cuplik("Walk_Loop", 1.1 * T + .3 * i), cuplik("Idle_Loop", T + .7 * i), ease(112.7 + .05 * i, 113.1 + .05 * i, T))
        w, rig = pose(k)
        r_ = dict(_rig=rig, marah=0, senyum=-.05 - .3 * bawah, sedih=.35 * bawah, mata=1.05 + .2 * bawah, buka=buka * (.6 + .4 * (i % 2)), tunduk=-.42 * atas + .42 * bawah, angin=(.35, 0, .1), emas=0, punggung=1)
        if n in ("ren", "kaito", "lin"):
            for j in ("angin", "emas", "punggung"):
                r_.pop(j)
        if n == "nib":
            r_.update(telinga=.3 + .4 * bawah, tunduk=-.45 * atas + .25 * bawah)
        orang(m, T, n, o, 0, k, None, r_, {"ren": .02, "kaito": .02}.get(n), .92 if n == "bruna" else None, v={"lin": _tegak_lin, "ren": _pedang_turun, "kaito": _pedang_turun}.get(n), sela=sela)


def bulu8_(m, T):
    """Dari langit yang cerah, sehelai bulu putih jatuh ke kaki mereka."""
    _pagi(m, T, BU8 + V(0, 2, 1), .02)
    g = ease(114.3, 115.1, T)
    _rombongan_pagi(m, T, ease(112.9, 113.4, T) * (1 - g), g, .3 * denyut(113.0, 115.5, T), jalan=1.7 * max(0, 113.0 - T))
    p, R = _lintas_bulu(T)
    bulu_besar(m, p, R, 1.35 + .75 * ease(114.6, 113.0, T) if False else 1.35)
    daun_gugur(m, T, BU8 + V(0, 0, 2), 12, 22, MERAHMUDA, .08, 9)


@di_efek
def e_bulu8_(T, eye):
    p, _ = _lintas_bulu(T)
    return X.suar_diam(p, 1.3, X.rupa_warna((1, .97, .88)), .10)


def merah8_(m, T):
    """Ujungnya merah."""
    _pagi(m, T, BU8 + V(0, 1.5, 2), .02)
    a = ease(117.35, 118.0, T)
    _rombongan_pagi(m, T, a, 1 - a, .35 * denyut(117.3, 119.8, T))
    p, R = _lintas_bulu(JTH8 + 1)
    bulu_besar(m, p, R, 1.35)
    u = ease(118.0, 119.6, T)                                                  # bayangan sayap melintas di atas mereka
    daun_gugur(m, T, BU8 + V(0, 0, 2), 12, 22, MERAHMUDA, .08, 9)
    for i in range(9):                                                         # bulu lain ikut turun dari langit
        t = T - 117.7 - .20 * i
        if t > 0:
            q = BU8 + V(-4.2 + 1.05 * i + .6 * sin(2 * t + i), 9.5 - 2.6 * t - .5 * (i % 3), 1.2 + 1.4 * sin(1.9 * i))
            if q[1] > .1 and np.linalg.norm(q - m.eye) > 2.5:
                bulu_besar(m, q, rot(t + i) @ roll(.8 * sin(2 * t + i)) @ tilt(.5 * cos(2 * t + i)), .95, i % 2)


def senjata8_(m, T):
    """Tiga senjata baru menyala satu per satu."""
    malam8_(m, T, BP + V(0, 2, 1), .07, 5)
    u = ease(108.30, 108.75, T)
    o = BP + V(.62, 0, .35)
    v = napas(TMP_C, T, .6)
    a = sosok(m, T, "bruna", o, -.10, v, .92, 0, 0, 0, dict(marah=.1, senyum=.75, mata=1.05, tunduk=-.02, emas=0, telanjang=1))
    _tiga_senjata(m, T, u)
    for i in range(5):
        nyala(m, BP + V(-1.6 + .8 * i, .9, -7.7), 1.5 + .3 * sin(3 * i), T, i, warna=0)
    abu_api(m, T, BP + V(0, .8, -7.2), 1.8, 50, 0, 1.3, 5, .4, 4)


@di_efek
def e_senjata8_(T, eye):
    d = X.suar_diam(BP + V(0, 2.0, -7.4), 7, X.API_, .14)
    for i, w in enumerate((X.API_, X.EMAS_, X.ES_)):
        d += X.cincin_suar(BP + V(1.25 * (i - 1), 1.7, 1.55), T - 108.45 - .12 * i, 1.6, w, .6, .05)
    return d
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

S1 = (
    bidik("kepung8_", di(GG, (0, (-13, -1.0, 50), (0, 13, 0), 60, 5), (1.3, (-9.5, 1.5, 44), (0, 13.5, 0), 60, 2), (2.8, (-3.0, 5.0, 38), (0, 14, 0), 62, 0), (4.6, (8.5, 9.5, 33), (0, 13.5, 0), 62, -3)), "kepung8", tuple(GG + V(0, -3, 20)), 46, .05),
    bidik("buka8_", di(GG, (4.55, (4.6, -4.2, 51), (0, 12, 0), 58, -4), (6.1, (2.6, -3.6, 47.5), (0, 13, 0), 60, -1), (7.8, (-1.6, -2.0, 43), (0, 14.5, 0), 62, 3)), "malam8", tuple(GG + V(0, -4, 26)), 40, .05),
    bidik("senyum8_", di(KT, (7.7, (1.15, 1.95, 13.2), (-2.5, 1.62, 9.3), 52, 3), (9.0, (1.0, 1.85, 9.0), (-2.5, 1.62, 4.9), 52, 0), (10.4, (.8, 1.80, 4.8), (-2.4, 1.62, .4), 52, -3)), "kota8", tuple(KT + V(-1, 0, 4)), 26, .05),
    bidik("sambut8_", di(SB8, (10.35, (1.7, 1.9, 5.0), (.1, 1.75, 0), 50, 3), (11.6, (.7, 1.8, 4.6), (0, 1.75, 0), 50, 0), (12.95, (-.3, 1.8, 4.3), (0, 1.80, 0), 50, -2)), "kota8", tuple(SB8), 12, .08),
    bidik("mata8_", di(SB8, (12.88, (-.5, 2.0, 4.4), (0, 1.95, 0), 48, -2), (14.3, (-.25, 2.10, 3.7), (0, 2.10, 0), 46, 0), (15.4, (.0, 2.25, 3.2), (.02, 2.25, 0), 44, 1), (16.75, (.08, 2.30, 2.95), (.02, 2.30, 0), 44, 2)), "kota8", tuple(SB8), 12, .08),
    bidik("nib8_", di(NB8, (16.7, (1.0, 1.9, 6.4), (.10, 1.70, .2), 50, 3), (18.2, (.3, 1.8, 6.0), (.02, 1.62, .2), 50, 0), (20.2, (-.3, 1.7, 5.6), (.0, 1.6, .2), 50, -2)), "kota8", tuple(NB8), 12, .08),
    bidik("gali8_", di(GL8, (20.1, (-.9, 1.9, 3.0), (.42, 1.30, .70), 44, -4), (21.2, (-.8, 2.0, 3.5), (.32, 1.4, .5), 48, -2), (22.4, (.2, 4.2, 8.6), (0, 2.6, -4), 58, 0), (23.6, (1.6, 7.2, 12.6), (0, 4.4, -8), 60, 2), (25.2, (2.6, 8.6, 14.6), (0, 5.4, -9), 60, 3)), "tambang8", tuple(GL8), 26, .05),
)
S2 = (
    bidik("harta8_", di(TH, (25.15, (-9, 2.0, 15), (0, 9.5, -22), 60, 4), (26.7, (-4.5, 7.0, 9.5), (0, 13.5, -22), 60, 1), (28.1, (-1.4, 14.0, -1.0), (0, 17.2, -22), 56, 0), (29.45, (-.6, 18.6, -9.6), (0, 18.4, -22), 52, -2)), "harta8", tuple(TH + V(0, 4, -18)), 40, .05),
    bidik("serakah8_", di(SR8, (29.3, (1.9, 3.0, 5.6), (0, 2.5, -.4), 50, 3), (32.2, (.2, 2.9, 5.2), (0, 2.5, -.4), 50, 0), (35.1, (-1.7, 2.7, 5.4), (0, 2.6, -.4), 50, -2)), "harta8", tuple(SR8), 14, .08),
    bidik("jentik8_", di(SR8, (34.98, (1.8, 2.7, 4.6), (.35, 2.9, -.3), 48, -3), (35.9, (1.5, 2.9, 3.9), (.45, 3.0, -.3), 46, -1), (37.0, (1.2, 2.4, 5.0), (.2, 2.9, -.3), 52, 2)), "harta8", tuple(SR8), 14, .08),
    bidik("bangkit8_", di(TH, (36.95, (-4.0, 1.3, 15.6), (0, 6.4, -12), 60, 4), (38.6, (-2.0, 1.4, 16.2), (0, 6.6, -11.5), 60, 1), (40.3, (1.2, 1.5, 16.6), (0, 7.2, -11.5), 62, -1), (41.35, (2.2, 1.6, 17.4), (0, 7.6, -11.5), 62, -3)), "harta8", tuple(TH + V(0, 2, -5)), 34, .05),
    bidik("raksasa8_", busur((41.3, RK8 + V(0, 0, 6), -38, 13.5, 2.2, RK8 + V(0, 7.2, 1), 60, -4), (42.6, RK8 + V(0, 0, 7), -16, 14.5, 1.8, RK8 + V(0, 7.4, 3), 62, 0), (44.5, RK8 + V(0, 0, 8), 12, 15.5, 2.4, RK8 + V(0, 7.4, 4), 62, 3)), "harta8", tuple(TH + V(0, 2, -4)), 34, .05),
    bidik("ren8_", busur((44.4, RK8 + V(-1, 0, 4), 22, 20.0, 3.2, RK8 + V(-1.4, 6.6, 4), 62, 4), (45.15, RK8 + V(-1, 0, 4), 6, 17.6, 4.8, RK8 + V(-1.7, 6.8, 4), 62, 1), (45.95, RK8 + V(-1, 0, 4), -8, 17.4, 5.2, RK8 + V(-1.6, 6.8, 4), 62, -1), (47.45, RK8 + V(-.5, 0, 4), -28, 19.5, 3.0, RK8 + V(-.8, 6.8, 4), 62, -4)), "harta8", tuple(TH + V(0, 2, -4)), 34, .03, (), ((45.12, 46.0),)),
    bidik("kaito8_", busur((47.3, TH + V(2.0, 0, 0), -14, 13.4, 1.8, TH + V(1.2, 4.4, -3), 60, -4), (48.5, TH + V(1.6, 0, 0), -4, 13.4, 2.0, TH + V(1.0, 4.4, -3), 60, -1), (50.0, TH + V(.6, 0, 0), 6, 16.4, 2.4, TH + V(0, 6.2, -5), 62, 1), (51.4, TH + V(0, 0, 1), 10, 18.5, 5.0, TH + V(0, 4.4, -1), 62, 2), (52.3, TH + V(0, 0, 2), 14, 18.6, 5.2, TH + V(0, 3.8, 2), 62, 1), (52.95, TH + V(0, 0, 3), 17, 19.2, 5.0, TH + V(0, 3.4, 3), 62, -2)), "harta8", tuple(TH + V(0, 1, 0)), 34, .03, (), ((51.35, 52.3),)),
    bidik("palu8_", di(TG8, (52.85, (-1.8, 2.6, -6.4), (0, 2.1, 2), 56, 3), (54.2, (-.6, 3.3, -6.6), (0, 2.1, 4), 58, 0), (55.65, (.8, 4.6, -6.4), (0, 1.9, 5), 60, -3)), "harta8_", tuple(TG8 + V(0, 0, 4)), 26, .05),
    bidik("kerubut8_", busur((55.5, KR8, 34, 10.8, 8.6, KR8 + V(0, .8, .5), 60, 4), (56.6, KR8, 10, 10.2, 7.4, KR8 + V(0, 1.6, -.5), 60, 1), (57.8, KR8, -14, 10.4, 6.6, KR8 + V(0, 2.2, -1.0), 62, -1), (58.55, KR8, -28, 10.8, 7.2, KR8 + V(0, 1.4, 0), 62, 0), (59.35, KR8, -40, 11.6, 7.8, KR8 + V(0, 1.0, 0), 62, 1), (59.95, KR8, -48, 12.8, 8.6, KR8 + V(0, .8, 0), 62, 3)), "harta8", tuple(KR8), 26, .03, (), ((58.5, 59.4),)),
)
S3 = (
    bidik("bruna8_", di(BR8, (59.85, (7.4, 2.4, 1.8), (0, 1.7, 0), 52, 3), (61.4, (5.2, 2.1, 1.3), (0, 1.7, 0), 50, 1), (62.8, (4.0, 2.05, .9), (0, 1.75, 0), 48, 0), (64.35, (3.5, 2.05, .7), (.05, 1.62, 0), 48, -1)), "harta8k", tuple(BR8), 16, .05),
    bidik("jalan8_", di(TH, (64.2, (-2.4, 2.1, 14.6), (-3.2, 4.4, 2.0), 60, -3), (65.5, (.0, 2.0, 14.4), (-.9, 4.4, 2.0), 60, 0), (66.85, (2.6, 2.0, 13.4), (1.6, 3.4, 3.0), 58, 3)), "harta8", tuple(TH + V(0, 1, 2)), 26, .05),
    bidik("kuda8_", di(KG8, (66.7, (-1.2, 2.3, 7.4), (-1.0, 1.75, 0), 48, -2), (68.0, (-1.0, 2.2, 6.1), (-.80, 1.72, 0), 46, 0), (69.0, (-.8, 2.15, 5.3), (-.76, 1.72, .1), 44, 0), (69.8, (-.7, 2.15, 5.0), (-.76, 1.72, .1), 44, 1)), "harta8", tuple(KG8), 14, .08),
    bidik("kenang8_", di(KN8, (69.65, (-.6, 1.6, 6.6), (.02, 1.20, 0), 46, 2), (71.0, (-.1, 1.45, 6.0), (.02, 1.17, 0), 46, 0), (72.4, (.4, 1.4, 5.7), (.02, 1.15, 0), 46, -2)), "kenang8", tuple(KN8), 12, .10),
    bidik("tanya8_", di(KG8, (72.25, (1.5, 2.5, 3.5), (-1.25, 1.62, .05), 46, 2), (73.4, (1.1, 2.4, 3.2), (-1.30, 1.66, .05), 44, 0), (74.45, (.9, 2.35, 3.1), (-1.30, 1.68, .05), 44, -1)), "harta8k", tuple(BK8), 12, .08),
    bidik("tatap8_", di(KG8, (74.35, (-4.4, 2.2, 2.4), (-.1, 1.95, 0), 46, -2), (76.0, (-3.9, 2.3, 1.9), (-.1, 2.05, 0), 44, 0), (77.4, (-3.5, 2.4, 1.5), (-.05, 2.12, 0), 42, 1), (78.55, (-3.4, 2.4, 1.4), (-.05, 2.12, 0), 42, 1)), "harta8", tuple(KG8), 12, .08),
    bidik("pilar8_", [(t, tuple(e), tuple(q), f, b) for t, e, q, f, b in di(V(0, 0, 0), (78.4, KG8 + rot(ke(KG8, LUB)) @ V(1.5, 2.3, -5.0), LUB + V(.6, 4.2, 0), 54, 3), (79.35, KG8 + rot(ke(KG8, LUB)) @ V(1.6, 2.6, -4.2), LUB + V(.6, 4.6, 0), 50, 0), (80.15, TH + V(6.0, 8.0, -4.0), LUB + V(0, 11.5, 0), 48, -1), (80.85, TH + V(4.6, 13.4, -8.5), LUB + V(0, 15.4, .4), 44, -2))], "harta8", tuple(TH + V(3, 2, -8)), 34, .05),
    bidik("perintah8_", di(KG8, (80.75, (-2.2, 2.2, 5.6), (-.55, 1.95, .1), 46, 3), (81.9, (-1.9, 2.1, 5.1), (-.65, 1.95, .1), 46, 0), (83.2, (-1.7, 2.05, 5.4), (-1.0, 1.85, .2), 46, -2)), "harta8", tuple(KG8), 14, .08),
    bidik("angkat8_", busur((83.05, ST8 + V(3.6, 0, .4), -58, 4.4, 1.1, ST8 + V(3.5, 1.9, .4), 54, -4), (84.4, ST8 + V(3.5, 0, .4), -30, 5.8, 1.4, ST8 + V(3.3, 2.3, .4), 56, -1), (86.0, ST8 + V(3.2, 0, .2), 20, 8.0, 3.4, ST8 + V(2.3, 2.6, 0), 58, 2), (87.65, ST8 + V(3.0, 0, .2), 48, 8.8, 4.2, ST8 + V(1.7, 2.5, 0), 58, 4)), "harta8", tuple(ST8), 26, .05),
    bidik("hantam8_", busur((87.55, ST8 + V(3.0, 0, 0), 150, 8.0, 2.4, ST8 + V(2.7, 2.2, 0), 58, 4), (88.3, ST8 + V(-.2, 0, 0), 158, 7.0, 1.7, ST8 + V(-.5, 1.9, 0), 56, 1), (89.2, ST8 + V(-.2, 0, 0), 142, 7.0, 1.6, ST8 + V(-.5, 1.9, 0), 56, -1), (90.05, ST8 + V(-.2, 0, 0), 132, 7.8, 1.8, ST8 + V(-.6, 2.1, 0), 56, -2)), "harta8_", tuple(ST8), 24, .03, (), ((88.18, 89.2),)),
    bidik("retak8_", di(LUB, (89.95, (4.4, 1.2, 10.4), (.4, 2.6, 0), 54, 3), (90.35, (3.9, 1.4, 10.6), (.3, 3.0, 0), 54, 1), (90.8, (3.4, 1.8, 11.0), (.2, 3.8, 0), 54, 0)), "harta8", tuple(LUB + V(0, 0, 3)), 26, .05),
    bidik("sadar8_", di(LUB, (90.72, (1.8, 16.4, 6.6), (0, 15.9, .4), 48, -4), (91.3, (1.3, 16.8, 5.8), (0, 15.9, .4), 48, 0), (91.85, (.9, 17.2, 5.4), (0, 15.8, .4), 48, 4)), "harta8", tuple(LUB + V(0, 13, 1)), 14, .08),
)
S4 = (
    bidik("runtuh8_", di(LUB, (91.8, (19, 11, 24), (0, 4, 0), 60, 4), (92.8, (15, 17, 24), (0, 3, 1), 62, 0), (94.0, (9, 21, 23), (0, -3, 2), 62, -2), (95.65, (4, 24, 19), (0, -14, 1), 62, -3)), "harta8", tuple(LUB + V(0, 0, 4)), 36, .05),
    bidik("jatuh8_", [(t, tuple(LUB + V(*e)), tuple(LUB + V(*q)), f, b) for t, e, q, f, b in ((95.5, (1.6, _jatuh_y(95.5) + 7.4, 3.4), (0, _jatuh_y(95.5), 0), 56, 6), (96.5, (.6, _jatuh_y(96.5) + 7.8, 3.0), (0, _jatuh_y(96.5), 0), 56, 0), (97.5, (-.8, _jatuh_y(97.5) + 8.4, 2.6), (0, _jatuh_y(97.5), 0), 56, -6), (98.4, (-1.2, _jatuh_y(98.4) + 10.5, 2.8), (0, _jatuh_y(98.4) - 1, 0), 56, -8), (99.2, (-1.0, PTY8 + 19.5, 4.2), (0, PTY8, 0), 56, -6), (100.0, (-.6, PTY8 + 19.0, 5.6), (0, PTY8, 0), 56, -3), (101.4, (0, PTY8 + 17.0, 7.2), (0, PTY8, 0), 56, 0))], "gelap8", tuple(LUB + V(0, -40, 0)), 40, .05),
    bidik("tidur8_", di(TD8, (101.3, (4.6, 5.0, 13.5), (.4, .9, -2), 56, 3), (103.0, (2.4, 3.2, 10.8), (-.1, 1.0, .5), 54, 1), (104.8, (.6, 1.9, 8.6), (-.45, 1.20, 2.4), 46, 0), (106.55, (-.2, 1.6, 7.6), (-.48, 1.22, 2.6), 44, -1)), "tidur8", tuple(TD8), 22, .05),
    bidik("tempa8_", di(BP, (106.5, (2.4, 1.8, 2.3), (-.05, 1.65, -1.0), 48, 3), (107.3, (1.6, 1.8, 2.5), (0, 1.65, -.9), 48, 0), (108.12, (.9, 1.85, 2.9), (0, 1.70, -.9), 48, -2)), "tempa8", tuple(BP), 14, .08),
    bidik("senjata8_", di(BP, (108.08, (-1.3, 1.6, 6.6), (-.1, 1.75, 1.0), 48, 3), (108.9, (-.4, 1.8, 7.0), (0, 1.70, 1.0), 48, 0), (109.8, (.4, 1.9, 7.3), (0, 1.70, 1.0), 48, -1)), "tempa8", tuple(BP), 14, .08),
    bidik("ikut8_", di(GG, (109.7, (1.7, 1.9, 10.8), (.1, 1.55, 5.0), 50, -3), (110.6, (1.1, 1.3, 13.6), (.1, 1.4, 6.0), 50, 0), (111.4, (.2, -.6, 23.0), (0, .7, 10), 52, 1), (112.5, (-1.0, -2.6, 32.0), (0, .3, 14), 54, 3)), "fajar8", tuple(GG + V(0, -2, 12)), 30, .05),
    bidik("bulu8_", di(BU8, (112.35, (.6, .9, 7.4), (0, 6.8, 0), 60, 3), (113.3, (.3, 1.0, 7.6), (0, 5.2, .5), 60, 1), (114.4, (-.2, 1.5, 7.9), (0, 2.3, .8), 56, 0), (116.15, (-.6, 2.1, 7.4), (0, 1.35, 1.6), 50, -2)), "fajar8", tuple(BU8), 16, .06),
    bidik("merah8_", di(BU8, (116.1, (1.5, 1.6, 5.0), (.2, .10, 2.6), 42, -3), (117.25, (1.0, 1.3, 4.7), (.25, .10, 2.7), 40, 0), (118.1, (.5, 1.0, 7.4), (0, 2.6, .6), 54, 1), (119.9, (0, .8, 8.4), (0, 4.4, 0), 60, 0)), "fajar8", tuple(BU8), 16, .06),
)
SHOTS = (*S1, *S2, *S3, *S4, )


ISI = {s.name: globals()[s.name] for s in SHOTS}


def animate(m, t):
    ISI[m.shot](m, waktu(m.shot, t - GESER[m.shot]))


_BATAS = sorted((s.start if hasattr(s, "start") else s[1], s.name) for s in SHOTS)


def _efek(t, eye):
    n = [b for a, b in _BATAS if a <= max(t, 0) + 1e-6][-1]                    # sampel kabur gerak gambar pertama bisa jatuh sebelum detik 0
    t = max(t, 0)
    return EFEK[n](waktu(n, t - GESER[n]), eye) if n in EFEK else []


X.pasang(_efek)

CUES = [                                                                       # isyarat bawaan mesin; ski, wind, rumble tidak dipakai (terdengar seperti desis)
    (1.02, "thump"), (2.12, "thump"), (3.2, "thump"), (4.28, "thump"), (6.2, "chime"), (7.75, "step"), (8.27, "step"), (8.79, "step"),
    (9.31, "step"), (9.83, "step"), (14.2, "chime"), (17.02, "click"), (36.03, "chime"), (42.3, "thump"), (43.55, "thump"), (44.81, "pass"),
    (45.16, "thump"), (48.12, "pass"), (48.42, "thump"), (51.4, "crack"), (51.4, "thump"), (56.35, "thump"), (56.72, "thump"), (57.55, "thump"),
    (58.29, "pass"), (58.54, "thump"), (58.69, "chime"), (62.5, "chime"), (64.3, "step"), (64.8, "step"), (65.3, "step"), (65.8, "step"),
    (66.3, "step"), (69.75, "chime"), (77.72, "chime"), (83.4, "pass"), (88.16, "pass"), (88.36, "crack"), (88.36, "thump"), (91.93, "crack"),
    (91.93, "thump"), (99.62, "thump"), (106.95, "thump"), (107.62, "thump"), (108.42, "chime"), (108.54, "chime"), (108.66, "chime"), (110.25, "pass"),
    (110.72, "thump"), (110.95, "step"), (111.23, "step"), (111.51, "step"), (111.79, "step"), (112.07, "step"), (113.85, "chime"), (115.25, "chime"),
    (118.15, "pass"),
]


scene = Scene(length=119.8, fps=30, music=0.0, audio_start=0, shots=SHOTS, world=dunia, animate=animate, cast=tuple(K_.SPEC[k] for k in ("ren", "kaito", "guru", "lin")), shader=(Path(__file__).resolve().parent / "salju.glsl").read_text(encoding="utf-8"), cues=CUES)
