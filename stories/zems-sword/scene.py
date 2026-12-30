"""Never Make Zems Draw His Sword. Satu putaran 58,77 detik: gambar terakhir menyambung ke gambar pertama."""
import sys
from math import cos, exp, pi, sin
from pathlib import Path

from functools import lru_cache

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "umum"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from alat import *  # noqa: F401,F403
from alat import krall as _krall
import desa
import pasar as P
import prajurit as Pj
import vfx as X
import warga  # noqa: F401
from benda import kotak, tempel
from engine.core import Mesh
from engine.scene import Scene
from jam import *  # noqa: F401,F403
from krall import BESI_, PUSAT_IRIS, botol, dumpling
from tetap import CAHAYA, CELAH, LETAK, meledak, tampil
from tokoh import ABU, CAT, KERTAS, LAVENDER, KREM, MERAH, bola, putar

BIASA = dict(senyum=.02, mata=.78, alis=-.35, marah=.25)                       # wajah Zems sehari-hari: datar, agak bosan
Z0 = V(0, 0, 0)                                                                # Zems berdiri di sini sepanjang cerita
KR = V(0, 0, -13.0)                                                          # Krall berhadapan dengannya, gunung di belakang Krall
MJ = V(-.1, 0, -1.45)                                                          # meja tinggi Zems
EFEK = {}


def di_efek(f):
    EFEK[f.__name__[2:]] = f
    return f


# ------------------------------------------------------------ alat adegan
def seting(m, T, redup=0.0, silau=0.0, pusat=(0, 0, 0), langit=0.0):
    """redup 0..1 = dunia meredup kebiruan saat kekuatan Zems keluar; silau = cahaya sekejap di pusat."""
    m.uniforms["glint"], m.uniforms["flash"], m.uniforms["burst"], m.uniforms["tm"] = float(redup), float(silau), tuple(map(float, pusat)), T
    langit_(m, langit)


langit_, gunung = P.langit_, P.gunung


def debu(m, c, t, r=2.0, n=8, umur=.8, kuat=.45):
    if 0 < t < umur and getattr(m, "air", None) is not None:
        u = t / umur
        for j in range(n):
            a = 2 * pi * j / n + .4 * r
            m.air.emit(np.asarray(c, float) + V(r * u**.6 * sin(a), .12 * r + .45 * r * u, r * u**.6 * cos(a)), .18 * r + .35 * r * u, kuat * (1 - u), 3, j / n)


def zems(m, T, o=Z0, yaw=pi, id="zems", rasa=None, **a):
    return tampil(m, T, "zems", o, yaw, id=id, rasa=dict(BIASA, **(rasa or {})), **a)


TEGAK = dict(kanan=(-3.0, 5.42, 1.7), kiri=(2.7, 3.4, 1.4), D=(-.12, -1, .06))   # sikap Krall: kepala godam bertumpu di tanah


def raksasa(m, T, o=KR, yaw=0.0, D=TEGAK["D"], **a):
    """Krall dengan godamnya. kanan = genggaman di gagang, D = arah kepala godam (koordinat Krall)."""
    a.setdefault("kanan", TEGAK["kanan"])
    a.setdefault("kiri", TEGAK["kiri"])
    return _krall(m, T, o, yaw, bilah=None if D is None else rot(yaw) @ unit(np.asarray(D, float)), **a)


def butir(m, c, t, n, kec, ukuran, benih=0, warna=(CAT, 27), g=22.0, lantai=0.0):
    """Serpihan yang terlempar lalu jatuh."""
    if t <= 0:
        return
    q = np.random.default_rng(benih).random((6, n))
    for j in range(n):
        a = 2 * pi * q[0, j]
        v = kec * V((.4 + .8 * q[1, j]) * sin(a), .6 + .9 * q[2, j], (.4 + .8 * q[1, j]) * cos(a))
        tj = (v[1] + np.sqrt(v[1]**2 + 2 * g * max(.01, c[1] - lantai))) / g
        w = min(t, tj)
        p = np.asarray(c, float) + v * w + V(0, -.5 * g * w * w, 0)
        if t > tj + 1.6:
            continue
        s = ukuran * (.5 + .9 * q[3, j])
        p[1] = max(p[1], lantai + .4 * s)
        m.box(p, V(s, .7 * s, .9 * s), *warna, rot(9 * q[4, j] + 7 * w) @ tilt(6 * w * (q[5, j] + .4)))


def garis_biru(m, z, L, h, w, y0=.0):
    """Sabetan tipis tegak di bidang x = 0 yang melaju ke -z: bulan sabit yang dilihat dari belakang hanya segaris."""
    u = np.linspace(-1, 1, 15)
    d = z + L * u * u
    t = L * .55 * (1 - u * u) ** .7
    y = y0 + h * (u + 1) / 2
    for x in (-1, 1):
        q = np.stack([np.stack((0 * u + x * w * e, y, d + t * k), 1) for k, e in ((0, .15), (.35, 1), (1, .05))], 1)
        n = np.broadcast_to(V(x, 0, 0), q.shape)
        m.add(q if x < 0 else q[:, ::-1], CAHAYA, 1.0, n if x < 0 else n[:, ::-1], q, False)
    for a, b in zip(range(14), range(1, 15)):
        m.rod(V(0, y[a], d[a]), V(0, y[b], d[b]), .8 * w, CAHAYA, 1.0, 7)


def garis_gunung(m, u, tebal=.9):
    """Garis biru memanjat muka gunung sampai puncak benteng; u 0..1."""
    v, _ = P.gunung_cetak()
    v = v[(np.abs(v[:, 0]) < 7) & (v[:, 9] != 3)]
    y = np.linspace(-2, P.TG * .9 + 46, 40)
    z = np.array([v[np.abs(v[:, 1] - q) < 7][:, 2].max(initial=4) for q in y]) + 1.6
    p = np.stack((0 * y, y, z), 1) + P.GN
    n = max(2, int(u * 40))
    for a, b in zip(p[:n], p[1:n]):
        m.rod(a, b, tebal, CAHAYA, 1.0, 7)


# ############################################################ gunung terbelah
KIP = V(-2.7, 5.0, 1.9)


def _daya(T):
    return meledak(T, T_LEDAK) * (1 - ease(T_MASUK + .02, T_MASUK + .30, T))


def _cabut(T):
    return CELAH * (ease(T_KLIK - .03, T_KLIK + .05, T) - ease(T_MASUK - .10, T_MASUK, T))


def _garuk(T, a, b):
    """Tangan kiri Krall menggaruk perut yang geli."""
    u = ease(a, a + .35, T) * (1 - ease(b - .35, b, T))
    return lerp(V(2.7, 3.4, 1.4), V(.75, 4.9 + .28 * sin(17 * T), 2.55), u)


def _krall_gunung(m, T, **a):
    """Krall dari dikenai garis sampai menyuruh pasukannya: geli, terkikik, menoleh, terpaku, lalu murka."""
    geli = denyut(T_LEWAT, T_LEWAT + .5, T)
    kikik = ease(26.4, 27.0, T) * (1 - ease(29.2, 29.7, T))
    b = bicara(T, 28.1, 29.7)
    a = dict(dict(kiri=_garuk(T, 25.6, 29.9), lean=-.10 * geli + .05 * kikik * sin(15 * T) - .14 * denyut(28.1, 28.8, T), bob=.10 * kikik * abs(sin(15 * T)) - .10 * geli, tunduk=.30 * ease(24.0, 24.3, T) * (1 - ease(25.6, 26.2, T)) + .05 * kikik * sin(15 * T),
                  marah=.75 - .75 * ease(24.0, 24.4, T) - 0 * T, senyum=.9 * kikik, buka=max(b, .35 * kikik * (T < 28.0)), mata=1.25 if 23.95 < T < 24.6 else 1 - .25 * kikik, lirik=(0, -.8 * ease(24, 24.3, T) * (1 - ease(25.4, 25.8, T)))), **a)
    return raksasa(m, T, **a)


def penonton(m, T, kaget=0.0, lihat=None, id="w"):
    """Warga di kiri kanan jalan. kaget 0..1: mundur dan mengangkat tangan."""
    for n, o, y in (("bibi", V(3.4, 0, -1.4), -2.3), ("roti", V(-4.9, 0, -4.6), 1.9), ("bunga", V(-4.6, 0, -1.9), 2.2), ("bocah", V(-3.9, 0, -3.2), 2.0), ("nelayan", V(5.2, 0, .6), -2.4)):
        q = (sum(map(ord, n)) % 7) / 7
        if lihat is not None:
            y = ke(o, lihat)
        s = kaget * (1 + .08 * sin(13 * T + 6 * q))
        d = 1 if n in ("bibi", "nelayan") else -1
        tampil(m, T, n, o + V(.5 * d * kaget, 0, .3 * kaget), y, id=id + n, ka=lerp(V(-.50, 1.42, .16), V(-.62, 2.55 + .2 * q, .55), min(1, s)), ki=lerp(V(.50, 1.42, .16), V(.60, 2.50 + .2 * q, .55), min(1, s)), jari=("kertas" if kaget > .3 else None,) * 2,
               lean=-.10 * kaget, rasa=dict(buka=.55 * kaget, mata=1 + .3 * kaget, senyum=.1 * (1 - kaget), sedih=.7 * kaget))


def klik(m, T):
    """Satu inci: pedang keluar, dunia berhenti sebentar, lalu kekuatannya keluar."""
    d = _daya(T)
    seting(m, T, .85 * ease(T_LEDAK - .10, T_LEDAK + .12, T) * (1 - .55 * ease(24.5, 25.2, T)), .22 * exp(-abs(T - T_LEDAK) / .06), (0, 2, .4))
    u = P.buka_gunung(T, T_RETAK)
    gunung(m, T, u, exp(-max(0, T - T_RETAK) / 1.6))
    zems(m, T, ka="gagang", cabut=_cabut(T), daya=d, angin=min(1, d), lean=.05 * ease(T_KLIK, T_LEDAK, T) - .05 * denyut(T_LEDAK, T_LEDAK + .3, T), rasa=dict(marah=.25 + .3 * min(1, d)))
    _krall_gunung(m, T)
    penonton(m, T, .9 * ease(T_LEDAK + .05, T_LEDAK + .30, T))
    pecahan_meja(m, T)
    if T_GARIS <= T < T_KENA:
        z = -float(kw(T, (T_GARIS, 1.0), (T_LEWAT, 13.0), (T_LEWAT + .22, 34.0), (T_KENA, 282.0)))
        h = float(kw(T, (T_GARIS, 3.4), (T_LEWAT, 12.5), (T_KENA, 80.0)))
        garis_biru(m, z, .9 + .10 * h, h, .035 + .0035 * h)
    if T_KENA <= T < T_RETAK + .12:
        garis_gunung(m, ease(T_KENA, T_RETAK - .06, T))
    if T > T_RETAK:                                                            # debu tebal di kaki dan batu yang berjatuhan dari belahannya
        for j in range(9):
            t0 = T_RETAK + .15 + .42 * j
            for s in (-1, 1):
                debu(m, P.GN + V(s * (18 + 9 * (j % 4)), 2, 158 - 6 * j), T - t0, 34 + 5 * (j % 3), 7, 3.4, .50)
        for j in range(4):
            butir(m, P.GN + V(0, 105 - 18 * j, 60 + 14 * j), T - T_RETAK - .12 - .30 * j, 11, 21, 6.5, 30 + j, (CAT, (ABU, LAVENDER, KERTAS)[j % 3]), 26)
    if T > T_LEDAK:
        debu(m, V(0, 0, 0), T - T_LEDAK, 4.6, 14, 1.1, .5)


def pecahan_meja(m, T):
    """Sisa meja yang dihantam Krall tadi."""
    q = np.random.default_rng(8).random((5, 16))
    for j in range(16):
        a = 2 * pi * q[0, j]
        r = .5 + 1.5 * q[1, j]
        kotak(m, MJ + V(r * sin(a), .06, r * cos(a) * .8), V(.18 + .5 * q[2, j], .10, .14 + .16 * q[3, j]), CAT, KUL if j % 3 else 64, rot(7 * q[4, j]), .016)


KUL = 8                                                                        # cokelat papan meja


@di_efek
def e_klik(T, eye):
    h = V(.62, 2.95, .42)
    h = h + .75 * unit(h - np.asarray(eye, float))                             # cahayanya di belakang tangan, jadi jari tetap utuh
    d = X.pukulan(h, T - T_KLIK, .8, X.ES_, None, 20, benih=1, kilat=.7) + X.dinding_kejut(V(0, 0, 0), T - T_LEDAK, X.ES_, 9.0, 3.2, .55) + X.tanah_retak(V(0, 0, 0), T - T_LEDAK, X.ES_, 4.6, 2.4)
    d += X.pukulan(V(0, 2.2, 0), T - T_LEDAK, 3.0, X.ES_, 0, 46, benih=2, kilat=.22, laju=1.7) + X.cincin_suar(V(0, 2.4, 0), T - T_LEDAK, 7.0, X.ES_, .5, .05)
    d += X.pukulan(P.GN + V(0, 6, 152), T - T_KENA, 46, X.ES_, None, 60, benih=4, kilat=.7, laju=3) + X.cincin_suar(P.GN + V(0, P.TG * .9 + 30, 10), T - T_RETAK, 90, X.ES_, .7, .04)
    if T_LEDAK < T < T_GARIS:
        d += X.tersedot(h, T, 1.6, X.ES_, 26, 2.2, benih=3, kuat=1 - ease(T_GARIS - .1, T_GARIS, T))
    return d


klik2 = klik3 = klik4 = klik5 = klik6 = klik7 = klik


