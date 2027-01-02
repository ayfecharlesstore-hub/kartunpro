"""Titik ukur untuk pemeriksaan (senjata.py dan kerja/genggam.py); tidak mengubah gambar. Nama fungsinya mengikuti yang dikenal senjata.py."""
import sys
from collections import deque

HIDUP = deque(maxlen=600) if sys.argv and sys.argv[0].endswith(("senjata.py", "genggam.py")) else None      # hanya saat diperiksa: tahan mesh supaya nomornya tidak terpakai ulang
CATAT = None                                                                   # diisi daftar oleh pemeriksa genggaman


def tongkat(m, a, D, T=0, L=(1.0, 2.0), gambar=None):
    """Benda bergagang: a = genggaman, D = arah, L = panjang ke belakang dan ke depan."""
    if HIDUP is not None:
        HIDUP.append(m)
    if CATAT is not None and hasattr(m, "v"):
        CATAT.append(("alat", id(m), a, D, L))
    return gambar()


def _kepala(m, c, H, gambar=None):
    """Kepala tokoh: c = pusat, H sudah dikalikan jari-jari / 0,49."""
    if HIDUP is not None:
        HIDUP.append(m)
    return gambar()


def catat(jenis, m, n0, *isi):
    if CATAT is not None and hasattr(m, "v"):
        CATAT.append((jenis, id(m), m.v[n0:], *isi))
