# T-630.6c1 d10: ropa y equipo comunes, limpios y con skin. Parte de _work_common.blend (T-630.6b2, sin tocar).
# Se construye en pose de REST (A-pose) para que el skin por vertice mas cercano sea coherente; al final vuelve a POSE (idle_pose).
# blender -b --python d10_common.py   -> guarda art/source/3d/characters/tiny_human_v4_common.blend
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from rlib import *
from mats import M
from mathutils.kdtree import KDTree

SRC = "./art/source/3d/characters/_scripts/T-630.6b2/_work_common.blend"
OUT = CH + "/tiny_human_v4_common.blend"

# ---------- 0) horma de las botas (v3d, REST, rig bajado al suelo) ----------
bpy.ops.wm.open_mainfile(filepath=CH + "/tiny_human_v3d.blend")
_ob = lambda n: bpy.data.objects[n]
foot = zmin_group([_ob('outfit_soles'), _ob('outfit_boots')])
_ob('TinyHuman_body.rig').data.pose_position = 'REST'
bpy.context.view_layer.update()
def _pts(o):
    oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh()
    P = [Vector(((oe.matrix_world @ v.co) / MM).to_tuple()) - Vector((0, 0, foot / MM)) for v in me.vertices]
    oe.to_mesh_clear(); return P
bpts = _pts(_ob('outfit_boots')); spts = _pts(_ob('outfit_soles'))
print("[D] horma botas z", round(min(p.z for p in bpts), 2), round(max(p.z for p in bpts), 2), "suela z", round(min(p.z for p in spts), 2), round(max(p.z for p in spts), 2))

# ---------- 1) base ----------
bpy.ops.wm.open_mainfile(filepath=SRC)
ob = lambda n: bpy.data.objects[n]
rig = ob('TinyHuman_body.rig')
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()
Mx = M()
C_COM = bpy.data.collections['ropa_comun']
body, coraza, mangas, tro, soles, rodete = ob('TinyHuman_body'), ob('v4_coraza'), ob('v4_mangas'), ob('outfit_trousers'), ob('outfit_soles'), ob('v4_rodete')
print("[D] suela escena z", round(zmin_group([soles]) / MM, 2))
for n in ['outfit_boots', 'v4_cinturon', 'v4_diagonal', 'v4_hebilla', 'v4_parche', 'v4_grapas', 'v4_geofono', 'v4_geofono_membrana', 'v4_geofono_tubo',
          'v4_geofono_oliva', 'v4_ataduras_mangas', 'v4_cana_botas', 'v4_rodilleras', 'v4_rodilleras_tiras', 'v4_hombrera', 'v4_hombrera_remaches']:
    bpy.data.objects.remove(ob(n), do_unlink=True)


def bpos(name, tail=False):
    pb = rig.pose.bones[name]
    return (rig.matrix_world @ (pb.tail if tail else pb.head)) / MM


def csmooth(a, passes=3):
    n = len(a)
    for _ in range(passes):
        a = [(a[k - 1] + 2 * a[k] + a[(k + 1) % n]) / 4 for k in range(n)]
    return a


def sstep(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)


# ---------- 2) bufanda: abierta por el lado izquierdo (+X), mas baja hacia esa abertura, con costillas de punto ----------
CX, CY = 0.3, 0.8
def ang_of(x, y): return math.degrees(math.atan2(x - CX, -(y - CY)))
def angd(a, b): return abs(((a - b + 180) % 360) - 180)

def relax_boundary(bm, iters=60):
    bm.verts.ensure_lookup_table()
    bnd = [v for v in bm.verts if v.is_boundary]
    ring1 = set()
    for v in bnd:
        for e in v.link_edges: ring1.add(e.other_vert(v))
    ring1 -= set(bnd)
    for it in range(iters):
        new = {}
        for v in bnd:
            nb = [e.other_vert(v) for e in v.link_edges if e.is_boundary]
            if len(nb) >= 2: new[v] = sum((n.co for n in nb), Vector()) / len(nb)
        for v in ring1:
            nb = [e.other_vert(v) for e in v.link_edges]
            new[v] = sum((n.co for n in nb), Vector()) / len(nb)
        lam = 0.5 if it % 2 == 0 else -0.53
        for v, p in new.items():
            v.co = v.co.lerp(p, lam if v.is_boundary else lam * 0.7)

