# Tento v2 - T-021.A7b - R1: borde inferior del blanco del ojo en arco ∩ continuo moviendo solo vertices de la mejilla.
# Perfil por raycast frontal (la vista de FC): altura del borde donde la mejilla corta el blanco, columna a columna.
import bpy, bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

EYE_C = {'L': Vector((0.1406, -0.1273, 1.1323))}
HALF = 0.024          # semiancho del tramo interior que se ajusta (el resto es el contorno redondo del ojo)
AMP = 0.0035          # centro mas alto que los extremos del tramo: ~2.9 px en FC (1 px = 1.2 mm)


def _bvh_obj(o):
    bm = bmesh.new(); bm.from_mesh(o.data)
    t = BVHTree.FromBMesh(bm); bm.free(); return t


def border_profile(body_bvh, eye_bvh, cx, n=25):
    xs = np.linspace(cx - HALF, cx + HALF, n)
    zs = np.arange(1.050, 1.140, 0.0005)
    out = []
    for x in xs:
        zb = None
        for z in zs:
            o = Vector((x, -1.0, z)); d = Vector((0, 1, 0))
            he = eye_bvh.ray_cast(o, d); hb = body_bvh.ray_cast(o, d)
            if he[0] is not None and (hb[0] is None or he[3] < hb[3] - 1e-6):
                zb = z; break
        out.append(zb if zb is not None else np.nan)
    return xs, np.array(out)


def cost_of(zb, xs, cx):
    if np.isnan(zb).any():
        return 1e3
    u = (xs - cx) / HALF
    tgt = AMP * (1 - u ** 2)
    r = zb - tgt
    r = r - r.mean()
    return float((r ** 2).sum()) * 1e6


def optimize(iters=6, step=0.0012, lim=0.006):
    body = bpy.data.objects['tento_body']; me = body.data
    eyeL = _bvh_obj(bpy.data.objects['tento_eye.L'])
    c = EYE_C['L']
    cand = [v.index for v in me.vertices if v.co.x > 0 and (v.co - c).length < 0.075 and v.co.z < c.z + 0.002
            and v.co.y < c.y - 0.01]
    orig = {i: me.vertices[i].co.copy() for i in cand}

    def evaluate():
        bm = bmesh.new(); bm.from_mesh(me); t = BVHTree.FromBMesh(bm); bm.free()
        xs, zb = border_profile(t, eyeL, c.x)
        return cost_of(zb, xs, c.x), zb

    best, zb0 = evaluate()
    start = best
    rng = np.random.default_rng(3)
    for _ in range(iters):
        for i in cand:
            for axis in (1, 2, 0):
                for sgn in (1, -1):
                    v = me.vertices[i]
                    old = v.co.copy()
                    v.co[axis] += sgn * step
                    if (v.co - orig[i]).length > lim:
                        v.co = old; continue
                    cst, _ = evaluate()
                    if cst < best - 1e-9:
                        best = cst
                    else:
                        v.co = old
    return dict(cand=cand, start=start, end=best, moved={i: round((me.vertices[i].co - orig[i]).length * 1000, 2) for i in cand})


def mirror_to_right(tol=2e-3):
    """Copia el movimiento de la mejilla izquierda a la derecha (vertice espejo por posicion)."""
    body = bpy.data.objects['tento_body']; me = body.data
    from mathutils.kdtree import KDTree
    kd = KDTree(len(me.vertices))
    for v in me.vertices: kd.insert(v.co, v.index)
    kd.balance()
    n = 0
    for v in me.vertices:
        if v.co.x > 1e-4:
            co, j, d = kd.find(Vector((-v.co.x, v.co.y, v.co.z)))
            # el espejo se busca con la posicion previa: aqui solo se usa para vertices ya movidos
    return n
