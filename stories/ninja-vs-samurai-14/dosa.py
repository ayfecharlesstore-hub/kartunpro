"""Tujuh dosa besar dalam wujud manusia. Tiap satu punya satu ciri yang tidak manusiawi dan pecahan mahkota yang menyala di dahi."""
from math import cos, pi, sin

import numpy as np
from raja import lembar
from ninja import (ARANG, BATA, BESI, CAT, COKELAT, EMAS, HITAM, KERTAS, KREM, KUNING, MERAH, MERAHMUDA, NAVY, PASIR_, PIJAR, RAMBUT, SAGE, UBAN, UNGU, V, bola, eye3, lerp, nyala, putar, roll, rot, tanduk, tilt, unit)
from oni import AWAN
from pejuang import KHUSUS, _anggota, _kepala, bebas, jauh_kepala, turun_muka
from tokoh import Muka, SPEC, cepak, panjang, wajah

# warna tambahan di palet (lihat palet() di salju.glsl)
MAWAR, KULIT_PUCAT, PLUM, KULIT_PERSIK, KULIT_SAWO, LILAC, MERAH_BARA, ZAITUN, TIRUS = range(46, 55)
SOMBONG, MURKA, SERAKAH, DENGKI, HAWA, RAKUS, MALAS = range(7)
NAMA = ("Pride", "Wrath", "Greed", "Envy", "Lust", "Gluttony", "Sloth")
SINAR = (7, 2, 3, 5, 1, 0, 4)                                                  # warna pijar pecahan mahkota tiap dosa
TINGGI = (1.12, 1.42, 1.0, 1.04, 1.08, 1.25, .95)


def pecahan(m, c, H, T, w, s=1.0):
    """Pecahan mahkota sang raja di dahi: ruas duri hitam dengan inti menyala."""
    tanduk(m, c, H @ unit(V(0, 1, .30)), H @ V(0, .2, 0), .30 * s, .105 * s, HITAM_K, 6, 5, .018 * s)
    for d in (-1, 1):
        tanduk(m, c + H @ V(.05 * d, -.01, .01) * s, H @ unit(V(.55 * d, .8, .3)), V(0, 0, 0), .17 * s, .06 * s, HITAM_K, 5, 5, .012 * s)
    a, b = c + H @ V(0, .02, .08) * s, c + H @ V(0, .20, .12) * s
    m.rod(a, b, .040 * s, PIJAR, w, 7)
    m.ball(a, .055 * s * (1 + .15 * sin(7 * T)), PIJAR, w, n=9, m=7)
    m.ball(a + H @ V(0, 0, .02) * s, .030 * s, PIJAR, 7, n=7, m=5)


def _rambut_api(m, c, H, T, warna=0, k=1.0):
    for j in range(11):
        a = 2 * pi * j / 11
        nyala(m, c + H @ V(.34 * sin(a), .30 + .10 * cos(a) ** 2, .30 * cos(a) - .06), .40 + .07 * sin(7 * T + 2 * j), T, j, condong=tuple(H @ V(.3 * sin(a), .5, -.4)), warna=warna)


def _jubah(m, P, warna, bawah=.52, atas=.36, L=1.02, T=0.0, B=eye3, lipit=0, tepi=None, n=33, d=.86):
    """Rok atau jubah panjang berbentuk lonceng dengan lipatan."""
    a = np.linspace(0, 2 * pi, n)
    h = np.linspace(0, 1, 8)
    q = np.zeros((8, n, 3))
    for i, t in enumerate(h):
        R = lerp(atas, bawah, t ** 1.4) * (1 + (.05 * t * np.sin(lipit * a) if lipit else 0))
        goy = .05 * t * t * np.sin(2.6 * T + 2 * a)
        q[i] = np.stack([R * np.sin(a), 0 * a + .12 - L * t, d * R * np.cos(a) + goy], 1)
    p = np.array([[P(*x) for x in y] for y in q])
    from tokoh import normals
    N = normals(p)
    if (N[4] * (p[4] - P(0, .12 - L * h[4], 0))).sum() < 0:
        p, N = p[:, ::-1], normals(p[:, ::-1])
    m.add(p, CAT, warna, N)
    m.add(p + .030 * N, 3, n=N)
    if tepi is not None:
        for x, y in zip(p[-1], p[-1][1:]):
            m.rod(x, y, .040, CAT, tepi, 6)


