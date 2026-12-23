# T-630.6c14 a04: caras que no se ven desde fuera (rayos a 200 direcciones desde 4 puntos por triangulo), en POSE y REST. Solo lectura; escribe json.
import sys, math, json
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c10")
from c10lib import *
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); rig = ob('TinyHuman_body.rig')
M = [o for o in bpy.data.objects if ismesh(o) and o.name != 'hair_cards_full']; N = 200; g = math.pi * (3 - math.sqrt(5))
DI = [Vector((math.cos(g * i) * math.sqrt(1 - (1 - 2 * (i + .5) / N) ** 2), math.sin(g * i) * math.sqrt(1 - (1 - 2 * (i + .5) / N) ** 2), 1 - 2 * (i + .5) / N)) for i in range(N)]
CAND = [o for o in M if o.name.startswith(('c7_gasogeno', 'v4_', 'TinyHuman_body', 'c7_cartuchos', 'equip_', 'carburo_', 'c7_casco'))]
hid = {}
for mode in ('POSE', 'REST'):
    rig.data.pose_position = mode; bpy.context.view_layer.update()
    T = tree_of([o for o in M if o.name not in ('hair_cards', 'beard_strands', 'brow_strands')])[0]
    for o in CAND:
        oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); same = len(me.polygons) == len(o.data.polygons)
        if not same: oe.to_mesh_clear(); hid[o.name] = None; continue
        P = [oe.matrix_world @ v.co / MM for v in me.vertices]; s = set()
        for p in me.polygons:
            if mode == 'REST' and hid.get(o.name) is not None and p.index not in hid[o.name]: continue
            vs = [P[i] for i in p.vertices]; c = sum(vs, Vector()) / len(vs); n = (vs[1] - vs[0]).cross(vs[2] - vs[0]).normalized() if len(vs) > 2 else Vector((0, 0, 1)); seen = False
            for q in [c] + [c.lerp(v, .85) for v in vs]:
                for sg in (1, -1):
                    for d in DI:
                        if d.dot(n) * sg > .05 and T.ray_cast(q + n * sg * .01, d, 200)[0] is None: seen = True; break
                    if seen: break
                if seen: break
            if not seen: s.add(p.index)
        hid[o.name] = s; 
        if mode == 'REST': print('[H] %-28s caras %d ocultas %d tris ocultos %d' % (o.name, len(me.polygons), len(s), sum(len(me.polygons[i].vertices) - 2 for i in s)))
        oe.to_mesh_clear()
json.dump({k: sorted(v) for k, v in hid.items() if v}, open(a[1], 'w')); print('[H] no comparables', [k for k, v in hid.items() if v is None])
