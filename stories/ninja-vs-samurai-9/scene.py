"""The Last War Between Ninja and Samurai (Part 9): di atas awan, para Valkyrie yang tidak pernah meminta tolong melawan Pride. Cerita fiksi, serius.
Tempat: arena langit AR (0,0,0), jatuh bebas JT, singgasana Pride TK, sungai suku binatang SG."""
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


# ############################################################ Part 9: dunia di atas awan
from langit import *  # noqa: E402,F403
from langit import _bulu  # noqa: E402

SUNS.update(siang9=((0.42, 0.58, 0.70), 0.32, 0.0), siang9_=((-0.42, 0.58, -0.70), 0.32, 0.0), gelap9=((0.40, 0.52, 0.75), 0.12, 0.95), gelap9_=((-0.40, 0.52, -0.75), 0.12, 0.95), singgah9=((-0.45, 0.45, 0.77), 0.30, 0.90), malam9=((-0.40, 0.50, 0.77), 0.10, 0.95), terang9=((0.42, 0.58, 0.70), 0.34, 0.0))
SB, TL, PL = V(0, 46, 330), V(150, 20, 150), V(-150, -4, 170)                    # pertempuran pembuka, pulau sesudah perang, pulau gerhana
S_S = 1.10


def dunia(m):
    bidang(m, V(0, Y_AWAN, 0), 1250, AWAN9, 1, 91)
    arena(m)
    awan_diam(m, AR, 26, 34, 120, (-25, -15), (7, 14), 4)
    pulau_batu(m, TL, 9.5, 14, 31, True)
    tiang_langit(m, TL + V(-5.6, .7, -4.4), 6.5, .9)
    tiang_langit(m, TL + V(4.9, .5, -5.4), 3.4, .9, 1)
    awan_diam(m, TL, 14, 24, 80, (-26, -14), (6, 12), 9)
    pulau_batu(m, PL, 8.0, 12, 33, False)
    awan_diam(m, PL, 14, 22, 80, (-22, -12), (6, 12), 11)
    awan_diam(m, SB - V(0, 50, 0), 18, 20, 120, (2, 18), (7, 15), 13)
    singgasana(m)
    sungai9(m)


AWAN9 = 245


def singgasana(m):
    """Batu hitam melayang tempat Pride memandang ke bawah."""
    pulau_batu(m, TK, 9.0, 14, 41, False)
    putar(m, TK, [.1, 8.2, 8.4, 7.9, .1], [-.5, -.5, .1, .34, .34], CAT, ARANG, garis=.07, n=37)
    for i in range(3):
        kotak(m, TK + V(0, .50 + .30 * i, -1.0 - .75 * i), (6.0 - .9 * i, .34, 4.4 - .9 * i), CAT, BESI if i % 2 else ARANG, garis=.05)
    o = TK + V(0, 1.27, -3.0)
    kotak(m, o + V(0, .45, 0), (1.9, .9, 1.5), CAT, KERTAS, garis=.05)
    kotak(m, o + V(0, 2.4, -.72), (1.9, 3.2, .34), CAT, KERTAS, garis=.05)
    for d in (-1, 1):
        kotak(m, o + V(.92 * d, 1.15, .05), (.30, .28, 1.5), CAT, EMAS, garis=.035)
        for i in range(7):
            a = .30 + .20 * i
            tanduk(m, o + V(.75 * d, 3.2 - .22 * i, -.72), unit(V(d * sin(a), cos(a), 0)), V(0, .1, 0), 2.6 - .20 * i, .16, EMAS, 6, 7, .035)
    bola(m, o + V(0, 4.25, -.62), V(.34, .44, .14), PIJAR, garis=.03, v=3, n=15, b=10)


def sungai9(m):
    """Tepi sungai di tanah suku binatang, malam."""
    bidang(m, SG, 150, 248, 0, 61)
    x = np.linspace(-70, 70, 41)
    q = np.array([[SG + V(a, .10, z + 1.2 * sin(.12 * a)) for a in x] for z in (-7.0, -2.0)])
    if np.cross(q[1, 0] - q[0, 0], q[0, 1] - q[0, 0])[1] < 0:
        q = q[:, ::-1]
    m.add(q, SUNGAI_, 0, np.broadcast_to(up, q.shape), q)
    r = np.random.default_rng(7).random((4, 40))
    for j in range(40):
        a, z = -60 + 120 * r[0, j], (2.0 + 0 * j) if False else (-10 - 34 * r[1, j])
        maple(m, SG + V(a, 0, z), 7 + 6 * r[2, j], j, (TIRUS, PLUM, NAVY, SAGE))
    for j in range(26):
        a = -26 + 52 * r[3, j]
        z = -7.6 if j % 2 else -1.4
        bola(m, SG + V(a, .1, z + 1.2 * sin(.12 * a)), V(.5 + .7 * r[1, j], .4, .5 + .4 * r[2, j]), CAT, rot(j), .04, ABU, 9, 6)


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


def bidik_bilah(w, o, yaw, ag, gl, s, sasar, k):
    """Arahkan senjata sikap w ke satu titik di dunia, sebanyak k."""
    if k <= 0:
        return w
    w = w.copy()
    Q = rot(yaw) @ roll(gl) @ tilt(ag)
    g = np.asarray(o, float) + s * (Q @ (w[15:18] - V(0, 1.35, 0)) + V(0, 1.35, 0))
    w[18:21] = unit(lerp(w[18:21], Q.T @ unit(np.asarray(sasar, float) - g), k))
    return w


def sigrid(m, T, p, yaw, v, angguk=0.0, guling=0.0, senjata=1.0, r=None, rig=None, s=S_S):
    rr = dict(marah=.5, mata=1.0, senyum=-.15)
    rr.update(r or {})
    if rig is not None:
        rr["_rig"] = rig
    return sosok(m, T, "sigrid", p, yaw, v, s, angguk, guling, senjata, rr)


# ---- pembuka: Sigrid memimpin serbuan melawan naga
TBN9 = 1.62
LAMBAT.update(serbu9_=((0, 1), (1.50, 1), (1.58, .22), (2.20, .22), (2.30, 1), (3.4, 1)))
_mu = np.random.default_rng(3).random((6, 30))


def _naga9(T):
    t = max(0.0, T - TBN9)
    o = SB + V(6.0 - .9 * ease(0, 1.4, T), .9 + .35 * sin(1.6 * T), .4)
    o = o + V(2.2 * t, 1.0 * t - 7.0 * t * t, 1.0 * t)
    return o, rot(-1.75 + .8 * t) @ roll(-1.9 * t) @ tilt(.10 + .5 * t)


def serbu9_(m, T):
    """Para Valkyrie tidak pernah kalah."""
    k = max(0, 1 - 6 * abs(T - TBN9))
    langit9(m, T, SB + V(2, 3, 5), .05 + .10 * k)
    o, Q = _naga9(T)
    naga_liar(m, T, o, Q, 1.45, (MERAH_BARA, KREM), kepak=.25 + .75 * sin(6.0 * T), buka=.9 if T < TBN9 + .3 else .5, leher=.3)
    u = PchipInterpolator([-.5, 0, 1.0, TBN9, 2.4, 3.4], [-3.2, -1.6, 2.0, 5.2, 8.6, 13.5])(T)
    yaw = .62 + .10 * ease(TBN9, 2.6, T)
    p = SB + V(-1.5 + .58 * u, .2 + .45 * sin(1.1 * T + .2) + .6 * ease(.8, 1.6, T), -4.2 + .81 * u)
    ag, gl = -.20 + .16 * ease(1.0, 1.7, T), .10 - .35 * ease(1.2, 1.8, T)
    P, R = kudasayap(m, T, p, yaw, ag, gl, 1.35, .15, .6, KERTAS)
    v = kunci_pose((0, TUNGGANG), (.9, TUNGGANG), (TBN9 - .22, TUNGGANG0), (TBN9 + .04, TUNGGANG2), (2.5, TUNGGANG2), (3.2, TUNGGANG))(T)
    q = dudukkan(P, yaw, ag, gl, S_S)
    a = sigrid(m, T, q, yaw, v, ag, gl, 1.0, dict(buka=.75 * (1 - ease(2.2, 2.6, T)), sayap=.0, cahaya=1.0, angin=(-1.6, .3, -.3), perisai=1.0))
    t = T - TBN9
    if -.10 < t < .55:                                                         # busur cahaya pedangnya
        w = ease(-.10, .05, t)
        x = np.linspace(0, w, 17)
        c = SB + V(2.6, 3.0, 1.6)
        g = np.array([c + 2.9 * V(-cos(-.5 + 3.0 * b), 1.0 * sin(-.4 + 3.1 * b), .25 * sin(3 * b)) for b in x])
        if w > .1:
            sabetan(m, g, np.tile(unit(V(.3, 1, .2)), (17, 1)), .05 + .9 * ease(.12, .50, t), 7)
    n = 30                                                                     # pasukannya di belakang
    x = np.stack((-34 + 58 * _mu[0] + 6.0 * T * (.7 + .5 * _mu[3]), -5 + 15 * _mu[1] + .6 * np.sin(2 * T + 7 * _mu[2]), -9 - 34 * _mu[2]), 1)
    pasukan(m, SB + x, pi / 2 - .2, .75, T, "serbu", 5)
    for i, (x0, y0, z0, f) in enumerate(((-6.6, 1.8, -6.0, .4), (3.4, 3.6, -9.0, .7))):
        p2 = SB + V(x0 + .45 * (u + 1.6), y0 + .3 * sin(2 * T + i), z0 + .62 * (u + 1.6))
        P2, _ = kudasayap(m, T, p2, yaw, ag * .6, 0, 1.25, f, .3, (UBAN, KREM)[i])
        sosok(m, T, "valkyrie", dudukkan(P2, yaw, ag * .6, 0, 1.08), yaw, TUNGGANG, 1.08, ag * .6, 0, 1.0, dict(sayap=0, rupa=i, buka=.6, marah=.7, angin=(-1.2, .2, 0), perisai=0))
    for i in range(3):                                                         # naga lain di kejauhan
        naga_liar(m, T + 2 * i, SB + V(24 - 20 * i, 9 + 4 * i, -44 - 9 * i), rot(-1.0 + .9 * i) @ tilt(-.2), 2.0, (PLUM, KREM), kepak=.2 + .7 * sin(4.5 * T + 2 * i), buka=.7)


@di_efek
def e_serbu9_(T, eye):
    c = SB + V(3.4, 2.7, 1.4)
    return X.pukulan(c, T - TBN9, 2.8, X.EMAS_, None, 90, benih=2, kilat=.30, laju=1.6) + X.cincin_suar(c, T - TBN9 - .02, 4.6, X.EMAS_, .7, .05) + X.garis_laju(SB + V(-7, 1, -9), SB + V(1, 2.5, 1), T - .75, X.EMAS_, 2.2, 26, .8)


# ---- ia menolak tangan saudarinya
TLK9 = 4.42


def tolak9_(m, T):
    """Dan mereka tidak pernah, sekali pun, meminta tolong."""
    langit9(m, T, TL + V(0, 3, 4), .03)
    q = np.random.default_rng(2).random((4, 9))                                 # musuh yang sudah kalah
    for i, (x, z, y) in enumerate(((-3.6, -2.6, .6), (3.4, -3.4, 2.4), (-1.2, -4.6, 1.2))):
        pasang_rebah(m, "harpy", TL + V(x, .80, z), y, i)
    a = ease(5.05, 5.95, T)                                                    # ia bangkit sendiri
    v0, v1 = SIKAP["lutut"].copy(), SIKAP["tegak"].copy()
    v0[12:15] = V(-.42, 1.05, .60)
    v0[15:18], v0[18:21] = V(.50, 1.05, .52), unit(V(.10, -1, .10))
    v1[15:18], v1[18:21] = V(.62, 1.12, .30), unit(V(.25, -.95, .25))
    t = denyut(TLK9 - .22, TLK9 + 1.15, T)
    v = napas(lerp(v0, v1, a), 1.5 * T, 1.0)
    v = lerp(v, tangan_ke(v.copy(), TL + V(-.55, .86, .4), .55, 1.1, TL + V(.62, 2.2, 1.0), False), min(1, 1.5 * t))
    sosok(m, T, "valkyrie", TL + V(-.55, .86, .4), .55, v, 1.1, 0, 0, 1.0, dict(rupa=0, sayap=.75, kepak=-.55 + .3 * a, perisai=0, helm=0, marah=.35 + .4 * a, sedih=.35 * (1 - a), mata=.95, senyum=-.35, tunduk=.25 * (1 - a) * (1 - t), toleh=.35 * t, lirik=(.6 * t, 0), angin=(-.4, 0, .1)))
    g = kw(T, (2.7, 0), (3.6, 1), (TLK9 - .02, 1), (TLK9 + .30, .15), (6.4, .10))
    w = napas(SIKAP["tegak"], T, .8, 3)
    o = TL + V(1.75, .82, .9)
    w = lerp(w, tangan_ke(w.copy(), o, -1.95, 1.08, TL + V(.55, 1.98, .85), True), g)
    w[18:21] = (0, -1, .1)
    sosok(m, T, "valkyrie", o, -1.95, w, 1.08, 0, 0, 0, dict(rupa=2, sayap=.9, kepak=.1 + .08 * sin(2 * T), marah=.1, sedih=.35, mata=1.1, senyum=.15 - .4 * ease(TLK9, TLK9 + .4, T), tunduk=.12, perisai=0, angin=(-.4, 0, .1)))
    bulu_jatuh(m, T, TL + V(0, .6, 1), 5, 16, 6, .10, 5)
    r = np.random.default_rng(6).random((3, 14))
    pasukan(m, TL + np.stack((-30 + 60 * r[0] + 2 * T, 8 + 14 * r[1], -26 - 26 * r[2]), 1), 1.2, .25, T, "terbang", 8)


def pasang_rebah(m, jenis, p, yaw, i=0, s=None):
    """Satu makhluk yang sudah kalah, terlentang."""
    taruh_R(m, _cetak_g(jenis, "sorak", 3 + i, i % 3, False), np.atleast_2d(p - .98 * (s or BESAR[jenis]) * up), np.array([rot(yaw) @ tilt(-pi / 2)]), np.array([s or BESAR[jenis]]))


# ---- begitulah cara Pride akan membunuh mereka
LPB9 = 8.42


def bulu_satu(m, p, e, L=1.0, N=None):
    """Bulu putih berujung darah."""
    e = unit(e)
    _bulu(m, p, e, L, .15 * L, KERTAS, .016)
    m.rod(p - .16 * L * e, p + .82 * L * e, .018 * L, CAT, KREM, 6)
    putar(m, p + .60 * L * e, [.112 * L, .095 * L, .055 * L, .004], [0, .12 * L, .28 * L, .415 * L], CAT, MERAH, _arah_(e), .60, 0, 9)


def singgasana9_(m, T):
    """Begitulah Pride berencana membunuh mereka."""
    langit9(m, T, TK + V(1.5, 4.0, 3), .10, .93)
    o = TK + V(0, 1.27, -2.75)
    v = SIKAP["tegak"].copy()
    v[0:6] = (0, .98, -.05, -.04, .05, .10)
    v[6:9], v[9:12] = V(-.26, 0, .72), V(.26, 0, .82)
    v[12:15] = V(-.66, 1.18, .55)
    lp = ease(LPB9 - .10, LPB9 + .10, T)
    v[15:18] = lerp(V(.40, 1.98 + .03 * sin(1.7 * T), .92), V(.62, 1.80, 1.02), lp)
    v = napas(v, T, .35)
    r = dict(mata=.60, senyum=.22 + .35 * ease(7.0, 7.7, T), marah=.65, tunduk=.10 + .10 * ease(8.4, 8.9, T), toleh=.16 - .10 * ease(7.0, 8.0, T), lirik=(.45 * (1 - lp), -.2 - .4 * lp))
    _, a, _ = sosok(m, T, "dosa0", o, 0.10, v, TINGGI[0], 0, 0, 0, r)
    t = max(0.0, T - LPB9)
    w = 2.0 * T if t == 0 else 2.0 * LPB9 + 2.6 * t
    e = V(.42 * sin(w), 1, .35 * cos(w))
    p = a + V(0, .05, .10)
    if t > 0:
        p = p + V(.35 * sin(3 * t), -1.35 * t - .3 * t * t, .5 * t)
        e = lerp(e, V(cos(2.6 * t), .35, sin(2.6 * t)), min(1, 2 * t))
    bulu_satu(m, p, e, .72)
    bara_api(m, T, TK + V(0, 1, 0), 9, 40, 8, .12, 4, 3, .04)
    awan_gelap(m, T, TK, 14)


def awan_gelap(m, T, c, n=12, r0=26, r1=70, y=-16):
    q = np.random.default_rng(17).random((4, n))
    for j in range(n):
        a = 2 * pi * (j + q[0, j]) / n + .02 * T
        p = c + V(lerp(r0, r1, q[1, j]) * sin(a), y + 8 * q[2, j], lerp(r0, r1, q[1, j]) * cos(a))
        if np.linalg.norm(p - m.eye) > 16:
            gumpalan(m, p, 5 + 6 * q[3, j], j)


# ---- bulu itu menuntun mereka ke atas awan
ENAM_ = ("ren", "kaito", "lin", "sorrel", "bruna", "nib")
TG9 = AR + V(0, 0, 23.4)


def _anak(z):
    """Tinggi anak tangga cahaya di jarak z dari tepi arena."""
    return -.62 * (np.floor(z / 1.35) + 1) if z > 0 else 0.0


def tangga_awan(m, T, n=30, dari=0):
    for i in range(dari, n):
        z = 1.35 * i
        c = TG9 + V(.25 * sin(1.3 * i), _anak(z + .01) - .16 + .04 * sin(1.7 * T + i), z + .67)
        if np.linalg.norm(c - m.eye) > 2.2:
            kotak(m, c, (4.6, .30, 1.22), CAT, KERTAS if i % 2 else KREM, rot(.04 * sin(2.1 * i)), .035)
            for d in (-1, 1):
                kotak(m, c + V(2.2 * d, .16, 0), (.24, .10, 1.24), CAT, EMAS, eye3, .015)


def _enam_naik(m, T, z0, laju=1.55, r=None):
    L = ((-.75, 0.0), (.85, 1.1), (-.95, 2.7), (.95, 3.8), (-.80, 5.4), (.65, 6.4))
    for i, (n, (x, dz)) in enumerate(zip(ENAM_, L)):
        z = z0 + dz - laju * T
        y = float(np.mean([_anak(z + e) for e in np.linspace(-.65, .65, 9)])) if z > -.5 else 0.0
        o = TG9 + V(x, y, z)
        orang(m, T, n, o, pi, "Walk_Loop", 1.25 * T + .31 * i, dict(marah=.25, mata=1.05, tunduk=-.18, punggung=1) | ((r or {})), {"lin": 1.0, "bruna": 0}.get(n), None, {"lin": _tegak_lin, "ren": _pedang_turun, "kaito": _pedang_turun}.get(n), sela=1.6)


def naik9_(m, T):
    """Bulu berdarah itu menuntun Ren ke atas awan."""
    langit9(m, T, TG9 + V(0, -4, 12), .03)
    t = T - 9.4
    tangga_awan(m, T)
    _enam_naik(m, t, 17.6)
    z = 15.6 - 1.55 * t - .9 * t
    p = TG9 + V(-.35 + .8 * sin(1.7 * T), _anak(max(z, .1)) + 3.0 + .25 * sin(2.6 * T), z)
    bulu_satu(m, p, V(.8 * sin(1.9 * T), .5, .8 * cos(1.9 * T)), .85)
    r = np.random.default_rng(16).random((3, 16))
    a = 2 * pi * r[0] + .22 * T
    pasukan(m, AR + np.stack((26 * np.sin(a) * (.8 + .5 * r[1]), 9 + 12 * r[2], -16 + 26 * np.cos(a) * (.8 + .5 * r[1])), 1), a + pi / 2, .30, T, "terbang", 12)


