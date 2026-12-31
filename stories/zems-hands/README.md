# Never Make Zems Take His Hands Out

Queen Vorna of the ice wants everyone to bow. Zems keeps his hands in his pockets through her whole army and an ice giant, then takes out one hand for the dragon. Afterwards the Ice Queen knits mittens. Original fantasy action comedy, fully fictional. The last frame flows into the first frame.

`scene.py` joins the shots from `adegan_cerita.py` (town and dialogue), `adegan_laga.py` (fight) and `adegan_naga.py` (dragon); `mesin_adegan.py` is the playback (motion blur, slow motion, loop), `jam.py` every timing taken from the recording, `halus.py` the motion smoothing. `tetap.py` is Zems (fixed cast), `vorna.py`, `pasukan_es.py`, `naga.py` and `warga.py` the others, `genggaman.py` the one way every character grips an object, `salju.py` the snow town and sky, `rekam.py` plays recorded body motion from `gerak.npz` (Quaternius Universal Animation Library, CC0), `vfx.py` draws effects translated from the shaders in `vfx/` (kai777123/godot-4-free-vfx, MIT, licence in `vfx/`). `pantau.py` only measures. The animation-engine code is not modified.

Sound: `campuran.flac` is the finished mix (recorded voices, song chosen by the channel owner, effects); `tools/render720.py` uses it as it is. The new effects in `suara/` were made with Stable Audio 3 small sfx base.
