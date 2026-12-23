import bpy, bmesh
from mathutils import Vector
print("FILE", bpy.data.filepath)
for o in bpy.data.objects:
    if o.type=='MESH' and ('shell' in o.name) and not o.name.startswith(('bedroom','corridor')):
        print("SH", o.name, [m.name for m in o.data.materials], len(o.data.polygons))
# floor boards: top faces (normal +z) of objects with 'oak.x','walnut.x','burnt.x' near z=0.6 in region x -2.6..0.4, y 2.5..4.4
cands=[o for o in bpy.data.objects if o.type=='MESH' and o.name.split('.')[0] in ('study_shell_oak','study_shell_walnut','study_shell_burnt') ]
print("CAND", [o.name for o in cands])
