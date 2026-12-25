"""The Last War Between Ninja and Samurai (Part 3): menyerbu dunia iblis, kalah telak, ditolong Shaolin, berlatih di kuil, lalu kembali. Cerita fiksi, serius, penuh aksi.
Tempat: dunia iblis (0,0,0), kuil di atas awan (0,0,1000), medan abu sesudah semalam (-1000,0,0)."""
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
from tokoh import bicara  # noqa: E402
from jepang import kerumunan as gerombolan  # noqa: E402
from scipy.interpolate import PchipInterpolator  # noqa: E402

SUNS.update(neraka=((-0.30, 0.42, 0.86), 0.55, 0.0), neraka_=((0.30, 0.42, -0.86), 0.55, 0.0), kuil=((0.46, 0.62, 0.64), 0.30, 0.0), kuil_=((-0.46, 0.62, -0.64), 0.30, 0.0), abu=((-0.42, 0.50, 0.75), 0.30, 0.30), abu_=((0.42, 0.50, -0.75), 0.30, 0.30), danau=((-0.35, 0.55, 0.76), 0.10, 0.52), danau_=((0.35, 0.55, -0.76), 0.10, 0.52), gugur=((-0.48, 0.42, 0.77), 0.62, 0.0), gugur_=((0.48, 0.42, -0.77), 0.62, 0.0), malam=((0.36, 0.55, 0.75), 0.0, 0.94), malam_=((-0.36, 0.55, -0.75), 0.0, 0.94), fajar=((0.62, 0.34, 0.70), 0.45, 0.30))
DN = DM = V(0, 0, 0)
KL, AB = V(0, 0, 1000.0), V(-1000.0, 0, 0)
BARAT, TIMUR = -pi / 2, pi / 2


# pemangkasan jeda (detik cerita yang dibuang tepat sebelum sebuah adegan) dan tambahan waktu untuk pertarungan
PANGKAS = dict(menang_=-.15, asap0_=-.45, pedang0_=3.40, ajar_=-.30, serpih_=-.15, satu3_=-.15, seratus_=-.40, tiga_=-.15, lautan_=-.20, sahabat_=-.10, tutup_=-.25, panji_=-.10, tatap_=-.10, akhir_=-.20)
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


def waktu(nama, T):
    """Detik video menjadi detik cerita."""
    if nama not in LAMBAT:
        return T
    t, c = _tabel_waktu(nama)
    return T if T <= t[0] else float(np.interp(T, t, c))


def detik_video(nama, C):
    """Kebalikannya: kejadian pada detik cerita C terlihat pada detik video berapa."""
    t, c = _tabel_waktu(nama)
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


KOSONG = ((0, 0, 4.0), (-3.2, -3.4, 2.4), (-4, 3, 2.2), (0, 9, 3.6), (0, 13, 2.2), (0, 16, 2.0), (0, 23, 3.4), (0, 27, 3.8), (0, 31, 3.4), (4, 32, 2.5), (8, 25, 2.5), (-6, 13, 3.0), (-6, 6, 2.6), (-3, 21, 2.6), (-5.2, 18.1, 2.8), (-6.8, 15.5, 2.4), (-1.5, 23.5, 3.0), (-3.5, 14.5, 2.6), (-2.2, 17.5, 2.6), (-1, 20, 2.4), (2.4, 19.2, 2.4), (-4.4, 22.3, 2.2))   # tempat tokoh dan kamera
PASANG = AB + V(0, 0, 0)                                                       # samurai dan ninja yang saling menolong di danau


def medan_abu(m):
    """Medan perang sesudah semalam."""
    bidang(m, AB, 330, ABU_T)
    duri_batu(m, AB)
    takhta_batu(m, AB)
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
    for x, z, k, h in ((-9, -9, 0, 7), (11, -12, 1, 8), (-19, -3, 1, 6.5), (21, 3, 0, 7.5), (-14, 17, 0, 7), (16, 20, 1, 6.5), (4, -22, 0, 8), (-30, -18, 1, 9), (33, -16, 0, 9)):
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


def dunia(m):
    bidang(m, DM, 330, LAVA_T)
    duri_batu(m, DM)
    takhta_batu(m, DM)
    medan_abu(m)
    kuil(m)


