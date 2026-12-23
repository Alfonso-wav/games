# T-630.6c1 d29: vuelca la pose de uso (A_uso) a JSON: matrices de hueso en espacio del armature, para reaplicarla al rig comun.
# blender -b --python d29_posedump.py   (solo lectura de los .blend de entrada)
import bpy, json
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v4_blockout_A_uso.blend")
rigs = [o for o in bpy.data.objects if o.type == 'ARMATURE']
print("[P] armatures", [(o.name, o.data.pose_position, len(o.data.bones)) for o in rigs])
rig = [o for o in rigs if 'TinyHuman' in o.name][0]
bpy.context.view_layer.update()
out = {pb.name: [list(r) for r in pb.matrix] for pb in rig.pose.bones}
print("[P] huesos", len(out), "loc rig", tuple(rig.location), "constraints", sum(len(pb.constraints) for pb in rig.pose.bones))
json.dump(out, open("C:/tmp/c1/pose_uso.json", "w"))
print("[P] objetos", [o.name for o in bpy.data.objects if o.type == 'MESH'][:60])
