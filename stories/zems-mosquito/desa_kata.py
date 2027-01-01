"""Papan nama cerita ini."""
import desa
desa.KATA = ("BRASK", "INN", "TEA", "SEA")
desa.TEKS = desa.JARAK.join(desa.KATA)
desa.letak.cache_clear()
