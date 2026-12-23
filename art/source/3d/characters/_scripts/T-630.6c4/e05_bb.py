# T-630.6c4 e05: cajas de torno, correa y cinturon en REST y POSE desde un .blend
import sys
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c1")
from rlib import *
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0]); rig = bpy.data.objects['TinyHuman_body.rig']
def ev(n):
    o = bpy.data.objects[n]; oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); P = [(oe.matrix_world @ v.co) / MM for v in me.vertices]; oe.to_mesh_clear(); return P
for pose in ('REST', 'POSE'):
    rig.data.pose_position = pose; bpy.context.view_layer.update()
    for n in ('equip_winch', 'v4_correa_torno', 'v4_cinturon'):
        P = ev(n); print("[B]", pose, n, [round(min(p[i] for p in P), 2) for i in range(3)], [round(max(p[i] for p in P), 2) for i in range(3)])
    Pw = [p for p in ev('equip_winch') if p.z > 49]; print("[B]", pose, "torno z>49 verts", len(Pw), "x", round(min(p.x for p in Pw), 2), round(max(p.x for p in Pw), 2), "zmax", round(max(p.z for p in Pw), 2))
rig.data.pose_position = 'REST'; bpy.context.view_layer.update(); P = ev('equip_winch')
for x0 in range(13, 24):
    Q = [p for p in P if x0 <= p.x < x0 + 1 and -5 < p.y < 3]
    if Q: print("[X]", x0, "zmax", round(max(p.z for p in Q), 2), "zmin", round(min(p.z for p in Q), 2), "n", len(Q))
