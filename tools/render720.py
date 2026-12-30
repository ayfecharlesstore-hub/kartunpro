"""Render 720x1280 dengan mesin animation-engine asli (tanpa mengubah kodenya).
  gambar FOLDER DETIK...          gambar diam + grid.jpg
  potong FOLDER NOMOR JUMLAH      satu potongan video tanpa suara
  gabung FOLDER JUMLAH            sambung potongan dan tambahkan suara
  suara FOLDER [VIDEO]            suara utuh saja (out/mix.wav); dengan VIDEO: ganti suaranya tanpa menggambar ulang
Jalankan dari folder mesin."""
import json, runpy, subprocess, sys, time
from pathlib import Path

sys.path.insert(0, ".")
from engine.audio import ffmpeg, mix  # noqa: E402

W, H = 720, 1280
mode, folder, arg = sys.argv[1], Path(sys.argv[2]), sys.argv[3:]
scene = runpy.run_path(str(folder / "scene.py"))["scene"]
words = json.loads((folder / "words.json").read_text(encoding="utf-8"))
out = folder / "out"
out.mkdir(exist_ok=True)
HALUS = (folder / "tayang.json").exists() and json.loads((folder / "tayang.json").read_text())["fps"] or 30      # gambar per detik video jadi; ceritanya tetap ditulis 30
if mode == "potong":
    scene.fps = HALUS


