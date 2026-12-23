# T-630.3 fase A: prendas (jersey, pantalon, botas, peto, atados, boton) sobre el cuerpo en reposo.
# Entrada: tiny_human_v0.blend (solo lectura). Salida: humano_lab/work/oc_a.blend. Reentrante (parte siempre del v0).
import bpy, bmesh, math, os, sys
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

M = 0.001
SRC = "./art/source/3d/characters/tiny_human_v0.blend"
OUT = "C:/Users/usuario/humano_lab/work/oc_a.blend"
bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
body = bpy.data.objects['TinyHuman_body']; rig = bpy.data.objects['TinyHuman_body.rig']
for n in ('underwear_pants_PLACEHOLDER', 'underwear_top_PLACEHOLDER'):
    o = bpy.data.objects.get(n)
    if o:
        me_ = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me_)
rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
print("rig world", rig.matrix_world.to_translation(), rig.matrix_world.to_scale())

me = body.data
bones = set(rig.data.bones.keys())
gname = {g.index: g.name for g in body.vertex_groups}
best = []
for v in me.vertices:
    bw = [(g.weight, gname[g.group]) for g in v.groups if gname[g.group] in bones]
    best.append(max(bw)[1] if bw else '')
CO = np.array([v.co[:] for v in me.vertices]) / M     # mm
NRM = np.array([v.normal[:] for v in me.vertices])
ZMIN = CO[:, 2].min()
me.calc_loop_triangles()
bvb = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [t.vertices[:] for t in me.loop_triangles])
kd = KDTree(len(me.vertices))
for i, v in enumerate(me.vertices): kd.insert(v.co, i)
kd.balance()
print("ZMIN", ZMIN)

JERSEY = {'spine_01', 'spine_02', 'spine_03', 'clavicle_l', 'clavicle_r', 'upperarm_l', 'upperarm_r', 'lowerarm_l', 'lowerarm_r', 'pelvis'}
TROUS = {'pelvis', 'thigh_l', 'thigh_r', 'calf_l', 'calf_r'}
BOOT = {'foot_l', 'foot_r', 'ball_l', 'ball_r', 'calf_l', 'calf_r'}
Z_HEM, Z_WAIST, Z_BOOT = 49.0, 51.5, ZMIN + 7.4

def p_jersey(i): return (best[i] in JERSEY or best[i] in ('thigh_l', 'thigh_r')) and CO[i, 2] >= Z_HEM
def p_trous(i): return (best[i] in TROUS or best[i] in ('spine_01', 'foot_l', 'foot_r')) and Z_BOOT - 1.0 <= CO[i, 2] <= Z_WAIST
def p_boot(i): return best[i] in BOOT and CO[i, 2] <= max(Z_BOOT, ZMIN + 9.2 if best[i].startswith(('foot', 'ball')) else 0)

# pliegues: (cabeza mm, eje, radio mm, amplitud mm)
def bone_h(n): return Vector(rig.data.bones[n].head_local) / M
def bone_ax(n):
    b = rig.data.bones[n]; return (Vector(b.tail_local) - Vector(b.head_local)).normalized()
JOINTS = []
for s in ('l', 'r'):
    JOINTS += [(bone_h('lowerarm_' + s), bone_ax('lowerarm_' + s), 5.0, 0.30),
               (bone_h('calf_' + s), bone_ax('calf_' + s), 6.0, 0.30)]
WAIST = (Vector((0, 0, 50.0)), Vector((0, 0, 1)), 6.0, 0.35)

def fold(p, joints):
    d = 0.0
    for h, ax, r, a in joints:
        t = p - h; q = math.exp(-(t.length / r) ** 2)
        if q > 0.02:
            d += a * q * (0.5 + 0.5 * math.sin(t.dot(ax) / r * 8.0 + 0.7 * t.x))
    return d

def clear_fix(bm, nl, minclear):
    """empuja fuera los vertices que quedan dentro de la piel o a menos de minclear mm"""
    cnt = 0
    for v in bm.verts:
        loc, nor, idx, dist = bvb.find_nearest(v.co)
        if loc is None: continue
        d = v.co - loc
        inside = d.dot(nor) < 0
        if inside or dist < minclear * M:
            dirn = nor if inside or dist < 1e-9 else d.normalized()
            v.co = loc + dirn * minclear * M; cnt += 1
    return cnt

