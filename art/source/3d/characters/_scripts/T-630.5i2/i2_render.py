# T-630.5i2 (copia de i2_render de 5i con: KMUL por entorno = factor de luz, modo 'nonormal' que desconecta el mapa de normales de todos los materiales).
# T-630.5i: render Cycles. Uso: blender -b --python i2_render.py -- <blend> <outdir> <accion|REST> <vistas> [samples] [hideprefix] [modo] [ancho alto]
# modo: "std" (luz de prueba oscura y lateral de 5a/5c), "rake" (una sola luz rasante lateral, mas dura), "clay" (std con material arcilla, ve la malla sin textura), "rakeclay".
import bpy, os, sys
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
blend, out, act, views = a[0], a[1], a[2], a[3].split(",")
samples = int(a[4]) if len(a) > 4 else 64; hide = a[5].split(",") if len(a) > 5 and a[5] else []; mode = a[6] if len(a) > 6 else "std"
RX, RY = (int(a[7]), int(a[8])) if len(a) > 8 else (640, 896)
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
sc.render.resolution_x = RX; sc.render.resolution_y = RY; sc.render.image_settings.file_format = 'PNG'
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.012, 0.016, 0.026, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
if "nonormal" in mode:
    for mt in bpy.data.materials:
        if mt.use_nodes:
            for n in list(mt.node_tree.nodes):
                if n.type == 'NORMAL_MAP':
                    for l in list(n.outputs[0].links): mt.node_tree.links.remove(l)
if "clay" in mode:
    cm = bpy.data.materials.new("clay"); cm.use_nodes = True; cb = cm.node_tree.nodes["Principled BSDF"]; cb.inputs["Base Color"].default_value = (0.16, 0.16, 0.16, 1); cb.inputs["Roughness"].default_value = 0.7
    for o in bpy.data.objects:
        if o.type == 'MESH' and not o.hide_render:
            for i in range(len(o.material_slots)): o.material_slots[i].material = cm
def light(name, loc, energy, color, size, target):
    d = bpy.data.lights.new(name, 'AREA'); d.energy = energy; d.color = color; d.size = size
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (target - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
K = 0.057; c = Vector((0, 0, 0.05)); KM = float(os.environ.get('KMUL', '1'))
if mode.startswith("rake"):
    # una luz casi paralela a la superficie: desde el lado +x y algo adelante, baja y estrecha
    light("rake", (c.x + 2.0 * K, c.y - 0.8 * K, c.z + 0.15 * K), 260 * KM * K * K, (1.0, 0.78, 0.58), 0.35 * K, c)
    light("fill", (c.x - 0.5 * K, c.y - 2.2 * K, c.z + 0.2 * K), 10 * K * K, (0.56, 0.67, 0.84), 1.2 * K, c)
else:
    light("key", (c.x + 1.4 * K, c.y - 1.2 * K, c.z + 0.5 * K), 230 * KM * K * K, (1.0, 0.745, 0.525), 0.6 * K, c)
    light("rim", (c.x - 1.5 * K, c.y + 1.3 * K, c.z + 0.6 * K), 70 * K * K, (0.56, 0.67, 0.84), 0.8 * K, c)
    light("fill", (c.x - 0.5 * K, c.y - 2.2 * K, c.z + 0.2 * K), 30 * K * K, (0.56, 0.67, 0.84), 1.2 * K, c)
bpy.ops.mesh.primitive_plane_add(size=20 * K, location=(0, 0, 0)); fl = bpy.context.object
m = bpy.data.materials.new("floor"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = (0.03, 0.022, 0.016, 1); b.inputs["Roughness"].default_value = 0.8; fl.data.materials.append(m)
cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam; cd.clip_start = 0.0005; cd.clip_end = 10
V = {"front": ((0, -1, 0.05), (0, 0, 0.05), 50, 0.19), "side": ((1, 0, 0.03), (0, 0, 0.05), 50, 0.19), "back": ((0, 1, 0.05), (0, 0, 0.05), 50, 0.19), "front3": ((-0.6, -0.8, 0.25), (0, 0, 0.05), 50, 0.19),
     "chest": ((0, -1, 0.15), (0, -0.006, 0.066), 85, 0.07), "shRf": ((-0.45, -1, 0.75), (-0.011, -0.002, 0.079), 85, 0.07),
     "sleeve": ((-0.9, -0.6, 0.2), (-0.017, -0.002, 0.070), 85, 0.07), "sleeveL": ((0.9, -0.6, 0.2), (0.017, -0.002, 0.070), 85, 0.07),
     "sleeveLf": ((0.5, -1.0, 0.1), (0.019, -0.003, 0.062), 85, 0.065), "elbowL": ((0.6, -0.5, 0.1), (0.019, 0.0, 0.066), 85, 0.055),
     "knee": ((0.5, -1, 0.15), (0.008, -0.004, 0.0285), 85, 0.07), "kneeL": ((0.9, -0.4, 0.1), (0.008, -0.002, 0.0285), 85, 0.07), "kneeB": ((0.6, 1, 0.15), (0.008, 0.003, 0.0285), 85, 0.07),
     "legs": ((0.35, -1, 0.04), (0, -0.003, 0.0185), 85, 0.125), "legside": ((1, 0, 0.03), (0, 0, 0.022), 85, 0.125), "thigh": ((0.4, -1, 0.1), (0.008, -0.004, 0.040), 85, 0.07),
     "winch": ((1, -0.55, 0.12), (0.019, -0.003, 0.050), 85, 0.105), "winchB": ((1, 0.2, 0.3), (0.019, -0.001, 0.048), 85, 0.07), "winchT": ((0.4, -0.2, 1), (0.019, -0.001, 0.048), 85, 0.07),
     "boot": ((0.45, -1, 0.15), (0.008, -0.006, 0.010), 85, 0.07)}
for k in views:
    d, t, lens, dist = V[k]
    cd.lens = lens; t = Vector(t); cam.location = t + Vector(d).normalized() * dist; cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f"{out}/{k}.png"; bpy.ops.render.render(write_still=True); print("render", k, flush=True)
