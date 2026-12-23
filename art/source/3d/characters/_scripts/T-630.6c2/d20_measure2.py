# T-630.6c2 d20: medidas desde el .blend guardado, distancia equipo-ropa, silueta contra c1 y pesos del cuerpo.
# blender -b --python d20_measure2.py -- <nuevo.blend> <original_c1.blend> <salida.json>
import sys, os, json, math
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c1")
from rlib import *
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
R = {}

def load(path, pose):
    bpy.ops.wm.open_mainfile(filepath=path)
    rg = bpy.data.objects['TinyHuman_body.rig']; rg.data.pose_position = pose; bpy.context.view_layer.update()
def ev(n):
    o = bpy.data.objects[n]; dg = bpy.context.evaluated_depsgraph_get(); oe = o.evaluated_get(dg); me = oe.to_mesh()
    P = [(oe.matrix_world @ v.co) / MM for v in me.vertices]; oe.to_mesh_clear(); return P
def ext(P): return [round(max(p[i] for p in P) - min(p[i] for p in P), 2) for i in range(3)]
def pca_ext(P):
    A = np.array([[p.x, p.y, p.z] for p in P]); A = A - A.mean(0); u, s, vt = np.linalg.svd(A, full_matrices=False)
    pr = A @ vt.T; return [round(float(pr[:, i].max() - pr[:, i].min()), 2) for i in range(3)]

