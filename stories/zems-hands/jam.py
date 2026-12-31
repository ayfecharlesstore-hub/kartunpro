"""Jam cerita: semua detik penting ada di sini, dipakai gambar dan efek suara. Detik kalimat dan musik selalu dibaca dari urutan_waktu.json."""
import json
from pathlib import Path

B = 60 / 130                                                                 # satu ketuk
_u = json.loads(Path(__file__).with_name("urutan_waktu.json").read_text())
GAMBAR = round(_u["lama"] * 30)                                                # jumlah gambar; satu putaran penuh
LAMA = GAMBAR / 30
_w = _u["kejadian"]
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


# pertarungan (ketuk musik); adegan, kamera, dan efek suara hanya membaca T_...
T_K1, T_K2, T_K3 = f(1), f(2), f(3)                                            # tiga tendangan pembuka
T_AYUN, T_NAIK, T_TUSUK, T_INJAK, T_TENDANG, T_PUTAR = f(5), f(6), f(6.3), f(7), f(8), f(10)
T_BERADU, T_TUMIT, T_BENTUK, T_RAUNG = f(13), f(15), f(16), f(18)
T_TINJU, T_LARI, T_DURI, T_LEPAS = f(20), f(21), (f(21.5), f(22), f(22.5)), f(23)
T_KAPAK, T_PECAH, T_DARAT = f(25), f(26), f(27.3)
T_LOMPAT = T_BERADU - .33


def ws(x):
    """Detik di susunan versi pertama (lagu fragment) -> detik yang sama di susunan sekarang; dipakai adegan sesudah pertarungan."""
    return x - (31.263 - F1 if x < 47.6 else 47.679 - G1)


# naga
T_TONGKAT = akhir("dragon") + .10                                              # tongkat menghantam tanah
T_NAGA = T_TONGKAT + .45                                                       # gunungnya pecah
T_RAUNG2 = ws(35.80)
T_JENTIK = G0
T_LEWAT = g(1)                                                                 # garis biru melewati Vorna
T_KENA = g(2)
T_BUKA = g(3)                                                                  # naga dan awan terbelah
T_JATUH = g(8)                                                                 # kedua belahan menghantam lembah
T_BONGKAH = (g(9), g(9.5), g(10))                                              # bongkah es jatuh di sekitar Vorna
T_RETAKT = g(11)                                                               # tongkat retak
T_PATAH = g(12)                                                                # tongkat patah dua
T_SAKU = g(13)                                                                 # tangan masuk saku lagi
T_TURUN = g(14.5)                                                               # alas esnya ambles
