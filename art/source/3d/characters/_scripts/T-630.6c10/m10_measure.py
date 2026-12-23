# T-630.6c10 m10: mide el humano con la barrena guardada. Solo lectura.
import sys
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c10")
from c10lib import *
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
rig = ob('TinyHuman_body.rig'); rig.data.pose_position = 'POSE'; bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get(); M = [o for o in bpy.data.objects if o.type == 'MESH']
def nt(o): oe = o.evaluated_get(dg); me = oe.to_mesh(); me.calc_loop_triangles(); t = len(me.loop_triangles); oe.to_mesh_clear(); return t
HAIR = ('hair_cards', 'beard_strands', 'brow_strands', 'hair_cards_full')
tot = sum(nt(o) for o in M if o.name not in HAIR); print('[M] triangulos sin pelo %d (tope 40000: %s)' % (tot, 'CUMPLE' if tot <= 40000 else 'NO CUMPLE'))
vis = [o for o in M if o.name != 'hair_cards_full']
allP = [p for o in vis for p in evm(o)[0]]; print('[M] altura %.2f mm (tope 106: %s) z %.2f..%.2f' % (max(p.z for p in allP) - min(p.z for p in allP), 'CUMPLE' if max(p.z for p in allP) - min(p.z for p in allP) <= 106 else 'NO', min(p.z for p in allP), max(p.z for p in allP)))
DR = [o for o in M if o.name.startswith('carburo_')]; PD = [p for o in DR for p in evm(o)[0]]
ex = lambda P: [(round(min(p[i] for p in P), 2), round(max(p[i] for p in P), 2)) for i in range(3)]
print('[M] barrena x,y,z', ex(PD))
hom = [p for p in evm(ob('v4_hombrera'))[0]]; print('[M] hombrera z max %.2f -> punta sobre hombrera %.2f mm (12-15)' % (max(p.z for p in hom), max(p.z for p in PD) - max(p.z for p in hom)))
cor = evm(ob('v4_coraza'))[0]; mem = min(p.y for p in cor); print('[M] pecho y min %.2f ; profundidad hasta barrena %.2f ; hasta deposito %.2f (tope 38)' % (mem, max(p.y for p in PD) - mem, max(p.y for p in evm(ob('c7_gasogeno_tapa'))[0]) - mem))
GEAR = [o for o in M if o.name.startswith(('c7_', 'carburo_', 'c10_', 'v4_coraza', 'v4_hombrera', 'v4_cinturon'))]; PG = [p for o in GEAR for p in evm(o)[0] if 38 < p.z < 86]
print('[M] torso+equipo (z38..86) x %.2f..%.2f ancho %.2f ; y %.2f..%.2f fondo %.2f' % (min(p.x for p in PG), max(p.x for p in PG), max(p.x for p in PG) - min(p.x for p in PG), min(p.y for p in PG), max(p.y for p in PG), max(p.y for p in PG) - min(p.y for p in PG)))
print('[M] lado derecho: x min barrena %.2f (tope -20.3)' % min(p.x for p in PD))
# cruces: aristas de la barrena contra cada pieza ajena y aristas ajenas contra la barrena (rayos arista a arista, y distancia minima de vertices)
dtree = tree_of(DR)[0]
def edges_of(o):
    oe = o.evaluated_get(dg); me = oe.to_mesh(); P = [oe.matrix_world @ v.co / MM for v in me.vertices]; E = [(e.vertices[0], e.vertices[1]) for e in me.edges]; oe.to_mesh_clear(); return P, E
def cross(Pa, Ea, tree):
    n = 0
    for i, j in Ea:
        d = Pa[j] - Pa[i]; L = d.length
        if L < 1e-6: continue
        h = tree.ray_cast(Pa[i] + d / L * 1e-4, d / L, L - 2e-4)
        if h[0] is not None: n += 1
    return n
groups = {'cuerpo y ropa': [o for o in M if o.name.startswith(('v4_', 'outfit', 'TinyHuman_body', 'equip_'))], 'deposito': [o for o in M if o.name.startswith('c7_gasogeno')], 'cartuchos': [o for o in M if o.name.startswith('c7_cartuchos')], 'casco y lampara': [o for o in M if o.name.startswith(('c7_casco', 'c7_lampara', 'c7_banda', 'c7_barbuquejo'))], 'pelo': [o for o in M if o.name in ('hair_cards', 'beard_strands', 'brow_strands')]}
dm = {}
for o in DR: dm[o.name] = edges_of(o)
for k, objs in groups.items():
    tr = tree_of(objs)[0]; c1 = sum(cross(dm[n][0], dm[n][1], tr) for n in dm)
    mind = min((tr.find_nearest(p)[3] for p in PD), default=0); c2 = 0
    lo = Vector((min(p.x for p in PD) - 3, min(p.y for p in PD) - 3, min(p.z for p in PD) - 3)); hi = Vector((max(p.x for p in PD) + 3, max(p.y for p in PD) + 3, max(p.z for p in PD) + 3))
    for o in objs:
        P, E = edges_of(o); E2 = [(i, j) for i, j in E if all(lo.x < P[v].x < hi.x and lo.y < P[v].y < hi.y and lo.z < P[v].z < hi.z for v in (i, j))]; c2 += cross(P, E2, dtree)
    print('[M] cruces barrena <-> %-16s aristas barrena que atraviesan %d ; aristas ajenas que atraviesan la barrena %d ; distancia minima vertice %.2f mm' % (k, c1, c2, mind))
# piezas nuevas (correas y abrazaderas tocan la espalda a proposito 0.25-0.3 mm)
for n in ('c10_tank_band_1', 'c10_tank_band_2', 'c10_drill_strap_up', 'c10_drill_strap_lo'):
    P = evm(ob(n))[0]; print('[M] %-20s tris %d x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (n, nt(ob(n)), *[v for e in ex(P) for v in e]))
# hueco deposito-espalda con abrazaderas: hay patas que unen
TB = tree_of([o for o in M if o.name.startswith(('v4_coraza', 'v4_cinturon', 'v4_diagonal'))])[0]
for n in ('c10_tank_band_1', 'c10_tank_band_2', 'c10_drill_strap_up', 'c10_drill_strap_lo'):
    print('[M] %-20s distancia minima a ropa de torso %.2f mm' % (n, min(TB.find_nearest(p)[3] for p in evm(ob(n))[0])))
for n in ('c7_gasogeno_cal', 'c7_cartuchos_carburo', 'v4_hebilla'):
    o = ob(n); print('[M] %s tris %d' % (n, nt(o)))
