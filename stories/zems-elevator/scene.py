"""Zems Got Stuck in an Elevator With the Final Boss. Satu putaran 58,5 detik: gambar terakhir menyambung ke gambar pertama."""
import json
import sys
from functools import lru_cache
from math import cos, exp, pi, sin
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "umum"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from alat import *  # noqa: F401,F403
import desa
import menara as Mn
import vorg as Vg
import tetap as TP
import vfx as X
from engine.core import Mesh, align, unit
from engine.scene import Scene
from menara import *  # noqa: F401,F403
from menara import _bongkah, _kerucut, _daun
from monster import *  # noqa: F401,F403
from benda import kotak, tempel
from vorg import MAHKOTA, SV, mahkota
from gerakan import Gerak, badan_bebas, zems_g
from jam import *  # noqa: F401,F403
from potong import Bentuk, iris, putaran, tabur
from tetap import CAHAYA, CELAH, LETAK, SKALA, juntai, meledak, tampil
from tokoh import ABU, ARANG, CAT, HITAM, KERTAS, MERAH, bola, putar

BIASA = dict(senyum=.02, mata=.78, alis=-.35, marah=.25)                       # wajah Zems sehari-hari: datar, agak bosan
EFEK = {}
NYATA = {"zems", "vorg", "zems_g", "badan_bebas", "seting", "tampil"}
SUNS.update(dalam=((.28, .62, .72), 0.0, 0.0), dalam_=((-.28, .62, -.72), 0.0, 0.0), samping1=((.72, .58, .38), 0.0, 0.0), samping2=((-.72, .58, .38), 0.0, 0.0), luar=((.50, .50, .70), 0.0, 0.0))


def di_efek(f_):
    EFEK[f_.__name__[2:]] = f_
    return f_


import os
for _n in ("dasar", "cerita", "cerita_b", "laga", "laga_b", "jatuh", "jatuh_b", "akhir"):
    _p = Path(__file__).with_name(f"adegan_{_n}.py")
    if _p.exists():
        exec(compile(_p.read_text(encoding="utf-8"), str(_p), "exec"))


def induk(n):
    """Satu kejadian dilihat dari beberapa sudut: laga2 dan laga3 memakai isi laga."""
    return n.rstrip("0123456789")


SHOTS = sorted((s for k, v in sorted(globals().items()) if k.startswith("BIDIKAN_") for s in v), key=lambda s: s.start)


def jedag(s, akhir):
    """Kamera ikut berdenyut pada tiap ketuk dan tengah ketuk selama kedua aksi: menyentak dekat, miring bergantian, lalu lepas."""
    k0 = (F0, 1.0) if F0 - .01 <= s.start < F1 - .1 else (G0, 1.3) if G0 - .01 <= s.start < G1 - .1 else None
    if k0 is None:
        return s
    awal_, kuat = k0
    a_, b_ = s.start - .25, akhir + .25
    t = np.arange(a_, b_, 1 / 60)
    x = np.array([np.asarray(s.spline(q), float) for q in t])
    u = (t - awal_) / B
    diam = np.ones(len(t))
    if awal_ == F0:
        diam = np.where((u > 12) & (u < 16), .22, 1.0)      # gerak lambat: kamera ikut tenang
    else:
        diam = np.where((u > 12) & (u < 16), .35, 1.0)
    for langkah, zoom, miring, goyang in ((1.0, .15, 3.6, .030), (.5, .075, 1.8, .014)):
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
