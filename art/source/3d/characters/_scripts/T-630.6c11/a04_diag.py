# T-630.6c11 a04: SOLO LECTURA. Que pieza del deposito atraviesan los soportes y donde (mm).
import sys
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c10")
from c10lib import *
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
rig = ob('TinyHuman_body.rig'); rig.data.pose_position = 'POSE'; bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
def edges_of(o):
    oe = o.evaluated_get(dg); me = oe.to_mesh(); P = [oe.matrix_world @ v.co / MM for v in me.vertices]; E = [(e.vertices[0], e.vertices[1]) for e in me.edges]; oe.to_mesh_clear(); return P, E
for s in [o for o in bpy.data.objects if o.name.startswith('c11_')]:
    P, E = edges_of(s)
    for n in [x.name for x in bpy.data.objects if x.type == 'MESH' and x.name.startswith('c7_gasogeno') and x.name != 'c7_gasogeno_tubo']:
        tr = tree_of([ob(n)])[0]; hits = []
        for i, j in E:
            d = P[j] - P[i]; L = d.length
            if L < 1e-6: continue
            h = tr.ray_cast(P[i] + d / L * 1e-4, d / L, L - 2e-4)
            if h[0] is not None: hits.append((h[0], i, j))
        if hits: print('[H] %s x %s: %d cruces; x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (s.name, n, len(hits), min(h[0].x for h in hits), max(h[0].x for h in hits), min(h[0].y for h in hits), max(h[0].y for h in hits), min(h[0].z for h in hits), max(h[0].z for h in hits)))