bm = bmesh.new(); bm.from_mesh(rodete.data); bm.faces.ensure_lookup_table()
OPEN_C, OPEN_H = 90.0, 44.0
dele = [f for f in bm.faces if angd(ang_of(f.calc_center_median().x / MM, f.calc_center_median().y / MM), OPEN_C) < OPEN_H]
bmesh.ops.delete(bm, geom=dele, context='FACES')
for _ in range(4):
    bm.faces.ensure_lookup_table()
    bad = [f for f in bm.faces if sum(1 for e in f.edges if e.is_boundary) >= 2]
    if not bad: break
    bmesh.ops.delete(bm, geom=bad, context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
# caida suave hacia la abertura
for v in bm.verts:
    a = ang_of(v.co.x / MM, v.co.y / MM)
    w = sstep(1 - (angd(a, OPEN_C) - OPEN_H) / 60.0)
    v.co.z -= 0.9 * w * MM
relax_boundary(bm, 60)
bm.normal_update()
for v in bm.verts:
    a = ang_of(v.co.x / MM, v.co.y / MM)
    v.co += v.normal * (0.13 * MM * math.sin(math.radians(a) * 19))
bm.normal_update()
bm.to_mesh(rodete.data); bm.free()
print("[D] bufanda caras", len(rodete.data.polygons))
bpy.context.view_layer.update()

# ---------- 3) arboles de ajuste ----------
G_TORSO = {'pelvis', 'spine_01', 'spine_02', 'spine_03', 'clavicle_l', 'clavicle_r', 'neck_01', 'thigh_l', 'thigh_r'}
bmb = bmesh.new(); bmb.from_mesh(body.data); bmb.faces.ensure_lookup_table()
dom = []
for v in body.data.vertices:
    b = max(v.groups, key=lambda g: g.weight) if len(v.groups) else None
    dom.append(body.vertex_groups[b.group].name if b else '')
bmb.verts.ensure_lookup_table()
bmesh.ops.delete(bmb, geom=[f for f in bmb.faces if not all(dom[v.index] in G_TORSO for v in f.verts)], context='FACES')
bmb.transform(body.matrix_world)
bmb.verts.ensure_lookup_table()
bmesh.ops.triangulate(bmb, faces=bmb.faces)
T_BODYT = BVHTree.FromBMesh(bmb)
T_T0, _ = bvh_of([coraza, tro])
def ray_union(c0, d):
    best = None
    for T in (T_BODYT, T_T0):
        dist, pt = ray(T, c0 + d * 40, -d, 60)
        if dist is not None and 0 < 40 - dist < 16:
            r = 40 - dist
            best = r if best is None else max(best, r)
    return best

NT = 96
ZS = list(range(40, 85))
grid = []
for z in ZS:
    row = []
    for k in range(NT):
        th = 2 * math.pi * k / NT
        d = Vector((math.sin(th), -math.cos(th), 0))
        row.append(ray_union(Vector((0.0, 0.3, z)), d))
    grid.append(row)
# rellenar huecos por interpolacion periodica en theta, luego en z
for r_, row in enumerate(grid):
    idx = [k for k, v in enumerate(row) if v is not None]
    if not idx: continue
    for k in range(NT):
        if row[k] is None:
            lo = max((i for i in idx if i < k), default=idx[-1] - NT); hi = min((i for i in idx if i > k), default=idx[0] + NT)
            t = (k - lo) / (hi - lo)
            row[k] = row[lo % NT] * (1 - t) + row[hi % NT] * t
for k in range(NT):
    col = [grid[r_][k] for r_ in range(len(ZS))]
    idx = [i for i, v in enumerate(col) if v is not None]
    for i in range(len(ZS)):
        if col[i] is None and idx:
            lo = max((j for j in idx if j < i), default=None); hi = min((j for j in idx if j > i), default=None)
            if lo is None: col[i] = col[hi]
            elif hi is None: col[i] = col[lo]
            else: col[i] = col[lo] + (col[hi] - col[lo]) * (i - lo) / (hi - lo)
    for i in range(len(ZS)): grid[i][k] = col[i]
grid = [csmooth(row, 3) for row in grid]
def rho(th, z):
    z = min(max(z, ZS[0]), ZS[-1] - 0.001); i = int(z - ZS[0]); t = z - ZS[0] - i
    f = (th % (2 * math.pi)) / (2 * math.pi) * NT; k = int(f) % NT; u = f - int(f)
    def at(r_): return grid[r_][k] * (1 - u) + grid[r_][(k + 1) % NT] * u
    return at(i) * (1 - t) + at(i + 1) * t
print("[D] rho z48.5", [round(rho(math.radians(a), 48.5), 1) for a in (0, 45, 90, 135, 180, 270)], "z62", [round(rho(math.radians(a), 62), 1) for a in (0, 45, 90, 135, 180, 270)])

def strap(bm, pts, nrms, w, t, c=0.3, closed=True):
    prof = [(-w / 2 + c, -t / 2), (w / 2 - c, -t / 2), (w / 2, -t / 2 + c), (w / 2, t / 2 - c), (w / 2 - c, t / 2), (-w / 2 + c, t / 2), (-w / 2, t / 2 - c), (-w / 2, -t / 2 + c)]
    n = len(pts); rings = []
    for i, p in enumerate(pts):
        tg = (Vector(pts[(i + 1) % n]) - Vector(pts[(i - 1) % n])).normalized()
        nr = Vector(nrms[i]); nr = (nr - tg * nr.dot(tg)).normalized()
        sd = tg.cross(nr).normalized(); p = Vector(p)
        rings.append([bm.verts.new(p + sd * a + nr * b) for a, b in prof])
    for i in range(n):
        A = rings[i]; B = rings[(i + 1) % n]
        for k in range(8): bm.faces.new((A[k], A[(k + 1) % 8], B[(k + 1) % 8], B[k]))

# ---------- 4) cinturon, diagonal, hebilla ----------
NB = 64
rb = csmooth([max(rho(2 * math.pi * k / NB, z) for z in (44.5, 46.5, 48.5, 50.5, 52.5)) for k in range(NB)], 4)
def rb_at(th):
    f = (th % (2 * math.pi)) / (2 * math.pi) * NB; k = int(f) % NB; u = f - int(f)
    return rb[k] * (1 - u) + rb[(k + 1) % NB] * u
def cpt(th, r, z): return Vector((0.0 + math.sin(th) * r, 0.3 - math.cos(th) * r, z)), Vector((math.sin(th), -math.cos(th), 0))
bm = bmesh.new(); pts, nr_ = [], []
for k in range(NB):
    th = 2 * math.pi * k / NB; p, d = cpt(th, rb[k] + 0.6, 48.5); pts.append(p); nr_.append(d)
strap(bm, pts, nr_, 8.0, 1.0, 0.3)
new_obj('v4_cinturon', bm, Mx['leather'], C_COM)

bm = bmesh.new(); pts, nr_ = [], []
ND = 80; Z0, KZ = 62.0, 1.3
zsd, rsd = [], []
for k in range(ND):
    th = 2 * math.pi * k / ND; z = Z0
    for _ in range(5):
        x = math.sin(th) * rho(th, z); z = Z0 - KZ * x
    r = rho(th, z) + 0.55
    t = sstep((56.5 - z) / 4.0)
    need = rb_at(th) + 1.65
    r = r * (1 - t) + max(r, need) * t
    zsd.append(z); rsd.append(r)
rsd = csmooth(rsd, 3); zsd = csmooth(zsd, 2)
for k in range(ND):
    th = 2 * math.pi * k / ND; p, d = cpt(th, rsd[k], zsd[k]); pts.append(p); nr_.append(d)
strap(bm, pts, nr_, 8.0, 1.0, 0.3)
new_obj('v4_diagonal', bm, Mx['leather'], C_COM)
print("[D] diagonal z", round(min(zsd), 1), round(max(zsd), 1))

# hebilla unica: marco 10x8 redondeado curvado sobre el cinturon + una lengueta
R0 = rb_at(0.0)
def cyl(x, z, off):
    a = x / (R0 + off); return Vector((math.sin(a) * (R0 + off), 0.3 - math.cos(a) * (R0 + off), 48.5 + z))
def rrect(a, b, r, k=5):
    out = []
    for cxs, czs, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(k + 1):
            t = math.radians(a0 + 90.0 * i / k)
            out.append(((a - r) * cxs + r * math.cos(t), (b - r) * czs + r * math.sin(t)))
    return out
OB_, OF_ = 0.95, 2.3
Co = rrect(5.0, 4.0, 1.4); Ci = rrect(3.7, 2.7, 0.7)
bm = bmesh.new(); n = len(Co)
oB = [bm.verts.new(cyl(x, z, OB_)) for x, z in Co]; oF = [bm.verts.new(cyl(x, z, OF_)) for x, z in Co]
iB = [bm.verts.new(cyl(x, z, OB_)) for x, z in Ci]; iF = [bm.verts.new(cyl(x, z, OF_)) for x, z in Ci]
for i in range(n):
    j = (i + 1) % n
    bm.faces.new((oF[i], oF[j], iF[j], iF[i])); bm.faces.new((oB[j], oB[i], iB[i], iB[j]))
    bm.faces.new((oB[i], oB[j], oF[j], oF[i])); bm.faces.new((iB[j], iB[i], iF[i], iF[j]))
tp, tn = [], []
for x in (-3.9, -2.5, -1.1, 0.3, 1.7):
    p = cyl(x, 0.0, OF_ + 0.15); tp.append(p); tn.append(Vector((p.x, p.y - 0.3, 0)).normalized())
ribbon(bm, tp, tn, 0.9, 0.7, closed=False)
new_obj('v4_hebilla', bm, Mx['steel'], C_COM)

# ---------- 5) parche, grapas, geofono, tubo ----------
T_COR, _ = bvh_of([coraza])
th = -math.radians(55); z = 62.0
d = Vector((math.sin(th), -math.cos(th), 0))
dist, hit, nrm_h = ray_n(T_COR, Vector((0, 0.3, z)) + d * 40, -d, 60)
p = Vector(hit); n = Vector(nrm_h).normalized()
bm = bmesh.new()
revolve(bm, [(0, 0), (6.0, 0), (6.0, 0.7), (5.3, 0.9), (0, 0.9)], p + n * 0.1, n, seg=28)
new_obj('v4_parche', bm, Mx['rubber_patch'], C_COM)
fr = frame_from(n, (0, 0, 1)); bm = bmesh.new()
for i in range(4):
    box(bm, p + n * 1.15 + fr @ Vector((0.0, (i - 1.5) * 2.5, 0)), (10, 1.0, 0.6), fr)
new_obj('v4_grapas', bm, Mx['steel'], C_COM, smooth=False)

thg = math.radians(28); dg_ = Vector((math.sin(thg), -math.cos(thg), 0))
dist, hit, nrm_h = ray_n(T_COR, Vector((0, 0.3, 67.5)) + dg_ * 40, -dg_, 60)
pg = Vector(hit); ng = Vector(nrm_h).normalized()
bm = bmesh.new(); revolve(bm, [(0, 0), (5.0, 0), (5.0, 3.0), (0, 3.0)], pg + ng * 0.2, ng, seg=28)
new_obj('v4_geofono', bm, Mx['steel'], C_COM)
bm = bmesh.new(); revolve(bm, [(0, 3.0), (4.0, 3.0), (4.0, 3.5), (0, 3.5)], pg + ng * 0.2, ng, seg=24)
new_obj('v4_geofono_membrana', bm, Mx['membrane'], C_COM)

def catmull(P, sub=6):
    out = []; P = [Vector(p) for p in P]; Q = [P[0]] + P + [P[-1]]
    for i in range(1, len(Q) - 2):
        p0, p1, p2, p3 = Q[i - 1], Q[i], Q[i + 1], Q[i + 2]
        for s in range(sub):
            t = s / sub
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-1]); return out

