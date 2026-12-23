# T-630.5b: diagnostico del tajo oscuro del peto: perfil de la malla en esa zona y color de textura en las UV de esos poligonos.
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v3b.blend")
rig = bpy.data.objects['TinyHuman_body.rig']; rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
o = bpy.data.objects['outfit_peto_front']; me = o.data; uv = me.uv_layers.active.data
mat = o.data.materials[0]; imgs = {n.label or n.name: n.image for n in mat.node_tree.nodes if n.type == 'TEX_IMAGE'}
print({k: (i.name, i.size[:], i.filepath) for k, i in imgs.items()})
dg = bpy.context.evaluated_depsgraph_get(); bvh = BVHTree.FromObject(o, dg)
# rejilla de rayos en la zona del tajo
for z in np.arange(40, 50, 1.0):
    row = []
    for x in np.arange(-8, 2, 1.0):
        h = bvh.ray_cast(Vector((x * 1e-3, -0.05, z * 1e-3)), Vector((0, 1, 0)))
        row.append(None if h[0] is None else round(h[0].y * 1e3, 2))
    print(z, row)
# UV de polys en la zona
zone = []
for p in me.polygons:
    c = sum((me.vertices[v].co for v in p.vertices), Vector()) / len(p.vertices) * 1e3
    if -7 < c.x < 0 and 41 < c.z < 49: zone.append((p.index, tuple(round(x, 2) for x in c), tuple(round(x, 3) for x in sum((uv[l].uv for l in p.loop_indices), Vector((0, 0))) / len(p.loop_indices))))
print(len(zone), zone[:6])
us = np.array([z[2] for z in zone]); print("uv zona", us.min(0), us.max(0))
