# T-630.6c10 a04: SOLO LECTURA. Cajas locales de cada pieza de la barrena en drill_stored y drill_ready, y vertices altos (z>10.5).
import sys
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c10")
from c10lib import *
bpy.ops.wm.open_mainfile(filepath=DRILL)
root = ob('carburo_hand_drill'); inv = root.matrix_world.inverted()
print('root matrix', [tuple(round(x, 4) for x in r) for r in root.matrix_world])
for act in ('drill_stored', 'drill_ready'):
    ob('carburo_drill_crank_arm2').animation_data.action = bpy.data.actions[act]; bpy.context.view_layer.update(); print('=====', act)
    for o in sorted(bpy.data.objects, key=lambda o: o.name):
        if o.type != 'MESH': continue
        P, T = evm(o); L = [inv @ (p * MM) / MM for p in P]
        print('%-28s par %-22s tris %4d  x %6.1f..%6.1f  y %6.1f..%6.1f  z %6.1f..%6.1f' % (o.name, o.parent.name if o.parent else '-', len(T), min(v.x for v in L), max(v.x for v in L), min(v.y for v in L), max(v.y for v in L), min(v.z for v in L), max(v.z for v in L)))
    if act == 'drill_stored':
        for o in bpy.data.objects:
            if o.type == 'MESH':
                P, T = evm(o); H = [inv @ (p * MM) / MM for p in P]; H = [v for v in H if v.z > 10.0]
                if H: print('  altos', o.name, len(H), 'x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (min(v.x for v in H), max(v.x for v in H), min(v.y for v in H), max(v.y for v in H), min(v.z for v in H), max(v.z for v in H)))
for o in bpy.data.objects:
    if o.animation_data: print('anim', o.name, o.animation_data.action.name if o.animation_data.action else None)
a2 = ob('carburo_drill_crank_arm2'); print('arm2 rot mode', a2.rotation_mode, 'loc', tuple(round(x / MM, 2) for x in a2.location), 'rot', tuple(round(math.degrees(x), 1) for x in a2.rotation_euler))
a1 = ob('carburo_drill_crank'); print('crank loc', tuple(round(x / MM, 2) for x in a1.location), 'rot', tuple(round(math.degrees(x), 1) for x in a1.rotation_euler), 'parent', a1.parent.name if a1.parent else None)
for ac in bpy.data.actions: print('action', ac.name, tuple(ac.frame_range))
