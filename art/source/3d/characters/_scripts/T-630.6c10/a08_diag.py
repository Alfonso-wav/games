# T-630.6c10 a08: SOLO LECTURA. Deposito: holgura con la espalda por z, normales hacia dentro, grietas (caras degeneradas/duplicadas); cartuchos; hebilla.
import sys
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c10")
from c10lib import *
import bmesh
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
rig = ob('TinyHuman_body.rig'); rig.data.pose_position = 'POSE'; bpy.context.view_layer.update()
CL = lambda n: n.startswith(('v4_', 'outfit')) or n in ('TinyHuman_body',)
TB = tree_of([o for o in bpy.data.objects if ismesh(o) and CL(o.name)])[0]
tank = [o for o in bpy.data.objects if ismesh(o) and o.name.startswith('c7_gasogeno')]
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type == 'MESH' and o.name.startswith(('c7_', 'v4_hebilla')):
        P, T = evm(o); print('%-26s tris %4d verts %4d mat %s' % (o.name, len(T), len(P), [m.name for m in o.data.materials]))
body = ob('c7_gasogeno'); P, T = evm(body)
cx = sum(p.x for p in P) / len(P); cy = sum(p.y for p in P) / len(P); print('eje deposito aprox', round(cx, 2), round(cy, 2), 'z', round(min(p.z for p in P), 1), round(max(p.z for p in P), 1))
# holgura por z: distancia minima de la superficie del deposito (mitad hacia el cuerpo) al cuerpo
for z in range(54, 76, 3):
    m = 1e9; at = None
    for p in P:
        if abs(p.z - z) < 1.2:
            r = TB.find_nearest(p)
            if r[0] is not None and r[3] < m: m = r[3]; at = p
    print('z %d holgura min al cuerpo %.2f en (%.1f,%.1f)' % (z, m, at.x, at.y) if at else 'z %d -' % z)
# normales hacia dentro / degeneradas / duplicadas por pieza
for o in tank:
    me = o.data; mw = o.matrix_world; inn = 0; tot = 0; deg = 0
    ax = Vector((cx, cy))
    for pl in me.polygons:
        c = mw @ pl.center / MM; n = (mw.to_3x3() @ pl.normal); rad = Vector((c.x - cx, c.y - cy, 0))
        if pl.area / MM / MM < 1e-4: deg += 1
        tot += 1
        if rad.length > 1e-3 and rad.normalized().dot(Vector((n.x, n.y, 0))) < 0 and o.name in ('c7_gasogeno', 'c7_gasogeno_cal'): inn += 1
    keys = {}
    for pl in me.polygons: keys[tuple(sorted(pl.vertices))] = keys.get(tuple(sorted(pl.vertices)), 0) + 1
    dup = sum(1 for v in keys.values() if v > 1)
    bm = bmesh.new(); bm.from_mesh(me); nm = sum(1 for e in bm.edges if not e.is_manifold); bm.free()
    print('%-24s caras %4d hacia dentro %d degeneradas %d duplicadas %d bordes abiertos %d' % (o.name, tot, inn, deg, dup, nm))
# cartuchos: caras y rango de z de vidrio vs relleno
for n in ('c7_cartuchos_vidrio', 'c7_cartuchos_carburo'):
    o = ob(n); P, T = evm(o); print(n, 'z', round(min(p.z for p in P), 2), round(max(p.z for p in P), 2), 'x', round(min(p.x for p in P), 2), round(max(p.x for p in P), 2))
    zs = sorted(set(round(p.z, 1) for p in P)); print('  niveles z', zs)
print('socket parent', ob('barrena_socket').parent.name, ob('barrena_socket').parent_type, ob('barrena_socket').parent_bone)
