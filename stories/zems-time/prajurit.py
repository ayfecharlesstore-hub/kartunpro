"""Prajurit Krall (cerita ini saja): kepala bulat bertopi besi, jubah tabar merah bergambar menara, tombak, golok, gada, atau perisai. Digerakkan rekaman gerak (rekam.py).
Senjata bisa terpotong menjadi beberapa iris; orangnya tidak pernah terluka."""
from pantau import _kepala, tongkat
from functools import lru_cache
from math import cos, pi, sin

import numpy as np
from benda import *  # noqa: F401,F403
from benda import Cetakan, kotak, tanduk, tempel
from engine.core import Mesh, V, align, ease, eye3, lerp, roll, rot, tilt, unit
from krall import (BESI2, BESI_, JANGGUT2, KAIN_P, KROM_, TABAR, kapsul)
import genggaman as GG
from rekam import campur as campur_, cuplik, lama, pose_klip
from rekam import pose as pose_rekam
from tokoh import *  # noqa: F401,F403
from tokoh import _r2, bola, normals, putar, tangan_suit

KULIT = (55, 56, 49, 57)
ALAT = ("tombak", "golok", "tombak", "gada")
N_F = 16
GERAK = dict(lari=("Jog_Fwd_Loop", 0, .933), kejar=("Sprint_Loop", 0, .67), jalan=("Walk_Loop", 0, 1.33), siaga=("Sword_Idle", 0, 1.6), tebas=("Sword_Regular_Combo", 0, 1.45), hantam=("TreeChopping_Loop", 0, .97), diam=("Idle_Loop", 0, 2.5),
             jatuh=("Hit_Knockback_RM", .10, .55), takut=("Crouch_Fwd_Loop", 0, 2.0), tunduk=("Crouch_Idle_Loop", 0, 2.9))
PANJANG = dict(tombak=(1.25, 2.05), golok=(.30, 1.65), gada=(.45, 1.45))


# ------------------------------------------------------------ senjata, bisa diiris
def _alat(m, jenis, y0=-9.0, y1=9.0, pusat=0.0):
    """Senjata sepanjang sumbu y; hanya bagian y0..y1 yang digambar."""
    o = V(0, -pusat, 0)
    p, q = PANJANG[jenis]

    def batang(a, b, r, v, tepi=.024, bahan=CAT):
        a, b = max(a, y0), min(b, y1)
        if b > a + 1e-3:
            putar(m, o, [.01, r, r, .01], [a, a, b, b], bahan, v, garis=tepi, n=11)
    if jenis == "tombak":
        batang(-p, q - .5, .050, COKELAT)
        batang(q - .62, q - .46, .078, BESI_)
        if y1 > q - .45:
            putar(m, o, [.02, .15, .10, .004], [q - .46, q - .34, q - .10, q + .02], KROM_, 0, eye3, .34, .026, 9)
    elif jenis == "golok":
        batang(-p, .22, .055, COKELAT)
        batang(.20, .27, .17, BESI_)
        a, b = max(.27, y0), min(q, y1)
        if b > a + .02:
            t = np.linspace(a, b, 8)
            w = .115 + .10 * ((t - .27) / 1.4)
            uj = np.clip((q - t) / .34, 0, 1)
            kn, kr = w * uj ** .6, -.085 + 0 * t
            for z in (-1, 1):
                r = np.stack([np.stack((x, t, z * .020 + 0 * t), 1) for x in (kr, .5 * (kr + kn), kn)], 1) + o
                n = np.broadcast_to(V(0, 0, z), r.shape)
                m.add(r if z > 0 else r[:, ::-1], KROM_, 0, n, r if z > 0 else r[:, ::-1], False)
            tepi = [np.stack((x, t, 0 * t), 1) + o for x in (kr, kn)]
            for e in tepi:
                for u, v in zip(e, e[1:]):
                    m.rod(u, v, .024, 3, 0, 5)
            m.rod(tepi[0][0], tepi[1][0], .022, 3, 0, 5)
            m.rod(tepi[0][-1], tepi[1][-1], .022, 3, 0, 5)
    elif jenis == "gada":
        batang(-p, .75, .058, COKELAT)
        batang(.75, 1.40, .20, BESI_, .03)
        for y in (.90, 1.22):
            batang(y, y + .09, .235, 0, .02, KROM_)