# ---- Sigrid
MDR9, HNS9 = 14.10, 16.62
RN9 = AR + V(0, 0, 15.2)


def _penjaga(m, T, r0=8.2, buka_=0.0, n=14):
    """Lingkaran Valkyrie mengepung para tamu."""
    for i in range(n):
        a = 2 * pi * (i + .5) / n
        if abs(sin(.5 * (a - buka_))) < .30:
            continue
        o = RN9 + V(r0 * sin(a), 0, r0 * cos(a))
        if dekat_(m, o, 2.6):
            continue
        w = napas(SIKAP["siaga"], T, .8, i)
        w[15:18], w[18:21] = V(.74, 1.30, .34), unit(V(.34, .92, .18))         # pedang tegak di samping, wajah tidak tertutup
        sosok(m, T, "valkyrie", o, a + pi, w, 1.08, 0, 0, 1.0, dict(rupa=i, sayap=.55, kepak=-.35 + .05 * sin(2 * T + i), marah=.6, perisai=i % 2))


def sigrid9_(m, T):
    """Sigrid, kapten langit, meletakkan pedangnya di leher Ren."""
    langit9(m, T, RN9 + V(0, 3, 1.5), .04 + .10 * denyut(MDR9 - .1, MDR9 + .35, T))
    d = ease(12.9, MDR9, T)
    p = RN9 + V(2.75 + 2.0 * (1 - d) - .10 * ease(15.0, 16.1, T), 9.5 * (1 - d) ** 1.4, -.10 - 4.0 * (1 - d))
    maju = ease(HNS9 - .55, HNS9, T)
    p = p + V(-.15 * maju, 0, .0)
    yaw = -pi / 2 + .05
    v = kunci_pose((12.6, LAYANG), (MDR9 - .30, LAYANG), (MDR9 + .06, "jongkok"), (MDR9 + .55, "tegak"), (HNS9 - .55, "tegak"), (HNS9 - .28, "a_kanan"), (HNS9, "t_tusuk"), (30, "t_tusuk"))(T)
    h = ease(HNS9 - .28, HNS9, T)
    lh = RN9 + V(-.30, 2.42, .76)                                              # ujung pedang berhenti tepat di samping leher Ren
    if h > 0:
        g = p + V(-.92, 2.16, .46)
        v2 = tangan_ke(v.copy(), p, yaw, S_S, g, True)
        v2[0:6] = lerp(v[0:6], np.array([0, 1.22, .10, .10, 0, -.35]), h)
        v2[18:21] = rot(yaw).T @ unit(lh - g)
        v = lerp(v, v2, h)
        v[18:21] = unit(v[18:21])
    kb = lerp(.9 * sin(9 * T), -.30 + .06 * sin(2 * T), ease(MDR9 - .1, MDR9 + .5, T))
    sigrid(m, T, p, yaw, v, 0, 0, 1.0, dict(kepak=kb, sayap=lerp(1.0, .72, ease(MDR9, MDR9 + .7, T)), cahaya=.0, marah=.65, senyum=-.3, angin=(.6 * (1 - d) + .1, .5 * (1 - d), -.3)))
    k = ease(MDR9 - .02, MDR9 + .16, T) * (1 - ease(MDR9 + .5, MDR9 + 1.0, T))
    w = napas(SIKAP["tegak"], T, 1.0)
    w[3] += -.22 * k - .10 * h
    w[12:15] = lerp(w[12:15], V(-.30, 2.05, .62), k)
    w[15:18], w[18:21] = V(.62, 1.12, .22), unit(V(.34, -.72, .55))
    sosok(m, T, "ren", RN9, pi / 2, w, 1.05, 0, 0, .02, dict(marah=.35, mata=1.05 + .15 * h, senyum=-.15, buka=.25 * k, tunduk=-.06 * h, toleh=0), (-.6 * k, 0, -.8))
    for i, (n, x, z) in enumerate((("kaito", -2.3, 1.6), ("lin", -3.0, -1.4), ("sorrel", -4.7, .9), ("bruna", -4.4, -2.6), ("nib", -3.7, 2.9))):
        s_ = ease(HNS9 - .1, HNS9 + .3, T)
        orang(m, T, n, RN9 + V(x + .25 * s_, 0, z), pi / 2, "Sword_Idle" if n in ("kaito",) else "Idle_Loop", T + i, dict(marah=.3 + .4 * s_, mata=1.0 + .15 * s_, senyum=-.3, punggung=1), {"bruna": 0}.get(n), None, {"lin": _tegak_lin}.get(n))
    _penjaga(m, T, 8.6, 0.0)
    if MDR9 - .05 < T < MDR9 + 1.3:
        debu(m, RN9 + V(2.75, 0, 0), T - MDR9 + .02, 3.4, 12, .9, .35)
    bulu_jatuh(m, T, RN9 + V(1, 0, 0), 4, 10, 5, .16, 9)


@di_efek
def e_sigrid9_(T, eye):
    c = RN9 + V(2.75, .08, -.1)
    return X.dinding_kejut(c, T - MDR9, X.EMAS_, 7, 1.3, .6) + X.cincin_suar(c + V(0, 1, 0), T - MDR9, 3.2, X.EMAS_, .5, .05) + X.tanah_retak(c, T - MDR9, X.EMAS_, 2.4, 1.8, 4)


def butuh9_(m, T):
    """Kami tidak butuh siapa pun. Buktikan kau layak atas waktuku."""
    langit9(m, T, RN9 + V(.6, 3, 2.5), .05)
    p = RN9 + V(2.50, 0, -.10)
    yaw = -pi / 2 + .05
    lh = RN9 + V(-.30, 2.42, .76)
    g = p + V(-.92, 2.16, .46) + .02 * V(0, sin(2 * T), 0)
    v = napas(SIKAP["t_tusuk"], T, .3)
    v[0:6] = (0, 1.22, .10, .10, 0, -.35)
    v = tangan_ke(v, p, yaw, S_S, g, True)
    v[18:21] = rot(yaw).T @ unit(lh - g)
    b = bicara(T) if T < 18.8 or 19.4 < T < 21.4 else 0
    dk = ease(19.4, 20.4, T)
    sigrid(m, T, p, yaw, v, 0, 0, 1.0, dict(kepak=-.30 + .05 * sin(2 * T), sayap=.72, buka=b, marah=.75, mata=.88, senyum=-.1 + .25 * dk, tunduk=.05 + .10 * dk, angin=(.1, 0, -.3)))
    w = napas(SIKAP["tegak"], T, 1.0)
    w[3] -= .10
    w[15:18], w[18:21] = V(.62, 1.12, .22), unit(V(.34, -.72, .55))
    n = ease(20.6, 21.2, T)
    sosok(m, T, "ren", RN9, pi / 2, w, 1.05, 0, 0, .02, dict(marah=.35 + .5 * n, mata=1.12 - .2 * n, senyum=-.15 + .55 * n, tunduk=-.06 + .14 * n))
    for i, (n_, x, z) in enumerate((("kaito", -2.05, 1.6), ("lin", -2.75, -1.4), ("sorrel", -4.45, .9), ("bruna", -4.15, -2.6), ("nib", -3.45, 2.9))):
        orang(m, T, n_, RN9 + V(x, 0, z), pi / 2, "Sword_Idle" if n_ == "kaito" else "Idle_Loop", T + i, dict(marah=.7, mata=1.1, senyum=-.3, punggung=1), {"bruna": 0}.get(n_), None, {"lin": _tegak_lin}.get(n_))
    _penjaga(m, T, 8.6, 0.0)


# ############################################################ duel di langit
KS = V(-190, 52, 300)
TBR9, PTR9 = 23.50, 24.28
LAMBAT.update(kudasayap9_=((21.6, 1), (23.42, 1), (23.48, .20), (24.10, .20), (24.18, 1), (26, 1)))
_wk9 = lambda t: waktu("kudasayap9_", t)
PTC9 = _wk9(PTR9)


def _penunggang9(m, T, n, p, yaw, ag, gl, fase, badan, v, r, s=1.05, ks=1.25, lepas=0.0, senj=1.0):
    P, R = kudasayap(m, T, p, yaw, ag, gl, ks, fase, .5 if n == "sigrid" else 0, badan)
    q = dudukkan(P, yaw, ag, gl, s) + V(0, 1.6, -.3) * lepas
    if n == "sigrid":
        return sigrid(m, T, q, yaw, v, ag, gl, senj, r)
    return sosok(m, T, n, q, yaw, v, s, ag, gl, senj, r, (0, .1, -1.6))


def kudasayap9_(m, T):
    """Maka mereka bertarung. Kuda bersayap. Petir."""
    k = max(0, 1 - 5 * abs(T - TBR9))
    f = max(0, 1 - 6 * abs(T - PTC9))
    langit9(m, T, KS + V(0, 3, 3), .05 + .08 * k + .06 * f)
    u = _garis((21.0, 4.3), (22.3, 3.3), (TBR9, 1.55), (TBR9 + .5, -1.6), (26, -9))(T)[0]
    w = _garis((21.0, 4.7), (22.3, 3.6), (TBR9, 1.65), (TBR9 + .5, -1.2), (26, -8))(T)[0]
    pj = kunci_pose((21, TUNGGANG), (TBR9 - .55, TUNGGANG), (TBR9 - .20, TUNGGANG0), (TBR9 + .03, TUNGGANG2), (26, TUNGGANG2))(T)
    lp = ease(PTC9, PTC9 + .5, T)
    ya, yb = -pi / 2 + .42, pi / 2 - .42
    _penunggang9(m, T, "sigrid", KS + V(u, .3 + .3 * sin(1.7 * T), .55 * (1 - .4 * abs(u)) * 0 + .3), ya, -.10, .12 * lp, .2, KERTAS, pj, dict(marah=.8, buka=.6 * (T > TBR9 - .4), sayap=0, cahaya=.8, angin=(1.5, .3, -.3), perisai=1), S_S)
    _penunggang9(m, T, "ren", KS + V(-w, .0 + .3 * sin(1.5 * T + 1), 1.0), yb, -.10, -.15 * lp, .55, KREM, pj, dict(marah=.95, buka=.6, mata=1.05, senyum=-.4, sinar=1.0), lepas=lp)
    _penunggang9(m, T, "kaito", KS + V(-w - 2.6 + 1.5 * ease(22, TBR9, T), 3.0 + .3 * sin(1.3 * T), -2.8), yb + .08, .05, -.10 * lp, .9, UBAN, pj, dict(marah=.85, buka=.4, mata=1.0, senyum=-.4, sinar=1.0), lepas=lp)
    if PTC9 - .02 < T < PTC9 + .42:                                            # petir menyambar titik tumbukan
        b = int((T - PTC9) * 20)
        for i in range(3):
            petir(m, KS + V(-5 + 5 * i, 26, -7), KS + V(-.8 + .8 * i, 3.2 + .3 * i, .6), .17, 11 + 7 * i + b, 4)
    r = np.random.default_rng(23).random((4, 18))
    pasukan(m, KS + np.stack((-26 + 52 * r[0], -4 + 18 * r[1] + .5 * np.sin(2 * T + 6 * r[3]), -20 - 26 * r[2]), 1), 6.28 * r[3], .12, T, "terbang", 24)


@di_efek
def e_kudasayap9_(T, eye):
    c = KS + V(0, 3.3, 1.2)
    d = X.pukulan(c, T - TBR9, 2.8, X.EMAS_, None, 90, benih=4, kilat=.40, laju=1.6) + X.cincin_suar(c, T - TBR9 - .02, 4.8, X.API_, .7, .05) + X.cincin_suar(c, T - TBR9 - .08, 3.4, X.ES_, .7, .05)
    return d + X.pukulan(c, T - PTC9, 3.0, X.KILAT_, None, 80, benih=6, kilat=.12, laju=1.8) + X.cincin_suar(c, T - PTC9, 7.0, X.KILAT_, .6, .04)


# ---- jatuh dua mil menembus awan, tidak pernah berhenti menebas
HJ9 = (25.55, 26.22, 26.92, 27.62, 28.36, 29.12, 30.12)
LAMBAT.update(jatuh9_=((24.8, 1), (28.30, 1), (28.36, .24), (28.86, .24), (28.96, 1), (30.40, 1), (30.47, .16), (31.12, .16), (31.24, 1), (33, 1)))
_wj9 = lambda t: waktu("jatuh9_", t)
HJ9 = (25.55, 26.22, 26.92, 27.62, 28.36, _wj9(29.55), _wj9(30.48))


def _pj(*k):
    return _garis(*k)


@lru_cache(None)
def _jalur_jatuh():
    a, b, c, d, e, f, g = HJ9
    z = g + 2.5
    #       detik  x y z  hadap angguk guling
    sg = _pj((24.5, 2.6, .8, 0, -1.4, -.2, .2), (a, 1.55, .1, 0, -1.5, .10, 0), (b, 1.1, -.1, .1, -1.2, -.25, .2), (c, 1.5, .35, 0, -1.6, .20, -.2), (d, 1.4, .3, -.2, -1.3, -.15, .3), (e, 1.75, -.1, .2, -1.6, .2, 0), (f, 1.45, -.2, 0, -1.5, .22, -.1), (g - .35, 1.7, .5, 0, -1.55, -.35, .1), (g, 1.65, .0, 0, -1.57, .05, 0), (g + .5, 2.7, .4, 0, -1.57, -.55, 0), (z, 5.5, 1.5, 0, -1.57, -.9, 0))
    rn = _pj((24.5, -3.4, 1.4, .4, 1.5, .5, 0), (a, -1.15, .3, .2, 1.5, .25, .1), (b, -2.3, .2, 1.0, 1.4, -.4, -.3), (c, -1.45, -.35, .2, 1.6, -.30, 0), (c + .32, -3.0, .2, .4, 1.6, -3.4, 0), (d, -1.05, .0, .5, 1.4, -6.0, .2), (e, -2.2, -.6, .9, 1.4, -6.5, -.2), (f, -1.5, -.3, .3, 1.5, -6.0, 0), (g - .35, -2.2, -.5, .5, 1.5, -6.6, 0), (g, -2.0, -.2, .35, 1.57, -6.20, 0), (g + .5, -2.8, -.6, .5, 1.57, -6.9, 0), (z, -5.5, -1.5, .6, 1.57, -7.3, 0))
    kt = _pj((24.5, -2.0, 3.6, -1.2, 1.7, .9, 0), (a, -1.9, 2.8, -1.0, 1.8, .6, .2), (b, -.75, 1.9, -.4, 1.7, .85, 0), (c, -2.2, 2.0, -1.2, 1.5, -.3, .3), (d, -1.4, 2.4, -1.0, 1.7, .7, 0), (e, -1.45, 2.65, -.3, 1.7, .75, 0), (f, -2.4, 1.6, -1.2, 1.5, -.4, .3), (g - .35, -1.4, 2.9, -.8, 1.7, .8, 0), (g, -1.7, 3.0, -.5, 1.65, .55, 0), (g + .5, -1.8, 3.3, -.8, 1.6, -.2, 0), (z, -3.4, 6.0, -1.4, 1.6, -.6, 0))
    return dict(sigrid=sg, ren=rn, kaito=kt)


@lru_cache(None)
def _pose_jatuh():
    a, b, c, d, e, f, g = HJ9
    J = JATUH
    return dict(
        sigrid=kunci_pose((24.5, J), (a - .15, "tangkis"), (a + .1, "tangkis"), (b - .1, "a_kiri"), (b + .02, "tangkis"), (c - .16, "a_kanan"), (c + .02, "t_kanan"), (c + .15, "l_kanan"), (d - .1, "tangkis"), (d + .08, "tangkis"), (e - .16, "a_kiri"), (e + .02, "t_kiri"), (e + .22, "l_kiri"), (f - .16, "a_atas"), (f + .02, "t_atas"), (f + .16, "l_atas"), (g - .18, "a_kanan"), (g + .02, "t_kanan"), (g + .16, "t_kanan"), (g + .6, J), (g + 2.5, J)),
        ren=kunci_pose((24.5, J), (a - .17, "a_kanan"), (a + .02, "t_kanan"), (a + .13, "l_kanan"), (b, "udara"), (c - .05, "tangkis"), (c + .06, "kena"), (c + .30, "gulung"), (d - .17, "a_kiri"), (d + .02, "t_kiri"), (d + .14, "l_kiri"), (e, "udara"), (f - .08, "tangkis"), (f + .1, "tangkis"), (g - .18, "a_atas"), (g + .02, "t_atas"), (g + .16, "t_atas"), (g + .6, J), (g + 2.5, J)),
        kaito=kunci_pose((24.5, J), (a, "udara"), (b - .17, "a_atas"), (b + .02, "t_atas"), (b + .14, "l_atas"), (c, "udara"), (d, "a_kanan"), (e - .17, "a_atas"), (e + .02, "t_atas"), (e + .22, "l_atas"), (f, "udara"), (g - .18, "a_atas"), (g + .02, "t_atas"), (g + .16, "t_atas"), (g + .6, J), (g + 2.5, J)))


def _tengah_jatuh(T):
    j = _jalur_jatuh()
    return JT + np.mean([j[n](T)[:3] for n in j], axis=0) + V(0, 1.35, 0)


def jatuh9_(m, T):
    """Mereka jatuh dua mil menembus awan, dan tidak pernah berhenti menebas."""
    k = max([0.0] + [1 - 7 * abs(T - q) for q in HJ9])
    langit9(m, T, JT + V(0, 2, 4), .04 + .12 * k)
    gema_awan(m, T, JT + V(0, 1, 0), 62 * (T - 24.5), 46, 9, 52, 96, 3, (1.8, 7.0))
    r = np.random.default_rng(5).random((4, 60))                               # garis angin
    y = (r[2] * 40 + 95 * (T - 24.5)) % 40 - 18
    for i in range(60):
        a = 2 * pi * r[0, i]
        R = 3.4 + 9 * r[1, i]
        p = JT + V(R * sin(a), y[i], R * cos(a))
        if np.linalg.norm(p - m.eye) > 2.6:
            m.rod(p, p + V(0, 1.0 + 1.8 * r[3, i], 0), .012 + .012 * r[3, i], PIJAR, 7, 4)
    j, v = _jalur_jatuh(), _pose_jatuh()
    R_9 = dict(sigrid=dict(marah=.85, buka=.55, mata=1.0, senyum=-.4, cahaya=.7, sayap=.62, kepak=.9 + .10 * sin(19 * T), angin=(0, 1.8, 0)), ren=dict(marah=.95, buka=.6, mata=1.05, senyum=-.5, sinar=1.0), kaito=dict(marah=.85, buka=.4, mata=1.0, senyum=-.4, sinar=1.0))
    for n in ("kaito", "ren", "sigrid"):
        x = j[n](T)
        w = v[n](T).copy()
        w[6:12] += .05 * np.sin(23 * T + np.arange(6))                         # kaki bergetar diterpa angin
        for i, siapa in enumerate(("ren", "kaito", "sigrid ren", "ren", "kaito", "sigrid", "ren kaito sigrid")):   # tebasan menuju titik benturan
            if n in siapa:
                q = HJ9[i]
                w = bidik_bilah(w, JT + x[:3], x[3], x[4], x[5], S_S if n == "sigrid" else 1.05, JT + TTK9[i] + (V(-.35, 0, .5) if i == 4 and n == "kaito" else V(.15, .15, .4) if i == 6 and n == "kaito" else V(0, -.35, .6) if i == 6 and n == "sigrid" else V(0, 0, .5)), .9 * ease(q - .12, q - .01, T) * (1 - ease(q + .14, q + .30, T)))
        if n == "sigrid":
            sigrid(m, T, JT + x[:3], x[3], w, x[4], x[5], 1.0, R_9[n])
        else:
            sosok(m, T, n, JT + x[:3], x[3], w, 1.05, x[4], x[5], 1.0, R_9[n], (0, 1.5, -.2))
    bulu_jatuh(m, T, JT + V(0, -6, 0), 5, 18, 16, 1.6, 5, 0, True)


