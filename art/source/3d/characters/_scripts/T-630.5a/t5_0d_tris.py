import bpy
bpy.ops.wm.open_mainfile(filepath="C:/Users/usuario/humano_lab/t5/t5_a.blend")
for o in bpy.data.objects:
    if o.type=='MESH' and (o.name.startswith('outfit') or o.name.startswith('equip')): print("T", o.name, sum(len(p.vertices)-2 for p in o.data.polygons))
