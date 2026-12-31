# ############################################################ alat bersama
HIP = V(0, 1.36, 0)


def seting(m, T, redup=0.0, silau=0.0, pusat=(0, 0, 0), badai=0.0, belah=0.0):
    """redup 0..1 = dunia meredup kebiruan saat kekuatan Zems keluar; silau = cahaya sekejap di pusat."""
    m.uniforms["glint"], m.uniforms["flash"], m.uniforms["burst"], m.uniforms["tm"] = float(redup), float(silau), tuple(map(float, pusat)), T
    langit_(m, badai, belah)


langit_ = G_.langit_


def debu(m, c, t, r=2.0, n=8, umur=.8, kuat=.45):
    """Salju yang terangkat."""
    if 0 < t < umur and getattr(m, "air", None) is not None:
        u = t / umur
        for j in range(n):
            a = 2 * pi * j / n + .4 * r
            m.air.emit(np.asarray(c, float) + V(r * u**.6 * sin(a), .12 * r + .45 * r * u, r * u**.6 * cos(a)), .18 * r + .35 * r * u, kuat * (1 - u), 3, j / n)


def zems(m, T, o=Z0, yaw=pi, id="zems", rasa=None, **a):
    return tampil(m, T, "zems", o, yaw, id=id, rasa=dict(BIASA, **(rasa or {})), **a)


def zems_bebas(m, T, h, R, kaki, id="zb", rasa=None, **a):
    """Zems dengan badan berputar bebas (melompat, salto, menendang); kedua tangannya tetap di saku.
    h = letak pinggul di dunia, R = putaran badan, kaki = [(telapak di dunia, dongak)] kanan lalu kiri; dongak 0 = telapak datar terhadap badan, 1.2 = ujung sepatu ke atas; atau (telapak, None) = menapak datar di dunia."""
    o = np.asarray(h, float) - R @ HIP
    ft = []
    for q in kaki:
        p, d = q
        Rf = tilt(-d) if d is not None else R.T @ rot(np.arctan2(R[0, 2], R[2, 2]))
        ft.append((R.T @ (np.asarray(p, float) - o), None, Rf))
    a = dict(dict(rasa=dict(BIASA, **(rasa or {})), id=id, feet=ft), **a)
    if HL.merekam():
        return tampil(m, T, "zems", Z0, 0.0, **a)
    s = Mesh()
    s.materials, s.eye, s.uniforms, s.air = m.materials, R.T @ (np.asarray(m.eye, float) - o), m.uniforms, None
    k, H, _ = tampil(s, T, "zems", Z0, 0.0, **a)
    tempel(m, s, o, R)
    return o + R @ k, R @ H


def pinggul(T, *k):
    return np.asarray(kw(T, *k))


def ratu(m, T, o=VN, yaw=0.0, D=(-.30, 1, .10), ka=(-.98, 1.55, .42), id="vorna", nyala=0.0, tongkat=True, ukuran=1.0, **a):
    """Vorna dengan tongkatnya di tangan kanan, dijauhkan dari wajah. nyala 0..1 = kristalnya menyala."""
    k = tampil(m, T, "vorna", o, yaw, id=id, ka=ka, pegang=(dict(jenis="gagang", D=unit(V(*D)), r=.06), None) if tongkat else (None, None), **a)
    if not HL.merekam() and tongkat:
        Vo.tongkat_es(m, LETAK["titik"][0], rot(yaw) @ unit(V(*D)), T, nyala)
    return k


ALAS = 3.0                                                                     # tinggi alas es Vorna


def alas_es(m, u=1.0, c=VF):
    """Tiang es tempat Vorna berdiri menonton; u 0..1 = tumbuh dari tanah."""
    if u <= .01:
        return
    h = ALAS * u
    putar(m, c, [.02, 2.3, 1.9, 1.75, 1.95, .02], [-.2, 0, .45 * h, .9 * h, h, h + .01], ES, 0, garis=.05, n=9)
    for j in range(9):
        a = 2 * pi * j / 9 + .3
        duri(m, c + V(2.0 * sin(a), 0, 2.0 * cos(a)), V(.55 * sin(a), 1, .55 * cos(a)), (1.1 + .7 * (j % 3)) * u, .36, 2, .04)


# ############################################################ pertarungan
def _baris(n, z0, jarak=1.8):
    return np.array([(x + .32 * sin(7.1 * r + 3 * x), 0, z0 - jarak * r) for r in range(n) for x in ((-5.4, -3.6, -1.8, 0, 1.8, 3.6, 5.4) if r % 2 else (-4.5, -2.7, -.9, .9, 2.7, 4.5))])


PASUKAN = _baris(6, -9.3)
def _henti(t, laju=.35, lama=.07, pulih=.09, masuk=.05):
    """Hentakan: waktu melambat sekejap tepat saat pukulan masuk."""
    return [(t - .015, 1), (t + masuk, laju), (t + masuk + lama, laju), (t + masuk + lama + pulih, 1)]


LAMBAT.update(laga=[(F0 - .5, 1), *_henti(T_K1), *_henti(T_K2), *_henti(T_K3, .28, .14), (T_AYUN - .05, 1), (T_AYUN + .02, .26), (T_AYUN + .16, .26), (T_AYUN + .26, 1), *_henti(T_NAIK, .4, .03, .05), *_henti(T_TENDANG, .28, .12), *_henti(T_PUTAR, .30, .24, .12), (T_PUTAR + .9, 1)],
              ring=[(T_PUTAR, 1), (T_BERADU - .06, 1), (T_BERADU + .02, .16), (T_TUMIT - .36, .16), (T_TUMIT - .24, 1), *_henti(T_TUMIT, .22, .22, .12), (T_RAUNG, 1)],
              golem=[(T_RAUNG - .5, 1), *_henti(T_TINJU, .30, .10), (T_LEPAS + .22, 1), (T_LEPAS + .32, .42), (T_LEPAS + .48, .42), (T_LEPAS + .60, 1), (T_KAPAK - .02, 1), (T_KAPAK + .05, .16), (T_PECAH - .06, .16), (T_PECAH + .09, 1), (T_DARAT + .06, 1), (T_DARAT + .25, .55), (ws(32.2), .55)])


def penyerang(m, T, t0, akhir, dari, ragam, kunci, h0="Jog_Fwd_Loop", rasa="galak", toleh=None):
    """Prajurit es yang berlari ke tempatnya lalu menyerang tepat di t0. kunci = [(detik terhadap t0, genggaman, arah senjata, puntir badan, condong)]."""
    yaw = ke(akhir, toleh) if toleh is not None else ke(dari, akhir)
    d = unit(np.asarray(dari, float) - akhir)
    a = akhir + d * 8.0 * max(0, t0 - .34 - T) + d * .55 * (1 - ease(t0 - .34, t0, T))
    h = Pj.aksi(T, (0, h0, .17 * ragam, 1.2), (t0 - .44, "Sword_Idle", .3, 1.0))
    k = kw(T - t0, *[(q[0], *q[1], *q[2], q[3], q[4]) for q in kunci])
    u = ease(kunci[0][0] - .18, kunci[0][0], T - t0)

    def ubah(v, rig):
        rig["D"] = rig["D"] @ rot(k[6] * u) @ tilt(k[7] * u)
        rig["alat"] = (k[:3], unit(k[3:6]), u)
        return v, rig
    return Pj.satu(m, "", 0, a, rot(yaw), 1.10, ragam, rasa, ubah=ubah, h=h), a, yaw


