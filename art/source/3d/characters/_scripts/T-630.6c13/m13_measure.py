# T-630.6c13 m13: mide el humano con barrena y soporte nuevos. Solo lectura. MALLA ENTERA, aristas contra aristas en los dos sentidos.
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
allP = [p for o in vis for p in evm(o)[0]]; h = max(p.z for p in allP) - min(p.z for p in allP); print('[M] altura %.2f mm (tope 106: %s) z %.2f..%.2f' % (h, 'CUMPLE' if h <= 106 else 'NO', min(p.z for p in allP), max(p.z for p in allP)))
DR = [o for o in M if o.name.startswith('carburo_')]; SUP = [o for o in M if o.name.startswith('c13_')]; PD = [p for o in DR for p in evm(o)[0]]
ex = lambda P: [(round(min(p[i] for p in P), 2), round(max(p[i] for p in P), 2)) for i in range(3)]
print('[M] barrena x,y,z', ex(PD))
hom = evm(ob('v4_hombrera'))[0]; tip = max(p.z for p in PD) - max(p.z for p in hom); print('[M] hombrera z max %.2f -> punta sobre hombrera %.2f mm (12-15: %s)' % (max(p.z for p in hom), tip, 'CUMPLE' if 12 <= tip <= 15 else 'NO'))
cor = evm(ob('v4_coraza'))[0]; mem = min(p.y for p in cor)
GEAR = [o for o in M if o.name.startswith(('c7_', 'carburo_', 'c13_', 'v4_coraza', 'v4_hombrera', 'v4_cinturon')) and o.name != 'c7_gasogeno_tubo']; PG = [p for o in GEAR for p in evm(o)[0] if 38 < p.z < 86]
fon = max(p.y for p in PG) - mem; print('[M] pecho y min %.2f ; y max equipo %.2f ; profundidad desde pecho %.2f (tope 40: %s)' % (mem, max(p.y for p in PG), fon, 'CUMPLE' if fon <= 40 else 'NO'))
print('[M] profundidad barrena desde pecho %.2f ; desde el punto mas hondo con cinturon (y min %.2f) %.2f' % (max(p.y for p in PD) - mem, min(p.y for p in PG), max(p.y for p in PG) - min(p.y for p in PG)))
print('[M] torso+equipo (z38..86) x %.2f..%.2f ancho %.2f (tope 40: %s)' % (min(p.x for p in PG), max(p.x for p in PG), max(p.x for p in PG) - min(p.x for p in PG), 'CUMPLE' if max(p.x for p in PG) - min(p.x for p in PG) <= 40 else 'NO'))
print('[M] lado derecho: x min barrena %.2f (tope -20.3: %s) ' % (min(p.x for p in PD), 'CUMPLE' if min(p.x for p in PD) >= -20.3 else 'NO'))
def edges_of(o):
    oe = o.evaluated_get(dg); me = oe.to_mesh(); P = [oe.matrix_world @ v.co / MM for v in me.vertices]; E = [(e.vertices[0], e.vertices[1]) for e in me.edges]; oe.to_mesh_clear(); return P, E
def cross(Pa, Ea, tree):
    n = 0
    for i, j in Ea:
        d = Pa[j] - Pa[i]; L = d.length
        if L < 1e-6: continue
        if tree.ray_cast(Pa[i] + d / L * 1e-4, d / L, L - 2e-4)[0] is not None: n += 1
    return n
def pair(A, B):
    """aristas de A que atraviesan B + aristas de B que atraviesan A, y distancia minima de vertices."""
    ta = tree_of(A)[0]; tb = tree_of(B)[0]; PA = [p for o in A for p in evm(o)[0]]; PB = [p for o in B for p in evm(o)[0]]
    c1 = sum(cross(*edges_of(o), tb) for o in A)
    lo = Vector((min(p.x for p in PA) - 3, min(p.y for p in PA) - 3, min(p.z for p in PA) - 3)); hi = Vector((max(p.x for p in PA) + 3, max(p.y for p in PA) + 3, max(p.z for p in PA) + 3)); c2 = 0
    for o in B:
        P, E = edges_of(o); E2 = [(i, j) for i, j in E if all(lo.x < P[v].x < hi.x and lo.y < P[v].y < hi.y and lo.z < P[v].z < hi.z for v in (i, j))]; c2 += cross(P, E2, ta)
    return c1, c2, min(tb.find_nearest(p)[3] for p in PA)
TANK = [o for o in M if o.name.startswith('c7_gasogeno') and o.name != 'c7_gasogeno_tubo']
groups = {'deposito': TANK, 'tubo de gas': [ob('c7_gasogeno_tubo')], 'cuerpo y ropa': [o for o in M if o.name.startswith(('v4_', 'outfit', 'TinyHuman_body', 'equip_'))], 'cartuchos': [o for o in M if o.name.startswith('c7_cartuchos')],
          'casco y lampara': [o for o in M if o.name.startswith(('c7_casco', 'c7_lampara', 'c7_banda', 'c7_barbuquejo'))], 'pelo': [o for o in M if o.name in ('hair_cards', 'beard_strands', 'brow_strands')]}
