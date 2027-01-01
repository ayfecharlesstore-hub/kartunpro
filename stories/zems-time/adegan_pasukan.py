# ############################################################ "Every me!": empat puluh satu raja dari semua waktu
N_ = 40
PKR = V(0, 0, -9.0)                                                            # raja yang asli berdiri di sini
_qp = np.random.default_rng(77).random((12, N_))
T_MUNCUL, T_SERBU = mulai("every me") + .02, mulai("attack") + .30


def _susun():
    """Tempat muncul, tempat mengepung, dan tempat melayang tiap raja."""
    P, C, gy = [], [], []
    for j in range(13):                                                        # baris dalam
        a = pi + 2 * pi * (j + .5) / 13
        P.append(V(7.4 * sin(a), 0, 8.8 * cos(a)))
        C.append(V(4.35 * sin(a), 0, 4.35 * cos(a)))
    a = np.linspace(0, 2 * pi, 19)[:-1] + .16
    o = [x for x in a if np.linalg.norm(V(9.4 * sin(x), 0, 12.6 * cos(x)) - AM) > 3.9]
    o = [o[i] for i in np.linspace(0, len(o) - 1, 15).round().astype(int)]
    for x in o:                                                                # baris luar
        P.append(V(9.4 * sin(x), 0, 12.6 * cos(x)))
        C.append(V(6.5 * sin(x + .1), 0, 6.5 * cos(x + .1)))
    for j in range(12):                                                        # yang terjun dari udara
        x = pi + 3.9 * ((j + .5) / 12 - .5)
        P.append(V((6.2 + 1.5 * (j % 2)) * sin(x), 7.5 + 2.6 * (j % 3), (7.5 + 2 * (j % 2)) * cos(x) - .5))
        C.append(V((2.9 + .8 * (j % 2)) * sin(x), 5.2 + 1.5 * (j % 2), (2.9 + .8 * (j % 2)) * cos(x)))
    gy = [(0, 1, 0, 2, 3, 0, 1, 3, 0, 2, 0, 1, 3)[j % 13] for j in range(N_)]
    return np.array(P), np.array(C), gy


P_K, C_K, GY_K = _susun()
GY_K[0], GY_K[1], GY_K[2], GY_K[11], GY_K[12] = 3, 1, 2, 2, 0
SASAR = [V(-2.5, 4.6, -3.4), V(2.3, 6.0, -4.4), V(-1.9, 8.0, -6.0), V(2.2, 6.6, -7.4), V(-1.4, 9.8, -4.4), V(1.7, 7.0, -1.2)]   # yang dihantam satu per satu
I_S = [29, 31, 33, 35, 37, 39]


def _layang():
    Q = np.zeros((N_, 3))
    k = 0
    lain = [j for j in range(N_) if j not in I_S]
    blk = sorted(lain, key=lambda j: P_K[j][2])[:25]                           # lapisan belakang, di depan menara
    for k, j in enumerate(sorted(blk, key=lambda j: P_K[j][0])):
        Q[j] = V(-9.0 + 18.0 * (k + .5) / 25 + .8 * (_qp[0, j] - .5), 1.8 + 11.0 * ((k * .618 + .1) % 1), -6.8 - 6.5 * _qp[1, j])
    for k, j in enumerate(sorted((j for j in lain if j not in blk), key=lambda j: P_K[j][0])):
        Q[j] = V(-8.4 + 16.8 * (k + .5) / 9, 2.6 + 6.0 * ((k * .618) % 1), 4.0 + 5.0 * _qp[1, j])
    for i, s_ in zip(I_S, SASAR):
        Q[i] = s_
    return Q


Q_K = _layang()
T_L, T_H, T_P = g(3), g(7), g(8)                                               # terangkat, semua diam, pecah bersama


@lru_cache(None)
def _debu_emas():
    from benda import Cetakan
    return Cetakan(lambda g_: g_.ball(V(0, 0, 0), 1.0, KUNING_, .9, n=7, m=5))


