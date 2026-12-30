"""Petarung cerita The Last War Between Ninja and Samurai: tubuh bersendi yang bergerak terus, wajah berekspresi, dua klan, biksu, dan mesin duel."""
from functools import lru_cache
from math import cos, pi, sin

import numpy as np
from ninja import *  # noqa: F401,F403
from ninja import (ARANG, BATA, BESI, BIRU, BULU_TUA, CAT, COKELAT, EMAS, GADING, HITAM, JINGGA, KERTAS, KHEKI, KREM, LANGIT, MERAH, NAVY, PASIR_, PERAK, PIJAR, PUTIH, RAMBUT, TOSCA, UBAN, Cetakan, V, bola, ease, eye3, lerp, putar, roll, rot, segi, tilt, unit)
from tokoh import LAKA, _r2, ekor_kuda, normals, pundak, rok_zirah, wajah
from scipy.interpolate import PchipInterpolator

__all__ = ["Pelaku", "Duel", "badan", "sosok", "massa", "SIKAP", "GAYA", "kristal", "bilah_es", "bilah_api", "api_warna", "biksu", "bilah_patah", "JEJAK", "KHUSUS", "muka_lepas", "bebas", "jauh_kepala", "turun_muka", "TEMBUS"]
KHUSUS = {}                                                                    # tokoh dengan tubuh sendiri: gaya -> fungsi menggambar
ES = 236                                                                       # bahan es bening


def _s(pinggul, condong, puntir, kakiL, kakiR, tanganL, tanganR, arah):
    """pinggul (x y z), condong (depan, samping), puntir badan, telapak kiri/kanan, tangan kiri/kanan, arah pedang."""
    return np.array([*pinggul, *condong, puntir, *kakiL, *kakiR, *tanganL, *tanganR, *arah], float)


S = SIKAP = dict(
    siaga=_s((0, 1.18, 0), (.14, 0), -.25, (-.34, 0, .44), (.38, 0, -.40), (.12, 1.72, .70), (.32, 1.82, .60), (-.30, .85, .45)),
    siaga2=_s((.06, 1.10, .08), (.20, .05), -.40, (-.36, 0, .52), (.40, 0, -.36), (.02, 1.60, .76), (.24, 1.66, .68), (-.10, .80, .60)),
    tegak=_s((0, 1.34, 0), (0, 0), 0, (-.20, 0, .06), (.20, 0, -.06), (-.52, 1.40, .14), (.54, 1.40, .16), (.12, -.86, .30)),
    a_kanan=_s((.10, 1.26, -.22), (-.10, -.06), .85, (-.30, .10, .40), (.40, 0, -.52), (.48, 2.35, .20), (.78, 2.50, -.10), (.45, .60, -.66)),
    t_kanan=_s((-.05, .98, .40), (.42, .08), -.70, (-.36, 0, -.62), (.26, 0, .98), (-.42, 1.40, .85), (-.24, 1.30, 1.02), (-.82, -.22, .52)),
    l_kanan=_s((-.08, 1.05, .32), (.26, .06), -1.05, (-.36, 0, -.56), (.28, 0, .84), (-.85, 1.62, .15), (-.70, 1.48, .42), (-.66, .25, -.70)),
    a_kiri=_s((-.10, 1.24, -.18), (-.06, .08), -.95, (-.40, 0, -.48), (.30, .08, .42), (-.86, 2.20, .02), (-.62, 2.35, .18), (-.50, .60, -.62)),
    t_kiri=_s((.05, 1.00, .38), (.38, -.08), .65, (-.26, 0, .96), (.38, 0, -.60), (.40, 1.42, .85), (.72, 1.46, .78), (.84, -.12, .52)),
    l_kiri=_s((.08, 1.08, .28), (.18, -.06), 1.00, (-.28, 0, .82), (.38, 0, -.54), (.62, 1.75, .30), (.96, 1.85, .10), (.60, .40, -.68)),
    a_atas=_s((0, 1.34, -.12), (-.26, 0), .10, (-.28, .12, .36), (.36, 0, -.46), (-.08, 2.98, -.02), (.12, 3.06, -.10), (.02, .35, -.94)),
    t_atas=_s((0, .88, .42), (.58, 0), -.10, (-.32, 0, -.70), (.30, 0, .92), (-.10, 1.14, 1.05), (.08, 1.08, 1.12), (0, -.38, .92)),
    l_atas=_s((0, .94, .34), (.46, 0), -.20, (-.32, 0, -.64), (.30, 0, .82), (-.16, 1.00, .92), (.02, .94, .98), (-.15, -.60, .78)),
    a_tusuk=_s((.05, 1.08, -.32), (.06, -.05), .85, (-.32, 0, .40), (.40, 0, -.56), (.42, 1.62, .22), (.66, 1.66, -.12), (-.18, .08, .98)),
    t_tusuk=_s((0, .92, .58), (.30, 0), -.60, (-.34, 0, -.74), (.24, 0, 1.12), (-.30, 1.72, .92), (.02, 1.80, 1.42), (0, .02, 1.0)),
    l_tusuk=_s((0, .96, .48), (.22, 0), -.50, (-.34, 0, -.70), (.24, 0, 1.00), (-.26, 1.66, .84), (.06, 1.74, 1.22), (-.05, .10, .99)),
    a_sapu=_s((.10, .84, -.10), (.34, -.12), .95, (-.42, 0, .50), (.44, 0, -.50), (.66, 1.10, .22), (.94, 1.06, -.10), (.88, -.10, -.46)),
    t_sapu=_s((-.10, .70, .28), (.52, .10), -.85, (-.46, 0, -.52), (.34, 0, .88), (-.50, .82, .86), (-.30, .72, 1.04), (-.92, -.06, .38)),
    l_sapu=_s((-.10, .84, .24), (.36, .08), -1.10, (-.44, 0, -.48), (.34, 0, .78), (-.90, 1.10, .20), (-.74, .98, .48), (-.70, .10, -.70)),
    a_tendang=_s((0, 1.22, -.10), (.10, 0), .30, (-.26, 0, -.10), (.22, .75, .20), (-.62, 1.75, .30), (.62, 1.90, .05), (.45, .75, -.45)),
    t_tendang=_s((0, 1.30, .22), (-.42, 0), -.15, (-.24, 0, -.16), (.10, 1.78, 1.42), (-.88, 1.85, .05), (.86, 1.95, -.30), (.50, .45, -.72)),
    l_tendang=_s((0, 1.24, .12), (-.10, 0), 0, (-.26, 0, -.14), (.24, .62, .62), (-.66, 1.75, .30), (.66, 1.85, .10), (.30, .80, -.40)),
    a_pukul=_s((.06, 1.16, -.16), (.08, -.04), .95, (-.32, 0, .42), (.38, 0, -.46), (-.12, 2.02, .72), (.70, 1.86, -.30), (.2, .9, -.3)),          # tinju kanan
    t_pukul=_s((-.02, 1.08, .42), (.30, .04), -.80, (-.34, 0, -.58), (.28, 0, .82), (-.60, 1.74, .16), (-.04, 2.16, 1.42), (.2, .9, .3)),
    l_pukul=_s((-.04, 1.12, .30), (.20, .04), -.95, (-.34, 0, -.52), (.28, 0, .70), (-.62, 1.80, .10), (-.30, 2.04, 1.02), (.2, .9, .3)),
    a_pukul2=_s((-.06, 1.16, -.16), (.08, .04), -.95, (-.38, 0, -.46), (.32, 0, .42), (-.70, 1.86, -.30), (.12, 2.02, .72), (.2, .9, -.3)),      # tinju kiri
    t_pukul2=_s((.02, 1.08, .42), (.30, -.04), .80, (-.28, 0, .82), (.34, 0, -.58), (.04, 2.16, 1.42), (.60, 1.74, .16), (.2, .9, .3)),
    l_pukul2=_s((.04, 1.12, .30), (.20, -.04), .95, (-.28, 0, .70), (.34, 0, -.52), (.30, 2.04, 1.02), (.62, 1.80, .10), (.2, .9, .3)),
    a_hantam=_s((0, 1.32, -.16), (-.30, 0), 0, (-.30, 0, .30), (.32, 0, -.40), (-.22, 2.96, -.10), (.24, 2.98, -.12), (0, .4, -.9)),            # dua kepalan dari atas
    t_hantam=_s((0, .84, .38), (.62, 0), 0, (-.34, 0, -.62), (.32, 0, .84), (-.16, .86, 1.12), (.16, .84, 1.14), (0, -.4, .9)),
    l_hantam=_s((0, .92, .30), (.48, 0), 0, (-.34, 0, -.56), (.32, 0, .76), (-.24, 1.00, .98), (.24, .98, 1.00), (0, -.4, .9)),
    kena_muka=_s((0, 1.18, -.20), (-.34, .16), .55, (-.34, 0, .44), (.38, 0, -.52), (-.72, 1.66, .34), (.74, 1.54, .10), (.5, .4, -.4)),
    limbung=_s((.10, 1.06, .04), (.44, -.12), .20, (-.36, 0, .30), (.42, 0, -.34), (-.34, 1.10, .52), (.44, 1.14, .46), (.35, -.80, .30)),       # nyaris jatuh
    lutut=_s((0, .72, 0), (.34, .05), .08, (-.26, .02, -.52), (.28, 0, .42), (-.34, .92, .62), (.42, .80, .50), (.10, -.95, .10)),              # satu lutut, bertumpu
    rebah=_s((0, 1.35, 0), (0, 0), 0, (-.26, .02, -.05), (.24, .02, .05), (-.80, 1.50, .06), (.62, 1.30, .10), (.5, -.8, .1)),
    hindar=_s((-.16, .66, -.08), (.62, .22), .35, (-.62, 0, .36), (.60, 0, -.34), (-.40, .95, .70), (.62, 1.05, .20), (.72, .10, -.66)),
    condong=_s((0, 1.06, -.26), (-.62, 0), .15, (-.34, 0, .46), (.36, 0, -.52), (-.80, 1.70, .20), (.82, 1.62, .06), (.66, -.10, -.70)),
    udara=_s((0, 1.42, 0), (.24, 0), .10, (-.24, .78, -.42), (.26, 1.02, .40), (-.78, 2.30, .30), (.52, 2.90, .02), (.12, .75, -.62)),
    gulung=_s((0, 1.30, 0), (.85, 0), 0, (-.22, .98, .42), (.22, .98, .42), (-.30, 1.35, .72), (.30, 1.35, .72), (.80, .10, .35)),
    jongkok=_s((0, .62, 0), (.50, 0), -.20, (-.48, 0, .34), (.46, 0, -.34), (-.42, .42, .62), (.66, 1.20, -.12), (.42, .30, -.84)),
    lari=_s((0, 1.28, .04), (.46, 0), 0, (-.16, 0, .30), (.16, 0, -.30), (-.46, 1.52, -.62), (.44, 1.56, -.62), (.12, .22, -.96)),
    maju=_s((0, 1.22, .06), (.36, 0), .35, (-.18, 0, .40), (.18, 0, -.40), (.42, 2.10, .22), (.70, 2.24, -.06), (.36, .62, -.68)),
    baris=_s((0, 1.33, 0), (.05, 0), 0, (-.17, 0, .10), (.17, 0, -.10), (-.50, 1.36, .20), (.34, 1.66, .46), (-.04, .99, .06)),                  # berbaris, pedang tegak
    tangkis=_s((0, 1.04, -.10), (-.14, 0), .10, (-.36, 0, .48), (.40, 0, -.50), (-.46, 2.20, .72), (.42, 2.30, .72), (-.98, -.12, .10)),
    kunci=_s((0, 1.02, .22), (.34, 0), -.05, (-.36, 0, -.56), (.34, 0, .62), (-.02, 1.92, .92), (.14, 1.98, .92), (-.62, .70, .30)),            # bilah saling menekan
    kena=_s((0, 1.20, -.10), (-.66, .10), .30, (-.32, .34, .62), (.30, .52, .72), (-.92, 2.15, .62), (.94, 2.35, .52), (.50, .80, .20)),
    panggil=_s((0, 1.24, 0), (-.26, 0), 0, (-.42, 0, .20), (.42, 0, -.20), (-.86, 2.86, .20), (.86, 2.90, .20), (.10, .98, .10)),               # mengangkat dua tangan
    tancap=_s((0, .80, .10), (.60, 0), 0, (-.40, 0, -.46), (.34, 0, .56), (-.10, .86, .92), (.10, .92, .92), (0, -.99, .12)),                     # menghunjamkan pedang ke tanah
    acung=_s((0, 1.34, .04), (-.10, .04), -.25, (-.26, 0, .26), (.28, 0, -.24), (-.52, 1.50, .30), (.40, 3.02, .42), (.04, .90, .42)),               # mengacungkan pedang serempak
    acung2=_s((0, 1.24, .02), (.06, -.02), -.15, (-.26, 0, .26), (.28, 0, -.24), (-.54, 1.62, .34), (.48, 2.62, .46), (.10, .86, .50)),
    tunjuk=_s((0, 1.30, .02), (.06, 0), -.30, (-.26, 0, .26), (.28, 0, -.24), (-.46, 1.46, .24), (.30, 2.30, .98), (.10, .28, .95)),
)

