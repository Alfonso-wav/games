import bpy
bpy.ops.wm.open_mainfile(filepath="C:/Users/usuario/humano_lab/t5j2/brow_a.blend")
m = bpy.data.materials["tiny_human_v3d_head2_hair"]
print("[P] mat", [p for p in dir(m) if "shadow" in p or "transp" in p or "blend" in p or "render_method" in p])
print("[P] cycles", [p for p in dir(m.cycles) if not p.startswith("_")][:40])
print("[P] alpha", [ (l.from_node.name, l.from_socket.name, l.to_socket.name) for l in m.node_tree.links])
o = bpy.data.objects["hair_cards"]; print("[P] mats", [s.material.name for s in o.material_slots], "tex alpha mode", m.node_tree.nodes[2].image.alpha_mode if len(m.node_tree.nodes)>2 else None)
