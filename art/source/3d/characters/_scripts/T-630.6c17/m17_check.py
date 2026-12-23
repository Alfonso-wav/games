# T-630.6c17 m17: mediciones de criterios sobre v5 (solo lectura). blender -b --python m17_check.py -- <v5.blend>
import sys, math, collections
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c10")
from c10lib import *
import bmesh
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
rig = ob('TinyHuman_body.rig'); rig.data.pose_position = 'POSE'; bpy.context.view_layer.update()
R2 = lambda v: tuple(round(x, 2) for x in v)
ms = [o for o in bpy.data.objects if ismesh(o)]
# --- 1) fondo de la mochila
BP = [o for o in ms if o.name.startswith(('c14_', 'c7_gasogeno'))]
CL = [o for o in ms if o.name.startswith(('TinyHuman_body', 'v4_coraza', 'v4_mangas', 'v4_hombrera', 'v4_yugo'))]
Pb = [p for o in BP for p in evm(o)[0]]; ymaxb = max(p.y for p in Pb); print('[1] mochila y max', round(ymaxb, 2), 'bbox x', round(min(p.x for p in Pb), 2), round(max(p.x for p in Pb), 2), 'z', round(min(p.z for p in Pb), 2), round(max(p.z for p in Pb), 2))
Tc = tree_of(CL)[0]; ys = []
for xi in range(-10, 11, 2):
    for zi in range(54, 82, 3):
        h = Tc.ray_cast(Vector((xi, 40, zi)), Vector((0, -1, 0)), 80)
        if h[0] is not None: ys.append(h[0].y)
yb = sum(ys) / len(ys); print('[1] ropa espalda y medio', round(yb, 2), 'min/max', round(min(ys), 2), round(max(ys), 2), '-> fondo (y max mochila - espalda media)', round(ymaxb - yb, 2), ' respecto a la espalda mas saliente', round(ymaxb - max(ys), 2), ' (v4 de referencia: ver informe)')
# --- 2) cantos exteriores a ~90 grados sin biselar (angulo > 80 grados y arista > 0.45 mm) en bastidor, bandeja y piezas del bastidor
for n in ('c14_pad', 'c14_frame', 'c14_clamp', 'c14_straps', 'c14_quiver'):
    o = ob(n); bm = bmesh.new(); bm.from_mesh(o.data); tot = 0; dur = 0
    for e in bm.edges:
        if len(e.link_faces) != 2: continue
        tot += 1
        if math.degrees(e.calc_face_angle(0)) > 80 and e.calc_length() / MM > .45: dur += 1
    print('[2] %-10s aristas %d, cantos >80 grados y >0.45 mm sin bisel: %d' % (n, tot, dur)); bm.free()
# --- 3) pesos normalizados de los objetos nuevos / editados
def wstat(o):
    BONES = {b.name for b in rig.data.bones}; bad = 0; nog = 0; mx = 0
    for v in o.data.vertices:
        w = [g.weight for g in v.groups if o.vertex_groups[g.group].name in BONES]
        if not w: nog += 1; continue
        s = sum(w); mx = max(mx, abs(s - 1)); bad += abs(s - 1) > 1e-3
    return len(o.data.vertices), nog, bad, mx
for n in ('c17_guantes', 'TinyHuman_body', 'c14_pad', 'c14_frame', 'c14_clamp', 'c14_straps', 'c14_quiver', 'c14_roll', 'c7_gasogeno_tubo', 'c7_gasogeno_cal', 'v4_hebilla', 'equip_thread'):
    v, nog, bad, mx = wstat(ob(n)); print('[3] pesos %-18s verts %d sin grupo %d suma!=1 %d desviacion max %.5f' % (n, v, nog, bad, mx))