def pasukan(m, T):
    """Empat puluh raja lain pada detik T: muncul dari lingkaran jam, menyerbu, mengepung, terangkat, lalu pecah jadi cahaya."""
    if HL.merekam():
        return
    isi, tb = {}, [[], [], []]
    eye = np.asarray(m.eye, float)
    th = min(T, T_H) + .10 * max(0, T - T_H)
    e = 1 - exp(-4.6 * max(0, th - T_L))
    b = max(0, T - T_P)
    for j in range(N_):
        t0 = T_MUNCUL + .022 * j if j < 28 else T_MUNCUL + .35 + .05 * (j - 28)
        u = meledak(T, t0, .12, .14) if T > t0 else 0
        kp = 1 - ease(t0 + .55, t0 + .95, T)
        udara = j >= 28
        y0 = ke(P_K[j], Z0)
        if T > t0 - .12 and kp > .02:                                          # lingkaran jam tempat ia keluar
            cincin_waktu(m, P_K[j] + V(0, 2.1, 0) - 1.0 * rot(y0)[:, 2], rot(y0), 2.35 * ease(t0 - .12, t0 + .06, T) + .01, 5 * T + j, kp, .05)
        if u < .03:
            continue
        sb = T_SERBU + .10 * _qp[2, j] + (.9 if udara else 0)
        w = float(kw(T, (sb, 0), (g(1.85), .93), (T_L, 1.0), (99, 1)))
        v = (1 if not udara else 0) * ease(sb - .05, sb + .15, T) * (1 - ease(g(1.7), g(1.95), T))
        p = lerp(P_K[j], C_K[j], w)
        y = ke(p, Z0)
        fs = T * 3.1 + _qp[3, j]
        R = rot(y) @ tilt(.20 * v + (.95 * ease(sb, sb + .4, T) if udara else 0)) @ roll(.10 * v * sin(2 * pi * fs))
        p = p + V(0, .26 * v * abs(sin(2 * pi * fs)), 0)
        if udara and T < sb:
            p = p + V(0, .25 * sin(3 * T + j), 0)
        gem = (1 - v) * (1 - e) * (not udara) * ease(t0 + .2, t0 + .4, T)      # di tempat pun tetap bergoyang
        R = R @ roll(.045 * gem * sin(9 * T + 2 * j))
        arah = lerp(V(-.12, 1, .15), V(.10, .02, 1) if j < 13 or udara else V(0, .62, 1), ease(T_SERBU - .15, T_SERBU + .25, T))
        kg = 0
        if e > 0:
            p = lerp(p, Q_K[j], e) + V(0, .5 * (th - T_L) * (_qp[4, j] - .3), 0) + V(0, 2, 0)
            aks = unit(_qp[5:8, j] - .5 + V(.3, 0, 0))
            R = R @ putaran((aks * ((1.2 + 2.4 * _qp[8, j]) * e + .35 * (th - T_L)))[None])[0]
            p = p - R @ V(0, 2, 0)                                             # berputar pada tengah badannya
            kg = 1
        s_ = 1.3 * u
        if b > 0:
            d = unit(Q_K[j] - V(0, 4.5, -2))
            p = p + d * (26 * b - 18 * b * b)
            s_ *= max(0, 1 - b / .42)
        c = p + R @ V(0, 2, 0)
        dk = 6.0 if T_L - .06 <= T < g(3.75) else 4.0 if e > 0 else 4.8 if 41.95 < T < G0 else 2.0
        s_ *= ease(dk - .5, dk + .5, np.linalg.norm(c - eye))                  # yang terlalu dekat lensa mengecil
        if e > 0 and T < T_D0:                                                 # jangan menutupi Zems
            z_ = np.asarray(m.fokus if hasattr(m, "fokus") else GZB(T)[0], float) + V(0, .4, 0)
            k_ = float(np.clip((c - eye) @ (z_ - eye) / ((z_ - eye) @ (z_ - eye)), 0, 1))
            o_ = ease(1.5, 2.9, np.linalg.norm(eye + k_ * (z_ - eye) - c)) if k_ < .97 else 1
            if j in I_S:                                                       # yang sedang dihantam tetap terlihat
                t_ = g(4 + .5 * I_S.index(j))
                o_ = max(o_, ease(t_ - .26, t_ - .16, T) * (1 - ease(t_ + .18, t_ + .26, T)))
            s_ *= o_
        if s_ < .05:
            continue
        fa = 1 + int(8 * (fs % 1)) % 8 if v > .3 else (3 if kg or udara else 0)
        isi.setdefault((GY_K[j], fa % 8 if fa != 8 else 0, kg), []).append((p, R, s_))
        if j in I_S and e > .25:                                               # yang dihantam sudah kehilangan tombaknya
            continue
        t_ = (2.55, 1.75, 2.35, 2.55)[GY_K[j]]
        tb[0].append(p + R @ (s_ * V(-.80, t_ * .98 + .06, .40)))
        tb[1].append(R @ align(unit(arah)))
        tb[2].append(s_ * .92)
    for (gy, fa, kg), a in isi.items():
        tabur(m, Tk.raja_kecil(gy, fa, kg), np.array([x[0] for x in a]), np.array([x[1] for x in a]), np.array([x[2] for x in a]))
    if tb[0]:
        tabur(m, Tk.tombak_kecil(), np.array(tb[0]), np.array(tb[1]), np.array(tb[2]))
    if 0 < b < 1.1:                                                            # pecahan cahaya emas
        q = np.random.default_rng(91).random((6, N_ * 11))
        i = np.repeat(np.arange(N_), 11)
        c = Q_K[i] + V(0, 2.0, 0)
        d = np.stack((q[0] - .5, q[1] - .35, q[2] - .5), 1) * 9 + 9 * (c - V(0, 4.5, -2)) / np.linalg.norm(c - V(0, 4.5, -2), axis=1)[:, None]
        x = (1 - exp(-3.2 * b)) / 3.2
        p = c + d * x - V(0, 2.2 * b * b, 0)
        s_ = (.05 + .14 * q[3] ** 2) * min(1, b / .05) * (1 - b / 1.1)
        ok = np.linalg.norm(p - eye, axis=1) > 1.5
        tabur(m, _debu_emas(), p[ok], np.broadcast_to(eye3, (ok.sum(), 3, 3)), s_[ok])


