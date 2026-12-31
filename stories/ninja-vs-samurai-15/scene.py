"""The Last War Between Ninja and Samurai (Part 15): serangan terakhir. Cerita fiksi, serius.
Tempat: jembatan tua JB, atas langit LG, kota dwarf KT, hutan elf HX, sungai RV, danau beku DN, jembatan baru JN."""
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
PANGKAS = {"ayun15_": 4.7}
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


def pedang_satu(m, a, D, T, L=5.0, s=1.0, x=None):
    """Pedang yang satu sisinya api dan satu sisinya es."""
    D = unit(D)
    x = unit(np.cross(D, V(0, 0, 1)) + 1e-6) if x is None else x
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
            if i % 2 == 0 and not (i == 2 and d > 0):                          # satu lampu dilepas supaya tidak menutup kamera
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



# ############################################################ alat dari Part 12 dan 13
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


def bulu_hitam_(m, T, c, n=20, r=5.0, benih=12):
    """Bulu sayap hitam melayang turun perlahan."""
    q = np.random.default_rng(benih).random((5, n))
    for i in range(n):
        z = (.11 * T * (.8 + .4 * q[0, i]) + q[1, i]) % 1
        p = c + V(2 * r * (q[2, i] - .5) + .5 * sin(1.7 * T + 5 * q[4, i]), 5.5 * (1 - z) - 1.9, 2 * r * (q[3, i] - .5))
        if np.linalg.norm(p - m.eye) > 1.8:
            bola(m, p, V(.045, .16, .012) * (sin(pi * z) ** .4 + .01), CAT, roll(.9 * sin(1.7 * T + i)) @ rot(T + i), .012, (18, HITAM_, 29)[i % 3], 9, 6)


SAYAP_H = (ARANG, PLUM, 18)


HITAM_ = 43


S13 = 27.0
OR13 = V(0, 0, -62.0)


E3 = V(0, 1.35, 0)


MERAH_X = X.rupa_warna((1, .16, .10), (.45, .02, .04))


W7 = ((0, X.API_), (3, X.EMAS_), (5, X.HIJAU_), (1, X.UNGU_), (0, X.API_), (6, X.UNGU_), (7, X.EMAS_))


def KR(pinggul, condong, puntir, kiri, kanan, miring=0.0, kaki=((-.42, 0, .22), (.42, 0, -.26)), o=OR13, yaw=0.0, s=S13):
    """Sikap sang raja dengan letak kedua telapak di dunia (meter)."""
    v = np.r_[np.asarray(pinggul, float), condong, miring, puntir, kaki[0], kaki[1], np.zeros(6), .1, .9, .2]
    return raih_raja(v, o, yaw, kiri, kanan, s)


def raih_raja(v, o, yaw, kiri=None, kanan=None, s=S13):
    v = np.array(v, float)
    B = rot(v[5] * .45) @ roll(v[4]) @ tilt(v[3]) @ rot(v[5] * .55)
    for d, i, p in ((-1, 12, kiri), (1, 15, kanan)):
        if p is not None:
            q = rot(yaw).T @ ((np.asarray(p, float) - o) / s - E3) + E3
            a = v[0:3] + V(0, .16, 0) + B @ V(.62 * d, 1.14, 0)
            v[i:i + 3] = (q - a) / 1.20 + V(.38 * d, 2.08, 0)
    return v


class Sikap13:
    """Kunci (detik, sikap) yang mulus, dengan napas."""

    def __init__(self, *k):
        self.f = PchipInterpolator([q[0] for q in k], np.array([q[1] for q in k]))
        self.a, self.b = k[0][0], k[-1][0]

    def __call__(self, T):
        return self.f(np.clip(T, self.a, self.b))


def rantai(T, *k, w=.24):
    """Rangkaian rekaman gerak yang dilebur: (detik mulai, nama, laju[, detik awal])."""
    h = None
    for i, (t0, n, laju, *a) in enumerate(k):
        if h is not None and T < t0 - w / 2:
            break
        g = cuplik(n, (a[0] if a else 0.0) + laju * max(0.0, T - t0) if not (n.endswith("_Loop") or n == "Sword_Idle") else laju * T + (a[0] if a else 0.0))
        h = g if h is None else campur(h, g, ease(t0 - w / 2, t0 + w / 2, T))
    return h


def kam13(*k, langkah=.10, sigma=.34):
    """Satu ambilan panjang. Kunci: (detik, titik yang dilihat, sudut derajat, jarak, tinggi kamera di atas titik itu, lensa, miring)."""
    t_, K = halus([np.r_[t, p, a, r, y, f, b] for t, p, a, r, y, f, b in k], sigma, langkah)
    h = []
    for t, x in zip(t_, K):
        a = np.deg2rad(x[3])
        h.append((float(t), (x[0] + x[4] * sin(a), x[1] + x[5], x[2] + x[4] * cos(a)), tuple(x[0:3]), float(x[6]), float(x[7])))
    return h


def garis_waktu(*k):
    """(detik, x, y, z) -> letak yang mulus."""
    p = PchipInterpolator([q[0] for q in k], np.array([q[1:] for q in k], float))
    return lambda T: p(np.clip(T, k[0][0], k[-1][0]))


def selubung(m, T, t0, t1, naik=True, warna=(KERTAS, 28, KERTAS, 15)):
    """Kamera menembus awan: gumpalan datang dari tepi layar, menutup ke tengah."""
    f = unit(ARAH_K(T))
    u = np.clip((T - t0) / (t1 - t0), 0, 1)
    if not naik:
        u = 1 - u
    if u <= 0:
        return
    x = unit(np.cross(f, V(0, 1, .01)))
    y = np.cross(x, f)
    q = np.random.default_rng(6).random((4, 34))
    for i in range(34):
        r = (1 - (i / 33)) ** .6                                               # tepi dulu, tengah terakhir
        a = 2.4 * i + 1.1 * u
        k = ease(.50 * (1 - r), .50 * (1 - r) + .42, u)
        if k > .01:
            c = m.eye + (5.0 + .8 * q[0, i]) * f + 3.6 * r * (.62 * x * cos(a) + 1.15 * y * sin(a)) * (1.5 - .5 * k)
            m.ball(c, (.45 + 1.15 * q[1, i] ** .5) * k * 1.2, CAT, warna[i % len(warna)], n=19, m=12)


def ARAH_K(T):
    """Arah pandang kamera adegan yang sedang digambar."""
    s = next(q for q in SHOTS if q.name == NAMA_K[0])
    return np.asarray(s.spline(T + GESER[s.name])[3:6], float)


NAMA_K = [""]


# ------------------------------------------------------------ pasukan yang beterbangan seperti daun


SUKU13 = ("sam", "nin", "dwarf", "elf", "biksu", "binatang", "valk")


SIAPA = ("ren", "kaito", "lin", "bruna", "raiga", "sigrid")


def TANDUK_(w):
    """Pangkal dan arah tanduk kanan sang raja."""
    H = w["H"]
    return w["kepala"] + S13 * (H @ V(.28, .32, .04)), H @ unit(V(1.0, .62, .02))


def _satu13(m, T, n, p, yaw, h, rr, sela=2.4, v=None, sj=None):
    if np.linalg.norm(p + V(0, 1.2, 0) - m.eye) < sela:
        return
    if n == "raiga":
        hewan(m, T, n, p, yaw, h, None, dict(rr, listrik=.9, cakar=.5), v=v, sela=0)
    elif n == "sigrid":
        w_, rig = pose(h)
        w_ = v(w_.copy()) if v else _tebas_tanduk(w_, T)
        sigrid(m, T, p, yaw, w_, senjata=1.0 if sj is None else sj, r=dict(rr, kepak=.55 * sin(7.5 * T) if p[1] > 1.5 else -.45, sayap=.9), rig=rig)
    elif n == "bruna":
        orang(m, T, n, p, yaw, h, None, rr, 0 if sj is None else sj, None, v or (lambda q: _tebas_tanduk(q, T)), sela=0)
    elif n == "lin":
        orang(m, T, n, p, yaw, h, None, rr, sj, None, v or _tegak_lin, sela=0)
    else:
        orang(m, T, n, p, yaw, h, None, dict(rr, sinar=.9), sj, None, v or (lambda q: _tebas_tanduk(q, T)), sela=0)


# ------------------------------------------------------------ kejadian babak pertama


_RL = PchipInterpolator([0, .18, .30, .50, .82, 1.0, 1.2, 2.0], S13 * np.array([.19, .20, .225, .236, .215, .175, .160, .158]))


def _di_lengan(w, c, f=0.0):
    """Permukaan depan lengan kanan sang raja. c 0..1 telapak ke siku, 1..2 siku ke pundak; f sudut ke samping. Letak dan arah naik."""
    A, B, C = w["kanan"], w["siku_"], w["pundak_"]
    g = PchipInterpolator([0, .8, 1.0, 1.2, 2.0], np.array([A, lerp(A, B, .8), lerp(B, .5 * (lerp(A, B, .8) + lerp(B, C, .2)), .4), lerp(B, C, .2), C]))
    u = unit(g(min(2, c + .05)) - g(max(0, c - .05)))
    n = V(.30, .50, 1.0)
    n = unit(n - (n @ u) * u)
    return g(c) + float(_RL(c)) * (n * cos(f) + np.cross(n, u) * sin(f)), u


def _di_bahu(w, a):
    """Permukaan pelindung bahu kanan; a = arah di badan sang raja."""
    a = unit(np.asarray(a, float))
    R = roll(-.35)
    b = R.T @ a
    return w["bahu_"] + S13 * (w["dada"] @ (R @ (b / np.linalg.norm(b / V(.36, .30, .34)))))


def sayap13(m, T, w, k):
    """Enam sayap hitam raksasa di punggung sang raja."""
    if k < .02:
        return
    p = .5 * (w["pundak"] + w["pundak_"])
    for d in (-1, 1):
        for i, (y, a, L) in enumerate(((3, .72, 74), (-3, .14, 66), (-9, -.40, 54))):
            g = lerp(-1.25 + .1 * i, a, k) + .10 * k * sin(1.9 * T + .5 * i)
            sayap_lepas(m, p + V(7 * d, y, -9), rot(.35 * d * (1 - .5 * k)), d, L * (.35 + .65 * k), g, .55 * k, 11, SAYAP_H, 2)


# ------------------------------------------------------------ BABAK A: medan perang, satu ambilan tanpa potongan


def lampu7_b(m, T, w):
    c = w["kepala"] + V(0, 12, -3)
    for i in range(7):
        a = pi * (i / 6) + .16 * sin(.8 * T)
        p = c + V(-31 * cos(a), 25 * sin(a), 0)
        r = 2.5 + .2 * sin(5 * T + i)
        m.ball(p, r, PIJAR, W7[i][0] if i != 4 else 0, n=21, m=15)
        m.ball(p, .55 * r, PIJAR, 7, n=13, m=9)
        cincin(m, p, 1.55 * r, .16 * r, eye3, W7[i][0])


PD = {"ren": (-2.2, 3.4, .5), "kaito": (2.0, 2.6, -.4), "lin": (-6.4, .2, 1.2), "bruna": (6.6, 4.8, -1.0), "raiga": (-7.4, 7.6, 2.0), "sigrid": (7.6, -1.6, -2.0)}


def _genggam13(w):
    """Titik di lengkung jari tangan kanan sang raja."""
    u = unit(w["jari_"] - w["kanan"])
    z = w["dada"][:, 2]
    z = unit(z - (z @ u) * u)
    return w["kanan"] + S13 * (.34 * u + .33 * z) - V(0, 1.4, 0)


def bulu_besar(m, T, n=46):
    q = np.random.default_rng(21).random((5, n))
    for i in range(n):
        t = T - 46.75 - .5 * q[0, i]
        if t < 0:
            continue
        a = pi * (q[1, i] - .5) * 1.5
        p = V(0, 62, -58) + V(sin(a), .1 + .3 * q[2, i], cos(a)) * (56 * (1 - exp(-1.5 * t))) * (.5 + .7 * q[3, i]) + V(0, -7 * t, 0)
        if np.linalg.norm(p - m.eye) > 5 and p[1] > .4:
            s = min(1, 3 * t)
            bola(m, p, V(.34, 1.5, .10) * s, CAT, roll(1.2 * sin(1.3 * T + i)) @ rot(T + i), .06, (18, HITAM_, 29)[i % 3], 9, 6)


_tebas_tanduk = lambda w, T: w
# ############################################################ alat dari Part 14, 10, 7, dan 2
SUNS.update(jemb15=((-0.45, 0.58, 0.68), 0.30, 0.50), bintang15=((0.55, 0.40, 0.73), 0.15, 0.15), danau15=((-0.35, 0.55, 0.76), 0.10, 0.52), fajar15=((0.50, 0.46, 0.73), 0.45, 0.0), siang15=((-0.45, 0.62, 0.64), 0.40, 0.0), senja15=((0.52, 0.50, 0.69), 0.80, 0.10), hutan15=((-0.40, 0.70, 0.59), 0.45, 0.05))
JENIS14 = ("orc", "goblin", "troll", "ogre", "minotaur")


def _bebas_kamera(p, nama, t0, t1, r=2.6, r2=1.2, tinggi=5.5, jauh=9.0, tinggi_benda=2.0):
    """True bagi letak yang tidak dilewati kamera adegan itu dan tidak menutup titik pandangnya."""
    s = next(q for q in SHOTS if q.name == nama)
    ok = np.ones(len(p), bool)
    for T in np.arange(t0, t1, .12):
        k = np.asarray(s.spline(T + GESER[nama]), float)
        if k[1] > tinggi:
            continue
        a, d = k[[0, 2]], k[[3, 5]] * min(k[6], jauh) * .86
        w = p[:, [0, 2]] - a
        u = np.clip((w @ d) / max(d @ d, 1e-6), 0, 1)
        ok &= np.linalg.norm(w, axis=1) > r
        if k[1] < 3.4:
            ok &= np.linalg.norm(w - u[:, None] * d, axis=1) > r2
    return ok


def _taruh14(m, T, p, yaw, ger, j, r, dekat=11.0, sela=2.4, s=1.0):
    d = np.linalg.norm(p + V(0, 1.5, 0) - m.eye, axis=1)
    ok, dk = d > sela, d < dekat
    N_ = M_.N_G
    w = (3 * r[6] * .999).astype(int)
    for jn in range(5):
        for g in set(ger[j == jn]):
            i0 = ok & (j == jn) & (ger == g)
            if not i0.any():
                continue
            G = GERAK_G[g]
            L = G[2] - G[1] if g not in ("sorak", "kepal") else .62
            fz = N_ * (T / L * (.92 + .16 * r[2]) + r[0])
            f, wz = np.floor(fz).astype(int) % N_, fz - np.floor(fz)
            S = s * BESAR[JENIS14[jn]] * (.92 + .18 * r[1])
            for z in set(zip(f[i0].tolist(), w[i0].tolist(), dk[i0].tolist())):
                i = i0 & (f == z[0]) & (w == z[1]) & (dk == z[2])
                _cetak_g(JENIS14[jn], g, z[0], z[1], z[2]).taruh(m, p[i], yaw[i], S[i], _cetak_g(JENIS14[jn], g, (z[0] + 1) % N_, z[1], z[2]), wz[i])


def _tujuh(m, j, q, R, jr, f=0, gerak="siaga", dekat=11, sela=3.0):
    from pejuang import _cetak as C_
    S = np.full(len(q), 1.05)
    for k, s in enumerate(SUKU13):
        for d in (True, False):
            z = (j == k) & ((jr < dekat) == d) & (jr > sela)
            if not z.any():
                continue
            if s in ("sam", "nin"):
                taruh_R(m, C_(s, "diam", f, d), q[z], R[z], S[z])
            elif s == "biksu":
                taruh_R(m, _cetak_biksu(gerak, f, 1, d), q[z], R[z], S[z])
            else:
                g = {"dwarf": "dwarf", "elf": "elf", "binatang": "serigala", "valk": "valkyrie"}[s]
                taruh_R(m, _cetak_g(g, gerak if g != "valkyrie" else "terbang", f, 1, d), q[z], R[z], S[z] * BESAR.get(g, 1.05) / 1.05)


def rantai_besi(m, a, b, lendut=0.0, s=1.0, n=26, w=BESI):
    """Rantai besi dari a ke b."""
    t = np.linspace(0, 1, n + 1)
    p = a + t[:, None] * (b - a) - (4 * lendut * t * (1 - t))[:, None] * V(0, 1, 0)
    for i in range(n):
        d = p[i + 1] - p[i]
        c, L = .5 * (p[i] + p[i + 1]), float(np.linalg.norm(d))
        d = d / max(L, 1e-6)
        x = unit(np.cross(d, V(.1, 1, .2)))
        y = np.cross(d, x)
        x = x if i % 2 else y
        for e in (-1, 1):
            m.rod(c - .5 * L * d + .30 * s * e * x, c + .5 * L * d + .30 * s * e * x, .115 * s, CAT, w, 5)
        m.rod(c - .5 * L * d - .34 * s * x, c - .5 * L * d + .34 * s * x, .115 * s, CAT, w, 5)


DEBU_ = (27, 29, 45, 43)


LG, JB = V(1500.0, 0, -1000.0), V(3000.0, 0, -1000.0)


def planet14(m):
    """Dunia kecil di bawah sana: laut, daratan, awan, dan badai merah di atas medan perang."""
    c, R = LG + V(0, -262, -40), 220.0
    m.ball(c, R, CAT, 11, n=121, m=61)
    r = np.random.default_rng(150)
    k = np.array([V(sin(a) * sin(b), cos(b), cos(a) * sin(b)) for a, b in zip(6.283 * r.random(400), np.arccos(1 - 1.25 * r.random(400)))])
    for i in range(70):                                                        # daratan
        N = k[i]
        x = unit(np.cross(N, V(.1, .2, 1)))
        s = 10 + 24 * r.random()
        bola(m, c + (R - .4) * N, V(s, 1.0, s * (.5 + .6 * r.random())), CAT, np.column_stack((x, N, np.cross(x, N))) @ rot(6 * r.random()), 0, (53, 38, 14, 29)[i % 4], 15, 7)
    for i in range(70, 330):                                                   # awan
        N = k[i]
        x = unit(np.cross(N, V(.1, .2, 1)))
        s = 3 + 9 * r.random()
        bola(m, c + (R + 1.6) * N, V(2.0 * s, .9, .6 * s), CAT, np.column_stack((x, N, np.cross(x, N))) @ rot(.5 * r.random()), 0, (KERTAS, 28, 28)[i % 3], 11, 6)
    N0 = unit(V(.04, 1, .34))                                                  # badai merah
    x = unit(np.cross(N0, V(0, 0, 1)))
    y = np.cross(x, N0)
    for i in range(70):
        a = 2.4 * i
        q = 1.3 * i ** .75
        s = 2.2 + 1.8 * r.random()
        bola(m, c + (R + 2.4) * N0 + q * (x * cos(a * .35 + .28 * q) + y * sin(a * .35 + .28 * q)) - .5 * q * q / R * N0, V(1.7 * s, .8, s), CAT, np.column_stack((x, N0, -y)), 0, (MERAH, 26, 9)[i % 3], 9, 6)


def jembatan14(m):
    """Jembatan tua tempat dulu ayah mereka gugur: patah di tengah, sungai gelap di bawahnya."""
    c = JB
    bidang_tanah(m, c, np.linspace(-170, 170, 41), np.linspace(-150, 110, 33), lambda x, z: -3.6 + 5.4 * np.clip((np.abs(x + 2.5 * np.sin(.05 * z)) - 9.2) / 3.4, 0, 1) ** .8 + 1.2 * np.sin(.07 * x) * np.cos(.06 * z) * np.clip((np.abs(x) - 14) / 20, 0, 1) + 26 * np.clip((np.abs(x) - 60) / 90, 0, 1) ** 1.5)
    X, Z = np.meshgrid(np.linspace(-14, 14, 15), np.linspace(-150, 110, 61))
    q = np.stack((X + 2.5 * -np.sin(.05 * Z), -2.35 + .06 * np.sin(1.3 * Z + X), Z), -1) + c
    m.add(q[::-1], CAT, 11, np.broadcast_to(up, q.shape), q[::-1], False)
    jembatan_kayu(m, c + V(0, -.1, 0), 1.1)
    kotak(m, c + V(0, 2.02, .15), (3.2, .20, 1.15), CAT, COKELAT, roll(.02), .03)                          # satu balok yang tersisa
    kotak(m, c + V(-.3, 1.98, -1.35), (3.0, .18, .75), CAT, 14, roll(-.05) @ rot(.05), .03)
    r = np.random.default_rng(160).random((5, 60))
    for i in range(26):                                                        # serpihan kayu di sungai dan di tepi
        a = V(-7 + 14 * r[0, i], -2.2, -9 + 18 * r[1, i])
        kotak(m, c + a, (1.6 + 1.6 * r[2, i], .16, .4), CAT, (COKELAT, MERAH)[i % 2], rot(6 * r[3, i]) @ roll(.3 * (r[4, i] - .5)), .03)
    for i in range(34):
        d = -1 if i % 2 else 1
        x, z = d * (15 + 34 * r[0, i]), -58 + 92 * r[1, i]
        if z > -3 and abs(x) < 24:
            continue
        p = c + V(x, 1.5, z)
        if i % 3 == 0:
            maple(m, p, 6 + 4 * r[2, i], i, (MERAH_BARA, 26, 9))
        else:
            pohon_mati(m, p, 6 + 4 * r[2, i], i, False)
    for d in (-1, 1):
        tiang_lampion(m, c + V(13.4 * d, 1.75, -3.4), -d)
    for i, (x, z) in enumerate(((-15.5, 3.6), (15.4, 4.2))):                   # dua nisan kecil para ayah
        kotak(m, c + V(x, 2.6, z), (1.0, 1.9, .5), CAT, (ABU, 27)[i], garis=.04)
        kotak(m, c + V(x, 1.75, z), (1.6, .4, 1.0), CAT, 27, garis=.04)
        m.rod(c + V(x - .53, 2.9, z + .27), c + V(x + .53, 2.9, z + .27), .05, CAT, MERAH, 6)


