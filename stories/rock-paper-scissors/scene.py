"""Best Friends Banned from Rock Paper Scissors. Waktu di berkas ini = waktu video, kecuali adegan di LAMBAT (gerak lambat). Mesin repo tidak diubah.

Peta: kota di tepi ngarai (0,0,0) dengan lapangan suit TR (30,0,-12), dapur restoran DP (1000,0,0), bukit yang jadi ngarai BK (0,0,1000), tanah yang dilipat LP (-1000,0,0).
Aturan yang selalu dipegang: lemparan pemenang menjadi nyata sebesar langit; bila sama, keduanya menjadi nyata."""

import sys
from functools import lru_cache
from math import cos, exp, pi, sin
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "umum"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine.animation import steps  # noqa: E402
from engine.camera import Shot  # noqa: E402
from engine.core import V, align, ease, eye3, lerp, roll, rot, tilt, unit, up  # noqa: E402
from engine.lighting import SUNS  # noqa: E402
from engine.scene import Scene  # noqa: E402
import halus as HL  # noqa: E402
import tokoh as K_  # noqa: E402
import vfx as X  # noqa: E402
from kota import *  # noqa: E402,F403
from kota import _batu  # noqa: E402,F401
from tokoh import bicara, melangkah, tokoh  # noqa: E402
from scipy.interpolate import PchipInterpolator  # noqa: E402

SUNS.update(siang=((-0.66, 0.40, 0.63), 0.0, 0.0), senja=((-0.26, .28, .92), .80, 0.0), badai=((-.64, .28, .71), .25, .28), badai_=((.64, .28, -.71), .25, .28), petang=((-.35, .50, .79), .4, .55), siang_=((.58, .42, .70), 0.0, 0.0))
KULIT_ = dict(aku=(CAT, 55), juno=(CAT, 56), wali=(CAT, 57), koki=(CAT, 49))
TANGAN, SARUNG = .17, .20                                                      # ukuran tangan: seperlima lebar kepala, sama di semua adegan
BARAT, TIMUR = -pi / 2, pi / 2
RJ, SR = V(30.0, -70.0, -80.0), 10.5                                           # tempat Raja Iblis berdiri di dasar ngarai
LD = V(98.0, -7.0, -149.0)                                                     # tonjolan batu tempat Juno berpegangan
KD = V(39.0, 0, -13.0)                                                         # meteor yang terbungkus jalan
G = V(0, 0, -24.0)                                                             # ia mundur selangkah saat bertarung, supaya tangannya ikut terlihat
S0 = V(27.0, 0, -20.4)                                                         # tempatku saat sendirian
MB = V(30.0, 66.0, -430.0)                                                     # bulan di langit kota


# ------------------------------------------------------------ alat kamera dan waktu
def bidik(nama, kunci, cahaya="siang", pusat=(0, 0, 0), lebar=30, sd=0.22, fast=(), rush=()):
    k = [np.r_[t, e, q, f, (b[0] if b else 0.0)] for t, e, q, f, *b in kunci]
    if len(k) == 3:                                                            # tiga kunci = satu lengkung mulus
        t = np.array([x[0] for x in k])
        p = np.polyfit(t - t[0], np.array(k), 2)
        d = (t[-1] - t[0]) / 4
        k = [np.polyval(p, d * j) for j in range(-9, 14)]
    for i, j, d in ((0, 1, -0.9), (-1, -2, 0.9)) if len(kunci) != 3 else ():
        laju = (k[j] - k[i]) / (k[j][0] - k[i][0])
        k.insert(0 if i == 0 else len(k), k[i] + laju * d)
    return Shot(nama, max(0, kunci[0][0]), [(float(x[0]), tuple(x[1:4]), tuple(x[4:7]), float(x[7]), float(x[8])) for x in k], light=cahaya, shadow=(tuple(map(float, pusat)), lebar), sd=sd, fast=tuple(fast), rush=tuple(rush))


def busur(*kunci, langkah=0.12):
    """(detik, pusat, sudut derajat, jarak, tinggi, titik lihat, lensa, miring). Sudut 0 = sisi +z, 90 = sisi +x."""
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


def kw(T, *k):
    """Nilai di antara kunci (detik, nilai...), halus."""
    t = np.array([q[0] for q in k], float)
    v = np.array([np.atleast_1d(np.asarray(q[1] if len(q) == 2 else q[1:], float)) for q in k])
    x = PchipInterpolator(t, v)(np.clip(T, t[0], t[-1]))
    return float(x[0]) if x.shape == (1,) else x


def denyut(a, b, T):
    return sin(pi * (T - a) / (b - a)) if a < T < b else 0.0


LAMBAT = {}


@lru_cache(None)
def _tabel(nama):
    k = np.array(LAMBAT[nama], float)
    t = np.linspace(k[0, 0], k[-1, 0], 2001)
    v = PchipInterpolator(k[:, 0], k[:, 1])(t)
    return t, k[0, 0] + np.concatenate(([0], np.cumsum(.5 * (v[1:] + v[:-1]) * np.diff(t))))


def waktu(nama, T):
    if nama not in LAMBAT:
        return T
    t, c = _tabel(nama)
    return T if T <= t[0] else float(np.interp(T, t, c)) + max(0.0, T - t[-1])


def detik_video(nama, C):
    if nama not in LAMBAT:
        return C
    t, c = _tabel(nama)
    return C if C <= c[0] else float(np.interp(C, c, t))


EFEK = {}


def di_efek(f):
    EFEK[f.__name__[2:]] = f
    return f


# ------------------------------------------------------------ alat adegan
def suasana(m, T, langit=0, belah=0.0, cahaya=0.0, pusat=(0, 0, 0)):
    m.uniforms["glint"], m.uniforms["flash"], m.uniforms["burst"], m.uniforms["tm"] = float(belah), float(cahaya), tuple(map(float, pusat)), T
    langit_(m, langit)


def debu(m, c, t, r=2.0, n=8, umur=0.8, kuat=0.45):
    if 0 < t < umur and getattr(m, "air", None) is not None:
        u = t / umur
        for j in range(n):
            a = 2 * pi * j / n
            m.air.emit(np.asarray(c, float) + V(r * u**0.6 * sin(a), 0.12 * r + 0.45 * r * u, r * u**0.6 * cos(a)), 0.18 * r + 0.35 * r * u, kuat * (1 - u), 3, j / n)


def arah_tangan(arah, telapak=(0, 0, 1)):
    y = unit(np.asarray(arah, float))
    z = np.asarray(telapak, float)
    z = unit(z - y * (z @ y) + 1e-6)
    return np.column_stack((np.cross(y, z), y, z))


def tapak(p0, arah, s, L, yaw=0.0, lebar=0.17):
    arah = np.asarray(arah, float)
    return steps(s / L, lambda j, d: p0 + arah * (j + 0.5) * L + rot(yaw) @ V(lebar * d, 0, 0))


def kocok(T, *ketuk, naik=.55):
    """Ayunan tangan suit: naik lalu menghentak tepat di tiap ketukan."""
    y = 0.0
    for b in ketuk:
        y += naik * float(np.interp(T, [b - .36, b - .20, b - .13, b, b + .07, b + .22], [0, .85, 1, -.28, -.22, 0]))
    return y


def anak(m, T, nama, o, yaw=0.0, ka=None, ki=None, jari=(None, None), arah=(None, None), telapak=(None, None), sarung=None, kunci_=(1.0, 1.0), id=None, dunia=False, rasa=None, mentah=False, **a):
    """Aku atau Juno dengan tangan berjari. ka = tangan kanan tokoh (sisi x-), ki = kiri; koordinat tokoh kecuali dunia=True."""
    o = np.asarray(o, float)
    A = rot(yaw)
    g = []
    for d, q in zip((-1, 1), (ka, ki)):
        if q is None:
            q = o + A @ V(.50 * d, 1.42, .16)
        else:
            q = np.asarray(q, float) if dunia else o + A @ np.asarray(q, float)
        g.append(q)
    ar, tp = [], []
    for i, (d, q) in enumerate(zip((-1, 1), g)):
        bahu = o + A @ V(.33 * d, 2.2 + a.get("bob", 0), 0)
        ar.append(unit(q - bahu) if arah[i] is None else unit(np.asarray(arah[i], float)))
        tp.append(A @ V(-.3 * d, -.2, 1) if telapak[i] is None else np.asarray(telapak[i], float))
    jr = [SUIT[x] if isinstance(x, str) else (0,) * 5 if x is None else x for x in jari]
    h = sikap(m, T, id or nama, o, yaw, g, ar, tp, jr, dunia, mentah, a)
    if h is None:
        return o, eye3, g
    k, H = tokoh(m, T, nama, h["o"], h["yaw"], dunia_tangan=h["g"], rasa=rasa, id=id or nama, **h["a"])
    b = TANGAN * a.get("skala", 1.0)
    for i, (d, q) in enumerate(zip((-1, 1), h["g"])):
        R = arah_tangan(h["arah"][i], h["telapak"][i])
        if sarung is not None:
            if sarung[i] is not None:
                sarung_oven(m, q, R, SARUNG, d, kunci_[i], MERAH if nama == "aku" else TOSCA)
        elif jari[i] is not None:
            tangan_suit(m, q - .36 * b * R[:, 1], R, b, tuple(h["jari"][i]), KULIT_[nama], d)
    return k, H, h["g"]


def sikap(m, T, id, o, yaw, g, ar, tp, jr, dunia, mentah, a):
    """Pose asli masuk, pose yang sudah dihaluskan keluar (lihat halus.py). None bila sedang direkam."""
    feet = a.get("feet")
    n = ("lean", "bank", "bob", "turn", "nod")
    if HL.merekam():
        HL.catat(id, "o", o=o, yaw=yaw, g=np.array(g), arah=np.array(ar), telapak=np.array(tp), jari=np.array(jr, float), dunia=float(dunia), mentah=float(mentah), kaki=float(feet is not None), feet=np.array([np.asarray(q[0], float) for q in feet]) if feet is not None else np.zeros((2, 3)), **{x: a.get(x, 0.0) for x in n})
        return None
    h = HL._ambil(id, T)
    a = dict(a)
    K_.SERET[0] = np.zeros(3)
    if h is None:
        return dict(o=o, yaw=yaw, g=g, arah=ar, telapak=tp, jari=jr, a=a)
    a.update({x: float(h[x]) for x in n})
    K_.SERET[0] = h["seret"]
    P = h["o"]
    G = h["g"]
    if mentah:                                                                 # letaknya ditentukan benda lain (misalnya digenggam raksasa)
        A = rot(yaw)
        P = o + A @ (h["o"] - h["dasar"]) if False else o
        G = [o + A @ q for q in h["lok"]]
    if feet is None:
        a["feet"] = [(h["kaki"][i], int(round(37 * h["kaki"][i][0] + 1000 * h["kaki"][i][2])) if h["hadap_ayun"][i] < .02 else None, rot(h["hadap"][i])) for i in (0, 1)]
    else:
        A0 = rot(yaw)
        a["feet"] = [tuple(q) if len(q) > 2 else (*q, A0) for q in feet]
    return dict(o=P, yaw=float(h["yaw"]) if not mentah else yaw, g=list(G), arah=h["arah"], telapak=h["telapak"], jari=h["jari"], a=a)


def figuran(m, T, nama, o, yaw=0.0, tangan=None, dunia_tangan=None, id=None, rasa=None, **a):
    """Tokoh tanpa jari (bu wali kota, koki). Mengembalikan letak tangannya supaya benda yang dipegang ikut."""
    o = np.asarray(o, float)
    A = rot(yaw)
    g = [np.asarray(q, float) for q in dunia_tangan] if dunia_tangan is not None else [o + A @ np.asarray(q, float) for q in tangan]
    h = sikap(m, T, id or nama, o, yaw, g, [V(0, 1, 0)] * 2, [V(0, 0, 1)] * 2, [(0,) * 5] * 2, False, False, a)
    if h is None:
        return g
    tokoh(m, T, nama, h["o"], h["yaw"], dunia_tangan=h["g"], rasa=rasa, id=id or nama, **h["a"])
    return h["g"]


_raksasa_asli = raksasa


def raksasa(m, T, o, yaw=0.0, s=10.0, kanan=None, kiri=None, dunia=True, id="", jari_ka="batu", jari_ki="batu", R_ka=None, R_ki=None, bilah=None, **a):
    n = ("lean", "bank", "puntir", "toleh", "tunduk", "miring", "bob")
    id = "rj" + id + ("" if dunia else "L")
    o = np.asarray(o, float)
    jr = [SUIT[x] if isinstance(x, str) else x for x in (jari_ka, jari_ki)]
    if HL.merekam():
        HL.catat(id, "r", o=o, yaw=yaw, s=s if dunia else 1.0, g=np.array([kanan, kiri], float), bilah=np.zeros(3) if bilah is None else np.asarray(bilah, float), jari=np.array(jr, float), R=np.array([eye3 if x is None else x for x in (R_ka, R_ki)]), **{x: a.get(x, 0.0) for x in n})
        return dict(kanan=np.asarray(kanan, float), kiri=np.asarray(kiri, float))
    h = HL._ambil(id, T)
    if h is None:
        return _raksasa_asli(m, T, o, yaw, s, kanan=kanan, kiri=kiri, dunia=dunia, jari_ka=jari_ka, jari_ki=jari_ki, R_ka=R_ka, R_ki=R_ki, bilah=bilah, **a)
    a.update({x: float(h[x]) for x in n})
    R = [None if asli is None else _tegak(x) for asli, x in zip((R_ka, R_ki), h["R"])]
    return _raksasa_asli(m, T, o, yaw, s, kanan=h["g"][0], kiri=h["g"][1], dunia=dunia, jari_ka=tuple(h["jari"][0]), jari_ki=tuple(h["jari"][1]), R_ka=R[0], R_ki=R[1], bilah=None if bilah is None else unit(h["bilah"]), seret=h["seret"], **a)


def _tegak(R):
    y = unit(R[:, 1])
    z = unit(R[:, 2] - y * (R[:, 2] @ y))
    return np.column_stack((np.cross(y, z), y, z))


def raja(m, T, o=RJ, yaw=0.0, s=SR, **a):
    return raksasa(m, T, np.asarray(o, float) + V(0, .05 * s * sin(1.5 * T), 0), yaw, s, **a)


def melayang(m, T, c, r, n=26, naik=0.0, benih=5, ukuran=.12):
    """Kerikil terangkat di sekitar lemparan."""
    q = np.random.default_rng(benih).random((5, n))
    for j in range(n):
        a = 6.28 * q[0, j]
        d = r * (.35 + .65 * q[1, j])
        y = naik * (.3 + 1.9 * q[2, j]) + .06 * sin(5 * T + 9 * q[3, j])
        batu(m, np.asarray(c, float) + V(d * sin(a), y, d * cos(a)), ukuran * (.5 + q[4, j]), rot(T + j) @ tilt(2 * T + j), 0, j % 4, .02)


def sinar_tangan(m, p, r, T, warna=3, n=7):
    for j in range(n):
        a = 2 * pi * j / n + .8 * T
        kilau(m, p + r * V(cos(a), sin(a), 0) + .3 * unit(m.eye - p), .13 * r * (1 + .4 * sin(11 * T + 2 * j)), m.eye, a)


def tong_piring(m, c, kotor=1.0):
    """Tong kayu dengan satu piring kotor: alasan semua ini terjadi."""
    putar(m, c, [.02, .50, .58, .60, .58, .50, .02], [0, 0, .28, .55, .82, 1.10, 1.10], CAT, COKELAT, garis=.035, n=21)
    for y in (.22, .84):
        putar(m, c, [.55, .60, .60, .55], [y, y + .01, y + .09, y + .10], CAT, ARANG, garis=0, n=21)
    piring(m, c + V(0, 1.16, .05), tilt(.50) @ rot(.4), .50, kotor)


def ke(a, b):
    return float(np.arctan2(b[0] - a[0], b[2] - a[2]))


def dunia(m):
    kota(m)
    dapur(m)
    kotak(m, LD + V(0, -1.2, -2.6), (9.0, 2.4, 9.0), TANAH, 0, rot(.1), .10)      # tonjolan batu di dinding seberang
    kotak(m, LD + V(1.0, -4.0, -3.6), (6.0, 4.0, 7.0), TANAH, 0, rot(-.15), .10)
    x = rapat((-140, -60, 10), (-60, 60, 2.0), (60, 141, 10))
    kisi(m, x - 1000.0, x, lambda a, b: -.05 + 0 * a, TANAH)
    for j, (x_, z_, r, h) in enumerate(((-60, -120, 26, 40), (20, -150, 34, 56), (90, -110, 24, 34))):
        mesa(m, LP + V(x_, 0, z_), r, h, 40 + j)
        mesa(m, BK + V(1.5 * x_, 0, z_ - 60), r, h, 50 + j)


# ############################################################ 1. pembuka
TBM = 3.52                                                                     # bulan terbelah


def berdua_suit(m, T, kocok_=0.0, jari=("batu", "batu"), rasa=(None, None), bulan_=0.0, bob=0.0, id="s", kaget=0.0, tong=True, lean=.05):
    """Susunan yang sama untuk gambar pertama dan gambar terakhir, supaya video menyambung."""
    A_, J_ = V(28.84, 0, -20.0), V(31.16, 0, -20.0)
    g1 = V(29.885, 2.56 + kocok_, -19.45)
    g2 = V(30.115, 2.56 + kocok_, -19.45)
    k1 = anak(m, T, "aku", A_, TIMUR - .62, ka=g1, ki=A_ + V(-.30, 1.45, .55), jari=(jari[0], "batu"), arah=(unit(V(.55, 1.0, .15)), None), telapak=(V(.25, .1, 1), None), dunia=True, id=id + "a", lean=lean, bob=bob, rasa=rasa[0])
    k2 = anak(m, T, "juno", J_, BARAT + .62, ka=J_ + V(.30, 1.45, .55), ki=g2, jari=("batu", jari[1]), arah=(None, unit(V(-.55, 1.0, .15))), telapak=(None, V(-.25, .1, 1)), dunia=True, id=id + "j", lean=lean, bob=bob, rasa=rasa[1])
    if tong:
        tong_piring(m, V(30.0, 0, -21.3))
    return g1, g2, k1, k2


