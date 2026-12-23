# render arcilla (sin textura) para ver la forma.
# Uso: -- <blend> <out.png> <obj1,obj2> <x,y,z mm> <dist mm> <dirx,diry,dirz> <res> <rest|pose> [accion]
import bpy, sys
from mathutils import Vector
a = sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.open_mainfile(filepath=a[0]); sc = bpy.context.scene
names = a[2].split(",")
tgt = Vector([float(x)/1000 for x in a[3].split(",")]); dist = float(a[4])/1000
d = Vector([float(x) for x in a[5].split(",")]).normalized()
res = int(a[6]); rig = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
rig.data.pose_position = 'REST' if a[7] == 'rest' else 'POSE'
if len(a) > 8:
    ad = rig.animation_data
    ad.action = bpy.data.actions[a[8]]
    ad.action_slot = ad.action.slots[0]
sc.frame_set(1)
clay = bpy.data.materials.new("clay"); clay.use_nodes = True
b = clay.node_tree.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = (0.5, 0.5, 0.5, 1); b.inputs["Roughness"].default_value = 0.6
for o in bpy.data.objects:
    if o.type == 'MESH':
        if o.name not in names:
            o.hide_render = True
            continue
        o.data.materials.clear(); o.data.materials.append(clay)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.device = 'GPU'
pr = bpy.context.preferences.addons['cycles'].preferences
pr.compute_device_type = 'OPTIX'; pr.get_devices()
for dv in pr.devices:
    dv.use = True
sc.render.resolution_x = res; sc.render.resolution_y = res
sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.06, 0.08, 1)
def light(name, loc, energy, tg):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.size = 0.03
    o = bpy.data.objects.new(name, ld); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (tg-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
light("k", tgt+Vector((0.05, -0.05, 0.05)), 0.25, tgt)
light("r", tgt+Vector((-0.05, 0.03, 0.04)), 0.1, tgt)
cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd)
sc.collection.objects.link(cam); sc.camera = cam; cd.lens = 85; cd.clip_start = 0.0005
cam.location = tgt + d*dist
cam.rotation_euler = (tgt-cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.filepath = a[1]; bpy.ops.render.render(write_still=True)
