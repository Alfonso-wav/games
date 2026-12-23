import bpy, bmesh
from mathutils import Vector
for o in bpy.data.objects:
    if o.type=='MESH' and 'pipes' in o.name:
        bb=[o.matrix_world @ Vector(c) for c in o.bound_box]
        print("PIPE", o.name, [round(min(b[i] for b in bb),3) for i in range(3)], [round(max(b[i] for b in bb),3) for i in range(3)])
rows=[]
for nm in ('study_shell_oak.x','study_shell_walnut.x','study_shell_burnt.x'):
    o=bpy.data.objects[nm]
    mw=o.matrix_world
    for p in o.data.polygons:
        c=mw@p.center; n=(mw.to_3x3()@p.normal).normalized()
        if n.z>0.9 and 0.55<c.z<0.62:
            vs=[mw@o.data.vertices[i].co for i in p.vertices]
            x0=min(v.x for v in vs);x1=max(v.x for v in vs);y0=min(v.y for v in vs);y1=max(v.y for v in vs)
            if y1>2.2 and x1>-3.0 and x0<0.6:
                rows.append((round(y0,3),round(y1,3),round(x0,3),round(x1,3),round(c.z,4),nm))
rows.sort()
for r in rows: print("BOARD", r)
