"""The Last War Between Ninja and Samurai (Part 2): jenderal oni, danau yang pecah, dan kekuatan baru dari api dan es yang bersatu. Cerita fiksi, serius, penuh aksi.
Tempat: danau beku (0,0,0), danau pecah (1000,0,0), jembatan malam (0,0,-1000), dunia iblis (0,0,1000)."""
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
from oni import *  # noqa: E402,F403
from tokoh import bicara  # noqa: E402
from scipy.interpolate import PchipInterpolator  # noqa: E402

SUNS.update(neraka=((-0.30, 0.42, 0.86), 0.55, 0.0), danau=((-0.35, 0.55, 0.76), 0.10, 0.52), danau_=((0.35, 0.55, -0.76), 0.10, 0.52), gugur=((-0.48, 0.42, 0.77), 0.62, 0.0), gugur_=((0.48, 0.42, -0.77), 0.62, 0.0), malam=((0.36, 0.55, 0.75), 0.0, 0.94), malam_=((-0.36, 0.55, -0.75), 0.0, 0.94), fajar=((0.62, 0.34, 0.70), 0.45, 0.30))
DN, PL, JB, DM = V(0, 0, 0), V(1000.0, 0, 0), V(0, 0, -1000.0), V(0, 0, 1000.0)
BARAT, TIMUR = -pi / 2, pi / 2


def bidik(nama, kunci, cahaya="noon", pusat=(0, 0, 0), lebar=30, sd=0.22, fast=(), rush=()):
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


def busur(*kunci, langkah=0.12):
    """Kamera mengitari pusat: (detik, pusat, sudut derajat, jarak, tinggi, titik lihat, lensa, miring). Sudut 0 = sisi +z, 90 = sisi +x."""
    k = np.array([np.r_[t, p, a, r, y, q, f, b] for t, p, a, r, y, q, f, b in kunci], float)
    h = PchipInterpolator(k[:, 0], k[:, 1:])
    hasil = []
    for t in np.linspace(k[0, 0], k[-1, 0], int((k[-1, 0] - k[0, 0]) / langkah) + 2):
        x = h(t)
        a = np.deg2rad(x[3])
        hasil.append((t, (x[0] + x[4] * sin(a), x[1] + x[5], x[2] + x[4] * cos(a)), tuple(x[6:9]), x[9], x[10]))
    return hasil


def di(z, *k):
    return [(t, tuple(z + V(*e)), tuple(z + V(*q)), f, *b) for t, e, q, f, *b in k]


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
ON = DN + V(0, 0, -22.0)                                                       # tempat jenderal oni berdiri
BESAR = 7.0
LAMBAT = dict(gada_=((17.9, 1), (19.45, 1), (19.58, .26), (20.25, .26), (20.4, 1), (22.5, 1)),
              panjat_=((36.3, 1), (38.80, 1), (38.92, .24), (39.42, .24), (39.55, 1.25), (41.0, 1.25)),
              tepis_=((40.3, 1), (40.62, 1), (40.72, .28), (41.12, .28), (41.25, 1.15), (43.5, 1.15)),
              tebas_=((89.4, 1), (90.10, 1), (90.22, .16), (91.02, .16), (91.14, 1.2), (93.5, 1.2)))


def pinggiran(m, c, torii_=True):
    """Bukit-bukit di sekeliling danau."""
    bukit_salju(m, c + V(0, -.4, -70), 44, 11.6, 3)
    for x, z, r, h, b in ((-120, -150, 90, 46, 5), (105, -165, 95, 54, 6), (-10, -210, 120, 70, 7), (190, -60, 80, 40, 8), (-195, -50, 85, 42, 9), (-150, 120, 80, 34, 12), (150, 125, 80, 36, 13)):
        bukit_salju(m, c + V(x, -2, z), r, h, b)
    pohon_mati(m, c + BUKIT + V(5.4, -.6, -3.2), 10.0, 2)
    pohon_mati(m, c + BUKIT + V(-7.5, -1.2, -5.0), 7.0, 5)
    if torii_:
        torii(m, c + BUKIT + V(0, -.7, -7.0), 1.35)


PUNCAK = V(62, 0, 66)                                                          # punggung bukit tempat seseorang mengamati


def dunia(m):
    bidang(m, DN, 330, DANAU)
    pinggiran(m, DN)
    bukit_salju(m, DN + PUNCAK + V(0, -1, 0), 40, 25, 31)
    # danau yang sama setelah pecah: permukaannya air, bongkah es digambar terpisah
    bidang(m, PL + V(0, -.55, 0), 330, AIR)
    pinggiran(m, PL)
    a = np.linspace(0, 2 * pi, 73)[None]                                       # es di kejauhan tidak ikut pecah
    R = np.array([79.0, 120.0, 200.0, 330.0])[:, None]
    q = np.stack((R * np.sin(a), 0 * R - .02 + 0 * a, R * np.cos(a)), 2) + PL
    if np.cross(q[1, 0] - q[0, 0], q[0, 1] - q[0, 0])[1] < 0:
        q = q[:, ::-1]
    m.add(q, DANAU, 0, np.broadcast_to(up, q.shape), q, False)
    # jembatan tempat kedua ayah bertemu
    bidang(m, JB + V(0, -3.2, 0), 330, DANAU)
    for s in (-1, 1):
        bukit_salju(m, JB + V(34 * s, -3.6, 0), 27, 4.6, 14 + s)
        bukit_salju(m, JB + V(62 * s, -3.6, -52), 40, 17, 17 + s)
    bukit_salju(m, JB + V(0, -4, -140), 90, 40, 21)
    jembatan_kayu(m, JB)
    for x, z, h, b in ((-17, -7, 8, 1), (-21, 5, 9, 3), (17, -8, 9, 4), (22, 4, 8, 6), (-28, -14, 10, 7), (29, -15, 11, 8)):
        pohon_mati(m, JB + V(x, .2, z), h, b)
    for x in (-13.6, 13.6):
        for z in (-3.4, 3.4):
            lentera(m, JB + V(x, .1, z), 1.0)
    dunia_iblis(m)


def dunia_iblis(m):
    """Dataran lava dan takhta raja iblis."""
    bidang(m, DM, 330, LAVA_T)
    r = np.random.default_rng(3).random((4, 46))
    for j in range(46):                                                        # duri batu raksasa di kejauhan
        a = 2 * pi * r[0, j]
        R = 70 + 90 * r[1, j]
        tanduk(m, DM + V(R * sin(a), -2, R * cos(a)), unit(V(.35 * (r[2, j] - .5), 1, .35 * (r[3, j] - .5))), V(.3 * (r[3, j] - .5), 0, 0), 18 + 34 * r[2, j], 4.5 + 3 * r[3, j], ARANG, 7, 9, .35)
    for j in range(7):                                                         # undakan takhta
        kotak(m, DM + TAKHTA + V(0, 1.1 + 2.2 * j, 1.8 * (6 - j) - 6), (46 - 4.6 * j, 2.2, 34 - 3.6 * j), CAT, ARANG if j % 2 else HITAM_, garis=.18)
    c = DM + TAKHTA + V(0, 15.4, -8)
    kotak(m, c + V(0, 9, -5.2), (17, 24, 2.4), CAT, HITAM_, garis=.2)
    for d in (-1, 1):
        kotak(m, c + V(8.6 * d, 3.6, 1.0), (2.8, 7.2, 12), CAT, HITAM_, garis=.2)
        for j in range(4):
            tanduk(m, c + V((3.0 + 2.6 * j) * d, 20 - 3.2 * j, -5.2), unit(V(.30 * d + .10 * j * d, 1, 0)), V(.12 * d, 0, 0), 13 - 1.6 * j, 1.3, BATA if j % 2 else ARANG, 7, 9, .16)
    tanduk(m, c + V(0, 20, -5.2), V(0, 1, 0), V(0, 0, 0), 17, 1.5, BATA, 7, 9, .16)


TAKHTA = V(0, 0, -62.0)
HITAM_ = NAVY


# ------------------------------------------------------------ es yang pecah menjadi bongkah
@lru_cache(None)
def _bongkah():
    """Petak-petak es segi enam yang bersela; pulau besar di tengah tempat Ren dan Kaito."""
    r = np.random.default_rng(19).random((5, 900))
    d = []
    n = 0
    for i in range(-13, 14):
        for j in range(-13, 14):
            x = 7.2 * (i + .5 * (j % 2)) + 1.0 * (r[0, n] - .5)
            z = 6.3 * j + 1.0 * (r[1, n] - .5)
            if np.hypot(x, z) > 5.5 and np.hypot(x, z) < 84:
                d.append((x, z, 4.05 + .25 * r[2, n], r[3, n], r[4, n]))
            n += 1
    d.append((0.0, 0.0, 7.4, .5, .5))
    return np.array(d)


def bongkah(m, T, u, bahan=231):
    """u 0..1: 0 = es utuh rapat, 1 = pecah dan terapung. Hasil: fungsi (x, z) -> letak dan miring bongkah terdekat."""
    d = _bongkah()
    N = len(d)
    jauh = np.hypot(d[:, 0], d[:, 1])
    w = np.clip(u * 1.6 - jauh / 130, 0, 1)
    f = 1 + .055 * w
    y = -.10 - w * (.10 + .20 * np.sin(1.1 * T + 9 * d[:, 3])) - .9 * w * (d[:, 4] > .86) * (jauh > 9)
    besar = np.where(jauh < 1, .22, 1.0)
    ax, az = w * besar * (.05 + .11 * d[:, 3]) * np.sin(.9 * T + 7 * d[:, 4]), w * besar * (.05 + .11 * d[:, 4]) * np.cos(.8 * T + 8 * d[:, 3])
    sisi = 7
    for i in range(N):
        c = PL + V(d[i, 0] * f[i], y[i], d[i, 1] * f[i])
        if np.linalg.norm(c - m.eye) > 95:
            continue
        a = 2 * pi * np.arange(sisi + 1) / sisi + 2 * d[i, 3]
        R = d[i, 2] * (1.06 - .15 * w[i]) * (1 + .09 * np.sin(3 * a + 6 * d[i, 4]) * w[i])
        A = roll(ax[i]) @ tilt(az[i])
        o = np.stack((R * np.sin(a), 0 * a, R * np.cos(a)), 1)
        lapis = [(.0, .10), (.93, .10), (1.0, .0), (.96, -.75), (.55, -1.0)]
        q = np.stack([o * k + V(0, h, 0) for k, h in lapis]) @ A.T + c
        n = np.stack([np.broadcast_to(V(0, 1, 0), o.shape), np.broadcast_to(V(0, 1, 0), o.shape), unit(o + V(0, 2.2, 0)), unit(o + 1e-6), unit(o - V(0, 2.0, 0))]) @ A.T
        b = np.dot(np.cross(q[1, 0] - q[0, 0], q[1, 1] - q[1, 0]), V(0, 1, 0)) > 0
        fl = (lambda z: z) if b else (lambda z: z[:, ::-1])
        m.add(fl(q[:3]), 232, 0, fl(n[:3]), None, False)
        m.add(fl(q[2:]), ES, 0, fl(n[2:]), None, False)
        if w[i] > .02 and np.linalg.norm(c - m.eye) < 60:
            m.add(fl(np.stack([o * k + V(0, h, 0) for k, h in ((.99, .085), (1.03, .01), (1.0, -.70))]) @ A.T + c)[:, ::-1], 3, 0, -fl(n[1:4])[:, ::-1], None, False)
    pusat = np.stack((d[:, 0] * f, y, d[:, 1] * f), 1)

    def di_atas(p):
        """Letak kaki di atas bongkah terdekat untuk titik-titik (N,3) relatif PL."""
        p = np.atleast_2d(np.asarray(p, float))
        i = np.argmin((p[:, None, 0] - d[None, :, 0]) ** 2 + (p[:, None, 2] - d[None, :, 1]) ** 2, 1)
        e = p - np.stack((d[i, 0], 0 * d[i, 0], d[i, 1]), 1)
        yy = pusat[i, 1] + .10 + e[:, 0] * np.sin(ax[i]) - e[:, 2] * np.sin(az[i])
        return np.stack((pusat[i, 0] + e[:, 0], yy, pusat[i, 2] + e[:, 2]), 1), w[i]
    return di_atas


# ------------------------------------------------------------ pasukan gabungan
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


def biksu_oni(m, T, o, yaw, s=1.0, retak_=.55, **k):
    """Biksu tanpa caping: tanduk sudah tumbuh, wajah manusianya mulai retak."""
    n0 = len(m.v)
    c, H = biksu(m, T, V(0, 0, 0), 0.0, 1.0, topi=False, **k)
    _tanduk_oni(m, c, H, 1.0)
    if k.get("lepas") is None:
        _retak_wajah(m, c, H, retak_)
    A = rot(yaw)
    for i in range(n0, len(m.v)):
        z = m.v[i] = np.array(m.v[i], "f4")
        z[:, :3] = s * z[:, :3] @ A.T + o
        z[:, 3:6] = z[:, 3:6] @ A.T
    return np.asarray(o, float) + s * (A @ c)


# ============================================================ 1. dua puluh ribu lawan satu
def serbu_(m, T):
    """Dari langit: dua pasukan menyerbu satu biksu tua yang bayangannya bertanduk."""
    langit_danau(m, T, ON, .05, .12)
    biksu_oni(m, T, ON, 0, 1.5, senyum=1.1, mata=.35)
    bayangan_oni(m, T, ON + V(0, .06, .3), V(-.30, 0, .95), 1.0, .75 + .10 * sin(2 * T), 2.6)
    sosok_oni(m, T, ON + V(0, 15, -9), 4.6 * (1 - .25 * ease(2.0, 3.6, T)), 1 - ease(2.3, 3.5, T))
    p, u = _acak(640, 13, 62, 61, -1.75, 1.75)
    R = np.linalg.norm(p, axis=1)
    p = p * (np.maximum(R - 6.2 * T, 6.5 + 7 * u) / R)[:, None]
    q = ON + p
    prajurit(m, q, hadap_ke(q, ON), "serbu", T, 0, np.where(p[:, 0] < 0, .9, .1))
    for j in range(6):
        a = -1.5 + .6 * j
        c = ON + (44 - 6.2 * T) * V(sin(a), 0, cos(a))
        if np.linalg.norm(c + V(0, 5, 0) - m.eye) > 12:
            panji_klan(m, c, T, int(sin(a) > 0), 9, 1.5, j)
    salju_perang(m, T, ON + V(0, 0, 6))


def senyum2(m, T):
    """Ia tetap tersenyum."""
    langit_danau(m, T, ON + V(0, 4, 3), .16)
    biksu_oni(m, T, ON, .15, 1.0, senyum=1.2, mata=.35, toleh=.10 * sin(1.3 * T))
    p, u = _acak(170, 26, 58, 62, -1.8, 1.8)
    R = np.linalg.norm(p, axis=1)
    p = p * (np.maximum(R - 6.2 * (T - 1.0), 7.5 + 6 * u) / R)[:, None]
    q = ON + p
    prajurit(m, q, hadap_ke(q, ON), "serbu", T, 3)
    salju_perang(m, T, ON + V(0, 0, 3), 90, 7)


def topeng2(m, T):
    """Ia melepas wajah manusianya seperti topeng."""
    langit_danau(m, T, ON + V(0, 4, 3), .18)
    u = ease(6.45, 7.25, T)
    v = ease(7.75, 8.35, T)
    o = lerp(V(0, 0, .02), V(-.80, -.45, .62), u) + V(0, -1.5 * v * v, .3 * v)
    R = rot(-.55 * u) @ tilt(.50 * u + .8 * v)
    pegang = V(0, 2.92, .30) + lerp(V(-.42, -.30, .42), o + R @ V(-.30, -.36, .20), 1.0 if T > 6.4 else 0)
    kiri = lerp(V(-.35, 1.55, .45), pegang, ease(5.95, 6.4, T))
    biksu_oni(m, T, ON, .10, 1.0, senyum=1.2, mata=.35, tangan=(tuple(kiri), (.52, 1.75, .42)), lepas=(o, R) if T > 6.42 else None)
    if T > 6.42:
        asap(m, ON + V(0, 2.9, -.1) + np.stack([V(.75 * sin(1.3 * j + T), .35 * cos(2.1 * j) + .25, -.55 + .1 * sin(j)) for j in range(9)]), .42 * u, .25 + .1 * np.sin(np.arange(9) + 3 * T), 1, 2)
    p, w = _acak(110, 11, 40, 63, -1.8, 1.8)
    q = ON + p
    prajurit(m, q, hadap_ke(q, ON), "siaga", T, 4)
    salju_perang(m, T, ON + V(0, 0, 3), 90, 7)


def debu_besar(m, T, c, t, r=16.0, n=20, warna=3, umur=1.9, benih=4):
    if 0 < t < umur:
        a = 2 * pi * np.arange(n) / n
        u = t / umur
        q = np.random.default_rng(benih).random((2, n))
        R = r * (1 - (1 - u) ** 2.4) * (.75 + .4 * q[0])
        p = c + np.stack((R * np.sin(a), 1.2 + 2.6 * u * (.6 + q[1]), R * np.cos(a)), 1)
        ok = np.linalg.norm(p - m.eye, axis=1) > 6
        asap(m, p[ok], ((1.5 + 2.6 * u) * (.7 + .5 * q[1]))[ok] * r / 16, .20 + .78 * u ** .8, warna, benih)


TUMBUH = 9.25


@lru_cache(None)
def _tumbuh():
    return Pelaku([(8.4, 0, 0, 0, 0), (15, 0, 0, 0, 0)], [(8.4, "lutut"), (9.0, "lutut"), (10.4, "jongkok"), (11.2, "siaga"), (11.7, "panggil"), (13.0, "panggil"), (13.6, "siaga"), (14.3, "siaga2")], "oni", BESAR)