SAMB = dict(tombak=(-9, -.55, .30, .95, 1.55, 9), golok=(-9, .22, .75, 1.20, 9), gada=(-9, .24, .62, 1.05, 9))

PUNTUNG = dict(tombak=1, golok=0, gada=0)                                       # potongan yang tertinggal di tangan


def taruh_(m, cet, p, R, s=1.0):
    """Letakkan satu cetakan dengan putaran bebas."""
    v = np.array(cet.v)
    v[:, :3] = v[:, :3] @ (s * R.T) + p
    v[:, 3:6] = v[:, 3:6] @ R.T
    m.v.append(v.astype("f4"))
    m.i.append(np.asarray(cet.i) + m.count)
    m.count += len(v)


@lru_cache(None)
def alat_utuh(jenis):
    m = Mesh()
    _alat(m, jenis)
    return m


@lru_cache(None)
def alat_iris(jenis):
    """[(bentuk, pusat)] tiap potongan."""
    b, out = SAMB[jenis], []
    p, q = PANJANG[jenis]
    for a, c in zip(b, b[1:]):
        t = .5 * (max(a, -p) + min(c, q))
        m = Mesh()
        _alat(m, jenis, a, c, t)
        out.append((Cetakan(lambda z, m=m: tempel(z, m, V(0, 0, 0))), t))
    return out


def sumbu(D, z=None):
    """Kerangka senjata: y = D."""
    D = unit(np.asarray(D, float))
    z = V(.13, .2, .95) if z is None else z
    z = unit(z - D * (z @ D) + 1e-6)
    return np.column_stack((np.cross(D, z), D, z))


def senjata(m, a, D, jenis, s=1.0):
    tongkat(m, a, D, 0, tuple(s * v for v in PANJANG[jenis]), gambar=lambda: tempel(m, alat_utuh(jenis), a, sumbu(D), s))


def perisai_(m, c, N, r=.66, utuh=True):
    R = align(unit(N))
    putar(m, c, [.02, r * .72, r, r, .02], [.17, .12, 0, -.04, -.05], CAT, TABAR, R, 1, .028, 25)
    putar(m, c, [r * .98, r * 1.07, r * .98], [-.045, 0, .045], CAT, BESI_, R, 1, .012, 25)
    bola(m, c + R @ V(0, .17, 0), V(.16, .10, .16), KROM_, R, .018, 0, 13, 8)


# ------------------------------------------------------------ tubuh
@lru_cache(None)
def _kepala_dasar():
    y = np.concatenate((np.linspace(-.507, .43, 18), np.linspace(.45, .5089, 4)))[:, None]
    s = np.linspace(0, 2 * pi, 27)[None]
    r = np.sqrt(np.maximum(_r2(y), 0))
    p = np.stack((r * np.sin(s) * .962, np.broadcast_to(y, (len(y), s.shape[1])) * .935, .974 * r * np.cos(s) * .962), 2)
    n = normals(p)
    return (p, n) if (n * p).sum(-1).mean() > 0 else (p[:, ::-1], normals(p[:, ::-1]))


