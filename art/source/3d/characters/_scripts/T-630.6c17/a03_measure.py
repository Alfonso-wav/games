# T-630.6c17 a03: medidas previas (hombreras, cartela, manta, hebilla, cal y tapa del deposito). Solo lectura, en REST.
import sys, math, collections
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c10")
from c10lib import *
import bmesh
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
rig = ob('TinyHuman_body.rig'); rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
R2 = lambda v: tuple(round(x, 2) for x in v)
ms = [o for o in bpy.data.objects if ismesh(o)]
# --- hombreras (c14_straps): hueco a la superficie del cuerpo/ropa
SUP = [o for o in ms if o.name.startswith(('TinyHuman_body', 'v4_coraza', 'v4_hombrera', 'v4_yugo', 'v4_mangas', 'v4_rodete', 'v4_diagonal', 'v4_cinturon'))]
T, V = tree_of(SUP); s = ob('c14_straps'); P = [s.matrix_world @ v.co / MM for v in s.data.vertices]
G = []
for i, p in enumerate(P):
    h = T.find_nearest(p)
    if h[0] is None: continue
    nrm = h[1]; sg = (p - h[0]).dot(nrm); G.append((round(sg, 2), i, R2(p)))
G.sort(); print('[S] strap gap signed (min..max):', G[:4], G[-4:]); print('[S] histograma', collections.Counter(round(g[0] * 2) / 2 for g in G))
mats = collections.Counter(p.material_index for p in s.data.polygons); print('[S] mats', mats)
# --- cartela (isla de laton del portabrocas)
q = ob('c14_quiver'); bm = bmesh.new(); bm.from_mesh(q.data); bm.faces.ensure_lookup_table()
seen = set(); isl = []
for f in bm.faces:
    if f.index in seen: continue
    st = [f]; seen.add(f.index); cur = []
    while st:
        g = st.pop(); cur.append(g)
        for e in g.edges:
            for h in e.link_faces:
                if h.index not in seen and h.material_index == f.material_index: seen.add(h.index); st.append(h)
    isl.append(cur)
OTH = {n: tree_of([ob(n)])[0] for n in ('c14_frame', 'c14_pad', 'c14_straps', 'c7_gasogeno_tapa', 'v4_coraza', 'c7_gasogeno_correas')}
for k, cur in enumerate(isl):
    vs = {v for g in cur for v in g.verts}; pts = [q.matrix_world @ v.co / MM for v in vs]; c = sum(pts, Vector()) / len(pts)
    d = {n: round(min(t.find_nearest(p)[3] for p in pts), 2) for n, t in OTH.items()}
    print('[Q] isla %d mat %d caras %d centro %s tam %s dist %s' % (k, cur[0].material_index, len(cur), R2(c), R2((max(p.x for p in pts) - min(p.x for p in pts), max(p.y for p in pts) - min(p.y for p in pts), max(p.z for p in pts) - min(p.z for p in pts))), d))
# --- manta
r = ob('c14_roll'); P = [r.matrix_world @ v.co / MM for v in r.data.vertices]; cy = (max(p.y for p in P) + min(p.y for p in P)) / 2; cz = (max(p.z for p in P) + min(p.z for p in P)) / 2
for mi in (0, 1):
    fs = [p for p in r.data.polygons if p.material_index == mi]; vs = {i for p in fs for i in p.vertices}
    rad = [math.hypot(P[i].y - cy, P[i].z - cz) for i in vs]; xs = sorted({round(P[i].x, 2) for i in vs})
    print('[M] mat %d caras %d verts %d radio %.2f..%.2f xs %s' % (mi, len(fs), len(vs), min(rad), max(rad), xs[:14]))
print('[M] eje y,z', round(cy, 2), round(cz, 2))
# --- hebilla: angulo en el plano xz y posicion respecto a la correa
h = ob('v4_hebilla'); P = [h.matrix_world @ v.co / MM for v in h.data.vertices]
xs = [(p.x, p.z) for p in P]; cx = sum(x for x, _ in xs) / len(xs); cz = sum(z for _, z in xs) / len(xs)
sxx = sum((x - cx) ** 2 for x, _ in xs); szz = sum((z - cz) ** 2 for _, z in xs); sxz = sum((x - cx) * (z - cz) for x, z in xs)
ang = 0.5 * math.atan2(2 * sxz, sxx - szz); print('[B] hebilla centro', round(cx, 2), round(cz, 2), 'eje principal (deg sobre X)', round(math.degrees(ang), 2), 'y min/max', round(min(p.y for p in P), 2), round(max(p.y for p in P), 2))
# normal media de las caras frontales y cinturon
cn = ob('v4_cinturon'); Pc = [cn.matrix_world @ v.co / MM for v in cn.data.vertices]; print('[B] cinturon bbox', R2((min(p.x for p in Pc), min(p.y for p in Pc), min(p.z for p in Pc))), R2((max(p.x for p in Pc), max(p.y for p in Pc), max(p.z for p in Pc))))
# --- deposito: cal y tapa
tk = ob('c7_gasogeno'); Pt = [tk.matrix_world @ v.co / MM for v in tk.data.vertices]
tcx, tcy = (min(p.x for p in Pt) + max(p.x for p in Pt)) / 2, (min(p.y for p in Pt) + max(p.y for p in Pt)) / 2; print('[D] eje deposito', round(tcx, 2), round(tcy, 2))
for n in ('c7_gasogeno_cal', 'c7_gasogeno_tapa', 'c7_gasogeno'):
    o = ob(n); P = [o.matrix_world @ v.co / MM for v in o.data.vertices]; lev = collections.defaultdict(list)
    for p in P: lev[round(p.z, 1)].append(math.hypot(p.x - tcx, p.y - tcy))
    print('[D]', n, 'niveles z: (n, rmin, rmax)', [(z, len(r), round(min(r), 2), round(max(r), 2)) for z, r in sorted(lev.items())][:40])
# --- cruces entre piezas del deposito
nm = ['c7_gasogeno', 'c7_gasogeno_cal', 'c7_gasogeno_tapa', 'c7_gasogeno_correas', 'c7_gasogeno_costura', 'c7_gasogeno_valvula', 'c7_gasogeno_tubo', 'c14_frame', 'c14_pad', 'c14_clamp', 'c14_straps', 'c14_quiver', 'c14_roll']
TT = {n: tree_of([ob(n)])[0] for n in nm}
for i in range(len(nm)):
    for j in range(i + 1, len(nm)):
        ov = TT[nm[i]].overlap(TT[nm[j]])
        if ov: print('[X] %s x %s: %d pares de tris' % (nm[i], nm[j], len(ov)))