def kait(m, T):
    """Batu, kertas, gunting... dan separuh bulan hilang."""
    suasana(m, T, 1)
    y = kocok(T, .02, .76, 1.68)
    j = ease(1.55, 1.68, T)
    jr = tuple(lerp(np.array(SUIT["batu"], float), np.array(SUIT["gunting"], float), j))
    lihat = ease(2.2, 2.7, T)
    ka = ease(TBM, TBM + .12, T)
    r = dict(senyum=.55 * (1 - ka), marah=.5 * (1 - lihat), mata=1.0 + .35 * ka, buka=.55 * ka, alis=.9 * ka, lirik=(0, .9 * lihat))
    g1, g2, *_ = berdua_suit(m, T, y, ("batu", jr), (r, dict(r)), id="k1")
    c = .5 * (g1 + g2) + V(0, .5, .2)
    if T < 2.3:
        for b in (.02, .76, 1.68):
            t = T - b
            if -.05 <= t < .35:
                percik(m, c, max(0, t + .04), 26, 5.5, int(9 * b), 3, .45, .055, 4)
    sinar_tangan(m, g1 + V(.12, .22, .3), .62, T)
    sinar_tangan(m, g2 + V(-.12, .22, .3), .62, T + 1)
    melayang(m, T, V(30, .1, -20), 4.2, 30, .55 + .5 * ease(0, 1.7, T))
    a, b = V(-62, 150, -30), MB + V(48, 6, 70)
    if T > 1.95 and T < TBM:
        u = (T - 1.95) / (TBM - 1.95)
        meteor(m, T, lerp(a, b, u ** .9), 12.0, b - a, 1, 1)
    if T < TBM:
        bulan(m, MB, 100)
    else:
        t = T - TBM
        g = .8 * exp(-3 * t) * sin(40 * t)
        bulan(m, MB + V(g, 0, 0), 100, roll(-.05), 1)
        q = np.random.default_rng(8).random((6, 34))
        for i in range(34):
            y_, z_ = 1.7 * (q[0, i] - .5), .9 * (q[1, i] - .3)
            x_ = .15 + .8 * q[2, i] * np.sqrt(max(0.05, 1 - min(.95, y_ * y_)))
            p = MB + 100 * V(x_, y_, z_ * .6)
            v = V(70 + 60 * q[3, i], 60 * y_ + 14, 60 * q[4, i])
            batu(m, p + v * (1 - exp(-1.5 * t)) / 1.5 * 1.3, 13 * (.35 + q[5, i]) , rot(1.6 * t + i) @ tilt(1.2 * t + i), .5 * exp(-1.2 * t), i % 5, .10)


@di_efek
def e_kait(T, eye):
    c = MB + V(40, 6, 100)
    d = X.pukulan(c, T - TBM, 120, X.EMAS_, None, 70, benih=2, kilat=.8, laju=4) + X.cincin_suar(c, T - TBM - .02, 170, X.EMAS_, 1.0, .05)
    for b in (.0, .76, 1.68):
        d += X.cincin_suar(V(30, 2.9, -19.2), T - b + .02, 1.5, X.EMAS_, .4, .05)
    return d


# ############################################################ 2. dapur
def dua_tukang_cuci(m, T, id="c", **k):
    pass


def cuci(m, T):
    """Dua sahabat mencuci piring; apa pun yang dilempar jadi nyata."""
    suasana(m, T, 0, cahaya=.0)
    wastafel(m, DP + V(0, 0, 1.0), 1.0, T)
    W = 8.55                                                                   # mulai suit
    s = ease(8.1, 8.5, T)
    for d, n in ((-1, "aku"), (1, "juno")):
        o = DP + V(1.15 * d, 0, -.15)
        f = 9.0 * T + (d > 0) * 2
        ka, ki = V(-.34 + .10 * sin(f), 1.55 + .05 * cos(f), .95), V(.36, 1.62, .95)
        depan = V(-.50 * d * 0 + .40 * -d, 2.35 + kocok(T, 8.72, 9.12, naik=.42), .95)
        if d < 0:
            ki = lerp(ki, V(.88, 2.62 + kocok(T, 8.72, 9.12, naik=.42), .80), s)
            ka = lerp(ka, V(-.50, 1.6, .75), s)
            jr = ("batu", tuple(lerp(np.array(SUIT["batu"], float), np.array(SUIT["batu"], float), 1)))
        else:
            ka = lerp(ka, V(-.88, 2.62 + kocok(T, 8.72, 9.12, naik=.42), .80), s)
            ki = lerp(ki, V(.50, 1.6, .75), s)
            jr = (tuple(lerp(np.array(SUIT["batu"], float), np.array(SUIT["gunting"], float), ease(9.0, 9.12, T))), "batu")
        ar = [None, None]
        ar[1 if d < 0 else 0] = lerp(V(0, .2, 1), V(-.25 * d, 1, .15), s)
        k, H, g = anak(m, T, n, o, -.42 * d * s, ka=ka, ki=ki, jari=jr, arah=ar, telapak=(None if d < 0 else V(-.2, 0, 1), V(.2, 0, 1) if d < 0 else None), id="c" + n, feet=[(o + V(.2 * e, 0, 0), 0, eye3) for e in (-1, 1)], turn=-.25 * d * s + .10 * sin(1.7 * T + d) * (1 - s), nod=.10 * (1 - s), bob=.03 * abs(sin(f / 2)),
                       rasa=dict(senyum=.75, mata=1.0 + .25 * ease(9.1, 9.25, T), alis=.3 + .5 * ease(9.1, 9.25, T), lirik=(-.5 * d * s, .4 * ease(9.1, 9.3, T))))
        if s < .5:
            piring(m, .5 * (g[0] + g[1]) + V(0, .12, .10), tilt(1.15) @ rot(.6 * sin(f)), .46, .5 + .5 * sin(T) if d < 0 else .2)
    t = T - 9.12
    n = 15
    a = ease(0, .5, t)
    q = np.random.default_rng(3).random((3, 2, n))
    for i, x in enumerate((-3.3, 3.3)):                                        # tumpukan piring ikut melayang
        for j in range(n):
            y = 1.32 + .125 * j
            piring(m, DP + V(x + a * .9 * (q[0, i, j] - .5), y + a * (.6 * q[1, i, j] + .10 * j + .1 * sin(5 * T + j)), 1.0 + a * .8 * (q[2, i, j] - .3)), tilt(.7 * a * sin(3 * T + j)) @ roll(.6 * a * cos(2 * T + j)), .46, 0)
    kotak(m, DP + V(-3.3, .62, 1.0), (1.8, 1.24, 1.25), CAT, KERTAS, garis=.05)
    kotak(m, DP + V(3.3, .62, 1.0), (1.8, 1.24, 1.25), CAT, KERTAS, garis=.05)
    q = np.random.default_rng(9).random((4, 34))
    for j in range(34):                                                        # gelembung sabun
        u = (q[0, j] + .22 * T) % 1
        p = DP + V(-2.6 + 5.2 * q[1, j] + .2 * sin(3 * T + j), 1.4 + 4.0 * u, .7 + .9 * q[2, j])
        bola(m, p, .05 + .09 * q[3, j], BUSA, garis=.012, n=11, b=7)
    if t > 0:
        c = DP + V(0, 3.0, .95)
        batu(m, c + V(-.28, .35 + .25 * a, 0), .26 * ease(0, .15, t), rot(2 * T) @ tilt(T), 1, 2, .03)
        gunting_cahaya(m, c + V(.42, .25 + .25 * a, 0), eye3, .75 * ease(0, .15, t), .6 + .3 * sin(16 * T), 1)
        percik(m, c, t, 40, 6, 3, 3, .6, .06, 5)


# ############################################################ 3. contoh: batu, kertas, gunting
TMB = 11.40


def meteor_(m, T):
    """Batu: meteor jatuh menimpa mobil bu wali kota."""
    suasana(m, T, 0)
    C = V(10.0, 0, 13.0)
    t = T - TMB
    p = ease(0, .07, t)
    a, b = V(-34, 92, -46), C + V(0, 1.7, 0)
    if t < 0:
        meteor(m, T, lerp(b, a, -t / 1.15), 3.1, b - a, 1, 3)
    else:
        batu(m, C + V(0, 1.75, 0), 3.1, rot(.4) @ tilt(.6), 1 - .4 * ease(0, .5, t), 3, .05)
    mobil(m, C, TIMUR, MERAHMUDA, p)
    if t > 0:
        for j in range(4):                                                     # roda terlepas
            v = V((-1) ** j * (5 + j), 8 - j, 4 + 1.5 * j)
            q = C + V((-1) ** j * 1.8, .6, 1.2) + v * t - V(0, 11 * t * t, 0)
            q[1] = max(.55, q[1])
            m.rod(q - V(.0, 0, .18), q + V(0, 0, .18), .55, CAT, ARANG, 17)
            m.rod(q - V(.0, 0, .20), q + V(0, 0, .20), .32, CAT, KERTAS, 13)
        serpih(m, C + V(0, 1, 0), t, 22, 9, 4, .35, MERAHMUDA, 0)
        debu(m, C, t, 5.5, 14, .9, .35)
    k = ease(.0, .10, t)
    o = V(12.9, 0, 17.9)
    g = [o + V(-.62, 1.65 + .9 * k, .45), o + V(.55, 1.9 + .6 * k, .60)]
    g = figuran(m, T, "wali", o, .25, dunia_tangan=g, turn=-.55 * ease(-.35, -.1, t), lean=-.10 * k, bob=.16 * denyut(0, .35, t), id="w1", rasa=dict(mata=1.0 + .5 * k, buka=.75 * k, alis=.3 + .8 * k, senyum=.5 * (1 - k), lirik=(-.8 * ease(-.35, -.1, t), .3)))
    c = g[1] + V(0, .18, .06) + V(1.6 * max(0, t), 2.4 * max(0, t) - 7 * max(0, t) ** 2, .6 * max(0, t))
    putar(m, c, [.02, .13, .15, .16, .02], [-.14, -.13, 0, .15, .15], CAT, KERTAS, garis=.02, n=15)                                                      # cangkir kopi
    for d, n in ((-1, "aku"), (1, "juno")):
        q = V(8.55 + .78 * d, 0, 19.6 + .1 * d)
        f = .5 + .5 * sin(1.0)
        anak(m, T, n, q, .55, ka=V(-.42, 2.05 if d > 0 else 1.5, .75), ki=V(.42, 1.5 if d > 0 else 2.05, .75), jari=("gunting" if d > 0 else "batu", "batu"), arah=(V(.1, 1, .3), V(.1, 1, .3)), id="m" + n, rasa=dict(mata=1.0 + .35 * k, senyum=.6 - 1.0 * k, buka=.0, alis=.8 * k, sedih=.5 * k, lirik=(.7, 0)))


@di_efek
def e_meteor_(T, eye):
    c = V(10, .4, 13)
    return X.ledakan_(c, T - TMB, 3.4, T, True, 1, True, .25) + X.dinding_kejut(c, T - TMB, X.API_, 9, 1.6, .5) + X.pukulan(c + V(0, 2.5, 2), T - TMB, 5, X.API_, 0, 40, benih=3, kilat=.5)


TLP = 12.14


def lipat(m, T):
    """Kertas: tanah dilipat seperti surat."""
    suasana(m, T, 0)
    b = kw(T, (TLP - .10, 0), (TLP, -.04), (12.70, 2.75), (12.80, 3.02), (12.90, 2.96), (13.8, 2.98))
    a = kw(T, (12.62, 0), (12.72, -.04), (13.26, 2.60), (13.36, 2.88), (13.46, 2.80), (13.8, 2.82))
    L, W, h = 14.0, 17.0, 1.1

    def lembar_(M, isi):
        m_ = Mesh()
        q = np.linspace(-1, 1, 25)
        X_, Z_ = np.meshgrid(q * W / 2, q * L / 2)
        p = np.stack((X_, 0 * X_ + h, Z_), 2)[:, ::1]
        n = np.broadcast_to(V(0, 1, 0), p.shape)
        w = p[::-1]
        m_.add(w, LEMBAR, 0, n, w)
        m_.box(V(0, h / 2 - .01, 0), (W, h, L), CAT, GENTENG)
        m_.box(V(0, h / 2, 0), (W + .12, h + .10, L + .12), 3)
        m_.box(V(0, -.01, 0), (W - .1, .04, L - .1), CAT, KREM)
        n0 = len(m_.v)
        isi(m_)
        for i in range(n0, len(m_.v)):
            m_.v[i][:, 1] = h + (m_.v[i][:, 1] - h) * gp
        return m_
    pusat = LP + V(0, 0, -6)
    def isi_a(q):
        toko(q, V(-4, h, 0), 6, 3.6, 4.4, BATA, 0, 0, TOSCA)
        kaktus(q, V(4.5, h, 2.5), 3, 1)
        kaktus(q, V(3, h, -3.5), 2.4, 2)
    def isi_b(q):
        toko(q, V(3.6, h, -1.5), 6.4, 4.0, 4.4, LANGIT, 0, 1, MERAH)
        kaktus(q, V(-5.5, h, 3), 3.2, 4)
        mobil(q, V(-3.2, h, -1.2), .5, KUNING)
    def isi_c(q):
        menara_kecil(q, V(-3, h, 0))
        kaktus(q, V(5, h, -2), 3.4, 7)
    m.box(pusat + V(0, .02, 0), (W + .6, .04, 3 * L + .6), CAT, GENTENG)
    for isi, z, arah, sd, gp in ((isi_b, 0, 0, 0, 1 - .97 * ease(1.5, 2.7, b)), (isi_a, 1, a, 1, 1 - .97 * ease(1.2, 2.5, a)), (isi_c, -1, b, -1, 1 - .97 * ease(1.5, 2.7, b))):
        sub = lembar_(m, isi)
        if z == 0:
            tempel(m, sub, pusat)
        else:                                                                  # engsel di sisi atas keping tengah
            e = V(0, h, sd * L / 2)
            R = tilt(-sd * arah)
            tempel(m, sub, pusat + e + R @ V(0, -h, sd * L / 2), R)
    for t0, z in ((12.80, -4), (13.36, 5)):
        debu(m, pusat + V(-7, 2, z), T - t0, 3.5, 9, .6, .3)
        debu(m, pusat + V(7, 2, z), T - t0, 3.5, 9, .6, .3)
    u = ease(TLP - .25, TLP - .05, T)
    v = ease(TLP, 12.8, T)
    for d, n in ((-1, "aku"), (1, "juno")):
        o = LP + V(1.15 * d + .5, 0, 21.4)
        y = 1.55 + 1.35 * v - .25 * denyut(TLP - .2, TLP, T)
        anak(m, T, n, o, pi - .12 * d, ka=V(-.52, y, .62), ki=V(.52, y, .62), jari=("kertas", "kertas") if d > 0 else ("batu", "batu"), arah=(V(0, 1, -.35),) * 2, telapak=(V(0, .4, -1),) * 2, lean=-.08 * v, id="l" + n, rasa=dict(senyum=.6))


def menara_kecil(q, o):
    for a in range(4):
        t = pi / 4 + a * pi / 2
        q.rod(o + V(1.0 * sin(t), 0, 1.0 * cos(t)), o + V(.8 * sin(t), 4, .8 * cos(t)), .10, CAT, COKELAT, 7)
    putar(q, o, [.02, 1.3, 1.35, 1.3, 1.45, .03], [4, 4, 4.1, 6.2, 6.3, 7.5], CAT, GENTENG, garis=.05, n=21)


TPT, TBK = 14.92, 15.12


