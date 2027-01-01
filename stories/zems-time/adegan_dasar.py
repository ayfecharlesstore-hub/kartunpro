# ############################################################ alat bersama adegan
HZ, HT = 1.36, 1.36 * 1.30                                                     # tinggi pinggul Zems dan Raja Tock saat berdiri


@lru_cache(None)
def _jam_menara():
    """Sudut jarum panjang dan pendek menara terhadap detik video."""
    t = np.linspace(0, LAMA, int(LAMA * 240) + 1)
    w = np.full(len(t), .25)
    for a, b in MUNDUR:
        w += -15.0 * np.clip((t - a) / .07, 0, 1) * np.clip((b - t) / .07, 0, 1) * (t > a) * (t < b)
    w[t > T_RETAK] = 0
    m = 1.05 + np.concatenate(([0], np.cumsum(.5 * (w[1:] + w[:-1]) * np.diff(t))))
    j = 5.30 + (m - m[0]) / 12
    te = T_SEDOT + .95
    i = np.searchsorted(t, T_SEDOT)
    akhir_ = 1.05 + .25 * (t - LAMA)
    n = np.floor((m[i] - 15.0 - akhir_[i]) / (2 * pi))
    u = np.clip((t[i:] - T_SEDOT) / (te - T_SEDOT), 0, 1)
    u = u * u * (3 - 2 * u)
    m[i:] = m[i] * (1 - u) + (akhir_[i:] + 2 * pi * n) * u
    n2 = np.round((j[i] - 1.5 - 5.30) / (2 * pi))
    j[i:] = j[i] * (1 - u) + (5.30 + .25 * (t[i:] - LAMA) / 12 + 2 * pi * n2) * u
    return t, m, j


def sudut_jam(tv):
    t, m, j = _jam_menara()
    return float(np.interp(tv, t, m)), float(np.interp(tv, t, j))


def macet_(tv):
    """Jarum yang macet: tersentak maju lalu kembali."""
    if not T_RETAK < tv < T_SEDOT:
        return 0.0
    u = (tv * 2.6) % 1
    return .13 * (ease(0, .12, u) - ease(.16, .42, u)) * ease(T_RETAK + .6, T_RETAK + .9, tv)


def putar_waktu(tv):
    """0..1 = waktu sedang diputar mundur pada detik video tv."""
    return max([float(ease(a - .03, a + .07, tv) * (1 - ease(b - .09, b + .03, tv))) for a, b in MUNDUR])


def seting(m, T, redup=0.0, silau=0.0, pusat=(0, 0, 0), retak=0.0, terang=0, pusar=0.0):
    """redup 0..1 = dunia meredup kebiruan saat kekuatan Zems keluar; retak 0..1 = muka jam menara retak."""
    m.uniforms["glint"], m.uniforms["flash"], m.uniforms["burst"], m.uniforms["tm"] = float(redup), float(silau), (float(pusat[0]), float(TV[0]), float(pusat[2])), T               # burst.y = detik video: pusaran langit berputar tenang walau waktu cerita melesat mundur
    tv = TV[0]
    w = putar_waktu(tv)
    a, j = sudut_jam(tv)
    g_ = macet_(tv)
    Tk.KINI.update(menit=a + 2 * g_, jam=j, nyala=w, kumis=.9 * w * sin(24 * tv))
    if HL.merekam():
        return
    G_.langit_(m, max(w, pusar))
    G_.muka_jam(m, retak, 1 if max(w, terang) > .4 else 0)
    G_.jarum_menara(m, a, j, getar=g_)
    G_.air_pancur(m, AM, tv)


def debu(m, c, t, r=2.0, n=8, umur=.8, kuat=.45):
    """Debu yang terangkat; t negatif = belum terjadi."""
    if 0 < t < umur and getattr(m, "air", None) is not None:
        u = t / umur
        for j in range(n):
            a = 2 * pi * j / n + .4 * r
            m.air.emit(np.asarray(c, float) + V(r * u**.6 * sin(a), .12 * r + .45 * r * u, r * u**.6 * cos(a)), .18 * r + .35 * r * u, kuat * (1 - u), 2, j / n)


def zems(m, T, o=Z0, yaw=pi, id="zems", rasa=None, **a):
    return tampil(m, T, "zems", o, yaw, id=id, rasa=dict(BIASA, **(rasa or {})), **a)


def raja(m, T, o=RT, yaw=0.0, D=(-.16, 1, .16), ka=(-.86, 1.62, .48), id="raja", tombak=True, kembang=0.0, nyala=0.0, **a):
    """Raja Tock berdiri dengan tombak di tangan kanan."""
    Tk.KINI["kembang"] = kembang
    k = tampil(m, T, "tock", o, yaw, id=id, ka=ka, pegang=(dict(jenis="gagang", D=unit(V(*D)), r=.06), None) if tombak else (None, None), **a)
    Tk.KINI["kembang"] = 0.0
    if not HL.merekam() and tombak:
        Tk.tombak(m, LETAK["titik"][0], rot(yaw) @ unit(V(*D)), nyala)
    return k


