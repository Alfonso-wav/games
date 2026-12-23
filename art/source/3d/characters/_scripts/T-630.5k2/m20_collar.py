# T-630.5k2 m20: UV propias del cuello vuelto, a la escala del pecho (misma isla de punto), espejadas desde el centro delantero.
# Entrada C:/tmp5k2/p1.blend, salida C:/tmp5k2/p2.blend
import bpy, bmesh, math, sys
import numpy as np
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath="C:/tmp5k2/p1.blend")
M = 0.001; J = bpy.data.objects['outfit_jersey']; me = J.data; RES = 2048
rig = bpy.data.objects['TinyHuman_body.rig']
uvl = me.uv_layers.active.data
mw = J.matrix_world
# 1. ajuste lineal uv = c + B (x,z) en el pecho frontal (caras z 60..76, y<0, |x|<10)
X, Y = [], []
for p in me.polygons:
    c = mw @ p.center
    if 0.060 < c.z < 0.076 and abs(c.x) < 0.010 and c.y < 0:
        for l, v in zip(p.loop_indices, p.vertices):
            q = mw @ me.vertices[v].co; X.append((q.x/M, q.z/M, 1.0)); Y.append((uvl[l].uv.x, uvl[l].uv.y))
X = np.array(X); Y = np.array(Y)
best = None
for sgn in (1, -1):
    sel = (X[:, 0]*sgn > 0.5) & (X[:, 0]*sgn < 9.5)
    cf_, _, _, _ = np.linalg.lstsq(X[sel], Y[sel], rcond=None)
    rms = math.sqrt(float(np.mean((X[sel]@cf_-Y[sel])**2)))
    allr = np.abs(X@cf_-Y).max(1); ok = (allr < 0.004) & (X[:, 0]*sgn > 0.2)
    ext = float((X[ok, 0]*sgn).max()) if ok.any() else 0
    print("[C] lado", sgn, "n", int(sel.sum()), "rms %.5f" % rms, "extension valida |x| hasta %.1f mm" % ext, "B u", np.round(cf_[:2, 0], 5).tolist(), "B v", np.round(cf_[:2, 1], 5).tolist())
    if best is None or rms < best[0]: best = (rms, sgn, cf_, ext)
rms, SG, coef, EXT = best
print("[C] uso lado", SG, "rms %.5f" % rms)
# --- ajuste por isla UV conectada (sustituye al anterior) ---
key = lambda uv: (round(uv.x, 5), round(uv.y, 5))
edge_uv = {}
for p in me.polygons:
    li = list(p.loop_indices); n = len(li)
    for i in range(n):
        a = (p.vertices[i], key(uvl[li[i]].uv)); b = (p.vertices[(i+1) % n], key(uvl[li[(i+1) % n]].uv))
        edge_uv.setdefault(tuple(sorted((a, b))), []).append(p.index)
adj = {}
for v in edge_uv.values():
    for x in v:
        for y in v:
            if x != y: adj.setdefault(x, set()).add(y)
best = None
for sx in (3.0, -3.0):
    seed = min((p for p in me.polygons if (mw @ p.center).y < 0), key=lambda p: ((mw @ p.center)-Vector((sx*M, -8*M, 66*M))).length).index
    seen = {seed}; fr = [seed]
    while fr:
        nf = []
        for i in fr:
            for j in adj.get(i, ()):
                if j not in seen: seen.add(j); nf.append(j)
        fr = nf
    X, Y = [], []
    for i in seen:
        p = me.polygons[i]; c = mw @ p.center
        if 0.058 < c.z < 0.078 and abs(c.x) < 0.012 and c.y < 0:
            for l, v in zip(p.loop_indices, p.vertices):
                q = mw @ me.vertices[v].co; X.append((q.x/M, q.z/M, 1.0)); Y.append((uvl[l].uv.x, uvl[l].uv.y))
    X = np.array(X); Y = np.array(Y)
    if len(X) < 12: print("[C] semilla", sx, "isla", len(seen), "pocos puntos", len(X)); continue
    cf_, _, _, _ = np.linalg.lstsq(X, Y, rcond=None); rms = math.sqrt(float(np.mean((X@cf_-Y)**2)))
    sg = 1 if sx > 0 else -1
    ok = (np.abs(X@cf_-Y).max(1) < 0.004)
    ext = float((X[ok, 0]*sg).max()) if ok.any() else 0
    mn_ = float((X[ok, 0]*sg).min()) if ok.any() else 0
    print("[C] semilla x", sx, "isla polys", len(seen), "n", len(X), "rms %.5f" % rms, "x valido (signo lado) %.1f..%.1f" % (mn_, ext), "Bu", np.round(cf_[:2, 0], 5).tolist(), "Bv", np.round(cf_[:2, 1], 5).tolist())
    if best is None or rms < best[0]: best = (rms, sg, cf_, ext)
