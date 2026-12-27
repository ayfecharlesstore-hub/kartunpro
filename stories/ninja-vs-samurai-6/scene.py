"""The Last War Between Ninja and Samurai (Part 6): Ren, Kaito, dan Lin melawan tiga dosa besar di jembatan batu. Cerita fiksi, serius.
Tempat: kuil di atas awan (0,0,1000), jembatan batu di atas jurang (-1500,0,-1000), rumah klan Ren dalam mimpi (-3000,0,-1000), tepi tebing yang menghadap hutan elf (-4500,0,-1000)."""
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
    bara(m, c + np.stack((2 * r * (q[0] - 0.5) + 0.8 * np.sin(4 * u + 9 * q[3]), h * u, 2 * r * (q[1] - 0.5)), 1), 0.055 * kuat * np.sin(pi * u) * (0.5 + q[3]), warna)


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


# ############################################################ alat Part 6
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


BIKSU5 = BT5 + V(3.15, .62, 2.35)


def _biksu_duduk(m, T, mata=.04, toleh=0.0, tunduk=.12):
    v = _ubah("tegak", pinggul=(0, .42, 0), condong=(.05, 0), kiri=(-.34, .78, .52), kanan=(.34, .78, .52))
    v[6:9], v[9:12] = V(.36, .02, .62), V(-.36, .02, .60)
    v[1] += .018 * sin(1.5 * T)
    v[13] += .012 * sin(1.5 * T)
    sosok(m, T, "guru", BIKSU5, -.42, v, 1.0, 0, 0, 0, dict(mata=mata, toleh=toleh, tunduk=tunduk, senyum=-.05, marah=.1))
    tongkat(m, BIKSU5 + V(1.25, 1.9, -.2), V(.03, 1, -.02), T)


JB, MP, HE = V(-1500.0, 0, -1000.0), V(-3000.0, 0, -1000.0), V(-4500.0, 0, -1000.0)
SUNS.update(kuil_=((-0.46, 0.42, -0.78), 0.55, 0.0), jurang=((0.52, 0.50, 0.69), 0.25, 0.10), jurang_=((-0.52, 0.50, -0.69), 0.25, 0.10), mimpi=((-0.55, 0.50, 0.67), 0.95, 0.0), tebing=((0.45, 0.42, 0.78), 0.60, 0.0), tebing_=((-0.45, 0.42, -0.78), 0.60, 0.0), kebakar=((0.40, 0.40, -0.82), 0.85, 0.30), kuil6=((0.46, 0.42, 0.78), 0.55, 0.0))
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


def perut_(o, yaw, s):
    """Letak mulut perut Kerakusan di dunia (o = kaki, s = besar akhir)."""
    return o + s * (rot(yaw) @ V(0, 1.42 - 1.35, .82) + V(0, 1.35, 0))


def tanda(m, T, o, w=7):
    """Tetes keringat dan uap napas untuk tokoh yang kelelahan."""
    for j in range(3):
        z = (.8 * T + .33 * j) % 1
        m.ball(o + V(.45 * sin(2.1 * j), 2.6 + .5 * z, .45 * cos(2.1 * j)), .05 * (1 - z), PIJAR, w, n=6, m=4)


# ------------------------------------------------------------ gerbang kuil
def gerbang_kuil(m):
    torii(m, KL + V(0, 0, 21.0), 1.75)
    for i in range(16):                                                        # tangga batu turun ke dalam awan
        kotak(m, KL + V(0, -.45 - .55 * i, 25.2 + 1.15 * i), (9.0, .8, 1.3), CAT, KREM if i % 2 else ABU, garis=.04)
        if i % 4 == 1:
            for d in (-1, 1):
                lentera(m, KL + V(5.3 * d, -.1 - .55 * i, 25.2 + 1.15 * i), .95)
    for d in (-1, 1):
        tiang_batu(m, KL + V(6.5 * d, -40, 36), 6.5, 34, 5 + d, 2)
        umbul(m, KL + V(8.2 * d, 0, 19.0), .4, MERAH if d < 0 else NAVY, 8.0, 1.1, d)


# ------------------------------------------------------------ jembatan batu di atas jurang
LB, PB = 8.0, 46.0                                                             # setengah lebar dan setengah panjang jembatan


def jurang(m):
    bidang(m, JB + V(0, -46, 0), 330, AWAN)
    for d in (-1, 1):                                                          # tanah di kedua ujung
        q = np.random.default_rng(3 + d).random((3, 60))
        X_, Z_ = np.meshgrid(np.linspace(-150, 150, 41), np.linspace(PB - 1.5, PB + 110, 19))
        H = .9 * np.sin(.13 * X_ + d) * np.cos(.10 * Z_) * np.clip((np.abs(X_) - 9) / 12, 0, 1) * 3 + 9 * np.clip((np.abs(X_) - 24) / 70, 0, 1) ** 1.3 * 3
        p = np.stack((X_, H - .03, d * Z_), 2) + JB
        N = K_.normals(p)
        if N[5, 5][1] < 0:
            p, N = p[:, ::-1], K_.normals(p[:, ::-1])
        m.add(p, GUGUR, 0, N, p, False)
        w = np.stack((np.linspace(-150, 150, 41), np.interp(np.linspace(-150, 150, 41), X_[0], H[0]), 0 * X_[0] + d * (PB - 1.5)), 1) + JB
        t = np.linspace(0, 1, 7)[:, None, None]                                # tebing curam ke bawah
        r = w[None] * V(1, 1, 1) + t * V(0, -52, 0) + V(0, 0, -d) * (3.2 * np.sin(5 * t + .16 * w[None, :, :1]) + 1.6 * np.sin(.7 * w[None, :, :1] + 9 * t)) * (t > 0)
        N = K_.normals(r)
        if (N[3, 20] @ V(0, 0, -d)) < 0:
            r, N = r[:, ::-1], K_.normals(r[:, ::-1])
        m.add(r, CAT, BESI, N, None, False)
        for i in range(34):
            x = (9 + 60 * q[0, i] ** 1.3) * (-1) ** i
            z = d * (PB + 3 + 70 * q[1, i])
            y = float(np.interp(abs(x), [0, 24, 94], [0, 0, 27])) - .6
            if i % 3 == 0:
                pinus(m, JB + V(x, y, z), 9 + 6 * q[2, i], i)
            else:
                maple(m, JB + V(x, y, z), 8 + 6 * q[2, i], i)
        torii(m, JB + V(0, 0, d * (PB - 3.0)), 2.3)
        for e in (-1, 1):
            lentera(m, JB + V(10.2 * e, 0, d * (PB + 2)), 1.7)
    kotak(m, JB + V(0, -.72, 0), (2 * LB + 1.6, 1.4, 2 * PB), CAT, ABU, garis=.07)
    n = 46                                                                     # lantai batu bersusun
    for i in range(n):
        z = -PB + (i + .5) * 2 * PB / n
        for j in range(4):
            x = -LB + (j + .5) * LB / 2 + (.5 * (i % 2) - .25) * 1.2
            kotak(m, JB + V(x, .0, z), (LB / 2 - .10, .06, 2 * PB / n - .10), CAT, (KREM, GADING, KREM, KHEKI)[(3 * i + 5 * j) % 4], garis=.0)
    for d in (-1, 1):                                                          # pagar batu rendah berlentera
        kotak(m, JB + V((LB + .45) * d, .45, 0), (.55, .9, 2 * PB), CAT, KREM, garis=.05)
        for i in range(13):
            z = -PB + 4 + i * (2 * PB - 8) / 12
            kotak(m, JB + V((LB + .45) * d, .85, z), (.95, 1.7, .95), CAT, ABU, garis=.05)
            if i % 3 == 0:
                lentera(m, JB + V((LB + .45) * d, 1.7, z), .85)
            else:
                bola(m, JB + V((LB + .45) * d, 1.95, z), V(.42, .38, .42), CAT, garis=.04, v=MERAH, n=11, b=8)
    for z in (-30, -10, 10, 30):                                               # kaki jembatan dan lengkungnya
        kotak(m, JB + V(0, -26, z), (2 * LB - 1, 50, 5.0), CAT, BESI, garis=.10)
        kotak(m, JB + V(0, -3.0, z), (2 * LB + 2, 1.2, 6.4), CAT, ABU, garis=.07)
    for i in range(26):                                                        # pilar gunung di sekeliling jurang
        a = 2 * pi * (i + .4 * sin(7 * i)) / 26
        R = 62 + 34 * (.5 + .5 * sin(3.7 * i))
        if abs(sin(a)) < .45:
            continue
        tiang_batu(m, JB + V(R * sin(a), -48, R * cos(a)), 7 + 5 * (.5 + .5 * sin(2.3 * i)), 38 + 42 * (.5 + .5 * sin(5.1 * i)), i, 3)
    for d, z in ((-1, 14), (1, -20)):                                          # patung penjaga jembatan
        penjaga_batu(m, JB + V(46 * d, -46, z), -d * pi / 2, 9.0)


def penjaga_batu(m, c, yaw, s):
    """Patung pendekar raksasa yang bertumpu pada pedangnya."""
    R = rot(yaw)
    P = lambda x, y, z: c + s * (R @ V(x, y, z))
    putar(m, P(0, 0, 0), s * np.array([1.7, 1.6, 1.25, 1.15, 1.35, 1.25, .5, .02]), s * np.array([0, .2, 1.6, 3.2, 4.4, 5.2, 5.75, 5.8]), CAT, BESI, R, .75, .10, 17)
    bola(m, P(0, 6.35, .05), s * V(.62, .68, .62), CAT, R, .10, BESI, 17, 11)
    putar(m, P(0, 6.35, 0), s * np.array([1.05, .95, .5, .02]), s * np.array([.15, .28, .75, 1.0]), CAT, ARANG, R, 1, .10, 17)
    for d in (-1, 1):
        m.rod(P(1.25 * d, 5.0, 0), P(1.15 * d, 3.5, .9), .42 * s, CAT, BESI, 9)
        m.rod(P(1.15 * d, 3.5, .9), P(.12 * d, 3.5, 1.35), .34 * s, CAT, BESI, 9)
    m.rod(P(0, 4.4, 1.4), P(0, 0, 1.4), .20 * s, CAT, ABU, 9)
    kotak(m, P(0, 3.25, 1.4), s * V(1.0, .20, .30), CAT, EMAS, R, .08)


# ------------------------------------------------------------ rumah klan Ren, di dalam mimpi
def rumah_klan(m):
    bidang(m, MP, 200, GUGUR)
    for i, (x, z, a) in enumerate(((0, -17, 0), (-16, -9, .95), (16, -9, -.95), (-20, 7, 1.6), (20, 7, -1.6))):
        rumah_kertas(m, MP + V(x, 0, z), 11 if i == 0 else 8.5, 6.5, 4.2, rot(a))
    r = np.random.default_rng(9).random((4, 34))
    for i in range(34):
        a, R = 2 * pi * r[0, i], 27 + 46 * r[1, i]
        sakura(m, MP + V(R * sin(a), -.2, R * cos(a)), 8 + 5 * r[2, i], i)
    for x, z, h, b in ((-10.5, -14, 8.5, 1), (10.8, -14.5, 9.0, 2), (-13.5, 1.2, 7.5, 3), (13.4, 1.6, 8.0, 4)):
        sakura(m, MP + V(x, 0, z), h, 40 + b)
    for i in range(10):                                                        # lampion bergantung mengelilingi halaman
        a, b = 2 * pi * i / 10, 2 * pi * (i + 1) / 10
        p, q = MP + 12.6 * V(sin(a), 0, cos(a)) + V(0, 5.0, 0), MP + 12.6 * V(sin(b), 0, cos(b)) + V(0, 5.0, 0)
        if cos(a) > .75 or cos(b) > .75:
            continue
        m.rod(p - V(0, 5, 0), p, .12, CAT, COKELAT, 7)
        w = [lerp(p, q, u) - V(0, 1.5 * sin(pi * u), 0) for u in np.linspace(0, 1, 7)]
        for x, y in zip(w, w[1:]):
            m.rod(x, y, .035, CAT, ARANG, 5)
        for u in w[1:6:2]:
            lampion_(m, u - V(0, .55, 0), .95, True, MERAH if i % 2 else JINGGA)
    for i in range(9):                                                         # batu di sekeliling api
        a = 2 * pi * i / 9
        bola(m, MP + V(1.75 * sin(a), .16, 1.75 * cos(a)), V(.42, .30, .36), CAT, rot(a), .04, ABU, 11, 8)
    umbul(m, MP + V(-5.6, 0, -11.6), .3, MERAH, 8.5, 1.2, 1)
    umbul(m, MP + V(5.6, 0, -11.6), .9, MERAH, 8.5, 1.2, 2)


# ------------------------------------------------------------ tepi tebing dan hutan elf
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
    m.add(p, GUGUR, 0, N, p, False)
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


def dunia(m):
    kuil5(m)
    gerbang_kuil(m)
    jurang(m)
    rumah_klan(m)
    tebing_elf(m)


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


# ############################################################ babak 1: tidak ada yang percaya pada seekor goblin
NG = KL + V(0, 0, 14.0)                                                        # tempat Nib jatuh, tepat di dalam gerbang kuil
JATUH = 3.14


