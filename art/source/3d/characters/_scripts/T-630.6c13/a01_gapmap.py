# T-630.6c13 a01: SOLO LECTURA. Mapa de huecos espalda -> equipo: para cada (x,z), y de la ropa/cuerpo por detras y el primer equipo hacia +y.
import sys
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c10")
from c10lib import *
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
rig = ob('TinyHuman_body.rig'); rig.data.pose_position = 'POSE'; bpy.context.view_layer.update()
M = [o for o in bpy.data.objects if ismesh(o) and o.name != 'hair_cards_full']
BK = tree_of([o for o in M if o.name.startswith(('v4_coraza', 'v4_cinturon', 'v4_diagonal', 'v4_rodete', 'v4_yugo', 'v4_hombrera', 'TinyHuman_body', 'v4_mangas', 'v4_ataduras', 'v4_parche', 'v4_grapas'))])[0]
EQ = tree_of([o for o in M if o.name.startswith(('carburo_', 'c7_gasogeno', 'c11_', 'c13_'))])[0]
XS = list(range(-20, 21, 2)); ZS = list(range(38, 100, 3))
print('[G] gap (mm) desde la espalda hasta el primer equipo (z filas, x columnas)    x: ' + ' '.join('%4d' % x for x in XS))
for z in reversed(ZS):
    row = []
    for x in XS:
        h = BK.ray_cast(Vector((x, 40, z)), Vector((0, -1, 0)), 80)
        if h[0] is None: row.append('  . '); continue
        yb = h[0].y; e = EQ.ray_cast(Vector((x, yb + 0.02, z)), Vector((0, 1, 0)), 60)
        row.append('%4.1f' % (e[3] + 0.02) if e[0] is not None else '  - ')
    print('[G] z %3d  %s' % (z, ' '.join(row)))
print('[G] y espalda:')
for z in reversed(ZS):
    row = []
    for x in XS:
        h = BK.ray_cast(Vector((x, 40, z)), Vector((0, -1, 0)), 80); row.append('%4.1f' % h[0].y if h[0] is not None else '  . ')
    print('[Y] z %3d  %s' % (z, ' '.join(row)))