# ------------------------------------------------------------ rupa
#   kain badan, kain kedua (sabuk, syal), kulit, rambut
GAYA = dict(
    ren=dict(kain=MERAH, dua=EMAS, celana=ARANG, kulit=PASIR_, rambut=RAMBUT, muka="ren"),
    kaito=dict(kain=NAVY, dua=TOSCA, celana=NAVY, kulit=KREM, rambut=PUTIH_ if "PUTIH_" in globals() else UBAN, muka="kaito"),
    ren_kecil=dict(kain=MERAH, dua=KREM, celana=KREM, kulit=PASIR_, rambut=RAMBUT, muka="ren"),
    kaito_kecil=dict(kain=BIRU, dua=KREM, celana=NAVY, kulit=KREM, rambut=UBAN, muka="kaito"),
    sam=dict(kain=BATA, dua=EMAS, celana=ARANG, kulit=PASIR_),
    nin=dict(kain=NAVY, dua=TOSCA, celana=NAVY, kulit=KREM),
)
GAYA["kaito"]["rambut"] = UBAN
GAYA["ayah"] = dict(kain=BATA, dua=EMAS, celana=ARANG, kulit=PASIR_, rambut=UBAN, muka="ren", rapi=1)
for _i, (_a, _b, _c, _r) in enumerate(((JINGGA, MERAH, COKELAT, RAMBUT), (KREM, BATA, ARANG, COKELAT), (HIJAU, EMAS, COKELAT, RAMBUT), (MERAH, KREM, ARANG, UBAN), (TOSCA, KREM, COKELAT, COKELAT), (KUNING, MERAH, COKELAT, RAMBUT))):
    GAYA[f"klan{_i}"] = dict(kain=_a, dua=_b, celana=_c, kulit=(PASIR_, KREM)[_i % 2], rambut=_r, muka=("ren", "kaito")[_i % 2], **(dict(rapi=1) if _i % 3 else {}))


def kristal(m, a, arah, L, r, v=0, garis=0.03):
    """Bilah kristal es bersegi enam yang meruncing."""
    putar(m, np.asarray(a, float), [r * .75, r, r * .82, 0.004], [0, .22 * L, .66 * L, L], ES, v, _arah(arah), 1.0, garis, 7)


def _arah(d):
    from engine.core import align
    return align(np.asarray(d, float))


def _mata_pedang(D):
    s = np.cross(D, V(.25, .3, 1))
    return unit(s if np.linalg.norm(s) > .05 else V(1, 0, 0))


def _bilah(m, a, D, L, lebar, inti, tepi_v, garis=0.022):
    s = _mata_pedang(D)
    m.rod(a - .34 * D, a + .05 * D, .052, CAT, ARANG, 8)
    m.rod(a + .05 * D, a + .10 * D, .135, CAT, EMAS, 11)
    q = [a + .10 * D - lebar * s, a + (L - .22) * D - lebar * s, a + L * D + .5 * lebar * s, a + .10 * D + lebar * s]
    segi(m, np.array(q), CAT, inti, garis)
    m.rod(a + .10 * D, a + (L - .12) * D, .034, CAT, inti, 5)
    if tepi_v is not None:
        m.rod(q[0], q[1], .026, PIJAR, tepi_v, 5)
        m.rod(q[1], q[2], .026, PIJAR, tepi_v, 5)