def lihat_(m, T):
    """Pedang masuk lagi; Krall menengok gunungnya, terpaku, lalu mengerahkan pasukan."""
    seting(m, T)
    gunung(m, T, P.buka_gunung(T, T_RETAK), .25 * exp(-max(0, T - 28) / 1.6))
    v = bicara(T, *U["look behind you"][:2])
    d = _daya(T)
    tr = ease(T_MASUK + .12, T_MASUK + .62, T)
    tunjuk_ = ease(30.0, 30.4, T)
    zems(m, T, ka="gagang" if tr < 1 else None, raih=1 - tr, cabut=_cabut(T), daya=d, angin=min(1, d), nod=-.10 * tunjuk_ + .04 * v, turn=.0, rasa=dict(buka=v, lirik=(0, .45 * tunjuk_), alis=-.35 + .3 * tunjuk_))
    toleh = ease(31.05, 31.75, T) - ease(33.45, 33.72, T)                     # menoleh ke belakang, lalu berbalik marah
    kaget = ease(31.70, 31.95, T) - ease(33.45, 33.70, T)
    murka = ease(33.50, 33.74, T)
    v = max(bicara(T, 31.7, 33.5), bicara(T, 33.65, 34.5))
    tun = ease(33.58, 33.80, T)
    kiri = lerp(lerp(V(2.7, 3.4, 1.4), V(1.9, 5.6, 1.9), kaget), V(1.0, 4.5, 5.2), tun)
    raksasa(m, T, puntir=.55 * toleh - .30 * tun, toleh=1.05 * toleh, tunduk=-.10 * kaget, lean=-.06 * kaget + .16 * murka, bob=-.25 * denyut(33.52, 33.80, T) - .15 * kaget, kiri=kiri, jari_ki=(1 if tun > .5 else .55 * kaget, .55 * kaget * (1 - tun), .5 * kaget * (1 - tun), .45 * kaget * (1 - tun), .5 * kaget),
            marah=.3 * (1 - kaget) + .9 * murka - .3 * kaget, sedih=1.0 * kaget, mata=1 + .35 * kaget, buka=max(v, .30 * kaget * (T > 31.75), .25 * murka * (T > 34.4)), senyum=0)
    penonton(m, T, .25, V(0, 0, -30), "w2")
    pecahan_meja(m, T)
    datang(m, T)
    if T > 29:
        for s in (-1, 1):
            for j in range(4):
                debu(m, P.GN + V(s * (30 + 22 * j), 2, 150 - 9 * j), T - 28.6 - .5 * j, 30, 7, 3.6, .40)


def datang(m, T):
    """Pasukan keluar dari balik rumah dan berlari ke jalan."""
    t = T - 33.80
    if t < 0:
        return
    q = np.random.default_rng(4).random((3, 34))
    s = np.where(np.arange(34) % 2, 1, -1)
    x = np.concatenate([[0]])
    mulai_ = V(1, 0, 0) * (s * (13.5 + 7 * q[0]))[:, None] + V(0, 0, 1) * (-31 - 5 * q[1])[:, None]
    tuju = V(1, 0, 0) * (s * (1.5 + 5.0 * q[2]))[:, None] + V(0, 0, 1) * (-21 - 7 * q[1])[:, None]
    d = tuju - mulai_
    L = np.linalg.norm(d, axis=1)
    j = np.minimum(8.5 * t + 3, L)
    arah = d / L[:, None]
    p = mulai_ + arah * j[:, None] + V(0, 0, 1) * np.maximum(0, 8.5 * t + 3 - L)[:, None]
    sampai = 8.5 * t + 3 > L
    Pj.pasukan(m, p, np.where(sampai, 0.0, np.arctan2(arah[:, 0], arah[:, 2])), "lari", T, 6, laju=1.25)


@di_efek
def e_lihat_(T, eye):
    return X.pukulan(V(.62, 2.85, .42), T - T_MASUK, .7, X.ES_, None, 14, benih=1, kilat=.5)


lihat_2 = lihat_3 = lihat_4 = lihat_


# ############################################################ pertarungan
KF = V(0, 0, -29.0)                                                            # Krall menonton dari belakang pasukannya
BARIS = np.array([(x + .35 * sin(7.1 * r + 3 * x), r) for r in range(9) for x in ((-4.6, -2.75, -.9, .9, 2.75, 4.6) if r % 2 else (-3.7, -1.85, 0, 1.85, 3.7))])
LAMBAT.update(maju=[(34.0, 1), (f(2) - .01, 1), (f(2) + .04, .28), (f(2) + .15, .28), (f(2) + .23, 1), (f(3) - .01, 1), (f(3) + .04, .28), (f(3) + .20, .28), (f(3) + .30, 1), (T_TENDANG - .02, 1), (T_TENDANG + .05, .22), (T_TENDANG + .42, .22), (T_TENDANG + .58, 1), (39, 1)],
              sabet=[(38.0, 1), (T_SAPU - .02, 1), (T_SAPU + .05, .25), (T_SAPU + .62, .25), (T_SAPU + .78, 1), (43.5, 1)],
              kepung=[(42.5, 1), (T_TIMPA - .16, 1), (T_TIMPA - .02, .06), (T_KLIK2 - .06, .06), (T_KLIK2 + .05, .5), (T_PRETEL[0] - .05, .5), (T_PRETEL[0] + .10, .55), (T_PRETEL[2], .55), (T_PRETEL[2] + .25, 1), (48.5, 1)])


def Cm(n, t):
    return waktu(n, t)


def barisan(T, t0, depan=-5.4, jarak=1.75, dari=-19.0, laju=8.6):
    """Letak pasukan yang berlari lalu berhenti berbaris."""
    z1 = depan - jarak * BARIS[:, 1]
    z = np.minimum(z1, dari - 1.9 * BARIS[:, 1] + laju * max(0, T - t0))
    return np.stack((BARIS[:, 0], 0 * z, z), 1), z >= z1 - 1e-6


def pasukan_(m, T, p, diam, hidup=None, benih=6, rasa="galak", gerak="siaga", dekat=9.0):
    """Pasukan massal: yang berlari dan yang sudah siaga."""
    ok = np.ones(len(p), bool) if hidup is None else hidup
    for g_, i in (("lari", ok & ~diam), (gerak, ok & diam)):
        if i.any():
            Pj.pasukan(m, p[i], 0.0, g_, T, benih + int(g_ != "lari"), dekat=dekat, laju=1.25 if g_ == "lari" else 1.0, rasa=rasa)


def sejak(T, a, b):
    return ease(a, b, T)


def penusuk(m, T, t0, akhir, ragam, sasaran, tahan=.55, terinjak=None, laju=8.2, balik=.35, rasa="galak"):
    """Prajurit tombak menghadap +z: berlari, ancang-ancang menarik tombak ke belakang, menusuk tepat di t0 ke arah sasaran (dunia).
    terinjak = (detik, titik di tanah): ujung tombaknya tertahan di situ dan ia menarik-narik sia-sia."""
    a = akhir - V(0, 0, laju) * max(0, (t0 - .34) - T) - V(0, 0, .60) * (1 - ease(t0 - .30, t0, T))
    h = Pj.aksi(T, (0, "Jog_Fwd_Loop", .2 * ragam, 1.25), (t0 - .42, "Sword_Idle", .3, 1.0))
    tarik, dor = ease(t0 - .42, t0 - .14, T), ease(t0 - .10, t0 + .02, T)
    kembali = ease(t0 + tahan, t0 + tahan + balik, T)
    k = dor * (1 - .8 * kembali)
    c = lerp(V(.46, .80, -.42), V(.40, 1.02, .58), k)
    x = 0.0
    if terinjak:
        x = ease(terinjak[0] - .05, terinjak[0] + .05, T) * (1 - ease(terinjak[2] - .34, terinjak[2] - .14, T))
        w = x * ease(terinjak[0] + .15, terinjak[0] + .3, T)
        c = lerp(c, V(.42, .50 + .05 * sin(21 * T) * w, .30 - .10 * w * (1 + sin(21 * T))), x)
        a = a - V(0, 0, .10) * w * (1 + sin(21 * T))
        sasaran = lerp(np.asarray(sasaran, float), np.asarray(terinjak[1], float), x)

    def ubah(v, rig):
        rig["D"] = rig["D"] @ rot(.42 * tarik * (1 - 1.7 * k) * (1 - x)) @ tilt(.20 * k * (1 - x) - .20 * x)
        g_ = a + 1.10 * (np.asarray(v[:3]) + rig["D"] @ c)
        D = lerp(unit(V(-.05, .10, 1)), unit(np.asarray(sasaran, float) - g_), max(k, x))
        rig["alat"] = (c, rig["D"].T @ unit(D), tarik)
        return v, rig
    return Pj.satu(m, "", 0, a, eye3, 1.10, ragam, "takut" if x > .9 else rasa, ubah=ubah, h=h)


INJ = V(.34, .07, -.40)                                                        # tempat tombak terinjak


def maju(m, T):
    """Babak 1: tangan tetap di saku. Dua tusukan lewat di samping kepalanya, tombak diinjak, pemiliknya ditendang, barisan roboh seperti pin."""
    C = lambda t: waktu("maju", t)
    seting(m, T)
    gunung(m, T, P.buka_gunung(60, 0))
    pecahan_meja(m, T)
    A, B_, I, K = C(f(2)), C(f(3)), C(T_INJAK), C(T_TENDANG)
    e1 = ease(A - .20, A - .02, T) - ease(B_ - .20, B_ - .03, T)
    e2 = ease(B_ - .20, B_ - .02, T) - ease(B_ + .20, B_ + .40, T)
    inj = ease(I - .30, I - .10, T) - ease(I - .05, I + .02, T)
    injak_ = ease(I - .30, I - .10, T) * (1 - ease(K - .40, K - .28, T))
    angkat = ease(K - .40, K - .12, T) - ease(K + .50, K + .85, T)
    ten = ease(K - .07, K + .02, T) - ease(K + .26, K + .60, T)
    lompat = ease(K - .42, K - .04, T)
    o = Z0 + V(.40 * e1 - .40 * e2, .22 * sin(pi * lompat), -.95 * lompat)
    ka_, ki_ = o + V(.20, 0, .02), o + V(-.20, 0, .02)                         # telapak kanan dan kiri Zems di dunia (ia menghadap -z)
    tumpu = Z0 + V(-.20 - .40 * (ease(B_ - .20, B_ - .02, I - .34) - ease(B_ + .20, B_ + .40, I - .34)), 0, .02)
    ki_ = lerp(tumpu, ki_, ease(.001, .45, lompat))                            # kaki kiri tetap menapak di bekas elakannya sampai ia melompat menendang
    kk = lerp(ka_, INJ + V(0, .72 * inj + .02, .10), injak_)
    kk = lerp(kk, lerp(o + V(.16, 1.00, -.35), o + V(.06, 1.42, -1.20), ten), angkat)
    bebas_ = injak_ > .01 or angkat > .01
    zems(m, T, o, pi + .12 * (e1 - e2) - .20 * ten, feet=[(kk, None if bebas_ else 0), (ki_, None if K - .50 < T < K + .08 else 0)] if T > I - .34 else None, bank=.26 * e1 - .26 * e2 - .12 * angkat, lean=-.06 * (e1 + e2) - .36 * ten - .06 * angkat, turn=-.22 * e1 + .22 * e2 + .1 * ten,
         nod=.20 * injak_ * (1 - angkat), bob=-.05 * (e1 + e2) - .08 * (injak_ - inj) * (injak_ > inj), rasa=dict(lirik=(0, -.5 * injak_), mata=.70))
    if T < K + .32:
        penusuk(m, T, A, V(-1.00, 0, -3.10) + V(-1.9, 0, -4.4) * ease(I - .10, I + .35, T), 0, V(-.36, 2.72, .6), tahan=.06, balik=.13)
    penusuk_ = T < K
    if penusuk_:
        penusuk(m, T, B_, V(.02, 0, -2.80), 2, V(.36, 2.72, .6), terinjak=(I, INJ, K))
    vv = 14.0
    p, diam = barisan(T, C(34.40))
    th = np.full(len(p), 1e9)
    kena = np.abs(BARIS[:, 0]) < .9 + .42 * BARIS[:, 1]
    zz = -5.4 - 1.75 * BARIS[:, 1]
    th[kena] = K + (np.abs(zz[kena] + 2.8) - 1.0) / vv * (1 + .03 * BARIS[kena, 1])
    pasukan_(m, T, p, diam, T < th)
    if T >= K:
        Pj.terlempar(m, T - K, V(.02, 0, -2.80), 0.0, V(0, 4.4, -vv), 2, 1.10, 3)
        for i in np.where(kena & (T >= th))[0]:
            q = np.random.default_rng(int(i)).random(3)
            sx = np.sign(BARIS[i, 0] + .01 * (i % 2 - .5))
            r = BARIS[i, 1]
            Pj.terlempar(m, T - th[i], p[i], 0.0, V(sx * (1.2 + 4.2 * q[0]), 5.0 + 3.4 * q[1] - .25 * r, -(7.5 - .55 * r) * (.7 + .5 * q[2])), int(4 * q[2]), 1.08, int(i))
        for j, i in enumerate(np.where(kena)[0][::3]):
            debu(m, p[i], T - th[i] - .6, 1.8, 7, .9, .45)
        if T >= K + .32:
            Pj.terlempar(m, T - K - .32, V(-2.90, 0, -7.50), 0, V(-2.6, 4.2, -4.6), 0, 1.10, 5)
    debu(m, INJ, T - I, 1.0, 8, .6, .5)
    if T < A:                                                                  # debu derap kaki
        for j in range(8):
            t0 = C(34.6) + .11 * j
            debu(m, V(-4 + 1.15 * j, 0, -16 + 1.2 * j), T - t0, 1.7, 6, .7, .35)
    raksasa(m, T, KF, 0.0, marah=.9)


