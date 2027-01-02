"""Tokoh tetap Toonderlore: ZEMS (rambut putih runcing dengan satu helai biru, jaket hitam pendek berkerah tegak dengan garis biru menyala, pedang hitam di punggung, satu sarung tangan). NELL tidak dipakai lagi (permintaan pengguna 30 Des 2026); kodenya dibiarkan.
Pakai berkas ini apa adanya di setiap video, jangan mengubah warna, ukuran, atau ciri mereka. Panduannya ada di PANDUAN_TOKOH.md.

    from tetap import tampil
    tampil(m, T, "zems", V(0, 0, 0))                                          # berdiri, kedua tangan di saku, pedang tersarung
    tampil(m, T, "zems", V(0, 0, 0), ka="gagang", cabut=CELAH, daya=1, angin=1)       # pedang keluar satu sentimeter, matanya menyala
    tampil(m, T, "zems", V(0, 0, 0), ka=(-.7, 1.7, .7), lepas=True, arah_alat=(-.3, .9, .5))   # pedang terhunus
    tampil(m, T, "nell", V(1.5, 0, 0), ki="pinggang", rasa=dict(marah=.6, buka=bicara(T)))

ka = tangan kanan tokoh (sisi x-), ki = kiri. Koordinat tangan ditulis seolah tokoh setinggi 3,4 satuan; ukurannya disesuaikan sendiri.
cabut: seberapa jauh pedang keluar dari sarungnya (CELAH = satu sentimeter). lepas=True: pedang di tangan kanan. ka="gagang": tangan kanan tepat di gagang di punggung. daya: 0..1 wujud kekuatan (rambut jadi biru menyala, mata menyala, petir di badan); pakai meledak(T, detik) supaya mengentak lalu mengendap. Juga garis jaket dan lambang di dada menyala. angin: 0..1 rambut bergoyang sedikit."""
from pantau import _kepala, tongkat
from math import cos, pi, sin

import numpy as np
import genggaman as GG
import halus as HL
import tokoh as K
from engine.core import V, ease, eye3, lerp, normals, roll, rot, tilt, unit, up
from tokoh import CAT, HITAM, S, SUIT, bicara, bola, muka, polos, putar, tabung, tangan_suit  # noqa: F401

RAMBUT_ZEMS, JAKET_, CELANA, _, SARUNG_T, HOODIE, _, HELAI, RAMBUT_NELL, LAPIS = range(58, 68)
CAHAYA = 156                                                                   # biru menyala, v = terangnya
SKALA = dict(zems=1.0, nell=.86)                                               # Nell sedikit lebih pendek dari Zems
TANGAN = .17                                                                   # seperlima lebar kepala, sudah disetujui; jangan dibesarkan
KULIT = dict(zems=(CAT, 49), nell=(CAT, 57))
JARI = dict(jempol_=(0, 0, 0, 0, 1), jentik=(.15, .38, .12, .10, .22), tunjuk=(1, 0, 0, 0, .1), **SUIT)
PUTIH_M = K.PUTIH
MATA_BIRU = False                                                              # keadaan biasa: False = mata hitam, True = mata biru
PUNGGUNG = [True]                                                              # cerita ini: False = sarung dan pedang tidak di punggung, tertancap di bukit
CELAH = .13                                                                    # pedang keluar "satu sentimeter"
LETAK = {}                                                                     # letak benda yang dipegang pada gambar terakhir
KINI = dict(cabut=0.0, lepas=False, daya=0.0, bawa=False, miten=False)                                           # keadaan Zems yang sedang digambar

K.SPEC.update(zems=polos("Zems", "#f6c8a0", "#30334a", "#30334a", "#e8a284", 1.06), nell=polos("Nell", "#8f5a3a", "#d8262c", "#d8262c", "#c4503a", 1.05))
K.PAKAIAN.update(zems=((CAT, JAKET_), (0.93, CAT, JAKET_), ("celana", 0.72, CAT, CELANA), None), nell=((CAT, HOODIE), (0.90, CAT, HOODIE), ("celana", 0.93, CAT, K.DENIM), None))
K.LENGAN_KULIT.update(zems=None, nell=57)                                       # pergelangan Zems digambar di hias(), supaya tersembunyi saat di saku
DIAM = dict(zems=dict(ka=(-.30, 1.63, .15), ki=(.30, 1.63, .15)), nell=dict(ka=(-.50, 1.42, .16), ki=(.50, 1.42, .16)))


# ------------------------------------------------------------ bentuk
def juntai(m, titik, jari, k, v=0, garis=.024, pipih=1.0, n=15, acu=None):
    """Gumpal rambut atau batang melengkung: titik (N,3) dengan jari-jari per titik; kedua ujung membulat."""
    p, r = np.asarray(titik, float), np.asarray(jari, float)
    ax = unit(np.gradient(p, axis=0))
    acu = (V(0, 0, 1) if abs(ax[0] @ V(0, 0, 1)) < .9 else V(1, 0, 0)) if acu is None else acu     # sisi pipihnya menghadap acu
    x = unit(np.cross(ax, acu))
    z = np.cross(x, ax)
    s = np.linspace(0, 2 * pi, n)[None, :, None]
    N = x[:, None] * np.sin(s) + pipih * z[:, None] * np.cos(s)
    q = p[:, None] + r[:, None, None] * N
    d = np.gradient(r) / np.maximum(np.linalg.norm(np.gradient(p, axis=0), axis=1), 1e-6)
    nn = unit(N - np.clip(d, -4, 4)[:, None, None] * ax[:, None])
    if (np.cross(q[1, 1] - q[1, 0], q[2, 0] - q[1, 0]) @ N[1, 0]) < 0:         # arah keping mengikuti normals() mesin
        q, nn = q[:, ::-1], nn[:, ::-1]
    m.add(q, k, v, nn, q)
    if k == 157:                                                               # rambut Zems: Q.x = 0 di pangkal, 1 di ujung
        m.v[-1][:, 6] = np.repeat(np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1)))) / np.linalg.norm(np.diff(p, axis=0), axis=1).sum(), n)
    if garis:                                                                  # tepi tinta ditutup di kedua ujung
        w = q + garis * nn
        t = np.stack([np.broadcast_to(p[0] - 1.1 * garis * ax[0], w[0].shape), *w, np.broadcast_to(p[-1] + 1.1 * garis * ax[-1], w[0].shape)])
        m.add(t, 3, n=np.concatenate((nn[:1], nn, nn[-1:])))


U_HELAI = np.array([0, .10, .24, .40, .56, .71, .84, .94, 1.0])
W_HELAI = np.array([.70, .92, 1.0, .98, .86, .66, .41, .18, .015])


