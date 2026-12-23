# T-630.6c16 paso 2: guantes de cuero cerrados sobre la barrena (campo de distancias -> malla -> diezmado), vira, puntadas y remiendos. Todo en mm y ejes locales de la barrena.
# blender -b --python s16_gloves.py -- <entrada> <salida>      env: VOX (0.14), TRI (1250)
import bpy, sys, os, math, numpy as np, openvdb
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0]); bpy.context.scene.frame_set(1)
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c12")
from p12lib import *
from mathutils.bvhtree import BVHTree
VOX = float(os.environ.get('VOX', '.14')); TRI = int(os.environ.get('TRI', '1180'))
root = bpy.data.objects['carburo_hand_drill']; RW = root.matrix_world.copy(); RI = RW.inverted()
def lin(h): c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c] + [1]
def material(n, h, rough):
    m = bpy.data.materials.get(n) or bpy.data.materials.new(n); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = lin(h); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = 0; return m
MATS = [material('c16_guante_cuero', os.environ.get('HEXG', '#2A241D'), .72), material('c16_guante_remiendo', os.environ.get('HEXP', '#5C5043'), .85), material('c16_guante_hilo', '#8A7F6C', .9)]
# ---------- barrena y puños en ejes locales ----------
dg = bpy.context.evaluated_depsgraph_get()
def loc_mesh(o):
    oe = o.evaluated_get(dg); me = oe.to_mesh(); M = RI @ oe.matrix_world; V = [(M @ v.co) * 1000 for v in me.vertices]; me.calc_loop_triangles(); T = [tuple(t.vertices) for t in me.loop_triangles]; oe.to_mesh_clear(); return V, T
DV, DT = [], []
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith('carburo_') and not o.hide_render: V, T = loc_mesh(o); k = len(DV); DV += V; DT += [tuple(i + k for i in t) for t in T]
DB = BVHTree.FromPolygons(DV, DT); OV, OT = [], []     # el guante tampoco entra en correas, coraza ni geofono
for n in ('c14_straps', 'v4_coraza', 'v4_diagonal', 'v4_geofono', 'v4_geofono_membrana', 'v4_parche'):
    if n in bpy.data.objects: V, T = loc_mesh(bpy.data.objects[n]); k = len(OV); OV += V; OT += [tuple(i + k for i in t) for t in T]
OB = BVHTree.FromPolygons(OV, OT)
def cuff(s):
    J = RI @ (rig.matrix_world @ rig.pose.bones['hand_' + s].head) * 1000; L = RI @ (rig.matrix_world @ rig.pose.bones['lowerarm_' + s].head) * 1000; ax = (J - L).normalized(); P = []
    for n in ('v4_mangas',):
        o = bpy.data.objects[n]; g = o.vertex_groups['lowerarm_' + s].index; V, _ = loc_mesh(o)
        P += [V[v.index] for v in o.data.vertices if any(q.group == g and q.weight > .8 for q in v.groups)]
    t = [(p - J).dot(ax) for p in P]; tm = max(t); Q = [p for p, x in zip(P, t) if x > tm - 2.2]; c = sum(Q, Vector()) / len(Q); c = c + ax * (tm - (c - J).dot(ax))
    r = sorted(((p - c) - ax * (p - c).dot(ax)).length for p in Q); print('[G] puño', s, 'boca', [round(x, 2) for x in c], 'eje', [round(x, 2) for x in ax], 'r min/max %.2f %.2f' % (r[0], r[-1])); return c, ax, r[0], r[-1]
# ---------- campo ----------
def spline(P, n=22):
    P = [np.array(p, float) for p in P]; Q = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; out = []; m = len(P) - 1
    for i in range(n + 1):
        u = i / n * m; k = min(int(u), m - 1); f = u - k; p0, p1, p2, p3 = Q[k:k + 4]
        out.append(.5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3))
    return np.array(out)
