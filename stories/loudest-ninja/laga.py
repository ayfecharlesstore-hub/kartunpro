"""Gerak bertarung yang hidup: tubuh bersendi, ancang-ancang, tebasan, menghindar, menangkis, terpental.
Semua sikap disambung terus-menerus; tidak ada pose yang berganti mendadak dan tidak ada yang berdiri beku."""
from functools import lru_cache
from math import cos, pi, sin

import numpy as np
from ninja import *  # noqa: F401,F403
from ninja import ARANG, BAYANG, CAT, HITAM, JINGGA, JUBAH_BIRU, KUNING, LAVENDER, MATA, MERAH, PASIR_, PERAK, Cetakan, V, bola, ease, eye3, lerp, putar, roll, rot, segi, tilt, unit
from scipy.interpolate import PchipInterpolator

__all__ = ["ninja2", "bayangan", "Pelaku", "Duel", "badan", "WARNA"]
WARNA = (MERAH, KUNING, JINGGA, LAVENDER)


def _s(pinggul, condong, puntir, kakiL, kakiR, tanganL, tanganR, arah):
    """pinggul (x y z), condong (depan, samping), puntir badan, telapak kiri/kanan, tangan kiri/kanan, arah pedang."""
    return np.array([*pinggul, *condong, puntir, *kakiL, *kakiR, *tanganL, *tanganR, *arah], float)


