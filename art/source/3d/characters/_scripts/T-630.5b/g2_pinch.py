# T-630.5b: diagnostico del pliegue diagonal del bajo del peto en pose: compresion de aristas (pose/reposo) y pesos de los vertices comprimidos.
import bpy, numpy as np
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v3c.blend")
rig = bpy.data.objects['TinyHuman_body.rig']; sc = bpy.context.scene; o = bpy.data.objects['outfit_peto_front']; ad = rig.animation_data
def pos(mode):
    rig.data.pose_position = mode
    if mode == 'POSE': ad.action = bpy.data.actions['relaxed_pose_outfit']; ad.action_slot = ad.action.slots[0]; sc.frame_set(1)
    bpy.context.view_layer.update(); eo = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = eo.to_mesh(); P = np.array([v.co[:] for v in me.vertices]) * 1e3; E = [(e.vertices[0], e.vertices[1]) for e in me.edges]; eo.to_mesh_clear(); return P, E
R, E = pos('REST'); Q, _ = pos('POSE'); E = np.array(E)
lr = np.linalg.norm(R[E[:, 0]] - R[E[:, 1]], axis=1); lq = np.linalg.norm(Q[E[:, 0]] - Q[E[:, 1]], axis=1); ratio = lq / np.maximum(lr, 1e-6)
comp = np.ones(len(R)); cnt = np.zeros(len(R))
for (a, b), r in zip(E, ratio):
    for v in (a, b): comp[v] = min(comp[v], r)
print("[P] verts", len(R), "ratio arista min %.2f p1 %.2f p50 %.2f max %.2f" % (ratio.min(), np.percentile(ratio, 1), np.median(ratio), ratio.max()))
bad = np.nonzero(comp < 0.8)[0]; print("[P] verts con compresion <0.8:", len(bad))
gn = {g.index: g.name for g in o.vertex_groups}
for i in bad[:12]: print("[P] v", i, "rest", R[i].round(1).tolist(), "pose", Q[i].round(1).tolist(), "comp %.2f" % comp[i], {gn[g.group]: round(g.weight, 2) for g in o.data.vertices[i].groups})
print("[P] zona crispada rest bbox", R[bad].min(0).round(1).tolist() if len(bad) else None, R[bad].max(0).round(1).tolist() if len(bad) else None)
print("[P] modificadores", [(m.name, m.type) for m in o.modifiers], "grupos", [g.name for g in o.vertex_groups])
