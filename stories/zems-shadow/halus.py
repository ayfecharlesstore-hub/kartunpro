"""Gerak halus untuk semua tokoh. Pose tulisan tangan di scene.py direkam dulu per adegan, lalu disaring:
ancang-ancang sebelum gerak, sedikit kelewatan lalu mengendap, badan ikut lengan, kepala dan rambut menyusul, berat badan berpindah, telapak kaki benar-benar melangkah.
Semuanya fungsi waktu murni, jadi potongan video yang dirender terpisah tetap menyambung."""
from math import cos, pi, sin

import numpy as np
from engine.core import Mesh, V, rot
from scipy.ndimage import gaussian_filter1d

DT, SISI = 1 / 60, .30                                                         # rekaman 60 per detik, dengan sedikit waktu di luar kedua ujung adegan
AKTIF = True                                                                   # False = pose asli, untuk perbandingan
KEJUT = {}                                                                     # adegan -> [(detik cerita, kuat)]: seluruh badan tersentak oleh kejadian besar
PEGANG = {}                                                                    # adegan -> detik cerita saat tangan raksasa harus tepat di tempat aslinya
_rekam, _jejak, _ini = None, {}, [None]
ISTIRAHAT = np.array([[-.50, 1.42, .16], [.50, 1.42, .16]])


def _g(x, s):
    return gaussian_filter1d(x, s / DT, axis=0, mode="nearest", truncate=4) if s > 0 else x


def _ganjil(x, n):
    """Perpanjang kedua ujung dengan pantulan ganjil supaya kecepatannya tidak putus."""
    n = min(n, len(x) - 1)
    return np.concatenate((2 * x[:1] - x[n:0:-1], x, 2 * x[-1:] - x[-2:-n - 2:-1])), n


def saring(x, s, A=0.0, s2=.10):
    """Halus + saringan kartun: dikurangi kelengkungannya sendiri, sehingga ada ancang-ancang dan gerak lanjutan."""
    x = np.asarray(x, float)
    if len(x) < 4:
        return x
    y, n = _ganjil(x, int(.6 / DT))
    h = _g(y, s)
    if A:
        c = (_g(y, s2 * 1.12) - _g(y, s2 / 1.12)) / .25                        # = s2^2 * turunan kedua
        h = h - A * c
    return h[n:n + len(x)]


def geser(x, d):
    """x(t + d); d > 0 = lebih dulu."""
    i = np.clip(np.arange(len(x)) + d / DT, 0, len(x) - 1.001)
    j = i.astype(int)
    f = (i - j).reshape((-1,) + (1,) * (x.ndim - 1))
    return x[j] * (1 - f) + x[j + 1] * f if len(x) > 1 else x


def laju(x):
    return np.gradient(x, DT, axis=0) if len(x) > 2 else 0 * x


class Bisu(Mesh):
    """Mesh yang tidak menggambar; dipakai saat merekam."""
    eye = V(0, 3, 10)
    shot = ""

    def __init__(self):
        super().__init__()
        self.uniforms, self.air = {}, None

    def add(self, *a, **k):
        pass

    box = rod = ball = shape = leg = add


def merekam():
    return _rekam is not None


def siapkan(adegan, isi, a, b):
    """Rekam satu adegan dari waktu cerita a sampai b, sekali saja."""
    _ini[0] = adegan
    if not AKTIF or adegan in _jejak:
        return
    global _rekam
    T = np.arange(a - SISI, b + SISI + DT, DT)
    R = {}
    for i, t in enumerate(T):
        _rekam = (R, i)
        try:
            isi(Bisu(), float(t))
        finally:
            _rekam = None
    J = {}
    for id_, d in R.items():
        i = np.array(sorted(d))
        for k in np.split(i, np.where(np.diff(i) > 1)[0] + 1):                 # tokoh bisa muncul hanya di sebagian adegan
            kolom = {n: np.array([d[j][n] for j in k], float) for n in d[k[0]] if n[0] != "_"}
            J.setdefault(id_, []).append((T[k], (_raksasa if d[k[0]]["_jenis"] == "r" else _berskala)(kolom, T[k], id_, adegan)))
    _jejak[adegan] = J


def _ambil(id_, T):
    for t, h in _jejak.get(_ini[0], {}).get(id_, ()):
        if t[0] - DT <= T <= t[-1] + DT:
            x = np.clip((T - t[0]) / DT, 0, len(t) - 1.001) if len(t) > 1 else 0
            i = int(x)
            f = x - i
            return {n: v[i] * (1 - f) + v[min(i + 1, len(v) - 1)] * f for n, v in h.items()}