def langit_iblis(m, T, pusat, cahaya=.08):
    suasana(m, T, pusat, cahaya, 0)
    kubah(m, 4)


def langit_kuil(m, T, pusat, cahaya=.02):
    suasana(m, T, pusat, cahaya, 0)
    kubah(m, 5)


def langit_abu(m, T, pusat, cahaya=.03):
    suasana(m, T, pusat, cahaya, 0)
    kubah(m, 6)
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


_dunia_lama = dunia


def dunia(m):
    _dunia_lama(m)
    danau_kenangan(m)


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
SHOTS = (
    bidik("masuk_", busur((0, DM + V(0, 0, -14), 164, 8.6, 2.9, DM + V(0, 3.6, -8), 66, 3), (.8, DM + V(0, 0, -16.4), 178, 7.8, 3.0, DM + V(0, 3.2, -10.4), 65, 0), (1.55, DM + V(0, 0, -18.6), 194, 6.8, 3.1, DM + V(0, 2.9, -12.8), 63, -3)), "neraka_", tuple(DM + V(0, 0, -14)), 50, .05),
    bidik("pawai_", di(DM, (1.5, (3.4, 5.2, 3.0), (np.float64(2.45), np.float64(9.05), np.float64(-14.56)), 64, 1), (2.6, (9, 16, 16), (np.float64(1.6), np.float64(7.86), np.float64(-22.46)), 62, 2), (3.7, (15, 28, 28), (np.float64(0.42), np.float64(5.32), np.float64(-14.11)), 60, 3)), "neraka", tuple(DM + V(0, 0, -20)), 80, .10, ((1.4, 3.4),)),
    bidik("awal_", [(t, (x + 0, y, -14 - 3.0 * t + z), (qx, qy, -14 - 3.0 * t + qz), f, b) for t, x, y, z, qx, qy, qz, f, b in ((3.65, 5.2, 1.5, -5.4, 0, 2.2, 0, 50, -4), (4.4, 2.6, 1.7, -6.0, 0, 2.25, 0, 47, -1), (5.2, -1.0, 2.1, -5.9, 0, 2.3, 0, 45, 1), (6.02, -4.4, 2.9, -5.2, 0, 2.3, 0, 48, 4))], "neraka_", tuple(DM + V(0, 0, -30)), 34, .24),
    bidik("menang_", busur((6.0, DM + V(0, 0, -4), 24, 34, 34, DM + V(0, 0, -6), 60, 5), (7.0, DM + V(0, 0, -6), 0, 26, 20, DM + V(0, 1, -8), 60, 0), (8.0, DM + V(0, 0, -6), -42, 20, 11.0, DM + V(0, 2, -9), 60, -3), (9.05, DM + V(0, 0, -6), -100, 21, 8.5, DM + V(0, 2.4, -7), 60, -5)), "neraka", tuple(DM + V(0, 0, -4)), 60, .12, ((6.2, 8.8),)),
    bidik("naga0_", pantau(KepalaN(_naga_a()), DM, (9.0, -36, 17, 4.0, 1.2, 60, -4), (10.0, -104, 15, 2.6, .8, 60, 0), (11.0, -190, 17, 3.0, -.5, 60, 4), (12.0, -262, 18, 5.0, 0, 60, 0), (12.9, -318, 22, 6.0, -1, 60, -4), berat=.92, naik=1.0), "neraka", tuple(DM), 60, .16, ((9.2, 12.7),)),
    bidik("asap0_", busur((12.85, DM + V(0, 0, 2), 26, 15, 3.0, DM + V(0, 6.0, -12), 62, -3), (14.4, DM + V(0, 0, 0), 10, 17, 2.2, DM + V(0, 8.5, -14), 62, 0), (15.7, DM + V(0, 0, -2), -8, 19, 2.6, DM + V(0, 9.8, -12), 62, 1), (16.7, DM + V(0, 0, -2), -22, 20, 3.4, DM + V(0, 10.0, -12), 62, 2)), "neraka", tuple(DM + V(0, 0, -8)), 46, .05, (), ((15.62, 16.1),)),
    bidik("sembilan_", busur((16.65, DM + V(0, 0, -4), -20, 22, 3.6, DM + V(0, 9.5, -14), 64, 2), (17.4, DM + V(0, 0, -4), 2, 30, 8.5, DM + V(0, 8, -16), 66, 0), (18.2, DM + V(0, 0, -4), 24, 40, 17, DM + V(0, 7, -18), 66, -2)), "neraka", tuple(DM + V(0, 0, -14)), 70, .04, ((16.8, 18.1),)),
    bidik("berdiri_", di(DM, (18.1, (16, 26, 26), (0, 23, -50), 60, -3), (19.4, (9, 30.5, 11), (0, 30, -60), 58, -1), (20.6, (3, 32, 0), (0, 38, -62), 60, 0), (21.64, (-3, 31, 0), (0, 41, -60), 62, 2)), "neraka", tuple(DM + V(0, 0, -40)), 80, .08, (), ((21.05, 21.5),)),
    bidik("lompat_", di(DM, (21.6, (12, 2.2, 24), (0, 34, -50), 66, 4), (22.2, (6, 2.6, 25), (0, 27, -40), 66, 2), (22.7, (0, 3.2, 26), (0, 18.5, -24), 65, 0), (23.05, (-3, 3.6, 27), (0, 18.5, -24), 64, -1)), "neraka", tuple(DM + V(0, 0, -30)), 70, .08, ((21.7, 22.6),), ((22.62, 23.0),)),
    bidik("tarung1_", busur((23.0, DM + V(0, 0, 0), 14, 15.0, 1.5, DM + V(0, 11.0, -14), 68, 5), (23.75, DM + V(0, 0, -2), 26, 15.5, 1.7, DM + V(.5, 9.0, -11), 68, 1), (24.4, DM + V(0, 0, -3), 44, 17.0, 2.4, DM + V(.8, 6.8, -8), 66, -2), (24.95, DM + V(0, 0, -3), 58, 20.0, 4.6, DM + V(.5, 9.0, -11), 66, -4)), "neraka", tuple(DM + V(0, 0, -8)), 60, .06, ((23.05, 24.8),), ((24.05, 24.55),)),
    bidik("tarung2_", kejar("tarung2_", _tengah_tarung(2, 1.0), RJ + V(1, 29, 6), (24.9, 104, 21, 2.0, .12, 1.0, 62, -5), (25.45, 84, 20, .5, .18, 0, 62, -1), (26.0, 58, 14.5, -1.5, .14, -.4, 58, 2), (26.45, 34, 19, 1.5, .35, -1, 60, 4), (26.98, 12, 24, 0, .55, -1, 62, 5)), "neraka", tuple(RJ + V(0, 0, 8)), 60, .06, ((25.0, 26.9),), ((26.5, 26.8),)),
    bidik("tarung3_", kejar("tarung3_", _tengah_tarung(3), RJ + V(0, 31, 6), (26.95, -8, 22, -3.0, .35, 0, 62, 4), (27.42, -26, 16, -3.0, .20, .5, 60, 1), (28.05, -44, 14, -4.0, .06, 0, 62, -3), (28.55, -58, 18, -7.0, .0, .5, 64, -6)), "neraka", tuple(RJ + V(0, 0, 10)), 60, .06, ((27.0, 28.5),), ((27.42, 27.9),)),
    bidik("pedang0_", busur((25.15, DM + V(0, 38, 7.5), 232, 5.0, 1.2, DM + V(0, 39.9, 7.0), 46, 4), (26.1, DM + V(0, 38.5, 7.5), 188, 4.6, 1.0, DM + V(0, 40.6, 7.0), 47, 0), (26.8, DM + V(0, 38.8, 7.5), 150, 7.2, 2.4, DM + V(0, 41.8, 7.0), 54, -3), (27.25, DM + V(0, 39, 7.5), 128, 9.0, 4.0, DM + V(0, 41.4, 7.0), 56, -5)), "neraka_", tuple(DM + V(0, 38, 7)), 20, .22, ((25.9, 27.1),)),
    bidik("jepit_", kejar("jepit_", _g_jepit, MUKA_R, (27.2, 150, 13, 3.0, 0, 1.0, 58, 5), (27.9, 96, 20, 3.0, .15, 0, 58, 2), (28.55, 44, 26, 3.4, .36, -.6, 56, 0), (29.28, 16, 25, 3.2, .36, -.6, 54, -1)), "neraka", tuple(RJ + V(0, 10, 10)), 60, .10, ((27.3, 28.5),), ((28.56, 29.1),)),
    bidik("jari_", di(JARI, (29.24, (10, 2.0, -9.0), (-.6, 2.2, 2.0), 54, -3), (29.8, (7.5, 1.6, -10.0), (-.6, 2.4, 2.0), 52, 0), (30.35, (4.5, 1.4, -10.5), (-.7, 2.5, 2.0), 50, 3)), "neraka_", tuple(RJ + V(0, 10, 20)), 40, .14),
    bidik("kata_", kejar("kata_", _g_jepit, RJ + V(3.6, 33.4, 3), (30.3, -18, 25, 2.4, .36, -1.4, 54, -3), (32.0, 4, 23, 1.6, .46, -1.4, 53, 0), (33.7, 20, 27, 1.0, .82, -.8, 55, 2), (36.8, 46, 32, 2.6, .95, -.6, 57, 4)), "neraka", tuple(RJ + V(0, 10, 8)), 60, .10),
    bidik("robek3_", busur((36.75, RJ, -26, 52, 22, RJ + V(0, 28, 4), 64, -4), (37.7, RJ, 0, 50, 16, RJ + V(0, 27, 4), 67, 0), (38.6, RJ, 26, 56, 10, RJ + V(0, 24, 4), 68, 4)), "neraka", tuple(RJ), 66, .10, ((37.0, 38.4),), ((37.72, 38.2),)),
    bidik("putus_", busur((38.55, DM + V(0, 0, 6), 24, 6.4, 2.9, DM + V(0, 1.75, 6), 45, 3), (39.6, DM + V(0, 0, 6), 0, 5.4, 2.3, DM + V(0, 1.85, 6), 44, 0), (40.45, DM + V(0, 0, 6), -22, 6.0, 2.4, DM + V(0, 1.75, 6), 46, -3)), "neraka", tuple(DM + V(0, 0, 6)), 10, .30, (), ((39.80, 39.98),)),
    bidik("angkat_", busur((40.4, SC + V(0, 0, 5), 26, 9.0, 1.5, SC + V(1.70, 5.77, -0.05), 64, 3), (41.5, SC + V(0, 0, 5), 2, 12, 1.7, SC + V(0.63, 8.36, 1.35), 69, 0), (42.75, SC + V(0, 0, 5), -22, 14, 2.2, SC + V(-2.40, 9.58, 0.71), 70, -3)), "neraka", tuple(SC + V(0, 0, -8)), 60, .03),
    bidik("turun_", busur((42.7, SC + V(0, 0, 4), 14, 13, 1.6, SC + V(0, 8.4, -6), 66, -3), (43.35, SC + V(0, 0, 4), 34, 14, 1.9, SC + V(-.5, 6.2, 1), 65, 0), (44.2, SC + V(0, 0, 4), 58, 13.5, 2.6, SC + V(-.3, 4.4, 3.2), 60, 3)), "neraka", tuple(SC), 34, .10, (), ((43.60, 44.0),)),
    bidik("guru_", busur((44.15, SC + V(0, 0, 4), 10, 9.0, 1.3, SC + V(0, 3.5, 2.6), 56, 3), (45.7, SC + V(0, 0, 3), -34, 8.6, 1.8, SC + V(0, 3.6, 2.8), 55, 0), (47.5, SC + V(0, 0, 3), -98, 10, 2.8, SC + V(0, 4.0, 2.2), 56, -2), (49.35, SC + V(0, 0, 3), -156, 8.0, 2.0, SC + V(0, 3.4, 3.0), 56, -4)), "neraka", tuple(SC + V(0, 0, 3)), 24, .14),
    bidik("yinyang_", busur((49.3, TAMENG, 150, 7.6, -.4, TAMENG + V(-.2, -.4, 0), 54, -4), (50.7, TAMENG, 130, 8.4, .8, TAMENG + V(-.2, -.6, 0), 55, 0), (52.3, TAMENG, 106, 11.0, .4, TAMENG + V(0, -1.7, .8), 56, 4)), "neraka_", tuple(SC + V(0, 0, 3)), 24, .10),
    bidik("bisik_", busur((52.25, GURU, 200, 3.8, 1.9, GURU + V(0, 2.75, .1), 44, -2), (54.3, GURU + V(0, 0, .4), 170, 3.5, 1.9, GURU + V(0, 2.75, .3), 44, 0), (56.65, GURU + V(0, 0, .9), 138, 5.8, 1.7, GURU + V(0, 3.3, .5), 53, 4)), "neraka_", tuple(GURU), 16, .24),
    bidik("gerbang_", busur((56.6, SC + V(0, 0, 5), 222, 9.0, 1.7, SC + V(0, 2.7, 4.4), 60, -4), (57.5, SC + V(0, 0, 6), 206, 10.0, 2.0, SC + V(0, 2.7, 7), 60, 0), (59.0, SC + V(0, 0, 6.5), 184, 9.6, 2.1, SC + V(0, 2.7, 9), 58, 4)), "neraka_", tuple(SC + V(0, 0, 6)), 26, .11, (), ((57.1, 57.4),)),
    bidik("balik_", busur((58.95, SC + V(0, 0, -2), 8, 5.6, 2.0, SC + V(0, 3.2, -4), 58, 3), (60.3, SC + V(0, 0, -2), -14, 6.8, 2.3, SC + V(0, 4.4, -8), 60, 0), (61.2, SC + V(0, 0, -3), -34, 10, 5.0, SC + V(0, 5.0, -12), 62, -2), (62.15, SC + V(0, 0, -4), -52, 17, 12, SC + V(0, 3.0, -12), 62, -4)), "neraka", tuple(SC + V(0, 0, -5)), 44, .10, ((61.0, 62.0),)),
    bidik("hidup_", busur((62.1, SC + V(0, 0, 9), 196, 8.0, 2.2, SC + V(0, 2.5, 10), 54, 3), (63.2, SC + V(0, 0, 10), 180, 8.6, 2.4, SC + V(0, 2.6, 11), 54, 0), (64.2, SC + V(0, 0, 10), 168, 7.4, 2.6, SC + V(0, 2.75, 11), 52, -2)), "neraka_", tuple(SC + V(0, 0, 9)), 22, .16, ((63.4, 64.0),)),
    bidik("kuil_", busur((64.15, KL, 62, 96, 50, KL + V(0, 2, 0), 56, 5), (65.3, KL, 34, 70, 34, KL + V(0, 3, -4), 56, 1), (66.45, KL, 10, 46, 19, KL + V(0, 4, -6), 56, -2)), "kuil", tuple(KL), 70, .05, ((64.3, 66.0),)),
    bidik("tangis_", busur((66.4, KL + V(.8, 0, 1.6), -34, 9.6, 3.8, KL + V(1.0, 1.6, 1.4), 54, 4), (67.2, KL + V(.8, 0, 1.6), -14, 9.8, 2.3, KL + V(1.1, 1.9, 1.6), 55, 0), (68.15, KL + V(.8, 0, 1.6), 6, 9.6, 1.8, KL + V(1.1, 2.0, 1.6), 55, -3)), "kuil", tuple(KL + V(0, 0, 2)), 14, .14, (), ((67.45, 67.7),)),
    bidik("es_", busur((68.1, KL + TEBING + V(0, .5, 4.6), -34, 4.0, 2.0, KL + TEBING + V(0, 2.2, 4.6), 48, -3), (69.2, KL + TEBING + V(0, .5, 4.6), 2, 6.0, 2.0, KL + TEBING + V(0, 3.2, 4.2), 54, 0), (70.3, KL + TEBING + V(0, .5, 4.6), 34, 11, 2.0, KL + TEBING + V(0, 5.6, 3), 60, 3)), "kuil", tuple(KL + TEBING + V(0, 0, 5)), 22, .14),
    bidik("arang_", [(t, tuple(KL + BARA + V(-4.2 + 2.6 * (t - 70.2) + a, y, z)), tuple(KL + BARA + V(-4.2 + 2.6 * (t - 70.2) + .2, 1.75, 0)), f, b) for t, a, y, z, f, b in ((70.25, 3.0, .9, 4.6, 52, -4), (71.0, 4.4, 1.3, 2.9, 50, -1), (71.7, 4.8, 1.9, .2, 48, 1), (72.4, 3.4, 2.8, -4.0, 52, 4))], "kuil", tuple(KL + BARA), 18, .18),
    bidik("lin_", busur((72.35, KL, 38, 6.2, 1.2, KL + V(0, 1.9, 0), 50, 4), (73.4, KL, 6, 4.9, 1.6, KL + V(0, 2.0, 0), 48, 0), (74.6, KL, -30, 4.4, 2.0, KL + V(0, 2.1, 0), 46, -3)), "kuil", tuple(KL), 14, .22),
    bidik("latih_", busur((74.55, KL, 12, 7.6, 1.8, KL + V(0, 1.7, 0), 56, -3), (75.3, KL, -26, 7.4, 2.6, KL + V(.2, 1.7, 0), 56, 0), (76.05, KL, 14, 7.6, 1.1, KL + V(0, 1.6, 0), 59, 2), (76.9, KL, 36, 9.4, 3.6, KL + V(0, 1.2, .3), 62, 3), (78.3, KL, 8, 10.6, 7.0, KL + V(0, .9, .4), 62, 0)), "kuil", tuple(KL), 16, .10, ((74.7, 76.0),), ((76.24, 76.5), (76.95, 77.15))),
    bidik("ajar_", busur((78.25, KL + V(0, 0, -.6), 16, 4.8, 1.6, KL + V(0, 2.25, -.4), 46, 3), (79.4, KL + V(0, 0, -.6), 0, 4.2, 2.0, KL + V(0, 2.3, -.4), 45, 0), (80.65, KL + V(0, 0, -.6), -16, 4.6, 2.3, KL + V(0, 2.2, -.2), 47, -3)), "kuil", tuple(KL), 14, .22),
    bidik("pikul_", busur((80.6, KL + V(0, 0, 1.3), -46, 6.6, 1.2, KL + V(0, 1.7, 1.3), 50, -3), (81.6, KL + V(0, 0, 1.3), -20, 6.0, 1.7, KL + V(.1, 1.9, 1.3), 49, 0), (82.8, KL + V(0, 0, 1.3), 6, 5.0, 2.2, KL + V(0, 2.2, 1.3), 46, 3)), "kuil", tuple(KL + V(0, 0, 1.3)), 14, .20),
    bidik("serpih_", busur((82.75, KL + V(-1.2, 0, .8), -36, 3.2, 3.6, KL + V(-1.2, 2.55, .75), 44, -4), (84.4, KL + V(-1.2, 0, .8), -6, 2.6, 2.9, KL + V(-1.2, 2.35, .75), 43, 0), (86.55, KL + V(-1.2, 0, .8), 28, 2.2, 2.6, KL + V(-1.2, 2.38, .70), 44, 3)), "kuil", tuple(KL + V(-1.2, 0, 0)), 8, .34),
    bidik("percik_", busur((86.5, KL + V(1.2, 0, .8), 34, 2.3, 2.7, KL + V(1.2, 2.38, .70), 44, 3), (88.2, KL + V(1.2, 0, .8), 4, 2.6, 2.9, KL + V(1.2, 2.38, .75), 43, 0), (90.15, KL + V(1.2, 0, .8), -30, 3.2, 3.2, KL + V(1.2, 2.42, .75), 45, -3)), "kuil", tuple(KL + V(1.2, 0, 0)), 8, .34),
    bidik("satu3_", busur((90.1, KL, -34, 5.2, 1.6, KL + V(0, 2.2, 0), 50, -3), (91.2, KL, 16, 5.0, 1.8, KL + V(0, 2.8, 0), 52, 0), (92.3, KL, 62, 9.0, 3.4, KL + V(0, 3.8, 0), 57, 3), (94.0, KL, 14, 30, 15, KL + V(0, 5.5, 0), 58, 4)), "kuil", tuple(KL), 26, .08, ((91.6, 93.6),), ((91.62, 92.1),)),
    bidik("seratus_", di(KL, (93.35, (-1.5, 2.4, 10.4), (-.25, 3.5, 19.6), 56, 2), (94.4, (0, 2.9, 11.0), (0, 3.7, 19.6), 55, 0), (95.4, (.7, 2.5, 13.2), (.1, 2.9, 22), 54, -2)), "kuil_", tuple(KL + V(0, 0, 18)), 20, .05),
    bidik("malam_", busur((95.35, AB + V(0, 0, 0), 40, 62, 34, AB + V(0, 9, -26), 60, 4), (96.4, AB + V(0, 0, 0), 20, 50, 20, AB + V(0, 12, -32), 60, 0), (97.35, AB + V(0, 0, 0), 5, 42, 8.5, AB + V(0, 15, -36), 60, -2)), "abu", tuple(AB), 70, .04, ((95.5, 97.2),)),
    bidik("tiga_", busur((97.25, AB + V(0, 0, 30), 210, 9.0, 1.5, AB + V(0, 2.5, 31.5), 58, -3), (98.6, AB + V(0, 0, 29), 186, 9.8, 1.8, AB + V(0, 2.4, 29.5), 56, 0), (99.8, AB + V(0, 0, 27.6), 164, 9.0, 1.9, AB + V(0, 2.2, 27.4), 54, 3)), "abu_", tuple(AB + V(0, 0, 29)), 20, .12),
    bidik("henti_", busur((99.7, AB + V(0, 0, 27), 160, 7.0, 2.1, AB + V(0, 2.2, 27.1), 45, 2), (100.4, AB + V(0, 0, 27), 176, 6.4, 2.2, AB + V(0, 2.3, 27.1), 44, 0), (101.0, AB + V(0, 0, 27), 190, 6.0, 2.3, AB + V(0, 2.3, 27.1), 44, -2)), "abu_", tuple(AB + V(0, 0, 27)), 14, .14),
    bidik("lautan_", di(AB, (100.95, (1.0, 2.6, 34.0), (.6, 3.4, 22), 58, 2), (102.1, (4.6, 3.4, 32.0), (3.4, 4.0, 20), 60, 1), (103.3, (9.4, 4.6, 26.5), (6.8, 5.2, 14.5), 61, -1), (104.35, (12.4, 5.8, 21), (8.4, 6.4, 10), 61, -2)), "abu", tuple(AB + V(4, 0, 14)), 50, .04),
    bidik("ingat_", busur((104.3, IN + V(.6, 0, 0), 40, 6.2, 1.7, IN + V(.5, 1.35, 0), 50, -3), (105.8, IN + V(.6, 0, 0), 14, 5.4, 1.5, IN + V(.6, 1.45, 0), 48, 0), (107.2, IN + V(.6, 0, 0), -14, 5.8, 1.9, IN + V(.6, 1.55, 0), 48, 3)), "malam", tuple(IN), 14, .20),
    bidik("sahabat_", busur((107.15, AB + V(0, 0, -.3), 22, 2.4, 5.2, AB + V(0, .5, -.75), 46, -4), (108.3, AB + V(0, 0, -.3), 0, 2.6, 5.4, AB + V(0, .5, -.70), 47, 0), (109.6, AB + V(0, 0, -.3), -24, 4.0, 6.4, AB + V(0, .5, -.5), 50, 4)), "abu", tuple(AB), 12, .14),
    bidik("tutup_", busur((109.55, AB + V(0, 0, -1.2), -30, 2.9, 3.7, AB + V(.45, .75, -1.25), 47, -3), (110.3, AB + V(0, 0, -1.2), -14, 2.7, 3.5, AB + V(.30, .75, -1.3), 46, 0), (111.1, AB + V(0, 0, -1.2), 2, 3.0, 3.3, AB + V(.35, .85, -1.3), 47, 2)), "abu", tuple(AB), 12, .16),
    bidik("panji_", busur((111.05, AB + V(-3.2, 0, -3.6), 34, 7.2, 1.2, AB + V(-3.2, 2.0, -3.4), 52, 3), (111.8, AB + V(-3.2, 0, -3.6), 12, 9.6, 1.1, AB + V(-2.6, 4.2, -3.6), 58, 0), (112.6, AB + V(-3.2, 0, -3.6), -14, 10.4, 1.0, AB + V(-2.5, 4.4, -3.6), 58, -3)), "abu", tuple(AB + V(-3, 0, -3)), 18, .10),
    bidik("tatap_", di(AB, (112.55, (-1.6, 2.0, 15.4), (-0.89, 3.16, 8.53), 58, -2), (113.4, (-0.6, 1.6, 16.2), (-0.42, 3.39, 8.4), 60, 0), (114.25, (0.6, 1.5, 16.8), (0.47, 3.22, 8.99), 60, 1)), "abu", tuple(AB + V(0, 0, 0)), 50, .04),
    bidik("akhir_", busur((114.2, AB + V(0, 0, 9), 160, 3.6, 2.4, AB + V(0, 2.55, 9), 44, 3), (115.4, AB + V(0, 0, 9), 182, 3.5, 2.2, AB + V(0, 2.55, 9), 44, 0), (116.4, AB + V(0, 0, 9), 202, 4.6, 1.9, AB + V(0, 2.6, 9.1), 47, -3)), "abu_", tuple(AB + V(0, 0, 9)), 16, .16),
    bidik("akhir2_", busur((116.36, AB + V(0, 0, 9), 296, 7.4, 1.4, AB + V(0, 2.9, 8.6), 56, -4), (117.4, AB + V(0, 0, 9), 330, 10.5, 2.2, AB + V(0, 4.7, 2), 62, -2), (118.5, AB + V(0, 0, 9), 350, 14, 3.0, AB + V(0, 6.9, -8), 64, 0), (119.85, AB + V(0, 0, 9), 358, 15.5, 3.4, AB + V(0, 7.7, -14), 64, 1)), "abu", tuple(AB + V(0, 0, 6)), 40, .02, ((116.5, 118.3),), ((116.40, 116.8),)),
)
ISI = {s.name: globals()[s.name] for s in SHOTS}


