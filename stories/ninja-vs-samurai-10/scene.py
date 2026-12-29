"""The Last War Between Ninja and Samurai (Part 10): suku binatang diadu domba oleh Envy. Cerita fiksi, serius.
Tempat: sungai padang liar RV (0,0,0), medan perang lama LM, bukit fajar BK, kuil segel KL."""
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
# ############################################################ Part 10: padang liar suku binatang
import monster as M_  # noqa: E402
from langit import *  # noqa: E402,F403
from monster import _bulu, _cetak_g  # noqa: E402

SUNS.update(siang10=((0.45, 0.62, 0.64), 0.40, 0.0), siang10_=((-0.45, 0.62, -0.64), 0.40, 0.0), senja10=((0.52, 0.50, 0.69), 0.80, 0.10), senja10_=((-0.52, 0.50, -0.69), 0.80, 0.10), duka10=((-0.50, 0.48, 0.72), 0.75, 0.50), duka10_=((0.50, 0.48, -0.72), 0.75, 0.50), badai10=((-0.42, 0.55, 0.72), 0.35, 0.60), badai10_=((0.42, 0.55, -0.72), 0.35, 0.60), lama10=((0.46, 0.50, 0.73), 0.85, 0.42), subuh10=((0.55, 0.42, 0.72), 0.62, 0.0), subuh10_=((-0.55, 0.42, -0.72), 0.62, 0.0), segel10=((0.40, 0.55, 0.73), 0.25, 0.92))
RV, LM, BK = V(0, 0, 0), V(1000.0, 0, 0), V(-1000.0, 0, 0)                      # sungai, medan perang lama, bukit saat fajar
TANAH10, LB = 9.0, 7.0                                                          # bahan tanah, setengah lebar sungai


def _cx(z):
    """Garis tengah sungai: lurus di dekat pusat cerita, berkelok di kejauhan."""
    z = np.asarray(z, float)
    u = np.clip((np.abs(z) - 42) / 40, 0, 4)
    return np.where(z < 0, 1, -1) * 13 * u * u / (1 + .5 * u) * np.cos(.55 * u)


def tanah(x, z):
    """Tinggi tanah padang."""
    x, z = np.asarray(x, float), np.asarray(z, float)
    d = np.abs(x - _cx(z))
    t = np.clip((d - LB + .2) / 3.2, 0, 1)
    h = -.55 + 1.35 * t * t * (3 - 2 * t) - 13.0 * np.clip((LB - .9 - d) / .8, 0, 1)   # palung sungai, supaya bayangan di air tidak tertutup tanah
    f = np.clip((d - 24) / 50, 0, 1)
    return h + f * (3.2 * np.sin(.045 * x + .8) * np.cos(.038 * z) + 2.6 * f)


def di_tanah(p):
    """Letakkan titik-titik (N,3) di permukaan tanah."""
    p = np.atleast_2d(np.asarray(p, float)).copy()
    p[:, 1] = tanah(p[:, 0], p[:, 2])
    return p


@lru_cache(None)
def _akasia(j):
    q = np.random.default_rng(40 + j).random((4, 8))

    def g(m):
        p = V(0, -.03, 0)
        puncak = []
        for i in range(3):
            e = p + V(.10 * (q[0, i] - .5), .20, .10 * (q[1, i] - .5))
            m.rod(p, e, .036 - .006 * i, CAT, 32, 7)
            m.rod(p, e, .044 - .006 * i, 3, 0, 7)
            p = e
        for i in range(5):
            a = 2 * pi * i / 5 + q[2, i]
            e = p + V(.30 * sin(a), .22 + .10 * q[3, i], .30 * cos(a))
            m.rod(p - V(0, .06, 0), e, .016, CAT, 32, 6)
            m.rod(p - V(0, .06, 0), e, .023, 3, 0, 6)
            puncak.append(e)
        for i, e in enumerate(puncak + [p + V(0, .34, 0)]):
            w = (.27 + .08 * q[0, i]) * (1.25 if i == 5 else 1)
            bola(m, e + V(0, .03, 0), V(w, .055, w), CAT, garis=.010, v=(53, 22, 23)[(i + j) % 3], n=13, b=7)
            bola(m, e + V(.05, .065, .02), V(.7 * w, .045, .7 * w), CAT, garis=0, v=(23, 53, 23)[(i + j) % 3], n=11, b=6)
    return Cetakan(g)


@lru_cache(None)
def _rumput(j):
    q = np.random.default_rng(60 + j).random((3, 9))

    def g(m):
        for i in range(7):
            a = 6.28 * q[0, i]
            tanduk(m, V(.10 * sin(a), -.05, .10 * cos(a)), unit(V(.55 * sin(a), 1, .55 * cos(a))), V(.35 * (q[1, i] - .5), -.12, .2 * (q[2, i] - .5)), .55 + .55 * q[1, i], .035, (25, 2, 20, 10, 23)[(i + j) % 5], 4, 4, 0)
    return Cetakan(g)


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


def bidang_tanah(m, o, xs, zs, tinggi, v=TANAH10):
    X, Z = np.meshgrid(np.asarray(xs, float), np.asarray(zs, float))
    q = np.stack((X, tinggi(X, Z), Z), -1) + o
    n = K_.normals(q, False)
    if n[2, 2, 1] < 0:
        q = q[:, ::-1]
        n = K_.normals(q, False)
    m.add(q, 248, v, n, q, False)


def pondok_jerami(m, c, s=1.0, yaw=0.0, warna=10, benih=0):
    """Rumah bundar beratap jerami."""
    R = rot(yaw)
    putar(m, c, s * np.array([1.9, 1.9, 1.8, 1.8]), s * np.array([-.4, .1, 1.7, 1.9]), CAT, 26 if benih % 2 else 50, R, garis=.05, n=19)
    putar(m, c, s * np.array([2.65, 2.55, 1.7, .7, .02]), s * np.array([1.55, 1.70, 2.7, 3.7, 4.25]), CAT, warna, R, garis=.06, n=19)
    putar(m, c, s * np.array([2.25, 2.10]), s * np.array([2.12, 2.30]), CAT, 14, R, garis=0, n=19)
    kotak(m, c + s * (R @ V(0, .75, 1.72)), s * V(1.0, 1.6, .28), HITAM, 0, R, 0)
    m.rod(c + V(0, 4.1 * s, 0), c + V(0, 5.0 * s, 0), .06 * s, CAT, 14, 6)


def tenda_serigala(m, c, s=1.0, yaw=0.0, benih=0):
    """Tenda kulit runcing dengan tiang bersilang."""
    R = rot(yaw)
    putar(m, c, s * np.array([2.2, 2.05, 1.1, .22]), s * np.array([-.3, .1, 2.4, 4.2]), CAT, (27, 16, 12)[benih % 3], R, garis=.06, n=9)
    putar(m, c, s * np.array([1.83, 1.60]), s * np.array([.72, 1.22]), CAT, 28, R, garis=0, n=9)
    for i in range(4):
        a = 1.57 * i + .4
        m.rod(c + s * V(.25 * sin(a), 3.6, .25 * cos(a)), c + s * V(-.55 * sin(a), 5.1, -.55 * cos(a)), .05 * s, CAT, 14, 5)
    q = c + s * (R @ V(0, .85, 2.02))
    bola(m, q, s * V(.55, .95, .22), HITAM, R @ tilt(-.42), 0, 0, 11, 8)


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


def _di_sungai():
    xs = np.unique(np.concatenate((np.linspace(-230, -34, 30), np.linspace(-34, 34, 69), np.linspace(34, 230, 30))))
    return xs, np.unique(np.concatenate((np.linspace(-270, -60, 53), np.linspace(-60, 60, 61), np.linspace(60, 150, 16))))


def padang_liar(m):
    xs, zs = _di_sungai()
    bidang_tanah(m, RV, xs, zs, tanah)
    r = np.random.default_rng(101).random((6, 2600))
    # rumput: padat di dekat tepi, jarang di kejauhan
    x = np.where(r[0] < .5, -1, 1) * (LB + 2.0 + 62 * r[1] ** 1.9)
    z = -92 + 140 * r[2]
    p = di_tanah(np.stack((x + _cx(z), 0 * x, z), 1))
    ok = (np.hypot(p[:, 0] + 9.4, p[:, 2] - 2.4) > 4.6) & (np.hypot(p[:, 0] - 10.0, p[:, 2] - 2.4) > 4.6) & ~((np.abs(p[:, 0]) < 17) & (np.abs(p[:, 0]) > 10.5) & (np.abs(p[:, 2]) < 34) & (r[5] < .75))
    for j in range(5):
        i = ok & (np.arange(len(p)) % 5 == j)
        _rumput(j).taruh(m, p[i], 6.3 * r[3][i], .75 + .8 * r[4][i])
    # akasia
    q = np.random.default_rng(7).random((5, 90))
    x = np.where(q[0] < .5, -1, 1) * (30 + 150 * q[1] ** 1.3)
    z = -215 + 300 * q[2]
    p = di_tanah(np.stack((x + _cx(z), 0 * x, z), 1))
    for j in range(4):
        i = np.arange(90) % 4 == j
        _akasia(j).taruh(m, p[i], 6.3 * q[3][i], 7 + 6 * q[4][i])
    for x, z, s, j in ((-20.5, -17, 9.5, 0), (21, -24, 10.5, 1), (-23, 16, 9, 2), (23, 13, 8.5, 3), (-17, -46, 11, 1), (19, -52, 10, 2), (17.5, 33, 9, 0), (-18, 38, 10, 3)):
        _akasia(j).taruh(m, di_tanah([(x, 0, z)]), 1.3 * j, s)
    # batu merah di tepi air dan di padang
    b = np.random.default_rng(23).random((5, 120))
    x = np.where(b[0] < .5, -1, 1) * np.where(b[1] < .55, LB + .2 + 1.3 * b[2], 26 + 120 * b[2])
    z = -100 + 150 * b[3]
    p = di_tanah(np.stack((x + _cx(z), 0 * x, z), 1))
    bersih = ~((np.abs(np.abs(x) - 8.5) < 3) & (np.abs(z - 2.5) < 5))
    for j in range(6):
        i = (np.arange(120) % 6 == j) & bersih
        _batu_merah(j).taruh(m, p[i] - V(0, .12, 0), 6 * b[4][i], np.where(np.abs(x[i]) < 9.5, .45 + .5 * b[4][i], 1.2 + 2.6 * b[4][i]))
    # bukit batu raja singa di kiri, tebing serigala di kanan
    for x, z, s, j in ((-34, -38, 7.5, 1), (-41, -34, 6, 3), (-37, -44, 9, 5), (-46, -42, 7, 2), (38, -46, 8.5, 5), (45, -40, 7, 1), (42, -54, 10, 3), (33, -56, 6, 4), (-70, -95, 15, 1), (76, -110, 17, 3), (-110, -150, 24, 5), (120, -165, 26, 1), (-30, -190, 20, 3)):
        _batu_merah(j).taruh(m, di_tanah([(x, 0, z)]) - V(0, .6, 0), 1.7 * j, s)
    for i, (x, z) in enumerate(((-24, -30), (-29, -24), (-25.5, -39), (-31, -14), (-36, -26), (-28, 2), (-34, 8))):
        pondok_jerami(m, di_tanah([(x, 0, z)])[0], 1.0 + .12 * (i % 3), atan2_(-x, 6 - z), (10, 25, 20)[i % 3], i)
    for i, (x, z) in enumerate(((25, -33), (30, -27), (27, -42), (32, -16), (37, -30), (29, 1), (35, 8))):
        tenda_serigala(m, di_tanah([(x, 0, z)])[0], 1.0 + .12 * (i % 3), atan2_(-x, 6 - z), i)
    # batu pijakan di hulu
    for i in range(5):
        bola(m, V(-5.6 + 2.8 * i, -.05, -30 + .8 * sin(3 * i)), V(1.0, .34, .8), CAT, rot(i), .04, 12, 11, 7)


def atan2_(x, z):
    return float(np.arctan2(x, z))


def air(m, T, cermin=0.0):
    """Permukaan sungai. cermin 1 = hanya riak, di bawahnya bayangan."""
    z = np.linspace(-150, 70, 75)
    x = np.linspace(-1, 1, 7)
    q = np.array([[V(_cx(b) + a * (LB + 1.6), 0.0, b) for a in x] for b in z])
    n = np.broadcast_to(up, q.shape)
    if np.cross(q[1, 0] - q[0, 0], q[0, 1] - q[0, 0])[1] < 0:
        q = q[:, ::-1]
    m.add(q, SUNGAI_, 1.0 if cermin else 0.0, n, q, False)
    if cermin:
        d = q.copy()
        d[:, :, 1] = -9.0
        m.add(d, 187, 38, n, d, False)


def senja(m, T, pusat=(0, 3, 0), cahaya=.03, beku=0.0, badai=0.0):
    """Langit senja di atas sungai; beku = jangkauan es dari pusat (satuan), badai 0..1."""
    m.uniforms["glint"], m.uniforms["flash"], m.uniforms["burst"], m.uniforms["tm"] = float(np.clip(beku / 90, 0, .999)), cahaya, tuple(map(float, pusat)), T
    kubah(m, 10 + .89 * badai)


def siang(m, T, pusat=(0, 3, 0), cahaya=.02):
    suasana(m, T, pusat, cahaya, 0.0)
    kubah(m, 9)


def cermin(m, gambar, y=0.0):
    """Gambar sesuatu dua kali: aslinya, lalu bayangannya terbalik di bawah y."""
    n0, i0 = len(m.v), len(m.i)
    awal = m.count
    gambar(m)
    v = [np.array(a, "f4") for a in m.v[n0:]]
    i = [np.asarray(a) for a in m.i[i0:]]
    if not v:
        return
    v, i = np.concatenate(v), np.concatenate(i) - awal
    v[:, 1] = 2 * y - v[:, 1]
    v[:, 4] = -v[:, 4]
    m.v.append(v)
    m.i.append(i.reshape(-1, 3)[:, ::-1].ravel() + m.count)
    m.count += len(v)


def bayang_saja(m, gambar, y=0.0):
    """Hanya bayangan terbaliknya."""
    s = Mesh()
    s.eye, s.uniforms, s.air = m.eye, m.uniforms, m.air
    gambar(s)
    if not s.count:
        return
    v, i = s.pack()
    v = np.array(v, "f4")
    v[:, 1], v[:, 4] = 2 * y - v[:, 1], -v[:, 4]
    m.v.append(v)
    m.i.append(np.asarray(i).reshape(-1, 3)[:, ::-1].ravel() + m.count)
    m.count += len(v)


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


def barisan(sisi, n=60, x0=9.6, dalam=13.0, z0=-30.0, z1=12.0, benih=1, bolong=None):
    """Letak satu pasukan di tepinya: sisi -1 singa, 1 serigala."""
    q = np.random.default_rng(200 + benih + (sisi > 0)).random((3, n * 3))
    p = []
    for a, b, _ in q.T:
        c = V(sisi * (x0 + dalam * a ** 1.4), 0, z0 + (z1 - z0) * b)
        if bolong is not None and np.hypot(c[0] - bolong[0], c[2] - bolong[1]) < bolong[2]:
            continue
        if all(np.hypot(c[0] - e[0], c[2] - e[2]) > 1.35 for e in p):
            p.append(c)
        if len(p) == n:
            break
    return di_tanah(np.array(p))


def dua_pasukan(m, T, gerak=("siaga", "siaga"), n=62, z0=-34.0, z1=12.0, bolong=(None, None), dekat=11.0, sela=3.2, panji=True):
    for k, (d, j) in enumerate(((-1, "singa"), (1, "serigala"))):
        p = barisan(d, n, z0=z0, z1=z1, benih=3, bolong=bolong[k])
        bala(m, j, p, np.full(len(p), -d * pi / 2) + .25 * np.sin(3 * p[:, 2]), gerak[k], T, 11 + k, None, dekat, sela)
        if panji:
            for i in range(5):
                c = di_tanah([(d * (14.5 + 1.5 * (i % 2)), 0, 7 - 9.5 * i)])[0]
                if np.linalg.norm(c - m.eye) > 7:
                    panji10(m, c, T, k, 6.4, 1.25, 1.7 * i + k)


def percik_air(m, c, t, n=26, s=1.0, benih=0, umur=.75):
    """Semburan air: butir putih kebiruan melompat lalu jatuh."""
    if not 0 < t < umur:
        return
    q = np.random.default_rng(300 + benih).random((4, n))
    a = 2 * pi * q[0]
    v = s * (1.2 + 2.6 * q[1])
    y = s * (2.4 + 3.6 * q[2]) * t - 7.5 * t * t
    p = np.asarray(c, float) + np.stack((v * t * np.sin(a), np.maximum(y, -.1), v * t * np.cos(a)), 1)
    for b, y_, z in zip(p, y, q[3]):
        if y_ > -.05 and np.linalg.norm(b - m.eye) > 1.2:
            m.ball(b, (.035 + .055 * z) * s ** .5 * (1 - .5 * t / umur), CAT, 28 if z > .4 else 24, n=6, m=4)


def riak(m, c, t, r=1.6, umur=1.2, n=2, tebal=.020):
    """Cincin air melebar."""
    for i in range(n):
        u = (t - .22 * i) / umur
        if 0 < u < 1:
            a = np.linspace(0, 2 * pi, 33)
            q = np.asarray(c, float) * V(1, 0, 1) + V(0, .02, 0) + r * (.25 + .75 * u) * np.stack((np.sin(a), 0 * a, np.cos(a)), 1)
            for x, y in zip(q, q[1:]):
                m.rod(x, y, tebal * (1 - u) + .003, CAT, 28, 4)


def riak_kaki(m, T, o, benih=0.0, r=.75):
    """Riak halus terus-menerus di sekeliling kaki yang berdiri di air."""
    for i in range(2):
        u = (.55 * T + .5 * i + benih) % 1
        a = np.linspace(0, 2 * pi, 27)
        q = np.asarray(o, float) * V(1, 0, 1) + V(0, .015, 0) + r * (.45 + .75 * u) * np.stack((np.sin(a), 0 * a, np.cos(a)), 1)
        for x, y in zip(q, q[1:]):
            m.rod(x, y, .016 * (1 - u) + .002, CAT, 28, 4)


def terbangan(m, T, c, n=7, arah=(1, .05, -.3), laju=3.0, s=.7, benih=0):
    """Sekawanan burung lewat."""
    q = np.random.default_rng(benih + 9).random((3, n))
    for i in range(n):
        o = np.asarray(c, float) + V(1.7 * (i - n / 2) + q[0, i], 1.4 * q[1, i] - .35 * abs(i - n / 2), -1.2 * abs(i - n / 2) + q[2, i]) + laju * T * np.asarray(arah, float)
        burung(m, o, unit(np.asarray(arah, float)), T + .3 * i, s, KERTAS, i)


# ---- Envy dan wujud-wujud pinjamannya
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


def singa_palsu(m, T, o, yaw, klip, t, r=None, **k):
    """Envy sebagai singa: bulu pucat kehijauan, topeng di muka."""
    return hewan(m, T, "singa", o, yaw, klip, t, dict(dict(topeng=1.0, kulit=47, kain=ZAITUN, rupa=3, cahaya=5), **(r or {})), **k)


def elang(m, T, o, R, s=1.0, kepak=0.0):
    """Envy sebagai elang raksasa. R = sumbu badan (z depan)."""
    P = lambda x, y, z: o + s * (R @ V(x, y, z))
    bola(m, P(0, 0, -.1), s * V(.34, .32, .78), CAT, R, .032 * s, TIRUS, 19, 12)
    for i in range(7):
        _bulu(m, P(.10 * (i - 3), -.02, -.70), R @ V(.16 * (i - 3), .05, -1), .95 * s, .12 * s, (TIRUS, 47)[i % 2], .02)
    for d in (-1, 1):
        for i in range(9):                                                     # sayap lebar bertingkat
            u = i / 8
            a = kepak * (1 - .35 * u)
            e = R @ unit(V(d * cos(a) * (.55 + .75 * u), sin(a), -1.05 + 1.25 * u))
            b = P(d * (.22 + 1.25 * u * cos(kepak)), .10 + 1.25 * u * sin(kepak), .28 - .10 * u)
            _bulu(m, b, e, s * (1.05 + .75 * u), .17 * s, (TIRUS, 47, 38)[i % 3], .022)
        m.rod(P(.20 * d, .10, .30), P(d * (.22 + 1.35 * cos(kepak)), .10 + 1.35 * sin(kepak), .22), .10 * s, CAT, TIRUS, 8)
        m.rod(P(.20 * d, .10, .30), P(d * (.22 + 1.35 * cos(kepak)), .10 + 1.35 * sin(kepak), .22), .135 * s, 3, 0, 8)
        for i in (-1, 0, 1):
            tanduk(m, P(.16 * d, -.30, -.25), R @ unit(V(.25 * i, -.8, .5)), R @ V(0, -.2, -.3), .34 * s, .045 * s, KUNING, 4, 6, .01)
    bola(m, P(0, .16, .72), s * V(.27, .28, .30), CAT, R, .028 * s, 47, 17, 11)
    topeng_iri(m, P(0, .18, .86), R @ tilt(.10), .72 * s)
    tanduk(m, P(0, .06, 1.02), R @ V(0, -.25, 1), R @ V(0, -.6, 0), .30 * s, .085 * s, KUNING, 6, 8, .014)


