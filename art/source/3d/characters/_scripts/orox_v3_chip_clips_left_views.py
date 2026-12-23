"""T-310/T-319: vistas desde la IZQUIERDA de Orox v3 para chip_take / chip_mount (solo render, no guarda el .blend).
blender.exe -b orox_v3.blend --python este.py -- --out <dir> [--samples 40]
Frames 0-based del clip. chip_01 es atrezo de render (sigue a la mano / reposa en gancho o puerto)."""
import bpy, math, sys, os, json
from mathutils import Vector, Matrix
argv = sys.argv[sys.argv.index("--") + 1:]
OUT = argv[argv.index("--out") + 1]; SAMPLES = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 40
os.makedirs(OUT, exist_ok=True)
ONLY = argv[argv.index("--only") + 1] if "--only" in argv else None  # "chip_mount:17"
OFF = [float(x) for x in argv[argv.index("--off") + 1].split(",")] if "--off" in argv else None
CHK = json.load(open("./art/source/3d/_previews/T-273.2_chip_clips_check.json"))
PORT = Vector(CHK["port"]); NORM = Vector(CHK["norm"]); HOOK = Vector((0.20, -0.33, 0.75))
sc = bpy.context.scene; arm = bpy.data.objects["Orox_rig"]
for o in bpy.data.objects:
    if o.name.endswith("_viz"): o.hide_render = True
# chip
with bpy.data.libraries.load("./art/source/3d/orox_modules/chip_01.blend") as (src, dst):
    dst.objects = ["chip_01"]
chip = dst.objects[0]; sc.collection.objects.link(chip)
def mat(name, col, rough=0.5, metal=0.0, emit=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = col; b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit: b.inputs["Emission Color"].default_value = emit; b.inputs["Emission Strength"].default_value = 0.6
    return m
def box(name, size, loc, m):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.active_object; o.name = name; o.scale = size; o.data.materials.append(m); return o
steel = mat("steel", (0.05, 0.05, 0.055, 1), 0.45, 0.9)
# gancho (barra horizontal + pivote) y puerto (marco emisivo tenue)
hook = box("hook_bar", (0.07, 0.012, 0.012), HOOK + Vector((0, 0.0, 0.03)), steel)
hook2 = box("hook_post", (0.012, 0.012, 0.05), HOOK + Vector((0, 0.0, 0.055)), steel)
cy = mat("port", (0.02, 0.05, 0.06, 1), 0.4, 0.0, (0.1, 0.55, 1.0, 1))
rot = NORM.to_track_quat("X", "Z").to_matrix().to_4x4()
port = box("port_frame", (0.004, 0.065, 0.045), PORT + NORM * 0.001, cy); port.rotation_euler = rot.to_euler()
# entorno
scn = sc
scn.render.engine = "CYCLES"; scn.cycles.samples = SAMPLES; scn.cycles.use_denoising = True; scn.cycles.device = "CPU"
try: scn.view_settings.view_transform = "AgX"
except TypeError: pass
w = bpy.data.worlds.new("w"); w.use_nodes = True; scn.world = w
next(n for n in w.node_tree.nodes if n.type == "BACKGROUND").inputs["Color"].default_value = (0.012, 0.012, 0.014, 1)
fm = mat("floor", (0.09, 0.085, 0.078, 1), 0.9)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); fl = bpy.context.active_object; fl.scale = (60, 60, 1); fl.data.materials.append(fm)
def area(name, loc, target, energy, col, size):
    l = bpy.data.lights.new(name, "AREA"); l.energy = energy; l.color = col; l.size = size
    o = bpy.data.objects.new(name, l); scn.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
TG = Vector((0.17, -0.12, 0.60))
area("key", (1.6, -1.6, 2.4), TG, 600, (0.92, 0.95, 1.0), 2.5)       # lateral izq-frente
area("rim", (-1.2, 0.9, 1.8), TG, 700, (0.45, 0.72, 1.0), 2.5)
area("fill", (0.6, -2.4, 1.2), TG, 25, (0.9, 0.93, 1.0), 6)
cd = bpy.data.cameras.new("c"); cd.lens = 85; cd.clip_start = 0.01
co = bpy.data.objects.new("c", cd); scn.collection.objects.link(co)
scn.camera = co
def aim(T):
    co.location = T + Vector((0.6, -0.85, 0.15)); co.rotation_euler = (T - co.location).to_track_quat("-Z", "Y").to_euler()
AIM = {"chip_take": Vector((0.20, -0.20, 0.64)), "chip_mount": Vector((0.17, -0.04, 0.57))}
scn.render.resolution_x, scn.render.resolution_y = 640, 640; scn.render.image_settings.file_format = "PNG"
dg = bpy.context.evaluated_depsgraph_get
def hand_state():
    e = arm.evaluated_get(dg()); b = e.pose.bones["hand_L"]
    M = e.matrix_world @ b.matrix
    return e.matrix_world @ ((b.head + b.tail) * 0.5), M.to_3x3()
frozen = {}
def place(clip, f, tip, R):
    key = None
    if clip == "chip_take":
        if f < 8: pos, rot = HOOK + Vector((0, 0, 0.0)), frozen.setdefault("take_R", R)
        else: pos, rot = tip, R; frozen["take_R"] = R
    else:
        if f <= 12: pos, rot = tip, R; frozen["mount_R"] = R
        else: pos, rot = PORT + NORM * 0.0, frozen["mount_R"]
    # solo preview: el chip se adelanta 4 cm hacia la camara para que no quede dentro de la malla de la mano
    toward = (co.location - pos).normalized() * (0.04 if not (clip == 'chip_take' and f < 8) and not (clip == 'chip_mount' and f > 12) else 0.0)
    chip.matrix_world = Matrix.Translation(pos + toward) @ rot.to_4x4()
def shoot(clip, f):
    arm.animation_data.action = bpy.data.actions[clip]
    sc.frame_set(f); bpy.context.view_layer.update()
    return hand_state()
jobs = [("chip_take", f) for f in (0, 7, 8, 14)] + [("chip_mount", f) for f in (0, 11, 12, 13, 17)]
# take f<8: el chip cuelga en el gancho con la orientacion de la mano en f8
shoot("chip_take", 8); _, R8 = hand_state(); frozen["take_R"] = R8
for clip, f in jobs:
    if ONLY and ONLY != f"{clip}:{f}": continue
    tip, R = shoot(clip, f)
    if clip == "chip_mount" and f > 12:
        shoot("chip_mount", 12); _, R12 = hand_state(); frozen["mount_R"] = R12; tip, R = shoot(clip, f)
    rest = (clip == "chip_take" and f == 0) or (clip == "chip_mount" and f == 17)
    if rest:
        cd.lens = 55
        pc = HOOK if clip == "chip_take" else PORT
        T = (tip + pc) * 0.5
        off = Vector((0.9, -1.1, 0.1)) if clip == "chip_take" else Vector((0.7, -0.3, -0.12))  # T-319: mount f18 desde delante-izquierda y mas bajo
        if OFF and clip == "chip_mount": off = Vector(OFF)
        co.location = T + off; co.rotation_euler = (T - co.location).to_track_quat("-Z", "Y").to_euler()
    else:
        cd.lens = 85; aim(AIM[clip])
    place(clip, f, tip, R)
    sc.render.filepath = os.path.join(OUT, f"{clip}_{f:02d}.png"); bpy.ops.render.render(write_still=True)
    print("done", clip, f)
