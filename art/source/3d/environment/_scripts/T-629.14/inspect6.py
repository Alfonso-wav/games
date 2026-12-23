import bpy
from mathutils import Vector
for nm in ('dirt','terrain'):
    o=bpy.data.objects[nm]
    inv=o.matrix_world.inverted()
    for p in [(-3.4,-7.6),(-3.0,-7.6),(-3.8,-7.8),(-3.4,-7.2)]:
        o_=inv@Vector((p[0],p[1],5)); d=(inv.to_3x3()@Vector((0,0,-1)))
        ok,loc,n,i=o.ray_cast(o_,d)
        print("HIT",nm,p,ok,round((o.matrix_world@loc).z,3) if ok else None, [round(x,2) for x in n] if ok else None)