SAPU_ = [(-.30, (.80, 1.40, -.15), (.75, .35, -.55), .45, 0), (-.10, (.85, 1.42, .15), (1.0, .06, .05), .35, .02), (0, (.35, 1.45, .75), (.30, .03, 1.0), -.15, .04), (.12, (-.15, 1.45, .75), (-.80, .05, .55), -.50, .04), (.22, (-.55, 1.35, .30), (-.92, .30, -.25), -.75, .02), (.45, (-.55, 1.30, .20), (-.80, .45, -.45), -.70, 0)]
TUSUK_ = [(-.34, (.46, .95, -.45), (-.05, .02, 1), .45, 0), (-.10, (.46, .95, -.45), (-.04, -.10, 1), .45, 0), (.0, (.40, .92, .62), (-.03, -.28, 1), -.35, .22), (.25, (.40, .88, .60), (-.03, -.30, 1), -.35, .24)]
BELAH_ = [(-.34, (.42, 1.72, -.10), (-.05, .75, -.60), .35, -.18), (-.12, (.42, 1.80, -.12), (-.05, .70, -.70), .35, -.20), (.0, (.18, 1.42, .66), (-.10, .45, .9), -.12, .18), (.12, (.15, .95, .72), (-.10, -.30, .95), -.2, .30)]

P1 = V(0, 0, -1.75)                                                            # Zems berhenti di sini
MA, MB = P1 + V(.10, 0, -1.95), P1 + V(-.10, 0, -3.35)                         # penyabet dan penusuk
AYUN_M = V(.05, 2.25, -.9)


@lru_cache(None)
def _tombak_i(i, t0):
    b = HL.Bisu()
    b.eye, b.hitung = V(0, 99, 0), True
    (_, tg, D), _, _ = penyerang(b, t0 + i * .06, t0, MB, MB + V(-.3, 0, -8), 0, TUSUK_, toleh=P1)
    return np.r_[tg[1], unit(D)]


def _tombak_b(T, t0):
    """Titik di gagang tombak penusuk yang diinjak Zems: (letak, arah)."""
    x = float(np.clip((T - t0) / .06, 0, 14.99))
    q = lerp(_tombak_i(int(x), t0), _tombak_i(int(x) + 1, t0), x - int(x))
    return q[:3], unit(q[3:])


Z1, Z2 = V(0, 0, -.95), V(0, 0, -1.35)                                         # tempat tendangan pertama dan kedua
SK1, SK2, SK3 = Z1 + V(.10, 0, -1.75), Z2 + V(-1.70, 0, -.55), P1 + V(1.75, 0, -.35)
SK4 = P1 + V(-1.0, 0, -1.55)


def _tapak(T, t0, awal, akhir, h, R, kena, sisi, turun=.32, naik=.26):
    """Lintasan telapak kaki penendang: lutut diangkat, dilontarkan tepat di t0, lalu turun ke tempat baru."""
    u, w, x = ease(t0 - naik, t0 - .09, T), ease(t0 - .085, t0 + .005, T), ease(t0 + .09, t0 + turun, T)
    lipat = h + R @ V(-.17 * sisi, -.42, .52)
    p = lerp(lerp(awal, lipat, u), kena, w)
    p = lerp(p, akhir, x) + V(0, .25 * sin(pi * x), 0)
    return p, (1.15 * u * (1 - x) if 0 < u and x < 1 else None)


def _zawal(T):
    """Tiga tendangan pembuka: depan, samping, lalu putaran penuh; kedua tangan tetap di saku."""
    C = lambda t: waktu("laga", t)
    a, b, c = C(T_K1), C(T_K2), C(T_K3)
    h = pinggul(T, (a - .70, *(Z1 + V(0, 1.34, 1.1))), (a - .30, *(Z1 + V(0, 1.27, .42))), (a - .12, *(Z1 + V(0, 1.20, .10))), (a, *(Z1 + V(-.02, 1.40, -.12))), (a + .12, *(Z1 + V(0, 1.34, -.12))), (b - .14, *(Z2 + V(.10, 1.20, .02))), (b, *(Z2 + V(.10, 1.40, 0))), (b + .11, *(Z2 + V(.06, 1.34, 0))),
                (c - .16, *(P1 + V(-.08, 1.14, .08))), (c - .02, *(P1 + V(-.10, 1.48, .04))), (c + .12, *(P1 + V(-.10, 1.42, .04))), (c + .34, *(P1 + V(0, 1.20, 0))), (c + .6, *(P1 + HIP)))
    yaw = kw(T, (a - .3, 0), (a, .10), (b - .22, .05), (b - .02, .85), (b + .09, .85), (b + .17, 1.0), (c - .17, 2.0), (c - .02, 4.75), (c + .07, 6.5), (c + .30, 2 * pi), (c + 1, 2 * pi))
    lean = kw(T, (a - .16, .10), (a, -.42), (a + .10, -.36), (a + .28, .05), (b - .14, .08), (b, -.40), (b + .09, -.36), (b + .19, 0), (c - .14, .16), (c, -.30), (c + .14, -.20), (c + .34, .06), (c + .55, 0))
    miring = kw(T, (b - .1, 0), (b, -.16), (b + .1, -.14), (b + .22, 0), (c - .1, 0), (c, .34), (c + .12, .26), (c + .32, 0))
    R = rot(pi + yaw) @ roll(miring) @ tilt(lean)
    kn0, kr0, kn1, kr1 = Z1 + V(.21, 0, .38), Z1 + V(-.21, 0, .05), Z2 + V(.21, 0, -.05), P1 + V(-.21, 0, .10)
    kn2 = P1 + V(.21, 0, -.05)
    r = _tapak(T, a, kn0, kn1, h, R, SK1 + V(0, 1.95, .42), 1, .34)
    l = _tapak(T, b, kr0, kr1, h, R, SK2 + V(.48, 2.05, .12), -1, .34)
    if T > c - .28:
        q = SK3 + V(-.42, 2.15, 0) if T < c + .05 else lerp(SK3 + V(-.42, 2.15, 0), SK4 + V(.35, 2.0, .42), ease(c + .02, c + .08, T))
        r = _tapak(T, c, kn1, kn2, h, R, q, 1, .36)
    return h, R, [r, l]