def tumbuh(m, T):
    """Oni setinggi kastel, kulitnya besi hitam."""
    langit_danau(m, T, ON, .10 + .25 * denyut(11.5, 13.2, T) + .5 * max(0, 1 - 5 * abs(T - TUMBUH)), .12 + .20 * ease(9.2, 11, T))
    s = lerp(1.15, BESAR, ease(9.0, 11.5, T) ** 1.2)
    k = _tumbuh()
    k.s = s
    aum = denyut(11.55, 13.25, T)
    k.gambar(m, T, ON, ease(10.6, 11.4, T), dict(buka=aum, tunduk=-.35 * aum, mata=1.0))
    k.s = BESAR
    a = 2 * pi * np.arange(16) / 16
    h = np.arange(16) % 4
    asap(m, ON + np.stack((s * .62 * np.sin(a + .5 * T) * (1.2 - .1 * h), s * (.25 + .55 * h) * ease(8.7, 9.6, T), s * .62 * np.cos(a + .5 * T) - .3 * s), 1), .42 * s * (1 - .75 * ease(11.2, 13.0, T)), .12 + .80 * ease(10.8, 12.8, T), 1, 5)
    debu_besar(m, T, ON, T - TUMBUH, 20, 22, 3)
    gelombang(m, ON, 1 + 24 * max(0, T - TUMBUH), 3.0, .08 + .75 * max(0, T - TUMBUH), 0)
    gelombang(m, ON, 2 + 30 * max(0, T - 11.75), 2.2, .10 + .9 * max(0, T - 11.75), 3)
    p, u = _acak(260, 11, 52, 63, -1.8, 1.8)
    dorong = 9 * ease(9.25, 9.95, T) * np.exp(-(np.linalg.norm(p, axis=1) - 11) / 14)
    q = ON + p + lawan(p.copy(), V(0, 0, 0)) * dorong[:, None]
    q[:, 1] += 2.2 * dorong / 9 * denyut(9.25, 9.95, T)
    prajurit(m, q, hadap_ke(q, ON), np.where((dorong > 2.5) & (T < 10.3), "terbang", "siaga"), T, 4)
    bara_api(m, T, ON + V(0, 0, 3), 14, 90, 22, .4, 8, 0, .13)
    salju_perang(m, T, ON + V(0, 0, 12), 120, 12, .25)


# ============================================================ 2. tidak ada yang mempan
def pasang_barisan(m, T, jenis="siaga", n=250, r0=13, r1=52, benih=64, kosong=0.0):
    p, u = _acak(n, r0, r1, benih, -2.0, 2.0)
    q = ON + p
    if kosong:                                                                 # lorong kosong menuju Ren dan Kaito
        ok = np.abs(q[:, 0]) > kosong
        q = q[ok]
    prajurit(m, q, hadap_ke(q, ON), jenis, T, 7)


@lru_cache(None)
def _kebal():
    return Pelaku([(14.0, 0, 0, 0, 0), (16.7, 0, 0, 0, 0), (17.4, 0, 0, 1.5, .1), (18.4, 0, 0, 1.5, 0)], [(14.0, "siaga2"), (15.2, "siaga"), (16.4, "siaga2"), (16.75, "panggil"), (17.2, "siaga"), (18.4, "siaga")], "oni", BESAR)


def kebal_(m, T):
    """Api samurai membakarnya, es ninja membekukannya. Tidak satu pun goresan."""
    langit_danau(m, T, ON + V(0, 9, 4), .22 + .15 * denyut(14.4, 15.5, T), .25)
    pasang_barisan(m, T, "acung" if T < 16.6 else "siaga")
    api, es = ease(14.75, 15.15, T) * (1 - ease(15.6, 16.0, T)), ease(15.95, 16.35, T) * (1 - ease(16.68, 16.8, T))
    r = dict(panas=.40 * api, bara=1.2 * api) if T < 15.95 else dict(beku=.80 * es, salju=1.25 * es)
    _kebal().gambar(m, T, ON, 1.0, dict(r, buka=.5 * denyut(16.7, 17.7, T), mata=.85))
    dada = ON + V(0, 10.5, 3.2)
    for j, x in enumerate((-19, -14, -9, -23)):                                # semburan api dari barisan samurai
        t = T - 14.45 - .06 * j
        if 0 < t < 1.45:
            semburan(m, T, ON + V(x, 1.8, 13 + 1.5 * j), dada + V(.10 * x, -2 + 1.5 * j, 0), ease(0, .40, t) * (1 - ease(1.15, 1.45, t)), 0, 1.55, 15)
    for j, x in enumerate((19, 14, 9, 23)):                                    # tombak es dari barisan ninja
        for i in range(5):
            t = (T - 15.62 - .05 * j - .13 * i) / .42
            if 0 < t < 1:
                a, b = ON + V(x, 1.8, 13 + 1.5 * j), dada + V(.10 * x, -3 + 1.6 * i, 0)
                D = unit(b - a + V(0, 5 - 10 * t, 0))
                kristal(m, lerp(a, b, t) + V(0, 6 * t * (1 - t), 0), D, 2.6, .34, 0, .05)
    if T > 16.74:                                                              # es rontok saat ia merentangkan tangan
        t = T - 16.74
        pecah(m, ON + V(0, 10, 2), t, 90, 20, 110, 1.3, (0, 2, 6), 1.8, (UBAN, KERTAS, LANGIT))
        percik(m, ON + V(0, 10, 3), t, 90, 20, 4, 4, 1.1, .28, 8)
    uap(m, T, ON + V(0, 2, 2), 9, 14, .55 * denyut(15.7, 17.9, T), 6, 2.0, 12)
    bara_api(m, T, ON + V(0, 0, 3), 14, 70, 18, .4, 8, 0, .12)
    salju_perang(m, T, ON + V(0, 0, 12), 100, 12, .25)


HANTAM1 = 19.62


@lru_cache(None)
def _gada():
    return Pelaku([(17.8, 0, 0, 1.5, 0), (18.9, 0, 0, 1.0, -.25), (19.45, 0, 0, 1.5, -.1), (19.8, 0, 0, 3.2, .15), (20.6, 0, 0, 3.4, .25), (24.2, 0, 0, 3.4, .1)],
                  [(17.8, "siaga"), (18.65, "a_sapu"), (19.42, "a_sapu"), (19.66, "t_sapu"), (19.95, "l_sapu"), (21.0, "l_sapu"), (21.9, "siaga"), (22.9, "siaga2"), (24.2, "siaga2")], "oni", BESAR)


@lru_cache(None)
def _korban():
    p, u = _acak(330, 8, 38, 65, -1.25, 1.25)
    a = np.arctan2(p[:, 0], p[:, 2])
    mulai = HANTAM1 - .10 * a / 1.25 + .006 * np.linalg.norm(p, axis=1)       # sapuan dari kanan ke kiri
    r = np.random.default_rng(12).random((3, len(p)))
    R = np.linalg.norm(p, axis=1)
    kena = R < 29
    v = np.stack((np.sin(a) * (11 + 9 * r[0]) - 9, 13 + 13 * r[1], np.cos(a) * (13 + 11 * r[2]) + 3), 1) * np.clip(1.35 - R / 60, .5, 1.2)[:, None]
    return p, mulai, v, kena, u


def korban(m, T, lorong=False):
    """Seribu prajurit terlempar melintasi danau."""
    p, mulai, v, kena, u = _korban()
    t = np.where(kena, np.maximum(0, T - mulai), 0)
    g = 15.0
    habis = 2 * v[:, 1] / g
    w = np.minimum(t, habis)
    q = p + v * w[:, None] - np.stack((0 * w, .5 * g * w * w, 0 * w), 1)
    geser = np.where(t > habis, 1 - np.exp(-2.6 * np.maximum(0, t - habis)), 0) * 3.0
    q = q + unit(v * V(1, 0, 1)) * geser[:, None]
    q[:, 1] = np.maximum(0, q[:, 1])
    ok = (np.abs(q[:, 0]) > 5.5) | (q[:, 2] < 14) if lorong else np.ones(len(q), bool)
    jenis = np.where(t <= 0, "siaga", np.where(t < habis, "terbang", "tumbang"))
    yaw = hadap_ke(ON + p, ON) + np.where((t > 0) & (t < habis), 5 * t * (u - .5) * 2, 0)
    prajurit(m, (ON + q)[ok], yaw[ok], jenis[ok], T, 9, u[ok])
    return ON + q, t, habis


def gada_(m, T):
    """Satu ayunan gada."""
    langit_danau(m, T, ON + V(0, 5, 8), .14 + .5 * max(0, 1 - 6 * abs(T - HANTAM1)), .25)
    _gada().gambar(m, T, ON, 1.0, dict(buka=.8 * denyut(19.2, 20.6, T), mata=1.0))
    korban(m, T)
    z = _gada().letak(HANTAM1)
    sabet(m, V(17, 1.5, 4), V(-17, 2.5, 8), ON + z[:3] + V(0, 3.0, 2), HANTAM1 - .20, HANTAM1 + .12, T, 0, 3.6, .75, 21)
    t = T - HANTAM1
    if t > 0:
        c = ON + V(0, .3, 14)
        gelombang(m, c, 2 + 40 * t, 3.4, .06 + .9 * t, 3)
        debu_besar(m, T, c, t, 22, 22, 3, 1.8, 9)
        pecah(m, c + V(0, 1, 0), t, 70, 24, 120, 1.4, (-4, 9, 8), 2.0, (UBAN, KERTAS, LANGIT))
        percik(m, c + V(0, 2, 0), t, 110, 26, 14, 0, 1.2, .30, 9)
    salju_perang(m, T, ON + V(0, 0, 14), 110, 13, .3)


def jatuh_(m, T):
    """Mereka berjatuhan di sekitar Ren dan Kaito; oni berdiri tanpa lecet."""
    langit_danau(m, T, DN + V(0, 5, 0), .12, .25)
    _gada().gambar(m, T, ON, 1.0, dict(mata=.8, buka=.15))
    q, t, h = korban(m, T, True)
    rebah_dua(m, T, (.12, .12), 1, sedih=(.5, .5))
    baru_ = (t > h) & (t < h + .5)
    for c in q[baru_][:26]:
        debu(m, c, float(.3), 1.0, 4, .8, .30)
    r = np.random.default_rng(21).random((4, 26))                              # pedang-pedang tertancap di es
    for j in range(26):
        t0 = 21.5 + 1.9 * r[0, j]
        p = DN + V(-15 + 30 * r[1, j], 0, -12 + 20 * r[2, j])
        if np.hypot(p[0], p[2]) < 3.4:
            continue
        y = max(0, 26 * (t0 - T))
        D = unit(V(.5 * (r[3, j] - .5), -1, .4 * (r[0, j] - .5)))
        if y < 24:
            bilah_api(m, p + V(0, 1.55 + y, 0), D, T, .0) if j % 2 else bilah_es(m, p + V(0, 1.45 + y, 0), D, T, .0)
        if 0 < T - t0 < .5:
            percik(m, p + V(0, .1, 0), T - t0, 8, 4, j, 3, .4, .05, 4)
    salju_perang(m, T, DN, 120, 10, .2)


# ============================================================ 3. jembatan dua ayah
AYAH = (dict(kumis=True, rambut=BESI), dict(kumis=True, rambut=NAVY))


def malam_jembatan(m, T, pusat, cahaya=.25):
    suasana(m, T, pusat, cahaya)
    kubah(m, 2)
    bulan_(m, (.10, .34, -.94), 27)
    salju_turun(m, T, JB + V(0, 0, 2), 11, 130, .10, 11, 7, .6)


def gulungan(m, c, tali_=1.0):
    """Perjanjian damai, diikat tali merah."""
    m.rod(c + V(-.26, 0, 0), c + V(.26, 0, 0), .085, CAT, KERTAS, 11)
    m.rod(c + V(-.26, 0, 0), c + V(.26, 0, 0), .108, 3, 0, 11)
    for x in (-.29, .29):
        bola(m, c + V(x, 0, 0), V(.045, .075, .075), CAT, garis=.012, v=EMAS, n=9, b=7)
    m.rod(c + V(-.035, 0, 0), c + V(.035, 0, 0), .105, CAT, MERAH, 11)
    for d in (-1, 1):
        m.rod(c + V(0, -.06, .09), c + V(.10 * d, -.30, .10), .020, CAT, MERAH, 5)


def janji_(m, T):
    """Dua ayah bertemu di jembatan untuk mengakhiri perang."""
    malam_jembatan(m, T, JB + V(0, 5.2, 3.2), .34)
    c = JB + V(0, 2.2, .2)
    bungkuk = denyut(23.95, 24.95, T)
    ulur = ease(24.8, 25.35, T)
    for i, (g, d) in enumerate((("ren", -1), ("kaito", 1))):
        v = SIKAP["tegak"].copy()
        yaw = -d * pi / 2 + d * .38
        o = c + V(1.22 * d, 0, 0)
        A = rot(yaw)
        v[3] = .10 + .62 * bungkuk
        pegang = A.T @ (c + V(.24 * d, 1.72, .42) - o)
        v[12:15] = lerp(v[12:15], pegang, ulur)
        v[15:18] = lerp(v[15:18], pegang + V(.10, -.06, .02), ulur)
        sosok(m, T, g, o, yaw, v, 1.0, 0, 0, 0.0, dict(AYAH[i], marah=0.0, senyum=.55 * ease(25.0, 25.7, T), mata=.9, alis=.1, tali=0, tunduk=.10))
    if ulur > .05:
        gulungan(m, c + V(0, lerp(1.35, 1.74, ulur), .46))


def tawa_(m, T):
    """Oni tertawa."""
    langit_danau(m, T, ON + V(0, 20, 6), .20 + .05 * sin(20 * T), .25)
    k = .30 + .45 * abs(sin(11 * T))
    sosok(m, T, "oni", ON + V(0, .15 * abs(sin(11 * T)), 3.4), .10, "tegak", BESAR, 0, 0, 0.0, dict(buka=k, mata=.55, tunduk=-.12 + .10 * abs(sin(11 * T)), toleh=.12 * sin(2 * T)))
    bara_api(m, T, ON + V(0, 13, 6), 7, 50, 12, .4, 8, 0, .10)


def bayang_(m, T):
    """Biksu di ujung jembatan; bayangannya yang bertanduk menutupi kedua ayah."""
    u = ease(27.9, 29.4, T)
    malam_jembatan(m, T, JB + V(0, 5.0, 2.0), .30 * (1 - .8 * u))
    c = JB + V(0, 2.2, 0)
    for i, (g, d) in enumerate((("ren", -1), ("kaito", 1))):
        b = ease(27.85, 28.4, T)
        o = c + V(-1.0 + .3 * d, 0, 1.22 * d)
        v = lerp(SIKAP["tegak"], SIKAP["siaga2"], b).copy()
        v[12:18] = lerp(np.array([-.30, 1.5, .45, .30, 1.5, .45]), np.array([-.55, 1.75, .40, .55, 1.75, .40]), b)
        sosok(m, T, g, o, lerp(-d * 0 + (0 if d < 0 else pi), pi / 2, b), v, 1.0, 0, 0, 0.0, dict(AYAH[i], marah=.1, sedih=.5 * b, senyum=-.4 * b, mata=.9 + .4 * b, tali=0))
    x = lerp(7.6, 6.6, u)
    p = JB + V(x, Y_JEMB(x), 0)
    biksu(m, T, p, -pi / 2, 1.0, senyum=1.2, mata=.35, tunduk=.05)
    # bayangan merayap sepanjang lengkung jembatan
    n0 = len(m.v)
    bayangan_oni(m, T, V(0, 0, 0), V(-1, 0, 0), 1.0, u, 1.0)
    for i in range(n0, len(m.v)):
        z = m.v[i] = np.array(m.v[i], "f4")
        z[:, 0] = x + z[:, 0] * lerp(.35, 1.75, u)
        z[:, 2] *= .95
        z[:, 1] = 2.2 * (1 - (z[:, 0] / 12.0) ** 2) + .03
        z[:, :3] += JB


# ============================================================ 4. dua orang sekarat bangkit
def mata_(m, T):
    """Ren mendengarnya. Kaito juga."""
    langit_danau(m, T, DN + V(0, 3, 0), .14, .16)
    a, b = ease(29.95, 30.15, T), ease(30.9, 31.08, T)
    rebah_dua(m, T, (lerp(.12, 1.05, a), lerp(.12, 1.05, b)), 1, sedih=(.2 * (1 - a), .2 * (1 - b)), marah=.95 * ease(30.1, 30.5, T), senyum=-.6)
    pedang_jatuh(m, T, .2)
    jejak_akhir(m, T, .30)
    p, u = _acak(70, 9, 26, 66)
    prajurit(m, DN + p, hadap_ke(DN + p, ON), "tumbang", T, 11)
    salju_turun(m, T, DN, 8, 150, .10, 8, 32, .5)


JAUH = 1.15


@lru_cache(None)
def _bangkit():
    ren = Pelaku([(31.4, -JAUH, 0, .3, pi), (33.6, -JAUH, 0, .1, pi), (33.9, -JAUH, 0, -.2, pi), (34.6, -1.3, 0, -2.4, pi), (36.6, -1.7, 0, -11.5, pi), (37.0, -2.4, 0, -13.2, pi)],
                 [(31.4, "jongkok"), (31.9, "lutut"), (32.5, "lutut"), (33.0, "limbung"), (33.5, "tegak"), (33.8, "a_pukul"), (34.05, "lari"), (36.6, "lari")], "ren")
    kai = Pelaku([(31.4, JAUH, 0, .5, pi), (33.6, JAUH, 0, .3, pi), (34.05, JAUH, 0, .0, pi), (34.7, 1.3, 0, -2.2, pi), (36.6, 1.7, 0, -11.0, pi), (37.0, 2.4, 0, -12.8, pi)],
                 [(31.4, "jongkok"), (32.1, "lutut"), (32.7, "lutut"), (33.2, "limbung"), (33.65, "tegak"), (33.95, "a_pukul2"), (34.2, "lari"), (36.6, "lari")], "kaito")
    return ren, kai


TEKAD = (dict(marah=.95, senyum=-.6, mata=1.0, buka=.15), dict(marah=.9, senyum=-.6, mata=.95, buka=.12))


def _latar_oni(m, T, sikap="siaga2", r=None, lorong=5.0):
    langit_danau(m, T, DN + V(0, 5, -4), .12, .25)
    sosok(m, T, "oni", ON + V(0, .10 * sin(2 * T), 1.5), 0, sikap, BESAR, 0, 0, 1.0, r or dict(mata=.7, buka=.15 + .1 * sin(5 * T), tunduk=.10))
    pasang_barisan(m, T, "tumbang", 170, 14, 50, 67, lorong)
    salju_perang(m, T, DN + V(0, 0, -4), 120, 10, .22)


