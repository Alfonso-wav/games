# T-630.6c9 a01: nombres de objetos, par mas cercano casco-rodete (que pieza y donde) con giros, caja de la barrena
# blender -b --python a01_diag.py -- <blend>
import sys, math
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c1")
from rlib import *
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
ob = lambda n: bpy.data.objects[n]; rig = ob('TinyHuman_body.rig')
rig.data.pose_position = 'POSE'; bpy.context.view_layer.update()
print('[NAMES]', sorted(o.name for o in bpy.data.objects if o.type == 'MESH' and not o.name.startswith(('c7_', 'hair', 'beard', 'brow'))))
def ev(o):
    oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); me.calc_loop_triangles()
    P = [oe.matrix_world @ v.co / MM for v in me.vertices]; T = [tuple(t.vertices) for t in me.loop_triangles]; oe.to_mesh_clear(); return P, T
rods = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('v4_rodete')]
V = []; Tr = []
for o in rods:
    P, T = ev(o); b = len(V); V += P; Tr += [(x + b, y + b, z + b) for x, y, z in T]
rt = BVHTree.FromPolygons(V, Tr); print('[ROD]', [o.name for o in rods])
pb = rig.pose.bones['head']; pb.rotation_mode = 'XYZ'; base = pb.rotation_euler.copy()
for yaw, tilt in ((0, 0), (25, 0), (-25, 0), (0, 15), (0, -15)):
    pb.rotation_euler = (base.x + math.radians(tilt), base.y + math.radians(yaw), base.z); bpy.context.view_layer.update(); best = (1e9, None, None, None)
    for n in ('c7_casco_rosca', 'c7_casco_forro', 'c7_casco_vidrio', 'c7_casco_cupula'):
        for p in ev(ob(n))[0]:
            loc, nor, idx, dist = rt.find_nearest(p)
            if loc is not None and dist < best[0]: best = (dist, n, p.copy(), loc.copy())
    print('[R] giro %+d incl %+d: %.3f %s casco (%.1f %.1f %.1f) rodete (%.1f %.1f %.1f)' % ((yaw, tilt, best[0], best[1]) + tuple(best[2]) + tuple(best[3])))
pb.rotation_euler = base; bpy.context.view_layer.update()
for n in ('c7_casco_rosca', 'c7_casco_forro'):
    P = ev(ob(n))[0]; zs = sorted(p.z for p in P); print('[Z]', n, 'z min %.2f max %.2f' % (zs[0], zs[-1]), 'verts', len(P))
