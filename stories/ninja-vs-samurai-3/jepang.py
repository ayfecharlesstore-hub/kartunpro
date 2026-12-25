"""Alat bentuk dari cerita My Sword Cuts Anything, But Only Once a Day: pedang, oni, jenderal, prajurit, gerbang, pagoda, lonceng, gunung, dan alat pembelah."""

from functools import lru_cache
from math import cos, pi, sin

import numpy as np
from benda import *  # noqa: F401,F403
from benda import ASAP, LANGIT_, MATA, PIJAR, Cetakan, asap, bara, kilau, kotak, tanduk, tempel
from tokoh import *  # noqa: F401,F403
from tokoh import LAKA, S, bola, putar, tabung, tokoh
from engine.core import Mesh, V, align, ease, eye3, lerp, normals, roll, rot, roundmesh, tilt, unit, up  # noqa: F401

TANAH, GENTING, ONI, GUNUNG, BILAH, BADAI = 190, 192, 194, 196, 197, 198
KULIT_MANUSIA = PASIR_


def segi(m, q, k, v=0, garis=0.0):
    """Bidang tipis dua sisi dari titik poligon cembung."""
    q = np.asarray(q, float)
    c = q.mean(0)
    N = unit(np.cross(q[1] - q[0], q[2] - q[0]))
    for s in (1, -1):
        p = np.stack((np.repeat(c[None], len(q) + 1, 0), np.concatenate((q, q[:1]))))
        p = p if s > 0 else p[:, ::-1]
        m.add(p[::-1] + 0.004 * s * N, k, v, np.broadcast_to(s * N, p.shape))
    if garis:
        for a, b in zip(q, np.roll(q, -1, 0)):
            m.rod(a, b, garis, 3, 0, 5)


def pecah(m, c, t, n=40, laju=9.0, benih=0, ukuran=0.5, arah=(0, 0, 0), umur=1.4, v=ARANG, k=CAT, berat=9.0, garis=0.012):
    """Keping segitiga terlempar dari c, t detik setelah pecah."""
    if not 0 <= t < umur:
        return
    r = np.random.default_rng(benih).random((9, n))
    for j in range(n):
        w = laju * unit(V(r[0, j] - 0.5, 0.75 * r[1, j] - 0.15, r[2, j] - 0.5)) * (0.35 + 0.9 * r[3, j]) + np.asarray(arah, float)
        q = c + w * t - V(0, berat * t * t, 0)
        if np.linalg.norm(q - m.eye) < 1.2:
            continue
        R = rot(7 * t * r[4, j] + 6 * r[5, j]) @ tilt(9 * t * r[6, j] + 5 * r[7, j])
        s = ukuran * (0.35 + 0.9 * r[8, j]) * (1 - 0.6 * max(0.0, t / umur - 0.5))
        segi(m, q + s * np.array([[-0.5, -0.4, 0], [0.55, -0.25, 0], [0.05 + 0.3 * (r[4, j] - 0.5), 0.75, 0]]) @ R.T, k, v[j % len(v)] if isinstance(v, tuple) else v, garis)


# ------------------------------------------------------------ membelah benda apa pun
def cetak(gambar):
    m = Mesh()
    m.eye = V(0, 0, 0)
    gambar(m)
    return m.pack()


def tempelkan(m, v, i, o=(0, 0, 0), R=eye3, s=1.0):
    v = np.array(v, "f4")
    v[:, :3] = v[:, :3] @ (s * R.T) + np.asarray(o, float)
    v[:, 3:6] = v[:, 3:6] @ R.T
    m.v.append(v)
    m.i.append(i + m.count)
    m.count += len(v)


_bagian = {}


def _komponen(i, n):
    """Nomor potongan tertutup untuk tiap segitiga (dihitung sekali per bentuk)."""
    k = (id(i), n)
    if k not in _bagian:
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        t = i.reshape(-1, 3)
        a = np.concatenate((t[:, 0], t[:, 1]))
        b = np.concatenate((t[:, 1], t[:, 2]))
        _bagian[k] = (i, connected_components(coo_matrix((np.ones(len(a)), (a, b)), (n, n)), directed=False)[1][t[:, 0]])
    return _bagian[k][1]


def belah(m, bentuk, c, n, atas, bawah=None, warna=3, panas=True, o=(0, 0, 0), R=eye3, s=1.0):
    """bentuk (v, i) dipotong bidang (c, n). atas/bawah = (geser, putaran, poros) tiap belahan; None = tidak digambar. Penampangnya menyala."""
    v, i = bentuk
    kel = _komponen(i, len(v))
    v = np.array(v, "f4")
    v[:, :3] = v[:, :3] @ (s * R.T) + np.asarray(o, float)
    v[:, 3:6] = v[:, 3:6] @ R.T
    c, n = np.asarray(c, float), unit(np.asarray(n, float))
    d = (v[:, :3] - c) @ n
    t3 = i.reshape(-1, 3)

    def campur(a, b):                                                          # titik potong pada sisi a-b
        u = (d[a] / (d[a] - d[b]))[:, None].astype("f4")
        w = v[a] + u * (v[b] - v[a])
        w[:, 9:] = v[a, 9:]
        return w

    for tanda, bagian in ((1, atas), (-1, bawah)):
        if bagian is None:
            continue
        geser, Q, poros = bagian
        ada = (tanda * d >= 0)[t3]
        nk = ada.sum(1)
        V_, I_, G_, K_ = [v], [t3[nk == 3]], [], []
        N = len(v)
        for jml in (1, 2):
            x = nk == jml
            if not x.any():
                continue
            t = t3[x]
            p = np.argmax(ada[x] if jml == 1 else ~ada[x], 1)                  # titik yang sendirian didahulukan
            a, b, e = (t[np.arange(len(t)), (p + q) % 3] for q in range(3))
            P1, P2 = campur(a, b), campur(a, e)
            L = len(t)
            i1, i2 = N + np.arange(L), N + L + np.arange(L)
            V_ += [P1, P2]
            N += 2 * L
            I_ += [np.stack((a, i1, i2), 1)] if jml == 1 else [np.stack((b, e, i2), 1), np.stack((b, i2, i1), 1)]
            isi = v[a, 9] != 3
            G_.append(np.stack((P1[isi, :3], P2[isi, :3]), 1))
            K_.append(kel[x][isi])
        w = np.concatenate(V_)
        idx = np.concatenate(I_)
        pakai = np.unique(idx)
        peta = np.zeros(len(w), "i4")
        peta[pakai] = np.arange(len(pakai))
        w, idx = w[pakai], peta[idx]
        gerak = lambda q: (q - poros) @ Q.T + poros + np.asarray(geser, float)
        w[:, :3] = gerak(w[:, :3])
        w[:, 3:6] = w[:, 3:6] @ Q.T
        m.v.append(w)
        m.i.append((idx + m.count).ravel().astype("i4"))
        m.count += len(w)
        if G_ and sum(map(len, G_)):                                           # tutup penampang: kipas dari pusat tiap potongan
            g, k = np.concatenate(G_), np.concatenate(K_)
            _, k = np.unique(k, return_inverse=True)
            jml = np.bincount(k)
            pusat = np.stack([np.bincount(k, g[:, :, q].mean(1)) / jml for q in range(3)], 1)[k]
            q = gerak(np.stack((pusat, g[:, 0], g[:, 1]), 1).reshape(-1, 3))
            u = np.zeros((len(q), 11), "f4")
            u[:, :3], u[:, 6:9] = q, q
            u[:, 3:6] = -tanda * (Q @ n)
            u[:, 9], u[:, 10] = (PIJAR, warna) if panas else (CAT, ARANG) if warna != -1 else (CAT, MERAH)
            t = np.arange(len(q), dtype="i4").reshape(-1, 3)
            m.v.append(u)
            m.i.append((np.concatenate((t, t[:, ::-1])) + m.count).ravel().astype("i4"))
            m.count += len(u)