def bangkit_(m, T):
    """Dua orang yang sekarat berdiri lagi."""
    _latar_oni(m, T)
    for k, r in zip(_bangkit(), TEKAD):
        k.gambar(m, T, DN, 0.0, r)
    pedang_jatuh(m, T, .1)
    jejak_akhir(m, T, .25)


def lari_(m, T):
    """Tanpa sihir, tanpa pedang, mereka tetap menyerbu."""
    _latar_oni(m, T, SIKAP["siaga2"] if T < 35.7 else lerp(SIKAP["siaga2"], SIKAP["a_atas"], ease(35.7, 36.4, T)))
    for k, r in zip(_bangkit(), TEKAD):
        o, *_ = k.gambar(m, T, DN, 0.0, dict(r, buka=.8 * denyut(35.4, 36.9, T) + .1))
        if T > 34.3 and int(T * 30) % 1 == 0:
            for j in range(3):
                debu(m, DN + k.letak(T - .12 * j)[:3], .12 * j + .05, .7, 4, .5, .35)


# ------------------------------------------------------------ memanjat lengan oni
def _ubah(dasar, **k):
    v = SIKAP[dasar].copy()
    for a, b in k.items():
        i, j = dict(pinggul=(0, 3), condong=(3, 5), puntir=(5, 6), kiri=(12, 15), kanan=(15, 18), arah=(18, 21))[a]
        v[i:j] = b
    return v


SIKAP.update(tangan_a=_ubah("tegak", kiri=(-1.25, 2.55, -.10), puntir=.55, condong=(-.08, -.10)), tangan_b=_ubah("tegak", kiri=(.20, 2.75, 1.30), puntir=-.55, condong=(.14, .08)), tangan_c=_ubah("tegak", kiri=(.95, 2.15, .75), puntir=-.95, condong=(.18, .10)))


@lru_cache(None)
def _oni_panjat():
    return Pelaku([(36.2, 0, 0, 1.5, 0), (36.95, 0, 0, 2.0, 0), (38.6, 0, 0, 2.0, 0), (40.3, 0, 0, 2.0, 0), (43.2, 0, 0, 2.0, 0)],
                  [(36.2, "a_atas"), (36.68, "a_atas"), (36.94, "t_atas"), (37.9, "t_atas"), (38.6, "tegak"), (39.7, "tegak"), (40.3, "tangan_a"), (40.56, "tangan_a"), (40.74, "tangan_b"), (41.05, "tangan_c"), (42.0, "tegak"), (43.2, "siaga")], "oni", BESAR)


@lru_cache(None)
def _titik_oni(q):
    """Letak genggaman, arah gada, dan kepala oni pada detik q/30."""
    from engine.core import Mesh
    s = Mesh()
    s.eye = V(0, 0, 60.0)
    T = q / 30
    o, a, D = _oni_panjat().gambar(s, T, V(0, 0, 0), 1.0, {})
    v = np.array(_oni_panjat().v(T), float)
    B = rot(v[5] * .45) @ roll(v[4]) @ tilt(v[3])
    H = rot(v[5] * .15) @ roll(v[4] * .4) @ tilt(float(np.clip(v[3], -.8, .8)) * .45)
    kep = v[:3] + V(0, .06, 0) + B @ V(0, 1.42, .16) + H @ V(0, .34, .10)
    z = _oni_panjat().letak(T)
    dun = lambda p: BESAR * (rot(z[3]) @ (p - V(0, 1.35, 0)) + V(0, 1.35, 0)) + z[:3]
    bahu = v[:3] + V(0, .06, 0) + B @ rot(v[5] * .55) @ V(.64, 1.30, 0)
    return a, D, dun(kep), dun(bahu), rot(z[3]) @ H @ V(0, 0, 1)


def titik_oni(T):
    a, b = _titik_oni(int(np.floor(T * 30))), _titik_oni(int(np.floor(T * 30)) + 1)
    f = T * 30 - np.floor(T * 30)
    return [lerp(x, y, f) for x, y in zip(a, b)]


@lru_cache(None)
def _panjat():
    """Jalur dua sahabat: menghindar, naik ke gada, berlari di lengan, melompat ke wajah. Dihitung relatif ON."""
    G = DN - ON
    def jalan(d, tunda):
        k = []
        for T in np.arange(36.3, 40.71, 1 / 30):
            a, D, kep, bahu, depan = titik_oni(T)
            u = T - tunda
            naik = V(0, .38 * BESAR * .33 + .35, 0)
            if u < 36.75:
                p = G + V(1.6 * d, 0, -11.2 - 4.6 * (u - 36.4))
            elif u < 37.25:                                                    # menghindar ke samping lalu melompat
                w = (u - 36.75) / .5
                a, D, *_ = titik_oni(max(T, tunda + 37.25))
                p = lerp(G + V(1.6 * d, 0, -12.8), a + D * 1.9 * BESAR * .9 + naik, ease(0, 1, w)) + V(2.6 * d * sin(pi * w), 4.2 * sin(pi * w), 0)
            elif u < 37.75:
                p = lerp(a + D * 1.9 * BESAR * .9, a, (u - 37.25) / .5) + naik
            elif u < 38.35:
                p = lerp(a, bahu, ease(0, 1, (u - 37.75) / .6)) + naik + V(0, .5 * sin(pi * (u - 37.75) / .6), 0)
            else:
                t = (38.95, 39.42)[int(d > 0)] - tunda * 0
                muka = kep + depan * (.52 * BESAR + .75) + V(.24 * d * BESAR, -.9, 0)
                if T < t:
                    w = np.clip((T - (38.35 + tunda)) / (t - 38.35 - tunda), 0, 1)
                    p = lerp(bahu + naik, muka, w ** .9) + V(.9 * d, 3.0, 1.4) * sin(pi * w)
                else:
                    w = (T - t)
                    p = muka + depan * 1.4 * (1 - np.exp(-5 * w)) + V(.7 * d, .9, 0) * (1 - np.exp(-4 * w)) + V(0, .15 * sin(6 * w), 0)
            k.append((T, *p))
        return k
    h = []
    for d, tunda, g in ((-1, 0.0, "ren"), (1, .13, "kaito")):
        j = jalan(d, tunda)
        t = np.array([q[0] for q in j])
        p = np.array([q[1:] for q in j])
        kep = np.array([titik_oni(T)[2] for T in t])
        yaw = np.unwrap(np.arctan2(kep[:, 0] - p[:, 0], kep[:, 2] - p[:, 2]))
        salto = np.where(t < 36.75 + tunda, 0, -2 * pi * np.array([ease(36.8 + tunda, 37.2 + tunda, x) for x in t]))
        if d > 0:
            salto = salto - 2 * pi * np.array([ease(38.55, 39.25, x) for x in t])
        jalur = [(a, *b, c, e) for a, b, c, e in zip(t, p, yaw, salto)]
        q = (38.95, 39.42)[int(d > 0)]
        w = tunda
        x = "pukul" if d < 0 else "tendang"
        sikap = [(36.3, "lari"), (36.66 + w, "lari"), (36.78 + w, "jongkok"), (36.92 + w, "gulung"), (37.10 + w, "gulung"), (37.26 + w, "jongkok"), (37.38 + w, "lari"), (38.25 + w, "lari"), (38.36 + w, "jongkok"), (38.55 + w, "udara"), (q - .16, "a_" + x), (q - .07, "a_" + x), (q + .02, "t_" + x), (q + .22, "t_" + x), (q + .42, "udara"), (40.7, "udara")]
        h.append(Pelaku(jalur, sikap, g))
    return h


KENA = (38.97, 39.44)



def panjat_(m, T):
    """Mereka berlari menaiki gada dan lengannya, lalu menghantam wajahnya."""
    langit_danau(m, T, ON + V(0, 12, 6), .16 + .4 * max(0, 1 - 7 * abs(T - 36.96)), .25)
    kena = sum(np.exp(-9 * (T - q)) if T > q else 0 for q in KENA)
    _oni_panjat().gambar(m, T, ON, 1.0, dict(mata=1.0 - .3 * kena, buka=.3 * kena, toleh=.10 * kena * (1 if T < 39.3 else -1), tunduk=-.10 * kena))
    for k, r in zip(_panjat(), TEKAD):
        k.gambar(m, T, ON, 0.0, dict(r, buka=.5))
    pasang_barisan(m, T, "tumbang", 150, 20, 54, 67)
    a, D, *_ = titik_oni(36.97)
    c = (ON + a + D * 2.0 * BESAR) * V(1, 0, 1)
    t = T - 36.95
    if t > 0:
        gelombang(m, c, 1 + 24 * t, 2.4, .08 + 1.0 * t, 3)
        debu_besar(m, T, c, t, 11, 16, 3, 1.4, 12)
        pecah(m, c + V(0, .5, 0), t, 46, 15, 130, 1.0, (0, 8, 2), 1.7, (UBAN, KERTAS, LANGIT))
    for i, q in enumerate(KENA):
        if 0 < T - q < .8:
            p = _panjat()[i].letak(q)[:3] + ON + V(0, 2.0, 0) - .8 * titik_oni(q)[4]
            percik(m, p, T - q, 46, 12, 5 + i, 3, .7, .12, 6)
            gelombang(m, p - V(0, .6, 0), .4 + 12 * (T - q), 1.2, .1 + 1.6 * (T - q), 3)
            if T - q < .09:
                kilau(m, p + unit(m.eye - p), 1.9 * (1 - (T - q) / .09), m.eye, i)
    salju_perang(m, T, ON + V(0, 6, 10), 110, 11, .3)


@lru_cache(None)
def _tepis():
    """Disapu tangan raksasa, terlempar melintasi langit, lalu meluncur di es."""
    G = DN - ON
    h = []
    for i, (d, g) in enumerate(((-1, "ren"), (1, "kaito"))):
        p0 = _panjat()[i].letak(40.62)
        q = 40.70 + .05 * i
        akhir = G + V(4.0 * d + 1.0, 0, 8.0 + 3.0 * i)
        k = [(40.2, *p0[:3], p0[3], 0, 0), (q, *p0[:3], p0[3], 0, 0)]
        for w in np.linspace(.08, 1, 12):
            p = lerp(p0[:3], akhir, w) + V(0, 5.0 * w * (1 - w) * 1.6 - (p0[1]) * (w * w - w), 0)
            k.append((q + 1.25 * w, p[0], max(0, p[1]), p[2], p0[3] + 7 * w, -12.0 * w, 0))
        sb = k[-1]
        k += [(q + 1.62, akhir[0] + .7 * d, 0, akhir[2] + 3.4, p0[3] + 8.2, -12.566, 0), (q + 2.6, akhir[0] + .9 * d, 0, akhir[2] + 4.2, p0[3] + 8.4, -12.566, 0)]
        h.append(Pelaku(k, [(40.2, "udara"), (q - .04, "udara"), (q + .06, "kena"), (q + .5, "kena"), (q + .8, "gulung"), (q + 1.2, "kena"), (q + 1.7, "lutut"), (q + 2.6, "limbung")], g))
    return h


def tepis_(m, T):
    """Ia menyapu mereka dari langit."""
    langit_danau(m, T, ON + V(0, 10, 10), .14 + .3 * max(0, 1 - 6 * abs(T - 40.72)), .25)
    _oni_panjat().gambar(m, T, ON, 1.0, dict(mata=.8, buka=.35 * denyut(40.4, 41.6, T)))
    for k, r in zip(_tepis(), TEKAD):
        k.gambar(m, T, ON, 0.0, dict(r, marah=.3, sedih=.6, mata=1.1, buka=.6))
    if T > 40.72:
        gelombang(m, ON + V(0, 18, 8), 1 + 22 * (T - 40.72), 3.0, .1 + 1.5 * (T - 40.72), 3)
    for i, k in enumerate(_tepis()):
        t = T - (41.95 + .05 * i)
        c = ON + k.letak(41.95 + .05 * i)[:3]
        if t > 0:
            debu_besar(m, T, c, t, 5, 11, 3, 1.1, 15 + i)
            pecah(m, c + V(0, .3, 0), t, 30, 9, 140 + i, .7, (0, 6, 4), 1.5, (UBAN, KERTAS, LANGIT))
            gelombang(m, c, .6 + 11 * t, 1.2, .1 + 1.3 * t, 3)
    pasang_barisan(m, T, "tumbang", 150, 20, 54, 67, 6.5)
    salju_perang(m, T, ON + V(0, 4, 14), 110, 12, .3)


# ============================================================ 5. danau pecah
PECAH = 43.98


@lru_cache(None)
def _hantam():
    return Pelaku([(42.8, 0, 0, 1.0, 0), (43.5, 0, 0, .4, 0), (44.0, 0, 0, 1.6, 0), (47.5, 0, 0, 1.6, 0)], [(42.8, "siaga"), (43.25, "a_atas"), (43.74, "a_atas"), (43.98, "t_atas"), (45.2, "l_atas"), (46.2, "siaga"), (47.5, "siaga2")], "oni", BESAR)


@lru_cache(None)
def _penumpang():
    p, u = _acak(300, 11, 62, 71)
    ok = p[:, 2] > -17
    p, u = p[ok], u[ok]
    return p, u


def tangan_ke(v, o, yaw, s, p, kanan=True):
    """Arahkan satu tangan tepat ke titik dunia p."""
    v[(15 if kanan else 12):(18 if kanan else 15)] = rot(yaw).T @ ((np.asarray(p, float) - o) / s)
    return v


def di_danau_pecah(m, T, u, cahaya=.12, glint=.25, oni_=True, orang=True, sikap="siaga2"):
    langit_danau(m, T, PL + V(0, 5, -4), cahaya, glint)
    di_atas = bongkah(m, T, u)
    if oni_:
        sosok(m, T, "oni", PL + ON + V(0, .10 * sin(2 * T), 1.6), 0, sikap, BESAR, 0, 0, 1.0, dict(mata=.75, buka=.12))
    if orang:
        p, w = _penumpang()
        q, ww = di_atas(p)
        r = np.random.default_rng(8).random((2, len(p)))
        jatuh = (r[0] > .52) & (ww > .4)                                       # sebagian tergelincir ke air
        t = np.clip((u - .55) * 2.2 - r[1] * .8, 0, 1) * jatuh
        q = q + unit(p * V(1, 0, 1)) * (3.4 * t)[:, None] - np.stack((0 * t, 2.0 * t + .15 * np.sin(3 * T + 9 * r[1]) * t, 0 * t), 1)
        jenis = np.where(t > .3, "terbang", np.where(ww > .3, "tumbang", "siaga"))
        prajurit(m, PL + q, 6.28 * w, jenis, T, 13)
    return di_atas


def hantam_(m, T):
    """Gadanya menghantam danau, dan esnya pecah."""
    t = T - PECAH
    u = .40 * ease(PECAH, 44.5, T) + .60 * ease(44.4, 45.6, T)
    langit_danau(m, T, PL + V(0, 5, -4), .12 + .7 * max(0, 1 - 5 * abs(t - .03)), .25)
    di_atas = bongkah(m, T, u)
    _hantam().gambar(m, T, PL + ON, 1.0, dict(buka=.9 * denyut(43.5, 44.8, T)))
    p, w = _penumpang()
    q, ww = di_atas(p)
    R = np.linalg.norm(p - (ON + V(0, 0, 16)), axis=1)
    lonjak = np.where(t > .02 * R, 2.4 * np.exp(-R / 26) * np.abs(np.sin(5 * np.clip(t - .02 * R, 0, .628))), 0)
    q[:, 1] += lonjak
    prajurit(m, PL + q, 6.28 * w, np.where((lonjak > .3) | (ww > .3), "tumbang", "siaga"), T, 13)
    if t > 0:
        c = PL + ON + V(2, .2, 17.5)
        gelombang(m, c, 1 + 46 * t, 4.0, .04 + .85 * t, 3)
        gelombang(m, c, 1 + 30 * t, 2.6, .06 + 1.0 * t, 4)
        debu_besar(m, T, c, t, 20, 20, 3, 1.5, 17)
        pecah(m, c + V(0, .5, 0), t, 90, 24, 150, 1.5, (0, 12, 4), 2.0, (UBAN, KERTAS, LANGIT))
        a = np.linspace(0, 2 * pi, 23)[:-1]
        semprot(m, T, c, t)
    rebah_dua(m, T, (.12, .12), 1, sedih=(.6, .6), geser=PL + V(0, .02, 0))
    salju_perang(m, T, PL + V(0, 2, 2), 110, 12, .3)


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


def tenggelam_(m, T):
    """Kedua pasukan mulai tenggelam."""
    di_danau_pecah(m, T, lerp(.62, 1.0, ease(45.1, 46.4, T)))
    semprot(m, T, PL, T - 45.0, 16, .8)
    rebah_dua(m, T, (.12, .12), 1, sedih=(.6, .6), geser=PL + V(0, .02, 0))
    salju_perang(m, T, PL + V(0, 2, 2), 110, 12, .3)