def bukit(m, T):
    """Gunting: ngarai itu dulunya bukit."""
    suasana(m, T, 0)
    w = kw(T, (TBK, 0), (15.45, 1.4), (16.05, 6.6), (16.4, 7.2), (17, 7.3)) if T > TBK else 0.0
    u = rapat((0, 3, .45), (3, 26, 1.0), (26, 60, 4), (60, 141, 16))
    x = np.concatenate((-(u[::-1] + w), [-max(w, .02) * .985 + .004, max(w, .02) * .985 - .004], u + w))
    s = np.concatenate((-u[::-1], [0, 0], u))
    z = rapat((-150, -40, 12), (-40, 34, 1.3), (34, 70, 6))
    S_, Z_ = np.meshgrid(s, z)
    taper = S(33, 20, Z_) * S(-112, -60, Z_)
    X_ = S_ + (np.meshgrid(x, z)[0] - S_) * np.maximum(taper, .0)
    Y = 17.0 * np.exp(-((S_ / 15.5) ** 2 + ((Z_ + 2) / 17.0) ** 2)) + .35 * np.sin(.5 * S_) * np.cos(.4 * Z_)
    dl = -46.0 * ease(0, 2.2, w)
    n_ = len(u)
    if w > 0:
        Y[:, n_:n_ + 2] = lerp(Y[:, n_ - 1:n_], dl, np.minimum(1, 1.6 * taper[:, :1]))
    else:
        Y[:, n_:n_ + 2] = Y[:, n_ - 1:n_]
    p = np.stack((X_, Y, Z_), 2)[::-1] + BK
    n = K_.normals(p, False)
    if n[:, :, 1].mean() < 0:
        p = p[:, ::-1]
        n = K_.normals(p, False)
    m.add(p, TANAH, 1, n, p)
    for d in (-1, 1):                                                          # pohon kecil dan domba ikut bergeser
        q = BK + V(d * (6.5 + w), 17 * exp(-(6.5 / 15.5) ** 2 - (5 / 17) ** 2) - .2, 3)
        m.rod(q, q + V(0, 2.2, 0), .22, CAT, COKELAT, 9)
        for j, (a, b_, r) in enumerate(((0, 3.0, 1.35), (.8, 2.5, .95), (-.8, 2.6, 1.0))):
            bola(m, q + V(a, b_, .3 * j), r, CAT, garis=.06, v=(HIJAU, SAGE)[j % 2], n=15, b=10)
        o = BK + V(d * (3.0 + w), 17 * exp(-(3 / 15.5) ** 2 - (10 / 17) ** 2) + .55 + .7 * denyut(TPT, TPT + .35, T), 8)
        for j in range(7):
            bola(m, o + V(.42 * cos(j * 2.4) * (j > 0), .25 * sin(j * 1.7) + .1, .36 * sin(j * 2.4) * (j > 0)), .42, CAT, garis=.04, v=KERTAS, n=11, b=8)
        bola(m, o + V(-.55 * d, .32, .35), V(.24, .26, .28), CAT, garis=.03, v=ARANG, n=11, b=8)
        for a in (-.25, .25):
            m.rod(o + V(a, -.6, 0), o + V(a, 0, 0), .07, CAT, ARANG, 7)
    # gunting raksasa dari langit
    b = kw(T, (13.8, .15), (14.45, 1.05), (14.70, 1.10), (TPT, .0), (15.3, 0.0))
    y = kw(T, (13.8, 46), (14.45, 39), (14.72, 38), (TPT, 30), (15.2, 30))
    kuat = 1 - ease(15.02, 15.40, T)
    gunting_cahaya(m, BK + V(0, y, 4), np.column_stack((V(1, 0, 0), V(0, -1, 0), V(0, 0, -1))), 27, b, kuat)
    if TPT < T < TPT + .4:
        k = 1 - (T - TPT) / .4
        m.box(BK + V(0, 9, 4), (.35 * k, 40, .35 * k), SINAR, 1)
        percik(m, BK + V(0, 15, 6), T - TPT, 60, 20, 5, 4, .6, .22, 9)
    for j in range(8):
        for d in (-1, 1):
            debu(m, BK + V(d * (w + 1), .3, -14 + 5 * j), T - TBK - .05 * j, 3.2, 6, 1.0, .22)
    k = ease(15.3, 15.6, T)
    for d, n_a in ((-1, "aku"), (1, "juno")):
        o = BK + V(-.4 + 1.1 * d, 0, 40.4)
        o[1] = .15 + 17.0 * exp(-(o[0] / 15.5) ** 2 - ((o[2] - 1000 + 2) / 17.0) ** 2)
        g = kocok(T, TPT, naik=.6)
        ka, ki = V(-.50, lerp(1.5, 1.95, k), .62), V(.45, lerp(2.4 + g, 2.0, k), .72)
        anak(m, T, n_a, o, .22 - .25 * d, ka=ka, ki=ki, jari=("batu", tuple(lerp(np.array(SUIT["gunting" if d < 0 else "kertas"], float), np.array(SUIT["kertas"], float), k))), arah=(None, V(.15, 1, .2)), telapak=(None, V(0, 0, 1)), id="b" + n_a, turn=-.15 * d,
             rasa=dict(senyum=.5 - 1.0 * k, mata=1.0 + .15 * k, sedih=.7 * k, alis=.5 * k, lirik=(.7 * (1 - k) - .5 * d * k * ease(15.9, 16.1, T), .1)))


# ############################################################ 4. aturan dan larangan
def aturan(m, T):
    """Hanya berhasil dengan sahabat: bersama koki cuma keluar kerikil."""
    suasana(m, T, 0)
    P0 = V(30.0, 0, -20.0)
    y = kocok(T, 17.10)
    k = ease(17.52, 17.78, T)
    A_ = P0 + V(-.1, 0, 0)
    putar_ = lerp(BARAT + .75, TIMUR - .75, k)
    anak(m, T, "aku", A_, putar_, ka=lerp(V(-.42, 2.3 + y, .75), V(-.45, 1.5, .5), k), ki=lerp(V(.45, 1.5, .5), V(.42, 2.45 + kocok(T, 17.95), .92), k), jari=("batu", "batu"), arah=(V(-.3, 1, .2), V(.3, 1, .2)), telapak=(V(0, 0, 1),) * 2, id="a1", rasa=dict(senyum=-.25 + .9 * k, mata=.75 + .25 * k, alis=.2, lirik=(-.4 + .9 * k, -.3 * (1 - k))))
    kk = P0 + V(-2.5, 0, .1)
    g = [kk + V(-.5, 1.45, .3), kk + V(.72, 2.3 + y, .55)]
    g = figuran(m, T, "koki", kk, TIMUR - .75, dunia_tangan=g, id="kk", rasa=dict(senyum=-.2, mata=1.2, alis=.6, lirik=(.6, -.5)))
    tangan_suit(m, g[1] - .06 * V(.3, 1, .2), arah_tangan(V(.3, 1, .2)), TANGAN, "gunting", KULIT_["koki"], 1)
    tangan_suit(m, g[0] + V(0, .06, 0), arah_tangan(V(-.1, -1, .2)), TANGAN, "batu", KULIT_["koki"], -1)
    t = T - 17.16
    if t > 0:                                                                  # kerikil kecil
        q = P0 + V(-1.3 + .25 * t, 0, 1.0)
        q[1] = max(.10, 2.7 - 9.8 * t * t) if t < .515 else .10 + .5 * abs(sin(9 * (t - .515))) * exp(-7 * (t - .515))
        batu(m, q, .13, rot(5 * t), 0, 1, .025)
    jx = kw(T, (17.42, 5.6), (17.74, 1.86), (17.9, 1.72), (18.6, 1.72))
    J_ = P0 + V(jx, .35 * denyut(17.45, 17.78, T), .1)
    anak(m, T, "juno", J_, BARAT + .75, ka=V(-.42, 2.45 + kocok(T, 17.95), .92), ki=V(.45, 1.5, .5), jari=("gunting", "batu"), arah=(V(-.3, 1, .2), None), telapak=(V(0, 0, 1), None), id="a2", lean=.18 * (1 - ease(17.7, 17.9, T)), feet=[(J_ + V(-.2, .25 * (jx > 1.8), .1), None), (J_ + V(.25, 0, -.1), None)], rasa=dict(senyum=.8, marah=.25, mata=1.0))
    c = P0 + V(.75, 3.1, .85)
    if T > 17.95:
        percik(m, c, T - 17.95, 50, 7, 2, 3, .6, .07, 5)
        melayang(m, T, P0, 3.6, 26, 1.0 * ease(17.95, 18.3, T))
        sinar_tangan(m, c, .9, T)


@di_efek
def e_aturan(T, eye):
    c = V(30.75, 3.1, -19.0)
    return X.pukulan(c, T - 17.95, 1.8, X.EMAS_, None, 40, benih=4, kilat=.5) + X.dinding_kejut(V(30, 0, -20), T - 17.95, X.EMAS_, 6, 1.0, .5)


PALU = (18.86, 19.22, 19.55)
KLIK = (20.42, 20.78)


def larang(m, T):
    """Papan larangan dipaku, lalu sarung tangan oven digembok."""
    suasana(m, T, 0)
    B = V(30.0, 0, -24.0)
    g = sum(.05 * exp(-14 * (T - p)) * sin(60 * (T - p)) for p in PALU if T > p)
    papan_larangan(m, B + V(0, .9 - .25 * sum(T > p for p in PALU) * 1.0 + .0, 0), g)
    kotak(m, B + V(4.25, .75, .7), (1.8, 1.5, 1.4), CAT, COKELAT, garis=.05)
    o = B + V(4.25, 1.5, .7)
    a = max(-1.0, min([1.0] + [1.0] )) if False else 0
    u = 0.0
    for p in PALU:
        u += float(np.interp(T, [p - .26, p - .10, p, p + .06, p + .2], [0, 1, -.25, -.15, 0]))
    tg = o + V(-1.05 + .5 * max(0, u), 2.35 + 1.05 * u, .55)
    gm = o + V(-.25, 1.7, .7)
    tg = figuran(m, T, "wali", o, -.62, dunia_tangan=[tg, gm], id="w2", lean=.08 - .10 * u, rasa=dict(marah=.85, senyum=-.5, mata=.85, lirik=(-.4, .2)))[0]
    d = unit(V(-.95, .55 + .75 * u, .1))
    m.rod(tg - .1 * d, tg + 1.15 * d, .06, CAT, COKELAT, 8)
    k_ = tg + 1.15 * d
    z = unit(np.cross(d, V(0, 0, 1)))
    m.rod(k_ - .34 * z, k_ + .34 * z, .19, CAT, ABU, 11)
    m.rod(k_ - .38 * z, k_ + .38 * z, .225, 3, 0, 11)
    for i, p in enumerate(PALU):
        if T > p:
            percik(m, B + V(3.05, 4.9, .5), T - p, 16, 5, i, 3, .35, .05, 7)
    for j, (d_, n) in enumerate(((-1, "aku"), (1, "juno"))):
        q = B + V(1.35 * d_ - 4.4, 0, 6.8)
        b = KLIK[j]
        s = kw(T, (19.6, 0), (20.1, 1), (22, 1))
        t = ease(b - .12, b, T)
        ln = .10 * exp(-8 * max(0, T - b)) * sin(40 * max(0, T - b))
        for_ = V(0, .10 * ln, 0)
        anak(m, T, n, q, -.12 * d_, ka=V(-.42, 1.72, .80) + for_, ki=V(.42, 1.72, .80) + for_, sarung=(1, 1), arah=(V(-.12, 1, .25), V(.12, 1, .25)), telapak=(V(0, 0, 1),) * 2, kunci_=(max(.03, t),) * 2, id="g" + n, nod=.12 * s, rasa=dict(senyum=-.55, sedih=.9, mata=1.0, alis=.3, lirik=(.35 * d_ * sin(2.4 * T), .5 - .8 * ease(20.1, 20.5, T))))
        if T > b:
            kilau(m, q + V(.42, 1.6, 1.35), .5 * max(0, 1 - (T - b) / .22), m.eye, .4)


# ############################################################ 5. Raja Iblis datang
TAT = 22.50


def bekas_dapur(m, T):
    """Dapur dengan wastafel dan tumpukan piring sesudah atapnya hilang."""
    wastafel(m, DP + V(0, 0, -2.2), .8, T)
    tumpuk(m, DP + V(-3.4, 0, -2.4), 16, 2)
    tumpuk(m, DP + V(3.5, 0, -2.4), 12, 5)


def atap(m, T):
    """Atap restoran dicabut."""
    suasana(m, T, 2)
    bekas_dapur(m, T)
    g = .05 * sin(47 * T) * ease(21.75, 22.4, T) * (1 - ease(23.0, 23.4, T))
    u = ease(TAT - .1, TAT + .65, T) ** 1.6
    v = ease(23.15, 23.9, T)
    c = DP + V(-60 * v, 7.15 + 24 * u + 10 * v, 1.0 - 20 * u) + V(g, g, 0)
    R = tilt(-.55 * u) @ roll(.9 * v)
    m_ = Mesh()
    kotak(m_, V(0, 0, 0), (18.6, .7, 14.6), CAT, MERAH, garis=.07)
    kotak(m_, V(0, -.38, 0), (18.0, .10, 14.0), CAT, KREM, garis=0)
    for x in (-5, 0, 5):
        kotak(m_, V(x, -.55, 0), (.5, .3, 13.8), CAT, KERTAS, garis=.03)
    bola(m_, V(0, -1.0, 2.5), V(.5, .28, .5), CAT, garis=.04, v=KUNING)
    m_.rod(V(0, -.4, 2.5), V(0, -.9, 2.5), .05, CAT, ARANG, 6)
    tempel(m, m_, c, R)
    ot = DP + V(0, -66.0, -64)
    jr = ease(21.62, 21.86, T)
    jr *= 1 - ease(22.56, 22.80, T)
    kecil = ease(21.56, 21.72, T) * (1 - ease(22.78, 22.86, T))
    if kecil > .02:                                                            # ujung jarinya menyelip di antara dinding dan atap
        for d in (-1, 1):
            for j in range(4):
                tr = 0.0
                a_ = V(d * (1.9 + 1.25 * j), -.95 + tr, -5.4)
                b_ = V(d * (1.9 + 1.25 * j), -1.15 - .12 * (j % 2) + tr, lerp(-4.6, -1.7 - .25 * abs(j - 1.5), jr))
                m.rod(c + R @ a_, c + R @ b_, .62 * kecil, 266, 0, 17)
                bola(m, c + R @ b_, .62 * kecil, 266, garis=.05, v=0, n=17, b=11)
                bola(m, c + R @ (b_ + V(0, .22, .38)), V(.36, .24, .30) * kecil, 266, garis=.03, v=6, n=13, b=8)
    th = lambda d: c + R @ V(8.6 * d, -.4, -6.6) + V(0, -1.5 - 16 * (1 - ease(22.45, 22.75, T)), -7.5 - 22 * (1 - ease(22.45, 22.75, T)))
    m1 = lerp(0, 1, ease(23.2, 23.8, T))
    raja(m, T, ot, 0, SR, kanan=lerp(th(-1), DP + V(-22, 6, -40), m1), kiri=lerp(th(1), DP + V(22, 5, -38), m1), jari_ka=(.35, .35, .35, .35, .6), jari_ki=(.35, .35, .35, .35, .6), lean=.10 + .12 * m1, tunduk=.42, marah=.95, mata=1.05, buka=.10 + .25 * denyut(22.3, 23.3, T), lirik=(0, -.6))
    if T > 21.8:
        q = np.random.default_rng(4).random((4, 40))
        for j in range(40):                                                    # serpihan langit-langit
            t = T - 21.85 - 1.0 * q[0, j]
            if 0 < t < 1.2:
                p = DP + V(-7 + 14 * q[1, j], 6.8 - 5 * t * t, -3 + 9 * q[2, j])
                if p[1] > .1 and np.linalg.norm(p - m.eye) > 2.5:
                    kotak(m, p, .10 + .28 * q[3, j] * V(1, .4, .8), CAT, (KREM, MERAH, KERTAS)[j % 3], rot(5 * t + j) @ tilt(6 * t), .02)
    k = ease(21.75, 21.95, T)
    for d, n in ((-1, "aku"), (1, "juno")):
        o = DP + V(1.45 * d, 0, 1.6)
        anak(m, T, n, o, -.10 * d + pi * 0, ka=V(-.45, 1.65 + .9 * k, .7), ki=V(.45, 1.65 + .9 * k, .7), sarung=(1, 1), arah=(V(-.1, 1, .1), V(.1, 1, .1)), telapak=(V(0, 0, 1),) * 2, id="t" + n, turn=0, nod=-.55 * k, lean=-.06 * k, bob=.05 * abs(sin(20 * T)) * k * (1 - ease(23.2, 23.5, T)), rasa=dict(mata=1.0 + .4 * k, buka=.45 * k, alis=.8 * k, senyum=-.3, lirik=(0, .9 * k)))


@di_efek
def e_atap(T, eye):
    d = []
    for x in (-8.5, 8.5):
        d += X.debu_(DP + V(x, 6.6, -1), T - TAT, 3.0, T, int(abs(x)), n=14)
    return d


def bulan_patah(m, c=None, r=100, **k):
    bulan(m, MB if c is None else c, r, roll(-.05), 1)


def siapa(m, T):
    """Siapa yang memecahkan bulanku?"""
    suasana(m, T, 2)
    ot = DP + V(0, -66.0 + 12.5 * ease(24.42, 24.95, T), -64)
    b = bicara(T)
    tj = ease(25.75, 26.15, T)
    sikap = lerp(DP + V(-22, 6, -40), DP + V(-20, 34, -58), tj)
    raja(m, T, ot, 0, SR, kanan=sikap, kiri=DP + V(22, 5, -38), jari_ka=(1, .0, .0, .0, .2) if tj > .3 else (.2, .2, .2, .2, .4), jari_ki=(.35, .35, .35, .35, .6), lean=.20 - .06 * tj, tunduk=.38 - .15 * tj, toleh=.10 * sin(1.2 * T) - .16 * tj, marah=1.0 - .3 * tj, sedih=.55 * tj, mata=1.0 + .1 * b, buka=.95 * b, lirik=(-.5 * tj, -.6 + 1.0 * tj))
    bulan(m, DP + V(-88, 178, -400), 58, roll(-.05), 1)
    for d, n in ((-1, "aku"), (1, "juno")):
        o = DP + V(1.35 * d, 0, 3.2)
        gg = .02 * sin(37 * T + d)
        anak(m, T, n, o, pi, ka=V(-.55, 1.6, -.25 + gg), ki=V(.55, 1.6, -.25 + gg), sarung=(1, 1), arah=(V(0, -.6, 1), V(0, -.6, 1)), id="p" + n, nod=-.45, rasa=dict(mata=1.3))
    bekas_dapur(m, T)


TKC, TLS = 29.18, 29.52