DIAM = (V(0, 0, 0), eye3, V(0, 0, 0))


# ------------------------------------------------------------ pedang
def pedang(m, g, D, sisi=None, nyala=0.0, sarung=False, s=1.0, L=2.05, utuh=1.0, warna=3):
    """g = genggaman tangan kanan, D = arah ujung, sisi = arah mata pedang. nyala 0 = kelabu tumpul, 1 = emas."""
    g, D = np.asarray(g, float), unit(np.asarray(D, float))
    e = np.asarray(sisi if sisi is not None else np.cross(D, V(0.3, 0.2, 1)), float)
    e = unit(e - (e @ D) * D)
    z = np.cross(D, e)
    P = lambda t, a=0.0, b=0.0: g + s * (D * t + e * (a - 0.10 * max(0.0, t - 0.2) ** 2 / 1.6) + z * b)
    for j in range(7):                                                         # gagang berlilit
        m.rod(P(-0.46 + 0.092 * j), P(-0.46 + 0.092 * (j + 1)), (0.058 if j % 2 else 0.050) * s, CAT, MERAH if j % 2 else KERTAS, 9)
    m.rod(P(-0.50), P(0.20), 0.074 * s, 3, 0, 9)
    A = align(D)
    putar(m, P(0.19), s * np.array([0.02, 0.165, 0.175, 0.165, 0.02]), s * np.array([0, 0.004, 0.022, 0.040, 0.045]), CAT, EMAS, A, 1.0, 0.014 * s, 19)
    if sarung:
        t = np.linspace(0.24, 0.24 + L * 1.02 * utuh, 11)
        for j, (a, b) in enumerate(zip(t, t[1:])):
            m.rod(P(a), P(b), 0.082 * s, CAT, BESI if j not in (1, 9) else EMAS, 11)
            m.rod(P(a), P(b), 0.106 * s, 3, 0, 11)
            m.ball(P(b), 0.082 * s, CAT, BESI if j != 9 else EMAS, n=11, m=7)
        for a in (0.42, 0.52):
            m.rod(P(a, -0.05), P(a + 0.02, 0.05), 0.105 * s, CAT, MERAH, 9)
        if utuh > 0.98:
            return P
    x = np.linspace(0.23, 0.23 + L, 13)
    b = np.where(x > 0.23 + 0.86 * L, np.maximum(0, (0.23 + L - x) / (0.14 * L)) ** 0.7, 1.0)
    pusat = np.array([P(t) for t in x])
    for w0, tebal, k, v in ((0.088, 0.020, BILAH, min(0.999, nyala)), (0.110, 0.0, HITAM, 0)):
        ed = pusat + s * (w0 * b + 0.004)[:, None] * e
        ba = pusat - s * (0.85 * w0 * b + 0.004)[:, None] * e
        for q in (1, -1):
            mid = pusat + s * (0.15 * w0) * e + q * s * tebal * b[:, None] * z
            r = np.stack((ed, mid, ba), 1)
            uv = np.stack(np.broadcast_arrays(np.array([1.0, 0.0, -1.0])[None], ((x - 0.23) / L)[:, None], 0.0), 2)
            r, uv = (r, uv) if q < 0 else (r[:, ::-1], uv[:, ::-1])
            m.add(r, k, v, np.broadcast_to(q * z, r.shape), uv, False)
    if nyala > 0.05:
        bara(m, pusat[::2] + 0.03 * z, 0.030 * s * nyala, warna)
    return P


