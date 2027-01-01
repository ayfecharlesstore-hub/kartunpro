"""Bayangan Zems: bentuk, baju, dan rambut yang persis sama, tetapi ungu kehitaman, bermata putih, bergaris tepi ungu. Digambar dengan kode Zems sendiri lalu bahannya diganti."""
from math import cos, pi, sin

import halus as HL
import numpy as np
import tetap as TP
import tokoh as K
from engine.core import Mesh, V, eye3, rot, unit
from gurun import BY_BADAN, BY_TEPI, BY_TERANG, UNGU_C, tinggi
from tetap import CAHAYA

MODE = [False]
LARUT = [0.0]
RATA = [None]                                                                  # (pusat, arah) bila bayangan masih rebah di pasir
_wajah0 = K.wajah


def _wajah(m, k, H, nama, T, buka=0.0, senyum=0.0, mata=1.0, alis=0.0, marah=0.0, sedih=0.0, lirik=(0, 0), tawa=0.0, **_):
    """Wajah bayangan: dua mata putih dan mulut putih. marah memiringkan sisi atas mata, sedih memiringkannya ke arah sebaliknya."""
    if not MODE[0] or nama != "zems":
        return _wajah0(m, k, H, nama, T, buka=buka, senyum=senyum, mata=mata, alis=alis, marah=marah, sedih=sedih, lirik=lirik, tawa=tawa, **_)
    M = K.Muka(m, k, H, K.SPEC["zems"].ratio)
    u = (T + 1.7) % 2.7
    if u < .12 and tawa < .3:
        mata = mata * abs(u / .06 - 1) ** .7
    for d in (-1, 1):
        cx, cy = .155 * d + .02 * lirik[0], -.005 + .02 * lirik[1]
        if tawa > .5:                                                          # tertawa: mata melengkung
            M.garis([(cx + .082 * a, cy + .050 - .095 * a * a) for a in np.linspace(-1, 1, 7)], .026, BY_TERANG, 1.0, .03)
            continue
        h = .104 * mata
        s = np.linspace(0, 2 * pi, 33)[None]
        r = np.array([.0, .5, .82, 1.0])[:, None]
        x, y = r * .100 * np.sin(s), r * np.cos(s) * h * 1.05
        batas = h * (.95 - .62 * abs(marah) - .50 * abs(sedih)) + (.62 * marah - .75 * sedih) * x * d * 1.15        # kelopak lurus
        y = np.minimum(y, batas)
        p = K.muka(cx + x, cy + y, K.SPEC["zems"].ratio, .030) @ H.T + k
        m.add(p, BY_TERANG, .9, np.broadcast_to(H @ unit(V(-.1, .35, 1)), p.shape))
    b = float(np.clip(buka, 0, 1.2))
    w = .135 + .035 * senyum - .02 * b
    if b > .06 or tawa > .5:                                                   # mulut terbuka: putih, dengan celah gelap di tengah tidak perlu
        x = np.linspace(-1, 1, 15)
        atas_ = -.205 + .035 * senyum * x * x - .012
        bawah_ = atas_ - (.030 + .135 * max(b, .5 * (tawa > .5))) * np.sqrt(np.maximum(0, 1 - x * x)) - .004
        q = np.stack([np.stack((w * x, atas_ + (bawah_ - atas_) * v), 1) for v in np.linspace(0, 1, 5)])
        p = K.muka(q[..., 0], q[..., 1], K.SPEC["zems"].ratio, .030) @ H.T + k
        p = p[::-1]
        m.add(p, BY_TERANG, .9, np.broadcast_to(H @ unit(V(-.1, .2, 1)), p.shape), None, False)
    else:
        M.garis([(w * a, -.225 + (.055 * senyum - .050 * sedih) * (a * a - .4)) for a in np.linspace(-1, 1, 9)], .013, BY_TERANG, .9, .026)


K.wajah = _wajah


