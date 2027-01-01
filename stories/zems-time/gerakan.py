"""Gerak tertulis: kunci pose per detik untuk tokoh yang badannya berputar bebas (melompat, salto, menendang, terlempar)."""
from math import cos, pi, sin

import halus as HL
import numpy as np
import tock as Tk
from benda import tempel
from engine.core import Mesh, V, ease, eye3, lerp, roll, rot, tilt, unit
from scipy.interpolate import PchipInterpolator
from tetap import LETAK, SKALA, tampil

SAKU_ = dict(zems=((-.30, 1.63, .15), (.30, 1.63, .15)))


class Gerak:
    """Gerak((detik, dict(h=pinggul dunia, yaw, lean, bank, r=kaki kanan, l=kaki kiri, ka, ki=tangan, D=arah tombak)), ...)
    kaki: ("w", x, y, z) = menapak di dunia; ("l", x, y, z, dongak) = terhadap pinggul, ikut berputar. Isi yang tidak ditulis diteruskan dari kunci sebelumnya."""
    AWAL = dict(yaw=0., lean=0., bank=0., r=("l", -.17, -1.30, 0, 0), l=("l", .17, -1.30, 0, 0), ka=(-.60, 1.9, .55), ki=(.60, 1.55, .35), D=(.12, .95, .30), saku=0.)

    def __init__(s, nama, *kunci):
        s.nama, sk, kini, k = nama, SKALA[nama], dict(Gerak.AWAL), []
        for t, d in kunci:
            kini = dict(kini, **d)
            k.append((t, kini))
        t = np.array([a for a, _ in k], float)
        t = np.maximum.accumulate(t - .004 * np.arange(len(t))) + .004 * np.arange(len(t))
        s.t0, s.t1 = t[0], t[-1]
        baris = []
        for _, d in k:
            b = [*d["h"], d["yaw"], d["lean"], d["bank"], *d["ka"], *d["ki"], *unit(V(*d["D"])), d["saku"]]
            baris.append(b)
        s.isi = PchipInterpolator(t, np.array(baris, float))
        s.kaki = []
        for n in "rl":                                                         # kunci terakhir atau berikutnya mengisi jenis yang kosong
            w = np.array([float(d[n][0] == "w") for _, d in k])
            out = []
            for jenis in "wl":
                ada = [i for i, (_, d) in enumerate(k) if d[n][0] == jenis]
                v = np.zeros((len(k), 4))
                for i in range(len(k)):
                    if ada:
                        j = min(ada, key=lambda a: (abs(a - i), a > i))
                        q = k[j][1][n]
                        v[i, :3] = q[1:4]
                        v[i, 3] = q[4] if len(q) > 4 else 0
                out.append(PchipInterpolator(t, v))
            s.kaki.append((PchipInterpolator(t, w), *out))

    def __call__(s, T):
        T = float(np.clip(T, s.t0, s.t1))
        x = s.isi(T)
        h, R = x[:3], rot(x[3]) @ roll(x[5]) @ tilt(x[4])
        kk = []
        sk = SKALA[s.nama]
        for w, a, b in s.kaki:
            u, a, b = float(np.clip(w(T), 0, 1)), a(T), b(T)
            u = u * u * (3 - 2 * u)
            p = lerp(h + R @ (sk * b[:3]), a[:3], u)
            kk.append((p, None if u > .985 else float(b[3]) * (1 - u)))
        return h, R, kk, x[6:9], x[9:12], unit(x[12:15]), float(x[15])


def badan_bebas(m, T, nama, h, R, kaki, id, rasa=None, alat=None, **a):
    """Tokoh dengan badan berputar bebas. h = letak pinggul di dunia, kaki = [(telapak di dunia, dongak atau None)]. alat(mesh, titik genggaman) digambar di tangan."""
    sk = SKALA[nama]
    o = np.asarray(h, float) - R @ V(0, 1.36 * sk, 0)
    ft = []
    for p, d in kaki:
        Rf = tilt(-d) if d is not None else R.T @ rot(np.arctan2(R[0, 2], R[2, 2]))
        ft.append((R.T @ (np.asarray(p, float) - o), None, Rf))
    a = dict(dict(rasa=rasa or {}, id=id, feet=ft), **a)
    if HL.merekam():
        return tampil(m, T, nama, V(0, 0, 0), 0.0, **a)
    s = Mesh()
    s.materials, s.eye, s.uniforms, s.air = m.materials, R.T @ (np.asarray(m.eye, float) - o), m.uniforms, None
    k, H, _ = tampil(s, T, nama, V(0, 0, 0), 0.0, **a)
    if alat is not None:
        alat(s, LETAK["titik"][0])
    tempel(m, s, o, R)
    return o + R @ k, R @ H


def raja_g(m, T, g, id, rasa=None, tombak=True, kembang=0.0, nyala=0.0, kepal=True, **a):
    """Raja Tock menurut Gerak g."""
    h, R, kk, ka, ki, D, _ = g(T)
    Tk.KINI["kembang"] = kembang
    w = badan_bebas(m, T, "tock", h, R, kk, id, rasa, ka=tuple(ka), ki=tuple(ki), pegang=(dict(jenis="gagang", D=D, r=.06), None) if tombak else (None, None),
              alat=(lambda s, c: Tk.tombak(s, c, D, nyala)) if tombak and not HL.merekam() else None, **a)
    Tk.KINI["kembang"] = 0.0
    return w


def zems_g(m, T, g, id, rasa=None, **a):
    """Zems menurut Gerak g; saku 1 = kedua tangan di saku."""
    h, R, kk, ka, ki, _, sk = g(T)
    P, Q = (V(*q) for q in SAKU_["zems"])
    ka_, ki_ = (None, None) if sk > .995 else (tuple(lerp(ka, P, sk)), tuple(lerp(ki, Q, sk)))
    return badan_bebas(m, T, "zems", h, R, kk, id, rasa, ka=ka_, ki=ki_, **a)
