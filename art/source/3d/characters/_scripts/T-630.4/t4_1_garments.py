# T-630.4 fase 1: prendas v2 sobre el cuerpo de tiny_human_v0b (REST): jersey, pantalon holgado que entra en la bota,
# botas con caña, peto de cuero colgado de los hombros (placas con borde irregular y pliegues grandes), tirantes,
# atados, boton de hueso apoyado en el hombro con hilo por los agujeros. Reentrante: parte siempre de v0b.
# Salida: humano_lab/t4/t4_a.blend
import bpy, bmesh, math, os
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

M = 0.001
CH = "./art/source/3d/characters/"
OUT = "C:/Users/usuario/humano_lab/t4/t4_a.blend"
bpy.ops.wm.open_mainfile(filepath=CH + "tiny_human_v0b.blend")
sc = bpy.context.scene
body = bpy.data.objects['TinyHuman_body']; rig = bpy.data.objects['TinyHuman_body.rig']
for n in ('underwear_pants_PLACEHOLDER', 'underwear_top_PLACEHOLDER'):
    o = bpy.data.objects.get(n)
    if o:
        me_ = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me_)
rig.data.pose_position = 'REST'; bpy.context.view_layer.update()

def sstep(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0); return t * t * (3 - 2 * t)

me = body.data
bones = set(rig.data.bones.keys())
gname = {g.index: g.name for g in body.vertex_groups}
best = []
for v in me.vertices:
    bw = [(g.weight, gname[g.group]) for g in v.groups if gname[g.group] in bones]
    best.append(max(bw)[1] if bw else '')
CO = np.array([v.co[:] for v in me.vertices]) / M
NRM = np.array([v.normal[:] for v in me.vertices])
ZMIN = CO[:, 2].min()
me.calc_loop_triangles()
bvb = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [t.vertices[:] for t in me.loop_triangles])
kd = KDTree(len(me.vertices))
for i, v in enumerate(me.vertices): kd.insert(v.co, i)
kd.balance()
print("ZMIN", ZMIN)

JERSEY = {'spine_01', 'spine_02', 'spine_03', 'clavicle_l', 'clavicle_r', 'upperarm_l', 'upperarm_r', 'lowerarm_l', 'lowerarm_r', 'pelvis'}
TROUS = {'pelvis', 'thigh_l', 'thigh_r', 'calf_l', 'calf_r', 'spine_01', 'foot_l', 'foot_r'}
BOOT = {'foot_l', 'foot_r', 'ball_l', 'ball_r', 'calf_l', 'calf_r'}
Z_HEM, Z_WAIST = 49.0, 51.5
Z_BT = ZMIN + 9.6            # borde superior de la bota (caña)
Z_TR0 = ZMIN + 5.0           # el pantalon baja hasta dentro de la bota

def p_jersey(i): return (best[i] in JERSEY or best[i] in ('thigh_l', 'thigh_r')) and CO[i, 2] >= Z_HEM
def p_trous(i): return best[i] in TROUS and Z_TR0 <= CO[i, 2] <= Z_WAIST
def p_boot(i): return best[i] in BOOT and CO[i, 2] <= Z_BT

def bone_h(n): return Vector(rig.data.bones[n].head_local) / M
def bone_ax(n):
    b = rig.data.bones[n]; return (Vector(b.tail_local) - Vector(b.head_local)).normalized()
JOINTS_J = []; JOINTS_T = []
for s in ('l', 'r'):
    JOINTS_J += [(bone_h('lowerarm_' + s), bone_ax('lowerarm_' + s), 5.0, 0.30)]
    kn = bone_h('calf_' + s); fh = bone_h('foot_' + s)
    JOINTS_T += [(kn, bone_ax('calf_' + s), 7.0, 0.75),                       # rodilla: arrugas de tela gruesa
                 (Vector((fh.x, fh.y, Z_BT + 2.2)), Vector((0, 0, 1)), 4.2, 0.60),   # tobillo: tela recogida sobre la bota
                 (bone_h('thigh_' + s), bone_ax('thigh_' + s), 8.0, 0.40)]
