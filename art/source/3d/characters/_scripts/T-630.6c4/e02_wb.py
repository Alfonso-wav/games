# T-630.6c4 e02: vistas rapidas en Workbench (color por objeto) para entender la geometria. No cuentan como hoja.
# blender -b --python e02_wb.py -- <blend> <salida.png> <pose|rest> <ocultar,separados,por,coma|-> <vista1;vista2...>
# vista = nombre:tx,ty,tz:dx,dy,dz:dist  (mm para el objetivo, m para la distancia)
import sys, math, colorsys
import bpy
from mathutils import Vector
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
rig = bpy.data.objects['TinyHuman_body.rig']; rig.data.pose_position = 'POSE' if a[2] == 'pose' else 'REST'; bpy.context.view_layer.update()
hide = [] if a[3] == '-' else a[3].replace('!', '!,', 1).split(',') if a[3].startswith('!') else a[3].split(',')
sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'OBJECT'; sh.show_cavity = False
try: sc.view_settings.view_transform = 'Standard'
except Exception: pass
W, H = 600, 600
sc.render.resolution_x = W; sc.render.resolution_y = H; sc.render.image_settings.file_format = 'PNG'
meshes = [o for o in bpy.data.objects if o.type == 'MESH' and not o.name.startswith('stage') and o.name != 'hair_cards']
for i, o in enumerate(sorted(meshes, key=lambda o: o.name)):
    r, g, b = colorsys.hsv_to_rgb((i * 0.137) % 1.0, 0.65, 0.95); o.color = (r, g, b, 1)
    o.hide_render = (not any(o.name.startswith(h) for h in hide[1:])) if (hide and hide[0] == '!') else any(o.name.startswith(h) for h in hide)
bpy.data.objects['hair_cards'].hide_render = True
cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam; cd.clip_start = 0.0005; cd.clip_end = 60; cd.lens = 85
views = a[4].split(';'); imgs = []
for i, v in enumerate(views):
    nm, t, d, dist = v.split(':'); t = Vector([float(x) * 0.001 for x in t.split(',')]); d = Vector([float(x) for x in d.split(',')]).normalized()
    cam.location = t + d * float(dist); cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()
    p = "C:/tmp/c4/wb_%d.png" % i; sc.render.filepath = p; bpy.ops.render.render(write_still=True); imgs.append(p)
n = len(imgs); cols = min(n, 3); rows = (n + cols - 1) // cols
canvas = np.zeros((H * rows, W * cols, 4), dtype=np.float32)
for i, f in enumerate(imgs):
    im = bpy.data.images.load(f); px = np.array(im.pixels[:], dtype=np.float32).reshape(H, W, 4); r, c = divmod(i, cols); y0 = (rows - 1 - r) * H; canvas[y0:y0 + H, c * W:(c + 1) * W] = px
out = bpy.data.images.new("sheet", W * cols, H * rows, alpha=False); out.pixels = canvas.ravel().tolist(); out.filepath_raw = a[1]; out.file_format = 'PNG'; out.save()
print("[W] ok", a[1])
