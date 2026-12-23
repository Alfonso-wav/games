# T-145.4 Fase 1 - capturas del bloque de Orox (proceso propio, no guarda el .blend).
# blender.exe -b art/source/3d/characters/orox_block.blend --python orox_block_preview.py -- --mode lineup|game|eyes|mass|walk [--samples N]
import bpy, math, sys, os
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(k, d): return argv[argv.index(k) + 1] if k in argv else d
MODE = arg("--mode", "lineup")
SAMPLES = int(arg("--samples", "48"))
PREV = r"./art/source/3d/_previews/"
scn = bpy.context.scene
arm = bpy.data.objects["Orox_rig"]
for o in scn.objects:
    if o.name.endswith("_viz"): o.hide_render = True; o.hide_viewport = True

def lin(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c] + [1]
def pmat(name, hexcol, rough):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = lin(hexcol); b.inputs["Roughness"].default_value = rough; b.inputs["Specular IOR Level"].default_value = 0.2
    return m
def plane(name, loc, sx, sy, m):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc); p = bpy.context.active_object; p.name = name
    p.scale = (sx, sy, 1); p.data.materials.append(m); return p
def area(name, loc, target, energy, col, size):
    l = bpy.data.lights.new(name, "AREA"); l.energy = energy; l.color = col; l.size = size
    o = bpy.data.objects.new(name, l); scn.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
def camera(loc, target, ortho=None, lens=None):
    cd = bpy.data.cameras.new("cam")
    if ortho: cd.type = "ORTHO"; cd.ortho_scale = ortho
    else: cd.lens = lens
    cd.clip_start = 0.05; cd.clip_end = 200
    co = bpy.data.objects.new("cam", cd); scn.collection.objects.link(co); co.location = loc
    co.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); scn.camera = co; return co
def world(col, st=1.0):
    w = bpy.data.worlds.new("w"); w.use_nodes = True; scn.world = w
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = col; bg.inputs["Strength"].default_value = st; w.color = col[:3]
def setup_cycles(samples, denoise=True):
    scn.render.engine = "CYCLES"; scn.cycles.samples = samples; scn.cycles.use_denoising = denoise; scn.cycles.device = "CPU"
    try: scn.view_settings.view_transform = "AgX"
    except TypeError: pass
def render_np(res, samples=None, tmp="_tmp_render.png"):
    scn.render.resolution_x, scn.render.resolution_y = res; scn.render.resolution_percentage = 100
    p = os.path.join(os.environ.get("TEMP", "."), tmp); scn.render.filepath = p; scn.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(p); a = np.array(im.pixels[:], dtype=np.float32).reshape(res[1], res[0], 4); bpy.data.images.remove(im); return a
def save_png(a, path):
    h, w = a.shape[:2]; im = bpy.data.images.new("o", w, h); a = a.copy(); a[..., 3] = 1; im.pixels = a.flatten()
    im.filepath_raw = path; im.file_format = "PNG"; im.save(); bpy.data.images.remove(im); print("OK", path, w, h)