# ------------------------------------------------------------ oni
def oni(m, T, o, yaw=0.0, s=1.9, warna=0, tangan=None, kaki=None, noleh=0.0, dongak=0.0, buka=0.3, lean=0.0, bob=0.0, takut=0.0, gada=True, arah=None, cula=2, halus=True, miring=0.0, tl=1.0):
    """Oni bertaring; tinggi dasar 2,3. tangan/kaki di koordinat dasar (kiri, kanan)."""
    a = Mesh()
    a.eye = getattr(m, "eye", V(0, 0, 0))
    g = (0.030 / max(0.55, s) ** 0.55) * tl if halus else 0.05 * tl
    n = (lambda x: x) if halus else (lambda x: max(6, int(x * 0.42)))
    B = tilt(lean) @ roll(miring)
    hip = V(0, 0.80 + bob, 0)
    P = lambda x, y, z: hip + B @ V(x, y, z)
    kaki = kaki or [V(-0.27, 0, 0.05), V(0.27, 0, 0.05)]
    tangan = tangan or [V(-0.92, 0.70, 0.25), V(0.92, 0.70, 0.25)]
    bl = lambda c, r, k, v, Q=eye3, h=1.0, N=17, M=11: bola(a, c, r, k, Q, g * h, v, n(N), max(5, n(M)))
    for d, k in zip((-1, 1), kaki):
        k = np.asarray(k, float)
        if halus:
            tabung(a, P(0.22 * d, 0.0, 0), V(0.07 * d, 0, 0.10), k + up * 0.10, 0, 1, 0.215, 0.13, ONI, warna, g)
        else:
            a.rod(P(0.22 * d, 0, 0), k + up * 0.10, 0.16, ONI, warna, 6)
            a.rod(P(0.22 * d, 0, 0), k + up * 0.10, 0.16 + g, 3, 0, 6)
        bl(k + V(0, 0.09, 0.08), V(0.17, 0.11, 0.25), ONI, warna)
        if halus:
            for x in (-0.09, 0, 0.09):
                tanduk(a, k + V(x, 0.06, 0.29), V(0, -0.1, 1), V(0, -0.4, 0), 0.12, 0.042, TULANG, 4, 6)
    putar(a, hip, [0.02, 0.38, 0.50, 0.56, 0.58, 0.60, 0.50, 0.26, 0.02], [-0.16, -0.14, 0.02, 0.20, 0.46, 0.68, 0.86, 0.96, 0.97], ONI, warna, B, 0.86, g, n(33))
    putar(a, hip, [0.30, 0.55, 0.56, 0.50], [-0.42, -0.36, -0.06, 0.04], ONI, 4, B, 0.88, g, n(29))                        # cawat belang harimau
    putar(a, hip, [0.50, 0.565, 0.565, 0.50], [0.02, 0.03, 0.12, 0.13], CAT, COKELAT, B, 0.88, g if halus else 0, n(25))
    for d, t in zip((-1, 1), tangan):
        sh = P(0.54 * d, 0.72, 0)
        t = np.asarray(t, float)
        j = np.linalg.norm(t - sh)
        bl(sh, V(0.20, 0.19, 0.20), ONI, warna)
        if halus:
            tabung(a, sh, B @ V(0.14 * d, -0.10, -0.14) * max(0.2, 1.4 - j), t, 0, 0.97, 0.155, 0.125, ONI, warna, g)
        else:
            a.rod(sh, t, 0.13, ONI, warna, 6)
        q = unit(t - sh)
        putar(a, t - 0.26 * q, [0.12, 0.155, 0.155, 0.12], [0, 0.02, 0.13, 0.15], CAT, EMAS, align(q), garis=g if halus else 0, n=n(17))
        bl(t, 0.155, ONI, warna)
    H = B @ rot(noleh) @ tilt(-dongak)
    c = P(0, 1.13, 0.18)
    K = lambda x, y, z: c + H @ V(x, y, z)
    bl(c, V(0.36, 0.33, 0.32), ONI, warna, H, 1, 27, 17)
    bl(K(0, -0.17 - 0.10 * buka, 0.10), V(0.30, 0.17, 0.26), ONI, warna, H, 1, 23, 13)
    rambut = (KERTAS, ARANG, JINGGA, KERTAS)[int(warna) % 4]
    for j in range(7 if halus else 3):                                         # rambut acak-acakan
        t = (j - (3 if halus else 1)) * (0.42 if halus else 0.9)
        bl(K(0.27 * sin(t), 0.24 + 0.03 * (j % 2), -0.06 + 0.10 * cos(t) - 0.10), V(0.15, 0.15, 0.17), CAT, rambut, H, 0.8, 11, 8)
    for d in ((-1, 1) if cula == 2 else (0,)):
        tanduk(a, K(0.17 * d, 0.27, 0.12), H @ V(0.35 * d, 1, 0.15), H @ V(-0.10 * d, 0.3, 0.12), 0.40 if cula == 2 else 0.52, 0.085, TULANG, 6 if halus else 4, 8 if halus else 5, g if halus else 0)
        if d:
            bl(K(0.37 * d, 0.0, -0.02), V(0.13, 0.055, 0.04), ONI, warna, H @ roll(0.5 * d), 1, 9, 6)
    for d in (-1, 1):
        e = V(0.135 * d, 0.045, 0.290)
        r = 0.082 + 0.03 * takut
        bola(a, K(*e), V(r, r * (0.80 + 0.25 * takut), 0.045), PUTIH if halus else MATA, H, g * 0.7 if halus else 0, 3, n(15), max(5, n(10)))
        if halus:
            bola(a, K(e[0] - 0.012 * d, e[1] - 0.006, e[2] + 0.040), V(0.034, 0.038, 0.014), HITAM, H, 0, 0, 11, 7)
            a.rod(K(0.035 * d, 0.105 + 0.09 * takut, 0.330), K(0.25 * d, 0.205 - 0.06 * takut, 0.262), 0.040, CAT, rambut, 8)
    if halus:
        bola(a, K(0, -0.040, 0.330), V(0.070, 0.055, 0.050), ONI, H, g * 0.6, warna, 13, 8)
    h = 0.040 + 0.12 * buka
    y = -0.165 - 0.05 * buka
    if halus:
        bola(a, K(0, y, 0.262), V(0.225, h + 0.026, 0.085), HITAM, H, 0, 0, 17, 10)
    bola(a, K(0, y, 0.280), V(0.198, h, 0.083), CAT, H, 0, MULUT, n(17), max(5, n(10)))
    for d in (-1, 1):                                                          # taring bawah
        tanduk(a, K(0.125 * d, y - 0.5 * h, 0.355), H @ V(0.12 * d, 1, 0.1), V(0, 0, 0), 0.17, 0.036, KERTAS, 4, 6)
    if halus and buka > 0.15:
        for x in (-0.06, 0.0, 0.06):
            a.add(lathe_([0.026, 0.003], [0, 0.07], 7) @ align(H @ V(0, -1, 0)).T + K(x, y + h * 0.95, 0.350), CAT, KERTAS)
    if gada:
        t = np.asarray(tangan[1], float)
        D = unit(np.asarray(arah if arah is not None else V(0.15, 1, 0.25), float))
        A = align(D)
        putar(a, t - 0.22 * D, [0.02, 0.06, 0.055, 0.075, 0.16, 0.185, 0.17, 0.02], [0, 0.01, 0.30, 0.42, 0.75, 1.30, 1.42, 1.44], CAT, BESI, A, 1.0, g, n(17))
        if halus:
            for i in range(4):
                for j in range(6):
                    q = 2 * pi * (j + 0.5 * (i % 2)) / 6
                    tanduk(a, t + D * (0.56 + 0.17 * i) + A @ V(0.15 * sin(q), 0, 0.15 * cos(q)), A @ V(sin(q), 0, cos(q)), V(0, 0, 0), 0.085, 0.034, PERAK, 4, 5)
    tempel(m, a, np.asarray(o, float), rot(yaw), s)
    R = rot(yaw)
    W_ = lambda p: np.asarray(o, float) + s * (R @ np.asarray(p, float))
    return dict(K=lambda x, y, z: W_(K(x, y, z)), P=lambda x, y, z: W_(P(x, y, z)), tangan=[W_(t) for t in tangan], W=W_, H=R @ H, s=s)


def lathe_(r, h, n):
    from engine.core import lathe
    return lathe(np.asarray(r, float), np.asarray(h, float), n)


@lru_cache(None)
def oni_cetak(warna, f):
    """Oni sederhana untuk kerumunan; f 0-3 = langkah lari, 4 = berdiri, 5 = ketakutan lari."""
    t = f * pi / 2
    lari = f < 4 or f >= 5
    t = t if f < 4 else (f - 5) * pi / 2
    k = [V(-0.27, max(0, 0.35 * sin(t)) * lari, 0.45 * cos(t) * lari), V(0.27, max(0, -0.35 * sin(t)) * lari, -0.45 * cos(t) * lari)]
    if f >= 5:
        ta = [V(-0.55, 1.75, 0.35), V(0.55, 1.75, 0.35)]
    else:
        ta = [V(-0.85, 0.85, 0.25 - 0.3 * cos(t) * lari), V(0.72, 1.35, 0.30)]
    return Cetakan(lambda m: oni(m, 0.0, V(0, 0, 0), 0.0, 1.9, warna, ta, k, buka=0.7, lean=0.14 * lari, gada=f < 5, cula=1 + (warna % 2), halus=False, takut=1.0 if f >= 5 else 0.0))