def bilah_api(m, a, D, T, kuat=1.0, L=1.95):
    """Katana klan Matahari: bajanya menyala dan apinya tertinggal."""
    _bilah(m, a, D, L, .062, PERAK, 0 if kuat > .05 else None)
    if kuat > .05:
        for j in range(6):
            u = .30 + .28 * j
            nyala(m, a + u * D, (.20 + .035 * sin(13 * T + 2 * j)) * kuat, T, j, condong=tuple(-.4 * D), gemuk=.8, warna=0)


def bilah_es(m, a, D, T, kuat=1.0, L=1.72):
    """Pedang lurus klan Bulan: baja berselimut kristal."""
    _bilah(m, a, D, L, .052, PERAK, 4 if kuat > .05 else None)
    if kuat > .05:
        s = _mata_pedang(D)
        for j in range(5):
            kristal(m, a + (.35 + .27 * j) * D, unit(D + (-1) ** j * .9 * s), .34 * kuat, .055, 0, .014)
        kristal(m, a + (L - .15) * D, D, .55 * kuat, .075, 0, .016)


TEMBUS = []                                                                    # catatan pemeriksaan: seberapa dalam senjata menembus tubuh pemegangnya


def jauh_kepala(q, c, R=.66, a=None, L=None):
    """Tangan tidak boleh masuk ke bola kepala: geser keluar secukupnya, tetap sejauh jangkauan lengan L dari pundak a."""
    q = np.asarray(q, float)
    for _ in range(1 if a is None else 14):
        u = q - c
        n = float(np.linalg.norm(u))
        if n < R:
            q = c + R * unit(u + V(0, -.02, .01) + (0 if a is None else .25 * unit(a - c)))
        if a is not None:
            e = q - a
            n = float(np.linalg.norm(e))
            if n > 1.97 * L:
                q = a + e * 1.97 * L / n
    return q


def turun_muka(q, D, c, H, R=.49, depan=1.9):
    """Senjata tidak melintang di depan wajah pemegangnya: genggaman diturunkan (atau digeser ke samping kalau senjatanya tegak)."""
    q0 = np.asarray(q, float)
    p, d = H.T @ (q0 - c), H.T @ unit(np.asarray(D, float))
    n = max(float(np.hypot(d[0], d[1])), 1e-6)
    for i in range(16):
        w = np.clip(-(p[0] * d[0] + p[1] * d[1]) / (n * n), -.3, depan)
        if p[2] + w * d[2] < 0 or np.hypot(p[0] + w * d[0], p[1] + w * d[1]) > .66 * R + .04:
            break
        if abs(d[1]) < .80 * n:
            p = p + V(0, -.05, 0)
        else:
            p = p + V(.05, 0, 0)
    return c + H @ p


def bebas(a, D, depan, belakang, bola_):
    """Belokkan senjata secukupnya supaya tidak menembus kepala dan badan pemegangnya.
    a = genggaman, depan/belakang = panjang di kedua sisi genggaman, bola_ = [(pusat, jari-jari)]."""
    a, D = np.asarray(a, float), unit(np.asarray(D, float))
    dalam = 0.0
    for c, R in bola_:
        w = np.clip((c - a) @ D, -belakang, depan)
        dalam = max(dalam, R - float(np.linalg.norm(a + w * D - c)))
    TEMBUS.append(dalam)
    for _ in range(6):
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


def bilah_patah(m, a, D, warna=0, L=.62):
    """Gagang dengan sisa bilah yang patah."""
    _bilah(m, a, D, L, .058, PERAK, None)


def _lilit(m, bd, p, q, r, bahan, depan=1, n=11, tebal=(.31, .39, .42, .27, .02), garis=0.0):
    """Selempang yang menempel mengikuti lengkung dada, bukan batang lurus yang menembus badan."""
    t = np.linspace(0, 1, n)
    x, y = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
    R = np.interp(y, [.36, .50, .86, 1.10, 1.12], tebal) + .012
    z = depan * .86 * np.sqrt(np.maximum(.02, R * R - x * x))
    k = [bd(*w) for w in zip(x, y, z)]
    for a, b in zip(k, k[1:]):
        m.rod(a, b, r, *bahan, 8)
        if garis:
            m.rod(a, b, r + garis, 3, 0, 8)


def _kapsul(m, a, b, r0, r1, bahan):
    d = b - a
    L = float(np.linalg.norm(d))
    putar(m, a, [.01, .62 * r0, .92 * r0, r0, r1, .92 * r1, .62 * r1, .01], [-.62 * r0, -.50 * r0, -.25 * r0, .0, L, L + .25 * r1, L + .50 * r1, L + .62 * r1], *bahan, _arah(d / max(L, 1e-6)), 1.0, .034, 13)


def _anggota(m, a, b, tekuk, L, r, bahan, garis, bahan2=None):
    """Lengan atau kaki dua ruas; sendinya menekuk ke arah tekuk."""
    d = b - a
    n = np.linalg.norm(d)
    if n > 1.98 * L:
        b = a + d * (1.98 * L / n)
        d, n = b - a, 1.98 * L
    u = d / max(n, 1e-6)
    t = tekuk - u * (tekuk @ u)
    j = a + d * .5 + t / max(np.linalg.norm(t), 1e-6) * np.sqrt(max(L * L - n * n / 4, 0.0))
    b2 = bahan2 or bahan
    if garis:                                                                  # ruas berujung bulat: garis tintanya tidak bergerigi
        _kapsul(m, a, j, r, r * 1.02, bahan)
        _kapsul(m, j, b, r * .97 if bahan2 is None else r * .90, r * .90, b2)
        return b, j
    m.rod(a, j, r, *bahan, 9)
    m.rod(j, b, r * .92, *b2, 9)
    m.ball(j, r * 1.02, *bahan, n=11, m=8)
    if garis:
        g = r + .036
        m.rod(a, j, g, 3, 0, 9)
        m.rod(j, b, g * .95, 3, 0, 9)
    return b, j


def _kepala(m, c, H, kulit):
    y = np.concatenate((np.linspace(-.507, .43, 26), np.linspace(.45, .5089, 7)))[:, None]
    s = np.linspace(0, 2 * pi, 41)[None]
    r = np.sqrt(np.maximum(_r2(y), 0))
    p = np.stack((r * np.sin(s) * .962, np.broadcast_to(y, (len(y), s.shape[1])) * .935, .974 * r * np.cos(s) * .962), 2)
    N = unit(p * V(1, .9, 1) + 1e-6)
    q = p @ H.T + c
    n = normals(q)
    if (n * (N @ H.T)).sum(-1).mean() < 0:
        q, n = q[:, ::-1], normals(q[:, ::-1])
    m.add(q, CAT, kulit, n)
    m.add(q + .026 * n, 3, n=n)
    for d in (-1, 1):
        bola(m, c + H @ V(.50 * d, -.06, -.02), V(.055, .10, .075), CAT, H, .018, kulit, 11, 8)


def _rambut_duri(m, k, H, warna, T, gerak):
    """Rambut perak Kaito: helai runcing yang tersapu gerakan."""
    from tokoh import cepak
    cepak(m, k, H, warna)
    h = H.T @ np.asarray(gerak, float)
    for j, (x, y, z, L, dx, dy, dz) in enumerate(((-.30, .36, .30, .40, -.5, .35, .7), (-.08, .45, .34, .46, -.2, .5, .8), (.18, .43, .32, .42, .35, .45, .7), (.38, .28, .22, .34, .8, .1, .5), (-.42, .22, .10, .34, -.9, .0, .2),
                                                     (-.28, .50, -.05, .52, -.5, .8, -.4), (.05, .56, -.05, .58, .0, .9, -.5), (.32, .48, -.08, .50, .6, .7, -.4), (-.20, .40, -.36, .54, -.3, .35, -.9), (.16, .42, -.36, .56, .2, .35, -.9), (0, .20, -.46, .50, 0, -.1, -1), (.36, .18, -.28, .40, .7, -.1, -.6), (-.38, .16, -.28, .40, -.7, -.1, -.6))):
        d = unit(V(dx, dy, dz) + .30 * h * V(1, 1, 1) + .05 * V(sin(5 * T + j), 0, 0))
        a = k + H @ V(x, y, z)
        putar(m, a, [.12, .105, .06, .004], [-.05, .25 * L, .65 * L, L], CAT, warna, _arah(H @ d), .8, .018, 9)


