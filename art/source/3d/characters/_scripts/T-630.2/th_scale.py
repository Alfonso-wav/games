# T-630.2: imagen de escala. Humano diminuto junto al pie de Tento, camara a 50 mm del suelo. Tento solo se lee (append), nunca se guarda.
import bpy, math
from mathutils import Vector
OUT = "C:/Users/usuario/humano_lab/work/r/scale.png"
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v0.blend")
sc = bpy.context.scene
with bpy.data.libraries.load("./art/source/3d/characters/tento_v31_game.blend", link=False) as (src, dst):
    dst.objects = list(src.objects)
tento = [o for o in dst.objects if o is not None]
for o in tento: sc.collection.objects.link(o)
bpy.context.view_layer.update()
meshes = [o for o in tento if o.type == 'MESH']
pts = [o.matrix_world @ v.co for o in meshes for v in o.data.vertices]
mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))); mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
print("[S] tento bbox", tuple(round(c, 3) for c in mn), tuple(round(c, 3) for c in mx), flush=True)
feet = [p for p in pts if p.z < mn.z + 0.06]
fx = sum(p.x for p in feet if p.x > (mn.x + mx.x) / 2) / max(1, len([p for p in feet if p.x > (mn.x + mx.x) / 2]))
fy = min(p.y for p in feet)
hum = [o for o in sc.objects if o not in tento]
for o in hum:
    if o.parent is None: o.location += Vector((fx - 0.02, fy - 0.16, mn.z))
bpy.context.view_layer.update()
sc.render.engine = 'CYCLES'; sc.cycles.samples = 64; sc.cycles.use_denoising = True; sc.cycles.device = 'GPU'
try:
    pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
    for d in pr.devices: d.use = True
except Exception as e: print(e)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.010, 0.014, 0.024, 1)
def light(n, loc, e, col, size, tgt):
    d = bpy.data.lights.new(n, 'AREA'); d.energy = e; d.color = col; d.size = size
    o = bpy.data.objects.new(n, d); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
tg = (fx, fy - 0.1, mn.z + 0.08)
light("key", (fx + 0.9, fy - 0.9, mn.z + 0.5), 60, (1.0, 0.745, 0.525), 0.4, tg)
light("rim", (fx - 1.0, fy + 0.6, mn.z + 0.9), 80, (0.56, 0.67, 0.84), 0.8, tg)
bpy.ops.mesh.primitive_plane_add(size=12, location=(fx, fy, mn.z))
fl = bpy.context.object; m = bpy.data.materials.new("walnut"); m.use_nodes = True
b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.05, 0.028, 0.016, 1); b.inputs["Roughness"].default_value = 0.55
tx = m.node_tree.nodes.new("ShaderNodeTexWave"); tx.inputs["Scale"].default_value = 4; tx.inputs["Distortion"].default_value = 6; tx.inputs["Detail"].default_value = 4
cr = m.node_tree.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.02, 0.011, 0.006, 1); cr.color_ramp.elements[1].color = (0.08, 0.045, 0.024, 1)
m.node_tree.links.new(tx.outputs[0], cr.inputs[0]); m.node_tree.links.new(cr.outputs[0], b.inputs["Base Color"]); fl.data.materials.append(m)
cd = bpy.data.cameras.new("c"); cd.lens = 35; cd.clip_start = 0.002
cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (fx - 0.12, fy - 0.62, mn.z + 0.05)
cam.rotation_euler = (Vector((fx + 0.03, fy - 0.10, mn.z + 0.16)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.resolution_x = 1400; sc.render.resolution_y = 800; sc.render.filepath = OUT; sc.render.image_settings.file_format = 'PNG'
bpy.ops.render.render(write_still=True); print("[S] OK", flush=True)
