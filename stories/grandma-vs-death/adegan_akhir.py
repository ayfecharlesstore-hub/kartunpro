# ############################################################ "Now sit. You're all bones.": Death makan sup, memakai syal rajutan merah
KD, KT = MEJA + 1.95 * V(sin(-2.1), 0, cos(-2.1)), MEJA + 1.95 * V(sin(2.1), 0, cos(2.1))
NM = MEJA + V(-.05, 0, -2.25)
MG = MEJA + V(-.92, 1.68, -.42)                                                # mangkuk Death


def mangkuk(m, c, T, sup=True):
    putar(m, c, [.01, .20, .36, .44, .40, .01], [0, .0, .12, .32, .32, .20], CAT, 15, garis=.022, n=25)
    putar(m, c, [.452, .455, .44], [.22, .27, .30], CAT, 0, garis=0, n=25)
    putar(m, c, [.01, .38, .39], [.285, .285, .25], CAT, 6, garis=0, n=25)
    for j, (x, z) in enumerate(((.12, .1), (-.15, .06), (.0, -.16), (.2, -.08))):
        bola(m, c + V(x, .29, z), V(.055, .03, .055), CAT, eye3, .008, (3, 0, 2, 3)[j], 9, 6)


def makan(m, T):
    seting(m, T, redup=.0)
    rumah(m, pintu=0.0, meja=True, tanpa_atap=True)
    u = ease(53.35, 53.85, T)
    heran = ease(54.6, 55.0, T)
    haru = ease(55.7, 56.1, T)
    RUPA["syal"] = True
    yd = float(np.arctan2(*(MEJA + V(.2, 0, 1.2) - KD)[[0, 2]]))
    maut(m, T, KD, yd, "md", sabit__=False, tinggi=0.0, bob=-.52, ka=tuple(lerp(V(-.42, 1.62, .62), V(-.15, 1.66, .70), haru)), ki=tuple(lerp(V(.42, 1.62, .62), V(.15, 1.66, .70), haru)), lean=.04 + .16 * heran, nod=.10 + .18 * heran - .15 * haru, turn=kw(T, (52.4, -.35), (53.4, -.30), (54.4, .0), (57, .0)),
         rasa=dict(buka=bc(T, "Is that...", "soup?"), marah=-.1, sedih=.35 * heran, mata=1.0 + .4 * heran, alis=.3 + .8 * heran, lirik=(-.3 * (1 - heran), -.6 * heran), senyum=.2 + .9 * haru))
    RUPA["syal"] = False
    yt = float(np.arctan2(*(MEJA + V(-.4, 0, 1.0) - KT)[[0, 2]]))
    sg = ease(54.5, 56.6, T)
    tommy(m, T, KT + V(0, .36, 0), yt, "mt", ka=(-.30, 2.0, .80), ki=(.45, 1.85, .62), turn=.25 + .1 * sin(1.3 * T), nod=.05, bob=0, feet=[(KT + V(0, .5, 0) + .64 * (rot(yt) @ V(.17 * d, .0, .42)), 0) for d in (-1, 1)], rasa=dict(mata=1.0, senyum=.95, alis=.3, buka=.25 * sg))
    sj = lerp(V(-.30, 1.9, .95), V(-.55, 2.0, .85), u)
    nenek(m, T, NM, lerp(.0, -.45, ease(52.4, 53.3, T)), "mn", ka=tuple(lerp(sj, V(-.50, 1.5, .30), ease(53.9, 54.4, T))), ki=("pinggang" if T > 53.9 else (.42, 1.7, .62)), jari=((.4, .4, .4, .4, .7), None), nod=.06, turn=.05 * sin(2 * T), lean=.16 * (1 - ease(53.9, 54.4, T)) * u, rasa=dict(buka=bc(T, "Now sit.", "You're all bones."), senyum=.6, mata=.85, marah=.0, alis=.2))
    if HL.merekam():
        return
    mangkuk(m, lerp(MEJA + V(-.35, 2.15, -1.05), MG, u) + V(0, .22 * sin(pi * u), 0), T)
    mangkuk(m, MEJA + V(.95, 1.68, -.35), T)
    for c in (MEJA + V(-.55, 1.70, .05), MEJA + V(.55, 1.70, .05)):
        m.rod(c, c + V(.10, 0, .5), .028, CAT, 28, 7)
        bola(m, c + V(-.02, 0, -.08), V(.08, .03, .12), CAT, eye3, .012, 28, 11, 7)
    putar(m, MEJA + V(.05, 1.68, .55), [.01, .30, .42, .40, .42], [0, 0, .12, .40, .42], CAT, 5, garis=.025, n=25)       # panci sup di tengah
    putar(m, MEJA + V(.05, 1.68, .55), [.42, .40, .10, .10, .01], [.42, .46, .54, .62, .63], CAT, 5, garis=.025, n=25)
    for c in (lerp(MEJA + V(-.35, 2.15, -1.05), MG, u) + V(0, .22 * sin(pi * u), 0), MEJA + V(.95, 1.68, -.35)):      # uap sup
        for j in range(3):
            q = [c + V(.14 * (j - 1) + .05 * sin(5 * x + 3 * T + 2 * j), .36 + .62 * x, .04 * (j - 1)) for x in np.linspace(0, 1, 9)]
            juntai(m, q, .030 * np.sin(np.pi * np.linspace(.06, .97, 9)), CAT, 15, 0, 1.0, 7)
    sabit(m, V(-1.15, 1.76, -9.0), unit(V(.14, 1, -.12)), V(-1, .1, .25), 1.15)                          # sabit disandarkan di dapur
    bola_benang(m, MEJA + V(-.05, 1.94, -.1) + V(.55, 0, .75), .24, .3)
    for c, r in ((V(-1.6, TRP, -4.6), 0), (V(-1.2, TRP, -4.3), .9), (V(-2.0, TRP, -4.8), -.7)):           # langit-langit ditambal papan
        kotak(m, c, (3.4, .08, .55), KAYU_K, 31, rot(.5 + r), .03)


TRP = 5.50
BIDIKAN_MAKAN = [bidik("makan", [(T_MAKAN, (5.2, 3.7, -1.2), (2.5, 2.4, -7.4), 64, 3), (53.3, (4.5, 3.3, -1.3), (2.4, 2.45, -7.4), 62, 1), (54.3, (3.5, 3.0, -1.9), (2.0, 2.6, -7.4), 59, -1), (55.4, (2.6, 2.75, -2.5), (1.5, 2.75, -7.4), 56, -2), (T_PINTU2, (1.6, 2.6, -2.9), (1.25, 2.85, -7.4), 53, -3)], "lampu", pusat=(2, 2, -6), lebar=9)]

