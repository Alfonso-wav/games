# T-630.6c3 d01: diagnostico visual. Cuerpo en magenta para ver la piel expuesta. Panel suelto por vista, con montaje.
# blender -b --python d01_diag.py -- <blend> <prefijo_salida> [magenta 0/1] [kmul]
import sys, os, json
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c1")
from rlib import *
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
BL, PRE = a[0], a[1]; MG = int(a[2]) if len(a) > 2 else 1; K = float(a[3]) if len(a) > 3 else 1.6
bpy.ops.wm.open_mainfile(filepath=BL)
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith('stage'): o.hide_render = True
if MG:
    m = mat('#FF00FF', 0.6, name='diag_mag'); body = bpy.data.objects['TinyHuman_body']
    for s in body.material_slots: s.material = m
    for n in ('hair_cards', 'beard_strands', 'brow_strands'): bpy.data.objects[n].hide_render = True
W, H = 480, 600
setup_render(64, W, H); stage_studio(K, True); cam = make_cam()
def look(name, tgt, d, dist, lens=85):
    p = PRE + name + ".png"; shoot(cam, p, Vector(tgt) + Vector(d).normalized() * dist, tgt, lens); return p
V = json.loads(a[4]) if len(a) > 4 else None
VIEWS_D = {
    'espalda_hombros': ((0.0, 0.0, 0.0795), (0.0, 1, 0.35), 0.09),
    'hombros_frente': ((0.0, -0.002, 0.0795), (0.0, -1, 0.4), 0.09),
    'espalda_cerca': ((0.0, 0.002, 0.0805), (0.0, 1, 0.35), 0.045),
    'espalda_cerca_izq': ((0.007, 0.002, 0.0795), (0.8, 1, 0.4), 0.04),
    'hombro_der':((-0.012, 0.0, 0.0795), (-1, 0.3, 0.3), 0.07),
    'hombro_izq': ((0.012, 0.0, 0.0795), (1, 0.3, 0.3), 0.07),
    'bota_lado': ((0.011, -0.002, 0.004), (1, 0.0, 0.03), 0.06),
    'bota_punta': ((0.011, -0.01, 0.004), (0.4, -1, 0.1), 0.05),
    'tobillo': ((0.011, -0.002, 0.012), (0.7, -1, 0.15), 0.06),
}
names = list(VIEWS_D) if V is None else V
files = []
for n in names:
    t, d, di = VIEWS_D[n]; files.append(look(n, t, d, di))
print("[D] ok", files)
