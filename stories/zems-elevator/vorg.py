"""Raja Vorg (cerita ini saja): raja iblis merah bertanduk besar, mahkota kecil, baju zirah hitam emas, jubah anggur berlapis emas."""
from math import cos, pi, sin

import numpy as np
import tokoh as K
from engine.core import V, ease, eye3, lerp, normals, roll, rot, tilt, unit
from tetap import DIAM, KULIT as KULIT_T, SKALA, juntai, lembar
from tokoh import CAT, HITAM, bola, muka, polos, putar, tabung

KULIT_V, KULIT_V2, ZIRAH_V, EMAS_V, TANDUK_V, JUBAH_V, LAPIS_V, RAMBUT_V, PERMATA = 44, 46, 83, 2, 79, 75, 33, 21, 5
K.SPEC["vorg"] = polos("Vorg", "#e8333a", "#3d4266", "#3d4266", "#b01c34", 1.08)
K.PAKAIAN["vorg"] = ((CAT, ZIRAH_V), (.34, CAT, ZIRAH_V), ("celana", .80, CAT, 69), None)
K.LENGAN_KULIT["vorg"] = KULIT_V
SV = 1.60
SKALA["vorg"] = SV
KULIT_T["vorg"] = (CAT, KULIT_V)
DIAM["vorg"] = dict(ka=(-.74, 1.36, .24), ki=(.74, 1.36, .24))
MAHKOTA = [True]                                                               # False saat mahkotanya terlepas
TANDUK_TEKAN = [0.0]                                                           # tanduk menyentuh langit-langit
_dandan, _wajah = K.dandan, K.wajah


def mahkota(m, c, H, s=1.0):
    """Mahkota emas kecil bermata hijau; c = pusat alas."""
    a = np.linspace(0, 2 * pi, 41)
    h = .10 + .15 * np.abs(np.cos(2.5 * a)) ** 1.5
    for r, arah in ((.235, 1), (.205, -1)):
        q = np.stack([np.stack((r * np.sin(a) * (1 + .12 * u), u * h, r * np.cos(a) * (1 + .12 * u)), 1) for u in (0, .5, 1)])
        q = q if arah > 0 else q[:, ::-1]
        p = s * q @ H.T + c
        n = normals(p)
        m.add(p, CAT, EMAS_V, n, q)
        if arah > 0:
            m.add(p + .020 * s * n, 3, n=n)
    for j in range(5):
        b = 2 * pi * j / 5
        bola(m, c + s * H @ V(.262 * sin(b), .27, .262 * cos(b)), .036 * s, CAT, H, .012, EMAS_V, 9, 7)
        bola(m, c + s * H @ V(.240 * sin(b), .07, .240 * cos(b)), V(.036, .036, .018) * s, CAT, H @ rot(b), .010, PERMATA, 9, 7)