def KRL(*a, **k):
    return KR(*a, **dict(k, o=LG + V(0, -36, -20)))


L_ = lambda *a: LG + V(*a)


MH = LG + V(0, 88, -14)                                                        # pusat matahari hitam


def matahari_hitam(m, T, c, r, api=1.0, n=26, arah=None):
    """Bola gelap berbibir api."""
    if r < .05:
        return
    f = unit(c - m.eye) if arah is None else arah
    x = unit(np.cross(f, V(0, 1, .01)))
    y = np.cross(x, f)
    m.ball(c, r, PIJAR, 9, n=49, m=25)
    Rr = np.column_stack((x, -f, y))
    cincin(m, c, r * 1.03, r * .055, Rr, 2)
    cincin(m, c, r * 1.10, r * .030, Rr, 6)
    cincin(m, c, r * (1.22 + .03 * sin(3 * T)), r * .012, Rr, 0)
    for i in range(n):
        a = 2 * pi * i / n + .12 * T
        d = x * cos(a) + y * sin(a)
        L = r * (.30 + .16 * sin(2.3 * T + 2.4 * i)) * api
        nyala(m, c + r * 1.0 * d, L, 1.3 * T, i, condong=tuple(1.5 * d - V(0, .9, 0)), warna=(1, 0, 6)[i % 3] if False else 0)


@lru_cache(None)
def _bintang14():
    r = np.random.default_rng(170).random((5, 420))
    a, b = 6.283 * r[0], np.arccos(1 - 1.25 * r[1])
    R = 130 + 150 * r[2]
    p = MH + np.stack((R * np.sin(a) * np.sin(b), R * np.cos(b) * .9, R * np.cos(a) * np.sin(b)), 1)
    return p, r


HX = V(-1500.0, 0, 1000.0)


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


RV, LB = V(1500.0, 0, 1000.0), 7.0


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
    return p + RV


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
    pl = p - RV
    ok = (np.hypot(pl[:, 0] + 9.4, pl[:, 2] - 2.4) > 4.6) & (np.hypot(pl[:, 0] - 10.0, pl[:, 2] - 2.4) > 4.6) & ~((np.abs(pl[:, 0]) < 17) & (np.abs(pl[:, 0]) > 10.5) & (np.abs(pl[:, 2]) < 34) & (r[5] < .75))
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
        bola(m, RV + V(-5.6 + 2.8 * i, -.05, -30 + .8 * sin(3 * i)), V(1.0, .34, .8), CAT, rot(i), .04, 12, 11, 7)


def air(m, T, cermin=0.0):
    """Permukaan sungai. cermin 1 = hanya riak, di bawahnya bayangan."""
    z = np.linspace(-150, 70, 75)
    x = np.linspace(-1, 1, 7)
    q = np.array([[RV + V(_cx(b) + a * (LB + 1.6), 0.0, b) for a in x] for b in z])
    n = np.broadcast_to(up, q.shape)
    if np.cross(q[1, 0] - q[0, 0], q[0, 1] - q[0, 0])[1] < 0:
        q = q[:, ::-1]
    m.add(q, SUNGAI_, 1.0 if cermin else 0.0, n, q, False)
    if cermin:
        d = q.copy()
        d[:, :, 1] = -9.0
        m.add(d, 187, 38, n, d, False)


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


def pinggiran(m, c, torii_=True):
    """Bukit-bukit di sekeliling danau."""
    bukit_salju(m, c + V(0, -.4, -70), 44, 11.6, 3)
    for x, z, r, h, b in ((-120, -150, 90, 46, 5), (105, -165, 95, 54, 6), (-10, -210, 120, 70, 7), (190, -60, 80, 40, 8), (-195, -50, 85, 42, 9), (-150, 120, 80, 34, 12), (150, 125, 80, 36, 13)):
        bukit_salju(m, c + V(x, -2, z), r, h, b)
    pohon_mati(m, c + BUKIT + V(5.4, -.6, -3.2), 10.0, 2)
    pohon_mati(m, c + BUKIT + V(-7.5, -1.2, -5.0), 7.0, 5)
    if torii_:
        torii(m, c + BUKIT + V(0, -.7, -7.0), 1.35)




# ############################################################ dunia Part 15
JN = V(3000.0, 0, 1000.0)                                                      # jembatan baru di musim semi
BKT = V(-31.0, 0, -45.0)                                                       # bukit sakura tempat dua sahabat tua duduk


def tanah_jb(x, z):
    """Tinggi tanah di sekitar jembatan tua."""
    x, z = np.asarray(x, float), np.asarray(z, float)
    return -3.6 + 5.4 * np.clip((np.abs(x + 2.5 * np.sin(.05 * z)) - 9.2) / 3.4, 0, 1) ** .8 + 1.2 * np.sin(.07 * x) * np.cos(.06 * z) * np.clip((np.abs(x) - 14) / 20, 0, 1) + 26 * np.clip((np.abs(x) - 60) / 90, 0, 1) ** 1.5


def tanah_jn(x, z):
    """Lembah musim semi: sungai, dua tepi, dan bukit sakura."""
    x, z = np.asarray(x, float), np.asarray(z, float)
    h = -3.6 + 5.4 * np.clip((np.abs(x + 2.5 * np.sin(.05 * z)) - 9.2) / 3.4, 0, 1) ** .8
    h = h + 1.4 * np.sin(.06 * x + 1) * np.cos(.05 * z) * np.clip((np.abs(x) - 18) / 20, 0, 1)
    r = np.hypot(x - BKT[0], (z - BKT[2]) * 1.05)
    h = h + 10.5 * np.exp(-(r / 13.5) ** 2) * np.clip((np.abs(x) - 11) / 6, 0, 1)
    return h + 30 * np.clip((np.hypot(x, z) - 85) / 110, 0, 1) ** 1.4


def di_jn(p):
    p = np.atleast_2d(np.asarray(p, float)).copy()
    p[:, 1] = tanah_jn(p[:, 0], p[:, 2])
    return p + JN


def jembatan_baru(m):
    xs = np.unique(np.concatenate((np.linspace(-230, -56, 18), np.linspace(-56, 56, 65), np.linspace(56, 230, 18))))
    zs = np.unique(np.concatenate((np.linspace(-230, -78, 16), np.linspace(-78, 40, 60), np.linspace(40, 200, 14))))
    bidang_tanah(m, JN, xs, zs, tanah_jn, 3.0)
    X, Z = np.meshgrid(np.linspace(-14, 14, 9), np.linspace(-170, 150, 81))
    q = np.stack((X + 2.5 * -np.sin(.05 * Z), -2.0 + 0 * X, Z), -1) + JN
    m.add(q[::-1], SUNGAI_, 0.0, np.broadcast_to(up, q.shape), q[::-1], False)
    jembatan_kayu(m, JN, 0.0)
    for x in (-13.2, 13.2):                                                    # gerbang bertali lampion di kedua ujung
        for z in (-3.1, 3.1):
            lentera(m, JN + V(x, 1.7, z), 1.0)
    r = np.random.default_rng(301).random((6, 400))
    n = 0
    for i in range(400):                                                       # pohon sakura
        x, z = 150 * (r[0, i] - .5), 40 - 130 * r[1, i]
        if abs(x) < 17 or np.hypot(x - BKT[0], z - BKT[2]) < 15 or (abs(x) < 46 and z > -22) or (z > 12) or (abs(x) < 34 and -44 < z < -18 and x > 0):
            continue
        sakura(m, di_jn([(x, 0, z)])[0] - V(0, .2, 0), 6.5 + 4 * r[2, i], i % 7)
        n += 1
        if n == 26:
            break
    sakura(m, di_jn([BKT + V(2.6, 0, -3.2)])[0] - V(0, .3, 0), 12.5, 3)       # pohon tua di puncak bukit
    for i, (x, z, a) in enumerate(((21, -13, -.9), (31, -20, -.7), (24, -31, -.5), (43, -12, -1.1), (-40, -13, 1.0), (-52, -22, .9), (52, -30, -.8))):
        p = di_jn([(x, 0, z)])[0]
        if i % 3 == 0:
            rumah_kertas(m, p, 8, 6, 4, rot(a))
        elif i % 3 == 1:
            pondok_jerami(m, p, 1.5, a, (10, 25, 20)[i % 3], i)
        else:
            tenda_serigala(m, p, 1.5, a, i)
    q = np.random.default_rng(302).random((5, 1500))
    x, z = 120 * (q[0] - .5), 30 - 100 * q[1]
    ok = (np.abs(x + 2.5 * np.sin(.05 * z)) > 13.0) & (np.hypot(x - BKT[0], z - BKT[2]) > 3.2)
    p = di_jn(np.stack((x, 0 * x, z), 1))
    for j in range(5):
        i = ok & (np.arange(1500) % 5 == j)
        _bunga15(j).taruh(m, p[i], 6 * q[2][i], .8 + .7 * q[3][i])


@lru_cache(None)
def _bunga15(j):
    q = np.random.default_rng(310 + j).random((3, 9))

    def g(m):
        for i in range(5):
            a = 6.28 * q[0, i]
            e = V(.26 * sin(a) * q[1, i], .22 + .20 * q[2, i], .26 * cos(a) * q[1, i])
            m.rod(V(.6 * e[0], -.05, .6 * e[2]), e, .018, CAT, HIJAU, 4)
            bola(m, e, V(.075, .045, .075), CAT, garis=0, v=(MERAHMUDA, KERTAS, KUNING, 24, MERAHMUDA)[(i + j) % 5], n=7, b=5)
    return Cetakan(g)



def dunia(m):
    planet14(m)
    jembatan14(m)
    kota_dwarf(m)
    hutan_dalam(m, HX, False)
    padang_liar(m)
    bidang(m, DN, 330, DANAU)
    pinggiran(m, DN)
    jembatan_baru(m)


# ############################################################ alat Part 15
def salin_warna(m, gambar, f):
    """Gambar sesuatu lalu ubah warnanya: f(v) menerima larik titik mesin (kolom 9 bahan, 10 ragam)."""
    n0 = len(m.v)
    x = gambar(m)
    for i in range(n0, len(m.v)):
        m.v[i] = f(np.array(m.v[i], "f4"))
    return x


def roh(m, gambar, w=3, k=1.0):
    """Arwah: sosok yang sama, tetapi seluruh tubuhnya cahaya. k 0..1 terbit dari es."""
    def f(z):
        z[:, 10] = np.where(z[:, 9] == 3, z[:, 10], np.where(z[:, 9] == HITAM, z[:, 10], w))
        z[:, 9] = np.where((z[:, 9] == 3) | (z[:, 9] == HITAM), z[:, 9], PIJAR)
        z[:, 1] -= 3.0 * (1 - k)
        return z
    return salin_warna(m, gambar, f)


WP = (0, 4, 3, 5, 2, 7, 1, 6)                                                  # warna cahaya: samurai, ninja, biksu, elf, dwarf, valkyrie, binatang, monster
WP_X = (X.API_, X.ES_, X.EMAS_, X.HIJAU_, X.rupa_warna((1, .16, .10), (.45, .02, .04)), X.BAJA_, X.UNGU_, X.rupa_warna((.55, .30, 1), (.2, .05, .5)))


def pelangi(m, T, p, r, n0=0, putar_=0.0):
    """Butir-butir delapan warna sepanjang titik p (N,3)."""
    p = np.atleast_2d(p)
    i = (np.arange(len(p)) + n0) % 8
    for w in range(8):
        k = i == w
        if k.any():
            bara(m, p[k], np.broadcast_to(r, len(p))[k], WP[w])


def bilah8(m, a, D, T, L=5.0, s=1.0, redup_=0.0, x=None):
    """Pedang cahaya delapan pasukan: satu sisi api, satu sisi es, delapan warna berpilin."""
    D = unit(D)
    x = unit(np.cross(D, V(0, 0, 1)) + 1e-6) if x is None else x
    y = np.cross(x, D)
    m.rod(a - .55 * s * D, a + .30 * s * D, .062 * s, CAT, EMAS, 9)
    m.rod(a - .55 * s * D, a + .30 * s * D, .086 * s, 3, 0, 9)
    bola(m, a + .32 * s * D, V(.24, .06, .24) * s, CAT, _arah_(D), .016 * s, EMAS, 15, 7)
    if L <= .05:
        return
    q = np.array([[a + .34 * s * D + (-1 + 2 * k) * .16 * s * x, a + (L * .90) * D + (-1 + 2 * k) * .15 * s * x, a + L * D] for k in (0, 1)])
    for z in (.03, -.03):
        w = q + z * s * y
        m.add(w if z > 0 else w[::-1], PIJAR, 7, np.broadcast_to(y * np.sign(z), w.shape), w, False)
    m.rod(a + .34 * s * D, a + L * .95 * D, .10 * s, PIJAR, 7, 8)
    m.rod(a + .34 * s * D, a + L * .95 * D, .15 * s, 3, 0, 8)
    k = 1 - redup_
    n = int(9 * L / s)
    u = np.linspace(.12, .96, n)
    b = 7.5 * u * L / 5 - 3.2 * T
    p = a + (u * L)[:, None] * D + (.24 * s * (1 - .5 * u))[:, None] * (np.cos(b)[:, None] * x + np.sin(b)[:, None] * y)
    pelangi(m, T, p, .085 * s * k + .01)
    for j in range(max(3, int(L * 2.2 / s))):
        v = .5 * s + (L - .7 * s) * j / max(3, int(L * 2.2 / s))
        nyala(m, a + v * D - .10 * s * x, (.40 + .08 * sin(5 * T + j)) * s * k + .02, T, j, condong=tuple(-.7 * x + .5 * D), warna=0)
        kristal(m, a + v * D + .09 * s * x, unit(x + .8 * D), (.55 + .10 * (j % 3)) * s * k + .02, .10 * s, 0, .016 * s)


def raja15(m, T, o, yaw, v, r=None, s=4.0, kuat=.5):
    return raja_(m, T, o, yaw, napas(v, T, kuat), 0, dict(dict(kibar=.45, mata=1.15, marah=.9, potong=1, genggam=.35), **(r or {})), s)


def KS(o, pinggul, condong, puntir, kiri, kanan, miring=0.0, yaw=0.0, kaki=((-.42, 0, .22), (.42, 0, -.26)), s=4.0):
    """Sikap sang raja yang sudah mengecil; telapak dalam meter dunia relatif kakinya (sebelum diputar)."""
    o = np.asarray(o, float)
    R = rot(yaw)
    return KR(pinggul, condong, puntir, None if kiri is None else o + R @ V(*kiri), None if kanan is None else o + R @ V(*kanan), miring, kaki, o, yaw, s)


def pintu_langit(m, T, c, r, N=(0, 0, 1)):
    """Robekan hitam berputar yang menelan orang; N arah muka."""
    if r < .05:
        return
    N = unit(np.asarray(N, float))
    x = unit(np.cross(V(.02, 1, .01), N))
    y = np.cross(N, x)
    R = np.column_stack((x, y, N))
    a = np.linspace(0, 2 * pi, 49)
    for z in (.02, -.02):
        q = np.array([[c + R @ V(k * r * (1 + .05 * sin(5 * b + 3 * T)) * cos(b), k * r * (1 + .05 * sin(5 * b + 3 * T)) * sin(b), z) for b in a] for k in (.01, .55, 1)])
        q = q if z > 0 else q[:, ::-1]
        m.add(q, HITAM, 0, np.broadcast_to(N * np.sign(z), q.shape), None, False)
    Rr = np.column_stack((x, N, y))
    cincin(m, c, r * 1.02, r * .055, Rr, 1)
    cincin(m, c, r * 1.10, r * .025, Rr, 2)
    for j in range(5):
        z = (.5 * T + .2 * j) % 1
        r_ = (1 - z) * r * .95
        p = [c + R @ V(r_ * sin(b + 4 * z), r_ * cos(b + 4 * z), .10) for b in np.linspace(0, 1.4 * pi, 15)]
        for u, w in zip(p, p[1:]):
            m.rod(u, w, r * (.018 * (1 - z) + .003) * min(1, 6 * z), PIJAR, 1, 5)


def silau_layar(m, u, w=7):
    """Layar tertutup cahaya; u 0..1 tebalnya tirai (1 = penuh)."""
    if u >= .995:
        q = roundmesh(25, 13)
        m.add(m.eye + .5 * q, PIJAR, w, -q, q)


def dua15(m, T, letak, klip, r=(None, None), v=(None, None), senjata=1.4, s=1.05, sela=1.2, sinar=.9, guling=(0, 0)):
    """Ren dan Kaito; letak(d, T) -> (titik, hadap) dan klip(d, T) -> rekaman gerak."""
    h = []
    for i, (n, d) in enumerate((("ren", -1), ("kaito", 1))):
        o, yaw = letak(d, T)
        if np.linalg.norm(o + V(0, 1.4, 0) - m.eye) < sela:
            h.append(None)
            continue
        h.append(orang(m, T, n, o, yaw, klip(d, T), None, dict(dict(mata=1.1, marah=.8, sinar=sinar), **(r[i] or {})), senjata, s, v[i], sela=sela))
    return h


GL10 = V(0, -400.0, 0)


def cuplikan15_(m, T):
    """Layar cuplikan; gambarnya diganti potongan video Part 14 saat render."""
    suasana(m, T, GL10, 0.0, 0.0)
    q = roundmesh(25, 13)
    m.add(m.eye + 30 * q, PIJAR, 9, -q, q)


SHOTS = (bidik("cuplikan15_", di(GL10, (0, (0, .9, 8.4), (0, .9, 0), 46, 0), (2, (0, .9, 8.3), (0, .9, 0), 46, 0), (4.7, (0, .9, 8.2), (0, .9, 0), 46, 0)), "segel10", tuple(GL10), 12, .06),)


# ############################################################ BABAK A: jembatan tua, matahari hitam jatuh (0 - 26.4)
HB = JB + V(0, 3.62, 1.02)                                                     # tempat ketiga tangan bertemu
KA = JB + V(-62, -182, -232)                                                   # kaki sang raja di balik cakrawala
SA = 72.0                                                                      # besarnya
_MA = garis_waktu((-1, -58, 134, -215), (6.0, -56, 140, -215), (7.6, -54, 142, -210), (12.0, -46, 112, -200), (18.0, -40, 92, -192), (23.0, -30, 88, -186), (26.6, -12, 104, -170))
_MR = garis_waktu((-1, 0, 0, 48), (7.0, 0, 0, 50), (12, 0, 0, 58), (20, 0, 0, 66), (26.6, 0, 0, 72))


def raja15a(m, T):
    c = JB + _MA(T)
    r = float(_MR(T)[2])
    dorong = ease(6.6, 8.2, T)
    k = lambda d: c + V(d * r * .98, lerp(-r * .15, r * .55, dorong), lerp(-6, -34, dorong))
    v = KR((0, 1.14 - .04 * dorong, 0), lerp(-.02, .16, dorong), 0, k(-1), k(1), 0.0, o=KA, s=SA, yaw=0.0)
    return raja_(m, .5 * T, KA, .12, napas(v, .5 * T, .3), 0, dict(kibar=.5, mata=1.2 + .2 * denyut(.4, 6.6, T), marah=.9, potong=1, genggam=.2, tunduk=.10, buka=.95 * bicara(T) if T < 6.8 else .5 * denyut(6.8, 9.0, T)), SA), c, r