def _helai_rambut():
    """Letak semua helai rambut Zems, dihitung sekali: (jalur, jari-jari, arah pipih, helai khas, besar ayunan). Koordinat kepala."""
    acak_, acak_t = np.random.default_rng(12), np.random.default_rng(5)        # tengkuk punya acakan sendiri; jangan mengubah urutan acakan, gaya rambutnya sudah dipilih pengguna
    u, isi = U_HELAI[:, None], []

    for th, n, busur, angkat, r, geser in ((5, 6, 20, .33, .092, .3), (22, 11, 23, .36, .106, .0), (40, 14, 32, .30, .112, .5), (60, 16, 35, .29, .106, .0), (80, 16, 27, .105, .098, .5), (95, 17, 15, .085, .094, .0)):
        acak = acak_t if th > 90 else acak_
        for i in range(n):                                                     # lapisan dari ubun-ubun sampai tengkuk: rebah mengikuti kepala, ujungnya mencuat keluar
            f = 2 * pi * (i + geser + acak.uniform(-.25, .25)) / n
            depan = abs((f + pi) % (2 * pi) - pi)
            if depan < {40: .30, 60: .92, 80: 1.12, 95: 1.55}.get(th, 0):               # dahi dan wajah dibiarkan untuk poni
                continue
            b, e, s_ = busur * acak.uniform(.80, 1.20), angkat * acak.uniform(.65, 1.35), acak.uniform(-.42, .42)
            if th >= 60 and abs(f % (2 * pi) - 4.0) < (.85 if th == 60 else 1.0):                   # dekat gagang pedang: lebih pendek dan rebah
                b, e = .95 * b, min(e, .135)
            lebar_ = 1.0
            if th >= 60 and depan > 1.5:                                       # belakang kepala: helai lebih ramping dan ujungnya lepas dari kulit kepala, supaya runcing dan tidak seperti kerikil
                lebar_, b, e, s_ = .92, {60: 1.45, 80: 1.12}.get(th, 1.3) * b, max(e, .105) if th == 60 else {80: .066, 95: .030}[th] * e / angkat, .38 * s_
            t, g = np.radians(th - (8 if lebar_ < 1 and th == 60 else 0) + b * U_HELAI), f + s_ * U_HELAI**1.5 / max(.55, sin(np.radians(th + b)))
            R = (.495 if lebar_ == 1 else .512) + .060 * np.sin(pi * np.minimum(1, U_HELAI * 1.2)) + e * U_HELAI**(2.2 if depan < 1.5 or th < 60 else 1.35)
            q = np.stack((R * np.sin(t) * np.sin(g), R * np.cos(t) + .035 * U_HELAI**2, .98 * R * np.sin(t) * np.cos(g)), 1)
            N = unit(q[4] - V(0, 0, 0))
            acak.random(5)                                                     # sisa bentuk lama, menjaga urutan acakan
            isi.append((q, r * lebar_ * acak.uniform(.85, 1.12), N, 0, .18 + .82 * S(-.05, .32, q[0, 1])))
    for x0, x1, y1, r, khas in ((-.34, -.465, -.05, .080, 0), (-.29, -.40, .060, .086, 0), (-.22, -.24, .115, .082, 0), (-.16, -.215, .045, .088, 0), (-.08, -.055, .140, .078, 0), (-.02, -.075, .070, .086, 0), (.06, .115, .130, .078, 0),
                                (.13, .160, .085, .092, 1), (.21, .245, .135, .080, 0), (.26, .345, .060, .088, 0), (.31, .37, .110, .080, 0), (.35, .475, -.06, .080, 0)):       # poni koyak sampai alis
        a = V(x0 * .72, .455 - .5 * x0 * x0, .20 - .25 * abs(x0))
        b = V(*muka(x1, y1, 1.06, .055))
        t = V(*muka(lerp(x0, x1, .45), .27, 1.06, .095))                       # titik tengah menggembung di atas dahi
        q = (1 - u) ** 2 * a + 2 * u * (1 - u) * (2 * t - .5 * (a + b)) + u**2 * b
        isi.append((q, r, unit(t), khas, .40))
    return isi


HELAI_RAMBUT = _helai_rambut()


def meledak(T, t0, naik=.06, lebih=.16):
    """Nilai daya yang mengentak tepat di detik t0: naik cepat, sedikit kelewatan, lalu mengendap di 1."""
    x = (T - t0) / naik + 1
    if x <= 0:
        return 0.0
    return float(x * x * (3 - 2 * x)) if x < 1 else 1 + lebih * float(np.exp(-(T - t0) / .11) * sin(2 * pi * (T - t0) / .30))


def rambut_zems(m, k, H, T, daya=0.0):
    """Putih, banyak helai runcing ke segala arah, poni koyak sampai alis, satu helai biru. daya -> 1: gaya rambut tetap sama, hanya warnanya berubah jadi biru menyala (helai khasnya jadi putih es) dan ujungnya bergetar sedikit. Rambut tidak pernah berdiri (permintaan pengguna)."""
    w = min(1.0, max(0.0, daya))
    K.cepak(m, k, H, RAMBUT_ZEMS)
    for q in m.v[-2:-1]:                                                       # dasar rambut sewarna helainya
        q[:, 9], q[:, 10] = 158, w
    bola(m, k + H @ V(0, -.02, -.30), V(.37, .27, .205), 158, H, .018, w, 19, 12)
    for j, (q0, r, N, khas, ayun) in enumerate(HELAI_RAMBUT):
        g = 7.0 * T + 1.9 * j
        q = q0 + (U_HELAI**2)[:, None] * ayun * (K.SERET[0] + w * V(.016 * sin(g), .010 * sin(.8 * g), .012 * sin(1.3 * g)))
        juntai(m, q @ H.T + k, r * W_HELAI, 157, w + 10 * khas, .015, .55, 11, H @ N)


def petir_badan(m, hip, B, T, daya, n=7):
    """Petir biru yang merambat mengelilingi badan; berganti bentuk dua belas kali per detik."""
    for j in range(int(round(n * min(1.0, daya)))):
        rr = np.random.default_rng(1000 * (int(T * 12) % 9973) + 17 * j + 3)
        a, y = rr.uniform(0, 2 * pi), -1.15 + 3.0 * (j + rr.random()) / n
        arah, naik = rr.choice((-1, 1)), rr.uniform(-.14, .14)
        t = []
        for i in range(6):
            r = (.50 if y < 0 else .60 if y < 1.0 else .74) + rr.uniform(-.04, .10)
            t.append((a, y, hip + B @ V(r * sin(a), y, .92 * r * cos(a))))
            a += arah * rr.uniform(.16, .40)
            y += naik + rr.uniform(-.13, .13)
        if any(y_ > .95 and cos(a_) > .15 for a_, y_, _ in t):                 # jangan melintas di depan wajah
            continue
        for i, (x, q) in enumerate(zip(t, t[1:])):
            m.rod(x[2], q[2], .017 * (1 - .13 * i), CAHAYA, 1.0, 6)
            m.ball(q[2], .017 * (1 - .13 * i), CAHAYA, 1.0, n=6, m=5)


