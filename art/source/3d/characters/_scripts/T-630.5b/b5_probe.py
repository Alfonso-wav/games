# T-630.5b: sonda de la cabeza de v3b en REST: centros de ojos, coronilla, perfil sagital fino, linea de la nariz.
import bpy, numpy as np, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v3b.blend")
rig = bpy.data.objects['TinyHuman_body.rig']; rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
body = bpy.data.objects['TinyHuman_body']; dg = bpy.context.evaluated_depsgraph_get()
for n in ('eye_L', 'eye_R', 'eye_L_lid', 'eye_R_lid', 'hair_cards', 'beard_cards', 'brow_cards'):
    o = bpy.data.objects.get(n)
    if o:
        eo = o.evaluated_get(dg); me = eo.to_mesh(); c = sum((o.matrix_world @ v.co for v in me.vertices), Vector()) / len(me.vertices)
        print(n, "centro mm", tuple(round(x * 1e3, 2) for x in c), "mats", [m.name for m in o.data.materials]); eo.to_mesh_clear()
eb = body.evaluated_get(dg); me = eb.to_mesh(); V = np.array([v.co[:] for v in me.vertices]) * 1e3
print("body zmax", V[:, 2].max(), "zmin", V[:, 2].min())
bvh = BVHTree.FromObject(body, dg)
def ray(x, z):
    h = bvh.ray_cast(Vector((x * 1e-3, -0.05, z * 1e-3)), Vector((0, 1, 0)))
    return None if h[0] is None else h[0].y * 1e3
print("perfil x=0: z -> y")
for z in np.arange(82, 101, 0.5):
    print(round(z, 2), ray(0, z), "| x=-1:", ray(-1, z), "| x=+1:", ray(1, z))
# nariz: para cada z del 86 al 93, la x del punto mas saliente en y (|x|<2)
print("punta de la nariz por z (x del y minimo)")
for z in np.arange(86, 94, 0.5):
    xs = np.arange(-2.5, 2.51, 0.1); ys = [ray(x, z) for x in xs]; ys = [y if y is not None else 9 for y in ys]; i = int(np.argmin(ys))
    print(round(z, 2), "x", round(xs[i], 2), "y", round(ys[i], 2))
# orejas: grupos
for g in ('ears', 'lips', 'scalp'):
    gi = body.vertex_groups[g].index; ids = [v.index for v in body.data.vertices if any(q.group == gi and q.weight > 0.3 for q in v.groups)]
    print(g, len(ids), "z", V[ids, 2].min().round(2), V[ids, 2].max().round(2))
img = {i.name: i.size[:] for i in bpy.data.images}; print(img)
mat = bpy.data.materials['tiny_human_skin']; print("skin nodes", [(n.type, n.name) for n in mat.node_tree.nodes])
print("uv layers", [u.name for u in body.data.uv_layers])
