# T-630.6c15 a00: estado actual del uso (solo lectura): barrena, muñecas, pies, llama y lampara.
# blender -b --python a00_inspect.py -- <blend>
import sys
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c12")
a = sys.argv[sys.argv.index('--') + 1:]
import bpy
bpy.ops.wm.open_mainfile(filepath=a[0])
bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
from p12lib import *
S = Skel()
root = ob('carburo_hand_drill'); Mw = root.matrix_world
print('[I] barrena loc mm', [round(v * 1000, 2) for v in Mw.translation], 'rot', [[round(v, 3) for v in r] for r in Mw.to_3x3()], 'esc', [round(v, 3) for v in Mw.to_scale()])
print('[I] piezas barrena', [(o.name, o.type, o.parent.name if o.parent else None) for o in bpy.data.objects if o.name.startswith('carburo_')])
for o in bpy.data.objects:
    if any(k in o.name for k in ('lamp', 'c7_', 'llama', 'reflector')):
        P, T = evm(o) if o.type == 'MESH' else ([], [])
        bb = ([round(min(p[i] for p in P), 2) for i in range(3)], [round(max(p[i] for p in P), 2) for i in range(3)]) if P else None
        print('[L]', o.name, o.type, 'hide_render', o.hide_render, 'hide_vp', o.hide_viewport, 'par', o.parent.name if o.parent else None, 'mats', [m.name for m in o.data.materials] if o.type == 'MESH' else '', 'bb', bb)
        if o.type == 'MESH':
            for m in o.data.materials:
                if m and m.use_nodes:
                    for n in m.node_tree.nodes:
                        if n.type == 'BSDF_PRINCIPLED': print('     principled emis', [round(x, 3) for x in n.inputs['Emission Color'].default_value][:3], 'str', n.inputs['Emission Strength'].default_value, 'alpha', n.inputs['Alpha'].default_value, 'base', [round(x, 3) for x in n.inputs['Base Color'].default_value][:3])
                        elif n.type == 'EMISSION': print('     emission', [round(x, 3) for x in n.inputs[0].default_value][:3], n.inputs[1].default_value)
print('[L] empty lamp_socket', [round(v * 1000, 2) for v in bpy.data.objects['lamp_socket'].matrix_world.translation] if 'lamp_socket' in bpy.data.objects else None)
for side in ('l', 'r'):
    sfx = '_' + side; c0 = {}
    Pp = S.pose('lowerarm' + sfx, c0); Ah = (Pp @ S.Rel['hand' + sfx]).to_3x3(); Bh = (Ah.inverted() @ S.pose('hand' + sfx, c0).to_3x3()).to_euler('XZY')
    print('[W] muneca', side, 'flex', round(math.degrees(Bh[0])), 'desv', round(math.degrees(Bh[2])), 'giro', round(math.degrees(Bh[1])))
# suelas
for side in ('l', 'r'):
    for n in ('outfit_soles', 'outfit_boots'):
        pass
so = bpy.data.objects.get('outfit_soles')
if so:
    P, T = evm(so); print('[F] suela z min mm', round(min(p.z for p in P), 3), 'x<0', round(min(p.z for p in P if p.x < OFF.x), 3), 'x>0', round(min(p.z for p in P if p.x >= OFF.x), 3))
bpy.context.view_layer.update()
print('[I] OFF', [round(v, 2) for v in OFF])
