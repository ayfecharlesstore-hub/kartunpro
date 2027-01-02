"""Ledakan, cincin cahaya, percikan, debu, dan kabut dari kai777123/godot-4-free-vfx (lisensi MIT, lihat vfx/). Pewarnanya diterjemahkan saat video dibuat."""
import re, textwrap, inspect
from functools import lru_cache
from pathlib import Path
import numpy as np, moderngl as gl
import engine.renderer as ER
R = Path(__file__).with_name('vfx')
V = lambda *a: np.array(a, float)
lin = lambda c: tuple(float(x) for x in c[:3]) + ((c[3] if len(c) > 3 else 1.0),)   # mesin memakai warna layar langsung


def _isi(f):
    return re.sub(r'#include\s+"res://([^"]+)"', lambda m: _isi(R / m[1].split('/')[-1]), f.read_text())


def _badan(s, nama):
    a = s.find(f'void {nama}()')
    if a < 0:
        return s, ''
    i = s.index('{', a); d = 0
    for j in range(i, len(s)):
        d += (s[j] == '{') - (s[j] == '}')
        if d == 0:
            break
    return s[:a] + s[j + 1:], s[i:j + 1]


@lru_cache(None)
def terjemah(nama):
    """Pewarna Godot menjadi sepasang pewarna GLSL 330."""
    s = _isi(R / f'{nama}.gdshader')
    s = re.sub(r'//[^\n]*', '', s)
    s = re.sub(r'#if CURRENT_RENDERER.*?#endif', '', s, flags=re.S)
    mode = re.search(r'render_mode([^;]+);', s)[1]
    s = re.sub(r'shader_type[^;]+;|render_mode[^;]+;', '', s)
    warna = re.findall(r'uniform\s+vec4\s+(\w+)\s*:\s*source_color', s)
    s = re.sub(r'(uniform\s+\w+\s+\w+(\[\d+\])?)\s*:\s*[^=;]+', r'\1 ', s)
    bawaan = {w: lin(eval(x)) for w, x in re.findall(r'uniform\s+vec4\s+(\w+)\s*=\s*vec4(\([^)]*\))', s) if w in warna and ',' in x}
    s, vtx = _badan(s, 'vertex'); s, frg = _badan(s, 'fragment')
    umum = '#version 330\n#define TAU 6.28318530718\n#define PI 3.14159265359\nuniform mat4 VIEW_MATRIX,PROJECTION_MATRIX,INV_VIEW_MATRIX,MODEL_MATRIX;uniform vec2 VIEWPORT_SIZE;\n#define MODELVIEW_MATRIX (VIEW_MATRIX*MODEL_MATRIX)\n'
    lewati = 'skip_vertex_transform' in mode
    vs = umum + 'in vec3 a_v,a_n;in vec2 a_uv,a_uv2;in vec4 a_t,a_c;out vec3 g_v,g_n;out vec2 g_uv,g_uv2;out vec4 g_c;\nvec3 VERTEX,NORMAL;vec2 UV,UV2;vec4 TANGENT,COLOR;\n' + re.sub(r'\bvarying\b', 'out', s) + '\nvoid isi()' + (vtx or '{}') + '''
void main(){VERTEX=a_v;NORMAL=a_n;UV=a_uv;UV2=a_uv2;TANGENT=a_t;COLOR=a_c;isi();
vec3 p=VERTEX,n=NORMAL;''' + ('' if lewati else 'p=(MODELVIEW_MATRIX*vec4(p,1.)).xyz;n=mat3(MODELVIEW_MATRIX)*n;') + 'g_v=p;g_n=n;g_uv=UV;g_uv2=UV2;g_c=COLOR;gl_Position=PROJECTION_MATRIX*vec4(p,1.);}'
    nyata = 'unshaded' not in mode
    fs = umum + 'in vec3 g_v,g_n;in vec2 g_uv,g_uv2;in vec4 g_c;out vec4 keluar;uniform vec3 surya;uniform float daya;\n#define FRONT_FACING gl_FrontFacing\nvec3 VERTEX,NORMAL,VIEW,ALBEDO=vec3(0.),EMISSION=vec3(0.);vec2 UV,UV2;vec4 COLOR;float ALPHA=1.,ROUGHNESS=1.,SPECULAR=.5,METALLIC=0.;\n' + re.sub(r'\bvarying\b', 'in', s) + '\nvoid isi()' + frg + '''
void main(){VERTEX=g_v;NORMAL=g_n;VIEW=normalize(-g_v);UV=g_uv;UV2=g_uv2;COLOR=g_c;isi();''' + (
        'vec3 n=normalize(NORMAL),h=normalize(surya+VIEW);keluar=vec4((ALBEDO*(.38+.85*max(dot(n,surya),0.))+vec3(SPECULAR*.55*pow(max(dot(n,h),0.),mix(90.,8.,ROUGHNESS)))+EMISSION)*daya,length(g_v));}' if nyata else 'keluar=vec4(ALBEDO*daya,ALPHA);}')
    camp = 'padat' if nyata or 'depth_draw_opaque' in mode else 'tambah' if 'blend_add' in mode else 'premul' if 'premul' in mode else 'campur'
    return vs, fs, camp, bawaan, warna