# ---- silueta y cuerpo: original vs nuevo (en pose y reposo) ----
sil = {}
for tag, path in (('orig', a[1]), ('new', a[0])):
    load(path, 'POSE')
    names = [o.name for o in bpy.data.objects if o.type == 'MESH' and o.name not in ('hair_cards',)]
    PP = [p for n in names for p in ev(n)]
    sil[tag] = {'bbox': ext(PP), 'min': [round(min(p[i] for p in PP), 2) for i in range(3)], 'max': [round(max(p[i] for p in PP), 2) for i in range(3)]}
    # mascara de silueta: ocupacion en rejillas de 1 mm de vertices muestreados con el relleno de las aristas no hace falta: comparamos perfil de radio por z
    prof = {}
    for p in PP:
        k = int(p.z // 2); prof.setdefault(k, [1e9, -1e9, 1e9, -1e9])
        q = prof[k]; q[0] = min(q[0], p.x); q[1] = max(q[1], p.x); q[2] = min(q[2], p.y); q[3] = max(q[3], p.y)
    sil[tag]['prof'] = prof
dmax = 0.0; dsum = 0.0; cnt = 0
for k, q in sil['orig']['prof'].items():
    n2 = sil['new']['prof'].get(k)
    if n2:
        dd = max(abs(q[i] - n2[i]) for i in range(4)); dmax = max(dmax, dd); dsum += dd; cnt += 1
R['silueta'] = {'bbox_orig': sil['orig']['bbox'], 'bbox_nuevo': sil['new']['bbox'], 'dif_max_perfil_mm': round(dmax, 2), 'dif_media_perfil_mm': round(dsum / max(cnt, 1), 2)}
print("[S]", R['silueta'], flush=True)

# ---- pesos del cuerpo ----
load(a[1], 'POSE'); b0 = bpy.data.objects['TinyHuman_body']; g0 = [g.name for g in b0.vertex_groups]; sk0 = len(b0.data.shape_keys.key_blocks) if b0.data.shape_keys else 0
load(a[0], 'POSE'); b1 = bpy.data.objects['TinyHuman_body']; g1 = [g.name for g in b1.vertex_groups]; sk1 = len(b1.data.shape_keys.key_blocks) if b1.data.shape_keys else 0
R['cuerpo'] = {'grupos_antes': len(g0), 'grupos_ahora': len(g1), 'mismos_nombres': g0 == g1, 'shape_keys_antes': sk0, 'shape_keys_ahora': sk1,
               'vertices_sin_peso': sum(1 for v in b1.data.vertices if not v.groups)}
print("[W]", R['cuerpo'], flush=True)

# ---- medidas desde el .blend guardado, en REST (equipo) ----
load(a[0], 'REST')
M = {}
c = ev('v4_coraza')
fr = [p.z for p in c if abs(p.x) < 4 and p.y < 0]; bk = [p.z for p in c if abs(p.x) < 4 and p.y > 0]
M['coraza_largo_centro_delante'] = round(max(fr) - min(fr), 2); M['coraza_largo_centro_detras'] = round(max(bk) - min(bk), 2); M['coraza_bbox'] = ext(c)
M['rodete_alto'] = ext(ev('v4_rodete'))[2]; M['rodete_bbox'] = ext(ev('v4_rodete'))
S = [p for p in ev('outfit_soles') if p.x > 0]; M['suela_espesor'] = round(max(p.z for p in S) - min(p.z for p in S), 2)
t = ev('outfit_trousers'); M['pantalon_bbox'] = ext(t); M['pantalon_z'] = [round(min(p.z for p in t), 2), round(max(p.z for p in t), 2)]
M['cana_z'] = [round(min(p.z for p in ev('v4_cana_botas')), 2), round(max(p.z for p in ev('v4_cana_botas')), 2)]
# hombrera: polilineas de la fila central de la malla guardada (out_[i][j] = i*7+j)
h = bpy.data.objects['v4_hombrera']; hv = h.data.vertices; NV = 6; NU = 6
def L(ids): return sum((hv[ids[k + 1]].co - hv[ids[k]].co).length for k in range(len(ids) - 1)) / MM
M['hombrera_largo_j'] = round(L([3 * (NV + 1) + j for j in range(NV + 1)]), 2); M['hombrera_ancho_i'] = round(L([i * (NV + 1) + 3 for i in range(NU + 1)]), 2)
_Tm = BVHTree.FromObject(bpy.data.objects['v4_mangas'], bpy.context.evaluated_depsgraph_get())
_c = bpy.data.objects['v4_hombrera'].matrix_world @ hv[3 * (NV + 1) + 3].co
M['hombrera_grosor_centro_sobre_manga'] = round(_Tm.find_nearest(_c)[3] / MM, 2)
M['hombrera_vertices'] = len(hv)
M['hombrera_bbox_pca'] = pca_ext(ev('v4_hombrera'))
# grapas: una barra = componente conectada
gb = bpy.data.objects['v4_grapas']; bm = bmesh.new(); bm.from_mesh(gb.data); bm.verts.ensure_lookup_table()
seen = set(); lens = []
for v0 in bm.verts:
    if v0.index in seen: continue
    comp = [v0]; seen.add(v0.index); st = [v0]
    while st:
        v = st.pop()
        for e in v.link_edges:
            w = e.other_vert(v)
            if w.index not in seen: seen.add(w.index); comp.append(w); st.append(w)
    pts = [gb.matrix_world @ v.co / MM for v in comp]
    lens.append(max((p - q).length for p in pts for q in pts))
M['grapas_largo_barras'] = [round(x, 2) for x in lens]
# hebilla: ancho por cuerda 3D maxima del contorno en el plano horizontal del cinturon, y alto
hb = [p for p in ev('v4_hebilla')]
M['hebilla_alto'] = round(max(p.z for p in hb) - min(p.z for p in hb), 2)
M['hebilla_ancho_cuerda'] = round(max(((p.x - q.x) ** 2 + (p.y - q.y) ** 2) ** 0.5 for p in hb for q in hb), 2)
cb = ev('v4_cinturon'); M['cinturon_alto'] = round(max(p.z for p in cb) - min(p.z for p in cb), 2)
cv = bpy.data.objects['v4_cinturon'].data.vertices; M['cinturon_grosor'] = round((cv[0].co - cv[3].co).length / MM, 2); M['cinturon_ancho_perfil'] = round((cv[0].co - cv[1].co).length / MM, 2)
M['geofono_dims_pca'] = pca_ext(ev('v4_geofono'))
# rodilleras
rr = ev('v4_rodilleras'); tl = [p for p in rr if p.x > 0]
M['rodillera_alto'] = round(max(p.z for p in tl) - min(p.z for p in tl), 2)
M['rodillera_ancho_pca'] = pca_ext(tl)
dgp = bpy.context.evaluated_depsgraph_get(); Tt = BVHTree.FromObject(bpy.data.objects['outfit_trousers'], dgp)
ds = []
for p in tl:
    r = Tt.find_nearest(p * MM)
    if r[0] is not None: ds.append(r[3] / MM)
M['rodillera_dist_max_a_pantalon'] = round(max(ds), 2)
# tiras de muslo: una por pierna, sin cruzar x=0
ti = ev('v4_rodilleras_tiras'); M['tiras_cruzan_centro'] = any(abs(p.x) < 1.0 for p in ti); M['tiras_x_min_abs'] = round(min(abs(p.x) for p in ti), 2)
M['tiras_z'] = [round(min(p.z for p in ti), 2), round(max(p.z for p in ti), 2)]
R['medidas'] = M
for k, v in M.items(): print("[M]", k, v, flush=True)

# ---- distancia equipo-ropa en reposo y pose ----
def signed(tree, p):
    r = tree.find_nearest(p)
    if r[0] is None: return 99.0
    s = 1.0 if (p - r[0]).dot(r[1]) >= 0 else -1.0
    return s * r[3] / MM
PAIRS = {'v4_cinturon': ['v4_coraza', 'outfit_trousers'], 'v4_diagonal': ['v4_coraza'], 'v4_hebilla': ['v4_cinturon'], 'v4_parche': ['v4_coraza'], 'v4_grapas': ['v4_parche'],
         'v4_geofono': ['v4_coraza'], 'v4_ataduras_mangas': ['v4_mangas'], 'v4_hombrera': ['v4_mangas', 'TinyHuman_body'], 'v4_rodilleras': ['outfit_trousers'],
         'v4_rodilleras_tiras': ['outfit_trousers', 'v4_cana_botas'], 'v4_cana_botas': ['outfit_trousers'], 'outfit_boots': ['outfit_soles']}
R['distancias'] = {}
rig = bpy.data.objects['TinyHuman_body.rig']
for pose in ('REST', 'POSE'):
    rig.data.pose_position = pose; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    for n, tg in PAIRS.items():
        trees = [BVHTree.FromObject(bpy.data.objects[t], dg) for t in tg]
        d = sorted(min((signed(T_, p * MM) for T_ in trees), key=abs) for p in ev(n))
        R['distancias'][pose + ':' + n] = {'min': round(d[0], 2), 'p10': round(d[len(d) // 10], 2), 'med': round(d[len(d) // 2], 2), 'p90': round(d[int(len(d) * .9)], 2), 'max': round(d[-1], 2)}
        print("[D]", pose, n.ljust(22), R['distancias'][pose + ':' + n], flush=True)
rig.data.pose_position = 'POSE'
json.dump(R, open(a[2], 'w'), indent=1)