TTK9 = (V(.1, 1.75, .3), V(.45, 2.2, .1), V(-.2, 1.6, .3), V(.2, 1.7, .3), V(.6, 1.9, .5), V(-.1, 1.7, .3), V(.15, 1.75, .3))


@di_efek
def e_jatuh9_(T, eye):
    d = []
    for i, (q, c) in enumerate(zip(HJ9, TTK9)):
        w = (X.API_, X.ES_, X.EMAS_, X.API_, X.ES_, X.EMAS_, X.EMAS_)[i]
        s = 3.6 if i == 6 else 2.4 if i == 4 else 1.7
        d += X.pukulan(JT + c, T - q, s, w, None, 60 if i < 6 else 110, arah=(0, 1, 0), benih=i, kilat=.35, laju=1.5) + X.cincin_suar(JT + c, T - q - .02, 1.7 * s, w, .55, .05)
    c = JT + TTK9[6]
    return d + X.cincin_suar(c, T - HJ9[6], 9.0, X.EMAS_, .9, .04, up) + X.cincin_suar(c, T - HJ9[6] - .07, 13.0, X.ES_, 1.0, .03, up)


# ---- lalu matahari menjadi gelap
def _turun9(T, d=0.0):
    """Ketiganya mendarat di pulau kecil dari jatuhnya tadi."""
    return 4.6 * max(0.0, (31.98 + d - T)) ** 1.15 * 1.9 if T < 31.98 + d else 0.0


def _tiga_pulau(m, T, pandang):
    """Ren, Kaito, dan Sigrid di pulau kecil; senjata masih terangkat, lalu semua menengadah."""
    for n, x, z, y, k in (("ren", -1.75, .3, 1.35, "Sword_Idle"), ("kaito", -.15, -2.0, .9, "Sword_Idle")):
        w, rig = pose(cuplik(k, T))
        w = w.copy()
        yaw = lerp(y, pi - .15 if pandang < 0 else .25, abs(ease(32.05, 32.9, T)))
        jt = _turun9(T, .05 if n == "ren" else .16)
        w[18:21] = unit(lerp(w[18:21], V(.34, -.72, .55), ease(32.1, 32.9, T)))
        w[15:18] = lerp(w[15:18], w[0:3] + V(.62, -.14, .22), ease(32.1, 32.9, T))
        sosok(m, T, n, PL + V(x, jt, z), yaw, w, 1.05, 0, 0, .6, dict(_rig=rig, marah=.5 - .4 * ease(32.1, 33, T), mata=1.05 + .15 * ease(32.4, 33.2, T), senyum=-.25, buka=.22 * ease(32.6, 33.3, T), tunduk=-.42 * ease(32.1, 32.9, T)))
    e = ease(31.4, 32.4, T)
    v = napas(lerp(SIKAP["siaga"], SIKAP["tegak"], e), T, 1.0)
    v[15:18], v[18:21] = lerp(v[15:18], V(.62, 1.12, .30), e), unit(lerp(v[18:21], V(.30, -.90, .25), e))
    sigrid(m, T, PL + V(1.6, _turun9(T, .10), .1), lerp(-1.4, -pi + .25 if pandang < 0 else -.30, e), v, 0, 0, 1.0, dict(kepak=-.35, sayap=.8, marah=.6 - .5 * e, mata=1.0 + .2 * e, buka=.2 * e, senyum=-.3, tunduk=-.42 * e, angin=(-.3, 0, -.2)))


def gelap9_(m, T):
    """Lalu matahari menjadi gelap."""
    langit9(m, T, PL + V(0, 3, 3), .02, .02 + .98 * ease(31.75, 33.35, T))
    _tiga_pulau(m, T, -1)


def tatap9_(m, T):
    """Tiga wajah di dalam bayangan yang tiba-tiba."""
    langit9(m, T, PL + V(0, 3, 3), .02, 1.0)
    _tiga_pulau(m, T, 1)


# ############################################################ Pride
PR9 = AR + V(0, 0, -2.0)
MNJ9 = 36.05


def bilah_emas(m, a, D, s=1.0, L=2.35):
    """Pedang Pride: tipis, putih emas."""
    D = unit(D)
    _bilah_(m, a, D, L * s, .050 * s, KERTAS, 3, .018)
    bola(m, a - .40 * s * D, V(.085, .085, .085) * s, CAT, eye3, .012, EMAS, 9, 7)


from pejuang import _bilah as _bilah_  # noqa: E402


def pride(m, T, o, yaw, v, r=None, pedang=1.0, s=1.0, rig=None, angguk=0.0):
    rr = dict(mata=.62, senyum=.12, marah=.6)
    rr.update(r or {})
    if rig is not None:
        rr["_rig"] = rig
    x = sosok(m, T, "dosa0", o, yaw, v, TINGGI[0] * s, angguk, 0, 0, rr)
    if pedang > .5:
        bilah_emas(m, x[1], x[2], s)
    return x


def lingkar_valkyrie(m, T, n=22, r0=17.0, r1=20.4, benih=3, lorong=None, sela=2.4, gerak="siaga", dekat=11.0):
    """Para Valkyrie berdiri di tepi arena."""
    q = np.random.default_rng(benih).random((3, n))
    for i in range(n):
        a = 2 * pi * (i + .6 * q[0, i]) / n
        if lorong is not None and any(cos(a - b) > cos(l) for b, l in lorong):
            continue
        R = lerp(r0, r1, q[1, i])
        o = AR + V(R * sin(a), 0, R * cos(a))
        if np.linalg.norm(o + V(0, 1.6, 0) - m.eye) < sela:
            continue
        pasukan(m, o, a + pi, 0, T + i, "diam" if gerak == "diam" else gerak, 40 + i, 1.08, dekat)


def turun9_(m, T):
    """Pride datang. Sendirian."""
    langit9(m, T, PR9 + V(0, 6, 6), .0, 1.0)
    u = np.clip((T - 34.0) / (MNJ9 - 34.0), 0, 1)
    A = PR9 + V(-3.6, 9.6, -10.5)
    n = 12
    x = u * n
    i = int(min(x, n - 1))
    f = x - i
    tk = lambda j: lerp(A, PR9, min(1, j / n))
    p = lerp(tk(i), tk(i + 1), ease(0, 1, f)) if u < 1 else PR9
    p = p * V(1, 0, 1) + V(0, lerp(tk(i)[1], tk(i + 1)[1], ease(.35, 1.0, f)) if u < 1 else 0, 0)
    for j in range(n):                                                         # anak tangga emas muncul di bawah kakinya lalu memudar
        w = ease(j - 1.6, j - .4, x) * (1 - ease(j + 2.6, j + 5.0, x))
        if w > .03 and j > 0:
            c = tk(j) + V(0, -.10, .1)
            kotak(m, c, (2.0 * w, .16 * w, .95 * w), CAT, EMAS, rot(.30), .03 * w)
    yaw = lerp(.32, .10, ease(35.8, 36.3, T))
    w, rig = pose(campur(cuplik("Walk_Formal_Loop", 1.5 * T), cuplik("Idle_Loop", T), ease(MNJ9 - .15, MNJ9 + .35, T)))
    w = w.copy()
    w[15:18] = w[0:3] + V(.60, -.10, .30)
    w[18:21] = unit(V(.25, -.80, .45))
    w[12:15] = w[0:3] + V(-.28, .10, -.38)                                     # satu tangan di punggung
    pride(m, T, p, yaw, w, dict(tunduk=.12, mata=.6), 1, 1, rig)
    lingkar_valkyrie(m, T, 30, 15.5, 20.0, 3, ((.18, .42),))
    r = np.random.default_rng(33).random((4, 26))
    a = 2 * pi * r[0]
    pasukan(m, AR + np.stack(((19 + 10 * r[1]) * np.sin(a), 6 + 9 * r[2] + .4 * np.sin(1.7 * T + 6 * r[3]), -4 + (19 + 10 * r[1]) * np.cos(a) - 6), 1), a + pi, .06, T, "terbang", 33)
    bulu_jatuh(m, T, AR + V(0, 0, 4), 9, 16, 8, .08, 12)


@di_efek
def e_turun9_(T, eye):
    return X.dinding_kejut(PR9 + V(0, .05, 0), T - MNJ9, X.EMAS_, 12, .9, .8) + X.cincin_suar(PR9 + V(0, .2, 0), T - MNJ9, 8, X.EMAS_, .9, .03, up)


def satu9_(m, T):
    """Satu per satu, katanya. Aku memaksa."""
    langit9(m, T, PR9 + V(1, 4, 4), .02, 1.0)
    b = bicara(T) if 36.7 < T < 38.05 or 38.7 < T < 39.6 else 0
    j = ease(36.95, 37.25, T) * (1 - ease(38.0, 38.5, T))                       # satu jari terangkat
    h = ease(38.65, 39.0, T)                                                   # membungkuk sopan
    v = napas(SIKAP["tegak"], T, .5)
    v[3] += .16 * h
    v[12:15] = lerp(V(-.28, 1.35, -.34), V(-.30, 2.02, .78), j)
    v[15:18], v[18:21] = lerp(V(.62, 1.18, .30), V(.80, 1.42, .42), h), unit(lerp(V(.22, -.86, .30), V(.75, -.40, .45), h))
    o, _, _ = pride(m, T, PR9, .10, v, dict(buka=.85 * b, senyum=.25 + .25 * h, mata=.60 - .12 * h, tunduk=.02 + .16 * h, toleh=.10 * sin(1.1 * T), lirik=(.4 * sin(1.3 * T), 0)))
    if j > .4:
        Q = rot(.10)
        c = PR9 + TINGGI[0] * (Q @ (v[12:15] - V(0, 1.35, 0)) + V(0, 1.35, 0))
        m.rod(c, c + V(0, .34 * j, .05), .050, CAT, KULIT_PERSIK, 8)
        m.rod(c, c + V(0, .36 * j, .05), .072, 3, 0, 8)
    lingkar_valkyrie(m, T, 30, 13.5, 19.5, 5, ((0, .9),))


# ---- satu tebasan, dan ia jatuh
def korban(m, T, A, P, B, t0, th, i=0, lama=.72, putar_=1.0, detail=True, sayap=1.0, r=None):
    """Seorang Valkyrie menukik dari A ke P (kena pada th), terlempar berputar, dan terbaring di B."""
    if T < t0 - .6:
        return
    A, P, B = (np.asarray(q, float) for q in (A, P, B))
    yaw, ag = arah_ke(A, P)
    s = 1.08
    rr = dict(rupa=i, marah=.8, buka=.6, mata=1.0, cahaya=.5, angin=(0, .3, -1.0))
    if T <= th:
        u = np.clip((T - t0) / (th - t0), 0, 1)
        p = lerp(A, P, u ** 1.55)
        g = kunci_pose((t0, TERJUN), (th - .24, TERJUN), (th - .05, "a_atas"), (th + .1, "t_atas"))(T)
        rr.update(kepak=lerp(.8 * sin(12 * T), .9, u), sayap=sayap)
        sosok(m, T, "valkyrie", p, yaw, g, s, ag * (1 - .55 * ease(th - .25, th, T)), 0, 1.0, dict(rr, **(r or {})))
        return
    u = np.clip((T - th) / lama, 0, 1)
    y0 = P[1]
    p = lerp(P, B, 1 - (1 - u) ** 1.6)
    p[1] = lerp(y0, B[1], u) + 2.2 * u * (1 - u) * 2
    d = B - P
    yw = float(np.arctan2(-d[0], -d[2]))
    w = ease(0, 1, u)
    sg = -ag * .45 * (1 - w) - (2 * pi * putar_ + pi / 2) * w                   # berputar lalu terlentang
    y1 = yaw + ((yw - yaw + pi) % (2 * pi) - pi) * min(1, 2.4 * u)
    g = kunci_pose((0, "kena"), (.45, JATUH), (.9, "rebah"), (1, "rebah"))(u)
    e = ease(.86, 1.0, u)
    p = p - V(0, 1.02 * s * e, 0)
    rr.update(kepak=lerp(.8, -.2, u), sayap=lerp(sayap, .75, u), mata=.95 * (1 - ease(.9, 1, u)) + .02, marah=0, sedih=.8, buka=.5 * (1 - e) + .1, cahaya=0, perisai=1 - e)
    sosok(m, T, "valkyrie", p, y1, g, s, sg, 0, 1 - ease(.5, .6, u), dict(rr, **(r or {})))


TBS9a, TBS9b = 43.06, 45.02
LAMBAT.update(tebas9_=((40.1, 1), (43.0, 1), (43.06, .20), (43.62, .20), (43.72, 1), (46.5, 1)))
_wt9 = lambda t: waktu("tebas9_", t)
TBS9B = _wt9(TBS9b)


def tebas9_(m, T):
    """Prajurit terbaik mereka terbang ke arahnya. Satu tebasan. Lalu yang berikutnya."""
    k = max(0, 1 - 6 * min(abs(T - TBS9a), abs(T - TBS9B)))
    langit9(m, T, PR9 + V(0, 4, 4), .0 + .06 * k, 1.0)
    a, b = TBS9a, TBS9B
    v = kunci_pose((39, "tegak"), (a - .55, "tegak"), (a - .16, "a_kiri"), (a + .02, "t_kiri"), (a + .14, "l_kiri"), (a + .50, "tegak"), (b - .22, "tegak"), (b - .13, "a_kanan"), (b + .02, "t_kanan"), (b + .13, "l_kanan"), (b + .55, "tegak"), (50, "tegak"))(T)
    dm = 1 - min(1, 3 * max([0.0] + [1 - 2.0 * abs(T - q) for q in (a, b)]))
    v[12:15] = lerp(v[12:15], V(-.28, 1.35, -.34), dm)
    v[15:18], v[18:21] = lerp(v[15:18], V(.62, 1.18, .30), dm), unit(lerp(v[18:21], V(.22, -.86, .30), dm))
    yaw = kw(T, (39, .25), (a - .5, .60), (a, 1.0), (a + .5, .3), (b - .3, -.4), (b, -1.0), (b + .6, -.1))
    pride(m, T, PR9 + V(.5 * denyut(a - .2, a + .5, T) * -1, 0, .0), yaw, napas(v, T, .4), dict(mata=.55, senyum=.15 + .15 * ease(a + .5, a + 1, T), tunduk=.04))
    korban(m, T, PR9 + V(5.8, 9.0, 1.0), PR9 + V(1.7, .95, .7), PR9 + V(-2.9, 0, 3.0), 41.35, a, 0, 1.0, 1.0)
    korban(m, T, PR9 + V(-5.6, 8.0, 1.0), PR9 + V(-1.7, .8, .7), PR9 + V(3.3, 0, 2.4), b - .85, b, 1, .62, 1.0)
    for q, d in ((a, 1), (b, -1)):
        t = T - q
        if -.08 < t < .45:
            w = ease(-.08, .05, t)
            x = np.linspace(0, max(.1, w), 17)
            g = np.array([PR9 + V(d * (1.9 - 3.6 * z), 1.4 + 1.1 * sin(pi * z) + .4 * z, 1.1 + 1.0 * sin(pi * z)) for z in x])
            sabetan(m, g, np.tile(V(0, .55, .15), (17, 1)), .05 + .92 * ease(.06, .42, t), 3)
    lingkar_valkyrie(m, T, 30, 14.5, 20.0, 5, ((0, .55),))


@di_efek
def e_tebas9_(T, eye):
    c, d = PR9 + V(1.3, 2.0, 1.3), PR9 + V(-1.3, 2.0, 1.3)
    e = X.pukulan(c, T - TBS9a, 2.6, X.EMAS_, None, 70, arah=(-1, .3, 0), benih=2, kilat=.35, laju=1.6) + X.cincin_suar(c, T - TBS9a - .02, 4.4, X.EMAS_, .6, .04)
    e += X.pukulan(d, T - TBS9B, 2.0, X.EMAS_, None, 60, arah=(1, .3, 0), benih=5, kilat=.35, laju=1.6) + X.cincin_suar(d, T - TBS9B - .02, 3.4, X.EMAS_, .5, .04)
    return e


# ---- tidak ada yang pernah mengalahkan Pride sendirian
LW9 = (46.32, 47.02, 47.86)


def lawan9_(m, T):
    """Ia berjalan tenang; satu demi satu jatuh."""
    k = max([0.0] + [1 - 7 * abs(T - q) for q in LW9])
    langit9(m, T, AR + V(0, 4, 6), .0 + .06 * k, 1.0)
    z = -3.2 + 1.55 * (T - 45.7)
    o = AR + V(0, 0, z)
    v, rig = pose(cuplik("Walk_Formal_Loop", 1.15 * T))
    v = v.copy()
    h = v[0:3].copy()
    v[12:15], v[15:18], v[18:21] = h + V(-.28, .10, -.36), h + V(.60, -.08, .30), unit(V(.25, -.80, .45))
    D = rig["D"]
    pt = 0.0
    for q, (p0, p1, d0, d1, g) in zip(LW9, ((V(-.42, .95, .66), V(.95, .30, .55), V(-.8, .5, .1), V(.9, .1, .4), .75), (V(.95, .75, -.05), V(-.35, .25, 1.0), V(.8, .5, -.4), V(-.9, -.1, .45), -.75), (V(.35, 1.75, -.10), V(.25, .15, 1.05), V(0, .6, -.8), V(0, -.2, 1), .0))):
        w = ease(q - .30, q - .13, T) * (1 - ease(q + .16, q + .40, T))
        u = ease(q - .09, q + .05, T)
        v[15:18] = lerp(v[15:18], h + lerp(p0, p1, u), w)
        v[18:21] = unit(lerp(v[18:21], unit(lerp(d0, d1, u)), w))
        pt += g * w * (1 - 2 * u)
    rig = dict(rig, D=D @ rot(-.5 * pt), H=rig["H"])
    pride(m, T, o, .02, v, dict(mata=.55, senyum=.2, marah=.6, tunduk=.02), 1, 1, rig)
    for q, A, P, B, i in ((LW9[0], V(5.5, 6.5, 1), V(1.6, .7, .6), V(-3.2, 0, -1.6), 2), (LW9[1], V(-5.5, 6, 1), V(-1.6, .7, .6), V(3.2, 0, -2.0), 3), (LW9[2], V(3.5, 8.5, 3), V(1.1, 1.3, 1.0), V(-2.7, 0, -3.4), 0)):
        c = AR + V(0, 0, -3.2 + 1.55 * (q - 45.7))
        korban(m, T, c + A, c + P, c + B, q - .75, q, i, .60, 1.0)
    for i, (x, zz, y) in enumerate(((-5.0, -6.5, .6), (5.4, -7.6, 2.2), (2.2, -9.5, 4.0), (-7.4, -9.0, 5.2))):   # yang sudah jatuh sebelumnya
        rebah_valk(m, T, AR + V(x, 0, zz), y, i)
    lingkar_valkyrie(m, T, 30, 16.0, 20.4, 6, ((0, .5),))