def badan_dosa(j):
    def gambar(m, v, T, senjata=1.0, r=None):
        r = dict(r or {})
        hitam_ = r.pop("malaikat", 0)                                           # Pride: 1 = malaikat hitam
        KN, EM = (ARANG, 18) if hitam_ else (KERTAS, EMAS)
        api_ = r.pop("api", 1.0)                                               # Wrath: 1 = menyala, 0 = padam menjadi batu
        g = .036
        u_ = r.pop("tunduk", 0.0)
        toleh = r.pop("toleh", 0.0)
        rig = r.pop("_rig", None)
        bebas_ = r.pop("mahkota", False)
        polos_ = r.pop("polos", False)                                         # Pride tanpa mahkota
        perut = r.pop("perut", None)
        mkt = r.pop("mkt", 0.0)                                                # mahkota miring sesudah terhantam
        hip = np.array(v[0:3], float)
        B = rot(v[5] * .45) @ roll(v[4]) @ tilt(v[3])
        D_ = B @ rot(v[5] * .55)
        if rig:
            B, D_ = rig["B"], rig["D"]
        P = lambda x, y, z: hip + B @ V(x, y, z)
        bd = lambda x, y, z: hip + D_ @ V(x, y, z)
        H = rot(v[5] * .15) @ roll(v[4] * .4) @ tilt(np.clip(v[3], -.8, .8) * .45) @ rot(toleh) @ tilt(u_)
        if rig:
            H = rig["H"] @ rot(toleh) @ tilt(u_)
        kulit = (KULIT_PERSIK, MERAH_BARA, KULIT_SAWO, KULIT_PUCAT, KULIT_PERSIK, KULIT_SAWO, KULIT_PUCAT)[j]
        if j == MURKA and api_ < .66:
            kulit = BATA if api_ > .33 else 29
        lebar = (.38, .56, .40, .32, .30, .64, .34)[j]                         # jarak pundak
        tg_leher = (1.18, 1.26, 1.14, 1.16, 1.18, 1.20, 1.08)[j]
        c = P(0, tg_leher, .02) + H @ V(0, .36, .05)
        L_l, R_l = ((.56, .100), (.62, .175), (.55, .110), (.62, .070), (.56, .078), (.58, .180), (.54, .090))[j]
        baju = ((CAT, KN), (CAT, kulit), (CAT, EMAS), (CAT, TIRUS), (CAT, MAWAR), (CAT, COKELAT), (CAT, LILAC))[j]
        m.rod(P(0, 1.0, 0), c + H @ V(0, -.40, -.02), .13 if j != MURKA else .20, CAT, kulit, 9)

        if j in (MURKA, RAKUS):                                                # kaki yang terlihat
            for d, k in ((-1, v[6:9]), (1, v[9:12])):
                k, lutut = _anggota(m, P(.20 * d, 0, 0), np.array(k, float) * V(1.25, 1, 1) + V(0, .10, 0), rig["lutut"][d] if rig else V(.3 * d, .25, 1.0), .74, .20 if j == MURKA else .23, (CAT, ARANG if j == MURKA else PLUM), True)
                bola(m, k + V(0, -.02, .10), V(.16, .11, .26), CAT, rig["telapak"][d] if rig else eye3, .026, HITAM_K if j == MURKA else COKELAT, 11, 8)

        if j == SOMBONG:                                                       # bangsawan putih emas, jubah panjang, dagu terangkat
            _jubah(m, P, KN, .58, .36, 1.06, T, B, 9, EMAS)
            putar(m, hip, [.36, .40, .43, .30, .02], [.0, .44, .88, 1.12, 1.14], CAT, KN, D_, .80, g, 23)
            putar(m, hip, [.38, .43, .43, .38], [.10, .14, .28, .32], CAT, EM, B, .84, .018, 21)
            for d in (-1, 1):
                bola(m, bd(.40 * d, 1.00, 0), V(.21, .13, .23), CAT, D_ @ roll(-.3 * d), .024, EMAS, 15, 9)
                m.rod(bd(.07 * d, 1.06, .31), bd(.16 * d, .30, .36), .034, CAT, EMAS, 7)
            w, h = np.meshgrid(np.linspace(-1, 1, 11), np.linspace(0, 1, 9))   # mantel emas menjuntai
            q = np.array([[bd(.42 * a * (1 + .35 * b), 1.06 - .02 * a * a, -.24) + B @ V(0, -2.02 * b, -.16 * b - .10 * b * sin(2.2 * T + 2 * a) - .30 * b * b) for a, b in zip(x, y)] for x, y in zip(w, h)])
            lembar(m, q, CAT, PLUM if hitam_ else EMAS)
            bola(m, bd(0, .98, .36), V(.07, .09, .04), PIJAR, D_, .016, 2 if hitam_ else 7, 11, 8)
        elif j == MURKA:                                                       # prajurit raksasa berkulit retak menyala
            putar(m, hip, [.02, .40, .44, .36], [-.12, -.05, .16, .36], CAT, ARANG, B, .84, g, 21)
            putar(m, hip, [.36, .46, .62, .60, .34, .02], [.34, .54, .90, 1.10, 1.24, 1.26], CAT, kulit, D_, .72, g, 25)
            putar(m, hip, [.43, .48, .43], [.10, .19, .28], CAT, EMAS, B, .88, .02, 21)
            for d in (-1, 1):
                bola(m, bd(.22 * d, .94, .30), V(.24, .19, .14), CAT, D_, .022, kulit, 15, 9)
                bola(m, bd(.60 * d, 1.10, -.02), V(.27, .24, .27), CAT, D_, .03, ARANG, 17, 11)
                for i in range(3):
                    tanduk(m, bd((.52 + .13 * i) * d, 1.30 - .06 * i, -.02), D_ @ unit(V((.2 + .3 * i) * d, 1, 0)), V(0, 0, 0), .34, .070, KREM, 5, 7, .014)
            for q in (((-.30, 1.10, .40), (-.12, .92, .47), (-.20, .74, .42), (-.05, .52, .37)), ((.34, 1.04, .38), (.20, .86, .45), (.26, .66, .39)), ((-.42, .82, .30), (-.30, .64, .36), (-.34, .46, .30)), ((.05, 1.12, .42), (.02, .96, .46), (.10, .80, .43))):
                for x, y in zip(q, q[1:]):                                     # retakan lava di dada
                    m.rod(bd(*x), bd(*y), .026 * (1 + .2 * sin(5 * T) * (api_ > .1)), PIJAR if api_ > .1 else HITAM, 0, 6)
        elif j == SERAKAH:                                                     # saudagar berjubah emas, cincin di semua jari
            _jubah(m, P, EMAS, .66, .44, 1.04, T, B, 7, UNGU)
            putar(m, hip, [.42, .52, .54, .40, .02], [.0, .30, .72, 1.08, 1.10], CAT, EMAS, D_, .90, g, 23)
            putar(m, hip, [.44, .53, .53, .46], [.10, .15, .32, .37], CAT, UNGU, B, .92, .018, 21)
            for i in range(13):                                                # kalung koin
                a = -1.35 + 2.7 * i / 12
                p = bd(.40 * sin(a), 1.02 - .34 * cos(a) ** 2, .02 + .46 * max(.3, cos(a)))
                bola(m, p, V(.085, .085, .03), CAT, D_ @ rot(a * .7), .014, KUNING, 11, 7)
            bola(m, bd(0, .62, .50), V(.13, .13, .05), PIJAR, D_, .02, 3, 13, 9)
            putar(m, bd(0, 1.06, 0), [.30, .40, .42, .30], [-.10, -.04, .04, .08], CAT, UNGU, D_, .9, .02, 21)
        elif j == DENGKI:                                                      # kurus, kain compang-camping, wajah topeng polos
            _jubah(m, P, TIRUS, .42, .26, 1.06, T, B, 5)
            putar(m, hip, [.26, .28, .33, .24, .02], [.0, .40, .84, 1.10, 1.12], CAT, TIRUS, D_, .78, g, 21)
            for i in range(9):                                                 # sobekan kain dan tangan-tangan kecil yang menggapai
                a = 2 * pi * i / 9 + .3
                x = P(.40 * sin(a), -.72, .34 * cos(a))
                tanduk(m, x, unit(V(.35 * sin(a), -1, .35 * cos(a))), V(.2 * sin(3 * T + i), 0, .2 * cos(3 * T + i)), .42, .10, ZAITUN if i % 2 else TIRUS, 6, 6, .014)
            putar(m, bd(0, 1.04, 0), [.34, .37, .26, .20], [-.14, -.04, .10, .20], CAT, ZAITUN, D_, .9, .02, 19)
        elif j == HAWA:                                                        # ratu bergaun mawar tua yang anggun dan tertutup
            _jubah(m, P, MAWAR, .62, .27, 1.08, T, B, 11, PLUM)
            putar(m, hip, [.28, .25, .35, .33, .20, .02], [.0, .28, .78, .98, 1.14, 1.15], CAT, MAWAR, D_, .80, g, 23)
            putar(m, hip, [.27, .28, .27], [.20, .27, .34], CAT, PLUM, B, .84, .016, 19)
            putar(m, bd(0, 1.06, -.04), [.24, .34, .46], [-.02, .10, .30], CAT, PLUM, D_ @ tilt(-.35), .9, .018, 25)                                # kerah tinggi
            for d in (-1, 1):
                bola(m, bd(.32 * d, 1.02, 0), V(.17, .13, .17), CAT, D_, .02, MAWAR, 13, 9)
            bola(m, bd(0, .96, .31), V(.06, .08, .04), PIJAR, D_, .014, 1, 11, 8)
            for i in range(7):                                                 # kelopak cahaya mimpi mengitari
                a = 2 * pi * i / 7 + .9 * T
                m.ball(P(.86 * sin(a), .30 + .5 * sin(1.3 * T + 2 * i), .86 * cos(a)), .045, PIJAR, 1, n=7, m=5)
        elif j == RAKUS:                                                       # sangat besar, mulut kedua di perut
            putar(m, hip, [.02, .58, .78, .80, .66, .42, .02], [-.20, -.10, .18, .52, .92, 1.18, 1.20], CAT, kulit, D_, .92, g, 31)
            for d in (-1, 1):                                                  # rompi terbuka
                q = np.array([[bd(*(V((.88 - .05 * (y > .8) * 4 * (y - .8)) * sin(a) * d, y, .84 * cos(a)) * (1.0 if y < .7 else 1 - .55 * (y - .7)))) for a in np.linspace(.75, 2.9, 8)] for y in np.linspace(.12, 1.08, 6)])
                lembar(m, q if d > 0 else q[:, ::-1], CAT, PLUM)
            w = .5 + .5 * sin(2.4 * T + .5) if perut is None else perut
            cy, ry = .40, .10 + .17 * w
            t = np.linspace(-1, 1, 15)
            K = lambda x, y: bd(.46 * x, y + .10 * x * x, .765 - .20 * x * x - .30 * (y - .40) ** 2)
            a_, b_ = [K(x, cy + ry * (1 - x * x) ** .5) for x in t], [K(x, cy - ry * (1 - x * x) ** .5) for x in t]
            for p, q, p2, q2 in zip(a_, b_, a_[1:], b_[1:]):
                e = .5 * float(np.linalg.norm(p - q))
                m.rod(.5 * (p + q), .5 * (p2 + q2), e + .050, HITAM, 0, 8)
                m.rod(.5 * (p + q) + D_ @ V(0, 0, .05), .5 * (p2 + q2) + D_ @ V(0, 0, .05), e + .012, CAT, MERAH_BARA, 8)
            for i in range(1, 14):                                             # gigi
                if ry * (1 - t[i] ** 2) ** .5 > .05:
                    e = D_ @ V(0, 0, 1)
                    tanduk(m, a_[i] + .06 * e, D_ @ V(0, -1, .25), V(0, 0, 0), .075 + .55 * ry * (1 - t[i] ** 2), .042, KERTAS, 4, 6, .008)
                    tanduk(m, b_[i] + .06 * e, D_ @ V(0, 1, .25), V(0, 0, 0), .060 + .45 * ry * (1 - t[i] ** 2), .042, KERTAS, 4, 6, .008)
            bola(m, bd(.10 * sin(2 * T), cy - .5 * ry, .80), V(.17, .06, .10), CAT, D_, .012, MERAHMUDA, 13, 8)
        else:                                                                  # pemuda mengantuk di atas bantal awan
            _jubah(m, P, LILAC, .48, .30, .92, T, B, 7)
            putar(m, hip, [.30, .34, .37, .27, .02], [.0, .36, .76, 1.02, 1.04], CAT, LILAC, D_, .84, g, 21)
            for i in range(4):
                bola(m, bd(0, .86 - .20 * i, .335 + .01 * i), V(.035, .035, .025), CAT, D_, .008, KERTAS, 9, 6)

        # ---- kepala
        _kepala(m, c, H, (HITAM_K if r.get('lepas') else KERTAS) if j == DENGKI else kulit)
        if j == SOMBONG:
            wajah(m, c, H, "lin", T, **{**dict(senyum=.12, mata=.60, marah=.70, alis=.4), **r})
            panjang(m, c, H, UBAN if hitam_ else KUNING)
            HK = H @ roll(mkt)
            ck = c + H @ V(-.26 * mkt, -.04 * abs(mkt), 0)
            if not polos_:
                putar(m, ck + HK @ V(0, .36, 0), [.40, .43, .42], [-.02, .02, .16], CAT, EMAS, HK, .95, .018, 25)
            for i in range(0 if polos_ else 9):
                a = 2 * pi * i / 9
                tanduk(m, ck + HK @ V(.41 * sin(a), .50, .39 * cos(a)), HK @ unit(V(.16 * sin(a), 1, .16 * cos(a))), V(0, 0, 0), .26 + .10 * (cos(a) > .9), .062, EMAS, 4, 6, .012)
        elif j == MURKA:
            r.setdefault("buka", .35)
            wajah(m, c, H, "guru", T, **{**dict(senyum=-.7, mata=.8, marah=1.0), **r})
            for d in (-1, 1):
                bola(m, c + H @ V(.158 * d, .0, .470), V(.085, .045 * min(1, r.get("mata", 1.0) / .3), .04), PIJAR if api_ > .1 else HITAM, H @ roll(.35 * d), .012, 0, 13, 7)
            for q in (((-.30, .22, .38), (-.24, .06, .44), (-.32, -.12, .40)), ((.12, .34, .38), (.20, .20, .42), (.32, .12, .37)), ((.22, -.14, .42), (.30, -.28, .36))):
                for x, y in zip(q, q[1:]):
                    m.rod(c + H @ V(*x), c + H @ V(*y), .020, PIJAR if api_ > .1 else HITAM, 0, 6)
            if api_ > .04:
                _rambut_api(m, c, H, T, 0, api_)
        elif j == SERAKAH:
            wajah(m, c, H, "guru", T, **{**dict(senyum=.8, mata=1.0, marah=.55), **r})
            for d in (-1, 1):                                                  # mata berbentuk koin emas
                bola(m, c + H @ V(.155 * d, -.005, .478), V(.112, .112, .03), CAT, H @ rot(.25 * d), .016, KUNING, 19, 9)
                bola(m, c + H @ V(.158 * d, -.005, .500), V(.080, .080, .02), CAT, H @ rot(.25 * d), .008, EMAS, 17, 7)
                m.rod(c + H @ V(.162 * d, -.050, .530), c + H @ V(.162 * d, .042, .530), .016, HITAM, 0, 6)
            for d in (-1, 1):                                                  # kumis melingkar
                q = [c + H @ V((.03 + .26 * t) * d, -.13 - .05 * sin(pi * t) + .10 * t ** 3, .50 - .13 * t) for t in np.linspace(0, 1, 7)]
                for x, y in zip(q, q[1:]):
                    m.rod(x, y, .026, CAT, HITAM_K, 7)
            putar(m, c + H @ V(0, .20, -.02), [.50, .56, .54, .40, .16, .02], [0, .07, .20, .36, .46, .48], CAT, UNGU, H, .98, .024, 29)              # serban
            for i in range(4):
                m.rod(c + H @ V(-.50, .24 + .06 * i, .16), c + H @ V(.50, .34 + .05 * i, .16 + .02 * i), .034, CAT, EMAS, 7) if i in (1,) else None
        elif j == DENGKI:                                                      # topeng polos tanpa mulut, dua celah hijau yang iri
            if r.get("lepas"):                                                 # topengnya pecah: di baliknya tidak ada wajah
                bola(m, c + H @ V(0, -.02, .08), V(.43, .50, .41), CAT, H, .028, HITAM_K, 25, 17)
                for d in (-1, 1):
                    bola(m, c + H @ V(.15 * d, .03, .475), V(.050, .060 * r.get("mata", 1.0), .03), PIJAR, H, 0, 5, 11, 7)
                panjang(m, c, H, HITAM_K)
            else:
                bola(m, c + H @ V(0, -.02, .10), V(.445, .52, .43), CAT, H, .028, KERTAS, 25, 17)
            for d in (-1, 1) if not r.get("lepas") else ():
                q = [c + H @ V((.07 + .19 * t) * d, .02 + .075 * t - .05 * sin(pi * t), .525 - .10 * t * t) for t in np.linspace(0, 1, 6)]
                for x, y in zip(q, q[1:]):
                    m.rod(x, y, .046, HITAM, 0, 7)
                m.ball(c + H @ V((.155 + .02 * sin(1.3 * T)) * d, .035, .535), .032, PIJAR, 5, n=9, m=7)
            for q in (((.10, .40, .44), (.04, .22, .52), (.10, .08, .53)), ((-.22, -.20, .47), (-.14, -.34, .43))) if not r.get("lepas") else ():
                for x, y in zip(q, q[1:]):
                    m.rod(c + H @ V(*x), c + H @ V(*y), .013, HITAM, 0, 5)
            putar(m, c + H @ V(0, -.42, -.12), [.36, .52, .57, .56, .44, .20, .02], [0, .10, .36, .60, .86, 1.04, 1.10], CAT, ZAITUN, H @ tilt(-.22), 1.0, .024, 27) if False else None
            panjang(m, c, H, HITAM_K)
        elif j == HAWA:
            wajah(m, c, H, "lin", T, **{**dict(senyum=.45, mata=.72, marah=.45, alis=.4), **r})
            for d in (-1, 1):                                                  # mata mimpi: dua cincin merah muda
                for rr, w, z in ((.088, 1, .462), (.052, 7, .480), (.026, 1, .494)):
                    bola(m, c + H @ V(.155 * d, -.005, z), V(rr, rr * .8, .03), PIJAR, H, .010 if rr > .08 else 0, w, 15, 9)
            panjang(m, c, H, PLUM)
            for i in range(7):                                                 # tiara duri
                a = -1.2 + 2.4 * i / 6
                tanduk(m, c + H @ V(.44 * sin(a), .36, .36 * cos(a)), H @ unit(V(.4 * sin(a), 1, .2)), V(0, 0, 0), .20 + .16 * cos(a) ** 2, .040, HITAM_K, 5, 6, .010)
            for d in (-1, 1):
                q = [c + H @ V(.42 * d + .05 * sin(3 * t + T) * d, -.20 - .95 * t, -.12 + .10 * t) for t in np.linspace(0, 1, 6)]
                for i, (x, y) in enumerate(zip(q, q[1:])):
                    m.rod(x, y, .12 - .016 * i, CAT, PLUM, 9)
                    m.rod(x, y, .15 - .016 * i, 3, 0, 9)
        elif j == RAKUS:
            wajah(m, c, H, "guru", T, **{**dict(senyum=.35, mata=.62, marah=.85, tawa=0), **r})
            bola(m, c + H @ V(0, -.36, .12), V(.40, .18, .32), CAT, H, .024, kulit, 19, 11)
            cepak(m, c, H, HITAM_K)
            bola(m, c + H @ V(0, .60, -.10), V(.15, .17, .15), CAT, H, .022, HITAM_K, 13, 9)
        else:
            wajah(m, c, H, "lin", T, **{**dict(senyum=.1, mata=.24, sedih=.35), **r})
            cepak(m, c, H, UBAN)
            for i in range(6):
                a = -1.4 + .56 * i
                tanduk(m, c + H @ V(.36 * sin(a), .40, .30 * cos(a)), H @ unit(V(.9 * sin(a), .35, .7 * cos(a))), H @ V(0, -.7, 0), .34, .085, UBAN, 6, 7, .014)
        if j in (SOMBONG, RAKUS, MALAS) and r.get("mata", 1.0) > .12:                # bola mata menyala dengan warna dosanya
            for d in (-1, 1):
                bola(m, c + H @ V(.152 * d, -.012, .478), V(.046, .046 if j != MALAS else .020, .03), PIJAR, H, .008, SINAR[j] if j != SOMBONG else 2 if hitam_ else 3, 11, 7)
        pecahan(m, c + H @ V(0, .23 if j != SERAKAH else .30, .47 if j not in (DENGKI, SERAKAH) else .54), H, T, SINAR[j], 1.0)

        # ---- lengan
        tg = []
        if j == 0 and senjata > 0:
            z_ = turun_muka(v[15:18], v[18:21], c, H, .52, 2.35) - v[15:18]
            v = v.copy()
            if np.linalg.norm(v[12:15] - v[15:18]) < .6:
                v[12:15] += z_
            v[15:18] += z_
        for d, q in ((-1, v[12:15]), (1, v[15:18])):
            a = hip + D_ @ V(lebar * d, tg_leher - .24, 0)
            q = np.array(q, float) + (1.10 * D_ @ V((lebar - .38) * d, tg_leher - 1.14, 0) if rig else 0)
            if j == 0 and not bebas_:
                if d > 0:                                                          # tangan pedang di luar badan; tangan kiri boleh di punggung
                    q = jauh_kepala(jauh_kepala(q, P(0, .2, 0), .56, a, L_l), P(0, .75, 0), .60, a, L_l)
                q = jauh_kepala(q, c, .70, a, L_l)
            q, siku = _anggota(m, a, q, rig["siku"][d] if rig else V(.55 * d, -.75, -.35), L_l, R_l, baju, True, (CAT, kulit) if j in (MURKA, RAKUS) else baju)
            if j in (SOMBONG, SERAKAH, HAWA, MALAS):                           # lengan jubah lebar
                u = unit(q - siku)
                x = unit(np.cross(u, V(0, 0, 1)) + 1e-6)
                putar(m, siku, [.10, .15, .22 if j != HAWA else .26, .20], [-.08, .10, .44, .46], CAT, baju[1], np.column_stack((x, u, np.cross(x, u))), .85, .02, 15)
            k = .125 if j not in (MURKA, RAKUS) else .19
            m.ball(q, k, CAT, KULIT_PUCAT if j == DENGKI else kulit, n=11, m=8)
            m.ball(q, k + .025, 3, 0, n=11, m=8)
            if j == MURKA:
                if api_ > .04:
                    nyala(m, q + V(0, .05, 0), (.34 + .06 * sin(9 * T + d)) * api_, T, 3 + d, warna=0)
            if j == DENGKI:                                                    # jari panjang
                for i in range(3):
                    tanduk(m, q, unit(unit(q - siku) + .35 * V((i - 1), 0, .4)), V(0, 0, 0), .34, .034, KULIT_PUCAT, 4, 6, .010)
            if j == SERAKAH:
                for i in range(3):
                    bola(m, q + .11 * V(cos(2 * i), sin(2 * i), .5), V(.04, .04, .04), CAT, eye3, .008, KUNING, 7, 5)
            tg.append(q)
        if j == MALAS:                                                         # bantal awan yang melayang di bawahnya
            for i in range(9):
                a = 2 * pi * i / 9
                bola(m, P(.62 * sin(a), -.42 + .05 * sin(1.7 * T + i), .52 * cos(a) - .05), V(.42, .26, .38), CAT, eye3, .024, KERTAS if i % 2 else UBAN, 15, 10)
            bola(m, P(0, -.34, -.05), V(.72, .24, .60), CAT, eye3, .02, KERTAS, 19, 11)
        if j == SERAKAH:
            for i in range(6):                                                 # koin melayang
                a = 2 * pi * i / 6 + 1.3 * T
                bola(m, P(.95 * sin(a), .25 + .35 * sin(1.7 * T + i), .95 * cos(a)), V(.095, .095, .028), CAT, rot(3 * T + i), .014, KUNING, 11, 6)
        D = unit(np.array(v[18:21], float))
        if j == 0:                                                             # pedang Pride menjauh dari kepala dan badannya sendiri
            D = bebas(tg[1], D, 2.35, .5, [(c, .64), (P(0, .75, 0), .50), (P(0, .2, 0), .44)])
        return tg[1], D
    return gambar


HITAM_K = PLUM
for _j in range(7):
    KHUSUS[f"dosa{_j}"] = badan_dosa(_j)
__all__ = ["SOMBONG", "MURKA", "SERAKAH", "DENGKI", "HAWA", "RAKUS", "MALAS", "NAMA", "SINAR", "TINGGI", "MAWAR", "KULIT_PUCAT", "PLUM", "KULIT_PERSIK", "KULIT_SAWO", "LILAC", "MERAH_BARA", "ZAITUN", "TIRUS", "pecahan"]