def tolong_(m, T):
    """Seorang samurai meraih ke dalam air dan menarik keluar seorang ninja."""
    di_danau_pecah(m, T, 1.0, .16, orang=False)
    rebah_dua(m, T, (.12, .12), 1, sedih=(.6, .6), geser=PL + V(0, .02, 0))
    raih, pegang, tarik = ease(47.0, 47.65, T), ease(47.85, 48.15, T), ease(48.35, 49.1, T)
    lebih = ease(49.1, 49.5, T)
    air = PL + V(2.0, 0, 9.0)
    o1 = PL + V(2.0, .02, 5.55 - .45 * tarik)
    o2 = lerp(air + V(0, -3.05 + .25 * sin(4 * T) * (1 - pegang), 0), PL + V(2.0, .02, 6.75), tarik) + V(0, .35 * sin(pi * tarik), 0)
    temu_ = lerp(air + V(0, .05 + .25 * sin(4 * T) * (1 - pegang), -.55), .5 * (o1 + o2) + V(0, 1.75, 0), tarik)
    v = lerp(lerp(SIKAP["lutut"], SIKAP["jongkok"], .3 + .7 * raih), SIKAP["limbung"], tarik).copy()
    v = lerp(v, SIKAP["tegak"], lebih).copy()
    v[3] = lerp(lerp(.55, .95, raih), .05, tarik)
    istirahat = o1 + rot(0) @ V(.5, 1.3, .7)
    v = tangan_ke(v, o1, 0.0, 1.05, lerp(istirahat, temu_, raih), True)
    v[12:15] = (-.55, 1.0 + .3 * tarik, .55)
    sosok(m, T, "sam", o1, 0.0, v, 1.05, 0, 0, 0.0, {})
    z = lerp(SIKAP["terbang_"], SIKAP["lutut"], tarik).copy()
    z = tangan_ke(z, o2, pi, 1.05, temu_, True)
    sosok(m, T, "nin", o2, pi, z, 1.05, 0, 0, 0.0, {})
    if T < 48.9:
        for k in range(2):
            q = (T * 1.1 + .5 * k) % 1
            gelombang(m, air + V(0, -.5, 0), .5 + 2.2 * q, .16, .35 + .6 * q, 4)
    if T > 48.3:
        percik(m, air + V(0, -.2, -.6), T - 48.35, 60, 6, 3, 4, .9, .09, 8)
        r = np.random.default_rng(2).random((3, 20))
        for j in range(20):                                                    # air menetes dari jubah
            w = (2.2 * (T - 48.4) + r[0, j]) % 1
            p = o2 + V(.6 * (r[1, j] - .5), 1.9 * (1 - w * w) * r[2, j], .5 * (r[2, j] - .5))
            m.ball(p, .045, PIJAR, 4, n=5, m=4)
    # sepasang lain di belakang melakukan hal yang sama
    for (x, z0, g, h, t0) in ((-3.4, 4.6, "nin", "sam", 47.9), (6.2, -2.4, "sam", "nin", 48.4)):
        k = ease(t0, t0 + .8, T)
        sosok(m, T, g, PL + V(x, .02, z0), .3 * x, lerp(SIKAP["jongkok"], SIKAP["lutut"], k), 1.05, 0, 0, 0.0, {})
        sosok(m, T, h, PL + V(x * 1.25 + .3, lerp(-2.4, .02, k), z0 + 1.5), pi + .3 * x, lerp(SIKAP["terbang_"], SIKAP["limbung"], k), 1.05, 0, 0, 0.0, {})
    salju_perang(m, T, PL + V(2, 0, 6), 100, 8, .2)


SIKAP["terbang_"] = _ubah("tegak", kiri=(-.62, 2.35, .30), kanan=(.40, 2.95, .25), condong=(.05, .05))


# ============================================================ 6. satu napas, satu tali
def _tangan2(T):
    g = ease(54.9, 55.7, T)
    n = .02 * sin(2.0 * T)
    a, b = V(-.24, .17, -.20), V(.24, .17, .20)
    return PL + V(0, .02, 0) + lerp(a, V(-.30, .56 + n, -.10), g), PL + V(0, .02, 0) + lerp(b, V(.30, .56 + n, .10), g)


def _pulau(m, T, u=1.0, cahaya=.14, oni_=True):
    di_danau_pecah(m, T, u, cahaya, .22, oni_)
    salju_turun(m, T, PL, 8, 150, .10, 8, 32, .5)


def berdua_(m, T):
    """Mereka terbaring lagi berdampingan. Tinggal satu napas, dan kali ini mereka berbagi."""
    _pulau(m, T)
    b = ease(53.4, 54.0, T)
    rebah_dua(m, T, (lerp(.30, .8, b), lerp(.30, .8, b)), 1, _tangan2(T), toleh=(-.75 * b, -.75 * b), sedih=(.7, .7), geser=PL + V(0, .02, 0), buka=(.35 * denyut(53.9, 55.0, T), .35 * denyut(53.9, 55.0, T)))
    pedang = 0
    for d, z, w in ((-1, -.05, 0), (1, .05, 4)):                               # napas hangat dan napas dingin bertemu
        for j in range(7):
            q = ((T - 50.0) * .42 + j / 7) % 1
            p = PL + V(d * lerp(.80, .10, q * b), 1.05 + 1.7 * q, z + .12 * sin(5 * q + j))
            if np.linalg.norm(p - m.eye) > 1.8:
                asap(m, p[None], .05 + .13 * q, .30 + .66 * q, 3, j)
    if T > 53.9:
        u = ease(53.9, 54.7, T)
        bara(m, PL + V(0, 1.6, 0) + .5 * np.stack([V(sin(j * 2.4 + 2 * T), .5 * sin(j * 1.7 + T), cos(j * 2.4 + 2 * T)) for j in range(16)]), .05 * u, 0)
        bara(m, PL + V(0, 1.6, 0) + .5 * np.stack([V(cos(j * 2.4 - 2 * T), .5 * cos(j * 1.7 + T), sin(j * 2.4 - 2 * T)) for j in range(16)]), .05 * u, 4)


def tali_satu(m, a, b, u, sinar=0.0, c=None):
    """Dua potong tali merah dari dua pergelangan, disimpul menjadi satu. u 0..1."""
    c = .5 * (a + b) + V(0, .20, 0) if c is None else c
    r, v = (.030, (CAT, MERAH)) if sinar < .5 else (.036, (PIJAR, 7))
    def kurva(p, q, lengkung):
        t = np.linspace(0, 1, 9)
        return [lerp(p, q, x) + V(0, lengkung * sin(pi * x), 0) for x in t]
    ujung = ((a + V(-.02, .12, -.05), 1), (b + V(.02, .12, .05), -1))
    for (p, d) in ujung:
        k = kurva(p, lerp(p + V(.10 * d, -.10, .12 * d), c, ease(0, .55, u)), .10 * (1 - u))
        for x, y in zip(k, k[1:]):
            m.rod(x, y, r, *v, 7)
            m.rod(x, y, r + .016, 3, 0, 7)
    if u > .45:                                                                # simpul: dua lingkaran lalu mengencang
        w = ease(.45, 1.0, u)
        R = lerp(.20, .085, w)
        for d in (-1, 1):
            t = np.linspace(0, 2 * pi * min(1, w * 1.6), 13)
            k = [c + V(d * R * .9 * (1 - cos(x)) * .9, R * .75 * sin(x), .05 * sin(x) * d) for x in t]
            for x, y in zip(k, k[1:]):
                m.rod(x, y, r, *v, 7)
                m.rod(x, y, r + .014, 3, 0, 7)
        if w > .5:
            bola(m, c, V(.062, .062, .062), v[0], garis=.016, v=v[1], n=11, b=8)
            for d in (-1, 1):
                m.rod(c, c + V(.06 * d, .02, .20 * d) + V(0, .03 * sin(5 * m.uniforms["tm"]), 0), r * .9, *v, 6)
    if sinar > .02:
        kilau(m, c + .3 * unit(m.eye - c), .55 * sinar, m.eye, .4 * m.uniforms["tm"])


def ikat_(m, T):
    """Kaito mengikat separuh talinya kembali ke milik Ren."""
    _pulau(m, T, 1.0, .18, False)
    a, b = _tangan2(T)
    rebah_dua(m, T, (.85, .85), 1, (a, b), toleh=(-.75, -.75), sedih=(.45, .45), geser=PL + V(0, .02, 0), senyum=lerp(-.25, .10, ease(57.4, 58.2, T)))
    u = ease(55.6, 58.1, T)
    tali_satu(m, a, b, u, .0 + .45 * ease(58.2, 58.7, T))


def bangun_(m, T):
    """Dan sesuatu terbangun."""
    n = ease(58.75, 59.5, T)
    L = ease(59.48, 59.75, T)
    langit_danau(m, T, PL + V(0, 3, 0), .15 + .55 * L * (1 - .5 * ease(59.8, 60.4, T)), .25 + .5 * L)
    di_danau_pecah(m, T, 1.0 - .25 * ease(59.7, 60.4, T), .15 + .55 * L * (1 - .5 * ease(59.8, 60.4, T)), .25 + .6 * L)
    a, b = _tangan2(T)
    rebah_dua(m, T, (lerp(.6, 1.2, L), lerp(.6, 1.2, L)), 1, (a, b), toleh=(-.75, -.75), sedih=(.1, .1), geser=PL + V(0, .02, 0), sinar=L)
    tali_satu(m, a, b, 1.0, .5 + .5 * n)
    c = .5 * (a + b) + V(0, .2, 0)
    for j in range(3):                                                         # denyut seperti jantung
        t = T - (58.8, 59.15, 59.5)[j]
        if t > 0:
            gelombang(m, PL + V(0, .1, 0), .4 + (5 + 9 * j) * t, .5 + .5 * j, .1 + 1.3 * t, 0)
            gelombang(m, PL + V(0, .1, 0), .2 + (4 + 7 * j) * t, .4 + .5 * j, .1 + 1.3 * t, 4)
    if L > 0:
        m.rod(c, c + V(0, 70 * L, 0), .30 * (.6 + .4 * L) * (1 + .15 * sin(30 * T)), PIJAR, 7, 15)
        k = np.arange(26) / 26
        for w in (0, 4):
            g = 2 * pi * (2.2 * k + 1.1 * T) + (pi if w else 0)
            R = 1.5 + 1.5 * k
            p = c + np.stack((R * np.cos(g), 16 * k * L, R * np.sin(g)), 1)
            for j in range(26):
                if np.linalg.norm(p[j] - m.eye) > 2.6:
                    nyala(m, p[j], .60 * L, T, j, warna=0) if w == 0 else kristal(m, p[j], unit(V(-sin(g[j]), .7, cos(g[j]))), .75 * L, .12, 0, .02)
        percik(m, c, T - 59.5, 90, 11, 6, 0, 1.0, .10, 3)
        percik(m, c, T - 59.5, 90, 11, 7, 4, 1.0, .10, 3)


# ============================================================ 7. kekuatan baru
def heliks(m, T, c, u, R0=1.5, R1=2.6, h=7.0, n=22, putar_=.55, dekat=3.0, besar=1.0):
    """Api dan es saling melilit tanpa saling memadamkan."""
    k = np.arange(n) / n
    for w in (0, 4):
        g = 2 * pi * (1.7 * k + putar_ * T) + (pi if w else 0)
        R = lerp(R0, R1, k) * (.4 + .6 * u)
        p = c + np.stack((R * np.cos(g), h * k * u, R * np.sin(g)), 1)
        for j in range(n):
            if np.linalg.norm(p[j] - m.eye) > dekat:
                nyala(m, p[j], (.62 - .014 * j) * u * besar, T, j, warna=0) if w == 0 else kristal(m, p[j], unit(V(-sin(g[j]), .7, cos(g[j]))), .85 * u * besar, .13, 0, .02)


def aura(m, T, o, w, u, s=1.0):
    """Cahaya kekuatan baru di sekeliling satu tokoh."""
    a = 2 * pi * np.arange(9) / 9 + .8 * T
    for j, z in enumerate(a):
        p = o + s * V(.75 * sin(z), .15 + .28 * (j % 3), .75 * cos(z))
        if np.linalg.norm(p - m.eye) > 2.4:
            nyala(m, p, .42 * u * s, T, j, warna=0) if w == 0 else kristal(m, p, unit(V(.3 * sin(z), 1, .3 * cos(z))), .62 * u * s, .09, 0, .016)


BANGKIT = (dict(marah=.45, senyum=-.05, mata=1.05, sinar=1.0), dict(marah=.4, senyum=-.05, mata=1.0, sinar=1.0))


def apies_(m, T):
    """Api yang tidak mencairkan es. Es yang tidak mematikan api."""
    u = ease(61.8, 63.2, T)
    beku_ = 1 - ease(62.0, 64.0, T)
    di_danau_pecah(m, T, .75 * beku_, .16 + .10 * sin(9 * T) * .3, .45, True)
    naik = 1.2 * ease(60.4, 61.2, T) + 1.3 * u
    c = PL + V(0, naik, 0)
    g = c + V(0, 2.05, 0)
    for i, (n, d) in enumerate((("ren", -1), ("kaito", 1))):
        yaw = -d * pi / 2
        o = c + V(.98 * d, .06 * sin(2.4 * T + i), 0)
        v = lerp(SIKAP["tegak"], SIKAP["udara"], .25).copy()
        v[3] = .10
        v = tangan_ke(v, o, yaw, 1.0, g + V(.10 * d, 0, -.02 * d), False)
        v[15:18] = (.80, 1.55, -.10)
        sosok(m, T, n, o, yaw, v, 1.0, 0, 0, 0.0, dict(BANGKIT[i], toleh=(-.35 if d < 0 else .35), sinar=ease(60.4, 60.9, T)), (0, .55, -.6))
        aura(m, T, o, 0 if d < 0 else 4, u)
    # di kepalan mereka: bunga es yang diselimuti api
    for j in range(11):
        a = 2.4 * j
        D = unit(V(cos(a) * (.4 + .05 * j), 1.0 - .09 * j, sin(a) * (.4 + .05 * j)))
        kristal(m, g + .10 * D, D, .62 * ease(60.45, 61.1, T) * (1 - .03 * j), .085, 0, .014)
    for j in range(9):
        a = 2 * pi * j / 9 + 1.6 * T
        nyala(m, g + V(.30 * cos(a), -.05 + .10 * (j % 3), .30 * sin(a)), .40 * ease(60.5, 61.2, T), T, j, warna=0)
    tali_satu(m, g + V(-.14, -.20, .10), g + V(.14, -.20, .10), 1.0, .4, g + V(0, -.30, .16))
    heliks(m, T, c + V(0, -.6, 0), u, 2.2, 3.6, 8.5, 24, .55, 3.4)
    if T > 62.0:                                                               # danau membeku kembali di sekeliling mereka
        t = T - 62.0
        gelombang(m, PL + V(0, .1, 0), 1 + 26 * t, 1.8, .08 + .45 * t, 4)
        gelombang(m, PL + V(0, .1, 0), .5 + 21 * t, 1.4, .08 + .45 * t, 0)
    bara_api(m, T, PL + V(0, 0, 0), 7, 60, 9, .5)
    bara_api(m, T, PL + V(0, 0, 0), 7, 60, 9, .5, 19, 4)


def luka_(m, T):
    """Luka mereka menutup, mata mereka menyala."""
    langit_danau(m, T, DN + V(0, 3, 2), .20 + .35 * denyut(65.7, 66.6, T), .5)
    S = ease(65.62, 66.05, T)
    tutup = 1 - ease(64.45, 65.2, T)
    for i, (n, d) in enumerate((("ren", -1), ("kaito", 1))):
        o = DN + V(.72 * d, 1.0 + .05 * sin(2.4 * T + i), 0)
        v = lerp(SIKAP["tegak"], SIKAP["siaga2"], .3).copy()
        v[12:18] = (-.62, 1.40, .25, .62, 1.40, .25)
        rasa = dict(BANGKIT[i], sinar=S, mata=lerp(.12, 1.1, ease(65.45, 65.65, T)), toleh=-.10 * d, tunduk=lerp(.18, -.04, S), marah=.55 * S)
        sosok(m, T, n, o, .16 * d * -1, v, 1.0, 0, 0, 0.0, rasa, (0, .7 * S + .1, -.6))
        if tutup > .02:                                                        # goresan bercahaya di dada mengecil lalu hilang
            b = o + rot(-.16 * d) @ V(0, 1.98, .47)
            e = rot(-.16 * d) @ V(.30 * tutup, .20 * tutup, 0)
            m.rod(b - e, b + e, .034, PIJAR, 0 if d < 0 else 4, 7)
            m.rod(b - .8 * e + V(0, 0, .02), b + .8 * e + V(0, 0, .02), .015, PIJAR, 7, 6)
            percik(m, b, (T - 64.3) % .5, 14, 2.2, i, 0 if d < 0 else 4, .5, .035, 1)
        aura(m, T, o, 0 if d < 0 else 4, .5 + .7 * S)
    heliks(m, T, DN + V(0, 0, -2.6), 1.0, 2.6, 3.4, 9, 20, .6, 3.0)
    p, u = _acak(140, 10, 44, 73)
    prajurit(m, DN + p[p[:, 2] < 8], hadap_ke(DN + p[p[:, 2] < 8], DN), "siaga", T, 15)
    salju_perang(m, T, DN, 80, 8, .2)


def _spiral(t0, t1, c, r0, r1, y0, y1, putaran, a0, n=26):
    k = []
    for x in np.linspace(0, 1, n):
        a = a0 + 2 * pi * putaran * x
        r = lerp(r0, r1, x)
        k.append((t0 + (t1 - t0) * x, c[0] + r * sin(a), lerp(y0, y1, x), c[2] + r * cos(a)))
    return k


SATU = 67.95


@lru_cache(None)
def _naga3():
    a = Naga(_spiral(65.6, 67.9, V(0, 0, 0), 9.5, 1.5, -6, 21, 1.35, 0.0) + [(68.3, 0, 24, 0)], 0, 1.15, 30)
    b = Naga(_spiral(65.6, 67.9, V(0, 0, 0), 9.5, 1.5, -6, 21, 1.35, pi) + [(68.3, 0, 24, 0)], 1, 1.15, 30)
    c = Naga([(67.7, 0, 20, 0), (68.1, 1, 25, 1), (68.6, 10, 27, 4), (69.1, 14, 19, 14), (69.6, 5, 9, 20), (70.1, -8, 6.5, 14), (70.6, -11, 9, 2), (71.3, -4, 14, -7), (71.9, 4, 17, -9)], 2, 1.5, 32)
    return a, b, c


class KepalaNaga:
    """Titik yang diikuti kamera: dulu pusat pusaran, lalu kepala naga gabungan."""

    def letak(self, T):
        a, b, c = _naga3()
        h = .5 * (a.kepala(min(T, 68.0)) + b.kepala(min(T, 68.0)))
        return lerp(h, c.kepala(max(T, 67.7)), ease(67.95, 68.6, T))


def penunggang(m, T, p, D, w=1.0, sikap=("siaga", "siaga2"), rasa=None, senjata=1.4):
    """Ren dan Kaito berdiri di kepala naga."""
    yaw = float(np.arctan2(D[0], D[2]))
    x = rot(yaw) @ V(1, 0, 0)
    for i, (n, d) in enumerate((("ren", -1), ("kaito", 1))):
        o = p + V(0, 1.35, 0) + .85 * d * x - .6 * D
        sosok(m, T, n, o, yaw, sikap[i], 1.0, 0, 0, senjata, dict(BANGKIT[i], **(rasa or {})), (0, .1, -1.4))
        aura(m, T, o, 0 if d < 0 else 4, .7 * w)


