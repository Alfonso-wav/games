import bpy
O = "C:/Users/usuario/humano_lab/t5i2/old/"
bpy.ops.wm.open_mainfile(filepath=O + "old.blend")
for mn, tag in (('v3_clothes_a', 'a'), ('v3_clothes_b', 'b')):
    for n in bpy.data.materials[mn].node_tree.nodes:
        if n.type == 'TEX_IMAGE':
            suf = 'albedo' if n.image.colorspace_settings.name == 'sRGB' else ('normal' if 'normal' in n.image.filepath else 'orm')
            n.image.filepath = O + tag + "_" + suf + ".png"; n.image.reload(); print(mn, suf, n.image.size[:])
bpy.ops.wm.save_as_mainfile(filepath=O + "old2.blend")
