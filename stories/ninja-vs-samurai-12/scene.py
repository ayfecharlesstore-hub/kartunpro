"""The Last War Between Ninja and Samurai (Part 12): enam duel tanpa membunuh, lalu Raja Iblis bangkit. Cerita fiksi, serius.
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
PANGKAS = {"dosa12_": 3.5}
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
    m.add(p, bahan, v, np.broadcast_to(up, p.shape), p - (c if abs(c[0]) > 1000 else 0), False)   # pola tanah dihitung dari titik tempatnya, supaya tidak bergaris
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
OR, TR, HP, MT, DR, OG, PR, KL = (V(x, 0, -1000.0) for x in (6000.0, 7500.0, 4500.0, 1500.0, 3000.0, -3000.0, 10500.0, 0.0))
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


def taruh_R(m, cet, p, R, s, lanjut=None, w=0.0):
    """Banyak salinan satu bentuk dengan putaran bebas; lanjut dan w = pose berikutnya, supaya kepak dan langkah menyambung."""
    N, K = len(p), len(cet.v)
    c0 = np.array([0, 1.35, 0])
    a = cet.antara(lanjut, w, N)
    b = a[:, :, :6].copy()
    a[:, :, :3] = np.einsum("nij,nkj->nki", R, b[:, :, :3] - c0) * s[:, None, None] + (s[:, None] * c0 + p)[:, None]
    a[:, :, 3:6] = np.einsum("nij,nkj->nki", R, b[:, :, 3:6])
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
    m.add(p, bahan, v, np.broadcast_to(up, p.shape), p - (c if abs(c[0]) > 1000 else 0), False)   # pola tanah dihitung dari titik tempatnya, supaya tidak bergaris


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
    w, rig = pose(klip) if isinstance(klip, dict) else pose_susul(klip, T if t is None else t)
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
    w, rig = pose(klip) if isinstance(klip, dict) else pose_susul(klip, T if t is None else t)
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
    fz = 12 * (laju * 1.5 * T * (.92 + .16 * q[2]) + q[0])
    f, wz = np.floor(fz).astype(int) % 12, fz - np.floor(fz)
    w = (3 * q[1] * .999).astype(int)
    R = np.array([putaran(a, b, c) for a, b, c in zip(yaw, angguk, guling)])
    S = s * (.94 + .12 * q[1])
    for z in set(zip(f.tolist(), w.tolist(), (d < dekat).tolist())):
        i = (f == z[0]) & (w == z[1]) & ((d < dekat) == z[2]) & (d > sela)
        if i.any():
            taruh_R(m, _cetak_g("valkyrie", gerak, z[0], z[1], z[2]), p[i], R[i], S[i], _cetak_g("valkyrie", gerak, (z[0] + 1) % 12, z[1], z[2]), wz[i])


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
    kampung_mimpi(m)
    lembah_tidur(m)
    gurun(m)
    padang_naga(m)
    rawa_ogre(m)
    atap_menara(m)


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
    fz = 12 * (laju * T / L + .35 * q[0])
    f, wz = np.floor(fz).astype(int) % 12, fz - np.floor(fz)
    w = (3 * q[1] * .999).astype(int)
    for z in set(zip(f.tolist(), w.tolist(), (d < dekat).tolist())):
        i = (f == z[0]) & (w == z[1]) & ((d < dekat) == z[2]) & (d > sela)
        if i.any():
            _cetak_biksu(gerak, *z).taruh(m, p[i], yaw[i], s, _cetak_biksu(gerak, (z[0] + 1) % 12, z[1], z[2]), wz[i])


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


# ############################################################ Part 12: enam tempat, enam wujud asli
KM, LS, AT = V(-1500.0, 0, -2500.0), V(-3000.0, 0, -2500.0), V(-1500.0, 0, -1000.0)
SUNS.update(mimpi12=((-0.42, 0.52, 0.74), 0.55, 0.0), tidur12=((-0.40, 0.58, 0.71), 0.0, 0.55), gurun12=((0.50, 0.46, 0.73), 0.90, 0.0), naga12=((-0.46, 0.50, 0.73), 0.70, 0.0), rawa12=((0.42, 0.60, 0.68), 0.10, 0.80),
            gerhana12=((-0.44, 0.50, 0.75), 0.35, 0.45), gerhana12_=((0.44, 0.50, 0.75), 0.35, 0.45), raja12=((-0.35, 0.60, 0.72), 0.20, 0.80), depan12=((-0.40, 0.46, 0.79), 0.75, 0.10), depan12_=((0.40, 0.46, 0.79), 0.75, 0.10))


def kampung_mimpi(m):
    """Kampung Klan Matahari sebelum perang: jembatan merah, sakura, rumah, panji."""
    bidang(m, KM + V(0, -.02, 0), 330, MONS_T, 3.0)
    q = np.array([KM + V(x, .02 + .0 * x, z) for x, z in ((-4.6, 70), (4.6, 70), (4.6, -90), (-4.6, -90))])
    segi(m, q if np.cross(q[1] - q[0], q[2] - q[0])[1] > 0 else q[::-1], CAT, 16)
    jembatan_kayu(m, KM + V(0, .55, 0))
    r = np.random.default_rng(120).random((4, 60))
    for i in range(34):
        d = -1 if i % 2 else 1
        x, z = d * (9 + 34 * r[0, i]), -34 + 60 * r[1, i]
        if abs(z) < 5 and abs(x) < 20 or z > 4 and abs(x) < 13:
            continue
        sakura(m, KM + V(x, 0, z), 5.5 + 4 * r[2, i], i)
    for i, (x, z, y) in enumerate(((-19, -13, .5), (19, -15, -.5), (-31, -26, .2), (30, -30, -.3), (-24, 9, 1.1), (25, 8, -1.2))):
        rumah_kertas(m, KM + V(x, 0, z), 9, 6, 4, rot(y))
    for i in range(40):
        d = -1 if i % 2 else 1
        _batu_merah(i % 6).taruh(m, KM + V(d * (4.9 + .4 * r[3, i]), -.2, -40 + 2.6 * i), 6 * r[3, i], .7)


@lru_cache(None)
def _tumpuk_salju(j):
    return Cetakan(lambda m: (bola(m, V(0, .1, 0), V(1.5, .62 + .1 * j, 1.2), CAT, garis=.05, v=15, n=15, b=9), bola(m, V(.9, .0, .3), V(.9, .45, .8), CAT, garis=.05, v=28, n=13, b=8)))


def lembah_tidur(m):
    """Lembah bersalju ungu tempat segala sesuatu tertidur."""
    xs = np.unique(np.concatenate((np.linspace(-160, -30, 14), np.linspace(-30, 30, 31), np.linspace(30, 160, 14))))
    X_, Z_ = np.meshgrid(xs, xs)
    q = np.stack((X_, 26 * np.clip((np.hypot(X_, Z_) - 34) / 90, 0, 1) ** 1.4 * (1 + .25 * np.sin(.09 * X_) * np.cos(.08 * Z_)) + .10 * np.sin(.5 * X_ + 1) * np.cos(.45 * Z_), Z_), -1) + LS
    N = K_.normals(q)
    if N[5, 5, 1] < 0:
        q, N = q[::-1], K_.normals(q[::-1])
    m.add(q, CAT, 28, N, q)
    p, r = _lingkar(90, 15, 96, 55, ((0, .5),))
    for j in range(3):
        i = np.arange(len(p)) % 5 == j
        _tumpuk_salju(j).taruh(m, LS + p[i] + V(0, 1, 0) * (26 * np.clip((np.hypot(p[i][:, 0], p[i][:, 2]) - 34) / 90, 0, 1) ** 1.4)[:, None] * .9, 6 * r[i], .8 + 1.8 * r[i])
    for i, (q, s) in enumerate(zip(p, r)):
        if i % 5 > 2:
            y = 26 * np.clip((np.hypot(q[0], q[2]) - 34) / 90, 0, 1) ** 1.4 * .9
            pinus(m, LS + q + V(0, y - .3, 0), 4 + 5 * s, i)


def atap_menara(m):
    """Pelataran batu hitam di atas awan, di bawah gerhana."""
    putar(m, AT, [.1, 15.6, 16.4, 16.4, 15.2, 9, 5, .1], [-.02, -.02, -.2, -1.4, -2.4, -9, -26, -40], CAT, ARANG, garis=.10, n=49)
    for r0, r1, v in ((14.6, 14.1, 18), (8.2, 7.9, 18), (3.0, 2.8, 18)):
        a = np.linspace(0, 2 * pi, 61)
        q = np.array([[AT + V(r * sin(b), .015, r * cos(b)) for b in a] for r in (r1, r0)])
        m.add(q if np.cross(q[1, 0] - q[0, 0], q[0, 1] - q[0, 0])[1] > 0 else q[:, ::-1], CAT, v, np.broadcast_to(up, q.shape))
    for i in range(10):
        a = 2 * pi * (i + .5) / 10
        c = AT + 14.9 * V(sin(a), 0, cos(a))
        h = (5.5, 9.0, 3.2, 7.4)[i % 4]
        if cos(a) > .75:
            h = 1.1
        putar(m, c, [1.0, 1.0, .72, .66, .66, .9, .02], [0, .5, .7, h * .5, h - .5, h, h + .01], CAT, (29, PLUM)[i % 2], garis=.05, n=15)
        if h > 5:
            tanduk(m, c + V(0, h, 0), unit(V(-.3 * sin(a), 1, -.3 * cos(a))), V(-.6 * sin(a), 0, -.6 * cos(a)), 4.2, .7, KREM, 8, 8, .05)
    r = np.random.default_rng(66).random((4, 26))
    for j in range(26):                                                        # menara-menara runcing di lautan awan
        a, R = 2 * pi * (j + .7 * r[0, j]) / 26, 46 + 110 * r[1, j]
        h = 16 + 34 * r[2, j]
        tanduk(m, AT + V(R * sin(a), -30, R * cos(a)), unit(V(.08 * sin(3 * j), 1, 0)), V(0, 0, 0), h + 14, 4 + 4 * r[3, j], (PLUM, ARANG, 29)[j % 3], 6, 8, .16)


# ------------------------------------------------------------ wujud asli
def topeng_iri(m, c, R, s=1.0, retak_=0.0):
    """Topeng pucat tanpa mulut yang selalu tertinggal di wajah pinjaman."""
    P = lambda x, y, z: c + s * (R @ V(x, y, z))
    bola(m, P(0, 0, 0), s * V(.36, .43, .16), CAT, R, .024, KERTAS, 19, 13)
    for d in (-1, 1):
        q = [P((.055 + .19 * t) * d, .04 + .085 * t - .05 * sin(pi * t), .150 - .06 * t * t) for t in np.linspace(0, 1, 5)]
        for x, y in zip(q, q[1:]):
            m.rod(x, y, .042 * s, HITAM, 0, 6)
        m.ball(P(.14 * d, .055, .165), .036 * s, PIJAR, 5, n=8, m=6)
    if retak_ > .02:
        k = (V(.10, .42, .03), V(.02, .22, .14), V(.09, .05, .165), V(-.03, -.12, .16), V(.05, -.30, .11), V(-.02, -.42, .03))
        n = retak_ * (len(k) - 1)
        for i, (a, b) in enumerate(zip(k, k[1:])):
            u = min(1.0, n - i)
            if u > 0:
                m.rod(P(*a), P(*lerp(a, b, u)), .020 * s, HITAM, 0, 5)
                m.rod(P(*(a + V(0, 0, .012))), P(*(lerp(a, b, u) + V(0, 0, .012))), .011 * s, PIJAR, 5, 5)


def ular(m, T, jalur_, kepala, H, s=1.0, r0=.26, lidah=1.0):
    """Envy sebagai ular: jalur_ (N,3) dari ekor ke leher."""
    q = np.asarray(jalur_, float)
    n = len(q)
    for i in range(n - 1):
        u = i / (n - 1)
        r = s * r0 * (.18 + .95 * sin(pi * min(1, .12 + .80 * u)) ** .8)
        m.rod(q[i], q[i + 1], r, CAT, 38 if (i // 2) % 2 else 47, 9)
        m.rod(q[i], q[i + 1], r + .030 * s, 3, 0, 9)
        m.ball(q[i + 1], r, CAT, 38 if (i // 2) % 2 else 47, n=9, m=6)
    P = lambda x, y, z: kepala + s * (H @ V(x, y, z))
    bola(m, P(0, 0, .10), s * V(.34, .22, .46), CAT, H, .028 * s, 38, 17, 11)
    for d in (-1, 1):
        tanduk(m, P(.12 * d, -.06, .48), H @ V(.05 * d, -1, .2), V(0, 0, 0), .20 * s, .035 * s, KERTAS, 4, 6, .008)
    topeng_iri(m, P(0, .16, .26), H @ tilt(-.95), .62 * s)
    k = .5 + .5 * sin(9 * T)
    if lidah < .5:
        return
    m.rod(P(0, -.02, .50), P(0, -.05, .72 + .16 * k), .016 * s, CAT, MERAH, 5)
    for d in (-1, 1):
        m.rod(P(0, -.05, .72 + .16 * k), P(.07 * d, -.03, .84 + .16 * k), .012 * s, CAT, MERAH, 5)


def topeng_kecil(m, c, R, s=1.0, i=0, mata=1.0):
    """Satu dari seratus wajah: pucat, bermata gelap, tiap wajah punya ekspresi sendiri."""
    bola(m, c, s * V(.30, .38, .12), CAT, R, .030 * s, (47, KERTAS, 28)[i % 3], 13, 9)
    P = lambda x, y: c + s * (R @ V(x, y, .115 - .25 * (x * x + y * y)))
    k = (.10, -.10, .02, .14, -.04)[i % 5]
    for d in (-1, 1):
        bola(m, P(.115 * d, .06), s * V(.062, .040 + .03 * (i % 2), .03), HITAM, R @ roll(1.8 * k * d), 0, 0, 9, 6)
        bola(m, P(.115 * d, .055) + .02 * s * R[:, 2], s * V(.026, .026, .02) * mata, PIJAR, R, 0, 5, 7, 5)
    x = np.linspace(-1, 1, 5)
    q = [P(.11 * w, -.17 + k * (1 - w * w) * .7) + .012 * s * R[:, 2] for w in x]
    for a, b in zip(q, q[1:]):
        m.rod(a, b, .017 * s, HITAM, 0, 5)


def ular_wajah(m, T, jalur_, kepala, H, s=2.0, buka=1.0, padam=0.0, lidah=1.0):
    """Wujud asli Envy: ular dengan seratus wajah di badan dan tudungnya. padam 0..1 = wajah-wajahnya lepas dan redup."""
    q = np.asarray(jalur_, float)
    ular(m, T, q, kepala, H, s, .30, lidah)
    n = len(q)
    d = unit(np.gradient(q, axis=0))
    for i in range(3, n - 2, 2):
        u = i / (n - 1)
        r = s * .30 * (.18 + .95 * sin(pi * min(1, .12 + .80 * u)) ** .8)
        x = unit(np.cross(up + V(.001, 0, .002), d[i]))
        y = np.cross(d[i], x)
        for j, a in enumerate((-1.0, .0, 1.0)):
            N = unit(sin(a + .25 * sin(i)) * x + cos(a + .25 * sin(i)) * y)
            if np.linalg.norm(q[i] - m.eye) > 1.6 * s:
                B = np.column_stack((np.cross(d[i], N), d[i], N))
                topeng_kecil(m, q[i] + (r + .02) * N, B, s * .52 * (r / (s * .30)) * (1 - .85 * padam), i + 3 * j, 1 - padam)
    for j in range(11):                                                        # tudung kobra penuh wajah
        a = -1.9 + 3.8 * j / 10
        R_ = (1.05 - .12 * abs(a)) * buka
        N = H @ unit(V(.12 * a, -.05, 1))
        c = kepala + s * (H @ V(R_ * sin(a), .10 + R_ * cos(a) * .85, -.42 - .10 * abs(a)))
        topeng_kecil(m, c, np.column_stack((H[:, 0], H[:, 1], H[:, 2])) @ roll(-.35 * a), s * .85 * (1 - .85 * padam), j, 1 - padam)
        if j % 2 == 0:
            m.rod(kepala + s * (H @ V(0, -.1, -.35)), c - .1 * s * N, .11 * s, CAT, 38, 7)


def mulut_jalan(m, T, o, yaw, s=1.0, buka=.4, langkah=0.0, laju=1.0, lembut_=0.0, duduk=0.0, tangan=None, lirik=0.0):
    """Wujud asli Gluttony: mulut raksasa berkaki. buka 0..1, lembut_ 1 = matanya melunak."""
    Q = rot(yaw)
    f = 2 * pi * laju * T
    y0 = 1.75 - .80 * duduk + .10 * abs(sin(f)) * langkah + .035 * sin(2.3 * T)
    miring_ = roll(.07 * sin(f) * langkah)
    P = lambda x, y, z: o + s * (Q @ V(x, y, z))
    hp = V(0, y0, -.95)                                                        # engsel rahang
    A = Q @ miring_
    for sisi, sudut in ((1, -.62 * buka), (-1, .50 * buka)):
        R = A @ tilt(sudut)
        c = P(*hp) + s * (R @ V(0, 0, .95))
        r = [1.42, 1.46, 1.36, 1.10, .66, .02]
        h = [0, .22, .58, .96, 1.26, 1.36] if sisi > 0 else [0, .18, .48, .80, 1.04, 1.12]
        putar(m, c, [s * x for x in r], [s * sisi * x for x in h], CAT, KULIT_SAWO, R, 1.0, .05 * s, 29)
        a = np.linspace(0, 2 * pi, 29)
        g = np.array([[c + s * (R @ V(k * 1.40 * sin(b), .02 * sisi - .10 * sisi * (1 - k), k * 1.40 * cos(b))) for b in a] for k in (0.0, 1.0)])
        N = R @ V(0, -sisi, 0)
        m.add(g, CAT, 18, np.broadcast_to(N, g.shape))
        m.add(g[:, ::-1], CAT, 18, np.broadcast_to(N, g.shape))
        for j in range(17):                                                    # gigi di sepanjang bibir
            b = -2.35 + 4.7 * j / 16
            tanduk(m, c + s * (R @ V(1.33 * sin(b), 0, 1.33 * cos(b))), R @ V(0, -sisi, 0), V(0, 0, 0), s * (.34 + .16 * (j % 2)) * (.55 + .45 * min(1, 2.2 * buka + .3)), .105 * s, KREM, 4, 6, .016 * s)
        if sisi < 0:                                                           # lidah
            for j in range(6):
                bola(m, c + s * (R @ V(.10 * sin(2.4 * T + .6 * j), .12 + .02 * j, -.55 + .32 * j)), s * V(.40 - .02 * j, .13, .30), CAT, R, .02 * s, 44, 11, 7)
        else:
            for d in (-1, 1):                                                  # dua mata kecil di ubun-ubun
                e = c + s * (R @ V(.42 * d, .84, 1.00))
                bola(m, e, s * V(.27, .27, .20), CAT, R, .03 * s, 15, 13, 9)
                bola(m, e + s * (R @ V(.05 * lirik, -.02, .165)), s * V(.105, .13 + .02 * lembut_, .06), HITAM, R, 0, 0, 9, 7)
                m.ball(e + s * (R @ V(.04 + .05 * lirik, .05, .222)), .040 * s, PIJAR, 7, n=7, m=5)
                m.rod(e + s * (R @ V(-.27 * d, .26 - .12 * (1 - lembut_), .14)), e + s * (R @ V(.27 * d, .30 + .06 * (1 - lembut_) - .16 * lembut_, .10)), .055 * s, CAT, COKELAT, 6)
            tanduk(m, c + s * (R @ V(0, 1.24, .30)), R @ unit(V(0, 1, .25)), V(0, 0, 0), .62 * s, .12 * s, EMAS, 5, 6, .02 * s)
            m.ball(c + s * (R @ V(0, 1.30, .38)), .10 * s, PIJAR, 0, n=9, m=7)
    for d in (-1, 1):
        a = f + (d > 0) * pi
        k = V(.62 * d + .25 * d * duduk, .16 + .34 * max(0, sin(a)) * langkah, .42 * cos(a) * langkah + .55 * duduk)
        p0 = P(.60 * d, y0 - .72, 0)
        lt = P(*(.5 * (V(.60 * d, y0 - .72, 0) + k) + V(.16 * d, .10, .32)))
        for x, y, r in ((p0, lt, .27), (lt, P(*k), .22)):
            m.rod(x, y, r * s, CAT, KULIT_SAWO, 11)
            m.rod(x, y, (r + .035) * s, 3, 0, 11)
        bola(m, P(k[0], k[1], k[2] + .16), s * V(.32, .19, .44), CAT, Q, .03 * s, COKELAT, 13, 8)
        g = V(1.75 * d, y0 - .35 + .12 * sin(f + d), .55) if tangan is None else np.asarray(tangan[0 if d < 0 else 1], float)
        x = P(1.30 * d, y0 - .15, .15)
        z = P(*g)
        n_ = .5 * (x + z) + s * (Q @ V(.18 * d, -.22, -.1))
        for u, w in ((x, n_), (n_, z)):
            m.rod(u, w, .115 * s, CAT, KULIT_SAWO, 8)
            m.rod(u, w, .145 * s, 3, 0, 8)
        bola(m, z, s * V(.17, .17, .17), CAT, Q, .024 * s, KULIT_SAWO, 11, 8)
    return P


def beruang_batu(m, T, o, yaw, s=1.0, angkat=0.0, mata=.35, bara_=.6, napas_=1.0, lipat=0.0):
    """Wujud asli Sloth: beruang batu sebesar bukit yang berbaring. angkat = kepala terangkat, mata 0..1."""
    Q = rot(yaw)
    n = .5 + .5 * sin(1.15 * T)
    P = lambda x, y, z: o + s * (Q @ V(x, y, z))
    q = np.random.default_rng(12).random((4, 60))

    def batu(c, r, v, R=eye3, g=.05):
        bola(m, P(*c), s * V(*r), CAT, Q @ R, g * s, v, 11, 7)
    b = 1 + .035 * n * napas_
    batu((0, 1.65 * b, -2.4), (2.05 * b, 1.75 * b, 2.3), 45)                    # punggung, pinggul, pundak
    batu((-.7, 1.35, -4.0), (1.45, 1.35, 1.4), 27)
    batu((.8, 1.35, -3.9), (1.45, 1.35, 1.4), 45)
    batu((0, 1.75 * b, -.7), (1.75, 1.35 * b, 1.3), 27)
    for i in range(26):                                                        # bongkah di punggung dan tutup salju
        a, u = 2 * pi * q[0, i], q[1, i]
        c = V(1.95 * cos(a) * (.3 + .7 * u), 1.65 + 1.62 * np.sqrt(max(0, 1 - (.3 + .7 * u) ** 2 * .92)), -2.4 + 2.2 * sin(a) * (.3 + .7 * u))
        batu(c * V(1, b, 1), (.34 + .30 * q[2, i], .24 + .18 * q[3, i], .32 + .28 * q[2, i]), (15 if i % 3 == 0 else (45, 27, 12)[i % 3]), rot(6 * q[3, i]) @ roll(.5 * q[0, i]), .035)
    h = V(0, 1.02 + 1.25 * angkat + .05 * n, 1.15 + .15 * angkat)              # kepala
    H = Q @ tilt(.10 - .16 * angkat)
    K = lambda x, y, z: P(*h) + s * (H @ V(x, y, z))
    m.rod(P(0, 1.6, -.3), K(0, 0, -.5), .85 * s, CAT, 27, 11)
    bola(m, K(0, .10, 0), s * V(1.05, .92, 1.0), CAT, H, .05 * s, 45, 17, 11)
    bola(m, K(0, -.18, .82), s * V(.56, .42, .52), CAT, H, .04 * s, 12, 15, 10)
    bola(m, K(0, .05, 1.28), s * V(.20, .14, .14), HITAM, H, 0, 0, 11, 8)
    for d in (-1, 1):
        bola(m, K(.74 * d, .80, -.10), s * V(.32, .34, .18), CAT, H, .04 * s, 45, 13, 9)
        bola(m, K(.74 * d, .80, .03), s * V(.18, .20, .10), CAT, H, 0, LILAC, 11, 8)
        e = K(.42 * d, .22, .84)
        bola(m, e, s * V(.20, max(.022, .19 * mata), .10), PIJAR if mata > .06 else HITAM, H @ roll(-.12 * d), .02 * s, 6 if mata > .06 else 0, 13, 9)
        if mata > .25:
            bola(m, e + s * (H @ V(0, -.02, .075)), s * V(.06, .10 * mata, .05), HITAM, H, 0, 0, 9, 7)
        m.rod(K(.24 * d, .42 - .10 * (1 - mata), .90), K(.62 * d, .36 - .14 * (1 - mata), .74), .055 * s, CAT, 27, 6)
        batu((1.45 * d, .42, 1.35 - 1.5 * lipat), (.62, .44, 1.15), 27, rot(.18 * d))        # kaki depan terjulur
        batu((1.45 * d, .30, 2.35 - 1.5 * lipat), (.60, .34, .50), 45)
        for i in range(4):
            tanduk(m, P(1.45 * d + .26 * (i - 1.5), .20, 2.75 - 1.5 * lipat), Q @ V(0, -.25, 1), V(0, 0, 0), .34 * s, .09 * s, KREM, 4, 6, .014 * s)
        batu((1.75 * d, .62, -3.2), (.80, .66, 1.15), 27)
        batu((1.85 * d, .28, -2.2), (.55, .30, .75), 45)
    tanduk(m, K(0, .92, .30), H @ unit(V(0, 1, .2)), V(0, 0, 0), .55 * s, .12 * s, LILAC, 5, 6, .02 * s)
    for z in (((-.9, 2.75, -1.0), (-.5, 2.95, -1.9), (-1.1, 2.9, -2.7)), ((.7, 2.9, -.9), (1.0, 2.85, -1.8), (.6, 3.1, -2.6)), ((1.7, 1.7, -1.0), (1.95, 1.3, -1.8), (1.8, .9, -1.2)), ((-1.75, 1.7, -.9), (-1.98, 1.4, -1.7), (-1.85, .9, -1.3))):
        for x, y in zip(z, z[1:]):                                             # retakan menyala lembayung
            m.rod(P(*(V(*x) * V(1.02, b, 1))), P(*(V(*y) * V(1.02, b, 1))), .045 * s * (.7 + .3 * n), PIJAR, 6, 5) if bara_ > .1 else None
    return P(*h), H


def laba_mimpi(m, T, o, yaw, s=1.0, angkat=0.0, laju=0.0, ringkuk=0.0, nyala_=1.0, tinggi=1.55, amp=1.0):
    """Wujud asli Lust: laba-laba penenun mimpi. angkat = kaki depan terangkat, ringkuk 1 = meringkuk."""
    Q = rot(yaw)
    y0 = tinggi * (1 - .55 * ringkuk) + .05 * sin(2.1 * T)
    P = lambda x, y, z: o + s * (Q @ V(x, y, z))
    bola(m, P(0, y0 + .45, -1.75), s * V(1.25, 1.10, 1.50), CAT, Q @ tilt(-.25), .05 * s, PLUM, 23, 15)
    for i in range(4):                                                         # hati menyala di punggung
        for d in (-1, 1):
            z = -.95 - .42 * i
            a = P(0, y0 + 1.50 - .05 * (i - 1.2) ** 2, z)
            m.rod(a, P(.52 * d * (1 - .12 * i), y0 + 1.38 - .10 * i, z + .32), .045 * s, PIJAR, 1, 6)
    bola(m, P(0, y0 + 1.50, -1.65), s * V(.24, .10, .34), PIJAR, Q, .02 * s, 1, 11, 7)
    bola(m, P(0, y0 + .10, .05), s * V(.72, .62, .80), CAT, Q, .04 * s, MAWAR, 19, 12)
    h = V(0, y0 + .52, .72)
    H = Q @ tilt(.10 + .35 * ringkuk)
    K = lambda x, y, z: P(*h) + s * (H @ V(x, y, z))
    bola(m, K(0, .12, 0), s * V(.52, .56, .48), CAT, H, .034 * s, KULIT_PERSIK, 19, 13)
    for d in (-1, 1):
        for j, (x, y, r) in enumerate(((.19, .12, .105), (.33, .32, .060), (.12, .38, .050))):
            e = K(x * d, y, np.sqrt(max(.01, 1 - (x / .52) ** 2 - ((y - .12) / .56) ** 2)) * .48)
            m.ball(e, 1.35 * r * s, HITAM, 0, n=9, m=7)
            m.ball(e + .5 * r * s * H[:, 2], r * s * (.55 + .45 * nyala_), PIJAR, 1, n=9, m=7)
            m.ball(e + 1.35 * r * s * H[:, 2], .35 * r * s, PIJAR, 7, n=7, m=5)
        tanduk(m, K(.12 * d, -.22, .42), H @ unit(V(-.2 * d, -1, .4)), H @ V(0, 0, -.5), .30 * s, .06 * s, KREM, 5, 6, .012 * s)
        q = [K(.46 * d + .05 * d * sin(3 * t + T), .20 - .95 * t, -.12 - .18 * t) for t in np.linspace(0, 1, 6)]
        for i, (x, y) in enumerate(zip(q, q[1:])):
            m.rod(x, y, (.15 - .018 * i) * s, CAT, PLUM, 8)
    bola(m, K(0, .34, -.12), s * V(.57, .45, .47), CAT, H, .034 * s, PLUM, 17, 11)
    for i in range(7):
        a = -1.1 + 2.2 * i / 6
        tanduk(m, K(.42 * sin(a), .66, .28 * cos(a) - .05), H @ unit(V(.4 * sin(a), 1, .15)), V(0, 0, 0), s * (.24 + .22 * cos(a) ** 2), .05 * s, 41 if i == 3 else 43, 5, 6, .010 * s)
    f = 2 * pi * laju * T
    for d in (-1, 1):
        for i in range(4):
            th = (.62, 1.18, 1.86, 2.52)[i]
            fs = f + pi * ((i + (d > 0)) % 2)
            g = V(d * 2.55 * sin(th), amp * max(0, .55 * sin(fs)) * (laju > 0), 2.45 * cos(th) + amp * .55 * cos(fs) * (laju > 0))
            if i == 0 and angkat > 0:
                g = lerp(g, V(d * (1.05 + .15 * sin(3 * T + d)), 3.2 + .25 * sin(2.3 * T + 2 * d), 2.3), angkat)
            g = lerp(g, V(d * .75 * sin(th), .10, .75 * cos(th) - .2), ringkuk)
            a = V(.42 * d, y0 + .02, .30 * cos(th))
            k = .5 * (a + g) + V(.45 * d * sin(th), 1.35 * (1 - .4 * ringkuk) + .25 * (i == 0) * angkat, .30 * cos(th))
            for x, y, r in ((a, k, .135), (k, lerp(k, g, .62), .105), (lerp(k, g, .62), g, .066)):
                m.rod(P(*x), P(*y), r * s, CAT, PLUM, 9)
                m.rod(P(*x), P(*y), (r + .032) * s, 3, 0, 9)
            m.ball(P(*k), .165 * s, CAT, MAWAR, n=9, m=7)
            m.ball(P(*lerp(k, g, .62)), .10 * s, PIJAR, 1, n=8, m=6)
    return P


SAYAP_H = (ARANG, PLUM, 18)


def malaikat(m, T, o, yaw, v, s=1.0, buka=1.0, kepak=None, r=None, pedang=1.0, ch=1.0, sayap=1.0, rig=None, angguk=0.0):
    """Wujud asli Pride: malaikat hitam bersayap enam. buka 0..1 = sayap terentang."""
    kb = .22 * sin(2.6 * T) if kepak is None else kepak
    Q = rot(yaw) @ tilt(angguk)
    S = TINGGI[0] * s
    c = V(0, 1.35, 0)
    if sayap > .02:
        for d in (-1, 1):
            for i, (y, a, L) in enumerate(((1.98, .62, 3.5), (1.70, .12, 3.1), (1.42, -.42, 2.6))):
                p = np.asarray(o, float) + S * (Q @ (V(.16 * d, y, -.30) - c) + c)
                g = lerp(-1.15 + .1 * i, a, buka) + kb * (1 - .2 * i) * buka + .05 * sin(1.7 * T + i)
                sayap_lepas(m, p, Q @ rot(.42 * d * (1 - .5 * buka)), d, L * S * sayap * (.62 + .38 * buka), g, ch * (.5 + .5 * buka), 11, SAYAP_H, 2)
    rr = dict(malaikat=1, mata=.75, marah=.75, senyum=.05)
    rr.update(r or {})
    if rig is not None:
        rr["_rig"] = rig
    x = sosok(m, T, "dosa0", o, yaw, v, S, angguk, 0, 0, rr)
    if pedang > .5:
        a, D = x[1], unit(x[2])
        _bilah_(m, a, D, 2.5 * s, .055 * s, ARANG, 2, .018)
        m.rod(a + .1 * s * D, a + 2.45 * s * D, .018 * s, PIJAR, 2, 5)
        bola(m, a - .40 * s * D, V(.085, .085, .085) * s, CAT, eye3, .012, 18, 9, 7)
    return x


# ############################################################ alat dari Part 11
RK = V(0, 0, -8.0)                                                             # tempat para pahlawan terkepung


def _lingkaran(m, T, R, n=44, baris=7, gerak="jalan", dekat=8.0, nama=None, benih=0):
    """Monster mengepung dari segala arah."""
    for k in range(baris):
        N = int(n * (R + 2.5 * k) / 14)
        r = np.random.default_rng(benih + 200 + k).random((2, N))
        a = 2 * pi * (np.arange(N) + .7 * r[0]) / N
        q = RK + (R + 2.6 * k + .8 * r[1])[:, None] * np.stack((np.sin(a), 0 * a, np.cos(a)), 1)
        ok = lapang(nama, q, 2.0, 0.0, 6.0) if nama else np.ones(N, bool)
        gerombolan11(m, q[ok], a[ok] + pi, gerak, T, 30 + k + benih, dekat, 2.2, (5, 3, .8, .5, 2))


def lubang11(m, T, k, geser=0.0):
    """Celah gelap bergerigi di badan segel."""
    n = 26
    a = np.linspace(0, 2 * pi, n)
    r = (1 + .16 * np.sin(7 * a) + .10 * np.sin(13 * a + 1))[:, None]
    for w, z, bh, v in ((1.14, .16, PIJAR, 2), (1.0, .20, PIJAR, 9)):
        q = C_MATA + V(0, geser, 0) + k * w * r * np.stack((1.55 * np.cos(a), 1.35 * np.sin(a), 0 * a), 1) + V(0, 0, z)
        g = np.array([np.broadcast_to(C_MATA + V(0, geser, z), q.shape), q])
        m.add(g[::-1], bh, v, np.broadcast_to(V(0, 0, 1), g.shape), g, False)
        m.add(g, bh, v, np.broadcast_to(V(0, 0, 1), g.shape), g, False)


def _bilah_tegak(w):
    """Pedang siaga tegak di samping badan."""
    w[15:18], w[18:21] = w[0:3] + V(.66, .30, .40), unit(V(.34, 1, .16))
    return w


RJ = V(0, 8, -128)
S_J = 27.0
_VJ = pose_raja((0, 1.25, 0), .02, 0, 0, (-1.15, 1.55, .35), (1.15, 1.55, .35)) if "BR" in globals() else _ubah("tegak", kiri=(-1.05, 1.15, .35), kanan=(1.05, 1.15, .35))


WARNA_D = {0: 7, 2: 3, 3: 5, 4: 1, 5: 0, 6: 6}                                 # warna cahaya tiap dosa
X_D = {0: X.EMAS_, 2: X.EMAS_, 3: X.HIJAU_, 4: X.UNGU_, 5: X.API_, 6: X.UNGU_}
PEM = (("ren", -.95), ("kaito", .95), ("lin", -2.75), ("bruna", 2.75), ("raiga", -4.6), ("sigrid", 4.6))
ZP, ZD = -4.0, -13.2                                                           # baris pahlawan dan baris dosa


def senja12(m, T, pusat=(0, 0, -8), cahaya=.03, badai=.8):
    langit11(m, T, pusat, cahaya, 0, badai)


def kepung(m, T, nama, R=12.5, baris=5, gerak="siaga", n=40, dekat=8.0):
    """Lingkaran monster yang menonton."""
    _lingkaran(m, T, R, n, baris, gerak, dekat, nama, 3)


def pemimpin(m, T, r=None, klip="Idle_Loop", z=ZP, yaw=pi, siapa=None, k=1.0, v=None, y=0.0, sela=1.6):
    """Enam pemimpin berjajar menghadap para dosa."""
    for i, (n, x) in enumerate(PEM):
        if siapa and n not in siapa:
            continue
        o = V(k * x, y, z + .16 * abs(x))
        rr = dict(dict(marah=.5, mata=1.0, senyum=-.15), **((r(n) if callable(r) else r) or {}))
        if n == "raiga":
            hewan(m, T, n, o, yaw, klip if klip != "Idle_Loop" else "Sword_Idle", T + .3 * i, dict(rr, listrik=.7), v=v(n) if v else None, sela=sela)
        elif n == "sigrid":
            w, rig = pose_susul(klip, T + .3 * i)
            w = w.copy()
            if klip in ("Idle_Loop", "Walk_Loop"):
                w[12:15] = w[0:3] + V(-.50, .30, .50)
                w[15:18], w[18:21] = w[0:3] + V(.62, -.10, .30), unit(V(.34, -.72, .55))
            if v and v(n):
                w = v(n)(w)
            if np.linalg.norm(o + V(0, 1.6, 0) - m.eye) > sela:
                sigrid(m, T, o, yaw, w, 0, 0, 1.0, dict(rr, sayap=.75, kepak=-.45 + .06 * sin(1.8 * T), perisai=1.0, cahaya=.3), rig)
        else:
            f = {"lin": _tegak_lin, "ren": _pedang_turun, "kaito": _pedang_turun}.get(n)
            orang(m, T, n, o, yaw, klip, T + .37 * i, rr, {"bruna": 1.0, "ren": 1.0, "kaito": 1.0, "lin": 1.0}[n], None, (v(n) if v else None) or (f if klip in ("Idle_Loop", "Walk_Loop") else None), sela)


DOSA6 = ((0, 0.0), (4, 1.95), (3, -1.95), (2, 3.8), (5, -4.0), (6, 5.5))


def enam_dosa(m, T, z=ZD, r=None, jalan=False, siapa=None, s=1.0, k=1.0):
    for i, (j, x) in enumerate(DOSA6):
        if siapa and j not in siapa:
            continue
        o = V(k * x, 0, z - .22 * abs(x))
        rr = dict(dict(mata=.9, marah=.6), **((r(j) if callable(r) else r) or {}))
        if j == 3:
            rr["lepas"] = 1
        if j == 0:
            w, rig = pose_susul("Idle_FoldArms_Loop" if False else "Idle_Loop", .8 * T)
            pride(m, T, o, 0, w, dict(senyum=.4, marah=.45, mata=.75) | {a: b for a, b in rr.items() if a in ("buka", "tunduk")}, 1.0, s, rig)
        elif j == 6:
            dosa5(m, T, j, o, 0, s, dict(mata=.3))
        else:
            w, rig = pose_susul("Idle_Loop", .85 * T + .4 * i)
            sosok(m, T, f"dosa{j}", o, 0, w, TINGGI[j] * s, 0, 0, 0, dict(rr, _rig=rig))


# ############################################################ adegan 1: satu aturan
def cuplikan12_(m, T):
    """Layar cuplikan; gambarnya diganti potongan video Part 11 saat render."""
    suasana(m, T, GL10, 0.0, 0.0)
    q = roundmesh(25, 13)
    m.add(m.eye + 30 * q, PIJAR, 9, -q, q)


def dosa12_(m, T):
    """Enam dosa."""
    senja12(m, T)
    enam_dosa(m, T)
    kepung(m, T, "dosa12_", 15, 3)
    r = np.random.default_rng(3).random((2, 9))
    for i in range(9):
        asap(m, V(-9 + 2.2 * i, 0, ZD - 4 - 2 * r[0, i]) + np.array([V(1.0 * sin(k + i + .5 * T), .5 + 1.2 * k, .8 * cos(2 * k + i)) for k in range(3)]), np.array([1.5, 1.4, 1.0]), .34, 1, i)


def pemimpin12_(m, T):
    """Enam pemimpin."""
    senja12(m, T, (0, 0, -4), .03, .3)
    pemimpin(m, T, dict(marah=.6))
    kepung(m, T, "pemimpin12_", 15, 3)
    orang(m, T, "sorrel", V(-1.9, 0, ZP + 2.6), pi, "Idle_Loop", T, dict(marah=.4), 1.0)
    orang(m, T, "nib", V(1.9, 0, ZP + 2.4), pi, "Idle_Loop", T, dict(mata=1.2))


def aturan12_(m, T):
    """Dan satu aturan."""
    senja12(m, T, (0, 0, -8), .03, .6)
    pemimpin(m, T)
    enam_dosa(m, T)
    kepung(m, T, "aturan12_", 14.5, 6, "siaga", 44)


def _balik_pedang(a, b, T):
    """Bilah diputar: sisi tajam menjauh dari lawan, lalu turun ke samping."""
    k = ease(a, b, T)

    def v(w):
        w = w.copy()
        w[15:18] = lerp(w[0:3] + V(.66, .16, .56), w[0:3] + V(.64, -.06, .46), k) + .06 * sin(pi * k) * V(1, .4, .2)
        w[18:21] = unit(lerp(V(.42, -.12, .90), V(.34, -.72, .55), k))
        return w
    return v


def balik12_(m, T):
    """Jangan bunuh siapa pun."""
    senja12(m, T, (0, 0, -4), .03, .35)
    f = {"ren": _balik_pedang(5.35, 6.25, T), "kaito": _balik_pedang(5.55, 6.45, T), "sigrid": _balik_pedang(5.75, 6.65, T)}
    pemimpin(m, T, dict(marah=.35), v=lambda n: f.get(n))
    kepung(m, T, "balik12_", 15, 3)


def ren12_(m, T):
    """Membenci mereka membuat mereka makin kuat. Jadi kita lakukan kebalikannya."""
    senja12(m, T, (0, 0, -4), .03, .25)
    b = bicara(T)
    k = ease(9.45, 9.9, T)
    n = denyut(10.4, 11.3, T)
    pemimpin(m, T, lambda n_: dict(marah=.30 * (1 - k), mata=1.0, senyum=-.1 + .35 * k, buka=.9 * b, toleh=.30 * sin(1.3 * (T - 7)) * (1 - k), tunduk=-.02) if n_ == "ren" else dict(marah=.3, toleh=(-.5 if n_ in ("kaito", "bruna", "sigrid") else .5) * (1 - .6 * k), tunduk=.16 * n, senyum=.15 * k))
    kepung(m, T, "ren12_", 15, 3)


TPC = 12.62                                                                    # mahkota mereka menyala


def pecah12_(m, T):
    """Lalu para dosa memperlihatkan wujud asli mereka."""
    t = T - TPC
    u = ease(TPC, TPC + .5, T)
    senja12(m, T, (0, 0, ZD), .03 + .12 * denyut(TPC - .03, TPC + .6, T) + .04 * u, .8 + .2 * u)
    h = 1.6 * ease(TPC + .1, 14.4, T)
    for i, (j, x) in enumerate(DOSA6):                                         # tiang cahaya menyelubungi tiap dosa
        o = V(x, h * (.7 + .3 * sin(i)), ZD - .22 * abs(x))
        k = ease(TPC + .07 * i, TPC + .07 * i + .45, T)
        if k < .97:
            w, rig = pose_susul("Idle_Loop", T + i)
            v = napas(lerp(SIKAP["tegak"], _ubah("tegak", condong=(-.22, 0), kiri=(-1.0, 1.9, .2), kanan=(1.0, 1.9, .2)), ease(TPC - .5, TPC + .1, T)), T, .8, i)
            sosok(m, T, f"dosa{j}", o, 0, v, TINGGI[j] * (1 - .25 * k), 0, 0, 0, dict(mata=1.2, marah=.9, buka=.6 * ease(TPC - .3, TPC, T), **(dict(lepas=1) if j == 3 else {})))
        if k > .02:
            r = (.28 + .95 * k + .10 * sin(11 * T + i)) * (1 + .2 * (j in (5, 2)))
            q = V(x, -1, ZD - .22 * abs(x))
            m.rod(q, q + V(0, 60 * k + 2, 0), r, PIJAR, WARNA_D[j], 15)
            m.rod(q, q + V(0, 60 * k + 2, 0), .45 * r, PIJAR, 7, 11)
            for z in range(3):
                y = ((1.1 * T + z / 3 + .13 * i) % 1)
                cincin(m, q + V(0, 1 + 9 * y * k, 0), r * (1.5 + .9 * y), .07 * sin(pi * y) * k + .002, eye3, WARNA_D[j], 25)
    kepung(m, T, "pecah12_", 16, 3)
    for n, x in (("ren", -.95), ("kaito", .95)):
        orang(m, T, n, V(x, 0, ZP), pi, "Sword_Idle", T, dict(marah=.6), 1.0, None, _bilah_tegak, 1.6)


@di_efek
def e_pecah12_(T, eye):
    c = V(0, .06, ZD)
    d = X.dinding_kejut(c, T - TPC, X.UNGU_, 13, 3.4, 1.0) + X.tanah_retak(c, T - TPC, X.API_, 6, 4, 5)
    for i, (j, x) in enumerate(DOSA6):
        q = V(x, 2.6, ZD + .6)
        d += X.tersedot(q, T, 3.0, X_D[j], 26, 1.4, kuat=denyut(TPC - .7, TPC + .1, T), benih=i) if TPC - .7 < T < TPC + .1 else []
        d += X.cincin_suar(q, T - TPC - .07 * i, 4, X_D[j], .7, .05)
    return d


# ############################################################ adegan 2: enam wujud asli
def _muncul(m, T, c, t0, w, n=9, s=2.2):
    """Asap berwarna yang tersibak saat wujud asli keluar."""
    r = np.random.default_rng(int(10 * t0)).random((3, n))
    u = np.clip((T - t0) / 1.5, 0, 1)
    for i in range(n):
        a = 2 * pi * i / n
        g = s * (1 - .85 * u) * (.7 + .5 * r[0, i])
        q = c + (1.6 + 4.5 * u) * V(sin(a), .12 + .35 * r[1, i], cos(a))
        if g > .1 and np.linalg.norm(q - m.eye) > 2.6 + g:
            asap(m, q + np.array([V(.5 * g * sin(k + i), .5 * g * k, .4 * g * cos(k)) for k in range(3)]), np.array([.9, .8, .6]) * g, .16 + .7 * u, w, i)


def _kecil(m, T, z=3.0, siapa=("ren", "kaito", "bruna"), xs=(-1.2, .2, 1.6)):
    """Para pahlawan tampak kecil di depan wujud raksasa."""
    for n, x in zip(siapa, xs):
        orang(m, T, n, V(x, 0, z), pi, "Sword_Idle", T + x, dict(marah=.5, mata=1.2, tunduk=-.2), 1.0, None, _bilah_tegak if n != "bruna" else None, 1.5)


def naga12_(m, T):
    """Naga emas."""
    senja12(m, T, (0, 4, -14), .03 + .05 * denyut(15.2, 15.9, T), .9)
    u = ease(14.4, 15.4, T)
    k = ease(15.0, 15.35, T) * (1 - ease(16.1, 16.6, T))
    naga_liar(m, T, V(-.6, lerp(2.6, 4.4, u) + .4 * sin(3.4 * T), -15), rot(.42 - .22 * u) @ tilt(.10 - .06 * u), 2.5, (EMAS, KUNING), .20 + .62 * sin(5.0 * T), 0, .25 + .75 * k, .15, 1.05)
    _muncul(m, T, V(0, 0, -15), 14.4, 2, 11, 2.6)
    r = np.random.default_rng(4).random((4, 46))                               # koin emas berhamburan
    for i in range(46):
        t = T - 14.35 - .5 * r[3, i]
        if 0 < t < 1.8:
            a = 6.28 * r[0, i]
            p = V(0, 4, -15) + V((5 + 4 * r[1, i]) * t * sin(a), 7 * t - 5.5 * t * t, (5 + 4 * r[1, i]) * t * cos(a))
            if p[1] > .1 and np.linalg.norm(p - m.eye) > 2:
                bola(m, p, V(.20, .20, .05), CAT, rot(5 * T + i) @ tilt(4 * T + 2 * i), .02, KUNING, 11, 6)
    _kecil(m, T, -7.4, ("bruna",), (1.7,))
    kepung(m, T, "naga12_", 17, 3, "sorak")


def _lekuk(T, c, naik=1.0, s=1.0, n=40, ayun=1.0):
    """Tubuh ular dari ekor ke leher: melingkar di tanah lalu menegak."""
    u = np.linspace(0, 1, n)
    a = 7.5 * u + .5 * T
    r = s * (3.2 - 2.4 * u)
    k = np.clip((u - .55) / .45, 0, 1)
    x = r * np.sin(a) * (1 - k) + s * .9 * k * ayun * np.sin(1.4 * T + 2.6 * k)
    z = r * np.cos(a) * (1 - k) + s * 1.3 * k
    y = s * (.55 + .25 * u) + s * 5.4 * naik * k ** 1.25
    q = c + np.stack((x, y, z), 1)
    d = unit(q[-1] - q[-4])
    return q, d


def ular12_(m, T):
    """Ular berwajah seratus."""
    senja12(m, T, (0, 4, -13), .03, .9)
    u = ease(16.1, 17.3, T)
    q, d = _lekuk(T, V(0, 0, -14.5), .25 + .75 * u, 1.35)
    H = rot(.20 * sin(1.3 * T)) @ tilt(.10 + .12 * sin(1.7 * T))
    ular_wajah(m, T, q, q[-1] + V(0, .35, .75), H, 2.5, .35 + .65 * ease(16.7, 17.5, T))
    _muncul(m, T, V(0, 0, -14.5), 16.1, 5, 11, 2.6)
    hewan(m, T, "raiga", V(-1.9, 0, -7.6), pi, "Sword_Idle", T, dict(marah=.9, listrik=1.0), sela=1.4)
    kepung(m, T, "ular12_", 17, 3)


def mulut12_(m, T):
    """Mulut yang berjalan."""
    senja12(m, T, (0, 3, -12), .03 + .05 * denyut(19.8, 20.6, T), .9)
    z = -17.0 + 2.6 * np.clip(T - 18.7, 0, 3)
    k = .35 + .60 * ease(19.6, 20.1, T) * (1 - .35 * ease(20.6, 21, T))
    mulut_jalan(m, T, V(.2 * sin(2 * T), 0, z), .10 * sin(2.2 * T), 2.5, k, 1.0, 1.05, lirik=.6 * sin(2 * T))
    _muncul(m, T, V(0, 0, -17), 18.7, 1, 9, 2.2)
    orang(m, T, "lin", V(1.8, 0, -6.8), pi, "Sword_Idle", T, dict(marah=.5), 1.0, None, _tegak_lin, 1.4)
    kepung(m, T, "mulut12_", 17, 3)


def beruang12_(m, T):
    """Beruang dari batu."""
    senja12(m, T, (0, 3, -14), .03, .9)
    k = ease(21.1, 22.2, T)
    beruang_batu(m, T, V(0, -4.5 * (1 - ease(20.9, 21.9, T)), -15.5), .22 - .1 * k, 2.15, .15 + .55 * k, .10 + .45 * k)
    _muncul(m, T, V(0, 0, -14.5), 20.9, 0, 11, 2.6)
    orang(m, T, "kaito", V(-2.0, 0, -6.8), pi, "Sword_Idle", T, dict(marah=.5), 1.0, None, _bilah_tegak, 1.4)
    kepung(m, T, "beruang12_", 17, 3)


def benang(m, a, b, r=.018, lendut=.3, v=7, n=10):
    p = [lerp(a, b, u) - V(0, lendut * 4 * u * (1 - u), 0) for u in np.linspace(0, 1, n)]
    for x, y in zip(p, p[1:]):
        if min(np.linalg.norm(x - m.eye), np.linalg.norm(y - m.eye)) > 1.0:
            m.rod(x, y, r, PIJAR, v, 4)


def jaring(m, c, R, r=5.0, lebar=.03, v=7, T=0.0, buka=1.0, jari_=12, lapis=6):
    """Jaring laba-laba di bidang R."""
    P = lambda a, q: c + R @ V(q * sin(a) * buka, q * cos(a) * buka, .12 * sin(2 * a + 1.3 * T) * q / r)
    for i in range(jari_):
        a = 2 * pi * i / jari_
        m.rod(P(a, 0), P(a, r), lebar, PIJAR, v, 4)
        for j in range(1, lapis + 1):
            q = r * j / (lapis + .4)
            b = a + 2 * pi / jari_
            t = .5 * (a + b)
            k = P(t, q * .93)
            m.rod(P(a, q), k, lebar * .8, PIJAR, v, 4)
            m.rod(k, P(b, q), lebar * .8, PIJAR, v, 4)


def laba12_(m, T):
    """Laba-laba penenun mimpi."""
    senja12(m, T, (0, 4, -13), .03, .9)
    u = ease(22.6, 23.7, T)
    jaring(m, V(0, 6.2, -18), rot(.1), 8.5 * ease(22.6, 23.4, T), .045, 1, T)
    laba_mimpi(m, T, V(0, 3.2 * (1 - u), -14.5), .22 * sin(1.3 * T), 2.1, .5 + .5 * sin(2.4 * T) ** 2, .35, amp=1 - u)
    for d in (-1, 1):
        benang(m, V(3.4 * d, 14, -16), V(1.4 * d, 5.6 + 3.2 * (1 - u), -14.8), .03, -.1, 1)
    r = np.random.default_rng(6).random((4, 9))
    for i in range(9):                                                         # gelembung mimpi
        p = V(-6 + 12 * r[0, i], 2 + 5 * r[1, i] + .5 * sin(1.2 * T + i), -12 + 3 * r[2, i])
        m.ball(p, .20 + .22 * r[3, i], PIJAR, 1, n=13, m=9)
        m.ball(p, .12 + .13 * r[3, i], PIJAR, 7, n=9, m=6)
    _muncul(m, T, V(0, 0, -14.5), 22.6, 0, 9, 2.2)
    _kecil(m, T, -7.0, ("ren",), (1.8,))
    kepung(m, T, "laba12_", 17, 3)


TSY = 27.05                                                                    # keenam sayapnya terbentang


def malaikat12_(m, T):
    """Dan Pride: malaikat hitam bersayap enam."""
    k = ease(TSY - .05, TSY + .55, T)
    senja12(m, T, (0, 5, -13), .03 + .09 * denyut(TSY, TSY + .8, T), 1.0)
    o = V(0, 1.0 + 1.6 * ease(25.2, 27.6, T) + .15 * sin(1.6 * T), -12.0)
    a = ease(TSY - .35, TSY + .2, T)
    v = napas(lerp(_ubah("tegak", condong=(.10, 0), kiri=(-.30, 1.35, .45), kanan=(.34, 1.25, .45), arah=(.15, -1, .15)), _ubah("tegak", condong=(-.10, 0), kiri=(-1.15, 1.45, .20), kanan=(1.0, 1.30, .30), arah=(.45, -.80, .35)), a), T, .7)
    malaikat(m, T, o, 0, v, 1.35, .02 + .98 * k, -.30 * denyut(TSY - .5, TSY, T) + .14 * sin(2.2 * T) * k, dict(mata=.35 + .75 * a, tunduk=.32 * (1 - a) + .06, senyum=.1), 1.0, .6 + k, ease(25.3, 26.0, T))
    _bulu_hitam(m, T, V(0, 3, -10), 7, 34, 11, 8)
    _muncul(m, T, V(0, 0, -12.6), 25.0, 1, 9, 1.7)
    if T > 26.5:                                                               # Sigrid melayang masuk dari kanan, sudah di luar gambar saat mulai digambar
        u = ease(26.75, 28.0, T)
        sigrid(m, T, V(lerp(9.0, 2.1, u), 1.3 * (1 - u), -7.4), pi - .35 * (1 - u), napas(_ubah("tegak", kiri=(-.5, 1.4, .5), kanan=(.6, 1.05, .3), arah=(.34, -.72, .55)), T), 0, 0, 1.0, dict(sayap=.7, kepak=-.5 + .35 * (1 - u) * sin(9 * T), marah=.6, perisai=1.0, tunduk=-.2))
    kepung(m, T, "malaikat12_", 17, 3)


def _bulu_hitam(m, T, c, r=6.0, n=26, h=10.0, benih=7):
    q = np.random.default_rng(benih).random((5, n))
    for i in range(n):
        z = (.10 * T * (.7 + .6 * q[3, i]) + q[0, i]) % 1
        a = 2 * pi * q[1, i]
        R = r * np.sqrt(q[2, i])
        p = c + V(R * sin(a) + .5 * sin(2.1 * T + i), h * (.5 - z), R * cos(a))
        L = .55 * min(1, 6 * z) * min(1, 6 * (1 - z))
        if np.linalg.norm(p - m.eye) > 1.6:
            _bulu(m, p, unit(V(sin(1.7 * T + i), .3 * sin(2.3 * T + 2 * i), cos(1.7 * T + i))), L, .13 * L, (ARANG, PLUM)[i % 2], .008)


@di_efek
def e_malaikat12_(T, eye):
    c = V(0, 4.4, -12.4)
    return X.cincin_suar(c, T - TSY, 12, X.API_, .9, .05) + X.dinding_kejut(V(0, .06, -12), T - TSY, X.API_, 13, 3.0, .9)


# ---- enam pintu hitam memisahkan mereka
X6 = (-4.6, -2.75, -.95, .95, 2.75, 4.6)
ZPI = -18.0
TLR = 30.15


def pintu12_(m, T):
    """Enam pintu terbuka. Mereka berlari masuk."""
    senja12(m, T, (0, 3, -15), .03, 1.0)
    for i, x in enumerate(X6):
        u = ease(29.45 + .06 * i, 30.0 + .06 * i, T)
        pintu_hitam(m, T, V(1.62 * x, 0, ZPI - .25 * abs(x)), u, u, .66)
    z = ZP - 1.0 - 10.5 * max(0, T - TLR) - 1.8 * ease(29.6, TLR, T)
    n6 = {n: x for n, x in PEM}
    lr = ease(29.55, 29.9, T)
    for n, x in PEM:
        zo = ZPI - .25 * abs(x)
        zz = z + .16 * abs(x)
        if zz < zo + .25:
            continue
        o = V(lerp(x, 1.62 * x, ease(29.6, 31.0, T)), 0, zz)
        kj = campur(cuplik("Sword_Idle", T), cuplik("Sprint_Loop", 1.05 * T + .13 * x), lr)
        if n == "raiga":
            hewan(m, T, n, o, pi, kj, None, dict(marah=.9, buka=.6, listrik=1.2), sela=1.4, bungkuk=.2 * lr)
        elif n == "sigrid":
            w, rig = pose(kj)
            sigrid(m, T, o, pi, w, 0, 0, 1.0, dict(sayap=.8, kepak=-.3 + .3 * sin(9 * T), marah=.8, buka=.5, perisai=1.0), rig)
        else:
            orang(m, T, n, o, pi, kj, None, dict(marah=.8, buka=.6), {"bruna": 1.0, "ren": 1.0, "kaito": 1.0, "lin": 1.0}[n], None, None, 1.4)
    kepung(m, T, "pintu12_", 19, 3, "sorak")


@di_efek
def e_pintu12_(T, eye):
    d = []
    for i, x in enumerate(X6):
        c = V(1.62 * x, .05, ZPI - .25 * abs(x))
        d += X.dinding_kejut(c, T - 29.5 - .06 * i, X.UNGU_, 3.2, 1.0, .6, i)
        n, xp = [(n, q) for n, q in PEM if abs(q - x) < .1][0]
        tm = TLR + (ZP - 1.0 - 1.8 + .16 * abs(xp) - (ZPI - .25 * abs(xp))) / 10.5
        d += X.cincin_suar(c + V(0, 1.8, .3), T - tm, 2.4, X.UNGU_, .5, .06)
    return d


# ############################################################ adegan 3: Ren dan laba-laba mimpi
RM = KM + V(0, 0, 9.6)                                                         # Ren di jalan air dekat jembatan
AY = KM + V(0, 0, 5.6)
SK_ = ("klan0", "klan1", "klan2", "klan3", "klan4", "klan5")


def mimpi_langit(m, T, pusat, cahaya=.04):
    langit_(m, T, 5, pusat, cahaya)


def _warga(m, T, c=KM, benih=5, dekat=26.0, sela=2.6):
    """Orang-orang yang sudah tiada, berdiri dan melambai."""
    r = np.random.default_rng(benih).random((3, 40))
    p = []
    for i in range(40):
        d = -1 if i % 2 else 1
        p.append(V(d * (3.0 + 6.0 * r[0, i]), 0, 4.6 - 13 * r[1, i]) if i > 13 else V(-6.5 + 1.0 * i, .55 + 2.2 * (1 - ((-6.5 + i) / 12.0) ** 2), .3 - 1.2 * r[1, i]))
    p = np.array([q for q in p if not (abs(q[0]) < 1.6 and q[1] < .5) and not (q[1] < .5 and abs(q[2]) < 3.3)])   # tidak ada yang berdiri menembus jembatan
    for j, k in enumerate(SK_):
        i = np.arange(len(p)) % 6 == j
        ya = np.arctan2(-p[i][:, 0], 9.6 - p[i][:, 2])
        massa(m, k, c + p[i], ya, "diam", .55 * T, 70 + j, 1.02, dekat, None, sela)


def _benang_halus(m, T, k, benih=2):
    """Benang laba-laba nyaris tak terlihat di antara pohon dan jembatan."""
    r = np.random.default_rng(benih).random((6, 14))
    for i in range(14):
        a = KM + V(-13 + 26 * r[0, i], 5 + 6 * r[1, i], -8 + 13 * r[2, i])
        b = KM + V(-13 + 26 * r[3, i], 4 + 7 * r[4, i], -8 + 13 * r[5, i])
        benang(m, a, b, .010 + .022 * k, .7 + .2 * sin(T + i), 1 if k > .3 else 7)


def ayah(m, T, o, yaw, klip="Idle_Loop", r=None, v=None):
    if dekat_(m, o, 1.5):
        return
    w, rig = pose(klip) if isinstance(klip, dict) else pose_susul(klip, T)
    if v is not None:
        w = v(w.copy())
    return sosok(m, T, "ayah", o, yaw, w, 1.10, 0, 0, 0, dict(dict(marah=-.3, senyum=.5, mata=.95), _rig=rig, **(r or {})))


def mimpi12_(m, T):
    """Laba-laba itu memperlihatkan semua orang yang sudah pergi, hidup kembali."""
    mimpi_langit(m, T, RM)
    _warga(m, T)
    _benang_halus(m, T, .25 * ease(33.5, 35.5, T))
    k = ease(34.3, 35.2, T)
    z = float(PchipInterpolator([31.4, 34.2, 35.1, 36], [1.45, 4.0, 4.4, 4.4])(T))   # seluruh jalannya di depan jembatan (tepi jembatan di z 2,5)
    j = campur(cuplik("Walk_Loop", .66 * T), cuplik("Idle_Loop", T), k)

    def v(w):                                                                  # kedua tangan terbuka
        for i, d in ((12, -1), (15, 1)):
            w[i:i + 3] = lerp(w[i:i + 3], w[0:3] + V(.78 * d, .72 + .03 * sin(2 * T), .52), k)
        return w
    ayah(m, T, AY + V(0, 0, z - 3.6), 0, j, dict(senyum=.75), v)
    n = ease(33.2, 34.4, T)
    orang(m, T, "ren", RM, pi, "Idle_Loop", T, dict(sedih=.6 * n, marah=-.1, mata=1.15, senyum=-.1 + .3 * n), 1.0, None, _pedang_turun, 1.7)
    daun_gugur(m, .6 * T, RM + V(0, 1, -5), 9, 90, MERAHMUDA, .12, 9, 31)


def rindu12_(m, T):
    """Aku merindukanmu. Tapi kau tidak nyata."""
    k = ease(37.7, 38.4, T)
    mimpi_langit(m, T, RM, .04 - .02 * k)
    _warga(m, T)
    _benang_halus(m, T, .3 + .7 * k)
    b = bicara(T)
    o = RM + V(.0, 0, .2)
    f = RM + V(.0, 0, -1.42)

    def v(w):
        w[12:15] = w[0:3] + V(-.42, .92, .78)
        w[15:18] = lerp(w[15:18], w[0:3] + V(.42, .92, .78), .9)
        return w
    ayah(m, T, f, 0, "Idle_Loop", dict(senyum=.55 - .8 * k, mata=1.0 + .1 * k, tunduk=.02), v)
    if k > .05:                                                                # matanya berpijar lembayung
        w, rig = pose_susul("Idle_Loop", T)
        c = f + 1.10 * (w[0:3] + rig["D"] @ V(0, 1.16, .02) - V(0, 1.35, 0) + V(0, 1.35, 0)) + 1.10 * (rig["H"] @ V(0, .37, .05))
        for d in (-1, 1):
            m.ball(c + 1.10 * (rig["H"] @ V(.155 * d, .0, .475)), .050 * k, PIJAR, 1, n=9, m=7)
    a = orang(m, T, "ren", o, pi, "Idle_Loop", T, dict(sedih=.95, marah=-.1, mata=.85, senyum=.12 - .3 * k, buka=.7 * b, tunduk=-.04), 1.0, None, _pedang_turun, 1.2)
    w, rig = pose_susul("Idle_Loop", T)
    H = rot(pi) @ rig["H"]
    c = o + 1.05 * (rot(pi) @ (w[0:3] + rig["D"] @ V(0, 1.16, .02) - V(0, 1.35, 0)) + V(0, 1.35, 0)) + 1.05 * (H @ V(0, .37, .05))
    for d in (-1, 1):                                                          # air mata mengalir perlahan
        z = ((.42 * T + .5 * (d > 0)) % 1)
        g = sin(pi * z) ** .5
        m.ball(c + 1.05 * (H @ V(.17 * d + .02 * d * z, -.10 - .24 * z, .47 - .06 * z)), .034 * g, PIJAR, 4, n=9, m=7)
    daun_gugur(m, .6 * T, RM + V(0, 1, -5), 9, 70, MERAHMUDA, .12, 9, 31)


TBK = 39.42                                                                    # tebasan yang membakar jaring


def bakar12_(m, T):
    """Ia membakar jaring itu dan melangkah keluar."""
    u = ease(TBK, TBK + 1.5, T)
    langit11(m, T, tuple(KM + V(0, 3, -3)), .04 + .10 * denyut(TBK - .03, TBK + .6, T), 0, .85)
    z = 3.9 + 3.4 * ease(40.0, 42.9, T)
    J = KM + V(0, 3.9, 3.05)
    if u < .97:                                                                # jaring terbakar dari tengah ke tepi
        n = 14
        for i in range(n):
            a = 2 * pi * i / n
            P = lambda q, b=a: J + V(q * sin(b), q * cos(b), .25 * sin(3 * b))
            q0 = 7.4 * u
            m.rod(P(min(q0, 7.3)), P(7.4), .035, PIJAR, 1, 4)
            for j in range(1, 8):
                q = .95 * j
                if q > q0:
                    b = a + pi / n
                    m.rod(P(q), J + V(.94 * q * sin(b), .94 * q * cos(b), 0), .028, PIJAR, 1, 4)
                    m.rod(J + V(.94 * q * sin(b), .94 * q * cos(b), 0), P(q, a + 2 * pi / n), .028, PIJAR, 1, 4)
            if .02 < u:
                nyala(m, P(q0), (.95 + .3 * sin(5 * i)) * sin(pi * min(1, .1 + u)), T, i, warna=0)
    w = ease(TBK - .5, TBK - .12, T)
    w2 = ease(TBK - .12, TBK + .10, T)
    w3 = ease(TBK + .5, TBK + 1.0, T)

    def v(q):
        q = q.copy()
        a = lerp(q[0:3] + V(.62, .35, .45), q[0:3] + V(.92, 1.30, .05), w)
        b = q[0:3] + V(-.45, .10, .75)
        c = q[0:3] + V(.62, -.10, .24)
        q[15:18] = lerp(lerp(a, b, w2), c, w3)
        q[18:21] = unit(lerp(lerp(lerp(V(.3, .9, .3), V(.62, .70, -.35), w), V(-.85, -.25, .55), w2), V(.36, -.66, .60), w3))
        return q
    kj = campur(cuplik("Sword_Idle", T), cuplik("Walk_Loop", 1.05 * T), ease(39.9, 40.3, T))
    orang(m, T, "ren", KM + V(0, 0, z), 0, kj, None, dict(marah=.55 * (1 - .4 * w3), sedih=.35 * w3, mata=1.0, buka=.6 * denyut(TBK - .3, TBK + .3, T), sinar=1.0 - .6 * w3), 1.0, None, v, 1.5)
    if TBK - .14 < T < TBK + .5:                                               # busur api
        e = ease(TBK - .14, TBK + .12, T)
        x = np.linspace(max(0, e - .9), e, 17)
        g = np.array([KM + V(0, 1.9, z) + 2.7 * V(cos(-.7 + 3.4 * q), .9 * sin(1.0 - 2.4 * q) + .3, .7 * sin(3.1 * q)) for q in x])
        sabetan(m, g, np.tile(unit(V(.25, 1, .2)), (17, 1)), .06 + .9 * ease(TBK + .12, TBK + .48, T), 0)
    laba_mimpi(m, T, KM + V(0, 2.75 - .5 * ease(40.2, 41.6, T), -.6), .10 * sin(1.5 * T), 1.35, 1 - .8 * u, .4, .55 * ease(40.4, 41.8, T), 1 - .5 * u)
    r = np.random.default_rng(9).random((3, 26))
    for i in range(26):                                                        # lorong api di kiri dan kanan
        d = -1 if i % 2 else 1
        h = ease(TBK + .1 + .6 * r[1, i], TBK + .7 + .6 * r[1, i], T)
        p = KM + V(d * (3.0 + 4.5 * r[0, i]), 0, -5 + 11 * r[2, i])
        if h > .03 and abs(p[2] - KM[2]) > 3.2 and np.linalg.norm(p + V(0, 1, 0) - m.eye) > 3.2:
            nyala(m, p, (1.1 + 1.3 * r[1, i]) * h, T, 40 + i, warna=0)
    bara_api(m, T, KM + V(0, 1, 1), 7, 90, 9, .30, 8, 0, .07)


@di_efek
def e_bakar12_(T, eye):
    c = KM + V(0, 3.4, 3.2)
    return X.pukulan(c, T - TBK, 3.6, X.API_, None, 100, benih=2, kilat=.26, laju=1.6) + X.cincin_suar(c, T - TBK, 8, X.API_, .9, .05, V(0, 0, 1)) + X.dinding_kejut(KM + V(0, .08, -1), T - TBK, X.API_, 11, 2.4, .9)


# ############################################################ adegan 4: Kaito dan beruang batu
BB = LS + V(0, 0, -6.5)
SB12 = 2.7


def kabut_tidur(m, T, c, r=7.0, n=12, kuat=1.0, benih=4):
    """Gumpalan kantuk lilac yang menggelinding pelan di atas salju."""
    q = np.random.default_rng(benih).random((3, n))
    for i in range(n):
        z = (.05 * T + q[0, i]) % 1
        a = 2 * pi * q[1, i]
        p = c + V(r * (.45 + .6 * q[2, i]) * sin(a) + 1.6 * sin(.5 * T + i), .10, r * (.45 + .6 * q[2, i]) * cos(a))
        g = (.42 + .34 * q[2, i]) * sin(pi * z) ** .7 * kuat
        if g > .05 and np.linalg.norm(p - m.eye) > 2.4 + 2 * g:
            for k, (x, y, w) in enumerate(((-.9, 0, .72), (0, .18, 1.0), (.9, .02, .66))):
                bola(m, p + g * V(x, y + .06 * sin(1.6 * T + k + i), .1 * k), g * w * V(1, .72, .9), CAT, eye3, .028, 51, 13, 9)


def _zz(m, T, c, n=4, s=1.0):
    """Gelembung kantuk naik dari hidung beruang."""
    for i in range(n):
        z = (.22 * T + i / n) % 1
        p = c + V(.9 * sin(3 * z + i) + 1.2 * z, 3.6 * z, .5 * z)
        r = s * (.14 + .30 * z) * sin(pi * min(1, z * 1.02)) ** .6
        if r > .02 and np.linalg.norm(p - m.eye) > 1.6:
            m.ball(p, r, PIJAR, 6, n=13, m=9)
            m.ball(p, .55 * r, PIJAR, 7, n=9, m=7)


TK1, TK2 = 45.62, 47.02                                                        # dua langkah berat


def _z_kaito(T):
    return float(PchipInterpolator([42.0, 43.4, 44.3, TK1 - .35, TK1 + .25, TK2 - .35, TK2 + .25, 47.7, 48.6], [6.2, 4.7, 4.1, 4.1, 3.0, 3.0, 1.9, 1.35, 1.35])(T))


def _kaito_lelah(m, T, r=None, sela=1.5):
    z = _z_kaito(T)
    jl = 1 - ease(43.3, 44.2, T)
    ber = ease(43.4, 44.6, T)
    p1, p2 = ease(TK1 - .40, TK1 + .22, T), ease(TK2 - .40, TK2 + .22, T)
    v0 = _ubah("siaga", pinggul=(0, 1.02, 0), condong=(.42, .04), kiri=(-.46, .86, .40), kanan=(.52, .92, .52), arah=(.10, -1, .22))
    v = napas(v0, 1.5 * T, 1.4)
    f = p1 + p2
    a = pi * f
    for d, i in ((-1, 6), (1, 9)):                                             # kaki bergantian maju
        q = sin(a) * d
        v[i:i + 3] = V(.20 * d, .30 * max(0, sin(pi * (p1 if d > 0 else p2))) * 1.0, .34 * cos(a) * d)
    v[1] += .10 * (denyut(TK1 - .4, TK1 + .3, T) + denyut(TK2 - .4, TK2 + .3, T)) + .12 * ease(47.2, 48.0, T)
    v[3] -= .26 * ease(47.2, 48.0, T)
    h = ease(47.35, 48.05, T)
    o = LS + V(0, .0, z)
    if h > 0:                                                                  # telapaknya menyentuh hidung beruang
        v = lerp(v, tangan_ke(v.copy(), o, pi, 1.05, LS + V(-.22, 2.40, .52), False), h)
    if jl > .02:
        w, rig = pose_susul("Walk_Loop", .62 * T)
        w = _pedang_turun(w.copy())
        w[3] += .25
        v = lerp(v, w, jl)
    if np.linalg.norm(o + V(0, 1.4, 0) - m.eye) > sela:
        sosok(m, T, "kaito", o, pi, v, 1.05, 0, 0, 1.0, dict(dict(marah=.25, sedih=.35 * ber, mata=lerp(1.0, .38, ber) + .55 * h, senyum=-.25 + .4 * h, buka=.14 + .10 * sin(3 * T), tunduk=.30 * ber - .45 * h), **(r or {})))


def tidur12_(m, T):
    """Beruang itu menyuruh Kaito beristirahat."""
    langit_(m, T, 2, LS + V(0, 3, 0), .04)
    h, H = beruang_batu(m, T, BB, 0, SB12, -.12, .22 + .05 * sin(T), lipat=1)
    _zz(m, T, h + SB12 * (H @ V(.35, .3, 1.35)), 4, 1.5)
    kabut_tidur(m, T, LS + V(0, 0, 0), 7, 13, 1.0)
    salju_turun(m, .5 * T, LS + V(0, 3, 2), 11, 150, .07, 11, 5, .6, .06)
    _kaito_lelah(m, T)


def langkah12_(m, T):
    """Ia maju satu langkah lagi. Lalu satu lagi."""
    k = ease(TK2, 48.0, T)
    langit_(m, T, 2, LS + V(0, 3, 0), .04 + .04 * denyut(47.8, 48.5, T))
    beruang_batu(m, T, BB, 0, SB12, -.12, .20 + .55 * k, .6, lipat=1)
    kabut_tidur(m, T, LS + V(0, 0, 1), 6, 13, 1 - .75 * k)
    salju_turun(m, .5 * T, LS + V(0, 3, 2), 9, 130, .07, 10, 5, .6, .05)
    _kaito_lelah(m, T, None, 1.2)
    for t0, d in ((TK1 + .16, 1), (TK2 + .16, -1)):                            # es mekar di bawah tiap langkah
        c = LS + V(.20 * d, .02, _z_kaito(t0) - .30)
        u = ease(t0, t0 + .35, T)
        if u > .02:
            for i in range(9):
                a = 2 * pi * i / 9 + d
                kristal(m, c + .30 * u * V(sin(a), 0, cos(a)), unit(V(.9 * sin(a), .9, .9 * cos(a))), (.40 + .15 * (i % 3)) * u, .055 * u, 0, .010)


@di_efek
def e_langkah12_(T, eye):
    d = []
    for t0, s in ((TK1 + .16, 1), (TK2 + .16, -1)):
        c = LS + V(.20 * s, .10, _z_kaito(t0) - .30)
        d += X.cincin_suar(c, T - t0, 2.6, X.ES_, .8, .05, V(0, 1, 0)) + X.debu_(c + V(0, .22, 0), T - t0, .7, T, 2)
    return d + X.cincin_suar(LS + V(-.1, 2.4, .5), T - 47.95, 2.4, X.ES_, .9, .04, V(1, 0, 0))


# ############################################################ adegan 5: Lin dan mulut yang berjalan
MM = MT + V(0, 0, -3.2)
LN = MT + V(0, 0, 1.9)


def mangkuk(m, c, R=eye3, s=1.0, isi=1.0, T=0.0):
    """Semangkuk nasi hangat."""
    putar(m, c, [s * x for x in (.10, .12, .24, .30, .31, .29, .02)], [s * x for x in (-.12, -.11, -.02, .10, .12, .12, .06)], CAT, NAVY, R, 1.0, .016, 21)
    putar(m, c, [s * .305, s * .318, s * .305], [s * .07, s * .09, s * .11], CAT, EMAS, R, 1.0, 0, 21)
    if isi > .05:
        bola(m, c + s * (R @ V(0, .10, 0)), s * V(.27, .19 * isi, .27), CAT, R, .012, 15, 17, 11)
        for i in range(3):                                                     # uap
            z = (.5 * T + i / 3) % 1
            p = c + s * V(.10 * sin(5 * z + 2 * i), .30 + .70 * z, .08 * cos(4 * z + i))
            m.ball(p, s * .055 * sin(pi * z), PIJAR, 7, n=8, m=6)


def _lin_duduk(m, T, o, yaw, beri=0.0, r=None, isi=1.0):
    """Lin duduk bersila di pasir dengan mangkuk di kedua tangan."""
    w, rig = pose_susul("Sitting_Idle_Loop", .7 * T)
    v = napas(_ubah("lutut", pinggul=(0, .46, 0), condong=(.04, 0), kakiL=(-.52, .04, .42), kakiR=(.52, .04, .42), arah=(.2, 1, .1)), T, .7)
    q = lerp(V(0, .82, .62), V(0, 1.62, .92), beri) + V(0, .02 * sin(1.8 * T), 0)
    v[12:15], v[15:18] = q + V(-.26, -.02, 0), q + V(.26, -.02, 0)
    sosok(m, T, "lin", o, yaw, v, 1.05, 0, 0, 0, dict(dict(marah=-.15, senyum=.35, mata=.9), **(r or {})))
    c = o + 1.05 * (rot(yaw) @ (q - V(0, 1.35, 0)) + V(0, 1.35, 0))
    mangkuk(m, c + V(0, .06, 0), rot(yaw), 1.05, isi, T)
    return c


def nasi12_(m, T):
    """Lin membagi semangkuk nasi dengan mulut itu."""
    langit_(m, T, 1, MT + V(0, 3, 0), .04)
    k = ease(49.55, 50.05, T)                                                  # mulut itu berhenti mendadak
    z = lerp(-15.5, -3.4, min(1, max(0, (T - 48.2) / 1.6)) ** 1.0) if T < 49.8 else -3.4
    z = float(PchipInterpolator([48.0, 48.9, 49.5, 49.9, 51.5], [-17, -9.2, -4.6, -3.5, -3.4])(T))
    mulut_jalan(m, T, MT + V(0, 0, z), .05 * sin(3 * T), 1.65, lerp(.92 + .06 * sin(9 * T), .60, k), 1 - k, 1.55, .6 * k)
    _lin_duduk(m, T, LN, pi, ease(49.5, 50.3, T))
    api_unggun(m, T, MT + V(-2.4, 0, 2.6), .8, 3)
    if T < 50.2:                                                               # pasir terangkat di setiap hentakan kakinya
        for i in range(5):
            debu(m, MT + V(.9 * (-1) ** i, .1, z - 1.6 - 1.7 * i), .3 + .18 * i, 1.7, 7, 1.2, .5 * (1 - k))


@di_efek
def e_nasi12_(T, eye):
    return X.debu_(MT + V(0, 0, -2.4), T - 49.55, 2.4, T, 3)


def suap12_(m, T):
    """Belum pernah ada yang melakukannya."""
    langit_(m, T, 1, MT + V(0, 3, 0), .04)
    k = ease(50.7, 51.4, T)
    z = MT + V(.55, 0, -1.55)
    g = V(0, 1.18 + .10 * ease(51.6, 52.2, T), 1.60)
    P = mulut_jalan(m, T, z, .10, 1.35, .30 + .14 * sin(5.5 * T) * ease(51.9, 52.3, T), 0, 1, 1.0, 1.0 * k, (g + V(-.26, 0, 0), g + V(.26, 0, 0)), .4 * sin(.9 * T))
    mangkuk(m, P(*(g + V(0, .10, .02))), rot(.10), 1.25, 1 - .5 * ease(51.9, 52.8, T), T)
    for d in (-1, 1):                                                          # air mata besar
        u = (.55 * T + .5 * (d > 0)) % 1
        m.ball(P(.60 * d, 2.05 - 1.1 * u, 1.18 + .15 * sin(pi * u)), 1.35 * .085 * sin(pi * u) ** .5 * ease(51.2, 51.8, T) + .002, PIJAR, 4, n=11, m=8)
    w, rig = pose_susul("Idle_Loop", T)
    v = napas(_ubah("lutut", pinggul=(0, .46, 0), condong=(.04, 0), kakiL=(-.52, .04, .42), kakiR=(.52, .04, .42), kiri=(-.42, .62, .40), kanan=(.42, .62, .40), arah=(.2, 1, .1)), T, .8)
    sosok(m, T, "lin", MT + V(-1.65, 0, .55), 1.05, v, 1.05, 0, 0, 0, dict(marah=-.2, senyum=.75, mata=.8, toleh=.15))
    api_unggun(m, T, MT + V(-.6, 0, 2.5) if False else MT + V(3.1, 0, .9), .8, 3)


# ############################################################ adegan 6: Bruna dan naga emas
BN = DR + V(0, 0, 3.0)


def mahkota_bruna(m, c, R=eye3, s=1.0):
    """Mahkota batu dan emas milik putri dwarf."""
    putar(m, c, [s * x for x in (.30, .33, .32)], [s * x for x in (-.07, 0, .12)], CAT, EMAS, R, 1.0, .02, 23)
    for i in range(7):
        a = 2 * pi * i / 7
        tanduk(m, c + s * (R @ V(.31 * sin(a), .10, .31 * cos(a))), R @ unit(V(.12 * sin(a), 1, .12 * cos(a))), V(0, 0, 0), .24 * s, .06 * s, EMAS, 4, 6, .012)
        m.ball(c + s * (R @ V(.33 * sin(a), .03, .33 * cos(a))), .042 * s, CAT, (3, 0)[i % 2], n=8, m=6)


def _naga_tunduk(m, T, k, o, s=2.0, buka=.6, kepak=0.0):
    """k = 0 leher tegak mengaum, 1 kepala rendah di depan Bruna."""
    return naga_liar(m, T, o, rot(.0) @ tilt(.55 * k), s, (EMAS, KUNING), kepak, .32 * k, buka, .10 * sin(1.3 * T), 1.0, .2 * sin(T))


def napas12_(m, T):
    """Bruna memberikan mahkotanya kepada naga itu."""
    f = ease(53.0, 53.4, T) * (1 - ease(54.15, 54.6, T))
    langit_(m, T, 5, BN + V(0, 3, 0), .04 + .05 * f)
    o = DR + V(0, 3.0 + .3 * sin(2.2 * T), -9.5)
    _naga_tunduk(m, T, .22, o, 2.1, .35 + .75 * f + .1 * sin(6 * T) * (1 - f), .35 + .45 * sin(3.6 * T))
    a, b = DR + V(0, 6.6, -4.6), BN + V(0, 1.3, -1.7)
    if f > .02:
        semburan(m, T, a, b, f, 0, 1.25, 34)
    h = ease(52.9, 53.15, T) * (1 - ease(54.45, 54.95, T))                     # perisai batu menahan api
    for i in range(7):
        x = (i - 3) * .62
        if h > .03:
            kotak(m, BN + V(x, 1.35 * h - .1, -1.35 + .10 * abs(x) ** 1.5), (.60, 2.7 * h * (1 - .05 * abs(i - 3)), .40), CAT, (12, 45, 27)[i % 3], rot(-.14 * x) @ roll(.03 * (-1) ** i), .04)
    k = ease(54.5, 55.3, T)

    def v(w):
        w[12:15] = lerp(w[12:15], w[0:3] + V(-.30, 2.45, .24), k)
        w[15:18] = lerp(w[15:18], w[0:3] + V(.30, 2.45, .24), k)
        return w
    yn = .88
    orang(m, T, "bruna", BN, pi, "Idle_Loop", T, dict(marah=.4 * (1 - k), senyum=.3 * k, mata=1.0, tunduk=-.18 * k, punggung=1), 0, None, v, 1.3)
    c1 = BN + yn * V(0, 3.75, -.30)
    mahkota_bruna(m, lerp(BN + V(0, 1.15, -.75), c1, k) + V(0, 0, -.55 * sin(pi * k)), rot(.3 * T * k), 1.0) if k > .02 else mahkota_bruna(m, BN + V(0, 1.15, -.75), eye3, 1.0)
    if f > .1:                                                                 # api pecah di kiri dan kanan perisai
        for i in range(10):
            z = (1.7 * T + .1 * i) % 1
            d = -1 if i % 2 else 1
            p = BN + V(d * (2.0 + 2.0 * z), .5 + .6 * z, -1.2 + 2.0 * z)
            if np.linalg.norm(p - m.eye) > 2.4:
                nyala(m, p, 1.1 * f * sin(pi * z), T, i, condong=(.9 * d, .1, .4), warna=0)


@di_efek
def e_napas12_(T, eye):
    c = BN + V(0, 1.6, -1.6)
    return X.pukulan(c, T - 53.35, 2.6, X.API_, None, 70, benih=3, kilat=.2) + X.suar_diam(BN + V(0, 2.5, -.5), 1.8, X.EMAS_, .5 * ease(54.9, 55.5, T))


def mahkota12_(m, T):
    """Ia lupa caranya menggigit."""
    langit_(m, T, 5, BN + V(0, 3, 0), .04)
    k = ease(55.4, 56.5, T)
    o = DR + V(0, lerp(2.9, 1.75, k), lerp(-7.6, -5.2, k))
    _K = _naga_tunduk(m, T, .10 + .42 * k, o, 1.55, .30 * (1 - k) + .12 * denyut(57.0, 57.8, T), -.25 + .05 * sin(1.4 * T))
    j = ease(56.35, 56.95, T)

    def v(w):
        w[15:18] = lerp(w[0:3] + V(.30, 2.45, .24), w[0:3] + V(.20, .95, .90), j)
        w[12:15] = lerp(w[0:3] + V(-.30, 2.45, .24), w[12:15], j)
        return w
    orang(m, T, "bruna", BN + V(.15, 0, .2), pi, "Idle_Loop", T, dict(marah=-.2, senyum=.7 * k, mata=.95, punggung=1), 0, None, v, 1.2)
    hc, hH = _K
    mahkota_bruna(m, lerp(BN + V(.15, 3.30, -.06), hc + 1.55 * (hH @ V(0, .40, .10)), j) + V(0, .5 * sin(pi * j), 0), lerp(eye3, hH, j) if j in (0, 1) else rot(.1 * (1 - j)) @ tilt(TK_(hH) * j), lerp(1.0, 1.35, j))


def TK_(H):
    """Sudut tunduk sebuah arah kepala."""
    return float(np.arctan2(-H[1, 2], H[1, 1]))


# ############################################################ adegan 7: Raiga dan ular berwajah seratus
SW = OG + V(0, 0, 0)
UL = SW + V(0, 0, -4.2)


def hujan(m, T, c, r=9.0, n=120, h=11.0):
    q = np.random.default_rng(55).random((4, n))
    y = h * (1 - (1.9 * T * (.85 + .3 * q[3]) + q[0]) % 1)
    p = c + np.stack((2 * r * (q[1] - .5), y, 2 * r * (q[2] - .5)), 1)
    for x in p:
        if np.linalg.norm(x - m.eye) > 1.8:
            m.rod(x, x + V(.05, .55, 0), .010, PIJAR, 4, 3)


def _rawa(m, T, pusat, kilat_=0.0, cahaya=.03):
    langit_(m, T, 7, pusat, cahaya + .12 * kilat_)


TCK = 58.95                                                                    # cakar menutup di lehernya
_RI = lambda T: PchipInterpolator([57.8, 58.4, TCK, 59.3, 67], [6.5, 3.0, -1.55, -1.75, -1.75])(T)


def _ular_tercekik(m, T, tekan, padam=0.0, s=1.55, geliat=1.0):
    """Ular yang lehernya dijepit ke batu; ekornya menggeliat."""
    u = np.linspace(0, 1, 38)
    w = geliat
    x = 2.6 * np.sin(5.2 * u + 2.6 * T * w) * (1 - u) ** .8 + .25 * w * np.sin(7 * T) * (1 - u)
    y = .45 + .9 * (1 - u) * np.abs(np.sin(3.1 * u + 1.9 * T * w)) * w + 2.3 * np.clip((u - .6) / .4, 0, 1) ** 1.3 * (1 - .35 * tekan)
    z = -5.5 * (1 - u) + .0 * u
    q = UL + np.stack((x, y, z), 1)
    H = tilt(-.35 * tekan + .08 * sin(6 * T) * w) @ roll(.12 * sin(4.3 * T) * w)
    k = q[-1] + V(0, .20, .35)
    ular_wajah(m, T, q, k, H, s, 1.0 - .25 * tekan, padam, 1.0 if tekan < .2 else 0.0)
    return q[-1], k


def cekik12_(m, T):
    """Dan Raiga mencengkeram leher ular itu."""
    t = T - TCK
    kl = denyut(TCK - .04, TCK + .5, T)
    _rawa(m, T, UL, kl)
    tk = ease(TCK, TCK + .25, T)
    lh, kp = _ular_tercekik(m, T, tk)
    z = float(_RI(T))
    y = 1.9 * max(0, sin(pi * np.clip((T - 58.15) / (TCK - 58.15), 0, 1)))
    o = SW + V(.15, y, z)
    a = ease(TCK - .30, TCK - .02, T)
    j = campur(cuplik("Sprint_Loop", 1.1 * T), cuplik("Sword_Idle", T), ease(TCK - .1, TCK + .25, T))

    def v(w):
        q = rot(pi).T @ ((lh + V(0, .15, .45) - o) / M_.BESAR["raiga"])
        w[15:18] = lerp(w[15:18], q + V(.0, 0, 0), a)
        w[12:15] = lerp(w[12:15], w[0:3] + V(-.55, 1.35, -.15), a)
        return w
    hewan(m, T, "raiga", o, pi, j, None, dict(marah=1.0, buka=.85, mata=1.15, listrik=1.2 + .8 * kl, cakar=.62), v=v, bungkuk=.18 * a, sela=1.4)
    if t > 0:
        for i in range(4):                                                     # kilat menjalar di tubuh ular
            p = UL + V(1.6 * sin(2 * i + 1.3 * T), .8, -1.2 - 1.1 * i)
            petir(m, lh, p, .045 * exp(-.5 * t), 4.5 * T + 97 * i, 1)
    hujan(m, T, SW + V(0, 0, -1))
    kabut_iri(m, T, UL + V(0, .2, .6), t, 1.4, 5, 1.1)


@di_efek
def e_cekik12_(T, eye):
    c = UL + V(0, 2.4, .6)
    return X.pukulan(c, T - TCK, 2.8, X.KILAT_, None, 90, benih=6, kilat=.26, laju=1.6) + X.cincin_suar(c, T - TCK, 6, X.KILAT_, .8, .05) + X.debu_(UL + V(0, .1, 0), T - TCK, 2.6, T, 2)


def ibu12_(m, T):
    """Yang membunuh ibunya."""
    _rawa(m, T, SW, .25 * denyut(61.5, 62.0, T))
    lh, kp = _ular_tercekik(m, T, 1.0)
    o = SW + V(.15, 0, -1.75)
    k = ease(61.2, 62.0, T)

    def v(w):
        q = rot(pi).T @ ((lh + V(0, .15, .45) - o) / M_.BESAR["raiga"])
        w[15:18] = q
        w[12:15] = lerp(w[0:3] + V(-.62, 1.10, .10), w[0:3] + V(-.52, 1.62, -.25), k) + .03 * V(sin(31 * T), cos(27 * T), 0)
        return w
    hewan(m, T, "raiga", o, pi, "Sword_Idle", T, dict(marah=1.0, sedih=.5 * k, buka=.55 + .2 * sin(9 * T), mata=1.15, listrik=1.4, cakar=.62), v=v, bungkuk=.18, sela=1.2)
    g = 1.0                        # bayangan ibunya, dari cahaya
    if g > .02:
        c = SW + V(-2.9, .15, -.75)
        hewan(m, T, "induk", c, 2.25, "Idle_Loop", .8 * T, dict(marah=-.2, senyum=.3, mata=.9), s=.98)
        for i in range(16):
            z = (.22 * T + i / 16) % 1
            a = 2.4 * i + T
            m.ball(c + V(.85 * sin(a), 3.0 * z, .85 * cos(a)), .05 * sin(pi * z) * g, PIJAR, 4 if i % 2 else 7, n=8, m=6)
    hujan(m, T, SW + V(0, 0, 0))


TLP = 65.95


def lepas12_(m, T):
    """Aku tidak akan menjadi sepertimu."""
    _rawa(m, T, SW)
    k = ease(TLP - .55, TLP + .25, T)
    lh, kp = _ular_tercekik(m, T, 1.0, .9 * ease(TLP, TLP + .8, T), 1.55, 1 - .8 * k)
    o = SW + V(.15, 0, -1.75 + .35 * k)
    b = bicara(T)

    def v(w):
        q = rot(pi).T @ ((lh + V(0, .15, .45) - o) / M_.BESAR["raiga"])
        w[15:18] = lerp(q, w[0:3] + V(.60, .05, .40), k)
        w[12:15] = lerp(w[0:3] + V(-.52, 1.62, -.25), w[0:3] + V(-.58, -.02, .30), ease(64.2, 65.2, T)) + .02 * (1 - k) * V(sin(31 * T), cos(27 * T), 0)
        return w
    hewan(m, T, "raiga", o, pi, "Sword_Idle", T, dict(marah=.95 * (1 - .8 * k), sedih=.45 + .3 * k, buka=max(.15, .85 * b), mata=1.1 - .35 * k, listrik=1.4 * (1 - k), cakar=.62 * (1 - .55 * k), tunduk=.10 * k), v=v, bungkuk=.18 * (1 - k), sela=1.2)
    t = T - TLP
    if t > 0:                                                                  # wajah-wajah pinjaman berguguran
        r = np.random.default_rng(8).random((5, 24))
        for i in range(24):
            a = 6.28 * r[0, i]
            p = kp + V((.8 + 1.3 * r[1, i]) * sin(a) + .3 * sin(2 * t + i), 1.2 * r[2, i] + .8 * t - 1.6 * t * t, (.6 + 1.2 * r[3, i]) * cos(a) + .6 * t)
            p[1] = max(p[1], .08)
            if np.linalg.norm(p - m.eye) > 1.8:
                topeng_kecil(m, p, rot(3 * r[4, i] + 1.2 * t) @ tilt(2.0 * t * r[1, i]), .85 * ease(0, .25, t) + .01, i, 1.02 - ease(0, .7, t))
    hujan(m, T, SW + V(0, 0, 0))


# ############################################################ adegan 8: lima dosa berlutut, semuanya hidup
LT = ((4, -2.3, "ren"), (6, -.75, "kaito"), (5, .95, "lin"), (2, 2.55, "bruna"), (3, 4.0, "raiga"))


def lutut12_(m, T):
    """Lima dosa jatuh berlutut. Semuanya hidup."""
    senja12(m, T, (0, 0, -8), .03, .15)
    for i, (j, x, n) in enumerate(LT):
        z = -9.0 - .15 * abs(x)
        u = ease(66.5 + .18 * i, 67.15 + .18 * i, T)
        v0 = napas(_ubah("tegak", condong=(.22, 0)), T, .8, i)
        v1 = napas(_ubah("lutut", condong=(.34, 0), kiri=(-.42, .62, .42), kanan=(.42, .60, .44)), 1.1 * T, 1.6, i)
        o = V(x, 0, z)
        sosok(m, T, f"dosa{j}", o, 0, lerp(v0, v1, u), TINGGI[j], 0, 0, 0, dict(mata=.35 + .45 * ease(69.2 + .1 * i, 70.0 + .1 * i, T), marah=-.2, sedih=.55, senyum=-.15, tunduk=.40 * u - .38 * ease(69.2 + .1 * i, 70.2 + .1 * i, T), **(dict(lepas=1) if j == 3 else {})))
        q = V(x + (.95 if i % 2 == 0 else -.0) - (.0 if i % 2 == 0 else .95) + .0, 0, z - 1.35)
        if n == "raiga":
            hewan(m, T, n, q, 0, "Idle_Loop", T, dict(marah=.1, listrik=.2, cakar=.3))
        else:
            orang(m, T, n, q, 0, "Idle_Loop", T + i, dict(marah=-.05, senyum=.15, mata=.95, tunduk=.14), {"bruna": 1.0, "ren": 1.0, "kaito": 1.0, "lin": 1.0}[n], None, {"lin": _tegak_lin, "ren": _pedang_turun, "kaito": _pedang_turun}.get(n))
        k = 1 - ease(67.0, 69.0, T)
        if k > .03:
            asap(m, o + np.array([V(.4 * sin(q_ + i), .4 + .7 * q_ + .8 * (1 - k), -.4) for q_ in range(3)]), np.array([.5, .45, .3]) * k, .45 + .5 * (1 - k), (0, 0, 1, 2, 5)[i], i)
    r = np.random.default_rng(15).random((3, 70))
    for j, s in enumerate(("sam", "nin", "dwarf", "elf")):
        i = np.arange(70) % 4 == j
        bala7(m, s, np.stack((-15 + 30 * r[0][i], 0 * r[0][i], -14 - 16 * r[1][i]), 1), 0, "siaga", T, 60 + j, 8, 3.0)


# ############################################################ adegan 9: Sigrid dan malaikat hitam, di bawah gerhana
def gerhana_(m, T, cahaya=.02, pusat=None):
    langit9(m, T, AT + V(0, 3, 0) if pusat is None else pusat, cahaya, 1.0)
    awan_(m, T, 22, 30, 78, -12.0, .35, AT)


SGZ = 2.6                                                                      # tempat Sigrid
PRZ = -2.6                                                                     # tempat Pride
TS1, TS2, TS3 = 73.45, 74.22, 75.05                                            # tiga tebasan
_PR = kunci_pose((71.0, "a_kanan"), (72.95, "a_kanan"), (TS1 - .24, _ubah("a_kanan", puntir=1.05)), (TS1 + .10, "t_kanan"), (TS1 + .28, "l_kanan"), (TS2 - .28, "a_kiri"), (TS2 - .20, "a_kiri"), (TS2 + .10, "t_kiri"), (TS2 + .28, "l_kiri"), (TS3 - .32, "a_atas"), (TS3 - .20, "a_atas"), (TS3 + .10, "t_atas"), (TS3 + .50, "l_atas"), (76.2, _ubah("tegak", kanan=(.74, 1.30, .24), arah=(.30, -.80, .30))))
_SG = kunci_pose((71.0, "limbung"), (72.6, _ubah("tangkis", kiri=(-.20, 1.70, .78), kanan=(.66, 1.05, .10), arah=(.55, -.55, -.45))), (TS1 - .05, _ubah("tangkis", kiri=(-.12, 1.74, .80), kanan=(.66, 1.05, .10), arah=(.55, -.55, -.45))), (TS1 + .12, _ubah("limbung", kiri=(-.22, 1.62, .66), kanan=(.70, 1.05, -.10), arah=(.55, -.55, -.45))), (TS2 - .06, _ubah("tangkis", kiri=(-.12, 1.74, .80), kanan=(.66, 1.05, .10), arah=(.55, -.55, -.45))), (TS2 + .12, _ubah("limbung", condong=(.30, .14), kiri=(-.22, 1.62, .66), kanan=(.70, 1.05, -.10), arah=(.55, -.55, -.45))), (TS3 - .06, _ubah("tangkis", condong=(-.05, 0), kiri=(-.05, 2.05, .74), kanan=(.70, .95, .10), arah=(.55, -.55, -.45))), (TS3 + .16, _ubah("kena", kanan=(.84, 1.30, .10), arah=(.60, -.45, -.50))), (TS3 + .75, _ubah("limbung", kanan=(.70, .85, .20), arah=(.55, -.60, -.30))))


def _z_sigrid(T):
    return float(PchipInterpolator([70, 72.8, TS1, TS1 + .3, TS2, TS2 + .3, TS3, TS3 + .9, 78], [SGZ - 1.0, SGZ - 1.0, SGZ - 1.0, SGZ - .6, SGZ - .6, SGZ - .2, SGZ - .2, SGZ + .9, SGZ + .9])(T))


def _z_pride(T):
    return float(PchipInterpolator([70, 72.9, TS1 - .05, TS2 - .30, TS2 - .03, TS3 - .34, TS3 - .03, 76.4, 78], [-6.5, -6.0, -2.05, -2.2, -1.70, -1.9, -1.15, -1.6, -1.6])(T))


def _y_pride(T):
    return float(PchipInterpolator([70, 72.9, TS1 - .05, TS2 - .35, TS2, TS3 - .35, TS3, 76.4, 78], [3.6, 2.9, .35, .7, .35, 1.3, .35, .9, .9])(T))


def _pecahan_tameng(m, T, t):
    """Tameng emas pecah menjadi kepingan yang berputar."""
    r = np.random.default_rng(77).random((6, 18))
    for i in range(18):
        a = 2 * pi * i / 18
        v = V(2.6 * sin(a), 2.0 + 2.4 * r[0, i], -.2 + 2.6 * cos(a) * r[1, i])
        p = AT + V(-.1 + .5 * sin(a), 2.0 + .5 * cos(a), SGZ - 1.05) + v * t - V(0, 5.2 * t * t, 0)
        p[1] = max(p[1], .06)
        R = rot(5 * t * r[2, i] + i) @ tilt(6 * t * r[3, i])
        if np.linalg.norm(p - m.eye) > 1.5:
            kotak(m, p, V(.16 + .22 * r[4, i], .05, .14 + .18 * r[5, i]), CAT, (NAVY, EMAS, KERTAS)[i % 3], R, .022)


def kalah12_(m, T):
    """Hanya Sigrid yang kalah."""
    gerhana_(m, T)
    malaikat(m, T, AT + V(0, _y_pride(T) + .12 * sin(2 * T), _z_pride(T)), 0, _PR(T), 1.0, 1.0, r=dict(marah=.9, senyum=.25))
    k = ease(71.2, 72.3, T)
    v = napas(lerp(_ubah("lutut", kiri=(-.42, 1.30, .60), kanan=(.62, .90, .30), arah=(.30, -.90, .30)), _SG(T), ease(72.0, 72.8, T)), 1.4 * T, 1.5)
    o = AT + V(0, 0, lerp(SGZ - 1.9, SGZ - 1.0, k))
    if np.linalg.norm(o + V(0, 1.5, 0) - m.eye) > 2.4:
        sigrid(m, T, o, pi, v, r=dict(kepak=-.35, sayap=.95, marah=.35, sedih=.5, buka=.3 + .12 * sin(8 * T), hadap=(0, .1, -1)))
    bulu_hitam_(m, T, AT + V(0, 2, -1), 20)
    debu(m, AT + V(0, .1, lerp(SGZ - 2.4, SGZ - 1.6, k)), T - 71.3, 1.3, 7, 1.0, .4)


def bulu_hitam_(m, T, c, n=20, r=5.0, benih=12):
    """Bulu sayap hitam melayang turun perlahan."""
    q = np.random.default_rng(benih).random((5, n))
    for i in range(n):
        z = (.11 * T * (.8 + .4 * q[0, i]) + q[1, i]) % 1
        p = c + V(2 * r * (q[2, i] - .5) + .5 * sin(1.7 * T + 5 * q[4, i]), 5.5 * (1 - z) - 1.9, 2 * r * (q[3, i] - .5))
        if np.linalg.norm(p - m.eye) > 1.8:
            bola(m, p, V(.045, .16, .012) * (sin(pi * z) ** .4 + .01), CAT, roll(.9 * sin(1.7 * T + i)) @ rot(T + i), .012, (18, HITAM_, 29)[i % 3], 9, 6)


HITAM_ = 43


def tebas12_(m, T):
    """Tiga tebasan. Yang ketiga memecahkan tamengnya."""
    kl = max(denyut(t - .02, t + .22, T) for t in (TS1, TS2, TS3))
    gerhana_(m, T, .02 + .06 * kl)
    t = T - TS3
    malaikat(m, T, AT + V(0, _y_pride(T), _z_pride(T)), 0, _PR(T), 1.0, 1.0, kepak=.30 * sin(4.2 * T), r=dict(marah=1.0, senyum=.1, buka=.4 * kl))
    sigrid(m, T, AT + V(0, 0, _z_sigrid(T)), pi, _SG(T), r=dict(kepak=-.2 - .4 * ease(TS3, TS3 + .4, T), sayap=.95, marah=.7, sedih=.3, buka=.25 + .6 * ease(TS3 - .05, TS3 + .1, T), hadap=(0, .1, -1), perisai=1.0 if t < .03 else 0.0))
    for t0, a, b, w in ((TS1, V(1.3, 1.9, .2), V(-1.2, 1.3, .5), 2), (TS2, V(-1.3, 1.9, .2), V(1.2, 1.4, .5), 2), (TS3, V(.1, 3.7, -.3), V(0, 1.4, 1.0), 2)):
        if t0 - .10 < T < t0 + .40:                                            # busur merah gelap mengikuti bilahnya
            e = ease(t0 - .10, t0 + .08, T)
            z0 = _z_pride(t0) + 1.35
            x = np.linspace(max(0, e - .85), e, 15)
            c = np.array([AT + V(0, 0, z0) + lerp(a, b, q) + V(0, 0, .8 * sin(pi * q)) for q in x])
            d = unit(np.cross(b - a, V(0, 0, 1)))
            sabetan(m, c, np.tile(d, (15, 1)), .05 + .92 * ease(t0 + .08, t0 + .40, T), w)
    if t > 0:
        _pecahan_tameng(m, T, t)
    bulu_hitam_(m, T, AT + V(0, 2, -1), 18)


@di_efek
def e_tebas12_(T, eye):
    d = []
    for t0, s in ((TS1, 1.3), (TS2, 1.4)):
        c = AT + V(-.1, 1.85, _z_sigrid(t0) - .95)
        d += X.pukulan(c, T - t0, s, X.BAJA_, None, 34, benih=int(10 * t0), kilat=.18)
    c = AT + V(0, 1.95, _z_sigrid(TS3) - .9)
    return d + X.pukulan(c, T - TS3, 2.6, X.EMAS_, None, 80, benih=5, kilat=.20, laju=1.4) + X.cincin_suar(c, T - TS3, 5, X.EMAS_, .7, .05, V(0, 0, 1)) + X.debu_(AT + V(0, .05, SGZ), T - TS3, 2.4, T, 4)


_LUT = _ubah("lutut", condong=(.20, 0), kiri=(-.46, .74, .46), kanan=(.52, .62, .52), arah=(.80, -.35, -.35))
_ULUR = _ubah("lutut", condong=(.02, 0), kiri=(-.12, 1.55, 1.22), kanan=(.46, .72, .48), arah=(.8, -.4, -.3))
SGK = SGZ + .1                                                                 # tempat Sigrid berlutut


def _sigrid_lutut(m, T, k=1.0, ulur=0.0, r=None, sela=1.6, z=None):
    """Sigrid berlutut tanpa senjata; pedangnya tergeletak di lantai."""
    v = napas(lerp(_LUT, _ULUR, ulur), 1.1 * T, 1.0)
    v = lerp(_ubah("limbung", kanan=(.62, .95, .25)), v, k)
    o = AT + V(0, 0, SGK if z is None else z)
    if np.linalg.norm(o + V(0, 1.3, 0) - m.eye) > sela:
        return sigrid(m, T, o, pi, v, senjata=0.0, r=dict(dict(kepak=-1.0 + .15 * ulur, sayap=.95, marah=-.1, sedih=.25, senyum=.1, perisai=0.0), **(r or {})))


def _pedang_lantai(m, k=1.0):
    a, D = AT + V(1.15, lerp(.9, .07, k), SGK - .2), unit(V(.35, -.12 * (1 - k), -1))
    _bilah_(m, a, D, 1.85, .085, PERAK, 3, .020)
    m.rod(a - .22 * unit(V(D[2], 0, -D[0])), a + .22 * unit(V(D[2], 0, -D[0])), .04, CAT, EMAS, 7)
    m.rod(a, a - .32 * D, .035, CAT, NAVY, 7)


def berlutut12_(m, T):
    """Berlututlah. Dan ia berlutut."""
    gerhana_(m, T)
    b = bicara(T)
    k = ease(77.6, 78.4, T)
    q = ease(75.9, 76.4, T) * (1 - .5 * ease(78.2, 78.9, T))
    v = lerp(_ubah("tegak", kanan=(.74, 1.30, .24), arah=(.30, -.80, .30)), _ubah("tegak", kiri=(-.55, 1.50, .85), kanan=(.74, 1.30, .24), arah=(.34, -.78, .30)), q)
    malaikat(m, T, AT + V(0, 1.0 + .10 * sin(2 * T), -1.7), 0, napas(v, T, .5), 1.0, 1.0, r=dict(marah=.8, senyum=.3, buka=.9 * b * (T < 77.2)))
    z = SGK + .8 - .8 * ease(75.8, 77.9, T)
    v0 = napas(_ubah("limbung", kanan=(.66, .92, .22), arah=(.55, -.62, -.30)), 1.4 * T, 1.4)
    if np.linalg.norm(AT + V(0, 1.4, z) - m.eye) > 1.8:
        if k < .5:                                                             # pedang diletakkan bersamaan dengan lututnya
            sigrid(m, T, AT + V(0, 0, z), pi, lerp(v0, _ubah("lutut", kanan=(.62, .36, .40), arah=(.55, -.30, -.70)), ease(0, .5, k)), r=dict(kepak=-.6 - .4 * ease(0, .5, k), sayap=.95, marah=.2, sedih=.5, buka=.2, perisai=0.0))
        else:
            sigrid(m, T, AT + V(0, 0, z), pi, lerp(_ubah("lutut", kanan=(.62, .36, .40), arah=(.55, -.30, -.70)), _LUT, ease(.5, 1, k)) if k < 1 else napas(_LUT, 1.1 * T, ease(78.4, 79.0, T)), senjata=1.0, r=dict(kepak=-1.0, sayap=.95, marah=.0, sedih=.4, perisai=0.0))
    bulu_hitam_(m, T, AT + V(0, 2, 0), 18)


def tangan12_(m, T):
    """Lalu ia mengulurkan tangannya."""
    gerhana_(m, T, .03)
    u = ease(79.15, 80.05, T)
    _sigrid_lutut(m, T, 1.0, u, dict(senyum=.1 + .3 * u, mata=.95, tunduk=-.12 * u))
    _pedang_lantai(m)
    malaikat(m, T, AT + V(0, .10 + .05 * sin(2 * T), -1.7), 0, napas(_ubah("tegak", kanan=(.74, 1.30, .24), arah=(.40, -.80, -.10)), T, .5), 1.0, .85, r=dict(marah=.5, senyum=0))
    bulu_hitam_(m, T, AT + V(0, 2, 0), 16)


@di_efek
def e_tangan12_(T, eye):
    return X.suar_diam(AT + V(-.0, 1.55, SGK - 1.35), 1.3, X.EMAS_, .45 * ease(79.6, 80.4, T))


def dulu12_(m, T):
    """Aku dulu sepertimu. Mari, kubantu berdiri."""
    gerhana_(m, T, .04)
    b = bicara(T)
    _sigrid_lutut(m, T, 1.0, .82, dict(senyum=.35, marah=-.3, mata=.95, buka=.75 * b, tunduk=-.20, toleh=.05 * sin(.9 * T)), 1.2)
    _pedang_lantai(m)
    bulu_hitam_(m, T, AT + V(0, 2, 1), 12)


PRK = .15                                                                     # Pride berdiri dekat


def _pride_dekat(m, T, raih=0.0, r=None, v=None, buka=.35, sayap=1.0, mundur=0.0, pedang=0.0):
    g = .012 * raih
    v0 = napas(_ubah("tegak", kiri=(-.50, 1.18, .22), kanan=(.52, 1.18, .22)), T, .8)
    v1 = _ubah("tegak", condong=(.20, 0), kiri=(-.50, 1.18, .22), kanan=(.16, 1.52, .98))
    w = lerp(v0, v1, raih) + np.r_[np.zeros(15), g * sin(29 * T), g * sin(23 * T + 1), g * sin(26 * T + 2), 0, 0, 0]
    if v is not None:
        w = v(w)
    return malaikat(m, T, AT + V(0, .0, PRK - mundur), 0, w, 1.0, buka, kepak=.08 * sin(1.6 * T), r=r, pedang=pedang, sayap=sayap)


def hampir12_(m, T):
    """Satu detik, Pride hampir meraihnya."""
    gerhana_(m, T, .03)
    k = float(PchipInterpolator([85.2, 85.9, 87.6, 88.4, 88.9, 89.4], [0, 0, .80, .93, .93, .62])(T))
    _pride_dekat(m, T, k, dict(marah=.25 * (1 - k), senyum=-.1, sedih=.75 * k, mata=1.0, tunduk=.22), None, .30)
    _sigrid_lutut(m, T, 1.0, .82, dict(senyum=.35, marah=-.25, mata=.95, tunduk=-.18), 1.4)
    _pedang_lantai(m)
    bulu_hitam_(m, T, AT + V(0, 2, .5), 14, 3.6)


@di_efek
def e_hampir12_(T, eye):
    return X.suar_diam(AT + V(0, 1.62, .85), 1.0, X.EMAS_, .6 * ease(87.0, 88.4, T) * (1 - ease(88.9, 89.3, T)))


def rajaku12_(m, T):
    """Rajaku. Bawa aku kembali."""
    gerhana_(m, T, .03)
    b = bicara(T)
    k = ease(89.3, 90.0, T)

    def v(w):
        w[15:18] = lerp(V(.16, 1.52, .90), V(.42, 1.78, .42), k)
        w[12:15] = lerp(w[12:15], V(-.42, 1.78, .42), ease(90.3, 91.0, T))
        w[3] -= .16 * k
        return w
    _pride_dekat(m, T, 0, dict(marah=.1, senyum=-.35, sedih=.9, mata=1.1, buka=.85 * b, tunduk=-.34 * k, mahkota=True), v, .5)
    bulu_hitam_(m, T, AT + V(0, 3, -.5), 16, 4)


TMH = 93.05                                                                    # mahkota remuk


def pecah_mahkota12_(m, T):
    """Ia menghancurkan mahkotanya sendiri."""
    t = T - TMH
    gerhana_(m, T, .03 + .10 * denyut(-.02, .35, t))
    a = ease(92.0, 92.55, T)
    c = ease(92.55, 92.95, T)
    d = ease(TMH, TMH + .5, T)

    def v(w):
        for i, s in ((12, -1), (15, 1)):
            p0 = V(.42 * s, 1.78, .42)
            p1 = V(.40 * s, 2.86, .18)
            p2 = V(lerp(.34, .16, ease(92.85, TMH, T)) * s, 1.95, .86)
            w[i:i + 3] = lerp(lerp(lerp(p0, p1, a), p2, c), V(.62 * s, 1.55, .50), d)
        w[3] -= .16 * (1 - c)
        return w
    x = _pride_dekat(m, T, 0, dict(marah=.5 * c, senyum=-.35, sedih=.8, mata=1.0, buka=.2 + .5 * d, tunduk=-.30 * (1 - c) + .15 * c, mahkota=True, polos=c >= .02), v, .5)
    S = TINGGI[0]
    if t < 0 and c > .02:                                                      # mahkota di antara kedua tangannya
        h = AT + V(0, 0, PRK) + S * (lerp(V(0, 2.95, .10), V(0, 2.02, .92), c) - V(0, 1.35, 0)) + V(0, 1.35, 0)
        w = lerp(1.0, .72, ease(92.85, TMH, T))
        mahkota_hitam(m, h + .015 * V(sin(47 * T), cos(41 * T), 0) * c, tilt(.25 * c), .95, w)
    if t > 0:
        r = np.random.default_rng(31).random((6, 26))
        h = AT + V(0, 0, PRK) + S * (V(0, 2.02, .92) - V(0, 1.35, 0)) + V(0, 1.35, 0)
        for i in range(26):
            q = h + V(4 * (r[0, i] - .5), 1.0 + 2.6 * r[1, i], 2.4 * (r[2, i] - .4)) * t - V(0, 4.6 * t * t, 0)
            q[1] = max(q[1], .05)
            if np.linalg.norm(q - m.eye) > 1.1:
                kotak(m, q, V(.05 + .10 * r[3, i], .05, .05 + .10 * r[4, i]), CAT if i % 3 else PIJAR, EMAS if i % 3 else 2, rot(6 * t + i) @ tilt(7 * t * r[5, i]), .012)


def mahkota_hitam(m, c, R=eye3, s=1.0, w=1.0):
    """Mahkota Pride: gelang emas dengan duri. w < 1 = tergencet kedua tangan."""
    L = R @ np.diag((w, 1, 2 - w))
    n = 23
    a = np.linspace(0, 2 * pi, n)
    for y0, y1 in ((-.08, .10),):
        q = np.array([[c + s * (L @ V(.34 * sin(b), y, .34 * cos(b))) for b in a] for y in (y0, y1)])
        N = np.array([[R @ V(sin(b), 0, cos(b)) for b in a]] * 2)
        m.add(q, CAT, EMAS, N, q, False)
        m.add(q[::-1], CAT, EMAS, -N, q[::-1], False)
        for y in (0, 1):
            for k in range(n - 1):
                m.rod(q[y, k], q[y, k + 1], .022 * s, CAT, EMAS, 6)
    for i in range(9):
        b = 2 * pi * i / 9
        tanduk(m, c + s * (L @ V(.34 * sin(b), .08, .34 * cos(b))), R @ unit(V(.16 * sin(b), 1, .16 * cos(b))), V(0, 0, 0), (.40 if i % 3 == 0 else .26) * s, .055 * s, EMAS, 4, 6, .012)
        m.ball(c + s * (L @ V(.365 * sin(b), .01, .365 * cos(b))), .035 * s, PIJAR, 2, n=8, m=6)


@di_efek
def e_pecah_mahkota12_(T, eye):
    c = AT + V(0, 2.1, PRK + 1.0)
    return X.pukulan(c, T - TMH, 1.8, X.rupa_warna((1, .16, .10), (.45, .02, .04)), None, 60, benih=7, kilat=.16, laju=1.2) + X.cincin_suar(c, T - TMH, 6, X.rupa_warna((1, .16, .10), (.45, .02, .04)), .9, .05, V(0, 0, 1))


TGG = 95.15                                                                    # jari-jari menutup


def genggam12_(m, T):
    """Sebuah tangan raksasa menutup di sekelilingnya."""
    gerhana_(m, T, .03 + .05 * denyut(TGG - .05, TGG + .4, T))
    d = ease(94.05, 94.95, T)
    n = 17.0 * ease(96.0, 98.4, T) ** 1.7
    P = AT + V(0, 0, PRK - .5)
    g = ease(94.85, TGG + .05, T)

    def v(w):
        w[12:15] = lerp(V(-.62, 1.55, .50), V(-.50, 1.05, .36), g)
        w[15:18] = lerp(V(.62, 1.55, .50), V(.50, 1.05, .36), g)
        return w
    w = v(napas(_ubah("tegak"), T, .8))
    if g > .5:                                                                 # kaki terayun saat terangkat
        w[6:9] += V(0, -.10, .12 * sin(2.4 * T)) * ease(96, 96.6, T)
        w[9:12] += V(0, -.10, -.12 * sin(2.4 * T)) * ease(96, 96.6, T)
    malaikat(m, T, P + V(0, n + .25 * g, 0), 0, w, 1.0, .5 - .42 * g, r=dict(marah=0, sedih=.9, senyum=-.3, mata=1.15, buka=.35, tunduk=-.2 * (1 - g), mahkota=True, polos=True), pedang=0.0, sayap=1.0)
    s = 5.4
    q = P + V(1.55, 1.75 + n, -1.45) + V(6.5, 11.0, -7.0) * (1 - d)
    jari_raja(m, q, V(-1, 0, 0), V(0, 0, 1), s, 0, lerp(.02, .98, g), 1)
    a = q + V(.55, .05, -.05)
    b = q + V(13, 26, -13)
    for r0, bh, vv in ((1.0, CAT, ARANG), (1.14, 3, 0)):
        m.rod(a, b, r0, bh, vv, 15)
    e = unit(b - a)
    x = unit(np.cross(e, V(0, 1, 0)))
    y = np.cross(e, x)
    for i in range(6):                                                         # urat bara di lengannya
        c = 2 * pi * i / 6
        z = [a + e * 26 * u + 1.02 * (x * cos(c + .8 * u + .3 * sin(9 * u + i)) + y * sin(c + .8 * u + .3 * sin(9 * u + i))) for u in np.linspace(.03, 1, 12)]
        for u, k in zip(z, z[1:]):
            m.rod(u, k, .055, PIJAR, 0, 5)
    _sigrid_lutut(m, T, 1 - ease(95.4, 96.6, T), .82, dict(senyum=-.2, marah=-.1, sedih=.6, mata=1.25, buka=.4 * ease(95.2, 95.5, T), tunduk=-.35 * ease(95.6, 97.0, T)), 1.6, SGK + .5 * ease(94.9, 95.6, T))
    _pedang_lantai(m)
    bulu_hitam_(m, T, AT + V(0, 2, -.5), 26, 5)


@di_efek
def e_genggam12_(T, eye):
    c = AT + V(0, 1.8, PRK)
    m_ = X.rupa_warna((1, .16, .10), (.45, .02, .04))
    return X.debu_(AT + V(0, .35, PRK), T - TGG, 1.7, T, 2) + X.cincin_suar(c, T - TGG, 6, m_, .8, .05, V(0, 0, 1)) + X.debu_(AT + V(0, .35, PRK), T - 96.15, 1.5, T, 3)


# ############################################################ adegan 10: segel menjadi debu, sang raja bangkit
RZ = V(0, -30.0, -72.0)                                                        # kaki sang raja, jauh di balik kuil
S_R = 27.0
TDB = 98.95                                                                    # batu mulai luruh


def kuil_malam(m, T, bara_=1.0, cahaya=.05, pusat=None):
    m.uniforms["glint"], m.uniforms["flash"], m.uniforms["burst"], m.uniforms["tm"] = 0.0, cahaya, tuple(BT5 + V(0, 3.5, 3) if pusat is None else pusat), T
    kubah(m, 2)
    awan_(m, T)


def _debu_segel(m, T, k, n=150):
    """Batu segel terurai menjadi butir-butir yang terbang berpusar ke atas."""
    q = np.random.default_rng(19).random((6, n))
    for i in range(n):
        t0 = TDB - .1 + 1.25 * (1 - q[1, i]) ** 1.1
        t = T - t0
        if t < 0 or t > 2.6:
            continue
        a = 2 * pi * q[0, i] + 1.5 * t
        R = (1.9 - .9 * q[1, i]) * (1 + .55 * t)
        p = BT5 + V(R * sin(a), .9 + 5.6 * q[1, i] + .4 * t + 1.7 * t * t, .72 * R * cos(a))
        g = (.10 + .17 * q[2, i]) * min(1, t / .16) * (1 - ease(1.7, 2.6, t))
        if g > .01 and np.linalg.norm(p - m.eye) > 1.5:
            if i % 4:
                bola(m, p, g * V(1, .8, .9), CAT, rot(4 * t + i) @ tilt(3 * t), .018, (27, 12, 29)[i % 3], 7, 5)
            else:
                m.ball(p, .5 * g, PIJAR, 0, n=8, m=6)


def debu12_(m, T):
    """Jauh di sana, segel itu berubah menjadi debu."""
    k = ease(TDB, 100.35, T)
    kuil_malam(m, T, 1, .05 + .05 * k)
    if k < .985:                                                               # batunya menipis dari atas sampai habis
        h = 1 - k
        g = .03 * (T > 98.2) * (1 - k)
        c = BT5 + V(g * sin(59 * T), .90 - 6.6 * k ** 1.15, g * cos(53 * T))
        batu5(m, T, c, 1.0 - .10 * k, 4.9, 1.0, .1, 2)
        if c[1] > -3.6:                                                        # lubangnya turun bersama batu sampai tertelan pelataran
            _retak_besar(m, T, C_MATA + c - BT5 - V(0, .9, 0), 1.0)
            lubang11(m, T, 1.0, c[1] - .9)
    _debu_segel(m, T, k)
    for i in range(9):                                                         # kepulan yang menutup garis runtuhnya
        a = 2 * pi * i / 9
        y = lerp(6.8, .9, k)
        g = .85 * sin(pi * min(1, max(0, (T - TDB + .15) / 1.9))) ** .7
        if g > .05:
            gumpalan(m, BT5 + V(0, y, 0) + V(2.0 * sin(a + .5 * T), .3 * sin(2 * i + T), 1.6 * cos(a + .5 * T)), .95 * g, i, T, ((12, 27), (27, 45))[i % 2])
    _guru(m, T, 1, 1, dict(sedih=.7, mata=1.35, buka=.5 * ease(99.2, 99.6, T)))
    bara_api(m, T, BT5 + V(0, 1, 2), 3.8, 80, 9, .5, 4, 2, .06)


@di_efek
def e_debu12_(T, eye):
    return X.debu_(BT5 + V(0, .9, 1), T - TDB - .2, 3.6, T, 2) + X.tersedot(BT5 + V(0, 9, -2), T, 5.5, X.rupa_warna((1, .16, .10), (.45, .02, .04)), 50, .8, kuat=.7 * ease(99.2, 100.2, T))


_VR0 = _ubah("tegak", condong=(.10, 0), kiri=(-.95, 1.30, .35), kanan=(.95, 1.30, .35))
_VR1 = _ubah("panggil", condong=(-.10, 0), kiri=(-1.25, 2.30, .55), kanan=(1.25, 2.30, .55))


def _raja_besar(m, T, y, v, r, o=None):
    return raja_(m, .55 * T, (KL + RZ if o is None else o) + V(0, y, 0), 0, v, 0, dict(dict(kibar=.5), **r), S_R)


def _pusaran(m, T, c, r0=22.0, h=62.0, n=34, k=1.0):
    """Awan debu raksasa berputar mengelilingi tubuhnya."""
    q = np.random.default_rng(23).random((4, n))
    for i in range(n):
        a = 2 * pi * q[0, i] + .55 * T * (1.2 - .5 * q[1, i])
        R = r0 * (.75 + .6 * q[2, i])
        p = c + V(R * sin(a), h * q[1, i] - 2, .8 * R * cos(a))
        g = (3.0 + 4.0 * q[3, i]) * k * (1 - .45 * q[1, i])
        if g > .2 and np.linalg.norm(p - m.eye) > 12 + 2 * g:
            gumpalan(m, p, g, i, T, ((29, 27), (43, 29), (27, 43))[i % 3])


def _kawah(m, T):
    """Bekas segel: lubang merah di pelataran."""
    q = np.array([[BT5 + V(r * 2.3 * sin(a), .93, r * 1.7 * cos(a)) for a in np.linspace(0, 2 * pi, 25)] for r in (.02, 1)])
    m.add(q, PIJAR, 2, np.broadcast_to(up, q.shape), q, False)
    m.add(q[::-1], PIJAR, 2, np.broadcast_to(up, q.shape), q[::-1], False)


def bangkit12_(m, T):
    """Sesuatu sebesar gunung berdiri di balik kuil."""
    k = float(PchipInterpolator([100.3, 101.0, 103.0, 104.2], [0, .08, .86, 1.0])(T))
    kuil_malam(m, T, 1, .05 + .05 * k)
    b = ease(102.2, 102.9, T)
    _raja_besar(m, T, lerp(-74, 0, k), napas(lerp(_VR0, _VR1, ease(101.6, 103.6, T)), .7 * T, .5), dict(mata=.02 + 1.1 * b, buka=.2 * b, tunduk=.24, marah=.8))
    _pusaran(m, T, KL + RZ, 26, 60, 34, ease(100.2, 101.4, T) + .25)
    _kawah(m, T)
    _guru(m, T, 1, 1, dict(sedih=.7, mata=1.35, buka=.5))
    bara_api(m, T, KL + V(0, 1, 2), 12, 120, 14, .5, 4, 2, .08)


@di_efek
def e_bangkit12_(T, eye):
    m_ = X.rupa_warna((1, .16, .10), (.45, .02, .04))
    return X.dinding_kejut(BT5 + V(0, .95, 0), T - 100.75, m_, 10, 2.6, 1.2) + X.suar_diam(KL + RZ + V(0, 60, 10), 26, m_, .35 * ease(102.2, 103.0, T))


def semua12_(m, T):
    """Kalian membawakan semuanya kepadaku."""
    kuil_malam(m, T, 1, .10, KL + RZ + V(0, 40, 20))
    b = bicara(T)
    v = napas(lerp(_VR1, _VR0, ease(103.9, 105.2, T)), .7 * T, .5)
    _raja_besar(m, T, 0, v, dict(mata=1.12, buka=.95 * b, tunduk=.24 - .06 * b, marah=.9, senyum=.4, toleh=.06 * sin(.8 * T)))
    _pusaran(m, T, KL + RZ + V(0, 0, -34), 40, 90, 30, 1.0)
    bara_api(m, T, KL + RZ + V(0, 38, 14), 26, 110, 34, .5, 4, 2, .20)


TJT = 109.62                                                                   # sang raja mendarat


def turun12_(m, T):
    """Ia mendarat di hadapan semua pasukan."""
    t = T - TJT
    senja12(m, T, (0, 0, -30), .04 + .14 * denyut(-.02, .5, t), 1.0)
    u = np.clip((T - 107.9) / (TJT - 107.9), 0, 1)
    y = 92 * (1 - u ** 2.0)
    v = kunci_pose((107, "udara"), (109.2, "udara"), (TJT + .05, _ubah("jongkok", kanan=(.62, .55, .60), arah=(.1, -.2, .9))), (110.0, _ubah("jongkok", kanan=(.62, .55, .60), arah=(.1, -.2, .9))), (111.2, _ubah("tegak", condong=(.12, 0), kiri=(-.95, 1.30, .40), kanan=(.95, 1.30, .40))))(T)
    _raja_besar(m, T, y, v, dict(mata=1.12, buka=.3 + .5 * ease(110.2, 110.6, T), tunduk=.20, marah=1.0), V(0, 0, -62))
    # pasukan membelakangi kamera, menengadah, lalu terhuyung oleh gelombang
    r = np.random.default_rng(15).random((3, 260))
    p = np.stack((-19 + 38 * r[0], 0 * r[0], 6 - 32 * r[1]), 1)
    p = p[lapang("turun12_", p, 2.0, .4, 7.0)]
    g = ease(0, .35, t - .012 * 0) if t > 0 else 0
    for j, s in enumerate(("sam", "nin", "dwarf", "elf", "sam", "nin")):
        i = np.arange(len(p)) % 6 == j
        d = np.array([ease(.018 * (q[2] + 34), .018 * (q[2] + 34) + .35, t) if t > 0 else 0.0 for q in p[i]])
        bala7(m, s, p[i] + np.stack((0 * d, 0 * d, 1.1 * d), 1), pi, "siaga", T, 60 + j, 9, 2.2)
    if t > 0:
        k = ease(0, .9, t)
        n = 40
        for i in range(n):                                                     # dinding debu menyapu ke arah kita
            a = -1.15 + 2.3 * i / (n - 1)
            R = lerp(6, 46, k)
            q = V(0, 0, -62) + V(R * sin(a), 1.4 + .8 * sin(3 * i), R * cos(a))
            if np.linalg.norm(q - m.eye) > 9:
                gumpalan(m, q, (2.2 + 1.2 * sin(2.3 * i)) * (.5 + .7 * k), i, T, ((29, 27), (45, 27))[i % 2])
        serpih(m, V(0, 1, -52), t, 40, 17, 41, 1.6, 27, .2, (0, 6, 8))
    bara_api(m, T, V(0, 2, -14), 16, 90, 14, .6, 4, 2, .08)


@di_efek
def e_turun12_(T, eye):
    m_ = X.rupa_warna((1, .16, .10), (.45, .02, .04))
    c = V(0, 1.0, -56)
    return X.ledakan_(c, T - TJT, 12, T, False, 3) + X.dinding_kejut(V(0, .1, -58), T - TJT, m_, 58, 7.0, 1.5) + X.cincin_suar(c + V(0, 3, 0), T - TJT, 44, m_, 1.1, .04, V(0, 1, 0))


def tamat12_(m, T):
    """Gelap. Mata sang raja menatap sebentar."""
    suasana(m, T, GL10, 0.0, 0.0)
    q = roundmesh(25, 13)
    m.add(m.eye + 30 * q, PIJAR, 9, -q, q)
    u = ease(110.95, 111.10, T) * (1 - ease(112.3, 112.5, T))
    for d in (-1, 1):
        mata_raja(m, T, GL10 + V(1.05 * d, .9, 0), u, .62, (0, 0), roll(.30 * d))


S1 = (
    bidik("cuplikan12_", di(GL10, (0, (0, .9, 8.4), (0, .9, 0), 46, 0), (2, (0, .9, 8.3), (0, .9, 0), 46, 0), (3.5, (0, .9, 8.2), (0, .9, 0), 46, 0)), "segel10", tuple(GL10), 12, .06),
    bidik("dosa12_", lembut(di(MP, (0, (-4.8, 1.8, ZD + 4.4), (-3.2, 2.0, ZD), 50, -3), (.9, (-.6, 1.6, ZD + 5.0), (.2, 2.1, ZD), 51, 0), (1.84, (3.2, 1.7, ZD + 4.8), (3.2, 2.1, ZD), 50, 3))), "depan12", (0, 0, ZD), 24, .05),
    bidik("pemimpin12_", lembut(di(MP, (1.8, (4.6, 1.8, ZP - 4.4), (3.4, 2.0, ZP), 50, 3), (2.5, (.6, 1.6, ZP - 5.0), (0, 2.1, ZP), 51, 0), (3.24, (-3.0, 1.7, ZP - 4.8), (-2.8, 2.1, ZP), 50, -3))), "balik11", (0, 0, ZP), 24, .05),
    bidik("aturan12_", lembut(di(MP, (3.2, (2.6, 13.5, 1.0), (0, .4, -8.8), 56, 4), (4.1, (1.6, 11.2, 1.6), (0, .7, -8.9), 56, 1), (5.02, (.6, 8.6, 2.4), (0, 1.0, -9.0), 56, -2))), "depan12_", (0, 0, -8.6), 30, .05),
    bidik("balik12_", lembut(di(MP, (4.98, (-1.9, 1.5, ZP - 3.5), (-.2, 1.9, ZP), 48, -3), (6.0, (-.6, 1.6, ZP - 4.0), (.1, 1.9, ZP), 49, 0), (7.04, (.7, 1.8, ZP - 4.4), (.2, 2.0, ZP), 49, 2))), "balik11", (0, 0, ZP), 20, .06),
    bidik("ren12_", lembut(di(MP, (7.0, (-.2, 2.0, ZP - 3.6), (-.85, 2.2, ZP), 45, 3), (8.8, (-.7, 2.1, ZP - 3.2), (-.92, 2.3, ZP), 44, 1), (11.42, (-1.3, 2.15, ZP - 2.9), (-.92, 2.3, ZP), 44, -2))), "balik11_", (0, 0, ZP), 18, .07),
    bidik("pecah12_", lembut(di(MP, (11.38, (.4, 2.4, .6), (0, 2.0, ZD), 50, -2), (12.6, (.2, 2.2, .8), (0, 2.8, ZD), 52, 0), (13.2, (.1, 2.0, 1.6), (0, 4.6, ZD), 56, 1), (14.46, (0, 1.8, 3.4), (0, 7.0, ZD), 60, 3))), "depan12", (0, 0, ZD + 2), 34, .05),
)
S2 = (
    bidik("naga12_", lembut(di(MP, (14.42, (2.4, 1.5, .2), (0, 6.0, -15), 60, 4), (15.3, (1.6, 1.4, .8), (0, 7.8, -15), 61, 0), (16.22, (.6, 1.4, 1.6), (.4, 8.6, -14), 62, -3))), "depan12", (0, 0, -12), 40, .04),
    bidik("ular12_", lembut(di(MP, (16.18, (-2.8, 1.5, -.6), (0, 4.6, -14), 60, -4), (17.4, (-1.8, 1.5, -.6), (0, 6.6, -13.6), 60, 0), (18.82, (-.6, 1.8, -1.0), (0, 7.8, -13.2), 58, 3))), "depan12_", (0, 0, -12), 38, .05),
    bidik("mulut12_", lembut(di(MP, (18.78, (2.4, 1.4, -.4), (0, 4.0, -15), 60, 3), (19.9, (1.8, 1.4, 0), (0, 4.4, -13), 60, 0), (21.02, (1.2, 1.5, .6), (0, 4.8, -11.5), 61, -3))), "depan12", (0, 0, -11), 36, .05),
    bidik("beruang12_", lembut(di(MP, (20.98, (-2.6, 1.6, .2), (0, 3.4, -14), 58, -3), (21.8, (-1.9, 1.7, .2), (0, 4.2, -14), 59, 0), (22.78, (-1.2, 1.8, .2), (0, 5.2, -14), 59, 2))), "depan12_", (0, 0, -12), 38, .05),
    bidik("laba12_", lembut(di(MP, (22.74, (2.4, 1.6, 0), (0, 7.4, -15), 60, 4), (23.9, (1.6, 1.6, 0), (0, 5.8, -14.5), 60, 0), (25.24, (.4, 1.7, -.6), (0, 5.4, -14), 58, -3))), "depan12", (0, 0, -12), 38, .05),
    bidik("malaikat12_", lembut(di(MP, (25.2, (.4, 2.3, -6.6), (0, 3.4, -12), 48, -2), (26.6, (.2, 2.0, -5.6), (0, 4.2, -12), 52, 0), (27.4, (0, 1.6, -3.0), (0, 5.2, -12), 58, 1), (29.44, (-.4, 1.4, -.6), (0, 5.8, -12), 60, 3))), "depan12_", (0, 0, -10), 34, .05),
    bidik("pintu12_", lembut(di(MP, (29.4, (1.6, 4.4, 5.4), (0, 2.4, -14), 58, 3), (30.3, (.8, 3.4, 2.4), (0, 2.3, -15), 60, 0), (31.66, (0, 2.4, -6.5), (0, 2.2, -18), 64, -2))), "depan12", (0, 0, -11), 36, .05),
)
SHOTS = S1 + S2
S3 = (
    bidik("mimpi12_", lembut(di(RM, (31.62, (1.8, 2.6, 3.4), (-.05, 2.3, -5), 56, 3), (33.4, (1.9, 2.5, 3.0), (.1, 2.3, -5), 55, 0), (35.74, (2.1, 2.4, 2.6), (.35, 2.2, -4), 54, -2))), "mimpi12", tuple(RM + V(0, 0, -4)), 28, .05),
    bidik("rindu12_", lembut(di(RM, (35.7, (5.0, 2.4, -.5), (0, 1.95, -.60), 46, -3), (37.2, (4.6, 2.35, -.6), (0, 1.95, -.58), 45, 0), (38.98, (4.1, 2.3, -.7), (0, 1.98, -.5), 45, 2))), "balik11", tuple(RM), 16, .07),
    bidik("bakar12_", lembut(di(KM, (38.94, (-1.6, 1.7, 10.6), (0, 3.2, 1.0), 57, -4), (39.9, (-.8, 1.7, 11.0), (0, 3.2, 1.0), 57, 0), (41.0, (-.3, 1.7, 11.4), (0, 2.9, 2), 56, 1), (42.34, (.2, 1.8, 11.8), (0, 2.5, 4), 54, 2))), "mimpi12", tuple(KM + V(0, 0, 2)), 26, .05),
)
S4 = (
    bidik("tidur12_", lembut(di(LS, (42.3, (2.2, 2.0, 11.8), (0, 3.6, -4), 56, 4), (43.6, (1.4, 2.0, 10.4), (0, 3.4, -4), 55, 1), (45.04, (.5, 1.9, 9.2), (0, 3.0, -3), 54, -1))), "tidur12", tuple(LS + V(0, 0, -2)), 34, .05),
    bidik("langkah12_", lembut(di(LS, (45.0, (7.4, 1.5, 3.4), (0, 1.9, 2.6), 50, -4), (46.4, (7.0, 1.6, 2.8), (0, 2.0, 1.7), 50, -1), (47.6, (6.6, 1.7, 2.0), (0, 2.1, .85), 50, 1), (48.54, (6.3, 1.8, 1.7), (0, 2.2, .55), 50, 3))), "tidur12", tuple(LS + V(0, 0, 1)), 22, .06),
    bidik("nasi12_", lembut(di(MT, (48.5, (3.7, 2.1, 6.9), (.35, 2.3, -2.5), 57, 4), (49.6, (3.5, 2.0, 6.4), (.4, 2.2, -1.6), 57, 0), (50.9, (3.2, 1.9, 5.9), (.4, 2.1, -1.2), 57, -2))), "gurun12", tuple(MT + V(0, 0, -1)), 28, .05),
    bidik("suap12_", lembut(di(MT, (50.86, (.8, 2.0, 7.8), (-.1, 1.7, -.6), 50, -3), (52.0, (.3, 2.0, 7.3), (-.1, 1.7, -.6), 50, 0), (53.04, (-.2, 2.0, 6.9), (-.1, 1.7, -.6), 49, 2))), "gurun12", tuple(MT), 18, .06),
    bidik("napas12_", lembut(di(BN, (53.0, (2.6, 1.7, 5.2), (-.3, 3.4, -5), 58, 4), (54.3, (2.0, 1.7, 4.8), (-.3, 3.3, -4), 57, 0), (55.78, (1.5, 1.7, 4.4), (-.2, 3.2, -3), 56, -2))), "naga12", tuple(BN + V(0, 0, -3)), 28, .05),
    bidik("mahkota12_", lembut(di(BN, (55.74, (-7.8, 2.5, .9), (.1, 2.2, -1.6), 54, -3), (57.0, (-7.7, 2.4, .5), (.1, 2.05, -1.45), 53, 0), (58.24, (-7.4, 2.3, .1), (.1, 1.95, -1.4), 53, 2))), "naga12", tuple(BN + V(0, 0, -2)), 26, .05),
)
S5 = (
    bidik("cekik12_", lembut(di(SW, (58.2, (5.4, 1.6, .7), (.1, 2.3, -2.9), 58, 5), (59.3, (5.0, 1.7, 0), (.1, 2.5, -3.1), 57, 0), (60.98, (4.6, 1.8, -.5), (.1, 2.6, -3.1), 56, -3))), "rawa12", tuple(SW + V(0, 0, -3)), 24, .05),
    bidik("ibu12_", lembut(di(SW, (60.94, (3.9, 2.5, -5.2), (-.75, 2.35, -1.35), 50, 3), (62.0, (3.6, 2.5, -4.9), (-.95, 2.35, -1.3), 50, 0), (63.28, (3.3, 2.5, -4.6), (-1.0, 2.35, -1.3), 50, -2))), "rawa12", tuple(SW), 18, .06),
    bidik("lepas12_", lembut(di(SW, (63.24, (4.9, 2.3, -4.0), (0, 2.3, -2.35), 50, -3), (65.0, (4.7, 2.3, -3.6), (0, 2.3, -2.4), 50, 0), (66.84, (5.0, 2.3, -2.9), (0, 2.1, -2.7), 53, 2))), "rawa12", tuple(SW + V(0, 0, -2)), 20, .06),
    bidik("lutut12_", lembut(di(MP, (66.8, (-4.0, 2.0, -3.4), (-1.8, 1.6, -9.2), 52, -3), (68.9, (.2, 1.9, -2.9), (.6, 1.6, -9.2), 53, 0), (71.4, (4.2, 2.0, -3.3), (2.8, 1.6, -9.3), 52, 3))), "depan12", (0, 0, -9), 24, .05),
)
LAMBAT.update(tebas12_=((72.9, 1.0), (74.95, 1.0), (75.02, .35), (75.45, .35), (75.6, 1.0)))
TKR = 110.1
S6 = (
    bidik("kalah12_", lembut(di(AT, (71.35, (3.9, .9, 7.6), (.5, 3.0, -1.0), 58, 5), (72.2, (3.6, 1.0, 7.3), (.5, 2.9, -.8), 57, 1), (72.94, (3.3, 1.1, 7.0), (.4, 2.7, -.6), 56, -2))), "gerhana12", tuple(AT), 24, .05),
    bidik("tebas12_", lembut(di(AT, (72.9, (7.0, 1.7, 1.6), (0, 2.1, .1), 55, -4), (74.2, (6.8, 1.7, 1.0), (0, 2.1, .5), 55, 0), (75.88, (6.6, 1.8, .2), (0, 1.9, 1.25), 56, 3))), "gerhana12_", tuple(AT), 24, .05),
    bidik("berlutut12_", lembut(di(AT, (75.84, (6.0, 1.8, 5.2), (0, 2.1, .7), 56, 3), (77.4, (5.9, 1.8, 4.6), (0, 2.0, .8), 56, 0), (78.94, (5.8, 1.7, 4.0), (0, 1.9, .8), 56, -2))), "gerhana12", tuple(AT), 24, .05),
    bidik("tangan12_", lembut(di(AT, (78.9, (5.6, 1.6, .2), (0, 1.5, 1.7), 46, -2), (79.9, (5.3, 1.6, .3), (0, 1.5, 1.6), 45, 0), (80.88, (5.0, 1.6, .4), (0, 1.5, 1.5), 45, 1))), "balik11", tuple(AT + V(0, 0, 1)), 18, .06),
    bidik("dulu12_", lembut(di(AT, (80.84, (1.5, 1.7, -1.9), (0, 1.65, 2.2), 45, -2), (83.0, (1.25, 1.65, -1.7), (0, 1.65, 2.2), 44, 0), (85.34, (1.0, 1.65, -1.5), (0, 1.65, 2.2), 43, 2))), "balik11", tuple(AT + V(0, 0, 2)), 14, .06),
    bidik("hampir12_", lembut(di(AT, (85.3, (6.6, 1.9, 1.9), (0, 1.75, 1.35), 50, 3), (87.3, (6.2, 1.85, 1.7), (0, 1.7, 1.35), 49, 0), (89.34, (5.7, 1.8, 1.5), (0, 1.7, 1.3), 48, -2))), "gerhana12_", tuple(AT), 18, .06),
    bidik("rajaku12_", lembut(di(AT, (89.3, (-1.5, 1.6, 4.4), (0, 2.35, .1), 48, -3), (90.6, (-1.2, 1.6, 4.1), (0, 2.35, .1), 47, 0), (92.08, (-.9, 1.6, 3.8), (0, 2.35, .1), 46, 2))), "gerhana12", tuple(AT), 16, .06),
    bidik("pecah_mahkota12_", lembut(di(AT, (92.04, (1.4, 2.2, 3.9), (0, 2.45, .1), 48, 2), (93.0, (1.2, 2.1, 3.7), (0, 2.35, .1), 47, 0), (94.14, (1.0, 1.9, 4.3), (0, 2.25, .1), 52, -3))), "gerhana12", tuple(AT), 16, .06),
    bidik("genggam12_", lembut(di(AT, (94.1, (-7.4, 1.2, 4.8), (0, 2.9, .9), 57, -5), (95.6, (-7.0, 1.2, 4.5), (0, 2.8, .9), 57, 0), (97.84, (-6.6, 1.3, 4.2), (.8, 6.2, .5), 62, 4))), "gerhana12", tuple(AT), 30, .05),
)
S7 = (
    bidik("debu12_", lembut(di(BT5, (97.8, (1.0, 2.4, 14.8), (-.5, 3.4, 0), 54, -3), (99.0, (.7, 2.3, 14.4), (-.5, 3.7, 0), 55, 0), (100.44, (.4, 2.1, 14.4), (-.4, 4.9, -1), 58, 3))), "segel10", tuple(BT5 + V(0, 0, 3)), 26, .05),
    bidik("bangkit12_", lembut(di(KL, (100.4, (-3.4, 1.3, 14.5), (0, 16, -40), 62, 4), (102.0, (-2.6, 1.3, 13.8), (0, 20, -40), 63, 0), (103.9, (-1.8, 1.4, 13.2), (0, 23, -40), 64, -3))), "raja12", tuple(KL), 60, .04),
    bidik("semua12_", lembut(di(KL + RZ, (103.85, (18, 64, 88), (0, 82, 0), 48, -4), (105.6, (12, 64, 82), (0, 82, 0), 47, 0), (107.74, (6, 64, 76), (0, 82.5, 0), 46, 3))), "raja12", tuple(KL + RZ + V(0, 40, 0)), 120, .04),
    bidik("turun12_", lembut(di(MP, (107.7, (1.6, 1.8, 10.5), (0, 33, -40), 77, -4), (109.2, (1.0, 1.7, 10.0), (0, 34, -40), 78, 0), (110.94, (.3, 1.6, 9.4), (0, 36, -40), 78, 4))), "raja12", (0, 0, -8), 60, .05),
    bidik("tamat12_", lembut(di(GL10, (110.9, (0, .9, 9.0), (0, .9, 0), 50, 0), (112.0, (0, .9, 8.8), (0, .9, 0), 50, 0), (113.24, (0, .9, 8.6), (0, .9, 0), 50, 0))), "segel10", tuple(GL10), 12, .1),
)
SHOTS = S1 + S2 + S3 + S4 + S5 + S6 + S7


ISI = {s.name: globals()[s.name] for s in SHOTS}


def animate(m, t):
    ISI[m.shot](m, waktu(m.shot, t - GESER[m.shot]))


_BATAS = sorted((s.start if hasattr(s, "start") else s[1], s.name) for s in SHOTS)


def _efek(t, eye):
    n = [b for a, b in _BATAS if a <= max(t, 0) + 1e-6][-1]                    # sampel kabur gerak gambar pertama bisa jatuh sebelum detik 0
    t = max(t, 0)
    return EFEK[n](waktu(n, t - GESER[n]), eye) if n in EFEK else []


X.pasang(_efek)
CUES = [(1.02, "thump"), (2.1, "thump"), (16.12, "thump"), (24.55, "thump"), (33.05, "thump"), (42.92, "thump"), (49.28, "thump"), (50.68, "thump"), (56.85, "thump"), (62.45, "thump"), (76.95, "thump"), (77.72, "thump"), (78.55, "crack"), (78.55, "thump"), (96.55, "crack"), (96.55, "thump"), (98.65, "thump"), (102.45, "crack"), (104.25, "thump"), (106.05, "thump"), (113.12, "crack"), (113.12, "thump")]   # ski, wind, rumble tidak dipakai (desis)


scene = Scene(length=116.7, fps=30, music=0.0, audio_start=0, shots=SHOTS, world=dunia, animate=animate, cast=tuple(K_.SPEC[k] for k in ("ren", "kaito", "guru", "lin")), shader=(Path(__file__).resolve().parent / "salju.glsl").read_text(encoding="utf-8"), cues=CUES)
