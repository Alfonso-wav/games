import bpy
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v3d_head3.blend")
m = bpy.data.materials["tiny_human_skin"]
for n in m.node_tree.nodes:
    print("[P]", n.type, n.name, getattr(n, "image", None) and n.image.name, [ (i.name, getattr(i, "default_value", None) if not hasattr(i.default_value, "__len__") else tuple(i.default_value)) for i in n.inputs if i.name in ("Strength","Specular IOR Level","Roughness","Subsurface Weight","IOR","Coat Weight","Subsurface Radius")])
