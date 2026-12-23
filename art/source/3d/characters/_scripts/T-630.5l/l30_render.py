# T-630.5f: renders de la hoja desde el GLB REIMPORTADO (no desde el .blend).
# Uso: blender -b --python f30_render.py -- <glb> <outdir> <studio|scale> <vistas> [samples] [ancho alto]
#   studio: vistas front,front3,side,back,head,head34,chest  (luz de prueba oscura y lateral de 5a/5c, KMUL=0.5 por L-477)
#   scale : vistas floor,general (casa + Tento reales, humano junto a su pie; reutiliza el montaje de th2b_scale.py)
import bpy, os, sys, math
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
glb, out, mode, views = a[0], a[1], a[2], a[3].split(",")
samples = int(a[4]) if len(a) > 4 else 64; RX, RY = (int(a[5]), int(a[6])) if len(a) > 6 else (640, 896)
os.makedirs(out, exist_ok=True)
CH = "./art/source/3d/characters"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
sc = bpy.context.scene
for o in [o for o in bpy.data.objects if o.name.startswith('Icosphere')]: bpy.data.objects.remove(o, do_unlink=True)
rig = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
hum = [o for o in bpy.data.objects if o.type in ('ARMATURE', 'MESH')]
ad = rig.animation_data or rig.animation_data_create(); act = bpy.data.actions[os.environ.get('ACT', 'idle_pose')]; ad.action = act
try: ad.action_slot = act.slots[0]
except Exception as e: print("slot", e)
sc.frame_set(1); bpy.context.view_layer.update()
def mats_dithered():
    pass
sc.render.engine = 'CYCLES'; sc.cycles.device = 'GPU'
pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for d in pr.devices: d.use = True
sc.cycles.samples = samples; sc.cycles.use_denoising = True
sc.render.resolution_x = RX; sc.render.resolution_y = RY; sc.render.image_settings.file_format = 'PNG'
def zmin_of(objs, dg):
    m = 1e9
    for o in objs:
        if o.type == 'MESH':
            oe = o.evaluated_get(dg); me = oe.to_mesh()
            for v in me.vertices: m = min(m, (oe.matrix_world @ v.co).z)
            oe.to_mesh_clear()
    return m
dg = bpy.context.evaluated_depsgraph_get()
for o in hum:
    if o.type == 'MESH' and o.name.startswith(('outfit_boots', 'outfit_soles', 'equip_hook', 'equip_thread', 'equip_lashing')): print("[R] zmin", o.name, round(zmin_of([o], dg) * 1000, 2), "mm")
foot = zmin_of([o for o in hum if o.name.startswith(('outfit_soles', 'outfit_boots'))], dg); print("[R] suela zmin", round(foot * 1000, 3), "mm")
rig.location.z -= foot  # suelas a z=0
bpy.context.view_layer.update()
def light(name, loc, energy, color, size, target):
    d = bpy.data.lights.new(name, 'AREA'); d.energy = energy; d.color = color; d.size = size
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam; cd.clip_start = 0.0005; cd.clip_end = 60
def shoot(name, loc, tgt, lens):
    cd.lens = lens; cam.location = Vector(loc); cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f"{out}/{name}.png"; bpy.ops.render.render(write_still=True); print("[R] render", name, flush=True)
if mode == "studio":
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.012, 0.016, 0.026, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    K = 0.057; c = Vector((0, 0, 0.05)); KM = float(os.environ.get('KMUL', '0.5'))
    light("key", (c.x + 1.4 * K, c.y - 1.2 * K, c.z + 0.5 * K), 230 * KM * K * K, (1.0, 0.745, 0.525), 0.6 * K, c)
    light("rim", (c.x - 1.5 * K, c.y + 1.3 * K, c.z + 0.6 * K), 70 * K * K, (0.56, 0.67, 0.84), 0.8 * K, c)
    light("fill", (c.x - 0.5 * K, c.y - 2.2 * K, c.z + 0.2 * K), 30 * K * K, (0.56, 0.67, 0.84), 1.2 * K, c)
    bpy.ops.mesh.primitive_plane_add(size=20 * K, location=(0, 0, 0)); fl = bpy.context.object
    m = bpy.data.materials.new("floor"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.03, 0.022, 0.016, 1); b.inputs["Roughness"].default_value = 0.8; fl.data.materials.append(m)
    V = {"front": ((0, -1, 0.05), (0, 0, 0.05), 50, 0.19), "front3": ((-0.6, -0.8, 0.25), (0, 0, 0.05), 50, 0.19), "side": ((1, 0, 0.03), (0, 0, 0.05), 50, 0.19), "back": ((0, 1, 0.05), (0, 0, 0.05), 50, 0.19),
         "head": ((0, -1, 0.08), (0, -0.003, 0.0905), 85, 0.06), "head34": ((-0.7, -0.8, 0.12), (0, -0.003, 0.0905), 85, 0.06),
         "chest": ((0, -1, 0.15), (0, -0.006, 0.066), 85, 0.07), "torso": ((0.3, -1, 0.15), (0, -0.004, 0.072), 85, 0.09),
         "thimble_back": ((0, 1, 0.05), (0, 0.012, 0.064), 85, 0.115), "thimble_34": ((0.7, 0.8, 0.2), (0, 0.012, 0.064), 85, 0.115), "thimble_side2": ((1, 0.0, 0.0), (0, 0.012, 0.064), 85, 0.115), "thimble_back_old": ((0, 1, 0.05), (0, 0.012, 0.04), 85, 0.09), "thimble_34_old": ((0.7, 0.8, 0.2), (0, 0.012, 0.04), 85, 0.09), "thimble_side": ((1, 0.0, 0.0), (0, 0.012, 0.038), 85, 0.09), "neck": ((0, -1, 0.10), (0, -0.006, 0.0775), 85, 0.055), "neck_side": ((-1, -0.05, 0.05), (0, -0.004, 0.0775), 85, 0.055), "back34": ((0.6, 0.8, 0.2), (0, 0, 0.05), 50, 0.19)}
    for k in views:
        d, t, lens, dist = V[k]; t = Vector(t); dist = dist * (float(os.environ.get('DM', '1')) if dist > 0.15 else 1.0); shoot(k, t + Vector(d).normalized() * dist, t, lens)
