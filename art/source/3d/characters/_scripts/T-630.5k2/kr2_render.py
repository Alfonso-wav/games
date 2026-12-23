# T-630.5k: render de prueba desde un .blend (o glb). Uso: blender -b --python kr_render.py -- <blend|glb> <outdir> <accion> <vistas> [samples] [ancho alto]
# Luz de prueba oscura y lateral (misma que f30_render, KMUL 0.5). Vistas extra: thimble_side, thimble_back, thimble_34, neck, neck34, neck_side
import bpy, os, sys, math
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
src, out, actname, views = a[0], a[1], a[2], a[3].split(",")
samples = int(a[4]) if len(a) > 4 else 48; RX, RY = (int(a[5]), int(a[6])) if len(a) > 6 else (480, 672)
os.makedirs(out, exist_ok=True)
if src.lower().endswith('.glb'):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
    for o in [o for o in bpy.data.objects if o.name.startswith('Icosphere')]: bpy.data.objects.remove(o, do_unlink=True)
else:
    bpy.ops.wm.open_mainfile(filepath=src)
sc = bpy.context.scene
rig = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
hum = [o for o in bpy.data.objects if o.type in ('ARMATURE', 'MESH')]
rig.data.pose_position = 'POSE'
if actname != 'none':
    ad = rig.animation_data or rig.animation_data_create(); act = bpy.data.actions[actname]; ad.action = act
    try: ad.action_slot = act.slots[0]
    except Exception as e: print("slot", e)
sc.frame_set(1); bpy.context.view_layer.update()
sc.render.engine = 'CYCLES'; sc.cycles.device = 'GPU'
pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for d in pr.devices: d.use = True
sc.cycles.samples = samples; sc.cycles.use_denoising = True
sc.render.resolution_x = RX; sc.render.resolution_y = RY; sc.render.image_settings.file_format = 'PNG'
dg = bpy.context.evaluated_depsgraph_get()
def zmin_of(objs):
    m = 1e9
    for o in objs:
        if o.type == 'MESH':
            oe = o.evaluated_get(dg); me = oe.to_mesh()
            for v in me.vertices: m = min(m, (oe.matrix_world @ v.co).z)
            oe.to_mesh_clear()
    return m
foot = zmin_of([o for o in hum if o.name.startswith(('outfit_soles', 'outfit_boots'))])
rig.location.z -= foot; bpy.context.view_layer.update()
def light(name, loc, energy, color, size, target):
    d = bpy.data.lights.new(name, 'AREA'); d.energy = energy; d.color = color; d.size = size
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam; cd.clip_start = 0.0005; cd.clip_end = 60
def shoot(name, loc, tgt, lens):
    cd.lens = lens; cam.location = Vector(loc); cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f"{out}/{name}.png"; bpy.ops.render.render(write_still=True); print("[R] render", name, flush=True)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.012, 0.016, 0.026, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
K = 0.057; c = Vector((0, 0, 0.05)); KM = float(os.environ.get('KMUL', '0.5'))
light("key", (c.x + 1.4 * K, c.y - 1.2 * K, c.z + 0.5 * K), 230 * KM * K * K, (1.0, 0.745, 0.525), 0.6 * K, c)
light("rim", (c.x - 1.5 * K, c.y + 1.3 * K, c.z + 0.6 * K), 70 * K * K, (0.56, 0.67, 0.84), 0.8 * K, c)
light("fill", (c.x - 0.5 * K, c.y - 2.2 * K, c.z + 0.2 * K), 30 * K * K, (0.56, 0.67, 0.84), 1.2 * K, c)
bpy.ops.mesh.primitive_plane_add(size=20 * K, location=(0, 0, 0)); fl = bpy.context.object
m = bpy.data.materials.new("floor"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = (0.03, 0.022, 0.016, 1); b.inputs["Roughness"].default_value = 0.8; fl.data.materials.append(m)
# (direccion desde el objetivo, objetivo, focal, distancia)
V = {"front": ((0, -1, 0.05), (0, 0, 0.05), 50, 0.19), "front3": ((-0.6, -0.8, 0.25), (0, 0, 0.05), 50, 0.19), "side": ((1, 0, 0.03), (0, 0, 0.05), 50, 0.19), "back": ((0, 1, 0.05), (0, 0, 0.05), 50, 0.19),
     "back34": ((0.6, 0.8, 0.2), (0, 0, 0.05), 50, 0.19),
     "head": ((0, -1, 0.08), (0, -0.003, 0.0905), 85, 0.06), "head34": ((-0.7, -0.8, 0.12), (0, -0.003, 0.0905), 85, 0.06),
     "neck": ((0, -1, 0.10), (0, -0.006, 0.0775), 85, 0.055), "neck34": ((-0.7, -0.8, 0.25), (0, -0.006, 0.0775), 85, 0.055), "neck_side": ((-1, -0.05, 0.05), (0, -0.004, 0.0775), 85, 0.055),
     "thimble_side": ((1, 0.0, 0.0), (0, 0.012, 0.038), 85, 0.09), "thimble_back": ((0, 1, 0.05), (0, 0.012, 0.04), 85, 0.09), "thimble_34": ((0.7, 0.8, 0.2), (0, 0.012, 0.04), 85, 0.09),
     "thimble_sideL": ((-1, 0.0, 0.0), (0, 0.012, 0.038), 85, 0.09),
     "dedal_side": ((1, 0.0, 0.05), (0, 0.010, 0.064), 85, 0.11), "dedal_back": ((0, 1, 0.05), (0, 0.010, 0.066), 85, 0.11), "dedal_back34": ((0.7, 0.8, 0.25), (0, 0.010, 0.066), 85, 0.11),
     "shoulder": ((0.9, -0.5, 0.6), (0.008, 0.0, 0.072), 85, 0.07), "shoulder_back": ((0.8, 0.8, 0.6), (0.006, 0.006, 0.074), 85, 0.07),
     "hand_r": ((-1, -0.6, 0.15), (-0.0115, -0.0105, 0.0485), 85, 0.055), "hand_r_front": ((0, -1, 0.1), (-0.0115, -0.0105, 0.0485), 85, 0.055),
     "pants": ((-0.4, -1, 0.1), (0, -0.002, 0.028), 85, 0.11), "pants_back": ((0.4, 1, 0.1), (0, 0.002, 0.028), 85, 0.11)}
for k in views:
    d, t, lens, dist = V[k]; t = Vector(t); shoot(k, t + Vector(d).normalized() * dist, t, lens)
print("[R] OK")
