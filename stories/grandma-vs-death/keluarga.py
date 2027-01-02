"""Tokoh cerita ini: Grandma Margaret, Tommy, dan Death beserta sabitnya."""
from functools import lru_cache
from math import cos, pi, sin

import numpy as np
import pantau
import tetap as TP
import tokoh as K
from benda import kotak, tempel
from engine.core import V, ease, eye3, lerp, normals, roll, rot, tilt, unit
from potong import Bentuk, tabur
from rumah import JUBAH_K, PIJAR_
from tetap import DIAM, KULIT, LETAK, SKALA, juntai, lembar
from tokoh import CAT, HITAM, KROM, Muka, S, bola, muka, polos, putar, tabung

for n, sk, kulit, badan, pipi, v_k in (("nenek", .84, "#f6c8a2", "#8f5fc4", "#e07a66", 92), ("tommy", .64, "#ffd2aa", "#3f7fd0", "#f08a70", 49), ("maut", 1.42, "#fff2d0", "#2a1c40", "#fff2d0", 81)):
    K.SPEC[n] = polos(n.title(), kulit, badan, badan, pipi, 1.05)
    SKALA[n] = sk
    KULIT[n] = (CAT, v_k)
    K.LENGAN_KULIT[n] = v_k
    DIAM[n] = dict(ka=(-.50, 1.42, .16), ki=(.50, 1.42, .16))
SKALA["raksasa"] = 12.0
K.SPEC["raksasa"] = polos("Raksasa", "#fff2d0", "#2a1c40", "#2a1c40", "#fff2d0", 1.05)
KULIT["raksasa"], K.LENGAN_KULIT["raksasa"], DIAM["raksasa"] = KULIT["maut"], 81, DIAM["maut"]
UNGU_, PIYAMA, PINK_ = 17, 1, 7
K.PAKAIAN["nenek"] = ((CAT, UNGU_), (.90, CAT, UNGU_), ("celana", .62, CAT, 4), None)
K.PAKAIAN["tommy"] = ((CAT, PIYAMA), (.92, CAT, PIYAMA), ("celana", .93, CAT, PIYAMA), None)
K.PAKAIAN["maut"] = K.PAKAIAN["raksasa"] = ((JUBAH_K, 0), (.55, JUBAH_K, 0), ("celana", .55, JUBAH_K, 0), None)
MAUT = ("maut", "raksasa")
JARUM = dict(tangan=0.0, D=[None, None], L=1.55)                                # jarum rajut: 0 di sanggul, 1 di tangan; D arah tiap jarum (koordinat tokoh)
KEPALA = dict(putar=0.0, lepas=0.0)                                            # tengkorak Death berputar di tempat
RUPA = dict(syal=False, pudar=0.0, api=1.0, panjang=1.0)


