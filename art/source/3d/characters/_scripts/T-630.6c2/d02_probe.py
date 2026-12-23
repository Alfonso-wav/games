# T-630.6c2 d02: sondeo de solo lectura 2 (suela, bota, tobillo, bufanda, coraza)
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c1")
from rlib import *
bpy.ops.wm.open_mainfile(filepath=CH + "/tiny_human_v4_common.blend")
ob = lambda n: bpy.data.objects[n]
rig = ob('TinyHuman_body.rig'); rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
def ev(o):
    oe = o.evaluated_get(dg); me = oe.to_mesh(); P = [(oe.matrix_world @ v.co) / MM for v in me.vertices]; oe.to_mesh_clear(); return P
def bb(n):
    P = ev(ob(n)); return [(round(min(p[i] for p in P), 2), round(max(p[i] for p in P), 2)) for i in range(3)]
for n in ('outfit_soles', 'outfit_boots', 'v4_cana_botas', 'outfit_trousers', 'v4_rodete', 'v4_coraza', 'v4_mangas', 'v4_rodilleras', 'v4_rodilleras_tiras', 'v4_cinturon', 'v4_diagonal', 'TinyHuman_body'):
    print("[Q]", n.ljust(22), "REST bbox x,y,z", bb(n))
# espesor de suela: rayos verticales sobre la suela izquierda
T, _ = bvh_of([ob('outfit_soles')])
for y in (-8, -4, 0, 4, 7, 10):
    for x in (3.0, 5.0):
        o = Vector((x, y, 20)); hits = []
        p = o; d = Vector((0, 0, -1))
        for _ in range(6):
            r = T.ray_cast(p, d)
            if r[0] is None: break
            hits.append(round(r[0].z / MM if abs(r[0].z) < 1 else r[0].z, 2)); p = r[0] + d * 1e-6
        print("[Q] suela y", y, "x", x, "hits z", hits)
# pantalon alrededor del tobillo: z de vertices y radio, pierna L
P = ev(ob('outfit_trousers'))
zs = sorted(set(round(p.z, 0) for p in P if p.x > 0))
print("[Q] pantalon z-niveles piernaL", zs[:25])
# cuantos materiales distintos usa cada objeto con nombre y hex actuales
for o in bpy.data.objects:
    if o.type == 'MESH' and o.material_slots:
        m = o.material_slots[0].material
        if m and m.use_nodes:
            b = m.node_tree.nodes.get('Principled BSDF')
            if b: print("[Q] mat", o.name.ljust(24), m.name.ljust(22), [round(x, 2) for x in b.inputs['Base Color'].default_value[:3]], round(b.inputs['Roughness'].default_value, 2), round(b.inputs['Metallic'].default_value, 2))
# colecciones
print("[Q] colecciones", [(c.name, len(c.objects)) for c in bpy.data.collections])
