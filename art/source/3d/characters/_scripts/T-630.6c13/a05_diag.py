# T-630.6c13 a05: SOLO LECTURA. Que pieza atraviesa a que (c13_* contra el resto del equipo y la ropa) y donde (mm). Aristas en los dos sentidos.
import sys
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c10")
from c10lib import *
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
rig = ob('TinyHuman_body.rig'); rig.data.pose_position = 'POSE'; bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
def edges_of(o):
    oe = o.evaluated_get(dg); me = oe.to_mesh(); P = [oe.matrix_world @ v.co / MM for v in me.vertices]; E = [(e.vertices[0], e.vertices[1]) for e in me.edges]; oe.to_mesh_clear(); return P, E
def hits(A, tB):
    P, E = edges_of(A); out = []
    for i, j in E:
        d = P[j] - P[i]; L = d.length
        if L < 1e-6: continue
        h = tB.ray_cast(P[i] + d / L * 1e-4, d / L, L - 2e-4)
        if h[0] is not None: out.append(h[0])
    return out
PREF = sys.argv[sys.argv.index('--') + 2] if len(sys.argv) > sys.argv.index('--') + 2 else 'c13_'
SUP = [o for o in bpy.data.objects if ismesh(o) and o.name.startswith(PREF)]
OTH = [o for o in bpy.data.objects if ismesh(o) and not o.name.startswith(PREF) and o.name not in ('hair_cards_full', 'hair_cards', 'beard_strands', 'brow_strands')]
for s in SUP:
    for t in OTH:
        tt = tree_of([t])[0]; h1 = hits(s, tt); h2 = hits(t, tree_of([s])[0]) if h1 or True else []
        # h2 solo si cajas se solapan (barato)
        if h1 or h2:
            H = h1 + h2; print('[H] %-14s x %-24s %2d+%2d  x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (s.name, t.name, len(h1), len(h2), min(h.x for h in H), max(h.x for h in H), min(h.y for h in H), max(h.y for h in H), min(h.z for h in H), max(h.z for h in H)))
