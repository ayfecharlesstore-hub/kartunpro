"""Jam cerita: semua detik penting ada di sini, dipakai gambar dan efek suara. Detik kalimat dan musik selalu dibaca dari urutan_waktu.json."""
import json
from pathlib import Path

B = 60 / 130                                                                 # satu ketuk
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
U = {q["teks"].strip(".!?, ").lower().replace("?!", ""): (q["mulai"], q["akhir"], q["siapa"]) for q in _w if q["jenis"] == "ucapan"}


def mulai(teks):
    return U[teks][0]


def akhir(teks):
    return U[teks][1]


# pembuka
T_ECEPT = mulai("except") - .16                                               # dekat ke nyamuk
T_BUKA = mulai("no") - .18                                                    # mata Zems
T_SENTIL = akhir("no") + .52                                                  # sentilan
T_GUNUNG = T_SENTIL + .42                                                     # gunung terbelah
# tebasan pertama
T_AWAN = mulai("nobody knows we're here") - .22
T_CABUT = akhir("nobody knows we're here") + .14                              # pedang dicabut dari sarung
T_TEBAS = T_CABUT + .56
T_KAPAL = T_TEBAS + .34                                                       # kapal utama terbelah
T_TAHU = mulai("he knows we're here") - .10
T_DIAM = mulai("stay still") - .14
T_BEKU = mulai("nobody move") - .12
# sesudah gigitan
T_GIGIT = F1
T_SIAPA = mulai("who bit him") - .16
T_AKHIR = mulai("last chance") - .16
T_WUJUD = akhir("last chance") + .04                                          # wujud kekuatan keluar
T_TEMBAK = mulai("fire everything") - .14
# bulan
T_BULAN = G1
T_MENDARAT = G1 + .95                                                         # Zems kembali ke bukit
T_SERAH = mulai("we surrender") - .16
T_KENA = mulai("did i get it") - .20
T_DENGUNG = akhir("did i get it") + .38
T_TUNGGU = mulai("wait") - .14
T_MULAI = mulai("it started it") - .16
T_TIDUR = akhir("it started it") + .22                                        # kembali berbaring; potongan terakhir menyambung ke awal