@lru_cache(None)
def prajurit_cetak(f, w=2):
    """Prajurit bertopi kerucut untuk kerumunan; f 0-3 lari, 4 berdiri."""
    t = f * pi / 2
    lari = f < 4

    def g(m):
        for d in (-1, 1):
            k = V(0.17 * d, max(0.0, 0.40 * d * sin(t)) * lari, 0.50 * d * cos(t) * lari)
            m.rod(V(0.14 * d, 1.42, 0), k + V(0, 0.08, 0), 0.115, CAT, KHEKI, 6)
            bola(m, k + V(0, 0.07, 0.08), V(0.09, 0.08, 0.17), CAT, garis=0, v=COKELAT, n=7, b=5)
        putar(m, V(0, 1.36, 0), [0.02, 0.38, 0.42, 0.40, 0.18, 0.02], [-0.06, -0.02, 0.35, 0.90, 1.12, 1.13], LAKA, w, eye3, 0.86, 0.045, 11)
        bola(m, V(0, 2.86, 0.06), V(0.46, 0.48, 0.46), CAT, garis=0.04, v=PASIR_, n=13, b=9)
        for d in (-1, 1):
            bola(m, V(0.15 * d, 2.84, 0.50), V(0.045, 0.06, 0.03), HITAM, garis=0, n=6, b=5)
            h = V(0.42 * d, 1.75 + 0.25 * (d > 0), 0.45)
            m.rod(V(0.36 * d, 2.22, 0), h, 0.085, CAT, NAVY, 6)
        putar(m, V(0, 2.86, 0.06), [0.01, 0.80, 0.84, 0.44, 0.02], [0.14, 0.09, 0.13, 0.42, 0.64], CAT, BESI, eye3, 1.0, 0.045, 13)
        a, D = V(0.42, 2.0, 0.45), unit(V(0.02, 1, 0.55 if lari else 0.05))
        m.rod(a - 1.4 * D, a + 2.4 * D, 0.045, CAT, COKELAT, 5)
        putar(m, a + 2.4 * D, [0.03, 0.09, 0.005], [0, 0.10, 0.55], BILAH, 0.2, align(D), 0.4, 0.02, 6)
    return Cetakan(g)


def lega(m, p, pusat, lebar=0.36, tepi=2.2, dekat=0.82):
    """True untuk benda yang tidak menghalangi pandangan kamera ke pusat adegan."""
    p = np.atleast_2d(p)
    e, c = np.asarray(m.eye, float) * V(1, 0, 1), np.asarray(pusat, float) * V(1, 0, 1)
    L = np.linalg.norm(c - e)
    a = (c - e) / max(L, 1e-6)
    d = (p * V(1, 0, 1) - e) @ a
    x = np.linalg.norm(p * V(1, 0, 1) - e - d[:, None] * a, axis=1)
    return ~((d > -3) & (d < dekat * L) & (x < lebar * np.maximum(d, 0) + tepi))


