# T-196 - vistas del chip palm. blender.exe -b chip_palm.blend --python chip_palm_views.py -- --out <dir> [--samples 64]
import bpy, math, sys, os
from mathutils import Vector, Matrix
argv = sys.argv[sys.argv.index("--") + 1:]
OUT = argv[argv.index("--out") + 1]; SAMPLES = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 64
only = argv[argv.index("--only") + 1].split(",") if "--only" in argv else None
os.makedirs(OUT, exist_ok=True)
scn = bpy.context.scene; rig = bpy.data.objects["Orox_rig"]
for nm in ("ms_orox_eye_L", "ms_orox_eye_R", "ms_orox_eye_edge_L", "ms_orox_eye_edge_R", "ms_orox_module_accent"):
    m = bpy.data.materials[nm]; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    src = bpy.data.materials["ms_orox_eye_L" if nm == "ms_orox_module_accent" else nm]
    r, g, bl = tuple(src["agx_scene_rgb_at_strength_1"]); b.inputs["Emission Color"].default_value = (r, g, bl, 1)
    b.inputs["Emission Strength"].default_value = 0.4 if nm == "ms_orox_module_accent" else 1.0
def lin(h):
    h = h.lstrip("#"); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return [(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c] + [1]
scn.render.engine = "CYCLES"; scn.cycles.samples = SAMPLES; scn.cycles.use_denoising = True; scn.cycles.device = "CPU"
try: scn.view_settings.view_transform = "AgX"
except TypeError: pass
w = bpy.data.worlds.new("w"); w.use_nodes = True; scn.world = w
next(n for n in w.node_tree.nodes if n.type == "BACKGROUND").inputs["Color"].default_value = (0.012, 0.012, 0.014, 1)
fm = bpy.data.materials.new("floor"); fm.use_nodes = True; fb = next(n for n in fm.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); fb.inputs["Base Color"].default_value = lin("#58544E"); fb.inputs["Roughness"].default_value = 0.9
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); fl = bpy.context.active_object; fl.scale = (60, 60, 1); fl.data.materials.append(fm)
def area(name, loc, target, energy, col, size):
    l = bpy.data.lights.new(name, "AREA"); l.energy = energy; l.color = col; l.size = size
    o = bpy.data.objects.new(name, l); scn.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
def clear():
    for o in list(scn.objects):
        if o.type in ("LIGHT", "CAMERA"): bpy.data.objects.remove(o)
def lights(tgt, scale=1.0, az=-70, r=5):
    a = math.radians(az)
    area("key", (tgt[0] + r*math.sin(a), tgt[1] - r*math.cos(a), tgt[2] + 2.5), tgt, 700*scale, (0.92, 0.95, 1.0), 3)
    area("rim", (tgt[0] + r*math.sin(a + 2.4), tgt[1] - r*math.cos(a + 2.4), tgt[2] + 2.5), tgt, 1000*scale, (0.45, 0.72, 1.0), 3)
    area("fill", (tgt[0], tgt[1] - 6, tgt[2] + 1.0), tgt, 20*scale, (0.9, 0.93, 1.0), 8)
def cam(loc, tgt, lens):
    cd = bpy.data.cameras.new("c"); cd.lens = lens; cd.clip_start = 0.01; cd.clip_end = 100
    co = bpy.data.objects.new("c", cd); scn.collection.objects.link(co); co.location = loc
    co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); scn.camera = co
def render(res, path):
    scn.render.resolution_x, scn.render.resolution_y = res; scn.render.resolution_percentage = 100
    scn.render.filepath = path; scn.render.image_settings.file_format = "PNG"; bpy.ops.render.render(write_still=True)
def vis(orox, asset):
    for o in bpy.data.objects:
        if o.name.startswith(("Orox_", "palm_patch", "chip_palm_mounted")): o.hide_render = not orox
    bpy.data.objects["chip_palm"].hide_render = not asset
    for o in bpy.data.objects:
        if o.name.endswith("_viz"): o.hide_render = True
def swing(deg):
    pb = rig.pose.bones["upper_arm_R"]
    h = pb.head.copy(); R = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg), 4, "Y") @ Matrix.Translation(-h)
    pb.matrix = R @ pb.matrix; bpy.context.view_layer.update()
def sock(n): return (rig.matrix_world @ rig.pose.bones[n].matrix).translation
R = (640, 480); tg = (0, 0, 0.70)
shots = {}
def do(name, fn):
    if only and name not in only: return
    fn(); render(R, os.path.join(OUT, name + ".png"))
def game():
    vis(1, 0); clear(); lights(tg); cam((-1.0, 2.75, 2.05), (0, 0.0, 0.66), 50)
def q34():
    vis(1, 0); clear(); lights(tg, az=-100); cam((-1.6, 1.6, 1.15), (-0.2, 0.0, 0.55), 62)
def dors():
    vis(1, 0); clear(); t = sock("socket_forearm_R"); lights(t, 0.5, az=-60, r=1.5); cam((t.x - 0.30, t.y + 0.12, t.z + 0.04), (t.x, t.y, t.z - 0.03), 70)
def dors_top():
    vis(1, 0); clear(); t = sock("socket_forearm_R"); lights(t, 0.5, az=-100, r=1.5); cam((t.x - 0.18, t.y + 0.01, t.z + 0.32), (t.x, t.y, t.z - 0.04), 70)
def palm():
    vis(1, 0); clear(); swing(70); pbn = rig.pose.bones["socket_palm_R"]; Mw = rig.matrix_world @ pbn.matrix; t = Mw.translation; n = Mw.to_3x3().col[1].normalized(); up = Mw.to_3x3().col[2].normalized()
    lights(t, 0.3, az=-60, r=1.6); area("palmkey", t + Vector((-0.4, -0.6, -0.2)), t, 60, (0.92, 0.95, 1.0), 0.6); cam(t + Vector((0.0, -0.26, -0.24)), t, 50)
def asset_front():
    vis(0, 1); clear(); lights((1.5, 0, 0), 0.4, az=-40, r=1.2); cam((1.5 + 0.12, 0.26, 0.17), (1.5, 0.0, 0.0), 80)
def asset_side():
    vis(0, 1); clear(); lights((1.5, 0, 0), 0.4, az=-60, r=1.2); cam((1.5 + 0.30, 0.10, 0.07), (1.5, 0.0, 0.0), 70)
for k, f in (("game", game), ("q34", q34), ("dors", dors), ("dors_top", dors_top), ("palm", palm), ("asset_front", asset_front), ("asset_side", asset_side)): do(k, f)