def _zlaga(T):
    """Gerak Zems di babak 1 (detik cerita): merebah menghindari sabetan, melompat ke gagang tombak, menendang, berputar, menendang ke belakang."""
    C = lambda t: waktu("laga", t)
    A, B1, I, K, P = C(T_AYUN), C(T_TUSUK), C(T_INJAK), C(T_TENDANG), C(T_PUTAR)
    Q = C(T_NAIK)                                                              # bangkit dari merebah sambil menendang penyabet
    if T < A - .32:
        return _zawal(T)
    yaw = pi
    tj, D = _tombak_b(max(T, B1 + .02), B1)
    s0 = tj + D * 1.02 + V(0, .07, 0)                                          # pijakan di gagang tombak
    s1 = tj + D * .62 + V(0, .07, 0)
    rebah = kw(T, (A - .30, 0), (A - .06, -1.18), (A + .05, -1.22), (A + .14, -1.08), (Q, -.50), (Q + .07, -.34), (Q + .20, .05), (Q + .3, 0))
    lompat = V(0, .80, 0)
    L1 = MB + V(.15, 0, .35)                                                   # tempat mendarat sesudah menendang
    h = pinggul(T, (A - .32, *(P1 + HIP)), (A - .06, *(P1 + V(0, .98, .05))), (A + .14, *(P1 + V(0, 1.0, .05))), (Q, *(P1 + V(0, 1.30, -.06))), (B1 + .01, *(P1 + V(0, 1.62, -.05))), (.5 * (B1 + I), *(.52 * P1 + .48 * s0 + V(0, 2.15, .05))), (I - .07, *(s0 + V(0, 1.62, .10))),
                (I + .02, *(s0 + V(0, 1.12, .02))), (I + .16, *(s0 + V(0, 1.30, -.05))), (K - .10, *(s1 + V(0, 1.30, .05))), (K + .03, *(s1 + V(0, 1.42, .02))), (K + .18, *(s1 + V(0, 1.30, -.25))), (K + .36, *(L1 + V(0, 1.10, .1))), (P - .16, *(L1 + V(0, 1.22, 0))), (P + .08, *(L1 + V(0, 1.40, 0))), (P + .30, *(L1 + V(0, 1.22, 0))), (P + .7, *(L1 + HIP)))
    lean = kw(T, (B1 - .12, 0), (B1 + .10, .20), (I, .05), (K - .14, -.10), (K + .02, -.55), (K + .20, -.10), (P - .16, .10), (P + .04, -.45), (P + .28, 0))
    putar_ = 2 * pi * ease(P - .20, P + .26, T)
    miring = kw(T, (P - .18, 0), (P + .02, .55), (P + .16, .35), (P + .32, 0))
    R = rot(yaw - putar_) @ roll(miring) @ tilt(lean + rebah)
    kn, kr = P1 + V(.21, 0, -.05), P1 + V(-.21, 0, .10)                        # telapak kanan dan kiri di tanah
    X_ = R[:, 0]
    gantung = lambda d, z, y: h + R @ V(.17 * d, y, z)
    # kaki kanan
    if T < Q - .20:
        r = (kn, None)
    elif T < I:
        u = ease(Q - .20, Q - .08, T)
        k_ = ease(Q - .085, Q + .005, T)
        x = ease(Q + .07, B1 + .14, T)
        w = ease(I - .20, I - .01, T)
        q = lerp(lerp(kn, h + R @ V(-.17, -.42, .52), u), MA + V(-.02, 2.0, .55), k_)
        r = (lerp(lerp(q, gantung(-1, .30, -.86), x), s0 + V(.02, 0, .0), w), lerp(1.15 * u, .25, x) * (1 - w))
    elif T < K + .30:
        u = ease(K - .26, K - .10, T)
        w = ease(K - .09, K + .02, T)
        x = ease(K + .12, K + .30, T)
        q = lerp(lerp(s0, h + V(.10, -.35, -.62), u), KEPALA_B + V(.02, -.30, .42), w)
        r = (lerp(q, L1 + V(.20, 0, -.10), x), 1.15 * u * (1 - x))
    elif T < P - .16:
        r = (L1 + V(.20, 0, -.10), None)
    elif T < P + .40:                                                          # tendangan berputar: kaki kanan lurus mendatar
        u = ease(P - .16, P - .04, T) * (1 - ease(P + .20, P + .38, T))
        r = (lerp(L1 + V(.20, 0, -.10), h + rot(yaw - putar_) @ V(-.95, .42, .82), u), .9 * u if u > .02 else None)
    else:
        r = (L1 + V(.20, 0, -.10), None)
    # kaki kiri
    if T < B1 - .02:
        l = (kr, None)
    elif T < I + .04:
        u = ease(B1 - .02, B1 + .12, T)
        w = ease(I - .16, I + .02, T)
        l = (lerp(lerp(kr, gantung(1, .10, -.80), u), s1 + V(-.02, 0, 0), w), .2 * u * (1 - w))
    elif T < K + .36:
        x = ease(K + .14, K + .36, T)
        l = (lerp(s1 + V(-.02, 0, 0), L1 + V(-.20, 0, .10), x) + V(0, .30 * sin(pi * x), 0), .3 * sin(pi * x))
    else:
        l = (L1 + V(-.20, 0, .10) if not P - .18 < T < P + .36 else h * V(1, 0, 1) + V(0, .0 + .10 * denyut(P - .16, P + .3, T), 0), None)
    return h, R, [r, l]


KEPALA_B = MB + V(-.02, 2.95, .10)                                             # kepala penusuk yang ditendang
SERANG2 = [(P1 + V(-1.95, 0, -3.30), V(-9, 0, -5), 1, .0), (P1 + V(1.95, 0, -3.10), V(3.5, 0, -10), 3, .02), (P1 + V(1.3, 0, -5.0), V(5, 0, -12), 1, .04), (P1 + V(-1.3, 0, -5.05), V(-5, 0, -12), 3, .05)]


def laga(m, T):
    C = lambda t: waktu("laga", t)
    seting(m, T)
    A, B1, I, K, P = C(T_AYUN), C(T_TUSUK), C(T_INJAK), C(T_TENDANG), C(T_PUTAR)
    rk, nm = HL.merekam(), getattr(m, "shot", "")
    h, R, kk = _zlaga(T)
    zems_bebas(m, T, h, R, kk, "zl", rasa=dict(mata=.70, lirik=(0, -.4 * denyut(I - .1, K - .1, T))))
    # tiga penyerang pertama hancur satu per satu, tepat di tiap ketuk
    k1, k2, k3 = C(T_K1), C(T_K2), C(T_K3)
    for j, (t0, p, d, rg, kn_, dt, v) in enumerate(((k1, SK1, V(.4, 0, -9), 1, BELAH_, .06, V(.6, 3.6, -10.5)), (k2, SK2, V(-9, 0, -4), 3, BELAH_, .06, V(-10.5, 3.6, -1.5)), (k3, SK3, V(9, 0, -4), 1, BELAH_, .07, V(10.0, 3.8, -1.0)), (k3 + .07, SK4, V(-2, 0, -9), 0, TUSUK_, .10, V(-6.0, 3.8, -8.0)))):
        if T < t0:
            penyerang(m, T, t0 + dt, p, p + d, rg, kn_, "Sprint_Loop", toleh=P1)
        else:
            pecah(m, T - t0, p, ke(p, P1), v, 60 + j, alat=Pj.ALAT[rg], n=18, habis=(1.3, 1.8))
    # penyabet: tebasannya lewat di atas badan Zems, lalu ia ditendang saat Zems bangkit
    tA = C(T_NAIK)
    if A - 1.3 < T < tA:
        penyerang(m, T, A, MA, MA + V(.4, 0, -8), 1, SAPU_, toleh=P1)
    elif T >= tA:
        pecah(m, T - tA, MA, 0, V(3.5, 4.2, -9.0), 5, alat="golok", habis=(1.2, 1.7))
    if B1 - 1.3 < T < K:
        penyerang(m, T, B1, MB, MB + V(-.3, 0, -8), 0, TUSUK_, toleh=P1, rasa="galak" if T < I + .1 else "takut")
    elif T >= K:
        pecah(m, T - K, MB, 0, V(0, 3.4, -10.5), 6, alat="tombak", n=22)
    for j, (p, d, rg, dt) in enumerate(SERANG2):
        t1 = P + dt * .6
        if P - 1.6 < T < t1:
            penyerang(m, T, P + .06, p, p + d, rg, BELAH_, "Sprint_Loop", toleh=MB)
        elif T >= t1:
            u = unit(p - MB + V(0, 0, 1e-3))
            pecah(m, T - t1, p, ke(p, MB), u * 8.5 + V(0, 3.8, 0), 10 + j, alat=Pj.ALAT[rg])
    # barisan belakang
    z = np.minimum(PASUKAN[:, 2], PASUKAN[:, 2] - 10.5 + 8.2 * (T - F0 + .3))
    p = np.stack((PASUKAN[:, 0], 0 * z, z), 1)
    lari = z < PASUKAN[:, 2] - 1e-6
    for g_, i in (("lari", lari), ("siaga", ~lari)):
        if i.any():
            Pj.pasukan(m, p[i], 0.0, g_, T, 6 + int(g_ != "lari"), dekat=9.0, laju=1.25 if g_ == "lari" else 1.0)
    for j in range(8):
        debu(m, V(-4 + 1.15 * j, 0, -13 + 1.2 * j), T - F0 - .10 * j, 1.8, 6, .8, .45)
    for t, c, r in ((I, _tombak_b(I, B1)[0] * V(1, 0, 1), 1.0), (K + .34, MB, 1.5), (P, MB, 2.4), (A - .1, P1, 1.0)):
        debu(m, c, T - t, r, 9, .7, .5)
    alas_es(m)
    ratu(m, T, VF + V(0, ALAS, 0), 0, id="vl", rasa=dict(marah=.9, senyum=.4 * (1 - ease(K, K + .5, T)), mata=1 + .25 * ease(P, P + .3, T)))


