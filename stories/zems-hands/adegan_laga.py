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


PASUKAN = _baris(6, -7.6)
LAMBAT.update(laga=[(f(0) - .5, 1), (T_AYUN - .05, 1), (T_AYUN + .02, .26), (T_AYUN + .16, .26), (T_AYUN + .26, 1), (T_TENDANG - .02, 1), (T_TENDANG + .04, .30), (T_TENDANG + .16, .30), (T_TENDANG + .26, 1), (T_PUTAR - .03, 1), (T_PUTAR + .03, .20), (T_PUTAR + .36, .20), (T_PUTAR + .48, 1), (f(9), 1)],
              ring=[(f(8) - .5, 1), (T_BERADU - .06, 1), (T_BERADU + .02, .16), (T_BERADU + .42, .16), (T_BERADU + .54, 1), (T_TUMIT - .02, 1), (T_TUMIT + .05, .25), (T_TUMIT + .40, .25), (T_TUMIT + .52, 1), (f(15), 1)],
              golem=[(f(13), 1), (T_TINJU - .02, 1), (T_TINJU + .04, .35), (T_TINJU + .14, .35), (T_TINJU + .22, 1), (f(20.5), 1), (f(20.7), .30), (f(21.4), .30), (f(21.7), 1), (T_KAPAK - .02, 1), (T_KAPAK + .05, .16), (T_KAPAK + .40, .16), (T_KAPAK + .55, 1), (T_DARAT + .06, 1), (T_DARAT + .25, .55), (32.2, .55)])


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


SAPU_ = [(-.30, (.80, 1.40, -.15), (.75, .35, -.55), .45, 0), (-.10, (.85, 1.42, .15), (1.0, .06, .05), .35, .02), (0, (.35, 1.45, .75), (.30, .03, 1.0), -.15, .04), (.12, (-.15, 1.45, .75), (-.80, .05, .55), -.50, .04), (.40, (-.40, 1.05, .55), (-.90, -.25, .3), -.55, .05), (.75, (-.10, .95, .55), (-.55, -.55, .6), -.30, .05)]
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


def _zlaga(T):
    """Gerak Zems di babak 1 (detik cerita): merebah menghindari sabetan, melompat ke gagang tombak, menendang, berputar, menendang ke belakang."""
    C = lambda t: waktu("laga", t)
    A, B1, I, K, P = C(T_AYUN), C(T_TUSUK), C(T_INJAK), C(T_TENDANG), C(T_PUTAR)
    yaw = pi
    tj, D = _tombak_b(max(T, B1 + .02), B1)
    s0 = tj + D * 1.02 + V(0, .07, 0)                                          # pijakan di gagang tombak
    s1 = tj + D * .62 + V(0, .07, 0)
    rebah = kw(T, (A - .30, 0), (A - .06, -1.18), (A + .05, -1.22), (A + .14, -1.08), (A + .34, .10), (A + .46, 0))
    lompat = V(0, .80, 0)
    L1 = MB + V(.15, 0, .35)                                                   # tempat mendarat sesudah menendang
    h = pinggul(T, (A - .32, *(P1 + HIP)), (A - .06, *(P1 + V(0, .98, .05))), (A + .14, *(P1 + V(0, 1.0, .05))), (B1 - .12, *(P1 + V(0, 1.12, 0))), (B1 + .01, *(P1 + V(0, 1.62, -.05))), (.5 * (B1 + I), *(.52 * P1 + .48 * s0 + V(0, 2.15, .05))), (I - .07, *(s0 + V(0, 1.62, .10))),
                (I + .02, *(s0 + V(0, 1.12, .02))), (I + .16, *(s0 + V(0, 1.30, -.05))), (K - .10, *(s1 + V(0, 1.30, .05))), (K + .03, *(s1 + V(0, 1.42, .02))), (K + .18, *(s1 + V(0, 1.30, -.25))), (K + .36, *(L1 + V(0, 1.10, .1))), (P - .16, *(L1 + V(0, 1.22, 0))), (P + .08, *(L1 + V(0, 1.40, 0))), (P + .30, *(L1 + V(0, 1.22, 0))), (P + .7, *(L1 + HIP)))
    lean = kw(T, (B1 - .12, 0), (B1 + .10, .20), (I, .05), (K - .14, -.10), (K + .02, -.55), (K + .20, -.10), (P - .16, .10), (P + .04, -.45), (P + .28, 0))
    putar_ = 2 * pi * ease(P - .20, P + .26, T)
    miring = kw(T, (P - .18, 0), (P + .02, .55), (P + .16, .35), (P + .32, 0))
    R = rot(yaw - putar_) @ roll(miring) @ tilt(lean + rebah)
    kn, kr = P1 + V(.21, 0, -.05), P1 + V(-.21, 0, .10)                        # telapak kanan dan kiri di tanah
    X_ = R[:, 0]
    gantung = lambda d, z, y: h + R @ V(.17 * d, y, z)
    # kaki kanan
    if T < B1 - .02:
        r = (kn, None)
    elif T < I:
        u = ease(B1 - .02, B1 + .12, T)
        w = ease(I - .20, I - .01, T)
        r = (lerp(lerp(kn, gantung(-1, .30, -.86), u), s0 + V(.02, 0, .0), w), .25 * u * (1 - w))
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
SERANG2 = [(P1 + V(-1.95, 0, -3.30), V(-9, 0, -5), 1, .0), (P1 + V(1.95, 0, -3.10), V(9, 0, -4), 3, .07), (P1 + V(1.3, 0, -5.0), V(5, 0, -12), 1, .13), (P1 + V(-1.3, 0, -5.05), V(-5, 0, -12), 3, .16)]