def kerumunan(m, jenis, p, yaw, T, benih=0, laju=2.4, diam=False, takut=False, s=1.0, pusat=None):
    """Banyak oni ('oni') atau prajurit ('prajurit') sekaligus. pusat = titik yang tidak boleh terhalang."""
    if not len(p):
        return
    r = np.random.default_rng(benih).random((3, len(p)))
    w = (r[0] * 4).astype(int) if jenis == "oni" else np.zeros(len(p), int)
    f = np.full(len(p), 4) if diam else np.floor(4 * (laju * T + r[1])).astype(int) % 4 + (5 if takut else 0)
    yaw = np.broadcast_to(yaw, len(p)).astype(float)
    ok = lega(m, p, pusat) if pusat is not None else np.ones(len(p), bool)
    for q in np.unique(w * 10 + f):
        i = (w * 10 + f == q) & ok
        if not i.any():
            continue
        c = oni_cetak(int(q // 10), int(q % 10)) if jenis == "oni" else prajurit_cetak(int(q % 10))
        c.taruh(m, p[i], yaw[i], (s * (0.88 + 0.26 * r[2]))[i])


# ------------------------------------------------------------ jenderal oni
def jenderal(m, T, o, yaw=0.0, s=2.6, tangan=None, kaki=None, noleh=0.0, dongak=0.0, buka=0.0, lean=0.0, bob=0.0, miring=0.0, arah=None, sisi=None, senyum=0.0, bilah=1.0, retak=0.0, kosong=False):
    """Zirah hitam emas berisi asap. tangan/kaki di koordinat dasar; arah = arah pedang."""
    a = Mesh()
    a.eye = getattr(m, "eye", V(0, 0, 0))
    g = 0.030 / max(0.55, s) ** 0.55
    B = tilt(lean) @ roll(miring)
    hip = V(0, 0.92 + bob, 0)
    P = lambda x, y, z: hip + B @ V(x, y, z)
    kaki = kaki or [V(-0.26, 0, 0.05), V(0.26, 0, 0.05)]
    tangan = tangan or [V(-0.70, 0.80, 0.25), V(0.70, 0.80, 0.25)]

    def papan(c, u, R, v=0):
        a.box(c, u, LAKA, v, R)
        a.box(c, np.asarray(u) + 2 * g, 3, 0, R)

    for d, k in zip((-1, 1), kaki):
        k = np.asarray(k, float)
        atas = P(0.18 * d, 0, 0)
        tabung(a, atas, V(0.06 * d, 0, 0.12), k + up * 0.12, 0, 1, 0.170, 0.115, CAT, ARANG, g)
        lutut = 0.5 * (atas + k) + V(0.03 * d, 0.02, 0.10)
        bola(a, lutut, V(0.13, 0.13, 0.10), LAKA, garis=g, v=0, n=13, b=9)
        tabung(a, lutut + V(0, -0.02, 0.0), V(0, 0, 0.05), k + V(0, 0.14, 0.02), 0, 1, 0.135, 0.135, LAKA, 0, g)
        bola(a, k + V(0, 0.09, 0.08), V(0.13, 0.11, 0.24), CAT, garis=g, v=BESI, n=15, b=10)
    putar(a, hip, [0.02, 0.30, 0.36, 0.40, 0.49, 0.50, 0.42, 0.20, 0.02], [-0.14, -0.12, 0.02, 0.20, 0.50, 0.70, 0.86, 0.94, 0.95], LAKA, 0, B, 0.80, g, 29)
    putar(a, hip, [0.36, 0.425, 0.425, 0.36], [0.0, 0.01, 0.13, 0.14], CAT, JUBAH_MERAH, B, 0.84, g, 27)
    for d in (-0.05, 0.05):                                                    # simpul sabuk
        a.rod(P(d, 0.06, 0.36), P(d * 2.6, -0.26 + 0.02 * sin(3 * T), 0.42), 0.035, CAT, JUBAH_MERAH, 7)
    for j in range(8):                                                         # rok zirah
        t = 2 * pi * (j + 0.5) / 8
        for i in range(2):
            papan(P((0.40 + 0.06 * i) * sin(t), -0.10 - 0.20 * i, (0.35 + 0.06 * i) * cos(t)), V(0.29 + 0.03 * i, 0.20, 0.025), B @ rot(t) @ tilt(-0.24))
    for d, t in zip((-1, 1), tangan):
        sh = P(0.46 * d, 0.74, 0)
        t = np.asarray(t, float)
        j = np.linalg.norm(t - sh)
        q = unit(t - sh)
        tabung(a, sh, B @ V(0.13 * d, -0.08, -0.12) * max(0.2, 1.4 - j), t, 0, 0.97, 0.125, 0.100, CAT, ARANG, g)
        putar(a, t - 0.40 * q, [0.10, 0.150, 0.135, 0.09], [0, 0.03, 0.28, 0.30], LAKA, 0, align(q), garis=g, n=13)
        bola(a, t, 0.115, CAT, garis=g, v=BESI, n=13, b=9)
        for i in range(4):                                                     # pelindung bahu besar
            papan(P((0.56 + 0.075 * i) * d, 0.88 - 0.13 * i, 0), V(0.035, 0.17, 0.44 + 0.025 * i), B @ roll(-0.42 * d))
        bola(a, P(0.50 * d, 0.95, 0), V(0.15, 0.07, 0.20), CAT, B @ roll(-0.4 * d), g, EMAS, 13, 8)
    u, w = np.meshgrid(np.linspace(-1, 1, 21), np.linspace(0, 1, 11))          # jubah sobek
    q = np.stack((u * (0.40 + 0.46 * w), 0.88 - 1.70 * w * (1 - 0.18 * np.abs(((u * 4.5) % 1) - 0.5) * 2 * (w > 0.9)), -0.34 - 0.30 * w - 0.24 * w * np.abs(np.sin(2.3 * u + 1.8 * T)) - 0.08 * (1 - u * u)), 2) @ B.T + hip
    N = normals(q, False)
    if N[5, 10, 2] > 0:
        q, N = q[:, ::-1], normals(q[:, ::-1], False)
    a.add(q, CAT, JUBAH_MERAH, N, q)
    a.add(q[:, ::-1] + V(0, 0, 0.02), CAT, MERAH_IBLIS, -N[:, ::-1], q[:, ::-1])
    a.add(q + g * 1.2 * N, 3, n=N)
    # kepala: helm samurai bertanduk bulan sabit, topeng bertaring
    H = B @ rot(noleh) @ tilt(-dongak)
    c = P(0, 1.20, 0.05)
    K = lambda x, y, z: c + H @ V(x, y, z)
    bola(a, c, V(0.235, 0.27, 0.235), HITAM, H, g, 0, 21, 13)
    for i in range(3):                                                         # pelindung tengkuk
        y = -0.02 - 0.085 * i
        t = np.linspace(0.95, 2 * pi - 0.95, 27)[None]
        r = np.array([0.30 + 0.055 * i, 0.345 + 0.060 * i])[:, None]
        q = np.stack((r * np.sin(t), np.array([y + 0.05, y - 0.055])[:, None] + 0 * t, r * np.cos(t)), 2) @ H.T + c
        n_ = normals(q, False)
        tanda = 1 if (n_ * ((q - c) * V(1, 0, 1))).sum() > 0 else -1
        for z_ in (1, -1):
            b_ = q if z_ * tanda > 0 else q[:, ::-1]
            a.add(b_, LAKA if z_ > 0 else HITAM, 0, z_ * tanda * (n_ if z_ * tanda > 0 else n_[:, ::-1]), None, False)
        for x, y_ in zip(q[1], q[1][1:]):
            a.rod(x, y_, 0.014, CAT, EMAS, 6)
    putar(a, c, [0.300, 0.325, 0.315, 0.250, 0.130, 0.045, 0.02], [0.055, 0.07, 0.17, 0.29, 0.365, 0.385, 0.386], LAKA, 0, H, 1.04, g, 25)
    for j in range(9):
        t = (j - 4) * 0.36
        a.rod(K(0.318 * sin(t), 0.16, 0.325 * cos(t)), K(0.04 * sin(t), 0.392, 0.04 * cos(t)), 0.012, CAT, EMAS, 5)
    putar(a, K(0, 0.38, 0), [0.06, 0.07, 0.04, 0.01], [0, 0.02, 0.05, 0.06], CAT, EMAS, H, garis=g * 0.7, n=13)
    q = np.array([[-0.30, 0.10, 0.20], [-0.16, 0.075, 0.345], [0.16, 0.075, 0.345], [0.30, 0.10, 0.20]]) @ H.T + c
    for x, y_ in zip(q, q[1:]):
        a.rod(x, y_, 0.032, CAT, EMAS, 8)
    for d in (-1, 1):                                                          # hiasan bulan sabit
        tanduk(a, K(0.04 * d, 0.15, 0.335), H @ V(0.95 * d, 0.55, 0.05), H @ V(-0.42 * d, 0.95, 0.0), 0.72, 0.075, EMAS, 10, 7, g)
        e = V(0.092 * d, 0.012, 0.222)
        bola(a, K(*e), V(0.066, 0.026 - 0.008 * senyum, 0.022), PIJAR, H @ roll(0.42 * d), 0, 2, 13, 8)
        bola(a, K(e[0], e[1], e[2] + 0.014), V(0.030, 0.014, 0.014), PIJAR, H @ roll(0.42 * d), 0, 3, 9, 6)
    t = 0.09 * buka
    putar(a, K(0, -0.135 - t, 0.055), [0.02, 0.10, 0.185, 0.205, 0.185], [-0.135, -0.11, -0.02, 0.05, 0.085], CAT, BESI, H, 0.98, g, 19)                            # topeng rahang
    lebar = 0.105 + 0.030 * senyum
    x = np.linspace(-1, 1, 11)
    tt = [K(lebar * u_, -0.128 - t * 0.7 + 0.055 * senyum * u_ * u_, 0.262 - 0.55 * (lebar * u_) ** 2 * 4) for u_ in x]
    for p_, q_ in zip(tt, tt[1:]):
        a.rod(p_, q_, 0.013 + 0.020 * buka, PIJAR, 0, 7)
    for d in (-1, 1):
        for x_, L in ((0.090, 0.095), (0.052, 0.050), (0.018, 0.042)):
            a.add(lathe_([0.016, 0.002], [0, L], 6) @ align(H @ V(0, 1, 0.08)).T + K(x_ * d, -0.160 - t, 0.262), CAT, KERTAS)
        tanduk(a, K(0.15 * d, -0.105 - t, 0.205), H @ V(0.9 * d, 0.25, 0.1), H @ V(0, 0.5, 0), 0.20, 0.030, KERTAS, 5, 6)                                          # kumis topeng
    R = rot(yaw)
    tempel(m, a, np.asarray(o, float), R, s)
    W_ = lambda p: np.asarray(o, float) + s * (R @ np.asarray(p, float))
    h = dict(K=lambda x, y, z: W_(K(x, y, z)), P=lambda x, y, z: W_(P(x, y, z)), tangan=[W_(t) for t in tangan], W=W_, H=R @ H, R=R, s=s)
    if bilah > 0.02:
        D = R @ unit(np.asarray(arah if arah is not None else V(0.15, 1, 0.3), float))
        e = R @ np.asarray(sisi, float) if sisi is not None else None
        h["pedang"] = golok(m, h["tangan"][1], D, e, s * 0.78, bilah)
        h["D"] = D
    return h


def golok(m, g, D, sisi, s, utuh=1.0):
    """Pedang panjang jenderal: baja gelap bertepi merah menyala."""
    D = unit(D)
    e = np.asarray(sisi if sisi is not None else np.cross(D, V(0.3, 0.2, 1)), float)
    e = unit(e - (e @ D) * D)
    z = np.cross(D, e)
    P = lambda t, a=0.0: g + s * (D * t + e * (a - 0.13 * max(0.0, t - 0.2) ** 2 / 2.6))
    m.rod(P(-0.62), P(0.22), 0.060 * s, CAT, JUBAH_MERAH, 9)
    m.rod(P(-0.64), P(0.22), 0.080 * s, 3, 0, 9)
    putar(m, P(0.20), s * np.array([0.02, 0.19, 0.20, 0.19, 0.02]), s * np.array([0, 0.004, 0.03, 0.05, 0.055]), CAT, EMAS, align(D), 1.0, 0.016 * s, 15)
    L = 2.75 * utuh
    x = np.linspace(0.25, 0.25 + L, 14)
    b = np.where(x > 0.25 + 0.86 * 2.75, np.maximum(0, (3.0 - x) / (0.14 * 2.75)) ** 0.7, 1.0)
    c = np.array([P(t) for t in x])
    for w0, tb, k, v in ((0.125, 0.026, CAT, BESI), (0.150, 0.0, HITAM, 0)):
        ed, ba = c + s * (w0 * b + 0.004)[:, None] * e, c - s * (0.8 * w0 * b + 0.004)[:, None] * e
        for q in (1, -1):
            r = np.stack((ed, c + q * s * tb * b[:, None] * z, ba), 1)
            r = r if q < 0 else r[:, ::-1]
            m.add(r, k, v, np.broadcast_to(q * z, r.shape), None, False)
    for a_, b_, w in zip(c + s * (0.128 * b)[:, None] * e, (c + s * (0.128 * b)[:, None] * e)[1:], b):
        m.rod(a_, b_, 0.017 * s * (0.4 + 0.6 * w), PIJAR, 2, 6)
    return P


# ------------------------------------------------------------ bangunan
def atap(m, c, w, d, h, R=eye3, v=0, tebal=0.35, punggung=0.52, naik=0.22):
    """Atap Jepang: lereng cekung, sudut melenting, bubungan. w sepanjang x lokal."""
    t = np.r_[0, 0.02, np.linspace(0.12, 1, 8)]
    s = np.linspace(-1, 1, 9)
    kel = np.concatenate([np.stack((s, 0 * s + 1), 1)[:-1], np.stack((0 * s + 1, -s), 1)[:-1], np.stack((-s, 0 * s - 1), 1)[:-1], np.stack((0 * s - 1, s), 1)])
    hw, hd = lerp(w / 2, w / 2 * punggung, t), lerp(d / 2, 0.12, t)
    sudut = (np.abs(kel[:, 0]) * np.abs(kel[:, 1])) ** 3
    y = h * t**1.45 + naik * h * ((1 - t) ** 3)[:, None] @ np.ones((1, len(kel))) * sudut[None] if False else (h * t**1.45)[:, None] + naik * h * ((1 - t) ** 3)[:, None] * sudut[None]
    q = np.stack((hw[:, None] * kel[None, :, 0], y, hd[:, None] * kel[None, :, 1]), 2)
    bawah = q[:1] * V(1, 1, 1) - V(0, tebal, 0)
    dalam = q[:1] * V(0.80, 0.4, 0.80) - V(0, tebal * 0.6, 0)
    pusat = 0 * q[:1] - V(0, tebal * 0.6, 0)
    q = np.concatenate((pusat, dalam, bawah, q, q[-1:] * V(0.001, 1, 0.001) + V(0, 0, 0)))
    kel_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[3], axis=0), axis=1))]
    uv = np.stack(np.broadcast_arrays(kel_[None], np.r_[-1, -1, -0.5, t, 1.2][:, None], 0.0), 2)
    p = q @ R.T + c
    n = normals(p)
    if (n[6] @ up).mean() < 0:
        p, n, uv = p[:, ::-1], normals(p[:, ::-1]), uv[:, ::-1]
    m.add(p, GENTING, v, n, uv)
    m.add(p + 0.055 * n, 3, n=n)
    x = w / 2 * punggung
    a, b = c + R @ V(-x, h + 0.05, 0), c + R @ V(x, h + 0.05, 0)
    m.rod(a, b, 0.24, GENTING, 3, 9)
    m.rod(a, b, 0.30, 3, 0, 9)
    for e, dd in ((a, -1), (b, 1)):
        tanduk(m, e, R @ V(0.6 * dd, 0.8, 0), R @ V(-0.3 * dd, 0.5, 0), 0.9, 0.22, EMAS, 6, 7, 0.05)


