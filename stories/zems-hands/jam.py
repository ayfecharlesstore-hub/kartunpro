"""Jam cerita: semua detik penting ada di sini, dipakai gambar dan efek suara. Detik kalimat dan musik selalu dibaca dari urutan_waktu.json."""
import json
from pathlib import Path

GAMBAR = 1754                                                                  # jumlah gambar; satu putaran penuh
LAMA = GAMBAR / 30
B = 60 / 108.9                                                                 # satu ketuk
_w = json.loads(Path(__file__).with_name("urutan_waktu.json").read_text())["kejadian"]
_m = [q for q in _w if q["jenis"] == "musik"]
F0, F1 = _m[1]["mulai"], _m[1]["akhir"]                                        # musik pertarungan
G0, G1 = _m[2]["mulai"], _m[2]["akhir"]                                        # musik satu jari
f = lambda k: F0 + k * B
g = lambda k: G0 + k * B
U = {}
for q in _w:
    if q["jenis"] == "ucapan":
        U[q["teks"].strip(".!?, ").lower()] = (q["mulai"], q["akhir"], q["siapa"])


def mulai(teks):
    return U[teks][0]


def akhir(teks):
    return U[teks][1]


# pertarungan (ketuk musik)
T_AYUN, T_TUSUK, T_INJAK, T_TENDANG, T_PUTAR = f(2), f(3.35), f(4), f(5), f(7)
T_LOMPAT, T_BERADU, T_TUMIT = f(9.4), f(10), f(11.4)
T_BENTUK, T_RAUNG, T_TINJU, T_LARI, T_LEPAS, T_KAPAK, T_DARAT = f(12.5), f(14), f(17), f(18), f(20), f(22), f(23.85)
# naga
T_TONGKAT = akhir("dragon") + .10                                              # tongkat menghantam tanah
T_NAGA = T_TONGKAT + .45                                                       # gunungnya pecah
T_RAUNG2 = 35.80
T_JENTIK = G0
T_LEWAT = g(1)                                                                 # garis biru melewati Vorna
T_KENA = g(2)
T_BUKA = g(4)                                                                  # awan terbelah
T_PATAH = g(13)                                                                # tongkat patah dua
