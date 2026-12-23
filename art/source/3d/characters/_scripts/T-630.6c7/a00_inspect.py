# T-630.6c7 a00: inspeccion del .blend comun: materiales, colecciones, caja de cabeza/pelo/torso.
# blender -b --python a00_inspect.py -- <blend>
import sys
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c1")
from rlib import *
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
def hx(c): return '#%02X%02X%02X' % tuple(round(((x * 12.92) if x <= .0031308 else 1.055 * x ** (1 / 2.4) - .055) * 255) if False else round((12.92 * x if x <= .0031308 else 1.055 * x ** (1 / 2.4) - .055) * 255) for x in c[:3])
for m in bpy.data.materials:
    if m.use_nodes:
        b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if b: print('[M]', m.name.ljust(26), hx(b.inputs['Base Color'].default_value), 'r', round(b.inputs['Roughness'].default_value, 2), 'm', round(b.inputs['Metallic'].default_value, 2), 'users', m.users)
for c in bpy.data.collections: print('[C]', c.name, [o.name for o in c.objects][:6], len(c.objects), 'hide', c.hide_render)
dg = bpy.context.evaluated_depsgraph_get()
def bb(n):
    o = bpy.data.objects[n]; oe = o.evaluated_get(dg); me = oe.to_mesh(); P = [oe.matrix_world @ v.co / MM for v in me.vertices]; oe.to_mesh_clear()
    return [tuple(round(min(p[i] for p in P), 1) for i in range(3)), tuple(round(max(p[i] for p in P), 1) for i in range(3))]
for n in ('TinyHuman_body', 'hair_cards', 'beard_strands', 'brow_strands', 'v4_rodete', 'v4_coraza', 'v4_hombrera', 'v4_geofono_tubo', 'v4_hebilla', 'equip_winch', 'v4_correa_torno', 'v4_yugo'): print('[BB]', n, bb(n))
rig = bpy.data.objects['TinyHuman_body.rig']; print('[R]', rig.data.pose_position, [b.name for b in rig.data.bones if 'head' in b.name or 'neck' in b.name or 'spine' in b.name], 'parents', [o.name for o in bpy.data.objects if o.parent][:5])
print('[O]', [(o.name, o.type) for o in bpy.data.objects if o.type != 'MESH'])
print('[S]', bpy.context.scene.unit_settings.scale_length, bpy.context.scene.frame_current, rig.animation_data.action.name if rig.animation_data and rig.animation_data.action else None)
