import re
s = open("i2_render.py", encoding="utf8").read()
s = s.replace("# T-630.5i:", "# T-630.5i2 (copia de i2_render de 5i con: KMUL por entorno = factor de luz, modo 'nonormal' que desconecta el mapa de normales de todos los materiales).\n# T-630.5i:", 1)
s = s.replace("K = 0.057; c = Vector((0, 0, 0.05))", "K = 0.057; c = Vector((0, 0, 0.05)); KM = float(os.environ.get('KMUL', '1'))")
s = s.replace("230 * K * K,", "230 * KM * K * K,").replace("260 * K * K,", "260 * KM * K * K,")
s = s.replace("if \"clay\" in mode:", """if "nonormal" in mode:
    for mt in bpy.data.materials:
        if mt.use_nodes:
            for n in list(mt.node_tree.nodes):
                if n.type == 'NORMAL_MAP':
                    for l in list(n.outputs[0].links): mt.node_tree.links.remove(l)
if "clay" in mode:""")
open("i2_render.py", "w", encoding="utf8").write(s)
