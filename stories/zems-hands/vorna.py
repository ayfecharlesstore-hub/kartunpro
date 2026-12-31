"""Vorna, Ratu Es (cerita ini saja): rambut hitam nila sebahu berponi rata dan berujung beku, mahkota paku es, kerah bulu besar, gaun plum, jubah nila, tongkat kristal ungu."""
from math import cos, pi, sin

import numpy as np
import tokoh as K
import warga  # noqa: F401  (urutan pembungkus dandan)
from engine.core import V, align, eye3, lerp, normals, roll, rot, tilt, unit
from pasukan_es import bong, duri
from salju import BIBIR, BULU, ES, GAUN, GAUN2, KELOPAK, K_VORNA, PUCAT, RAJUT, R_VORNA, SALJU_, UNGU_C, bola_wol
from tetap import DIAM, KULIT as KULIT_T, SKALA, juntai, lembar
from tokoh import ARANG, CAT, HITAM, LAVENDER, S, bola, muka, polos, putar

K.SPEC["vorna"] = polos("Vorna", "#ccd6ff", "#7f1a61", "#7f1a61", "#e08cc0", 1.05)
K.PAKAIAN["vorna"] = ((CAT, GAUN), (.74, CAT, GAUN), ("celana", .3, CAT, GAUN2), HITAM)
K.LENGAN_KULIT["vorna"] = K_VORNA
SKALA["vorna"] = 1.24
KULIT_T["vorna"] = (CAT, K_VORNA)
DIAM["vorna"] = dict(ka=(-.56, 1.52, .22), ki=(.56, 1.52, .22))
KINI = dict(mahkota=1.0, miring=0.0, gaya="ratu", mengembang=0.0, rok=0.0)               # mahkota 0 = sudah lepas; gaya "rajut" sesudah kapok


def mahkota(m, c, H, s=1.0):
    """Lingkar perak gelap dengan sembilan paku es, yang depan paling tinggi, dan satu permata ungu."""
    putar(m, c, s * np.array([.43, .47, .47, .43]), s * np.array([0, .01, .10, .11]), ES, 1, H, 1, .020 * s, 19)
    for j in range(9):
        a = 2 * pi * j / 9
        L = .34 + .34 * (.5 + .5 * cos(a)) ** 1.5 + .10 * (j % 2)
        duri(m, c + s * (H @ V(.43 * sin(a), .09, .43 * cos(a))), H @ V(.34 * sin(a), 1, .34 * cos(a)), s * L, s * .085, 2, .020 * s)
    putar(m, c + s * (H @ V(0, -.03, .475)), s * np.array([.004, .075, .004]), s * np.array([0, .10, .21]), UNGU_C, .8, H, .7, .018 * s, 6)


def rambut(m, k, H, T):
    K.cepak(m, k, H, R_VORNA)
    s = np.linspace(.80, 2 * pi - .80, 45)[None]                               # tirai rambut lurus sampai bahu, ujungnya beku pucat
    t = np.linspace(0, 1, 13)[:, None]
    sisi = np.minimum(s - .80, 2 * pi - .80 - s)
    y = .34 - (.98 - .16 * np.exp(-(sisi / .30) ** 2)) * t
    r = .505 + .085 * np.sin(pi * np.minimum(1, t * .95)) + .012 * np.cos(11 * s) * t + .05 * t
    q = np.stack((r * np.sin(s), y, r * np.cos(s) * .97), 2) + (t[..., None] ** 2) * (.9 * K.SERET[0])
    p = q @ H.T + k
    n = normals(p, False)
    if (n * (p - k)).sum(-1).mean() < 0:
        p, n = p[:, ::-1], normals(p[:, ::-1], False)
    m.add(p, CAT, R_VORNA, n)
    m.add(p + .026 * n, 3, n=n)
    m.add(p[:, ::-1] - .012 * n[:, ::-1], CAT, R_VORNA, -n[:, ::-1])
    for j in range(15):                                                        # ujung beku
        a = .86 + (2 * pi - 1.72) * j / 14
        e = V(.615 * sin(a), -.60 + .14 * np.exp(-((min(a, 2 * pi - a) - .8) / .30) ** 2), .60 * cos(a)) + .9 * K.SERET[0]
        duri(m, k + H @ e, H @ V(.10 * sin(a), -1, .10 * cos(a)), .20 + .05 * (j % 2), .085, 2, .016)
    x = np.linspace(-1, 1, 25)[None]                                           # poni rata
    t = np.linspace(0, 1, 7)[:, None]
    X = x * lerp(.30, .43, t)
    Y = lerp(.45, .150, t) + .012 * np.cos(14 * x) * t - .02 * x * x * t
    q = np.array([[muka(a, b, 1.05, .050 + .035 * sin(pi * u)) for a, b in zip(X[i], np.broadcast_to(Y[i], X[i].shape))] for i, u in enumerate(t[:, 0])])
    p = q @ H.T + k
    n = normals(p, False)
    if (n[3, 12] @ H[:, 2]) < 0:
        p, n = p[:, ::-1], normals(p[:, ::-1], False)
    m.add(p, CAT, R_VORNA, n)
    m.add(p + .020 * n + .020 * unit(p - p.mean((0, 1))), 3, n=n)