def _wajah(m, c, H, rasa, ragam, T=0.0):
    """Wajah sederhana: mata putih di bawah tepi topi, mulut menurut rasa. rasa: galak, takut, pusing."""
    P = lambda x, y, a=.012: c + H @ muka(x, y, 1.05, a)
    for d in (-1, 1):
        if rasa == "pusing":                                                   # mata silang
            for e in (-1, 1):
                m.rod(P(.15 * d - .055, -.02 - .055 * e, .02), P(.15 * d + .055, -.02 + .055 * e, .02), .018, HITAM, 0, 6)
            continue
        h = .100 if rasa == "takut" else .072
        bola(m, P(.15 * d, -.02, .0), V(.092, h + .012, .03), HITAM, H, 0, 0, 13, 8)
        bola(m, P(.15 * d, -.02, .008), V(.078, h, .034), PUTIH, H, 0, 0, 13, 8)
        pr = .026 if rasa == "takut" else .042
        bola(m, P(.15 * d - .015 * d, -.025, .040), V(pr, pr * 1.15, .016), HITAM, H, 0, 0, 9, 6)
        if rasa == "galak":
            m.rod(P(.055 * d, .045, .045), P(.235 * d, .105, .035), .024, HITAM, 0, 6)
        else:
            m.rod(P(.075 * d, .150, .03), P(.225 * d, .105, .03), .020, HITAM, 0, 6)
    if rasa == "galak":
        bola(m, P(0, -.24, .008), V(.125, .062, .02), HITAM, H, 0, 0, 13, 8)
        bola(m, P(0, -.222, .020), V(.105, .026, .02), PUTIH, H, 0, 0, 13, 7)
    elif rasa == "takut":
        bola(m, P(0, -.26, .008), V(.075, .090, .02), HITAM, H, 0, 0, 13, 8)
        bola(m, P(0, -.30, .020), V(.045, .035, .02), CAT, H, 0, LIDAH, 9, 6)
    else:
        q = [P(.12 * x, -.25 + .022 * sin(9 * x), .012) for x in np.linspace(-1, 1, 7)]
        for a, b in zip(q, q[1:]):
            m.rod(a, b, .016, HITAM, 0, 6)


def topi(m, c, H, s=1.0):
    """Topi besi lebar dengan satu gerigi benteng di puncaknya."""
    putar(m, c, s * np.array([.50, .70, .73, .54, .50, .40, .20, .01]), s * np.array([.12, .08, .115, .20, .36, .52, .60, .61]), CAT, BESI_, H, 1.0, .028, 25)
    putar(m, c, s * np.array([.52, .565, .555, .50]), s * np.array([.20, .21, .29, .30]), KROM_, 0, H, 1.0, .012, 25)
    for x in (-.13, .13):
        kotak(m, c + H @ (s * V(x, .66, 0)), s * V(.14, .16, .16), CAT, BESI_, H, .024)
    kotak(m, c + H @ (s * V(0, .60, 0)), s * V(.42, .10, .20), CAT, BESI_, H, .022)


