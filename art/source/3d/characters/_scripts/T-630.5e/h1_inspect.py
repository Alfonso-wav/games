import bpy
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v3c.blend")
for o in bpy.data.objects:
    if o.type == 'MESH':
        print("OBJ", o.name, len(o.data.polygons), [m.name for m in o.data.materials if m], o.parent.name if o.parent else None)
    else: print("OBJ", o.name, o.type)
sk = bpy.data.materials["tiny_human_skin"]
for n in sk.node_tree.nodes:
    print("N", n.type, n.name, getattr(n, "image", None) and n.image.name)
    if n.type == 'BSDF_PRINCIPLED':
        for i in n.inputs:
            if hasattr(i, "default_value") and not i.is_linked:
                try: print("   ", i.name, tuple(i.default_value) if hasattr(i.default_value, "__len__") else i.default_value)
                except Exception: pass
print("colattr", [c.name for c in bpy.data.objects["TinyHuman_body"].data.color_attributes])
print("imgs", [(i.name, i.size[:], i.packed_file is not None) for i in bpy.data.images])