@di_efek
def e_maju(T, eye):
    C = lambda t: waktu("maju", t)
    K = C(T_TENDANG)
    return X.pukulan(V(.05, 1.75, -2.30), T - K, 1.9, X.ES_, 0, 40, benih=5, kilat=.35, laju=1.6) + X.cincin_suar(V(.05, 1.75, -2.35), T - K, 4.2, X.ES_, .22, .05, V(0, 0, -1)) + X.pukulan(INJ, T - C(T_INJAK), .55, X.ES_, 0, 16, benih=6, kilat=.25)


maju2 = maju3 = maju4 = maju5 = maju6 = maju7 = maju


# ------------------------------------------------------------ babak 2: pedang di tangan, tetap di dalam sarungnya
O1 = V(0, 0, -.95)
CS = V(-1.5, 0, -2.4)                                                          # pusat sapuan
ZE = V(-1.5, 0, -19.0)                                                          # ujung lesatan
PUNG = V(-.87, 2.87, -.51)                                                     # letak gagang di punggung, koordinat Zems
DPUNG = V(.68, -.74, .05)


def kunci_(T, K_, i):
    """Nilai kunci gerak: K_ = [(detik, tangan, arah pedang)], i = 1 tangan, 2 arah."""
    return kw(T, *[(q[0], *q[i]) for q in K_])


def jejak(m, T, id="zems", lama=.11, panjang=(.9, 2.35), kuat=1.0):
    """Bekas ayunan pedang bersarung, dihitung dari letak pedang yang benar-benar digambar."""
    if HL.merekam():
        return
    from tetap import _putaran, GAGANG
    A_, B2 = [], []
    for d in np.linspace(lama, 0, 12):
        h = HL._ambil(id, T - d)
        if h is None:
            return
        X_ = -_putaran(h["arah"][0], h["telapak"][0])[:, 0]
        c = np.asarray(h["g"][0], float)
        A_.append(c + panjang[0] * X_)
        B2.append(c + panjang[1] * X_)
    A_, B2 = np.array(A_), np.array(B2)
    v = np.linalg.norm(B2[-1] - B2[0]) / lama
    if v < 9:
        return
    w = np.linspace(0, 1, 12)[:, None]
    from benda import sabetan
    sabetan(m, .5 * (A_ * (1 - .75 * w[::-1]) + B2 * (1 + .75 * w[::-1])) if False else .5 * (A_ + B2) + .5 * (B2 - A_) * (1 - w), (B2 - A_) * w, max(0.0, .85 - min(.85, (v - 9) / 14) * kuat), 4)


@lru_cache(None)
def _roboh():
    """Prajurit yang roboh di babak 1, digambar sekali."""
    g_ = Mesh()
    g_.eye = V(0, 3, 0)
    p, _ = barisan(99, 0)
    kena = np.abs(BARIS[:, 0]) < .9 + .42 * BARIS[:, 1]
    for i in np.where(kena)[0][::3]:
        q = np.random.default_rng(int(i)).random(3)
        sx, r = np.sign(BARIS[i, 0] + .01 * (i % 2 - .5)), BARIS[i, 1]
        c = V(sx * (4.3 + 1.2 * q[0]), 0, p[i][2] - 1.5)
        Pj.terlempar(g_, 9.0, c - V(0, 0, 1) * 0, 0.0, V(sx * .01, 5.0, -.01), int(4 * q[2]), 1.08, int(i))
    return g_


CAD = np.array([(x, 0, -26.2 - 1.5 * r) for r in range(3) for x in ((-5.4, -3.9, -2.5, 2.5, 3.9, 5.4) if r % 2 == 0 else (-4.7, -3.2, 3.2, 4.7))], float)


def cadangan(m, T, takut=0.0):
    """Sisa pasukan yang masih berdiri di samping kaki Krall."""
    Pj.pasukan(m, CAD, 0.0, "siaga" if takut < .5 else "takut", T, 9, rasa="galak" if takut < .5 else "takut", bersenjata=takut < .5)


def roboh(m):
    tempel(m, _roboh(), V(0, 0, 0))



def lawan(m, T, t0, akhir, dari, ragam, v, benih, sasaran, C0=0.4):
    """Satu penyerang yang berlari, mengangkat senjata, lalu terkena sarung pedang di detik t0 dan terpental."""
    yaw = ke(akhir, sasaran)
    if T >= t0:
        Pj.terlempar(m, T - t0, akhir, yaw, v, ragam, 1.10, benih, h0=Pj.aksi(t0, (0, "Sword_Idle", .3, 1.0)))
        return
    d = unit(np.asarray(dari, float) - akhir)
    a = akhir + d * 8.4 * max(0, t0 - .16 - T) + d * .9 * (1 - ease(t0 - .22, t0, T))
    y = ke(a, akhir) if t0 - T > .3 else yaw
    h = Pj.aksi(T, (0, "Sprint_Loop" if ragam % 4 in (1, 3) else "Jog_Fwd_Loop", .13 * benih, 1.15), (t0 - .34, "Sword_Idle", .3, 1.0))
    u = ease(t0 - .42, t0 - .16, T)
    k = ease(t0 - .12, t0 + .04, T)

    def ubah(v_, rig):
        rig["D"] = rig["D"] @ rot(.35 * u * (1 - 1.5 * k)) @ tilt(-.18 * u + .35 * k)
        rig["alat"] = (lerp(V(.40, 1.60, -.10), V(.20, 1.25, .70), k), unit(lerp(V(-.05, .85, -.50), V(-.15, .25, 1), k)), u)
        return v_, rig
    Pj.satu(m, "", 0, a, rot(yaw), 1.10, ragam, ubah=ubah, h=h)


def _sudut(d):
    a = np.deg2rad(d)
    return V(sin(a), 0, cos(a))


RING = [150, 184, 217, 250, 283, 316, 349, 382]                                # arah para pengeroyok; sisi warung dikosongkan


def _antre():
    return [(V(-1.5 + s * 1.35, 0, -7.2 - 3.0 * k), k, s) for k in range(4) for s in (-1, 1)]


def sabet(m, T):
    """Babak 2: sarung pedang diambil dari punggung, tiga pukulan di tiga ketuk, sapuan melingkar, lalu lesatan."""
    C = lambda t: waktu("sabet", t)
    seting(m, T)
    gunung(m, T, P.buka_gunung(60, 0))
    pecahan_meja(m, T)
    roboh(m)
    L, S1, S2, S3, SW, DS = C(T_LEPAS), *(C(t) for t in T_SABET), C(T_SAPU), C(T_MELESAT)
    K_ = [(L - .5, PUNG, DPUNG), (L, PUNG, DPUNG), (L + .14, V(-.75, 3.75, .05), V(.45, -.85, .25)), (L + .27, V(-.95, 2.7, .35), V(-.75, .45, -.45)),
          (S1 - .10, V(-1.05, 2.15, -.05), V(-.75, .25, -.60)), (S1, V(-.30, 1.95, 1.15), V(-.10, .12, 1)), (S1 + .09, V(.40, 1.95, .85), V(.95, .15, .30)), (S1 + .20, V(.42, 2.15, .60), V(.85, .40, -.25)),
          (S2 - .08, V(.42, 2.10, .55), V(.82, .30, -.40)), (S2, V(-.10, 2.10, 1.15), V(.05, .22, 1)), (S2 + .09, V(-.95, 2.55, .70), V(-.90, .45, .25)), (S2 + .22, V(-.75, 3.15, .25), V(-.35, .85, -.45)),
          (S3 - .08, V(-.45, 3.45, .15), V(.0, .55, -.85)), (S3, V(-.28, 2.35, 1.10), V(.05, .45, .95)), (S3 + .08, V(-.22, 1.55, 1.05), V(.05, -.50, .90)), (S3 + .22, V(-.50, 1.70, .75), V(-.45, -.25, .80)),
          (SW - .14, V(-.95, 1.85, .35), V(-.92, .02, .15)), (SW, V(-.70, 1.90, .85), V(-.55, .05, .85)), (SW + .12, V(-.70, 1.95, .85), V(-.55, .08, .85)),
          (DS - .16, V(-.80, 1.60, -.10), V(-.35, -.05, -.95)), (DS - .04, V(-.82, 1.55, -.25), V(-.30, -.05, -.95)), (DS + .16, V(-.90, 1.75, .55), V(-.80, .05, .45)), (DS + .30, V(-.85, 1.65, .55), V(-.80, -.45, .35)), (DS + .55, V(-.72, 1.55, .45), V(-.55, -.80, .25)), (60, V(-.72, 1.55, .45), V(-.55, -.80, .25))]
    naik = ease(L - .45, L - .12, T)
    putar_ = 2 * pi * ease(SW - .10, SW + .19, T)
    ds = ease(DS - .02, DS + .30, T)
    o = lerp(O1, CS, ease(S3 + .08, SW - .06, T))
    o = lerp(o, ZE, ds) + V(0, .25 * sin(pi * ds), 0)
    o = o + V(0, 0, -.35) * (ease(S1 - .08, S1 + .02, T) - ease(S1 + .15, S2 - .1, T)) + V(0, 0, -.45) * (ease(S3 - .08, S3 + .02, T) - ease(S3 + .1, S3 + .25, T))
    ayun = kw(T, (L, 0), (S1 - .12, -.55), (S1 + .07, .60), (S2 - .08, .55), (S2 + .08, -.60), (S3 - .10, -.35), (S3 + .06, .10), (SW - .16, -.60), (SW - .02, 0), (DS - .30, 0), (DS - .06, -.35), (DS + .2, .1), (60, .1))
    jongkok = denyut(S3 - .02, S3 + .30, T) * .22 + .30 * (ease(DS - .30, DS - .08, T) - ease(DS + .30, DS + .70, T)) + .16 * denyut(SW - .15, SW + .5, T)
    if T < L:
        tg = dict(ka="gagang", raih=naik)
    else:
        tg = dict(ka=tuple(kunci_(T, K_, 1)), bawa=True, arah_alat=tuple(kunci_(T, K_, 2)))
    zems(m, T, o, pi - ayun - putar_ * 1.0, turn=.75 * ayun, lean=.18 * denyut(S3 - .05, S3 + .25, T) + .34 * (ease(DS - .28, DS - .06, T) - ease(DS + .24, DS + .5, T)) - .06 * denyut(SW - .1, SW + .6, T), bob=-jongkok, rasa=dict(mata=.72, marah=.3), **tg)
    jejak(m, T)
    lawan(m, T, S1, V(.10, 0, -3.25), V(1.6, 0, -9.0), 1, V(5.6, 4.8, -8.0), 11, O1)
    lawan(m, T, S2, V(-.55, 0, -3.10), V(-4.5, 0, -8.0), 3, V(-8.5, 4.6, -4.5), 12, O1)
    lawan(m, T, S3, V(-.10, 0, -3.35), V(-.6, 0, -11.0), 0, V(.4, 3.6, -10.5), 13, O1)
    for j, a in enumerate(RING):
        d = _sudut(a)
        t1 = SW - .06 + .155 * ((a - 150) / 360)
        if T < C(T_SAPU - .23):
            break
        lawan(m, T, t1, CS + 2.2 * d, CS + 9 * d, (1, 3, 1, 0, 3, 1, 3, 1)[j], d * (6.2 + .5 * (j % 3)) + V(0, 6.0 + .7 * (j % 3), 0), 20 + j, CS)
    for p, k, s in _antre():
        t1 = C(T_ANTRE[k])
        if T < t1:
            lewat = DS + .30 * (abs(p[2] - CS[2]) / 17)
            kaku = ease(lewat - .02, lewat + .05, T)
            Pj.satu(m, "", 0, p, rot(0), 1.10, (k * 2 + (s > 0) * 3) % 4, "galak" if kaku < .5 else "takut", h=Pj.aksi(min(T, lewat + .04), (0, "Sword_Idle", .3 * k, 1.0)))
        else:
            Pj.terlempar(m, T - t1, p, 0.0, V(s * (2.4 + .3 * k), 9.4 + .4 * k, 1.4), (k * 2 + (s > 0) * 3) % 4, 1.10, 40 + 2 * k + (s > 0), g=17.0)
    cadangan(m, T)
    if .02 < ds < 1.6:
        for j in range(7):
            debu(m, lerp(CS, ZE, j / 6), T - DS - .30 * j / 6, 1.5, 7, .7, .45)
    debu(m, CS, T - SW, 3.2, 14, .8, .45)
    debu(m, ZE, T - DS - .30, 2.4, 12, .8, .5)
    for p, k, s in _antre():
        debu(m, p + V(s * 2.6, 0, .9), T - C(T_DARAT) + .02 * k, 1.6, 8, .7, .5)
    raksasa(m, T, KF, 0.0, marah=.9 - .9 * ease(SW, SW + .3, T), mata=1 + .3 * ease(SW, SW + .3, T), sedih=.4 * ease(DS, DS + .3, T))


@di_efek
def e_sabet(T, eye):
    C = lambda t: waktu("sabet", t)
    d = []
    for t, c, b in zip(T_SABET, (V(.05, 2.0, -2.7), V(-.55, 2.2, -2.55), V(-.10, 2.0, -2.9)), (1, 2, 3)):
        d += X.pukulan(c, T - C(t), 1.5, X.ES_, 0, 26, benih=b, kilat=.35, laju=1.5)
    SW = C(T_SAPU)
    d += X.dinding_kejut(CS, T - SW, X.ES_, 6.5, 2.0, .45) + X.cincin_suar(CS + V(0, 1.6, 0), T - SW, 5.5, X.ES_, .35, .05, V(0, 1, 0))
    for j, a in enumerate(RING):
        d += X.pukulan(CS + 1.9 * _sudut(a) + V(0, 1.7, 0), T - (SW - .06 + .155 * ((a - 150) / 360)), .42, X.ES_, 0, 10, benih=j, kilat=.5, laju=1.6)
    for p, k, s in _antre():
        d += X.pukulan(p + V(0, 1.7, .3), T - C(T_ANTRE[k]), 1.1, X.ES_, 0, 14, benih=5 + k, kilat=.4)
    return d