# ------------------------------------------------------------ Fine! Every me! Attack! / Still one hit.
TF, TE, TK_ = mulai("fine"), mulai("every me"), mulai("attack")
GSR = Gerak("tock", (F1 - .1, dict(h=PL + V(0, .55, .1), lean=-.12, r=("l", -.34, -.38, 1.12, .9), l=("l", .34, -.38, 1.12, .9), ka=(-.75, 1.45, .55), ki=(.7, 1.3, .5), D=(-.5, 1, .2))), (F1 + .06, dict(h=PL + V(0, .62, .12), lean=.12)), (TF + .02, dict(h=PL + V(0, HT - .55, .05), lean=.34, r=TAPAK(PL, -1, 1.6), l=TAPAK(PL, 1, 1.6), ka=(-.85, 1.35, .6), ki=(.85, 1.35, .55), D=(-.2, 1, .1))), (TF + .24, dict(h=PL + V(0, HT + .02, 0), lean=-.10, ka=(-.95, 1.9, .5), ki=(1.0, 2.0, .6), D=(-.16, 1, .14))),
            (TE - .08, dict(h=PL + V(0, HT - .22, 0), lean=.16, ka=(-.85, 1.4, .6), ki=(.85, 1.4, .55))), (TE + .22, dict(h=PL + V(0, HT + .04, 0), lean=-.24, ka=(-1.1, 2.65, .2), ki=(1.15, 2.75, .25), D=(-.25, 1, .05))), (TK_ - .22, dict(h=PL + V(0, HT, 0), lean=-.20)), (TK_ - .02, dict(h=PL + V(0, HT - .05, -.1), lean=-.26, ka=(-.9, 2.6, -.15), ki=(.95, 2.3, .4), D=(0, 1, -.1))),
            (TK_ + .16, dict(h=PL + V(0, HT - .12, .2), lean=.26, ka=(-.55, 2.1, .95), ki=(.9, 1.7, .2), D=(.02, .12, 1))), (TK_ + .9, dict(h=PL + V(0, HT - .08, .2), lean=.18)), (G0 + 1, dict(h=PL + V(0, HT - .05, .2), lean=.12)))


def semua(m, T):
    seting(m, T, pusar=.55 * ease(TE - .05, TE + .25, T) * (1 - ease(41.4, 42.0, T)), terang=.9 * (TE < T < 41.3))
    b = max(bicara(T, *U[n][:2]) for n in ("fine", "every me", "attack"))
    raja_g(m, T, GSR, "sr", kembang=.8 * denyut(TE, TE + 1.3, T) + .5 * ease(TK_, TK_ + .2, T), jari=(None, "kertas"), rasa=dict(buka=b, marah=.95, mata=1.05 + .2 * b, senyum=-.2 + .5 * ease(41.2, 41.5, T)))
    v = bicara(T, *U["still one hit"][:2])
    n_ = ease(41.95, 42.1, T)
    zems(m, T, Z0, pi, id="sz", nod=-.06 + .03 * v, turn=.45 * sin(1.9 * (T - 41.35)) * ease(41.35, 41.5, T) * (1 - n_), rasa=dict(buka=.5 * v, mata=.72, lirik=(.25 * denyut(41.9, 42.1, T), .1)))
    debu(m, PL, T - TF - .24, 2.4, 10, .8, .4)
    pasukan(m, T)


semua2 = semua3 = semua4 = semua5 = semua6 = semua


@di_efek
def e_semua(T, eye):
    return X.dinding_kejut(PL, T - TE - .1, X.EMAS_, 9.0, 2.0, .6) + X.cincin_suar(PL + V(0, .3, 0), T - TE - .1, 14.0, X.EMAS_, .7, .04, V(0, 1, 0)) + X.cincin_suar(PL + V(0, 3, .6), T - TK_ - .12, 6.0, X.EMAS_, .4, .05)


