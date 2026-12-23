# T-630.5c paso 2: aristas del peto EVALUADAS (con armature) en reposo y en las dos Actions, v2 vs v3. Solo lectura.
import bpy, numpy as np
M = 0.001
C = "./art/source/3d/characters/"
for k, f in (("v2", C + "tiny_human_v2.blend"), ("v3", C + "tiny_human_v3.blend")):
    bpy.ops.wm.open_mainfile(filepath=f)
    sc = bpy.context.scene; rig = bpy.data.objects['TinyHuman_body.rig']; ad = rig.animation_data
    print(k, "acciones", [a.name for a in bpy.data.actions], "activa", ad.action.name if ad.action else None)
    for label in ("REST", "relaxed_pose", "relaxed_pose_outfit"):
        if label == "REST": rig.data.pose_position = 'REST'
        else:
            rig.data.pose_position = 'POSE'; ad.action = bpy.data.actions[label]; ad.action_slot = ad.action.slots[0]; sc.frame_set(1)
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        for n in ('outfit_peto_front', 'outfit_peto_back'):
            o = bpy.data.objects[n]; eo = o.evaluated_get(dg); me = eo.to_mesh()
            co = np.array([v.co[:] for v in me.vertices]) / M
            ed = np.array([[e.vertices[0], e.vertices[1]] for e in me.edges]); L = np.linalg.norm(co[ed[:, 0]] - co[ed[:, 1]], axis=1)
            print(k, label, n, "arista med %.3f max %.3f ratio %.1f" % (np.median(L), L.max(), L.max() / np.median(L)), "n>3x", int((L > 3 * np.median(L)).sum()))
            eo.to_mesh_clear()
