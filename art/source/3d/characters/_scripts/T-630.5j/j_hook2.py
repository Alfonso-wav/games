# hook: variantes de la piel para medir el brillo de la quemadura. J_VAR2 = nonormal | rough | base
import os
v = os.environ.get("J_VAR2", "base")
sk = bpy.data.materials["tiny_human_skin"]; t = sk.node_tree
b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
if v == "nonormal":
    for n in t.nodes:
        if n.type == "NORMAL_MAP":
            for l in list(n.outputs["Normal"].links): t.links.remove(l)
if v == "rough":
    for l in list(b.inputs["Roughness"].links): t.links.remove(l)
    b.inputs["Roughness"].default_value = 0.8
print("[HK2]", v, [n.type for n in t.nodes])