def smin(x, y, k): h = np.clip(.5 + .5 * (y - x) / k, 0, 1); return y * (1 - h) + x * h - k * h * (1 - h)
class Field:
    def __init__(s, lo, hi):
        s.lo = np.array(lo, float); s.n = np.ceil((np.array(hi) - s.lo) / VOX).astype(int); g = [np.arange(k, dtype=np.float32) * VOX + s.lo[i] for i, k in enumerate(s.n)]
        s.X = np.stack(np.meshgrid(*g, indexing='ij'), -1).reshape(-1, 3).astype(np.float32)
    def tube(s, C, r0, r1, creases=(), dep=.27, wid=.32):
        """tubo sobre la polilinea C con radio r0->r1 y pliegues (fraccion de longitud)"""
        C = np.array(C, np.float32); seg = np.linalg.norm(np.diff(C, axis=0), axis=1); L = np.concatenate([[0], np.cumsum(seg)]); best = np.full(len(s.X), 9., np.float32); at = np.zeros(len(s.X), np.float32)
        lo = C.min(0) - 3.4; hi = C.max(0) + 3.4; idx = np.where(np.all((s.X > lo) & (s.X < hi), 1))[0]; X = s.X[idx]; b = best[idx]; t_ = at[idx]
        for i in range(len(seg)):
            d = C[i + 1] - C[i]; t = np.clip(((X - C[i]) @ d) / (d @ d), 0, 1); q = np.linalg.norm(X - C[i] - t[:, None] * d, axis=1); m = q < b; b[m] = q[m]; t_[m] = L[i] + t[m] * seg[i]
        u = t_ / L[-1]; r = r0 + (r1 - r0) * u
        for c in creases: w = (t_ - c * L[-1]); r = r * (1 - dep * np.exp(-(w / wid) ** 2) + .05 * np.exp(-((np.abs(w) - 2.4 * wid) / (1.3 * wid)) ** 2))
        best[idx] = b - r; return best
    def cap(s, p, q, r0, r1): return s.tube(np.array([p, q], float), r0, r1)
def carve(F, f, cyl):
    X = F.X; (cx, cz, r, y0, y1) = cyl; d = np.maximum(np.hypot(X[:, 0] - cx, X[:, 2] - cz) - r, np.maximum(y0 - X[:, 1], X[:, 1] - y1)); f = np.maximum(f, .11 - d)
    idx = np.where(f < .45)[0]; n = 0
    for i in idx:
        p, nn, _, dd = DB.find_nearest(Vector(X[i]), 1.6)
        if p is None: continue
        sd = dd if (Vector(X[i]) - p).dot(nn) >= 0 else -dd
        if .05 - sd > f[i]: f[i] = .05 - sd; n += 1
    for i in np.where(f < .45)[0]:
        p, nn, _, dd = OB.find_nearest(Vector(X[i]), 2.5)
        if p is None: continue
        sd = dd if (Vector(X[i]) - p).dot(nn) >= 0 else -dd
        x = max(.06 - sd, .1 - dd)
        if x > f[i]: f[i] = x; n += 1
    print('[G] voxeles tallados por la barrena', n, 'de', len(idx)); return f
def mesh_of(F, f):
    g = openvdb.FloatGrid(1.0); g.copyFromArray(np.clip(f, -1, 1).reshape(F.n).astype(np.float32)); P, T, Q = g.convertToPolygons(0.0, 0.0); P = np.array(P) * VOX + F.lo
    bm = bmesh.new(); V = [bm.verts.new(p) for p in P]
    for q in list(T) + list(Q):
        try: bm.faces.new([V[i] for i in q])
        except ValueError: pass
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); seen = set(); comps = []
    for v in bm.verts:
        if v in seen: continue
        st = [v]; c = []; seen.add(v)
        while st:
            w = st.pop(); c.append(w)
            for e in w.link_edges:
                o = e.other_vert(w)
                if o not in seen: seen.add(o); st.append(o)
        comps.append(c)
    comps.sort(key=len); print('[G] islas', [len(c) for c in comps][-4:]); bmesh.ops.delete(bm, geom=[v for c in comps[:-1] for v in c], context='VERTS')
    bmesh.ops.smooth_vert(bm, verts=bm.verts[:], factor=.35, use_axis_x=True, use_axis_y=True, use_axis_z=True); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return bm
