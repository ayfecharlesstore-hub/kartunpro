# Dibaca oleh scene.py: merekam pose per adegan, rana, dan efek.
_T0 = SHOTS[0].start
if _T0 > 0:                                                                    # selama adegan pembuka belum ada, isi dengan adegan pertama yang tersedia
    SHOTS.insert(0, bidik("kosong", [(0, (0, 2, 9), (0, 3, 0), 50), (1, (0, 2, 9), (0, 3, 0), 50)]))
    kosong = lambda m, T: None


def _ngebut(s, akhir):
    """Rentang detik saat gambar bergeser cepat karena kamera, supaya kaburnya dicuplik rapat."""
    t = np.arange(s.start, akhir, 1 / 30)
    if len(t) < 2:
        return [(), ()]
    x = s.spline(t)
    arah = x[:, 3:6] / np.linalg.norm(x[:, 3:6], axis=1)[:, None]
    v = np.linalg.norm(np.diff(x[:, :3], axis=0), axis=1) * 30 / x[:-1, 6] + np.linalg.norm(np.diff(arah, axis=0), axis=1) * 30
    hasil = []
    for batas in (.45, 2.2):
        h = []
        for i in np.where(v > batas)[0]:
            if h and t[i] - h[-1][1] < .12:
                h[-1][1] = t[i] + .05
            else:
                h.append([t[i] - .05, t[i] + .05])
        hasil.append(tuple((float(a), float(b)) for a, b in h))
    return hasil


for _s, _b in zip(SHOTS, [x.start for x in SHOTS[1:]] + [LAMA]):
    if _s.name != "kosong":
        _c, _r = _ngebut(_s, _b)
        object.__setattr__(_s, "fast", tuple(_s.fast) + globals().get("_CEPAT", {}).get(_s.name, ()) + _c)
        object.__setattr__(_s, "rush", tuple(_s.rush) + globals().get("_KENCANG", {}).get(_s.name, ()) + _r)
ISI = {s.name: globals()[induk(s.name)] for s in SHOTS}
_NYATA = {"tampil"} | set(globals().get("NYATA", ())) | {induk(s.name) for s in SHOTS}
_GAMBAR = {n: f for n, f in list(globals().items()) if callable(f) and n not in _NYATA and getattr(f, "__code__", None) is not None and f.__code__.co_varnames[:1] == ("m",)}


_satu_asli = Pj.satu


def _diam(m, *a, **k):
    """Saat merekam: prajurit hanya dihitung bila letak senjatanya dibutuhkan."""
    return _satu_asli(m, *a, **k) if getattr(m, "hitung", False) else (V(0, 0, 0), [V(0, 0, 0)] * 2, V(0, 1, 0))


def _rekam_isi(f):
    """Jalankan adegan tanpa menggambar latar dan efeknya, cukup untuk merekam pose."""
    def isi(m, t):
        globals().update({n: (lambda *a, **k: None) for n in _GAMBAR})
        asli = {n: getattr(Pj, n) for n in ("satu", "pasukan")}
        for n in asli:
            setattr(Pj, n, _diam)
        try:
            f(m, t)
        finally:
            globals().update(_GAMBAR)
            for n, g_ in asli.items():
                setattr(Pj, n, g_)
    return isi


BUKA = 1.7                                                                     # bukaan rana: gerak cepat dan sedang jadi lebih mengalir di 30 gambar per detik


def _rana(t):
    f = round(t * 30) / 30
    return f + (t - f) * BUKA if f > 0 else 0.0                                # gambar pertama tajam karena menjadi sampul


_BATAS = []
for _s in SHOTS:
    if not _BATAS or _BATAS[-1][1] != induk(_s.name):
        _BATAS.append((_s.start, induk(_s.name)))
_AWAL = {n: a for a, n in _BATAS}
_AKHIR = {n: b for (a, n), (b, _) in zip(_BATAS, _BATAS[1:] + [(LAMA, "")])}


def _putar(t):
    """Detik video -> detik adegan: penutup memakai adegan pembuka dengan detik negatif, jadi keduanya satu gerakan."""
    return t - LAMA if t > SHOTS[-1].start - .2 and _BATAS[-1][1] == "awal" and t > 30 else t


def animate(m, t):
    if m.shot == SHOTS[-1].name and m.shot.startswith("awal"):
        HL.siapkan("awal", _rekam_isi(awal), -2.3, 4.6)
        return awal(m, _rana(t) - LAMA)
    n = induk(m.shot)
    if n == "awal":
        HL.siapkan("awal", _rekam_isi(awal), -2.3, 4.6)
        return awal(m, _rana(t))
    HL.siapkan(n, _rekam_isi(ISI[m.shot]), waktu(n, _AWAL[n]), waktu(n, min(_AKHIR[n], _AWAL[n] + 20)))
    ISI[m.shot](m, waktu(n, _rana(t)))


def _efek(t, eye):
    n = [b for a, b in _BATAS if a <= max(t, 0) + 1e-6][-1]
    if n == "awal":
        t = _rana(t)
        return e_awal(t - LAMA if t > 30 else t, eye)
    t = _rana(t)
    return EFEK[n](waktu(n, max(t, 0)), eye) if n in EFEK else []


X.pasang(_efek)
scene = Scene(length=LAMA, fps=30, music=0.0, audio_start=0, shots=SHOTS, world=G_.dunia, animate=animate, cast=tuple(K_.SPEC.values()), signs=(desa.TEKS, "INN", "BAKERY"), shader=Path(__file__).with_name("bahan.glsl").read_text(encoding="utf-8"), cues=[])