def laga(m, T):
    C = lambda t: waktu("laga", t)
    seting(m, T)
    A, B1, I, K, P = C(T_AYUN), C(T_TUSUK), C(T_INJAK), C(T_TENDANG), C(T_PUTAR)
    rk, nm = HL.merekam(), getattr(m, "shot", "")
    if rk or nm == "laga":                                                     # berjalan santai menyongsong pasukan
        jalan_(m, T, Z0, pi, max(0.0, min(2.19, 2.15 * (T - F0 - .05))))
    if rk or nm != "laga":
        h, R, kk = _zlaga(T)
        zems_bebas(m, T, h, R, kk, "zl", rasa=dict(mata=.70, lirik=(0, -.4 * denyut(I - .1, K - .1, T))))
    # penyabet: tebasannya lewat di atas badan Zems; ia ikut hancur saat Zems menendang berputar
    tA = P - .05
    if T < tA:
        penyerang(m, T, A, MA + V(2.6, 0, -2.0) * ease(A + .28, A + .66, T), MA + V(.4, 0, -8), 1, SAPU_, toleh=P1)
    else:
        pecah(m, T - tA, MA + V(2.6, 0, -2.0), 0, V(6.0, 3.6, -2.5), 5, alat="golok")
    if T < K:
        penyerang(m, T, B1, MB, MB + V(-.3, 0, -8), 0, TUSUK_, toleh=P1, rasa="galak" if T < I + .1 else "takut")
    else:
        pecah(m, T - K, MB, 0, V(0, 3.4, -10.5), 6, alat="tombak", n=22)
    for j, (p, d, rg, dt) in enumerate(SERANG2):
        t1 = P + dt * .6
        if T < t1:
            penyerang(m, T, P + .06, p, p + d, rg, BELAH_, "Sprint_Loop", toleh=MB)
        else:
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
    d = X.pukulan(KEPALA_B + V(0, 0, .35), T - K, 1.5, X.ES_, 0, 34, benih=5, kilat=.35, laju=1.5) + X.cincin_suar(KEPALA_B + V(0, 0, .3), T - K, 3.4, X.ES_, .22, .05, V(0, .2, -1))
    d += X.cincin_suar(MB + V(0, 1.7, .3), T - P, 4.6, X.ES_, .30, .05, V(0, 1, 0)) + X.dinding_kejut(MB, T - P, X.ES_, 4.5, 1.0, .4)
    for j, (p, _, _, dt) in enumerate(SERANG2):
        d += X.pukulan(p * .85 + MB * .15 + V(0, 1.8, 0), T - P - dt * .6, .8, X.ES_, 0, 16, benih=j, kilat=.4, laju=1.5)
    return d


