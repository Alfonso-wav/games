# depuracion: donde acierta el rayo radial en el plano x = const (T-630.5d)
import bpy, bmesh, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
M = 0.001; V = lambda *a: Vector(a)
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v3c.blend")
rig = bpy.data.objects['TinyHuman_body.rig']; rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get(); bmU = bmesh.new()
for n in ('outfit_jersey', 'outfit_peto_front', 'outfit_peto_back'):
    o = bpy.data.objects[n]; me = o.evaluated_get(dg).to_mesh(); me.transform(o.matrix_world); bmU.from_mesh(me); o.evaluated_get(dg).to_mesh_clear()
bvh = BVHTree.FromBMesh(bmU)
for xs in (-11.7, 11.5):
    for yc, zc in ((-1.5, 68.0), (-1.5, 62.0)):
        res = []
        for a in range(0, 181, 6):
            d = V(0, math.cos(math.radians(a)), math.sin(math.radians(a))); c = V(xs * M, yc * M, zc * M)
            h = bvh.ray_cast(c + d * 0.04, -d, 0.04)
            res.append((a, None if h[0] is None else (round(h[0].y / M, 1), round(h[0].z / M, 1))))
        print("DBG", xs, yc, zc, res)