def naga_(m, T):
    """Dua naga menjadi satu."""
    a, b, c = _naga3()
    t = T - SATU
    langit_danau(m, T, DN + V(0, 12, 0), .20 + (1.0 * max(0, 1 - 2.8 * t) if t > 0 else 0), .5)
    if t < .08:
        a.gambar(m, T, DN, .7)
        b.gambar(m, T, DN, .7)
    else:
        p, D = c.gambar(m, T, DN, .55 + .4 * denyut(68.2, 69.4, T))
        if T > 68.9:
            penunggang(m, T, p, unit(D * V(1, .3, 1)))
        z = DN + V(0, 22, 0)
        for w in (0, 4):
            percik(m, z, t, 120, 24, 80 + w, w, 1.6, .42, 7)
        for w, k in ((0, 1.0), (4, .72)):
            gelombang(m, z - V(0, 1, 0), .5 + 36 * k * t, 3.0, .05 + 1.1 * t, w)
        s = 7 * min(1, 7 * t) * (1 - ease(.10, .45, t))
        if s > .2:                                                             # ledakan cahaya: sinar api dan es berselang-seling
            k_ = unit(m.eye - z)
            x_ = unit(np.cross(up, k_))
            y_ = np.cross(k_, x_)
            for j in range(18):
                e_ = 2 * pi * j / 18 + .5 * t
                d_ = cos(e_) * x_ + sin(e_) * y_
                L_ = s * (1.9 if j % 2 else 1.25)
                m.rod(z + 1.2 * k_ + d_ * .8, z + 1.2 * k_ + d_ * L_, .055 * s, PIJAR, 0 if j % 4 < 2 else 4, 6)
            kilau(m, z + 3 * k_, 1.7 * s, m.eye, .6 * t)
            kilau(m, z + 3.2 * k_, 1.1 * s, m.eye, pi / 4 - .6 * t)
    sosok(m, T, "oni", ON + V(0, 0, 0), .1 * sin(T), "siaga2", BESAR, 0, 0, 1.0, dict(mata=1.0, buka=.1, tunduk=-.25))
    p, u = _acak(330, 9, 56, 74)
    p = p[p[:, 2] > -14]
    prajurit(m, DN + p, hadap_ke(DN + p, DN) + .3, "acung" if T > 68.0 else "siaga", T, 16)
    bara_api(m, T, DN + V(0, 3, 0), 14, 80, 20, .4, 8, 0, .10)
    salju_perang(m, T, DN + V(0, 8, 6), 110, 13, .25)


# ============================================================ 8. besi dipanaskan lalu dibekukan
@lru_cache(None)
def _titik_sikap(sikap, z=0.0):
    from engine.core import Mesh
    s = Mesh()
    s.eye = V(0, 0, 60.0)
    o, a, D = sosok(s, 0.0, "oni", V(0, 0, z), 0.0, sikap, BESAR, 0, 0, 1.0, {})
    return a, D


SIKAP["palang"] = _ubah("siaga2", kiri=(-.55, 2.05, .95), kanan=(.62, 2.25, .95), arah=(-.97, .05, .10), condong=(.12, 0), puntir=0.0)


@lru_cache(None)
def _serang_besi():
    """Ren menebas gada, lalu Kaito. Keduanya terpental."""
    a, D = _titik_sikap("palang", 1.5)
    c = a + D * 1.75 * BESAR
    d2 = V(0, 0, 1.0)
    G = DN - ON
    ren = Pelaku([(71.0, *(G + V(-6, 0, 2)), pi), (71.35, *(G + V(-4.5, 0, -3)), pi), (71.95, *(c + V(1.5, 1.2, 2.3)), pi, -2 * pi), (72.15, *(c + V(1.0, 1.6, 3.4)), pi, -2 * pi), (72.95, *(G + V(-6.5, 0, 1.0)), pi, 0), (74.3, *(G + V(-7, 0, .6)), pi, 0)],
                 [(71.0, "lari"), (71.35, "jongkok"), (71.6, "gulung"), (71.78, "a_atas"), (71.88, "a_atas"), (71.98, "t_atas"), (72.2, "kena"), (72.7, "udara"), (72.98, "jongkok"), (73.4, "siaga"), (74.3, "siaga")], "ren", 1.0)
    kai = Pelaku([(71.0, *(G + V(6, 0, 3)), pi), (72.6, *(G + V(5.4, 0, 0)), pi), (72.85, *(G + V(4.5, 0, -3)), pi), (73.42, *(c + V(4.2, .6, 2.3)), pi, -2 * pi), (73.6, *(c + V(4.6, 1.0, 3.4)), pi, -2 * pi), (74.3, *(G + V(6.5, 0, 1.0)), pi, 0)],
                 [(71.0, "siaga2"), (72.5, "siaga2"), (72.7, "lari"), (72.88, "jongkok"), (73.1, "gulung"), (73.26, "a_kiri"), (73.36, "a_kiri"), (73.45, "t_kiri"), (73.65, "kena"), (74.1, "udara"), (74.3, "jongkok")], "kaito", 1.0)
    return ren, kai, c


def _oni_palang(m, T, k=0.0, senjata=1.0, z=1.5, **r):
    g = .10 * sin(2 * T)
    sosok(m, T, "oni", ON + V(0, 0, z), 0, "palang", BESAR, 0, 0, senjata, dict(dict(mata=.85, buka=.10), gada=k, **r))


def besi_(m, T):
    """Api saja tidak mematahkan besi. Es saja juga tidak."""
    langit_danau(m, T, ON + V(0, 9, 8), .18 + .25 * max(0, 1 - 6 * abs(T - 71.97)) + .25 * max(0, 1 - 6 * abs(T - 73.44)), .4)
    a, b, c = _serang_besi()
    _oni_palang(m, T, .55 * denyut(71.95, 72.6, T) if T < 73 else 1.0 + .7 * denyut(73.42, 74.1, T) if 73.42 < T < 74.1 else 0.0)
    for k, r in zip((a, b), BANGKIT):
        k.gambar(m, T, ON, 1.5, dict(r, marah=.9, buka=.4), (0, .2, 0))
    for q, w, z in ((71.97, 0, a), (73.44, 4, b)):
        p = ON + z.letak(q)[:3] + V(0, 1.4, -1.6)
        A = rot(pi)
        e = ((.2, 3.2, -.3), (0, -1.6, 2.6)) if w == 0 else ((-2.9, 1.2, .3), (2.9, -.6, 1.6))
        sabet(m, A @ V(*e[0]), A @ V(*e[1]), ON + z.letak(q)[:3] + V(0, 1.7, 0), q - .10, q + .04, T, w, 1.1, .45)
        t = T - q
        if t > 0:
            percik(m, p, t, 90, 17, 5 + w, w, 1.0, .16, 7)
            percik(m, p, t, 40, 15, 9 + w, 3, .8, .10, 7)
            if t < .10:
                kilau(m, p + unit(m.eye - p), 2.6 * (1 - t / .10), m.eye, .3)
    pasang_barisan(m, T, "siaga", 190, 24, 58, 75, 9.0)
    salju_perang(m, T, ON + V(0, 4, 14), 110, 12, .25)


@lru_cache(None)
def _tempa():
    """Ren berlari di atas gada menyalakannya; Kaito menusuknya dengan musim dingin."""
    a, D = _titik_sikap("palang", 1.5)
    f = lambda w, x=0.0, y=0.0: a + D * w * BESAR + V(x, y, 0)
    atas = V(0, .33 * BESAR + .25, 0)
    ren = Pelaku([(74.0, *(f(2.8) + atas + V(-5, 1.5, 7)), pi / 2 + .6), (74.4, *(f(2.7) + atas), pi / 2), (75.55, *(f(.75) + atas), pi / 2), (75.8, *(f(.6) + atas + V(1.5, 4.0, 3.0)), pi / 2 + 2, -pi), (76.3, *(f(.6) + V(6, -3, 4)), pi + 2 * pi, -2 * pi), (76.75, *(f(.6) + V(7, -12, 4)), pi + 2 * pi, -2 * pi), (79.4, *(f(.6) + V(7, -12.0, 4)), pi + 2 * pi, -2 * pi)],
                 [(74.0, "udara"), (74.38, "jongkok"), (74.55, "maju"), (75.5, "maju"), (75.62, "jongkok"), (75.85, "gulung"), (76.2, "udara"), (76.6, "siaga"), (79.4, "siaga")], "ren", 1.0)
    kai = Pelaku([(74.0, *(f(1.7) + V(3, 9, 12)), pi), (76.2, *(f(1.7) + V(2, 8.5, 9)), pi, 0), (76.62, *(f(1.7) + atas + V(0, .2, .6)), pi, -2 * pi), (77.35, *(f(1.7) + atas + V(0, .1, .6)), pi, -2 * pi), (77.7, *(f(1.7) + atas + V(-1, 4.5, 4.0)), pi, 0), (78.3, *(f(1.7) + V(-6, 3.4, 10)), pi, 0), (79.4, *(f(1.7) + V(-6.2, 1.6, 10.4)), pi, 0)],
                 [(74.0, "udara"), (76.1, "udara"), (76.3, "a_atas"), (76.5, "a_atas"), (76.63, "tancap"), (77.35, "tancap"), (77.6, "gulung"), (78.0, "udara"), (78.5, "siaga2"), (79.4, "siaga2")], "kaito", 1.0)
    return ren, kai, f


HANCUR = 78.42


def tempa_(m, T):
    """Panaskan besi sampai membara, lalu bekukan dalam sekejap: besi pun retak."""
    ren, kai, f = _tempa()
    panas = ease(74.4, 75.7, T)
    beku_ = ease(76.62, 77.3, T)
    retak_ = ease(77.8, 78.4, T)
    k = panas * .98 if T < 76.62 else 1.0 + .98 * beku_ if T < 77.8 else 2.0 + .98 * retak_
    t = T - HANCUR
    langit_danau(m, T, ON + V(0, 13, 10), .18 + .18 * panas * (1 - beku_) + (.6 * max(0, 1 - 4 * t) if t > 0 else 0), .4)
    _oni_palang(m, T, k, 1.0 if t < 0 else 2, mata_=0) if False else sosok(m, T, "oni", ON + V(0, 0, 1.5), 0, "palang", BESAR, 0, 0, 1.0 if t < 0 else 2, dict(mata=lerp(.8, 1.25, retak_), buka=.10 + .5 * max(0, min(1, 3 * t)), gada=k, toleh=.35 * ease(74.6, 75.3, T) * (1 - ease(78.4, 78.8, T))))
    for z, r in zip((ren, kai), BANGKIT):
        z.gambar(m, T, ON, 1.6, dict(r, marah=.9, buka=.3), (0, .2, 0))
    if panas > .02 and T < 76.7:
        for j in range(16):
            w = .55 + 2.2 * j / 15
            if w > lerp(2.8, .5, ease(74.4, 75.6, T)):
                nyala(m, ON + f(w, 0, .25 * BESAR), (.9 + .5 * sin(3 * j)) * (1 - ease(76.5, 76.75, T)), T, j)
    if T > 76.62 and t < 0:
        dinding_es(m, np.array([ON + f(.6 + .16 * j, 0, .26 * BESAR) for j in range(14)]), (T - 76.62 - .05 * abs(np.arange(14) - 7)) / .25, 1.0 + .5 * np.sin(2.1 * np.arange(14)), 2)
        uap(m, T, ON + f(1.7) + V(0, -1, 0), 5, 12, .8 * denyut(76.55, 77.9, T), 7, 1.0, 5)
        percik(m, ON + f(1.7, 0, 2.4), T - 76.62, 90, 13, 8, 4, 1.0, .14, 6)
    if t > 0:                                                                  # gada hancur berkeping-keping
        for j in range(5):
            pecah(m, ON + f(.7 + .5 * j), t, 26, 15, 160 + j, 1.5, (0, 4, 6), 1.8, (BESI, ARANG, LANGIT, EMAS))
        percik(m, ON + f(1.6), t, 120, 20, 13, 4, 1.2, .22, 8)
        percik(m, ON + f(1.6), t, 90, 20, 14, 0, 1.2, .22, 8)
        gelombang(m, ON + f(1.6) - V(0, 1.5, 0), 1 + 26 * t, 3.2, .08 + 1.1 * t, 4)
    pasang_barisan(m, T, "siaga", 170, 24, 58, 75, 9.0)
    salju_perang(m, T, ON + V(0, 9, 14), 110, 12, .25)


# ============================================================ 9. balasan
def _lilit(t0, t1, c, putaran=2.6, r=9.5, y0=1.5, y1=24.0, a0=.6):
    return [(t0 - .9, c[0] + 26 * sin(a0 - .7), 5, c[2] + 26 * cos(a0 - .7))] + _spiral(t0, t1, c, r, r * .82, y0, y1, putaran, a0, 34)


@lru_cache(None)
def _naga_lilit():
    return Naga(_lilit(79.4, 81.8, ON + V(0, 0, 1)) + [(82.3, 3, 33, -12), (83.0, 16, 40, -18), (84.4, 34, 44, -40)], 2, 1.35, 34)


def surya_(m, T):
    """Ren menyalakannya seperti matahari terbit."""
    t = ease(79.6, 81.4, T)
    langit_danau(m, T, ON + V(0, 12, 8), .20 + .55 * t, .5)
    matahari_(m, T, ON + V(2, lerp(-16, 25, ease(79.4, 81.7, T)), -62), 17.0)
    sosok(m, T, "oni", ON + V(0, 0, 0), .15 * sin(2 * T), lerp(SIKAP["siaga"], SIKAP["panggil"], ease(80.0, 80.9, T)), BESAR, 0, 0, 2.0, dict(panas=t, bara=1.5 * t, buka=.9 * ease(80.2, 80.9, T), mata=1.25, tunduk=-.30 * t))
    p, D = _naga_lilit().gambar(m, T, V(0, 0, 0), .9)
    penunggang(m, T, p, unit(D * V(1, .4, 1) + 1e-6), 1.0, ("tunjuk", "siaga2"), dict(marah=.9, buka=.5))
    for j in range(4):
        gelombang(m, ON + V(0, .3, 0), 1 + 13 * ((T * .9 + j / 4) % 1), 2.2, .15 + .85 * ((T * .9 + j / 4) % 1), 0)
    pasang_barisan(m, T, "acung", 210, 22, 58, 75, 5.0)
    bara_api(m, T, ON + V(0, 0, 4), 18, 150, 30, .6, 8, 0, .16)


JATUH_ES = 83.55


def musim_(m, T):
    """Kaito menjatuhkan seluruh musim dingin ke atas kepalanya."""
    t = T - JATUH_ES
    b = ease(JATUH_ES, 84.1, T)
    langit_danau(m, T, ON + V(0, 16, 6), .20 + (.9 * max(0, 1 - 4 * t) if t > 0 else 0), .5)
    r = dict(panas=1.0 - .25 * ease(82, 83.5, T), bara=1.3 * (1 - ease(82.6, 83.6, T))) if t < 0 else dict(beku=max(.05, b), salju=1.5 * b)
    sosok(m, T, "oni", ON, .10, lerp(SIKAP["panggil"], SIKAP["tangkis"], ease(82.7, 83.5, T)), BESAR, 0, 0, 2.0, dict(r, mata=1.2, buka=.8 * (1 - b), tunduk=-.45 * (1 - b)))
    k = V(7.5, 34 - 1.0 * sin(2 * T), 9)                                       # Kaito di angkasa
    v = lerp(SIKAP["panggil"], SIKAP["t_hantam"], ease(82.75, 83.1, T))
    sosok(m, T, "kaito", ON + k, pi + .5, v, 1.5, 0, 0, 0.0, dict(BANGKIT[1], marah=.9, buka=.6), (0, .5, -.6))
    aura(m, T, ON + k, 4, 1.0, 1.4)
    if T > 81.95 and t < .12:                                                  # gunung es turun dari langit
        u = ease(81.95, 82.75, T)
        y = lerp(66, 58, u) if T < 82.8 else lerp(58, 27, min(1, ((T - 82.8) / (JATUH_ES - 82.8)) ** 2))
        c = ON + V(0, y, 0)
        q = np.random.default_rng(6).random((3, 40))
        for j in range(40):
            a = 2.4 * j
            e = np.sqrt(j / 40)
            D = unit(V(.55 * e * cos(a), -1, .55 * e * sin(a)))
            o = c + V(11 * e * cos(a), 3.0 * e, 11 * e * sin(a)) * u
            kristal(m, o - D * 4, D, (15 - 7 * e) * u, 2.5 * u, 0, .22)
        for j in range(3):
            bola(m, c + V((-6, 6, 0)[j], 9, (2, 1, -5)[j]) * u, V(9, 5, 8) * u, ES, garis=.25, n=19, b=12)
        salju_turun(m, 3 * T, c - V(0, 14, 0), 16, 160, .5, 22, 43, 2.0, .16)
    if t > 0:
        pecah(m, ON + V(0, 27, 3), t, 120, 26, 170, 2.2, (0, 4, 6), 2.2, (LANGIT, UBAN, KERTAS))
        for j in range(3):
            gelombang(m, ON + V(0, .4, 0), 1 + (26 + 14 * j) * t, 3.6 - j, .08 + 1.0 * t, 4)
        debu_besar(m, T, ON + V(0, 1, 2), t, 26, 26, 3, 1.8, 21)
        r_ = np.random.default_rng(9).random((3, 60))
        a = -1.9 + 3.8 * r_[0]
        R = 8 + 26 * r_[1]
        dinding_es(m, ON + np.stack((R * np.sin(a), 0 * R, R * np.cos(a)), 1), (t - .012 * R) / .22, 1.8 + 3.6 * r_[2], 2)
    else:
        uap(m, T, ON + V(0, 4, 2), 9, 14, .5, 6, 2.0, 16)
    pasang_barisan(m, T, "siaga", 190, 34, 62, 75, 5.0)
    salju_perang(m, T, ON + V(0, 10, 10), 150, 14, .4)