def rebah_valk(m, T, p, yaw, i=0, s=1.08):
    v = SIKAP["rebah"].copy()
    sosok(m, T, "valkyrie", p - V(0, 1.02 * s, 0), yaw, v, s, -pi / 2, 0, 0, dict(rupa=i, sayap=.75, kepak=-.2, mata=.02, sedih=.6, marah=0, senyum=-.2, perisai=0))


@di_efek
def e_lawan9_(T, eye):
    d = []
    for i, (q, x) in enumerate(zip(LW9, (V(1.2, 2.0, 1.0), V(-1.2, 1.9, 1.0), V(.2, 2.8, 1.5)))):
        c = AR + V(0, 0, -3.2 + 1.55 * (q - 45.7)) + x
        d += X.pukulan(c, T - q, 2.0, X.EMAS_, None, 60, benih=i, kilat=.32, laju=1.6) + X.cincin_suar(c, T - q - .02, 3.4, X.EMAS_, .5, .04)
    return d


# ---- dan tidak satu pun Valkyrie mau dibantu
HL9 = AR + V(0, 0, 11.6)


def halang9_(m, T):
    """Ren mau maju. Dua pedang bersilang di depannya."""
    langit9(m, T, HL9 + V(0, 3, -4), .02, 1.0)
    x = ease(48.95, 49.25, T)
    r_ = aktor("ren", [(48.0, "Sprint_Loop", 0, 1.1), (49.02, "Sword_Block", .1, .8), (49.75, "Sword_Idle", 0, 1)], [(48.0, 0, 4.4, pi), (49.10, 0, .55, pi), (49.4, 0, .75, pi), (53, 0, .8, pi)])
    r_.gambar(m, T, HL9, .02, dict(marah=.75, mata=1.1, buka=.35 * denyut(49.1, 50.2, T), senyum=-.4))
    for i, (n, a, b, z0) in enumerate((("kaito", -1.75, 2.0, 5.6), ("lin", 2.35, 2.5, 6.0), ("sorrel", -3.1, 3.4, 7.0), ("bruna", 3.2, 3.6, 7.2))):
        q = ease(48.0, 49.3 + .1 * i, T)
        orang(m, T, n, HL9 + V(a, 0, lerp(z0, b, q)), pi, campur(cuplik("Jog_Fwd_Loop", T + .2 * i), cuplik("Sword_Idle" if n == "kaito" else "Idle_Loop", T + i), ease(49.0, 49.4, T)), None, dict(marah=.6, mata=1.1, senyum=-.35), {"bruna": 1.0, "kaito": .02}.get(n), None, {"lin": _tegak_lin}.get(n))
    for d in (-1, 1):                                                          # dua penjaga di kiri kanannya, pedang bersilang di depan dadanya
        o = HL9 + V(1.62 * d, 0, .15)
        yw = pi + .42 * d
        v = napas(lerp(SIKAP["siaga"], SIKAP["tegak"], x), T, .5, d)
        g = o + V(-.42 * d, 1.22, -.82)
        v = lerp(v, tangan_ke(v.copy(), o, yw, 1.08, g, True), x)
        v[18:21] = unit(lerp(V(.55, -.62, .55), rot(yw).T @ unit(V(-1.0 * d, .30 + .05 * d, -.10 + .06 * d)), x))
        sosok(m, T, "valkyrie", o, yw, v, 1.08, 0, 0, 1.0, dict(rupa=1 + (d > 0), sayap=.55, kepak=-.45, marah=.75, mata=.95, senyum=-.4, perisai=0, sedih=.1, toleh=.55 * d * x))
    # Sigrid lewat, memasang perisainya
    if T > 50.2:
        q = ease(50.3, 52.6, T)
        s_, rg = pose(cuplik("Walk_Loop", 1.25 * T))
        s_ = s_.copy()
        s_[15:18], s_[18:21] = s_[0:3] + V(.62, -.05, .25), unit(V(.3, -.75, .5))
        s_[12:15] = s_[0:3] + V(-.50, .30, .50)
        sigrid(m, T, HL9 + V(lerp(4.4, -.1, q), 0, lerp(-1.9, -4.4, q)), -2.25 - .75 * q, s_, 0, 0, 1.0, dict(kepak=-.25, sayap=.9, marah=.85, mata=.9, senyum=-.35, cahaya=.5, angin=(.3, 0, -.4)), rg)


# ############################################################ Sigrid maju paling akhir
PRS9, SYP9 = 54.62, 55.98
SRG9 = (53.02, 53.62)
LAMBAT.update(perisai9_=((52.3, 1), (54.58, 1), (54.64, .28), (54.98, .28), (55.06, 1), (55.90, 1), (55.98, .16), (56.60, .16), (56.68, 1), (58, 1)))
_wp9 = lambda t: waktu("perisai9_", t)
PRS9c, SYP9c = _wp9(54.64), _wp9(56.0)


def bulu_burai(m, c, t, n=40, laju=6.0, benih=3, umur=2.2, arah=(0, 0, 0)):
    """Bulu sayap yang tercerai-berai."""
    if not 0 < t < umur:
        return
    q = np.random.default_rng(benih).normal(0, 1, (n, 3))
    h = np.random.default_rng(benih + 1).random((n, 3))
    for i in range(n):
        d = unit(q[i])
        p = c + d * laju * (.4 + .8 * h[i, 0]) * (1 - np.exp(-2.6 * t)) / 2.6 + np.asarray(arah, float) * t - V(0, .55 * t * t, 0)
        if np.linalg.norm(p - m.eye) > 1.7:
            a = 6 * h[i, 1] + (3 + 4 * h[i, 2]) * t
            L = (.55 + .60 * h[i, 1]) * min(1, 4 * (umur - t) / umur)
            if L > .05:
                _bulu(m, p, unit(V(cos(a), .5 * sin(1.3 * a), sin(a))), L, .15 * L, (KERTAS, KREM, EMAS)[i % 3], .012)


def perisai9_(m, T):
    """Pride mematahkan perisainya. Lalu sayapnya."""
    a, b = SRG9
    p_, s_ = PRS9c, SYP9c
    k = max([0.0] + [1 - 6 * abs(T - q) for q in (a, b, p_, s_)])
    langit9(m, T, AR + V(0, 4, 6), .0 + .06 * k, 1.0)
    # Sigrid: terjun, dua tebasan, perisai menahan lalu hancur, sayap terpotong
    v = kunci_pose((52, TERJUN), (a - .30, TERJUN), (a - .14, "a_atas"), (a + .02, "t_atas"), (a + .16, "l_atas"), (b - .17, "a_kanan"), (b + .02, "t_kanan"), (b + .16, "l_kanan"), (p_ - .30, "tangkis"), (p_ + .02, "tangkis"), (p_ + .16, "kena"), (p_ + .55, "limbung"), (s_ - .35, "a_kiri"), (s_ - .05, "t_kiri"), (s_ + .06, "kena"), (s_ + .55, "limbung"), (60, "limbung"))(T)
    q = _garis((52.0, 5.2, 6.4, 1.2, -1.45), (a, 2.05, .5, .9, -1.35), (a + .3, 2.15, 0, .9, -1.35), (b, 1.95, 0, .9, -1.35), (p_, 2.15, 0, .85, -1.45), (p_ + .35, 3.2, 0, .9, -1.5), (s_ - .35, 3.1, 0, .9, -1.5), (s_ - .05, 2.75, 0, .9, -1.6), (s_ + .5, 3.5, .0, 1.0, -1.8), (60, 3.7, 0, 1.1, -1.8))(T)
    pr = ease(p_, p_ + .05, T)
    pt = ease(s_, s_ + .16, T)
    v = v.copy()
    z = ease(p_ - .28, p_ - .12, T) * (1 - ease(p_ + .10, p_ + .3, T))         # menahan dengan perisai, pedangnya di belakang
    v[15:18], v[18:21] = lerp(v[15:18], V(.72, 1.15, -.15), z), unit(lerp(v[18:21], V(.45, -.55, -.7), z))
    z = ease(p_ + .14, p_ + .3, T) * (1 - ease(s_ - .50, s_ - .36, T))         # terhuyung, pedangnya di luar badan
    v[15:18], v[18:21] = lerp(v[15:18], V(.86, 1.30, .20), z), unit(lerp(v[18:21], V(.62, .55, .40), z))
    z = 1 - ease(a - .34, a - .22, T)                                          # saat menukik pedang terentang ke samping belakang
    v[15:18], v[18:21] = lerp(v[15:18], v[0:3] + V(.95, .55, -.10), z), unit(lerp(v[18:21], V(.75, .15, -.65), z))
    ag = 1.0 * (1 - ease(a - .35, a + .1, T))
    if s_ - .05 < T:
        ag += -.30 * denyut(s_ - .05, s_ + 1.2, T)
    kb = .55 + .4 * sin(9 * T) if T < a else lerp(-.05, .35, denyut(s_ - .4, s_ + .3, T))
    _, tg, _ = sigrid(m, T, AR + V(q[0], q[1], q[2]), q[3], v, ag, 0, 1.0, dict(marah=.9 - .9 * pt, sedih=.9 * pt, buka=.7 * (T < b + .2) + .75 * pt, mata=1.0 + .2 * pt, senyum=-.5, kepak=kb, sayap=1.0, patah=.95 * pt, cahaya=.7 * (1 - pt), perisai=1 - pr, angin=(.4, .2, -.3)))
    c = AR + V(1.15, 1.95, 1.35)
    pecah(m, c, T - p_, 34, 9, 4, .42, (.5, .3, .4), 1.5, NAVY)
    pecah(m, c, T - p_ - .01, 16, 8, 7, .26, (.5, .3, .4), 1.5, EMAS)
    bulu_burai(m, AR + V(2.0, 2.7, .8), T - s_, 70, 9.0, 3, 2.4, (.8, .4, .5))
    # Pride: satu tangan di punggung, menepis, lalu dua tebasan
    w = kunci_pose((52, "tegak"), (a - .20, "tegak"), (a - .02, "tangkis"), (a + .16, "tangkis"), (b - .04, "a_kiri"), (b + .06, "tangkis"), (b + .3, "tegak"), (p_ - .24, "a_kanan"), (p_ - .10, "a_kanan"), (p_ + .02, "t_kanan"), (p_ + .18, "l_kanan"), (p_ + .6, "tegak"), (s_ - .30, "tegak"), (s_ - .14, "a_atas"), (s_ + .02, "t_atas"), (s_ + .2, "l_atas"), (s_ + .9, "tegak"), (60, "tegak"))(T)
    z = ease(a + .10, a + .2, T) * (1 - ease(p_ - .30, p_ - .18, T))             # menepis di depan dada, tidak di depan wajah
    w[15:18], w[18:21] = lerp(w[15:18], V(.30, 1.48, .80), z), unit(lerp(w[18:21], V(-.90, .12, .35), z))
    dm = 1 - min(1, 3.5 * max([0.0] + [1 - 2.4 * abs(T - x) for x in (a + .05, b, p_, s_)]))
    w[12:15] = lerp(w[12:15], V(-.28, 1.35, -.34), dm)
    w[15:18], w[18:21] = lerp(w[15:18], V(.62, 1.18, .30), dm), unit(lerp(w[18:21], V(.22, -.86, .30), dm))
    o = _garis((52, -.35, .2, 1.1), (p_ - .2, -.35, .2, 1.1), (p_, .10, .4, 1.25), (s_ - .3, .10, .4, 1.25), (s_, .35, 1.6, 1.55), (60, .35, 1.6, 1.5))(T)
    pride(m, T, AR + V(o[0], 0, o[1] - .4), o[2], napas(w, T, .3), dict(mata=.52, senyum=.18 + .2 * pt, marah=.6, tunduk=.05))
    for z, (x0, y0, z0, x1, y1, z1) in ((p_, (-1.0, 2.9, 1.0, 2.2, 1.2, 1.6)), (s_, (2.2, 4.4, .2, 1.7, .5, 1.5))):
        t = T - z
        if -.07 < t < .45:
            e = np.linspace(0, max(.1, ease(-.07, .05, t)), 17)
            g = np.array([AR + V(lerp(x0, x1, y), lerp(y0, y1, y), lerp(z0, z1, y) + 1.1 * sin(pi * y)) for y in e])
            sabetan(m, g, np.tile(V(.15, .5, .25) if z == p_ else V(.6, .1, .2), (17, 1)), .05 + .92 * ease(.06, .42, t), 3)
    lingkar_valkyrie(m, T, 28, 16.5, 20.4, 7, ((0, .5),))
    for i, (x, zz, y) in enumerate(((-5.6, -4.5, .6), (5.8, -6.0, 2.2), (-3.0, -8.0, 4.0))):
        rebah_valk(m, T, AR + V(x, 0, zz), y, i)


@di_efek
def e_perisai9_(T, eye):
    a, b = SRG9
    d = []
    for q, c, s, w in ((a, V(.75, 2.9, 1.3), 1.9, X.EMAS_), (b, V(.7, 2.2, 1.4), 1.7, X.EMAS_), (PRS9c, V(1.2, 2.0, 1.5), 3.0, X.EMAS_), (SYP9c, V(1.8, 2.8, 1.3), 3.0, X.EMAS_)):
        d += X.pukulan(AR + c, T - q, s, w, None, 70, benih=int(7 * q) % 9, kilat=.28, laju=1.6) + X.cincin_suar(AR + c, T - q - .02, 1.6 * s, w, .6, .04)
    return d


# ---- ia jatuh dari langit
LP9 = AR + V(23.6, 0, 0)


TKP9 = 59.72                                                                   # Kaito menangkap tangannya
P9a = AR + V(.35, 0, 1.2)                                                      # tempat Pride berdiri sesudah tebasan terakhirnya


def _busur9(T, tujuan):
    """Satu lengkung utuh: Sigrid terlempar dari tengah arena, melayang di atas para tamu, jatuh melewati tepi, sampai tangannya tertangkap."""
    A = AR + V(3.55, 0, .75)
    d = TKP9 - 56.6
    t = np.clip(T - 56.6, 0, d)
    k = 4.0
    x = min(1.0, (t / 2.62) ** .92)
    y = (tujuan[1] - A[1] + k * d * d) / d * t - k * t * t
    return V(lerp(A[0], tujuan[0], x), A[1] + y, lerp(A[2], tujuan[2], x))


def _sigrid_terbang(m, T, r=None):
    ys = pi / 2 - .75
    akhir = _titik(PGS, ys, 0, 0, S_S, GT9)
    p = _busur9(T, akhir)
    e = ease(TKP9 - .40, TKP9 - .02, T)
    v = lerp(kunci_pose((56, "limbung"), (56.62, "kena"), (56.95, JATUH), (62, JATUH))(T), _GTG, e)
    v[6:18] += .05 * np.sin(17 * T + np.arange(12)) * (1 - e) * min(1, max(0, T - 56.8))
    g = -2 * pi * ease(56.7, TKP9 - .30, T) - .55 * denyut(56.6, TKP9 - .2, T)
    sigrid(m, T, p, lerp(-1.8, ys, ease(57.0, 59.2, T)), v, g, .35 * sin(3 * (T - 56.6)) * (1 - e), 0, dict(dict(marah=0, sedih=.9, mata=1.05, buka=.45, senyum=-.4, sayap=.95, patah=.95, kepak=lerp(.75, -.9, e), perisai=0, angin=(-.6, .8, 0)), **(r or {})))
    q = np.random.default_rng(8).random((3, 22))                                # bulu tertinggal di sepanjang lintasannya
    for i in range(22):
        t0 = 56.65 + 2.9 * i / 22
        t = T - t0
        if 0 < t < 2.4:
            c = _busur9(t0, akhir) + V(1.0 * (q[0, i] - .5) + .5 * t, 1.6 + .5 * q[1, i] - .9 * t, 1.2 * (q[2, i] - .5) + .3 * sin(3 * t + i))
            if np.linalg.norm(c - m.eye) > 1.8:
                h = 2.4 * i + 2.2 * t
                _bulu(m, c, unit(V(cos(h), .5, sin(h))), .55 * min(1, 4 * t) * min(1, 2 * (2.4 - t)), .09, KERTAS if i % 3 else KREM, .012)
    return p


from pejuang import _bilah


def _pedang_lepas(m, T):
    """Pedang Sigrid terlempar dari tangannya, berputar, lalu menancap di lantai arena."""
    u = np.clip((T - 56.62) / .95, 0, 1)
    c = lerp(AR + V(3.2, 2.0, 1.5), AR + V(8.2, .62, 3.6), u) + V(0, 9.0 * u * (1 - u), 0)
    D = unit(roll(9.2 * (1 - u) + .22) @ V(0, -1, .05))
    _bilah(m, c - .55 * D, D, 1.85, .085, PERAK, 7, .020)


REGU9 = (("bruna", -3.35, .10, 0.0), ("lin", -2.35, -2.10, .10), ("sorrel", -2.15, 2.05, .18))   # tiga kawan yang menyusul ke tepi


def _regu(m, T, r=None):
    """Bruna memegangi kaki Ren; Lin dan Sorrel berlutut di tepi. Mereka terlihat berlari ke sini, tidak muncul begitu saja."""
    for i, (n, x, z, d) in enumerate(REGU9):
        t0, t1 = 57.6, 60.35 + d
        u = np.clip((T - t0) / (t1 - t0), 0, 1)
        o = LP9 + V(x - 17.0 * (1 - u) * (1 - .12 * u), 0, z + (1.2 * (i - 1)) * (1 - u))
        k = campur(cuplik("Sprint_Loop", 1.15 * T + .27 * i), cuplik("Crouch_Idle_Loop", T + i), ease(t1 - .30, t1 + .20, T))
        e = ease(t1 - .1, t1 + .35, T)

        def tangan(q, n=n, e=e, z=z):
            if n == "bruna":                                                   # kedua tangan di pergelangan kaki Ren
                q[12:15], q[15:18] = lerp(q[12:15], V(-.26, .42, .86), e), lerp(q[15:18], V(.26, .42, .86), e)
            elif n == "lin":
                q[15:18], q[18:21] = q[0:3] + V(.66, .30, .40), unit(V(.20, 1, .20))
            else:
                q[12:15], q[15:18] = q[0:3] + V(-.62, .22, .66), lerp(q[0:3] + V(.56, -.12, .24), V(.42, .55, .80), e)
            return q

        orang(m, T, n, o, pi / 2 + .30 * e * (0 if n == "bruna" else 1 if n == "lin" else -1), k, None, dict(dict(marah=.3, sedih=.45, mata=1.1, buka=.25, senyum=-.35, tunduk=.10 + .22 * e, punggung=1), **(r or {})), {"lin": 1.0, "sorrel": 1.0}.get(n, 0), None, tangan)


def lepas9_(m, T):
    """Dan ia terlempar tinggi. Pride tetap berdiri, memandanginya."""
    langit9(m, T, AR + V(7, 4, 3), .02, 1.0)
    _sigrid_terbang(m, T)
    _pedang_lepas(m, T)
    v = napas(kunci_pose((56, "l_atas"), (56.75, "l_atas"), (57.35, "tegak"), (60, "tegak"))(T), T, .3)
    e = ease(56.9, 57.4, T)
    v[12:15] = lerp(v[12:15], V(-.28, 1.35, -.34), e)
    v[15:18], v[18:21] = lerp(v[15:18], V(.62, 1.18, .30), e), unit(lerp(v[18:21], V(.22, -.86, .30), e))
    pride(m, T, P9a, pi / 2 - .25 * e, v, dict(mata=.52, senyum=.32, marah=.5, tunduk=-.32 * ease(56.9, 57.6, T)))
    lingkar_valkyrie(m, T, 28, 16.5, 20.4, 7, ((pi / 2, .42),))
    for i, (x, zz, y) in enumerate(((-5.6, -4.5, .6), (5.8, -6.0, 2.2), (-3.0, -8.0, 4.0))):
        rebah_valk(m, T, AR + V(x, 0, zz), y, i)


