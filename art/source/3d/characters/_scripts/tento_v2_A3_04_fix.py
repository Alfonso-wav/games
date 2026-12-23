# tento_v2_A3_04_fix.py - correcciones de pesos tras la revision de poses (T-021.A3). Blender 5.3.
#   exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A3_04_fix.py", encoding="utf-8").read())
#   smooth_weights("tento_vest", iters=6)
import bpy, bmesh
import numpy as np


def smooth_weights(objname, iters=6, lam=0.6, max_inf=4):
    """Suaviza los pesos de un objeto sobre sus aristas (laplaciano) para quitar dientes de sierra; <=4 influencias."""
    o = bpy.data.objects[objname]
    names = [g.name for g in o.vertex_groups]
    pos = {g.index: i for i, g in enumerate(o.vertex_groups)}
    n = len(o.data.vertices)
    W = np.zeros((n, len(names)))
    for v in o.data.vertices:
        for g in v.groups:
            W[v.index, pos[g.group]] = g.weight
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    nb = [[e.other_vert(v).index for e in v.link_edges] for v in bm.verts]
    bm.free()
    for _ in range(iters):
        N = W.copy()
        for i in range(n):
            if nb[i]:
                N[i] = (1 - lam) * W[i] + lam * W[nb[i]].mean(0)
        W = N
    for i in range(n):
        if (W[i] > 1e-4).sum() > max_inf:
            keep = np.argsort(W[i])[::-1][:max_inf]
            m = np.zeros_like(W[i]); m[keep] = W[i][keep]; W[i] = m
        s = W[i].sum()
        if s > 0:
            W[i] /= s
    for g in list(o.vertex_groups):
        g.remove(list(range(n)))
    for i in range(n):
        for j, nm in enumerate(names):
            if W[i, j] > 1e-4:
                o.vertex_groups[nm].add([i], float(W[i, j]), "REPLACE")
    return n


def sharpen_region(objname, power=1.6, region=None, max_inf=4):
    """Eleva los pesos a `power` (y renormaliza) en los vertices de `region(co)->mascara`: transicion mas corta, menos colapso."""
    o = bpy.data.objects[objname]
    names = [g.name for g in o.vertex_groups]
    pos = {g.index: i for i, g in enumerate(o.vertex_groups)}
    n = len(o.data.vertices)
    co = np.array([v.co[:] for v in o.data.vertices])
    W = np.zeros((n, len(names)))
    for v in o.data.vertices:
        for g in v.groups:
            W[v.index, pos[g.group]] = g.weight
    mask = region(co) if region else np.ones(n, bool)
    for i in np.where(mask)[0]:
        w = W[i] ** power
        if w.sum() > 0:
            W[i] = w / w.sum()
    for g in list(o.vertex_groups):
        g.remove(list(range(n)))
    for i in range(n):
        for j, nm in enumerate(names):
            if W[i, j] > 1e-4:
                o.vertex_groups[nm].add([i], float(W[i, j]), "REPLACE")
    return int(mask.sum())


def vest_from_body(iters=4):
    """Pesos del chaleco = los del vertice del cuerpo mas cercano (tras cambiar los del cuerpo) + suavizado leve."""
    body = bpy.data.objects["tento_body"]; v = bpy.data.objects["tento_vest"]
    names = [g.name for g in body.vertex_groups]
    pos = {g.index: i for i, g in enumerate(body.vertex_groups)}
    cob = np.array([x.co[:] for x in body.data.vertices])
    Wb = np.zeros((len(cob), len(names)))
    for x in body.data.vertices:
        for g in x.groups:
            Wb[x.index, pos[g.group]] = g.weight
    for g in list(v.vertex_groups):
        v.vertex_groups.remove(g)
    for nm in names:
        v.vertex_groups.new(name=nm)
    for x in v.data.vertices:
        k = int(np.argmin(np.linalg.norm(cob - np.array(x.co[:]), axis=1)))
        for j, nm in enumerate(names):
            if Wb[k, j] > 1e-4:
                v.vertex_groups[nm].add([x.index], float(Wb[k, j]), "REPLACE")
    return smooth_weights("tento_vest", iters=iters)


def pierce_report(poses=None, margin=0.0):
    """Vertices del chaleco por debajo de la superficie del cuerpo (en cada pose) y profundidad maxima en cm."""
    from mathutils.bvhtree import BVHTree
    exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A3_03_poses.py", encoding="utf-8").read(), globals())
    body = bpy.data.objects["tento_body"]; vest = bpy.data.objects["tento_vest"]
    out = {}
    for n in (poses or POSE_ORDER):
        load_pose(n)
        dg = bpy.context.evaluated_depsgraph_get()
        eb = body.evaluated_get(dg); mb = eb.to_mesh()
        bvh = BVHTree.FromPolygons([v.co.copy() for v in mb.vertices], [tuple(pl.vertices) for pl in mb.polygons])
        ev = vest.evaluated_get(dg); mv = ev.to_mesh()
        bad, depth = 0, 0.0
        for v in mv.vertices:
            loc, nrm, idx, dist = bvh.find_nearest(v.co)
            if loc is not None and (v.co - loc).dot(nrm) < -margin:
                bad += 1; depth = max(depth, dist)
        out[n] = (bad, round(depth * 100, 2))
        eb.to_mesh_clear(); ev.to_mesh_clear()
    arm_obj().animation_data.action = None
    clear_pose()
    return out