# ------------------------------------------------ bentuk (susunan sama dengan pembuat jala milik repo)
def _larik(v, n, uv, uv2, t=None, c=None):
    k = len(v)
    f = lambda x, w: np.broadcast_to(np.array(x, 'f4') if x is not None else np.zeros(w, 'f4'), (k, w))
    return np.hstack([f(v, 3), f(n, 3), f(uv, 2), f(uv2, 2), f(t, 4), f(c, 4)]).astype('f4')


SUDUT = np.array([(0, 0), (1, 0), (1, 1), (0, 0), (1, 1), (0, 1)], float)


@lru_cache(None)
def kotak(n, gaya='pyro'):
    """n lembar kosong. pyro: VERTEX.x = nomor, UV 0..1. edge: UV x 0..1, y -1..1, UV2.x = nomor."""
    i = np.repeat(np.arange(n), 6); u = np.tile(SUDUT, (n, 1))
    if gaya == 'edge':
        return _larik(np.zeros((6 * n, 3)), (0, 0, 1), np.c_[u[:, 0], u[:, 1] * 2 - 1], np.c_[i, 0 * i])
    return _larik(np.c_[i, 0 * i, 0 * i], (0, 1, 0), u, np.c_[i, 0 * i])


@lru_cache(None)
def pita(n, m=10):
    """n pita api, masing masing m ruas ke atas."""
    out = []
    for i in range(n):
        for j in range(m):
            u = SUDUT.copy(); u[:, 1] = (j + u[:, 1]) / m
            out.append(_larik(np.tile((i, 0, 0), (6, 1)), (0, 1, 0), u, (i, 0)))
    return np.vstack(out)


@lru_cache(None)
def suar():
    u = SUDUT
    return _larik(np.c_[u * 2 - 1, 0 * u[:, 0]], (0, 0, 1), u, (0, 0))


@lru_cache(None)
def tanah():
    u = SUDUT
    return _larik(np.c_[u[:, 0] * 2 - 1, 0 * u[:, 0], u[:, 1] * 2 - 1], (0, 1, 0), u, (0, 0))


@lru_cache(None)
def dinding(n=48):
    out = []
    for k in range(n):
        for a, b in ((k, 0), (k + 1, 0), (k + 1, 1), (k, 0), (k + 1, 1), (k, 1)):
            w = 2 * np.pi * a / n
            out.append((np.cos(w), b - .5, np.sin(w)))
    return _larik(np.array(out), (0, 1, 0), (0, 0), (0, 0))


def _muka(out, P, N, uvs, i, var, pts):
    pts = np.array(pts, float); fn = np.cross(pts[2] - pts[0], pts[1] - pts[0]); fn = fn / max(np.linalg.norm(fn), 1e-9)
    for j in ((0, 1, 2) if len(pts) == 3 else (0, 1, 2, 0, 2, 3)):
        out.append([*P, *N, pts[j][0], pts[j][1], pts[j][2], i, *fn, 1, *uvs, var, 1])


def prisma(titik, normal, uvs, benih, sisi=5):
    """Kristal runcing (surface_prisms)."""
    r = np.random.default_rng(benih); out = []
    for i, (p, n, u) in enumerate(zip(titik, normal, uvs)):
        s, var = r.random() * 2 * np.pi, r.random(); lean = .12 + .14 * var
        a = [s + 2 * np.pi * k / sisi for k in range(sisi)]
        b = [(np.cos(x), 0, np.sin(x)) for x in a]; m = [(np.cos(x) * .74, .58, np.sin(x) * .74) for x in a]; tip = (np.cos(s) * lean, 1, np.sin(s) * lean)
        for k in range(sisi):
            q = (k + 1) % sisi
            _muka(out, p, n, u, i, var, [b[k], b[q], m[q], m[k]]); _muka(out, p, n, u, i, var, [m[k], m[q], tip])
    return np.array(out, 'f4')