# ------------------------------------------------------------ badai: dikepung, semua terangkat, kilat biru, sunyi, pecah, lari di dinding menara
DD = -19.35                                                                    # muka dinding menara
JX = V(0, 20.9, -15.9)                                                         # raja bertemu tendangan Zems di udara
LDK = V(0, LD[1], LD[2] + .05)
PD_ = V(0, 0, -6.2)                                                            # raja jatuh terduduk di sini
GRB = Gerak("tock", (G0 - .5, dict(h=PL + V(0, HT - .08, .2), lean=.15, r=TAPAK(PL, -1, 1.6), l=TAPAK(PL, 1, 1.6), ka=(-.55, 2.1, .95), ki=(.9, 1.7, .2), D=(.02, .12, 1))), (T_L, dict(h=PL + V(0, HT - .05, .2), lean=.15)), (T_L + .10, dict(_TERPENTAL, h=PL + V(0, HT + 1.5, -.8), lean=-.4)), (g(4), dict(h=V(.4, 12.5, -14.5), lean=-.7)), (g(5), dict(h=LDK + V(0, HT + .6, 0), lean=.0, r=("w", -.42, LD[1], LD[2] + .1), l=("w", .42, LD[1], LD[2]), D=(-.2, 1, .1))),
            (g(5.3), dict(h=LDK + V(0, HT - .55, 0), lean=.3, ka=(-.85, 1.5, .5), ki=(.9, 1.4, .5))), (T_P - .2, dict(h=LDK + V(0, HT - .30, 0), lean=.24)), (T_P + .15, dict(h=LDK + V(0, HT + .03, -.1), lean=-.22, ka=(-.95, 2.1, .5), ki=(1.0, 2.35, .6))), (g(10), dict(h=LDK + V(0, HT, -.05), lean=-.05)), (g(10.3), dict(h=LDK + V(0, HT - .1, .1), lean=.42, ki=(.9, 1.7, .9))), (g(10.95), dict(h=LDK + V(0, HT - .62, .0), lean=.40, ka=(-.75, 1.7, -.1), ki=(.8, 1.5, .5))),
            (g(11.25), dict(h=LDK + V(0, HT + .9, .6), lean=.1, r=("l", -.22, -1.2, -.2, 0), l=("l", .22, -1.1, .2, .2), ka=(-.6, 2.7, .0), D=(0, .7, .7))), (g(11.9), dict(h=JX + V(0, .1, -.35), lean=.35, D=(0, -.1, 1), ka=(-.55, 2.4, .8), ki=(.8, 2.2, .6))), (T_RETAK, dict(h=JX, lean=.1)), (T_RETAK + .06, dict(_TERPENTAL, h=JX + V(0, .2, -1.0), lean=.45)),
            (T_RETAK + .17, dict(TEMPEL, h=JT)), (g(13), dict(h=JT - V(0, .1, 0))), (g(13.3), dict(h=JT - V(0, .9, -.9), lean=.35, r=("l", -.35, -1.0, -.4, .2), l=("l", .35, -1.0, .2, .2))), (g(14.35), dict(h=V(0, 9.0, -10.5), lean=1.2, ka=(-.95, 2.5, .5), ki=(.95, 2.6, .5))), (g(15) - .06, dict(h=PD_ + V(0, 1.2, -.3), lean=.4, r=("l", -.3, -.5, 1.0, .8), l=("l", .3, -.5, 1.0, .8))), (g(15) + .03, dict(h=PD_ + V(0, .53, 0), lean=-.22, r=("l", -.34, -.38, 1.12, .9), l=("l", .34, -.38, 1.12, .9), ka=(-.75, 1.45, .55), ki=(.7, 1.3, .5), D=(-.5, 1, .2))),
            (g(15) + .14, dict(h=PD_ + V(0, .80, .1), lean=-.05)), (g(15) + .27, dict(h=PD_ + V(0, .55, .1), lean=-.12)), (99, dict(h=PD_ + V(0, .55, .1))))


def _kunci_kilat():
    """Kunci gerak Zems menghantam enam raja, tiap setengah ketuk, arah datang dan pukulannya berganti."""
    k = []
    for i, s_ in enumerate(SASAR):
        t = g(4 + .5 * i)
        c = s_ + V(0, 2.0, 0)
        d = -1 if s_[0] < 0 else 1
        h = c + V(-1.55 * d, -.30, .75)                                        # datang dari sisi tengah
        y = float(np.arctan2(c[0] - h[0], c[2] - h[2]))
        y = {-1: -2.0, 1: 2.0}[d]
        pose = (dict(ka=(-.10, 2.25, 1.15), ki=(.6, 1.7, -.2), lean=.35, r=("l", -.2, -1.0, -.7, -.3), l=("l", .2, -.55, .35, .4)),
                dict(ka=(-.7, 1.8, -.3), ki=(.6, 2.2, .4), lean=-.55, r=("l", -.1, .10, 1.28, .9), l=("l", .2, -.6, -.1, .2)),
                dict(ka=(-.6, 1.7, -.3), ki=(.12, 2.35, 1.12), lean=.25, r=("l", -.2, -.5, .35, .4), l=("l", .2, -1.05, -.6, -.3)))[i % 3]
        k.append((t - .07, dict(pose, h=h + V(-.9 * d, -.35, .5), yaw=y, bank=0., saku=0.)))
        k.append((t, dict(pose, h=h, yaw=y)))
        k.append((t + .06, dict(pose, h=h + V(.10 * d, .05, -.05), yaw=y)))
    return k


_diri = dict(h=_zh, yaw=pi, lean=0., bank=0., saku=1., **_berdiri(0, 0))
GZB = Gerak("zems", (G0 - .5, _diri), (g(2.3), _diri), (g(2.75), dict(h=V(0, HZ - .22, 0), lean=.12, saku=0., ka=(-.45, 1.5, .35), ki=(.45, 1.5, .35))), (T_L, dict(h=V(0, HZ + .02, 0), lean=-.10, ka=(-1.0, 1.95, .25), ki=(1.0, 1.95, .25))), (g(3.45), dict(h=V(0, HZ - .30, 0), lean=.30, ka=(-.8, 1.5, -.3), ki=(.8, 1.5, -.3))), (g(3.62), dict(h=V(-.3, HZ + .8, -.6), lean=.35, r=("l", -.17, -1.2, -.35, 0), l=("l", .17, -1.1, -.55, 0))),
            *_kunci_kilat(),
            (g(6.5) + .14, dict(h=V(.3, 4.6, -.9), yaw=pi, lean=-.1, r=("l", -.17, -1.1, .1, 0), l=("l", .17, -1.0, .25, .1), ka=(-.7, 2.0, .2), ki=(.7, 2.0, .2))), (T_H, dict(h=V(0, HZ - .42, 0), yaw=pi, lean=.22, ka=(-.75, 1.6, .1), ki=(.75, 1.6, .1), **_berdiri(0, 0))), (T_H + .16, dict(h=V(0, HZ - .10, 0), lean=.05)), (T_H + .30, dict(_diri)), (T_P + .1, dict(_diri)), (g(8.9), dict(h=V(0, HZ - .10, 0), lean=.15)))
