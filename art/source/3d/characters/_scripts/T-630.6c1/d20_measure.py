# T-630.6c1 d20: triangulos por pieza, salud de malla, medidas contra el brief y distancia equipo-ropa (reposo y pose)
# blender -b --python d20_measure.py -- <fichero.blend>
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from rlib import *
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
ob = lambda n: bpy.data.objects[n]
rig = ob('TinyHuman_body.rig')

def ev(o):
    dg = bpy.context.evaluated_depsgraph_get(); oe = o.evaluated_get(dg); me = oe.to_mesh(); me.calc_loop_triangles()
    P = [(oe.matrix_world @ v.co) / MM for v in me.vertices]; T = len(me.loop_triangles); oe.to_mesh_clear(); return P, T

names = [o.name for o in bpy.data.objects if o.type == 'MESH']
print("[T] ---- triangulos (evaluados) ----")
tot = 0; grp = {}
for n in sorted(names):
    P, T = ev(ob(n)); tot += T
    me = ob(n).data; bm = bmesh.new(); bm.from_mesh(me)
    nm = sum(1 for e in bm.edges if not e.is_manifold); loose = sum(1 for v in bm.verts if not v.link_faces)
    bm.free()
    print("[T]", n.ljust(24), str(T).rjust(6), "no-manifold", nm, "sueltos", loose)
    grp[n] = T
print("[T] TOTAL escena", tot)

sets = {
    'cuerpo (piel, barba, cejas, pelo)': ['TinyHuman_body', 'beard_strands', 'brow_strands', 'hair_cards'],
    'ojos y parpados': [n for n in names if n.startswith('eye_')],
    'ropa 1-6 (coraza, rodete, mangas, pantalon, botas, suelas, cana, rodilleras, tiras, ataduras)': ['v4_coraza', 'v4_rodete', 'v4_mangas', 'outfit_trousers', 'outfit_boots', 'outfit_soles', 'v4_cana_botas', 'v4_rodilleras', 'v4_rodilleras_tiras', 'v4_ataduras_mangas'],
    'correaje y hombrera (cinturon, diagonal, hebilla, hombrera, remaches, parche, grapas)': ['v4_cinturon', 'v4_diagonal', 'v4_hebilla', 'v4_hombrera', 'v4_hombrera_remaches', 'v4_parche', 'v4_grapas'],
    'torno e hilo': ['equip_winch', 'equip_thread'],
    'geofono (cuerpo, membrana, tubo, oliva)': ['v4_geofono', 'v4_geofono_membrana', 'v4_geofono_tubo', 'v4_geofono_oliva'],
}
for k, v in sets.items():
    print("[R]", k.ljust(88), sum(grp.get(n, 0) for n in v))

# medidas
def dims(P): return tuple(round(max(p[i] for p in P) - min(p[i] for p in P), 2) for i in range(3))
def bb(n): P, T = ev(ob(n)); return dims(P), (round(min(p.z for p in P), 2), round(max(p.z for p in P), 2))
print("[M] ---- medidas en pose (mm) ----")
for n in ('v4_coraza', 'v4_rodete', 'v4_mangas', 'outfit_trousers', 'outfit_boots', 'outfit_soles', 'v4_cana_botas', 'v4_rodilleras', 'v4_cinturon', 'v4_diagonal', 'v4_hebilla', 'v4_hombrera', 'v4_parche', 'v4_grapas', 'v4_geofono', 'v4_geofono_tubo'):
    d, z = bb(n); print("[M]", n.ljust(22), "bbox", d, "z", z)
for n in ('v4_coraza', 'v4_mangas', 'v4_rodete', 'outfit_trousers'):
    print("[M]", n, "solidify", [(m.thickness, m.offset) for m in ob(n).modifiers if m.type == 'SOLIDIFY'])
# hombrera: arco central y grosor (orden de vertices: inn, out por (i,j))
h = ob('v4_hombrera'); hv = h.data.vertices; NV = 12
def L(idx): return sum((hv[idx[k + 1]].co - hv[idx[k]].co).length for k in range(len(idx) - 1)) / MM
out_ = lambda i, j: 2 * (i * (NV + 1) + j) + 1
inn_ = lambda i, j: 2 * (i * (NV + 1) + j)
print("[M] hombrera largo", round(L([out_(i, 6) for i in range(13)]), 2), "ancho", round(L([out_(6, j) for j in range(13)]), 2), "grosor centro", round((hv[out_(6, 6)].co - hv[inn_(6, 6)].co).length / MM, 2))
# hebilla en local del cinturon: ancho (arco) y alto
hb = ob('v4_hebilla'); P = [v.co / MM for v in hb.data.vertices]
import math as _m
th = [ _m.atan2(p.x, -(p.y - 0.3)) for p in P ]
R0 = sum(_m.hypot(p.x, p.y - 0.3) for p in P) / len(P)
print("[M] hebilla ancho(arco)", round((max(th) - min(th)) * R0, 2), "alto", round(max(p.z for p in P) - min(p.z for p in P), 2))
# rodillera: grosor maximo sobre el pantalon
Tt = BVHTree.FromObject(ob('outfit_trousers'), bpy.context.evaluated_depsgraph_get())
rr = ob('v4_rodilleras'); Pq, _ = ev(rr)
ds = []
for p in Pq:
    r = Tt.find_nearest(p * MM)
    if r[0] is not None: ds.append(r[3] / MM)
print("[M] rodilleras dist max a pantalon", round(max(ds), 2), "alto", dims(Pq)[2], "ancho x", dims(Pq)[0])

def signed(tree, p):
    r = tree.find_nearest(p)
    if r[0] is None: return 99.0
    s = 1.0 if (p - r[0]).dot(r[1]) >= 0 else -1.0
    return s * r[3] / MM
PAIRS = {'v4_cinturon': ['v4_coraza', 'outfit_trousers'], 'v4_diagonal': ['v4_coraza'], 'v4_hebilla': ['v4_cinturon'], 'v4_parche': ['v4_coraza'], 'v4_grapas': ['v4_parche'],
         'v4_geofono': ['v4_coraza'], 'v4_ataduras_mangas': ['v4_mangas'], 'v4_hombrera': ['v4_mangas', 'TinyHuman_body'], 'v4_rodilleras': ['outfit_trousers'],
         'v4_rodilleras_tiras': ['outfit_trousers', 'v4_cana_botas'], 'v4_cana_botas': ['outfit_trousers'], 'outfit_boots': ['outfit_soles']}
for pose in ('REST', 'POSE'):
    rig.data.pose_position = pose; bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    print("[D] ---- distancia equipo-ropa en", pose, "(mm; min con signo, p10, mediana; neg = dentro) ----")
    for n, tg in PAIRS.items():
        trees = [BVHTree.FromObject(ob(t), dg) for t in tg]
        P, _ = ev(ob(n))
        d = sorted(min((signed(T_, p * MM) for T_ in trees), key=abs) for p in P)
        print("[D]", pose, n.ljust(22), "min", round(d[0], 2), "p10", round(d[len(d) // 10], 2), "med", round(d[len(d) // 2], 2), "p90", round(d[int(len(d) * .9)], 2))
rig.data.pose_position = 'POSE'
