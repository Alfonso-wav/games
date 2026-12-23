# T-630.6c2 d04: materiales asignados (solo lectura)
import bpy
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v4_common.blend")
for n in ('outfit_boots', 'v4_rodete', 'v4_cinturon', 'v4_diagonal', 'v4_cana_botas', 'outfit_soles', 'v4_grapas', 'v4_hebilla', 'outfit_trousers', 'v4_mangas', 'v4_coraza', 'equip_winch'):
    o = bpy.data.objects[n]
    for i, s in enumerate(o.material_slots):
        m = s.material; b = m.node_tree.nodes.get('Principled BSDF') if m and m.use_nodes else None
        print("[P]", n, i, m.name if m else None, [round(x, 3) for x in b.inputs['Base Color'].default_value[:3]] if b else None, round(b.inputs['Roughness'].default_value, 2) if b else None, round(b.inputs['Metallic'].default_value, 2) if b else None,
              "links", [l.from_node.name for l in b.inputs['Base Color'].links] if b else None)
    print("[P]  polys con indice de material", sorted(set(p.material_index for p in o.data.polygons)))
