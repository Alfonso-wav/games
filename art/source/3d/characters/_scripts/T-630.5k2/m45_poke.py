# T-630.5k2 m45: localiza los vertices de jersey dentro de la piel en idle_pose
import bpy
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v3d_clothes5.blend")
M = 0.001; D = bpy.data.objects; rig = D['TinyHuman_body.rig']; ad = rig.animation_data
ad.action = bpy.data.actions['idle_pose']; ad.action_slot = ad.action.slots[0]; bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get(); bb = BVHTree.FromObject(D['TinyHuman_body'], dg)
J = D['outfit_jersey']; eo = J.evaluated_get(dg); me = eo.to_mesh()
for v in me.vertices:
    co = eo.matrix_world @ v.co; loc, nr, idx, dd = bb.find_nearest(co)
    if loc is not None and dd < 1.5*M and (co-loc).dot(nr) < -0.02*M:
        g = sorted(((J.vertex_groups[x.group].name, round(x.weight, 2)) for x in J.data.vertices[v.index].groups), key=lambda t: -t[1])[:2]
        print("[X] v%d  pos mm (%.1f, %.1f, %.1f) prof %.2f  grupos %s" % (v.index, co.x/M, co.y/M, co.z/M, (co-loc).dot(nr)/M, g))