def jalan_(m, T, p0, yaw, fase, id="zj", **a):
    from tetap import jalan
    jalan(m, T, "zems", p0, yaw, fase, id=id, rasa=dict(BIASA, **a.pop("rasa", {})), **a)


@di_efek
def e_laga(T, eye):
    C = lambda t: waktu("laga", t)
    K, P = C(T_TENDANG), C(T_PUTAR)
    d = []
    for j, (t0, c) in enumerate(((C(T_K1), SK1 + V(0, 1.95, .40)), (C(T_K2), SK2 + V(.45, 2.05, .1)), (C(T_K3), SK3 + V(-.40, 2.1, 0)), (C(T_K3) + .07, SK4 + V(.3, 2.0, .4)), (C(T_NAIK), MA + V(0, 2.0, .5)))):
        d += X.pukulan(c, T - t0, 1.35, X.ES_, 0, 34, benih=30 + j, kilat=.35, laju=1.6) + X.cincin_suar(c, T - t0, 3.6, X.ES_, .24, .05)
    d += X.dinding_kejut(P1, T - C(T_K3), X.ES_, 4.0, .9, .35)
    d += X.pukulan(KEPALA_B + V(0, 0, .35), T - K, 1.5, X.ES_, 0, 34, benih=5, kilat=.35, laju=1.5) + X.cincin_suar(KEPALA_B + V(0, 0, .3), T - K, 3.4, X.ES_, .22, .05, V(0, .2, -1))
    d += X.cincin_suar(MB + V(0, 1.7, .3), T - P, 4.6, X.ES_, .30, .05, V(0, 1, 0)) + X.dinding_kejut(MB, T - P, X.ES_, 4.5, 1.0, .4)
    for j, (p, _, _, dt) in enumerate(SERANG2):
        d += X.pukulan(p * .85 + MB * .15 + V(0, 1.8, 0), T - P - dt * .6, .8, X.ES_, 0, 16, benih=j, kilat=.4, laju=1.5)
    return d


laga2 = laga3 = laga4 = laga5 = laga6 = laga7 = laga8 = laga9 = laga

# ------------------------------------------------------------ babak 2: dikepung, melompat, satu hentakan tumit
PR = V(0, 0, -5.0)
_LING = [(360 * (j + .5) / 12 + 7 * sin(5 * j), (0, 1, 3, 2, 1, 0, 3, 1, 2, 3, 0, 1)[j]) for j in range(12)]
SISA = _baris(5, -12.2)
GL = V(0, 0, -14.6)                                                            # tempat raksasa es terbentuk
SG = 4.2


def _arah(d):
    a = np.deg2rad(d)
    return V(sin(a), 0, cos(a))


TUSUK_ATAS = [(-.34, (.46, 1.05, -.42), (-.05, .10, 1), .4, 0), (-.10, (.46, 1.10, -.45), (-.04, .10, 1), .4, 0), (.0, (.38, 1.05, .60), (-.08, .16, 1), -.3, .18), (.3, (.38, 1.03, .58), (-.08, .15, 1), -.3, .18)]


def _zring(T):
    C = lambda t: waktu("ring", t)
    J, N, H = C(T_LOMPAT), C(T_BERADU), C(T_TUMIT)
    h = pinggul(T, (J - .30, *(PR + HIP)), (J - .06, *(PR + V(0, 1.08, 0))), (J + .06, *(PR + V(0, 1.75, 0))), (N, *(PR + V(0, 6.2, 0))), (.5 * (N + H), *(PR + V(0, 6.0, 0))), (H, *(PR + V(0, 1.12, 0))), (H + .10, *(PR + V(0, 1.0, 0))), (H + .55, *(PR + HIP)))
    th = kw(T, (J, 0), (N - .02, pi * .92), (N + .10, pi * 1.18), (H - .06, 2 * pi - .10), (H, 2 * pi), (H + .4, 2 * pi))
    pt = kw(T, (J, 0), (N, .5), (H, 0), (H + .4, 0))
    R = rot(pi + pt) @ tilt(float(th))
    tanah = [PR + V(.20, 0, -.08), PR + V(-.20, 0, .08)]
    lok = lambda x, y, z: h + R @ V(x, y, z)
    lipat = kw(T, (J - .02, 0), (J + .14, 1), (N, .55), (H - .16, .30), (H - .05, 1.0), (H, 1.0))
    if T < J - .02:
        kk = [(tanah[0], None), (tanah[1], None)]
    elif T < H:
        w = ease(H - .13, H - .01, T)
        a = lok(-.17, -1.05 + .55 * lipat * (1 - w), .15 + .40 * lipat * (1 - w))
        b = lok(.17, -1.15 + .25 * lipat, .02 - .10 * lipat)
        kk = [(lerp(a, tanah[0], w), .5 * (1 - w)), (lerp(b, tanah[1] + V(0, .25, .25), w), .2 * (1 - w))]
    else:
        kk = [(tanah[0], None), (tanah[1] + V(0, .25, .25) * (1 - ease(H, H + .12, T)), None)]
    return h, R, kk


def ring(m, T):
    C = lambda t: waktu("ring", t)
    J, N, H = C(T_LOMPAT), C(T_BERADU), C(T_TUMIT)
    rk, nm = HL.merekam(), getattr(m, "shot", "")
    d_ = ease(H - .03, H + .02, T) * (1 - ease(H + .35, H + .7, T))
    seting(m, T, .55 * d_, .10 * exp(-abs(T - H) / .05), tuple(PR + V(0, .5, 0)))
    h, R, kk = _zring(T)
    zems_bebas(m, T, h, R, kk, "zr", daya=d_, angin=d_, rasa=dict(mata=.66, lirik=(.6 * sin(5 * (T - J)) * (T < J), 0)))
    for j, (a, rg) in enumerate(_LING):
        e = _arah(a)
        r1 = (3.35, 2.75, 2.75, 3.35)[rg]
        p = PR + r1 * e
        tk = H + .003 * (j % 4)
        if T < tk:
            penyerang(m, T, N, p, p + 9 * e, rg, TUSUK_ATAS if rg in (0, 2) else BELAH_, "Sprint_Loop" if j % 2 else "Jog_Fwd_Loop", toleh=PR)
        else:
            pecah(m, T - tk, p, ke(p, PR), e * (7.5 + j % 3) + V(0, 5.5 + .8 * (j % 4), 0), 40 + j, alat=Pj.ALAT[rg], n=10, habis=(1.1, 1.5))
    r = np.linalg.norm(SISA - PR, axis=1)
    tk = H + (r - 5) / 26
    i = T < tk
    if i.any():
        Pj.pasukan(m, SISA[i], 0.0, "siaga", T, 9, dekat=8.0)
    if not rk:
        for j in np.where(~i)[0]:
            u = unit(SISA[j] - PR)
            pecah(m, T - tk[j], SISA[j], 0, u * 6.0 + V(0, 4.6, 0), 70 + int(j), alat=("tombak", "golok", "gada")[j % 3] if j % 2 else None, n=3, habis=(.85, 1.2))
    debu(m, PR, T - H, 4.8, 16, 1.0, .5)
    debu(m, PR, T - J, 1.4, 8, .7, .45)
    u = ease(C(T_BENTUK) - .16, C(T_BENTUK) + .10, T)
    kumpul(m, T, C)
    alas_es(m)
    ratu(m, T, VF + V(0, ALAS, 0), 0, id="vr", ka=lerp(V(-.98, 1.55, .42), V(-.90, 2.55, .75), u), D=lerp(V(-.30, 1, .10), V(-.12, 1, .42), u), nyala=u, ki=tuple(lerp(V(.56, 1.52, .22), V(.85, 2.35, .7), u)), jari=(None, "kertas"), rasa=dict(marah=1.0, senyum=-.3, buka=.6 * u, mata=1 + .3 * ease(H, H + .2, T) - .2 * u))


ring2 = ring3 = ring4 = ring5 = ring6 = ring


