# T-630.6c13 a00: SOLO LECTURA. Objetos del equipo, bbox en mm, materiales, y contorno de la espalda por altura.
import sys
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c10")
from c10lib import *
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
rig = ob('TinyHuman_body.rig'); rig.data.pose_position = 'POSE'; bpy.context.view_layer.update()
for o in sorted([o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render], key=lambda o: o.name):
    P, T = evm(o)
    if not P: continue
    mats = [m.name for m in o.data.materials]
    print('[O] %-26s tris %5d x %6.1f..%6.1f y %6.1f..%6.1f z %6.1f..%6.1f %s' % (o.name, len(T), min(p.x for p in P), max(p.x for p in P), min(p.y for p in P), max(p.y for p in P), min(p.z for p in P), max(p.z for p in P), mats))
for n in ('c2_cuero', 'c2_acero', 'c2_varilla', 'c2_laton'):
    print('[MAT]', n, n in bpy.data.materials)
print('[MAT] todos', [m.name for m in bpy.data.materials if m.name.startswith('c')])
# contorno de la espalda (ropa del torso): y max de cada franja z, para x en -10..10
cl = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(('v4_coraza', 'v4_cinturon', 'v4_diagonal', 'v4_rodete', 'v4_yugo', 'v4_hombrera', 'TinyHuman_body', 'outfit'))]
TR = tree_of(cl)[0]
print('[BK] espalda: y de la ropa visto desde +y (rayos en -y desde y=30)')
for z in range(44, 90, 4):
    row = []
    for x in range(-14, 15, 3):
        h = TR.ray_cast(Vector((x, 30, z)), Vector((0, -1, 0)), 60)
        row.append('%5.1f' % h[0].y if h[0] is not None else '  -- ')
    print('[BK] z %2d  %s' % (z, ' '.join(row)))
print('[BK] columnas x = ' + ' '.join('%5d' % x for x in range(-14, 15, 3)))
