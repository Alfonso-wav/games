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
    print("DBG x", xs)
    for z in range(40, 90, 2):
        f = bvh.ray_cast(V(xs*M, -0.04, z*M), V(0, 1, 0), 0.08); b = bvh.ray_cast(V(xs*M, 0.04, z*M), V(0, -1, 0), 0.08)
        print("DBG z", z, "front", None if f[0] is None else round(f[0].y/M, 1), "back", None if b[0] is None else round(b[0].y/M, 1))
    for y in range(-12, 9, 2):
        t = bvh.ray_cast(V(xs*M, y*M, 0.14), V(0, 0, -1), 0.2)
        print("DBG y", y, "top", None if t[0] is None else round(t[0].z/M, 1))