@lru_cache(None)
def _kumpul():
    n = 95
    q = np.random.default_rng(8).random((7, n))
    a = 2 * pi * q[0]
    dari = np.stack((8.0 * (q[1] + .25) * np.sin(a), .25 + 0 * a, -11 + 8.5 * (q[1] + .15) * np.cos(a)), 1)
    B_ = Es.TUBUH[np.arange(n) % len(Es.TUBUH)]
    ke_ = GL + SG * 1.12 * (B_[:, :3] * V(1.45, 1, 1.2) + .20 * (q[[3, 4, 5]].T - .5) * V(1, 1, 1))
    return dari, ke_, SG * 1.05 * B_[:, 3] * (.75 + .5 * q[2]), q


def kumpul(m, T, C):
    """Pecahan es di tanah terhisap berputar menjadi satu raksasa."""
    t0, t1 = C(T_BENTUK) - .06, C(T_RAUNG) - .10
    if T < t0 or HL.merekam():
        return
    dari, tuju, uk, q = _kumpul()
    s = t0 + .02 + .55 * (t1 - t0) * (.35 * q[6] + .65 * np.clip(tuju[:, 1] / 11, 0, 1))
    u = np.clip((T - s) / (.45 * (t1 - t0)), 0, 1)
    e = u * u * (3 - 2 * u)
    pp = dari * (1 - e)[:, None] + tuju * e[:, None]
    w = np.sin(pi * e)
    sud = 2.6 * w + 6 * q[0]
    pp = pp + np.stack((2.4 * w * np.cos(sud), 2.2 * w, 2.4 * w * np.sin(sud)), 1)
    pp[:, 1] += .25 * (u <= 0) * np.maximum(0, np.sin(14 * T + 9 * q[1])) * ease(t0, t0 + .2, T)
    R = Es.putaran((q[[3, 4, 5]].T - .5) * 9 * (1 - e)[:, None])
    b = uk * (.28 + .72 * e) * ease(t0 - .15, t0 + .1, T)
    ok = np.linalg.norm(pp - m.eye, axis=1) > 1.6 + 2 * b
    for j in range(3):
        i = ok & (np.arange(len(pp)) % 3 == j)
        tabur(m, serpihan(j), pp[i], R[i], b[i])


@di_efek
def e_ring(T, eye):
    C = lambda t: waktu("ring", t)
    N, H = C(T_BERADU), C(T_TUMIT)
    d = X.pukulan(PR + V(0, 1.75, 0), T - N, 1.7, X.ES_, 0, 40, benih=3, kilat=.5, laju=1.6) + X.cincin_suar(PR + V(0, 1.75, 0), T - N, 4.0, X.ES_, .35, .05, V(0, 1, 0))
    d += X.dinding_kejut(PR, T - H, X.ES_, 15.0, 3.0, .8) + X.tanah_retak(PR, T - H, X.ES_, 6.0, 1.6) + X.pukulan(PR + V(0, .3, 0), T - H, 2.8, X.ES_, 0, 50, benih=4, kilat=.3, laju=2.0)
    t0, t1 = C(T_BENTUK) - .06, C(T_RAUNG)
    if t0 < T < t1:
        d += X.tersedot(GL + V(0, 6, 0), T, 7.0, X.UNGU_, 46, 1.6, benih=3, kuat=ease(t0, t0 + .3, T))
        d += X.suar_diam(VF + V(-1.9, ALAS + 5.4, 1.2), 1.7, X.UNGU_, .7 * ease(t0, t0 + .15, T))
    return d


# ------------------------------------------------------------ babak 3: raksasa es
P3 = V(2.7, 0, -6.0)                                                           # Zems berdiri saat tinju turun
P4 = V(0, 0, -4.6)                                                             # tempat mendarat terakhir
TINJU = P3 + V(.10, 1.05, -.10)


def _raksasa(T):
    """Sikap raksasa pada detik cerita T."""
    C = lambda t: waktu("golem", t)
    R_, S_, K = C(T_RAUNG), C(T_TINJU), C(T_KAPAK)
    bangkit = kw(T, (R_ - .5, 0), (R_ + .05, 0), (R_ + .45, 1), (R_ + .95, 1), (R_ + 1.25, 0), (99, 0))
    angkat = kw(T, (S_ - .62, 0), (S_ - .22, 1), (S_ - .12, 1), (S_, 0))
    turun = ease(S_ - .13, S_, T)
    kena = ease(K - .005, K + .32, T)
    kaget = ease(C(T_LARI) + .2, C(T_LARI) + .65, T) * (1 - kena)
    return dict(condong=.10 - .30 * bangkit - .20 * angkat + .52 * turun + .12 * kena, puntir=.10 * sin(1.3 * T) - .50 * angkat + .22 * turun, bob=.06 + .10 * angkat + .30 * turun + .22 * kena,
                kiri=dict(w=turun, angkat=angkat), bangkit=bangkit, tunduk=-.12 * bangkit + .20 * turun - .10 * angkat + .55 * kena, toleh=.75 * kaget, kaget=kaget)


def raksasa_es(m, T, o=GL, yaw=0.0, gambar=True):
    q = _raksasa(T)
    v, rig = Pj.pose_klip("Sword_Idle", .3)
    A = rot(yaw)
    simpan = {}

    def ubah(v, rig):
        v = v.copy()
        v[1] -= q["bob"]
        for i, d in ((6, -1), (9, 1)):                                         # kaki mengangkang
            v[i], v[i + 2] = .42 * d, .10 - .18 * d
            rig["telapak"] = dict(rig["telapak"])
            rig["telapak"][d] = rot(.25 * d)
        v[7] = v[10] = 0.0
        rig["B"] = tilt(.5 * q["condong"])
        rig["D"] = D = rot(q["puntir"]) @ tilt(q["condong"])
        rig["H"] = rot(.4 * q["puntir"] + q["toleh"]) @ tilt(.55 * q["condong"] + q["tunduk"])
        hip = v[0:3]
        sh = [hip + D @ V(.46 * 1.42 * d, .88, 0) for d in (-1, 1)]
        b, a_ = q["bangkit"], q["kiri"]["angkat"]
        kn = sh[0] + D @ lerp(V(-.45, -1.25, .35), V(-1.05, .30, .35), b)
        ki = sh[1] + D @ lerp(V(.45, -1.25, .35), V(1.05, .30, .35), b)
        ki = lerp(ki, sh[1] + D @ V(.25, 1.10, -.55), a_)
        ki = lerp(ki, (A.T @ (TINJU - o)) / SG, q["kiri"]["w"])
        v[12:15], v[15:18] = kn, ki
        rig["siku"] = {-1: D @ V(-1, -.3, -.6), 1: D @ V(1, .25, -.35)}
        simpan.update(sh=o + SG * (A @ sh[1]), D=A @ D)
        return v, rig
    b = m if gambar else HL.Bisu()
    if not gambar:
        b.eye, b.hitung = V(0, 99, 0), True
    c, tg, _ = (Pj.satu if gambar else _satu0)(b, "Sword_Idle", .3, o, A, SG, 9, "takut" if q["kaget"] > .5 else "galak", None, ubah=ubah)
    return c, tg[1], simpan.get("sh", o), A @ rot(.4 * q["puntir"] + q["toleh"]) @ tilt(.55 * q["condong"] + q["tunduk"])


_satu0 = Pj.satu


@lru_cache(None)
def _lengan_i(i):
    c, h, s, H = raksasa_es(None, i / 30, gambar=False)
    return np.r_[c, h, s, H[:, 1]]


def lengan(T):
    """(kepala, kepalan, bahu, arah atas kepala) raksasa di dunia."""
    x = T * 30
    q = lerp(_lengan_i(int(x)), _lengan_i(int(x) + 1), x - int(x))
    return q[:3], q[3:6], q[6:9], unit(q[9:])


