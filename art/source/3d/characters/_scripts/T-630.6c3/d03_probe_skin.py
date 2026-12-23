# T-630.6c3 d03: piel expuesta del torso: vertices del cuerpo sin ropa encima (rayo por la normal), por grupo y z. REST, mm.
import sys
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c1")
from rlib import *
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v4_common.blend")
rig = bpy.data.objects['TinyHuman_body.rig']; rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
ob = lambda n: bpy.data.objects[n]
body = ob('TinyHuman_body')
T, _ = bvh_of([ob(n) for n in ('v4_coraza', 'v4_mangas', 'v4_rodete', 'v4_hombrera', 'outfit_trousers')])
dg = bpy.context.evaluated_depsgraph_get(); oe = body.evaluated_get(dg); me = oe.to_mesh()
me.calc_normals() if hasattr(me, 'calc_normals') else None
unc = []
for v in me.vertices:
    p = (oe.matrix_world @ v.co) / MM; n = (oe.matrix_world.to_3x3() @ v.normal).normalized()
    if p.z < 55 or p.z > 100: continue
    dist, pt = ray(T, p + n * 0.05, n, 4.0)
    if dist is None:
        g = max(v.groups, key=lambda g: g.weight) if len(v.groups) else None
        unc.append((p, body.vertex_groups[g.group].name if g else ''))
print("[S] uncovered", len(unc))
from collections import Counter
print("[S] groups", Counter(g for _, g in unc).most_common())
for z0 in range(55, 100, 3):
    Q = [p for p, g in unc if z0 <= p.z < z0 + 3]
    if Q: print("[S] z", z0, "n", len(Q), "x", round(min(p.x for p in Q), 1), round(max(p.x for p in Q), 1), "y", round(min(p.y for p in Q), 1), round(max(p.y for p in Q), 1))
for n in ('v4_coraza', 'v4_mangas', 'v4_rodete', 'v4_hombrera'):
    dgo = ob(n).evaluated_get(dg); m2 = dgo.to_mesh(); Z = [(dgo.matrix_world @ v.co).z / MM for v in m2.vertices]
    X = [(dgo.matrix_world @ v.co).x / MM for v in m2.vertices]
    print("[S]", n, "z", round(min(Z), 1), round(max(Z), 1), "x", round(min(X), 1), round(max(X), 1))
for b in ('neck_01', 'spine_03', 'clavicle_l', 'upperarm_l', 'head'):
    pb = rig.pose.bones.get(b)
    if pb: print("[B]", b, [round(x, 1) for x in (rig.matrix_world @ pb.head) / MM], [round(x, 1) for x in (rig.matrix_world @ pb.tail) / MM])
# grosor de la coraza (distancia al cuerpo): muestra
