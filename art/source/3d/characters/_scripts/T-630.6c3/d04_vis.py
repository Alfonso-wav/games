# T-630.6c3 d04: piel visible desde varias direcciones (rayo del vertice del cuerpo hacia el observador contra la ropa). REST, mm.
# blender -b --python d04_vis.py -- <blend>
import sys
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c1")
from rlib import *
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
rig = bpy.data.objects['TinyHuman_body.rig']; rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
ob = lambda n: bpy.data.objects[n]
body = ob('TinyHuman_body')
cov = [o for o in bpy.data.objects if o.type == 'MESH' and (o.name.startswith('v4_') or o.name.startswith('outfit_')) and o.name not in ('v4_geofono', 'v4_geofono_tubo', 'v4_geofono_oliva', 'v4_geofono_membrana')]
T, _ = bvh_of(cov)
dg = bpy.context.evaluated_depsgraph_get(); oe = body.evaluated_get(dg); me = oe.to_mesh()
DIRS = {'espalda': (0, 1, 0.35), 'frente': (0, -1, 0.4), 'izq': (1, 0.3, 0.3), 'der': (-1, 0.3, 0.3), 'arriba': (0, 0, 1)}
for nm, d in DIRS.items():
    d = Vector(d).normalized(); vis = []
    me.calc_loop_triangles()
    SAMP = []
    for t in me.loop_triangles:
        A, B, C_ = [me.vertices[i].co for i in t.vertices]; n = t.normal
        for w in ((1/3, 1/3, 1/3), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6), (.5, .5, 0), (0, .5, .5), (.5, 0, .5)):
            SAMP.append(((A * w[0] + B * w[1] + C_ * w[2]), n))
    for co, n0 in SAMP:
        p = (oe.matrix_world @ co) / MM; n = (oe.matrix_world.to_3x3() @ n0).normalized()
        if p.z < 58 or p.z > 86 or n.dot(d) < 0.05: continue
        dist, _ = ray(T, p + d * 0.05, d, 60)
        if dist is None: vis.append(p)
    print("[V]", nm, "visibles", len(vis))
    for z0 in range(58, 86, 2):
        Q = [p for p in vis if z0 <= p.z < z0 + 2]
        if Q: print("[V]   z", z0, "n", len(Q), "x", round(min(p.x for p in Q), 1), round(max(p.x for p in Q), 1), "y", round(min(p.y for p in Q), 1), round(max(p.y for p in Q), 1))
