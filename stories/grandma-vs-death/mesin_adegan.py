# Dibaca scene.py: merekam pose per adegan supaya geraknya halus, rana, efek, dan bayangan rumah.
def _ngebut(s, akhir):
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
    _c, _r = _ngebut(_s, _b)
    object.__setattr__(_s, "fast", tuple(_s.fast) + CEPAT.get(_s.name, ()) + _c)
    object.__setattr__(_s, "rush", tuple(_s.rush) + KENCANG.get(_s.name, ()) + _r)
_GAMBAR = {n: f for n, f in list(globals().items()) if callable(f) and n not in NYATA and n not in {s.name for s in SHOTS} and getattr(f, "__code__", None) is not None and f.__code__.co_varnames[:1] == ("m",)}


def _rekam_isi(f):
    def isi(m, t):
        globals().update({n: (lambda *a, **k: None) for n in _GAMBAR})
        try:
            f(m, t)
        finally:
            globals().update(_GAMBAR)
    return isi


BUKA = 1.7


def _rana(t):
    f = round(t * 30) / 30
    return f + (t - f) * BUKA if f > 0 else 0.0


_AWAL = {s.name: s.start for s in SHOTS}
_AKHIR = {s.name: b for s, b in zip(SHOTS, [x.start for x in SHOTS[1:]] + [LAMA])}


def _jam(n, t):
    """Detik video -> detik adegan; penutup memakai adegan pintu dengan detik negatif."""
    return t - LAMA if n == "pintu2" else waktu(n, t)


def _rentang(n):
    c = [_jam(n, x) for x in np.linspace(_AWAL[n], _AKHIR[n], 300)]
    return min(c) - .06, max(c) + .06


def animate(m, t):
    m.batas_bayang = None
    DEBU_KINI.clear()
    TV[0] = _rana(t) - (LAMA if m.shot == "pintu2" else 0)
    n = m.shot
    if n in ("pintu", "pintu2"):
        HL.siapkan("pintu", _rekam_isi(pintu), _rentang("pintu2")[0], _rentang("pintu")[1])
        pintu(m, _jam(n, _rana(t)))
    else:
        HL.siapkan(n, _rekam_isi(globals()[n]), *_rentang(n))
        globals()[n](m, _jam(n, _rana(t)))


def _efek(t, eye):
    s = [s for s in SHOTS if s.start <= max(t, 0) + 1e-6][-1].name
    d = [x for k, (c, u, r, q) in enumerate(DEBU_KINI) for x in X.debu_(c, u, r, TV[0], k, WARNA_DEBU, 2 * q)]
    return d + (EFEK[s](_jam(s, max(_rana(t), 0)), eye) if s in EFEK else [])


X.pasang(_efek)
scene = Scene(length=LAMA, fps=30, music=0.0, audio_start=0, shots=SHOTS, world=Rm.dunia, animate=animate, cast=tuple(K_.SPEC.values()), signs=(desa.TEKS, "INN", "TEA"), shader=Path(__file__).with_name("bahan.glsl").read_text(encoding="utf-8"), cues=[])