def badan(m, v, gaya, garis=True, hembus=(0, 0, -1), T=0.0, senjata=1.0, rasa=None, halus=True):
    """Satu petarung di koordinat sendiri, menghadap +z. senjata: 0 tangan kosong, 1 menyala, 0,02 baja biasa."""
    G = GAYA[gaya]
    if rasa and "rambut" in rasa:
        G = dict(G, rambut=rasa["rambut"])
    hero, kecil = "muka" in G, gaya.endswith("_kecil")
    K, K2, C = (CAT, G["kain"]), (CAT, G["dua"]), (CAT, G["celana"])
    g = .042 if garis else 0
    hip = v[0:3]
    B = rot(v[5] * .45) @ roll(v[4]) @ tilt(v[3])
    D_ = B @ rot(v[5] * .55)                                                   # bahu berputar lebih jauh daripada pinggul
    rig = (rasa or {}).get('_rig')                                             # tubuh dari rekaman gerak: dada, kepala, lutut, siku, telapak
    if rig:
        B, D_ = rig['B'], rig['D']
    P = lambda x, y, z: hip + B @ V(x, y, z)
    for d, k in ((-1, v[6:9]), (1, v[9:12])):
        k, lutut = _anggota(m, P(.17 * d, 0, 0), k + V(0, .10, 0), rig['lutut'][d] if rig else V(.25 * d, .25, 1.0), .74, .135 if hero else .125, C, garis)
        ujung = rig['telapak'][d] if rig else tilt(.5 * min(1.0, k[1] - .05)) if k[1] > .12 else eye3
        bola(m, k + ujung @ V(0, -.02, .09), V(.11, .095, .20), CAT, ujung, g * .6, ARANG if gaya in ("ren", "sam") else G["dua"] if kecil else BESI, 9, 6)
        if gaya in ("ren", "sam"):                                             # pelindung tulang kering
            m.rod(lerp(lutut, k, .15), lerp(lutut, k, .80), .165, LAKA, 1 if gaya == "ren" else 1, 9)
        if gaya in ("kaito", "nin"):
            for q in (.35, .60, .85):
                m.rod(lerp(lutut, k, q - .04), lerp(lutut, k, q + .03), .145, CAT, KERTAS, 9)
    putar(m, hip, [.02, .36, .40, .38, .31], [-.12, -.06, .18, .36, .44], *K, B, .88, g, 19)
    putar(m, hip, [.31, .39, .42, .27, .02], [.36, .50, .86, 1.10, 1.12], *(K if gaya not in ("ren", "sam") else (LAKA, 1)), D_, .84, g, 19)
    putar(m, hip, [.38, .44, .44, .38], [.12, .14, .30, .32], *K2, B, .90, .016 if hero else 0, 19)
    bd = lambda x, y, z: hip + D_ @ V(x, y, z)
    if gaya in ("ren", "sam"):
        rok_zirah(m, hip + B @ V(0, .02, 0), B, 1)
        for d in (-1, 1):
            pundak(m, lambda x, y, z: bd(x, y + .02, z), D_, d, 1)
    if gaya == "ren":                                                          # matahari emas di dada
        bola(m, bd(0, .74, .36), V(.135, .135, .03), CAT, D_, .014, EMAS, 17, 9)
        for j in range(8):
            a = 2 * pi * j / 8
            m.rod(bd(.15 * sin(a), .74 + .15 * cos(a), .355), bd(.215 * sin(a), .74 + .215 * cos(a), .345), .020, CAT, EMAS, 5)
    if gaya in ("kaito", "nin"):                                               # tali silang dan bulan sabit
        for d in (-1, 1):
            _lilit(m, bd, (.30 * d, .98), (-.26 * d, .46), .034, K2)
        if hero:
            for a in np.linspace(.5, 2 * pi - .5, 11):
                m.ball(bd(.13 * cos(a) + .02, .72 + .13 * sin(a), .365), .030, CAT, KERTAS, n=7, m=5)
    H = rot(v[5] * .15) @ roll(v[4] * .4) @ tilt(np.clip(v[3], -.8, .8) * .45)
    r_ = dict(rasa or {})
    r_.pop('_rig', None)
    if rig:
        H = rig['H']
    tali = r_.pop("tali", 1)
    r_.pop("rambut", None)
    campur = r_.pop("campur", 0)
    r_.pop("tutup", None)
    sinar = r_.pop("sinar", 0.0)                                               # mata menyala saat kekuatan baru bangkit
    if "tunduk" in r_ or "toleh" in r_:
        H = H @ rot(r_.pop("toleh", 0.0)) @ tilt(r_.pop("tunduk", 0.0))
    c = P(0, 1.18, .02) + H @ V(0, .36, .05)
    m.rod(P(0, 1.02, 0), c + H @ V(0, -.40, -.02), .13, CAT, G["kulit"], 9)
    h = np.asarray(hembus, float)
    if hero:
        _kepala(m, c, H, G["kulit"])
        wajah(m, c, H, G["muka"], T, **{**dict(senyum=-.15, marah=.35, mata=1.0), **r_})
        if sinar > .02:
            for d in (-1, 1):
                w_ = 0 if gaya.startswith("ren") else 4
                if campur and d > 0:                                           # setelah latihan: satu mata api, satu mata es
                    w_ = 4 - w_
                bola(m, c + H @ V(.172 * d, .035, .468), V(.118, .125 * min(1, .3 + sinar), .05), PIJAR, H, .016, w_, 15, 9)
                bola(m, c + H @ V(.172 * d, .035, .505), V(.060, .070 * min(1, .3 + sinar), .03), PIJAR, H, 0, 7, 11, 7)
        if gaya.startswith("ren") or "rapi" in G:
            from tokoh import cepak
            cepak(m, c, H, G["rambut"])
            ekor_kuda(m, c, H, T, G["rambut"])
            for j, (x, y, z, L, dx, dy, dz) in enumerate(((-.34, .33, .30, .30, -.8, -.25, .6), (-.17, .38, .42, .34, -.35, -.30, .8), (.02, .40, .45, .30, .15, -.25, .9), (.20, .38, .40, .34, .5, -.30, .7), (.36, .30, .27, .30, .9, -.30, .4), (-.46, .10, .10, .34, -.5, -.9, .1), (.46, .10, .10, .34, .5, -.9, .1))):
                putar(m, c + H @ V(x, y, z), [.10, .085, .045, .004], [-.05, .25 * L, .65 * L, L], CAT, G["rambut"], _arah(H @ unit(V(dx, dy, dz))), .7, .016, 9)   # poni
            if gaya == "ayah":
                from tokoh import kumis
                kumis(m, c, H, UBAN, .9)
            if not kecil and "rapi" not in G:                                   # ikat kepala merah berlempeng emas
                putar(m, c, [.545, .565, .565, .545], [.165, .175, .265, .275], CAT, MERAH, H, .985, .016)
                bola(m, c + H @ V(0, .22, .565), V(.17, .062, .022), CAT, H, .012, EMAS, 13, 8)
        else:
            _rambut_duri(m, c, H, G["rambut"], T, h)
    else:
        bola(m, c, V(.47, .50, .47), CAT, H, g, G["kulit"] if gaya == "sam" else G["kain"], 19, 13)
        if gaya == "nin":
            bola(m, c + H @ V(0, .04, .10), V(.38, .13, .385), CAT, H, 0, G["kulit"], 15, 9)
        else:                                                                  # helm bertanduk sabit
            putar(m, c, [.55, .60, .60, .52, .36, .16, .01], [.06, .08, .22, .42, .55, .62, .63], CAT, ARANG, H, 1.0, g, 17)
            for j in range(3):
                aa = np.linspace(1.62, 2 * pi - 1.62, 13)[None]                  # pelindung tengkuk, terbuka di depan wajah
                rr, yy = np.array([.56, .62, .60])[:, None] + .06 * j, np.array([-.13, -.11, .02])[:, None] - .13 * j
                q = np.stack((rr * np.sin(aa), yy + 0 * aa, rr * np.cos(aa) - .06), 2) @ H.T + c
                nn = np.stack((np.sin(aa) + 0 * yy, .3 + 0 * yy + 0 * aa, np.cos(aa) + 0 * yy), 2)
                nn = unit(nn) @ H.T
                b_ = np.dot(np.cross(q[1, 0] - q[0, 0], q[0, 1] - q[0, 0]), nn[0, 0]) > 0
                m.add(q[:, ::-1] if b_ else q, LAKA, 1, nn[:, ::-1] if b_ else nn, None, False)
                m.add(q if b_ else q[:, ::-1], LAKA, 1, -(nn if b_ else nn[:, ::-1]), None, False)
            for d in (-1, 1):
                q = [c + H @ V(.10 * d + .34 * d * sin(1.35 * u), .36 + .52 * u, .50 - .10 * u) for u in np.linspace(0, 1, 5)]
                for j, (x, y) in enumerate(zip(q, q[1:])):
                    m.rod(x, y, .052 - .010 * j, CAT, EMAS, 6)
        for d in (-1, 1):
            y_ = -.11 if gaya == "sam" else .04                                # mata samurai di bawah bibir helm
            tt = (rasa or {}).get("tutup", 0.0)                                  # mata yang ditutupkan pelan-pelan
            bola(m, c + H @ V(.15 * d, y_ - .02 * tt, .455), V(.052 + .022 * tt, .082 * (1 - tt) + .014, .035), HITAM, H, 0, 0, 9, 7)
            m.rod(c + H @ V(.06 * d, y_ + .09, .475), c + H @ V(.25 * d, y_ + .15, .43), .024, HITAM, 0, 5)
        if gaya == "sam":
            m.rod(c + H @ V(-.08, -.31, .385), c + H @ V(.08, -.31, .385), .018, HITAM, 0, 5)
    if gaya in ("kaito", "nin", "kaito_kecil"):                                # syal panjang tertinggal di belakang gerakan
        putar(m, c + H @ V(0, -.60, 0), [.26, .42, .44, .40, .26], [0, .05, .13, .22, .26], *K2, H, .96, g * .6, 17)
        for d in (-1, 1):
            p = c + H @ V(.12 * d, -.46, -.38)
            for j in range(5 if hero else 3):
                q = p + (.36 if hero else .34) * unit(h + V(.16 * d + .10 * sin(6 * T + d - .9 * j), .10 + .30 * sin(7 * T + d - 1.1 * j), 0))
                m.rod(p, q, .105 - .014 * j, *K2, 7)
                if garis:
                    m.rod(p, q, .130 - .014 * j, 3, 0, 7)
                p = q
    if gaya == "ren":                                                          # jubah pendek merah di punggung
        n_ = 7
        w, u = np.meshgrid(np.linspace(-1, 1, 7), np.linspace(0, 1, n_))
        hh = unit(h + V(0, -.35, -.25))
        q = np.array([[bd(.36 * w[i, j], .98, -.30) + (1.45 * u[i, j]) * hh + V(.22 * w[i, j] * u[i, j], 0, 0) + .13 * u[i, j] * sin(7 * T - 4 * u[i, j] + 1.4 * w[i, j]) * unit(np.cross(hh, V(1, 0, 0)) + 1e-6) for j in range(7)] for i in range(n_)])
        nn = normals(q, False)
        m.add(q, CAT, MERAH, nn, None, False)
        m.add(q[:, ::-1], CAT, BATA, -nn[:, ::-1], None, False)
    tg = []
    if senjata:
        z_ = turun_muka(v[15:18], v[18:21], c, H) - v[15:18]
        v = v.copy()
        if np.linalg.norm(v[12:15] - v[15:18]) < .6:
            v[12:15] += z_
        v[15:18] += z_
    for d, q in ((-1, v[12:15]), (1, v[15:18])):
        a = hip + D_ @ V(.38 * d, .90, 0)
        lengan = (LAKA, 1) if gaya in ("ren", "sam") else (CAT, KERTAS) if gaya in ("kaito", "nin") else (CAT, G["kulit"])
        q, siku = _anggota(m, a, (jauh_kepala(jauh_kepala(np.array(q, float), hip + D_ @ V(0, .82, 0), .52, a, .56) if d > 0 else np.array(q, float), c, .68, a, .56) if senjata else np.array(q, float)), rig['siku'][d] if rig else V(.55 * d, -.75, -.35), .56, .100 if hero else .092, K, garis, lengan)
        m.ball(q, .125, CAT, G["kulit"] if hero or gaya == "sam" else G["kain"], n=11, m=8)
        if garis and hero:
            m.ball(q, .150, 3, 0, n=11, m=8)
        if hero and tali and d < 0:                                # setengah tali merah di pergelangan kiri
            e = unit(siku - q)
            m.rod(q + .13 * e, q + .20 * e, .125, CAT, MERAH, 11)
            m.rod(q + .16 * e, q + .16 * e + V(.05, -.26, .02), .022, CAT, MERAH, 5)
        tg.append(q)
    a, D = tg[1], unit(v[18:21])
    if senjata:
        D = bebas(a, D, 1.95, .34, [(c, .60), (hip + D_ @ V(0, .82, 0), .44), (hip + D_ @ V(0, .45, 0), .42), (hip, .40)])
    if senjata < 0 or senjata == 2:                                            # pedang patah; 2 = patah tetapi menyala untuk terakhir kali
        _bilah(m, a, D, .62, .058, PERAK, None)
        if senjata == 2 and gaya == "ren":
            for j in range(8):
                nyala(m, a + (.45 + .24 * j) * D, .40 - .018 * j, T, j, condong=tuple(-.5 * D), gemuk=.9, warna=0)
        elif senjata == 2:
            for j in range(7):
                kristal(m, a + (.45 + .24 * j) * D, unit(D + (-1) ** j * .7 * _mata_pedang(D)), .55 - .02 * j, .085, 0, .014)
    elif senjata > 0:
        if gaya == "ren":
            bilah_api(m, a, D, T, senjata)
        elif gaya == "kaito":
            bilah_es(m, a, D, T, senjata)
        elif kecil:                                                            # pedang kayu latihan
            m.rod(a - .25 * D, a + 1.35 * D, .050, CAT, KHEKI, 8)
            m.rod(a - .25 * D, a + 1.35 * D, .078, 3, 0, 8)
            if senjata > .3:
                w = 0 if gaya == "ren_kecil" else 4
                for j in range(3):
                    nyala(m, a + (.75 + .25 * j) * D, .15, T, j, gemuk=.8, warna=w) if w == 0 else kristal(m, a + (.7 + .28 * j) * D, unit(D + (-1) ** j * V(.5, .3, .4)), .28, .05, 0, .012)
        else:
            _bilah(m, a, D, 1.55, .055, PERAK, 0 if gaya == "sam" else 4, .018 if garis else 0)
    return a, D


