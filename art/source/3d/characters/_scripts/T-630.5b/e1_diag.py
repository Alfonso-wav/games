# T-630.5b: diagnostico de las vetas de la piel: variante sin normal y variante sin albedo.
import bpy
for tag in ("N", "A"):
    bpy.ops.wm.open_mainfile(filepath="C:/Users/usuario/humano_lab/t5b/stageB.blend")
    if tag == "N": print("OBJS", [o.name for o in bpy.data.objects if o.type == 'MESH'][:40])
    sk = bpy.data.materials["tiny_human_skin"]; nt = sk.node_tree
    for n in list(nt.nodes):
        if n.type == 'NORMAL_MAP' and tag == "N": n.inputs["Strength"].default_value = 0.0
        if n.type == 'TEX_IMAGE' and tag == "A" and "albedo" in n.image.name:
            for l in list(nt.links):
                if l.from_node == n:
                    to = l.to_socket; nt.links.remove(l); to.default_value = (0.5, 0.38, 0.32, 1)
    bpy.ops.wm.save_as_mainfile(filepath=f"C:/Users/usuario/humano_lab/t5b/diag{tag}.blend")