T_ALL, _ = bvh_of([body, coraza, rodete, ob('beard_strands'), mangas])
ear = Vector((-6, 0.5, 90.5))
dist, hit, _n = ray_n(T_ALL, Vector((-30, 0.5, 90.5)), Vector((1, 0, 0)), 40)
if hit is not None: ear = Vector(hit)
ax_neck = (0.0, -0.3, 0)
ctrl = [pg + ng * 1.0 + Vector((0, 0, 4.5)), Vector((2.0, -9.2, 76.5)), Vector((0.0, -7.5, 82.8)), Vector((-3.6, -6.0, 87.0)), ear + Vector((-0.6, -0.6, 0.0))]
ctrl = [push_out(T_ALL, q, ax_neck, 0.9) if 0 < i < 4 else q for i, q in enumerate(ctrl)]
bm = bmesh.new(); tube(bm, catmull(ctrl), 0.6, seg=6)
new_obj('v4_geofono_tubo', bm, Mx['rubber'], C_COM)
bm = bmesh.new(); revolve(bm, [(0, 0), (1.4, 0), (1.4, 1.0), (0, 1.0)], ear + Vector((-0.5, 0, 0)), Vector((-1, 0, 0)), seg=12)
new_obj('v4_geofono_oliva', bm, Mx['steel'], C_COM)