WAIST = (Vector((0, 0, 50.0)), Vector((0, 0, 1)), 6.0, 0.35)

def fold(p, joints):
    d = 0.0
    for h, ax, r, a in joints:
        t = p - h; q = math.exp(-(t.length / r) ** 2)
        if q > 0.02: d += a * q * (0.5 + 0.5 * math.sin(t.dot(ax) / r * 8.0 + 0.7 * t.x))
    return d

def clear_fix(bm, nl, minclear):
    cnt = 0
    for v in bm.verts:
        loc, nor, idx, dist = bvb.find_nearest(v.co)
        if loc is None: continue
        d = v.co - loc; inside = d.dot(nor) < 0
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
    newset = set(newv); oldmap = {}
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

def decimate(o, ratio):
    bpy.context.view_layer.objects.active = o
    for s in bpy.context.selected_objects: s.select_set(False)
    o.select_set(True)
    md = o.modifiers.new('dec', 'DECIMATE'); md.ratio = ratio; md.use_collapse_triangulate = False; md.delimit = {'UV'}
    bpy.ops.object.modifier_apply(modifier='dec')
    print(o.name, "tris", sum(len(p.vertices) - 2 for p in o.data.polygons))

jersey = extract('outfit_jersey', p_jersey, lambda i: 1.5, 1.0, 0.6, joints=JOINTS_J + [WAIST])
decimate(jersey, 0.85)

def toff(i):
    z = CO[i, 2]
    base = 1.35 + 0.30 * sstep(16, 30, z) * (1 - sstep(40, 50, z))      # holgura: mas ancho en el muslo
    a = sstep(Z_BT - 1.5, Z_BT + 3.5, z)
    return 0.70 + a * (base - 0.70) - 0.5 * sstep(45, 50.5, z)           # dentro de la bota abajo, cintura bajo el jersey
trous = extract('outfit_trousers', p_trous, toff, 0.55, 0.5, joints=JOINTS_T, smooth=2)
def boff(i): return 1.7 if CO[i, 2] < ZMIN + 2.1 else 1.25
boots = extract('outfit_boots', p_boot, boff, 0.9, 0.5, smooth=3, zfloor=ZMIN)
decimate(boots, 0.36)

def torso_bvh(o):
    bm_ = bmesh.new(); bm_.from_mesh(o.data); dl = bm_.verts.layers.deform.active
    names = [g.name for g in o.vertex_groups]
    def arm(v):
        w = v[dl]
        if not w: return False
        g = names[max(w.items(), key=lambda kv: kv[1])[0]]
        return g.startswith(('upperarm', 'lowerarm', 'hand', 'thumb', 'index', 'middle', 'ring', 'pinky'))
    bmesh.ops.delete(bm_, geom=[f for f in bm_.faces if any(arm(v) for v in f.verts)], context='FACES')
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

# ---------- peto: cuero que cuelga de los hombros, sigue el torso, borde irregular y pocos pliegues grandes ----------
NC, NR, W = 18, 30, 24.0
ZTAB = np.arange(33.0, 77.01, 1.0)
def en(sn, seed, amp):
    r = np.random.RandomState(seed)
    return sum(amp / (i + 1) * math.sin((i + 1.7) * 2.3 * sn + r.uniform(0, 6.28)) for i in range(4))