def jarum(m, a, b, s=1.0, r=.036, awasi=True):
    """Satu jarum rajut: a ujung runcing, b pangkal berkepala bola merah."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = unit(a - b)
    if awasi:
        pantau.tongkat(m, b, d, 0, (0, float(np.linalg.norm(a - b))), gambar=lambda: jarum(m, a, b, s, r, False))
        return
    juntai(m, [lerp(b, a, x) for x in (0, .3, .7, .9, 1)], r * s * np.array([1, 1, 1, .7, .05]), KROM, 0, .020 * s, 1.0, 9)
    bola(m, b - .03 * s * d, .085 * s, CAT, eye3, .018 * s, 0, 13, 9)


def _nenek(m, T, o, yaw, k, H, B, tangan):
    A = rot(yaw)
    hip = k - B @ V(0, 1.49, .082)
    bd = lambda x, y, z: hip + B @ V(x, y, z)
    se = K.SERET[0]
    for d, (foot, toe) in zip((-1, 1), m.soles[-2:]):                          # sandal berbulu merah muda
        f = unit(toe - foot)
        x_ = unit(np.cross(V(0, 1, 0) if abs(f[1]) < .95 else V(0, 0, 1), f))
        Q = np.column_stack((x_, np.cross(f, x_), f))
        c = (foot + toe) / 2
        bola(m, c + Q @ V(0, .035, -.01), V(.125, .050, .215), CAT, Q, .016, 9, 15, 9)
        bola(m, c + Q @ V(0, .095, .06), V(.135, .095, .135), CAT, Q, .018, PINK_, 15, 10)
        bola(m, c + Q @ V(0, .175, .11), .055, CAT, Q, .014, 15, 11, 7)
    t = np.linspace(0, 1, 9)[:, None]                                           # rok lebar sampai betis
    a = np.linspace(0, 2 * pi, 49)[None]
    r = .375 + .175 * t + .018 * np.cos(9 * a) * t
    y = .16 - .92 * t
    q = np.stack((r * np.sin(a), np.broadcast_to(y, (9, 49)), .90 * r * np.cos(a)), 2) + (t[..., None] ** 2) * 1.1 * se
    p = np.array([hip + lerp(q[i] @ B.T, q[i] @ A.T, .35 * w) for i, w in enumerate(t[:, 0])])
    lembar(m, p, (CAT, 38), (CAT, 43), .020, arah=p - (hip + lerp(0, 1, 0)) * 1.0)
    for w, v, tb in ((.86, 2, .030), (.97, 4, .020)):                            # dua pita di tepi rok
        i = w * 8
        z = p[int(i)] + (i - int(i)) * (p[min(8, int(i) + 1)] - p[int(i)])
        c = hip + B @ V(0, .16 - .92 * w, 0)
        for u, x in zip(z, z[1:]):
            n_ = unit(.5 * (u + x) - c)
            m.rod(u + .012 * n_, x + .012 * n_, tb, CAT, v, 6)
    K.panel(m, bd, -.02, .84, .88, 4)                                           # celemek krem
    putar(m, hip, .36 * np.array([1.06, 1.20, 1.20, 1.06]), [.12, .14, .25, .27], CAT, 0, B, .88, .016)
    q = [(-.20, .30), (.20, .30), (.17, .10), (-.17, .10)]
    bola(m, bd(0, .50, .405), V(.17, .12, .030), CAT, B, .014, 2, 13, 9)          # saku berhati
    for d in (-1, 1):
        bola(m, bd(.040 * d, .525, .43), V(.055, .050, .020), CAT, B @ roll(.5 * d), 0, 0, 9, 7)
        m.rod(bd(.19 * d, .82, .355), bd(.17 * d, 1.09, .17), .032, CAT, 4, 7)
    bola(m, bd(0, .485, .435), V(.050, .055, .018), CAT, B @ roll(pi / 4), 0, 0, 9, 7)
    for j in range(9):                                                         # kalung mutiara
        w = pi * (j / 8 - .5) * 1.1
        bola(m, bd(.25 * sin(w), 1.075 - .06 * cos(w), .27 * cos(w)), .045, CAT, B, .010, 15, 9, 6)
    K.sanggul(m, k, H, 15)
    for x in (-.25, -.02, .22):
        bola(m, k + H @ muka(x, .265, 1.05, .012), V(.15, .070, .05), CAT, H @ rot(1.1 * x) @ roll(.22), .016, 15, 13, 8)
    bola(m, k + H @ V(0, .40, -.19), V(.17, .045, .16), CAT, H, .014, 0, 13, 8)   # ikat sanggul
    for d in (-1, 1):
        bola(m, k + H @ V(.505 * d, -.17, .03), .048, CAT, H, .012, 15, 9, 7)
    if JARUM["tangan"] < .5:
        for d in (-1, 1):
            c, e = k + H @ (V(0, .56, -.22)) + .6 * se, H @ unit(V(.80 * d, .62, -.12))
            jarum(m, c - .55 * e, c + .62 * e, .95, awasi=False)


def _tommy(m, T, o, yaw, k, H, B, tangan):
    hip = k - B @ V(0, 1.49, .082)
    bd = lambda x, y, z: hip + B @ V(x, y, z)
    for d, (foot, toe) in zip((-1, 1), m.soles[-2:]):
        f = unit(toe - foot)
        x_ = unit(np.cross(V(0, 1, 0) if abs(f[1]) < .95 else V(0, 0, 1), f))
        Q = np.column_stack((x_, np.cross(f, x_), f))
        bola(m, (foot + toe) / 2 + Q @ V(0, .07, .0), V(.115, .090, .205), CAT, Q, .018, 0, 15, 10)
    K.ikal(m, k, H, 14)
    for j, (x, y) in enumerate(((0, .92), (0, .70), (0, .48))):                  # kancing
        bola(m, bd(x, y, .385 - .05 * abs(y - .6)), .036, CAT, B, .010, 15, 9, 6)
    for d in (-1, 1):                                                          # kerah
        bola(m, bd(.11 * d, 1.06, .245), V(.12, .045, .07), CAT, B @ roll(.45 * d), .012, 15, 11, 7)
    g = np.random.default_rng(3)
    for j in range(9):                                                         # bintang piyama
        a, y = g.uniform(-1.3, 1.3), g.uniform(.25, .92)
        if abs(a) > .25:
            r = .36 * 1.13
            bola(m, bd(r * sin(a), y, .87 * r * cos(a)), V(.040, .040, .014), CAT, B @ rot(a), 0, 2, 7, 5)


def _maut(m, T, o, yaw, k, H, B, tangan):
    """Jubah panjang berkerudung; ujungnya koyak dan bergelombang."""
    A = rot(yaw)
    hip = k - B @ V(0, 1.49, .082)
    bd = lambda x, y, z: hip + B @ V(x, y, z)
    se = K.SERET[0]
    L = RUPA["panjang"]
    t = np.linspace(0, 1, 15)[:, None]
    a = np.linspace(0, 2 * pi, 65)[None]
    koyak = .10 * np.abs(np.sin(5.5 * a + .4)) + .06 * np.sin(13 * a + 1)
    r = .36 + .31 * t ** 1.3 + (.035 * np.sin(7 * a + 2.1 * T) + .030 * np.sin(4 * a - 1.6 * T)) * t
    y = 1.06 - (2.36 * L + koyak * 1.1) * t
    r = np.where(y > .1, np.interp(y, [.1, .55, .95, 1.06], [r.mean(), .47, .47, .33]) * 1.0, r)
    q = np.stack((r * np.sin(a), np.broadcast_to(y, (15, 65)), .92 * r * np.cos(a)), 2) + (t[..., None] ** 2) * (1.9 * se)
    p = np.array([hip + lerp(q[i] @ B.T, q[i] @ A.T, .55 * w * w) for i, w in enumerate(t[:, 0])])
    lembar(m, p, (JUBAH_K, 0), (JUBAH_K, 1), .022, arah=p - p.mean(1, keepdims=True))
    for i, d in enumerate((-1, 1)):                                            # lengan jubah melebar
        sh = bd(K.W * .92 * d, .872, .034)
        tg = np.asarray(tangan[i], float)
        lk = K.siku(B, d, tg, hip)
        tabung(m, sh, lk, tg, 0, .40, .15, .17, JUBAH_K, 0, .018)
        u = np.linspace(0, 1, 7)[:, None]
        b = np.linspace(0, 2 * pi, 25)[None]
        pts = np.array([lerp(sh, tg, x) + 4 * x * (1 - x) * lk for x in np.linspace(.36, .86, 7)])
        ax = unit(pts[-1] - pts[0])
        x_ = unit(np.cross(ax, V(0, 0, 1)) + 1e-6)
        z_ = np.cross(x_, ax)
        rr = .165 + .115 * u ** 1.5 + .012 * np.cos(6 * b) * u
        q = pts[:, None] + rr[..., None] * (np.sin(b)[..., None] * x_ + np.cos(b)[..., None] * z_) + (u[..., None] ** 2) * (V(0, -.13, 0) * (np.cos(b)[..., None] * 0 + 1) * .6 + .8 * se)
        lembar(m, q, (JUBAH_K, 0), (JUBAH_K, 1), .018, arah=q - pts[:, None])
        tabung(m, sh, lk, tg, .55, .99, .050, .044, CAT, 81, .014)               # tulang lengan
        bola(m, bd(.34 * d, .97, 0), V(.20, .15, .22), JUBAH_K, B @ roll(-.3 * d), .022, 0, 17, 11)
    s, b = np.linspace(0, 1, 13)[:, None], np.linspace(.78, 2 * pi - .78, 49)[None]      # kerudung: terbuka di depan
    dp = np.exp(-((np.minimum(b - .78, 2 * pi - .78 - b) / .42) ** 2))
    yy = lerp(-.62, .70, s)
    rr = .70 * np.sqrt(np.maximum(1 - np.clip((yy - .0) / .735, -1, 1) ** 2, .0)) + .01 + .05 * dp
    zz = -np.cos(b) * -1
    q = np.stack((rr * np.sin(b) * 1.02, yy + .05 * dp * s, rr * np.cos(b) + .06 * dp + .02 - .17 * s ** 5), 2)
    q = np.concatenate((q, (q[-1:] * 0 + V(0, .735, -.19))))
    p = q @ H.T + k
    lembar(m, p, (JUBAH_K, 0), (JUBAH_K, 1), .024, arah=p - k)
    for e in (0, -1):                                                          # tepi kerudung tebal
        c = p[:-1, e]
        juntai(m, c, np.full(len(c), .050), JUBAH_K, 0, .020, 1.0, 9)
    c = np.array([k + H @ V(.62 * sin(x), .47 + .20 * cos(x * 1.25), .33 + .22 * cos(x)) for x in np.linspace(-1.05, 1.05, 11)])
    juntai(m, c, np.full(11, .062), JUBAH_K, 0, .020, 1.0, 9)
    juntai(m, [k + H @ V(0, .66, -.18) + x * (H @ V(0, .05, -.55)) + x * x * (V(0, -.22, 0) + 1.5 * se) for x in np.linspace(0, 1, 6)], [.20, .17, .13, .09, .05, .01], JUBAH_K, 0, .022, 1.0, 11)      # ujung kerudung
    bola(m, bd(0, 1.03, .36), V(.10, .11, .05), CAT, B, .016, 82, 13, 9)            # bros
    bola(m, bd(0, 1.03, .40), V(.055, .065, .03), PIJAR_, B, 0, 0, 11, 7)
    if RUPA["syal"]:
        K.syal(m, k, H, 0, T, .62)


_dandan, _wajah = K.dandan, K.wajah


def dandan(m, T, nama, o, yaw, k, H, B, tangan, duduk, baju_=None):
    _dandan(m, T, nama, o, yaw, k, H, B, tangan, duduk, baju_)
    f = dict(nenek=_nenek, tommy=_tommy, maut=_maut, raksasa=_maut).get(nama)
    if f:
        f(m, T, o, yaw, k, H, B, tangan)


def tengkorak(m, k, H, T, buka=0.0, marah=0.0, alis=0.0, mata=1.0, lirik=(0, 0), sedih=0.0, senyum=.2, **_):
    """Wajah Death: rongga mata berekspresi dengan pijar jiwa, lubang hidung, deretan gigi, rahang bergerak."""
    H = H @ rot(KEPALA["putar"])
    M = Muka(m, k, H, 1.05)
    for d in (-1, 1):                                                          # tulang pipi
        bola(m, k + H @ V(.30 * d, -.17, .36), V(.145, .075, .10), CAT, H @ rot(.5 * d) @ roll(.25 * d), .014, 81, 13, 9)
    for d in (-1, 1):
        cx, cy, h = .175 * d, .015, .135 * mata
        mr = d * (.30 * marah - .38 * sedih)
        M.keping(cx, cy, .150, h * (1 - .30 * marah + .1 * alis) + .02, h + .03, HITAM, 0, .018, mr)
        M.keping(cx, cy, .130, h * (1 - .34 * marah + .1 * alis), h + .01, JUBAH_K, 1, .024, mr)
        px, py = cx + .050 * lirik[0], cy + .045 * lirik[1] - .010
        g = (.052 + .010 * sin(9 * T)) * min(1.1, .6 + .4 * mata) * RUPA["api"]
        M.keping(px, py, g * 1.45, g * 1.5, g * 1.5, CAT, 38, .030)
        M.keping(px, py, g, g * 1.05, g * 1.05, PIJAR_, 0, .035)
        M.keping(px - .012, py + .016, g * .32, g * .32, g * .32, PIJAR_, 3, .040)
        M.garis([(cx - .13 * d, cy + .185 - .085 * marah + .075 * sedih + .035 * alis), (cx, cy + .205 + .035 * alis), (cx + .135 * d, cy + .165 + .050 * marah - .070 * sedih + .035 * alis)], .024, CAT, 81, .035)
    for d in (-1, 1):
        M.keping(.030 * d, -.135, .026, .045, .030, HITAM, 0, .020, -.35 * d)
    b = .175 * buka
    w = .175 + .02 * senyum - .03 * buka
    y = -.275
    M.keping(0, y - b * .5, w + .028, .052 + .5 * b, .058 + .5 * b, HITAM, 0, .016)
    if b > .02:
        M.keping(0, y - b * .5, w, .03 + .45 * b, .03 + .45 * b, CAT, 18, .020)
    for j in range(6):                                                         # gigi atas dan bawah
        x = (j - 2.5) / 2.5
        lk = .030 * senyum * (x * x - .4)
        M.keping(w * .86 * x, y + .024 + lk, w * .150, .026, .026, CAT, 15, .030)
        M.keping(w * .80 * x, y - .030 - b + lk, w * .142, .024, .024, CAT, 15, .030)


def wajah(m, k, H, nama, T, **a):
    if nama in MAUT:
        a.pop("kacamata", None)
        a.pop("kumis", None)
        return pantau._kepala(m, k, H, gambar=lambda: tengkorak(m, k, H, T, **a))
    _wajah(m, k, H, nama, T, **a)


K.dandan, K.wajah = dandan, wajah
K.KACAMATA["nenek"] = "bundar"


# ------------------------------------------------------------ sabit: titik nol = genggaman atas, +y ke arah bilah, bilah melengkung ke +x
LS, LB = 2.15, 2.55                                                            # panjang gagang ke bilah dan ke pangkal


@lru_cache(None)
def sabit_():
    def g(m):
        juntai(m, [V(.10 * sin(1.1 * y), y, 0) for y in np.linspace(-LB, LS + .15, 15)], .075 * np.ones(15), CAT, 14, .028, 1.0, 11)
        for y in (-LB, LS + .12):
            bola(m, V(.10 * sin(1.1 * y), y, 0), V(.13, .15, .13), CAT, eye3, .025, 82, 13, 9)
        for y in np.arange(-.6, .61, .2):
            putar(m, V(.10 * sin(1.1 * y), y, 0), [.07, .100, .100, .07], [-.05, -.03, .03, .05], CAT, 43, garis=.014, n=13)
        t = np.linspace(0, 1, 25)
        luar = np.stack((-.25 + 2.75 * np.sin(1.55 * t) ** .95, LS + .42 - 1.50 * t ** 2.3), 1)
        tb = .50 * (1 - t) ** .62 + .004
        dalam = luar - np.stack((-.10 * t + .0, tb * 1.25), 1)
        for z in (-1, 1):
            u = np.linspace(0, 1, 5)
            q = np.array([[V(*lerp(a, b, w), z * (.060 * w ** .8 * (1 - .8 * s) + .002)) for a, b, s in zip(luar, dalam, t)] for w in u])
            n = normals(q, False)
            if (n[2, 8] @ V(0, 0, 1)) * z < 0:
                q = q[:, ::-1]
                n = normals(q, False)
            m.add(q[:3], KROM, 0, n[:3], q[:3])
            m.add(q[2:], CAT, 83, n[2:], q[2:])
        for L_, r in ((luar, .034), (dalam, .034)):
            for a, b in zip(L_, L_[1:]):
                m.rod(V(*a, 0), V(*b, 0), r, 3, 0, 6)
        for a, b in zip(luar[3:], luar[4:]):                                   # tepi tajam menyala
            m.rod(V(a[0], a[1] + .02, .0), V(b[0], b[1] + .02, 0), .045, PIJAR_, 0, 6)
        bola(m, V(.02, LS + .12, 0), V(.22, .20, .17), CAT, eye3, .03, 81, 15, 10)      # tengkorak kecil di pangkal bilah
        for d in (-1, 1):
            for z in (-1, 1):
                bola(m, V(.02 + .08 * d, LS + .14, .145 * z), V(.05, .06, .04), CAT, eye3, 0, 13, 9, 6)
    return Bentuk(g)


def kerangka_sabit(D, tebas):
    y = unit(np.asarray(D, float))
    x = np.asarray(tebas, float)
    x = unit(x - y * (x @ y) + 1e-6)
    return np.column_stack((x, y, np.cross(x, y)))


def sabit(m, c, D, tebas, s=1.0):
    c, Q = np.asarray(c, float), kerangka_sabit(D, tebas)
    P = lambda x, y: c + s * (Q @ V(x, y, 0))
    gambar = lambda: tabur(m, sabit_(), c, Q, s)
    for (a, b) in (((-.1, LS + .1), (1.2, LS + .05)), ((1.2, LS + .05), (2.45, LS - .95))):      # bilahnya ikut diperiksa, bukan hanya gagang
        a, b = P(*a), P(*b)
        gambar = lambda a=a, b=b, g=gambar: pantau.tongkat(m, a, unit(b - a), 0, (0, float(np.linalg.norm(b - a))), gambar=g)
    pantau.tongkat(m, c, Q[:, 1], 0, (LB * s, LS * s), gambar=gambar)


# ------------------------------------------------------------ jam pasir dan benang
def jam_pasir(m, c, R=eye3, s=1.0, isi=.1, alir=1.0, T=0.0):
    """Jam pasir berbingkai tulang. isi = pasir tersisa di atas (0..1)."""
    P = lambda x, y, z: c + s * (R @ V(x, y, z))
    for d in (-1, 1):
        putar(m, P(0, .62 * d, 0), s * np.array([.01, .42, .46, .46, .42, .01]), s * np.array([-.07, -.07, -.04, .04, .07, .07]), CAT, 82, R, 1, .03 * s, 21)
    for j in range(4):
        a = pi / 4 + j * pi / 2
        m.rod(P(.37 * sin(a), -.58, .37 * cos(a)), P(.37 * sin(a), .58, .37 * cos(a)), .045 * s, CAT, 81, 8)
        m.rod(P(.37 * sin(a), -.58, .37 * cos(a)), P(.37 * sin(a), .58, .37 * cos(a)), .072 * s, 3, 0, 8)
    y = np.linspace(-.54, .54, 21)
    r = .045 + .27 * np.abs(np.sin(pi * y / 1.16)) ** .75
    isi = float(np.clip(isi, 0, 1))
    for atas in (1, 0):                                                        # pasir emas menyala
        h = isi if atas else 1 - isi
        if h < .015:
            continue
        if atas:
            yy = np.linspace(.02, .02 + .46 * h, 9)
            rr = np.interp(yy, y, r) * .90
        else:
            yy = np.linspace(-.53, -.53 + .46 * h ** .8, 9)
            rr = np.interp(yy, y, r) * .90
        rr = np.r_[.001, rr, .001]
        yy = np.r_[yy[0], yy, yy[-1] + (.07 if not atas else -.03)]
        putar(m, P(0, 0, 0), s * rr, s * yy, PIJAR_, 2, R, 1, 0, 19)
    if alir > 0 and .01 < isi:
        m.rod(P(0, .03, 0), P(0, -.50, 0), .016 * s, PIJAR_, 2, 6)
    for j in range(8):                                                         # kaca: garis tepi saja supaya isinya terlihat
        pass
    for d in (-1, 1):
        q = [P(d * b, a_, 0) for a_, b in zip(y, r)]
        for u, w in zip(q, q[1:]):
            m.rod(u, w, .018 * s, CAT, 89, 6)
        q = [P(0, a_, d * b) for a_, b in zip(y, r)]
        for u, w in zip(q, q[1:]):
            m.rod(u, w, .018 * s, CAT, 89, 6)


def bola_benang(m, c, r=.30, putar_=0.0):
    R = rot(putar_) @ tilt(putar_ * .7)
    bola(m, c, r, CAT, R, .026, 0, 21, 14)
    for j, (e, f) in enumerate(((V(1, .2, .1), .96), (V(.1, 1, .3), .97), (V(.4, .3, 1), .95), (V(-.7, .6, .2), .96), (V(.5, -.6, .6), .96))):
        e = R @ unit(e)
        u = unit(np.cross(e, V(.31, .2, .93)))
        w = np.cross(e, u)
        for h in (-.28, 0, .28):
            rr = r * np.sqrt(1 - h * h)
            p = [c + r * h * e + rr * (cos(a) * u + sin(a) * w) for a in np.linspace(0, 2 * pi, 19)]
            for a, b in zip(p, p[1:]):
                m.rod(a, b, .022 * r / .3, CAT, 44 if j % 2 else 53 - 1, 5)


def benang(m, titik, r=.030):
    p = np.asarray(titik, float)
    for a, b in zip(p, p[1:]):
        m.rod(a, b, r, CAT, 0, 7)
        m.rod(a, b, r + .018, 3, 0, 7)
        m.ball(b, r, CAT, 0, n=7, m=5)