S = dict(
    siaga=_s((0, 1.18, 0), (.14, 0), -.25, (-.34, 0, .44), (.38, 0, -.40), (.12, 1.72, .70), (.32, 1.82, .60), (-.30, .85, .45)),
    siaga2=_s((.06, 1.10, .08), (.20, .05), -.40, (-.36, 0, .52), (.40, 0, -.36), (.02, 1.60, .76), (.24, 1.66, .68), (-.10, .80, .60)),
    a_kanan=_s((.10, 1.26, -.22), (-.10, -.06), .85, (-.30, .10, .40), (.40, 0, -.52), (.48, 2.35, .20), (.78, 2.50, -.10), (.45, .60, -.66)),
    t_kanan=_s((-.05, .98, .40), (.42, .08), -.70, (-.36, 0, -.62), (.26, 0, .98), (-.42, 1.40, .85), (-.24, 1.30, 1.02), (-.82, -.22, .52)),
    l_kanan=_s((-.08, 1.05, .32), (.26, .06), -1.05, (-.36, 0, -.56), (.28, 0, .84), (-.85, 1.62, .15), (-.70, 1.48, .42), (-.66, .25, -.70)),
    a_kiri=_s((-.10, 1.24, -.18), (-.06, .08), -.95, (-.40, 0, -.48), (.30, .08, .42), (-.86, 2.20, .02), (-.62, 2.35, .18), (-.50, .60, -.62)),
    t_kiri=_s((.05, 1.00, .38), (.38, -.08), .65, (-.26, 0, .96), (.38, 0, -.60), (.40, 1.42, .85), (.72, 1.46, .78), (.84, -.12, .52)),
    l_kiri=_s((.08, 1.08, .28), (.18, -.06), 1.00, (-.28, 0, .82), (.38, 0, -.54), (.62, 1.75, .30), (.96, 1.85, .10), (.60, .40, -.68)),
    a_atas=_s((0, 1.34, -.12), (-.26, 0), .10, (-.28, .12, .36), (.36, 0, -.46), (-.08, 2.98, -.02), (.12, 3.06, -.10), (.02, .35, -.94)),
    t_atas=_s((0, .88, .42), (.58, 0), -.10, (-.32, 0, -.70), (.30, 0, .92), (-.10, 1.14, 1.05), (.08, 1.08, 1.12), (0, -.38, .92)),
    l_atas=_s((0, .94, .34), (.46, 0), -.20, (-.32, 0, -.64), (.30, 0, .82), (-.16, 1.00, .92), (.02, .94, .98), (-.15, -.60, .78)),
    a_tusuk=_s((.05, 1.08, -.32), (.06, -.05), .85, (-.32, 0, .40), (.40, 0, -.56), (.42, 1.62, .22), (.66, 1.66, -.12), (-.18, .08, .98)),
    t_tusuk=_s((0, .92, .58), (.30, 0), -.60, (-.34, 0, -.74), (.24, 0, 1.12), (-.30, 1.72, .92), (.02, 1.80, 1.42), (0, .02, 1.0)),
    l_tusuk=_s((0, .96, .48), (.22, 0), -.50, (-.34, 0, -.70), (.24, 0, 1.00), (-.26, 1.66, .84), (.06, 1.74, 1.22), (-.05, .10, .99)),
    a_sapu=_s((.10, .84, -.10), (.34, -.12), .95, (-.42, 0, .50), (.44, 0, -.50), (.66, 1.10, .22), (.94, 1.06, -.10), (.88, -.10, -.46)),
    t_sapu=_s((-.10, .70, .28), (.52, .10), -.85, (-.46, 0, -.52), (.34, 0, .88), (-.50, .82, .86), (-.30, .72, 1.04), (-.92, -.06, .38)),
    l_sapu=_s((-.10, .84, .24), (.36, .08), -1.10, (-.44, 0, -.48), (.34, 0, .78), (-.90, 1.10, .20), (-.74, .98, .48), (-.70, .10, -.70)),
    a_tendang=_s((0, 1.22, -.10), (.10, 0), .30, (-.26, 0, -.10), (.22, .75, .20), (-.62, 1.75, .30), (.62, 1.90, .05), (.45, .75, -.45)),
    t_tendang=_s((0, 1.30, .22), (-.42, 0), -.15, (-.24, 0, -.16), (.10, 1.78, 1.42), (-.88, 1.85, .05), (.86, 1.95, -.30), (.50, .45, -.72)),
    l_tendang=_s((0, 1.24, .12), (-.10, 0), 0, (-.26, 0, -.14), (.24, .62, .62), (-.66, 1.75, .30), (.66, 1.85, .10), (.30, .80, -.40)),
    hindar=_s((-.16, .66, -.08), (.62, .22), .35, (-.62, 0, .36), (.60, 0, -.34), (-.40, .95, .70), (.62, 1.05, .20), (.72, .10, -.66)),
    condong=_s((0, 1.06, -.26), (-.62, 0), .15, (-.34, 0, .46), (.36, 0, -.52), (-.80, 1.70, .20), (.82, 1.62, .06), (.66, -.10, -.70)),
    udara=_s((0, 1.42, 0), (.24, 0), .10, (-.24, .78, -.42), (.26, 1.02, .40), (-.78, 2.30, .30), (.52, 2.90, .02), (.12, .75, -.62)),
    gulung=_s((0, 1.30, 0), (.85, 0), 0, (-.22, .98, .42), (.22, .98, .42), (-.30, 1.35, .72), (.30, 1.35, .72), (.80, .10, .35)),
    jongkok=_s((0, .62, 0), (.50, 0), -.20, (-.48, 0, .34), (.46, 0, -.34), (-.42, .42, .62), (.66, 1.20, -.12), (.42, .30, -.84)),
    lari=_s((0, 1.28, .04), (.46, 0), 0, (-.16, 0, .30), (.16, 0, -.30), (-.46, 1.52, -.62), (.44, 1.56, -.62), (.12, .22, -.96)),
    maju=_s((0, 1.22, .06), (.36, 0), .35, (-.18, 0, .40), (.18, 0, -.40), (.42, 2.10, .22), (.70, 2.24, -.06), (.36, .62, -.68)),
    tangkis=_s((0, 1.04, -.10), (-.14, 0), .10, (-.36, 0, .48), (.40, 0, -.50), (-.46, 2.20, .72), (.42, 2.30, .72), (-.98, -.12, .10)),
    kena=_s((0, 1.20, -.10), (-.66, .10), .30, (-.32, .34, .62), (.30, .52, .72), (-.92, 2.15, .62), (.94, 2.35, .52), (.50, .80, .20)),
    kaget=_s((0, 1.30, -.06), (-.10, 0), 0, (-.24, 0, .10), (.24, 0, -.06), (-.30, 2.02, .62), (.32, 1.98, .62), (.60, .55, .55)),
)
S["sikap"] = S["siaga"]


