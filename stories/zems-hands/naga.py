"""Naga es sebesar gunung: leher berlapis lempeng es, mahkota tanduk, sayap selaput beku, mata dan tenggorokan ungu. Tersusun dari bongkah terpisah, jadi bisa terbelah lurus lalu runtuh menjadi salju."""
from functools import lru_cache
from math import cos, pi, sin

import numpy as np
from engine.core import Mesh, V, align, ease, eye3, lerp, normals, roll, rot, tilt, unit
from salju import NAGA_E, UNGU_C
from scipy.interpolate import PchipInterpolator
from tokoh import HITAM

SK = 9.0                                                                       # besar naga; kepalanya setinggi 70-80 satuan
ON = V(0, 0, -112.0)                                                           # pangkal lehernya, jauh di belakang kota


def _lathe(m, a, D, r, h, v, garis, n=9, depth=1.0, R=None, k=NAGA_E):
    from tokoh import putar
    putar(m, a, r, h, k, v, align(unit(D)) if R is None else R, depth, garis, n)


class Bagian:
    """Mencatat batas titik tiap bongkah supaya bisa jatuh sendiri-sendiri."""

    def __init__(self, m):
        self.m, self.b = m, []

    def __call__(self):
        self.b.append(self.m.count)


def bingkai(D, atas=V(0, 1, 0)):
    """z = D, y sedekat mungkin ke atas."""
    z = unit(np.asarray(D, float))
    x = np.cross(atas, z)
    x = unit(x) if np.linalg.norm(x) > 1e-3 else V(1, 0, 0)
    return np.column_stack((x, np.cross(z, x), z))


#             pangkal  ... kepala (koordinat naga, satuan SK)
SIKAP = dict(tegak=((0, 1.2, -1.2), (.85, 3.0, -1.9), (.65, 4.8, -1.6), (-.35, 6.2, -.2), (0, 6.7, 1.7)), lurus=((0, 1.2, -1.2), (.12, 3.0, -1.9), (.08, 4.8, -1.6), (0, 6.2, -.2), (0, 6.6, 1.8)), rendah=((0, 1.2, -1.2), (1.35, 2.9, -2.0), (1.25, 4.6, -1.6), (.2, 5.2, .6), (-.35, 4.5, 3.2)),
             rumah=((0, -7.0, -1.2), (.4, -5.4, -1.8), (.3, -4.0, -1.5), (-.2, -2.6, -.6), (0, -2.0, 1.2)))


def sikap(a, b, w):
    return np.array(SIKAP[a], float) * (1 - w) + np.array(SIKAP[b], float) * w


