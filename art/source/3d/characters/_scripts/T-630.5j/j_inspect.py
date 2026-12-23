import bpy
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v3d_head2.blend")
for o in bpy.data.objects:
    t = 0
    if o.type == 'MESH':
        o.data.calc_loop_triangles(); t = len(o.data.loop_triangles)
    print("OBJ", o.name, o.type, "tris", t, "mats", [m.name if m else None for m in getattr(o.data, "materials", [])], "mods", [m.type for m in o.modifiers], "hide_render", o.hide_render, "parent", o.parent.name if o.parent else None)
for m in bpy.data.materials: print("MAT", m.name, m.surface_render_method, m.use_backface_culling, getattr(m, "blend_method", None))
for i in bpy.data.images: print("IMG", i.name, i.size[:], i.alpha_mode, i.packed_file is not None, i.filepath)
b = bpy.data.objects["TinyHuman_body"]
print("shapekeys", b.data.shape_keys.key_blocks.keys() if b.data.shape_keys else None)