laga2 = laga3 = laga4 = laga5 = laga6 = laga7 = laga8 = laga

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
        tk = H + .010 * j % .05 + .02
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
    u = ease(C(f(12.2)), C(f(12.7)), T)
    kumpul(m, T, C)
    alas_es(m)
    ratu(m, T, VF + V(0, ALAS, 0), 0, id="vr", ka=lerp(V(-.98, 1.55, .42), V(-.90, 2.55, .75), u), D=lerp(V(-.30, 1, .10), V(-.12, 1, .42), u), nyala=u, ki=tuple(lerp(V(.56, 1.52, .22), V(.85, 2.35, .7), u)), jari=(None, "kertas"), rasa=dict(marah=1.0, senyum=-.3, buka=.6 * u, mata=1 + .3 * ease(H, H + .2, T) - .2 * u))


ring2 = ring3 = ring4 = ring5 = ring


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
    t0, t1 = C(f(12.3)), C(f(13.75))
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
    t0, t1 = C(f(12.3)), C(T_RAUNG)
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
    kaget = ease(C(f(18.6)), C(f(19.4)), T) * (1 - kena)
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


T_PECAH = T_KAPAK + .46                                                        # raksasa hancur, di ujung gerak lambat


def golem(m, T):
    C = lambda t: waktu("golem", t)
    S_, K, D_ = C(T_TINJU), C(T_KAPAK), C(T_DARAT)
    KP = C(T_PECAH)
    seting(m, T, .35 * ease(K, K + .03, T) * (1 - ease(KP, KP + .5, T)), .12 * exp(-abs(T - KP) / .04), tuple(GL + V(0, 7, 2)))
    h, R, kk = _zgolem(T)
    d_ = ease(K - .10, K - .02, T) * (1 - ease(KP + .1, KP + .4, T))
    zems_bebas(m, T, h, R, kk, "zg", daya=d_, angin=.5 + .5 * d_, rasa=dict(mata=.68, lirik=(0, .6 * (T < S_ - .1))))
    if T < KP:
        if not HL.merekam():
            raksasa_es(m, T)
    else:
        pecah(m, T - KP, GL + V(0, 0, .6), 0, V(0, 5.5, 2.2), 91, s=SG * 1.22, n=34, g=20, habis=(9, 9.6), sebar=3.4)
        for j in range(5):
            debu(m, GL + V(4 * sin(1.3 * j), 1.5, 2 + 3 * cos(1.3 * j)), T - KP - .5 - .06 * j, 5.0, 10, 1.4, .5)
    debu(m, TINJU * V(1, 0, 1), T - S_, 4.6, 18, 1.1, .6)
    debu(m, P4, T - D_, 2.2, 12, .9, .55)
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
    if K < T < KP:
        for j in range(5):
            d += X.suar_diam(lerp(cr, GL + V(0, 3.5, 2), j / 4) + V(.8 * sin(3 * j), 0, .6), 1.6 + .5 * j, X.ES_, .55 * ease(K + .01 * j, K + .01 * j + .012, T), 1, j)
    d += X.pukulan(GL + V(0, 6, 2.5), T - KP, 7.0, X.ES_, None, 80, benih=6, kilat=.5, laju=2.6) + X.cincin_suar(GL + V(0, 6, 2), T - KP, 14.0, X.ES_, .6, .04)
    return d