# --- 4) guantes: malla cerrada/frontera, aristas largas, piel que asoma
g = ob('c17_guantes'); bm = bmesh.new(); bm.from_mesh(g.data)
print('[4] guantes: tris', sum(len(f.verts) - 2 for f in bm.faces), 'frontera', sum(1 for e in bm.edges if e.is_boundary), 'no-manifold', sum(1 for e in bm.edges if not e.is_manifold and not e.is_boundary), 'sueltos', sum(1 for v in bm.verts if not v.link_faces))
el = sorted(e.calc_length() / MM for e in bm.edges); print('[4] arista mm: mediana', round(el[len(el) // 2], 3), 'p99', round(el[int(len(el) * .99)], 3), 'max', round(el[-1], 3))
rat = []
for f in bm.faces:
    if f.material_index != 0 or len(f.verts) != 3: continue
    L = sorted(e.calc_length() for e in f.edges); rat.append(L[2] / max(L[0], 1e-9))
rat.sort(); print('[4] tris cuero: relacion arista larga/corta p95', round(rat[int(len(rat) * .95)], 2), 'max', round(rat[-1], 2))
bm.free()
body = ob('TinyHuman_body'); gl = ob('c17_guantes')
Tg = tree_of([gl])[0]; Pbd = evm(body)[0]
# vertices del cuerpo que quedan dentro del guante: rayo desde cada vertice del cuerpo hacia fuera; "asoma" si esta a menos de 0.02 mm de la superficie del guante o fuera
inside = 0; near = 0; poke = 0
for p in Pbd:
    h = Tg.find_nearest(p)
    if h[0] is not None and h[3] < 1.6:
        d = (p - h[0]).dot(h[1])
        if d > .01: poke += 1
        elif d > -.03: near += 1
print('[4] vertices del cuerpo cerca del guante: fuera de el %d, a <0.03 mm por dentro %d' % (poke, near))
# --- 5) piezas sueltas a la vista: distancia de cada pieza de equipo a su soporte
def near_(a_, bl):
    Pa = evm(ob(a_))[0]; T = tree_of([ob(b) for b in bl])[0]; return round(min(T.find_nearest(p)[3] for p in Pa), 3)
print('[5] cartela (c14_quiver) al bastidor c14_frame mm:', near_('c14_quiver', ['c14_frame']))
print('[5] hombreras c14_straps a ropa/cuerpo:', near_('c14_straps', ['TinyHuman_body', 'v4_coraza', 'v4_hombrera', 'v4_yugo', 'v4_mangas', 'v4_rodete']))
Pa = evm(ob('c14_straps'))[0]; T = tree_of([ob(n) for n in ('TinyHuman_body', 'v4_coraza', 'v4_hombrera', 'v4_yugo', 'v4_mangas', 'v4_rodete', 'v4_diagonal', 'v4_cinturon')])[0]
gp = sorted(T.find_nearest(p)[3] for p in Pa); print('[5] hombreras: verts a <0.3 mm', sum(1 for x in gp if x < .3), 'de', len(gp), 'max hueco', round(gp[-1], 2), 'p90', round(gp[int(len(gp) * .9)], 2))
for dn in [o for o in ms if o.name.startswith(('barrena', 'carburo_hand'))][:60]: pass
dr = [o for o in ms if o.name.startswith(('barrena', 'carburo_hand_drill'))]
print('[5] piezas de barrena:', len(dr))
if dr:
    Pd = [p for o in dr for p in evm(o)[0]]; Tf = tree_of([ob('c14_frame'), ob('c14_clamp')])[0]
    print('[5] barrena al bastidor/abrazadera mm (min):', round(min(Tf.find_nearest(p)[3] for p in Pd), 3))
Ts = tree_of([ob('c14_straps')])[0]; Pf = evm(ob('c14_frame'))[0]; print('[5] correas c14_straps al bastidor mm:', round(min(Ts.find_nearest(p)[3] for p in Pf), 3), ' al pad:', round(min(Ts.find_nearest(p)[3] for p in evm(ob('c14_pad'))[0]), 3))
# --- 6) cruces visibles entre piezas del deposito, tubo y bastidor
nm = ['c7_gasogeno', 'c7_gasogeno_cal', 'c7_gasogeno_tapa', 'c7_gasogeno_correas', 'c7_gasogeno_costura', 'c7_gasogeno_valvula', 'c7_gasogeno_tubo', 'c14_frame', 'c14_pad', 'c14_clamp', 'c14_straps', 'c14_quiver', 'c14_roll']
TT = {n: tree_of([ob(n)])[0] for n in nm}
for i in range(len(nm)):
    for j in range(i + 1, len(nm)):
        ov = TT[nm[i]].overlap(TT[nm[j]])
        if ov: print('[6] %s x %s: %d pares de tris' % (nm[i], nm[j], len(ov)))
# --- 7) tris
print('[7] tris por pieza (evaluados):', sorted(((sum(len(p.vertices) - 2 for p in o.data.polygons), o.name) for o in ms), reverse=True)[:8])