def _lari_tepi(T):
    """Ren dan Kaito berlari ke tepi. Kaito melompat, Ren menjatuhkan diri menangkap tangannya. Hasil: (sikap, letak, hadap, anggukan, miring) dan rig lari."""
    vr, r1, yk, uk, gk, k1, _ = _sikap_rantai(max(T, TKP9))
    KL, RL, KM = 58.72, 58.86, 59.52                                            # Kaito melompat, Ren meluncur, tangan mereka bertaut
    xk = LP9 + V(-1.0, 0, .25)
    if T < KL:
        k = (*pose(cuplik("Sprint_Loop", 1.25 * T)), xk + V(-9.2 * (KL - T), 0, -.35 * (KL - T)), pi / 2, 0, 0)
    else:
        u = np.clip((T - KL) / (KM - KL), 0, 1)
        w = lerp(lerp(SIKAP["udara"], SIKAP["a_atas"], .35), uk, ease(.35, 1, u))
        w[12:15] = lerp(V(-.55, 2.6, -.25), uk[12:15], ease(.2, .9, u))         # tangan kiri terulur ke belakang untuk Ren
        o = lerp(xk, k1, V(u ** .8, u ** 1.9, u)) + V(0, 1.1 * 4 * u * (1 - u) * (1 - u), 0)
        k = (w, None, o, lerp(pi / 2, yk, u), lerp(.55 * sin(pi * min(1, 1.3 * u)), .10, u), gk * u)
    r0 = LP9 + V(-3.6, 0, .10)
    if T < RL:
        r = (*pose(cuplik("Sprint_Loop", 1.25 * T + .3)), r0 + V(-8.8 * (RL - T), 0, .8 * (RL - T)), pi / 2, 0, 0)
    else:
        u = np.clip((T - RL) / (KM - .06 - RL), 0, 1)
        w = lerp(pose(cuplik("Sprint_Loop", 1.25 * RL + .3))[0], vr, ease(0, .55, u))
        r = (w, None, lerp(r0, r1, 1 - (1 - u) ** 1.7) + V(0, .35 * 4 * u * (1 - u), 0), pi / 2, 0, 0)
    return k, r


def _dua_kawan(m, T):
    for n, (w, rig, o, y, ag, gl) in zip(("kaito", "ren"), _lari_tepi(T)):
        rr = dict(marah=.6, mata=1.15, sedih=.2, senyum=-.4, buka=.7)
        if rig is not None:
            rr["_rig"] = rig
        sosok(m, T, n, o, y, w, 1.05, ag, gl, 0, rr, (-.3, .2, -.9))


def lari9_(m, T):
    """Ren dan Kaito berlari mengejarnya, kawan-kawan menyusul di belakang."""
    langit9(m, T, LP9 + V(-3, 3, 1), .02, 1.0)
    _sigrid_terbang(m, T)
    _dua_kawan(m, T)
    _regu(m, T)
    pride(m, T, P9a, pi / 2 - .25, napas(np.r_[SIKAP["tegak"][:12], V(-.28, 1.35, -.34), V(.62, 1.18, .30), unit(V(.22, -.86, .30))], T, .3), dict(mata=.52, senyum=.32, marah=.5))
    lingkar_valkyrie(m, T, 28, 16.5, 20.4, 7, ((pi / 2, .42),))


def _titik(p, yaw, ag, gl, s, w):
    """Letak kaki supaya titik tubuh p tepat di w."""
    c = V(0, 1.35, 0)
    return np.asarray(w, float) - s * (putaran(yaw, ag, gl) @ (np.asarray(p, float) - c) + c)


def _tangan(v, d, px=.38, py=.92, L=.56, x=0.0):
    """Letak telapak yang benar-benar tergambar (titik tubuh) untuk sikap v; d = -1 kiri, 1 kanan. Lengan tidak bisa lebih panjang dari jangkauannya."""
    D_ = rot(v[5] * .45) @ roll(v[4]) @ tilt(v[3]) @ rot(v[5] * .55)
    a = v[0:3] + D_ @ V(px * d, py - .02, 0)
    e = v[12:15] - (v[0:3] + D_ @ V(.38 * d, .90, 0)) if d < 0 else v[15:18] - (v[0:3] + D_ @ V(.38 * d, .90, 0))
    n = float(np.linalg.norm(e))
    return a + e * min(1.0, 1.98 * L / max(n, 1e-6))


_GTG = GANTUNG.copy()
_GTG[12:15] = V(-.86, 3.40, .30)                                               # lengan lurus ke atas, telapak di luar sayap helmnya
PGS = _tangan(_GTG, -1, .39, .94)


def _dunia9(q, o, yaw, ag, gl, s):
    return np.asarray(o, float) + s * (putaran(yaw, ag, gl) @ (q - V(0, 1.35, 0)) + V(0, 1.35, 0))


def _sikap_rantai(T, ay=0.0):
    """Ren tengkurap di tepi arena, Kaito tergantung di tangannya. Letak tangan dihitung dari yang benar-benar tergambar, jadi selalu bertaut."""
    v = SIKAP["lutut"].copy()
    v[0:6] = (0, .46, .28, 1.22 + .02 * sin(9 * T), 0, 0)
    v[6:9], v[9:12] = V(-.24, .10, -1.05), V(.24, .10, -.95)
    v[12:15] = V(-.62, .34, 1.02)
    v[15:18] = V(.26, -1.4, 1.62)
    o = LP9 + V(-1.05, 0, .10)
    g0 = _dunia9(_tangan(v, 1), o, pi / 2, 0, 0, 1.05)
    yk = pi / 2 + .25
    u = SIKAP["tegak"].copy()
    u[0:6] = (0, 1.30, 0, .10, .05, .1)
    u[6:9], u[9:12] = V(-.20, -.04, -.14 + .05 * sin(2 * T)), V(.16, .20, -.40 - .05 * sin(2 * T))
    u[12:15] = (-.30, 3.6, .10)
    u[15:18] = (.62, .55, .85)
    gk = .035 * sin(1.6 * T) + .22 * ay
    ok = _titik(_tangan(u, -1), yk, .10, gk, 1.05, g0)
    g1 = _dunia9(_tangan(u, 1), ok, yk, .10, gk, 1.05)
    return v, o, yk, u, gk, ok, g1


GT9 = _sikap_rantai(0.0)[-1]                                                   # tempat tangan Kaito dan Sigrid bertemu


def _rantai(m, T, k=1.0, wajah_=(None, None, None), ay=0.0, ren_=True, sig=True, kt=True):
    """Ren di tepi arena memegang Kaito; Kaito memegang Sigrid. k = 0 belum terpegang, 1 terpegang."""
    wr, wk, ws = (dict(x or {}) for x in wajah_)
    v, o, yk, u, gk, ok, g1 = _sikap_rantai(T, ay)
    if ren_:
        sosok(m, T, "ren", o, pi / 2, v, 1.05, 0, 0, 0, dict(dict(marah=.55, mata=1.1, sedih=.3, senyum=-.4, buka=.25, tunduk=-.15), **wr))
    if kt:
        sosok(m, T, "kaito", ok, yk, u, 1.05, .10, gk, 0, dict(dict(marah=.35, mata=1.05, sedih=.35, senyum=-.3, buka=.15, tunduk=.62, toleh=-.10), **wk), (.1, -.3, -.5))
    if sig:
        ys = pi / 2 - .75
        w = _GTG.copy()
        w[6:9], w[9:12] = V(-.18, -.04, -.12 + .06 * sin(1.7 * T)), V(.18, .14, -.28 - .06 * sin(1.7 * T))
        gl = .06 * sin(1.6 * T)
        w[15:18] = (.58, .95, .16)
        o = _titik(PGS, ys, .0, gl, S_S, lerp(g1 + V(.2, .5, 0), g1, k))
        sigrid(m, T, o, ys, w, 0, gl, 0, dict(dict(marah=.0, sedih=.8, mata=1.05, senyum=-.35, sayap=.9, patah=.95, kepak=-.9, perisai=0, tunduk=-.35, angin=(-.4, .15, 0)), **ws))
    return ok


def tangkap9_(m, T):
    """Kaito menangkap tangannya. Minta, katanya."""
    langit9(m, T, LP9 + V(5, -2, 5), .02, 1.0)
    if T < TKP9:                                                               # Kaito melompat, Ren memegangnya, Sigrid jatuh ke arah tangannya
        _dua_kawan(m, T)
        _sigrid_terbang(m, T)
    else:
        t = T - TKP9
        ay = .55 * np.exp(-1.6 * t) * sin(5.2 * t)
        b = bicara(T) if 60.9 < T < 61.55 else 0
        _rantai(m, T, 1, (dict(buka=.6 * np.exp(-3 * t) + .15), dict(buka=max(.85 * b, .7 * np.exp(-4 * t)), marah=.35 + .3 * np.exp(-2 * t)), dict(buka=.6 * np.exp(-3 * t), mata=1.15 - .15 * ease(60, 61, T))), ay)
    _regu(m, T)
    bulu_jatuh(m, T, LP9 + V(2, -9, 1), 4, 24, 12, .16, 6)


@di_efek
def e_tangkap9_(T, eye):
    return X.pukulan(GT9 + V(0, 0, .2), T - TKP9, 1.3, X.ES_, None, 30, benih=3, kilat=.25) + X.cincin_suar(GT9, T - TKP9, 2.4, X.ES_, .6, .05)


def tanya9_(m, T):
    """Kami tidak pernah meminta."""
    langit9(m, T, GT9 + V(1.5, 0, 2), .03, 1.0)
    b = bicara(T) if T < 63.6 else 0
    _rantai(m, T, 1, (None, None, dict(buka=.85 * b, marah=.35 * (1 - ease(63.2, 63.8, T)), sedih=.55, tunduk=-.38 + .30 * ease(63.1, 63.8, T), lirik=(0, -.5 * ease(63.1, 63.8, T)))), 0, False)
    bulu_jatuh(m, T, LP9 + V(2, -9, 1), 4, 20, 12, .16, 6)


def sahabat9_(m, T):
    """Aku tahu. Begitulah aku hampir kehilangan sahabatku."""
    langit9(m, T, GT9 + V(2.5, 2, 2.5), .03, 1.0)
    b = bicara(T) if T < 66.95 else 0
    h = ease(65.9, 66.7, T)
    _regu(m, T)
    _rantai(m, T, 1, (dict(mata=1.0, sedih=.5 * h, senyum=-.3 + .5 * h, marah=.5 - .4 * h, buka=.1 * (1 - h)), dict(buka=.85 * b, marah=.15, sedih=.55, senyum=-.05 + .35 * h, mata=.95, tunduk=.62 - .30 * denyut(65.6, 67.6, T)), None), 0, True, True)
    _regu(m, T)
    bulu_jatuh(m, T, LP9 + V(2, -9, 1), 4, 20, 12, .16, 6)


# ---- di atas mereka, saudari-saudarinya masih berjatuhan
PS9 = LP9 + V(-9.4, 0, -.2)                                                  # Pride mendekat ke tepi; para Valkyrie menyerangnya satu per satu
HS9 = (66.95, 67.85, 68.70, 69.50, 70.30)
AS9 = ((-7, 9, -9), (3.5, 10.5, -10), (-11, 9, 2), (4, 13, -6), (-12, 8, -1))
LS9 = ((9.4, 5.4, 6.6), (11.2, 6.6, 1.0), (9.6, 6.0, 7.2), (11.4, 6.2, 3.0), (10.0, 6.0, 5.6))
YS9 = 1.05


def saudari9_(m, T):
    """Di atas mereka, saudari-saudarinya masih berjatuhan: tiap serangan ke Pride berakhir terlempar melewati tepi."""
    k = max([0.0] + [1 - 6 * abs(T - q) for q in HS9])
    langit9(m, T, LP9 + V(-3, 3, 0), .02 + .05 * k, 1.0)
    for i, q in enumerate(HS9):
        P = PS9 + V(1.25, 1.1, 1.0)
        A = PS9 + V(*AS9[i]) + 1.1 * (V(*AS9[i]) - V(1.25, 1.1, 1.0))          # datang dari luar gambar
        yaw, ag = arah_ke(A, P)
        rr = dict(rupa=i, perisai=0, angin=(0, .6, -.6))
        if T < q:
            u = np.clip((T - (q - 1.30)) / 1.30, 0, 1)
            if u <= 0:
                continue
            g = kunci_pose((q - 1, TERJUN), (q - .22, TERJUN), (q - .05, "a_atas"), (q + .1, "t_atas"))(T)
            sosok(m, T, "valkyrie", lerp(A, P, u ** 1.15), yaw, g, 1.08, ag * (1 - .5 * ease(q - .22, q, T)), 0, 1.0, dict(rr, marah=.8, buka=.6, sayap=1.0, kepak=.8 * sin(12 * T), cahaya=.4))
        else:
            t = T - q
            p = P + V(LS9[i][0] * t, LS9[i][1] * t - 4.2 * t * t, LS9[i][2] * .22 * t - 1.2 * t)
            if p[1] < -26:
                continue
            v = lerp(SIKAP["kena"], JATUH, ease(.05, .35, t))
            v[6:18] += .07 * np.sin(13 * T + np.arange(12) + i) * min(1, 3 * t)
            sosok(m, T, "valkyrie", p, yaw + 1.6 * t, v, 1.08, ag * .5 * (1 - ease(0, .4, t)) - 2.6 * t, .5 * sin(2 * t + i), 0, dict(rr, sedih=.9, marah=0, mata=.8, buka=.45, sayap=.9, kepak=.7 + .15 * sin(11 * T + i), patah=.35 * ease(0, .1, t)))
            bulu_burai(m, P + V(0, 1.4, 0), t, 14, 5.0, 20 + i, 1.2, (.8, .5, .4))
    K = [(66, "tegak")]
    for i, q in enumerate(HS9):
        a_, t_ = (("a_kiri", "t_kiri"), ("a_kanan", "t_kanan"))[i % 2]
        K += [(q - .30, a_), (q - .10, a_), (q + .03, t_), (q + .20, "l" + t_[1:])]
    v = kunci_pose(*K, (71.5, "tegak"))(T)
    pride(m, T, PS9, YS9, v, dict(mata=.52, senyum=.3, marah=.6))
    X_, Z_ = V(cos(YS9), 0, -sin(YS9)), V(sin(YS9), 0, cos(YS9))
    for i, q in enumerate(HS9):                                                # jejak tebasan emas
        t = T - q
        if -.07 < t < .42:
            e = np.linspace(0, max(.1, ease(-.07, .05, t)), 17)
            s = 1 if i % 2 else -1
            g = np.array([PS9 + V(0, lerp(3.0, 1.2, y), 0) + X_ * s * lerp(1.6, -1.6, y) + Z_ * (.9 + 1.3 * sin(pi * y)) for y in e])
            sabetan(m, g, np.tile(V(.1, .5, .2), (17, 1)), .05 + .92 * ease(.06, .40, t), 3)
    _rantai(m, T, 1, (dict(tunduk=-.45, sedih=.6, mata=1.1), dict(tunduk=-.10, sedih=.6), dict(tunduk=-.55, sedih=.95, mata=1.1, buka=.15)), 0)
    _regu(m, T)
    lingkar_valkyrie(m, T, 28, 16.5, 20.4, 7, ((pi / 2, .60),))


@di_efek
def e_saudari9_(T, eye):
    d = []
    for i, q in enumerate(HS9):
        c = PS9 + V(1.25, 2.4, 1.0)
        d += X.pukulan(c, T - q, 1.9, X.EMAS_, None, 50, benih=i, kilat=.22, laju=1.5) + X.cincin_suar(c, T - q - .02, 3.0, X.EMAS_, .5, .04)
    return d


# ---- kata yang paling berat
TLG9 = 75.42


def pejam9_(m, T):
    """Ia memejamkan mata, dan mengucapkan kata terberat yang ia kenal."""
    c = GT9 + V(1.6, -1.2, 1.8)
    ch = ease(76.15, 77.3, T)
    langit9(m, T, c, .02 + .10 * ch, 1.0 - .12 * ch)
    e = ease(71.65, 72.35, T)
    bk = .62 * denyut(TLG9 - .06, TLG9 + .52, T)
    tr = .012 * sin(31 * T) * ease(72.6, 74.6, T) * (1 - ch)
    _rantai(m, T, 1, (None, dict(tunduk=.62), dict(mata=lerp(1.0 - .25 * ease(70.9, 71.6, T), .03, e) if T < 76.35 else lerp(.03, 1.1, ease(76.35, 76.75, T)), buka=bk, sedih=.95 - .8 * ch, senyum=-.55 + .3 * ch, marah=.30 * ch, tunduk=-.05 + .16 * e - .30 * ch, toleh=tr * 6)), 0, False)
    bulu_jatuh(m, T, LP9 + V(2, -9, 1), 4, 16, 12, .10, 6)
    if ch > .02:
        r = np.random.default_rng(3).random((4, 34))
        z = (.9 * T + r[0]) % 1
        p = GT9 + np.stack((-.2 + 2.6 * (r[1] - .5), -4.4 + 4.4 * z, .1 + 2.2 * (r[2] - .5)), 1)
        bara(m, p, .05 * ch * np.sin(pi * z), 3)


# ############################################################ dan semuanya berubah
NYL9 = 77.45


def bersama(m, T, o, yaw, v, n, ag=0.0, gl=0.0, r=None, s=None, senj=1.0, hembus=(0, .2, -1.2), rig=None):
    """Satu dari enam kawan, dengan pose sendiri."""
    s = s or {"nib": .84, "bruna": .92}.get(n, 1.05 if n != "sigrid" else S_S)
    rr = dict(marah=.9, buka=.6, mata=1.05, senyum=-.4)
    if n in ("ren", "kaito"):
        rr["sinar"] = 1.0
    if n == "sorrel":
        rr.update(panah=5, arah=(0, .1, 1), angin=(.2, .2, -.6))
        if not (r or {}).get("bidik") and not isinstance(v, str):              # busur dibawa di samping badan, talinya jauh dari kepala
            v = np.array(v, float)
            v[12:15] = v[0:3] + V(-.86, .12, .42)
    if n == "bruna":
        rr.update(bumi=1.0, angin=(.2, .3, -.6))
    if n == "sigrid":
        rr.update(cahaya=1.0, sayap=1.12, angin=(0, .4, -.8))
    rr.update(r or {})
    if rig is not None:
        rr["_rig"] = rig
    return sosok(m, T, n, o, yaw, v, s, ag, gl, senj, rr, hembus)


