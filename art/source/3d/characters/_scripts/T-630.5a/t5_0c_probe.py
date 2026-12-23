import bpy
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v2.blend")
for n in ('equip_winch','equip_thread','equip_hook'):
    o=bpy.data.objects[n]; print(n,[g.name for g in o.vertex_groups],[m.type for m in o.modifiers],list(o.data.attributes.keys()))
