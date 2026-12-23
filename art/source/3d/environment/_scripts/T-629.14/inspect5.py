import bpy
from mathutils import Vector
dg=bpy.context.evaluated_depsgraph_get()
sc=bpy.context.scene
for p in [(-3.4,-7.6),(-3.0,-7.6),(-3.8,-7.6),(-3.4,-7.2),(-3.4,-8.0),(-1.2,-7.6),(-2.3,-4.4)]:
    ok,loc,n,idx,ob,mw=sc.ray_cast(dg,Vector((p[0],p[1],5)),Vector((0,0,-1)))
    print("RAY",p,ok,ob.name if ok else None,[round(v,3) for v in loc] if ok else None)
for nm in ('dirt','terrain'):
    o=bpy.data.objects[nm]; print("DIRTINFO",nm,len(o.data.polygons),[m.name for m in o.data.materials])
    m=o.data.materials[0]
    for n in m.node_tree.nodes:
        print("  NODE",n.type,n.name,[ (i.name, tuple(round(x,3) for x in i.default_value) if hasattr(i.default_value,'__len__') else round(i.default_value,3)) for i in n.inputs if i.type in ('RGBA','VALUE') and not i.is_linked][:6] if n.type in ('BSDF_PRINCIPLED','TEX_NOISE') else '')