def catat(id_, jenis, **k):
    R, i = _rekam
    R.setdefault(id_, {})[i] = dict(k, _jenis=jenis)


# ------------------------------------------------------------ tokoh kecil
def _langkah(o, yaw, T):
    """Telapak kaki: tetap di tempat sampai sasarannya bergeser, lalu melangkah bergantian. Hanya bila adegan tidak mengatur kaki sendiri."""
    n = len(T)
    A = np.array([rot(y) for y in yaw])
    s = np.stack([o + A @ V(.194 * d, 0, .056 * d) for d in (-1, 1)], 1)       # sasaran
    p, h, w = s.copy(), np.repeat(yaw[:, None], 2, 1), np.zeros((n, 2))
    kini, arah = s[0].copy(), np.array([yaw[0], yaw[0]])
    L = max(2, int(.20 / DT))
    sibuk, giliran = -1, 0
    i = 0
    mulai = [None, None]
    while i < n:
        if sibuk < i:
            m = min(n - 1, i + L)
            gap = [np.linalg.norm(s[m, d, [0, 2]] - kini[d, [0, 2]]) + .20 * abs(yaw[m] - arah[d]) for d in (0, 1)]
            d = giliran if gap[giliran] > .05 else 1 - giliran
            if gap[d] > .05:
                mulai[d] = (i, m, kini[d].copy(), arah[d], s[m, d].copy(), yaw[m])
                kini[d], arah[d] = s[m, d].copy(), yaw[m]
                sibuk, giliran = i + int(.62 * L), 1 - d
        for d in (0, 1):
            q = mulai[d]
            if q and i <= q[1]:
                u = (i - q[0]) / max(1, q[1] - q[0])
                e = u * u * (3 - 2 * u)
                p[i, d] = q[2] + (q[4] - q[2]) * e + V(0, .16 * sin(pi * u) * min(1, 2 * np.linalg.norm(q[4] - q[2]) + .5 * abs(q[5] - q[3])), 0)
                h[i, d], w[i, d] = q[3] + (q[5] - q[3]) * e, sin(pi * u)
            else:
                p[i, d], h[i, d] = kini[d], arah[d]
        i += 1
    udara = np.clip(np.abs(o[:, 1] - np.median(o[:, 1])) / .05, 0, 1)[:, None]       # sedang melompat: kaki ikut badan
    p = p * (1 - udara[:, :, None]) + s * udara[:, :, None]
    return p, h, np.maximum(w, udara)


def _berskala(k, T, id_, adegan):
    """Tokoh kecil dihaluskan seolah berukuran penuh, lalu hasilnya dikecilkan lagi; dengan begitu irama dan ayunannya sama wajarnya."""
    s = float(k.pop("skala")[0]) if "skala" in k else 1.0
    niat = k.pop("niat", None)
    for n in ("o", "g", "feet"):
        k[n] = k[n] / s
    h = _orang(k, T, id_, adegan)
    for n in ("o", "dasar", "g", "lok", "kaki"):
        h[n] = h[n] * s
    if niat is not None:
        h["niat"] = np.clip(_g(niat, .05), 0, 1)
    return h