sabet2 = sabet3 = sabet4 = sabet5 = sabet6 = sabet7 = sabet8 = sabet


# ------------------------------------------------------------ babak 3: dikepung, lalu semua senjata pretel
KZ = ZE + V(1.2, 0, -9.6)                                                      # Krall ikut menghantam dari sini
ANGKAT = [(-1.9, 9.6, 2.7), (-.30, .93, -.22), (-1.5, 6.6, 4.0), (-.42, .62, .66)]                                        # puncak ayunan, lalu akhir ayunan: gagang miring di depan dada, kedua kepalan terlihat dari luar
KEP = [(j, 360 * (j + .5) / 13 + 6 * sin(5 * j)) for j in range(13)]


def _arah_kep(a):
    """Jangan ada yang berdiri tepat di jalur godam Krall."""
    return _sudut(a)


def _kep(j, a):
    rg = (0, 1, 3, 2, 1, 0, 3, 1, 2, 3, 0, 1, 3)[j]
    return rg, dict(tombak=3.35, golok=2.95, gada=2.80)[Pj.ALAT[rg]]


def _pose_kep(j, T, C):
    """Letak dan sikap satu pengepung pada detik cerita T: (letak, yaw, fungsi ubah)."""
    a = KEP[j][1]
    rg, r1 = _kep(*KEP[j])
    d = _sudut(a)
    A0, HT = C(T_KEPUNG), C(T_TIMPA)
    q = (j * .37) % 1
    r = kw(T, (A0 - .5, r1 + 3.4), (A0 + .10 + .1 * q, r1 + .95), (HT - .42, r1 + .85), (HT - .02, r1))
    u = ease(HT - .62 - .06 * q, HT - .26, T)
    k = ease(HT - .20, HT + .02, T)
    p = ZE + r * d
    yaw = ke(p, ZE)
    tujuan = ZE + V(.30 * sin(3 * j), 2.35 + .9 * ((j * .61) % 1), .30 * cos(5 * j)) + .72 * d

    def ubah(v, rig):
        rig["D"] = rig["D"] @ rot(.35 * u * (1 - 1.4 * k)) @ tilt(-.20 * u + .30 * k)
        if Pj.ALAT[rg] == "tombak":
            c0, c1 = V(.46, .95, -.42), V(.40, 1.02, .55)
        else:
            c0, c1 = V(.42, 1.66, -.10), V(.18, 1.30, .66)
        c = lerp(c0, c1, k)
        R_ = rot(yaw)
        g_ = p + 1.10 * (R_ @ (np.asarray(v[:3]) + rig["D"] @ c))
        D = R_.T @ unit(tujuan - g_)
        D0 = V(-.05, .12, 1) if Pj.ALAT[rg] == "tombak" else V(-.05, .85, -.50)
        rig["alat"] = (c, rig["D"].T @ unit(lerp(unit(D0), D, k if Pj.ALAT[rg] != "tombak" else max(k, .6 * u))), u if Pj.ALAT[rg] != "tombak" else 1.0)
        return v, rig
    h = Pj.aksi(T, (0, "Jog_Fwd_Loop", .2 * j, 1.1), (A0 + .08 + .1 * q, "Sword_Idle", .2 * q, 1.0))
    return p, yaw, ubah, h, rg


def kepung(m, T):
    """Babak 3: dikepung rapat, semua senjata turun, waktu hampir berhenti, satu klik, lalu semuanya terpotong."""
    C = lambda t: waktu("kepung", t)
    HT, KL, PT, KP_ = C(T_TIMPA), C(T_KLIK2), [C(t) for t in T_PRETEL], C(T_KEPALA)
    d = meledak(T, KL + .003, .005) * (1 - ease(KP_ + .10, KP_ + .35, T))
    seting(m, T, .80 * ease(HT - .02, HT + .04, T) * (1 - ease(PT[2], PT[2] + .4, T)), .16 * exp(-abs(T - KL) / .03), tuple(ZE + V(0, 2, 0)))
    gunung(m, T, P.buka_gunung(60, 0))
    # Zems: dari sikap sesudah melesat ke pedang tegak di depan badan
    t0 = C(T_KEPUNG)
    e = ease(t0 + .10, t0 + .55, T)
    cb = CELAH * (ease(KL - .012, KL + .012, T) - ease(KP_ - .02, KP_ + .10, T))
    zems(m, T, ZE, pi + .10 * e, ka=tuple(lerp(V(-.72, 1.55, .45), V(-.20, 1.98, 1.02), e)), bawa=True, arah_alat=tuple(lerp(V(-.55, -.80, .25), V(.12, -1, .10), e)), cabut=cb, daya=d, angin=min(1, d),
         turn=.55 * denyut(t0, t0 + 1.0, T) * sin(5.0 * (T - t0)), rasa=dict(mata=.70, marah=.25 + .3 * min(1, d), lirik=(.7 * sin(5.5 * (T - t0)) * (1 - e) if T > t0 else 0, 0)))
    for j, a in KEP:
        tp = PT[j % 3] + .03 * (j % 4)
        p, yaw, ubah, h, rg = _pose_kep(j, min(T, KL + .03 + .02 * (j % 3)), C)
        kaget = ease(tp + .02, tp + .14, T)
        kabur = tp + .62 + .07 * (j % 5)
        u2 = ubah
        if T >= tp:
            def u2(v, rig, f=ubah):
                v, rig = f(v, rig)
                rig["sisa"] = True
                c, D, w = rig["alat"]
                rig["alat"] = (lerp(np.asarray(c), V(.30, 1.0, .62), kaget), unit(lerp(np.asarray(D), V(-.1, .9, .5), kaget)), max(w, kaget))
                rig["D"] = rig["D"] @ tilt(-.22 * kaget)
                rig["H"] = rig["H"] @ tilt(.30 * kaget)
                return v, rig
        o = p - _sudut(a) * 0
        if T > kabur:                                                          # lari terbirit-birit
            x = T - kabur
            o = p + _sudut(a) * (.5 * 9.0 * min(x, .5) ** 2 / .5 + 9.0 * max(0, x - .5))
            o[0] = np.clip(o[0], -6.2, 6.2)
            w = ease(kabur, kabur + .22, T)
            Pj.satu(m, "", 0, o, rot(yaw + pi * w), 1.10, rg, "takut", None, bertopi=j % 3 != 0, h=Pj.aksi(T, (0, "Sword_Idle", .2, 1), (kabur, "Sprint_Loop", .1 * j, 1.25)))
        else:
            Pj.satu(m, "", 0, o, rot(yaw), 1.10, rg, "galak" if T < tp + .05 else "takut", ubah=u2, h=h)
        if T >= tp and not HL.merekam():
            w_, tg, D = _senjata_akhir(j, tp)
            Pj.pretel(m, T - tp, tg, D, Pj.ALAT[rg], j)
    # Krall ikut menghantam
    na = ease(C(f(18.6)), C(f(19.4)), T)
    hj = ease(HT - .22, HT + .02, T)
    kg = ease(PT[0] + .05, PT[0] + .25, T)
    y0 = 0.0
    kanan = lerp(lerp(V(*TEGAK["kanan"]), V(*ANGKAT[0]), na), V(*ANGKAT[2]), hj)
    D = lerp(lerp(V(*TEGAK["D"]), V(*ANGKAT[1]), na), V(*ANGKAT[3]), hj)
    if na * (1 - hj) > .02 and na < 1:                                         # godam diayun lewat samping, tidak menembus badan
        D = D + V(-1.6 * sin(pi * na), 0, .3 * sin(pi * na))
    raksasa(m, T, KZ, ke(KZ, ZE), D=unit(D), kanan=kanan, dua=float(ease(.35, .8, na)), lean=-.16 * na * (1 - hj) + .26 * hj - .10 * kg, bob=-.35 * hj + .15 * na * (1 - hj), marah=.95 - 1.2 * kg, sedih=kg, mata=1 + .35 * kg, buka=.55 * na * (1 - kg) + .45 * kg,
            tunduk=.20 * hj, lirik=(0, -.3 * kg), iris=_iris(T, PT, KP_) if T > PT[1] else None)
    cadangan(m, T, 1.0 * (T > PT[2]))
    for p, k, s in _antre():
        pass
    debu(m, ZE, T - KL, 5.0, 16, .9, .4)
    debu(m, KZ + V(-1.0, 0, 6.5), T - KP_, 3.2, 14, .9, .6)


@lru_cache(None)
def _senjata_akhir(j, tp):
    """Letak genggaman dan arah senjata tepat saat terpotong."""
    C = lambda t: waktu("kepung", t)
    p, yaw, ubah, h, rg = _pose_kep(j, C(T_KLIK2) + .03 + .02 * (j % 3), C)
    b = HL.Bisu()
    b.eye = V(0, 99, 0)
    w, tg, D = Pj.satu(b, "", 0, p, rot(yaw), 1.10, rg, ubah=ubah, h=h)
    return w, tg[1], D


def _iris(T, PT, KP_):
    """Godam Krall terpotong enam: potongan gagang tertinggal di tangan, sisanya jatuh satu per satu; kepalanya paling akhir."""
    g = 20.0 / 1.1

    def f_(j, c):
        if j <= 1:
            return V(0, 0, 0), eye3
        mulai_ = (0, 0, PT[1], PT[1] + .05, PT[1] + .09, PT[1] + .13)[j]
        lantai = (0, 0, .25, 1.0, 1.0, .7)[j]
        t = max(0.0, T - mulai_)
        tl = np.sqrt(2 * max(.01, c[1] - lantai) / g)
        if j == 3 or j == 4:                                                   # dua potong kepala batu mendarat tepat di ketuk terakhir
            t = max(0.0, T - (KP_ - tl - .04 * (j - 3)))
        w = min(t, tl)
        e = t - tl
        y = -.5 * g * w * w + (.30 * abs(sin(pi * min(1, e / .22))) * (e < .22) if e > 0 else 0)
        s = (0, 0, 1.5, -2.7, 2.6, -2.5)[j]                                    # belahannya membuka ke kiri dan kanan Zems, tidak jatuh di atasnya
        u = min(1, t / tl)
        x_, z_ = -.95 - .02 * PUSAT_IRIS[j], 4.3 + PUSAT_IRIS[j]               # mendarat di petak kosong di depan Krall, bukan di atas prajurit
        return V(s * u + (x_ - c[0]) * u, y, (0, 0, -.6, -.5, .2, 1.3)[j] * u + (z_ - c[2]) * u), roll(-.30 * np.sign(s) * u) @ tilt(.20 * u)
    return f_


@di_efek
def e_kepung(T, eye):
    C = lambda t: waktu("kepung", t)
    KL, PT, KP_ = C(T_KLIK2), [C(t) for t in T_PRETEL], C(T_KEPALA)
    c = ZE + V(0, 1.8, 0)
    d = X.pukulan(ZE + V(.15, 2.0, -1.0), T - KL, .7, X.ES_, None, 16, benih=2, kilat=.5) + X.dinding_kejut(ZE, T - KL - .01, X.ES_, 8.0, 3.0, .5) + X.cincin_suar(c, T - KL - .01, 6.5, X.ES_, .5, .035, V(0, 1, 0))
    d += X.tanah_retak(ZE, T - KL - .01, X.ES_, 4.4, 1.8)
    for j, a in KEP:
        tp = PT[j % 3] + .03 * (j % 4)
        if -.01 < T - tp < 1:
            _, g_, D = _senjata_akhir(j, tp)
            d += X.pukulan(g_ + 1.0 * D, T - tp, .40, X.ES_, 0, 8, benih=j, kilat=.6)
    return d


kepung2 = kepung3 = kepung4 = kepung5 = kepung6 = kepung


# ############################################################ cerita sebelum gunung
def meja_(m, T, isi=1, piring=True, geser=(0, 0, 0)):
    """Meja tinggi Zems dengan piring dan dumpling di atasnya."""
    o = MJ + np.asarray(geser, float)
    P.meja(m, o)
    if piring:
        c = o + V(-.18, 1.64, .20)
        P.piring_(m, c, .34)
        for j in range(isi):
            dumpling(m, c + V(.13 * cos(2.2 * j), .13, .13 * sin(2.2 * j)), rot(j), .15)


T_LK = (4.52, 5.535, 6.55)


def krall_jalan(m, T, z1=KR[2], langkah=4.3, **a):
    """Krall melangkah berat; tumitnya mendarat tepat di T_LK."""
    f_ = kw(T, (3.0, -1.0), (T_LK[0], 0.0), (T_LK[1], 1.0), (T_LK[2], 2.0), (7.05, 2.5), (9, 2.5)) if T < 7.05 else 2.5
    j = np.floor(f_)
    u = f_ - j
    e = u * u * (3 - 2 * u)
    z = lambda i: z1 - langkah * (2.5 - i)                                     # telapak ke-i mendarat di sini
    kini = float(j)
    zb = min(z1, z1 - langkah * (2.5 - f_) + .0)
    kaki = [None, None]
    for sisi_ in (0, 1):                                                       # langkah genap kaki kiri, ganjil kaki kanan
        genap = int(kini) % 2 == sisi_
        diam_, ayun_ = kini, kini - 1
        if genap:                                                              # kaki yang sedang menumpu
            zz, yy = min(z(diam_), z1), 0.0
        else:
            tj = min(z(ayun_ + 2), z1)
            zz, yy = lerp(z(ayun_), tj, e), 1.25 * sin(pi * min(1, u)) if tj > z(ayun_) + .01 else 0.0
        kaki[1 - sisi_] = ((.95 if sisi_ == 0 else -.95), max(0, yy) / 1.1, (zz - zb) / 1.1 + .1)
    injak = sum(exp(-max(0, T - t) / .09) * (T >= t) for t in T_LK)
    return raksasa(m, T, V(KR[0], 0, zb), 0.0, kaki=kaki, bob=-.22 * injak - .10, bank=.05 * sin(pi * f_), **a)