def terang9_(m, T):
    """Dan semuanya berubah: sayap cahaya, enam kawan melesat naik."""
    u = ease(NYL9 - .15, NYL9 + .25, T)
    langit9(m, T, LP9 + V(1, -2, 2), .03 + .10 * u * (1 - ease(78.0, 78.8, T)), 1.0 - .12 * u)
    t = max(0.0, T - NYL9)
    h = 7.5 * t * t + 1.5 * t
    if T < NYL9:
        _regu(m, T, dict(tunduk=.10))
        _rantai(m, T, 1, (None, None, dict(mata=1.1, sedih=.1, marah=.5, senyum=-.2, tunduk=-.25, cahaya=ease(77.1, NYL9, T))), 0)
    else:
        ys = pi / 2 - .75
        p0 = _titik(PGS, ys, 0, 0, S_S, GT9)
        v = lerp(_GTG, TERJUN, ease(0, .35, t))
        kb = lerp(-.6, .9 * sin(9 * t + .5), ease(0, .2, t))
        bersama(m, T, p0 + V(.4 * t, h, .3 * t), ys - .4 * t, v, "sigrid", .12 * sin(5 * t), 0, dict(kepak=kb, perisai=0, sayap=.6 + .75 * ease(0, .3, t), buka=.6, senyum=-.1))
        vr, r1, yk, uk, gk, k1, _ = _sikap_rantai(NYL9)                          # tiap kawan terangkat dari sikapnya yang tadi, tidak berganti mendadak
        awal = [("kaito", uk, k1, yk, .10, gk, .02), ("ren", vr, r1, pi / 2, 0, 0, .10)]
        for (n, x, z, d) in REGU9:
            w0, _ = pose(cuplik("Crouch_Idle_Loop", NYL9))
            awal.append((n, w0, LP9 + V(x, 0, z), pi / 2, 0, 0, .18 + d))
        for i, (n, w0, o0, y0, a0, g0, d) in enumerate(awal):
            tt = max(0.0, t - d)
            e = ease(0, .55, tt)
            q = o0 + V(0, 5.2 * tt * tt + 1.0 * tt * (1 if n != "kaito" else 2.6), 0) + e * V(-.3 if n == "kaito" else 0, 0, (.2, .5, 0, -.3, .3)[i])
            w = lerp(w0, SIKAP["udara"], e)
            if n in ("sorrel", "lin"):
                w[18:21] = unit(w[18:21] + V(.2, 1, .1))
            bersama(m, T, q, lerp(y0, pi / 2 - .5 - .15 * i, e), w, n, lerp(a0, -.15, e), g0 * (1 - e), dict(kaito=dict(buka=.5)).get(n), senj=1.0 if n in ("lin", "sorrel", "bruna") else float(tt > .12))
            if tt > .05:                                                       # sulur cahaya Sigrid mengangkat mereka
                a = np.linspace(0, 1, 9)
                P = q + V(0, .2, 0)
                for x, y in zip(a, a[1:]):
                    f = lambda z: P + V(.45 * sin(9 * z + 5 * T), -3.2 * z, .45 * cos(9 * z + 5 * T))
                    m.rod(f(x), f(y), .05 * (1 - x) * min(1, 4 * tt), PIJAR, 3, 5)
    bulu_burai(m, GT9 + V(.3, -.8, 0), T - NYL9, 40, 9, 9, 1.8, (0, 2.5, 0))


@di_efek
def e_terang9_(T, eye):
    c = GT9 + V(.4, -1.0, .1)
    t = T - NYL9
    d = X.pukulan(c, t, 3.4, X.EMAS_, None, 100, benih=2, kilat=.40, laju=1.8) + X.cincin_suar(c, t, 7.0, X.EMAS_, .8, .04) + X.cincin_suar(c, t - .12, 11.0, X.EMAS_, .9, .03)
    return d + (X.tersedot(c, T, 3.4, X.EMAS_, 40, 1.4, benih=2, kuat=ease(76.9, NYL9, T)) if T < NYL9 else [])


# ---- api dari kiri, es dari kanan
APK9, ESK9 = 79.72, 81.50
LAMBAT.update(apies9_=((78.7, 1), (79.66, 1), (79.72, .26), (80.12, .26), (80.20, 1), (81.44, 1), (81.50, .26), (81.95, .26), (82.03, 1), (84, 1)))
_wa9 = lambda t: waktu("apies9_", t)
APc, ESc = _wa9(APK9), _wa9(ESK9)


@lru_cache(None)
def _ren_api():
    q = APc
    return aktor("ren", [(77, "Sprint_Loop", 0, 1.35), (q - .42, "Sword_Attack_RM", 0, 1.05), (q + .42, "Sword_Regular_C", .1, 1.1), (q + 1.2, "Sword_Idle", 0, 1)],
                 [(77, -9.5, 1.6, pi / 2), (78.7, -6.4, 1.4, pi / 2), (q - .1, -1.95, .75, pi / 2 + .1), (q + .4, -1.75, .7, pi / 2 + .1), (q + 1.0, -2.5, .9, pi / 2), (86, -2.6, .9, pi / 2)], [(77, 0), (q - .55, 0), (q - .2, .9), (q + .12, 0), (86, 0)])


@lru_cache(None)
def _kaito_es():
    q = ESc
    return aktor("kaito", [(77, "Sprint_Loop", 0, 1.4), (q - .42, "Sword_Attack_RM", 0, 1.05), (q + .42, "Sword_Regular_B", 0, 1), (q + .9, "Sword_Idle", 0, 1)],
                 [(77, 14, 2.4, -pi / 2), (q - 1.5, 7.4, 1.8, -pi / 2), (q - .1, 2.4, .25, -pi / 2 - .1), (q + .4, 2.2, .2, -pi / 2 - .1), (86, 2.6, .5, -pi / 2)], [(77, 0), (q - .55, 0), (q - .2, 1.0), (q + .12, 0), (86, 0)])


def apies9_(m, T):
    """Api Ren dari kiri. Es Kaito dari kanan."""
    a, b = APc, ESc
    k = max(0, 1 - 6 * min(abs(T - a), abs(T - b)))
    langit9(m, T, PR9 + V(0, 4, 4), .0 + .07 * k, .90)
    v = kunci_pose((78, "tegak"), (a - .28, "tegak"), (a - .06, "tangkis"), (a + .3, "tangkis"), (b - .30, "a_kiri"), (b - .02, "tangkis"), (b + .25, "tangkis"), (b + .5, "kena_muka"), (b + 1.0, "limbung"), (90, "limbung"))(T)
    z = ease(b - .14, b - .04, T) * (1 - ease(b + .55, b + .75, T))            # menahan di depan dada
    v = v.copy()
    v[15:18], v[18:21] = lerp(v[15:18], V(.30, 1.42, .80), z), unit(lerp(v[18:21], V(-.90, .10, .35), z))
    dm = 1 - ease(a - .30, a - .10, T)
    v[12:15] = lerp(v[12:15], V(-.28, 1.35, -.34), dm)
    v[15:18], v[18:21] = lerp(v[15:18], V(.62, 1.18, .30), dm), unit(lerp(v[18:21], V(.22, -.86, .30), dm))
    yaw = kw(T, (78, .2), (a - .4, -.3), (a, -1.05), (a + .5, -.9), (b - .3, .2), (b, 1.05), (90, .7))
    geser = .35 * ease(a, a + .3, T) - .55 * ease(b, b + .3, T)
    pride(m, T, PR9 + V(geser, 0, 0), yaw, napas(v, T, .5), dict(mata=lerp(.55, .9, ease(a, a + .4, T)), senyum=.15 - .4 * ease(a, a + .5, T), marah=.7, buka=.2 * ease(b, b + .3, T)))
    g = dict(marah=.95, buka=.65, mata=1.05, senyum=-.5, sinar=1.0)
    r, c = _ren_api(), _kaito_es()
    r.gambar(m, T, PR9, 1.0, g)
    c.gambar(m, T, PR9, 1.0, g)
    tebas6(m, T, PR9, r, a, 0, 2.7, 1.05, .16, .06, .95)
    tebas6(m, T, PR9, c, b, 4, 2.6, 1.05, .16, .06, .95)
    for q, d in ((a, -1), (b, 1)):                                             # jejak api dan es di lantai
        for i in range(9):
            x = 1.6 + .78 * i
            w = ease(q - .10 - .05 * i, q + .05 - .05 * i, T) * (1 - ease(q + .7, q + 1.8, T))
            p = PR9 + V(x * d, .02, .9 + .3 * sin(2 * i))
            if w > .04 and np.linalg.norm(p - m.eye) > 2:
                nyala(m, p, .95 * w, T, i, warna=0) if d < 0 else kristal(m, p, unit(V(.5, 1, .2 * sin(i))), 1.5 * w, .22 * w, 0, .03)
    lingkar_valkyrie(m, T, 26, 16.5, 20.4, 7, ((0, .5),))


@di_efek
def e_apies9_(T, eye):
    c, d = PR9 + V(-.75, 2.0, 1.2), PR9 + V(.75, 2.0, 1.2)
    e = X.pukulan(c, T - APc, 3.0, X.API_, 0, 90, arah=(1, .4, 0), benih=2, kilat=.32, laju=1.7) + X.cincin_suar(c, T - APc - .02, 5.0, X.API_, .7, .05) + X.dinding_kejut(PR9 + V(0, .05, .5), T - APc, X.API_, 9, 1.8, .7)
    return e + X.pukulan(d, T - ESc, 3.0, X.ES_, 0, 90, arah=(-1, .4, 0), benih=5, kilat=.32, laju=1.7) + X.cincin_suar(d, T - ESc - .02, 5.0, X.ES_, .7, .05) + X.dinding_kejut(PR9 + V(0, .05, .5), T - ESc, X.ES_, 9, 1.8, .7)


# ---- Lin dari atas, panah Sorrel, kapak Bruna
LNK9, PNK9, KPK9 = 83.30, 85.02, 86.28


def tiga9_(m, T):
    """Lin dari atas. Panah Sorrel. Kapak Bruna."""
    a, b, c = LNK9, PNK9, KPK9
    k = max([0.0] + [1 - 6 * abs(T - q) for q in (a, b, c)])
    langit9(m, T, PR9 + V(0, 4, 4), .0 + .07 * k, .88)
    v = kunci_pose((82, "limbung"), (a - .30, "siaga"), (a - .05, "tangkis"), (a + .22, "lutut"), (a + .8, "siaga"), (b - .15, "siaga"), (b + .03, "kena"), (b + .45, "limbung"), (c - .25, "siaga"), (c - .02, "tangkis"), (c + .10, "kena_muka"), (90, "limbung"))(T)
    x = kw(T, (82, -.2), (a, 0), (b - .02, 0), (b + .4, .55), (c, .5), (c + .3, 1.0), (90, 1.2))
    lm = .9 * denyut(c, c + .9, T)
    v = v.copy()
    z = ease(a - .16, a - .05, T) * (1 - ease(a + .16, a + .28, T))            # pedang terangkat di samping kepala menahan dari atas
    v[15:18], v[18:21] = lerp(v[15:18], V(1.0, 1.55, .12), z), unit(lerp(v[18:21], V(.42, .88, .05), z))
    z = ease(c - .16, c - .04, T) * (1 - ease(c + .6, c + 1.0, T))             # pedangnya terlempar ke sisi lain, jauh dari Bruna
    v[15:18], v[18:21] = lerp(v[15:18], V(.05, 1.62, .78), z), unit(lerp(v[18:21], V(-.75, .50, .55), z))
    pride(m, T, PR9 + V(x, lm, 0), kw(T, (82, .5), (a, .1), (b, -.6), (c, -.9), (90, -.8)), napas(v, T, .5), dict(mata=1.0, senyum=-.35, marah=.8, buka=.3 + .3 * k, tunduk=-.45 * denyut(a - .5, a + .2, T)))
    # Lin
    y = _garis((82.0, -3.4, 12.0, .9), (a - .02, 0.05, 2.05, .80), (a + .28, .9, 3.0, -.2), (a + .75, 3.6, 0, -2.2), (90, 3.9, 0, -2.4))(T)
    w = kunci_pose((82, "a_atas"), (a - .14, "a_atas"), (a + .02, "t_atas"), (a + .3, "udara"), (a + .75, "siaga"), (90, "siaga"))(T)
    if T < a + 1.2 or True:
        bersama(m, T, PR9 + V(*y), lerp(pi, pi + .5, ease(a, a + .6, T)), w, "lin", .35 * (1 - ease(a - .2, a, T)) - 2 * pi * ease(a + .05, a + .72, T), 0, None)
    if a - .5 < T < a + .5:
        taiji(m, PR9 + V(0, 3.75, .55), up, 1.8 * ease(a - .5, a - .05, T) + 1.6 * ease(a, a + .4, T), 0, .85 * ease(a + .05, a + .45, T))
    # Sorrel menembak dari atap tiang; panah api dan es
    s0 = PR9 + V(-2.5, 0, 3.7)
    ts = b - .26
    if True:                                                                   # sudah berdiri di sana sejak awal adegan
        sv = SIKAP["siaga"].copy()
        sv[0:6] = (0, 1.24, 0, -.03, 0, .90)
        sv[6:9], sv[9:12], sv[12:15], sv[15:18] = V(-.26, 0, .34), V(.30, 0, -.32), V(.36, 1.56, 1.02), V(.62, 1.62, .10)
        ys = float(np.arctan2(2.5, -3.7))
        D = unit(PR9 + V(.05, 2.1, .1) - (s0 + V(0, 1.7, 0)))
        lep = T > ts
        bersama(m, T, s0, ys, napas(sv, T, .4), "sorrel", 0, 0, dict(miring=1.0, genggam=1.0, tarikan=.72 * (not lep), bidik=.02 if lep else .72, arah=tuple(rot(ys).T @ D), buka=.1, marah=.6))
        if 0 < T - ts:
            u = min(1, (T - ts) / (b - ts))
            p = lerp(s0 + V(.4, 1.8, -.4), PR9 + V(-.10, 2.15, .55), u)
            if T < b + .25:
                panah_(m, p, D, T, 1.5, 1.15, 1.0, 1.0, 6 * T)
    # Bruna
    if T > b + .1:
        z = _garis((b, 7.5, 0, 1.9), (c - .55, 4.2, 0, 1.5), (c - .25, 3.2, 1.7, 1.2), (c, 2.15, .55, .95), (c + .15, 2.1, 0, .9), (90, 2.2, 0, .9))(T)
        if T < c - .5:
            bv, brg = pose(cuplik("Sprint_Loop", 1.2 * T))
            bersama(m, T, PR9 + V(z[0], z[1], z[2]), -pi / 2 - .15, bv, "bruna", 0, 0, None, rig=brg)
        else:
            bv = kunci_pose((c - .6, "maju"), (c - .28, "a_hantam"), (c - .10, "a_hantam"), (c + .03, "t_hantam"), (c + .3, "l_hantam"), (90, "l_hantam"))(T)
            bersama(m, T, PR9 + V(z[0], z[1], z[2]), -pi / 2 - .15, bv, "bruna", .25 * denyut(c - .3, c + .1, T), 0, dict(arah2=tuple(bv[18:21] * V(-1, 1, 1))))
    if T > c - .1:
        batu_naik(m, T, PR9 + V(1.2, 0, .8), ease(c - .05, c + .5, T), 26, 1.0, 4.4, 2.8, 5)
    for n, x_, z_ in (("ren", -5.0, -2.0), ("kaito", 5.2, -2.4)):
        if True:                                                               # keduanya tetap terlihat sampai akhir adegan
            orang(m, T, n, PR9 + V(x_, 0, z_), pi / 2 if x_ < 0 else -pi / 2, "Sword_Idle", T, dict(marah=.8, mata=1.0, senyum=-.3, sinar=1.0), 1.0)
    debu(m, PR9 + V(1.2, 0, .6), T - c + .02, 3.2, 14, .9, .35)
    lingkar_valkyrie(m, T, 26, 16.5, 20.4, 7, ((0, .5),))


@di_efek
def e_tiga9_(T, eye):
    a, b, c = LNK9, PNK9, KPK9
    p, q, r = PR9 + V(0, 3.2, .7), PR9 + V(0, 2.2, .7), PR9 + V(1.2, 1.6, .9)
    d = X.pukulan(p, T - a, 2.8, X.EMAS_, None, 80, arah=(0, -1, 0), benih=3, kilat=.30, laju=1.6) + X.dinding_kejut(PR9 + V(0, .05, .4), T - a, X.EMAS_, 9, 1.6, .7) + X.tanah_retak(PR9 + V(0, 0, .3), T - a, X.EMAS_, 3.4, 4.0, 4)
    d += X.pukulan(q, T - b, 2.4, X.HIJAU_, None, 70, arah=(1, .3, -.3), benih=4, kilat=.30, laju=1.7) + X.cincin_suar(q, T - b, 4.4, X.HIJAU_, .6, .05)
    return d + X.pukulan(r, T - c, 3.0, X.API_, 0, 90, benih=6, kilat=.28, laju=1.7) + X.dinding_kejut(PR9 + V(1, .05, .6), T - c, X.EMAS_, 11, 2.2, .8) + X.tanah_retak(PR9 + V(1.2, 0, .8), T - c, X.API_, 4.0, 3.6, 7)


# ---- seratus Valkyrie, seterang matahari
_sr = np.random.default_rng(8).random((6, 100))


def seratus9_(m, T):
    """Dan seratus Valkyrie, seterang matahari."""
    g = lerp(.90, .30, ease(88.4, 91.4, T))
    ch = ease(88.3, 90.0, T)
    langit9(m, T, AR + V(-3, 15, -8), .02 + .06 * ch, g)
    n = 100
    i = np.arange(n)
    ring = 1 + (i % 5)
    a = 2 * pi * (i * .618) + .10 * T * (1 - 2 * (i % 2))
    c0 = AR + V(-6.5, 22.0, -18.0)
    u = ease(90.0, 92.4, T)
    rr = 2.4 * ring + 1.6 * _sr[0]
    mun = np.clip((T - 86.6 - 1.1 * _sr[1]) / .8, 0, 1)
    mun = mun * mun * (3 - 2 * mun)
    p = c0 + np.stack((rr * np.sin(a), rr * np.cos(a) * .80 + .5 * np.sin(1.6 * T + 6 * _sr[2]), -6 * _sr[3]), 1)
    p = p + np.stack((0 * mun, -9 * (1 - mun), -30 * (1 - mun)), 1)
    tj = AR + V(0, 1, -1)
    p = p + (tj - p) * (.42 * u ** 2)
    yw = np.arctan2(tj[0] - p[:, 0], tj[2] - p[:, 2])
    ag = lerp(.25, 1.75, u)
    pasukan(m, p[1:], yw[1:], ag, T, "serbu", 44, 1.12, 16.0, 0, 2.6, 1.2)
    q = c0 + V(0, 0, 3.0)
    q = q + (tj - q) * .50 * u ** 2
    bersama(m, T, q, float(np.arctan2(tj[0] - q[0], tj[2] - q[2])), lerp(LAYANG, TERJUN, ease(87.6, 88.4, T)), "sigrid", ag, 0, dict(kepak=.7 * sin(7 * T), perisai=0, sayap=1.35))
    pride(m, T, PR9 + V(1.2, 0, 0), pi + .3, SIKAP["limbung"], dict(mata=1.0))


@di_efek
def e_seratus9_(T, eye):
    c = AR + V(-6.5, 22, -24)
    w = ease(88.3, 90.0, T)
    return X.suar_diam(c, 30.0, X.EMAS_, .55 * w, 1, .05 * T) + X.suar_diam(c, 20.0, X.EMAS_, .40 * w) + X.cincin_suar(c, T - 88.55, 26, X.EMAS_, 1.4, .03) + X.cincin_suar(c, T - 89.5, 30, X.EMAS_, 1.4, .02)