T_D0, T_D1, T_D2 = g(9), g(10), g(11.3)                                        # berlari di tanah, di dinding, melompat


def _lari_menara(T):
    """Berlari ke menara lalu tegak lurus di dindingnya."""
    z = float(kw(T, (T_D0 - .05, 0.0), (T_D0 + .12, -1.6), (T_D1 - .05, -17.3), (T_D1 + .08, DD + HZ), (99, DD + HZ)))
    y = float(kw(T, (T_D0 - .05, HZ), (T_D1 - .06, HZ + .05), (T_D1 + .10, 2.6), (T_D2 - .05, 14.6), (T_D2, 15.5), (99, 15.6)))
    k = ease(T_D1 - .10, T_D1 + .06, T)                                        # 0 = di tanah, 1 = di dinding
    R = rot(pi) @ tilt(.42 * (1 - k) * ease(T_D0 - .05, T_D0 + .08, T) - (pi / 2 - .32) * k)
    h = V(.25 * sin(5 * T) * k, y, z)
    fs = T * 9.5
    kk = []
    for d in (-1, 1):
        w = pi * fs + (pi if d > 0 else 0)
        dp, ng = .62 * sin(w), max(0, cos(w)) * .55
        if k < .5:
            p = V(h[0] - .17 * d, ng, h[2] - dp)
        else:
            p = V(h[0] - .17 * d, h[1] + dp + .15, DD + ng)
        kk.append((p, .5 * sin(w) * (ng > 0)))
    ay = sin(pi * fs)
    return h, R, kk, V(-.55, 1.72 + .2 * ay, .1 + .55 * ay), V(.55, 1.72 - .2 * ay, .1 - .55 * ay), V(0, 1, 0), 0.0


KT = JX + V(0, .45, .62)                                                       # telapak Zems mengenai dada raja
GZA = Gerak("zems", (T_D2 - .05, dict(h=V(0, 15.4, DD + HZ), yaw=pi, lean=-1.2, r=("l", -.17, -1.2, -.3, 0), l=("l", .17, -1.0, .4, .2), ka=(-.5, 1.8, .6), ki=(.5, 1.7, -.4), saku=0.)), (g(11.55), dict(h=V(0, 19.6, -14.9), lean=-.35, r=("l", -.17, -.6, .4, .4), l=("l", .17, -1.0, -.2, 0), ka=(-.8, 2.2, .2), ki=(.8, 2.2, .2))), (T_RETAK - .07, dict(h=V(0, 21.6, -13.9), lean=-.15, r=("l", -.17, -.35, .45, .6), l=("l", .17, -.7, -.4, -.2))),
            (T_RETAK, dict(h=V(0, 21.55, -14.25), lean=-.62, r=("w", *KT), l=("l", .17, -.8, -.3, 0), ka=(-.85, 1.9, .0), ki=(.85, 1.9, .0))), (T_RETAK + .15, dict(h=V(0, 21.6, -14.2), lean=-.58, r=("w", *(KT + V(0, .02, -.1))))), (T_RETAK + .36, dict(h=V(0, 22.3, -12.6), lean=-1.4, r=("l", -.17, -.7, .4, .3), l=("l", .17, -.8, .2, .2))), (g(13.4), dict(h=V(0, 20.0, -9.0), lean=-4.6)), (g(13.9), dict(h=V(0, 15.0, -6.0), lean=-2 * pi, r=("l", -.17, -1.25, .05, .1), l=("l", .17, -1.15, .12, .1), ka=(-.5, 1.8, .2), ki=(.5, 1.8, .2))),
            (g(14.3), dict(h=V(0, 10.0, -3.6), saku=1.)), (g(15) - .01, dict(h=V(0, HZ + .25, -.1), lean=-2 * pi + .02)), (g(15) + .09, dict(h=V(0, HZ - .28, 0), lean=-2 * pi + .12, **_berdiri(0, 0))), (g(15) + .32, dict(h=V(0, HZ, 0), lean=-2 * pi)), (99, dict(h=V(0, HZ, 0))))


def _daya_b(T):
    return float(kw(T, (g(1.9), 0), (g(2.6), .9), (T_H + .1, .9), (T_H + .4, .45), (T_P, .9), (g(12.6), .9), (g(13.8), 0), (99, 0)))


def serpih(m, T):
    """Serpihan muka jam dan roda gigi sesudah jam retak; juga dipakai saat waktu diputar balik."""
    hambur(m, T, PJ + V(0, -.5, .5), 61, 52, 7.0, V(0, 1.5, 6.5), .62, 15, .14, 7.5, (3, 1, 2), gigi=1)


