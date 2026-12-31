"""Never Make Zems Take His Hands Out. Satu putaran 58,47 detik: gambar terakhir menyambung ke gambar pertama."""
import sys
from functools import lru_cache
from math import cos, exp, pi, sin
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "umum"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from alat import *  # noqa: F401,F403
import desa
import naga as N_
import pasukan_es as Es
import prajurit as Pj
import salju as G_
import vfx as X
import vorna as Vo
import warga  # noqa: F401
from benda import kotak, tempel
from engine.core import Mesh
from engine.scene import Scene
from jam import *  # noqa: F401,F403
from pasukan_es import duri, pecah, serpihan, tabur
from engine.core import align
from salju import ES, SALJU_, UNGU_C, lapak, miten, bola_wol
from tetap import CAHAYA, LETAK, SKALA, meledak, tampil
from tokoh import ABU, ARANG, CAT, HITAM, KERTAS, LAVENDER, MERAH, bola, putar

BIASA = dict(senyum=.02, mata=.78, alis=-.35, marah=.25)                       # wajah Zems sehari-hari: datar, agak bosan
Z0 = V(0, 0, 0)                                                                # Zems berdiri di sini saat bicara, menghadap -z
VN = V(0, 0, -9.2)                                                             # Vorna berhadapan dengannya
VF = V(-2.4, 0, -21.5)                                                            # Vorna di atas alas es saat pertarungan
EFEK = {}
NYATA = {"zems", "zems_bebas", "ratu", "penduduk", "jalan_", "penyerang", "raksasa_es", "_satu0"}


def di_efek(f_):
    EFEK[f_.__name__[2:]] = f_
    return f_


for _n in ("laga", "naga", "cerita"):
    _p = Path(__file__).with_name(f"adegan_{_n}.py")
    if _p.exists():
        exec(compile(_p.read_text(encoding="utf-8"), str(_p), "exec"))


def induk(n):
    """Satu kejadian dilihat dari beberapa sudut: laga2 dan laga3 memakai isi laga."""
    return n.rstrip("0123456789")


SHOTS = sorted((s for k, v in sorted(globals().items()) if k.startswith("BIDIKAN_") for s in v), key=lambda s: s.start)
exec(open(Path(__file__).with_name("mesin_adegan.py")).read())
