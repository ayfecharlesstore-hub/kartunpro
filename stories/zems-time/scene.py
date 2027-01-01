"""This King Rewinds Time Every Time He Loses. Satu putaran 57,53 detik: gambar terakhir menyambung ke gambar pertama."""
import sys
from functools import lru_cache
from math import cos, exp, pi, sin
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "umum"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from alat import *  # noqa: F401,F403
import desa
import jam_kota as G_
import tock as Tk
import vfx as X
import warga  # noqa: F401
from engine.core import Mesh, align
from engine.scene import Scene
from gerakan import Gerak, badan_bebas, raja_g, zems_g
from jam import *  # noqa: F401,F403
from jam_kota import AM, EMAS_, KUNING_, MN, PJ, RJ, hambur, gigi_cetak, kotak, puing, putaran, tabur, tempel
from tetap import CAHAYA, LETAK, SKALA, meledak, tampil
from tokoh import ABU, ARANG, CAT, HITAM, KERTAS, MERAH, bola, putar

BIASA = dict(senyum=.02, mata=.78, alis=-.35, marah=.25)                       # wajah Zems sehari-hari: datar, agak bosan
Z0 = V(0, 0, 0)                                                                # Zems berdiri di sini saat bicara, menghadap -z
RT = V(0, 0, -5.6)                                                             # Raja Tock berhadapan dengannya
AKU_W = X.rupa_warna((1.9, .95, .22), (1.0, .42, .05)) if 0 else None
EFEK = {}
NYATA = {"zems", "raja", "raja_g", "zems_g", "badan_bebas", "penduduk"}


def di_efek(f_):
    EFEK[f_.__name__[2:]] = f_
    return f_


for _n in ("dasar", "cerita", "laga", "pasukan", "akhir"):
    _p = Path(__file__).with_name(f"adegan_{_n}.py")
    if _p.exists():
        exec(compile(_p.read_text(encoding="utf-8"), str(_p), "exec"))


def induk(n):
    """Satu kejadian dilihat dari beberapa sudut: laga2 dan laga3 memakai isi laga."""
    return n.rstrip("0123456789")


SHOTS = sorted((s for k, v in sorted(globals().items()) if k.startswith("BIDIKAN_") for s in v), key=lambda s: s.start)
exec(open(Path(__file__).with_name("mesin_adegan.py")).read())