def _anggota(m, a, b, tekuk, L, r, bahan, garis):
    """Lengan atau kaki dua ruas; sendinya menekuk ke arah tekuk."""
    d = b - a
    n = np.linalg.norm(d)
    if n > 1.98 * L:
        b = a + d * (1.98 * L / n)
        d, n = b - a, 1.98 * L
    u = d / max(n, 1e-6)
    t = tekuk - u * (tekuk @ u)
    j = a + d * 0.5 + t / max(np.linalg.norm(t), 1e-6) * np.sqrt(max(L * L - n * n / 4, 0.0))
    m.rod(a, j, r, *bahan, 7)
    m.rod(j, b, r * 0.92, *bahan, 7)
    m.ball(j, r * 1.02, *bahan, n=9, m=7)
    if garis:
        g = r + 0.040
        m.rod(a, j, g, 3, 0, 7)
        m.rod(j, b, g * 0.95, 3, 0, 7)
    return b


def badan(m, v, warna=None, garis=True, hembus=(0, 0, -1), T=0.0, pedang_=True, tangan_kosong=False):
    """Satu petarung di koordinat sendiri, menghadap +z. warna None = prajurit bayangan."""
    bayang = warna is None
    K = (BAYANG, 0) if bayang else (CAT, JUBAH_BIRU)
    K2 = (BAYANG, 0) if bayang else (CAT, warna)
    g = 0.045 if garis else 0
    hip = v[0:3]
    B = rot(v[5] * 0.45) @ roll(v[4]) @ tilt(v[3])
    D_ = B @ rot(v[5] * 0.55)                                                  # bahu berputar lebih jauh daripada pinggul
    P = lambda x, y, z: hip + B @ V(x, y, z)
    for d, k in ((-1, v[6:9]), (1, v[9:12])):
        k = _anggota(m, P(0.16 * d, 0, 0), k + V(0, 0.10, 0), V(0.25 * d, 0.25, 1.0), 0.74, 0.125, K, garis)
        ujung = tilt(0.5 * min(1.0, k[1] - 0.05)) if k[1] > 0.12 else eye3
        bola(m, k + ujung @ V(0, -0.02, 0.09), V(0.10, 0.09, 0.19), K[0], ujung, g * 0.6, K[1], 9, 6)
    putar(m, hip, [0.02, 0.34, 0.38, 0.36, 0.30], [-0.12, -0.06, 0.18, 0.36, 0.44], *K, B, 0.88, g, 15)
    putar(m, hip, [0.30, 0.37, 0.40, 0.25, 0.02], [0.36, 0.50, 0.86, 1.10, 1.12], *K, D_, 0.84, g, 15)
    putar(m, hip, [0.36, 0.42, 0.42, 0.36], [0.12, 0.14, 0.28, 0.30], *K2, B, 0.90, 0, 15)
    H = rot(v[5] * 0.15) @ roll(v[4] * 0.4) @ tilt(np.clip(v[3], -0.8, 0.8) * 0.45)
    c = P(0, 1.18, 0.02) + H @ V(0, 0.33, 0.05)
    bola(m, c, V(0.47, 0.50, 0.47), K[0], H, g, K[1], 19, 13)
    h = np.asarray(hembus, float)
    for d in (-1, 1):                                                          # ujung ikat kepala tertinggal di belakang gerakan
        p = c + H @ V(0.05 * d, 0.12, -0.44)
        q = p + 0.34 * unit(h + V(0.18 * d, 0.05 + 0.16 * sin(9 * T + d), 0))
        w = q + 0.34 * unit(h + V(0.22 * d, -0.10 + 0.30 * sin(9 * T + d - 1.1), 0))
        m.rod(p, q, 0.058, *K2, 6)
        m.rod(q, w, 0.045, *K2, 6)
    putar(m, c + H @ V(0, -0.52, 0), [0.24, 0.38, 0.36, 0.22], [0, 0.05, 0.16, 0.20], *K2, H, garis=0, n=15)
    tg = []
    for d, q in ((-1, v[12:15]), (1, v[15:18])):
        a = hip + D_ @ V(0.37 * d, 0.90, 0)
        q = _anggota(m, a, np.array(q, float), V(0.55 * d, -0.75, -0.35), 0.56, 0.092, K, garis)
        m.ball(q, 0.115, *K, n=9, m=7)
        tg.append(q)
    if bayang:
        for d in (-1, 1):
            bola(m, c + H @ V(0.15 * d, 0.03, 0.43), V(0.085, 0.035, 0.04), MATA, H @ roll(0.25 * d), 0, 2, 9, 6)
    else:
        bola(m, c + H @ V(0, 0.04, 0.10), V(0.38, 0.13, 0.385), CAT, H, 0, PASIR_, 15, 9)
        for d in (-1, 1):
            bola(m, c + H @ V(0.15 * d, 0.04, 0.47), V(0.040, 0.060, 0.025), HITAM, H, 0, 0, 8, 6)
    a, D = tg[1], unit(v[18:21])
    if pedang_:
        m.rod(a - 0.25 * D, a + 0.05 * D, 0.045, CAT if not bayang else BAYANG, ARANG if not bayang else 0, 6)
        s = np.cross(D, V(0.25, 0.3, 1))
        s = unit(s if np.linalg.norm(s) > 0.05 else V(1, 0, 0))
        m.rod(a + 0.05 * D, a + 1.36 * D, 0.026, CAT if not bayang else BAYANG, PERAK if not bayang else 0, 5)
        segi(m, np.array([a + 0.05 * D - 0.055 * s, a + 1.30 * D - 0.055 * s, a + 1.48 * D + 0.03 * s, a + 0.05 * D + 0.055 * s]), BAYANG if bayang else CAT, 0 if bayang else PERAK, 0.018 if garis else 0)
    return a, D