def pecahan(titik, normal, uvs, benih):
    """Bongkah es tak beraturan (surface_chunks)."""
    r = np.random.default_rng(benih); out = []
    B = np.array([(-.5, -.5, -.5), (.5, -.5, -.5), (.5, .5, -.5), (-.5, .5, -.5), (-.5, -.5, .5), (.5, -.5, .5), (.5, .5, .5), (-.5, .5, .5)])
    F = (1, 2, 3, 0, 7, 6, 5, 4, 4, 5, 1, 0, 2, 6, 7, 3, 3, 7, 4, 0, 5, 6, 2, 1)
    for i, (p, n, u) in enumerate(zip(titik, normal, uvs)):
        c = B + r.normal(0, .14, (8, 3)); var = r.random()
        for f in range(6):
            _muka(out, p, n, u, i, var, [c[k] for k in F[4 * f:4 * f + 4]])
    return np.array(out, 'f4')


def kerucut(n, sudut, r_, benih):
    """Contoh arah acak dalam kerucut ke atas (GlaciluxSamples.in_cone)."""
    r = np.random.default_rng(benih); c = 1 - r.random(n) * (1 - np.cos(np.deg2rad(sudut / 2))); s = np.sqrt(1 - c * c); a = r.random(n) * 2 * np.pi
    d = np.c_[s * np.cos(a), c, s * np.sin(a)]
    return d * r_, d, np.c_[r.random(n), r.random(n)]


# ------------------------------------------------ pasang ke mesin
class Lapis:
    def __init__(self, ctx):
        self.ctx, self.p, self.buf = ctx, {}, ctx.buffer(reserve=8_000_000, dynamic=True)

    def program(self, nama):
        if nama not in self.p:
            vs, fs, camp, baw, warna = terjemah(nama)
            q = self.ctx.program(vertex_shader=vs, fragment_shader=fs)
            at = [('a_v', 3), ('a_n', 3), ('a_uv', 2), ('a_uv2', 2), ('a_t', 4), ('a_c', 4)]
            fmt = ' '.join(f'{w}f' if a in q else f'{4 * w}x' for a, w in at)
            va = self.ctx.vertex_array(q, [(self.buf, fmt, *[a for a, _ in at if a in q])])
            awal = {k: q[k].value for k in q if isinstance(q[k], gl.Uniform)}
            self.p[nama] = (q, va, camp, {**awal, **baw}, set(warna))
        return self.p[nama]

    def gambar(self, daftar, img, eye, basis, vp, ukuran, surya):
        ctx = self.ctx
        A = np.eye(4); A[:3, :3] = basis.T; A[:3, 3] = -basis.T @ eye
        P = np.asarray(vp, float) @ np.linalg.inv(A)
        tetap = dict(VIEW_MATRIX=A, INV_VIEW_MATRIX=np.linalg.inv(A), PROJECTION_MATRIX=P, VIEWPORT_SIZE=ukuran, surya=basis.T @ surya)
        ctx.enable(gl.DEPTH_TEST); ctx.disable(gl.CULL_FACE)
        urut = {'padat': 0, 'campur': 1, 'premul': 2, 'tambah': 3}
        for nama, jala, u in sorted(daftar, key=lambda d: urut[terjemah(d[0])[2]]):
            q, va, camp, awal, warna = self.program(nama)
            u = {**awal, 'daya': 1.0, **{k: lin(x) if k in warna else x for k, x in u.items()}, **tetap}
            u.setdefault('MODEL_MATRIX', np.eye(4))
            if np.ndim(u['MODEL_MATRIX']) < 2 or not np.any(u['MODEL_MATRIX']):
                u['MODEL_MATRIX'] = np.eye(4)
            for k, x in u.items():
                if k in q and np.ndim(x) == 2 and np.shape(x) != (4, 4):
                    continue
                if k in q:
                    if np.ndim(x) == 2 and np.shape(x) == (4, 4):
                        q[k].write(np.asarray(x, 'f4').T.tobytes())
                    else:
                        q[k].value = tuple(np.asarray(x).ravel().tolist()) if np.ndim(x) else x
            d = jala.tobytes()
            if len(d) > self.buf.size:
                self.buf.orphan(len(d))
            self.buf.write(d)
            if camp == 'padat':
                ctx.disable(gl.BLEND); img.depth_mask = True; img.color_mask = (True,) * 4
            else:
                ctx.enable(gl.BLEND); img.depth_mask = False; img.color_mask = (True, True, True, False)
                ctx.blend_func = dict(tambah=(gl.ONE, gl.ONE), premul=(gl.ONE, gl.ONE_MINUS_SRC_ALPHA), campur=(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA))[camp]
            va.render(vertices=len(jala))
        img.depth_mask = True; img.color_mask = (True,) * 4; ctx.disable(gl.BLEND)


