# Workbench preview of Tento_game: blender -b file --python this -- <out_prefix> [wire|checker|attr:<name>]   views: front, q34, side, head
import bpy, sys, math
from mathutils import Vector
a = sys.argv[sys.argv.index('--')+1:]; pre = a[0]; mode = a[1] if len(a) > 1 else 'wire'
sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'
lo = bpy.data.objects['Tento_game']
for ob in bpy.data.objects:
    if ob is not lo: ob.hide_render = True; ob.hide_viewport = True
sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'SINGLE'; sh.single_color = (0.55, 0.55, 0.57); sh.show_cavity = False
sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); sc.world = w; w.color = (0.9, 0.9, 0.92)
if mode == 'wire':
    # wire only (thin strips) over a pale clay copy, single colour so Workbench does not turn it black
    sh.color_type = 'OBJECT'; sh.light = 'FLAT'
    lo.color = (0.80, 0.80, 0.82, 1)
    wf = lo.copy(); wf.data = lo.data; bpy.context.scene.collection.objects.link(wf); wf.color = (0.05, 0.05, 0.07, 1)
    m = wf.modifiers.new('wf', 'WIREFRAME'); m.thickness = 0.0012; m.use_replace = True; m.offset = 1.0
elif mode == 'clay':
    pass
elif mode == 'checker':
    img = bpy.data.images.new('chk', 1024, 1024); import numpy as np
    px = np.zeros((1024, 1024, 4), np.float32); px[..., 3] = 1
    y, x = np.mgrid[0:1024, 0:1024]; c = (((x // 64) + (y // 64)) % 2).astype(np.float32) * 0.7 + 0.15; px[..., 0] = c; px[..., 1] = c; px[..., 2] = c
    px[..., 0][(x // 64 == 0) & (y // 64 == 0)] = 0.9; px[..., 1][(x // 64 == 0) & (y // 64 == 0)] = 0.1
    img.pixels = px.ravel(); img.update()
    mt = bpy.data.materials.new('chk'); mt.use_nodes = True; nt = mt.node_tree; tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img
    nt.links.new(tx.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color'])
    lo.data.materials.clear(); lo.data.materials.append(mt); sh.color_type = 'TEXTURE'; sh.light = 'FLAT'
elif mode.startswith('attr:'):
    mt = bpy.data.materials.new('at'); mt.use_nodes = True; nt = mt.node_tree
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = mode[5:]; nt.links.new(at.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color'])
    lo.data.materials.clear(); lo.data.materials.append(mt); sh.color_type = 'MATERIAL'; sh.light = 'FLAT'
    # workbench needs diffuse_color: bake-free path -> use vertex colour display
    sh.color_type = 'VERTEX'; sh.light = 'FLAT'
    for ca in lo.data.color_attributes: pass
    lo.data.color_attributes.active_color = lo.data.color_attributes[mode[5:]]
cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = 1.9
co = bpy.data.objects.new('c', cd); sc.collection.objects.link(co); sc.camera = co
sc.render.resolution_x, sc.render.resolution_y = 900, 1100
for name, loc, tgt, sc_ in (('armF', (0.3, -4, 0.85), (0.3, 0, 0.85), 0.75), ('armQ', (2.8, -2.8, 1.5), (0.3, -0.1, 0.85), 0.75), ('armT', (0.3, -0.1, 4.5), (0.3, -0.1, 0.85), 0.75)):
    cd.ortho_scale = sc_; co.location = loc; co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y' if name != 'armT' else 'X').to_euler()
    sc.render.filepath = pre + '_' + name + '.png'; bpy.ops.render.render(write_still=True)
