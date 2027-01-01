"""Jam cerita: semua detik penting ada di sini, dipakai gambar dan efek suara. Detik kalimat dan musik selalu dibaca dari urutan_waktu.json."""
import json
from pathlib import Path

B = 60 / 130                                                                   # satu ketuk
_u = json.loads(Path(__file__).with_name("urutan_waktu.json").read_text())
GAMBAR = round(_u["lama"] * 30)
LAMA = GAMBAR / 30
_w = _u["kejadian"]
_m = {q["teks"]: q for q in _w if q["jenis"] == "musik"}
F0, F1 = _m["aksi 1"]["mulai"], _m["aksi 1"]["akhir"]
G0, G1 = _m["aksi 2"]["mulai"], _m["aksi 2"]["akhir"]
NAIK0 = _m["pengantar aksi 2"]["mulai"]
f = lambda k: F0 + k * B
g = lambda k: G0 + k * B
_r = lambda s: "".join(c for c in s.lower() if c.isalnum() or c in " '").strip()
U = {_r(q["teks"]): (q["mulai"], q["akhir"], q["siapa"]) for q in _w if q["jenis"] == "ucapan"}


def mulai(teks):
    return U[teks][0]


def akhir(teks):
    return U[teks][1]


# pembuka
T_RAKSASA = 1.20                                                               # potong ke raksasa batu
T_JARI = 2.72                                                                  # jari Zems menahan tinjunya
T_HANCUR = 3.12                                                                # raksasa hancur
T_PASIR = mulai("then his shadow quit") - .18                                  # bayangan di pasir
T_MATA = T_PASIR + .86                                                         # matanya terbuka
T_LEPAS = mulai("i quit") - .22                                                # mengelupas dari pasir
T_NGOMONG = mulai("you can talk") - .22
T_INJAK = mulai("you step on me every single day") - .12
T_SEPATU = T_INJAK + 1.18                                                      # dekat ke sepatu
T_MAAF = mulai("sorry") - .34
T_TANTANG = mulai("fight me") - .26
T_SIAP = akhir("fight me") + .20
T_JENTIK = T_SIAP + .62                                                        # dua jentikan bersamaan
T_TUMBANG = T_JENTIK + .30
T_TAWA = mulai("ha same punch") - .14
T_AKHIRNYA = mulai("finally") - .16
T_HUNUS = akhir("finally") + .10
# sesudah duel pertama
T_IRIS = f(22)
T_LELAH = mulai("tired yet") - .30
T_SERU = mulai("this is fun") - .14
T_JUGA = mulai("me too wait no") - .12
T_PENUH = mulai("full power") - .16
T_WUJUD = akhir("full power") + .06
# duel kedua selesai
T_RETAK = G1                                                                   # gurun terbelah
T_CAHAYA = mulai("the light") - .34
T_PADAM = akhir("i'm fading") + .48                                            # Zems mematikan cahayanya
T_KENAPA = mulai("you were winning why stop") - .24
T_BESOK = mulai("same time tomorrow") - .16
T_SETUJU = mulai("deal") - .20
T_REBAHAN = mulai("watch your step") - .02                                     # bayangan kembali ke pasir
T_HATI = akhir("watch your step") + .16                                        # Zems melangkah hati-hati
T_TUTUP = mulai("and if anyone asks") - .30                                    # kilas malam dan siang, lalu kembali ke awal
