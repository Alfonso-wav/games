# T-630.6c13 a03: SOLO LECTURA. Por (x,z): y de la espalda, y de las correas del deposito (min/max por rayo), y minima del deposito y de la barrena.
import sys
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c10")
from c10lib import *
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
rig = ob('TinyHuman_body.rig'); rig.data.pose_position = 'POSE'; bpy.context.view_layer.update()
M = [o for o in bpy.data.objects if ismesh(o) and o.name != 'hair_cards_full']
BK = tree_of([o for o in M if o.name.startswith(('v4_coraza', 'v4_cinturon', 'v4_diagonal', 'v4_rodete', 'v4_yugo', 'v4_hombrera', 'TinyHuman_body', 'v4_mangas', 'v4_ataduras', 'v4_parche', 'v4_grapas', 'v4_correa'))])[0]
ST = tree_of([ob('c7_gasogeno_correas')])[0]
TK = tree_of([ob(n) for n in ('c7_gasogeno', 'c7_gasogeno_tapa', 'c7_gasogeno_valvula', 'c7_gasogeno_cal', 'c7_gasogeno_costura')])[0]
DR = tree_of([o for o in M if o.name.startswith('carburo_')])[0]
def first(T, x, z):
    h = T.ray_cast(Vector((x, 40, z)), Vector((0, -1, 0)), 80); return h[0].y if h[0] is not None else None
f = lambda v: '  -- ' if v is None else '%5.1f' % v
print('[A] cols x:', ' '.join('%5.1f' % x for x in range(-12, 13, 3)))
for z in range(46, 88, 3):
    print('[A] z %2d back ' % z, ' '.join(f(first(BK, x, z)) for x in range(-12, 13, 3)))
    print('[A]      strap', ' '.join(f(first(ST, x, z)) for x in range(-12, 13, 3)))
    print('[A]      tank ', ' '.join(f(first(TK, x, z)) for x in range(-12, 13, 3)))
    print('[A]      drill', ' '.join(f(first(DR, x, z)) for x in range(-12, 13, 3)))
# correas: caras mas altas en +y (espalda) vs pegadas
P, Tr = evm(ob('c7_gasogeno_correas'))
for zc in (58, 62, 66, 70):
    ys = [p.y for p in P if abs(p.z - zc) < 1.0 and abs(p.x) < 8]; print('[S] z', zc, 'verts strap |x|<8: y min %.2f max %.2f n %d' % (min(ys), max(ys), len(ys)) if ys else 'none')