# ---------- 6) bandas suaves (radios suavizados en el anillo: sin dientes) ----------
def band(bm, tree, c, axis, off, r, n=36, seg=6, ellip=1.0, r0=14.0, passes=5):
    axis, dirs = circ_dirs(axis, n); c = Vector(c); rr = []; last = 4.0
    for dv in dirs:
        dist, pt = ray(tree, c + dv * r0, -dv, r0 + 20)
        last = (r0 - dist) if dist is not None else last; rr.append(last)
    rr = csmooth(rr, passes)
    rings = [[bm.verts.new(c + dirs[k] * (rr[k] + off + math.cos(2 * math.pi * j / seg) * r) + axis * math.sin(2 * math.pi * j / seg) * r * ellip) for j in range(seg)] for k in range(n)]
    for k in range(n):
        A = rings[k]; B = rings[(k + 1) % n]
        for j in range(seg): bm.faces.new((A[j], A[(j + 1) % seg], B[(j + 1) % seg], B[j]))

T_SLV, _ = bvh_of([mangas])
bm = bmesh.new()
for s in ('l', 'r'):
    for bn, t in (('upperarm_' + s, 0.9), ('lowerarm_' + s, 0.88)):
        h, tl = bpos(bn), bpos(bn, True)
        band(bm, T_SLV, h + (tl - h) * t, tl - h, 0.4, 0.5, n=24, seg=5, ellip=1.4, r0=12)
