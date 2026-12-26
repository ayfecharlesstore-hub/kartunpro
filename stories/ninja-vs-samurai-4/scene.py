"""The Last War Between Ninja and Samurai (Part 4): sembilan jenderal tumbang, raja iblis disegel dengan yin-yang, tetapi mahkotanya pecah menjadi tujuh dosa besar. Cerita fiksi, serius, penuh aksi.
Tempat: medan abu dan takhta (-1000,0,0), kenangan danau (1000,0,0), wilayah monster (0,0,-1000)."""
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
from jepang import kerumunan as gerombolan  # noqa: E402
from scipy.interpolate import PchipInterpolator  # noqa: E402

SUNS.update(rawa=((-0.45, 0.50, 0.74), 0.15, 0.70), rawa_=((0.40, 0.50, -0.76), 0.15, 0.70), fajar4=((0.50, 0.46, 0.73), 0.30, 0.0), neraka=((-0.30, 0.42, 0.86), 0.55, 0.0), neraka_=((0.30, 0.42, -0.86), 0.55, 0.0), kuil=((0.46, 0.62, 0.64), 0.30, 0.0), kuil_=((-0.46, 0.62, -0.64), 0.30, 0.0), abu=((-0.42, 0.50, 0.75), 0.30, 0.30), abu_=((0.42, 0.50, -0.75), 0.30, 0.30), danau=((-0.35, 0.55, 0.76), 0.10, 0.52), danau_=((0.35, 0.55, -0.76), 0.10, 0.52), gugur=((-0.48, 0.42, 0.77), 0.62, 0.0), gugur_=((0.48, 0.42, -0.77), 0.62, 0.0), malam=((0.36, 0.55, 0.75), 0.0, 0.94), malam_=((-0.36, 0.55, -0.75), 0.0, 0.94), fajar=((0.62, 0.34, 0.70), 0.45, 0.30))
DN = DM = AB = V(-1000.0, 0, 0)                                                # semua pertarungan terjadi di medan abu
KL, MN = V(0, 0, 1000.0), V(0, 0, -1000.0)
BARAT, TIMUR = -pi / 2, pi / 2


# pemangkasan jeda (detik cerita yang dibuang tepat sebelum sebuah adegan) dan tambahan waktu untuk pertarungan
PANGKAS = {}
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
# ============================================================ dunia dan tempat
TAKHTA = V(0, 0, -62.0)
HITAM_ = NAVY
BR = 10.0                                                                      # besar Raja Iblis; tingginya sekitar 36
RJ = DM + V(0, 0, -24.0)                                                       # tempat Raja Iblis berdiri saat bertarung
LAMBAT = {}


def takhta_batu(m, c0):
    for j in range(7):                                                         # undakan takhta
        kotak(m, c0 + TAKHTA + V(0, 1.1 + 2.2 * j, 1.8 * (6 - j) - 6), (46 - 4.6 * j, 2.2, 34 - 3.6 * j), CAT, ARANG if j % 2 else HITAM_, garis=.18)
    c = c0 + TAKHTA + V(0, 15.4, -8)
    kotak(m, c + V(0, 9, -5.2), (17, 24, 2.4), CAT, HITAM_, garis=.2)
    for d in (-1, 1):
        kotak(m, c + V(8.6 * d, 3.6, 1.0), (2.8, 7.2, 12), CAT, HITAM_, garis=.2)
        for j in range(4):
            tanduk(m, c + V((3.0 + 2.6 * j) * d, 20 - 3.2 * j, -5.2), unit(V(.30 * d + .10 * j * d, 1, 0)), V(.12 * d, 0, 0), 13 - 1.6 * j, 1.3, BATA if j % 2 else ARANG, 7, 9, .16)
    tanduk(m, c + V(0, 20, -5.2), V(0, 1, 0), V(0, 0, 0), 17, 1.5, BATA, 7, 9, .16)


def duri_batu(m, c0, benih=3, n=46, depan=1):
    r = np.random.default_rng(benih).random((4, n))
    for j in range(n):
        a = 2 * pi * r[0, j]
        R = 74 + 90 * r[1, j]
        if abs(sin(a)) < .20 and cos(a) > 0 and depan:                         # lorong masuk pasukan
            continue
        tanduk(m, c0 + V(R * sin(a), -2, R * cos(a)), unit(V(.35 * (r[2, j] - .5), 1, .35 * (r[3, j] - .5))), V(.3 * (r[3, j] - .5), 0, 0), 18 + 34 * r[2, j], 4.5 + 3 * r[3, j], ARANG, 7, 9, .35)


@lru_cache(None)
def _pedang_mati(j):
    """Pedang tertancap di abu: patah, miring, katana atau pedang lurus."""
    r = np.random.default_rng(j + 5).random(5)
    D = -unit(V(.8 * (r[0] - .5), 1, .8 * (r[1] - .5)))
    def f(m):
        L = 1.9 if j % 3 else 1.1
        o = V(0, -.15, 0) - D * 0
        a = o - D * L                                                          # gagang di atas
        s = unit(np.cross(D, V(.2, 0, 1)))
        m.rod(a - .40 * D, a, .050, CAT, ARANG, 6)
        m.rod(a - .02 * D, a + .05 * D, .13, CAT, EMAS if j % 2 else TOSCA, 8)
        q = [a + .05 * D - .055 * s, a + L * D - .05 * s, a + L * D + .05 * s, a + .05 * D + .055 * s]
        segi(m, np.array(q), CAT, PERAK, .02)
        segi(m, np.array(q[::-1]), CAT, PERAK, 0)
        if j % 4 == 0:                                                         # sobekan kain klan tersangkut
            w = MERAH if j % 8 else TOSCA
            segi(m, np.array([a + .1 * D, a + .1 * D + V(.55, -.08, .1), a + .1 * D + V(.62, -.42, .12), a + .1 * D + V(.05, -.30, 0)]), CAT, w)
            segi(m, np.array([a + .1 * D, a + .1 * D + V(.55, -.08, .1), a + .1 * D + V(.62, -.42, .12), a + .1 * D + V(.05, -.30, 0)])[::-1], CAT, w)
    return Cetakan(f)


@lru_cache(None)
def _gugur_cetak(gaya, j):
    """Prajurit yang gugur, terbaring; sederhana, untuk kejauhan."""
    r = np.random.default_rng(j + 31).random(6)
    v = SIKAP["rebah"].copy()
    v[12:15] = (-.75 - .2 * r[0], 1.2 + .9 * r[1], .1)
    v[15:18] = (.70 + .2 * r[2], 1.1 + 1.0 * r[3], .1)
    v[6] -= .2 * r[4]
    def f(m):
        n0 = len(m.v)
        from pejuang import _jauh
        _jauh(m, v, gaya)
        Q = tilt(-pi / 2 if j % 3 else pi / 2)
        for i in range(n0, len(m.v)):
            z = m.v[i] = np.array(m.v[i], "f4")
            z[:, :3] = (z[:, :3] - V(0, 1.4, 0)) @ Q.T + V(0, .42, 0)
            z[:, 3:6] = z[:, 3:6] @ Q.T
    return Cetakan(f)


KOSONG = ((9, 25, 5.0), (8, 31, 5.0), (6, 37, 5.0), (5, 28, 4.0), (4.5, 19, 5.5), (11, 8, 6.0), (8, 14, 5.0), (17, 7, 6.0), (0, -12, 17.0), (0, 6, 7.0), (0, 14, 6.0), (-3.2, -3.4, 2.4), (0, 23, 6.0), (0, -30, 14.0), (14, -2, 6), (-14, -2, 6), (20, -14, 6), (-20, -14, 6))
PASANG = AB + V(0, 0, 0)                                                       # samurai dan ninja yang saling menolong di danau


def medan_abu(m):
    """Medan perang sesudah semalam."""
    bidang(m, AB, 330, ABU_T)
    duri_batu(m, AB)
    r = np.random.default_rng(8).random((4, 5200))
    R = 3.0 + 97 * r[0] ** .72
    a = 2 * pi * r[1]
    p = np.stack((R * np.sin(a), 0 * R, 12 + R * np.cos(a)), 1)
    ok = p[:, 2] > -40
    for x, z, k in KOSONG:
        ok &= np.hypot(p[:, 0] - x, p[:, 2] - z) > k
    p, r = p[ok], r[:, ok]
    for j in range(12):
        i = np.arange(len(p)) % 12 == j
        _pedang_mati(j).taruh(m, AB + p[i], 2 * pi * r[2][i], 1.05 + .55 * r[3][i])
    r = np.random.default_rng(18).random((4, 260))
    R = 9 + 74 * np.sqrt(r[0])
    a = 2 * pi * r[1]
    p = np.stack((R * np.sin(a), 0 * R, 10 + R * np.cos(a)), 1)
    ok = p[:, 2] > -36
    for x, z, k in KOSONG:
        ok &= np.hypot(p[:, 0] - x, p[:, 2] - z) > k + 2.2
    p, r = p[ok], r[:, ok]
    for j in range(8):
        i = np.arange(len(p)) % 8 == j
        _gugur_cetak("sam" if j % 2 else "nin", j).taruh(m, AB + p[i], 2 * pi * r[2][i], 1.05)
    for x, z, k, h in ((-26, -3, 1, 6.5), (27, 3, 0, 7.5), (-18, 19, 0, 7), (18, 22, 1, 6.5), (-34, -18, 1, 9), (35, -16, 0, 9)):
        m.rod(AB + V(x, -.2, z), AB + V(x + .9, h * .72, z + .6), .10, CAT, COKELAT, 7)                                                            # tiang panji patah
        m.rod(AB + V(x, -.2, z), AB + V(x + .9, h * .72, z + .6), .14, 3, 0, 7)


# ------------------------------------------------------------ kuil
def kuil(m):
    bidang(m, KL + V(0, -30, 0), 330, AWAN)
    r = np.random.default_rng(12).random((5, 40))
    for j in range(30):                                                        # pilar-pilar batu di sekeliling
        a = 2 * pi * (j + .7 * r[0, j]) / 30
        R = 62 + 130 * r[1, j] ** 1.2
        if cos(a) > 0 and abs(sin(a)) < .42:                                 # sisi timur terbuka untuk matahari terbit
            continue
        if j % 5 == 0:
            R = 50 + 10 * r[1, j]
        tiang_batu(m, KL + V(R * sin(a), -36, R * cos(a)), 7 + 9 * r[2, j], 30 + 46 * r[3, j], j, 3)
    tiang_batu(m, KL + V(0, -40.6, 0), 24.0, 40, 77, 0, False)                          # gunung kuil
    # pelataran batu bertanda yin-yang
    putar(m, KL + V(0, -.62, 0), [.1, 24.6, 24.6, 24.0, 24.0, .1], [-1.6, -1.6, .10, .12, .60, .60], CAT, ABU, garis=.10, n=61)
    putar(m, KL + V(0, -.02, 0), [.1, 23.6, 23.9], [.0, .0, -.05], CAT, KREM, garis=0, n=61)
    taiji(m, KL + V(0, .02, 0), up, 11.5, 1, 0, atas=(0, 0, -1))
    for j in range(40):                                                        # pagar batu
        a = 2 * pi * j / 40
        if abs(sin(a)) < .22 and cos(a) > 0:
            continue
        c = KL + 23.3 * V(sin(a), 0, cos(a))
        kotak(m, c + V(0, .75, 0), (.55, 1.5, .55), CAT, KERTAS, rot(a), .04)
        bola(m, c + V(0, 1.65, 0), V(.34, .30, .34), CAT, garis=.03, v=MERAH, n=11, b=8)
        b = 2 * pi * (j + 1) / 40
        if abs(sin(b)) < .22 and cos(b) > 0:
            continue
        e = KL + 23.3 * V(sin(b), 0, cos(b))
        for h in (.55, 1.15):
            m.rod(c + V(0, h, 0), e + V(0, h, 0), .11, CAT, MERAH, 7)
            m.rod(c + V(0, h, 0), e + V(0, h, 0), .15, 3, 0, 7)
    # aula utama di belakang
    o = KL + V(0, 0, -17.5)
    kotak(m, o + V(0, .45, -1), (22, .9, 9.6), CAT, ABU, garis=.06)
    dinding_(m, o + V(0, 3.5, -1.6), (16, 5.2, 6), eye3, 7)
    for x in (-9.4, -5.6, 5.6, 9.4):
        putar(m, o + V(x, .9, 2.8), [.55, .55, .42, .42, .02], [0, .3, .4, 5.6, 5.61], CAT, MERAH, garis=.05, n=15)
    for x in (-3.0, 3.0):
        putar(m, o + V(x, .9, 2.8), [.55, .55, .42, .42, .02], [0, .3, .4, 5.6, 5.61], CAT, MERAH, garis=.05, n=15)
    kotak(m, o + V(0, 3.2, 1.55), (4.6, 4.6, .2), CAT, BATA, garis=.05)
    atap(m, o + V(0, 6.6, -.4), 25.5, 13.5, 3.6, eye3, 0, punggung=.62)
    dinding_(m, o + V(0, 11.0, -.8), (11.5, 2.4, 4.6), eye3, 5)
    atap(m, o + V(0, 12.2, -.8), 17.5, 10.5, 3.8, eye3, 0, punggung=.55)
    kotak(m, o + V(0, 5.6, 3.25), (3.6, 1.2, .2), CAT, EMAS, garis=.05)
    v, i = bentuk("pagoda")
    tempelkan(m, v, i, KL + V(-33, -9, -24), eye3, 1.15)
    tiang_batu(m, KL + V(-33, -46, -24), 12.5, 37, 78, 2)
    G = KL + V(13.5, 3.4, -8.5)
    gong(m, V(0, 0, 0) + G, 1.9)
    rangka_gong(m, G, 1.9)
    for a in (.62, -.62, 2.3, -2.3, 1.45, -1.45):
        lentera(m, KL + 20.4 * V(sin(a), 0, cos(a)), 1.25)
    for x, z, h, b in ((-19, -9, 8, 1), (19.5, -3, 6.5, 2), (-20, 5, 5.5, 3), (17.5, 9.5, 5, 4)):
        pinus(m, KL + V(x, 0, z), h, b)
    # tebing dengan air terjun beku, di kiri
    c = KL + TEBING
    for x, z, rr, h, b in ((0, -9, 11, 41, 81), (-11, -4, 8, 34, 82), (11.5, -5, 8, 37, 83)):
        tiang_batu(m, c + V(x, -30, z), rr, h, b, 2)
    putar(m, c + V(0, -1.2, 4), [.1, 9.0, 9.4, 8.8, .1], [0, 0, .6, 1.15, 1.18], CAT, ABU, garis=.08, n=41)
    r = np.random.default_rng(4).random((4, 60))
    for j in range(60):                                                        # tirai es
        x = 5.4 * (2 * r[0, j] - 1)
        L = 5.5 + 7.5 * r[1, j] * (1 - .5 * abs(x) / 5.4)
        kristal(m, c + V(x, 13.2 + .8 * r[2, j], 1.15 + .9 * r[3, j] - .10 * abs(x)), V(.02 * (r[2, j] - .5), -1, 0), L, .34 + .32 * r[3, j], 0, .035)
    for j in range(9):
        x = -4.8 + 1.2 * j
        kristal(m, c + V(x, -.1, 2.4 + .5 * sin(3 * j)), unit(V(.1 * sin(2 * j), 1, .1)), 1.1 + .9 * abs(sin(2.3 * j)), .30, 0, .03)
    putar(m, c + V(0, -.05, 4.6), [.02, 2.2, 2.4, 2.1, .02], [0, 0, .25, .55, .56], CAT, BESI, garis=.05, n=21)                                      # batu duduk
    # serambi bara, di kanan
    c = KL + BARA
    tiang_batu(m, c + V(0, -41, 0), 14, 40.4, 84, 0, False)
    putar(m, c + V(0, -.62, 0), [.1, 13.4, 13.4, 13.0, 13.0, .1], [-1.2, -1.2, .1, .12, .60, .60], CAT, ABU, garis=.08, n=49)
    kotak(m, c + V(0, .05, 0), (21.5, .30, 4.4), CAT, BESI, garis=.05)
    q = np.random.default_rng(6).random((4, 330))
    for j in range(330):                                                       # bara membara
        bola(m, c + V(10.4 * (2 * q[0, j] - 1), .20 + .06 * q[1, j], 1.9 * (2 * q[2, j] - 1)), V(.26, .15, .24) * (.7 + .6 * q[3, j]), PIJAR if j % 3 else CAT, rot(6 * q[1, j]), 0, (0, 0, 3)[j % 3] if j % 3 else ARANG, 7, 5)
    for j in range(8):
        lentera(m, c + V(-9 + 6 * (j % 4), 0, 4.6 if j < 4 else -4.6), .85)


TEBING, BARA = V(-62, 0, 12), V(58, 0, 14)


def langit_iblis(m, T, pusat, cahaya=.08):
    suasana(m, T, pusat, cahaya, 0)
    kubah(m, LANGIT[0])


def langit_kuil(m, T, pusat, cahaya=.02):
    suasana(m, T, pusat, cahaya, 0)
    kubah(m, 5)


def langit_abu(m, T, pusat, cahaya=.03):
    suasana(m, T, pusat, cahaya, 0)
    kubah(m, 6)


LANGIT = [6]                                                                   # langit yang dipakai adegan pertarungan: 6 medan abu, 4 kenangan dunia iblis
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


ON = RJ
SIKAP.update(
    duduk=_ubah("tegak", pinggul=(0, .95, 0), condong=(.04, 0), kiri=(-.92, 1.14, .62), kanan=(.92, 1.14, .62)),
    duduk_t=_ubah("tegak", pinggul=(0, .95, .06), condong=(.22, 0), kiri=(-.92, 1.14, .62), kanan=(.92, 1.14, .62)),
    jepit_=_ubah("tegak", pinggul=(0, 1.26, 0), condong=(.02, .04), puntir=.30, kiri=(-.34, 2.62, 1.18), kanan=(.92, 1.55, .20)),
    jepit2=_ubah("tegak", pinggul=(0, 1.26, 0), condong=(.10, .04), puntir=.26, kiri=(-.30, 2.36, 1.20), kanan=(1.10, 2.35, .60)),
    renggut=_ubah("tegak", pinggul=(0, 1.20, .04), condong=(.10, 0), kiri=(-.62, 2.55, .80), kanan=(.62, 2.55, .80)),
    renggut2=_ubah("tegak", pinggul=(0, 1.12, .04), condong=(-.16, 0), kiri=(-1.08, 2.80, .45), kanan=(1.08, 2.80, .45)),
    raja_angkat=_ubah("a_atas", kanan=(.62, 2.95, .10), kiri=(-.75, 1.85, .35), arah=(.42, .86, -.10), condong=(-.12, 0), puntir=.35),
    hunjam=_ubah("t_tusuk", pinggul=(0, 1.00, .40), condong=(.30, 0), kiri=(-.62, 1.60, .30), kanan=(.05, 1.92, 1.25), arah=(0, -.445, .895)),
    tahan=_ubah("siaga", pinggul=(0, 1.02, .06), condong=(.10, 0), puntir=.35, kiri=(-.42, 3.10, .46), kanan=(.66, 1.30, -.15), arah=(.10, .92, .20)),
    tahan2=_ubah("siaga", pinggul=(0, .90, .0), condong=(.20, 0), puntir=.35, kiri=(-.42, 2.88, .46), kanan=(.66, 1.20, -.15), arah=(.10, .92, .20)),
)
for _k in ("duduk", "duduk_t"):
    SIKAP[_k][6:12] = (-.40, 0, .86, .40, 0, .86)
KURSI = DM + TAKHTA + V(0, 13.2, -8.0)


def kursi(m, c0=DM):
    kotak(m, c0 + TAKHTA + V(0, 18.6, -9.4), (10.5, 7.0, 7.0), CAT, HITAM_, garis=.18)


def api_takhta(m, T, c0=DM, s=1.0):
    c = c0 + TAKHTA
    b = np.array([V(d * (12 + 2.6 * j), 2.2 * (7 - j) - .5, 13.5 - 1.8 * j) for d in (-1, 1) for j in range(7)])
    kobaran(m, T, c + b, 3.4 * s, 0, 3)
    kobaran(m, T, c + V(0, 15.4, -8) + np.array([V(d * (9.5 + 1.2 * j), 8 + 5 * j, -5.5) for d in (-1, 1) for j in range(4)]), 5.2 * s, 0, 9)


def raja_duduk(m, T, mata=1.0, buka=0.0, c0=DM, condong=0.0, r=None):
    kursi(m, c0)
    v = napas(lerp(SIKAP["duduk"], SIKAP["duduk_t"], condong + .25 + .25 * sin(.8 * T)), T, .5)
    return raja_(m, T, KURSI - DM + c0, 0, v, 0, dict(mata=mata, buka=buka, kibar=.05, tunduk=.22 + .06 * sin(1.1 * T), toleh=.22 * sin(.7 * T), **(r or {})), BR)


def _barisan(n, x0, z0, z1, benih, jalan=0.0, lorong=2.6):
    """Kolom prajurit rapi berbaris ke -z."""
    r = np.random.default_rng(benih).random((3, n))
    k = 17
    i, j = np.divmod(np.arange(n), k)
    x = (j - k // 2) * 2.6
    x = x + np.sign(x + 1e-6) * lorong + .5 * (r[0] - .5)
    z = z0 + 2.9 * i + .5 * (r[1] - .5)
    return np.stack((x, 0 * x, z - jalan), 1), r[2]


def pasukan_maju(m, T, z0, n=520, benih=5, laju=3.2, jenis="serbu", u=None):
    p, w = _barisan(n, 0, z0, 0, benih, laju * T)
    prajurit(m, DM + p, pi, jenis, T, benih, np.where(p[:, 0] < 0, .9, .1))
    return p


def iblis(m, p, yaw, T, benih=0, laju=2.4, diam=False, s=1.0, sela=10.0):
    p = np.atleast_2d(p)
    yaw = np.broadcast_to(yaw, len(p)).astype(float)
    ok = np.linalg.norm(p + V(0, 2.5, 0) - m.eye, axis=1) > sela
    if ok.any():
        gerombolan(m, "oni", p[ok], yaw[ok], T, benih, laju, diam, s=s)


ROBEK = 240
def robekan(m, c, h, w, u, T, kuat=1.0, benih=1, kasar=.55, api=.11):
    """Celah bergerigi yang terbuka di langit; di baliknya dunia yang terbakar."""
    if u < .01:
        return
    y = np.linspace(-1, 1, 49)
    r = np.random.default_rng(benih).random((2, 49))
    buka = np.clip(1 - np.abs(y) ** 1.6, 0, 1) * np.clip(u * 1.5 - .5 * np.abs(y), 0, 1)
    gigi = 1 + kasar * (r - .5) * np.where(np.arange(49) % 2, 1, -1)[None]
    kiri, kanan = -w * buka * gigi[0], w * buka * gigi[1]
    tengah = .10 * w * np.sin(4.2 * y + .6)
    x = np.linspace(0, 1, 13)
    z = unit(m.eye * V(1, 0, 1) - c * V(1, 0, 1))
    s = np.cross(up, z)
    def lembar(k, dz, bahan, v):
        X = (kiri[:, None] * (1 - x) + kanan[:, None] * x) * k + tengah[:, None]
        q = c + X[..., None] * s + (h * y * min(1, 1.3 * u))[:, None, None] * up + dz * z
        Q = np.stack((np.broadcast_to(2 * x - 1, X.shape), np.broadcast_to((3.2 * y)[:, None], X.shape), X / w), 2)
        n = np.broadcast_to(z, q.shape)
        b = np.dot(np.cross(q[25, 6] - q[24, 6], q[24, 7] - q[24, 6]), z) > 0
        m.add(q[:, ::-1] if b else q, bahan, v, n, Q[:, ::-1] if b else Q, False)
        return q
    lembar(1.16, -.5, PIJAR, 7)
    lembar(1.08, -.2, PIJAR, 0)
    q = lembar(1.0, .1, ROBEK, 1.15 * kuat)
    for j in range(2, 47, 3):
        for e, d in ((0, -1), (-1, 1)):
            nyala(m, q[j, e], api * h * (.5 + .5 * r[0, j]) * u, T, j, condong=tuple(1.2 * d * s), warna=0)
    for j in range(5):                                                         # retakan petir di sekitar tepinya
        a = q[8 + 8 * j, 0 if j % 2 else -1]
        for i in range(5):
            b = a + (1.5 + 2 * r[1, i + 5 * j]) * ((1 if not j % 2 else -1) * s) + V(0, 3 * (r[0, i + 5 * j] - .5), 0)
            m.rod(a, b, .22 * (1 - i / 6) * u, PIJAR, 7 if int(9 * T + j) % 3 else 0, 5)
            a = b


# ============================================================ 1. masuk ke dunia iblis
def gerbang_langit(m, T):
    """Robekan langit dari Part 2, dilihat dari dalam dunia iblis: pasukan keluar dari sana."""
    robekan(m, DM + V(0, 14, 36), 34, 25, 1.0, T, 2.6, 3, .20, .075)


def _keluar(m, T):
    """Barisan yang sudah melewati robekan; yang belum, masih di dunia manusia."""
    p, w = _barisan(760, 0, -9.5, 0, 5, 3.0 * T)
    p = p[(p[:, 2] < 35) & (np.linalg.norm(DM + p + V(0, 2, 0) - m.eye, axis=1) > 3.0)]
    prajurit(m, DM + p, pi, "serbu", T, 5, np.where(p[:, 0] < 0, .9, .1))


def masuk_(m, T):
    """Dari robekan langit, dua klan melangkah masuk ke dunia iblis."""
    langit_iblis(m, T, DM + V(0, 24, 26), .30)
    gerbang_langit(m, T)
    z = -14 - 3.0 * T
    for i, (g, d) in enumerate((("ren", -1), ("kaito", 1))):
        o = DM + V(1.15 * d, 0, z)
        v = SIKAP["tegak"].copy()
        for e, k in ((-1, 6), (1, 9)):
            a = 2 * pi * (1.25 * T) + (e > 0) * pi + .3 * i
            v[k:k + 3] = (.17 * e, .34 * max(0, sin(a)), .46 * cos(a))
        v[18:21] = (.35 * d, -.55, -.75)
        sosok(m, T, g, o, pi, v, 1.0, 0, 0, 1.2, dict(BANGKIT[i], marah=.6), (0, .1, -.9))
        aura(m, T, o, (0, 4)[i], .55)
    _keluar(m, T)
    for j in range(8):
        c = DM + V((-9.5, 9.5)[j % 2] * (1 + .5 * (j // 4)), 0, -8 + 11 * (j // 2) - 3.0 * T)
        panji_klan(m, c, T, j % 2, 9.5, 1.4, j, pi)
    bara_api(m, T, DM + V(0, 0, -16 - 3 * T), 18, 90, 16, .4, 8, 0, .08)


def pawai_(m, T):
    """Dua puluh ribu prajurit masuk ke dunia iblis; di ujungnya, sebuah takhta."""
    langit_iblis(m, T, DM + TAKHTA + V(0, 26, 12), .16)
    raja_duduk(m, T, 1.2)
    api_takhta(m, T)
    z = -14 - 3.0 * T
    for i, (g, d) in enumerate((("ren", -1), ("kaito", 1))):
        o = DM + V(1.15 * d, 0, z)
        v = SIKAP["tegak"].copy()
        for e, k in ((-1, 6), (1, 9)):
            a = 2 * pi * (1.25 * T) + (e > 0) * pi + .3 * i
            v[k:k + 3] = (.17 * e, .34 * max(0, sin(a)), .46 * cos(a))
        v[18:21] = (.35 * d, -.55, -.75)
        sosok(m, T, g, o, pi, v, 1.0, 0, 0, 1.2, dict(BANGKIT[i], marah=.6), (0, .1, -.9))
        aura(m, T, o, (0, 4)[i], .55)
    pasukan_maju(m, T, -9.5, 760, 5, 3.0, "serbu")
    for j in range(8):
        c = DM + V((-9.5, 9.5)[j % 2] * (1 + .5 * (j // 4)), 0, -8 + 11 * (j // 2) - 3.0 * T)
        if np.linalg.norm(c + V(0, 5, 0) - m.eye) > 10:
            panji_klan(m, c, T, j % 2, 9.5, 1.4, j, pi)
    bara_api(m, T, DM + V(0, 0, -20 - 3 * T), 22, 130, 20, .4, 8, 0, .10)


def awal_(m, T):
    """Hanya dua dari mereka yang akan keluar hidup-hidup."""
    langit_iblis(m, T, DM + V(0, 5, -16), .20)
    gerbang_langit(m, T)
    z = -14 - 3.0 * T
    for i, (g, d) in enumerate((("ren", -1), ("kaito", 1))):
        o = DM + V(1.05 * d, 0, z)
        v = SIKAP["tegak"].copy()
        for e, k in ((-1, 6), (1, 9)):
            a = 2 * pi * (1.25 * T) + (e > 0) * pi + .3 * i
            v[k:k + 3] = (.17 * e, .34 * max(0, sin(a)), .46 * cos(a))
        v[1] += .05 * abs(sin(2 * pi * 1.25 * T))
        v[18:21] = (.35 * d, -.55, -.75)
        t = ease(4.5, 5.0, T) * (1 - ease(5.5, 5.9, T))
        sosok(m, T, g, o, pi, v, 1.0, 0, 0, 1.2, dict(BANGKIT[i], marah=.7, toleh=-.55 * d * t), (0, .1, -.9))
        aura(m, T, o, (0, 4)[i], .5)
    _keluar(m, T)
    bara_api(m, T, DM + V(0, 0, z), 12, 100, 12, .4, 8, 0, .08)


# ============================================================ 2. awalnya mereka menang
def _tempur(m, T, garis=0.0, n=300, benih=21, lebar=46.0, maju=1.0):
    """Garis depan: kedua klan mendesak iblis kecil."""
    r = np.random.default_rng(benih).random((5, n))
    x = lebar * (2 * r[0] - 1)
    z = garis - maju * T + 1.2 + 34 * r[1] ** 1.5
    p = np.stack((x, 0 * x, z), 1)
    depan = z < garis - maju * T + 6
    j = np.where(depan, np.where(r[2] > .5, "tebas", "tusuk"), np.where(r[3] > .35, "serbu", "acung"))
    prajurit(m, DM + p, pi + .5 * (r[4] - .5), j, T, benih, r[2] * 0 + (np.arange(n) % 2))
    q = np.random.default_rng(benih + 1).random((5, n))
    x = lebar * (2 * q[0] - 1)
    z = garis - maju * T - 1.4 - 30 * q[1] ** 1.4
    p = np.stack((x, 0 * x, z), 1)
    iblis(m, DM + p, .5 * (q[4] - .5), T, benih, 1.8, s=.86)
    # iblis yang terlempar
    for i in range(26):
        t0 = 6.0 + 7.0 * q[2, i]
        t = (T - t0) % 2.2
        if T > t0 and t < 1.1:
            a = 2 * pi * q[3, i]
            c = V(lebar * .55 * (2 * q[4, i] - 1), 0, garis - maju * T - 3 - 6 * q[1, i])
            w = c + V(5 * sin(a) * t, 9 * t - 8.5 * t * t, -7 * t)
            iblis(m, DM + w, 9 * t + i, T, i, 3.0, s=.86)
            percik(m, DM + c + V(0, 1.5, 0), t, 22, 8, i, (0, 4)[i % 2], .6, .09, 6)


def menang_(m, T):
    """Dari udara turun ke garis depan: kedua klan mendesak para iblis."""
    langit_iblis(m, T, DM + V(0, 2, -4), .10)
    _tempur(m, T, 4.0, 330)
    for j, (x, z, t0, w) in enumerate(((-8, -10, 6.3, 0), (9, -13, 6.8, 4), (-3, -18, 7.3, 0), (13, -9, 7.8, 4), (-14, -14, 8.2, 0), (3, -12, 8.5, 4))):
        ledakan(m, T, DM + V(x, 0, z), t0, w, 5 + j, 1.7)
    for j in range(5):
        c = DM + V(-22 + 11 * j, 0, 12 + 3 * (j % 2) - T)
        if np.linalg.norm(c + V(0, 5, 0) - m.eye) > 9:
            panji_klan(m, c, T, j % 2, 9, 1.3, j, pi)
    raja_duduk(m, T, .9)
    api_takhta(m, T)
    bara_api(m, T, DM + V(0, 0, 0), 24, 120, 18, .4, 8, 0, .11)


@lru_cache(None)
def _naga_a():
    k = [(8.4, -26, 16, 60), (9.2, -10, 12, 38), (10.0, 4, 8.5, 14), (10.7, 9, 9.0, -8), (11.4, 0, 12, -24), (12.1, -14, 15, -18), (12.9, -16, 15, 4), (13.6, -4, 14, 16)]
    return Naga(k, 2, 1.45, 34)


class KepalaN:
    """Titik yang diikuti kamera: kepala naga."""

    def __init__(self, n):
        self.n = n

    def letak(self, T):
        return self.n.kepala(T)


def naga0_(m, T):
    """Ren dan Kaito menunggang satu naga, menyapu barisan iblis dengan api dan es."""
    langit_iblis(m, T, DM + V(0, 4, -6), .14)
    _tempur(m, T, 6.0, 300)
    p, D = _naga_a().gambar(m, T, DM, .95)
    penunggang(m, T, p, unit(D * V(1, .4, 1) + 1e-6), 1.0, ("tunjuk", "siaga2"), dict(marah=.9, buk=0) if False else dict(marah=.9, buka=.35))
    u = ease(9.9, 10.4, T) * (1 - ease(12.2, 12.6, T))
    if u > .02:                                                                # napas api dan napas es berdampingan
        arah = unit(D * V(1, .1, 1) + V(0, -.62, 0))
        x = unit(np.cross(up, arah))
        for d, w in ((-1, 0), (1, 4)):
            a = p + 2.2 * D - .6 * up + .5 * d * x
            b = a + 17 * arah + 2.4 * d * x
            if w == 0:
                semburan(m, T, a, b, u, 0, 1.15, 22)
            else:
                q = np.random.default_rng(6).random((3, 30))
                for j in range(30):
                    z = ((2.4 * T + q[0, j]) % 1) * u
                    c = lerp(a, b, z) + 1.7 * z * V(q[1, j] - .5, q[2, j] - .5, .4 * cos(9 * q[1, j]))
                    if np.linalg.norm(c - m.eye) > 2.6:
                        kristal(m, c, arah, .7 + 1.5 * z, .10 + .16 * z, 0, .02)
    for j in range(7):                                                         # jejaknya di tanah
        t0 = 10.1 + .32 * j
        z = _naga_a().kepala(t0) + V(2, 0, -9)
        ledakan(m, T, DM + V(z[0], 0, z[2]), t0 + .1, (0, 4)[j % 2], 30 + j, 1.8)
    raja_duduk(m, T, .9)
    api_takhta(m, T)
    bara_api(m, T, DM + V(0, 4, 0), 24, 110, 18, .4, 8, 0, .11)


# ============================================================ 3. sembilan jenderal
JENDRAL = [dict(warna=j, cula=(0, 2, 1, 3, 0, 1, 2, 3, 0)[j], alat=("kapak", "tombak", "", "pedang", "tombak", "kapak", "", "pedang", "tombak")[j]) for j in range(9)]
JB_ = [(8, 0, -13.0, 7.0), (0, -9.5, -15.5, 6.4), (3, 9.5, -15.5, 6.4), (2, -18.5, -19, 6.8), (5, 18.5, -19, 6.6), (4, -27.5, -24, 6.4), (1, 27.5, -24, 6.8), (6, -36, -30, 6.8), (7, 36, -30, 6.4)]


def tembok_asap(m, T, z, u, lebar=44.0, tinggi=20.0, benih=6, n=54):
    """Dinding asap hitam. u 1 = pekat, 0 = habis."""
    q = np.random.default_rng(benih).random((5, n))
    p = np.stack((lebar * (2 * q[0] - 1), tinggi * q[1] ** 1.3 + 1.2 * np.sin(1.1 * T + 7 * q[3]), z + 6 * (q[2] - .5) + 1.0 * np.sin(.9 * T + 9 * q[4])), 1)
    r = (3.6 + 3.4 * q[3]) * (.6 + .4 * u)
    ok = np.linalg.norm(p + DM - m.eye, axis=1) > r + 3
    asap(m, DM + p[ok], r[ok], np.clip(.10 + .88 * (1 - u) + .12 * q[4][ok], 0, .985), 1, benih)


@lru_cache(None)
def _jenderal1():
    return Pelaku([(13.0, 0, -17, -32, 0), (14.1, 0, -11, -25, 0), (15.3, 0, 0, -15.5, 0), (15.7, 0, 0, -13.0, 0), (30, 0, 0, -13.0, 0)], [(13.0, "tegak"), (15.35, "maju"), (15.62, "a_atas"), (15.80, "a_atas"), (15.98, "t_atas"), (16.20, "l_atas"), (16.7, "siaga2"), (17.4, "maju"), (18.2, "siaga2"), (30, "siaga")], "oni", 7.0)


def _dua_lihat(m, T, z=6.0, sikap=("siaga", "siaga2"), r=None, sinar=1.0, jarak=1.5):
    for i, (g, d) in enumerate((("ren", -1), ("kaito", 1))):
        o = DM + V(jarak * d, 0, z)
        sosok(m, T, g, o, pi, sikap[i], 1.0, 0, 0, 1.2 * sinar + .02, dict(BANGKIT[i], sinar=sinar, marah=.4, **(r or {})), (0, .1, -.9))
        if sinar > .1:
            aura(m, T, o, (0, 4)[i], .55 * sinar)


def asap0_(m, T):
    """Lalu asapnya bergerak, dan seorang jenderal melangkah keluar."""
    langit_iblis(m, T, DM + V(0, 8, -14), .16)
    t = T - 15.62
    _jenderal1().gambar(m, T, DM, 1.0, dict(JENDRAL[8], mata=1.2, buka=.25 * ease(15.8, 16.2, T)))
    tembok_asap(m, T, -20, 1.0)
    u = 1 - ease(14.3, 15.8, T)
    if u > .03:                                                                # gumpalan yang tersibak
        q = np.random.default_rng(9).random((4, 22))
        s = np.sign(q[0] - .5)
        p = np.stack((s * (2 + 5 * q[0] + 9 * (1 - u)), 1 + 17 * q[1], -15 + 2 * q[2] + 2 * (1 - u)), 1)
        asap(m, DM + p, 3.0 + 1.6 * q[3], .12 + .80 * (1 - u) + 0 * q[0], 1, 12)
    if t > 0:
        gelombang(m, DM + V(0, .2, -11), 1 + 24 * t, 2.2, .1 + 1.0 * t, 0)
        debu_besar(m, T, DM + V(0, 0, -10), t, 12, 14, 1, 1.3, 8)
    _dua_lihat(m, T)
    r = np.random.default_rng(31).random((3, 150))
    p = np.stack((30 * (2 * r[0] - 1), 0 * r[0], 9.5 + 34 * r[1]), 1)
    prajurit(m, DM + p, pi, "siaga", T, 31)
    bara_api(m, T, DM + V(0, 0, 0), 18, 100, 16, .4, 8, 0, .09)


@lru_cache(None)
def _jenderal_gerak(j, ragam):
    """Rangkaian pose satu jenderal: tiap jenderal punya irama sendiri, dan semuanya lewat pegas."""
    a, b = ("siaga", "siaga2", "maju")[j % 3], ("siaga2", "maju", "siaga")[j % 3]
    g = .13 * ((5 * j) % 9)
    if ragam == "muncul":                                                      # datang, menghantamkan senjata ke tanah, lalu menggeram
        t = 16.70 + .10 * j
        k = [(16.0, "maju"), (t + .30, "maju"), (t + .48, "a_atas"), (t + .62, "a_atas"), (t + .78, "t_atas"), (t + .98, "l_atas"), (t + 1.35, a), (t + 2.2, b)]
    elif ragam == "hormat":                                                    # membungkuk ketika rajanya berdiri
        h = _ubah("tancap", pinggul=(0, .86, .04), condong=(.62, 0))
        k = [(17.6, a), (18.5 + .5 * g, b), (19.3 + g, a), (19.75 + g, h), (20.9 + .3 * g, h), (21.3 + .3 * g, "acung"), (22.2, "acung2")]
    elif ragam == "sorak":                                                     # bersorak mengangkat senjata
        k = [(39.8, a)] + [(40.2 + g * .5 + .36 * n, ("acung2", "acung")[n % 2]) for n in range(9)]
    elif ragam == "maju":
        k = [(58.0, a), (58.9 + .5 * g, "maju"), (59.5 + .5 * g, "a_atas"), (59.9 + .5 * g, "a_atas"), (60.15 + .5 * g, "t_atas"), (60.5 + .5 * g, "maju"), (61.0 + .5 * g, "a_kanan"), (61.25 + .5 * g, "t_kanan"), (61.7 + .5 * g, "maju"), (62.6, a)]
    else:                                                                      # akhir: melangkah keluar dari kegelapan, lalu menghantam tanah bersama
        k = [(116.0, "maju"), (117.45 + .3 * g, "maju"), (117.70 + .3 * g, "a_atas"), (117.86 + .3 * g, "a_atas"), (118.04 + .3 * g, "t_atas"), (118.3 + .3 * g, "l_atas"), (118.8 + .3 * g, a), (120.2, b)]
    return Pegas(kunci_pose(*k), k[0][0], k[-1][0], 2.6, .50)


def _jenderal(m, T, j, o, yaw, s, ragam, jalan=0.0, r=None):
    w = JB_[j][0]
    v = napas(_jenderal_gerak(j, ragam)(T), T, .8, j)
    if jalan > .02:
        u = melangkah(v.copy(), T + .13 * j, 1.15, 1.0)
        v = lerp(v, u, jalan)
    e = .22 + .45 * max(0.0, sin(2.4 * T + 1.9 * j)) ** 3
    return sosok(m, T, "oni", o, yaw, v, s, 0, 0, 1.0, dict(dict(JENDRAL[w], mata=1.15, buka=e, toleh=.28 * sin(.9 * T + 1.3 * j), tunduk=.10 * sin(1.3 * T + j)), **(r or {})))


def _sembilan(m, T, muncul, ragam="muncul", geser=None, r=None, jalan=0.0):
    for j, (w, x, z, s) in enumerate(JB_):
        u = 1.0 if muncul is None else ease(muncul + .10 * j, muncul + .62 + .10 * j, T)
        if j == 0:
            u = 1.0
        if u < .02:
            continue
        g = V(0, 0, 0) if geser is None else geser(j)
        _jenderal(m, T, j, DM + V(x, 0, z - 7 * (1 - u)) + g, -.012 * x, s, ragam, max(jalan, (u < .99) * 1.0), r)


def sembilan_(m, T):
    """Sekarang ada sembilan."""
    langit_iblis(m, T, DM + V(0, 8, -14), .16)
    _sembilan(m, T, 16.70)
    tembok_asap(m, T, -30, 1.0, 52, 22)
    _dua_lihat(m, T)
    for j in range(1, 9):
        t = T - (17.2 + .10 * j)
        w, x, z, s = JB_[j]
        if 0 < t < .9:
            gelombang(m, DM + V(x, .2, z + 2), 1 + 13 * t, 1.6, .1 + 1.1 * t, 0)
    r = np.random.default_rng(31).random((3, 150))
    p = np.stack((30 * (2 * r[0] - 1), 0 * r[0], 9.5 + 34 * r[1]), 1)
    prajurit(m, DM + p, pi, "siaga", T, 31)
    bara_api(m, T, DM + V(0, 0, 0), 18, 100, 16, .4, 8, 0, .09)


# ============================================================ 4. Raja Iblis berdiri
MENDARAT, LOMPAT = 22.62, 21.585


@lru_cache(None)
def _raja_bangun():
    k = KURSI - DM
    return Pelaku([(18.0, *k, 0), (20.1, *k, 0), (21.15, k[0], k[1], k[2] + 5.0, 0), (21.75, k[0], k[1], k[2] + 6.0, 0), (22.15, 0, 24, -50, 0), (22.4, 0, 14, -34, 0), (MENDARAT, 0, 0, -24, 0), (26, 0, 0, -24, 0)],
                  [(18.0, "duduk"), (19.7, "duduk"), (20.2, "duduk_t"), (21.05, "tegak"), (21.6, "tegak"), (21.85, "jongkok"), (22.2, "udara"), (22.5, "udara"), (22.70, "jongkok"), (22.95, "jongkok"), (23.6, "tegak"), (26, "tegak")], "raja", BR)


@lru_cache(None)
def _raja_bangun_pegas():
    R = _raja_bangun()
    return Pegas(lambda t: np.array(R.v(np.clip(t, 18.0, 26)), float), 18.0, 24.0, 2.3, .48)


def berdiri_(m, T):
    """Dan di belakang mereka, Raja Iblis berdiri."""
    langit_iblis(m, T, DM + V(0, 30, -50), .18 + .5 * denyut(20.9, 21.6, T))
    if T < 21.3:
        kursi(m)
    q = _raja_bangun().letak(T)
    v = napas(_raja_bangun_pegas()(T), T, .7)
    raja_(m, T, DM + q[:3], 0, v, 0, dict(mata=lerp(.7, 1.3, ease(20.3, 21.0, T)), buka=.8 * denyut(20.9, 21.9, T), kibar=.10 + .55 * ease(20.6, 21.4, T), tunduk=.25 - .45 * denyut(20.7, 21.6, T), toleh=.30 * sin(1.7 * (T - 18)) * (1 - ease(20.4, 20.8, T))), BR)
    api_takhta(m, T, DM, 1 + .5 * ease(20.6, 21.3, T))
    _sembilan(m, T, None, "hormat", geser=lambda j: V(0, 0, 0) if T < LOMPAT else V(np.sign(JB_[j][1]) * 17.0 if j else -20, 0, -4))
    t = T - 21.05
    if t > 0:
        for j in range(3):
            gelombang(m, DM + TAKHTA + V(0, 13.5, 0), 2 + (30 + 12 * j) * t, 3.4 - j, .08 + .8 * t, 0)
    t = T - MENDARAT
    if t > 0:
        c = DM + V(0, 0, -22)
        for j in range(3):
            gelombang(m, c, 2 + (34 + 14 * j) * t, 4.6 - j, .06 + 1.1 * t, (0, 3, 0)[j])
        debu_besar(m, T, c, t, 24, 24, 1, 1.6, 22)
        pecah(m, c, t, 60, 18, 210, 2.0, (0, 12, 3), 1.8, (ARANG, BATA, BESI))
    _dua_lihat(m, T, 6.0, ("siaga", "siaga2") if T < 22.6 else ("tangkis", "tangkis"))
    bara_api(m, T, DM + V(0, 6, -30), 26, 140, 34, .4, 8, 0, .16)


def lompat_(m, T):
    """Ia melompat dari takhtanya dan mendarat di depan mereka."""
    berdiri_(m, T)


# ============================================================ 5. mereka memberikan segalanya
JEP = 28.52                                                                    # detik video saat pedang ditangkap dua jari


@lru_cache(None)
def _terjang():
    """Ren dan Kaito berlari, berputar, dan menebas bersisian; tak satu pun menggoyahkan sang raja."""
    r = Pelaku([(22.9, -1.8, 0, 5, pi), (23.35, -2.0, 0, -3, pi), (23.62, -2.6, 9, -9.5, pi, -2 * pi), (23.87, -2.4, 17.5, -12.2, pi, -2 * pi), (24.15, -3.4, 14, -5.5, pi, -4 * pi), (24.45, -3.2, 13.0, -4.5, pi, -4 * pi), (24.75, -2.4, 22, -9, pi, -6 * pi), (25.03, -1.7, 28.5, -13, pi, -6 * pi), (25.3, -2, 28, -9, pi, -6 * pi)],
               [(22.9, "lari"), (23.3, "lari"), (23.42, "jongkok"), (23.55, "gulung"), (23.72, "a_kanan"), (23.80, "a_kanan"), (23.88, "t_kanan"), (24.05, "l_kanan"), (24.25, "gulung"), (24.45, "udara"), (24.65, "gulung"), (24.88, "a_kiri"), (24.96, "a_kiri"), (25.04, "t_kiri"), (25.3, "l_kiri")], "ren", 1.0)
    k = Pelaku([(22.9, 1.8, 0, 6, pi), (23.45, 2.0, 0, -3, pi), (23.78, 2.6, 8, -9.5, pi, -2 * pi), (24.07, 2.2, 16.5, -12.2, pi, -2 * pi), (24.32, 3.2, 14, -6, pi, -4 * pi), (24.6, 3.2, 14, -5, pi, -4 * pi), (24.88, 2.4, 23, -9, pi, -6 * pi), (25.15, 1.7, 29.5, -13, pi, -6 * pi), (25.3, 2, 29, -11, pi, -6 * pi)],
               [(22.9, "lari"), (23.4, "lari"), (23.52, "jongkok"), (23.68, "gulung"), (23.92, "a_sapu"), (24.0, "a_sapu"), (24.08, "t_sapu"), (24.25, "l_sapu"), (24.45, "gulung"), (24.65, "udara"), (24.8, "gulung"), (25.0, "a_atas"), (25.08, "a_atas"), (25.16, "t_atas"), (25.3, "l_atas")], "kaito", 1.0)
    return r, k


TEBAS3 = ((23.87, 0, "kanan"), (24.07, 1, "sapu"), (25.03, 0, "kiri"), (25.15, 1, "atas"))


def terjang_(m, T):
    langit_iblis(m, T, RJ + V(0, 18, 10), .20)
    k = sum(np.exp(-10 * (T - q[0])) if T > q[0] else 0 for q in TEBAS3)
    raja_(m, T, RJ, .05 * sin(2 * T), lerp(SIKAP["tegak"], SIKAP["tangkis"], .25 * min(1, k)), 0, dict(mata=1.0, kibar=.35, tunduk=.20, toleh=.12 * sin(5 * T)), BR)
    for i, z in enumerate(_terjang()):
        z.gambar(m, T, DM, 1.6, dict(BANGKIT[i], marah=.95, buka=.5), (0, .2, 0))
    for q, i, j in TEBAS3:
        z = _terjang()[i].letak(q)
        A = rot(z[3])
        e0, e1 = JEJAK[j]
        c = DM + z[:3] + V(0, 1.75, 0)
        sabet(m, 1.7 * (A @ V(*e0)), 1.7 * (A @ V(*e1)), c + A @ V(0, 0, .3), q - .09, q + .05, T, (0, 4)[i], .8, .28)
        t = T - q
        if 0 < t < .7:
            p = c + A @ V(0, 0, 2.0)
            percik(m, p, t, 60, 14, int(q * 10) % 60, (0, 4)[i], .6, .16, 7)
            gelombang(m, p - V(0, .5, 0), .5 + 18 * t, 1.6, .1 + 1.6 * t, (0, 4)[i])
            if t < .12:
                kilau(m, p + 1.2 * unit(m.eye - p), 2.6 * (1 - t / .12), m.eye, i)
    n = Naga([(22.4, 30, 26, 24), (23.2, 26, 20, -6), (23.9, 14, 24, -34), (24.6, -12, 22, -38), (25.2, -24, 18, -16), (25.9, -14, 24, 4)], 2, 1.45, 34)
    n.gambar(m, T, DM, .9)
    bara_api(m, T, RJ + V(0, 4, 8), 20, 130, 30, .5, 8, 0, .14)


def pedang0_(m, T):
    """Dua tangan. Satu pedang. Satu tebasan."""
    langit_iblis(m, T, RJ + V(0, 34, 16), .22 + .4 * denyut(26.1, 26.9, T))
    L = 5.6 * ease(26.05, 26.55, T)
    naik = 38 + 1.2 * ease(25.15, 27.2, T)
    c = DM + V(0, naik, 7.5)
    g = c + V(0, 1.85 + 1.0 * ease(26.6, 27.0, T), -.72 + .5 * ease(26.6, 27.0, T))
    for i, (n, d) in enumerate((("ren", -1), ("kaito", 1))):
        o = c + V(.74 * d, 0, 0)
        yaw = pi + .20 * d
        v = lerp(SIKAP["udara"], SIKAP["siaga"], .45).copy()
        v[3], v[5] = .10, 0
        v = tangan_ke(v, o, yaw, 1.0, lerp(o + V(-.4 * d, 1.5, -.5), g + V(.02 * d, -.10 + .20 * i, 0), ease(25.15, 25.5, T)), d > 0)
        sosok(m, T, n, o, yaw, v, 1.0, 0, 0, 0.0, dict(BANGKIT[i], marah=.9, buka=.3 * ease(26.9, 27.1, T)), (0, .5, -.7))
        aura(m, T, o, 0 if d < 0 else 4, .75)
    pedang_satu(m, g, V(.03 * sin(3 * T), 1, .10 + .5 * ease(26.7, 27.1, T)), T, L)
    if T > 26.06:
        t = T - 26.06
        for w in (0, 4):
            percik(m, g + V(0, .4, 0), t, 60, 9, 20 + w, w, .9, .08, 4)
    raja_(m, T, RJ, 0, "tegak", 0, dict(mata=1.0, kibar=.4, tunduk=-.45), BR)
    p = np.random.default_rng(3).random((3, 40))
    for j in range(40):                                                        # garis angin saat jatuh dari ketinggian
        q = c + V(16 * (p[0, j] - .5), 18 * ((p[1, j] + 1.6 * T) % 1 - .5), 12 * (p[2, j] - .7))
        if np.linalg.norm(q - m.eye) > 2.5 and abs(q[0] - c[0]) > 1.8:
            m.rod(q, q + V(0, 1.5, 0), .018, PIJAR, 7, 4)
    bara_api(m, 2 * T, c - V(0, 9, 0), 14, 90, 20, .5, 8, 0, .09)


SIKAP.update(raja_siap=_ubah("tegak", puntir=.18, kiri=(-.80, 1.55, .35)))


def _jepit_letak(T):
    """Letak pedang tertangkap: ujungnya di antara dua jari kiri sang raja."""
    return None


def jepit_(m, T):
    """Ia menangkapnya. Dengan dua jari."""
    t = T - JEP
    u = ease(28.15, JEP, T)
    dorong = .35 * np.exp(-6 * t) * sin(20 * t) if t > 0 else 0
    langit_iblis(m, T, RJ + V(0, 24, 14), .16 + .9 * max(0, 1 - 5 * abs(t)))
    v = lerp(SIKAP["raja_siap"], SIKAP["jepit_"], u)
    R = raja_(m, T, RJ, 0, v, 0, dict(mata=1.15, jepit=u, kibar=.35 + .4 * np.exp(-2 * max(0, t)) * (t > 0), tunduk=-.10 * (1 - u) + .05 * u, toleh=-.10 * u), BR)
    f = R["jari"] + V(0, dorong, 0)                                            # di antara dua ujung jari
    D = unit(V(.12, -.55, -.83))
    if t < 0:
        w = max(0.0, (T - 27.2) / (JEP - 27.2)) ** 1.7
        ujung = lerp(DM + V(4, 56, 26), f, w)
    else:
        ujung = f
    L = 8.4
    g = ujung - D * L
    pedang_satu(m, g, D, T, L, 1.5)
    for i, (n, d) in enumerate((("ren", -1), ("kaito", 1))):
        o = g + V(.85 * d, -1.9, .95) + V(0, .10 * sin(9 * T + i), 0)
        yaw = pi + .15 * d
        vv = lerp(SIKAP["udara"], SIKAP["t_atas"], .5 if t < 0 else .35).copy()
        vv = tangan_ke(vv, o, yaw, 1.1, g + .16 * (i - .5) * D, d > 0)
        sosok(m, T, n, o, yaw, vv, 1.1, 0, 0, 0.0, dict(BANGKIT[i], marah=.95 if T < 29.0 else .2, buka=.6, mata=1.1, sedih=.35 * ease(29.0, 29.4, T)), (0, 1.0, .4) if t < 0 else (0, .2, .3))
        aura(m, T, o, (0, 4)[i], .7, 1.1)
    if t > 0:
        for w in (0, 4):
            percik(m, f, t, 90, 22, 30 + w, w, 1.1, .22, 7)
        for j in range(2):
            gelombang(m, f - V(0, 1, 0), 1 + (34 + 16 * j) * t, 2.4, .06 + 1.2 * t, (0, 4)[j])
        if t < .16:
            kilau(m, f + 3 * unit(m.eye - f), 6.5 * (1 - t / .16), m.eye, .4)
        k = 2 * pi * np.arange(14) / 14                                        # tenaga yang buyar ke belakang sang raja
        for j, a in enumerate(k):
            if t < .8:
                e = V(cos(a), sin(a), -.9)
                m.rod(f + (3 + 26 * t) * e, f + (6 + 34 * t) * e, .16 * (1 - t / .8), PIJAR, (0, 4)[j % 2], 5)
    bara_api(m, T, RJ + V(0, 12, 14), 16, 110, 26, .4, 8, 0, .12)


LAMBAT.update(jepit_=((27.1, 1), (28.30, 1), (28.46, .55), (28.68, .22), (29.1, .30), (29.4, .8), (30.4, 1)))
LAMBAT["jari_"] = LAMBAT["jepit_"]
JEP = waktu("jepit_", 28.52)


# ------------------------------------------------------------ sang raja bicara, lalu merobek semuanya
def _naga_cekik(T, c):
    """Naga gabungan yang lehernya digenggam tangan kanan sang raja; badannya menggeliat."""
    q = [(0, *(c + V(30, -10, -10))), (1, *(c + V(26, -18, 4))), (2, *(c + V(14, -20, 12))), (3, *(c + V(6, -12, 9))), (4, *(c + V(1, -4, 2))), (5, *(c + V(-.5, 2.2, 1.6))), (6, *(c + V(-2.5, 5, 5)))]
    return Naga(q, 2, 1.25, 30)


def jari_(m, T):
    """Dari dekat: ujung pedang mereka hanya dijepit dua jari."""
    jepit_(m, T)


@lru_cache(None)
def _raja_kata():
    """Ia mendekatkan mereka ke wajahnya, tertawa ke belakang, lalu menarik naga mereka dan mencondongkan badan."""
    j = lambda **k: _ubah("tegak", **k)
    k = [(29.8, "jepit_"), (30.35, "jepit_"),
         (31.10, j(pinggul=(-.04, 1.22, .06), condong=(.20, .06), puntir=.18, kiri=(-.26, 2.58, 1.02), kanan=(1.05, 1.60, .35))),
         (31.95, j(pinggul=(.05, 1.25, .02), condong=(.12, -.03), puntir=.34, kiri=(-.40, 2.66, 1.10), kanan=(1.22, 1.95, .50))),
         (32.75, j(pinggul=(.02, 1.27, -.10), condong=(-.18, .02), puntir=.30, kiri=(-.42, 2.58, 1.14), kanan=(1.18, 2.10, .55))),
         (33.40, j(pinggul=(.02, 1.25, -.04), condong=(-.08, .02), puntir=.22, kiri=(-.36, 2.42, 1.18), kanan=(1.15, 2.45, .60))),
         (34.10, j(pinggul=(-.03, 1.20, .08), condong=(.20, .05), puntir=.02, kiri=(-.30, 2.34, 1.18), kanan=(1.16, 2.12, .72))),
         (35.00, j(pinggul=(.04, 1.23, .04), condong=(.12, -.04), puntir=.22, kiri=(-.28, 2.42, 1.16), kanan=(1.26, 2.36, .55))),
         (35.80, j(pinggul=(-.02, 1.18, .10), condong=(.24, .03), puntir=-.02, kiri=(-.32, 2.30, 1.18), kanan=(1.14, 2.10, .74))),
         (36.60, j(pinggul=(0, 1.26, -.04), condong=(-.06, 0), puntir=.10, kiri=(-.44, 2.55, 1.00), kanan=(1.00, 2.70, .65)))]
    return Pegas(kunci_pose(*k), 29.8, 37.0, 1.7, .50)


def kata_(m, T):
    """Kalian hanya mengikat kekuatan kalian. Dan apa pun yang diikat bisa dirobek."""
    langit_iblis(m, T, RJ + V(0, 28, 14), .18)
    b = bicara(T) if 30.3 < T < 32.8 or 33.5 < T < 36.6 else 0
    v = napas(_raja_kata()(T), T, .7)
    tawa = denyut(32.75, 33.55, T) * sin(26 * T)                               # pundaknya terguncang oleh tawa
    v[1] += .030 * tawa
    v[3] += .050 * tawa - .06 * b
    R = raja_(m, T, RJ, 0, v, 0, dict(mata=1.15 + .25 * b, buka=min(1, 1.6 * b + .45 * abs(tawa)), jepit=1.0, kibar=.30 + .12 * sin(1.1 * T), genggam=.25 + .65 * ease(31.6, 32.1, T), tunduk=.16 + .16 * b - .28 * denyut(32.6, 33.7, T), toleh=-.16 + kw(T, (30.3, 0), (31.0, -.20), (31.9, .16), (32.8, -.05), (33.8, .42), (34.8, .10), (35.6, .38), (36.8, .2))), BR)
    f = R["jari"]
    D = unit(V(.12 + .10 * ease(31, 33, T), -.55, -.83))
    g = f - D * 8.4
    pedang_satu(m, g, D, T, 8.4, 1.5)
    k = ease(33.6, 36.4, T)
    if k > 0:                                                                  # retakan merambat di pedang mereka
        q = np.random.default_rng(3).random((2, 14))
        for j in range(int(14 * k)):
            p = f - D * (8.4 * j / 14)
            m.rod(p + .3 * V(q[0, j] - .5, q[1, j] - .5, .6), p - D * .6 + .3 * V(q[1, j] - .5, q[0, j] - .5, .6), .06, PIJAR, 2, 5)
    for i, (n, d) in enumerate((("ren", -1), ("kaito", 1))):
        o = g + V(.85 * d, -2.0, .95) + V(0, .12 * sin(7 * T + 2 * i), 0)
        yaw = pi + .15 * d
        vv = lerp(SIKAP["udara"], SIKAP["limbung"], .4).copy()
        vv = tangan_ke(vv, o, yaw, 1.1, g + .16 * (i - .5) * D, d > 0)
        vv[6:12] += np.array([.05, .1, .25 * sin(6 * T), .05, .1, -.25 * sin(6 * T)])
        sosok(m, T, n, o, yaw, vv, 1.1, 0, 0, 0.0, dict(BANGKIT[i], marah=.3, buka=.25, mata=1.15, sedih=.4, sinar=1 - .5 * k), (0, .1, .2))
        aura(m, T, o, (0, 4)[i], .6 * (1 - .6 * k), 1.1)
    if T > 32.0:                                                               # tangan kanannya mencekik naga mereka
        n = _naga_cekik(T, R["kanan"] - RJ)
        n.gambar(m, 5.6 + .15 * sin(5 * T), RJ, .35 + .5 * abs(sin(4 * T)), .55)
    bara_api(m, T, RJ + V(0, 14, 14), 16, 100, 26, .35, 8, 0, .12)


ROBEK3 = 37.72


@lru_cache(None)
def _raja_robek():
    a, b = SIKAP["renggut"], SIKAP["renggut2"]
    bungkuk = lerp(a, b, .12)
    bungkuk[1], bungkuk[3] = 1.02, .34
    k = [(36.4, a), (36.80, a), (36.98, lerp(a, b, .42)), (37.12, lerp(a, b, .10)), (37.28, bungkuk), (37.42, bungkuk), (37.70, lerp(a, b, 1.05)), (37.95, lerp(a, b, 1.18)), (39.0, b)]
    return Pegas(kunci_pose(*k), 36.4, 39.0, 2.8, .46)


LAMBAT.update(robek3_=((36.7, 1), (37.66, 1), (37.78, .24), (38.24, .24), (38.38, 1), (38.8, 1)))


def robek3_(m, T):
    """Ia merobek naga mereka menjadi dua."""
    t = T - ROBEK3
    u = ease(37.2, ROBEK3 + .10, T)
    langit_iblis(m, T, RJ + V(0, 32, 12), .18 + 1.0 * max(0, 1 - 4 * abs(t)))
    v = napas(_raja_robek()(T), T, .5)
    v[4] += .035 * sin(38 * T) * ease(37.0, 37.5, T) * (t < 0)                 # otot menegang
    R = raja_(m, T, RJ, 0, v, 0, dict(mata=1.35, buka=.45 + .5 * ease(37.3, 37.7, T), kibar=.40 + .4 * denyut(37.6, 38.6, T), tunduk=.12 - .45 * ease(37.4, 37.85, T), toleh=.14 * sin(5 * T) * (t < 0), genggam=.9), BR)
    a, b = R["kiri"], R["kanan"]
    c = .5 * (a + b)
    if t < .03:
        k = [(0, *(a + V(-16, -16, 6))), (1, *(a + V(-9, -7, 4))), (2, *a), (3, *(c + V(-3, 1.5 - 2 * u, 3))), (4, *(c + V(3, 1.5 - 2 * u, 3))), (5, *b), (6, *(b + V(3.5, 5, 3))), (7, *(b + V(3.0, 8, 8)))]
        Naga(k, 2, 1.45, 34).gambar(m, 6.6, V(0, 0, 0), .9, .35)
    else:
        for h, d, w in ((a, -1, 0), (b, 1, 1)):                                # separuh api, separuh es
            ay = 7 * sin(2.0 * t) * d
            k = [(0, *(h + V(d * 4 - ay, -26, 2))), (1, *(h + V(d * 6 - .6 * ay, -17, 5))), (2, *(h + V(d * 3, -7, 3))), (3, *h), (4, *(h + V(d * 2.5, 5, 3))), (5, *(h + V(d * 5.5, 5.5 - 2 * t, 7)))]
            Naga(k, w, 1.30, 24).gambar(m, 4.6, V(0, 0, 0), .9 - .5 * min(1, t), .4)
        for w in (0, 4):
            percik(m, c, t, 150, 30, 60 + w, w, 1.3, .36, 9)
            gelombang(m, c - V(0, 2, 0), 1 + 46 * t, 3.4, .05 + 1.1 * t, w)
        if t < .22:
            for j in range(16):
                e = 2 * pi * j / 16
                d_ = V(cos(e), sin(e), .3)
                m.rod(c + 1.0 * d_, c + (8 + 60 * t) * d_, .30 * (1 - t / .24), PIJAR, (0, 7, 4, 7)[j % 4], 6)
            kilau(m, c + 5 * unit(m.eye - c), 11 * (1 - t / .22), m.eye, .2)
    for i, d in enumerate((-1, 1)):                                            # mereka terlempar jatuh
        s = T - 36.9
        o = DM + V((2.5 + 2.2 * s) * d, max(.0, 22 + 4 * s - 17 * s * s), -4 + 7 * s)
        sosok(m, T, ("ren", "kaito")[i], o, pi, "kena", 1.0, -5 * s, 0, 0.0, dict(marah=.0, sedih=.8, buka=.7, mata=1.2, sinar=.4), (0, 1, 0))
    bara_api(m, T, RJ + V(0, 14, 14), 16, 100, 26, .35, 8, 0, .12)


PUTUS = 39.72


def putus_(m, T):
    """Ia memutuskan tali merah itu."""
    t = T - PUTUS
    c = DM + V(0, 1.55, 6.0)
    langit_iblis(m, T, c, .16 + .22 * max(0, 1 - 5 * abs(t)))
    u = ease(39.0, PUTUS, T)
    buka = .62 + .10 * u + (.40 * (1 - np.exp(-5 * t)) if t > 0 else 0)
    tg = []
    for i, (n, d) in enumerate((("ren", -1), ("kaito", 1))):
        o = DM + V(1.50 * d, -.50, 6.30 + .2 * i)
        yaw = -.95 * d
        v = SIKAP["lutut"].copy()
        p = c + V(buka * d, .10 * u - (.45 * min(1, 2 * t) if t > 0 else 0), 0)
        v = tangan_ke(v, o, yaw, 1.0, p, False)
        sosok(m, T, n, o, yaw, v, 1.0, 0, 0, 0.0, dict(marah=0, sedih=.9, mata=1.15, buka=.35 if t > 0 else .1, tali=0, toleh=.35 * d), (0, -.2, -.3))
        m.rod(p + V(.10 * d, 0, 0), p + V(.20 * d, 0, 0), .15, CAT, MERAH, 11)
        tg.append(p)
    a, b = tg[0] + V(-.05, 0, 0), tg[1] + V(.05, 0, 0)
    ujung = c + V(0, .52 * u - .02, 0)
    if t < 0:
        for p, q in ((a, ujung), (b, ujung)):
            for x in range(6):
                m.rod(lerp(p, q, x / 6), lerp(p, q, (x + 1) / 6), .042, CAT, MERAH, 8)
                m.rod(lerp(p, q, x / 6), lerp(p, q, (x + 1) / 6), .062, 3, 0, 8)
    else:
        for p, d in ((a, -1), (b, 1)):                                         # ujung tali melecut
            z = p
            for x in range(6):
                w = z + .11 * unit(V(-d * (1 - 2.2 * min(1, 2 * t) * x / 6), .9 * sin(9 * t + x) * np.exp(-2 * t) - .8 * min(1, 2 * t), .2 * cos(7 * t + x)))
                m.rod(z, w, .040, CAT, MERAH, 8)
                m.rod(z, w, .060, 3, 0, 8)
                z = w
        percik(m, ujung, t, 60, 5, 7, 2, .8, .035, 5)
        percik(m, ujung, t, 40, 4, 8, 3, .8, .030, 5)
        if t < .14:
            kilau(m, ujung + .5 * unit(m.eye - ujung), .9 * (1 - t / .14), m.eye, .3) if False else None
    z = c + V(0, .60 * u - .06 + (.9 * t if t > 0 else 0), -.05)               # cakar raksasa mengait tali dari bawah ke atas
    tanduk(m, z + V(.10, 3.9, -2.0), unit(V(-.03, -1.0, .50)), V(0, .05, 0), 4.45, .48, KREM, 12, 15, .035)
    m.rod(z + V(.10, 3.7, -1.9), z + V(.7, 9.5, -5.5), .62, BESI_ONI, 5.0, 17)
    m.rod(z + V(.10, 3.7, -1.9), z + V(.7, 9.5, -5.5), .70, 3, 0, 17)
    bara_api(m, T, c - V(0, 2, 0), 3.5, 50, 5, .4, 8, 0, .025)


LAMBAT.update(putus_=((38.4, 1), (39.55, 1), (39.68, .30), (40.0, .30), (40.15, 1), (40.6, 1)))


# ------------------------------------------------------------ pedang yang tidak pernah sampai
RJ2 = DM + V(0, 0, -41.0)                                                       # ia mundur selangkah agar ujung pedangnya jatuh tepat di atas mereka
SC = DM + V(0, 0, 10.4)                                                       # tempat mereka jatuh
TAMENG = SC + V(0, 6.0, 1.6)
CEGAH = 43.50


@lru_cache(None)
def _raja_ayun_pegas():
    tarik = _ubah("raja_angkat", pinggul=(0, 1.20, -.16), condong=(-.26, -.06), puntir=.62, kanan=(.80, 2.95, -.25), kiri=(-.45, 2.05, .85), arah=(.30, .80, -.52))
    k = [(40.0, "tegak"), (40.45, "siaga"), (40.80, _ubah("siaga", pinggul=(0, 1.02, .06), condong=(.30, .05), puntir=.25)), (41.45, "raja_angkat"), (42.05, "raja_angkat"), (42.75, tarik), (CEGAH - .20, tarik), (CEGAH - .02, "hunjam"), (45.0, "hunjam")]
    return Pegas(kunci_pose(*k), 40.0, 45.0, 2.6, .55)


def _raja_ayun(T):
    v = napas(_raja_ayun_pegas()(T), T, .6 * (1 - ease(CEGAH - .3, CEGAH, T)))
    return lerp(v, SIKAP["hunjam"], ease(CEGAH - .10, CEGAH, T))


def _dua_jatuh(m, T, r=None, z=6.2, sikap=("lutut", "limbung2")):
    for i, (n, d) in enumerate((("ren", -1), ("kaito", 1))):
        o = SC + V(1.25 * d, 0, z - .9 * (d < 0))
        sosok(m, T, n, o, pi - .12 * d, sikap[i], 1.0, 0, 0, 0.0, dict(dict(marah=.2, sedih=.7, mata=1.0, buka=.15 + .1 * sin(5 * T + i), tali=0, tunduk=-.30), **(r or {})), (0, -.2, -.3))


SIKAP["limbung2"] = _ubah("lutut", puntir=-.15, condong=(.22, -.05), kiri=(-.42, .95, .60), kanan=(.55, 1.10, .45))


def angkat_(m, T):
    """Dan ia mengangkat pedangnya untuk menghabisi mereka."""
    langit_iblis(m, T, RJ2 + V(0, 30, 10), .16)
    raja_(m, T, RJ2, 0, _raja_ayun(T), 1.0, dict(mata=1.3, kibar=.35, tunduk=.28, api_pedang=ease(41.0, 41.9, T) + .2), BR)
    _dua_jatuh(m, T)
    _sembilan(m, T, None, "sorak", geser=lambda j: V(np.sign(JB_[j][1]) * 9.0 if j else -19, 0, -8))
    r = np.random.default_rng(5).random((3, 60))
    p = np.stack((np.sign(r[0] - .5) * (16 + 20 * r[1]), 0 * r[0], -6 + 26 * r[2]), 1)
    iblis(m, DM + p, np.arctan2(-p[:, 0], 6 - p[:, 2]), T, 4, 1.5, True, .86)
    bara_api(m, T, RJ + V(0, 6, 18), 18, 130, 30, .4, 8, 0, .12)


LAMBAT.update(turun_=((42.6, 1), (43.10, 1), (43.26, .30), (43.86, .30), (44.05, .8), (44.3, 1)))
CEGAH = waktu("turun_", 43.60)


def turun_(m, T):
    """Pedang itu tidak pernah sampai."""
    t = T - CEGAH
    langit_iblis(m, T, SC + V(0, 6, 2), .16 + 1.3 * max(0, 1 - 3.2 * abs(t)) if t > -.1 else .16)
    raja_(m, T, RJ2, 0, _raja_ayun(min(T, CEGAH)), 1.0, dict(mata=1.4, buka=.6 + .4 * ease(CEGAH - .3, CEGAH, T), kibar=.45 + .35 * denyut(CEGAH - .3, CEGAH + .5, T), tunduk=.25), BR)
    _dua_jatuh(m, T, dict(mata=1.0 if T < 43.3 else .05))
    if t > 0:
        c = TAMENG
        for j in range(3):
            gelombang(m, c, .6 + (22 + 12 * j) * t, 1.8, .06 + 1.2 * t, (7, 3, 1)[j])
        for w in (7, 1):
            percik(m, c, t, 80, 16, 70 + w, w, 1.0, .12, 6)
        s = 2.9 * min(1, 6 * t)
        taiji(m, c, V(0, .47, -.88), s, 0, 0)
    bara_api(m, T, SC, 14, 100, 20, .4, 8, 0, .09)



def _g_jepit(T):
    """Pangkal pedang (tempat Ren dan Kaito) pada detik cerita T, untuk kamera."""
    f, D = DM + V(-4.6, 32.4, -2.0), unit(V(.12, -.55, -.83))
    w = min(1.0, max(0.0, (T - 27.2) / (JEP - 27.2))) ** 1.7
    return lerp(DM + V(4, 56, 26), f, w) - D * 8.4


def kejar(nama, titik, muka, *kunci, langkah=.08):
    """Kamera mengitari titik bergerak: (detik, sudut, jarak, tinggi, bobot muka, naik, lensa, miring)."""
    r = []
    for t, (a, R, y, w, n, f, b) in zip(*halus(kunci, langkah=langkah)):
        c = lerp(np.mean([titik(waktu(nama, t + d)) for d in np.linspace(-.12, .12, 5)], axis=0), muka, w)
        a = np.deg2rad(a)
        r.append((t, tuple(c + V(R * sin(a), y, R * cos(a))), tuple(c + V(0, n, 0)), f, b))
    return r


MUKA_R = RJ + V(0, 34, 3)
JARI = DM + V(-4.6, 32.4, -2.0)


# ============================================================ 5b. pertarungan melawan Raja Iblis: tinju, lari di atas lengannya, lalu dihantam ke langit
LAMBAT.update(
    tarung1_=((22.9, 1), (23.64, 1), (23.76, .28), (24.38, .28), (24.52, 1), (25.0, 1)),
    tarung2_=((24.8, 1), (25.50, 1), (25.62, .26), (26.34, .26), (26.46, .9), (27.0, .9)),
    tarung3_=((26.9, 1), (27.36, 1), (27.46, .22), (28.02, .22), (28.14, 1), (28.7, 1)),
)
_LEBAR = ((-.56, 0, .36), (.56, 0, -.32))
_R1 = dict(
    siap=pose_raja((0, 1.04, .05), .26, 0, .10, (-10, 15, 9), (10, 14, 7), _LEBAR),
    ancang=pose_raja((.10, 1.26, -.20), -.24, -.12, .90, (-7, 21, 12), (9, 36, -8), ((-.52, .30, .55), (.52, 0, -.46))),
    tinju=pose_raja((-.02, .66, .42), .98, .06, -.35, (-14, 20, -5), (2, 1.4, 17.5), ((-.56, 0, .78), (.50, 0, -.58))),
    tinju_=pose_raja((-.02, .72, .38), .86, .04, -.28, (-14, 18, -3), (2, 1.6, 17.0), ((-.56, 0, .78), (.50, 0, -.58))),
    angkat=pose_raja((.02, .96, .24), .50, .14, .10, (-15, 27, -6), (10, 10, 14), ((-.56, 0, .70), (.52, 0, -.52))),
    tepuk=pose_raja((.04, 1.02, .20), .34, .10, -.62, (8, 27, 10), (12, 10, 12), ((-.56, 0, .66), (.52, 0, -.50))),
    tepuk_=pose_raja((.06, 1.06, .16), .26, .12, -.95, (14, 25, 5), (13, 12, 9), ((-.56, 0, .62), (.52, 0, -.50))),
    goyah=pose_raja((-.06, 1.14, -.24), -.46, .20, .40, (-13, 25, 5), (14, 21, 2), ((-.50, .16, .55), (.54, 0, -.62))),
    goyah_=pose_raja((-.04, 1.10, -.16), -.26, .12, .30, (-12, 18, 6), (13, 17, 4), ((-.52, 0, .50), (.54, 0, -.60))),
    ayun=pose_raja((.08, 1.10, -.10), .10, -.10, 1.05, (-8, 21, 12), (15, 26, -10), ((-.54, 0, .56), (.54, 0, -.56))),
    hantam=pose_raja((-.04, .98, .40), .30, .08, -.80, (-14, 18, -6), (-1, 24.0, 17.5), ((-.54, 0, .74), (.50, 0, -.60))),
    lepas=pose_raja((-.06, 1.04, .32), .12, .14, -1.20, (-13, 17, -8), (-11, 32, 10), ((-.54, 0, .74), (.50, .06, -.52))),
)


@lru_cache(None)
def _raja_tarung(n):
    R = _R1
    k = {1: ((22.6, R["siap"]), (23.10, R["siap"]), (23.44, R["ancang"]), (23.64, R["ancang"]), (23.84, R["tinju"]), (24.10, R["tinju"]), (24.6, R["tinju_"]), (25.2, R["tinju_"])),
         2: ((24.6, R["tinju_"]), (24.95, R["tinju_"]), (25.28, R["angkat"]), (25.46, R["angkat"]), (25.70, R["tepuk"]), (25.86, R["tepuk_"]), (25.96, R["tepuk_"]), (26.14, R["goyah"]), (26.7, R["goyah_"])),
         3: ((26.5, R["goyah"]), (26.90, R["goyah_"]), (27.14, R["ayun"]), (27.26, R["ayun"]), (27.44, R["hantam"]), (27.62, R["lepas"]), (28.6, R["lepas"]))}[n]
    return Pegas(kunci_pose(*k), k[0][0], k[-1][0], 3.4, .50)


def _lengan_kanan(v):
    """Kepalan, siku, dan pundak kanan sang raja (meter dari DM), dihitung seperti di raja.py."""
    B = rot(v[5] * .45) @ roll(v[4]) @ tilt(v[3]) @ rot(v[5] * .55)
    a = v[0:3] + V(0, .16, 0) + B @ V(.62, 1.14, 0)
    q = a + (v[15:18] + V(0, .14, 0) - V(.38, 2.22, 0)) * 1.20
    L, d = .74, q - a
    n = np.linalg.norm(d)
    if n > 1.98 * L:
        q = a + d * (1.98 * L / n)
        d, n = q - a, 1.98 * L
    u = d / n
    t = V(.70, -.60, -.35)
    t = t - u * (t @ u)
    s = a + .5 * d + t / np.linalg.norm(t) * np.sqrt(max(L * L - n * n / 4, 0))
    return [RJ - DM + BR * x for x in (q, s, a)]


SIKAP.update(lari_a=_ubah("lari", condong=(.62, 0)), lari_b=_ubah("lari", condong=(.62, 0)))
SIKAP["lari_a"][6:12] = (-.15, .42, .50, .15, .02, -.58)
SIKAP["lari_b"][6:12] = (-.15, .02, -.58, .15, .42, .50)


@lru_cache(None)
def _dua_tarung(n):
    if n == 1:
        r = Pelaku([(22.8, -1.6, 0, 6.0, pi), (23.42, -1.9, 0, -2.2, pi), (23.60, -2.7, .5, -4.0, pi), (23.86, -6.4, 3.8, -5.6, pi - .5, -pi), (24.18, -9.6, 0, -8.6, pi - .3, -2 * pi), (25.2, -9.6, 0, -13.0, pi, -2 * pi)],
                   [(22.8, "lari"), (23.42, "lari"), (23.54, "jongkok"), (23.72, "udara"), (23.88, "gulung"), (24.04, "gulung"), (24.20, "jongkok"), (24.45, "siaga2"), (25.2, "lari")], "ren", 1.0)
        k = Pelaku([(22.8, 1.6, 0, 7.0, pi), (23.46, 1.8, 0, -.8, pi), (23.62, 2.4, .8, -2.2, pi), (23.88, 3.0, 7.2, -4.0, pi, -1.1 * pi), (24.26, 2.0, 3.3, -6.6, pi, -2 * pi), (25.2, 2.0, 3.3, -6.9, pi, -2 * pi)],
                   [(22.8, "lari"), (23.46, "lari"), (23.58, "jongkok"), (23.76, "udara"), (23.92, "gulung"), (24.12, "udara"), (24.27, "jongkok"), (24.6, "siaga")], "kaito", 1.0)
        return r, k
    if n == 2:
        P = _raja_tarung(2)
        jalan, sikap, t0, t1 = [], [], 24.92, 25.44
        for i in range(12):                                                    # berlari dari kepalan ke siku lalu ke pundak
            t = lerp(t0, t1, i / 11)
            q, s, a = _lengan_kanan(P(t))
            u = i / 11
            c = lerp(q, s, 2 * u) if u < .5 else lerp(s, a, 2 * u - 1)
            jalan.append((t, *(c + V(1.7, .9 + .9 * u, 2.4 - 1.6 * u)), pi, .55 * (1 - u)))
            sikap.append((t, ("lari_a", "lari_b")[i % 2]))
        c = np.array(jalan[-1][1:4])
        g = _raja_kepala(2, 25.98)
        jalan += [(25.58, *(c + V(3.0, 5.0, 3.6)), pi, -.5 * pi), (25.76, *(c + V(4.6, 9.8, 8.0)), pi, -1.3 * pi), (25.98, *(g + V(1.0, 1.0, 6.2)), pi, -2 * pi), (26.3, *(g + V(2.6, -5.0, 9.0)), pi, -2 * pi), (26.8, *(g + V(3.2, -12.0, 13.0)), pi, -2 * pi)]
        sikap += [(25.50, "jongkok"), (25.60, "udara"), (25.70, "gulung"), (25.80, "a_atas"), (25.93, "a_atas"), (26.0, "t_atas"), (26.12, "l_atas"), (26.4, "udara"), (26.8, "udara")]
        r = Pelaku([(24.8, -10.0, 0, -8, pi - .3, 0), (25.26, -7.0, 0, -13.0, pi - .5, 0), (25.42, -6.0, 3.0, -13.0, pi - .4, 0), (25.72, -4.6, 15.0, -8.5, pi - .3, -1.4 * pi), (25.90, -3.0, 20.5, -9.5, pi - .2, -2 * pi), (26.2, -4.6, 20.0, -6.0, pi - .2, -2 * pi), (26.8, -5.5, 12.0, -2.0, pi, -2 * pi)],
                   [(24.8, "lari"), (25.22, "lari"), (25.32, "jongkok"), (25.45, "udara"), (25.60, "gulung"), (25.74, "a_kanan"), (25.85, "a_kanan"), (25.92, "t_kanan"), (26.04, "l_kanan"), (26.4, "udara"), (26.8, "udara")], "ren", 1.0)
        return r, Pelaku(jalan, sikap, "kaito", 1.0)
    r = Pelaku([(26.7, -4.2, 22.5, -6.0, pi, 0), (27.05, -2.6, 25.2, -7.6, pi, 0), (27.42, -1.3, 25.0, -6.0, pi, 0), (27.55, -1.6, 26.0, -4.4, pi, .35 * pi), (27.75, -2.1, 30.5, -.5, pi, 1.6 * pi), (28.05, -1.3, 37.0, 6.0, pi, 4 * pi), (28.7, -.8, 41.0, 8.0, pi, 4 * pi)],
               [(26.7, "udara"), (26.95, "a_kanan"), (27.18, "a_kanan"), (27.34, "tangkis"), (27.44, "tangkis"), (27.52, "kena"), (27.70, "kena"), (27.85, "gulung"), (28.0, "gulung"), (28.15, "udara")], "ren", 1.0)
    k = Pelaku([(26.7, 4.4, 23.0, -5.6, pi, 0), (27.05, 2.7, 25.8, -7.8, pi, 0), (27.42, 1.4, 25.4, -6.0, pi, 0), (27.55, 1.8, 26.5, -4.4, pi, .30 * pi), (27.75, 2.4, 31.2, -.7, pi, 1.7 * pi), (28.05, 1.3, 37.4, 6.0, pi, 4 * pi), (28.7, .8, 41.2, 8.0, pi, 4 * pi)],
               [(26.7, "udara"), (26.98, "a_atas"), (27.20, "a_atas"), (27.35, "tangkis"), (27.45, "tangkis"), (27.53, "kena"), (27.72, "kena"), (27.88, "gulung"), (28.02, "gulung"), (28.17, "udara")], "kaito", 1.0)
    return r, k


def _raja_kepala(n, T):
    v = _raja_tarung(n)(T)
    B = rot(v[5] * .45) @ roll(v[4]) @ tilt(v[3])
    return RJ - DM + BR * (v[0:3] + V(0, .16, 0) + B @ V(0, 1.55, .10) + V(0, .40, .06))


def _naga_bantu(m, T):
    n = Naga([(22.4, 34, 26, 20), (23.2, 27, 20, -10), (23.9, 12, 28, -44), (24.6, -20, 24, -46), (25.2, -30, 18, -18), (25.9, -24, 26, 8), (26.6, 4, 34, 24), (27.3, 28, 30, 4), (28.0, 30, 26, -28), (28.8, 6, 34, -50)], 2, 1.45, 34)
    n.gambar(m, T, DM, .9)


def _luka(m, T, q, p, w, s=1.0):
    """Satu benturan: percikan, gelombang, dan kilap."""
    t = T - q
    if 0 < t < .8:
        percik(m, p, t, 80, 15, int(q * 10) % 60, w, .8, .17 * s, 7)
        gelombang(m, p - V(0, .5, 0), .5 + 16 * t, 1.1 * s, .12 + 1.8 * t, w)
        if t < .10:
            kilau(m, p + 1.5 * unit(m.eye - p), 3.0 * s * (1 - t / .10), m.eye, .3 * w)


def _raja_lihat(m, T, n, r):
    v = napas(_raja_tarung(n)(T), T, .5)
    return raja_(m, T, RJ, 0, v, 0, dict(dict(mata=1.25, kibar=.35, genggam=.9), **r), BR)


def tarung1_(m, T):
    """Tinju raksasa menghantam tanah; keduanya melompat menghindar pada saat terakhir."""
    q = 23.84
    t = T - q
    langit_iblis(m, T, DM + V(2, 3, -6), .18 + .7 * max(0, 1 - 6 * abs(t)))
    _raja_lihat(m, T, 1, dict(buka=.9 * denyut(23.1, 24.2, T), tunduk=.30 * ease(23.6, 23.9, T) - .1, toleh=.25 * ease(23.9, 24.4, T), kibar=.30 + .45 * ease(23.6, 23.8, T) * (1 - .6 * ease(24.0, 24.6, T))))
    for i, z in enumerate(_dua_tarung(1)):
        z.gambar(m, T, DM, 1.6, dict(BANGKIT[i], marah=.95, buka=.5), (0, .2, 0))
        o = z.letak(T)[:3]
        aura(m, T, DM + o, (0, 4)[i], .55)
    if t > 0:
        c = DM + V(2, .1, -6)
        for j in range(3):
            gelombang(m, c, 1 + (30 + 13 * j) * t, 3.6 - .8 * j, .05 + 1.2 * t, (0, 3, 0)[j])
        debu_besar(m, T, c, t, 13, 14, 1, 1.3, 14)
        pecah(m, c + V(0, .4, 0), t, 60, 17, 77, 1.4, (0, 13, 2), 1.7, (ARANG, BATA, BESI))
        percik(m, c + V(0, .6, 0), t, 120, 18, 31, 0, 1.0, .16, 11)
    _naga_bantu(m, T)
    bara_api(m, T, DM + V(0, 3, -6), 18, 120, 24, .5, 8, 0, .11)


def tarung2_(m, T):
    """Kaito berlari di atas lengan sang raja, melompati tamparannya, dan menebas wajahnya."""
    langit_iblis(m, T, RJ + V(0, 26, 12), .20 + .6 * max(0, 1 - 8 * abs(T - 25.98)))
    R = _raja_lihat(m, T, 2, dict(buka=.35 + .6 * ease(26.0, 26.12, T), tunduk=.20 * (1 - ease(25.96, 26.1, T)) - .30 * ease(25.96, 26.1, T), toleh=.65 * ease(24.9, 25.3, T) * (1 - ease(25.5, 25.9, T)) - .35 * ease(25.96, 26.12, T), kibar=.55, api=.45, mata=1.25 - .9 * ease(25.97, 26.04, T) * (1 - ease(26.3, 26.6, T))))
    for i, z in enumerate(_dua_tarung(2)):
        z.gambar(m, T, DM, 1.6, dict(BANGKIT[i], marah=.95, buka=.6), (0, .3, -.4))
        aura(m, T, DM + z.letak(T)[:3], (0, 4)[i], .55)
    for q, i, j in ((25.92, 0, "kanan"), (25.99, 1, "atas")):
        z = _dua_tarung(2)[i].letak(q)
        A = rot(z[3])
        e0, e1 = JEJAK[j]
        c = DM + z[:3] + V(0, 1.75, 0)
        sabet(m, 2.4 * (A @ V(*e0)), 2.4 * (A @ V(*e1)), c + A @ V(0, 0, .3), q - .10, q + .05, T, (0, 4)[i], 1.1, .32)
        _luka(m, T, q, c + A @ V(0, 0, 3.0), (0, 4)[i], 1.6)
    if 24.95 < T < 25.45:                                                      # jejak es di sepanjang lengan
        z = _dua_tarung(2)[1]
        for j in range(5):
            p = DM + z.letak(T - .05 * (j + 1))[:3]
            if T - .05 * (j + 1) > 24.93:
                kristal(m, p - V(0, .3, 0), unit(V(.3 * (-1) ** j, 1, .3)), 1.3 - .18 * j, .28, 0, .03)
    _naga_bantu(m, T)
    bara_api(m, T, RJ + V(0, 12, 14), 18, 120, 28, .5, 8, 0, .12)


def tarung3_(m, T):
    """Sang raja membalas: satu hantaman melontarkan keduanya jauh ke langit."""
    q = 27.43
    t = T - q
    p = DM + V(0, 25.4, -6.6)
    langit_iblis(m, T, p, .20 + 1.0 * max(0, 1 - 7 * abs(t)))
    _raja_lihat(m, T, 3, dict(buka=1.0 * ease(26.95, 27.15, T), tunduk=-.10 - .15 * ease(27.6, 27.9, T), toleh=.35 * ease(27.0, 27.2, T) * (1 - ease(27.3, 27.45, T)) - .15 * ease(27.4, 27.6, T), kibar=.45 + .35 * denyut(27.2, 28.0, T), mata=1.45))
    for i, z in enumerate(_dua_tarung(3)):
        z.gambar(m, T, DM, 1.6, dict(BANGKIT[i], marah=.95 if T < 27.5 else .5, buka=.7, mata=1.2), (0, .1, -.4) if T < q else (0, -1.2, 0))
        aura(m, T, DM + z.letak(T)[:3], (0, 4)[i], .6)
    if t > 0:
        for w in (0, 4):
            percik(m, p, t, 120, 22, 40 + w, w, 1.0, .20, 6)
        for j in range(2):
            gelombang(m, p - V(0, 1.6, 0), .6 + (24 + 14 * j) * t, 1.5, .10 + 1.8 * t, (0, 4)[j])
        if t < .14:
            kilau(m, p + 2.5 * unit(m.eye - p), 6.5 * (1 - t / .14), m.eye, .3)
        for j in range(14):                                                    # garis tenaga ke arah hantaman
            a = 2 * pi * j / 14
            e = V(.8 * cos(a), .5 + .6 * sin(a), 1.0)
            if t < .5 and np.linalg.norm(p + (3 + 35 * t) * e - m.eye) > 9:
                m.rod(p + (2 + 30 * t) * e, p + (4 + 40 * t) * e, .09 * (1 - t / .5), PIJAR, (0, 4, 7)[j % 3], 5)
        for i, z in enumerate(_dua_tarung(3)):                                 # ekor api dan es saat melambung
            for j in range(9):
                s = T - .022 * (j + 1)
                if s > q + .06:
                    c = DM + z.letak(s)[:3] + V(0, 1.4, 0)
                    if np.linalg.norm(c - m.eye) > 2.5:
                        (nyala(m, c, .9 - .08 * j, T, j, condong=(0, -.8, -.3), warna=0) if i == 0 else kristal(m, c, unit(V(.3 * (-1) ** j, -1, -.4)), 1.2 - .10 * j, .22, 0, .025))
    _naga_bantu(m, T)
    bara_api(m, T, RJ + V(0, 14, 18), 18, 120, 30, .5, 8, 0, .13)


def _tengah_tarung(n, berat=.5):
    return lambda T: DM + lerp(_dua_tarung(n)[0].letak(T)[:3], _dua_tarung(n)[1].letak(T)[:3], berat) + V(0, 1.3, 0)


# ============================================================ 6. Shaolin tua
GURU = SC + V(0, 0, 3.0)
PORTAL = SC + V(0, 2.75, 11.0)


def _raja_tekan(T, tekan):
    """Ujung pedangnya tertahan, tetapi badannya terus mendorong: bahu naik turun, tangan kiri mengepal ke depan."""
    v = SIKAP["hunjam"].copy()
    a = 2 * pi * .8 * T
    v[0] += .05 * sin(.5 * a)
    v[4] += .05 * sin(.5 * a + .4) + .010 * sin(31 * T) * tekan
    v[12:15] += np.array([-.14 * sin(a), .22 * sin(a + .8), .30 * sin(a)]) * (.7 + .5 * tekan)
    v[1] += .035 * sin(a)
    v[3] += .030 * sin(a + .7)
    return v


def _tahan(m, T, retak=0.0, tekan=0.0, gambar_raja=True, s=1.0):
    """Sang raja menekan pedangnya; perisai yin-yang menahannya di atas kepala sang guru."""
    g = .10 * sin(31 * T) * tekan
    if gambar_raja:
        raja_(m, T, RJ2 + V(g, 0, 0), 0, _raja_tekan(T, tekan), 1.0, dict(mata=1.4 + .2 * sin(6 * T), buka=.35 + .3 * tekan + .25 * max(0, sin(2.1 * T)), kibar=.5 + .15 * sin(1.7 * T), tunduk=.20 + .12 * sin(1.9 * T), toleh=.16 * sin(1.3 * T)), BR)
    N = V(0, .47, -.88)
    taiji(m, TAMENG + V(.3 * g, .3 * g, 0), N, 3.0 * s, 0, retak)
    pusaran(m, T, TAMENG, N, 3.0 * s, 46)
    for j in range(5):                                                         # percikan di ujung pedang
        t = (T * 2.3 + j / 5) % 1
        percik(m, TAMENG - .3 * N, .45 * t, 9, 11, int(T * 2.3 + j / 5) % 50 + j, (0, 7)[j % 2], .5, .09, 7)


def _guru(m, T, o, v, r=None, tongkat_=1.0, yaw=pi):
    return sosok(m, T, "guru", o, yaw, v, 1.0, 0, 0, tongkat_, r or {}, (0, .2, .6))


def guru_(m, T):
    """Seorang Shaolin tua berdiri menghalangi, menahan sang raja dengan satu telapak tangan."""
    langit_iblis(m, T, TAMENG, .20 + .05 * sin(23 * T) + .5 * max(0, 1 - 2.5 * (T - 44.15)))
    _tahan(m, T, 0, .5)
    _guru(m, T, GURU, "tahan", dict(marah=.5, sihir=.6))
    r = 1 - ease(44.4, 45.2, T)
    _dua_jatuh(m, T, dict(mata=lerp(1.15, .2, r), tunduk=-.42, buka=.35 * (1 - r), sedih=.5))
    for j in range(3):
        t = (T * .9 + j / 3) % 1
        gelombang(m, GURU + V(0, .1, 0), .8 + 9 * t, .7, .15 + .85 * t, (7, 1)[j % 2])
    bara_api(m, T, SC, 14, 90, 16, .4, 8, 0, .08)


def yinyang_(m, T):
    """Separuh cahaya putih, separuh hitam: yin dan yang."""
    langit_iblis(m, T, TAMENG, .22)
    _tahan(m, T, 0, .5)
    _guru(m, T, GURU, "tahan", dict(marah=.5, sihir=.6))
    _dua_jatuh(m, T, dict(mata=1.1, tunduk=-.42, buka=.25, sedih=.3))
    bara_api(m, T, SC, 14, 90, 16, .4, 8, 0, .08)


def bisik_(m, T):
    """Aku tidak bisa mengalahkannya. Aku hanya bisa menahannya selama satu tarikan napas."""
    b = bicara(T) if T < 53.35 or 54.0 < T < 56.4 else 0
    k = ease(53.9, 56.4, T)
    langit_iblis(m, T, TAMENG, .20 + .06 * k * sin(29 * T))
    _tahan(m, T, .10 + .80 * k, .6 + .8 * k)
    v = lerp(SIKAP["tahan"], SIKAP["tahan2"], k)
    _guru(m, T, GURU + V(.02 * sin(37 * T) * k, 0, .9 * k), v, dict(marah=.45, sedih=.25, buka=b, sihir=.6, toleh=.42 * ease(52.2, 52.6, T), mata=.9))
    _dua_jatuh(m, T, dict(mata=1.1, tunduk=-.30, buka=.1, sedih=.4))
    for i in range(8):
        t = (1.3 * T + i / 8) % 1
        m.ball(GURU + V(.9 * sin(5 * i), 5.0 - 5.0 * t * t, 1.2 * cos(3 * i)), .035 * k + .001, PIJAR, (3, 7)[i % 2], n=6, m=5)
    bara_api(m, T, SC, 14, 90, 16, .4, 8, 0, .08)


def _portal(m, T, r, N=(0, 0, -1), c=None):
    c = PORTAL if c is None else c
    if r > .02:
        taiji(m, c, N, r, 2, .5)
        pusaran(m, 1.6 * T, c, V(*N), r, 60, 1.1, 5)


def gerbang_(m, T):
    """Ia membuka sebuah gerbang, hanya cukup untuk tiga orang."""
    k = 57.02
    r = 2.75 * (ease(k, 57.65, T) + .08 * denyut(57.55, 58.1, T))
    langit_iblis(m, T, PORTAL if T > k else TAMENG, .20 + .7 * max(0, 1 - 3.5 * abs(T - k - .1)))
    _tahan(m, T, .93, 1.3)
    v = kw(T, *[(t, *SIKAP[n]) for t, n in ((56.5, "tahan2"), (56.75, "gerbang_a"), (56.95, "gerbang_a"), (57.08, "gerbang_b"), (57.6, "gerbang_b"), (59, "tahan2"))])
    _guru(m, T, GURU + V(0, 0, .9), v, dict(marah=.7, buka=.4 * denyut(56.8, 57.4, T), sihir=1.0, toleh=.3))
    _dua_jatuh(m, T, dict(mata=1.15, tunduk=-.10, toleh=0, buka=.25, sedih=.2))
    _portal(m, T, r)
    t = T - k - .08
    if t > 0:
        for w in (7, 1):
            percik(m, PORTAL, t, 80, 13, 20 + w, w, 1.0, .10, 4)
            gelombang(m, PORTAL - V(0, 2.6, 0), .6 + 20 * t, 1.6, .06 + 1.1 * t, w)
    bara_api(m, T, SC, 14, 90, 16, .4, 8, 0, .08)


SIKAP.update(gerbang_a=_ubah("tahan2", kanan=(.75, 2.75, -.35), arah=(.25, .90, -.45), puntir=.75), gerbang_b=_ubah("tahan2", kanan=(.55, 1.55, -.85), arah=(.15, .10, -1.0), puntir=1.05))


# ------------------------------------------------------------ kedua klan berbalik menghadang
@lru_cache(None)
def _baris_hadang():
    r = np.random.default_rng(44).random((5, 170))
    x = 25 * (2 * r[0] - 1)
    z = -1.5 - 12 * r[1]
    ok = (np.abs(x) > 2.8) | (z < -5)
    return np.stack((x, 0 * x, z), 1)[ok], r[:, ok]


SAHABAT = (SC + V(-1.15, 0, -1.6), SC + V(1.15, 0, -1.9))                       # samurai dan ninja yang saling menolong di danau


def _musuh_datang(m, T, z0=-14.0, laju=2.2, n=210):
    r = np.random.default_rng(46).random((5, n))
    x = 34 * (2 * r[0] - 1)
    p = np.stack((x, 0 * x, z0 - 26 * r[1] + laju * (T - 59.0)), 1)
    iblis(m, SC + p, .4 * (r[2] - .5), T, 12, 2.3, s=.90)


@lru_cache(None)
def _raja_mengamuk():
    k = [(58.0, "hunjam"), (59.1, "hunjam"), (59.7, _ubah("raja_angkat", condong=(-.20, .06), puntir=.70)), (60.35, "raja_angkat"), (60.75, _ubah("raja_angkat", pinggul=(0, 1.18, -.10), condong=(-.26, -.06), puntir=.85)), (61.05, "t_atas"), (61.5, "l_atas"), (62.3, "a_atas"), (63, "a_atas")]
    return Pegas(kunci_pose(*k), 58.0, 63.0, 1.9, .50)


def balik_(m, T):
    """Dan kedua klan berbalik menghadang para iblis."""
    langit_iblis(m, T, SC + V(0, 8, -14), .16)
    raja_(m, T, RJ2, .10 * sin(1.6 * T), napas(_raja_mengamuk()(T), T, .6), 1.0, dict(mata=1.4, buka=.6, kibar=.45, tunduk=.25), BR)
    _sembilan(m, T, None, "maju", jalan=.8, geser=lambda j: V(np.sign(JB_[j][1]) * 9.0 if j else -19, 0, -8 + 2.6 * (T - 59)))
    _musuh_datang(m, T)
    p, r = _baris_hadang()
    w = np.clip((T - 59.5 - .8 * r[2]) / .45, 0, 1)
    prajurit(m, SC + p, pi * w * w * (3 - 2 * w), np.where(w > .95, np.where(T > 61.2 + .5 * r[3], "acung", "siaga"), "diam"), T, 41, r[4], sela=3.2)
    for i, (o, g, d) in enumerate(zip(SAHABAT, ("sam", "nin"), (-1, 1))):      # keduanya menoleh sekali, mengangguk, lalu berbalik
        w = ease(60.55 + .1 * i, 61.05 + .1 * i, T)
        v = lerp(SIKAP["tegak"], SIKAP["siaga"] if i == 0 else SIKAP["siaga2"], w)
        sosok(m, T, g, o, lerp(-.25 * d, pi, w) if d > 0 else lerp(.25, pi, w), v, 1.0, 0, 0, 1.0, dict(tunduk=.38 * denyut(59.7, 60.35, T)), (0, .1, -.7))
    bara_api(m, T, SC + V(0, 0, -6), 18, 110, 16, .4, 8, 0, .09)


def hidup_(m, T):
    """Agar Ren dan Kaito bisa hidup."""
    langit_iblis(m, T, PORTAL, .18)
    u = ease(62.25, 63.75, T)
    r = 2.85 * (1 - ease(63.55, 64.05, T))
    z = lerp(8.0, 11.9, u ** 1.3)
    if z < 11.4:
        o = SC + V(0, 0, z + .5)
        v = _ubah("tegak", kiri=(-.85, 1.75, .35), kanan=(.85, 1.75, .35), condong=(-.18, 0))
        _guru(m, T, o, v, dict(marah=.4, sedih=.4), 0.0)
        for i, (n, d) in enumerate((("ren", -1), ("kaito", 1))):               # ditarik mundur; tangan mereka masih menggapai
            q = SC + V(1.05 * d, .05 * abs(sin(9 * T)), z - .1)
            w = _ubah("condong", kiri=(-.30 if d > 0 else -.55, 2.25, 1.10), kanan=(.45, 2.45, 1.15), condong=(-.30, 0))
            sosok(m, T, n, q, pi, w, 1.0, 0, 0, 0.0, dict(marah=0, sedih=1.0, mata=1.2, buka=(.35, .95)[i] * (.7 + .3 * sin(17 * T)), tali=0), (0, .1, .8))
    _portal(m, T, r)
    if r < 2.6:
        gelombang(m, PORTAL, max(.1, r), .5, .3, 7)
    r_ = np.random.default_rng(48).random((4, 26))                             # punggung para prajurit yang berlari menghadang
    p = np.stack((np.sign(r_[0] - .5) * (1.9 + 7 * r_[1]), 0 * r_[0], 9 - 5.5 * (T - 61.4) * (.8 + .5 * r_[2]) + 6 * r_[3]), 1)
    prajurit(m, SC + p, pi, "serbu", T, 51, r_[2], sela=2.6)
    bara_api(m, T, SC + V(0, 0, 6), 12, 90, 12, .4, 8, 0, .07)


# ============================================================ 7. kuil di atas awan
def awan_(m, T, n=16, r0=34, r1=74, y=-15.0, laju=.35):
    q = np.random.default_rng(71).random((4, n))
    for j in range(n):
        a = 2 * pi * q[0, j] + .015 * laju * 3 * T
        R = r0 + (r1 - r0) * q[1, j]
        c = KL + V(R * sin(a), y + 7 * q[2, j], R * cos(a))
        if np.linalg.norm(c - m.eye) > 16:
            gumpalan(m, c, 4.5 + 5.5 * q[3, j], j, T)


def bangau(m, T, c, n=7, benih=3):
    q = np.random.default_rng(benih).random((3, n))
    for j in range(n):
        p = c + V(2.4 * (j - n / 2) + 6.0 * T % 60, 1.1 * abs(j - n / 2) * .6 + .5 * sin(T + j), 1.5 * abs(j - n / 2))
        burung(m, p, V(1, 0, 0), T + q[0, j], 1.2, KERTAS, j)


def kuil_(m, T):
    """Mereka terbangun di sebuah kuil di atas awan."""
    langit_kuil(m, T, KL, .0)
    awan_(m, T)
    bangau(m, T - 64, KL + V(-22, 12, 14))
    for i, (g, d) in enumerate((("ren", -1), ("kaito", 1))):
        sosok(m, T, g, KL + V(1.4 * d, 0, 1.0), .3 * d, "limbung2", 1.0, 0, 0, 0, dict(marah=0, sedih=.8, mata=.6, tali=0))
    sosok(m, T, "guru", KL + V(0, 0, -3.5), 0, "tegak", 1.0, 0, 0, 1.0, {})


def air_mata(m, T, c, yaw, tunduk, i=0):
    """Dua butir air mata jatuh dari wajah."""
    for j in range(2):
        t = (1.1 * T + .5 * j + .3 * i) % 1
        p = c + rot(yaw) @ V((-1) ** j * .14, -.15 - 1.4 * t * t, .50)
        m.ball(p, .030 * (1 - .3 * t), ES, 0, n=8, m=6)


def tangis_(m, T):
    """Tidak ada waktu untuk menangis."""
    langit_kuil(m, T, KL, .0)
    awan_(m, T, 10)
    for i, (g, d) in enumerate((("ren", -1), ("kaito", 1))):
        o = KL + V(1.15 * d, 0, 1.0)
        a = ease(67.50, 67.80, T)
        sosok(m, T, g, o, .18 * d, "limbung2" if i else "lutut", 1.0, 0, 0, 0, dict(marah=.25 * a, sedih=1.0 - .5 * a, mata=lerp(.45, 1.1, a), tali=0, tunduk=lerp(.45, -.12, a), toleh=-.1 * d))
        if T < 67.5:
            air_mata(m, T, o + V(0, 2.0, .25), .18 * d, 0, i)
    k = ease(67.28, 67.46, T)
    v = lerp(SIKAP["a_atas"], SIKAP["tancap"], k)
    o = KL + V(3.1, 0, 2.7)
    a = V(.62, 2.6 - 1.55 * k, 0)
    vv = _ubah("tegak", kanan=tuple(a), arah=(0, -1, 0))
    sosok(m, T, "lin", o, -2.1, vv, .94, 0, 0, 1.0, dict(marah=.4))
    t = T - 67.45
    if t > 0:
        gelombang(m, o + V(-.3, .05, .5), .3 + 13 * t, .8, .08 + 1.3 * t, 7)
        debu(m, o + V(-.3, 0, .5), t, 1.6, 10, .8, .5)


SIKAP.update(sila=_ubah("tegak", pinggul=(0, .50, 0), condong=(.06, 0), kiri=(-.52, .74, .58), kanan=(.52, .74, .58)))
SIKAP["sila"][6:12] = (.26, .06, .46, -.26, .06, .62)


def es_(m, T):
    """Ren duduk di bawah air terjun beku."""
    c = KL + TEBING + V(0, .5, 4.6)
    langit_kuil(m, T, c, .0)
    awan_(m, T, 8)
    g = .018 * sin(43 * T)
    sosok(m, T, "ren", c + V(g, 0, 0), 0, "sila", 1.0, 0, 0, 0, dict(marah=.6, sedih=.2, mata=.02 if T < 69.5 else 1.0, senyum=-.4, tali=0, buka=.12 * (sin(15 * T) > 0)), (0, -.3, -.2))
    q = np.random.default_rng(8).random((4, 16))
    for j in range(16):                                                        # es tumbuh di pundak dan rambutnya
        a = 2 * pi * q[0, j]
        kristal(m, c + V(.42 * sin(a), 1.35 + .9 * q[1, j], .28 * cos(a) - .12), unit(V(sin(a), .8, cos(a) - .3)), .22 + .22 * q[2, j], .05, 0, .012)
    for j in range(3):                                                         # napasnya membeku
        t = (.8 * T + j / 3) % 1
        asap(m, (c + V(.1 * j - .1, 1.72 + .35 * t, .62 + .55 * t))[None], .07 + .16 * t, .42 + .54 * t, 3, j)
    salju_turun(m, T, c + V(0, 0, 1.5), 4, 90, .35, 9, 31, .6, .035)
    for j in range(7):                                                         # serpihan es jatuh menimpanya
        t = (1.2 * T + q[3, j]) % 1
        kristal(m, c + V(2.4 * (q[0, j] - .5), 11 - 11.5 * t * t, -.3 + .6 * q[1, j]), V(0, -1, 0), .8, .09, 0, .016)


def arang_(m, T):
    """Kaito berjalan menyeberangi bara yang membara."""
    c = KL + BARA
    langit_kuil(m, T, c + V(0, 1, 0), .06)
    awan_(m, T, 8)
    x = -4.2 + 2.6 * (T - 70.2)
    f = 1.15 * (T - 70.2)
    v = SIKAP["tegak"].copy()
    for e, k in ((-1, 6), (1, 9)):
        a = 2 * pi * f + (e > 0) * pi
        v[k:k + 3] = (.15 * e, .42 * max(0, sin(a)), .44 * cos(a))
    v[1] += .06 * abs(sin(2 * pi * f))
    v[12:18] = (-.86, 1.85 + .12 * sin(9 * T), .10, .86, 1.85 - .12 * sin(9 * T), .10)
    v[4] = .07 * sin(2 * pi * f)
    o = c + V(x, .22, 0)
    sosok(m, T, "kaito", o, pi / 2, v, 1.0, 0, 0, 0, dict(marah=.55, sedih=.75, mata=.34, senyum=-.9, buka=.05, tali=0), (0, -.1, -.5))
    for j in range(9):
        t = T - 70.0 - .22 * j
        if 0 < t < 1.4:
            xx = -4.2 + 2.6 * (.22 * j - .2)
            asap(m, (c + V(xx, .5 + 1.6 * t, .15 * (-1) ** j))[None], .16 + .40 * t, .30 + .48 * t, 3, j)
    kobaran(m, T, c + np.array([V(-9.6 + 1.6 * j, .15, 1.95 * (-1) ** j) for j in range(13)]), .75, 0, 4)
    bara_api(m, T, c, 7, 90, 5, .5, 8, 0, .05)


# ------------------------------------------------------------ Lin
def _putar_tongkat(T, w=9.0):
    """Tongkat berputar di depan badan."""
    a = w * T
    return (.95 * cos(a), .95 * sin(a), .10)


def lin_(m, T):
    """Setiap hari, seorang Shaolin muda bernama Lin."""
    langit_kuil(m, T, KL, .0)
    awan_(m, T, 10)
    u = ease(73.75, 74.05, T)
    v = _ubah("siaga", kiri=(-.12, 1.85, .72), kanan=(.18, 1.80, .72), puntir=0.0)
    v[18:21] = _putar_tongkat(T)
    v = lerp(v, SIKAP["lin_siap"], u)
    if u > .5:
        v[18:21] = SIKAP["lin_siap"][18:21]
    sosok(m, T, "lin", KL + V(0, 0, 0), 0, v, .94, 0, 0, 1.0, dict(marah=.35, senyum=.25), (0, 0, -.8))
    for i, (g, d) in enumerate((("ren", -1), ("kaito", 1))):
        sosok(m, T, g, KL + V(4.2 * d, 0, -3.0), -.95 * d, ("siaga", "siaga2")[i], 1.0, 0, 0, .02, dict(marah=.6, tali=0))
    _hari(m, T)


def _hari(m, T):
    """Kelopak dan daun melayang di pelataran."""
    daun_gugur(m, .8 * T, KL + V(0, 0, 0), 9, 26, MERAHMUDA, .25, 8, 61)


SIKAP.update(lin_siap=_s_lin if "_s_lin" in globals() else _ubah("siaga2", kiri=(-.45, 1.55, .72), kanan=(.62, 1.75, .05), arah=(-.62, -.10, .78)),
             lin_tangkis=_ubah("tangkis", kiri=(-.62, 2.55, .55), kanan=(.62, 2.55, .55), arah=(-1.0, .02, 0)))


@lru_cache(None)
def _latih():
    """Dua lawan satu: tangkis, tusuk balik, tendang, lalu sapuan yang menjatuhkan keduanya."""
    lin = Pelaku([(74.4, 0, 0, 0, -pi / 2), (74.85, 0, 0, 0, -pi / 2), (75.10, .15, 0, .1, pi / 2 - .2), (75.35, .5, 0, .1, pi / 2), (75.55, .1, 0, 0, -pi / 2), (75.75, -.5, .9, 0, -pi / 2), (75.95, 0, 0, 0, -pi / 2), (76.05, 0, 0, 0, -pi / 2 + .5), (76.32, 0, 0, 0, -pi / 2 + .5 + 2 * pi), (76.7, 0, 0, 0, .1 + 2 * pi - 0), (78.4, 0, 0, 0, .0 + 2 * pi)],
                 [(74.4, "lin_siap"), (74.72, "lin_tangkis"), (74.95, "lin_tangkis"), (75.08, "a_tusuk"), (75.18, "a_tusuk"), (75.27, "t_tusuk"), (75.42, "l_tusuk"), (75.56, "a_tendang"), (75.64, "a_tendang"), (75.72, "t_tendang"), (75.88, "l_tendang"), (76.0, "a_sapu"), (76.1, "a_sapu"), (76.22, "t_sapu"), (76.4, "l_sapu"), (76.85, "lin_siap"), (77.4, "tegak"), (78.4, "tegak")], "lin", .94)
    ren = Pelaku([(74.4, -3.4, 0, 0, pi / 2), (74.80, -1.75, .25, 0, pi / 2), (75.0, -1.9, 0, 0, pi / 2), (75.4, -2.4, 0, .3, pi / 2), (75.62, -1.6, 0, .2, pi / 2), (75.74, -1.7, .1, .2, pi / 2), (75.92, -2.9, .2, .2, pi / 2, -.3), (76.05, -2.0, 0, .3, pi / 2), (76.20, -1.7, 0, .3, pi / 2), (76.42, -2.3, 1.75, .6, pi / 2, -4.2), (76.68, -3.0, -.90, 1.0, pi / 2, -2.5 * pi), (78.4, -3.1, -.90, 1.0, pi / 2, -2.5 * pi)],
                 [(74.4, "a_atas"), (74.70, "a_atas"), (74.84, "t_atas"), (75.0, "l_atas"), (75.3, "siaga"), (75.48, "a_kanan"), (75.62, "t_kanan"), (75.76, "kena_muka"), (75.95, "kena_muka"), (76.08, "maju"), (76.24, "udara"), (76.45, "kena"), (76.68, "rebah"), (78.4, "rebah")], "ren", 1.0)
    kai = Pelaku([(74.4, 4.4, 0, .3, -pi / 2), (74.95, 2.6, 0, .2, -pi / 2), (75.14, 1.95, 0, .1, -pi / 2), (75.28, 2.0, 0, .1, -pi / 2), (75.50, 3.3, .35, .1, -pi / 2, -.4), (75.75, 3.1, 0, .1, -pi / 2), (76.05, 2.1, 0, -.2, -pi / 2), (76.24, 1.7, 0, -.3, -pi / 2), (76.46, 2.3, 1.8, .5, -pi / 2, -4.2), (76.72, 3.0, -.90, .9, -pi / 2, -2.5 * pi), (78.4, 3.1, -.90, .9, -pi / 2, -2.5 * pi)],
                 [(74.4, "lari"), (74.9, "a_tusuk"), (75.02, "a_tusuk"), (75.14, "t_tusuk"), (75.30, "kena"), (75.52, "kena"), (75.72, "jongkok"), (75.95, "maju"), (76.12, "maju"), (76.28, "udara"), (76.5, "kena"), (76.72, "rebah"), (78.4, "rebah")], "kaito", 1.0)
    return lin, ren, kai


def latih_(m, T):
    langit_kuil(m, T, KL, .0)
    awan_(m, T, 10)
    lin, ren, kai = _latih()
    lin.gambar(m, T, KL, 1.0, dict(marah=.5, senyum=.1, buka=.4 * denyut(76.0, 76.5, T)))
    for i, k in enumerate((ren, kai)):
        k.gambar(m, T, KL, .02 if T < 76.3 else 0, dict(marah=.8 if T < 76.2 else .1, sedih=.6 * (T > 76.2), mata=1.1 if T < 76.6 else .7, buka=.5, tali=0))
    for i, k in enumerate((ren, kai)):                                         # pedangnya terpental
        if T > 76.3:
            t = T - 76.3
            c = KL + k.letak(76.3)[:3] + V(0, 1.8, 0) + V((-1, 1)[i] * 3.2 * min(t, .9), 5.2 * t - 5.6 * t * t if t < .95 else -1.6, 1.6 * min(t, .9))
            D = unit(V(sin(13 * min(t, .9) + i), cos(13 * min(t, .9) + i), .3)) if t < .9 else unit(V((-1, 1)[i], .04, .5))
            c[1] = max(c[1], KL[1] + .12)
            bilah_patah(m, c, D, 0, 1.9)
    for q, c, w in ((74.86, V(-.75, 2.75, 0), 3), (75.28, V(1.45, 1.6, .1), 7), (75.72, V(-1.35, 2.2, .1), 7), (76.24, V(-1.2, .5, .3), 7), (76.27, V(1.2, .5, -.3), 7)):
        benturan(m, KL + c, T - q, int(100 * q) % 60, 1.0, w)
    if 76.02 < T < 76.75:
        a1 = lerp(0, 2 * pi, ease(76.05, 76.34, T))
        a = np.linspace(max(0, a1 - 2.6), max(.05, a1), 19) + .4
        sabetan(m, KL + V(0, .55, 0) + 1.9 * np.stack((np.sin(a), 0 * a, np.cos(a)), 1), .32 * np.stack((np.sin(a), 0 * a, np.cos(a)), 1), .08 + .9 * ease(76.34, 76.75, T), 7)
    for i, k in enumerate((ren, kai)):
        t = T - 76.66 - .04 * i
        c = KL + k.letak(76.7)[:3] * V(1, 0, 1)
        debu(m, c, t, 2.0, 12, .9, .7)
        if 0 < t < .9:
            gelombang(m, c, .4 + 8 * t, .7, .1 + 1.2 * t, 3)
    _hari(m, T)


LAMBAT.update(latih_=((74.3, 1), (76.05, 1), (76.16, .26), (77.10, .26), (77.30, 1.0), (78.5, 1.0)))


def _dua_bangkit(m, T, t0, t1, t2):
    """Ren bangun lebih dulu, lalu menarik Kaito berdiri dan memapahnya."""
    a, b = ease(t0, t1, T), ease(t1 - .15, t2, T)
    kr, kk = KL + V(lerp(-1.55, -.62, a), 0, 1.35), KL + V(lerp(1.15, .55, b), 0, 1.35)
    v = lerp(SIKAP["lutut"], SIKAP["tegak"], a)
    w = lerp(SIKAP["limbung2"], SIKAP["tegak"], b)
    bahu = kr + V(.30, 2.35, -.12)
    tangan = lerp(kk + V(-.45, 1.0, .7), bahu, b)
    v = tangan_ke(np.array(v), kr, .15, 1.0, lerp(kr + V(.6, 1.2, .5), tangan, ease(t0 + .1, t1, T)) if b < .3 else lerp(tangan, kk + V(.05, 1.35, -.30), ease(.3, 1, b)), True)
    w = tangan_ke(np.array(w), kk, -.15, 1.0, tangan, False)
    w[4] = .16 * (1 - b) + .06
    sosok(m, T, "ren", kr, .15, v, 1.0, 0, 0, 0, dict(marah=.3, sedih=.15, mata=1.0, senyum=.05, tali=0, toleh=.45 * (1 - ease(t2, t2 + .3, T))))
    sosok(m, T, "kaito", kk, -.15, w, 1.0, 0, 0, 0, dict(marah=.2, sedih=.4 * (1 - b), mata=1.0, senyum=.05, tali=0, toleh=-.35 * (1 - ease(t2, t2 + .3, T))))


def ajar_(m, T):
    """Kalian bertarung berdampingan."""
    langit_kuil(m, T, KL, .0)
    awan_(m, T, 10)
    b = bicara(T) if T < 79.95 else 0
    v = _ubah("tegak", kiri=(-.30, 1.80 + .12 * sin(3 * T), .72), kanan=(.62, 1.55, .20), arah=(.02, 1.0, .05))
    sosok(m, T, "lin", KL + V(0, 0, -.6), 0, v, .94, 0, 0, 1.0, dict(marah=.25, buka=1.2 * b, senyum=.1, tunduk=.10, toleh=.12 * sin(1.7 * T)))
    for i, (g, d) in enumerate((("ren", -1), ("kaito", 1))):
        sosok(m, T, g, KL + V(2.5 * d, 0, 2.7), pi - .5 * d, ("lutut", "limbung2")[i], 1.0, 0, 0, 0, dict(marah=.2, sedih=.4, tali=0, tunduk=-.25))


def pikul_(m, T):
    """Sekarang, saling pikullah."""
    langit_kuil(m, T, KL, .0)
    awan_(m, T, 10)
    b = bicara(T) if 80.7 < T < 82.6 else 0
    sosok(m, T, "lin", KL + V(3.6, 0, 3.9), -2.4, _ubah("tegak", kanan=(.62, 1.55, .20), arah=(.02, 1.0, .05)), .94, 0, 0, 1.0, dict(buka=b))
    _dua_bangkit(m, T, 80.65, 81.35, 82.05)
    sosok(m, T, "guru", KL + V(-3.6, 0, -4.5), .4, "tegak", 1.0, 0, 0, 1.0, dict(senyum=.3))


# ------------------------------------------------------------ hari keseratus
def kepingan(m, c, s, R=eye3, nyala_=0.0):
    """Satu kepingan salju bercabang enam."""
    for j in range(6):
        a = 2 * pi * j / 6
        d = R @ V(sin(a), cos(a), 0)
        n = R @ V(cos(a), -sin(a), 0)
        m.rod(c, c + s * d, .070 * s, PIJAR if nyala_ > .5 else ES, 7 if nyala_ > .5 else 0, 6)
        m.rod(c, c + s * d, .110 * s, 3, 0, 6)
        for t, L in ((.45, .34), (.72, .24)):
            for e in (-1, 1):
                q = c + t * s * d
                m.rod(q, q + L * s * unit(d + .9 * e * n), .050 * s, PIJAR if nyala_ > .5 else ES, 7 if nyala_ > .5 else 0, 5)
                m.rod(q, q + L * s * unit(d + .9 * e * n), .085 * s, 3, 0, 5)


def _telapak(m, T, gaya, o, r, p):
    v = _ubah("tegak", condong=(.10, 0))
    v = tangan_ke(v, o, 0, 1.0, p + V(-.16, -.12, -.02), False)
    v = tangan_ke(v, o, 0, 1.0, p + V(.16, -.12, -.02), True)
    sosok(m, T, gaya, o, 0, v, 1.0, 0, 0, 0, r)


def serpih_(m, T):
    """Sekeping salju jatuh ke dalam api Ren, dan tidak meleleh."""
    o = KL + V(-1.2, 0, 0)
    p = o + V(0, 1.95, .95)
    u = ease(85.2, 85.9, T)
    langit_kuil(m, T, p, .05 + .12 * u)
    awan_(m, T, 8)
    _telapak(m, T, "ren", o, dict(marah=.0, mata=lerp(.9, 1.25, ease(84.4, 85.0, T)), senyum=lerp(-.1, .25, u), buka=.30 * denyut(85.3, 86.6, T), tunduk=.18, tali=0, sedih=.1), p)
    for j in range(8):
        a = 2 * pi * j / 8
        nyala(m, p + V(.13 * sin(a), -.04, .13 * cos(a)), .15 + .03 * sin(9 * T + j), T, j, warna=0)
    nyala(m, p + V(0, -.02, 0), .30, T, 9, warna=0)
    y = kw(T, (82.6, 1.55), (84.5, .42), (85.1, .34), (86.6, .40))
    x = .35 * sin(1.9 * T) * (1 - ease(83.6, 84.5, T))
    R = rot(.55 * sin(1.3 * T)) @ tilt(.12) @ roll(.5 * T)
    kepingan(m, p + V(x, y, .20), .20 + .04 * u, R, 0)
    if T > 85.15:
        t = T - 85.15
        for j in range(12):
            a = 2 * pi * j / 12 + 1.5 * T
            m.ball(p + V(x, y, .20) + (.26 + .10 * sin(3 * T + j)) * V(cos(a), sin(a), .2 * sin(2 * a)), .018, PIJAR, 4, n=6, m=5)
        if t < .4:
            kilau(m, p + V(x, y, .20) + .3 * unit(m.eye - p), .26 * (1 - t / .4), m.eye, .3)
    salju_turun(m, T, KL + V(0, 0, 1), 7, 60, .14, 8, 21, .5, .035)


def percik_(m, T):
    """Setitik bara menyala di dalam es Kaito, dan tidak padam."""
    o = KL + V(1.2, 0, 0)
    p = o + V(0, 1.95, .95)
    u = ease(86.95, 88.0, T)
    langit_kuil(m, T, p, .04 + .16 * u)
    awan_(m, T, 8)
    _telapak(m, T, "kaito", o, dict(marah=.0, mata=lerp(.9, 1.25, u), senyum=lerp(-.1, .25, ease(89.0, 89.5, T)), buka=.30 * denyut(88.9, 90.3, T), tunduk=.18, tali=0, sedih=.1), p)
    kristal(m, p + V(0, -.08, 0), V(0, 1, 0), .82, .20, 0, .018)
    for j in range(6):
        a = 2 * pi * j / 6 + .3
        kristal(m, p + V(.13 * sin(a), -.08, .13 * cos(a)), unit(V(.55 * sin(a), 1, .55 * cos(a))), .42 + .08 * (j % 2), .10, 0, .014)
    if u > .02:
        g = u * (1 + .12 * sin(11 * T))
        z = p + V(0, .30, .17)
        nyala(m, z, .20 * g, T, 3, warna=0)
        m.ball(z + V(0, .04, .06), .055 * g, PIJAR, 7, n=9, m=7)
        for j in range(10):
            a = 2 * pi * j / 10 - 1.7 * T
            m.ball(z + (.30 + .08 * sin(4 * T + j)) * V(cos(a), sin(a), .2 * cos(2 * a)), .016 * u, PIJAR, 0, n=6, m=5)
        t = T - 87.4
        if 0 < t < .4:
            kilau(m, z + .3 * unit(m.eye - z), .26 * (1 - t / .4), m.eye, .3)
    salju_turun(m, T, KL + V(0, 0, 1), 7, 60, .14, 8, 21, .5, .035)


def _menghalangi(m, p, c, lebar=1.9):
    """True bila titik p menutupi tokoh di c dari kamera."""
    d = c - m.eye
    L = np.linalg.norm(d)
    w = (p - m.eye) @ d / L
    return np.linalg.norm(p - m.eye) < 4.2 or 0 < w < L - 1 and np.linalg.norm(p - m.eye - w * d / L) < lebar


BANGUN3 = 91.62
MENYATU = (dict(marah=.45, senyum=.05, mata=1.05, sinar=1.0, campur=1, tali=0), dict(marah=.4, senyum=.05, mata=1.0, sinar=1.0, campur=1, tali=0))


def aura3(m, T, o, w, u, s=1.0):
    """Kekuatan yang menyatu: api berinti es dan es berinti api."""
    a = 2 * pi * np.arange(11) / 11 + .9 * T
    for j, z in enumerate(a):
        p = o + s * V(.80 * sin(z), .12 + .30 * (j % 3), .80 * cos(z))
        if np.linalg.norm(p - m.eye) < 2.2:
            continue
        if (j % 4 != 0) == (w == 0):
            nyala(m, p, .46 * u * s, T, j, warna=0)
        else:
            kristal(m, p, unit(V(.3 * sin(z), 1, .3 * cos(z))), .64 * u * s, .09, 0, .016)


def satu3_(m, T):
    """Sekarang tidak ada lagi yang bisa dirobek."""
    t = T - BANGUN3
    u = ease(90.4, BANGUN3, T)
    langit_kuil(m, T, KL + V(0, 2, 0), .05 + .15 * u + (.8 * max(0, 1 - 2.5 * t) if t > 0 else 0))
    awan_(m, T + 6 * max(0, t), 14)
    for i, (g, d) in enumerate((("ren", -1), ("kaito", 1))):
        y = .9 * ease(91.0, 92.2, T) + .12 * sin(2.2 * T + i)
        o = KL + V(.62 * d, max(0, y), 0)
        v = lerp(SIKAP["tegak"], SIKAP["panggil"] if t > -.1 else SIKAP["siaga2"], ease(90.6, BANGUN3, T))
        sosok(m, T, g, o, .55 * d, v, 1.0, 0, 0, 0, dict(MENYATU[i], sinar=u, buka=.45 * denyut(91.4, 92.6, T)), (0, .8, -.3))
        aura3(m, T, o, (0, 4)[i], .5 * u + .6 * (t > 0))
    k = np.arange(34) / 34                                                     # dua pusaran: api dan es, bertukar inti
    L = ease(90.5, 92.1, T)
    for w in (0, 4):
        g = 2 * pi * (1.8 * k + .8 * T) + (pi if w else 0)
        R = 2.2 + 3.6 * k
        p = KL + np.stack((R * np.cos(g), 13 * k * L + .2, R * np.sin(g)), 1)
        for j in range(34):
            if k[j] > L or _menghalangi(m, p[j], KL + V(0, 2.8, 0)):
                continue
            if (w == 0) != (j % 6 == 0):
                nyala(m, p[j], .85 * L, T, j, warna=0)
            else:
                kristal(m, p[j], unit(V(-sin(g[j]), .7, cos(g[j]))), 1.05 * L, .16, 0, .02)
    if t > 0:
        for j, w in enumerate((0, 4, 7)):
            gelombang(m, KL + V(0, .1, 0), .6 + (24 - 5 * j) * t, 2.0 - .4 * j, .06 + .85 * t, w)
        m.rod(KL + V(0, 2, 0), KL + V(0, 90, 0), .55 * max(0, 1 - t / 1.6) + .05, PIJAR, 7, 13)
        for w in (0, 4):
            percik(m, KL + V(0, 2, 0), t, 120, 18, 30 + w, w, 1.4, .14, 6)
    sosok(m, T, "lin", KL + V(-6.5, 0, -5.5), .8, "tangkis", .94, 0, 0, 1.0, dict(mata=1.2, senyum=.4))
    sosok(m, T, "guru", KL + V(6.5, 0, -6), -.8, "tegak", 1.0, 0, 0, 1.0, dict(senyum=.4), (0, .2, -1.4))


LAMBAT.update(satu3_=((89.9, 1), (91.55, 1), (91.68, .30), (92.55, .30), (92.72, 1.0), (94.2, 1.0)))


GERBANG_K = KL + V(0, 2.75, 22.6)


def seratus_(m, T):
    """Seratus hari di gunung; lalu gerbang terbuka dan mereka bertiga melangkah masuk."""
    langit_kuil(m, T, KL, .0)
    awan_(m, 4 * T, 14, 40, 90, -13)
    u = min(1.0, (T - 93.35) / 1.25)
    matahari_(m, T, KL + V(lerp(74, -40, u), lerp(58, 92, sin(pi * min(1, .15 + .8 * u))), 215), 13.0)
    r = 2.75 * ease(94.15, 94.50, T)
    if r > .05:
        taiji(m, GERBANG_K, V(0, 0, -1), r, 2, .5)
    if r > .3:
        pusaran(m, 1.5 * T, GERBANG_K, V(0, 0, -1), r, 50, 1.0, 5)
    jalan = ease(94.48, 94.62, T)
    z = 19.6 + 4.6 * max(0, T - 94.52) ** 1.25
    for i, (g, x, y) in enumerate((("ren", 1.5, 0), ("lin", 0.0, 0), ("kaito", -1.5, 0))):
        q = z - (0, .55, .1)[i] * jalan
        if q > 22.75:                                                              # sudah melewati gerbang
            continue
        v = SIKAP["tegak"].copy()
        for e, k in ((-1, 6), (1, 9)):
            a = 2 * pi * (2.0 * T) + (e > 0) * pi + .4 * i
            v[k:k + 3] = lerp(v[k:k + 3], np.array([.17 * e, .38 * max(0, sin(a)), .60 * cos(a)]), jalan)
        sosok(m, T, g, KL + V(x * (1 - .28 * jalan), 0, q), y, v, (1.0, .94, 1.0)[i], 0, 0, (0, 1.0, 0)[i], dict() if g == "lin" else dict(tali=0), (.4, .3, -1.0))
    bangau(m, T - 93, KL + V(-14, 11, 44))


# ============================================================ 8. satu malam di dunia iblis
IN = V(1000.0, 0, 0)                                                           # kenangan: danau yang pecah


def danau_kenangan(m):
    bidang(m, IN + V(0, -.55, 0), 330, AIR)
    for x, z, r, h, b in ((0, -90, 60, 18, 3), (-90, -70, 60, 26, 5), (90, -80, 64, 24, 6)):
        bukit_salju(m, IN + V(x, -2, z), r, h, b)
    q = np.random.default_rng(3).random((4, 46))
    d = [(-1.6, 0, 3.3, .3)] + [(26 * (2 * q[0, j] - 1), 22 * (2 * q[1, j] - 1), 1.8 + 2.2 * q[2, j], q[3, j]) for j in range(46)]
    for i, (x, z, R, w) in enumerate(d):
        if i and np.hypot(x + 1.6, z) < R + 3.6 or i and abs(x - 2.2) < R + 1.0 and abs(z) < R + 1.2:
            continue
        a = 2 * pi * np.arange(8) / 7 + 6 * w
        rr = R * (1 + .12 * np.sin(3 * a + 5 * w))
        o = np.stack((rr * np.sin(a), 0 * a, rr * np.cos(a)), 1)
        lap = np.stack([o * k + V(0, h, 0) for k, h in ((.02, .04), (.94, .04), (1.0, -.04), (.97, -.7), (.5, -1.0))]) + IN + V(x, 0, z)
        n = np.stack([np.broadcast_to(up, o.shape), np.broadcast_to(up, o.shape), unit(o + V(0, 2, 0)), unit(o + 1e-6), unit(o - V(0, 2, 0))])
        b = np.dot(np.cross(lap[1, 0] - lap[0, 0], lap[1, 1] - lap[1, 0]), up) > 0
        f = (lambda z_: z_) if b else (lambda z_: z_[:, ::-1])
        m.add(f(lap[:3]), 232, 0, f(n[:3]), None, False)
        m.add(f(lap[2:]), ES, 0, f(n[2:]), None, False)


def abu_turun(m, T, c, r=10.0, n=120, h=11.0, laju=.07):
    """Abu jatuh pelan seperti salju."""
    q = np.random.default_rng(15).random((5, n))
    u = (laju * T * (.7 + .6 * q[3]) + q[0]) % 1
    p = c + np.stack((2 * r * (q[1] - .5) + .9 * np.sin(1.1 * T + 9 * q[4]), h * (1 - u), 2 * r * (q[2] - .5) + .5 * np.cos(.9 * T + 7 * q[4])), 1)
    ok = np.linalg.norm(p - m.eye, axis=1) > 1.6
    _butir_abu_().taruh(m, p[ok], 6 * q[4][ok] + .8 * T, (.05 + .06 * q[3])[ok])


@lru_cache(None)
def _butir_abu_():
    return Cetakan(lambda m: bola(m, V(0, 0, 0), V(.6, .16, .5), CAT, tilt(.5), 0, UBAN, 6, 4))


def asap_sisa(m, T, titik=((-12, -14), (15, -8), (-22, 6), (24, 12), (8, -26), (-7, 22))):
    for j, (x, z) in enumerate(titik):
        for i in range(4):
            t = (.16 * T + i / 4 + .13 * j) % 1
            p = AB + V(x + 2.5 * t * t * 3, .8 + 13 * t, z)
            if np.linalg.norm(p - m.eye) > 6:
                asap(m, p[None], .8 + 2.4 * t, .34 + .62 * t, 4, i + 5 * j)


def medan(m, T, pusat, cahaya=.0, raja_=.0):
    langit_abu(m, T, pusat, cahaya)
    abu_turun(m, T, np.asarray(m.eye) * V(1, 0, 1) + unit((np.asarray(pusat) - m.eye) * V(1, 0, 1)) * 8)
    raja_duduk(m, T, raja_, 0, AB, 0, dict(api=.35))


def malam_(m, T):
    """Hanya satu malam di dunia iblis."""
    medan(m, T, AB + V(0, 2, 0), 0, .35)
    bara_api(m, T, AB, 30, 70, 12, .2, 8, 0, .10)


GERBANG_A = AB + V(0, 2.75, 33.0)


def _bertiga(m, T, z, sikap=None, r=None, u=1.0, langkah=0.0, jarak=1.75, senjata=0.0, yaw=pi):
    for i, (g, d) in enumerate((("ren", -1), ("lin", 0), ("kaito", 1))):
        o = AB + V(jarak * d, 0, z + (.7 if d == 0 else 0))
        v = (SIKAP["tegak"] if sikap is None else sikap[i]).copy()
        if langkah > .02:
            for e, k in ((-1, 6), (1, 9)):
                a = 2 * pi * (1.15 * T) + (e > 0) * pi + .4 * i
                v[k:k + 3] = lerp(v[k:k + 3], np.array([.17 * e, .34 * max(0, sin(a)), .46 * cos(a)]), langkah)
            v[1] += .05 * abs(sin(2 * pi * 1.15 * T)) * langkah
        x = dict(MENYATU[0 if d < 0 else 1], sinar=u) if d else dict(marah=.3)
        sosok(m, T, g, o, yaw, v, .94 if d == 0 else 1.0, 0, 0, 1.0 if d == 0 else senjata, dict(x, **(r[i] if r else {})), (0, .1, -.7))
        if d and u > .1:
            aura3(m, T, o, (0, 4)[i // 2], .55 * u)


def tiga_(m, T):
    """Maka mereka bertiga kembali."""
    medan(m, T, AB + V(0, 2, 28), .06)
    r = 2.75 * ease(97.15, 97.62, T)
    taiji(m, GERBANG_A, V(0, 0, -1), r, 2, .5) if r > .05 else None
    if r > .3:
        pusaran(m, 1.5 * T, GERBANG_A, V(0, 0, -1), r, 50, 1.0, 5)
    z = kw(T, (97.4, 33.6), (97.85, 32.6), (99.35, 27.6), (99.8, 27.0))
    if T > 97.75:
        _bertiga(m, T, z, None, None, 1.0, 1 - ease(99.3, 99.65, T))


def henti_(m, T):
    """Di mulut gerbang, mereka berhenti."""
    medan(m, T, AB + V(0, 2, 26), .03)
    a = ease(99.95, 100.6, T)
    e = dict(marah=.45 * (1 - a), sedih=1.0 * a, mata=lerp(1.0, 1.2, a), buka=.28 * a, sinar=1 - .9 * a)
    _bertiga(m, T, 27.0, None, (e, dict(marah=.3 * (1 - a), sedih=a, mata=1.1, buka=.15 * a), e), 1 - .9 * a, 0, 1.38)
    taiji(m, GERBANG_A, V(0, 0, -1), 2.75, 2, .5)


def lautan_(m, T):
    """Ribuan pedang patah berdiri di atas abu."""
    medan(m, T, AB + V(0, 2, 6), .0, .35)
    _bertiga(m, T, 27.0, None, (dict(tunduk=.1, sedih=.8, marah=0),) * 3, .06)


def ingat_(m, T):
    """Samurai yang dulu menjulurkan tangannya ke dalam air."""
    suasana(m, T, IN + V(0, 2, 0), .05, .1)
    kubah(m, 0)
    u = ease(105.3, 106.5, T)
    p = IN + V(1.35 - .75 * u, .95 + .75 * u, .15)                             # genggaman kedua tangan
    o = IN + V(-.35, .04, 0)
    v = _ubah("lutut", pinggul=(0, .80, .10), condong=(.62 - .30 * u, 0), puntir=0)
    v = tangan_ke(v, o, pi / 2, 1.05, p, True)
    sosok(m, T, "sam", o, pi / 2, v, 1.05, 0, 0, 0, {}, (0, -.1, -.5))
    q = IN + V(lerp(2.25, 1.45, u), lerp(-2.35, -1.05, u) + .06 * sin(3 * T), .15)
    w = _ubah("tegak", condong=(.10, 0), kiri=(-.7, 1.9, .5))
    w = tangan_ke(w, q, -pi / 2, 1.0, p, True)
    sosok(m, T, "nin", q, -pi / 2, w, 1.0, 0, 0, 0, {}, (0, -.3, -.4))
    percik(m, IN + V(1.9, -.4, .2), T - 105.35, 50, 5, 3, 4, .9, .07, 8)
    for j in range(3):
        t = ((T - 104.3) * .8 + j / 3) % 1
        gelombang(m, IN + V(1.9, -.52, .2), .5 + 3.2 * t, .10, .3 + .7 * t, 4)
    salju_turun(m, T, IN, 7, 110, .2, 9, 31)


def _sepasang(m, T, tutup=0.0):
    """Samurai dan ninja terbaring berdampingan, tangan mereka masih bertaut."""
    for g, d, i in (("sam", -1, 0), ("nin", 1, 1)):
        v = SIKAP["rebah"].copy()
        k = (15, 18) if d < 0 else (12, 15)
        v[k[0]:k[1]] = (-.66 * d, 1.42, .08)
        k = (12, 15) if d < 0 else (15, 18)
        v[k[0]:k[1]] = (.34 * d, 1.62, .42)                                    # tangan lain di dada
        sosok(m, .3 * T, g, AB + V(.68 * d, -.95, .10 * d), 0, v, 1.0, -pi / 2, .05 * d, 0, dict(tutup=tutup[i] if isinstance(tutup, tuple) else tutup, toleh=.20 * -d, tunduk=(.22, .50)[i]), (0, -.6, -.3))
    from pejuang import _bilah
    for x, z, y, w in ((-2.0, -.8, .9, 0), (2.1, -.5, -.7, 4)):                # pedang mereka tertancap di sisi
        D = unit(V(.10 * y, -1, .12))
        _bilah(m, AB + V(x, 1.75, z), D, 1.9, .06, PERAK, None, .02)


def sahabat_(m, T):
    """Kini terbaring di samping ninja yang pernah ia tarik dari air."""
    medan(m, T, AB, .02)
    _sepasang(m, T)


def tutup_(m, T):
    """Kaito menutup mata mereka."""
    medan(m, T, AB, .02)
    a, b = ease(109.98, 110.32, T), ease(110.42, 110.76, T)
    _sepasang(m, T, (b, a))
    o = AB + V(2.15, 0, -1.75)
    kn, ks = AB + V(.70, .98, -1.30), AB + V(-.66, .98, -1.45)
    p = kw(T, (109.4, *(kn + V(.8, 1.0, 0))), (109.9, *(kn + V(.05, .10, -.12))), (110.3, *(kn + V(0, .06, .22))), (110.45, *(ks + V(.35, .30, -.12))), (110.55, *(ks + V(0, .10, -.12))), (110.85, *(ks + V(0, .06, .22))), (111.1, *(ks + V(.3, .4, .2))))
    v = _ubah("lutut", condong=(.55, 0), puntir=.1)
    v = tangan_ke(v, o, -pi / 2 + .25, 1.0, p, False)
    sosok(m, T, "kaito", o, -pi / 2 + .25, v, 1.0, 0, 0, 0, dict(marah=0, sedih=1.0, mata=.55, tali=0, tunduk=.35), (0, -.2, -.4))
    air_mata(m, T, o + V(-.55, 1.75, .1), -pi / 2, 0, 1)


def panji_satu(m, a, D, T, kibar=.6, L=5.4):
    """Panji kedua klan yang dijahit menjadi satu: separuh merah, separuh biru, ujungnya sobek."""
    D = unit(D)
    m.rod(a - 1.4 * D, a + L * D, .060, CAT, COKELAT, 9)
    m.rod(a - 1.4 * D, a + L * D, .088, 3, 0, 9)
    bola(m, a + (L + .10) * D, V(.13, .13, .13), CAT, garis=.02, v=EMAS, n=11, b=8)
    s = unit(np.cross(D, V(0, 0, 1)) + 1e-6)
    s = s if s[0] > 0 else -s
    f = np.cross(s, D)
    nk = 13
    x = np.linspace(0, 1, nk)
    for w, y0, y1 in ((MERAH, .0, -1.0), (NAVY, -1.0, -2.0)):
        y = np.linspace(y0, y1, 4)
        q = np.zeros((4, nk, 3))
        for i in range(4):
            robek = 1 - .14 * (i % 2) - .10 * abs(sin(2.7 * i + (w == NAVY)))
            for j in range(nk):
                u = x[j] * robek
                q[i, j] = a + (L - .15 + y[i] - (1 - kibar) * 1.5 * u) * D + 3.1 * u * (.35 + .65 * kibar) * s + f * (.34 * u * sin(5.5 * T - 6 * u + .5 * y[i]))
        lembar(m, q, CAT, w)
    c = a + (L - 1.15) * D + .95 * (.35 + .65 * kibar) * s + f * .16 * sin(5.5 * T - 1.8)
    for e in (-1, 1):
        n = 21
        t = np.linspace(0, pi, n)
        for p, q_ in zip(t, t[1:]):                                            # matahari di atas, bulan di bawah
            P = lambda z: c + .52 * (cos(z) * s + sin(z) * D) + .07 * e * f
            Q = lambda z: c + .52 * (cos(z) * s - sin(z) * D) + .07 * e * f
            m.rod(P(p), P(q_), .055, CAT, EMAS, 6)
            m.rod(Q(p), Q(q_), .055, CAT, KERTAS, 6)


def panji_(m, T):
    """Ren mengambil panji mereka."""
    medan(m, T, AB + V(-3, 2, -4), .03)
    u = ease(111.25, 112.2, T)
    o = AB + V(-3.2, 0, -3.6)
    a = lerp(o + V(-.55, .75, .75), o + V(-.62, 1.75, .45), u)
    D = unit(lerp(V(-.9, .16, .35), V(.04, 1, .05), u))
    panji_satu(m, a, D, T, .15 + .6 * u)
    v = lerp(SIKAP["jongkok"], SIKAP["tegak"], u)
    yaw = .25
    v = tangan_ke(v, o, yaw, 1.0, a, False)
    v = tangan_ke(v, o, yaw, 1.0, a + .55 * D, True)
    sosok(m, T, "ren", o, yaw, v, 1.0, 0, 0, 0, dict(marah=.25 * u, sedih=.9 - .5 * u, mata=.85, tali=0, tunduk=.35 * (1 - u)), (0, -.1, -.6))
    if u < .9:
        q = np.random.default_rng(5).random((3, 16))
        for j in range(16):
            t = min(1, max(0, (T - 111.3 - .3 * q[0, j]) / .9))
            if 0 < t < 1:
                m.ball(a + (1 + 4 * q[1, j]) * D - V(0, 2.4 * t * t, 0) + .3 * V(q[2, j] - .5, 0, 0), .04, CAT, UBAN, n=6, m=4)


def tatap_(m, T):
    """Lalu ia menatap ke arah takhta."""
    u = ease(113.1, 113.7, T)
    medan(m, T, AB + V(0, 18, -40), .04 + .06 * u, 1.2 * u)
    o = AB + V(0, 0, 9.0)
    v = _ubah("tegak", kiri=(-.62, 1.75, .45))
    sosok(m, T, "ren", o, pi, v, 1.0, 0, 0, 0, dict(marah=.4, tali=0, tunduk=lerp(.30, -.22, ease(112.6, 113.2, T))), (0, .0, -.6))
    panji_satu(m, o + rot(pi) @ V(-.62, 1.75, .45), V(.03, 1, 0), T, .65)


NYALA3 = 116.40


def akhir_(m, T):
    """Berdirilah. Kami belum selesai."""
    b = bicara(T) if 114.2 < T < 115.0 or 115.65 < T < 116.35 else 0
    u = ease(116.35, 116.75, T)
    t = T - NYALA3
    medan(m, T, AB + V(0, 4, 8), .04 + .10 * u + (.5 * max(0, 1 - 3 * t) if t > 0 else 0), 1.2)
    o = AB + V(0, 0, 9.0)
    v = _ubah("tegak", kiri=(-.62, 1.75, .45))
    r = dict(MENYATU[0], marah=.75, sedih=0, buka=1.15 * b, sinar=max(.0, ease(115.4, 115.9, T)), tunduk=-.10)
    sosok(m, T, "ren", o, pi, v, 1.0, 0, 0, 0, r, (0, .1, -.7))
    panji_satu(m, o + rot(pi) @ V(-.62, 1.75, .45), V(.03, 1, 0), T, .65 + .3 * u)
    j = ease(115.6, 116.5, T)                                                  # Kaito dan Lin melangkah ke sisinya
    for g, d in (("kaito", -1), ("lin", 1)):
        z = lerp(3.4, .35, j)
        w = SIKAP["tegak"].copy()
        k = 1 - ease(116.2, 116.6, T)
        for e, i in ((-1, 6), (1, 9)):
            a = 2 * pi * 1.3 * T + (e > 0) * pi
            w[i:i + 3] = lerp(w[i:i + 3], np.array([.17 * e, .34 * max(0, sin(a)), .44 * cos(a)]), k)
        w = lerp(w, SIKAP["siaga2" if d < 0 else "lin_siap"], .75 * u)
        rr = dict(MENYATU[1], marah=.6, sinar=max(u, j)) if d < 0 else dict(marah=.55, sinar=u)
        sosok(m, T, g, o + V(2.0 * d, 0, z), pi, w, 1.0 if d < 0 else .94, 0, 0, 1.0 if d > 0 else 0, rr, (0, .1, -.7))
        if d < 0 and u > .05:
            aura3(m, T, o + V(2.0 * d, 0, z), 4, .7 * u)
    if u > .05:
        aura3(m, T, o, 0, .7 * u)
    if t > 0:
        for i, w in enumerate((0, 4, 7)):
            gelombang(m, o + V(0, .1, 0), .5 + (20 - 4 * i) * t, 1.5, .06 + .75 * t, w)
        bara_api(m, T, o, 9, 90, 10, .5, 8, 0, .06)
    if T > 116.6:                                                              # para jenderal melangkah keluar dari kegelapan di kaki takhta
        e = ease(116.6, 117.7, T)
        for i, (w, x, z, s) in enumerate(JB_):
            if i:
                _jenderal(m, T, i, AB + V(1.05 * x, 0, -31 - 7 * (1 - e)), 0, .92 * s, "akhir", 1 - ease(117.4, 117.7, T), dict(mata=1.25 * e))



def akhir2_(m, T):
    """Kekuatan mereka menyala bersama di hadapan sang raja dan para jenderalnya."""
    akhir_(m, T)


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


def dunia(m):
    medan_abu(m)
    danau_kenangan(m)
    wilayah_monster(m)


# #################################################################### PART 4
# ============================================================ tubuh yang luruh menjadi abu
class Abu:
    """gambar(m, T) menggambar tubuh; sejak detik a sampai b tubuh itu luruh dari kepala ke kaki dan abunya terbang."""

    def __init__(self, gambar, a, b, dasar, tinggi=19.0, n=1500, angin=(5.0, 1.2, 1.5), benih=7):
        from engine.core import Mesh
        self.g, self.a, self.b, self.H, self.angin = gambar, a, b, tinggi, np.array(angin, float)
        s = Mesh()
        s.eye = np.asarray(dasar, float) + V(0, tinggi * .6, 60.0)
        gambar(s, a + .25)
        q = s.pack()[0][:, :3].astype(float)
        r = np.random.default_rng(benih)
        self.p = q[r.integers(0, len(q), n)]
        self.lahir = np.interp(np.clip(self._u(self.p[:, 1]), 0, 1), [0, 1], [a, b])
        self.r = r.random((5, n))

    def _u(self, y):
        return (((1 - y / 32) * .80 + .24) / 1.22 - self._awal()) / (1.02 - self._awal())

    def _awal(self):
        return ((1 - self.H / 32) * .80 + .06) / 1.22 - .02

    def gambar(self, m, T):
        u = (T - self.a) / (self.b - self.a)
        if u < 1:
            n0 = len(m.v)
            hasil = self.g(m, T)
            if u > 0:
                w = lerp(self._awal(), 1.02, u)
                for i in range(n0, len(m.v)):
                    z = m.v[i] = np.array(m.v[i], "f4")
                    if z[0, 9] == 3:                                           # garis tepi ikut luruh
                        z[:, 9] = 242
                    z[:, 10] += 100.0 * (1 + round(200 * min(1.0, w)))
        r = self.r
        umur = .8 + 1.2 * r[0]
        t = (T - self.lahir - .2 * (r[1] - .5)) / umur
        ok = (t > 0) & (t < 1)
        if ok.any():
            w, s = t[ok], (t * umur)[ok]
            olak = np.stack((np.sin(3.1 * s + 9 * r[3][ok]), np.cos(2.7 * s + 7 * r[4][ok]), np.sin(2.3 * s + 5 * r[2][ok])), 1) * (.9 * w)[:, None]
            x = self.p[ok] + s[:, None] * self.angin + (.5 * s * s)[:, None] * V(1, 1.6, 0) * r[2][ok][:, None] + olak
            g = (.10 + .22 * r[4][ok] ** 3) * np.sin(pi * np.clip(w, 0, 1) ** .55) ** .8
            dekat = np.linalg.norm(x - m.eye, axis=1) > 2.0
            c = r[3][ok]
            for j, k in enumerate((ARANG, BESI)):
                i = dekat & (c < .82) & (np.arange(len(c)) % 2 == j)
                if i.any():
                    _serpih_abu(k).taruh(m, x[i], 9 * c[i], g[i])
            i = dekat & (c >= .82)
            if i.any():
                bara(m, x[i], .42 * g[i], 0)


@lru_cache(None)
def _serpih_abu(w):
    return Cetakan(lambda m: bola(m, V(0, 0, 0), V(.5, .34, .42), CAT, tilt(.4), 0, w, 6, 5))


# ============================================================ latar bersama
def takhta(m, T, api=1.0):
    takhta_batu(m, DM)
    if api > .02:
        api_takhta(m, T, DM, api)


GUNUNG = DM + V(0, 0, 250.0)


def gunung(m, u=0.0, T=0.0):
    """Gunung batu di belakang mereka. u = kemajuan puncaknya tergelincir setelah ditebas."""
    def lereng(y0, y1, geser, putar_):
        n, k = 41, 9
        a = np.linspace(0, 2 * pi, n)
        y = np.linspace(y0, y1, k)
        q = np.zeros((k, n, 3))
        for i, h in enumerate(y):
            R = 92 * max(.02, (1 - h / 128.0)) ** .85 * (1 + .13 * np.sin(3 * a + .03 * h) + .08 * np.sin(7 * a + .05 * h))
            q[i] = np.stack((R * np.sin(a), 0 * a + h + (.22 * R * np.sin(a) if h in (y0, y1) and h == 58 else 0), R * np.cos(a)), 1)
        c = V(0, 58, 0)
        q = (q - c) @ putar_.T + c + geser + GUNUNG
        lembar(m, q, CAT, BESI)
        return q
    lereng(0, 58, V(0, 0, 0), eye3)
    if u < .985:
        lereng(58, 127, V(-120 * u ** 1.15, -26 * u ** 1.15 - 120 * u ** 2.6, 0), roll(.75 * u ** 1.6))


TIGA = (("ren", "siaga", 0), ("lin", "lin_siap", 0), ("kaito", "siaga2", 0))


def bertiga4(m, T, z=-6.0, sikap=("siaga", "lin_siap", "siaga2"), yaw=pi, u=.8, jarak=2.0, rasa=None, x0=0.0, y=0.0):
    for i, (g, d) in enumerate((("ren", -1), ("lin", 0), ("kaito", 1))):
        o = DM + V(x0 + jarak * d, y, z + (.8 if d == 0 else 0))
        v = napas(SIKAP[sikap[i]], T, .35, i)
        r = dict(MENYATU[0 if d < 0 else 1], marah=.75, sinar=1.0) if d else dict(marah=.6)
        r.update((rasa or {}) if not isinstance(rasa, tuple) else rasa[i])
        sosok(m, T, g, o, yaw, v, .94 if d == 0 else 1.0, 0, 0, 1.0, r, (0, .1, -.8))
        if d and u > .05:
            aura3(m, T, o, (0, 4)[i // 2], .5 * u)


def udara_abu(m, T, c=None, r=14, n=80):
    bara_api(m, T, DM + V(0, 0, -10) if c is None else c, r, n, 14, .35, 8, 0, .07)


# ============================================================ 1. sembilan jenderal menuruni tangga
BARIS9 = [(-8.6, 0, 0), (8.6, 0, 1), (-15.5, 1, 8), (15.5, 1, 3), (-9.5, 2, 4), (9.5, 2, 5), (-23, 1, 6), (23, 1, 7), (-17, 2, 2)]


def _tinggi_tangga(z):
    """Tinggi pijakan undakan takhta pada z (dihitung dari DM)."""
    j = (-40.2 - z) / 3.6
    return 0.0 if j < 0 else 2.2 * min(7.0, np.floor(j) + ease(.0, .45, j - np.floor(j)))


def _turun(m, T, laju=4.6, z0=-50.0):
    for x, b, j in BARIS9:
        w = JB_[j][0]
        z = z0 - 9.5 * b + laju * T + .8 * sin(1.3 * j)
        o = DM + V(x * (1 + .05 * max(0, z + 40)), _tinggi_tangga(z), z)
        f = .82 * T + .17 * j
        v = napas(SIKAP[("siaga", "siaga2", "maju")[j % 3]], T, .6, j)
        v = melangkah(v, T + .21 * j, .82, 1.15)
        v[15:18] += (0, .12 * sin(2 * pi * f), 0)
        sosok(m, T, "oni", o, -.012 * x, v, 6.8, 0, 0, 1.0, dict(JENDRAL[w], mata=1.25, buka=.30 + .5 * max(0, sin(1.9 * T + 2.1 * j)) ** 2, toleh=.22 * sin(.9 * T + j), tunduk=.18), (0, .1, -.4))
        for d in (0, 1):                                                       # debu tiap telapak menghantam undakan
            t = (.82 * (T + .21 * j) + .5 * d) % 1
            if t < .45 and z > -44:
                debu_besar(m, T, o + V(1.6 * (2 * d - 1), 0, 2.0), 1.1 * t, 3.4, 6, 4, .7, j + 9 * d)


def turun9_(m, T):
    """Sembilan jenderal menuruni tangga untuk membunuh tiga orang."""
    langit_abu(m, T, DM + V(0, 20, -44), .10)
    takhta(m, T)
    raja_duduk(m, T, 1.25, 0, DM, 0, dict(api=.7))
    _turun(m, T)
    bertiga4(m, T, -7.0, jarak=1.9)
    udara_abu(m, T, DM + V(0, 0, -12))


def wajah4_(m, T):
    """Tidak seorang pun dari mereka naik kembali."""
    langit_abu(m, T, DM + V(0, 3, -10), .06)
    gunung(m)
    k = ease(4.75, 5.10, T)
    v = [lerp(SIKAP[a], SIKAP[b], k) for a, b in (("siaga", "a_kanan"), ("lin_siap", "a_sapu"), ("siaga2", "a_kiri"))]
    for i, (g, d) in enumerate((("ren", -1), ("lin", 0), ("kaito", 1))):
        o = DM + V(1.35 * d, 0, -7.0 + (-.9 if d == 0 else 0))
        r = dict(MENYATU[0 if d < 0 else 1], marah=.85, sinar=1.0) if d else dict(marah=.7)
        sosok(m, T, g, o, pi, napas(v[i], T, .3, i), .94 if d == 0 else 1.0, 0, 0, 1.0, dict(r, tunduk=.10 - .16 * k), (.2, .1, -.9))
        if d:
            aura3(m, T, o, (0, 4)[i // 2], .35 + .5 * k)
    udara_abu(m, T, DM + V(0, 0, -4), 9)


# ============================================================ 2. tiga lawan sembilan
LAMBAT.update(
    laga1_=((5.7, 1), (6.82, 1), (6.94, .24), (7.56, .24), (7.70, 1), (8.4, 1)),
    laga2_=((8.0, 1), (9.02, 1), (9.14, .24), (9.72, .24), (9.86, 1), (10.4, 1)),
)
MAJU.update(laga1_=.35, laga2_=.30)
PJ = DM + V(0, 0, -20.0)


def _rasa_jen(w, T, **k):
    return dict(JENDRAL[w], mata=1.2, buka=.5, **k)


@lru_cache(None)
def _laga(n):
    """Pelaku tiap babak: pahlawan, lalu para jenderal."""
    if n == 1:                                                                 # Ren: menghindari kapak, menjejak gagangnya, menebas dada
        h = Pelaku([(6.0, -2.5, 0, 14.0, pi), (6.55, -1.6, 0, 8.6, pi), (6.72, 2.4, .5, 7.6, pi, 0, -.6), (6.90, 3.4, 0, 6.8, pi, 0, 0), (7.08, 2.8, 6.4, 5.4, pi, -.8 * pi), (7.32, .9, 11.6, 3.6, pi, -2 * pi), (7.48, -2.2, 11.2, 4.2, pi, -2 * pi), (7.95, -4.6, 0, 9.0, pi, -2 * pi), (8.8, -4.8, 0, 9.4, pi, -2 * pi)],
                   [(6.0, "lari"), (6.5, "lari"), (6.66, "hindar"), (6.86, "jongkok"), (6.98, "udara"), (7.12, "gulung"), (7.22, "a_kanan"), (7.28, "a_kanan"), (7.34, "t_kanan"), (7.50, "l_kanan"), (7.75, "udara"), (7.95, "jongkok"), (8.3, "l_atas")], "ren", 1.3)
        a = Pelaku([(6.0, 0, 0, -9.5, 0), (6.5, 0, 0, -6.4, 0), (7.32, .2, 0, -6.4, 0), (7.6, .6, 0, -9.0, -.1), (8.8, .8, 0, -10.0, -.1)],
                   [(6.0, "maju"), (6.30, "a_atas"), (6.56, "a_atas"), (6.72, "t_atas"), (6.86, "l_atas"), (7.10, "siaga"), (7.31, "siaga"), (7.42, "kena"), (7.8, "limbung"), (8.8, "limbung2")], "oni", 5.6)
        b = Pelaku([(6.0, -16, 0, -20.0, .5), (7.0, -11.5, 0, -15.0, .5), (7.6, -11.0, 0, -14.5, .5), (8.8, -11.0, 0, -15.0, .5)],
                   [(6.0, "maju"), (7.0, "a_kanan"), (7.7, "a_kanan"), (7.9, "siaga")], "oni", 5.6)
        return h, a, b
    h = Pelaku([(8.0, 3.0, 0, 13.0, pi), (8.52, 2.2, 0, 3.0, pi), (8.72, .8, 0, -4.0, pi), (8.92, .2, 0, -11.0, pi, 0, 0), (9.04, .2, .6, -15.0, 2 * pi - .5), (9.16, -.6, 13.0, -13.0, 2 * pi, 0), (9.27, -1.4, 19.0, -7.0, 2 * pi, 1.3 * pi), (9.36, -1.5, 17.6, -2.8, 2 * pi, 2 * pi), (9.47, -.9, 13.0, -2.0, 2 * pi, 2 * pi), (9.56, .1, 9.0, -1.4, 2 * pi, 2 * pi), (9.86, -.2, 0, 1.2, 2 * pi, 2 * pi), (10.9, -.3, 0, 1.8, 2 * pi, 2 * pi)],
               [(8.0, "lari"), (8.5, "lari"), (8.66, "jongkok"), (8.88, "a_sapu"), (8.97, "t_sapu"), (9.05, "jongkok"), (9.12, "udara"), (9.22, "gulung"), (9.34, "a_atas"), (9.43, "a_atas"), (9.50, "t_atas"), (9.60, "l_atas"), (9.86, "jongkok"), (10.3, "siaga2")], "kaito", 1.3)
    a = Pelaku([(8.0, -1.0, 0, -12.5, 0), (8.45, -.4, 0, -9.0, 0), (9.0, 0, 0, -8.5, 0), (9.50, 0, 0, -8.5, 0), (9.7, 0, 0, -9.4, 0), (10.9, 0, 0, -9.6, 0)],
               [(8.0, "a_tusuk"), (8.42, "a_tusuk"), (8.56, "t_tusuk"), (8.84, "l_tusuk"), (9.0, "limbung"), (9.48, "limbung"), (9.60, "kena"), (10.0, "limbung"), (10.9, "limbung2")], "oni", 5.6)
    b = Pelaku([(8.0, 17, 0, -22.0, -.5), (9.0, 12.0, 0, -17.5, -.5), (10.9, 11.0, 0, -16.6, -.5)],
               [(8.0, "maju"), (8.7, "a_kiri"), (9.6, "a_kiri"), (9.9, "siaga")], "oni", 5.6)
    return h, a, b


@lru_cache(None)
def _abu_laga(n, i, w, a, b, tinggi=15.5):
    z = _laga(n)[i]
    return Abu(lambda m, T: z.gambar(m, T, PJ, 1.0, _rasa_jen(w, T)), a, b, PJ, tinggi)


def _tebas_campur(m, T, q, c, yaw, j="kanan", R=2.6, w=0, s=1.0):
    """Tebasan yang sekaligus api dan es."""
    A = rot(yaw)
    e0, e1 = JEJAK[j] if isinstance(j, str) else j
    for k, (ww, r) in enumerate(((w, 1.0), (4 - w, .80))):
        sabet(m, R * r * (A @ V(*e0)), R * r * (A @ V(*e1)), c + A @ V(0, 0, .3 + .2 * k), q - .10, q + .05, T, ww, (1.1, .6)[k] * s, .34)
    t = T - q
    if 0 < t < .8:
        p = c + A @ V(0, 0, R + .4)
        for ww in (0, 4):
            percik(m, p, t, int(70 * s), 15 * s ** .5, int(q * 10) % 50 + ww, ww, .8, .15 * s, 7)
        gelombang(m, p - V(0, .5, 0), .5 + 15 * t, 1.0 * s, .15 + 1.6 * t, w)
        if t < .10:
            kilau(m, p + 1.5 * unit(m.eye - p), 2.6 * s * (1 - t / .10), m.eye, .3 * w)


def _luka_beku(m, T, q, p, N, s=1.0, benih=3):
    """Sesudah tebasan: api membeku menjadi kristal yang menyala di dalam luka."""
    u = ease(q, q + .22, T)
    if u < .02 or s < .03:
        return
    r = np.random.default_rng(benih).random((4, 16))
    x = unit(np.cross(N, V(0, 1, .2)))
    for j in range(16):
        a = 2 * pi * r[0, j]
        d = unit(N + .9 * (cos(a) * x + sin(a) * np.cross(N, x)))
        c = p + s * 1.6 * r[1, j] * (cos(a) * x + sin(a) * np.cross(N, x))
        kristal(m, c, d, s * (1.6 + 2.2 * r[2, j]) * u, s * .34, 0, .05)
        if j % 3 == 0:
            nyala(m, c + s * .8 * d, 1.1 * s * u, T, j, warna=0)


def laga1_(m, T):
    """Ren menghindari kapak, naik di gagangnya, lalu menebas dengan api yang membawa es."""
    q = 7.32
    langit_abu(m, T, PJ + V(0, 12, -4), .12 + .6 * max(0, 1 - 7 * abs(T - q)))
    takhta(m, T)
    h, a, b = _laga(1)
    z = h.gambar(m, T, PJ, 2.1, dict(MENYATU[0], marah=.95, buka=.5), (0, .2, 0))
    aura3(m, T, PJ + h.letak(T)[:3], 0, .6)
    _abu_laga(1, 1, 8, 7.50, 8.75).gambar(m, T)
    b.gambar(m, T, PJ, 1.0, _rasa_jen(0, T))
    t = T - 6.73                                                               # kapak menghantam tanah
    if t > 0:
        c = PJ + V(-.6, .1, 7.4)
        gelombang(m, c, 1 + 26 * t, 2.4, .10 + 1.4 * t, 3)
        debu_besar(m, T, c, t, 9, 11, 4, 1.1, 5)
        pecah(m, c + V(0, .3, 0), t, 34, 13, 5, 1.0, (0, 10, 2), 1.4, (ARANG, BATA, BESI))
    c = PJ + h.letak(q)[:3] + V(0, 1.75, 0)
    _tebas_campur(m, T, q, c, pi, ((1.0, .95, .25), (-1.0, -.75, .45)), 5.0, 0, 1.8)
    _luka_beku(m, T, q, PJ + V(.4, 10.6, -5.2 - 2.4 * ease(7.32, 7.6, T)), V(0, .2, 1), .9 * (1 - ease(7.75, 8.2, T)))
    udara_abu(m, T, PJ + V(0, 0, 0), 14)


def laga2_(m, T):
    """Kaito meluncur di antara kaki raksasa itu, melompat dari belakang, lalu menghujam dari atas."""
    q = 9.47
    langit_abu(m, T, PJ + V(0, 12, -8), .12 + .6 * max(0, 1 - 7 * abs(T - q)))
    takhta(m, T)
    gunung(m)
    h, a, b = _laga(2)
    h.gambar(m, T, PJ, 2.1, dict(MENYATU[1], marah=.95, buka=.5), (0, .2, 0))
    aura3(m, T, PJ + h.letak(T)[:3], 4, .6)
    _abu_laga(2, 1, 0, 9.66, 10.9).gambar(m, T)
    b.gambar(m, T, PJ, 1.0, _rasa_jen(3, T))
    t = T - 8.57                                                               # tombak menancap di tanah
    if t > 0:
        c = PJ + V(.4, .1, 5.0)
        debu_besar(m, T, c, t, 6, 9, 4, 1.0, 6)
        pecah(m, c, t, 22, 10, 6, .8, (0, 9, 3), 1.2, (ARANG, BATA, BESI))
    for p, qq in ((V(1.4, 3.0, -9.0), 8.95), (V(-1.2, 3.0, -9.0), 9.0)):       # dua kaki ditebas
        _tebas_campur(m, T, qq, PJ + p - V(0, 1.2, 0), pi, "sapu", 1.6, 4, .8)
        _luka_beku(m, T, qq, PJ + p - V(0, .8, -.5), V(0, .3, 1), .45 * (1 - ease(9.7, 10.2, T)), int(10 * qq))
    c = PJ + h.letak(q)[:3] + V(0, 1.6, 0)
    _tebas_campur(m, T, q, c, pi, ((-.55, 1.15, .1), (.45, -1.0, .5)), 5.0, 4, 1.8)
    if T > q:                                                                  # es menembus dari dalam
        u = ease(q, q + .16, T) * (1 - ease(10.0, 10.5, T))
        for j in range(12):
            w = 2 * pi * j / 12
            kristal(m, PJ + V(0, 9.0 + 1.2 * sin(3 * j), -7.6), unit(V(cos(w), .35 * sin(2 * w), sin(w))), 6.5 * u, .8, 0, .08) if u > .02 else None
            if j % 2 == 0 and u > .1:
                nyala(m, PJ + V(3 * cos(w), 10, -8.4 + 3 * sin(w)), 2.2 * u, T, j, warna=0)
    udara_abu(m, T, PJ + V(0, 0, 0), 14)


# ============================================================ 3. dulu, satu saja hampir cukup
def ingat4_(m, T):
    """Kenangan Part 2: satu jenderal berkulit besi, dan dua sahabat yang terlempar di atas danau."""
    suasana(m, T, IN + V(0, 6, -4), .06, .1)
    kubah(m, 0)
    q = 11.55
    t = T - q
    k = kunci_pose((10.0, "siaga2"), (10.55, "a_kanan"), (11.25, "a_kanan"), (11.56, "t_kanan"), (11.95, "l_kanan"), (13.4, "l_kanan"))
    global _P_ING
    if "_P_ING" not in globals():
        _P_ING = Pegas(k, 10.0, 13.4, 2.6, .5)
    sosok(m, T, "oni", IN + V(0, -.4, -11.0), 0, napas(_P_ING(T), T, .5), 7.6, 0, 0, 1.0, dict(mata=1.2, buka=.5 + .4 * sin(5 * T), tunduk=.15))
    for i, (g, d) in enumerate((("ren", -1), ("kaito", 1))):
        if t < 0:
            o, yaw, s = IN + V(1.4 * d, 0, 2.2 - 1.2 * ease(10.2, 11.4, T)), pi, 0
            v = SIKAP[("lutut", "limbung")[i]]
        else:
            e = min(1.0, t / 1.3)
            o = IN + V(1.4 * d + 5.0 * e, 5.6 * 4 * e * (1 - e) * .8, 1.0 + (5.0 + i) * e)
            yaw, s = pi - .8, -3.4 * pi * e
            v = SIKAP["kena"]
        sosok(m, T, g, o, yaw, v, 1.0, s, 0, 0, dict(marah=.3, sedih=.6, mata=1.1, buka=.5, tali=0), (0, .2, .4))
    if t > 0:
        c = IN + V(-1.0, 1.6, 1.0)
        percik(m, c, t, 110, 15, 4, 3, .9, .13, 8)
        gelombang(m, IN + V(0, -.3, .5), 1 + 26 * t, 1.6, .10 + 1.1 * t, 4)
        if t < .12:
            kilau(m, c + 2 * unit(m.eye - c), 3.4 * (1 - t / .12), m.eye, .3)
    salju_turun(m, T, IN, 9, 140, .22, 10, 31)


# ============================================================ 4. es di dalam api, api di dalam es, dan Lin
def _pj(j):
    return DM + V(*((-8.5, 0, -27.0), (7.5, 0, -29.0), (-6.0, 0, -28.0), (8.0, 0, -26.0))[j])


@lru_cache(None)
def _dua_kena(n):
    """Dua jenderal yang terkena gelombang (n 0: gelombang api Ren, 1: duri es Kaito)."""
    h, t = [], (15.62, 18.28)[n]
    for i in (0, 1):
        o = _pj(2 * n + i) - DM
        z = Pelaku([(t - 3, o[0], 0, o[2] - 9, 0), (t, o[0], 0, o[2], -.02 * o[0]), (t + .5, o[0], 0, o[2] - 1.6, -.02 * o[0]), (t + 3, o[0], 0, o[2] - 2.0, 0)],
                   [(t - 3, "maju"), (t - .9, "maju"), (t - .5 + .1 * i, ("a_atas", "a_kanan")[i]), (t + .02 + .08 * i, ("a_atas", "a_kanan")[i]), (t + .20 + .08 * i, "kena"), (t + .7, "limbung"), (t + 3, "limbung2")], "oni", 5.8)
        w = (2, 5, 4, 1)[2 * n + i]
        h.append(Abu(lambda m, T, z=z, w=w, b=t + .08 * i: z.gambar(m, T, DM, 1.0, _rasa_jen(w, T, **({"salju": 1.3 * ease(b, b + .25, T)} if n == 0 else {"bara": .8 * ease(b + .25, b + .5, T)}))), t + .50 + .1 * i, t + 1.35 + .1 * i, _pj(2 * n + i), 16.0, 1300, (4.0, 1.6, -4.0), 9 + i))
    return h


APIES = 15.42


def _gelombang_apies(m, T, q, c, arah, laju=30.0, R=7.5):
    """Bulan sabit api raksasa berinti es, melesat dari pedang."""
    t = T - q
    if not 0 < t < .9:
        return
    d = unit(arah)
    x = unit(np.cross(up, d))
    p = c + d * laju * t
    s = 1 + 1.6 * t
    for w, r, l in ((0, R, 1.6), (4, R * .82, 1.0), (7, R * .70, .35)):
        a = np.linspace(-1.25, 1.25, 23)
        e = np.cos(a)[:, None] * d + np.sin(a)[:, None] * (x * .92 + up * .38)
        sabetan(m, p - d * r * s * .6 + r * s * e, l * s * e, .04 + .9 * ease(q + .55, q + .9, T), w)
    for j in range(11):
        a = -1.1 + .22 * j
        e = cos(a) * d + sin(a) * (x * .92 + up * .38)
        z = p - d * R * s * .6 + R * s * e
        kristal(m, z, unit(e - .3 * d), 1.5 * s, .22 * s, 0, .03) if j % 2 else nyala(m, z, 1.5 * s, T, j, condong=tuple(-.8 * d), warna=0)


def apies_(m, T):
    """Sekarang ada es di dalam api Ren."""
    q = APIES
    t = T - q
    langit_abu(m, T, DM + V(0, 5, -14), .08 + .7 * max(0, 1 - 6 * abs(t)))
    takhta(m, T)
    for z in _dua_kena(0):
        z.gambar(m, T)
    o = DM + V(0, 0, -7.0 - .9 * ease(q - .12, q + .1, T))
    if "_P_APIES" not in globals():
        globals()["_P_APIES"] = Pegas(kunci_pose((13.0, "siaga"), (13.5, _ubah("tegak", kanan=(.55, 1.95, .75), arah=(.05, 1, .12))), (14.75, _ubah("tegak", kanan=(.55, 2.0, .75), arah=(.05, 1, .12))), (15.12, "a_kanan"), (15.32, "a_kanan"), (15.44, "t_kanan"), (15.75, "l_kanan"), (17.0, "l_kanan")), 13.0, 17.0, 4.2, .6)
    v = napas(globals()["_P_APIES"](T), T, .3)
    _, a, D = sosok(m, T, "ren", o, pi, v, 1.0, 0, 0, 1.5, dict(MENYATU[0], marah=.6 + .35 * ease(14.9, 15.2, T), tunduk=.10 * (1 - ease(14.5, 14.9, T)), buka=.6 * denyut(15.2, 15.9, T)), (0, .1, -.6))
    u = ease(13.55, 14.75, T)                                                  # kristal tumbuh di dalam api pedangnya
    for j in range(9):
        w = ease(.09 * j, .09 * j + .3, u)
        if w > .02 and t < .3:
            p = a + (.45 + .20 * j) * D
            kristal(m, p, unit(D + .55 * V(sin(2.4 * j), 0, cos(2.4 * j))), .52 * w, .085 * w, 0, .012)
    aura3(m, T, o, 0, .3 + .5 * u)
    _gelombang_apies(m, T, q, o + V(0, 1.8, -2.0), V(0, .10, -1))
    if t > 0:
        gelombang(m, o + V(0, .1, 0), .6 + 16 * t, 1.2, .10 + 1.2 * t, 0)
        for i in (0, 1):
            _luka_beku(m, T, 15.64 + .08 * i, _pj(i) + V(0, 9 + i, 2.6), V(0, .2, 1), 1.0, 5 + i) if T < 16.3 else None
    udara_abu(m, T, DM + V(0, 0, -9), 9)


def esapi_(m, T):
    """Dan ada api di dalam es Kaito."""
    q = 17.95
    t = T - q
    langit_abu(m, T, DM + V(0, 5, -14), .08 + .6 * max(0, 1 - 4 * abs(T - 18.62)))
    takhta(m, T)
    for z in _dua_kena(1):
        z.gambar(m, T)
    o = DM + V(0, 0, -7.0)
    if "_P_ESAPI" not in globals():
        globals()["_P_ESAPI"] = Pegas(kunci_pose((16.3, "siaga2"), (16.9, _ubah("tegak", kanan=(.40, 1.72, .60), arah=(0, -1, .1), kiri=(.02, 1.64, .62))), (17.62, _ubah("tegak", pinggul=(0, 1.04, 0), kanan=(.40, 2.35, .62), arah=(0, -1, .1), kiri=(.04, 2.28, .62))), (17.92, "tancap"), (18.6, "tancap"), (20, "tancap")), 16.3, 20.0, 4.2, .6)
    v = globals()["_P_ESAPI"](T)
    _, a, D = sosok(m, T, "kaito", o, pi, v, 1.0, 0, 0, 1.4, dict(MENYATU[1], marah=.6 + .3 * ease(17.4, 17.7, T), tunduk=.12), (0, .1, -.6))
    u = ease(17.1, 17.75, T)
    for j in range(7):
        if u > .05 and t < .25:
            p = a + (.3 + .22 * j) * D
            nyala(m, p, .34 * u, T, j, warna=0)
    aura3(m, T, o, 4, .3 + .5 * u)
    if t > 0:
        gelombang(m, o + V(0, .1, 0), .6 + 16 * t, 1.0, .10 + 1.2 * t, 4)
        for i in (0, 1):                                                       # dua jalur duri es berlari di tanah
            d = (_pj(2 + i) - o) * V(1, 0, 1)
            L = np.linalg.norm(d)
            d = d / L
            x = np.cross(up, d)
            for j in range(16):
                s = (j + 1) / 16
                w = ease(.30 * s, .30 * s + .10, t) * (1 - ease(18.95, 19.35, T))
                if w < .03:
                    continue
                p = o + d * L * s + x * (.5 * sin(5 * j))
                h = (1.0 + 8.5 * s ** 2.2) * w
                panas = ease(.42, .62, t)
                kristal(m, p - V(0, .2, 0), unit(up + .35 * d + .25 * x * sin(3 * j)), h, .22 + .60 * s, 0, .05)
                kristal(m, p + x * .5, unit(up + .2 * d - .4 * x), .6 * h, .16 + .4 * s, 0, .04)
                if panas > .05:
                    nyala(m, p + V(0, .5 * h, 0), (.6 + 1.3 * s) * panas, T, j, warna=0)
        for i in (0, 1):
            _luka(m, T, 18.60 + .08 * i, _pj(2 + i) + V(0, 8, 2.5), 0, 2.2)
    udara_abu(m, T, DM + V(0, 0, -9), 9)


LAMBAT.update(lin4_=((19.3, 1), (20.95, 1), (21.10, .25), (21.85, .25), (22.0, 1), (22.6, 1)))
LINQ = 20.98


@lru_cache(None)
def _tiga_kena():
    h = []
    for i, (x, w) in enumerate(((-9.0, 6), (0.0, 7), (9.0, 3))):
        z0 = -26.0 - (2 if i == 1 else 0)
        q = LINQ + .02
        z = Pelaku([(19.0, 1.5 * x, 0, z0 - 8, 0), (20.4, x, 0, z0 + 7, -.03 * x), (q, .92 * x, 0, z0 + 11, -.05 * x), (q + .20, .98 * x, 3.5, z0 + 7.5, -.05 * x, -.35), (q + .55, 1.25 * x, 3.0, z0 - 3, -.05 * x, -1.1), (q + .95, 1.5 * x, -3.2, z0 - 12, -.05 * x, -pi / 2), (24, 1.5 * x, -3.2, z0 - 12, -.05 * x, -pi / 2)],
                   [(19.0, "maju"), (20.2, "maju"), (20.55 + .06 * i, ("a_atas", "a_kanan", "a_kiri")[i]), (q, ("a_atas", "a_kanan", "a_kiri")[i]), (q + .10, "kena"), (q + .5, "limbung"), (24, "limbung2")], "oni", 5.8)
        h.append(Abu(lambda m, T, z=z, w=w: z.gambar(m, T, DM, 1.0, _rasa_jen(w, T)), q + .32 + .05 * i, q + 1.0 + .05 * i, DM + V(x, 0, z0), 17.5, 1300, (1.0, 2.6, -6.0), 21 + i))
    return h


def lin4_(m, T):
    """Dan Lin, selama ini menahan diri."""
    q = LINQ
    t = T - q
    langit_abu(m, T, DM + V(0, 4, -9), .10 + .9 * max(0, 1 - 5 * abs(t)))
    takhta(m, T)
    for z in _tiga_kena():
        z.gambar(m, T)
    o = DM + V(0, 0, -7.0)
    if "_P_LIN4" not in globals():
        t_ = _ubah("tegak", kiri=(-.34, 1.80, .62), kanan=(.62, 1.70, .10), arah=(0, 1, .05))
        globals()["_P_LIN4"] = Pegas(kunci_pose((19.2, "tegak"), (19.9, t_), (20.55, t_), (20.78, _ubah("tegak", pinggul=(0, .92, -.12), puntir=-.5, kiri=(-.40, 1.75, .15), kanan=(.70, 1.7, -.1), arah=(0, 1, .05))), (20.96, _ubah("tegak", pinggul=(0, .90, .20), condong=(.16, 0), puntir=.55, kiri=(.02, 2.02, 1.10), kanan=(.72, 1.65, -.35), arah=(.1, 1, -.2))), (21.8, _ubah("tegak", pinggul=(0, .92, .16), condong=(.12, 0), puntir=.50, kiri=(.0, 2.02, 1.08), kanan=(.72, 1.65, -.35), arah=(.1, 1, -.2))), (24, "tegak")), 19.2, 24.0, 4.6, .6)
    v = napas(globals()["_P_LIN4"](T), T, .25)
    sosok(m, T, "lin", o, pi, v, .96, 0, 0, 1.0, dict(marah=.35 + .5 * ease(20.6, 20.9, T), mata=lerp(.12, 1.1, ease(20.45, 20.7, T)), buka=.7 * denyut(20.85, 21.4, T)), (0, .1, -.6))
    u = ease(19.75, 20.7, T)
    taiji(m, o + V(0, .06, 0), up, 6.4 * u, 0, 0, atas=(sin(1.4 * T), 0, -cos(1.4 * T)))
    pusaran(m, 1.5 * T, o + V(0, .3, 0), up, 6.4 * u, 34, 1.0, 4) if u > .1 else None
    if t > -.02:
        c = o + V(0, 1.9, -2.0)
        r = 1.0 + 6.0 * (1 - np.exp(-9 * max(0, t)))
        if t < .75:
            taiji(m, c + V(0, .62 * r, -2 - 30 * max(0, t)), V(0, .10, -1), r * (1 - ease(.35, .70, t)), 0, 0, atas=(sin(3 * t), cos(3 * t), 0))
        for j in range(3):
            gelombang(m, o + V(0, .1, 0), 1 + (30 - 6 * j) * t, 3.4 - j, .08 + 1.1 * t, (7, 1, 7)[j]) if t > 0 else None
        percik(m, c + V(0, 2, -3), t, 130, 22, 12, 7, 1.0, .20, 5)
        percik(m, c + V(0, 2, -3), t, 90, 18, 13, 1, 1.0, .20, 5)
        if 0 < t < .10:
            kilau(m, c + 1.5 * unit(m.eye - c), 4.5 * (1 - t / .10), m.eye, .2)
    udara_abu(m, T, DM + V(0, 0, -9), 9)


# ############################################################ raja iblis melawan tiga orang
def _tulang(v, o):
    """Rangka raja dari posenya, dalam meter dunia: fungsi titik dada, kepala, lalu lengan kiri dan kanan."""
    B = rot(v[5] * .45) @ roll(v[4]) @ tilt(v[3])
    D_ = B @ rot(v[5] * .55)
    hip = np.array(v[0:3], float) + V(0, .16, 0)
    dada = lambda x, y, z: o + BR * (hip + D_ @ V(x, y, z))
    lengan = {}
    for d, i in ((-1, 12), (1, 15)):
        a = hip + D_ @ V(.62 * d, 1.14, 0)
        q = a + (np.array(v[i:i + 3], float) + V(0, .14, 0) - V(.38 * d, 2.22, 0)) * 1.20
        L, e = .74, q - a
        n = np.linalg.norm(e)
        if n > 1.98 * L:
            q = a + e * (1.98 * L / n)
            e, n = q - a, 1.98 * L
        u = e / n
        t = V(.70 * d, -.60, -.35)
        t = t - u * (t @ u)
        s = a + .5 * e + t / np.linalg.norm(t) * np.sqrt(max(L * L - n * n / 4, 0))
        lengan[d] = [o + BR * x for x in (q + .10 * unit(q - s), s, a)]
    kepala = o + BR * (hip + B @ V(0, 1.55, .10) + V(0, .40, .06))
    return dict(dada=dada, D=D_, kepala=kepala, kiri=lengan[-1], kanan=lengan[1], bilah=unit(np.array(v[18:21], float)))


def P4(pinggul, bungkuk, miring, puntir, kiri, kanan, arah, kaki=_LEBAR):
    return pose_raja(pinggul, bungkuk, miring, puntir, kiri, kanan, kaki, arah)


R4 = dict(
    siap=P4((0, 1.06, .04), .16, 0, .15, (-14, 17, 8), (14, 19, 9), (.38, .85, .30)),
    ancang=P4((.08, 1.10, -.16), -.10, -.08, .95, (-7, 21, 13), (17, 25, -8), (.80, .22, -.56)),
    sabet0=P4((.02, .98, .20), .22, 0, .30, (-14, 20, 6), (15, 18, 12), (.80, -.25, .55)),
    sabet1=P4((-.02, .92, .34), .34, .04, -.30, (-15, 20, -4), (4, 17, 18), (.05, -.46, .88)),
    sabet2=P4((-.06, .98, .30), .26, .08, -.95, (-14, 18, -9), (-10, 19, 13), (-.86, -.12, .50)),
    sabet3=P4((-.06, 1.04, .22), .14, .10, -1.20, (-13, 17, -9), (-14, 24, 6), (-.90, .25, -.10)),
    bacok0=P4((.02, 1.24, -.18), -.24, 0, .35, (-10, 26, 8), (8, 38, -4), (.10, .60, -.80), ((-.56, .20, .45), (.54, 0, -.46))),
    bacok1=P4((0, .78, .40), .62, 0, -.12, (-13, 17, 2), (3, 13.5, 19), (0, -.37, .93), ((-.56, 0, .74), (.52, 0, -.56))),
    bacok2=P4((0, .82, .36), .54, 0, -.08, (-13, 18, 4), (3, 14, 18.6), (0, -.37, .93), ((-.56, 0, .74), (.52, 0, -.56))),
    kibas=P4((.04, 1.02, .10), .10, -.10, .70, (4, 28, 13), (15, 22, -6), (.75, .55, -.35)),
    kibas2=P4((-.04, 1.04, .12), .06, .12, -.60, (-19, 28, 8), (9, 20, 13), (.30, .60, .70)),
    goyah=P4((-.05, 1.14, -.24), -.44, .18, .35, (-15, 28, 3), (16, 22, 1), (.60, .70, -.30), ((-.50, .14, .55), (.54, 0, -.62))),
    tegak=P4((0, 1.24, 0), -.02, 0, .10, (-13, 18, 5), (13, 17, 6), (.30, .92, .15), ((-.44, 0, .24), (.44, 0, -.26))),
    tawa=P4((0, 1.24, -.04), -.24, 0, .12, (-16, 20, 6), (15, 19, 5), (.45, .85, .10), ((-.44, 0, .24), (.44, 0, -.26))),
)


def P4k(kunci, cepat=3.0, redam=.52):
    """Gerak raja berpegas dari kunci (detik, nama pose)."""
    k = [(t, R4[p] if isinstance(p, str) and p in R4 else p) for t, p in kunci]
    return Pegas(kunci_pose(*k), k[0][0], k[-1][0], cepat, redam)


def raja4(m, T, o, v, r=None, senjata=1.0):
    return raja_(m, T, o, 0, v, senjata, dict(dict(mata=1.25, kibar=.35, genggam=.6, api_pedang=.8), **(r or {})), BR)


def dua4(m, T, dasar, h, r=None, kuat=.6, senjata=2.0, hembus=(0, .1, -.3)):
    for i, z in enumerate(h):
        z.gambar(m, T, dasar, senjata, dict(MENYATU[i], marah=.95, buka=.4, **(r or {})), hembus)
        aura3(m, T, dasar + z.letak(T)[:3], (0, 4)[i], kuat)


def ekor_api_es(m, T, dasar, h, n=7, dt=.022, mulai=-99):
    """Ekor api dan es di belakang petarung yang melesat."""
    for i, z in enumerate(h):
        for j in range(n):
            s = T - dt * (j + 1)
            if s < mulai:
                continue
            c = dasar + z.letak(s)[:3] + V(0, 1.4, 0)
            if np.linalg.norm(c - m.eye) > 3.0 and np.linalg.norm(z.letak(s)[:3] - z.letak(T)[:3]) > .5:
                if (i + j) % 2 == 0:
                    nyala(m, c, 1.1 - .11 * j, T, j, warna=0)
                else:
                    kristal(m, c, unit(V(.3 * (-1) ** j, 1, .2)), 1.2 - .12 * j, .24, 0, .025)


# ------------------------------------------------------------ ia berdiri
@lru_cache(None)
def _bangun4():
    k = KURSI - DM
    f = P4((.02, 1.10, .16), .34, 0, .20, (-13, 14, 9), (13, 15, 10), (.25, -.75, .60), ((-.42, 0, .50), (.42, 0, .10)))
    g = P4((0, 1.26, 0), -.12, 0, .28, (-14, 21, 6), (16, 26, 6), (.40, .90, .15), ((-.44, 0, .24), (.44, 0, -.20)))
    h = P4((0, 1.22, .04), .06, 0, .20, (-13, 17, 7), (15, 20, 9), (.45, .82, .30), ((-.44, 0, .30), (.44, 0, -.20)))
    d = np.array(SIKAP["duduk"], float)
    d[18:21] = (.16, -1, .22)
    return P4k([(22.2, d), (22.50, d), (22.85, f), (23.25, g), (23.60, g), (24.0, h), (24.6, h)], 2.2, .50), Pelaku([(22.2, *k, 0), (22.6, *k, 0), (23.2, k[0], k[1], k[2] + 5.0, 0), (24.6, k[0], k[1], k[2] + 6.2, 0)], [(22.2, "tegak"), (24.6, "tegak")], "raja", BR)


def berdiri4_(m, T):
    """Jadi Raja Iblis berdiri."""
    langit_abu(m, T, KURSI + V(0, 24, 8), .12 + .5 * denyut(22.9, 23.7, T))
    takhta_batu(m, DM)
    kursi(m)
    api_takhta(m, T, DM, .8 + .8 * ease(22.8, 23.3, T))
    P, J = _bangun4()
    v = napas(P(T), T, .6)
    raja_(m, T, DM + J.letak(T)[:3], 0, v, 1.0, dict(mata=lerp(.8, 1.4, ease(22.7, 23.1, T)), buka=.9 * denyut(22.95, 23.9, T), kibar=.10 + .55 * ease(22.8, 23.3, T), tunduk=.24 - .42 * denyut(22.8, 23.8, T), genggam=.6, api_pedang=.3 + 1.1 * ease(23.0, 23.4, T)), BR)
    t = T - 23.18
    if t > 0:
        for j in range(3):
            gelombang(m, DM + TAKHTA + V(0, 13.6, 0), 2 + (28 + 12 * j) * t, 3.4 - j, .08 + .9 * t, 0)
        pecah(m, KURSI + V(0, 1, 3), t, 40, 15, 17, 1.6, (0, 12, 8), 1.6, (ARANG, NAVY, BESI))
    bertiga4(m, T, -14.0)
    bara_api(m, T, DM + V(0, 6, -40), 26, 130, 40, .4, 8, 0, .16)


# ------------------------------------------------------------ satu ayunan
LAMBAT.update(ayun_=((24.1, 1), (24.98, 1), (25.10, .26), (25.62, .26), (25.76, 1), (26.2, 1)))
MAJU["ayun_"] = .06
AYUN = 25.13                                                                    # detik cerita saat bilah lewat di atas kepala mereka


@lru_cache(None)
def _ayun4():
    return P4k([(24.0, "siap"), (24.25, "siap"), (24.72, "ancang"), (24.92, "ancang"), (25.02, "sabet0"), (AYUN, "sabet1"), (25.24, "sabet2"), (25.5, "sabet3"), (26.4, "sabet3")], 4.2, .62)


def _merunduk(T, i, t0):
    a = SIKAP[("siaga", "lin_siap", "siaga2")[i]]
    b = _ubah("jongkok", pinggul=(0, .42, .05), condong=(1.05, 0))
    return lerp(a, b, ease(t0 + .03 * i, t0 + .12 + .03 * i, T) * (1 - ease(t0 + .75, t0 + 1.2, T)))


def ayun_(m, T):
    """Ia mengayun sekali."""
    langit_abu(m, T, DM + V(0, 8, -14), .12 + .5 * max(0, 1 - 6 * abs(T - AYUN)))
    takhta(m, T, 1.2)
    v = _ayun4()(T)
    R = raja4(m, T, RJ2, v, dict(buka=.9 * denyut(24.6, 25.6, T), toleh=-.25 * ease(24.5, 24.8, T) + .45 * ease(24.95, 25.3, T), tunduk=.18, kibar=.35 + .45 * denyut(24.9, 25.9, T), api_pedang=1.2))
    for i, (g, d) in enumerate((("ren", -1), ("lin", 0), ("kaito", 1))):
        o = DM + V(1.7 * d, 0, -4.0 + (.8 if d == 0 else 0))
        sosok(m, T, g, o, pi, _merunduk(T, i, 24.86), .94 if d == 0 else 1.0, 0, 0, 1.0, dict(MENYATU[i // 2], marah=.6, buka=.5 * denyut(24.9, 25.6, T)) if d else dict(marah=.5), (0, -.2, -.4))
    P = _ayun4()                                                               # jejak lebar yang ditinggalkan bilah raksasa
    s = np.linspace(max(24.93, T - .16), T, 13)
    if s[-1] - s[0] > .02:
        a, b = [], []
        for q in s:
            r = _tulang(P(q), RJ2)
            a.append(r["kanan"][0] + 12 * r["bilah"])
            b.append(r["kanan"][0] + 31 * r["bilah"])
        a, b = np.array(a), np.array(b)
        sabetan(m, .5 * (a + b), .5 * (b - a), .10 + .8 * ease(25.35, 25.8, T), 0)
    t = T - AYUN
    if t > 0:                                                                  # gelombang tebasan melesat ke belakang mereka
        z = DM + V(0, 5.5, 2 + 90 * t)
        e = np.linspace(-1.2, 1.2, 25)
        q = np.stack((np.sin(e) * (16 + 26 * t), 0 * e + 1.5 * np.sin(e), np.cos(e) * 9 - 9), 1) + z
        sabetan(m, q, np.stack((np.sin(e) * 1.2, 0 * e, np.cos(e) * 2.2), 1), .12, 0)
        for d in (-1, 1):
            debu_besar(m, T, DM + V(15 * d, 0, -6), t, 8, 9, 4, 1.2, 9)
        for j in range(24):                                                    # angin menyeret serpihan
            u = (j * .618) % 1
            p = DM + V(-14 + 28 * u, .4 + 3.0 * ((j * .37) % 1), -14 + 60 * t + 6 * ((j * .77) % 1))
            if np.linalg.norm(p - m.eye) > 2.5 and t < .7:
                m.rod(p, p - V(0, 0, 3.4), .035, PIJAR, 7, 4)
    udara_abu(m, T, DM + V(0, 0, -6), 10)


def gunung_(m, T):
    """Dan gunung di belakang mereka lenyap."""
    q = 26.02
    t = T - q
    langit_abu(m, T, DM + V(0, 40, 200), .10 + .9 * max(0, 1 - 4 * abs(t)))
    gunung(m, ease(q + .10, 27.9, T) if t > 0 else 0, T)
    c = GUNUNG + V(0, 58, -40)
    if -.12 < t < .55:                                                         # bilah cahaya melintasi gunung
        w = ease(-.12, .10, t)
        m.rod(c + V(-110, -24, -46), c + V(-110 + 220 * w, -24 + 48 * w, -46), 2.2 * (1 - ease(.12, .55, t)) + .02, PIJAR, 0, 8)
        m.rod(c + V(-110, -24, -48), c + V(-110 + 220 * w, -24 + 48 * w, -48), 1.0 * (1 - ease(.12, .55, t)) + .01, PIJAR, 7, 8)
    if t > .35:
        s = t - .35
        r = np.random.default_rng(4).random((4, 26))
        for j in range(26):                                                    # pecahan di sepanjang garis potong
            u = s - .7 * r[0, j]
            if u > 0:
                x = -60 + 120 * r[1, j]
                p = GUNUNG + V(x - 34 * u, 58 + .22 * x + 5 * u - 30 * u * u, -72 - 16 * r[3, j] - 14 * u)
                if p[1] > -4:
                    kotak(m, p, V(4, 3, 4) * (.6 + 1.3 * r[2, j] ** 2), CAT, BESI, rot(3 * r[1, j] + 2 * u) @ tilt(3 * u * r[2, j]), .22)
        for j in range(34):                                                    # awan debu raksasa menggulung naik
            u = max(0, s - .25 - .03 * (j % 9))
            if u > 0:
                a = -1.5 + 3.0 * j / 33
                p = GUNUNG + V(125 * sin(a) - 12 * u, 4 + 24 * u * (.7 + .5 * sin(3 * j)), -100 - 30 * u - 12 * cos(5 * j))
                asap(m, p, 10 + 15 * min(1.2, u), .18 + .10 * u, 4, j)
    for i, (g, d) in enumerate((("ren", -1), ("lin", 0), ("kaito", 1))):
        o = DM + V(1.7 * d, 0, -4.0 + (.8 if d == 0 else 0))
        yaw = lerp(pi, .25 * d, ease(26.05, 26.6, T))
        v = lerp(_ubah("jongkok", pinggul=(0, .55, .05), condong=(.6, 0)), SIKAP[("siaga", "lin_siap", "siaga2")[i]], ease(26.0, 26.6, T))
        sosok(m, T, g, o, yaw, napas(v, T, .4, i), .94 if d == 0 else 1.0, 0, 0, 1.0, dict(MENYATU[i // 2], marah=.2, sedih=.3, mata=1.15) if d else dict(sedih=.3, mata=1.1), (.3, .3, 1.0) if T < 27.4 else (.2, .2, -.9))
    udara_abu(m, T, DM + V(0, 0, 4), 12)


# ------------------------------------------------------------ mereka berlari di atas pedangnya
BACOK = 28.52


@lru_cache(None)
def _naik4():
    P = P4k([(27.8, "bacok0"), (28.34, "bacok0"), (BACOK, "bacok1"), (28.75, "bacok2"), (30.2, "bacok2")], 4.0, .60)
    h = []
    for i, d in enumerate((-1, 1)):
        jalan = [(27.9, 2.6 * d, 0, 13.0, pi), (28.36, 2.6 * d, 0, 9.0, pi), (28.56, 2.9 * d, 1.2, 6.0, pi)]
        sikap = [(27.9, "lari"), (28.4, "lari"), (28.56, "udara")]
        for j in range(16):
            t = 28.74 + .06 * j + .05 * i
            r = _tulang(P(t), RJ - DM)
            u = lerp(26.5, 1.0, (j / 15) ** .95)
            c = r["kanan"][0] + u * r["bilah"] + V(.55 * d, 1.15, 0)
            jalan.append((t, *c, pi, 0))
            sikap.append((t, ("lari_a", "lari_b")[(i + j) % 2]))
        c = np.array(jalan[-1][1:4])
        jalan += [(jalan[-1][0] + .16, *(c + V(3 * d, 7, 1)), pi, -.8 * pi), (jalan[-1][0] + .40, *(c + V(4 * d, 14, 2)), pi, -2 * pi)]
        sikap += [(sikap[-1][0] + .08, "udara"), (sikap[-1][0] + .18, "gulung"), (sikap[-1][0] + .36, ("a_kanan", "a_atas")[i])]
        h.append(Pelaku(jalan, sikap, ("ren", "kaito")[i], 1.25))
    return P, h


def naik_(m, T):
    """Mereka berlari menaiki pedangnya."""
    t = T - BACOK
    langit_abu(m, T, DM + V(0, 8, -8), .12 + .6 * max(0, 1 - 6 * abs(t)))
    takhta(m, T, 1.2)
    P, h = _naik4()
    raja4(m, T, RJ, P(T), dict(buka=.8 * denyut(28.1, 28.9, T), tunduk=.30 * ease(28.6, 28.9, T), toleh=-.12 * ease(28.8, 29.4, T), kibar=.45, api_pedang=.5))
    dua4(m, T, DM, h, senjata=1.8)
    if t > 0:
        c = DM + V(3, .1, 8)
        for j in range(3):
            gelombang(m, c, 1 + (24 + 10 * j) * t, 3.0 - .7 * j, .07 + 1.2 * t, (0, 3, 0)[j])
        debu_besar(m, T, c, t, 10, 12, 4, 1.1, 14)
        pecah(m, c + V(0, .4, 0), t, 40, 15, 77, 1.2, (0, 12, 2), 1.5, (ARANG, BATA, BESI))
    for i in (0, 1):                                                           # percik di tiap jejak kaki
        for j in range(5):
            s = 28.80 + .06 * int((T - 28.80) / .06) - .06 * j
            if s > 28.78 and T < 29.75:
                percik(m, DM + h[i].letak(s)[:3], T - s, 10, 5, 40 + int(100 * s) % 50, (0, 4)[(i + j) % 2], .35, .09, 6)
    udara_abu(m, T, DM + V(0, 6, -10), 14)


# ------------------------------------------------------------ seratus tebasan, seratus luka yang menutup
LUKA0, LUKA1, N_LUKA = 29.86, 31.45, 30


@lru_cache(None)
def _seratus_raja():
    A = P4((.04, 1.10, -.10), -.10, .12, .45, (-15, 30, 10), (17, 24, -2), (.75, .55, -.30))
    B_ = P4((-.05, 1.06, .10), .16, -.12, -.45, (-6, 32, 14), (15, 28, 8), (.60, .75, .30))
    C = P4((.03, 1.16, -.18), -.32, -.10, .20, (-17, 34, 4), (17, 32, 2), (.70, .70, -.15))
    k = [(29.4, A)]
    for j in range(7):
        k.append((29.75 + .26 * j, (B_, A, C)[j % 3]))
    k += [(31.65, R4["goyah"]), (32.3, R4["tegak"]), (33.0, R4["tawa"]), (34.2, R4["tegak"])]
    return P4k(k, 3.2, .42)


def _kulit(a, y, tebal=.015):
    """Titik di permukaan badan raja (satuan tubuh) pada sudut a dan tinggi y."""
    R = np.interp(y, [.30, .40, .56, .92, 1.18, 1.36], [.36, .36, .42, .60, .62, .40]) + tebal
    dada_ = max(0.0, 1 - abs(y - .98) / .22) ** .5 * max(0.0, cos(1.25 * a)) if cos(a) > 0 else 0
    return V(R * sin(a), y, (.72 * R + .07 * dada_) * cos(a))


@lru_cache(None)
def _luka_letak():
    """Tiap luka: (detik, titik di badan, arah garis, panjang, siapa)."""
    r = np.random.default_rng(12).random((5, N_LUKA))
    h = []
    for j in range(N_LUKA):
        a = (.95 * (2 * r[0, j] - 1)) + (pi if j % 7 == 5 else 0)
        y = lerp(.45, 1.30, r[1, j])
        e = V(sin(a), 0, cos(a))
        p = _kulit(a, y)
        b = (r[2, j] - .5) * 2.0
        h.append((LUKA0 + (LUKA1 - LUKA0) * j / (N_LUKA - 1), p, unit(cos(b) * np.cross(up, e) + sin(b) * up), 2.2 + 2.6 * r[3, j], j % 2, a, y, b))
    return h


@lru_cache(None)
def _seratus_dua():
    P = _seratus_raja()
    r = np.random.default_rng(5).random((3, 60))
    h = []
    for i in (0, 1):
        jalan, sikap = [], []
        k = [q for q in _luka_letak() if q[4] == i]
        for j, (t, p, g, L, *_) in enumerate(k):
            b = _tulang(P(t), RJ - DM)
            c = b["dada"](*(p * V(1, 1, 1)))
            n = unit((c - b["dada"](0, p[1], 0)) * V(1, 0, 1))
            x = c + n * 4.2 + V(0, -1.4, 0)
            yaw = ke(x, c)
            tukar = 2 * pi * (j // 1)
            jalan.append((t, *x, yaw, -tukar))
            if j < len(k) - 1:                                                 # menjauh sebentar di antara dua tebasan
                jalan.append((t + .05, *(x + n * 5.0 + V(0, 2.0 * (r[0, j] - .3), 0)), yaw, -tukar - .9 * pi))
            s = ("kanan", "atas", "kiri", "sapu")[(j + i) % 4]
            sikap += [(t - .035, "a_" + s), (t, "t_" + s), (t + .045, "gulung")]
        c = np.array(jalan[-1][1:4])
        z = jalan[-1][5]
        d = (-1, 1)[i]
        jalan += [(31.75, 6 * d, 14, 4, pi, z), (32.10, 7 * d, 0, 8, pi, z), (34.5, 7 * d, 0, 8.4, pi, z)]
        sikap += [(31.6, "udara"), (32.08, "jongkok"), (32.5, ("siaga", "siaga2")[i]), (34.5, ("siaga", "siaga2")[i])]
        yy = [q[4] for q in jalan]
        yy = np.unwrap(yy)
        jalan = [(*q[:4], y, q[5]) for q, y in zip(jalan, yy)]
        h.append(Pelaku(jalan, sikap, ("ren", "kaito")[i], 1.25))
    return h


def seratus4_(m, T):
    """Mereka menebasnya seratus kali. Dan seratus kali pula lukanya menutup."""
    P = _seratus_raja()
    v = napas(P(T), T, .5)
    k = sum(np.exp(-14 * (T - q[0])) for q in _luka_letak() if T > q[0])
    langit_abu(m, T, RJ + V(0, 24, 10), .14 + .10 * min(2.5, k))
    takhta(m, T, 1.2)
    raja4(m, T, RJ, v, dict(buka=.7 * denyut(29.7, 31.7, T) + .8 * denyut(32.4, 33.9, T), tunduk=.12 - .30 * denyut(32.3, 34.0, T), toleh=.35 * sin(9 * T) * (T < 31.6), kibar=.5, api_pedang=.5))
    b = _tulang(v, RJ)
    for j, (t0, p, g, L, w, sa, sy, sb) in enumerate(_luka_letak()):
        t = T - t0
        if t < 0:
            continue
        tutup = 1 - ease(31.75 + .045 * j, 32.35 + .045 * j, T)                # menutup satu per satu
        c = b["dada"](*(p * V(1.06, 1, 1.02)))
        G = b["D"] @ g
        n = unit((c - b["dada"](0, p[1], 0)))
        if tutup > .02:
            z = np.linspace(-1, 1, 8) * tutup
            q = [b["dada"](*_kulit(sa + .1 * L * e * cos(sb) / .52, float(np.clip(sy + .1 * L * e * sin(sb), .34, 1.36)))) for e in z]
            for e, a_, b_ in zip(.5 * (z[1:] + z[:-1]), q, q[1:]):
                m.rod(a_, b_, .30 * (1 - .85 * (e / tutup) ** 2) * tutup ** .5, PIJAR, 0 if w == 0 else 4, 6)
                m.rod(a_ + .14 * n, b_ + .14 * n, .17 * (1 - .85 * (e / tutup) ** 2) * tutup ** .5, PIJAR, 7, 5)
        if .02 < tutup < .98 and j % 2 == 0:                                   # asap keluar saat luka merapat
            asap(m, c + n * (1 + 2 * (1 - tutup)) + V(0, 1.5 * (1 - tutup), 0), .8, .35 + .6 * (1 - tutup), 4, j)
        if t < .35:
            q = c + 1.4 * n
            percik(m, q, t, 26, 15, j, (0, 4)[w], .35, .17, 5)
            e = np.linspace(-1, 1, 13)[:, None]
            jalur = q + G * 7.5 * e + n * (2.6 - 3.4 * e * e)
            sabetan(m, jalur, .9 * (1 - e * e) * n + .02 * n, .05 + .95 * ease(.04, .30, t), (0, 4)[w])
    if T < 32.2:
        dua4(m, T, DM, _seratus_dua(), senjata=1.8)
        ekor_api_es(m, T, DM, _seratus_dua(), 6, .012, 29.8)
    else:
        dua4(m, T, DM, _seratus_dua(), dict(sedih=.3), .4, 1.2)
    bara_api(m, T, RJ + V(0, 16, 10), 16, 110, 28, .5, 8, 0, .12)


# ------------------------------------------------------------ dua babak pertarungan: Lin menahan, Ren dan Kaito dilontarkan, lalu wajahnya tertebas
LAMBAT.update(
    duel1_=((33.4, 1), (34.28, 1), (34.40, .25), (34.98, .25), (35.12, 1), (35.9, 1)),
    duel2_=((35.5, 1), (36.42, 1), (36.54, .24), (37.14, .24), (37.28, 1), (38.0, 1)),
)
DUEL1, DUEL2 = 34.42, 36.56
LD = DM + V(0, 0, 2.0)                                                         # tempat Lin menahan pedang


@lru_cache(None)
def _duel(n):
    if n == 1:
        kena = P4((0, .92, .30), .42, 0, .05, (-13, 19, 3), (4.4, 33.0, 4.6), (-.13, -.78, .615), ((-.56, 0, .70), (.52, 0, -.54)))
        lepas = P4((0, 1.08, .02), .06, .04, .35, (-14, 24, 6), (10, 30, 8), (.15, .55, .80), ((-.56, 0, .55), (.52, 0, -.54)))
        P = P4k([(33.0, "tegak"), (33.55, "siap"), (33.98, "bacok0"), (34.20, "bacok0"), (DUEL1, kena), (34.62, kena), (34.95, lepas), (36.2, lepas)], 4.2, .60)
        r = Pelaku([(33.4, -4.6, 0, 9.0, pi), (34.45, -4.2, 0, 7.0, pi), (34.62, -4.2, 1.4, 4.8, pi), (34.80, -4.2, 3.8, 3.4, pi), (35.02, -5.0, 15.0, -3.0, pi, -1.0 * pi), (35.30, -6.0, 27.0, -9.0, pi, -2 * pi), (36.2, -6.5, 34.0, -10.0, pi, -2 * pi)],
                   [(33.4, "siaga"), (34.40, "siaga"), (34.52, "lari"), (34.70, "jongkok"), (34.82, "jongkok"), (34.90, "udara"), (35.05, "gulung"), (35.25, "a_kanan"), (36.2, "a_kanan")], "ren", 1.25)
        k = Pelaku([(33.4, 4.6, 0, 9.4, pi), (34.50, 4.2, 0, 7.4, pi), (34.68, 4.2, 1.4, 5.0, pi), (34.86, 4.2, 3.8, 3.6, pi), (35.08, 5.0, 14.0, -2.6, pi, -1.0 * pi), (35.36, 6.0, 26.0, -8.6, pi, -2 * pi), (36.2, 6.6, 34.0, -9.6, pi, -2 * pi)],
                   [(33.4, "siaga2"), (34.44, "siaga2"), (34.56, "lari"), (34.76, "jongkok"), (34.88, "jongkok"), (34.96, "udara"), (35.12, "gulung"), (35.32, "a_atas"), (36.2, "a_atas")], "kaito", 1.25)
        return P, (r, k)
    wajah = P4((-.05, 1.16, -.26), -.50, .16, .30, (-15, 30, 2), (16, 24, 0), (.62, .72, -.30), ((-.50, .16, .55), (.54, 0, -.62)))
    P = P4k([(35.2, "tegak"), (35.62, "kibas"), (35.80, "kibas"), (35.98, "kibas2"), (36.25, "kibas2"), (DUEL2 - .04, "tegak"), (DUEL2 + .10, wajah), (36.9, wajah), (37.3, "tegak"), (37.9, "tawa"), (38.4, "tawa")], 4.0, .52)
    g = _tulang(P(DUEL2 - .02), RJ - DM)["kepala"]
    r = Pelaku([(35.2, -7.0, 33.0, -9.0, pi, 0), (35.60, -5.0, 30.5, -5.0, pi, 0), (35.84, -4.0, 25.0, -3.4, pi, .9 * pi), (36.08, -5.4, 19.0, 0, pi, 2 * pi), (36.30, -5.0, 25.0, 1.0, pi, 2.8 * pi), (DUEL2, *(g + V(-2.6, -2.8, 7.4)), pi, 4 * pi), (36.74, *(g + V(3.6, -4.2, 8.0)), pi, 4 * pi), (37.3, 5.0, 10.0, 6.0, pi, 4 * pi), (37.55, 5.4, 0, 8.0, pi, 4 * pi), (38.4, 5.4, 0, 8.2, pi, 4 * pi)],
               [(35.2, "a_kanan"), (35.6, "udara"), (35.80, "gulung"), (36.05, "udara"), (36.25, "gulung"), (36.42, "a_kanan"), (36.50, "a_kanan"), (36.58, "t_kanan"), (36.74, "l_kanan"), (37.1, "udara"), (37.55, "jongkok"), (38.0, "siaga")], "ren", 1.25)
    k = Pelaku([(35.2, 7.0, 33.0, -8.4, pi, 0), (35.62, 4.6, 31.5, -4.6, pi, 0), (35.88, 3.4, 35.5, -3.0, pi, -.9 * pi), (36.14, 4.6, 36.0, .5, pi, -2 * pi), (36.36, 4.2, 34.0, 1.4, pi, -3 * pi), (DUEL2 + .07, *(g + V(2.4, -2.4, 7.2)), pi, -4 * pi), (36.80, *(g + V(-3.6, -5.2, 8.2)), pi, -4 * pi), (37.35, -5.0, 10.0, 6.0, pi, -4 * pi), (37.60, -5.4, 0, 8.4, pi, -4 * pi), (38.4, -5.4, 0, 8.6, pi, -4 * pi)],
               [(35.2, "a_atas"), (35.62, "udara"), (35.86, "gulung"), (36.12, "udara"), (36.32, "gulung"), (36.50, "a_kiri"), (36.58, "a_kiri"), (36.66, "t_kiri"), (36.82, "l_kiri"), (37.15, "udara"), (37.60, "jongkok"), (38.1, "siaga2")], "kaito", 1.25)
    return P, (r, k)


def duel1_(m, T):
    """Lin menahan bacokan raksasa itu, lalu melontarkan kedua sahabatnya ke atas."""
    t = T - DUEL1
    langit_abu(m, T, LD + V(0, 7, -2), .12 + .9 * max(0, 1 - 5 * abs(t)))
    takhta(m, T, 1.2)
    P, h = _duel(1)
    raja4(m, T, RJ, P(T), dict(buka=.8 * denyut(33.8, 34.7, T), tunduk=.30 * ease(34.3, 34.5, T), kibar=.45, api_pedang=1.0))
    dua4(m, T, DM, h, senjata=1.8)
    a, b = SIKAP["lin_siap"], _ubah("lin_tangkis", pinggul=(0, .86, .05), condong=(-.10, 0))
    v = lerp(a, b, ease(34.05, 34.25, T))
    v[1] -= .22 * np.exp(-6 * t) * (t > 0)
    sosok(m, T, "lin", LD, pi, v, 1.2, 0, 0, 1.0, dict(marah=.8, mata=1.1, buka=.7 * denyut(34.3, 35.2, T)), (0, .2, .6))
    c = LD + V(0, 6.2, -1.2)
    N = unit(V(0, .55, -.83))
    s = 6.0 * ease(34.08, 34.36, T) * (1 - ease(35.3, 35.6, T))
    if s > .1:
        taiji(m, c, N, s * (1 + .05 * sin(40 * T) * np.exp(-3 * max(0, t))), 0, 0, atas=(sin(3 * T), cos(3 * T), 0))
        pusaran(m, 2 * T, c, N, s, 30, 1.0, 4)
    if t > 0:
        p = c + 1.0 * N
        for j in range(3):
            gelombang(m, LD + V(0, .1, 0), 1 + (26 + 12 * j) * t, 3.0 - .8 * j, .07 + 1.1 * t, (7, 0, 1)[j])
        for w in (0, 7):
            percik(m, p, t, 90, 19, 70 + w, w, 1.0, .17, 7)
        debu_besar(m, T, LD + V(0, 0, -4), t, 7, 9, 4, .8, 14)
        if t < .10:
            kilau(m, p + 2 * unit(m.eye - p), 5.0 * (1 - t / .10), m.eye, .3)
    for i, q in enumerate((34.84, 34.90)):                                     # pijakan cahaya yang melontarkan
        e = T - q
        if -.12 < e < .35:
            taiji(m, DM + V(4.2 * (2 * i - 1), 3.4, 3.5), up, 1.9 * ease(-.12, 0, e) * (1 - ease(.12, .35, e)) + .05, 0, 0)
            gelombang(m, DM + V(4.2 * (2 * i - 1), 3.0, 3.5), .5 + 9 * max(0, e), 1.2, .1 + 2.2 * max(0, e), (0, 4)[i]) if e > 0 else None
    ekor_api_es(m, T, DM, h, 8, .02, 34.9)
    udara_abu(m, T, DM + V(0, 6, -4), 14)


def duel2_(m, T):
    """Tamparannya meleset; dua tebasan bersilang menghantam wajahnya, dan luka itu menutup lagi."""
    t = T - DUEL2
    langit_abu(m, T, RJ + V(0, 32, 12), .14 + .6 * max(0, 1 - 7 * abs(t)))
    takhta(m, T, 1.2)
    P, h = _duel(2)
    v = napas(P(T), T, .5)
    R = raja4(m, T, RJ, v, dict(buka=.3 + .6 * denyut(DUEL2, 37.0, T) + .5 * ease(37.5, 37.8, T), tunduk=.10 - .30 * ease(DUEL2, DUEL2 + .12, T) * (1 - ease(37.1, 37.4, T)), toleh=.30 * denyut(DUEL2, 37.1, T), kibar=.5, api_pedang=.8))
    dua4(m, T, DM, h, senjata=1.8)
    ekor_api_es(m, T, DM, h, 6, .02)
    c, H = R["kepala"], R["H"]
    for i, (q, d) in enumerate(((DUEL2, 1), (DUEL2 + .07, -1))):
        z = h[i].letak(q)
        p = DM + z[:3] + V(0, 1.75, 0)
        A = rot(z[3])
        sabet(m, 5.6 * (A @ V(1.0 * d, .75, .3)), 5.6 * (A @ V(-1.0 * d, -.75, .5)), p + A @ V(0, 0, .3), q - .10, q + .05, T, (0, 4)[i], 1.8, .34)
        _luka(m, T, q, p + A @ V(0, 0, 4.0), (0, 4)[i], 1.7)
        w = ease(q, q + .04, T) * (1 - ease(37.15, 37.65, T))                  # dua luka bersilang di wajah, menutup perlahan
        if w > .02:
            for s in range(6):
                x0, x1 = (-1 + s / 3) * w, (-1 + (s + 1) / 3) * w
                g = lambda x: c + BR * (H @ V(.30 * x * d, .10 + .26 * x, .46 - .10 * x * x))
                m.rod(g(x0), g(x1), .42 * (1 - .6 * abs(.5 * (x0 + x1))) * w, PIJAR, (0, 4)[i], 7)
                m.rod(g(x0) + .3 * (H @ V(0, 0, 1)), g(x1) + .3 * (H @ V(0, 0, 1)), .18 * (1 - .6 * abs(.5 * (x0 + x1))) * w, PIJAR, 7, 6)
            if T > 37.1:
                asap(m, c + BR * (H @ V(.12 * d, .25, .55)) + V(0, 3 * (T - 37.1), 0), 1.5, .3 + .7 * (T - 37.1), 4, i)
    bara_api(m, T, RJ + V(0, 18, 12), 16, 110, 28, .5, 8, 0, .12)


# ############################################################ dua pedang, satu tebasan, dan sebuah langkah mundur
SATU4 = 38.86


def _pusat_dua(T):
    u = ease(37.7, 40.0, T)
    return DM + V(0, lerp(20, 39, u ** .8), 9.0 - 1.5 * u)


def dua_(m, T):
    """Dua pedang. Satu tebasan."""
    t = T - SATU4
    c = _pusat_dua(T)
    langit_abu(m, T, c + V(0, 4, 0), .14 + .9 * max(0, 1 - 4 * abs(t)))
    takhta(m, T, 1.2)
    raja4(m, T, RJ, napas(R4["tawa"], T, .7), dict(tunduk=-.35, buka=.35, mata=1.2))
    w = ease(38.50, 38.84, T)                                                  # kedua pedang dipertemukan
    g = c + V(0, 1.95 + 1.1 * ease(39.2, 39.8, T), -.72 + .4 * ease(39.2, 39.8, T))
    for i, (n, d) in enumerate((("ren", -1), ("kaito", 1))):
        o = c + V(lerp(1.20, .74, w) * d, .10 * sin(5 * T + 2 * i), 0)
        yaw = pi + .20 * d
        v = lerp(SIKAP["udara"], SIKAP["siaga"], .45).copy()
        v[3], v[5] = .10, 0
        tepi = o + V(.75 * d, 1.55, -.35)
        p = lerp(tepi, g + V(.02 * d, -.10 + .20 * i, 0), w)
        v = tangan_ke(v, o, yaw, 1.0, p, d > 0)
        if d < 0:
            v = tangan_ke(v, o, yaw, 1.0, lerp(o + V(.45, 1.2, -.5), p, w), True) if t > 0 else v
        D = unit(lerp(V(.75 * d, 1.0, .15), V(-.55 * d, 1.0, -.05), w))
        sosok(m, T, n, o, yaw, v, 1.0, 0, 0, 0.0, dict(MENYATU[i], marah=.95, buka=.5 * denyut(38.7, 40.0, T)), (0, -.9, .3))
        aura3(m, T, o, 0 if d < 0 else 4, .8)
        if t < 0:
            (bilah_api if d < 0 else bilah_es)(m, p, D, T, 1.4, 2.4)
    if t >= 0:
        pedang_satu(m, g, V(.03 * sin(3 * T), 1, .10 + .5 * ease(39.3, 39.9, T)), T, 2.4 + 4.6 * ease(0, .45, t), 1.0)
        for k in (0, 4, 7):
            percik(m, g + V(0, 1.6, 0), t, 60, 11, 20 + k, k, .9, .09, 4)
        for j in range(2):
            gelombang(m, g + V(0, .6, 0), .4 + (15 + 8 * j) * t, .9, .1 + 1.5 * t, (0, 4)[j])
        if t < .12:
            kilau(m, g + V(0, 1.6, 0) + unit(m.eye - g), 3.4 * (1 - t / .12), m.eye, .3)
    p = np.random.default_rng(3).random((3, 40))
    for j in range(40):                                                        # garis angin: mereka melesat naik
        q = c + V(16 * (p[0, j] - .5), 18 * ((p[1, j] - 1.8 * T) % 1 - .5), 12 * (p[2, j] - .7))
        if np.linalg.norm(q - m.eye) > 2.5 and abs(q[0] - c[0]) > 1.9:
            m.rod(q, q + V(0, 1.6, 0), .018, PIJAR, 7, 4)
    bara_api(m, 2 * T, c - V(0, 9, 0), 14, 90, 20, .5, 8, 0, .09)


LAMBAT.update(jepit4_=((39.8, 1), (40.16, 1), (40.28, .30), (40.85, .30), (41.05, 1), (43.3, 1)),
              jarilepas_=((42.9, 1), (44.30, 1), (44.42, .20), (45.10, .20), (45.28, 1), (46.9, 1)))
CATCH, PATAH = 40.20, 44.36


@lru_cache(None)
def _raja_jepit4():
    a, b = SIKAP["raja_siap"].copy(), SIKAP["jepit_"].copy()
    for v in (a, b):
        v[18:21] = (.55, .80, .10)
    c = _ubah("jepit_", pinggul=(-.03, 1.23, .07), condong=(.16, .05), puntir=.26, arah=(.55, .80, .10))
    d = _ubah("jepit_", pinggul=(.02, 1.20, .02), condong=(.02, .02), puntir=.34, arah=(.55, .80, .10))
    lp = P4((-.06, 1.12, -.26), -.50, .20, .45, (-20, 33, -3), (17, 25, 0), (.62, .72, -.30), ((-.50, .16, .55), (.54, 0, -.62)))
    lp2 = P4((-.03, 1.10, -.16), -.22, .10, .20, (-11, 27, 9), (16, 20, 4), (.50, .85, -.05), ((-.52, 0, .45), (.54, 0, -.58)))
    return P4k([(39.4, a), (39.95, a), (CATCH - .02, b), (41.0, b), (42.0, c), (43.0, c), (43.6, d), (PATAH - .06, d), (PATAH + .26, lp), (44.9, lp), (45.7, lp2), (47.2, lp2)], 3.6, .52)


def _jepit4(m, T):
    P = _raja_jepit4()
    v = napas(P(T), T, .5)
    lepas = T - PATAH
    beku = ease(43.05, 44.0, T)
    if 0 < -lepas < 1.2:                                                       # tangannya bergetar menahan
        v[12:15] += .012 * beku * np.array([sin(47 * T), sin(53 * T), sin(41 * T)])
    hilang = 0.0 if lepas < 0 else .9
    R = raja4(m, T, RJ, v, dict(mata=lerp(1.15, 1.5, ease(43.4, 44.1, T)), jepit=ease(39.9, CATCH, T), kibar=.35 + .4 * np.exp(-2 * max(0, T - CATCH)) * (T > CATCH) + .3 * denyut(PATAH, 46.2, T), tunduk=-.10 * (1 - ease(39.9, CATCH, T)) + .06 + .10 * ease(41.6, 42.2, T) * (1 - ease(43.6, 44.0, T)) - .25 * denyut(PATAH, 45.6, T), toleh=-.10 - .15 * ease(43.3, 44.0, T), buka=.45 * denyut(41.0, 42.8, T) + .95 * ease(PATAH, PATAH + .14, T) * (1 - .6 * ease(45.6, 46.6, T)), hilang=hilang, genggam=.35))
    f = R["jari"]
    D = unit(V(.12, -.55, -.83))
    L = 8.4
    t = T - CATCH
    dorong = .35 * np.exp(-6 * t) * sin(20 * t) if t > 0 else 0
    if t < 0:
        w = max(0.0, (T - 39.2) / (CATCH - 39.2)) ** 1.7
        ujung = lerp(DM + V(4, 56, 26), f, w)
    else:
        ujung = f + V(0, dorong, 0) + beku * .10 * V(sin(39 * T), sin(43 * T), 0)
    global _F_PATAH, _J_PATAH
    if "_F_PATAH" not in globals():                                            # letak jari dan pedang tepat saat patah
        v0 = P(PATAH - .001)
        from engine.core import Mesh
        s = Mesh()
        s.eye = m.eye
        R0 = raja_(s, PATAH, RJ, 0, v0, 1.0, dict(jepit=1.0, genggam=.35), BR)
        _F_PATAH, _J_PATAH = R0["jari"], [np.array(q) for q in R0["patah"]]
    if lepas > 0:                                                              # pedang itu menembus dan terus turun
        ujung = _F_PATAH + D * (1.6 * lepas + 30 * lepas ** 2) if lepas < .55 else _F_PATAH + D * (1.6 * .55 + 30 * .3025)
        ujung = ujung + V(0, -9 * max(0, lepas - .55), 0)
        D = unit(D + V(0, -.5, 0) * ease(0, .5, lepas))
    g = ujung - D * L
    if lepas < 1.5:
        pedang_satu(m, g, D, T, L, 1.5)
    for i, (n, d) in enumerate((("ren", -1), ("kaito", 1))):
        o = g + V(.85 * d, -1.9, .95) + V(0, .10 * sin(9 * T + i), 0)
        yaw = pi + .15 * d
        vv = lerp(SIKAP["udara"], SIKAP["t_atas"], .5 if t < 0 else .35).copy()
        vv = tangan_ke(vv, o, yaw, 1.1, g + .16 * (i - .5) * D, d > 0)
        sosok(m, T, n, o, yaw, vv, 1.1, 0, 0, 0.0, dict(MENYATU[i], marah=.95, buka=.6 * (1 - ease(40.8, 41.3, T)) + .7 * ease(43.4, 43.8, T), mata=1.1), (0, 1.0, .4) if t < 0 or lepas > 0 else (0, .2, .3))
        aura3(m, T, o, (0, 4)[i], .5 + .5 * beku, 1.1)
    return dict(R=R, f=f, ujung=ujung, D=D, t=t, lepas=lepas, beku=beku, g=g)


def jepit4_(m, T):
    """Ia menangkapnya dengan dua jari, seperti dulu."""
    langit_abu(m, T, RJ + V(0, 24, 14), .14 + .9 * max(0, 1 - 5 * abs(T - CATCH)))
    takhta(m, T, 1.2)
    q = _jepit4(m, T)
    f, t = q["f"], q["t"]
    if t > 0:
        for w in (0, 4):
            percik(m, f, t, 90, 22, 30 + w, w, 1.1, .22, 7)
        for j in range(2):
            gelombang(m, f - V(0, 1, 0), 1 + (34 + 16 * j) * t, 2.4, .06 + 1.2 * t, (0, 4)[j])
        if t < .14:
            kilau(m, f + 3 * unit(m.eye - f), 6.0 * (1 - t / .14), m.eye, .4)
    bara_api(m, T, RJ + V(0, 12, 14), 16, 110, 26, .4, 8, 0, .12)


def jarilepas_(m, T):
    """Kali ini, ia kehilangan jari-jarinya."""
    langit_abu(m, T, RJ + V(0, 26, 14), .14 + .9 * max(0, 1 - 6 * abs(T - PATAH)))
    takhta(m, T, 1.2)
    q = _jepit4(m, T)
    R, t, b = q["R"], q["lepas"], q["beku"]
    if t < 0 and b > .02:                                                      # es merambat di jari, api menyala di dalamnya
        for j, P in enumerate(R["patah"]):
            for k in range(9):
                u = k / 8
                w = ease(.8 * (1 - u), .8 * (1 - u) + .25, b * 1.05)
                if w < .03:
                    continue
                c = lerp(P[3], P[2], min(1, 3 * u)) if u < .33 else lerp(P[2], P[0], (u - .33) / .67)
                a = 2.4 * k + 3 * j
                e = unit(np.cross(unit(P[0] - P[3]), V(cos(a), sin(a), .3)))
                kristal(m, c + .3 * e, unit(e + .3 * V(0, 1, 0)), 1.5 * w, .26 * w, 0, .03)
                if k % 2:
                    nyala(m, c + .4 * e, 1.0 * w, T, k + 9 * j, warna=0)
        for j in range(int(6 * ease(43.7, 44.3, T))):                          # retakan bara
            P = R["patah"][j % 2]
            c = lerp(P[0], P[1], .2 + .13 * j)
            m.rod(c + V(-.5, .3, .62), c + V(.5, -.3 + .2 * (j % 3), .62), .08, PIJAR, 7, 5)
    if t > 0:
        f = _F_PATAH
        for w in (0, 4, 7):
            percik(m, f, t, 90, 17, 80 + w, w, 1.2, .20, 6)
        for j in range(2):
            gelombang(m, f - V(0, 1, 0), 1 + (34 + 16 * j) * t, 2.2, .06 + 1.2 * t, (0, 4)[j])
        if t < .03:
            kilau(m, f + 3 * unit(m.eye - f), 3.4 * (1 - t / .03), m.eye, .4)
        r = np.random.default_rng(7).random((4, 160))
        for j, P in enumerate(_J_PATAH):                                       # dua jari terlempar, lalu luruh jadi abu
            k = P[1] * .55 + P[2] * .45
            c = k + V((-3.0, 4.0)[j], 9.0, 9.0) * t + V(0, -9 * t * t, 0)
            s = 1 - ease(.45, 1.15, t)
            Q = roll((3.2, -2.6)[j] * t) @ tilt(2.2 * t)
            z = [c + s * (Q @ (x - k)) for x in P]
            if s > .04:
                for x, y, w in ((z[0], z[1], .62), (z[1], z[2], .54)):
                    m.rod(x, y, w * s, BESI_ONI, 5.0, 9)
                    m.rod(x, y, (w + .16) * s, 3, 0, 9)
                tanduk(m, z[2], unit(z[3] - z[2]), V(0, 0, 0), 1.9 * s, .50 * s, KREM, 4, 7, .10 * s)
                bola(m, z[0], V(.62, .62, .62) * s, PIJAR, garis=0, v=0, n=9, b=7)
                for k_ in range(4):
                    kristal(m, lerp(z[0], z[2], k_ / 3), unit(Q @ V(cos(2 * k_), sin(2 * k_), .4)), 1.3 * s, .24 * s, 0, .03)
            for i in range(80):                                                # butir abu
                a = t - .40 - .7 * r[0, i + 80 * j]
                if 0 < a < 1.1:
                    x = c + V(2.4 * (r[1, i + 80 * j] - .5) + 3 * a, 3.4 * (r[2, i + 80 * j] - .5) + 1.6 * a, 2 * (r[3, i + 80 * j] - .5) + 1.4 * a)
                    _serpih_abu((ARANG, BESI)[i % 2]).taruh(m, x[None], 5 * r[1, i], np.array([.22 * sin(pi * a / 1.1)]))
        sabet(m, V(-7, 9, 4), V(7, -11, 6), f - V(0, 6, 0), PATAH, PATAH + .16, T, 0, 1.6, .5)
        sabet(m, V(-6.2, 8, 4), V(6.2, -10, 6), f - V(0, 6, 0), PATAH + .01, PATAH + .17, T, 4, 1.0, .5)
    bara_api(m, T, RJ + V(0, 12, 14), 16, 110, 26, .4, 8, 0, .12)


# ------------------------------------------------------------ satu langkah mundur
MUNDUR = 47.75


@lru_cache(None)
def _mundur4():
    a = P4((-.03, 1.10, -.12), -.20, .10, .15, (-10, 27, 10), (16, 20, 4), (.50, .85, -.05), ((-.46, 0, .40), (.46, 0, -.10)))
    b = P4((.10, 1.12, -.10), -.16, -.06, .10, (-10, 27, 11), (16, 20, 4), (.50, .85, -.05), ((-.46, .46, .10), (.46, 0, .16)))
    c = P4((-.04, .98, -.18), .10, .10, .05, (-9, 25, 12), (16, 18, 6), (.52, .83, .02), ((-.50, 0, -.52), (.48, 0, .46)))
    d = P4((0, 1.10, -.06), .10, .04, .06, (-10, 27, 12), (16, 17, 6), (.45, .88, .05), ((-.48, 0, -.40), (.46, 0, .36)))
    e = P4((0, 1.14, -.02), .16, .02, .10, (-10, 28, 12), (16, 17, 6), (.45, .88, .05), ((-.48, 0, -.34), (.46, 0, .30)))
    return P4k([(46.4, a), (46.9, a), (47.35, b), (MUNDUR, c), (48.0, c), (48.7, d), (49.6, e), (52, e)], 3.0, .55)


def _raja_mundur(m, T, r=None):
    o = RJ + V(0, 0, -5.0 * ease(47.0, MUNDUR, T))
    v = napas(_mundur4()(T), T, .7)
    if T > MUNDUR:
        v[1] -= .05 * np.exp(-5 * (T - MUNDUR)) * abs(cos(9 * (T - MUNDUR)))
    return raja4(m, T, o, v, dict(dict(hilang=.9, jepit=.55, genggam=.35, kibar=.35 + .3 * denyut(47.2, 48.6, T), mata=1.35, tunduk=.10 + .16 * ease(48.4, 49.2, T), toleh=-.05 - .22 * ease(48.4, 49.2, T), buka=.30 * (1 - ease(48.6, 49.6, T))), **(r or {})))


def _tapak_mundur(m, T):
    t = T - MUNDUR
    if t > 0:
        c = RJ + V(-4.6, .1, -9.5)
        for j in range(3):
            gelombang(m, c, 2 + (30 + 12 * j) * t, 3.4 - .8 * j, .06 + 1.0 * t, (0, 3, 0)[j])
        debu_besar(m, T, c, t, 12, 13, 4, 1.6, 14)
        pecah(m, c + V(0, .4, 0), t, 44, 14, 77, 1.3, (0, 12, 4), 1.6, (ARANG, BATA, BESI))


def _dua_mendarat(m, T):
    for i, (g, d) in enumerate((("ren", -1), ("kaito", 1))):
        o = DM + V(2.4 * d, 0, 1.0)
        v = kunci_pose((46.3, "jongkok"), (46.75, "jongkok"), (47.4, ("siaga", "siaga2")[i]), (52, ("siaga", "siaga2")[i]))(T)
        sosok(m, T, g, o, pi, napas(v, T, .4, i), 1.0, 0, 0, 1.5, dict(MENYATU[i], marah=.7), (0, .1, -.7))
        aura3(m, T, o, (0, 4)[i], .6)


def mundur_(m, T):
    """Sang raja mundur satu langkah."""
    langit_abu(m, T, RJ + V(0, 6, 0), .12 + .35 * max(0, 1 - 4 * abs(T - MUNDUR)))
    takhta(m, T, 1.2)
    _raja_mundur(m, T)
    _tapak_mundur(m, T)
    _dua_mendarat(m, T)
    udara_abu(m, T, DM + V(0, 3, -8), 13)


def ragu_(m, T):
    """Yang pertama dalam seribu tahun: ia menatap tangannya."""
    langit_abu(m, T, RJ + V(0, 30, 8), .13)
    takhta(m, T, 1.2)
    R = _raja_mundur(m, T)
    for P in R["patah"][:2]:                                                   # asap dan bara dari dua jari yang patah
        for j in range(4):
            t = (.7 * T + .25 * j) % 1
            asap(m, P[0] + unit(P[1] - P[0]) * 1.0 + V(.4 * sin(5 * t + j), 3.6 * t, .5), .45 + .9 * t, .25 + .7 * t, 4, j)
        bara_api(m, T, P[0], .8, 10, 3.5, .7, 5, 0, .09)
    udara_abu(m, T, RJ + V(0, 20, 14), 13)


# ------------------------------------------------------------ dan ia tetap tersenyum
RJ5 = RJ + V(0, 0, -5.0)


@lru_cache(None)
def _senyum4():
    kk = ((-.46, 0, -.30), (.46, 0, .28))
    j = lambda p, b, mi, pu, ki, ka: P4(p, b, mi, pu, ki, ka, (.45, .88, .05), kk)
    return P4k([(50.4, j((0, 1.14, -.02), .16, .02, .10, (-10, 28, 12), (16, 17, 6))), (50.8, j((0, 1.14, -.02), .16, .02, .10, (-10, 28, 12), (16, 17, 6))),
                (51.3, j((0, 1.18, -.04), .02, 0, .16, (-13, 29, 11), (16, 17, 6))), (52.2, j((0, 1.20, -.04), -.04, .02, .18, (-14, 29, 10), (16, 17, 6))),
                (52.7, j((.03, 1.16, .06), .20, .05, .02, (-11, 25, 14), (16, 18, 6))), (53.4, j((-.03, 1.18, .04), .14, -.03, .14, (-14, 24, 12), (16, 19, 5))),
                (54.2, j((0, 1.22, -.06), -.12, 0, .10, (-15, 21, 8), (16, 19, 5))), (54.8, j((.03, 1.15, .08), .26, .04, -.06, (-9, 23, 14), (16, 20, 5))),
                (55.6, j((-.03, 1.19, .02), .12, -.04, .16, (-16, 26, 9), (17, 21, 4))), (56.3, j((0, 1.22, -.04), -.06, 0, .10, (-13, 19, 7), (16, 19, 5))), (57, j((0, 1.22, -.04), -.04, 0, .10, (-13, 19, 7), (16, 19, 5)))], 1.9, .50)


def senyum4_(m, T):
    """Ia tetap tersenyum. Kalian tidak bisa membunuhku. Aku lebih tua dari kematian."""
    langit_abu(m, T, RJ5 + V(0, 34, 10), .14)
    takhta(m, T, 1.2)
    b = bicara(T) if 52.6 < T < 53.8 or 54.75 < T < 56.25 else 0
    v = napas(_senyum4()(T), T, .7)
    v[3] -= .05 * b
    tumbuh = ease(51.0, 51.75, T)
    R = raja4(m, T, RJ5, v, dict(hilang=.9 * (1 - tumbuh), jepit=.55 * (1 - ease(52.2, 52.8, T)), genggam=.30 + .25 * sin(2 * T) ** 2 * ease(52.5, 53, T), mata=1.2 + .3 * b, buka=min(1, 1.6 * b + .32 * ease(50.75, 51.1, T) * (1 - ease(52.3, 52.6, T)) + .28 * ease(56.2, 56.4, T)), kibar=.32 + .12 * sin(1.1 * T), tunduk=.14 + .12 * b - .12 * denyut(53.8, 54.8, T), toleh=-.27 * (1 - ease(51.6, 52.4, T)) + kw(T, (52.4, 0), (53.2, .16), (54.2, -.12), (55.4, .14), (56.5, 0))))
    if 0 < tumbuh < 1:
        for P in R["patah"][:2]:
            nyala(m, lerp(P[0], P[1], .9), 1.6, T, 3, warna=0)
            percik(m, lerp(P[0], P[1], .9), (T * 1.6) % .5, 18, 6, int(3.2 * T), 0, .5, .10, 4)
    bara_api(m, T, RJ5 + V(0, 14, 16), 16, 110, 28, .35, 8, 0, .12)


# ------------------------------------------------------------ Lin
LN = DM + V(0, 0, -5.0)
_LT = lambda **k: _ubah("tegak", **k)
LIN_BUKA = dict(
    diam=_LT(kiri=(-.46, 1.05, .10), kanan=(.62, 1.50, .30), arah=(0, 1, .02)),
    depan=_LT(pinggul=(0, 1.0, .04), kiri=(-.36, 1.48, .66), kanan=(.36, 1.48, .66), arah=(0, 1, .02)),
    kiri=_LT(pinggul=(-.02, .99, .04), puntir=-.10, kiri=(-.62, 1.66, .58), kanan=(.36, 1.44, .64), arah=(0, 1, .02)),
    dua=_LT(pinggul=(0, .98, .05), kiri=(-.66, 1.70, .56), kanan=(.66, 1.70, .56), arah=(0, 1, .02)),
)
TG = LN + V(-1.05, 0, -.55)                                                    # tongkat Lin tertancap di tanah


def tongkat_tancap(m, T, c=None):
    tongkat(m, (TG if c is None else c) + V(0, 1.7, 0), unit(V(.05, 1, .04)), T)


def _raja_jauh(m, T, api=1.0):
    langit_abu(m, T, LN + V(0, 3, 0), .06)
    raja4(m, T, RJ5, napas(_senyum4()(min(T, 56.9)), T, .7), dict(buka=.3, mata=1.3, tunduk=.2))


def lin5_(m, T):
    """Kalau begitu, kami tidak akan membunuhmu, kata Lin."""
    langit_abu(m, T, LN + V(0, 3, -2), .05)
    gunung(m, 1.0)
    b = bicara(T) if 56.75 < T < 57.4 else 0
    v = napas(kunci_pose((56.3, LIN_BUKA["diam"]), (57.5, LIN_BUKA["diam"]), (57.9, _LT(kiri=(-.46, 1.05, .10), kanan=(.72, 1.30, .45), arah=(0, 1, .02))), (58.8, LIN_BUKA["diam"]))(T), T, .3)
    sosok(m, T, "lin", LN, pi, v, .96, 0, 0, 1.0, dict(marah=.55, mata=1.05, buka=b, tunduk=-.16, sinar=.0), (.2, .1, -.9))
    for i, (g, d) in enumerate((("ren", -1), ("kaito", 1))):
        o = DM + V(2.1 * d, 0, -2.6)
        sosok(m, T, g, o, pi, napas(SIKAP[("siaga", "siaga2")[i]], T, .4, i), 1.0, 0, 0, 1.4, dict(MENYATU[i], marah=.5, toleh=.35 * d * ease(56.9, 57.4, T)), (.1, .1, -.8))
        aura3(m, T, o, (0, 4)[i], .4)
    udara_abu(m, T, LN, 8, 60)


PUTIH, HITAM4 = 60.40, 61.50


def _cahaya(m, T, p, u, putih):
    """Bola cahaya putih atau hitam di atas telapak tangan."""
    if u < .02:
        return
    s = u * (1 + .06 * sin(11 * T))
    if putih:
        bola(m, p, V(.27, .27, .27) * s, PIJAR, garis=0, v=7, n=17, b=11)
        bola(m, p, V(.25, .25, .25) * s, PIJAR, garis=.012, v=1, n=17, b=11) if False else None
    else:
        bola(m, p, V(.27, .27, .27) * s, CAT, garis=.05, v=NAVY, n=17, b=11)
        cincin(m, p, .38 * s, .026 * s, rot(2 * T) @ tilt(.9), 1)
        cincin(m, p, .33 * s, .018 * s, rot(-2 * T) @ tilt(2.0), 7)
    for j in range(16):
        a = 2 * pi * j / 16 + (2.2 if putih else -2.2) * T
        h = (1.3 * T + j * .37) % 1
        q = p + (.30 + .75 * h) * u * V(cos(a) * (1 - .4 * h), .9 * h - .1, sin(a) * (1 - .4 * h))
        bara(m, q[None], .055 * u * sin(pi * h), 7 if putih else 1)
    for j in range(5):
        a = 2 * pi * j / 5 + (3 if putih else -3) * T
        q = p + .30 * s * V(cos(a), .3 * sin(2 * a), sin(a))
        m.rod(p + .22 * s * unit(q - p), p + .52 * s * unit(q - p + V(0, .2, 0)), .018 * u, PIJAR, 7 if putih else 1, 5)


def _lin_buka(T):
    return Pegas_lin()(T)


@lru_cache(None)
def Pegas_lin():
    L = LIN_BUKA
    return Pegas(kunci_pose((58.0, L["diam"]), (58.55, L["diam"]), (59.3, L["depan"]), (60.15, L["depan"]), (60.5, L["kiri"]), (61.25, L["kiri"]), (61.6, L["dua"]), (64, L["dua"])), 58.0, 64.0, 2.4, .7)


def tangan4_(m, T):
    """Lin membuka kedua tangannya. Separuh cahaya putih, separuh hitam."""
    a, b = ease(PUTIH, PUTIH + .3, T), ease(HITAM4, HITAM4 + .3, T)
    langit_abu(m, T, LN + V(0, 2, -1), .05 + .25 * max(0, 1 - 4 * abs(T - PUTIH)) + .15 * max(0, 1 - 4 * abs(T - HITAM4)))
    gunung(m, 1.0)
    v = napas(_lin_buka(T), T, .25)
    _, _, _ = sosok(m, T, "lin", LN, pi, v, .96, 0, 0, 0.0, dict(marah=.30, mata=lerp(1.0, 1.05, a), tunduk=.10 * (1 - a), sinar=min(a, 1)), (.2, .2, -.9))
    tongkat_tancap(m, T, LN + V(-1.35, 0, .55))
    for d, u, i in ((-1, a, 12), (1, b, 15)):
        p = LN + .96 * (rot(pi) @ (np.array(v[i:i + 3]) + V(.02 * d, .42, .05)))
        _cahaya(m, T, p, u, d < 0)
        t = T - (PUTIH if d < 0 else HITAM4)
        if t > 0:
            percik(m, p, t, 40, 4.5, 11 + d, 7 if d < 0 else 1, .8, .045, 2)
            gelombang(m, p - V(0, .3, 0), .2 + 5 * t, .4, .1 + 1.6 * t, 7 if d < 0 else 1)
    udara_abu(m, T, LN, 8, 60)


# ############################################################ segel yin-yang
def ingatguru_(m, T):
    """Dulu biksu tua itu menahan sang raja hanya selama satu tarikan napas, karena ia berdiri sendirian."""
    s = T - 62.3 + 45.0
    LANGIT[0] = 4
    langit_iblis(m, s, TAMENG, .22)
    LANGIT[0] = 6
    k = ease(65.4, 66.3, T)
    _tahan(m, s, .55 * k, .5 + .5 * k, True, 1.0 - .25 * k)
    _guru(m, s, GURU, lerp(SIKAP["tahan"], SIKAP["tahan2"], k), dict(marah=.5, sihir=.6, buka=.2 + .3 * k))
    for j in range(3):
        t = (s * .9 + j / 3) % 1
        gelombang(m, GURU + V(0, .1, 0), .8 + 9 * t, .7, .15 + .85 * t, (7, 1)[j % 2])
    bara_api(m, s, SC, 14, 90, 16, .4, 8, 0, .08)


def _dua_di_samping(m, T, u, api=0.0):
    """Ren dan Kaito di kiri kanan Lin; tangan mereka menyentuh pundaknya."""
    hasil = []
    for i, (g, d) in enumerate((("ren", 1), ("kaito", -1))):                   # Lin menghadap -z: Ren di sisi putih (+x), Kaito di sisi hitam (-x)
        o = LN + V(lerp(2.6, 1.22, u) * d, 0, lerp(2.2, .38, u))
        yaw = pi - .10 * d
        bahu = LN + V(.36 * d, 1.92, .10)
        v = _ubah("tegak", kiri=(-.50, 1.15, .15), kanan=(.50, 1.15, .15))
        sisi_ = d > 0                                                          # tangan yang di dekat Lin
        v = tangan_ke(v, o, yaw, 1.0, lerp(o + V(-.35 * d, 1.3, -.4), bahu, ease(.55, 1.0, u)), not sisi_ if False else (d < 0))
        luar = o + V(.55 * d, 1.75, -.75)
        v = tangan_ke(v, o, yaw, 1.0, lerp(o + V(.5 * d, 1.1, -.1), luar, api), not (d < 0))
        if u < 1:
            v = lerp(melangkah(v.copy(), T, 1.7, .8), v, ease(.75, 1.0, u))
        sosok(m, T, g, o, yaw, napas(v, T, .15, i), 1.0, 0, 0, 0.0, dict(MENYATU[i], marah=.35 + .5 * api, tunduk=.05, buka=.45 * api * (.6 + .4 * sin(7 * T + i))), (0, .1, -.6) if api < .1 else (0, .3, .7))
        aura3(m, T, o, (0, 4)[i], .4 + .5 * api)
        hasil.append(luar)
    return hasil


def _lin_segel(m, T, r=None, dorong=0.0):
    v = LIN_BUKA["dua"].copy()
    v[12:15] += np.array([.10, .15, .30]) * dorong
    v[15:18] += np.array([-.10, .15, .30]) * dorong
    v = napas(v, T, .2)
    sosok(m, T, "lin", LN, pi, v, .96, 0, 0, 0.0, dict(dict(marah=.4, mata=1.05, sinar=1.0), **(r or {})), (0, .3, .6))
    p = [LN + .96 * (rot(pi) @ (np.array(v[i:i + 3]) + V(0, .42, .05))) for i in (12, 15)]
    _cahaya(m, T, p[0], 1.0, True)
    _cahaya(m, T, p[1], 1.0, False)
    return p


def bahu_(m, T):
    """Lin tidak berdiri sendirian."""
    langit_abu(m, T, LN + V(0, 2, -1), .10)
    gunung(m, 1.0)
    _lin_segel(m, T, dict(senyum=.35 * ease(67.7, 68.1, T)))
    _dua_di_samping(m, T, ease(66.95, 67.75, T))
    udara_abu(m, T, LN, 8, 60)


PS = RJ5 + V(0, .12, 0)                                                        # pusat segel, tepat di bawah kaki sang raja
RS = 24.6


def _sungai(m, T, a, b, u, warna, benih=0, tinggi=5.0):
    """Aliran api atau es dari tangan ke lingkaran."""
    n = 26
    t = np.linspace(0, 1, n)
    q = lerp(np.asarray(a, float), np.asarray(b, float), t[:, None]) + np.stack((1.3 * np.sin(9 * t - 7 * T + benih) * np.sin(pi * t), tinggi * np.sin(pi * t) + .5 * np.sin(13 * t - 9 * T), 1.3 * np.cos(8 * t - 6 * T) * np.sin(pi * t)), 1)
    for j in range(n - 1):
        if t[j + 1] > u:
            break
        if np.linalg.norm(q[j] - m.eye) < 2.0:
            continue
        s = .5 + 1.2 * t[j]
        if warna == 0:
            nyala(m, q[j], 1.1 * s, T, j, condong=tuple(-.7 * unit(q[j + 1] - q[j]) + V(0, .3, 0)), warna=0)
        else:
            kristal(m, q[j], unit(q[j + 1] - q[j] + .5 * V(sin(3 * j), cos(2 * j), 0)), 1.5 * s, .24 * s, 0, .03)
        if j % 2:
            bara(m, (q[j] + .5 * V(sin(5 * j), cos(7 * j), sin(3 * j)))[None], .14 * s, warna)


def _raja_terjebak(T):
    """Sang raja menggeliat: menarik kaki, mengayun, lalu terseret turun."""
    a = 2 * pi * .55 * T
    kk = ((-.48, .10 * max(0, sin(a)), -.10), (.48, .10 * max(0, -sin(a)), .20))
    return P4((.08 * sin(a), 1.06 + .05 * cos(2 * a), .04 * cos(a)), .10 + .16 * sin(a + .6), .12 * sin(a), .30 * sin(a + 1.0),
              (-15 + 4 * sin(1.3 * a), 24 + 6 * sin(a + 2), 8 + 5 * cos(a)), (15 + 2 * sin(a), 26 + 6 * cos(a + 1), 4 + 5 * sin(a)), (.60 + .3 * sin(a), .75, .30 * cos(a)), kk)


@lru_cache(None)
def _terjebak():
    return Pegas(_raja_terjebak, 67.5, 80.0, 2.2, .5)


def _putar_segel(T):
    """Sudut putar lingkaran: mulai pelan pada 72,4 lalu makin cepat."""
    t = max(0.0, T - 72.40)
    return .9 * t ** 2 if t < 3 else 8.1 + 5.4 * (t - 3)


def _segel(m, T, r=RS, portal=0.0):
    if r < .3:
        return
    a = _putar_segel(T)
    taiji(m, PS, up, r, 0 if portal < .5 else 2, 0, atas=(sin(a), 0, -cos(a)))
    pusaran(m, 1.2 * T + .4 * a, PS + V(0, .8, 0), up, r, 60, 2.2, 5)


def _pita(m, T, u, n=2):
    """Pita cahaya putih dan hitam yang melilit sang raja dari bawah ke atas."""
    if u < .02:
        return
    for k in range(2 * n):
        t = np.linspace(0, 1, 34)
        a = 2 * pi * (1.35 * t + k / (2 * n)) + .55 * _putar_segel(T)
        R = 13.5 - 4.0 * t + 1.2 * np.sin(6 * t + 3 * T + k)
        q = PS + np.stack((R * np.sin(a), 1 + 33 * t, R * np.cos(a)), 1)
        for j in range(33):
            if t[j + 1] > u:
                break
            w = .55 * (1 - .5 * t[j])
            if np.linalg.norm(q[j] - m.eye) < 9:
                continue
            m.rod(q[j], q[j + 1], w, PIJAR if k % 2 == 0 else CAT, 7 if k % 2 == 0 else NAVY, 8)
            if k % 2:
                m.rod(q[j], q[j + 1], w * 1.35, 3, 0, 8)


def beri_(m, T):
    """Ren memberikan apinya pada cahaya, Kaito memberikan esnya pada kegelapan."""
    langit_abu(m, T, LN + V(0, 6, -16), .10 + .10 * ease(68.6, 69.4, T))
    takhta(m, T, 1.2)
    p = _lin_segel(m, T, None, ease(68.35, 68.7, T))
    a, b = ease(68.75, 69.15, T), ease(70.35, 70.75, T)
    q = _dua_di_samping(m, T, 1.0, max(.001, ease(68.6, 68.9, T)))
    r = RS * (1 - np.exp(-3.2 * max(0, T - 68.38)))
    _segel(m, T, r)
    raja4(m, T, RJ5, _terjebak()(T), dict(buka=.4 + .4 * sin(5 * T) ** 2, mata=1.4, tunduk=.25, kibar=.45))
    _sungai(m, T, q[0], PS + V(11, .5, 4), a, 0, 0, 6)
    _sungai(m, T, q[1], PS + V(-11, .5, 4), b, 4, 2, 6)
    for k, (t0, w, d) in enumerate(((68.95, 0, 1), (70.55, 4, -1))):           # api menyala di separuh putih, es tumbuh di separuh hitam
        for j in range(16):
            u = ease(t0 + .06 * j, t0 + .06 * j + .35, T)
            if u < .03:
                continue
            e = d * (.35 + 2.5 * j / 15)
            c = PS + (RS - 2.2) * V(sin(e + pi * .0), 0, cos(e))
            nyala(m, c + V(0, .5, 0), 3.6 * u, T, j, warna=0) if w == 0 else kristal(m, c, unit(up + .25 * V(sin(e), 0, cos(e))), 4.4 * u, .60, 0, .08)
    udara_abu(m, T, DM + V(0, 4, -10), 16)


def putar4_(m, T):
    """Dan lingkaran itu mulai berputar."""
    langit_abu(m, T, PS + V(0, 8, 0), .14 + .22 * ease(72.6, 74.6, T))
    takhta(m, T, 1.2)
    _segel(m, T, RS, 1.0 if T > 74.35 else 0)
    _lin_segel(m, T, dict(buka=.4), 1.0)
    q = _dua_di_samping(m, T, 1.0, 1.0)
    _sungai(m, T, q[0], PS + V(11, .5, 4), 1, 0, 0, 6)
    _sungai(m, T, q[1], PS + V(-11, .5, 4), 1, 4, 2, 6)
    v = _terjebak()(T)
    raja4(m, T, RJ5 - V(0, 1.5 * ease(74.4, 75.6, T), 0), v, dict(buka=.6 + .4 * sin(6 * T) ** 2, mata=1.5, tunduk=.10 - .25 * ease(73.6, 74.4, T), toleh=.3 * sin(3 * T), kibar=.55))
    _pita(m, T, ease(72.7, 74.5, T))
    s = _putar_segel(T)
    for j in range(20):                                                        # api dan es ikut berputar di tepi lingkaran
        e = 2 * pi * j / 20 - s
        c = PS + (RS - 1.8) * V(sin(e), 0, cos(e))
        nyala(m, c + V(0, .4, 0), 3.6, T, j, warna=0) if j < 10 else kristal(m, c, unit(up + .4 * V(cos(e), 0, -sin(e))), 4.4, .60, 0, .08)
    t = T - 74.35
    if t > 0:
        for j in range(3):
            gelombang(m, PS, 2 + (34 + 12 * j) * t, 4 - j, .06 + .9 * t, (7, 1, 7)[j])
    _tersedot(m, T, 50, 1)
    udara_abu(m, T, DM + V(0, 4, -10), 16)


def _tersedot(m, T, n=60, benih=1):
    """Batu, abu, dan bara berpilin masuk ke lingkaran."""
    if T < 73.6:
        return
    r = np.random.default_rng(benih).random((4, n))
    k = ease(73.6, 75.0, T)
    for j in range(n):
        t = (.55 * T * (.7 + .5 * r[0, j]) + r[1, j]) % 1
        R = lerp(42, 2.0, t ** .8)
        a = 2 * pi * r[2, j] + 5.0 * t ** 1.6 + .3 * T
        p = PS + V(R * sin(a), 1.0 + 9 * r[3, j] * sin(pi * t) * k, R * cos(a))
        if np.linalg.norm(p - m.eye) < 4:
            continue
        s = (.35 + .8 * r[3, j]) * min(1, 6 * t) * (1 - .6 * t) * k
        if j % 3 == 0:
            bara(m, p[None], .35 * s, (0, 7, 1)[j % 9 // 3])
        else:
            kotak(m, p, V(s, .8 * s, 1.1 * s), CAT, (ARANG, NAVY, BESI)[j % 3], rot(5 * t + j) @ tilt(4 * t), .05)


def _latar_sedot(m, T, cahaya=.2):
    langit_abu(m, T, PS + V(0, 8, 0), cahaya)
    _segel(m, T, RS, 1.0)
    _pita(m, T, 1 - ease(78.45, 78.85, T))
    _tersedot(m, T, 60, 1)


SED0, SED1, SED2 = 75.70, 77.30, 78.55
LAMBAT.update(sedot3_=((78.3, 1), (78.72, 1), (78.84, .34), (79.30, .34), (79.42, 1), (79.9, 1)))


def _pilin(T, t0, awal, lama=1.25, putaran=1.6, y=5.0):
    """Jalur sebuah benda yang tersedot berpilin ke pusat lingkaran: letak dan kemajuan 0..1."""
    u = float(np.clip((T - t0) / lama, 0, 1))
    d = np.asarray(awal, float) - PS
    R0, a0 = np.hypot(d[0], d[2]), np.arctan2(d[0], d[2])
    R = R0 * (1 - u ** 1.6)
    a = a0 + 2 * pi * putaran * u ** 1.7
    return PS + V(R * sin(a), d[1] * (1 - u) ** .8 + y * sin(pi * u) - 14 * u ** 6, R * cos(a)), u


def sedot1_(m, T):
    """Ia mengambil pedangnya."""
    _latar_sedot(m, T)
    takhta(m, T, 1.2)
    v = _terjebak()(T)
    o = RJ5 - V(0, 1.5 + 1.2 * ease(75.5, 77, T), 0)
    lepas = T > SED0
    if lepas:
        v[15:18] += np.array([.10, .25, .55]) * denyut(SED0, 76.9, T)          # tangannya meraih pedang yang lepas
    R = raja4(m, T, o, v, dict(buka=.6 + .4 * sin(6 * T) ** 2, mata=1.5, tunduk=-.05, toleh=.45 * ease(SED0, 76.0, T), kibar=.55), 0.0 if lepas else 1.0)
    if lepas:
        global _P_LEPAS
        if "_P_LEPAS" not in globals():
            b = _tulang(_terjebak()(SED0), RJ5 - V(0, 1.6, 0))
            _P_LEPAS = (b["kanan"][0], b["bilah"])
        g, D = _P_LEPAS
        c, u = _pilin(T, SED0, g + 12 * D, 1.25, 1.35, 9.0)
        E = unit(lerp(D, V(sin(11 * u), -.25 - 1.2 * u, cos(11 * u)), ease(0, .35, u)))
        s = 10 * (1 - .55 * u ** 2)
        n0 = len(m.v)
        pedang_raja(m, V(0, 0, 0), unit(E), T, api=1.2)
        for i in range(n0, len(m.v)):
            z = m.v[i] = np.array(m.v[i], "f4")
            z[:, :3] = s * (z[:, :3] - 1.2 * E) + c
        t = T - SED0
        percik(m, g, t, 60, 16, 4, 0, .8, .2, 6)
        percik(m, g, t, 50, 14, 5, 7, .8, .2, 6)


def _keping_takhta(m, T):
    """Takhta terkelupas menjadi bongkahan yang berpilin masuk."""
    c0 = DM + TAKHTA
    k = [(c0 + V(0, 1.1 + 2.2 * j, 1.8 * (6 - j) - 6), (46 - 4.6 * j, 2.2, 34 - 3.6 * j), ARANG if j % 2 else HITAM_, SED1 + .10 * (6 - j)) for j in range(7)]
    k += [(c0 + V(0, 24.4, -13.2), (17, 24, 2.4), HITAM_, SED1 - .10), (c0 + V(-8.6, 19, -7), (2.8, 7.2, 12), HITAM_, SED1 - .02), (c0 + V(8.6, 19, -7), (2.8, 7.2, 12), HITAM_, SED1 + .02), (c0 + V(0, 18.6, -9.4), (10.5, 7.0, 7.0), HITAM_, SED1 - .06)]
    for j, (c, u, w, t0) in enumerate(k):
        p, s = _pilin(T, t0, c, 1.35, .75, 10 + 3 * (j % 3))
        if s >= 1:
            continue
        q = 1 - .72 * s ** 1.3
        kotak(m, p, np.array(u) * q, CAT, w, rot(3.2 * s * (1 if j % 2 else -1)) @ tilt(2.6 * s * (1 + .2 * j)), .18 * q)
    for d in (-1, 1):
        for j in range(4):
            a = c0 + V((3.0 + 2.6 * j) * d, 35.4 - 3.2 * j, -13.2)
            p, s = _pilin(T, SED1 - .12 + .03 * j, a, 1.2, .9, 12)
            if s < 1:
                tanduk(m, p, rot(4 * s) @ tilt(3 * s) @ unit(V(.30 * d + .10 * j * d, 1, 0)), V(.12 * d, 0, 0), (13 - 1.6 * j) * (1 - .7 * s), 1.3 * (1 - .7 * s), BATA if j % 2 else ARANG, 7, 9, .16)


def sedot2_(m, T):
    """Takhtanya."""
    _latar_sedot(m, T)
    _keping_takhta(m, T)
    if T < SED1 + .3:
        api_takhta(m, T, DM, 1.2 * (1 - ease(SED1 - .1, SED1 + .3, T)))
    v = _terjebak()(T)
    raja4(m, T, RJ5 - V(0, 2.7 + 6 * ease(76.9, 78.5, T), 0), v, dict(buka=.6 + .4 * sin(6 * T) ** 2, mata=1.5, tunduk=-.10, toleh=-.3 * sin(2 * T), kibar=.6), 0.0)


@lru_cache(None)
def _jerit():
    a = P4((0, 1.05, .05), .10, .05, .10, (-14, 26, 10), (14, 30, 8), (0, 1, 0))
    b = P4((0, 1.10, -.05), -.35, -.05, -.10, (-16, 38, 6), (13, 40, 12), (0, 1, 0))
    c = P4((0, 1.05, .10), -.20, .10, .25, (-13, 42, 4), (6, 46, 16), (0, 1, 0))
    return P4k([(78.0, a), (78.40, a), (78.75, b), (79.2, c), (80.2, c)], 3.0, .5)


def sedot3_(m, T):
    """Dan jeritannya."""
    _latar_sedot(m, T, .22 + .8 * ease(79.35, 79.62, T))
    u = ease(78.4, 79.62, T)
    y = 9 + 33 * u ** 1.5
    v = _jerit()(T)
    v[4] += .06 * sin(21 * T)
    R = raja4(m, T, RJ5 - V(0, y, 0), v, dict(buka=1.0, mata=1.6, tunduk=-.45, toleh=.12 * sin(17 * T), genggam=.05, kibar=.9), 0.0)
    for j in range(4):                                                         # gelombang jeritan
        t = (2.6 * T + j / 4) % 1
        c = R["kepala"] + 4 * R["depan"]
        if c[1] > 1:
            cincin(m, c + 9 * t * R["depan"], 1.5 + 9 * t, .16 * (1 - t), np.column_stack((unit(np.cross(up, R["depan"])), np.cross(R["depan"], unit(np.cross(up, R["depan"]))), R["depan"])), 0)
    for d in (0, 1):
        t = (T * 1.7 + .5 * d) % 1
        gelombang(m, PS + V(0, .4, 0), RS * (1 - t) + 2, 3.0 * (1 - t) + .4, .25 + .5 * t, (7, 1)[d])


# ############################################################ batu, panji, dan air mata
def langit_fajar(m, T, pusat, cahaya=.02):
    suasana(m, T, pusat, cahaya, 0)
    kubah(m, 8)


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
        from tokoh import normals
        N = normals(q)
        if (N[4] * (q[4] - V(0, 3, 0))).sum() < 0:
            q, N = q[:, ::-1], normals(q[:, ::-1])
        m.add(q, CAT, BESI, N)
        m.add(q + .07 * N, 3, n=N)
        bola(m, V(0, 5.6, 0), V(1.05, .55, .75), CAT, garis=.05, v=BESI, n=17, b=9)
    return Cetakan(g)


BT = PS - V(0, .12, 0)


def batu_segel(m, T, nyala_=.5):
    """Batu penjara raja iblis, berukir yin-yang."""
    _batu_cetak().taruh(m, BT[None], np.array([0.0]), 1.0)
    taiji(m, BT + V(0, 3.1, 1.74), V(0, .10, 1), 1.25, 1, 0)
    cincin(m, BT + V(0, 3.1, 1.80), 1.36, .05, tilt(pi / 2 - .10), 0)
    if nyala_ > .05:
        for j in range(8):
            a = 2 * pi * j / 8 + .4 * T
            m.ball(BT + V(1.62 * sin(a), 3.1 + 1.62 * cos(a), 1.75), .05 * nyala_, PIJAR, 7, n=7, m=5)
    taiji(m, BT + V(0, .05, 0), up, 6.0, 1, 0)


def batu4_(m, T):
    """Lalu hanya tersisa sebuah batu dengan lingkaran di atasnya, dan kesunyian."""
    k = 1 - ease(79.62, 80.15, T)
    langit_fajar(m, T, BT + V(0, 4, 3), .02 + 1.4 * k)
    batu_segel(m, T, .5 + 1.5 * k)
    for i, (g, d) in enumerate((("ren", 1), ("lin", 0), ("kaito", -1))):
        o = LN + V(1.55 * d - 1.3, 0, .2 * abs(d))
        v = lerp(SIKAP["tegak"], _ubah("tegak", pinggul=(0, .97, 0), condong=(.12, 0)), .5)
        sosok(m, T, g, o, pi, napas(v, T, 1.1, i), .96 if d == 0 else 1.0, 0, 0, 0, dict(marah=.0, sedih=.35, mata=1.0, tali=0) if d else dict(marah=0, sedih=.3), (.1, -.1, -.3))
    abu_turun(m, T, LN + V(0, 0, -8), 12, 90)
    if k > 0:
        gelombang(m, BT, 3 + 60 * (1 - k), 2.6, .2 + .7 * (1 - k), 7)


PJ4 = DM + V(0, 0, 6.0)                                                        # tempat panji ditancapkan
D_PANJI = unit(V(.02, 1, .01))


def _panji_tegak(m, T, kibar=.75, tancap=0.0):
    a = PJ4 + V(0, 1.45 - .55 * tancap, 0)
    panji_satu(m, a, D_PANJI, T, kibar)
    if tancap > .5:
        for i in range(7):                                                     # batu-batu kecil penahan tiang
            e = 2 * pi * i / 7
            bola(m, PJ4 + V(.30 * sin(e), .06, .30 * cos(e)), V(.17, .13, .15), CAT, rot(i), .018, BESI, 9, 7)
    return a


TANCAP = 84.28


def panji4_(m, T):
    """Ren menancapkan panji di tempat kedua klan gugur."""
    langit_fajar(m, T, PJ4 + V(0, 3, 0), .02 + .12 * max(0, 1 - 4 * abs(T - TANCAP)))
    k = ease(TANCAP - .26, TANCAP, T)
    n = ease(83.55, 83.95, T) * (1 - k)
    a = PJ4 + V(0, 1.45 + .75 * n - .55 * k, 0)
    panji_satu(m, a, D_PANJI, T, .55 + .25 * k)
    if k > .5:
        for i in range(7):
            e = 2 * pi * i / 7
            bola(m, PJ4 + V(.30 * sin(e), .06, .30 * cos(e)), V(.17, .13, .15), CAT, rot(i), .018, BESI, 9, 7)
    o = PJ4 + V(0, 0, -.72)
    v = lerp(SIKAP["tegak"], _ubah("tegak", pinggul=(0, .78, .06), condong=(.24, 0)), k * (1 - .7 * ease(84.9, 85.6, T)))
    v = tangan_ke(v, o, 0, 1.0, a + V(0, .10 + .25, 0), False)
    v = tangan_ke(v, o, 0, 1.0, a + V(0, .55 + .25, 0), True)
    sosok(m, T, "ren", o, 0, napas(v, T, .3), 1.0, 0, 0, 0, dict(marah=.1, sedih=.8, mata=.8, tali=0, tunduk=.10 - .35 * ease(84.9, 85.6, T)), (.2, -.1, -.5))
    for g, x, z, w in (("kaito", -2.3, -1.3, .55), ("lin", 2.2, -1.5, -.5)):
        sosok(m, T, g, PJ4 + V(x, 0, z), w, napas(SIKAP["tegak"], T, .8, x), .96 if g == "lin" else 1.0, 0, 0, 0, dict(sedih=.7, marah=0, mata=.85, tali=0, tunduk=.15) if g != "lin" else dict(sedih=.6, marah=0, tunduk=.15), (.2, -.1, -.5))
    t = T - TANCAP
    if t > 0:
        debu(m, PJ4, t, 1.1, 9, .8, .45)
        gelombang(m, PJ4 + V(0, .05, 0), .3 + 14 * t, .5, .10 + 1.1 * t, 7)
    abu_turun(m, T, PJ4, 10, 90)


def tali4_(m, T):
    """Kaito mengikatkan sisa tali merah pada tiangnya."""
    langit_fajar(m, T, PJ4 + V(0, 2, 0), .03)
    a = _panji_tegak(m, T, .7, 1.0)
    k = ease(86.7, 88.5, T)
    c = PJ4 + V(0, 1.80, 0)
    o = PJ4 + V(-.42, 0, -.74)
    p = c + V(-.16 - .10 * sin(2 * pi * 1.1 * T) * (1 - k), .02, -.10)
    q = c + V(.16 + .12 * sin(2 * pi * 1.1 * T + 1) * (1 - k), .0 - .10 * k, -.10)
    v = _ubah("tegak", condong=(.10, 0))
    v = tangan_ke(v, o, .30, 1.0, q, True)
    v = tangan_ke(v, o, .30, 1.0, p, False)
    sosok(m, T, "kaito", o, .30, v, 1.0, 0, 0, 0, dict(marah=0, sedih=.95, mata=.62, tali=0, tunduk=.22), (.2, -.1, -.5))
    n = 60
    t = np.linspace(0, max(.05, k), n)
    e = 2 * pi * 3.2 * t
    z = c + np.stack((.105 * np.sin(e), .13 * (t - .5), .105 * np.cos(e)), 1)
    for x, y in zip(z, z[1:]):
        m.rod(x, y, .036, CAT, MERAH, 7)
        m.rod(x, y, .050, 3, 0, 7)
    ujung = z[-1]
    for d, L in ((-1, .62), (1, .50)):                                         # dua ujung yang putus melambai
        x = c + V(.06 * d, -.05, .11) if k > .95 else (z[0] if d < 0 else ujung)
        tuju = V(.30 * d + .25, -.75 + .10 * sin(3 * T + d), .30) if k > .95 else unit((p if d < 0 else q) - x + 1e-6)
        for j in range(6):
            y = x + L / 6 * unit(tuju + .35 * V(sin(4 * T - j), .3 * cos(3 * T - j), 0) * (k > .95))
            m.rod(x, y, .034 - .002 * j, CAT, MERAH, 7)
            m.rod(x, y, .048 - .002 * j, 3, 0, 7)
            x = y
    if k > .95:
        for d in (-1, 1):                                                      # simpul
            m.ball(c + V(.05 * d, -.03, .125), .062, CAT, MERAH, n=11, m=8)
        m.ball(c + V(0, -.03, .145), .050, CAT, MERAH, n=11, m=8)
    abu_turun(m, T, PJ4, 6, 50)


def _tiga_menangis(m, T, rangkul=1.0, dongak=0.0):
    """Di kaki panji: Ren dan Kaito berlutut saling merangkul, Lin memeluk keduanya dari belakang."""
    for i, (g, d) in enumerate((("ren", -1), ("kaito", 1))):
        o = PJ4 + V(.62 * d, 0, 1.15)
        yaw = -.42 * d
        v = SIKAP["lutut" if i == 0 else "limbung2"].copy()
        v[3] = .30 + .05 * abs(sin(4.2 * T + i))                               # bahu terguncang tangis
        v[1] += .020 * abs(sin(4.2 * T + i))
        teman = PJ4 + V(-.62 * d, 1.30, 1.00)
        v = tangan_ke(v, o, yaw, 1.0, lerp(o + V(0, .9, .5), teman + V(.12 * d, .10, -.12), rangkul), d < 0)
        v = tangan_ke(v, o, yaw, 1.0, o + rot(yaw) @ V(.30 * d, .80 + .55 * (i == 0), .42), d > 0)
        sosok(m, T, g, o, yaw, v, 1.0, 0, 0, 0, dict(marah=0, sedih=1.0, mata=.16, buka=.25 + .15 * sin(4.2 * T + i), tali=0, tunduk=.28, toleh=-.10 * d), (.2, -.2, -.4))
        air_mata(m, T, o + V(0, 1.72, .28), yaw, 0, i)
    o = PJ4 + V(2.02, 0, 1.20)                                                 # Lin berlutut di sisi Kaito, memeluk pundaknya
    yaw = -.95
    v = SIKAP["lutut"].copy()
    v[3], v[4] = .30 + .04 * abs(sin(4.2 * T + 2)), .10
    v = tangan_ke(v, o, yaw, .96, PJ4 + V(.98, 1.52, 1.38), True)
    v = tangan_ke(v, o, yaw, .96, PJ4 + V(1.05, 1.10, 1.52), False)
    sosok(m, T, "lin", o, yaw, v, .96, 0, 0, 0, dict(marah=0, sedih=1.0, mata=.16, buka=.18 + .10 * sin(4.2 * T + 2), tunduk=.22), (.2, -.2, -.4))
    air_mata(m, T, o + V(-.22, 1.66, .16), yaw, 0, 2)


def _tali_simpul(m, T):
    c = PJ4 + V(0, 1.80, 0)
    for j in range(4):
        cincin(m, c + V(0, .045 * (j - 1.5), 0), .105, .036, tilt(pi / 2), 0) if False else m.rod(c + V(0, .045 * (j - 2), 0), c + V(0, .045 * (j - 1), 0), .14, CAT, MERAH, 9)
    for d in (-1, 1):
        x = c + V(.06 * d, -.05, .12)
        for j in range(6):
            y = x + .10 * unit(V(.30 * d + .25, -.75, .30) + .35 * V(sin(4 * T - j), .3 * cos(3 * T - j), 0))
            m.rod(x, y, .034, CAT, MERAH, 7)
            x = y


def tangis4_(m, T):
    """Untuk pertama kali sejak perang dimulai, mereka membiarkan diri menangis."""
    langit_fajar(m, T, PJ4 + V(0, 2, 1), .02)
    _panji_tegak(m, T, .7, 1.0)
    _tali_simpul(m, T)
    _tiga_menangis(m, T, ease(89.3, 90.0, T))
    abu_turun(m, T, PJ4, 9, 90)


JATUH_ARAH = unit(V(-.35, -.42, -1.0))


def _tujuh_jatuh(m, T, c, t0, laju, R=1.0, ekor=1.0, sebar=1.0):
    """Tujuh pecahan melesat dengan ekor warnanya masing-masing."""
    for j in range(7):
        a = 2 * pi * j / 7
        d = unit(JATUH_ARAH + .10 * sebar * V(cos(a), sin(a), .3 * sin(2 * a)))
        p = c + 6 * R * sebar * V(cos(a), .7 * sin(a), .4 * sin(3 * a)) + d * laju * (T - t0 - .06 * j)
        if np.linalg.norm(p - m.eye) < 3 * R:
            continue
        _meteor(m, T, p, d, SINAR[j], R, ekor, j)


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


def atas_(m, T):
    """Maka tidak seorang pun menengadah."""
    langit_fajar(m, T, PJ4 + V(0, 2, 1), .02)
    _panji_tegak(m, T, .7, 1.0)
    _tali_simpul(m, T)
    _tiga_menangis(m, T, 1.0)
    _tujuh_jatuh(m, T, PJ4 + V(16, 152, -62), 93.6, 30, 1.7, 1.6)
    abu_turun(m, T, PJ4, 9, 70)


# ############################################################ mahkota yang pecah
PECAH4 = 96.72
LAMBAT.update(mahkota_=((94.7, 1), (96.55, 1), (96.68, .24), (97.45, .24), (97.60, 1), (99.1, 1)))
_DURI = [(a, L) for a, L in ((-1.05, 1.10), (-.62, .82), (-.30, .66), (0, 1.0), (.30, .66), (.62, .82), (1.05, 1.10))]


@lru_cache(None)
def _tenggelam():
    a = P4((0, 1.05, .05), .20, .06, .05, (-13, 30, 12), (13, 33, 10), (0, 1, 0))
    b = P4((0, 1.05, .05), .30, -.06, -.05, (-14, 38, 10), (12, 36, 14), (0, 1, 0))
    c = P4((0, 1.05, -.05), -.10, .04, .05, (-12, 44, 6), (12, 45, 8), (0, 1, 0))
    return P4k([(94.6, a), (95.0, a), (95.8, b), (96.5, b), (97.2, c), (99.2, c)], 2.4, .5)


def mahkota_(m, T):
    """Tidak seorang pun melihat mahkota sang raja pecah sebelum segelnya menutup."""
    t = T - PECAH4
    s = T - 94.9 + 78.0                                                        # lingkaran berputar seperti saat disegel
    langit_abu(m, s, PS + V(0, 10, 0), .20 + .9 * max(0, 1 - 5 * abs(t)) + .6 * ease(98.3, 98.7, T))
    tutup = ease(97.3, 98.5, T)
    _segel(m, s, RS * (1 - .93 * tutup), 1.0)
    _tersedot(m, s, 50, 1)
    y = 21.5 + 5.0 * ease(95.0, 96.7, T) + 26 * ease(96.9, 98.2, T) ** 1.4
    v = _tenggelam()(T)
    v[4] += .03 * sin(19 * T)
    R = None
    if T < 98.25:
        R = raja4(m, s, RJ5 - V(0, y, 0), v, dict(buka=.9, mata=1.5, tunduk=.30 - .35 * ease(96.6, 96.8, T), toleh=.10 * sin(13 * T), genggam=.05, kibar=.9, api=.55, mahkota=float(t < 0)), 0.0)
    global _C_PECAH
    if "_C_PECAH" not in globals():
        from engine.core import Mesh
        z = Mesh()
        z.eye = m.eye
        r = raja_(z, PECAH4, RJ5 - V(0, 21.5 + 5.0 * ease(95.0, 96.7, PECAH4), 0), 0, _tenggelam()(PECAH4), 0, dict(tunduk=.12), BR)
        _C_PECAH = (r["kepala"], r["H"])
    c, H = _C_PECAH if R is None or t > 0 else (R["kepala"], R["H"])
    if t < 0:                                                                  # retakan menyala merambat di mahkota
        k = ease(95.35, 96.65, T)
        for j, (a, L) in enumerate(_DURI):
            for i in range(int(6 * k + .5)):
                u = i / 6
                e = BR * (H @ V(.42 * sin(a) * (1 + .1 * u), .40 + L * .85 * u, .30 * cos(a) + .06))
                f = BR * (H @ V(.42 * sin(a) * (1 + .1 * u) + .05 * (-1) ** i, .40 + L * .85 * (u + .15), .30 * cos(a) + .07))
                m.rod(c + e, c + f, .20 * k, PIJAR, (7, SINAR[j])[i % 2], 6)
        if k > .1:
            for j in range(5):
                q = (T * 3 + j / 5) % 1
                percik(m, c + BR * (H @ V(.40 * sin(2 * j), .9, .3)), .4 * q, 10, 9, j, SINAR[j], .4, .12, 6)
    else:
        for w in (7, 0, 1):
            percik(m, c + BR * (H @ V(0, .9, .2)), t, 110, 26, 60 + w, w, 1.3, .24, 5)
        for j in range(2):
            gelombang(m, c + V(0, 5 + 3 * j, 0), 1 + (36 + 14 * j) * t, 2.6, .08 + 1.1 * t, (7, 1)[j])
        if t < .06:
            kilau(m, c + BR * (H @ V(0, .9, .3)) + 3 * unit(m.eye - c), 6 * (1 - t / .06), m.eye, .3)
        for j, (a, L) in enumerate(_DURI):                                     # tujuh pecahan terlempar ke atas
            p0 = c + BR * (H @ V(.42 * sin(a), .40 + .45 * L, .30 * cos(a)))
            d = unit(V(1.15 * sin(a), 1.25 + .25 * cos(3 * a), .55 * cos(a)))
            p = p0 + d * (15 * (1 - np.exp(-2.6 * t)) + 7 * t + 26 * max(0, t - .55) ** 2)
            if np.linalg.norm(p - m.eye) < 4:
                continue
            _pecahan_besar(m, T, p, rot(3 * t + j) @ roll(2.4 * t * (-1) ** j) @ tilt(2 * t), j, 1.5)
            for i in range(6):
                q = p - d * (1.4 + 1.3 * i)
                if t > .12 and (q - p0) @ d > 0:
                    m.rod(q, q - 1.3 * d, .42 * (1 - i / 6), PIJAR, SINAR[j], 6)
    udara_abu(m, s, PS + V(0, 4, 0), 18)


def _pecahan_besar(m, T, p, Q, j, s=1.0):
    """Sebuah pecahan mahkota: duri hitam patah dengan inti berwarna."""
    a = Q @ V(0, 1, 0)
    tanduk(m, p - .9 * s * a, a, Q @ V(.25 * (-1) ** j, 0, 0), 2.3 * s, .52 * s, PLUM, 7, 6, .07 * s)
    for d in (-1, 1):
        tanduk(m, p - .8 * s * a + .26 * s * d * (Q @ V(1, 0, 0)), unit(a + .7 * d * (Q @ V(1, 0, 0))), V(0, 0, 0), 1.0 * s, .28 * s, PLUM, 5, 5, .05 * s)
    for e in (0, 1, 2):
        w = Q @ V(sin(2.1 * e), 0, cos(2.1 * e))
        m.rod(p - .8 * s * a + .42 * s * w, p + .9 * s * a + .12 * s * w, .13 * s, PIJAR, SINAR[j], 7)
    m.ball(p - .55 * s * a, .50 * s * (1 + .12 * sin(6 * T + j)), PIJAR, SINAR[j], n=13, m=9)
    m.ball(p - .55 * s * a + .16 * s * unit(m.eye - p), .34 * s, PIJAR, 7, n=9, m=7)


TJ = V(0, 300.0, -1000.0)                                                      # langit tinggi di atas wilayah monster


def tujuh_(m, T):
    """Tujuh pecahan."""
    langit_monster(m, T, TJ, .10)
    u = ease(98.95, 100.4, T)
    for j in range(7):
        a = 2 * pi * j / 7 + .9 * (T - 98.95)
        p = TJ + (2.0 + 3.0 * u) * V(sin(a), cos(a), .35 * sin(2 * a))
        _pecahan_besar(m, T, p, rot(1.4 * T + j) @ tilt(.9 * T + 2 * j), j, .62)
        for i in range(5):
            bara(m, (p + .9 * V(sin(4 * T + 2 * i), cos(3 * T + 3 * i), sin(5 * i)))[None], .07, SINAR[j])
    m.ball(TJ, .5 + .1 * sin(5 * T), PIJAR, 7, n=13, m=9)
    for j in range(16):
        a = 2 * pi * j / 16
        t = (1.2 * T + .37 * j) % 1
        m.rod(TJ + (1 + 6 * t) * V(sin(a), cos(a), 0), TJ + (1.6 + 6.6 * t) * V(sin(a), cos(a), 0), .03, PIJAR, 7, 4)


def _sasar(j):
    return MN + V(KAWAH[j][0], 0, KAWAH[j][1])


HANTAM = [103.30 + .20 * j for j in range(7)]
_DATANG = unit(V(-.42, -.80, .42))


def _tujuh_datang(m, T, R=1.0):
    for j in range(7):
        d = unit(_DATANG + .12 * V(sin(2 * j), 0, cos(3 * j)))
        t = HANTAM[j] - T
        if t > 0:
            p = _sasar(j) - d * 62 * t
            if np.linalg.norm(p - m.eye) > 5:
                _meteor(m, T, p, d, SINAR[j], R, 1.7, j)
        else:
            t = -t
            c = _sasar(j)
            if t < 1.6:
                gelombang(m, c, .8 + 15 * t, 2.2, .06 + .95 * t, SINAR[j] % 5)
                percik(m, c + V(0, .5, 0), t, 60, 14, 30 + j, SINAR[j], 1.1, .16, 10)
                debu_besar(m, T, c, t, 5.0, 8, 1, 1.3, 14 + j)
            if t < .5:                                                         # tiang cahaya saat menghantam
                m.rod(c, c + V(0, 46 * (1 - .4 * t), 0), 1.0 * (1 - t / .5) + .02, PIJAR, SINAR[j], 9)
                m.rod(c, c + V(0, 46 * (1 - .4 * t), 0), .5 * (1 - t / .5) + .01, PIJAR, 7, 9)


def _kawah(m, T, j, u=1.0):
    """Bekas hantaman yang menyala."""
    c = _sasar(j)
    r = np.random.default_rng(j).random((3, 15))
    for i in range(15):
        a = 2 * pi * i / 15 + r[0, i] * .3
        tanduk(m, c + V(1.9 * sin(a), -.25, 1.9 * cos(a)), unit(V(.75 * sin(a), .8, .75 * cos(a))), V(0, 0, 0), (.6 + .8 * r[1, i]) * u, .34, (PLUM, NAVY)[i % 2], 4, 5, .04)
    retak(m, c + V(0, .04, 0), 4.6 * u, .9, j) if False else None
    for i in range(9):
        a = 2 * pi * i / 9 + .2 * j
        q = c + V(0, .06, 0)
        for k in range(4):
            w = q + .95 * u * V(sin(a + .5 * sin(3 * k + i)), 0, cos(a + .5 * sin(3 * k + i)))
            m.rod(q, w, .07 * (1 - k / 5), PIJAR, SINAR[j], 5)
            q = w
    bara_api(m, T, c, 1.8, 14, 5.0, .5, 5 + j, SINAR[j] % 5, .07)


def jatuh4_(m, T):
    """Tujuh bayangan jatuh menuju dunia mereka sendiri."""
    langit_monster(m, T, MN + V(0, 30, 0), .03)
    bulan_dua(m, T)
    _tujuh_datang(m, T, 2.0)
    kunang(m, T, MN + V(0, 0, 10))


def kunang(m, T, c, r=22, n=60, benih=2):
    q = np.random.default_rng(benih).random((4, n))
    p = c + np.stack((r * (2 * q[0] - 1) + np.sin(.9 * T + 9 * q[3]), .4 + 5 * q[1] + .5 * np.sin(1.3 * T + 7 * q[2]), r * (2 * q[2] - 1) + np.cos(.8 * T + 5 * q[0])), 1)
    ok = np.linalg.norm(p - m.eye, axis=1) > 1.5
    bara(m, p[ok], (.045 * (.5 + .5 * np.sin(3 * T + 20 * q[3])) + .015)[ok], 5)


_MONS = [(x, z, h, w) for x, z, h, w in ((-40, -19, 2.2, 3), (-27, -18, 4.6, 0), (-17, -20, 1.6, 5), (-6, -18, 3.4, 2), (5, -21, 5.6, 3), (15, -18, 2.0, 0), (26, -20, 4.0, 5), (37, -18, 2.6, 2), (-34, -27, 7.0, 5), (-12, -30, 8.0, 0), (12, -30, 7.2, 3), (31, -29, 8.6, 2))]


def mata_monster(m, T, u, takut=0.0):
    """Pasang-pasang mata terbuka di dalam gelap di antara jamur."""
    for j, (x, z, h, w) in enumerate(_MONS):
        k = ease(.07 * j, .07 * j + .22, u)
        if k < .03:
            continue
        kedip = 1 if (T + .7 * j) % 2.3 > .12 else .1
        c = MN + V(x + .3 * sin(.7 * T + j), h - .5 * takut * (1 + sin(9 * T + j)) * .2, z)
        s = .26 + .075 * h
        e = unit((m.eye - c) * V(1, .3, 1))
        t = unit(np.cross(up, e))
        for d in ((-1, 1) if j % 4 else (-1, 0, 1)):
            q = c + t * d * s * 1.7 + (V(0, s * .9, 0) if d == 0 else 0)
            bola(m, q, V(s, s * .72 * k * kedip, .3 * s), PIJAR, np.column_stack((t, np.cross(e, t), e)), 0, w, 13, 9)
            bola(m, q + .28 * s * e, V(.16 * s, s * .62 * k * kedip, .1 * s), HITAM, np.column_stack((t, np.cross(e, t), e)), 0, 0, 9, 7)


def tanah_(m, T):
    """Ke negeri tempat para monster hidup."""
    langit_monster(m, T, MN + V(0, 6, 0), .05)
    bulan_dua(m, T)
    _tujuh_datang(m, T, 1.3)
    for j in range(7):
        u = ease(HANTAM[j], HANTAM[j] + .2, T)
        if u > .05:
            _kawah(m, T, j, u)
    mata_monster(m, T, ease(104.4, 106.2, T), 1)
    kunang(m, T, MN + V(0, 0, 10))


SEBUT = (106.48, 107.82, 108.75, 109.78, 110.82, 111.70, 112.60)               # detik tiap nama disebut


def _pose_dosa(j):
    """(bangkit dari kawah, pose khas saat namanya disebut)."""
    bungkuk = _ubah("lutut", pinggul=(0, .55, 0), condong=(.75, 0), kiri=(-.45, .30, .55), kanan=(.45, .30, .55))
    khas = (
        _ubah("tegak", condong=(-.10, 0), kiri=(-.62, 1.10, -.10), kanan=(.62, 1.75, .55)),                     # Pride: dada membusung, tangan terulur
        _ubah("siaga", pinggul=(0, .92, .05), condong=(.16, 0), kiri=(-1.15, 1.35, .55), kanan=(1.15, 1.35, .55)),  # Wrath: dua tinju menyala
        _ubah("tegak", condong=(.10, 0), kiri=(-.42, 1.45, .85), kanan=(.42, 1.45, .85)),                       # Greed: kedua tangan meraup
        _ubah("tegak", condong=(.22, .10), puntir=.35, kiri=(-.30, 1.95, .60), kanan=(.55, .80, .40)),          # Envy: jari di pipi
        _ubah("tegak", pinggul=(.05, 1.0, 0), condong=(-.04, .08), puntir=-.25, kiri=(-.45, .95, .30), kanan=(.50, 1.80, .62)),  # Lust: tangan terulur anggun
        _ubah("tegak", condong=(-.12, 0), kiri=(-1.12, .95, .60), kanan=(1.12, .95, .60)),                      # Gluttony: memegang perut
        _ubah("tegak", pinggul=(0, 1.0, 0), condong=(.05, .18), kiri=(-.42, 1.75, .25), kanan=(.42, .70, .45)),  # Sloth: kepala disangga
    )[j]
    return bungkuk, khas


@lru_cache(None)
def _gerak_dosa(j):
    a, b = _pose_dosa(j)
    t = SEBUT[j]
    return Pegas(kunci_pose((t - 1.2, a), (t - .42, a), (t - .02, b), (t + 6, b)), t - 1.2, t + 3.5, 2.6, .52)


def _dosa(m, T, j, yaw=0.0, o=None, s=1.0, r=None):
    c = _sasar(j) if o is None else o
    u = ease(SEBUT[j] - .42, SEBUT[j], T)
    v = napas(_gerak_dosa(j)(min(T, SEBUT[j] + 3.4)), T, .8, j)
    y = -.35 * (1 - u) + (.55 + .10 * sin(1.7 * T) if j == MALAS else 0)
    rr = dict(tunduk=.55 * (1 - u) - (.10 if j == SOMBONG else 0) + (.10 * sin(1.1 * T) if j == MALAS else 0), toleh=.10 * sin(.9 * T + j), mata={6: .24, 4: .72, 0: .62}.get(j, .9) * max(.05, u))
    if j == RAKUS:
        rr["perut"] = .15 + .85 * abs(sin(2.6 * (T - SEBUT[j]))) * u
    if j == MURKA:
        rr["buka"] = .2 + .8 * denyut(SEBUT[j] - .05, SEBUT[j] + .8, T)
    rr.update(r or {})
    sosok(m, T, f"dosa{j}", c + V(0, y, 0), yaw, v, TINGGI[j] * s, 0, 0, 0, rr)
    t = T - SEBUT[j]
    if -.05 < t < .9:                                                          # denyut warna saat namanya disebut
        gelombang(m, c + V(0, .1, 0), .6 + 9 * max(0, t), 1.0, .12 + 1.1 * max(0, t), SINAR[j] % 5)
        percik(m, c + V(0, 1.2, -.7), max(0, t), 40, 6, j, SINAR[j], .8, .06, 2)
    return c


def dosa_(m, T):
    """Pride. Wrath. Greed. Envy. Lust. Gluttony. Sloth."""
    k = int(np.clip(np.searchsorted(SEBUT, T + .35) - 1, 0, 6))
    langit_monster(m, T, _sasar(k) + V(0, 3, 3), .07)
    bulan_dua(m, T)
    for j in range(7):
        if abs(_sasar(j)[0] - m.eye[0]) < 26:
            _kawah(m, T, j)
            if T > SEBUT[j] - 1.0:
                _dosa(m, T, j)
            else:
                a, _ = _pose_dosa(j)
                sosok(m, T, f"dosa{j}", _sasar(j) - V(0, .35, 0), 0, napas(a, T, .6, j), TINGGI[j], 0, 0, 0, dict(tunduk=.55, mata=.05))
    mata_monster(m, T, 1.0, 1)
    kunang(m, T, np.asarray(m.eye) * V(1, 0, 1) + V(0, 0, -7), 10, 40)


BK = MN + V(0, 0, 44.0)                                                        # bukit batu tempat ketujuhnya berdiri
_URUT = ((0, 0, 0, SOMBONG), (-1.95, .75, 2.2, MURKA), (2.0, .75, 2.0, HAWA), (-3.85, 2.3, 4.4, SERAKAH), (3.75, 1.7, 4.4, RAKUS), (-.55, 3.7, 6.6, DENGKI), (1.75, 3.7, 6.6, MALAS))


def _bukit_batu(m):
    for z, y, w in ((2.6, .75, 9.0), (5.0, 1.7, 13.0), (7.6, 3.7, 9.0)):
        for i in range(5):
            x = w * (i / 4 - .5)
            kotak(m, BK + V(x, .5 * y - .3, -z - .15 * sin(3 * i)), (w / 4 * 1.12, y + .6, 2.9), CAT, (NAVY, TIRUS)[i % 2], rot(.10 * sin(5 * i + z)), .05)


def tujuhbangun_(m, T):
    """Mereka mengubur satu raja, dan membangunkan tujuh."""
    k = ease(115.35, 115.8, T)
    langit_monster(m, T, BK + V(0, 4, 2), .06 + .30 * max(0, 1 - 3 * abs(T - 115.5)))
    bulan_dua(m, T)
    _bukit_batu(m)
    for x, y, z, j in _URUT:
        o = BK + V(x, y, -z)
        a, b = _pose_dosa(j)
        v = napas(b, T, .9, j)
        r = dict(tunduk=.45 * (1 - k) - .08 * k, mata={6: .24, 4: .72, 0: .62}.get(j, .9) * max(.05, k), toleh=-.05 * x * (1 - k))
        if j == RAKUS:
            r["perut"] = .2 + .5 * abs(sin(1.6 * T))
        if j == MURKA:
            r["buka"] = .25 + .4 * denyut(115.4, 116.4, T)
        sosok(m, T, f"dosa{j}", o + V(0, .55 + .1 * sin(1.7 * T) if j == MALAS else 0, 0), .04 * x, v, TINGGI[j], 0, 0, 0, r)
        for i in range(5):                                                     # nyala warna di kaki tiap dosa
            e = 2 * pi * i / 5 + .5 * T
            bara(m, (o + V(1.0 * sin(e), .2 + 1.6 * ((.6 * T + .2 * i) % 1), 1.0 * cos(e)))[None], .06 * k + .01, SINAR[j])
        t = T - 115.5
        if 0 < t < 1.2:
            gelombang(m, o + V(0, .1, 0), .6 + 5 * t, .7, .15 + .8 * t, SINAR[j] % 5)
    mata_monster4(m, T, ease(115.9, 117.6, T))
    kunang(m, T, BK + V(0, 0, 3), 14, 50)


def mata_monster4(m, T, u):
    """Ratusan mata menyala di lembah di belakang mereka."""
    q = np.random.default_rng(9).random((4, 60))
    for j in range(60):
        k = ease(.8 * q[3, j], .8 * q[3, j] + .15, u)
        if k < .05:
            continue
        kedip = 1 if (T + 3 * q[0, j]) % 2.6 > .12 else .1
        x = 30 * (2 * q[0, j] - 1)
        c = MN + V(x, 1.0 + 11 * q[1, j] ** 1.5, 30 - 44 * q[2, j])
        s = .22 + .32 * q[1, j]
        e = unit((m.eye - c) * V(1, .3, 1))
        t = unit(np.cross(up, e))
        for d in (-1, 1):
            bola(m, c + t * d * s * 1.6, V(s, s * .66 * k * kedip, .3 * s), PIJAR, np.column_stack((t, np.cross(e, t), e)), 0, (3, 0, 5, 2)[j % 4], 9, 7)


# ============================================================ kamera
def _pel(h, dasar, i=0):
    """Titik tengah tubuh satu pelaku, untuk kamera."""
    return lambda T: dasar + h()[i].letak(T)[:3] + V(0, 1.3, 0)


SHOTS = (
    bidik("turun9_", di(DM, (0, (2.6, 1.9, 4.6), (1.70, 4.95, -7.2), 66, 4), (1.3, (1.2, 2.0, 3.6), (.80, 5.0, -8.2), 65, 1), (2.6, (-.6, 2.1, 2.8), (-.45, 4.95, -9.0), 64, -1), (3.75, (-2.4, 2.3, 2.2), (-1.7, 4.8, -9.5), 64, -4)), "abu", tuple(DM + V(0, 0, -22)), 46, .03),
    bidik("wajah4_", busur((3.7, DM + V(0, 0, -7), 214, 6.6, 1.5, DM + V(-.1, 2.0, -7), 50, -3), (4.6, DM + V(0, 0, -7), 188, 6.0, 1.7, DM + V(0, 2.05, -7), 50, 0), (5.4, DM + V(0, 0, -7), 166, 6.2, 1.8, DM + V(0, 2.15, -7), 51, 1), (5.95, DM + V(0, 0, -7), 146, 7.4, 2.6, DM + V(0, 2.3, -7), 54, 4)), "abu_", tuple(DM + V(0, 0, -7)), 14, .10),
    bidik("laga1_", kejar("laga1_", _pel(lambda: _laga(1), PJ), PJ + V(0, 9, -6), (5.9, 34, 12, .6, .25, 3.0, 66, 5), (6.45, 22, 16, .6, .36, 2.4, 66, 1), (6.95, 8, 17, .6, .30, .3, 62, -2), (7.45, -10, 16, .6, .26, 0, 58, -3), (8.25, -24, 20, .6, .55, 1.0, 62, 2)), "abu", tuple(PJ + V(0, 4, 0)), 34, .03, (), ((6.8, 7.15),)),
    bidik("laga2_", kejar("laga2_", _pel(lambda: _laga(2), PJ), PJ + V(0, 9, -7), (8.2, -34, 16, .6, .25, 3.0, 66, -5), (8.75, -24, 21, .6, .36, 1.6, 66, -1), (9.05, -12, 27, -7.0, .30, .5, 62, 2), (9.65, 8, 18, -1.5, .26, 0, 58, 3), (10.35, 24, 20, .6, .55, 1.0, 62, -2)), "abu", tuple(PJ + V(0, 4, 0)), 34, .03, (), ((9.0, 9.35),)),
    bidik("ingat4_", busur((10.27, IN + V(0, 0, 0), 26, 14, 1.2, IN + V(.2, 6.6, -5), 66, 4), (11.3, IN + V(0, 0, 0), 8, 15, 1.4, IN + V(.4, 7.6, -5), 67, 0), (12.2, IN + V(1, 0, 0), -10, 19, 2.4, IN + V(3.0, 6.8, -3), 66, -2), (13.15, IN + V(2, 0, 0), -22, 21, 3.4, IN + V(4, 6.2, -2), 66, -4)), "malam", tuple(IN), 30, .03),
    bidik("apies_", busur((13.1, DM + V(-.5, 0, -7), 176, 3.6, 2.1, DM + V(-.60, 2.6, -7.1), 48, -3), (14.2, DM + V(-.5, 0, -7), 156, 3.5, 2.3, DM + V(-.50, 2.7, -7.1), 49, 0), (14.9, DM + V(-.3, 0, -7), 122, 5.4, 2.2, DM + V(-.3, 2.3, -7.4), 54, 3), (15.35, DM + V(0, 0, -7.5), 66, 9.5, 2.5, DM + V(0, 3.2, -9.6), 62, 4), (15.7, DM + V(0, 0, -8), 38, 14, 3.0, DM + V(-.4, 5.6, -16), 64, 0), (16.55, DM + V(0, 0, -9), 20, 17, 4.0, DM + V(-.6, 6.6, -20), 64, -2)), "abu", tuple(DM + V(0, 0, -14)), 34, .035, ((14.9, 15.6),)),
    bidik("esapi_", busur((16.5, DM + V(-.2, 0, -7), 150, 4.0, 1.5, DM + V(.0, 2.0, -7), 50, 3), (17.3, DM + V(-.2, 0, -7), 180, 3.8, 1.9, DM + V(-.1, 2.2, -7), 50, 0), (17.9, DM + V(0, 0, -7), 244, 6.4, 2.2, DM + V(0, 1.9, -7.4), 58, -3), (18.4, DM + V(0, 0, -8), 318, 13, 3.0, DM + V(0, 4.8, -14), 64, -3), (19.45, DM + V(0, 0, -8), 342, 16, 4.0, DM + V(0, 6.0, -18), 64, 2)), "abu", tuple(DM + V(0, 0, -14)), 34, .035, ((17.6, 18.5),)),
    bidik("lin4_", busur((19.4, DM + V(0, 0, -7), 116, 4.6, 1.7, DM + V(0, 2.4, -7.6), 58, 4), (20.2, DM + V(0, 0, -7), 40, 9.5, 1.6, DM + V(0, 5.0, -12.4), 65, 0), (20.95, DM + V(0, 0, -7), 4, 13, 1.9, DM + V(0, 6.6, -15), 66, -1), (21.8, DM + V(0, 0, -7), -24, 14, 3.4, DM + V(0, 7.0, -15), 65, -3), (22.45, DM + V(0, 0, -7), -40, 15, 5.0, DM + V(0, 6.6, -15), 64, 0)), "abu", tuple(DM + V(0, 0, -14)), 38, .03, (), ((20.7, 21.2),)),
)
def _pd(n, berat=.5):
    return lambda T: DM + lerp(_duel(n)[1][0].letak(T)[:3], _duel(n)[1][1].letak(T)[:3], berat) + V(0, 1.4, 0)


def _pn(T):
    return DM + .5 * (_naik4()[1][0].letak(T)[:3] + _naik4()[1][1].letak(T)[:3]) + V(0, 1.4, 0)


SHOTS += (
    bidik("berdiri4_", di(DM, (22.4, (11, 8, -22), (2.0, 24.5, -66), 58, -3), (23.2, (6, 5.0, -13), (2.0, 31, -64), 62, 0), (24.35, (-3, 3.0, -5.0), (1.0, 28, -52), 66, 2)), "abu", tuple(DM + V(0, 6, -44)), 56, .04),
    bidik("ayun_", busur((24.3, DM + V(0, 0, -4), 34, 13, 1.8, DM + V(0, 8.0, -14), 66, 4), (24.95, DM + V(0, 0, -4), 14, 12, 1.4, DM + V(0, 7.4, -14), 67, 0), (25.4, DM + V(0, 0, -4), -4, 11, 1.2, DM + V(0, 5.4, -10), 66, -3), (25.95, DM + V(0, 0, -4), -22, 13, 1.6, DM + V(0, 5.6, -10), 66, -5)), "abu", tuple(DM + V(0, 0, -14)), 46, .03, (), ((24.95, 25.3),)),
    bidik("gunung_", di(DM, (25.9, (3.0, 2.4, -15.5), (1.6, 5.8, 0), 60, -3), (26.9, (.6, 2.0, -14.0), (.3, 5.9, 0), 60, 0), (28.25, (-3.0, 1.6, -12.0), (-1.8, 5.6, 0), 62, 3)), "abu_", tuple(DM + V(0, 0, 0)), 30, .03),
    bidik("naik_", kejar("naik_", _pn, RJ + V(0, 26, 6), (28.2, 60, 16, 3.0, .10, 2.4, 66, 5), (28.65, 78, 15, 3.0, .05, 2.0, 66, 1), (29.15, 100, 14, 2.6, .05, 1.0, 62, -2), (29.65, 88, 21, 1.0, .10, 2.0, 64, -4)), "abu", tuple(RJ + V(0, 0, 14)), 44, .04, ((28.6, 29.6),)),
    bidik("seratus4_", busur((29.62, RJ, 24, 38, 20, RJ + V(0, 25, 0), 62, 4), (30.5, RJ, -4, 30, 20, RJ + V(0, 24, 0), 62, 1), (31.5, RJ, -40, 29, 25, RJ + V(0, 23, 0), 62, -3), (32.4, RJ, -18, 25, 22, RJ + V(0, 25, 0), 56, -1), (33.45, RJ, 8, 24, 22, RJ + V(0, 27.5, 0), 58, 2)), "abu", tuple(RJ), 50, .04, ((29.8, 31.6),)),
    bidik("duel1_", busur((33.4, LD, 30, 15, 2.0, LD + V(0, 10, -10), 66, 4), (34.3, LD, 52, 13, 2.2, LD + V(0, 6.4, -4), 66, 0), (35.0, LD, 74, 14, 3.0, LD + V(0, 6.2, -2), 64, -3), (35.65, LD, 58, 20, 3.0, LD + V(0, 16, -10), 66, -1)), "abu", tuple(LD + V(0, 0, -8)), 44, .04, (), ((34.2, 34.7),)),
    bidik("duel2_", kejar("duel2_", _pd(2), RJ + V(0, 28, 6), (35.6, -16, 33, -2, .5, .5, 62, 4), (36.2, -4, 30, -4.0, .5, 1.0, 62, 0), (36.75, 8, 24, -2, .6, 1.0, 58, -2), (37.3, 14, 25, 1.0, .85, .5, 56, 0), (37.75, 18, 25, 2.0, .95, .5, 55, 2)), "abu", tuple(RJ), 50, .04, (), ((36.35, 36.8),)),
)


def _g4(nama):
    def f(T):
        """Pangkal pedang tertangkap, untuk kamera."""
        q, D = DM + V(-4.6, 32.4, -2.0), unit(V(.12, -.55, -.83))
        w = min(1.0, max(0.0, (T - 39.2) / (CATCH - 39.2))) ** 1.7
        return lerp(DM + V(4, 56, 26), q, w) - D * 8.4
    return f


JARI4 = DM + V(-4.6, 32.4, -2.0)
SHOTS += (
    bidik("dua_", kejar("dua_", lambda T: _pusat_dua(T) + V(0, 2.2, -.2), RJ + V(0, 34, 3), (37.72, 214, 7.6, -1.2, 0, .4, 54, 4), (38.4, 196, 6.6, -1.0, 0, .3, 52, 1), (38.95, 178, 6.4, -.6, 0, .7, 55, 0), (39.9, 146, 9.4, -.6, 0, 1.6, 60, -4)), "abu_", tuple(DM + V(0, 30, 8)), 22, .06, ((37.7, 38.6),)),
    bidik("jepit4_", kejar("jepit4_", _g4("jepit4_"), RJ + V(0, 34, 3), (39.85, 60, 26, 2.0, .2, .5, 60, 4), (40.4, 34, 26, 3.0, .36, -.6, 57, 0), (41.6, 12, 24, 2.6, .42, -1.0, 54, -1), (43.0, -8, 24, 2.0, .50, -1.0, 52, 2)), "abu", tuple(RJ + V(0, 10, 10)), 44, .06),
    bidik("jarilepas_", busur((42.95, JARI4, 112, 19.0, -1.5, JARI4 + V(0, .4, -2.6), 50, -3), (44.2, JARI4, 84, 16.0, .5, JARI4 + V(0, .4, -2.6), 48, 0), (44.8, JARI4, 66, 18, 1.0, JARI4 + V(0, 1.4, -1.5), 54, 2), (45.5, JARI4, 40, 27, 0, JARI4 + V(1.5, -1.0, -8), 58, 0), (46.55, JARI4, 24, 33, -3, JARI4 + V(3, -3.0, -10), 58, -3)), "abu", tuple(RJ + V(0, 10, 14)), 44, .05, (), ((44.2, 44.7),)),
    bidik("mundur_", busur((46.5, DM + V(0, 0, 0), 24, 16, 1.6, DM + V(0, 8.4, -14), 66, 4), (47.7, DM + V(0, 0, -2), 6, 15, 1.3, DM + V(0, 7.8, -16), 66, 0), (48.45, DM + V(0, 0, -2), -8, 17, 2.2, DM + V(0, 10.0, -17), 66, -2)), "abu", tuple(DM + V(0, 0, -16)), 42, .02, (), ((47.6, 47.95),)),
    bidik("ragu_", busur((48.42, RJ5, 26, 42, 25, RJ5 + V(-3.5, 28, 8), 54, 3), (49.5, RJ5, 6, 38, 28, RJ5 + V(-4.5, 30.5, 8), 52, 0), (50.75, RJ5, -10, 35, 31, RJ5 + V(-5, 32, 8), 50, -2)), "abu", tuple(RJ5 + V(0, 8, 6)), 46, .06),
    bidik("senyum4_", busur((50.72, RJ5, 12, 44, 29, RJ5 + V(-7.0, 31, 8), 50, -3), (52.0, RJ5, 6, 41, 30, RJ5 + V(-6.6, 32, 8), 50, 0), (53.6, RJ5, 0, 29, 29, RJ5 + V(0, 33.0, 5), 52, 1), (55.2, RJ5, -16, 27, 28, RJ5 + V(0, 33.0, 5), 52, 0), (56.62, RJ5, -30, 32, 26, RJ5 + V(0, 31.5, 4), 54, -3)), "abu", tuple(RJ5 + V(0, 8, 6)), 46, .06),
    bidik("lin5_", busur((56.6, LN, 208, 4.6, 1.6, LN + V(0, 2.15, 0), 48, 3), (57.5, LN, 186, 4.0, 1.7, LN + V(0, 2.2, 0), 46, 0), (58.45, LN, 168, 4.4, 1.7, LN + V(0, 2.0, 0), 48, -2)), "abu_", tuple(LN), 14, .20),
    bidik("tangan4_", busur((58.42, LN, 150, 5.0, 2.0, LN + V(0, 1.75, -.2), 48, -3), (60.0, LN, 178, 4.4, 1.9, LN + V(0, 1.9, -.2), 47, 0), (61.3, LN, 188, 4.6, 1.8, LN + V(0, 2.0, -.2), 48, 1), (62.4, LN, 172, 6.0, 1.5, LN + V(0, 2.05, -.2), 52, 4)), "abu_", tuple(LN), 14, .20),
)


def _g_jatuh(T):
    """Titik rata-rata meteor, untuk kamera."""
    t = HANTAM[3] - min(T, 104.0)
    return _sasar(3) - unit(_DATANG) * 62 * max(0, t)


def _lintas_dosa():
    """Satu gerakan melintasi tujuh kawah: berhenti sebentar pada tiap nama."""
    k = []
    for j, (t, zz, y, h, f) in enumerate(((106.48, 5.6, 2.0, 2.15, 50), (107.82, 7.2, 1.6, 2.6, 52), (108.75, 5.4, 2.0, 1.95, 50), (109.78, 5.4, 2.0, 2.05, 50), (110.82, 5.6, 2.0, 2.1, 50), (111.70, 6.8, 1.7, 2.1, 52), (112.60, 5.6, 2.1, 2.0, 50))):
        x, z = KAWAH[j]
        for w, dx, dy in ((t - (.10 if j == 0 else .18), 1.7 if j == 0 else -.7, 0), (t + (1.12 if j == 6 else .92 if j == 0 else .50), -.5 if j == 0 else .5, .2)):
            k.append((w, *(MN + V(x + dx, y + dy, z + zz)), *(MN + V(x + .08 * np.sign(dx), h, z + .2)), f, (3, -3)[j % 2] if dy == 0 else 0))
    t, K = halus(k, .11)
    return [(a, tuple(x[:3]), tuple(x[3:6]), x[6], x[7]) for a, x in zip(t, K)]


SHOTS += (
    bidik("ingatguru_", busur((62.35, GURU, 206, 5.0, 1.7, GURU + V(0, 2.8, .3), 52, -3), (64.2, GURU, 178, 4.8, 1.8, GURU + V(0, 2.9, .3), 52, 0), (65.3, GURU + V(0, 0, 1), 96, 9, 2.4, GURU + V(0, 4.2, -2), 60, 2), (66.2, GURU, 34, 16, 2.6, GURU + V(0, 9.5, -10), 66, 1), (67.05, GURU, 14, 24, 3.4, GURU + V(0, 12.0, -14), 67, -1)), "neraka_", tuple(SC), 30, .10),
    bidik("bahu_", busur((66.97, LN, 206, 8.4, 1.6, LN + V(0, 1.9, 0), 52, 3), (67.7, LN, 184, 7.0, 1.8, LN + V(0, 2.0, 0), 52, 0), (68.4, LN, 172, 6.4, 1.9, LN + V(0, 2.05, 0), 50, -2)), "abu_", tuple(LN), 14, .16),
    bidik("beri_", busur((68.35, DM + V(0, 0, -5), 14, 14, 9.0, DM + V(0, 3.0, -13), 62, 3), (69.4, DM + V(0, 0, -10), 44, 24, 22, DM + V(0, 6.0, -19), 62, 0), (70.6, DM + V(0, 0, -16), -14, 26, 27, DM + V(0, 7.0, -21), 62, 0), (72.35, DM + V(0, 0, -29), -58, 34, 46, DM + V(0, 7.0, -26), 62, -4)), "abu", tuple(DM + V(0, 0, -20)), 58, .02),
    bidik("putar4_", busur((72.33, PS, 70, 50, 22, PS + V(0, 13, 3), 62, 4), (73.4, PS, 38, 46, 15, PS + V(0, 14, 2), 63, 0), (74.4, PS, 4, 48, 11, PS + V(0, 15, 0), 64, -1), (75.55, PS, -36, 50, 20, PS + V(0, 13, 0), 64, -4)), "abu", tuple(PS), 62, .04, ((72.8, 75.2),)),
    bidik("sedot1_", busur((75.5, PS, 60, 48, 26, PS + V(5, 18, 0), 62, 4), (76.2, PS, 40, 44, 30, PS + V(3, 13, 0), 62, 0), (76.95, PS, 18, 40, 34, PS + V(0, 8, 0), 62, -3)), "abu", tuple(PS), 62, .04, ((75.6, 76.8),)),
    bidik("sedot2_", busur((76.9, PS, -34, 56, 15, PS + V(3, 17, -16), 64, -4), (77.7, PS, -14, 52, 20, PS + V(0, 15, -8), 64, 0), (78.5, PS, 8, 46, 26, PS + V(0, 9, 0), 62, 3)), "abu", tuple(PS), 66, .04, ((77.0, 78.3),)),
    bidik("sedot3_", busur((78.45, PS, 10, 34, 17, PS + V(0, 18, 2), 60, 3), (79.0, PS, -6, 28, 18, PS + V(0, 13, 3), 62, 0), (79.68, PS, -30, 27, 24, PS + V(0, 3, 2), 64, -5)), "abu", tuple(PS), 50, .05, (), ((78.6, 78.95),)),
    bidik("batu4_", busur((79.65, BT, 10, 9.0, 3.4, BT + V(0, 3.1, 1), 52, 0), (81.0, BT, 14, 13, 3.2, BT + V(0, 3.2, 1), 52, 0), (82.4, BT, 11, 27, 3.0, BT + V(-.8, 3.4, 1), 53, 0), (83.6, BT, 4, 40, 3.2, BT + V(-2.2, 3.7, 0), 53, 0)), "fajar4", tuple(BT + V(0, 0, 10)), 40, .02),
    bidik("panji4_", busur((83.55, PJ4, -28, 7.4, 1.2, PJ4 + V(0, 2.6, 0), 56, -3), (84.4, PJ4, -8, 7.8, 1.1, PJ4 + V(0, 2.9, 0), 58, 0), (86.4, PJ4, 24, 9.6, 1.3, PJ4 + V(.2, 3.5, 0), 58, 2)), "fajar4", tuple(PJ4), 18, .10, (), ((84.2, 84.45),)),
    bidik("tali4_", busur((86.35, PJ4, 6, 4.2, 2.3, PJ4 + V(-.18, 2.02, -.2), 45, 2), (87.8, PJ4, -8, 3.5, 2.1, PJ4 + V(-.18, 2.02, -.2), 44, 0), (89.32, PJ4, -22, 3.3, 2.0, PJ4 + V(-.10, 1.98, -.2), 44, -2)), "fajar4", tuple(PJ4), 10, .20),
    bidik("tangis4_", busur((89.27, PJ4 + V(.4, 0, 1), -30, 6.6, 1.5, PJ4 + V(.45, 1.7, .9), 50, -2), (91.2, PJ4 + V(.4, 0, 1), -4, 5.9, 1.5, PJ4 + V(.5, 1.65, .9), 49, 0), (93.55, PJ4 + V(.4, 0, 1), 22, 6.8, 1.7, PJ4 + V(.5, 1.8, .9), 51, 1)), "fajar4", tuple(PJ4), 12, .14),
    bidik("atas_", di(PJ4, (93.5, (4.6, 1.4, 12.5), (0, 3.4, 1), 56, 1), (94.0, (4.5, 1.3, 12.8), (.6, 6.2, 1), 58, 0), (94.95, (4.3, 1.2, 13.4), (5.0, 21.0, 0), 60, -2)), "fajar4", tuple(PJ4), 18, .03),
    bidik("mahkota_", busur((94.9, PS, 26, 50, 22, PS + V(0, 18, 0), 56, 4), (96.0, PS, 10, 42, 19, PS + V(0, 17.5, 0), 54, 1), (96.7, PS, 0, 42, 17, PS + V(0, 18, 0), 57, 0), (97.5, PS, -14, 46, 13, PS + V(0, 22, 0), 64, -2), (99.0, PS, -34, 50, 10, PS + V(0, 25, 0), 66, -4)), "abu", tuple(PS), 50, .04, (), ((96.5, 96.95),)),
    bidik("tujuh_", busur((98.95, TJ, -24, 6.4, -5.6, TJ, 58, 5), (99.7, TJ, 0, 7.6, -5.6, TJ, 60, 0), (100.45, TJ, 26, 12, -6.0, TJ, 60, -5)), "rawa", tuple(TJ), 24, .10),
    bidik("jatuh4_", di(MN, (100.4, (26, 82, 60), (92, 118, -52), 62, 5), (101.6, (18, 64, 64), (54, 72, -36), 64, 2), (102.7, (6, 40, 68), (16, 30, -12), 64, 0), (104.3, (-4, 22, 62), (0, 6, -6), 62, -2)), "rawa", tuple(MN), 70, .02),
    bidik("tanah_", di(MN, (104.25, (17, 2.6, 20), (3.0, 4.4, 0), 62, 3), (105.3, (4, 2.8, 17), (-7, 3.8, -6), 62, 0), (106.45, (-19, 2.7, 13), (-27, 3.0, -4), 60, -2)), "rawa", tuple(MN + V(-8, 0, 0)), 44, .03),
    bidik("dosa_", _lintas_dosa(), "rawa", tuple(MN), 36, .10, ((106.4, 113.7),)),
    bidik("tujuhbangun_", busur((113.7, BK, -26, 11.0, .8, BK + V(-.4, 4.3, -3), 58, -3), (115.4, BK, -10, 9.6, .9, BK + V(0, 4.5, -3), 60, 0), (117.2, BK, 0, 12.0, 1.6, BK + V(-.1, 5.0, -3), 61, 1), (119.8, BK, 7, 16.0, 2.6, BK + V(-.1, 5.8, -4), 61, 2)), "rawa", tuple(BK + V(0, 2, -3)), 24, .04),
)


ISI = {s.name: globals()[s.name] for s in SHOTS}


def animate(m, t):
    ISI[m.shot](m, waktu(m.shot, t - GESER[m.shot]))


CUES = [                                                                       # isyarat bawaan mesin; ski, wind, rumble tidak dipakai (terdengar seperti desis)
    (0.35, "thump"), (0.73, "thump"), (1.11, "thump"), (1.49, "thump"), (1.87, "thump"), (2.25, "thump"), (2.63, "thump"), (3.01, "thump"),
    (3.39, "thump"), (5.95, "step"), (6.08, "step"), (6.21, "step"), (6.34, "step"), (6.38, "thump"), (6.6, "pass"), (7.25, "crack"),
    (7.25, "thump"), (8.25, "step"), (8.27, "thump"), (8.38, "step"), (8.51, "step"), (8.82, "pass"), (9.45, "crack"), (9.45, "thump"),
    (10.75, "thump"), (11.55, "thump"), (14.6, "chime"), (15.42, "thump"), (15.64, "crack"), (18.6, "crack"), (18.6, "thump"), (19.45, "thump"),
    (19.71, "thump"), (19.97, "thump"), (20.23, "thump"), (20.49, "thump"), (20.98, "thump"), (23.18, "thump"), (25.11, "pass"), (25.16, "thump"),
    (27.05, "thump"), (28.52, "crack"), (28.52, "thump"), (28.76, "step"), (28.82, "step"), (28.88, "step"), (28.94, "step"), (29.0, "step"),
    (29.06, "step"), (29.12, "step"), (29.18, "step"), (29.24, "step"), (29.3, "step"), (29.36, "step"), (29.42, "step"), (29.48, "step"),
    (29.6, "pass"), (31.45, "thump"), (34.66, "crack"), (34.66, "thump"), (35.37, "chime"), (35.43, "chime"), (35.45, "pass"), (35.9, "pass"),
    (36.2, "pass"), (36.81, "thump"), (37.1, "crack"), (37.1, "thump"), (37.8, "pass"), (38.86, "chime"), (38.86, "thump"), (39.5, "pass"),
    (40.2, "thump"), (44.38, "thump"), (47.75, "crack"), (47.75, "thump"), (58.5, "step"), (60.4, "chime"), (61.5, "thump"), (67.1, "step"),
    (67.35, "step"), (67.6, "step"), (68.4, "thump"), (74.35, "crack"), (74.35, "thump"), (77.3, "thump"), (79.62, "thump"), (84.28, "thump"),
    (86.9, "click"), (87.4, "click"), (87.9, "click"), (93.95, "pass"), (97.05, "crack"), (97.05, "thump"), (98.45, "thump"), (99.0, "chime"),
    (99.34, "chime"), (99.68, "chime"), (100.02, "chime"), (101.2, "pass"), (102.2, "pass"), (103.3, "thump"), (103.5, "thump"), (103.7, "thump"),
    (103.9, "thump"), (104.1, "thump"), (104.3, "thump"), (104.5, "thump"), (112.65, "chime"), (115.5, "crack"), (115.5, "thump"),
]


scene = Scene(length=119.7, fps=30, music=0.0, audio_start=0, shots=SHOTS, world=dunia, animate=animate, cast=tuple(K_.SPEC[k] for k in ("ren", "kaito", "guru", "lin")), shader=(Path(__file__).resolve().parent / "salju.glsl").read_text(encoding="utf-8"), cues=CUES)