def lembar(m, q, luar, dalam, garis=.022, arah=None):
    """Kain dua muka: luar dan dalam berbeda bahan, bertepi tinta. q diputar sendiri sehingga normalnya keluar."""
    n = normals(q, False)
    if (n * ((q - q.mean(1, keepdims=True)) if arah is None else arah))[1:-1, 5:-5].sum(-1).mean() < 0:
        q = q[:, ::-1]
        n = normals(q, False)
    m.add(q, *luar, n)
    m.add(q[:, ::-1] - .014 * n[:, ::-1], *dalam, -n[:, ::-1])
    r = np.concatenate((q[:, :1], q, q[:, -1:]), 1)
    N = np.concatenate((n[:, :1], n, n[:, -1:]), 1)
    r = np.array(r)
    r[:, 0] += garis * unit(q[:, 0] - q[:, 2])
    r[:, -1] += garis * unit(q[:, -1] - q[:, -3])
    r[-1] += garis * unit(r[-1] - r[-3])
    r[0] += garis * unit(r[0] - r[2])
    m.add(r + garis * N, 3, n=N)
    m.add(r[:, ::-1] - .008 * N[:, ::-1], 3, n=-N[:, ::-1])


def jaket(m, T, hip, B, daya, tangan):
    """Jaket pendek pas badan: kerah tegak, ban pinggang, garis biru di kerah, pinggang, lengan, dan mulut kantong; sabuk di celana; lambang goresan di dada."""
    g = .22 + .78 * daya
    putar(m, hip, K.W * np.array([1.05, 1.155, 1.165, 1.12]), [.095, .108, .200, .235], CAT, SARUNG_T, B, .88, .020)            # ban pinggang
    putar(m, hip, K.W * np.array([1.12, 1.185, 1.185, 1.12]), [.200, .206, .236, .242], CAHAYA, .60 * g, B, .88, 0)
    putar(m, hip, K.W * np.array([1.00, 1.09, 1.09, 1.00]), [-.012, .0, .068, .080], CAT, JAKET_, B, .88, .014)                 # sabuk
    bola(m, hip + B @ V(0, .034, .345), V(.078, .050, .024), K.KROM, B, .012, 0, 5, 7)
    for d, t in zip((-1, 1), tangan):                                          # garis di sisi luar lengan
        sh = hip + B @ V(K.W * .92 * d, .872, .034)
        c = K.siku(B, d, t, hip)
        w = []
        for f in np.linspace(.05, .76 - .22 * K.di_saku(B, d, t, hip), 11):
            x, ax = sh + f * (t - sh) + 4 * f * (1 - f) * c, unit(t - sh + 4 * (1 - 2 * f) * c)
            n = B @ V(d, .15, .25)
            w.append(x + (.098 - .010 * f) * unit(n - ax * (n @ ax)))
        for x, y in zip(w, w[1:]):
            m.rod(x, y, .017, CAHAYA, .60 * g, 7)
            m.ball(y, .017, CAHAYA, .60 * g, n=7, m=5)
    a = np.linspace(.86, 2 * pi - .86, 33)[None]                                # kerah tegak
    s = np.linspace(0, 1, 8)[:, None]
    naik = .24 * (1 - .32 * np.exp(-((np.minimum(a - .86, 2 * pi - .86 - a) / .34) ** 2)))
    r = .335 + .255 * s ** .75
    q = np.stack((r * np.sin(a), 1.02 + naik * s, .95 * r * np.cos(a)), 2)[::-1]
    p = q @ B.T + hip
    lembar(m, p, (CAT, JAKET_), (CAHAYA, .35 * g))
    for x, y in zip(p[0], p[0, 1:]):
        m.rod(x, y, .018, CAHAYA, .60 * g, 7)
        m.ball(y, .018, CAHAYA, .60 * g, n=7, m=5)
    lebar = lambda y: K.W * np.interp(y, [.16, .30, .55, .85, 1.0], [1.10, 1.125, 1.09, 1.02, .96])
    muka_ = lambda x, y: hip + B @ V(x, y, .86 * np.sqrt(max(1e-6, lebar(y) ** 2 - x * x)) + .012)
    u = np.linspace(0, 1, 13)                                                  # lambang: satu goresan pedang
    t = np.array([muka_(lerp(.185, -.185, x) + .012 * sin(pi * x), lerp(.87, .37, x)) for x in u])
    r = .036 * np.sin(pi * np.clip(u, .0, 1)) ** .8 + .003
    juntai(m, t, r + .020, HITAM, 0, 0)
    juntai(m, t + B @ V(0, 0, .034), r, CAHAYA, .50 + .5 * daya, 0)
    for d, t_ in zip((-1, 1), tangan):                                         # kantong di jahitan samping; bagian depannya menggembung bila ada tangan di dalamnya
        w = K.di_saku(B, d, t_, hip)
        u, v = np.meshgrid(np.linspace(0, 1, 13), np.linspace(0, 1, 11))        # u: dari mulut ke depan, v: dari atas ke bawah
        a = (1 - u) * lerp(1.18, 1.36, v) + u * .50
        y = lerp(.555, .250, v)
        r = lebar(y) + .006 + (.016 + .046 * w) * np.sin(pi * v) ** .8 * (1 - u) ** .8 + .020 * (1 - u) ** 3 - .040 * u ** 4
        q = np.stack((d * r * np.sin(a), y, .88 * r * np.cos(a)), 2) @ B.T + hip
        n = normals(q, False)
        muka = B @ V(d * .6, 0, .8)
        m.add(q if n[5, 6] @ muka > 0 else q[:, ::-1], CAT, JAKET_, n if n[5, 6] @ muka > 0 else -n[:, ::-1])
        luar = B @ V(d * .94, 0, .34)
        for x, z in zip(q[:, 0], q[1:, 0]):                                    # mulut kantong bertepi biru
            for r_, bahan, v_, h in ((.030, HITAM, 0, 0), (.020, CAHAYA, .60 * g, .016)):
                m.rod(x + h * luar, z + h * luar, r_, bahan, v_, 8)
                m.ball(z + h * luar, r_, bahan, v_, n=8, m=6)


def tungkai(bd, A, d, foot):
    """Jalur kaki yang sama dengan mesin: titik pada f = 0 (pinggul) sampai 1 (mata kaki)."""
    b = foot + up * .041
    a = bd(d * .144, .06, 0)
    c = A @ V(.033 * d, 0, .081 + max(0.0, 1.36 - np.linalg.norm(a - b)) * .59)
    return a, c, b, lambda f: a + f * (b - a) + 4 * f * (1 - f) * c