class Gelap(Mesh):
    """Mesh yang mengganti semua bahan menjadi bahan bayangan."""

    def __init__(s, m, larut=0.0):
        super().__init__()
        s.eye, s.uniforms, s.materials, s.air = m.eye, m.uniforms, m.materials, None
        s.larut = larut

    def salin(s, m, o=V(0, 0, 0), R=eye3, skala=1.0, rata=None, tepi=True):
        """Masukkan ke mesh m. rata(p) = pemetaan titik (untuk bayangan yang rebah)."""
        for v, i in zip(s.v, s.i):
            q = np.array(v, "f4")
            k = np.rint(q[:, 9]).astype(int)
            terang, garis, biru = k == BY_TERANG, k == 3, k == CAHAYA
            q[:, :3] = (q[:, :3] * skala) @ np.asarray(R).T + o
            q[:, 3:6] = q[:, 3:6] @ np.asarray(R).T
            if rata is not None:
                q[:, :3], q[:, 3:6] = rata(q[:, :3], q[:, 3:6], terang)
            q[:, 9] = np.where(terang, BY_TERANG, np.where(garis, BY_TEPI if tepi else BY_BADAN, np.where(biru, UNGU_C, BY_BADAN)))
            q[:, 10] = np.where(terang, q[:, 10], np.where(biru, np.clip(.25 + .5 * q[:, 10], 0, 1), s.larut))
            m.v.append(q)
            m.i.append(i + m.count)
        m.count += s.count


def gambar(m, f, larut=0.0, o=V(0, 0, 0), R=eye3, skala=1.0, rata=None, tepi=True):
    """Jalankan f(mesh) sebagai bayangan. Saat merekam gerak, f tetap dijalankan supaya posenya tercatat."""
    R = np.asarray(R, float)
    if HL.merekam():
        return f(m)
    g = Gelap(m, larut)
    g.eye = R.T @ (np.asarray(m.eye, float) - o) / skala
    MODE[0] = True
    try:
        hasil = f(g)
    finally:
        MODE[0] = False
    g.salin(m, np.asarray(o, float), R, skala, rata, tepi)
    return hasil


def kupas(pusat, arah, a=0.0, panjang=3.2, mundur=1.35):
    """Pemetaan tubuh tegak (koordinat sendiri, menghadap +z) menjadi bayangan di pasir (a = 0) yang mengelupas sampai berdiri (a = 1) di belakang pusat."""
    d = unit(V(arah[0], 0, arah[2]))
    x = np.cross(V(0, 1, 0), -d)
    h = np.linspace(-.3, 5.0, 107)
    u = np.clip(a * 1.75 - .75 * np.clip(h, 0, 3.4) / 3.4, 0, 1)
    phi = .5 * pi * u * u * (3 - 2 * u) + .30 * np.sin(pi * np.clip(a, 0, 1)) * np.clip(h / 3.4, 0, 1)
    L = panjang + (1 - panjang) * np.clip(a * 1.25, 0, 1)
    n0 = np.argmin(np.abs(h))
    jd, jy = (np.concatenate(([0], np.cumsum(.5 * (q[1:] + q[:-1]) * np.diff(h)))) for q in (L * np.cos(phi), L * np.sin(phi)))
    jd, jy = jd - jd[n0], jy - jy[n0]
    c = np.asarray(pusat, float) + d * mundur * float(np.clip(a, 0, 1))
    th = float(np.clip(1.3 * a, 0, 1))

    def f(p, n, terang):
        hh = np.clip(p[:, 1], h[0], h[-1])
        D, Y, F = (np.interp(hh, h, q) for q in (jd, jy, phi))
        N = np.cos(F)[:, None] * V(0, 1, 0) - np.sin(F)[:, None] * d
        U = np.sin(F)[:, None] * V(0, 1, 0) + np.cos(F)[:, None] * d
        out = c + p[:, :1] * x + D[:, None] * d + Y[:, None] * V(0, 1, 0) + (p[:, 2:3] * th) * N
        if a < .999:
            g = tinggi(out[:, 0], out[:, 2])
            lantai = g + .045 + np.where(terang, .02, 0) + .012 * np.clip(p[:, 2], -.5, .6)
            out[:, 1] = np.maximum(out[:, 1] + (1 - th) * g, lantai)
        nn = n[:, :1] * x + n[:, 1:2] * U + n[:, 2:3] * N
        return out, nn
    return f


__all__ = [n for n in dir() if not n.startswith("__")]
