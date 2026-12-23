# T-630.6c1 d21: donde penetran cinturon, diagonal, tiras y botas; nombres de grupos del pie
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from rlib import *
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v4_common.blend")
ob = lambda n: bpy.data.objects[n]
rig = ob('TinyHuman_body.rig'); body = ob('TinyHuman_body')
print("[P] grupos pie", [g.name for g in body.vertex_groups if any(k in g.name for k in ('foot', 'ball', 'toe'))])
zz = [(body.matrix_world @ v.co).z / MM for v in body.data.vertices]
print("[P] body z min", round(min(zz), 2), "loc", tuple(body.location), "rig loc", tuple(rig.location))
PAIRS = {'v4_cinturon': ['v4_coraza', 'outfit_trousers'], 'v4_diagonal': ['v4_coraza'], 'v4_rodilleras_tiras': ['outfit_trousers', 'v4_cana_botas'], 'v4_hombrera': ['v4_mangas', 'TinyHuman_body'], 'outfit_boots': ['outfit_soles']}
def signed(tree, p):
    r = tree.find_nearest(p)
    if r[0] is None: return 99.0
    return (1.0 if (p - r[0]).dot(r[1]) >= 0 else -1.0) * r[3] / MM
for pose in ('REST', 'POSE'):
    rig.data.pose_position = pose; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    for n, tg in PAIRS.items():
        trees = [BVHTree.FromObject(ob(t), dg) for t in tg]
        oe = ob(n).evaluated_get(dg); me = oe.to_mesh()
        bad = []
        for v in me.vertices:
            p = oe.matrix_world @ v.co
            d = min(signed(T_, p) for T_ in trees)
            if d < -0.6: bad.append((round(d, 1), tuple(round(c / MM, 1) for c in p)))
        oe.to_mesh_clear()
        print("[P]", pose, n, "verts < -0.6:", len(bad), bad[:6])