new_obj('v4_ataduras_mangas', bm, Mx['linen'], C_COM)

# ---------- 7) botas: loft de cuero unico sobre la horma, sin parches ni escalones ----------
def hull2d(P):
    P = sorted(set((round(q[0], 4), round(q[1], 4)) for q in P))
    if len(P) < 3: return P
    def cr(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo = []
    for q in P:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], q) <= 0: lo.pop()
        lo.append(q)
    up = []
    for q in reversed(P):
        while len(up) >= 2 and cr(up[-2], up[-1], q) <= 0: up.pop()
        up.append(q)
    return lo[:-1] + up[:-1]

def rad_from_hull(H, c, a):
    dx, dy = math.cos(a), math.sin(a); best = 0.0
    for i in range(len(H)):
        p_, q_ = H[i], H[(i + 1) % len(H)]
        ex, ey = q_[0] - p_[0], q_[1] - p_[1]
        den = dx * ey - dy * ex
        if abs(den) < 1e-9: continue
        t = ((p_[0] - c[0]) * ey - (p_[1] - c[1]) * ex) / den
        u = ((p_[0] - c[0]) * dy - (p_[1] - c[1]) * dx) / den
        if t > 0 and -1e-6 <= u <= 1 + 1e-6: best = max(best, t)
    return best

FOOT_PTS = []
for v in body.data.vertices:
    if not len(v.groups): continue
    gn = [body.vertex_groups[g.group].name for g in v.groups if g.weight > 0.2]
    if any(('foot' in k or 'ball' in k or 'toe' in k) for k in gn):
        q = (body.matrix_world @ v.co) / MM
        if q.z < 7.0: FOOT_PTS.append(Vector(q))
print("[D] puntos pie", len(FOOT_PTS), "ymin", round(min(q.y for q in FOOT_PTS), 2) if FOOT_PTS else None, "bota ymin", round(min(q.y for q in bpts), 2))
NR, NL = 32, 14
bm_b = bmesh.new()
for sgn in (1, -1):
    P = [q for q in bpts if (q.x * sgn) > 0 and q.z < 11.5]
    P += [q for q in FOOT_PTS if (q.x * sgn) > 0]
    S = [(q.x, q.y) for q in spts if (q.x * sgn) > 0]
    Hs = hull2d(S); cs = (sum(q[0] for q in Hs) / len(Hs), sum(q[1] for q in Hs) / len(Hs))
    zs_top = max(q.z for q in spts if q.x * sgn > 0)
    z0, z1 = 0.2, max(q.z for q in P)
    Hf = hull2d([(q.x, q.y) for q in FOOT_PTS if q.x * sgn > 0])
    rings = []; last_Hb = None
    for k in range(NL):
        zl = z0 + (z1 - z0) * (k / (NL - 1))
        band_ = [(q.x, q.y) for q in P if q.z > (zl - 0.6 if zl > zs_top + 2.0 else -9.0)]
        Hb = hull2d(band_) if len(band_) >= 6 else None
        if Hb is None or len(Hb) < 3: Hb = last_Hb
        if Hb is None: continue
        last_Hb = Hb
        w = sstep((zl - zs_top + 0.9) / 1.1)
        chb = (sum(q[0] for q in Hb) / len(Hb), sum(q[1] for q in Hb) / len(Hb))
        cc = (cs[0] + (chb[0] - cs[0]) * w * 0.8, cs[1] + (chb[1] - cs[1]) * w * 0.8)
        fl = 1.0 + 0.8 * min(1.0, max(0.0, (zl - 5.0) / 5.7))
        R = []
        for j in range(NR):
            a = 2 * math.pi * j / NR
            rs = rad_from_hull(Hs, cc, a) - 0.3
            rb_ = (rad_from_hull(Hb, cc, a) + 0.4) * fl
            rb_ = rb_ if rb_ > 0.3 else rs * 0.3
            r = rs * (1 - w) + rb_ * w
            if zl < zs_top + 1.5: r = max(r, rad_from_hull(Hf, cc, a) + 0.15)
            R.append((cc[0] + math.cos(a) * r, cc[1] + math.sin(a) * r))
        rings.append((zl, R))
    for _ in range(6):
        for i in range(1, len(rings) - 1):
            Rn = [((rings[i - 1][1][j][0] + 2 * rings[i][1][j][0] + rings[i + 1][1][j][0]) / 4, (rings[i - 1][1][j][1] + 2 * rings[i][1][j][1] + rings[i + 1][1][j][1]) / 4) for j in range(NR)]
            rings[i] = (rings[i][0], Rn)
    vr = [[bm_b.verts.new((x, y, zl)) for x, y in R] for zl, R in rings]
    for i in range(len(vr) - 1):
        for j in range(NR):
            bm_b.faces.new((vr[i][j], vr[i][(j + 1) % NR], vr[i + 1][(j + 1) % NR], vr[i + 1][j]))
    for ring_, up in ((vr[0], False), (vr[-1], True)):
        cv = bm_b.verts.new(Vector((cs[0], cs[1], ring_[0].co.z)))
        for j in range(NR):
            bm_b.faces.new((ring_[j], ring_[(j + 1) % NR], cv) if up else (ring_[(j + 1) % NR], ring_[j], cv))
