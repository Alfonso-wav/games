import bpy, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v0.blend")
body = bpy.data.objects["TinyHuman_body"]; me = body.data
tris = sum(len(p.vertices)-2 for p in me.polygons)
print("body tris", tris, "verts", len(me.vertices), "quads", sum(1 for p in me.polygons if len(p.vertices)==4), "ngons", sum(1 for p in me.polygons if len(p.vertices)>4))
# vertices near left eye
for ex in (1.85e-3,):
    near = [v.co for v in me.vertices if abs(v.co.x-ex)<2.2e-3 and abs(v.co.z-94.35e-3)<2.2e-3 and v.co.y<-6e-3]
    print("near eye verts", len(near))
    ys = sorted(set(round(v.y*1e3,2) for v in near))[:6]; print("ys", ys)
    xs = sorted(round(v.x*1e3,2) for v in near); zs = sorted(round(v.z*1e3,2) for v in near)
    print("x", xs[:40]); print("z", zs[:40])
# ray front surface at eye x
bm = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
for x in (-1.85e-3, 1.85e-3, 0.0):
    for z in (94.35e-3, 95.5e-3, 93.5e-3):
        h = bm.ray_cast(Vector((x,-0.05,z)), Vector((0,1,0)))
        print("ray", x*1e3, z*1e3, None if h[0] is None else round(h[0].y*1e3,2))
# mouth / nose tip / chin landmarks via ray on x=0
for z in range(80, 100, 2):
    h = bm.ray_cast(Vector((0,-0.05,z/1000)), Vector((0,1,0)))
    print("midline z", z, None if h[0] is None else round(h[0].y*1e3,2))
# fingers
names=[g.name for g in body.vertex_groups]
cnt={}
bones=set(b.name for b in next(o for o in bpy.data.objects if o.type=='ARMATURE').data.bones)
for v in me.vertices:
    b=max(((names[g.group],g.weight) for g in v.groups if names[g.group] in bones), key=lambda t:t[1], default=(None,0))[0]
    cnt[b]=cnt.get(b,0)+1
print({k:v for k,v in cnt.items() if k and ("hand" in k or "thumb" in k or "index" in k or "middle" in k or "ring" in k or "pinky" in k)})
# tento
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tento_v31_game.blend")
for o in bpy.data.objects:
    if o.type=='MESH':
        ps=[o.matrix_world@v.co for v in o.data.vertices]
        print("T", o.name, round(min(p.z for p in ps),3), round(max(p.z for p in ps),3), len(ps), o.parent.name if o.parent else None, [m.name for m in o.modifiers])
    elif o.type=='ARMATURE': print("T arm", o.name, o.animation_data.action.name if o.animation_data and o.animation_data.action else None)
print([a.name for a in bpy.data.actions])
import os
for f in ("art/source/3d/rooms/steampunk/house_interior.blend","art/source/3d/characters/tento_v31_game_rig.blend","art/source/3d/characters/tento_v31_flag_throw_base.blend"):
    p="./"+f; print(f, os.path.getsize(p)//1024, "KB")