# ------------------------------------------------------------ kerumunan: putaran gerak halus, dicetak sekali
def _jalur(kunci):
    t = np.array([k[0] for k in kunci], float)
    return PchipInterpolator(t, np.array([S[k[1]] if isinstance(k[1], str) else k[1] for k in kunci]))


N_FASE = 24


@lru_cache(None)
def _putaran(jenis):
    if jenis == "siaga":                                                       # mengendap, menimbang, mengancam
        return _jalur([(0, "siaga"), (.22, "siaga2"), (.45, "maju"), (.70, "siaga2"), (1.0, "siaga")])
    if jenis == "tebas":
        return _jalur([(0, "siaga"), (.22, "a_kanan"), (.32, "a_kanan"), (.42, "t_kanan"), (.52, "l_kanan"), (.62, "a_kiri"), (.70, "a_kiri"), (.80, "t_kiri"), (.88, "l_kiri"), (1.0, "siaga")])


def _lari(u, gaya="lari", panjang=0.62, angkat=0.52):
    """Satu putaran lari penuh u 0..1: kaki, pinggul, dan bahu ikut."""
    v = S[gaya].copy()
    a = 2 * pi * u
    for d, i in ((-1, 6), (1, 9)):
        w = a + (d > 0) * pi
        v[i:i + 3] = (0.16 * d, angkat * max(0.0, sin(w)) ** 1.2, panjang * cos(w) + 0.05)
    v[1] += 0.09 * abs(sin(a)) - 0.03
    v[5] += 0.28 * cos(a)
    v[4] += 0.05 * sin(a)
    return v


