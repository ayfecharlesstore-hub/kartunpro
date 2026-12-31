"""Gerak tubuh dari rekaman bebas pakai (Quaternius Universal Animation Library, CC0, lewat balatabi98-ops/anim-demo), dipasang ke tokoh cerita ini."""
from functools import lru_cache
from pathlib import Path

import numpy as np

_D = np.load(Path(__file__).with_name("gerak.npz"))
S_ = ("root", "pelvis", "spine_02", "neck_01", "Head", "upperarm_l", "upperarm_r", "lowerarm_l", "lowerarm_r", "hand_l", "hand_r", "thigh_l", "thigh_r", "calf_l", "calf_r", "foot_l", "foot_r", "ball_l", "ball_r", "index_01_r", "pinky_01_r")
K_BESAR = 1.46                                                                 # besar tubuh cerita dibanding tubuh pada rekaman
_u = lambda x: x / max(float(np.linalg.norm(x)), 1e-9)


@lru_cache(None)
def _klip(nama):
    d = _D[nama].astype(float)
    return d[:, :63].reshape(-1, 21, 3), d[:, 63:].reshape(-1, 3, 3)


def lama(nama):
    return (len(_klip(nama)[0]) - 1) / 30


def _orto(x, y):
    y = _u(y)
    z = _u(np.cross(x, y))
    return np.column_stack((np.cross(y, z), y, z))


def cuplik(nama, t):
    """Semua sendi pada detik t sebuah rekaman, relatif ke titik kakinya."""
    P, Q = _klip(nama)
    F = len(P)
    x = (t * 30) % (F - 1) if nama.endswith("_Loop") or nama == "Sword_Idle" else np.clip(t * 30, 0, F - 1.001)
    i = int(x)
    w = x - i
    p = P[i] * (1 - w) + P[i + 1] * w
    h = {n: p[k] - p[0] for k, n in enumerate(S_) if k}
    U, _, Vt = np.linalg.svd(Q[i] * (1 - w) + Q[i + 1] * w)
    h["kepala"] = U @ Vt
    h["B"] = _orto(h["thigh_r"] - h["thigh_l"], h["spine_02"] - h["pelvis"])
    h["D"] = _orto(h["upperarm_r"] - h["upperarm_l"], h["neck_01"] - h["pelvis"])
    h["bilah"] = _u(h["index_01_r"] - h["pinky_01_r"])
    if nama == "Sprint_Loop":                                                  # saat berlari senjata dibawa di samping badan, mengarah ke belakang
        h["bilah"] = _u(np.array([.02, -.34, -.94]) + .06 * np.array([0, np.sin(2 * np.pi * t / .67), 0]))
    h["akar"] = p[0]
    return h


def campur(a, b, w):
    h = {}
    for k in a:
        x = a[k] * (1 - w) + b[k] * w
        if x.ndim == 2:
            U, _, Vt = np.linalg.svd(x)
            x = U @ Vt
        h[k] = x
    h["bilah"] = _u(h["bilah"])
    return h


def _luwes(B, D, batas=.30):
    """Pinggang ikut menekuk bersama dada. Selisih putaran yang besar membuat baju dan sabuk saling menembus."""
    R = B.T @ D
    a = np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1))
    if a <= batas:
        return B
    k = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]) / (2 * np.sin(a))
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    b = a - batas
    return B @ (np.eye(3) + np.sin(b) * K + (1 - np.cos(b)) * K @ K)


def pose(h):
    """Sendi rekaman menjadi 21 angka sikap dan kerangka lengkapnya (dada, kepala, lutut, siku, telapak)."""
    K = K_BESAR
    v = np.zeros(21)
    v[0:3] = h["pelvis"] * K + np.array([0, .02, 0])
    B = _luwes(h["B"], h["D"])
    rig = dict(B=B, D=h["D"], H=h["kepala"], lutut={}, siku={}, telapak={})
    for d, s, i, j in ((-1, "_l", 6, 12), (1, "_r", 9, 15)):
        f = h["foot" + s] * K
        v[i:i + 3] = f
        v[i + 1] = max(0.0, f[1] - .10 * K)
        rig["lutut"][d] = _u(h["calf" + s] - .5 * (h["thigh" + s] + h["foot" + s]) + 1e-4 * h["B"][:, 2])
        z = _u(h["ball" + s] - h["foot" + s] + np.array([0, .085, 0]))
        x = _u(np.cross([0, 1, 0], z) + 1e-6)
        rig["telapak"][d] = np.column_stack((x, np.cross(z, x), z))
        v[j:j + 3] = v[0:3] + h["D"] @ np.array([.38 * d, .90, 0]) + (h["hand" + s] - h["upperarm" + s]) * (1.12 / .547) * .97
        rig["siku"][d] = _u(h["lowerarm" + s] - .5 * (h["upperarm" + s] + h["hand" + s]) + 1e-4 * np.array([0, -1, 0]))
    v[18:21] = h["bilah"]
    return v, rig


@lru_cache(4096)
def pose_klip(nama, t):
    v, r = pose(cuplik(nama, t))
    return v, r