rms, SG, coef, EXT = best
print("[C] uso isla lado", SG, "rms %.5f ext %.1f" % (rms, EXT))
# 2. caras del cuello (parche) y niveles
col = [p for p in me.polygons if all((mw @ me.vertices[v].co).z > 0.079 for v in p.vertices) and all(0.63 < uvl[l].uv.x < 0.82 and 0.55 < uvl[l].uv.y < 0.61 for l in p.loop_indices)]
colset = {p.index for p in col}
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bm.verts.ensure_lookup_table()
cf = [bm.faces[i] for i in colset]; cv = {v for f in cf for v in f.verts}
base = {v for v in cv if any(f.index not in colset for f in v.link_faces)}
lvl = {v: 0 for v in base}; fr = list(base)
while fr:
    nf = []
    for v in fr:
        for e in v.link_edges:
            o = e.other_vert(v)
            if o in cv and o not in lvl: lvl[o] = lvl[v]+1; nf.append(o)
    fr = nf
print("[C] verts cuello", len(cv), "base", len(base), "niveles", sorted({lvl[v] for v in cv}), "caras", len(cf))
# 3. eje y centro; angulo desde el frente (-Y)
nb = rig.data.bones['neck_01']; ax = ((rig.matrix_world @ nb.tail_local) - (rig.matrix_world @ nb.head_local)).normalized()
cen = sum((mw @ v.co for v in base), Vector())/len(base)
fwd = Vector((0, -1, 0)); fwd -= ax*fwd.dot(ax); fwd.normalize(); side = ax.cross(fwd)
def phi(v):
    r = (mw @ v.co) - cen; r -= ax*r.dot(ax)
    return math.atan2(r.dot(side), r.dot(fwd))
Rb = float(np.mean([((mw @ v.co)-cen - ax*((mw @ v.co)-cen).dot(ax)).length for v in base]))
print("[C] radio base %.2f mm" % (Rb/M))
# columnas: nivel->vertice por angulo; longitud de perfil acumulada por columna = vecino de nivel menor mas cercano en angulo
byl = {}
for v in cv: byl.setdefault(lvl[v], []).append(v)
prof = {v: 0.0 for v in byl[0]}
for k in range(1, max(byl)+1):
    for v in byl[k]:
        nbrs = [e.other_vert(v) for e in v.link_edges if e.other_vert(v) in lvl and lvl[e.other_vert(v)] == k-1]
        pv = min(nbrs, key=lambda o: ((mw @ o.co)-(mw @ v.co)).length)
        prof[v] = prof[pv] + ((mw @ pv.co)-(mw @ v.co)).length
# 4. uv = c + B (x_c + a, z_c + p) con a = |phi|*Rb (espejo en el frente y la espalda), p = perfil
Z0 = 62.0
WF = max(4.0, min(EXT-1.3, 8.5))
def fold(a):
    m = a % (2*WF)
    return m if m <= WF else 2*WF-m
X0 = 0
uvmap = {}
for v in cv:
    a = abs(phi(v))*Rb/M; p = prof[v]/M
    xx = SG*(0.6 + fold(a)); zz = Z0 + p
    uvmap[v.index] = tuple(coef[0]*xx + coef[1]*zz + coef[2])
amax = max(abs(phi(v)) for v in cv)*Rb/M
print("[C] a max %.1f mm perfil max %.1f mm -> x %.1f..%.1f z %.1f..%.1f" % (amax, max(prof.values())/M, X0, X0+amax, Z0, Z0+max(prof.values())/M))
for pidx in colset:
    pol = me.polygons[pidx]
    for l, v in zip(pol.loop_indices, pol.vertices): uvl[l].uv = uvmap[v]
# 5. suavizado: todas las caras del cuello y su entorno lisas; normales por defecto
for pol in me.polygons: pol.use_smooth = True
me.update()
# 6. medida px/mm
am = sum(me.polygons[i].area for i in colset)/M**2; ua = 0.0
for i in colset:
    li = list(me.polygons[i].loop_indices); s = 0.0
    for j in range(len(li)):
        a = uvl[li[j]].uv; b = uvl[li[(j+1) % len(li)]].uv; s += a.x*b.y-b.x*a.y
    ua += abs(s)/2
print("[C] cuello px/mm (textura 2048) %.1f  area malla %.0f mm2 area UV %.4f" % (math.sqrt(ua*RES*RES/am), am, ua))
# pecho de referencia
print("[C] pecho de referencia px/mm %.1f" % (math.sqrt(abs(np.linalg.det(coef[:2, :2]))*RES*RES)))
me.calc_loop_triangles(); print("[C] tris jersey", len(me.loop_triangles))
bpy.ops.wm.save_as_mainfile(filepath="C:/tmp5k2/p2.blend")