@lru_cache(None)
def _cetak(jenis, f, w, garis):
    u = f / N_FASE
    if jenis == "lari":
        v = _lari(u)
    elif jenis == "serbu":
        v = _lari(u, "maju")
    elif jenis == "udara":
        v = S["udara"].copy()
        v[[8, 11]] += (0.30 * sin(2 * pi * u), -0.30 * sin(2 * pi * u))
        v[13] += 0.12 * sin(2 * pi * u)
    else:
        v = _putaran(jenis)(u)
    return Cetakan(lambda m: badan(m, v, None if w is None else WARNA[w], garis, (0.05 * sin(2 * pi * u), -0.25, -1.0) if jenis not in ("lari", "serbu") else (0, 0.10, -1.0), 2 * pi * u / 9))


def _fase(T, f, j, p):
    """Terjemahan kode pose lama ke putaran gerak: 0-3 lari, 4 siaga, 5 melompat, 6 menebas."""
    acak = 0.37 * j + 0.11 * abs(float(p[0])) % 1
    if f < 4:
        return "serbu" if j % 3 else "lari", 1.75 * T + acak
    if f == 4:
        return "siaga", (0.52 + 0.07 * (j % 4)) * T + acak
    return ("udara", 1.6 * T + acak) if f == 5 else ("tebas", 0.80 * T + acak)


def ninja2(m, p, yaw, f, w=0, s=1.0):
    p = np.atleast_2d(np.asarray(p, float))
    N, T = len(p), m.uniforms["tm"]
    f, w, yaw, s = (np.broadcast_to(np.asarray(x), N) for x in (f, w, yaw, s))
    for j in range(N):
        jenis, u = _fase(T, int(f[j]), j + int(w[j]), p[j] - m.eye * 0)
        _cetak(jenis, int(N_FASE * u) % N_FASE, int(w[j]), True).taruh(m, p[j], float(yaw[j]), float(s[j]))


def bayangan(m, p, yaw, f, padat=0.0, s=1.0, tampak=None):
    """Prajurit bayangan. padat 0 = asap, 0,5..1 = membatu (1 = baru saja kena suara)."""
    p = np.atleast_2d(np.asarray(p, float))
    N, T = len(p), m.uniforms["tm"]
    f, padat, yaw, s = (np.broadcast_to(np.asarray(x, float), N) for x in (f, padat, yaw, s))
    ok = np.ones(N, bool) if tampak is None else np.asarray(tampak, bool)
    ok = ok & (np.linalg.norm(p + V(0, 1.6, 0) - m.eye, axis=1) > 1.9)
    for j in np.nonzero(ok)[0]:
        jenis, u = _fase(T, int(f[j]), int(j), V(0, 0, 0))
        k0 = len(m.v)
        _cetak(jenis, int(N_FASE * u) % N_FASE, None, bool(padat[j] >= 0.5)).taruh(m, p[j], float(yaw[j]), float(s[j]))
        _beri_padat(m, k0, padat[j])


def _beri_padat(m, k0, padat):
    for i in range(k0, len(m.v)):
        v = m.v[i]
        v[v[:, 9] == BAYANG, 10] = min(0.999, padat)