def tiga15(m, T):
    """Ren, Kaito, dan Lin masih menggenggam cahaya kecil itu."""
    naik = ease(18.9, 20.6, T)                                                 # cahaya terangkat ke atas kepala
    cemas = ease(9.2, 9.7, T) * (1 - ease(17.6, 18.4, T))
    for n, d in (("ren", -1), ("kaito", 1)):
        o = JB + V(1.72 * d, 2.13, .35)
        yaw = -.92 * d + d * (.62 * denyut(.2, 8.8, T)) * (1 if d < 0 else -.4)
        r = dict(mata=1.05, sedih=.25 * cemas, senyum=.1 + .35 * ease(18.6, 19.6, T), sinar=.9, buka=.04, marah=.15, tunduk=-.30 * denyut(.8, 9.0, T) - .55 * ease(23.0, 24.2, T))

        def v(q, d=d, o=o, yaw=yaw):
            q = q.copy()
            c = q[0:3]
            i, z = (12, 15) if d < 0 else (15, 12)
            h = HB + V(.17 * d, -.05 - .05 * (d > 0) + 1.0 * naik, 0)
            q[i:i + 3] = tangan_ke(q.copy(), o, yaw, 1.05, h, kanan=d > 0)[i:i + 3]
            q[z:z + 3] = lerp(q[z:z + 3], c + V((-.44 if z == 12 else .44), -.05, .22), .6)
            return q
        orang(m, T, n, o, yaw, cuplik("Idle_Loop", T + d), None, r, 0, None, v, sela=1.1)
    o = JB + V(0, 2.14, .02)
    lihat_nib = ease(12.2, 12.9, T) * (1 - ease(19.0, 19.8, T))

    def v(q):
        q = q.copy()
        for i, d, k in ((12, -1, False), (15, 1, True)):
            q[i:i + 3] = tangan_ke(q.copy(), o, 0.0, 1.05, HB + V(.12 * d, .02 + 1.0 * naik, -.05), kanan=k)[i:i + 3]
        q[18:21] = unit(V(.2, 1, .1))
        return q
    orang(m, T, "lin", o, .42 * lihat_nib, cuplik("Idle_Loop", T), None, dict(mata=1.0, senyum=.05 + .4 * ease(15.8, 16.6, T), sedih=.55 * cemas * (1 - ease(15.4, 16.2, T)), buka=.95 * bicara(T) if 9.2 < T < 12.2 or 15.9 < T < 17.8 else .04, tunduk=.16 * lihat_nib + .12 * denyut(9.0, 10.6, T) - .5 * ease(23.0, 24.2, T), sinar=.8), 0, None, v, sela=1.1)


def nib15a(m, T):
    """Nib berlari ke jembatan, ragu-ragu, lalu memberikan sepercik miliknya."""
    if T < 10.0:
        return
    k = ease(10.0, 12.3, T)
    x = lerp(9.5, 1.30, k)
    p = JB + V(x, Y_JEMB(x) - .02 if x > 2.4 else lerp(2.13, Y_JEMB(2.4) - .02, max(0, (x - 1.3) / 1.1)), lerp(.9, 1.42, k))
    jalan = 1 - ease(11.7, 12.3, T)
    h = campur(cuplik("Idle_Loop", 1.1 * T), cuplik("Jog_Fwd_Loop", 1.15 * T), jalan)
    beri = ease(17.7, 18.35, T) * (1 - ease(21.6, 22.6, T))
    malu = ease(12.3, 12.8, T) * (1 - ease(15.6, 16.4, T))
    yaw = lerp(-pi / 2, -.95, ease(11.6, 12.4, T)) + .5 * malu * (1 if T < 15 else 1) * .5

    def v(q):
        q = q.copy()
        c = q[0:3]
        q[12:15] = lerp(q[12:15], c + V(-.14, .34, .40), malu)
        q[15:18] = lerp(q[15:18], c + V(.10, .36, .42), malu)
        q[15:18] = lerp(q[15:18], c + V(.10, 1.42, .74), beri)
        return q
    _nib(m, T, p, yaw, h, T, dict(telinga=.75 * malu + .15, sedih=.7 * malu, marah=0, mata=1.15, senyum=-.15 * malu + .5 * ease(16.6, 17.4, T), tunduk=.18 * malu * (1 - ease(14.2, 14.6, T)) - .25 * beri - .5 * ease(23.0, 24.2, T), buka=.95 * bicara(T) if 12.3 < T < 15.8 else .04), v=v)


def titik_nib(T):
    return JB + V(1.06, 4.05, 1.72)


def cahaya15a(m, T):
    naik = ease(18.9, 20.6, T)
    besar = 1 + 1.6 * ease(19.2, 20.4, T) + 2.4 * ease(21.0, 23.6, T)
    c = HB + V(0, .40 + 1.05 * naik + .02 * sin(2.2 * T), 0)
    m.ball(c, .125 * besar * (1 + .10 * sin(7 * T)), PIJAR, 7, n=19, m=13)
    q = np.random.default_rng(180).random((4, 26))
    t = (.28 * T + q[0]) % 1
    a = 6.283 * q[1] + 1.2 * T
    p = c + besar ** .6 * np.stack((.62 * t * np.sin(a), .75 * t * (q[2] - .15), .62 * t * np.cos(a)), 1)
    bara(m, p, .028 * besar ** .5 * np.sin(pi * t) * (.6 + q[3]), 3, False)
    if T > 18.0:                                                               # percik hijau Nib
        k = ease(18.0, 18.6, T)
        u = ease(19.0, 19.75, T)
        g = lerp(titik_nib(T) + V(0, .12 * sin(3 * T), 0), c, u) + V(0, .7 * sin(pi * u), .2 * sin(pi * u))
        if u < 1:
            m.ball(g, .085 * k * (1 + .2 * sin(9 * T)), PIJAR, 5, n=15, m=10)
            w = np.linspace(0, 1, 9)
            bara(m, g + np.stack((.16 * np.sin(6 * w * 6.28 + 4 * T), .16 * np.cos(5 * w * 6.28 + 3 * T), .16 * np.sin(4 * w * 6.28 + 5 * T)), 1), .03 * k, 5, False)
    return c


@lru_cache(None)
def _delapan15():
    """Delapan pasukan di kedua tepi sungai."""
    r = np.random.default_rng(1501).random((8, 1400))
    d = np.where(r[0] < .5, -1, 1)
    x, z = d * (14.8 + 34 * r[1] ** 1.2), -46 + 72 * r[2]
    p = JB + np.stack((x, tanah_jb(x, z), z), 1)
    ok = _bebas_kamera(p, "ayun15_", 0.0, 26.2, 3.2, 1.4, 9.0, 9.0)
    r14 = np.random.default_rng(160).random((5, 60))                           # jangan menembus pohon dan nisan
    for i in range(34):
        e = -1 if i % 2 else 1
        ok &= np.hypot(x - e * (15 + 34 * r14[0, i]), z - (-58 + 92 * r14[1, i])) > 1.6
    ok &= ~((np.abs(z - 4) < 2.6) & (np.abs(x) < 17.5)) & ~((np.abs(z + 3.4) < 1.6) & (np.abs(x) < 16))
    i = np.flatnonzero(ok)
    pilih = []
    for a in i:
        if all((x[a] - x[b]) ** 2 + (z[a] - z[b]) ** 2 > 1.5 ** 2 for b in pilih):
            pilih.append(a)
        if len(pilih) == 330:
            break
    p, x, z = p[pilih], x[pilih], z[pilih]
    j = np.where(x < 0, 0, 4) + np.clip(((z + 46) / 18).astype(int), 0, 3)       # tiap suku satu petak
    j = np.array((0, 2, 4, 7, 1, 3, 6, 5))[j]
    yaw = np.arctan2(-x, 2 - z * .4)
    return p, j, yaw, r[3:, pilih]


def terang15(j, p, T):
    """Detik cahaya di tangan setiap prajurit menyala: menjalar dari jembatan."""
    d = np.hypot(p[:, 0] - JB[0], p[:, 2] - JB[2])
    return ease(0, 1, np.clip((T - 20.05 - .026 * (d - 14) - .05 * j) / .45, 0, 1)) if np.ndim(d) == 0 else (lambda u: u * u * (3 - 2 * u))(np.clip((T - 20.05 - .026 * (d - 14) - .05 * j) / .45, 0, 1))


def delapan15(m, T, c):
    p, j, yaw, r = _delapan15()
    k = terang15(j, p, T)
    angkat = T > 20.2
    for s in range(7):
        i = np.flatnonzero(j == s)
        g = "sorak" if angkat else "diam"
        if s == 5:
            pasukan(m, p[i] + V(0, 2.4, 0) + .4 * np.sin(1.7 * T + p[i, :1]) * V(0, 1, 0), yaw[i], .05, T, "terbang", 5, 1.1, 11.0, 0.0, 2.6)
        else:
            bala7(m, SUKU7[(0, 1, 2, 3, 4, 5, 6)[s]], p[i], yaw[i], g, T, 60 + s, 10.0, 2.6, .55)
    i = np.flatnonzero(j == 7)
    rr = np.stack([r[0], r[1], r[2], r[3], r[4], r[0], r[2]])[:, i]
    _taruh14(m, T * .6, p[i], yaw[i], np.full(len(i), "kepal" if angkat else "kosong", object), (np.arange(len(i))) % 5, rr)
    # cahaya kecil di atas setiap kepala, lalu terbang ke pusat dan naik menjadi pusaran
    t0 = 22.1 + 1.5 * r[0]
    u = np.clip((T - t0) / 1.7, 0, 1)
    e = u ** 1.7
    a = p + V(0, 3.1, 0) + (j == 5)[:, None] * V(0, 2.6, 0) + .12 * np.sin(3 * T + 9 * r[1])[:, None] * V(0, 1, 0)
    n = np.linalg.norm(a - m.eye, axis=1)
    y = (T - t0 - 1.7) * 26 * (1 + .6 * r[2])
    b = 6.28 * r[1] + 2.6 * T
    R = 1.6 + 2.6 * r[3]
    akhir = c + np.stack((R * np.cos(b), 3 + np.maximum(y, 0), R * np.sin(b)), 1)
    q = a + (akhir - a) * e[:, None] + (5 * np.sin(pi * e))[:, None] * V(0, 1, 0)
    q = np.where((u >= 1)[:, None], akhir, q)
    ok = (k > .02) & (np.linalg.norm(q - m.eye, axis=1) > 1.8)
    for s in range(8):
        i = ok & (j == s)
        if i.any():
            bara(m, q[i], np.maximum(.19, .0105 * np.linalg.norm(q[i] - m.eye, axis=1)) * (1 + .4 * u[i]) * k[i], WP[s])
    for i in np.flatnonzero(ok & (u > .02) & (u < 1.0)):                        # ekor cahaya
        e0 = max(0, u[i] - .09) ** 1.7
        w = a[i] + (akhir[i] - a[i]) * e0 + 5 * sin(pi * e0) * V(0, 1, 0)
        if np.linalg.norm(w - m.eye) > 2:
            m.rod(w, q[i], .055, PIJAR, WP[j[i]], 4)
    return p, j, k


def pilar15(m, T, c):
    """Pusaran delapan warna yang naik ke langit."""
    k = ease(23.2, 24.4, T)
    if k < .02:
        return
    H = 95 * ease(23.2, 25.6, T) ** 1.4
    u = np.linspace(0, 1, 60)
    for s in range(8):
        b = 2 * pi * s / 8 + 3.4 * T - 5.0 * u
        R = 1.0 + 3.4 * u ** .7
        q = c + np.stack((R * np.cos(b), 1.0 + H * u, R * np.sin(b)), 1)
        for a_, b_, w in zip(q, q[1:], u):
            if min(np.linalg.norm(a_ - m.eye), np.linalg.norm(b_ - m.eye)) > 2.2:
                m.rod(a_, b_, (.10 + .34 * w) * k, PIJAR, WP[s], 5)


def ayun15_(m, T):
    NAMA_K[0] = "ayun15_"
    k = ease(19.2, 20.6, T)
    langit9(m, T, tuple(HB + V(0, .4 + 1.0 * k, .5)), .065 + .05 * k + .05 * ease(21, 23.5, T), 1.0)
    w, c, r = raja15a(m, T)
    matahari_hitam(m, T, c, r, 1.0, 30)
    tiga15(m, T)
    nib15a(m, T)
    h = cahaya15a(m, T)
    delapan15(m, T, h)
    pilar15(m, T, h)
    q = np.random.default_rng(190).random((5, 60))
    t = (.16 * T * (.7 + .6 * q[0]) + q[1]) % 1
    p = JB + np.stack((26 * (q[2] - .5) + 1.6 * np.sin(3 * t + 9 * q[3]), -1.5 + 12 * q[4] + 9 * t, 10 - 34 * t), 1)
    for i in range(60):
        if np.linalg.norm(p[i] - m.eye) > 2.0:
            s = sin(pi * t[i]) ** .5 * .13
            bola(m, p[i], V(s, .16 * s, .7 * s), CAT, rot(3 * T + i) @ tilt(2.1 * T + i), 0, (MERAH_BARA, 26, 9)[i % 3], 7, 5)
    bara_api(m, T, JB + V(0, 0, -6), 16, 50, 12, .22, 9, 0, .045)
    selubung(m, T, 25.75, 26.4, True, (ARANG, 43, 29, 27))


def _kam_a15():
    return kam13(*[(t, JB + V(*q), *a) for t, q, *a in (
        (0.0, (0, 4.1, .6), 12, 7.6, -.8, 60, 0),
        (.8, (-3, 9.5, -3), 17, 14, -3.2, 72, 0),
        (2.0, (-12, 25, -34), 28, 42, -20, 74, -1),
        (4.6, (-16, 29, -52), 12, 40, -22, 72, 1),
        (6.5, (-17, 32, -58), -4, 42, -22, 76, 2),
        (8.0, (-5, 16, -14), 2, 23, -12, 74, 0),
        (9.3, (0, 4.25, .5), -34, 7.4, -.2, 58, 0),
        (11.2, (.1, 4.25, .5), -20, 6.4, .1, 57, 0),
        (12.6, (.75, 3.75, .9), -6, 6.0, .3, 56, 0),
        (14.8, (.85, 3.65, .9), 14, 5.4, .2, 55, 1),
        (16.6, (.55, 4.0, .7), 36, 6.2, .2, 57, 0),
        (18.4, (.7, 4.2, .9), 14, 5.6, .0, 57, 0),
        (19.7, (.2, 4.7, .6), -14, 7.6, .4, 64, 0),
        (20.9, (0, 5.6, 0), -52, 17, 6.0, 74, -2),
        (22.2, (0, 5.0, -2), -96, 30, 14, 76, -2),
        (23.4, (0, 7.0, -4), -140, 34, 11, 76, 0),
        (24.5, (0, 19, -2), -176, 34, -7, 78, 2),
        (25.5, (0, 44, -2), -200, 32, -24, 80, 0),
        (26.4, (0, 66, -2), -214, 28, -30, 82, 0))], sigma=.42)


SHOTS += (bidik("ayun15_", _kam_a15(), "jemb15", tuple(JB + V(0, 2, 0)), 46, .05),)


@di_efek
def e_ayun15_(T, eye):
    c = HB + V(0, .40 + 1.05 * ease(18.9, 20.6, T), 0)
    k = 1 + 1.3 * ease(19.4, 20.4, T) + 1.6 * ease(21.2, 23.5, T)
    d = X.suar_diam(c, .95 * k, X.EMAS_, .55, 0) + X.suar_diam(c, 1.5 * k, X.EMAS_, .28, 1, .5 * T)
    d += X.cincin_suar(c, T - 19.75, 4, X.HIJAU_, 1.0, .05) + X.cincin_suar(c, T - 20.3, 16, X.EMAS_, 1.4, .03, V(0, 1, 0)) + X.cincin_suar(c, T - 20.5, 48, X.EMAS_, 2.0, .015, V(0, 1, 0))
    d += X.cincin_suar(c, T - 23.3, 18, X.EMAS_, 1.0, .03, V(0, 1, 0))
    return d


# ############################################################ BABAK B: di atas langit, naga delapan pasukan (26.0 - 43.4)
_CS = garis_waktu((25, 0, 88, -14), (33.0, 0, 90, -14), (33.5, 0, 88, -18), (34.5, 0, 60, 34), (35.6, 0, 56, 40), (36.7, 0, 60, 34), (37.4, 0, 60, 33), (39.2, 0, 62, 32), (44, 0, 62, 32))


def KB(t, *a, **k):
    return (t, KRL(*a, **k))


_kk = ((-.30, -.05, -.10), (.30, .12, -.35))
KB15 = Sikap13(
    KB(25.5, (0, 1.24, 0), -.04, 0, L_(-25, 84, -8), L_(25, 84, -8), kaki=_kk),
    KB(27.6, (0, 1.22, 0), .04, 0, L_(-25, 82, -6), L_(25, 82, -6), kaki=_kk),
    KB(28.5, (0, 1.22, 0), -.04, .35, L_(-28, 78, -8), L_(56, 62, -26), kaki=_kk),
    KB(29.25, (0, 1.16, 0), .30, -.40, L_(-30, 70, -10), L_(-16, 26, 34), kaki=_kk),    # sapuan pertama
    KB(29.9, (0, 1.18, 0), .20, -.30, L_(-34, 60, -14), L_(-26, 18, 24), kaki=_kk),
    KB(30.8, (0, 1.22, 0), -.02, -.35, L_(-56, 54, -30), L_(28, 34, 0), kaki=_kk),
    KB(31.55, (0, 1.16, 0), .24, .40, L_(18, 24, 36), L_(38, 40, -14), kaki=_kk),       # tinju kiri
    KB(32.15, (0, 1.18, 0), -.06, .30, L_(-10, 26, 20), L_(34, 52, 2), .12, kaki=_kk),   # naga menggigit pundaknya
    KB(32.9, (0, 1.20, 0), -.14, 0, L_(-30, 66, -22), L_(30, 68, -22), kaki=_kk),
    KB(33.5, (0, 1.24, 0), -.12, 0, L_(-24, 84, -34), L_(24, 84, -34), kaki=_kk),
    KB(34.5, (0, 1.14, 0), .34, 0, L_(-18, 56, 16), L_(18, 56, 16), kaki=_kk),          # matahari dilemparkan
    KB(35.6, (0, 1.10, 0), .40, .06, L_(-18, 54, 20), L_(18, 54, 20), kaki=_kk),
    KB(36.8, (0, 1.12, 0), .36, -.06, L_(-18, 58, 14), L_(18, 58, 14), kaki=_kk),
    KB(37.45, (0, 1.14, 0), .26, 0, L_(-20, 58, 8), L_(20, 58, 8), kaki=_kk),
    KB(38.0, (0, 1.20, 0), -.16, .12, L_(-50, 52, -30), L_(50, 56, -30), kaki=_kk),
    KB(39.1, (0, 1.20, 0), -.26, -.10, L_(-54, 40, -38), L_(54, 44, -38), kaki=_kk),
    KB(40.4, (0, 1.12, 0), .20, 0, L_(-14, 58, -4), L_(14, 58, -4), kaki=_kk),          # memegangi kepalanya
    KB(41.5, (0, 1.10, 0), .30, 0, L_(-16, 54, -2), L_(16, 54, -2), kaki=_kk),
    KB(42.2, (0, 1.18, 0), .06, 0, L_(-48, 34, 6), L_(48, 34, 6), kaki=_kk),             # "Enough!"
    KB(42.9, (0, 1.16, 0), .16, 0, L_(-50, 36, 8), L_(50, 36, 8), kaki=_kk),
    KB(43.6, (0, 1.10, 0), .50, 0, L_(-20, 22, 44), L_(20, 22, 44), kaki=_kk),
)
NG = Naga([(24.6, 46, -120, 40), (25.8, 40, -78, 52), (27.0, 34, -30, 60), (27.9, 6, 8, 62), (28.6, -26, 26, 40), (29.25, -44, 40, 8), (29.9, -36, 30, -34), (30.6, 0, 18, -60), (31.2, 42, 24, -34), (31.7, 46, 48, 0), (32.15, 24, 44, 12), (32.7, -8, 62, 34), (33.3, -40, 50, 50), (34.0, -34, 10, 74), (34.7, -10, -8, 90),
           (35.4, 0, 4, 84), (36.2, 0, 14, 74), (36.9, 0, 26, 64), (37.4, 0, 58, 36), (37.8, 4, 92, 6), (38.4, 24, 116, -34), (39.2, 58, 96, -50), (40.0, 64, 60, -20), (40.8, 40, 34, 34), (41.6, 4, 24, 56), (42.4, -26, 18, 52), (43.2, -34, 8, 60), (44.0, -30, -8, 74)], 4, 2.7, 33.0)


def raja15b(m, T):
    y = 1.2 * sin(1.1 * T)
    return raja_(m, .55 * T, LG + V(0, -36 + y, -20 + 30 * ease(42.9, 43.6, T)), 0, napas(KB15(T), .7 * T, .35), 0, dict(kibar=.75, mata=1.2 + .3 * denyut(41.8, 43.6, T), marah=.9, potong=1, genggam=.12 + .8 * denyut(31.0, 32.0, T), tunduk=.10 + .20 * denyut(26, 37.6, T) + .30 * denyut(39.6, 42.0, T),
                  toleh=-.30 * denyut(28.2, 30.2, T) + .35 * denyut(30.6, 32.0, T) + .35 * denyut(31.9, 32.9, T), buka=max(.95 * bicara(T) if 41.9 < T < 43.2 else 0, .8 * denyut(31.95, 33.0, T), .7 * denyut(33.6, 37.4, T), .9 * denyut(37.5, 39.8, T))), S13)


def _acung15(q, b, d):
    """Pedang terjulur ke depan, tidak pernah melintasi kepala kawan di sebelahnya."""
    q = q.copy()
    c = q[0:3]
    q[15:18] = c + V(.62, .42 + .55 * b, .55)
    q[18:21] = unit(V(.12, .62 - .35 * b, .80))
    return q