def bot_zems(m, bd, A, d, foot, toe, daya):
    f = unit((toe - foot) * V(1, 0, 1) + 1e-9 * V(0, 0, 1))
    Q = np.column_stack((np.cross(up, f), up, f))
    c = (foot + toe) / 2
    naik_ = float((toe - foot)[1]) / float(np.linalg.norm(toe - foot))         # menendang: telapaknya ikut mendongak, bukan selalu datar
    a, lk, b, jalur = tungkai(bd, A, d, foot)
    if abs(naik_) > .08:
        f = unit(toe - foot)
        x_ = unit(np.cross(up, f))
        Q = np.column_stack((x_, np.cross(f, x_), f))
    up_ = Q[:, 1]
    tabung(m, a, lk, b, .66, 1.0, .138, .118, CAT, SARUNG_T, .020)
    tabung(m, a, lk, b, .645, .690, .156, .156, CAT, JAKET_, .018)
    bola(m, c + up_ * .10 + .035 * f, V(.115, .095, .205), CAT, Q, .020, SARUNG_T, 17, 11)
    bola(m, c + up_ * .030 + .035 * f, V(.126, .034, .218), CAHAYA, Q, 0, .30 + .6 * daya, 21, 9)
    for u, r in ((.77, .142), (.87, .136)):                                    # tali bergesper
        tabung(m, a, lk, b, u - .016, u + .016, r, r, CAT, JAKET_, .012)
        m.box(jalur(u) + (r + .004) * f, (.080, .064, .026), K.KROM, 0, Q)
        m.box(jalur(u) + r * f, (.112, .096, .026), HITAM, 0, Q)


PUSAT, SUMBU, MUKA = V(0, .56, -.45), unit(V(-.68, .74, -.05)), unit(V(-.034, .037, -1))          # letak pedang di punggung, koordinat badan; SUMBU ke arah gagang
PANGKAL, UJUNG, GAGANG = .98, -1.18, .30                                       # mulut sarung, ujung sarung, jarak genggaman dari mulut sarung


def sumbu_pedang(D, muka_):
    y = unit(D)
    z = np.asarray(muka_, float)
    z = unit(z - y * (z @ y) + 1e-6)
    return np.column_stack((np.cross(y, z), y, z))


def pedang(m, p, D, muka_, daya=0.0, bilah=1.0):
    return tongkat(m, p, D, 0, (.66, 2.02 * max(bilah, .02)), gambar=lambda: _pedang(m, p, D, muka_, daya, bilah))


def _pedang(m, p, D, muka_, daya=0.0, bilah=1.0):
    """Pedang Zems: p = pangkal bilah, D ke arah ujung bilah. Pelindung tangannya palang lurus, ujung bilahnya dipotong miring."""
    Q = sumbu_pedang(D, muka_)
    P = lambda x, y, z=0.0: p + Q @ V(x, y, z)
    L = 2.02 * bilah
    if L > .02:
        u = np.linspace(0, 1, 9)
        lancip = np.where(u > .9, 1 - 9.2 * (u - .9) * (bilah > .9), 1)
        kiri, kanan = -.052 + 0 * u, -.052 + .104 * lancip
        for z in (-1, 1):
            q = np.stack([np.stack([P(a, L * v, z * .008) for a, v in zip(e, u)]) for e in (kiri, .5 * (kiri + kanan), kanan)], 1)
            q[:, 1] += Q[:, 2] * z * .014
            q = q if z > 0 else q[:, ::-1]
            if (normals(q, False)[4, 1] @ Q[:, 2]) * z < 0:
                q = q[:, ::-1]
            m.add(q, K.KROM, 0, normals(q, False), q)
        for a, b, x in zip(u, u[1:], range(8)):
            m.rod(P(kanan[x], L * a), P(kanan[x + 1], L * b), .017, CAHAYA, .55 + .45 * daya, 7)
            m.rod(P(kiri[x], L * a), P(kiri[x + 1], L * b), .016, HITAM, 0, 7)
    a, b = P(-.165, -.015), P(.165, -.015)                                     # palang pelindung
    for r, bahan, v in ((.054, 3, 0), (.038, K.KROM, 0)):
        m.rod(a, b, r, bahan, v, 11)
        for x in (a, b):
            m.ball(x, r, bahan, v, n=11, m=8)
    a, b = P(0, -.03), P(0, -.60)
    m.rod(a, b, .044, CAT, SARUNG_T, 11)
    m.rod(a, b, .062, 3, 0, 11)
    for y in np.linspace(-.10, -.54, 6):                                       # lilitan gagang
        m.rod(P(-.042, y - .022, .020), P(.042, y + .022, .020), .013, CAT, JAKET_, 6)
        m.rod(P(-.042, y + .022, -.020), P(.042, y - .022, -.020), .013, CAT, JAKET_, 6)
    bola(m, P(0, -.63), V(.062, .050, .062), K.KROM, Q, .016, 0, 13, 9)
    bola(m, P(0, -.665), V(.034, .040, .034), CAHAYA, Q, 0, .55 + .45 * daya, 11, 8)


def sarung(m, hip, B, daya):
    """Sarung pedang hitam bergaris biru di punggung."""
    Q = np.column_stack((np.cross(SUMBU, MUKA), SUMBU, MUKA))
    _sarung(m, lambda x, y, z=0.0: hip + B @ (PUSAT + Q @ V(x, y, z)), B @ Q, daya)


def pedang_tersarung(m, p, D, muka_, daya=0.0, cabut=0.0):
    """Pedang yang masih di dalam sarungnya, dipegang di tangan. p = mulut sarung, D ke arah ujung sarung. Tambahan untuk video ini; rupanya sama."""
    Q = sumbu_pedang(-np.asarray(D, float), muka_)
    tongkat(m, p, D, 0, (0, 2.1), gambar=lambda: _sarung(m, lambda x, y, z=0.0: p + Q @ V(x, y - PANGKAL, z), Q, daya))
    pedang(m, p - cabut * unit(np.asarray(D, float)), D, muka_, daya, (cabut + .05) / 2.02)


def _sarung(m, P, M, daya):
    t = PANGKAL - UJUNG
    c = P(0, (PANGKAL + UJUNG) / 2)
    m.box(c, (.165, t, .085), CAT, SARUNG_T, M)
    m.box(c, (.210, t + .045, .130), 3, 0, M)
    for z in (-1, 1):
        m.rod(P(.035, UJUNG + .10, .044 * z), P(.035, PANGKAL - .12, .044 * z), .017, CAHAYA, .40 + .6 * daya, 7)
    for y, l in ((PANGKAL - .04, .07), (UJUNG + .05, .10), (.52, .055), (-.42, .055)):
        m.box(P(0, y), (.185, l, .105), K.KROM, 0, M)


def kilat(m, p, T, s=1.0, n=5, kuat=1.0):
    """Percikan listrik biru di sekitar tangan saat Zems memakai kekuatannya."""
    for j in range(n):
        rr = np.random.default_rng(100 * int(T * 12) + j)
        a = unit(rr.normal(size=3) + V(0, .3, .4))
        x = p + .10 * s * a
        for i in range(4):
            y = x + s * kuat * (.095 * a + .060 * rr.normal(size=3))
            m.rod(x, y, .013 * s * (1 - .2 * i), CAHAYA, 1.0, 6)
            x = y


