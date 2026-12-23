# T-630.6c3 d30: hoja de contacto unica 3x3 (frente, espalda, 3/4, hombros por detras, bufanda, bota de lado a ras de suelo, puño, rodillera con tobillo, torno).
# blender -b --python d30_sheet3.py -- <salida.png> [kmul]
import sys, os, json
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c1")
from rlib import *
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
OUTP = a[0]; K = float(a[1]) if len(a) > 1 else 1.25
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v4_common.blend")
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith('stage'): o.hide_render = True
W, H = 480, 600
setup_render(96, W, H); stage_studio(K, True); cam = make_cam()
for o in bpy.data.objects:
    if o.name == 'stage_floor': o.location.z = -0.00125; o.hide_render = False   # el suelo a ras de la suela (base a -1,22 mm)
tmp = "C:/tmp/c3/panel_"
def look(name, tgt, d, dist, lens=85):
    shoot(cam, tmp + name + ".png", Vector(tgt) + Vector(d).normalized() * dist, tgt, lens); return tmp + name + ".png"
def bbc(name, side=None):
    o = bpy.data.objects[name]; dg = bpy.context.evaluated_depsgraph_get(); oe = o.evaluated_get(dg); me = oe.to_mesh()
    P = [oe.matrix_world @ v.co for v in me.vertices]
    if side: P = [p for p in P if (p.x > 0) == (side > 0)] or P
    return sum(P, Vector()) / len(P)
FB = (0.0, 0.0, 0.0495)
cf = bbc('v4_ataduras_mangas', 1); cw = bbc('equip_winch')
hw = Vector((cw.x, cw.y, 0)).normalized() if abs(cw.x) + abs(cw.y) > 1e-6 else Vector((0, -1, 0))
files = [
    look('front', FB, (0.0, -1, 0.06), 0.30),
    look('back', FB, (0.0, 1, 0.06), 0.30),
    look('tres_cuartos', FB, (0.65, -1, 0.12), 0.30),
    look('hombros_atras', (0.0, 0.0, 0.0795), (0.0, 1, 0.35), 0.09),
    look('bufanda', (0.0008, -0.0008, 0.0835), (1, -0.45, 0.1), 0.06),
    look('bota_lado', (0.011, -0.002, 0.0045), (1, 0.0, 0.01), 0.06),
    look('puno', (cf.x, cf.y, cf.z), (0.8, -0.6, 0.15), 0.06),
    look('rodillera_tobillo', (0.011, -0.010, 0.0205), (0.5, -1, 0.1), 0.095),
    look('torno', (cw.x, cw.y, cw.z), (hw.x, hw.y, 0.15), 0.085),
]
canvas = np.zeros((H * 3, W * 3, 4), dtype=np.float32)
for i, f in enumerate(files):
    im = bpy.data.images.load(f); w, h = im.size; px = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)
    r, c = divmod(i, 3); y0 = (2 - r) * H; canvas[y0:y0 + H, c * W:(c + 1) * W] = px
out = bpy.data.images.new("sheet", W * 3, H * 3, alpha=False); out.pixels = canvas.ravel().tolist()
out.filepath_raw = OUTP; out.file_format = 'PNG'; out.save()
print("[D] hoja", OUTP, W * 3, H * 3, "puno", [round(x, 4) for x in cf], "torno", [round(x, 4) for x in cw])