def dinding_(m, c, u, R=eye3, tiang=5, v=KERTAS):
    """Dinding plester putih berangka kayu merah."""
    kotak(m, c, u, CAT, v, R, 0.05)
    x, y, z = u
    for s in (-1, 1):
        for j in np.linspace(-1, 1, tiang):
            m.box(c + R @ V(j * (x / 2 - 0.15), 0, s * (z / 2 + 0.03)), (0.30, y, 0.12), CAT, BATA, R)
        for h in (-0.5, 0.5):
            m.box(c + R @ V(0, h * (y - 0.3), s * (z / 2 + 0.04)), (x, 0.28, 0.12), CAT, BATA, R)
        for j in np.linspace(-1, 1, max(2, int(z / 3))):
            m.box(c + R @ V(s * (x / 2 + 0.03), 0, j * (z / 2 - 0.15)), (0.12, y, 0.30), CAT, BATA, R)


PUTAR_G = rot(pi / 2)                                                          # gerbang membentang sepanjang z, jalannya sepanjang x


def _gerbang(m):
    P = lambda x, y, z: PUTAR_G @ V(x, y, z)
    for x in (-8.6, -4.6, 4.6, 8.6):
        for z in (-2.2, 2.2):
            putar(m, P(x, 0, z), [0.85, 0.85, 0.62, 0.62, 0.02], [0, 0.5, 0.7, 8.6, 8.61], CAT, BATA, garis=0.05, n=15)
    for x in (-6.6, 6.6):
        dinding_(m, P(x, 4.2, 0), (3.6, 8.4, 3.6), PUTAR_G, 2)
    for y, w in ((7.6, 20.5), (8.6, 22.0)):
        kotak(m, P(0, y, 0), (w, 0.7, 1.0), CAT, BATA, PUTAR_G, 0.05)
    kotak(m, P(0, 6.4, 2.35), (4.6, 1.5, 0.25), CAT, COKELAT, PUTAR_G, 0.05)
    kotak(m, P(0, 6.4, 2.45), (4.1, 1.1, 0.25), CAT, EMAS, PUTAR_G, 0.03)
    atap(m, P(0, 9.0, 0), 25.5, 9.4, 2.3, PUTAR_G, 0, punggung=0.80)
    dinding_(m, P(0, 12.4, 0), (17.5, 4.0, 4.6), PUTAR_G, 7)
    for x in np.linspace(-6.6, 6.6, 5):
        for z in (-1, 1):
            m.box(P(x, 12.5, 2.36 * z), (1.5, 2.0, 0.16), CAT, COKELAT, PUTAR_G)
            m.box(P(x, 12.5, 2.42 * z), (1.2, 1.7, 0.16), KACA, 1, PUTAR_G)
    atap(m, P(0, 14.3, 0), 23.5, 9.8, 4.6, PUTAR_G, 0)