# ---- Pride berbalik menghadapi lawannya. Tapi yang mana?
def _kepungan(m, T, u, r0=9.5):
    """Tujuh pemimpin dan para Valkyrie menerjang dari segala arah. u 0..1 = sudah sedekat apa."""
    L = (("ren", -1.25, 0.0, .15), ("kaito", 1.55, .0, .2), ("lin", 2.05, 5.6, 1.0), ("sorrel", -2.45, 3.0, .7), ("bruna", 2.35, .0, .1), ("sigrid", -2.8, 6.4, .95))
    for n, a, h, ag in L:
        R = lerp(r0, 2.35 if n == "kaito" else 2.0 if n not in ("lin", "sigrid") else 1.9, u)
        p = PR9 + V(R * sin(a), lerp(h + (1.2 if h else .5), {"lin": 2.7, "sigrid": 3.5, "sorrel": .9}.get(n, .1), u), R * cos(a))
        w = kunci_pose((0, "a_atas" if n != "bruna" else "a_hantam"), (.86, "a_atas" if n != "bruna" else "a_hantam"), (1.0, "t_atas" if n != "bruna" else "t_hantam"))(u)
        if n == "sorrel":
            w = SIKAP["a_tusuk"]
        if n in ("lin", "sigrid"):                                             # tebasan dari belakang mengarah ke pedang Pride, bukan ke kepalanya
            s_ = 1.05 if n == "lin" else S_S
            if n == "sigrid":
                ag = ag * (1 - .75 * ease(.7, 1, u))
                w = w.copy()
                w[15:18] = lerp(w[15:18], V(.62, 1.95, .55), ease(.80, .97, u))
            Q = rot(a + pi) @ tilt(ag * (1 - .35 * u))
            g = p + s_ * (Q @ (w[15:18] - V(0, 1.35, 0)) + V(0, 1.35, 0))
            sasar = PR9 + (V(1.0, 3.6, .6) if n == "lin" else V(-1.0, 4.0, 1.0))
            w = w.copy()
            w[18:21] = unit(lerp(w[18:21], Q.T @ unit(sasar - g), ease(.80, .97, u)))
        bersama(m, T, p, a + pi, w, n, ag * (1 - .35 * u), 0, dict(kepak=.6 * sin(8 * T), perisai=0) if n == "sigrid" else None)
    q = _sr[:, :46]
    a = 2 * pi * (np.arange(46) * .618)
    R = lerp(r0 + 3 + 9 * q[0], 5.6 + 3.5 * q[0], u)
    y = lerp(3.0 + 9 * q[1], 2.6 + 6.0 * q[1], u)
    p = PR9 + np.stack((R * np.sin(a), y, R * np.cos(a)), 1)
    g_ = unit(PR9 + V(0, 2.4, 0) - m.eye)
    jr = np.linalg.norm(PR9 - m.eye)
    ok = np.array([np.linalg.norm(x - m.eye) > 7 and (np.linalg.norm(x + V(0, 1.4, 0) - (m.eye + max(0, (x + V(0, 1.4, 0) - m.eye) @ g_) * g_)) > 2.2 + .16 * np.linalg.norm(x - m.eye) or (x - m.eye) @ g_ > jr + 1.5) for x in p])
    pasukan(m, p[ok], (a + pi)[ok], 1.15, T, "serbu", 61, 1.1, 9.0, 0, 3.0, 1.3)


def yangmana9_(m, T):
    """Pride berbalik menghadapi lawannya. Tapi yang mana?"""
    langit9(m, T, PR9 + V(0, 5, 3), .03, .72)
    yaw = kw(T, (92, .4), (92.7, .9), (93.2, 1.0), (93.7, -.1), (94.1, .3), (94.5, 1.7), (94.85, 1.1), (95.2, .6), (96, 1.35))
    v = napas(lerp(SIKAP["siaga"], SIKAP["limbung"], .35 * ease(94, 95, T)), 1.6 * T, 1.0)
    e = ease(93.9, 94.6, T)
    v[15:18], v[18:21] = V(.70, 1.22, .42), unit(V(.55, -.42, .72))            # pedang rendah: wajahnya yang bingung terlihat jelas
    pride(m, T, PR9, yaw, v, dict(mata=lerp(.62, 1.15, e), senyum=lerp(.1, -.55, e), marah=.8 - .7 * e, sedih=.45 * e, buka=.28 * e, lirik=(.9 * sin(6.5 * T) * e, .3 * e), toleh=.35 * sin(4.2 * T) * e))
    _kepungan(m, T, .30 * ease(92.4, 95.8, T), 11.5)


# ---- mereka menghantamnya bersamaan
SRT9 = 97.02
LAMBAT.update(serentak9_=((95.5, 1), (96.92, 1), (96.99, .10), (98.05, .10), (98.20, 1), (101, 1)))
SRTc = waktu("serentak9_", SRT9)


def serentak9_(m, T):
    """Mereka menghantamnya serentak."""
    t = T - SRTc
    u = lerp(.30, 1.0, np.clip((T - 95.5) / (SRTc - 95.5), 0, 1) ** 1.7)
    langit9(m, T, PR9 + V(0, 3, 2), .02 + .05 * max(0, 1 - 5 * abs(t)), lerp(.72, .0, ease(SRTc + .05, SRTc + .9, T)))
    if t < .10:
        _kepungan(m, T, u, 11.5)
        w = lerp(SIKAP["limbung"], SIKAP["tangkis"], ease(SRTc - .4, SRTc - .1, T))
        pride(m, T, PR9, .7, w, dict(mata=1.25, senyum=-.7, marah=0, sedih=.6, buka=.6))
    else:                                                                      # semua terdorong mundur oleh cahaya, lalu mendarat
        z = ease(.10, .75, t)
        for i, (n, a0, a1, r0, y0, g0) in enumerate((("ren", -1.25, -1.25, 2.0, .1, 0), ("kaito", 1.55, 1.45, 2.35, .1, 0), ("lin", 2.05, 2.75, 1.9, 2.7, .65), ("sorrel", -2.45, -2.1, 2.0, .9, .45), ("bruna", 2.35, 2.1, 2.0, .1, 0), ("sigrid", -2.8, -2.85, 1.9, 3.5, .16))):
            a = lerp(a0, a1, z)
            R = lerp(r0, 7.0, z)
            p = PR9 + V(R * sin(a), y0 * (1 - z) + 2.2 * 4 * z * (1 - z) * .7, R * cos(a))
            w0 = SIKAP["a_tusuk"] if n == "sorrel" else SIKAP["t_hantam" if n == "bruna" else "t_atas"]
            w = lerp(lerp(w0, SIKAP["udara"], ease(0, .3, z)), SIKAP["siaga"], ease(.45, 1, z))
            ag = lerp(g0, 0, ease(0, .5, z)) - .3 * 4 * z * (1 - z)
            if n in ("lin", "sigrid"):                                         # senjata masih mengarah ke pedang Pride, lalu turun
                h = 1 - ease(.1, .5, z)
                if n == "sigrid":
                    w = w.copy()
                    w[15:18] = lerp(w[15:18], V(.62, 1.95, .55), h)
                w = bidik_bilah(w, p, a + pi, ag, 0, 1.05 if n == "lin" else S_S, PR9 + (V(1.0, 3.6, .6) if n == "lin" else V(-1.0, 4.0, 1.0)), h)
            bersama(m, T, p, a + pi, w, n, ag, 0, dict(kepak=.4, perisai=0, buka=.2) if n == "sigrid" else dict(buka=.2))
        q = _sr[:, :46]
        a = 2 * pi * (np.arange(46) * .618)
        R = lerp(5.6 + 3.5 * q[0], 12 + 7 * q[0], z)
        p = PR9 + np.stack((R * np.sin(a), lerp(2.6 + 6.0 * q[1], 2.5 + 8 * q[1], z), R * np.cos(a)), 1)
        debu(m, PR9, t - .60, 3.6, 14, .9, .35)
        g_ = unit(PR9 + V(0, 2.4, 0) - m.eye)
        ok = np.array([np.linalg.norm(x - m.eye) > 7 and (np.linalg.norm(x + V(0, 1.4, 0) - (m.eye + max(0, (x + V(0, 1.4, 0) - m.eye) @ g_) * g_)) > 2.2 + .16 * np.linalg.norm(x - m.eye) or (x - m.eye) @ g_ > 13) for x in p])
        pasukan(m, p[ok], (a + pi)[ok], .1, T, "terbang", 61, 1.1, 9.0)
        v = kunci_pose((0, "kena"), (.25, JATUH), (.8, "lutut"), (3, "lutut"))(t)
        pride(m, T, PR9 + V(0, 2.4 * denyut(.05, .85, t), 0), .55, v, dict(mata=.1, sedih=.7, marah=0, senyum=-.5, buka=.3, tunduk=.3 * ease(.6, .9, t)), 0)


@di_efek
def e_serentak9_(T, eye):
    c = PR9 + V(0, 2.0, .3)
    t = T - SRTc
    d = X.pukulan(c, t, 3.4, X.EMAS_, 0, 140, benih=2, kilat=.12, laju=2.4) + X.pukulan(c + V(-1, .4, .5), t - .02, 2.0, X.API_, None, 60, benih=4, kilat=.05) + X.pukulan(c + V(1, .4, .5), t - .02, 2.0, X.ES_, None, 60, benih=5, kilat=.05) + X.pukulan(c + V(0, 1.4, 0), t - .03, 1.8, X.HIJAU_, None, 50, benih=6, kilat=.05)
    g = c * V(1, 0, 1) + V(0, .06, 0)
    d += X.dinding_kejut(g, t, X.EMAS_, 24, 4.6, .9, 3) + X.dinding_kejut(g, t - .12, X.ES_, 18, 2.6, .9, 5) + X.tanah_retak(g, t, X.EMAS_, 7.0, 6, 8)
    return d + X.cincin_suar(c, t - .03, 14, X.EMAS_, 1.1, .035) + X.cincin_suar(c, t - .16, 20, X.API_, 1.1, .025)


# ############################################################ sesudahnya
def _penonton9(m, T, dari=0.0, k=1.0):
    """Tujuh kawan berdiri menghadap Pride, para Valkyrie di belakang mereka."""
    L = (("sigrid", .2, 7.6), ("kaito", -1.55, 8.0), ("ren", 1.9, 8.1), ("lin", -3.2, 8.9), ("sorrel", 3.5, 9.0), ("bruna", -4.7, 9.6), ("nib", 4.9, 9.9))
    for i, (n, x, z) in enumerate(L):
        o = PR9 + V(x, 0, z)
        if dekat_(m, o, 2.0, 1.0 if n == "nib" else 1.6):
            continue
        if n == "sigrid":
            v = napas(SIKAP["tegak"], T, .9)
            v[15:18], v[18:21] = V(.62, 1.12, .30), unit(V(.30, -.86, .35))
            sigrid(m, T, o, pi, v, 0, 0, 1.0, dict(dict(kepak=-.30 + .05 * sin(2 * T), sayap=1.0, cahaya=.55, perisai=0, marah=.55, senyum=-.2, mata=1.0), **(k if isinstance(k, dict) else {})))
        else:
            orang(m, T, n, o, pi, "Sword_Idle" if n in ("ren", "kaito") else "Idle_Loop", T + i, dict(marah=.45, mata=1.0, senyum=-.2, sinar=.5) if n in ("ren", "kaito") else dict(marah=.35, mata=1.0, senyum=-.15), {"bruna": 1.0}.get(n), None, {"lin": _tegak_lin}.get(n))
    lingkar_valkyrie(m, T, 30, 15.0, 20.4, 9, ((pi, .55),))


def darah9_(m, T):
    """Untuk pertama kalinya, Pride melihat darahnya sendiri."""
    langit9(m, T, PR9 + V(1, 3, 3), .02, 0.0)
    e = ease(101.0, 101.9, T)                                                  # tangan naik menyentuh pipi, lalu dilihatnya
    f = ease(102.0, 102.7, T)
    v = napas(SIKAP["lutut"], 1.4 * T, .9)
    v[12:15] = lerp(lerp(V(-.34, .92, .62), V(-.30, 1.92, .50), e), V(-.42, 1.42, .98), f)
    v[15:18] = V(.46, .80, .50)
    o, _, _ = pride(m, T, PR9, .30, v, dict(mata=lerp(.45, 1.12, f), senyum=-.35, marah=.1, sedih=.25 + .2 * f, buka=.16 * f, tunduk=.22 + .10 * f, toleh=-.10 * e, lirik=(-.35 * f, -.75 * f), mkt=.30), 0)
    s = TINGGI[0]
    H = rot(.30)
    B = tilt(np.clip(v[3], -.8, .8) * .45)
    hip = v[0:3]
    c = PR9 + s * (H @ (hip + (rot(v[5] * .45) @ roll(v[4]) @ tilt(v[3])) @ V(0, 1.18, .02) + (rot(v[5] * .15) @ roll(v[4] * .4) @ B @ rot(-.10 * e) @ tilt(.22 + .10 * f)) @ V(0, .36, .05) - V(0, 1.35, 0)) + V(0, 1.35, 0))
    R = H @ rot(v[5] * .15) @ roll(v[4] * .4) @ B @ rot(-.10 * e) @ tilt(.22 + .10 * f)
    P = lambda x, y, z: c + s * (R @ V(x, y, z))
    m.rod(P(-.33, -.02, .375), P(-.22, -.17, .435), .016, CAT, MERAH, 6)        # satu goresan di pipi
    m.rod(P(-.25, -.14, .425), P(-.245, -.20, .418), .012, CAT, MERAH, 6)
    h = PR9 + s * (H @ (v[12:15] - V(0, 1.35, 0)) + V(0, 1.35, 0))
    if e > .9:
        for d in (V(.05, .06, .11), V(-.03, .09, .10), V(.02, -.01, .125)):
            m.ball(h + rot(.30) @ d, .030, CAT, MERAH, n=7, m=5)
    bulu_jatuh(m, T, PR9 + V(0, 0, 0), 5, 18, 7, .09, 14)
    _penonton9(m, T)


BKP9 = 105.62


def _pintu9(m, T, buka):
    pintu_hitam(m, T, PR9 + V(.1, 0, -3.4), buka, buka, .78)


def mahkota9_(m, T):
    """Ia hanya meluruskan mahkotanya, lalu membuka pintu hitam."""
    langit9(m, T, PR9 + V(1, 3, 3), .02, 0.0)
    b = ease(103.5, 104.2, T)
    j = ease(103.95, 104.4, T) * (1 - ease(105.0, 105.35, T))
    v = napas(lerp(SIKAP["lutut"], SIKAP["tegak"], b), T, .6)
    v[12:15] = lerp(v[12:15], V(-.46, 3.22, .16), j)
    v[15:18] = lerp(lerp(v[15:18], V(.48, 3.22, .16), j), V(.86, 1.95, -.35), ease(105.25, BKP9, T))
    pride(m, T, PR9, lerp(.30, -.12, ease(103.6, 104.6, T)), v, dict(mata=.60, senyum=-.05 + .25 * ease(104.6, 105.4, T), marah=.65, tunduk=.14 * j, mahkota=j > .02, mkt=.30 * (1 - ease(104.45, 104.80, T))), 0)
    _pintu9(m, T, ease(BKP9 - .1, BKP9 + .55, T))
    _penonton9(m, T)
    bulu_jatuh(m, T, PR9 + V(0, 0, 0), 5, 14, 7, .09, 14)


@di_efek
def e_mahkota9_(T, eye):
    c = PR9 + V(.1, .1, -3.2)
    return X.dinding_kejut(c, T - BKP9, X.UNGU_, 6, 1.4, .7) + X.tanah_retak(c, T - BKP9, X.UNGU_, 2.6, 5.0, 6)


OP9 = PR9 + V(.0, 0, -1.4)


def _pride_pintu(m, T, b, r=None, mundur=0.0):
    v = napas(SIKAP["tegak"], T, .5)
    v[12:15] = V(-.28, 1.35, -.34)
    h = denyut(106.7, 109.0, T)
    v[15:18] = lerp(V(.56, 1.38, .30), V(.72, 1.78, .72), min(1, 1.5 * h))
    o = OP9 - V(0, 0, 1.35 * mundur)
    pride(m, T, o, .10, v, dict(dict(buka=.85 * b, mata=.58, senyum=.18, marah=.65, toleh=.08 * sin(1.2 * T)), **(r or {})), 0)
    c = o + TINGGI[0] * V(-.22, 2.62, .47)
    m.rod(c + V(-.04, .06, -.02), c + V(.05, -.10, .02), .015, CAT, MERAH, 5)


def nikmati9_(m, T):
    """Nikmati pasukan kecilmu. Suku terakhir tidak akan pernah bergabung."""
    langit9(m, T, OP9 + V(1, 3, 3), .03, 0.0)
    b = bicara(T) if 106.8 < T < 108.95 or 109.8 < T < 111.6 else 0
    _pride_pintu(m, T, b, dict(tunduk=.04 + .06 * ease(109.7, 110.3, T), senyum=.15 + .15 * ease(109.6, 110.4, T)))
    _pintu9(m, T, 1.0)


def kenapa9_(m, T):
    """Kenapa tidak? tanya Sigrid."""
    langit9(m, T, PR9 + V(0, 3, 6), .03, 0.0)
    b = bicara(T) if T < 112.6 else 0
    _penonton9(m, T, 0, dict(buka=.85 * b, marah=.45, sedih=.15 + .3 * ease(112.5, 113.2, T), alis=.4, tunduk=-.02))


def sebab9_(m, T):
    """Pride tersenyum."""
    langit9(m, T, OP9 + V(1, 3, 3), .03, 0.0)
    b = bicara(T) if T > 115.0 else 0
    s = ease(113.8, 114.7, T)
    _pride_pintu(m, T, b, dict(senyum=.15 + .75 * s, mata=.58 - .12 * s, tunduk=.10 * s, toleh=0), .55 * ease(114.6, 115.8, T))
    _pintu9(m, T, 1.0)


def dengki9_(m, T):
    """Karena Envy sudah lebih dulu tiba di sana."""
    m.uniforms["glint"], m.uniforms["flash"], m.uniforms["burst"], m.uniforms["tm"] = 0.0, .05, tuple(SG + V(1.5, 3.5, -4.5)), T
    kubah(m, 2)
    o = SG + V(0, .05, -8.4)
    e = ease(116.6, 117.6, T)                                                  # topeng kelinci tua turun dari wajahnya
    v = napas(SIKAP["tegak"], T, .8)
    v[12:15] = V(-.42, 1.30, .42)
    v[15:18] = lerp(V(.16, 2.38, .86), V(.52, 1.52, .72), e)
    _, h, _ = sosok(m, T, f"dosa{DENGKI}", o, .06, v, TINGGI[3], 0, 0, 0, dict(toleh=.05 * sin(1.3 * T), tunduk=.06 * (1 - e)))
    topeng_kelinci(m, h + V(-.02, .22, .12), rot(.06) @ tilt(.10 - .15 * e) @ roll(-.35 * e), 1.0)
    for d, j in ((-1, "serigala"), (1, "serigala")):                           # dua kubu di seberang sungai yang tidak saling percaya
        n = 9
        q = np.random.default_rng(3 + d).random((3, n))
        p = SG + np.stack((d * (2.3 + .9 * np.arange(n) * .55 + .6 * q[0]), 0 * q[0] + .0, -11.0 - 5.5 * q[1]), 1)
        bala(m, j, p, np.full(n, -d * pi / 2 * .8), "siaga", T, 5 + d, None, 40.0, 3.0)
    bara_api(m, T, SG + V(0, 0, -9), 8, 34, 5, .10, 6, 5, .045)


