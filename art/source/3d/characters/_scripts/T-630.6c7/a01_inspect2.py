# T-630.6c7 a01: caja REST/POSE de cuerpo/pelo, huesos, pesos de hebilla y tubo del geofono, cabeza (anchura).
# blender -b --python a01_inspect2.py -- <blend>
import sys
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c1")
from rlib import *
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
ob = lambda n: bpy.data.objects[n]; rig = ob('TinyHuman_body.rig'); BONES = {b.name for b in rig.data.bones if b.use_deform}
print('[B] huesos deform', sorted(BONES))
def world(o):
    oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); P = [oe.matrix_world @ v.co / MM for v in me.vertices]; oe.to_mesh_clear(); return P
f1 = lambda p: '(%.1f %.1f %.1f)' % tuple(p)
for pz in ('REST', 'POSE'):
    rig.data.pose_position = pz; bpy.context.view_layer.update()
    for n in ('TinyHuman_body', 'hair_cards', 'v4_hebilla'):
        P = world(ob(n)); print('[X]', pz, n, f1([min(p[i] for p in P) for i in range(3)]), f1([max(p[i] for p in P) for i in range(3)]))
    h = rig.pose.bones['head']; print('[X]', pz, 'head bone head', f1(rig.matrix_world @ h.head / MM), 'tail', f1(rig.matrix_world @ h.tail / MM))
    P = [p for p in world(ob('TinyHuman_body')) if p.z > 88]; print('[X]', pz, 'cabeza z>88 caja', f1([min(p[i] for p in P) for i in range(3)]), f1([max(p[i] for p in P) for i in range(3)]))
for n in ('v4_hebilla', 'v4_geofono_tubo', 'v4_cinturon'):
    o = ob(n); cnt = {}; low = 0; sums = []
    for v in o.data.vertices:
        g = {o.vertex_groups[q.group].name: q.weight for q in v.groups if q.weight > 0}
        for k in g: cnt[k] = cnt.get(k, 0) + 1
        s = sum(x for k, x in g.items() if k in BONES); sums.append(s); low += s < 0.99
    print('[W]', n, 'verts', len(o.data.vertices), 'suma<0.99:', low, 'min suma', round(min(sums), 3), 'grupos', cnt, 'mods', [m.type for m in o.modifiers])
o = ob('v4_geofono_tubo'); bad = [v.index for v in o.data.vertices if sum(q.weight for q in v.groups if o.vertex_groups[q.group].name in BONES) < 0.99]
print('[W] ejemplo malos', [(i, {o.vertex_groups[q.group].name: round(q.weight, 2) for q in o.data.vertices[i].groups}) for i in bad[:5]])