def cincin_waktu(m, c, R, r, a, kuat=1.0, tebal=.05):
    """Lingkaran jam dari cahaya kuning: dua belas tanda dan dua jarum; R kolom z = arah hadap, a = putaran."""
    if kuat <= .02 or HL.merekam():
        return
    t = np.linspace(0, 2 * pi, 41)
    for q, w in ((1.0, 1.0), (.74, .6)):
        p = [c + R @ V(r * q * sin(x), r * q * cos(x), 0) for x in t]
        for x, y in zip(p, p[1:]):
            m.rod(x, y, tebal * w * kuat, KUNING_, .55 + .45 * kuat, 6)
    for j in range(12):
        Q = R @ roll(-(a * .35 + pi / 6 * j))
        m.box(c + Q @ V(0, .87 * r, 0), (.05 * r, (.17 if j % 3 == 0 else .10) * r, tebal * 1.2), KUNING_, .8, Q)
    for L, s in ((.62, 1.0), (.42, .085)):
        Q = R @ roll(-a * s)
        m.box(c + Q @ V(0, .5 * L * r, 0), (.045 * r, L * r, tebal), KUNING_, 1.0, Q)


def _kamera(tv):
    """(letak, kanan, atas, depan, lensa) kamera pada detik video."""
    s = [x for x in SHOTS if x.start <= max(0, tv) + 1e-6][-1]
    x = s.spline(tv)
    e, d = np.asarray(x[:3], float), unit(np.asarray(x[3:6], float))
    k = unit(np.cross(d, V(0, 1, 0)))
    a = np.cross(k, d)
    w = np.deg2rad(float(x[8]))
    return e, k * cos(w) + a * sin(w), a * cos(w) - k * sin(w), d, float(x[7]), float(x[6])


TANDA_Y = .40


def tanda_mundur(m):
    """Tanda putar balik (dua segitiga) di atas layar selama waktu diputar mundur."""
    w = putar_waktu(TV[0])
    if w < .05 or HL.merekam():
        return
    e, k, a, d, fv, L = _kamera(TV[0])
    R = np.column_stack((k, a, -d))
    z = min(max(1.6, .55 * L), 3.2)
    h = z * np.tan(np.deg2rad(fv) / 2)
    c = e + d * z + a * h * .74
    s = .105 * h * (.7 + .3 * w) * (1 + .06 * sin(20 * TV[0]))
    for j in (-1, 1):
        p0 = c + k * s * (j * 1.02 - .10)
        for q, v, dz in ((1.42, None, -.02), (1.0, 1.0, .02)):
            b = [p0 + R @ (s * q * V(*x, 0)) + R[:, 2] * dz * s for x in ((-1, 0), (.72, .98), (.72, -.98))]
            p = np.array([[b[0], b[0]], [b[2], b[1]]])
            n = np.broadcast_to(R[:, 2], p.shape)
            if v is None:
                m.add(p, HITAM, 0, n)
                m.add(p[:, ::-1], HITAM, 0, n)
            else:
                m.add(p, KUNING_, .95, n)
                m.add(p[:, ::-1], KUNING_, .95, n)


def _fz(e, q, o=Z0, lebih=0.0):
    """Titik lihat digeser ke jarak tokoh supaya ia paling tajam."""
    e, q = np.array(e, float), np.array(q, float)
    return tuple(e + unit(q - e) * (lebih + np.linalg.norm(e - o - V(0, 2.2, 0))))


def _hentak(t, e, q, fov, miring, e2, q2, fov2, miring2, lama=.12):
    """Kunci kamera saat pukulan masuk: tersentak ke susunan baru dalam sekejap."""
    return [(t - .01, e, q, fov, miring), (t + lama, e2, q2, fov2, miring2)]


def _henti(t, laju=.35, lama=.07, pulih=.09, masuk=.05):
    """Hentakan: waktu melambat sekejap tepat saat pukulan masuk."""
    return [(t - .015, 1), (t + masuk, laju), (t + masuk + lama, laju), (t + masuk + lama + pulih, 1)]


def balik(a, b, lama_c):
    """Kunci LAMBAT: dari detik video a sampai b, waktu cerita mundur sejauh lama_c."""
    d = min(.07, .2 * (b - a))
    v = -lama_c / (b - a - d)
    return [(a - .01, 0), (a + d, v), (b - d, v), (b, 0)]


TAPAK = lambda o, d, s=1.30, z=.07: ("w", o[0] + .19 * s * d, 0, o[2] + z * d)
