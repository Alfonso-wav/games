# tento_v31_props_prev.py - T-037.A11 / Bruno. Cycles previews (dark, lateral light) of tento_v31_props.blend.
# blender -b tento_v31_props.blend --python this -- <out_prefix> <views csv> [pose]
import bpy, sys, math, time
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; pre = a[0]; views = a[1].split(','); pose = len(a) > 2 and a[2] == 'pose'
sc = bpy.context.scene; sc.render.engine = 'CYCLES'
pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for d in pr.devices: d.use = (d.type == 'OPTIX')
sc.cycles.device = 'GPU'; sc.cycles.samples = 64; sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'Filmic' if 'Filmic' in bpy.types.ColorManagedViewSettings.bl_rna.properties['view_transform'].enum_items.keys() else 'Standard'
sc.view_settings.look = 'None'
rig = bpy.data.objects['Tento_rig']
bm = bpy.data.materials.new('body_proxy'); bm.use_nodes = True; b = bm.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0.05, 0.045, 0.045, 1); b.inputs['Roughness'].default_value = 0.85
for n in ('Tento_game', 'Tento_toes'):
    o = bpy.data.objects[n]; o.data.materials.clear(); o.data.materials.append(bm)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.012, 0.015, 0.022, 1); bg.inputs[1].default_value = 1.0
def light(name, loc, tgt, energy, col, size):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.color = col; ld.size = size; o = bpy.data.objects.new(name, ld); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
key = light('key', (2.2, -1.2, 1.9), (0, 0, 0.8), 110, (1.0, 0.78, 0.55), 0.8); light('rim', (-1.8, 2.0, 1.6), (0, 0, 0.9), 90, (0.5, 0.65, 1.0), 1.0); light('fill', (-2.0, -2.0, 0.6), (0, 0, 0.8), 6, (0.5, 0.6, 0.9), 1.5)
if pose:
    for n, ax, deg in (('lid.L', 1, -42), ('lid.R', 1, 42), ('stick', 0, 28), ('flag_1', 2, 35), ('flag_3', 2, -30), ('quiver', 0, 7)):
        pb = rig.pose.bones[n]; pb.rotation_mode = 'XYZ'; e = [0, 0, 0]; e[ax] = math.radians(deg); pb.rotation_euler = e
    bpy.context.view_layer.update()
cd = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cd); sc.collection.objects.link(co); sc.camera = co
sc.render.resolution_x, sc.render.resolution_y = 1000, 1250
V = {'q34': ((2.7, -3.0, 1.15), (0, 0.05, 0.72), 40), 'back': ((-1.7, 3.0, 1.2), (0, 0.2, 0.8), 40), 'leg': ((1.5, -1.0, 0.42), (0.2, 0.15, 0.28), 50), 'stick': ((-1.0, -1.4, 0.45), (-0.45, -0.2, 0.3), 50),
     'head': ((0.55, -1.3, 1.22), (0, -0.4, 1.1), 55), 'hand': ((-0.2, -1.1, 0.8), (0.4, -0.15, 0.68), 55), 'front': ((0.4, -4.2, 0.9), (0, 0, 0.72), 40), 'tube': ((-1.5, 2.2, 1.3), (-0.03, 0.46, 1.0), 55), 'harness': ((0.9, -1.8, 0.95), (0, -0.2, 0.85), 50)}
for name in views:
    loc, tgt, lens = V[name]; co.location = loc; cd.lens = lens; co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = '%s_%s.png' % (pre, name); t = time.time(); bpy.ops.render.render(write_still=True); print('RENDER', name, round(time.time() - t, 1))