def P(cx, cz, th, rho, y): return (cx + rho * math.cos(math.radians(th)), y, cz + rho * math.sin(math.radians(th)))
def glove(s):
    c, ax, rmin, rmax = cuff(s); c = np.array(c); ax = np.array(ax); fingers = {}; stumps = []
    if s == 'l':
        A = lambda th, rho, y: P(8.6, -2.55, th, rho, y); cyl = (8.6, -2.55, 1.25, -19.02, -9.98); F = Field((3.6, -23, -8.5), (20, -4, 5.5)); W = np.array((13.0, -11.6, -.9))
        ys = [-13.35, -15.7, -17.95, -20.05]; K = [A(46, 2.75, y) for y in ys]; WB = [(12.6 - .1 * i, -11.7 - .75 * i, -.7 - .15 * i) for i in range(4)]
        for i, n in enumerate(('index', 'middle')): fingers[n] = (spline([K[i]] + [A(t, 2.34, ys[i] + .1) for t in (75, 108, 142, 172, 198)]), 1.14, 1.06, (.33, .64))
        for i, d, L in ((2, (-.22, -.38, .9), 2.0), (3, (.0, -.62, .78), 1.75)): d = np.array(d) / np.linalg.norm(d); stumps.append((spline([np.array(K[i]) + d * L * u for u in (0, .33, .66, 1)]), 1.16, 1.1, (.42,)))  # muñones rectos, a la vista
        fingers['thumb'] = (spline([(12.2, -10.9, -2.0), (11.5, -10.7, -4.0), (10.2, -11.5, -5.1), (8.9, -13.0, -5.12), (8.5, -13.7, -5.08)]), 1.4, 1.16, (.42, .74))
        heel = [(A(-12, 2.6, -18.9), A(-12, 2.7, -12.4), 1.25, 1.45), (W, A(-8, 2.9, -13.5), 1.7, 1.4)]; out = lambda p, y: np.array((p[0] - 8.6, .9, p[2] + 2.55))
    else:
        A = lambda th, rho, y: P(0, 0, th, rho, y); cyl = (0, 0, 3.3, -3.6, 5.2); F = Field((-16, -9.5, -9.5), (7, 11, 12)); W = np.array((-4.95, 1.2, 4.6))
        ys = [-2.25, 0.05, 2.15, 4.08]; K = [A(176, 4.7, y) for y in ys]; WB = [(-4.3 - .1 * i, .3 + .75 * i, 3.1) for i in range(4)]
        for i, n in ((1, 'middle'), (2, 'ring'), (3, 'pinky')): fingers[n] = (spline([K[i]] + [A(t, 4.38, ys[i]) for t in (202, 232, 262, 292, 318, 336 - 8 * (i == 3))], 28), 1.12, 1.02 - .03 * (i == 3), (.34, .66))
        fingers['index'] = (spline([K[0], (-4.95, -3.2, -2.2), (-4.4, -4.5, -4.8), (-2.8, -5.5, -6.75), (-.9, -5.85, -7.2), (.7, -5.85, -7.2)], 28), 1.14, 1.0, (.36, .66))
        fingers['thumb'] = (spline([(-3.0, -.9, 4.2), (-.8, -2.0, 4.75), (1.7, -2.5, 4.25), (3.35, -2.5, 3.0), (4.15, -2.3, 1.7)]), 1.45, 1.15, (.45, .76))
        heel = [(A(132, 4.65, -.8), A(140, 4.65, 1.6), 1.25, 1.25), (W, A(150, 4.7, 1.8), 1.9, 1.5)]; out = lambda p, y: np.array((p[0], -.9, p[2]))
    palm = None
    for i in range(4):
        q = F.cap(WB[i], K[i], 1.5, 1.32); palm = q if palm is None else smin(palm, q, .7)
    for p, q, r0, r1 in heel: palm = smin(palm, F.cap(p, q, r0, r1), .9)
    # caña: de la muñeca a dentro de la manga
    rg = min(rmin * .97, 3.3); inn = c - ax * 3.2; mid = c + ax * .9; G = spline([W, W * .45 + mid * .55, mid, c - ax * 1.2, inn], 20); palm = smin(palm, F.tube(G, 1.95, rg, (.30, .52), .10, .3), 1.0)
    f = None
    for n, (C, r0, r1, cr) in fingers.items():
        q = smin(F.tube(C, r0, r1, cr), palm, .55); f = q if f is None else np.minimum(f, q)
    for C, r0, r1, cr in stumps:
        t = C[-1] - C[-2]; t /= np.linalg.norm(t); q = F.tube(C, r0, r1, cr); q = -smin(-q, -((F.X - C[-1]) @ t.astype(np.float32) - .12), .35); f = np.minimum(f, smin(q, palm, .5))
    X = F.X; f = f + .035 * np.sin(X[:, 0] * 2.1 + 1.3 * np.sin(X[:, 1] * 1.7)) * np.sin(X[:, 1] * 2.6 + X[:, 2] * 1.9) + .02 * np.sin(X[:, 2] * 5.1 + X[:, 0] * 3.7) * np.sin(X[:, 1] * 4.3)
    f = carve(F, f, cyl); hi = mesh_of(F, f)
    # se abre el fondo de la caña (queda dentro de la manga)
    hi.verts.ensure_lookup_table(); hb = BVHTree.FromBMesh(hi); hme = bpy.data.meshes.new('hi'); hi.to_mesh(hme)
    tmp = bpy.data.objects.new('hi', hme); bpy.context.scene.collection.objects.link(tmp); md = tmp.modifiers.new('d', 'DECIMATE'); md.ratio = TRI / len(hme.polygons)
    dg2 = bpy.context.evaluated_depsgraph_get(); lo = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg2)); bpy.data.objects.remove(tmp, do_unlink=True); print('[G]', s, 'alta', len(hme.polygons), 'baja', len(lo.polygons))
    hv = [v.normal.copy() for v in hme.vertices]; hf = [tuple(p.vertices) for p in hme.polygons]
    from mathutils.interpolate import poly_3d_calc
    def near(p, d=5.):
        q, n, i, dd = hb.find_nearest(Vector(p), d); w = poly_3d_calc([hme.vertices[j].co for j in hf[i]], q); m = Vector()
        for j, x in zip(hf[i], w): m += hv[j] * x
        return q, m.normalized()
    bm = bmesh.new(); bm.from_mesh(lo); bpy.data.meshes.remove(lo); kill = [x for x in bm.faces if (np.array(x.calc_center_median()) - inn) @ ax < -.5]; bmesh.ops.delete(bm, geom=kill, context='FACES'); nrm = {}
    for v in bm.verts: nrm[v] = near(v.co)[1]
    core = list(bm.faces)
    def poly(vs, ns, mat):
        V = []
        for p, n in zip(vs, ns): v = bm.verts.new(p); nrm[v] = Vector(n).normalized(); V.append(v)
        return V
    def quad(V, m):
        x = bm.faces.new(V); x.material_index = m
        if x.calc_area() > 0:
            x.normal_update()
            if x.normal.dot(nrm[V[0]] + nrm[V[2]]) < 0: x.normal_flip()
    ray = lambda o, d: hb.ray_cast(Vector(o), Vector(d).normalized(), 4)
    def welt(C, dirs, i0, i1, w=.21, h=.2, st=True, step=2):
        """vira: cordon triangular sobre la superficie + puntadas cruzadas"""
        ring = []; idx = list(range(i0, i1, step))
        for j in idx:
            d = np.array(dirs(C[j], j)); t = C[min(j + 1, len(C) - 1)] - C[j - 1 if j else 0]; t = t / np.linalg.norm(t); d = d - t * (d @ t); d /= np.linalg.norm(d); q = ray(C[j], d)
            if q[0] is None: continue
            q = np.array(q[0]); b = np.cross(t, d); ring.append((q, t, d, b))
        vs = []
        for k, (q, t, d, b) in enumerate(ring):
            e = .45 if k in (0, len(ring) - 1) else 1; vs.append(poly([q - b * w - d * .06, q + d * h * e, q + b * w - d * .06], [d - b, d, d + b], 1))
        for k in range(len(vs) - 1):
            for m in (0, 1): quad([vs[k][m], vs[k + 1][m], vs[k + 1][m + 1], vs[k][m + 1]], 1)
        if st:
            for k in range(1, len(ring) - 1): q, t, d, b = ring[k]; stitch(q + d * (h * .72), b + .35 * t, d, .74, over=.13)
        return ring
    def stitch(q, u, d, L, over=0., w=.085):
        u = np.array(u) / np.linalg.norm(u); d = np.array(d); v = np.cross(u, d); pts = [(-.5, -.13 - over), (-.2, .05), (.2, .05), (.5, -.13 - over)]; vs = []
        for x, z in pts: c0 = np.array(q) + u * L * x + d * z; vs.append(poly([c0 - v * w, c0 + d * .05, c0 + v * w], [d - v, d, d + v], 2))
        for k in range(3):
            for m in (0, 1): quad([vs[k][m], vs[k + 1][m], vs[k + 1][m + 1], vs[k][m + 1]], 2)
    for n, (C, r0, r1, cr) in fingers.items():
        if n == 'thumb': cen = (np.array((8.6, 0, -2.55)) if s == 'l' else np.zeros(3)); fn = lambda p, j: (np.array((p[0] - cen[0], 0, p[2] - cen[2])) + np.array((0, 1.2 if s == 'l' else -1.8, 0)))
        elif n == 'index' and s == 'r': fn = lambda p, j: np.array((-1.0, -.9, -.25)) if j < 14 else np.array((-.2, -1., -.5))
        else: fn = lambda p, j: out(p, 0) / 2.3 if s == 'l' else np.array((p[0] / 4.4, -.0, p[2] / 4.4))
        welt(C, fn, 3, len(C) - 1)
    # muñones: tapa fruncida, puntada en cruz
    for C, *_ in stumps:
        t = C[-1] - C[-2]; t /= np.linalg.norm(t); q0 = ray(C[-1] - t * .3, t); y = np.array((0, 1., 0)); b = np.cross(t, y)
        q = np.array(q0[0]) if q0[0] is not None else C[-1] + t * .12; stitch(q + t * .05, y, t, 1.75, w=.12)
        for k in (-.55, -.18, .18, .55): stitch(q + t * .1 + y * k, b + .3 * y * (1 if k > 0 else -1), t, .95)
        welt(C, lambda p, j: np.array(out(p, 0)) / 2.3, 3, len(C) - 5, st=True)
    def patch(o, d, su, sv, rot=.0, m=1):
        """remiendo: rejilla 4x4 pegada a la superficie, con puntadas en el borde"""
        d = np.array(d, float); d /= np.linalg.norm(d); u = np.cross(d, (.13, 1., .2)); u /= np.linalg.norm(u); v = np.cross(d, u); u, v = u * math.cos(rot) + v * math.sin(rot), v * math.cos(rot) - u * math.sin(rot); G = {}
        for i in range(5):
            for j in range(5):
                x, z = (i / 4 - .5) * su, (j / 4 - .5) * sv
                if (i in (0, 4)) and (j in (0, 4)): x *= .86; z *= .86
                q = hb.ray_cast(Vector(np.array(o) + d * 6 + u * x + v * z), Vector(-d), 12)
                if q[0] is None: return print('[G] remiendo sin apoyo', s)
                k, nn = near(q[0]); e = i in (0, 4) or j in (0, 4); G[i, j] = (np.array(k) + np.array(nn) * (.02 if e else .17), nn, np.array(k))
        VV = {k: poly([g[0]], [g[1]], m)[0] for k, g in G.items()}
        for i in range(4):
            for j in range(4): quad([VV[i, j], VV[i + 1, j], VV[i + 1, j + 1], VV[i, j + 1]], m)
        for i, j, w in [(1, 0, -v), (2, 0, -v), (3, 0, -v), (1, 4, v), (2, 4, v), (3, 4, v), (0, 1, -u), (0, 2, -u), (0, 3, -u), (4, 1, u), (4, 2, u), (4, 3, u)]:
            g = G[i, j]; stitch(g[2] + np.array(g[1]) * .12, w, g[1], .7)
    mk = (np.array(WB[1]) + np.array(K[1])) / 2
    if s == 'l': patch(mk + np.array((0, -.6, 0)), (.75, -.15, .85), 2.5, 2.9, .25); patch(np.array(A(-12, 2.6, -16.0)), (1, 0, -.35), 2.0, 2.6, -.2)
    else: patch(mk + np.array((0, .8, 0)), (-1, .1, .35), 2.6, 3.0, -.2)
    # ---- a mundo y al hueso de la mano ----
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.verts.index_update(); N = [None] * len(bm.verts)
    for v, n in nrm.items():
        if v.is_valid: N[v.index] = n
    n = 'c16_guante_' + s; old = bpy.data.objects.get(n)
    if old: bpy.data.objects.remove(old, do_unlink=True)
    pb = rig.pose.bones['hand_' + s]; Km = pb.matrix @ rig.data.bones['hand_' + s].matrix_local.inverted(); M = (rig.matrix_world @ Km).inverted() @ RW; M3 = M.to_3x3()
    for v in bm.verts: v.co = M @ (v.co * .001)
    me = bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(n, me); (bpy.data.objects['TinyHuman_body'].users_collection[0]).objects.link(o); o.matrix_world = rig.matrix_world.copy()
    for m in MATS: me.materials.append(m)
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.normals_split_custom_set_from_vertices([(M3 @ (x or Vector((0, 0, 1)))).normalized()[:] for x in N])
    g = o.vertex_groups.new(name='hand_' + s); g.add(list(range(len(me.vertices))), 1.0, 'REPLACE'); md = o.modifiers.new('Armature', 'ARMATURE'); md.object = rig; o['nota'] = 'Guante rigido al hueso de la mano (pose de uso). Version abierta y con pesos: en el rig.'
    print('[G]', n, 'tris', len(me.polygons), 'nucleo', len(core))
for s in os.environ.get('SIDES', 'lr'): glove(s)
bpy.ops.outliner.orphans_purge(do_recursive=True) if False else None
bpy.ops.wm.save_as_mainfile(filepath=a[1]); print('[G] objetos', len(bpy.data.objects))
