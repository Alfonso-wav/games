# T-630.6c5 i01: diagnostico del blend: cajas, islas sueltas, materiales, huesos y estado de pose.
# blender -b --python i01_diag.py -- <blend>
import sys
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c1")
from rlib import *
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
rig = bpy.data.objects['TinyHuman_body.rig']
print("[A] accion", rig.animation_data.action.name if rig.animation_data and rig.animation_data.action else None, [x.name for x in bpy.data.actions], "pos", rig.data.pose_position)
def ev(n):
    o = bpy.data.objects[n]; oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); P = [(oe.matrix_world @ v.co) / MM for v in me.vertices]; oe.to_mesh_clear(); return P
f2 = lambda P: ([round(min(p[i] for p in P), 1) for i in range(3)], [round(max(p[i] for p in P), 1) for i in range(3)])
names = [o.name for o in bpy.data.objects if o.type == 'MESH' and (o.name.startswith(('v4_', 'outfit', 'equip')) or o.name == 'TinyHuman_body')]
for pose in ('REST', 'POSE'):
    rig.data.pose_position = pose; bpy.context.view_layer.update()
    for n in names: print("[B]", pose, n.ljust(24), *f2(ev(n)))
    for s in 'lr':
        for b in ('clavicle_', 'upperarm_', 'lowerarm_', 'hand_', 'thigh_'):
            pb = rig.pose.bones.get(b + s)
            if pb: print("[H]", pose, b + s, [round(x, 1) for x in (rig.matrix_world @ pb.head) / MM], [round(x, 1) for x in (rig.matrix_world @ pb.tail) / MM])
def islands(o):
    bm = bmesh.new(); bm.from_mesh(o.data); seen = set(); out = []
    for v in bm.verts:
        if v in seen: continue
        st = [v]; seen.add(v); comp = []
        while st:
            x = st.pop(); comp.append(x)
            for e in x.link_edges:
                y = e.other_vert(x)
                if y not in seen: seen.add(y); st.append(y)
        P = [(o.matrix_world @ x.co) / MM for x in comp]; mats = {f.material_index for x in comp for f in x.link_faces}
        out.append((len(comp), f2(P), [o.material_slots[m].material.name for m in mats if m < len(o.material_slots)]))
    nb = sum(1 for e in bm.edges if e.is_boundary); bm.free(); return out, nb
for n in names:
    if n == 'TinyHuman_body': continue
    o = bpy.data.objects[n]; I, nb = islands(o); print("[I]", n, "islas", len(I), "aristas de borde", nb, "mods", [(m.type, getattr(m, 'thickness', None)) for m in o.modifiers])
    if n.startswith('equip') or n in ('v4_mangas', 'v4_hombrera', 'v4_hombrera_remaches', 'v4_correa_torno', 'v4_diagonal'):
        for i in I: print("[I]    ", *i)
def lin2hex(c): return '#' + ''.join('%02X' % round(255 * (x * 12.92 if x <= .0031308 else 1.055 * x ** (1 / 2.4) - .055)) for x in c[:3])
for m in bpy.data.materials:
    if not m.users or not m.node_tree: continue
    us = [n for n in names if m.name in [s.material.name for s in bpy.data.objects[n].material_slots if s.material]]
    if not us: continue
    for nd in m.node_tree.nodes:
        if nd.type == 'BSDF_PRINCIPLED':
            i = nd.inputs; print("[M]", m.name.ljust(22), lin2hex(i['Base Color'].default_value), "enlazado", [l.from_node.type + ':' + l.from_node.name for l in i['Base Color'].links], "met", round(i['Metallic'].default_value, 2), "rug", round(i['Roughness'].default_value, 2), "emis", round(i['Emission Strength'].default_value, 2), "sss", round(i['Subsurface Weight'].default_value, 2), us)
        elif nd.type in ('MIX_RGB', 'MIX', 'VALTORGB', 'ATTRIBUTE', 'TEX_IMAGE'): print("[M]     ", nd.type, nd.name, getattr(nd, 'attribute_name', ''), [lin2hex(x.default_value) for x in nd.inputs if x.type == 'RGBA'], nd.image.name if nd.type == 'TEX_IMAGE' and nd.image else '')
print("[E]", bpy.context.scene.view_settings.view_transform, bpy.context.scene.view_settings.exposure)