def badan(m, v, rig, ragam=0, rasa="galak", alat=None, bertopi=True, rinci=True, polos_=False, dua=1.0):
    """v, rig dari rekam.pose(). polos_: tanpa jubah tabar (sesudah kalah, kaus dalam bintik)."""
    kulit = KULIT[ragam % 4]
    hip, B, D, H = np.array(v[0:3], float), rig["B"], rig["D"], rig["H"]
    P, bd = (lambda x, y, z: hip + B @ V(x, y, z)), (lambda x, y, z: hip + D @ V(x, y, z))
    n1, n2 = (19, 15) if rinci else (11, 9)
    # kaki dua ruas berujung bulat, sepatu bot
    for d, q in ((-1, v[6:9]), (1, v[9:12])):
        a = P(.17 * d, 0, 0)
        q = np.array(q, float) + V(0, .10, 0)
        e = q - a
        L = .74
        n = float(np.linalg.norm(e))
        if n > 1.97 * L:
            q = a + e * 1.97 * L / n
            e = q - a
        t = rig["lutut"][d] - unit(e) * (rig["lutut"][d] @ unit(e))
        j = a + .5 * e + unit(t + 1e-6) * np.sqrt(max(L * L - .25 * float(e @ e), 0))
        kapsul(m, a, j, .150, .135, (CAT, KAIN_P), .030, n2)
        kapsul(m, j, q, .135, .125, (CAT, COKELAT), .030, n2)
        Q = rig["telapak"][d]
        bola(m, q + Q @ V(0, -.02, .10), V(.125, .10, .215), CAT, Q, .024, COKELAT, n2, 8)
    # badan: rompi tebal, jubah tabar merah
    putar(m, hip, [.02, .33, .37, .37, .36], [-.16, -.10, .10, .32, .46], CAT, KAIN_P, B, .88, .030, n1)
    putar(m, hip, [.36, .37, .385, .27, .02], [.34, .52, .76, 1.02, 1.06], CAT, KAIN_P, D, .84, .030, n1)
    for s_ in (1, -1):                                                         # tabar depan dan belakang
        y = np.array([-.34, -.05, .20, .45, .75, .98])[:, None]
        a = np.linspace(-1, 1, 7)[None] * np.array([.62, .66, .68, .68, .66, .50])[:, None]
        r = np.interp(y, [-.34, .1, .32, .52, .76, .98], [.52, .445, .450, .450, .445, .355])
        q = np.stack((r * np.sin(a), np.broadcast_to(y, a.shape), s_ * .87 * r * np.cos(a)), 2)
        q = np.array([[(P if w[1] < .4 else bd)(*w) for w in b] for b in q])
        n = normals(q, False)
        if n[3, 3] @ (B @ V(0, 0, s_)) < 0:
            q, n = q[:, ::-1], -n[:, ::-1]
        m.add(q, CAT, TABAR, n)
        m.add(q[:, ::-1] - .015 * n[:, ::-1], CAT, TABAR, -n[:, ::-1])
        m.add(q - .012 * n + .030 * unit(q - q.mean((0, 1))), 3, n=n)
        if s_ > 0 and rinci:                                                    # lambang menara krem
            for x, y_, w, h in ((0, .60, .15, .22), (-.055, .74, .04, .06), (.0, .74, .04, .06), (.055, .74, .04, .06)):
                m.box(bd(x, y_, .387), (w, h, .03), CAT, KREM, D)
    putar(m, hip, [.42, .485, .485, .42], [.16, .18, .30, .32], CAT, COKELAT, B, .88, .016, n1)
    if rinci:
        m.box(P(0, .24, .435), (.17, .14, .05), KROM_, 0, B)
    # kepala
    c = bd(0, 1.10, .04) + H @ V(0, .36, .05)
    p, n = _kepala_dasar()
    m.add(p @ H.T + c, CAT, kulit, n @ H.T)
    m.add((p + .026 * n) @ H.T + c, 3, n=n @ H.T)
    _kepala(m, c, H, gambar=lambda: _wajah(m, c, H, rasa, ragam))
    if rinci:
        for d in (-1, 1):
            bola(m, c + H @ V(.49 * d, -.06, -.02), V(.05, .09, .07), CAT, H, .016, kulit, 9, 6)
    if ragam % 4 == 1:                                                         # kumis
        for d in (-1, 1):
            bola(m, c + H @ muka(.085 * d, -.150, 1.05, .02), V(.105, .038, .03), CAT, H @ roll(-.25 * d), .012, JANGGUT2, 11, 7)
    if ragam % 4 == 3:
        bola(m, c + H @ V(0, -.42, .27), V(.24, .17, .17), CAT, H, .022, RAMBUT, 13, 8)
    if bertopi:
        topi(m, c, H)
    else:
        bola(m, c + H @ V(0, .30, -.05), V(.41, .27, .41), CAT, H, .024, (RAMBUT, RAMBUT_COKELAT, JANGGUT2, RAMBUT)[ragam % 4], 15, 9)
    # lengan dan genggaman: senjata di tangan sisi +x, tombak dipegang dua tangan, perisai di lengan sisi -x
    tg = []
    L, s_t = .56, .165
    q0 = [np.array(v[12:15], float), np.array(v[15:18], float)]
    for i in (0, 1):                                                           # tangan tidak masuk ke kepala
        u = q0[i] - c
        n = np.linalg.norm(u)
        if n < .78:
            q0[i] = c + .78 * unit(u + V(0, -.02, .02))
    D_ = unit(np.array(v[18:21], float))
    ada = bool(alat) and alat != "kosong"
    bh = [bd(.36 * d, .88, 0) for d in (-1, 1)]
    hn = [np.asarray(rig["siku"][d], float) for d in (-1, 1)]
    hasil, jenis = [None, None], [None, None]
    rg_ = dict(tombak=.062, golok=.066, gada=.068).get(alat, .06)
    if ada and ("alat" in rig or (alat == "tombak" and rasa == "galak")):                           # tombak dibawa dua tangan di sisi badan; rekaman geraknya mengatur dorongan dan tingginya
        y_, z_ = float(np.clip((q0[1] - hip) @ D[:, 1], -.1, 1.9)), float(np.clip((q0[1] - hip) @ D[:, 2], -.5, .95))
        at = float(np.clip((y_ - .85) / .7, 0, 1))
        at = at * at * (3 - 2 * at)
        q0[1] = bd(.50 + .08 * at, .30 + .22 * y_ + .75 * at, -.10 + .50 * z_)
        D_ = unit(D @ V(-.30 - .06 * at, .16 - .75 * at + .10 * (1 - at), 1))
        if "alat" in rig:                                                      # letak tombak ditentukan adegan: (genggaman, arah, bobot) dalam koordinat dada
            c_, d_, w_ = rig["alat"]
            q0[1], D_ = lerp(q0[1], bd(*c_), w_), unit(lerp(D_, D @ unit(np.asarray(d_, float)), w_))
        _bebas_ = lambda *a: a[1]
    else:
        _bebas_ = _bebas
    if ada:
        bl, dp = PANJANG[alat]
        if "alat" in rig:                                                      # batangnya lewat di samping kepala, tidak menembusnya
            for _ in range(2):
                e_ = q0[1] + np.clip((c - q0[1]) @ D_, -bl, dp) * D_ - c
                e_ = e_ - D_ * (e_ @ D_)
                n_ = float(np.linalg.norm(e_))
                if n_ < .68:
                    q0[1] = q0[1] + unit(e_ + .22 * D[:, 0]) * (.68 - n_)
        D_ = _bebas_(q0[1], D_, dp, bl, [(c, .74), (bd(0, .75, 0), .48), (P(0, .2, 0), .44)])
        sk, w, u, cg = GG.lengan(bh[1], q0[1], D_, rg_, s_t, -1, L, hn[1])
        hasil[1], jenis[1] = (sk, w, u, cg), "gagang"
        if alat == "tombak" and dua > 0 and not rig.get("sisa"):
            (sk2, w2, u2, c2), e = GG.lengan_kedua(bh[0], cg, D_, rg_, s_t, 1, L, hn[0], .62)
            if e < .03:
                hasil[0], jenis[0] = (sk2, w2, u2, c2), "gagang"
    perisai = ada and ragam % 4 == 1 and rinci
    for i, d in enumerate((-1, 1)):
        a = bh[i]
        if hasil[i] is None:
            q = q0[i]
            e = q - a
            n = float(np.linalg.norm(e))
            if n > 1.97 * L:
                q = a + e * 1.97 * L / n
                e = q - a
            t = hn[i] - unit(e) * (hn[i] @ unit(e))
            j = a + .5 * e + unit(t + 1e-6) * np.sqrt(max(L * L - .25 * float(e @ e), 0))
            hasil[i] = (j, q, unit(q - j), q)
        j, q, u, cg = hasil[i]
        kapsul(m, a, j, .125, .105, (CAT, KAIN_P), .026, n2)
        kapsul(m, j, q, .100, .070, (CAT, KAIN_P), .026, n2)
        if rinci:
            putar(m, q - .22 * u, [.09, .115, .110, .085], [0, .01, .13, .14], CAT, BESI_, align(u), 1, .016, 13)
        K_t = (CAT, kulit)
        if jenis[i] == "gagang":
            if rinci:
                GG.kepal(m, cg, D_, u, rg_, s_t, K_t, -d)
            else:
                bola(m, cg, .105, CAT, eye3, .022, kulit, 11, 8)
        elif i == 0 and perisai:                                               # perisai: kepalan memegang palang di belakangnya, tali di lengan bawah
            N = D @ V(-.45, .05, 1)
            N = unit(N - u * (N @ u) + 1e-6)
            X = np.cross(u, N)
            X = X if X[1] > 0 else -X
            cg = q - s_t * (GG.kerangka(X, u, 1) @ GG.mundur(.045 / s_t))
            GG.kepal(m, cg, X, u, .045, s_t, K_t, 1)
            pr = cg - .20 * u + .20 * N
            tongkat(m, cg, X, 0, (.24, .24), gambar=lambda: m.rod(cg - .24 * X, cg + .24 * X, .032, CAT, COKELAT, 9))
            m.rod(cg - .24 * X, cg + .24 * X, .052, 3, 0, 9)
            for e in (-1, 1):
                m.rod(cg + .24 * e * X, cg + .24 * e * X + .19 * N, .040, CAT, BESI_, 9)
            putar(m, q - .30 * u, [.10, .128, .128, .10], [0, .01, .09, .10], CAT, COKELAT, align(u), 1, .014, 13)
            for e in (-1, 1):
                m.rod(q - .25 * u + .11 * e * X, q - .25 * u + .11 * e * X + .17 * N, .028, CAT, COKELAT, 7)
            perisai_(m, pr, N)
        elif rinci:
            Y = u
            Z = D @ V(-d, 0, 0)
            Z = unit(Z - Y * (Z @ Y) + 1e-6)
            tangan_suit(m, q, np.column_stack((np.cross(Y, Z), Y, Z)), s_t, (.30, .26, .24, .22, .5) if not ada else (0, 0, 0, 0, .1), K_t, -d)
        else:
            bola(m, q + .04 * u, .098, CAT, eye3, .022, kulit, 11, 8)
        tg.append(cg)
    if ada and rig.get("sisa"):                                                # senjatanya sudah terpotong: tinggal potongan di dalam kepalan
        b_, y_ = alat_iris(alat)[PUNTUNG[alat]]
        tongkat(m, tg[1], D_, 0, (.6, .5), gambar=lambda: taruh_(m, b_, tg[1] + y_ * D_, sumbu(D_)))
    elif ada:
        senjata(m, tg[1], D_, alat)
    return c, H, tg, D_


