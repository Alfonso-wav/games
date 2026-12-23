# T-630.6c1 d31: la quemadura del cuello: materiales y atributos del cuerpo (solo lectura)
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from rlib import *
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v4_common.blend")
b = bpy.data.objects['TinyHuman_body']
print("[Q] mats", [m.name for m in b.data.materials], "attrs", [(a.name, a.domain) for a in b.data.attributes])
for m in b.data.materials:
    if m and m.use_nodes:
        print("[Q]", m.name, [(n.type, n.name) for n in m.node_tree.nodes][:30])
print("[Q] vgroups burn?", [g.name for g in b.vertex_groups if any(k in g.name.lower() for k in ('burn', 'scar', 'quem', 'mask'))])
print("[Q] scarf mat", [(m.name, tuple(m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value)) for m in bpy.data.objects['v4_rodete'].data.materials])