def down(a, k):
    h, w = a.shape[:2]; h2, w2 = h // k * k, w // k * k
    return a[:h2, :w2].reshape(h2 // k, k, w2 // k, k, 4).mean(axis=(1, 3))
def black_override():
    m = bpy.data.materials.new("sil"); m.use_nodes = True; nn = m.node_tree.nodes; nn.clear()
    e = nn.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (0, 0, 0, 1); o = nn.new("ShaderNodeOutputMaterial"); m.node_tree.links.new(e.outputs[0], o.inputs[0])
    return m
def srgb(a): return np.where(a <= 0.0031308, a * 12.92, 1.055 * np.power(np.clip(a, 1e-9, None), 1 / 2.4) - 0.055)
def Lstar(rgb_lin):
    y = 0.2126 * rgb_lin[..., 0] + 0.7152 * rgb_lin[..., 1] + 0.0722 * rgb_lin[..., 2]
    return np.where(y > 0.008856, 116 * np.cbrt(y) - 16, 903.3 * y)

def lights_lineup():
    area("key_side", (-7, -4, 4.2), (0, 0, 0.7), 2600, (1.0, 0.72, 0.45), 4)
    area("rim_cool", (6, 4.2, 3.0), (0, 0, 0.7), 1200, (0.45, 0.75, 1.0), 3)
    area("fill", (0, -9, 1.5), (0, 0, 0.7), 120, (1.0, 0.85, 0.7), 8)

def sil_view(rz, off=0.0, extra=None, res=(1024, 1024), scale=1.8, el=8):
    """Silueta negra sobre blanco de un solo personaje girado rz; devuelve array 200 px de alto equivalentes (bajado x4)."""
    arm.rotation_euler[2] = rz
    ch = 0.72
    camera((0, -10 * math.cos(math.radians(el)), ch + 10 * math.sin(math.radians(el))), (0, 0, ch), ortho=scale)
    a = render_np(res, tmp="_sil.png")
    return a

# ===================================================================== LINEUP: frente, perfil, 3/4 trasero + tira de siluetas (esfera y capsula)
if MODE == "lineup":
    setup_cycles(SAMPLES); world((0.01, 0.01, 0.012, 1))
    plane("floor", (0, 0, 0), 60, 60, pmat("ms_tile_base", "#B8AE9C", 0.88)); lights_lineup()
    cols = []
    for rz in (0, -90, 200):
        arm.rotation_euler[2] = math.radians(rz)
        cam = camera((0, -10 * math.cos(math.radians(25)), 0.72 + 10 * math.sin(math.radians(25))), (0, 0, 0.72), ortho=1.9)
        cols.append(render_np((640, 800), tmp="_c.png"))
        bpy.data.objects.remove(cam)
    color_row = np.concatenate(cols, axis=1)
    # siluetas
    for o in list(scn.objects):
        if o.type in ("LIGHT",) or o.name == "floor": o.hide_render = True
    scn.view_layers[0].material_override = black_override()
    world((1, 1, 1, 1), 1.0); scn.view_settings.view_transform = "Standard"; scn.cycles.samples = 16; scn.cycles.use_denoising = False
    tiles = []
    for rz in (0, -90, 180):
        arm.rotation_euler[2] = math.radians(rz)
        cam = camera((0, -10, 0.72), (0, 0, 0.72), ortho=1.8); tiles.append(down(render_np((1024, 1024), tmp="_s.png"), 4)); bpy.data.objects.remove(cam)
    # esfera + capsula a la misma escala
    arm.hide_render = True
    for o in OBJS if False else [o for o in scn.objects if o.type == "MESH"]: o.hide_render = True
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.28, location=(-0.40, 0, 1.12), segments=32, ring_count=16); s1 = bpy.context.active_object
    bpy.ops.mesh.primitive_cylinder_add(radius=0.25, depth=0.9, location=(0.45, 0, 0.7), vertices=32); s2 = bpy.context.active_object
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.25, location=(0.45, 0, 1.15)); s3 = bpy.context.active_object
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.25, location=(0.45, 0, 0.25)); s4 = bpy.context.active_object
    for o in (s1, s2, s3, s4): o.hide_render = False
    cam = camera((0, -10, 0.72), (0, 0, 0.72), ortho=1.8); tiles.append(down(render_np((1024, 1024), tmp="_s.png"), 4))
    sil_row = np.concatenate(tiles, axis=1)          # 4 x 256 px, 200 px de alto para Orox
    W = color_row.shape[1]; strip = np.ones((sil_row.shape[0] + 20, W, 4), dtype=np.float32)
    x0 = (W - sil_row.shape[1]) // 2; strip[10:10 + sil_row.shape[0], x0:x0 + sil_row.shape[1]] = sil_row
    # origen abajo: la tira va primero (queda debajo)
    save_png(np.concatenate([strip, color_row], axis=0), PREV + "T-145.4_orox_block_lineupC.png")

