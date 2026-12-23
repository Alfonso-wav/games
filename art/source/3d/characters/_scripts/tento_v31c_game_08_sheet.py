# Tento v3.1c - 08 contact sheet of the baked maps + test render of the low mesh with normal+AO under dark lateral light. blender -b tento_v31_game.blend --python this
import bpy, numpy as np, math
from mathutils import Vector
T = './art/source/2d/textures/'; PV = './art/source/3d/_previews/'
names = ['normal', 'ao', 'curv', 'mask', 'mask2']
tiles = []
for n in names:
    im = bpy.data.images.load(T + 'tento_v31_%s.png' % n); w, h = im.size
    a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)[::4, ::4]
    if n != 'normal': a = a  # data maps shown raw
    tiles.append(a)
uvim = bpy.data.images.load('./art/source/3d/_previews/tento_v31_uv.png') if False else None
blank = np.ones_like(tiles[0]) * np.array([0.1, 0.1, 0.1, 1.0], np.float32)
sheet = np.concatenate([np.concatenate([tiles[0], tiles[1], tiles[2]], 1), np.concatenate([tiles[3], tiles[4], blank], 1)], 0)
im = bpy.data.images.new('sheet', sheet.shape[1], sheet.shape[0]); im.pixels.foreach_set(sheet.ravel()); im.filepath_raw = PV + 'tento_v31_bake_sheet.png'; im.file_format = 'PNG'; im.save()
# test render: low mesh + toes with baked normal and AO, dark lateral light
sc = bpy.context.scene; sc.render.engine = 'CYCLES'
pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for d in pr.devices: d.use = (d.type == 'OPTIX')
sc.cycles.device = 'GPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = True
lo = bpy.data.objects['Tento_game']; toes = bpy.data.objects['Tento_toes']; hi = bpy.data.objects['Tento_high']; hi.hide_render = True; hi.hide_set(True)
for m in list(lo.modifiers): lo.modifiers.remove(m)
m = bpy.data.materials.new('tst'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0.35, 0.22, 0.2, 1); b.inputs['Roughness'].default_value = 0.6
tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = bpy.data.images.load(T + 'tento_v31_normal.png'); tn.image.colorspace_settings.name = 'Non-Color'
nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tn.outputs[0], nm.inputs['Color']); nt.links.new(nm.outputs[0], b.inputs['Normal'])
ta = nt.nodes.new('ShaderNodeTexImage'); ta.image = bpy.data.images.load(T + 'tento_v31_ao.png'); ta.image.colorspace_settings.name = 'Non-Color'
mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; mx.inputs[6].default_value = (0.35, 0.22, 0.2, 1)
nt.links.new(ta.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
for ob in (lo, toes): ob.data.materials.clear(); ob.data.materials.append(m)
w = bpy.data.worlds.new('w'); w.use_nodes = True; sc.world = w; w.node_tree.nodes['Background'].inputs[0].default_value = (0.01, 0.012, 0.02, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.3
ld = bpy.data.lights.new('k', 'AREA'); ld.energy = 400; ld.size = 1.2; lk = bpy.data.objects.new('k', ld); sc.collection.objects.link(lk); lk.location = (2.5, -1.2, 1.2); lk.rotation_euler = (Vector((0, 0, 0.8)) - lk.location).to_track_quat('-Z', 'Y').to_euler()
cd = bpy.data.cameras.new('c'); cd.lens = 50; co = bpy.data.objects.new('c', cd); sc.collection.objects.link(co); sc.camera = co
sc.render.resolution_x, sc.render.resolution_y = 900, 1100
for name, loc, tgt in (('front', (-0.6, -4.6, 1.0), (0, 0, 0.72)), ('toes', (0.1, -1.1, 0.35), (-0.05, -0.1, 0.08))):
    co.location = loc; co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = PV + 'tento_v31c_game_' + name + '.png'; bpy.ops.render.render(write_still=True)
