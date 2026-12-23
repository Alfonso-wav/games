import bpy, math
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v0.blend")
sc = bpy.context.scene
print("lm", dict(sc["lm"]))
dg = bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    print(o.name, o.type, o.parent.name if o.parent else None, [m.name for m in o.modifiers], tuple(round(x*1000,2) for x in o.dimensions) if o.type=='MESH' else "")
arm = next(o for o in bpy.data.objects if o.type=='ARMATURE')
for n in ("head","neck_01","hand_l","hand_r","upperarm_l","lowerarm_l","pelvis","spine_03","clavicle_l"):
    b = arm.data.bones[n]; print(n, tuple(round(x*1000,2) for x in b.head_local), tuple(round(x*1000,2) for x in b.tail_local))
body = bpy.data.objects["TinyHuman_body"]
for e in ("eye_L","eye_R"):
    o = bpy.data.objects[e]; c = sum((v.co for v in o.data.vertices), Vector())/len(o.data.vertices); print(e, tuple(round(x*1000,2) for x in c))
bo = body.evaluated_get(dg)
ps = [v.co for v in bo.data.vertices]
print("body evaluated z", min(p.z for p in ps)*1000, max(p.z for p in ps)*1000, "y range", min(p.y for p in ps)*1000, max(p.y for p in ps)*1000)
# cabeza evaluada
hs = [p for p in ps if p.z > 0.082]
print("head verts", len(hs), "ymin", min(p.y for p in hs)*1000, "x", min(p.x for p in hs)*1000, max(p.x for p in hs)*1000, "ztop", max(p.z for p in hs)*1000)
print("uv", [u.name for u in body.data.uv_layers], "mats", [m.name for m in body.data.materials], "vgroups", len(body.vertex_groups))
print("actions", [a.name for a in bpy.data.actions], "frame", sc.frame_current)
print([ (v.name) for v in body.vertex_groups][:12])
