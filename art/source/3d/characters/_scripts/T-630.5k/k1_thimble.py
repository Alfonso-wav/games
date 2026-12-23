import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v3d_clothes3.blend")
rig = bpy.data.objects['TinyHuman_body.rig']; M=0.001
th = bpy.data.objects['equip_thimble']
print("[K] thimble vg", [v.name for v in th.vertex_groups])
bm = bmesh.new(); bm.from_mesh(th.data)
# islas
seen=set(); isl=[]
for v in bm.verts:
    if v.index in seen: continue
    st=[v]; seen.add(v.index); comp=[]
    while st:
        x=st.pop(); comp.append(x)
        for e in x.link_edges:
            y=e.other_vert(x)
            if y.index not in seen: seen.add(y.index); st.append(y)
    isl.append(comp)
for c in isl:
    xs=[v.co for v in c]
    print("[K] isla", len(c), "min", [round(min(p[i] for p in xs)*1000,2) for i in range(3)], "max", [round(max(p[i] for p in xs)*1000,2) for i in range(3)])
for mode in ('REST','POSE'):
    rig.data.pose_position = mode
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    tgt=[bpy.data.objects[n] for n in ('TinyHuman_body','outfit_peto_back','outfit_jersey','outfit_peto_ties','outfit_strap_L','outfit_strap_R')]
    for o in tgt:
        eo=o.evaluated_get(dg); me=eo.to_mesh(); bvh=BVHTree.FromPolygons([eo.matrix_world@v.co for v in me.vertices],[p.vertices[:] for p in me.polygons]); eo.to_mesh_clear()
        eo=th.evaluated_get(dg); tm=eo.to_mesh()
        ds=[bvh.find_nearest(eo.matrix_world@v.co)[3]/M for v in tm.vertices]
        ds.sort(); print("[K]", mode, "thimble->", o.name, "min %.2f p5 %.2f p25 %.2f med %.2f"%(ds[0], ds[len(ds)//20], ds[len(ds)//4], ds[len(ds)//2]))
        eo.to_mesh_clear()
