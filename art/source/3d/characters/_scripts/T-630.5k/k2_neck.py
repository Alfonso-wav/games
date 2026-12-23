import bpy, bmesh, math
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v3d_clothes3.blend")
rig = bpy.data.objects['TinyHuman_body.rig']; rig.data.pose_position='REST'; bpy.context.view_layer.update()
j = bpy.data.objects['outfit_jersey']; body = bpy.data.objects['TinyHuman_body']
me = j.data; uv = me.uv_layers.active.data
print("[K] smooth faces", sum(p.use_smooth for p in me.polygons), "/", len(me.polygons), "quads", sum(len(p.vertices)==4 for p in me.polygons), "tris", sum(len(p.vertices)==3 for p in me.polygons), "auto_smooth?", hasattr(me,'use_auto_smooth'))
print("[K] vg jersey", [v.name for v in j.vertex_groups][:60])
vuv = {}
for p in me.polygons:
    for l in p.loop_indices: vuv.setdefault(me.vertices[me.loops[l].vertex_index].index, []).append(tuple(uv[l].uv))
import collections
rows = collections.defaultdict(list)
for v in me.vertices:
    z = v.co.z*1000
    if z > 70: rows[round(z*2)/2].append(v)
for z in sorted(rows):
    vs = rows[z]; 
    cx = sum(v.co.x for v in vs)/len(vs)*1000; cy = sum(v.co.y for v in vs)/len(vs)*1000
    xs=[v.co.x*1000 for v in vs]; ys=[v.co.y*1000 for v in vs]
    us=[u[0] for v in vs for u in vuv[v.index][:1]]; vv=[u[1] for v in vs for u in vuv[v.index][:1]]
    print("[K] z", z, "n", len(vs), "x", round(min(xs),1), round(max(xs),1), "y", round(min(ys),1), round(max(ys),1), "uv u", round(min(us),3), round(max(us),3), "v", round(min(vv),3), round(max(vv),3))
# cuello del cuerpo
bz = collections.defaultdict(list)
for v in body.data.vertices:
    z=v.co.z*1000
    if 74<z<90 and abs(v.co.x)<0.015: bz[round(z)].append(v.co)
for z in sorted(bz):
    ps=bz[z]; print("[K] body z",z,"x",round(min(p.x for p in ps)*1000,1),round(max(p.x for p in ps)*1000,1),"y",round(min(p.y for p in ps)*1000,1),round(max(p.y for p in ps)*1000,1))
print("[K] bones neck/head", [(b.name, [round(c*1000,1) for c in b.head_local], [round(c*1000,1) for c in b.tail_local]) for b in rig.data.bones if b.name in ('neck_01','head','spine_03','clavicle_l')])
