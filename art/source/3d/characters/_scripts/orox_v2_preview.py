# T-145.4b - vistas de Orox v2 (proceso propio, no guarda el .blend). Escribe PNG sueltos en --out y mide cotas y color.
# blender.exe -b art/source/3d/characters/orox_v2.blend --python orox_v2_preview.py -- --out <dir> [--samples 48]
import bpy, math, sys, os, json
import numpy as np
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(k, d): return argv[argv.index(k) + 1] if k in argv else d
OUT = arg("--out", "."); SAMPLES = int(arg("--samples", "48")); os.makedirs(OUT, exist_ok=True)
scn = bpy.context.scene; arm = bpy.data.objects["Orox_rig"]
# AgX no llega a #2364FF: la hoja usa el color de escena compensado (ver propiedad agx_scene_rgb_at_strength_1 del material); el .blend conserva token + 2,2
for nm in ("ms_orox_eye_L", "ms_orox_eye_R", "ms_orox_eye_edge_L", "ms_orox_eye_edge_R"):
    m = bpy.data.materials[nm]; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    r, g, bl = tuple(m["agx_scene_rgb_at_strength_1"]); b.inputs["Emission Color"].default_value = (r, g, bl, 1); b.inputs["Emission Strength"].default_value = 1.0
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
def area(name, loc, target, energy, col, size):
    l = bpy.data.lights.new(name, "AREA"); l.energy = energy; l.color = col; l.size = size
    o = bpy.data.objects.new(name, l); scn.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
def camera(loc, target, ortho=None, lens=None):
    cd = bpy.data.cameras.new("cam")
    if ortho: cd.type = "ORTHO"; cd.ortho_scale = ortho
    else: cd.lens = lens
    cd.clip_start = 0.05; cd.clip_end = 200
    co = bpy.data.objects.new("cam", cd); scn.collection.objects.link(co); co.location = loc
    co.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); scn.camera = co; return co
scn.render.engine = "CYCLES"; scn.cycles.samples = SAMPLES; scn.cycles.use_denoising = True; scn.cycles.device = "CPU"
try: scn.view_settings.view_transform = "AgX"
except TypeError: pass
w = bpy.data.worlds.new("w"); w.use_nodes = True; scn.world = w
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs["Color"].default_value = (0.012, 0.012, 0.014, 1)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); fl = bpy.context.active_object; fl.scale = (60, 60, 1); fl.data.materials.append(pmat("ms_tile_base", "#B8AE9C", 0.88))
# luz de prueba oscura y lateral, neutra-fria (no tungsteno: el albedo se juzga sin tinte de luz)
def lights(az):
    a = math.radians(az)
    def at(r, d, h): return (r * math.sin(a + math.radians(d)), -r * math.cos(a + math.radians(d)), h)
    area("key", at(6, -75, 3.2), (0, 0, 0.7), 800, (0.92, 0.95, 1.0), 3)
    area("rim", at(6, 140, 3.0), (0, 0, 0.7), 1200, (0.45, 0.72, 1.0), 3)
    area("fill", at(8, 0, 1.4), (0, 0, 0.7), 25, (0.9, 0.93, 1.0), 8)
def clear_lights():
    for o in list(scn.objects):
        if o.type in ("LIGHT", "CAMERA") : bpy.data.objects.remove(o)
def render(res, path):
    scn.render.resolution_x, scn.render.resolution_y = res; scn.render.resolution_percentage = 100
    scn.render.filepath = path; scn.render.image_settings.file_format = "PNG"; bpy.ops.render.render(write_still=True)
W, H, ORT, EL = 640, 800, 1.7, 10
meta = {"W": W, "H": H, "ortho": ORT, "ppm": H / ORT, "target": [0, 0, 0.72], "views": {}}
for name, az in ((() if "--eyes_only" in argv else (("frente", 0), ("perfil", 90), ("espalda", 180), ("tq_trasero", 215)))):
    clear_lights(); lights(az); a = math.radians(az); el = math.radians(EL)
    camera((10 * math.sin(a) * math.cos(el), -10 * math.cos(a) * math.cos(el), 0.72 + 10 * math.sin(el)), (0, 0, 0.72), ortho=ORT)
    render((W, H), os.path.join(OUT, f"v2_{name}.png")); meta["views"][name] = az
json.dump(meta, open(os.path.join(OUT, "meta.json"), "w"))
# primer plano de los ojos: color real del nucleo y del borde con AgX
clear_lights(); area("key", (-1.0, -1.4, 1.8), (0, -0.2, 1.15), 90, (0.92, 0.95, 1.0), 1.2); area("rim", (1.2, 1.0, 1.9), (0, -0.1, 1.1), 200, (0.5, 0.75, 1.0), 1.0)
arm.rotation_euler[2] = math.radians(-18)
camera((0.30, -1.1, 1.28), (0, -0.28, 1.13), lens=60)
render((1000, 700), os.path.join(OUT, "v2_ojos.png"))
for nm in ("ms_orox_eye_L", "ms_orox_eye_edge_L"):
    b = next(n for n in bpy.data.materials[nm].node_tree.nodes if n.type == "BSDF_PRINCIPLED"); print("EMIT", nm, round(b.inputs["Emission Strength"].default_value, 2))
