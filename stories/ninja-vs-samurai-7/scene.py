"""The Last War Between Ninja and Samurai (Part 7): Ren, Kaito, Lin, dan Sorrel si pemanah elf melawan Wrath di hutan elf yang terbakar. Cerita fiksi, serius.
Tempat: hutan elf yang damai (-6000,0,-1000), hutan yang sama saat terbakar (-7500), gerbang hutan (-9000), tepi tebing (-4500), gunung kaum dwarf (-10500)."""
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




LH, HX, GB, HE, GN = (V(x, 0, -1000.0) for x in (-6000.0, -7500.0, -9000.0, -4500.0, -10500.0))
SUNS.update(damai=((-0.42, 0.66, 0.62), 0.42, 0.0), bakar7=((-0.46, 0.46, 0.76), 0.80, 0.34), bakar7_=((0.46, 0.46, -0.76), 0.80, 0.34), bakar7k=((0.70, 0.44, 0.56), 0.80, 0.34), malam7=((0.42, 0.62, 0.66), 0.0, 0.60), malam7_=((-0.42, 0.62, -0.66), 0.0, 0.60), udara7=((0.40, 0.46, -0.79), 0.35, 0.55), gunung7=((-0.50, 0.50, 0.70), 0.10, 0.60))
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


def _pohon_elf(j):
    def g(m):
        r = np.random.default_rng(60 + j).random((4, 20))
        for d in range(7):                                                     # akar dan batang berpilin
            a = 2 * pi * d / 7
            q = [V((3.4 * (1 - u) ** 2.2 + 1.0) * sin(a + 1.5 * u), 34 * u, (3.4 * (1 - u) ** 2.2 + 1.0) * cos(a + 1.5 * u)) for u in np.linspace(0, 1, 8)]
            for i, (x, y) in enumerate(zip(q, q[1:])):
                m.rod(x, y, 1.35 - .10 * i, CAT, (COKELAT, BULU_TUA)[d % 2], 7)
        for i in range(13):
            a, R = 2 * pi * r[0, i], 11 * r[1, i] ** .6
            bola(m, V(R * sin(a), 31 + 13 * r[2, i], R * cos(a)), V(6.2, 4.2, 6.2) * (.7 + .6 * r[3, i]), CAT, garis=.25, v=(HIJAU, SAGE, TIRUS)[i % 3], n=11, b=8)
        for i in range(3):                                                     # rumah elf melingkari batang
            y = 11 + 7.5 * i
            putar(m, V(0, y, 0), [2.0, 3.9, 3.9, 2.0], [-.5, 0, .5, .6], CAT, KREM, garis=.10, n=17)
            putar(m, V(2.6 * sin(2 * i), y + .5, 2.6 * cos(2 * i)), [1.5, 1.5, 2.3, .02], [0, 2.0, 2.0, 4.4], CAT, (EMAS, SAGE, EMAS)[i], garis=.10, n=11)
    return g


@lru_cache(None)
def _pohon_elf_cetak(j):
    return Cetakan(_pohon_elf(j))


def _hutan_letak():
    r = np.random.default_rng(21).random((4, 90))
    p = np.stack((230 * (r[0] - .5), 0 * r[0] - 34, -120 - 150 * r[1]), 1)
    ok = np.ones(90, bool)
    for i in range(90):
        if ok[i]:
            ok[i + 1:] &= np.linalg.norm(p[i + 1:] - p[i], axis=1) > 14.5
    return p[ok], r[2][ok], r[3][ok]


HUTAN = _hutan_letak()


def tebing_elf(m):
    c = HE
    X_, Z_ = np.meshgrid(np.linspace(-90, 90, 41), np.linspace(-8.5, 90, 23))
    H = 5 * np.clip((np.abs(X_) - 14) / 40, 0, 1) ** 1.4 + .25 * np.sin(.5 * X_) * np.cos(.4 * Z_) * (np.abs(X_) > 6)
    p = np.stack((X_, H - .02, Z_), 2) + c
    N = K_.normals(p)
    if N[5, 5][1] < 0:
        p, N = p[:, ::-1], K_.normals(p[:, ::-1])
    m.add(p, MONS_T, 3.0, N, p, False)
    w = p[0]
    t = np.linspace(0, 1, 6)[:, None, None]
    q = w[None] + t * V(0, -40, 0) + V(0, 0, 1) * (2.2 * np.sin(4 * t + .2 * w[None, :, :1]) + 5 * t)
    N = K_.normals(q)
    if N[3, 20][2] > 0:
        q, N = q[:, ::-1], K_.normals(q[:, ::-1])
    m.add(q, CAT, BESI, N, None, False)
    bidang(m, c + V(0, -34.5, -190), 260, MONS_T, 1.0)
    P, r, s = HUTAN
    for j in range(3):
        k = np.arange(len(P)) % 3 == j
        _pohon_elf_cetak(j).taruh(m, c + P[k], 6.28 * r[k], .85 + .55 * s[k])
    for x, z, h, b in ((-13, 3, 9, 1), (12, -1, 8, 2), (-19, -4, 11, 3), (20, 9, 12, 4), (-11, 22, 10, 5), (13, 24, 11, 6)):
        pinus(m, c + V(x, 0, z), h, b)
    for d in (-1, 1):                                                          # tiang penunjuk jalan menuju hutan elf
        pass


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


