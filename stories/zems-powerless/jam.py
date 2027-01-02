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


# pembuka: kekuatan padam sementara Gorr masih melayang turun
T_PUNGGUNG = 1.42                                                              # potong ke pedang di punggung
T_PADAM = 2.72                                                                 # garis biru habis mulai detik ini
T_JENTIK = 4.02                                                                # mencoba menjentik: hanya asap kecil
T_BAYANG = 5.35                                                                # bayangan membesar di ubin
T_DARAT = 6.94                                                                 # Gorr mendarat
T_SERU = T_DARAT + .62
T_KINI = mulai("now") - .30
T_TANTANG = mulai("draw your sword") - .18
T_RAIH = akhir("draw your sword") + .04                                        # tangan ke gagang
T_BATAL = mulai("you're not worth it") - .14
T_APA = mulai("what") - .20
# sesudah aksi pertama
T_LIRIK = mulai("he didn't even look") - .22
T_LAMBAN = mulai("you're slow") - .20
T_CURIGA = mulai("wait are you shaking") - .22
T_DINGIN = mulai("i'm cold") - .16
T_TAHU = mulai("you have no powers") - .16
T_AYUN = NAIK0 + .02                                                           # ayunan terakhir, gerak lambat
T_JARI = mulai("time's up") - .20                                              # satu jari menahan kapak
T_KOSONG, T_PENUH = T_PADAM + 1.0, T_JARI - .02
# sesudah aksi kedua
T_LAYANG = mulai("you were bluffing the whole time") - .30
T_SANTAI = mulai("pretty much") - .18
T_JAUH = mulai("then i'll be back next year") - .16
T_JANGAN = mulai("please don't") - .16
T_TUTUP = akhir("please don't") + .30                                          # setahun berkelebat, lalu kembali ke awal
