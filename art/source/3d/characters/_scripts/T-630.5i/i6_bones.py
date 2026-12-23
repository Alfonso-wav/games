import bpy, json, numpy as np
bpy.ops.wm.open_mainfile(filepath="C:/Users/usuario/humano_lab/t5i/stage_i.blend")
rig = bpy.data.objects['TinyHuman_body.rig']; rig.data.pose_position = 'REST'; bpy.context.view_layer.update(); mw = rig.matrix_world
out = {b.name: [list(np.round(np.array((mw @ b.head_local)[:]) * 1000, 3)), list(np.round(np.array((mw @ b.tail_local)[:]) * 1000, 3))] for b in rig.data.bones}
json.dump(out, open("C:/Users/usuario/humano_lab/t5i/bones.json", "w"))
print([k for k in out if any(s in k for s in ('arm', 'hand', 'shoulder', 'clavicle'))])
J = json.load(open("C:/Users/usuario/humano_lab/t5d/t5_joints.json")); print({k: J[k] for k in J if 'arm' in k or 'hand' in k})
for k in out:
    if ('arm' in k or 'hand' in k) and k.endswith(('_l', '.L', 'L')): print(k, out[k])
