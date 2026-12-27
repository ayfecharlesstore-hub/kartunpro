"""The Last War Between Ninja and Samurai (Part 5): tujuh dosa besar menaklukkan negeri para monster, dan seekor goblin kecil membawa kabur rencana mereka. Cerita fiksi, serius.
Tempat: lembah monster (0,0,-1000), perkemahan orc (1500,0,-1000), gua emas troll (3000,0,-1000), tebing harpy (4500,0,-1000), benteng minotaur (6000,0,-1000), padang naga (7500,0,-1000), rawa ogre (9000,0,-1000), kuil di atas awan (0,0,1000)."""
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


# ############################################################ babak 1: tujuh bintang, tujuh tuan
import vfx as X

EFEK = {}                                                                      # efek ledakan tiap adegan: nama -> fungsi(T, eye)


def di_efek(f):
    EFEK[f.__name__[2:]] = f
    return f


def _meteor(m, T, p, d, w, R=1.0, ekor=1.0, j=0):
    m.ball(p, .62 * R, PIJAR, w, n=11, m=8)
    m.ball(p + .1 * R * d, .40 * R, PIJAR, 7, n=9, m=7)
    tanduk(m, p + .2 * R * d, d, V(0, 0, 0), 1.0 * R, .34 * R, PLUM, 5, 6, .05 * R)
    for i in range(9):
        q = p - d * R * (1.0 + 1.5 * i) * ekor
        m.rod(q, q - d * 1.5 * R * ekor, .46 * R * (1 - i / 9), PIJAR, w, 7)
    for i in range(6):
        q = p - d * R * (2 + 3.2 * ((1.9 * T + i / 6 + .13 * j) % 1) * 2.5) + .7 * R * V(sin(7 * i), cos(5 * i), sin(3 * i))
        bara(m, q[None], .20 * R, w)


def _sasar(j):
    return MN + V(KAWAH[j][0], 0, KAWAH[j][1])


HANTAM = [2.42 + .15 * ((3 * j) % 7) for j in range(7)]
_DATANG = unit(V(-.24, -.74, .30))
WS = {0: X.API_, 1: X.MAWAR_, 2: X.rupa_warna((1, .16, .08)), 3: X.EMAS_, 4: X.ES_, 5: X.HIJAU_, 7: X.BAJA_}
WARNA_X = [WS[w] for w in SINAR]


def kunang(m, T, c, r=22, n=60, benih=2):
    q = np.random.default_rng(benih).random((4, n))
    p = c + np.stack((r * (2 * q[0] - 1) + np.sin(.9 * T + 9 * q[3]), .4 + 5 * q[1] + .5 * np.sin(1.3 * T + 7 * q[2]), r * (2 * q[2] - 1) + np.cos(.8 * T + 5 * q[0])), 1)
    ok = np.linalg.norm(p - m.eye, axis=1) > 1.5
    bara(m, p[ok], (.045 * (.5 + .5 * np.sin(3 * T + 20 * q[3])) + .015)[ok], 5)


def jatuh5_(m, T):
    """Tujuh bintang jatuh di negeri para monster."""
    k = max(0, 1 - 4 * min(abs(T - h) for h in HANTAM))
    langit_monster(m, T, MN + V(0, 8, 0), .04 + .22 * k)
    bulan_dua(m, T)
    for j in range(7):
        d = unit(_DATANG + .10 * V(sin(2 * j), 0, cos(3 * j)))
        t = HANTAM[j] - T
        c = _sasar(j)
        if t > 0:
            _p = lambda q: c * V(1, 1, 1) - V(.60 * (c[0] - MN[0]) * min(1.0, q / 2.4), 0, 0) - d * 17 * q     # tujuh bintang datang berdekatan, lalu menyebar
            p = _p(t)
            d = unit(p - _p(t + .05))
            _meteor(m, T, p, d, SINAR[j], 2.7, 1.5, j)
        else:
            t = -t
            if t < .45:
                m.rod(c, c + V(0, 40 * (1 - .5 * t), 0), 1.1 * (1 - t / .45) + .02, PIJAR, SINAR[j], 9)
                m.rod(c, c + V(0, 40 * (1 - .5 * t), 0), .55 * (1 - t / .45) + .01, PIJAR, 7, 9)
            for i in range(9):
                a = 2 * pi * i / 9 + j
                tanduk(m, c + V(1.9 * sin(a), -.25, 1.9 * cos(a)), unit(V(.75 * sin(a), .8, .75 * cos(a))), V(0, 0, 0), (1.0 + .5 * sin(5 * i)) * ease(0, .15, t), .36, (PLUM, NAVY)[i % 2], 4, 5, .04)
    kena = ease(HANTAM[0], HANTAM[0] + .25, T)
    for i, (n, x, z, s, yaw) in enumerate((("orc", -3.3, 15.5, 1.18, 2.9), ("troll", 4.7, 13.5, 1.62, 3.4), ("goblin", .7, 17.0, .66, 3.1), ("goblin", 1.9, 16.2, .60, 3.3), ("minotaur", -7.5, 9.5, 1.5, 2.8), ("ogre", 9.5, 7.5, 1.6, 3.5))):
        klip = ("Sword_Idle", "Zombie_Idle_Loop", "Idle_Loop", "Idle_Loop", "Sword_Idle", "Zombie_Idle_Loop")[i]
        main(m, T, n, MN + V(x, 0, z + .5 * kena), yaw, klip, T + i, s, 1.0, dict(tunduk=-.62 + .25 * kena, buka=.5, rupa=i, telinga=.6 * kena))
    kunang(m, T, MN + V(0, 0, 10))


@di_efek
def e_jatuh5_(T, eye):
    d = []
    for j in range(7):
        t = T - HANTAM[j]
        c = _sasar(j)
        if t > 0:
            d += X.dinding_kejut(c, t, WARNA_X[j], 8.0, 3.2, .7, j) + X.ledakan_(c, t, 2.3, T, j in (0, 2), j) + X.pukulan(c + V(0, 1, 0), t, 3.2, WARNA_X[j], MN[1], 30, benih=j) + X.tanah_retak(c, t, WARNA_X[j], 4.6, 9.0, j)
    return d


# pose khas tiap dosa (dipakai saat mereka berdiri diam)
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


BK = MN + V(0, 0, 44.0)
_URUT = ((0, 0, 0, SOMBONG), (-1.95, .75, 2.2, MURKA), (2.0, .75, 2.0, HAWA), (-3.85, 2.3, 4.4, SERAKAH), (3.75, 1.7, 4.4, RAKUS), (-.55, 3.7, 6.6, DENGKI), (1.75, 3.7, 6.6, MALAS))


def _bukit_batu(m):
    for z, y, w in ((2.6, .75, 9.0), (5.0, 1.7, 13.0), (7.6, 3.7, 9.0)):
        for i in range(5):
            x = w * (i / 4 - .5)
            kotak(m, BK + V(x, .5 * y - .3, -z - .15 * sin(3 * i)), (w / 4 * 1.12, y + .6, 2.9), CAT, (NAVY, TIRUS)[i % 2], rot(.10 * sin(5 * i + z)), .05)


def pagi5_(m, T):
    """Paginya, setiap monster di sana sudah punya tuan baru."""
    langit_(m, T, 8, BK + V(0, 5, -4), .05)
    _bukit_batu(m)
    for x, y, z, j in _URUT:
        dosa5(m, T, j, BK + V(x, y + .6, -z), .04 * x, 1.12, dict(tunduk=-.05))
    q = np.random.default_rng(5).random((4, 230))
    p = np.stack((38 * (q[0] - .5), 0 * q[0], 5.5 + 32 * q[1]), 1)
    yaw = hadap_ke(p, V(0, 0, -4))
    turun = 4.75 + .040 * p[:, 2]                                              # berlutut bergelombang dari depan ke belakang
    for i, n in enumerate(("orc", "goblin", "minotaur", "orc", "troll", "ogre")):
        k = np.arange(len(p)) % 6 == i
        a = k & (T < turun)
        bala(m, n, BK + p[a], yaw[a], "siaga" if n != "troll" else "diam", T, i, sela=6.0)
        bala(m, n, BK + p[k & ~a], yaw[k & ~a], "lutut", .4 * T, i, sela=6.0)
    kunang(m, T, BK + V(0, 0, 12), 16, 30)


def _jalan_dosa(T):
    return MN + V(0, 0, 30.0 + 2.05 * (T - 8.3))


FORMASI = ((0, .4, SOMBONG, "Walk_Formal_Loop"), (-1.75, -1.6, MURKA, "Zombie_Walk_Fwd_Loop"), (1.65, -1.2, HAWA, "Walk_Formal_Loop"), (-3.25, -3.6, SERAKAH, "Walk_Loop"), (3.35, -3.4, RAKUS, "Walk_Loop"), (-.75, -5.0, DENGKI, "Zombie_Walk_Fwd_Loop"), (1.15, -5.4, MALAS, None))
MASUK = [11.70 + .19 * j for j in range(7)]                                    # pecahan mahkota masuk ke dahi tiap dosa


def _pecahan_besar(m, T, p, Q, j, s=1.0):
    pecahan(m, p, Q, T, SINAR[j], 3.4 * s)


def tujuh5_(m, T):
    """Mereka adalah tujuh pecahan sang raja iblis."""
    langit_monster(m, T, _jalan_dosa(T) + V(0, 5, -4), .05)
    bulan_dua(m, T)
    o = _jalan_dosa(T)
    for i, (x, z, j, klip) in enumerate(FORMASI):
        c = o + V(x, 0, z)
        u = ease(MASUK[i] - .75, MASUK[i], T)
        nyala_ = ease(MASUK[i] - .05, MASUK[i] + .15, T)
        r = dict(mata={6: .24, 4: .72, 0: .62}.get(j, .9), tunduk=-.10 * denyut(MASUK[i], MASUK[i] + .6, T), toleh=.06 * sin(T + i))
        if j == RAKUS:
            r["perut"] = .3 + .5 * abs(sin(2 * T))
        if klip:
            v, rig = pose(cuplik(klip, (T + .37 * i) * (1.05 if j != RAKUS else .9)))
            sosok(m, T, f"dosa{j}", c, 0, v, TINGGI[j], 0, 0, 0, dict(r, _rig=rig))
        else:
            dosa5(m, T, j, c, 0, 1, r)
        h = V(.0, 2.06 * TINGGI[j] + (.75 if j == MALAS else 0) + (.12 if j == MURKA else 0), .45 * TINGGI[j])
        a = 2 * pi * i / 7 + .7 * (T - 8.3)
        atas = o + V(4.6 * sin(a), 7.4 + 1.5 * cos(a), -6.0 + 1.6 * cos(a))
        if u < 1:                                                              # mahkota yang pecah, melayang lalu masuk ke dahi
            p = lerp(atas, c + h, u ** 1.6)
            _pecahan_besar(m, T, p, rot(1.4 * T + i) @ tilt(.7 * T + 2 * i), j, lerp(1.0, .16, u))
            for k in range(5):
                bara(m, (p + (.9 - .7 * u) * V(sin(4 * T + 2 * k), cos(3 * T + 3 * k), sin(5 * k)))[None], .08, SINAR[j])
        if 0 < nyala_ and T < MASUK[i] + .9:
            m.ball(c + h, .13 * (1 - (T - MASUK[i]) / 1.0), PIJAR, SINAR[j], n=9, m=7)
    kunang(m, T, o + V(0, 0, 3), 12, 40)
    p, w = _lingkar(70, 12, 40, 77, ((0, .7),))
    p = p[np.abs(p[:, 0]) > 7]
    bala(m, "orc", o * V(1, 0, 0) + V(0, 0, MN[2] + 40) + p[::2], pi / 2 * -np.sign(p[::2, 0]), "lutut", .4 * T, 3)
    bala(m, "troll", o * V(1, 0, 0) + V(0, 0, MN[2] + 40) + p[1::2], pi / 2 * -np.sign(p[1::2, 0]), "lutut", .4 * T, 4)


@di_efek
def e_tujuh5_(T, eye):
    o, d = _jalan_dosa(T), []
    for i, (x, z, j, _) in enumerate(FORMASI):
        t = T - MASUK[i]
        c = o + V(x, 2.06 * TINGGI[j] + (.75 if j == MALAS else 0), z + .6)
        d += X.pukulan(c, t, 1.5, WARNA_X[j], None, 18, benih=i, kilat=.6) if 0 < t < 1 else []
    if T < 11.6:
        d += X.tersedot(o + V(0, 7.4, -6), T, 6.5, X.UNGU_, 50, .8)
    return d


# ############################################################ babak 2: Amarah di perkemahan orc
W_ = 1.62                                                                      # besar Amarah saat datang


def _sorak(m, T, r0=16.6, r1=22.5, n=150, gerak="sorak", benih=6, bolong=((0, .16),)):
    p, r = _lingkar(n, r0, r1, benih, bolong)
    p = p[np.linalg.norm(p - V(0, 0, -13.5), axis=1) > 3]
    p = p[np.array([min(np.hypot(q[0] - x, q[2] - z) for x, z, _ in API_OR) > 2.2 for q in p])]
    g = np.arange(len(p))
    bala(m, "orc", OR + p, hadap_ke(p, V(0, 0, 0)), gerak, T, benih, 1.22, dekat=11, sela=9.0)


def _kemah(m, T, gerak="sorak", cepat=1.0, langit=2, cahaya=.10):
    langit_(m, T * cepat, langit, OR + V(0, 3, 0), cahaya)
    for j, (x, z, s) in enumerate(API_OR):
        api_unggun(m, T, OR + V(x, 0, z), s, 3 * j)
    if gerak:
        _sorak(m, T, gerak=gerak)


def wrath1_(m, T):
    """Amarah berjalan masuk ke perkemahan orc sendirian."""
    _kemah(m, T, None)
    z = 31.0 - 4.6 * (T - 14.2)
    v, rig = pose(cuplik("Zombie_Walk_Fwd_Loop", 1.35 * T))
    sosok(m, T, "dosa1", OR + V(0, 0, z), pi, v, W_, 0, 0, 0, dict(_rig=rig, buka=.2))
    for i in range(8):                                                         # jejak kaki yang membara
        s = 31.0 - 4.6 * .74 * i / 1.35 * .9
        if s > z + .3:
            c = OR + V((-1) ** i * .32, .05, s)
            u = max(0, 1 - (s - z) / 12)
            bola(m, c, V(.24, .03, .40), PIJAR, garis=0, v=0, n=11, b=5)
            nyala(m, c, .42 * u, T, i)
    k = ease(15.3, 15.9, T)
    p, r = _lingkar(110, 16.6, 22.5, 6, ((0, .20),))
    p = p[np.array([min(np.hypot(q[0] - x, q[2] - w) for x, w, _ in API_OR) > 2.2 for q in p])]
    y = hadap_ke(p, V(0, 0, z))
    bala(m, "orc", OR + p, y, "siaga", T, 6, 1.22, dekat=11, sela=3.6)
    for i, (x, w) in enumerate(((-4.4, -3.0), (-2.0, -5.4), (1.6, -6.0), (4.4, -3.2), (6.4, .2))):                                                   # para jagoan bangkit dari api unggun
        a = lerp(ke(V(x, 0, w), V(0, 0, -13)), ke(V(x, 0, w), V(0, 0, z)) if x < 0 else ke(V(x, 0, w), V(0, 0, z)), ease(15.2 + .12 * i, 15.6 + .12 * i, T))
        main(m, T, "orc", OR + V(x, 0, w), a, "Sword_Idle", T + i, 1.45, 1.0, dict(rupa=i, alat=("kapak", "golok", "tombak", "gada", "kapak2")[i], buka=.6 * denyut(16.2, 17.2, T)))


@di_efek
def e_wrath1_(T, eye):
    d = []
    for i in range(6):                                                         # hentakan langkahnya
        t0 = 14.35 + .505 * i
        z = 31.0 - 4.6 * (t0 - 14.2)
        d += X.debu_(OR + V((-1) ** i * .32, 0, z - .4), T - t0, .75, T, i, n=12)
    return d


# ---- pertarungan pertama
LAMBAT.update(laga1_=((17.1, 1), (18.50, 1), (18.58, .28), (18.98, .28), (19.10, 1), (20.25, 1), (20.33, .35), (20.63, .35), (20.75, 1), (22, 1)))
A1, A2, A3, A4, A5 = 18.05, 18.62, 19.13, 19.46, 19.82                          # detik cerita benturan


