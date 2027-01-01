# The Only Thing Zems Can't Beat

A mosquito wakes Zems up. Every swing misses it and lands on something bigger: a mountain, a flying warship, the moon. General Brask, hiding a whole fleet in the clouds, is sure the attack is meant for him. Zems never notices the fleet, and the mosquito wins. Original fantasy action comedy, fully fictional. The last frame flows into the first frame.

`scene.py` joins the shots from `adegan_dasar.py` (helpers), `adegan_cerita.py` (opening and dialogue), `adegan_laga.py` (first chase), `adegan_bulan.py` (second chase) and `adegan_akhir.py` (ending); `mesin_adegan.py` is the playback (motion blur, slow motion, loop), `jam.py` every timing taken from the recording, `halus.py` the motion smoothing. `tetap.py` is Zems (fixed cast), `brask.py` the general, `nyamuk.py` the mosquito, `armada.py` the fleet and its crew, `malam.py` the night, the hill and the moon, `potong.py` cuts any model in two and closes the cut, `genggaman.py` the one way every character grips an object, `vfx.py` draws effects translated from the shaders in `vfx/` (kai777123/godot-4-free-vfx, MIT, licence in `vfx/`). `pantau.py` only measures. The animation-engine code is not modified.

Sound: `campuran.flac` is the finished mix (recorded voices, song chosen by the channel owner, effects); `tools/render720.py` uses it as it is.