def senyum_retak_(m, T):
    """Untuk pertama kalinya, senyum itu retak."""
    langit_danau(m, T, ON + V(0, 21, 8), .20 + .04 * sin(30 * T) * (T > 86), .5)
    s = ease(85.35, 86.15, T)
    k = ease(85.9, 87.6, T)
    g = .05 * sin(38 * T) * ease(85.4, 86.2, T)
    r = dict(beku=.99, salju=1.0) if k < .02 else dict(retak=k, salju=1.0)
    sosok(m, T, "oni", ON + V(g, 0, 3.4), .02 * sin(31 * T) * s, "tegak", BESAR, 0, 0, 0.0, dict(r, senyum_retak=s, mata=lerp(.6, 1.35, ease(85.4, 85.9, T)), buka=.05 * k))
    c = ON + V(0, 20.2, 8.6)
    for q in (85.4, 85.75, 86.05, 86.6, 87.1):
        if 0 < T - q < .7:
            percik(m, c + V(.9 * sin(9 * q), 1.6 * cos(7 * q), 0), T - q, 26, 6, int(10 * q) % 60, 4, .7, .10, 8)
            pecah(m, c + V(.9 * sin(9 * q), 1.6 * cos(7 * q), 0), T - q, 9, 5, int(10 * q) % 70, .5, (0, 0, 4), 1.1, (UBAN, LANGIT))
    salju_perang(m, T, ON + V(0, 14, 12), 110, 9, .2)


# ------------------------------------------------------------ satu pedang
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


def satu_(m, T):
    """Dua tangan. Satu pedang."""
    langit_danau(m, T, DN + V(0, 4, 0), .18 + .5 * denyut(88.7, 89.5, T), .5)
    raih = ease(87.75, 88.15, T)
    L = 5.2 * ease(88.70, 89.25, T)
    g = DN + V(0, 1.72 + .25 * ease(89.2, 89.5, T), -.72)
    for i, (n, d) in enumerate((("ren", -1), ("kaito", 1))):
        o = DN + V(.78 * d, 0, 0)
        yaw = pi + .22 * d
        v = lerp(SIKAP["siaga2"], SIKAP["siaga"], .3).copy()
        v[3], v[5] = .12, 0
        awal = o + rot(yaw) @ V(-.45 * -d * -1, 1.2, .5)
        v = tangan_ke(v, o, yaw, 1.0, lerp(awal, g + V(.02 * d, -.10 + .20 * i, 0), raih), d > 0)
        v[(12 if d > 0 else 15):(15 if d > 0 else 18)] = (-.62, 1.30, .20) if d > 0 else (.62, 1.30, .20)
        sosok(m, T, n, o, yaw, v, 1.0, 0, 0, 0.0, dict(BANGKIT[i], marah=.9), (0, .3, -.7))
        aura(m, T, o, 0 if d < 0 else 4, .7)
    pedang_satu(m, g, V(.03 * sin(3 * T), 1, -.10), T, L)
    if T > 88.72:
        t = T - 88.72
        for w in (0, 4):
            percik(m, g + V(0, .4, 0), t, 60, 9, 20 + w, w, .9, .08, 4)
        gelombang(m, DN + V(0, .1, -.6), .5 + 12 * t, 1.0, .1 + 1.2 * t, 0)
        gelombang(m, DN + V(0, .1, -.6), .3 + 9 * t, .9, .1 + 1.2 * t, 4)
    sosok(m, T, "oni", ON, 0, "tegak", BESAR, 0, 0, 0.0, dict(retak=.95, salju=1.0, mata=1.3, senyum_retak=1.0))
    p, u = _acak(170, 9, 46, 76, -1.5, 1.5)
    prajurit(m, DN + p, hadap_ke(DN + p, ON), "siaga", T, 17)
    salju_perang(m, T, DN, 90, 8, .2)


TEBAS = 90.20


@lru_cache(None)
def _tebas():
    """Turun dari langit bersama satu pedang, lalu mendarat membelakanginya."""
    h = []
    for g, d in (("ren", -1), ("kaito", 1)):
        x = .62 * d
        h.append(Pelaku([(89.4, x, 40, 13.5, pi, 0), (89.8, x, 37.5, 12.5, pi, 0), (90.08, x, 27, 11.0, pi, .15), (90.32, x, 9, 9.6, pi, .3), (90.44, x, 0, 10.5, pi, 0), (90.7, x, 0, 11.6, pi, 0), (91.15, x * 1.5, 0, 12.6, 2 * pi, 0), (93.2, x * 1.5, 0, 12.9, 2 * pi, 0)],
                        [(89.4, "a_atas"), (90.06, "a_atas"), (90.20, "t_atas"), (90.40, "t_atas"), (90.50, "tancap"), (90.95, "lutut"), (91.4, "lutut"), (92.2, "siaga2" if d > 0 else "siaga"), (93.2, "tegak")], g, 1.25))
    return h


def tebas_(m, T):
    """Satu tebasan."""
    t = T - TEBAS
    p = ease(90.12, 90.36, T)
    langit_danau(m, T, ON + V(0, 14, 8), .20 + 1.1 * max(0, 1 - 9 * abs(t - .10)), .5)
    hancur = T - 91.95
    r = dict(retak=.97, salju=1.0 if hancur < 0 else 0, senyum_retak=1.0) if hancur < 0 else dict(pecah=.95, senyum_retak=1.0, patah=1)
    sosok(m, T, "oni", ON + V(.10 * sin(50 * T) * (T > 91.2) * (hancur < 0), 0, 0), 0, "tegak" if hancur < 0 else lerp(SIKAP["tegak"], SIKAP["limbung"], ease(91.95, 92.6, T)), BESAR, 0, 0, 0.0, dict(r, mata=1.3))
    k = _tebas()
    for i, q in enumerate(k):
        q.gambar(m, T, ON, 0.0, dict(BANGKIT[i], marah=.95 * (T < 91), buka=.7 * denyut(89.5, 90.5, T)), (0, 1.0, 0) if T < 90.4 else (0, 0, 0))
        aura(m, T, ON + q.letak(T)[:3], 0 if i == 0 else 4, .7, 1.25)
    c = ON + .5 * (k[0].letak(T)[:3] + k[1].letak(T)[:3])
    # pedang raksasa mengikuti sikap tebasan
    f = ease(90.06, 90.24, T)
    if T < 91.0:
        D = unit(lerp(V(0, 1, .35), V(0, -.55, -1.0), f))
        pedang_satu(m, c + V(0, lerp(3.7, 1.8, f), -.8 * f), D, T, 11.0 * (1 - ease(90.6, 91.0, T)) + .01, 1.7)
    else:
        pedang_satu(m, c + V(0, 1.4, .8), V(0, -1, .1), T, .02, 1.25)
    # jejak tebasan: garis api dan es dari ubun-ubun sampai kaki
    if t > -.08:
        L = 34 * p
        habis = ease(91.1, 91.9, T)
        for w, x in ((0, -.55), (4, .55)):
            n = 30
            y = 34 - np.linspace(0, L, n)
            z = 5.2 + 5.2 * np.sin(np.linspace(0, pi * .9, n) * L / 34)
            tt = ON + np.stack((x + 0 * y, y, z), 1)
            sabetan(m, tt, np.stack((np.sign(x) * 1.15 * np.sin(np.linspace(.12, pi * .95, n)), 0 * y, 0 * y), 1), .04 + .94 * habis, w)
    if T > 90.40:
        for w in (0, 4):
            percik(m, ON + V(0, .5, 10), T - 90.40, 90, 17, 30 + w, w, 1.2, .16, 7)
            gelombang(m, ON + V(0, .1, 10), 1 + (26 if w else 32) * (T - 90.40), 2.0, .06 + .9 * (T - 90.40), w)
    if T > 90.7:                                                               # garis cahaya membelah tubuh besinya
        g = ease(90.8, 91.5, T) * (1 if hancur < 0 else max(0, 1 - 1.6 * hancur))
        for a, b in ((27.0, 21.5), (21.5, 13.0), (13.0, 8.0)):
            m.rod(ON + V(0, a, 4.6), ON + V(0, b, 4.9), .20 * g, PIJAR, 7, 9)
    if hancur > 0:                                                             # selubung es dan besi luarnya meledak
        for j in range(5):
            pecah(m, ON + V(0, 4 + 4.5 * j, 2.5), hancur, 40, 19, 190 + j, 1.9, (0, 5, 7), 2.0, (UBAN, LANGIT, ARANG, BESI))
        for w in (0, 4):
            percik(m, ON + V(0, 13, 3), hancur, 130, 26, 40 + w, w, 1.5, .34, 8)
        gelombang(m, ON + V(0, .4, 0), 1 + 44 * hancur, 4.0, .05 + .9 * hancur, 0)
        gelombang(m, ON + V(0, .4, 0), 1 + 34 * hancur, 3.0, .05 + .9 * hancur, 4)
    pasang_barisan(m, T, "siaga", 190, 34, 62, 75, 5.0)
    salju_perang(m, T, ON + V(0, 6, 12), 120, 13, .3)


# ============================================================ 10. ia hanya seorang jenderal
ROBOH = 93.72


@lru_cache(None)
def _lutut():
    return Pelaku([(92.6, 0, 0, 0, 0), (93.72, 0, 0, 1.0, 0), (99.6, 0, 0, 1.0, 0)], [(92.6, "limbung"), (93.2, "limbung"), (93.74, "lutut"), (94.1, "lutut2"), (96.0, "lutut2"), (97.0, "lutut3"), (99.6, "lutut3")], "oni", BESAR)


SIKAP.update(lutut2=_ubah("lutut", condong=(.50, .06), kiri=(-.55, .55, .85), kanan=(.62, .55, .80)), lutut3=_ubah("lutut", condong=(.18, .02), kiri=(-.70, .72, .72), kanan=(.70, .72, .70)))


def lutut_(m, T):
    """Oni itu jatuh berlutut, dan ia tertawa."""
    t = T - ROBOH
    tawa = ease(94.6, 95.0, T)
    langit_danau(m, T, ON + V(0, 8, 8), .15 + .2 * max(0, 1 - 5 * abs(t)), .4)
    _lutut().gambar(m, T, ON + V(0, .10 * tawa * abs(sin(11 * T)), 0), 0.0, dict(pecah=.95, patah=1, senyum_retak=1.0, mata=lerp(.45, .75, tawa), buka=(.12 + .45 * abs(sin(11 * T))) * tawa, tunduk=.25 - .40 * tawa))
    if t > 0:
        debu_besar(m, T, ON + V(0, 0, 3), t, 20, 22, 3, 1.7, 23)
        gelombang(m, ON + V(0, .3, 2), 1 + 30 * t, 2.8, .08 + .9 * t, 3)
        pecah(m, ON + V(0, .5, 5), t, 50, 14, 210, 1.2, (0, 8, 5), 1.8, (UBAN, KERTAS, ARANG))
    for i, d in enumerate((-1, 1)):
        o = ON + V(1.6 * d, 0, 19.5)
        sosok(m, T, ("ren", "kaito")[i], o, pi, ("siaga", "siaga2")[i], 1.0, 0, 0, 1.2, dict(BANGKIT[i], marah=.8))
        aura(m, T, o, (0, 4)[i], .55)
    pasang_barisan(m, T, "siaga", 210, 30, 62, 75, 4.0)
    bara_api(m, T, ON + V(0, 0, 3), 12, 70, 16, .4, 8, 0, .12)
    salju_perang(m, T, ON + V(0, 3, 14), 110, 12, .2)


def jenderal_(m, T):
    """Kalian bodoh. Aku hanya seorang jenderal."""
    langit_danau(m, T, ON + V(0, 12, 8), .18, .4)
    b = bicara(T)
    _lutut().gambar(m, T, ON, 0.0, dict(pecah=.95, patah=1, senyum_retak=1.0, mata=.85, buka=.9 * b * (95.6 < T < 98.5) + .05, tunduk=-.10, toleh=.10 * sin(1.1 * T)))
    for i, d in enumerate((-1, 1)):
        o = ON + V(1.5 * d, 0, 17.0)
        sosok(m, T, ("ren", "kaito")[i], o, pi, ("siaga", "siaga2")[i], 1.0, 0, 0, 1.2, dict(BANGKIT[i], marah=lerp(.8, .2, ease(98.0, 98.5, T)), mata=1.2))
        aura(m, T, o, (0, 4)[i], .5)
    bara_api(m, T, ON + V(0, 0, 3), 12, 80, 18, .4, 8, 0, .12)
    salju_perang(m, T, ON + V(0, 6, 12), 90, 9, .2)


# ------------------------------------------------------------ langit robek
GERBANG = V(0, 34, -78)


def robekan(m, c, h, w, u, T, kuat=1.0, benih=1):
    """Celah bergerigi yang terbuka di langit; di baliknya dunia yang terbakar."""
    if u < .01:
        return
    y = np.linspace(-1, 1, 49)
    r = np.random.default_rng(benih).random((2, 49))
    buka = np.clip(1 - np.abs(y) ** 1.6, 0, 1) * np.clip(u * 1.5 - .5 * np.abs(y), 0, 1)
    gigi = 1 + .55 * (r - .5) * np.where(np.arange(49) % 2, 1, -1)[None]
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
            nyala(m, q[j, e], .11 * h * (.5 + .5 * r[0, j]) * u, T, j, condong=tuple(1.2 * d * s), warna=0)
    for j in range(5):                                                         # retakan petir di sekitar tepinya
        a = q[8 + 8 * j, 0 if j % 2 else -1]
        for i in range(5):
            b = a + (1.5 + 2 * r[1, i + 5 * j]) * ((1 if not j % 2 else -1) * s) + V(0, 3 * (r[0, i + 5 * j] - .5), 0)
            m.rod(a, b, .22 * (1 - i / 6) * u, PIJAR, 7 if int(9 * T + j) % 3 else 0, 5)
            a = b


def robek_(m, T):
    """Di belakangnya, langit terkoyak."""
    u = ease(99.95, 101.0, T)
    langit_danau(m, T, ON + V(0, 14, 0), .15 + .55 * ease(100.4, 100.7, T) * (1 - .6 * ease(100.7, 101.2, T)), .4)
    robekan(m, DN + GERBANG, 40, 13, u, T)
    _lutut().gambar(m, T, ON, 0.0, dict(pecah=.95, patah=1, senyum_retak=1.0, mata=.9, buka=.35 * abs(sin(9 * T)), tunduk=-.30))
    for i, d in enumerate((-1, 1)):
        o = DN + V(1.5 * d, 0, -4)
        sosok(m, T, ("ren", "kaito")[i], o, pi, "tangkis", 1.0, 0, 0, 1.0, dict(BANGKIT[i], marah=.3, mata=1.2), (0, .1, -1.6 * u))
    pasang_barisan(m, T, "siaga", 190, 30, 60, 75, 5.0)
    k = ON + V(0, 8, 8)
    bara_api(m, 2.2 * T, k, 20, 170, 26, .6, 8, 0, .16)
    salju_perang(m, 2 * T, ON + V(0, 6, 16), 120, 13, .4)


# ============================================================ 11. takhta raja iblis
@lru_cache(None)
def _iblis(j):
    """Iblis kecil yang berlutut menghadap +z."""
    def f(m):
        w = (BATA, ARANG, NAVY)[j]
        putar(m, V(0, 0, 0), [.62, .66, .50, .42, .10], [0, .25, .95, 1.25, 1.45], CAT, w, tilt(.45), .9, .05, 9)
        c = V(0, 1.55, .85)
        bola(m, c, V(.42, .42, .42), CAT, tilt(.5), .05, w, 9, 7)
        for d in (-1, 1):
            tanduk(m, c + V(.22 * d, .28, .05), unit(V(.5 * d, 1, -.1)), V(-.3 * d, .4, 0), .62, .11, KREM, 4, 6, 0)
            m.ball(c + V(.16 * d, .02, .38), .075, PIJAR, 0, n=5, m=4)
            m.rod(V(.45 * d, 1.05, .5), V(.50 * d, .15, 1.15), .13, CAT, w, 5)
        m.rod(V(.75, 0, 1.0), V(.75, 2.9, .8), .05, CAT, BESI, 4)
        putar(m, V(.75, 2.8, .8), [.13, .10, .002], [0, .1, .6], PIJAR, 0, eye3, 1, 0, 5)
    return Cetakan(f)


