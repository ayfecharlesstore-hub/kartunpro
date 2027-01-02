"""Jam hitung mundur di atas layar, digambar bersama teks ucapan oleh mesin. Angkanya dari jam.sisa()."""
from functools import lru_cache

import cv2 as cv
import engine.renderer as ER
import numpy as np
from engine.export import _font
from jam import T_ENAM, mulai, sisa
from PIL import Image, ImageDraw

WARNA = ((255, 255, 255), (255, 214, 64), (255, 92, 70), (104, 240, 130))      # biasa, 20 detik, 10 detik, sampai
DETAK = [mulai(q) + .10 for q in ("forty seconds", "twenty seconds", "ten seconds", "made it")] + [T_ENAM]
TY = .125                                                                      # tengah jam, bagian dari tinggi layar


@lru_cache(64)
def _angka(c, warna):
    f = _font(200)
    l = Image.new("RGBA", (190 if c != "." else 96, 260))
    ImageDraw.Draw(l).text((l.width / 2, 130), c, font=f, fill=WARNA[warna], anchor="mm", stroke_width=20, stroke_fill="#130d1c")
    return np.array(l)


def jam_layar(t):
    s = sisa(t)
    k = 3 if t > DETAK[3] - .1 and t < T_ENAM else 2 if s <= 10.005 else 1 if s <= 20.005 else 0
    teks = f"{int(round(s * 100)) // 100:02d}.{int(round(s * 100)) % 100:02d}"
    lb = [(_angka(c, k), .74 if i >= 3 else 1.0) for i, c in enumerate(teks)]
    maju = [132, 132, 62, 98, 98]
    w = np.zeros((280, 640, 4))
    x = 60
    for (q, kecil), m in zip(lb, maju):
        if kecil != 1:
            q = cv.resize(q, None, fx=kecil, fy=kecil, interpolation=cv.INTER_AREA)
        h, l = q.shape[:2]
        y0 = 10 if kecil == 1 else 10 + int(260 * (1 - kecil) * .78)
        x0 = int(x + m / 2 - l / 2)
        r = w[y0:y0 + h, x0:x0 + l]
        a = q[:, :, 3:] / 255.
        r[..., :3] = r[..., :3] * (1 - a) + q[..., :3] * a
        r[..., 3:] = np.maximum(r[..., 3:], a * 255)
        x += m
    return w


_asli = getattr(ER, "_caption_asli", ER.caption)
ER._caption_asli = _asli


def caption(frame, t, words):
    _asli(frame, t, words)
    H, W = frame.shape[:2]
    d = min((t - q for q in DETAK if t >= q), default=9.)
    z = 1 + .34 * np.exp(-d / .16) * min(1, d / .05)
    if 0 < sisa(t) <= 10:                                                      # sepuluh detik terakhir: berdenyut tiap detik
        z += .07 * np.exp(-(1 - sisa(t) % 1.0) / .18)
    w = jam_layar(t)
    k = W / 720 * .60 * z
    w = cv.resize(w, None, fx=k, fy=k, interpolation=cv.INTER_AREA if k < 1 else cv.INTER_CUBIC)
    h, l = w.shape[:2]
    x, y = (W - l) // 2 + int(.005 * W), int(TY * H) - h // 2
    r = frame[y:y + h, x:x + l]
    a = np.clip(w[..., 3:] / 255., 0, 1)
    r[:] = np.clip(r * (1 - a) + w[..., 2::-1] * a, 0, 255)


ER.caption = caption
