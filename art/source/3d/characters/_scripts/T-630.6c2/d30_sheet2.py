# T-630.6c2 d30: hoja de contacto unica 3x3 (frente, espalda, 3/4, bufanda+cuello izq, botas+tobillo, cinturon, parche+grapas, muslos, retrato).
# blender -b --python d30_sheet2.py -- <salida.png> [kmul]
import sys, os, json
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c1")
from rlib import *
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
OUTP = a[0]; K = float(a[1]) if len(a) > 1 else 0.8
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v4_common.blend")
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith('stage'): o.hide_render = True
W, H = 480, 600
setup_render(96, W, H); stage_studio(K, True); cam = make_cam()
tmp = "C:/tmp/c2/panel_"
def look(name, tgt, d, dist, lens=85):
    shoot(cam, tmp + name + ".png", Vector(tgt) + Vector(d).normalized() * dist, tgt, lens); return tmp + name + ".png"
FB = (0.0, 0.0, 0.0495)
pa = bpy.data.objects['v4_parche']; bb = [pa.matrix_world @ Vector(c) for c in pa.bound_box]
pc = sum(bb, Vector()) / 8; hd = Vector((pc.x, pc.y - 0.0003, 0)).normalized()
files = [
    look('front', FB, (0.0, -1, 0.06), 0.285),
    look('back', FB, (0.0, 1, 0.06), 0.285),
    look('tres_cuartos', FB, (0.65, -1, 0.12), 0.285),
    look('bufanda_cuello_izq', (0.0008, -0.0008, 0.0835), (1, -0.45, 0.1), 0.06),
    look('botas_tobillo', (0.011, -0.002, 0.0085), (0.7, -1, 0.25), 0.07),
    look('cinturon', (0.0, -0.011, 0.0485), (0.12, -1, 0.1), 0.085),
    look('parche_grapas', (pc.x, pc.y, pc.z), (hd.x, hd.y, 0.12), 0.085),
    look('muslos', (0.0, -0.005, 0.030), (0.35, -1, 0.1), 0.075),
    look('retrato', (0.0, -0.003, 0.0905), (0.3, -1, 0.05), 0.07),
]
# montaje 3x3 con numpy
canvas = np.zeros((H * 3, W * 3, 4), dtype=np.float32)
for i, f in enumerate(files):
    im = bpy.data.images.load(f); w, h = im.size; px = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)
    r, c = divmod(i, 3); y0 = (2 - r) * H; canvas[y0:y0 + H, c * W:(c + 1) * W] = px
out = bpy.data.images.new("sheet", W * 3, H * 3, alpha=False); out.pixels = canvas.ravel().tolist()
out.filepath_raw = OUTP; out.file_format = 'PNG'; out.save()
print("[D] hoja", OUTP, W * 3, H * 3)