def pasang(efek):
    """efek(t, eye) mengembalikan [(nama pewarna, jala, seragam)]. Dipanggil tepat sebelum pengolah akhir mesin."""
    src = textwrap.dedent(inspect.getsource(ER.Renderer._exposure))
    tanda = "    ctx.disable(gl.DEPTH_TEST)\n    self.final.use()"
    assert tanda in src
    src = src.replace(tanda, "    self._luar(t, eye, basis, vp)\n" + tanda)
    b_ = 'self.cast.render(vertices=i.size)'
    assert b_ in src
    src = src.replace(b_, "self.cast.render(vertices=i.size if getattr(m, 'batas_bayang', None) is None else m.batas_bayang)")      # tokoh yang kehilangan bayangannya
    ns = {}
    exec(src, ER.__dict__, ns)

    def _luar(self, t, eye, basis, vp):
        if not hasattr(self, 'lapis'):
            self.lapis = Lapis(self.ctx)
        d = efek(t, eye)
        if d:
            self.img.use()
            self.lapis.gambar(d, self.img, eye, basis, vp, (self.img.width, self.img.height), np.asarray(self.light, float))
    ER.Renderer._exposure = ns['_exposure']
    ER.Renderer._luar = _luar


# ------------------------------------------------ efek siap pakai (nilai bawaan mengikuti EdgefluxHit3D, PyroluxExplosion3D)
API_ = dict(core_color=(1, .93, .62, 1), glow_color=(1, .42, .05, 1), tail_color=(.75, .10, .02, 1), spark_color=(1, .70, .22, 1), outline_color=(.18, .05, .02, 1), core_energy=2.2, glow_energy=1.5)
ES_ = dict(core_color=(.88, .97, 1, 1), glow_color=(.2, .62, 1, 1), tail_color=(.06, .18, .75, 1), spark_color=(.5, .85, 1, 1), outline_color=(.02, .05, .18, 1), core_energy=2.2, glow_energy=1.5)
BAJA_ = dict(core_color=(.94, .97, 1, 1), glow_color=(.55, .72, .95, 1), tail_color=(.18, .26, .5, 1), spark_color=(.85, .92, 1, 1), outline_color=(.05, .07, .14, 1), core_energy=2.0, glow_energy=1.2)


def rupa_warna(glow, tail=None, core=(1, 1, .92), **k):
    t = tuple(.35 * x for x in glow) if tail is None else tail
    return dict(core_color=(*core, 1), glow_color=(*glow, 1), tail_color=(*t, 1), spark_color=(*(min(1, .4 + .7 * x) for x in glow), 1), outline_color=(*(.15 * x for x in glow), 1), core_energy=2.2, glow_energy=1.5, **k)


HIJAU_ = rupa_warna((.25, .95, .35))
EMAS_ = rupa_warna((1, .74, .16), (.7, .30, .04))
MAWAR_ = rupa_warna((1, .34, .62), (.55, .08, .35))
UNGU_ = rupa_warna((.62, .30, 1), (.20, .06, .55))
KILAT_ = rupa_warna((.45, .75, 1), (.20, .25, .9))
BARA_ = dict(col_smoke=(.22, .20, .19, .85), emission=1.5)