def _bebas(a, D, depan, belakang, bola_):
    """Belokkan senjata secukupnya supaya tidak menembus kepala dan badan pemegangnya (sama dengan bebas() di pejuang.py)."""
    a, D = np.asarray(a, float), unit(np.asarray(D, float))
    for _ in range(8):
        ubah = False
        for c, R in bola_:
            u = c - a
            h = float(np.linalg.norm(u))
            u = u / max(h, 1e-6)
            for sisi, L in ((1, depan), (-1, belakang)):
                x = float(D @ u) * sisi
                if x <= 0 or L < h - R:
                    continue
                th = np.arcsin(min(.97, R / max(h, 1e-6)))
                if np.arccos(min(1, x)) < th - 1e-3:
                    t = D * sisi - x * u
                    if np.linalg.norm(t) < 1e-3:
                        t = np.cross(u, V(.3, 1, .2))
                    D = sisi * (np.cos(th) * u + np.sin(th) * unit(t))
                    ubah = True
        if not ubah:
            break
    return unit(D)


# ------------------------------------------------------------ cetakan untuk kerumunan
@lru_cache(None)
def cetak(gerak, f, ragam, rasa, bersenjata, rinci):
    n, a, b = GERAK[gerak]
    v, rig = pose_klip(n, round(a + (b - a) * f / N_F, 4))
    return Cetakan(lambda m: badan(m, v, rig, ragam, rasa, ALAT[ragam % 4] if bersenjata else None, rasa != "takut" or ragam % 2 == 0, rinci))