def injak_(m, T, k=1.0):
    for j, t in enumerate(T_LK):
        z = KR[2] - 4.3 * (2.5 - j)
        debu(m, V(1.05 if j % 2 == 0 else -1.05, .1, min(z, KR[2]) + .6), T - t, 2.6 * k, 12, .9, .55)


def kota_tenang(m, T, id="t", takut=0.0, lihat=None):
    for n, o, y in (("bibi", V(3.7, 0, -4.7), 0.2), ("roti", V(-4.7, 0, -4.4), 1.2), ("bunga", V(-4.4, 0, -1.6), 1.7), ("bocah", V(-3.5, 0, -2.9), 1.6), ("nelayan", V(5.4, 0, .8), -1.8)):
        q = (sum(map(ord, n)) % 7) / 7
        if lihat is not None:
            y = lerp(y, y + (ke(o, lihat) - y + pi) % (2 * pi) - pi, ease(4.6 + .3 * q, 5.0 + .3 * q, T))
        g_ = .03 * sin(23 * T + 6 * q) * takut
        tampil(m, T, n, o, y, id=id + n, ka=(-.36, 2.05 + g_, .62) if takut > .5 else None, ki=(.36, 2.05 - g_, .62) if takut > .5 else None, jari=("batu", "batu") if takut > .5 else None, lean=.05 * takut,
               rasa=dict(senyum=.4 - 1.0 * takut, mata=1 + .35 * takut, sedih=.9 * takut, buka=.25 * takut))


def tiba(m, T):
    """Kalimat One giant tried.: gunungnya masih utuh, langkah berat memasuki kota."""
    seting(m, T)
    gunung(m, T)
    meja_(m, T, 3)
    zems(m, T, Z0, pi, ka=(-.36, 2.0, .85), pegang=(dict(jenis="sumpit", D=(.60, .15, .75), buka=1.0, warna=((CAT, MERAH),) * 2), None))
    g_ = .06 * sum(exp(-max(0, T - t) / .08) * (T >= t) for t in T_LK)
    krall_jalan(m, T, marah=.9)
    injak_(m, T)
    kota_tenang(m, T, "t1", ease(5.5, 5.8, T), KR)


tiba2 = tiba


def _sombong(T):
    """Kedudukan godam Krall saat memperkenalkan diri: diangkat dengan satu tangan lalu dihentakkan ke tanah."""
    a = ease(6.85, 7.35, T) * (1 - ease(8.42, 8.66, T))
    return a


def kenal(m, T):
    """Kalimat I am Krall! Who is the strongest here? lalu semua menunjuk."""
    seting(m, T)
    gunung(m, T)
    meja_(m, T, 2 if T < 12 else 1 if T < 14.42 else 0)
    v = max(bicara(T, *U["i am krall"][:2]), bicara(T, *U["who is the strongest here"][:2]), bicara(T, *U["him"][:2]), bicara(T, *U["he is eating a dumpling"][:2]))
    a = _sombong(T)
    dada = ease(7.0, 7.3, T) * (1 - ease(8.5, 8.8, T))
    tj = ease(9.0, 9.4, T) * (1 - ease(11.0, 11.4, T))
    pk = denyut(7.42, 7.62, T) + denyut(7.68, 7.88, T)                         # menepuk dada dua kali
    heran = ease(12.0, 12.25, T)
    bungkuk = ease(12.9, 13.5, T)
    raksasa(m, T, KR, 0.0, kanan=lerp(V(*TEGAK["kanan"]), V(-3.1, 7.6, 1.4), a), D=unit(lerp(V(*TEGAK["D"]), V(-.25, 1, .10), a) + V(-1.4 * sin(pi * a), 0, .5 * sin(pi * a))), kiri=lerp(lerp(V(2.7, 3.4, 1.4), V(.75, 6.4, 2.45 + .7 * pk), dada), V(3.2, 5.0, 3.6), tj),
            jari_ki="kertas" if .5 < tj else "batu", lean=-.10 * a + .06 * tj + .20 * bungkuk, toleh=.55 * sin(2.6 * (T - 9.2)) * tj, tunduk=.12 * heran + .16 * bungkuk, miring=.18 * heran * (1 - bungkuk), marah=.8 - .9 * heran, senyum=.35 * a, mata=1.0 + .12 * heran, buka=v,
            lirik=(0, -.5 * heran), bob=.12 * a - .30 * denyut(8.60, 8.95, T))
    debu(m, KR + V(-3.6, 0, 1.6), T - 8.66, 2.4, 12, .8, .5)
    # Zems tetap makan
    zems_makan(m, T)
    # warga
    tn = ease(T_TUNJUK - .07, T_TUNJUK + .06, T) + .10 * exp(-max(0, T - T_TUNJUK - .06) / .07) * sin(26 * (T - T_TUNJUK)) * (T > T_TUNJUK)
    for n, o, d in WARGA_T:
        if getattr(m, "shot", "") == "kenal7" and n == "roti":                 # berdiri tepat di tempat kamera
            continue
        if getattr(m, "shot", "") == "kenal8" and n in ("roti", "bunga"):                                 # tepat di belakang gagang pedang Zems, hanya terlihat sepotong
            continue
        q = (sum(map(ord, n)) % 7) / 7
        y0, y1 = ke(o, KR), ke(o, Z0) - .42 * d                                # badan agak menyamping, lengannya lurus ke Zems
        y = lerp(y0, y0 + (y1 - y0 + pi) % (2 * pi) - pi, ease(T_TUNJUK - .12, T_TUNJUK + .05, T))
        s = SKALA_W[n]
        bahu = o + rot(y) @ (s * V(.33 * d, 2.18, 0))
        arah = unit(Z0 + V(0, 2.1 if n == "bocah" else 2.7, 0) - bahu)
        lurus = rot(y).T @ (bahu + s * 1.22 * arah - o) / s                    # lengan penuh, jari ke arah Zems
        g_ = .03 * sin(23 * T + 6 * q) * (1 - tn)
        gemas = lerp(V(.34 * d, 2.05 + g_, .62), lurus, tn)
        lain = V(-.36 * d, 2.05 - g_, .62) if tn < .5 else lerp(V(-.36 * d, 2.05, .62), V(-.50 * d, 1.42, .16), min(1, tn))
        ka, ki = (gemas, lain) if d < 0 else (lain, gemas)
        A_ = rot(y).T @ arah
        jr = "tunjuk" if tn > .3 else "batu"
        tampil(m, T, n, o, y, id="k" + n, ka=tuple(ka), ki=tuple(ki), jari=(jr, "batu") if d < 0 else ("batu", jr), arah=((A_ if tn > .3 else None), None) if d < 0 else (None, (A_ if tn > .3 else None)), telapak=((V(0, -1, 0) if tn > .3 else None), None) if d < 0 else (None, (V(0, -1, 0) if tn > .3 else None)),
               lean=.05, turn=.25 * d * min(1, tn), rasa=dict(senyum=-.5 + .3 * tn, mata=1.3, sedih=.8 - .5 * tn, buka=.25 + .45 * denyut(T_TUNJUK - .05, T_TUNJUK + .5, T)))


from tetap import SKALA as SKALA_W  # noqa: E402

WARGA_T = (("bibi", V(1.75, 0, -.35), -1), ("roti", V(-1.35, 0, 1.95), 1), ("bunga", V(.75, 0, 3.2), 1), ("bocah", V(-2.25, 0, -.1), 1), ("nelayan", V(2.9, 0, 1.2), -1))
MULUT_Z = V(0, 2.62, .56)


def zems_makan(m, T, id="zems"):
    """Zems makan dengan sumpit, tidak peduli: mengunyah, mengambil, menyuap."""
    # satu suapan di 12,68; dumpling terakhir diangkat di 14,75
    suap = ease(12.0, 12.45, T) * (1 - ease(12.75, 13.15, T))
    akhir_u = ease(14.35, 14.85, T)
    piring_ = V(-.18, 1.95, 1.00)
    dekat = V(-.66, 1.99, 1.04)
    tahan = V(-.66, 2.02, .98)
    k_ = lerp(lerp(lerp(piring_, dekat, suap), piring_ + V(0, .02 * sin(6 * T), 0), 0), tahan, akhir_u)
    D = unit(lerp(lerp(V(.10, -.62, .55), V(.74, .65, -.12), suap), V(.50, .30, .50), akhir_u))
    ada = (11.95 < T < 12.62) or T > 14.42
    kunyah = .5 + .5 * sin(2 * pi * 3.4 * (T - 12.68))
    mk = ease(12.70, 12.85, T) * (1 - ease(14.2, 14.5, T))
    v = bicara(T, *U["my last one"][:2])
    mulut = max(v, ease(12.25, 12.42, T) * (1 - ease(12.60, 12.70, T)), .28 * kunyah * mk)
    k, H, g_ = zems(m, T, Z0, pi, ka=tuple(k_), nod=.16 * (1 - suap) * (1 - akhir_u) + .03 * kunyah * mk, turn=-.0, rasa=dict(buka=mulut, senyum=.10 * mk, lirik=(0, -.4 * (1 - akhir_u)), mata=.74 - .12 * mk),
                    pegang=(dict(jenis="sumpit", D=D, buka=1.0 if ada else .55, warna=((CAT, MERAH),) * 2), None), id=id)
    if ada and "sumpit" in LETAK:
        dumpling(m, LETAK["sumpit"], rot(.4), .15 if T < 13 else .19)


kenal2 = kenal3 = kenal4 = kenal5 = kenal6 = kenal7 = kenal8 = kenal


# ---------------------------------------------------------------- dumpling terakhir
TD0 = 16.16                                                                    # dumpling lepas dari sumpit
JT = V(.75, .17, -.55)                                                         # tempatnya mendarat


def hantam(m, T):
    """Tinju Krall menghancurkan meja; dumpling terakhir jatuh berputar pelan sekali."""
    seting(m, T)
    gunung(m, T)
    pk = T_PUKUL
    u = ease(15.55, 15.92, T)
    h = ease(pk - .13, pk + .01, T)
    b = ease(pk + .24, pk + .56, T)
    kiri = lerp(lerp(V(2.7, 3.4, 1.4), V(2.3, 9.8, 3.0), u), V(.35, 1.45, 8.6), h)
    cd = ease(19.05, 19.35, T)
    v = bicara(T, *U["from that"][:2])
    raksasa(m, T, KR + V(0, 0, 4.9) * ease(14.9, 15.6, T), 0.0, kiri=lerp(kiri, V(2.7, 3.2, 2.6), b), lean=-.12 * u * (1 - h) + .62 * h - .20 * b, bob=-.9 * h + .25 * b, tunduk=-.30 * h + .10 * b, marah=.9 - .5 * cd, senyum=.55 * h * (1 - cd) + .5 * cd, buka=max(v, .5 * u * (1 - h)), miring=.16 * cd, mata=1 - .15 * cd, lirik=(0, -.3), toleh=.0)
    if T < pk:
        meja_(m, T, 0)
    else:
        t = T - pk
        lb = .16 if t < .06 else .16
        for j in range(18):                                                    # papan meja pecah: sebentar cepat, lalu ikut melambat, lalu tuntas
            q = np.random.default_rng(80 + j).random(6)
            x = waktu("pecah", T) - pk
            a = 2 * pi * q[0]
            vv = V(3.4 * sin(a) * (.4 + q[1]), 3.4 + 3.6 * q[2], 3.0 * cos(a) * (.4 + q[1]))
            p0 = MJ + V(.5 * sin(a) * q[1], 1.2, .5 * cos(a) * q[1])
            tl = (vv[1] + np.sqrt(vv[1] ** 2 + 2 * 13 * 1.1)) / 13
            w = min(x, tl)
            p = p0 + vv * w - V(0, 6.5 * w * w, 0)
            if np.linalg.norm(p - np.asarray(getattr(m, "eye", (0, 99, 0)), float)) < 2.3:      # tidak menutup lensa
                continue
            kotak(m, p, V(.18 + .5 * q[3], .10, .14 + .16 * q[4]), CAT, KUL if j % 3 else 64, rot(7 * q[5] + 5 * w) @ tilt((6 * w * (q[1] - .3)) * (1 - w / tl) ** .5), .016)
    # Zems: tersentak sedikit pun tidak; sumpitnya saja yang kosong
    x = ease(pk, pk + .12, T)
    lihat = ease(pk + .5, pk + 1.0, T) * (1 - ease(18.05, 18.25, T))
    turun = ease(18.6, 19.0, T)
    v = max(bicara(T, *U["you should run"][:2]), 0)
    gelap = ease(17.95, 18.15, T)
    sp = V(-.66, 2.02, .98) + V(0, -.10 * x, 0) - V(0, .35, .1) * ease(17.2, 17.9, T)
    k, H, g_ = zems(m, T, Z0 + V(0, 0, .25) * x, pi, id="zd", ka=tuple(sp) if T < 18.62 else None, nod=.34 * lihat - .02 * gelap, turn=-.35 * lihat, lean=-.05 * denyut(pk, pk + .3, T), rasa=dict(buka=v, lirik=(-.5 * lihat, -.75 * lihat), mata=.78 + .25 * x * (1 - gelap) - .18 * gelap, marah=.25 + .45 * gelap, sedih=.55 * lihat, alis=-.35 + .5 * lihat),
                    pegang=(dict(jenis="sumpit", D=unit(V(.50, .30 - .35 * x, .50)), buka=1.0, warna=((CAT, MERAH),) * 2), None) if T < 18.62 else (None, None))
    if T < TD0 and "sumpit" in LETAK:
        dumpling(m, LETAK["sumpit"], rot(.4), .19)
        hantam.lepas = np.array(LETAK["sumpit"])
    elif T >= TD0:
        a = V(-.02, 2.42, -1.55)
        t = (T - TD0) / (T_PLOP - TD0)
        if t < 1:                                                              # naik sedikit, lalu turun; waktunya melambat
            y = a[1] + 1.35 * t * 4 * (.42 * t) * 0 + (a[1] - JT[1]) * 0
            tt = t
            p = lerp(a, JT, tt)
            p[1] = a[1] + 2.6 * tt - (a[1] + 2.6 - JT[1]) * tt * tt
            gepeng = 1.0
            dumpling(m, p, rot(2.2 * tt) @ tilt(5.4 * tt) @ roll(1.3 * tt), .19)
        else:
            e = T - T_PLOP
            g1 = 1 - .38 * exp(-e / .09) * cos(24 * e)
            taruh_gepeng(m, JT + V(0, -.19 * .52 * (1 - g1), 0), g1)
            debu(m, JT, e, .55, 7, .5, .4)
    for n, o, d in WARGA_T:
        if getattr(m, "shot", "") == "hantam2" and n == "bibi":                # berdiri tepat di tempat kamera
            continue
        q = (sum(map(ord, n)) % 7) / 7
        kg = ease(pk, pk + .15, T)
        tampil(m, T, n, o + V(.9 * d * kg, 0, .5 * kg), ke(o, MJ), id="h" + n, ka=lerp(V(-.50, 1.42, .16), V(-.55, 2.35, .55), kg), ki=lerp(V(.50, 1.42, .16), V(.55, 2.35, .55), kg), jari=("kertas", "kertas"), lean=-.10 * kg, rasa=dict(mata=1.35, buka=.6 * kg, sedih=.8, senyum=-.4))
    debu(m, MJ, T - pk, 2.6, 14, 1.0, .5)