def _e(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def amplop(t, naik, lama, sisa):
    return 0.0 if t <= 0 or t >= lama else min(1, t / naik) * (1 - _e(lama - sisa, lama, t))


def letak(c, s=1.0, N=None):
    """Matriks letak; N = arah sumbu y."""
    M = np.eye(4)
    if N is not None:
        y = np.asarray(N, float) / np.linalg.norm(N)
        x = np.cross(y, V(0, 0, 1)); x = x / np.linalg.norm(x) if np.linalg.norm(x) > 1e-3 else V(1, 0, 0)
        M[:3, :3] = np.column_stack((x, y, np.cross(x, y)))
    M[:3, :3] *= s
    M[:3, 3] = c
    return M


def pukulan(c, t, s, w, lantai=None, n=26, arah=(0, 1, 0), benih=0, lebar=2.6, kilat=1.0, laju=1.0):
    """Bintang, cahaya, cincin, percikan. kilat < 1 mengecilkan cahaya supaya wajah tetap tampak."""
    d, u, S, M = [], t / .35, suar(), letak(c)
    f = amplop(u, .04, .55, .45)
    if f > 0:
        d.append(("edgeflux_flare", S, dict(w, MODEL_MATRIX=M, shape=1, rays=6.0, size=s * (.45 + .5 * min(1, 3 * u)) * (.6 + .4 * kilat), ray_length=max(0.0, 1 - .6 * u), rotation=1.3 * benih, seed=7.0 * benih, intensity=1.6 * f * kilat)))
        d.append(("edgeflux_flare", S, dict(w, MODEL_MATRIX=M, shape=3, size=1.5 * s * (.6 + .4 * kilat), intensity=1.2 * f * kilat, rotation=.25)))
    f = amplop(u, .02, 1.0, .85)
    if f > 0:
        d.append(("edgeflux_flare", S, dict(w, MODEL_MATRIX=M, shape=0, size=s * (.6 + .4 * u) * (.6 + .4 * kilat), core_size=.13, intensity=.5 * f * kilat)))
    k = 1 - (1 - min(1, max(0, u / 1.2))) ** 3
    f = amplop(u, .03, 1.2, .9)
    if f > 0:
        d.append(("edgeflux_flare", S, dict(w, MODEL_MATRIX=M, shape=2, size=1.4 * s * (.25 + k), ring_radius=.72, ring_width=.08 * (1 - .6 * k), intensity=f)))
    f = amplop(u - .1, .03, 1.1, .8)
    if f > 0:
        d.append(("edgeflux_flare", S, dict(w, MODEL_MATRIX=M, shape=2, size=1.4 * s * (.3 + .9 * k), ring_radius=.75, ring_width=.035, intensity=.8 * f)))
    if 0 < t < .95:
        d.append(("edgeflux_streaks", kotak(n, "edge"), dict(w, mode=0, origin=c, origin_b=c, emit_dir=arah, spread=lebar, speed_min=3 * s ** .7 * laju, speed_max=9 * s ** .7 * laju, life_min=.25, life_max=.80, gravity=9.0, drag=2.5, age=t, streak=.045, width=.030 * s ** .5, seed=3.0 * benih, use_floor=lantai is not None, floor_y=float(lantai or 0) + .03)))
    return d


def ledakan_(c, t, r, T, api=True, benih=0, asap_=True, cahaya=.35, tint=(1.9, 1.6, 1.3, 1)):
    """Ledakan di tanah: debu melebar, bola api, cincin panas."""
    if not 0 < t < 2.2:
        return []
    b = dict(BARA_, em_origin=c, age=t, time=T, seed=11 + benih, pixel_angle=.0012, ground_y=float(c[1]))
    d = []
    if asap_:
        d.append(("pyrolux_puff", kotak(28), dict(b, mode=1, kind=3, shape=3, shape_size=(r * .4, .1, r * .2), spawn_offset=(0, r * .15, 0), spread_mode=3, spread=.35, velocity=(0, r * 5, 0), speed_var=.4, drag=3.0, buoyancy=r * .15, turbulence=r * .05, lifetime=1.7, lifetime_var=.3, spawn_window=.05, delay=.03, size_start=r * .35, size_end=r * 1.1, size_curve=.45, smoke_opacity=.55, fade_in=.05, fade_out=.6, erosion=.6, glow_under=0.0, tint=tint)))
    if api:
        d.append(("pyrolux_puff", kotak(26), dict(b, seed=5 + benih, mode=1, kind=2, shape=5, shape_size=(r * .3, 0, 0), spawn_offset=(0, r * .25, 0), spread_mode=1, spread=.85, velocity=(0, r * 4, 0), speed_var=.45, drag=4.0, buoyancy=r * .9, turbulence=r * .12, lifetime=.9, lifetime_var=.35, spawn_window=.06, size_start=r * .30, size_end=r * .62, size_curve=.35, size_var=.35, heat=1.35, heat_var=.3, cool_rate=1.5, smoke_opacity=.45, flame_opacity=.65, fade_in=.02, fade_out=.45, erosion=.5, noise_scale=1.3, noise_speed=.6, glow_under=.8, spin=.8)))
        d.append(("pyrolux_ring", kotak(1), dict(b, kind=0, facing=0, radius=r * 4.0, expand=3.5, duration=.55, thickness=r * .16, intensity=.8, height_offset=.08)))
        d.append(("pyrolux_ring", kotak(1), dict(b, em_origin=c + V(0, .8 * r, 0), kind=2, facing=1, radius=r * 1.6, duration=.22, intensity=cahaya)))
    return d


def debu_(c, t, r, T, benih=0, tint=(1.9, 1.6, 1.4, 1), n=20):
    if not 0 < t < 1.3:
        return []
    return [("pyrolux_puff", kotak(n), dict(BARA_, em_origin=c, age=t, time=T, seed=1 + benih, pixel_angle=.0012, ground_y=float(c[1]), mode=1, kind=3, shape=3, shape_size=(r * .4, .1, r * .2), spawn_offset=(0, r * .12, 0), spread_mode=3, spread=.3, velocity=(0, r * 3.6, 0), speed_var=.4, drag=3.0, buoyancy=r * .15, lifetime=1.0, spawn_window=.05, size_start=r * .25, size_end=r * .75, size_curve=.45, smoke_opacity=.5, fade_in=.05, fade_out=.6, erosion=.6, glow_under=0.0, tint=tint))]


def dinding_kejut(c, t, w, r=5.0, h=1.2, lama=.5, benih=2.0):
    if not 0 < t < lama:
        return []
    u = t / lama
    return [("edgeflux_wall", dinding(), dict(w, MODEL_MATRIX=letak(c), radius=.4 + r * (1 - (1 - u) ** 3), height=h * (1 - u), intensity=1 - u, seed=benih, scroll=2 * t))]


def tanah_retak(c, t, w, R=2.6, lama=2.6, benih=3.0, count=9.0):
    if not 0 < t < lama:
        return []
    return [("edgeflux_ground", tanah(), dict(w, MODEL_MATRIX=letak(c + V(0, .06, 0), R), ring_radius=min(1.0, .15 + 2.4 * t), ring_strength=max(0.0, 1 - 2.4 * t), crack_glow=max(0.0, 1.4 - 1.1 * t), crack_width=.03, crack_count=count, fade=1 - _e(.7 * lama, lama, t), seed=benih, intensity=1.0, dent=.5))]


def cincin_suar(c, t, s, w, lama=.5, tebal=.06, N=None):
    """Satu cincin cahaya yang mengembang menghadap kamera, atau tegak lurus N."""
    if not 0 < t < lama:
        return []
    u = t / lama
    M = letak(c)
    if N is not None:
        A = letak(c, 1.0, N)
        M[:3, :3] = A[:3, [0, 2, 1]]
    return [("edgeflux_flare", suar(), dict(w, MODEL_MATRIX=M, billboard=N is None, shape=2, size=s * (.2 + 1.1 * (1 - (1 - u) ** 2)), ring_radius=.75, ring_width=tebal, intensity=(1 - u) ** 1.3))]


def suar_diam(c, s, w, kuat=.6, bentuk=0, putar=0.0):
    return [("edgeflux_flare", suar(), dict(w, MODEL_MATRIX=letak(c), shape=bentuk, size=s, core_size=.10, intensity=kuat, rotation=putar))]


def tersedot(c, T, r, w, n=40, laju=1.0, arah=(0, 1, 0), benih=0, kuat=1.0):
    """Butir cahaya berpusar masuk ke satu titik."""
    return [("edgeflux_streaks", kotak(n, "edge"), dict(w, mode=1, origin=c, emit_dir=arah, spread=3.1, time=T, rate=laju, radius=r, swirl=2.4, streak=.10, width=.05, level=1.0, seed=float(benih), intensity=kuat))]


def garis_laju(a, b, t, w, r=1.0, n=26, lama=.3, benih=0):
    if not 0 < t < lama * 1.6:
        return []
    return [("edgeflux_streaks", kotak(n, "edge"), dict(w, mode=2, origin=a, origin_b=b, age=t, duration=lama, delay_spread=.3 * lama, radius=r, streak=.35, width=.05, seed=float(benih)))]