def ular(m, T, jalur_, kepala, H, s=1.0, r0=.26):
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
    m.rod(P(0, -.02, .50), P(0, -.05, .72 + .16 * k), .016 * s, CAT, MERAH, 5)
    for d in (-1, 1):
        m.rod(P(0, -.05, .72 + .16 * k), P(.07 * d, -.03, .84 + .16 * k), .012 * s, CAT, MERAH, 5)


def kabut_iri(m, T, c, t, s=1.0, benih=0, umur=.9):
    """Kepulan hijau saat Envy berganti wujud."""
    if 0 < t < umur:
        u = t / umur
        q = np.random.default_rng(500 + benih).random((3, 13))
        p = np.asarray(c, float) + np.stack((s * (.3 + 1.6 * u ** .6) * np.sin(6.28 * q[0]) * (.4 + .6 * q[1]), s * (.2 + 1.9 * q[2] * min(1, 3 * u) + .9 * u), s * (.4 + 1.5 * u ** .6) * np.cos(6.28 * q[0]) * (.4 + .6 * q[1])), 1)
        asap(m, p, s * (.24 + .30 * q[1]) * min(1, 6 * u) * (1 - .3 * u), np.clip(.04 + .94 * u ** 1.2, .02, .98) * np.ones(13), 5, benih)
        bara(m, p + V(0, .3 * s, 0), s * .11 * (1 - u) * (.4 + q[2]), 5)


# ---- bukit fajar dan medan lama
def _tinggi_bukit(x, z):
    r = np.sqrt(np.asarray(x, float) ** 2 * .62 + np.asarray(z, float) ** 2)
    return 9.0 * np.exp(-(r / 21.0) ** 2) + 1.4 + 1.2 * np.sin(.05 * x + 1) * np.cos(.045 * z) * np.clip((r - 25) / 40, 0, 1)


def di_bukit(p):
    p = np.atleast_2d(np.asarray(p, float)).copy()
    p[:, 1] = _tinggi_bukit(p[:, 0], p[:, 2])
    return p + BK


def bukit_fajar(m):
    a = np.unique(np.concatenate((np.linspace(-220, -44, 24), np.linspace(-44, 44, 53), np.linspace(44, 220, 24))))
    bidang_tanah(m, BK, a, a, lambda x, z: _tinggi_bukit(x, z))
    r = np.random.default_rng(55).random((5, 700))
    A, R = 2 * pi * r[0], 9 + 70 * r[1]
    p = di_bukit(np.stack((R * np.sin(A), 0 * A, R * np.cos(A)), 1))
    for j in range(5):
        i = (np.arange(700) % 5 == j) & ~((np.abs(p[:, 0] - BK[0]) < 4.5) & (p[:, 2] > 1) & (p[:, 2] < 24))
        _rumput(j).taruh(m, p[i], 6 * r[2][i], .8 + .9 * r[3][i])
    q = np.random.default_rng(56).random((4, 40))
    A, R = 2 * pi * q[0], 52 + 110 * q[1]
    p = di_bukit(np.stack((R * np.sin(A), 0 * A, R * np.cos(A)), 1))
    for j in range(4):
        i = np.arange(40) % 4 == j
        _akasia(j).taruh(m, p[i], 6 * q[2][i], 8 + 6 * q[3][i])
    for x, z, s, j in ((-3.4, -5.2, 1.6, 1), (4.6, -5.8, 1.9, 3)):
        _batu_merah(j).taruh(m, di_bukit([(x, 0, z)]) - V(0, .3, 0), j, s)


def medan_lama(m):
    """Tanah perang ninja dan samurai dari bagian pertama."""
    bidang(m, LM, 220, GUGUR, 0, 61)
    r = np.random.default_rng(12).random((4, 26))
    for j in range(26):
        a = pi + 2.6 * (r[0, j] - .5) if j < 18 else 6.28 * r[0, j]
        R = 24 + 46 * r[1, j]
        maple(m, LM + V(R * sin(a), 0, R * cos(a)), 7 + 5 * r[2, j], j, (MERAH, JINGGA, BATA, 52))


def dunia(m):
    padang_liar(m)
    bukit_fajar(m)
    medan_lama(m)
    kuil5(m)


# ############################################################ adegan 1: perang yang sama, wajah yang berbeda
YA, YE = -.10, .02                                                              # telapak di air dangkal, telapak di atas es
LAMBAT.update(bentrok10_=((0, 1), (.02, .30), (1.05, .30), (1.15, 1), (1.8, 1)))


def _terkam(d, maju=1.0):
    """Sikap menerkam di udara; d = tangan yang diangkat."""
    v = sik((0, 1.30, 0), (.34, 0), .22 * d, (-.20, .30, -.72), (.22, .82, .12), (-.34, 1.95, 1.02 * maju), (.46, 2.62, .52), (.1, .9, .3))
    if d < 0:
        v[12:15], v[15:18] = V(-.46, 2.62, .52), V(.34, 1.95, 1.02 * maju)
        v[6:9], v[9:12] = V(-.22, .82, .12), V(.20, .30, -.72)
    return v


def _lompat10(T):
    """Dua penyerang bertemu di puncak lompatan pada detik 0."""
    y = 3.05 - 1.5 * max(0, T - .10) ** 2 - .25 * T
    return 1.02 + .30 * T + .55 * max(0, T - .5), y


def bentrok10_(m, T):
    """Singa dan serigala bertabrakan di udara, di atas sungai yang mereka bagi."""
    senja(m, T, (0, 3.6, .4), .10 * exp(-3 * T))
    air(m, T)
    x, y = _lompat10(T)
    y = max(y, YA)
    hewan_v(m, T, "singa", V(-x, y, 0), pi / 2 - .30, _terkam(1), dict(buka=.95, mata=1.1, marah=.5), guling=.05)
    hewan_v(m, T, "serigala", V(x, y + .05, 0), -pi / 2 + .30, _terkam(-1), dict(buka=.95, mata=1.1, marah=.5), guling=-.05)
    c = V(0, y + 2.45, .35)
    for d in (-1, 1):                                                          # bekas cakar melengkung
        for i in range(3):
            a = np.linspace(-1.2, 1.1, 15)
            q = c + np.stack((d * (.95 - .16 * i) * np.cos(a) - .30 * d, (1.30 - .15 * i) * np.sin(a), .25 + 0 * a + .05 * i), 1)
            sabetan(m, q, np.broadcast_to(V(.17 * d, .05, 0), q.shape), min(.96, .12 + .95 * T), 3 if d < 0 else 4)
    for d, n in ((-1, "ren"), (1, "kaito")):
        orang(m, T, n, V(.95 * d, YA, -1.6), -.25 * d, "Sword_Idle", .4 + T + d, dict(marah=.6, mata=1.1, tunduk=-.42))
        riak_kaki(m, T, V(.95 * d, 0, -1.6), .3 * d)
    percik_air(m, V(0, 0, 0), T + .18, 34, 1.5, 1)
    dua_pasukan(m, T, ("sorak", "sorak"), 40, -34, -4, dekat=9)


@di_efek
def e_bentrok10_(T, eye):
    c = V(0, 5.4, .45)
    return X.pukulan(c, T + .07, 2.0, X.EMAS_, 0, 70, benih=3, kilat=.35, laju=1.4) + X.cincin_suar(c, T + .05, 6, X.EMAS_, .9, .03)


def dulu10_(m, T):
    """Dulu yang bertabrakan adalah samurai dan ninja."""
    suasana(m, T, LM + V(0, 3.5, .4), .04, 0.0)
    kubah(m, 1)
    t = T - 1.75
    y = max(1.95 - .20 * t - 4.6 * max(0, t - .45) ** 2, 0)
    x = 1.08 + .10 * t + .5 * max(0, t - .6)
    c = LM + V(0, y + 3.0, .30)
    for d, g, v in ((-1, "sam", _terkam(1)), (1, "nin", _terkam(-1))):
        v = v.copy()
        o, yaw = LM + V(d * x, y, 0), -d * (pi / 2 - .30)
        v[15:18] = V(.42, 2.42, .74)
        v[18:21] = unit(V(-.2, .5, .8))
        v = bidik_bilah(v, o, yaw, 0, 0, 1.05, c + V(-.25 * d, .30, .05), 1.0)
        sosok(m, T, g, o, yaw, v, 1.05, 0, .05 * -d, 1.0, dict(marah=1, buka=.6, mata=1.1))
    q, w = _acak(90, 7, 26, 9)
    for g, i, y_ in (("sam", q[:, 0] < -1.5, pi / 2), ("nin", q[:, 0] > 1.5, -pi / 2)):
        p = q[i] + LM
        massa(m, g, p, y_, "acung", T, 5, 1.05, 11.0)
    for i in range(6):
        d = -1 if i < 3 else 1
        umbul(m, LM + V(d * (9 + 3 * (i % 3)), 0, -8 - 5 * (i % 3)), T, MERAH if d < 0 else NAVY, 7, 1.2, i)
    benturan(m, c, t + .03, 5, 1.3)
    abu_api(m, T, LM + V(0, 0, 0), 9, 40)


from jepang import umbul  # noqa: E402


@di_efek
def e_dulu10_(T, eye):
    t = T - 1.75
    c = LM + V(0, 4.95, .3)
    return X.pukulan(c, t + .04, 1.6, X.EMAS_, 0, 60, benih=5, kilat=.25)


def wajah10_(m, T):
    """Sekarang singa dan serigala; hanya wajahnya yang berbeda."""
    senja(m, T, (0, 3.0, 1), .04)
    air(m, T)
    t = T - 3.3
    y = max(1.3 - 1.0 * t - 9 * t * t, YA)
    g = .035 * sin(19 * T) * (1 - ease(4.9, 5.4, T))
    x = 1.0 + g + .55 * ease(4.95, 5.6, T)
    e = ease(.25, .55, t)
    a, b = SIKAP["udara"].copy(), sik((0, 1.12, .10), (.42, 0), 0, (-.34, 0, .44), (.36, 0, -.52), (-.50, 2.10, .78), (.52, 2.10, .78), (0, 1, .2))
    a[12:15], a[15:18] = b[12:15], b[15:18]
    v = napas(lerp(a, b, e), 2.2 * T, 1.2)
    hewan_v(m, T, "singa", V(-x, y, 0), pi / 2 - .20, v, dict(buka=.75 + .2 * sin(9 * T), mata=1.1, marah=.55, tunduk=-.10))
    hewan_v(m, T, "serigala", V(x, y, 0), -pi / 2 + .20, v, dict(buka=.75 + .2 * sin(9 * T + 2), mata=1.1, marah=.55, tunduk=-.10))
    for d in (-1, 1):
        percik_air(m, V(.95 * d, 0, .2), t - .30, 30, 1.2, 2 + d)
        riak(m, V(.95 * d, 0, .2), t - .30, 2.6, 1.4)
        riak_kaki(m, T, V(x * d, 0, 0), .4 * d, 1.0)
    dua_pasukan(m, T, ("sorak", "sorak"), 40, -34, -3, dekat=9)


# ############################################################ adegan 2: tanah suku binatang
def _warga(m, T, benih=1, z0=-70, z1=8):
    q = np.random.default_rng(benih).random((4, 26))
    for k, (d, j) in enumerate(((-1, "singa"), (1, "serigala"))):
        i = np.arange(26) % 2 == k
        p = di_tanah(np.stack((d * (9.2 + 7 * q[0][i]), 0 * q[0][i], z0 + (z1 - z0) * q[1][i]), 1))
        bala(m, j, p, 6.28 * q[2][i], "diam", T, benih + k, None, 9.0, 5.0)


def liar10_(m, T):
    """Di tanah liar hiduplah suku binatang."""
    siang(m, T, (0, 6, 0))
    air(m, T)
    _warga(m, T)
    for i, (x, z) in enumerate(((-13, -48), (-16.5, -58), (-12.5, -69), (-19, -46))):
        pondok_jerami(m, di_tanah([(x, 0, z)])[0], 1.0 + .1 * i, .9, (10, 25, 20)[i % 3], i)
    for i, (x, z) in enumerate(((13, -45), (16.5, -56), (12.5, -66), (19, -48))):
        tenda_serigala(m, di_tanah([(x, 0, z)])[0], 1.0 + .1 * i, -.9, i)
    terbangan(m, T - 6.6, V(1.5, 9.6, 4), 7, (-.42, .06, -.9), 6.0, .8, 3)
    terbangan(m, T - 6.6, V(-6, 12.5, -20), 5, (.7, .02, -.4), 4.0, .9, 5)


BS10 = V(-10.4, 1.35, -3.0)


def singa10_(m, T):
    """Singa."""
    siang(m, T, (-10, 4, 0))
    air(m, T)
    _batu_merah(2).taruh(m, (BS10 - V(0, 1.02, 0))[None], np.array([.4]), 1.75)
    h = ease(8.0, 8.25, T) * (1 - .4 * ease(8.6, 8.9, T))

    def v(w):
        w[12:15] = lerp(w[12:15], w[0:3] + V(-1.05, .62, .30), h)
        w[15:18] = lerp(w[15:18], w[0:3] + V(1.05, .62, .30), h)
        return w
    hewan(m, T, "raja_singa", BS10, pi / 2 - .35, "Idle_Loop", T, dict(buka=.12 + .88 * h, mata=1.0, marah=.45, tunduk=-.28 * h), v=v)
    for i, (x, z) in enumerate(((-13.2, -5.2), (-12.6, .2), (-15.0, -1.2), (-16, -6.4), (-14.8, 2.6))):
        hewan(m, T, "singa", di_tanah([(x, 0, z)])[0], pi / 2 - .3 + .2 * i, "Idle_Loop", T + i, dict(rupa=i, kulit=(31, 25, 50)[i % 3], buka=.5 * h))
    terbangan(m, T - 8, V(-16, 9, -16), 5, (.6, .1, .3), 3, .6, 2)


def serigala10_(m, T):
    """Serigala."""
    siang(m, T, (10, 4, 0))
    air(m, T)
    h = ease(8.95, 9.25, T) * (1 - ease(9.75, 10.1, T))
    o = V(10.4, 1.35, -3.0)
    _batu_merah(4).taruh(m, (o - V(0, 1.02, 0))[None], np.array([1.4]), 1.75)
    hewan(m, T, "induk", o, -pi / 2 + .35, "Idle_Loop", T, dict(buka=.10 + .70 * h, tunduk=-.62 * h, marah=.1, mata=lerp(1.0, .35, h)))
    hewan(m, T, "raiga", di_tanah([(11.4, 0, -.5)])[0], -pi / 2 + .45, "Idle_Loop", T + 1, dict(buka=.65 * ease(9.1, 9.4, T) * (1 - ease(9.75, 10.1, T)), tunduk=-.85 * ease(9.1, 9.4, T) * (1 - ease(9.75, 10.1, T)), cakar=.18, marah=.1))
    for i, (x, z) in enumerate(((13.4, -5.0), (13.4, 1.0), (15.2, -2.2), (16, -6.8), (15.6, 2.8))):
        hewan(m, T, "serigala", di_tanah([(x, 0, z)])[0], -pi / 2 + .3 - .2 * i, "Idle_Loop", T + i, dict(rupa=i, kulit=(12, 27, 28)[i % 3], buka=.5 * h, tunduk=-.7 * h))


def sungai10_(m, T):
    """Tiga ratus tahun berbagi satu sungai: kedua pemimpin minum bersama, kedua anak bermain air."""
    siang(m, T, (0, 3, 0))
    air(m, T)
    b = ease(10.9, 11.5, T) * (1 - .6 * ease(12.6, 13.2, T))                   # mangkuk saling disentuhkan
    for d, j in ((-1, "raja_singa"), (1, "induk")):
        def v(w, d=d, j=j):
            i = 15 if d < 0 else 12
            w[i:i + 3] = w[0:3] + lerp(V(-.40 * d, .50, .62), V(-.62 * d if j == "raja_singa" else -.80 * d, .92 if j == "raja_singa" else 1.02, .72), b)
            return w
        o, yaw = V(1.42 * d, YA, -2.9), -.62 * d
        a = hewan(m, T, j, o, yaw, "Idle_Loop", T + d, dict(mata=.85, marah=-.05, buka=.12 + .12 * sin(5 * T + d) ** 2, tunduk=.05), v=v)
        if a is not None:
            p = o + M_.BESAR[j] * (rot(yaw) @ (V(-.22 * d, 1.92 + .40 * b, .74) if False else V(0, 0, 0)))
            h = a[1] if d < 0 else None
            if h is None:                                                      # tangan kiri pemimpin serigala
                w_, _ = pose(cuplik("Idle_Loop", T + d))
                h = o + M_.BESAR[j] * (rot(yaw) @ (v(w_.copy())[12:15] - V(0, 1.35, 0)) + V(0, 1.35, 0))
            putar(m, h + V(0, .10, 0), [.02, .12, .20, .22, .19], [-.06, -.06, .05, .16, .15], CAT, 50, eye3, garis=.02, n=13)
            bola(m, h + V(0, .23, 0), V(.18, .02, .18), CAT, garis=0, v=24, n=11, b=5)
        riak_kaki(m, T, o, .4 * d, 1.1)
    for d, j, r in ((-1, "pangeran", {}), (1, "raiga", dict(cakar=.16))):      # dua anak saling menyiram
        f = (T - 10.1) * 1.15 + (.5 if d > 0 else 0)
        u = f % 1
        y_ = sin(pi * min(1, u * 2.2)) if u < .46 else 0

        def v(w, y_=y_):
            w[12:15] = w[0:3] + V(-.42, -.42 + .95 * y_, .62 + .25 * y_)
            w[15:18] = w[0:3] + V(.42, -.42 + .95 * y_, .62 + .25 * y_)
            return w
        o, yaw = V(1.30 * d, YA, .5), -d * (pi / 2 - .50)
        hewan(m, T, j, o, yaw, "Crouch_Idle_Loop", T + d, dict(dict(buka=.55 + .2 * sin(8 * T + d), mata=.8, marah=-.15, tunduk=-.08), **r), v=v)
        riak_kaki(m, T, o, .2 * d, .9)
        for k in range(5):
            t0 = 10.1 + (k + .16 - (.5 if d > 0 else 0)) / 1.15
            t = T - t0
            if 0 < t < .7:
                q = np.random.default_rng(40 + k + (d > 0) * 9).random((3, 16))
                for x, y, z in q.T:
                    p = o + V(-d * (.6 + (1.6 + 1.6 * x) * t), .55 + (2.6 + 1.6 * y) * t - 6.5 * t * t, .35 + .9 * (z - .5) * (1 + 2 * t))
                    if p[1] > 0:
                        m.ball(p, .055 + .04 * z, CAT, 24 if z < .5 else 28, n=6, m=4)
    _warga(m, T, 4, -40, -8)
    terbangan(m, T - 11, V(-3, 9, -22), 6, (.8, .05, .1), 2.4, .7, 4)


# ############################################################ adegan 3: dua kematian
def _telentang(m, T, j, p, yaw, v, r=None, s=1.0, tinggi=.34):
    """Tubuh terbaring telentang; p = titik di tanah di bawah pinggang, kepala ke arah -yaw."""
    b = s * M_.BESAR[j]
    return hewan_v(m, T, j, np.asarray(p, float) + V(0, tinggi - 1.35 * b, 0), yaw, v, dict(dict(tutup=1, buka=0, marah=0), **(r or {})), s=s, salto=-pi / 2)


BARING = sik((0, 1.30, 0), (0, 0), 0, (-.18, .02, .02), (.20, .02, -.02), (-.62, 1.10, .10), (.72, 1.20, .16), (0, 1, 0))