# ------------------------------------------------------------ pasukan: putaran gerak halus, dicetak sekali
def _jalur(kunci):
    t = np.array([k[0] for k in kunci], float)
    return PchipInterpolator(t, np.array([S[k[1]] if isinstance(k[1], str) else k[1] for k in kunci]))


N_FASE = 16


@lru_cache(None)
def _putaran(jenis):
    return _jalur(dict(siaga=[(0, "siaga"), (.22, "siaga2"), (.45, "maju"), (.70, "siaga2"), (1.0, "siaga")],
                       tebas=[(0, "siaga"), (.22, "a_kanan"), (.32, "a_kanan"), (.42, "t_kanan"), (.52, "l_kanan"), (.62, "a_kiri"), (.70, "a_kiri"), (.80, "t_kiri"), (.88, "l_kiri"), (1.0, "siaga")],
                       tusuk=[(0, "siaga2"), (.20, "a_tusuk"), (.34, "a_tusuk"), (.44, "t_tusuk"), (.54, "l_tusuk"), (.66, "tangkis"), (.80, "tangkis"), (1.0, "siaga2")],
                       terbang=[(0, "kena"), (.35, "udara"), (.65, "gulung"), (1.0, "kena")], tumbang=[(0, "lutut"), (.5, "limbung"), (1.0, "lutut")],
                       acung=[(0, "acung"), (.5, "acung2"), (1.0, "acung")], diam=[(0, "siaga2"), (.5, "siaga"), (1.0, "siaga2")])[jenis])


