# Tento v3 concept — helpers (A8). Facing -Y, up +Z, left of character = +X.
import bpy, bmesh, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

def basis(ydir, znorm):
    y = Vector(ydir).normalized()
    z = Vector(znorm)
    z = (z - y * z.dot(y)).normalized()
    x = y.cross(z).normalized()
    return Matrix(((x.x, y.x, z.x), (x.y, y.y, z.y), (x.z, y.z, z.z)))

def add_ell(bm, center, radii, ydir=(0, 1, 0), znorm=(0, 0, 1), seg=48, rings=32):
    res = bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
    new = res['verts']
    M = basis(ydir, znorm)
    for v in new:
        p = Vector((v.co.x * radii[0], v.co.y * radii[1], v.co.z * radii[2]))
        v.co = M @ p + Vector(center)

def catmull(pts, per):
    P = [Vector(p) for p in pts]
    if len(P) == 2:
        return [P[0].lerp(P[1], i / per) for i in range(per + 1)]
    ext = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for k in range(per):
            t = k / per
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-1])
    return out

def interp_r(rads, n_pts, per, total):
    # radius at each sample
    res = []
    segs = len(rads) - 1
    for i in range(total):
        u = i / (total - 1) * segs
        a = min(int(u), segs - 1)
        t = u - a
        t = t * t * (3 - 2 * t)
        res.append(rads[a] * (1 - t) + rads[a + 1] * t)
    return res

def add_tube(bm, pts, rads, sx=1.0, sz=1.0, n=24, per=10, capk=1.0, cap_rings=5, up=(0, 0, 1)):
    path = catmull(pts, per)
    R = interp_r(rads, len(pts), per, len(path))
    # frames
    frames = []
    T0 = (path[1] - path[0]).normalized()
    N = Vector(up).cross(T0)
    if N.length < 1e-4: N = Vector((1, 0, 0)).cross(T0)
    N.normalize()
    prevT = T0
    for i, p in enumerate(path):
        if i < len(path) - 1: T = (path[i + 1] - p).normalized()
        else: T = (p - path[i - 1]).normalized()
        # parallel transport
        axis = prevT.cross(T)
        if axis.length > 1e-6:
            ang = math.asin(min(1, axis.length))
            N = Matrix.Rotation(ang, 3, axis.normalized()) @ N
        B = T.cross(N).normalized()
        frames.append((p, T, N.copy(), B))
        prevT = T
    rings = []
    def ring(c, N, B, r):
        vs = []
        for k in range(n):
            a = 2 * math.pi * k / n
            vs.append(bm.verts.new(c + (N * math.cos(a) * sx + B * math.sin(a) * sz) * r))
        return vs
    # start cap
    p, T, N0, B0 = frames[0]
    r0 = R[0]
    cap0 = []
    for k in range(cap_rings, 0, -1):
        ph = (math.pi / 2) * k / (cap_rings + 1)
        cap0.append(ring(p - T * r0 * capk * math.sin(ph), N0, B0, r0 * math.cos(ph)))
    apex0 = bm.verts.new(p - T * r0 * capk)
    body = [ring(f[0], f[2], f[3], R[i]) for i, f in enumerate(frames)]
    p, T, N1, B1 = frames[-1]
    r1 = R[-1]
    cap1 = []
    for k in range(1, cap_rings + 1):
        ph = (math.pi / 2) * k / (cap_rings + 1)
        cap1.append(ring(p + T * r1 * capk * math.sin(ph), N1, B1, r1 * math.cos(ph)))
    apex1 = bm.verts.new(p + T * r1 * capk)
    allr = cap0 + body + cap1
    for a, b in zip(allr[:-1], allr[1:]):
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    for k in range(n):
        bm.faces.new((apex0, allr[0][(k + 1) % n], allr[0][k]))
        bm.faces.new((apex1, allr[-1][k], allr[-1][(k + 1) % n]))

def mk_obj(name, bm, mat=None, collection=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    ob = bpy.data.objects.new(name, me)
    (collection or bpy.context.scene.collection).objects.link(ob)
    if mat: ob.data.materials.append(mat)
    return ob

def bvh_of(ob, deps=None):
    deps = deps or bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(deps)
    me = ev.to_mesh()
    bm = bmesh.new(); bm.from_mesh(me)
    bm.transform(ev.matrix_world)
    t = BVHTree.FromBMesh(bm)
    ev.to_mesh_clear()
    bm.free()
    return t

def hit_out(tree, origin, direction, maxd=2.0):
    """ray from origin (inside body) outwards; returns (loc, normal) of the farthest-first hit"""
    d = Vector(direction).normalized()
    loc, nor, idx, dist = tree.ray_cast(Vector(origin) + d * maxd, -d, maxd)  # from outside inward -> outer surface
    return loc, nor
