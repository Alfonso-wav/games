_g = bpy.data.materials.new("grey"); _g.use_nodes = True
for _n in _g.node_tree.nodes:
    if _n.type == 'BSDF_PRINCIPLED': _n.inputs["Base Color"].default_value = (0.2, 0.2, 0.2, 1); _n.inputs["Roughness"].default_value = 0.6
_b = bpy.data.objects["TinyHuman_body"]; _b.data.materials.clear(); _b.data.materials.append(_g)
for _p in _b.data.polygons: _p.material_index = 0