# ------------------------------------------------------------ satu petarung yang geraknya ditulis kunci demi kunci
class Pelaku:
    """jalur = [(detik, x, y, z, hadap, salto, guling)], sikap = [(detik, nama sikap)].
    Kaki melangkah sendiri sesuai kecepatan; ujung ikat kepala tertinggal."""

    def __init__(self, jalur, sikap, warna=None, s=1.0):
        t = np.array([k[0] for k in jalur], float)
        self.t0, self.t1 = t[0], t[-1]
        self.p = PchipInterpolator(t, np.array([list(k[1:]) + [0.0] * (7 - len(k)) for k in jalur], float))
        rapi = [sikap[0]]
        for k in sikap[1:]:
            if k[0] > rapi[-1][0] + 0.02:
                rapi.append(k)
        self.v = _jalur(rapi) if len(rapi) > 1 else (lambda T, a=S[rapi[0][1]]: a.copy())
        self.a0, self.a1 = rapi[0][0], rapi[-1][0]
        self.warna, self.s = warna, s
        q = self.p(np.linspace(self.t0, self.t1, 400))
        self._w = np.linspace(self.t0, self.t1, 400)
        self._jarak = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(q[:, [0, 2]], axis=0), axis=1))))

    def letak(self, T):
        return self.p(np.clip(T, self.t0, self.t1))

    def gambar(self, m, T, dasar, padat=0.0):
        q = self.letak(T)
        o = dasar + q[:3]
        if np.linalg.norm(o + V(0, 1.6, 0) - m.eye) < 1.9:
            return o, None, None
        v = np.array(self.v(np.clip(T, self.a0, self.a1)), float)
        A = rot(q[3])
        h = 1 / 60
        gerak = (self.letak(T + h) - self.letak(T - h))[:3] / (2 * h)
        lokal = A.T @ gerak
        laju = float(np.hypot(gerak[0], gerak[2]))
        v[1] += 0.030 * sin(5.2 * T + self.t0) * (q[1] < 0.1)                 # napas
        v[13] += 0.025 * sin(5.2 * T + self.t0 + 0.8)
        v[16] += 0.030 * sin(5.2 * T + self.t0 + 0.8)
        if q[1] < 0.12:
            w = float(np.clip((laju - 0.8) / 2.6, 0, 1))
            if w > 0:                                                          # melangkah ke arah gerak, bukan meluncur
                f = 2 * pi * np.interp(T, self._w, self._jarak) / 2.3
                arah = lokal[[0, 2]] / max(laju, 1e-6)
                for d, i in ((-1, 6), (1, 9)):
                    a = f + (d > 0) * pi
                    k = np.array([0.17 * d + 0.52 * cos(a) * arah[0], 0.40 * max(0.0, sin(a)), 0.52 * cos(a) * arah[1]])
                    v[i:i + 3] = lerp(v[i:i + 3], k, w)
                v[1] += 0.07 * abs(sin(f)) * w
                v[3] += 0.16 * w * float(np.clip(lokal[2] / 5, -1, 1))
        n0 = len(m.v)
        hembus = -lokal * 0.16 + V(0, -0.22, -0.75)
        a, D = badan(m, v, self.warna if self.warna is None else WARNA[self.warna], self.warna is not None or padat >= 0.5, hembus, T)
        Q = rot(q[3]) @ roll(q[5]) @ tilt(q[4])
        c = V(0, 1.35, 0)
        for i in range(n0, len(m.v)):
            z = m.v[i]
            z[:, :3] = self.s * ((z[:, :3] - c) @ Q.T + c) + o
            z[:, 3:6] = z[:, 3:6] @ Q.T
        if self.warna is None:
            _beri_padat(m, n0, padat)
        return o, o + self.s * (Q @ (a - c) + c), Q @ D


# ------------------------------------------------------------ duel: serangan dan balasan ditulis sebagai daftar kejadian
SERANGAN = ("kanan", "kiri", "atas", "tusuk", "sapu", "tendang", "putar")
JEJAK = dict(kanan=((1.7, 1.1, .3), (-1.7, -.5, 1.3)), kiri=((-1.7, 1.0, .3), (1.7, -.4, 1.3)), atas=((.1, 2.2, -.2), (0, -1.1, 1.9)), tusuk=None, sapu=((1.8, -.7, .2), (-1.8, -1.0, 1.2)), tendang=None, putar=((1.9, .3, .2), (-1.9, 0, .8)))