def animate(m, t):
    ISI[m.shot](m, waktu(m.shot, t - GESER[m.shot]))


CUES = [                                                                       # isyarat bawaan mesin; ski, wind, rumble tidak dipakai (terdengar seperti desis)
    (9.65, "pass"), (11.15, "pass"), (14.25, "thump"), (15.02, "thump"), (16.12, "thump"), (16.29, "thump"), (16.46, "thump"), (16.63, "thump"),
    (16.8, "thump"), (16.97, "thump"), (17.14, "thump"), (17.31, "thump"), (19.4, "thump"), (20.3, "thump"), (21.06, "pass"), (22.02, "crack"),
    (22.02, "thump"), (22.45, "step"), (22.58, "step"), (22.71, "step"), (22.84, "step"), (23.6, "thump"), (24.35, "step"), (24.43, "step"),
    (24.51, "step"), (24.59, "step"), (24.67, "step"), (24.75, "step"), (24.86, "pass"), (25.96, "thump"), (26.04, "crack"), (26.04, "thump"),
    (26.9, "crack"), (26.9, "thump"), (28.4, "click"), (28.86, "chime"), (28.86, "thump"), (31.32, "crack"), (31.32, "thump"), (40.54, "crack"),
    (40.54, "thump"), (42.76, "click"), (46.4, "crack"), (46.4, "thump"), (52.22, "chime"), (59.82, "chime"), (59.82, "thump"), (66.78, "thump"),
    (71.7, "click"), (73.55, "step"), (74.15, "step"), (75.3, "pass"), (75.65, "pass"), (76.0, "pass"), (76.4, "pass"), (76.75, "pass"),
    (77.66, "thump"), (78.08, "thump"), (78.52, "thump"), (79.42, "thump"), (80.27, "thump"), (83.35, "step"), (83.8, "step"), (84.2, "step"),
    (87.5, "chime"), (89.3, "chime"), (93.84, "crack"), (93.84, "thump"), (96.4, "step"), (96.65, "step"), (96.9, "step"), (99.65, "step"),
    (100.05, "step"), (100.45, "step"), (100.85, "step"), (101.25, "step"), (107.85, "click"), (111.2, "click"), (117.1, "crack"), (117.1, "thump"),
    (117.45, "thump"), (117.69, "thump"), (117.93, "thump"), (118.17, "thump"), (118.41, "thump"),
]


scene = Scene(length=119.9, fps=30, music=0.0, audio_start=0, shots=SHOTS, world=dunia, animate=animate, cast=tuple(K_.SPEC[k] for k in ("ren", "kaito", "guru", "lin")), shader=(Path(__file__).resolve().parent / "salju.glsl").read_text(encoding="utf-8"), cues=CUES)