def buka(m, T):
    """Bu wali kota menghela napas dan membuka gemboknya."""
    suasana(m, T, 2)
    bekas_dapur(m, T)
    h = kw(T, (27.4, 0), (27.95, .5), (28.35, -1), (28.7, 0), (31, 0))
    ki = ease(28.62, 28.95, T)
    W_ = DP + V(0, 0, .2)
    kn = lerp(V(.45, 1.35, .35), V(.30 + .03 * sin(20 * T), 2.10, .95), ki)
    ang = kw(T, (28.9, 0), (TKC, 0), (TKC + .14, 1.6), (31, 1.6))
    kn = figuran(m, T, "wali", W_, 0.0, [(-.42, 1.55 - .1 * h, .45), tuple(kn)], id="w3", bob=.05 * h, nod=.16 * (h < 0) * -h, rasa=dict(mata=lerp(.50, .85, ki), sedih=.55 * (1 - ki), buka=max(.5 * max(0, -h) * (T < 28.5), bicara(T) if T > 28.6 else 0), senyum=-.3 + .15 * ki, alis=-.2, marah=.3 * ki, lirik=(.5 * sin(2.5 * T) * ki, -.2)))[1]
    q = kn + V(0, .28, .10)                                               # kunci emas besar
    R = roll(ang)
    s_ = np.linspace(0, 2 * pi, 15)
    for x, y in zip(s_, s_[1:]):
        m.rod(q + R @ V(.17 * cos(x), .42 + .17 * sin(x), 0), q + R @ V(.17 * cos(y), .42 + .17 * sin(y), 0), .05, CAT, EMAS, 7)
    m.rod(q + R @ V(0, .26, 0), q + R @ V(0, -.32, 0), .05, CAT, EMAS, 7)
    for y in (-.28, -.14):
        m.rod(q + R @ V(0, y, 0), q + R @ V(.16, y, 0), .045, CAT, EMAS, 7)
    t = T - TLS
    for d, n in ((-1, "aku"), (1, "juno")):
        o = DP + V(1.62 * d, 0, 2.0)
        lp = t > 0
        s = ease(.0, .22, t)
        y = 1.72 + .30 * s + .10 * sin(26 * T) * denyut(.2, .55, t)
        kk = dict(id="u" + n, turn=-.35 * d * (1 - s), rasa=dict(senyum=lerp(-.25, .85, ease(-.3, .15, t)), marah=.55 * s, mata=1.0 + .1 * s, alis=.2, lirik=(-.7 * d * (1 - s), .1)))
        if not lp:
            anak(m, T, n, o, -.30 * d, ka=V(-.42, y, .72), ki=V(.42, y, .72), sarung=(1, 1), arah=(V(-.1, 1, .2), V(.1, 1, .2)), telapak=(V(0, 0, 1),) * 2, kunci_=(max(.03, 1 - ease(TKC, TKC + .2, T)),) * 2, **kk)
        else:
            f = .5 + .5 * sin(22 * t)
            j = tuple(np.array(SUIT["kertas"], float) * (1 - ease(.10, .30, t)) * 1.0 + np.array(SUIT["batu"], float))
            anak(m, T, n, o, -.30 * d, ka=V(-.42 - .22 * s, y, .72), ki=V(.42 + .22 * s, y, .72), jari=(j, j), arah=(V(-.1, 1, .2), V(.1, 1, .2)), telapak=(V(0, 0, 1),) * 2, **kk)
            for e in (-1, 1):                                                  # sarung tangan jatuh
                p = o + rot(-.30 * d) @ V(.42 * e * (1 + 1.2 * t), 1.72, .9 + .8 * t) + V(0, 1.5 * t - 9.8 * t * t, 0)
                p[1] = max(.35, p[1])
                sarung_oven(m, p, roll(-e * 4.0 * min(t, .42)) @ tilt(2.5 * min(t, .42)), SARUNG, e, .03, MERAH if d < 0 else TOSCA)


# ############################################################ 6. pertarungan
AK, JN = V(26.2, 0, -21.5), V(29.6, 0, -21.5)                                  # tempat keduanya bertarung


def alam(m, T, langit=2, belah=0.0, kado_=0, atap_=False, bulan_=True, pusat=(0, 0, 0), cahaya=0.0):
    """Kota di badai. kado_ 1 = kotak kado meteor sudah ada di lapangan."""
    suasana(m, T, langit, belah, cahaya, pusat)
    if bulan_:
        bulan(m, V(-150, 190, -470), 62, roll(-.05), 1)
    if kado_:
        batu(m, KD + V(0, 5, 0), 4.0, panas=.5)
        kado(m, KD, 1.0, T, 1.0)
    mobil(m, V(10, 0, 13), TIMUR, MERAHMUDA, 1.0)
    batu(m, V(10, 1.75, 13), 3.1, rot(.4) @ tilt(.6), .15, 3, .05)


def batu_a(m, T):
    """Batu!"""
    alam(m, T, bulan_=False)
    y = kocok(T, 30.27, naik=.7)
    s = ease(30.05, 30.27, T)
    for d, n, o in ((-1, "aku", AK), (1, "juno", JN)):
        o = V(28.0 + 1.3 * d, 0, -20.1)
        anak(m, T, n, o, pi + .25 * d, ka=V(-.50, 2.15 + y, .95) if d < 0 else V(-.55, 1.5, .3), ki=V(.55, 1.5, .3) if d < 0 else V(.50, 2.15 + y, .95), jari=("batu", "batu") if d < 0 else ("batu", "gunting"), arah=(V(0, .55, -1), None) if d < 0 else (None, V(0, .55, -1)), id="r" + n, lean=.20 * s, feet=[(o + V(.34, 0, .45), None), (o + V(-.34, 0, -.45), None)], bob=-.12, rasa=dict(marah=.9, senyum=.3, buka=.85 * denyut(30.2, 30.66, T), mata=1.05))
    a, b = V(-6, 150, 170), V(30, 44, -20)
    if T > 30.3:
        u = (T - 30.3) / .75
        meteor(m, T, lerp(a, b, u), 9.0, b - a, 1, 1)
    melayang(m, T, V(28, 0, -19), 4.6, 34, 1.4 * ease(30.2, 30.6, T))


@di_efek
def e_batu_a(T, eye):
    return X.pukulan(V(27.2, 2.2, -21.3), T - 30.27, 1.6, X.EMAS_, None, 40, benih=1, kilat=.45) + X.dinding_kejut(.5 * (AK + JN) + V(0, 0, 1), T - 30.27, X.EMAS_, 7, 1.2, .5)


TGK, TLB = 31.30, 32.36                                                        # ditangkap, dilempar balik
H1 = V(11.0, 17.0, -84.0)


def tangan_lempar(T):
    return V(*kw(T, (30.9, 9, 6, -84), (TGK - .12, *(H1 + V(1, 2, 3))), (TGK, *H1), (TGK + .12, *(H1 + V(-2, -3, -9))), (31.72, *(H1 + V(-3, 2, -8))), (32.08, 0, 33, -116), (TLB, 14, 32, -76), (TLB + .20, 30, 3, -62), (33.2, 23, -5, -68), (34, 19, -6, -72)))


def batu_b(m, T):
    """Ia menangkap meteornya, lalu melemparkannya kembali."""
    alam(m, T)
    h = tangan_lempar(T)
    w = kw(T, (31, .1), (31.8, .25), (32.08, -.75), (TLB, .45), (32.7, .55), (34, .4))
    g = ease(31.45, 31.7, T) * (1 - ease(31.95, 32.1, T))
    q = raja(m, T, RJ + G, 0, SR, kanan=h, kiri=V(54, 2, -78), puntir=w, lean=.05 + .22 * ease(32.1, 32.5, T), jari_ka=(.32, .32, .32, .32, .6) if T < TLB else (.9, .9, .9, .9, .9), R_ka=arah_tangan(V(.1, .5, .3) if T < 32 else V(.3, .8, .5), V(.35, .2, 1)), jari_ki="batu", marah=.9 - .5 * g, senyum=.9 * g, mata=1.0 + .25 * denyut(31.0, 31.5, T), buka=.35 * g + .8 * denyut(32.1, 32.8, T), lirik=(-.7 * (1 - ease(32.0, 32.3, T)), .1), toleh=-.25 * (1 - ease(32.0, 32.3, T)))
    c = q["kanan"] + V(.5, .2, 5.5)
    a = V(12, 78, 60)
    if T < TGK:
        meteor(m, T, lerp(q["kanan"] + V(.5, .2, 5.5), a, (TGK - T) / .85), 6.4, c - a, 1, 1)
    elif T < TLB:
        batu(m, c, 6.4, rot(.6), .8, 1, .06)
    else:
        t = T - TLB
        p0 = tangan_lempar(TLB) + V(.5, 9, 5.5)
        meteor(m, T, p0 + V(8, 48, 22) * t - V(0, 9 * t * t, 0), 6.4, V(8, 40, 22), 1, 1)
    for d, n, o in ((-1, "aku", AK), (1, "juno", JN)):
        k = ease(31.35, 31.6, T)
        anak(m, T, n, o, pi, ka=V(-.50, 2.3 - .8 * k, .8 - .3 * k), ki=V(.5, 1.5, .4), jari=("batu", "batu"), arah=(V(0, .7, -1), None), id="q" + n, lean=.10 - .16 * k - .10 * ease(TLB, TLB + .2, T), rasa=dict(mata=1.3))


@di_efek
def e_batu_b(T, eye):
    c = H1 + V(1, 8, 12)
    return X.pukulan(c, T - TGK, 13, X.API_, None, 40, benih=2, kilat=.5, laju=2) + X.cincin_suar(c, T - TGK, 22, X.API_, .5, .05)


def _lari(T, n):
    s = kw(T, (33.2, 0), (33.6, 1.8), (34.9, 13.2), (35.4, 16.2), (36, 16.8))
    x = dict(aku=27.0, juno=30.2)[n]
    return V(x + .5 * sin(.4 * s + (n == "juno")), 0, -21.0 + s), s


def lempar(m, T):
    """Dikejar meteornya sendiri."""
    alam(m, T, bulan_=False)
    a, b = V(20, 74, -70), KD + V(-6, 13, -18)
    u = ease(33.0, 35.7, T) * .9 + .1 * (T - 33.0) / 2.7
    c = lerp(a, b, u) + V(0, 9 * sin(pi * u), 0)
    meteor(m, T, c, 4.6, V(.12, -.62, 1), 1, 1, 1.0)
    raja(m, T, RJ, 0, SR, kanan=V(8, 6, -46), kiri=V(56, 8, -48), jari_ka="kertas", jari_ki="kertas", lean=.12, tunduk=.12, marah=.7, senyum=1.0, buka=.55 + .25 * abs(sin(9 * T)), mata=.8, bank=.05 * sin(9 * T))
    for n, dl in (("aku", 0), ("juno", 1)):
        o, s = _lari(T, n)
        f = s / 1.15 + .5 * dl
        ay = cos(f * pi)
        st = ease(35.05, 35.4, T)
        if n == "juno":
            yaw, tr = pi * st, 0
        else:
            yaw, tr = .0, .9 * sin(2.2 * T)
        A = rot(yaw)
        def pijak(j, d):
            sj = (j + .5 - .5 * dl) * 1.15
            return V(dict(aku=27.0, juno=30.2)[n] + .5 * sin(.4 * sj + dl) + .18 * d, 0, -21.0 + sj)
        kk = steps(f, pijak, contact=.62) if st <= 0 else [(o + A @ V(.34 * d, .30 * sin(pi * st), -.24 * d), None) for d in (-1, 1)]
        anak(m, T, n, o, yaw, ka=V(-.52, 1.75 + .35 * abs(ay), .15 - .65 * ay * (1 - st)), ki=V(.52, 1.75 + .35 * abs(ay), .15 + .65 * ay * (1 - st)), jari=("batu", "kertas" if n == "juno" else "batu"), id="n" + n, feet=kk, lean=.26 * (1 - st), bob=.16 * abs(sin(f * pi)) * (1 - st), turn=tr * (1 - st), rasa=dict(mata=1.35, buka=.7, senyum=-.5, alis=.7, sedih=.4 if n == "aku" else 0, marah=.5 * st))
        if st < .5:
            debu(m, o + V(0, 0, -.8), (T * 2.6 + .5 * dl) % 1 * .5, .8, 5, .5, .3)


TKT, TBG, TPI = 36.33, 36.86, 38.08                                            # telapak menghentak, meteor masuk, pita


def kertas(m, T):
    """Kertas! Jalan melipat dan membungkusnya seperti kado."""
    alam(m, T, bulan_=False)
    a, b = KD + V(-10, 40, -44), KD + V(0, 5.0, 0)
    u = min(1, max(0, (T - 35.45) / (TBG - 35.45)))
    t = T - TBG
    c = lerp(a, b, u ** 1.15)
    if t < 0:
        meteor(m, T, c, 4.0, b - a, 1, 1)
    else:
        batu(m, b + V(0, .5 * exp(-6 * t) * sin(18 * t), 0), 4.0, rot(2.1 * TBG) @ tilt(2.7 * TBG), 1 - .5 * ease(0, .8, t), 1)
    w = kw(T, (TKT, 0), (TKT + .12, .07), (TBG, .30), (37.5, .86), (37.82, 1.0), (40, 1.0)) if T > TKT else 0
    g = .10 * exp(-5 * max(0, T - TPI)) * sin(26 * max(0, T - TPI))
    p = kw(T, (TPI - .16, 0), (TPI, 1.22), (TPI + .12, .92), (TPI + .24, 1.0), (40, 1.0))
    if T > TKT - .02:
        kado(m, KD, w, T, p, R=roll(.02 * sin(30 * T) * (T < 37.9)) if t > 0 else eye3)
    J_ = V(33.6, 0, 3.4)
    d_ = ease(TKT - .16, TKT, T)
    naik = denyut(TKT - .55, TKT, T)
    k = ease(37.7, 38.0, T)
    yj = ke(J_, KD)
    A = rot(yj)
    y = lerp(2.0 + .8 * naik, .62, d_) * (1 - k) + 1.6 * k
    anak(m, T, "juno", J_, yj + .75 * k * -1, ka=V(-.40, y, .85), ki=V(.40, y, .85), jari=("kertas", "kertas"), arah=(A @ V(-.1, .1 * (1 - k) + k, 1 - k),) * 2, telapak=(A @ V(0, -1 + k, k),) * 2, id="e1", bob=-.72 * d_ * (1 - k) + .10 * naik, lean=.42 * d_ * (1 - k), feet=[(J_ + A @ V(.34 * d, 0, -.34 * d), None) for d in (-1, 1)], rasa=dict(marah=.9 * (1 - k), buka=.8 * denyut(TKT - .1, TKT + .4, T), senyum=.2 + .6 * k, mata=1.05))
    o = V(31.0, 0, 4.2)
    anak(m, T, "aku", o, ke(o, KD) - .5 * k, ka=V(-.45, 1.9 + .3 * (1 - k), .55), ki=V(.45, 1.9 + .3 * (1 - k), .55), jari=("batu", "batu"), arah=(V(0, 1, 0),) * 2, id="e2", feet=[(o + rot(ke(o, KD)) @ V(.2 * e, 0, .05 * e), 0, rot(ke(o, KD))) for e in (-1, 1)], lean=-.12 * (1 - k), rasa=dict(mata=1.35 - .3 * k, senyum=-.4 + 1.1 * k, buka=.5 * (1 - k), alis=.7))
    if T > TPI:
        percik(m, KD + V(0, 11, 0), T - TPI, 60, 12, 7, 3, .8, .16, 7)


@di_efek
def e_kertas(T, eye):
    J_ = V(33.9, .1, 2.6)
    d = X.dinding_kejut(J_, T - TKT, X.EMAS_, 9, 1.2, .55) + X.cincin_suar(J_ + V(0, .4, 0), T - TKT, 3.2, X.EMAS_, .45, .05)
    d += X.debu_(KD + V(-5, .2, 4), T - TBG, 3.5, T, 2, n=14) + X.debu_(KD + V(5, .2, 4), T - TBG, 3.5, T, 3, n=14)
    return d + X.cincin_suar(KD + V(0, 11, 0), T - TPI, 8, X.EMAS_, .5, .05)


TA_, TPD = 39.98, 41.26                                                        # awan terbelah, pedang terpotong (waktu cerita)
LAMBAT.update(gunting_=((38.6, 1), (40.35, 1), (40.5, .43), (41.94, .43), (42.02, 1.35), (43.2, 1.35)))
TPD_C = 41.11
LP_, PTG = 5.4, .50                                                            # panjang pedang dan letak potongannya


def pedang_raja(T):
    """(tangan, arah pedang) saat menebas."""
    h = kw(T, (38.6, 9, 6, -84), (39.3, 8, 26, -98), (40.55, 7, 30, -102), (40.80, 7, 29, -98), (TPD_C, 12, 15, -74), (41.35, 16, 2, -71), (41.6, 15, -7, -70), (43, 14, -8, -71))
    D = kw(T, (38.6, -.10, .95, .2), (39.3, .10, .95, -.25), (40.55, .10, .9, -.40), (40.80, .16, 1, -.2), (TPD_C, .72, .66, .22), (41.6, .95, .02, .30), (43, .92, .06, .30))
    return V(*h), unit(V(*D))


