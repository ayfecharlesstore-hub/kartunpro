"""Jam cerita: semua detik penting ada di sini, dipakai gambar dan efek suara. Detik kalimat dan musik selalu dibaca dari urutan_waktu.json."""
import json
from pathlib import Path

B = 60 / 130                                                                 # satu ketuk
_u = json.loads(Path(__file__).with_name("urutan_waktu.json").read_text())
GAMBAR = round(_u["lama"] * 30)
LAMA = GAMBAR / 30
_w = _u["kejadian"]
_m = {q["teks"]: q for q in _w if q["jenis"] == "musik"}
F0, F1 = [(q["mulai"], q["akhir"]) for n, q in _m.items() if n.startswith("aksi 1")][0]
G0, G1 = [(q["mulai"], q["akhir"]) for n, q in _m.items() if n.startswith("aksi 2")][0]
f = lambda k: F0 + k * B
g = lambda k: G0 + k * B
U = {}
for q in _w:                                                                 # kalimat yang diucapkan lebih dari sekali: "rewind", "rewind 2", ...
    if q["jenis"] == "ucapan":
        k = q["teks"].strip(".!?, ").lower()
        n = sum(1 for x in U if x == k or x.startswith(k + " #"))
        U[k if not n else f"{k} #{n + 1}"] = (q["mulai"], q["akhir"], q["siapa"])


def mulai(teks):
    return U[teks][0]


def akhir(teks):
    return U[teks][1]


# pembuka
T_KALAH = akhir("every time this king loses") - .42                            # tendangan kecil pertama, pas di "loses"
T_BALIK0 = mulai("he rewinds time") - .05
T_BALIK0B = akhir("he rewinds time") + .10
# putaran pertama
T_HI = akhir("hi") + .22                                                      # tendangan: raja menempel di muka jam
T_TEMPEL = T_HI + .24
T_BALIK1, T_BALIK1B = akhir("rewind") - .12, mulai("finally #2") - .05
# mengelak ke kiri
T_ELAK = akhir("i do not") + .30
T_KENA2 = T_ELAK + .12
RW3 = [mulai("rewind #2"), mulai("rewind #3"), mulai("rewind #4")]
# aksi 2
T_RETAK = g(12)                                                               # jam raksasa retak
T_SEDOT = akhir("see you yesterday") + .12
T_JATUH = (mulai("nobody ever remembers") - .10, mulai("nobody ever remembers") + .42, mulai("nobody ever remembers") + .80)   # es krim jatuh, kembali, jatuh lagi
# selang waktu saat waktu diputar mundur
MUNDUR = [(T_BALIK0, T_BALIK0B), (T_JATUH[1], T_JATUH[2]), (T_BALIK1, T_BALIK1B)] + [(t, t + .44) for t in RW3] + [(f(k), f(k + 1)) for k in (3, 7, 11)] + [(f(13.5), f(14)), (f(15.5), f(16)), (T_SEDOT, T_SEDOT + .95)]
