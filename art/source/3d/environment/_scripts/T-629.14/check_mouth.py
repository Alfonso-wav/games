import bpy
from mathutils import Vector
for o in bpy.data.objects:
    if o.type == "MESH":
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        mn = [round(min(v[i] for v in bb), 4) for i in range(3)]
        mx = [round(max(v[i] for v in bb), 4) for i in range(3)]
        print("OBJ", o.name, len(o.data.polygons), mn, mx, [m.name for m in o.data.materials], o.parent.name if o.parent else None)
    else:
        print("OBJ", o.name, o.type, tuple(round(x, 3) for x in o.location))
