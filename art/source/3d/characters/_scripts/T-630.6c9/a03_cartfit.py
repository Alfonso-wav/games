# T-630.6c9 a03: para cada angulo del costado derecho, donde queda un cilindro 5,2x20 pegado al cinturon y cuanto le queda al brazo
# blender -b --python a03_cartfit.py -- <blend>
import sys, math
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c1")
from rlib import *
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
ob = lambda n: bpy.data.objects[n]; rig = ob('TinyHuman_body.rig')
rig.data.pose_position = 'POSE'; bpy.context.view_layer.update()
CLOTH = lambda n: n.startswith(('v4_coraza', 'v4_rodete', 'v4_hombrera', 'v4_yugo', 'v4_cinturon', 'v4_diagonal', 'v4_parche', 'v4_grapas', 'v4_correa'))
T_BELT, _ = bvh_of([ob('v4_cinturon')])
T_BODY, _ = bvh_of([o for o in bpy.data.objects if o.type == 'MESH' and (CLOTH(o.name) or o.name == 'outfit_trousers')])
bo = ob('TinyHuman_body'); gn = {g.index: g.name for g in bo.vertex_groups}
def wsum(v): return sum(q.weight for q in v.groups if gn[q.group] in ('upperarm_r', 'lowerarm_r', 'hand_r', 'clavicle_r', 'shoulder_r'))
oe = bo.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); me.calc_loop_triangles()
PW = [oe.matrix_world @ v.co / MM for v in me.vertices]; WA = [wsum(bo.data.vertices[i]) for i in range(len(PW))]
tr = [t.vertices[:] for t in me.loop_triangles if all(WA[i] > 0.6 for i in t.vertices)]
from mathutils.bvhtree import BVHTree
T_ARM = BVHTree.FromPolygons(PW, tr); oe.to_mesh_clear(); print('[A] tris brazo derecho', len(tr), 'x min', min(PW[i].x for t in tr for i in t), 'y rango', min(PW[i].y for t in tr for i in t), max(PW[i].y for t in tr for i in t))
Tb, _ = bvh_of([ob('v4_coraza'), ob('v4_cinturon'), ob('outfit_trousers')])
for z in (46, 52, 58, 66, 76):
    d, hp, nn = ray_n(Tb, Vector((-10, 40, z)), Vector((0, -1, 0)), 80); print('[A] espalda x=-10 z', z, 'y', None if d is None else round(40 - d, 1))
T_BOD, _ = bvh_of([ob('TinyHuman_body')])
CR = 2.6; c = Vector((0.3, 0.8, 0))
def fit(T, dr, zs):
    side = dr.cross(Vector((0, 0, 1))).normalized(); best = -1e9
    for z in zs:
        for lat in (-CR, -.5 * CR, 0, .5 * CR, CR):
            o = Vector((c.x, c.y, z)) + dr * 40 + side * lat; d, hp, nn = ray_n(T, o, -dr, 80)
            if d is not None: best = max(best, 40 - d + math.sqrt(max(CR * CR - lat * lat, 0)))
    return best
for z0 in (38, 42):
    print('[F] cartucho de z', z0, 'a', z0 + 20)
    for ang in range(-140, -59, 5):
        ar = math.radians(ang); dr = Vector((-math.sin(ar), -math.cos(ar), 0)) * -1  # dr=(sin,cos): ang medido desde +Y hacia +X
        dr = Vector((math.sin(ar), math.cos(ar), 0))
        zs = [z0 + k * 2.0 for k in range(11)]; fb = fit(T_BELT, dr, zs[3:8]); fa = fit(T_BODY, dr, zs)
        cc = c + dr * (fa + 0.1); dm = 1e9; dmb = 1e9
        for z in zs:
            for lat in (-CR, 0, CR):
                p = Vector((cc.x, cc.y, z)) + dr.cross(Vector((0, 0, 1))).normalized() * lat
                loc, n, i, d = T_ARM.find_nearest(p); dm = min(dm, d if loc else 1e9)
        print('[F] ang %4d centro (%.1f,%.1f) hueco cinturon %.2f mm  dist a manga %.2f mm  y max %.1f x min %.1f' % (ang, cc.x, cc.y, fa - fb, dm, cc.y + CR, cc.x - CR))