def naga(m, T, titik, o=ON, s=SK, arah=V(0, -.45, 1), buka=.2, sayap=0.0, retak=0.0, miring=0.0, nyala=1.0, yaw=0.0, catat=None):
    """titik = lima titik leher (satuan naga); arah = arah moncong; sayap = sudut kepak; retak 0..1 = garis biru di tubuhnya. Mengembalikan (letak kepala, kerangkanya)."""
    b = catat or (lambda: None)
    A = rot(yaw)
    W = lambda p: o + s * (A @ np.asarray(p, float))
    g = .030 * s
    rt = .49 * min(1.0, max(0.0, retak))
    f = PchipInterpolator(np.linspace(0, 1, 5), np.asarray(titik, float))
    u = np.linspace(0, 1, 10)
    X = f(u)
    X[:, 0] += .16 * np.sin(1.1 * T + 4 * u) * u * (1 - rt)
    r = np.interp(u, [0, .25, .6, 1], [2.25, 1.62, 1.12, .92])
    for i in range(9):                                                         # leher: lempeng bertumpuk
        a, c = W(X[i]), W(X[i + 1])
        D = c - a
        L = float(np.linalg.norm(D)) / s
        R = bingkai(D, A @ V(0, .25, -1)) @ tilt(pi / 2)                        # y sepanjang leher, z = sisi punggung ke belakang
        R = np.column_stack((R[:, 0], unit(D), np.cross(R[:, 0], unit(D))))
        blk = R[:, 2] if R[:, 2] @ (A @ V(0, .3, -1)) > 0 else -R[:, 2]
        _lathe(m, a, D, s * r[i] * np.array([.02, .72, .96, 1.10, .80, .02]), s * L * np.array([-.10, -.08, .20, .86, 1.10, 1.12]), 0 + rt, g, 10)
        b()
        _lathe(m, a - .46 * s * r[i] * blk, D, s * r[i] * np.array([.02, .58, .70, .52, .02]), s * L * np.array([-.02, .0, .45, .98, 1.0]), 1 + rt, .8 * g, 8)
        b()
        _lathe(m, a + .5 * D + .72 * s * r[i] * blk, blk + .55 * unit(D) * -1, s * r[i] * np.array([.30, .38, .02]), s * r[i] * np.array([0, .12, 1.45 - .25 * u[i]]), 2 + rt, .8 * g, 6)
        b()
        for d in (-1, 1):
            if i % 2 == 0:
                _lathe(m, a + .5 * D + .80 * s * r[i] * d * R[:, 0], d * R[:, 0] + .4 * blk, s * r[i] * np.array([.18, .24, .02]), s * r[i] * np.array([0, .10, .80]), 2 + rt, .7 * g, 6)
                b()
    # dada, bahu, dan kaki depan yang bertumpu
    for c, h, q, v in ((V(0, -1.6, -1.6), 2.1, 2.3, 0), (V(0, -4.6, -2.4), 3.4, 2.6, 0)):
        _lathe(m, W(X[0] + c), A @ V(0, 1, .25), s * q * np.array([.02, .75, 1, .85, .02]), s * h * np.array([0, .04, .45, .95, 1.1]), v + rt, g, 10, 1.0)
        b()
    for d in (-1, 1):
        a, c, e = X[0] + V(1.5 * d, .2, .2), X[0] + V(2.7 * d, -1.7, 1.2), X[0] + V(2.3 * d, -5.0, 2.4)
        for p, q, r0, r1, v in ((a, c, .95, .70, 0), (c, e, .62, .55, 0)):
            _lathe(m, W(p), A @ (q - p), s * np.array([.02, .8 * r0, r0, r1, .02]), s * np.linalg.norm(q - p) * np.array([-.12, -.10, .15, .95, 1.08]), v + rt, g, 9)
            b()
        _lathe(m, W(a + V(.2 * d, .5, -.3)), A @ V(.7 * d, 1, -.3), s * np.array([.55, .70, .02]), s * np.array([0, .3, 2.0]), 2 + rt, g, 7)
        b()
    # kepala
    H = bingkai(A @ np.asarray(arah, float)) @ roll(miring)
    c = W(X[-1]) + .60 * s * H[:, 2]
    s0, s, g = s, 1.95 * s, 1.35 * g
    K = lambda x, y, z: c + s * (H @ V(x, y, z))
    P = lambda R_: H @ R_ @ tilt(pi / 2)                                       # sumbu putar ke depan
    _lathe(m, K(0, 0, -.45), None, s * np.array([.02, .62, .86, .78, .50, .02]), s * np.array([-.25, -.20, .15, .60, 1.0, 1.02]), 0 + rt, g, 10, .86, P(eye3))                       # tengkorak
    b()
    _lathe(m, K(0, .06, .40), None, s * np.array([.02, .58, .50, .40, .34, .02]), s * np.array([-.12, -.08, .45, 1.05, 1.42, 1.50]), 0 + rt, g, 9, .62, P(tilt(.10)))                    # moncong
    b()
    for d in (-1, 1):                                                          # alis tebal, mata, lubang hidung
        _lathe(m, K(.52 * d, .60, .10), None, s * np.array([.02, .20, .17, .02]), s * np.array([-.10, 0, .66, .92]), 2 + rt, .8 * g, 7, .62, P(rot(-.42 * d) @ tilt(.36)))
        b()
        E = rot(.50 * d) @ roll(.38 * d) @ tilt(-.30)                            # mata: miring turun ke hidung, bercelah hitam
        for q_, r_, k_, v_, z_ in ((.300, 1, HITAM, 0, 0), (.255, .5, UNGU_C, .50 + .45 * nyala, .045)):
            _lathe(m, K(.40 * d, .27, .62) + s * z_ * (H @ E)[:, 2], None, s * q_ * np.array([.01, 1, .01]), s * np.array([-.12, 0, .13]), v_, r_ * .5 * g if k_ == HITAM else 0, 9, .62, P(E), k_)
            b()
        _lathe(m, K(.40 * d, .27, .62) + s * .075 * (H @ E)[:, 2], None, s * np.array([.01, .060, .01]), s * np.array([-.12, 0, .135]), 0, 0, 8, 2.5, P(E), HITAM)
        b()
        for x, y, z, L, q, w in ((.42, .52, -.30, 2.3, .23, V(.55 * d, .62, -1)), (.62, .20, -.35, 1.45, .19, V(.95 * d, .15, -1)), (.60, -.20, -.20, .95, .15, V(1.0 * d, -.35, -.8)), (.20, .66, -.35, 1.25, .16, V(.16 * d, 1, -.9))):
            e = H @ unit(w)
            _lathe(m, K(x * d, y, z), e, s * q * np.array([.85, 1, .62, .02]), s * L * np.array([0, .12, .55, 1.0]), 2 + rt, .8 * g, 6)
            b()
        for j, z in enumerate((.62, .92, 1.22, 1.50)):                         # gigi atas
            _lathe(m, K((.40 - .075 * j) * d, -.10, z + .12), H @ V(.05 * d, -1, .06), s * np.array([.075, .085, .01]), s * np.array([0, .05, (.34, .26, .30, .42)[j]]), 1, .5 * g, 6)
            b()
    J = H @ tilt(.12 + .62 * buka)                                              # rahang bawah
    j0 = K(0, -.26, -.05)
    KJ = lambda x, y, z: j0 + s * (J @ V(x, y, z))
    _lathe(m, j0, None, s * np.array([.02, .52, .46, .34, .26, .02]), s * np.array([-.10, -.05, .60, 1.25, 1.62, 1.70]), 0 + rt, g, 9, .42, J @ tilt(pi / 2))
    b()
    if buka > .12:
        _lathe(m, KJ(0, .10, .10), None, s * np.array([.01, .30, .26, .18, .01]), s * np.array([0, .10, .55, 1.1, 1.3]), .30 + .55 * nyala, 0, 8, .40, J @ tilt(pi / 2), UNGU_C)
        b()
    for d in (-1, 1):
        for i, z in enumerate((.62, .95, 1.28, 1.52)):
            _lathe(m, KJ((.36 - .070 * i) * d, .10, z), J @ V(.05 * d, 1, .05), s * np.array([.065, .075, .01]), s * np.array([0, .05, (.24, .22, .26, .34)[i]]), 1, .5 * g, 6)
            b()
    for x in (-.14, .14, 0):
        _lathe(m, KJ(x, -.16, 1.05 if x else 1.45), J @ V(.3 * x, -1, -.35), s * np.array([.12, .14, .01]), s * np.array([0, .08, .62]), 2 + rt, .7 * g, 6)
        b()
    s, g = s0, g / 1.35
    # sayap
    for d in (-1, 1):
        a0 = X[0] + V(1.5 * d, 1.3, -.7)
        k = sayap
        siku = a0 + V(3.4 * d * cos(1.02 + .4 * k), 3.4 * sin(1.02 + .4 * k), -.9)
        ujung = [siku + L * unit(V(d * cos(q + .55 * k), sin(q + .55 * k), z)) for L, q, z in ((6.6, 1.22, -.10), (6.2, .66, -.16), (5.4, .08, -.22), (4.2, -.62, -.25))]
        for p, q, r0, r1 in ((a0, siku, .46, .34), *[(siku, z, .22, .07) for z in ujung]):
            _lathe(m, W(p), A @ (q - p), s * np.array([.02, r0, r1, .02]), s * np.linalg.norm(q - p) * np.array([-.03, .02, .97, 1.04]), 0 + rt, g, 7)
            b()
        _lathe(m, W(siku), A @ V(.2 * d, 1, .1), s * np.array([.26, .30, .02]), s * np.array([0, .2, 1.3]), 2 + rt, g, 6)
        b()
        tepi = [*ujung, X[0] + V(1.9 * d, -1.6, -1.2)]
        for z0, z1 in zip(tepi, tepi[1:]):
            q = []
            for w in np.linspace(0, 1, 7):
                e = lerp(z0, z1, w)
                e = e - (.26 * sin(pi * w) + .05 * (int(round(6 * w)) % 2)) * (e - siku)
                q.append([W(lerp(siku, e, h) + V(0, 0, -.25 * sin(pi * h))) for h in (.05, .35, .7, 1)])
            q = np.array(q)
            n = normals(q, False)
            for p_, n_ in ((q, n), (q[:, ::-1] - .05 * s * n[:, ::-1], -n[:, ::-1])):
                m.add(p_, NAGA_E, 3 + rt, n_, p_, False)
            b()
    return c, H


