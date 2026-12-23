# T-630.6c16 a04: localiza cada cruce de mangas, piel, guantes y correa contra correas, barrena y torso (caja en mundo y en local de la barrena). Solo lectura.
# blender -b --python a04_locate.py -- <blend>
import bpy, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0]); bpy.context.scene.frame_set(1); dg = bpy.context.evaluated_depsgraph_get()
inv = bpy.data.objects['carburo_hand_drill'].matrix_world.inverted()
def tree(o):
    oe = o.evaluated_get(dg); me = oe.to_mesh(); V = [oe.matrix_world @ v.co for v in me.vertices]; me.calc_loop_triangles(); T = [tuple(t.vertices) for t in me.loop_triangles]; oe.to_mesh_clear(); return BVHTree.FromPolygons(V, T), V, T
SRC = [o for o in bpy.data.objects if o.type == 'MESH' and o.name in ('v4_mangas', 'v4_ataduras_mangas', 'TinyHuman_body') or o.name.startswith('c16_')]
OTH = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render and not o.name.startswith(('stage_', 'hair', 'Hair'))]
TR = {o.name: tree(o) for o in set(SRC + OTH)}; body = bpy.data.objects['TinyHuman_body']
for o in SRC:
    t = TR[o.name]
    for q in OTH:
        if q == o or (not q.name.startswith(('carburo', 'c14', 'c16', 'c15')) and not o.name.startswith('c16_')): continue
        ov = t[0].overlap(TR[q.name][0])
        for side in (1, -1):
            C = [sum((t[1][k] for k in t[2][i]), Vector()) / 3 for i, _ in ov]; C = [c for c in C if c.x * side > 0]
            if not C: continue
            b = lambda P: ' '.join('%.1f/%.1f' % (min(p[k] for p in P), max(p[k] for p in P)) for k in range(3))
            print('[X] %-20s %-24s %s %4d mundo %s | local %s' % (o.name, q.name, 'izq' if side > 0 else 'der', len(C), b([c * 1000 for c in C]), b([(inv @ c) * 1000 for c in C])))
