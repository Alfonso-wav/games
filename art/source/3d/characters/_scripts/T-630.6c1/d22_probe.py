# T-630.6c1 d22: que hay a x=11, y=-2.7, z=44.8 (cinturon penetra 10 mm) y pies del cuerpo
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from rlib import *
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v4_common.blend")
ob = lambda n: bpy.data.objects[n]
rig = ob('TinyHuman_body.rig'); body = ob('TinyHuman_body')
rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
for n in ('v4_coraza', 'outfit_trousers', 'TinyHuman_body', 'v4_cinturon'):
    T = BVHTree.FromObject(ob(n), dg)
    for z in (44.8, 48.5, 52.0):
        hits = []; o = Vector((40 * MM, -2.7 * MM, z * MM)); d = Vector((-1, 0, 0)); pos = o
        for _ in range(6):
            h = T.ray_cast(pos, d)
            if h[0] is None: break
            hits.append(round(h[0].x / MM, 1)); pos = h[0] + d * 1e-6
        print("[Q]", n, "z", z, "hits x", hits)
from collections import Counter
cn = Counter()
for v in body.data.vertices:
    if (body.matrix_world @ v.co).z < 6 * MM:
        cn[tuple(sorted(body.vertex_groups[g.group].name for g in v.groups if g.weight > 0.2))] += 1
print("[Q] grupos de vertices z<6:", cn.most_common(6), "n verts", len(body.data.vertices))
foot = [v for v in body.data.vertices if len(v.groups) and any(k in body.vertex_groups[max(v.groups, key=lambda g: g.weight).group].name for k in ('foot', 'ball', 'toe'))]
print("[Q] pies", len(foot), "z", round(min((body.matrix_world @ v.co).z for v in foot) / MM, 2) if foot else None, round(max((body.matrix_world @ v.co).z for v in foot) / MM, 2) if foot else None)