def dandan(m, T, nama, o, yaw, k, H, B, tangan, duduk, baju_=None):
    _dandan(m, T, nama, o, yaw, k, H, B, tangan, duduk, baju_)
    if nama != "vorg":
        return
    A = rot(yaw)
    hip = k - B @ V(0, 1.49, .082)
    bd = lambda x, y, z: hip + B @ V(x, y, z)
    for d, (foot, toe) in zip((-1, 1), m.soles[-2:]):                          # sepatu zirah
        f = unit(toe - foot)
        x_ = unit(np.cross(V(0, 1, 0) if abs(f[1]) < .95 else V(0, 0, 1), f))
        Q = np.column_stack((x_, np.cross(f, x_), f))
        c = (foot + toe) / 2
        a, b = bd(d * .144, .06, 0), foot + V(0, .041, 0)
        lk = A @ V(.033 * d, 0, .081 + max(0.0, 1.36 - np.linalg.norm(a - b)) * .59)
        tabung(m, a, lk, b, .52, 1.0, .180, .150, CAT, ZIRAH_V, .018)
        tabung(m, a, lk, b, .50, .58, .195, .195, CAT, EMAS_V, .014)
        bola(m, c + Q @ V(0, .10, .02), V(.145, .115, .235), CAT, Q, .018, ZIRAH_V, 17, 11)
        bola(m, c + Q @ V(0, .09, .20), V(.100, .075, .080), CAT, Q, .014, EMAS_V, 13, 9)
    bola(m, bd(0, .66, .02), V(.560, .520, .430), CAT, B, .024, ZIRAH_V, 31, 21)
    zb = lambda x, y: .02 + .43 * np.sqrt(max(0.0, 1 - (x / .56) ** 2 - ((y - .66) / .52) ** 2))
    for L in ([(-.42, .92), (-.22, .70), (0, .60), (.22, .70), (.42, .92)], [(-.38, .62), (-.20, .44), (0, .36), (.20, .44), (.38, .62)]):
        t = np.linspace(0, 1, 15)
        x, y = np.interp(t, np.linspace(0, 1, 5), [a for a, _ in L]), np.interp(t, np.linspace(0, 1, 5), [b for _, b in L])
        juntai(m, [bd(a, b, zb(a, b) + .02) for a, b in zip(x, y)], .030 * np.ones(15), CAT, EMAS_V, .012, 1, 8)
    bola(m, bd(0, .78, zb(0, .78) + .03), V(.105, .125, .050), CAT, B, .016, EMAS_V, 17, 11)
    bola(m, bd(0, .78, zb(0, .78) + .065), V(.070, .088, .045), CAT, B, .008, PERMATA, 17, 11)
    putar(m, hip, [.44, .475, .475, .44], [.05, .07, .20, .22], CAT, 69, B, .88, .018)                       # sabuk dan gesper tengkorak
    bola(m, bd(0, .145, .435), V(.115, .100, .050), CAT, B, .016, EMAS_V, 15, 9)
    t = np.linspace(0, 1, 7)[:, None]                                          # rok zirah
    a = np.linspace(0, 2 * pi, 41)[None]
    r = .45 + .09 * t
    q = np.stack((r * np.sin(a), np.broadcast_to(.07 - (.34 + .05 * np.cos(8 * a)) * t, (7, 41)), .92 * r * np.cos(a)), 2) + (t[..., None] ** 2) * K.SERET[0]
    p = np.array([hip + lerp(q[i] @ B.T, q[i] @ A.T, .5 * w) for i, w in enumerate(t[:, 0])])
    lembar(m, p, (CAT, ZIRAH_V), (CAT, 69), .020, arah=np.broadcast_to(p - hip, p.shape) * V(1, 0, 1))
    s = np.linspace(0, 1, 11)[:, None]                                          # jubah
    b = np.linspace(-1.25, 1.25, 29)[None]
    r = .50 + .20 * s + .035 * np.sin(6 * b + 1.3 * T) * s
    q = np.stack((r * np.sin(b) * 1.14, 1.10 - 2.02 * s + 0 * b, -.86 * r * np.cos(b) - .05), 2) + (s[..., None] ** 2) * (2.0 * K.SERET[0])
    p = np.array([hip + lerp(q[i] @ B.T, q[i] @ A.T, .6 * w) for i, w in enumerate(s[:, 0])])
    lembar(m, p, (CAT, JUBAH_V), (CAT, LAPIS_V), .022, arah=np.broadcast_to(B @ V(0, 0, -1), p.shape))
    for i, d in enumerate((-1, 1)):
        sh = bd(K.W * .92 * d, .872, .034)
        for j, (x, y, r_) in enumerate(((.50, .96, V(.285, .190, .280)), (.56, 1.07, V(.215, .150, .215)))):                    # bahu zirah bertingkat
            bola(m, bd(x * d, y, .01), r_, CAT, B @ roll(-.35 * d), .022, (ZIRAH_V, EMAS_V)[j], 21, 13)
        c, e = bd(.64 * d, 1.14, .01), B @ unit(V(.80 * d, .70, 0))
        juntai(m, [c + e * x * .30 + B @ V(-.10 * d * x * x, .10 * x * x, 0) for x in np.linspace(0, 1, 6)], .070 * np.array([1, .95, .8, .6, .35, .04]), CAT, TANDUK_V, .016, 1.0, 11)
        tg = tangan[i]
        l = K.siku(B, d, tg, hip)
        tabung(m, sh, l, tg, .10, .60, .135, .112, CAT, KULIT_V, .016)
        tabung(m, sh, l, tg, .56, .93, .130, .112, CAT, ZIRAH_V, .016)
        for u_ in (.58, .90):
            tabung(m, sh, l, tg, u_ - .025, u_ + .025, .140, .124, CAT, EMAS_V, .010)
    kepala(m, k, H, T)