BIDIKAN_LAGA = [
    bidik("laga", [(F0 - .03, (2.3, .55, 4.6), (-.05, 2.6, -6), 62, 6), (f(.8), (2.0, .6, 3.7), (0, 2.6, -6), 61, 2), (T_AYUN - .30, (1.7, .8, 2.6), (.1, 2.6, -6), 60, -1)], "siang", (0, 0, -7), 26, .12),
    bidik("laga2", [(T_AYUN - .32, (-5.7, 1.7, .9), (0, 1.9, -1.8), 62, -6), (T_AYUN, (-5.5, 1.6, 1.2), (0, 1.7, -1.45), 61, -2), (T_AYUN + .28, (-5.2, 1.7, 1.5), (0, 1.8, -1.6), 60, 1), (T_TUSUK - .10, (-4.9, 1.8, 1.4), (0, 2.1, -2.3), 58, 2)], "siang", (0, 0, -3), 20, .09),
    bidik("laga3", [(T_TUSUK - .12, (3.7, .55, 1.5), (0, 2.1, -2.3), 60, 7), (T_TUSUK + .12, (3.4, .65, .7), (.2, 2.6, -2.8), 61, 3), (T_INJAK, (3.1, .9, .1), (.55, 2.6, -3.8), 60, 0), (T_INJAK + .16, (3.0, .95, .0), (.55, 2.6, -3.9), 59, -1)], "siang", (0, 0, -3), 20, .09),
    bidik("laga4", [(T_INJAK + .14, (-5.4, 1.5, -1.6), (.1, 2.5, -4.1), 58, -6), (T_TENDANG, (-5.1, 1.4, -1.9), (.1, 2.5, -4.2), 57, -2), (T_TENDANG + .20, (-5.3, 1.45, -1.8), (0, 2.4, -4.4), 60, 1), (f(6) + .02, (-5.5, 1.6, -1.6), (0, 2.1, -4.6), 61, 3)], "siang", (0, 0, -4), 20, .09),
    bidik("laga5", busur((f(6) - .02, MB, 48, 6.6, 1.8, (0, 1.9, -5.1), 62, 6), (T_PUTAR, MB, 12, 6.0, 1.5, (0, 2.0, -5.1), 62, 2), (T_PUTAR + .40, MB, -30, 5.6, 2.2, (0, 2.0, -5.1), 62, -3)), "siang", (0, 0, -5), 20, .08),
]
BIDIKAN_RING = [
    bidik("ring", busur((f(8) - .02, PR, 62, 10.5, 7.8, (0, 1.6, -5.4), 56, 6), (f(9), PR, 40, 9.2, 5.6, (0, 1.8, -5.2), 56, 2), (T_LOMPAT + .02, PR, 28, 8.4, 4.0, (0, 2.2, -5.1), 56, 0)), "siang", (0, 0, -6), 26, .12),
    bidik("ring2", busur((T_LOMPAT, PR, 214, 8.2, 4.2, (0, 3.4, -5.0), 58, -6), (T_BERADU, PR, 200, 7.8, 5.2, (0, 4.5, -5.0), 58, -2), (T_BERADU + .45, PR, 166, 7.2, 5.6, (0, 4.6, -5.0), 56, 3), (f(11) + .04, PR, 158, 7.2, 5.4, (0, 4.2, -5.0), 56, 4)), "siang_", (0, 0, -5), 20, .06),
    bidik("ring3", [(f(11) + .02, (5.0, 6.4, .4), (0, 3.0, -5.2), 58, 6), (T_TUMIT, (4.7, 5.6, .2), (0, 1.5, -5.2), 58, 2), (T_TUMIT + .10, (5.2, 5.6, 1.2), (0, 1.8, -5.8), 60, 0), (f(12.3) + .02, (5.4, 4.6, 2.2), (0, 2.2, -6.6), 60, -3)], "siang", (0, 0, -7), 26, .06),
    bidik("ring4", [(f(12.3), (-3.7, 5.0, -14.2), (-2.8, 6.4, -21.5), 58, -5), (f(12.8), (-3.4, 5.3, -14.9), (-2.8, 6.5, -21.5), 55, -1), (f(13) + .06, (-3.3, 5.4, -15.1), (-2.8, 6.5, -21.5), 54, 0)], "siang", (0, 0, -18), 26, .12),
    bidik("ring5", [(f(13) + .04, (1.6, .8, -.6), (0, 4.6, -14), 62, 5), (T_RAUNG - .02, (1.4, .7, -.9), (0, 6.4, -14), 63, 1)], "siang", (0, 0, -11), 28, .10),
]
def _pz(t, x=0, y=0, z=0):
    """Letak pinggul Zems pada detik video t, digeser d: dipakai kamera."""
    return tuple(_zgolem(waktu("golem", t))[0] + V(x, y, z))


