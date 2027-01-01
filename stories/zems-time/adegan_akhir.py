# ############################################################ "My clock! It's stuck!"
PK_ = PD_
_MC, _MS, _MY, _MW, _MB = (mulai(x) for x in ("my clock", "it's stuck", "you broke it", "what happens now", "see you yesterday"))
DADA = (.16, 2.02, .98)                                                        # telapak kiri di jam dada
GMR = Gerak("tock", (G1 - .3, dict(h=PK_ + V(0, .55, .1), lean=-.12, r=("l", -.34, -.38, 1.12, .9), l=("l", .34, -.38, 1.12, .9), ka=(-.75, 1.45, .55), ki=(.7, 1.3, .5), D=(-.5, 1, .2))), (_MC - .18, dict(h=PK_ + V(0, .56, .1), lean=.02)), (_MC + .06, dict(h=PK_ + V(0, .60, .1), lean=.16, ki=DADA)), (_MS - .10, dict(h=PK_ + V(0, .58, .1), lean=.10)), (_MS + .16, dict(h=PK_ + V(0, .62, .1), lean=-.14, ki=(.92, 2.0, .55))),
            (_MY, dict(h=PK_ + V(0, .58, .1), lean=.05, ki=(.5, 1.7, .8))), (_MW - .38, dict(h=PK_ + V(0, .62, .15), lean=.12, ki=(.6, 1.5, .6))), (_MW - .05, dict(h=RT + V(0, HT - .55, .15), lean=.28, r=TAPAK(RT, -1, 1.3), l=TAPAK(RT, 1, 1.3), ki=(.7, 1.6, .7), ka=(-.7, 1.5, .5), D=(-.25, 1, .15))), (_MW + .25, dict(h=RT + V(0, HT - .30, .15), lean=.12, ki=(.75, 1.95, .75))), (_MB, dict(h=RT + V(0, HT - .42, .18), lean=.16, ki=(.5, 1.6, .65))), (T_SEDOT, dict(h=RT + V(0, HT - .55, .2), lean=.20, r=TAPAK(RT, -1), l=TAPAK(RT, 1), ka=(-.5, 1.5, .5), ki=(.5, 1.5, .6), D=(-.2, 1, .1))), (T_SEDOT + 1, dict(h=RT + V(0, HT - .55, .2))))


def macet(m, T):
    """Raja terduduk di antara serpihan jamnya; jarumnya macet."""
    seting(m, T, retak=1.0)
    b = max(bicara(T, *U[n][:2]) for n in ("my clock", "it's stuck", "what happens now"))
    pk = .05 * sin(34 * T) * denyut(_MS - .05, _MS + .55, T)
    raja_g(m, T, GMR, "mr", jari=(None, "kertas"), telapak=(None, V(0, 0, -1) if T < _MS else None), arah=(None, V(-.8, .5, .1) if T < _MS else None), nod=.22 * ease(_MC - .1, _MC + .1, T) * (1 - ease(_MS, _MS + .15, T)) + pk, turn=.10 * sin(20 * T) * denyut(_MS, _MS + .5, T),
           rasa=dict(buka=b, sedih=.85, mata=1.25 + .15 * b, marah=0, senyum=-.35, alis=.5, lirik=(0, -.7 * ease(_MC - .1, _MC + .05, T) * (1 - ease(_MS, _MS + .1, T)))))
    v = max(bicara(T, *U[n][:2]) for n in ("you broke it", "see you yesterday"))
    l = ease(_MB - .22, _MB + .08, T) * (1 - ease(T_SEDOT - .20, T_SEDOT - .02, T))     # lambaian kecil
    ka = tuple(lerp(V(-.30, 1.63, .15), V(-.58, 2.28, .62) + V(.07 * sin(15 * T), 0, 0) * (l > .9), l) + V(-.22 * sin(pi * l), 0, .08 * sin(pi * l))) if l > 0 else None
    zems(m, T, Z0, pi, id="mz", ka=ka, jari=("kertas" if l > .3 else None, None), arah=(V(-.1 + .30 * sin(15 * T), 1, .1), None) if l > .3 else (None, None), telapak=(V(0, 0, 1), None) if l > .3 else (None, None), nod=-.02 - .05 * ease(51.9, 52.2, T), rasa=dict(buka=.55 * v, mata=.72, alis=-.35 + .15 * l, senyum=.02 + .25 * l, lirik=(0, .15)))
    serpih(m, T - T_RETAK - .17)


macet2 = macet3 = macet4 = macet5 = macet6 = macet
BIDIKAN_AKHIR = [
    bidik("macet", [(G1 + .01, (-1.5, 1.9, -1.7), (.10, 2.05, -6.0), 52, -5), (_MC + .1, (-1.4, 1.9, -1.9), (.10, 2.15, -6.0), 49, -1), (_MS - .06, (-1.25, 1.9, -2.2), (.10, 2.2, -6.0), 47, 1)], "siang", (0, 0, -5), 22, .12),
    bidik("macet2", [(_MS - .09, (1.7, .7, -1.5), (0, 4.4, -8.0), 62, 7), (_MS + .2, (1.6, .7, -1.8), (0, 4.6, -8.0), 60, 2), (_MY - .10, (1.5, .8, -2.0), (0, 4.7, -8.0), 58, 0)], "siang", (0, 0, -6), 30, .09),
    bidik("macet3", [(_MY - .13, (.9, 2.5, -4.1), (0, 2.68, 0), 38, 4), (_MY + .4, (.6, 2.55, -3.8), (0, 2.70, 0), 36, 1), (_MW - .22, (.4, 2.6, -3.6), (0, 2.70, 0), 35, -1)], "siang_", (0, 0, 0), 20, .15),
    bidik("macet4", [(_MW - .25, (-2.6, 2.9, 2.4), (.5, 2.5, -5.8), 50, -5), (_MW + .3, (-2.4, 3.0, 2.0), (.45, 2.9, -5.6), 47, -1), (_MB - .14, (-2.3, 3.0, 1.7), (.42, 2.9, -5.6), 46, 1)], "siang", (0, 0, -4), 26, .13),
    bidik("macet5", [(_MB - .17, (-1.5, 2.3, -3.7), (.22, 2.50, 0), 52, -4), (_MB + .4, (-1.2, 2.4, -3.5), (.22, 2.55, 0), 49, 0), (T_SEDOT + .01, (-1.0, 2.45, -3.3), (.16, 2.60, 0), 47, 2)], "siang_", (0, 0, 0), 20, .15),
]
