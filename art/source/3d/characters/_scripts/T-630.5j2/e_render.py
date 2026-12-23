# T-630.5b: render Cycles de la cabeza (primeros planos). Uso: blender -b --python b2_head_render.py -- <blend> <outdir> <accion|REST> <vistas> [samples] [res] [hideprefixes]
import bpy, os, sys, math
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
blend, out, act, views = a[0], a[1], a[2], a[3].split(",")
samples = int(a[4]) if len(a) > 4 else 96; res = int(a[5]) if len(a) > 5 else 900
hide = a[6].split(",") if len(a) > 6 and a[6] else ["outfit_", "equip_"]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=blend)
if os.environ.get("E2_HOOK"): exec(open(os.environ["E2_HOOK"]).read())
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
sc.render.resolution_x = res; sc.render.resolution_y = res; sc.render.image_settings.file_format = 'PNG'
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.012, 0.016, 0.026, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
# centro de la cabeza evaluada
dg = bpy.context.evaluated_depsgraph_get(); eb = bpy.data.objects['TinyHuman_body'].evaluated_get(dg); me = eb.to_mesh()
pts = [eb.matrix_world @ v.co for v in me.vertices if (eb.matrix_world @ v.co).z > 0.0865]
c = sum(pts, Vector()) / len(pts); eb.to_mesh_clear(); print("centro cabeza mm", [round(x*1000,2) for x in c])
rot = rig.pose.bones['head'].matrix.to_euler() if 'head' in rig.pose.bones else None
def light(name, loc, energy, color, size, target):
    d = bpy.data.lights.new(name, 'AREA'); d.energy = energy; d.color = color; d.size = size
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (target - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
K = 0.057
KM = float(os.environ.get("E2_KMUL", "1"))
light("key", (c.x + 1.4 * K, c.y - 1.2 * K, c.z + 0.5 * K), 230 * K * K * KM, (1.0, 0.745, 0.525), 0.6 * K, c)
light("rim", (c.x - 1.5 * K, c.y + 1.3 * K, c.z + 0.6 * K), 70 * K * K, (0.56, 0.67, 0.84), 0.8 * K, c)
light("fill", (c.x - 0.5 * K, c.y - 2.2 * K, c.z + 0.2 * K), 30 * K * K, (0.56, 0.67, 0.84), 1.2 * K, c)
cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam; cd.clip_start = 0.0003; cd.clip_end = 10
# direcciones desde la cabeza al ojo; "lado izquierdo" de el = +X
V = {"front": ((0, -1, 0.05), 0.040), "l34": ((0.75, -0.75, 0.1), 0.040), "r34": ((-0.75, -0.75, 0.1), 0.040), "lprof": ((1, 0, 0.05), 0.040),
     "back": ((0, 1, 0.1), 0.045), "nape": ((0.2, 1, 0.35), 0.045), "top": ((0, -0.3, 1), 0.045), "rprof": ((-1, 0, 0.05), 0.040),
     "eye": ((0.4, -1, 0.05), 0.016), "nose": ((0.2, -1, 0.15), 0.025), "ear": ((1, 0.1, 0.05), 0.022), "earr": ((-1, 0.1, 0.05), 0.022),
     "wide": ((0.5, -1, 0.15), 0.085)}
V["chin"] = ((0.15, -1, -0.12), 0.022); V["lclose"] = ((0.9, -0.45, 0.08), 0.026); V["brow"] = ((0.25, -1, 0.1), 0.014)
cd.lens = 85
for k in views:
    d, dist = V[k]; t = c.copy()
    if k == "eye": t = Vector((c.x + 0.0018, c.y - 0.003, 0.0944))
    if k == "nose": t = Vector((c.x, c.y - 0.003, 0.0915))
    if k in ("ear", "earr"): t = Vector((c.x + (0.0048 if k == "ear" else -0.0048), c.y + 0.0, 0.0915))
    if k == "chin": t = Vector((c.x, c.y - 0.003, 0.0885))
    if k == "lclose": t = Vector((c.x + 0.002, c.y - 0.003, 0.0925))
    if k == "brow": t = Vector((c.x + 0.0012, c.y - 0.003, 0.0955))
    if k == "nape": t = Vector((c.x, c.y, 0.0895))
    cam.location = t + Vector(d).normalized() * dist; cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f"{out}/{k}.png"; bpy.ops.render.render(write_still=True); print("render", k, flush=True)