def rambut_nell(m, k, H, T):
    """Rambut keriting diikat dua, mengembang di kiri dan kanan atas."""
    K.cepak(m, k, H, RAMBUT_NELL)
    for x, y, r in ((-.33, .185, .070), (-.22, .255, .078), (-.09, .285, .080), (.05, .290, .080), (.19, .265, .078), (.31, .200, .070)):       # ikal kecil di garis rambut
        bola(m, k + H @ muka(x, y, 1.05, .005), V(r, r * .85, r * .7), CAT, H, .018, RAMBUT_NELL, 11, 8)
    for a in np.linspace(1.75, 2 * pi - 1.75, 9):                               # ikal di tengkuk
        bola(m, k + H @ V(.425 * sin(a), .105 - .06 * (1 - cos(a)) / 2, .425 * cos(a)), V(.150, .155, .115), CAT, H @ rot(a), .020, RAMBUT_NELL, 13, 9)
    for d in (-1, 1):
        c = V(.50 * d, .43, -.10) + .9 * K.SERET[0]
        bola(m, k + H @ V(.385 * d, .335, -.08), V(.105, .070, .105), CAT, H @ roll(-.80 * d), .016, K.KUNING, 13, 8)
        bola(m, k + H @ c, .165, CAT, H, .024, RAMBUT_NELL, 15, 10)
        for j in range(16):                                                    # ikal tersebar rata di sekeliling kuncir
            y = 1 - 2 * (j + .5) / 16
            a, q = 2.39996 * j, np.sqrt(1 - y * y)
            bola(m, k + H @ (c + .135 * V(q * cos(a), y, q * sin(a))), .092, CAT, H, .022, RAMBUT_NELL, 11, 8)


def baju_nell(m, hip, B, A, bd, tapak, T):
    """Hoodie merah dengan tudung, tali, dan saku depan; jins digulung; sepatu kets putih."""
    putar(m, hip, K.W * np.array([1.02, 1.17, 1.20, 1.15]), [.045, .055, .125, .165], CAT, K.JUBAH_MERAH, B, .88, .018)
    a = np.linspace(.50, 2 * pi - .50, 31)[None]                                # tudung terlipat di belakang leher
    s = np.linspace(0, 1, 9)[:, None]
    blk = ((1 - np.cos(a)) / 2) ** 1.5
    r = .33 + .10 * np.sin(pi * s) + .12 * blk * np.sin(pi * np.minimum(1, s * 1.15))
    q = np.stack((r * np.sin(a), 1.13 - (.13 + .22 * blk) * s + 0 * a, .95 * r * np.cos(a)), 2)
    q = q + (blk * np.sin(pi * s))[..., None] * .5 * K.SERET[0]
    lembar(m, q @ B.T + hip, (CAT, HOODIE), (CAT, K.JUBAH_MERAH))
    putar(m, hip + B @ V(0, 1.02, 0), [.29, .345, .365, .335, .27], [-.02, .0, .045, .085, .10], CAT, HOODIE, B, .92, .018)
    zb = lambda x, y: .86 * np.sqrt(max(1e-6, (K.W * np.interp(y, [.16, .30, .55, .85, 1.0], [1.10, 1.125, 1.09, 1.02, .96])) ** 2 - x * x))
    for d in (-1, 1):                                                          # tali tudung
        t = [bd(.085 * d + .012 * d * u, 1.02 - .30 * u, max(zb(.09, 1.02 - .30 * u), .330 - .11 * u) + .016) + B @ (.35 * u * u * K.SERET[0]) for u in np.linspace(0, 1, 7)]
        for x, y in zip(t, t[1:]):
            m.rod(x, y, .034, 3, 0, 8)
            m.rod(x, y, .020, CAT, K.KERTAS, 8)
        m.ball(t[-1], .040, 3, 0, n=9, m=7)
        m.ball(t[-1], .026, CAT, K.KERTAS, n=9, m=7)
    y = np.linspace(.20, .50, 7)[:, None]                                       # saku kanguru
    lebar = .215 - .085 * S(.30, .50, y)
    x = np.linspace(-1, 1, 11)[None] * lebar
    q = np.array([[bd(b, c, zb(b, c) + .016) for b, c in zip(xx, np.broadcast_to(yy, xx.shape))] for xx, yy in zip(x, y)])
    n = normals(q, False)
    if (n[3, 5] @ (B @ V(0, 0, 1))) < 0:
        q, n = q[:, ::-1], -n[:, ::-1]
    m.add(q, CAT, HOODIE, n)
    tepi = [q[-1, 0], *q[::-1, 0][1:], *q[0, 1:], *q[1:, -1], *q[-1, ::-1][1:]]
    for a_, b_ in zip(tepi, tepi[1:]):
        m.rod(a_, b_, .011, HITAM, 0, 6)
    for d, (foot, toe) in zip((-1, 1), tapak):
        a, lk, b, jalur = tungkai(bd, A, d, foot)
        tabung(m, a, lk, b, .855, .945, .122, .118, CAT, K.LANGIT, .018)        # gulungan jins
        f = unit((toe - foot) * V(1, 0, 1) + 1e-9 * V(0, 0, 1))
        Q = np.column_stack((np.cross(up, f), up, f))
        c = (foot + toe) / 2 + .025 * f
        bola(m, c + up * .085, V(.108, .090, .195), CAT, Q, .020, K.PUTIH_, 19, 12)
        bola(m, c + up * .028, V(.116, .032, .205), CAT, Q, .010, K.KREM, 19, 9)
        for e in (-1, 1):                                                      # garis merah di samping
            m.rod(c + Q @ V(.100 * e, .055, -.02), c + Q @ V(.088 * e, .125, -.07), .015, CAT, HOODIE, 7)
        for z_ in (.045, .095):
            m.rod(c + Q @ V(-.045, .165 - .45 * (z_ - .04), z_), c + Q @ V(.045, .165 - .45 * (z_ - .04), z_), .011, CAT, K.ABU, 6)