def raja(m, T, c, buka, ketuk=0.0):
    """Raja iblis hanya tampak sebagai bayangan raksasa di takhtanya; matanya terbuka satu kali."""
    h = .25 * sin(1.1 * T)
    H = tilt(.16 - .10 * buka)
    B = (BESI_ONI, 5.0)
    putar(m, c + V(0, 0, .5), [.1, 6.4, 7.0, 6.4, 5.7, 7.4, 6.6, 2.2, .1], [0, .2, 2.4, 5.2, 8.4, 12.6, 15.2, 16.8, 17.0], *B, eye3, .66, .22, 29)
    for d in (-1, 1):                                                          # pelat dada dan perut
        bola(m, c + V(2.9 * d, 12.2 + h, 4.1), V(3.1, 2.5, 1.5), BESI_ONI, eye3, .20, 5.0, 17, 11)
        for j in range(3):
            bola(m, c + V(1.45 * d, 9.2 - 1.9 * j + .5 * h, 4.3 - .1 * j), V(1.4, .95, .8), BESI_ONI, eye3, .16, 5.0, 13, 9)
        for j in range(4):                                                     # jubah compang-camping dari bahu sampai lantai
            q = c + V((6.0 + 1.5 * j) * d, 14.5 - 1.1 * j, -1.6)
            putar(m, q, [.5, 1.5, 1.9, 1.2, .05], [0, -3.5, -9.0, -14.5, -18.5 + 1.2 * (j % 2)], CAT, BATA, roll(.05 * d * j), .45, .16, 11)
    putar(m, c + V(0, 4.6, 4.0), [.05, 1.5, 1.2, .05], [0, .3, 1.2, 1.4], CAT, EMAS, tilt(pi / 2), 1, .14, 17)
    for i in range(5):                                                         # rok zirah di antara lutut
        kotak(m, c + V(-3.0 + 1.5 * i, 1.0, 5.4 - .25 * abs(i - 2)), (1.35, 6.4, .35), CAT, BATA if i % 2 else ARANG, garis=.12)
    for d in (-1, 1):                                                          # bahu berduri, lengan di sandaran, lutut
        bola(m, c + V(7.4 * d, 14.2 + h, .4), V(3.0, 2.8, 2.9), BESI_ONI, garis=.2, v=5.0, n=19, b=13)
        for j in range(3):
            tanduk(m, c + V((6.6 + 1.5 * j) * d, 16.4 - .8 * j + h, .2), unit(V(.5 * d, 1, -.1)), V(.2 * d, 0, 0), 5.0 - j, .9, BATA, 6, 8, .12)
        m.rod(c + V(8.0 * d, 13.4, 1.0), c + V(8.8 * d, 8.2, 4.6), 1.7, *B, 13)
        m.rod(c + V(8.8 * d, 8.2, 4.6), c + V(8.6 * d, 7.6, 9.6), 1.45, *B, 13)
        for j in range(4):
            y = 7.8 + (.9 * max(0, sin(6.0 * T - .7 * j)) * ketuk if d > 0 else 0)
            tanduk(m, c + V((7.4 + .85 * j) * d, y, 10.4), unit(V(0, .10, 1)), V(0, -.55, 0), 2.6, .46, KREM, 5, 8, .07)
        m.rod(c + V(3.2 * d, 3.6, 2.0), c + V(3.9 * d, 3.8, 10.5), 2.1, *B, 13)
        m.rod(c + V(3.9 * d, 3.8, 10.5), c + V(4.1 * d, -5.0, 11.5), 1.8, *B, 13)
        bola(m, c + V(3.9 * d, 4.0, 11.0), V(2.5, 2.4, 2.4), BESI_ONI, eye3, .2, 5.0, 17, 11)
        tanduk(m, c + V(3.9 * d, 5.2, 12.4), unit(V(.2 * d, 1, .5)), V(0, .3, 0), 3.4, .8, BATA, 6, 8, .12)
        bola(m, c + V(4.1 * d, -5.6, 13.0), V(2.0, 1.3, 3.0), BESI_ONI, eye3, .2, 5.0, 17, 11)
    k = c + V(0, 20.2 + h, 1.6)
    bola(m, k, V(3.2, 3.6, 3.1), BESI_ONI, H, .2, 5.0, 27, 17)
    bola(m, k + H @ V(0, -2.4, .9), V(2.3, 1.6, 2.2), BESI_ONI, H, .18, 5.0, 21, 13)
    for d in (-1, 1):
        tanduk(m, k + V(2.0 * d, 2.2, 0), unit(V(1.0 * d, .75, 0)), V(-.35 * d, .9, 0), 10.5, 1.15, BATA, 11, 12, .16)
        tanduk(m, k + V(1.1 * d, 3.0, .3), unit(V(.45 * d, 1, .1)), V(-.10 * d, .2, 0), 6.5, .75, ARANG, 8, 10, .12)
        if buka > .01:
            e = k + H @ V(1.25 * d, .25, 2.75)
            bola(m, e, V(.98, .42 * buka, .35), PIJAR, H @ roll(.32 * d), .10, 0, 17, 11)
            bola(m, e + H @ V(0, 0, .18), V(.55, .26 * buka, .30), PIJAR, H @ roll(.32 * d), 0, 7, 13, 9)
    a = 2 * pi * np.arange(13) / 13                                            # mahkota api
    for j, z in enumerate(a):
        nyala(m, k + V(2.5 * sin(z), 2.7, 2.3 * cos(z)), 1.55 + .5 * sin(2.1 * j), T, j, warna=0)


def takhta_(m, T):
    """Seribu iblis berlutut mengelilingi takhta yang terbakar. Rajanya bahkan belum berdiri."""
    suasana(m, T, DM + TAKHTA + V(0, 14, 20), .25 + .25 * ease(105.8, 106.3, T), 0)
    kubah(m, 4)
    c = DM + TAKHTA
    r = np.random.default_rng(14).random((3, 1100))
    R = 30 + 84 * np.sqrt(r[0])
    a = -1.25 + 2.5 * r[1]
    p = np.stack((R * np.sin(a), 0 * R, R * np.cos(a)), 1)
    p = p[(np.abs(p[:, 0]) > 4.2)]
    ok = np.linalg.norm(c + p + V(0, 1.5, 0) - m.eye, axis=1) > 5
    for j in range(3):
        i = ok & (np.arange(len(p)) % 3 == j)
        q = p[i]
        _iblis(j).taruh(m, c + q, np.arctan2(-q[:, 0], -q[:, 2]), 1.25 + .3 * r[2][:len(p)][i])
    raja(m, T, c + V(0, 15.4, -10.0), ease(105.75, 106.15, T), ease(104.4, 105.0, T))
    for j, d in enumerate((-1, 1, -1, 1)):                                     # para jenderal lain
        x = (20, 20, 31, 31)[j] * d
        sosok(m, T, "oni", c + V(x, 0, (15, 15, 8, 8)[j]), -.25 * d, ("tegak", "siaga")[j % 2], (5.2, 5.6, 6.4, 6.0)[j], 0, 0, 1.0, dict(mata=.9, buka=.05))
    b = np.array([V(d * (12 + 2.6 * j), 2.2 * (7 - j) - .5, 13.5 - 1.8 * j) for d in (-1, 1) for j in range(7)])
    kobaran(m, T, c + b, 3.4, 0, 3)
    kobaran(m, T, c + V(0, 15.4, -8) + np.array([V(d * (9.5 + 1.2 * j), 8 + 5 * j, -5.5) for d in (-1, 1) for j in range(4)]), 5.2, 0, 9)
    bara_api(m, T, c + V(0, 4, 26), 30, 180, 34, .4, 8, 0, .20)


# ============================================================ 12. satu klan
def _merah_gerbang(m, T, c, cahaya=.18):
    langit_danau(m, T, c, cahaya + .04 * sin(9 * T), .4)
    robekan(m, DN + GERBANG, 44, 16, 1.0, T)


