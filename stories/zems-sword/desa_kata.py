"""Papan nama cerita ini."""
import desa
desa.KATA = ("DUMPLINGS", "KRALL'S", "EXTRA SAUCE", "BAKERY", "INN", "FISH")
desa.TEKS = desa.JARAK.join(desa.KATA)
desa.letak.cache_clear()
