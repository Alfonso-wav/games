"""Vista del ojo/mejilla de orox_v3.blend (luz lateral rasante). args: salida.png [blend]"""
import bpy, sys
from mathutils import Vector
a = sys.argv[sys.argv.index("--")+1:]
OUT = a[0]; BL = a[1] if len(a) > 1 else "./art/source/3d/characters/orox_v3.blend"
bpy.ops.wm.open_mainfile(filepath=BL)
sc = bpy.context.scene
for o in list(bpy.data.objects):
    if o.type in ("LIGHT", "CAMERA"): bpy.data.objects.remove(o)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = False
sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.02, .02, .025, 1); sc.world = w
def light(loc, e):
    l = bpy.data.lights.new("l", 'AREA'); l.energy = e; l.size = .3
    o = bpy.data.objects.new("l", l); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector((0, -.3, 1.15)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
light((1.0, -.6, 1.3), 90); light((-.6, -.8, 1.45), 30)
cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam
cd.lens = 85
cam.location = (.35, -.9, 1.18); cam.rotation_euler = (Vector((.04, -.3, 1.15)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.resolution_x = sc.render.resolution_y = 640
sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