def _pagoda(m):
    y = 0.0
    kotak(m, V(0, 0.5, 0), (13, 1.0, 13), CAT, ABU, garis=0.06)
    y = 1.0
    for j in range(4):
        w = 9.4 - 1.35 * j
        h = 4.0 - 0.35 * j
        dinding_(m, V(0, y + h / 2, 0), (w, h, w), eye3, 4)
        for z in (-1, 1):
            m.box(V(0, y + h / 2, z * (w / 2 + 0.06)), (1.7, h * 0.62, 0.16), KACA, 1)
            m.box(V(z * (w / 2 + 0.06), y + h / 2, 0), (0.16, h * 0.62, 1.7), KACA, 1)
        atap(m, V(0, y + h, 0), w + 5.0, w + 5.0, 2.0 if j < 3 else 3.4, eye3, 1, punggung=0.5 if j < 3 else 0.05)
        y += h + 1.1
    m.rod(V(0, y + 1.5, 0), V(0, y + 7.5, 0), 0.16, CAT, EMAS, 9)
    for j in range(6):
        putar(m, V(0, y + 3.0 + 0.62 * j, 0), [0.2, 0.62 - 0.05 * j, 0.2], [0, 0.10, 0.20], CAT, EMAS, garis=0.03, n=15)


def _lonceng_rumah(m):
    kotak(m, V(0, 0.45, 0), (7.6, 0.9, 7.6), CAT, ABU, garis=0.06)
    for x in (-2.7, 2.7):
        for z in (-2.7, 2.7):
            m.rod(V(x, 0.9, z), V(0.94 * x, 7.0, 0.94 * z), 0.30, CAT, BATA, 11)
            m.rod(V(x, 0.9, z), V(0.94 * x, 7.0, 0.94 * z), 0.36, 3, 0, 11)
    for s in (-1, 1):
        kotak(m, V(0, 6.6, 2.6 * s), (6.4, 0.45, 0.45), CAT, BATA, garis=0.04)
        kotak(m, V(2.6 * s, 6.6, 0), (0.45, 0.45, 6.4), CAT, BATA, garis=0.04)
    kotak(m, V(0, 6.9, 0), (6.0, 0.4, 0.6), CAT, COKELAT, garis=0.04)
    atap(m, V(0, 7.1, 0), 10.5, 10.5, 3.4, eye3, 2, punggung=0.30)


def _lonceng(m):
    putar(m, V(0, 2.9, 0), [1.20, 1.42, 1.36, 1.24, 1.16, 1.02, 0.60, 0.02], [0, 0.02, 0.35, 1.2, 2.2, 2.75, 3.10, 3.15], 174, 0, garis=0.06, n=29)
    m.rod(V(0, 6.0, 0), V(0, 6.8, 0), 0.18, CAT, BESI, 9)


def _semangka(m):
    bola(m, V(0, 0, 0), V(0.62, 0.52, 0.52), ONI, garis=0.026, v=6, n=37, b=23)
    m.rod(V(0, 0.48, 0), V(0.05, 0.66, 0.03), 0.030, CAT, HIJAU, 7)


def _meja(m):
    kotak(m, V(0, 1.10, 0), (3.0, 0.18, 1.7), 44, 0.8, garis=0.03)
    for x in (-1.25, 1.25):
        for z in (-0.6, 0.6):
            kotak(m, V(x, 0.52, z), (0.18, 1.04, 0.18), 44, 0.5, garis=0.03)


def _gunung(benih, r, h, puncak=0.10):
    def f(m):
        a = np.linspace(0, 2 * pi, 73)
        t = np.linspace(0, 1, 23)
        k = np.random.default_rng(benih).random(8)
        x = (1 - t) ** 1.35 * (1 - puncak) + puncak * (1 - t**6)
        x[-1] = 0.001
        g = 1 + (0.16 * np.sin(4 * a + 6 * k[0]) + 0.10 * np.sin(7 * a + 6 * k[1]) + 0.06 * np.sin(13 * a + 6 * k[2]))[None] * (1 - t[:, None]) ** 0.5
        q = np.stack((r * x[:, None] * g * np.sin(a), h * t[:, None] * (1 + 0.03 * np.sin(5 * a + 6 * k[3])[None] * (t[:, None] > 0.8)) + 0 * a, r * x[:, None] * g * np.cos(a)), 2)
        n = normals(q)
        uv = np.stack((q[..., 0], np.broadcast_to(t[:, None], q.shape[:2]), q[..., 2]), 2)
        m.add(q, GUNUNG, benih % 3, n, uv)
    return f


@lru_cache(None)
def bentuk(nama, *a):
    return cetak(dict(gerbang=_gerbang, pagoda=_pagoda, rumah_lonceng=_lonceng_rumah, lonceng=_lonceng, semangka=_semangka, meja=_meja).get(nama) or _gunung(*a))


def tembok_benteng(m, sisi, z0=12.4, z1=78.0):
    """Tembok batu miring, plester putih, beratap, ke arah z sisi."""
    L = z1 - z0
    c = V(0, 0, sisi * (z0 + z1) / 2)
    q = np.array([[-3.2, 0], [-2.2, 4.6], [2.2, 4.6], [3.2, 0]])
    p = np.stack([np.stack((q[:, 0], q[:, 1], 0 * q[:, 0] + z), 1) for z in np.linspace(-L / 2, L / 2, 9)]) + c
    n = normals(p, False)
    if n[4, 1, 1] < 0:
        p, n = p[:, ::-1], normals(p[:, ::-1], False)
    m.add(p, TANAH, 2, n, p, False)
    kotak(m, c + V(0, 6.2, 0), (1.5, 3.4, L), CAT, KERTAS, garis=0.05)
    for z in np.arange(-L / 2 + 2, L / 2, 4.0):
        for x in (-1, 1):
            m.box(c + V(0.78 * x, 6.3, z), (0.10, 0.9, 0.5), HITAM, 0)
    atap(m, c + V(0, 7.9, 0), L + 1.0, 3.6, 1.2, PUTAR_G, 0, 0.25, 0.99, 0.0)


def torii(m, c, s=1.0, R=eye3):
    for x in (-2.6, 2.6):
        a, b = c + s * (R @ V(x, 0, 0)), c + s * (R @ V(0.93 * x, 6.0, 0))
        m.rod(a, b, 0.30 * s, CAT, MERAH, 13)
        m.rod(a, b, 0.36 * s, 3, 0, 13)
        putar(m, a, s * np.array([0.42, 0.42, 0.30]), s * np.array([0, 0.6, 0.65]), CAT, ARANG, garis=0.04 * s, n=13)
    kotak(m, c + s * (R @ V(0, 4.7, 0)), s * V(6.4, 0.40, 0.36), CAT, MERAH, R, 0.05 * s)
    x = np.linspace(-1, 1, 11)
    p = [c + s * (R @ V(4.3 * u, 6.0 + 0.55 * u * u, 0)) for u in x]
    for u, w in zip(p, p[1:]):
        m.rod(u, w, 0.30 * s, CAT, MERAH, 9)
        m.rod(u, w, 0.36 * s, 3, 0, 9)
        m.rod(u + V(0, 0.36 * s, 0), w + V(0, 0.36 * s, 0), 0.22 * s, CAT, ARANG, 9)