def rambut_di_tangan(m, h, s=1.0, arah=V(.2, .9, .4)):
    """Segenggam bulu serigala."""
    for i in range(20):
        a = 2.4 * i
        tanduk(m, h + s * V(.05 * sin(a), .03, .05 * cos(a)), unit(arah + (.10 + .018 * i) * V(sin(a), .2, cos(a))), V(.10 * sin(a), -.22, .10 * cos(a)), s * (.24 + .08 * (i % 3)), .017 * s, (27, 12, 28)[i % 3], 5, 5, .005)


def tangan_baring(p, j, yaw, v, kiri=True, tinggi=.34):
    """Letak tangan tubuh yang terbaring."""
    b, c, i = M_.BESAR[j], V(0, 1.35, 0), 12 if kiri else 15
    q = v[i:i + 3]
    k = v[0:3] + V(-.38 if kiri else .38, .90, 0)
    q = k + (q - k) * .96
    return np.asarray(p, float) + V(0, tinggi - 1.35 * b, 0) + b * (rot(yaw) @ tilt(-pi / 2) @ (q - c) + c)


PG10 = V(-9.6, 0, 1.6)


def _duka_singa(m, T, u=0.0):
    p = di_tanah([PG10])[0]
    v = BARING.copy()
    v[12:15] = V(-1.05, 1.35, .22)
    a = _telentang(m, T, "pangeran", p, 1.35, v)
    rambut_di_tangan(m, tangan_baring(p, "pangeran", 1.35, v) + V(0, .10, 0), 1.25, V(.1, .8, .5))
    o = di_tanah([PG10 + V(-.35, 0, -2.05)])[0]

    def g(w):
        w[12:15], w[15:18] = w[0:3] + V(-.40, .02, .86), w[0:3] + V(.44, .10, .84)
        return w
    hewan(m, T, "raja_singa", o, .52, "Fixing_Kneeling", 2.2 + .25 * sin(.8 * T), dict(tunduk=.42 - .10 * u, mata=.35, marah=-.35, buka=.08), v=g)
    for i, (x, z) in enumerate(((-12.2, -2.4), (-10.0, -3.4), (-7.9, -3.0), (-13.6, -.4), (-13.0, -5.2), (-9.0, -5.8), (-11.2, -6.4))):
        hewan(m, T, "singa", di_tanah([(x, 0, z)])[0], atan2_(PG10[0] - x, PG10[2] - z), "Idle_Loop", T + 1.3 * i, dict(rupa=i, kulit=(31, 25, 50)[i % 3], tunduk=.38, mata=.4, marah=-.2))
    return a


def pangeran10_(m, T):
    """Putra raja singa ditemukan tewas, bulu serigala di tangannya."""
    senja(m, T, (-9, 3, 2), .03, 0, .45)
    air(m, T)
    _duka_singa(m, T)


IN10 = V(10.2, 0, 1.4)


def induk10_(m, T):
    """Pemimpin serigala, bekas cakar di dadanya; Raiga menggenggam tangannya."""
    senja(m, T, (9, 3, 2), .03, 0, .55)
    air(m, T)
    p = di_tanah([IN10])[0]
    v = BARING.copy()
    v[12:15] = V(-1.00, 1.55, .52)
    _telentang(m, T, "induk", p, -1.30, v, dict(luka=1))
    b = M_.BESAR["induk"]
    c = V(0, 1.35, 0)
    h = p + V(0, .34 - 1.35 * b, 0) + b * (rot(-1.30) @ tilt(-pi / 2) @ (V(-.98, 1.52, .50) - c) + c)
    o = di_tanah([IN10 + V(.60, 0, -1.75)])[0]
    yaw = atan2_(h[0] - o[0], h[2] - o[2]) + .10

    def g(w):
        for i, d in ((12, -1), (15, 1)):
            q = rot(yaw).T @ (h + V(.10 * d, .05, 0) - o - V(0, 1.35 * M_.BESAR["raiga"], 0)) / M_.BESAR["raiga"] + c
            w[i:i + 3] = q
        return w
    gemetar = .012 * sin(31 * T)
    hewan(m, T, "raiga", o + V(gemetar, 0, 0), yaw, "Fixing_Kneeling", 2.3 + .2 * sin(.9 * T), dict(tunduk=.30 - .46 * ease(20.6, 21.4, T), toleh=.45 * ease(20.6, 21.4, T), mata=lerp(.45, .95, ease(20.7, 21.3, T)), marah=lerp(-.4, .35, ease(20.7, 21.3, T)), buka=.10 + .12 * sin(3 * T) ** 2, cakar=.16), v=g)
    for i in range(4):                                                         # air mata
        z = (.75 * T + .27 * i) % 1
        q = o + V(.18 * (-1) ** i, 1.95 - 1.5 * z * z, 0) + .62 * V(sin(yaw), 0, cos(yaw))
        m.ball(q, .045 * (1 - .5 * z), PIJAR, 7, n=7, m=5)
    for i, (x, z) in enumerate(((12.8, -2.4), (10.6, -3.6), (8.3, -3.1), (14.0, -.2), (13.4, -5.2), (9.4, -6.0), (11.8, -6.6))):
        hewan(m, T, "serigala", di_tanah([(x, 0, z)])[0], atan2_(IN10[0] - x, IN10[2] - z), "Idle_Loop", T + 1.3 * i, dict(rupa=i, kulit=(12, 27, 28)[i % 3], tunduk=.38, mata=.4, marah=-.2))


# ############################################################ adegan 4: dua pasukan dan kelinci tua
RJ10, RG10 = V(-8.9, 0, 1.0), V(8.9, 0, 1.0)                                    # tempat Raja Singa dan Raiga di tepi masing-masing


def dua_pemimpin(m, T, r1=None, r2=None, sela=2.4):
    if not dekat_(m, di_tanah([RJ10])[0], sela, 2.2):
        hewan(m, T, "raja_singa", di_tanah([RJ10])[0], pi / 2, "Sword_Idle", T, dict(dict(marah=.6, buka=.15), **(r1 or {})))
    if not dekat_(m, di_tanah([RG10])[0], sela, 1.8):
        hewan(m, T, "raiga", di_tanah([RG10])[0], -pi / 2, "Sword_Idle", T + .5, dict(dict(marah=.6, buka=.15), **(r2 or {})))


BLG = ((RJ10[0] - .6, RJ10[2], 2.1), (RG10[0] + .6, RG10[2], 2.1))


def pasukan10_(m, T):
    """Saat senja, dua pasukan berdiri di dua tepi."""
    senja(m, T, (0, 4, 0))
    air(m, T)
    dua_pasukan(m, T, ("siaga", "siaga"), 78, -36, 13, BLG, 10, 5.0)
    dua_pemimpin(m, T)


def tua(m, T, o, yaw, klip="Idle_Loop", t=None, r=None, bungkuk=.26, tongkat_=1.0, v=None, s_=1.0):
    """Kelinci tua dengan tongkatnya."""
    def g(w):
        w[15:18] = w[0:3] + V(.56, .10, .52)
        w[12:15] = w[0:3] + V(-.40, .20, .30)
        return v(w) if v else w
    return hewan(m, T, "kelinci", o, yaw, klip, t, dict(dict(alat="tongkat", lantai=.04, telinga=.25, mata=.8), **(r or {})), tongkat_, g, s_, bungkuk=bungkuk)


def _z_kelinci(T):
    return -9.0 + 1.9 * (T - 25.4)


def jalan10_(m, T):
    """Seekor kelinci tua berjalan di antara mereka."""
    senja(m, T, (0, 3, _z_kelinci(T)))
    air(m, T)
    o = V(.10 * sin(2 * T), YA, _z_kelinci(T))
    tua(m, T, o, 0, "Walk_Loop", .85 * T, dict(lantai=.02))
    for i in range(9):
        t0 = 25.2 + .39 * i
        riak(m, V(.16 * (-1) ** i, 0, _z_kelinci(t0) + .2), T - t0, 1.3, 1.3)
    dua_pasukan(m, T, ("siaga", "siaga"), 78, -36, 13, BLG, 9)
    dua_pemimpin(m, T)


KS1, KS2 = V(-5.7, YA, .7), V(5.7, YA, .7)


def saksi10_(m, T):
    """Aku melihat pelakunya: seekor serigala. Begitulah katanya kepada para singa."""
    senja(m, T, (-6, 3, 1))
    air(m, T)
    b = bicara(T) if 28.05 < T < 29.55 or 29.72 < T < 31.3 else 0
    k = denyut(29.75, 31.6, T)

    def v(w):
        w[12:15] = lerp(w[12:15], w[0:3] + V(-.72, 1.05, -.30), min(1, 1.6 * k))   # menunjuk ke seberang di belakangnya
        return w
    tua(m, T, KS1, -pi / 2 + .25 + .3 * k, "Idle_Loop", T, dict(buka=.9 * b, telinga=.20 - .15 * b, tunduk=-.16), v=v)
    riak_kaki(m, T, KS1)
    dua_pasukan(m, T, ("siaga", "siaga"), 78, -36, 13, BLG, 9)
    e = ease(30.9, 31.4, T)
    dua_pemimpin(m, T, dict(marah=lerp(.1, .8, e), mata=lerp(.8, 1.2, e), buka=.1 + .3 * e), sela=6.0)


def murka10_(m, T):
    """Raja Singa mengaum, pasukannya mengangkat cakar."""
    senja(m, T, (-8, 3, 1), .05)
    air(m, T)
    h = ease(31.6, 31.95, T)
    o = di_tanah([RJ10])[0]

    def v(w):
        w[12:15] = lerp(w[12:15], w[0:3] + V(-1.0, .80, .42), h)
        w[15:18] = lerp(w[15:18], w[0:3] + V(1.0, 1.05, .42), h)
        return w
    hewan(m, T, "raja_singa", o + V(.03 * h * sin(40 * T), 0, 0), pi / 2 - .15, "Sword_Idle", T, dict(marah=.85, mata=1.15, buka=.15 + .85 * h, tunduk=-.22 * h), v=v)
    dua_pasukan(m, T, ("sorak" if T > 31.8 else "siaga", "siaga"), 78, -36, 13, BLG, 9)
    tua(m, T, KS1, -pi / 2 + .25, "Idle_Loop", T, dict(telinga=.2))


def saksi2_10_(m, T):
    """Aku melihat pelakunya: seekor singa. Begitulah katanya kepada para serigala."""
    senja(m, T, (6, 3, 1))
    air(m, T)
    b = bicara(T) if 33.3 < T < 34.55 or 34.75 < T < 36.25 else 0
    k = denyut(34.75, 36.5, T)

    def v(w):
        w[12:15] = lerp(w[12:15], w[0:3] + V(-.80, 1.00, -.25), min(1, 1.6 * k))
        return w
    tua(m, T, KS2, pi / 2 - .25 - .1 * k, "Idle_Loop", T, dict(buka=.9 * b, telinga=.20 - .15 * b, tunduk=-.16), v=v)
    riak_kaki(m, T, KS2)
    dua_pasukan(m, T, ("sorak", "siaga"), 78, -36, 13, BLG, 9)
    dua_pemimpin(m, T, None, dict(marah=.3, mata=1.0, buka=.1), sela=6.0)


def murka2_10_(m, T):
    """Cakar besi Raiga keluar."""
    senja(m, T, (8, 3, 1), .03)
    air(m, T)
    e = ease(36.7, 37.5, T)
    c = ease(37.55, 37.75, T)
    o = di_tanah([RG10])[0]

    def v(w):
        w[12:15] = lerp(w[12:15], w[0:3] + V(-.66, .42, .62), e)
        w[15:18] = lerp(w[15:18], w[0:3] + V(.66, .48, .62), e)
        return w
    hewan(m, T, "raiga", o, -pi / 2 + .10, "Idle_Loop", T, dict(marah=lerp(.2, .85, e), mata=lerp(.7, 1.15, e), buka=.10 + .25 * c, tunduk=.18 * (1 - c), cakar=.10 + .50 * c, listrik=.7 * c), v=v)
    dua_pasukan(m, T, ("sorak", "siaga"), 78, -36, 13, BLG, 9)
    tua(m, T, KS2, pi / 2 - .25, "Idle_Loop", T, dict(telinga=.2))


@di_efek
def e_murka2_10_(T, eye):
    c = di_tanah([RG10])[0] + V(-.75, 2.35, 0)
    return X.pukulan(c, T - 37.6, .8, X.KILAT_, None, 30, benih=2, kilat=.2)


def ibu10_(m, T):
    """Dia ibuku! Serigala, serang!"""
    senja(m, T, (8, 3, 1), .03)
    air(m, T)
    b = bicara(T) if 38.45 < T < 39.95 or 40.1 < T < 41.85 else 0
    k = ease(40.05, 40.35, T)                                                  # satu tangan terangkat
    j = ease(41.05, 41.25, T)                                                  # lalu menunjuk ke depan
    o = di_tanah([RG10])[0] + V(-.35 * j, 0, 0)

    def v(w):
        p = lerp(V(.52, .55, .60), V(.62, 1.72, .10), k)
        w[15:18] = w[0:3] + lerp(p, V(.98, .70, .88), j)
        w[12:15] = w[0:3] + lerp(V(-.30, .62, .56), V(-.80, .10, -.20), k)
        return w
    hewan(m, T, "raiga", o, -pi / 2 + .22, "Sword_Idle", T, dict(marah=.75 - .5 * (1 - k), mata=1.1, buka=.95 * b, tunduk=-.10 * k, listrik=.25 + .75 * k), v=v)
    for i in range(3):
        z = (.8 * T + .33 * i) % 1
        if T < 40.2:
            m.ball(o + V(-.60, 2.40 - 1.3 * z * z, .13 * (-1) ** i + .13), .04 * (1 - .5 * z), PIJAR, 7, n=7, m=5)
    dua_pasukan(m, T, ("sorak", "sorak" if T > 40.3 else "siaga"), 78, -36, 13, BLG, 9)
    if T < 41.4:
        tua(m, T, KS2 + V(0, 0, -3.2 * ease(38.2, 41.4, T)), pi - .2, "Walk_Loop", T, dict(telinga=.5))


# ############################################################ adegan 5: serbuan dan dua pria yang lari ke tengah
def _maju(T):
    """Jarak garis depan dari tengah sungai."""
    return 10.0 - 5.9 * ease(43.3, 48.0, T) ** 1.0 if T < 48 else 4.1


KEL = V(.5, YA, -8.2)                                                          # kelinci tua menonton dari hulu