def penunggang15(m, T, p, t, f=1.75):
    """Ren dan Kaito berdiri di kepala naga, ikut miring bersamanya."""
    x = unit(np.cross(V(0, 1, 0) + .0001 * V(1, 0, 0), t))
    y = np.cross(t, x)
    R = np.column_stack((x, y, t))
    if y[1] < 0:
        R = np.column_stack((-x, -y, t))
    b = ease(28.2, 28.7, T) * (1 - ease(29.2, 29.7, T)) + ease(31.5, 31.9, T) * (1 - ease(32.4, 32.9, T)) + ease(36.6, 37.1, T) * (1 - ease(38.0, 38.6, T))
    for n, d in (("ren", -1), ("kaito", 1)):
        c = p + 2.7 * (R @ V(.56 * d, .88, .10))
        if np.linalg.norm(c + 2 * R[:, 1] - m.eye) < 3.0:
            continue
        h = campur(cuplik("Sword_Idle", T + d), cuplik("Sword_Regular_A" if d < 0 else "Sword_Regular_B", .42 + .08 * sin(2 * T)), .40 * b)
        n0 = len(m.v)
        eye = m.eye
        m.eye = R.T @ (eye - c) + V(0, 0, 0)
        orang(m, T, n, V(0, 0, 0), 0.0, h, None, dict(mata=1.15, marah=.95, sinar=1.0, senyum=-.2), 1.4, f, lambda q: _acung15(q, b, d), sela=0)
        m.eye = eye
        for i in range(n0, len(m.v)):
            z = m.v[i] = np.array(m.v[i], "f4")
            z[:, :3] = z[:, :3] @ R.T + c
            z[:, 3:6] = z[:, 3:6] @ R.T


def semburan8(m, T, a, b, k, s=1.0):
    """Napas naga: delapan pita warna berpilin mengelilingi inti putih."""
    if k < .03:
        return
    D = b - a
    L = np.linalg.norm(D)
    D = D / L
    x = unit(np.cross(D, V(0, 1, .02)))
    y = np.cross(x, D)
    e = a + D * L * min(1, 1.25 * k)
    m.rod(a, e, 1.25 * s * k, PIJAR, 7, 15)
    u = np.linspace(0, 1, 22)
    for w in range(8):
        q = 2 * pi * w / 8 + 9 * u - 9 * T
        R = s * k * (1.5 + 1.1 * u + .3 * np.sin(12 * u - 14 * T + w))
        p = a + (u * L * min(1, 1.25 * k))[:, None] * D + (R * np.cos(q))[:, None] * x + (R * np.sin(q))[:, None] * y
        for i, j in zip(p, p[1:]):
            m.rod(i, j, .55 * s * k, PIJAR, WP[w], 6)


def retak_matahari(m, T, c, r, u):
    """Retakan cahaya menjalar di matahari hitam."""
    if u < .02:
        return
    q = np.random.default_rng(1520).random((16, 7, 2)) - .5
    f = unit(m.eye - c)
    x = unit(np.cross(f, V(0, 1, .01)))
    y = np.cross(x, f)
    for i in range(16):
        a, R = 2 * pi * i / 16, .12
        w = lambda R, a: c + r * 1.012 * (f * np.sqrt(max(0, 1 - R * R)) + R * (x * cos(a) + y * sin(a)))
        p = w(R, a)
        for j in range(7):
            if R > u:
                break
            R1, a = min(.985, R + .15), a + .7 * q[i, j, 0]
            e = w(R1, a)
            m.rod(p, e, r * .020 * (1.3 - R1) * (1 + .6 * u), PIJAR, 7 if (i + j) % 3 else 3, 5)
            p, R = e, R1


def bintang_pulang(m, T, c):
    """Semua bintang terlepas dan pulang ke tempatnya."""
    p, r = _bintang14()
    t0 = 38.85 + .9 * r[3]
    u = np.clip((T - t0) / 1.9, 0, 1)
    e = 1 - (1 - u) ** 2.6
    d = p - c
    s = np.cross(d, V(0, 1, 0))
    s /= np.maximum(np.linalg.norm(s, axis=1, keepdims=True), 1e-6)
    f = lambda e: c + d * e[:, None] + s * (22 * np.sin(pi * e))[:, None]
    q = f(e)
    ok = (u > 0) & (np.linalg.norm(q - m.eye, axis=1) > 7)
    z = (.42 + .75 * r[4]) * (1 + .25 * np.sin(4 * T + 9 * r[2])) * np.minimum(1, 6 * u)
    for w, i0 in ((7, r[4] < .66), (4, (r[4] >= .66) & (r[4] < .83)), (3, r[4] >= .83)):
        i = ok & i0
        if i.any():
            bara(m, q[i], z[i], w, False)
    a = f(np.maximum(0, 1 - (1 - np.maximum(0, u - .07)) ** 2.6))
    for i in np.flatnonzero(ok & (u < .93)):
        if np.linalg.norm(a[i] - m.eye) > 7:
            m.rod(a[i], q[i], (.20 + .16 * r[4, i]) * (1 - u[i]) ** .3, PIJAR, 7 if r[4, i] < .66 else 4, 4)


def ayun15b_(m, T):
    NAMA_K[0] = "ayun15b_"
    c = LG + _CS(T)
    g = 1 - ease(38.9, 41.2, T)
    m.uniforms["glint"], m.uniforms["flash"], m.uniforms["burst"], m.uniforms["tm"] = float(g), .05 + .05 * denyut(34.2, 38.9, T) + .10 * denyut(38.7, 40.2, T), tuple(map(float, c)), T
    kubah(m, 13)
    w = raja15b(m, T)
    sayap13(m, T, w, 1.0 - .5 * ease(38.8, 40, T))
    r = 20.5 - 3 * ease(33.4, 34.4, T) - 3.0 * ease(36.6, 38.4, T) + .5 * sin(9 * T) * ease(37.4, 38, T)
    if T < 38.9:
        matahari_hitam(m, T, c, r * (1 + .10 * ease(38.5, 38.9, T)), 1.0 - .5 * ease(37.4, 38.6, T))
        retak_matahari(m, T, c, r, ease(37.3, 38.8, T))
    else:                                                                      # pecahan kulit matahari
        q = np.random.default_rng(1521).random((6, 60))
        t = T - 38.9
        for i in range(60):
            d = unit(q[:3, i] - .5)
            p = c + d * (14 + 46 * (1 - exp(-1.6 * t)) * (.6 + q[3, i])) - V(0, 5 * t * t, 0)
            z = (1.4 + 2.6 * q[4, i]) * max(0, 1 - t / 2.6)
            if z > .05 and np.linalg.norm(p - m.eye) > 5:
                bola(m, p, V(z, .35 * z, .8 * z), HITAM, rot(6 * q[5, i] + 3 * t) @ tilt(4 * t + i), 0, 0, 8, 5)
                bola(m, p + .05 * z * d, V(1.10 * z, .30 * z, .9 * z), PIJAR, rot(6 * q[5, i] + 3 * t) @ tilt(4 * t + i), 0, 1, 8, 5)
        bintang_pulang(m, T, c)
    p, t = NG.gambar(m, T, LG, .30 + .60 * (ease(31.6, 32.0, T) * (1 - ease(32.2, 32.5, T)) + ease(34.3, 34.9, T) * (1 - ease(37.3, 37.7, T))) + .10 * sin(2 * T), .8)
    penunggang15(m, T, p, t)
    k = ease(34.5, 35.2, T) * (1 - ease(37.0, 37.35, T))
    if k > .03:
        a = p + 7.6 * t
        semburan8(m, T, a, c - (r + 1.0) * unit(c - a), k, 1.0 + .15 * sin(8 * T))
    q = np.random.default_rng(1522).random((4, 70))                            # serbuk delapan warna di belakang naga
    D = float(np.interp(T, NG.w, NG.d))
    z = NG.titik(D - NG.L * q[0]) + LG + 7 * (q[1:].T - .5)
    ok = np.linalg.norm(z - m.eye, axis=1) > 4
    pelangi(m, T, z[ok], .30 * (.5 + q[1][ok]))
    selubung(m, T, 26.0, 26.7, False, (ARANG, 43, 29, 27))
    selubung(m, T, 42.95, 43.4, True, (HITAM_, ARANG, 18, 43))


def _kam_b15():
    N = lambda T: NG.kepala(T)
    n = lambda T, a=1.0, y=0: tuple(a * N(T) + (1 - a) * V(0, 40, -16) + V(0, y, 0))
    return kam13(*[(t, LG + V(*q), *a) for t, q, *a in (
        (26.0, (20, -20, 30), 40, 60, -4, 76, 0),
        (27.0, n(27.0, .75), 34, 62, 2, 76, 2),
        (28.0, n(28.0, .55), 14, 74, 0, 76, 0),
        (28.9, n(28.9, .45), -14, 84, -6, 76, -4),
        (29.7, n(29.7, .4), -40, 88, 4, 76, 0),
        (30.6, (0, 30, -20), -30, 92, 14, 76, 3),
        (31.4, (12, 36, -8), 0, 78, 2, 76, 3),
        (32.2, (12, 40, 4), 22, 60, -4, 74, -4),
        (33.0, n(33.0, .9), 40, 44, -4, 74, 0),
        (33.7, n(33.7, 1, 4), 58, 25, 3, 70, 3),
        (34.4, n(34.4, 1, 8), 84, 32, -4, 74, 0),
        (35.2, (0, 27, 64), 96, 74, -6, 76, -2),
        (36.1, n(36.1, 1, 6), 112, 30, -5, 74, 0),
        (36.9, n(36.9, .9, 8), 122, 40, -8, 76, 2),
        (37.6, (0, 62, 32), 92, 72, -10, 78, 4),
        (38.6, (0, 60, 28), 60, 88, -14, 78, 0),
        (39.6, (0, 58, 14), 34, 116, -8, 80, -2),
        (40.8, (0, 50, 0), 12, 106, 2, 78, 0),
        (41.8, (0, 40, -10), 2, 70, -4, 76, 0),
        (42.6, (0, 40, -8), -8, 52, -6, 76, 2),
        (43.4, (0, 36, 0), -10, 46, -6, 78, 0))], sigma=.42)


SHOTS += (bidik("ayun15b_", _kam_b15(), "bintang15", tuple(LG + V(0, 20, -20)), 80, .05),)


@di_efek
def e_ayun15b_(T, eye):
    c = LG + _CS(T)
    d = []
    q = LG + V(-20, 28, 30)
    d += X.cincin_suar(q, T - 29.2, 26, MERAH_X, .7, .04)
    q = LG + V(10, 30, 34)
    d += X.cincin_suar(q, T - 31.5, 24, MERAH_X, .7, .04)
    q = LG + V(20, 46, 8)
    d += X.pukulan(q, T - 32.12, 14, X.EMAS_, None, 50, benih=3, kilat=.8) + X.cincin_suar(q, T - 32.15, 34, X.EMAS_, .8, .04)
    if 35.0 < T < 37.4:
        e = c + V(0, -14, 12)
        d += X.suar_diam(e, 15 + 2 * sin(11 * T), X.EMAS_, .7, 1, 2 * T) + X.suar_diam(e, 11, X.UNGU_, .5, 0)
    d += X.pukulan(c, T - 37.38, 26, X.EMAS_, None, 70, benih=5, kilat=.8) + X.cincin_suar(c, T - 37.4, 60, X.EMAS_, .9, .04)
    t = T - 38.88
    d += X.pukulan(c, t, 44, X.EMAS_, None, 90, benih=9, kilat=.8) + X.cincin_suar(c, t, 90, X.EMAS_, 1.3, .035) + X.cincin_suar(c, t - .12, 130, X.ES_, 1.5, .025) + X.cincin_suar(c, t - .25, 170, X.UNGU_, 1.6, .02)
    q = LG + V(0, 34, -10)
    d += X.cincin_suar(q, T - 42.15, 50, MERAH_X, .9, .04) + X.cincin_suar(q, T - 42.35, 70, X.UNGU_, .9, .03)
    return d


# ############################################################ BABAK C: tiga dunia lewat pintu hitam (43.4 - 60.7)
def jatuh_(k):
    return (0, k, 0)


def KP(t, *a, **k):
    return (t, KS(V(0, 0, 0), *a, **k))


# ------------------------------------------------------------ C1: kota emas dwarf
OC1 = garis_waktu((43.3, 0, 5.0, -66), (43.9, 0, .6, -54), (44.3, 0, 0, -45), (46.4, 0, 0, -8), (46.9, 0, 0, -4.5), (47.35, 0, 0, -4.0), (47.75, 0, 2.6, -13), (48.3, 0, 3.2, -29), (48.8, 0, 2.6, -44), (49.4, 0, 1, -58))
_kl = ((-.42, 0, .10), (.42, 0, -.50))
KC1 = Sikap13(
    KP(43.2, (0, 1.0, 0), .55, 0, (-3.0, 2.4, 6.6), (3.0, 2.4, 6.6), kaki=((-.42, .1, -.5), (.42, .3, -.9))),
    KP(44.3, (0, .92, 0), .62, 0, (-2.7, 2.0, 6.9), (2.7, 2.0, 6.9), kaki=_kl),
    KP(46.4, (0, .92, 0), .62, .05, (-2.7, 2.0, 6.9), (2.7, 2.0, 6.9), kaki=_kl),
    KP(46.85, (0, 1.05, 0), .20, 0, (-4.6, 6.4, 3.8), (4.6, 6.4, 3.8), kaki=_kl),
    KP(47.25, (0, 1.05, 0), .10, 0, (-4.6, 9.0, 3.2), (4.6, 9.0, 3.2), kaki=_kl),        # menahan pukulan
    KP(47.5, (0, 1.0, 0), -.45, .2, (-5.4, 9.8, 2.4), (5.4, 9.6, 2.4), kaki=((-.42, .15, .6), (.42, .2, .5))),
    KP(48.3, (0, .95, 0), -.85, .3, (-5.6, 6.8, 3.4), (5.4, 7.6, 3.0), kaki=((-.42, .7, 1.0), (.42, .8, 1.1))),
    KP(49.4, (0, .95, 0), -.95, .3, (-5.6, 6.8, 3.4), (5.4, 7.6, 3.0), kaki=((-.42, .8, 1.0), (.42, .9, 1.1))),
)
PC1, PC1b = V(0, 6.6, -70), V(0, 6.2, -50)                                      # pintu masuk dan pintu keluar di kota


def seret15(d, T):
    """Ren dan Kaito didorong mundur oleh kedua kepalan raja, lalu melompat ke samping dan menyusul."""
    if T < 46.55:
        o = OC1(T)
        p = V(2.7 * d, 0, o[2] + 8.6)
        p[1] = max(0, 4.4 * (1 - ease(43.5, 44.15, T)))
        return KT + p, pi
    a = V(2.7 * d, 0, OC1(46.55)[2] + 8.6)
    b = V(6.4 * d, 0, 1.6)
    u = np.clip((T - 46.55) / .65, 0, 1)
    p = lerp(a, b, ease(0, 1, u)) + V(0, 2.3 * sin(pi * u), 0)
    if T > 47.75:
        t = T - 47.75
        z = 1.6 - 9 * t - 14 * t * t
        q = V(lerp(6.4, 1.5, ease(0, 1.1, t)) * d, 0, max(z, -52))
        q[1] = 5.4 * ease(-34, -47, q[2]) if z > -52 else 5.4
        p = q
    return KT + p, pi


def klip_c1(d, T):
    return rantai(T, (43, "Sword_Block", .35), (46.5, "NinjaJump_Idle_Loop", 1), (47.2, "Sword_Idle", 1), (47.72, "Sprint_Loop", 1.15), (48.75, "NinjaJump_Idle_Loop", 1))


G_DIAM = _ubah("siaga", pinggul=(0, 1.12, 0), condong=(.10, 0), kiri=(-1.15, 1.45, .55), kanan=(1.15, 1.45, .55))
G_ANCANG = _ubah("siaga", pinggul=(0, 1.08, -.1), condong=(-.05, 0), kiri=(-.8, 1.75, .8), kanan=(1.30, 1.75, -.55))
G_PUKUL = _ubah("siaga", pinggul=(0, 1.05, .35), condong=(.38, 0), kiri=(-1.2, 1.35, -.1), kanan=(.30, 2.05, 1.65))


def raksasa15(m, T):
    """Emas kaum dwarf bangkit lagi, kali ini memihak mereka."""
    b = ease(45.0, 46.75, T)
    if b <= .02:
        return
    v = np.asarray(kw(T, (45, *G_DIAM), (46.7, *G_DIAM), (47.0, *G_ANCANG), (47.32, *G_PUKUL), (47.8, *G_PUKUL), (48.5, *G_DIAM)))
    o = KT + V(0, 0, 9.5 - 3.4 * ease(46.9, 47.32, T))
    raksasa_koin(m, T, o, pi, v, 4.1, b if b < 1 else 1.0, None, None, lambda q: o + np.stack((22 * (q[0] - .5), .2 + 0 * q[0], 22 * (q[1] - .5)), 1), marah=1.0, buka=.5 * denyut(46.8, 48.0, T), silau=1.0)


def bruna15(m, T):
    a = ease(45.7, 46.15, T) * (1 - ease(46.38, 46.55, T))
    h = ease(46.38, 46.56, T) * (1 - ease(47.4, 48.0, T))
    p = KT + V(-1.0, 0, 5.4) + V(-4.6 * ease(46.75, 47.15, T), 0, 0)
    if np.linalg.norm(p + V(0, 1.2, 0) - m.eye) < 1.6:
        return

    def v(q):
        q = q.copy()
        c = q[0:3]
        for i, d in ((12, -1), (15, 1)):
            q[i:i + 3] = lerp(q[i:i + 3], c + V(.42 * d, 1.62, .10), a)
            q[i:i + 3] = lerp(q[i:i + 3], c + V(.34 * d, .02, .86), h)
        q[0:3] -= V(0, .22 * h, 0)
        q[18:21] = unit(lerp(lerp(q[18:21], V(.1, 1, -.3), a), V(.05, -.35, 1), h))
        return q
    orang(m, T, "bruna", p, pi, cuplik("Sword_Idle", T), None, dict(marah=.9, mata=1.1, bumi=ease(45.6, 46.2, T), buka=.6 * denyut(46.2, 47.0, T)), 1.0, None, v, sela=0)


@lru_cache(None)
def _dwarf15():
    r = np.random.default_rng(1530).random((4, 700))
    d = np.where(r[0] < .5, -1, 1)
    p = KT + np.stack((d * (5.4 + 3.6 * r[1]), 0 * r[0], -62 + 88 * r[2]), 1)
    ok = _bebas_kamera(p, "ayun15c_", 43.4, 49.2, 2.4, .2, 5.0, 5.0)
    pil = []
    for a in np.flatnonzero(ok):
        if all(np.hypot(*(p[a] - p[b])[[0, 2]]) > 1.25 for b in pil) and not (abs(p[a][0] - KT[0]) < 8.4 and -3 < p[a][2] - KT[2] < 12):
            pil.append(a)
        if len(pil) == 110:
            break
    return p[pil], np.where(p[pil, 0] < KT[0], pi / 2, -pi / 2)


def ayun15c_(m, T):
    NAMA_K[0] = "ayun15c_"
    suasana(m, T, tuple(KT + OC1(T) + V(0, 6, 3)), .05 + .10 * denyut(46.9, 48, T), 0.0)
    pintu_langit(m, T, KT + PC1, 9.0 * (1 - ease(44.4, 45.2, T)))
    pintu_langit(m, T, KT + PC1b, 9.5 * ease(47.35, 47.9, T))
    o = KT + OC1(T)
    if OC1(T)[2] > -56 or T < 45:
        raja15(m, T, o, 0, KC1(T), dict(kibar=.9, genggam=.9 if T < 46.6 else .3, buka=.6 * denyut(43.6, 46.6, T) + .9 * denyut(47.3, 48.8, T), tunduk=.12))
    if T < 48.95:
        dua15(m, T, seret15, klip_c1, r=(dict(buka=.5 * denyut(43.8, 46.6, T)), dict(buka=.4 * denyut(43.8, 46.6, T))), sela=1.0)
    raksasa15(m, T)
    bruna15(m, T)
    p, yaw = _dwarf15()
    bala(m, "dwarf", p, yaw, "sorak" if T > 45.4 else "siaga", T * .6, 71, None, 9.0, 1.8, 1.0, True)
    debu_emas(m, T, KT + V(0, 2, OC1(T)[2] + 4), 12, 60, 9, 6, .12, .05)
    if 44.0 < T < 46.6:                                                        # percik dari kaki yang terseret
        for d in (-1, 1):
            a = seret15(d, T)[0]
            q = np.random.default_rng(int(d + 5)).random((4, 26))
            t = (3.1 * T + q[0]) % 1
            z = a + np.stack((.9 * (q[1] - .5), .1 + 1.8 * q[2] * t * (1.3 - t), -4.4 * t), 1)
            bara(m, z, .085 * (1 - t), 0 if d < 0 else 4, False)
    k = ease(48.75, 49.25, T)
    if k > 0:
        pass


def _kam_c15():
    return kam13(*[(t, KT + V(*q), *a) for t, q, *a in (
        (43.4, (0, 4.5, -52), 18, 13, 1.0, 76, 3),
        (44.3, (0, 3.6, -40), 34, 13.5, 1.2, 74, 0),
        (45.4, (0, 3.6, -21), 34, 12.6, 1.4, 74, -2),
        (46.2, (0, 4.2, -6), 41, 11.4, .6, 76, 0),
        (46.75, (0, 5.6, 0), 82, 12.2, -1.6, 78, 2),
        (47.45, (0, 6.5, 0), 86, 12.7, -2.4, 78, 4),
        (48.05, (0, 5.6, -15), 26, 15.0, -.6, 76, 0),
        (48.55, (0, 5.9, -37), 8, 14, .1, 74, 0),
        (49.0, (0, 6.2, -52), 0, 10, .1, 72, 0),
        (49.4, (0, 6.2, -62), 0, 5, .0, 72, 0))], sigma=.30)


