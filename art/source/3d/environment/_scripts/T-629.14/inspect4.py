import bpy
from mathutils import Vector
for o in bpy.data.objects:
    if o.type!='MESH': continue
    bb=[o.matrix_world @ Vector(c) for c in o.bound_box]
    mn=[min(b[i] for b in bb) for i in range(3)]; mx=[max(b[i] for b in bb) for i in range(3)]
    if mx[0]>-0.7 and mn[1]<4.2 and mx[1]>2.4 and mn[0]<0.4 and mn[2]<1.2 and not o.name.startswith(('bedroom','corridor','recib')):
        print("NEAR", o.name, [round(v,2) for v in mn],[round(v,2) for v in mx])
# pipe footprint near floor: copper vertices with z<0.9 and x>-0.7,y>2.4
for o in bpy.data.objects:
    if o.type=='MESH' and o.name in ('study_pipes_copper','pipes_copper','study_props_copper'):
        pts=[o.matrix_world@v.co for v in o.data.vertices]
        sel=[p for p in pts if p.x>-0.8 and 2.4<p.y<4.2 and p.z<1.0]
        print("PIPEPTS", o.name, len(sel), [ (round(p.x,2),round(p.y,2),round(p.z,2)) for p in sel[:10]])
print([o.name for o in bpy.data.objects if 'pipes' in o.name or o.name.startswith('study')][:40])