bmesh.ops.recalc_face_normals(bm_b, faces=bm_b.faces)
bmesh.ops.smooth_vert(bm_b, verts=list(bm_b.verts), factor=0.4, use_axis_x=True, use_axis_y=True, use_axis_z=True)
boots = new_obj('outfit_boots', bm_b, Mx['leather'], C_COM)
bpy.context.view_layer.update()

def leg_c(s):
    th_, kn, ft = bpos('thigh_' + s), bpos('calf_' + s), bpos('foot_' + s)
    def f(z):
        a, b = (kn, ft) if z < kn.z else (th_, kn)
        t = (z - a.z) / (b.z - a.z) if abs(b.z - a.z) > 1e-6 else 0
        return a.lerp(b, t)
    return f

T_LEG, _ = bvh_of([tro])
def stack_smooth(bm, tree, cfun, zs, offs, thick, n=40, r0=12.0, passes=5):
    outer, inner = [], []
    for z, of in zip(zs, offs):
        c = Vector(cfun(z)); c.z = z
        axis, dirs = circ_dirs((0, 0, 1), n); rr = []; last = 4.0
        for dv in dirs:
            dist, pt = ray(tree, c + dv * r0, -dv, r0 + 20)
            last = (r0 - dist) if dist is not None else last; rr.append(last)
        rr = csmooth(rr, passes)
        outer.append([bm.verts.new(c + dirs[k] * (rr[k] + of)) for k in range(n)]); inner.append([bm.verts.new(c + dirs[k] * (rr[k] + of - thick)) for k in range(n)])
    for rs_ in (outer, inner):
        for i in range(len(zs) - 1):
            for k in range(n):
                k2 = (k + 1) % n; bm.faces.new((rs_[i][k], rs_[i][k2], rs_[i + 1][k2], rs_[i + 1][k]))
    for ring in (0, -1):
        for k in range(n):
            k2 = (k + 1) % n; bm.faces.new((outer[ring][k], outer[ring][k2], inner[ring][k2], inner[ring][k]))

bm = bmesh.new()
for s in ('l', 'r'):
    stack_smooth(bm, T_LEG, leg_c(s), [10.0, 12.0, 15.0, 18.5, 20.8, 21.6], [0.45, 0.5, 0.5, 0.55, 0.6, 0.7], 0.8, n=32)
cana = new_obj('v4_cana_botas', bm, Mx['rubber'], C_COM)
bpy.context.view_layer.update()
T_LEG2, _ = bvh_of([tro, cana])

