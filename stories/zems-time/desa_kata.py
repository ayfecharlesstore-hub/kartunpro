"""Papan nama cerita ini."""
import desa
desa.KATA = ("CLOCKS", "INN", "BAKERY", "TEA")
desa.TEKS = desa.JARAK.join(desa.KATA)
desa.letak.cache_clear()
