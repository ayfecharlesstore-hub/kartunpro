"""Alat bersama adegan: kamera, jam, gerak lambat, dan pembungkus tokoh yang dihaluskan."""
import sys
from functools import lru_cache
from math import cos, exp, pi, sin
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "umum"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine.camera import Shot  # noqa: E402
from engine.core import V, align, ease, eye3, lerp, roll, rot, tilt, unit, up  # noqa: E402
from engine.lighting import SUNS  # noqa: E402
from scipy.interpolate import PchipInterpolator  # noqa: E402
import desa_kata  # noqa: E402,F401
import halus as HL  # noqa: E402
import tokoh as K_  # noqa: E402
import krall as KR_  # noqa: E402
from tokoh import S, bicara as _bicara  # noqa: E402

SUNS.update(siang=((-.30, .56, .78), 0.0, 0.0), siang_=((.34, .52, -.78), 0.0, 0.0), samping=((.80, .50, .34), 0.0, 0.0), samping_=((-.80, .50, .34), 0.0, 0.0), emas=((-.30, .44, .84), .30, 0.0))


def bidik(nama, kunci, cahaya="siang", pusat=(0, 0, 0), lebar=26, sd=.20, fast=(), rush=()):
    """Kunci kamera (detik, letak, titik lihat, lensa, miring); geraknya diteruskan 0,9 detik melewati kedua potongan."""
    k = [np.r_[t, e, q, f, (b[0] if b else 0.0)] for t, e, q, f, *b in kunci]
    for i in range(1, len(k)):
        k[i][0] = max(k[i][0], k[i - 1][0] + .02)
    if len(k) == 3 and .4 < (k[1][0] - k[0][0]) / (k[2][0] - k[1][0]) < 2.5 and k[2][0] - k[0][0] > .6:
        t = np.array([x[0] for x in k])
        p = np.polyfit(t - t[0], np.array(k), 2)
        d = (t[-1] - t[0]) / 4
        k = [np.polyval(p, d * j) for j in range(-9, 14)]
    else:
        for i, j, d in ((0, 1, -.9), (-1, -2, .9)):
            laju = (k[j] - k[i]) / (k[j][0] - k[i][0])
            d = np.sign(d) * min(abs(d), 1.5 * abs(k[j][0] - k[i][0]))           # kunci yang rapat: jangan diteruskan sampai lensanya rusak
            k.insert(0 if i == 0 else len(k), k[i] + laju * d)
    k = [np.r_[x[:7], np.clip(x[7], 24, 84), x[8:]] for x in k]                 # terusan di luar adegan tidak boleh merusak lensa
    return Shot(nama, max(0, kunci[0][0]), [(float(x[0]), tuple(x[1:4]), tuple(x[4:7]), float(x[7]), float(x[8])) for x in k], light=cahaya, shadow=(tuple(map(float, pusat)), lebar), sd=sd, fast=tuple(fast), rush=tuple(rush))


def busur(*kunci, langkah=.10):
    """(detik, pusat, sudut derajat, jarak, tinggi, titik lihat, lensa, miring). Sudut 0 = sisi +z, 90 = sisi +x."""
    k = np.array([np.r_[t, p, a, r, y, q, f, b] for t, p, a, r, y, q, f, b in kunci], float)
    h = PchipInterpolator(k[:, 0], k[:, 1:])
    out = []
    for t in np.linspace(k[0, 0], k[-1, 0], int((k[-1, 0] - k[0, 0]) / langkah) + 3):
        x = h(t)
        a = np.deg2rad(x[3])
        out.append((t, (x[0] + x[4] * sin(a), x[1] + x[5], x[2] + x[4] * cos(a)), tuple(x[6:9]), x[9], x[10]))
    return out


def kw(T, *k):
    """Nilai di antara kunci (detik, nilai...), halus."""
    t = np.array([q[0] for q in k], float)
    t = np.maximum.accumulate(t - .004 * np.arange(len(t))) + .004 * np.arange(len(t))      # ketuk yang rapat: kunci tidak pernah saling mendahului
    v = np.array([np.atleast_1d(np.asarray(q[1] if len(q) == 2 else q[1:], float)) for q in k])
    x = PchipInterpolator(t, v)(np.clip(T, t[0], t[-1]))
    return float(x[0]) if x.shape == (1,) else x


