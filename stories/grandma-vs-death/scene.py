"""Death Came for My Grandma. Big Mistake. 58,6 detik; gambar terakhir menyambung ke gambar pertama."""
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
import keluarga as Kg
import rumah as Rm
import tetap as TP
import vfx as X
from benda import kotak, tempel
from engine.core import Mesh, align, unit
from engine.scene import Scene
from gerakan import Gerak, badan_bebas
from jam import *  # noqa: F401,F403
from keluarga import JARUM, KEPALA, RUPA, benang, bola_benang, jam_pasir, jarum, kerangka_sabit, LS, LB, sabit, sabit_
from potong import Bentuk, iris, putaran, tabur
from rumah import BULAN_ARAH, DX, DZ0, DZ1, KAYU_K, LUB, MEJA, PAL, PIJAR_, XR, YD, ZR, kursi, langit_, rumah
from tetap import LETAK, SKALA, juntai, lembar, tampil
from tokoh import CAT, HITAM, S, bola, putar

EFEK, CEPAT, KENCANG, TV, DEBU_KINI = {}, {}, {}, [0.0], []
WARNA_DEBU = (2.6, 2.7, 3.6, .85)
NYATA = {"badan_bebas", "tampil", "seting", "nenek", "nenek_g", "tommy", "maut", "maut_g", "raksasa"}
SUNS.update(malam=((-.30, .50, .81), 0.0, 0.0), lampu=((-.25, .72, .64), 0.10, 0.0), atap=((.55, .62, -.56), 0.0, 0.0))


def di_efek(f_):
    EFEK[f_.__name__[2:]] = f_
    return f_


for _n in ("dasar", "pintu", "dalam", "atap", "akhir"):
    _p = Path(__file__).with_name(f"adegan_{_n}.py")
    if _p.exists():
        exec(compile(_p.read_text(encoding="utf-8"), str(_p), "exec"))
if os.environ.get("UJI"):
    exec(open(os.environ["UJI"]).read())
LONCAT_WAKTU = ("dalam", "atap", "makan", "pintu2")                            # setiap potongan pindah tempat: beranda, ruang dalam, atap, meja makan, beranda minggu berikutnya
SHOTS = sorted((s for k, v in sorted(globals().items()) if k.startswith("BIDIKAN_") for s in v), key=lambda s: s.start)
exec(open(Path(__file__).with_name("mesin_adegan.py")).read())