def _lewat(m, T, n=26):
    """Prajurit dan biksu yang terus berjalan tanpa berhenti."""
    r = np.random.default_rng(4).random((4, n))
    for i in range(n):
        d = 1 if i % 2 else -1
        x = (2.5 + 7.5 * r[0, i] ** 1.2) * (1 if (i // 2) % 2 else -1)
        z = 3 + (26 * r[1, i] + d * 1.75 * T) % 26 - 6
        o = KL + V(x, 0, z)
        if z > 18.6 and abs(x) > 3.4:
            continue
        if np.linalg.norm(o + V(0, 1.6, 0) - m.eye) < 2.6 or (abs(x) < 3.2 and T > 6.2 and z < 13):
            continue
        g = ("sam", "nin", "guru", "nin", "sam")[i % 5]
        main(m, T, g, o, 0 if d > 0 else pi, "Walk_Loop", 1.05 * T + i, 1.05, .02 if g != "guru" else 0, dict(toleh=.35 * np.sign(-x) * d * denyut(0, 1, ((z - 11) / 6)) if g == "guru" else 0))


TL6 = ((-1.9, 9.3), (0, 8.7), (1.9, 9.3))


def pintu6_(m, T):
    """Nib jatuh di pintu kuil, dan semua orang berjalan melewatinya."""
    langit_(m, T, 5, KL + V(0, 5, 10), .0)
    awan_(m, T, 22, 34, 80, -13)
    batu5(m, T, BT5 + V(0, .85, 0), 1.0, .6, .25 * (.5 + .5 * sin(3 * T)), .6)
    _lewat(m, T)
    w = ease(JATUH - .28, JATUH + .12, T)
    z = 25.2 - 3.55 * min(T, JATUH) - .8 * ease(JATUH - .2, JATUH + .3, T)
    h = campur(cuplik("Sprint_Loop", .80 * T), cuplik("Fixing_Kneeling", .95 + .15 * sin(1.7 * T)), w) if w < 1 else cuplik("Fixing_Kneeling", .95 + .15 * sin(1.7 * T))
    raih = ease(4.35, 4.8, T) * (1 - ease(6.9, 7.3, T))
    goyang = .16 * sin(5.2 * T) * (1 - w)

    def v_(v):
        v = v.copy()
        v[0] += goyang
        if w > .3:
            v[12:15] = lerp(v[12:15], V(-.45, .12, .85), w)
            v[15:18] = lerp(v[15:18], lerp(V(.45, .12, .85), V(.95, 1.95, .75), raih), w)
        return v
    _nib(m, T, KL + V(goyang, .30 * abs(sin(pi * ease(JATUH - .3, JATUH + .3, T))) * 0, z), pi, h, 0, dict(tunduk=.35 * w - .55 * raih - .05 - .5 * ease(7.0, 7.6, T), toleh=.45 * sin(2.2 * T) * raih, buka=.55 * abs(sin(5 * T)) * (1 - w) + .35 * raih, sedih=.7, mata=1.35, telinga=.3 + .3 * raih), v=v_)
    for i, (x, zz) in enumerate(TL6):                                          # hanya tiga orang yang berhenti
        t = min(T, 7.50 + .12 * i)
        o = KL + V(x * (1 + .0 * i), 0, zz - 2.05 * (7.50 + .12 * i - t))
        jalan = 1 - ease(7.40 + .12 * i, 7.75 + .12 * i, T)
        if T < 5.2:
            continue
        a = campur(cuplik("Idle_Loop", T + i), cuplik("Walk_Loop", 1.1 * T + .4 * i), jalan)
        vv, rig = pose(a)
        sosok(m, T, TIGA_[i], o, 0, vv, 1.05, 0, 0, (.02, .02, 1.0)[i], dict(_rig=rig, tunduk=.22 * (1 - jalan), marah=.2, mata=1.05, senyum=-.1))


@di_efek
def e_pintu6_(T, eye):
    return X.debu_(NG + V(0, 0, -.6), T - JATUH, 1.0, T, 1)


def bertiga6_(m, T):
    """Ren. Kaito. Dan Lin."""
    langit_(m, T, 5, KL + V(0, 4, 8), .02)
    awan_(m, T, 22, 34, 80, -13)
    batu5(m, T, BT5 + V(0, .85, 0), 1.0, .6, .2, .6)
    for i, t0 in enumerate((9.25, 10.25, 11.55)):
        u = ease(t0 - .1, t0 + .35, T)
        o = KL + V(TL6[i][0], 0, TL6[i][1])
        main(m, T, TIGA_[i], o, (.12, 0, -.12)[i], "Idle_Loop", T + i, 1.05, (.02 + .98 * u, .02 + .98 * u, 1.0)[i], dict(tunduk=.16 - .10 * u, marah=.25 + .35 * u, mata=1.0, senyum=-.15, **(dict(sihir=u) if i == 2 else dict(sinar=.9 * denyut(t0, t0 + 1.1, T)))))
    if 11.5 < T:                                                               # daun dan bara mengikuti nama mereka
        for d in (0, 1):
            m.ball(KL + V(1.9 + .9 * sin(5 * T + pi * d), 2.0 + .4 * sin(3 * T), 9.3 + .9 * cos(5 * T + pi * d)), .13, PIJAR if d else CAT, 7 if d else NAVY, n=11, m=8)


def gasp6_(m, T):
    """Tujuh dosa, kata Nib terengah."""
    langit_(m, T, 5, NG + V(0, 3, 0), .02)
    awan_(m, T, 22, 34, 80, -13)
    b = bicara(T) if 12.3 < T < 13.42 or 14.25 < T < 17.6 else 0
    engah = .5 + .5 * sin(7.5 * T)
    o = NG + V(0, 0, -.55)

    def v_(v):
        v = v.copy()
        v[1] += .05 * engah
        v[12:15] = V(-.55, 1.15 + .05 * engah, .55)
        v[15:18] = lerp(V(.40, 1.0, .62), V(.75, 1.75, .95), .5 + .5 * sin(3.2 * T)) if T > 14.2 else V(.40, 1.0, .62)
        return v
    _nib(m, T, o, pi, "Fixing_Kneeling", 1.9 + .2 * sin(T), dict(tunduk=-.42 + .05 * engah, buka=max(b, .30 * engah * (b == 0)), sedih=.85, mata=1.35 + .12 * (T > 16.4), telinga=.25, toleh=.18 * sin(1.9 * T)), v=v_)
    main(m, T, "lin", NG + V(1.75, 0, -.35), -1.75, "Fixing_Kneeling", 1.6 + .1 * sin(T), 1.05, 0, dict(tunduk=.12, sedih=.45, marah=0, mata=1.1, senyum=-.2))
    main(m, T, "ren", NG + V(-2.2, 0, -3.1), .45, "Idle_Loop", T, 1.05, .02, dict(tunduk=.26, marah=.5, mata=1.0 + .15 * (T > 15), senyum=-.4))
    main(m, T, "kaito", NG + V(1.9, 0, -3.4), -.35, "Idle_FoldArms_Loop", T, 1.05, 0, dict(tunduk=.22, marah=.45, mata=.95, senyum=-.35))
    if T > 14.7:                                                               # bayangan bangsa-bangsa yang akan musnah
        for i, n in enumerate(("elf", "dwarf", "valkyrie", "serigala")):
            a = 2 * pi * i / 4 + .55 * T
            w = ease(14.8 + .14 * i, 15.2 + .14 * i, T) * (1 - ease(16.6 + .1 * i, 17.05 + .1 * i, T))
            if w > .03:
                q = NG + V(1.45 * sin(a), 3.0 + .15 * sin(2 * T + i), -.5 + 1.45 * cos(a))
                m.ball(q, .30 * w, PIJAR, (5, 3, 7, 4)[i], n=13, m=9)
                cincin(m, q, .46 * w, .03 * w, tilt(pi / 2) @ rot(T), (5, 3, 7, 4)[i], 25)


def guru6_(m, T):
    """Biksu tua menaruh tangannya di atas segel."""
    langit_(m, T, 5, BT5 + V(0, 4, 3), .03)
    awan_(m, T, 22, 34, 80, -13)
    u = ease(18.75, 19.4, T)
    c = BT5 + V(0, .85, 0)
    k = (1 - ease(19.4, 20.1, T)) * (.55 + .45 * sin(5 * T))
    batu5(m, T, c, 1.0, 1.0, k, .4 + .6 * u)
    b = bicara(T) if 20.1 < T < 21.15 or 21.6 < T < 23.45 else 0
    o, yaw = BT5 + V(2.05, .9, 2.75), -.10
    v, rig = pose(cuplik("Idle_Loop", .8 * T))
    v = v.copy()
    v = tangan_ke(v, o, yaw, 1.0, lerp(o + V(-.55, 1.3, .3), c + V(1.02, 2.45, 1.92), u), False)
    v[15:18] = V(.62, 1.55, .72)
    v[18:21] = V(.02, 1, .05)
    rig = dict(rig, siku={-1: V(-.5, -.7, .3), 1: V(.8, -.6, -.2)})
    sosok(m, T, "guru", o, yaw, v, 1.0, 0, 0, 1.0, dict(_rig=rig, toleh=-.75 * (1 - ease(19.9, 20.4, T)), tunduk=.06, buka=b, mata=.8, senyum=-.05, marah=.15))
    if 19.25 < T < 21.5:
        for j in range(3):
            t = (T - 19.35 - .28 * j) / 1.1
            if 0 < t < 1:
                cincin(m, c + V(0, 3.1, 1.9), 1.3 + 2.6 * t, .06 * (1 - t), tilt(pi / 2 - .10), 3, 49)
    ang = .22 * denyut(23.0, 24.2, T)
    for i, (x, z) in enumerate(((-2.4, 7.4), (-.2, 8.2), (2.4, 7.6))):
        q = BT5 + V(x, 0, z)
        if np.linalg.norm(q + V(0, 1.8, 0) - m.eye) > 1.7:
            main(m, T, TIGA_[i], q, pi + (.18, 0, -.2)[i], "Idle_Loop", T + i, 1.05, (.02, .02, 1.0)[i], dict(tunduk=.05 + ang, marah=.3))
    _nib(m, T, BT5 + V(1.05, 0, 7.2), pi, "Idle_Loop", T, dict(tunduk=-.2, telinga=.45, sedih=.3))


@di_efek
def e_guru6_(T, eye):
    return X.cincin_suar(BT5 + V(0, 3.95, 2.1), T - 19.36, 3.6, X.EMAS_, .7, .05)


# ############################################################ babak 2: jembatan
DIAM6 = 26.42


def _jalan6(T):
    t = min(T, DIAM6)
    return JB + V(0, 0, 64.0 - 2.35 * (t - 23.7))


def jalan6_(m, T):
    """Dua hari kemudian, burung-burung berhenti bernyanyi."""
    langit_(m, T, 3, _jalan6(T) + V(0, 3, 0), .02)
    c = _jalan6(T)
    j = 1 - ease(DIAM6 - .1, DIAM6 + .25, T)
    for i, (x, z) in enumerate(((-1.75, .2), (1.7, .7), (0, -.5))):
        a = campur(cuplik("Idle_Loop", T + i), cuplik("Walk_Loop", 1.15 * T + .45 * i), j)
        v, rig = pose(a)
        sosok(m, T, TIGA_[i], c + V(x, 0, z), pi, v, 1.05, 0, 0, (.02, .02, 1.0)[i], dict(_rig=rig, toleh=.5 * denyut(25.7, 27.2, T) * (-1) ** i, marah=.2 + .3 * (1 - j), mata=1.0 + .15 * (1 - j), senyum=.05 * j - .2 * (1 - j)))
    k = ease(26.6, 27.0, T)
    a = campur(cuplik("Idle_Loop", T), cuplik("Walk_Loop", 1.7 * T), j)
    _nib(m, T, c + V(.55 - 1.3 * k, 0, 1.9 - .3 * k), pi, a, 0, dict(telinga=.3 + .4 * j, sedih=.3 + .4 * k, mata=1.2 + .2 * k, toleh=.4 * sin(2.4 * T)))
    r = np.random.default_rng(6).random((4, 18))
    for i in range(18):                                                        # burung bertengger lalu serentak terbang pergi
        p = c * V(1, 0, 0) + V(0, 0, JB[2]) + V((5.5 + 9 * r[0, i]) * (-1) ** i, 4.2 + 3.4 * r[1, i], 50 + 9 * r[2, i])
        t = T - 25.62 - .30 * r[3, i]
        if t < 0:
            burung(m, p, V(-.4 * (-1) ** i, 0, 1), 0.0 + .15 * sin(8 * T + i), .85, (KERTAS, KUNING, TOSCA)[i % 3], i)
        else:
            burung(m, p + V((-1) ** i * 6.5 * t, 5.5 * t + 1.5 * t * t, 3.0 * t), unit(V((-1) ** i, .6, .4)), T, .85, (KERTAS, KUNING, TOSCA)[i % 3], i)
    daun_(m, T, c + V(0, 0, -4), 10, 34)


SIN6 = ((-3.5, HAWA, 1.12), (0, MALAS, 1.12), (3.9, RAKUS, 1.45))
SEBUT6 = (29.95, 30.98, 32.12)


def _tiga_dosa(m, T, z=-6.0, r=(None, None, None), diam=1.0):
    for i, (x, j, s) in enumerate(SIN6):
        dosa5(m, T, j, JB + V(x, 0, z + (.5 if i == 1 else 0)), (.12, 0, -.12)[i], s, r[i])


def tigadosa6_(m, T):
    """Tiga orang asing berdiri di jembatan."""
    langit_(m, T, 3, JB + V(0, 4, -4), .03)
    awan_(m, T, 24, 40, 90, -24, .35, JB)
    n = [ease(q, q + .25, T) for q in SEBUT6]
    _tiga_dosa(m, T, -6.0, (dict(mata=.30 + .5 * n[0], senyum=.2 + .6 * n[0], tunduk=.18 - .18 * n[0]), dict(mata=.08 + .30 * n[1], buka=.9 * denyut(31.1, 32.0, T), tunduk=.22 - .3 * denyut(31.0, 32.1, T)), dict(mata=.3 + .5 * n[2], senyum=.9, perut=.1 + 1.3 * denyut(32.1, 33.5, T), tunduk=.15 - .1 * n[2])))
    c = _jalan6(99)
    for i, (x, z) in enumerate(((-1.75, .2), (1.7, .7), (0, -.5))):
        if np.linalg.norm(c + V(x, 1.6, z) - m.eye) > 2.2:
            main(m, T, TIGA_[i], c + V(x, 0, z), pi, "Idle_Loop", T + i, 1.05, (.02, .02, 1.0)[i])
    daun_(m, T, JB + V(0, 0, 2), 11, 50)
    for i, (x, j, s) in enumerate(SIN6):                                       # nama mereka bergaung
        t = T - SEBUT6[i]
        if 0 < t < .9:
            cincin(m, JB + V(x, .15, -6), 1 + 5.5 * t, .10 * (1 - t / .9), eye3, SINAR[j], 57)


@di_efek
def e_tigadosa6_(T, eye):
    d = []
    for i, (x, j, s) in enumerate(SIN6):
        d += X.dinding_kejut(JB + V(x, .1, -6), T - SEBUT6[i], (X.MAWAR_, X.ES_, X.API_)[i], 3.6, 1.1, .6, i)
    return d


SIAP6 = ((-3.4, 6.4), (0, 6.9), (3.4, 6.4))


def hadap6_(m, T):
    """Tiga lawan tiga. Adil sekali."""
    langit_(m, T, 3, JB + V(0, 4, 0), .03)
    awan_(m, T, 24, 40, 90, -24, .35, JB)
    b = bicara(T) if T < 34.85 or 36.05 < T < 36.95 else 0
    _tiga_dosa(m, T, -6.0, (dict(mata=.72, senyum=.75, buka=.8 * b, toleh=.10 * sin(1.2 * T), tunduk=.03), None, dict(perut=.3 + .3 * sin(3 * T), senyum=.9)))
    u = ease(34.6, 35.3, T)
    for i, (x, z) in enumerate(SIAP6):
        main(m, T, TIGA_[i], JB + V(x, 0, z), pi, "Sword_Idle", T + .6 * i, 1.05, (max(.02, u), max(.02, u), 1.0)[i], dict(marah=.65, mata=1.0, senyum=-.4, **(dict(sihir=u) if i == 2 else {})))
    _nib(m, T, JB + V(1.7, 0, 10.4), pi, "Idle_Loop", T, dict(sedih=.7, telinga=.2))
    daun_(m, T, JB, 11, 50)


hadap7_ = hadap6_


# ---- mereka menyerbu serentak
LAMBAT.update(serbu6_=((36.9, 1), (37.86, 1), (37.94, .22), (38.62, .22), (38.72, 1), (41, 1)))
S1, S2a, S2b, S2c = 38.02, 39.02, 39.34, 39.12                                # detik cerita: tiga hantaman serentak; tiga balasan


@lru_cache(None)
def _serbu6():
    ren = aktor("ren", [(36.6, "Sprint_Loop", 0, 1.15), (S1 - .45, "Sword_Attack_RM", 0, 1.0), (S1 + .42, "Sword_Regular_A", 0, 1.0), (S2a, "Hit_Knockback_RM", 0, .8), (S2a + .66, "Sword_Idle", 0, 1)],
                [(36.6, -3.4, 7.4, pi), (S1 - .1, -3.4, -.6, pi), (S1 + .2, -3.4, -1.0, pi), (S2a, -3.4, -1.9, pi), (S2a + .5, -3.4, 2.4, pi), (41, -3.4, 2.9, pi)], [(36.6, 0), (S2a, 0), (S2a + .22, .75), (S2a + .5, 0), (41, 0)])
    hawa = aktor("dosa4", [(36.6, "Walk_Formal_Loop", 0, 1), (S1 - .5, "Idle_Shield_Loop", 0, 1), (S2a - .34, "Spell_Simple_Shoot", 0, 1), (S2a + .4, "Idle_Loop", 0, 1)],
                 [(36.6, -3.4, -5.6, 0), (S1, -3.4, -3.6, 0), (S1 + .3, -3.4, -4.4, 0), (S2a, -3.4, -4.7, 0), (41, -3.4, -4.4, 0)], None, TINGGI[HAWA] * 1.12)
    kaito = aktor("kaito", [(36.6, "Sprint_Loop", .2, 1.4), (37.25, "NinjaJump_Start", .1, 1.2), (S1 - .45, "Sword_Attack_RM", 0, 1.0), (S1 + .45, "Sword_Regular_B", 0, 1.0), (S2b, "Hit_Knockback_RM", 0, .8), (S2b + .66, "Crouch_Idle_Loop", 0, 1)],
                  [(36.6, 0, 7.6, pi), (37.3, 0, 2.2, pi), (S1, 0, -2.6, pi), (S1 + .4, .5, -3.0, pi - .2), (S2b, .4, -3.2, pi), (S2b + .55, .8, 3.6, pi), (41, .9, 4.0, pi)], [(36.6, 0), (37.25, 0), (37.62, 2.5), (S1, 1.0), (S1 + .28, 0), (S2b, 0), (S2b + .25, 1.0), (S2b + .55, 0), (41, 0)])
    malas = aktor("dosa6", [(36.6, "Idle_Loop", 0, .6), (S2b - .24, "Punch_Cross", 0, 1.0), (S2b + .5, "Idle_Loop", 0, .6)],
                  [(36.6, 0, -5.5, 0), (S1 - .15, 0, -5.2, 0), (S1 + .1, -.7, -5.5, .2), (S2b, 0, -4.9, 0), (41, 0, -5.0, 0)], [(36.6, .55), (S1, .75), (41, .55)], TINGGI[MALAS] * 1.12, .25)
    lin = aktor("lin", [(36.6, "Sprint_Loop", .35, 1.15), (S1 - .30, "TreeChopping_Loop", .80, 1.0), (S1 + .35, "Sword_Regular_C", .15, 1.1), (S2c - .02, "Hit_Knockback_RM", 0, .8), (S2c + .64, "Sword_Block", .1, .6)],
                [(36.6, 3.4, 7.2, pi), (S1 - .1, 3.4, -1.9, pi), (S1 + .3, 3.4, -1.7, pi), (S2c, 3.4, -2.2, pi), (S2c + .5, 3.4, 3.0, pi), (41, 3.4, 3.5, pi)], [(36.6, 0), (S2c, 0), (S2c + .22, .8), (S2c + .5, 0), (41, 0)])
    rakus = aktor("dosa5", [(36.6, "Zombie_Walk_Fwd_Loop", 0, 1.4), (S1 - .1, "Hit_Chest", 0, .8), (S2c - .26, "Melee_Hook", 0, 1.0), (S2c + .3, "Punch_Enter", .5, .4)],
                  [(36.6, 3.4, -6.4, 0), (S1, 3.4, -5.0, 0), (S1 + .25, 3.4, -5.3, 0), (S2c, 3.4, -4.5, 0), (41, 3.4, -4.4, 0)], None, TINGGI[RAKUS] * 1.45)
    return ren, hawa, kaito, malas, lin, rakus


def serbu6_(m, T):
    """Tiga pasang petarung bertabrakan."""
    k = max(0, 1 - 7 * min(abs(T - q) for q in (S1, S2a, S2b, S2c)))
    langit_(m, T, 3, JB + V(0, 3, -2), .03 + .30 * k)
    awan_(m, T, 24, 40, 90, -24, .35, JB)
    ren, hawa, kaito, malas, lin, rakus = _serbu6()
    gigit = dict(marah=.95, buka=.55, mata=1.05, senyum=-.5)
    ren.gambar(m, T, JB, 1.0, gigit)
    kaito.gambar(m, T, JB, 1.0, gigit)
    lin.gambar(m, T, JB, 1.0, dict(gigit, sihir=1.0))
    hawa.gambar(m, T, JB, 0, dict(senyum=.8, mata=.8, buka=0))
    malas.gambar(m, T, JB, 0, dict(mata=.22, senyum=0, tunduk=.1))
    rakus.gambar(m, T, JB, 0, dict(perut=.2 + .8 * denyut(S1 - .1, S1 + .5, T), senyum=.9, mata=.8, buka=.6 * denyut(S2c - .3, S2c + .4, T)))
    tebas6(m, T, JB, ren, S1, 0, 1.6)
    tebas6(m, T, JB, ren, S1 + .65, 0, 1.6)
    tebas6(m, T, JB, kaito, S1, 4, 1.5)
    tebas6(m, T, JB, lin, S1, 7, 1.9)
    tebas6(m, T, JB, lin, S1 + .82, 7, 1.9)
    t = T - S1
    if -.1 < t < 1.2:                                                          # perisai kelopak Hawa Nafsu
        w = ease(-.1, .02, t) * (1 - ease(.5, .9, t))
        p = JB + hawa.letak(S1)[:3] + V(0, 1.9, 1.25)
        for r_ in (1.25, .85, .45):
            cincin(m, p, r_ * w, .05, tilt(pi / 2), 1, 41)
        for i in range(12):
            a = 2 * pi * i / 12 + 2 * T
            q = p + 1.05 * w * V(sin(a), cos(a), 0)
            tanduk(m, q, unit(V(sin(a), cos(a), .3)), V(0, 0, 0), .5 * w + .01, .12, MERAHMUDA, 4, 5, .01)
    for q, a, w in ((S1, ren, 0), (S1, kaito, 4), (S1, lin, 7), (S2a, ren, 1), (S2b, kaito, 7), (S2c, lin, 0)):
        t = T - q
        if 0 < t < 1.0:
            percik(m, JB + a.letak(q)[:3] + V(0, 2.0, -1.4), t, 44, 9, int(10 * q) % 7, w, .8, .075, 8)
    daun_(m, T, JB, 11, 40, .3)


@di_efek
def e_serbu6_(T, eye):
    ren, hawa, kaito, malas, lin, rakus = _serbu6()
    d = []
    for i, (r, w) in enumerate(((ren, X.API_), (kaito, X.ES_), (lin, X.EMAS_))):
        c = JB + r.letak(S1)[:3] * V(1, 0, 1) + V(0, 0, -1.6)
        d += X.pukulan(c + V(0, 2.0, 0), T - S1, 2.3, w, 0, 50, benih=i, kilat=.5, laju=1.2) + X.dinding_kejut(c + V(0, .08, 0), T - S1, w, 5.0, 1.5, .6, i) + X.tanah_retak(c + V(0, .05, 0), T - S1, w, 2.4, 2.0, i)
    for i, (r, q, w) in enumerate(((ren, S2a, X.MAWAR_), (kaito, S2b, X.BAJA_), (lin, S2c, X.API_))):
        c = JB + r.letak(q)[:3] * V(1, 0, 1) + V(0, 0, -.9)
        d += X.pukulan(c + V(0, 2.0, 0), T - q, 2.0, w, 0, 44, arah=(0, .4, 1), benih=7 + i, kilat=.5, laju=1.2) + X.debu_(JB + r.letak(q + .55)[:3] * V(1, 0, 1), T - q - .5, 1.6, T, i)
    return d


# ############################################################ babak 3: tiga jebakan
RSENT, SENTUH = JB + V(-3.0, 0, 1.0), 41.86


def sentuh6_(m, T):
    """Ujung jari Hawa Nafsu menyentuh dahi Ren."""
    langit_(m, T, 3, RSENT + V(0, 3, -1), .04)
    awan_(m, T, 24, 40, 90, -24, .35, JB)
    u = ease(40.85, SENTUH, T)
    w = ease(SENTUH, SENTUH + .5, T)
    a = campur(cuplik("Sword_Idle", T), cuplik("Idle_Loop", .6 * T), w)
    v, rig = pose(a)
    rig = dict(rig, H=rig["H"] @ tilt(-.18 * w))
    sosok(m, T, "ren", RSENT, pi, v, 1.05, 0, 0, max(.02, 1 - 1.1 * w), dict(_rig=rig, marah=.7 * (1 - w), mata=1.0 + .25 * denyut(41.6, 42.3, T) - .35 * ease(42.2, 42.8, T), senyum=-.4 * (1 - w) + .25 * w, sinar=.0))
    o = RSENT + V(0, 0, lerp(-4.2, -1.75, u))
    v, rig = pose(cuplik("Idle_Loop", .7 * T))
    v = v.copy()
    f = RSENT + V(.0, 3.20, -.62)                                              # dahi Ren
    s = TINGGI[HAWA] * 1.12
    v = tangan_ke(v, o, 0, s, lerp(o + V(-.5, 1.7, .9), f, ease(41.25, SENTUH, T)) - 1.1 * s * V(0, 0, 0), True)
    rig = dict(rig, siku={-1: V(-.6, -.8, -.2), 1: V(.9, -.5, 0)})
    sosok(m, T, "dosa4", o + V(0, .10 * sin(2 * T), 0), 0, v, s, 0, 0, 0, dict(_rig=rig, senyum=.75, mata=.75, tunduk=.05))
    r = np.random.default_rng(3).random((4, 60))
    for i in range(60):                                                        # kelopak merah muda berpusar
        z = (.35 * (T - 40.8) + r[0, i]) % 1
        b = 2 * pi * (r[1, i] + .5 * z)
        p = RSENT + V((1.6 + 2.2 * r[2, i]) * sin(b), .3 + 4.2 * z, -.6 + (1.6 + 2.2 * r[2, i]) * cos(b))
        if np.linalg.norm(p - m.eye) > 1.2:
            segi(m, p + .09 * np.array([[-1, -.6, 0], [1, -.6, 0], [.8, .7, 0], [-.8, .7, 0]]) @ (rot(5 * z + i) @ tilt(6 * z + i)).T, CAT, MERAHMUDA)
    for j in range(4):
        t = (T - SENTUH - .16 * j) / .9
        if 0 < t < 1:
            cincin(m, f, .15 + 3.4 * t, .07 * (1 - t), np.column_stack((V(0, 0, 1), V(1, 0, 0), V(0, 1, 0))), 1 if j % 2 else 7, 57)


@di_efek
def e_sentuh6_(T, eye):
    f = RSENT + V(0, 3.2, -.62)
    return X.cincin_suar(f, T - SENTUH, 2.2, X.MAWAR_, .8, .05) + X.cincin_suar(f, T - SENTUH - .18, 4.2, X.MAWAR_, .9, .04) + X.tersedot(f, T, 2.4, X.MAWAR_, 30, .8, kuat=.7 * ease(41, 41.6, T))


# ---- mimpi yang hangat
def _klan(m, T, tawa=1.0, tatap=None):
    """Seluruh klan duduk dan berdiri mengitari api, tertawa."""
    r = np.random.default_rng(12).random((4, 20))
    for i in range(15):
        a = pi + (i - 7) * .275
        R = 4.3 if i % 2 else 6.0
        o = MP + V(R * sin(a), 0, R * cos(a))
        if np.linalg.norm(o + V(0, 1.5, 0) - m.eye) < 1.8:
            continue
        yaw = ke(V(R * sin(a), 0, R * cos(a)), V(0, 0, 0)) if tatap is None else ke(o, tatap)
        g = f"klan{i % 6}"
        t = abs(sin(5.5 * T + 2 * i)) * tawa
        rr = dict(senyum=.95 if tawa else .35, tawa=.8 * tawa, buka=.35 * t, mata=.85, marah=0, tali=0, tunduk=-.10 * t - .1 * (R < 5))
        if R < 5:
            v, rig = pose(cuplik("Sitting_Idle_Loop", T + i))
            sosok(m, T, g, o + V(0, -.42, 0), yaw, v, .98, 0, 0, 0, dict(_rig=rig, **rr))
            kotak(m, o + rot(yaw) @ V(0, .22, -.25), (.95, .5, .7), CAT, COKELAT, rot(yaw), .03)
        else:
            main(m, T, g, o, yaw, ("Idle_Talking_Loop", "Dance_Loop", "Idle_Loop")[i % 3] if tawa else "Idle_Loop", T + 1.3 * i, 1.02, 0, rr)


def _petal(m, T, c, n=60, beku=None):
    daun_gugur(m, T if beku is None else beku, c, 10, n, MERAHMUDA, .13, 8.5, 77)
    daun_gugur(m, (T if beku is None else beku) + 2, c, 10, n // 2, KERTAS, .11, 8.5, 78)


RM, AY = MP + V(0, 0, 8.3), MP + V(.35, 0, 5.5)


def _ayah(T, k=1.0):
    """Berdiri tegak dengan tangan terbuka."""
    return napas(_ubah("tegak", kiri=lerp(V(-.52, 1.0, .1), V(-1.12, 1.72, .50), k), kanan=lerp(V(.52, 1.0, .1), V(1.12, 1.72, .50), k)), T, .8, 2)


def mimpi6_(m, T):
    """Ia pulang. Ayahnya, seluruh klannya, hidup, tertawa mengitari api."""
    langit_(m, T, 1, MP + V(0, 2.5, 0), .30)
    api_unggun(m, T, MP, 1.55, 1)
    _klan(m, T)
    for i in range(3):                                                         # anak-anak berkejaran
        a = 1.15 * T + .55 * i
        o = MP + V(8.6 * sin(a), 0, 8.0 * cos(a) - 1.0)
        if cos(a) < .55 and np.linalg.norm(o + V(0, 1, 0) - m.eye) > 2.5:
            main(m, T, f"klan{(2 * i + 1) % 6}", o, a + pi / 2, "Sprint_Loop", 1.1 * T + .2 * i, .62, 0, dict(senyum=1, tawa=.8, tali=0, marah=0, buka=.3))
    u = ease(43.9, 45.0, T)
    k = ease(44.4, 45.2, T)
    jalan = 1 - ease(44.6, 45.0, T)
    v, rig = pose(cuplik("Walk_Loop", T))
    sosok(m, T, "ayah", lerp(MP + V(.3, 0, 2.6), AY, u), 0, v if jalan > .5 else _ayah(T, k), 1.12, 0, 0, 0, dict(**(dict(_rig=rig) if jalan > .5 else {}), senyum=.8, marah=0, mata=.85, tali=0, buka=.15 * abs(sin(4 * T)) * (T > 45), tunduk=.08))
    h = ease(43.4, 45.6, T)
    sosok(m, T, "ren", RM, pi, napas(_ubah("tegak", kiri=(-.52, 1.0, .12), kanan=(.52, 1.0, .12)), T, .8), 1.05, 0, 0, 0, dict(marah=0, mata=1.15 - .15 * h, senyum=-.1 + .85 * h, sedih=.5 * (1 - .4 * h), tunduk=-.08))
    if T > 46.0:                                                               # air mata bahagia
        for d in (-1, 1):
            z = (.5 * T + .3 * d) % 1
            m.ball(RM + 1.05 * V(-.17 * d, 2.72 - .34 * z, -.50), .045, PIJAR, 4, n=7, m=5)
    _petal(m, T, MP + V(0, 0, 4))


# ---- di samping Kemalasan, waktu hampir berhenti
SM = JB + V(0, 0, -6.0)                                                        # tempat Kemalasan
KENA6 = 57.02                                                                  # detik jentikan
LAMBAT_T = 52.0


def _kaito_lambat(T):
    """Letak z Kaito: melesat zig-zag, lalu nyaris berhenti begitu masuk ke dekat Kemalasan."""
    if T < LAMBAT_T:
        u = np.clip((T - 49.9) / (LAMBAT_T - 49.9), 0, 1)
        return V(3.4 * sin(3 * pi * u) * (1 - u) ** .6, 0, lerp(24.0, 1.6, u ** 1.15))
    return V(0, 0, 1.6 - .62 * (T - LAMBAT_T))


def _malas_diam(m, T, r=None, u=0.0, s=1.12):
    """Kemalasan melayang mengantuk; u = jari terangkat untuk menjentik."""
    v = lerp(KHAS[MALAS], _ubah("tegak", pinggul=(0, 1.0, 0), condong=(.05, .10), kiri=(-.42, .70, .45), kanan=(.30, 1.95, 1.12)), u)
    dosa5(m, T, MALAS, SM, 0, s, dict(dict(mata=.22, tunduk=.10 + .06 * sin(1.1 * T)), **(r or {})), v=v)


def _gelang_waktu(m, T, kuat=1.0):
    for j in range(5):                                                         # gelang waktu yang merambat pelan
        z = (.16 * (T - 51) + .2 * j) % 1
        cincin(m, SM + V(0, .12, 0), 1.5 + 8.5 * z, .055 * kuat * sin(pi * z), eye3, 4 if j % 2 else 7, 73)
    for j in range(12):                                                        # angka jam yang melayang
        a = 2 * pi * j / 12 + .05 * T
        p = SM + V(6.4 * sin(a), .4 + .15 * sin(T + j), 6.4 * cos(a))
        if np.linalg.norm(p - m.eye) > 1.2:
            m.rod(p, p + V(0, .55 if j % 3 == 0 else .3, 0), .05 * kuat, PIJAR, 4, 6)


def lambat1_(m, T):
    """Kaito, orang tercepat yang masih hidup."""
    langit_(m, T, 3, JB + V(0, 3, 0), .03)
    awan_(m, T, 24, 40, 90, -24, .35, JB)
    _malas_diam(m, T, dict(buka=.9 * denyut(50.4, 51.8, T)))
    _gelang_waktu(m, T, ease(51.2, 52.2, T))
    for i in range(6, -1, -1):                                                 # bayangan cepatnya
        q = JB + _kaito_lambat(T - .035 * i)
        if i == 0:
            main(m, T, "kaito", q, pi, "Sprint_Loop", 1.9 * T, 1.05, 1.0, dict(marah=.8, mata=1.0, senyum=-.4, sinar=.6))
        elif T > 50.0:
            for h, w in ((.7, 4), (1.6, 7), (2.7, 4)):
                a, b = JB + _kaito_lambat(T - .035 * i) + V(0, h, 0), JB + _kaito_lambat(T - .035 * (i + 1)) + V(0, h, 0)
                m.rod(a, b, .085 * (1 - i / 7), PIJAR, w, 6)
    daun_(m, T, JB, 11, 50, .3)


@di_efek
def e_lambat1_(T, eye):
    d = []
    for i in range(12):
        t0 = 49.95 + .16 * i
        d += X.debu_(JB + _kaito_lambat(t0), T - t0, 1.1, T, i, n=10)
    return d


def _pose_tebas(t):
    v, rig = pose(cuplik("Sword_Attack_RM", t))
    return v, rig


KLAMBAT = JB + V(0, .0, -2.75)


def lambat2_(m, T):
    """Sehelai daun butuh satu jam untuk jatuh. Begitu juga pedangnya."""
    k = T >= KENA6
    langit_(m, T, 3, SM + V(0, 3, 2), .04 + .4 * max(0, 1 - 7 * abs(T - KENA6)))
    awan_(m, 53 + .05 * (T - 53), 24, 40, 90, -24, .35, JB)
    _gelang_waktu(m, T, 1.0 if not k else max(0, 1 - 3 * (T - KENA6)))
    u = ease(56.35, KENA6 - .12, T)
    _malas_diam(m, T, dict(mata=.22 + .25 * ease(55.9, 56.4, T) * (T < 57.8), buka=.9 * denyut(53.3, 54.7, T)), u * (1 - ease(57.6, 58.4, T)))
    if not k:                                                                  # terayun nyaris tidak bergerak
        t = .30 + .034 * (T - 53)
        v, rig = _pose_tebas(t)
        o = KLAMBAT + V(0, .85 - .03 * (T - 53), .55 - .16 * (T - 53))
        sosok(m, T, "kaito", o, pi, v, 1.05, 0, 0, 1.0, dict(_rig=rig, marah=.95, mata=1.05, buka=.55, senyum=-.5, sinar=.4, lirik=(.5 * sin(1.3 * T), 0)), (0, .1, -1.0))
    else:
        t = T - KENA6                                                          # terlempar menembus lentera batu
        w = min(1, t / .62)
        z = lerp(-2.3, 17.0, 1 - (1 - w) ** 1.5)
        y = 2.6 * sin(pi * min(1, w)) * (w < 1) + .8 * (1 - w)
        if w < 1:
            v, rig = pose(cuplik("Hit_Knockback_RM", .25 + .3 * w))
            sosok(m, T, "kaito", JB + V(1.2 * w, y, z), pi, v, 1.05, -2 * pi * w, 0, 1.0, dict(_rig=rig, buka=.9, mata=.3, marah=.3, sedih=.6), (0, .2, 1.4))
        else:
            v = lerp(SIKAP["tancap"], SIKAP["lutut"], .5)
            sosok(m, T, "kaito", JB + V(1.2, 0, 17.0 + .5 * (1 - exp(-4 * (t - .62)))), pi, napas(v, 2 * T, 1.3), 1.05, 0, 0, 1.0, dict(marah=.6, mata=.7, buka=.4, senyum=-.5, tunduk=.15))
    tt = 53.0 + (.055 * (T - 53) if not k else .22 + 1.2 * (T - KENA6))
    daun_(m, T, SM + V(0, 0, 4), 9, 70, .16, 61, tt)
    p = JB + V(1.15, 4.1 - .30 * (T - 53.0) if not k else 2.9 - 2.0 * (T - KENA6), -5.6)   # satu daun merah besar tepat di depan mata
    if p[1] > .1:
        R = rot(.35 * (T - 53)) @ tilt(.9 + .25 * sin(.8 * T)) @ roll(.5 * sin(.6 * T))
        a = np.array([[0, 0, .34], [.10, .02, .12], [.30, .04, .16], [.17, .0, -.02], [.24, .03, -.20], [.05, 0, -.13], [0, 0, -.36], [-.05, 0, -.13], [-.24, .03, -.20], [-.17, 0, -.02], [-.30, .04, .16], [-.10, .02, .12]])
        q = p + 1.05 * a @ R.T
        for i in range(12):
            segi(m, np.array([p, q[i], q[(i + 1) % 12], p]), CAT, MERAH if i % 2 else BATA)
            segi(m, np.array([p, q[(i + 1) % 12], q[i], p]), CAT, MERAH if i % 2 else BATA)
            m.rod(q[i], q[(i + 1) % 12], .012, 3, 0, 5)


lambat3_ = lambat2_


@di_efek
def e_lambat2_(T, eye):
    t = T - KENA6
    c = KLAMBAT + V(0, 2.4, -.9)
    d = X.pukulan(c, t, 3.2, X.BAJA_, 0, 70, arah=(0, .3, 1), benih=3, kilat=.7, laju=1.7) + X.dinding_kejut(SM + V(0, .05, 2), t, X.BAJA_, 11, 2.2, .7) + X.tanah_retak(JB + V(0, .05, -2.6), t, X.ES_, 3.8, 3)
    for i in range(5):
        d += X.debu_(JB + V(.25 * i, 0, 3.0 + 3.2 * i), t - .14 - .11 * i, 1.4, T, i)
    return d + X.ledakan_(JB + V(1.2, 0, 17.0), t - .60, 1.5, T, False, 2) + X.garis_laju(c, c + V(0, 0, 14), t, X.ES_, 1.4, 30, .3)


EFEK["lambat3_"] = e_lambat2_


# ---- badai cahaya ditelan
LN6, GL6 = JB + V(0, 0, 7.5), JB + V(0, 0, -8.0)
SGL = 1.50                                                                     # besar Kerakusan di adegan ini
MGL = lambda: perut_(GL6, 0, TINGGI[RAKUS] * SGL)
TELAN6 = 62.55


def _gelap_terang(m, p, r, j):
    if j % 2:
        m.ball(p, r, PIJAR, 7, n=9, m=6)
        m.ball(p, r * 1.0, PIJAR, 7, n=9, m=6)
    else:
        m.ball(p, r, CAT, NAVY, n=9, m=6)
        m.ball(p, r * 1.35, 3, 0, n=9, m=6)


def _badai(m, T, n=70, benih=5):
    """Komet terang dan gelap keluar dari tongkat Lin, naik, lalu menghujani lawan."""
    r = np.random.default_rng(benih).random((5, n))
    a0, M = LN6 + V(0, 3.4, -.8), MGL() + V(0, 0, .3)
    for i in range(n):
        t0 = 59.55 + 1.25 * r[0, i]
        L = 1.75 - .35 * r[1, i]
        t = T - t0
        if not 0 < t < L + .02:
            continue
        a = 2 * pi * r[2, i]

        def P(u):
            u = np.clip(u, 0, 1)
            k = 1 - u
            b = a0 + V((3 + 7 * r[3, i]) * sin(a), 5 + 6 * r[4, i], -2 + 4 * cos(a))
            e = M + V(5.5 * sin(1.7 * a) * (1 - u) ** .5, 3.5 * (1 - u) ** .5, 5 * (1 - u))
            return k * k * a0 + 2 * k * u * b + u * u * e
        u = (t / L) ** 1.25
        p = P(u)
        s = .26 * (1 - .4 * u) * (.7 + .6 * r[1, i])
        if np.linalg.norm(p - m.eye) < 1.6:
            continue
        _gelap_terang(m, p, s, i)
        for q in range(5):
            x, y = P(u - .022 * q), P(u - .022 * (q + 1))
            m.rod(x, y, s * (.75 - .13 * q), PIJAR if i % 2 else CAT, 7 if i % 2 else NAVY, 6)


def _rakus6(m, T, perut, r=None, u=0.0, geser=0.0, s=SGL):
    v = napas(lerp(KHAS[RAKUS], _ubah("tegak", condong=(-.22, 0), kiri=(-1.45, 1.60, .50), kanan=(1.45, 1.60, .50)), u), T, .9, 5)
    return sosok(m, T, "dosa5", GL6 + V(0, 0, geser), 0, v, TINGGI[RAKUS] * s, 0, 0, 0, dict(dict(perut=perut, senyum=.85, mata=.62), **(r or {})))


def lin6_(m, T):
    """Lin melempar badai cahaya, dan Kerakusan memakannya."""
    langit_(m, T, 3, JB + V(0, 5, 0), .05 + .15 * denyut(59.5, 62.4, T))
    awan_(m, T, 24, 40, 90, -24, .35, JB)
    u = ease(60.9, 61.45, T) * (1 - ease(62.6, 63.0, T))
    b = bicara(T) if 63.3 < T < 64.35 else 0
    kenyang = denyut(62.55, 63.2, T)
    _rakus6(m, T, .15 + 1.65 * u + .10 * sin(17 * T) * u + .7 * b, dict(buka=.8 * b, tunduk=.10 - .2 * u, mata=.62 + .2 * b), u, 0, SGL * (1 + .07 * ease(62.4, 62.8, T) + .03 * sin(14 * T) * kenyang))
    klip = "Spell_Simple_Enter" if T < 59.5 else "Spell_Simple_Idle_Loop"
    v, rig = pose(campur(cuplik("Sword_Idle", T), cuplik("Spell_Simple_Idle_Loop", T), ease(59.0, 59.45, T) * (1 - ease(61.6, 62.2, T))))
    v = v.copy()
    k = ease(59.05, 59.5, T) * (1 - ease(61.7, 62.3, T))
    v[15:18] = lerp(v[15:18], V(.35, 3.05, .75), k)                            # tongkat terangkat dan berputar di atas kepala
    a = 14 * (T - 59)
    v[18:21] = unit(lerp(v[18:21], V(cos(a), .15, sin(a)), k))
    kaget = ease(62.3, 62.8, T)
    if np.linalg.norm(LN6 + V(0, 1.7, 0) - m.eye) > 1.8:
        sosok(m, T, "lin", LN6, pi, v, 1.05, 0, 0, 1.0, dict(_rig=dict(rig, siku={-1: V(-.8, -.5, .2), 1: V(.8, -.2, .1)}), sihir=1.0 - .6 * kaget, marah=.9 * (1 - kaget), mata=1.0 + .3 * kaget, buka=.5 * denyut(59.2, 60.6, T) + .25 * kaget, sedih=.4 * kaget))
    if k > .05:
        taiji(m, LN6 + V(0, 4.3, -.6), V(0, 1, .0), 2.3 * k, 0, 0, atas=(sin(3 * T), 0, cos(3 * T)))
    _badai(m, T)
    daun_(m, T, JB, 11, 36, .3)


@di_efek
def e_lin6_(T, eye):
    M = MGL()
    d = X.cincin_suar(LN6 + V(0, 4.3, -.6), T - 59.5, 4.5, X.EMAS_, .7, .05) + X.cincin_suar(LN6 + V(0, 4.3, -.6), T - 60.1, 6.0, X.BAJA_, .7, .04)
    if 61.0 < T < 62.7:
        d += X.tersedot(M, T, 5.5, X.EMAS_, 60, 1.6, kuat=.9 * ease(61, 61.4, T) * (1 - ease(62.4, 62.7, T)))
    return d + X.cincin_suar(M, T - TELAN6, 3.4, X.API_, .5, .06)


MUNTAH = 65.42


def _lin_mundur(T):
    return LN6 + V(0, 0, 9.5 * (1 - exp(-2.6 * max(0, T - MUNTAH - .32))))


def muntah6_(m, T):
    """Ia menyemburkannya kembali."""
    langit_(m, T, 3, JB + V(0, 4, 0), .05 + .3 * ease(MUNTAH - .1, MUNTAH + .1, T) * (1 - ease(66.3, 66.8, T)))
    awan_(m, T, 24, 40, 90, -24, .35, JB)
    u = ease(64.6, 65.2, T)
    s = ease(MUNTAH - .08, MUNTAH + .02, T) * (1 - ease(66.3, 66.6, T))
    _rakus6(m, T, .2 + .4 * u + 1.2 * s, dict(buka=.9 * s + .2, tunduk=-.15 * u + .25 * s, mata=.8, marah=1), .6 * u, -.8 * u + 1.3 * s, SGL * (1.07 + .16 * u - .12 * s))
    o = _lin_mundur(T)
    v, rig = pose(cuplik("Sword_Block", .1 + .3 * ease(MUNTAH - .3, MUNTAH + .2, T)))
    sosok(m, T, "lin", o, pi, v, 1.05, 0, 0, 1.0, dict(_rig=rig, sihir=1.0, marah=.9, buka=.8 * s, mata=1.0, senyum=-.6), (0, .1, 1.2))
    r_ = 1.9 * ease(MUNTAH - .35, MUNTAH - .05, T) * (1 - ease(66.15, 66.3, T))
    if r_ > .05:
        taiji(m, o + V(0, 1.9, -1.5), V(0, 0, -1), r_, 0, min(.9, .9 * ease(65.75, 66.2, T)), atas=(sin(4 * T), cos(4 * T), 0))
    if T > 66.18:
        pecah(m, o + V(0, 1.9, -1.5), T - 66.2, 26, 7, 3, .35, (0, .3, 1), 1.0, KERTAS)
    if s > .02:                                                                # semburan terang dan gelap
        a, b = MGL() + V(0, 0, .6), o + V(0, 1.9, -1.7)
        w = ease(MUNTAH, MUNTAH + .25, T)
        n = 15
        for j in range(n):
            x0, x1 = j / n, (j + 1) / n
            if x0 > w:
                break
            for h in range(5):
                q = lambda x: lerp(a, b, x) + (.35 + 1.0 * sin(pi * x)) * V(sin(2 * pi * h / 5 + 9 * x - 16 * T), cos(2 * pi * h / 5 + 9 * x - 16 * T), 0)
                m.rod(q(x0), q(x1), .30 * s, PIJAR if h % 2 else CAT, (7, 0, 7, 3, 7)[h] if h % 2 else ARANG, 7)
        m.rod(a, lerp(a, b, w), .55 * s, PIJAR, 0, 11)


@di_efek
def e_muntah6_(T, eye):
    o = LN6 + V(0, 1.9, -1.7)
    d = X.cincin_suar(MGL(), T - MUNTAH, 5, X.API_, .5, .06) + X.dinding_kejut(LN6 + V(0, .05, -1), T - MUNTAH - .22, X.EMAS_, 7, 1.8, .7)
    if MUNTAH + .22 < T < 66.3:
        z = _lin_mundur(T) + V(0, 1.9, -1.8)
        d += X.pukulan(z, .12 + .10 * ((7 * T) % 1), 2.3, X.EMAS_, None, 36, arah=(0, .4, 1), benih=int(20 * T) % 9, kilat=.45)
    d += X.pukulan(_lin_mundur(66.2) + V(0, 1.9, -1.4), T - 66.2, 2.8, X.API_, 0, 60, arah=(0, .4, 1), benih=2, kilat=.5)
    for i in range(6):
        t0 = MUNTAH + .35 + .15 * i
        d += X.debu_(_lin_mundur(t0), T - t0, 1.2, T, i, n=12)
    return d


# ############################################################ babak 4: tiga jawaban
BELAH6 = 72.12


def _mimpi_diam(m, T, redup_=0.0):
    langit_(m, T, 1, MP + V(0, 2.5, 0), .30 * (1 - .5 * redup_))
    api_unggun(m, T, MP, 1.5 - .6 * redup_, 1)


def pamit6_(m, T):
    """Ren membungkuk kepada ayahnya. Aku merindukanmu."""
    d = ease(67.2, 68.2, T)
    _mimpi_diam(m, T, .4 * d)
    _klan(m, T, 1 - d, RM)
    b = bicara(T) if 69.05 < T < 70.05 else 0
    o = AY + V(0, 0, .35)
    sosok(m, T, "ayah", o, 0, _ayah(T, .25), 1.12, 0, 0, 0, dict(senyum=.55 + .15 * ease(69.9, 70.5, T), marah=0, mata=.8, tali=0, sedih=.25, tunduk=.10))
    w = ease(67.75, 68.45, T) * (1 - ease(68.8, 69.2, T))                      # membungkuk dalam-dalam
    v = napas(_ubah("tegak", pinggul=(0, 1.34, -.24 * w), condong=(.98 * w, 0), kiri=lerp(V(-.52, 1.0, .12), V(-.34, .92, .42), w), kanan=lerp(V(.52, 1.0, .12), V(.34, .92, .42), w)), T, .7)
    sosok(m, T, "ren", RM + V(0, 0, -.1), pi, v, 1.05, 0, 0, 0, dict(marah=0, mata=.85 * (1 - w) + .05, sedih=.85, senyum=.12, buka=.6 * b, tunduk=.10 * (1 - w)))
    if T > 69.0:
        for j, dd in enumerate((-1, 1)):
            z = np.clip((T - 69.3 - .35 * j) / 1.0, 0, 1)
            if 0 < z < 1:
                m.ball(RM + V(0, 0, -.1) + 1.05 * V(-.17 * dd, 2.72 - .42 * z, -.50 + .04 * z), .05, PIJAR, 4, n=9, m=6)
    _petal(m, T, MP + V(0, 0, 4), 60, 67.2 + (T - 67.2) * (1 - .75 * d))


@lru_cache(None)
def _ren_belah():
    return aktor("ren", [(71.0, "Idle_Loop", 0, .7), (71.30, "Sword_Regular_A", 0, .06), (BELAH6 - .23, "Sword_Regular_A", 0, 1.0), (BELAH6 + .2, "Sword_Idle", 0, .6)], [(71, 0, 8.2, pi), (71.9, 0, 8.2, pi), (BELAH6 + .05, 0, 7.4, pi), (74, 0, 7.4, pi)])


def belah1_(m, T):
    """Dan ia membelah mimpi itu menjadi dua."""
    t = T - BELAH6
    _mimpi_diam(m, T, .5)
    r = _ren_belah()
    g = max(0, t)
    _klan(m, 71.3, 0, RM)
    sosok(m, T, "ayah", AY + V(0, .0, .35), 0, _ayah(71.4, .25), 1.12, 0, 0, 0, dict(senyum=.75, marah=0, mata=.75, tali=0, sedih=.2, tunduk=.08))
    u = ease(71.35, 71.75, T)
    r.gambar(m, T, MP, max(.02, u), dict(marah=.85 * u, mata=.95 + .1 * u, sedih=.5 * (1 - u), senyum=-.3 * u, buka=.8 * denyut(BELAH6 - .25, BELAH6 + .4, T), sinar=.95 * u))
    tebas6(m, T, MP, r, BELAH6, 0, 2.6, 1.05, .16, .06, .9)
    if t > -.02:                                                               # celah putih membelah dunia mimpi
        e = ease(-.02, .16, t)
        c = MP + V(.2, 0, 5.2)
        lebar = .06 + 1.5 * ease(.05, .58, t) ** 2
        for z in np.linspace(-1, 1, 25):
            if abs(z) > e:
                continue
            p = c + V(11 * z, 5.2 + 5.6 * z + .25 * sin(17 * z), .3)
            q = c + V(11 * (z + .085), 5.2 + 5.6 * (z + .085) + .25 * sin(17 * (z + .085)), .3)
            m.rod(p, q, lebar * (1 - abs(z) ** 3) + .03, PIJAR, 7, 9)
            m.rod(p, q, (lebar + .22) * (1 - abs(z) ** 3) + .05, PIJAR, 0, 9) if False else None
        s = np.random.default_rng(3).random((5, 60))
        for i in range(60):                                                    # pecahan mimpi seperti kaca beterbangan
            z = 2 * s[0, i] - 1
            if abs(z) > e:
                continue
            p = c + V(11 * z, 5.2 + 5.6 * z, .5) + g * V(5 * (s[1, i] - .5), 7 * (s[2, i] - .4), 9 * s[3, i])
            if np.linalg.norm(p - m.eye) > 1.2:
                R = rot(6 * g + i) @ tilt(5 * g * s[4, i] + i)
                h = .16 + .4 * s[4, i]
                segi(m, p + h * np.array([[-1, -.7, 0], [1, -.4, 0], [.5, .8, 0], [-.6, .6, 0]]) @ R.T, CAT, (MERAHMUDA, KUNING, KERTAS, JINGGA)[i % 4], garis=.02)
    _petal(m, T, MP + V(0, 0, 4), 60, 69)


@di_efek
def e_belah1_(T, eye):
    t = T - BELAH6
    c = MP + V(.2, 5.0, 5.4)
    return X.pukulan(c, t, 4.0, X.API_, None, 90, benih=1, kilat=.35, laju=1.6) + X.cincin_suar(MP + V(0, 2, 8.2), T - 71.42, 3.0, X.API_, .6, .06)


H1, H2 = 73.10, 73.98
LAMBAT.update(belah2_=((72.7, 1), (73.06, 1), (73.12, .30), (73.42, .30), (73.5, 1), (76, 1)))


@lru_cache(None)
def _belah2():
    ren = aktor("ren", [(72.5, "Sword_Idle", 0, 1), (H1 - .40, "Sword_Attack_RM", .05, 1.0), (H1 + .35, "Sword_Regular_C", .10, 1.2), (H2 + .4, "Sword_Idle", 0, 1)],
                [(72.5, -3.0, 1.0, pi), (H1 - .3, -3.0, .9, pi), (H1, -3.0, -.4, pi), (H2 - .1, -3.0, -3.2, pi), (H2 + .1, -3.0, -3.7, pi), (76, -3.0, -3.7, pi)])
    hawa = aktor("dosa4", [(72.5, "Idle_Loop", 0, .6), (72.72, "Hit_Head", 0, .8), (H1, "Hit_Chest", 0, .8), (H1 + .30, "Idle_Shield_Loop", 0, 1), (H2, "Hit_Knockback_RM", 0, .8), (H2 + .7, "Crouch_Idle_Loop", 0, 1)],
                 [(72.5, -3.0, -1.0, 0), (72.9, -3.0, -2.1, 0), (H1 + .1, -3.0, -2.9, 0), (H2, -3.0, -5.8, 0), (H2 + .6, -3.0, -11.0, 0), (76, -3.0, -11.4, 0)], [(72.5, .1), (H2, 0), (H2 + .25, 1.6), (H2 + .6, 0), (76, 0)], TINGGI[HAWA] * 1.12)
    return ren, hawa


def belah2_(m, T):
    """Ren terbangun, dan apinya kembali."""
    ren, hawa = _belah2()
    k = max(0, 1 - 7 * min(abs(T - q) for q in (72.75, H1, H2)))
    langit_(m, T, 3, JB + V(-3, 3, -2), .03 + .3 * k)
    awan_(m, T, 24, 40, 90, -24, .35, JB)
    ren.gambar(m, T, JB, 1.0, dict(marah=.95, buka=.5, mata=1.0, senyum=-.5, sinar=1.0))
    hawa.gambar(m, T, JB, 0, dict(senyum=-.6, marah=.9, mata=1.1, buka=.6, sedih=.2))
    tebas6(m, T, JB, ren, H1, 0, 1.8)
    tebas6(m, T, JB, ren, H2, 0, 1.9)
    for q, z in ((72.74, 0), (H1, 1), (H2, 2)):
        t = T - q
        if 0 < t < 1:
            percik(m, JB + hawa.letak(q)[:3] + V(0, 2.2, .7), t, 50, 9, z, (1, 0, 0)[z], .8, .08, 8)
    r = np.random.default_rng(4).random((4, 40))
    for i in range(40):                                                        # kelopak mimpi terbakar menjadi bara
        z = np.clip((T - 72.6) / 1.4, 0, 1)
        p = RSENT + V(4 * (r[0, i] - .5), 1 + 3 * r[1, i] + 2 * z, 4 * (r[2, i] - .5)) * (1 + .6 * z)
        if z < 1 and np.linalg.norm(p - m.eye) > 1.2:
            m.ball(p, .07 * (1 - z), PIJAR, 0 if i % 2 else 1, n=6, m=4)


@di_efek
def e_belah2_(T, eye):
    ren, hawa = _belah2()
    d = []
    for i, (q, s, w) in enumerate(((72.74, 1.9, X.MAWAR_), (H1, 2.4, X.API_), (H2, 3.2, X.API_))):
        c = JB + hawa.letak(q)[:3] * V(1, 0, 1) + V(0, 0, .8)
        d += X.pukulan(c + V(0, 2.1, 0), T - q, s, w, 0, 60, arah=(0, .3, -1), benih=i, kilat=.22, laju=1.4)
        if i:
            d += X.dinding_kejut(c + V(0, .05, 0), T - q, w, 5 + 3 * i, 1.8, .6, i) + X.tanah_retak(c + V(0, .05, 0), T - q, w, 2.6 + i, 3, i)
    return d + X.debu_(JB + V(-3, 0, -11), T - H2 - .55, 1.9, T, 4)


# ---- salju yang sabar
BEKU6 = 78.35
KT6 = JB + V(0, 0, 1.2)


def es_malas(m, o, u, s=1.0, benih=5):
    """Es merambat dari bantal awan sampai ke dada Kemalasan."""
    r = np.random.default_rng(benih).random((5, 46))
    for i in range(46):
        h = .15 + 2.15 * r[0, i] * u
        if r[0, i] > u * 1.05 and i > 8:
            continue
        a = 2 * pi * r[1, i]
        R = (1.05 - .30 * h / 2.3) * s
        p = o + V(R * sin(a), s * (.0 + .54 * h) + .15, R * cos(a))
        d = unit(V(sin(a), .55 + .9 * r[2, i], cos(a)))
        kristal(m, p, d, (.55 + .65 * r[3, i]) * min(1, 2.2 * u) * s, .17 * s, 0, .02)
    if u > .15:
        putar(m, o, s * np.array([1.35, 1.25, 1.02, .85, .55]) * min(1, 1.4 * u), s * np.array([.0, .40, .95, 1.35, 1.50]) * u, ES, 0, garis=.0, n=17)
        for i in range(9):
            a = 2 * pi * i / 9
            kristal(m, o + V(1.5 * s * sin(a), 0, 1.5 * s * cos(a)), unit(V(.6 * sin(a), 1, .6 * cos(a))), 1.2 * u * s, .26 * s, 0, .025)


def _salju6(m, T, c, r=9, n=150, laju=.11):
    salju_turun(m, T, c, r, n, laju, 10.0, 5, .5, .075)


def salju6_(m, T):
    """Kaito membiarkan esnya jatuh seperti salju, pelan dan sabar."""
    langit_(m, T, 3, JB + V(0, 3, -2), .03)
    awan_(m, T, 24, 40, 90, -24, .35, JB)
    u = ease(BEKU6 - .3, 79.95, T)
    tenang = ease(74.9, 75.6, T)
    v = napas(_ubah("tegak", pinggul=(0, 1.30, 0), condong=(.02, 0), kiri=(-.34, 1.05, .40), kanan=(.72, 1.50, .52), arah=(.16, 1, .04)), .7 * T, .6)
    sosok(m, T, "kaito", KT6, pi, v, 1.05, 0, 0, 1.0, dict(mata=.06 + .9 * (1 - tenang) + .85 * ease(78.2, 78.5, T), marah=.1, senyum=.05, tunduk=.10 * tenang, sinar=.8 * ease(78.3, 78.6, T)), (0, -.25, -.45))
    malu = ease(77.4, 78.2, T)
    dosa5(m, T * (1 - .0 * u), MALAS, SM - V(0, .45 * u, 0), 0, 1.12, dict(mata=.22 + .75 * ease(78.5, 79.1, T), tunduk=.12 - .42 * denyut(76.2, 78.0, T), buka=.7 * ease(79.0, 79.6, T), sedih=.6 * u, senyum=-.3 * u, toleh=.35 * sin(9 * T) * denyut(78.8, 80.5, T)), kuat=.9 * (1 - u))
    if u > .01:
        es_malas(m, SM + V(0, .0, 0), u, 1.12)
    _salju6(m, T, JB + V(0, 0, -3), 8, 170)
    for i in range(10):                                                        # serpih salju besar bercabang enam
        z = (.09 * (T - 74.8) + i / 10.0) % 1
        p = JB + V(5.5 * sin(2.3 * i), 7.5 * (1 - z), -5 + 5.5 * cos(1.7 * i) + 1.2)
        if np.linalg.norm(p - m.eye) < 1.0:
            continue
        Q = rot(.5 * T + i) @ tilt(.6 * sin(T + i))
        for j in range(3):
            e = Q @ V(cos(pi * j / 3), sin(pi * j / 3), 0)
            m.rod(p - .30 * e, p + .30 * e, .030, PIJAR, 4, 5)
            m.rod(p - .30 * e, p + .30 * e, .018, PIJAR, 7, 5)
    q = np.random.default_rng(14).random((3, 90))                              # salju menumpuk di jembatan dan di tubuhnya
    for i in range(90):
        t0 = 76.0 + 3.2 * q[2, i]
        w = ease(t0, t0 + .8, T)
        if w > .02:
            bola(m, JB + V(13 * (q[0, i] - .5), .03, -10 + 13 * q[1, i]), V(.75, .10, .60) * w, CAT, garis=0, v=KERTAS, n=9, b=5)


@di_efek
def e_salju6_(T, eye):
    return X.dinding_kejut(SM + V(0, .05, 0), T - BEKU6, X.ES_, 4.0, 1.6, .9) + X.cincin_suar(SM + V(0, 1.4, .8), T - 79.9, 3.4, X.ES_, .6, .05)


LEMPAR6, TERSEDAK = 83.02, 84.26


def lagi6_(m, T):
    """Mau lagi? Terang dan gelap, bersama-sama."""
    langit_(m, T, 3, JB + V(0, 4, 0), .04 + .15 * ease(81.7, 82.8, T) * (1 - ease(84, 84.5, T)))
    awan_(m, T, 24, 40, 90, -24, .35, JB)
    b = bicara(T) if 80.3 < T < 81.02 else 0
    o = LN6 + V(0, 0, -.8)
    k = ease(81.45, 82.0, T)
    g = ease(82.35, 82.85, T)
    l = ease(LEMPAR6 - .15, LEMPAR6 + .08, T)
    v, rig = pose(cuplik("Sword_Idle", T))
    v = v.copy()
    kiri, kanan = lerp(V(-.95, 2.05, .35), V(-.22, 2.35, .85), g), lerp(V(.95, 2.05, .35), V(.22, 2.35, .85), g)
    maju = V(0, -.25, .35) * l
    v[12:15], v[15:18] = lerp(v[12:15], kiri + maju, k), lerp(v[15:18], kanan + maju, k)
    v[5] = 0
    rig = dict(rig, siku={-1: V(-.7, -.7, 0), 1: V(.7, -.7, 0)}, B=eye3, D=tilt(.10 + .15 * l), H=tilt(.02))
    if np.linalg.norm(o + V(0, 1.8, 0) - m.eye) > 1.6:
        sosok(m, T, "lin", o, pi, v, 1.05, 0, 0, 1.0 if T < 81.5 else 0, dict(_rig=rig, buka=.7 * b + .7 * denyut(82.9, 83.8, T), senyum=.55 * (T < 81.9), marah=.65, mata=.95, alis=.5 * (T < 81.7), sihir=.6))
        if T >= 81.5:                                                          # tongkat tertancap di sampingnya
            tongkat(m, o + V(1.35, 1.75, .3), V(.04, 1, .05), T, sihir=.8)
    P = lambda q: o + 1.05 * (rot(pi) @ (q - V(0, 1.35, 0)) + V(0, 1.35, 0))
    r_ = .42 * k * (1 + .08 * sin(15 * T))
    if T < LEMPAR6 and k > .05:
        if g < .97:
            for d, q in ((0, kiri), (1, kanan)):
                p = P(q) + V(0, .30, -.10)
                m.ball(p, r_, PIJAR if d else CAT, 7 if d else NAVY, n=17, m=12)
                m.ball(p, r_ * 1.12, 3, 0, n=17, m=12)
                for j in range(5):
                    a = 5 * T * (1 if d else -1) + 2 * pi * j / 5
                    m.ball(p + 1.7 * r_ * V(sin(a), .5 * sin(2 * a), cos(a)), .06, PIJAR if d else CAT, 7 if d else NAVY, n=6, m=4)
        p = P(V(0, 2.35, .85)) + V(0, .3, -.35)
        if g > .5:
            taiji(m, p, unit(m.eye - p) * V(1, .4, 1), .95 * ease(.5, 1, g), 0, 0, atas=(sin(9 * T), cos(9 * T), 0))
    t = T - LEMPAR6
    M = MGL()
    w = np.clip(t / .50, 0, 1)
    if t > 0 and w < 1:
        p = lerp(P(V(0, 2.35, .85)) + V(0, .3, -.35), M, w)
        taiji(m, p, V(0, .15, 1), 1.25, 0, 0, atas=(sin(22 * T), cos(22 * T), 0))
        for h in range(2):
            for j in range(9):
                f = lambda x: lerp(P(V(0, 2.6, .5)), M, max(0, w - .035 * x)) + .8 * V(sin(20 * T - .7 * x + pi * h), cos(20 * T - .7 * x + pi * h), 0)
                m.rod(f(j), f(j + 1), .24 * (1 - j / 9), PIJAR if h else CAT, 7 if h else NAVY, 7)
    masuk = ease(LEMPAR6 + .48, LEMPAR6 + .55, T)
    goncang = masuk * (.5 + .5 * sin(31 * T))
    buka = ease(82.55, 83.0, T) * (1 - ease(LEMPAR6 + .50, LEMPAR6 + .62, T))
    sedak = ease(TERSEDAK - .06, TERSEDAK + .06, T)
    _rakus6(m, T, .15 + 1.6 * buka + .5 * sedak * (.6 + .4 * sin(23 * T)), dict(senyum=.85 - 1.7 * masuk, buka=.95 * sedak, mata=.62 + .7 * masuk, sedih=.7 * masuk, marah=.85 * (1 - masuk), tunduk=.1 - .4 * masuk + .7 * sedak), buka, 0, SGL * (1 + .10 * masuk + .035 * goncang))
    if masuk > .1:                                                             # terang dan gelap bertengkar di dalam perutnya
        for j in range(12):
            a = 2 * pi * j / 12 + 9 * T * (1 if j % 2 else -1)
            _gelap_terang(m, M + V(1.7 * sin(a), 1.35 * cos(a), .35 - .25 * abs(sin(a))), .13 * masuk, j)


@di_efek
def e_lagi6_(T, eye):
    M = MGL()
    p = LN6 + V(0, 2.8, -2.0)
    d = X.cincin_suar(p, T - 82.82, 4.0, X.EMAS_, .5, .06) + X.pukulan(M, T - LEMPAR6 - .5, 2.8, X.EMAS_, None, 40, arah=(0, .3, 1), benih=2, kilat=.4)
    d += X.pukulan(M + V(0, 1.2, .5), T - TERSEDAK, 3.0, X.EMAS_, None, 50, arah=(0, .8, 1), benih=3, kilat=.4)
    return d + X.dinding_kejut(GL6 + V(0, .05, 0), T - TERSEDAK, X.EMAS_, 6, 1.6, .7)


lagi7_ = lagi6_
EFEK["lagi7_"] = e_lagi6_


# ############################################################ babak 5: enam petarung
K6 = (85.25, 85.62, 86.02, 86.60, 87.02, 87.52)                                # detik cerita tiap benturan
C6 = 88.98                                                                     # keenamnya bertabrakan di tengah
LAMBAT.update(semua2_=((88.05, 1), (88.86, 1), (88.94, .20), (89.92, .20), (90.04, 1), (92, 1)))


@lru_cache(None)
def _semua6():
    H = TINGGI
    ren = aktor("ren", [(84.4, "Sprint_Loop", 0, 1.2), (K6[1] - .45, "Sword_Attack_RM", 0, 1), (K6[1] + .45, "Sword_Idle", 0, 1), (86.72, "NinjaJump_Start", .1, 1.3), (K6[5] - .45, "Sword_Attack_RM", 0, 1), (K6[5] + .4, "Sprint_Loop", 0, 1.2), (C6 - .45, "Sword_Attack_RM", 0, 1), (C6 + .10, "Hit_Knockback_RM", 0, .8), (C6 + .85, "Crouch_Idle_Loop", 0, 1)],
                [(84.4, -4.5, 7.2, pi - .5), (K6[1] - .1, 2.9, .6, pi - .35), (86.1, 3.0, .4, pi - .3), (86.7, 2.4, 4.4, pi - .3), (K6[5], 3.4, 1.6, pi - .3), (87.9, 2.2, 3.6, pi), (88.35, -3.6, 7.0, pi - .35), (C6, -1.3, 1.25, pi - .4), (C6 + .12, -1.4, 1.4, pi - .4), (C6 + .75, -4.2, 9.6, pi - .3), (93, -4.3, 10.2, pi)],
                [(84.4, 0), (86.72, 0), (87.15, 2.7), (K6[5], 1.3), (K6[5] + .25, 0), (C6, 0), (C6 + .3, 1.6), (C6 + .75, 0), (93, 0)])
    kaito = aktor("kaito", [(84.4, "Sprint_Loop", .3, 1.6), (K6[0] - .23, "Sword_Regular_A", 0, 1), (K6[0] + .25, "Sword_Regular_B", 0, 1), (85.95, "Sword_Idle", 0, 1), (86.66, "NinjaJump_Start", .1, 1.3), (K6[5] - .40, "Sword_Attack_RM", .05, 1), (K6[5] + .4, "Sprint_Loop", 0, 1.5), (C6 - .45, "Sword_Attack_RM", 0, 1), (C6 + .10, "Hit_Knockback_RM", 0, .8), (C6 + .85, "Crouch_Idle_Loop", 0, 1)],
                  [(84.4, .5, 7.5, pi + .5), (K6[0] - .05, -3.6, -1.0, pi + .2), (85.9, -3.4, -1.4, pi), (86.6, .6, 3.6, pi - .5), (K6[5], 5.2, 1.4, pi + .35), (87.9, 4.0, 4.2, pi), (88.35, .3, 7.8, pi), (C6, .2, 1.7, pi), (C6 + .12, .2, 1.9, pi), (C6 + .75, .8, 12.0, pi), (93, .8, 12.6, pi)],
                  [(84.4, 0), (86.66, 0), (87.1, 3.3), (K6[5], 1.6), (K6[5] + .25, 0), (C6, 0), (C6 + .3, 2.2), (C6 + .75, 0), (93, 0)])
    lin = aktor("lin", [(84.4, "Sprint_Loop", .1, 1.3), (K6[2] - .25, "TreeChopping_Loop", .85, 1), (K6[2] + .3, "Sword_Regular_C", .2, 1.2), (K6[3] - .2, "Sword_Block", .05, 1), (87.0, "Roll_RM", .1, 1.5), (K6[5] - .23, "Sword_Regular_A", 0, 1), (K6[5] + .3, "Sprint_Loop", 0, 1.3), (C6 - .30, "TreeChopping_Loop", .80, 1), (C6 + .10, "Hit_Knockback_RM", 0, .8), (C6 + .85, "Crouch_Idle_Loop", 0, 1)],
                [(84.4, 4.6, 7.0, pi + .3), (K6[2], .1, -2.5, pi), (86.3, .1, -2.4, pi), (K6[3], .2, .2, pi + .6), (87.0, -1.4, 1.6, pi + .7), (K6[5], -3.2, -1.2, pi + .3), (87.9, -1.8, 2.4, pi), (88.35, 4.2, 7.0, pi + .35), (C6, 1.7, 1.25, pi + .4), (C6 + .12, 1.8, 1.4, pi + .4), (C6 + .75, 5.0, 9.4, pi + .3), (93, 5.1, 10.0, pi)],
                [(84.4, 0), (85.45, 0), (85.75, 2.2), (K6[2], .9), (K6[2] + .2, 0), (C6, 0), (C6 + .3, 1.7), (C6 + .75, 0), (93, 0)])
    hawa = aktor("dosa4", [(84.4, "Idle_Shield_Loop", 0, 1), (K6[0], "Hit_Chest", 0, 1), (K6[3] - .3, "Spell_Simple_Shoot", 0, 1), (87.0, "Idle_Shield_Loop", 0, 1), (K6[5], "Hit_Chest", 0, .8), (88.1, "Sprint_Loop", 0, 1.1), (C6 - .32, "Spell_Simple_Shoot", 0, .8), (C6 + .1, "Hit_Knockback_RM", 0, .8), (C6 + .85, "Crouch_Idle_Loop", 0, 1)],
                 [(84.4, -4.0, -5.0, 0), (K6[0], -3.8, -3.2, 0), (85.8, -4.0, -4.6, .3), (K6[3], -3.4, -4.2, .7), (K6[5], -3.4, -3.4, 0), (87.9, -3.8, -5.2, 0), (88.35, -4.2, -6.8, 0), (C6, -1.7, -1.5, .5), (C6 + .12, -1.8, -1.7, .5), (C6 + .75, -4.4, -9.6, .4), (93, -4.5, -10, 0)],
                 [(84.4, .1), (C6, .1), (C6 + .3, 1.7), (C6 + .75, 0), (93, 0)], H[HAWA] * 1.12)
    malas = aktor("dosa6", [(84.4, "Idle_Loop", 0, .8), (K6[2] - .1, "Hit_Head", 0, 1), (86.5, "Idle_Loop", 0, .8), (C6 - .25, "Punch_Cross", 0, 1), (C6 + .1, "Hit_Knockback_RM", 0, .8), (C6 + .85, "Idle_Loop", 0, .5)],
                  [(84.4, 0, -6, 0), (K6[2], .1, -4.4, 0), (86.3, .1, -5.6, 0), (87.6, .4, -6.4, 0), (88.35, .2, -7.6, 0), (C6, .1, -1.9, 0), (C6 + .12, .1, -2.1, 0), (C6 + .75, .3, -11.8, 0), (93, .3, -12.2, 0)],
                  [(84.4, .3), (86, .8), (88.3, 1.0), (C6, .5), (C6 + .3, 2.0), (C6 + .75, .35), (93, .35)], H[MALAS] * 1.12)
    rakus = aktor("dosa5", [(84.4, "Zombie_Walk_Fwd_Loop", 0, 1.4), (K6[1] - .26, "Melee_Hook", 0, 1), (K6[1] + .35, "Punch_Enter", .5, .4), (K6[4] - .42, "Sword_Attack_RM", .03, 1), (K6[4] + .3, "Punch_Enter", .5, .4), (K6[5], "Hit_Head", 0, .7), (88.1, "Sprint_Loop", 0, .9), (C6 - .26, "Melee_Hook", 0, 1), (C6 + .1, "Hit_Knockback_RM", 0, .7), (C6 + .9, "Crouch_Idle_Loop", 0, 1)],
                  [(84.4, 5.0, -6.4, -.2), (K6[1], 3.9, -2.4, -.15), (86.3, 4.0, -2.2, -.1), (K6[4], 4.0, -1.6, -.1), (K6[5], 4.3, -1.6, 0), (87.9, 4.6, -4.2, 0), (88.35, 5.0, -6.8, -.2), (C6, 2.2, -2.0, -.5), (C6 + .12, 2.3, -2.2, -.5), (C6 + .75, 5.0, -9.4, -.3), (93, 5.0, -9.8, 0)],
                  [(84.4, 0), (86.65, 0), (86.86, 1.3), (K6[4], 0), (C6, 0), (C6 + .3, 1.1), (C6 + .75, 0), (93, 0)], H[RAKUS] * 1.45)
    return ren, kaito, lin, hawa, malas, rakus


BENTUR6 = ((K6[0], (-3.7, 2.2, -2.2), 4), (K6[1], (3.3, 2.5, -.9), 0), (K6[2], (.1, 2.4, -3.5), 7), (K6[3], (.0, 2.1, -.7), 1), (K6[4], (3.9, .3, .3), 0), (K6[5], (4.3, 3.3, -.4), 0), (K6[5], (-3.3, 2.2, -2.3), 7))


def _enam_gambar(m, T, kalah=0.0):
    ren, kaito, lin, hawa, malas, rakus = _semua6()
    g = dict(marah=.95 * (1 - .5 * kalah), buka=.55, mata=1.0, senyum=-.5)
    ren.gambar(m, T, JB, 1.0, dict(g, sinar=.8 * (1 - kalah)))
    kaito.gambar(m, T, JB, 1.0, dict(g, sinar=.8 * (1 - kalah)))
    lin.gambar(m, T, JB, 1.0, dict(g, sihir=1.0 - kalah))
    hawa.gambar(m, T, JB, 0, dict(senyum=-.4, marah=.9, mata=.95, buka=.3))
    malas.gambar(m, T, JB, 0, dict(mata=.45, senyum=-.3, tunduk=.05, marah=.5))
    rakus.gambar(m, T, JB, 0, dict(perut=.3 + .5 * abs(sin(4 * T)), senyum=-.2, mata=.9, buka=.6, marah=1))
    for r, q, w, L in ((kaito, K6[0], 4, 1.6), (kaito, K6[0] + .5, 4, 1.5), (ren, K6[1], 0, 1.8), (lin, K6[2], 7, 2.1), (lin, K6[2] + .5, 7, 2.0), (ren, K6[5], 0, 2.0), (kaito, K6[5], 4, 1.8), (lin, K6[5], 7, 2.0), (ren, C6, 0, 2.2), (kaito, C6, 4, 2.0), (lin, C6, 7, 2.2)):
        tebas6(m, T, JB, r, q, w, L)


def semua1_(m, T):
    """Enam petarung bertukar lawan, serangan demi serangan."""
    k = max(0, 1 - 7 * min(abs(T - q) for q in K6))
    langit_(m, T, 3, JB + V(0, 3, -1), .03 + .28 * k)
    awan_(m, T, 24, 40, 90, -24, .35, JB)
    _enam_gambar(m, T)
    t = T - 84.9                                                               # es yang mengurung Kemalasan pecah
    if t < 0:
        es_malas(m, SM - V(0, .1, 0), 1.0, 1.12)
    elif t < 1.6:
        pecah(m, SM + V(0, 1.4, 0), t, 60, 10, 2, .42, (0, .5, .4), 1.5, KERTAS)
    for i, (q, p, w) in enumerate(BENTUR6):
        percik(m, JB + V(*p), T - q, 44, 9, i, w, .8, .075, 8) if 0 < T - q < 1 else None
    for q, w in ((K6[3], 1),):                                                 # tembakan kelopak Hawa Nafsu
        if q - .22 < T < q:
            u = (T - q + .22) / .22
            a, b = JB + V(-3.0, 2.2, -3.2), JB + V(.0, 2.1, -.7)
            for j in range(7):
                m.rod(lerp(a, b, max(0, u - .08 * j)), lerp(a, b, max(0, u - .08 * (j + 1))), .22 * (1 - j / 7), PIJAR, 1, 7)
    daun_(m, T, JB, 11, 40, .3)


@di_efek
def e_semua1_(T, eye):
    d = []
    W = {0: X.API_, 4: X.ES_, 7: X.EMAS_, 1: X.MAWAR_}
    for i, (q, p, w) in enumerate(BENTUR6):
        c = JB + V(*p)
        d += X.pukulan(c, T - q, 2.1 if i != 4 else 3.0, W[w], 0, 46, benih=i, kilat=.45, laju=1.3)
        d += X.dinding_kejut(JB + V(p[0], .05, p[2]), T - q, W[w], 4.6 if i != 4 else 9, 1.4, .55, i)
        if i in (1, 4, 5):
            d += X.tanah_retak(JB + V(p[0], .05, p[2]), T - q, W[w], 2.6 if i != 4 else 4.2, 2.4, i)
        if i in (2, 4, 5):
            d += X.debu_(JB + V(p[0], 0, p[2]), T - q, 1.6, T, i)
    return d


def semua2_(m, T):
    """Semuanya bertabrakan di tengah jembatan."""
    t = T - C6
    langit_(m, T, 3, JB + V(0, 3, 0), .04 + .55 * max(0, 1 - 2.2 * abs(t)))
    awan_(m, T, 24, 40, 90, -24, .35, JB)
    _enam_gambar(m, T, ease(C6 + .4, C6 + .8, T))
    c = JB + V(.1, 1.9, -.1)
    if 0 < t < 1.6:
        for i, w in enumerate((0, 4, 7, 1, 3)):
            percik(m, c, t, 46, 15, 20 + i, w, 1.1, .095, 8)
        serpih(m, JB + V(0, .2, 0), t, 60, 11, 6, .50, KREM, JB[1], (0, .8, 0))
    if -.35 < t < .30:                                                         # tenaga terkumpul di titik tabrakan
        w = ease(-.35, 0, t) * (1 - ease(.12, .30, t))
        for r_, k_ in ((1.0, 0), (.72, 4), (.45, 7)):
            m.ball(c, r_ * w * (1 + .08 * sin(40 * T)), PIJAR, k_, n=19, m=13) if r_ < .5 else cincin(m, c, 1.6 * r_ * w, .10 * w, rot(9 * T * r_) @ tilt(1.1 + 5 * T * r_), k_, 41)
    daun_(m, T, JB, 11, 40, .3)


@di_efek
def e_semua2_(T, eye):
    c = JB + V(.1, 1.9, -.1)
    t = T - C6
    d = X.pukulan(c, t, 6.0, X.EMAS_, 0, 120, benih=1, kilat=.42, laju=1.7) + X.dinding_kejut(JB + V(0, .05, 0), t, X.API_, 17, 4.2, .85, 1) + X.dinding_kejut(JB + V(0, .05, 0), t - .10, X.ES_, 14, 2.8, .8, 2)
    d += X.tanah_retak(JB + V(0, .05, 0), t, X.EMAS_, 7.0, 4, 3) + X.ledakan_(JB, t - .05, 2.6, T, True, 3, True, .3) + X.cincin_suar(c, t - .02, 9, X.MAWAR_, .7, .05)
    for i, (x, z) in enumerate(((-4.2, 9.6), (.8, 12), (5, 9.4), (-4.4, -9.6), (.3, -11.8), (5, -9.4))):
        d += X.debu_(JB + V(x, 0, z), t - .74, 1.8, T, i)
    return d


# ---- tidak ada yang menang
def _puing(m, T=0.0):
    """Jembatan yang remuk sesudah tabrakan."""
    r = np.random.default_rng(31).random((6, 60))
    for i in range(60):
        a, R = 2 * pi * r[0, i], 1.2 + 7.5 * r[1, i] ** .8
        x = np.clip(R * sin(a), -7.2, 7.2)
        kotak(m, JB + V(x, .10 + .12 * r[2, i], R * cos(a)), V(.35 + .8 * r[3, i], .22 + .4 * r[4, i], .3 + .6 * r[5, i]), CAT, (KREM, ABU, KHEKI)[i % 3], rot(6 * r[2, i]) @ tilt(.6 * (r[3, i] - .5)) @ roll(.6 * (r[4, i] - .5)), .03)
    for i in range(9):                                                         # retakan besar dari tengah
        a = 2 * pi * i / 9 + .2
        q = V(0, .06, 0)
        for j in range(5):
            e = q + (1.5 - .14 * j) * V(sin(a + .5 * sin(3 * i + 2 * j)), 0, cos(a + .5 * sin(3 * i + 2 * j)))
            if abs(e[0]) > 7.6:
                break
            m.rod(JB + q, JB + e, .16 - .025 * j, HITAM, 0, 5)
            q = e
    putar(m, JB, [.02, 1.6, 2.6, 3.2], [.05, .07, .10, .03], CAT, ARANG, garis=0, n=19)


L6H = ((-3.2, 4.4), (1.0, 5.4), (3.3, 4.0))
L6S = ((-3.3, -4.6), (-.7, -6.0), (3.0, -4.8))


def _heroes6(m, T, lelah=1.0, buka=0.35, nunduk=None):
    e = .5 + .5 * sin(6.2 * T)
    v = napas(SIKAP["lutut"], 1.9 * T, 1.5)
    v[15:18], v[18:21] = V(.30, 1.42, .72), V(0, -1, .10)                      # Ren berlutut, bertumpu pada pedang
    v[1] += .02 * e
    sosok(m, T, "ren", JB + V(L6H[0][0], 0, L6H[0][1]), pi + .25, v, 1.05, 0, 0, .02, dict(buka=buka * e, mata=.8, marah=.6, senyum=-.5, tunduk=.10 + .06 * e))
    v = napas(_ubah("limbung", kiri=(-.40, .95, .42), kanan=(.62, .92, .35), arah=(.35, -.85, .4)), 2.1 * T, 1.4, 2)
    sosok(m, T, "kaito", JB + V(L6H[1][0], 0, L6H[1][1]), pi, v, 1.05, 0, 0, .02, dict(buka=buka * (1 - e), mata=.75, marah=.55, senyum=-.5, tunduk=-.18))
    v = napas(_ubah("limbung", condong=(.34, .10), kiri=(.10, 1.75, .72), kanan=(.32, 1.35, .74), arah=(.03, 1, .04)), 1.8 * T, 1.4, 4)
    sosok(m, T, "lin", JB + V(L6H[2][0], 0, L6H[2][1]), pi - .25, v, 1.05, 0, 0, 1.0, dict(buka=buka * e, mata=.8, marah=.5, senyum=-.45, tunduk=-.10))


def enam6_(m, T):
    """Enam petarung. Tidak satu pun berdiri tegak."""
    langit_(m, T, 3, JB + V(0, 3, 0), .0)
    awan_(m, T, 24, 40, 90, -24, .35, JB)
    _puing(m, T)
    _heroes6(m, T)
    e = .5 + .5 * sin(5.6 * T)
    v = napas(_ubah("limbung", condong=(.40, -.14), kiri=(-.20, .85, .55), kanan=(.45, 1.35, .30)), 1.9 * T, 1.3, 3)
    dosa5(m, T, HAWA, JB + V(L6S[0][0], 0, L6S[0][1]), .2, 1.12, dict(buka=.3 * e, senyum=-.5, mata=.6, marah=.7, tunduk=-.15), v=v)
    v = napas(_ubah("tegak", pinggul=(0, .78, 0), condong=(.55, .30), kiri=(-.55, .55, .55), kanan=(.62, .55, .50)), T, 1.0, 5)
    dosa5(m, T, MALAS, JB + V(L6S[1][0], -.42, L6S[1][1]), 0, 1.12, dict(mata=.16, senyum=-.3, buka=.2 * e, tunduk=.05), v=v)
    v = napas(_ubah("lutut", condong=(.35, 0), kiri=(-1.05, .75, .85), kanan=(1.05, .55, .95)), 1.7 * T, 1.3, 6)
    sosok(m, T, "dosa5", JB + V(L6S[2][0], 0, L6S[2][1]), -.2, v, TINGGI[RAKUS] * 1.45, 0, 0, 0, dict(perut=.15 + .15 * e, buka=.45 * e, senyum=-.5, mata=.5, sedih=.4, tunduk=-.05))
    for i in range(7):                                                         # asap tipis dari jembatan
        z = (.18 * T + i / 7) % 1
        q = JB + V(4 * sin(2.4 * i), .4 + 4.5 * z, 3 * cos(1.9 * i))
        for j in range(3 if np.linalg.norm(q - m.eye) > 4 else 0):
            bola(m, q + (.3 + .5 * z) * V(sin(2 * j + i), .5 * cos(j), cos(2 * j + i)), (.18 + .5 * z) * (1 - z) ** .7 * V(1, .8, 1), CAT, garis=.02, v=(ABU, UBAN, KREM)[j], n=9, b=6)
    r = np.random.default_rng(8).random((4, 40))
    for i in range(40):                                                        # bara dan serpih es berjatuhan
        z = (.16 * T + r[0, i]) % 1
        m.ball(JB + V(13 * (r[1, i] - .5) + .4 * sin(3 * T + i), 6 * (1 - z), 13 * (r[2, i] - .5)), .045, PIJAR, (0, 4, 1)[i % 3], n=5, m=4)


# ---- tiga pintu hitam
PINTU6 = ((-4.6, -11.5), (0, -12.4), (4.8, -11.5))
BUKA6, TUTUP6 = 96.45, 103.05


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


PULANG6 = (100.25, 100.55, 100.05)


def portal6_(m, T):
    """Tiga pintu hitam terbuka. Pride memanggil."""
    langit_(m, T, 3, JB + V(0, 3, -10), .05)
    awan_(m, T, 24, 40, 90, -24, .35, JB)
    _puing(m, T)
    _heroes6(m, T, 1, .25)
    for i, (x, z) in enumerate(PINTU6):
        pintu_hitam(m, T, JB + V(x, 0, z), ease(BUKA6 + .16 * i, BUKA6 + .55 + .16 * i, T), ease(96.95 + .1 * i, 97.3 + .1 * i, T))
    b = bicara(T) if 98.0 < T < 99.72 else 0
    uap_ = ease(100.0, 100.25, T) * (1 - ease(100.75, 101.0, T))
    for i, j in enumerate((HAWA, MALAS, RAKUS)):
        a, e = V(L6S[i][0], 0, L6S[i][1]), V(PINTU6[i][0], 0, PINTU6[i][1] - 1.2)
        bangun = ease(97.0, 97.6, T)
        jalan = ease(PULANG6[i], PULANG6[i] + 1.15, T)
        o = JB + lerp(a, e, jalan)
        if o[2] < JB[2] + PINTU6[i][1] - .45:
            continue
        balik = ease(PULANG6[i] - .35, PULANG6[i], T) if j != MALAS else ease(100.75, 101.1, T) * 0
        yaw = (.2, 0, -.2)[i] + pi * balik
        s = TINGGI[j] * (1.12, 1.12, 1.45)[i]
        if j == MALAS:                                                         # ia berbicara sambil menguap, lalu hanyut mundur
            v = napas(lerp(_ubah("tegak", pinggul=(0, .78, 0), condong=(.55, .30), kiri=(-.55, .55, .55), kanan=(.62, .55, .50)), lerp(KHAS[MALAS], _ubah("tegak", pinggul=(0, 1.0, 0), condong=(-.12, 0), kiri=(-1.0, 2.25, .1), kanan=(.18, 1.82, .62)), uap_), bangun), T, .9, 5)
            dosa5(m, T, MALAS, o + V(0, -.42 * (1 - bangun), 0), 0, 1.12, dict(mata=.24 * (1 - .8 * uap_), buka=max(b, uap_), senyum=-.05, tunduk=-.22 * uap_ + .04), v=v)
        else:
            v0, r0 = pose(cuplik("Crouch_Idle_Loop", T + i))
            h = campur(campur(cuplik("Crouch_Idle_Loop", T + i), cuplik("Idle_Loop", T + i), bangun), cuplik("Walk_Loop", 1.4 * T + i), ease(PULANG6[i] - .15, PULANG6[i] + .1, T))
            vv, rig = pose(h)
            sosok(m, T, f"dosa{j}", o, yaw, vv, s, 0, 0, 0, dict(dict(_rig=rig, senyum=-.2, mata=.6, marah=.6), **(dict(perut=.2) if j == RAKUS else {})))


@di_efek
def e_portal6_(T, eye):
    d = []
    for i, (x, z) in enumerate(PINTU6):
        c = JB + V(x, 0, z + .8)
        d += X.debu_(c, T - BUKA6 - .16 * i, 1.8, T, i) + X.dinding_kejut(c + V(0, .05, 0), T - BUKA6 - .5 - .16 * i, X.UNGU_, 4.5, 1.6, .6, i)
        if T > 97.0:
            d += X.tersedot(JB + V(x, 3.0, z + .2), T, 3.4, X.UNGU_, 26, .9, arah=(0, 0, 1), benih=i, kuat=.6)
    return d


# ---- pintu itu sudah hilang
@lru_cache(None)
def _kejar6():
    ren = aktor("ren", [(100.9, "Sprint_Loop", 0, 1.15), (103.4, "Idle_Loop", 0, 1.2)], [(100.9, -2.6, 6.0, pi), (102.0, -2.0, 0.0, pi), (103.3, -1.4, -7.2, pi), (103.8, -1.3, -8.0, pi), (106, -1.3, -8.0, pi)])
    kaito = aktor("kaito", [(100.9, "Sprint_Loop", .3, 1.2), (101.95, "Sprint_Loop", 0, 1.9), (103.0, "NinjaJump_Start", .1, 1.1), (103.55, "Roll_RM", .2, 1.4), (104.35, "Crouch_Idle_Loop", 0, 1)],
                  [(100.9, 1.6, 8.5, pi), (101.95, 1.4, 5.2, pi), (103.0, .2, -8.2, pi), (103.35, .1, -12.2, pi), (104.1, .1, -17.0, pi), (104.6, .1, -17.8, pi + .0), (106, .1, -17.8, pi)], [(100.9, 0), (103.0, 0), (103.28, 1.5), (103.58, 0), (106, 0)])
    lin = aktor("lin", [(100.9, "Sprint_Loop", .2, 1.05), (103.7, "Idle_Loop", 0, 1.2)], [(100.9, -5.0, 7.4, pi), (103.5, -4.4, -4.8, pi), (104, -4.4, -5.4, pi), (106, -4.4, -5.4, pi)])
    return ren, kaito, lin


def kejar6_(m, T):
    """Ren berlari. Kaito berlari lebih cepat. Tetapi pintunya sudah hilang."""
    langit_(m, T, 3, JB + V(0, 3, -8), .03)
    awan_(m, T, 24, 40, 90, -24, .35, JB)
    _puing(m, T)
    for i, (x, z) in enumerate(PINTU6):                                        # pintu menyusut menjadi satu garis lalu padam
        w = 1 - ease(102.75 + .10 * i, TUTUP6 + .12 * i, T)
        if w > .02:
            pintu_hitam(m, T, JB + V(x, 3.1 * (1 - w), z), 1.0, w, max(.03, w))
        t = T - TUTUP6 - .12 * i
        if 0 < t < .9:
            for j in range(10):
                a = 2 * pi * j / 10
                m.ball(JB + V(x + 2.4 * t * sin(a), 3.0 + 2.4 * t * cos(a) - 1.5 * t * t, z), .10 * (1 - t / .9), PIJAR, 1, n=6, m=4)
    ren, kaito, lin = _kejar6()
    g = dict(marah=.9, buka=.55, mata=1.0, senyum=-.5)
    x = ease(103.4, 103.9, T)
    ren.gambar(m, T, JB, .02, dict(g, sedih=.5 * x, marah=.9 - .5 * x))
    lin.gambar(m, T, JB, 1.0, dict(g, sedih=.5 * x, marah=.9 - .5 * x))
    kaito.gambar(m, T, JB, .02, dict(g, sinar=.8 * (1 - x), sedih=.4 * x))
    if 101.95 < T < 103.6:                                                     # jejak kecepatan biru
        for h, w in ((.6, 4), (1.5, 7), (2.5, 4)):
            for i in range(9):
                a, b = kaito.letak(T - .028 * i), kaito.letak(T - .028 * (i + 1))
                p, q = JB + a[:3] + V(0, h, 0), JB + b[:3] + V(0, h, 0)
                if np.linalg.norm(p - m.eye) > 1.2:
                    m.rod(p, q, .075 * (1 - i / 9), PIJAR, w, 6)


@di_efek
def e_kejar6_(T, eye):
    ren, kaito, lin = _kejar6()
    d = []
    for i in range(9):
        t0 = 101.95 + .14 * i
        d += X.debu_(JB + kaito.letak(t0)[:3] * V(1, 0, 1), T - t0, 1.0, T, i, n=10)
    for i, (x, z) in enumerate(PINTU6):
        d += X.cincin_suar(JB + V(x, 3.0, z), T - TUTUP6 - .12 * i, 3.2, X.UNGU_, .6, .05)
    return d + X.debu_(JB + V(.1, 0, -14.5), T - 103.62, 1.7, T, 11)


def sadar6_(m, T):
    """Itu baru tiga dari mereka, kata Kaito. Dan kita nyaris tidak selamat."""
    langit_(m, T, 3, JB + V(0, 3, -12), .02)
    awan_(m, T, 24, 40, 90, -24, .35, JB)
    _puing(m, T)
    b = bicara(T) if 105.2 < T < 106.52 or 107.3 < T < 108.6 else 0
    u = ease(105.0, 105.7, T)
    e = .5 + .5 * sin(5.5 * T)
    tegak = lambda c, k: _ubah("tegak", pinggul=(0, 1.31, 0), condong=c, kiri=(-.50, .98, .16), kanan=k, arah=(.10, -.92, .38))
    v = napas(lerp(_ubah("lutut", kanan=(.50, .80, .40), arah=(.2, -.5, .8)), tegak((.10, .03), (.52, 1.00, .22)), u), 1.5 * T, 1.3, 1)
    sosok(m, T, "kaito", JB + V(.1, 0, -15.6), pi - (pi - .22) * ease(105.0, 105.5, T), v, 1.05, 0, 0, .02, dict(buka=b, mata=.85, marah=.25, sedih=.75, senyum=-.45, tunduk=.03, lirik=(.3 * sin(.8 * T), 0)), (0, -.35, -.6))
    sosok(m, T, "ren", JB + V(-2.5, 0, -17.0), .55, napas(tegak((.16, -.04), (.54, 1.0, .25)), 1.7 * T, 1.4, 2), 1.05, 0, 0, .02, dict(sedih=.4, marah=.4, buka=.25 * e, senyum=-.4, tunduk=.05))
    sosok(m, T, "lin", JB + V(2.7, 0, -17.2), -.5, napas(_ubah("tegak", condong=(.14, .05), kiri=(-.48, 1.0, .2), kanan=(.62, 1.45, .45), arah=(.04, 1, .05)), 1.6 * T, 1.4, 3), 1.05, 0, 0, 1.0, dict(sedih=.45, marah=.3, buka=.25 * (1 - e), senyum=-.4))
    t = max(0, T - 106.6)                                                      # Nib keluar dari balik pagar batu
    w = ease(106.4, 107.8, T)
    _nib(m, T, JB + V(6.2 - 1.9 * w, 0, -8.8 - 2.6 * w), pi + .5, campur(cuplik("Crouch_Fwd_Loop", 1.2 * T), cuplik("Idle_Loop", T), ease(107.6, 108.0, T)), 0, dict(sedih=.7, telinga=.25, mata=1.3))


# ############################################################ babak 6: langit yang salah warna
NH = HE + V(0, 0, -6.6)


def _empat_tebing(m, T, tunjuk=1.0, kaget=0.0):
    for i, (x, z) in enumerate(((-2.9, 2.6), (3.1, 2.8), (1.7, 3.6))):
        q = NH + V(x, 0, z)
        if np.linalg.norm(q + V(0, 1.7, 0) - m.eye) > 1.6:
            main(m, T, TIGA_[i], q, pi, "Idle_Loop", .8 * T + i, 1.05, (.02, .02, 1.0)[i], dict(mata=1.0 + .2 * kaget, marah=.25, sedih=.35 * kaget, senyum=-.25, buka=.25 * kaget, tunduk=-.02))

    def v_(v):
        v = v.copy()
        v[15:18] = lerp(v[15:18], V(.55, 1.98, 1.35), tunjuk)
        return v
    _nib(m, T, NH, pi, "Idle_Loop", T, dict(telinga=.25 + .1 * sin(3 * T), sedih=.9, mata=1.35, buka=.25 * kaget + .1, tunduk=-.05), v=v_)


def tunjuk6_(m, T):
    """Nib menunjuk ke kaki langit."""
    u = ease(109.6, 110.9, T)
    langit_(m, T, 4 if T > 0 else 3, NH + V(0, 2, -5), .10 + .30 * u)
    _empat_tebing(m, T, ease(109.25, 109.65, T), u)
    abu_api(m, T, NH + V(0, -1, -1), 7, 46, 0, 1.0, 7.0, .25)


def _kebakaran(m, T, kuat=1.0, n=44, besar=1.0):
    P, r, s = HUTAN
    k = np.argsort(-P[:, 2])[:n]
    p, h = [], []
    q = np.random.default_rng(17).random((5, n, 5))
    for a, i in enumerate(k):
        g = .85 + .55 * s[i]
        for j in range(5):
            b = 2 * pi * q[0, a, j]
            R = (5.0 + 6.5 * q[1, a, j]) * g if j < 3 else 1.5
            p.append(HE + P[i] + V(R * sin(b), (29 + 15 * q[2, a, j] if j < 3 else 4 + 22 * q[2, a, j]) * g, R * cos(b)))
            h.append((5.4 + 5.0 * q[3, a, j]) * g * besar * kuat)
    p, h = np.array(p), np.array(h)
    ok = np.linalg.norm(p - m.eye, axis=1) > 13
    nyala(m, p[ok], h[ok], .55 * T, 5, warna=0)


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


def langit6_(m, T):
    """Warna langitnya salah."""
    langit_(m, T, 4, HE + V(0, 10, -120), .0)
    _asap_hutan(m, T)
    _kebakaran(m, T, 1.0, 40)
    _empat_tebing(m, T, 1.0, 1.0)
    abu_api(m, T, NH + V(0, -2, -8), 12, 70, 0, 1.2, 10.0, .25)


@di_efek
def e_langit6_(T, eye):
    return X.suar_diam(HE + V(0, 4, -190), 95, X.rupa_warna((1, .42, .10), (.7, .12, .02)), .30)


def hutan6_(m, T):
    """Hutan elf terbakar."""
    langit_(m, T, 4, HE + V(0, 10, -120), .0)
    _asap_hutan(m, T, 14)
    _kebakaran(m, T, 1.0, 52, 1.15)
    w = ease(115.2, 116.4, T)                                                  # Amarah berdiri di tengah api
    if w > .02:
        o = HE + V(4.0, -34, -104)
        sosok(m, T, "dosa1", o, .05, napas(KHAS[MURKA], .6 * T, .8), 11.5, 0, 0, 0, dict(buka=.25 + .65 * denyut(116.2, 118.2, T), mata=1.0, tunduk=.10 - .25 * denyut(116.2, 118.2, T)))
    abu_api(m, T, np.asarray(m.eye) + V(0, -4, -14), 13, 90, 0, 1.3, 11.0, .22)


@di_efek
def e_hutan6_(T, eye):
    d = X.suar_diam(HE + V(0, 2, -185), 100, X.rupa_warna((1, .42, .10), (.7, .12, .02)), .26)
    o = HE + V(4.0, -34, -104)
    s = 11.5
    if T < 115.5:
        return d
    d += [("pyrolux_tongue", X.pita(22), dict(X.BARA_, em_origin=o + V(0, .95 * s, -2), em_y=V(0, 1, 0), seed=7, time=1.1 * T, shape=1, shape_size=(.55 * s, 0, .50 * s), height=1.25 * s, height_var=.5, width=.45 * s, speed=1.0, heat=1.0, flame_opacity=.25, near_fade=.05, pixel_angle=.0012, emission=1.15 * ease(115.2, 116.4, T)))]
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


def kaki_(r, dasar=JB):
    return lambda T: dasar + r.letak(T)[:3]



def _ikut(f, *k):
    """Kamera yang ikut sesuatu yang berjalan: f(T) = titik acuannya."""
    return [(t, tuple(f(t) + V(*e)), tuple(f(t) + V(*q)), fv, b) for t, e, q, fv, b in di(V(0, 0, 0), *k)]


_k = kaki_
_a6 = _serbu6()
_b6 = _semua6()
SHOTS = (
    bidik("pintu6_", di(KL, (0, (.55, 1.05, 20.6), (-.05, 1.65, 25.2), 55, -4), (1.6, (1.6, 1.0, 15.6), (-.05, 1.5, 19.6), 54, -2), (3.2, (4.4, 1.0, 9.6), (0, 1.15, 13.6), 54, 2), (4.8, (4.3, 1.1, 10.4), (0, 1.35, 13.3), 53, 2), (6.2, (3.6, 1.4, 17.0), (-.1, 1.6, 12.0), 56, -1), (7.7, (1.9, 1.5, 18.0), (-.1, 2.0, 10), 56, -2), (9.15, (1.2, 1.7, 17.6), (0, 2.2, 9.5), 54, -2)), "kuil6", tuple(KL + V(0, 0, 14)), 26, .05),
    bidik("bertiga6_", di(KL, (9.1, (-2.7, 2.35, 13.1), (-1.9, 2.75, 9.3), 42, -3), (9.8, (-1.6, 2.5, 12.6), (-1.6, 2.85, 9.2), 42, -1), (10.42, (.3, 2.55, 12.0), (.0, 2.9, 8.7), 43, 0), (11.15, (.8, 2.55, 11.9), (.15, 2.9, 8.7), 42, 1), (11.72, (2.3, 2.6, 12.2), (1.75, 2.8, 9.3), 43, 2), (12.35, (2.9, 2.6, 12.7), (1.85, 2.8, 9.3), 43, 3)), "kuil6", tuple(KL + V(0, 0, 9)), 12, .10),
    bidik("gasp6_", di(NG, (12.3, (-2.0, 1.8, -6.0), (.35, 1.6, -.5), 48, 2), (14.6, (-1.3, 1.9, -5.6), (.35, 2.0, -.5), 50, 0), (18.15, (-.4, 1.9, -5.0), (.3, 2.0, -.5), 50, -2)), "kuil_", tuple(NG), 14, .10),
    bidik("guru6_", di(BT5, (18.1, (-1.6, 3.7, 6.6), (1.2, 3.6, 2.0), 46, 2), (19.8, (-.6, 3.6, 7.0), (1.3, 3.5, 2.4), 47, 0), (21.4, (.5, 4.2, 7.2), (1.6, 3.5, 2.6), 46, -1), (22.5, (.4, 5.7, 9.4), (1.2, 3.2, 2.6), 49, -2), (23.85, (-1.2, 5.6, 14.0), (.5, 2.7, 3.4), 52, -3)), "kuil6", tuple(BT5 + V(0, 0, 4)), 18, .07),
    bidik("jalan6_", _ikut(_jalan6, (23.8, (2.9, 1.5, -8.2), (0, 2.6, 0), 56, 3), (25.4, (.6, 1.3, -7.0), (0, 2.8, 0), 56, 0), (26.4, (-1.0, 1.4, -5.8), (0, 2.6, 0), 54, -1), (27.5, (-1.7, 1.7, -4.9), (0, 2.45, 0), 52, -2)), "jurang", tuple(JB + V(0, 0, 60)), 28, .05),
    bidik("tigadosa6_", di(JB, (27.4, (.8, 4.4, 63.5), (0, 3.4, 40), 58, -2), (28.6, (.2, 3.8, 34.0), (0, 2.6, 0), 58, 0), (29.8, (-1.4, 2.2, 3.2), (-2.6, 2.5, -6), 52, 2), (30.6, (-2.4, 2.1, -.2), (-3.3, 2.6, -6), 48, 1), (31.5, (-.2, 2.1, .6), (0, 2.7, -5.5), 48, 0), (32.6, (2.4, 1.9, 3.0), (3.6, 3.0, -6), 54, -2), (33.35, (1.8, 2.1, 4.4), (3.0, 2.8, -6), 56, -3)), "jurang", tuple(JB + V(0, 0, -4)), 22, .05, (), ((27.6, 29.6),)),
    bidik("hadap6_", di(JB, (33.3, (-1.3, 2.5, -2.4), (-3.5, 2.65, -6), 44, 3), (34.75, (-2.4, 2.6, -1.9), (-3.4, 2.65, -6), 45, 1)), "jurang", tuple(JB), 26, .07),
    bidik("hadap7_", di(JB, (34.85, (-.9, 2.2, 15.4), (-.2, 2.2, -2), 58, 3), (37.0, (3.0, 3.2, 16.6), (-.1, 2.0, -2), 58, -2)), "jurang", tuple(JB), 26, .05),
    bidik("serbu6_", busur((36.9, JB, 344, 16.0, 1.6, JB + V(0, 2.5, 0), 58, -3), (37.7, JB + V(0, 0, -.6), 352, 13.6, 1.6, JB + V(0, 2.6, -1.0), 58, -2), (38.7, JB + V(0, 0, -.8), 366, 12.6, 2.0, JB + V(0, 2.5, -1.4), 58, 0), (39.9, JB, 382, 14.2, 3.6, JB + V(0, 1.8, -.4), 60, 2), (41.0, JB, 396, 17.0, 5.8, JB + V(0, 1.4, .4), 60, 3)), "jurang", tuple(JB), 26, .04, ((36.9, 37.8), (38.8, 40.9)), ((37.9, 38.65),)),
    bidik("sentuh6_", di(RSENT, (40.85, (7.6, 2.4, 1.4), (0, 2.5, -1.1), 48, 3), (41.9, (6.0, 2.7, .3), (0, 2.8, -.75), 45, 0), (43.0, (4.0, 2.85, -1.9), (-.05, 2.9, -.3), 44, -3)), "jurang", tuple(RSENT), 12, .10),
    bidik("mimpi6_", di(MP, (42.95, (2.7, 2.7, 5.0), (0, 2.8, 8.3), 46, 3), (43.5, (4.4, 2.6, 5.6), (0, 2.6, 7.8), 49, 2), (44.4, (7.4, 2.5, 9.0), (0, 2.1, 6.3), 55, 1), (45.7, (4.8, 3.4, 15.0), (0, 1.7, 3.2), 56, 0), (47.6, (1.4, 3.9, 15.8), (0, 1.5, 1.6), 55, -1), (49.8, (-2.4, 3.2, 14.0), (0, 1.8, 3.2), 53, -2)), "mimpi", tuple(MP + V(0, 0, 3)), 24, .07),
    bidik("lambat1_", _ikut(lambda t: JB + _kaito_lambat(t) * V(.5, 1, 1), (49.75, (2.6, 1.3, -8.0), (0, 1.8, 0), 58, 4), (50.8, (4.2, 1.4, -5.4), (0, 1.8, -.4), 58, 2), (51.7, (5.4, 1.7, -2.0), (0, 2.0, -.8), 56, 0), (53.05, (5.8, 2.2, .8), (0, 2.3, -2.2), 56, -2)), "jurang", tuple(JB + V(0, 0, 4)), 30, .04, ((49.8, 51.9),)),
    bidik("lambat2_", di(JB, (53.0, (2.9, 3.3, -10.2), (0, 2.9, -3.0), 48, -3), (53.9, (2.2, 3.4, -10.6), (0, 2.9, -3.1), 48, -2), (54.7, (-3.4, 3.3, -9.8), (0, 2.9, -3.6), 49, -1), (55.7, (-6.2, 3.0, -7.0), (0, 2.8, -4.4), 50, 0), (57.1, (-6.6, 2.8, -3.6), (0, 2.8, -4.4), 50, 1)), "jurang", tuple(JB + V(0, 0, -4)), 18, .06, (), ((53.0, 56.9),)),
    bidik("lambat3_", di(JB, (57.08, (-1.8, 2.4, 22.5), (.4, 2.4, 2.0), 54, -2), (57.8, (-2.4, 2.0, 22.8), (.8, 2.0, 12.0), 54, 1), (59.15, (-1.6, 2.2, 21.4), (1.0, 1.8, 17.2), 50, 3)), "jurang", tuple(JB + V(0, 0, 12)), 26, .05, ((57.1, 57.8),)),
    bidik("lin6_", di(JB, (59.0, (1.8, 1.9, 1.2), (0, 3.0, 7.5), 56, 4), (59.9, (3.4, 1.9, -.4), (0, 4.0, 7.2), 58, 1), (60.7, (6.4, 2.6, 4.4), (0, 3.9, 0), 62, -1), (61.7, (4.4, 2.4, 3.2), (0, 3.4, -8), 58, -2), (63.3, (2.0, 2.9, .4), (0, 3.2, -8), 50, -1), (64.65, (.8, 3.0, -.4), (0, 3.4, -8), 48, 1)), "jurang", tuple(JB), 28, .04),
    bidik("muntah6_", di(JB, (64.6, (-3.4, 2.2, 13.4), (.3, 2.9, -4), 56, -4), (65.5, (-3.0, 2.3, 14.4), (.1, 2.5, 2), 57, -1), (66.3, (-3.4, 2.0, 21.0), (0, 2.2, 11.0), 57, 2), (67.15, (-4.4, 1.7, 22.6), (0, 1.7, 16.5), 54, 3)), "jurang", tuple(JB + V(0, 0, 4)), 32, .04, ((65.4, 66.8),)),
    bidik("pamit6_", di(MP, (67.1, (7.4, 2.2, 7.8), (0, 2.0, 7.0), 50, 3), (68.6, (6.2, 2.0, 7.2), (0, 1.9, 7.1), 50, 0), (69.4, (2.8, 2.5, 5.2), (0, 2.75, 8.1), 44, -1), (71.4, (2.2, 2.65, 5.0), (0, 2.85, 8.2), 42, -2)), "mimpi", tuple(MP + V(0, 0, 7)), 14, .10),
    bidik("belah1_", di(MP, (71.35, (1.7, 1.5, 12.6), (.1, 2.7, 6.6), 54, 3), (72.0, (1.3, 1.6, 12.6), (.1, 3.4, 5.6), 58, 0), (72.72, (.7, 2.0, 12.2), (.2, 4.6, 5.2), 62, -2)), "mimpi", tuple(MP + V(0, 0, 6)), 18, .05),
    bidik("belah2_", di(JB, (72.7, (3.6, 2.2, -4.6), (-3.0, 2.2, -.3), 54, -3), (73.3, (4.8, 1.9, -4.4), (-3.0, 2.1, -1.4), 56, 0), (74.1, (5.6, 2.1, -3.0), (-3.0, 2.2, -5.4), 58, 2), (75.0, (3.0, 2.4, 1.6), (-3.0, 1.9, -7.4), 58, 3)), "jurang", tuple(JB + V(-3, 0, -4)), 18, .05, (), ((73.05, 73.45),)),
    bidik("salju6_", di(JB, (74.85, (-2.3, 2.9, -2.6), (0, 2.75, 1.2), 44, 2), (76.2, (-1.2, 3.3, -3.2), (0, 3.2, 1.2), 46, 0), (77.15, (3.0, 4.6, .4), (0, 2.6, -5.2), 54, -1), (78.6, (3.2, 2.7, -.4), (0, 2.2, -6), 50, 0), (80.4, (1.2, 2.3, -1.2), (0, 2.1, -6), 47, 2)), "jurang", tuple(JB + V(0, 0, -3)), 20, .06),
    bidik("lagi6_", di(JB, (80.35, (.9, 2.7, 3.3), (.05, 2.85, 6.7), 40, 3), (81.4, (.3, 2.6, 1.6), (0, 2.9, 6.7), 44, 1), (82.95, (-.6, 2.5, .6), (0, 3.1, 6.7), 48, -1)), "jurang", tuple(JB), 26, .08),
    bidik("lagi7_", di(JB, (82.95, (2.7, 3.4, 11.2), (0, 3.0, -5), 54, -3), (83.55, (2.6, 3.2, 6.0), (0, 3.1, -8), 52, -1), (84.8, (1.4, 3.3, 1.2), (0, 3.1, -8), 50, 2)), "jurang", tuple(JB), 26, .05),
    bidik("semua1_", busur((84.75, JB, 334, 13.4, 1.9, JB + V(0, 2.5, -1.0), 60, 4), (85.62, JB, 362, 12.6, 1.8, JB + V(.2, 2.5, -1.2), 60, 1), (86.6, JB, 396, 13.4, 3.4, JB + V(.4, 2.2, -.8), 60, -1), (87.5, JB, 428, 15.0, 5.0, JB + V(.6, 2.2, -.4), 60, 1), (88.12, JB, 444, 15.6, 5.6, JB + V(0, 2.0, 0), 60, 3)), "jurang", tuple(JB), 28, .03, ((84.8, 88.1),)),
    bidik("semua2_", busur((88.05, JB, 324, 21.0, 7.6, JB + V(0, 1.6, 0), 62, -2), (88.9, JB, 340, 13.4, 2.4, JB + V(0, 2.2, 0), 60, -1), (89.9, JB, 376, 12.8, 3.0, JB + V(0, 2.3, 0), 61, 1), (91.1, JB, 398, 20.0, 9.5, JB + V(0, 1.0, 0), 64, 3)), "jurang", tuple(JB), 34, .03, (), ((88.9, 90.0),)),
    bidik("enam6_", di(JB, (91.05, (-6.4, 8.4, 16.0), (0, 1.0, 0), 60, -3), (92.8, (-3.0, 3.8, 14.4), (0, 1.6, 0), 58, 0), (95.7, (2.8, 3.0, 14.2), (.1, 1.7, 0), 57, 3)), "jurang", tuple(JB), 26, .05),
    bidik("portal6_", di(JB, (95.6, (-5.0, 2.0, 3.6), (0, 2.8, -10), 58, -3), (97.4, (-2.4, 2.0, 2.4), (.2, 3.4, -11), 58, 0), (98.6, (-1.9, 2.3, -.9), (-.65, 2.5, -7), 48, 1), (100.3, (-1.3, 2.4, -1.2), (-.65, 2.6, -7), 47, 0), (101.15, (-1.2, 2.6, .4), (-.4, 2.8, -9), 54, -1)), "jurang", tuple(JB + V(0, 0, -6)), 24, .05),
    bidik("kejar6_", di(JB, (101.1, (1.0, 2.2, -4.2), (0, 2.0, 6.5), 54, 4), (102.0, (3.8, 2.0, -7.8), (.4, 2.0, 1.6), 60, 1), (102.9, (6.8, 2.3, -10.4), (.2, 2.3, -8.8), 60, -1), (103.7, (5.6, 2.4, -10.8), (.1, 1.9, -14.6), 58, -2), (105.25, (3.2, 2.6, -11.8), (0, 1.7, -17), 54, -1)), "jurang", tuple(JB + V(0, 0, -6)), 30, .04, ((101.9, 103.6),)),
    bidik("sadar6_", di(JB, (105.2, (1.7, 2.5, -11.6), (.15, 2.6, -15.6), 44, 2), (106.6, (1.0, 2.5, -11.2), (.1, 2.6, -15.4), 44, 0), (109.1, (-1.4, 2.6, -8.2), (.4, 2.2, -14.6), 50, -3)), "jurang", tuple(JB + V(0, 0, -13)), 16, .09),
    bidik("tunjuk6_", di(NH, (109.05, (-5.2, 1.9, -2.8), (0, 1.9, .3), 46, 3), (110.2, (-4.2, 1.9, -4.0), (0, 1.95, .2), 47, 0), (111.2, (-2.6, 2.1, -5.4), (.05, 2.1, .5), 48, -2)), "kebakar", tuple(NH), 14, .09),
    bidik("langit6_", di(NH, (111.15, (1.2, 5.0, 9.6), (.2, 2.4, -4), 56, -2), (112.2, (.6, 6.6, 9.0), (.1, .8, -14), 60, 0), (113.55, (0, 9.6, 6.4), (0, .6, -14), 62, 2)), "kebakar", tuple(NH), 30, .03),
    bidik("hutan6_", di(HE, (113.5, (-16, 12, -14), (-4, -8, -110), 60, 4), (115.2, (-6, 10, -34), (3, -11, -110), 60, 1), (118.5, (3.0, 6, -48), (4.0, -12, -110), 58, -2)), "kebakar", tuple(HE + V(0, -20, -110)), 60, .02),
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
    (0.12, "step"), (0.52, "step"), (0.92, "step"), (1.32, "step"), (1.72, "step"), (2.12, "step"), (2.52, "step"), (3.14, "thump"),
    (7.5, "step"), (7.62, "step"), (7.74, "step"), (12.02, "chime"), (23.95, "step"), (24.45, "step"), (24.95, "step"), (25.45, "step"),
    (25.95, "step"), (36.95, "step"), (37.15, "step"), (37.3, "pass"), (37.35, "step"), (37.55, "step"), (37.75, "step"), (38.45, "crack"),
    (38.45, "thump"), (39.62, "thump"), (39.72, "thump"), (41.86, "chime"), (41.98, "chime"), (49.92, "step"), (50.05, "pass"), (50.1, "step"),
    (50.28, "step"), (50.46, "step"), (50.64, "step"), (50.82, "step"), (51.0, "step"), (51.1, "pass"), (51.18, "step"), (51.36, "step"),
    (51.54, "step"), (51.72, "step"), (57.02, "crack"), (57.02, "thump"), (57.14, "pass"), (59.15, "pass"), (59.5, "chime"), (59.75, "pass"),
    (59.92, "chime"), (60.09, "pass"), (60.26, "chime"), (60.43, "pass"), (60.6, "chime"), (62.8, "thump"), (65.42, "thump"), (66.2, "crack"),
    (72.74, "thump"), (73.12, "crack"), (73.12, "thump"), (74.24, "thump"), (75.9, "chime"), (77.0, "chime"), (77.75, "chime"), (81.75, "chime"),
    (83.0, "pass"), (83.52, "thump"), (84.56, "thump"), (85.25, "thump"), (85.62, "thump"), (86.02, "thump"), (86.6, "thump"), (86.75, "pass"),
    (87.02, "thump"), (87.52, "thump"), (88.2, "step"), (88.36, "step"), (88.52, "step"), (88.68, "step"), (89.3, "crack"), (89.3, "thump"),
    (101.1, "step"), (101.31, "step"), (101.52, "step"), (101.73, "step"), (101.94, "step"), (102.0, "pass"), (102.08, "step"), (102.2, "step"),
    (102.32, "step"), (102.44, "step"), (102.56, "step"), (102.68, "step"), (102.8, "step"), (103.62, "thump"), (115.55, "thump"),
]


scene = Scene(length=118.5, fps=30, music=0.0, audio_start=0, shots=SHOTS, world=dunia, animate=animate, cast=tuple(K_.SPEC[k] for k in ("ren", "kaito", "guru", "lin")), shader=(Path(__file__).resolve().parent / "salju.glsl").read_text(encoding="utf-8"), cues=CUES)