def hias(m, T, nama, o, yaw, k, H, B, tangan, duduk):
    A = rot(yaw)
    hip = k - B @ V(0, 1.49, .082)
    bd = lambda x, y, z: hip + B @ V(x, y, z)
    tapak = m.soles[-2:]
    if nama == "zems":
        for d, (foot, toe) in zip((-1, 1), tapak):
            bot_zems(m, bd, A, d, foot, toe, min(1.0, KINI["daya"]))
        jaket(m, T, hip, B, min(1.0, KINI["daya"]), tangan)
        for i, d in enumerate((-1, 1)):                                        # manset perak
            sh = bd(K.W * .92 * d, .872, .034)
            t = tangan[i]
            lekuk = K.siku(B, d, t, hip)
            w = K.di_saku(B, d, t, hip)                                        # di kantong: manset mundur supaya tetap terlihat di mulut kantong
            if KINI["miten"]:                                                  # sarung tangan rajut hadiah cerita ini: mansetnya menyembul dari kantong
                from salju import RAJUT
                tabung(m, sh, lekuk, t, .76 - .20 * w, .93 - .20 * w, .118, .126, RAJUT, K.MERAH, .018)
                tabung(m, sh, lekuk, t, .74 - .20 * w, .80 - .20 * w, .130, .130, RAJUT, K.KERTAS, .018)
            else:
                tabung(m, sh, lekuk, t, .80 - .23 * w, .90 - .23 * w, .106, .104, K.KROM, 0, .016)
            tabung(m, sh, lekuk, t, .86 - .23 * w, .99, .068, .060, CAT, SARUNG_T if d < 0 else 49, .015)       # pergelangan: kanan bersarung
        rambut_zems(m, k, H, T, KINI["daya"])
        if KINI["daya"] > .1:
            petir_badan(m, hip, B, T, KINI["daya"])
        if not KINI["bawa"] and PUNGGUNG[0]:
            sarung(m, hip, B, min(1.0, KINI["daya"]))
        if not KINI["lepas"] and PUNGGUNG[0]:
            c = KINI["cabut"]
            pedang(m, hip + B @ (PUSAT + (PANGKAL + c) * SUMBU), -B @ SUMBU, B @ MUKA, max(KINI["daya"], float(c > .02)), min(1.0, (c + .05) / 2.02) if c < 1.9 else 1.0)
            if .02 < c < .6:                                                   # cahaya keluar dari celahnya
                q = hip + B @ (PUSAT + (PANGKAL + .5 * c) * SUMBU)
                m.rod(q - .5 * c * (B @ SUMBU), q + .5 * c * (B @ SUMBU), .085, CAHAYA, 1.0, 13)
                kilat(m, q, T, 1.25, 7)
    else:
        baju_nell(m, hip, B, A, bd, tapak, T)
        for i, d in enumerate((-1, 1)):                                        # manset
            t = tangan[i]
            tabung(m, bd(K.W * .92 * d, .872, .034), K.siku(B, d, t, hip), t, .82, .91, .102, .096, CAT, K.JUBAH_MERAH, .016)
        rambut_nell(m, k, H, T)


_dandan, _wajah = K.dandan, K.wajah


def dandan(m, T, nama, o, yaw, k, H, B, tangan, duduk, baju_=None):
    _dandan(m, T, nama, o, yaw, k, H, B, tangan, duduk, baju_)
    if nama in ('zems', 'nell'):
        hias(m, T, nama, o, yaw, k, H, B, tangan, duduk)


def wajah(m, k, H, nama, T, **a):
    daya = min(1.0, KINI["daya"]) if nama == "zems" else 0.0
    _kepala(m, k, H, gambar=lambda: _wajah(m, k, H, nama, T, **(dict(a, mata=a.get("mata", 1.0) * (1 - .55 * min(1.0, 2 * daya))) if daya > .05 else a)))
    if nama not in SKALA:
        return
    M = K.Muka(m, k, H, K.SPEC[nama].ratio)
    if nama == "zems":                                                         # saat daya naik seluruh mata menyala
        h, daya, (lx, ly) = .092 * a.get("mata", 1.0), min(1.0, KINI["daya"]), a.get("lirik", (0, 0))[:2]
        if daya <= .05 and not MATA_BIRU:
            return
        u = (T + (sum(map(ord, nama)) * .37) % 3.1) % 2.9
        if u < .13 or h < .05 or a.get("tawa", 0) > .3:
            return
        for d in (-1, 1):
            cx, cy = .152 * d, -.005
            if daya > .05:                                                     # mata menyala, sisi atasnya rata mengikuti alis
                M.keping(cx, cy, .110, h * .46 + .016, h + .022, CAHAYA, .10, .017, .20 * d)
                M.keping(cx, cy, .090, h * .46, h + .004, CAHAYA, .60 + .4 * daya, .024, .20 * d)
                M.keping(cx, cy - .018, .038, .030, .040, CAHAYA, 3.0, .030)
                M.keping(cx, cy - .018, .028, .022, .030, PUTIH_M, 0, .034)
                if daya > .5:                                                  # ekor cahaya dari sudut mata
                    x = np.linspace(0, 1, 7)
                    q = [muka(cx + d * (.085 + .17 * v), cy + .030 + .13 * v**1.6 + .012 * sin(9 * T + 5 * v), 1.06, .03) for v in x]
                    juntai(m, np.array(q) @ H.T + k, .024 * (1 - x) + .002, CAHAYA, .75, 0)
                continue
            px, py, ph = cx + .034 * lx, cy + .030 * ly - .006, min(.056, h * .92)
            M.keping(px, py, .050, ph, ph, HITAM, 0, .029)
            M.keping(px, py, .041, ph * .82, ph * .82, CAHAYA, .30, .034)
            M.keping(px, py, .020, ph * .42, ph * .42, HITAM, 0, .039)
            M.keping(px - .016, py + .022, .013, .014, .014, PUTIH_M, 0, .044)
        return


K.dandan, K.wajah = dandan, wajah


# ------------------------------------------------------------ dipakai adegan
def genggam(D, arah, d):
    """Arah telapak supaya batang yang digenggam mengarah ke D (d = -1 tangan kanan, +1 kiri)."""
    D = unit(np.asarray(D, float))
    y = np.asarray(arah, float)
    y = unit(y - D * (y @ D) + 1e-6)
    return y, np.cross(d * D, y)


def _putaran(arah, telapak):
    y = unit(np.asarray(arah, float))
    z = np.asarray(telapak, float)
    z = unit(z - y * (z @ y) + 1e-6)
    return np.column_stack((np.cross(y, z), y, z))