SHOTS += (bidik("ayun15c_", _kam_c15(), "kota8", tuple(KT + V(0, 0, -14)), 46, .05),)


@di_efek
def e_ayun15c_(T, eye):
    d = []
    c = KT + V(-1.0, .3, 4.2)
    t = T - 46.55
    d += X.pukulan(c, t, 3.4, X.EMAS_, None, 30, benih=2, kilat=.5) + X.tanah_retak(c - V(0, .2, 0), t, X.EMAS_, 6.5, 2.2) + X.cincin_suar(c, t, 12, X.EMAS_, .8, .05, V(0, 1, 0))
    c = KT + V(0, 10.4, 1.4)
    t = T - 47.34
    d += X.pukulan(c, t, 8.5, X.EMAS_, None, 60, benih=4, kilat=.8) + X.cincin_suar(c, t, 22, X.EMAS_, .7, .05) + X.debu_(KT + V(0, .4, 0), t, 3.2, T, 5)
    for i in range(6):
        d += X.debu_(KT + V(3 * (-1) ** i, .3, -38 + 6 * i), T - 44.4 - .33 * i, 1.7, T, 10 + i)
    return d


# ------------------------------------------------------------ C2: hutan elf
OC2 = garis_waktu((49.0, 0, 9.5, -27), (49.5, 0, 5.6, -17), (49.95, 0, 0, -9), (50.4, 0, 0, -6.5), (52.0, 0, 0, -6.0), (53.72, 0, 0, -6.4), (54.1, 0, 2.4, -14), (54.7, 0, 4.2, -27), (55.0, 0, 4.4, -34))
KC2 = Sikap13(
    KP(49.0, (0, .95, 0), -.95, .3, (-5.6, 6.8, 3.4), (5.4, 7.6, 3.0), kaki=((-.42, .8, 1.0), (.42, .9, 1.1))),
    KP(49.95, (0, .70, 0), .45, 0, (-3.4, .6, 5.0), (4.6, 6.0, 1.4), kaki=((-.42, 0, .5), (.42, 0, -.7))),          # mendarat berlutut
    KP(50.6, (0, 1.05, 0), .14, .2, (-5.2, 6.0, 3.0), (5.2, 7.0, 3.0)),
    KP(51.05, (0, 1.02, 0), .20, -.5, (-5.0, 5.0, 2.0), (-1.6, 8.6, 5.6)),                                         # menepis panah pertama
    KP(51.45, (0, 1.05, 0), .10, .5, (-5.0, 6.0, 2.0), (6.0, 7.6, 1.6)),
    KP(52.1, (0, 1.0, 0), .24, 0, (-3.0, 8.6, 4.6), (3.0, 8.8, 4.6)),                                              # melindungi wajah
    KP(52.8, (0, .86, 0), .42, .15, (-2.6, 7.6, 5.0), (2.8, 8.0, 5.0)),
    KP(53.5, (0, .78, 0), .46, -.1, (-3.4, 5.6, 4.6), (3.4, 5.8, 4.6)),
    KP(53.80, (0, .95, 0), -.35, 0, (-6.0, 7.0, 1.2), (6.0, 7.2, 1.2), kaki=((-.42, .2, .6), (.42, .2, .5))),
    KP(54.4, (0, .95, 0), -.90, .2, (-5.6, 7.4, 3.0), (5.6, 7.6, 3.0), kaki=((-.42, .8, 1.0), (.42, .9, 1.1))),
    KP(55.0, (0, .95, 0), -.95, .2, (-5.6, 7.4, 3.0), (5.6, 7.6, 3.0), kaki=((-.42, .8, 1.0), (.42, .9, 1.1))),
)
PC2, PC2b = V(0, 11.0, -29), V(0, 7.4, -27)


@lru_cache(None)
def _elf15():
    r = np.random.default_rng(1540).random((3, 500))
    a, R = -2.5 + 5.0 * r[0], 13.5 + 8.5 * r[1]
    p = HX + np.stack((R * np.sin(a), 0 * a, R * np.cos(a)), 1)
    ok = _bebas_kamera(p, "ayun15d_", 49.3, 54.9, 2.4, 1.0, 5.0, 9.0)
    ok &= np.min(np.linalg.norm(p[:, None] - HX - POHON7[0][None], axis=2), axis=1) > 4.6
    pil = []
    for b in np.flatnonzero(ok):
        if all(np.hypot(*(p[b] - p[c])[[0, 2]]) > 1.7 for c in pil):
            pil.append(b)
        if len(pil) == 64:
            break
    p = p[pil]
    return p, np.arctan2(HX[0] - p[:, 0], HX[2] - 6 - p[:, 2]), r[2][pil]


SR2 = V(-6.2, 0, 5.4)


def panah15(m, T):
    """Dua tembakan serentak: yang pertama ditepis, yang kedua tidak habis-habis."""
    p, yaw, r = _elf15()
    q = np.random.default_rng(1541).random((4, 150))
    for i in range(110):
        satu = i < 34
        t0 = 50.55 + .16 * q[0, i] if satu else 51.75 + 1.9 * (i - 34) / 76 + .1 * q[0, i]
        L = .42
        u = (T - t0) / L
        if not 0 < u < (1.0 if satu else 1.0 + (54.35 - t0) / L):
            continue
        a = p[i % len(p)] + V(0, 1.7, 0)
        b = HX + V((1.5 + 2.0 * q[3, i]) * (1 if q[1, i] > .5 else -1), 5.0 + 5.6 * q[2, i], -4.0 + 1.0 * q[1, i])
        f = lambda w: lerp(a, b, w) + V(0, 2.2 * 4 * w * (1 - w), 0)
        w = min(u, 1.0)
        z = f(w)
        lepas = max(0.0, T - 53.72)
        if lepas > 0:                                                          # terpental saat raja tertebas
            z = z + (b - HX - V(0, 6, -9)) * 1.5 * lepas - V(0, 7 * lepas ** 2, 0)
        if np.linalg.norm(z - m.eye) > 1.8:
            D = f(w) - f(w - .02)
            panah_(m, z, D, T, 1.7, 1.25 * (1 - lepas / .7))
            if u < 1:
                e = unit(D)
                m.rod(z - 3.4 * e, z - 1.6 * e, .045, PIJAR, 5, 4)
            elif u < 1.5:
                m.ball(z, .20 * (1.5 - u), PIJAR, 5, n=9, m=7)


def akar15(m, T):
    """Akar-akar hutan melilit kakinya."""
    for i in range(9):
        k = ease(51.5 + .10 * i, 52.3 + .10 * i, T) * (1 - ease(53.72, 53.95, T))
        if k < .03:
            continue
        a = 2 * pi * i / 9 + .3
        s = 1 if i % 2 else -1
        kaki = V(1.7 * s, 0, -5.4 + (.5 if i % 3 else -.6))
        p0 = V(7.5 * sin(a), -.4, -6 + 7.5 * cos(a))
        n = 16
        w = np.linspace(0, k, n)
        q = []
        for u in w:
            if u < .45:
                e = u / .45
                q.append(lerp(p0, kaki + V(1.0 * sin(a), .3, 1.0 * cos(a)), e) + V(0, 1.6 * sin(pi * e), 0))
            else:
                e = (u - .45) / .55
                b = a + 5.5 * e
                q.append(kaki + V(1.05 * sin(b), .3 + (2.6 + .35 * i) * e, 1.05 * cos(b)))
        for j, (x, y) in enumerate(zip(q, q[1:])):
            R = .30 * (1 - .7 * j / n)
            m.rod(HX + x, HX + y, R, CAT, (COKELAT, KHEKI)[i % 2], 7)
            m.rod(HX + x, HX + y, R + .05, 3, 0, 7)
            if j % 5 == 3:
                bola(m, HX + y + V(0, .25, 0), V(.30, .10, .20), CAT, rot(j + i), .02, HIJAU, 7, 5)


def kejar_c2(d, T):
    """Mendarat dari pintu, berlari memutar, lalu menebas menyilang di dada raja."""
    if T < 50.6:
        u = np.clip((T - 49.75) / .7, 0, 1)
        p = lerp(V(1.6 * d, 11, -33), V(7.6 * d, 0, 2.5), u) + V(0, 3.0 * sin(pi * u), 0)
        return HX + p, lerp(0.0, pi + .62 * d, ease(.45, 1, u))
    if T < 53.25:
        return HX + V(7.6 * d, 0, 2.5), pi + .62 * d
    u = np.clip((T - 53.25) / .47, 0, 1)
    v = np.clip((T - 53.72) / .55, 0, 1)
    a, b, c = V(7.6 * d, 0, 2.5), V(1.3 * d, 5.4, -1.6), V(-4.6 * d, 0, -3.5)
    p = lerp(a, b, u) + V(0, 1.8 * sin(pi * u), 0) if v <= 0 else lerp(b, c, v) + V(0, 1.5 * sin(pi * v), 0)
    if T > 54.27:
        t = T - 54.27
        p = lerp(c, V(1.4 * d, 5.0, -24), ease(0, .75, t)) + V(0, 1.2 * sin(pi * min(1, t / .75)), 0)
    return HX + p, pi + .55 * d * (1 - ease(53.3, 53.7, T))


def klip_c2(d, T):
    return rantai(T, (49.0, "NinjaJump_Idle_Loop", 1), (50.40, "NinjaJump_Land", 1), (50.95, "Sword_Idle", 1), (53.22, "NinjaJump_Idle_Loop", 1), (53.50, "Sword_Regular_A" if d < 0 else "Sword_Regular_B", 1.1, .10), (54.25, "Sprint_Loop", 1.1), (54.55, "NinjaJump_Idle_Loop", 1))


def ayun15d_(m, T):
    NAMA_K[0] = "ayun15d_"
    suasana(m, T, tuple(HX + V(0, 6, 0)), .04 + .08 * denyut(53.5, 54.4, T), 0.0)
    kubah(m, 5)
    pintu_langit(m, T, HX + PC2, 9.0 * (1 - ease(50.5, 51.2, T)), (0, -.12, 1))
    pintu_langit(m, T, HX + PC2b, 9.0 * ease(53.72, 54.15, T))
    o = HX + OC2(T)
    if OC2(T)[2] > -31.5:
        raja15(m, T, o, 0, KC2(T), dict(kibar=.8 - .5 * ease(50, 50.6, T) + .5 * ease(53.8, 54.2, T), buka=.7 * denyut(50.2, 51.6, T) + .8 * denyut(52.2, 54.6, T), tunduk=.10 + .16 * denyut(51.8, 53.7, T), toleh=.2 * sin(3 * T) * denyut(51.8, 53.6, T)))
    dua15(m, T, kejar_c2, klip_c2, sela=1.0)
    p, yaw, r = _elf15()
    bala(m, "elf", p, yaw, "siaga", T, 72, None, 11.0, 2.0)
    tarik = 1.0 if T < 50.5 else ease(50.9, 51.4, T) * (1 - .8 * denyut(51.75, 51.95, T)) if T < 51.9 else .55 + .45 * sin(9 * T)
    if np.linalg.norm(HX + SR2 + V(0, 1.6, 0) - m.eye) > 1.8:
        a = unit(HX + V(0, 7.5, -4) - (HX + SR2 + V(0, 1.7, 0)))
        yw = float(np.arctan2(a[0], a[2]))
        l = rot(yw).T @ a

        def v(q):
            q = q.copy()
            c = q[0:3]
            q[12:15] = c + V(-.46, .26, .10) + .80 * l
            q[15:18] = c + V(.40, .34, .34) + .26 * tarik * V(.6, 0, -.9)
            return q
        orang(m, T, "sorrel", HX + SR2, yw, cuplik("Sword_Idle", T), None, dict(marah=.8, mata=1.0, arah=tuple(l), bidik=tarik, angin=(.5, .1, .3), buka=.5 * denyut(51.5, 52.0, T)), 1.0, None, v, sela=0)
    panah15(m, T)
    akar15(m, T)
    q = np.random.default_rng(1542).random((5, 190))                           # angin hijau membawa panah dan daun
    t = (.55 * T + q[0]) % 1
    a = 6.28 * q[1] + 3.2 * t + T
    R = 12 * (1 - .62 * t)
    z = HX + np.stack((R * np.sin(a), .6 + 9 * q[2] * t + 1.2 * q[3], -5 + R * np.cos(a)), 1)
    k = ease(51.5, 52.2, T) * (1 - ease(53.7, 54.4, T))
    ok = np.linalg.norm(z - m.eye, axis=1) > 2.4
    if k > .02:
        bara(m, z[ok], (.10 * k * np.sin(pi * t) * (.5 + q[4]))[ok], 5, False)
        for i in range(0, 190, 5):
            if ok[i]:
                s = .22 * k * sin(pi * t[i])
                bola(m, z[i], V(s, .16 * s, .6 * s), CAT, rot(5 * T + i) @ tilt(3 * T + i), 0, (HIJAU, SAGE)[i % 2], 7, 5)


def _kam_d15():
    return kam13(*[(t, HX + V(*q), *a) for t, q, *a in (
        (49.1, (0, 9.0, -20), 6, 16, -2.0, 74, 0),
        (49.8, (0, 5.5, -10), 22, 17, -2.6, 74, 3),
        (50.6, (0, 5.4, -4), 34, 16.5, -2.8, 74, 0),
        (51.3, (-1.5, 5.0, -2), 8, 17.5, -2.4, 74, -2),
        (52.0, (-1.8, 5.2, -2), -24, 17.5, -1.0, 74, 0),
        (52.8, (0, 5.8, -4), -58, 17.5, 2.0, 74, 2),
        (53.5, (0, 5.8, -4), -40, 16.5, -.6, 74, 0),
        (53.95, (0, 6.0, -8), -20, 18, -1.6, 76, -4),
        (54.4, (0, 6.8, -16), -6, 17.5, -.8, 74, 0),
        (54.8, (0, 7.3, -25), 0, 10, .0, 72, 0),
        (55.2, (0, 7.4, -33), 0, 5, .0, 72, 0))], sigma=.30)


SHOTS += (bidik("ayun15d_", _kam_d15(), "hutan15", tuple(HX + V(0, 0, -4)), 34, .05),)


@di_efek
def e_ayun15d_(T, eye):
    d = []
    d += X.debu_(HX + V(-2, .3, -4), T - 49.93, 3.4, T, 3) + X.debu_(HX + V(3, .3, -5), T - 49.97, 3.0, T, 4) + X.tanah_retak(HX + V(0, .1, -6), T - 49.93, MERAH_X, 6, 1.8)
    d += X.cincin_suar(HX + V(-3, 8, -.5), T - 50.98, 9, MERAH_X, .5, .05)
    c = HX + V(0, 7.6, -3.0)
    t = T - 53.72
    d += X.pukulan(c, t, 8, X.EMAS_, None, 60, benih=6, kilat=.8) + X.cincin_suar(c, t, 20, X.API_, .7, .05) + X.cincin_suar(c, t - .06, 26, X.ES_, .8, .04)
    return d


# ------------------------------------------------------------ C3: sungai suku binatang
OC3 = garis_waktu((54.6, 0, 10.5, -44), (55.2, 0, 4.2, -30), (55.55, 0, -.4, -23), (56.2, 0, -.4, -20.5), (57.4, 0, -.4, -19), (58.32, 0, -.4, -19), (58.7, 0, -1.2, -20), (59.4, 0, -8, -20), (60.0, 0, -24, -20), (61, 0, -50, -20))
KC3 = Sikap13(
    KP(54.6, (0, .95, 0), -.95, .2, (-5.6, 7.4, 3.0), (5.6, 7.6, 3.0), kaki=((-.42, .8, 1.0), (.42, .9, 1.1))),
    KP(55.55, (0, .72, 0), .30, 0, (-4.8, 1.2, 3.8), (4.8, 3.0, 2.6), kaki=((-.42, 0, .5), (.42, 0, -.6))),
    KP(56.0, (0, 1.02, 0), .12, .3, (-5.4, 6.0, 3.0), (5.6, 6.0, 1.4)),
    KP(56.35, (0, 1.0, 0), .24, -.5, (-5.4, 5.0, 1.0), (.8, 3.2, 6.4)),                                            # menyapu air
    KP(56.62, (0, 1.0, 0), -.18, .3, (-5.8, 6.6, 1.0), (5.6, 7.6, 1.0)),                                            # cakaran Raiga
    KP(57.2, (0, 1.08, 0), -.05, 0, (-3.4, 12.6, 2.0), (3.4, 12.6, 2.0)),                                            # kedua tinju terangkat
    KP(57.62, (0, .95, 0), .55, 0, (-1.4, 3.7, 6.2), (1.4, 3.7, 6.2)),                                              # menghantam, ditahan
    KP(58.2, (0, .95, 0), .55, 0, (-1.4, 3.6, 6.2), (1.4, 3.6, 6.2)),
    KP(58.45, (0, .80, 0), -.30, 0, (-6.0, 6.4, 1.6), (6.0, 6.4, 1.6)),                                             # tombak cahaya dari langit
    KP(59.2, (0, .95, 0), -.40, .1, (-4.6, 12.0, 2.6), (4.6, 12.4, 2.2), kaki=((-.42, .2, .4), (.42, .3, .3))),
    KP(61, (0, .95, 0), -.40, .1, (-4.6, 12.0, 2.6), (4.6, 12.4, 2.2), kaki=((-.42, .2, .4), (.42, .3, .3))),
)
PC3 = V(0, 12.0, -46)


@lru_cache(None)
def _binatang15():
    r = np.random.default_rng(1550).random((4, 700))
    d = np.where(r[0] < .5, -1, 1)
    x, z = d * (9.4 + 12 * r[1] ** 1.3), -44 + 50 * r[2]
    p = di_tanah(np.stack((x, 0 * x, z), 1))
    ok = _bebas_kamera(p, "ayun15e_", 54.9, 60.6, 3.6, .8, 7.0, 9.0) & ~((x < 0) & (z > -13.5)) & ~((x > 0) & (z > -8))
    pil = []
    for b in np.flatnonzero(ok):
        if all(np.hypot(*(p[b] - p[c])[[0, 2]]) > 1.6 for c in pil):
            pil.append(b)
        if len(pil) == 120:
            break
    p = p[pil]
    return p, np.where(p[:, 0] < RV[0], pi / 2, -pi / 2) + .6 * (r[3][pil] - .5), r[3][pil], p[:, 0] < RV[0]


def serbu_binatang(m, T):
    """Yang terdepan menyerbu ke air; yang belakang mengaum di tepi."""
    p, yaw, r, kiri = _binatang15()
    depan = np.abs(p[:, 0] - RV[0]) < 12.4
    t = np.clip(T - 55.75 - .35 * r, 0, 1.15)
    x = np.abs(p[:, 0] - RV[0]) - 6.0 * t
    q = p.copy()
    q[:, 0] = RV[0] + np.where(kiri, -1, 1) * np.where(depan, np.maximum(x, 4.6 + 2 * r), np.abs(p[:, 0] - RV[0]))
    y = tanah(q[:, 0] - RV[0], q[:, 2] - RV[2])
    q[:, 1] = np.where(depan, np.maximum(y, -.35), p[:, 1])
    for j, s in (("singa", kiri), ("serigala", ~kiri)):
        for g, k in (("kejar", depan & (t > .01) & (t < 1.14)), ("sorak", ~depan | (t <= .01) | (t >= 1.14))):
            i = s & k
            if i.any():
                bala(m, j, q[i], yaw[i], g, T * (.6 if g == "sorak" else 1), 73, None, 10.0, 2.4)


def raiga15(m, T):
    """Raiga melompat dari tepi kanan dan mencakar dada raja dengan kilat."""
    a, b, c = di_tanah([(10.0, 0, -12)])[0], RV + V(1.0, 7.4, -14.8), di_tanah([(-9.6, 0, -13)])[0]
    u, v = np.clip((T - 56.0) / .60, 0, 1), np.clip((T - 56.60) / .62, 0, 1)
    p = lerp(a, b, u) + V(0, 2.2 * sin(pi * u), 0) if v <= 0 else lerp(b, c, v) + V(0, 1.6 * sin(pi * v), 0)
    if np.linalg.norm(p + V(0, 1.2, 0) - m.eye) < 1.8:
        return
    h = rantai(T, (54, "Sword_Idle", 1), (55.95, "NinjaJump_Idle_Loop", 1), (56.42, "Melee_Hook", 1.2, .05), (57.05, "NinjaJump_Idle_Loop", 1), (57.24, "Sword_Idle", 1))
    hewan(m, T, "raiga", p, lerp(-pi / 2 - .5, -pi / 2, u) + (pi + .4) * ease(57.2, 57.6, T), h, None, dict(marah=1.0, listrik=1.0, cakar=.9, buka=.7 * denyut(55.8, 57.0, T)), sela=0)
    if 55.9 < T < 57.0:
        for i in range(3):
            petir(m, p + V(0, 1.2, 0), p + V(2.6 * cos(9 * T + 2 * i), 1.2 + 2.4 * sin(7 * T + 2 * i), 1.6 * sin(5 * T + i)), .07, int(30 * T) * 0 + i + 6.5 * T, 2)


