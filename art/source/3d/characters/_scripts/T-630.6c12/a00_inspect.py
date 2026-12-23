# T-630.6c12 a00: inventario de base y barrena (solo lectura)
import sys
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c10")
from c10lib import *
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); bpy.context.view_layer.update()
def box(P): return ' '.join('%s %.1f..%.1f' % (n, min(p[i] for p in P), max(p[i] for p in P)) for i, n in enumerate('xyz'))
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type == 'MESH':
        P, T = evm(o); print('[O] %-28s t%5d %s | par %s/%s hide %s mods %s' % (o.name, len(T), box(P) if P else '-', o.parent.name if o.parent else None, o.parent_type, o.hide_render, [m.type for m in o.modifiers]))
    else:
        print('[E]', o.name, o.type, o.parent.name if o.parent else None, [round(v * 1000, 2) for v in o.matrix_world.translation], o.animation_data.action.name if o.animation_data and o.animation_data.action else None)
print('[A] actions', [x.name for x in bpy.data.actions])
rig = bpy.data.objects.get('TinyHuman_body.rig')
if rig:
    print('rig action', rig.animation_data.action.name if rig.animation_data and rig.animation_data.action else None)
    for pb in rig.pose.bones:
        h = rig.matrix_world @ pb.head; t = rig.matrix_world @ pb.tail
        print('[B] %-14s par %-12s head %6.2f %6.2f %6.2f tail %6.2f %6.2f %6.2f %s q %s' % (pb.name, pb.parent.name if pb.parent else '-', *(h * 1000), *(t * 1000), pb.rotation_mode, tuple(round(x, 3) for x in pb.rotation_quaternion)))
