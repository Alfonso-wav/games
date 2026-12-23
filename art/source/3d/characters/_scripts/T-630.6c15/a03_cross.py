# T-630.6c15 a03: cruces (pares de triangulos que se cortan) de brazos, mangas y barrena contra torso, geofono, correas y cinturon. Solo lectura.
# blender -b --python a03_cross.py -- <blend>
import sys
a = sys.argv[sys.argv.index('--') + 1:]
import bpy
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=a[0]); bpy.context.scene.frame_set(1)
dg = bpy.context.evaluated_depsgraph_get()
def tree(o):
    oe = o.evaluated_get(dg); me = oe.to_mesh(); V = [oe.matrix_world @ v.co for v in me.vertices]; me.calc_loop_triangles(); T = [tuple(t.vertices) for t in me.loop_triangles]; oe.to_mesh_clear()
    return BVHTree.FromPolygons(V, T)
objs = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render and o.name != 'hair_cards_full']
SLEEVE = [o for o in objs if o.name in ('v4_mangas', 'v4_ataduras_mangas')]
DRILL = [o for o in objs if o.name.startswith('carburo_') or o.name.startswith('c15_correa') or o.name.startswith('c12_correa')]
TORSO = [o for o in objs if (o.name.startswith(('v4_cinturon', 'v4_correa', 'c14_', 'c7_gasogeno', 'c7_cartuchos', 'v4_chaleco', 'v4_chaqueta', 'v4_bolsa', 'v4_cuerda')))]
print('[X] mangas', [o.name for o in SLEEVE]); print('[X] torso/equipo', [o.name for o in TORSO])
T = {o.name: tree(o) for o in SLEEVE + DRILL + TORSO}
def cross(A, B):
    tot = 0; det = []
    for x in A:
        for y in B:
            if x is y: continue
            n = len(T[x.name].overlap(T[y.name]))
            if n: tot += n; det.append((x.name, y.name, n))
    return tot, det
for nm, A in (('mangas', SLEEVE), ('barrena+correa', DRILL)):
    tot, det = cross(A, TORSO); print('[X]', nm, 'contra torso/equipo/cinturon/correas: pares de triangulos', tot); print('    ', det)
tot, det = cross(SLEEVE, DRILL); print('[X] mangas contra barrena+correa', tot, det)
body = bpy.data.objects['TinyHuman_body']; T['TinyHuman_body'] = tree(body)
tot, det = cross([body], DRILL); print('[X] piel (manos incluidas) contra barrena+correa', tot, det)
tot, det = cross([body], TORSO); print('[X] piel contra torso/equipo', tot, det)
