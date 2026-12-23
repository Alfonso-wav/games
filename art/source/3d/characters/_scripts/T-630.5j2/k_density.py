# densidad de textura de la cabeza (px/mm) como en T-630.5f: sqrt(area UV * 4096^2 / area 3D mm2), caras con todos los vertices por encima del hueso de la cabeza (REST)
import bpy, math, sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--") + 1])
rig = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]; rig.data.pose_position = "REST"; bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
body = [o for o in bpy.data.objects if o.name.startswith("TinyHuman_body")][0]
hb = rig.data.bones.get("head") or [b for b in rig.data.bones if "head" in b.name.lower()][0]
zc = (rig.matrix_world @ hb.head_local).z
eo = body.evaluated_get(dg); me = eo.to_mesh(); uv = me.uv_layers.active.data; a3 = au = 0.0
W = 4096
for p in me.polygons:
    vs = [eo.matrix_world @ me.vertices[i].co for i in p.vertices]
    if not all(v.z > zc for v in vs): continue
    us = [uv[l].uv for l in p.loop_indices]
    for k in range(1, len(vs) - 1):
        a3 += ((vs[k] - vs[0]).cross(vs[k + 1] - vs[0])).length / 2
        au += abs((us[k][0] - us[0][0]) * (us[k + 1][1] - us[0][1]) - (us[k + 1][0] - us[0][0]) * (us[k][1] - us[0][1])) / 2
print("[D] hueso", hb.name, "z", round(zc, 4), "area3D mm2", round(a3 * 1e6, 1), "UV", round(au, 4), "PX/MM cabeza", round(math.sqrt(au * W * W / (a3 * 1e6)), 2))