def _orang(k, T, id_, adegan):
    n = len(T)
    r = (sum(map(ord, id_)) % 7) / 7
    for t0, kuat in KEJUT.get(adegan, ()) if k["mentah"].max() < .5 else ():
        x = T - t0 - .02 - .05 * r                                             # tiap tokoh terkejut sedikit berbeda waktunya
        e = kuat * np.where(x > 0, (1 - np.exp(-np.maximum(x, 0) / .045)) * np.exp(-np.maximum(x, 0) / (.24 + .10 * r)), 0)
        k["bob"] = k["bob"] - .30 * e
        k["lean"] = k["lean"] - .20 * e
        k["turn"] = k["turn"] + (.16 if r > .5 else -.16) * e
        if k["dunia"].min() < .5:
            A = np.array([rot(y) for y in k["yaw"]])
            for i, d in ((0, -1), (1, 1)):
                k["g"][:, i] += np.einsum("nij,j->ni", A, V(.16 * d, .34 + .08 * d * (r - .5), .05)) * e[:, None]
    o, yaw = k["o"], np.unwrap(k["yaw"][:, None], axis=0)[:, 0]
    A = np.array([rot(y) for y in yaw])
    dunia, mentah = k["dunia"].min() > .5, k["mentah"].max() > .5
    lok = np.einsum("nji,nkj->nki", A, k["g"] - o[:, None])                    # tangan dalam koordinat tokoh
    f = (sum(map(ord, id_.rstrip("0123456789"))) * .77) % 6.28                                      # tiap tokoh punya irama sendiri
    vo = np.linalg.norm(_g(laju(o), .08), axis=1)
    diam = np.exp(-(vo / .7) ** 2) * (0 if mentah else 1)
    O = o if mentah else saring(o, .045, .35, .09)
    Y = saring(yaw, .055, .35, .10)
    AY = np.array([rot(y) for y in Y])
    # tangan: naik-turunnya tepat waktu, mendatarnya sedikit menyusul, jadi lintasannya melengkung
    if dunia:
        G = geser(saring(k["g"], .026, .22, .07), .034)
        kh = np.einsum("nji,nkj->nki", A, G - O[:, None])
    else:
        kh = geser(saring(lok, .030, .34, .085), .034)
        xz = geser(saring(lok, .045, .34, .10), -.006)
        kh[:, :, 0], kh[:, :, 2] = xz[:, :, 0], xz[:, :, 2]
        v = np.linalg.norm(_g(laju(lok), .08), axis=2)
        santai = (np.exp(-(v / .5) ** 2) * diam[:, None])[:, :, None]
        for i in (0, 1):
            kh[:, i] += santai[:, i] * np.stack((.018 * np.sin(1.7 * T + f + 2 * i), .026 * np.sin(2.3 * T + f + 1.1 * i), .022 * np.sin(1.3 * T + 2 * f + i)), 1)
        G = O[:, None] + np.einsum("nij,nkj->nki", AY, kh)
    # badan ikut lengan
    q = np.clip(lok - ISTIRAHAT, -1.6, 1.8)
    q = q - .80 * q.mean(0)                                                    # sikap diam mengikuti susunan gambar yang sudah disetujui; yang ditambah terutama geraknya
    qh, qb = saring(geser(q, .035), .055, .5, .11), _g(q, .30)
    beda = qh[:, 0] - qh[:, 1]                                                 # tangan kanan dikurangi tangan kiri
    rata = qh.mean(1)
    pukul = (qh - qb).mean(1)[:, 1]                                            # ayunan cepat saja
    s1, s2 = np.sin(1.55 * T + f), np.sin(2.61 * T + 1.7 * f)
    goyang = diam * (.068 * s1 + .030 * s2)                                    # berat badan pindah dari kaki ke kaki
    miring = np.clip(-.125 * beda[:, 1], -.20, .20) + .55 * goyang
    puntir = np.clip(.20 * beda[:, 2], -.30, .30) + diam * .05 * np.sin(1.15 * T + 2 * f)
    pinggul = .75 * miring * 1.0 + goyang
    vl = np.einsum("nji,nj->ni", AY, _g(laju(o), .07))                         # condong menurut percepatan
    al = laju(_g(vl, .05))
    lean = saring(k["lean"], .05, .45, .10) - .055 * rata[:, 1] - .36 * pukul + .035 * rata[:, 2] + diam * .018 * np.sin(1.9 * T + f) + (0 if mentah else 1) * np.clip(.012 * al[:, 2], -.14, .14)
    bank = saring(k["bank"], .05, .40, .10) + miring + (0 if mentah else 1) * np.clip(-.012 * al[:, 0], -.12, .12)
    bob = saring(k["bob"], .040, .45, .09) + diam * (-.035 + .016 * np.sin(1.9 * T + f + .8)) + .30 * np.clip(pukul, -.55, .45) - .10 * np.abs(miring) - .10 * np.clip(np.abs(laju(Y)) / 6, 0, 1)
    turn = geser(saring(k["turn"], .05, .35, .10), 0) + np.clip(.75 * (geser(Y, .09) - Y), -.5, .5) - .85 * puntir + diam * .05 * np.sin(.9 * T + 3 * f)
    nod = geser(saring(k["nod"], .05, .40, .10), -.02) - .28 * geser(_g(pukul, .03), -.05) + diam * .025 * np.sin(1.37 * T + f)
    P = O + np.einsum("nij,nj->ni", AY, np.stack((pinggul, 0 * T, -.35 * np.clip(lean, -.3, .3) * (0 if mentah else 1)), 1))
    if k["kaki"].max() > .5:
        kaki, hadap, ayun_ = k["feet"], np.repeat(yaw[:, None], 2, 1), np.zeros((n, 2))
    else:
        kaki, hadap, ayun_ = _langkah(o, yaw, T)
    # rambut, topi, tali: tertinggal di belakang kepala lalu memantul
    B = np.stack((-np.sin(bank), np.zeros(n), np.sin(lean)), 1) * 1.5
    kepala = P + np.einsum("nij,nj->ni", AY, B) + V(0, 1, 0) * bob[:, None]
    seret = geser(saring(kepala, .05, .9, .12), -.075) - kepala
    seret = np.einsum("nji,nj->ni", AY, seret)
    seret[:, 0] += .30 * (geser(Y + turn, -.07) - (Y + turn))
    seret *= np.minimum(1, .30 / np.maximum(1e-6, np.linalg.norm(seret, axis=1)))[:, None]
    # pergelangan tertinggal saat tangan bergerak cepat
    vg = _g(laju(G if not mentah else kh), .02)
    tarik = -.050 * vg * np.minimum(1, 9 / np.maximum(1e-6, np.linalg.norm(vg, axis=2)))[:, :, None]
    if mentah:
        tarik = np.einsum("nij,nkj->nki", AY, tarik)
    return dict(o=P, dasar=O, yaw=Y + puntir, hadap0=Y, g=G, lok=kh, lean=lean, bank=bank, bob=bob, turn=turn, nod=nod, kaki=kaki, hadap=hadap, hadap_ayun=ayun_, seret=seret, arah=saring(k["arah"], .035, .30, .08) + tarik, telapak=saring(k["telapak"], .05), jari=np.clip(saring(k["jari"], .022, .20, .06), 0, 1.08), kaki_ada=k["kaki"])


