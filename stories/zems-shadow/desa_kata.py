"""Papan nama cerita ini."""
import desa
desa.KATA = ("SAND", "INN", "TEA", "SUN")
desa.TEKS = desa.JARAK.join(desa.KATA)
desa.letak.cache_clear()
