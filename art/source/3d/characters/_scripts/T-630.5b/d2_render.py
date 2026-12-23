# T-630.5b: render Cycles generico. Uso: blender -b --python d2_render.py -- <blend> <outdir> <accion|REST> <vistas separadas por coma> [samples] [hideprefix]
# Luz de prueba oscura y lateral (misma que 5a). Reentrante.
import bpy, os, sys
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
blend, out, act, views = a[0], a[1], a[2], a[3].split(",")
samples = int(a[4]) if len(a) > 4 else 64; hide = a[5].split(",") if len(a) > 5 and a[5] else []
os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=blend)
sc = bpy.context.scene; rig = bpy.data.objects['TinyHuman_body.rig']; ad = rig.animation_data
if act == "REST": rig.data.pose_position = 'REST'
else:
    rig.data.pose_position = 'POSE'; ad.action = bpy.data.actions[act]; ad.action_slot = ad.action.slots[0]; sc.frame_set(1)
for o in bpy.data.objects:
    if any(o.name.startswith(p) for p in hide): o.hide_render = True
sc.render.engine = 'CYCLES'; sc.cycles.device = 'GPU'
pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for d in pr.devices: d.use = True
sc.cycles.samples = samples; sc.cycles.use_denoising = True
sc.render.resolution_x = 640; sc.render.resolution_y = 896; sc.render.image_settings.file_format = 'PNG'
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.012, 0.016, 0.026, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
def light(name, loc, energy, color, size, target):
    d = bpy.data.lights.new(name, 'AREA'); d.energy = energy; d.color = color; d.size = size
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (target - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
K = 0.057; c = Vector((0, 0, 0.05))
light("key", (c.x + 1.4 * K, c.y - 1.2 * K, c.z + 0.5 * K), 230 * K * K, (1.0, 0.745, 0.525), 0.6 * K, c)
light("rim", (c.x - 1.5 * K, c.y + 1.3 * K, c.z + 0.6 * K), 70 * K * K, (0.56, 0.67, 0.84), 0.8 * K, c)
light("fill", (c.x - 0.5 * K, c.y - 2.2 * K, c.z + 0.2 * K), 30 * K * K, (0.56, 0.67, 0.84), 1.2 * K, c)
bpy.ops.mesh.primitive_plane_add(size=20 * K, location=(0, 0, 0)); fl = bpy.context.object
m = bpy.data.materials.new("floor"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = (0.03, 0.022, 0.016, 1); b.inputs["Roughness"].default_value = 0.8; fl.data.materials.append(m)
cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam; cd.clip_start = 0.0005; cd.clip_end = 10
V = {"front": ((0, -1, 0.05), (0, 0, 0.05), 50, 0.19), "side": ((1, 0, 0.03), (0, 0, 0.05), 50, 0.19), "back": ((0, 1, 0.05), (0, 0, 0.05), 50, 0.19),
     "bib": ((-0.95, -0.5, 0.40), (-0.007, 0.0, 0.070), 85, 0.115), "bibside": ((-1, 0.0, 0.25), (-0.007, 0.0, 0.065), 85, 0.115), "bibback": ((-0.8, 0.7, 0.30), (-0.007, 0.0, 0.065), 85, 0.115),
     "winch": ((1, -0.55, 0.12), (0.019, -0.003, 0.050), 85, 0.105), "legs": ((0.35, -1, 0.04), (0, -0.003, 0.0185), 85, 0.125), "legside": ((1, 0, 0.03), (0, 0, 0.022), 85, 0.125),
     "back3": ((-0.7, 0.75, 0.15), (0, 0, 0.05), 50, 0.19), "cuff": ((-0.8, -0.6, 0.35), (-0.016, -0.004, 0.055), 85, 0.10), "front3": ((-0.6, -0.8, 0.25), (0, 0, 0.05), 50, 0.19),
     "btn": ((-0.5, -0.45, 0.75), (-0.013, 0.0007, 0.0845), 85, 0.075), "btn2": ((-1, 0.2, 0.4), (-0.013, 0.0007, 0.0845), 85, 0.075), "cuff2": ((0.8, -0.6, 0.35), (0.016, -0.004, 0.055), 85, 0.10),
     "hem": ((0.25, -1, 0.15), (0.0, -0.007, 0.042), 85, 0.085), "hem2": ((0.0, -1, 0.05), (0.0, -0.007, 0.040), 85, 0.085),
     "shL": ((-0.6, -0.5, 0.75), (-0.011, 0.0, 0.080), 85, 0.07), "shL2": ((-0.9, 0.0, 0.5), (-0.011, 0.0, 0.080), 85, 0.07), "shL3": ((-0.5, 0.6, 0.65), (-0.011, 0.0, 0.080), 85, 0.07),
     "shTop": ((0, 0, 1), (-0.009, 0.0, 0.080), 85, 0.09),
     "jF": ((-0.5, -1, 0.35), (-0.0115, -0.0065, 0.0745), 85, 0.045), "jB": ((-0.5, 1, 0.35), (-0.0115, 0.005, 0.0745), 85, 0.045), "jS": ((-1, 0, 0.1), (-0.0115, 0.0, 0.080), 85, 0.06)}
for k in views:
    d, t, lens, dist = V[k]
    cd.lens = lens; t = Vector(t); cam.location = t + Vector(d).normalized() * dist; cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f"{out}/{k}.png"; bpy.ops.render.render(write_still=True); print("render", k, flush=True)
