import bpy, bmesh
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath="C:/Users/usuario/humano_lab/work/oc_a.blend")
dg = bpy.context.evaluated_depsgraph_get()
J = bpy.data.objects['outfit_jersey']; T=bpy.data.objects['outfit_trousers']; F=bpy.data.objects['outfit_peto_front']
bj = BVHTree.FromObject(J, dg); 
for z in (74,70,66,62,58,54,50,46,42,38):
    row=[]
    vs=[v.co for v in F.data.vertices if abs(v.co.z*1000 - z) < 0.7]
    vs.sort(key=lambda c:c.x)
    if not vs: row.append('none')
    for c in (vs[len(vs)//2], vs[0]) if vs else []:
        loc,nor,idx,d = bj.find_nearest(c)
        row.append((round(c.x*1000,1),round(c.y*1000,1),round(c.z*1000,1), 'dist',round(d*1000,2), 'sgn', round((c-loc).dot(nor)*1000,2)))
    print(z,len(vs),row)
