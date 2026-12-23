import bpy, bmesh, math, collections
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v3d_clothes3.blend")
rig = bpy.data.objects['TinyHuman_body.rig']; rig.data.pose_position='REST'; bpy.context.view_layer.update()
j = bpy.data.objects['outfit_jersey']
bm = bmesh.new(); bm.from_mesh(j.data); bm.verts.ensure_lookup_table()
be = [e for e in bm.edges if e.is_boundary]
print("[K] boundary edges", len(be))
seen=set(); loops=[]
vs = set(v for e in be for v in e.verts)
for v in vs:
    if v.index in seen: continue
    st=[v]; seen.add(v.index); comp=[]
    while st:
        x=st.pop(); comp.append(x)
        for e in x.link_edges:
            if e.is_boundary:
                y=e.other_vert(x)
                if y.index not in seen: seen.add(y.index); st.append(y)
    loops.append(comp)
for c in loops:
    zs=[v.co.z*1000 for v in c]; xs=[v.co.x*1000 for v in c]
    print("[K] loop n", len(c), "z", round(min(zs),1), round(max(zs),1), "x", round(min(xs),1), round(max(xs),1))
# islas de caras
print("[K] nonmanifold edges", sum(1 for e in bm.edges if len(e.link_faces)>2))
# caras con vertices en z>80
top=[f for f in bm.faces if all(v.co.z*1000>80 for v in f.verts)]
print("[K] faces z>80", len(top))
