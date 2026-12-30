"""Jam cerita: semua detik penting ada di sini, dipakai gambar dan efek suara. Suara v2 dikunci pengguna 30 Des 2026."""
import json
from pathlib import Path

GAMBAR = 1763                                                                  # jumlah gambar; satu putaran penuh
LAMA = GAMBAR / 30
B = 60 / 130                                                                   # satu ketuk
G0, F0 = 22.271, 34.659                                                        # musik gunung, musik pertarungan
g = lambda k: G0 + k * B
f = lambda k: F0 + k * B
_w = json.loads(Path(__file__).with_name("urutan_waktu.json").read_text())["kejadian"]
U = {}
for q in _w:
    if q["jenis"] == "ucapan":
        U[q["teks"].strip(".!?, ").lower()] = (q["mulai"], q["akhir"], q["siapa"])


def mulai(teks):
    return U[teks][0]


def akhir(teks):
    return U[teks][1]


T_LANGKAH = (4.52, 6.55)                                                       # injakan Krall di sela narator
T_TUNJUK = 11.72                                                               # semua warga menunjuk bersamaan
T_KUNYAH = 12.68
T_PUKUL = 16.12                                                                # tinju Krall menghancurkan meja
T_PLOP = 17.86                                                                 # dumpling mendarat
T_KLIK = G0                                                                    # pedang keluar satu inci
T_LEDAK = g(2)                                                                 # wujud kekuatan, lagu menghantam
T_GARIS = g(3)                                                                 # garis biru melesat dari Zems
T_LEWAT = g(3) + .24                                                           # melewati Krall
T_KENA = g(5)                                                                  # sampai di gunung
T_RETAK = g(6)                                                                 # gunung mulai membuka
T_MASUK = 29.72                                                                # pedang didorong masuk lagi
# pertarungan
T_TUSUK = (f(2), f(3))
T_INJAK = f(4)
T_TENDANG = f(6)
T_LEPAS = f(8)                                                                 # pedang bersarung diambil dari punggung
T_SABET = (f(9), f(10), f(11))
T_SAPU = f(12)                                                                 # sapuan besar, gerak lambat sesudahnya
T_MELESAT = f(14)
T_ANTRE = (f(15), f(15.5), f(16), f(16.5))                                     # yang dilewati terpental satu per satu
T_DARAT = f(17)
T_KEPUNG = f(18)
T_TIMPA = f(20)                                                                # semua senjata turun, waktu hampir berhenti
T_KLIK2 = f(23)
T_PRETEL = (f(24), f(25), f(26))
T_KEPALA = f(27)                                                               # kepala godam jatuh
T_TING = 47.74
T_RAKSASA = 56.68                                                              # langkah berat raksasa baru