def taruh_gepeng(m, c, g1):
    """Dumpling yang memipih sebentar saat jatuh."""
    s_ = Mesh()
    dumpling(s_, V(0, 0, 0), rot(1.2), .19)
    for v, i in zip(s_.v, s_.i):
        q = np.array(v, "f4")
        q[:, :3] = q[:, :3] * V(1 / g1 ** .5, g1, 1 / g1 ** .5) + c
        m.v.append(q)
        m.i.append(i + m.count)
    m.count += s_.count


LAMBAT["pecah"] = [(16.0, 1), (16.14, 1), (16.30, .10), (17.75, .10), (17.95, 1), (23, 1)]
hantam2 = hantam3 = hantam4 = hantam


def inci(m, T):
    """Kalimat Just one inch.: tangan kanannya keluar dari saku dan naik ke gagang."""
    seting(m, T)
    gunung(m, T)
    pecahan_meja(m, T)
    dumpling(m, JT + V(0, -.0, 0), rot(1.2), .19)
    v = bicara(T, *U["just one inch"][:2])
    r = ease(20.85, 21.75, T)
    zems(m, T, Z0 + V(0, 0, .25) * (1 - ease(20.3, 21.0, T)), pi, id="zi", ka="gagang" if r > 0 else None, raih=r, nod=.05 * v - .04, lean=.04 * r, rasa=dict(buka=v, mata=.66, marah=.35, senyum=.05))
    raksasa(m, T, KR + V(0, 0, 4.9) * (1 - ease(20.4, 21.6, T)), 0.0, kiri=lerp(V(2.7, 3.2, 2.6), V(2.7, 3.4, 1.4), ease(20.4, 21.4, T)), lean=.42 * (1 - ease(20.4, 21.4, T)), bob=-.65 * (1 - ease(20.4, 21.4, T)), marah=.4, senyum=.5, miring=.12, lirik=(0, -.4))
    penonton(m, T, .35, Z0, "wi")


# ############################################################ sesudah pertarungan
def apa(m, T):
    """Kalimat What are you? Hungry. lalu ia berjalan pergi melewati tumpukan senjata."""
    seting(m, T)
    gunung(m, T, P.buka_gunung(60, 0))
    v = bicara(T, *U["what are you"][:2])
    tumpukan(m)
    q = V(-1.2, 0, -26.0)
    gemetar = .035 * sin(41 * T)
    raksasa(m, T, q + V(gemetar, 0, 0), ke(q, ZE), D=None, kanan=(-2.0, 2.2, 3.4), kiri=(2.0, 2.3, 3.4), jari_ka="kertas", jari_ki="kertas", kaki=[(-1.0, 0, -1.8), (1.0, 0, -1.8)], bob=-2.35, lean=.30, tunduk=-.30, buka=.8 * v + .12, sedih=1.0, marah=0, mata=1.32, keringat=1.0, R_ka=rot(ke(q, ZE)) @ hadap((0, -.5, 1), (0, -1, -.5)), R_ki=rot(ke(q, ZE)) @ hadap((0, -.5, 1), (0, -1, -.5)))
    z = bicara(T, *U["hungry"][:2])
    jl = max(0.0, T - 50.15)
    pasang_ = ease(48.6, 49.1, T)                                              # pedang kembali ke punggung
    if jl <= 0:
        if pasang_ < 1:
            K_ = [(0, V(-.20, 1.98, 1.02), V(.12, -1, .10)), (.35, V(-1.0, 2.6, .6), V(-.5, .3, .8)), (.62, V(-1.0, 3.55, -.1), V(.55, -.6, .3)), (1.0, PUNG, DPUNG)]
            zems(m, T, ZE, pi + .10, id="za", ka=tuple(kunci_(pasang_, K_, 1)), bawa=True, arah_alat=tuple(kunci_(pasang_, K_, 2)))
        else:
            lp = ease(49.12, 49.5, T)
            zems(m, T, ZE, pi + .10 + 0 * T, id="za", ka="gagang" if lp < 1 else None, raih=1 - lp, nod=.06 * z, rasa=dict(buka=z, mata=.70, alis=-.2, sedih=.35 * z))
    else:
        from tetap import jalan
        KINI_jalan(m, T, jl)
    cadangan(m, T, 1.0)
    t = T - (T_TING - .42)                                                     # sepotong bilah terakhir jatuh dan berdenting
    if t > 0:
        a = ZE + V(1.3, 0, -1.6)
        y = 1.8 - 10 * t * t if t < .42 else max(0, .25 * sin(pi * min(1, (t - .42) / .20))) * (t < .62)
        b, _ = Pj.alat_iris("golok")[-1]
        Pj.taruh_(m, b, a + V(0, .06 + max(0, y), 0), rot(2 + 5 * min(t, .62)) @ tilt(pi / 2 + 7 * max(0, .42 - t)), 1.1)


def KINI_jalan(m, T, t):
    """Zems berjalan santai kembali ke warung, kedua tangan di saku."""
    f_ = 2.15 * t
    from tetap import jalan
    jalan(m, T, "zems", ZE + V(.6, 0, 1.0), .06, f_, id="zj", rasa=dict(BIASA))


@lru_cache(None)
def _tumpukan():
    g_ = Mesh()
    g_.eye = V(0, 3, 0)
    for j, (n, a) in enumerate(((i, a) for i in range(40) for a in (0,))):
        q = np.random.default_rng(500 + j).random(6)
        jn = ("tombak", "golok", "gada")[j % 3]
        b, _ = Pj.alat_iris(jn)[int(q[0] * len(Pj.alat_iris(jn)))]
        r, th = 1.4 + 2.6 * q[1], 2 * pi * q[2]
        d = unit(V(sin(6 * q[3]), .10 * (q[5] - .5), cos(6 * q[3])))
        Pj.taruh_(g_, b, ZE + V(r * sin(th), .10 + .10 * q[4], r * cos(th)), Pj.sumbu(d), 1.1)
    for j in range(7):
        q = np.random.default_rng(700 + j).random(3)
        a = 2 * pi * j / 7 + .3
        Pj.topi(g_, ZE + V((3.6 + q[0]) * sin(a), .10, (3.6 + q[0]) * cos(a)), rot(5 * q[1]) @ tilt(pi * (j % 2) + .15), 1.1)
    return g_


def tumpukan(m):
    """Potongan senjata yang berserakan, godam, dan topi yang tertinggal."""
    tempel(m, _tumpukan(), V(0, 0, 0))


apa2 = apa3 = apa4 = apa


# ---------------------------------------------------------------- Krall penjual dumpling
KS = V(4.6, 0, -8.4)                                                           # di belakang warung


def jual(m, T):
    """Krall sells dumplings now. Extra sauce? Nice."""
    seting(m, T)
    gunung(m, T, P.buka_gunung(60, 0))
    v = bicara(T, *U["extra sauce"][:2])
    z = bicara(T, *U["nice"][:2])
    tg = ease(54.30, 54.62, T)
    yaw = ke(KS, Z0) + .05
    kn = lerp(V(-1.7, 5.4, 3.7), V(-1.45, 6.1, 3.9), tg)
    Db = unit(lerp(V(.25, 1, .10), V(-.10, .62, .75), tg))
    h = raksasa(m, T, KS, yaw, D=None, gaya="jual", kanan=tuple(kn), kiri=(1.7, 5.0, 3.9), benda=dict(kanan=dict(jenis="gagang", D=Db, r=.40), kiri=dict(jenis="sangga")), lean=.10 + .14 * tg, tunduk=.14 + .06 * tg, miring=.10 * sin(2.2 * T), marah=0, sedih=.55, senyum=.9, buka=max(v, .18), mata=1.12, keringat=1.0, lirik=(-.3, -.45), bob=.05 * sin(5 * T))
    if h:
        botol(m, h["kanan"], rot(yaw) @ Db, .46)
        c = h["kiri"]
        P.piring_(m, c + V(0, .05, 0), 1.5)
        for a in (0, 2.1, 4.2):
            dumpling(m, c + V(.55 * sin(a), .55, .55 * cos(a)), eye3, .5)
    meja_(m, T, 3)
    zems_jual(m, T, z)
    warga_lega(m, T)


def zems_jual(m, T, z):
    mk = ease(55.0, 55.12, T)
    suap = ease(54.75, 55.0, T) * (1 - ease(55.12, 55.4, T))
    ada = 54.4 < T < 55.05
    zems(m, T, Z0, pi - .55, id="zs", ka=tuple(lerp(V(-.30, 1.98, 1.0), V(-.66, 1.99, 1.04), suap)), nod=.05 + .07 * denyut(55.95, 56.35, T), turn=-.25 * ease(55.7, 55.95, T), rasa=dict(buka=max(z, ease(54.8, 54.95, T) * (1 - ease(55.0, 55.1, T)), .25 * (.5 + .5 * sin(21 * T)) * mk * (1 - ease(55.7, 55.85, T))), senyum=.25 * mk, mata=.72),
         pegang=(dict(jenis="sumpit", D=unit(lerp(V(.35, -.10, .8), V(.74, .65, -.12), suap)), buka=1.0 if ada else .6, warna=((CAT, MERAH),) * 2), None))
    if ada and "sumpit" in LETAK:
        dumpling(m, LETAK["sumpit"], rot(.4), .15)


def warga_lega(m, T, id="wl", lihat=None):
    for n, o, y in (("roti", V(-4.7, 0, -4.4), 1.2), ("bunga", V(-4.4, 0, -1.6), 1.7), ("nelayan", V(5.6, 0, 2.2), -2.0)):
        tampil(m, T, n, o, y, id=id + n, rasa=dict(senyum=.6))


jual2 = jual3 = jual4 = jual


# ############################################################ pembuka dan penutup: satu adegan yang disambung di detik 0
def _daya_awal(t):
    """t = detik terhadap sambungan (negatif = akhir video)."""
    return ease(-.20, -.02, t) * (1 + .16 * exp(-max(0, t) / .11) * sin(2 * pi * max(0, t) / .30)) * (1 - ease(2.62, 2.95, t))