def campuran(m, c0, c1, w, p, yaw, s):
    """Letakkan pose di antara dua cetakan yang bentuknya sama, supaya geraknya halus."""
    if len(c0.v) == len(c1.v):
        c = object.__new__(Cetakan)
        c.v, c.i = np.array(c0.v), c0.i
        c.v[:, :9] = c0.v[:, :9] * (1 - w) + c1.v[:, :9] * w
        c.taruh(m, p, yaw, s)
    else:
        (c0 if w < .5 else c1).taruh(m, p, yaw, s)


def pasukan(m, p, yaw, gerak, T, benih=0, s=1.10, dekat=17.0, sela=2.6, laju=1.0, rasa="galak", bersenjata=True):
    """Banyak prajurit sekaligus; pose tiap orang berbeda fase. sela = jarak kosong dari kamera."""
    p = np.atleast_2d(np.asarray(p, float))
    N = len(p)
    if N == 0:
        return
    yaw = np.broadcast_to(np.asarray(yaw, float), N)
    q = np.random.default_rng(benih + 31).random((3, N))
    s_ = s * (.94 + .12 * q[1])
    d = np.linalg.norm(p + V(0, 1.6, 0) - m.eye, axis=1)
    ok = d > sela
    L = GERAK[gerak][2] - GERAK[gerak][1]
    z = N_F * ((laju * T / L * (.94 + .12 * q[2]) + q[0]) % 1.0)
    f = np.floor(z).astype(int) % N_F
    w = np.round((z - np.floor(z)) * 4).astype(int)
    rg = (4 * q[1] * .999).astype(int)
    dk = d < dekat
    for k in sorted(set(zip(f[ok].tolist(), w[ok].tolist(), rg[ok].tolist(), dk[ok].tolist()))):
        i = ok & (f == k[0]) & (w == k[1]) & (rg == k[2]) & (dk == k[3])
        a = (rasa, bersenjata, k[3])
        campuran(m, cetak(gerak, k[0], k[2], *a), cetak(gerak, (k[0] + 1) % N_F, k[2], *a), k[1] / 4, p[i], yaw[i], s_[i])