def gaun(m, T, o, A, hip, B, bd, kembang=0.0):
    """Rok panjang sampai salju; tepinya bergerigi es."""
    dasar = o[1] + .02
    H = hip[1] - dasar
    t = np.linspace(0, 1, 11)[:, None]
    a = np.linspace(0, 2 * pi, 41)[None]
    lip = .055 * np.cos(9 * a + 1.2 * np.sin(1.3 * T)) * t ** 1.3
    R = .335 + (.50 + .12 * kembang + .42 * KINI["rok"]) * t ** 1.45 + lip
    y = .30 - (H + .30) * t
    q = np.stack((R * np.sin(a), y + 0 * a, .92 * R * np.cos(a)), 2)
    pus = np.asarray(o, float) * V(1, 0, 1) + V(0, hip[1], 0)
    p = np.array([lerp(hip + q[i] @ (B if u < .15 else A).T, pus + q[i] @ A.T, min(1, 1.6 * u)) for i, u in enumerate(t[:, 0])])
    p = p + (t[..., None] ** 2) * (A @ (1.4 * K.SERET[0]))
    n = normals(p)
    if (n * (p - p.mean(1, keepdims=True))).sum(-1).mean() < 0:
        p, n = p[:, ::-1], normals(p[:, ::-1])
    m.add(p, CAT, GAUN, n)
    m.add(p + .026 * n, 3, n=n)
    e = p[-1]
    for j in range(0, 40, 2):
        u = unit(e[j] - e[:-1].mean(0))
        duri(m, e[j] + V(0, .10, 0) + .01 * u, u * .55 + V(0, .9, 0), .17 + .05 * (j % 4), .060, 2, .014)
    b_ = np.linspace(-1, 1, 9)[None]                                            # panel depan pucat dengan tepi es
    q = []
    for i, u in enumerate(t[:, 0]):
        w = b_[0] * lerp(.34, .42, u)
        r_ = .335 + (.50 + .12 * kembang + .42 * KINI["rok"]) * u ** 1.45 + .055 * np.cos(9 * w + 1.2 * np.sin(1.3 * T)) * u ** 1.3 + .022
        l_ = np.stack((r_ * np.sin(w), np.full(9, .30 - (H + .30) * u), .92 * r_ * np.cos(w)), 1)
        q.append(lerp(hip + l_ @ (B if u < .15 else A).T, pus + l_ @ A.T, min(1, 1.6 * u)) + u ** 2 * (A @ (1.4 * K.SERET[0])))
    q = np.array(q[1:])
    n = normals(q, False)
    if n[4, 4] @ A[:, 2] < 0:
        q, n = q[:, ::-1], normals(q[:, ::-1], False)
    m.add(q, CAT, KELOPAK, n)
    for k_ in (0, -1):
        for x, y in zip(q[:, k_], q[1:, k_]):
            m.rod(x, y, .026, ES, 2, 6)
            m.rod(x, y, .040, 3, 0, 6)
    putar(m, hip, K.W * np.array([1.02, 1.17, 1.17, 1.02]), [.24, .26, .37, .39], ES, 1, B, .88, .018, 25)
    putar(m, bd(0, .22, .345), [.004, .085, .004], [0, .10, .20], UNGU_C, .7, B, .5, .018, 6)


