# ############################################################ pembuka dan penutup: beranda, malam berkabut (detik negatif = penutup)
DP = V(0, 0, 2.45)                                                             # tempat Death berdiri
AY_P = Ayun((-3, (-.86, 1.42, -.22), (-.26, 1, -.10), (.85, .0, -.5)), (4.6, (-.86, 1.42, -.22), (-.26, 1, -.10), (.85, .0, -.5)), (5.2, (-.90, 1.62, -.25), (-.20, 1, -.05), (.85, .0, -.5)), (6.5, (-.90, 1.62, -.25), (-.20, 1, -.05), (.85, .0, -.5)), (7.0, (-.86, 1.45, -.2), (-.22, 1, -.05), (.85, .0, -.5)), (9.5, (-.86, 1.45, -.2), (-.22, 1, -.05), (.85, .0, -.5)))


def pintu(m, T):
    seting(m, T)
    bk = kw(T, (T_BUKA, 0), (T_BUKA + .42, 1.75), (T_BUKA + .62, 1.62), (8.80, 1.62), (9.04, .0))
    rumah(m, pintu=bk)
    # Death datang melayang lewat jalan setapak lalu mengetuk
    d = kw(T, (-2.2, 4.6), (-.75, .25), (-.40, 0), (9, 0))
    ket = sum(denyut(t - .12, t + .12, T) for t in T_KETUK)
    tg = lerp(V(.60, 1.50, .30), V(.34, 2.30, .92 + .30 * ket), ease(-.75, -.25, T) * (1 - ease(1.25, 1.75, T)))
    tunduk = ease(3.70, 4.0, T) * (1 - ease(4.55, 4.8, T))                       # melihat kakinya
    gosok = tunduk * sin(17 * T)
    condong = ease(4.7, 5.2, T) * (1 - ease(7.5, 7.9, T))
    undang = ease(6.45, 6.85, T) * (1 - ease(7.8, 8.1, T))
    tg = lerp(tg, V(.50, 1.95, 1.02), undang)
    kaget = ease(8.86, 9.02, T)
    o = DP + V(0, 0, d + .25 * kaget)
    yw = pi - .30 * (1 - ease(1.6, 2.4, T)) - (.16 + .36 * (1 - ease(4.5, 5.1, T))) * ease(1.6, 2.4, T)
    A = rot(yw)
    kaki = [(o + 1.42 * (A @ V(.15 * s, .10 + .05 * max(0, s * gosok), -.05 + .22 * s * gosok)), None, A @ tilt(.5 * (1 - tunduk))) for s in (-1, 1)]
    ka, D, tb = AY_P(T)
    maut(m, T, o, yw, "pd", D=D, tebas=tb, ka=ka, ki=tuple(tg), jari=(None, "batu" if T < 1.6 else None), feet=kaki, lean=.10 + .16 * condong - .12 * kaget, nod=.10 + .42 * tunduk + .12 * condong, turn=-.34 * (1 - ease(1.5, 2.3, T)) * ease(-2.2, -.6, T) - .22 * ease(2.0, 2.6, T) * (1 - ease(7.4, 7.8, T)),
         rasa=dict(buka=bc(T, "It is time,", "Margaret."), marah=.45 + .3 * condong - .9 * tunduk - .5 * kaget, mata=1.0 + .25 * tunduk + .3 * kaget, alis=.7 * tunduk + .8 * kaget, sedih=.4 * tunduk, lirik=(.3 * (T < 2), -.5 * (T > 2.3) - .4 * tunduk), senyum=.5 * (T < 2)))
    if not HL.merekam():
        jiwa(m, T, o + V(0, .2, 0), 1.3, 9, 2, .07, 3.6)
    # nenek membuka pintu
    if T > T_BUKA - .25 or HL.merekam():
        tj = ease(3.50, 3.72, T) * (1 - ease(4.45, 4.75, T))
        tk = ease(8.20, 8.45, T)                                               # menutup pintu di depan muka Death
        nenek(m, T, V(.35 * ease(8.3, 8.8, T), 0, lerp(-.95, .42, ease(T_BUKA, T_BUKA + .45, T)) - 3.1 * ease(8.28, 8.85, T)), pi * ease(8.18, 8.48, T), "pn", ki="pinggang" if T < 8.15 else (.50, 1.5, .2), ka=tuple(lerp(lerp(V(-.52, 1.42, .2), V(-.30, 1.72, .86), tj), V(-.50, 1.5, .2), tk)), jari=("tunjuk" if tj > .3 else None, None), arah=(V(.05, -.75, .65), None) if tj > .05 else (None, None), telapak=(V(.4, -.6, -.6), None) if tj > .05 else (None, None),
              nod=-.30 + .25 * tj - .05 * condong, turn=.10 * sin(1.1 * T) * (1 - tj), lean=.05 * tj, bob=-.02 * denyut(3.6, 4.1, T), rasa=dict(buka=bc(T, "You're late.", "Wipe your feet.", "Not before my show."), marah=.35, alis=.15 - .3 * tk, mata=.85 - .25 * denyut(7.5, 8.7, T), lirik=(.0, .6 - .9 * tj), senyum=.0))


pintu2 = pintu
BIDIKAN_PINTU = [
    bidik("pintu", [(0, (2.35, 1.45, .62), (-.25, 3.55, 2.45), 64, -5), (.6, (2.66, 1.60, .74), (-.22, 3.50, 2.45), 64, -4), (1.3, (3.35, 1.80, 1.0), (-.15, 3.25, 2.25), 64, -3), (2.1, (4.5, 2.1, 1.5), (-.1, 2.75, 1.55), 62, 0), (3.3, (5.75, 2.5, 2.45), (-.1, 2.5, 1.45), 62, 1), (4.5, (5.0, 1.6, 1.3), (-.1, 2.5, 1.35), 64, 0),
                    (5.6, (4.0, 1.5, .9), (-.1, 3.1, 1.8), 64, -4), (6.9, (3.05, 1.55, .45), (-.1, 3.45, 2.2), 60, -5), (7.7, (3.3, 1.9, 1.75), (-.05, 2.15, .15), 58, 0), (8.6, (2.9, 2.0, 2.3), (-.05, 2.25, .05), 58, 2), (T_DALAM, (3.1, 2.1, 2.9), (-.05, 2.4, .3), 60, 2)], "malam", pusat=(0, 2, 1), lebar=12),
    bidik("pintu2", [(T_PINTU2, (7.6, 2.7, .6), (-.4, 3.0, 5.6), 56, 3), (T_PINTU2 + .7, (5.6, 2.2, .1), (-.3, 3.2, 3.9), 58, 0), (LAMA - .5, (3.1, 1.6, .40), (-.25, 3.5, 2.55), 62, -4), (LAMA, (2.35, 1.45, .62), (-.25, 3.55, 2.45), 64, -5)], "malam", pusat=(0, 2, 1), lebar=12),
]


@di_efek
def e_pintu(T, eye):
    out = X.cincin_suar(V(0, 2.2, .2), T - 9.03, 1.6, X.EMAS_, .3, .05, V(0, 0, 1))
    if T > 4.6:
        out += X.suar_diam(V(0, 1.03 * 1.42 + 1.9, 2.0), .5 * ease(4.6, 5.2, T) * (1 - ease(7.6, 8, T)), X.ES_, .5)
    return out
