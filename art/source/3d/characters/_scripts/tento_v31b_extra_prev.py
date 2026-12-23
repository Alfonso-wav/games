# tento_v31b_extra_prev.py - T-037.A11b / Bruno. Previews (Cycles, dark lateral light) of the extras merged in memory onto the rig.
# blender -b tento_v31_game_rig_b.blend --python this -- <out_prefix> <views csv> [noextra]      (the rig blend is NOT saved)
import bpy, sys, time, math
from mathutils import Vector
D = './art/source/3d/characters'
a = sys.argv[sys.argv.index('--') + 1:]; pre = a[0]; views = a[1].split(','); noextra = len(a) > 2 and a[2] == 'noextra'
sys.argv = [sys.argv[0], '--', 'Tento_rig', D + '/tento_v31b_props.blend']
exec(open(D + '/_scripts/tento_v31_props_merge.py', encoding='utf-8').read())
if not noextra:
    sys.argv = [sys.argv[0], '--', 'Tento_rig', D + '/tento_v31b_props_extra.blend']
    exec(open(D + '/_scripts/tento_v31b_extra_merge.py', encoding='utf-8').read())
sc = bpy.context.scene; sc.render.engine = 'CYCLES'
pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for d in pr.devices: d.use = (d.type == 'OPTIX')
sc.cycles.device = 'GPU'; sc.cycles.samples = 96; sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'Filmic' if 'Filmic' in bpy.types.ColorManagedViewSettings.bl_rna.properties['view_transform'].enum_items.keys() else 'Standard'
bm = bpy.data.materials.new('body_proxy'); bm.use_nodes = True; b = bm.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0.09, 0.08, 0.075, 1); b.inputs['Roughness'].default_value = 0.85
for n in ('Tento_game', 'Tento_toes'):
    o = bpy.data.objects[n]; o.data.materials.clear(); o.data.materials.append(bm)
bpy.data.objects['Tento_high'].hide_render = True
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.012, 0.015, 0.022, 1); bg.inputs[1].default_value = 1.0
def light(name, loc, tgt, energy, col, size):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.color = col; ld.size = size; o = bpy.data.objects.new(name, ld); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
key = light('key', (2.0, -2.2, 1.8), (0, -0.4, 0.9), 70, (1.0, 0.78, 0.55), 0.8); light('rim', (-1.8, 1.0, 1.7), (0, -0.4, 0.9), 70, (0.5, 0.65, 1.0), 1.0); light('fill', (-1.5, -2.0, 0.8), (0, -0.4, 0.9), 5, (0.5, 0.6, 0.9), 1.5)
cd = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cd); sc.collection.objects.link(co); sc.camera = co
sc.render.resolution_x, sc.render.resolution_y = 1000, 1000
V = {'whisk_front': ((0.15, -1.55, 1.05), (0, -0.7, 1.03), 50), 'whisk_side': ((1.0, -0.75, 1.05), (0, -0.65, 1.03), 50), 'whisk_q34': ((0.55, -1.25, 1.2), (0, -0.62, 1.03), 50),
     'whisk_top': ((0.1, -0.95, 1.7), (0, -0.62, 1.02), 50), 'head_q34': ((0.9, -1.6, 1.3), (0, -0.4, 1.05), 45),
     'clod_palm': ((0.2, -1.0, 0.7), (0.4, -0.16, 0.68), 55), 'clod_side': ((1.15, -0.2, 0.65), (0.42, -0.16, 0.68), 55), 'clod_back': ((0.95, 0.5, 0.75), (0.42, -0.16, 0.68), 55),
     'clod_right': ((-0.2, -1.0, 0.7), (-0.4, -0.16, 0.68), 55), 'clod_right_side': ((-1.15, -0.2, 0.65), (-0.42, -0.16, 0.68), 55), 'q34': ((2.7, -3.0, 1.15), (0, 0.05, 0.72), 40), 'front': ((0.4, -4.2, 0.9), (0, 0, 0.72), 40)}
for name in views:
    loc, tgt, lens = V[name]; co.location = loc; cd.lens = lens; co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = '%s_%s.png' % (pre, name); t = time.time(); bpy.ops.render.render(write_still=True); print('RENDER', name, round(time.time() - t, 1))
