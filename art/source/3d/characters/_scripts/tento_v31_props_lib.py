# tento_v31_props_lib.py - helpers shared by the T-037.A11 prop scripts (Tento v3.1 game accessories). Blender 5.3, headless.
# exec() it from the other scripts: exec(open(LIB, encoding='utf-8').read())
import bpy, bmesh, math, json, os
import numpy as np
from mathutils import Vector, Matrix

D = './art/source/3d/characters'
SCR = 'C:/Users/usuario/AppData/Local/Temp/claude/02bff579acb121c5/6b3b15cd-3a30-4d9d-a91f-d14a7fb91145/scratchpad'
TEX = './art/source/2d/textures'
PREV = './art/source/3d/_previews'

# material zones (face attribute 'mid')
MAT = dict(iron=0, rust=1, leather=2, rag=3, flag=4, tin=5, claw=6, cable=7, twine=8, copper=9, card=10, lead=11, tape=12, lamp=13, eye=14, lid=15, claw_foot=16)


def V(x):
    return Vector(x)


def tris_of(bm):
    return sum(len(f.verts) - 2 for f in bm.faces)


def bm_from_ob(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.transform(ob.matrix_world); return bm


def verts_np(ob):
    P = np.empty(len(ob.data.vertices) * 3, np.float32); ob.data.vertices.foreach_get('co', P)
    P = P.reshape(-1, 3).astype(np.float64); M = np.array(ob.matrix_world)
    return P @ M[:3, :3].T + M[:3, 3]


def loose_parts(ob):
    """list of (vertex index list) per connected component"""
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table()
    seen, out = set(), []
    for v in bm.verts:
        if v.index in seen: continue
        st, comp = [v], []; seen.add(v.index)
        while st:
            a = st.pop(); comp.append(a.index)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b.index not in seen: seen.add(b.index); st.append(b)
        out.append(comp)
    bm.free(); return out


def part_bm(ob, idx):
    """bmesh with only the faces whose vertices are all in idx (world space)"""
    s = set(idx); bm = bmesh.new(); bm.from_mesh(ob.data); bm.transform(ob.matrix_world); bm.verts.ensure_lookup_table()
    rm = [v for v in bm.verts if v.index not in s]
    bmesh.ops.delete(bm, geom=rm, context='VERTS'); return bm


def eval_mod(bm, kind, **kw):
    """run a modifier on a temporary object and return a new bmesh"""
    me = bpy.data.meshes.new('_t'); bm.to_mesh(me); ob = bpy.data.objects.new('_t', me); bpy.context.scene.collection.objects.link(ob)
    md = ob.modifiers.new('m', kind)
    for k, v in kw.items(): setattr(md, k, v)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); e = ob.evaluated_get(dg); me2 = bpy.data.meshes.new_from_object(e)
    out = bmesh.new(); out.from_mesh(me2)
    bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); bpy.data.meshes.remove(me2); return out


def decim(bm, target):
    t = tris_of(bm)
    if t <= target: return bm
    out = eval_mod(bm, 'DECIMATE', decimate_type='COLLAPSE', ratio=max(0.02, target / t), use_collapse_triangulate=True)
    bm.free(); return out


def pca(P):
    c = P.mean(0); u, s, vt = np.linalg.svd(P - c, full_matrices=False); return c, vt


def axis_fit(P, up_hint=None):
    """long-axis fit of a rod-like point cloud: returns centre, unit axis, tmin, tmax, radius"""
    c, vt = pca(P); d = vt[0]
    if up_hint is not None and d @ np.array(up_hint) < 0: d = -d
    t = (P - c) @ d; rad = np.linalg.norm((P - c) - np.outer(t, d), axis=1)
    return c, d, t.min(), t.max(), float(np.median(rad))


def ellipsoid_fit(P):
    """centre, (3x3 axes as rows), semi-axes of an ellipsoid-like point cloud"""
    c, vt = pca(P); q = (P - c) @ vt.T; ext = (q.max(0) - q.min(0)) / 2.0; mid = (q.max(0) + q.min(0)) / 2.0
    c = c + mid @ vt; return c, vt, ext


def new_bm_layers():
    bm = bmesh.new(); bm.faces.layers.int.new('mid'); bm.verts.layers.int.new('gid'); bm.verts.layers.float.new('aux'); return bm


def tag(bm, verts, faces, mid, gid=-1, aux=None):
    lm = bm.faces.layers.int['mid']; lg = bm.verts.layers.int['gid']; la = bm.verts.layers.float['aux']
    for f in faces: f[lm] = mid
    for i, v in enumerate(verts):
        v[lg] = gid
        if aux is not None: v[la] = aux[i] if hasattr(aux, '__len__') else aux


