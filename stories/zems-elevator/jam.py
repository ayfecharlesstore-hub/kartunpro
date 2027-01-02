"""Jam cerita: semua detik penting, dipakai gambar dan efek suara. Detik kalimat dan musik dibaca dari urutan_waktu.json."""
import json
from pathlib import Path

B = 60 / 130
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
T_KILAS, T_MENARA = 1.50, 2.08                                                 # kilasan: tinju bertemu, lalu puncak menara meledak
T_SEPI = akhir("these two are about to destroy this tower") + .10
T_TANYA = mulai("which floor") - .18
T_SERATUS = mulai("one hundred") - .12
T_LANTAIKU = mulai("that's my floor") - .18
T_TAHU = mulai("i know") - .14
T_OH = mulai("oh you're zems") - .20
T_ANGKA = akhir("oh you're zems") + .12                                        # papan angka: 11, 12, 13
T_TIDAK = mulai("no not floor thirteen") - .10
T_BUKA = akhir("no not floor thirteen") - .05                                  # pintu lantai 13 mulai terbuka
T_MILIKMU = mulai("your monsters") - .16
T_BENCI = mulai("they hate me") - .14
# sesudah aksi 1
T_TUTUP1 = F1                                                                  # kedua pintu tertutup
T_SEDIH = mulai("nobody ever shares my elevator") - .30
T_HERAN = mulai("i wonder why") - .16
T_PUTUS = mulai("the cable") - .42                                             # kabel putus
T_KABEL = mulai("the cable") - .14
T_MELAYANG = akhir("the cable") + .14
T_TAHAN = mulai("hold on") - .22
# sesudah aksi 2
T_TAKHTA = G1 + .42                                                            # pintu lantai 100 terbuka
T_SIAP = mulai("ready") - .20
T_LAHIR = mulai("i was born ready") - .12
T_LARI = akhir("i was born ready") + .06
T_TINJU = T_LARI + .38                                                         # kedua tinju bertemu
T_RETAK = T_TINJU + .36                                                        # sunyi, lantai retak, keduanya melihat ke bawah
T_JEBOL = T_RETAK + .62
T_DARAT = mulai("stairs") - .34                                                # mendarat di lantai 1
T_TANGGA = mulai("stairs") - .14
T_KELUH = mulai("it's a hundred floors") - .16
T_PULANG = akhir("it's a hundred floors") + .10                                # di dalam lift yang sama lagi
if __name__ == "__main__":
    for k, v in list(globals().items()):
        if k.startswith("T_") or k in ("F0", "F1", "G0", "G1", "LAMA"):
            print(k, round(v, 3))