def awal(m, T):
    """Raksasa baru datang (hanya bayangannya). Tangan Zems naik ke gagang; tepat di sambungan pedangnya keluar satu inci."""
    t = T
    d = _daya_awal(t)
    cb = CELAH * (ease(-.06, .0, t) - ease(2.50, 2.60, t))
    seting(m, t, .62 * ease(-.22, 0, t) * (1 - ease(1.3, 2.6, t)), .10 * exp(-abs(t) / .05), (0, 2, .4))
    gunung(m, t, P.buka_gunung(60, 0))
    r = ease(-.95, -.30, t) - ease(2.75, 3.25, t)
    kunyah = (1 - ease(-1.35, -1.2, t))
    taruh = ease(-1.55, -1.25, t)
    zems(m, t, Z0, -.12, id="awal", ka="gagang" if r > 0 else None, raih=min(1, max(0, r)), cabut=cb, daya=d, angin=min(1, max(0, d)), nod=-.05 * ease(-1.9, -1.4, t) * (1 - ease(3.0, 3.4, t)), lean=-.03 * d, rasa=dict(marah=.25 + .30 * min(1, d), lirik=(0, .35 * ease(-2.0, -1.6, t) * (1 - ease(1.6, 2.2, t))), buka=.22 * (.5 + .5 * sin(21 * t)) * kunyah, mata=.74))
    meja_(m, t, 3)
    # Krall si penjual bersembunyi di belakang warungnya
    sb = ease(-1.75, -1.35, t) * (1 - ease(3.1, 3.6, t))
    raksasa(m, t, KS, ke(KS, Z0), D=None, gaya="jual", kanan=lerp(V(-1.7, 4.9, 3.4), V(-1.2, 5.0, 2.4), sb), kiri=lerp(V(1.7, 4.7, 3.4), V(1.2, 5.0, 2.4), sb), jari_ka="kertas", jari_ki="kertas", bob=-2.3 * sb + .05 * sin(31 * t) * sb, lean=.30 * sb, tunduk=.05, marah=0, sedih=1.0, mata=1.0 + .32 * sb, buka=.15 + .2 * sb, keringat=1.0, senyum=.4 * (1 - sb))
    for n, o, y in (("roti", V(-4.7, 0, -4.4), .9), ("bunga", V(-4.4, 0, -1.6), .8), ("nelayan", V(5.6, 0, 2.2), -.6)):
        k = ease(-1.9, -1.6, t) * (1 - ease(2.4, 3.0, t))
        tampil(m, t, n, o, y, id="aw" + n, ka=lerp(V(-.50, 1.42, .16), V(-.36, 2.15 + .03 * sin(23 * t), .62), k), ki=lerp(V(.50, 1.42, .16), V(.36, 2.15 - .03 * sin(23 * t), .62), k), jari=("batu", "batu"), rasa=dict(senyum=.4 - .9 * k, mata=1 + .3 * k, sedih=.8 * k, buka=.3 * k))
    # raksasa baru: berdiri di belakang kamera, hanya bayangannya yang terlihat
    msk = ease(-2.25, -1.95, t)
    kbr = ease(1.05, 1.35, t)
    p = V(-3.95, -.84, 9.6) + V(-3.0, 0, 9.0) * (1 - msk) + V(-7, 0, 16) * max(0.0, t - 1.05) * kbr
    if t < 3.6:
        raksasa(m, t, p, pi - .1 + 2.6 * kbr, D=None, kanan=(-2.9, 2.9, .9), kiri=(2.9, 2.9, .9), id="baru", marah=1)
    if t > 0:
        debu(m, Z0, t, 4.4, 14, 1.1, .45)


@di_efek
def e_awal(t, eye):
    h = V(-.70, 3.0, -.30)
    h = h + .75 * unit(h - np.asarray(eye, float))
    return X.dinding_kejut(V(0, 0, 0), t + .004, X.ES_, 8.0, 2.4, .55) + X.tanah_retak(V(0, 0, 0), t + .004, X.ES_, 4.2, 1.9) + X.pukulan(h, t + .004, .9, X.ES_, 0, 24, benih=1, kilat=.45) + (X.tersedot(h, t, 1.5, X.ES_, 22, 2.0, benih=3, kuat=ease(-.75, -.5, t) * (1 - ease(-.06, 0, t))) if -.75 < t < 0 else [])


awal2 = awal3 = awal


@di_efek
def e_hantam(T, eye):
    return X.pukulan(MJ + V(.3, 1.4, 0), T - T_PUKUL, 2.2, X.EMAS_, 0, 30, benih=2, kilat=.35)


@di_efek
def e_kenal(T, eye):
    return X.dinding_kejut(KR + V(-3.4, 0, 1.8), T - 8.66, X.EMAS_, 5.0, .9, .4)


SEAM = [(-2.2, (-3.0, 2.6, 7.6), (.6, 2.6, -1.2), 50, -3), (-1.45, (-2.4, 1.9, 7.4), (.55, 3.0, -2), 54, -2), (-.70, (-1.75, 1.45, 7.0), (.5, 3.4, -3), 58, -1), (0, (-1.35, 1.2, 6.55), (.45, 3.7, -4), 60, 0), (.45, (-1.15, 1.10, 6.25), (.45, 3.75, -4), 60, .5), (1.1, (-.95, 1.05, 5.9), (.4, 3.75, -4), 59, 1), (1.75, (-.80, 1.05, 5.6), (.4, 3.75, -4), 58, 1.5), (2.3, (-.7, 1.1, 5.4), (.4, 3.7, -4), 58, 2)]


def seam(nama, geser):
    """Kamera sambungan: kunci yang sama dipakai di awal dan di akhir, jadi letak dan kecepatannya sama di kedua sisi."""
    def dekat(e, q):                                                           # titik fokus di jarak Zems: Zems paling tajam dan bayangan raksasa baru ikut terhitung
        e, q = np.array(e, float), np.array(q, float)
        return tuple(e + unit(q - e) * np.linalg.norm(e - V(0, 2.4, 0)))
    k = [(t + geser, e, dekat(e, q), f_, b) for t, e, q, f_, b in SEAM]
    return Shot(nama, max(0.0, k[0][0] if geser else 0.0), k, light="siang", shadow=((0., 0., -1.), 30), sd=.20)


