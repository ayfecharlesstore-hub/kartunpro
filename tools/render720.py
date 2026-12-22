"""Render 720x1280 dengan mesin animation-engine asli (tanpa mengubah kodenya).
  gambar FOLDER DETIK...          gambar diam + grid.jpg
  potong FOLDER NOMOR JUMLAH      satu potongan video tanpa suara
  gabung FOLDER JUMLAH            sambung potongan dan tambahkan suara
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


def penggambar():
    from engine.renderer import Renderer
    r = Renderer(scene, 540, words)      # kanvas dalam 810x1440, lalu diperkecil ke 720x1280
    r.w, r.h = W, H
    gambar = r.draw

    def draw(f, **a):                    # teks adegan sebelumnya tidak terbawa melewati potongan gambar
        nama = scene.shot(f).name
        mulai = 0.0 if nama.startswith("hari") else scene.shot(f).start
        r.words = [w for w in words if w["s"] >= scene.audio_start and w["e"] > mulai + 0.02]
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
    mix(scene, folder / "voice.mp3", scene.frames(), out / "mix.wav")
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(daftar), "-i", str(out / "mix.wav"), "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", str(out / "video-720p.mp4")], check=True)
elif mode == "suara":
    mix(scene, folder / "voice.mp3", scene.frames(), out / "mix.wav")