@lru_cache(None)
def _laga1():
    d = _garis
    w = Rekaman([(17.0, "Punch_Enter", .6, .6, d((17.0, 0, 2.2, pi), (18.0, 0, 2.2, pi))),
                 (18.02, "Hit_Chest", .0, .8, d((18.02, 0, 2.2, pi), (18.2, 0, 2.35, pi))),
                 (18.36, "Melee_Hook", .0, 1.0, d((18.36, 0, 2.35, pi), (18.62, .1, 1.5, pi), (18.95, .1, 1.4, pi - .3))),
                 (18.96, "Punch_Enter", .5, .8, d((18.96, .1, 1.4, pi - .3), (19.15, .2, 1.3, pi / 2 + .1), (19.4, .1, 1.2, pi / 2))),
                 (19.56, "Punch_Cross", .02, 1.0, d((19.56, .1, 1.2, pi / 2), (19.82, .9, 1.2, pi / 2), (20.4, .9, 1.2, pi / 2))),
                 (20.55, "Punch_Enter", .5, .8, d((20.55, .9, 1.2, pi / 2), (21, .6, 1.2, 2.2)))], "dosa1", W_, .12)
    a = Rekaman([(17.0, "Sprint_Loop", 0, 1.0, d((17.0, -.6, -9.4, 0), (17.7, -.2, -2.6, 0))),
                 (17.68, "Sword_Attack_RM", .02, 1.0, (A1, 0, -1.25, 0)),
                 (18.40, "Sword_Block", .05, .5, d((18.4, 0, -.7, 0), (18.62, 0, -.8, 0))),
                 (A2, "Hit_Knockback_RM", 0, .92, (A2, 0, -.9, 0))], "orc", 1.45, .10, lambda T: 2.3 * denyut(A2, A2 + .62, T))
    b = Rekaman([(17.0, "Sword_Idle", 0, 1, d((17.0, 9.6, -1.5, -pi / 2), (18.3, 9.4, -1.0, -pi / 2))),
                 (18.3, "Sprint_Loop", 0, 1.0, d((18.3, 9.4, -1.0, -pi / 2), (18.92, 4.2, 1.0, -pi / 2))),
                 (18.90, "Sword_Regular_Combo", 0, 1.0, (A3, 2.75, 1.2, -pi / 2)),
                 (19.62, "Sword_Block", .05, .5, d((19.62, 2.45, 1.2, -pi / 2), (19.82, 2.5, 1.2, -pi / 2))),
                 (A5, "Hit_Knockback_RM", 0, .92, (A5, 2.6, 1.2, -pi / 2))], "orc", 1.45, .10, lambda T: 2.0 * denyut(A5, A5 + .62, T))
    return w, a, b


def _garis(*k):
    p = PchipInterpolator([q[0] for q in k], np.array([q[1:] for q in k], float))
    return lambda T: p(np.clip(T, k[0][0], k[-1][0]))


def _tebas_kita(m, T, r, q, warna, L=1.35, s=1.0, dari=.10, sampai=.045, lebar=.62):
    """Tebasan buatan kita yang mengikuti ujung senjata sebenarnya."""
    if q - dari < T < q + .5:
        u = ease(q - dari, q + sampai, T)
        if u < .05:
            return
        t_ = np.linspace(q - dari + (dari + sampai) * max(0, u - .9), q - dari + (dari + sampai) * u, 21)
        g = [_ujung(r, round(float(t), 4)) for t in t_]
        d = gaussian_filter1d(np.array([x[1] for x in g]), 1.2, axis=0, mode="nearest")
        p = gaussian_filter1d(np.array([x[0] for x in g]), 1.2, axis=0, mode="nearest") + OR
        pudar = .06 + .92 * ease(q + sampai, q + .34, T)
        sabetan(m, p + 1.12 * L * s * d, lebar * s * d, pudar, warna)
        sabetan(m, p + .78 * L * s * d, .20 * s * d, pudar, 7)


from scipy.ndimage import gaussian_filter1d  # noqa: E402


@lru_cache(8192)
def _ujung(r, T):
    return r.tangan(T)


def laga1_(m, T):
    """Jagoan pertama dan kedua."""
    k = max(0, 1 - 7 * min(abs(T - q) for q in (A1, A2, A3, A4, A5)))
    _kemah(m, T, cahaya=.12 + .35 * k)
    w, a, b = _laga1()
    marah = dict(buka=.25 + .6 * denyut(18.35, 18.95, T) + .6 * denyut(19.55, 20.3, T), mata=.9)
    w.gambar(m, T, OR, 0, marah)
    a.gambar(m, T, OR, 1.0, dict(rupa=0, alat="kapak2", buka=.8 * denyut(17.2, 18.5, T) + .9 * (T > A2)))
    b.gambar(m, T, OR, 1.0, dict(rupa=1, alat="golok", buka=.8 * denyut(18.3, 19.6, T) + .9 * (T > A5)))
    for i, (x, z) in enumerate(((-5.4, -5.6), (3.4, -8.4), (-7.6, 1.0))):
        main(m, T, "orc", OR + V(x, 0, z), ke(V(x, 0, z), V(0, 0, 1.5)), "Sword_Idle", T + 2 * i, 1.45, 1.0, dict(rupa=2 + i, alat=("gada", "tombak", "kapak")[i]))
    _tebas_kita(m, T, a, A1, 3, 1.9, 1.45)
    _tebas_kita(m, T, b, A3, 3, 1.5, 1.45)
    _tebas_kita(m, T, b, A4, 3, 1.5, 1.45)
    for q, r, warna in ((A2, w, 0), (A5, w, 0)):                               # api di kepalan Amarah
        if q - .22 < T < q + .25:
            g, _ = r.tangan(T)
            for i in range(7):
                g1, _ = r.tangan(T - .018 * i)
                nyala(m, OR + g1, (.95 - .10 * i), T, i, warna=0)
    for q, c in ((A2, a), (A5, b)):
        t = T - q
        if 0 < t < 1:
            percik(m, OR + c.letak(q)[:3] + V(0, 2.2, 0), t, 40, 9, 3, 0, .8, .07, 8)


@di_efek
def e_laga1_(T, eye):
    w, a, b = _laga1()
    d = X.pukulan(OR + V(-.2, 3.0, .9), T - A1, 1.7, X.API_, 0, 40, benih=1, kilat=.7)
    d += X.pukulan(OR + w.tangan(A2)[0], T - A2, 2.6, X.API_, 0, 60, arah=(0, .4, -1), benih=2, kilat=.8, laju=1.4) + X.dinding_kejut(OR + V(0, 0, 0), T - A2, X.API_, 6.5, 1.6, .55)
    d += X.pukulan(OR + V(1.0, 2.3, 1.3), T - A3, 1.3, X.API_, 0, 30, benih=3, kilat=.6) + X.pukulan(OR + V(1.0, 2.7, 1.2), T - A4, 1.3, X.API_, 0, 30, benih=4, kilat=.6)
    d += X.pukulan(OR + w.tangan(A5)[0], T - A5, 2.6, X.API_, 0, 60, arah=(1, .4, 0), benih=5, kilat=.8, laju=1.4) + X.dinding_kejut(OR + V(2.2, 0, 1.2), T - A5, X.API_, 6.5, 1.6, .55)
    d += X.debu_(OR + V(0, 0, -5.4), T - A2 - .55, 1.8, T, 1) + X.debu_(OR + V(7.4, 0, 1.2), T - A5 - .55, 1.8, T, 2) + X.debu_(OR + V(0, 0, -1.4), T - A1 + .05, .9, T, 3)
    return d


# ---- sepanjang malam: setiap pukulan membuatnya makin besar
PUKUL = (21.72, 22.42, 23.12, 24.22, 25.02, 25.60)
BESAR_W = (1.62, 1.86, 2.10, 2.40, 2.80, 3.25, 3.75)


def _besar_w(T):
    s = BESAR_W[0]
    for q, a, b in zip(PUKUL, BESAR_W, BESAR_W[1:]):
        t = T - q
        if t > 0:
            s += (b - a) * (1 - np.exp(-9 * t) * cos(17 * t))
    return s


SERANG = ((-.5, "Sword_Attack_RM", .45, 2.55, "gada"), (2.0, "TreeChopping_Loop", .13, 2.4, "kapak2"), (3.4, "Sword_Regular_A", .23, 2.9, "golok"), (5.2, "Sword_Attack_RM", .45, 2.9, "kapak"), (.6, "Sword_Regular_C", .62, 3.2, "kapak2"), (1.3, "TreeChopping_Loop", .13, 3.6, "gada"))


@lru_cache(None)
def _laga2():
    out = []
    for i, (q, (a, klip, kena, R, _)) in enumerate(zip(PUKUL, SERANG)):        # tiap jagoan: lari, pukul, terpental
        n = V(sin(a), 0, cos(a))
        yaw = a + pi
        R = R + .30 * i
        t0 = q - kena
        out.append(Rekaman([(t0 - .75, "Sprint_Loop", 0, 1.0, _garis((t0 - .75, *(n * (R + 6.6))[[0, 2]], yaw), (t0 + .05, *(n * (R + .55))[[0, 2]], yaw))),
                            (t0, klip, 0, 1.0, (q, n[0] * R, n[2] * R, yaw)),
                            (q + .13, "Hit_Knockback_RM", 0, .9, (q + .13, n[0] * R, n[2] * R, yaw))], "orc", 1.45, .09, lambda T, q=q: (2.0 + .35 * i) * denyut(q + .13, q + .80, T)))
    return out


def _wrath2(T):
    """Amarah di tengah: berputar menghadapi tiap serangan dan mengamuk makin hebat."""
    yaw = kw(T, (21.1, -.5), (21.72, -.5), (22.2, 2.0), (22.42, 2.0), (22.8, 3.4), (23.12, 3.4), (23.8, 5.2), (24.22, 5.2), (24.6, 6.88), (25.02, 6.88), (25.35, 7.583), (26, 7.583))
    q = [x for x in PUKUL if x <= T]
    t = T - q[-1] if q else 9
    if t < .10:
        return yaw, "Hit_Chest", t
    if t < .62:
        return yaw, ("Melee_Hook", "Punch_Cross")[len(q) % 2], max(0, t - .10) * 1.15 + .10
    return yaw, "Punch_Enter", .5 + .3 * (T % .8)


def laga2_(m, T):
    """Ia melawan para jagoan sepanjang malam, dan setiap pukulan hanya membuatnya makin besar."""
    k = max(0, 1 - 7 * min(abs(T - q) for q in PUKUL))
    _kemah(m, T, None, 9.0, 2, .12 + .35 * k)
    u = (T - 21.1) / 4.8                                                       # bulan melintas: satu malam berlalu
    a = -1.35 + 2.7 * u
    m.ball(m.eye + 260 * unit(V(1.1 * sin(a), .28 + .52 * cos(a), -.9)), 20, 183, 0.0, n=41, m=27)
    _sorak(m, T)
    s = _besar_w(T)
    yaw, klip, t = _wrath2(T)
    v, rig = pose(cuplik(klip, t))
    if klip != "Hit_Chest":
        v0, r0 = pose(cuplik("Punch_Enter", .6))
        w = ease(0, .12, t if klip != "Punch_Enter" else .12)
    sosok(m, T, "dosa1", OR, yaw, v, s, 0, 0, 0, dict(_rig=rig, buka=.35 + .5 * abs(sin(3 * T)), mata=.95))
    for i, r in enumerate(_laga2()):
        t0 = r.b[0][0]
        if t0 < T < PUKUL[i] + 1.5:
            r.gambar(m, T, OR, 1.0, dict(rupa=i, alat=SERANG[i][4], buka=.8))
            _tebas_kita(m, T, r, PUKUL[i], 3, 1.7, 1.45)


def _api_badan(c, s, T, kuat=1.0):
    """Api berkobar dari bahu dan punggung Amarah."""
    return [("pyrolux_tongue", X.pita(22), dict(X.BARA_, em_origin=c + V(0, .95 * s, 0), em_y=V(0, 1, 0), seed=7, time=1.5 * T, shape=1, shape_size=(.50 * s, 0, .50 * s), height=1.05 * s, height_var=.5, width=.42 * s, speed=1.3, heat=1.05 * kuat, flame_opacity=.25, near_fade=.05, pixel_angle=.0012, emission=1.25 * kuat))]


@di_efek
def e_laga2_(T, eye):
    d = _api_badan(OR, _besar_w(T), T, .75 + .25 * ease(22, 25, T))
    for i, q in enumerate(PUKUL):
        t = T - q
        if not 0 < t < 1.6:
            continue
        n = V(sin(SERANG[i][0]), 0, cos(SERANG[i][0]))
        s = BESAR_W[i]
        d += X.pukulan(OR + n * .55 * s + V(0, 1.45 * s, 0), t, 1.0 * s, X.API_, 0, 44, arah=tuple(n + V(0, .5, 0)), benih=i, kilat=.65)
        d += X.dinding_kejut(OR, t - .02, X.API_, 5.0 + 1.6 * i, 1.4 + .25 * i, .55, i) + X.tanah_retak(OR, t, X.API_, 2.2 + .55 * i, 1.6, i)
        d += X.debu_(OR + n * (7.5 + .3 * i), t - .72, 1.7, T, i)
    return d


# ---- panglima orc
LAMBAT.update(laga3_=((25.85, 1), (26.55, 1), (26.66, .22), (27.46, .22), (27.56, 1), (28.02, 1), (28.10, .30), (28.52, .30), (28.62, 1), (30, 1)))
P1, P2 = 26.80, 27.52                                                          # detik cerita: palu mendarat; balasan Amarah
W3 = 3.75


@lru_cache(None)
def _laga3():
    p = Rekaman([(25.8, "Sprint_Loop", 0, 1.0, _garis((25.8, 0, -15.0, 0), (26.18, 0, -9.6, 0))),
                 (26.16, "NinjaJump_Start", .0, 1.0, _garis((26.16, 0, -9.7, 0), (26.62, 0, -4.4, 0))),
                 (26.52, "Sword_Attack_RM", .20, .95, _garis((26.52, 0, -6.4, 0), (P1, 0, -3.4, 0), (27.0, 0, -4.0, 0))),
                 (26.98, "Sword_Block", .05, .5, _garis((26.98, 0, -4.0, 0), (P2, 0, -5.0, 0))),
                 (P2, "Hit_Knockback_RM", 0, .8, (P2, 0, -5.0, 0))], "orc", 2.9, .10,
                lambda T: kw(T, (26.2, 0), (26.62, 5.3), (P1, 3.6), (27.02, 0), (P2, 0), (P2 + .30, 3.4), (P2 + .75, .2), (P2 + .85, 0)))
    w = Rekaman([(25.8, "Punch_Enter", .6, .5, _garis((25.8, 0, 1.0, pi), (27, 0, 1.0, pi))),
                 (P1, "Hit_Head", 0, .6, _garis((P1, 0, 1.0, pi), (27.1, 0, 1.3, pi))),
                 (27.25, "Melee_Hook", 0, 1.0, _garis((27.25, 0, 1.3, pi), (P2, 0, .5, pi), (28, 0, .4, pi))),
                 (P2 + .5, "Punch_Enter", .6, .4, _garis((P2 + .5, 0, .4, pi), (P2 + 2, 0, .4, pi)))], "dosa1", lambda T: W3 + .9 * (1 - np.exp(-7 * max(0, T - P1)) * cos(15 * max(0, T - P1))), .12)
    return p, w