def _zgolem(T):
    from engine.animation import steps
    C = lambda t: waktu("golem", t)
    S_, L, U, K, D_ = C(T_TINJU), C(T_LARI), C(T_LEPAS), C(T_KAPAK), C(T_DARAT)
    c, kp, bh, atas = lengan(T)
    ax = unit(bh - kp)
    n = unit(V(0, 1, 0) - ax * ax[1])
    sisi_ = np.cross(ax, n)
    muka_ = lambda u: lerp(kp, bh, u) + n * float(np.interp(u, [-.1, 0, .16, .3, .8, 1, 1.15], [.80, .86, .66, .62, .70, 1.22, 1.30]))
    S1 = S_ + .34                                                              # mendarat di kepalan
    yaw0 = pi
    yl = float(np.arctan2(ax[0], ax[2]))
    if T < S_ - .16:
        h, R = P3 + V(0, 1.36, 0), rot(yaw0)
        kk = [(P3 + V(.20, 0, -.05), None), (P3 + V(-.20, 0, .05), None)]
    elif T < S1:
        h = pinggul(T, (S_ - .30, *(P3 + HIP)), (S_ - .10, *(P3 + V(0, 1.10, 0))), (S_ + .04, *(P3 + V(0, 3.9, .25))), (S_ + .16, *(P3 + V(0, 4.3, .1))), (S1, *(muka_(0) + V(0, 1.18, 0))))
        R = rot(yaw0) @ tilt(.12 * denyut(S_ - .1, S1, T))
        w = ease(S1 - .12, S1, T)
        lp = ease(S_ - .12, S_ + .02, T)
        g_ = [lerp(P3 + V(.20 * d, 0, -.05 * d), h + R @ V(-.17 * d, -.92 - .12 * d, .30 * d), lp) for d in (1, -1)]
        kk = [(lerp(g_[0], muka_(.03) - .20 * sisi_ * -1, w), .2 * lp * (1 - w)), (lerp(g_[1], muka_(-.02) + .20 * sisi_ * -1, w), .2 * lp * (1 - w))]
    elif T < U:
        fs = 5.0 * ease(L - .04, U, T) ** 1.0 * 1.0
        fs = 5.0 * float(np.clip((T - L) / (U - L), 0, 1)) ** 1.15
        at = lambda j, d: muka_(-.05 + .205 * (j + .5) if fs > 0 else 0) + .17 * d * -sisi_ * -1
        lari_ = ease(L - .05, L + .15, T)
        pos = muka_(.205 * fs - .02)
        h = pos + V(0, 1.18 + .06 * lari_ + .10 * abs(sin(pi * fs)) * lari_, 0) + .10 * lari_ * ax
        R = rot(lerp(yaw0, yaw0 + (yl - yaw0 + pi) % (2 * pi) - pi, ease(S1, L, T))) @ tilt(.30 * lari_) @ roll(.06 * sin(pi * fs))
        if fs <= 0:
            kk = [(muka_(.03) + .20 * sisi_, 0), (muka_(-.02) - .20 * sisi_, 0)]
        else:
            q = steps(fs, lambda j, d: muka_(.205 * (j + .5) - .03) - .16 * d * sisi_ * (1 if True else 1), contact=.75)
            kk = [(q[0][0], -.25), (q[1][0], -.25)]
    else:
        cr = c + atas * .52 * SG * .92                                         # ubun-ubun
        a0 = muka_(1.0) + V(0, 1.25, 0)
        pu = cr + V(-.4, 4.6, .6)
        if T < K:
            h = pinggul(T, (U - .1, *(a0 - V(0, .15, 0))), (U, *a0), (.45 * U + .55 * K, *pu), (K, *(cr + V(0, 1.02, .55))))
            th = 2 * pi * ease(U + .04, K - .06, T) ** 1.0
            R = rot(lerp(yl, yaw0, ease(U, K, T))) @ tilt(float(th) + .10)
            w = ease(K - .16, K, T)
            lp = denyut(U, K - .05, T)
            a = h + R @ lerp(V(-.17, -1.15 + .45 * lp, .10 + .45 * lp), V(-.12, .35, 1.15), ease(K - .26, K - .12, T))
            kk = [(lerp(a, cr + V(0, .04, 0), w), lerp(.4, 1.0, ease(K - .26, K - .12, T)) * (1 - .8 * w)), (h + R @ V(.17, -1.10 + .35 * lp, -.10 + .15 * lp), .1)]
            if T < U + .14:                                                    # telapak kaki lepas dari bahu tanpa melompat
                k0, x = _zgolem(U - 1e-4)[2], ease(U, U + .14, T)
                kk = [(lerp(p0, p1, x), lerp(r0 or 0, r1 or 0, x)) for (p0, r0), (p1, r1) in zip(k0, kk)]
        else:
            cr = lengan(K)[0] + lengan(K)[3] * .52 * SG * .92
            h = pinggul(T, (K, *(cr + V(0, 1.02, .55))), (K + .06, *(cr + V(0, 1.05, .60))), (lerp(K, D_, .40), *(lerp(cr, P4, .30) * V(1, 0, 1) + V(0, cr[1] + 3.0, 0))), (lerp(K, D_, .72), *(lerp(cr, P4, .70) * V(1, 0, 1) + V(0, .55 * cr[1] + 1.6, 0))), (D_, *(P4 + V(0, .98, 0))), (D_ + .10, *(P4 + V(0, .92, 0))), (D_ + .50, *(P4 + V(0, 1.30, 0))), (D_ + .8, *(P4 + HIP)))
            x = ease(K + .05, D_ - .02, T)
            R = rot(pi + pi * x) @ tilt(-2 * pi * ease(K + .07, D_ - .04, T) + .30 * denyut(D_ - .02, D_ + .5, T))
            w = ease(D_ - .10, D_, T)
            l0 = ease(K + .04, K + .14, T)
            tn = [P4 + V(-.21, 0, .12), P4 + V(.21, 0, -.12)]
            a = lerp(cr + V(0, .04, 0), h + R @ V(-.17, -.75, .45), l0)
            b_ = h + R @ V(.17, -.90, .20)
            kk = [(lerp(a, tn[0], w), .5 * (1 - w) if T < D_ else None), (lerp(b_, tn[1], w), .2 * (1 - w) if T < D_ else None)]
    return h, R, kk




def _letak_duri(T, j):
    """Letak duri ke-j di lengan raksasa: tepat di belakang langkah Zems saat duri itu muncul."""
    C = lambda t: waktu("golem", t)
    L, U_ = C(T_LARI), C(T_LEPAS)
    u = .205 * 5 * float(np.clip((C(T_DURI[j]) - L) / (U_ - L), 0, 1)) ** 1.15 - .13
    _, kp, bh, _ = lengan(T)
    ax = unit(bh - kp)
    n = unit(V(0, 1, 0) - ax * ax[1])
    return lerp(kp, bh, u) + .35 * n, n, ax


def duri_lengan(m, T):
    """Duri es menyembul dari lengan raksasa, mengejar kaki Zems."""
    C = lambda t: waktu("golem", t)
    for j, t0 in enumerate(T_DURI):
        x = ease(C(t0) - .02, C(t0) + .06, T)
        if x > 0:
            p, n, ax = _letak_duri(T, j)
            s = np.cross(ax, n)
            for q, r, L in ((0, 0, 2.1), (.55, .25, 1.3), (-.55, .1, 1.5), (.25, -.35, 1.1)):
                duri(m, p + .5 * q * s + r * ax, unit(n + .55 * q * s - .25 * ax), L * x * (1 + .18 * sin(pi * min(1, (T - C(t0)) / .2))), .30, 2, .03)


