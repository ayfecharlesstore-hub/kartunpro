"""Papan nama cerita ini."""
import desa
desa.KATA = ("MITTENS", "WOOL", "INN", "BAKERY", "TEA", "SKATES")
desa.TEKS = desa.JARAK.join(desa.KATA)
desa.letak.cache_clear()