def jubah(m, T, o, A, hip, B, kembang=0.0):
    """Jubah nila di belakang, menyapu salju."""
    u = np.linspace(-1, 1, 21)[None]
    t = np.linspace(0, 1, 13)[:, None]
    a = pi + u * lerp(.95, 1.02 + .25 * kembang, t)
    r = .40 + (.70 + .45 * kembang) * t ** 1.2 + .05 * np.cos(8 * u + 1.7 * T) * t
    y = 1.02 - (1.02 + hip[1] - o[1] - .04) * t + .10 * kembang * np.sin(3 * t) + .0 * u
    q = np.stack((r * np.sin(a), y + 0 * u, r * np.cos(a) - .28 * t ** 2), 2)
    q = q + (t[..., None] ** 1.5) * (1.8 * K.SERET[0] + V(.05 * sin(1.9 * T), 0, -.10 * kembang))
    p = np.array([hip + lerp(q[i] @ B.T, q[i] @ A.T, w) for i, w in enumerate(np.minimum(1, 1.8 * t[:, 0]))])
    lembar(m, p, (CAT, R_VORNA), (CAT, KELOPAK), .022, arah=np.broadcast_to(p - (hip + V(0, .3, 0)), p.shape))
    for j in range(1, 20, 2):
        duri(m, p[-1, j] + V(0, .16, 0), unit((p[-1, j] - hip) * V(1, 0, 1)) * .4 + V(0, -.05, 0) + V(0, -.5, 0), .26, .07, 2, .014)


def kerah(m, bd, B, T):
    """Kerah bulu putih besar mengelilingi bahu."""
    for j in range(17):
        a = 2 * pi * j / 17
        d = (1 - cos(a)) / 2
        c = bd(.55 * sin(a), 1.00 + .24 * d, .40 * cos(a) - .05)
        r = .165 + .085 * d
        bola(m, c, V(r, .92 * r, r), CAT, B @ rot(a), .024, BULU, 11, 8)
    for j in range(13):
        a = 2 * pi * (j + .5) / 13
        bola(m, bd(.40 * sin(a), 1.12 + .14 * (1 - cos(a)) / 2, .29 * cos(a) - .04), .115, CAT, B, .020, BULU, 9, 7)
    for d in (-1, 1):                                                          # kristal bahu
        for x, L, r in (((.62, 1.02, .02), .50, .10), ((.72, .92, -.12), .38, .085), ((.66, .95, .16), .32, .08)):
            duri(m, bd(x[0] * d, x[1], x[2]), B @ V(.75 * d, .85, .6 * x[2]), L, r, 2, .020)


def celemek_wol(m, bd):
    K.panel(m, bd, .02, .84, .95, K.KERTAS)
    for d in (-1, 1):
        t = [(.17 * d, .84, .385), (.20 * d, 1.0, .33), (.22 * d, 1.10, .17)]
        for x, y in zip(t, t[1:]):
            m.rod(bd(*x), bd(*y), .030, CAT, K.KERTAS, 7)
    bola_wol(m, bd(.12, .22, .50), .12, K.MERAH)


_dandan, _wajah = K.dandan, K.wajah


def dandan(m, T, nama, o, yaw, k, H, B, tangan, duduk, baju_=None):
    _dandan(m, T, nama, o, yaw, k, H, B, tangan, duduk, baju_)
    if nama != "vorna":
        return
    A = rot(yaw)
    hip = k - B @ V(0, 1.49, .082)
    bd = lambda x, y, z: hip + B @ V(x, y, z)
    kb = KINI["mengembang"]
    gaun(m, T, np.asarray(o, float), A, hip, B, bd, kb)
    if KINI["gaya"] == "ratu":
        jubah(m, T, np.asarray(o, float), A, hip, B, kb)
    else:
        celemek_wol(m, bd)
    kerah(m, bd, B, T)
    rambut(m, k, H, T)
    if KINI["mahkota"] > .5:
        q = KINI["miring"]
        mahkota(m, k + H @ (V(.10 * q, .37 - .03 * abs(q), 0) + .25 * K.SERET[0]), H @ roll(-.42 * q) @ tilt(.12 * q))
    for i, d in enumerate((-1, 1)):                                            # manset bulu
        t = tangan[i]
        sh = bd(K.W * .92 * d, .872, .034)
        l = K.siku(B, d, t, hip)
        c = sh + .80 * (t - sh) + 4 * .8 * .2 * l
        ax = align(unit(t - sh + 4 * (1 - 1.6) * l))
        for j in range(8):
            a = 2 * pi * j / 8
            bola(m, c + ax @ V(.085 * sin(a), 0, .085 * cos(a)), .062, CAT, ax, .014, BULU, 9, 6)