def golem(m, T):
    C = lambda t: waktu("golem", t)
    S_, K, D_ = C(T_TINJU), C(T_KAPAK), C(T_DARAT)
    KP = C(T_PECAH)
    seting(m, T, .50 * ease(S_ - .26, S_ - .05, T) * (1 - ease(S_, S_ + .06, T)) + .35 * ease(K, K + .03, T) * (1 - ease(KP, KP + .5, T)), .12 * exp(-abs(T - KP) / .04), tuple(GL + V(0, 7, 2)))
    h, R, kk = _zgolem(T)
    d_ = ease(K - .10, K - .02, T) * (1 - ease(KP + .1, KP + .4, T))
    zems_bebas(m, T, h, R, kk, "zg", daya=d_, angin=.5 + .5 * d_, rasa=dict(mata=.68, lirik=(0, .6 * (T < S_ - .1))))
    if T < KP:
        if not HL.merekam():
            raksasa_es(m, T)
            duri_lengan(m, T)
    else:
        pecah(m, T - KP, GL + V(0, 0, .6), 0, V(0, 5.5, 2.2), 91, s=SG * 1.22, n=34, g=20, habis=(9, 9.6), sebar=3.4)
        for j in range(5):
            debu(m, GL + V(4 * sin(1.3 * j), 1.5, 2 + 3 * cos(1.3 * j)), T - KP - .5 - .06 * j, 5.0, 10, 1.4, .5)
    debu(m, TINJU * V(1, 0, 1), T - S_, 4.6, 18, 1.1, .6)
    debu(m, P4, T - D_, 2.6, 12, .8, .20)
    alas_es(m)
    ratu(m, T, VF + V(0, ALAS, 0), 0, id="vg", rasa=dict(marah=.9 - 1.2 * ease(K, K + .1, T), senyum=.5 * (1 - ease(S_ + .3, S_ + .8, T)), sedih=.9 * ease(K, K + .2, T), mata=1 + .35 * ease(S_ + .4, S_ + .8, T), buka=.4 * ease(K, K + .1, T)))
    if T < C(T_RAUNG) + .5 and not HL.merekam():
        for j in range(4):
            debu(m, GL + V(3 * sin(1.6 * j), 0, 3 * cos(1.6 * j)), T - C(T_RAUNG) + .15, 3.4, 9, 1.1, .5)


golem2 = golem3 = golem4 = golem5 = golem6 = golem7 = golem8 = golem9 = golem


@di_efek
def e_golem(T, eye):
    C = lambda t: waktu("golem", t)
    S_, K, KP = C(T_TINJU), C(T_KAPAK), C(T_PECAH)
    c, _, _, a = lengan(min(T, K + .3))
    cr = c + a * .5 * SG * .92
    d = X.dinding_kejut(TINJU * V(1, 0, 1), T - S_, X.UNGU_, 6.0, 1.4, .45) + X.tanah_retak(TINJU * V(1, 0, 1), T - S_, X.UNGU_, 3.8, 1.8)
    d += X.pukulan(GL + V(0, 6.5, 2), T - C(T_RAUNG), 4.0, X.UNGU_, None, 40, benih=2, kilat=.5, laju=1.6)
    d += X.pukulan(cr, T - K, 3.0, X.ES_, None, 60, benih=5, kilat=.45, laju=2.4) + X.cincin_suar(cr, T - K, 9.0, X.ES_, .30, .04, V(0, 1, 0))
    for j, t0 in enumerate(T_DURI):
        p, n, _ = _letak_duri(min(T, C(t0) + .3), j)
        d += X.pukulan(p + 1.0 * n, T - C(t0), 1.5, X.UNGU_, None, 26, benih=70 + j, kilat=.4, laju=1.6) + X.cincin_suar(p + n, T - C(t0), 3.2, X.UNGU_, .22, .05)
    if K < T < KP:
        for j in range(5):
            d += X.suar_diam(lerp(cr, GL + V(0, 3.5, 2), j / 4) + V(.8 * sin(3 * j), 0, .6), 1.6 + .5 * j, X.ES_, .55 * ease(K + .01 * j, K + .01 * j + .012, T), 1, j)
    d += X.pukulan(GL + V(0, 6, 2.5), T - KP, 7.0, X.ES_, None, 80, benih=6, kilat=.5, laju=2.6) + X.cincin_suar(GL + V(0, 6, 2), T - KP, 14.0, X.ES_, .6, .04)
    return d


def _hentak(t, e, q, fov, miring, e2, q2, fov2, miring2, lama=.12):
    """Kunci kamera saat pukulan masuk: tersentak ke susunan baru dalam sekejap."""
    return [(t - .01, e, q, fov, miring), (t + lama, e2, q2, fov2, miring2)]


BIDIKAN_LAGA = [
    bidik("laga", [(F0 - .03, (2.9, .5, -5.2), (-.1, 2.1, -.2), 58, -9), *_hentak(T_K1, (2.9, .8, -4.4), (.1, 2.0, -1.5), 54, -4, (3.6, .5, -5.0), (.1, 2.1, -1.8), 62, 5), (T_K1 + .30, (3.3, .5, -5.2), (.1, 2.1, -1.8), 60, 4)], "siang_", (0, 0, -3), 24, .06),
    bidik("laga3", [(T_K1 + .28, (-1.0, 1.3, -6.2), (-.35, 2.1, -1.4), 56, 8), *_hentak(T_K2, (-.4, 1.1, -5.7), (-.38, 2.1, -1.5), 57, 4, (.5, .6, -6.4), (-.42, 2.1, -1.5), 65, -6), (T_K2 + .20, (.8, .6, -6.4), (-.4, 2.1, -1.5), 63, -4)], "siang_", (0, 0, -3), 20, .06),
    bidik("laga4", [(T_K2 + .18, (1.0, 3.8, -5.4), (.2, 1.8, -1.8), 54, 7), *_hentak(T_K3, (1.5, 1.5, -6.0), (.4, 2.0, -1.9), 52, 4, (1.2, .6, -6.4), (.1, 2.1, -2.0), 64, -6), (T_K3 + .42, (-.3, .6, -6.0), (0, 2.1, -2.0), 58, -3)], "siang_", (0, 0, -3), 20, .06),
    bidik("laga5", [(T_K3 + .40, (4.6, 1.4, -4.6), (0, 2.1, -1.9), 56, 7), (T_AYUN - .04, (3.6, 3.4, -3.4), (.1, 1.75, -1.2), 54, 2), (T_AYUN + .30, (2.7, 4.2, -2.4), (.1, 1.7, -1.0), 52, -7)], "siang_", (0, 0, -3), 18, .07),
    bidik("laga6", [(T_AYUN + .28, (-4.3, .7, -5.4), (0, 1.9, -1.8), 55, -7), *_hentak(T_NAIK, (-4.4, .7, -5.2), (0, 2.0, -1.9), 54, -3, (-4.8, .7, -6.0), (.1, 2.4, -2.4), 63, 4), (T_INJAK + .02, (-4.8, 1.2, -6.6), (.2, 2.9, -3.6), 58, 1)], "siang_", (0, 0, -3), 20, .07),
    bidik("laga7", [(T_INJAK, (5.6, 2.6, -4.6), (.1, 3.0, -4.0), 56, 7), *_hentak(T_TENDANG, (5.2, 2.4, -5.0), (0, 3.1, -4.3), 54, 3, (6.0, 1.7, -5.6), (0, 2.9, -4.8), 64, -5), (T_TENDANG + .42, (5.4, 1.4, -6.0), (0, 2.3, -5.0), 60, -3)], "siang_", (0, 0, -4), 20, .06),
    bidik("laga8", busur((T_TENDANG + .40, MB, 215, 4.0, 5.6, (0, 1.9, -5.1), 58, -7), (T_PUTAR - .02, MB, 192, 4.4, 6.0, (0, 1.6, -5.1), 60, -3), (T_PUTAR + .12, MB, 184, 4.0, 6.8, (0, 1.4, -5.1), 68, 5), (T_PUTAR + .40, MB, 165, 4.6, 3.6, (0, 1.9, -5.1), 60, 0), (T_PUTAR + .66, MB, 150, 5.0, 1.6, (0, 2.1, -5.1), 56, 3)), "siang_", (0, 0, -5), 20, .07),
]
_J0 = T_PUTAR + .64
BIDIKAN_RING = [
    bidik("ring", busur((_J0, PR, 140, 6.8, 9.6, (0, 1.4, -5.1), 58, -10), (T_LOMPAT - .10, PR, 188, 6.0, 7.2, (0, 1.7, -5.1), 56, 0), (T_LOMPAT + .06, PR, 204, 5.6, 6.0, (0, 2.0, -5.1), 56, 4)), "siang_", (0, 0, -6), 26, .08),
    bidik("ring2", [(T_LOMPAT + .04, (2.2, .5, -9.0), (0, 3.4, -5.0), 60, -7), (T_BERADU - .03, (1.9, .5, -8.4), (0, 5.2, -5.0), 62, -2)], "siang_", (0, 0, -5), 20, .05),
    bidik("ring3", busur((T_BERADU - .05, PR, 36, 5.8, 7.6, (0, 4.9, -5.0), 58, 9), (T_BERADU + .12, PR, 28, 4.9, 7.0, (0, 5.3, -5.0), 54, 5), (T_TUMIT - .30, PR, -8, 4.2, 5.8, (0, 5.4, -5.0), 50, -5), (T_TUMIT - .16, PR, -14, 4.6, 5.2, (0, 4.4, -5.0), 54, -7)), "siang", (0, 0, -5), 20, .06),
    bidik("ring4", [(T_TUMIT - .18, (-2.4, 1.6, -11.6), (0, 2.6, -5.0), 52, 6), *_hentak(T_TUMIT, (-2.0, 1.1, -11.0), (0, 1.9, -5.0), 50, 2, (-1.6, .8, -10.4), (0, 1.8, -5.0), 60, -5), (T_TUMIT + .40, (-1.0, .9, -8.9), (0, 2.0, -5.0), 50, -2)], "siang_", (0, 0, -7), 26, .06),
    bidik("ring5", [(T_TUMIT + .38, (-3.9, 4.6, -13.6), (-2.8, 6.2, -21.5), 60, -7), (T_BENTUK + .06, (-3.4, 5.2, -14.9), (-2.8, 6.5, -21.5), 55, 0), (T_BENTUK + .24, (-3.2, 5.4, -15.3), (-2.8, 6.6, -21.5), 54, 3)], "siang", (0, 0, -18), 26, .09),
    bidik("ring6", [(T_BENTUK + .22, (1.7, 1.1, -8.6), (0, 2.4, -5.0), 50, 6), (.5 * (T_BENTUK + T_RAUNG) + .1, (1.2, 1.3, -8.1), (0, 2.5, -5.0), 46, 1), (T_RAUNG - .03, (.7, 1.5, -7.7), (0, 2.6, -5.0), 43, -4)], "siang_", (0, 0, -6), 24, .10),
]