def narasi():
    """Narasi; bila cerita punya suara.json, rekaman tambahan dipasang di detiknya sebelum masuk ke pencampur mesin."""
    berkas = folder / "suara.json"
    if not berkas.exists():
        return folder / "voice.mp3"
    import numpy as np
    from scipy.io.wavfile import write
    sr = 48000

    def baca(p):
        return np.frombuffer(subprocess.check_output([ffmpeg(), "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"]), "<f4").astype(float)

    v = baca(folder / "voice.mp3")
    a = np.zeros(max(len(v), round(scene.length * sr)))
    a[:len(v)] = v
    n = sr // 10
    k = np.sqrt((v[:len(v) // n * n].reshape(-1, n) ** 2).mean(1))
    acuan = np.median(k[k > k.max() * 0.15])                    # kerasnya narasi; berkas suara/ disamakan ke 0.1
    for t, nama, db, pas, panjang in json.loads(berkas.read_text(encoding="utf-8"))["suara"]:
        x = baca(folder / "suara" / f"{nama}.flac")
        mulai = max(0.0, pas - 0.45) if pas > 0.6 else 0.0      # berkas panjang dipotong sebelum puncaknya
        x = x[round(mulai * sr):][:round((panjang + pas - mulai) * sr)].copy()
        m, h = min(len(x) // 4, round((0.25 if mulai else 0.004) * sr)), min(len(x) // 3, round(0.5 * sr))
        x[:m] *= np.linspace(0, 1, m)
        x[-h:] *= np.linspace(1, 0, h) ** 2
        i = round((t - pas + mulai) * sr)
        x = x[max(0, -i):][:len(a) - max(0, i)]
        a[max(0, i):max(0, i) + len(x)] += x * acuan / 0.1 * 10 ** (db / 20)
    # musik cerita: 18 dB di bawah narasi saat narator bicara, 9 dB di bawahnya saat ia diam
    from scipy.ndimage import gaussian_filter1d, maximum_filter1d
    from scipy.signal import butter, sosfilt
    bicara, lirih = np.zeros(len(a) // n + 1), np.zeros(len(a) // n + 1)
    for w in words:
        i, j = int(w["s"] * 10), int(w["e"] * 10) + 1
        bicara[i:j] = 1
        lirih[i:j] = np.clip(20 * np.log10(acuan / max(1e-5, k[i:j].max(initial=0))), 0, 10)      # kata yang dibisikkan
    bicara = gaussian_filter1d(maximum_filter1d(bicara, 7), 2.0)
    lirih = gaussian_filter1d(maximum_filter1d(lirih, 5), 1.5)
    turun = np.interp(np.arange(len(a)) / n, np.arange(len(bicara)) + 0.5, -9.0 - 9.0 * bicara - lirih)
    for t, nama, db, selesai, *pudar in json.loads(berkas.read_text(encoding="utf-8")).get("musik", ()):
        x = baca(folder / "musik" / f"{nama}.mp3")
        i = round(t * sr)
        x = x[:min(len(a), round(selesai * sr)) - i].copy()
        s = sosfilt(butter(4, 300, fs=sr, btype="high", output="sos"), x)
        q = np.sqrt((s[:len(s) // n * n].reshape(-1, n) ** 2).mean(1))
        h = min(len(x) // 3, round((pudar[0] if pudar else 0.8) * sr))
        x[-h:] *= np.linspace(1, 0, h) ** 2
        a[i:i + len(x)] += x * acuan / np.sqrt((q[q > q.max() * 0.1] ** 2).mean()) * 10 ** ((db + turun[i:i + len(x)]) / 20)
    write(out / "narasi.wav", sr, a.astype("<f4"))
    return out / "narasi.wav"


def suara_akhir():
    """out/mix.wav: campuran jadi milik cerita (campuran.flac) bila ada, selain itu pencampur mesin seperti biasa."""
    if (folder / "campuran.flac").exists():
        subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(folder / "campuran.flac"), "-t", f"{len(scene.frames()) / scene.fps:.6f}", "-c:a", "pcm_s24le", str(out / "mix.wav")], check=True)
    else:
        mix(scene, narasi(), scene.frames(), out / "mix.wav")


def penggambar():
    from engine.renderer import Renderer
    r = Renderer(scene, 540, words)      # kanvas dalam 810x1440, lalu diperkecil ke 720x1280
    r.w, r.h = W, H
    gambar = r.draw
    cuplikan = []                        # cuplikan bagian sebelumnya: gambar jadi yang menggantikan detik-detik awal
    if (folder / "cuplikan.mp4").exists():
        b = subprocess.run([ffmpeg(), "-v", "error", "-i", str(folder / "cuplikan.mp4"), "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-"], check=True, capture_output=True).stdout
        cuplikan = [b[i:i + W * H * 3] for i in range(0, len(b), W * H * 3)]

    def draw(f, **a):
        k = f * 30 // scene.fps              # cuplikan selalu 30 gambar per detik
        if k < len(cuplikan):
            import numpy as np
            return np.frombuffer(cuplikan[k], "u1").reshape(H, W, 3).copy()
        return adegan(f, **a)

    def adegan(f, **a):                  # teks adegan sebelumnya tidak terbawa melewati potongan gambar
        mulai = scene.shot(f).start
        r.words = [w for w in words if w["s"] >= scene.audio_start and w["e"] > mulai + 0.15]
        return gambar(f, **a)

    r.draw = draw
    return r


if mode == "gambar":
    import cv2 as cv
    from engine.review import grid, save
    r, items = penggambar(), []
    for t in map(float, arg):
        f = min(round(t * scene.fps), scene.frames()[-1])
        im = r.draw(f, still=True)
        save(out / f"frame-{f:05}.png", im)
        items.append((f"{t:g}s", cv.resize(im, (360, 640), interpolation=cv.INTER_AREA)))
    grid(items, out / "grid.jpg", 6)
elif mode == "potong":
    i, n = map(int, arg)
    total = len(scene.frames())
    frames = range(total * i // n, total * (i + 1) // n)
    r, t0 = penggambar(), time.monotonic()
    cmd = [ffmpeg(), "-loglevel", "error", "-y", "-f", "rawvideo", "-pixel_format", "bgr24", "-s", f"{W}x{H}", "-r", str(scene.fps), "-i", "-",
           "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-vf", "scale=out_color_matrix=bt709,format=yuv420p",
           "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(out / f"potong-{i:02}.mp4")]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as p:
        for k, f in enumerate(frames):
            p.stdin.write(r.draw(f).tobytes())
            if k % 15 == 0:
                print(f"{k}/{len(frames)} | {time.monotonic() - t0:.0f} dtk", flush=True)
        p.stdin.close()
        if p.wait():
            raise SystemExit("encode gagal")
elif mode == "gabung":
    n = int(arg[0])
    daftar = out / "daftar.txt"
    daftar.write_text("".join(f"file 'potong-{i:02}.mp4'\n" for i in range(n)))
    suara_akhir()
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(daftar), "-i", str(out / "mix.wav"), "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", str(out / "video-720p.mp4")], check=True)
elif mode == "suara":
    suara_akhir()
    if arg:                              # pasang ke video yang sudah jadi, gambarnya disalin utuh
        subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", arg[0], "-i", str(out / "mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", str(out / "video-720p.mp4")], check=True)