def laga3_(m, T):
    """Palu panglima hancur di kepala Amarah."""
    k = max(0, 1 - 6 * min(abs(T - q) for q in (P1, P2)))
    _kemah(m, T, None, 1.0, 2, .12 + .5 * k)
    _sorak(m, T, gerak="sorak" if T < P1 else "siaga")
    p, w = _laga3()
    utuh = T < P1
    w.gambar(m, T, OR, 0, dict(buka=.2 + .8 * ease(P1 + .02, P1 + .12, T) * (1 - .3 * ease(27.2, 27.3, T)), mata=.6 if P1 < T < P1 + .1 else 1.0, tunduk=.15 * denyut(P1, P1 + .3, T)))
    p.gambar(m, T, OR, 1.0 if utuh else 0, dict(rupa=1, alat="kapak2", cat=KUNING, buka=.9 if T < P1 or T > P2 else .3, mata=1.0))
    _tebas_kita(m, T, p, P1, 3, 1.7, 2.9, .16, .02)
    t = T - P1
    if 0 < t < 1.6:                                                            # kapak pecah berkeping
        g = OR + w.letak(P1)[:3] + V(0, 1.95 * W3, -.6)
        serpih(m, g, t, 26, 9, 4, .34, BESI, OR[1], (0, .5, -.4))
        serpih(m, g, t, 12, 7, 8, .30, COKELAT, OR[1], (0, .6, -.4))
        percik(m, g, t, 80, 13, 5, 0, 1.0, .10, 9)
    if P2 - .2 < T < P2 + .25:
        for i in range(8):
            g, _ = w.tangan(T - .016 * i)
            nyala(m, OR + g, 2.3 - .22 * i, T, i, warna=0)


@di_efek
def e_laga3_(T, eye):
    p, w = _laga3()
    c = OR + w.letak(P1)[:3] + V(0, 1.95 * W3, -1.0)
    g = OR + w.tangan(P2)[0]
    d = X.pukulan(c, T - P1, 3.8, X.API_, 0, 80, benih=1, kilat=.55, laju=1.3) + X.dinding_kejut(OR + V(0, 0, 1), T - P1, X.API_, 12, 3.0, .7) + X.tanah_retak(OR + V(0, 0, 1), T - P1, X.API_, 5.5, 4)
    d += X.pukulan(g, T - P2, 4.6, X.API_, 0, 90, arah=(0, .4, -1), benih=2, kilat=.6, laju=1.6) + X.dinding_kejut(OR + V(0, 0, -2), T - P2, X.API_, 13, 3.4, .7) + X.ledakan_(OR + V(0, 0, -2.6), T - P2, 1.7, T, True, 1)
    d += X.debu_(OR + V(0, 0, -11), T - P2 - .72, 3.0, T, 3) + _api_badan(OR + w.letak(T)[:3], w.besar(T), T)
    return d


@di_efek
def e_subuh_(T, eye):
    return _api_badan(OR + V(0, 0, -1), 4.4, T, .8)


def subuh_(m, T):
    """Saat fajar, para orc berlutut."""
    langit_(m, T, 8, OR + V(0, 5, 0), .05)
    for j, (x, z, s) in enumerate(API_OR):
        api_unggun(m, T, OR + V(x, 0, z), .55 * s, 3 * j)
    v, rig = pose(cuplik("Idle_FoldArms_Loop", T))
    sosok(m, T, "dosa1", OR + V(0, 0, -1), 0, v, 4.4, 0, 0, 0, dict(_rig=rig, buka=.12, mata=.85, tunduk=.12))
    p, r = _lingkar(190, 4.8, 24, 8, ())
    p = p[np.array([min(np.hypot(q[0] - x, q[2] - w) for x, w, _ in API_OR) > 2.0 for q in p])]
    y = hadap_ke(p, V(0, 0, -1))
    t0 = 29.75 + .045 * np.linalg.norm(p, axis=1)
    a = T < t0
    bala(m, "orc", OR + p[a], y[a], "siaga", T, 6, 1.22, dekat=11, sela=3.0)
    bala(m, "orc", OR + p[~a], y[~a], "lutut", .35 * T, 6, 1.22, dekat=11, sela=3.0)
    asap(m, OR + V(0, 0, -1) + np.array([V(1.6 * sin(i), 5 + 1.6 * i + .5 * sin(T + i), 1.2 * cos(2 * i)) for i in range(4)]), np.array([.9, 1.1, 1.3, 1.5]), .82, 3, 1)


# ############################################################ babak 3: enam cara menaklukkan
@lru_cache(None)
def _troll_letak():
    p = np.array([(-5.2, 0, 2.6), (5.4, 0, 2.2), (-8.4, 0, -.6), (8.6, 0, -1.2), (-1.7, 0, 3.6), (2.0, 0, 3.4), (-10.6, 0, -5.4), (10.8, 0, -5.8)])
    return p, hadap_ke(p, V(0, 0, -7))


def emas_(m, T):
    """Keserakahan membeli para troll dengan segunung emas."""
    u = ease(31.9, 33.75, T)
    langit_(m, T, 7, TR + V(0, 8, -7), .10)
    c = TR + V(0, -7.7 + 7.6 * u, -7)
    _gunung_emas_cetak().taruh(m, c[None], .12 * (1 - u), 1.0)
    dosa5(m, T, SERAKAH, c + V(0, 7.25, 0), 0, 1.35, dict(tawa=0, senyum=.9, buka=.5 * denyut(33.2, 34.9, T)), v=lerp(KHAS[SERAKAH], _ubah("tegak", condong=(-.12, 0), kiri=(-1.10, 1.95, .35), kanan=(1.10, 1.95, .35)), ease(32.2, 32.9, T)))
    p, yaw = _troll_letak()
    for i in range(len(p)):
        t0 = 33.35 + .13 * i                                                   # gada dijatuhkan, lutut menekuk
        o = TR + p[i]
        if np.linalg.norm(o + V(0, 2.2, 0) - m.eye) < 3.4:
            continue
        w = ease(t0, t0 + .45, T)
        a, b = cuplik("Zombie_Idle_Loop", T + i), cuplik("Fixing_Kneeling", 1.4 + .2 * sin(T + i))
        v, rig = pose(campur(a, b, w))
        rig = dict(rig, H=rig["H"] @ tilt(-.32))
        sosok(m, T, "troll", o, yaw[i], v, 1.7, 0, 0, 1.0 if T < t0 else 0, dict(_rig=rig, buka=.25 + .4 * w, mata=1.0 + .2 * w, cahaya=3))
        if T > t0:
            q = o + rot(yaw[i]) @ V(1.7, .32 + 1.6 * max(0, 1 - 3.2 * (T - t0)), .6)
            gada_kayu(m, q, unit(rot(yaw[i]) @ V(.5, .0, 1)), 2.6, .36)
    r = np.random.default_rng(3).random((5, 130))
    for i in range(130):                                                       # hujan koin
        t = (T - 31.9 + r[0, i] * 1.2) % 1.2
        a = 2 * pi * r[1, i]
        R = 1.0 + (3.0 + 7.0 * r[2, i]) * t
        q = c + V(R * sin(a), 8.4 + (6.5 + 3 * r[3, i]) * t - 11 * t * t, R * cos(a))
        if q[1] > TR[1] + .1 and np.linalg.norm(q - m.eye) > 1.6:
            putar(m, q, [.01, .23, .23, .01], [-.03, -.03, .03, .03], CAT, KUNING if i % 3 else EMAS, rot(9 * T + i) @ tilt(7 * T + 2 * i), 1, .014, 11)
    for i in range(7):
        kilau(m, c + V(6 * sin(2.3 * i), 2 + 4.5 * abs(sin(1.7 * i)), 4.5 + 1.5 * cos(3 * i)), .45 * abs(sin(4 * T + 1.9 * i)), m.eye, i)


@di_efek
def e_emas_(T, eye):
    c = TR + V(0, 7.6 * ease(31.9, 33.75, T) - .3, -7)
    d = X.suar_diam(c + V(0, 8.0, -2.4), 7.5, dict(X.EMAS_, core_energy=.4), .30 * ease(32.2, 33, T))
    for i in range(4):
        a = 2 * pi * i / 4 + .4
        d += X.debu_(TR + V(7.5 * sin(a), 0, -7 + 6.5 * cos(a)), T - 31.95 - .35 * i, 2.4, T, i, (2.4, 1.9, .9, 1))
    return d + X.dinding_kejut(TR + V(0, 0, -7), T - 33.6, X.EMAS_, 14, 1.8, .7)


RATU_J = 36.36                                                                 # wajahnya berubah tepat di kata harpy


def _harpy_terbang(m, T, o, yaw, f, s=1.05, ratu=0, r=None):
    """Harpy mengepak: lengan sayap naik turun."""
    k = sin(f)
    v = _ubah("tegak", pinggul=(0, 1.34, 0), condong=(.35, 0), kiri=(-1.35, 2.15 + .85 * k, -.15 - .1 * k), kanan=(1.35, 2.15 + .85 * k, -.15 - .1 * k))
    v[6:9], v[9:12] = V(-.16, .10, -.35), V(.16, .02, -.45)
    sosok(m, T, "harpy", o, yaw, v, s, 0, 0, 0, dict(ratu=ratu, **(r or {})))


ANAK = ((-2.55, 1.0, 2.5), (2.65, .8, 3.0), (-4.7, -2.6, 3.4), (4.9, -2.8, 3.8), (-1.6, -5.6, 4.2))


def iri_(m, T):
    """Iri Hati memakai wajah ratu harpy, dan anak-anaknya tidak pernah sadar."""
    langit_(m, T, 1, HP + V(0, 4, 0), .03)
    awan_(m, T, 16, 34, 74, -26, .35, HP)
    c = HP + V(0, .12, -1.6)
    t = T - RATU_J
    if t < 0:                                                                  # sebelum berubah: kain compang-camping dan topeng polos
        v = lerp(KHAS[DENGKI], _ubah("tegak", condong=(.04, 0), kiri=(-.30, 1.96, .52), kanan=(.30, 1.96, .52)), ease(35.3, 35.9, T))
        dosa5(m, T, DENGKI, c, .10 * sin(T), 1.05, dict(tunduk=.12 * ease(35.4, 36, T)), v=v)
        for i in range(3):                                                     # bulu dan mahkota sang ratu yang asli tertinggal
            putar(m, c + V(-1.3 + .5 * i, .08, 1.0 + .2 * i), [.02, .06, .04, .004], [0, .1, .35, .55], CAT, (PLUM, MAWAR, EMAS)[i], rot(2 * i) @ tilt(1.5), .4, .01, 7)
    else:
        w = ease(38.0, 38.7, T)
        buka_ = ease(0, .35, t)
        v = _ubah("tegak", condong=(-.04, 0), kiri=(-1.35 * buka_ - .3 * (1 - buka_), 1.55 + .25 * buka_, .15), kanan=(1.35 * buka_ + .3 * (1 - buka_), 1.55 + .25 * buka_, .15))
        v = napas(lerp(v, _ubah("tegak", kiri=(-.95, 1.05, .30), kanan=(.95, 1.05, .30)), ease(37.4, 38.1, T)), T, .8)
        r = dict(ratu=1, senyum=.35, mata=.9 - .85 * w, marah=.3, batu=5, toleh=-.25 * denyut(37.2, 38.5, T))
        sosok(m, T, "harpy", c, .10 * sin(T), v, 1.32, 0, 0, 0, r)
        if w > .02:                                                            # sekejap, matanya yang asli tembus: dua celah hijau
            H = rot(.10 * sin(T) + r["toleh"])
            k = c + 1.32 * (V(0, v[1] + 1.14, 0) + H @ V(0, .36, .06))
            for d in (-1, 1):
                q = [k + 1.32 * (H @ V((.07 + .19 * z) * d, -.055 + .075 * z - .05 * sin(pi * z), .535 - .10 * z * z)) for z in np.linspace(0, 1, 6)]
                for a, b in zip(q, q[1:]):
                    m.rod(a, b, .062 * w, HITAM, 0, 7)
                    m.rod(a + .03 * H[:, 2], b + .03 * H[:, 2], .034 * w, PIJAR, 5, 6)
    for i, (x, z, h) in enumerate(ANAK):                                       # anak-anaknya datang, hinggap, lalu membungkuk
        tb = 37.05 + .16 * i
        u = ease(tb - 1.35, tb, T)
        o = HP + V(x, 0, z)
        yaw = ke(V(x, 0, z), V(0, 0, -1.6))
        if u < 1:
            p = o + (1 - u) * V(5.5 * np.sign(x + .01), 5.5 + h, 7.0) + V(0, .10, 0)
            if np.linalg.norm(p + V(0, 1, 0) - m.eye) > 2.4:
                _harpy_terbang(m, T, p, yaw, 13 * T + i, .98)
        else:
            w = ease(tb + .15, tb + .75, T)
            v = lerp(_ubah("tegak", kiri=(-.95, 1.0, .1), kanan=(.95, 1.0, .1)), _ubah("lutut", condong=(.55, 0), kiri=(-1.15, .75, .25), kanan=(1.15, .75, .25)), w)
            if np.linalg.norm(o + V(0, 1.2, 0) - m.eye) > 1.8:
                sosok(m, T, "harpy", o, yaw, napas(v, T, .7, i), .98, 0, 0, 0, dict(senyum=.4, marah=0, mata=.9, tunduk=.35 * w))
    r = np.random.default_rng(8).random((4, 26))
    for i in range(26):                                                        # bulu beterbangan
        z = (.30 * (T - 35) + r[0, i]) % 1
        p = HP + V(9 * (r[1, i] - .5) + sin(3 * z + i), 6 * (1 - z), 8 * (r[2, i] - .5) + 1)
        if np.linalg.norm(p - m.eye) > 1.5:
            putar(m, p, [.01, .06, .04, .003], [0, .08, .26, .42], CAT, (PLUM, MAWAR, EMAS)[i % 3], rot(3 * T + i) @ tilt(1.3 + .5 * sin(3 * T + i)), .4, .008, 6)


@di_efek
def e_iri_(T, eye):
    c = HP + V(0, 2.2, -1.2)
    d = X.pukulan(c, T - RATU_J, 2.4, X.HIJAU_, 0, 50, benih=3, kilat=.45) + X.cincin_suar(HP + V(0, 1.2, -1.6), T - RATU_J, 5.5, X.UNGU_, .7, .05, (0, 1, 0)) + X.debu_(HP + V(0, .1, -1.6), T - RATU_J + .02, 1.7, T, 2, (1.3, 2.6, 1.4, 1))
    if T < RATU_J:
        d += X.tersedot(c + V(0, .2, .3), T, 2.4, X.HIJAU_, 46, 1.6)
    return d


RK = MT + V(0, 0, -34.0)                                                       # tempat Kerakusan raksasa berdiri
S_RK = 11.0
TELAN0, TELAN1 = 40.25, 43.15


def _mulut_perut(T):
    return RK + S_RK * TINGGI[RAKUS] * V(0, 1.42, .82)