def sigrid15(m, T):
    """Sigrid dan para valkyrie menukik dari langit bersama satu tombak cahaya."""
    if T < 57.0:
        return
    sas = RV + V(0, 7.2, -16.2)
    u = np.clip((T - 57.0) / 1.32, 0, 1) ** 1.7
    a = RV + V(-7, 58, 26)
    p = lerp(a, sas + V(-.4, 1.6, 1.8), u)
    if T > 58.32:
        t = T - 58.32
        p = sas + V(-.4 - 8.5 * t, 1.6 + 7.5 * t, 1.8 + 3.5 * t)
    yw, ag = arah_ke(a, sas)
    if T > 58.32:
        k = ease(58.4, 58.9, T)
        yw, ag = lerp(yw, yw - 1.0, k), lerp(ag, .25, k)
    w, rig = M_._sikap_g("serbu", .5)
    if np.linalg.norm(p - m.eye) > 2:
        sigrid(m, T, p - V(0, 1.4, 0), yw, w, ag, 0.0, 1.0, dict(marah=.9, mata=1.1, kepak=-.6 if T < 58.3 else .5 * sin(8 * T), sayap=.9, cahaya=1.0, buka=.6), rig)
    if T < 58.45:                                                              # tombak cahaya
        D = unit(sas - a)
        for r_, w_ in ((.30, 7), (.55, 3)):
            m.rod(p - 9 * D, p + 3.4 * D, r_ * (1 if w_ == 7 else .8), PIJAR, w_, 7) if w_ == 7 else None
        tanduk(m, p + 3.2 * D, D, V(0, 0, 0), 2.4, .62, KERTAS, 5, 9, .03)
    n = 26
    q = np.random.default_rng(1551).random((4, n))
    b = a + np.stack((34 * (q[0] - .5), 14 * q[1], 26 * (q[2] - .3)), 1)
    e = sas + np.stack((16 * (q[0] - .5), 9 + 7 * q[1], 6 + 10 * q[2]), 1)
    uu = np.clip((T - 57.0 - .25 * q[3]) / 1.5, 0, 1)
    z = b + (e - b) * (1 - (1 - uu) ** 1.6)[:, None]
    pasukan(m, z, yw * np.ones(n), lerp(1.7, .3, ease(58.3, 58.9, T)) * np.ones(n), T, "serbu" if T < 58.5 else "terbang", 8, 1.1, 11.0, 0.0, 2.6)


def tahan15(d, T):
    """Ren dan Kaito mendarat di air, menahan dua tinju, lalu terjun menyusul."""
    if T < 56.0:
        u = np.clip((T - 55.25) / .72, 0, 1)
        return RV + lerp(V(1.5 * d, 11, -51), V(4.2 * d, -.3, -9.5), u) + V(0, 3 * sin(pi * u), 0), pi * ease(.4, 1, u)
    p = lerp(V(4.2 * d, -.3, -9.5), V(.95 * d, -.35, -11.4), ease(56.75, 57.4, T))
    p = p + V(0, 0, .5 * ease(57.6, 58.2, T))
    if T > 59.3:
        t = np.clip((T - 59.3) / 1.0, 0, 1)
        p = p + V(0, 4.0 * sin(pi * min(1, 1.15 * t)) - 26 * max(0, t - .5) ** 1.3, -8.6 * min(1, t / .7))
    return RV + p, pi


def klip_c3(d, T):
    return rantai(T, (54, "NinjaJump_Idle_Loop", 1), (55.92, "NinjaJump_Land", 1), (56.4, "Sword_Idle", 1), (56.75, "Sprint_Loop", .9), (57.3, "Sword_Block", .5, .1), (58.45, "Sword_Idle", 1), (59.05, "Sprint_Loop", 1), (59.32, "NinjaJump_Idle_Loop", 1))


def ayun15e_(m, T):
    NAMA_K[0] = "ayun15e_"
    suasana(m, T, tuple(RV + V(0, 6, -16)), .04 + .10 * denyut(58.2, 59.2, T), 0.0)
    kubah(m, 10)
    air(m, T)
    pintu_langit(m, T, RV + PC3, 9.0 * (1 - ease(56.0, 56.7, T)), (0, -.15, 1))
    r = 8.6 * ease(58.42, 59.0, T)
    pintu_langit(m, T, RV + V(0, .14, -19.5), r, (0, 1, .001))
    y = OC3(T)
    k = raja15(m, T, RV + y, 0, KC3(T), dict(kibar=.6, genggam=.9 * ease(57.0, 57.3, T) * (1 - ease(58.3, 58.5, T)) + .2, buka=.8 * denyut(55.9, 57.6, T) + .9 * denyut(58.3, 60.0, T), tunduk=.10 + .1 * denyut(57.4, 58.3, T))) if y[1] > -20 else None
    dua15(m, T, tahan15, klip_c3, r=(dict(buka=.5 * denyut(57.5, 58.4, T)), dict(buka=.4 * denyut(57.5, 58.4, T))), v=tuple((lambda q, d=d: _tahan_atas(q, ease(57.2, 57.45, T) * (1 - ease(58.3, 58.6, T)), d)) for d in (-1, 1)), sela=1.0)
    serbu_binatang(m, T)
    raiga15(m, T)
    sigrid15(m, T)
    for i, (t0, c, s) in enumerate(((55.5, (0, 0, -21), 3.4), (55.52, (-3, 0, -19), 2.6), (55.55, (3, 0, -19), 2.6), (55.98, (-4.2, 0, -9.5), 1.4), (55.98, (4.2, 0, -9.5), 1.4), (56.3, (0, 0, -14), 2.6), (57.62, (0, 0, -12), 2.4), (58.34, (0, 0, -17), 3.8), (58.36, (-4, 0, -19), 3.2), (58.36, (4, 0, -19), 3.2))):
        percik_air(m, RV + V(*c), T - t0, 46, s, i, 1.1 + .1 * s)
        riak(m, RV + V(*c), T - t0, 2.4 * s, 1.3)


def _tahan_atas(q, k, d):
    """Pedang melintang di atas kepala menahan tinju raksasa."""
    q = q.copy()
    c = q[0:3]
    q[12:15] = lerp(q[12:15], c + V(-.40, 1.40, .42), k)
    q[15:18] = lerp(q[15:18], c + V(.42, 1.46, .40), k)
    q[18:21] = unit(lerp(q[18:21], V(-1, .10, .05), k))
    return q


def _kam_e15():
    return kam13(*[(t, RV + V(*q), *a) for t, q, *a in (
        (54.8, (0, 9, -38), 4, 18, -2, 74, 0),
        (55.5, (0, 5, -22), 16, 20, -1.0, 74, -3),
        (56.1, (0, 4.6, -16), 30, 18.5, -1.2, 74, 0),
        (56.65, (0, 6.0, -15), 14, 17.5, -2.6, 74, 3),
        (57.3, (0, 6.4, -14), -18, 17.5, -3.6, 76, 0),
        (57.9, (0, 6.8, -14), -42, 17, -4.8, 78, -2),
        (58.35, (0, 7.6, -15), -32, 20, -3.4, 78, 3),
        (59.0, (0, 4.6, -17), -10, 23, 3.0, 76, 0),
        (59.7, (0, 2.0, -18), 8, 19, 9.0, 74, 0),
        (60.3, (0, 0, -19.3), 10, 8, 12, 72, 0),
        (60.9, (0, -4, -19.5), 10, 3, 9, 72, 0))], sigma=.30)


SHOTS += (bidik("ayun15e_", _kam_e15(), "senja15", tuple(RV + V(0, 0, -14)), 40, .05),)


@di_efek
def e_ayun15e_(T, eye):
    d = []
    c = RV + V(1.0, 8.2, -15.0)
    t = T - 56.60
    d += X.pukulan(c, t, 6.5, X.KILAT_, None, 50, benih=3, kilat=.7) + X.cincin_suar(c, t, 16, X.KILAT_, .6, .05)
    c = RV + V(0, 3.6, -12.4)
    t = T - 57.60
    d += X.pukulan(c, t, 5, MERAH_X, None, 40, benih=5, kilat=.6) + X.cincin_suar(c, t, 15, MERAH_X, .7, .05, V(0, 1, 0))
    c = RV + V(0, 7.4, -16.0)
    t = T - 58.32
    d += X.pukulan(c, t, 11, X.EMAS_, None, 70, benih=8, kilat=.9) + X.cincin_suar(c, t, 30, X.EMAS_, .8, .05) + X.cincin_suar(RV + V(0, .4, -18), t - .05, 34, X.BAJA_, .9, .04, V(0, 1, 0))
    return d


# ############################################################ BABAK D: danau beku, serangan terakhir (60.7 - 84.15)
ZR = -7.0                                                                      # tempat raja berdiri
OD15 = garis_waktu((60.6, 0, 66, ZR), (61.0, 0, 44, ZR), (61.58, 0, 0, ZR), (61.7, 0, -.5, ZR), (62.2, 0, 0, ZR), (68.7, 0, 0, ZR), (69.4, 0, 0, ZR + .6), (78.9, 0, 0, ZR + .6), (79.3, 0, 0, ZR + .1), (80.45, 0, 0, ZR + .1), (80.9, 0, 0, ZR - .8), (85, 0, 0, ZR - .8))
KD15 = Sikap13(
    KP(60.6, (0, .95, 0), -.60, .1, (-4.6, 13.0, 1.6), (4.6, 13.4, 1.2), kaki=((-.42, .2, .4), (.42, .3, .3))),
    KP(61.3, (0, .95, 0), -.50, .1, (-4.6, 13.0, 1.6), (4.6, 13.4, 1.2), kaki=((-.42, .2, .4), (.42, .3, .3))),
    KP(61.66, (0, .62, 0), .75, 0, (-3.6, .5, 4.6), (3.6, .5, 4.6), kaki=((-.42, 0, .5), (.42, 0, -.8))),
    KP(63.4, (0, .66, 0), .70, 0, (-3.4, .5, 4.8), (3.4, .5, 4.8), kaki=((-.42, 0, .5), (.42, 0, -.8))),
    KP(65.4, (0, .98, 0), .28, .15, (-5.0, 5.4, 3.0), (5.0, 4.4, 3.0)),
    KP(66.6, (0, 1.08, 0), .02, 0, (-6.2, 7.8, 1.4), (6.2, 7.8, 1.4)),
    KP(67.8, (0, 1.04, 0), .14, .3, (-5.0, 6.0, 1.6), (6.0, 8.0, .6)),
    KP(68.9, (0, 1.0, 0), .28, -.3, (-3.4, 7.6, 3.6), (5.4, 5.4, .6)),
    KP(69.42, (0, .95, 0), .50, .25, (-.1, 4.6, 5.6), (4.8, 4.8, 1.4)),            # dua jari
    KP(72.0, (0, .92, 0), .55, .25, (-.1, 4.6, 5.6), (4.8, 4.0, 2.0)),
    KP(74.5, (0, .88, 0), .64, .30, (-.1, 4.6, 5.6), (4.6, 4.2, 2.6)),
    KP(76.4, (0, .88, 0), .62, .30, (-.1, 4.6, 5.6), (4.6, 4.2, 2.6)),
    KP(78.7, (0, .92, 0), .54, .20, (-.1, 4.6, 5.6), (4.8, 5.0, 2.0)),
    KP(79.1, (0, .98, 0), .26, -.1, (-3.6, 7.8, 3.6), (4.4, 6.4, 3.0)),            # jarinya patah
    KP(79.6, (0, .92, 0), .52, 0, (-.8, 4.8, 5.8), (.8, 4.8, 5.8)),                # menjepit dengan dua telapak
    KP(80.40, (0, .90, 0), .58, 0, (-.7, 4.6, 5.7), (.7, 4.6, 5.7)),
    KP(80.75, (0, 1.0, 0), .02, 0, (-6.0, 7.0, 1.6), (6.0, 7.0, 1.6)),
    KP(81.7, (0, 1.04, 0), -.08, 0, (-6.2, 6.4, 1.0), (6.2, 6.4, 1.0)),
    KP(82.4, (0, 1.06, 0), -.26, 0, (-6.0, 8.0, .2), (6.0, 8.0, .2)),
    KP(85.0, (0, 1.06, 0), -.30, 0, (-6.0, 9.0, 0), (6.0, 9.0, 0)),
)
_ZH = PchipInterpolator([60, 67.15, 67.6, 68.4, 69.0, 69.42, 70.2, 75.6, 76.6, 78.95, 79.15, 80.4, 80.6, 81.6, 82.1, 86], [13.5, 13.5, 12.9, 9.2, 6.0, 4.6, 4.75, 5.7, 5.7, 4.4, 3.9, 3.9, 3.2, 3.2, 2.4, 2.4])
_DP = PchipInterpolator([64.0, 67.1, 67.7, 68.8, 69.10, 69.43, 81.3, 81.62, 82.05, 86], np.array([(0, 1, -.12), (0, 1, -.10), (0, .82, .57), (0, .80, .60), (0, .92, .40), (0, .50, -.87), (0, .50, -.87), (0, .34, -.94), (0, 1, -.22), (0, 1, -.18)]))


def pedang15(T):
    """Genggaman bersama, arah, dan panjang pedang cahaya."""
    a = DN + V(0, 1.78 + .5 * ease(67.2, 67.7, T) * (1 - ease(69.0, 69.42, T)) + .55 * denyut(68.75, 69.6, T) + .5 * ease(81.6, 82.05, T), float(_ZH(T)) - .62 + .55 * ease(67.2, 67.7, T) * (1 - ease(69.05, 69.42, T)))
    L = 6.6 * ease(65.0, 66.9, T) + 80 * ease(81.55, 82.0, T)
    return a, unit(_DP(np.clip(T, 64, 86))), L


def titik_jepit(T):
    a, D, L = pedang15(T)
    return a + 5.05 * D


def raja15f(m, T):
    o = DN + OD15(T)
    v = napas(KD15(T), T, .4)
    P = titik_jepit(T)
    k = ease(69.28, 69.42, T) * (1 - ease(79.0, 79.03, T))
    k2 = ease(79.45, 79.62, T) * (1 - ease(80.44, 80.47, T))
    if k > 0:
        v[12:15] = lerp(v[12:15], raih_raja(v, o, 0, P + V(-.05, .06, -1.35), None, 4.0)[12:15], k)
    if k2 > 0:
        q = raih_raja(v, o, 0, P + V(-.75, .1, -.5), P + V(.75, .1, -.5), 4.0)
        v[12:18] = lerp(v[12:18], q[12:18], k2)
    v = v.copy()
    getar = .012 * sin(41 * T) * (denyut(76.4, 79.0, T) + denyut(79.5, 80.45, T))
    v[0] += getar
    r = dict(kibar=.5 + .4 * denyut(69.3, 70.6, T) + .4 * ease(76.6, 78, T), jepit=ease(69.0, 69.3, T) * (1 - ease(80.4, 80.5, T)), hilang=ease(78.98, 79.05, T), hancur=1.0 if T > 80.45 else 0.0, genggam=.35,
             tunduk=.12 + .14 * ease(69.6, 70.6, T) * (1 - ease(78.9, 79.1, T)), mata=1.15 + .25 * denyut(76.5, 79, T), api=1.0,
             buka=max(.95 * bicara(T) if 72.1 < T < 76.3 else 0, .7 * denyut(65.6, 68.6, T), .8 * denyut(79.0, 80.0, T), .95 * ease(80.45, 80.7, T)))
    u = ease(82.35, 84.3, T) if T > 82.3 else 0.0
    if u <= 0:
        return raja_(m, T, o, 0, v, 0, dict(marah=.9, potong=1, **r), 4.0)
    K = 100 * (1 + np.floor(200 * (.02 + .98 * u)))

    def f(z):
        z[:, 10] += K
        return z
    return salin_warna(m, lambda q: raja_(q, T, o, 0, v, 0, dict(marah=.9, potong=1, **r), 4.0), f)


def letak_f(d, T):
    u = np.clip((T - 61.9) / 1.05, 0, 1)
    if u < 1:
        p = lerp(V(1.6 * d, 46, 6), V(2.0 * d, 0, 13.5), u) * V(1, 0, 1) + V(0, 46 * (1 - u ** 1.7), 0)
        return DN + p, pi
    x = lerp(2.0, .74, ease(63.9, 64.9, T))
    y = .95 * denyut(68.80, 69.46, T)
    return DN + V(x * d, y, float(_ZH(T))), pi


def klip_f(d, T):
    return rantai(T, (60, "NinjaJump_Idle_Loop", 1), (62.92, "NinjaJump_Land", .8), (63.7, "Sword_Idle", 1), (63.95, "Walk_Loop", .8), (64.8, "Idle_Loop", 1), (67.18, "Sprint_Loop", 1.05), (68.82, "NinjaJump_Idle_Loop", 1), (69.44, "Push_Loop", .5), (76.55, "Push_Loop", .9), (81.5, "Sword_Idle", 1))


def pahlawan_f(m, T):
    a, D, L = pedang15(T)
    k = ease(64.7, 65.2, T)

    def v(d):
        def f(q):
            q = q.copy()
            o, yaw = letak_f(d, T)
            i = 12 if d > 0 else 15                                            # tangan dalam (menghadap -z: kanan Ren ada di sisi -x... tangan dalam bertemu di tengah)
            c = q[0:3]
            h = a + V(.10 * d, .10 * (1 if d < 0 else -1), 0)
            q[i:i + 3] = lerp(q[i:i + 3], tangan_ke(q.copy(), o, yaw, 1.05, h, kanan=i == 15)[i:i + 3], k)
            j = 27 - i
            q[j:j + 3] = lerp(q[j:j + 3], lerp(c + V(-.52 if j == 12 else .52, .15, .30), tangan_ke(q.copy(), o, yaw, 1.05, a - .30 * D + V(.05 * d, 0, 0), kanan=j == 15)[j:j + 3], ease(67.2, 67.6, T)), k)
            return q
        return f
    lelah = denyut(70.2, 76.8, T)
    b = lambda n: .95 * bicara(T) if (n == 0 and (63.6 < T < 66.2 or 76.4 < T < 77.6)) or (n == 1 and (66.2 < T < 67.4 or 77.6 < T < 78.6)) else .45 * denyut(68.0, 69.8, T) + .55 * ease(81.5, 81.8, T) * (1 - ease(83, 83.6, T))
    tenang = ease(76.2, 76.8, T) * (1 - ease(78.6, 79.0, T))
    r = [dict(buka=b(i), marah=.8 - .5 * tenang, sedih=.25 * lelah, senyum=-.25 + .45 * tenang, mata=1.1, sinar=1.0, toleh=(.22 if i == 0 else -.22) * denyut(65.6, 67.1, T), tunduk=-.16 * ease(69.5, 70.5, T)) for i in (0, 1)]
    dua15(m, T, letak_f, klip_f, r, (v(-1), v(1)), senjata=1.4 * (1 - ease(64.75, 65.05, T)) if T < 65.0 else 0.0, sela=.9)
    if L > .1:
        redup_ = .62 * denyut(71.8, 77.2, T)
        bilah8(m, a, D, T, min(L, 6.6), 1.15, redup_, V(1, 0, 0))
        if L > 7:                                                              # pedang menjulang membelah langit
            for r_, w, g in ((.9, 7, 1), (1.7, 3, .55)):
                k_ = r_ * ease(81.55, 81.9, T) * (1 + .1 * sin(20 * T))
                q = np.array([[a + 5 * D + V(-k_ * g, 0, 0), a + .8 * L * D + V(-k_ * 1.4, 0, 0), a + L * D], [a + 5 * D + V(k_ * g, 0, 0), a + .8 * L * D + V(k_ * 1.4, 0, 0), a + L * D]])
                q = q - (.05 if w == 3 else 0) * V(0, 0, 1)
                n = np.broadcast_to(V(0, 0, 1), q.shape)
                m.add(q, PIJAR, w, n, q, False)
                m.add(q[::-1], PIJAR, w, -n, q[::-1], False)
            u = np.linspace(0, 1, 120)
            for s in range(8):
                b_ = 2 * pi * s / 8 + 12 * u - 6 * T
                pelangi(m, T, (a + (4 + (L - 6) * u)[:, None] * D + 2.2 * np.stack((np.cos(b_), 0 * b_, np.sin(b_)), 1))[::8], .26, s)
    if 64.7 < T < 67.2:                                                        # cahaya terkumpul di tangan mereka
        q = np.random.default_rng(1560).random((4, 90))
        t = (.9 * T + q[0]) % 1
        b_ = 6.28 * q[1] + 3 * t
        R = 3.6 * (1 - t) ** 1.3
        z = a + (q[2] * L)[:, None] * D + np.stack((R * np.cos(b_), 1.2 * (q[3] - .5), R * np.sin(b_)), 1)
        ok = np.linalg.norm(z - m.eye, axis=1) > 1.6
        pelangi(m, T, z[ok], .060 * np.minimum(1, 4 * t)[ok])
    k = denyut(72.6, 77.0, T)                                                  # ikatan itu nyaris terurai
    if k > .03:
        P = titik_jepit(T)
        for s in range(8):
            b_ = 2 * pi * s / 8 + 1.3 * T
            z = [P + (.2 + 2.6 * u) * k * V(cos(b_ + 1.5 * u), .55 * sin(b_ + 1.5 * u) + .2 * u, .5 * u) for u in np.linspace(0, 1, 9)]
            for x, y in zip(z, z[1:]):
                m.rod(x, y, .045 * (1 - .5 * k), PIJAR, WP[s], 4)