def badai(m, T):
    gl = float(kw(T, (g(1.6), 0), (g(2.6), .55), (T_L + .1, .25), (T_H, .35), (T_H + .15, .75), (T_P - .02, .75), (T_P + .05, .1), (g(9), 0), (99, 0)))
    seting(m, T, redup=gl, retak=ease(T_RETAK + .16, T_RETAK + .22, T), pusar=.0)
    d = _daya_b(T)
    if T < T_D0 - .02:
        zems_g(m, T, GZB, "bz1", daya=d, angin=.7 * ease(g(2), g(2.6), T) * (1 - ease(T_H, T_H + .2, T)), jari=("batu", "batu"), rasa=dict(BIASA, mata=.66))
    elif T < T_D2 - .02:
        zems_g(m, T, _lari_menara, "bz2", daya=d, angin=1.0, jari=("batu", "batu"), rasa=dict(BIASA, mata=.66))
    else:
        zems_g(m, T, GZA, "bz3", daya=d, angin=.6 * (1 - ease(g(15), g(15.3), T)), jari=("batu", "batu"), rasa=dict(BIASA, mata=.66))
    takut = ease(T_L, T_L + .08, T) * (1 - ease(g(10.9), g(11.1), T)) + ease(T_RETAK, T_RETAK + .05, T)
    raja_g(m, T, GRB, "br1", kembang=.9 * ease(T_L, T_L + .1, T) * (1 - ease(g(5), g(5.4), T)) + .8 * ease(g(11), g(11.3), T) * (1 - ease(T_RETAK + .15, T_RETAK + .25, T)) + .9 * ease(g(13.2), g(13.5), T) * (1 - ease(g(15), g(15.2), T)), jari=(None, "kertas"),
           rasa=dict(buka=.75 * takut * (1 - ease(g(15.1), g(15.4), T)) + .5 * ease(g(11), g(11.3), T) * (T < T_RETAK), mata=1.05 + .4 * min(1, takut), marah=.9 * (1 - min(1, takut)), sedih=.8 * min(1, takut), senyum=-.2 if takut > .1 else .5))
    pasukan(m, T)
    if not HL.merekam():
        kl = [(g(3.55), V(0, 1.4, 0))] + [(g(4 + .5 * i), s_ + V(0, 1.9, .3)) for i, s_ in enumerate(SASAR)] + [(T_H - .04, V(0, 1.2, 0))]
        rd = 1 - ease(T_P, T_P + .25, T)
        if g(3.55) < T and rd > .02:                                           # jejak kilat biru yang tertinggal di udara
            for i, ((a, p), (b_, q)) in enumerate(zip(kl, kl[1:])):
                u = ease(a + .02, b_, T)
                if u <= 0:
                    continue
                n = 7
                h_ = np.random.default_rng(300 + i).random((n + 1, 3)) - .5
                t_ = [lerp(p, q, u * x / n) + (.75 * h_[x] * (0 < x < n)) for x in range(n + 1)]
                for x, y in zip(t_, t_[1:]):
                    m.rod(x, y, (.045 + .05 * (1 - ease(b_, b_ + .5, T))) * rd, CAHAYA, 1.0, 6)
    serpih(m, T - T_RETAK - .17)
    debu(m, PJ + V(0, 0, 1), T - T_RETAK - .17, 6.0, 16, 1.1, .5)
    debu(m, PD_, T - g(15), 3.2, 13, 1.0, .5)
    debu(m, Z0, T - g(15), 1.9, 9, .7, .4)
    debu(m, Z0, T - T_H, 2.4, 10, .8, .4)
    for j in range(6):
        t0 = T_D0 + .06 + j * (T_D1 - T_D0 - .1) / 6
        debu(m, V(0, 0, _lari_menara(t0)[0][2]), T - t0, 1.5, 6, .6, .4)


for _i in range(2, 18):
    globals()[f"badai{_i}"] = badai


@di_efek
def e_badai(T, eye):
    c = V(0, 1.6, 0)
    d = []
    if g(1.9) < T < T_L:
        d += X.tersedot(V(0, 2.0, 0), T, 2.6, X.ES_, 46, 2.4, benih=9, kuat=ease(g(1.9), g(2.5), T))
    d += X.dinding_kejut(Z0, T - T_L, X.ES_, 13.0, 3.6, .7) + X.cincin_suar(Z0 + V(0, .3, 0), T - T_L, 15.0, X.ES_, .6, .05, V(0, 1, 0)) + X.pukulan(c, T - T_L, 3.4, X.ES_, None, 50, benih=21, kilat=.35, laju=2.2) + X.tanah_retak(V(0, .05, 0), T - T_L, X.ES_, 3.4, 1.6)
    for i, s_ in enumerate(SASAR):
        t = T - g(4 + .5 * i)
        if 0 <= t < .8:
            p = s_ + V(0, 1.9, .55)
            d += X.pukulan(p, t, 1.9, X.ES_, None, 34, benih=22 + i, kilat=.3, laju=1.8) + X.cincin_suar(p, t, 4.2, X.ES_, .26, .05)
    for i in range(0, N_, 4):                                                  # semua pecah bersama
        d += X.pukulan(Q_K[i] + V(0, 2, 0), T - T_P - .012 * (i % 5), 2.6, X.EMAS_, None, 22, benih=30 + i, kilat=.10, laju=1.8)
    d += X.cincin_suar(V(0, 4.5, -2), T - T_P, 20.0, X.EMAS_, .6, .04) + X.cincin_suar(V(0, .3, 0), T - T_P, 18.0, X.ES_, .55, .04, V(0, 1, 0))
    d += X.cincin_suar(V(0, 1.0, DD + .3), T - T_D1, 3.6, X.ES_, .3, .05) + X.cincin_suar(V(0, 15.4, DD + 1.2), T - T_D2, 4.0, X.ES_, .3, .05, V(0, 1, 0))
    if T_D0 < T < T_RETAK - .1:
        h = (_lari_menara(T) if T < T_D2 else GZA(T))[0]
        h2 = (_lari_menara(T - .12) if T < T_D2 else GZA(max(T - .12, T_D2)))[0]
        d += X.garis_laju(h2, h, .08, X.ES_, .7, 14, .3, int(T * 20) % 7)
    d += X.pukulan(KT, T - T_RETAK, 3.4, X.ES_, None, 60, benih=41, kilat=.42, laju=2.4) + X.cincin_suar(KT, T - T_RETAK, 9.0, X.ES_, .32, .04)
    return d + X.pukulan(JT + V(0, -.8, .4), T - T_RETAK - .17, 4.6, X.EMAS_, None, 60, benih=42, kilat=.12, laju=2.2) + X.cincin_suar(JT, T - T_RETAK - .17, 15.0, X.EMAS_, .5, .03)


