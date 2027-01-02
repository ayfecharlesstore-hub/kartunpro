"""Tulisan cerita ini: rambu, papan stasiun, dan papan tujuan kereta."""
import desa
desa.KATA = ("STOP", "LAST TRAIN", "NOT IN SERVICE")
desa.TEKS = desa.JARAK.join(desa.KATA)
desa.letak.cache_clear()