_UB = lengan(waktu("golem", T_KAPAK))[0] + V(0, 2.2, 0)
BIDIKAN_GOLEM = [
    bidik("golem", [(T_RAUNG - .04, (-2.6, .8, .2), (.1, 6.2, -14), 64, -6), (f(14.6), (-2.4, .8, -.4), (.1, 7.2, -14), 64, -2), (f(15.4) + .02, (-2.1, .9, -.8), (.2, 7.0, -14), 63, 1)], "siang", (0, 0, -10), 32, .07),
    bidik("golem2", [(f(15.4), (5.0, .9, -1.2), (2.2, 5.6, -11), 66, 6), (T_TINJU, (4.8, .9, -.9), (2.2, 4.2, -10), 66, 1), (T_TINJU + .08, (5.1, 1.3, 0), (2.2, 3.6, -9), 66, -2), (f(17.4) + .02, (5.1, 1.6, .2), (2.2, 3.8, -9), 65, -2)], "siang", (0, 0, -8), 30, .06),
    bidik("golem3", [(f(17.4), (8.4, 2.2, -3.2), (2.4, 3.6, -7.4), 62, -5), (T_LARI, (8.9, 2.4, -5.0), (2.6, 4.2, -8.6), 62, -2), (f(19) + .02, (9.0, 3.4, -7.6), (2.7, 5.6, -10.8), 62, 2)], "samping", (0, 0, -9), 28, .08),
    bidik("golem4", [(f(19) - .02, (4.6, 13.2, -16.0), (2.8, 6.6, -10.6), 62, 6), (T_LEPAS, (5.6, 12.4, -17.8), (2.9, 8.2, -12.6), 60, 1), (f(20.4) + .02, (6.4, 11.2, -18.6), (2.6, 11.0, -13.0), 60, -2)], "siang_", (0, 0, -12), 28, .07),
    bidik("golem5", [(f(20.4), _pz(f(20.6), -5.6, -1.8, 4.6), _pz(f(20.6)), 58, -8), (f(21), _pz(f(21), -5.2, -2.0, 4.8), _pz(f(21), 0, -.2, 0), 57, 0), (f(21.6) + .02, _pz(f(21.5), -4.4, -2.0, 5.2), _pz(f(21.5), 0, -.6, 0), 57, 7)], "siang", (0, 0, -13), 28, .10),
    bidik("golem6", [(f(21.6), tuple(_UB + V(5.0, 1.2, 5.0)), tuple(_UB + V(0, 1.9, 0)), 58, 6), (T_KAPAK, tuple(_UB + V(4.8, .3, 5.0)), tuple(_UB + V(0, .6, 0)), 58, 1), (T_KAPAK + .44, tuple(_UB + V(4.4, .4, 5.2)), tuple(_UB + V(0, .4, 0)), 57, -2)], "siang", (0, 0, -13), 28, .06),
    bidik("golem7", [(T_KAPAK + .42, (-2.4, .9, 3.6), (0, 5.6, -11), 64, -4), (f(23.3), (-2.2, .8, 3.2), (0, 5.6, -9), 63, -1), (f(24) + .02, (-1.9, .9, 2.6), (0, 2.9, -7), 62, 0)], "siang", (0, 0, -8), 32, .08),
    bidik("golem8", [(f(24), (1.3, 2.2, -.7), (0, 2.6, -4.6), 46, 4), (31.45, (1.0, 1.8, -1.1), (0, 1.9, -4.6), 44, 1), (31.74, (.9, 1.7, -1.3), (0, 1.75, -4.6), 43, 0)], "siang", (0, 0, -5), 20, .18),
]
