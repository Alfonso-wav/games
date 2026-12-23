# T-630.5c: diagnostico del jersey (solo lectura): bordes abiertos, bucles, grosor (rayo hacia dentro), rugosidad del borde de punos y cuello.
import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
M = 0.001
bpy.ops.wm.open_mainfile(filepath="C:/Users/usuario/humano_lab/t5c/stage1.blend")
rig = bpy.data.objects['TinyHuman_body.rig']; rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
o = bpy.data.objects['outfit_jersey']; me = o.data
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.edges.ensure_lookup_table()
print("jersey v", len(bm.verts), "f", len(bm.faces), "bordes abiertos", sum(1 for e in bm.edges if e.is_boundary), "no-manifold", sum(1 for e in bm.edges if not e.is_manifold and not e.is_boundary))
# bucles de borde
bv = {v.index for e in bm.edges if e.is_boundary for v in e.verts}; seen = set(); loops = []
adj = {}
for e in bm.edges:
    if e.is_boundary: a, b = e.verts[0].index, e.verts[1].index; adj.setdefault(a, []).append(b); adj.setdefault(b, []).append(a)
for s in bv:
    if s in seen: continue
    lp = [s]; seen.add(s); cur = s
    while True:
        nx = [n for n in adj[cur] if n not in seen]
        if not nx: break
        cur = nx[0]; seen.add(cur); lp.append(cur)
    loops.append(lp)
for lp in loops:
    co = np.array([bm.verts[i].co[:] for i in lp]) / M; c = co.mean(0)
    # rugosidad: desviacion respecto a la media movil (ventana 5, cerrada)
    sm = sum(np.roll(co, k, 0) for k in range(-2, 3)) / 5; dev = np.linalg.norm(co - sm, axis=1)
    seg = np.linalg.norm(co - np.roll(co, 1, 0), axis=1)
    print("bucle n=%d centro %s dev medio %.3f max %.3f mm, segmento med %.2f max %.2f" % (len(lp), c.round(1).tolist(), dev.mean(), dev.max(), np.median(seg), seg.max()))
# grosor: rayo hacia dentro
dg = bpy.context.evaluated_depsgraph_get(); bvh = BVHTree.FromBMesh(bm)
th = []
for v in bm.verts:
    h = bvh.ray_cast(v.co - v.normal * 1e-5, -v.normal, 0.01)
    if h[0] is not None: th.append(h[3] / M)
print("vertices con pared opuesta", len(th), "de", len(bm.verts), "grosor mediano", np.median(th) if th else None)
bm.free()
