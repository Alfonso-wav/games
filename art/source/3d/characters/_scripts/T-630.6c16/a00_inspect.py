# T-630.6c16 a00: inventario de solo lectura. blender -b --python a00_inspect.py -- <blend>
import bpy, sys
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0]); bpy.context.scene.frame_set(1)
dg = bpy.context.evaluated_depsgraph_get(); rig = bpy.data.objects['TinyHuman_body.rig']
print('[I] rig', rig.matrix_world, 'pos', rig.data.pose_position, 'objetos', len(bpy.data.objects))
root = None
for o in bpy.data.objects:
    if o.type == 'MESH':
        oe = o.evaluated_get(dg); me = oe.to_mesh(); P = [oe.matrix_world @ v.co * 1000 for v in me.vertices]; me.calc_loop_triangles(); nt = len(me.loop_triangles); oe.to_mesh_clear()
        if not P: continue
        lo = [round(min(p[i] for p in P), 1) for i in range(3)]; hi = [round(max(p[i] for p in P), 1) for i in range(3)]
        print('[O]', o.name, nt, lo, hi, 'par', o.parent.name if o.parent else None, o.parent_type, o.parent_bone, 'mods', [(m.type, m.name) for m in o.modifiers], 'mat', [m.name for m in o.data.materials if m][:6], 'hide', o.hide_render)
    else: print('[N]', o.name, o.type, [round(v * 1000, 2) for v in o.matrix_world.translation], o.parent.name if o.parent else None)
for pb in rig.pose.bones:
    if any(k in pb.name for k in ('arm', 'hand', 'thumb', 'index', 'middle', 'ring', 'pinky', 'shoulder', 'clav')):
        M = rig.matrix_world @ pb.matrix
        print('[B]', pb.name, 'h', [round(v * 1000, 2) for v in (rig.matrix_world @ pb.head)], 't', [round(v * 1000, 2) for v in (rig.matrix_world @ pb.tail)], 'x', [round(v, 2) for v in M.col[0][:3]], 'z', [round(v, 2) for v in M.col[2][:3]])
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith('carburo_') and any(k in o.name for k in ('asa', 'empu', 'fiador', 'culata', 'grip', 'handle', 'trigger', 'bastidor', 'frame')):
        oe = o.evaluated_get(dg); me = oe.to_mesh()
        print('[D]', o.name, 'M', [[round(x, 4) for x in r] for r in oe.matrix_world]); L = [v.co * 1000 for v in me.vertices]
        lo = [round(min(p[i] for p in L), 2) for i in range(3)]; hi = [round(max(p[i] for p in L), 2) for i in range(3)]; print('    local', lo, hi)
        if len(L) < 90: print('    V', [tuple(round(c, 1) for c in (oe.matrix_world @ v.co) * 1000) for v in me.vertices])
        oe.to_mesh_clear()
