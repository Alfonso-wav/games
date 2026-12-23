# T-630.5b: eje, centro, radio y grosor del boton; cota z de tirante R y jersey en el hombro (REST).
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v3b.blend")
rig = bpy.data.objects['TinyHuman_body.rig']; rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
def pts(n): return np.array([v.co[:] for v in bpy.data.objects[n].evaluated_get(dg).to_mesh().vertices]) * 1e3
B = pts('outfit_button'); c = B.mean(0); u, s, vt = np.linalg.svd(B - c); ax = vt[2]
print("boton centro", c.round(2), "eje", ax.round(3), "sv", s.round(1))
d = (B - c) @ ax; r = np.linalg.norm((B - c) - np.outer(d, ax), axis=1); print("grosor", d.min().round(2), d.max().round(2), "radio max", r.max().round(2))
print("modifiers boton", [m.type for m in bpy.data.objects['outfit_button'].modifiers], "padre", bpy.data.objects['outfit_button'].parent_type, bpy.data.objects['outfit_button'].parent_bone if bpy.data.objects['outfit_button'].parent_type=='BONE' else '')
for n in ('outfit_button', 'outfit_strap_R', 'outfit_strap_L', 'outfit_jersey'):
    o = bpy.data.objects[n]; print(n, "vgroups", [g.name for g in o.vertex_groups][:12], "mods", [m.type for m in o.modifiers])
J = BVHTree.FromObject(bpy.data.objects['outfit_jersey'], dg); S = BVHTree.FromObject(bpy.data.objects['outfit_strap_R'], dg); Bt = BVHTree.FromObject(bpy.data.objects['outfit_button'], dg)
print("y: jersey_top strapR_top button_bot(z)")
for y in np.arange(-9, 6, 1.5):
    row = []
    for T in (J, S, Bt):
        h = T.ray_cast(Vector((-11.6e-3, y * 1e-3, 0.14)), Vector((0, 0, -1)), 0.2); row.append(None if h[0] is None else round(h[0].z * 1e3, 2))
    h = Bt.ray_cast(Vector((-11.6e-3, y * 1e-3, 0.0)), Vector((0, 0, 1)), 0.2); row.append(None if h[0] is None else round(h[0].z * 1e3, 2))
    print(y, row)