def make_rim(bm, nl, uvl, t_mm):
    edges = [e for e in bm.edges if e.is_boundary]
    orig_faces = set(bm.faces)
    ret = bmesh.ops.extrude_edge_only(bm, edges=edges)
    newv = [g for g in ret['geom'] if isinstance(g, bmesh.types.BMVert)]
    newf = [g for g in ret['geom'] if isinstance(g, bmesh.types.BMFace)]
    newset = set(newv)
    oldmap = {}
    for v in bm.verts:
        if v not in newset: oldmap[v.co.to_tuple()] = v
    for f in newf:
        for l in f.loops:
            vv = l.vert
            o = oldmap.get(vv.co.to_tuple(), vv) if vv in newset else vv
            gs = [ff for ff in o.link_faces if ff in orig_faces]
            if gs:
                lg = [ll for ll in gs[0].loops if ll.vert == o][0]
                l[uvl].uv = lg[uvl].uv.copy()
    for v in newv: v.co -= Vector(v[nl]) * t_mm * M
    return len(newf)

def orient(bm, nl):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    s = sum(f.normal.dot(Vector(sum((Vector(v[nl]) for v in f.verts), Vector())).normalized()) for f in bm.faces)
    if s < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])

def mk(name, bm):
    mesh = bpy.data.meshes.new(name); bm.to_mesh(mesh); bm.free()
    o = bpy.data.objects.new(name, mesh); sc.collection.objects.link(o)
    for g in body.vertex_groups: o.vertex_groups.new(name=g.name)
    o.parent = rig; o.matrix_parent_inverse = body.matrix_parent_inverse.copy()
    return o

