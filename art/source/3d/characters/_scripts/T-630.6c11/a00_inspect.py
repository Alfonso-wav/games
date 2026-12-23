# T-630.6c11 a00: SOLO LECTURA. Lista objetos del equipo con tris, bbox (mm), material y colecciones.
import sys
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c10")
from c10lib import *
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
rig = ob('TinyHuman_body.rig'); rig.data.pose_position = 'POSE'; bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type != 'MESH':
        if o.type in ('EMPTY',): print('[O] EMPTY', o.name, [round(x / MM, 1) for x in o.matrix_world.translation], 'parent', o.parent.name if o.parent else None)
        continue
    if not o.name.startswith(('c7_', 'c10_', 'carburo_', 'barrena', 'v4_hebilla', 'v4_correa', 'v4_cinturon', 'v4_coraza', 'v4_diag', 'v4_hombrera', 'v4_rodete', 'v4_yugo', 'v4_parche', 'v4_grapas', 'equip_')): continue
    P, T = evm(o)
    if not P: continue
    bb = [(round(min(p[i] for p in P), 1), round(max(p[i] for p in P), 1)) for i in range(3)]
    print('[O] %-34s tris %5d verts %5d x%s y%s z%s mat %s par %s' % (o.name, len(T), len(P), bb[0], bb[1], bb[2], [s.material.name for s in o.material_slots][:3], o.parent.name if o.parent else None))