def satu(m, klip, t, o, R=eye3, s=1.10, ragam=0, rasa="galak", alat="", bertopi=True, ubah=None, h=None):
    """h: sendi hasil campuran beberapa rekaman (lihat aksi()), menggantikan klip dan t.
    Satu prajurit rinci dari rekaman klip pada detik t, dengan putaran bebas R. ubah(v, rig) boleh mengatur posenya. Mengembalikan letak tangan dan arah senjata (dunia)."""
    v, rig = pose_rekam(h) if h is not None else pose_klip(klip, round(float(t), 4))
    v, rig = v.copy(), dict(rig)
    if ubah:
        v, rig = ubah(v, rig)
    if np.linalg.norm(np.asarray(o, float) + s * (R @ V(0, 1.3, 0)) - m.eye) < 1.75:                                  # tidak menabrak lensa
        return np.asarray(o, float) + s * (R @ V(0, 2.4, 0)), [np.asarray(o, float)] * 2, R @ V(0, 1, 0)
    g = Mesh()
    c, H, tg, D = badan(g, v, rig, ragam, rasa, ALAT[ragam % 4] if alat == "" else alat, bertopi)
    tempel(m, g, np.asarray(o, float), R, s)
    W = lambda q: np.asarray(o, float) + s * (R @ q)
    return W(c), [W(q) for q in tg], R @ D


def aksi(T, *babak, halus=.16):
    """Sendi seorang prajurit dari beberapa rekaman berurutan yang saling melebur. babak = (mulai, klip, detik awal, kecepatan)."""
    h = None
    for a, n, t0, laju in babak:
        if h is None:
            h = cuplik(n, t0 + (T - a) * laju)
        elif T > a:
            w = min(1.0, (T - a) / halus)
            h = campur_(h, cuplik(n, t0 + (T - a) * laju), w * w * (3 - 2 * w))
    return h


