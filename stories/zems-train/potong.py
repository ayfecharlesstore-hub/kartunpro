"""Membelah bentuk apa pun dengan satu bidang: dua potongan rapat dengan penampang yang tertutup. Dipakai untuk kapal, tiang, meriam, peluru, topi, gunung, dan bulan."""
from functools import lru_cache

import numpy as np
from engine.core import Mesh, unit

TINTA_ = 3


class Bentuk:
    """Kumpulan bagian [(titik (N,11), segitiga (M,3))]; v dan i siap ditaruh berkali-kali seperti Cetakan."""

    def __init__(self, sumber):
        if callable(sumber):
            m = Mesh()
            m.eye = np.array([0., 0., 1e4])
            sumber(m)
            b, n = [], 0
            for v, i in zip(m.v, m.i):
                b.append((np.asarray(v, float).reshape(-1, 11), np.asarray(i).reshape(-1, 3) - n))
                n += len(np.asarray(v).reshape(-1, 11))
            sumber = b
        self.b = [(v, i) for v, i in sumber if len(i)]
        n, V_, I_ = 0, [], []
        for v, i in self.b:
            V_.append(v)
            I_.append(i + n)
            n += len(v)
        self.v = np.concatenate(V_).astype("f4") if V_ else np.zeros((0, 11), "f4")
        self.i = np.concatenate(I_).ravel().astype("i4") if I_ else np.zeros(0, "i4")

    def geser(self, p):
        return Bentuk([(v + np.r_[np.asarray(p, float), np.zeros(8)], i) for v, i in self.b])

    def pusat(self):
        return .5 * (self.v[:, :3].min(0) + self.v[:, :3].max(0))


def _rantai(a, b):
    """Ruas-ruas (a[j], b[j]) dirangkai menjadi lingkaran titik."""
    k = lambda p: tuple(np.round(p * 400).astype(int))
    tetangga, letak = {}, {}
    for x, y in zip(a, b):
        u, w = k(x), k(y)
        if u == w:
            continue
        letak.setdefault(u, x)
        letak.setdefault(w, y)
        tetangga.setdefault(u, []).append(w)
        tetangga.setdefault(w, []).append(u)
    hasil, sudah = [], set()
    for mulai in sorted(tetangga, key=lambda q: len(tetangga[q])):              # rantai terbuka dimulai dari ujungnya
        if mulai in sudah:
            continue
        r, kini = [mulai], mulai
        sudah.add(mulai)
        while True:
            n = [q for q in tetangga[kini] if q not in sudah]
            if not n:
                break
            kini = n[0]
            sudah.add(kini)
            r.append(kini)
        if len(r) > 2:
            hasil.append(np.array([letak[q] for q in r]))
    return hasil


def iris(bentuk, p, N, isi=(294, 0), tutup=None):
    """Belah bentuk dengan bidang lewat p bernormal N. Mengembalikan (potongan sisi N, potongan sisi lawan). isi = (bahan, v) penampang; tutup(bahan asal, v) boleh mengganti atau None = tanpa penampang."""
    N, p = unit(np.asarray(N, float)), np.asarray(p, float)
    out = ([], [])
    for v, t in bentuk.b:
        d = (v[:, :3] - p) @ N
        for s, wadah in ((1, out[0]), (-1, out[1])):
            e = d * s
            q = e[t] > 0
            n = q.sum(1)
            utuh = t[n == 3]
            baru = [v[utuh.ravel()]] if len(utuh) else []
            ruas = []
            for jml in (1, 2):
                c = t[n == jml]
                if not len(c):
                    continue
                m = q[n == jml] if jml == 1 else ~q[n == jml]
                j = np.argmax(m, 1)
                a, b, g = (c[np.arange(len(c)), (j + k) % 3] for k in (0, 1, 2))      # a = titik yang sendirian
                fb, fg = e[a] / (e[a] - e[b]), e[a] / (e[a] - e[g])
                x, y = v[a] + fb[:, None] * (v[b] - v[a]), v[a] + fg[:, None] * (v[g] - v[a])
                x[:, 9:], y[:, 9:] = v[a][:, 9:], v[a][:, 9:]
                if jml == 1:
                    baru.append(np.stack((v[a], x, y), 1).reshape(-1, 11))
                else:
                    baru.append(np.stack((x, v[b], v[g]), 1).reshape(-1, 11))
                    baru.append(np.stack((x, v[g], y), 1).reshape(-1, 11))
                ruas.append((x[:, :3], y[:, :3]))
            if not baru:
                continue
            w = np.concatenate(baru)
            wadah.append((w, np.arange(len(w)).reshape(-1, 3)))
            k = int(round(v[0, 9]))
            if k == TINTA_ or not ruas:
                continue
            bahan = isi if tutup is None else tutup(k, v[0, 10])
            if bahan is None:
                continue
            A, B = (np.concatenate([r[i] for r in ruas]) for i in (0, 1))
            for lingkar in _rantai(A, B):
                c = lingkar.mean(0)
                L = np.concatenate((lingkar, lingkar[:1]))
                luas = np.cross(L[:-1] - c, L[1:] - c).sum(0) @ N
                if abs(luas) < 1e-5:
                    continue
                arah = -s
                if luas * arah < 0:
                    L = L[::-1]
                w = np.empty((3 * (len(L) - 1), 11))
                w[0::3, :3], w[1::3, :3], w[2::3, :3] = c, L[:-1], L[1:]
                w[:, 3:6] = N * arah
                w[:, 6:9] = w[:, :3]
                w[:, 9], w[:, 10] = bahan
                wadah.append((w, np.arange(len(w)).reshape(-1, 3)))
    return Bentuk(out[0]), Bentuk(out[1])


def tabur(m, cet, p, R, s=1.0):
    """Banyak salinan satu cetakan dengan putaran bebas. p (N,3), R (N,3,3) atau (3,3), s angka, (N,), atau (N,3)."""
    p = np.atleast_2d(np.asarray(p, float))
    N, K = len(p), len(cet.v)
    if N == 0 or K == 0:
        return
    R = np.broadcast_to(np.asarray(R, float), (N, 3, 3))
    s = np.asarray(s, float)
    s = np.broadcast_to(s[None] if s.ndim == 1 and len(s) == 3 and N != 3 else s[:, None] if s.ndim == 1 else s, (N, 3))
    a = np.repeat(np.asarray(cet.v)[None], N, 0).astype("f4")
    a[:, :, :3] = np.einsum("nij,nkj->nki", R, a[:, :, :3] * s[:, None]) + p[:, None]
    a[:, :, 3:6] = np.einsum("nij,nkj->nki", R, a[:, :, 3:6])
    m.v.append(a.reshape(-1, 11))
    m.i.append((np.arange(N, dtype="i4")[:, None] * K + np.asarray(cet.i) + m.count).ravel())
    m.count += N * K


def putaran(w):
    """Vektor putaran (N,3) -> matriks (N,3,3)."""
    w = np.atleast_2d(np.asarray(w, float))
    t = np.linalg.norm(w, axis=1, keepdims=True)
    k = w / np.maximum(t, 1e-9)
    K = np.zeros((len(w), 3, 3))
    K[:, 0, 1], K[:, 0, 2], K[:, 1, 0], K[:, 1, 2], K[:, 2, 0], K[:, 2, 1] = -k[:, 2], k[:, 1], k[:, 2], -k[:, 0], -k[:, 1], k[:, 0]
    s, c = np.sin(t)[:, :, None], (1 - np.cos(t))[:, :, None]
    return np.eye(3) + s * K + c * (K @ K)
