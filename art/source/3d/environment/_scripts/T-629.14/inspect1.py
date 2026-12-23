import bpy, sys
print("FILE", bpy.data.filepath)
for o in bpy.data.objects:
    d=o.dimensions
    bb=[o.matrix_world @ __import__('mathutils').Vector(c) for c in o.bound_box]
    mn=[min(b[i] for b in bb) for i in range(3)]; mx=[max(b[i] for b in bb) for i in range(3)]
    print("OBJ", o.name, o.type, o.parent.name if o.parent else None, "min", [round(v,3) for v in mn], "max", [round(v,3) for v in mx], "mats", [m.name for m in o.data.materials] if o.type=='MESH' else '')
