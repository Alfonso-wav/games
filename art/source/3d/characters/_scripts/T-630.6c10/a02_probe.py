# T-630.6c10 a02: SOLO LECTURA. Superficie de la espalda (y maxima) por rejilla x,z contra cuerpo+ropa, y contra equipo (deposito, cartuchos, tubo, casco).
# blender -b --python a02_probe.py -- <carburo.blend>
import sys, math
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c1")
from rlib import *
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
ob = lambda n: bpy.data.objects[n]; rig = ob('TinyHuman_body.rig')
rig.data.pose_position = 'POSE'; bpy.context.view_layer.update()
def ismesh(o): return o.type == 'MESH' and not (o.users_collection and o.users_collection[0].name.startswith('_cabeza')) and not o.hide_render
def ev(o):
    oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); me.calc_loop_triangles()
    P = [oe.matrix_world @ v.co / MM for v in me.vertices]; T = [tuple(t.vertices) for t in me.loop_triangles]; oe.to_mesh_clear(); return P, T
def tree(pred):
    V = []; Tr = []
    for o in bpy.data.objects:
        if ismesh(o) and pred(o.name):
            P, T = ev(o); b = len(V); V += P; Tr += [(x + b, y + b, z + b) for x, y, z in T]
    return BVHTree.FromPolygons(V, Tr), V
CL = lambda n: n.startswith(('v4_coraza', 'v4_rodete', 'v4_hombrera', 'v4_yugo', 'v4_cinturon', 'v4_diagonal', 'v4_parche', 'v4_grapas', 'v4_correa', 'v4_hebilla')) or n in ('TinyHuman_body', 'outfit_trousers', 'outfit_jacket') or n.startswith('outfit')
TB, _ = tree(CL)
TE, _ = tree(lambda n: n.startswith('c7_gasogeno') or n.startswith('c7_cartuchos'))
TH, _ = tree(lambda n: n.startswith(('c7_casco', 'c7_lampara', 'c7_banda', 'c7_barbuquejo', 'v4_rodete')) or n in ('TinyHuman_head',))
print('malla cuerpo/ropa:', sorted(o.name for o in bpy.data.objects if ismesh(o) and CL(o.name)))
print('socket barrena', [round(x * 1000, 2) for x in ob('barrena_socket').matrix_world.translation], [round(math.degrees(x), 1) for x in ob('barrena_socket').matrix_world.to_euler()], 'local rot', [round(math.degrees(x), 1) for x in ob('barrena_socket').rotation_euler], ob('barrena_socket').rotation_mode)
def back(T, x, z):
    h = T.ray_cast(Vector((x, 60, z)), Vector((0, -1, 0)), 120.0)
    return h[0].y if h[0] is not None else None
zs = [38, 45, 52, 60, 68, 76, 84, 90, 96, 102]; xs = [-22, -18, -14, -10, -6, -2, 2]
for lbl, T in (('cuerpo/ropa', TB), ('deposito/cartuchos', TE), ('casco/cabeza', TH)):
    print('--- y de la superficie mas atras (mm) %s; filas z, columnas x %s' % (lbl, xs))
    for z in zs: print('z %3d:' % z, ' '.join(('%6.1f' % back(T, x, z)) if back(T, x, z) is not None else '   -- ' for x in xs))
# alturas en pose
allz = [p.z for o in bpy.data.objects if ismesh(o) for p in ev(o)[0]]; print('z min %.2f max %.2f' % (min(allz), max(allz)))
