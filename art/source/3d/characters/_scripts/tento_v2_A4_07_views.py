# tento_v2_A4_07_views.py - tiras, laminas y videos de walk/run (T-021.A4 fase 2). Blender 5.3. Yumiko Abad (animador).
#   exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A4_07_views.py", encoding="utf-8").read())
#   walk_strip(); run_strip(); compare_sheet(); run_hem_closeup(); clip_video("walk"); clip_video("run"); cleanup_tmp()
# Salidas: PREV/T-021.A4_<clip>_<vista>.png y .mp4 (PREV = art/source/3d/_previews/tento_v2). Los temporales van a PREV/_tmp y se borran con cleanup_tmp().
import bpy, math, os, shutil
import numpy as np
from mathutils import Vector

exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A4_05_measure.py", encoding="utf-8").read())
exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A4_06_run.py", encoding="utf-8").read())

VIEWS["sideL"] = ((3.4, 0, 0.9), (0, 0, 0.65), 50)
VIEWS["hemclose"] = ((1.0, 1.2, 0.6), (0, 0, 0.4), 50)
TMP = PREV + "/_tmp"


def _setup():
    os.makedirs(TMP, exist_ok=True)
    ensure_world_light(); ground_plane()
    bpy.context.scene.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else bpy.context.scene.render.engine


def tile(act, f, view, size, label=None, mark=False):
    arm = arm_obj(); arm.animation_data.action = bpy.data.actions[act]
    bpy.context.scene.frame_set(f)
    pth = TMP + "/t_%s_%s_%d.png" % (act, view, f)
    _shoot(view, pth, size)
    im = load_img(pth)
    draw_text(im, label or ("f%d" % f), 4, 4, scale=3)
    if mark:
        draw_text(im, "FOOTSTEP", 4, size - 22, scale=2, color=(1, 1, 1), bg=(0.75, 0.1, 0.1))
    return im


def _rows(act, frames_rows, views, size, marks):
    out = []
    for v in views:
        for fr in frames_rows:
            out.append(np.concatenate([tile(act, f, v, size, mark=(f in marks)) for f in fr], axis=1))
    return out


def walk_strip(size=210):
    _setup()
    rows = []
    for v in ("game", "back34"):
        for fr in (range(0, 9), range(9, 18)):
            rows.append(np.concatenate([tile("walk", f, v, size, mark=(f in (0, 9))) for f in fr], axis=1))
    dst = PREV + "/T-021.A4_walk_strip.png"
    save_img(np.concatenate(rows, axis=0), dst)
    arm_obj().animation_data.action = None; clear_pose()
    return dst


def run_strip(size=200):
    _setup()
    rows = []
    for v in ("game", "back34", "sideL"):
        rows.append(np.concatenate([tile("run", f, v, size, mark=(f in (0, 5))) for f in range(10)], axis=1))
    dst = PREV + "/T-021.A4_run_strip.png"
    save_img(np.concatenate(rows, axis=0), dst)
    arm_obj().animation_data.action = None; clear_pose()
    return dst


def compare_sheet(size=260):
    """walk (arriba) y run (abajo), en `down` y en `passing`, a camara de juego de espaldas, 3/4 trasero y de perfil."""
    _setup()
    spec = (("walk", (1, 5), "WALK"), ("run", (1, 4), "RUN"))
    rows = []
    for act, frames, tag in spec:
        row = []
        for v in ("game", "back34", "sideL"):
            for f, nm in zip(frames, ("down", "passing")):
                im = tile(act, f, v, size)      # la fuente del rotulador solo tiene digitos y "f": la fila (walk/run) y la columna (down/passing) se explican en el informe
                row.append(im)
        rows.append(np.concatenate(row, axis=1))
    dst = PREV + "/T-021.A4_walk_vs_run.png"
    save_img(np.concatenate(rows, axis=0), dst)
    arm_obj().animation_data.action = None; clear_pose()
    return dst


def run_hem_closeup(size=420):
    _setup()
    a = tile("run", 1, "hemclose", size, label="run f1 (down)")
    b = tile("walk", 1, "hemclose", size, label="walk f1")
    dst = PREV + "/T-021.A4_run_hem_closeup.png"
    save_img(np.concatenate([a, b], axis=1), dst)
    arm_obj().animation_data.action = None; clear_pose()
    return dst


def _marks(travel, N):
    import bmesh
    me = bpy.data.meshes.new("A4marks_m"); o = bpy.data.objects.new("A4marks", me)
    bpy.context.scene.collection.objects.link(o)
    bm = bmesh.new()
    k = int(8.0 / travel) + 1
    for i in range(-k, k + 1):
        y0 = i * travel
        v = [bm.verts.new((x, y, 0.003)) for x, y in ((-4, y0 - 0.05), (4, y0 - 0.05), (4, y0 + 0.05), (-4, y0 + 0.05))]
        bm.faces.new(v)
    bm.to_mesh(me); bm.free()
    mat = bpy.data.materials.new("A4marks_mat"); mat.use_nodes = True
    bs = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bs.inputs["Base Color"].default_value = (0.35, 0.28, 0.2, 1)
    me.materials.append(mat)
    o.location = (0, 0, 0); o.keyframe_insert("location", index=1, frame=0)
    o.location = (0, travel, 0); o.keyframe_insert("location", index=1, frame=N)
    for fc in fcurves_of(o.animation_data.action):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
        fc.modifiers.new("CYCLES")
    return o