# ---------- 8) rodilleras 12x13x2 y tiras ----------
def wrap_plate(bm, tree, cfun, zc, hh, uw, off, thick, nu=12, nv=10, r0=12.0):
    outer, inner = [], []
    for i in range(nv + 1):
        z = zc - hh / 2 + hh * i / nv
        c = Vector(cfun(z)); c.z = z
        dist, pt = ray(tree, c + Vector((0, -r0, 0)), Vector((0, 1, 0)), r0 + 20)
        rh = (r0 - dist) if dist is not None else 4.5
        ro, ri = [], []
        for j in range(nu + 1):
            u = -uw / 2 + uw * j / nu
            ph = u / max(rh, 2.0); dv = Vector((math.sin(ph), -math.cos(ph), 0))
            dd, pp = ray(tree, c + dv * r0, -dv, r0 + 20)
            rr = (r0 - dd) if dd is not None else rh
            uu, vv = 2 * u / uw, 2 * (z - zc) / hh
            tf = 0.18 + 0.82 * max(0.0, 1 - max(abs(uu), abs(vv)) ** 4) ** 0.5
            ro.append(bm.verts.new(c + dv * (rr + off + thick * tf))); ri.append(bm.verts.new(c + dv * (rr + off)))
        outer.append(ro); inner.append(ri)
    for i in range(nv):
        for j in range(nu):
            bm.faces.new((outer[i][j], outer[i][j + 1], outer[i + 1][j + 1], outer[i + 1][j]))
            bm.faces.new((inner[i][j], inner[i + 1][j], inner[i + 1][j + 1], inner[i][j + 1]))
    for i in range(nv):
        bm.faces.new((outer[i][0], outer[i + 1][0], inner[i + 1][0], inner[i][0]))
        bm.faces.new((outer[i][nu], inner[i][nu], inner[i + 1][nu], outer[i + 1][nu]))
    for j in range(nu):
        bm.faces.new((outer[0][j], inner[0][j], inner[0][j + 1], outer[0][j + 1]))
        bm.faces.new((outer[nv][j], outer[nv][j + 1], inner[nv][j + 1], inner[nv][j]))

bm = bmesh.new(); bs = bmesh.new()
ZC = 30.6
for s_ in ('l', 'r'):
    cf = leg_c(s_)
    wrap_plate(bm, T_LEG, cf, ZC, 13.0, 12.0, 0.2, 1.8)
    for zb in (21.8, ZC + 7.4):
        band(bs, T_LEG2, cf(zb), (0, 0, 1), 0.45, 0.45, n=28, seg=5, ellip=2.2, r0=12)
new_obj('v4_rodilleras', bm, Mx['rubber'], C_COM)
new_obj('v4_rodilleras_tiras', bs, Mx['leather'], C_COM)

# ---------- 9) hombrera derecha 14x11x1.5: placa lisa pegada al hombro ----------
T_SH, _ = bvh_of([body, mangas])
def sh_hit(x, y):
    dist, hit, nn = ray_n(T_SH, Vector((x, y, 115)), Vector((0, 0, -1)), 70)
    return (Vector(hit), Vector(nn)) if dist is not None else (None, None)
yc = bpos('upperarm_r').y
xs_, arc, prev = [], [0.0], None
xx = -7.5
while xx > -25:
    h_, _n = sh_hit(xx, yc)
    if h_ is None: break
    if prev is not None: arc.append(arc[-1] + (h_ - prev).length)
    xs_.append(xx); prev = h_; xx -= 0.25
def x_at_arc(s):
    for i in range(1, len(arc)):
        if arc[i] >= s: return xs_[i - 1] + (xs_[i] - xs_[i - 1]) * (s - arc[i - 1]) / max(arc[i] - arc[i - 1], 1e-6)
    return xs_[-1]
NU = NV = 12
DV = [[None] * (NV + 1) for _ in range(NU + 1)]
P_ =[[None] * (NV + 1) for _ in range(NU + 1)]; UV = [[None] * (NV + 1) for _ in range(NU + 1)]
for i in range(NU + 1):
    for j in range(NV + 1):
        u = 2 * i / NU - 1; v = 2 * j / NV - 1
        m = max(abs(u), abs(v)); q = (abs(u) ** 4 + abs(v) ** 4) ** 0.25
        k = m / q if q > 1e-9 else 1.0
        uu, vv = u * k, v * k
        x_ = x_at_arc(7.0 + 5.33 * uu)
        tz = sh_hit(x_, yc)[0].z
        psi = 4.1 * vv / 4.6
        dv = Vector((0, math.sin(psi), math.cos(psi)))
        c_ = Vector((x_, yc, tz - 4.6))
        dist, hit, nn = ray_n(T_SH, c_ + dv * 16, -dv, 24)
        if dist is None: dist, hit, nn = ray_n(T_SH, c_ + dv * 16, -dv, 40)
        P_[i][j] = Vector(hit); UV[i][j] = (uu, vv); DV[i][j] = dv
print("[D] hombrera yc", round(yc, 2), "x", round(xs_[0], 2), round(xs_[-1], 2), "arco", round(arc[-1], 2), "huecos", sum(1 for r_ in P_ for q in r_ if q is None))
bm = bmesh.new(); OFF, TH = 0.12, 1.5
inn_, out_ = [[None] * (NV + 1) for _ in range(NU + 1)], [[None] * (NV + 1) for _ in range(NU + 1)]
for i in range(NU + 1):
    for j in range(NV + 1):
        a = P_[min(i + 1, NU)][j] - P_[max(i - 1, 0)][j]; b = P_[i][min(j + 1, NV)] - P_[i][max(j - 1, 0)]
        nn = a.cross(b).normalized()
        if nn.dot(DV[i][j]) < 0: nn = -nn
        uu, vv = UV[i][j]
        tf = 0.2 + 0.8 * max(0.0, 1 - max(abs(uu), abs(vv)) ** 4) ** 0.5
        inn_[i][j] = bm.verts.new(P_[i][j] + nn * OFF); out_[i][j] = bm.verts.new(P_[i][j] + nn * (OFF + TH * tf))