def gunting_(m, T):
    """Gunting! Awan terbelah, lalu pedangnya."""
    alam(m, T, belah=kw(T, (TA_ - .02, 0), (TA_ + .10, .03), (TA_ + .55, .34), (42, .42), (44, .44)) if T > TA_ - .02 else 0, kado_=1)
    h, D = pedang_raja(T)
    kt = T > TPD_C
    q = raja(m, T, RJ + G, 0, SR, kanan=h, kiri=V(54, 2, -78), bilah=D, utuh=PTG if kt else 1.0, puntir=kw(T, (38.6, -.1), (40.6, -.45), (41.3, .3), (43, .25)), lean=kw(T, (38.6, .0), (40.6, -.10), (41.3, .24), (43, .20)), marah=1.0, buka=.8 * denyut(40.5, 41.5, T), mata=1.0 + .35 * ease(TPD_C, TPD_C + .2, T), lirik=(0, -.4))
    y = kocok(T, 38.86, naik=.7)
    for d, n, o in ((-1, "aku", AK), (1, "juno", JN)):
        s = ease(38.7, 38.86, T)
        sn = float(np.interp(T, [39.3, TA_ - .08, TA_, 40.4, TPD_C - .06, TPD_C, 42], [0, 0, 1, 0, 0, 1, 1]))
        j = np.array(SUIT["gunting"], float)
        anak(m, T, n, o, pi, ka=V(-.45, 2.75 + y, .75) if d < 0 else V(-.5, 1.6, .5), ki=V(.5, 1.5, .3) if d < 0 else V(.45, 2.5 + y, .75), jari=(tuple(j), "batu") if d < 0 else ("batu", "kertas"), arah=(V(0, 1, -.35), None) if d < 0 else (None, V(0, 1, -.35)), telapak=(V(0, .35, -1), None) if d < 0 else (None, V(0, .35, -1)), id="v" + n, lean=.08, feet=[(o + V(.34, 0, .35), None), (o + V(-.34, 0, -.35), None)], rasa=dict(marah=.9, mata=1.1))
    # gunting langit
    b = kw(T, (38.95, .1), (39.55, 1.15), (39.75, 1.20), (TA_, 0), (40.3, 0))
    k = ease(38.95, 39.25, T) * (1 - ease(TA_ + .10, TA_ + .42, T))
    gunting_cahaya(m, V(29, 44, -300), np.column_stack((V(1, 0, 0), V(0, .995, -.1), V(0, .1, .995))), 215, b, k)
    if TA_ < T < TA_ + .3:
        kk = 1 - (T - TA_) / .3
        m.box(V(30, 130, -300), (3.5 * kk, 420, 3.5 * kk), SINAR, 1)
    # gunting pedang
    h2, D2 = pedang_raja(TPD_C)
    c = h2 + SR * (.6 + .8 + PTG * (LP_ - .8)) * D2
    b = kw(T, (40.45, .3), (40.78, 1.25), (40.98, 1.15), (TPD_C, 0), (41.4, 0))
    k = ease(40.45, 40.70, T) * (1 - ease(TPD_C + .16, TPD_C + .45, T))
    sb = unit(np.cross(D2, V(0, 0, 1)))
    ar = unit(V(.55, -1, .1))
    ar = unit(ar - D2 * (ar @ D2))
    gunting_cahaya(m, c - 19 * ar + V(0, 0, 3), np.column_stack((D2, ar, np.cross(D2, ar))), 36, b, k)
    if kt:
        t = T - TPD_C
        ujung(m, h2 + V(14, 0, 8) * t * 1.6 + V(0, 34 * t - 62 * t * t, 0), D2, t)


def ujung(m, h, D, t, putar_=3.4):
    """Potongan ujung pedang yang berputar jatuh."""
    m_ = Mesh()
    L, tg = LP_, .5 * (1 + PTG)
    a = -(.8 + (L - .8) * tg) * V(0, 1, 0)
    pedang(m_, a, V(0, 1, 0), V(1, 0, 0), L, PTG, 1.0, gagang=False)
    c = h + SR * (.62 + .8 + (L - .8) * tg) * D
    tempel(m, m_, c, align(D) @ roll(putar_ * t) @ tilt(.6 * t), SR)


@di_efek
def e_gunting_(T, eye):
    h2, D2 = pedang_raja(TPD_C)
    c = h2 + SR * (.6 + .8 + PTG * (LP_ - .8)) * D2
    d = X.pukulan(V(30, 60, -200), T - TA_, 70, X.KILAT_, None, 50, benih=5, kilat=.45, laju=4)
    d += X.pukulan(c, T - TPD_C, 17, X.KILAT_, None, 70, benih=6, kilat=.75, laju=2.4) + X.cincin_suar(c, T - TPD_C - .01, 30, X.KILAT_, .5, .05)
    return d + X.dinding_kejut(.5 * (AK + JN), T - 38.86, X.KILAT_, 6, 1.1, .45)


TJT = 43.18


def patah(m, T):
    """Ujung pedang menancap di lapangan. Ia memandangi sisanya."""
    alam(m, T, belah=.44 + .01 * (T - 42), kado_=1)
    s = ease(42.6, 43.0, T)
    k = ease(43.7, 44.0, T)
    raja(m, T, RJ + G, 0, SR, kanan=lerp(V(14, -8, -71), V(4, 9, -78), s), kiri=V(54, 2, -78), bilah=lerp(V(.92, .06, .30), V(-.14, 1, .10), s), utuh=PTG, puntir=.12, lean=.10, tunduk=.10, marah=.5 * k, sedih=.7 * s * (1 - k), mata=1.3 - .25 * k, buka=.32 * s * (1 - k), lirik=(-.9 * (1 - k), .15 - .7 * k), toleh=-.25 * (1 - k) + .05 * k)
    t = T - 42.2                                                               # ujung pedang jatuh ke dasar ngarai
    if t < 1.2:
        m_ = Mesh()
        tg = .5 * (1 + PTG)
        pedang(m_, V(0, -(.8 + (LP_ - .8) * tg), 0), V(0, 1, 0), V(1, 0, 0), LP_, PTG, 1.0, gagang=False)
        tempel(m, m_, V(45 - 4 * t, 46 - 20 * t - 70 * t * t, -62), roll(2.2 + 3.6 * t) @ tilt(.5), SR)
    debu(m, V(41, -4, -60), T - TJT, 14, 14, 1.3, .5)
    e = ease(43.45, 43.62, T)
    for d, n, o in ((-1, "aku", AK), (1, "juno", JN)):
        h = .55 * denyut(TJT, TJT + .32, T)
        q = lerp(o, V(27.9 + .72 * d, 0, -20.9), ease(43.25, 43.5, T)) + V(0, h, 0)
        yw = lerp(pi, pi + .9 * d, e)
        anak(m, T, n, q, yw, ka=V(-.5, 1.6 + .3 * h, .4), ki=V(.5, 1.6 + .3 * h, .4), jari=("batu", "batu"), id="y" + n, bank=-.10 * d * denyut(43.5, 43.85, T), rasa=dict(mata=1.2 - .3 * e, senyum=.8 * e))


def paham(m, T):
    """Lalu ia mengerti: butuh dua orang."""
    alam(m, T, belah=.46, kado_=0)
    lx = kw(T, (44.5, 0), (44.75, -.9), (45.0, -.9), (45.2, .9), (45.5, .9), (45.75, 0), (48, 0))
    g = ease(45.45, 45.9, T)
    b = bicara(T) if T > 46.05 else 0
    j = ease(46.15, 46.4, T)
    hd = V(*kw(T, (44.5, 12, 0, -76), (45.9, 12, 0, -76), (46.35, 13.0, 9, -72), (48, 13.0, 9, -72)))
    raja(m, T, RJ + G, 0, SR, kanan=hd, kiri=V(54, 0, -78), jari_ka=tuple(lerp(np.array(SUIT["batu"], float), np.array(SUIT["gunting"], float), j)), R_ka=arah_tangan(V(.05, 1, .1), V(0, 0, 1)), lean=.14, tunduk=.10 - .06 * g, toleh=.14 * lx, miring=.10 * g, marah=.35 + .5 * g, mata=1.0 - .25 * g, senyum=1.0 * g, buka=.85 * b, lirik=(lx, -.35))


TAM, TLJ, TJB = 48.06, 48.62, 50.34                                                        # Juno dijepit, dilempar
PJ = JN + V(0, 0, 0)


def _tangan_ambil(T):
    return V(*kw(T, (47.6, 46, 40, -44), (47.86, 34, 26, -30), (TAM, JN[0] + 3.5, 16.0, JN[2] - 8.0), (48.22, JN[0] + 5, 23, JN[2] - 14), (48.42, 32, 44, -50), (TLJ, 54, 36, -78), (48.85, 66, 14, -84), (50, 58, -8, -80), (52, 56, -10, -78)))


def _arah_ambil(T):
    return unit(V(*kw(T, (47.6, -.3, -1, .4), (TAM, -.22, -1, .52), (48.22, -.25, -1, .5), (48.42, -.1, .9, .5), (TLJ, .55, .35, -.7), (48.85, .4, -.6, -.7), (52, .1, -.9, .3))))


ALJ = V(56, 44, -82)
PG = V(-3.0, 0.9, 2.4)                                                         # Juno di sisi atas kepalan raja: badannya keluar dari genggaman


def _juno_terbang(T):
    a = ALJ
    b = LD + V(-1, -1.0, 3.5)
    u = min(1, max(0, (T - TLJ) / (TJB - TLJ)))
    return lerp(a, b, u) + V(0, 34 * sin(pi * u) * (1 - .25 * u), 0), u


OFT = V(-6.6, 2.6, 8.4)


def _lihat(T):
    """Kamera terbang di belakang Juno, lalu tertinggal saat ia menabrak dinding seberang."""
    p = _juno_terbang(T)[0]
    k, q = ease(49.5, 50.2, T), ease(50.15, 50.5, T)
    return tuple(lerp(p + OFT, LD + V(-9.0, 6.0, 21.0), k)), tuple(lerp(p + V(.6, 1.9 - .9 * k, 0), LD + V(-.5, .6, 3.0), q)), lerp(54, 47, k), lerp(-9, 0, k)


def terbang(m, T):
    """Juno melayang menyeberangi ngarai."""
    alam(m, T, belah=.46)
    p, u = _juno_terbang(T)
    if u < 1:
        d = T - TLJ
        anak(m, T, "juno", p, mentah=True, yaw=ke(p, p + OFT) + .9 * sin(4.2 * d), ka=V(-.95, 2.6 + .3 * sin(19 * T), .3), ki=V(.95, 2.5 + .3 * cos(17 * T), .2), jari=("kertas", "kertas"), id="jb", bank=.95 * sin(5.2 * d + .6), lean=-.35 + .25 * sin(4 * d), skala=1.35, feet=[(p + V(.7 * e, .5 + .5 * sin(15 * T + 1.6 * e), .9 + .4 * cos(15 * T + e)), None) for e in (-1, 1)], rasa=dict(mata=1.4, buka=.85, alis=.8, senyum=-.4))
    t = T - TJB
    if t > 0:
        for j in range(3):
            debu(m, LD + V(-2.5 + 2.5 * j, .3, 3.6), t - .05 * j, 4.2, 12, 1.0, .5)
        serpih(m, LD + V(0, 0, 3.6), t, 18, 9, 3, .8, GENTENG)


def buang(m, T):
    """Ia melempar Juno ke seberang ngarai."""
    alam(m, T, belah=.46, kado_=1)
    h = _tangan_ambil(T)
    ar = _arah_ambil(T)
    lt = raja(m, T, RJ, kw(T, (47.6, 0), (48.4, 0), (48.9, .35), (52, .30)), SR, kanan=V(4, 4, -52), kiri=h, R_ki=arah_tangan(ar, V(-.8, .1, -.4)), jari_ki=(.45, .45, .45, .45, .45) if TAM < T < TLJ else (.85, .85, .85, .85, .9), lean=.30 * (1 - ease(48.3, 48.8, T)), marah=.9, senyum=.6, buka=.5 * denyut(48.3, 49.2, T), lirik=(.6, -.3), tunduk=.15, puntir=kw(T, (47.6, .25), (TAM, .45), (48.45, -.35), (48.85, .35), (52, .2)))
    if T < TLJ:
        q = JN if T < TAM else lerp(JN, lt["kiri"] + PG, ease(TAM, TAM + .07, T))
        gt = T >= TAM
        if T < TAM:
            q = JN
        s = 1.0
        anak(m, T, "juno", q, mentah=True, yaw=pi - .8 * ease(47.8, 48.0, T) * (1 - gt), ka=V(-.7, 2.6, .3) if gt else V(-.5, 2.0, .6), ki=V(.7, 2.6, .3) if gt else V(.5, 2.0, .6), jari=("kertas", "kertas"), id="ja", bank=.5 * sin(16 * T) * gt, feet=[(q + V(.35 * d, .25 + .3 * sin(18 * T + d), .2 * d), None) for d in (-1, 1)] if gt else [(JN + V(-.2 * d, 0, 0), 0, rot(pi)) for d in (-1, 1)], rasa=dict(mata=1.4, buka=.8, senyum=-.5, alis=.8))
    else:
        p, u = _juno_terbang(T)
        anak(m, T, "juno", p, .6 + 3 * (T - TLJ), mentah=True, ka=V(-.95, 2.5, .2), ki=V(.95, 2.3, -.2), jari=("kertas", "kertas"), id="jb", bank=.9 * sin(5 * (T - TLJ)), lean=.4, skala=1.35, feet=[(p + V(.6 * d, .3 + .5 * sin(15 * T + d), .5), None) for d in (-1, 1)], rasa=dict(mata=1.4, buka=.8))
    s = kw(T, (48.2, 0), (48.6, .3), (49.7, 4.2), (50.0, 4.5), (52, 4.6))
    o = V(26.2, 0, -21.5 - s)
    f = s / .9
    r = ease(48.1, 48.35, T)
    A = pi - .55 * r
    kk = steps(f, lambda j, d: V(26.2 - .18 * d, 0, -21.5 - (j + .5) * .9), contact=.7) if .02 < s < 4.4 else [(o + V(.2 * d, 0, .1 * d), None) for d in (1, -1)]
    anak(m, T, "aku", o, A, ka=V(-.45, lerp(1.6, 2.35, r), lerp(.4, 1.0, r)), ki=V(.45, lerp(1.6, 2.2, r), lerp(.4, 1.0, r)), jari=("kertas", "kertas"), id="ab", lean=.18 * r, feet=kk, rasa=dict(mata=1.4, buka=.9, sedih=.6))


# ############################################################ 7. sendirian
TKR = 53.10


def kerikil(m, T):
    """Aku melempar batu, sendirian. Satu kerikil kecil."""
    alam(m, T, belah=.46, kado_=1, bulan_=False)
    o = S0
    y = kocok(T, 51.42, naik=.7)
    lt = ease(51.6, 52.0, T) * (1 - ease(53.05, 53.2, T))
    tn = ease(53.35, 53.7, T)
    hn = exp(-9 * max(0, T - TKR)) * sin(30 * max(0, T - TKR)) if T > TKR else 0
    anak(m, T, "aku", o, pi - .15 + 0, ka=V(-.42, lerp(2.35 + y, 1.55, tn), .85 - .3 * tn), ki=V(.5, 1.45, .25), jari=("batu", "kertas" if tn > .3 else "batu"), arah=(V(.1, 1, -.35), None), telapak=(V(0, 0, -1), None), id="ak", nod=-.50 * lt + .22 * tn + .10 * hn, lean=.06 * (1 - tn), rasa=dict(marah=.8 * (1 - ease(51.7, 52.1, T)), mata=1.05 + .15 * lt - .15 * tn, sedih=.9 * ease(51.9, 52.4, T), senyum=-.35 - .25 * tn, alis=.3, buka=.3 * denyut(51.3, 51.6, T), lirik=(0, .9 * lt - .9 * tn)))
    t = T - TKR
    a = o + V(0, 3.62, -.12)
    if t < 0:
        q = a + V(0, 4.9 * ((t / .55) ** 2) * 1.6, 0) if t > -.75 else None
    else:
        q = a + V(.55, 0, -1.1) * min(t, .95) + V(0, 2.2 * t - 12.7 * t * t, 0)
        if q[1] < .10:
            t2 = t - .62
            q[1] = .10 + .55 * abs(sin(8 * t2)) * exp(-5 * t2)
    if q is not None:
        batu(m, q, .14, rot(6 * T), 0, 1, .028)
    if 0 < t < .2:
        kilau(m, a + V(0, .1, -.3), .35 * (1 - t / .2), m.eye, .3)