def extract(name, pred, off_fn, minclear, rim_t, joints=(), smooth=0, zfloor=None):
    bm = bmesh.new(); bm.from_mesh(me)
    bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    nl = bm.verts.layers.float_vector.new('n0')
    for v in bm.verts: v[nl] = NRM[v.index]
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not all(pred(v.index) for v in f.verts)], context='FACES')
    for v in bm.verts:
        v.co += Vector(v[nl]) * off_fn(v.index) * M
        if zfloor is not None and v.co.z < zfloor * M: v.co.z = zfloor * M
    for _ in range(smooth):
        bmesh.ops.smooth_vert(bm, verts=bm.verts[:], factor=0.45, mirror_clip_x=False, mirror_clip_y=False,
                              mirror_clip_z=False, clip_dist=0, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    if joints:
        for v in bm.verts: v.co += Vector(v[nl]) * fold(v.co / M, joints) * M
    c = clear_fix(bm, nl, minclear)
    uvl = bm.loops.layers.uv.active
    nrim = make_rim(bm, nl, uvl, rim_t)
    orient(bm, nl)
    print(name, "verts", len(bm.verts), "faces", len(bm.faces), "fix", c, "rim", nrim)
    return mk(name, bm)

jersey = extract('outfit_jersey', p_jersey, lambda i: 1.5, 1.0, 0.6, joints=JOINTS + [WAIST])
trous = extract('outfit_trousers', p_trous, lambda i: 0.8, 0.55, 0.5, joints=JOINTS)
def boff(i): return 1.7 if CO[i, 2] < ZMIN + 2.1 else 1.25
boots = extract('outfit_boots', p_boot, boff, 0.9, 0.5, smooth=3, zfloor=ZMIN)

# decimar botas (dedos del cuerpo demasiado finos para una bota)
bpy.context.view_layer.objects.active = boots
for o in bpy.context.selected_objects: o.select_set(False)
boots.select_set(True)
md = boots.modifiers.new('dec', 'DECIMATE'); md.ratio = 0.42; md.use_collapse_triangulate = False
md.delimit = {'UV'}
bpy.ops.object.modifier_apply(modifier='dec')
print("boots tris", sum(len(p.vertices) - 2 for p in boots.data.polygons))

dg = bpy.context.evaluated_depsgraph_get()
def torso_bvh(o):
    bm_ = bmesh.new(); bm_.from_mesh(o.data); dl = bm_.verts.layers.deform.active
    names = [g.name for g in o.vertex_groups]
    def arm(v):
        w = v[dl]
        if not w: return False
        g = names[max(w.items(), key=lambda kv: kv[1])[0]]
        return g.startswith('upperarm') or g.startswith('lowerarm') or g.startswith('hand') or g.startswith('thumb') or g.startswith('index') or g.startswith('middle') or g.startswith('ring') or g.startswith('pinky')
    bad = [f for f in bm_.faces if any(arm(v) for v in f.verts)]
    bmesh.ops.delete(bm_, geom=bad, context='FACES')
    bm_.verts.ensure_lookup_table()
    t = BVHTree.FromBMesh(bm_); bm_.free(); return t
BV = [torso_bvh(jersey), torso_bvh(trous)]

def hit_all(origin, d, maxd=0.03):
    best_ = None
    for bv in BV:
        h = bv.ray_cast(origin, d, maxd)
        if h[0] is not None and (best_ is None or h[3] < best_[3]): best_ = h
    return best_

def near_all(p):
    r = [bv.find_nearest(p) for bv in BV]; r = [x for x in r if x[0] is not None]
    return min(r, key=lambda x: x[3])

# ---------- peto: dos placas 24 x 40 x 0.6 que siguen el torso ----------
ZT, ZB, NR, NC, W = 76.0, 36.0, 32, 19, 24.0
def build_plate(name, th0):
    zs = np.linspace(ZT, ZB, NR + 1)
    P = np.zeros((NR + 1, NC + 1, 3)); R = np.zeros((NR + 1, NC + 1, 3)); valid = [False] * (NR + 1)
    angs = np.radians(np.arange(-80, 80.5, 1.0))
    for ri, z in enumerate(zs):
        if z < 53.0: continue
        # centro y del torso
        hf = hit_all(Vector((0, -1.5 * M, z * M)), Vector((0, -1, 0))); hb = hit_all(Vector((0, -1.5 * M, z * M)), Vector((0, 1, 0)))
        if hf is None or hb is None: continue
        yc = (hf[0].y + hb[0].y) / 2
        cen = Vector((0, yc, z * M))
        pts = []; ok = True
        for a in angs:
            th = math.radians(th0) + a
            d = Vector((math.sin(th), -math.cos(th), 0))
            h = hit_all(cen, d)
            if h is None: ok = False; break
            pts.append((h[0], d))
        if not ok: continue
        loc = np.array([p[0][:] for p in pts]) / M; dirs = np.array([p[1][:] for p in pts])
        arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(loc, axis=0), axis=1))])
        arc -= np.interp(0, np.degrees(angs), arc)
        ss = np.linspace(-W / 2, W / 2, NC + 1)
        for k, s in enumerate(ss):
            for c in range(3): P[ri, k, c] = np.interp(s, arc, loc[:, c])
            dd = np.array([np.interp(s, arc, dirs[:, 0]), np.interp(s, arc, dirs[:, 1]), 0]); dd /= np.linalg.norm(dd)
            R[ri, k] = dd
        valid[ri] = True
    vi = [i for i, v in enumerate(valid) if v]; last = vi[-1]
    print(name, 'valid rows z:', [round(float(z)) for z, v in zip(zs, valid) if v])
    xp = -zs[vi]
    for ri in range(NR + 1):
        if zs[ri] >= 53.0 and not valid[ri]:
            for k in range(NC + 1):
                for c in range(3):
                    P[ri, k, c] = np.interp(-zs[ri], xp, P[vi, k, c]); R[ri, k, c] = np.interp(-zs[ri], xp, R[vi, k, c])
                R[ri, k] /= max(np.linalg.norm(R[ri, k]), 1e-9)
    for ri in range(last + 1, NR + 1):   # filas bajo la entrepierna: cuelgan con ligero vuelo
        P[ri] = P[last]; R[ri] = R[last]; P[ri, :, 2] = zs[ri]
        fl = (ri - last) * 0.05
        P[ri] += R[ri] * fl
    P[:, :, 2] = zs[:, None]
    print(name, 'cy', [round(float(P[r, NC // 2, 1]), 1) for r in range(NR + 1)])
    # suavizado: placa rigida, pocas arrugas
    def sm(A, s=2.0):
        k = np.exp(-0.5 * (np.arange(-6, 7) / s) ** 2); k /= k.sum()
        B = A.copy()
        for ax in (0, 1):
            Ap = np.pad(B, [(6, 6) if a == ax else (0, 0) for a in range(3)], mode='edge')
            B = sum(k[j] * np.take(Ap, range(j, j + B.shape[ax]), axis=ax) for j in range(13))
        return B
    Ps = sm(np.concatenate([P[:, :, :2], np.zeros((NR + 1, NC + 1, 1))], axis=2))[:, :, :2]
    P[:, :, :2] = Ps
    # vuelo exterior + pliegues grandes (solo hacia fuera)
    for ri, z in enumerate(zs):
        for k in range(NC + 1):
            u = (k / NC - 0.5) * W
            f = 0.30 * (0.5 + 0.5 * math.sin(0.55 * z + 0.4)) * math.exp(-(z - 58) ** 2 / 90) + \
                0.45 * math.exp(-(z - 49) ** 2 / 6.0) + 0.25 * math.exp(-((u - 3.0) ** 2) / 8) * (0.5 + 0.5 * math.sin(0.35 * z))
            P[ri, k, :2] += R[ri, k, :2] * (1.1 + f)
    bm = bmesh.new(); nl = bm.verts.layers.float_vector.new('n0'); uvl = bm.loops.layers.uv.new('UVMap')
    vs = [[bm.verts.new(Vector(P[ri, k]) * M) for k in range(NC + 1)] for ri in range(NR + 1)]
    for ri in range(NR + 1):
        for k in range(NC + 1): vs[ri][k][nl] = Vector(R[ri, k])
    for ri in range(NR):
        for k in range(NC):
            f = bm.faces.new((vs[ri][k], vs[ri][k + 1], vs[ri + 1][k + 1], vs[ri + 1][k]))
            for l in f.loops:
                kk = [vs[ri][k], vs[ri][k + 1], vs[ri + 1][k + 1], vs[ri + 1][k]].index(l.vert)
                rr = ri + (1 if kk >= 2 else 0); cc = k + (1 if kk in (1, 2) else 0)
                l[uvl].uv = (cc / NC * 0.24, 1 - rr / NR * 0.40)
    c = clear_fix_plate(bm)
    orient(bm, nl)
    make_rim(bm, nl, uvl, 0.6)
    orient(bm, nl)
    print(name, "plate faces", len(bm.faces), "fix", c)
    return mk(name, bm), P, R

def clear_fix_plate(bm):
    cnt = 0
    for v in bm.verts:
        loc, nor, idx, dist = near_all(v.co)
        d = v.co - loc
        if d.dot(nor) < 0 or dist < 1.0 * M:
            dirn = nor if d.dot(nor) < 0 or dist < 1e-9 else d.normalized()
            v.co = loc + dirn * 1.0 * M; cnt += 1
    return cnt

peto_f, PF, RF = build_plate('outfit_peto_front', 0.0)
peto_b, PB, RB = build_plate('outfit_peto_back', 180.0)

# ---------- atados laterales del peto (hilo de lino, r 0.28) ----------
def tube(name, pts, r, sides=5, bm=None, uvscale=0.02):
    own = bm is None
    if own: bm = bmesh.new()
    uvl = bm.loops.layers.uv.verify(); nl = bm.verts.layers.float_vector.get('n0') or bm.verts.layers.float_vector.new('n0')
    rings = []
    for i, p in enumerate(pts):
        p = Vector(p)
        t = (Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
        a = t.cross(Vector((0, 0, 1)))
        if a.length < 0.1: a = t.cross(Vector((1, 0, 0)))
        a.normalize(); b = t.cross(a)
        ring = []
        for k in range(sides):
            ang = 2 * math.pi * k / sides; d = a * math.cos(ang) + b * math.sin(ang)
            v = bm.verts.new((p + d * r) * M); v[nl] = d; ring.append(v)
        rings.append(ring)
    L = 0
    for i in range(len(pts) - 1):
        for k in range(sides):
            f = bm.faces.new((rings[i][k], rings[i][(k + 1) % sides], rings[i + 1][(k + 1) % sides], rings[i + 1][k]))
            for l in f.loops:
                idx = [rings[i][k], rings[i][(k + 1) % sides], rings[i + 1][(k + 1) % sides], rings[i + 1][k]].index(l.vert)
                l[uvl].uv = ((i + (1 if idx >= 2 else 0)) * 0.012, (k + (1 if idx in (1, 2) else 0)) * 0.012)
    return bm

bmT = bmesh.new()
for side, ci in (('L', NC), ('R', 0)):
    for zr in (68.0, 60.0, 52.0):
        ri = int(round((ZT - zr) / (ZT - ZB) * NR))
        pf = Vector(PF[ri, ci]); pb = Vector(PB[ri, NC - ci])
        mid = (pf + pb) / 2; out = Vector(((1 if side == 'L' else -1), 0, 0))
        pts = []
        for t in np.linspace(0, 1, 7):
            p = pf.lerp(pb, t) + out * 0.9 * math.sin(math.pi * t) + Vector((0, 0, 0.5 * math.sin(2 * math.pi * t)))
            pts.append(p)
        tube('x', pts, 0.28, 5, bm=bmT)
orient(bmT, bmT.verts.layers.float_vector.get('n0'))
ties = mk('outfit_peto_ties', bmT)
print("ties faces", len(ties.data.polygons))

# ---------- boton de hueso Ø11 x 2 en el hombro derecho ----------
bmB = bmesh.new()
bmesh.ops.create_cone(bmB, cap_ends=True, cap_tris=False, segments=32, radius1=5.5 * M, radius2=5.5 * M, depth=2.0 * M, calc_uvs=False)
top = [f for f in bmB.faces if f.normal.z > 0.9][0]
r = bmesh.ops.inset_individual(bmB, faces=[top], thickness=1.1 * M, depth=0)
bmesh.ops.translate(bmB, vec=(0, 0, -0.4 * M), verts=top.verts[:])
bmB.normal_update()
btmp = bpy.data.meshes.new('btmp'); bmB.to_mesh(btmp); bmB.free()
bobj = bpy.data.objects.new('outfit_button', btmp); sc.collection.objects.link(bobj)
def cutter(name, loc, dim, rot=0.0, cyl=False):
    if cyl: bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.62 * M, depth=6 * M, location=loc)
    else: bpy.ops.mesh.primitive_cube_add(size=1, location=loc); bpy.context.object.scale = dim
    c = bpy.context.object; c.rotation_euler.z = rot; c.name = name; return c
cuts = [cutter('cut%d' % i, (sx * 1.15 * M, sy * 1.15 * M, 0), None, cyl=True) for i, (sx, sy) in enumerate([(1, 1), (-1, 1), (1, -1), (-1, -1)])]
cuts.append(cutter('cutchip', (5.2 * M, 2.0 * M, 1.0 * M), (1.8 * M, 1.5 * M, 1.6 * M), rot=0.5))
for c in cuts:
    m_ = bobj.modifiers.new('b', 'BOOLEAN'); m_.operation = 'DIFFERENCE'; m_.object = c; m_.solver = 'EXACT'
bpy.context.view_layer.update()
ev = bobj.evaluated_get(bpy.context.evaluated_depsgraph_get())
mb = bpy.data.meshes.new_from_object(ev)
for c in cuts: bpy.data.objects.remove(c)
bpy.data.objects.remove(bobj); bpy.data.meshes.remove(btmp)
bmB = bmesh.new(); bmB.from_mesh(mb); bpy.data.meshes.remove(mb)
# colocar sobre el hombro derecho (-X): normal media de 5 impactos
cen = Vector((-10.5 * M, 0, 110 * M)); ns = []; zs_ = []
for dx, dy in ((0, 0), (2, 0), (-2, 0), (0, 2), (0, -2)):
    h = jersey_h = BV[0].ray_cast(Vector((cen.x + dx * M, -1.2 * M + dy * M, 0.11)), Vector((0, 0, -1)), 0.05)
    if h[0] is not None: ns.append(h[1]); zs_.append(h[0])
nrm_ = sum(ns, Vector()).normalized(); pos = sum(zs_, Vector()) / len(zs_)
if nrm_.z < 0: nrm_ = -nrm_
rotm = nrm_.to_track_quat('Z', 'Y').to_matrix().to_4x4()
tr = Matrix.Translation(pos + nrm_ * 1.1 * M) @ rotm
bmesh.ops.transform(bmB, matrix=tr, verts=bmB.verts[:])
nl = bmB.verts.layers.float_vector.new('n0')
for v in bmB.verts: v[nl] = nrm_
uvl = bmB.loops.layers.uv.new('UVMap')
for f in bmB.faces:
    for l in f.loops:
        q = tr.inverted() @ l.vert.co
        l[uvl].uv = (q.x / (11 * M) + 0.5, q.y / (11 * M) + 0.5)
# hilo cruzado por los agujeros
loc2 = lambda x, y, z: tr @ Vector((x * M, y * M, z * M))
for (a, b) in (((-1.15, -1.15), (1.15, 1.15)), ((-1.15, 1.15), (1.15, -1.15))):
    pa = loc2(a[0], a[1], 0.62) / M; pb_ = loc2(b[0], b[1], 0.62) / M
    pts = [pa.lerp(pb_, t) + nrm_ * 0.35 * math.sin(math.pi * t) for t in np.linspace(0, 1, 5)]
    tube('x', pts, 0.2, 5, bm=bmB)
button = mk('outfit_button', bmB)

# ---------- pesos de lo nuevo (desde el cuerpo mas cercano) y limpieza ----------
def body_w(i):
    return {gname[g.group]: g.weight for g in me.vertices[i].groups if gname[g.group] in bones}

def weights_from_body(obj, rigid=False):
    vgs = obj.vertex_groups
    if rigid:
        c = sum((v.co for v in obj.data.vertices), Vector()) / len(obj.data.vertices)
        w = body_w(kd.find(c)[1]); items = [(list(range(len(obj.data.vertices))), w)]
    for v in obj.data.vertices:
        if rigid: break
        _, i, _ = kd.find(v.co); w = body_w(i)
        top = sorted(w.items(), key=lambda t: -t[1])[:4]; s = sum(x for _, x in top) or 1
        for n_, x in top: vgs[n_].add([v.index], x / s, 'REPLACE')
    if rigid:
        top = sorted(w.items(), key=lambda t: -t[1])[:4]; s = sum(x for _, x in top) or 1
        idx = list(range(len(obj.data.vertices)))
        for n_, x in top: vgs[n_].add(idx, x / s, 'REPLACE')

for o in (peto_f, peto_b, ties): weights_from_body(o)
weights_from_body(button, rigid=True)
for o in (jersey, trous, boots, peto_f, peto_b, ties, button):
    for g in list(o.vertex_groups):
        if g.name not in bones: o.vertex_groups.remove(g)
    md = o.modifiers.new('Armature', 'ARMATURE'); md.object = rig
    # n0 de trabajo fuera del mesh final
    o.data.update()

# ---------- UV: empaquetar todo en un solo atlas con densidad uniforme ----------
objs = [jersey, trous, boots, peto_f, peto_b, ties, button]
tmp = []
for o in objs:
    c = o.copy(); c.data = o.data.copy(); c.modifiers.clear(); c.parent = None
    sc.collection.objects.link(c); tmp.append(c)
bpy.ops.object.select_all(action='DESELECT')
for c in tmp: c.select_set(True)
bpy.context.view_layer.objects.active = tmp[0]
bpy.ops.object.join()
j = bpy.context.object
sc.tool_settings.use_uv_select_sync = True
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.average_islands_scale()
bpy.ops.uv.pack_islands(rotate=False, margin=0.0035)
bpy.ops.object.mode_set(mode='OBJECT')
uvj = j.data.uv_layers.active
arr = np.zeros(len(uvj.data) * 2); uvj.data.foreach_get('uv', arr); arr = arr.reshape(-1, 2)
off = 0
for o in objs:
    n = len(o.data.loops)
    ul = o.data.uv_layers.active; ul.data.foreach_set('uv', arr[off:off + n].reshape(-1)); off += n
bpy.data.objects.remove(j)
# densidad: px/mm con atlas de 2048
tot_uv = 0; tot_mm2 = 0
for o in objs:
    ul = o.data.uv_layers.active
    for p in o.data.polygons:
        pts = [ul.data[l].uv for l in p.loop_indices]
        a = 0
        for k in range(1, len(pts) - 1):
            a += abs((pts[k][0] - pts[0][0]) * (pts[k + 1][1] - pts[0][1]) - (pts[k + 1][0] - pts[0][0]) * (pts[k][1] - pts[0][1])) / 2
        tot_uv += a
        tot_mm2 += p.area / (M * M)
print("px/mm atlas 2048: %.1f" % (math.sqrt(tot_uv * 2048 * 2048 / tot_mm2)), "area mm2", round(tot_mm2))

rig.data.pose_position = 'POSE'
for o in objs:
    print(o.name, "tris", sum(len(p.vertices) - 2 for p in o.data.polygons))
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("saved", OUT)