SHOTS = [
    seam("awal", 0.0),
    bidik("awal2", [(2.2, (-3.6, 3.1, 2.7), (-.35, 2.85, 0), 44, -5), (2.55, (-3.3, 3.2, 2.5), (-.4, 2.9, 0), 42, -3), (3.4, (-3.0, 2.9, 3.0), (0, 2.6, -.6), 45, 0), (4.52, (-2.2, 2.6, 3.8), (.3, 2.6, -1.6), 48, 2)], "siang", (0, 0, 0), 26, .16),
    bidik("tiba", [(4.46, (2.6, .45, -18.4), (.6, 4.6, -30), 62, -6), (4.56, (2.6, .60, -18.2), (.6, 4.8, -30), 62, -4), (5.1, (2.2, .50, -17.2), (.4, 6.5, -30), 63, 0), (5.72, (1.6, .5, -16.0), (.2, 8.0, -28), 63, 3)], "siang", (0, 0, -22), 26, .09),
    bidik("tiba2", [(5.68, (-6.3, 11.5, -31.5), (.6, 4.5, -10), 50, 5), (6.3, (-5.6, 12.5, -30.0), (.6, 4.2, -9), 49, 2), (6.86, (-5.2, 13.0, -29.0), (.5, 4.0, -8), 48, 0)], "siang_", (0, 0, -12), 32, .18),
    bidik("kenal", [(6.82, (-2.3, 2.6, -2.6), (-.5, 6.6, -13), 60, -5), (7.4, (-2.2, 2.7, -2.4), (-.5, 7.4, -13), 60, -2), (8.62, (-1.7, 3.0, -1.7), (-.5, 7.6, -13), 58, 1), (8.74, (-1.7, 2.7, -1.5), (-.5, 7.4, -13), 59, 2), (9.06, (-1.6, 3.0, -1.4), (-.5, 7.5, -13), 58, 2)], "siang", (0, 0, -9), 26, .10),
    bidik("kenal2", [(9.02, (-1.0, 2.35, .5), (.1, 5.2, -13), 60, -5), (9.7, (-.9, 2.4, .1), (.1, 5.6, -13), 59, -2), (10.36, (-.8, 2.45, -.3), (.1, 5.8, -13), 58, 0)], "siang", (0, 0, -5), 28, .20),
    bidik("kenal3", [(10.32, (-.5, 2.1, -4.6), (-2.6, 1.9, -.9), 42, 3), (10.9, (-.9, 2.3, -4.0), (-2.2, 2.0, .9), 42, 0), (11.56, (-1.1, 2.6, -3.4), (-1.6, 2.2, 2.6), 42, -3)], "siang_", (0, 0, 0), 22, .14),
    bidik("kenal4", [(11.52, (-4.9, 4.4, -7.2), (.05, 1.9, .5), 53, 3), (T_TUNJUK, (-4.8, 4.3, -7.0), (.05, 1.9, .5), 53, 2), (T_TUNJUK + .12, (-4.5, 4.0, -6.5), (.05, 2.0, .5), 52, 0), (12.24, (-4.3, 3.8, -6.1), (.05, 2.0, .5), 52, -1)], "siang_", (0, 0, 0), 22, .09),
    bidik("kenal5", [(12.20, (1.4, 8.4, -4.0), (0, 8.7, -13), 50, 4), (12.72, (1.0, 9.0, -4.8), (0, 8.8, -13), 48, 1)], "siang", (0, 0, -9), 24, .14),
    bidik("kenal6", [(12.66, (-1.3, 2.35, -3.5), (.0, 2.55, -.2), 40, -4), (13.4, (-.9, 2.5, -3.2), (0, 2.6, -.2), 38, -1), (13.9, (-.6, 2.5, -3.0), (0, 2.6, -.2), 37, 0)], "siang_", (0, 0, 0), 18, .18),
    bidik("kenal7", [(13.86, (-1.45, 2.9, 2.2), (.75, 5.8, -12), 62, -4), (14.35, (-1.35, 2.9, 2.0), (.7, 6.0, -12), 61, -2), (14.80, (-1.3, 2.9, 1.9), (.7, 6.1, -12), 61, -1)], "siang", (0, 0, -7), 26, .18),
    bidik("kenal8", [(14.76, (.9, 2.5, -4.1), (-.02, 2.45, -.4), 40, 4), (15.4, (.6, 2.55, -3.8), (-.02, 2.45, -.5), 39, 1), (15.96, (.4, 2.6, -3.6), (-.02, 2.45, -.5), 38, 0)], "siang_", (0, 0, 0), 18, .20),
    bidik("hantam", [(15.92, (-4.5, 1.5, -4.0), (-.1, 4.6, -3.0), 62, -5), (T_PUKUL - .02, (-4.3, 1.4, -4.0), (-.1, 2.9, -1.7), 60, -3), (T_PUKUL + .08, (-4.6, 1.1, -4.2), (-.1, 2.2, -1.3), 62, 2), (16.62, (-4.4, 1.3, -4.0), (-.1, 2.5, -1.2), 60, 1)], "siang_", (0, 0, -3), 24, .07),
    bidik("hantam2", [(16.58, (1.7, 2.7, .9), (.05, 3.2, -1.4), 44, 5), (17.1, (1.6, 2.4, .8), (.35, 2.9, -1.15), 42, 2), (17.55, (1.75, 1.6, .65), (.60, 1.6, -.85), 42, -1), (T_PLOP, (1.8, .75, .55), (.75, .30, -.55), 42, -3), (17.98, (1.8, .70, .5), (.75, .28, -.55), 41, -3)], "siang", (0, 0, -1), 16, .12),
    bidik("hantam3", [(17.94, (-.7, 1.7, -3.9), (0, 2.6, .2), 40, -4), (18.2, (-.6, 1.8, -3.7), (0, 2.65, .2), 39, -2), (19.24, (-.2, 2.2, -3.1), (0, 2.7, .2), 37, 0)], "siang_", (0, 0, 0), 18, .16),
    bidik("hantam4", [(19.20, (-1.7, 2.3, 1.9), (.15, 7.3, -7.5), 56, 5), (19.7, (-1.5, 2.5, 1.2), (.15, 7.8, -7.5), 53, 2), (20.36, (-1.3, 2.7, .6), (.15, 7.9, -7.5), 51, -1)], "siang", (0, 0, -6), 24, .18),
    bidik("inci", [(20.32, (1.0, 2.0, -4.9), (0, 2.6, 0), 42, 4), (20.9, (.6, 2.1, -4.6), (-.1, 2.65, 0), 43, 1), (21.5, (.3, 2.2, -4.3), (-.2, 2.85, 0), 44, -1), (22.02, (.1, 2.3, -4.0), (-.25, 2.95, 0), 44, -2)], "siang_", (0, 0, 0), 20, .20),
    bidik("klik", [(22.0, (2.3, 3.75, 2.9), (.45, 2.95, .1), 34, 5), (T_KLIK, (2.2, 3.7, 2.8), (.5, 3.0, .15), 32, 3), (T_KLIK + .10, (1.75, 3.45, 2.2), (.6, 2.95, .3), 30, -1), (22.75, (1.6, 3.4, 2.1), (.6, 2.95, .3), 29, -3)], "siang", (0, 0, -4), 24, .08),
    bidik("klik2", [(22.73, (.75, 1.9, -4.6), (.05, 2.65, 0), 40, -5), (T_LEDAK, (.55, 1.75, -4.1), (.05, 2.65, 0), 39, -3), (T_LEDAK + .16, (.2, 1.0, -7.8), (0, 2.5, 0), 48, 2), (23.62, (-.4, .9, -8.4), (0, 2.6, 0), 48, 4)], "siang_", (0, 0, -4), 24, .07),
    bidik("klik3", [(23.60, (1.7, 1.5, 5.6), (-.1, 3.6, -8), 54, -4), (T_LEWAT, (1.3, 1.6, 4.9), (-.2, 4.6, -12), 53, -1), (24.28, (1.9, 2.5, 2.2), (-.3, 6.4, -20), 52, 3)], "siang", (0, 0, -8), 26, .08),
    bidik("klik4", [(24.25, (7.0, 7.0, -40), (0, 12, -120), 60, 8), (24.42, (9.0, 12, -90), (0, 22, -230), 62, 3), (T_KENA, (12, 20, -175), (0, 44, -400), 62, -2), (24.98, (12, 22, -196), (0, 96, -410), 62, -4)], "siang", (0, 0, -60), 40, .08),
    bidik("klik5", [(24.95, (-34, 14, -120), (0, 86, -430), 57, -5), (T_RETAK, (-32, 14, -122), (0, 88, -430), 57, -3), (T_RETAK + .14, (-31, 15, -112), (0, 88, -430), 58, 1), (26.34, (-16, 20, -126), (0, 92, -430), 57, 2)], "siang", (0, 0, -60), 60, .10),
    bidik("klik6", [(26.30, (30, 118, -262), (2, 150, -430), 56, 7), (26.7, (22, 128, -258), (0, 152, -430), 57, 3), (27.06, (12, 138, -254), (-2, 150, -430), 58, -2)], "siang", (0, 0, -60), 60, .14),
    bidik("klik7", [(27.02, (-3.4, 3.6, .8), (-1.6, 7.0, -13), 56, 6), (27.8, (-3.9, 4.6, .2), (-1.7, 7.9, -13), 54, 3), (28.8, (-4.3, 5.4, -.8), (-1.6, 8.6, -13), 52, 0), (29.68, (-4.5, 5.8, -1.5), (-1.5, 8.9, -13), 51, -2)], "siang", (0, 0, -8), 26, .20),
    bidik("lihat_", [(29.64, (-1.5, 2.2, -5.2), (-.1, 2.7, 0), 40, -4), (T_MASUK, (-1.4, 2.2, -5.0), (-.1, 2.7, 0), 40, -3), (30.3, (-.8, 2.4, -4.2), (0, 2.75, 0), 38, -1), (31.22, (-.3, 2.5, -3.7), (0, 2.8, 0), 37, 1)], "siang_", (0, 0, 0), 22, .16),
    bidik("lihat_2", [(31.18, (3.9, 8.8, -1.6), (1.6, 9.6, -13), 50, 4), (31.9, (3.5, 9.4, -2.4), (1.5, 9.9, -13), 47, 1), (32.40, (3.2, 9.7, -3.0), (1.4, 10.1, -13), 45, -1)], "siang", (0, 0, -8), 24, .18),
    bidik("lihat_3", [(32.36, (3.3, 9.2, -6.2), (.1, 12.6, -40), 52, 5), (33.0, (3.0, 10.0, -6.8), (0, 14.4, -40), 50, 2), (33.60, (2.8, 10.6, -7.2), (0, 15.6, -40), 49, 0)], "siang", (0, 0, -8), 24, .20),
    bidik("lihat_4", [(33.56, (-1.2, 2.0, -4.6), (.2, 8.6, -13), 60, -6), (33.76, (-1.1, 1.8, -4.2), (.2, 8.6, -13), 61, -3), (34.05, (-.6, 1.5, -2.6), (0, 7.2, -14), 62, 1), (34.68, (-.2, 1.3, -1.6), (0, 6.4, -16), 62, 3)], "siang", (0, 0, -10), 30, .10),
    bidik("maju", [(34.62, (1.3, .55, 3.6), (-.1, 2.5, -8), 60, 6), (35.1, (1.0, .6, 3.2), (-.1, 2.5, -8), 59, 2), (f(2) - .16, (.7, .8, 2.7), (0, 2.6, -8), 58, -1)], "siang", (0, 0, -8), 26, .12),
    bidik("maju2", [(f(2) - .18, (-2.6, 2.3, -2.5), (.0, 2.7, -.35), 46, -5), (f(2) + .05, (-2.4, 2.5, -2.4), (.10, 2.75, -.3), 44, -3), (f(3) - .16, (-1.9, 2.7, -2.4), (.05, 2.75, -.3), 42, 1)], "siang_", (0, 0, -3), 20, .10),
    bidik("maju3", [(f(3) - .18, (2.7, 2.2, -1.4), (0, 2.7, -.2), 47, 5), (f(3) + .06, (2.5, 2.4, -1.6), (0, 2.75, -.2), 45, 3), (f(4) - .14, (2.1, 2.6, -1.8), (0, 2.75, -.2), 44, 0)], "siang_", (0, 0, -3), 20, .10),
    bidik("maju4", [(f(4) - .16, (1.0, .50, -2.1), (.15, .62, -.45), 50, -6), (f(4), (1.0, .42, -2.0), (.2, .36, -.45), 48, -4), (f(4) + .10, (.98, .40, -1.85), (.2, .34, -.50), 47, -2), (f(4) + .20, (.97, .40, -1.8), (.2, .34, -.52), 47, -1)], "siang_", (0, 0, -3), 16, .06),
    bidik("maju7", [(f(4) + .16, (.95, .85, -.1), (.02, 1.7, -3.0), 54, 5), (f(4) + .30, (.88, .95, -.15), (.02, 1.75, -3.1), 53, 3), (f(5) - .02, (.80, 1.05, -.25), (.02, 1.8, -3.2), 52, 2)], "siang", (0, 0, -3), 16, .06),
    bidik("maju5", [(f(5) - .04, (-4.3, 1.2, .1), (0, 1.9, -1.3), 56, -6), (T_TENDANG, (-4.0, 1.0, -.2), (0, 1.9, -1.7), 55, -3), (T_TENDANG + .10, (-4.3, .9, -.4), (0, 2.0, -2.5), 58, 1), (T_TENDANG + .56, (-4.0, 1.1, -1.0), (-.2, 2.1, -4.0), 60, 3)], "siang", (0, 0, -5), 22, .08),
    bidik("maju6", [(T_TENDANG + .52, (-2.4, 4.0, 3.2), (-.3, 1.6, -7), 58, 5), (38.2, (-1.8, 5.2, 2.6), (-.3, 1.2, -8.5), 58, 0), (T_LEPAS - .12, (-1.4, 5.8, 2.2), (-.3, 1.0, -9), 58, -2)], "siang", (0, 0, -9), 26, .14),
    bidik("sabet", [(T_LEPAS - .14, (-1.3, 1.1, -4.3), (-.05, 2.9, -.95), 50, -7), (T_LEPAS + .08, (-1.2, 1.0, -4.5), (-.05, 3.0, -.95), 50, -2), (f(9) - .10, (-1.5, 1.2, -4.7), (-.05, 2.7, -1.0), 49, 2)], "siang_", (0, 0, -3), 20, .10),
    bidik("sabet2", [(f(9) - .12, (-4.2, 1.5, .2), (.1, 2.1, -1.6), 52, -6), (f(9) + .05, (-3.9, 1.4, -.1), (.2, 2.1, -1.8), 51, -2), (f(10) - .10, (-3.7, 1.7, -.4), (.2, 2.2, -2.2), 52, 1)], "siang", (0, 0, -4), 20, .07),
    bidik("sabet3", [(f(10) - .12, (2.6, 1.3, 1.3), (-.5, 2.2, -2.2), 50, 7), (f(10) + .05, (2.4, 1.2, 1.0), (-.6, 2.2, -2.3), 49, 3), (f(11) - .10, (2.1, 1.3, .9), (-.7, 2.3, -2.4), 50, 0)], "siang", (0, 0, -4), 20, .07),
    bidik("sabet4", [(f(11) - .12, (-2.6, 3.9, 2.4), (-.1, 1.9, -2.8), 50, -6), (f(11) + .04, (-2.2, 3.4, 2.0), (-.1, 1.7, -3.0), 48, -2), (f(12) - .20, (-2.2, 3.4, 2.2), (-.6, 1.9, -3.4), 50, 2)], "siang", (0, 0, -4), 20, .07),
    bidik("sabet5", busur((T_SAPU - .22, CS, 196, 5.4, 6.0, (-1.5, 1.4, -2.4), 58, -6), (T_SAPU + .05, CS, 208, 5.0, 6.6, (-1.5, 1.5, -2.4), 58, -2), (T_SAPU + .62, CS, 236, 4.6, 7.6, (-1.5, 1.5, -2.4), 59, 3), (T_MELESAT - .12, CS, 246, 4.2, 6.6, (-1.5, 1.5, -2.4), 56, 4)), "samping_", (-1.5, 0, -2.4), 20, .08),
    bidik("sabet6", [(T_MELESAT - .14, (-1.15, 1.3, -9.2), (-1.5, 1.8, -2.4), 48, 5), (T_MELESAT + .06, (-1.15, 1.25, -9.9), (-1.5, 1.8, -3.5), 52, 1), (T_MELESAT + .18, (-1.2, 1.2, -11.0), (-1.4, 1.9, -5.0), 56, -2)], "siang_", (-1, 0, -9), 26, .05),
    bidik("sabet7", [(T_MELESAT + .16, (-1.5, 1.5, -10.4), (-1.5, 2.5, -20), 62, -5), (T_MELESAT + .30, (-1.5, 1.5, -11.6), (-1.5, 2.5, -20), 58, -2), (f(15) - .06, (-1.5, 1.6, -12.2), (-1.5, 2.4, -20), 54, 1)], "siang", (-1, 0, -16), 24, .07),
    bidik("sabet8", [(f(15) - .08, (.9, 1.2, -23.6), (-1.0, 2.7, -17), 55, 4), (f(16), (.6, 1.1, -23.9), (-1.0, 3.1, -16), 56, 1), (f(17), (.2, 1.0, -24.2), (-1.1, 3.2, -16), 57, -2), (f(18) - .1, (-.2, 1.2, -23.8), (-1.3, 2.7, -17), 55, -3)], "siang_", (-1, 0, -15), 22, .14),
    bidik("kepung", busur((T_KEPUNG - .02, ZE, 40, 6.6, 6.4, (-1.5, 1.6, -19), 56, 5), (f(19), ZE, 24, 5.6, 5.6, (-1.5, 1.7, -19), 55, 2), (f(19.4), ZE, 14, 5.0, 4.2, (-1.4, 2.6, -20), 56, 0)), "siang", (-1, 0, -20), 22, .12),
    bidik("kepung2", [(f(19.38), (-3.9, 4.3, -14.4), (-.9, 7.0, -25), 60, -6), (f(19.8), (-3.6, 4.2, -14.2), (-.9, 7.4, -25), 60, -2), (T_TIMPA + .02, (-3.2, 4.4, -14.0), (-1.2, 4.2, -21), 58, 2)], "siang", (-1, 0, -21), 26, .07),
    bidik("kepung3", busur((T_TIMPA - .02, ZE, 25, 4.4, 6.2, (-1.5, 2.1, -19), 56, 5), (f(20.6), ZE, -15, 4.0, 5.9, (-1.5, 2.2, -19), 55, 3), (f(21.6), ZE, -85, 3.6, 5.4, (-1.5, 2.3, -19), 54, 0), (f(22.4), ZE, -150, 3.0, 4.9, (-1.5, 2.4, -19), 50, -3)), "siang", (-1, 0, -20), 24, .16),
    bidik("kepung4", [(f(22.38), (-1.2, 2.2, -22.0), (-1.45, 2.15, -19.6), 38, -4), (T_KLIK2, (-1.3, 2.1, -21.6), (-1.42, 1.86, -19.8), 34, -1), (f(23.4), (-1.35, 2.1, -21.8), (-1.45, 1.95, -19.7), 36, 1)], "siang_", (-1, 0, -19), 18, .10),
    bidik("kepung5", [(f(23.38), (-.7, 8.2, -16.0), (-1.45, 1.0, -19), 50, -10), (f(24.4), (-.9, 9.3, -16.3), (-1.45, 1.0, -19), 51, 0), (f(25.6), (-1.2, 9.9, -16.9), (-1.45, 1.0, -19), 52, 9)], "siang", (-1, 0, -19), 24, .14),
    bidik("kepung6", [(f(25.58), (-3.7, 1.5, -16.4), (-1.1, 5.6, -26), 62, 5), (f(26.6), (-3.5, 1.4, -16.2), (-1.1, 5.2, -26), 62, 2), (T_KEPALA + .04, (-3.4, 1.3, -16.1), (-1.1, 4.4, -26), 62, 0), (T_KEPALA + .14, (-3.4, 1.6, -15.8), (-1.1, 4.4, -26), 62, -1), (47.7, (-3.3, 1.5, -15.6), (-1.1, 5.0, -26), 60, -1)], "siang", (-1, 0, -20), 26, .09),
    bidik("apa", [(47.56, (.7, 2.0, -15.2), (-1.3, 4.0, -25), 56, 5), (48.1, (.5, 2.2, -15.6), (-1.3, 4.4, -25), 54, 2), (49.08, (.1, 2.6, -16.3), (-1.3, 4.7, -25), 51, 0)], "siang", (-1, 0, -21), 24, .18),
    bidik("apa2", [(49.04, (-1.1, 2.4, -22.7), (-1.55, 2.7, -19), 40, -3), (49.6, (-1.3, 2.5, -22.4), (-1.55, 2.7, -19), 38, -1), (50.24, (-1.4, 2.5, -22.2), (-1.55, 2.7, -19), 38, 0)], "siang_", (-1, 0, -19), 18, .20),
    bidik("apa3", [(50.20, (-3.2, .7, -13.2), (-1.0, 2.3, -20.5), 56, -5), (51.1, (-2.9, .8, -11.8), (-1.0, 2.4, -20), 55, -2), (52.10, (-2.6, 1.0, -10.2), (-1.0, 2.5, -20), 54, 1)], "siang", (-1, 0, -18), 24, .24),
    bidik("jual", [(52.06, (1.1, 2.2, 1.7), (3.8, 4.2, -5), 58, 6), (52.9, (.95, 2.6, 2.1), (3.8, 5.2, -6), 59, 2), (54.0, (.7, 3.0, 2.4), (3.7, 5.6, -6), 58, -1), (54.56, (.6, 3.1, 2.5), (3.7, 5.7, -6), 58, -2)], "siang", (2, 0, -4), 24, .26),
    bidik("jual2", [(54.52, (-.5, 6.0, 2.2), (2.75, 6.9, -7.0), 57, 4), (55.1, (-.3, 6.3, 1.7), (2.65, 7.0, -7.0), 55, 1), (55.80, (-.2, 6.4, 1.3), (2.65, 7.0, -7.0), 55, 0)], "siang", (2, 0, -4), 24, .18),
    bidik("jual3", [(55.76, (.5, 2.2, -3.7), (0, 2.6, 0), 42, -4), (56.2, (.35, 2.35, -3.4), (0, 2.65, 0), 40, -1), (56.6, (.25, 2.4, -3.3), (0, 2.65, 0), 40, 0)], "siang_", (0, 0, 0), 18, .18),
    seam("awal3", LAMA),
]
BATAS_AKHIR = LAMA


def induk(n):
    """Satu kejadian dilihat dari beberapa sudut: klik2 dan klik3 memakai isi klik."""
    return n.rstrip("0123456789")


exec(open(Path(__file__).with_name("mesin_adegan.py")).read())
