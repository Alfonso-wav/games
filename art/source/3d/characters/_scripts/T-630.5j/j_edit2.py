s = open("j_hair.py", encoding="utf-8").read()
a = s.index('nm_img = "tiny_human_v3d_head2_hair_albedo"')
b = s.index('# ---------------- muestreo')
new = '''nm_img = "tiny_human_v3d_head2_hair_albedo"
if ATLAS:
    if nm_img in bpy.data.images: bpy.data.images.remove(bpy.data.images[nm_img])
    img = bpy.data.images.new(nm_img, NV * WC, HA, alpha=True); img.colorspace_settings.name = 'sRGB'; img.alpha_mode = 'STRAIGHT'
    img.pixels.foreach_set(np.concatenate([np.clip(atlas, 0, 1), aa[..., None]], -1).astype(np.float32).ravel()); img.update()
    img.filepath_raw = f"{TEXD}/{nm_img}.png"; img.file_format = 'PNG'; img.save(); img.pack()
    mn = "tiny_human_v3d_head2_hair"
    if mn in bpy.data.materials: bpy.data.materials.remove(bpy.data.materials[mn])
    mh = bpy.data.materials.new(mn); mh.use_nodes = True; t = mh.node_tree; t.nodes.clear()
    o_ = t.nodes.new("ShaderNodeOutputMaterial"); b_ = t.nodes.new("ShaderNodeBsdfPrincipled"); t.links.new(b_.outputs[0], o_.inputs[0])
    tx = t.nodes.new("ShaderNodeTexImage"); tx.image = img; tx.interpolation = 'Linear'; t.links.new(tx.outputs[0], b_.inputs["Base Color"]); t.links.new(tx.outputs[1], b_.inputs["Alpha"])
    b_.inputs["Roughness"].default_value = 0.52; b_.inputs["Specular IOR Level"].default_value = 0.4
    mh.surface_render_method = 'DITHERED'; mh.use_backface_culling = False
else:
    mh = bpy.data.materials["tiny_human_v3d_head2_hair"]

'''
s = s[:a] + new + s[b:]
open("j_hair.py", "w", encoding="utf-8").write(s)