def _pasukan_belakang(m, T, angkat=None, n=420):
    """Samurai dan ninja berdiri berselang-seling di belakang mereka."""
    r = np.random.default_rng(91).random((4, n))
    kol = 21
    i, j = np.divmod(np.arange(n), kol)
    p = np.stack(((j - kol // 2) * 2.5 + .7 * (r[0] - .5) + .6 * (i % 2), 0 * r[0], 5.0 + 2.7 * i + .7 * (r[1] - .5)), 1)
    jenis = "siaga" if angkat is None else np.where(T > angkat + .012 * p[:, 2] + .25 * r[2], "acung", "siaga")
    prajurit(m, DN + p, pi + .15 * (r[3] - .5), jenis, T, 18, np.where((i + j) % 2, .9, .1))


@lru_cache(None)
def _dua_akhir():
    return [Pelaku([(107.0, 1.05 * d, 0, 0, pi), (114.6, 1.05 * d, 0, 0, pi), (115.4, 1.05 * d, 0, -1.2, pi), (121.0, 1.05 * d, 0, -13.0, pi)], [(107.0, "tegak"), (110.9, "tegak"), (111.6, "acung"), (113.6, "acung"), (114.4, ("siaga", "siaga2")[d > 0]), (115.2, "tegak"), (121.0, "tegak")], g) for g, d in (("ren", -1), ("kaito", 1))]


def _berdua_akhir(m, T, toleh=(0, 0), tunduk=(0, 0), senjata=1.2):
    for i, k in enumerate(_dua_akhir()):
        o, *_ = k.gambar(m, T, DN, senjata, dict(BANGKIT[i], marah=.55, senyum=-.2, toleh=toleh[i], tunduk=tunduk[i], sinar=.85), (0, .1, .9))
        aura(m, T, DN + k.letak(T)[:3], (0, 4)[i], .45)


def pandang_(m, T):
    """Ren menatap Kaito. Kaito menatap gerbang."""
    _merah_gerbang(m, T, DN + V(0, 5, -8), .24)
    a = ease(107.45, 107.85, T) * (1 - .7 * ease(109.1, 109.5, T))
    b = ease(107.7, 108.1, T) * (1 - ease(108.5, 108.95, T))
    _berdua_akhir(m, T, (-.95 * a, .95 * b), (0, -.22 * ease(108.6, 109.0, T)), .8)
    _pasukan_belakang(m, T, None, 252)
    bara_api(m, 1.5 * T, DN + V(0, 0, 0), 9, 80, 9, .4, 8, 0, .07)
    salju_perang(m, T, DN, 90, 9, .25)


def klan_(m, T):
    """Di belakang mereka, dua puluh ribu prajurit mengangkat pedang sebagai satu klan."""
    _merah_gerbang(m, T, DN + V(0, 6, 4), .20 + .10 * denyut(111.6, 113.6, T))
    _berdua_akhir(m, T)
    _pasukan_belakang(m, T, 111.45, 630)
    for j in range(8):
        c = DN + V((-22, -13, 13, 22)[j % 4], 0, 13 + 22 * (j // 4))
        if np.linalg.norm(c + V(0, 5, 0) - m.eye) > 9:
            panji_klan(m, c, T, (j + j // 4) % 2, 10, 1.5, j, pi)
    bara_api(m, 1.5 * T, DN + V(0, 0, 4), 16, 120, 16, .4, 8, 0, .10)
    salju_perang(m, T, DN + V(0, 2, 4), 110, 12, .25)


def pengamat(m, T, o, yaw, s=1.0):
    """Sosok gundul berjubah jingga dengan tongkat panjang, terlihat dari belakang: petunjuk untuk bagian berikutnya."""
    n0 = len(m.v)
    g = .06 * sin(2.2 * T)
    putar(m, V(0, 0, 0), [.02, .78, .70, .50, .40, .42, .30, .02], [0, .02, .30, 1.15, 1.45, 1.85, 2.18, 2.20], CAT, JINGGA, eye3, .82, .040, 25)
    putar(m, V(0, 0, 0), [.44, .46, .43], [1.36, 1.44, 1.56], CAT, BATA, eye3, .86, .02, 21)
    m.rod(V(-.30, 2.16, -.12), V(.40, 1.28, -.36), .13, CAT, KUNING, 9)
    m.rod(V(-.30, 2.16, .12), V(.40, 1.28, .36), .13, CAT, KUNING, 9)
    bola(m, V(0, 2.62, .04), V(.46, .49, .46), CAT, eye3, .036, PASIR_K, 25, 17)
    for d in (-1, 1):
        bola(m, V(.46 * d, 2.58, .02), V(.05, .10, .07), CAT, eye3, .016, PASIR_K, 9, 7)
    for j in range(15):                                                        # tasbih di leher
        a = 2 * pi * j / 15
        bola(m, V(.40 * sin(a), 2.10 - .10 * cos(a), .30 * cos(a)), V(.062, .062, .062), CAT, eye3, .012, COKELAT, 9, 7)
    for i in range(6):                                                         # ujung jubah tertiup angin
        a = V(-.35 + .10 * i, 1.4, -.40)
        for j in range(4):
            b = a + V(-.28, -.16 + .10 * sin(5 * T - j + i), -.05)
            m.rod(a, b, .085 - .012 * j, CAT, JINGGA, 6)
            a = b
    t = V(.78, 0, .10)
    m.rod(V(.36, 2.02, .05), t + V(0, 1.75, 0), .13, CAT, JINGGA, 9)
    m.ball(t + V(0, 1.75, 0), .13, CAT, PASIR_K, n=11, m=8)
    m.rod(t, t + V(0, 4.3, 0), .058, CAT, BULU_TUA, 9)
    m.rod(t, t + V(0, 4.3, 0), .088, 3, 0, 9)
    for y in (.05, 4.2):
        m.rod(t + V(0, y, 0), t + V(0, y + .22, 0), .080, CAT, EMAS, 9)
    A = rot(yaw)
    for i in range(n0, len(m.v)):
        z = m.v[i] = np.array(m.v[i], "f4")
        z[:, :3] = s * z[:, :3] @ A.T + o
        z[:, 3:6] = z[:, 3:6] @ A.T


from ninja import PASIR_ as PASIR_K  # noqa: E402
INTAI = DN + PUNCAK + V(-3.0, 23.6, -3.0)


LURUH = (113.60, 117.25)


def _oni_akhir(m, T, mata=.3, tunduk=0.0):
    sosok(m, T, "oni", ON, 0, "lutut2", BESAR, 0, 0, 0.0, dict(pecah=.98, patah=1, mata=mata, tunduk=tunduk))


@lru_cache(None)
def _butir_abu(n=5200):
    """Titik-titik di permukaan tubuh oni; tiap butir abu lepas saat tepi luruh melewatinya."""
    from engine.core import Mesh
    s = Mesh()
    s.eye = V(0, 12, 60.0)
    _oni_akhir(s, 0.0, .1, .22)
    q = s.pack()[0][:, :3].astype(float)
    r = np.random.default_rng(77)
    p = q[r.integers(0, len(q), n)]
    y = p[:, 1]
    u = ((1 - y / 32) * .80 + .18 + .06) / 1.22                                # sama dengan sisaLuruh() dengan nilai acak tengah
    return p, np.interp(np.clip(u, 0, 1), *_kemajuan()), r.random((5, n))


def _kemajuan():
    t = np.linspace(*LURUH, 60)
    return np.linspace(0, 1, 60), t


@lru_cache(None)
def _serpih_abu(w):
    return Cetakan(lambda m: bola(m, V(0, 0, 0), V(.5, .34, .42), CAT, tilt(.4), 0, w, 6, 5))


def jenderal_menjadi_abu(m, T):
    """Tubuh yang kalah luruh perlahan dari tanduk sampai kaki; abunya terbang terbawa angin."""
    a, b = LURUH
    u = min(1.0, max(0.0, (T - a) / (b - a)))
    if u < 1:
        n0 = len(m.v)
        _oni_akhir(m, T, .3 * (1 - ease(114.3, 114.9, T)) + .02, .22 * ease(114.3, 115.2, T))
        if u > 0:
            for i in range(n0, len(m.v)):
                z = m.v[i] = np.array(m.v[i], "f4")
                if z[0, 9] == 3:                                               # garis tepi ikut luruh
                    z[:, 9] = 242
                z[:, 10] += 100.0 * (1 + round(200 * u))
    p, lahir, r = _butir_abu()
    umur = 1.0 + 1.5 * r[0]
    t = (T - lahir - .25 * (r[1] - .5)) / umur
    ok = (t > 0) & (t < 1)
    if ok.any():
        w, s = t[ok], (t * umur)[ok]
        angin = np.stack((5.5 * s + 1.6 * s * s, 1.0 * s + 1.5 * s * s * r[2][ok], -1.0 * s), 1)
        olak = np.stack((np.sin(3.1 * s + 9 * r[3][ok]), np.cos(2.7 * s + 7 * r[4][ok]), np.sin(2.3 * s + 5 * r[2][ok])), 1) * (.9 * w)[:, None]
        x = p[ok] + angin + olak
        g = (.13 + .27 * r[4][ok] ** 3) * np.sin(pi * np.clip(w, 0, 1) ** .55) ** .8
        c = r[3][ok]
        for j, k in enumerate((ARANG, BESI)):
            i = (c < .86) & (np.arange(len(c)) % 2 == j)
            if i.any():
                _serpih_abu(k).taruh(m, x[i], 9 * c[i], g[i])
        i = c >= .86
        if i.any():
            bara(m, x[i], .40 * g[i], 0)


def mulai_(m, T):
    """Mereka melangkah menuju gerbang; dari puncak bukit, seseorang memperhatikan."""
    _merah_gerbang(m, T, DN + V(0, 8, -20), .20)
    _berdua_akhir(m, T)
    _pasukan_belakang(m, T, 90.0, 630)
    jenderal_menjadi_abu(m, T)
    pengamat(m, T, INTAI, ke(INTAI, DN + GERBANG), 1.0)
    bara_api(m, 1.5 * T, DN + V(0, 0, -4), 16, 90, 16, .4, 8, 0, .10)
    salju_turun(m, T, m.eye * V(1, 1, 1) + unit(DN + GERBANG - m.eye) * 9 - V(0, 5, 0), 9, 110, .2, 11, 41, 1.6)


SHOTS = (
    bidik("serbu_", busur((0, ON, 12, 38, 7.0, ON + V(0, 9.5, 0), 60, -3), (1.9, ON, 0, 25, 11.0, ON + V(0, 8.0, 0), 60, 0), (3.65, ON, -20, 8.0, 3.4, ON + V(0, 2.7, 0), 50, 2)), "danau", tuple(ON), 60, .16, ((.2, 3.4),)),
    bidik("senyum2", busur((3.6, ON, -34, 6.4, 1.4, ON + V(0, 2.9, .1), 42, 3), (4.79, ON, -8, 5.35, 1.9, ON + V(0, 2.93, .1), 41, .5), (5.98, ON, 18, 4.3, 2.4, ON + V(0, 2.95, .1), 40, -2)), "danau", tuple(ON), 22, .25),
    bidik("topeng2", busur((5.95, ON, 26, 4.8, 2.8, ON + V(-.1, 2.8, .2), 42, -2), (7.2, ON, -6, 4.2, 2.6, ON + V(-.1, 2.75, .25), 42, 0), (8.65, ON, -30, 4.6, 1.9, ON + V(-.1, 2.75, .2), 44, 3)), "danau", tuple(ON), 18, .25),
    bidik("tumbuh", busur((8.6, ON, -40, 9.0, 1.2, ON + V(0, 2.8, 0), 54, 4), (10.0, ON, -10, 21.0, 1.3, ON + V(0, 7.0, 0), 58, 0), (11.8, ON, 30, 31.0, 2.6, ON + V(0, 12.2, 0), 58, -2), (14.25, ON, 66, 36.0, 13.0, ON + V(0, 11.0, 0), 56, 2)), "danau", tuple(ON), 50, .16, ((9.0, 14.0),), ((9.25, 9.7), (11.75, 12.6))),
    bidik("kebal_", busur((14.2, ON, -52, 34, 5.0, ON + V(-2, 9.5, 2), 57, -3), (15.6, ON, -8, 32, 9.0, ON + V(0, 10.0, 2), 56, 0), (16.7, ON, 24, 28, 7.0, ON + V(0, 11, 1), 56, 1), (17.98, ON, 48, 27, 3.0, ON + V(0, 12, 1), 57, 3)), "danau", tuple(ON), 50, .16, ((14.3, 17.8),)),
    bidik("gada_", busur((17.95, ON, 62, 34, 20, ON + V(0, 7, 6), 58, 4), (19.4, ON, 34, 33, 9, ON + V(0, 7.5, 7), 58, 0), (20.3, ON, 8, 36, 6, ON + V(-1, 8.5, 8), 60, -2), (21.7, ON, -22, 44, 17, ON + V(-3, 7, 10), 60, -4)), "danau", tuple(ON + V(0, 0, 8)), 60, .16, ((18.0, 21.6),), ((19.6, 20.4),)),
    bidik("jatuh_", busur((21.65, DN, -34, 22, 14, DN + V(0, 6.0, -6), 60, -4), (22.8, DN, -10, 17, 5, DN + V(0, 7.5, -10), 60, 0), (23.95, DN, 12, 12.5, 2.0, DN + V(0, 8.6, -14), 62, 2)), "danau", tuple(DN), 44, .18),
    bidik("janji_", busur((23.9, JB, -30, 9.0, 5.1, JB + V(0, 3.9, .1), 42, -2), (25.35, JB, -4, 7.9, 4.8, JB + V(0, 3.85, .1), 41, 0), (26.8, JB, 22, 6.8, 4.5, JB + V(0, 3.8, .1), 40, 2)), "malam", tuple(JB + V(0, 2, 0)), 16, .25),
    bidik("tawa_", busur((26.75, ON + V(0, 0, 7), -22, 18.0, 17.0, ON + V(0, 18.5, 5), 48, -3), (27.75, ON + V(0, 0, 7), 16, 15.5, 19.0, ON + V(0, 18.8, 5), 48, 3)), "danau", tuple(ON + V(0, 0, 6)), 44, .18),
    bidik("bayang_", di(JB, (27.7, (-8.8, 5.6, .7), (2.0, 3.2, 0), 47, -2), (28.7, (-7.6, 5.0, .2), (2.4, 3.2, 0), 46, 0), (29.78, (-6.6, 4.5, -.3), (3.0, 3.2, 0), 45, 2)), "malam", tuple(JB + V(0, 2, 0)), 20, .25),
    bidik("mata_", busur((29.75, DN + V(.35, 0, 0), 70, 1.5, 5.4, DN + V(.38, .3, 0), 47, -2), (31.65, DN + V(.3, 0, 0), 104, 1.4, 4.2, DN + V(.36, .35, 0), 44, 3)), "danau", tuple(DN), 12, .3),
    bidik("bangkit_", busur((31.6, DN, 158, 6.4, .9, DN + V(0, 1.2, 0), 52, 4), (32.7, DN, 92, 6.8, 1.1, DN + V(0, 1.8, -.6), 54, 1), (33.95, DN, 10, 9.0, 1.1, DN + V(0, 6.0, -8), 60, -2)), "danau", tuple(DN), 24, .2),
    bidik("lari_", pantau(Dua(_bangkit()), DN, (33.9, 150, 7.0, 1.4, 1.8, 54, -3), (34.9, 70, 7.0, 1.4, 2.2, 56, 0), (35.7, 14, 8.0, 1.6, 5.6, 62, 2), (36.45, -14, 9.6, 2.6, 7.4, 64, 4)), "danau", tuple(DN + V(0, 0, -6)), 30, .2, ((34.0, 36.4),)),
    bidik("panjat_", pantau(Dua(_panjat()), ON, (36.4, 26, 17.0, 5.5, 4.0, 60, 4), (37.4, 60, 17.0, 4.5, 2.4, 58, 0), (38.3, 44, 15.0, 3.5, 1.6, 57, -2), (39.2, -6, 13.0, 1.6, 1.0, 56, 0), (40.4, -52, 15.0, 4.0, .6, 57, 4), berat=1.0, naik=1.0, nama="panjat_"), "danau", tuple(ON + V(0, 0, 4)), 46, .18, ((36.4, 40.3),), ((36.96, 37.3), (38.95, 39.2))),
    bidik("tepis_", pantau(Dua(_tepis()), ON, (40.35, -40, 16.0, 3.0, .6, 58, 4), (41.1, -14, 18.0, 5.0, .4, 60, 0), (42.0, 26, 15.0, 3.6, 1.6, 58, -2), (43.0, 60, 11.0, 1.6, 1.8, 56, -4), berat=1.0, naik=1.0, nama="tepis_"), "danau", tuple(DN + V(0, 0, -4)), 54, .18, ((40.4, 42.6),), ((40.7, 41.0), (41.8, 42.1))),
    bidik("hantam_", busur((42.95, PL + V(0, 0, -6), 38, 40, 27, PL + V(0, 8, -14), 58, 4), (43.95, PL + V(0, 0, -6), 16, 35, 10, PL + V(0, 9, -13), 58, 0), (45.18, PL + V(0, 0, -6), -14, 40, 24, PL + V(0, 3, -6), 60, -4)), "danau", tuple(PL), 60, .16, ((43.0, 45.1),), ((43.98, 44.5),)),
    bidik("tenggelam_", busur((45.15, PL, -20, 30, 34, PL + V(0, 0, -2), 57, -4), (46.68, PL, 22, 19, 17, PL + V(0, .5, 1), 57, 3)), "danau", tuple(PL), 50, .16, ((45.2, 46.6),)),
    bidik("tolong_", busur((46.65, PL + V(2, 0, 6.6), 58, 7.4, 3.4, PL + V(2, .9, 7.0), 48, 3), (48.2, PL + V(2, 0, 6.6), 82, 6.2, 2.0, PL + V(2, .9, 6.9), 48, 0), (49.95, PL + V(2, 0, 6.2), 108, 7.4, 2.4, PL + V(2, 1.6, 6.0), 50, -3)), "danau", tuple(PL + V(2, 0, 6)), 20, .24),
    bidik("berdua_", busur((49.9, PL, 10, 9, 24, PL + V(0, .3, 0), 50, -6), (52.0, PL + V(.2, 0, 0), 66, 4.5, 11.0, PL + V(.25, .3, 0), 48, 0), (54.75, PL + V(.3, 0, 0), 104, 1.5, 4.6, PL + V(.38, .4, 0), 45, 3)), "danau", tuple(PL), 20, .24),
    bidik("ikat_", busur((54.7, PL + V(.15, 0, 0), 100, 1.5, 4.0, PL + V(.10, .55, 0), 42, 2), (56.6, PL + V(.1, 0, 0), 122, 1.4, 3.3, PL + V(.06, .62, 0), 40, 0), (58.75, PL + V(.1, 0, 0), 150, 1.4, 3.5, PL + V(.04, .62, 0), 41, -3)), "danau", tuple(PL), 8, .32),
    bidik("bangun_", busur((58.7, PL, 150, 1.4, 2.9, PL + V(.1, .6, 0), 42, -2), (59.45, PL, 176, 2.4, 3.6, PL + V(0, .7, 0), 46, 0), (59.95, PL, 206, 10.5, 5.6, PL + V(0, 3.2, 0), 54, 3), (60.45, PL, 226, 14.5, 7.0, PL + V(0, 5.0, 0), 56, 4)), "danau_", tuple(PL), 24, .24, ((59.45, 60.4),), ((59.5, 60.1),)),
    bidik("apies_", busur((60.4, PL, -50, 3.8, 3.4, PL + V(0, 3.2, 0), 46, -3), (61.6, PL, 4, 4.6, 3.9, PL + V(0, 3.4, 0), 47, 0), (62.8, PL, 76, 9.0, 5.4, PL + V(0, 4.0, 0), 54, 2), (64.3, PL, 160, 13.0, 9.0, PL + V(0, 4.0, 0), 56, 4)), "danau", tuple(PL), 34, .22, ((61.7, 64.2),)),
    bidik("luka_", busur((64.25, DN, -20, 5.0, 2.9, DN + V(0, 3.05, 0), 44, -2), (65.5, DN, 0, 4.4, 3.4, DN + V(0, 3.35, 0), 42, 0), (66.7, DN, 16, 3.6, 3.7, DN + V(0, 3.65, .1), 42, 2)), "danau", tuple(DN), 16, .28, (), ((65.62, 66.0),)),
    bidik("naga_", pantau(KepalaNaga(), DN, (66.65, -30, 24, -1.0, 2.0, 62, -5), (67.9, 14, 27, -8.0, -4.0, 60, 0), (68.9, 58, 19, 5.0, -1.0, 58, 3), (69.9, 120, 15, 3.0, .5, 57, 2), (71.2, 60, 19, 4.0, .5, 58, -3), berat=.9, naik=1.0), "danau", tuple(DN), 60, .16, ((66.8, 71.0),), ((67.95, 68.5),)),
    bidik("besi_", busur((71.15, ON + V(-2, 0, 8), 34, 31, 9.0, ON + V(-3, 13, 6), 58, 4), (72.0, ON + V(-3, 0, 8), 4, 25, 17.0, ON + V(-6, 15.5, 6), 56, 0), (73.4, ON + V(-2, 0, 8), -26, 25, 14.0, ON + V(-3, 15.0, 6), 57, -2), (74.15, ON + V(-2, 0, 8), -44, 29, 11.0, ON + V(-2, 14, 6), 58, -4)), "danau", tuple(ON + V(0, 0, 8)), 50, .18, ((71.2, 74.0),), ((71.97, 72.3), (73.44, 73.8))),
    bidik("tempa_", busur((74.1, ON + V(-3, 0, 8), -36, 25, 22.0, ON + V(-4, 16, 7), 56, -3), (75.4, ON + V(-3, 0, 8), 6, 21, 23.0, ON + V(-4, 16.6, 7), 56, 0), (76.7, ON + V(-3, 0, 8), 40, 20, 21.0, ON + V(-6, 16.8, 7), 55, 2), (77.8, ON + V(-3, 0, 8), 14, 19, 17.4, ON + V(-6, 16, 7), 54, 0), (79.35, ON + V(-1, 0, 8), -30, 29, 13.0, ON + V(-2, 14.5, 5), 58, -4)), "danau", tuple(ON + V(0, 0, 8)), 50, .18, ((74.2, 79.2),), ((76.62, 76.9), (78.42, 78.9))),
    bidik("surya_", busur((79.3, ON, 44, 40, 5, ON + V(0, 12, 0), 60, 4), (80.5, ON, 8, 37, 14, ON + V(0, 14, 0), 59, 0), (81.95, ON, -40, 38, 25, ON + V(0, 15, 0), 58, -4)), "danau", tuple(ON), 60, .16, ((79.4, 81.8),)),
    bidik("musim_", busur((81.9, ON, -46, 40, 30, ON + V(1, 38, 1), 62, -4), (82.9, ON, -14, 41, 22, ON + V(1, 31, 1), 62, 0), (83.55, ON, 8, 40, 12, ON + V(0, 17, 0), 61, 2), (84.3, ON, 26, 38, 9, ON + V(0, 14, 0), 58, 3)), "danau", tuple(ON), 60, .16, ((82.0, 84.0),), ((83.55, 84.1),)),
    bidik("senyum_retak_", busur((84.25, ON + V(0, 0, 6), -26, 19, 17.5, ON + V(0, 20.2, 5), 50, -3), (85.6, ON + V(0, 0, 6), 0, 15.0, 19.0, ON + V(0, 20.0, 6), 47, 0), (87.85, ON + V(0, 0, 6), 30, 15.5, 20.5, ON + V(0, 20.0, 6), 48, 3)), "danau", tuple(ON + V(0, 0, 6)), 44, .18, (), ((85.4, 85.8), (86.0, 86.2))),
    bidik("satu_", busur((87.8, DN, 214, 4.6, 2.2, DN + V(0, 1.8, -.4), 44, 3), (88.7, DN, 176, 5.4, 1.8, DN + V(0, 2.3, -.4), 48, 0), (89.55, DN, 140, 8.6, 1.4, DN + V(0, 3.6, -.4), 55, -4)), "danau_", tuple(DN), 20, .26, ((88.6, 89.4),)),
    bidik("tebas_", busur((89.5, ON, 34, 38, 41, ON + V(0, 33, 8), 60, 5), (90.15, ON, 12, 36, 27, ON + V(0, 19, 6), 60, 0), (91.0, ON, -34, 36, 7, ON + V(0, 12, 5), 60, -4), (91.9, ON, -8, 34, 3.0, ON + V(0, 10.5, 6), 60, 0), (92.9, ON, 14, 36, 5, ON + V(0, 10, 4), 60, 3)), "danau", tuple(ON + V(0, 0, 4)), 60, .16, ((89.6, 92.6),), ((90.38, 90.8), (91.95, 92.4))),
    bidik("lutut_", busur((92.85, ON, 40, 36, 4, ON + V(0, 9.5, 2), 58, 3), (93.8, ON, 18, 33, 3.4, ON + V(0, 8, 4), 57, 0), (95.7, ON, -26, 30, 8, ON + V(0, 8, 6), 56, -3)), "danau", tuple(ON + V(0, 0, 6)), 56, .16, (), ((93.72, 94.2),)),
    bidik("jenderal_", busur((95.65, ON + V(0, 0, 6), -34, 17, 10.5, ON + V(0, 13, 5), 48, -3), (97.3, ON + V(0, 0, 6), 4, 14.5, 11.5, ON + V(0, 13.2, 5), 48, 0), (99.5, ON + V(0, 0, 6), 34, 26, 5.0, ON + V(0, 9, 6), 56, 3)), "danau", tuple(ON + V(0, 0, 6)), 44, .18),
    bidik("robek_", busur((99.45, DN, 8, 24, 3.0, DN + V(0, 14, -26), 60, 3), (101.3, DN, -14, 34, 9.0, DN + V(0, 25, -50), 62, -3)), "danau", tuple(DN + V(0, 0, -12)), 60, .15, (), ((100.45, 101.1),)),
    bidik("takhta_", di(DM + TAKHTA, (101.25, (30, 44, 128), (0, 12, 0), 58, 5), (102.6, (12, 22, 98), (0, 14, 0), 58, 2), (104.2, (-10, 5, 70), (0, 20, -4), 58, 0), (105.7, (-6, 14, 46), (0, 27, -6), 56, -1), (107.45, (0, 28, 28), (0, 34, -8), 52, 0)), "neraka", tuple(DM + TAKHTA + V(0, 0, 20)), 90, .10, ((101.4, 104.0),), ((105.8, 106.3),)),
    bidik("pandang_", busur((107.4, DN, 206, 4.6, 2.5, DN + V(0, 2.4, 0), 46, 3), (108.5, DN, 179, 5.05, 2.25, DN + V(0, 2.45, 0), 46.5, 0), (109.6, DN, 152, 5.6, 2.0, DN + V(0, 2.5, 0), 47, -3)), "danau_", tuple(DN), 20, .25),
    bidik("klan_", busur((109.55, DN, 162, 8.0, 1.4, DN + V(0, 2.8, 0), 54, -3), (110.9, DN, 182, 12, 3.6, DN + V(0, 3.0, 6), 57, 0), (112.2, DN, 206, 19, 11, DN + V(0, 1.6, 9), 58, 2), (113.2, DN, 226, 31, 24, DN + V(0, 1.0, 14), 58, 3), (114.35, DN, 240, 40, 33, DN + V(0, 0, 14), 58, 4)), "danau_", tuple(DN + V(0, 0, 14)), 60, .15, ((111.0, 114.0),)),
    bidik("mulai_", di(DN, (114.3, (.9, 1.4, 8.6), (.56, 4.12, .05), 62, 3), (115.7, (.5, 2.0, 6.6), (.35, 4.57, -2.04), 62, 0), (116.9, (3.5, 6, 9), (0, 11, -26), 60, -1), (117.7, (40, 23, 47), (0, 14, -34), 58, -3), (118.45, (60.7, 28.9, 69.6), (54.26, 26.68, 57.36), 57, -1), (119.8, (62.6, 28.9, 71.8), (56.28, 26.51, 59.54), 56, 0)), "danau", tuple(DN), 80, .10, ((115.0, 118.0),)),
)
ISI = {s.name: globals()[s.name] for s in SHOTS}


def animate(m, t):
    ISI[m.shot](m, waktu(m.shot, t))


CUES = [                                                                       # isyarat bawaan mesin; ski, wind, rumble tidak dipakai (terdengar seperti desis)
    (6.0, "click"), (6.4, "click"), (7.15, "pass"), (9.25, "crack"), (9.25, "thump"), (11.75, "thump"), (16.74, "thump"), (18.5, "pass"),
    (19.76, "crack"), (19.76, "thump"), (21.05, "thump"), (22.45, "thump"), (23.25, "thump"), (26.0, "click"), (31.9, "step"), (32.45, "step"),
    (34.05, "step"), (34.31, "step"), (34.57, "step"), (34.83, "step"), (35.09, "step"), (35.35, "step"), (35.61, "step"), (35.87, "step"),
    (36.13, "step"), (36.95, "crack"), (36.95, "thump"), (37.05, "pass"), (37.15, "pass"), (37.4, "step"), (37.53, "step"), (37.66, "step"),
    (37.79, "step"), (37.92, "step"), (38.05, "step"), (38.18, "step"), (38.31, "step"), (38.5, "pass"), (38.62, "pass"), (39.32, "crack"),
    (39.83, "thump"), (40.85, "crack"), (40.85, "thump"), (42.22, "thump"), (42.57, "step"), (43.98, "crack"), (43.98, "thump"), (47.4, "step"),
    (49.3, "step"), (49.6, "step"), (55.9, "click"), (56.65, "pass"), (57.4, "click"), (58.8, "chime"), (59.5, "crack"), (59.5, "thump"),
    (62.0, "thump"), (64.35, "chime"), (65.62, "thump"), (67.95, "crack"), (67.95, "thump"), (69.4, "pass"), (70.3, "pass"), (71.97, "thump"),
    (73.44, "thump"), (74.45, "step"), (74.67, "step"), (74.89, "step"), (75.11, "step"), (75.33, "step"), (76.62, "crack"), (76.62, "thump"),
    (78.42, "crack"), (78.42, "thump"), (79.6, "pass"), (82.2, "pass"), (83.55, "crack"), (83.55, "thump"), (85.4, "click"), (85.75, "click"),
    (86.05, "click"), (86.6, "click"), (87.1, "click"), (88.1, "click"), (88.72, "chime"), (88.72, "thump"), (90.41, "crack"), (90.41, "thump"),
    (91.19, "thump"), (92.45, "crack"), (92.45, "thump"), (93.72, "thump"), (100.45, "crack"), (100.45, "thump"), (115.2, "step"), (115.5, "step"),
    (115.8, "step"), (116.1, "step"), (116.4, "step"), (116.7, "step"), (117.0, "step"), (117.3, "step"),
]


scene = Scene(length=119.8, fps=30, music=0.0, audio_start=0, shots=SHOTS, world=dunia, animate=animate, cast=tuple(K_.SPEC[k] for k in ("ren", "kaito", "biksu")), shader=(Path(__file__).resolve().parent / "salju.glsl").read_text(encoding="utf-8"), cues=CUES)