def wajah(m, k, H, nama, T, **a):
    _wajah(m, k, H, nama, T, **a)
    if nama != "vorna":
        return
    M = K.Muka(m, k, H, K.SPEC["vorna"].ratio)
    mt = a.get("mata", 1.0)
    for d in (-1, 1):                                                          # kelopak ungu dan bulu mata
        h = .092 * mt
        cx, cy = .152 * d, -.005
        if h > .03:
            M.garis([(cx + .088 * x, cy + (h + .010) * np.sqrt(max(0, 1 - x * x * .92)) + .004) for x in np.linspace(-1, 1, 9)], .021, CAT, KELOPAK, .020)
        for x, y in ((.092, .045), (.105, .010)):
            M.garis([(cx + x * d, cy + y * mt), (cx + (x + .060) * d, cy + y * mt + .038)], .012, HITAM, 0, .024)
    b = a.get("buka", 0.0)
    if b <= .07 and a.get("tawa", 0) < .3:                                     # bibir plum saat mulut tertutup
        s_ = a.get("senyum", .3)
        M.garis([(.075 * x, -.205 + .062 * s_ * (x * x - .4)) for x in np.linspace(-1, 1, 9)], .021, CAT, BIBIR, .016)
        M.garis([(.080 * x, -.205 + .070 * s_ * (x * x - .4)) for x in np.linspace(-1, 1, 9)], .008, HITAM, 0, .036)
    for d in (-1, 1):                                                          # pipi beku: dua goresan pucat
        for j in (0, 1):
            M.garis([((.245 + .035 * j) * d, -.105 - .012 * j), ((.262 + .035 * j) * d, -.150 - .012 * j)], .009, CAT, K.MERAHMUDA, .014)


K.dandan, K.wajah = dandan, wajah


# ------------------------------------------------------------ tongkat
PATAH = .55                                                                    # tinggi patahan dari genggaman
P_TONGKAT = (1.62, 1.18)                                                       # panjang ke bawah dan ke atas dari genggaman


def tongkat_es(m, c, D, T=0.0, nyala=0.0, bagian=None):
    """c = titik genggaman, D ke arah kepala tongkat. bagian: "bawah" / "atas" = belahan tongkat yang patah."""
    from pantau import tongkat
    R = align(unit(np.asarray(D, float)))
    b, t = P_TONGKAT

    def g():
        y0, y1 = (-b, t) if bagian is None else (-b, PATAH) if bagian == "bawah" else (PATAH, t)
        if bagian != "atas":
            putar(m, c, [.02, .055, .060, .050, .02], [-b, -b + .10, -.4, y1 - .02, y1], ES, 1, R, 1, .024, 8)
            duri(m, c - (b - .06) * R[:, 1], -R[:, 1], .28, .062, 2, .020)
            for y in (-.28, .26):
                putar(m, c, [.06, .085, .085, .06], [y - .05, y - .04, y + .04, y + .05], CAT, K.EMAS, R, 1, .016, 11)
        else:
            putar(m, c, [.02, .050, .050, .02], [y0, y0 + .02, t - .1, t - .08], ES, 1, R, 1, .024, 8)
        if bagian:                                                             # ujung patahan yang tajam
            duri(m, c + PATAH * R[:, 1], (R[:, 1] if bagian == "bawah" else -R[:, 1]) + .3 * R[:, 0], .16, .045, 2, .014)
        if bagian == "bawah":
            return
        k = c + (t + .30) * R[:, 1]
        for j in range(6):                                                     # bintang salju bersudut enam
            a = pi / 3 * j
            d = R @ V(sin(a), cos(a), 0)
            duri(m, k + .10 * d, d, .52 if j != 3 else .24, .075, 2, .022)
            if j != 3:
                for e in (-1, 1):
                    duri(m, k + .30 * d, d + .9 * e * (R @ V(cos(a), -sin(a), 0)), .20, .045, 2, .014)
        putar(m, k - .17 * R[:, 1], [.005, .15, .15, .005], [0, .11, .23, .34], UNGU_C, .55 + .45 * nyala, R, .85, .024, 7)
        putar(m, k - .10 * R[:, 1], [.005, .08, .005], [0, .10, .20], UNGU_C, 1.0, R, 1.35, 0, 7)
    tongkat(m, c, R[:, 1], 0, P_TONGKAT, gambar=g)
    return c + (t + .30) * R[:, 1]