def _langkah(u, gaya, panjang, angkat, puntir=.28):
    v = S[gaya].copy()
    a = 2 * pi * u
    for d, i in ((-1, 6), (1, 9)):
        w = a + (d > 0) * pi
        v[i:i + 3] = (.16 * d, angkat * max(0.0, sin(w)) ** 1.2, panjang * cos(w) + .05)
    v[1] += .09 * abs(sin(a)) - .03
    v[5] += puntir * cos(a)
    v[4] += .05 * sin(a)
    return v


def _sikap_fase(jenis, u):
    if jenis == "lari":
        return _langkah(u, "lari", .62, .52)
    if jenis == "serbu":
        return _langkah(u, "maju", .62, .52)
    if jenis == "baris":
        return _langkah(u, "baris", .34, .22, .10)
    return _putaran(jenis)(u)


def _jauh(m, v, gaya):
    """Prajurit sederhana untuk barisan jauh."""
    G = GAYA[gaya]
    hip = v[0:3]
    B = rot(v[5] * .6) @ tilt(v[3])
    k = lambda w: (CAT, w)
    for d, q in ((-1, v[6:9]), (1, v[9:12])):
        m.rod(hip + B @ V(.16 * d, 0, 0), q + V(0, .05, 0), .15, *k(G["celana"]), 5)
    putar(m, hip, [.02, .46, .44, .40, .02], [-.14, -.10, .30, 1.0, 1.12], *k(G["kain"]), B, .86, .05, 8)
    c = hip + B @ V(0, 1.50, .05)
    bola(m, c, V(.50, .52, .50), CAT, eye3, .05, G["kulit"] if gaya == "sam" else G["kain"], 9, 7)
    if gaya == "sam":
        putar(m, c, [.66, .62, .40, .01], [-.06, .16, .52, .62], CAT, ARANG, eye3, 1.0, 0, 8)
        for d in (-1, 1):
            m.rod(c + V(.12 * d, .38, .42), c + V(.42 * d, .95, .34), .06, CAT, EMAS, 4)
            bola(m, c + V(.16 * d, -.14, .47), V(.06, .09, .04), HITAM, eye3, 0, 0, 5, 4)
    else:
        m.rod(c + V(0, -.42, -.25), c + V(.2, -.35, -1.15), .11, *k(G["dua"]), 5)
        bola(m, c + V(0, .04, .16), V(.36, .12, .37), CAT, eye3, 0, G["kulit"], 7, 5)
    a, D = v[15:18], unit(v[18:21])
    m.rod(hip + B @ V(.36, .88, 0), a, .11, *k(G["kain"]), 5)
    m.rod(hip + B @ V(-.36, .88, 0), v[12:15], .11, *k(G["kain"]), 5)
    m.rod(a, a + 1.7 * D, .062, PIJAR, 0 if gaya == "sam" else 4, 4)


@lru_cache(None)
def _cetak(gaya, jenis, f, dekat):
    u = f / N_FASE
    v = _sikap_fase(jenis, u)
    if not dekat:
        return Cetakan(lambda m: _jauh(m, v, gaya))
    return Cetakan(lambda m: badan(m, v, gaya, True, (.05 * sin(2 * pi * u), -.20, -1.0) if jenis not in ("lari", "serbu") else (0, .10, -1.0), 2 * pi * u / 7, 1.0))


LAJU = dict(terbang=1.3, tumbang=.35, lari=1.75, serbu=1.75, baris=1.0, siaga=.50, tebas=.85, tusuk=.80, acung=1.1, diam=.30)


def massa(m, gaya, p, yaw, jenis, T, benih=0, s=1.05, dekat=15.0, mati=None, sela=1.9):
    """Banyak prajurit sekaligus; yang dekat kamera rinci, yang jauh sederhana. jenis: nama atau daftar nama per prajurit."""
    p = np.atleast_2d(np.asarray(p, float))
    N = len(p)
    if N == 0:
        return
    yaw = np.broadcast_to(np.asarray(yaw, float), N)
    acak = np.random.default_rng(benih).random((2, 4096))[:, :N]
    jenis = np.broadcast_to(np.asarray(jenis), N)
    jarak = np.linalg.norm(p + V(0, 1.6, 0) - m.eye, axis=1)
    ok = jarak > sela
    if mati is not None:
        ok = ok & (T < np.broadcast_to(np.asarray(mati, float), N))
    u = np.array([LAJU[j] for j in jenis]) * (.92 + .16 * acak[1]) * T + acak[0]
    fz = N_FASE * u
    f, wz = np.floor(fz).astype(int) % N_FASE, fz - np.floor(fz)
    d = jarak < dekat
    for q in set(zip(jenis[ok].tolist(), f[ok].tolist(), d[ok].tolist())):
        i = ok & (jenis == q[0]) & (f == q[1]) & (d == q[2])
        _cetak(gaya, q[0], int(q[1]), bool(q[2])).taruh(m, p[i], yaw[i], s, _cetak(gaya, q[0], (int(q[1]) + 1) % N_FASE, bool(q[2])), wz[i])


# ------------------------------------------------------------ satu petarung yang geraknya ditulis kunci demi kunci
class Pelaku:
    """jalur = [(detik, x, y, z, hadap, salto, guling)], sikap = [(detik, nama sikap)]. Kaki melangkah sendiri sesuai kecepatan."""

    def __init__(self, jalur, sikap, gaya, s=1.0, rasa=None):
        t = np.array([k[0] for k in jalur], float)
        self.t0, self.t1 = t[0], t[-1]
        self.p = PchipInterpolator(t, np.array([list(k[1:]) + [0.0] * (7 - len(k)) for k in jalur], float))
        rapi = [sikap[0]]
        for k in sikap[1:]:
            if k[0] > rapi[-1][0] + .02:
                rapi.append(k)
        self.v = _jalur(rapi) if len(rapi) > 1 else (lambda T, a=S[rapi[0][1]]: a.copy())
        self.a0, self.a1 = rapi[0][0], rapi[-1][0]
        self.gaya, self.s, self.rasa = gaya, s, rasa
        self._w = np.linspace(self.t0, self.t1, 400)
        q = self.p(self._w)
        self._jarak = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(q[:, [0, 2]], axis=0), axis=1))))

    def letak(self, T):
        return self.p(np.clip(T, self.t0, self.t1))

    def gambar(self, m, T, dasar, senjata=1.0, rasa=None, angin=(0, 0, 0)):
        q = self.letak(T)
        o = dasar + q[:3]
        if np.linalg.norm(o + V(0, 1.6, 0) - m.eye) < 1.9:
            return o, None, None
        v = np.array(self.v(np.clip(T, self.a0, self.a1)), float)
        A = rot(q[3])
        h = 1 / 60
        gerak = (self.letak(T + h) - self.letak(T - h))[:3] / (2 * h) / self.s
        lokal = A.T @ gerak
        laju = float(np.hypot(gerak[0], gerak[2]))
        v[1] += .030 * sin(5.2 * T + self.t0) * (q[1] < .1)                    # napas
        v[13] += .025 * sin(5.2 * T + self.t0 + .8)
        v[16] += .030 * sin(5.2 * T + self.t0 + .8)
        if q[1] < .12:
            w = float(np.clip((laju - .8) / 2.6, 0, 1))
            if w > 0:                                                          # melangkah ke arah gerak, bukan meluncur
                f = 2 * pi * np.interp(T, self._w, self._jarak) / (2.3 * max(1.0, self.s))
                arah = lokal[[0, 2]] / max(laju, 1e-6)
                for d, i in ((-1, 6), (1, 9)):
                    a = f + (d > 0) * pi
                    k = np.array([.17 * d + .52 * cos(a) * arah[0], .40 * max(0.0, sin(a)), .52 * cos(a) * arah[1]])
                    v[i:i + 3] = lerp(v[i:i + 3], k, w)
                v[1] += .07 * abs(sin(f)) * w
                v[3] += .16 * w * float(np.clip(lokal[2] / 5, -1, 1))
        r = rasa if rasa is not None else self.rasa(T) if callable(self.rasa) else self.rasa
        return sosok(m, T, self.gaya, o, q[3], v, self.s, q[4], q[5], senjata, r, -lokal * .16 + A.T @ np.asarray(angin, float) + V(0, -.22, -.75))