def garis_depan(m, T, x, gerak, z0=-22, z1=9, benih=0, dekat=10.0, kosong=None):
    """Dua gelombang penyerbu; x = jarak baris terdepan dari tengah."""
    q = np.random.default_rng(610 + benih).random((2, 64))
    for k, (d, j) in enumerate(((-1, "singa"), (1, "serigala"))):
        z = z0 + (z1 - z0) * (np.arange(64) % 16 + .25 + .5 * q[0]) / 16
        a = x + 1.75 * (np.arange(64) // 16) + .8 * q[1] + (.35 if d > 0 else 0)
        p = np.stack((d * a, 0 * a, z), 1)
        if kosong is not None:
            p = p[~((np.abs(p[:, 2] - kosong[1]) < kosong[2]) & (np.abs(p[:, 0]) < kosong[0]))]
        y = tanah(p[:, 0], p[:, 2])
        p[:, 1] = np.maximum(y, YA)
        bala(m, j, p, np.full(len(p), -d * pi / 2) + .15 * np.sin(5 * p[:, 2]), gerak, T, 21 + k + benih, None, dekat, 2.6)


def _cipratan(m, T, x, z0=-22, z1=9, benih=0):
    for i in range(16):
        d = -1 if i % 2 else 1
        t = (1.7 * T + .37 * i) % 1
        z = z0 + (z1 - z0) * ((.618 * i + .13 * np.floor(1.7 * T + .37 * i)) % 1)
        if x < LB + 1:
            percik_air(m, V(d * (x + .6), 0, z), .62 * t + .02, 9, .85, i + benih, .62)


def serbu10_(m, T):
    """Para singa menerjang masuk ke sungai."""
    senja(m, T, (-3, 3, 0), .03)
    air(m, T)
    x = 9.8 - 4.6 * (T - 43.2)
    garis_depan(m, T, x + 1.2, "kejar", kosong=(x + 2.8, .3, 1.6))
    _cipratan(m, T, x)
    o = V(-x, max(float(tanah(-x, .3)), YA) + .9 * denyut(43.75, 44.2, T), .3)
    hewan(m, T, "raja_singa", o, pi / 2, "Sprint_Loop", T, dict(marah=.8, buka=.9))
    percik_air(m, V(-x, 0, .3), T - 44.12, 26, 1.5, 44)


def serbu2_10_(m, T):
    """Dari seberang, para serigala; kedua gelombang hampir bertemu."""
    senja(m, T, (0, 3, 0), .03)
    air(m, T)
    x = 6.0 - 1.4 * (T - 44.25) / 1.5
    garis_depan(m, T, x - .5, "kejar", kosong=(x + 1.0, 2.6, 1.7))
    _cipratan(m, T, x - .6)
    for d, j, r in ((-1, "raja_singa", dict(marah=.8, buka=.9)), (1, "raiga", dict(marah=.8, buka=.8, listrik=1.0))):
        o = V(d * (x - 1.3), YA, 2.6)
        hewan(m, T, j, o, -d * pi / 2 + .25 * d, "Sprint_Loop", T + .2 * d, r)
        for i in range(2):
            percik_air(m, o * V(1, 0, 1), (2.9 * T + .5 * i) % 1 * .6, 12, 1.0, 40 + i + d, .6)
    tua(m, T, KEL, 0, "Idle_Loop", T, dict(telinga=.1, iri=0))


TL10, PD_R, PD_K = 48.55, V(-.95, 1.42, 1.55), V(.95, 1.38, 1.60)              # pedang jatuh dan menancap di dasar sungai


def dua_pedang(m, T, ren=True, kaito=True):
    if ren:
        bilah_api(m, PD_R, unit(V(.16, -1, .10)), T, .35)
    if kaito:
        bilah_es(m, PD_K, unit(V(-.14, -1, .12)), T, .45)


def _posisi_lari(T, d):
    z = float(np.interp(T, [45.6, 47.75, 48.05], [15.5, .5, .2]))
    return V(d * lerp(.98, .74, ease(47.4, 48.0, T)), YA, z)


def kawan10(m, T, r=None, sela=2.0):
    """Lima kawan menyusul dan berhenti di air dangkal di hilir."""
    L = (("sigrid", -2.7, 9.4), ("lin", -.9, 10.3), ("sorrel", 1.1, 10.2), ("bruna", 2.9, 9.5), ("nib", .1, 9.0))
    for i, (n, x, z) in enumerate(L):
        zz = float(np.interp(T, [45.6, 48.6], [z + 13.5, z]))
        o = V(x, YA, zz)
        lari = T < 48.5
        if dekat_(m, o, sela, 1.0 if n == "nib" else 1.6):
            continue
        if n == "sigrid":
            if lari:
                w, rig = pose(cuplik("Sprint_Loop", T + i))
                sigrid(m, T, o, pi, w, 0, 0, 1.0, dict(kepak=-.4, sayap=1.0, perisai=1.0), rig)
            else:
                v = napas(SIKAP["tegak"], T, .9)
                v[15:18], v[18:21] = V(.62, 1.12, .30), unit(V(.30, -.86, .35))
                sigrid(m, T, o, pi, v, 0, 0, 1.0, dict(kepak=-.30 + .05 * sin(2 * T), sayap=1.0, perisai=0))
        else:
            orang(m, T, n, o, pi, "Sprint_Loop" if lari else "Idle_Loop", T + .3 * i, dict(marah=.3, mata=1.05), {"bruna": 1.0}.get(n), None, {"lin": _tegak_lin}.get(n) if not lari else None)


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


def lari10_(m, T):
    """Dua pria berlari ke tengah sungai lalu membuang pedang mereka."""
    senja(m, T, (0, 3, 0), .03)
    air(m, T)
    x = float(np.interp(T, [45.7, 47.9, 48.6], [5.0, 4.3, 3.9]))
    garis_depan(m, T, x, "kejar" if T < 48.45 else "siaga", kosong=(x + 1.6, .2, 1.8))
    if T < 48.5:
        _cipratan(m, T, x)
    for d, j, r in ((-1, "raja_singa", dict(marah=.8, buka=.7)), (1, "raiga", dict(marah=.8, buka=.6, listrik=.8))):
        o = V(d * (x - .15), YA, .2)
        hewan(m, T, j, o, -d * pi / 2, campur(cuplik("Sprint_Loop", T + .2 * d), cuplik("Sword_Idle", T), ease(48.2, 48.6, T)), None, r)
    tua(m, T, KEL, 0, "Idle_Loop", T, dict(telinga=.1))
    a = ease(47.75, 48.15, T)                                                  # berputar saling memunggungi
    for d, n, tl, pd in ((-1, "ren", TL10, PD_R), (1, "kaito", TL10 + .22, PD_K)):
        o = _posisi_lari(T, d)
        yaw = lerp(pi if d < 0 else -pi, d * .95 * pi / 2 * .62, a)
        h = ease(47.95, tl - .16, T) * (1 - ease(tl - .02, tl + .18, T))
        k = ease(tl - .02, tl + .22, T)

        def v(w, h=h, k=k):
            w[15:18] = lerp(w[15:18], w[0:3] + V(.50, 1.62, .30), h)
            w[18:21] = unit(lerp(w[18:21], V(.12, .92, .42), h))
            w[15:18] = lerp(w[15:18], w[0:3] + V(.86, .62, .52), k)
            w[12:15] = lerp(w[12:15], w[0:3] + V(-.86, .62, .52), k)
            return w
        z = orang(m, T, n, o, yaw, campur(cuplik("Sprint_Loop", T + .3 * d), cuplik("Idle_Loop", T), ease(47.7, 48.1, T)), None, dict(marah=.7, mata=1.1, buka=.25), .5 if T < tl else 0, None, v)
        if T >= tl:                                                            # pedang melayang turun lalu menancap
            u = min(1, (T - tl) / .20)
            g = o + V(.2 * d, 2.7, .55)
            D = unit(V(-.15 * d, -1, .10))
            (bilah_api if n == "ren" else bilah_es)(m, lerp(g, pd, u ** 1.4), D, T, .35)
            percik_air(m, pd * V(1, 0, 1), T - tl - .16, 22, .9, 7 + d)
            riak(m, pd * V(1, 0, 1), T - tl - .16, 1.8, 1.1)
        if T < 47.9:
            for i in range(2):
                percik_air(m, o * V(1, 0, 1), (2.9 * T + .5 * i + .2 * d) % 1 * .55, 12, .9, 60 + i + d, .55)
        riak_kaki(m, T, o, .2 * d)
    kawan10(m, T)


# ############################################################ adegan 6: berhenti!
OR10, OK10, RS10, RGS = V(-.74, YA, .2), V(.74, YA, .2), V(-3.6, YA, .1), V(3.6, YA, .1)


def pasukan_henti(m, T, gerak="siaga", kosong=(5.4, .2, 1.8), dekat=10.0):
    garis_depan(m, T, 3.9, gerak, kosong=kosong, dekat=dekat)


def _rentang(w, k=1.0, naik=0.0):
    w[15:18] = lerp(w[15:18], w[0:3] + V(.88, .60 + naik, .50), k)
    w[12:15] = lerp(w[12:15], w[0:3] + V(-.88, .60 + naik, .50), k)
    return w


def henti10_(m, T):
    """Berhenti! Dulu kami juga punya saksi!"""
    senja(m, T, (0, 3, 0), .03)
    air(m, T)
    b = bicara(T) if 49.55 < T < 50.3 or 50.55 < T < 51.85 else 0
    pasukan_henti(m, T)
    s = ease(49.4, 49.75, T)
    for d, j, r in ((-1, "raja_singa", dict(marah=.6, mata=1.1, buka=.25)), (1, "raiga", dict(marah=.6, mata=1.1, buka=.2, listrik=.8 * (1 - s)))):
        hewan(m, T, j, V(d * (3.72 - .12 * s), YA, .15), -d * pi / 2, "Sword_Idle", T, r)
    y = lerp(.55, -.35, ease(50.3, 51.2, T))
    orang(m, T, "ren", OR10, y, "Idle_Loop", T, dict(marah=.75, mata=1.1, buka=.95 * b, sedih=.2), 0, None, lambda w: _rentang(w, 1, .10 * s))
    orang(m, T, "kaito", OK10, .95 * pi / 2 * .62, "Idle_Loop", T + 1, dict(marah=.5, mata=1.05, senyum=-.3), 0, None, lambda w: _rentang(w, 1))
    for o, z in ((OR10, 0), (OK10, .4), (RS10, .2), (RGS, .6)):
        riak_kaki(m, T, o, z)
    dua_pedang(m, T)
    tua(m, T, KEL, 0, "Idle_Loop", T, dict(telinga=.1))


def semua10_(m, T):
    """Kami percaya padanya. Dan kami kehilangan semua orang."""
    senja(m, T, (0, 3, 0), .03)
    air(m, T)
    b = bicara(T) if 52.1 < T < 53.0 or 53.3 < T < 54.95 else 0
    pasukan_henti(m, T)
    for d, j, r in ((-1, "raja_singa", dict(marah=.2, mata=1.0, buka=.05)), (1, "raiga", dict(marah=.3, mata=1.05, buka=.05))):
        hewan(m, T, j, V(d * 3.6, YA, .15), -d * pi / 2, "Sword_Idle", T, r)
    h = ease(52.0, 52.7, T)

    def v(w):
        w = _rentang(w, 1 - h)
        w[15:18] = lerp(w[15:18], w[0:3] + V(.10, .62, .52), h)               # tangan di dada
        return w
    orang(m, T, "ren", OR10, .12, "Idle_Loop", T, dict(marah=.35 * (1 - h), mata=lerp(1.0, .72, ease(53.3, 54.3, T)), buka=.95 * b, sedih=.45 + .4 * ease(53.2, 54, T), alis=.5, tunduk=.10 * ease(53.4, 54.4, T)), 0, None, v)
    orang(m, T, "kaito", OK10, .40, "Idle_Loop", T + 1, dict(marah=.05, mata=lerp(.9, .30, ease(53.2, 54.0, T)), senyum=-.35, sedih=.5, tunduk=.22 * ease(53.2, 54.0, T)), 0, None, lambda w: _rentang(w, 1 - h))
    dua_pedang(m, T)
    tua(m, T, KEL, 0, "Idle_Loop", T, dict(telinga=.1))


def siapa10_(m, T):
    """Lalu siapa yang membunuhnya?"""
    senja(m, T, (3, 3, 0), .03)
    air(m, T)
    b = bicara(T) if 55.5 < T < 56.6 else 0
    e = ease(55.2, 56.0, T)
    pasukan_henti(m, T)

    def v(w):
        w[15:18] = lerp(w[0:3] + V(.55, .95, .55), w[0:3] + V(.62, .02, .45), e)
        w[12:15] = lerp(w[0:3] + V(-.45, .55, .62), w[0:3] + V(-.55, .05, .42), e)
        return w
    hewan(m, T, "raiga", RGS, -pi / 2 + .20, "Sword_Idle", T, dict(marah=.55 - .5 * e, mata=1.05, buka=.95 * b, tunduk=-.04, cakar=.58), v=v)
    orang(m, T, "ren", OR10, .5, "Idle_Loop", T, dict(sedih=.4, mata=.9), 0)
    orang(m, T, "kaito", OK10, .8, "Idle_Loop", T + 1, dict(mata=.9, senyum=-.2), 0)
    hewan(m, T, "raja_singa", RS10, pi / 2, "Idle_Loop", T, dict(marah=.1))
    riak_kaki(m, T, RGS, .6)
    dua_pedang(m, T)


def tunjuk10_(m, T):
    """Lihat airnya."""
    senja(m, T, (0, 3, 0), .03)
    air(m, T)
    b = bicara(T) if 57.3 < T < 58.3 else 0
    pasukan_henti(m, T)
    k = ease(57.05, 57.45, T)

    def v(w):
        w[15:18] = lerp(w[15:18], w[0:3] + V(.42, .22, .92), k)
        return w
    orang(m, T, "kaito", OK10, -.12, "Idle_Loop", T, dict(marah=.35, mata=.85, buka=.95 * b, senyum=-.1, tunduk=.10 * k), 0, None, v)
    orang(m, T, "ren", OR10, .25, "Idle_Loop", T + 1, dict(marah=.1, mata=1.0, tunduk=.38 * ease(57.9, 58.5, T)), 0)
    hewan(m, T, "raja_singa", RS10, pi / 2 - .3, "Idle_Loop", T, dict(marah=.1, tunduk=.35 * ease(58.0, 58.7, T)))
    hewan(m, T, "raiga", RGS, -pi / 2 + .3, "Idle_Loop", T, dict(marah=.1, tunduk=.35 * ease(58.0, 58.7, T)))
    for o, z in ((OR10, 0), (OK10, .4), (RS10, .2), (RGS, .6)):
        riak_kaki(m, T, o, z)
    dua_pedang(m, T)


def cermin10_(m, T):
    """Semua orang punya bayangan."""
    senja(m, T, (0, 3, 0), .02)
    air(m, T, 1)

    def g(z):
        hewan(z, T, "raja_singa", RS10 * V(1, 0, 1), .15, "Idle_Loop", T, dict(marah=.05, tunduk=.30), sela=.5)
        orang(z, T, "ren", OR10 * V(1, 0, 1), .05, "Idle_Loop", T, dict(tunduk=.30, mata=.9), 0, sela=.5)
        orang(z, T, "kaito", OK10 * V(1, 0, 1), -.05, "Idle_Loop", T + 1, dict(tunduk=.25, mata=.85), 0, sela=.5)
        hewan(z, T, "raiga", RGS * V(1, 0, 1), -.15, "Idle_Loop", T + 2, dict(marah=.05, tunduk=.30), sela=.5)
        for i, (x, y) in enumerate(((-5.4, -1.0), (-2.2, -2.3), (2.2, -2.3), (5.4, -1.0))):
            hewan(z, T, "singa" if x < 0 else "serigala", V(x, 0, y), 0, "Idle_Loop", T + i, dict(tunduk=.25, rupa=i, kulit=(31, 25, 12, 28)[i]), sela=.5)
    cermin(m, g)


BERUBAH = ((61.62, "serigala"), (62.10, "singa"), (62.55, "guru"), (62.98, "envy"))


def _bayang_kelinci(m, T, o):
    """Bayangannya terus berganti: serigala, singa, seorang biksu, lalu wajah tanpa wajah."""
    k = [("kelinci", 0.0)] + [(n, t) for t, n in BERUBAH]
    for i, (n, t0) in enumerate(k):
        t1 = k[i + 1][1] if i + 1 < len(k) else 999
        a = ease(t0 - .09, t0 + .09, T) * (1 - ease(t1 - .09, t1 + .09, T)) if i else 1 - ease(t1 - .09, t1 + .09, T)
        if a < .04:
            continue

        def g(z, n=n, a=a):
            if n == "kelinci":
                tua(z, T, o, 0, "Idle_Loop", T, dict(telinga=.1, lantai=0), s_=a)
            elif n in ("serigala", "singa"):
                hewan(z, T, n, o, 0, "Sword_Idle", T, dict(buka=.6, marah=.6, cahaya=5), s=a)
            elif n == "guru":
                biksu(z, T, o, 0, a * 1.0)
            else:
                v = napas(KHAS[DENGKI], T, 1.2)
                sosok(z, T, f"dosa{DENGKI}", o, 0, v, TINGGI[3] * a * 1.12, 0, 0, 0, dict(tunduk=.10, toleh=.06 * sin(2 * T)))
        bayang_saja(m, g)


def ganti_bayang10_(m, T):
    """Tetapi bayangan kelinci tua itu terus berubah."""
    senja(m, T, (0, 3, -8), .02)
    air(m, T, 1)
    o = KEL * V(1, 0, 1)
    tua(m, T, o, 0, "Idle_Loop", T, dict(telinga=.1, lantai=0, mata=lerp(.8, 1.1, ease(63.0, 63.5, T))))
    _bayang_kelinci(m, T, o)
    for i, (t0, _) in enumerate(BERUBAH):
        riak(m, o, T - t0 + .1, 2.4, .9, 3, .03)
    garis_depan(m, T, 3.9, "diam", dekat=8)


def oh10_(m, T):
    """Oh. Pintar sekali."""
    senja(m, T, KEL + V(0, 3, 1), .02)
    air(m, T)
    b = bicara(T) if 64.45 < T < 65.05 or 65.35 < T < 66.45 else 0
    e = ease(65.0, 65.6, T)
    k = ease(66.2, 66.9, T)
    tua(m, T, KEL, .05, "Idle_Loop", .6 * T, dict(telinga=.10 - .35 * e, buka=.85 * b, mata=lerp(1.15, .72, e), iri=e, tunduk=.10 - .16 * e, toleh=.10 * sin(1.1 * T)), bungkuk=.26 * (1 - e))
    riak_kaki(m, T, KEL)
    garis_depan(m, T, 3.9, "siaga", dekat=8)
    if k > 0:                                                                  # uap hijau mulai merembes dari bawah jubahnya
        for i in range(12):
            z = (.8 * T + .083 * i) % 1
            a = 2.4 * i
            m.ball(KEL + V(.55 * sin(a), .2 + 2.2 * z, .55 * cos(a)), .06 * k * (1 - z), PIJAR, 5, n=6, m=4)


# ############################################################ adegan 7: Envy
def envy(m, T, o, yaw, v=None, r=None, s=1.12, senj=0.0, salto=0.0, guling=0.0, rig=None):
    v = napas(KHAS[DENGKI], T, 1.0) if v is None else v
    rr = dict(r or {})
    if rig is not None:
        rr["_rig"] = rig
    return sosok(m, T, f"dosa{DENGKI}", o, yaw, v, TINGGI[3] * s, salto, guling, senj, rr)


def _para_pahlawan(m, T, mundur=0.0):
    orang(m, T, "ren", OR10, pi, "Sword_Idle", T, None, 0)
    orang(m, T, "kaito", OK10, pi, "Sword_Idle", T + 1, None, 0)
    hewan(m, T, "raja_singa", RS10, pi - .35, "Sword_Idle", T)
    hewan(m, T, "raiga", RGS, pi + .35, "Sword_Idle", T, dict(listrik=.5))
    dua_pedang(m, T)


def envy10_(m, T):
    """Envy."""
    senja(m, T, KEL + V(0, 3, 1), .03 + .10 * denyut(67.05, 67.5, T))
    air(m, T)
    e = ease(67.02, 67.42, T)
    if e < 1:
        tua(m, T, KEL, .05, "Idle_Loop", .6 * T, dict(telinga=-.25, mata=.72, iri=1, tunduk=-.06), bungkuk=0, s_=1 - .9 * e, tongkat_=1.0 if e < .4 else 0)
    if e > .05:
        a = ease(67.2, 67.6, T)
        v = lerp(SIKAP["jongkok"], KHAS[DENGKI], a)
        v[12:15] = lerp(v[12:15], V(-1.0, 2.25, .55), ease(67.35, 67.75, T) * (1 - .5 * ease(68.1, 68.6, T)))
        v[15:18] = lerp(v[15:18], V(1.0, 1.55, .62), ease(67.35, 67.75, T))
        envy(m, T, KEL, .05, napas(v, T, .8), dict(toleh=.08 * sin(3 * T), tunduk=.05), 1.12 * (.35 + .65 * e))
    kabut_iri(m, T, KEL + V(0, .2, 0), T - 67.02, 1.25, 3, 1.0)
    percik_air(m, KEL * V(1, 0, 1), T - 67.05, 34, 1.5, 9)
    riak(m, KEL, T - 67.1, 3.4, 1.4, 3, .03)
    riak_kaki(m, T, KEL, 0, 1.0)
    garis_depan(m, T, 3.9 + .6 * ease(67.1, 67.8, T), "siaga", dekat=8)


def _pz(T, *k):
    return float(PchipInterpolator([a for a, _ in k], [b for _, b in k])(np.clip(T, k[0][0], k[-1][0])))


def pengejar(m, T, z0, laju, t0, kaito=False):
    """Raiga dan dua kawan mengejar."""
    for i, (n, x, dz) in enumerate((("raiga", .9, 0.0), ("ren", -1.1, 2.2), ("kaito", 2.4, 2.6)) if kaito else (("raiga", .9, 0.0), ("ren", -1.1, 2.2))):
        o = V(x, YA, z0 + dz - laju * (T - t0))
        if n == "raiga":
            hewan(m, T, n, o, pi, "Sprint_Loop", T, dict(marah=.8, buka=.5, listrik=.8))
        else:
            orang(m, T, n, o, pi, "Sprint_Loop", T + .3 * i, dict(marah=.6), 0)
        percik_air(m, o * V(1, 0, 1), (2.9 * T + .4 * i) % 1 * .55, 9, .8, 80 + i, .55)


GE = 69.92                                                                     # berubah menjadi elang


def elang10_(m, T):
    """Ia lari. Sebagai elang."""
    senja(m, T, (0, 3, -14), .03)
    air(m, T)
    z = _pz(T, (68.6, -8.2), (68.8, -8.8), (69.7, -15.2), (69.92, -16.4))
    if T < GE + .10:
        y = YA + max(0, 2.6 * ease(69.62, 69.98, T))
        w, rig = pose(campur(cuplik("Sprint_Loop", 1.15 * T), cuplik("NinjaJump_Idle_Loop", .3), ease(69.6, 69.8, T)))
        envy(m, T, V(.35, y, z), pi - .02, w, dict(tunduk=-.15), 1.12 * (1 - .8 * ease(GE - .08, GE + .1, T)), rig=rig)
        for i in range(2):
            if T < 69.6:
                percik_air(m, V(.35, 0, z), (2.9 * T + .5 * i) % 1 * .55, 12, 1.0, 90 + i, .55)
    if T > GE - .04:
        u = T - GE
        a = .28 + .55 * sin(9.5 * u + .8)
        q = V(.35 - 1.0 * u, 3.4 + 1.6 * u + .25 * sin(9.5 * u - .8) + .8 * u * u, -16.6 - 5.2 * u - 1.0 * u * u)
        elang(m, T, q, rot(pi + .25 * sin(2 * u)) @ roll(.25 * sin(2.2 * u)) @ tilt(-.28), 1.55 * ease(GE - .05, GE + .28, T), a)
        for i in range(6):
            t = u - .08 - .1 * i
            if t > 0:
                _bulu(m, V(.5 * (-1) ** i + .3 * sin(3 * t + i), 3.6 - .8 * t + .1 * i, -16.6 - .8 * i), V(sin(4 * t + i), -.3, cos(4 * t)), .42, .08, 38, .012)
    kabut_iri(m, T, V(.35, 2.0, -16.5), T - GE + .02, 1.3, 5, .9)
    pengejar(m, T, 1.8, 2.4, 68.75)
    garis_depan(m, T, 4.6, "sorak", z0=-26, z1=2, dekat=8)


ZU, TU = -24.6, 71.62                                                          # elang menukik, menjadi ular


def _jalur_ular(T):
    """Kepala ular pada detik T: melata ke hulu."""
    s = 8.8 * max(0, T - TU) + .4
    return s


def ular10_(m, T):
    """Sebagai ular."""
    senja(m, T, (0, 2, -28), .03)
    air(m, T)
    if T < TU + .05:
        u = (T - 71.25) / (TU - 71.25)
        q = V(-.6 + .7 * u, 6.2 * (1 - u ** 1.6) + .1, -20.2 - 4.4 * u)
        elang(m, T, q, rot(pi) @ tilt(.35 + .75 * u), 1.5, lerp(.5, 1.05, u))
    else:
        s = _jalur_ular(T)
        f = lambda w: V(.95 * sin(1.25 * w) * min(1, .3 + .35 * w), .10 + .12 * sin(2.5 * w + 1) ** 2, ZU - w)
        n = np.linspace(max(0, s - 5.6), s, 38)
        q = np.array([f(w) for w in n])
        k = ease(TU, TU + .3, T)
        h = f(s) + V(0, .55 * k, -.30)
        q[-6:, 1] += np.linspace(0, .50 * k, 6)
        d = unit(f(s + .1) - f(s - .1))
        ular(m, T, q, h, np.column_stack((unit(np.cross(up, d)), up, unit(np.cross(unit(np.cross(up, d)), up)))), 1.25, .27)
        for i in range(3):
            percik_air(m, f(s - 1.0 * i) * V(1, 0, 1), (3 * T + .33 * i) % 1 * .5, 8, .8, 100 + i, .5)
    percik_air(m, V(.1, 0, ZU), T - TU + .02, 40, 1.8, 11, .9)
    riak(m, V(.1, 0, ZU), T - TU, 4.0, 1.3, 3, .035)
    kabut_iri(m, T, V(.1, .0, ZU), T - TU, 1.1, 7, .8)
    dua_pasukan(m, T, ("sorak", "sorak"), 60, -58, -14, dekat=8)


GS = 72.98
Z_S0 = -31.4


def palsu10_(m, T):
    """Sebagai singa."""
    senja(m, T, (0, 3, -32), .03)
    air(m, T)
    if T < GS + .08:                                                           # ular menegakkan badan keluar dari air
        k = ease(72.62, GS, T)
        t = np.linspace(0, 1, 30)
        q = np.stack((.5 * np.sin(9 * t) * (1 - t), .1 + 3.0 * k * t ** 1.7, Z_S0 + 3.2 * (1 - t) ** 1.0 + .5 * np.sin(4 * t) * k), 1)
        ular(m, T, q, q[-1] + V(0, .12, -.10), rot(pi - .9 * k) @ tilt(-.1), 1.25 * (1 - .7 * ease(GS - .05, GS + .08, T)), .27)
    if T > GS - .04:
        z = Z_S0 - 5.6 * max(0, T - GS - .22)
        y = YA + 1.9 * max(0, sin(pi * min(1, (T - GS) / .55)))
        w = campur(cuplik("NinjaJump_Idle_Loop", .3), cuplik("Sprint_Loop", T), ease(GS + .35, GS + .55, T))
        singa_palsu(m, T, V(.1, y, z), pi - .9 * (1 - ease(GS + .1, GS + .6, T)), w, 0, dict(buka=.8), s=1.12 * ease(GS - .05, GS + .2, T))
        if T > GS + .55:
            for i in range(2):
                percik_air(m, V(.1, 0, z), (2.9 * T + .5 * i) % 1 * .55, 12, 1.1, 110 + i, .55)
    kabut_iri(m, T, V(0, .6, Z_S0), T - GS + .14, 1.45, 8, 1.0)
    percik_air(m, V(0, 0, Z_S0), T - GS - .02, 34, 1.6, 12, .9)
    dua_pasukan(m, T, ("sorak", "sorak"), 60, -62, -20, dekat=8)


# ############################################################ adegan 8: es, batu, dan kilat
TB = 75.02                                                                     # pedang Kaito menghunjam
PB = V(.95, 0, -2.3)


def z_palsu(T):
    """Singa palsu di sepanjang sungai."""
    return _pz(T, (74.4, -34.8), (75.5, -38.6), (76.0, -39.4), (76.6, -39.9), (77.5, -42.3), (78.4, -42.3))


def beku_(T):
    return 85.0 * ease(TB, TB + 1.15, T) if T > TB else 0.0


def _es_jalur(m, T):
    """Kristal tumbuh di belakang muka es."""
    q = np.random.default_rng(71).random((4, 90))
    x = np.where(q[0] < .5, -1, 1) * (3.4 + 3.2 * q[1])
    z = 1 - 44 * q[2]
    d = np.hypot(x - PB[0], z - PB[2])
    u = np.clip((beku_(T) - d) / 5.0, 0, 1)
    dinding_es(m, np.stack((x, 0 * x - .05, z), 1), u, .5 + .9 * q[3], 3)


def beku10_(m, T):
    """Kaito membekukan sungai."""
    senja(m, T, PB, .03, beku_(T), .10)
    air(m, T)
    a, k = ease(74.42, 74.80, T), ease(74.86, TB, T)                            # mengangkat, lalu menghunjam

    def v(w):
        x = lerp(SIKAP["siaga"], SIKAP["a_atas"], a)
        x[18:21] = unit(lerp(x[18:21], V(.30, .9, -.3), a))
        x[12:15] += V(.34, 0, .12) * a * (1 - k)
        x[15:18] += V(.40, 0, .12) * a * (1 - k)
        x = lerp(x, SIKAP["tancap"], k)
        x[18:21] = unit(lerp(x[18:21], V(0, -1, .12), k))
        return x
    y = lerp(YA, YE, ease(TB, TB + .1, T))
    sosok(m, T, "kaito", PB + V(0, y, 1.0), pi - .10, napas(v(None), T, .4), 1.05, 0, 0, 1.0, dict(marah=.9, mata=1.0, buka=.4 * k, sinar=1.0), hembus=(0, -.1, -.8))
    orang(m, T, "ren", V(-2.9, y, -2.6), pi, "Sword_Idle", T, dict(marah=.6), 0)
    hewan(m, T, "raiga", V(2.9, y, -4.4), pi, "Sword_Idle", T, dict(marah=.8, listrik=.8))
    orang(m, T, "bruna", V(-3.4, y, -13.0 - 6.8 * (T - 74.4)), pi, "Sprint_Loop", T, dict(marah=.5), 1.0)
    slip = ease(75.5, 75.9, T)
    singa_palsu(m, T, V(.4, y, z_palsu(T)), pi + .5 * sin(8 * T) * slip, "Sprint_Loop", T, dict(buka=.5), s=1.12, guling=.25 * sin(7 * T) * slip)
    _es_jalur(m, T)
    dua_pasukan(m, T, ("sorak", "sorak"), 70, -58, 2, dekat=8)
    t = T - TB
    if t > 0:
        for i in range(10):
            e = 2 * pi * i / 10
            kristal(m, PB + V(.42 * sin(e), -.05, .42 * cos(e) - .05), unit(V(.8 * sin(e), 1, .8 * cos(e))), .8 * ease(0, .2, t), .12, 0, .02)


@di_efek
def e_beku10_(T, eye):
    t = T - TB
    c = PB + V(0, .15, .1)
    return X.pukulan(c, t, 1.8, X.ES_, 0, 60, benih=3, kilat=.3) + X.dinding_kejut(PB + V(0, .02, 0), t, X.ES_, 34, 2.4, 1.0, 4)


# dinding batu Bruna
def dinding10(m, T, zc, t0, x0=-7.5, x1=7.5, h=4.6, benih=0, tembus=None, lubang=(0.0, 1.5)):
    """Deretan lempeng batu yang tumbuh dari es; tembus = detik Raiga menembusnya."""
    n = int((x1 - x0) / 1.15)
    q = np.random.default_rng(700 + benih).random((5, n))
    for i in range(n):
        x = x0 + (i + .5) * (x1 - x0) / n
        u = ease(t0 + .035 * abs(x), t0 + .035 * abs(x) + .30, T)
        if u < .02:
            continue
        H = h * (.75 + .5 * q[0, i])
        c = V(x + .2 * (q[1, i] - .5), 0, zc + .7 * (q[2, i] - .5))
        R = rot(.5 * (q[3, i] - .5)) @ roll(.16 * (q[4, i] - .5)) @ tilt(.12 * (q[1, i] - .5))
        if tembus is not None and T > tembus and abs(x - lubang[0]) < lubang[1]:   # sisa tunggul di mulut lubang
            kotak(m, c + V(0, .22, 0), (1.15, .5 + .3 * q[0, i], .9), CAT, (12, 50)[i % 2], R, .05)
            continue
        kotak(m, c + V(0, H * u / 2 - .15, 0), (1.22, H * u + .3, .95), CAT, (12, 50, 26)[(i + benih) % 3], R, .05)
        if u > .9:
            for j in range(3):                                                 # alur bercahaya bumi
                m.rod(c + R @ V(-.4 + .4 * j, H * .2 + .3 * j, .50), c + R @ V(-.2 + .3 * j, H * .55 + .2 * j, .50), .022, CAT, 32, 4)
    if T < t0 + 1.2:
        for i in range(0, n, 2):
            x = x0 + (i + .5) * (x1 - x0) / n
            debu(m, V(x, .1, zc + .8), T - t0 - .035 * abs(x), 1.6, 6, .9, .4)
    if tembus is not None:
        t = T - tembus
        serpih(m, V(lubang[0], 1.6, zc - .2), t, 26, 6.5, benih, .44, 12, 0.0, (0, 0, -3.5))
        serpih(m, V(lubang[0], 2.4, zc - .2), t, 16, 5.5, benih + 5, .32, 50, 0.0, (0, 0, -3))
        debu(m, V(lubang[0], .6, zc), t, 3.2, 12, 1.0, .5)


ZW0, TW0, TW1 = -44.0, 76.80, 77.14
BR10 = V(-3.3, YE, -30.0)


def es_arena(m, T, badai=0.0, cahaya=.03, pasukan=True, pusat=PB, belakang=True):
    senja(m, T, pusat, cahaya, beku_(max(T, 76.5)), badai)
    air(m, T)
    if pasukan:
        dua_pasukan(m, T, ("sorak", "sorak"), 74, -60, -14, dekat=8)
    if belakang:
        dinding10(m, T, ZW0, TW1, -8.2, 8.2, 5.2, 1)


def batu10_(m, T):
    """Bruna menaikkan dinding batu."""
    es_arena(m, T, .15)
    a, k = ease(76.32, 76.58, T), ease(76.62, TW0 - .03, T)

    def v(w):
        w = lerp(SIKAP["siaga"], SIKAP["a_hantam"], a)
        return lerp(w, SIKAP["t_hantam"], k)
    w = napas(v(None), T, .4)
    D = unit(lerp(V(.25, .9, -.2), V(.25, -.35, 1), k))
    w[18:21] = D
    sosok(m, T, "bruna", BR10, pi - .30, w, .98, 0, 0, 1.0, dict(marah=.9, buka=.6 * k, mata=1.0, bumi=1.0, arah2=D * V(-1, 1, 1)))
    if T > TW0:
        for i in range(7):                                                     # gelombang batu merambat dari kapak ke singa
            z = BR10[2] - 1.6 - 1.7 * i
            u = ease(TW0 + .045 * i, TW0 + .045 * i + .16, T) * (1 - .55 * ease(TW0 + .3 + .045 * i, TW0 + .8 + .045 * i, T))
            if u > .02:
                kotak(m, V(BR10[0] + .40 * (i + 1), .55 * u - .2, z), (.95, 1.3 * u, .8), CAT, (12, 50)[i % 2], rot(.6 * i) @ roll(.25 * (-1) ** i), .045)
    z = z_palsu(T)
    e = ease(77.38, 77.62, T)                                                    # menabrak dinding lalu berbalik
    singa_palsu(m, T, V(.9, YE + .7 * denyut(77.42, 77.85, T), z + 1.5 * ease(77.5, 78.0, T)), pi - pi * ease(77.6, 78.0, T) + .4 * sin(8 * T) * (1 - e), campur(cuplik("Sprint_Loop", T), cuplik("Sword_Idle", T), e), 0, dict(buka=.5 + .4 * e, mata=1.1), s=1.12, guling=.22 * sin(7 * T) * (1 - e))
    _es_jalur(m, T)


@di_efek
def e_batu10_(T, eye):
    t = T - TW0
    c = BR10 + V(.35, .1, -1.0)
    return X.pukulan(c, t, 1.4, X.EMAS_, 0, 60, benih=4, kilat=.2) + X.tanah_retak(c, t, X.EMAS_, 3.6, 5, 7) + X.debu_(V(0, .1, ZW0 + 1), t - .4, 3.4, T, 3)


ZW1, ZW2 = -15.5, -23.0
TR1, TR2 = 79.42, 80.24


def z_raiga(T):
    return _pz(T, (78.3, -4.8), (78.9, -10.4), (TR1, ZW1 + .4), (TR2, ZW2 + .4), (81.05, -30.8))


def terobos10_(m, T):
    """Raiga menembus semuanya dengan kilat di cakarnya."""
    es_arena(m, T, .30)
    dinding10(m, T, ZW1, 78.95, -5.2, 4.2, 4.2, 2, TR1, (-.6, 1.5))
    dinding10(m, T, ZW2, 79.15, -5.2, 4.2, 4.4, 3, TR2, (-.6, 1.5))
    z = z_raiga(T)
    f = max(denyut(TR1 - .22, TR1 + .30, T), denyut(TR2 - .22, TR2 + .30, T))

    def v(w):
        w[12:15] = lerp(w[12:15], w[0:3] + V(-.20, .92, .98), min(1, 1.5 * f))
        w[15:18] = lerp(w[15:18], w[0:3] + V(.24, 1.02, .98), min(1, 1.5 * f))
        return w
    o = V(lerp(.5, -.6, ease(78.2, 79.0, T)), YE, z)
    hewan(m, T, "raiga", o, pi, "Sprint_Loop", 1.15 * T, dict(marah=.95, buka=.85, mata=1.1, listrik=1.4), v=v, bungkuk=.25)
    for i in range(6):                                                         # jejak kilat di es
        g = np.random.default_rng(int(T * 15) * 13 + i).random(3)
        z1 = z + .8 + 1.5 * i
        if z1 < -5:
            petir(m, V(-.6 + .9 * (g[0] - .5), .10, z1), V(-.6 + 2.2 * (g[1] - .5), .12 + .5 * g[2], z1 + 1.5), .045 * (1 - i / 8), int(T * 15) * 5 + i, 1)
    orang(m, T, "ren", V(-2.2, YE, z + 7.5), pi, "Sprint_Loop", T, dict(marah=.6), 0)
    singa_palsu(m, T, V(.6, YE, -37.0), 0, "Sword_Idle", T, dict(buka=.4, mata=1.1), s=1.12)


@di_efek
def e_terobos10_(T, eye):
    d = []
    for t0, z in ((TR1, ZW1), (TR2, ZW2)):
        c = V(-.6, 2.2, z)
        d += X.pukulan(c, T - t0, 2.0, X.KILAT_, None, 80, benih=4, kilat=.25, laju=1.5) + X.debu_(V(-.6, .1, z), T - t0, 2.4, T, 5)
    return d


def beku2_10_(m, T):
    """Kaito membekukan sungai."""
    senja(m, T, PB, .03, beku_(T), .10)
    air(m, T)
    a, k = ease(74.42, 74.80, T), ease(74.86, TB, T)                            # mengangkat, lalu menghunjam

    def v(w):
        x = lerp(SIKAP["siaga"], SIKAP["a_atas"], a)
        x[18:21] = unit(lerp(x[18:21], V(.30, .9, -.3), a))
        x[12:15] += V(.34, 0, .12) * a * (1 - k)
        x[15:18] += V(.40, 0, .12) * a * (1 - k)
        x = lerp(x, SIKAP["tancap"], k)
        x[18:21] = unit(lerp(x[18:21], V(0, -1, .12), k))
        return x
    y = lerp(YA, YE, ease(TB, TB + .1, T))
    sosok(m, T, "kaito", PB + V(0, y, 1.0), pi - .10, napas(v(None), T, .4), 1.05, 0, 0, 1.0, dict(marah=.9, mata=1.0, buka=.4 * k, sinar=1.0), hembus=(0, -.1, -.8))
    orang(m, T, "ren", V(-2.9, y, -2.6), pi, "Sword_Idle", T, dict(marah=.6), 0)
    hewan(m, T, "raiga", V(2.9, y, -4.4), pi, "Sword_Idle", T, dict(marah=.8, listrik=.8))
    orang(m, T, "bruna", V(-3.4, y, -13.0 - 6.8 * (T - 74.4)), pi, "Sprint_Loop", T, dict(marah=.5), 1.0)
    slip = ease(75.5, 75.9, T)
    singa_palsu(m, T, V(.4, y, z_palsu(T)), pi + .5 * sin(8 * T) * slip, "Sprint_Loop", T, dict(buka=.5), s=1.12, guling=.25 * sin(7 * T) * slip)
    _es_jalur(m, T)
    dua_pasukan(m, T, ("sorak", "sorak"), 70, -58, 2, dekat=8)
    t = T - TB
    if t > 0:
        for i in range(10):
            e = 2 * pi * i / 10
            kristal(m, PB + V(.42 * sin(e), -.05, .42 * cos(e) - .05), unit(V(.8 * sin(e), 1, .8 * cos(e))), .8 * ease(0, .2, t), .12, 0, .02)


@di_efek
def e_beku2_10_(T, eye):
    t = T - TB
    c = PB + V(0, .15, .1)
    return X.pukulan(c, t, 1.8, X.ES_, 0, 60, benih=3, kilat=.3) + X.dinding_kejut(PB + V(0, .02, 0), t, X.ES_, 34, 2.4, 1.0, 4)

def batu2_10_(m, T):
    """Bruna menaikkan dinding batu."""
    es_arena(m, T, .15)
    a, k = ease(76.32, 76.58, T), ease(76.62, TW0 - .03, T)

    def v(w):
        w = lerp(SIKAP["siaga"], SIKAP["a_hantam"], a)
        return lerp(w, SIKAP["t_hantam"], k)
    w = napas(v(None), T, .4)
    D = unit(lerp(V(.25, .9, -.2), V(.25, -.35, 1), k))
    w[18:21] = D
    sosok(m, T, "bruna", BR10, pi - .30, w, .98, 0, 0, 1.0, dict(marah=.9, buka=.6 * k, mata=1.0, bumi=1.0, arah2=D * V(-1, 1, 1)))
    if T > TW0:
        for i in range(7):                                                     # gelombang batu merambat dari kapak ke singa
            z = BR10[2] - 1.6 - 1.7 * i
            u = ease(TW0 + .045 * i, TW0 + .045 * i + .16, T) * (1 - .55 * ease(TW0 + .3 + .045 * i, TW0 + .8 + .045 * i, T))
            if u > .02:
                kotak(m, V(BR10[0] + .40 * (i + 1), .55 * u - .2, z), (.95, 1.3 * u, .8), CAT, (12, 50)[i % 2], rot(.6 * i) @ roll(.25 * (-1) ** i), .045)
    z = z_palsu(T)
    e = ease(77.38, 77.62, T)                                                    # menabrak dinding lalu berbalik
    singa_palsu(m, T, V(.9, YE + .7 * denyut(77.42, 77.85, T), z + 1.5 * ease(77.5, 78.0, T)), pi - pi * ease(77.6, 78.0, T) + .4 * sin(8 * T) * (1 - e), campur(cuplik("Sprint_Loop", T), cuplik("Sword_Idle", T), e), 0, dict(buka=.5 + .4 * e, mata=1.1), s=1.12, guling=.22 * sin(7 * T) * (1 - e))
    _es_jalur(m, T)


@di_efek
def e_batu2_10_(T, eye):
    t = T - TW0
    c = BR10 + V(.35, .1, -1.0)
    return X.pukulan(c, t, 1.4, X.EMAS_, 0, 60, benih=4, kilat=.2) + X.tanah_retak(c, t, X.EMAS_, 3.6, 5, 7) + X.debu_(V(0, .1, ZW0 + 1), t - .4, 3.4, T, 3)

def terobos2_10_(m, T):
    """Raiga menembus semuanya dengan kilat di cakarnya."""
    es_arena(m, T, .30)
    dinding10(m, T, ZW1, 78.95, -5.2, 4.2, 4.2, 2, TR1, (-.6, 1.5))
    dinding10(m, T, ZW2, 79.15, -5.2, 4.2, 4.4, 3, TR2, (-.6, 1.5))
    z = z_raiga(T)
    f = max(denyut(TR1 - .22, TR1 + .30, T), denyut(TR2 - .22, TR2 + .30, T))

    def v(w):
        w[12:15] = lerp(w[12:15], w[0:3] + V(-.20, .92, .98), min(1, 1.5 * f))
        w[15:18] = lerp(w[15:18], w[0:3] + V(.24, 1.02, .98), min(1, 1.5 * f))
        return w
    o = V(lerp(.5, -.6, ease(78.2, 79.0, T)), YE, z)
    hewan(m, T, "raiga", o, pi, "Sprint_Loop", 1.15 * T, dict(marah=.95, buka=.85, mata=1.1, listrik=1.4), v=v, bungkuk=.25)
    for i in range(6):                                                         # jejak kilat di es
        g = np.random.default_rng(int(T * 15) * 13 + i).random(3)
        z1 = z + .8 + 1.5 * i
        if z1 < -5:
            petir(m, V(-.6 + .9 * (g[0] - .5), .10, z1), V(-.6 + 2.2 * (g[1] - .5), .12 + .5 * g[2], z1 + 1.5), .045 * (1 - i / 8), int(T * 15) * 5 + i, 1)
    orang(m, T, "ren", V(-2.2, YE, z + 7.5), pi, "Sprint_Loop", T, dict(marah=.6), 0)
    singa_palsu(m, T, V(.6, YE, -37.0), 0, "Sword_Idle", T, dict(buka=.4, mata=1.1), s=1.12)


@di_efek
def e_terobos2_10_(T, eye):
    d = []
    for t0, z in ((TR1, ZW1), (TR2, ZW2)):
        c = V(-.6, 2.2, z)
        d += X.pukulan(c, T - t0, 2.0, X.KILAT_, None, 80, benih=4, kilat=.25, laju=1.5) + X.debu_(V(-.6, .1, z), T - t0, 2.4, T, 5)
    return d

def terobos3_10_(m, T):
    """Raiga menembus semuanya dengan kilat di cakarnya."""
    es_arena(m, T, .30)
    dinding10(m, T, ZW1, 78.95, -5.2, 4.2, 4.2, 2, TR1, (-.6, 1.5))
    dinding10(m, T, ZW2, 79.15, -5.2, 4.2, 4.4, 3, TR2, (-.6, 1.5))
    z = z_raiga(T)
    f = max(denyut(TR1 - .22, TR1 + .30, T), denyut(TR2 - .22, TR2 + .30, T))

    def v(w):
        w[12:15] = lerp(w[12:15], w[0:3] + V(-.20, .92, .98), min(1, 1.5 * f))
        w[15:18] = lerp(w[15:18], w[0:3] + V(.24, 1.02, .98), min(1, 1.5 * f))
        return w
    o = V(lerp(.5, -.6, ease(78.2, 79.0, T)), YE, z)
    hewan(m, T, "raiga", o, pi, "Sprint_Loop", 1.15 * T, dict(marah=.95, buka=.85, mata=1.1, listrik=1.4), v=v, bungkuk=.25)
    for i in range(6):                                                         # jejak kilat di es
        g = np.random.default_rng(int(T * 15) * 13 + i).random(3)
        z1 = z + .8 + 1.5 * i
        if z1 < -5:
            petir(m, V(-.6 + .9 * (g[0] - .5), .10, z1), V(-.6 + 2.2 * (g[1] - .5), .12 + .5 * g[2], z1 + 1.5), .045 * (1 - i / 8), int(T * 15) * 5 + i, 1)
    orang(m, T, "ren", V(-2.2, YE, z + 7.5), pi, "Sprint_Loop", T, dict(marah=.6), 0)
    singa_palsu(m, T, V(.6, YE, -37.0), 0, "Sword_Idle", T, dict(buka=.4, mata=1.1), s=1.12)


@di_efek
def e_terobos3_10_(T, eye):
    d = []
    for t0, z in ((TR1, ZW1), (TR2, ZW2)):
        c = V(-.6, 2.2, z)
        d += X.pukulan(c, T - t0, 2.0, X.KILAT_, None, 80, benih=4, kilat=.25, laju=1.5) + X.debu_(V(-.6, .1, z), T - t0, 2.4, T, 5)
    return d


# duel: Raiga melawan singa palsu, sumbu x, di depan dinding
AD = V(0, YE, -36.8)
LAMBAT.update(duel10_=((0, 1), (82.02, 1), (82.10, .30), (82.62, .30), (82.72, 1.30), (83.9, 1.30)))
H1, H2, H3, H4 = 81.34, 81.72, 82.10, 82.62                                    # cakar Raiga, balasan singa, pukulan ke atas, bantingan


def _bersilang(v, k):
    """Kedua cakar di depan dada."""
    v = v.copy()
    v[12:15], v[15:18] = lerp(v[12:15], v[0:3] + V(.10, .95, .72), k), lerp(v[15:18], v[0:3] + V(-.10, .72, .80), k)
    return v


_VR = kunci_pose((80.9, "lari"), (81.10, "a_pukul"), (H1, "t_pukul"), (81.52, "l_pukul"), (H2, "hindar"), (81.90, "jongkok"), (H3, _ubah("t_pukul", pinggul=(0, 1.34, .30), condong=(-.12, 0), kiri=(-.72, 1.60, -.10), kanan=(.02, 3.05, .82))), (82.32, "udara"), (82.50, "a_hantam"), (H4, "t_hantam"), (82.85, "l_hantam"), (83.3, "siaga"), (84, "siaga"))
_VL = kunci_pose((80.9, "siaga"), (81.2, _ubah("tangkis", kiri=(-.12, 2.10, .80), kanan=(.20, 2.0, .80))), (H1, _ubah("tangkis", kiri=(-.12, 2.10, .72), kanan=(.20, 2.0, .72))), (81.52, "a_pukul"), (H2, "t_pukul"), (81.92, "l_pukul"), (H3, "kena_muka"), (82.35, "kena"), (H4, "kena"), (82.9, "rebah"), (84, "rebah"))
_XR = PchipInterpolator([80.9, H1, H2, 81.9, H3, 82.4, H4, 83.1, 84], [4.4, 1.50, 1.45, 1.30, .92, .92, .75, .80, .80])
_YR = PchipInterpolator([80.9, 82.0, H3, 82.42, H4, 82.70, 84], [0, 0, .25, 2.55, .25, 0, 0])
_XL = PchipInterpolator([80.9, H1, H2, H3, 82.45, H4, 82.95, 84], [-1.2, -1.25, -.98, -.95, -.80, -.75, -1.9, -2.0])
_YL = PchipInterpolator([80.9, 82.05, H3, 82.42, H4, 82.80, 83.0, 84], [0, 0, .3, 2.75, .35, .30, .05, .05])


def duel10_(m, T):
    """Cakar lawan cakar: silang, elak, angkat, banting."""
    es_arena(m, T, .45, .03 + .05 * denyut(H3 - .05, H3 + .25, T))
    o = AD + V(float(_XR(T)), float(_YR(T)), 0)
    p = AD + V(float(_XL(T)), float(_YL(T)), 0)
    hewan_v(m, T, "raiga", o, -pi / 2 + .22, _VR(T), dict(marah=.95, buka=.8, mata=1.1, listrik=1.3, cakar=.62))
    g = 1.35 * ease(H4 - .08, H4 + .14, T)                                      # terbanting telentang
    singa_palsu_v(m, T, p + V(0, -1.45 * ease(H4 - .06, H4 + .14, T), 0), pi / 2 - .15, _VL(T), dict(buka=.8, mata=1.1 if T < H4 else .5), salto=-.35 * ease(H3, H3 + .25, T) - g)
    for t0, q, u, w in ((H1, (.55, 2.35), (1.5, -.9, .5), 4), (H3, (-.35, 2.7), (.7, 2.6, .5), 4), (H4, (-.1, 2.2), (.5, -2.4, .7), 4)):
        t = T - t0 + .08
        if 0 < t < .45:
            for i in range(3):
                a = np.linspace(-1, 1, 13)
                c = AD + V(q[0] - .5 * u[0] + .16 * i, q[1] + _YR(t0) * .6, .75 + .06 * i)
                j = c + np.stack((.5 * u[0] * a + .35 * (1 - a * a), .5 * u[1] * a, u[2] * (1 - a * a)), 1)
                sabetan(m, j[:max(3, int(13 * min(1, t / .09)))], np.broadcast_to(V(.15, .06, 0), (max(3, int(13 * min(1, t / .09))), 3)), min(.96, .05 + 2.1 * max(0, t - .1)), w)
    if T > H4:
        q = AD + V(-.9, 0, .1)
        serpih(m, q, T - H4 - .03, 22, 5.5, 9, .34, 28, 0.0)
        retak(m, q + V(0, .03, 0), 2.8 * ease(H4, H4 + .15, T), .9, 4)
    kabut_iri(m, T, AD + V(-1.9, .1, 0), T - 83.35, 1.3, 12, 1.3)


def singa_palsu_v(m, T, o, yaw, v, r=None, **k):
    return hewan_v(m, T, "singa", o, yaw, v, dict(dict(topeng=1.0, kulit=47, kain=ZAITUN, rupa=3, cahaya=5), **(r or {})), s=1.12, **k)


@di_efek
def e_duel10_(T, eye):
    d = X.pukulan(AD + V(.05, 2.55, .5), T - H1, 1.1, X.KILAT_, None, 40, benih=2, kilat=.2) + X.pukulan(AD + V(-.4, 3.1, .5), T - H3, 1.9, X.KILAT_, None, 80, benih=3, kilat=.3, laju=1.4)
    q = AD + V(-.9, .12, .2)
    return d + X.pukulan(q + V(0, .5, 0), T - H4, 1.2, X.KILAT_, None, 60, benih=6, kilat=.10, laju=1.6) + X.dinding_kejut(q, T - H4, X.ES_, 9, .8, .5)


# ############################################################ adegan 9: wajah terakhir
EN = V(-1.2, YE, -37.4)                                                         # tempat Envy berdiri sampai akhir
KT = V(-.35, YE, -33.4)
YK = atan2_(EN[0] - KT[0], EN[2] - KT[2])


def _raiga_siaga(m, T, o, yaw, k=1.0, r=None):
    """k = 1 cakar terangkat, 0 = ragu dan turun."""
    def v(w):
        w[12:15] = w[0:3] + lerp(V(-.56, .02, .40), V(-.42, .72, .72), k)
        w[15:18] = w[0:3] + lerp(V(.58, .02, .40), V(.46, .86, .72), k)
        return w
    return hewan(m, T, "raiga", o, yaw, "Sword_Idle", T, dict(dict(marah=.2 + .6 * k, buka=.12 + .2 * k, mata=1.05, listrik=.25 + .75 * k), **(r or {})), v=v)


def _kaito(m, T, o, yaw, k=1.0, r=None, klip="Sword_Idle"):
    """k = 1 pedang siaga di samping, 0 = ujungnya turun."""
    def v(w):
        w[15:18] = w[0:3] + lerp(V(.66, -.10, .26), V(.62, .42, .52), k)
        w[18:21] = unit(lerp(V(.34, -.72, .55), V(.42, .86, .28), k))
        return w
    return orang(m, T, "kaito", o, yaw, klip, T, dict(dict(marah=.6, mata=1.0, senyum=-.2), **(r or {})), .8, None, v if klip != "Sprint_Loop" else None)


def ganti10_(m, T):
    """Envy mencoba satu wajah terakhir: wajah Ren."""
    es_arena(m, T, .50)
    kabut_iri(m, T, AD + V(-1.9, .1, 0), T - 83.35, 1.3, 12, 1.3)
    for i in range(4):                                                         # asap terus bergulung sampai sosoknya keluar
        kabut_iri(m, T, V(-1.8 + .25 * (-1) ** i, .1, -37.9), T - 83.75 - .42 * i, 1.45, 20 + i, 1.15)
    k = ease(85.6, 86.1, T)
    if T > 84.95:
        z = _pz(T, (84.9, -38.7), (86.1, EN[2]), (88, EN[2]))
        o = V(lerp(-1.7, EN[0], ease(84.9, 86.1, T)), YE, z)

        def v(w):
            w[12:15] = lerp(w[12:15], w[0:3] + V(-.62, .62, .72), k)
            return w
        orang(m, T, "ren", o, .18, campur(cuplik("Walk_Loop", T), cuplik("Idle_Loop", T), ease(85.8, 86.2, T)), None, dict(marah=-.1, senyum=.30 * k, mata=1.0), 0, None, v)
    y = atan2_(EN[0] - 1.35, EN[2] + 35.0)
    _raiga_siaga(m, T, V(1.35, YE, -35.0), y, 1 - .8 * ease(85.9, 86.6, T))
    u = ease(84.2, 85.2, T)
    o = V(lerp(2.0, KT[0], u), YE, lerp(-27.0, KT[2], u))
    if u < 1:
        _kaito(m, T, o, lerp(pi + .3, 2 * pi + YK if YK < 0 else YK, u), 0, klip=campur(cuplik("Sprint_Loop", T), cuplik("Sword_Idle", T), ease(84.95, 85.2, T)))
    else:
        _kaito(m, T, KT, YK, 0)


def _ren_palsu(m, T, r=None, k=1.0, toleh=0.0):
    def v(w):
        w[12:15] = lerp(w[12:15], w[0:3] + V(-.55, .60, .80), k)
        return w
    return orang(m, T, "ren", EN, atan2_(KT[0] - EN[0], KT[2] - EN[2]) + toleh, "Idle_Loop", T, dict(dict(marah=-.1, senyum=.35, mata=1.0), **(r or {})), 0, None, v)


def tipu10_(m, T):
    """Kaito. Kau mengenalku. Iya kan?"""
    es_arena(m, T, .55)
    b = bicara(T) if 87.45 < T < 88.08 or 88.45 < T < 89.1 or 89.4 < T < 89.95 else 0
    g = ease(89.95, 90.2, T)
    a = _ren_palsu(m, T, dict(buka=.9 * b, senyum=.35 + .25 * g, mata=1.0 - .22 * g, tunduk=-.02 + .05 * g), 1.0 - .3 * g)
    u = ease(88.0, 90.2, T)                                                     # Raiga diam-diam memutar ke belakang
    o = lerp(V(1.35, YE, -35.0), RA0, u) + V(.9 * sin(pi * u), 0, 0)
    if u > .01 and u < .99:
        hewan(m, T, "raiga", o, lerp(pi - .55, atan2_(EN[0] - RA0[0], EN[2] - RA0[2]) + 2 * pi, u) if False else pi - .3, "Walk_Loop", T, dict(marah=.35, listrik=.3), bungkuk=.2)
    else:
        _raiga_siaga(m, T, o, atan2_(EN[0] - o[0], EN[2] - o[2]), .2 + .3 * u)
    _kaito(m, T, KT, YK, 0)
    if g > .02:                                                                # sekilas matanya berpijar hijau
        yaw = atan2_(KT[0] - EN[0], KT[2] - EN[2])
        w, rig = pose(cuplik("Idle_Loop", T))
        H = rot(yaw) @ rig["H"]
        c = EN + 1.05 * (rot(yaw) @ (w[0:3] + rig["D"] @ V(0, 1.16, .02) - V(0, 1.35, 0)) + V(0, 1.35, 0)) + 1.05 * (H @ V(0, .37, .05))
        for d in (-1, 1):
            m.ball(c + 1.05 * (H @ V(.155 * d, .0, .475)), .042 * g, PIJAR, 5, n=9, m=7)


def tahu10_(m, T):
    """Ren tidak akan pernah perlu bertanya."""
    es_arena(m, T, .60)
    b = bicara(T) if 90.75 < T < 92.85 else 0
    e = denyut(90.5, 91.0, T)
    _kaito(m, T, KT, YK, 0, dict(marah=.15 + .5 * ease(92.2, 92.9, T), mata=lerp(1.0, .25, e) if T < 91 else .92, senyum=.20 - .2 * ease(92.3, 92.9, T), buka=.9 * b))
    _ren_palsu(m, T, dict(senyum=.1), .7)


def _tinggi_lempeng(i, h=5.2, benih=1, x0=-8.2, x1=8.2):
    n = int((x1 - x0) / 1.15)
    q = np.random.default_rng(700 + benih).random((5, n))
    return x0 + (i + .5) * (x1 - x0) / n + .2 * (q[1, i] - .5), h * (.75 + .5 * q[0, i]), ZW0 + .7 * (q[2, i] - .5)


_LR = _tinggi_lempeng(8)
RA0 = V(.95, YE, -38.4)


def ren_dinding(m, T, r=None):
    """Ren yang asli muncul di puncak dinding batu."""
    t = T - 93.45
    if t < 0:
        return
    y = min(_LR[1], _LR[1] - 3.4 + 9.2 * t - 6.6 * t * t) if t < .55 else _LR[1]
    k = ease(.45, .9, t)

    def v(w):
        w[15:18] = lerp(w[15:18], w[0:3] + V(.62, 1.55, .20), k)
        w[18:21] = unit(lerp(w[18:21], V(.35, .9, .1), k))
        return w
    orang(m, T, "ren", V(_LR[0], y, _LR[2] - .9 * (1 - ease(.1, .5, t))), .1, campur(cuplik("NinjaJump_Idle_Loop", .3), cuplik("Sword_Idle", T), ease(.4, .7, t)), None, dict(dict(marah=.6, senyum=.2, mata=1.0, sinar=.6), **(r or {})), 1.0, None, v)


def _raiga_lompat(T):
    """Letak Raiga: menekuk lutut, melompat melewati Envy, menggantung di badai."""
    if T < 94.42:
        return RA0
    t = T - 94.42
    x = _pz(T, (94.42, RA0[0]), (95.3, .5), (96.9, -.6))
    z = _pz(T, (94.42, RA0[2]), (95.3, -39.2), (96.9, -40.2))
    y = _pz(T, (94.42, 0), (94.62, 2.3), (95.0, 6.0), (95.6, 7.7), (96.9, 8.4))
    return V(x, YE + y, z)


def sekarang10_(m, T):
    """Raiga. Sekarang."""
    es_arena(m, T, .60 + .3 * ease(94.0, 94.9, T))
    b = bicara(T) if 93.35 < T < 94.0 or 94.2 < T < 94.8 else 0
    k = ease(94.2, 94.5, T)
    _kaito(m, T, KT, YK, 0, dict(buka=.9 * b, marah=.8))
    _ren_palsu(m, T, dict(senyum=lerp(.3, -.3, ease(93.5, 94.0, T)), mata=1.0 + .2 * ease(93.5, 94, T), marah=.3 * k, toleh=0), .7 * (1 - ease(93.6, 94.1, T)))
    ren_dinding(m, T)
    o = _raiga_lompat(T)
    y = atan2_(EN[0] - RA0[0], EN[2] - RA0[2])
    if T < 94.42:
        c = ease(93.6, 94.2, T)
        hewan_v(m, T, "raiga", o, y, napas(lerp(SIKAP["siaga"], SIKAP["jongkok"], c), T, .6), dict(marah=.9, buka=.3, mata=1.1, listrik=.4 + .9 * c))
    else:
        hewan_v(m, T, "raiga", o, y, lerp(SIKAP["jongkok"], SIKAP["udara"], ease(94.42, 94.62, T)), dict(marah=.95, buka=.6, mata=1.1, listrik=1.4))
        debu(m, RA0, T - 94.44, 2.4, 9, .8, .4)


def ibu2_10_(m, T):
    """Ini untuk ibuku!"""
    k = ease(95.0, 95.8, T)
    es_arena(m, T, .97, .03, True)
    b = bicara(T) if 94.95 < T < 96.75 else 0
    o = _raiga_lompat(T)
    v = lerp(SIKAP["udara"], sik((0, 1.35, 0), (-.18, 0), .10, (-.26, .62, -.42), (.28, .86, .30), (-.62, 3.05, .10), (.66, 3.10, .05), (0, 1, 0)), k)
    a = hewan_v(m, T, "raiga", o, .25 + .10 * sin(T), napas(v, T, .5), dict(marah=.75, mata=1.05, buka=.95 * b, listrik=1.6, cakar=.66, tunduk=-.06))
    j = int(T * 15)
    g = np.random.default_rng(j).random(4)
    for i, d in enumerate((-1, 1)):                                            # kilat turun ke kedua cakar
        if (j + i) % 3 != 2:
            h = o + V(.72 * d, 3.55, 0)
            petir(m, h + V(2.2 * (g[i] - .5) + 1.5 * d, 11, -5), h, .07 + .03 * g[2], j * 2 + i, 2)
    _ren_palsu(m, T, dict(mata=1.25, senyum=-.5, sedih=.4, marah=0, tunduk=-.4), 0)
    ren_dinding(m, T)
    _kaito(m, T, KT + V(2.4 * ease(95, 95.8, T), 0, .4), YK, .4)


TS = 97.24                                                                     # detik cakar mengenai topeng
RD = V(.30, YE, -33.8)


def _raiga_mendarat(T):
    if T < TS + .22:
        a, b = _raiga_lompat(96.95), RD
        u = float(np.clip((T - 97.0) / (TS + .20 - 97.0), 0, 1)) ** 1.3
        return lerp(a, b, u) + V(0, .5 * sin(pi * u), 0)
    return RD


def satu10_(m, T):
    """Satu tebasan."""
    es_arena(m, T, .97, .03 + .10 * denyut(TS - .02, TS + .30, T))
    o = _raiga_mendarat(T)
    u = ease(TS - .05, TS + .06, T)
    n = ease(TS + .06, TS + .26, T)
    v = lerp(lerp(SIKAP["a_hantam"], SIKAP["t_hantam"], u), _ubah("jongkok", kiri=(-.86, .70, .20), kanan=(.95, .78, .05), condong=(.42, 0)), n)
    hewan_v(m, T, "raiga", o, lerp(.25, .12, n), napas(v, T, .7 * n), dict(marah=.6, mata=lerp(1.0, .55, n), buka=.6 * (1 - n), listrik=1.4 - .7 * n, cakar=.66, tunduk=.10 * n))
    t = T - TS
    buka = ease(97.95, 98.55, T)
    if buka < .5:
        _ren_palsu(m, T, dict(mata=1.25, senyum=-.4, marah=0), 0) if int(T * 12) % 5 != 0 or T < 97.75 else envy(m, T, EN, .15, _ubah("tegak", kiri=(-.60, 1.50, .30), kanan=(.62, 1.50, .30)), dict(tunduk=-.05), 1.05)
    else:
        envy(m, T, EN, .15, _ubah("tegak", kiri=(-.60, 1.50, .30), kanan=(.62, 1.50, .30)), dict(tunduk=-.05), 1.05)
    kabut_iri(m, T, EN + V(0, .1, 0), T - 98.0, 1.0, 33, 1.0)
    if t > -.03:                                                               # tiga garis cahaya menyilang badan
        a = ease(-.03, .10, t)
        q_ = 1 - .75 * ease(.5, 1.6, t)
        for i in range(3):
            p, q = EN + V(1.25 - .30 * i, 3.3 + .16 * i, .55), EN + V(-1.15 - .30 * i, .7 + .16 * i, .75)
            m.rod(p, lerp(p, q, a), .050 * q_, PIJAR, 4 if i != 1 else 7, 6)
        if t < .5:
            j = np.array([lerp(_raiga_lompat(96.95) + V(0, 1.5, 0), RD + V(0, 1.2, 0), x) + V(0, .5 * sin(pi * x), 0) for x in np.linspace(.1, max(.15, min(1, (t + .24) / .4)), 15)])
            sabetan(m, j, np.broadcast_to(V(.9, .2, 0), j.shape), min(.96, .05 + 2 * max(0, t)), 4)
    _kaito(m, T, KT + V(2.4, 0, .4), YK - .3, .4)
    ren_dinding(m, T)


@di_efek
def e_satu10_(T, eye):
    c = EN + V(0, 2.1, .7)
    return X.pukulan(c, T - TS, 1.8, X.KILAT_, None, 80, benih=5, kilat=.3, laju=1.5)


TG = 99.09


def guntur10_(m, T):
    """Guntur."""
    f = sum(denyut(t0 - .02, t0 + .22, T) for t0 in (TG, TG + .42, TG + .86))
    es_arena(m, T, .97, .03 + .16 * f)
    e = ease(TG, TG + .15, T)
    v = lerp(_ubah("tegak", kiri=(-.60, 1.50, .30), kanan=(.62, 1.50, .30)), _ubah("kena", pinggul=(0, 1.22, 0), kakiL=(-.34, 0, .2), kakiR=(.34, 0, -.2)), e)
    g = .05 * sin(47 * T) * e
    envy(m, T, EN + V(g, .30 * ease(TG, TG + .5, T), 0), .15, v, dict(tunduk=-.35 * e), 1.05)
    j = int(T * 15)
    if T > TG:
        for i in range(3):
            if (j + i) % 4 != 3:
                q = np.random.default_rng(j * 3 + i).random(3)
                petir(m, EN + V(9 * (q[0] - .5), 26, -4 - 5 * q[1]), EN + V(.3 * (q[2] - .5), 3.1, .1), (.26, .15, .12)[i], j * 3 + i, 3)
        for i in range(8):                                                     # kilat menjalar di es
            a = 2 * pi * i / 8 + .3 * (j % 3)
            r = 1.2 + 3.4 * ease(TG, TG + .5, T)
            petir(m, EN + V(.3 * sin(a), .12, .3 * cos(a)), EN + V(r * sin(a), .10, r * cos(a)), .045, j * 11 + i, 1)
        serpih(m, EN + V(0, .1, 0), T - TG - .02, 26, 6.5, 14, .36, 28, 0.0)
        debu(m, EN, T - TG, 3.8, 14, 1.2, .35)
    hewan_v(m, T, "raiga", RD, .12, napas(_ubah("jongkok", kiri=(-.86, .70, .20), kanan=(.95, .78, .05), condong=(.42, 0)), T, .7), dict(marah=.5, mata=.35, buka=.1, listrik=.9, cakar=.66, tunduk=.12))
    _kaito(m, T, KT + V(2.4, 0, .4), YK - .3, .4)
    ren_dinding(m, T)


@di_efek
def e_guntur10_(T, eye):
    c = EN + V(0, .1, 0)
    return X.dinding_kejut(c, T - TG - .06, X.ES_, 16, .7, .8, 3) + X.tanah_retak(c, T - TG, X.KILAT_, 4.6, 7, 8) + X.pukulan(EN + V(0, 2.6, .3), T - TG, 2.6, X.KILAT_, None, 110, benih=7, kilat=.2, laju=1.7)


TP = 101.02                                                                    # topeng pecah


def _kepala_envy(o, yaw, v, s, tunduk=0.0):
    """Pusat dan sumbu kepala Envy di dunia."""
    v = np.asarray(v, float)
    c0 = V(0, 1.35, 0)
    B = rot(v[5] * .45) @ roll(v[4]) @ tilt(v[3])
    H = rot(v[5] * .15) @ roll(v[4] * .4) @ tilt(np.clip(v[3], -.8, .8) * .45) @ tilt(tunduk)
    c = v[0:3] + B @ V(0, 1.16, .02) + H @ V(0, .36, .05)
    return o + s * (rot(yaw) @ (c - c0) + c0), rot(yaw) @ H


def serpih_topeng(m, c, R, t, s=1.0):
    """Topeng terbelah menjadi kepingan yang jatuh."""
    if t < 0:
        return
    q = np.random.default_rng(77).random((4, 11))
    for i in range(11):
        a = 2 * pi * i / 11 + .3
        r = .10 + .24 * q[0, i]
        p0 = V(r * sin(a), 1.25 * r * cos(a), .50 - .5 * r * r)
        d = V(1.6 * sin(a), 1.2 + 1.3 * cos(a), 1.5 + 1.2 * q[1, i])
        p = c + s * (R @ p0) + (R @ d) * t * (.6 + .6 * q[2, i]) - V(0, 4.2 * t * t, 0)
        if p[1] < YE + .05:
            p[1] = YE + .05
        Q = R @ rot(3 * t * (q[1, i] - .5) * 4) @ tilt(5 * t * (q[2, i] - .3))
        e = s * (.11 + .09 * q[3, i])
        k = [p + e * (Q @ V(sin(b), cos(b) * 1.2, 0)) * (.7 + .5 * ((3 * j + i) % 3) / 2) for j, b in enumerate(np.linspace(0, 2 * pi, 6)[:-1])]
        for z, w in ((.02, KERTAS), (-.02, 28)):
            n = Q @ V(0, 0, np.sign(z))
            g = np.array([[p + z * n] * 6, k + [k[0]]])
            if (np.cross(g[1, 0] - g[0, 0], g[1, 1] - g[0, 0]) @ n) < 0:
                g = g[:, ::-1]
            m.add(g, CAT, w, np.broadcast_to(n, g.shape), g, False)
        for x, y in zip(k, k[1:] + [k[0]]):
            m.rod(x, y, .014 * s, HITAM, 0, 5)


_VP = _ubah("lutut", pinggul=(0, .86, 0), condong=(.10, 0), kiri=(-.60, 1.30, .50), kanan=(.62, 1.30, .50))


def pecah10_(m, T):
    """Topeng itu pecah."""
    es_arena(m, T, .90, .03)
    v = napas(_VP, T, .8)
    e = ease(100.6, 101.0, T)
    lp = T >= TP
    envy(m, T, EN, .15, v, dict(lepas=lp, mata=1.0 + .3 * sin(9 * T) ** 8, toleh=0), 1.05)
    c, R = _kepala_envy(EN, .15, v, TINGGI[3] * 1.05)
    if not lp:
        k = (V(.10, .44, .47), V(.02, .22, .55), V(.10, .05, .565), V(-.04, -.12, .56), V(.06, -.30, .50), V(-.02, -.46, .40))
        for z in (1,):
            n = e * (len(k) - 1)
            for i, (a, b) in enumerate(zip(k, k[1:])):
                u = min(1.0, n - i)
                if u > 0:
                    a_, b_ = a * V(z, 1, 1) + V(.10 * (z < 0), 0, 0), b * V(z, 1, 1) + V(.10 * (z < 0), 0, 0)
                    s = TINGGI[3] * 1.05
                    m.rod(c + s * (R @ a_), c + s * (R @ lerp(a_, b_, u)), .020, HITAM, 0, 5)
                    m.rod(c + s * (R @ (a_ + V(0, 0, .02))), c + s * (R @ (lerp(a_, b_, u) + V(0, 0, .02))), .011, PIJAR, 5, 5)
    serpih_topeng(m, c, R, T - TP, TINGGI[3] * 1.05)
    hewan_v(m, T, "raiga", RD + V(1.2, 0, 0), .5, _ubah("jongkok", condong=(.42, 0)), dict(listrik=.5))


@di_efek
def e_pecah10_(T, eye):
    c, _ = _kepala_envy(EN, .15, _VP, TINGGI[3] * 1.05)
    return X.pukulan(c + V(.05, 0, .6), T - TP, .9, X.HIJAU_, None, 50, benih=2, kilat=.2)


DP = V(-1.35, YE, -41.0)


def pintu10_(m, T):
    """Pintu hitam menyeret Envy pergi."""
    es_arena(m, T, .85 - .35 * ease(103.8, 105.2, T))
    u = ease(102.12, 102.65, T) * (1 - ease(104.45, 105.05, T))
    pintu_hitam(m, T, DP, u, min(1, 1.2 * u), .92)
    k = ease(102.95, 104.15, T)
    o = lerp(EN, DP + V(0, 0, -.45), k ** 1.4)
    s = 1.05 * (1 - .55 * ease(103.95, 104.35, T))
    if T < 104.38:
        v = lerp(napas(_VP, T, .8), _ubah("kena", pinggul=(0, .92, 0), condong=(.34, 0), kiri=(-.50, 1.70, 1.05), kanan=(.52, 1.55, 1.10), kakiL=(-.30, 0, .10), kakiR=(.30, 0, .30)), ease(102.7, 103.1, T))
        envy(m, T, o, .10, v, dict(lepas=1, tunduk=-.10), s)
        g = ease(102.5, 102.9, T)                                              # tangan bayangan mencengkeram
        for i, (x, y) in enumerate(((-.62, 1.0), (.62, 1.2), (-.45, 1.8), (.45, 1.9), (0, .7))):
            a = DP + V(.55 * x, 1.0 + .8 * y, .05)
            b = lerp(a, o + s * V(x, y, -.05), g)
            c = .5 * (a + b) + V(.25 * sin(5 * T + 2 * i), .35 * sin(4 * T + i) * g, 0)
            p = [(1 - w) ** 2 * a + 2 * w * (1 - w) * c + w * w * b for w in np.linspace(0, 1, 9)]
            for f, h in zip(p, p[1:]):
                m.rod(f, h, .085, HITAM, 0, 7)
                m.rod(f, h, .11, PIJAR, 1, 5) if i % 2 == 0 and False else None
            for j in range(3):
                tanduk(m, b, unit(V(-.8 * np.sign(x + .01) + .3 * (j - 1), .4 * (j - 1), .35)), V(0, 0, 0), .34, .05, HITAM, 4, 5, 0)
    for i in range(5):                                                         # goresan jari di es
        if k > .02:
            m.rod(EN + V(-.5 + .25 * i, .03, .6), lerp(EN, o, .96) + V(-.5 + .25 * i, .03, .7), .018, CAT, 38, 4)
    t = ease(104.6, 105.3, T)
    hewan(m, T, "raiga", V(1.05, YE, -35.2), pi + .45, campur(cuplik("Sword_Idle", T), cuplik("Idle_Loop", T), t), 0, dict(marah=.4 * (1 - t), listrik=.6 * (1 - t), cakar=.62))
    _kaito(m, T, V(3.1, YE, -34.4), pi + .6, .2 * (1 - t))
    ren_dinding(m, T)


@di_efek
def e_pintu10_(T, eye):
    c = DP + V(0, .05, .2)
    return X.dinding_kejut(c, T - 102.2, X.UNGU_, 6, 1.4, .7) + X.tanah_retak(c, T - 102.2, X.UNGU_, 2.6, 5, 6) + X.dinding_kejut(c, T - 105.0, X.UNGU_, 5, 1.0, .5)


# ############################################################ adegan 10: satu bukit
def _bk(x, z):
    return di_bukit([(x, 0, z)])[0]


def fajar_(m, T, pusat=(0, 12, 0)):
    suasana(m, T, BK + np.array(pusat, float), .02, 0.0)
    kubah(m, 5)


SUKU = ("singa", "serigala", "beruang", "rusa", "kelinci")


def semua_suku(m, T, gerak="diam", r0=5.2, r1=30, n=210, dekat=9.0, sela=2.8):
    """Semua suku, juga kurcaci, elf, dan Valkyrie, melingkari puncak."""
    q, w = _acak(n * 2, r0, r1, 815)
    p = []
    for a in q:
        if all(np.hypot(*(a - b)[[0, 2]]) > 1.5 for b in p) and not (abs(a[0]) < 1.6 and a[2] > 0 and a[2] < 9):
            p.append(a)
        if len(p) == n:
            break
    p = np.array(p)
    j = (np.arange(len(p)) * 7) % 16
    for k, (s, i) in enumerate((("singa", j < 4), ("serigala", (j >= 4) & (j < 8)), ("beruang", (j == 8) | (j == 9)), ("rusa", (j == 10) | (j == 11)), ("kelinci", (j == 12)), ("dwarf", j == 13), ("elf", j == 14), ("valkyrie", j == 15))):
        a = di_bukit(p[i])
        y = np.arctan2(-(a[:, 0] - BK[0]), -a[:, 2]) + .3 * np.sin(7 * p[i][:, 0])
        bala(m, s, a, y, gerak if not (s == "elf" and gerak == "sorak") else "siaga", T, 30 + k, None, dekat, sela, **(dict(waras=True) if s == "dwarf" else {}))


def _puncak(m, T, k=0.0, kawan=True):
    """Raja Singa dan Raiga saling menggenggam lengan di puncak bukit; k = lengan mereka diangkat."""
    c = _bk(0, 0)
    h = c + V(0, lerp(2.35, 4.35, k), .35)
    for d, j, x in ((-1, "raja_singa", 1.02), (1, "raiga", .86)):
        b = M_.BESAR[j]
        o = _bk(d * x, 0)
        yaw = -d * lerp(pi / 2 - .25, .55, k)

        def v(w, o=o, b=b, yaw=yaw, d=d):
            i = 12 if (d < 0) == (np.cos(yaw) > 0) and k > .5 else 15
            i = 15
            p = rot(yaw).T @ (h + V(.10 * d, .03 * d, 0) - o - V(0, 1.35 * b, 0)) / b + V(0, 1.35, 0)
            w[i:i + 3] = p
            w[12:15] = w[0:3] + V(-.55, .10, .30)
            return w
        hewan(m, T, j, o, yaw, "Idle_Loop", T + d, dict(marah=-.05, mata=.95, buka=.10 + .7 * k, cakar=.0 if j == "raiga" else .5, tunduk=-.12 * k), v=v)
    if kawan:
        for i, (n, x, z) in enumerate((("ren", -2.5, 1.0), ("kaito", 2.4, 1.1), ("lin", -4.5, .9), ("sorrel", 3.6, .3), ("bruna", 3.2, -1.7), ("nib", -1.9, 2.1))):
            orang(m, T, n, _bk(x, z), atan2_(-x, 1.5 - z) * .6 + .15 * (-1) ** i, "Idle_Loop", T + i, dict(senyum=.35, mata=.95, marah=-.1), {"bruna": 1.0}.get(n, .02 if n in ("ren", "kaito") else None), None, {"lin": _tegak_lin, "ren": _pedang_turun, "kaito": _pedang_turun}.get(n))
        v = napas(SIKAP["tegak"], T, .9)
        v[15:18], v[18:21] = V(.62, 1.12, .30), unit(V(.30, -.86, .35))
        sigrid(m, T, _bk(-3.0, -1.6), .5, v, 0, 0, 1.0, dict(kepak=-.30 + .05 * sin(2 * T), sayap=1.0, perisai=0, senyum=.3, marah=.1))


def bukit10_(m, T):
    """Saat matahari terbit, mereka berdiri di satu bukit."""
    fajar_(m, T)
    _puncak(m, T, 0)
    semua_suku(m, T, "diam", 6.0, 30, 150, 9.0, 5.0)
    debu_emas(m, T, BK + V(0, 9.5, 0), 8, 40, 6)
    terbangan(m, T - 106, BK + V(-6, 17, -20), 7, (.7, .1, -.2), 3, .8, 4)


def suku10_(m, T):
    """Semua suku. Satu pasukan."""
    fajar_(m, T)
    k = ease(109.15, 109.6, T)
    _puncak(m, T, k)
    semua_suku(m, T, "sorak" if T > 109.3 else "diam", 6.0, 34, 330)
    for i in range(12):
        a = 2 * pi * i / 12 + .26
        r = 11 + 5 * (i % 2)
        c = _bk(r * sin(a), r * cos(a))
        if np.linalg.norm(c - m.eye) > 7:
            panji10(m, c, T, i % 2, 6.6, 1.3, i)
    debu_emas(m, T, BK + V(0, 9.5, 0), 14, 60, 8)
    terbangan(m, T - 109, BK + V(-9, 19, -18), 9, (.8, .1, -.1), 4, .9, 6)


# ############################################################ adegan 11: segel itu tetap retak
GU = BT5 + V(-1.5, .0, 4.95)


def segel_(m, T, retak, bara_):
    m.uniforms["glint"], m.uniforms["flash"], m.uniforms["burst"], m.uniforms["tm"] = 0.0, .02 + .05 * bara_, tuple(BT5 + V(0, 3.5, 3)), T
    kubah(m, 2)
    awan_(m, T)
    batu5(m, T, BT5 + V(0, .90, 0), 1.0, retak, bara_, .5 * (1 - .8 * bara_), 2)


def guru10_(m, T):
    """Di tempat jauh, guru tua Lin memandang segel."""
    segel_(m, T, 0.0, .15 * (.5 + .5 * sin(3 * T)) * ease(113.5, 114.5, T))
    orang(m, T, "guru", GU, pi - .28, "Idle_Loop", T, dict(tunduk=.16 * ease(113.2, 113.9, T), mata=.8, senyum=-.1), 0, sela=1.2)


def retak10_(m, T):
    """Segel itu tetap retak."""
    r = 4.6 * PchipInterpolator([115.2, 115.65, 116.3, 117.2, 118.4, 119.6], [0, .24, .52, .66, .88, 1.0])(T)
    b = ease(115.6, 116.4, T) * (.62 + .38 * sin(3.4 * (T - 116)))
    segel_(m, T, float(r), max(0, b))
    e = ease(115.5, 115.95, T)

    def v(w):
        w[12:15] = lerp(w[12:15], w[0:3] + V(-.44, .52, .48), e)
        return w
    orang(m, T, "guru", GU + V(-.12 * e, 0, .28 * e), pi - .28, "Idle_Loop", T, dict(mata=lerp(.8, 1.3, e), sedih=.5 * e, senyum=-.35, buka=.25 * e, tunduk=.02), 0, None, v, sela=1.2)
    if T > 115.6:
        bara_api(m, T, BT5 + V(0, 1, 2), 3.0, 40, 6, .22, 4, 2, .05)
        serpih(m, BT5 + V(.3, 5.4, 2.0), T - 115.66, 9, 2.6, 5, .20, 27, 1.0)
        serpih(m, BT5 + V(-1.2, 4.6, 2.0), T - 116.5, 9, 2.6, 6, .20, 27, 1.0)


def _lihat(p, dy=0.0):
    return tuple(np.asarray(p, float) + V(0, dy, 0))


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


S1 = (
    bidik("bentrok10_", di(RV, (0, (.25, 1.3, 7.6), (0, 3.65, 0), 60, -3), (.9, (-.15, 1.3, 7.2), (0, 3.5, 0), 60, 0), (1.8, (-.6, 1.3, 7.4), (0, 3.1, 0), 60, 3)), "senja10", (0, 2, 0), 22, .04),
    bidik("dulu10_", di(LM, (1.75, (-.7, 1.3, 7.4), (0, 3.2, 0), 60, 3), (2.5, (-.2, 1.2, 7.0), (0, 3.0, 0), 60, 0), (3.34, (.4, 1.2, 7.2), (0, 2.5, 0), 60, -3)), "lama10", tuple(LM), 26, .05),
    bidik("wajah10_", busur((3.3, V(0, 0, 0), 24, 5.9, 1.7, V(0, 2.55, 0), 52, -3), (4.3, V(0, 0, 0), 4, 5.1, 2.0, V(0, 2.6, 0), 50, 0), (5.52, V(0, 0, 0), -16, 5.6, 2.2, V(0, 2.55, 0), 52, 3)), "senja10", (0, 1, 0), 18, .06),
    bidik("liar10_", di(RV, (5.5, (5.5, 7.2, 21), (-1.0, 4.4, -10), 60, 4), (6.7, (2.6, 9.6, 18), (-.2, 3.4, -16), 60, 1), (7.98, (.0, 12.6, 14.5), (0, 1.4, -22), 60, -2)), "siang10", (0, 0, -22), 70, .03),
    bidik("singa10_", di(RV, (7.95, (-3.4, 2.3, 2.6), (-10.4, 3.9, -3.0), 58, 4), (8.88, (-4.4, 2.5, 1.9), (-10.4, 4.0, -3.0), 56, 1)), "siang10", (-11, 2, -2), 18, .06),
    bidik("serigala10_", di(RV, (8.85, (4.0, 2.3, 4.0), (10.9, 3.6, -2.2), 58, -4), (10.06, (4.9, 2.5, 3.4), (10.9, 3.7, -2.2), 56, 0)), "siang10_", (11, 2, -2), 18, .06),
    bidik("sungai10_", di(RV, (10.0, (1.6, 2.6, 7.6), (0, 1.5, -1.0), 56, -2), (11.7, (.2, 2.2, 6.4), (0, 1.9, -1.4), 54, 0), (13.58, (-1.4, 1.7, 5.9), (0, 1.75, -1.4), 54, 2)), "siang10", (0, 0, -1), 18, .06),
)
S2 = (
    bidik("pangeran10_", di(RV, (13.5, (-8.2, 3.3, 8.2), (-9.9, 1.9, .4), 52, 3), (15.4, (-8.4, 2.9, 6.9), (-9.9, 1.7, .6), 50, 1), (16.35, (-8.6, 2.5, 5.7), (-9.8, 1.15, 2.0), 46, 0), (17.98, (-8.9, 2.1, 5.0), (-9.8, .85, 2.7), 38, -1)), "duka10_", (-10, 0, 1), 16, .07),
    bidik("induk10_", di(RV, (17.95, (8.2, 3.5, 7.4), (10.4, 1.6, .5), 52, -3), (19.7, (7.6, 3.0, 5.9), (10.4, 1.5, .5), 50, 0), (21.85, (7.7, 2.2, 4.4), (10.5, 1.8, .1), 48, 2)), "duka10", (10, 0, 1), 16, .07),
    bidik("pasukan10_", di(RV, (21.8, (-16.4, 5.4, 10.0), (3.5, 1.7, -5), 56, 3), (23.4, (-16.0, 6.6, 11.6), (3.4, 1.0, -6), 58, 0), (25.45, (-13.0, 10.2, 14.5), (2.0, -.8, -6), 60, -2)), "senja10", (0, 0, -3), 44, .04),
    bidik("jalan10_", _ikut(lambda t: V(0, 0, _z_kelinci(t)), (25.4, (1.0, .55, 6.4), (0, 1.75, 0), 50, 3), (26.7, (.3, .85, 5.2), (0, 1.75, 0), 48, 0), (28.08, (-.4, 1.2, 4.6), (0, 1.75, 0), 47, -2)), "senja10", (0, 0, -6), 26, .06),
    bidik("saksi10_", di(RV, (28.0, (-8.0, 2.4, 3.9), (-5.7, 1.75, .6), 48, 3), (29.6, (-7.9, 2.35, 3.2), (-5.65, 1.8, .6), 46, 0), (31.4, (-7.8, 2.3, 2.8), (-5.65, 1.85, .7), 45, -2)), "senja10_", (-6, 0, 1), 16, .07),
    bidik("murka10_", di(RV, (31.35, (-4.6, 1.3, 3.6), (-9.0, 3.1, .8), 52, 4), (32.2, (-5.2, 1.3, 3.0), (-9.0, 3.3, .8), 52, 1), (33.08, (-5.8, 1.4, 2.6), (-9.0, 3.4, .8), 52, -2)), "senja10", (-9, 1, 0), 18, .06),
    bidik("saksi2_10_", di(RV, (33.05, (8.7, 2.6, 3.3), (5.9, 1.75, .5), 48, -3), (34.7, (8.5, 2.45, 2.8), (5.75, 1.8, .6), 46, 0), (36.32, (8.3, 2.4, 2.5), (5.7, 1.85, .7), 45, 2)), "senja10_", (6, 0, 1), 16, .07),
    bidik("murka2_10_", di(RV, (36.28, (5.0, 2.2, 3.3), (8.7, 2.65, 1.0), 48, -3), (37.3, (5.6, 2.3, 2.9), (8.7, 2.7, 1.0), 45, 0), (38.3, (5.9, 2.2, 2.7), (8.6, 2.7, 1.0), 45, 2)), "senja10", (9, 1, 0), 16, .07),
    bidik("ibu10_", lembut(di(RV, (38.25, (6.2, 2.6, 2.3), (8.75, 2.7, 1.0), 45, 2), (39.8, (5.4, 2.2, 2.6), (8.75, 2.75, 1.0), 48, 0), (41.1, (3.4, 1.2, 4.0), (8.7, 3.0, .8), 54, -4), (43.25, (2.2, 1.0, 4.6), (8.4, 3.2, .4), 56, -5))), "senja10", (9, 1, 0), 18, .06),
    bidik("serbu10_", di(RV, (43.2, (-1.2, 1.1, 5.6), (-8.2, 2.4, -.4), 60, -4), (44.3, (-.2, 1.0, 5.2), (-5.4, 2.3, -.4), 60, 2)), "senja10", (-5, 0, 0), 30, .05),
    bidik("serbu2_10_", di(RV, (44.25, (.3, 1.1, 11.2), (0, 2.3, 0), 64, 3), (45.75, (0, 1.6, 11.8), (0, 2.1, 0), 64, 0)), "senja10", (0, 0, 0), 36, .05),
    bidik("lari10_", lembut(di(RV, (45.7, (1.6, 2.0, 21.5), (0, 1.9, 8), 58, 3), (46.8, (.9, 1.8, 14.6), (0, 1.9, 1), 58, 1), (47.9, (.3, 1.6, 8.6), (0, 2.0, 0), 58, 0), (49.45, (-.2, 1.5, 7.4), (0, 1.9, 0), 58, -2))), "senja10", (0, 0, 2), 30, .05),
)
S3 = (
    bidik("henti10_", busur((49.4, V(0, 0, 0), 14, 7.0, 1.7, V(0, 2.1, 0), 58, -3), (50.6, V(0, 0, 0), 2, 6.4, 1.8, V(0, 2.1, 0), 58, 0), (52.05, V(0, 0, 0), -14, 5.9, 1.9, V(-.1, 2.15, 0), 56, 3)), "senja10", (0, 1, 0), 24, .06),
    bidik("semua10_", di(RV, (52.0, (-1.7, 2.3, 4.6), (-.35, 2.45, .2), 48, 2), (53.6, (-1.0, 2.4, 3.9), (-.32, 2.5, .2), 46, 0), (55.25, (-.5, 2.5, 3.5), (-.30, 2.5, .2), 45, -1)), "senja10", (0, 1, 0), 14, .08),
    bidik("siapa10_", di(RV, (55.2, (1.1, 2.0, 3.3), (3.5, 2.5, .1), 48, -3), (57.05, (1.5, 2.2, 2.7), (3.5, 2.6, .1), 46, 1)), "senja10", (3, 1, 0), 14, .08),
    bidik("tunjuk10_", di(RV, (57.0, (1.5, 2.2, 4.1), (.55, 2.3, .2), 47, 2), (58.1, (.9, 2.6, 4.2), (.45, 1.9, .4), 48, 0), (59.15, (.2, 3.4, 4.6), (.1, .2, 1.0), 52, 0)), "senja10", (0, 1, 0), 16, .08),
    bidik("cermin10_", lembut(di(RV, (59.1, (-3.0, 3.3, 7.0), (-2.5, -.75, .6), 54, 2), (60.1, (-.2, 3.2, 6.8), (-.1, -.75, .5), 54, 0), (61.08, (2.9, 3.2, 6.9), (2.5, -.75, .5), 54, -2))), "senja10", (0, 0, 0), 24, .05),
    bidik("ganti_bayang10_", di(RV, (61.0, (1.6, 2.9, -1.2), (.5, .25, -7.9), 50, 2), (62.4, (.9, 2.8, -1.7), (.5, .10, -7.9), 50, 0), (64.35, (.4, 2.7, -2.1), (.5, -.05, -7.9), 50, -1)), "senja10", (.5, 0, -8), 18, .06),
    bidik("oh10_", lembut(di(KEL, (64.3, (1.3, 1.7, 3.9), (0, 2.1, .1), 45, 3), (65.6, (.7, 1.8, 3.1), (0, 2.2, .1), 43, 0), (67.05, (.2, 1.6, 2.9), (0, 2.25, .1), 44, -2))), "senja10", tuple(KEL), 12, .08),
    bidik("envy10_", di(KEL, (67.0, (-.5, 1.0, 5.4), (0, 2.0, 0), 54, 3), (67.7, (-.1, .9, 5.9), (0, 2.6, 0), 56, 0), (68.65, (.4, 1.0, 6.6), (0, 2.6, 0), 56, -3)), "senja10", tuple(KEL), 16, .06),
    bidik("elang10_", lembut(di(RV, (68.6, (2.2, 1.0, -15.4), (.2, 2.1, -6), 58, -3), (69.4, (2.4, 1.1, -21.0), (.2, 2.3, -12), 60, 0), (70.0, (1.8, 1.4, -24.0), (.1, 3.4, -16), 62, 2), (70.7, (1.0, 1.8, -27.0), (-.4, 5.2, -20), 62, 0), (71.35, (.4, 2.4, -28.4), (-1.0, 8.6, -24), 62, -4))), "senja10_", (0, 0, -14), 34, .05),
)
S4 = (
    bidik("ular10_", lembut(di(RV, (71.25, (1.8, 1.4, -14.4), (-.3, 4.6, -22), 62, 4), (71.6, (1.5, 1.5, -16.2), (.0, 2.2, -24), 62, 0), (72.25, (2.4, 2.6, -21.6), (.1, .6, -28.4), 60, -2), (72.72, (2.6, 2.9, -25.4), (.1, .5, -32), 60, -3))), "senja10", (0, 0, -26), 30, .05),
    bidik("palsu10_", lembut(di(RV, (72.68, (2.8, 1.0, -24.6), (.1, 2.2, -31.4), 56, 3), (73.2, (2.5, 1.0, -24.4), (.1, 3.0, -31.6), 60, 0), (74.48, (1.5, 1.7, -28.4), (.1, 1.9, -37), 58, -3))), "senja10", (0, 0, -32), 24, .05),
    bidik("beku10_", di(RV, (74.42, (-1.5, 1.5, -7.0), (.75, 2.2, -1.6), 52, 3), (75.2, (-.6, 1.3, -6.4), (.8, 1.7, -1.6), 50, -1)), "senja10_", (0, 0, -3), 24, .06),
    bidik("beku2_10_", lembut(di(RV, (75.15, (3.1, 2.0, 2.6), (.3, 1.5, -7), 60, 0), (75.6, (2.4, 3.0, 2.0), (.2, 1.1, -11), 60, 1), (76.35, (1.6, 5.0, -3.5), (.1, .8, -24), 60, 2))), "senja10", (0, 0, -8), 34, .05),
    bidik("batu10_", di(RV, (76.3, (-.6, 1.7, -34.6), (-3.2, 2.0, -30.2), 52, -3), (77.2, (-.9, 1.3, -33.9), (-3.1, 1.5, -30.4), 52, 2)), "badai10_", (-3, 0, -31), 18, .06),
    bidik("batu2_10_", lembut(di(RV, (77.14, (-1.6, 1.5, -33.6), (.6, 2.4, -43), 58, 3), (77.7, (-1.2, 1.7, -33.9), (.8, 2.4, -43), 57, 0), (78.35, (-.4, 1.9, -34.6), (.9, 2.3, -42), 55, -2))), "badai10", (0, 0, -40), 24, .06),
    bidik("terobos10_", lembut(_ikut(lambda t: V(0, 0, z_raiga(t)), (78.3, (2.2, 1.2, -5.2), (-.5, 2.0, 0), 56, 4), (79.12, (1.2, 1.4, -5.6), (-.6, 2.0, 0), 56, 0))), "badai10_", (0, 0, -9), 30, .05),
    bidik("terobos2_10_", di(RV, (79.08, (.7, 1.3, -21.1), (-.6, 2.2, -14), 60, 0), (79.95, (1.1, 1.4, -21.6), (-.6, 2.0, -15), 62, -3)), "badai10_", (0, 0, -17), 26, .06),
    bidik("terobos3_10_", di(RV, (79.92, (-2.0, 1.2, -30.4), (-.6, 2.2, -22), 58, 2), (81.02, (-2.5, 1.3, -31.6), (-.4, 2.0, -24), 60, -2)), "badai10_", (0, 0, -25), 26, .06),
    bidik("duel10_", lembut(busur((80.98, AD, 14, 8.0, 1.5, AD + V(.1, 2.0, 0), 56, -4), (81.7, AD, 4, 7.2, 1.4, AD + V(0, 2.0, 0), 55, 1), (82.35, AD, -8, 8.0, 1.0, AD + V(-.2, 3.4, 0), 58, 4), (82.95, AD, -4, 8.2, 1.3, AD + V(-.9, 2.0, 0), 58, -2), (83.85, AD, 6, 7.8, 2.0, AD + V(-1.0, 1.4, 0), 56, 0))), "badai10", tuple(AD), 22, .05),
    bidik("ganti10_", di(RV, (83.8, (-2.2, 2.4, -28.8), (-.5, 1.9, -37.0), 54, 3), (85.4, (-2.9, 2.3, -29.6), (-.5, 2.0, -36.4), 53, 0), (87.3, (-3.2, 2.3, -30.4), (-.55, 2.0, -36.2), 52, -2)), "badai10", (-.5, 0, -36), 22, .06),
    bidik("tipu10_", di(RV, (87.25, (.5, 2.5, -32.9), (-1.15, 2.35, -37.3), 46, 2), (88.9, (.1, 2.5, -33.6), (-1.15, 2.4, -37.3), 43, 0), (90.55, (-.2, 2.5, -34.0), (-1.15, 2.42, -37.3), 42, -2)), "badai10", tuple(EN), 14, .08),
    bidik("tahu10_", di(RV, (90.5, (-1.7, 2.4, -36.9), (-.30, 2.45, -33.4), 46, -2), (92.0, (-1.3, 2.45, -36.6), (-.28, 2.5, -33.4), 44, 0), (93.32, (-1.0, 2.5, -36.3), (-.26, 2.5, -33.4), 44, 2)), "badai10_", tuple(KT), 14, .08),
    bidik("sekarang10_", lembut(di(RV, (93.28, (-3.4, 1.9, -28.6), (-.4, 3.0, -37), 58, 3), (94.2, (-3.2, 1.5, -28.4), (-.3, 3.3, -37), 60, 0), (94.97, (-2.9, 1.2, -28.2), (-.2, 4.6, -37), 62, -3))), "badai10", (0, 0, -36), 30, .06),
)
S5 = (
    bidik("ibu2_10_", lembut(_ikut(lambda t: _raiga_lompat(t), (94.92, (1.9, .2, 5.4), (0, 2.1, 0), 52, -5), (95.9, (.9, .9, 4.4), (0, 2.3, 0), 50, 0), (97.02, (-.4, .5, 4.6), (0, 2.4, 0), 52, 5))), "badai10", (0, 6, -39), 22, .06),
    bidik("satu10_", lembut(di(RV, (96.97, (-2.6, 1.4, -28.8), (-.4, 3.6, -37), 58, 4), (97.4, (-2.3, 1.3, -28.4), (-.3, 2.1, -35.5), 57, 0), (98.2, (-2.0, 1.2, -28.2), (-.3, 1.9, -35.5), 55, 0), (99.08, (-1.8, 1.1, -28.2), (-.35, 2.0, -35.5), 54, 0))), "badai10", (-.3, 0, -36), 20, .07),
    bidik("guntur10_", lembut(di(RV, (99.04, (-3.6, 1.0, -28.6), (-.7, 4.8, -37.0), 62, 4), (99.6, (-3.4, 1.1, -28.2), (-.7, 4.6, -37.0), 62, 0), (100.76, (-2.8, 1.6, -29.0), (-.8, 3.4, -37.0), 60, -3))), "badai10", (-.6, 0, -36), 26, .05),
    bidik("pecah10_", lembut(di(EN, (100.7, (.9, 2.2, 3.6), (.05, 2.05, .2), 44, 3), (101.1, (.6, 2.1, 3.2), (.05, 2.05, .2), 43, 0), (102.15, (.1, 2.0, 3.0), (.05, 1.95, .2), 44, -2))), "badai10", tuple(EN), 12, .08),
    bidik("pintu10_", di(RV, (102.1, (-1.4, 1.7, -29.8), (-.6, 2.6, -39), 58, 3), (103.6, (-.9, 1.8, -29.4), (-.4, 2.6, -40), 57, 0), (105.4, (-.9, 2.1, -28.4), (.2, 2.6, -39), 57, -2)), "badai10", (-1, 0, -38), 24, .06),
    bidik("bukit10_", lembut(di(_bk(0, 0), (105.35, (3.0, 1.6, 7.0), (-.1, 2.3, 0), 52, 3), (106.8, (1.2, 2.0, 6.7), (-.1, 2.45, 0), 52, 0), (108.15, (-1.2, 2.6, 7.6), (0, 2.4, 0), 54, -2))), "subuh10", tuple(_bk(0, 0)), 20, .06),
    bidik("suku10_", di(_bk(0, 0), (108.1, (-1.6, 3.0, 8.6), (0, 2.4, 0), 56, -2), (109.3, (-.8, 4.6, 12.0), (0, 1.8, 0), 58, 0), (111.2, (1.5, 9.5, 21), (0, -.6, 0), 60, 3)), "subuh10", tuple(_bk(0, 0)), 60, .04),
    bidik("guru10_", lembut(di(BT5, (111.15, (14, 12.5, 30), (-3, 4, -6), 58, 3), (112.3, (10.5, 7.0, 17), (-1.4, 3.2, 1), 56, 1), (113.5, (5.6, 3.0, 6.4), (-1.2, 2.6, 3.9), 56, 0), (115.25, (4.6, 2.6, 4.4), (-1.2, 2.6, 4.1), 56, -1))), "segel10", tuple(BT5 + V(0, 0, 2)), 30, .06),
    bidik("retak10_", di(BT5, (115.2, (1.0, 2.7, 12.2), (-.35, 3.2, 1.4), 50, 2), (116.6, (.5, 2.7, 11.6), (-.3, 3.3, 1.4), 50, 0), (118.0, (.1, 2.8, 11.0), (-.3, 3.4, 1.4), 49, -1), (119.7, (-.1, 3.0, 10.4), (-.25, 3.5, 1.4), 48, -2)), "segel10", tuple(BT5 + V(0, 0, 2)), 18, .08),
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
CUES = [(0.02, "thump"), (3.36, "thump"), (25.6, "step"), (26.4, "step"), (27.2, "step"), (37.62, "thump"), (44.12, "thump"), (46.1, "step"), (46.55, "step"), (47.0, "step"), (47.45, "step"), (48.71, "thump"), (48.93, "thump"), (67.05, "thump"), (69.62, "pass"), (71.62, "thump"), (73.0, "thump"), (75.02, "crack"), (76.8, "thump"), (77.48, "thump"), (79.42, "thump"), (80.06, "thump"), (82.18, "thump"), (82.96, "thump"), (94.45, "pass"), (94.45, "thump"), (97.24, "crack"), (97.24, "thump"), (99.09, "crack"), (99.09, "thump"), (101.02, "crack"), (105.03, "thump"), (115.62, "thump")]   # ski, wind, rumble tidak dipakai (desis)


scene = Scene(length=119.6, fps=30, music=0.0, audio_start=0, shots=SHOTS, world=dunia, animate=animate, cast=tuple(K_.SPEC[k] for k in ("ren", "kaito", "guru", "lin")), shader=(Path(__file__).resolve().parent / "salju.glsl").read_text(encoding="utf-8"), cues=CUES)
