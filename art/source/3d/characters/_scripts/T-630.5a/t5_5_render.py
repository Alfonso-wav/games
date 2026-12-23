# T-630.5a fase 5: 6 vistas Cycles de tiny_human_v3.blend en relaxed_pose_outfit (luz de prueba oscura y lateral). Reentrante.
import bpy, os
from mathutils import Vector
out = "C:/Users/usuario/humano_lab/t5/r"; os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v3.blend")
sc = bpy.context.scene; rig = bpy.data.objects['TinyHuman_body.rig']; ad = rig.animation_data
ad.action = bpy.data.actions['relaxed_pose_outfit']; ad.action_slot = ad.action.slots[0]; sc.frame_set(1)
print("accion", ad.action.name, "hand_l (mm)", [round(c * 1000, 1) for c in rig.pose.bones['hand_l'].head])
sc.render.engine = 'CYCLES'; sc.cycles.device = 'GPU'
pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for d in pr.devices: d.use = True
sc.cycles.samples = 64; sc.cycles.use_denoising = True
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
     "bib": ((-0.95, -0.5, 0.40), (-0.007, 0.0, 0.070), 85, 0.115), "winch": ((1, -0.55, 0.12), (0.019, -0.003, 0.050), 85, 0.105), "legs": ((0.35, -1, 0.04), (0, -0.003, 0.0185), 85, 0.125), "back3": ((-0.7, 0.75, 0.15), (0, 0, 0.05), 50, 0.19)}
for k, (d, t, lens, dist) in V.items():
    cd.lens = lens; t = Vector(t); cam.location = t + Vector(d).normalized() * dist; cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f"{out}/{k}.png"; bpy.ops.render.render(write_still=True); print("render", k, flush=True)
