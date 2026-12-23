# T-630.5c: puños, cuello y bajo del jersey: borde limpio (suavizado a lo largo del bucle) y grosor (vuelta de 0,7 mm hacia el cuerpo).
# Los vertices nuevos heredan pesos y UV del borde (UV de area cero: la textura del borde se estira, sin romper el atlas). Parte de stage1.blend.
import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
M = 0.001
bpy.ops.wm.open_mainfile(filepath="C:/Users/usuario/humano_lab/t5c/stage1.blend")
rig = bpy.data.objects['TinyHuman_body.rig']; rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
body = bpy.data.objects['TinyHuman_body']; o = bpy.data.objects['outfit_jersey']; me = o.data
dg = bpy.context.evaluated_depsgraph_get(); bb = BVHTree.FromObject(body, dg)
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.edges.ensure_lookup_table(); bm.faces.ensure_lookup_table()
adj = {}
for e in bm.edges:
    if e.is_boundary: a, b = e.verts[0].index, e.verts[1].index; adj.setdefault(a, []).append(b); adj.setdefault(b, []).append(a)
seen = set(); loops = []
for s in list(adj):
    if s in seen: continue
    lp = [s]; seen.add(s); cur = s
    while True:
        nx = [n for n in adj[cur] if n not in seen]
        if not nx: break
        cur = nx[0]; seen.add(cur); lp.append(cur)
    loops.append(lp)
def rough(lp):
    co = np.array([bm.verts[i].co[:] for i in lp]) / M; sm = sum(np.roll(co, k, 0) for k in range(-2, 3)) / 5; return np.linalg.norm(co - sm, axis=1).mean()
print("rugosidad antes", [round(rough(l), 3) for l in loops])
# 1. suavizado del borde a lo largo del bucle (cerrado) y de los dos anillos interiores con peso decreciente
bset = set(adj)
for it in range(6):
    new = {}
    for lp in loops:
        n = len(lp)
        for k, i in enumerate(lp):
            p = bm.verts[lp[(k - 1) % n]].co + bm.verts[lp[(k + 1) % n]].co; new[i] = (p * 0.5 - bm.verts[i].co) * 0.5
    for i, d in new.items(): bm.verts[i].co += d
ring1 = {v.index for i in bset for v in [bm.verts[i]] for e in v.link_edges for v in e.verts} - bset
ring2 = {v.index for i in ring1 for v in [bm.verts[i]] for e in v.link_edges for v in e.verts} - bset - ring1
for it in range(3):
    for ring, f in ((ring1, 0.35), (ring2, 0.2)):
        tgt = {}
        for i in ring:
            v = bm.verts[i]; nb = [e.other_vert(v).co for e in v.link_edges]
            if nb: tgt[i] = (sum(nb, Vector()) / len(nb) - v.co) * f
        for i, d in tgt.items(): bm.verts[i].co += d
print("rugosidad despues", [round(rough(l), 3) for l in loops])
# 2. vuelta de grosor: vertices nuevos desplazados hacia el cuerpo, como mucho el 80 % de la holgura
dl = bm.verts.layers.deform.active; uvl = bm.loops.layers.uv.active
newv = {}
bm.verts.ensure_lookup_table()
for lp in loops:
    for i in lp:
        bm.verts.index_update(); bm.verts.ensure_lookup_table()
        v = bm.verts[i]; loc, nr, idx, d = bb.find_nearest(v.co)
        off = min(0.7 * M, 0.8 * d) if loc is not None else 0.4 * M
        dirv = (loc - v.co).normalized() if loc is not None else -v.normal
        nv = bm.verts.new(v.co + dirv * off); newv[i] = nv
        if dl:
            for g, w in v[dl].items(): nv[dl][g] = w
bm.verts.ensure_lookup_table(); nf = 0
for e in [e for e in bm.edges if e.is_boundary and e.verts[0].index in newv and e.verts[1].index in newv]:
    l = e.link_loops[0]; f = l.face; v0 = l.vert; v1 = l.link_loop_next.vert
    if v0.index not in newv or v1.index not in newv: continue
    q = bm.faces.new((v1, v0, newv[v0.index], newv[v1.index])); q.material_index = f.material_index; q.smooth = True
    uv0 = l[uvl].uv.copy(); uv1 = l.link_loop_next[uvl].uv.copy()
    for lq in q.loops:
        lq[uvl].uv = uv0 if lq.vert in (v0, newv[v0.index]) else uv1
    nf += 1
print("caras nuevas", nf)
bm.to_mesh(me); bm.free(); me.update()
bpy.ops.wm.save_as_mainfile(filepath="C:/Users/usuario/humano_lab/t5c/stage2.blend"); print("OK stage2")
