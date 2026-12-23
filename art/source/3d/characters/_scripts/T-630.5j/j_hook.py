# hook de diagnostico para e_render (exec tras abrir el .blend). Variante en J_VAR.
import os
v = os.environ.get("J_VAR", "base")
hc = bpy.data.objects["hair_cards"]; m = bpy.data.materials["tiny_human_v3d_head2_hair"]; t = m.node_tree
b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
if v == "noshadow":
    hc.visible_shadow = False
if v == "nospec":
    b.inputs["Specular IOR Level"].default_value = 0.0; b.inputs["Roughness"].default_value = 1.0
if v == "flatlit":
    for l in list(b.inputs["Base Color"].links): t.links.remove(l)
    b.inputs["Base Color"].default_value = (0.12, 0.08, 0.05, 1)
if v == "noskinshadow":
    bpy.data.objects["TinyHuman_body"].visible_shadow = False
if v == "opaque":
    for l in list(b.inputs["Alpha"].links): t.links.remove(l)
if v == "term":
    hc.cycles.shadow_terminator_offset = 0.0 if False else 0.0
    try:
        hc.shadow_terminator_geometry_offset = 0.5; hc.shadow_terminator_offset = 0.5
    except Exception as e: print("term err", e)
if v == "flatshade":
    for p in hc.data.polygons: p.use_smooth = False
if v == "cull":
    m.use_backface_culling = True
