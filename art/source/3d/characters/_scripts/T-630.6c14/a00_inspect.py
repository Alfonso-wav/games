# T-630.6c14 a00: inventario de equipo: cajas en mundo, en local de la barrena, tris, padres; perfil de la espalda (y max de ropa) por x,z. Solo lectura.
import sys
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c10")
from c10lib import *
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); bpy.context.view_layer.update()
sock = ob('barrena_socket'); I = sock.matrix_world.inverted()
print('[S] socket', [[round(v, 3) for v in r] for r in sock.matrix_world])
def box(P): return ' '.join('%s %.1f..%.1f' % (n, min(p[i] for p in P), max(p[i] for p in P)) for i, n in enumerate('xyz'))
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type != 'MESH':
        if o.name.startswith(('barrena', 'carburo', 'lamp', 'c7')): print('[E]', o.name, o.type, o.parent.name if o.parent else None, o.parent_type, o.parent_bone)
        continue
    P, T = evm(o); s = '[O] %-28s t%5d %s | par %s mat %s hide %s' % (o.name, len(T), box(P), o.parent.name if o.parent else None, [m.name for m in o.data.materials if m], o.hide_render)
    print(s)
    if o.name.startswith('carburo_'): print('      local', box([(I @ (p * MM)) / MM for p in P]))
M = [o for o in bpy.data.objects if ismesh(o)]
C = tree_of([o for o in M if o.name.startswith(('v4_', 'TinyHuman_body', 'outfit', 'equip_', 'c7_cartuchos', 'c7_casco', 'c7_banda'))])[0]
print('[Y] espalda y por x (col) y z (fila)'); xs = list(range(-20, 21, 2)); print('      ' + ''.join('%6d' % x for x in xs))
for z in range(96, 38, -2):
    r = ''
    for x in xs:
        h = C.ray_cast(Vector((x, 60, z)), Vector((0, -1, 0)), 100); r += '%6.1f' % h[0].y if h[0] is not None else '     .'
    print('[Y]%3d ' % z + r)
