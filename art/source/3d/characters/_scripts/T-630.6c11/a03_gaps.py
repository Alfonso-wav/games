# T-630.6c11 a03: SOLO LECTURA. Hueco entre cada rodaja de la barrena (por y local) y la ropa del torso, y con el pantalon/cuerpo.
import sys
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c10")
from c10lib import *
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
rig = ob('TinyHuman_body.rig'); rig.data.pose_position = 'POSE'; bpy.context.view_layer.update()
root = ob('carburo_hand_drill'); inv = root.matrix_world.inverted()
DR = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('carburo_')]
WV = []; LV = []
for o in DR:
    P, T = evm(o); WV += P; LV += [inv @ (p * MM) / MM for p in P]
meshes = [o for o in bpy.data.objects if ismesh(o) and not o.name.startswith(('carburo_', 'c11_', 'c10_', 'hair', 'beard', 'brow'))]
CLOTH = lambda n: n.startswith(('v4_coraza', 'v4_rodete', 'v4_hombrera', 'v4_yugo', 'v4_cinturon', 'v4_diagonal', 'v4_parche', 'v4_grapas', 'v4_correa'))
T1 = tree_of([o for o in meshes if CLOTH(o.name)])[0]
T2 = tree_of([o for o in meshes if o.name.startswith(('v4_', 'outfit', 'TinyHuman_body')) and not o.name.startswith('v4_hebilla')])[0]
for y0 in range(-30, 10, 2):
    S = [WV[i] for i, v in enumerate(LV) if abs(v.y - y0) < 1.3]
    if not S: continue
    g1 = min(T1.find_nearest(p) [3] for p in S); g2 = min(T2.find_nearest(p)[3] for p in S); c = sum((p for p in S), Vector()) / len(S)
    print('[G] y local %3d  z mundo %.1f centro x %.1f y %.1f  hueco torso %.2f  hueco cuerpo+ropa %.2f' % (y0, c.z, c.x, c.y, g1, g2))