def sakura(m, c, h=6.0, benih=0):
    r = np.random.default_rng(benih).random((4, 14))
    a, b = c, c + V(0.3 * h * (r[0, 0] - 0.5), 0.55 * h, 0.2 * h * (r[1, 0] - 0.5))
    for x, y, t in ((a, b, 0.075 * h), (b, b + h * V(0.22, 0.20, 0.05), 0.045 * h), (b, b + h * V(-0.20, 0.22, 0.02), 0.045 * h)):
        m.rod(x, y, t, CAT, BULU_TUA, 9)
        m.rod(x, y, t + 0.05, 3, 0, 9)
    for j in range(11):
        bola(m, c + h * V(0.40 * (r[0, j] - 0.5) * 2, 0.62 + 0.34 * r[1, j], 0.36 * (r[2, j] - 0.5) * 2), h * (0.15 + 0.08 * r[3, j]), CAT, garis=0.05, v=(MERAHMUDA, LIDAH, MERAHMUDA, GADING)[j % 4] if j % 5 else MERAHMUDA, n=15, b=10)


def lentera(m, c, s=1.0):
    putar(m, c, s * np.array([0.55, 0.55, 0.22, 0.20, 0.50, 0.52, 0.40, 0.02]), s * np.array([0, 0.18, 0.30, 1.30, 1.45, 1.60, 1.62, 1.63]), CAT, ABU, garis=0.03 * s, n=13)
    kotak(m, c + V(0, 1.95 * s, 0), s * V(0.62, 0.62, 0.62), PIJAR, 3, garis=0.0)
    for x in (-0.30, 0.30):
        for z in (-0.30, 0.30):
            m.rod(c + s * V(x, 1.6, z), c + s * V(x, 2.3, z), 0.07 * s, CAT, ABU, 6)
    putar(m, c + V(0, 2.25 * s, 0), s * np.array([0.02, 0.85, 0.80, 0.30, 0.10, 0.02]), s * np.array([0, 0.02, 0.16, 0.48, 0.70, 0.72]), CAT, ABU, garis=0.03 * s, n=13)


def rumah_kertas(m, c, w=9.0, d=6.0, h=4.0, R=eye3):
    """Rumah kayu berpintu kertas."""
    P = lambda x, y, z: c + R @ V(x, y, z)
    kotak(m, P(0, 0.35, 0), (w + 1.4, 0.7, d + 1.4), 44, 0.6, R, 0.05)
    kotak(m, P(0, 0.7 + h / 2, 0), (w, h, d), CAT, KREM, R, 0.05)
    for s in (-1, 1):
        for x in np.linspace(-w / 2, w / 2, 6):
            m.box(P(x, 0.7 + h / 2, s * (d / 2 + 0.05)), (0.22, h, 0.14), CAT, COKELAT, R)
        for y in (0.8, 0.7 + 0.72 * h, 0.6 + h):
            m.box(P(0, y, s * (d / 2 + 0.06)), (w, 0.18, 0.14), CAT, COKELAT, R)
        for x in np.linspace(-w / 2, w / 2, 21):
            m.box(P(x, 0.7 + 0.36 * h, s * (d / 2 + 0.04)), (0.05, 0.70 * h, 0.08), CAT, COKELAT, R)
    atap(m, P(0, 0.7 + h, 0), w + 4.0, d + 4.4, 2.8, R, 1)


def umbul(m, c, T, v=0, h=6.5, s=1.0, benih=0):
    """Panji tinggi."""
    m.rod(c, c + V(0, h * s, 0), 0.07 * s, CAT, COKELAT, 7)
    m.rod(c + V(0, h * s, 0), c + V(0, h * s, 1.3 * s), 0.05 * s, CAT, COKELAT, 6)
    u, w = np.meshgrid(np.linspace(0, 1, 5), np.linspace(0, 1, 9))
    q = np.stack((0.22 * s * np.sin(5 * w - 6 * T + benih) * (0.2 + w), h * s - 3.6 * s * w, 0.05 + 1.2 * s * u), 2) + c
    n = normals(q, False)
    for z in (1, -1):
        p = q if z > 0 else q[:, ::-1]
        m.add(p, CAT, v, z * (n if z > 0 else n[:, ::-1]))
    bola(m, c + V(0.05, h * s - 1.2 * s, 0.65 * s), V(0.10, 0.36, 0.36) * s, CAT, garis=0, v=ARANG, n=11, b=8)


def taiko(m, c, s=1.0, R=eye3):
    """Genderang besar pada kaki kayu, kulitnya menghadap +z lokal."""
    Q = R @ tilt(pi / 2)
    putar(m, c - s * (R @ V(0, 0, 1.0)), s * np.array([0.02, 1.02, 1.05, 1.32, 1.05, 1.02, 0.02]), s * np.array([0, 0.0, 0.10, 1.0, 1.90, 2.0, 2.0]), CAT, BATA, Q, 1.0, 0.04, 29)
    for z in (0.90, -0.90):
        putar(m, c + s * (R @ V(0, 0, z)) - s * (R @ V(0, 0, 0.06)), s * np.array([1.06, 1.10, 1.06]), s * np.array([0, 0.06, 0.12]), CAT, ARANG, Q, 1.0, 0.03, 29)
        putar(m, c + s * (R @ V(0, 0, z + 0.09 * np.sign(z))), s * np.array([0.02, 1.0, 1.0, 0.02]), s * np.array([-0.03, -0.02, 0.02, 0.03]), CAT, KREM, Q, 1.0, 0, 29)
    for x in (-1, 1):
        for z in (-0.6, 0.6):
            m.rod(c + s * (R @ V(1.2 * x, -1.9, z)), c + s * (R @ V(0.8 * x, -0.6, z)), 0.12 * s, CAT, COKELAT, 8)


def bunga_merah(m):
    m.rod(V(0, 0, 0), V(0.02, 0.62, 0), 0.022, CAT, HIJAU, 5)
    for j in range(6):
        a = pi * j / 3
        e = V(sin(a), 0, cos(a))
        p = [V(0.02, 0.62, 0) + 0.26 * u * e + V(0, 0.24 * sin(2.4 * u), 0) for u in (0, 0.5, 1.0)]
        for x, y in zip(p, p[1:]):
            m.rod(x, y, 0.030, CAT, MERAH, 4)


def obor(m, c, T, s=1.0, benih=0):
    from benda import nyala
    m.rod(c, c + V(0, 2.4 * s, 0), 0.07 * s, CAT, COKELAT, 7)
    putar(m, c + V(0, 2.3 * s, 0), s * np.array([0.05, 0.24, 0.28]), s * np.array([0, 0.10, 0.34]), CAT, BESI, garis=0.02, n=9)
    nyala(m, c + V(0, 2.45 * s, 0), 0.46 * s, T, benih)


def badai(m, fajar=0.0):
    """Kubah awan badai; fajar 0..1 = cahaya di ufuk -x. Lebar belahan langit dibaca dari uniform glint."""
    q = roundmesh(61, 31)
    m.add(m.eye + 330 * q, BADAI, float(np.clip(fajar, 0, 0.999)), -q, q)
