# T-630.6c10 a03: busca la colocacion guardada de la barrena (SOLO escena en memoria, no guarda).
# blender -b --python a03_search.py -- <carburo.blend>
import sys, itertools
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c10")
from c10lib import *
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
rig = ob('TinyHuman_body.rig'); rig.data.pose_position = 'POSE'; bpy.context.view_layer.update()
CL = lambda n: n.startswith(('v4_', 'outfit')) or n in ('TinyHuman_body', 'hair_cards', 'beard_strands', 'brow_strands')
meshes = [o for o in bpy.data.objects if ismesh(o)]
GR = {'cuerpo+ropa': [o for o in meshes if CL(o.name)],
      'deposito+tubo': [o for o in meshes if o.name.startswith('c7_gasogeno')],
      'cartuchos': [o for o in meshes if o.name.startswith('c7_cartuchos')],
      'casco': [o for o in meshes if o.name.startswith(('c7_casco', 'c7_lampara', 'c7_banda', 'c7_barbuquejo'))]}
TR = {k: tree_of(v)[0] for k, v in GR.items()}
root, parts = load_drill()
dr = ob('carburo_drill_crank_arm2'); dr.animation_data.action = bpy.data.actions['drill_stored']; bpy.context.view_layer.update()
pm = [o for o in parts if o.type == 'MESH']
inv = root.matrix_world.inverted(); LV = []
for o in pm:
    P, T = evm(o); LV += [inv @ (p * MM) for p in P]
print('verts drill', len(LV), 'bbox local mm', [round(min(v[i] for v in LV) / MM, 1) for i in range(3)], [round(max(v[i] for v in LV) / MM, 1) for i in range(3)])
HOMB_TOP = 85.6
def evalc(opt, xc, yax, tilt_axis, tilt, zc=68.0):
    M = stored_matrix(opt, (xc, yax, zc), tilt_axis, tilt); W = [M @ v / MM for v in LV]
    return W
def score(W):
    d = {}
    for k, T in TR.items():
        m = 1e9
        for p in W:
            r = T.find_nearest(p)
            if r[0] is not None and r[3] < m: m = r[3]
        d[k] = m
    return d
res = []
for opt in ('A', 'B'):
    for tax, tilt in (('Y', 15), ('Y', -15), ('X', 15), ('X', -15)):
        for xc in (-14, -12, -10):
            W0 = evalc(opt, xc, 14, tax, tilt)
            ztop = max(p.z for p in W0); zc = 68.0 + (99.0 - ztop)
            for yax in [y * 0.5 for y in range(14, 40)]:
                W = evalc(opt, xc, yax, tax, tilt, zc); d = score(W)
                if d['cuerpo+ropa'] >= 0.4: break
            ex = [(min(p[i] for p in W), max(p[i] for p in W)) for i in range(3)]
            print('%s tilt %s%+d xc %5.1f yax %5.1f zc %5.1f | dist body %.2f tank %.2f cart %.2f casco %.2f | x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (opt, tax, tilt, xc, yax, zc, d['cuerpo+ropa'], d['deposito+tubo'], d['cartuchos'], d['casco'], ex[0][0], ex[0][1], ex[1][0], ex[1][1], ex[2][0], ex[2][1]), flush=True)