@lru_cache(None)
def _roh15():
    """Barisan arwah kedua klan di belakang mereka."""
    r = np.random.default_rng(1561).random((3, 260))
    p, s = [], []
    for i in range(260):
        z = 3.6 + 22 * r[0, i] ** .9
        x = (r[1, i] - .5) * (3.4 + 1.35 * z)
        q = V(x, 0, z)
        if all(np.hypot(*(q - w)[[0, 2]]) > 1.45 for w in p):
            p.append(q)
            s.append(x < 0)
    return np.array(p), np.array(s)


def arwah15(m, T):
    if T < 75.9:
        return
    z0 = float(_ZH(T))
    k0 = ease(75.9, 76.9, T)
    for n, x, z, w, s, yaw in (("guru", 0, 1.75, 7, 1.05, pi), ("sam", -1.35, 1.35, 0, 1.08, pi - .12), ("nin", 1.35, 1.35, 4, 1.08, pi + .12)):
        o = DN + V(x, 0, z0 + z)
        if np.linalg.norm(o + V(0, 1.5, 0) - m.eye) < 1.8:
            continue

        def v(q, n=n, o=o, yaw=yaw):
            q = q.copy()
            sas = [DN + V(d * .70, 1.62, z0 + .28) for d in ((-1, 1) if n == "guru" else (np.sign(o[0] - DN[0]),) * 2)]
            for i, t in ((12, sas[1]), (15, sas[0])):
                q[i:i + 3] = tangan_ke(q.copy(), o, yaw, s, t, kanan=i == 15)[i:i + 3]
            return q
        if n == "guru":
            roh(m, lambda q: orang(q, T, "guru", o, yaw, "Idle_Loop", T, dict(mata=1.0, senyum=.3), 0, None, v, sela=0), w, k0)
        else:
            roh(m, lambda q: orang(q, T, "ren" if n == "sam" else "kaito", o, yaw, cuplik("Idle_Loop", T + x), None, dict(mata=1.0, senyum=.3), 0, s, v, sela=0), w, k0)
    p, s = _roh15()
    k = np.clip((T - 76.1 - .045 * p[:, 2]) / .8, 0, 1)
    q = p + DN + V(0, 0, z0)
    q[:, 1] = -2.6 * (1 - k * k * (3 - 2 * k))
    ok = (k > .02) & (np.linalg.norm(q + V(0, 1.4, 0) - m.eye, axis=1) > 3.0) & (q[:, 2] < DN[2] + 34)
    for g, i, w in (("sam", ok & s, 0), ("nin", ok & ~s, 4)):
        if i.any():
            roh(m, lambda z: massa(z, g, q[i], np.full(i.sum(), pi), "acung" if T > 80.4 else "siaga", T * .55, 31, 1.05, 11.0, None, 2.4), w)


def langit_terbelah(m, T):
    """Malam terbelah dari cakrawala sampai ke puncak langit, dan fajar masuk lewat celahnya."""
    u = ease(81.85, 82.5, T)
    if u < .01:
        return
    w = .010 * u + .55 * ease(82.2, 84.1, T) ** 1.6
    n = 60
    e = np.linspace(-.06, lerp(.1, 2.6, u), n)
    q, uv = [], []
    for k in np.linspace(-1, 1, 9):
        a = [w * k * (1 + .10 * sin(7 * x + 2 * (k > 0)) + .06 * sin(17 * x)) * (1 if x < 1.2 else 1) for x in e]
        q.append([DN + 300 * V(sin(b), cos(b) * sin(x), -cos(b) * cos(x)) for x, b in zip(e, a)])
        uv.append([V(k, 6 * x, 4 * k) for x in e])
    q, uv = np.array(q), np.array(uv)
    n_ = -unit(q - DN)
    m.add(q, 240, 3.3, n_, uv, False)
    m.add(q[::-1], 240, 3.3, n_[::-1], uv[::-1], False)


def ayun15f_(m, T):
    NAMA_K[0] = "ayun15f_"
    a, D, L = pedang15(T)
    c = a + min(L, 5) * .6 * D if T > 64.8 else DN + V(0, 4, 0)
    langit_danau(m, T, tuple(c), .03 + .07 * ease(65, 67, T) + .05 * denyut(69.3, 70.2, T) + .12 * ease(81.6, 82.2, T), .30 + .35 * ease(61.6, 62.4, T) + .5 * ease(81.6, 83, T))
    pintu_langit(m, T, DN + V(0, 52, ZR), 12.0 * (1 - ease(63.2, 64.2, T)), (0, -1, .05))
    raja15f(m, T)
    if T > 61.8:
        pahlawan_f(m, T)
    arwah15(m, T)
    langit_terbelah(m, T)
    q = np.random.default_rng(1562).random((6, 60))                            # bongkah es terlempar saat raja jatuh
    t = T - 61.6
    if 0 < t < 3.2:
        for i in range(60):
            b = 6.28 * q[0, i]
            v0 = V(sin(b) * (4 + 9 * q[1, i]), 7 + 10 * q[2, i], cos(b) * (4 + 9 * q[1, i]))
            p = DN + V(2.4 * sin(b), .1, ZR + 2.4 * cos(b)) + v0 * min(t, 2.6) - V(0, 8.5 * t * t, 0)
            p[1] = max(p[1], .12)
            s = (.25 + .55 * q[3, i]) * (1 - ease(2.4, 3.1, t))
            if s > .03 and np.linalg.norm(p - m.eye) > 2:
                kristal(m, p, unit(V(sin(4 * t + i), .6, cos(3 * t + i))), 1.8 * s, .7 * s, 0, .04)
    for i in range(18):                                                        # tepi es yang terangkat mengelilingi tempat jatuhnya
        z = ease(61.58, 61.8, T)
        if z > .02:
            b = 2 * pi * i / 18 + .1 * sin(5 * i)
            if abs(np.cos(b) - 1) < .12:
                continue
            kristal(m, DN + V(6.6 * sin(b), -.3, ZR + 6.0 * cos(b)), unit(V(.7 * sin(b), 1, .7 * cos(b))), (1.3 + .9 * sin(3 * i) ** 2) * z, .55, 0, .04)
    salju_turun(m, T, DN + V(0, 0, 4), 22, 130, .14, 14)
    if T > 82.2:                                                               # abu dan bara raja terbang ke langit
        q = np.random.default_rng(1563).random((5, 160))
        t = np.clip(T - 82.4 - 1.3 * q[0], 0, 9)
        z = DN + V(0, 0, ZR) + np.stack((5 * (q[1] - .5) + 5 * t * (q[2] - .5), 11 * (1 - q[0]) + 7 * t, 3 * (q[3] - .5) + 1.2 * t), 1)
        ok = t > 0
        if ok.any():
            bara(m, z[ok], (.16 * (.5 + q[4]) * np.exp(-.6 * t))[ok], 0, False)
    selubung(m, T, 83.35, 84.15, True, (KERTAS, 28, KERTAS, KERTAS))


def _kam_f15():
    H = lambda T, y=1.5: V(0, y, float(_ZH(T)))
    P = lambda T: titik_jepit(T) - DN
    return kam13(*[(t, DN + V(*q), *a) for t, q, *a in (
        (60.7, (0, 30, ZR), 14, 26, -24, 80, 0),
        (61.25, (0, 14, ZR), 8, 27, -9, 78, 0),
        (61.75, (0, 3.6, ZR), 0, 23, -.6, 76, 4),
        (62.5, (0, 3.6, -3), -12, 24, .6, 74, 0),
        (63.3, (0, 1.9, 11), -44, 13, .5, 68, 0),
        (64.2, (0, 1.75, 13.2), -104, 7.6, .1, 60, 0),
        (65.4, (0, 2.2, 13.2), -150, 6.8, -.2, 62, 0),
        (66.6, (0, 2.9, 13.2), -188, 7.6, -.9, 66, 1),
        (67.3, (0, 2.6, 12.0), -214, 9.0, -.2, 68, 0),
        (68.1, (0, 2.6, 8.6), -262, 9.6, .4, 70, -2),
        (68.8, (0, 3.3, 3.6), -304, 12.4, .6, 74, -2),
        (69.4, (0, 4.2, .2), -326, 14.0, -.4, 76, 3),
        (70.5, (0, 4.2, .2), -310, 12.4, -.6, 72, 0),
        (72.0, (0, 5.2, -1.2), -334, 13.4, -1.6, 72, 0),
        (74.0, (0, 5.6, -1.6), -349, 13.8, -2.2, 72, 1),
        (75.6, (0, 4.6, .2), -316, 12.4, -1.0, 70, 0),
        (76.5, (0, 2.4, 4.6), -262, 8.0, .6, 64, 0),
        (77.4, (0, 2.0, 5.6), -222, 7.4, .8, 62, 0),
        (78.4, (0, 2.1, 5.4), -206, 7.8, 1.0, 64, 0),
        (79.0, (0, 3.6, 1.6), -248, 11.6, .4, 70, 2),
        (79.7, (0, 4.6, -.6), -290, 12.4, -.6, 72, 0),
        (80.5, (0, 5.0, -1.4), -318, 14, -1.0, 74, -3),
        (81.3, (0, 6.0, -1), -340, 20, 1.6, 76, 0),
        (82.0, (0, 9.5, -3), -350, 26, -.8, 80, 0),
        (83.0, (0, 15, -5), -357, 31, -5.5, 84, 0),
        (84.3, (0, 18, -5), -362, 34, -8, 84, 0))], sigma=.30)


SHOTS += (bidik("ayun15f_", _kam_f15(), "danau15", tuple(DN + V(0, 0, 2)), 40, .06),)


@di_efek
def e_ayun15f_(T, eye):
    d = []
    c = DN + V(0, .5, ZR)
    t = T - 61.6
    d += X.pukulan(c + V(0, 1, 2), t, 9, X.ES_, None, 60, benih=3, kilat=.6) + X.tanah_retak(DN + V(0, .05, ZR), t, X.ES_, 15, 5) + X.dinding_kejut(DN + V(0, .1, ZR), t, X.ES_, 13, 3.4, .7) + X.cincin_suar(c, t, 34, X.ES_, .9, .04, V(0, 1, 0))
    for e in (-1, 1):
        d += X.debu_(DN + V(2 * e, .2, 13.3), T - 62.95, 1.2, T, 5 + e)
    a, D, L = pedang15(T)
    if 65.0 < T < 82:
        d += X.suar_diam(a + .5 * min(L, 6) * D, 1.5 + 1.2 * ease(65, 67, T), X.EMAS_, .35 * (1 - .6 * denyut(71.8, 77.2, T)), 0)
    d += X.cincin_suar(a, T - 65.0, 7, X.EMAS_, .9, .04)
    P = titik_jepit(69.45)
    t = T - 69.43
    d += X.pukulan(P, t, 6.5, X.EMAS_, None, 60, benih=6, kilat=.7) + X.cincin_suar(P, t, 26, X.EMAS_, .9, .04) + X.cincin_suar(DN + V(0, .2, 1), t, 34, X.BAJA_, 1.1, .04, V(0, 1, 0)) + X.dinding_kejut(DN + V(0, .1, 0), t, X.EMAS_, 9, 1.6, .7)
    d += X.cincin_suar(DN + V(0, .15, 6.5), T - 76.2, 24, X.EMAS_, 1.6, .03, V(0, 1, 0)) + X.cincin_suar(DN + V(0, .15, 6.5), T - 77.3, 30, X.EMAS_, 1.6, .02, V(0, 1, 0))
    P = titik_jepit(79.0)
    t = T - 79.0
    d += X.pukulan(P, t, 5.5, MERAH_X, None, 50, benih=7, kilat=.6) + X.cincin_suar(P, t, 16, X.EMAS_, .7, .05)
    P = titik_jepit(80.45)
    t = T - 80.45
    d += X.pukulan(P, t, 9, X.EMAS_, None, 70, benih=8, kilat=.75) + X.cincin_suar(P, t, 26, MERAH_X, .8, .05) + X.tanah_retak(DN + V(0, .05, 0), t, X.EMAS_, 12, 3)
    c = DN + V(0, 9, ZR)
    t = T - 81.75
    d += X.pukulan(c, t, 13, X.EMAS_, None, 90, benih=9, kilat=.7) + X.cincin_suar(c, t, 44, X.EMAS_, 1.0, .04) + X.cincin_suar(c, t - .15, 64, X.ES_, 1.1, .03)
    return d


# ############################################################ BABAK E: salju yang hening (84.15 - 100.8)
RING15 = {"nib": (-.70, 2.05, pi - .30), "lin": (-3.4, -.2, 1.55), "sorrel": (3.2, -.5, -1.4), "bruna": (-2.9, 2.5, 2.25), "raiga": (3.3, 1.7, -2.05), "sigrid": (2.9, 4.0, -2.55), "brug": (-1.3, 4.9, 2.9)}


@lru_cache(None)
def _kerumun15():
    r = np.random.default_rng(1570).random((8, 900))
    a, R = 6.283 * r[0], 6.6 + 15 * r[1] ** 1.1
    p = DN + np.stack((R * np.sin(a), 0 * a, R * np.cos(a)), 1)
    ok = _bebas_kamera(p, "ayun15g_", 84.2, 100.7, 3.5, .4, 9.5, 5.0) & ((R > 9.5) | (np.cos(a - np.deg2rad(170)) < .75))
    pil = []
    for b in np.flatnonzero(ok):
        if all(np.hypot(*(p[b] - p[c])[[0, 2]]) > 1.45 for c in pil):
            pil.append(b)
        if len(pil) == 250:
            break
    p = p[pil]
    j = (np.floor(a[pil] / 6.283 * 24) % 8).astype(int)
    return p, j, np.arctan2(DN[0] - p[:, 0], DN[2] - p[:, 2]), r[1:, pil]


def bagi15(p, T):
    """Detik napas mengalir dari setiap orang ke tengah."""
    R = np.hypot(p[:, 0] - DN[0], p[:, 2] - DN[2])
    return 94.0 + .035 * R


def kerumun15(m, T):
    p, j, yaw, r = _kerumun15()
    b = T > 100.0
    lom = .30 * np.abs(np.sin(5.3 * T + 6 * r[2])) * ease(99.95, 100.3, T)
    q = p + lom[:, None] * V(0, 1, 0)
    for s in range(7):
        i = np.flatnonzero(j == s)
        if s == 5:
            pasukan(m, q[i] + V(0, .4, 0), yaw[i], .02, T, "terbang", 5, 1.1, 9.0, 0.0, 2.4)
        elif s in (0, 1):
            massa(m, SUKU7[s], q[i], yaw[i], "acung" if b else "diam", T * .55, 80 + s, 1.05, 10.0, None, 2.4)
        elif s == 2:
            biksu_bala(m, q[i], yaw[i], "sorak" if b else "diam", T * .55, 82, 1.05, 10.0, 2.4)
        else:
            bala7(m, SUKU7[s], q[i], yaw[i], "sorak" if b else "diam", T * .55 if b else T, 80 + s, 10.0, 2.4)
    i = np.flatnonzero(j == 7)
    rr = np.stack([r[0], r[1], r[2], r[3], r[4], r[5], r[6]])[:, i]
    _taruh14(m, T, q[i], yaw[i], np.full(len(i), "kepal" if b else "kosong", object), np.arange(len(i)) % 5, rr)
    # napas berwarna mengalir ke tengah
    f = np.random.default_rng(1571).random((4, len(p), 7))
    t = (T - bagi15(p, T)[:, None] - .30 * np.arange(7)[None] - .2 * f[0]) / 1.5
    ok = (t > 0) & (t < 1)
    e = np.clip(t, 0, 1)
    a = p[:, None] + V(0, 1.7, 0)
    c = DN + np.stack((.9 * np.where(f[1] > .5, 1, -1), .55 + 0 * e, .9 * np.where(f[1] > .5, .9, -.9)), -1)
    z = a + (c - a) * (e * e * (3 - 2 * e))[..., None] + np.stack((.35 * np.sin(5 * e + 7 * f[2]), .9 * np.sin(pi * e) + .15 * np.sin(8 * e + 5 * f[3]), .35 * np.cos(5 * e + 7 * f[2])), -1)
    ok &= np.linalg.norm(z - m.eye, axis=-1) > 1.2
    for s in range(8):
        i = ok & (j == s)[:, None]
        if i.any():
            g, h = z[i], (.105 * np.sin(pi * e) ** .6)[i]
            dk = np.linalg.norm(g - m.eye, axis=1) < 6.5
            for k, w in ((dk, True), (~dk, False)):
                if k.any():
                    bara(m, g[k], h[k] * (.72 if w else 1), WP[s], w)


def pemimpin15(m, T):
    for n, (x, z, yaw) in RING15.items():
        o = DN + V(x, 0, z)
        if np.linalg.norm(o + V(0, 1.0, 0) - m.eye) < 1.4:
            continue
        datang = ease(*((88.2, 90.2) if n == "nib" else (85.6 + .15 * abs(x), 88.4 + .15 * abs(x))), T)
        arah = V(x, 0, z) / np.hypot(x, z)
        o = o + (1 - datang) * (2.8 if n == "nib" else 3.6) * arah
        beri = ease(93.7, 94.4, T) * (1 - ease(97.3, 98.0, T))
        lega = ease(98.0, 98.8, T)
        h = campur(cuplik("Walk_Loop", T + x), cuplik("Fixing_Kneeling", 1.9 + .25 * sin(.9 * T + x)), ease(.80, 1.0, datang))
        if T > 99.9 and n != "nib":
            h = campur(h, cuplik("Idle_Loop", T + x), ease(99.9, 100.7, T))

        def v(q, n=n, o=o, yaw=yaw):
            q = q.copy()
            c = q[0:3]
            s = {"nib": .80, "raiga": 1.08, "sigrid": 1.10, "bruna": .88, "brug": 1.22 * 1.18}.get(n, 1.05)
            q[12:15] = lerp(q[12:15], c + V(-.22, .18, .62), .8 * ease(.9, 1, datang))
            q[15:18] = lerp(q[15:18], c + V(.22, .18, .62), .8 * ease(.9, 1, datang))
            q[12:15] = lerp(q[12:15], c + V(-.20, .50, .78), beri)
            q[15:18] = lerp(q[15:18], c + V(.20, .50, .78), beri)
            if n == "sigrid":
                q[18:21] = unit(V(.3, .2, 1))
            return q
        sd = .9 * (1 - lega)
        if n == "nib":
            goyang = .03 * sin(19 * T) * denyut(90.6, 93.2, T)
            _nib(m, T, o + V(goyang, 0, 0), yaw, h, T, dict(telinga=.95 - .6 * lega, sedih=sd, marah=0, mata=1.15, senyum=-.35 + 1.0 * lega, tunduk=.20 - .62 * ease(90.3, 90.9, T) * (1 - ease(93.0, 93.6, T)), buka=.95 * bicara(T) if 90.8 < T < 93.0 else .05 + .3 * lega), v=v)
            if T < 97.6:                                                       # air mata
                for d in (-1, 1):
                    t = (.55 * T + .5 * (d > 0)) % 1
                    f = rot(yaw) @ V(.17 * d, 1.18 - .30 * t, .46)
                    m.ball(o + V(goyang, 0, 0) + f, .035 * (1 - .3 * t), PIJAR, 4, n=8, m=6)
        elif n == "raiga":
            hewan(m, T, n, o, yaw, h, None, dict(sedih=sd, mata=.95, senyum=.4 * lega, cakar=.01, listrik=0, tunduk=.25 * (1 - lega)), v=v, sela=0)
        elif n == "brug":
            hewan(m, T, "orc", o, yaw, h, None, dict(rupa=0, kulit=ZAITUN, kain=BATA, cat=KERTAS, mata=.9, cahaya=3, tunduk=.25 * (1 - lega)), 0, v, 1.22, sela=0)
        elif n == "sigrid":
            w_, rig = pose(h)
            sigrid(m, T, o, yaw, v(w_.copy()), senjata=0, r=dict(kepak=-.5, sayap=.7, sedih=sd, marah=0, senyum=.4 * lega, tunduk=.2 * (1 - lega), perisai=0), rig=rig)
        else:
            orang(m, T, n, o, yaw, h, None, dict(sedih=sd, marah=0, mata=1.0, senyum=-.2 + .7 * lega, tunduk=.28 * (1 - lega)), 0, None, v, sela=0)