def tampil(m, T, nama, o, yaw=0.0, ka=None, ki=None, jari=None, arah=(None, None), telapak=(None, None), arah_alat=None, id=None, dunia=False, rasa=None, mentah=False, raih=1.0, cabut=0.0, lepas=False, daya=0.0, angin=0.0, bawa=False, pegang=(None, None), dua=0.0, miten=False, **a):
    """Gambar Zems atau Nell. Mengembalikan (kepala, sumbu kepala, [tangan kanan, tangan kiri]).
    arah_alat: arah bilah pedang yang terhunus, koordinat tokoh. ki="pinggang": berkacak pinggang (Nell). Tangan Zems yang tidak diatur masuk saku.
    ka="gagang" dengan raih 0..1: tangan kanan keluar dari saku, memutar lewat luar, sampai ke gagang. Naikkan raih berangsur (sekitar 0,35 detik), jangan meloncat."""
    o, s, A = np.asarray(o, float), SKALA[nama], rot(yaw)
    K.SAKU[0] = V(*DIAM["zems"]["ki"]) - V(0, 1.36, 0) if nama == "zems" else None
    lepas = lepas or bawa
    KINI.update(cabut=float(cabut), lepas=bool(lepas), daya=float(daya), bawa=bool(bawa), miten=bool(miten) and nama == "zems")
    naik_ = None
    di_gagang = isinstance(ka, str)                                           # "gagang"
    if di_gagang:
        u = float(np.clip(raih, 0, 1))
        ka = (1 - u)**3 * V(*DIAM["zems"]["ka"]) + 3 * u * (1 - u)**2 * V(-.82, 1.62, .42) + 3 * u * u * (1 - u) * V(-1.35, 2.45, .20) + u**3 * (V(0, 1.36, 0) + PUSAT + (PANGKAL + cabut + GAGANG) * SUMBU)
        di_gagang, naik_ = u > .5, u
    pinggang = isinstance(ki, str)
    if pinggang:
        ki = (.50, 1.50, .10)
    g = []
    for q, n, d in ((ka, "ka", -1), (ki, "ki", 1)):
        kosong = q is None
        q = np.asarray(DIAM[nama][n] if kosong else q, float)
        g.append(q if dunia and not kosong else o + A @ (s * q))
    D = A @ unit(np.asarray(arah_alat if arah_alat is not None else (-.22, 1.0, .10), float))
    K.NIAT[:] = niat = [float(nama == "zems") * (1.0 if kosong_ else 0.0) for kosong_ in (ka is None, ki is None)]
    if naik_ is not None:
        K.NIAT[0] = niat[0] = 1 - float(S(.05, .55, naik_))
    ar, tp = [], []
    for i, d in enumerate((-1, 1)):
        bahu = o + A @ (s * V(.33 * d, 2.2 + a.get("bob", 0), 0))
        y = unit(g[i] - bahu) if arah[i] is None else A @ unit(np.asarray(arah[i], float))
        z = A @ V(-.3 * d, -.2, 1) if telapak[i] is None else A @ np.asarray(telapak[i], float)
        if i == 0 and di_gagang:
            y, z = genggam(-(A @ SUMBU), A @ V(-.35, -.45, -.85), d)
        elif i == 0 and lepas:
            y, z = genggam(D, A @ V(.45, .25, .85), d)
        elif i == 1 and pinggang:
            y, z = A @ unit(V(-.75, -.45, .45)), A @ V(-.4, .2, -1)
        ar.append(y)
        tp.append(z)
    jr = list(jari) if jari is not None else [None, None]
    baku = [(0, 0, 0, 0, .1) if nama == "zems" or (i == 1 and pinggang) else (.35, .30, .28, .26, .5) for i in (0, 1)]
    jr = [(0, 0, 0, 0, .1) if i == 0 and (lepas or di_gagang) else baku[i] if x is None else JARI[x] if isinstance(x, str) else x for i, x in enumerate(jr)]
    h = _sikap(m, T, id or nama, o, yaw, g, ar, tp, jr, dunia, mentah, s, a, niat)
    if h is None:
        return o, eye3, g
    if angin:                                                                  # hembusan kekuatan menggoyang rambut sedikit
        K.SERET[0] = K.SERET[0] + angin * V(.035 * sin(5 * T), .030 + .02 * sin(7 * T), -.05)
    saku = [False, False]
    if nama == "zems":                                                         # di saku dan di gagang tangan menempel tepat, walau badannya condong; di antaranya mengikuti gerak halus
        x, A_ = h["a"], rot(h["yaw"])
        B = A_ @ roll(x.get("bank", 0.0)) @ tilt(x.get("lean", 0.0))
        hip = h["o"] + s * (A_ @ V(.031 * sin(4 * T + 13), 1.36 + .014 * sin(6 * T + 13) + x.get("bob", 0.0), 0))
        G, Ar, Tp = list(h["g"]), list(h["arah"]), list(h["telapak"])
        for i, n in enumerate(("ka", "ki")):
            c = hip + s * (B @ (V(*DIAM["zems"][n]) - V(0, 1.36, 0)))
            w = K.NIAT[i] * (1 - S(.22, .50, np.linalg.norm(G[i] - c) / s))
            G[i], saku[i] = G[i] + (c - G[i]) * w, w > .6
        if di_gagang:
            y, z = genggam(-(B @ SUMBU), B @ V(-.35, -.45, -.85), -1)
            c = hip + s * (B @ (PUSAT + (PANGKAL + cabut + GAGANG) * SUMBU))
            w = 1 - S(.16, .62, np.linalg.norm(G[0] - c) / s)
            w = max(float(w), float(S(.86, 1.0, naik_)))
            buka_ = 1 - float(w)
            G[0], Ar[0], Tp[0] = G[0] + (c - G[0]) * w, lerp(np.asarray(Ar[0]), y, w), lerp(np.asarray(Tp[0]), z, w)
        h["g"], h["arah"], h["telapak"] = G, Ar, Tp
    x, A_ = h["a"], rot(h["yaw"])                                              # genggaman: lengan berakhir di pergelangan, tangannya mengikuti gagang
    B_ = A_ @ roll(x.get("bank", 0.0)) @ tilt(x.get("lean", 0.0))
    hip_ = V(.031 * sin(4 * T + 13), 1.36 + .014 * sin(6 * T + 13) + x.get("bob", 0.0), 0)
    hip_ = np.asarray(h["o"], float) + s * (A_ @ hip_)
    b, bersama, G = TANGAN * s, [None, None], list(h["g"])
    kulit_ = [(CAT, SARUNG_T) if nama == "zems" and i == 0 else KULIT[nama] for i in (0, 1)]
    if nama == "zems" and (di_gagang or lepas):
        X = -(B_ @ SUMBU) if di_gagang else -_putaran(h["arah"][0], h["telapak"][0])[:, 0]
        bersama[0] = ("gagang", X, .062 * s, buka_ if di_gagang else 0.0)
        if dua > .02 and lepas:                                                # tangan kiri menyusul ke gagang yang sama
            G[1] = lerp(G[1], G[0] - .205 * s * X, ease(0, 1, dua))
            G[0] = G[0] + .055 * s * X * ease(0, 1, dua)
            bersama[1] = ("gagang", X, .062 * s, 1 - float(ease(.6, 1, dua)))
    for i, q in enumerate(pegang):
        if q is not None:
            bersama[i] = ("gagang", A_ @ unit(np.asarray(q["D"], float)), q.get("r", .06) * s, 0.0) if q["jenis"] == "gagang" else ("kecil", dict(q, r=q.get("r", .1) * s))
    titik, gambar_ = list(G), [None, None]
    for i, d in enumerate((-1, 1)):
        q = bersama[i]
        if q is None:
            continue
        if q[0] == "gagang":
            f = lambda m_, c, u, q=q, i=i, d=d: GG.kepal(m_, c, q[1], u, q[2], b, kulit_[i], -d, nyala=(CAHAYA, .45 + .55 * daya) if nama == "zems" and i == 0 else None, longgar=q[3])
        else:
            f = GG.alat_kecil(q[1], b, kulit_[i], -d, A_)
        o_, c = np.asarray(h["o"], float), np.asarray(G[i], float)
        sh = hip_ + s * (B_ @ V(K.W * .92 * d, .872, .034))
        u = unit(c - sh)
        for _ in range(8):
            t = c + f(GG._K0, GG.O_, u)
            hu = o_ + (hip_ - o_) / s
            lk = s * K.siku(B_, d, o_ + (t - o_) / s, hu)
            u = unit(.5 * u + .5 * unit(t - sh - 4 * lk))
        G[i], gambar_[i] = t, (f, c, u)
    h["g"] = G
    LETAK.clear()
    LETAK.update(titik=titik, u=[q and q[2] for q in gambar_])
    k, H = K.tokoh(m, T, nama, h["o"], h["yaw"], dunia_tangan=h["g"], rasa=rasa, id=id or nama, skala=s, **h["a"])
    for i, (d, q) in enumerate(zip((-1, 1), h["g"])):
        bersarung = nama == "zems" and i == 0
        if gambar_[i]:
            f, c, u = gambar_[i]
            f(m, c, u)
            if bersarung and lepas:
                X = bersama[0][1]
                if bawa:
                    pedang_tersarung(m, c + s * (GAGANG + cabut) * X, X, rot(h["yaw"]) @ V(0, 0, 1), max(daya, float(cabut > .02)), cabut)
                    if .02 < cabut < .6:
                        q_ = c + s * (GAGANG + .5 * cabut) * X
                        m.rod(q_ - .5 * cabut * X, q_ + .5 * cabut * X, .085, CAHAYA, 1.0, 13)
                        kilat(m, q_, T, 1.25, 7)
                else:
                    pedang(m, c + s * GAGANG * X, X, rot(h["yaw"]) @ V(0, 0, 1), daya)
            if bersama[i][0] == "kecil" and bersama[i][1]["jenis"] == "sumpit":
                LETAK["sumpit"] = GG.sumpit(GG._K0, c, A_ @ np.asarray(bersama[i][1]["D"], float), u, b, kulit_[i], -d, bersama[i][1].get("buka", 0.0))[1]
            continue
        if saku[i]:
            continue                                                           # tangan di dalam saku
        R = _putaran(h["arah"][i], h["telapak"][i])
        p = q - .36 * b * R[:, 1]
        if KINI["miten"]:
            from salju import miten as miten_
            miten_(m, p, R, 1.12 * b, -d)
            continue
        tangan_suit(m, p, R, b, tuple(h["jari"][i]), kulit_[i], -d)
        if bersarung:                                                          # garis menyala di punggung sarung tangan
            m.rod(p + b * (R @ V(.0, .10, -.30)), p + b * (R @ V(.0, .78, -.27)), .10 * b, CAHAYA, .45 + .55 * daya, 8)
            if daya > .4:
                kilat(m, p + b * (R @ V(0, 1.2, 0)), T, s, 5, daya)
    return k, H, titik