def _pz(t, x=0, y=0, z=0):
    """Letak pinggul Zems pada detik video t, digeser d: dipakai kamera."""
    return tuple(_zgolem(waktu("golem", t))[0] + V(x, y, z))


_UB = lengan(waktu("golem", T_KAPAK))[0] + V(0, 2.2, 0)
_tl, _t2 = T_LARI, T_DURI[1]
BIDIKAN_GOLEM = [
    bidik("golem", [(T_RAUNG - .05, (-1.0, .5, -1.6), (.6, 7.4, -14), 66, -9), (T_RAUNG + .08, (-1.5, .7, -.4), (.5, 7.0, -14), 74, -3), (T_TINJU - .50, (-1.0, .7, -.8), (.8, 7.0, -14), 66, 2), (T_TINJU - .30, (-.2, .6, -1.0), (1.4, 7.0, -13), 64, 5)], "siang", (0, 0, -10), 32, .07),
    bidik("golem2", [(T_TINJU - .32, (3.9, .7, -9.8), (2.7, 2.6, -6.2), 50, -7), (T_TINJU - .12, (3.7, .8, -9.4), (2.7, 2.7, -6.2), 48, -2), (T_TINJU + .02, (3.8, .8, -9.6), (2.7, 3.0, -6.2), 54, 4)], "siang_", (0, 0, -9), 30, .05),
    bidik("golem3", [(T_TINJU - .03, (6.4, 1.0, -9.4), (2.6, 2.2, -6.2), 58, -7), (T_TINJU + .08, (7.0, 1.3, -10.4), (2.6, 3.4, -6.4), 64, 4), (T_LARI - .03, (6.2, 2.0, -10.2), (2.6, 3.8, -6.6), 58, 1)], "siang_", (0, 0, -8), 28, .06),
    bidik("golem4", [(_tl - .05, _pz(_tl, 3.4, 1.0, -3.4), _pz(_tl, 0, .4, -.2), 54, 7), (_tl + .5 * (_t2 - _tl), _pz(_tl + .5 * (_t2 - _tl), 3.1, 1.7, -3.2), _pz(_tl + .5 * (_t2 - _tl), 0, .4, -.2), 52, 0), (_t2 + .06, _pz(_t2 + .06, 2.8, 2.6, -3.0), _pz(_t2 + .06, 0, .4, -.2), 52, -6)], "siang_", (0, 0, -10), 28, .08),
    bidik("golem5", [(_t2 + .04, _pz(_t2, 5.4, -.2, 1.2), _pz(_t2, 0, .5, -.2), 58, -8), (T_DURI[2], _pz(T_DURI[2], 5.5, .4, .1), _pz(T_DURI[2], 0, .5, -.3), 58, -2), (T_LEPAS + .16, _pz(T_LEPAS + .16, 5.4, -.4, -1.0), _pz(T_LEPAS + .16, 0, -.2, 0), 60, 5)], "samping", (0, 0, -12), 28, .07),
    bidik("golem6", [(T_LEPAS + .14, _pz(T_LEPAS + .14, -3.0, 1.5, 4.0), _pz(T_LEPAS + .14), 58, -9), (.5 * (T_LEPAS + T_KAPAK), _pz(.5 * (T_LEPAS + T_KAPAK), -3.2, -.4, 4.0), _pz(.5 * (T_LEPAS + T_KAPAK)), 54, 0), (T_KAPAK - .28, _pz(T_KAPAK - .28, -2.8, -.8, 4.4), _pz(T_KAPAK - .28), 56, 8)], "siang", (0, 0, -13), 28, .08),
    bidik("golem7", [(T_KAPAK - .30, tuple(_UB + V(3.4, 2.2, -4.8)), tuple(_UB + V(0, 2.4, .4)), 60, 8), *_hentak(T_KAPAK, tuple(_UB + V(2.7, 1.2, -4.4)), tuple(_UB + V(0, 1.1, .4)), 54, 3, tuple(_UB + V(3.2, .9, -5.4)), tuple(_UB + V(0, .9, .4)), 64, -5), (T_PECAH - .03, tuple(_UB + V(1.8, 1.2, -4.6)), tuple(_UB + V(0, 1.1, .4)), 54, -2)], "siang_", (0, 0, -13), 28, .06),
    bidik("golem8", [(T_PECAH - .05, (-2.9, .8, 1.6), (0, 6.6, -12), 62, -7), (T_PECAH + .10, (-3.3, .8, 3.4), (0, 6.2, -11), 72, 3), (T_DARAT - .22, (-2.4, .8, 2.2), (0, 4.6, -8), 64, 0), (T_DARAT - .06, (-2.2, .8, 1.8), (0, 2.8, -6.5), 62, -2)], "siang", (0, 0, -8), 32, .07),
    bidik("golem9", [(T_DARAT - .08, (1.9, .7, -.7), (0, 2.1, -4.6), 60, 7), (T_DARAT + .12, (1.6, 1.1, -.8), (0, 1.9, -4.6), 53, 3), (ws(31.45), (1.05, 1.8, -1.1), (0, 1.9, -4.6), 45, 1), (ws(31.74), (.9, 1.75, -1.0), (0, 1.95, -4.6), 45, 0)], "siang", (0, 0, -5), 20, .10),
]
