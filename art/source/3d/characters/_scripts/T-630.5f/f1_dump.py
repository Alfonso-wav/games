# T-630.5f f1: vuelca cuerpo en reposo (co, pesos), fcurves de las Actions y pose por accion. Uso: blender -b --python f1_dump.py -- <blend> <out.npz>
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
sc = bpy.context.scene; rig = bpy.data.objects['TinyHuman_body.rig']; body = bpy.data.objects['TinyHuman_body']; ad = rig.animation_data
rig.data.pose_position = 'POSE'; d = {}
me = body.data; n = len(me.vertices)
co = np.empty(n * 3); me.vertices.foreach_get('co', co); d['co'] = co.reshape(-1, 3)
vg = np.zeros((n, len(body.vertex_groups)), np.float32); names = [g.name for g in body.vertex_groups]
for v in me.vertices:
    for g in v.groups: vg[v.index, g.group] = g.weight
d['vg'] = vg; d['vgnames'] = np.array(names)
d['polys'] = np.array([p.vertices[:] if len(p.vertices) == 3 else p.vertices[:3] for p in me.polygons])
for an in ('relaxed_pose', 'relaxed_pose_outfit'):
    act = bpy.data.actions[an]
    ad.action = act; ad.action_slot = act.slots[0]; sc.frame_set(1); bpy.context.view_layer.update()
    d['pose_' + an] = np.array([[x for r in pb.matrix for x in r] for pb in rig.pose.bones])
    fc = act.layers[0].strips[0].channelbags[0].fcurves
    d['fc_' + an] = np.array([[len(f.keyframe_points)] + [c for k in f.keyframe_points for c in (k.co[0], k.co[1])] for f in fc], dtype=object) if False else np.array(sorted((f.data_path + '#%d' % f.array_index, len(f.keyframe_points), round(sum(k.co[1] for k in f.keyframe_points), 6)) for f in fc), dtype=object)
    d['range_' + an] = np.array(act.frame_range)
print(len(d['fc_relaxed_pose']), "fcurves", d['range_relaxed_pose'], d['range_relaxed_pose_outfit'])
np.savez_compressed(a[1], **d)