def _sikap(m, T, id, o, yaw, g, ar, tp, jr, dunia, mentah, s, a, niat):
    """Sama dengan sikap() di Rock Paper Scissors, ditambah ukuran tokoh. None bila sedang direkam."""
    feet = a.get("feet")
    n = ("lean", "bank", "bob", "turn", "nod")
    if HL.merekam():
        HL.catat(id, "o", o=o, yaw=yaw, g=np.array(g), arah=np.array(ar), telapak=np.array(tp), jari=np.array(jr, float), dunia=float(dunia), mentah=float(mentah), kaki=float(feet is not None),
                 feet=np.array([np.asarray(q[0], float) for q in feet]) if feet is not None else np.zeros((2, 3)), skala=s, niat=np.array(niat, float), **{x: a.get(x, 0.0) for x in n})
        return None
    kecil = lambda p, o_: o_ + (np.asarray(p, float) - o_) / s                 # tokoh() mengecilkan segalanya terhadap letak tokoh
    h = HL._ambil(id, T)
    a = dict(a)
    K.SERET[0] = np.zeros(3)
    if h is None:
        if feet is not None:
            a["feet"] = [(kecil(q[0], o), *q[1:]) for q in feet]
        return dict(o=o, yaw=yaw, g=g, arah=ar, telapak=tp, jari=jr, a=a)
    a.update({x: float(h[x]) for x in n})
    K.SERET[0] = h["seret"]
    K.NIAT[:] = [float(x) for x in h["niat"]]
    P, G = h["o"], list(h["g"])
    if mentah:
        P, G = o, [o + rot(yaw) @ q for q in h["lok"]]
    if feet is None:
        a["feet"] = [(kecil(h["kaki"][i], P), int(round(37 * h["kaki"][i][0] + 1000 * h["kaki"][i][2])) if h["hadap_ayun"][i] < .02 else None, rot(h["hadap"][i])) for i in (0, 1)]
    else:
        a["feet"] = [(kecil(q[0], P), *q[1:]) if len(q) > 2 else (kecil(q[0], P), q[1], rot(yaw)) for q in feet]
    return dict(o=P, yaw=float(h["yaw"]) if not mentah else yaw, g=G, arah=h["arah"], telapak=h["telapak"], jari=h["jari"], a=a)


def jalan(m, T, nama, p0, yaw, fase, langkah=None, lari=False, **a):
    """Berjalan atau berlari lurus dari p0; fase = banyaknya langkah yang sudah ditempuh. Zems berjalan dengan tangan di saku; saat lari kedua lengannya mengayun."""
    from engine.animation import steps
    s, A = SKALA[nama], rot(yaw)
    langkah = langkah or (1.15 if lari else .80)
    o = np.asarray(p0, float) + A[:, 2] * fase * langkah * s
    kaki = steps(fase, lambda j, d: p0 + A @ (s * V(.17 * d, 0, (j + .5) * langkah)), contact=.69 if lari else 1.0)
    ay = cos(fase * pi)
    if lari or nama == "nell":
        for n, d in (("ka", -1), ("ki", 1)):
            u = d * ay                                                         # lengan berlawanan dengan kaki
            q = (.54 * d, 1.74 + .27 * u, .10 + (.74 if u > 0 else .40) * u) if lari else (.50 * d, 1.46 + .10 * ay * ay, .12 + .34 * u)
            a.setdefault(n, q) if n not in a or a[n] is not None else a.update({n: q})
    a.setdefault("bob", (.14 if lari else .07) * sin(fase * pi) ** 2)
    a.setdefault("lean", .28 if lari else .043)
    a.setdefault("bank", .054 * cos(fase * pi))
    return tampil(m, T, nama, o, yaw, feet=kaki, **a)