# ------------------------------------------------------------ terbelah
def _bag_titik(batas, n):
    i = np.zeros(n, int)
    a = 0
    for j, z in enumerate(batas):
        i[a:z] = j
        a = z
    return i


@lru_cache(None)
def _belahan(kunci):
    """Potong bentuk naga pada pose kunci di bidang x = 0. Hasil per sisi: (titik, segitiga, nomor bongkah, awal penampang)."""
    m = Mesh()
    m.eye = V(0, 0, 0)
    b = Bagian(m)
    POSE[kunci](m, b)
    v, idx = m.pack()
    v = np.array(v, "f4")
    bag = _bag_titik(b.b, len(v))
    out = []
    t3 = idx[: len(idx) // 3 * 3].reshape(-1, 3)
    d = v[:, 0]
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    a, c = np.concatenate((t3[:, 0], t3[:, 1])), np.concatenate((t3[:, 1], t3[:, 2]))
    kel = connected_components(coo_matrix((np.ones(len(a)), (a, c)), (len(v), len(v))), directed=False)[1]
    for tanda in (-1, 1):
        def campur(a, b_):
            u = (d[a] / (d[a] - d[b_]))[:, None].astype("f4")
            w = v[a] + u * (v[b_] - v[a])
            w[:, 9:] = v[a, 9:]
            return w
        ada = (tanda * d >= 0)[t3]
        nk = ada.sum(1)
        V_, B_, I_, G_, K_, GB, N = [v], [bag], [t3[nk == 3]], [], [], [], len(v)
        for jml in (1, 2):
            x = nk == jml
            t = t3[x]
            p = np.argmax(ada[x] if jml == 1 else ~ada[x], 1)
            a, b_, e = (t[np.arange(len(t)), (p + q) % 3] for q in range(3))
            P1, P2 = campur(a, b_), campur(a, e)
            L = len(t)
            i1, i2 = N + np.arange(L), N + L + np.arange(L)
            V_ += [P1, P2]
            B_ += [bag[a], bag[a]]
            N += 2 * L
            I_ += [np.stack((a, i1, i2), 1)] if jml == 1 else [np.stack((b_, e, i2), 1), np.stack((b_, i2, i1), 1)]
            isi = v[a, 9] != 3
            G_.append(np.stack((P1[isi, :3], P2[isi, :3]) if jml == 1 else (P2[isi, :3], P1[isi, :3]), 1))
            K_.append(kel[a][isi])
            GB.append(bag[a][isi])
        w, ix, bg = np.concatenate(V_), np.concatenate(I_), np.concatenate(B_)
        pk = np.unique(ix)
        peta = np.zeros(len(w), "i4")
        peta[pk] = np.arange(len(pk))
        w, ix, bg = w[pk], peta[ix], bg[pk]
        g, k, gb = np.concatenate(G_), np.concatenate(K_), np.concatenate(GB)
        _, k = np.unique(k, return_inverse=True)
        jml = np.bincount(k)
        pusat = np.stack([np.bincount(k, g[:, :, q].mean(1)) / jml for q in range(3)], 1)[k]
        q = np.stack((pusat, g[:, 0], g[:, 1]), 1).reshape(-1, 3)
        u = np.zeros((len(q), 11), "f4")
        u[:, :3], u[:, 6:9], u[:, 3] = q, q, -tanda
        u[:, 9], u[:, 10] = NAGA_E, 4
        t = np.arange(len(q), dtype="i4").reshape(-1, 3)
        V2 = np.concatenate((w, u))
        B2 = np.concatenate((bg, np.repeat(gb, 3)))
        c0 = np.zeros((B2.max() + 1, 3))
        n_ = np.bincount(B2, minlength=len(c0))
        for q in range(3):
            c0[:, q] = np.bincount(B2, V2[:, q], len(c0)) / np.maximum(n_, 1)
        out.append((V2, np.concatenate((ix.ravel(), ((t[:, ::-1] if ARAH_POTONG else t) + len(w)).ravel())).astype("i4"), B2, c0))
    return out


ARAH_POTONG = 1
POSE = {}                                                                      # nama -> fungsi(m, catat), diisi scene.py


def belah(m, kunci, t, lama=6.0):
    """Naga yang sudah terkena: retak lurus, kedua belahan menjauh pelan, lalu tiap bongkah lepas dari atas, jatuh, dan mengecil jadi salju. t = detik sejak terbelah."""
    q = np.random.default_rng(17)
    acak = q.random((4, 400))
    s = ease(.0, .10, t) * .9 + 13.0 * ease(.25, 3.4, t) ** 1.2                 # celah
    a = .155 * ease(.35, 3.6, t) ** 1.3
    sisa = []
    for d, (v, i, bg, c0) in zip((-1, 1), _belahan(kunci)):
        n = len(c0)
        h = np.clip(c0[:, 1] / 95, 0, 1)
        t0 = .95 + 1.7 * (1 - h) + .55 * acak[0, :n]                            # bongkah teratas lepas lebih dulu
        x = np.maximum(0, t - t0)
        R0 = roll(-d * a)
        poros = V(d * 9.0, 0, ON[2])
        pus = (c0 - poros) @ R0.T + poros + V(d * s, 0, 0)
        jatuh = np.stack((d * (2 + 5 * acak[1, :n]) * x, -.5 * 26 * x * x, (acak[2, :n] - .4) * 8 * x), 1)
        kecil = 1 - np.clip(x / (1.5 + .7 * acak[3, :n]), 0, 1) ** 1.6
        w = (np.stack((acak[1, :n] - .5, acak[2, :n] - .5, acak[3, :n] - .5), 1) * 2.4) * x[:, None]
        th = np.linalg.norm(w, axis=1, keepdims=True)
        k = w / np.maximum(th, 1e-9)
        K = np.zeros((n, 3, 3))
        K[:, 0, 1], K[:, 0, 2], K[:, 1, 0], K[:, 1, 2], K[:, 2, 0], K[:, 2, 1] = -k[:, 2], k[:, 1], k[:, 2], -k[:, 0], -k[:, 1], k[:, 0]
        R = (eye3 + np.sin(th)[:, :, None] * K + (1 - np.cos(th))[:, :, None] * (K @ K)) @ R0
        if t > 5.4:
            continue
        ok = kecil > .03
        ada = ok[bg]
        z = np.array(v, "f4")
        z[:, :3] = np.einsum("nij,nj->ni", R[bg], v[:, :3] - c0[bg]) * kecil[bg][:, None] + (pus + jatuh)[bg]
        z[:, 3:6] = np.einsum("nij,nj->ni", R[bg], v[:, 3:6])
        t3 = i.reshape(-1, 3)
        t3 = t3[ada[t3[:, 0]]]
        m.v.append(z)
        m.i.append((t3 + m.count).ravel().astype("i4"))
        m.count += len(z)
        sisa.append((pus + jatuh, x, kecil))
    return sisa


__all__ = ["naga", "belah", "sikap", "SK", "ON", "POSE", "bingkai"]
