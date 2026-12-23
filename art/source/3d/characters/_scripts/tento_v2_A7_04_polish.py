# Tento v2 - T-021.A7 - paso 4: pulido de matcap (Taubin sin encoger) en tronco y piernas del cuerpo.
# No cambia la topologia ni las articulaciones (hombros, codos, cuello y cabeza quedan fuera de la mascara).
import bpy, bmesh
import numpy as np
from mathutils import Vector


def _smooth(t):
    return t * t * (3 - 2 * t)


def body_mask(co):
    """Peso 0-1 por vertice: tronco (z < 0.62) y piernas completos; por encima, solo el eje central."""
    z, ax = co[2], abs(co[0])
    w_low = 1.0 - _smooth(min(max((z - 0.56) / 0.08, 0.0), 1.0))          # 1 bajo 0.56, 0 sobre 0.64
    w_mid = (1.0 - _smooth(min(max((ax - 0.16) / 0.06, 0.0), 1.0))) * (1.0 - _smooth(min(max((z - 0.80) / 0.08, 0.0), 1.0)))
    return max(w_low, w_mid * _smooth(min(max((z - 0.50) / 0.10, 0.0), 1.0)))


def taubin_body(iters=3, lam=0.5, mu=-0.53, report=True):
    o = bpy.data.objects['tento_body']
    me = o.data
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    w = np.array([body_mask(v.co) for v in bm.verts])
    p0 = np.array([v.co[:] for v in bm.verts])
    nbrs = [[e.other_vert(v).index for e in v.link_edges] for v in bm.verts]
    p = p0.copy()
    for _ in range(iters):
        for f in (lam, mu):
            d = np.array([p[n].mean(axis=0) - p[i] for i, n in enumerate(nbrs)])
            p = p + (f * w)[:, None] * d
    disp = np.linalg.norm(p - p0, axis=1)
    if report:
        print('taubin max mm', round(float(disp.max()) * 1000, 2), 'mean mm (masked)', round(float(disp[w > 0.5].mean()) * 1000, 2))
    for v, q in zip(bm.verts, p):
        v.co = Vector(q)
    bm.to_mesh(me); me.update(); bm.free()
    return float(disp.max())