def _lzw(data, mcs=8):
    clear, eoi = 1 << mcs, (1 << mcs) + 1
    out = bytearray(); bitbuf = 0; bitcnt = 0
    table = {}; nxt = eoi + 1; width = mcs + 1
    def put(c, w):
        nonlocal bitbuf, bitcnt
        bitbuf |= c << bitcnt; bitcnt += w
        while bitcnt >= 8:
            out.append(bitbuf & 255); bitbuf >>= 8; bitcnt -= 8
    put(clear, width)
    prefix = data[0]
    for px in data[1:]:
        key = (prefix << 8) | px
        c = table.get(key)
        if c is not None:
            prefix = c
            continue
        put(prefix, width)
        if nxt < 4096:
            table[key] = nxt; nxt += 1
            if nxt > (1 << width):
                width += 1
        else:
            put(clear, width); table.clear(); nxt = eoi + 1; width = mcs + 1
        prefix = px
    put(prefix, width); put(eoi, width)
    if bitcnt:
        out.append(bitbuf & 255)
    return bytes(out)


def write_gif(frames, path, delay_cs=3):
    """GIF animado sin PIL: frames = lista de arrays float RGBA (arriba primero) en el espacio de load_img (lineal -> sRGB). Paleta fija 6x7x6."""
    h, w = frames[0].shape[:2]
    # paleta global de 256 colores por k-means sobre una muestra de todos los frames (load_img ya da valores de pantalla, sin conversion)
    rng = np.random.default_rng(1)
    sample = np.concatenate([np.clip(f[..., :3], 0, 1).reshape(-1, 3)[rng.integers(0, h * w, 1500)] for f in frames])
    cen = sample[rng.choice(len(sample), 256, replace=False)].copy()
    for _ in range(8):
        d = ((sample[:, None, :] - cen[None, :, :]) ** 2).sum(-1)
        lab = d.argmin(1)
        for k in range(256):
            m = lab == k
            if m.any():
                cen[k] = sample[m].mean(0)
    pal = bytes(np.clip(np.rint(cen * 255), 0, 255).astype(np.uint8).ravel().tolist())
    gif = bytearray(b"GIF89a" + w.to_bytes(2, "little") + h.to_bytes(2, "little") + bytes((0xF7, 0, 0)) + pal)
    gif += b"\x21\xFF\x0BNETSCAPE2.0\x03\x01\x00\x00\x00"
    for fr in frames:
        px = np.clip(fr[..., :3], 0, 1).reshape(-1, 3)
        q = np.empty(len(px), np.uint8)
        for i in range(0, len(px), 8192):
            q[i:i + 8192] = ((px[i:i + 8192, None, :] - cen[None, :, :]) ** 2).sum(-1).argmin(1)
        q = q.reshape(h, w)
        gif += b"\x21\xF9\x04\x04" + int(delay_cs).to_bytes(2, "little") + b"\x00\x00"
        gif += b"\x2C\x00\x00\x00\x00" + w.to_bytes(2, "little") + h.to_bytes(2, "little") + b"\x00"
        gif += b"\x08"
        data = _lzw(q.ravel().tolist())
        for i in range(0, len(data), 255):
            blk = data[i:i + 255]
            gif += bytes((len(blk),)) + blk
        gif += b"\x00"
    gif += b"\x3B"
    with open(path, "wb") as fh:
        fh.write(gif)
    return len(gif)


def clip_gif(clip, cycles=None, size=300, lens=100):
    """GIF a camara de juego (10 m, 45 grados, de espaldas) con franjas en el suelo que se mueven a la velocidad del clip.
    Esta build de Blender no tiene FFMPEG (sin MP4) y no hay herramientas externas: el GIF lo escribe `write_gif`."""
    _setup()
    pk = "run_params" if clip == "run" else "walk_params"
    p = bpy.context.scene[pk]; N = int(p["N"]); S = p["S"]
    cycles = cycles or (4 if clip == "run" else 2)
    for o in [o for o in bpy.data.objects if o.name.startswith("A4marks")]:
        bpy.data.objects.remove(o, do_unlink=True)
    arm = arm_obj(); arm.animation_data.action = bpy.data.actions[clip]
    mk = _marks(2 * S, N)
    sc = bpy.context.scene
    cam = ensure_cam(); aim(cam, tuple(GAME_LOC), tuple(GAME_TGT), lens=lens); setup_render(size, size, 10)
    sc.camera = cam
    frames = []
    for f in range(N * cycles):
        sc.frame_set(f)
        pth = TMP + "/clip_%03d.png" % f
        render_to(pth, cam); frames.append(load_img(pth))
    dst = PREV + "/T-021.A4_%s_game.gif" % clip
    nbytes = write_gif(frames, dst, delay_cs=3)
    me = mk.data; mat = me.materials[0]
    bpy.data.objects.remove(mk, do_unlink=True); bpy.data.meshes.remove(me); bpy.data.materials.remove(mat)
    arm.animation_data.action = None; clear_pose()
    return dst, nbytes, len(frames)


def cleanup_tmp():
    n = len(os.listdir(TMP)) if os.path.isdir(TMP) else 0
    shutil.rmtree(TMP, ignore_errors=True)
    return n
