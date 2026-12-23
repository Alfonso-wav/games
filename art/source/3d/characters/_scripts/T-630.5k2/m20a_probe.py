# T-630.5k2 m20a: islas UV del jersey, densidad px/mm y parche del cuello.
import bpy, bmesh, math
import numpy as np
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath="C:/tmp5k2/p1.blend")
M = 0.001; J = bpy.data.objects['outfit_jersey']; me = J.data
uvl = me.uv_layers.active.data
print("[U] uv layers", [u.name for u in me.uv_layers], "polys", len(me.polygons), "verts", len(me.vertices), "mat", [m.name for m in me.materials])
mat = me.materials[0]
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE' and n.image: print("[U] tex", n.label or n.name, n.image.name, tuple(n.image.size))
RES = 3072
# union-find por vertice UV (isla)
par = {}
def find(a):
    while par.setdefault(a, a) != a:
        par[a] = par[par[a]]; a = par[a]
    return a
key = lambda uv: (round(uv.x, 5), round(uv.y, 5))
for p in me.polygons:
    ks = [(p.vertices[i], key(uvl[l].uv)) for i, l in enumerate(p.loop_indices)]
    for a, b in zip(ks, ks[1:]+ks[:1]):
        pass
# isla por poligono: une polys que comparten arista con las mismas uv en ambos extremos
edge_uv = {}
for p in me.polygons:
    li = list(p.loop_indices); n = len(li)
    for i in range(n):
        a = (p.vertices[i], key(uvl[li[i]].uv)); b = (p.vertices[(i+1) % n], key(uvl[li[(i+1) % n]].uv))
        k = tuple(sorted((a, b)))
        edge_uv.setdefault(k, []).append(p.index)
pp = list(range(len(me.polygons)));
def f2(a):
    while pp[a] != a: pp[a] = pp[pp[a]]; a = pp[a]
    return a
for k, v in edge_uv.items():
    for x in v[1:]: pp[f2(x)] = f2(v[0])
isl = {}
for p in me.polygons: isl.setdefault(f2(p.index), []).append(p.index)
print("[U] islas", len(isl))
for r, ps in sorted(isl.items(), key=lambda kv: -len(kv[1]))[:8]:
    us = [uvl[l].uv for i in ps for l in me.polygons[i].loop_indices]
    ma = sum(me.polygons[i].area for i in ps)/M**2
    ua = 0.0
    for i in ps:
        li = list(me.polygons[i].loop_indices)
        s = 0.0
        for j in range(len(li)):
            a = uvl[li[j]].uv; b = uvl[li[(j+1) % len(li)]].uv; s += a.x*b.y-b.x*a.y
        ua += abs(s)/2
    zs = [J.matrix_world @ me.vertices[v].co for i in ps for v in me.polygons[i].vertices]
    print("[U] isla polys %d uv bbox u %.3f..%.3f v %.3f..%.3f  area malla %.0f mm2 px/mm %.1f  z %.0f..%.0f" % (len(ps), min(u.x for u in us), max(u.x for u in us), min(u.y for u in us), max(u.y for u in us), ma, math.sqrt(ua*RES*RES/ma), min(p.z for p in zs)/M, max(p.z for p in zs)/M))
# anisotropia en el pecho: u por mm y v por mm (isla grande, caras frente z 60..75)
du, dv = [], []
for p in me.polygons:
    c = J.matrix_world @ p.center
    if 0.060 < c.z < 0.075 and abs(c.x) < 0.006 and c.y < 0:
        li = list(p.loop_indices); vs = [me.vertices[v].co for v in p.vertices]
        e = (vs[1]-vs[0]).length/M; eu = uvl[li[1]].uv-uvl[li[0]].uv; e2 = (vs[2]-vs[1]).length/M; eu2 = uvl[li[2]].uv-uvl[li[1]].uv
        du.append((eu.length/e if e > 0 else 0, eu2.length/e2 if e2 > 0 else 0))
print("[U] pecho uv/mm aristas (mediana a, b)", np.median([d[0] for d in du]) if du else None, np.median([d[1] for d in du]) if du else None, "n", len(du))
# parche del cuello actual
col = [p for p in me.polygons if all((J.matrix_world @ me.vertices[v].co).z > 0.079 for v in p.vertices) and all(0.63 < uvl[l].uv.x < 0.82 and 0.55 < uvl[l].uv.y < 0.61 for l in p.loop_indices)]
print("[U] caras cuello (parche)", len(col), "area malla mm2 %.0f" % (sum(p.area for p in col)/M**2))
ua = 0
for p in col:
    li = list(p.loop_indices); s = 0
    for j in range(len(li)):
        a = uvl[li[j]].uv; b = uvl[li[(j+1) % len(li)]].uv; s += a.x*b.y-b.x*a.y
    ua += abs(s)/2
print("[U] cuello px/mm actual %.1f" % math.sqrt(ua*RES*RES/(sum(p.area for p in col)/M**2)))