def sosok(m, T, gaya, o, yaw, v, s=1.0, salto=0.0, guling=0.0, senjata=1.0, rasa=None, hembus=(0, -.22, -.75)):
    """Gambar satu petarung di dunia. v = sikap (nama atau 21 angka). Hasil: letak, genggaman, arah pedang."""
    v = S[v].copy() if isinstance(v, str) else np.asarray(v, float)
    o = np.asarray(o, float)
    n0 = len(m.v)
    if hembus == (0, -.22, -.75):                                              # kain selalu bergoyang pelan
        a_ = 1.9 * T + .7 * float(o[0]) + .4 * float(o[2])
        hembus = (.13 * sin(a_), -.22 + .05 * sin(1.7 * a_ + 1), -.75 + .14 * sin(.8 * a_ + 2))
    a, D = KHUSUS[gaya](m, v, T, senjata, rasa or {}) if gaya in KHUSUS else badan(m, v, gaya, True, hembus, T, senjata, rasa)
    Q = rot(yaw) @ roll(guling) @ tilt(salto)
    c = V(0, 1.35, 0)
    for i in range(n0, len(m.v)):
        z = m.v[i] = np.array(m.v[i], "f4")
        z[:, :3] = s * ((z[:, :3] - c) @ Q.T + c) + o
        z[:, 3:6] = z[:, 3:6] @ Q.T
    return o, o + s * (Q @ (a - c) + c), Q @ D


# ------------------------------------------------------------ duel: serangan dan balasan ditulis sebagai daftar kejadian
JEJAK = dict(kanan=((1.8, 1.1, .3), (-1.8, -.5, 1.4)), kiri=((-1.8, 1.0, .3), (1.8, -.4, 1.4)), atas=((.1, 2.3, -.2), (0, -1.1, 2.0)), sapu=((1.9, -.7, .2), (-1.9, -1.0, 1.3)), putar=((2.0, .3, .2), (-2.0, 0, .9)))


class Duel:
    """Dua petarung. pusat = [(detik, x, z, sudut derajat, jarak)] atau (…, tinggi); kejadian = [(detik, siapa 0/1, serangan, balasan)].
    serangan: kanan kiri atas tusuk sapu tendang putar pukul pukul2 hantam. balasan: tangkis hindar lompat condong mundur kena kena_muka."""

    def __init__(self, pusat, kejadian, gaya=("ren", "kaito"), s=(1.0, 1.0), awal=(None, None), akhir=((), ()), rasa=(None, None)):
        self.kejadian, self.gaya = kejadian, gaya
        t = np.array([k[0] for k in pusat], float)
        P = PchipInterpolator(t, np.array([list(k[1:]) + [0.0] * (6 - len(k)) for k in pusat], float))
        a, b = t[0], t[-1]
        maju = [[(a, 0.0, 0.0, 0.0, 0.0)], [(a, 0.0, 0.0, 0.0, 0.0)]]           # (detik, maju, tinggi, salto, samping)
        sikap = [[(a, awal[0] or "siaga")], [(a, awal[1] or "siaga2")]]
        pusing, salto = [[], []], [[], []]
        for n, (q, i, jenis, balas) in enumerate(kejadian):
            j = 1 - i
            besok = kejadian[n + 1][0] if n + 1 < len(kejadian) else b + 1
            rapat = besok - q < .42
            x = "kanan" if jenis == "putar" else jenis
            tj = jenis.startswith("pukul") or jenis == "hantam"
            sikap[i] += [(q - .17, "a_" + x), (q - .09, "a_" + x), (q + .02, "t_" + x), (q + .11, "l_" + x)] + ([] if rapat else [(q + .34, "siaga")])
            if jenis == "putar":
                pusing[i].append(q)
            jauh = .95 if tj else .62
            maju[i] += [(q - .17, -.38 * (not tj), 0, 0, 0), (q + .02, jauh, .22 * (jenis in ("atas", "tendang")), 0, 0), (q + .14, .8 * jauh, 0, 0, 0)] + ([] if rapat else [(q + .38, 0.0, 0, 0, 0)])
            if balas == "tangkis":
                sikap[j] += [(q - .08, "tangkis"), (q + .10, "tangkis"), (q + .32, "siaga2")]
                maju[j] += [(q - .02, .05, 0, 0, 0), (q + .12, -.40, 0, 0, 0), (q + .36, 0, 0, 0, 0)]
            elif balas == "hindar":
                sikap[j] += [(q - .10, "hindar"), (q + .12, "hindar"), (q + .32, "siaga2")]
                maju[j] += [(q, .10, 0, 0, -.45), (q + .34, 0, 0, 0, 0)]
            elif balas == "lompat":
                sikap[j] += [(q - .16, "jongkok"), (q + .02, "udara"), (q + .16, "udara"), (q + .34, "jongkok"), (q + .50, "siaga")]
                maju[j] += [(q - .15, 0, 0, 0, 0), (q + .05, .05, 1.35, 0, 0), (q + .32, .05, 0, 0, 0)]
            elif balas == "condong":
                sikap[j] += [(q - .08, "condong"), (q + .10, "condong"), (q + .32, "siaga2")]
                maju[j] += [(q, -.35, 0, 0, 0), (q + .36, 0, 0, 0, 0)]
            elif balas == "mundur":
                sikap[j] += [(q - .12, "jongkok"), (q + .06, "gulung"), (q + .22, "gulung"), (q + .40, "jongkok"), (q + .60, "siaga")]
                maju[j] += [(q - .10, 0, 0, 0, 0), (q + .14, -1.0, 1.45, 0, 0), (q + .40, -1.9, 0, 0, 0), (q + .80, -1.0, 0, 0, 0)]
                salto[j].append(q)
            elif balas == "kena_muka":                                         # kepala tersentak, kaki tetap bertahan
                sikap[j] += [(q - .04, "siaga2"), (q + .05, "kena_muka"), (q + .16, "kena_muka"), (q + .38, "siaga2")]
                maju[j] += [(q, 0, 0, 0, 0), (q + .10, -.55, 0, 0, .15 * (-1) ** n), (q + .40, -.10, 0, 0, 0)]
            elif balas == "kena":
                sikap[j] += [(q - .02, "siaga"), (q + .07, "kena"), (q + .40, "kena"), (q + .62, "jongkok"), (q + .95, "siaga")]
                maju[j] += [(q, 0, 0, 0, 0), (q + .20, -2.0, 1.1, -.45, 0), (q + .52, -3.6, 0.0, -.1, 0), (q + .70, -3.7, 0, 0, 0), (q + 1.2, -1.0, 0, 0, 0)]
        for i in (0, 1):
            sikap[i] += list(akhir[i])
        self.f = []
        for i in (0, 1):
            k = sorted(maju[i], key=lambda e: e[0])
            r = [k[0]]
            for e in k[1:]:
                if e[0] > r[-1][0] + .02:
                    r.append(e)
            if r[-1][0] < b:
                r.append((b, *r[-1][1:]))
            tt, mm = np.array([e[0] for e in r]), np.array([e[1:] for e in r], float)
            M = PchipInterpolator(tt, mm)
            jalur = []
            for z in np.linspace(a, b, max(12, int((b - a) * 40))):
                x, zz, sud, jar, tg = P(z)
                sud = np.deg2rad(sud) + (pi if i else 0.0)
                d = V(sin(sud), 0, cos(sud))
                e = M(np.clip(z, tt[0], tt[-1]))
                h = V(x, 0, zz) + d * (jar / 2 - e[0]) + V(cos(sud), 0, -sin(sud)) * e[3]
                y = -2 * pi * sum(ease(q - .22, q + .12, z) for q in pusing[i])
                g = -2 * pi * sum(ease(q - .08, q + .31, z) for q in salto[i])
                jalur.append((z, h[0], tg + max(0.0, e[1]), h[2], sud + pi + y, e[2] + g, 0.0))
            self.f.append(Pelaku(jalur, sorted(sikap[i], key=lambda e: e[0]), gaya[i], s[i], rasa[i]))

    def titik(self, n):
        """Letak benturan kejadian ke-n."""
        q = self.kejadian[n][0]
        return .5 * (self.f[0].letak(q)[:3] + self.f[1].letak(q)[:3]) + V(0, 1.95, 0)

    def gambar(self, m, T, dasar, senjata=1.0, sabet=None, rasa=(None, None), lebar=.46, angin=(0, 0, 0)):
        L = [self.f[i].gambar(m, T, dasar, senjata, rasa[i], angin) for i in (0, 1)]
        w_ = [0 if g[:3] in ("ren", "sam") else 4 for g in self.gaya]
        for n, (q, i, jenis, balas) in enumerate(self.kejadian):
            if not q - .14 < T < q + .7:
                continue
            z = self.f[i].letak(q)
            A = rot(z[3] + (2 * pi if jenis == "putar" else 0))
            c = dasar + z[:3] + V(0, 1.75, 0) * self.f[i].s
            if sabet and jenis in JEJAK and senjata > .3:
                e0, e1 = JEJAK[jenis]
                sabet(m, A @ V(*e0), A @ V(*e1), c + A @ V(0, 0, .30), q - .09, q + .04, T, w_[i], lebar, .24)
            t = T - q
            if t > 0 and balas in ("tangkis", "kena", "kena_muka"):
                k = dasar + self.titik(n)
                api = senjata > .3
                for w in ((0, 4) if api and balas == "tangkis" else (w_[i],) if api else (3,)):
                    percik(m, k, t, 26, 9, 40 + n + w, w, .5, .09, 6)
                if t < .2:
                    kilau(m, k + .8 * unit(m.eye - k), (1.15 if api else .8) * (1 - t / .2), m.eye, n)
        return L


