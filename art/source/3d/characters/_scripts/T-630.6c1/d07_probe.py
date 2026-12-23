# T-630.6c1 d07: pose de reposo vs idle_pose; contacto de las prendas con el cuerpo
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from rlib import *
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/_scripts/T-630.6b2/_work_common.blend")
ob = lambda n: bpy.data.objects[n]
rig = ob('TinyHuman_body.rig')
def dump(tag):
    bpy.context.view_layer.update()
    for n in ('upperarm_l', 'lowerarm_l', 'hand_l', 'thigh_l', 'calf_l', 'foot_l', 'neck_01', 'head', 'spine_03', 'pelvis'):
        pb = rig.pose.bones[n]
        print("[P]", tag, n, tuple(round(c, 1) for c in (rig.matrix_world @ pb.head) / MM), tuple(round(c, 1) for c in (rig.matrix_world @ pb.tail) / MM))
dump('pose')
rig.data.pose_position = 'REST'
dump('rest')
Tb, _ = bvh_of([ob('TinyHuman_body')])
bb = [(ob('TinyHuman_body').evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world @ v.co) / MM for v in ob('TinyHuman_body').evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().vertices]
print("[P] body rest bbox", tuple(round(min(p[i] for p in bb), 1) for i in range(3)), tuple(round(max(p[i] for p in bb), 1) for i in range(3)))
print("[P] rig loc", tuple(rig.location), "scale", tuple(rig.scale), "obj boots loc", tuple(ob('outfit_boots').location), "coraza loc", tuple(ob('v4_coraza').location))
print("[P] mat wool", ob('v4_rodete').data.materials[0].name, "sole mats", [m.name for m in ob('outfit_soles').data.materials])
# burn: materiales/atributos del cuerpo
b = ob('TinyHuman_body')
print("[P] body mats", [m.name for m in b.data.materials], "attrs", [a.name for a in b.data.attributes][:20], "uv", [u.name for u in b.data.uv_layers])
