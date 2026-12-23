# T-630.6c9 a02: hebilla (malla, material) y cinturon (z del borde delantero por x), pantalon junto al cinturon
# blender -b --python a02_buckle.py -- <blend>
import sys, math
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c1")
from rlib import *
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
ob = lambda n: bpy.data.objects[n]; rig = ob('TinyHuman_body.rig')
rig.data.pose_position = 'POSE'; bpy.context.view_layer.update()
def world(o):
    oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); P = [oe.matrix_world @ v.co / MM for v in me.vertices]; oe.to_mesh_clear(); return P
b = ob('v4_hebilla'); P = world(b)
print('[BK] verts', len(P), 'polys', len(b.data.polygons), 'mats', [m.name if m else None for m in b.data.materials], 'mods', [m.type for m in b.modifiers])
print('[BK] pts', ' '.join('(%.1f,%.1f,%.1f)' % tuple(p) for p in P[:80]))
cin = ob('v4_cinturon'); T, _ = bvh_of([cin]); print('[BELT] verts', len(cin.data.vertices), 'polys', len(cin.data.polygons))
for x in (-6, -4, -2, 0, 2, 4, 6):
    zs = []
    for k in range(36, 62):
        z = k * 1.0; d, hp, nn = ray_n(T, Vector((x, -40, z)), Vector((0, 1, 0)), 80)
        zs.append('%d:%s' % (z, '-' if d is None else '%.1f' % (-40 + d)))
    print('[BELT] x', x, ' '.join(zs))
for z in (42, 45, 48, 51):
    row = []
    for ang in (-130, -110, -100, -90, -80, -70, -60):
        ar = math.radians(ang); dr = Vector((math.sin(ar), math.cos(ar), 0)); d, hp, nn = ray_n(T, Vector((0.3, 0.8, z)) + dr * 40, -dr, 80); row.append('%d:%s' % (ang, '-' if d is None else '%.1f(%.1f,%.1f)' % (40 - d, hp.x, hp.y)))
    print('[BELTR] z', z, ' '.join(row))