def api_warna(gaya):
    return 0 if gaya[:3] in ("ren", "sam") else 4


# ------------------------------------------------------------ biksu tua
def muka_lepas(m, c, H, T, senyum=1.0, mata=.35):
    """Kulit muka biksu sebagai topeng: pipih di belakang, tetap tersenyum."""
    n0 = len(m.v)
    _kepala(m, V(0, 0, 0), eye3, KREM)
    wajah(m, V(0, 0, 0), eye3, "biksu", T, senyum=1.25 * senyum, mata=mata, alis=.2)
    for j in range(5):
        m.rod(V(.05 * (j - 2), -.40, .34), V(.03 * (j - 2), -.86 - .08 * (2 - abs(j - 2)), .40), .045, CAT, UBAN, 6)
    for d in (-1, 1):
        q = [V(.09 * d + .22 * d * u, .17 + .05 * sin(3 * u) - .30 * max(0, u - .6), .50 - .12 * u) for u in np.linspace(0, 1, 6)]
        for x, y in zip(q, q[1:]):
            m.rod(x, y, .030, CAT, UBAN, 6)
    for i in range(n0, len(m.v)):
        z = m.v[i] = np.array(m.v[i], "f4")
        z[:, 2] = np.maximum(z[:, 2], .10 + .25 * np.minimum(0, z[:, 2]) * 0)
        z[:, :3] = z[:, :3] @ H.T + c
        z[:, 3:6] = z[:, 3:6] @ H.T


def biksu(m, T, o, yaw, s=1.0, tangan=((-.35, 1.55, .45), (.52, 1.75, .42)), toleh=0.0, tunduk=0.0, senyum=1.0, mata=.35, topi=True, tongkat=True, retak=0.0, bicara_=0.0, lepas=None):
    """Biksu berjubah kelabu, caping lebar, senyum yang tidak pernah berubah."""
    n0 = len(m.v)
    B = tilt(.10)
    putar(m, V(0, 0, 0), [.02, .74, .72, .52, .44, .40, .30, .02], [0, .02, .20, 1.10, 1.75, 2.20, 2.42, 2.44], CAT, ARANG, B, .92, .04, 25)
    putar(m, V(0, 0, 0), [.55, .57, .52, .50], [1.22, 1.26, 1.44, 1.46], CAT, BATA, B, .92, .02, 21)
    for a, b in ((V(-.34, 2.36, .18), V(.42, 1.30, .46)), (V(-.36, 2.30, -.16), V(.40, 1.24, -.42))):
        m.rod(a, b, .10, CAT, KHEKI, 8)
    H = rot(toleh) @ tilt(tunduk)
    c = V(0, 2.92, .30)
    if lepas is not None:                                                      # wajah manusianya diangkat seperti topeng
        KHUSUS["kepala_oni"](m, c + V(0, -.02, -.03), H, T, .90)
        muka_lepas(m, c + H @ np.asarray(lepas[0], float), H @ lepas[1], T, senyum, mata)
    else:
        _kepala(m, c, H, KREM)
        wajah(m, c, H, "biksu", T, senyum=1.25 * senyum, mata=mata, alis=.2, marah=0.0, buka=bicara_)
        for d in (-1, 1):                                                          # alis putih panjang
            q = [c + H @ V(.09 * d + .22 * d * u, .17 + .05 * sin(3 * u) - .30 * max(0, u - .6), .50 - .12 * u) for u in np.linspace(0, 1, 6)]
            for x, y in zip(q, q[1:]):
                m.rod(x, y, .030, CAT, UBAN, 6)
        for j in range(5):                                                         # janggut tipis
            m.rod(c + H @ V(.05 * (j - 2), -.40, .34), c + H @ V(.03 * (j - 2), -.86 - .08 * (2 - abs(j - 2)), .40), .045, CAT, UBAN, 6)
    if topi:
        putar(m, c, [.02, 1.06, 1.10, .60, .06, .02], [.14, .02, .06, .42, .74, .75], CAT, KHEKI, H @ tilt(.10), 1.0, .034, 37)
        for j in range(14):
            a = 2 * pi * j / 14
            R = H @ tilt(.10)
            m.rod(c + R @ V(1.07 * sin(a), .08, 1.07 * cos(a)), c + R @ V(.07 * sin(a), .76, .07 * cos(a)), .012, CAT, COKELAT, 4)
    for d, q in zip((-1, 1), tangan):
        q = np.asarray(q, float)
        a = V(.40 * d, 2.22, .06)
        e = .5 * (a + q) + V(.16 * d, -.22, -.05)
        putar(m, a, [.02, .16, .20, .27, .02], np.array([0, .02, .3, 1.0, 1.02]) * np.linalg.norm(q - a) * .92, CAT, ARANG, _arah(q - a), 1.0, .03, 13)
        m.ball(q, .125, CAT, KREM, n=11, m=8)
        m.ball(q, .150, 3, 0, n=11, m=8)
        if d > 0 and tongkat:                                                  # tongkat bergelang
            m.rod(q * V(1, 0, 1), q * V(1, 0, 1) + V(0, 4.1, 0), .055, CAT, BULU_TUA, 9)
            m.rod(q * V(1, 0, 1), q * V(1, 0, 1) + V(0, 4.1, 0), .085, 3, 0, 9)
            t = q * V(1, 0, 1) + V(0, 4.35, 0)
            for z in np.linspace(0, 2 * pi, 17)[:-1]:
                m.rod(t + .30 * V(sin(z), cos(z), 0), t + .30 * V(sin(z + .4), cos(z + .4), 0), .040, CAT, EMAS, 6)
            for e_ in (-1, 1):
                for z in np.linspace(0, 2 * pi, 11)[:-1]:
                    m.rod(t + V(.26 * e_, -.22 + .03 * sin(5 * T), 0) + .12 * V(sin(z), cos(z), .2), t + V(.26 * e_, -.22 + .03 * sin(5 * T), 0) + .12 * V(sin(z + .63), cos(z + .63), .2), .018, CAT, EMAS, 5)
    A = rot(yaw)
    o = np.asarray(o, float)
    for i in range(n0, len(m.v)):
        z = m.v[i] = np.array(m.v[i], "f4")
        z[:, :3] = s * z[:, :3] @ A.T + o
        z[:, 3:6] = z[:, 3:6] @ A.T
    return o + s * (A @ c), A @ H