class Duel:
    """Dua petarung. pusat = [(detik, x, z, sudut derajat, jarak)]; kejadian = [(detik, siapa 0/1, serangan, balasan)].
    balasan: tembus, tangkis, hindar, lompat, condong, mundur, kena, pecah."""

    def __init__(self, pusat, kejadian, warna=(0, None), s=(1.0, 1.05), awal=None, akhir=()):
        self.kejadian, self.warna = kejadian, warna
        t = np.array([k[0] for k in pusat], float)
        P = PchipInterpolator(t, np.array([k[1:] for k in pusat], float))
        a, b = t[0], t[-1]
        maju = [[(a, 0.0, 0.0, 0.0, 0.0, 0.0)], [(a, 0.0, 0.0, 0.0, 0.0, 0.0)]]      # (detik, maju, y, puntir, salto, samping)
        sikap = [[(a, "siaga")], [(a, "siaga2")]]
        self.mati = [1e9, 1e9]
        pusing, salto = [[], []], [[], []]                                    # putaran penuh dihitung terpisah supaya tidak terpotong gerak lain
        if awal:
            for i in (0, 1):
                if awal[i]:
                    maju[i], sikap[i] = list(awal[i][0]), list(awal[i][1])
        for n, (q, i, jenis, balas) in enumerate(kejadian):
            j = 1 - i
            besok = kejadian[n + 1][0] if n + 1 < len(kejadian) else b + 1
            rapat = besok - q < 0.42
            x = "kanan" if jenis == "putar" else jenis
            u0 = maju[i][-1][3]
            sikap[i] += [(q - 0.17, "a_" + x), (q - 0.09, "a_" + x), (q + 0.02, "t_" + x), (q + 0.11, "l_" + x)] + ([] if rapat else [(q + 0.34, "siaga")])
            if jenis == "putar":
                pusing[i].append(q)
            pn = 0.0
            maju[i] += [(q - 0.17, -0.38, 0, u0, 0, 0), (q + 0.02, 0.62, 0.22 * (jenis in ("atas", "tendang")), u0 - pn, 0, 0), (q + 0.14, 0.45, 0, u0 - pn, 0, 0)] + ([] if rapat else [(q + 0.38, 0.0, 0, u0 - pn, 0, 0)])
            u1 = maju[j][-1][3]
            if balas == "tangkis":
                sikap[j] += [(q - 0.08, "tangkis"), (q + 0.10, "tangkis"), (q + 0.32, "siaga2")]
                maju[j] += [(q - 0.02, 0.05, 0, u1, 0, 0), (q + 0.12, -0.40, 0, u1, 0, 0), (q + 0.36, 0, 0, u1, 0, 0)]
            elif balas == "hindar":
                sikap[j] += [(q - 0.10, "hindar"), (q + 0.12, "hindar"), (q + 0.32, "siaga2")]
                maju[j] += [(q, 0.10, 0, u1, 0, -0.45), (q + 0.34, 0, 0, u1, 0, 0)]
            elif balas == "lompat":
                sikap[j] += [(q - 0.16, "jongkok"), (q + 0.02, "udara"), (q + 0.16, "udara"), (q + 0.34, "jongkok"), (q + 0.50, "siaga")]
                maju[j] += [(q - 0.15, 0, 0, u1, 0, 0), (q + 0.05, 0.05, 1.35, u1, 0, 0), (q + 0.32, 0.05, 0, u1, 0, 0)]
            elif balas == "condong":
                sikap[j] += [(q - 0.08, "condong"), (q + 0.10, "condong"), (q + 0.32, "siaga2")]
                maju[j] += [(q, -0.35, 0, u1, 0, 0), (q + 0.36, 0, 0, u1, 0, 0)]
            elif balas == "mundur":                                            # salto ke belakang
                sikap[j] += [(q - 0.12, "jongkok"), (q + 0.06, "gulung"), (q + 0.26, "gulung"), (q + 0.42, "jongkok"), (q + 0.60, "siaga")]
                maju[j] += [(q - 0.10, 0, 0, u1, 0, 0), (q + 0.14, -1.0, 1.35, u1, 0, 0), (q + 0.40, -1.9, 0, u1, 0, 0), (q + 0.75, -1.0, 0, u1, 0, 0)]
                salto[j].append(q)
            elif balas == "tembus":                                            # asap: terhuyung sebentar, lalu utuh lagi
                sikap[j] += [(q, "condong"), (q + 0.20, "siaga")]
                maju[j] += [(q + 0.05, -0.18, 0, u1, 0, 0.30 * (-1) ** n), (q + 0.30, 0, 0, u1, 0, 0)]
            elif balas == "kena":
                sikap[j] += [(q - 0.02, "siaga"), (q + 0.07, "kena"), (q + 0.60, "kena")]
                maju[j] += [(q, 0, 0, u1, 0, 0), (q + 0.22, -2.4, 1.3, u1, -0.9, 0), (q + 0.55, -4.6, 0.0, u1, -1.45, 0)]
            else:                                                              # pecah
                self.mati[j] = q
        sikap[0] += list(akhir)
        self.f = []
        for i in (0, 1):
            k = sorted(maju[i], key=lambda e: e[0])
            r = [k[0]]
            for e in k[1:]:
                if e[0] > r[-1][0] + 0.02:
                    r.append(e)
            if r[-1][0] < b:
                r.append((b, *r[-1][1:]))
            tt, mm = np.array([e[0] for e in r]), np.array([e[1:] for e in r], float)
            M = PchipInterpolator(tt, mm)
            w = np.linspace(a, b, max(12, int((b - a) * 40)))
            jalur = []
            for z in w:
                x, zz, sud, jar = P(z)
                sud = np.deg2rad(sud) + (pi if i else 0.0)
                d = V(sin(sud), 0, cos(sud))
                e = M(np.clip(z, tt[0], tt[-1]))
                h = V(x, 0, zz) + d * (jar / 2 - e[0]) + V(cos(sud), 0, -sin(sud)) * e[4]
                y = -2 * pi * sum(ease(q - 0.22, q + 0.12, z) for q in pusing[i])
                g = -2 * pi * sum(ease(q - 0.08, q + 0.31, z) for q in salto[i])
                jalur.append((z, h[0], max(0.0, e[1]), h[2], sud + pi + e[2] + y, e[3] + g, 0.0))
            self.f.append(Pelaku(jalur, sorted(sikap[i], key=lambda e: e[0]), warna[i], s[i]))

    def gambar(self, m, T, dasar, padat=0.0, sabet=None, asap_=True):
        """padat berlaku untuk petarung bayangan. Mengembalikan letak keduanya."""
        L = [None, None]
        for i in (0, 1):
            if T < self.mati[i]:
                L[i] = self.f[i].gambar(m, T, dasar, padat if self.warna[i] is None else 0.0)[0]
            else:
                L[i] = dasar + self.f[i].letak(self.mati[i])[:3]
        for n, (q, i, jenis, balas) in enumerate(self.kejadian):
            j = 1 - i
            if not q - 0.14 < T < q + 0.7:
                continue
            z = self.f[i].letak(q)
            A = rot(z[3] + (2 * pi if jenis == "putar" else 0))
            c = dasar + z[:3] + V(0, 1.75, 0)
            if sabet and JEJAK[jenis]:
                e0, e1 = JEJAK[jenis]
                sabet(m, A @ V(*e0), A @ V(*e1), c + A @ V(0, 0, 0.30), q - 0.09, q + 0.04, T, 4 if self.warna[i] is not None else 1, 0.42, 0.22)
            k = dasar + self.f[j].letak(q)[:3]
            t = T - q
            if balas == "tangkis" and t > 0:
                percik(m, 0.5 * (c + k + V(0, 2.1, 0)), t, 34, 9, 40 + n, 3, 0.5, 0.08, 6)
                if t < 0.2:
                    kilau(m, 0.5 * (c + k + V(0, 2.1, 0)), 0.9 * (1 - t / 0.2), m.eye, n)
            if balas == "tembus" and asap_ and 0 < t < 0.6:                    # tubuhnya terbelah asap lalu menyatu lagi
                u = t / 0.6
                for g in range(4):
                    asap(m, k + V(0, 1.1 + 0.42 * g, 0) + A @ V((-1) ** g * (0.25 + 0.9 * u), 0, 0.25), 0.36, 0.30 + 0.66 * u, 1, g + n)
        return L