def kepala(m, k, H, T):
    P = lambda x, y, z: k + H @ V(x, y, z)
    a = np.linspace(0, 2 * pi, 49)[None]                                       # rambut hitam licin ke belakang, garis dahi runcing
    t = np.linspace(0, 1, 13)[:, None]
    dpn = np.clip(np.cos(a), 0, 1)
    y0 = -.34 + .70 * dpn ** .8 - .17 * np.clip(1 - np.abs(np.sin(a)) / .30, 0, 1) * (np.cos(a) > 0)
    y = y0 + (.585 - y0) * np.sin(t * pi / 2)
    r = .560 * np.sqrt(np.maximum(1 - np.clip((y - .0) / .585, -.99, .9999) ** 2, 0)) + .010
    q = np.stack((r * np.sin(a), y, r * np.cos(a)), 2)
    p = q @ H.T + k
    n = normals(p)
    m.add(p, CAT, RAMBUT_V, n, q)
    m.add(p + .022 * n, 3, n=n)
    bola(m, P(0, -.10, -.56), V(.17, .22, .15), CAT, H, .020, RAMBUT_V, 15, 11)
    putar(m, P(0, .08, -.56), [.12, .15, .15, .12], [-.05, -.04, .04, .05], CAT, EMAS_V, H, garis=.014, n=17)
    juntai(m, [P(.05 * sin(3 * u), -.20 - .55 * u, -.58 - .10 * u) + 1.2 * u * u * K.SERET[0] for u in np.linspace(0, 1, 7)], .15 * np.array([1, 1.05, 1, .85, .62, .34, .03]), CAT, RAMBUT_V, .018, 1.0, 13)
    for d in (-1, 1):
        u = np.linspace(0, 1, 15)                                              # tanduk: keluar ke samping, lalu melengkung naik dan ke dalam
        w = 2.75 * u - .55
        c = np.stack((d * (.38 + .36 * np.sin(np.clip(1.25 * u * pi * .72, 0, pi))), .30 + .78 * u ** 1.15, .08 - .10 * np.sin(pi * u)), 1)
        rr = .150 * (1 - u) ** .62 + .010
        juntai(m, c @ H.T + k, rr, CAT, TANDUK_V, .022, 1.0, 17)
        for i in (1, 4, 7):                                                    # gelang emas dan ruas tanduk
            e = unit(c[i + 1] - c[i - 1])
            juntai(m, np.array([c[i] - .028 * e, c[i], c[i] + .028 * e]) @ H.T + k, (rr[i] + .020) * np.array([.96, 1.06, .96]), CAT, EMAS_V if i == 1 else 20, .012, 1, 17)
        e = np.array([P(d * (.50 + .30 * x), -.02 + .16 * x, -.02 - .10 * x) for x in np.linspace(0, 1, 7)])      # telinga runcing
        juntai(m, e, .105 * np.array([.8, 1, .95, .75, .5, .28, .03]), CAT, KULIT_V, .018, .45, 13)
        juntai(m, e + .03 * (H @ V(0, 0, 1)), .060 * np.array([.6, 1, .95, .75, .5, .25, .03]), CAT, KULIT_V2, 0, .45, 11)
    for x, r_, L in ((0, .105, .44), (-.10, .080, .24), (.10, .080, .24)):      # janggut lancip, menempel di dagu
        o = muka(x, -.375, 1.08, -.02)
        juntai(m, [k + H @ (o + V(-.3 * x * u, -L * u, .06 * sin(pi * u) + .10 * u)) + .4 * u * u * K.SERET[0] for u in np.linspace(0, 1, 7)], r_ * np.array([.75, 1, .96, .80, .58, .32, .03]), CAT, RAMBUT_V, .018, .8, 13)
    if MAHKOTA[0]:
        mahkota(m, P(0, .535, .05), H @ tilt(.06))


def wajah(m, k, H, nama, T, **a):
    _wajah(m, k, H, nama, T, **a)
    if nama != "vorg":
        return
    q_ = a.get("marah", 0.0) - a.get("sedih", 0.0)
    for d in (-1, 1):
        q = np.array([muka(d * (.040 + .235 * x), .155 + .060 * x * x + (.06 * x - .03) * q_ * 1.7 + .035 * (a.get("mata", 1) - 1) + .045 * a.get("alis", 0), 1.08, .040) for x in np.linspace(0, 1, 7)])      # alis tebal menukik
        juntai(m, q @ H.T + k, .050 * np.array([.7, 1, 1, .9, .7, .4, .06]), CAT, RAMBUT_V, .014, .7)
        y = -.245 - .115 * min(1.2, a.get("buka", 0))                          # taring bawah
        g = np.array([muka(d * (.145 + .012 * x), y + .105 * x, 1.08, .030 + .012 * x) for x in np.linspace(0, 1, 5)])
        juntai(m, g @ H.T + k, .036 * np.array([.9, 1, .8, .5, .05]), CAT, 81, .012, 1.0, 9)
    bola(m, k + H @ muka(0, -.060, 1.08, .040), V(.074, .062, .056), CAT, H, .014, KULIT_V, 13, 9)


K.dandan, K.wajah = dandan, wajah