def topeng_kelinci(m, c, R, s=1.0):
    """Wajah kelinci tua dari kayu: penyamaran Envy."""
    P = lambda x, y, z: c + s * (R @ V(x, y, z))
    bola(m, P(0, 0, 0), s * V(.40, .42, .16), CAT, R, .024, KHEKI, 21, 13)
    bola(m, P(0, -.13, .12), s * V(.19, .14, .09), CAT, R, .014, KREM, 15, 9)
    bola(m, P(0, -.06, .21), s * V(.050, .036, .03), CAT, R, .008, BATA, 9, 6)
    for d in (-1, 1):
        bola(m, P(.155 * d, .07, .135), s * V(.066, .082, .03), HITAM, R, 0, 0, 13, 8)
        bola(m, P(.155 * d, .06, .150), s * V(.022, .026, .015), PIJAR, R, 0, 5, 7, 5)
        for i in range(3):
            m.rod(P(.10 * d, -.13 - .02 * i, .19), P(.38 * d, -.09 - .06 * i, .16), .008 * s, CAT, KERTAS, 4)
        a = P(.16 * d, .34, 0)
        putar(m, a, s * np.array([.07, .115, .12, .07, .004]), s * np.array([0, .18, .48, .74, .88]), CAT, KHEKI, _arah_(R @ unit(V(.22 * d, 1, -.12))), .42, .020, 13)
        putar(m, a + s * (R @ V(0, .06, .035)), s * np.array([.03, .065, .07, .004]), s * np.array([0, .15, .42, .68]), CAT, BATA, _arah_(R @ unit(V(.22 * d, 1, -.12))), .40, 0, 11)
    m.rod(P(-.12, .20, .15), P(-.05, .16, .165), .012 * s, CAT, KERTAS, 5)
    m.rod(P(.12, .20, .15), P(.05, .16, .165), .012 * s, CAT, KERTAS, 5)

S1 = (
    bidik("serbu9_", di(SB, (0, (.1, .9, 9.7), (-.10, 2.45, 0), 58, 4), (1.0, (.4, .9, 10.6), (.9, 2.6, 0), 58, 1), (1.75, (-.6, 1.3, 12.0), (1.7, 2.6, 0), 58, -2), (2.95, (-1.6, 2.2, 15.4), (2.6, 1.8, 2), 60, -4)), "siang9", tuple(SB + V(2, 0, 0)), 26, .05),
    bidik("tolak9_", di(TL, (2.88, (-2.6, 1.9, 8.6), (.55, 2.5, .4), 50, 3), (4.4, (-.9, 1.9, 7.6), (.60, 2.55, .5), 48, 0), (6.28, (.6, 1.9, 7.2), (.25, 2.7, .4), 48, -2)), "siang9", tuple(TL), 16, .07),
    bidik("singgasana9_", di(TK, (6.22, (3.4, 2.4, 5.6), (0, 3.3, -2.4), 52, 3), (7.6, (1.9, 2.9, 3.6), (.10, 3.3, -2.3), 48, 0), (9.46, (1.2, 3.0, 2.5), (.15, 3.05, -2.0), 46, -2)), "singgah9", tuple(TK), 14, .07),
    bidik("naik9_", di(TG9, (9.4, (8.5, -9.6, 27), (0, -6.4, 18.0), 58, 4), (10.9, (8.0, -5.4, 26.5), (-.2, -3.9, 13.0), 60, 1), (12.78, (4.6, 2.6, 27.0), (0, .6, 2), 62, -2)), "siang9", tuple(TG9 + V(0, -5, 12)), 34, .05),
    bidik("sigrid9_", di(RN9, (12.72, (-3.2, 1.3, 8.0), (1.6, 3.8, 0), 58, 4), (14.2, (-.6, 1.5, 7.8), (1.35, 2.0, 0), 54, 0), (15.9, (.7, 1.9, 7.2), (1.2, 2.1, 0), 50, 0), (17.74, (.6, 2.3, 5.8), (1.05, 2.4, 0), 48, -2)), "siang9", tuple(RN9), 20, .06),
    bidik("butuh9_", di(RN9, (17.7, (-.7, 2.7, 4.7), (1.35, 2.5, 0), 46, 2), (19.6, (-.2, 2.65, 4.4), (1.35, 2.5, 0), 45, 0), (20.5, (.6, 2.6, 4.7), (1.1, 2.48, 0), 45, -1), (21.7, (1.3, 2.5, 4.9), (.95, 2.45, 0), 45, -2)), "siang9", tuple(RN9), 14, .08),
    bidik("kudasayap9_", di(KS, (21.62, (-2.4, 1.0, 13.4), (0, 3.4, 0), 60, -5), (22.8, (-.8, 1.6, 12.0), (0, 3.5, 0), 60, -1), (23.9, (.6, 2.2, 11.0), (0, 3.5, 0), 60, 3), (24.95, (1.0, 3.6, 14.5), (0, 3.2, 0), 62, 6)), "siang9", tuple(KS), 26, .04),
)
S2 = (
    bidik("jatuh9_", busur(*[(t, _tengah_jatuh(waktu("jatuh9_", t)), a, r, y, _tengah_jatuh(waktu("jatuh9_", t)) + V(0, n, 0), 60, b) for t, a, r, y, n, b in ((24.9, 20, 9.4, 3.8, -.3, -9), (26.0, 4, 8.0, 1.6, 0, -4), (27.2, -12, 7.6, -.6, 0, 5), (28.4, 6, 6.8, .4, 0, 9), (29.2, 22, 7.6, 2.4, 0, 3), (30.4, 8, 7.4, .6, 0, -6), (31.0, -2, 7.8, 0, 0, -3), (31.8, -8, 11.5, -1.0, 0, 0))]), "siang9", tuple(JT), 20, .04),
    bidik("gelap9_", di(PL, (31.72, (3.0, 1.0, 8.6), (-1.2, 3.8, -4), 60, -3), (32.5, (2.6, .9, 9.0), (-2.0, 5.4, -6), 62, -1), (33.12, (2.4, .9, 9.2), (-2.4, 6.0, -7), 62, 1)), "siang9_", tuple(PL), 18, .05),
    bidik("tatap9_", di(PL, (33.06, (-.4, 1.3, 8.6), (-.1, 2.7, 0), 52, 3), (33.8, (-.15, 1.4, 7.8), (-.1, 2.7, 0), 50, 0), (34.38, (.1, 1.5, 7.4), (-.1, 2.7, 0), 50, -1)), "gelap9", tuple(PL), 18, .06),
    bidik("turun9_", di(AR, (34.32, (5.2, 1.2, 14.6), (-1.8, 6.4, -6), 60, 4), (35.4, (4.2, 1.5, 11.0), (-1.0, 4.2, -5), 58, 1), (36.9, (2.6, 2.0, 7.4), (-.1, 2.5, -2), 52, -2)), "gelap9", tuple(PR9 + V(0, 0, 3)), 30, .05),
    bidik("satu9_", di(PR9, (36.82, (1.1, 2.4, 5.0), (.0, 2.55, 0), 46, 2), (38.4, (.3, 2.5, 4.5), (.0, 2.55, 0), 44, 0), (40.2, (-.5, 2.5, 4.7), (0, 2.45, 0), 44, -2)), "gelap9", tuple(PR9), 14, .08),
    bidik("tebas9_", di(PR9, (40.15, (-2.6, 1.3, 11.5), (1.2, 3.4, 0), 58, -4), (41.8, (-1.6, 1.4, 10.6), (1.0, 3.2, 0), 58, -1), (43.2, (-.4, 1.6, 8.8), (.0, 2.3, .4), 56, 2), (44.4, (.8, 1.8, 9.4), (-.2, 2.2, .6), 56, 0), (45.75, (1.8, 2.0, 10.0), (.6, 2.0, .6), 56, -3)), "gelap9", tuple(PR9 + V(0, 0, 1)), 26, .05),
    bidik("lawan9_", _ikut(lambda t: AR + V(0, 0, -3.2 + 1.55 * (t - 45.7)), (45.68, (2.4, 1.3, 8.8), (0, 2.5, 0), 58, 4), (47.0, (.6, 1.5, 8.0), (0, 2.5, 0), 56, 0), (48.45, (-1.6, 1.7, 7.2), (0, 2.5, 0), 56, -4)), "gelap9", tuple(AR + V(0, 0, 0)), 26, .05),
    bidik("halang9_", di(HL9, (48.38, (-1.0, 1.7, -9.0), (0, 2.0, .6), 52, 3), (49.6, (-.5, 2.0, -7.8), (0, 2.1, .2), 50, 0), (51.0, (-.2, 2.1, -8.0), (.1, 2.1, 0), 50, 0), (52.45, (-.6, 2.1, -9.6), (.3, 2.1, -1), 52, -2)), "gelap9_", tuple(HL9), 24, .06),
)
S3 = (
    bidik("perisai9_", di(AR, (52.36, (-1.0, 1.4, 10.6), (1.4, 3.3, .8), 58, -4), (53.4, (-.2, 1.7, 9.0), (.7, 2.4, .8), 56, 0), (54.6, (.6, 1.8, 7.8), (.9, 2.2, .8), 54, 3), (55.2, (1.5, 1.8, 8.8), (1.75, 2.2, .9), 55, 1), (55.7, (1.7, 1.8, 8.9), (1.7, 2.2, .9), 55, 0), (56.72, (2.6, 1.7, 8.4), (1.9, 2.3, 1.0), 54, -4)), "gelap9", tuple(AR + V(1, 0, 1)), 24, .05),
    bidik("lepas9_", di(AR, (56.68, (3.6, 1.6, 13.0), (3.0, 3.2, 1.0), 60, -3), (57.0, (4.6, 1.5, 13.4), (5.2, 4.6, 1.0), 62, -5), (57.5, (7.4, 1.5, 13.8), (9.4, 6.0, .8), 62, -7), (58.0, (10.8, 1.7, 14.0), (13.4, 6.6, .6), 62, -6)), "gelap9", tuple(AR + V(5, 0, 1)), 26, .05),
    bidik("lari9_", di(LP9, (57.94, (4.8, 1.2, 5.4), (-6.0, 2.9, .0), 60, 4), (58.5, (5.2, 1.0, 5.6), (-3.6, 2.4, .0), 60, 2), (59.2, (6.0, .3, 6.2), (-.6, .9, .0), 60, 0)), "gelap9", tuple(LP9 + V(-3, 0, 0)), 26, .05),
    bidik("tangkap9_", di(GT9, (59.16, (6.4, 1.5, 9.4), (-.5, 1.3, 0), 60, 4), (60.1, (5.6, .6, 8.6), (-.5, .5, 0), 56, 0), (62.42, (4.6, .0, 7.8), (-.5, .5, 0), 54, -2)), "gelap9", tuple(GT9 + V(0, 0, 0)), 22, .06),
    bidik("tanya9_", di(GT9, (62.38, (2.5, .75, 3.7), (.35, -.45, .1), 46, 2), (64.06, (2.3, .55, 3.4), (.35, -.45, .1), 44, 0)), "gelap9", tuple(GT9), 14, .08),
    bidik("sahabat9_", di(GT9, (64.02, (4.2, -0.50, 5.70), (-.4, 1.57, -.1), 52, -2), (65.6, (3.8, -0.20, 5.40), (-.45, 1.67, -.1), 50, 0), (67.5, (3.4, 0.20, 5.50), (-.55, 1.82, -.1), 50, 2)), "gelap9", tuple(GT9), 14, .08),
    bidik("saudari9_", di(LP9, (67.44, (7.2, 1.5, 10.6), (-3.7, 1.5, -.2), 64, -3), (69.2, (7.6, 1.9, 10.9), (-3.9, 1.7, -.3), 64, 0), (70.95, (8.0, 2.4, 11.1), (-4.1, 1.8, -.4), 64, 3)), "gelap9", tuple(LP9 + V(-3, 0, 0)), 30, .05),
    bidik("pejam9_", di(GT9, (70.88, (2.7, -.1, 3.9), (.55, -.60, .1), 44, 2), (73.4, (2.4, -.2, 3.3), (.62, -.52, .1), 42, 0), (75.4, (2.3, -.25, 2.9), (.68, -.50, .1), 41, 0), (77.22, (2.5, -.2, 3.7), (.55, -.50, .1), 44, 0)), "gelap9", tuple(GT9), 14, .08),
)
S4 = (
    bidik("terang9_", di(LP9, (77.18, (6.4, -3.6, 8.4), (.4, -2.0, 0), 58, 0), (77.9, (6.8, -2.2, 9.2), (0, 1.5, 0), 60, -3), (78.86, (7.4, -.6, 10.8), (-.6, 5.6, 0), 62, -5)), "gelap9", tuple(LP9), 30, .05),
    bidik("apies9_", di(PR9, (78.8, (-1.6, 1.4, 8.4), (-.6, 2.5, 0), 56, -4), (79.9, (-.6, 1.6, 7.6), (-.3, 2.4, 0), 54, -1), (81.4, (.8, 1.7, 7.4), (.3, 2.4, 0), 54, 2), (82.52, (1.8, 1.8, 8.2), (.3, 2.6, 0), 56, 4)), "gelap9", tuple(PR9 + V(0, 0, 1)), 22, .05),
    bidik("tiga9_", di(PR9, (82.46, (.2, 1.0, 9.6), (-.8, 4.0, 0), 58, 4), (83.3, (1.4, 1.3, 9.0), (-.2, 2.9, 0), 57, 1), (84.25, (4.7, 2.0, 9.6), (-1.0, 2.1, 2.2), 58, -1), (85.05, (4.9, 2.0, 9.4), (-.7, 2.1, 1.7), 58, -2), (86.0, (3.4, 1.7, 8.8), (.7, 2.2, .4), 58, -1), (86.9, (2.4, 1.6, 9.2), (1.0, 2.2, .2), 58, 2)), "gelap9", tuple(PR9 + V(0, 0, 1)), 22, .05),
    bidik("seratus9_", di(AR, (86.84, (3.0, 1.6, 15.0), (-3.0, 11.5, -10), 62, 4), (88.6, (1.0, 5.0, 16.0), (-2.6, 14.5, -10), 62, 1), (90.4, (-1.0, 9.5, 17.5), (-1.8, 13.0, -8), 62, -2), (92.12, (-1.8, 11.0, 19.0), (-1.0, 9.0, -6), 62, -4)), "gelap9", tuple(AR), 40, .05),
    bidik("yangmana9_", busur((92.05, PR9, 6, 6.6, 1.9, PR9 + V(0, 2.5, 0), 54, 2), (93.3, PR9, 34, 5.8, 2.1, PR9 + V(0, 2.55, 0), 52, 0), (94.6, PR9, 60, 5.4, 2.4, PR9 + V(0, 2.6, 0), 50, -2), (95.72, PR9, 78, 6.4, 3.2, PR9 + V(0, 2.6, 0), 52, -3)), "gelap9", tuple(PR9), 26, .06),
    bidik("serentak9_", busur((95.62, PR9, 24, 12.5, 3.2, PR9 + V(0, 3.2, 0), 58, -4), (96.7, PR9, 14, 10.8, 2.4, PR9 + V(0, 2.8, 0), 58, 0), (97.7, PR9, 4, 10.2, 2.2, PR9 + V(0, 2.8, 0), 58, 2), (99.0, PR9, -8, 14.5, 4.6, PR9 + V(0, 3.6, 0), 60, 1), (100.3, PR9, -14, 19.0, 7.5, PR9 + V(0, 3.4, 0), 60, 0)), "gelap9", tuple(PR9), 32, .05),
)
S5 = (
    bidik("darah9_", di(PR9, (100.22, (2.4, 1.0, 5.4), (.1, 1.5, .1), 50, 4), (101.6, (1.5, 1.4, 4.1), (.05, 1.75, .1), 46, 1), (103.56, (.9, 1.7, 3.5), (.0, 1.85, .1), 44, -1)), "terang9", tuple(PR9), 14, .07),
    bidik("mahkota9_", di(PR9, (103.5, (-1.6, 1.9, 5.6), (.05, 2.2, 0), 50, -3), (105.0, (-1.1, 2.0, 6.4), (.1, 2.4, -.4), 52, 0), (106.98, (-.4, 2.0, 7.8), (.3, 2.7, -1), 54, 2)), "terang9", tuple(PR9), 20, .06),
    bidik("nikmati9_", di(PR9, (106.88, (1.6, 2.4, 3.0), (.1, 2.5, -1.4), 50, 2), (109.2, (.9, 2.4, 2.4), (.05, 2.52, -1.4), 48, 0), (111.98, (.3, 2.45, 2.0), (.0, 2.55, -1.4), 46, -1)), "terang9", tuple(PR9), 16, .07),
    bidik("kenapa9_", di(AR, (111.92, (-1.3, 2.4, 1.6), (.2, 2.45, 5.6), 50, 2), (113.7, (-.8, 2.45, 2.3), (.2, 2.5, 5.6), 46, 0)), "siang9_", tuple(AR + V(0, 0, 6)), 18, .07),
    bidik("sebab9_", di(PR9, (113.64, (.6, 2.45, 1.9), (.0, 2.55, -1.6), 44, 0), (115.2, (.3, 2.45, 1.2), (.0, 2.58, -1.6), 42, 1), (115.75, (.2, 2.5, 1.0), (.0, 2.6, -1.7), 42, 1)), "terang9", tuple(PR9), 14, .07),
    bidik("dengki9_", di(SG, (115.68, (-3.2, 1.3, 3.6), (.0, 2.4, -8.4), 52, 3), (117.4, (-1.4, 1.5, .4), (.1, 2.1, -8.4), 48, 0), (119.85, (.4, 1.7, -2.4), (.15, 2.2, -8.4), 46, -2)), "malam9", tuple(SG + V(0, 0, -7)), 24, .06),
)
SHOTS = (*S1, *S2, *S3, *S4, *S5)


ISI = {s.name: globals()[s.name] for s in SHOTS}


def animate(m, t):
    ISI[m.shot](m, waktu(m.shot, t - GESER[m.shot]))


_BATAS = sorted((s.start if hasattr(s, "start") else s[1], s.name) for s in SHOTS)


def _efek(t, eye):
    n = [b for a, b in _BATAS if a <= max(t, 0) + 1e-6][-1]                    # sampel kabur gerak gambar pertama bisa jatuh sebelum detik 0
    t = max(t, 0)
    return EFEK[n](waktu(n, t - GESER[n]), eye) if n in EFEK else []


X.pasang(_efek)
CUES = [(1.9, "thump"), (4.42, "pass"), (9.6, "step"), (10.15, "step"), (10.7, "step"), (11.25, "step"), (11.8, "step"), (14.1, "thump"), (16.62, "click"), (23.7, "thump"), (25.55, "thump"), (26.22, "thump"), (26.92, "thump"), (27.62, "thump"), (28.36, "thump"), (29.55, "thump"), (30.48, "thump"), (33.3, "chime"), (34.55, "step"), (34.95, "step"), (35.35, "step"), (35.7, "step"), (36.05, "thump"), (43.18, "thump"), (45.02, "thump"), (46.32, "thump"), (47.02, "thump"), (47.86, "thump"), (50.75, "step"), (51.3, "step"), (51.85, "step"), (53.02, "thump"), (53.62, "thump"), (54.64, "thump"), (56.0, "thump"), (59.72, "thump"), (77.45, "chime"), (79.72, "thump"), (81.5, "thump"), (83.3, "thump"), (84.74, "pass"), (85.02, "thump"), (86.28, "thump"), (88.55, "chime"), (97.02, "crack"), (97.02, "thump"), (104.6, "click")]   # ski, wind, rumble tidak dipakai (desis)


scene = Scene(length=119.8, fps=30, music=0.0, audio_start=0, shots=SHOTS, world=dunia, animate=animate, cast=tuple(K_.SPEC[k] for k in ("ren", "kaito", "guru", "lin")), shader=(Path(__file__).resolve().parent / "salju.glsl").read_text(encoding="utf-8"), cues=CUES)