def tinju(m, T):
    """Tinjunya terangkat di atas kota."""
    alam(m, T, belah=.46, kado_=1)
    h = V(*kw(T, (54.0, 8, 14, -52), (54.35, 6, 10, -56), (54.95, 14, 62, -62), (55.2, 15, 60, -58), (56, 15, 61, -56)))
    raja(m, T, RJ, 0, SR, kanan=h, kiri=V(56, 8, -46), R_ka=arah_tangan(V(.1, 1, .2), V(0, .1, 1)), lean=kw(T, (54, .1), (54.9, -.08), (56, .02)), puntir=-.25, marah=1.0, buka=.75 * denyut(54.2, 55.6, T), senyum=.3, mata=.95, lirik=(0, -.8))
    for x, n, g in ((-2.6, "koki", 0), (4.6, "wali", 1)):
        o = V(27.4 + .72 * x, 0, -5.0 + .6 * g)
        gg = .03 * sin(41 * T + g)
        gk = figuran(m, T, n, o, pi + .15 * x, [(-.42 + gg, 2.75, .45), (.42 + gg, 2.75, .45)], id="ti" + n, lean=-.10, bob=-.10, nod=-.35, rasa=dict(mata=1.4))
        if n == "koki":
            for d in (-1, 1):
                tangan_suit(m, gk[(d + 1) // 2] - V(0, .05, 0), arah_tangan(V(0, 1, 0)), TANGAN, "kertas", KULIT_["koki"], d)
    anak(m, T, "aku", S0, pi, id="at", lean=-.08, nod=-.5, rasa=dict(mata=1.3))


# ############################################################ 8. Juno menghitung
def juno_tebing(m, T, y=0.0, jari="batu", rasa=None, id="jt", ka=None):
    """Juno berdiri di tonjolan batu, menghadap ke seberang (ke kota)."""
    o = LD + V(0, .02, .6)
    anak(m, T, "juno", o, 0.0, ka=V(-.60, 2.95 + y, .45) if ka is None else ka, ki=V(.5, 1.5, .3), jari=(jari, "batu"), arah=(V(-.05, 1, .1), None), telapak=(V(0, 0, 1), None), id=id, rasa=rasa or dict(marah=.7, senyum=.35, mata=1.0))


HIT = (60.52, 61.46, 62.38)


def tebing(m, T):
    """Jauh di seberang, tangan Juno terangkat."""
    alam(m, T, belah=.46, kado_=1)
    raja(m, T, RJ, 0, SR, kanan=V(15, 61, -56), kiri=V(38, -44, -94), R_ka=arah_tangan(V(.1, 1, .2), V(0, .1, 1)), puntir=-.25, marah=1.0, mata=.95)
    n = ease(57.45, 58.05, T)                                                  # memanjat naik dari balik tepi
    c = LD + V(0, 0, 1.75)
    if n < .999:
        tj = lerp(-3.1, 0.0, n)
        o = LD + V(0, tj, lerp(2.35, .6, ease(.55, 1.0, n)))
        g = [c + V(-.45, .10, .18), c + V(.45, .10, .18)]
        lp = ease(.62, .97, n)                                                 # tangannya lepas dari tepi saat badannya sudah naik
        naik = .6 * (1 - ease(57.2, 57.35, T))
        anak(m, T, "juno", o, pi, ka=lerp(g[1] + V(0, -3.7 * naik, naik), o + V(.55, 1.5, -.15), lp), ki=lerp(g[0], o + V(-.55, 1.5, -.15), lp), dunia=True, jari=((.45, .45, .45, .45, .7),) * 2, arah=(lerp(V(0, .5, -1), V(0, -1, -.2), lp),) * 2, telapak=(lerp(V(0, -1, -.3), V(0, 0, -1), lp),) * 2, id="jt0", lean=.15 * n, feet=[(o + V(-.2 * d, .1 + .12 * sin(9 * n + 1.6 * d), .1), None) for d in (-1, 1)], rasa=dict(marah=.6))
    else:
        s = ease(58.05, 58.30, T)
        a = ease(58.32, 58.62, T)
        y = kocok(T, 59.55, naik=.5)
        r = dict(marah=.75, senyum=.2 + .5 * a, mata=1.0, lirik=(-.1, .1))
        o = LD + V(0, .02, .6)
        anak(m, T, "juno", o, lerp(pi, 0.0, s), ka=lerp(V(-.5, 1.5, .3), V(-.60, 2.95 + y, .45), a), ki=V(.5, 1.5, .3), jari=("batu", "batu"), arah=(lerp(V(-.2, -1, .2), V(-.05, 1, .1), a), None), telapak=(V(0, 0, 1), None), id="jt1", rasa=r)
        if a > .9:
            sinar_tangan(m, o + V(-.42, 3.3 + y, .7), .75, T)
    for j in range(6):
        t = (T * .9 + .17 * j) % 1
        batu(m, c + V(-1.5 + .6 * j, -.4 - 7 * t * t, .5), .10, rot(5 * T), 0, j % 4, .02)


def hitung_a(m, T):
    """Batu..."""
    alam(m, T, belah=.46, kado_=1)
    juno_tebing(m, T, kocok(T, HIT[0], naik=.6), rasa=dict(marah=.85, senyum=.3, mata=1.05))
    sinar_tangan(m, LD + V(-.42, 3.3, 1.3), .8, T)


def hitung_b(m, T):
    """Kertas..."""
    alam(m, T, belah=.46, kado_=1, bulan_=False)
    o = S0
    n = ease(61.15, 61.3, T)
    anak(m, T, "aku", o, pi, ka=V(-.60, 2.95 + kocok(T, HIT[1], naik=.6), .45), ki=V(.5, 1.5, .3), jari=("batu", "batu"), arah=(V(.05, 1, -.1), None), telapak=(V(0, 0, -1), None), id="hb", rasa=dict(marah=.85, senyum=.3, mata=1.05, lirik=(0, .1)))
    sinar_tangan(m, o + V(.42, 3.3, -.7), .8, T)
    melayang(m, T, o, 3.5, 24, 1.0)


def hitung_c(m, T):
    """Gunting... dua tangan segaris menyeberangi ngarai."""
    alam(m, T, belah=.46, kado_=0, bulan_=False)
    y = kocok(T, HIT[2], naik=.6)
    h = V(*kw(T, (62.0, 15, 61, -56), (62.6, 15, 64, -58), (63.5, 16, 58, -54)))
    raja(m, T, RJ, 0, SR, kanan=h, kiri=V(56, -20, -66), R_ka=arah_tangan(V(.1, 1, .2), V(0, .1, 1)), puntir=-.25, marah=1.0, lean=.05)
    anak(m, T, "aku", S0, ke(S0, LD), ka=V(-.60, 2.95 + y, .45), ki=V(.5, 1.5, .3), jari=("batu", "batu"), arah=(V(.05, 1, -.1), None), id="hc", rasa=dict(marah=.8))
    juno_tebing(m, T, y, id="jc", ka=V(-.62, 3.55 + y, .20))
    o = LD + V(0, .02, .6)
    sinar_tangan(m, o + V(-.42, 3.3 + y, .7), .8, T)
    c = S0 + V(.3, 3.4, -.3)
    kilau(m, c, 2.4 + .6 * sin(12 * T), m.eye, .5 * T)                         # kilau tanganku di seberang
    melayang(m, T, o, 3.0, 22, 1.6)


def papan(m, T):
    """Sepuluh tahun, tidak pernah seri."""
    suasana(m, T, 2)
    B = DP + V(0, 3.05, -3.62)
    kotak(m, B, (5.3, 5.2, .16), CAT, COKELAT, garis=.05)
    m.box(B + V(0, 0, .06), (4.9, 4.8, .14), CAT, ARANG)
    for y, a, b in ((1.45, "ME", "412"), (.10, "JUNO", "409"), (-1.45, "TIES", "0")):
        papan_teks(m, B + V(-1.12, y, .16), .78, a)
        papan_teks(m, B + V(1.35, y, .16), .78, b)
    q = np.random.default_rng(6).random((3, 26))
    for i, (y, n) in enumerate(((.80, 5), (-.55, 5))):                         # turus
        for g in range(n):
            x0 = -2.1 + .92 * g
            for j in range(4):
                m.rod(B + V(x0 + .14 * j, y - .16, .17), B + V(x0 + .14 * j + .02, y + .14, .17), .022, CAT, KERTAS, 5)
            m.rod(B + V(x0 - .07, y - .10, .19), B + V(x0 + .50, y + .09, .19), .022, CAT, KERTAS, 5)
    u = ease(65.2, 65.6, T)
    s = np.linspace(0, 2 * pi * u, 33)
    c = B + V(1.35, -1.45, .34)
    if u > .02:                                                                # lingkaran kapur di angka nol
        for x, y in zip(s, s[1:]):
            m.rod(c + V(.95 * sin(x), .68 * cos(x), 0), c + V(.95 * sin(y), .68 * cos(y), 0), .045, CAT, KUNING, 6)
    g = .5 + .5 * sin(3 * T)
    for x in (-3.6, 3.6):
        tumpuk(m, DP + V(x, 0, -3.0), 17, 3)
    serp = np.random.default_rng(2).random((3, 20))
    for j in range(20):                                                        # debu jatuh karena kota bergetar
        t = (serp[0, j] + .5 * T) % 1
        batu(m, DP + V(-3 + 6 * serp[1, j], 6 - 6 * t, -2.6 + serp[2, j]), .035, rot(T), 0, 1, .012)


def sampai_a(m, T):
    """Sampai sekarang: tanganku."""
    alam(m, T, belah=.46, kado_=1, bulan_=False)
    o = S0
    p = ease(66.2, 67.1, T)
    anak(m, T, "aku", o, pi, ka=V(-.30, 2.10, 1.05), ki=V(.5, 1.5, .3), jari=("batu", "batu"), arah=(V(.02, 1, -.25), None), telapak=(V(0, 0, -1), None), id="sa", rasa=dict(marah=.55, mata=1.05 + .15 * p, senyum=.1, lirik=(0, 0)))
    sinar_tangan(m, o + V(.30, 2.3, -1.5), .9, T)
    melayang(m, T, o + V(0, 0, 1.4), 3.5, 30, 1.2 + .5 * p)


def sampai_b(m, T):
    """Dan tangan Juno."""
    alam(m, T, belah=.46, kado_=1)
    o = LD + V(0, .02, .6)
    anak(m, T, "juno", o, 0.0, ka=V(-.30, 2.10, 1.05), ki=V(.5, 1.5, .3), jari=("batu", "batu"), arah=(V(-.02, 1, .25), None), telapak=(V(0, 0, 1), None), id="sb", rasa=dict(marah=.55, mata=1.2, senyum=.1 + .5 * ease(67.6, 67.9, T)))
    sinar_tangan(m, o + V(-.30, 2.3, 1.5), .9, T)
    melayang(m, T, o + V(0, 0, -1.2), 3.0, 30, 1.6)


# ############################################################ 9. dua batu
LAMBAT.update(dua=((68.0, 1), (70.28, 1), (70.34, .13), (71.10, .13), (71.18, 1.5), (72.4, 1.5)))
THT = 70.40                                                                    # benturan (waktu cerita)


def _dua_meteor(T):
    k = np.clip((T - 68.05) / (THT - 68.05), 0, 1) ** 1.25
    c = RJ + V(0, 91, 4)
    a, b = V(-34, 205, -190), V(106, 205, -190)
    return lerp(a, c + V(-26.0, 1, 0), k), lerp(b, c + V(26.0, 1, -2), k), a, b, c


def dua(m, T):
    """Dua batu: satu dari tiap sisi."""
    alam(m, T, belah=.46 + .04 * ease(68, 70, T), kado_=1, bulan_=False)
    p, q, a, b, c = _dua_meteor(T)
    t = T - THT
    e = ease(0, .10, t)
    n = ease(.12, .9, t) ** 1.7
    lx = kw(T, (68, 0), (68.35, -1), (68.85, -1), (69.10, 1), (69.55, 1), (69.75, 0), (72, 0))
    ty = V(0, 190 * n, -40 * n)
    h = V(*kw(T, (68, 9, 40, -58), (68.35, 6, 16, -60), (69.4, 4, 8, -60), (70.3, 4, 20, -60), (73, 2, 30, -60)))
    k = ease(69.4, 69.8, T)
    raja(m, T, RJ + ty, 5 * n, SR, kanan=h + ty + V(-14, 6, 0) * e, kiri=V(lerp(54, 58, k), 6 + 15 * k, -56) + ty + V(8, 6, 0) * e, jari_ka=tuple(lerp(np.array(SUIT["batu"], float), np.array(SUIT["kertas"], float), k)), jari_ki="kertas", R_ka=arah_tangan(V(-.1, 1, .2), V(0, .1, 1)), R_ki=arah_tangan(V(.1, 1, .2), V(0, .1, 1)), marah=.8 * (1 - k), sedih=.9 * k, mata=1.0 + .35 * ease(68.3, 68.5, T), buka=.2 + .7 * k, senyum=-.5 * k, lirik=(lx, .5), toleh=.45 * lx, tunduk=-.15 + .1 * e, bob=-.3 * denyut(0, .2, t))
    if t < 0:
        meteor(m, T, p, 17, c + V(-26, 1, 0) - a, 1, 1)
        meteor(m, T + 3, q, 17, c + V(26, 1, -2) - b, 1, 2)
    else:
        rn = np.random.default_rng(12).random((7, 46))
        for i in range(46):                                                    # kedua batu pecah
            s_ = -1 if i % 2 else 1
            v = V(s_ * (20 + 60 * rn[0, i]), 50 * rn[1, i] - 12, 60 * (rn[2, i] - .35))
            batu(m, c + V(s_ * (17 + 8 * rn[3, i]), 16 * (rn[4, i] - .5), 10 * (rn[5, i] - .2)) + v * t - V(0, 30 * t * t, 0), 3.0 + 6 * rn[6, i], rot(3 * t + i) @ tilt(2 * t + i), max(0, 1 - 1.0 * t), i % 5, .08)
    for x, o in (("aku", S0),):
        anak(m, T, x, o, pi, ka=V(-.60, 2.95, .45), ki=V(.5, 1.5, .3), jari=("batu", "batu"), arah=(V(.05, 1, -.1), None), telapak=(V(0, 0, -1), None), id="du" + x, lean=-.06, rasa=dict(mata=1.2))
    juno_tebing(m, T, id="dj")


@di_efek
def e_dua(T, eye):
    c = RJ + V(0, 91, 14)
    t = T - THT
    d = X.pukulan(c, t, 46, X.API_, None, 100, benih=3, kilat=.32, laju=3) + X.cincin_suar(c, t - .01, 100, X.API_, .8, .05) + X.cincin_suar(c, t - .06, 130, X.EMAS_, .9, .035)
    return d + X.ledakan_(c + V(-24, -8, 4), t, 9, T, True, 2, False, .10) + X.ledakan_(c + V(24, -8, 4), t, 9, T, True, 5, False, .10)


# ############################################################ 10. separuh bulan yang hilang
BL = V(0, 420, 0)
TSB = 73.38


def raja_di_bulan(m, T, c, r, R=eye3, t=1.0, **a):
    """Raja Iblis meringkuk mengisi belahan bulan yang hilang."""
    s = r * .160
    o = c + R @ (r * V(.44, -.90, .16))
    P = lambda x, y, z: o + s * (R @ V(x, y, z))
    return raksasa(m, T, o, float(np.arctan2(R[0, 2], R[2, 2])), s, kanan=P(.95, 3.7 + .08 * sin(2 * T), 2.5), kiri=P(-.95, 4.2 + .08 * sin(2 * T), 2.7), jari_ka="batu", jari_ki="batu", kaki=[(-1.5, .55, 2.6), (1.5, .55, 2.6)], bob=-2.55, **a)


def ke_bulan(m, T):
    """Ia terpental sampai menjadi separuh bulan."""
    suasana(m, T, 3)
    r = 60.0
    t = T - TSB
    g = 2.4 * exp(-4 * max(0, t)) * sin(24 * max(0, t)) if t > 0 else 0
    c = BL + V(g, 0, 0)
    bulan(m, c, r, eye3, 1)
    if t < 0:
        u = ease(72.0, TSB, T) * .45 + .55 * (T - 72.0) / (TSB - 72.0)
        p = lerp(BL + V(-30, -165, 60), BL + V(r * .46, -r * .30, r * .16), u)
        a = 11.5 * (1 - u)
        R = roll(a)
        m_ = Mesh()
        s = r * .160
        raksasa(m_, T, V(0, -6.5 * s, 0), 0, s, kanan=(-3.6, 6 + sin(14 * T), 1.0), kiri=(3.6, 6 - sin(14 * T), 1.0), dunia=False, jari_ka="kertas", jari_ki="kertas", kaki=[(-1.8, 1.0 + .4 * sin(13 * T), 1.4), (1.8, 1.0 - .4 * sin(13 * T), 1.4)], bob=-.8, mata=1.35, buka=.9, sedih=.8, marah=0, senyum=-.4)
        tempel(m, m_, p, R)
    else:
        k = ease(73.62, 73.95, T)
        raja_di_bulan(m, T, c, r, mata=lerp(1.3, .62, k), marah=.95 * k, sedih=.6 * (1 - k), buka=.35 * (1 - k), senyum=-.75 * k, lirik=(kw(T, (73.9, 0), (74.15, -.9), (74.5, -.9), (74.7, 0), (76, 0)), -.1), tunduk=.04, toleh=-.10 * k)
        if t < 1.0:
            q = np.random.default_rng(14).random((5, 26))
            for i in range(26):
                v = V(70 * (q[0, i] - .25), 90 * (q[1, i] - .5), 30 + 40 * q[2, i])
                batu(m, c + r * V(.25 + .5 * q[3, i], 1.5 * (q[1, i] - .5), .5) + v * t, 1.0 + 2.6 * q[4, i], rot(4 * t + i), 0, i % 5, .06)


@di_efek
def e_ke_bulan(T, eye):
    c = BL + V(30, -6, 46)
    return X.pukulan(c, T - TSB, 36, X.EMAS_, None, 60, benih=4, kilat=.55, laju=3) + X.cincin_suar(c, T - TSB, 62, X.EMAS_, .6, .05)


# ############################################################ 11. satu piring kotor
def satu_piring(m, T):
    """Kenapa kami bermain? Satu piring kotor."""
    suasana(m, T, 0)
    kotak(m, DP + V(0, .75, 1.6), (4.6, 1.5, 1.7), CAT, MERAH, garis=.05)
    kotak(m, DP + V(0, 1.56, 1.6), (5.0, .14, 2.0), CAT, KERTAS, garis=.04)
    for x in (-1.9, 0, 1.9):
        bangku_putar(m, DP + V(x, 0, 3.6))
    wastafel(m, DP + V(0, 0, -2.6), .9, T)
    tumpuk(m, DP + V(-4.2, 0, -2.0), 24, 2)
    tumpuk(m, DP + V(4.2, 0, -2.0), 22, 5)
    c = DP + V(0, 1.95, 1.75)
    piring(m, c, tilt(.85) @ rot(.4), .78, 1.0)
    if 76.4 < T < 78.0:
        kilau(m, c + V(.45, .45, .45), .32 * denyut(76.45, 76.9, T), m.eye, .4)
        for j in range(3):                                                     # lalat
            a = 5 * T + 2.1 * j
            q = c + V(.75 * cos(a), .85 + .18 * sin(2.3 * a), .3 + .4 * sin(a))
            m.ball(q, .045, HITAM, n=8, m=6)
            for d in (-1, 1):
                m.ball(q + V(.05 * d, .045, 0), V(.045, .012, .03), CAT, KERTAS, roll(.6 * d * sin(60 * T)), 8, 6)
    s = ease(77.75, 78.0, T)
    l = kw(T, (74.8, 1), (75.6, 1), (75.8, 0), (76.9, 0), (77.2, 1), (79.5, 1))
    for d, n in ((-1, "aku"), (1, "juno")):
        o = DP + V(1.42 * d, 0, .15)
        y = kocok(T, 78.25, 78.70, naik=.45)
        ka, ki = V(-.45, 1.72, .85), V(.45, 1.72, .85)
        if d < 0:
            ki = lerp(ki, V(.55, 2.55 + y, .85), s)
        else:
            ka = lerp(ka, V(-.55, 2.55 + y, .85), s)
        anak(m, T, n, o, -.30 * d, ka=ka, ki=ki, jari=("batu", "batu"), arah=(None if d < 0 else lerp(V(0, 0, 1), V(-.2, 1, .1), s), lerp(V(0, 0, 1), V(.2, 1, .1), s) if d < 0 else None), telapak=(V(0, .2, 1),) * 2, id="sp" + n, turn=-.35 * d * l, nod=.22 * (1 - l), rasa=dict(marah=.75 * l, mata=.72 + .3 * (1 - l), senyum=-.35, lirik=(-.8 * d * l, -.8 * (1 - l))))


# ############################################################ 12. penutup
def bulan_raja(m, T):
    bulan(m, MB, 100, eye3, 1)
    raja_di_bulan(m, T, MB, 100.0, mata=.62, marah=.9, senyum=-.7, lirik=(0, -.9), toleh=-.1, tunduk=.14)


def tiada(m, T):
    """Kali ini tidak ada yang kalah, jadi piringnya tetap kotor."""
    suasana(m, T, 1)
    bulan_raja(m, T)
    a = kw(T, (79, 0), (79.9, 0), (80.2, 1), (82, 1))
    A_, J_ = V(28.84, 0, -20.0), V(31.16, 0, -20.0)
    tong_piring(m, V(30.0, 0, -20.6))
    for d, n, o in ((-1, "aku", A_), (1, "juno", J_)):
        an = .10 * sin(3.2 * T + d)
        anak(m, T, n, o, -.35 * d, ka=V(-.48, 1.42 + .7 * (d < 0) * 0, .35), ki=V(.48, 1.42, .35), jari=("batu", "batu"), id="tn" + n, turn=-.42 * d, nod=.20 * (1 - a), rasa=dict(senyum=.35 + .2 * a, mata=1.0, alis=.5 * a, lirik=(-.7 * d, -.7 * (1 - a) + .1 * a)))
    if T < 79.9:
        c = V(30, 1.5, -20.1)
        kilau(m, c + V(.4, .4, .5), .25 * denyut(79.1, 79.5, T), m.eye, .4)


def lagi(m, T):
    """Juno menatapku. Best of three?"""
    suasana(m, T, 1)
    bulan_raja(m, T)
    s = ease(82.55, 82.92, T)
    n = ease(82.98, 83.25, T)
    A_, J_ = V(28.84, 0, -20.0), V(31.16, 0, -20.0)
    b = bicara(T) if T > 82.85 else 0
    g1, g2 = V(29.885, 2.56, -19.45), V(30.115, 2.56, -19.45)
    g2 = lerp(J_ + V(-.55, 1.45, .55), g2 + V(0, .10 * denyut(82.7, 83.0, T), 0), s)
    g1 = lerp(A_ + V(.55, 1.45, .55), g1, n)
    al = ease(81.65, 81.95, T)
    anak(m, T, "aku", A_, TIMUR - .62, ka=g1, ki=A_ + V(-.30, 1.45, .55), jari=("batu", "batu"), arah=(lerp(V(.3, -.6, .5), V(.55, 1.0, .15), n), None), telapak=(V(.25, .1, 1), None), dunia=True, id="lga", lean=.05, rasa=dict(senyum=.2 + .5 * n, mata=1.0 + .2 * al * (1 - n), alis=.6 * al, marah=.45 * n, lirik=(.4, .1)))
    anak(m, T, "juno", J_, BARAT + .62, ka=J_ + V(.30, 1.45, .55), ki=g2, jari=("batu", "batu"), arah=(None, lerp(V(-.3, -.6, .5), V(-.55, 1.0, .15), s)), telapak=(None, V(-.25, .1, 1)), dunia=True, id="lgj", lean=.05, turn=.0, rasa=dict(senyum=.35 + .4 * al, buka=.9 * b, alis=.5 * al, marah=.30 * s, mata=1.0, lirik=(-.4, .1)))
    tong_piring(m, V(30.0, 0, -21.3))
    if s > .9:
        sinar_tangan(m, g2 + V(-.12, .22, .3), .62 * ease(82.9, 83.1, T), T + 1)
    if n > .5:
        sinar_tangan(m, g1 + V(.12, .22, .3), .62 * ease(83.1, 83.3, T), T)
    if T > 83.0:
        melayang(m, T, V(30, .1, -20), 4.2, 30, .55 * ease(83.0, 83.45, T))


# ############################################################ kamera
def guncang(kunci, *kena, kuat=.25):
    """Getaran kamera sesudah benturan."""
    h = []
    for t, e, q, f, *b in kunci:
        h.append((t, e, q, f, *b))
    return h


T0 = V(30.0, 0, -20.0)
SHOTS = [
    # 1 pembuka: masuk ke tangan sampai "scissors", lalu mundur kencang memperlihatkan bulan
    bidik("kait", di(T0, (0, (-.25, 1.75, 6.7), (0, 3.15, 0), 50, -2), (.7, (-.75, 1.65, 6.4), (0, 3.05, 0), 49, -1), (1.5, (-.75, 1.8, 5.4), (0, 2.95, .3), 47, 1), (1.85, (-.6, 1.8, 5.2), (0, 2.95, .3), 47, 1), (2.4, (.5, 1.05, 9.4), (0, 4.6, -3), 53, 3), (3.0, (.75, 1.0, 10.1), (.1, 5.2, -5), 53, 2), (TBM, (.6, 1.0, 9.9), (.1, 5.2, -5), 53, 1), (TBM + .14, (.55, 1.15, 10.4), (.1, 5.5, -5), 54, -1), (4.75, (-1.1, 1.3, 8.4), (.1, 5.2, -5), 52, -2)), "senja", tuple(T0), 26, .15),
    # 2 dapur: geser melewati tumpukan piring, sisi kanan, lalu suit
    bidik("cuci", di(DP, (4.75, (-5.4, 2.1, 3.9), (-.6, 2.35, .3), 50, -3), (5.7, (-3.7, 2.5, 5.6), (-.2, 2.4, .3), 49, -1), (6.62, (-1.9, 2.8, 6.9), (0, 2.45, .3), 48, 1)), "siang", tuple(DP + V(0, 0, 60)), 20, .22),
    bidik("cuci2", di(DP, (6.6, (4.0, 2.0, 5.8), (.35, 2.55, .1), 47, 3), (7.5, (2.9, 2.2, 5.8), (.25, 2.55, .1), 47, 1), (8.42, (1.6, 2.3, 6.1), (.1, 2.6, .2), 47, -1)), "siang", tuple(DP + V(0, 0, 60)), 20, .24),
    bidik("cuci3", di(DP, (8.4, (.9, 1.5, 6.8), (0, 2.6, .4), 48, -2), (9.0, (.25, 2.0, 5.6), (0, 2.8, .6), 47, 0), (9.16, (.2, 2.05, 5.5), (0, 2.85, .6), 47, 0), (9.42, (0, 2.0, 7.3), (0, 2.95, .5), 50, 2), (10.25, (-1.5, 2.5, 7.6), (0, 2.95, .5), 49, -1)), "siang", tuple(DP + V(0, 0, 60)), 20, .13),
    # 3 contoh
    bidik("meteor_", [(10.22, (14.2, 2.3, 23.6), (12.6, 2.5, 17.9), 48, 3), (10.62, (13.6, 2.1, 24.6), (12.1, 3.0, 17.6), 49, 2), (11.08, (12.4, 1.8, 31.0), (9.6, 5.2, 14.6), 56, -1), (TMB, (12.1, 1.9, 31.4), (9.8, 3.2, 15.0), 55, 0), (TMB + .13, (12.3, 2.6, 32.5), (9.8, 3.4, 15.0), 56, -3), (11.95, (11.2, 2.4, 31.2), (9.8, 3.1, 15.2), 54, -1)], "siang_", (10, 0, 16), 24, .11),
    bidik("lipat", di(LP, (11.92, (1.6, 1.5, 27.6), (.5, 4.2, 8), 57, 4), (12.6, (.7, 3.2, 29.8), (.7, 5.0, 2), 56, 1), (13.3, (.2, 9.6, 33.6), (.8, 4.4, 0), 55, -2), (13.75, (-.4, 12.4, 34.6), (.8, 3.4, 0), 54, -3)), "siang", tuple(LP), 30, .20),
    bidik("bukit", di(BK, (13.7, (1.6, 2.0, 49.0), (-.2, 9.0, 8), 60, 4), (14.4, (.6, 1.8, 48.3), (0, 13.0, 4), 61, 1), (TPT, (-.2, 1.8, 47.8), (0, 11.6, 4), 60, 0), (15.05, (-.3, 2.2, 48.7), (0, 10.6, 5), 61, -2), (15.36, (-.5, 2.4, 48.9), (0, 9.6, 5), 60, -2)), "siang", tuple(BK), 40, .15),
    bidik("bukit2", di(BK, (15.32, (5.0, 30.0, 24.0), (0, 1.0, -4), 58, -5), (15.8, (3.2, 20.0, 37.0), (0, 1.0, 6), 58, -3), (16.3, (1.2, 7.4, 46.4), (-.3, 3.6, 30), 56, 0), (16.72, (.5, 3.9, 47.4), (-.35, 3.3, 34), 54, 1)), "siang", tuple(BK), 40, .18),
    # 4 aturan dan larangan
    bidik("aturan", di(T0, (16.68, (-3.2, 1.6, 6.0), (-1.2, 2.4, 0), 48, -3), (17.15, (-2.7, 1.5, 6.0), (-1.15, 2.4, 0), 48, -2), (17.42, (-2.3, 1.45, 6.2), (-1.0, 2.3, 0), 48, -1), (17.80, (.1, 1.5, 7.0), (.55, 2.5, 0), 49, 2), (17.98, (.5, 1.6, 6.7), (.7, 2.6, 0), 48, 1), (18.48, (1.9, 1.8, 5.8), (.75, 2.7, 0), 47, -1)), "siang", tuple(T0), 22, .14),
    bidik("larang", [(18.44, (36.0, 2.0, -10.6), (31.2, 3.9, -24), 52, -4), (18.86, (35.7, 2.0, -11.0), (31.4, 3.9, -24), 52, -3), (18.96, (35.4, 2.1, -12.6), (31.8, 4.1, -24), 52, 1), (19.22, (35.3, 2.1, -12.8), (31.8, 4.1, -24), 52, 1), (19.32, (35.0, 2.2, -14.3), (32.3, 4.2, -24), 51, -2), (19.55, (34.9, 2.2, -14.5), (32.3, 4.2, -24), 51, -2), (19.65, (34.6, 2.3, -15.9), (32.8, 4.4, -24), 50, 1), (19.76, (34.6, 2.3, -16.0), (32.8, 4.4, -24), 50, 1)], "siang", (30, 0, -18), 24, .07),
    bidik("larang2", [(19.72, (22.0, 1.5, -12.0), (24.0, 2.45, -17.2), 47, 4), (20.38, (23.6, 1.8, -11.6), (24.4, 2.45, -17.2), 47, 1), (20.70, (26.4, 1.9, -11.4), (26.4, 2.45, -17.2), 47, -1), (21.22, (27.9, 2.1, -11.8), (26.8, 2.45, -17.2), 47, -3)], "siang", (26, 0, -17), 18, .16),
    # 5 Raja Iblis datang
    bidik("atap", di(DP, (21.18, (3.0, 1.6, 7.8), (0, 2.7, 1), 52, -4), (21.8, (1.9, 1.2, 7.9), (0, 3.4, 0), 55, -2), (22.35, (1.1, .9, 8.3), (0, 4.6, -1), 59, 0), (TAT, (1.0, .9, 8.4), (0, 4.9, -1), 60, 0), (22.8, (.7, .8, 9.6), (0, 6.5, -3), 63, 3), (23.5, (0, .8, 9.6), (0, 6.9, -4), 62, 1), (24.48, (-1.3, 1.0, 9.2), (0, 6.6, -4), 61, -3)), "badai", tuple(DP), 24, .16),
    bidik("siapa", di(DP, (24.42, (2.6, 2.0, 9.0), (0, 8.4, -14), 57, 5), (24.95, (1.9, 2.1, 8.8), (-.3, 12.8, -14), 58, 2), (25.4, (1.2, 2.3, 8.2), (-.5, 13.6, -14), 57, 0), (26.02, (0, 2.6, 7.2), (-.8, 13.9, -14), 55, -2)), "badai", tuple(DP), 24, .18),
    bidik("siapa2", di(DP, (26.0, (40, 28, 0), (-3, 35, -62), 46, -4), (26.7, (30, 30, 1), (-4, 36, -62), 46, -1), (27.42, (18, 32, 2), (-6, 37, -62), 46, 2)), "badai", tuple(DP + V(0, 0, -50)), 40, .26),
    bidik("buka", di(DP, (27.38, (1.0, 1.9, 7.8), (0, 2.3, .3), 47, 3), (28.0, (.5, 2.0, 6.8), (0, 2.4, .3), 46, 1), (28.64, (.1, 2.1, 5.9), (0, 2.45, .3), 45, 0)), "badai", tuple(DP), 22, .22),
    bidik("buka2", di(DP, (28.6, (-.55, 2.2, 3.9), (.15, 2.4, 1.0), 45, 4), (TKC, (-.45, 2.15, 3.7), (.18, 2.4, 1.0), 44, 1), (29.3, (-.45, 2.1, 3.8), (.18, 2.4, 1.0), 44, 0), (29.66, (-.2, 1.3, 9.0), (0, 2.3, .9), 50, -3), (30.12, (1.2, 1.2, 9.2), (0, 2.3, .9), 51, 2)), "badai", tuple(DP), 22, .12),
    # 6 pertarungan
    bidik("batu_a", [(30.08, (26.9, 1.1, -26.9), (28.0, 2.7, -19.5), 58, -6), (30.55, (28.2, .95, -27.1), (28.0, 3.2, -19.5), 60, 0), (31.02, (29.6, .95, -27.2), (28.0, 4.4, -19), 62, 5)], "badai_", (28, 0, -20), 24, .16),
    bidik("batu_b", [(30.98, (32.4, 2.2, -8.0), (25, 13.4, -60), 58, -5), (TGK, (31.0, 2.3, -9.2), (24.0, 13.4, -60), 57, -1), (TGK + .13, (31.0, 2.7, -8.0), (24.0, 13.8, -60), 58, 2), (31.8, (29.0, 2.5, -9.6), (25.5, 13.8, -60), 57, -1)], "badai", (28, 0, -18), 30, .12),
    bidik("batu_b2", [(31.78, (42.0, 46.0, -22.0), (18, 22, -82), 50, -5), (TLB, (33.0, 60.0, -36.0), (17, 28, -78), 52, -2), (32.8, (26.0, 73.0, -40.0), (17, 44, -74), 55, 3), (33.32, (22.5, 82.0, -36.0), (19, 58, -68), 57, 6)], "badai", (20, 0, -60), 60, .18),
    bidik("lempar", [(33.26, (30.2, 1.2, -13.0), (28.7, 4.0, -22), 60, -5), (33.75, (30.0, 1.2, -9.6), (28.6, 4.5, -20), 60, -2), (34.35, (29.4, 1.2, -2.4), (28.6, 5.0, -16), 61, 1), (34.95, (28.0, 1.3, 2.6), (28.6, 4.8, -12), 60, 3), (35.52, (26.0, 1.6, 5.6), (29.4, 5.4, -10), 60, 5)], "badai", (28, 0, -10), 30, .18),
    bidik("kertas", [(35.48, (37.0, 1.3, -3.0), (32.7, 2.3, 3.6), 51, 5), (TKT, (35.6, .95, -1.0), (33.1, 1.75, 3.5), 52, 1), (TKT + .10, (35.7, 1.2, -1.8), (33.1, 1.8, 3.5), 53, -2), (36.5, (35.5, 1.2, -1.7), (33.1, 1.8, 3.5), 53, -3)], "badai_", (33, 0, 2), 22, .11, (), ((36.1, 36.4),)),
    bidik("kertas2", [(36.48, (29.2, 1.5, 12.4), (34.4, 6.4, -5), 58, -5), (37.2, (30.8, 2.6, 17.2), (35.0, 5.4, -8), 57, -2), (38.08, (34.6, 6.6, 21.6), (35.8, 5.4, -10), 55, 0), (38.72, (37.8, 9.4, 21.8), (36.4, 5.4, -10), 53, 2)], "badai", (34, 0, -6), 30, .20),
    bidik("gunting_", [(38.68, (22.9, 1.2, -24.6), (28.2, 2.85, -21.3), 54, 6), (39.0, (23.0, 1.1, -25.6), (28.0, 2.95, -21.3), 53, 2), (39.32, (23.4, 1.1, -26.6), (27.9, 3.0, -21.4), 52, -2)], "badai_", (28, 0, -20), 24, .16),
    bidik("gunting_2", [(39.3, (26.4, 1.2, -12.6), (28.2, 13.0, -54), 63, -5), (TA_, (27.4, 1.2, -12.2), (28.6, 18.6, -58), 63, -1), (TA_ + .12, (27.5, 1.6, -11.2), (28.6, 18.6, -58), 64, 2), (40.46, (28.8, 1.6, -12.2), (28.2, 16.5, -58), 62, 3)], "badai", (28, 0, -18), 30, .13),
    bidik("gunting_3", [(40.42, (80.0, 30.0, -14.0), (22, 33, -80), 58, -6), (41.2, (70.0, 33.0, -10.0), (27, 38, -76), 60, -3), (41.96, (60.0, 35.0, -10.0), (32, 40, -72), 58, 0), (42.08, (58.5, 36.0, -6.0), (32, 38, -72), 59, 3), (42.36, (54.0, 36.0, -8.0), (32, 33, -72), 54, 4)], "badai", (28, 0, -50), 60, .14),
    bidik("patah", [(42.32, (28.4, 1.4, -10.4), (29.2, 14.0, -60), 60, 5), (TJT, (28.1, 1.5, -11.0), (28.4, 9.0, -56), 59, 1), (43.5, (28.4, 1.7, -12.4), (28.0, 6.4, -40), 56, 0), (44.56, (26.0, 2.1, -13.2), (28.3, 5.4, -36), 53, -4)], "badai", (28, 0, -20), 28, .20),
    bidik("paham", [(44.52, (46.0, 9.0, -26.0), (30.5, 19.5, -96), 48, 5), (45.3, (36.0, 13.0, -34.0), (29.6, 20.5, -96), 47, 1), (46.12, (24.0, 16.0, -42.0), (29.0, 21.0, -96), 46, -2)], "badai", (28, 0, -60), 60, .26),
    bidik("paham2", [(46.08, (0.0, 2.0, -30.0), (19.0, 14.5, -88), 55, -5), (46.9, (5.0, 3.0, -32.0), (19.5, 15.5, -90), 54, -2), (47.82, (12.0, 4.5, -36.0), (20.5, 17.0, -92), 53, 2)], "badai", (20, 0, -70), 60, .24),
    bidik("buang", [(47.78, (22.8, 1.5, -12.6), (28.4, 4.8, -26), 58, 5), (TAM, (23.4, 1.7, -12.2), (29.4, 7.4, -30), 60, 2), (48.36, (25.4, 5.6, -9.6), (32.0, 18.0, -44), 62, -2), (TLJ, (27.0, 9.0, -9.0), (44.0, 25.0, -70), 60, -5), (48.98, (28.6, 12.5, -11.0), (58.0, 30.0, -84), 58, -5)], "badai", (28, 0, -20), 30, .13),
    bidik("terbang", [(float(t), *_lihat(t)) for t in np.arange(48.94, 51.0, .12)], "badai", tuple(LD), 40, .13, ((48.9, 50.4),)),
    # 7 sendirian: mundur meninggalkannya, lalu kerikil di sebelah sepatu
    bidik("kerikil", [(50.94, (29.0, 1.5, -25.4), (27.15, 2.5, -20.4), 48, 3), (52.2, (28.0, 1.8, -27.0), (27.05, 2.5, -20.4), 48, 0), (53.5, (26.4, 2.1, -28.4), (27.0, 2.6, -20.4), 48, -2)], "badai_", (27, 0, -22), 18, .26),
    bidik("kerikil2", [(53.46, (28.9, .62, -23.6), (27.32, .20, -21.0), 34, -5), (53.8, (28.6, .52, -23.4), (27.34, .14, -21.1), 33, -2), (54.12, (28.3, .42, -23.2), (27.36, .10, -21.2), 31, 0)], "badai_", (27, 0, -21), 8, .22, ((53.4, 54.0),), ((53.46, 53.76),)),
    bidik("tinju", [(54.08, (28.8, 2.3, 6.4), (27.8, 5.6, -30), 57, -4), (54.75, (28.4, 2.0, 4.6), (26.6, 13.0, -44), 61, -1), (55.0, (28.3, 1.8, 3.8), (26.2, 16.0, -46), 63, 1), (55.78, (27.9, 1.4, 2.0), (26.0, 17.5, -46), 65, 3)], "badai", (28, 0, -4), 34, .20),
    # 8 Juno di seberang
    bidik("tebing", [(55.74, (74.0, 14.0, -24.0), tuple(LD + V(-2, 6, 0)), 44, 2), (56.35, (78.0, 6.0, -78.0), tuple(LD + V(-1, 1, 0)), 47, 6), (56.9, tuple(LD + V(-7.0, 2.6, 17.0)), tuple(LD + V(0, -.2, 1)), 48, 4), (57.4, tuple(LD + V(-4.4, 1.0, 9.8)), tuple(LD + V(0, -.2, 1)), 47, 2), (58.3, tuple(LD + V(-2.4, 1.4, 9.0)), tuple(LD + V(-.1, 2.0, .8)), 47, 0), (59.3, tuple(LD + V(.6, 1.9, 8.2)), tuple(LD + V(-.1, 2.45, .8)), 47, -1), (60.24, tuple(LD + V(3.0, 2.2, 7.4)), tuple(LD + V(-.1, 2.5, .8)), 47, -2)], "badai", tuple(LD), 26, .17, ((56.0, 57.4),), ((56.2, 56.95),)),
    bidik("hitung_a", di(LD, (60.2, (-2.8, 1.3, 7.6), (-.2, 2.75, 0), 46, -5), (HIT[0], (-2.3, 1.4, 7.1), (-.2, 2.75, 0), 46, -4), (HIT[0] + .15, (-1.7, 1.5, 5.9), (-.2, 2.8, 0), 45, -1), (61.18, (-1.0, 1.6, 5.5), (-.2, 2.85, 0), 45, 0)), "badai", tuple(LD), 20, .10),
    bidik("hitung_b", [(61.14, (29.9, 1.3, -27.6), (27.2, 2.75, -20.4), 46, 5), (HIT[1], (29.4, 1.4, -27.1), (27.2, 2.75, -20.4), 46, 4), (HIT[1] + .15, (28.8, 1.5, -25.9), (27.2, 2.8, -20.4), 45, 1), (62.12, (28.1, 1.6, -25.5), (27.2, 2.85, -20.4), 45, 0)], "badai_", (27, 0, -22), 18, .10),
    bidik("hitung_c", di(LD, (62.08, (6.8, 1.9, -4.4), (-22.0, 10.2, 30), 60, -5), (HIT[2], (6.2, 2.1, -4.7), (-22.0, 10.6, 30), 59, -3), (HIT[2] + .15, (5.6, 2.6, -5.8), (-22.0, 11.0, 30), 59, 0), (63.46, (4.2, 3.6, -6.6), (-21.0, 11.4, 30), 57, 3)), "badai", tuple(LD), 26, .12),
    bidik("papan", di(DP, (63.42, (-2.6, 1.6, 7.6), (-.2, 2.7, -3.6), 49, -4), (64.4, (-.8, 2.5, 6.8), (.05, 2.5, -3.6), 46, -1), (65.3, (.4, 2.2, 5.0), (.7, 1.9, -3.6), 45, 0), (66.24, (1.3, 1.6, 1.2), (1.3, 1.45, -3.6), 43, 1)), "siang", tuple(DP + V(0, 0, 60)), 18, .24),
    bidik("sampai_a", [(66.2, (28.8, 1.4, -27.0), (27.1, 2.4, -20.6), 46, -4), (66.7, (28.0, 1.7, -26.0), (27.1, 2.5, -20.6), 45, -1), (67.2, (27.2, 2.0, -24.9), (27.05, 2.6, -20.6), 45, 1)], "badai_", (27, 0, -22), 16, .24),
    bidik("sampai_b", di(LD, (67.16, (-1.8, 1.4, 7.2), (-.05, 2.4, .6), 46, 4), (67.6, (-1.0, 1.7, 6.2), (-.05, 2.5, .6), 45, 1), (68.08, (-.2, 2.0, 5.1), (0, 2.6, .6), 45, -1)), "badai", tuple(LD), 16, .24),
    # 9 dua batu
    bidik("dua", [(68.04, (21.6, 1.4, -12.6), (27.4, 21.0, -66), 68, -7), (68.7, (25.6, 1.4, -11.4), (28.8, 24.0, -66), 69, -3), (69.46, (30.0, 1.6, -10.0), (29.8, 25.0, -66), 68, 2)], "badai", (28, 0, -20), 34, .19),
    bidik("dua2", [(69.42, (54.0, 14.0, -30.0), (31, 20.5, -92), 48, -5), (69.8, (48.0, 13.0, -30.0), (31, 23.5, -92), 52, -2), (70.28, (40.0, 11.0, -30.0), (30.4, 30.0, -90), 60, 2)], "badai", (30, 0, -60), 60, .18),
    bidik("dua3", [(70.26, (28.6, 1.5, -14.6), (30, 24.0, -68), 66, -4), (70.9, (29.4, 1.5, -12.4), (30, 25.5, -68), 67, -1), (71.05, (29.7, 1.9, -10.0), (30, 26.5, -68), 68, 2), (71.4, (30.0, 2.2, -9.0), (30, 32.0, -70), 67, 3), (72.1, (30.2, 2.6, -7.0), (29, 62, -80), 64, 6)], "badai", (28, 0, -20), 34, .14, ((70.6, 71.9),), ((71.0, 71.8),)),
    # 10 separuh bulan
    bidik("ke_bulan", di(BL, (72.04, (-70, -62, 246), (0, -34, 0), 50, -9), (72.9, (-40, -28, 254), (4, -16, 0), 50, -3), (TSB, (-14, -8, 254), (6, -7, 0), 50, 1), (TSB + .14, (-10, -6, 268), (6, -7, 0), 51, 3), (74.88, (40, 10, 214), (12, -6, 0), 47, 0)), "petang", (0, 400, 0), 90, .16),
    # 11 satu piring kotor
    bidik("satu_piring", di(DP, (74.84, (-3.2, 3.3, 8.6), (0, 2.5, .6), 48, -4), (75.7, (-1.5, 2.7, 7.6), (0, 2.45, .8), 47, -1), (76.4, (.1, 2.4, 5.6), (0, 2.25, 1.6), 46, 1), (77.1, (.8, 2.35, 5.0), (0, 2.2, 1.7), 45, 2), (77.75, (1.5, 2.4, 5.1), (0, 2.2, 1.7), 45, 3)), "siang", tuple(DP + V(0, 0, 60)), 20, .20),
    bidik("satu_piring2", di(DP, (77.72, (4.0, 3.0, 7.4), (0, 2.65, .4), 46, 4), (78.4, (2.6, 3.0, 7.2), (0, 2.7, .4), 46, 1), (79.04, (.9, 2.9, 7.0), (0, 2.75, .4), 46, -1)), "siang", tuple(DP + V(0, 0, 60)), 20, .22),
    # 12 penutup: naik dari piring kotor ke bulan
    bidik("tiada", di(T0, (79.0, (1.6, 1.7, 4.2), (0, 1.55, -.6), 47, 4), (79.6, (1.3, 1.7, 4.7), (0, 1.8, -.5), 47, 2), (80.4, (.1, 1.6, 8.0), (.05, 3.7, -1), 50, 0), (81.32, (-1.5, 1.5, 9.8), (.1, 4.8, -3), 51, -2)), "senja", tuple(T0), 26, .22),
    bidik("lagi", di(T0, (81.28, (3.2, 2.5, 6.9), (.45, 2.75, 0), 46, 4), (82.3, (2.2, 2.2, 6.5), (.3, 2.85, 0), 46, 2), (83.05, (.35, 1.85, 6.7), (.03, 3.1, 0), 49, -1), (83.55, (-.25, 1.75, 6.7), (0, 3.15, 0), 50, -2)), "senja", tuple(T0), 26, .16),
]
_CEPAT = dict(kait=((.55, .90), (1.45, 1.85)), cuci=((8.45, 9.30),), aturan=((16.9, 17.25), (17.42, 18.1)), larang=((18.6, 19.75),), atap=((21.65, 22.0),), buka=((29.4, 29.9),), kerikil=((51.1, 51.65),), tebing=((57.6, 58.7), (59.25, 59.75)),
              hitung_a=((60.2, 60.75),), hitung_b=((61.14, 61.7),), hitung_c=((62.08, 62.6),), satu_piring=((77.7, 78.95),), lagi=((82.5, 83.4),), patah=((42.6, 43.9),), tinju=((54.2, 55.1),), sampai_a=(), siapa=((24.42, 25.0), (25.75, 26.2)))


def induk(n):
    """Satu kejadian bisa dilihat dari beberapa sudut: gunting_2 dan gunting_3 memakai isi gunting_."""
    return n.rstrip("0123456789")


_KENCANG = dict(larang=((18.60, 18.90), (19.04, 19.26), (19.34, 19.60)), batu_b=((32.1, 32.75),), buang=((47.78, 48.45),), buka=((28.62, 28.95), (29.15, 29.35)))      # ayunan benda besar


def _ngebut(s, akhir):
    """Rentang detik saat gambar bergeser cepat karena kamera, supaya kaburnya dicuplik rapat."""
    t = np.arange(s.start, akhir, 1 / 30)
    x = s.spline(t)
    arah = x[:, 3:6] / np.linalg.norm(x[:, 3:6], axis=1)[:, None]
    v = np.linalg.norm(np.diff(x[:, :3], axis=0), axis=1) * 30 / x[:-1, 6] + np.linalg.norm(np.diff(arah, axis=0), axis=1) * 30
    hasil = []
    for batas in (.45, 2.2):
        h = []
        for i in np.where(v > batas)[0]:
            if h and t[i] - h[-1][1] < .12:
                h[-1][1] = t[i] + .05
            else:
                h.append([t[i] - .05, t[i] + .05])
        hasil.append(tuple((float(a), float(b)) for a, b in h))
    return hasil


for _s, _b in zip(SHOTS, [x.start for x in SHOTS[1:]] + [83.5]):               # detik bergerak cepat dicuplik lebih rapat supaya kaburnya halus
    _c, _r = _ngebut(_s, _b)
    object.__setattr__(_s, "fast", tuple(_s.fast) + _CEPAT.get(induk(_s.name), ()) + _c)
    object.__setattr__(_s, "rush", tuple(_s.rush) + _r + _KENCANG.get(induk(_s.name), ()))
ISI = {s.name: globals()[induk(s.name)] for s in SHOTS}


HL.KEJUT.update(kait=[(TBM, .7)], cuci=[(9.12, .35)], meteor_=[(TMB, 1.0)], lipat=[(12.80, .6), (13.36, .6)], bukit=[(TBK, .7)], aturan=[(17.95, .5)], atap=[(21.75, .5), (TAT, .9)], siapa=[(24.85, .7)], batu_a=[(30.27, .3)],
                batu_b=[(TGK, .8), (TLB, .9)], kertas=[(TBG, .7)], gunting_=[(TA_, .5), (TPD_C, .9)], patah=[(TJT, .4)], tinju=[(54.9, .6)], dua=[(68.35, .3), (THT, 1.0)])
HL.PEGANG.update(batu_b=(TGK, TLB), gunting_=(TPD_C,), buang=(TAM, TLJ))
_NYATA = {"anak", "sikap", "bulan_raja", "figuran", "raksasa", "raja", "berdua_suit", "juno_tebing", "raja_di_bulan"} | {induk(s.name) for s in SHOTS}
_GAMBAR = {n: f for n, f in list(globals().items()) if callable(f) and n not in _NYATA and getattr(f, "__code__", None) is not None and f.__code__.co_varnames[:1] == ("m",)}


def _rekam_isi(f):
    """Jalankan adegan tanpa menggambar latar dan efeknya, cukup untuk merekam pose."""
    def isi(m, t):
        globals().update({n: (lambda *a, **k: None) for n in _GAMBAR})
        try:
            f(m, t)
        finally:
            globals().update(_GAMBAR)
    return isi


BUKA = 1.7                                                                     # bukaan rana: gerak cepat dan sedang jadi lebih mengalir di 30 gambar per detik


def _rana(t):
    f = round(t * 30) / 30
    return f + (t - f) * BUKA if f > 0 else 0.0                                 # gambar pertama tajam karena menjadi sampul


def animate(m, t):
    s = next(x for x in SHOTS if x.name == m.shot)
    n = induk(s.name)
    HL.siapkan(n, _rekam_isi(ISI[n]), waktu(n, _AWAL[n]), waktu(n, _AKHIR[n]))
    ISI[n](m, waktu(n, _rana(t)))


_BATAS = sorted((s.start, s.name) for s in SHOTS if s.name == induk(s.name))
_AWAL = {n: a for a, n in _BATAS}
_AKHIR = {n: b for (a, n), (b, _) in zip(_BATAS, _BATAS[1:] + [(83.55, "")])}


def _efek(t, eye):
    n = [b for a, b in _BATAS if a <= max(t, 0) + 1e-6][-1]
    t = _rana(t)
    return EFEK[n](waktu(n, max(t, 0)), eye) if n in EFEK else []


X.pasang(_efek)
CUES = [(KLIK[0], "click"), (KLIK[1], "click"), (TKC, "click"), (TKR + .62, "click"), (TPI, "chime"), (76.5, "chime")]
for _n, _dl in (("aku", 0), ("juno", 1)):                                      # langkah lari
    _k = np.arange(33.35, 35.05, 1 / 60)
    _f = np.array([_lari(t, _n)[1] / 1.15 + .5 * _dl for t in _k])
    CUES += [(round(float(_k[i]), 3), "step") for i in range(1, len(_k)) if int(_f[i]) > int(_f[i - 1])]
scene = Scene(length=83.5, fps=30, music=0.0, audio_start=0, shots=SHOTS, world=dunia, animate=animate, cast=tuple(K_.SPEC.values()), signs=(desa.TEKS, "DINER", "BANNED"),
              shader=Path(__file__).with_name("ngarai.glsl").read_text(encoding="utf-8"), cues=sorted(CUES))