# ------------------------------------------------------------ raksasa
def _raksasa(k, T, id_, adegan):
    n, s = len(T), k["s"][0]
    diam = np.exp(-(np.linalg.norm(_g(laju(k["o"]), .1), axis=1) / (.8 * s)) ** 2)
    g = k["g"]
    G = saring(g, .055, .42, .13)
    xz = geser(saring(g, .07, .42, .14), -.035)
    G[:, :, 0], G[:, :, 2] = xz[:, :, 0], xz[:, :, 2]
    v = np.linalg.norm(_g(laju(g), .10), axis=2) / s
    santai = (np.exp(-(v / .5) ** 2) * diam[:, None])[:, :, None]
    for i in (0, 1):
        G[:, i] += s * santai[:, i] * np.stack((.050 * np.sin(1.3 * T + 2 * i), .085 * np.sin(1.75 * T + 1.3 * i), .045 * np.sin(1.05 * T + i)), 1)
    w = np.zeros(n)
    for p in PEGANG.get(adegan, ()):
        w = np.maximum(w, np.exp(-((T - p) / .07) ** 2))
    G = G * (1 - w[:, None, None]) + g * w[:, None, None]
    bl = saring(k["bilah"], .05, .30, .10) * (1 - w[:, None]) + k["bilah"] * w[:, None]
    A = np.array([rot(y) for y in k["yaw"]])
    q = np.einsum("nji,nkj->nki", A, g - k["o"][:, None]) / s
    qh = saring(geser(q, .06), .08, .5, .15)
    beda, rata = qh[:, 0] - qh[:, 1], qh.mean(1)
    cepat = (qh - _g(q, .40)).mean(1)
    h = {x: saring(k[x], .06, .45, .13) for x in ("lean", "bank", "puntir", "bob")}
    kp = {x: geser(saring(k[x], .06, .40, .12), -.05) for x in ("toleh", "tunduk", "miring")}
    h["puntir"] += np.clip(.035 * beda[:, 2], -.16, .16) + diam * .035 * np.sin(1.1 * T)
    h["bank"] += np.clip(-.014 * beda[:, 1], -.10, .10) + diam * .034 * np.sin(1.35 * T + 1)
    h["lean"] += np.clip(-.07 * cepat[:, 1], -.18, .18) + diam * .028 * np.sin(1.8 * T)
    h["bob"] += np.clip(.10 * cepat[:, 1], -.25, .25)
    kp["miring"] += diam * .040 * np.sin(.95 * T + 2)
    kp["toleh"] += diam * .040 * np.sin(.75 * T) - .5 * np.clip(.035 * beda[:, 2], -.16, .16)
    kp["tunduk"] += diam * .025 * np.sin(1.5 * T + .7)
    pn = np.stack((h["puntir"] + kp["toleh"], h["lean"] + kp["tunduk"], h["bank"] + kp["miring"]), 1)
    seret = geser(saring(pn, .06, .9, .15), -.10) - pn
    seret = np.stack((seret[:, 0] - 1.0 * seret[:, 2], .4 * seret[:, 1], seret[:, 1]), 1)
    seret *= np.minimum(1, .35 / np.maximum(1e-6, np.linalg.norm(seret, axis=1)))[:, None]
    return dict(g=G, bilah=bl, seret=seret, jari=np.clip(saring(k["jari"], .04, .20, .10), 0, 1.05), R=saring(k["R"].reshape(n, -1), .06).reshape(n, 2, 3, 3), **h, **kp)