_hz = lambda T, *q: tuple((_lari_menara(T) if T_D0 <= T < T_D2 else GZA(T) if T >= T_D2 else GZB(T))[0] + V(*q))
_S = [s_ + V(0, 1.9, 0) for s_ in SASAR]
_T = [tuple(x + V(-.85 if x[0] > 0 else .85, -.1, .4)) for x in _S]                # di antara Zems dan raja yang dihantam
BIDIKAN_PASUKAN = [
    bidik("semua", [(F1 + .14, (1.6, 1.0, -5.4), (0, 2.2, -9), 56, 6), (TF + .12, (1.4, 1.0, -5.0), (0, 3.0, -9), 56, 1), (TE - .03, (1.2, 1.1, -4.8), (0, 3.1, -9), 54, -1)], "siang", (0, 0, -8), 24, .08),
    bidik("semua2", [(TE - .05, (-2.0, 1.3, -3.6), (0, 3.5, -9.5), 62, -6), (TE + .22, (-2.2, 1.9, 1.0), (0, 3.8, -9.5), 66, 0), (40.03, (-2.4, 2.9, 4.6), (0, 3.6, -9.0), 66, 2)], "siang", (0, 0, -6), 36, .08),
    bidik("semua3", [(40.00, (-1.3, 2.2, -2.9), (-2.6, 2.1, -9.4), 58, 5), (40.30, (-1.5, 2.2, -2.9), (-6.4, 2.0, -6.4), 58, 0), (40.60, (-1.4, 2.3, -3.1), (-7.8, 2.0, -2.4), 58, -3)], "siang", (-4, 0, -4), 34, .08),
    bidik("semua4", [(40.57, (1.9, 1.5, -4.7), (0, 3.2, -9), 56, -7), *_hentak(TK_ + .12, (1.8, 1.6, -5.0), (0, 3.2, -9), 50, -2, (2.0, 1.3, -4.3), (-.1, 3.1, -8.6), 60, 4), (41.24, (1.9, 1.4, -4.5), (-.1, 3.1, -8.6), 58, 1)], "siang", (0, 0, -8), 28, .08),
    bidik("semua5", [(41.21, (5.8, 10.2, 8.0), (0, 1.0, -1.8), 68, 7), (41.6, (3.8, 11.6, 8.2), (0, .8, -1.5), 66, 1), (42.02, (1.6, 12.8, 8.0), (0, .8, -1.1), 64, -4)], "siang", (0, 0, -1), 44, .10),
    bidik("semua6", [(41.99, (.9, 2.5, -4.5), (0, 2.66, 0), 40, 4), (42.6, (.55, 2.55, -4.0), (0, 2.68, 0), 37, 1), (G0 + .02, (.3, 2.6, -3.7), (0, 2.70, 0), 36, -2)], "siang_", (0, 0, 2), 30, .15),
    bidik("badai", [(G0, (7.5, 9.8, 6.5), (0, 1.6, 0), 60, -8), (g(1), (1.5, 11.2, 9.2), (0, 1.6, 0), 56, 0), (g(1.9), (-4.6, 10.6, 7.6), (0, 1.8, 0), 52, 6)], "siang", (0, 0, 0), 34, .08),
    bidik("badai2", [(g(1.88), (-1.5, 1.15, -3.0), (0, 2.3, 0), 62, -7), (g(2.5), (-.9, 1.1, -3.1), (0, 2.35, 0), 58, 0), (g(3) - .01, (-.3, 1.1, -3.0), (0, 2.4, 0), 54, 5)], "siang_", (0, 0, 0), 26, .07),
    bidik("badai3", [(g(3) - .02, (-3.0, 1.2, 8.6), (0, 2.6, -1), 54, 4), (g(3) + .12, (-3.6, 1.0, 10.0), (0, 4.0, -2), 68, -6), (g(3.72), (-2.8, 1.3, 9.0), (0, 5.2, -3), 64, 0)], "siang", (0, 0, -1), 40, .07),
    *[bidik(n, [(a, tuple(V(*e) + V(0, 0, .6)), p, fv, r), *_hentak(b_, e, p, fv - 4, r * .4, tuple(V(*e) + V(0, -.3, .5)), p, fv + 5, -r, .07), *_hentak(c_, e2, q, fv - 4, -.3 * r, tuple(V(*e2) + V(0, -.3, .5)), q, fv + 5, r, .07), (d_, tuple(V(*e2) + V(0, 0, .2)), q, fv + 2, .5 * r)], "siang", (0, 0, -3), 34, .05)
      for n, a, b_, c_, d_, e, e2, p, q, fv, r in (("badai4", g(3.70), g(4), g(4.5), g(4.86), (.4, 4.6, 4.2), (-.6, 6.2, 3.4), _T[0], _T[1], 58, 6),
                                                   ("badai5", g(4.84), g(5), g(5.5), g(5.86), (.8, 8.0, 1.6), (-.8, 7.0, .4), _T[2], _T[3], 58, -7),
                                                   ("badai6", g(5.84), g(6), g(6.5), g(6.82), (1.0, 9.6, 3.2), (-1.4, 7.6, 6.4), _T[4], _T[5], 58, 7))],
    bidik("badai7", [(g(6.80), (2.2, 1.5, -5.4), (0, 2.6, 0), 58, 5), (g(7.1), (1.8, 1.5, -5.6), (0, 2.5, 0), 56, 0), (g(7.55), (1.5, 1.6, -5.3), (0, 2.6, 0), 52, -1)], "siang_", (0, 0, 0), 34, .09),
    bidik("badai8", [(g(7.53), (-3.4, 2.0, 11.0), (0, 5.2, -3), 62, -3), (g(8) - .01, (-3.0, 2.0, 10.4), (0, 5.2, -3), 60, 0), (g(8) + .12, (-3.6, 1.6, 12.0), (0, 5.4, -3), 70, 5), (g(8.52), (-3.0, 1.8, 11.2), (0, 5.8, -4), 66, 1)], "siang", (0, 0, -2), 42, .05),
    bidik("badai9", [(g(8.50), (-2.4, 16.6, -11.8), (0, 18.6, -18.6), 56, -6), (g(8.8), (-2.0, 16.9, -12.4), (0, 18.7, -18.6), 50, -1), (g(9.22), (-1.8, 17.1, -12.9), (0, 18.8, -18.6), 46, 2)], "siang", (0, 16, -18), 22, .10),
    bidik("badai10", [(g(9.20), (5.6, 1.4, -3.0), _hz(g(9.2), 0, .8, 0), 62, -7), (g(9.45), (5.6, 1.4, -6.2), _hz(g(9.47), 0, .8, 0), 62, -4), (g(9.7), (5.4, 1.5, -10.4), _hz(g(9.72), 0, .9, 0), 62, 0), (g(9.95), (5.0, 1.6, -13.2), _hz(g(9.97), 0, 1.0, 0), 62, 3), (g(10.1), (4.6, 1.7, -13.8), _hz(g(10.1), 0, 1.4, .3), 64, 6)], "siang", (0, 0, -12), 30, .06),
    bidik("badai11", [(g(10.08), (3.2, 2.0, -12.6), _hz(g(10.08), 0, 1.6, .5), 66, 8), (g(10.35), (3.0, 3.8, -12.4), _hz(g(10.35), 0, 1.6, .5), 64, 5), (g(10.6), (2.7, 6.0, -12.4), _hz(g(10.6), 0, 1.7, .4), 64, 2), (g(10.85), (2.4, 9.0, -12.2), _hz(g(10.85), 0, 2.2, .3), 64, -2), (g(11.12), (2.0, 11.6, -12.0), _hz(g(11.12), 0, 3.0, .2), 64, -5)], "siang", (0, 10, -18), 30, .07),
    bidik("badai12", [(g(11.10), (-7.4, 17.0, -10.6), (0, 18.2, -16.6), 62, -6), (g(11.6), (-8.4, 19.4, -10.4), (0, 21.0, -15.0), 58, -1), *_hentak(T_RETAK, (-8.4, 20.6, -11.2), (0, 22.4, -14.6), 54, 1, (-9.2, 20.0, -10.4), (0, 22.4, -15.4), 64, 6), (T_RETAK + .17, (-9.0, 20.0, -10.2), (0, 22.0, -16.0), 64, 3)], "samping", (0, 18, -16), 26, .05),
    bidik("badai13", [(T_RETAK + .15, (1.6, 15.0, -4.0), (0, 21.0, -19.5), 56, 4), (T_RETAK + .30, (2.2, 13.6, -1.0), (0, 20.6, -19.5), 66, -5), (g(13.35), (1.6, 13.4, .6), (0, 19.4, -19.0), 62, 0)], "siang", (0, 16, -16), 36, .06),
    bidik("badai14", [(g(13.33), (-5.6, 1.2, 4.4), (0, 15.5, -10.5), 64, -7), (g(14.2), (-5.0, 1.2, 4.6), (0, 9.0, -6.4), 64, 0), *_hentak(g(15), (-4.9, 1.2, 4.6), (0, 2.6, -3.2), 58, 2, (-5.3, .9, 5.2), (0, 2.5, -3.2), 64, -4), (G1 + .04, (-4.8, 1.2, 4.9), (0, 2.4, -3.2), 58, 0)], "siang", (0, 0, -4), 36, .07),
]