def rakus_(m, T):
    """Kerakusan menelan benteng para minotaur, berikut dinding-dindingnya."""
    langit_(m, T, 3, MT + V(0, 10, 0), .03)
    u = ease(40.0, 40.35, T) * (1 - ease(43.30, 43.50, T))
    kenyang = denyut(43.38, 43.95, T)
    v = napas(lerp(KHAS[RAKUS], _ubah("tegak", condong=(-.20, 0), kiri=(-1.45, 1.55, .50), kanan=(1.45, 1.55, .50)), u), T, .8, 5)
    v[1] += .10 * kenyang
    s = S_RK * TINGGI[RAKUS] * (1 + .10 * ease(43.3, 43.6, T))
    sosok(m, T, "dosa5", RK, 0, v, s, 0, 0, 0, dict(perut=.25 + 1.6 * u + .10 * sin(16 * T) * u, buka=.7 * kenyang, senyum=.7, mata=.55, tunduk=.10))
    M = _mulut_perut(T)
    n = _benteng()
    for i, (p, a, c) in enumerate(n):
        d = np.linalg.norm(p - V(0, 0, -12))
        t0 = TELAN0 + (TELAN1 - TELAN0 - .85) * (i * 7 % len(n)) / len(n)      # tercabut bergiliran
        if i < 2:
            t0 = (42.05, 41.3)[i]
        w = np.clip((T - t0) / .95, 0, 1)
        o = MT + p
        if w <= 0:
            g = .10 * ease(t0 - .5, t0, T) * V(sin(40 * T + i), abs(sin(33 * T + i)), 0)
            c.taruh(m, o + g, a, 1.0)
        elif w < 1:
            e = w ** 1.7
            q = lerp(o, M + V(0, 0, 1.5), e) + V(5.0 * sin(2.5 * pi * w + i) * (1 - w), 9.0 * sin(pi * w ** .8), 3.0 * (1 - w) * cos(3 * w + i))
            sub = _Sub()
            c.taruh(sub, np.zeros((1, 3)), a, 1.0)
            tempel(m, sub, q, rot(4 * w * (-1) ** i) @ tilt(2.6 * w) @ roll(1.8 * w * (-1) ** (i // 2)), 1 - .72 * ease(.55, 1, w))
    r = np.random.default_rng(2).random((5, 90))
    if u > .05:
        for i in range(90):                                                    # batu dan debu terisap
            z = (1.1 * (T - 40) + r[0, i]) % 1
            a = 2 * pi * r[1, i]
            o = MT + V((6 + 14 * r[2, i]) * sin(a), .3, (6 + 14 * r[2, i]) * cos(a))
            q = lerp(o, M, z ** 1.6) + V(0, 7 * sin(pi * z), 0)
            bola(m, q, (.18 + .55 * r[3, i]) * (1 - .6 * z) * V(1, .8, .9), CAT, rot(5 * T + i), .03, (KHEKI, KREM, BATA)[i % 3], 7, 5)
    for i, (x, z) in enumerate(((-4.5, 25.5), (3.6, 27.5), (-.6, 30.0), (8.6, 24.0), (-9.6, 23.0))):
        w = ease(43.2 + .1 * i, 43.7 + .1 * i, T)
        if i % 2:                                                              # sebagian lari ke arah kita
            klip, o, yaw = "Sprint_Loop", MT + V(x + .5 * x * .1 * (T - 39.6), 0, z + 1.4 * (T - 41.8)), .2 * np.sign(x)
            main(m, T, "minotaur", o, yaw, klip, T + i, 1.5, 0, dict(buka=.8, mata=1.2)) if np.linalg.norm(o + V(0, 2, 0) - m.eye) > 3.2 else None
        else:
            vv, rig = pose(campur(cuplik("Idle_Loop", T + i), cuplik("Fixing_Kneeling", 1.4), w))
            sosok(m, T, "minotaur", MT + V(x, 0, z), pi, vv, 1.5, 0, 0, 1.0 if w < .1 else 0, dict(_rig=dict(rig, H=rig["H"] @ tilt(-.25)))) if np.linalg.norm(MT + V(x, 2, z) - m.eye) > 3.2 else None


class _Sub(Mesh):
    pass


@di_efek
def e_rakus_(T, eye):
    M = _mulut_perut(T)
    d = []
    if TELAN0 - .2 < T < TELAN1 + .1:
        d += X.tersedot(M, T, 26.0, X.rupa_warna((1, .62, .32), (.6, .2, .1)), 70, 1.5)
    for i in range(7):
        a = .9 * i
        d += X.debu_(MT + V(12 * sin(a), 0, 12 * cos(a)), T - 40.35 - .36 * i, 5.0, T, i, (2.6, 1.7, 1.1, 1), 16)
    d += X.cincin_suar(M + V(0, 0, 3), T - 43.40, 26, X.EMAS_, .7, .04) + X.dinding_kejut(RK + V(0, 0, 4), T - 43.42, X.EMAS_, 34, 5, .9)
    return d


SL = DR + V(0, 15.0, -4.0)                                                     # Kemalasan melayang di atas bukit
UAP = 45.42                                                                    # detik ia menguap
NAGA_L = ((-11.0, 19.0, -9.0, .7, 46.55, (-3.2, 0, 2.0), (MERAH_BARA, KREM), 1.45), (10.5, 23.0, -12.0, -.8, 46.80, (3.9, 0, -.6), (UNGU, LILAC), 1.35), (-7.0, 27.0, -20.0, .4, 47.10, (-9.5, 0, -8.0), (TIRUS, SAGE), 1.6), (14.0, 17.0, -22.0, -.5, 47.25, (12.0, 0, -9.0), (NAVY, 24), 1.5), (1.5, 31.0, -24.0, .1, 47.45, (.8, 0, -10.5), (COKELAT, KUNING), 1.8))


def malas_(m, T):
    """Kemalasan menguap, dan naga-naga liar berjatuhan dari langit, tertidur."""
    langit_(m, T, 1, SL, .03)
    b = ease(45.0, 45.35, T) * (1 - ease(46.35, 46.75, T))
    dosa5(m, T, MALAS, SL, .12 * sin(.7 * T), 2.6, dict(buka=1.0 * b, mata=.24 * (1 - b), tunduk=-.32 * b + .16 * ease(46.8, 47.6, T), senyum=.1, sedih=.5), v=lerp(KHAS[MALAS], _ubah("tegak", pinggul=(0, 1.0, 0), condong=(-.10, 0), kiri=(-1.05, 2.25, .0), kanan=(.18, 1.82, .62)), b))
    for i, (x, y, z, w0, tj, tuju, warna, s) in enumerate(NAGA_L):
        a = .55 * (T - 44.2) + 1.2 * i
        o = DR + V(x + 5.0 * sin(a), y + 1.2 * sin(1.7 * a), z + 5.0 * cos(a))
        yaw = a + pi / 2
        k = ease(tj - .35, tj, T)
        if T < tj:
            Q = rot(yaw) @ roll(-.45 * (1 - k)) @ tilt(-.15 + .5 * k)
            naga_liar(m, T, o, Q, s, warna, (1 - k) * .75 * sin(8.5 * T + i) + .3 * k, k, .4 * (1 - k), .2 * sin(T + i))
        else:                                                                  # jatuh memutar, lalu tergeletak mendengkur
            t = T - tj
            L = 1.0 + .02 * i
            g = min(1.0, t / L)
            a0 = .55 * (tj - 44.2) + 1.2 * i
            o0 = DR + V(x + 5.0 * sin(a0), y + 1.2 * sin(1.7 * a0), z + 5.0 * cos(a0))
            e = DR + V(tuju[0], .95 * s, tuju[2])
            p = lerp(o0, e, V(g, g * g, g))
            pantul = .8 * s * abs(sin(pi * min(1, max(0, t - L) / .38))) * (t > L) * (1 - min(1, max(0, t - L) / .38))
            Q = rot(a0 + pi / 2) @ roll(2 * pi * (1 - (1 - g) ** 1.5) * (-1) ** i * (g < 1) if g < 1 else 0) @ tilt(.55 * (1 - g))
            naga_liar(m, T, p + V(0, pantul + .06 * s * sin(2.2 * T + i) * (g >= 1), 0), Q, s, warna, lerp(.9, -.35, ease(.85, 1.1, t / L)), 1.0, .15 + .12 * sin(2.2 * T + i), 0, 1.0, 1.4 * (-1) ** i, ease(.8, 1.1, t / L))
            if t > L + .15:
                for j in range(3):                                             # huruf z dari napasnya
                    z_ = (.45 * (T + .33 * j + .2 * i)) % 1
                    q = p + V(.9 * z_ + .5, 1.9 * s + 2.6 * z_, .6 * s)
                    h = (.22 + .34 * z_) * s * .7
                    X_ = rot(.2) @ V(1, 0, 0)
                    for c0, c1 in (((-1, 1), (1, 1)), ((1, 1), (-1, -1)), ((-1, -1), (1, -1))):
                        m.rod(q + h * (c0[0] * X_ + V(0, c0[1], 0)), q + h * (c1[0] * X_ + V(0, c1[1], 0)), .070 * s * (1 - .5 * z_), PIJAR, 7, 6)
    for j in range(4):                                                         # napas kantuk mengalir turun
        t = T - UAP - .22 * j
        if 0 < t < 1.5:
            cincin(m, SL + V(0, 5.2 - 9 * t, 1.5), 1.4 + 17 * t, .16 * (1 - t / 1.5) + .01, eye3, 1 if j % 2 else 7, 61)


@di_efek
def e_malas_(T, eye):
    d = []
    for j in range(3):
        d += X.cincin_suar(SL + V(0, 5.0 - 6 * max(0, T - UAP - .2 * j), 1.5), T - UAP - .2 * j, 24, X.rupa_warna((.72, .55, 1), (.3, .2, .7)), 1.4, .05, (0, 1, .15))
    for i, (*_, tj, tuju, _w, s) in enumerate(NAGA_L):
        t = T - tj - 1.0 - .02 * i
        c = DR + V(tuju[0], 0, tuju[2])
        d += X.debu_(c, t, 3.6 * s / 1.4, T, i, (1.6, 2.0, 1.2, 1), 26) + X.dinding_kejut(c, t, X.rupa_warna((.75, .95, .55), (.2, .4, .2)), 7, 1.6, .5, i) + X.tanah_retak(c, t, X.rupa_warna((.75, .95, .55), (.2, .4, .2)), 3.6, 3, i)
    return d


def _paha(m, c, s):
    bola(m, c, V(.42, .36, .36) * s, CAT, roll(.5), .03, BATA, 15, 10)
    m.rod(c + s * V(.25, .22, 0), c + s * V(.72, .62, 0), .09 * s, CAT, KERTAS, 8)
    for d in (-1, 1):
        bola(m, c + s * V(.76 + .05 * d, .68 - .06 * d, 0), V(.10, .10, .10) * s, CAT, eye3, .02, KERTAS, 9, 7)


def _mahkota_kecil(m, c, s, T):
    R = rot(1.6 * T)
    putar(m, c, [.40 * s, .44 * s, .42 * s], [-.20 * s, -.14 * s, .10 * s], CAT, EMAS, R, 1, .024, 21)
    for i in range(7):
        a = 2 * pi * i / 7
        tanduk(m, c + s * (R @ V(.42 * sin(a), .06, .42 * cos(a))), V(.1 * sin(a), 1, .1 * cos(a)), V(0, 0, 0), .38 * s, .11 * s, KUNING, 3, 6, .016)
        m.ball(c + s * (R @ V(.45 * sin(a), -.04, .45 * cos(a))), .06 * s, PIJAR, (1, 4, 5)[i % 3], n=7, m=5)


def _ranjang(m, c, s):
    kotak(m, c + s * V(0, -.12, 0), (1.05 * s, .22 * s, .62 * s), CAT, COKELAT, garis=.03)
    bola(m, c + s * V(.12, .06, 0), V(.44, .14, .30) * s, CAT, eye3, .03, LILAC, 15, 9)
    bola(m, c + s * V(-.38, .10, 0), V(.16, .11, .24) * s, CAT, eye3, .02, KERTAS, 11, 8)
    for d in (-1, 1):
        kotak(m, c + s * V(.52 * d, .06, 0), (.08 * s, .55 * s, .62 * s), CAT, COKELAT, garis=.03)


IMPIAN = (_paha, _mahkota_kecil, _ranjang)
OGRE5 = ((-2.6, -3.2), (2.8, -3.6), (-3.4, -6.6), (3.3, -7.2), (-1.0, -9.4), (1.6, -11.4), (-3.2, -12.6), (4.0, -13.0))


def _nafsu_letak(T):
    return OG + V(.5 * sin(.8 * (T - 49.2)), 0, 4.0 + .30 * (T - 49.2) + 2.35 * max(0, T - 52.2) - .4 * ease(52.2, 52.6, T))


def nafsu_(m, T):
    """Hawa Nafsu bertanya apa yang paling mereka inginkan, lalu mereka mengikutinya ke mana pun."""
    langit_(m, T, 7, OG + V(0, 4, 0), .07)
    c = _nafsu_letak(T)
    jalan = ease(52.1, 52.5, T)
    if jalan < .5:                                                             # ia berbalik menghadap para ogre, mengulurkan tangan
        yaw = pi - .35 + .1 * sin(T) - (pi - .35) * ease(51.7, 52.35, T)
        dosa5(m, T, HAWA, c, yaw, 1.12, dict(senyum=.6, buka=.35 * denyut(49.7, 51.4, T), toleh=.35 * sin(1.3 * (T - 49.2))), v=lerp(KHAS[HAWA], _ubah("tegak", pinggul=(.05, 1.02, 0), condong=(.02, .08), kiri=(-.45, .95, .30), kanan=(.42, 1.72, 1.02)), ease(49.4, 50.0, T)))
    else:
        v, rig = pose(cuplik("Walk_Formal_Loop", 1.1 * T))
        sosok(m, T, "dosa4", c, 0, v, TINGGI[HAWA] * 1.12, 0, 0, 0, dict(_rig=rig, senyum=.75, mata=.62))
    for i, (x, z) in enumerate(OGRE5):
        pikat = ease(50.9 + .10 * i, 51.4 + .10 * i, T)
        o = OG + V(x, 0, z + 1.2)
        if T > 52.35 + .10 * i:                                                # berbaris di belakangnya
            t = T - 52.35 - .10 * i
            tj = _nafsu_letak(T) + V(1.35 * (-1) ** i, 0, -3.1 - 1.75 * (i // 2) * 1.35)
            o = lerp(o, tj, ease(0, 1.1, t))
            klip, tt = "Zombie_Walk_Fwd_Loop", 1.5 * T + .3 * i
        else:
            klip, tt = "Zombie_Idle_Loop", T + i
        if np.linalg.norm(o + V(0, 2, 0) - m.eye) < 3.0:
            continue
        main(m, T, "ogre", o, ke(o, c) * (1 - jalan), klip, tt, 1.55, 1.0 if T < 52.0 else 0, dict(terpikat=pikat, buka=.35 * pikat, tunduk=-.12))
        w = ease(50.0 + .13 * i, 50.45 + .13 * i, T) * (1 - .0 * jalan)
        if w > .03 and i < 6:                                                  # gelembung impian
            p = o + V(.35 * (-1) ** i, 5.0 + .12 * sin(2 * T + i), .2)
            z_ = unit((m.eye - p) * V(1, .2, 1))
            x_ = unit(np.cross(up, z_))
            R = np.column_stack((x_, z_, np.cross(z_, x_)))
            cincin(m, p, 1.02 * w, .055, R, 1, 41)
            cincin(m, p, 1.12 * w, .022, R, 7, 41)
            f = IMPIAN[i % 3]
            f(m, p, .92 * w, T) if f is _mahkota_kecil else f(m, p, .92 * w)
            for j in range(3):
                m.ball(p + V(-.25 * (-1) ** i * j - .2 * (-1) ** i, -1.2 - .30 * j, 0), (.15 - .04 * j) * w, PIJAR, 1, n=9, m=7)
    r = np.random.default_rng(5).random((4, 60))
    q = np.asarray(c) + np.stack((9 * (r[0] - .5) + np.sin(T + 9 * r[1]), .3 + 4.5 * ((r[2] + .16 * T) % 1), 9 * (r[1] - .5)), 1)
    ok = np.linalg.norm(q - m.eye, axis=1) > 1.4
    bara(m, q[ok], (.05 * (.5 + r[3]))[ok], 1)


@di_efek
def e_nafsu_(T, eye):
    c = _nafsu_letak(T)
    d = []
    for i, (x, z) in enumerate(OGRE5[:6]):
        d += X.pukulan(OG + V(x, 3.2, z + 1.9), T - 51.15 - .10 * i, 1.5, X.MAWAR_, None, 16, benih=i, kilat=.5)
    return d + X.cincin_suar(c + V(0, .3, 0), T - 50.65, 9, X.MAWAR_, .8, .04, (0, 1, 0))


# ############################################################ babak 4: Kesombongan di batu tertinggi
@lru_cache(None)
def _hadirin():
    p, r = _lingkar(520, 9.5, 62, 12, ((pi, .75),))
    return p, r


def _massa_pr(m, T, gerak="diam", dongak=True, sela=3.5, dekat=10.0, saring=None):
    p, r = _hadirin()
    y = hadap_ke(p, V(0, 0, 0))
    k = (np.arange(len(p)) * 5) % 12
    ok = np.ones(len(p), bool) if saring is None else saring(p)
    for i, n in enumerate(("orc", "orc", "goblin", "goblin", "minotaur", "troll", "ogre", "orc", "goblin", "minotaur", "orc", "troll")):
        z = ok & (k == i)
        if z.any():
            bala(m, n, PR + V(0, 0, -6) + p[z], y[z], gerak, T, i, sela=sela, dekat=dekat)


def _duduk(T):
    v, rig = pose(cuplik("Sitting_Idle_Loop", T))
    v = v.copy()
    B = v[0:3]
    v[12:15] = B + V(-.72, .62, .42)                                           # kedua tangan di sandaran takhta
    v[15:18] = B + V(.72, .62, .42)
    rig = dict(rig, siku={-1: V(-.8, -.2, -.6), 1: V(.8, -.2, -.6)})
    return v, rig


def _pride_duduk(m, T, r=None, s=1.12):
    v, rig = _duduk(.6 * T)
    rig["H"] = rig["H"] @ tilt(-.06)
    return sosok(m, T, "dosa0", TAKHTA + V(0, .42, -.72), 0, v, s, 0, 0, 0, dict(dict(mata=.55, senyum=.18, toleh=.10 * sin(.8 * T)), _rig=rig, **(r or {})))


def sombong_(m, T):
    """Kesombongan hanya duduk di batu tertinggi, dan semua mendongak."""
    langit_(m, T, 8, TAKHTA + V(0, 4, 0), .04)
    _pride_duduk(m, T, dict(mata=.45 + .2 * ease(56.6, 57.0, T)))
    _massa_pr(m, T, "diam" if T < 59.5 else "siaga", saring=lambda p: ~((p[:, 2] > 17) & (np.abs(p[:, 0] - .14 * p[:, 2]) < 3.4)))
    for i in range(6):                                                         # naga berputar di belakang batunya
        a = .35 * T + 2 * pi * i / 6
        naga_liar(m, T, PR + V(26 * sin(a), 24 + 5 * sin(2.3 * i), -26 + 13 * cos(a)), rot(a + pi / 2) @ roll(-.3), 1.5, ((MERAH_BARA, KREM), (UNGU, LILAC), (TIRUS, SAGE))[i % 3], .7 * sin(6 * T + i))


@di_efek
def e_sombong_(T, eye):
    return X.cincin_suar(TAKHTA + V(0, 1.6, -1.2), T - 59.35, 16, X.EMAS_, 1.2, .03)


# ############################################################ babak 5: batu yang masih bernapas
BIKSU5 = BT5 + V(3.15, .62, 2.35)


def _biksu_duduk(m, T, mata=.04, toleh=0.0, tunduk=.12):
    v = _ubah("tegak", pinggul=(0, .42, 0), condong=(.05, 0), kiri=(-.34, .78, .52), kanan=(.34, .78, .52))
    v[6:9], v[9:12] = V(.36, .02, .62), V(-.36, .02, .60)
    v[1] += .018 * sin(1.5 * T)
    v[13] += .012 * sin(1.5 * T)
    sosok(m, T, "guru", BIKSU5, -.42, v, 1.0, 0, 0, 0, dict(mata=mata, toleh=toleh, tunduk=tunduk, senyum=-.05, marah=.1))
    tongkat(m, BIKSU5 + V(1.25, 1.9, -.2), V(.03, 1, -.02), T)


def _napas_batu(T):
    return max(0.0, sin(2 * pi * (T - 67.85) / 1.75)) ** 1.5 if T > 67.85 else 0.0


def kuil5_(m, T):
    """Di kuil di atas awan, biksu tua duduk di samping batu berlingkaran."""
    langit_(m, T, 5, KL + V(0, 6, 0), .0)
    awan_(m, T, 22, 34, 80, -13)
    q = np.random.default_rng(3).random((3, 9))
    for j in range(9):
        burung(m, KL + V(-26 + 5.0 * (T - 61) + 2.4 * (j - 4), 13 + 1.1 * abs(j - 4) * .6 + .5 * sin(T + j), 9 + 1.5 * abs(j - 4)), V(1, 0, 0), T + q[0, j], 1.2, KERTAS, j)
    batu5(m, T, BT5 + V(0, .85, 0), 1.0, 0, 0, .8)
    _biksu_duduk(m, T)


def batu5_(m, T):
    """Di dalamnya, sesuatu masih bernapas."""
    k = _napas_batu(T)
    langit_(m, T, 5, BT5 + V(0, 4, 2.5), .02 + .20 * k)
    awan_(m, T, 22, 34, 80, -13)
    c = BT5 + V(0, .85, 0)
    batu5(m, T, c, 1.0 + .012 * k, 0, k, .8 * (1 - k))
    _biksu_duduk(m, T, .04 + .9 * ease(68.6, 68.8, T), .55 * ease(68.7, 69.2, T), .12 - .1 * ease(68.6, 69, T))
    u = ease(69.55, 69.95, T)                                                  # sebuah mata merah membuka di titik gelapnya
    if u > .02:
        p = c + V(0, 3.1, 1.86)
        kedip = 1 if not 70.62 < T < 70.74 else .1
        bola(m, p, V(.56, .40 * u * kedip + .01, .05), HITAM, tilt(-.10), 0, 0, 21, 11)
        bola(m, p + V(0, 0, .03), V(.50, .33 * u * kedip + .008, .05), PIJAR, tilt(-.10), 0, 2, 21, 11)
        bola(m, p + V(.08 * sin(3 * T), 0, .06), V(.085, .30 * u * kedip + .008, .04), HITAM, tilt(-.10), 0, 0, 11, 9)


@di_efek
def e_batu5_(T, eye):
    k = _napas_batu(T)
    c = BT5 + V(0, 3.95, 2.1)
    d = X.suar_diam(c, 3.4, X.rupa_warna((1, .14, .06)), .50 * k)
    if k > .05:
        d += X.tersedot(c, T, 3.4, X.rupa_warna((1, .22, .08)), 34, .8, kuat=k)
    return d


# ############################################################ babak 6: rapat tujuh dosa
RP = PR + V(0, 0, 40.0)                                                        # meja batu bundar di kaki lembah
KURSI = ((0, SOMBONG), (.52, HAWA), (-.56, MURKA), (1.08, RAKUS), (-1.08, SERAKAH), (1.62, MALAS), (-1.56, DENGKI))


def _kursi_letak(i, R=4.6):
    a = pi + KURSI[i][0]
    return RP + V(R * sin(a), 0, R * cos(a)), a + pi


@lru_cache(None)
def _meja_cetak():
    def g(m):
        putar(m, V(0, 0, 0), [.02, 2.0, 1.3, 1.1, 1.5, 3.1, 3.2, 3.05, .02], [0, 0, .35, .75, 1.05, 1.15, 1.35, 1.45, 1.46], CAT, NAVY, garis=.06, n=41)
        for i in range(14):
            a = 2 * pi * i / 14
            m.rod(V(2.0 * sin(a), 1.48, 2.0 * cos(a)), V(2.85 * sin(a), 1.48, 2.85 * cos(a)), .035, PIJAR, 3, 5)
        q = [V(2.0 * sin(a), 1.48, 2.0 * cos(a)) for a in np.linspace(0, 2 * pi, 41)]
        for x, y in zip(q, q[1:]):
            m.rod(x, y, .035, PIJAR, 3, 5)
    return Cetakan(g)


def _enam(m, T, bicara_=0.0, r=None, sorot=0.0):
    for i, (_, j) in enumerate(KURSI):
        o, yaw = _kursi_letak(i)
        if np.linalg.norm(o + V(0, 1.6, 0) - m.eye) < 2.6:
            continue
        rr = dict(tunduk=.14, toleh=.10 * sin(.8 * T + 2 * i))
        if j == SOMBONG:
            rr = {**dict(tunduk=.02, buka=bicara_, senyum=.15, mata=.62), **(r or {})}
        v = KHAS[j]
        if j == SOMBONG:
            v = lerp(KHAS[0], _ubah("tegak", condong=(.02, 0), kiri=(-.62, 1.10, -.10), kanan=(.55, 1.60, .95)), .5 + .5 * sin(1.1 * T))
        dosa5(m, T, j, o, yaw, 1.0, rr, v=v)


def _meja(m, T):
    langit_(m, T, 7, RP + V(0, 3, 0), .06)
    bulan_dua(m, T)
    _meja_cetak().taruh(m, RP[None], 0.0, 1.0)
    p, r = _lingkar(120, 14, 40, 9)
    bala(m, "orc", RP + p[::2], hadap_ke(p[::2], V(0, 0, 0)), "diam", T, 3, sela=5)
    bala(m, "minotaur", RP + p[1::4], hadap_ke(p[1::4], V(0, 0, 0)), "diam", T, 4, sela=6)
    bala(m, "troll", RP + p[3::4], hadap_ke(p[3::4], V(0, 0, 0)), "diam", T, 5, sela=6)
    for i in range(8):
        a = 2 * pi * (i + .5) / 8
        api_unggun(m, T, RP + V(10.5 * sin(a), 0, 10.5 * cos(a)), .9, i)


def rapat1_(m, T):
    """Segel itu tidak ditahan oleh sihir."""
    _meja(m, T)
    _enam(m, T, bicara(T) if T < 73.7 else bicara(T) if T > 75.2 else 0)
    c = RP + V(0, 1.62 + .10 * sin(1.6 * T), 0)
    batu5(m, T, c, .19, 0, .5 + .5 * sin(3 * T), .8)
    taiji(m, c - V(0, .1, 0), up, .9 + .5 * ease(75.3, 76.0, T), 1, 0)


@di_efek
def e_rapat1_(T, eye):
    return X.cincin_suar(RP + V(0, 1.6, 0), T - 75.4, 4.5, X.EMAS_, .9, .05, (0, 1, 0))


RAS = (("elf", "elf", X.HIJAU_, 5), ("dwarf", "dwarf", X.EMAS_, 3), ("valkyrie", "valkyrie", X.BAJA_, 7), ("serigala", "serigala", X.KILAT_, 4))
IKAT = (77.65, 78.10, 78.66, 79.12)                                            # tiap bangsa menyala bergiliran


def rapat2_(m, T):
    """Setiap bangsa yang hidup di dunia ini menjaganya tetap tertutup."""
    _meja(m, T)
    _enam(m, T, bicara(T))
    c = RP + V(0, 1.55, 0)
    batu5(m, T, c + V(0, .06 * sin(1.6 * T), 0), .21, 0, .35, 1.0)
    for i, (g, _, w, p) in enumerate(RAS):
        u = ease(IKAT[i] - .1, IKAT[i] + .25, T)
        if u < .03:
            continue
        a = pi / 4 + pi / 2 * i
        o = c + V(1.95 * sin(a), -.05, 1.95 * cos(a))
        main(m, T, g, o, a, "Sword_Idle", T + i, .62 * BESAR[g] * (.75 + .25 * u) * (1 if g != "dwarf" else 1.12), 1.0, dict(sayap=.8, bidik=0))
        h = c + V(0, .72, 0)
        b = o + V(0, .95, 0)
        for k in range(9):                                                     # rantai cahaya ke batu
            x, y = lerp(b, h, k / 9 * u), lerp(b, h, (k + .62) / 9 * u)
            m.rod(x + V(0, .30 * sin(pi * k / 9), 0), y + V(0, .30 * sin(pi * (k + .62) / 9), 0), .045, PIJAR, p, 7)
        cincin(m, o + V(0, .06, 0), .52 * u, .035, eye3, p, 33)


@di_efek
def e_rapat2_(T, eye):
    c = RP + V(0, 1.55, 0)
    d = []
    for i, (_, _, w, _) in enumerate(RAS):
        a = pi / 4 + pi / 2 * i
        d += X.pukulan(c + V(2.1 * sin(a), .7, 2.1 * cos(a)), T - IKAT[i], 1.1, w, None, 22, benih=i, kilat=.6)
    return d


def senyum_(m, T):
    """Lalu ia tersenyum."""
    _meja(m, T)
    _enam(m, T, bicara(T) if T > 81.25 else 0, dict(senyum=.1 + .8 * ease(80.85, 81.25, T), marah=.85, mata=.62 + .25 * ease(82.2, 82.4, T)))
    batu5(m, T, RP + V(0, 1.55, 0), .21, 0, .35, 1.0)


# ------------------------------------------------------------ empat bangsa yang akan dimusnahkan
RS = [V(12000.0 + 1300 * i, 0, -1000.0) for i in range(4)]
RAS_T = (83.42, 84.42, 85.38, 86.56, 87.96)


def panggung_ras(m):
    r = np.random.default_rng(14).random((4, 60))
    o = RS[0]                                                                  # hutan elf
    bidang(m, o, 200, MONS_T, 3.0, 41)
    for i in range(46):
        a, R = pi + 2.6 * (r[0, i] - .5) * 2, 8 + 34 * r[1, i]
        q = o + V(R * sin(a), -.2, R * cos(a) + 3)
        if abs(q[0] - o[0]) < 2.4 and q[2] - o[2] > -12:
            continue
        m.rod(q, q + V(.4 * sin(i), 13 + 6 * r[2, i], 0), .55 + .5 * r[3, i], CAT, COKELAT, 9)
        m.rod(q, q + V(.4 * sin(i), 13 + 6 * r[2, i], 0), .64 + .5 * r[3, i], 3, 0, 9)
        for j in range(4):
            bola(m, q + V(1.6 * sin(2 * j + i), 11 + 2.1 * j, 1.6 * cos(2 * j + i)), V(3.4, 2.0, 3.4) * (1 - .12 * j), CAT, eye3, .08, (HIJAU, SAGE, 22)[(i + j) % 3], 13, 9)
    o = RS[1]                                                                  # tambang dwarf
    bidang(m, o, 200, MONS_T, 5.0, 41)
    for i in range(16):
        a = pi + 2.3 * (i / 15 - .5) * 2
        q = o + V((15 + 5 * (i % 3)) * sin(a), -1, (15 + 5 * (i % 3)) * cos(a) + 4)
        putar(m, q, [6, 5.0, 4.2, 2.6, .02], [0, 6, 12, 17, 20 + 4 * (i % 3)], CAT, (BESI, ABU, BATA)[i % 3], rot(i), 1, .12, 7)
    for d in (-1, 1):
        kotak(m, o + V(5.4 * d, 4.5, -9), (2.2, 9.0, 2.2), CAT, BESI, garis=.08)
        for h in (1.5, 4.5, 7.5):
            kotak(m, o + V(5.4 * d, h, -9), (2.6, .5, 2.6), CAT, EMAS, garis=.05)
        for i in range(5):
            bola(m, o + V((3.4 + .7 * (i % 2)) * d, .4 + .35 * (i % 3), -6.5 + i), V(.6, .5, .6), PIJAR if i % 2 else CAT, rot(i), .04, 3 if i % 2 else ABU, 7, 5)
    kotak(m, o + V(0, 9.6, -9), (13.6, 1.8, 2.8), CAT, BESI, garis=.08)
    o = RS[2]                                                                  # benteng valkyrie di awan
    bidang(m, o + V(0, -26, 0), 330, AWAN, 0.0, 41)
    putar(m, o, [.02, 9.4, 9.0, 6.0, .02], [0, 0, -1.0, -5, -11], CAT, KERTAS, garis=.08, n=41)
    putar(m, o, [8.6, 9.0, 8.6], [.0, .14, .22], CAT, EMAS, garis=.03, n=41)
    for i in range(6):
        a = pi + .52 * (i - 2.5)
        q = o + V(8.0 * sin(a), 0, 8.0 * cos(a))
        putar(m, q, [.75, .75, .52, .46, .46, .8, .8, .02], [0, .4, .5, 5, 9.0, 9.4, 9.9, 9.91], CAT, KERTAS, garis=.05, n=17)
        bola(m, q + V(0, 10.6, 0), V(.55, .60, .55), PIJAR, garis=.04, v=3, n=13, b=9)
    o = RS[3]                                                                  # tebing kaum serigala, malam berbulan
    bidang(m, o, 200, SALJU, 0.0, 41)
    for i in range(18):
        a = pi + 2.4 * (r[0, i + 20] - .5) * 2
        R = 17 + 26 * r[1, i + 20]
        pinus(m, o + V(R * sin(a), -.2, R * cos(a) + 3), 7 + 6 * r[2, i + 20], i)
    for i, (x, z, h) in enumerate(((-7, -9, 9), (8, -10, 12), (-15, -16, 15), (16, -18, 13))):
        tanduk(m, o + V(x, -.5, z), unit(V(.2 * sin(3 * i), 1, .1)), V(0, 0, 0), h, 2.4, (NAVY, BESI)[i % 2], 6, 8, .10)


_dunia_lama = dunia


def dunia(m):
    _dunia_lama(m)
    panggung_ras(m)


def _kilatan_retak(m, T, t0, i):
    """Garis merah gelap membelah gambar di akhir tiap bangsa."""
    u = ease(t0 - .26, t0 - .10, T)
    if u < .02:
        return
    z = unit(m.shot_arah)
    x = unit(np.cross(z, up))
    y = np.cross(x, z)
    c = m.eye + 3.0 * z
    r = np.random.default_rng(i).random(12) - .5
    n = 11
    a = np.linspace(-1.25, 1.25, n)
    s = (-1) ** i
    p = [c + (.62 * k + .16 * r[j]) * s * x + (1.25 * k + .10 * r[-j]) * y for j, k in enumerate(a)]
    e = int(1 + u * (n - 1))
    for q, w in list(zip(p, p[1:]))[:e]:
        m.rod(q, w, .060, HITAM, 0, 6)
        m.rod(q + .02 * -z, w + .02 * -z, .034, PIJAR, 2, 6)


def ras_(m, T):
    """Elf. Dwarf. Valkyrie. Manusia hewan."""
    i = int(np.clip(np.searchsorted(RAS_T, T, "right") - 1, 0, 3))
    o, t0, t1 = RS[i], RAS_T[i], RAS_T[i + 1]
    t = T - t0
    langit_(m, T, (1, 4, 5, 2)[i], o + V(0, 3, 0), .04)
    m.shot_arah = SHOT_ARAH(T)
    if i == 0:                                                                 # Sorrel menarik busur anginnya
        w = ease(.05, .45, t)
        v, rig = pose(cuplik("Sword_Idle", T))
        v = v.copy()
        v[12:15], v[15:18] = v[0:3] + V(-.30, .98, 1.08), v[0:3] + V(.42 - .1 * w, .95, .45 - .48 * w)
        rig = dict(rig, siku={-1: V(-.6, -.6, 0), 1: V(.95, .25, -.4)}, H=rot(-.10) @ tilt(-.04))
        sosok(m, T, "elf", o, .30, v, 1.12, 0, 0, 1.0, dict(_rig=rig, bidik=w, marah=.45, mata=.9))
        for j in range(26):                                                    # daun berputar dibawa angin
            a = 2 * pi * j / 26 + 3.6 * T
            R = 1.1 + .9 * ((j * .618) % 1)
            q = o + V(R * sin(a), .2 + 3.0 * ((j * .37 + .5 * T) % 1), R * cos(a))
            segi(m, q + .12 * np.array([[-1, -.5, 0], [1, -.5, 0], [.8, .6, 0], [-.8, .6, 0]]) @ (rot(5 * T + j) @ tilt(4 * T + 2 * j)).T, CAT, (HIJAU, SAGE, KUNING)[j % 3])
    elif i == 1:                                                               # Bruna menghantamkan dua kapaknya
        q = .34
        v, rig = pose(cuplik("TreeChopping_Loop", .72 + min(t, q + .02) * (.42 / q) if t < q else .16 + .10 * min(1, 4 * (t - q))))
        v = v.copy()
        v[12:15] = v[0:3] + (v[15:18] - v[0:3]) * V(-1, 1, 1)
        sosok(m, T, "dwarf", o, -.25, v, 1.12, 0, 0, 1.0, dict(_rig=rig, buka=.7, marah=.8))
        u = t - q
        if u > 0:
            n = np.random.default_rng(3).random((4, 22))
            for j in range(22):                                                # duri batu mencuat
                a = 2 * pi * n[0, j]
                R = 1.7 + 3.0 * n[1, j]
                h = ease(.02 * j * .5, .02 * j * .5 + .12, u) * (1.0 + 1.8 * n[2, j])
                if h > .05 and not (cos(a) > .3 and abs(sin(a)) < .75):
                    tanduk(m, o + V(R * sin(a), -.2, R * cos(a)), unit(V(.35 * sin(a), 1, .35 * cos(a))), V(0, 0, 0), h, .36, (BESI, ABU, EMAS)[j % 3], 4, 6, .04)
    elif i == 2:                                                               # Sigrid mendarat dengan sayap cahaya
        w = ease(0, .42, t)
        v, rig = pose(campur(cuplik("NinjaJump_Idle_Loop", .3), cuplik("Sword_Block", .3), ease(.25, .5, t)))
        sosok(m, T, "valkyrie", o + V(0, 2.6 * (1 - w) ** 1.5, 0), .22, v, 1.14, 0, 0, 1.0, dict(_rig=rig, sayap=1.35, kepak=.65 * sin(9 * t + 1) * (1 - .6 * w), marah=.6, mata=.9))
        for j in range(16):
            a = 2 * pi * j / 16 + .3 * T
            m.rod(o + V(0, 1.9, -1.2) + 1.5 * V(sin(a), cos(a), 0), o + V(0, 1.9, -1.2) + (2.3 + .5 * (j % 2)) * V(sin(a), cos(a), 0), .035, PIJAR, 3, 5)
    else:                                                                      # Raiga menerjang dengan cakar petirnya
        v, rig = pose(cuplik("Zombie_Scratch", .36 + .22 * ease(0, .42, t) + .05 * t))
        bulan_(m, V(.25, .42, -.87), 34.0)
        sosok(m, T, "serigala", o, -.15, v, 1.18, 0, 0, 0, dict(_rig=rig, buka=.95, marah=1, mata=1.0, tunduk=.50 - .45 * ease(.25, .6, t)))
        for d, k in ((-1, v[12:15]), (1, v[15:18])):
            for j in range(3):
                a = o + rot(-.15) @ (1.18 * k)
                petir(m, a, a + 1.5 * unit(V(sin(7 * j + 31 * T), .5 + sin(3 * j), cos(5 * j + 23 * T))), .035, int(30 * T) + j + 9 * d, 1)
        salju_turun(m, T, o, 6, 60, .2, 7, 5)
    _kilatan_retak(m, T, t1, i)


@di_efek
def e_ras_(T, eye):
    i = int(np.clip(np.searchsorted(RAS_T, T, "right") - 1, 0, 3))
    o, t = RS[i], T - RAS_T[i]
    if i == 0:
        return X.cincin_suar(o + V(0, 1.2, 0), t - .05, 4.2, X.HIJAU_, .8, .05, (0, 1, .2)) + X.cincin_suar(o + V(0, 2.2, 0), t - .3, 5.0, X.HIJAU_, .7, .04, (.3, 1, -.2)) + X.suar_diam(o + V(.6, 2.2, 1.3), 1.2, X.HIJAU_, .5 * ease(.2, .5, t))
    if i == 1:
        q = t - .34
        return X.pukulan(o + V(0, .5, 1.1), q, 2.0, X.EMAS_, 0, 60, benih=2, kilat=.7) + X.dinding_kejut(o + V(0, 0, 1), q, X.EMAS_, 7, 1.8, .6) + X.tanah_retak(o + V(0, 0, 1), q, X.EMAS_, 4.2, 3) + X.debu_(o + V(0, 0, 1), q, 1.8, T, 1)
    if i == 2:
        return X.dinding_kejut(o, t - .40, X.rupa_warna((.8, .6, .25), (.4, .3, .1), (.9, .8, .5)), 6, .8, .35) + X.cincin_suar(o + V(0, 2.0, -.9), t - .35, 6.5, X.rupa_warna((1, .9, .6)), .7)
    return X.pukulan(o + V(0, 1.9, 1.2), t - .42, 2.0, X.rupa_warna((.35, .6, 1), (.1, .2, .5)), 0, 40, benih=4, kilat=.12) + X.cincin_suar(o + V(0, .3, 0), t - .42, 6, X.rupa_warna((.35, .6, 1), (.1, .2, .5)), .7, .04, (0, 1, 0))


RETAK_T = (88.52, 89.20, 89.86, 90.44, 91.18)


def retak_(m, T):
    """Setiap bangsa yang musnah adalah satu retakan lagi di batu itu."""
    k = max(0, 1 - 5 * min(abs(T - q) for q in RETAK_T))
    langit_(m, T, 4, BT5 + V(0, 4, 2.5), .05 + .30 * k)
    n = sum(ease(q, q + .16, T) for q in RETAK_T)
    c = BT5 + V(0, .85, 0) + .03 * k * V(sin(90 * T), cos(77 * T), 0)
    batu5(m, T, c, 1.0, n, .15 * n + .3 * abs(sin(3 * T)), .3)
    for i, (g, _, w, p) in enumerate(RAS):                                     # rantai cahaya tiap bangsa putus satu per satu
        q = RETAK_T[i]
        a = (-.95, -.42, .42, .95)[i]
        x = c + V(0, 3.1, 1.2)
        y = c + V(9.5 * sin(a), 6.5 + 1.0 * (i % 2), 6.0)
        if T < q:
            for j in range(10):
                m.rod(lerp(x, y, j / 10), lerp(x, y, (j + .62) / 10), .10, PIJAR, p, 7)
        elif T < q + .55:
            t = T - q
            for j in range(10):
                z = lerp(x, y, (j + .3) / 10) + t * V(2.2 * sin(5 * j), 1.5 * cos(3 * j) - 5 * t, 2 * sin(2 * j))
                d = .45 * V(sin(9 * T + j), cos(7 * T + 2 * j), sin(j))
                m.rod(z - d, z + d, .09 * (1 - t / .55), PIJAR, p, 6)
    serp = T - RETAK_T[3]
    if serp > 0:
        serpih(m, c + V(0, 3.4, 1.9), serp, 24, 5, 4, .26, BESI, BT5[1] + .9, (0, .2, 1))
    u = ease(91.18, 91.5, T)
    if u > .02:
        p = c + V(0, 3.1, 1.86)
        bola(m, p, V(.60, .44 * u + .01, .05), HITAM, tilt(-.10), 0, 0, 21, 11)
        bola(m, p + V(0, 0, .03), V(.54, .37 * u + .008, .05), PIJAR, tilt(-.10), 0, 2, 21, 11)
        bola(m, p + V(0, 0, .06), V(.09, .34 * u + .008, .04), HITAM, tilt(-.10), 0, 0, 11, 9)


@di_efek
def e_retak_(T, eye):
    c = BT5 + V(0, 3.95, 2.2)
    d = X.suar_diam(c, 3.0, X.rupa_warna((1, .14, .06)), .05 * sum(T > q for q in RETAK_T))
    for i, q in enumerate(RETAK_T):
        x, y = RETAKAN[i][1]
        d += X.pukulan(BT5 + V(x, .85 + y, 2.1), T - q, 1.7 + .3 * i, X.API_, None, 30, arah=(0, .2, 1), benih=i, kilat=.6)
    return d + X.dinding_kejut(BT5 + V(0, .9, 0), T - RETAK_T[4], X.API_, 13, 3, .8)


# ############################################################ babak 7: sejuta monster, dan satu yang tidak


@lru_cache(None)
def _jauh_cetak(j):
    def g(m):
        k = (22, COKELAT, TIRUS, KULIT_SAWO)[j]
        h = (1.0, 1.35, 1.5, 1.25)[j]
        putar(m, V(0, 0, 0), [.50, .62, .55, .02], [0, .8 * h, 1.9 * h, 2.2 * h], CAT, k, garis=0, n=6)
        m.ball(V(0, 2.55 * h, .05), .48, CAT, k, n=6, m=5)
        for d in (-1, 1):
            m.ball(V(.18 * d, 2.6 * h, .46), .10, PIJAR, (3, 2, 3, 0)[j], n=4, m=3)
            tanduk(m, V(.35 * d, 2.8 * h, 0), unit(V(d, .8, 0)), V(0, 0, 0), .7, .14, KREM, 2, 4, 0)
        m.rod(V(.7, 1.0, .1), V(.8, 3.9 * h, .2), .07, CAT, COKELAT, 4)
        m.ball(V(.8, 3.9 * h, .2), .20, PIJAR if j % 2 else CAT, 0 if j % 2 else BESI, n=5, m=4)
    return Cetakan(g)


@lru_cache(None)
def _lautan(benih=2):
    r = np.random.default_rng(benih).random((4, 5200))
    x, z = 330 * (r[0] - .5), 52 + 230 * r[1] ** .8
    return np.stack((x, 0 * x, z), 1), r


def lautan_monster(m, T, maju=0.0, arah=pi, lompat=1.0, dari=48.0, sampai=300.0):
    p, r = _lautan()
    q = p + V(0, 0, maju)
    q = q + np.stack((0 * r[2], lompat * .45 * np.maximum(0, np.sin(7 * T + 40 * r[2])), 0 * r[2]), 1)
    ok = (q[:, 2] > dari) & (q[:, 2] < sampai) & (np.linalg.norm(PR + q - m.eye, axis=1) > 16)
    for j in range(4):
        i = ok & ((40 * r[3]).astype(int) % 4 == j)
        _jauh_cetak(j).taruh(m, PR + q[i], arah + .5 * (r[2][i] - .5), .95 + .45 * r[0][i])


@lru_cache(None)
def _barisan5(n=330, x=26.0, z0=3.0, z1=42.0, benih=17):
    r = np.random.default_rng(benih).random((3, n))
    p = np.stack((2 * x * (r[0] - .5), 0 * r[0], z0 + (z1 - z0) * r[1]), 1)
    a = np.full(n, True)                                                       # jarangkan yang bertumpuk
    for i in range(n):
        if a[i]:
            d = np.linalg.norm(p[i + 1:] - p[i], axis=1)
            a[i + 1:] &= d > 1.55
    return p[a], r[2][a]


JENIS_B = ("orc", "goblin", "orc", "minotaur", "goblin", "orc", "troll", "orc", "goblin", "ogre", "orc", "minotaur")


def _bala_depan(m, T, gerak, yaw, maju=0.0, saring=None, sela=2.6, dekat=9.0):
    p, r = _barisan5()
    p = p + V(0, 0, maju)
    ok = np.ones(len(p), bool) if saring is None else saring(p)
    for i, n in enumerate(JENIS_B):
        z = ok & (np.arange(len(p)) % len(JENIS_B) == i)
        if z.any():
            bala(m, n, PR + p[z], yaw, gerak, T, i, sela=sela * BESAR[n] / 1.18, dekat=dekat)


def _naga_awan(m, T, n=6, R=40, y=26, pusat=(0, 0, 20)):
    for i in range(n):
        a = .4 * T + 2 * pi * i / n
        naga_liar(m, T, PR + V(*pusat) + V(R * sin(a), y + 5 * sin(2.3 * i), .6 * R * cos(a)), rot(a + pi / 2) @ roll(-.3), 1.7, ((MERAH_BARA, KREM), (UNGU, LILAC), (TIRUS, SAGE))[i % 3], .7 * sin(6 * T + i))


def raung_(m, T):
    """Sejuta monster meraung."""
    langit_(m, T, 4, PR + V(0, 16, 20), .06 + .08 * ease(93.6, 94.2, T))
    v, rig = pose(cuplik("Idle_FoldArms_Loop", T))
    u = ease(93.2, 93.6, T)
    vt = lerp(KHAS[0], _ubah("tegak", condong=(-.10, 0), kiri=(-1.25, 2.05, .30), kanan=(1.25, 2.05, .30)), u)
    dosa5(m, T, SOMBONG, TAKHTA + V(0, .1, 1.7), 0, 1.12, dict(tunduk=-.1), v=vt)
    _bala_depan(m, T, "sorak", pi)
    lautan_monster(m, T)
    _naga_awan(m, T, 5, 46, 30, (0, 0, 60))


@di_efek
def e_raung_(T, eye):
    d = X.cincin_suar(TAKHTA + V(0, 1.8, 1.7), T - 93.62, 30, X.EMAS_, .9, .03, (0, 1, 0))
    return d + X.dinding_kejut(PR + V(0, 0, 4), T - 93.66, X.API_, 60, 5, 1.2)


def raung2_(m, T):
    langit_(m, T, 4, PR + V(0, 6, 20), .12)
    _bala_depan(m, T, "sorak", pi, sela=2.2, dekat=13, saring=lambda p: p[:, 2] > 8.2)
    lautan_monster(m, T)
    for i in (0, 4):
        api_unggun(m, T, PR + V(-9 + 4.5 * i, 0, 6.6 + .8 * (i % 2)), .7, i)
    _naga_awan(m, T, 4, 40, 24, (0, 0, 40))


NB = PR + V(0, 0, 47.5)                                                        # tempat Nib, di barisan paling belakang
LETAK5 = 104.42                                                                # tombak menyentuh tanah
LARI5 = 105.75


def _tombak_nib(T):
    """Letak genggaman dan arah tombak: dipegang tegak, lalu diletakkan pelan."""
    w = ease(103.75, LETAK5, T)
    return NB + lerp(V(.62, 1.02, .22), V(.95, .06, .35), w), unit(lerp(V(.10, 1, -.06), V(1.0, .0, .12), w ** .8))


def nib1_(m, T):
    """Kecuali satu: goblin kecil bernama Nib, dengan tombak yang terlalu besar."""
    langit_(m, T, 4, NB + V(0, 3, -3), .05)
    _bala_depan(m, T, "sorak", pi, sela=2.4, saring=lambda p: ~((np.abs(p[:, 0]) < 2.4) & (p[:, 2] > 37)))
    gemetar = .012 * sin(31 * T)
    a, D = _tombak_nib(T)
    v, rig = pose(cuplik("Idle_Loop", T))
    v = v.copy()
    v[15:18] = (rot(-pi) @ (a - NB) - V(0, 1.35, 0)) / .66 + V(0, 1.35, 0) + V(gemetar, 0, 0) if False else v[0:3] + V(.70, .42, .34)
    v[12:15] = v[0:3] + V(-.42, .30, .42)
    rig = dict(rig, siku={-1: V(-.8, -.4, -.3), 1: V(.8, -.4, -.3)})
    _nib(m, T, NB, pi - .18 * denyut(99.8, 101.5, T), v, rig, dict(tunduk=-.12 + gemetar, toleh=.22 * sin(1.5 * T) * (T > 98.6), telinga=.55, sedih=.75, mata=1.3, lirik=(.6 * sin(1.7 * T), .2)), tombak_=True)


def _nib(m, T, o, yaw, v, rig, r, tombak_=False, s=.80):
    q = sosok(m, T, "goblin", o, yaw, v, s, 0, 0, 0, dict(r, _rig=rig))
    if tombak_:
        g = o + s * (rot(yaw) @ (v[15:18] * V(1, 1, 1)))
        D = unit(V(-.12 + .03 * sin(2 * T), 1, .05))
        m.rod(g - 1.25 * D, g + 3.0 * D, .060, CAT, COKELAT, 8)
        m.rod(g - 1.25 * D, g + 3.0 * D, .088, 3, 0, 8)
        putar(m, g + 3.0 * D, [.08, .22, .15, .004], [-.04, .14, .50, .95], CAT, BESI, _arah_(D), .35, .024, 9)
        for i in range(3):
            tanduk(m, g + 2.85 * D, unit(V(sin(2.1 * i), -.6, cos(2.1 * i))), V(0, 0, 0), .42, .07, MERAH, 4, 6, .012)
    return q


def _tombak_lepas(m, T):
    """Tombak turun dari tangannya dan berbaring di tanah."""
    w = ease(103.75, LETAK5, T)
    p0, D0 = NB + V(-.57, 1.36, -.28), unit(V(-.12, 1, .05))
    p1, D1 = NB + V(-.95, .12, -.95), unit(V(-1, 0, -.18))
    g, D = lerp(p0, p1, w), unit(lerp(D0, D1, w))
    m.rod(g - 1.25 * D, g + 3.0 * D, .060, CAT, COKELAT, 8)
    m.rod(g - 1.25 * D, g + 3.0 * D, .088, 3, 0, 8)
    putar(m, g + 3.0 * D, [.08, .22, .15, .004], [-.04, .14, .50, .95], CAT, BESI, _arah_(D), .35, .024, 9)
    for i in range(3):
        tanduk(m, g + 2.85 * D, unit(V(sin(2.1 * i), -.6, cos(2.1 * i))), V(0, 0, 0), .42, .07, MERAH, 4, 6, .012)
    return g


def _nib_lari(T):
    """Letak Nib sesudah ia berlari menjauhi pasukan, ke arah +z."""
    t = max(0, T - LARI5)
    return NB + V(.35 * sin(1.1 * t), 0, 5.6 * t - 1.1 * (1 - np.exp(-1.6 * t)) * 1.6)


def nib2_(m, T):
    """Ia tidak meraung. Ia meletakkan tombaknya. Lalu ia lari."""
    langit_(m, T, 4, NB + V(0, 3, 0), .05)
    _bala_depan(m, T, "sorak", pi, sela=2.6, saring=lambda p: ~((np.abs(p[:, 0]) < 2.6) & (p[:, 2] > 37)))
    if T < LETAK5 + .45:                                                       # berlutut meletakkan tombak
        w = ease(103.7, LETAK5, T)
        h = campur(cuplik("Idle_Loop", T), cuplik("Fixing_Kneeling", .95), w)
        v, rig = pose(h)
        v = v.copy()
        k = 1 - ease(LETAK5, LETAK5 + .25, T)
        g = _tombak_lepas(m, T)
        t_ = rot(-pi) @ (g - NB) / .80
        v[15:18] = lerp(v[15:18], t_, .92 * k)
        _nib(m, T, NB, pi, v, rig, dict(tunduk=.25 * w - .1, telinga=.55 - .35 * w, sedih=.55 - .4 * w, mata=1.15, marah=.25 * w))
    else:
        _tombak_lepas(m, 200)
        w = ease(LETAK5 + .45, LETAK5 + .95, T)
        if T < LARI5:
            v, rig = pose(campur(cuplik("Fixing_Kneeling", .95), cuplik("Idle_Loop", T), w))
            yaw = pi - pi * ease(LETAK5 + .75, LARI5 - .05, T)
            _nib(m, T, NB, yaw, v, rig, dict(tunduk=.12 * (1 - w), telinga=.1, sedih=.1, marah=.4, mata=1.15, toleh=-.3 * denyut(LETAK5 + .5, LARI5, T)))
        else:
            v, rig = pose(cuplik("Sprint_Loop", 1.25 * (T - LARI5)))
            _nib(m, T, _nib_lari(T), 0, v, rig, dict(telinga=.75, marah=.45, sedih=.2, mata=1.2, buka=.4 * abs(sin(6 * T)), tunduk=-.12))


@di_efek
def e_nib2_(T, eye):
    d = X.debu_(NB + V(-.9, 0, -.9), T - LETAK5, .8, T, 1, n=12)
    for i in range(8):
        t0 = LARI5 + .05 + .27 * i
        d += X.debu_(_nib_lari(t0) + V(.15 * (-1) ** i, 0, -.2), T - t0, .75, T, 2 + i, n=10)
    return d


def baris_(m, T):
    """Di belakangnya, seluruh negeri mulai berbaris."""
    langit_(m, T, 4, _nib_lari(T) + V(0, 4, -6), .07)
    v, rig = pose(cuplik("Sprint_Loop", 1.25 * (T - LARI5)))
    o = _nib_lari(T)
    _nib(m, T, o, 0, v, rig, dict(telinga=.75, marah=.45, sedih=.25, mata=1.25, buka=.45 * abs(sin(6 * T)), tunduk=-.10, toleh=.55 * denyut(109.0, 109.9, T)))
    z0 = o[2] - PR[2]
    maju = z0 - 61.0 + .5 * (T - 108.2)                                        # barisan mengejar perlahan
    p, r = _barisan5()
    _bala_depan(m, T, "jalan", 0.0, maju, sela=3.2, dekat=11)
    lautan_monster(m, T, maju + 5 - 62 - 230, 0.0, .25, -400, z0 - 58)
    q, r2 = _lautan(5)
    for j in range(4):                                                         # lapisan terjauh menghitam sampai kaki langit
        i = ((40 * r2[3]).astype(int) % 4 == j) & (np.arange(len(q)) % 2 == 0)
        _jauh_cetak(j).taruh(m, PR + V(0, 0, maju - 52) + q[i] * V(1, 1, -1), .5 * (r2[2][i] - .5), 1.05 + .5 * r2[0][i])
    w, rg = pose(cuplik("Zombie_Walk_Fwd_Loop", .8 * T))
    sosok(m, T, "dosa1", PR + V(-17, 0, maju - 22), .06, w, 6.2, 0, 0, 0, dict(_rig=rg, buka=.5))
    w, rg = pose(cuplik("Walk_Loop", .62 * T))
    sosok(m, T, "dosa5", PR + V(21, 0, maju - 36), -.06, w, 9.0, 0, 0, 0, dict(_rig=rg, perut=.6 + .4 * sin(2 * T)))
    for i in range(7):
        a = 1.7 * i
        naga_liar(m, T, PR + V(-34 + 11.5 * i + 3 * sin(T + a), 19 + 6 * abs(sin(2.1 * i)), maju - 14 - 9 * (i % 3)), roll(.12 * sin(T + i)), 1.9, ((MERAH_BARA, KREM), (UNGU, LILAC), (TIRUS, SAGE))[i % 3], .7 * sin(5.5 * T + i))


@di_efek
def e_baris_(T, eye):
    d = []
    for i in range(24):
        t0 = 107.2 + .27 * i
        d += X.debu_(_nib_lari(t0) + V(.15 * (-1) ** i, 0, -.2), T - t0, .75, T, 2 + i, n=10)
    z = _nib_lari(T)[2] - PR[2] - 61 + 42
    for i in range(5):
        for k in range(3):
            t0 = 108.0 + .5 * i + 1.0 * k
            d += X.debu_(PR + V(-14 + 7 * i, 0, z), T - t0, 2.6, T, 3 * i + k, n=16)
    return d


PR_ = TAKHTA + V(0, .1, 0)


def _puncak(m, T, langit=4):
    langit_(m, T, langit, TAKHTA + V(0, 3, 2), .05)
    _naga_awan(m, T, 5, 46, 24, (0, 0, -34))
    lautan_monster(m, T, 1.2 * (T - 111), 0.0, .2)


def iri2_(m, T):
    """Perlukah kutangkap dia, tanya Iri Hati."""
    _puncak(m, T)
    _pride_duduk(m, T, dict(mata=.55, senyum=.1, toleh=.10 - .28 * ease(112.4, 113.2, T)))
    u = ease(111.9, 112.6, T)
    v = lerp(KHAS[DENGKI], _ubah("tegak", condong=(.30, -.08), puntir=-.30, kiri=(-.45, 1.05, .35), kanan=(.72, 1.95, 1.05)), u)
    dosa5(m, T, DENGKI, TAKHTA + V(-1.85, .1, .55), .42 * (1 - u) + .15, 1.12, dict(toleh=.45 * (1 - u) - .15, tunduk=.12), v=v)


def akhir5_(m, T):
    """Biarkan ia pergi."""
    _puncak(m, T)
    b = bicara(T) if T < 115.4 else 0
    v, rig = _duduk(.6 * T)
    u = ease(114.5, 115.1, T)
    v[15:18] = lerp(v[15:18], v[0:3] + V(.62, 1.28, .78), u)                   # satu tangan terangkat malas: biarkan
    v[17] += .06 * u * sin(5 * T)
    rig["H"] = rig["H"] @ tilt(-.06)
    sosok(m, T, "dosa0", TAKHTA + V(0, .42, -.72), 0, v, 1.12, 0, 0, 0, dict(_rig=rig, mata=.55, senyum=.12 + .55 * ease(115.4, 116.1, T), buka=b, marah=.6, toleh=-.10))
    dosa5(m, T, DENGKI, TAKHTA + V(-1.85, .1, .55), .35, 1.12, dict(toleh=.45, tunduk=.10))


def akhir6_(m, T):
    """Siapa yang akan percaya pada seekor goblin?"""
    langit_(m, T, 8, _nib_lari(110) + V(0, 6, 20), .03)
    t = T - 116.6
    o = PR + V(1.2 * sin(.6 * t), 0, 112 + 5.6 * t)
    v, rig = pose(cuplik("Sprint_Loop", 1.25 * T))
    _nib(m, T, o, 0, v, rig, dict(telinga=.8, marah=.55, sedih=.1, mata=1.2, buka=.4 * abs(sin(6 * T)), tunduk=-.10))
    for i in range(26):                                                        # jejak kaki kecil
        z = o[2] - 1.0 - .75 * i
        bola(m, V(o[0] - .25 * sin(.13 * i) + .16 * (-1) ** i, .02, z), V(.10, .02, .17), CAT, garis=0, v=PLUM, n=9, b=4)
    awan_(m, T, 14, 22, 60, 24, .35, PR + V(26, 0, 330))


@di_efek
def e_akhir6_(T, eye):
    d = []
    for i in range(16):
        t0 = 115.6 + .27 * i
        t = t0 - 116.6
        d += X.debu_(PR + V(1.2 * sin(.6 * t) + .15 * (-1) ** i, 0, 112 + 5.6 * t - .3), T - t0, .75, T, 2 + i, n=10)
    return d


def kuil_jauh(m):
    """Kuil di atas awan, terlihat kecil di kaki langit: tujuan Nib."""
    c = PR + V(26, 0, 330)
    tiang_batu(m, c, 22, 62, 5, 3)
    v, i = bentuk("pagoda")
    tempelkan(m, v, i, c + V(0, 63, 0), eye3, 1.7)
    for j, (x, z, h, r) in enumerate(((-60, 20, 34, 14), (-34, 50, 48, 13), (54, 30, 42, 15), (84, -10, 30, 16), (-96, -10, 26, 17))):
        tiang_batu(m, c + V(x, 0, z), r, h, 30 + j, 2)


_dunia_dua = dunia


def dunia(m):
    _dunia_dua(m)
    kuil_jauh(m)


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


def kaki_(r, dasar=OR):
    return lambda T: dasar + r.letak(T)[:3]



SHOTS = (
    bidik("jatuh5_", di(MN, (0, (-1.2, 1.3, 25.0), (3.4, 16.5, -4), 64, -3), (1.6, (-.8, 1.5, 24.6), (1.6, 11.0, -4), 64, 0), (2.6, (-.6, 2.2, 25.0), (0, 6.4, -4), 64, 2), (3.95, (-.4, 3.4, 27.0), (-.4, 4.0, -4), 64, 3)), "rawa", tuple(MN + V(0, 0, 6)), 34, .02),
    bidik("pagi5_", busur((3.9, BK + V(0, 0, 8), 26, 13.0, 5.6, BK + V(-.2, 3.6, 0), 58, 3), (5.6, BK + V(0, 0, 8), 6, 15, 6.6, BK + V(0, 3.0, 1), 59, 0), (8.35, BK + V(0, 0, 8), -30, 21, 10.5, BK + V(0, 1.8, 3), 60, -3)), "lembah", tuple(BK + V(0, 0, 8)), 40, .03),
    bidik("tujuh5_", [(t, tuple(_jalan_dosa(t) + V(*e)), tuple(_jalan_dosa(t) + V(*q)), f, b) for t, e, q, f, b in di(V(0, 0, 0), (8.3, (-4.6, 1.6, 7.6), (0, 3.4, -3), 60, -4), (10.4, (-1.6, 2.2, 10.4), (0, 4.6, -3), 62, 0), (11.7, (.8, 2.8, 10.8), (0, 3.7, -3), 61, 1), (14.2, (3.6, 3.4, 10.4), (0, 2.1, -2), 59, 4))], "rawa", tuple(MN + V(0, 0, 36)), 30, .04),
    bidik("wrath1_", [(t, tuple(OR + V(e[0], e[1], e[2] + 31 - 4.6 * (t - 14.2))), tuple(OR + V(q[0], q[1], q[2] + 31 - 4.6 * (t - 14.2))), f, b) for t, e, q, f, b in di(V(0, 0, 0), (14.2, (2.2, .7, 8.2), (-.1, 3.0, -4), 60, 4), (15.6, (-1.8, 2.2, 8.6), (0, 2.8, -4), 60, 0), (17.15, (-4.4, 4.6, 9.0), (.6, 2.2, -6), 60, -3))], "api_", tuple(OR + V(0, 0, 8)), 34, .04),
    bidik("laga1_", bingkai("laga1_", [(kaki_(_laga1()[0]), 4.9, None), (kaki_(_laga1()[1]), 3.4, (17, 19.0)), (kaki_(_laga1()[2]), 3.4, (18.75, 22))], (17.1, 58, 1.5, 3), (18.1, 72, 1.3, 1), (18.8, 84, 1.2, -2), (19.4, 48, 1.7, -2), (20.3, 14, 1.4, 1), (21.2, -8, 1.9, 3), rmaks=15), "api_", tuple(OR), 26, .04, (), ((18.4, 19.1), (20.2, 20.75))),
    bidik("laga2_", busur((21.15, OR, 2, 11.0, 1.7, OR + V(0, 2.7, 0), 60, 3), (21.72, OR, 26, 11.2, 1.8, OR + V(0, 2.8, 0), 60, 2), (22.42, OR, 78, 11.6, 2.0, OR + V(0, 3.0, 0), 60, 1), (23.12, OR, 144, 12.2, 2.4, OR + V(0, 3.3, 0), 61, 0), (24.22, OR, 246, 13.2, 2.6, OR + V(0, 3.8, 0), 62, -1), (25.02, OR, 326, 14.4, 2.2, OR + V(0, 4.6, 0), 62, 0), (25.9, OR, 392, 15.8, 1.6, OR + V(0, 5.6, 0), 63, 2)), "api_", tuple(OR), 28, .04, ((21.2, 25.9),)),
    bidik("laga3_", bingkai("laga3_", [(kaki_(_laga3()[1]), 11.0, None), (kaki_(_laga3()[0]), 6.8, (26.1, 27.9))], (25.85, 98, 1.6, -4), (26.8, 109, 2.4, -1), (27.6, 118, 3.4, 1), (28.4, 125, 1.6, 3), (29.6, 134, 2.4, 4), lensa=66, rmin=14, rmaks=26, isi=.86), "api_", tuple(OR), 36, .04, (), ((26.6, 27.5), (28.0, 28.6))),
    bidik("subuh_", busur((29.55, OR + V(0, 0, 2), 28, 14.5, 1.2, OR + V(0, 6.0, -1), 63, 3), (30.7, OR + V(0, 0, 2), 10, 18.5, 4.2, OR + V(0, 5.0, 0), 62, 0), (31.95, OR + V(0, 0, 2), -6, 22, 8.0, OR + V(0, 4.0, 1), 62, -2)), "fajar5", tuple(OR), 36, .03),
)


def _arah_ras(T):
    i = int(np.clip(np.searchsorted(RAS_T, T, "right") - 1, 0, 3))
    s = next(x for x in SHOTS if x.name == f"ras{i}_")
    k = np.asarray(s.spline(T), float)
    return k[3:6] - k[0:3]


SHOT_ARAH = _arah_ras
ras0_ = ras1_ = ras2_ = ras3_ = ras_
for _i in range(4):
    EFEK[f'ras{_i}_'] = EFEK['ras_']


def _kam_ras():
    k = []
    for i, (a0, a1, r0, r1, y0, y1, h) in enumerate(((-18, 20, 5.4, 4.6, 1.2, 1.7, 1.9), (24, -10, 6.2, 5.0, .7, 1.5, 1.45), (-22, 12, 6.6, 5.4, .6, 1.4, 2.3), (20, -14, 4.8, 4.2, 1.0, 1.6, 1.9))):
        t0, t1 = RAS_T[i], RAS_T[i + 1]
        k.append(busur((t0, RS[i], a0, r0, y0, RS[i] + V(0, h, 0), 54, 4 * (-1) ** i), (.5 * (t0 + t1), RS[i], .5 * (a0 + a1), .5 * (r0 + r1), .5 * (y0 + y1), RS[i] + V(0, h, 0), 54, 0), (t1, RS[i], a1, r1, y1, RS[i] + V(0, h, 0), 54, -3 * (-1) ** i)))
    return k


SHOTS += (
    bidik("emas_", busur((31.9, TR + V(0, 0, -2), 24, 15.0, 5.4, TR + V(0, 3.6, -7), 62, 3), (33.3, TR + V(0, 0, -2), 6, 16.0, 5.0, TR + V(0, 5.4, -7), 62, 0), (35.0, TR + V(0, 0, -2), -12, 14.0, 6.4, TR + V(0, 6.8, -7), 60, -3)), "gua", tuple(TR + V(0, 0, -3)), 26, .04),
    bidik("iri_", busur((34.95, HP + V(0, 0, -1.6), -20, 5.0, 1.5, HP + V(0, 1.9, -1.6), 54, -3), (36.3, HP + V(0, 0, -1.6), 0, 4.4, 1.6, HP + V(0, 2.0, -1.6), 54, 0), (37.4, HP + V(0, 0, -1.6), 18, 12.0, 3.2, HP + V(0, 2.0, -.8), 57, 1), (38.35, HP + V(0, 0, -1.6), 8, 9.6, 3.0, HP + V(0, 2.2, -1.2), 54, 0), (39.65, HP + V(0, 0, -1.6), 4, 4.0, 2.6, HP + V(0, 2.55, -1.6), 46, -2)), "senja5", tuple(HP), 20, .06),
    bidik("rakus_", busur((39.6, MT, 20, 44, 4.0, MT + V(0, 13, -12), 64, 3), (41.4, MT, 6, 46, 7.0, MT + V(0, 15, -14), 64, 0), (43.2, MT, -8, 44, 6.0, MT + V(0, 16, -20), 64, -1), (44.25, MT, -14, 42, 4.0, MT + V(0, 17, -24), 64, -3)), "gurun", tuple(MT + V(0, 0, -6)), 60, .02),
    bidik("malas_", di(DR, (44.2, (3.0, 20.0, 9.5), (0, 20.2, -4), 52, 3), (45.4, (.6, 20.4, 8.0), (0, 20.4, -4), 54, 0), (46.5, (-2.5, 13.0, 23), (0, 17.0, -6), 62, -1), (47.6, (-1.5, 5.0, 25), (0, 6.4, -4), 63, 0), (49.25, (2.0, 3.6, 14.5), (-.2, 2.7, 0), 60, 2)), "padang", tuple(DR + V(0, 6, -4)), 44, .03),
    bidik("nafsu_", di(OG, (49.2, (10.4, 1.9, 4.0), (-.2, 2.8, 2.1), 58, 3), (50.8, (9.4, 2.1, 9.4), (-.2, 3.2, 1.5), 58, 0), (52.2, (2.2, 1.8, 13.0), (.2, 2.9, 1.5), 57, -1), (54.35, (-4.2, 1.5, 17.0), (.2, 2.7, 6.0), 58, -3)), "rawa5", tuple(OG + V(0, 0, 0)), 26, .05),
    bidik("sombong_", di(PR, (54.3, (1.7, 21.3, -2.4), (.05, 21.4, -6.7), 46, -2), (56.3, (.5, 21.2, -1.4), (0, 21.6, -6.7), 47, 0), (57.6, (1.5, 19.0, 7.0), (0, 20.6, -6), 58, 1), (59.1, (4.2, 8.5, 24), (0, 14.5, -6), 62, 1), (61.1, (5.2, 2.2, 31), (0, 13.0, -6), 63, -2)), "lembah", tuple(PR + V(0, 8, -2)), 46, .03),
    bidik("kuil5_", di(KL, (61.05, (-24, -4, 58), (0, 6, -8), 58, 5), (62.9, (-10, 8.5, 36), (0, 5.0, -8), 58, 1), (65.2, (1.0, 3.2, 12.5), (.8, 3.2, -5.5), 54, 0), (67.6, (3.0, 2.3, 7.4), (1.2, 3.2, -5.0), 52, -2)), "kuil5", tuple(BT5), 34, .05),
    bidik("batu5_", di(KL, (67.55, (2.6, 2.6, 5.8), (1.0, 3.5, -4.4), 52, -2), (69.2, (.8, 3.5, 2.6), (.5, 3.8, -4.2), 48, 0), (71.25, (-.1, 3.9, .3), (0, 3.95, -4.0), 44, 2)), "kuil5", tuple(BT5), 18, .08),
    bidik("rapat1_", busur((71.2, RP, 6, 11.0, 5.2, RP + V(0, 2.0, -1.5), 58, 3), (73.4, RP, 20, 6.8, 3.6, RP + V(-.7, 2.6, -2.6), 55, 0), (76.45, RP, 32, 5.6, 3.4, RP + V(-1.0, 2.6, -2.8), 54, -2)), "malam5", tuple(RP), 22, .06),
    bidik("rapat2_", busur((76.4, RP, 44, 7.0, 4.6, RP + V(0, 2.2, 0), 52, 3), (78.6, RP, 4, 6.6, 4.0, RP + V(0, 2.4, 0), 52, 0), (80.8, RP, -34, 6.6, 3.6, RP + V(0, 2.4, 0), 52, -3)), "malam5", tuple(RP), 16, .06),
    bidik("senyum_", di(_kursi_letak(0)[0], (80.75, (-1.3, 2.9, 3.9), (0, 3.05, 0), 44, -2), (82.0, (-.4, 3.0, 3.1), (0, 3.1, 0), 42, 0), (83.45, (.4, 3.05, 2.6), (0, 3.12, 0), 42, 2)), "malam5", tuple(RP + V(0, 0, -3)), 14, .10),
    *(bidik(f"ras{i}_", k, ("padang", "gua", "kuil5", "malam5")[i], tuple(RS[i]), 20, .06) for i, k in enumerate(_kam_ras())),
    bidik("retak_", di(KL, (87.95, (4.6, 2.0, 7.0), (.2, 4.6, -4.5), 58, 4), (89.8, (1.4, 3.0, 4.6), (0, 4.3, -4.4), 54, 0), (92.25, (-1.0, 3.8, 2.0), (0, 4.0, -4.2), 48, -3)), "api_", tuple(BT5), 20, .05, (), ((90.35, 90.7),)),
)


def _di_nib(*k):
    """Kamera yang ikut berlari bersama Nib: letak relatif terhadapnya."""
    return [(t, tuple(_nib_lari(t) * V(0, 1, 1) + PR * V(1, 0, 0) + V(*e)), tuple(_nib_lari(t) * V(0, 1, 1) + PR * V(1, 0, 0) + V(*q)), f, b) for t, e, q, f, b in di(V(0, 0, 0), *k)]


def _di_akhir(*k):
    c = lambda t: PR + V(0, 0, 112 + 5.6 * (t - 116.6))
    return [(t, tuple(c(t) + V(*e)), tuple(c(t) + V(*q)), f, b) for t, e, q, f, b in di(V(0, 0, 0), *k)]


SHOTS += (
    bidik("raung_", di(TAKHTA, (92.2, (-4.4, 3.4, -1.6), (-.5, 1.7, 5), 60, 4), (93.0, (-4.8, 4.8, -3.6), (-.3, .2, 8), 62, 1), (93.7, (-4.0, 7.4, -6.4), (.6, -1.9, 14), 64, 0), (94.65, (-1.5, 11.0, -11.0), (.3, -5.0, 18), 66, -3)), "api_", tuple(PR + V(0, 10, 12)), 50, .02),
    bidik("raung2_", di(PR, (94.6, (-8.5, 1.4, 3.4), (-3.0, 3.6, 14), 62, -5), (95.4, (-2.5, 1.5, 3.2), (-.5, 3.7, 14), 62, 0), (96.2, (3.5, 2.2, 3.4), (2.6, 3.8, 14), 62, 4)), "api_", tuple(PR + V(0, 0, 8)), 30, .04, ((94.6, 96.2),)),
    bidik("nib1_", di(PR, (96.15, (3.2, 7.6, 4.0), (1.4, 1.6, 22), 60, 3), (97.3, (.9, 6.0, 24), (.2, 1.4, 42), 58, 1), (98.6, (.3, 1.75, 41.8), (0, 1.75, 47.5), 54, 0), (100.4, (1.1, 1.35, 43.2), (0, 2.15, 47.5), 54, -2), (102.4, (2.0, 1.15, 43.6), (0, 1.95, 47.5), 52, -3)), "api_", tuple(NB), 20, .06),
    bidik("nib2_", _di_nib((102.35, (3.4, .9, -1.6), (0, 1.35, -.2), 54, 3), (104.4, (3.3, .8, 1.2), (-.4, 1.0, -.6), 55, 0), (105.7, (2.6, 1.0, 3.6), (0, 1.3, 0), 56, -1), (106.8, (2.2, 1.0, 4.4), (0, 1.25, 0), 58, 1), (108.2, (.6, 1.3, 5.4), (0, 1.6, 0), 60, 2)), "api_", tuple(NB + V(0, 0, 4)), 22, .06, ((105.8, 108.2),)),
    bidik("baris_", _di_nib((108.15, (.5, 1.2, 4.8), (0, 1.9, 0), 58, 2), (109.6, (-.9, 2.4, 6.6), (0, 1.5, -2), 62, 0), (111.7, (-2.4, 5.4, 10.5), (0, 1.9, -5), 66, -3)), "api_", tuple(PR + V(0, 0, 70)), 44, .02, ((108.2, 111.7),)),
    bidik("iri2_", di(TAKHTA, (111.65, (-3.6, 1.9, 6.4), (-.75, 2.1, 0), 52, -3), (113.0, (-2.4, 2.1, 6.2), (-.95, 2.2, 0), 53, 0), (114.3, (-1.2, 2.2, 6.0), (-.95, 2.25, 0), 53, 2)), "api_", tuple(TAKHTA), 14, .06),
    bidik("akhir5_", di(TAKHTA, (114.25, (1.6, 2.0, 4.4), (-.05, 2.35, -.7), 46, 2), (115.4, (.8, 2.2, 3.4), (-.05, 2.5, -.7), 44, 0), (116.65, (.2, 2.4, 2.7), (0, 2.6, -.7), 43, -2)), "api_", tuple(TAKHTA), 12, .09),
    bidik("akhir6_", _di_akhir((116.6, (1.8, 1.0, -4.6), (0, 1.5, 6), 58, -3), (117.8, (-.6, 2.6, -8.0), (1.2, 4.6, 14), 60, 0), (119.8, (-3.0, 7.0, -17.0), (3.6, 9.0, 24), 62, 2)), "fajar5", tuple(PR + V(0, 0, 122)), 40, .03),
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
    (2.42, "thump"), (2.57, "thump"), (2.72, "thump"), (2.87, "thump"), (3.02, "thump"), (3.17, "thump"), (3.32, "crack"), (3.32, "thump"),
    (11.7, "chime"), (11.89, "chime"), (12.08, "chime"), (12.27, "chime"), (12.46, "chime"), (12.65, "chime"), (12.84, "chime"), (14.35, "thump"),
    (14.77, "thump"), (15.19, "thump"), (15.61, "thump"), (16.03, "thump"), (16.45, "thump"), (16.87, "thump"), (18.05, "thump"), (18.83, "crack"),
    (18.83, "thump"), (19.49, "thump"), (19.82, "thump"), (20.18, "crack"), (20.18, "thump"), (21.72, "thump"), (22.42, "thump"), (23.12, "thump"),
    (24.22, "thump"), (25.02, "thump"), (25.6, "thump"), (25.92, "step"), (26.04, "step"), (26.16, "step"), (26.5, "pass"), (27.49, "crack"),
    (27.49, "thump"), (28.58, "crack"), (28.58, "thump"), (31.32, "thump"), (34.3, "chime"), (34.75, "chime"), (36.36, "chime"), (43.62, "thump"),
    (47.55, "thump"), (47.82, "thump"), (48.14, "thump"), (48.31, "thump"), (48.53, "thump"), (49.5, "chime"), (50.2, "chime"), (51.15, "chime"),
    (51.25, "chime"), (51.35, "chime"), (51.45, "chime"), (51.55, "chime"), (54.48, "thump"), (69.95, "thump"), (77.65, "chime"), (78.1, "chime"),
    (78.66, "chime"), (79.12, "chime"), (83.4, "thump"), (83.47, "pass"), (84.76, "crack"), (84.76, "thump"), (85.78, "chime"), (85.78, "thump"),
    (86.98, "thump"), (88.52, "thump"), (89.2, "thump"), (89.86, "thump"), (90.44, "crack"), (90.44, "thump"), (91.18, "crack"), (91.18, "thump"),
    (94.02, "thump"), (94.55, "thump"), (94.91, "thump"), (95.27, "thump"), (95.63, "thump"), (95.99, "thump"), (104.42, "thump"), (105.75, "pass"),
    (105.85, "step"), (106.12, "step"), (106.39, "step"), (106.66, "step"), (106.93, "step"), (107.2, "step"), (107.47, "step"), (107.74, "step"),
    (108.01, "step"), (108.28, "thump"), (108.76, "thump"), (109.24, "thump"), (109.72, "thump"), (110.2, "thump"), (110.68, "thump"), (111.16, "thump"),
    (116.72, "step"), (116.99, "step"), (117.26, "step"), (117.53, "step"), (117.8, "step"),
]


scene = Scene(length=120.0, fps=30, music=0.0, audio_start=0, shots=SHOTS, world=dunia, animate=animate, cast=tuple(K_.SPEC[k] for k in ("ren", "kaito", "guru", "lin")), shader=(Path(__file__).resolve().parent / "salju.glsl").read_text(encoding="utf-8"), cues=CUES)