else:
    CHP = CH
    def app(path):
        with bpy.data.libraries.load(path, link=False) as (s, d): d.objects = list(s.objects)
        r = [o for o in d.objects if o]
        for o in r: sc.collection.objects.link(o)
        return r
    house = app("./art/source/3d/rooms/steampunk/house_interior.blend")
    tento = app(CH + "/tento_v31_game.blend")
    for o in tento:
        if "high" in o.name.lower(): o.hide_render = True; o.hide_viewport = True
    tento = [o for o in tento if not o.hide_render]
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    FX, FY = 1.6, -2.3
    hit, loc, nor, idx, ob, mt = sc.ray_cast(dg, Vector((FX, FY, 3.0)), Vector((0, 0, -1))); fz = loc.z
    print("[R] suelo", hit, round(fz, 4), ob.name if ob else None)
    tz = zmin_of(tento, dg)
    for o in tento:
        if o.parent is None: o.location += Vector((FX, FY, fz - tz))
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    # pie de Tento: vertices bajos (z < suelo+3 cm); se toma el pie con el punto mas adelantado (-Y)
    pts = []
    for o in tento:
        if o.type == 'MESH':
            oe = o.evaluated_get(dg); me = oe.to_mesh()
            pts += [oe.matrix_world @ v.co for v in me.vertices if (oe.matrix_world @ v.co).z < fz + 0.03]
            oe.to_mesh_clear()
    print("[R] pts pie", len(pts))
    toe = min(pts, key=lambda p: p.y); fx0 = min(p.x for p in pts if p.y < toe.y + 0.05); fx1 = max(p.x for p in pts if p.y < toe.y + 0.05)
    print("[R] punta del pie", tuple(round(c, 3) for c in toe), "ancho en la punta", round(fx1 - fx0, 3))
    allp = [p for o in tento if o.type == 'MESH' for p in [o.evaluated_get(dg).matrix_world @ v.co for v in o.evaluated_get(dg).data.vertices]]
    HX, HY = (fx0 + fx1) / 2 - 0.02, toe.y - 0.22
    h2, l2, *_ = sc.ray_cast(dg, Vector((HX, HY, 3.0)), Vector((0, 0, -1))); hz = l2.z
    rig.location += Vector((HX, HY, hz)); bpy.context.view_layer.update()
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.012, 0.016, 0.026, 1)
    tg = Vector((HX, HY, hz + 0.05))
    light("hkey", (HX + 0.7, HY - 0.7, hz + 0.5), 60, (1.0, 0.745, 0.525), 0.3, tg)
    light("hrim", (HX - 0.8, HY + 0.5, hz + 0.7), 50, (0.56, 0.67, 0.84), 0.5, tg)
    light("gkey", (FX + 1.6, FY - 2.0, fz + 2.0), 300, (1.0, 0.745, 0.525), 0.8, Vector((FX, FY, fz + 0.7)))
    light("grim", (FX - 1.8, FY + 1.0, fz + 2.2), 240, (0.56, 0.67, 0.84), 1.0, Vector((FX, FY, fz + 0.7)))
    if "floor" in views: shoot("floor", (HX + 0.16, HY - 0.30, hz + 0.045), (HX - 0.01, HY + 0.02, hz + 0.075), 30)
    if "foot" in views: shoot("foot", (HX + 0.35, HY - 0.55, hz + 0.06), (HX + 0.02, HY + 0.12, hz + 0.07), 24)
    if "general" in views: shoot("general", (FX - 3.0, HY - 1.2, fz + 0.5), (FX, (FY + HY) / 2, fz + 0.55), 40)
print("[R] OK")