# ===================================================================== JUEGO: camara sobre el hombro derecho, de espaldas
elif MODE == "game":
    setup_cycles(SAMPLES); world((0.004, 0.004, 0.005, 1))
    tile = pmat("ms_tile_base", "#B8AE9C", 0.88); pit = pmat("ms_pit", "#1B1B1E", 0.9)
    for i in range(-3, 4):
        for j in range(-4, 3):
            m = tile if (abs(i) + abs(j)) % 3 != 1 or (i, j) == (0, 0) else pit
            plane(f"t{i}_{j}", (i * 2.0, j * 2.0, 0 if m is tile else -0.05), 1.96, 1.96, m)
    area("key_warm", (-3.2, 2.5, 2.4), (0, 0, 0.5), 420, (1.0, 0.72, 0.45), 2.5)
    area("contraluz_T1", (1.8, -3.6, 2.3), (0, 0, 0.6), 650, (0.55, 0.75, 1.0), 1.5)
    arm.rotation_euler[2] = 0
    pivot = Vector((0, 0, 1.0)); el = math.radians(25); D = 3.2
    pos = pivot + Vector((-0.55, D * math.cos(el), D * math.sin(el)))      # detras y sobre el hombro derecho (-X)
    cam = camera(pos, Vector((0, -1.2, 0.35)), lens=50 / 2 * 0 + 0.0 or 28)
    cam.data.sensor_fit = "VERTICAL"; cam.data.angle = math.radians(50)
    res = (1280, 720); a = render_np(res, tmp="_g.png")
    # mascara de Orox (negro sobre blanco) para medir DL*
    for o in list(scn.objects):
        if o.name.startswith("t") and o.type == "MESH" or o.type == "LIGHT": pass
    save_png(a, PREV + "T-145.4_orox_block_juego_espaldas.png")
    msk_mats = black_override(); scn.view_layers[0].material_override = msk_mats
    world((1, 1, 1, 1), 1.0); scn.view_settings.view_transform = "Standard"; scn.cycles.samples = 8; scn.cycles.use_denoising = False
    for o in scn.objects:
        if o.type == "MESH" and o.name.startswith("t") and "_" in o.name: o.hide_render = True
    for o in scn.objects:
        if o.type == "LIGHT": o.hide_render = True
    m = render_np(res, tmp="_gm.png")[..., 0] < 0.5          # True = Orox
    L = Lstar(a[..., :3]); ring = np.zeros_like(m)
    from itertools import product
    ys, xs = np.where(m)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    near = np.zeros_like(m); near[max(0, y0 - 25):y1 + 25, max(0, x0 - 40):x1 + 40] = True
    bg = near & ~m
    print("ALTO_PX", y1 - y0 + 1, "frac_pantalla", round((y1 - y0 + 1) / res[1], 3), "ANCHO_PX", x1 - x0 + 1)
    print("L_ORX_media", round(float(L[m].mean()), 1), "L_ORX_p95", round(float(np.percentile(L[m], 95)), 1), "L_FONDO_cercano_mediana", round(float(np.median(L[bg])), 1),
          "dL*", round(float(np.median(L[bg]) - L[m].mean()), 1))