def torso_table(th0):
    nz = len(ZTAB); P = np.zeros((nz, NC + 1, 3)); R = np.zeros((nz, NC + 1, 3)); valid = np.zeros(nz, bool)
    angs = np.radians(np.arange(-80, 80.5, 1.0))
    for ri, z in enumerate(ZTAB):
        if z < 53.0: continue
        hf = hit_all(Vector((0, -1.5 * M, z * M)), Vector((0, -1, 0))); hb = hit_all(Vector((0, -1.5 * M, z * M)), Vector((0, 1, 0)))
        if hf is None or hb is None: continue
        cen = Vector((0, (hf[0].y + hb[0].y) / 2, z * M)); pts = []; ok = True
        for a in angs:
            th = math.radians(th0) + a; d = Vector((math.sin(th), -math.cos(th), 0)); h = hit_all(cen, d)
            if h is None: ok = False; break
            pts.append((h[0], d))
        if not ok: continue
        loc = np.array([p[0][:] for p in pts]) / M; dirs = np.array([p[1][:] for p in pts])
        arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(loc, axis=0), axis=1))]); arc -= np.interp(0, np.degrees(angs), arc)
        ss = np.linspace(-W / 2, W / 2, NC + 1)
        for k, s in enumerate(ss):
            for c in range(3): P[ri, k, c] = np.interp(s, arc, loc[:, c])
            dd = np.array([np.interp(s, arc, dirs[:, 0]), np.interp(s, arc, dirs[:, 1]), 0]); R[ri, k] = dd / np.linalg.norm(dd)
        valid[ri] = True
    vi = np.where(valid)[0]
    for ri in range(len(ZTAB)):
        if not valid[ri] and ZTAB[ri] >= ZTAB[vi[0]]:
            for k in range(NC + 1):
                for c in range(3):
                    P[ri, k, c] = np.interp(ZTAB[ri], ZTAB[vi], P[vi, k, c]); R[ri, k, c] = np.interp(ZTAB[ri], ZTAB[vi], R[vi, k, c])
                R[ri, k] /= max(np.linalg.norm(R[ri, k]), 1e-9)
    print("tabla z validas", ZTAB[vi[0]], "->", ZTAB[vi[-1]])
    return P, R, vi[0]

def smooth_grid(A, s=1.2):
    k = np.exp(-0.5 * (np.arange(-6, 7) / s) ** 2); k /= k.sum(); B = A.copy()
    for ax in (0, 1):
        Ap = np.pad(B, [(6, 6) if a == ax else (0, 0) for a in range(3)], mode='edge')
        B = sum(k[j] * np.take(Ap, range(j, j + B.shape[ax]), axis=ax) for j in range(13))
    return B

def build_plate(name, th0, front):
    TP, TR, lo = torso_table(th0); zlo = ZTAB[lo]
    def samp(z, k):
        if z < zlo:
            return TP[lo, k] + TR[lo, k] * 0.07 * (zlo - z) * np.array([1, 1, 0]) * 1.0 + np.array([0, 0, z - TP[lo, k, 2]]), TR[lo, k]
        zc = min(z, ZTAB[-1]); j = min(max(int(zc - ZTAB[0]), 0), len(ZTAB) - 2); f = zc - ZTAB[j]
        p = TP[j, k] * (1 - f) + TP[j + 1, k] * f; r = TR[j, k] * (1 - f) + TR[j + 1, k] * f
        p = p.copy(); p[2] = z; return p, r / max(np.linalg.norm(r), 1e-9)
    sd = 3 if front else 11
    Pg = np.zeros((NR + 1, NC + 1, 3)); Rg = np.zeros((NR + 1, NC + 1, 3)); Z = np.zeros((NR + 1, NC + 1)); ZB = np.zeros(NC + 1); ZT = np.zeros(NC + 1)
    for k in range(NC + 1):
        sn = (k / NC - 0.5) * 2
        scoop = 4.4 if front else 1.8
        zt = 75.6 - scoop * math.exp(-(sn / 0.42) ** 2) + en(sn, sd, 0.55)
        zb = 37.4 + 2.2 * math.sin(2.3 * sn + (0.8 if front else 2.1)) + (1.4 if front else -1.2) * sn + en(sn, sd + 1, 0.9)
        ZT[k] = zt; ZB[k] = zb
        for r in range(NR + 1):
            z = zt + (zb - zt) * r / NR; p, rr = samp(z, k); Pg[r, k] = p; Rg[r, k] = rr; Z[r, k] = z
    Pg = smooth_grid(Pg, 1.2)
    for r in range(NR + 1): Pg[r, :, 2] = Z[r]
    # desplazamiento hacia fuera: holgura, pliegue de cintura, dos pliegues diagonales grandes, borde inferior levantado
    for r in range(NR + 1):
        for k in range(NC + 1):
            z = Z[r, k]; u = (k / NC - 0.5) * W
            f = 0.65 + 0.95 * math.exp(-((z - 50.5) / 2.3) ** 2) \
                + 0.55 * math.exp(-((u - (2.5 - 0.15 * (z - 60))) / 2.2) ** 2) * sstep(36, 46, z) \
                + 0.40 * math.exp(-((u + 4.5 + 0.10 * (z - 60)) / 2.0) ** 2) * sstep(36, 48, z) \
                + 0.55 * math.exp(-((z - ZB[k]) / 2.6) ** 2) + 0.35 * abs((k / NC - 0.5) * 2) ** 4 \
                + 0.10 * math.sin(1.7 * z + 3 * u)
            if z < 50.0: f += 0.06 * (50.0 - z)
            Pg[r, k] += Rg[r, k] * f
    bm = bmesh.new(); nl = bm.verts.layers.float_vector.new('n0'); uvl = bm.loops.layers.uv.new('UVMap')
    vs = [[bm.verts.new(Vector(Pg[r, k]) * M) for k in range(NC + 1)] for r in range(NR + 1)]
    for r in range(NR + 1):
        for k in range(NC + 1): vs[r][k][nl] = Vector(Rg[r, k])
    for r in range(NR):
        for k in range(NC):
            quad = [vs[r][k], vs[r][k + 1], vs[r + 1][k + 1], vs[r + 1][k]]; f = bm.faces.new(quad)
            for l in f.loops:
                kk = quad.index(l.vert); rr_ = r + (1 if kk >= 2 else 0); cc = k + (1 if kk in (1, 2) else 0)
                l[uvl].uv = (cc / NC * 0.24, 1 - rr_ / NR * 0.40)
    cnt = 0
    for v in bm.verts:
        loc, nor, idx, dist = near_all(v.co); d = v.co - loc
        if d.dot(nor) < 0 or dist < 0.65 * M:
            v.co = loc + (nor if d.dot(nor) < 0 or dist < 1e-9 else d.normalized()) * 0.65 * M; cnt += 1
    pos = [[vs[r][k].co.copy() / M for k in range(NC + 1)] for r in range(NR + 1)]
    orient(bm, nl); make_rim(bm, nl, uvl, 0.6); orient(bm, nl)
    print(name, "faces", len(bm.faces), "fix", cnt)
    return mk(name, bm), pos, ZT, ZB

