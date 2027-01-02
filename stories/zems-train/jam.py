"""Jam cerita: semua detik penting, dipakai gambar dan efek suara. Detik kalimat dan musik dibaca dari urutan_waktu.json."""
import json
from pathlib import Path

import numpy as np
from scipy.interpolate import PchipInterpolator

B = 60 / 130
_u = json.loads(Path(__file__).with_name("urutan_waktu.json").read_text())
GAMBAR = round(_u["lama"] * 30)
LAMA = GAMBAR / 30
_w = _u["kejadian"]
_m = {q["teks"]: q for q in _w if q["jenis"] == "musik"}
F0, F1 = _m["aksi 1"]["mulai"], _m["aksi 1"]["akhir"]
H0, H1 = _m["aksi 2"]["mulai"], _m["aksi 2"]["akhir"]
G0, G1 = _m["aksi 3"]["mulai"], _m["aksi 3"]["akhir"]
NAIK1, NAIK2 = _m["pengantar aksi 2"]["mulai"], _m["pengantar aksi 3"]["mulai"]
f = lambda k: F0 + k * B
h = lambda k: H0 + k * B
g = lambda k: G0 + k * B
_r = lambda s: "".join(c for c in s.lower() if c.isalnum() or c in " '").strip()
U = {_r(q["teks"]): (q["mulai"], q["akhir"], q["siapa"]) for q in _w if q["jenis"] == "ucapan"}


def mulai(teks):
    return U[teks][0]


def akhir(teks):
    return U[teks][1]


T_STASIUN = 2.10                                                               # "catch the last train"
T_HADANG = mulai("and a hundred enemies in the way") - .10
T_PERMISI = mulai("excuse me") - .14
T_BRAKK1 = mulai("nobody gets past my army") - .12
T_HERAN = mulai("how is he still running") - .30
T_40 = mulai("forty seconds") - .12
T_LEPAS = mulai("release the giant") - .22
T_BANGUN = mulai("release the giant") + .80                                    # sungai bergolak
T_20 = mulai("twenty seconds") - .42
T_SENDIRI = mulai("i'll stop him myself") - .12
T_LOMPAT = akhir("i'll stop him myself") + .02
T_LAWAN = mulai("fight me zems") - .12
T_BAIK = mulai("fine") - .18
T_10 = mulai("ten seconds") - .16
T_SAMPAI = mulai("made it") - .55
T_ZEMS = mulai("zems") - .24
T_PAPAN = akhir("this is the wrong train") + .04
T_OH = mulai("oh") - .14
T_BENAR = mulai("the right one leaves in sixty seconds") - .10
T_AKHIR = akhir("the right one leaves in sixty seconds") + .04                 # berlari lagi
T_ENAM = mulai("the right one leaves in sixty seconds") + 1.05                 # jam kembali ke 60

_k = [(.42, 60), (mulai("forty seconds") + .22, 40), (mulai("twenty seconds") + .22, 20), (mulai("ten seconds") + .18, 10), (mulai("made it") - .12, 0)]
_jam = PchipInterpolator([a for a, _ in _k], [b for _, b in _k])


def sisa(t):
    """Detik yang tersisa di layar pada detik video t."""
    if t <= _k[0][0]:
        return 60.0
    if t >= T_ENAM:
        return 60.0
    return float(_jam(min(t, _k[-1][0])))


if __name__ == "__main__":
    for k, v in list(globals().items()):
        if k.startswith("T_") or k in ("F0", "F1", "G0", "G1", "H0", "H1", "LAMA"):
            print(k, round(v, 3))
    print([(t, round(sisa(t), 1)) for t in range(0, 59, 4)])
