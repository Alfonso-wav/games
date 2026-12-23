# T-630.6c11 a01: SOLO LECTURA. Perfil de la barrena en su sistema local (mm): extension en x y z por rodajas de y.
import sys
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c10")
from c10lib import *
bpy.ops.wm.open_mainfile(filepath=DRILL)
ob('carburo_drill_crank_arm2').animation_data.action = bpy.data.actions['drill_stored']
bpy.context.view_layer.update()
root = ob('carburo_hand_drill'); inv = root.matrix_world.inverted()
parts = [o for o in bpy.data.objects if o.type == 'MESH']
allv = {}
for o in parts:
    P, T = evm(o); L = [inv @ (p * MM) / MM for p in P]; allv[o.name] = L
    print('[D] %-26s tris %4d x(%.1f,%.1f) y(%.1f,%.1f) z(%.1f,%.1f)' % (o.name, len(T), min(v.x for v in L), max(v.x for v in L), min(v.y for v in L), max(v.y for v in L), min(v.z for v in L), max(v.z for v in L)))
V = [v for L in allv.values() for v in L]
y0 = int(min(v.y for v in V)); y1 = int(max(v.y for v in V)) + 1
for y in range(y0, y1, 4):
    S = [v for v in V if y <= v.y < y + 4]
    if S: print('[S] y %4d..%4d  x(%.1f,%.1f) z(%.1f,%.1f)' % (y, y + 4, min(v.x for v in S), max(v.x for v in S), min(v.z for v in S), max(v.z for v in S)))
print('[D] anim', [(o.name, o.animation_data.action.name if o.animation_data and o.animation_data.action else None) for o in bpy.data.objects if o.type == 'MESH' and o.animation_data])
