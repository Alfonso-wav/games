# T-630.6c16 a03: rejilla rapida Workbench de detalle. blender -b --python a03_views.py -- <blend> <salida.png> <W> <H> <cols> "<vista>;<vista>"
#   vista = tx,ty,tz@dx,dy,dz@ancho_mm[@ocultar1,ocultar2...][@L]   (L: tx.. y dx.. en ejes locales de la barrena; ortografica)
import bpy, sys, os, numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0]); sc = bpy.context.scene; sc.frame_set(1)
OUT, W, H, C = a[1], int(a[2]), int(a[3]), int(a[4]); root = bpy.data.objects['carburo_hand_drill']
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.show_shadows = False
sc.display.render_aa = '8'; sc.render.resolution_x = W; sc.render.resolution_y = H; sc.render.resolution_percentage = 100; sc.render.image_settings.file_format = 'PNG'
sc.view_settings.view_transform = 'Standard'
for m in bpy.data.materials:
    if m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED': c = n.inputs['Base Color'].default_value; m.diffuse_color = [min(1, x * 3.0 + .04) for x in c[:3]] + [1]
cd = bpy.data.cameras.new('q'); cam = bpy.data.objects.new('q', cd); sc.collection.objects.link(cam); sc.camera = cam; cd.type = 'ORTHO'; cd.clip_start = .0001; cd.clip_end = 5
V = a[5].split(';'); R = (len(V) + C - 1) // C; canvas = np.zeros((R * H, C * W, 4), np.float32); canvas[..., 3] = 1
base = {o.name: o.hide_render for o in bpy.data.objects}
for i, v in enumerate(V):
    p = v.split('@'); t = Vector([float(x) for x in p[0].split(',')]) * .001; d = Vector([float(x) for x in p[1].split(',')]).normalized(); hid = p[3].split(',') if len(p) > 3 and p[3] else []
    if 'L' in p[4:]: t = root.matrix_world @ t; d = (root.matrix_world.to_3x3() @ d).normalized()
    for o in bpy.data.objects: o.hide_render = base[o.name] or any(h and o.name.startswith(h) for h in hid) or o.name.startswith('stage_')
    cd.ortho_scale = float(p[2]) * .001; cam.location = t + d * .02; cd.clip_start = .0001
    cam.location = t + d * (float(p[5]) * .001 if len(p) > 5 else .2); cam.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    f = OUT + '.tmp%d.png' % i; sc.render.filepath = f; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(f); px = np.array(im.pixels[:], np.float32).reshape(H, W, 4); r, c = divmod(i, C); canvas[(R - 1 - r) * H:(R - r) * H, c * W:(c + 1) * W] = px; os.remove(f)
im = bpy.data.images.new('s', C * W, R * H); im.pixels = canvas.ravel().tolist(); im.filepath_raw = OUT; im.file_format = 'PNG'; im.save(); print('[D]', OUT)