for nm, S in ((('BARRENA', DR), ('BASTIDOR c13', SUP), ('BARRENA+SOPORTES', DR + SUP)) if SUP else (('BARRENA', DR),)):
    for k, objs in groups.items():
        c1, c2, d = pair(S, objs); print('[X] %-16s <-> %-16s aristas propias que atraviesan %d ; aristas ajenas que atraviesan %d ; distancia minima %.2f mm' % (nm, k, c1, c2, d))
# barrena contra soportes (el aro envuelve la rodaja: contacto valido, no penetracion)
c1, c2, d = pair(DR, SUP) if SUP else (0, 0, 0); print('[X] barrena <-> soportes: barrena atraviesa %d ; soportes atraviesan %d ; distancia minima %.2f' % (c1, c2, d))
# deposito contra el resto (se ha movido): cruces
for k in ('cuerpo y ropa', 'cartuchos', 'casco y lampara', 'tubo de gas'):
    c1, c2, d = pair(TANK, groups[k]); print('[X] deposito movido <-> %-16s %d + %d cruces ; distancia minima %.2f' % (k, c1, c2, d))
c1, c2, d = pair([ob('c7_gasogeno_tubo')], groups['casco y lampara'] + groups['cuerpo y ropa']); print('[X] tubo de gas <-> casco/cuerpo/ropa %d + %d cruces ; distancia minima %.2f' % (c1, c2, d))
# luz entre deposito y espalda: rayos hacia -y desde los vertices traseros del deposito hasta la ropa del torso
BK = tree_of([o for o in M if o.name.startswith(('v4_coraza', 'v4_cinturon', 'v4_diagonal', 'v4_rodete', 'v4_yugo', 'TinyHuman_body', 'outfit'))])[0]
PT = [p for o in TANK if o.name in ('c7_gasogeno', 'c7_gasogeno_tapa') for p in evm(o)[0] if p.y < 9.5]; gs = []
for p in PT:
    h = BK.ray_cast(p, Vector((0, -1, 0)), 6.0)
    if h[0] is not None: gs.append(h[3])
print('[M] deposito-espalda: %d vertices traseros, %d con ropa detras a <6 mm; hueco medio %.2f max %.2f mm; %d sin ropa a 6 mm' % (len(PT), len(gs), sum(gs) / max(1, len(gs)), max(gs) if gs else 0, len(PT) - len(gs)))
for o in SUP:
    P = evm(o)[0]; print('[M] %-14s tris %d x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (o.name, nt(o), *[v for e in ex(P) for v in e]))
TB = tree_of([o for o in M if o.name.startswith(('v4_coraza', 'v4_cinturon', 'v4_diagonal'))])[0]
for o in SUP: print('[M] %-14s distancia minima a ropa de torso %.2f mm' % (o.name, min(TB.find_nearest(p)[3] for p in evm(o)[0])))
# --- c13: bastidor y sus sujeciones contra las correas del deposito y contra el depósito ---
STR = [ob('c7_gasogeno_correas')]
if SUP:
    for nm, S in (('BASTIDOR c13', SUP), ('BARRENA', DR)):
        c1, c2, d = pair(S, STR); print('[X] %-16s <-> correas deposito aristas propias %d ; ajenas %d ; distancia minima %.2f mm' % (nm, c1, c2, d))
    for o in SUP:
        c1, c2, d = pair([o], DR + TANK + STR + [ob('c7_gasogeno_tubo')]); print('[X] %-12s <-> barrena/deposito/correas/tubo: %d + %d ; dist %.2f' % (o.name, c1, c2, d))
# --- hueco de perfil: rayos a lo largo de x que no tocan ninguna malla (sin pelo), entre la espalda y el equipo, z 49..82 ---
ALLT = tree_of([o for o in M if o.name not in HAIR])[0]; BKT = tree_of([o for o in M if o.name.startswith(('v4_coraza', 'v4_cinturon', 'v4_diagonal', 'v4_rodete', 'v4_yugo', 'TinyHuman_body'))])[0]
EQ = [o for o in M if o.name.startswith(('carburo_', 'c7_gasogeno', 'c13_'))]; PEQ = [p for o in EQ for p in evm(o)[0]]
worst = 0; tot_free = 0; rows = []
for zi in range(49, 83):
    z = float(zi); yb = max([BKT.ray_cast(Vector((x * 0.5, 40, z)), Vector((0, -1, 0)), 80)[0].y for x in range(-16, 17) if BKT.ray_cast(Vector((x * 0.5, 40, z)), Vector((0, -1, 0)), 80)[0] is not None] or [0])
    ye = max([p.y for p in PEQ if abs(p.z - z) < 0.5] or [yb]); free = []
    y = yb
    while y < ye:
        if ALLT.ray_cast(Vector((-60, y, z)), Vector((1, 0, 0)), 120)[0] is None: free.append(y)
        y += 0.2
    if free: rows.append((z, round(yb, 1), round(ye, 1), round(len(free) * 0.2, 1), round(min(free), 1), round(max(free), 1))); worst = max(worst, len(free) * 0.2); tot_free += len(free) * 0.2
print('[M] hueco de perfil (rayos libres entre espalda y equipo): peor fila %.1f mm ; suma %.1f mm sobre %d filas con hueco' % (worst, tot_free, len(rows)))
for r in rows[:40]: print('[M]   z %.0f espalda %.1f equipo %.1f hueco libre %.1f mm (y %.1f..%.1f)' % r)