peto_f, POSF, ZTF, ZBF = build_plate('outfit_peto_front', 0.0, True)
peto_b, POSB, ZTB, ZBB = build_plate('outfit_peto_back', 180.0, False)

def tube(pts, r, sides=5, bm=None, uvscale=0.012):
    uvl = bm.loops.layers.uv.verify(); nl = bm.verts.layers.float_vector.get('n0') or bm.verts.layers.float_vector.new('n0')
    rings = []
    for i, p in enumerate(pts):
        p = Vector(p); t = (Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
        a = t.cross(Vector((0, 0, 1)))
        if a.length < 0.1: a = t.cross(Vector((1, 0, 0)))
        a.normalize(); b = t.cross(a); ring = []
        for k in range(sides):
            ang = 2 * math.pi * k / sides; d = a * math.cos(ang) + b * math.sin(ang)
            v = bm.verts.new((p + d * r) * M); v[nl] = d; ring.append(v)
        rings.append(ring)
    for i in range(len(pts) - 1):
        for k in range(sides):
            q = [rings[i][k], rings[i][(k + 1) % sides], rings[i + 1][(k + 1) % sides], rings[i + 1][k]]; f = bm.faces.new(q)
            for l in f.loops:
                idx = q.index(l.vert); l[uvl].uv = ((i + (1 if idx >= 2 else 0)) * uvscale, (k + (1 if idx in (1, 2) else 0)) * uvscale)

# atados laterales (hilo de lino) entre placas
bmT = bmesh.new()
for side, (kf, kb) in (('L', (NC, 0)), ('R', (0, NC))):
    for zr in (68.0, 60.0, 52.0):
        rf = int(round((ZTF[kf] - zr) / (ZTF[kf] - ZBF[kf]) * NR)); rb = int(round((ZTB[kb] - zr) / (ZTB[kb] - ZBB[kb]) * NR))
        pf = Vector(POSF[rf][kf]); pb = Vector(POSB[rb][kb]); out = Vector(((1 if side == 'L' else -1), 0, 0))
        pts = [pf.lerp(pb, t) + out * 0.9 * math.sin(math.pi * t) + Vector((0, 0, 0.5 * math.sin(2 * math.pi * t))) for t in np.linspace(0, 1, 7)]
        tube(pts, 0.28, 5, bm=bmT)
orient(bmT, bmT.verts.layers.float_vector.get('n0'))
ties = mk('outfit_peto_ties', bmT)

# ---------- tirantes sobre los hombros (cuero), el derecho en dos lengüetas solapadas bajo el boton ----------
JB = BVHTree.FromObject(jersey, bpy.context.evaluated_depsgraph_get())
def surf_top(x, y, off):
    h = BV[0].ray_cast(Vector((x * M, y * M, 0.14)), Vector((0, 0, -1)), 0.12)
    if h[0] is None: return None, None
    n = Vector(h[1])
    if n.z < 0: n = -n
    return Vector(h[0]) / M + n * off, n

def strap(kF, kB, t0, t1, hw, off0, extra, nT=14):
    pf = Vector(POSF[2][kF]); pb = Vector(POSB[2][kB]); rows = []
    for i in range(nT + 1):
        t = t0 + (t1 - t0) * i / nT; base = pf.lerp(pb, t); w = min(1.0, math.exp(-(t / 0.1) ** 2) + math.exp(-((1 - t) / 0.1) ** 2))
        row = []
        for sx in (-1, 0, 1):
            bx = base + Vector((sx * hw, 0, 0)); top, n = surf_top(bx.x, bx.y, off0 + extra + 0.55 * w)
            p = (top * (1 - w) + bx * w) if top is not None else bx
            row.append((p, n if n is not None else Vector((0, 0, 1))))
        rows.append(row)
    return rows

def ribbon_into(bm, rows):
    uvl = bm.loops.layers.uv.verify(); nl = bm.verts.layers.float_vector.get('n0') or bm.verts.layers.float_vector.new('n0')
    vs = []
    for row in rows:
        r_ = []
        for p, n in row:
            v = bm.verts.new(p * M); v[nl] = n; r_.append(v)
        vs.append(r_)
    L = 0.0
    for i in range(len(rows) - 1):
        for j in range(2):
            q = [vs[i][j], vs[i][j + 1], vs[i + 1][j + 1], vs[i + 1][j]]; f = bm.faces.new(q)
            for l in f.loops:
                idx = q.index(l.vert); l[uvl].uv = ((j + (1 if idx in (1, 2) else 0)) * 0.05, (i + (1 if idx >= 2 else 0)) * 0.07)

kLF = round(NC * (0.5 + 8.0 / 24)); kLB = NC - kLF   # hombro izquierdo (+x)
kRF = round(NC * (0.5 - 8.0 / 24)); kRB = NC - kRF   # hombro derecho (-x)
bmS = bmesh.new()
ribbon_into(bmS, strap(kLF, kLB, 0.0, 1.0, 2.1, 0.75, 0.0))
nlS = bmS.verts.layers.float_vector.get('n0'); uvS = bmS.loops.layers.uv.active
strapL_faces = len(bmS.faces)
make_rim(bmS, nlS, uvS, 0.55); orient(bmS, nlS)
strapL = mk('outfit_strap_L', bmS)
bmR = bmesh.new()
ribbon_into(bmR, strap(kRF, kRB, 0.0, 0.60, 4.5, 0.75, 0.0))
ribbon_into(bmR, strap(kRF, kRB, 0.40, 1.0, 4.5, 0.75, 0.62))
nlR = bmR.verts.layers.float_vector.get('n0'); uvR = bmR.loops.layers.uv.active
make_rim(bmR, nlR, uvR, 0.55); orient(bmR, nlR)
strapR = mk('outfit_strap_R', bmR)
# centro del boton: punto medio de la lengüeta trasera sobre el tirante derecho
rowsC = strap(kRF, kRB, 0.5, 0.5, 0.0, 0.75, 0.62, nT=1)
cpos = rowsC[0][1][0]; cn = sum((rowsC[0][j][1] for j in range(3)), Vector()).normalized()
# normal media de 5 impactos para que el boton asiente plano sobre el hombro
ns = []
for dx, dy in ((0, 0), (2.2, 0), (-2.2, 0), (0, 2.2), (0, -2.2)):
    h = BV[0].ray_cast(Vector((cpos.x * M + dx * M, cpos.y * M + dy * M, 0.14)), Vector((0, 0, -1)), 0.12)
    if h[0] is not None: ns.append(Vector(h[1]))
nrm_ = sum(ns, Vector()).normalized()
if nrm_.z < 0: nrm_ = -nrm_
print("boton: centro", [round(c, 2) for c in cpos], "normal", [round(c, 3) for c in nrm_])

# ---------- boton de hueso Ø11 x 2 con 4 agujeros y mella, plano sobre el hombro; hilo por los agujeros ----------
bmB = bmesh.new()
bmesh.ops.create_cone(bmB, cap_ends=True, cap_tris=False, segments=32, radius1=5.5 * M, radius2=5.5 * M, depth=2.0 * M, calc_uvs=False)
top = [f for f in bmB.faces if f.normal.z > 0.9][0]
bmesh.ops.inset_individual(bmB, faces=[top], thickness=1.1 * M, depth=0)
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
cuts.append(cutter('cutchip2', (-4.6 * M, -3.4 * M, -0.9 * M), (1.3 * M, 1.1 * M, 1.0 * M), rot=1.1))
for c in cuts:
    m_ = bobj.modifiers.new('b', 'BOOLEAN'); m_.operation = 'DIFFERENCE'; m_.object = c; m_.solver = 'EXACT'
bpy.context.view_layer.update()
mb = bpy.data.meshes.new_from_object(bobj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
for c in cuts: bpy.data.objects.remove(c)
bpy.data.objects.remove(bobj); bpy.data.meshes.remove(btmp)
bmB = bmesh.new(); bmB.from_mesh(mb); bpy.data.meshes.remove(mb)
tr = Matrix.Translation(cpos * M + nrm_ * 1.0 * M) @ nrm_.to_track_quat('Z', 'Y').to_matrix().to_4x4()
bmesh.ops.transform(bmB, matrix=tr, verts=bmB.verts[:])
nlB = bmB.verts.layers.float_vector.new('n0')
for v in bmB.verts: v[nlB] = nrm_
uvB = bmB.loops.layers.uv.new('UVMap'); tri = tr.inverted()
for f in bmB.faces:
    for l in f.loops:
        q = tri @ l.vert.co; l[uvB].uv = (q.x / (11 * M) + 0.5, q.y / (11 * M) + 0.5)
button = mk('outfit_button', bmB)
bmH = bmesh.new()
loc2 = lambda x, y, z: (tr @ Vector((x * M, y * M, z * M))) / M
for (a, b) in (((-1.15, -1.15), (1.15, 1.15)), ((-1.15, 1.15), (1.15, -1.15))):
    pa = [loc2(a[0], a[1], -1.5), loc2(a[0], a[1], 0.5)]; pb_ = [loc2(b[0], b[1], 0.5), loc2(b[0], b[1], -1.5)]
    mid = [loc2((a[0] * (1 - t) + b[0] * t), (a[1] * (1 - t) + b[1] * t), 0.62 + 0.3 * math.sin(math.pi * t)) for t in np.linspace(0.12, 0.88, 5)]
    tube(pa + [loc2(a[0], a[1], 0.65)] + mid + [loc2(b[0], b[1], 0.65)] + pb_, 0.2, 5, bm=bmH)
orient(bmH, bmH.verts.layers.float_vector.get('n0'))
btnth = mk('outfit_btnthread', bmH)

# ---------- pesos desde el cuerpo mas cercano ----------
def body_w(i): return {gname[g.group]: g.weight for g in me.vertices[i].groups if gname[g.group] in bones}
def weights_from_body(obj, rigid=False):
    vgs = obj.vertex_groups
    if rigid:
        c = sum((v.co for v in obj.data.vertices), Vector()) / len(obj.data.vertices)
        top = sorted(body_w(kd.find(c)[1]).items(), key=lambda t: -t[1])[:4]; s = sum(x for _, x in top) or 1
        idx = list(range(len(obj.data.vertices)))
        for n_, x in top: vgs[n_].add(idx, x / s, 'REPLACE')
        return
    for v in obj.data.vertices:
        _, i, _ = kd.find(v.co); w = body_w(i)
        top = sorted(w.items(), key=lambda t: -t[1])[:4]; s = sum(x for _, x in top) or 1
        for n_, x in top: vgs[n_].add([v.index], x / s, 'REPLACE')
for o in (peto_f, peto_b, ties, strapL, strapR): weights_from_body(o)
for o in (button, btnth): weights_from_body(o, rigid=True)
ALL = [jersey, trous, boots, peto_f, peto_b, ties, strapL, strapR, button, btnth]
for o in ALL:
    for g in list(o.vertex_groups):
        if g.name not in bones: o.vertex_groups.remove(g)
    md = o.modifiers.new('Armature', 'ARMATURE'); md.object = rig
    if 'n0' in o.data.attributes: o.data.attributes.remove(o.data.attributes['n0'])
    for p in o.data.polygons: p.use_smooth = True

# ---------- UV: dos atlas de ropa (A: jersey; B: resto) con densidad uniforme ----------
def pack(objs, label):
    tmp = []
    for o in objs:
        c = o.copy(); c.data = o.data.copy(); c.modifiers.clear(); c.parent = None; sc.collection.objects.link(c); tmp.append(c)
    bpy.ops.object.select_all(action='DESELECT')
    for c in tmp: c.select_set(True)
    bpy.context.view_layer.objects.active = tmp[0]
    if len(tmp) > 1: bpy.ops.object.join()
    j = bpy.context.object
    sc.tool_settings.use_uv_select_sync = True
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=False, margin=0.0035)
    bpy.ops.object.mode_set(mode='OBJECT')
    uvj = j.data.uv_layers.active; arr = np.zeros(len(uvj.data) * 2); uvj.data.foreach_get('uv', arr); arr = arr.reshape(-1, 2)
    off = 0; tot_uv = 0; tot_mm2 = 0
    for o in objs:
        n = len(o.data.loops); ul = o.data.uv_layers.active; ul.data.foreach_set('uv', arr[off:off + n].reshape(-1)); off += n
        for p in o.data.polygons:
            pts = [ul.data[l].uv for l in p.loop_indices]
            for k in range(1, len(pts) - 1):
                tot_uv += abs((pts[k][0] - pts[0][0]) * (pts[k + 1][1] - pts[0][1]) - (pts[k + 1][0] - pts[0][0]) * (pts[k][1] - pts[0][1])) / 2
            tot_mm2 += p.area / (M * M)
    bpy.data.objects.remove(j)
    print("atlas", label, "px/mm 2048: %.1f" % math.sqrt(tot_uv * 2048 * 2048 / tot_mm2), "area mm2", round(tot_mm2))
pack([jersey], "A"); pack([trous, boots, peto_f, peto_b, ties, strapL, strapR, button, btnth], "B")

# ---------- informe ----------
tr_ = lambda os_: sum(len(p.vertices) - 2 for o in os_ for p in o.data.polygons)
for o in ALL: print(o.name, "tris", tr_([o]))
print("TRIS ROPA", tr_(ALL))
ys = [v.co.y / M for o in (jersey, trous, peto_f, peto_b, strapL, strapR) for v in o.data.vertices if abs(v.co.x) < 9 * M and 40 * M < v.co.z < 76 * M]
print("PROFUNDIDAD tronco |x|<9, z 40-76 (mm):", round(min(ys), 2), round(max(ys), 2), "->", round(max(ys) - min(ys), 2))
for o in (peto_f, peto_b):
    ys = [v.co.y / M for v in o.data.vertices]; print(o.name, "y", round(min(ys), 2), round(max(ys), 2))
rig.data.pose_position = 'POSE'
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("saved", OUT)
