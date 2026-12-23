import bpy
from mathutils import Vector
dg=bpy.context.evaluated_depsgraph_get()
sc=bpy.context.scene
for p in [(-0.3,3.25),(-0.1,3.25),(-0.3,3.40),(-0.1,3.40),(-0.3,3.15),(-0.3,3.45),(-0.3,3.55)]:
    ok,loc,n,idx,ob,mw=sc.ray_cast(dg,Vector((p[0],p[1],3)),Vector((0,0,-1)))
    print("RAY",p,ob.name if ok else None,round(loc.z,4) if ok else None, ob.data.materials[ob.data.polygons[idx].material_index].name if ok and ob.data.materials else None)
