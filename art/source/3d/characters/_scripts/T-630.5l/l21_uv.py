import bpy, sys
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[sys.argv.index("--")+1])
for nm in ('equip_thimble_straps', 'outfit_peto_ties', 'outfit_strap_L'):
    o = bpy.data.objects[nm]; uv = o.data.uv_layers.active.data
    us = [l.uv[0] for l in uv]; vs = [l.uv[1] for l in uv]
    m = o.material_slots[0].material; im = [n.image for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and 'albedo' in n.image.name][0]
    W, H = im.size; px = im.pixels
    def col(u, v): x = min(W-1, int(u*W)); y = min(H-1, int(v*H)); i = (y*W+x)*4; return tuple(round(c, 3) for c in px[i:i+3])
    print("[U]", nm, "u", round(min(us),4), round(max(us),4), "v", round(min(vs),4), round(max(vs),4), "color en centro", col((min(us)+max(us))/2, (min(vs)+max(vs))/2), "mat", m.name)