# ===================================================================== OJOS: primer plano a 1,1 m
elif MODE == "eyes":
    setup_cycles(SAMPLES); world((0.004, 0.004, 0.005, 1))
    for mn in ("ms_orox_eye_L", "ms_orox_eye_R"):   # solo para la captura: AgX blanquea el azul a 2,0 (ver F0); el glb conserva 2,0
        next(n for n in bpy.data.materials[mn].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = 1.3
    plane("floor", (0, 0, 0), 30, 30, pmat("ms_tile_base", "#B8AE9C", 0.88))
    area("key_warm", (-1.6, -1.4, 1.9), (0, -0.2, 1.15), 120, (1.0, 0.72, 0.45), 1.2)
    area("contraluz", (1.2, 1.0, 1.9), (0, -0.1, 1.1), 260, (0.55, 0.75, 1.0), 1.0)
    arm.rotation_euler[2] = math.radians(-18)
    cam = camera((0.30, -1.1, 1.28), (0, -0.28, 1.13), lens=60)
    a = render_np((1100, 760), tmp="_e.png")
    save_png(a, PREV + "T-145.4_orox_block_ojos.png")
    # ojo izquierdo vs derecho: emision pico en pixeles
    for nm in ("Orox_eye_L", "Orox_eye_R"):
        o = bpy.data.objects[nm]; print(nm, "mats", [m.name for m in o.data.materials], "bone", [g.name for g in o.vertex_groups], "shapekeys", [k.name for k in o.data.shape_keys.key_blocks])

# ===================================================================== MASA NEGRA: C v1 (lineup F0) contra C v2 (este bloque), siluetas ortograficas
elif MODE == "mass":
    src = r"./art/source/3d/characters/orox_lineup_f0.blend"
    with bpy.data.libraries.load(src) as (a, b): b.objects = list(a.objects)
    root = next(o for o in b.objects if o and o.name == "Orox_C_back")
    def kids(r): return [r] + [c for ch in r.children for c in kids(ch)]
    v1 = kids(root)
    for o in v1: scn.collection.objects.link(o)
    root.rotation_euler = (0, 0, 0); root.location = (0, 0, 0)
    setup_cycles(8, False); world((1, 1, 1, 1)); scn.view_settings.view_transform = "Standard"
    scn.view_layers[0].material_override = black_override()
    v2 = [arm] + list(arm.children)
    def show(objs):
        for o in scn.objects: o.hide_render = True
        for o in objs: o.hide_render = False
    PXM = 400; res = (720, 720)
    for name, az in (("espaldas", 180), ("perfil", 90), ("frente", 0)):
        row = []
        for tag, objs, rz in (("C v1", v1, root), ("C v2", v2, arm)):
            show(objs)
            for o in (root, arm): o.rotation_euler[2] = 0
            camloc = (10 * math.sin(math.radians(az)), -10 * math.cos(math.radians(az)), 0.72)
            cam = camera(camloc, (0, 0, 0.72), ortho=1.8); a = render_np(res, tmp="_m.png"); bpy.data.objects.remove(cam)
            m = a[..., 0] < 0.5; ys, xs = np.where(m)
            area_m2 = m.sum() / PXM ** 2; bw = (xs.max() - xs.min() + 1) / PXM; bh = (ys.max() - ys.min() + 1) / PXM
            row.append(f"{tag}: area {area_m2:.3f} m2, caja {bw:.2f}x{bh:.2f} m, relleno {m.sum() / ((xs.max() - xs.min() + 1) * (ys.max() - ys.min() + 1)):.2f}")
        print("MASA", name, " | ".join(row))

# ===================================================================== WALK: pico de zancada y apoyo (comprobacion interna)
elif MODE == "walk":
    setup_cycles(SAMPLES); world((0.01, 0.01, 0.012, 1))
    plane("floor", (0, 0, 0), 30, 30, pmat("ms_tile_base", "#B8AE9C", 0.88)); lights_lineup()
    arm.animation_data.action = bpy.data.actions["walk_test"]
    strips = []
    for f in (5, 15):
        scn.frame_set(f); arm.rotation_euler[2] = math.radians(-90)
        cam = camera((0, -10 * math.cos(math.radians(10)), 0.72 + 10 * math.sin(math.radians(10))), (0, 0, 0.72), ortho=1.7)
        strips.append(render_np((560, 640), tmp="_w.png")); bpy.data.objects.remove(cam)
    save_png(np.concatenate(strips, axis=1), PREV + "T-145.4_orox_block_walk_check.png")