def terlempar(m, t, p0, yaw, v, ragam=0, s=1.10, benih=0, g=15.0, putar_=None, rasa="pusing", alat=True, h0=None, lantai=0.0):
    """Prajurit yang terpental: melayang terjungkal, jatuh telentang, terseret sebentar, lalu diam. Senjatanya lepas sendiri. p0 = letak kaki saat terkena, v = kecepatan awal."""
    q = np.random.default_rng(benih + 71).random(6)
    v = np.asarray(v, float)
    H = 1.30 * s
    c0 = np.asarray(p0, float) + V(0, H, 0)
    y1 = lantai + .42 * s
    tl = (v[1] + np.sqrt(v[1] ** 2 + 2 * g * max(.01, c0[1] - y1))) / g
    w = min(t, tl)
    c = c0 + v * w - V(0, .5 * g * w * w, 0)
    e = t - tl
    if e > 0:                                                                  # terseret dan memantul sedikit
        c = c + V(v[0], 0, v[2]) * .16 * (1 - np.exp(-5 * e)) + V(0, .30 * abs(sin(pi * min(1, e / .30))) * (e < .30), 0)
    datar = np.arctan2(-v[0], -v[2])                                           # menghadap asal pukulan
    k = min(1.0, t / .22)
    ya = yaw + ((datar - yaw + pi) % (2 * pi) - pi) * k * k * (3 - 2 * k)
    n = (1 if tl > .75 else 0) + (1 if tl > 1.25 else 0) if putar_ is None else putar_
    u = min(1.0, t / tl)
    sudut = -(pi / 2 + 2 * pi * n) * (u * (1.15 - .15 * u))
    R = rot(ya) @ tilt(sudut) @ rot((q[0] - .5) * 1.2 * u) @ roll((q[1] - .5) * .5 * sin(pi * u))
    hk = cuplik("Hit_Knockback_RM", .14 + .42 * min(1, t / .55))
    if h0 is not None and t < .12:
        hk = campur_(h0, hk, t / .12)
    if e > -.12:
        x = min(1.0, (e + .12) / .35)
        hk = campur_(hk, cuplik("Idle_Loop", .4), .8 * x * x * (3 - 2 * x))
    satu(m, "", 0, c - s * (R @ V(0, 1.30, 0)), R, s, ragam, rasa, None, True, None, hk)
    if alat:
        jenis = ALAT[ragam % 4]
        va = v * V(.55, 1.0, .55) + V(3.0 * (q[2] - .5), 2.0 + 2.5 * q[3], 2.0 * (q[4] - .5))
        a0 = c0 + rot(yaw) @ V(.5, .1, .4)
        ta = (va[1] + np.sqrt(va[1] ** 2 + 2 * g * max(.01, a0[1] - .1))) / g
        w = min(t, ta)
        a = a0 + va * w - V(0, .5 * g * w * w, 0)
        a[1] = max(a[1], lantai + .10)
        k = (1 - w / ta) ** 1.0
        f = 6.3 * q[5] + (9 + 6 * q[2]) * w
        D = V(cos(3 * q[4]) * cos(f), sin(f), sin(3 * q[4]) * cos(f))
        if k < .25:                                                            # rebah saat menyentuh tanah
            D = unit(D * V(1, (k / .25), 1) + 1e-6)
        senjata(m, a, D, jenis, s)


def pretel(m, t, a, D, jenis, benih=0, s=1.10, lantai=0.0, g=20.0):
    """Potongan senjata yang lepas satu per satu, jatuh, dan memantul sekali. a, D = letak dan arah senjata saat terpotong. Potongan di kepalan digambar bersama orangnya."""
    Q = sumbu(D)
    for j, (b, y) in enumerate(alat_iris(jenis)):
        if j == PUNTUNG[jenis]:
            continue
        q = np.random.default_rng(benih * 9 + j).random(5)
        t1 = t - .05 * (len(SAMB[jenis]) - 2 - j)                              # ujungnya lepas lebih dulu
        t1 = max(0.0, t1)
        p0 = a + s * y * D
        v = V(.8 * (q[0] - .5), .9 + .9 * q[1], .8 * (q[2] - .5)) + .5 * D * V(1, 0, 1)
        dasar = lantai + .09
        tl = (v[1] + np.sqrt(v[1] ** 2 + 2 * g * max(.01, p0[1] - dasar))) / g
        w = min(t1, tl)
        p = p0 + v * w - V(0, .5 * g * w * w, 0)
        e = t1 - tl
        if e > 0:
            p = p + V(0, .28 * abs(sin(pi * min(1, e / .26))) * (e < .26), 0) + .10 * V(v[0], 0, v[2]) * min(1, 4 * e)
        u = min(1, t1 / tl)
        # berputar lalu rebah: sumbunya mendatar saat menyentuh tanah
        dat = unit(D * V(1, 0, 1) + V(.02, 0, .01))
        d2 = unit(lerp(D, dat, u * u) + V(0, .55 * sin(pi * u) * (q[3] - .5), 0))
        R = sumbu(d2) @ rot(7 * (q[4] - .5) * u)
        taruh_(m, b, p, R, s)