def denyut(a, b, T):
    return sin(pi * (T - a) / (b - a)) if a < T < b else 0.0


# ------------------------------------------------------------ gerak lambat: adegan -> [(detik video, laju)]
LAMBAT = {}


@lru_cache(None)
def _tabel(nama):
    k = np.array(LAMBAT[nama], float)
    k[:, 0] = np.maximum.accumulate(k[:, 0] - .004 * np.arange(len(k))) + .004 * np.arange(len(k))
    t = np.linspace(k[0, 0], k[-1, 0], 3001)
    v = PchipInterpolator(k[:, 0], k[:, 1])(t)
    return t, k[0, 0] + np.concatenate(([0], np.cumsum(.5 * (v[1:] + v[:-1]) * np.diff(t))))


def waktu(nama, T):
    """Detik video -> detik cerita."""
    if nama not in LAMBAT:
        return T
    t, c = _tabel(nama)
    return T if T <= t[0] else float(np.interp(T, t, c)) + max(0.0, T - t[-1])


def bicara(T, a, b, kuat=1.0):
    """Bukaan mulut dari suara, hanya di antara detik a dan b (kalimat tokoh itu)."""
    return _bicara(T, kuat) if a - .05 <= T <= b + .08 else 0.0


# ------------------------------------------------------------ Krall yang dihaluskan
def krall(m, T, o, yaw=0.0, s=1.1, kanan=(-3.1, 3.3, 1.2), kiri=(3.1, 3.3, 1.2), dunia=False, id="", jari_ka="batu", jari_ki="batu", R_ka=None, R_ki=None, bilah=None, **a):
    n = ("lean", "bank", "puntir", "toleh", "tunduk", "miring", "bob")
    id = "kr" + id + ("" if dunia else "L")
    o = np.asarray(o, float)
    jr = [K_.SUIT[x] if isinstance(x, str) else x for x in (jari_ka, jari_ki)]
    if HL.merekam():
        HL.catat(id, "r", o=o, yaw=yaw, s=s if dunia else 1.0, g=np.array([kanan, kiri], float), bilah=np.zeros(3) if bilah is None else np.asarray(bilah, float), jari=np.array(jr, float),
                 R=np.array([eye3 if x is None else x for x in (R_ka, R_ki)]), **{x: a.get(x, 0.0) for x in n})
        return None
    h = HL._ambil(id, T)
    if h is None:
        return KR_.raksasa(m, T, o, yaw, s, kanan=kanan, kiri=kiri, dunia=dunia, jari_ka=jari_ka, jari_ki=jari_ki, R_ka=R_ka, R_ki=R_ki, bilah=bilah, **a)
    a.update({x: float(h[x]) for x in n})
    R = [None if q is None else _tegak(x) for q, x in zip((R_ka, R_ki), h["R"])]
    return KR_.raksasa(m, T, o, yaw, s, kanan=h["g"][0], kiri=h["g"][1], dunia=dunia, jari_ka=tuple(h["jari"][0]), jari_ki=tuple(h["jari"][1]), R_ka=R[0], R_ki=R[1], bilah=None if bilah is None else unit(h["bilah"]), seret=h["seret"], **a)


def _tegak(R):
    y = unit(R[:, 1])
    z = unit(R[:, 2] - y * (R[:, 2] @ y))
    return np.column_stack((np.cross(y, z), y, z))


def hadap(y, z):
    """Kerangka tangan: y ke arah jari, z telapak."""
    y = unit(np.asarray(y, float))
    z = np.asarray(z, float)
    z = unit(z - y * (z @ y) + 1e-6)
    return np.column_stack((np.cross(y, z), y, z))


def ke(a, b):
    return float(np.arctan2(b[0] - a[0], b[2] - a[2]))


__all__ = [n for n in dir() if not n.startswith("__")]