def daun_(m, T, c, r=11, n=46, laju=.12, benih=61, beku=None):
    daun_gugur(m, T if beku is None else beku, c, r, n, MERAH, laju, 9.0, benih)
    daun_gugur(m, (T if beku is None else beku) + 3.3, c, r, n // 2, JINGGA, laju, 9.0, benih + 1)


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


def _asap_hutan(m, T, n=16):
    for i in range(n):                                                         # tiang asap raksasa
        z = (.035 * T + i / n) % 1
        x = -95 + 190 * ((7 * i) % n) / n
        q = HE + V(x + 26 * z, 10 + 78 * z, -165 - 18 * sin(3 * i))
        if np.linalg.norm(q - m.eye) > 34:
            for j in range(4):                                                 # gumpalan asap hitam bergaris tinta
                a = 1.6 * j + i
                R = (5 + 11 * z) * (1 - z) ** .25
                bola(m, q + R * V(.9 * sin(a), .5 * cos(2 * a), .6 * cos(a)), R * V(1, .85, .9), CAT, rot(a), .35, (ARANG, NAVY, PLUM, ARANG)[j], 13, 9)


# ------------------------------------------------------------ hutan elf dari dalam: pohon raksasa, rumah, jembatan tali
def _pohon7(j, bakar):
    """Pohon raksasa elf: akar menjalar, batang berpilin, rumah melingkar, tajuk bertumpuk."""
    def g(m):
        r = np.random.default_rng(160 + j).random((5, 30))
        kulit = (ARANG, BULU_TUA) if bakar else (COKELAT, KHEKI)
        for d in range(8):
            a = 2 * pi * d / 8
            pl = 1.1 + .5 * r[0, d]
            q = [V(((2.6 + 2.0 * r[1, d]) * (1 - u) ** 5 + 1.75 - .55 * u) * sin(a + pl * u), 36 * u - .3, ((2.6 + 2.0 * r[1, d]) * (1 - u) ** 5 + 1.75 - .55 * u) * cos(a + pl * u)) for u in np.linspace(0, 1, 12)]
            for i, (x, y) in enumerate(zip(q, q[1:])):
                m.rod(x, y, 1.12 - .045 * i, CAT, kulit[d % 2], 8)
        putar(m, V(0, 0, 0), [2.0, 1.9, 1.6, 1.3], [0, 8, 22, 36], CAT, kulit[0], garis=0, n=11)
        for i in range(17):
            a, R = 2 * pi * r[0, i] + i, 12.5 * r[1, i] ** .55
            w = ((BULU_TUA, ZAITUN, TIRUS) if bakar else (HIJAU, SAGE, HIJAU))[i % 3]
            bola(m, V(R * sin(a), 33 + 13 * r[2, i] - .10 * R, R * cos(a)), V(6.4, 4.0, 6.4) * (.65 + .6 * r[3, i]), CAT, garis=.20, v=w, n=13, b=9)
        for i in range(5):                                                     # dahan besar
            a = 2 * pi * r[4, i] + 1.3 * i
            y = 17 + 3.6 * i
            p = V(1.2 * sin(a), y, 1.2 * cos(a))
            e = p + V(8.5 * sin(a), 4.5, 8.5 * cos(a))
            m.rod(p, lerp(p, e, .5) + V(0, -.5, 0), .55, CAT, kulit[0], 8)
            m.rod(lerp(p, e, .5) + V(0, -.5, 0), e, .38, CAT, kulit[1], 8)
            bola(m, e, V(3.6, 2.4, 3.6), CAT, garis=.16, v=((BULU_TUA, ZAITUN) if bakar else (SAGE, HIJAU))[i % 2], n=11, b=8)
        for i in range(2):                                                     # rumah melingkari batang
            y = 8.2 + 9.0 * i + 2.5 * r[2, 20 + i]
            a = 2 * pi * r[3, 20 + i]
            putar(m, V(0, y, 0), [1.8, 4.4, 4.5, 4.4, 1.8], [-1.0, -.12, 0, .16, .18], CAT, KHEKI if not bakar else COKELAT, garis=.07, n=21)
            for k in range(14):
                b = 2 * pi * k / 14
                m.rod(V(4.25 * sin(b), y, 4.25 * cos(b)), V(4.25 * sin(b), y + 1.0, 4.25 * cos(b)), .08, CAT, KREM if not bakar else BESI, 5)
                c = 2 * pi * (k + 1) / 14
                m.rod(V(4.25 * sin(b), y + 1.0, 4.25 * cos(b)), V(4.25 * sin(c), y + 1.0, 4.25 * cos(c)), .07, CAT, EMAS if not bakar else BESI, 5)
            h = V(2.55 * sin(a), y + .16, 2.55 * cos(a))
            putar(m, h, [1.45, 1.55, 1.5, 1.5], [0, .3, 2.0, 2.4], CAT, KREM if not bakar else KHEKI, garis=.06, n=15)
            putar(m, h, [2.3, 1.6, .8, .02], [2.3, 3.0, 4.3, 5.6], CAT, (EMAS if i else SAGE) if not bakar else (BATA, ARANG)[i], garis=.07, n=15)
            for e in (-1, 0, 1):
                b = a + .62 * e
                bola(m, h + V(1.46 * sin(b), 1.35, 1.46 * cos(b)), V(.30, .44, .30), PIJAR, garis=.03, v=3 if not bakar else 0, n=9, b=7)
    return g


@lru_cache(None)
def _pohon7_cetak(j, bakar):
    return Cetakan(_pohon7(j, bakar))


@lru_cache(None)
def _pakis(j, bakar):
    def g(m):
        r = np.random.default_rng(j).random((2, 9))
        for i in range(8):
            a = 2 * pi * i / 8 + r[0, i]
            u = V(sin(a), 0, cos(a))
            q = [V(0, .1, 0) + (.95 * t) * u + V(0, (1.15 + .4 * r[1, i]) * t - .95 * t * t, 0) for t in np.linspace(0, 1, 5)]
            for k, (x, y) in enumerate(zip(q, q[1:])):
                x_ = np.cross(u, up) * (.20 - .045 * k)
                y_ = np.cross(u, up) * (.20 - .045 * (k + 1) if k < 3 else .01)
                segi(m, np.array([x - x_, x + x_, y + y_, y - y_]), CAT, ((BULU_TUA, ARANG) if bakar else (HIJAU, SAGE))[i % 2], .014 if i % 3 == 0 else 0)
                segi(m, np.array([x + x_, x - x_, y - y_, y + y_]), CAT, ((BULU_TUA, ARANG) if bakar else (HIJAU, SAGE))[i % 2])
    return Cetakan(g)


def _letak7():
    """Letak pohon di sekeliling lapangan; sisi +z disisakan untuk pohon terakhir."""
    r = np.random.default_rng(27).random((4, 200))
    p = [V(-16, 0, -37), V(17, 0, -39), V(1, 0, -57)]
    for i in range(200):
        a = 2 * pi * r[0, i]
        R = 33 + 95 * r[1, i] ** 1.25
        q = V(R * sin(a), 0, R * cos(a))
        if abs(q[0]) < 13 and q[2] > 0:
            continue
        if all(np.linalg.norm(q - x) > 17.5 for x in p):
            p.append(q)
        if len(p) == 44:
            break
    p = np.array(p)
    return p, r[2][:len(p)], r[3][:len(p)]


POHON7 = _letak7()
DEKAT7 = np.argsort(np.linalg.norm(POHON7[0], axis=1))[:13]


def _jembatan_tali(m, a, b, bakar):
    n = 15
    q = [lerp(a, b, u) - V(0, 2.2 * sin(pi * u), 0) for u in np.linspace(0, 1, n)]
    s = unit(np.cross(unit((b - a) * V(1, 0, 1)), up))
    for i, (x, y) in enumerate(zip(q, q[1:])):
        kotak(m, .5 * (x + y), (1.5, .10, .62 * np.linalg.norm(y - x)), CAT, KHEKI if not bakar else BULU_TUA, rot(float(np.arctan2(*(y - x)[[0, 2]]))), .02)
        for d in (-1, 1):
            m.rod(x + .78 * d * s + V(0, 1.0, 0), y + .78 * d * s + V(0, 1.0, 0), .055, CAT, KREM if not bakar else ARANG, 5)
            m.rod(x + .78 * d * s, x + .78 * d * s + V(0, 1.0, 0), .035, CAT, KREM if not bakar else ARANG, 5)
        if i % 4 == 2:
            bola(m, x + V(0, 1.6, 0), V(.20, .26, .20), PIJAR, garis=.03, v=3 if not bakar else 0, n=9, b=7)


def hutan_dalam(m, c, bakar):
    bidang(m, c, 330, MONS_T, 7.0 if bakar else 3.0)
    P, r, s = POHON7
    for j in range(3):
        k = np.arange(len(P)) % 3 == j
        _pohon7_cetak(j, bakar).taruh(m, c + P[k], 6.28 * r[k], .85 + .40 * s[k])
    D = DEKAT7[np.argsort(np.arctan2(P[DEKAT7, 0], P[DEKAT7, 2]))]
    for i, (a, b) in enumerate(zip(D, D[1:])):
        x, y = P[a], P[b]
        if np.linalg.norm(x - y) < 40 and i % 4 != 3:
            u = unit(y - x)
            _jembatan_tali(m, c + x + 3.6 * u + V(0, 10.5 + 3 * (i % 3), 0), c + y - 3.6 * u + V(0, 11 + 3 * ((i + 1) % 3), 0), bakar)
    q = np.random.default_rng(5).random((4, 520))
    R, a = 14 + 78 * q[0] ** .8, 2 * pi * q[1]
    p = np.stack((R * np.sin(a), 0 * R, R * np.cos(a)), 1)
    ok = (np.linalg.norm(p, axis=1) > 22) | (q[3] > .82)
    ok &= np.min(np.linalg.norm(p[:, None] - P[None], axis=2), axis=1) > 4.5
    for j in range(4):
        k = ok & (np.arange(520) % 4 == j)
        _pakis(j, bakar).taruh(m, c + p[k], 6 * q[2][k], .8 + 1.1 * q[3][k])
    for i in range(46):                                                        # batu berlumut dan jamur kecil
        a, R = 2.4 * i, 17 + 1.4 * i
        x = c + V(R * sin(a), 0, R * cos(a))
        if np.min(np.linalg.norm(x - c - P, axis=1)) < 5 or (R < 31 and abs(R * sin(a)) < 13 and R * cos(a) > 0):
            continue
        bola(m, x, V(.9, .55, .75) * (.6 + .9 * q[0, i]), CAT, rot(i), .05, ABU if i % 2 else BESI, 11, 7)
        if not bakar:
            for k in range(3):
                z = x + V(1.0 * sin(2 * k + i), 0, 1.0 * cos(2 * k + i))
                m.rod(z, z + V(0, .45, 0), .06, CAT, KREM, 6)
                putar(m, z + V(0, .40, 0), [.24, .22, .12, .01], [0, .10, .20, .24], CAT, (MERAHMUDA, TOSCA, KUNING)[k], garis=.02, n=11)


# ---- pohon terakhir: anjungan pemanah
PT = V(0, 0, 46.0)                                                             # kaki pohon terakhir (relatif HX)
AN = HX + V(0, 24.0, 36.5)                                                     # lantai anjungan tempat Sorrel


def pohon_terakhir(m):
    c = HX + PT
    for d in range(10):
        a = 2 * pi * d / 10
        q = [c + V((7.0 * (1 - u) ** 5 + 3.6 - 1.0 * u) * sin(a + 1.4 * u), 58 * u - .5, (7.0 * (1 - u) ** 5 + 3.6 - 1.0 * u) * cos(a + 1.4 * u)) for u in np.linspace(0, 1, 15)]
        for i, (x, y) in enumerate(zip(q, q[1:])):
            m.rod(x, y, 1.75 - .05 * i, CAT, (COKELAT, KHEKI)[d % 2], 9)
    putar(m, c, [4.2, 3.8, 3.0, 2.4], [0, 14, 38, 58], CAT, COKELAT, garis=0, n=15)
    r = np.random.default_rng(8).random((4, 40))
    for i in range(34):
        a, R = 2 * pi * r[0, i], 5 + 17 * r[1, i] ** .6
        bola(m, c + V(R * sin(a), 45 + 20 * r[2, i] - .12 * R, R * cos(a)), V(8.5, 5.0, 8.5) * (.6 + .6 * r[3, i]), CAT, garis=.24, v=(HIJAU, SAGE, HIJAU)[i % 3], n=15, b=10)
    # dahan besar menjorok ke lapangan dan anjungan kayu di ujungnya
    a, b = c + V(0, 20.0, -2.5), AN + V(0, -.75, -.5)
    for i in range(6):
        x, y = lerp(a, b, i / 6), lerp(a, b, (i + 1) / 6)
        m.rod(x, y, 1.25 - .11 * i, CAT, COKELAT if i % 2 else KHEKI, 10)
        m.rod(x, y, 1.34 - .11 * i, 3, 0, 10)
    putar(m, AN, [.4, 3.3, 4.6, 4.7, 4.5, .02], [-1.5, -.62, -.24, -.10, 0, 0], CAT, COKELAT, garis=.05, n=31)
    for i in range(9):                                                         # papan lantai
        x = -4.0 + i
        L = np.sqrt(max(.1, 4.45 ** 2 - x * x))
        kotak(m, AN + V(x, .02, 0), (.93, .06, 2 * L), CAT, KHEKI if i % 2 else COKELAT, garis=.02)
    for i in range(16):                                                        # pagar akar, terbuka ke arah lapangan
        w = 2 * pi * i / 16
        if cos(w) < -.55 or cos(w) > .9:
            continue
        p = AN + V(4.4 * sin(w), 0, 4.4 * cos(w))
        m.rod(p, p + V(0, 1.15, 0), .10, CAT, COKELAT, 7)
        m.rod(p, p + V(0, 1.15, 0), .135, 3, 0, 7)
        z = 2 * pi * (i + 1) / 16
        if not (cos(z) < -.55 or cos(z) > .9):
            q = AN + V(4.4 * sin(z), 0, 4.4 * cos(z))
            m.rod(p + V(0, 1.1, 0), q + V(0, 1.1, 0), .09, CAT, KHEKI, 7)
            m.rod(p + V(0, 1.1, 0), q + V(0, 1.1, 0), .125, 3, 0, 7)
    for d in (-1, 1):
        p = AN + V(3.55 * d, 0, -2.6)
        m.rod(p, p + V(0, 2.5, 0), .13, CAT, COKELAT, 8)
        m.rod(p, p + V(0, 2.5, 0), .17, 3, 0, 8)
        bola(m, p + V(0, 2.8, 0), V(.30, .38, .30), PIJAR, garis=.04, v=5, n=13, b=9)
    for i in range(12):                                                        # dedaunan di sekitar anjungan
        w = .55 + 5.2 * i / 11
        p = AN + V(6.2 * sin(w), -1.2 + 1.6 * (i % 3), 6.0 * cos(w) + 1.5)
        if p[2] < AN[2] + 1.5:
            continue
        bola(m, p, V(1.7, 1.2, 1.7), CAT, garis=.08, v=(HIJAU, SAGE)[i % 2], n=13, b=9)


# ---- gerbang hutan: dua pohon yang saling memeluk
def gerbang_elf(m):
    c = GB
    bidang(m, c, 330, MONS_T, 7.0)
    for d in (-1, 1):
        for k in range(7):
            w = 2 * pi * k / 7
            q = []
            for u in np.linspace(0, 1, 17):
                R = 1.9 * (1 - u) ** 1.5 + .85 + 2.4 * (1 - u) ** 9
                o = V(d * (8.6 - 9.4 * max(0, u - .35) ** 1.25 * 1.75), 15.5 * sin(min(1, 1.18 * u) * pi / 2), 0)
                q.append(c + o + R * V(cos(w + 4 * u), .5 * sin(w + 4 * u) * (u > .4), sin(w + 4 * u)))
            for i, (x, y) in enumerate(zip(q, q[1:])):
                m.rod(x, y, .85 - .022 * i, CAT, (COKELAT, KHEKI, COKELAT)[k % 3], 8)
                if k % 3 == 0:
                    m.rod(x, y, .93 - .022 * i, 3, 0, 8)
    r = np.random.default_rng(3).random((4, 40))
    for i in range(24):                                                        # tajuk di atas lengkungan
        x = -11 + 22 * r[0, i]
        bola(m, c + V(x, 17.5 - .055 * x * x + 4.5 * r[1, i], 4 * (r[2, i] - .5)), V(3.6, 2.2, 3.0) * (.6 + .6 * r[3, i]), CAT, garis=.12, v=(HIJAU, SAGE, ZAITUN)[i % 3], n=13, b=9)
    bola(m, c + V(0, 13.2, 1.6), V(1.05, 1.25, .35), CAT, garis=.07, v=EMAS, n=21, b=13)      # lambang daun
    bola(m, c + V(0, 13.2, 1.95), V(.55, .75, .15), PIJAR, garis=.03, v=5, n=15, b=9)
    for d in (-1, 1):                                                          # pagar akar di kedua sisi dan lentera
        for i in range(9):
            x = d * (12.5 + 3.4 * i)
            tanduk(m, c + V(x, -.4, .8 * sin(3 * i)), unit(V(.16 * d, 1, .10 * sin(2 * i))), V(-.3 * d, 0, 0), 8.5 + 2.5 * sin(2.3 * i), 1.35, COKELAT if i % 2 else KHEKI, 9, 9, .07)
        for z in (5.5, -5.5):
            lentera(m, c + V(6.6 * d, 0, z), 1.35)
    P, a, s = POHON7
    for j in range(3):
        k = (np.arange(len(P)) % 3 == j) & (np.abs(P[:, 0]) > 17)
        _pohon7_cetak(j, True).taruh(m, c + P[k], 6.28 * a[k], .85 + .4 * s[k])
    q = np.random.default_rng(15).random((4, 200))
    p = np.stack((90 * (q[0] - .5), 0 * q[0], 90 * (q[1] - .5)), 1)
    ok = np.abs(p[:, 0]) > 9
    for j in range(4):
        k = ok & (np.arange(200) % 4 == j)
        _pakis(j, True).taruh(m, c + p[k], 6 * q[2][k], .8 + 1.1 * q[3][k])


# ---- gunung kaum dwarf dengan gerbang yang terbuka
GG = GN + V(0, -4.0, -150.0)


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
        q = np.array([P(.1 * d, 3.2, 1.75), P(1.15 * d, 2.8, 1.75), P(1.35 * d, 3.5, 1.75), P(1.15 * d, 4.2, 1.75), P(.1 * d, 3.8, 1.75)])
        segi(m, q if d > 0 else q[::-1], CAT, ABU, .08)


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
        # daun pintu terbuka ke luar
        q = GG + V(12.6 * d, 17.5, 8.8)
        kotak(m, q, (12.6, 35, 1.6), CAT, BATA, rot((pi / 2 - .22) * d), .2)
        for y in (-13, -4.5, 4.5, 13):
            kotak(m, q + V(0, y, 0), (13.0, 1.5, 2.1), CAT, EMAS, rot((pi / 2 - .22) * d), .12)
    putar(m, GG + V(0, 44.5, 1), [.02, 7, 7.4, 6.6, .02], [0, 0, 1.0, 1.8, 1.9], CAT, EMAS, tilt(pi / 2), 1, .2, 33)
    for a in range(8):
        w = 2 * pi * a / 8
        m.rod(GG + V(2.0 * sin(w), 44.5 + 2.0 * cos(w), 3.0), GG + V(5.6 * sin(w), 44.5 + 5.6 * cos(w), 2.8), .45, CAT, BATA, 7)
    q = np.array([[GG + V(x, y, -.6) for x in np.linspace(-12.8, 12.8, 5)] for y in np.linspace(0, 36, 5)])  # balairung emas di dalam
    m.add(q, CAT, BATA, np.broadcast_to(V(0, 0, 1), q.shape), None, False)
    for i, (rx, ry, w) in enumerate(((12.4, 33, (CAT, JINGGA)), (10.4, 28, (CAT, EMAS)), (8.0, 22, (CAT, KUNING)), (5.2, 15.5, (PIJAR, 3)))):
        a = np.linspace(0, pi, 33)                                             # cahaya berlapis dari balik gunung emas
        q = np.array([[GG + V(k * rx * cos(b), k * ry * sin(b), -.5 + .12 * i) for b in a] for k in (.02, .5, 1)])
        if np.cross(q[1, 1] - q[0, 1], q[1, 2] - q[1, 1])[2] < 0:
            q = q[:, ::-1]
        m.add(q, *w, np.broadcast_to(V(0, 0, 1), q.shape), None, False)
    for d in (-1, 1):                                                          # tiang di dalam balairung
        for i, x in enumerate((11.6, 8.8)):
            kotak(m, GG + V(x * d, 14 - 1.5 * i, .4 - .3 * i), (1.6 - .4 * i, 28 - 3 * i, .8), CAT, COKELAT, garis=.1)
    _gunung_emas_cetak().taruh(m, (GG + V(0, -.1, .2))[None], np.array([0.0]), 1.12)
    for i in range(12):                                                        # tangga
        kotak(m, GG + V(0, -.2 - .5 * i, 9 + 2.2 * i), (30 + 1.2 * i, 1.0, 2.4), CAT, KREM if i % 2 else KHEKI, garis=.08)
    r = np.random.default_rng(30).random((4, 260))
    for i in range(70):                                                        # koin berserakan keluar dari pintu
        z = 3 + 32 * r[0, i] ** 1.2
        p = GG + V((12 + .3 * z) * 2 * (r[1, i] - .5), .45 - .227 * max(0, z - 8), z)
        putar(m, p, [.01, .7, .7, .01], [-.08, -.08, .08, .08], CAT, KUNING if i % 3 else EMAS, tilt(.6 * r[2, i]) @ roll(r[3, i]), 1, .05, 11)
    for i in range(100):
        a = r[0, i + 80] * 2 - 1
        x, z = 150 * a, -20 - 105 * r[1, i + 80]
        if abs(x) < 15 + .05 * abs(z):
            continue
        pinus(m, GN + V(x, -.3, z), 9 + 9 * r[2, i + 80], i)
    for i in range(16):                                                        # jalan batu menuju gerbang
        kotak(m, GN + V(.8 * sin(i), .02, -8 - 7.4 * i), (5.5, .12, 5.2), CAT, KHEKI, rot(.1 * sin(2 * i)), .05)


def dunia(m):
    hutan_dalam(m, LH, False)
    hutan_dalam(m, HX, True)
    pohon_terakhir(m)
    gerbang_elf(m)
    tebing_elf(m)
    gunung_dwarf(m)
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


def api7(m, T, c=HX, kuat=1.0, n=24, besar=1.0, dekat=9.0, per=None):
    """Pohon-pohon di sekeliling lapangan terbakar. per(i, p) = kuat tiap pohon."""
    P, r, s = POHON7
    k = np.argsort(np.linalg.norm(P, axis=1))[:n]
    p, h = [], []
    for a, i in enumerate(k):
        g = .85 + .40 * s[i]
        w = kuat if per is None else kuat * per(a, P[i])
        if w < .03:
            continue
        for j in range(9):
            b = 2 * pi * _RND7[0, a, j]
            if j < 5:
                R, y, z = 3.5 + 10 * _RND7[1, a, j], 29 + 16 * _RND7[2, a, j], 7.0 + 6.0 * _RND7[3, a, j]
            else:
                R, y, z = 2.7, .6 + 25 * _RND7[2, a, j] ** 1.4, 4.0 + 3.6 * _RND7[3, a, j]
            p.append(c + P[i] + g * V(R * sin(b), y, R * cos(b)))
            h.append(z * g * w * besar)
    if not p:
        return
    p, h = np.array(p), np.array(h)
    ok = np.linalg.norm(p - m.eye, axis=1) > np.maximum(dekat, 1.9 * h)
    nyala(m, p[ok], h[ok], .60 * T, 5, warna=0)


def api_tanah7(m, T, c, r0, r1, n=22, benih=3, s=1.0, kuat=1.0):
    q = np.random.default_rng(benih).random((3, n))
    a, R = 2 * pi * q[0], r0 + (r1 - r0) * q[1]
    p = c + np.stack((R * np.sin(a), 0 * a, R * np.cos(a)), 1)
    h = s * (.8 + 1.5 * q[2]) * kuat
    ok = np.linalg.norm(p + V(0, .6, 0) - m.eye, axis=1) > 5.0 + 2.6 * h
    nyala(m, p[ok], h[ok], .8 * T, benih, warna=0)


def asap7(m, T, c=HX, n=14, r0=40, r1=80, y0=26, naik=60):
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


def suasana_bakar(m, T, pusat, cahaya=.03, n=24, kuat=1.0, per=None, abu=70):
    langit7_(m, T, pusat, cahaya)
    api7(m, T, HX, kuat, n, per=per)
    asap7(m, T)
    abu_api(m, T, np.asarray(pusat, float) * V(1, 0, 1) + V(0, .2, 0), 12, abu, 0, 1.1, 12.0, .30)


@lru_cache(None)
def gerak_wrath(nama, *k):
    """Rangkaian pose raksasa yang berpegas: ancang-ancang, lewat batas, mengendap."""
    f = kunci_pose(*[(t, POSE_W[p] if p in POSE_W else p) for t, p in k])
    return Pegas(f, k[0][0], k[-1][0], 1.5, .55)


POSE_W = dict(buka=W_BUKA, diam=W_DIAM, kumpul=W_KUMPUL)


def wrath(m, T, o, yaw, v, s, r=None, kuat=.7):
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


def pasukan_elf(m, T, p, yaw, bidik=0.0, benih=0, r=None):
    """Barisan pemanah elf yang rinci."""
    for i, o in enumerate(p):
        if np.linalg.norm(o + V(0, 1.6, 0) - m.eye) < 1.8:
            continue
        b = bidik(i) if callable(bidik) else bidik
        v = napas(lerp(_ubah("siaga", kiri=(-.42, 1.25, .55), kanan=(.45, 1.15, .40)), _ubah("siaga", pinggul=(0, 1.22, 0), condong=(-.04, 0), puntir=.90, kiri=(.36, 1.58, 1.02), kanan=(.40, 1.58, .25)), min(1, 1.3 * b)), T, .8, i + benih)
        y = yaw[i] if np.ndim(yaw) else yaw
        sosok(m, T, "elf", o, y, v, 1.08, 0, 0, 1.0, dict(dict(rupa=i + benih, bidik=.72 * b if b > .05 else 0.0, arah=(0, .10, 1) if b > .05 else None, marah=.7, senyum=-.4), **(r(i) if callable(r) else r or {})))


def cahaya_api(T, c=HX, s=70, kuat=.22):
    return X.suar_diam(c + V(0, 6, -70), s, X.rupa_warna((1, .42, .10), (.7, .12, .02)), kuat)


# ############################################################ babak 1: semakin dipukul, semakin besar
O1 = HX + V(0, 0, -6.0)
S_BESAR = tumbuh((0, 2.55), (1.62, 2.95), (2.08, 3.35), (2.55, 3.85))
HIT1 = (.50, .86, 1.22)
SAPU1 = 3.42


@lru_cache(None)
def _elf1():
    r = []
    for i, (x, z, q, klip) in enumerate(((-3.5, -3.4, HIT1[0], "Sword_Regular_A"), (3.0, -2.2, HIT1[1], "Sword_Regular_B"), (-.3, -1.2, HIT1[2], "Sword_Attack_RM"), (5.4, -4.6, HIT1[1] + .2, "Sword_Regular_A"))):
        y = float(np.arctan2(-x, -6 - z))
        a = 1.5 * (-1) ** i
        r.append(aktor("elf", [(-1, "Sprint_Loop", .2 * i, 1.1), (q - (.23 if i != 2 else .45), klip, 0, 1), (q + .45, "Sword_Regular_C", 0, 1), (q + 1.1, "Sword_Block", .1, .5), (SAPU1 + .04 * i, "Hit_Knockback_RM", 0, .8), (SAPU1 + .9, "Crouch_Idle_Loop", 0, 1)],
                       [(-1, x * 1.5, z + 5.5, y), (0, x * (.80 if i != 2 else 1.6), z + (3.2 if i != 2 else .8), y), (q - .1, x, z, y), (2.6, x * 1.05, z + .6, y), (SAPU1, x * 1.1, z + .8, y), (SAPU1 + .85, (-7.0, 7.4, -5.6, 8.6)[i], z + 4.5 + i, y), (7, (-7.2, 7.6, -5.8, 8.8)[i], z + 4.8 + i, y)],
                       [(-1, 0), (q - .32, 0), (q - .12, 1.5 if i == 2 else .5), (q + .2, 0), (SAPU1, 0), (SAPU1 + .4, 2.4), (SAPU1 + .85, 0), (7, 0)], 1.08))
    return r


def _gerak1():
    return gerak_wrath("besar", (-.5, "buka"), (.30, "buka"), (.55, "diam"), (.90, "diam"), (1.45, "kumpul"), (1.75, "kumpul"), (2.15, "buka"), (2.85, "buka"), (3.10, "a_sapu"), (SAPU1, "t_sapu"), (3.75, "l_sapu"), (4.35, "buka"), (6.1, "buka"))


def besar7_(m, T):
    """Semakin keras mereka memukulnya, semakin besar ia."""
    k = max(0, 1 - 6 * min(abs(T - q) for q in (*HIT1, SAPU1)))
    suasana_bakar(m, T, O1 + V(0, 5, 0), .04 + .25 * k)
    s = S_BESAR(T)
    o = O1
    tawa = ease(4.0, 4.4, T)
    wrath(m, T, o, 0, _gerak1()(T), s, dict(buka=.75 * (1 - ease(.2, .5, T)) + .35 + .5 * denyut(1.7, 3.1, T) + tawa * (.25 + .30 * abs(sin(9 * T))), tunduk=.10 + .22 * tawa, senyum=-.5 + .9 * tawa))
    for i, e in enumerate(_elf1()):
        e.gambar(m, T, HX, 1.0, dict(alat="pedang", rupa=i, marah=.9, buka=.5, senyum=-.5))
    for i, q in enumerate(HIT1):
        percik(m, HX + V((-1.5, 1.6, -.2)[i], 3.0 + .6 * i, -4.0), T - q, 40, 9, i, 0, .8, .08, 8) if 0 < T - q < 1 else None
    r = np.random.default_rng(2).random((3, 16))                              # tembakan panah dari belakang kamera
    A = HX + np.stack((16 * (r[0] - .5), 2 + 0 * r[0], 15 + 3 * r[1]), 1)
    B = o + np.stack((3.4 * (r[1] - .5), 3.2 + 3.5 * r[2], 1.2 + 0 * r[0]), 1)
    hujan_panah(m, T, A, B, .05 + 1.35 * r[2], .45, 2.0)
    api_tanah7(m, T, HX + V(0, 0, -4), 9, 17, 18)


@di_efek
def e_besar7_(T, eye):
    d = cahaya_api(T)
    for i, q in enumerate(HIT1):
        d += X.pukulan(HX + V((-1.5, 1.6, -.2)[i], 3.0 + .6 * i, -4.0), T - q, 1.9, X.API_, 0, 40, benih=i, kilat=.35)
    for i, q in enumerate((1.62, 2.08, 2.55)):
        d += X.dinding_kejut(O1 + V(0, .06, 0), T - q, X.API_, 7 + 2 * i, 1.8, .7, i) + X.cincin_suar(O1 + V(0, 4.5 + i, 1.5), T - q, 5.5 + i, X.API_, .55, .05)
    return d + X.pukulan(HX + V(.5, 1.8, -1.0), T - SAPU1, 3.6, X.API_, 0, 70, arah=(0, .3, 1), benih=5, kilat=.35, laju=1.4) + X.debu_(HX + V(0, 0, -1), T - SAPU1, 2.4, T, 2)


# ---- sembilan ribu tahun yang damai
def kupu(m, T, c, n=14, benih=3, r=5):
    q = np.random.default_rng(benih).random((4, n))
    for i in range(n):
        a = .5 * T * (1 if i % 2 else -1) + 6 * q[0, i]
        p = c + V(r * (.4 + q[1, i]) * sin(a), 1.0 + 3.5 * q[2, i] + .4 * sin(2.2 * T + i), r * (.4 + q[1, i]) * cos(a))
        if np.linalg.norm(p - m.eye) < 1.3:
            continue
        w = .9 * sin(16 * T + i)
        for d in (-1, 1):
            u = rot(a) @ V(d * cos(w), abs(sin(w)) * .9 + .1, 0)
            f = rot(a) @ V(0, 0, 1)
            z = np.array([p, p + .17 * u + .12 * f, p + .19 * u - .03 * f, p + .10 * u - .13 * f])
            segi(m, z, PIJAR if i % 3 == 0 else CAT, 5 if i % 3 == 0 else (MERAHMUDA, KUNING, LANGIT)[i % 3])
            segi(m, z[::-1], PIJAR if i % 3 == 0 else CAT, 5 if i % 3 == 0 else (MERAHMUDA, KUNING, LANGIT)[i % 3])


def ribuan7_(m, T):
    """Hutan elf sudah berdiri sembilan ribu tahun."""
    langit7_(m, T, LH + V(0, 6, 0), .06, 5)
    warga = ((-24.5, 4.5, 2.6, 1.0, "Walk_Loop"), (-26.0, -2.5, .9, 0, "Idle_Talking_Loop"), (-24.4, -1.2, .9 + pi, 0, "Idle_Loop"), (5.0, 6.0, -1.9, 1.0, "Walk_Loop"), (8.5, 2.0, .2, 0, "Idle_Talking_Loop"), (9.8, 3.4, pi + .3, 0, "Idle_Loop"), (-11, 1.5, 1.2, 1.0, "Walk_Loop"), (1.0, -5, 2.8, 1.0, "Walk_Loop"))
    for i, (x, z, y, j, k) in enumerate(warga):
        o = LH + V(x, 0, z) + j * 1.45 * (T - 6) * V(sin(y), 0, cos(y))
        if np.linalg.norm(o + V(0, 1.6, 0) - m.eye) > 2.2:
            main(m, T, "elf", o, y, k, T + 1.3 * i, 1.06, 0, dict(rupa=i, senyum=.7, marah=0, buka=.4 * abs(sin(5 * T + i)) * (k == "Idle_Talking_Loop"), mata=1.0))
    for i in range(3):                                                         # anak-anak berkejaran
        a = .9 * T + .5 * i
        main(m, T, "elf", LH + V(-17 + 4.0 * sin(a), 0, -7 + 4.0 * cos(a)), a + pi / 2, "Sprint_Loop", 1.1 * T + .3 * i, .66, 0, dict(rupa=i, senyum=1, marah=0, buka=.4))
    kupu(m, T, LH + V(-22, 0, 4), 18)
    kupu(m, T, LH + V(-22, 11, -4), 18, 8, 7)
    r = np.random.default_rng(6).random((4, 12))
    for i in range(12):
        a = .35 * T + 6 * r[0, i]
        p = LH + V((14 + 8 * r[1, i]) * sin(a), 14 + 9 * r[2, i], (14 + 8 * r[1, i]) * cos(a) - 6)
        burung(m, p, V(cos(a), .05, -sin(a)), T + i, 1.0, (KERTAS, KUNING, TOSCA)[i % 3], i)
    daun_gugur(m, T, LH + V(-20, 0, 0), 14, 60, HIJAU, .07, 20.0, 61)
    daun_gugur(m, T + 2, LH + V(-20, 0, 0), 14, 40, KUNING, .06, 20.0, 62)


@di_efek
def e_ribuan7_(T, eye):
    return X.suar_diam(LH + V(-26, 44, -60), 46, X.rupa_warna((1, .86, .50), (.8, .55, .25)), .34)


# ---- separuhnya habis dalam satu malam
def malam7_(m, T):
    """Ia membakar separuhnya dalam satu malam."""
    langit7_(m, T, HE + V(0, 10, -120), .0, 2)
    P, r, s = HUTAN
    f = lerp(-118.0, 14.0, ease(10.15, 12.5, T) ** .85)                        # garis depan api bergerak dari kiri
    p, h = [], []
    q = np.random.default_rng(17).random((5, len(P), 6))
    for i in range(len(P)):
        g = .85 + .55 * s[i]
        w = np.clip((f - P[i, 0] + 5 * sin(.09 * P[i, 2])) / 9, 0, 1)
        if w < .02:
            continue
        w *= 1 + .7 * np.exp(-((f - P[i, 0]) / 12) ** 2)
        for j in range(6):
            b = 2 * pi * q[0, i, j]
            R = (4.5 + 7 * q[1, i, j]) * g if j < 5 else 1.5
            p.append(HE + P[i] + V(R * sin(b), (31 + 17 * q[2, i, j] if j < 5 else 12) * g, R * cos(b)))
            h.append((7.0 + 6.0 * q[3, i, j]) * g * w)
    if p:
        nyala(m, np.array(p), np.array(h), .6 * T, 5, warna=0)
    for i in range(12):                                                        # asap di belakang garis depan
        x = -115 + 10.5 * i
        u = np.clip((f - x) / 60, 0, 1)
        if u > .03:
            for j in range(3):
                e = (6 + 10 * u) * (.8 + .2 * j)
                bola(m, HE + V(x + 8 * j, 22 + 34 * u + 7 * j, -190 - 14 * sin(3 * i)), e * V(1, .85, .9), CAT, rot(i + j), .3, (ARANG, NAVY, PLUM)[j], 13, 9)
    c = HE + V(f - 6, -34, -118)                                               # Wrath berjalan bersama apinya
    v, rig = pose(cuplik("Walk_Loop", .62 * T))
    sosok(m, T, WAR, c, .75, v, 6.6, 0, 0, 0, dict(_rig=rig, buka=.6, mata=1.0))
    abu_api(m, T, np.asarray(m.eye) + V(0, -4, -14), 13, 70, 0, 1.2, 11.0, .3)


@di_efek
def e_malam7_(T, eye):
    f = lerp(-118.0, 14.0, ease(10.15, 12.5, T) ** .85)
    return X.suar_diam(HE + V(f - 30, 2, -175), 78, X.rupa_warna((1, .42, .10), (.7, .12, .02)), .34)


# ############################################################ babak 2: tiga orang berlari ke tengah api
def _orc7():
    r = np.random.default_rng(11).random((5, 150))
    x = 34 * (r[0] - .5)
    z = -14 - 46 * r[1] ** .8
    return np.stack((x * (1 + .010 * abs(z)), 0 * x, z), 1), r


def orc7_(m, T):
    """Orc mengalir keluar dari sela pepohonan."""
    suasana_bakar(m, T, HX + V(0, 3, -12), .04)
    p, r = _orc7()
    q = p + V(0, 0, 1) * (6.4 * (T - 12.8) * (.85 + .3 * r[2]))[:, None]
    bala(m, "orc", HX + q[:118], .10 * (r[3][:118] - .5), "lari", T, 5, None, 17.0, 2.6, 1.25)
    for i in range(6):                                                         # melompati akar, senjata terangkat
        t0 = 13.0 + .33 * i
        t = (T - t0) / .85
        x = (-3.6, 3.4, -.6, 5.4, -5.6, 1.6)[i]
        z = -9 + 9.5 * (T - t0)
        if t < -.3:
            continue
        o = HX + V(x, max(0, 3.0 * 4 * t * (1 - t)), z - 3)
        if np.linalg.norm(o + V(0, 1.6, 0) - m.eye) > 2.6:
            v, rig = pose(cuplik("NinjaJump_Start", .1 + .5 * max(0, min(1, t))) if t < 1 else cuplik("Sprint_Loop", T + i))
            v = v.copy()
            v[15:18] = lerp(v[15:18], V(.7, 2.75, .1), .8 if t < 1 else .3)
            sosok(m, T, "orc", o, 0, v, 1.22, 0, 0, 1.0, dict(_rig=rig, rupa=i, buka=.85, mata=1.0, alat=("kapak", "golok", "tombak")[i % 3]))
    api_tanah7(m, T, HX + V(0, 0, -12), 10, 24, 26, 8)


@di_efek
def e_orc7_(T, eye):
    d = cahaya_api(T, HX + V(0, 0, -20))
    for i in range(6):
        d += X.debu_(HX + V((-3.6, 3.4, -.6, 5.4, -5.6, 1.6)[i], 0, -9 + 9.5 * .85 - 3), T - 13.85 - .33 * i, 1.4, T, i)
    return d


KLASH = 18.92
LAMBAT.update(bentur7_=((18.35, 1), (18.86, 1), (18.94, .22), (19.86, .22), (19.98, 1), (22, 1)))


def _lari7(T):
    """Letak z barisan tiga pahlawan yang berlari ke arah musuh."""
    return 27.0 - 7.2 * (T - 15.0)


XL = (-2.7, 0.0, 2.7)


def lari7_(m, T):
    """Ren, Kaito, dan Lin berlari lurus ke arah mereka."""
    suasana_bakar(m, T, HX + V(0, 3, _lari7(T)), .03)
    z = _lari7(T)
    for i, t0 in enumerate((15.24, 15.98, 16.80)):
        w = ease(t0 - .08, t0 + .25, T)
        o = HX + V(XL[i], 0, z + (.5, 1.3, .3)[i])
        if np.linalg.norm(o + V(0, 1.6, 0) - m.eye) < 1.6:
            continue
        v, rig = pose(cuplik("Sprint_Loop", 1.15 * T + .23 * i))
        sosok(m, T, TIGA_[i], o, pi, v, 1.05, 0, 0, (max(.02, w), max(.02, w), 1.0)[i], dict(_rig=rig, marah=.95, mata=1.05, buka=.35 + .3 * abs(sin(6 * T + i)), senyum=-.5, **(dict(sihir=w) if i == 2 else dict(sinar=w))), (0, -.05, -1.3))
    p, r = _orc7()
    q = p + V(0, 0, 1) * (6.4 * (T - 12.8) * (.85 + .3 * r[2]))[:, None]
    q[:, 2] = np.minimum(q[:, 2], z - 6.5 - 14 * r[4])
    bala(m, "orc", HX + q, .1 * (r[3] - .5), "lari", T, 5, None, 15.0, 2.6, 1.25)
    api_tanah7(m, T, HX + V(0, 0, z), 9, 20, 18, 9)


@di_efek
def e_lari7_(T, eye):
    d = cahaya_api(T)
    for k in range(9):
        t0 = 15.2 + .36 * k
        d += X.debu_(HX + V(XL[k % 3], 0, _lari7(t0) + .6), T - t0, 1.0, T, k, n=10)
    return d


@lru_cache(None)
def _bentur7():
    K = KLASH
    ren = aktor("ren", [(18, "Sprint_Loop", 0, 1.2), (K - .45, "Sword_Attack_RM", 0, 1), (K + .40, "Sword_Regular_C", 0, 1.1), (K + 1.0, "Sword_Regular_A", 0, 1.1), (K + 1.6, "Sword_Regular_B", 0, 1.1)], [(18, -2.7, 7.6, pi), (K, -2.7, 1.2, pi), (K + .5, -2.9, -1.2, pi), (K + 1.2, -3.4, -4.4, pi - .3), (K + 2.4, -3.0, -8.0, pi)], [(18, 0), (K - .4, 0), (K - .2, .9), (K + .08, 0), (22, 0)])
    kaito = aktor("kaito", [(18, "Sprint_Loop", .2, 1.4), (K - .5, "NinjaJump_Start", .1, 1.3), (K - .05, "Sword_Regular_B", .1, 1), (K + .55, "Roll_RM", .1, 1.4), (K + 1.15, "Sword_Regular_A", 0, 1.2), (K + 1.7, "Sword_Regular_C", 0, 1.2)], [(18, 0, 8.8, pi), (K, 0, 1.4, pi), (K + .6, .1, -1.6, pi), (K + 1.2, .4, -4.8, pi), (K + 2.4, 0, -8.6, pi)], [(18, 0), (K - .5, 0), (K - .15, 2.3), (K + .30, 0), (22, 0)])
    lin = aktor("lin", [(18, "Sprint_Loop", .35, 1.2), (K - .30, "TreeChopping_Loop", .80, 1), (K + .35, "Sword_Regular_C", .1, 1.1), (K + 1.0, "Sword_Regular_A", 0, 1.2), (K + 1.6, "TreeChopping_Loop", .75, 1.1)], [(18, 2.7, 7.8, pi), (K, 2.7, 1.2, pi), (K + .6, 2.8, -.9, pi), (K + 1.4, 3.3, -4.2, pi + .2), (K + 2.4, 3.0, -7.6, pi)], [(18, 0), (K - .55, 0), (K - .25, 1.6), (K + .02, 0), (22, 0)])
    r = np.random.default_rng(23).random((6, 130))
    x = 26 * (r[0] - .5)
    z = -1.0 - 26 * r[1] ** .9
    for i in range(26):                                                        # dua baris terdepan tepat di hadapan ketiganya
        x[i], z[i] = -6.6 + 1.1 * (i % 13) + .4 * (i // 13), -1.3 - 1.7 * (i // 13) - .5 * r[4, i]
    p = np.stack((x, 0 * x, z), 1)
    d = np.min(np.abs(x[:, None] - np.array([-2.7, 2.7, 0])[None]), axis=1)
    th = np.where(z > -4.2, K + .02 + .05 * d, np.where((d < 2.6) & (z > -13), K + .35 + (-4 - z) / 6.5 + .10 * d, 99.0))
    v0 = np.stack((3.2 * (r[2] - .5) * 2 + .55 * x, 6.0 + 5.0 * r[3], -4.5 - 5 * r[4]), 1)
    return ren, kaito, lin, p, th, v0, r


def bentur7_(m, T):
    """Tabrakan pertama melemparkan barisan depan."""
    k = max(0, 1 - 5 * abs(T - KLASH))
    suasana_bakar(m, T, HX + V(0, 3, -2), .04 + .35 * k)
    ren, kaito, lin, p, th, v0, r = _bentur7()
    g = dict(marah=.95, buka=.6, mata=1.05, senyum=-.5)
    ren.gambar(m, T, HX, 1.0, dict(g, sinar=1.0))
    kaito.gambar(m, T, HX, 1.0, dict(g, sinar=1.0))
    lin.gambar(m, T, HX, 1.0, dict(g, sihir=1.0))
    jauh = np.clip(-(p[:, 2]) / 14, 0, 1)
    bala_lempar(m, "orc", HX + p + V(0, 0, -5.8 * .57), .12 * (r[5] - .5), th, v0, T, "lari", 5.8, 9, None, 14.0, 13.0, 7.0, 18.35, 2.4, 1.25)
    for a, q, w, L in ((ren, KLASH, 0, 2.3), (kaito, KLASH, 4, 2.1), (lin, KLASH, 7, 2.4), (ren, KLASH + .62, 0, 2.2), (ren, KLASH + 1.23, 0, 2.2), (kaito, KLASH + 1.38, 4, 2.0), (lin, KLASH + .85, 7, 2.3), (lin, KLASH + 1.22, 7, 2.3)):
        tebas6(m, T, HX, a, q, w, L, 1.05, .14, .06, .8)
    api_tanah7(m, T, HX, 11, 21, 18, 9)


@di_efek
def e_bentur7_(T, eye):
    d = cahaya_api(T)
    K = KLASH
    for i, (x, w) in enumerate(((-2.7, X.API_), (0, X.ES_), (2.7, X.EMAS_))):
        d += X.pukulan(HX + V(x, 1.8, -1.0), T - K, 2.6, w, 0, 60, arah=(0, .4, -1), benih=i, kilat=.25, laju=1.4) + X.dinding_kejut(HX + V(x, .06, -1), T - K, w, 7, 2.0, .7, i) + X.tanah_retak(HX + V(x, .05, -1), T - K, w, 2.6, 2.4, i)
    ren, kaito, lin, *_ = _bentur7()
    for i, (a, q, w) in enumerate(((ren, K + .62, X.API_), (kaito, K + 1.38, X.ES_), (lin, K + .85, X.EMAS_), (ren, K + 1.23, X.API_), (lin, K + 1.3, X.EMAS_))):
        c = HX + a.letak(q)[:3] * V(1, 0, 1) + V(0, 1.9, -1.6)
        d += X.pukulan(c, T - q, 2.2, w, 0, 44, arah=(0, .4, -1), benih=4 + i, kilat=.40)
    return d + X.debu_(HX + V(0, 0, -2), T - K, 3.0, T, 3)
# ---- Ren menarik api keluar dari pohon
RT7 = HX + V(-17.5, 0, -3.0)
GENGGAM = 23.72


def _sumber_api():
    P, r, s = POHON7
    k = np.argsort(np.linalg.norm(P - (RT7 - HX), axis=1))[:5]
    q = np.random.default_rng(41).random((3, 14))
    return [HX + P[k[i % 5]] + V(5.0 * (q[0, i] - .5), 7 + 24 * q[1, i], 5.0 * (q[2, i] - .5)) + 2.5 * unit(RT7 - HX - P[k[i % 5]]) for i in range(14)], k


def tarik7_(m, T):
    """Ren menarik api keluar dari pohon dengan tangan kosong."""
    u = ease(21.3, 22.1, T)
    z = ease(22.0, 23.7, T)
    S, k = _sumber_api()
    dk = set(map(tuple, np.round(POHON7[0][k], 2)))
    suasana_bakar(m, T, RT7 + V(0, 5, 0), .04 + .22 * z * (T < GENGGAM + .1), 24, 1.0, lambda a, p: 1 - .97 * z if tuple(np.round(p, 2)) in dk else 1.0)
    g = ease(GENGGAM - .10, GENGGAM + .04, T)
    v = napas(lerp(lerp(_ubah("siaga", kiri=(-.6, 1.5, .5), kanan=(.6, 1.5, .5)), _ubah("tegak", pinggul=(0, 1.16, 0), condong=(-.20, 0), kiri=(-1.02, 2.72, .15), kanan=(1.02, 2.72, .15), kaki=None) if False else _ubah("tegak", pinggul=(0, 1.16, 0), condong=(-.20, 0), kiri=(-1.02, 2.72, .15), kanan=(1.02, 2.72, .15)), u), _ubah("siaga", pinggul=(0, .98, .1), condong=(.36, 0), kiri=(-.30, 1.62, .95), kanan=(.30, 1.62, .95)), g), T, 1.2)
    v[6:9], v[9:12] = V(-.42, 0, .18), V(.42, 0, -.20)
    v[12:15] += .035 * V(sin(31 * T), cos(27 * T), 0) * z * (1 - g)
    v[15:18] += .035 * V(cos(29 * T), sin(33 * T), 0) * z * (1 - g)
    sosok(m, T, "ren", RT7, pi / 2, v, 1.05, 0, 0, 0, dict(marah=.95, mata=1.05, buka=.25 + .6 * z * (1 - g), senyum=-.5, sinar=max(.02, z)), (0, .5, -1.1))
    c = RT7 + V(.1, 4.7 + .3 * sin(3 * T), 0)                                  # bola api di atas kepala
    R = 1.25 * z * (1 - .92 * ease(GENGGAM - .12, GENGGAM + .02, T))
    if R > .05:
        m.ball(c, .72 * R, PIJAR, 7, n=19, m=13)
        for j in range(15):
            a = 2.4 * j + 7 * T
            d = V(sin(a) * cos(1.3 * j), sin(1.3 * j), cos(a) * cos(1.3 * j))
            nyala(m, c + .60 * R * d, .62 * R, T, j, condong=tuple(1.6 * d - V(0, 1.3, 0)), warna=0)
    if T < GENGGAM + .15:                                                      # sungai api dari setiap pohon
        for i, a in enumerate(S):
            w = np.clip((T - 21.35 - .06 * i) / .75, 0, 1)
            if w <= 0:
                continue
            h = a + V(0, 7, 0) + .35 * (c - a) + V(0, 0, 5 * sin(2.1 * i))
            f = lambda x: (1 - x) ** 2 * a + 2 * x * (1 - x) * h + x * x * c + .5 * sin(pi * x) * V(0, sin(9 * x - 8 * T + i), cos(9 * x - 8 * T + i))
            n = 13
            xs = [(j / n + 1.1 * T) % 1 for j in range(n)]
            xs = [x for x in xs if x < w]
            p = np.array([f(x) for x in xs]).reshape(-1, 3)
            if len(p):
                e = np.array([1.35 * (1 - .60 * x) for x in xs]) * (1 - .9 * ease(23.3, GENGGAM + .1, T))
                ok = np.linalg.norm(p - m.eye, axis=1) > 2.6
                nyala(m, p[ok], e[ok], T, i, condong=tuple(1.2 * unit(a - c)), warna=0)
            x = np.linspace(0, w, 13)
            for x0, x1 in zip(x, x[1:]):
                q0, q1 = f(x0), f(x1)
                if np.linalg.norm(q0 - m.eye) > 2.0:
                    m.rod(q0, q1, .13 * (1 - .4 * x0), PIJAR, 0, 6)


@di_efek
def e_tarik7_(T, eye):
    c = RT7 + V(.1, 4.7, 0)
    d = cahaya_api(T)
    if 21.8 < T < GENGGAM:
        d += X.tersedot(c, T, 5.0, X.API_, 60, 1.5, kuat=.9 * ease(21.8, 22.4, T))
    return d + X.cincin_suar(c, T - GENGGAM, 7.0, X.API_, .5, .06) + X.dinding_kejut(RT7 + V(0, .05, 0), T - GENGGAM, X.API_, 9, 2.4, .6)


# ---- Kaito melindungi yang terluka
KD7, TANCAP7 = HX + V(0, 0, 11.0), 24.98
_XW = np.linspace(-11, 11, 25)
WL7 = HX + np.stack((_XW, 0 * _XW, 7.6 + .035 * _XW ** 2), 1)
TW7 = 3.7 + 1.3 * np.abs(np.sin(2.7 * np.arange(25))) + .035 * _XW ** 2
LUKA7 = ((-2.9, 15.0, .5, "duduk"), (-1.6, 13.4, .3, "rebah"), (3.0, 14.8, -.5, "duduk"), (4.4, 17.2, -.5, "lutut"), (5.6, 13.6, -.8, "rebah"), (-4.7, 17.4, .5, "lutut"))


def terluka(m, T, daftar=LUKA7, c=HX, tatap=None, r=None, tenang=0.0):
    for i, (x, z, y, j) in enumerate(daftar):
        o = c + V(x, 0, z)
        if np.linalg.norm(o + V(0, 1.0, 0) - m.eye) < 1.7:
            continue
        rr = dict(rupa=i, sedih=.8 * (1 - tenang) + .1, marah=0, mata=1.05 if tatap is not None else .8, senyum=-.4 + .7 * tenang, buka=.25 * (.5 + .5 * sin(5 * T + i)) * (1 - tenang), panah=0)
        rr.update((r or {}).get(i, {}))
        if tatap is not None:
            y = ke(o, tatap)
        if j == "duduk":
            v, rig = pose(cuplik("Sitting_Idle_Loop", .7 * T + i))
            sosok(m, T, "elf", o + V(0, -.86, 0), y, v, 1.05, 0, 0, 0, dict(_rig=rig, **rr))
        elif j == "rebah":                                                     # setengah berbaring, bertumpu siku
            v = napas(_ubah("tegak", pinggul=(0, .34, 0), condong=(-.72, 0), kiri=(-.62, .22, -.52), kanan=(.30, .62, .32)), T, .5, i)
            v[6:9], v[9:12] = V(-.22, .02, 1.22), V(.24, .02, 1.05)
            sosok(m, T, "elf", o, y, v, 1.05, 0, 0, 0, rr)
        else:
            sosok(m, T, "elf", o, y, napas(_ubah("lutut", kiri=(-.20, 1.05, .42), kanan=(.36, .85, .40)), T, .8, i), 1.05, 0, 0, 0, rr)
        for q in ((.36, 1.30, .05), (-.30, .8, .32)):                          # perban
            pass


def dinding7_(m, T):
    """Kaito mendirikan dinding es mengelilingi orang-orang yang terluka."""
    suasana_bakar(m, T, HX + V(0, 3, 9), .03 + .18 * max(0, 1 - 4 * abs(T - TANCAP7)))
    terluka(m, T)
    a = ease(24.1, 24.72, T)
    b = ease(TANCAP7 - .16, TANCAP7, T)
    v = lerp(lerp(SIKAP["maju"], _ubah("a_atas", arah=(0, -1, .10), kiri=(-.12, 2.60, .30), kanan=(.12, 2.72, .30)), a), _ubah("tancap", kiri=(-.10, 1.36, .86), kanan=(.10, 1.46, .86)), b)
    o = KD7 + V(0, .9 * sin(pi * ease(24.3, TANCAP7, T)), 3.2 * (1 - a))
    sosok(m, T, "kaito", o, pi, napas(v, T, .7 * b), 1.05, 0, 0, 1.0, dict(marah=.95, mata=1.05, buka=.7 * denyut(24.6, 25.6, T) + .1, senyum=-.5, sinar=1.0, tunduk=-.25 * b))
    d = np.abs(_XW)
    dinding_es(m, WL7, (T - TANCAP7 - .035 * d) / .22, TW7, 3)
    dinding_es(m, WL7 + V(.4, 0, -.9), (T - TANCAP7 - .10 - .035 * d) / .22, .62 * TW7, 5)
    p, r = _orc7()
    q = p + V(0, 0, 6.2 * (T - 22.6))
    henti = 4.6 - 1.7 * np.floor(4 * r[4]) - .8 * r[2]
    kena = q[:, 2] > henti
    q[:, 2] = np.minimum(q[:, 2], henti)
    bala(m, "orc", HX + q[~kena], 0.0, "lari", T, 5, None, 13.0, 2.6, 1.25)
    bala(m, "orc", HX + q[kena], 0.0, "hantam", T, 6, None, 13.0, 2.6, 1.2)


@di_efek
def e_dinding7_(T, eye):
    d = cahaya_api(T) + X.pukulan(KD7 + V(0, .5, -.9), T - TANCAP7, 2.4, X.ES_, 0, 60, benih=1, kilat=.4) + X.dinding_kejut(KD7 + V(0, .05, -.9), T - TANCAP7, X.ES_, 10, 1.6, .6)
    for i in range(0, 25, 4):
        d += X.debu_(WL7[i], T - TANCAP7 - .035 * abs(_XW[i]), 1.5, T, i, (1.6, 2.0, 2.4, 1), 12)
    return d


# ---- Lin sendirian di gerbang hutan
LG7 = GB + V(0, 0, -2.6)
SAPU7 = 32.60
LAMBAT.update(sapu7_=((31.6, 1), (32.60, 1), (32.70, .20), (33.55, .20), (33.68, 1), (36, 1)))


@lru_cache(None)
def _empat_ratus():
    r = np.random.default_rng(77).random((6, 400))
    z = -13.0 - 52 * r[1] ** .85
    x = (2 * r[0] - 1) * (9.5 + .16 * -z)
    for i in range(22):
        x[i], z[i] = -8.4 + 1.6 * (i % 11) + .5 * (i // 11), -12.0 - 1.9 * (i // 11)
    return np.stack((x, 0 * x, z), 1), r


def _hutan_gerbang(m, T, cahaya=.03):
    langit7_(m, T, GB + V(0, 4, -4), cahaya)
    P = POHON7[0]
    api7(m, T, GB, 1.0, 30, per=lambda a, p: 1.0 if abs(p[0]) > 17 else 0.0)
    asap7(m, T, GB)
    abu_api(m, T, GB + V(0, .2, -5), 12, 60, 0, 1.1, 12, .3)


def gerbang7_(m, T):
    """Satu tongkat melawan empat ratus orc."""
    _hutan_gerbang(m, T)
    p, r = _empat_ratus()
    w = r[4] > .45
    bala(m, "orc", GB + p[w], .10 * (r[3][w] - .5), "sorak", T, 5, None, 14.0, 2.6)
    bala(m, "orc", GB + p[~w], .10 * (r[3][~w] - .5), "siaga", T, 6, None, 14.0, 2.6)
    v, rig = pose(cuplik("Sword_Idle", .8 * T))
    v = v.copy()
    u = ease(28.9, 29.4, T)
    a = 11 * (T - 28.9)
    v[15:18] = lerp(V(.62, 1.55, .45), V(.15, 1.75, .95), u * (T < 31))        # tongkat tegak, lalu berputar di depan dada
    v[18:21] = unit(lerp(V(.03, 1, .04), V(cos(a), sin(a), .12), u * (1 - ease(30.4, 30.8, T)))) if T < 30.8 else unit(V(.9, .25, .35))
    if T >= 30.4:
        k = ease(30.4, 30.8, T)
        v[15:18] = lerp(v[15:18], V(.55, 1.45, .30), k)
        v[18:21] = unit(lerp(v[18:21], V(.9, .25, .35), k))
    rig = dict(rig, siku={-1: V(-.8, -.5, .1), 1: V(.8, -.5, .1)})
    sosok(m, T, "lin", LG7, pi, v, 1.05, 0, 0, 1.0, dict(_rig=rig, marah=.9, mata=1.0, senyum=-.45, sihir=.35 + .65 * u, tunduk=-.05))
    daun_gugur(m, T, GB, 10, 30, JINGGA, .2, 12)


@di_efek
def e_gerbang7_(T, eye):
    return X.suar_diam(GB + V(0, 6, -95), 70, X.rupa_warna((1, .42, .10), (.7, .12, .02)), .24) + X.cincin_suar(LG7 + V(0, 1.9, -1), T - 29.45, 3.4, X.EMAS_, .6, .05)


@lru_cache(None)
def _sapu7():
    p, r = _empat_ratus()
    mj = 4.4
    O = V(0, 0, -6.2)
    ph = p + V(0, 0, mj * 1.02)
    d = np.linalg.norm(ph - O, axis=1)
    th = np.where(d < 34, SAPU7 + .015 + .013 * d, 99.0)
    u = (ph - O) / d[:, None]
    kuat = np.clip(1.25 - d / 48, .4, 1.2)
    v0 = u * (9.0 * kuat)[:, None] + np.stack((2.5 * (r[2] - .5), (8.0 + 6.0 * r[3]) * kuat, 0 * d), 1)
    lin = aktor("lin", [(31, "Sprint_Loop", 0, 1.2), (31.72, "NinjaJump_Start", .05, 1.0), (SAPU7 - .30, "TreeChopping_Loop", .80, 1.0), (SAPU7 + .28, "Sword_Regular_C", .1, 1.0), (SAPU7 + 1.0, "Sword_Idle", 0, 1)],
                [(31, 0, -2.0, pi), (31.72, 0, -3.0, pi), (SAPU7, 0, -6.0, pi), (SAPU7 + .4, 0, -6.4, pi), (37, 0, -6.4, pi)], [(31, 0), (31.72, 0), (32.18, 3.1), (SAPU7, .1), (SAPU7 + .12, 0), (37, 0)])
    return p, th, v0, r, lin, mj


def sapu7_(m, T):
    """Hantaman tongkat Lin menyapu seluruh barisan."""
    t = T - SAPU7
    _hutan_gerbang(m, T, .03 + .45 * max(0, 1 - 3.0 * abs(t)))
    p, th, v0, r, lin, mj = _sapu7()
    bala_lempar(m, "orc", GB + p, .10 * (r[5] - .5), th, v0, T, "lari", mj, 9, None, 14.0, 13.0, 6.5, 31.6, 2.4, 1.2)
    lin.gambar(m, T, GB, 1.0, dict(marah=.95, buka=.7, mata=1.0, senyum=-.5, sihir=1.0))
    tebas6(m, T, GB, lin, SAPU7, 7, 3.0, 1.05, .16, .06, 1.0)
    tebas6(m, T, GB, lin, SAPU7 + .62, 7, 2.6, 1.05, .14, .06, .8)
    c = GB + V(0, .10, -7.6)
    if -.42 < t < 1.6:                                                         # lambang yin-yang membentang di tanah
        R = 1.2 + 9.5 * ease(-.02, .35, t)
        if t > -.02:
            taiji(m, c, V(0, 1, 0), R, 0, min(.95, ease(.45, 1.5, t)), atas=(sin(2.5 * T), 0, cos(2.5 * T)))
    if 0 < t < 1.3:
        for h in range(2):
            for j in range(26):
                a = 2 * pi * j / 26 + (3 * t if h else -3 * t)
                R = 1.5 + 25 * t ** .8 - 1.2 * h
                q = c + V(R * sin(a), .5 + .4 * sin(5 * a), R * cos(a))
                if np.linalg.norm(q - m.eye) > 5.5:
                    m.ball(q, .17 * (1 - t / 1.3), PIJAR if h else CAT, 7 if h else NAVY, n=8, m=6)
    daun_gugur(m, T, GB, 10, 40, JINGGA, .4, 12)


@di_efek
def e_sapu7_(T, eye):
    t = T - SAPU7
    c = GB + V(0, .06, -7.6)
    d = X.pukulan(c + V(0, .8, 0), t, 5.0, X.EMAS_, 0, 110, benih=1, kilat=.45, laju=1.7) + X.dinding_kejut(c, t, X.EMAS_, 30, 4.5, 1.2, 1) + X.dinding_kejut(c, t - .08, X.BAJA_, 22, 3.0, 1.0, 2) + X.tanah_retak(c, t, X.EMAS_, 7.5, 4, 3)
    for i in range(7):
        a = pi + .75 * (i - 3) * .6
        d += X.debu_(c + (5 + 1.6 * i % 4) * V(sin(a), 0, cos(a)), t - .10 - .03 * i, 2.6, T, i)
    return d + X.suar_diam(GB + V(0, 6, -95), 70, X.rupa_warna((1, .42, .10), (.7, .12, .02)), .24)


# ---- Wrath melangkahi dinding
PIJAK7 = 37.32


def _pose_langkah(T):
    a, b, c = ease(35.15, 36.15, T), ease(36.70, PIJAK7, T), ease(PIJAK7, PIJAK7 + .35, T)
    v = _ubah("siaga", pinggul=(0, 1.12 + .16 * a - .22 * b, .02 + .06 * a), condong=(.10 - .22 * a + .42 * b, .10 * a * (1 - b)), kiri=(-1.20, 1.45 + .4 * a - .2 * b, .45), kanan=(1.20, 1.25 + .7 * a - .5 * b, .55))
    v[6:9] = V(-.36, 0, -.10 - .75 * b)
    v[9:12] = V(.34, 1.42 * a * (1 - b) ** .7, -.05 + .95 * a - .10 * b)
    return v


def langkah7_(m, T):
    """Lalu Wrath melangkahi dinding itu."""
    g = np.exp(-5 * max(0, T - PIJAK7)) * (T > PIJAK7)
    suasana_bakar(m, T, HX + V(0, 6, 4), .03 + .15 * g)
    s = 3.85
    z = lerp(-.4, 5.4, ease(35.2, PIJAK7, T))
    wrath(m, T, HX + V(-.6, .10 * g * sin(40 * T), z), 0, _pose_langkah(T), s, dict(buka=.30 + .55 * denyut(PIJAK7, 38.6, T), tunduk=.30, mata=1.0), .5)
    j = HX + V(-.6 + .34 * s, 0, 5.4 + .85 * s)                                # bekas pijakan
    d = np.linalg.norm(WL7 - HX - V(.7, 0, 7.6), axis=1)
    rusak = np.clip((3.6 - d) / 1.6, 0, 1) * ease(PIJAK7 - .22, PIJAK7 + .02, T)
    dinding_es(m, WL7, np.ones(25), TW7 * (1 - .95 * rusak), 3)
    dinding_es(m, WL7 + V(.4, 0, -.9), np.ones(25), .62 * TW7 * (1 - .95 * rusak), 5)
    t = T - PIJAK7
    if t > -.12:
        pecah(m, HX + V(.7, 1.6, 7.6), t + .12, 60, 10, 3, .50, (0, .5, .6), 1.6, LANGIT)
    terluka(m, T, tatap=HX + V(0, 9, z), r={i: dict(mata=1.3, buka=.45, tunduk=-.30) for i in range(6)})
    u = ease(36.45, 37.0, T)
    v, rig = pose(campur(campur(cuplik("Sword_Idle", T), cuplik("Roll_RM", .1 + 1.3 * max(0, T - 36.45)), ease(36.4, 36.55, T)), cuplik("Crouch_Idle_Loop", T), ease(37.05, 37.35, T)))
    sosok(m, T, "kaito", lerp(KD7, HX + V(-4.6, 0, 13.4), u), pi + 1.0 * u * (1 - ease(37.0, 37.3, T)), v, 1.05, 0, 0, 1.0, dict(_rig=rig, marah=.8, mata=1.15, buka=.4, senyum=-.5, sinar=.7, tunduk=-.2))


@di_efek
def e_langkah7_(T, eye):
    j = HX + V(-.6 + .34 * 3.85, 0, 5.4 + .85 * 3.85)
    t = T - PIJAK7
    return cahaya_api(T) + X.dinding_kejut(j + V(0, .06, 0), t, X.API_, 12, 2.4, .7) + X.tanah_retak(j + V(0, .05, 0), t, X.API_, 4.6, 4, 2) + X.debu_(j, t, 3.4, T, 1) + X.debu_(j + V(1.5, 0, 1), t - .08, 2.6, T, 2) + X.pukulan(HX + V(.7, 2.6, 7.4), T - 37.10, 2.8, X.ES_, 0, 60, benih=3, kilat=.3)


# ---- setiap pukulan membuatnya tumbuh
OW7 = HX + V(-.6, 0, 6.0)
LAMBAT.update(tumbuh7_=((38.1, 1), (38.70, 1), (38.78, .22), (39.42, .22), (39.52, 1), (41.06, 1), (41.14, .22), (41.60, .22), (41.70, 1), (43.86, 1), (43.94, .28), (44.45, .28), (44.55, 1), (47, 1)))
_w7 = lambda t: waktu("tumbuh7_", t)
R7, G7a, K7, G7b, G7c, SW7, HT7 = (_w7(t) for t in (38.76, 39.86, 41.12, 41.86, 42.36, 43.12, 43.92))
S_TUMBUH = tumbuh((30, 3.85), (G7a, 4.6), (G7b, 5.1), (G7c, 5.7))


def _gerak7():
    return gerak_wrath("tumbuh", (37.5, "diam"), (R7 - .3, "diam"), (R7 + .10, "kena_muka"), (G7a - .12, "kumpul"), (G7a + .30, "buka"), (K7 - .25, "diam"), (K7 + .10, "kena_muka"), (G7b - .08, "kumpul"), (G7b + .25, "buka"), (G7c + .1, "buka"), (SW7 - .30, "a_sapu"), (SW7, "t_sapu"), (SW7 + .22, "l_sapu"), (HT7 - .28, "a_hantam"), (HT7, "t_hantam"), (HT7 + .4, "l_hantam"), (46, "l_hantam"))


@lru_cache(None)
def _dua7():
    ren = aktor("ren", [(37.5, "Sprint_Loop", 0, 1.2), (R7 - .75, "NinjaJump_Start", .1, 1.0), (R7 - .45, "Sword_Attack_RM", 0, 1.0), (R7 + .45, "Sword_Idle", 0, 1), (G7c, "Sprint_Loop", 0, 1.2), (SW7 - .45, "Sword_Attack_RM", 0, 1), (SW7 + .02, "Hit_Knockback_RM", 0, .7), (SW7 + .95, "Crouch_Idle_Loop", 0, 1)],
                [(37.5, -7.0, 17.5, 2.6), (R7 - .72, -4.6, 13.0, 2.6), (R7, -1.9, 9.4, 2.7), (R7 + .75, -4.8, 13.6, 2.6), (G7c, -4.8, 13.8, 2.6), (SW7, -2.0, 10.0, 2.7), (SW7 + .85, -7.6, 19.6, 2.5), (47, -7.7, 20.0, 2.5)],
                [(37.5, 0), (R7 - .72, 0), (R7 - .1, 5.6), (R7 + .08, 5.4), (R7 + .72, 0), (SW7 - .5, 0), (SW7, 3.4), (SW7 + .3, 3.8), (SW7 + .85, 0), (47, 0)])
    kaito = aktor("kaito", [(37.5, "Sword_Idle", 0, 1), (K7 - 1.0, "Sprint_Loop", 0, 1.5), (K7 - .72, "NinjaJump_Start", .1, 1.0), (K7 - .45, "Sword_Attack_RM", 0, 1.0), (K7 + .45, "Sword_Idle", 0, 1), (HT7 - .6, "Sprint_Loop", 0, 1.4), (HT7 + .03, "Hit_Knockback_RM", 0, .7), (HT7 + 1.0, "Crouch_Idle_Loop", 0, 1)],
                  [(37.5, 6.2, 17.0, -2.6), (K7 - 1.0, 6.2, 17.0, -2.6), (K7 - .7, 3.8, 13.4, -2.7), (K7, .6, 9.6, -2.8), (K7 + .8, 3.8, 14.4, -2.7), (HT7 - .6, 3.8, 14.4, -2.7), (HT7, 1.4, 12.4, -2.8), (HT7 + .9, 5.2, 21.2, -2.6), (47, 5.3, 21.6, -2.6)],
                  [(37.5, 0), (K7 - .7, 0), (K7 - .1, 6.8), (K7 + .08, 6.6), (K7 + .78, 0), (HT7, 0), (HT7 + .38, 3.2), (HT7 + .9, 0), (47, 0)])
    return ren, kaito


def tumbuh7_(m, T):
    """Ren menebas, ia tumbuh. Kaito menebas, ia tumbuh lagi."""
    k = max(0, 1 - 6 * min(abs(T - q) for q in (R7, K7, SW7, HT7)))
    suasana_bakar(m, T, OW7 + V(0, 6, 2), .04 + .30 * k)
    s = S_TUMBUH(T)
    tw = denyut(G7a - .1, G7a + .9, T) + denyut(G7b - .1, G7c + .7, T)
    wrath(m, T, OW7, 0, _gerak7()(T), s, dict(buka=.30 + .55 * tw, tunduk=.18 - .30 * tw, senyum=-.4 + .9 * tw))
    ren, kaito = _dua7()
    g = dict(marah=.95, buka=.6, mata=1.05, senyum=-.5, sinar=1.0)
    ren.gambar(m, T, HX, 1.0, g)
    kaito.gambar(m, T, HX, 1.0, g)
    tebas6(m, T, HX, ren, R7, 0, 3.0, 1.05, .16, .06, 1.0)
    tebas6(m, T, HX, kaito, K7, 4, 2.8, 1.05, .16, .06, 1.0)
    d = np.linalg.norm(WL7 - HX - V(.7, 0, 7.6), axis=1)
    dinding_es(m, WL7, np.ones(25), TW7 * np.where(d < 7.0, .02, .7), 3)
    for q, c in ((G7a, 9), (G7b, 11), (G7c, 13)):                              # pecahan tanah melayang saat ia tumbuh
        serpih(m, OW7 + V(0, .3, 3), T - q, 26, c, int(q), .42, ARANG, HX[1], (0, 1.0, 0)) if 0 < T - q < 1.6 else None
    api_tanah7(m, T, OW7, 11, 20, 16, 12)


@di_efek
def e_tumbuh7_(T, eye):
    d = cahaya_api(T)
    ren, kaito = _dua7()
    for i, (q, a, w) in enumerate(((R7, ren, X.API_), (K7, kaito, X.ES_))):
        c = HX + a.letak(q)[:3] + V(.4, 1.6, -1.5)
        d += X.pukulan(c, T - q, 3.4, w, None, 80, benih=i, kilat=.38, laju=1.5) + X.cincin_suar(c, T - q - .03, 6.0, w, .6, .04)
    for i, q in enumerate((G7a, G7b, G7c)):
        d += X.dinding_kejut(OW7 + V(0, .06, 0), T - q, X.API_, 13 + 3 * i, 3.0, .8, i) + X.cincin_suar(OW7 + V(0, 8 + 1.5 * i, 2.5), T - q, 9 + 2 * i, X.API_, .6, .05)
        d += X.tersedot(OW7 + V(0, 9 + i, 3), T, 7, X.API_, 50, 1.6, kuat=.9 * denyut(q - .35, q + .1, T)) if q - .35 < T < q + .1 else []
    c = HX + V(-1.6, 4.4, 10.2)
    d += X.pukulan(c, T - SW7, 3.6, X.API_, None, 70, arah=(-.4, .3, 1), benih=6, kilat=.35, laju=1.5)
    g = HX + V(-.4, .06, 12.4)
    return d + X.dinding_kejut(g, T - HT7, X.API_, 20, 4.2, .9, 7) + X.tanah_retak(g, T - HT7, X.API_, 6.5, 4, 5) + X.ledakan_(g, T - HT7, 2.0, T, True, 4, True, .25) + X.pukulan(g + V(0, .8, 0), T - HT7, 3.8, X.API_, 0, 80, benih=8, kilat=.3, laju=1.6)


# ---- benci aku
_EL = [(-6.0 + 1.75 * i + .5 * (i % 2), 22.0 + 1.9 * (i % 2)) for i in range(8)]
BARIS7 = np.array([(x, 0, z) for x, z in _EL])
S_BENCI = tumbuh((40, 5.7), (46.25, 6.0), (47.2, 6.4), (50.45, 6.9), (51.42, 7.6))


def _benang_benci(m, T, P, c, u, n=9):
    """Kemarahan para elf mengalir seperti benang merah ke dada Wrath."""
    for i, a in enumerate(P):
        h = .5 * (a + c) + V(2.5 * sin(2.3 * i), 5.5, 0)
        f = lambda x: (1 - x) ** 2 * a + 2 * x * (1 - x) * h + x * x * c + .35 * sin(pi * x) * V(sin(8 * x - 6 * T + i), cos(8 * x - 6 * T + i), 0)
        x = np.linspace(0, u, n + 1)
        q = [f(z) for z in x]
        for j, (p0, p1) in enumerate(zip(q, q[1:])):
            if np.linalg.norm(p0 - m.eye) > 1.4:
                m.rod(p0, p1, .085, PIJAR, 2, 5)
                m.rod(p0, p1, .035, PIJAR, 0, 5)
        for j in range(3):
            z = (1.0 * T + j / 3 + .13 * i) % 1
            if z < u and np.linalg.norm(f(z) - m.eye) > 1.6:
                m.ball(f(z), .20 * (1 - .4 * z), PIJAR, 2, n=8, m=6)


def benci7_(m, T):
    """Para elf berteriak dengan segala yang telah hilang dari mereka, dan ia meminumnya."""
    suasana_bakar(m, T, HX + V(0, 4, 18), .04)
    s = S_BENCI(T)
    h = ease(45.6, 46.4, T)
    v = lerp(W_DIAM, W_BUKA, h)
    wrath(m, T, OW7, 0, v, s, dict(buka=.25 + .4 * h, senyum=-.3 + 1.0 * h, tunduk=-.25 * h, mata=1.0 - .5 * h))
    b = .5 + .5 * sin(9 * T)
    teriak = ease(44.95, 45.25, T)
    pasukan_elf(m, T, HX + BARIS7, pi, lambda i: ease(45.5 + .1 * (i % 4), 46.2 + .1 * (i % 4), T) * (1 - ease(46.55 + .12 * (i % 3), 46.62 + .12 * (i % 3), T)), 0, lambda i: dict(buka=(.80 + .20 * sin(11 * T + i)) * teriak, marah=1.0, sedih=.4, mata=1.1, senyum=.25, tunduk=-.15, arah=(0, .55, 1)))
    c = OW7 + V(0, 1.95 * s, .45 * s)
    _benang_benci(m, T, HX + BARIS7 + V(0, 2.6, 0), c, ease(45.5, 46.6, T))
    r = np.random.default_rng(12).random((3, 24))
    A = HX + np.stack((14 * (r[0] - .5), 2.2 + 0 * r[0], 21 + 3 * r[1]), 1)
    B = OW7 + np.stack((.55 * s * (2 * r[1] - 1), s * (1.2 + 1.2 * r[2]), .45 * s + 0 * r[0]), 1)
    hujan_panah(m, T, A, B, 46.6 + .55 * r[2], .55, 1.2)
    api_tanah7(m, T, OW7, 9, 14, 12, 12)


@di_efek
def e_benci7_(T, eye):
    s = S_BENCI(T)
    c = OW7 + V(0, 1.95 * s, .5 * s)
    d = cahaya_api(T)
    if T > 45.6:
        d += X.tersedot(c, T, 8.0, X.rupa_warna((1, .16, .10), (.6, .02, .05)), 70, 1.3, kuat=.9 * ease(45.6, 46.3, T))
    for i, q in enumerate((46.25, 47.2)):
        d += X.cincin_suar(c, T - q, 11 + 2 * i, X.API_, .7, .05)
    return d


MELEDAK = 51.42


@lru_cache(None)
def _lempar_elf():
    r = np.random.default_rng(3).random((3, 8))
    M = MELEDAK
    k = []
    for i, (x, _, z) in enumerate(BARIS7):
        t0 = M + .10 + .02 * i
        k.append(aktor("elf", [(48, "Idle_Shield_Loop", .3 * i, 1), (t0, "Hit_Knockback_RM", 0, .75), (t0 + .95, "Crouch_Idle_Loop", 0, 1)], [(48, x, z, pi), (t0, x, z, pi), (t0 + .9, 1.45 * x, z + 8 + 2 * r[0, i], pi), (54, 1.47 * x, z + 8.3 + 2 * r[0, i], pi)], [(48, 0), (t0, 0), (t0 + .4, 2.0 + 1.6 * r[1, i]), (t0 + .9, 0), (54, 0)], 1.08))
    ren = aktor("ren", [(48, "Crouch_Idle_Loop", 0, 1), (49.6, "Sword_Block", .1, .4), (M + .08, "Hit_Knockback_RM", 0, .75), (M + 1.0, "Crouch_Idle_Loop", 0, 1)], [(48, -4.4, 15.4, pi - .3), (M + .06, -4.4, 15.4, pi - .3), (M + .95, -7.0, 27.0, pi - .3), (54, -7.1, 27.4, pi - .3)], [(48, 0), (M + .06, 0), (M + .42, 3.4), (M + .95, 0), (54, 0)])
    kaito = aktor("kaito", [(48, "Crouch_Idle_Loop", .5, 1), (49.6, "Sword_Block", .1, .4), (M + .08, "Hit_Knockback_RM", 0, .75), (M + 1.0, "Crouch_Idle_Loop", 0, 1)], [(48, 4.6, 16.0, pi + .3), (M + .06, 4.6, 16.0, pi + .3), (M + .95, 6.6, 28.0, pi + .3), (54, 6.7, 28.4, pi + .3)], [(48, 0), (M + .06, 0), (M + .42, 3.9), (M + .95, 0), (54, 0)])
    return k, ren, kaito


def tawa7_(m, T):
    """Ya, tawanya. Bencilah aku."""
    t = T - MELEDAK
    suasana_bakar(m, T, OW7 + V(0, 9, 4), .05 + .45 * max(0, 1 - 2.6 * abs(t)))
    s = S_BENCI(T)
    b = bicara(T) if 48.3 < T < 51.15 else 0
    u = ease(50.95, 51.25, T)
    g = ease(MELEDAK - .08, MELEDAK + .10, T)
    v = lerp(lerp(_ubah("siaga", pinggul=(0, 1.16, .05), condong=(.12, 0), kiri=(-1.10, 1.25, .60), kanan=(.95, 1.70 + .06 * sin(9 * T), .75)), W_KUMPUL, u), _ubah("tegak", condong=(-.38, 0), kiri=(-1.42, 2.35, .20), kanan=(1.42, 2.35, .20)), g)
    ha = .5 + .5 * sin(17 * T)
    wrath(m, T, OW7, 0, v, s, dict(buka=max(1.0 * b, .30 + .30 * ha * (T < 50.2), .95 * g), senyum=.7 - 1.2 * g, tunduk=.34 - .06 * ha - .30 * g, mata=1.0), .8)
    k, ren, kaito = _lempar_elf()
    for i, a in enumerate(k):
        a.gambar(m, T, HX, 1.0, dict(rupa=i, marah=.4, sedih=.6, buka=.6 * (t > 0), mata=1.15, miring=None))
    ren.gambar(m, T, HX, 1.0 if t < .1 else .02, dict(marah=.8, buka=.5, mata=1.0, senyum=-.5))
    kaito.gambar(m, T, HX, 1.0 if t < .1 else .02, dict(marah=.8, buka=.5, mata=1.0, senyum=-.5))
    if -.5 < t < 1.6:                                                          # kobaran api menyapu keluar
        n = 34
        R = 3.5 + 20 * ease(0, .8, t)
        a = 2 * pi * np.arange(n) / n
        p = OW7 + np.stack((R * np.sin(a), 0 * a, R * np.cos(a)), 1)
        h = (3.2 + 2.2 * np.sin(5 * a + 3 * T)) * ease(-.02, .12, t) * (1 - ease(.75, 1.5, t))
        ok = np.linalg.norm(p - m.eye, axis=1) > 5
        nyala(m, p[ok], h[ok], T, 6, warna=0)
    api_tanah7(m, T, OW7, 8, 13, 14, 12)


@di_efek
def e_tawa7_(T, eye):
    t = T - MELEDAK
    s = S_BENCI(T)
    d = cahaya_api(T)
    if 51.0 < T < MELEDAK:
        d += X.tersedot(OW7 + V(0, 1.6 * s, .5 * s), T, 10, X.API_, 80, 1.8, kuat=1.0)
    d += X.dinding_kejut(OW7 + V(0, .06, 0), t, X.API_, 26, 7.0, 1.0, 1) + X.dinding_kejut(OW7 + V(0, .06, 0), t - .10, X.rupa_warna((1, .16, .10), (.6, .02, .05)), 20, 5.0, .9, 2)
    return d + X.pukulan(OW7 + V(0, 1.7 * s, .6 * s), t, 8.0, X.API_, None, 120, benih=4, kilat=.30, laju=1.7) + X.tanah_retak(OW7 + V(0, .05, 1), t, X.API_, 10, 4, 6)


# ############################################################ babak 3: satu anak panah terakhir
SO7 = AN + V(0, .05, -1.4)                                                     # tempat Sorrel berlutut


def _sorrel(m, T, o, yaw, v, r=None, senjata=1.0):
    rr = dict(marah=.15, senyum=-.25, mata=1.05, panah=0, rupa=0)
    rr.update(r or {})
    return sosok(m, T, "sorrel", o, yaw, v, 1.05, 0, 0, senjata, rr)


def _pose_lutut(T, getar=1.0, angkat=0.0):
    q = getar * .022
    v = napas(_ubah("lutut", condong=(.16, 0), kiri=(-.42, 1.12, .62), kanan=(.22, 1.34 + .45 * angkat, .70), arah=(.50, .84, .20)), 1.6 * T, 1.0)
    v[12:15] += q * V(sin(43 * T), cos(39 * T), sin(35 * T))
    v[15:18] += q * V(cos(41 * T), sin(47 * T), cos(37 * T))
    v[18:21] = unit(v[18:21] + 2.2 * q * V(sin(45 * T), 0, cos(42 * T)))
    return v


def _bawah(m, T, besar=7.6, r=None, v=None, tenang=0.0):
    """Lapangan di bawah: Wrath, orc yang mengamuk, dan hutan terbakar."""
    wrath(m, T, OW7, 0, W_DIAM if v is None else v, besar, dict(dict(buka=.5), **(r or {})), .8)
    p, q = _acak(90, 11, 27, 5)
    bala(m, "orc", HX + p, 6.3 * q if tenang < .5 else hadap_ke(p, V(0, 0, 36)), "sorak" if tenang < .5 else "siaga", T, 5, None, 5.0, 3.0)


def naik7_(m, T):
    """Tinggi di pohon terakhir, seorang elf bernama Sorrel."""
    suasana_bakar(m, T, AN, .03, 30)
    _bawah(m, T)
    o, a, D = _sorrel(m, T, SO7, pi, _pose_lutut(T, .4, .5 * ease(56.2, 57.0, T)), dict(sedih=.6, tunduk=.20 - .1 * ease(56.2, 57, T), angin=(.5 + .3 * sin(2 * T), .1, .4), buka=.12))
    panah_(m, a + .85 * D, D, T, 1.5)
    if T > 56.6:
        m.ball(a + .80 * D + .05 * (m.eye - a) / np.linalg.norm(m.eye - a), .002 + .10 * denyut(56.8, 57.5, T), PIJAR, 7, n=9, m=7)
    abu_api(m, T, AN + V(0, -6, -6), 9, 60, 0, 1.0, 14, .3, 9)


@di_efek
def e_naik7_(T, eye):
    return cahaya_api(T, HX, 60, .20)


def gemetar7_(m, T):
    """Rumahnya terbakar."""
    suasana_bakar(m, T, AN, .03, 34)
    _bawah(m, T, 7.6, None, lerp(W_DIAM, W_BUKA, .5 + .5 * sin(1.7 * T)))
    o, a, D = _sorrel(m, T, SO7, pi, _pose_lutut(T, .8), dict(sedih=.9, marah=0, tunduk=.10, angin=(.6 + .3 * sin(2 * T), .1, .5), mata=1.1, buka=.1))
    panah_(m, a + .85 * D, D, T, 1.5)
    abu_api(m, T, AN + V(0, -6, -7), 9, 70, 0, 1.0, 14, .3, 9)


@di_efek
def e_gemetar7_(T, eye):
    return cahaya_api(T, HX, 60, .22)


def tangan7_(m, T):
    """Tangannya gemetar."""
    suasana_bakar(m, T, AN + V(0, 0, 6), .03, 20)
    o, a, D = _sorrel(m, T, SO7, pi, _pose_lutut(T, 1.6), dict(sedih=1.0, marah=0, tunduk=.26, angin=(.6 + .3 * sin(2 * T), .1, .5), mata=1.0, buka=.10, senyum=-.5))
    panah_(m, a + .85 * D, D, T, 1.5)
    for d in (-1, 1):                                                          # air mata
        z = (.8 * (T - 59.4) + .4 * (d > 0)) % 1
        m.ball(SO7 + 1.05 * V(-.17 * d, 1.98 - .34 * z, -.64), .002 + .042 * sin(pi * z), PIJAR, 4, n=8, m=6)
    abu_api(m, T, AN + V(0, -4, -2), 6, 40, 0, .8, 12, .3, 9)
# ---- jangan beri dia amarah
LM7 = AN + V(1.75, .05, -1.7)
MDR7 = 61.34


def mendarat7_(m, T):
    """Lin mendarat di sampingnya."""
    suasana_bakar(m, T, AN + V(0, 0, 6), .03, 20)
    b = bicara(T) if 62.55 < T < 65.45 else 0
    o, a, D = _sorrel(m, T, SO7, pi, _pose_lutut(T, 1.2 * (1 - .5 * ease(63.5, 65, T))), dict(sedih=.8, marah=0, tunduk=.20 - .22 * ease(61.4, 61.8, T), toleh=-.62 * ease(61.4, 61.8, T), angin=(.5 + .3 * sin(2 * T), .1, .4), mata=1.1, buka=.08, senyum=-.4))
    panah_(m, a + .85 * D, D, T, 1.5)
    t = T - MDR7
    if t < 0:
        v, rig = pose(cuplik("NinjaJump_Start", .5))
        o = LM7 + V(.4, 7.5 * (-t / .5) ** 1.2 if t > -.5 else 9, .9 * min(1, -t / .5))
        sosok(m, T, "lin", o, pi + 1.0, v, 1.05, 0, 0, 1.0, dict(_rig=rig, marah=.5, mata=1.0))
    else:
        w = ease(0, .30, t)
        r = ease(.45, .95, t)
        v = napas(lerp(SIKAP["jongkok"], _ubah("lutut", condong=(.10, 0), kiri=(-.36, .95, .52), kanan=(.40, 1.30, .60), arah=(.05, 1, .06)), max(w * .4, r)), T, .8, 2)
        yaw = -pi / 2 - .45
        v = tangan_ke(v, LM7, yaw, 1.05, lerp(LM7 + V(-.4, 1.1, -.4), SO7 + V(.40, 1.62, -.12), ease(.9, 1.4, t)), False)
        sosok(m, T, "lin", LM7, yaw, v, 1.05, 0, 0, 1.0, dict(marah=.05, sedih=.15, mata=1.0, buka=b, senyum=.05, tunduk=.05, sihir=.25))
    abu_api(m, T, AN + V(0, -4, -2), 6, 40, 0, .8, 12, .3, 9)


@di_efek
def e_mendarat7_(T, eye):
    return X.debu_(LM7, T - MDR7, 1.4, T, 1)


def _lambat_dunia(T, a=66.6, b=68.5, sisa=.12):
    """Jam dunia yang melambat begitu Sorrel memejamkan mata."""
    if T < a:
        return T
    u = np.clip((T - a) / (b - a), 0, 1)
    return a + (b - a) * (u - (1 - sisa) * u * u / 2) + max(0, T - b) * sisa


def _angin(m, T, c, r=2.2, h=3.2, u=1.0, n=5, benih=0):
    """Pita angin berwarna mint yang berputar pelan."""
    for i in range(n):
        a0 = 2 * pi * i / n + .9 * T + benih
        p = [c + V((r + .25 * sin(3 * x + i)) * sin(a0 + 2.0 * x), h * (((.13 * T + i / n) % 1) * .8 + .22 * x), (r + .25 * sin(3 * x + i)) * cos(a0 + 2.0 * x)) for x in np.linspace(0, 1, 12)]
        for j, (x, y) in enumerate(zip(p, p[1:])):
            if np.linalg.norm(x - m.eye) > 3.4:
                m.rod(x, y, .026 * u * sin(pi * (j + 1) / 12) + .003, PIJAR, 5 if i % 2 else 7, 5)


def pejam7_(m, T):
    """Di tengah perang, ia menarik napas."""
    d = _lambat_dunia(T)
    q = ease(66.5, 68.5, T)
    suasana_bakar(m, d, AN + V(0, 0, 6), .03 * (1 - q), 20)
    tutup = ease(66.35, 66.95, T)
    hirup = ease(68.6, 69.55, T) * (1 - ease(69.75, 70.7, T))
    g = 1.2 * (1 - ease(66.8, 68.2, T))
    v = _pose_lutut(d, g)
    v[1] += .07 * hirup
    v[3] -= .16 * hirup
    v[12:15] += .05 * hirup * V(-1, .6, 0)
    v[15:18] += .05 * hirup * V(1, .6, 0)
    b = .35 * ease(69.70, 69.9, T) * (1 - ease(70.4, 70.8, T))
    o, a, D = _sorrel(m, T, SO7, pi, v, dict(sedih=.6 * (1 - q), marah=0, tunduk=-.02 - .10 * hirup, toleh=.10 * (1 - tutup), angin=(.5 + .2 * sin(1.2 * T), .15 * q, .35), mata=1.05 * (1 - tutup) + .02, buka=b, senyum=-.3 + .45 * q))
    panah_(m, a + .85 * D, D, T, 1.5)
    if q > .05:
        _angin(m, T, SO7, 1.9, 3.4, q, 5)
        daun_gugur(m, .55 * T, SO7 + V(0, -1, 0), 5, 26, HIJAU, .10, 7, 71)
    v = napas(_ubah("lutut", condong=(.10, 0), kiri=(-.36, .95, .52), kanan=(.40, 1.30, .60), arah=(.05, 1, .06)), T, .8, 2)
    if T < 67.0:
        v = tangan_ke(v, LM7, -pi / 2 - .45, 1.05, SO7 + V(.40, 1.62, -.12), False)
    if np.linalg.norm(LM7 + V(0, 1.5, 0) - m.eye) > 2.0:
        sosok(m, T, "lin", LM7 + V(.9 * ease(67.0, 67.8, T), 0, .5 * ease(67.0, 67.8, T)), -pi / 2 - .45, v, 1.05, 0, 0, 1.0, dict(marah=0, mata=.9, senyum=.1))


@di_efek
def e_pejam7_(T, eye):
    return X.cincin_suar(SO7 + V(0, 1.7, 0), T - 69.75, 3.2, X.HIJAU_, 1.6, .035) + X.cincin_suar(SO7 + V(0, 1.7, 0), T - 70.05, 4.4, X.HIJAU_, 1.7, .025)


# ---- api di ujung panah, es di ujung panah
ST7 = AN + V(0, .05, -1.9)                                                     # Sorrel berdiri membidik
SASAR = lambda: OW7 + V(0, 1.95 * 7.6, .45 * 7.6)


def _bidik_sorrel(T, tarik=1.0):
    v = _ubah("siaga", pinggul=(0, 1.24, 0), condong=(-.03, 0), puntir=.90, kiri=(.36, 1.56, 1.02), kanan=(.62, 1.62, .10))
    v[6:9], v[9:12] = V(-.26, 0, .34), V(.30, 0, -.32)
    return napas(v, .8 * T, .5)


def _busur7(v, o=None, s=1.05):
    """Letak tangan busur Sorrel di dunia (menghadap -z) dan arah bidikannya."""
    o = ST7 if o is None else o
    c = o + s * (rot(pi) @ (v[12:15] * V(1, 1, 1) - V(0, 1.35, 0)) + V(0, 1.35, 0))
    return c, unit(SASAR() - c)


def _pemanah(m, T, tarik, r=None, api=0.0, es=0.0, lepas=False, putar_=0.0, genggam=1.0):
    v = _bidik_sorrel(T, tarik)
    c, D = _busur7(v)
    _sorrel(m, T, ST7, pi, v, dict(dict(miring=1.0, genggam=genggam, tarikan=.72 * tarik, bidik=.02 + (0 if lepas else .70 * tarik), arah=tuple(rot(pi).T @ D), angin=(.35, .1, .35)), **(r or {})))
    p = c + (.62 + .22 * (1 - tarik)) * D
    if not lepas:
        panah_(m, p, D, T, 1.55, 1.12, api, es, putar_)
    return p, D


def apies7_(m, T):
    """Ren menaruh apinya di anak panah itu. Kaito menaruh esnya."""
    d = _lambat_dunia(T)
    suasana_bakar(m, d, AN + V(0, 0, 6), .02, 20)
    a, e = ease(71.75, 72.6, T), ease(73.35, 74.1, T)
    p, D = _pemanah(m, T, .35 + .65 * ease(73.9, 74.7, T), dict(mata=.04 + .0 * T, marah=0, senyum=.02, sedih=.1, tunduk=-.02), a, e, False, 3.2 * T)
    for i, (n, x, t0, w) in enumerate((("ren", -1.0, 71.2, a), ("kaito", 1.0, 72.95, e))):
        o = AN + V(1.62 * x - .42 * (x < 0) + .5 * x * (1 - ease(t0 - .5, t0 + .1, T)), .05, -2.85)
        yaw = -x * pi / 2 - x * .25
        v = napas(_ubah("tegak", pinggul=(0, 1.26, 0), condong=(.14, 0), kiri=(-.5, 1.05, .15), kanan=(.5, 1.05, .15)), T, .8, i)
        h = ease(t0, t0 + .55, T) * (1 - ease(t0 + 1.75, t0 + 2.3, T))
        q = p - .22 * D + V(.24 * x, .02, 0)
        v = tangan_ke(v, o, yaw, 1.05, lerp(o + V(-.35 * x, 1.1, -.2), q, h), x < 0)
        sosok(m, T, n, o, yaw, v, 1.05, 0, 0, 0, dict(marah=.35, mata=.95, senyum=-.05, sinar=.9 * h, tunduk=.10), (0, .1, -.6))
        if h > .1:
            for j in range(5):
                b = 2 * pi * j / 5 + 6 * T
                z = q + .20 * V(0, sin(b), cos(b))
                nyala(m, z, .26 * h, T, j, warna=0) if x < 0 else kristal(m, z, unit(V(0, sin(b), cos(b))), .24 * h, .045, 0, .010)
    _angin(m, T, ST7 + V(0, 0, -.3), 2.6, 3.4, .8, 4)
    daun_gugur(m, .55 * T, ST7 + V(0, -1, 0), 5, 22, HIJAU, .10, 7, 71)


@di_efek
def e_apies7_(T, eye):
    v = _bidik_sorrel(T, .35 + .65 * ease(73.9, 74.7, T))
    c, D = _busur7(v)
    p = c + .7 * D
    return X.cincin_suar(p, T - 72.05, 1.9, X.API_, .7, .05) + X.cincin_suar(p, T - 73.65, 1.9, X.ES_, .7, .05) + X.suar_diam(p, .9, X.API_, .30 * ease(71.8, 72.6, T)) + X.suar_diam(p, .9, X.ES_, .30 * ease(73.4, 74.1, T))


# ---- medan perang terdiam
def hening7_(m, T):
    """Seluruh medan perang terdiam."""
    d = _lambat_dunia(T)
    u = ease(74.9, 75.9, T)
    suasana_bakar(m, d, AN, .02, 34)
    _bawah(m, T, 7.6, dict(buka=.35 * (1 - u), tunduk=.15 - .42 * u, marah=1 - .5 * u, mata=1.0), lerp(W_DIAM, _ubah("tegak", kiri=(-.95, 1.05, .30), kanan=(.95, 1.05, .30)), u), 1.0 if T > 75.1 else 0)
    _pemanah(m, T, 1.0, dict(mata=.04, marah=0, senyum=.02), 1.0, 1.0, False, 3.2 * T)
    _angin(m, T, ST7 + V(0, 0, -.3), 2.6, 3.4, .8, 4)
    for x, n, z in ((-2.5, "ren", -.9), (-3.4, "kaito", .8)):
        o = AN + V(x, .05, z)
        if np.linalg.norm(o + V(0, 1.6, 0) - m.eye) > 2.2:
            main(m, T, n, o, pi, "Idle_Loop", T + x, 1.05, .02, dict(marah=.4))
    o = AN + V(-1.7, .05, 2.0)
    if np.linalg.norm(o + V(0, 1.6, 0) - m.eye) > 2.2:
        main(m, T, "lin", o, pi, "Idle_Loop", T, 1.05, 1.0, {})


@di_efek
def e_hening7_(T, eye):
    c, D = _busur7(_bidik_sorrel(T, 1.0))
    p = c + .6 * D
    return X.suar_diam(p, 1.6, X.API_, .35) + X.suar_diam(p, 1.6, X.ES_, .35)


# ---- ia melepaskannya
LEPAS7 = 78.34
LAMBAT.update(lepas7_=((77.6, 1), (78.24, 1), (78.36, .16), (79.20, .16), (79.42, .9), (81, 1)))


def lepas7_(m, T):
    """Ia melepaskannya, dan angin membawanya."""
    d = _lambat_dunia(T)
    suasana_bakar(m, d, AN + V(0, 0, 6), .02 + .25 * max(0, 1 - 5 * abs(T - LEPAS7)), 20)
    t = T - LEPAS7
    buka = ease(77.75, 78.1, T)
    lps = t > 0
    p, D = _pemanah(m, T, 1.0, dict(mata=.04 + 1.02 * buka, marah=.25 * buka, senyum=.0, angin=(.25, .15, .35 + 1.6 * ease(0, .06, t))), 1.0, 1.0, lps, 3.2 * T, 1 - ease(0, .10, t))
    if lps:
        q = p + 24 * t ** 1.15 * D
        if np.linalg.norm(q - m.eye) > 1.2:
            panah_(m, q, D, T, 1.55, 1.12, 1.0, 1.0, 9 * T)
        x = unit(np.cross(D, up))
        y = np.cross(x, D)
        for j in range(5):                                                     # gelang angin yang ditinggalkan panah
            z = p + (.5 + 1.5 * j) * D
            u = np.clip((np.linalg.norm(q - p) - .5 - 1.5 * j) / 2.4, 0, 1)
            if 0 < u < 1:
                cincin(m, z, .30 + 1.1 * u, .045 * (1 - u), np.column_stack((x, D, y)), (7, 5, 7, 4, 0)[j], 33)
        for h in range(3):
            f = lambda s_: p + s_ * D + .22 * (cos(3 * s_ - 14 * T + 2.1 * h) * x + sin(3 * s_ - 14 * T + 2.1 * h) * y)
            L = np.linalg.norm(q - p)
            s_ = np.linspace(max(0, L - 4.5), L, 14)
            for a, b in zip(s_, s_[1:]):
                if np.linalg.norm(f(a) - m.eye) > 1.2:
                    m.rod(f(a), f(b), .035, PIJAR, (0, 4, 5)[h], 5)
    _angin(m, T, ST7 + V(0, 0, -.3), 2.4, 3.4, 1.0, 5)
    daun_gugur(m, .9 * T, ST7 + V(0, -1, -1), 5, 30, HIJAU, .14, 7, 71)


@di_efek
def e_lepas7_(T, eye):
    c, D = _busur7(_bidik_sorrel(T, 1.0))
    p = c + .7 * D
    t = T - LEPAS7
    d = X.cincin_suar(p, t, 3.4, X.HIJAU_, .5, .05, D) + X.cincin_suar(p, t - .05, 5.0, X.BAJA_, .6, .04, D)
    if t < 0:
        d += X.suar_diam(p, 1.1, X.API_, .3) + X.suar_diam(p, 1.1, X.ES_, .3)
    return d


# ---- satu anak panah melintasi hutan yang terbakar
_JP = [(79.0, 1.5, 28.6, 47), (79.5, .8, 27.6, 39), (79.9, 0, 26.5, 31), (80.5, -9, 21.5, 19), (81.15, -21, 12.5, 7), (81.8, -26.0, 5.8, -5.5), (82.45, -21.5, 3.6, -19), (83.1, -6, 3.2, -25.5), (83.75, 11, 4.6, -23), (84.3, 25.0, 7.5, 1), (84.75, 23.0, 11.0, 16), (85.15, 14.0, 13.5, 20.0), (85.6, 2.0, 15.0, 13.0)]
_jpk = np.array(_JP)
_jalur_panah = PchipInterpolator(_jpk[:, 0], _jpk[:, 1:])
_jt = np.linspace(79.0, 85.6, 266)
_jpp = gaussian_filter1d(_jalur_panah(_jt), 5, axis=0, mode="nearest")


def jejak_panah(T):
    return HX + np.array([np.interp(T, _jt, _jpp[:, i]) for i in range(3)])


def terbang7_(m, T):
    """Satu anak panah melintasi hutan yang terbakar."""
    d = 70 + .30 * (T - 70)
    P = POHON7[0]
    lewat = lambda a, p: 1 - .97 * max([0.0] + [float(np.clip((T - t0) / .30, 0, 1)) for t0 in np.arange(80.4, T, .22) if np.hypot(*(jejak_panah(t0) - HX - p)[[0, 2]]) < 15.5])
    suasana_bakar(m, d, jejak_panah(T) + V(0, -2, 0), .03, 34, 1.0, lewat, 40)
    wrath(m, T, OW7, .5 * sin(1.1 * (T - 80)), napas(_ubah("tegak", kiri=(-.95, 1.05, .30), kanan=(.95, 1.05, .30)), T, .5), 7.6, dict(buka=.15, tunduk=-.10, marah=.6))
    p, q = _acak(90, 11, 27, 5)
    j = jejak_panah(T) - HX
    dk = np.linalg.norm((p - j) * V(1, 0, 1), axis=1)
    ok = dk > 2.4
    bala(m, "orc", HX + p[ok], hadap_ke(p[ok], j), "siaga", T, 5, None, 9.0, 6.0)
    a, D = jejak_panah(T), unit(jejak_panah(T + .03) - jejak_panah(T - .03))
    panah_(m, a, D, T, 1.6, 1.5, 1.0, 1.0, 9 * T)
    x = unit(np.cross(D, up))
    y = np.cross(x, D)
    for h in range(4):                                                         # pita angin berpilin di belakang panah
        k = [jejak_panah(T - .022 * i) + (.30 + .035 * i) * (cos(.55 * i - 13 * T + pi / 2 * h) * x + sin(.55 * i - 13 * T + pi / 2 * h) * y) for i in range(12)]
        for i, (u, w) in enumerate(zip(k, k[1:])):
            if np.linalg.norm(u - m.eye) > 2.6 and T - .022 * i > 79.8:
                m.rod(u, w, .055 * (1 - i / 12), PIJAR, (0, 5, 4, 7)[h], 5)
    r = np.random.default_rng(5).random((4, 60))
    for i in range(60):                                                        # daun dan bara tersedot di belakangnya
        s_ = .10 + .75 * r[0, i]
        z = jejak_panah(T - s_) + (.6 + 1.8 * s_) * (cos(7 * T + 9 * r[1, i]) * x + sin(7 * T + 9 * r[1, i]) * y)
        if np.linalg.norm(z - m.eye) > 1.2 and T - s_ > 80:
            if i % 3:
                segi(m, z + .10 * np.array([[-1, -.6, 0], [1, -.6, 0], [.8, .7, 0], [-.8, .7, 0]]) @ (rot(9 * T + i) @ tilt(7 * T + i)).T, CAT, (HIJAU, SAGE, KUNING)[i % 3])
            else:
                m.ball(z, .06, PIJAR, 0, n=6, m=4)


@di_efek
def e_terbang7_(T, eye):
    a = jejak_panah(T)
    return X.suar_diam(a, 1.7, X.API_, .32) + X.suar_diam(a, 1.7, X.ES_, .32)


# ---- menembusnya seperti bisikan
TB7 = 85.98
LAMBAT.update(tembus7_=((85.1, 1), (85.74, 1), (85.90, .13), (87.25, .13), (87.50, 1), (92, 1)))
LUBANG = OW7 + V(0, 1.98 * 7.6, .40 * 7.6)


def _retak_cahaya(m, T, o, s, u):
    """Cahaya api dan es merembes dari dadanya."""
    for i in range(11):
        a = 2 * pi * i / 11 + .3
        q = [o + V(0, 0, .05 * s) + s * V((.05 + .50 * x) * sin(a + .5 * sin(5 * x + i)), (.05 + .50 * x) * cos(a + .5 * sin(5 * x + i)), -.10 * x * x) for x in np.linspace(0, u, 6)]
        for x, y in zip(q, q[1:]):
            m.rod(x, y, .020 * s, PIJAR, 0 if i % 2 else 4, 6)
            m.rod(x, y, .009 * s, PIJAR, 7, 5)


def tembus7_(m, T):
    """Ia menembus Wrath seperti bisikan."""
    d = 70 + .30 * (T - 70)
    suasana_bakar(m, d, OW7 + V(0, 10, 4), .03, 30, .55)
    k = ease(TB7 + .30, TB7 + .85, T)
    s = 7.6
    v = lerp(_ubah("tegak", kiri=(-.95, 1.05, .30), kanan=(.95, 1.05, .30)), _ubah("tegak", pinggul=(0, 1.26, 0), condong=(.12, 0), kiri=(-.85, 1.15, .35), kanan=(.12, 1.98, .66)), k)
    wrath(m, T, OW7, 0, v, s, dict(buka=.12 + .35 * k, tunduk=-.08 + .45 * k, marah=.6 - .6 * k, sedih=.7 * k, mata=1.0 + .2 * k), .5)
    z = 26.0 * (T - TB7)                                                       # panah bergerak lurus menembus dada
    p = LUBANG + V(0, .04 * z, -z)
    if z < 46 and np.linalg.norm(p - m.eye) > 1.5:
        panah_(m, p, V(0, .04, -1), T, 1.6, 2.4, 1.0, 1.0, 9 * T)
        for h in range(4):
            f = lambda x: p + V((.35 + .05 * x) * cos(1.3 * x - 13 * T + pi / 2 * h), (.35 + .05 * x) * sin(1.3 * x - 13 * T + pi / 2 * h) - .04 * x, x)
            for i in range(15):
                if np.linalg.norm(f(.6 * i) - m.eye) > 1.2:
                    m.rod(f(.6 * i), f(.6 * i + .6), .10 * (1 - i / 15), PIJAR, (0, 5, 4, 7)[h], 5)
    if T > TB7:
        u = ease(TB7, TB7 + .12, T)
        m.ball(LUBANG + V(0, 0, .02), .42 * u, PIJAR, 7, n=17, m=11)
        cincin(m, LUBANG + V(0, 0, .12), .62 * u, .10, tilt(pi / 2), 0, 33)
        cincin(m, LUBANG + V(0, 0, .16), .80 * u, .07, tilt(pi / 2), 4, 33)
        _retak_cahaya(m, T, LUBANG + V(0, 0, .02), s, .75 * ease(TB7 + .45, TB7 + 1.7, T))
        q = LUBANG + V(0, .15, -.85 * s)
        for j in range(4):                                                     # gelang angin di punggungnya
            t = (T - TB7 - .13 - .05 * j) / .7
            if 0 < t < 1:
                cincin(m, q + V(0, 0, -1.2 * j), .5 + 3.8 * t, .10 * (1 - t), tilt(pi / 2), (7, 5, 4, 0)[j], 41)
    daun_gugur(m, .7 * T, OW7 + V(0, 8, 6), 13, 60, HIJAU, .08, 14, 71)


@di_efek
def e_tembus7_(T, eye):
    t = T - TB7
    d = X.cincin_suar(LUBANG + V(0, 0, .3), t, 5.0, X.BAJA_, .5, .035, V(0, 0, 1)) + X.cincin_suar(LUBANG + V(0, 0, .3), t - .03, 3.4, X.HIJAU_, .45, .03, V(0, 0, 1))
    if t > 0:
        d += X.suar_diam(LUBANG + V(0, 0, .5), 3.4, X.API_, .28) + X.suar_diam(LUBANG + V(0, 0, .5), 3.4, X.ES_, .28)
    return d


# ---- untuk pertama kalinya ia merasa kecil
def _besar_susut(T):
    return float(kw(T, (88.6, 7.6), (89.15, 7.3), (89.55, 5.0), (89.8, 4.6), (90.15, 2.4), (90.4, 2.2), (90.8, .92), (91.2, .88), (99, .88)))


PO7, QO7 = _acak(64, 5.2, 17, 8)


def _orc_menatap(m, T, gerak="siaga", sela=2.8):
    bala(m, "orc", OW7 + PO7, hadap_ke(PO7, V(0, 0, 0)), gerak, T, 5, None, 14.0, sela)


def _suasana_reda(m, T, pusat, api=.35):
    suasana_bakar(m, 70 + .5 * (T - 70), pusat, .02, 26, api, None, 36)


def kecil7_(m, T):
    """Untuk pertama kalinya, ia merasa kecil."""
    _suasana_reda(m, T, OW7 + V(0, 4, 0), .45)
    s = _besar_susut(T)
    k = ease(90.6, 91.1, T)
    v = lerp(_ubah("tegak", pinggul=(0, 1.22, 0), condong=(.24, 0), kiri=(-.45, 1.55, .62), kanan=(.45, 1.55, .62)), _ubah("tegak", pinggul=(0, 1.26, 0), condong=(.10, 0), kiri=(-.40, 1.30, .55), kanan=(.40, 1.30, .55)), k)
    wrath(m, T, OW7, 0, v, s, dict(buka=.30, tunduk=.30 - .55 * k, marah=0, sedih=.95, mata=1.25, senyum=-.7, toleh=.45 * sin(3.2 * T) * k), .8)
    if T < 91.0:
        _retak_cahaya(m, T, OW7 + s * V(0, 1.98, .42), s, .85 * (1 - ease(90.5, 91.0, T)))
    r = np.random.default_rng(4).random((4, 70))
    for i in range(70):                                                        # amarah yang diminumnya terbang pergi sebagai bara
        t = (T - 88.8 - 1.9 * r[0, i]) / 1.6
        if 0 < t < 1:
            a = 2 * pi * r[1, i]
            s0 = _besar_susut(88.8 + 1.9 * r[0, i])
            p = OW7 + V((.5 * s0 + 7 * t) * sin(a), s0 * (.4 + 2.2 * r[2, i]) + 6 * t, (.5 * s0 + 7 * t) * cos(a))
            if np.linalg.norm(p - m.eye) > 1.6:
                nyala(m, p, .75 * (1 - t), T, i, warna=0)
    _orc_menatap(m, T)


@di_efek
def e_kecil7_(T, eye):
    d = []
    for i, (q, s) in enumerate(((89.35, 6), (89.98, 3.5), (90.6, 1.6))):
        c = OW7 + V(0, 1.9 * s, 0)
        d += X.cincin_suar(c, T - q, 1.7 * s + 1.5, (X.API_, X.ES_, X.BAJA_)[i], .6, .05) + X.debu_(OW7, T - q, .5 * s + .6, T, i)
    return d


# ---- pintu hitam menelannya
PH7 = OW7 + V(0, 0, -5.6)
TARIK7, HILANG7 = 93.75, 94.98


def jerit7_(m, T):
    """Ia menjerit, dan sebuah pintu hitam menelannya."""
    _suasana_reda(m, T, OW7 + V(0, 3, 0), .40 * (1 - ease(94.9, 96.3, T)))
    u = ease(92.45, 93.1, T)
    w = ease(95.25, 95.75, T)
    if u > .02 and w < .98:
        pintu_hitam(m, T, PH7 - V(0, 7.0 * w, 0), u, ease(92.9, 93.3, T) * (1 - ease(95.02, 95.22, T)), 1.0)
    if T < HILANG7 + .02:
        k = ease(TARIK7 - .35, TARIK7, T)
        x = np.clip((T - TARIK7) / (HILANG7 - TARIK7), 0, 1)
        o = OW7 + V(0, 1.1 * k * (1 - .3 * x) + .5 * x, -5.35 * x ** 1.7)
        jerit = ease(91.85, 92.05, T) * (1 - .3 * denyut(92.9, 93.4, T))
        if k < .5:
            v = lerp(_ubah("tegak", condong=(-.22, 0), kiri=(-1.10, 1.35, .30), kanan=(1.10, 1.35, .30)), _ubah("siaga", condong=(.30, 0), kiri=(-.8, 1.8, .9), kanan=(.8, 1.8, .9)), ease(92.9, 93.3, T))
        else:
            v = _ubah("udara", condong=(.75, 0), kiri=(-.62, 2.35, 1.0), kanan=(.62, 2.35, 1.0))
            v[6:9], v[9:12] = V(-.24, .75, -1.0), V(.26, .9, -.9)
        v = v.copy()
        v[12:15] += .10 * k * V(sin(23 * T), cos(21 * T), 0)
        v[15:18] += .10 * k * V(cos(22 * T), sin(25 * T), 0)
        wrath(m, T, o, 0, v, .88 * (1 - .55 * ease(.7, 1, x)), dict(buka=.95 * jerit, tunduk=-.30 * jerit, marah=.6 * (1 - k), sedih=.4 + .5 * k, mata=1.2, senyum=-.6, toleh=.5 * ease(92.6, 92.9, T) * (1 - ease(93.1, 93.4, T))), 1.2)
    a = hadap_ke(PO7, V(0, 0, 0))
    lari = T > 95.15
    if not lari:
        _orc_menatap(m, T, sela=6.5)
    else:                                                                      # orc kabur ke segala arah
        q = PO7 + lawan(PO7, V(0, 0, 0)) * (7.0 * np.maximum(0, T - 95.2 - .30 * QO7))[:, None]
        ok = T > 95.2 + .30 * QO7
        bala(m, "orc", OW7 + q[ok], a[ok] + pi, "lari", T, 5, None, 14.0, 9.0, 1.4)
        bala(m, "orc", OW7 + q[~ok], a[~ok], "siaga", T, 5, None, 14.0, 9.0)
        for i, (n, x, z) in enumerate((("ren", -2.3, 6.2), ("kaito", 2.2, 6.0), ("lin", .1, 4.6))):   # ketiga pahlawan maju, perang selesai
            w = ease(95.05 + .08 * i, 95.95 + .08 * i, T)
            o = OW7 + V(x * (1.5 - .5 * w), 0, z + 8.5 * (1 - w))
            if np.linalg.norm(o + V(0, 1.6, 0) - m.eye) > 2.4:
                vv, rig = pose(campur(cuplik("Jog_Fwd_Loop", 1.2 * T + .3 * i), cuplik("Idle_Loop", T + i), ease(95.8, 96.1, T)))
                sosok(m, T, n, o, pi, vv, 1.05, 0, 0, (.02, .02, 1.0)[i], dict(_rig=rig, marah=.4))


@di_efek
def e_jerit7_(T, eye):
    c = PH7 + V(0, 3.0, .3)
    d = X.cincin_suar(OW7 + V(0, 2.4, .6), T - 91.98, 3.6, X.API_, .5, .05) + X.debu_(PH7 + V(0, 0, .8), T - 92.5, 2.2, T, 1) + X.dinding_kejut(PH7 + V(0, .05, .8), T - 93.0, X.UNGU_, 6, 1.8, .7)
    if 93.0 < T < 95.2:
        d += X.tersedot(c, T, 6.5, X.UNGU_, 70, 1.4, arah=(0, 0, 1), kuat=ease(93.0, 93.4, T) * (1 - ease(94.95, 95.2, T)))
    return d + X.cincin_suar(c, T - HILANG7, 5.0, X.UNGU_, .5, .06) + X.debu_(PH7, T - 95.4, 2.4, T, 3)


# ############################################################ babak 4: malam sesudah perang
def malam_hutan(m, T, pusat, cahaya=.05):
    langit7_(m, T, pusat, cahaya, 2, 1.0)
    for i, (x, z) in enumerate(((-7.5, 8), (7.8, 9.5), (-5.5, 19), (6.5, 20.5), (-11, -3), (11.5, -2), (0, -11))):
        if np.linalg.norm(HX + V(x, 1, z) - m.eye) > 2.5:
            lentera(m, HX + V(x, 0, z), 1.15)
    r = np.random.default_rng(9).random((4, 46))
    for i in range(46):                                                        # kunang-kunang kembali
        p = HX + V(26 * (r[0, i] - .5) + .8 * sin(.7 * T + i), .6 + 5 * r[1, i] + .4 * sin(1.1 * T + 2 * i), 6 + 30 * (r[2, i] - .5) + .8 * cos(.6 * T + i))
        g = .5 + .5 * sin(1.8 * T + 6 * r[3, i])
        if np.linalg.norm(p - m.eye) > 1.5 and g > .1:
            m.ball(p, .055 * g, PIJAR, 5 if i % 3 else 3, n=6, m=4)


PASIEN = HX + V(.75, 0, 14.4)
SEMBUH7 = ((-6.4, 9.4, 1.0, "duduk"), (-2.0, 6.8, .5, "lutut"), (-5.2, 12.8, 1.3, "rebah"), (-3.4, 15.4, 1.6, "duduk"), (-2.6, 18.0, 2.2, "lutut"), (-7.4, 16.6, 1.5, "rebah"))
_jl7 = _garis((95, -5.0, 6.6, .75), (96.6, -3.9, 8.0, .75), (98.7, -.2, 11.8, .60), (99.3, .35, 12.55, .30), (110, .35, 12.55, .20))


def luka7_(m, T):
    """Malam itu Sorrel berjalan di antara orang-orang yang terluka."""
    malam_hutan(m, T, HX + V(.5, 2.2, 13.2), .05 + .10 * ease(100.0, 100.6, T))
    terluka(m, T, SEMBUH7, HX, None, None, .35)
    x, z, yaw = _jl7(T)
    j = ease(98.7, 99.4, T)
    o = HX + V(x, 0, z)
    h = ease(99.6, 100.1, T)
    if j < .98:
        v, rig = pose(cuplik("Walk_Loop", 1.05 * T))
        w, rg = pose(campur(cuplik("Walk_Loop", 1.05 * T), cuplik("Fixing_Kneeling", 1.6), j))
        sosok(m, T, "sorrel", o, yaw, w, 1.05, 0, 0, 0, dict(_rig=rg, marah=0, sedih=.35, mata=.95, senyum=.05, tunduk=.10, angin=(.1, 0, .2)))
    else:
        v, rig = pose(cuplik("Fixing_Kneeling", 1.6 + .08 * sin(1.3 * T)))
        v = v.copy()
        q = PASIEN + V(-.10, .95, -.42)
        for k, d in ((False, -1), (True, 1)):
            v = tangan_ke(v, o, yaw, 1.05, lerp(o + V(.3 * d, 1.0, .5), q + V(.16 * d, .10, 0), h), k)
        rig = dict(rig, siku={-1: V(-.8, -.5, 0), 1: V(.8, -.5, 0)})
        sosok(m, T, "sorrel", o, yaw, v, 1.05, 0, 0, 0, dict(_rig=rig, marah=0, sedih=.25 * (1 - ease(101.2, 101.8, T)), mata=.85 - .45 * denyut(99.9, 101.6, T), senyum=.05 + .45 * ease(101.2, 101.9, T), tunduk=.16, angin=(.1, .10 * h, .2)))
    u = ease(100.6, 101.7, T)                                                  # anak elf yang terluka
    v = napas(_ubah("tegak", pinggul=(0, .40, 0), condong=(-.36, 0), kiri=(-.52, .32, -.34), kanan=(.26, .74, .42)), T, .6, 3)
    v[6:9], v[9:12] = V(-.22, .02, 1.05), V(.24, .02, 1.18)
    oo, a, D = sosok(m, T, "elf", PASIEN, pi, v, .88, 0, 0, 0, dict(rupa=0, sedih=.85 * (1 - u), marah=0, mata=.8 + .3 * u, senyum=-.45 + 1.2 * u, buka=.15 * denyut(101.3, 102.0, T), tunduk=.22, panah=0))
    s = 1 - ease(100.4, 101.5, T)                                              # goresan merah di lengannya menutup
    for i in range(3):
        if s > .03:
            c = a + V(.02 + .05 * i, .20 + .06 * i, .16)
            m.rod(c - .13 * s * V(1, .35, 0), c + .13 * s * V(1, .35, 0), .026, CAT, BATA, 6)
    if h > .05:                                                                # cahaya hijau penyembuh
        c = PASIEN + V(-.10, 1.05, -.40)
        for i in range(16):
            w = 2 * pi * i / 16 + 1.2 * T
            y = ((.45 * T + i / 16) % 1)
            p = c + V(.55 * (1 - .4 * y) * sin(w), -.35 + 1.7 * y, .55 * (1 - .4 * y) * cos(w))
            m.ball(p, .002 + .055 * h * sin(pi * y), PIJAR, 5, n=7, m=5)
        for i in range(2):
            y = (.55 * T + .5 * i) % 1
            cincin(m, PASIEN + V(-.05, .10 + .9 * y, -.35), .95 - .35 * y, .028 * h * sin(pi * y), eye3, 5, 33)
        for i in range(9):                                                     # bunga kecil bermekaran di sekelilingnya
            w = 2 * pi * i / 9
            g = ease(100.6 + .10 * i, 101.0 + .10 * i, T)
            p = PASIEN + V(1.35 * sin(w), 0, -.2 + 1.25 * cos(w))
            if g > .03:
                m.rod(p, p + V(0, .34 * g, 0), .022, CAT, HIJAU, 5)
                for k in range(5):
                    e = 2 * pi * k / 5
                    m.ball(p + V(.085 * g * sin(e), .37 * g, .085 * g * cos(e)), .055 * g, CAT, KERTAS if i % 2 else KUNING, n=7, m=5)
                m.ball(p + V(0, .40 * g, 0), .045 * g, PIJAR, 3, n=7, m=5)


@di_efek
def e_luka7_(T, eye):
    c = PASIEN + V(-.10, 1.05, -.40)
    return X.suar_diam(c, 1.9, X.HIJAU_, .34 * ease(99.8, 100.5, T)) + X.cincin_suar(c, T - 100.55, 2.4, X.HIJAU_, 1.0, .04) + X.cincin_suar(c, T - 101.4, 3.4, X.HIJAU_, 1.2, .03)


RTU7 = HX + V(0, .0, 3.4)
_PSK = np.array([(1.55 * (i - 6) + .4 * (j % 2), 0, -1.2 - 2.1 * j) for j in range(9) for i in range(13)])


def ratu7_(m, T):
    """Kalian berdarah untuk orang asing. Sekarang kami akan berdarah untuk kalian."""
    malam_hutan(m, T, HX + V(0, 2.5, 5), .06)
    b = bicara(T) if 102.3 < T < 103.85 or 105.3 < T < 107.2 else 0
    k = ease(105.3, 106.0, T)
    putar(m, RTU7, [2.1, 1.75, 1.62, 1.60, .02], [-.05, .08, .26, .32, .32], CAT, COKELAT, garis=.05, n=23)
    putar(m, RTU7, [1.1, 1.18, 1.18, 1.1], [.325, .33, .335, .335], CAT, KHEKI, garis=0, n=23)
    v = napas(lerp(_ubah("tegak", kiri=(-.60, 1.30, .42), kanan=(.72, 1.62, .62)), _ubah("tegak", condong=(.10, 0), kiri=(-.50, 1.02, .14), kanan=(-.04, 1.66, .46)), k), T, .8)
    sosok(m, T, "ratu_elf", RTU7 + V(0, .32, 0), 0, v, 1.14, 0, 0, 0, dict(marah=.05, sedih=.2, mata=.95, buka=b, senyum=.10 + .10 * k, tunduk=.06 + .06 * k))
    p = _PSK[(np.abs(_PSK[:, 0]) > 1.6) | (_PSK[:, 2] < -3)]
    t0 = 105.5 + .11 * np.abs(p[:, 0]) * .5 + .12 * (-p[:, 2] / 2.1) * .6
    lt = T > t0
    bala(m, "elf", HX + p[~lt], 0.0, "siaga", .6 * T, 4, 1.06, 11.0, 2.5)      # seluruh pasukan berlutut barisan demi barisan
    bala(m, "elf", HX + p[lt], 0.0, "lutut", .4 * T, 4, 1.06, 11.0, 2.5)
    for i, (n, x, z) in enumerate((("ren", -2.15, 8.2), ("kaito", 2.15, 8.3), ("lin", 3.7, 7.4))):
        o = HX + V(x, 0, z)
        if np.linalg.norm(o + V(0, 1.7, 0) - m.eye) > 1.9:
            main(m, T, n, o, pi + (.18, -.18, -.35)[i], "Idle_Loop", .8 * T + i, 1.05, (.02, .02, 1.0)[i], dict(marah=.1, sedih=.2, mata=.95, tunduk=.10 * k))


def _rombongan(m, T, r=None, kecuali=()):
    """Ren, Kaito, dan Lin berdiri di belakang."""
    for i, (n, x, z, y) in enumerate((("ren", -1.9, 4.8, .22), ("kaito", 2.6, 4.6, -.30), ("lin", .55, 3.6, -.05))):
        o = HX + V(x, 0, z)
        if n not in kecuali and np.linalg.norm(o + V(0, 1.7, 0) - m.eye) > 1.9:
            main(m, T, n, o, y, "Idle_Loop", .8 * T + i, 1.05, (.02, .02, 1.0)[i], dict(dict(marah=.05, mata=1.0, senyum=.15), **(r or {})))


SK7 = HX + V(.35, 0, 8.0)
AMBIL7 = 108.15


def busur7_(m, T):
    """Sorrel mengambil busurnya. Ke mana sekarang?"""
    malam_hutan(m, T, HX + V(0, 2.2, 8), .06)
    _rombongan(m, T)
    b = bicara(T) if 109.0 < T < 110.0 else 0
    u = ease(107.45, AMBIL7 - .1, T) * (1 - ease(AMBIL7 + .05, 108.75, T))      # membungkuk lalu tegak
    e = ease(AMBIL7, 108.9, T)
    v = napas(_ubah("tegak", pinggul=(0, 1.34 - .36 * u, -.10 * u), condong=(.72 * u, 0), kiri=lerp(lerp(V(-.52, 1.10, .16), V(-.36, .42, .72), u), V(-.56, 1.62, .62), e), kanan=(.54, 1.05, .18)), T, .8)
    ada = T > AMBIL7 - .02
    sosok(m, T, "sorrel", SK7, -.05, v, 1.05, 0, 0, 1.0 if ada else 0, dict(miring=0.0, arah=(.25 * (1 - e), .05 - .1 * (1 - e), 1), marah=.15 * e, sedih=0, mata=1.0, buka=b, senyum=.10 + .30 * e, tunduk=.10 * u - .02, angin=(.45, .05, .25), panah=6))
    if not ada:                                                                # busurnya tergeletak di atas akar
        bola(m, SK7 + V(-.45, .10, .95), V(.75, .22, .30), CAT, rot(.3), .04, BULU_TUA, 13, 8)
        q = SK7 + V(-.42, .42, .82)
        from monster import busur_
        busur_(m, q, unit(V(.15, .55, 1)), 0, 1.25, EMAS)


def nib7_(m, T):
    """Kaum dwarf, kata Nib. Tetapi gerbang mereka tidak pernah terbuka."""
    malam_hutan(m, T, HX + V(0, 1.6, 8), .06)
    _rombongan(m, T, dict(tunduk=.16))
    b = bicara(T) if 110.3 < T < 111.12 or 112.05 < T < 113.5 else 0
    g = ease(111.9, 112.3, T)
    o = HX + V(.15, .0, 9.2)
    y = .30 * abs(sin(pi * ease(110.25, 110.6, T)))

    def v_(v):
        v = v.copy()
        v[12:15] = lerp(v[12:15], V(-.72, 1.45 + .05 * sin(6 * T), .55), g)
        v[15:18] = lerp(v[15:18], V(.72, 1.45 + .05 * cos(6 * T), .55), g)
        return v
    _nib(m, T, o + V(0, y, 0), .10, "Idle_Talking_Loop" if T < 111.8 else "Idle_Loop", T, dict(buka=b, sedih=.15 + .55 * g, mata=1.2 + .15 * g, telinga=-.05 + .45 * g, senyum=.15 - .4 * g, toleh=.15 * sin(1.7 * T), tunduk=-.12), .86, v_)
    q = HX + V(-1.35, 0, 7.6)
    if np.linalg.norm(q + V(0, 1.7, 0) - m.eye) > 1.8:
        sosok(m, T, "sorrel", q, .35, napas(_ubah("tegak", kiri=(-.56, 1.50, .60), kanan=(.54, 1.05, .18)), T, .8), 1.05, 0, 0, 1.0, dict(arah=(0, .05, 1), marah=0, mata=1.0, senyum=.1, tunduk=.22, angin=(.4, 0, .2), panah=6))


# ---- gerbang itu terbuka malam ini
def gunung7_(m, T):
    """Ia menunjuk ke gunung. Malam ini gerbangnya terbuka."""
    langit7_(m, T, GG + V(0, 12, 16), .12, 2, 0)
    c = GN + V(0, 0, 4)
    u = ease(113.85, 114.3, T)

    def v_(v):
        v = v.copy()
        v[15:18] = lerp(v[15:18], V(.50, 2.02, 1.30), u)
        return v
    if np.linalg.norm(c + V(0, 1.2, 0) - m.eye) > 1.5:
        _nib(m, T, c, pi, "Idle_Loop", T, dict(telinga=.35, sedih=.6, mata=1.3, buka=.2, tunduk=-.05), .86, v_)
    for i, (n, x, z) in enumerate((("ren", -2.1, 1.5), ("kaito", 2.3, 1.4), ("lin", 3.7, 2.6), ("sorrel", -3.6, 2.6))):
        o = c + V(x, 0, z)
        if np.linalg.norm(o + V(0, 1.7, 0) - m.eye) > 1.9:
            if n == "sorrel":
                sosok(m, T, n, o, pi, napas(_ubah("tegak", kiri=(-.56, 1.45, .60), kanan=(.54, 1.05, .18)), T, .8), 1.05, 0, 0, 1.0, dict(arah=(0, .05, 1), angin=(.4, 0, .2)))
            else:
                main(m, T, n, o, pi, "Idle_Loop", .8 * T + i, 1.05, (.02, .02, 1.0)[i])
    r = np.random.default_rng(13).random((4, 60))
    for i in range(60):                                                        # debu emas melayang keluar dari gerbang
        z = (.10 * T + r[0, i]) % 1
        p = GG + V(26 * (r[1, i] - .5) * (1 + z), 2 + 30 * r[2, i] + 3 * z, 2 + 46 * z)
        if np.linalg.norm(p - m.eye) > 3:
            m.ball(p, .002 + .20 * sin(pi * z), PIJAR, 3, n=7, m=5)
    for i in range(9):                                                         # kaum dwarf berdiri diam di ambang pintu, matanya emas
        x = -8.8 + 2.2 * i
        o = GG + V(x, .30, 8.6 + 1.0 * abs(sin(2 * i)))
        sosok(m, T, "dwarf", o, .02 * (4 - i), napas(_ubah("tegak", kiri=(-.55, .95, .1), kanan=(.55, .95, .1)), .5 * T, .4, i), 1.9, 0, 0, 0, dict(senyum=1.0, marah=0, mata=1.15, buka=0, tunduk=-.04))
        for d in (-1, 1):
            k = o + 1.9 * V(.155 * d * 1.22, 2.78, .62)
            m.ball(k, .02 + .13 * ease(117.0, 117.7, T), PIJAR, 3, n=9, m=7)


@di_efek
def e_gunung7_(T, eye):
    k = .9 + .1 * sin(2.2 * T)
    return X.suar_diam(GG + V(0, 15, 4), 30, X.EMAS_, .13 * k)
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


def kaki_(r, dasar=HX):
    return lambda T: dasar + r.letak(T)[:3]



def _ikut(f, *k):
    """Kamera yang ikut sesuatu yang berjalan: f(T) = titik acuannya."""
    return [(t, tuple(f(t) + V(*e)), tuple(f(t) + V(*q)), fv, b) for t, e, q, fv, b in di(V(0, 0, 0), *k)]


def _kejar_panah(t0, t1, jauh=.30, naik=1.0):
    """Kamera terbang tepat di belakang anak panah."""
    k = []
    for t in np.arange(t0, t1 + .09, .10):
        a, b, D = jejak_panah(t - jauh), lerp(jejak_panah(t + .07), LUBANG, .20 * ease(84.6, 85.1, t)), jejak_panah(t + .12) - jejak_panah(t - .12)
        x = unit(np.cross(unit(D), up))
        e = jejak_panah(t + .25) - jejak_panah(t - .05)
        blk = float(np.cross(unit(D), unit(e))[1]) if np.linalg.norm(e) > .1 else 0
        k.append((float(t), tuple(a + V(0, naik, 0) + .15 * x), tuple(b), 64, float(np.clip(-26 * blk, -9, 9))))
    return k


SHOTS = (
    bidik("besar7_", di(HX, (0, (-.9, 1.4, 8.2), (0, 4.0, -6), 58, -4), (1.6, (-.6, 1.6, 8.2), (0, 4.6, -6), 60, -1), (3.0, (1.6, 1.6, 9.8), (0, 5.2, -6), 62, 2), (4.2, (1.0, 1.5, 8.6), (0, 6.2, -6), 60, 1), (5.98, (-.8, 1.6, 5.8), (0, 8.2, -6), 58, -3)), "bakar7", tuple(O1), 30, .04),
    bidik("ribuan7_", di(LH, (5.95, (-17.5, 1.7, 9.5), (-31, 8.5, -6), 58, 3), (7.6, (-17.0, 6.0, 5.5), (-32, 13.0, -9), 60, 1), (9.0, (-14.5, 13.0, 3.0), (-28, 16.5, -18), 60, -1), (10.3, (-9.0, 19.0, 3.0), (-15, 19.5, -30), 60, -3)), "damai", tuple(LH + V(-20, 0, 0)), 40, .04),
    bidik("malam7_", di(HE, (10.25, (-40, 14, -22), (-46, -8, -130), 60, 4), (11.6, (-26, 13, -26), (-26, -9, -135), 60, 1), (12.85, (-10, 11, -32), (-6, -11, -135), 60, -2)), "udara7", tuple(HE + V(0, -20, -110)), 70, .02),
    bidik("orc7_", di(HX, (12.8, (2.6, 1.5, 6.5), (-.6, 2.4, -14), 58, 4), (14.0, (1.0, 1.3, 8.6), (-.2, 2.2, -12), 60, 0), (15.2, (-1.2, 1.4, 11.6), (0, 2.0, -10), 60, -3)), "bakar7", tuple(HX + V(0, 0, -8)), 28, .05),
    bidik("lari7_", _ikut(lambda t: HX + V(0, 0, _lari7(t)), (15.15, (-3.6, 1.7, -4.4), (-2.6, 2.4, 0), 50, 4), (15.85, (-1.6, 1.7, -4.6), (-1.2, 2.3, .4), 52, 2), (16.3, (.4, 1.6, -4.6), (.2, 2.3, .8), 52, 0), (16.95, (3.4, 1.6, -5.0), (2.3, 2.2, .3), 54, -2), (17.6, (7.4, 2.4, .6), (.6, 2.0, .4), 60, -2), (18.4, (4.4, 3.6, 9.4), (0, 1.7, -5), 60, 2)), "bakar7_", tuple(HX), 34, .04, ((17.0, 18.3),)),
    bidik("bentur7_", busur((18.35, HX, -8, 14.0, 4.0, HX + V(0, 1.8, -1), 60, 3), (18.95, HX, 2, 12.4, 2.6, HX + V(0, 2.3, -1.6), 62, 1), (19.9, HX + V(0, 0, -.6), 16, 11.6, 2.6, HX + V(0, 2.4, -2.2), 62, -1), (20.6, HX + V(0, 0, -4), 8, 12.6, 5.0, HX + V(0, 1.8, -6.4), 60, -2), (21.05, HX + V(0, 0, -6), -4, 14.0, 6.2, HX + V(0, 1.6, -8), 60, -2)), "bakar7", tuple(HX + V(0, 0, -3)), 28, .03, (), ((18.9, 19.9),)),
    bidik("tarik7_", di(RT7, (21.0, (6.6, 1.3, 3.2), (0, 2.6, 0), 56, 4), (22.0, (7.2, 1.4, 1.2), (0, 3.5, 0), 60, 1), (23.2, (8.0, 1.6, -1.6), (0, 4.0, 0), 62, -1), (24.15, (6.4, 1.8, -2.6), (0, 2.9, 0), 58, -3)), "bakar7k", tuple(RT7), 26, .05),
    bidik("dinding7_", di(HX, (24.1, (-3.6, 1.5, 9.8), (0, 3.0, 13.0), 62, -3), (24.95, (-3.6, 1.7, 10.0), (0, 2.3, 11.0), 60, -1), (25.5, (-4.8, 3.6, 13.6), (0, 2.0, 9.6), 58, 1), (26.2, (-3.2, 5.2, 19.6), (0, 1.8, 8.4), 60, 2), (26.85, (-1.4, 5.0, 22.4), (0, 1.8, 6.6), 60, 3)), "bakar7", tuple(HX + V(0, 0, 11)), 28, .04, ((25.0, 26.3),)),
    bidik("gerbang7_", di(GB, (26.8, (1.6, 1.7, -7.6), (0, 2.5, -2.6), 48, 3), (28.0, (3.6, 2.0, -6.0), (0, 2.5, -2.7), 52, 1), (29.2, (3.6, 2.8, -.3), (.2, 2.2, -3.6), 58, -1), (30.2, (2.2, 4.4, 3.6), (.1, 2.0, -6), 58, -2), (31.65, (.6, 6.4, 8.0), (0, 1.6, -15), 60, -3)), "bakar7", tuple(GB + V(0, 0, -5)), 30, .05),
    bidik("sapu7_", di(GB, (31.6, (1.8, 2.2, 1.0), (-.2, 3.4, -8), 62, 4), (32.5, (2.6, 1.9, .5), (-.4, 3.2, -7.4), 64, 2), (33.6, (4.2, 2.6, -1.0), (-1.0, 3.2, -8.4), 64, -1), (34.8, (1.4, 7.4, 1.8), (0, 1.6, -14), 62, -3)), "bakar7", tuple(GB + V(0, 0, -7)), 34, .03, (), ((32.6, 33.6),)),
    bidik("langkah7_", di(HX, (34.75, (.9, 1.3, 21.4), (-.2, 4.8, 4), 60, 3), (36.0, (.6, 1.2, 21.0), (-.2, 5.8, 4), 62, 1), (36.95, (.2, 1.3, 20.8), (-.1, 5.4, 6), 62, -1), (38.2, (-.5, 1.5, 20.6), (-.4, 7.0, 6), 62, -3)), "bakar7", tuple(HX + V(0, 0, 12)), 28, .05),
    bidik("tumbuh7_", busur((38.1, OW7, -28, 19.0, 3.0, OW7 + V(-.4, 6.0, 1.5), 60, -4), (38.8, OW7, -18, 16.0, 4.8, OW7 + V(-.6, 6.4, 2), 60, -2), (39.9, OW7, 2, 19.5, 2.6, OW7 + V(0, 7.6, 1), 60, 0), (41.1, OW7, 26, 17.6, 5.4, OW7 + V(.4, 7.8, 2), 60, 2), (42.3, OW7, 12, 22.5, 2.4, OW7 + V(0, 8.8, 0), 62, 1), (43.2, OW7, -10, 22.0, 4.2, OW7 + V(0, 7.4, 2), 62, -1), (44.0, OW7, -20, 21.5, 5.4, OW7 + V(0, 5.4, 4), 62, -2), (45.0, OW7, -30, 23.0, 7.0, OW7 + V(0, 4.6, 5), 62, -3)), "bakar7", tuple(OW7 + V(0, 0, 4)), 32, .03, (), ((38.75, 39.45), (41.1, 41.65), (43.9, 44.5))),
    bidik("benci7_", di(HX, (44.95, (-5.4, 1.8, 16.0), (-3.2, 2.5, 22.2), 52, 3), (45.9, (-1.0, 1.9, 15.4), (.4, 2.5, 22.4), 54, 1), (46.6, (8.8, 2.2, 18.6), (1.0, 4.5, 18), 60, 0), (47.3, (9.0, 2.0, 27.4), (.4, 8.6, 10), 62, -1), (48.35, (6.0, 1.8, 31.0), (-.2, 11.4, 6), 62, -3)), "bakar7", tuple(HX + V(0, 0, 18)), 30, .05, ((46.0, 47.2),)),
    bidik("tawa7_", di(OW7, (48.3, (3.6, 10.5, 20.0), (0, 17.0, 1), 50, -3), (50.2, (1.6, 11.5, 17.6), (0, 18.2, 1), 48, -1), (51.05, (.4, 10.0, 19.0), (0, 18.0, 1), 52, 0), (51.6, (-3.2, 4.2, 28.0), (0, 11.5, 2), 62, 2), (52.95, (-4.4, 3.2, 31.0), (0, 10.0, 4), 62, 3)), "bakar7", tuple(OW7 + V(0, 0, 6)), 38, .04, ((51.1, 51.7),)),
    bidik("naik7_", di(HX, (52.95, (10.5, 4.0, 17.0), (1, 19, 40), 60, 4), (54.4, (11.0, 15.0, 20.5), (0, 25, 38), 60, 1), (55.7, (6.2, 25.4, 27.6), (0, 26.0, 35.6), 54, -1), (56.8, (2.0, 26.2, 30.2), (0, 26.1, 35.2), 44, -1), (58.05, (.9, 26.2, 31.0), (0, 26.1, 35.2), 42, 0)), "bakar7_", tuple(AN), 24, .06),
    bidik("gemetar7_", di(AN, (58.0, (2.6, 3.4, 5.4), (.2, 1.0, -8), 58, 3), (59.55, (1.8, 3.9, 4.2), (0, -1.0, -14), 60, -1)), "bakar7", tuple(AN), 20, .05),
    bidik("tangan7_", di(AN, (59.5, (-1.9, 1.8, -5.3), (-.05, 1.85, -1.9), 40, 3), (60.9, (-1.1, 1.9, -5.1), (0, 1.95, -1.9), 38, 0)), "bakar7_", tuple(AN), 12, .10),
    bidik("mendarat7_", di(AN, (60.85, (-1.0, 2.4, -7.4), (.8, 2.4, -1.6), 50, 3), (62.4, (.3, 2.2, -7.0), (.9, 2.0, -1.6), 45, 0), (65.7, (1.2, 2.1, -6.6), (.85, 1.95, -1.6), 41, -2)), "bakar7_", tuple(AN), 14, .09),
    bidik("pejam7_", di(AN, (65.65, (-1.5, 2.0, -5.6), (.05, 1.95, -1.5), 38, 2), (68.4, (-.5, 2.0, -5.2), (0, 1.95, -1.5), 38, 0), (71.15, (.7, 2.05, -5.0), (0, 1.95, -1.5), 40, -2)), "bakar7_", tuple(AN), 12, .10),
    bidik("apies7_", di(AN, (71.1, (-3.6, 3.3, -8.4), (-.2, 2.2, -2.8), 46, 3), (72.8, (-2.8, 3.2, -8.8), (0, 2.2, -2.8), 43, 0), (74.8, (-1.9, 3.0, -8.6), (.05, 2.2, -2.8), 41, -2)), "bakar7_", tuple(AN), 14, .08),
    bidik("hening7_", di(AN, (74.75, (1.5, 3.3, 3.2), (-.3, 1.4, -9), 54, 3), (76.2, (1.4, 5.8, 3.9), (-.1, -1.2, -14), 58, 0), (77.7, (1.0, 8.8, 4.0), (0, -3.6, -18), 60, -2)), "bakar7", tuple(AN), 20, .04),
    bidik("lepas7_", di(AN, (77.6, (-5.2, 2.6, -5.0), (0, 2.2, -2.4), 40, -2), (78.4, (-4.8, 2.5, -5.4), (-.1, 2.1, -2.8), 42, 0), (79.3, (-4.5, 3.0, -4.6), (0, 2.0, -4.2), 48, 2), (79.65, (-2.2, 4.9, -2.2), (0, 1.0, -9), 56, 2), (80.0, (-.4, 4.6, 1.8), (0, .4, -13), 60, 1)), "bakar7_", tuple(AN), 14, .07, (), ((78.3, 79.3),)),
    bidik("terbang7_", _kejar_panah(79.95, 84.85), "bakar7", tuple(HX), 40, .02, ((80.0, 84.8),)),
    bidik("tembus7_", di(OW7, (84.8, (19.5, 12.0, 27.0), (1, 13.5, 9), 62, 4), (86.0, (21.0, 13.0, 19.0), (0, 14.2, 3), 58, 1), (87.2, (18.5, 14.0, 17.0), (0, 14.8, 2), 54, -1), (88.85, (9.5, 13.0, 19.5), (0, 16.4, 1), 52, -3)), "bakar7", tuple(OW7), 36, .04, (), ((85.8, 87.3),)),
    bidik("kecil7_", di(OW7, (88.8, (5.0, 3.0, 19.0), (0, 11.5, 0), 62, -3), (89.6, (4.0, 3.4, 14.0), (0, 7.0, 0), 58, -1), (90.4, (2.6, 4.6, 9.0), (0, 2.6, 0), 52, 1), (91.95, (1.0, 5.8, 6.6), (0, 1.2, 0), 46, 3)), "bakar7", tuple(OW7), 30, .05),
    bidik("jerit7_", di(OW7, (91.9, (.9, 1.6, 4.9), (0, 2.1, 0), 46, 3), (92.6, (1.8, 1.7, 6.4), (0, 2.6, -1.5), 52, 1), (93.6, (3.0, 1.8, 7.0), (0, 2.8, -3), 56, -1), (94.6, (2.2, 2.4, 7.4), (0, 2.8, -4.5), 56, 0), (95.6, (.6, 4.4, 11.0), (0, 1.6, -5), 60, 2), (96.6, (-.8, 6.8, 14.0), (0, 1.0, -5), 62, 3)), "bakar7", tuple(OW7), 26, .05),
    bidik("luka7_", di(HX, (96.55, (3.2, 2.3, 13.6), (-3.6, 2.0, 8.4), 52, 3), (98.3, (4.6, 2.1, 14.4), (-.7, 1.8, 11.2), 50, 1), (99.8, (5.4, 1.8, 13.2), (.45, 1.5, 13.6), 50, 0), (102.35, (4.6, 1.7, 12.6), (.5, 1.45, 13.7), 47, -2)), "malam7", tuple(HX + V(0, 0, 13)), 18, .07),
    bidik("ratu7_", di(HX, (102.3, (-1.1, 2.0, 11.0), (0, 2.9, 3.4), 46, 3), (103.9, (-.3, 2.2, 10.2), (0, 2.9, 3.4), 46, 0), (105.3, (.6, 3.2, 11.6), (0, 2.5, 2.0), 52, -1), (106.4, (1.0, 5.8, 13.4), (0, 1.7, -2.0), 58, -2), (107.5, (1.0, 7.0, 14.6), (0, 1.2, -4.0), 60, -3)), "malam7", tuple(HX + V(0, 0, 3)), 26, .05),
    bidik("busur7_", di(HX, (107.45, (2.4, 1.3, 12.6), (.1, 1.4, 8.2), 50, 3), (108.4, (1.5, 1.8, 12.8), (.1, 1.9, 8.0), 48, 1), (110.3, (.2, 2.1, 12.4), (.2, 2.3, 7.8), 44, -2)), "malam7", tuple(HX + V(0, 0, 7)), 14, .09),
    bidik("nib7_", di(HX, (110.25, (1.6, 1.2, 12.9), (.1, 1.5, 9.0), 50, 3), (112.0, (.8, 1.3, 12.6), (.05, 1.6, 9.0), 48, 0), (113.9, (-.2, 1.3, 12.0), (.05, 1.6, 9.0), 46, -2)), "malam7", tuple(HX + V(0, 0, 8)), 14, .09),
    bidik("gunung7_", di(GN, (113.85, (1.3, 2.0, 9.6), (-.3, 4.5, -12), 52, 3), (115.2, (1.0, 3.2, 9.0), (0, 14.0, -60), 54, 1), (116.6, (.6, 9.0, -34), (0, 16.0, -140), 56, 0), (118.0, (0, 7.5, -82), (0, 15.0, -150), 58, -1), (119.8, (0, 5.0, -107), (0, 14.5, -152), 60, -2)), "gunung7", tuple(GN + V(0, 0, 0)), 40, .03, ((115.4, 118.2),)),
)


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
    (0.5, "thump"), (0.86, "thump"), (1.22, "thump"), (3.24, "pass"), (3.42, "thump"), (6.3, "chime"), (9.2, "chime"), (15.3, "step"),
    (15.55, "step"), (15.8, "step"), (16.05, "step"), (16.3, "step"), (16.55, "step"), (16.8, "chime"), (16.8, "step"), (17.05, "step"),
    (17.3, "step"), (17.55, "step"), (17.8, "step"), (18.05, "step"), (18.99, "crack"), (18.99, "thump"), (20.32, "pass"), (20.34, "thump"),
    (20.57, "thump"), (20.9, "pass"), (20.95, "thump"), (21.1, "thump"), (23.72, "thump"), (24.45, "pass"), (24.98, "thump"), (29.45, "pass"),
    (29.9, "pass"), (31.78, "pass"), (32.6, "crack"), (32.6, "thump"), (34.0, "chime"), (37.32, "thump"), (38.46, "pass"), (38.76, "thump"),
    (40.82, "pass"), (41.12, "thump"), (42.97, "pass"), (43.12, "thump"), (43.92, "crack"), (43.92, "thump"), (46.62, "pass"), (47.25, "thump"),
    (47.45, "thump"), (47.62, "thump"), (51.42, "crack"), (51.42, "thump"), (61.09, "pass"), (61.34, "thump"), (70.15, "chime"), (72.1, "chime"),
    (73.75, "chime"), (78.6, "pass"), (79.1, "chime"), (80.35, "pass"), (80.6, "chime"), (81.75, "pass"), (82.0, "chime"), (83.1, "pass"),
    (83.9, "chime"), (87.05, "chime"), (87.23, "chime"), (87.45, "chime"), (94.98, "thump"), (95.5, "step"), (95.67, "step"), (95.84, "step"),
    (96.01, "step"), (96.18, "step"), (97.0, "step"), (97.55, "step"), (98.1, "step"), (98.65, "step"), (101.45, "chime"), (108.16, "thump"),
    (110.5, "step"), (116.95, "chime"), (118.3, "chime"),
]


scene = Scene(length=119.8, fps=30, music=0.0, audio_start=0, shots=SHOTS, world=dunia, animate=animate, cast=tuple(K_.SPEC[k] for k in ("ren", "kaito", "guru", "lin")), shader=(Path(__file__).resolve().parent / "salju.glsl").read_text(encoding="utf-8"), cues=CUES)
