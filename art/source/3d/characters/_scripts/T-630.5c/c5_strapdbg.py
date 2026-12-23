# T-630.5c paso 5: reproduce la construccion de tirantes de t5_1_geom sobre v3 y vuelca filas (solo lectura).
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
M = 0.001; V = lambda *a: Vector(a)
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v3.blend")
rig = bpy.data.objects['TinyHuman_body.rig']; rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
O = lambda n: bpy.data.objects[n]
dg = bpy.context.evaluated_depsgraph_get()
SURF = {n: BVHTree.FromObject(O(n), dg) for n in ('outfit_jersey', 'outfit_peto_front', 'outfit_peto_back')}
xs = -11.6; hw = 2.6
for pn in ('outfit_peto_front', 'outfit_peto_back'):
    vs = [v.co / M for v in O(pn).data.vertices if abs(v.co.x / M - xs) < hw + 1.0 and v.co.z / M > 66]
    zt = max(v.z for v in vs); ed = [v.y for v in vs if v.z > zt - 1.2]
    print(pn, "n", len(vs), "zt", round(zt, 2), "y borde", round(min(ed), 2), round(max(ed), 2))
for y in np.arange(-9, 6, 1.0):
    out = []
    for n, b in SURF.items():
        h = b.ray_cast(V(xs * M, float(y) * M, 0.14), V(0, 0, -1), 0.2)
        out.append((n[7:], None if h[0] is None else round(h[0].z / M, 1)))
    print("y", round(float(y), 1), out)
for n in ('outfit_strap_R',):
    co = np.array([v.co[:] for v in O(n).data.vertices]) / M
    for i in np.argsort(co[:, 2])[:10]: print("strap_R vert", i, co[i].round(2).tolist())
