"""Zems Has 60 Seconds to Catch the Last Train. Satu putaran 58,9 detik: gambar terakhir menyambung ke gambar pertama."""
import json
import os
import sys
from functools import lru_cache
from math import cos, exp, pi, sin
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "umum"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from alat import *  # noqa: F401,F403
import desa
import kota as Kt
from jam import *  # noqa: F401,F403
import tetap as TP
import vfx as X
from engine.core import Mesh, align, unit
from engine.scene import Scene
from kota import *  # noqa: F401,F403
from kereta import *  # noqa: F401,F403
from brakk import *  # noqa: F401,F403
from batu import *  # noqa: F401,F403
from tentara import *  # noqa: F401,F403
from benda import kotak, tempel
from gerakan import Gerak, badan_bebas, zems_g
from potong import Bentuk, iris, putaran, tabur
from tetap import CAHAYA, CELAH, LETAK, SKALA, jalan, juntai, meledak, tampil
from tokoh import ABU, ARANG, CAT, HITAM, KERTAS, MERAH, bola, putar
import papan_jam

BIASA = dict(senyum=.02, mata=.78, alis=-.35, marah=.25)                       # wajah Zems sehari-hari: datar, agak bosan
EFEK = {}
NYATA = {"zems", "lari", "jalan", "brakk", "zems_g", "badan_bebas", "seting", "tampil"}
SUNS.update(depan=((.10, .66, .74), 0.0, 0.0), depan_=((-.10, .66, -.74), 0.0, 0.0), kanan=((.34, .86, .36), 0.0, 0.0), kiri=((-.34, .86, .36), 0.0, 0.0), kanan_=((.34, .86, -.36), 0.0, 0.0), kiri_=((-.34, .86, -.36), 0.0, 0.0), emasm=((-.62, .60, -.50), 0.0, 0.0), rel1=((.66, .62, .42), 0.0, 0.0), rel2=((-.66, .62, .42), 0.0, 0.0), rel1_=((.60, .62, -.50), 0.0, 0.0), rel2_=((-.60, .62, -.50), 0.0, 0.0))
_bongkah = lambda j: bongkah(j, 3, .05)


def di_efek(f_):
    EFEK[f_.__name__[2:]] = f_
    return f_


for _n in ("dasar", "cerita", "laga1", "laga2", "laga3", "akhir"):
    _p = Path(__file__).with_name(f"adegan_{_n}.py")
    if _p.exists():
        exec(compile(_p.read_text(encoding="utf-8"), str(_p), "exec"))


def induk(n):
    """Satu kejadian dilihat dari beberapa sudut: laga2 dan laga3 memakai isi laga."""
    return n.rstrip("0123456789")


SHOTS = sorted((s for k, v in sorted(globals().items()) if k.startswith("BIDIKAN_") for s in v), key=lambda s: s.start)
LAGA = [(F0, F1, 1.0, (12, 16)), (H0, H1, 1.1, (12, 16)), (G0, G1, 1.3, (11, 14))]


def jedag(s, akhir):
    """Kamera ikut berdenyut pada tiap ketuk dan tengah ketuk selama ketiga aksi: menyentak dekat, miring bergantian, lalu lepas."""
    k0 = next((q for q in LAGA if q[0] - .01 <= s.start < q[1] - .1), None)
    if k0 is None:
        return s
    awal_, _, kuat, lambat = k0
    a_, b_ = s.start - .25, akhir + .25
    t = np.arange(a_, b_, 1 / 60)
    x = np.array([np.asarray(s.spline(q), float) for q in t])
    u = (t - awal_) / B
    diam = np.where((u > lambat[0]) & (u < lambat[1]), .25, 1.0)               # gerak lambat: kamera ikut tenang
    for langkah, zoom, miring, goyang in ((1.0, .13, 3.2, .030), (.5, .065, 1.6, .014)):
        n = np.floor(u / langkah)
        d = (u / langkah - n) * langkah * B
        e = np.exp(-d / .085) * np.clip(d / .012, 0, 1) * diam * kuat
        tanda = 1 - 2 * (n % 2)
        x[:, 7] *= 1 - zoom * e                                                # x = letak 3, arah 3, jarak fokus, lensa, miring
        x[:, 8] += miring * tanda * e
        x[:, 4] += goyang * e * np.cos(70 * d)
        x[:, 3] += .6 * goyang * tanda * e
    x[:, 7] = np.clip(x[:, 7], 20, 84)
    import dataclasses
    return dataclasses.replace(s, keys=[(float(q), tuple(y[:3]), tuple(y[:3] + y[6] * unit(y[3:6])), float(y[7]), float(y[8])) for q, y in zip(t, x)], sd=.012)


SHOTS = [jedag(s, b) for s, b in zip(SHOTS, [x.start for x in SHOTS[1:]] + [LAMA])]
exec(open(Path(__file__).with_name("mesin_adegan.py")).read())