def append_bm(dst, src, mid, gid=-1):
    """copy src (plain bmesh) into dst (layered); returns (verts, faces)"""
    mp = {}
    for v in src.verts: mp[v] = dst.verts.new(v.co)
    fs = []
    for f in src.faces:
        try: fs.append(dst.faces.new([mp[v] for v in f.verts]))
        except ValueError: pass
    vs = list(mp.values()); tag(dst, vs, fs, mid, gid); return vs, fs


def ring_tube(dst, rings, sides, mid, gid=-1, tip=None, base_cap=True, aux=None, smooth=True, rot=0.0):
    """rings: list of (centre, a_vec, b_vec): ellipse axes with their half-lengths. tip: optional point closing the end. aux: per-ring scalar"""
    R = []; allv = []; allf = []
    for ri, (c, a, b) in enumerate(rings):
        ring = []
        for k in range(sides):
            ang = 2 * math.pi * (k + rot) / sides
            ring.append(dst.verts.new(V(c) + V(a) * math.cos(ang) + V(b) * math.sin(ang)))
        R.append(ring); allv += ring
    for i in range(len(R) - 1):
        for k in range(sides):
            k2 = (k + 1) % sides
            allf.append(dst.faces.new((R[i][k], R[i][k2], R[i + 1][k2], R[i + 1][k])))
    if base_cap:
        cv = dst.verts.new(V(rings[0][0]) - (V(rings[1][0]) - V(rings[0][0])).normalized() * 0.0005); allv.append(cv)
        for k in range(sides): allf.append(dst.faces.new((R[0][(k + 1) % sides], R[0][k], cv)))
    if tip is not None:
        tv = dst.verts.new(V(tip)); allv.append(tv)
        for k in range(sides): allf.append(dst.faces.new((R[-1][k], R[-1][(k + 1) % sides], tv)))
    elif base_cap == 'both' or base_cap == 'end':
        pass
    tag(dst, allv, allf, mid, gid)
    la = dst.verts.layers.float['aux']
    if aux is not None:
        for ri, ring in enumerate(R):
            for v in ring: v[la] = aux[ri]
        if tip is not None: allv[-1][la] = aux[-1]
    return allv, allf, R


def pt_tube(dst, pts, radii, sides, mid, gid=-1, caps=(True, True), ref=None, flat=1.0, aux=None):
    """round tube through points (parallel transport frames); caps as fan to a centre vertex"""
    n = len(pts); P = [V(p) for p in pts]; T = []
    for i in range(n):
        t = P[min(i + 1, n - 1)] - P[max(i - 1, 0)]; T.append(t.normalized() if t.length > 1e-9 else T[-1] if T else Vector((0, 0, 1)))
    r0 = V(ref) if ref is not None else (Vector((0, 0, 1)) if abs(T[0].z) < 0.9 else Vector((1, 0, 0)))
    Nn = [(r0 - T[0] * r0.dot(T[0])).normalized()]
    for i in range(1, n):
        p = Nn[-1]; q = p - T[i] * p.dot(T[i])
        Nn.append(q.normalized() if q.length > 1e-6 else p)
    rings = [(P[i], Nn[i] * radii[i], T[i].cross(Nn[i]) * radii[i] * flat) for i in range(n)]
    allv, allf, R = ring_tube(dst, rings, sides, mid, gid, tip=None, base_cap=False, aux=aux)
    la = dst.verts.layers.float['aux']
    ex_v, ex_f = [], []
    for end, cap in ((0, caps[0]), (-1, caps[1])):
        if not cap: continue
        ring = R[end]; c = rings[end][0]; cv = dst.verts.new(c); ex_v.append(cv)
        if aux is not None: cv[la] = aux[end]
        for k in range(sides):
            k2 = (k + 1) % sides
            ex_f.append(dst.faces.new((ring[k2], ring[k], cv) if end == 0 else (ring[k], ring[k2], cv)))
    tag(dst, ex_v, ex_f, mid, gid)
    if aux is not None:
        for v in ex_v: pass
    return allv + ex_v, allf + ex_f


def decode_rings(P):
    """curve-tube vertex cloud -> list of (centroid, mean radius) per ring (jump detection on consecutive-vertex distance)"""
    d = np.linalg.norm(P[1:] - P[:-1], axis=1); med = np.median(d)
    cut = np.nonzero(d > 2.5 * med)[0] + 1
    groups = np.split(np.arange(len(P)), cut)
    out = []
    for g in groups:
        if len(g) < 5: continue
        c = P[g].mean(0); r = float(np.linalg.norm(P[g] - c, axis=1).mean()); out.append((c, r, len(g)))
    return out


def recalc(bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)


def make_obj(name, bm, mats=None, smooth=True, collection=None):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); (collection or bpy.context.scene.collection).objects.link(ob)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    return ob


def tri_count(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)
