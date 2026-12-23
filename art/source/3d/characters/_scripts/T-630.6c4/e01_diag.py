# T-630.6c4 e01: diagnostico de materiales por poligono, colores y nodos desde el .blend guardado.
# blender -b --python e01_diag.py -- <blend>
import sys
import bpy
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
def s2l(c): return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
def l2s(c): return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
def hx(c): return '#%02X%02X%02X' % tuple(int(round(max(0, min(1, l2s(x))) * 255)) for x in c[:3])
rig = bpy.data.objects['TinyHuman_body.rig']
print("[P] pose_position", rig.data.pose_position, "action", rig.animation_data.action.name if rig.animation_data and rig.animation_data.action else None)
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type != 'MESH' or o.name.startswith('stage'): continue
    me = o.data
    cnt = {}
    for p in me.polygons: cnt[p.material_index] = cnt.get(p.material_index, 0) + 1
    ms = []
    for i, s in enumerate(o.material_slots):
        m = s.material
        if m is None: ms.append((i, None, cnt.get(i, 0))); continue
        b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) if m.use_nodes else None
        col = tuple(b.inputs['Base Color'].default_value) if b else None
        linked = b.inputs['Base Color'].is_linked if b else None
        ms.append((i, m.name, cnt.get(i, 0), hx(col) if col else None, 'lin', tuple(round(x, 4) for x in col[:3]) if col else None, 'linked' if linked else 'flat', 'r', round(b.inputs['Roughness'].default_value, 2) if b else None, 'met', round(b.inputs['Metallic'].default_value, 2) if b else None))
    print("[O]", o.name.ljust(24), "verts", len(me.vertices), "polys", len(me.polygons), "mods", [m.type for m in o.modifiers], "parent", o.parent.name if o.parent else None)
    for m in ms: print("      slot", m)
# nodos de los materiales del torno
for n in ('equip_winch', 'equip_thread'):
    o = bpy.data.objects[n]
    for s in o.material_slots:
        m = s.material
        print("[N]", n, m.name, [(nd.type, nd.name) for nd in m.node_tree.nodes])
        for l in m.node_tree.links: print("     link", l.from_node.name, l.from_socket.name, "->", l.to_node.name, l.to_socket.name)
sc = bpy.context.scene
print("[E] engine", sc.render.engine, "view", sc.view_settings.view_transform, "look", sc.view_settings.look)
