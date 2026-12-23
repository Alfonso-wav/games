# Tento v2 - T-021.A7 - paso 2: UVs sin solapes por objeto + comprobacion (solape y densidad).
# Cada objeto tiene su propio mapa 'UVMap' en 0-1 (las piezas son rigidas o van a su hueso: no comparten atlas).
import bpy, bmesh, math
import numpy as np

ANGLE = {'tento_body': 66, 'tento_helmet': 80, 'tento_quiver': 80, 'tento_stick': 80, 'tento_fingers.R': 30}


def unwrap_all(margin=0.004, only=None):
    for o in bpy.data.objects:
        if o.type != 'MESH' or (only and o.name not in only):
            continue
        me = o.data
        while me.uv_layers:
            me.uv_layers.remove(me.uv_layers[0])
        me.uv_layers.new(name='UVMap')
        bpy.ops.object.select_all(action='DESELECT')
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(ANGLE.get(o.name, 66)), island_margin=margin,
                                 area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
        bpy.ops.uv.select_all(action='SELECT')
        bpy.ops.uv.pack_islands(margin=margin, rotate=True)
        bpy.ops.object.mode_set(mode='OBJECT')
        o.select_set(False)


def check_uv(o, N=2048):
    """(solape en px, fraccion de UV usada, densidad min/mediana/max relativa de texel)."""
    me = o.data
    uv = me.uv_layers.active.data
    cov = np.zeros((N, N), dtype=np.uint8)
    dens = []
    me.calc_loop_triangles()
    for t in me.loop_triangles:
        p = np.array([uv[l].uv[:] for l in t.loops], dtype=np.float64)
        a3 = np.array([me.vertices[v].co[:] for v in t.vertices])
        area3 = 0.5 * np.linalg.norm(np.cross(a3[1] - a3[0], a3[2] - a3[0]))
        e1, e2 = p[1] - p[0], p[2] - p[0]
        area2 = 0.5 * abs(e1[0] * e2[1] - e1[1] * e2[0])
        if area3 > 1e-9:
            dens.append(area2 / area3)
        c = p.mean(axis=0)
        q = c + (p - c) * 0.92          # triangulo encogido: los bordes compartidos no cuentan
        mn = np.floor(q.min(axis=0) * N).astype(int); mx = np.ceil(q.max(axis=0) * N).astype(int)
        mn = np.clip(mn, 0, N - 1); mx = np.clip(mx, 0, N - 1)
        xs, ys = np.meshgrid(np.arange(mn[0], mx[0] + 1), np.arange(mn[1], mx[1] + 1))
        px = (xs + 0.5) / N; py = (ys + 0.5) / N
        (x0, y0), (x1, y1), (x2, y2) = q
        den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(den) < 1e-14:
            continue
        w0 = ((y1 - y2) * (px - x2) + (x2 - x1) * (py - y2)) / den
        w1 = ((y2 - y0) * (px - x2) + (x0 - x2) * (py - y2)) / den
        w2 = 1 - w0 - w1
        m = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
        cov[ys[m], xs[m]] += 1
    over = int((cov >= 2).sum())
    used = float((cov >= 1).mean())
    d = np.array(dens)
    med = np.median(d)
    mn, mx = float(np.percentile(d, 2) / med), float(np.percentile(d, 98) / med)
    outside = any((l.uv[0] < -1e-6 or l.uv[0] > 1 + 1e-6 or l.uv[1] < -1e-6 or l.uv[1] > 1 + 1e-6) for l in uv)
    return over, round(used, 3), round(mn, 2), round(mx, 2), outside


def check_all():
    out = {}
    for o in bpy.data.objects:
        if o.type == 'MESH':
            out[o.name] = check_uv(o)
    return out