for i in range(NU):
    for j in range(NV):
        bm.faces.new((out_[i][j], out_[i + 1][j], out_[i + 1][j + 1], out_[i][j + 1])); bm.faces.new((inn_[i][j], inn_[i][j + 1], inn_[i + 1][j + 1], inn_[i + 1][j]))
for i in range(NU):
    for (a_, b_) in (((i, 0), (i + 1, 0)), ((i + 1, NV), (i, NV))):
        bm.faces.new((out_[a_[0]][a_[1]], out_[b_[0]][b_[1]], inn_[b_[0]][b_[1]], inn_[a_[0]][a_[1]]))
for j in range(NV):
    for (a_, b_) in (((NU, j), (NU, j + 1)), ((0, j + 1), (0, j))):
        bm.faces.new((out_[a_[0]][a_[1]], out_[b_[0]][b_[1]], inn_[b_[0]][b_[1]], inn_[a_[0]][a_[1]]))
hom = new_obj('v4_hombrera', bm, Mx['leather'], C_COM)
bpy.context.view_layer.update()
T_H, _ = bvh_of([hom])
bm = bmesh.new()
for (fu, fv) in ((-0.45, -0.55), (-0.45, 0.55), (0.45, -0.55), (0.45, 0.55)):
    x = x_at_arc(7.0 + 5.33 * fu); y = yc + 4.1 * fv
    dist, hit, nn = ray_n(T_H, Vector((x, y, 115)), Vector((0, 0, -1)), 70)
    if dist is not None:
        nn = Vector(nn).normalized()
        if nn.z < 0: nn = -nn
        revolve(bm, [(0.01, 0), (0.55, 0), (0.45, 0.45), (0.01, 0.6)], Vector(hit) - nn * 0.05, nn, seg=8)
new_obj('v4_hombrera_remaches', bm, Mx['brass'], C_COM)

# ---------- 10) skin por vertice mas cercano ----------
def skin(o, srcs):
    kd = []; ent = []
    for s in srcs:
        for v in s.data.vertices:
            ent.append((s, v))
    tree = KDTree(len(ent))
    for i, (s, v) in enumerate(ent): tree.insert(s.matrix_world @ v.co, i)
    tree.balance()
    vg = {}
    for v in o.data.vertices:
        co = o.matrix_world @ v.co
        _, i, _ = tree.find(co)
        s, sv = ent[i]
        for g in sv.groups:
            nm = s.vertex_groups[g.group].name
            if nm not in vg: vg[nm] = o.vertex_groups.new(name=nm)
            vg[nm].add([v.index], g.weight, 'REPLACE')
    for m in list(o.modifiers):
        if m.type == 'ARMATURE': o.modifiers.remove(m)
    m = o.modifiers.new('Armature', 'ARMATURE'); m.object = rig
    o.modifiers.move(m, 0) if len(o.modifiers) > 1 else None

SK = {'v4_cinturon': [coraza, tro], 'v4_diagonal': [coraza], 'v4_hebilla': [coraza, tro], 'v4_parche': [coraza], 'v4_grapas': [coraza], 'v4_geofono': [coraza],
      'v4_geofono_membrana': [coraza], 'v4_geofono_tubo': [coraza, body], 'v4_geofono_oliva': [body], 'v4_ataduras_mangas': [mangas],
      'v4_cana_botas': [tro], 'v4_rodilleras': [tro], 'v4_rodilleras_tiras': [tro], 'v4_hombrera': [mangas, coraza], 'v4_hombrera_remaches': [mangas, coraza],
      'outfit_boots': [body]}
for n, srcs in SK.items():
    skin(ob(n), srcs)
for n in ('v4_coraza', 'v4_rodete', 'v4_mangas', 'outfit_trousers', 'outfit_soles', 'equip_winch', 'equip_thread'):
    assert any(m.type == 'ARMATURE' for m in ob(n).modifiers), n

# ---------- 11) limpieza de mallas y guardado ----------
for n in list(SK) + ['v4_rodete']:
    o = ob(n); bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.00001 * 0.05)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.normal_update(); bm.to_mesh(o.data); bm.free()
rig.data.pose_position = 'POSE'
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("[D] guardado", OUT)