def ayun15g_(m, T):
    NAMA_K[0] = "ayun15g_"
    k = ease(94.5, 96.8, T) * (1 - ease(98.6, 99.8, T))
    suasana(m, T, tuple(DN + V(0, .8, 0)), .015 + .06 * k, 0.0)
    kubah(m, 5)
    hidup = ease(97.15, 97.75, T)
    mata = lerp(.02, .95, hidup) * (1 - .9 * denyut(97.9, 98.1, T))
    senyum = lerp(-.25, .55, ease(98.0, 98.8, T))
    h = V(0, .55, 0)
    tangan = (DN + V(-.10, .45 + .1 * ease(98.6, 99.4, T), .02), DN + V(.10, .47 + .1 * ease(98.6, 99.4, T), -.02)) if T > 97.4 else None
    rebah_dua(m, T, (mata, mata), 0, None, (.95 * bicara(T) if 99.1 < T < 100.2 else .03, .95 * bicara(T) if 97.9 < T < 99.1 else .03), (.38 * ease(97.6, 98.2, T), -.38 * ease(97.6, 98.2, T)), (.3 * (1 - hidup) + .15, .3 * (1 - hidup)), 1.0, 0.0, senyum, 0.0, .9 * denyut(95.6, 98.0, T))
    q = np.random.default_rng(1572).random((4, 24))                            # napas terakhir yang makin tipis
    t = (.42 * T + q[0]) % 1
    s = 1 - .92 * ease(87.6, 90.6, T) + .9 * ease(96.8, 97.6, T)
    z = DN + np.stack((np.where(q[1] > .5, .92, -.92) + .10 * (q[2] - .5), .78 + .9 * t, .35 * (q[3] - .5)), 1)
    bara(m, z, .035 * s * np.sin(pi * t), 7, False)
    if T > 97.7:                                                               # setitik air mata Ren
        t = np.clip((T - 98.0) / 1.6, 0, 1)
        m.ball(DN + V(-1.28 - .10 * t, .70 - .14 * t, -.12), .042 * ease(97.7, 98.2, T), PIJAR, 4, n=9, m=7)
    pemimpin15(m, T)
    kerumun15(m, T)
    salju_turun(m, T, DN, 20, 150, .10, 13)
    selubung(m, T, 84.15, 85.1, False, (KERTAS, 28, KERTAS, KERTAS))


def _kam_g15():
    return kam13(*[(t, DN + V(*q), *a) for t, q, *a in (
        (84.1, (0, .6, 0), 74, 6.4, 15, 60, 6),
        (85.6, (0, .6, 0), 88, 4.2, 9.0, 58, 3),
        (87.4, (0, .6, 0), 106, 2.9, 5.0, 56, 0),
        (89.2, (0, .6, 0), 128, 2.9, 3.5, 56, 0),
        (90.6, (-.3, .85, .8), 150, 4.4, 2.1, 56, 0),
        (91.6, (-.4, 1.0, 1.1), 168, 4.7, 1.2, 55, 0),
        (92.9, (-.4, 1.0, 1.1), 184, 4.5, 1.3, 56, 0),
        (94.0, (0, 1.0, 0), 200, 7.0, 3.6, 64, 0),
        (95.2, (0, 1.0, 0), 214, 10.4, 7.0, 70, 0),
        (96.4, (0, .8, 0), 226, 6.8, 6.6, 64, 0),
        (97.4, (0, .6, 0), 238, 2.7, 4.5, 56, 0),
        (98.6, (0, .6, 0), 250, 2.2, 3.9, 55, 0),
        (99.7, (0, .7, 0), 262, 2.9, 4.5, 58, 0),
        (100.4, (0, 1.4, 0), 278, 8.4, 9.0, 68, 0),
        (101.0, (0, 2.0, 0), 288, 13, 13, 72, 0))], sigma=.42)


SHOTS += (bidik("ayun15g_", _kam_g15(), "fajar15", tuple(DN), 24, .05),)


@di_efek
def e_ayun15g_(T, eye):
    c = DN + V(0, .7, 0)
    k = denyut(94.8, 98.0, T)
    d = X.suar_diam(c, 1.7 * k + .01, X.EMAS_, .40 * k, 0) if k > .02 else []
    d += X.cincin_suar(DN + V(0, .1, 0), T - 96.9, 14, X.EMAS_, 1.4, .03, V(0, 1, 0)) + X.cincin_suar(DN + V(0, .1, 0), T - 97.15, 26, X.EMAS_, 1.6, .02, V(0, 1, 0))
    return d


# ############################################################ BABAK F: jembatan baru, bertahun-tahun kemudian (100.8 - 115.3)
DUDUK = V(BKT[0], 0, BKT[2])


def anak15(m, T):
    """Dua anak beda ras membagi satu tali merah menjadi dua."""
    y = Y_JEMB(0) - .02
    potong = 104.92
    ov = ease(potong, potong + .5, T)
    j_ = ease(106.9, 107.5, T)                                                 # kelingking terangkat
    o1, o2 = JN + V(-.62, y, .4), JN + V(.62, y, .4)
    t1 = JN + V(-.33 - .10 * ov, y + .98 + .10 * ov, .78)
    t2 = JN + V(.33 + .10 * ov, y + .98 + .10 * ov, .78)
    lompat = .16 * abs(sin(6.2 * T)) * ease(108.5, 108.8, T)

    def v1(q):
        q = q.copy()
        c = q[0:3]
        q[12:15] = tangan_ke(q.copy(), o1, 1.25, .70, t1, kanan=False)[12:15]
        q[15:18] = lerp(tangan_ke(q.copy(), o1, 1.25, .70, t1 + V(.04, .02, -.08), kanan=True)[15:18], c + V(.34, 1.22, .62), j_)
        return q
    ngomong = .95 * bicara(T) if 105.9 < T < 108.8 else 0
    orang(m, T, "ren_kecil", o1 + V(0, lompat, 0), 1.25, cuplik("Idle_Loop", 1.2 * T), None, dict(mata=1.15, marah=0, senyum=.55, buka=max(ngomong, .04), toleh=.18 * ease(105.6, 106.2, T), tali=0), 0, .70, v1, sela=0)

    def v2(q):
        q = q.copy()
        c = q[0:3]
        k = denyut(104.45, 105.35, T)
        q[12:15] = lerp(tangan_ke(q.copy(), o2, -1.25, .60, t2 + V(-.04, .02, -.08), kanan=False)[12:15], c + V(-.34, 1.22, .62), j_)
        q[15:18] = tangan_ke(q.copy(), o2, -1.25, .60, t2, kanan=True)[15:18]
        return q
    _nib(m, T, o2 + V(0, .16 * abs(sin(6.2 * T + 1)) * ease(108.5, 108.8, T), 0), -1.25, cuplik("Idle_Loop", 1.2 * T + .7), T, dict(telinga=.10, sedih=0, marah=0, mata=1.25, senyum=.6, buka=.5 * denyut(104.4, 105.0, T) + .04, kulit=SAGE, kain=TOSCA, tunduk=.22 * denyut(104.3, 105.0, T)), s=.60, v=v2)
    # tali merah: utuh lalu terpotong; sisanya melingkar di pergelangan
    n = 12
    if T < potong:
        q = [lerp(t1, t2, u) - V(0, (.14 - .12 * ease(104.0, 104.8, T)) * 4 * u * (1 - u), 0) for u in np.linspace(0, 1, n)]
        for a, b in zip(q, q[1:]):
            m.rod(a, b, .030, CAT, MERAH, 7)
            m.rod(a, b, .042, 3, 0, 7)
        for a, d in ((t1, -1), (t2, 1)):
            for i in range(5):
                m.rod(a + V(.03 * i * d, -.07 * i, .02), a + V(.03 * (i + 1) * d, -.07 * (i + 1), .02 + .02 * sin(3 * T + i)), .028, CAT, MERAH, 6)
    else:
        for a, d in ((t1, 1), (t2, -1)):
            f = [a + V(d * .30 * u * (1 - .75 * ov), -.42 * u * ov - .02 * u, .05 * sin(3 * T + 5 * u) * u) for u in np.linspace(0, 1, 8)]
            for x, z in zip(f, f[1:]):
                m.rod(x, z, .030, CAT, MERAH, 7)
                m.rod(x, z, .042, 3, 0, 7)


def tua15(m, T):
    """Dua sahabat tua duduk di bawah sakura, memandang jembatan."""
    c = di_jn([DUDUK])[0]
    yaw = float(np.arctan2(-DUDUK[0], -DUDUK[2]))
    R = rot(yaw)
    kotak(m, c + R @ V(0, .42, 0), (2.7, .16, .85), CAT, COKELAT, R, .03)
    for d in (-1, 1):
        kotak(m, c + R @ V(1.05 * d, .16, 0), (.16, .5, .7), CAT, 14, R, .02)
    for n, d in (("ren", -1), ("kaito", 1)):
        o = c + R @ V(.62 * d, -.10, .06)

        def v(q, d=d):
            q = q.copy()
            p = q[0:3]
            i = 12 if d > 0 else 15
            j = 27 - i
            q[i:i + 3] = p + V((-.38 if i == 12 else .38), .12, .46)
            q[j:j + 3] = p + V((-.36 if j == 12 else .36), .10, .44)
            if d < 0:                                                          # Ren mengangkat cangkir
                q[12:15] = p + V(-.22, .42 + .30 * denyut(111.6, 113.6, T), .50)
            return q
        w = orang(m, T, n, o, yaw + (.16 * d * -1), cuplik("Sitting_Idle_Loop", .6 * T + d), None, dict(mata=.62, marah=0, senyum=.85, sedih=.1, rambut=UBAN if d < 0 else KERTAS, tunduk=.04, toleh=-.30 * d * denyut(111.9, 114.6, T)), 0, 1.05, v, sela=0)
        if w is None:
            continue
        # janggut tua: mengikuti kepala
        H = R @ rot(-.16 * d) @ rot(-.30 * d * denyut(111.9, 114.6, T))
        k = KEPALA15.get(n)
        if k is not None:
            for i in range(5):
                x = (i - 2) * .115
                tanduk(m, k + H @ V(x, -.26 - .02 * abs(i - 2), .38 - .05 * abs(i - 2)), unit(H @ V(.10 * (i - 2), -1, .12)), V(0, 0, 0), (.50 - .09 * abs(i - 2)) * (1.0 if d < 0 else .8), .085, KERTAS, 6, 7, .014)
            for e in (-1, 1):
                m.rod(k + H @ V(.04 * e, -.13, .52), k + H @ V(.24 * e, -.19, .46), .040, CAT, KERTAS, 7)
    q = c + R @ V(-.62 - .24, .95 + .30 * denyut(111.6, 113.6, T), .60)
    putar(m, q, [.02, .085, .10, .09], [-.07, -.07, .07, .075], CAT, TOSCA, garis=.012, n=13)
    for i in range(4):
        t = (.5 * T + .25 * i) % 1
        m.ball(q + V(.04 * sin(6 * t + i), .12 + .4 * t, 0), .035 * sin(pi * t), CAT, 28, n=7, m=5)
    t = c + R @ V(0, .56, .12)                                                 # tali merah tua di antara mereka
    for a, b in zip(*(lambda z: (z, z[1:]))([t + R @ V(-.32 + .64 * u, .05 * sin(9 * u), .10 * sin(5 * u)) for u in np.linspace(0, 1, 12)])):
        m.rod(a, b, .026, CAT, MERAH, 6)


KEPALA15 = {}


def _kepala_tua(n, d, T):
    c = di_jn([DUDUK])[0]
    yaw = float(np.arctan2(-DUDUK[0], -DUDUK[2]))
    o = c + rot(yaw) @ V(.62 * d, -.10, .06)
    w, rig = pose(cuplik("Sitting_Idle_Loop", .6 * T + d))
    B, H = rig["B"], rig["H"]
    k = w[0:3] + B @ V(0, 1.18, .02) + H @ V(0, .36, .05)
    return o + 1.05 * (rot(yaw - .16 * d) @ (k - V(0, 1.35, 0)) + V(0, 1.35, 0))


@lru_cache(None)
def _warga15():
    r = np.random.default_rng(1580).random((8, 700))
    d = np.where(r[0] < .5, -1, 1)
    x, z = d * (14.5 + 26 * r[1]), 9 - 36 * r[2]
    p = di_jn(np.stack((x, 0 * x, z), 1))
    ok = _bebas_kamera(p, "ayun15h_", 100.9, 109.6, 3.0, .6, 6.0, 9.0) & ~((np.abs(z) < 4.4) & (np.abs(x) < 16.5)) & (np.hypot(x - BKT[0], z - BKT[2]) > 17)
    for a, b in ((21, -13), (31, -20), (24, -31), (43, -12), (-40, -13), (-52, -22), (52, -30)):
        ok &= np.hypot(x - a, z - b) > 5.4
    pil = []
    for b in np.flatnonzero(ok):
        if all(np.hypot(*(p[b] - p[c])[[0, 2]]) > 1.9 for c in pil):
            pil.append(b)
        if len(pil) == 170:
            break
    return p[pil], r[:, pil]


def warga15(m, T):
    """Delapan suku tinggal bersama: ada yang berjalan, ada yang bersorak."""
    p, r = _warga15()
    n = len(p)
    j = np.arange(n) % 8
    jalan = r[3] < .5
    yaw = np.where(jalan, 6.28 * r[4], np.arctan2(JN[0] - p[:, 0], 4 + JN[2] - p[:, 2]))
    s = 1.15 * (T - 108) * jalan
    q = p + np.stack((s * np.sin(yaw), 0 * s, s * np.cos(yaw)), 1) * .55
    q = di_jn(q - JN)
    ok = np.abs(q[:, 0] - JN[0]) > 13.6
    for g, w in (("diam", ~jalan), ("jalan", jalan)):
        for a in range(7):
            i = ok & w & (j == a)
            if i.any():
                if a == 5:
                    pasukan(m, q[i] + V(0, 1.6, 0), yaw[i], .1, T, "terbang", 5, 1.1, 9.0, 0.0, 3.0)
                else:
                    bala7(m, SUKU7[a], q[i], yaw[i], g, T, 90 + a, 10.0, 2.6)
        i = ok & w & (j == 7)
        if i.any():
            bala(m, "goblin", q[i], yaw[i], "kosong" if g == "diam" else "kosong", T, 98, None, 10.0, 2.6)


def layang15(m, T):
    """Layang-layang delapan warna di atas lembah."""
    for i in range(8):
        a = 2.4 * i
        c = JN + V(24 + 30 * sin(a) + 3 * sin(.5 * T + i), 21 + 5 * sin(1.7 * i) + 1.4 * sin(.8 * T + 2 * i), -34 + 24 * cos(a))
        if np.linalg.norm(c - m.eye) < 6 or np.hypot(c[0] - JN[0] - BKT[0], c[2] - JN[2] - BKT[2]) < 24:
            continue
        w = (MERAH, NAVY, KUNING, HIJAU, BATA, KERTAS, 15, TOSCA)[i]
        R = rot(.5 * sin(.6 * T + i)) @ tilt(-.35) @ roll(.25 * sin(.9 * T + i))
        q = np.array([[c + R @ V(0, 1.7, 0), c + R @ V(1.2, .4, 0)], [c + R @ V(-1.2, .4, 0), c + R @ V(0, -1.9, 0)]])
        for z in (q, q[:, ::-1]):
            m.add(z, CAT, w, np.broadcast_to(R @ V(0, 0, 1 if z is q else -1), z.shape), z, False)
        t = [c + R @ V(0, -1.9, 0) - V(.35 * sin(2 * T + .9 * k + i), .55 * k, 0) for k in range(8)]
        for x, y in zip(t, t[1:]):
            m.rod(x, y, .06, CAT, w, 4)


ND = Naga([(99.5, -70, 26, -70), (101.0, -36, 22, -52), (102.4, -8, 17, -34), (103.6, 18, 15, -30), (105, 44, 22, -44), (107, 30, 34, -84), (109, -20, 36, -96), (111, -70, 32, -60), (112.4, -58, 28, -4), (113.6, -24, 23, 20), (115.0, 14, 21, 14), (116.4, 48, 27, -8)], 4, 1.35, 30.0)


def ayun15h_(m, T):
    NAMA_K[0] = "ayun15h_"
    langit9(m, T, tuple(JN + V(0, 4, 0)), .01, 0.0)
    ND.gambar(m, T, JN, .25 + .1 * sin(2 * T), .8)
    if T < 111.0:
        anak15(m, T)
    for n, d in (("ren", -1), ("kaito", 1)):
        KEPALA15[n] = _kepala_tua(n, d, T)
    if T > 100:
        tua15(m, T)
    warga15(m, T)
    layang15(m, T)
    for i in range(8):                                                         # delapan panji di kedua ujung jembatan
        d = -1 if i < 4 else 1
        c = di_jn([(d * (15.2 + 2.6 * (i % 4)), 0, -4.8 - .9 * (i % 4))])[0]
        if np.linalg.norm(c + V(0, 4, 0) - m.eye) > 5:
            panji7(m, c, T, i % 7, 6.4, 1.25, i) if i < 7 else panji10(m, c, T, 1, 6.4, 1.25, i)
    q = np.random.default_rng(1581).random((5, 150))                           # kelopak sakura
    t = (.13 * T * (.7 + .6 * q[0]) + q[1]) % 1
    pusat = lerp(V(0, 5, 0), di_jn([DUDUK])[0] - JN + V(0, 5, 0), ease(108.8, 110.6, T))
    p = JN + pusat + np.stack((30 * (q[2] - .5) + 9 * t + .5 * np.sin(6 * t + 9 * q[3]), 7 - 14 * t, 24 * (q[4] - .5) + .6 * np.cos(5 * t + 7 * q[3])), 1)
    for i in range(150):
        if np.linalg.norm(p[i] - m.eye) > 1.4:
            s = .075 * sin(pi * t[i]) ** .5
            bola(m, p[i], V(s, .25 * s, .75 * s), CAT, rot(3 * T + i) @ tilt(2.4 * T + i), 0, (MERAHMUDA, KERTAS, MAWAR)[i % 3], 7, 5)
    selubung(m, T, 100.8, 101.35, False, (KERTAS, 28, MERAHMUDA, KERTAS))


def _kam_h15():
    c = di_jn([DUDUK])[0] - JN
    a = float(np.rad2deg(np.arctan2(-DUDUK[0], -DUDUK[2])))
    return kam13(*[(t, JN + V(*q), *k) for t, q, *k in (
        (100.7, (4, 8, -10), -46, 36, 13, 72, 0),
        (101.6, (2, 5.6, -5), -34, 23, 7, 70, 0),
        (102.7, (0, 3.6, 0), -20, 9.5, 1.8, 62, 0),
        (103.8, (0, 3.15, .4), -16, 5.0, .5, 55, 0),
        (105.3, (0, 3.15, .4), -22, 4.5, .3, 54, 0),
        (106.8, (0, 3.2, .4), 6, 4.4, .2, 54, 0),
        (108.3, (0, 3.3, .3), 22, 5.4, .3, 56, 0),
        (109.1, (-6, 6.5, -7), 28, 15, 1.0, 66, 0),
        (109.9, (-19, 11, -26), 32, 18, 1.0, 68, -2),
        (110.6, (c[0], c[1] + 1.8, c[2]), a + 6, 10.5, .4, 60, 0),
        (111.6, (c[0], c[1] + 1.55, c[2]), a - 8, 6.4, .2, 54, 0),
        (112.5, (c[0], c[1] + 1.65, c[2]), a - 34, 7.0, .5, 56, 0),
        (113.1, (c[0] * .97, c[1] + 1.8, c[2] * .97), a - 84, 9.0, 1.2, 60, 0),
        (113.7, (c[0] * .95, c[1] + 1.6, c[2] * .95), a - 128, 11.5, 2.2, 62, 0),
        (114.3, (c[0] * .82, c[1] + .7, c[2] * .82), a - 163, 18, 4.0, 64, 0),
        (115.6, (c[0] * .70, c[1] - .4, c[2] * .70), a - 176, 25.5, 6.0, 64, 0))], sigma=.42)


SHOTS += (bidik("ayun15h_", _kam_h15(), "siang15", tuple(JN + V(-10, 2, -14)), 60, .05),)


ISI = {s.name: globals()[s.name] for s in SHOTS}


def animate(m, t):
    ISI[m.shot](m, waktu(m.shot, t - GESER[m.shot]))


_BATAS = sorted((s.start if hasattr(s, "start") else s[1], s.name) for s in SHOTS)


def _efek(t, eye):
    n = [b for a, b in _BATAS if a <= max(t, 0) + 1e-6][-1]                    # sampel kabur gerak gambar pertama bisa jatuh sebelum detik 0
    t = max(t, 0)
    return EFEK[n](waktu(n, t - GESER[n]), eye) if n in EFEK else []


X.pasang(_efek)
LONCAT_WAKTU = ("ayun15g_",)                                                # danau yang sama, tetapi malam sudah berganti fajar
CUES = [(11.4, "thump"), (36.82, "thump"), (42.08, "thump"), (43.58, "crack"), (43.58, "thump"), (48.25, "thump"), (51.25, "thump"), (52.04, "thump"), (54.65, "thump"), (58.42, "thump"), (60.25, "thump"), (61.3, "thump"), (62.32, "thump"), (63.03, "crack"), (63.03, "thump"), (66.3, "crack"), (66.3, "thump"), (74.13, "crack"), (74.13, "thump"), (83.7, "thump"), (85.15, "thump"), (86.45, "crack"), (86.45, "thump")]   # ski, wind, rumble tidak dipakai (desis)


scene = Scene(length=120.0, fps=30, music=0.0, audio_start=0, shots=SHOTS, world=dunia, animate=animate, cast=tuple(K_.SPEC[k] for k in ("ren", "kaito", "guru", "lin")), shader=(Path(__file__).resolve().parent / "salju.glsl").read_text(encoding="utf-8"), cues=CUES)
