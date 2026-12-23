# T-630.6c9 a00: objetos, caja POSE, anillo del cinturon, brazo derecho, pantalon (mm)
# blender -b --python a00_inspect.py -- <blend>
import sys, math
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c1")
from rlib import *
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
ob = lambda n: bpy.data.objects[n]; rig = ob('TinyHuman_body.rig')
rig.data.pose_position = 'POSE'; bpy.context.view_layer.update()
def world(o):
    oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); P = [oe.matrix_world @ v.co / MM for v in me.vertices]; oe.to_mesh_clear(); return P
f1 = lambda p: '(%.1f %.1f %.1f)' % tuple(p)
for o in bpy.data.objects:
    if o.type == 'MESH':
        P = world(o)
        if not P: continue
        print('[O]', o.name.ljust(28), (o.users_collection[0].name if o.users_collection else '-').ljust(18), len(P), f1([min(p[i] for p in P) for i in range(3)]), f1([max(p[i] for p in P) for i in range(3)]))
for bn in ('upperarm_r', 'lowerarm_r', 'hand_r', 'spine_03', 'pelvis'):
    b = rig.pose.bones[bn]; print('[B]', bn, f1(rig.matrix_world @ b.head / MM), f1(rig.matrix_world @ b.tail / MM))
# anillo del cinturon / coraza / pantalon por angulo a z=47..51
cl = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(('v4_coraza', 'v4_cinturon', 'v4_correa', 'v4_pantalon', 'v4_pierna'))]
print('[N]', [o.name for o in cl])
T, _ = bvh_of(cl)
TA, _ = bvh_of([o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(('v4_manga', 'v4_puno', 'v4_antebrazo'))])
c = Vector((0.3, 0.8, 0))
for z in (44, 46, 48, 50, 52):
    out = []
    for ang in range(-180, 181, 20):
        ar = math.radians(ang); dr = Vector((math.sin(ar), math.cos(ar), 0)); dist, hp, nn = ray_n(T, Vector((c.x, c.y, z)) + dr * 40, -dr, 80)
        out.append('%d:%.1f' % (ang, 40 - dist if dist is not None else -1))
    print('[R] z', z, ' '.join(out))