class Rekaman:
    """babak = [(mulai, klip, detik awal, kecepatan, jangkar)]. jangkar = (detik, x, z, hadap): letak pada detik itu, sisanya dari rekaman;
    atau fungsi T -> (x, z, hadap) untuk jalur yang ditulis sendiri. s = besar tokoh (angka atau fungsi T)."""

    def __init__(self, babak, gaya, s=1.0, halus=.13, y=None):
        self.b, self.g, self.s, self.c, self.y = babak, gaya, s, halus, y

    def besar(self, T):
        return self.s(T) if callable(self.s) else self.s

    def _satu(self, i, T):
        a, n, t0, laju, j = self.b[i]
        h = cuplik(n, t0 + (T - a) * laju)
        if callable(j):
            x, z, yaw = j(T)
            return h, np.array([x, 0, z], float), yaw
        tj, x, z, yaw = j
        g = (h["akar"] - cuplik(n, t0 + (tj - a) * laju)["akar"]) * K_BESAR * self.besar(tj)
        c, q = np.cos(yaw), np.sin(yaw)
        return h, np.array([x + c * g[0] + q * g[2], g[1], z - q * g[0] + c * g[2]]), yaw

    def __call__(self, T):
        i = max(0, sum(T >= b[0] for b in self.b) - 1)
        h, o, y = self._satu(i, T)
        w = (T - self.b[i][0]) / self.c
        if i > 0 and w < 1:
            h0, o0, y0 = self._satu(i - 1, T)
            w = w * w * (3 - 2 * w)
            y0 = y + (y0 - y + np.pi) % (2 * np.pi) - np.pi
            h, o, y = campur(h0, h, w), o0 * (1 - w) + o * w, y0 * (1 - w) + y * w
        v, rig = pose(h)
        if self.y:
            o = o + np.array([0, self.y(T), 0])
        return o, y, v, rig

    def letak(self, T):
        o, y, *_ = self(T)
        return np.array([*o, y, 0, 0])

    def gambar(self, m, T, dasar, senjata=1.0, rasa=None, hembus=(0, -.1, -.5)):
        from pejuang import sosok
        o, y, v, rig = self(T)
        s = self.besar(T)
        o1, y1, v1, rig1 = self(T - .055)                                      # tangan, kepala, dan senjata menyusul badan
        v = v.copy()
        v[12:18] = .62 * v[12:18] + .38 * v1[12:18]
        d_ = .55 * v[18:21] + .45 * v1[18:21]
        v[18:21] = d_ / max(1e-6, float(np.linalg.norm(d_)))
        rig = dict(rig, H=rig1["H"])
        lj = (self(T - .04)[0] - self(T - .14)[0]) / .10                       # kain tertinggal di belakang gerakan
        c_, q_ = np.cos(y), np.sin(y)
        lj = np.array([c_ * lj[0] - q_ * lj[2], lj[1], q_ * lj[0] + c_ * lj[2]])
        hembus = tuple(np.asarray(hembus, float) - .11 * np.clip(lj, -9, 9) + np.array([.10 * np.sin(2.1 * T), .04 * np.sin(3.1 * T), .10 * np.sin(1.6 * T)]))
        if np.linalg.norm(dasar + o + np.array([0, 1.3 * s, 0]) - m.eye) < 1.9 * s:   # tidak menabrak lensa
            return None
        return sosok(m, T, self.g, dasar + o, y, v, self.besar(T), 0, 0, senjata, dict(rasa or {}, _rig=rig), hembus)

    def tangan(self, T, kanan=True, ujung=0.0):
        """Letak tangan (atau ujung senjata) di dunia cerita relatif dasar."""
        o, y, v, rig = self(T)
        a = v[15:18] if kanan else v[12:15]
        c, q = np.cos(y), np.sin(y)
        Q = np.array([[c, 0, q], [0, 1, 0], [-q, 0, c]])
        k = np.array([0, 1.35, 0])
        return o + self.besar(T) * (Q @ (a + ujung * v[18:21] - k) + k), Q @ v[18:21]


def pose_susul(klip, t, lambat=.06):
    """Pose rekaman dengan gerak lanjutan: pinggul dulu, lalu dada, tangan, dan kepala. Badan tidak berhenti serentak."""
    v, rig = pose(cuplik(klip, t))
    v1, rig1 = pose(cuplik(klip, t - lambat))
    v = v.copy()
    v[12:18] = .60 * v[12:18] + .40 * v1[12:18]
    d_ = .55 * v[18:21] + .45 * v1[18:21]
    v[18:21] = d_ / max(1e-6, float(np.linalg.norm(d_)))
    return v, dict(rig, H=rig1["H"])


def main(m, T, gaya, o, yaw, klip, t, s=1.0, senjata=1.0, rasa=None):
    """Satu tokoh yang memutar satu rekaman di tempat."""
    from pejuang import sosok
    v, rig = pose_susul(klip, t)
    return sosok(m, T, gaya, o, yaw, v, s, 0, 0, senjata, dict(rasa or {}, _rig=rig))


__all__ = ["Rekaman", "main", "cuplik", "pose", "pose_susul", "pose_klip", "lama", "campur"]
