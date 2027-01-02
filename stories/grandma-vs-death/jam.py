"""Detik semua kejadian; kalimat dibaca dari urutan_waktu.json."""
import json
from pathlib import Path

_u = json.loads(Path(__file__).with_name("urutan_waktu.json").read_text())
LAMA = _u["lama"]
KAL = [(q[0], q[1], q[2], q[3]) for q in _u["kalimat"]]
U = {q[3]: q for q in KAL}
B = 60 / 130
T_KETUK = (.30, .62, .94)
T_BUKA = 2.20
T_DALAM = 9.16
T_LEMPAR = 13.35
A0 = 14.05                                                                     # aksi 1
T_TEBAS1, T_TANGKIS, T_TENDANG, T_ANGKAT, T_JEBOL = 14.75, 15.70, 16.75, 17.75, 18.25
T_PAKU = 21.55                                                                 # jubah Death terpaku ke cerobong
C0 = 35.0                                                                      # aksi 2
T_RAKSASA, T_GENGGAM, T_LARI, T_SAPU, T_JERAT, T_TARIK = 36.6, 38.4, 39.3, 40.55, 43.0, 45.3
T_BALIK = 47.35
T_MAKAN = 52.42
T_PINTU2 = 56.80
