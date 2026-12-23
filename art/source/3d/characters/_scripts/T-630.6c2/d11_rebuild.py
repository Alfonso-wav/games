# T-630.6c2 d11: reconstruye correaje, hombrera, parche, grapas, geofono, rodilleras, tiras, canas, ataduras y bufanda con menos triangulos,
# materiales con los HEX del brief. Parte de C:/tmp/c2/trim.blend (salida de d10_trim.py). Guarda tiny_human_v4_common.blend en POSE.
import sys, os, json, math
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c1")
from rlib import *
from mathutils.kdtree import KDTree
OUT = CH + "/tiny_human_v4_common.blend"
bpy.ops.wm.open_mainfile(filepath="C:/tmp/c2/trim.blend")
ob = lambda n: bpy.data.objects[n]
rig = ob('TinyHuman_body.rig'); rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
C_COM = bpy.data.collections['ropa_comun']
body, coraza, mangas, tro, soles, rodete, boots = ob('TinyHuman_body'), ob('v4_coraza'), ob('v4_mangas'), ob('outfit_trousers'), ob('outfit_soles'), ob('v4_rodete'), ob('outfit_boots')

# ---------- materiales del brief ----------
def sm(hexv, r, metal=0.0, name=None): return mat(hexv, r, metal, None, name)
LEATHER = sm('#3D3029', 0.62, 0.0, 'c2_cuero')
RUBBER = sm('#232425', 0.72, 0.0, 'c2_goma')
STEEL = sm('#6E7072', 0.5, 0.6, 'c2_acero')
WOOL = sm('#3F454B', 0.97, 0.0, 'c2_lana')
LINEN = sm('#9C9378', 0.9, 0.0, 'c2_lino')
BRASS = sm('#8A6A3A', 0.45, 0.8, 'c2_laton')
CANVAS = bpy.data.materials.new('c2_lona'); CANVAS.use_nodes = True
_nt = CANVAS.node_tree; _b = _nt.nodes['Principled BSDF']; _b.inputs['Roughness'].default_value = 0.93
_at = _nt.nodes.new('ShaderNodeAttribute'); _at.attribute_name = 'fold'; _at.attribute_type = 'GEOMETRY'
_mx = _nt.nodes.new('ShaderNodeMixRGB'); _mx.inputs['Color1'].default_value = hexc('#5A5344'); _mx.inputs['Color2'].default_value = hexc('#7A6A58')
_ml = _nt.nodes.new('ShaderNodeMath'); _ml.operation = 'MULTIPLY'; _ml.inputs[1].default_value = 0.5
_nt.links.new(_at.outputs['Fac'], _ml.inputs[0]); _nt.links.new(_ml.outputs['Value'], _mx.inputs['Fac']); _nt.links.new(_mx.outputs['Color'], _b.inputs['Base Color'])
def setmat(o, m):
    for s in o.material_slots: s.material = m

def eval_tris(o):
    oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); me.calc_loop_triangles(); t = len(me.loop_triangles); oe.to_mesh_clear(); return t
def base_tris(me):
    me.calc_loop_triangles(); return len(me.loop_triangles)
def decimate(o, target_eval):
    bt = base_tris(o.data); et = eval_tris(o); target_base = target_eval * bt / et
    if bt <= target_base: return
    tmp = o.copy()
    for c in o.users_collection: c.objects.link(tmp)
    for m in list(tmp.modifiers): tmp.modifiers.remove(m)
    dm = tmp.modifiers.new('dec', 'DECIMATE'); dm.decimate_type = 'COLLAPSE'; dm.use_collapse_triangulate = False
    lo, hi, best, bd = 0.02, 1.0, None, 1e18
    for i in range(10):
        r = (lo + hi) / 2; dm.ratio = r; bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        t = base_tris(me); d = abs(t - target_base)
        if d < bd:
            if best: bpy.data.meshes.remove(best)
            best, bd = me, d
        else: bpy.data.meshes.remove(me)
        if t > target_base: hi = r
        else: lo = r
    old = o.data; nm = old.name
    bpy.data.objects.remove(tmp, do_unlink=True)
    o.data = best; bpy.data.meshes.remove(old); best.name = nm
    for p in best.polygons: p.use_smooth = True
    print("[D] decimado", o.name, "eval", et, "->", eval_tris(o), flush=True)

for n in ['v4_cinturon', 'v4_diagonal', 'v4_hebilla', 'v4_parche', 'v4_grapas', 'v4_geofono', 'v4_geofono_membrana', 'v4_geofono_tubo', 'v4_geofono_oliva',
          'v4_ataduras_mangas', 'v4_cana_botas', 'v4_rodilleras', 'v4_rodilleras_tiras', 'v4_hombrera', 'v4_hombrera_remaches']:
    bpy.data.objects.remove(ob(n), do_unlink=True)

def bpos(name, tail=False):
    pb = rig.pose.bones[name]; return (rig.matrix_world @ (pb.tail if tail else pb.head)) / MM
def csmooth(a, passes=3):
    n = len(a)
    for _ in range(passes): a = [(a[k - 1] + 2 * a[k] + a[(k + 1) % n]) / 4 for k in range(n)]
    return a
def sstep(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)

# ---------- 1) bufanda: lana #3F454B, pliegues grandes y blandos, alto 6, abierta por la izquierda ----------
CX, CY = 0.3, 0.8
def ang_of(x, y): return math.degrees(math.atan2(x - CX, -(y - CY)))
decimate(rodete, 1100)
bm = bmesh.new(); bm.from_mesh(rodete.data); bm.normal_update()
for v in bm.verts:
    a = math.radians(ang_of(v.co.x / MM, v.co.y / MM)); z = v.co.z / MM
    d = 0.55 * math.sin(a * 9 + (z - 84) * 0.9) + 0.25 * math.sin(a * 17 - z * 1.7) + 0.14 * math.sin(a * 5 + z * 0.4)
    v.co += v.normal * (d * MM)
bm.to_mesh(rodete.data); bm.free()
def zrange(o):
    dg = bpy.context.evaluated_depsgraph_get(); oe = o.evaluated_get(dg); me = oe.to_mesh()
    zz = [(oe.matrix_world @ v.co).z / MM for v in me.vertices]; oe.to_mesh_clear(); return min(zz), max(zz)
for it in range(4):
    a0, a1 = zrange(rodete); h = a1 - a0
    if abs(h - 6.0) < 0.08: break
    zc = (a0 + a1) / 2; s = 6.0 / h
    for v in rodete.data.vertices: v.co.z = (zc + (v.co.z / MM - zc) * s) * MM
    rodete.data.update(); bpy.context.view_layer.update()
a0, a1 = zrange(rodete); print("[D] rodete z", round(a0, 2), round(a1, 2), "alto", round(a1 - a0, 2), flush=True)
setmat(rodete, WOOL)

# ---------- 2) arboles de ajuste ----------
G_TORSO = {'pelvis', 'spine_01', 'spine_02', 'spine_03', 'clavicle_l', 'clavicle_r', 'neck_01', 'thigh_l', 'thigh_r'}
bmb = bmesh.new(); bmb.from_mesh(body.data); bmb.faces.ensure_lookup_table()
dom = []
for v in body.data.vertices:
    b = max(v.groups, key=lambda g: g.weight) if len(v.groups) else None
    dom.append(body.vertex_groups[b.group].name if b else '')
bmb.verts.ensure_lookup_table()
bmesh.ops.delete(bmb, geom=[f for f in bmb.faces if not all(dom[v.index] in G_TORSO for v in f.verts)], context='FACES')
bmb.transform(body.matrix_world); bmb.verts.ensure_lookup_table(); bmesh.ops.triangulate(bmb, faces=bmb.faces)
T_BODYT = BVHTree.FromBMesh(bmb)
T_T0, _ = bvh_of([coraza, tro])
def ray_union(c0, d):
    best = None
    for T in (T_BODYT, T_T0):
        dist, pt = ray(T, c0 + d * 40, -d, 60)
        if dist is not None and 0 < 40 - dist < 16:
            r = 40 - dist; best = r if best is None else max(best, r)
    return best
NT = 96; ZS = list(range(40, 85)); grid = []
for z in ZS:
    row = []
    for k in range(NT):
        th = 2 * math.pi * k / NT; d = Vector((math.sin(th), -math.cos(th), 0))
        row.append(ray_union(Vector((0.0, 0.3, z)), d))
    grid.append(row)
for r_, row in enumerate(grid):
    idx = [k for k, v in enumerate(row) if v is not None]
    if not idx: continue
    for k in range(NT):
        if row[k] is None:
            lo = max((i for i in idx if i < k), default=idx[-1] - NT); hi = min((i for i in idx if i > k), default=idx[0] + NT)
            t = (k - lo) / (hi - lo); row[k] = row[lo % NT] * (1 - t) + row[hi % NT] * t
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

def strap(bm, pts, nrms, w, t):
    prof = [(-w / 2, -t / 2), (w / 2, -t / 2), (w / 2, t / 2), (-w / 2, t / 2)]
    n = len(pts); rings = []
    for i, p in enumerate(pts):
        tg = (Vector(pts[(i + 1) % n]) - Vector(pts[(i - 1) % n])).normalized()
        nr = Vector(nrms[i]); nr = (nr - tg * nr.dot(tg)).normalized(); sd = tg.cross(nr).normalized(); p = Vector(p)
        rings.append([bm.verts.new(p + sd * a + nr * b) for a, b in prof])
    for i in range(n):
        A = rings[i]; B = rings[(i + 1) % n]
        for k in range(4): bm.faces.new((A[k], A[(k + 1) % 4], B[(k + 1) % 4], B[k]))

# ---------- 3) cinturon, diagonal, hebilla ----------
NB = 28
rb = csmooth([max(rho(2 * math.pi * k / NB, z) for z in (44.5, 46.5, 48.5, 50.5, 52.5)) for k in range(NB)], 3)
def rb_at(th):
    f = (th % (2 * math.pi)) / (2 * math.pi) * NB; k = int(f) % NB; u = f - int(f)
    return rb[k] * (1 - u) + rb[(k + 1) % NB] * u
def cpt(th, r, z): return Vector((math.sin(th) * r, 0.3 - math.cos(th) * r, z)), Vector((math.sin(th), -math.cos(th), 0))
bm = bmesh.new(); pts, nr_ = [], []
for k in range(NB):
    th = 2 * math.pi * k / NB; p, d = cpt(th, rb[k] + 0.6, 48.5); pts.append(p); nr_.append(d)
strap(bm, pts, nr_, 8.0, 1.0); new_obj('v4_cinturon', bm, LEATHER, C_COM)
bm = bmesh.new(); pts, nr_ = [], []; ND = 28; Z0, KZ = 62.0, 1.3; zsd, rsd = [], []
for k in range(ND):
    th = 2 * math.pi * k / ND; z = Z0
    for _ in range(5):
        x = math.sin(th) * rho(th, z); z = Z0 - KZ * x
    r = rho(th, z) + 0.55; t = sstep((56.5 - z) / 4.0); need = rb_at(th) + 1.65
    r = r * (1 - t) + max(r, need) * t; zsd.append(z); rsd.append(r)
rsd = csmooth(rsd, 2); zsd = csmooth(zsd, 1)
for k in range(ND):
    th = 2 * math.pi * k / ND; p, d = cpt(th, rsd[k], zsd[k]); pts.append(p); nr_.append(d)
strap(bm, pts, nr_, 8.0, 1.0); new_obj('v4_diagonal', bm, LEATHER, C_COM)

R0 = rb_at(0.0); OB_, OF_ = 0.95, 2.3
def cyl(x, z, off):
    a = x / (R0 + OF_); return Vector((math.sin(a) * (R0 + off), 0.3 - math.cos(a) * (R0 + off), 48.5 + z))
def rrect(a, b, r, k=2):
    out = []
    for cxs, czs, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(k + 1):
            t = math.radians(a0 + 90.0 * i / k); out.append(((a - r) * cxs + r * math.cos(t), (b - r) * czs + r * math.sin(t)))
    return out
Co = rrect(5.0, 4.0, 1.4); Ci = rrect(3.7, 2.7, 0.7)
bm = bmesh.new(); n = len(Co)
oB = [bm.verts.new(cyl(x, z, OB_)) for x, z in Co]; oF = [bm.verts.new(cyl(x, z, OF_)) for x, z in Co]
iB = [bm.verts.new(cyl(x, z, OB_)) for x, z in Ci]; iF = [bm.verts.new(cyl(x, z, OF_)) for x, z in Ci]
for i in range(n):
    j = (i + 1) % n
    bm.faces.new((oF[i], oF[j], iF[j], iF[i])); bm.faces.new((oB[j], oB[i], iB[i], iB[j]))
    bm.faces.new((oB[i], oB[j], oF[j], oF[i])); bm.faces.new((iB[j], iB[i], iF[i], iF[j]))
tp, tn = [], []
for x in (-3.4, -0.9, 1.6):
    p = cyl(x, 0.0, OF_ + 0.15); tp.append(p); tn.append(Vector((p.x, p.y - 0.3, 0)).normalized())
ribbon(bm, tp, tn, 0.9, 0.7, closed=False)
new_obj('v4_hebilla', bm, STEEL, C_COM)

# ---------- 4) parche (Ø12), grapas que muerden la goma, geofono, tubo ----------
T_COR, _ = bvh_of([coraza])
th = -math.radians(55); z = 62.0; d = Vector((math.sin(th), -math.cos(th), 0))
dist, hit, nrm_h = ray_n(T_COR, Vector((0, 0.3, z)) + d * 40, -d, 60)
p = Vector(hit); n = Vector(nrm_h).normalized()
bm = bmesh.new(); revolve(bm, [(6.0, 0), (6.0, 0.7), (5.3, 0.9), (0, 0.9)], p + n * 0.1, n, seg=16)
new_obj('v4_parche', bm, RUBBER, C_COM)
fr = frame_from(n, (0, 0, 1)); bm = bmesh.new()
for i, ang in enumerate((2.0, -3.0, 1.5, -2.5)):
    L = (i - 1.5) * 1.8; ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    pts = [p + n * (0.1 + h) + fr @ Vector((s * ca, L + s * sa, 0)) for s, h in ((-5.0, 0.08), (-3.3, 0.8), (3.3, 0.8), (5.0, 0.08))]
    ribbon(bm, pts, [n] * 4, 1.0, 0.6, closed=False)
new_obj('v4_grapas', bm, STEEL, C_COM, smooth=False)

thg = math.radians(28); dg_ = Vector((math.sin(thg), -math.cos(thg), 0))
dist, hit, nrm_h = ray_n(T_COR, Vector((0, 0.3, 67.5)) + dg_ * 40, -dg_, 60)
pg = Vector(hit); ng = Vector(nrm_h).normalized()
bm = bmesh.new(); revolve(bm, [(0, 0), (5.0, 0), (5.0, 3.0), (0, 3.0)], pg + ng * 0.2, ng, seg=28)
new_obj('v4_geofono', bm, STEEL, C_COM)
bm = bmesh.new(); revolve(bm, [(0, 3.0), (4.0, 3.0), (4.0, 3.5), (0, 3.5)], pg + ng * 0.2, ng, seg=24)
new_obj('v4_geofono_membrana', bm, mat('#2A2C2E', 0.5, 0.0, None, 'c2_membrana'), C_COM)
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
ctrl = [pg + ng * 1.0 + Vector((0, 0, 4.5)), Vector((2.0, -9.2, 76.5)), Vector((0.0, -7.5, 82.8)), Vector((-3.6, -6.0, 87.0)), ear + Vector((-0.6, -0.6, 0.0))]
ctrl = [push_out(T_ALL, q, (0.0, -0.3, 0), 0.9) if 0 < i < 4 else q for i, q in enumerate(ctrl)]
bm = bmesh.new(); tube(bm, catmull(ctrl), 0.6, seg=6); new_obj('v4_geofono_tubo', bm, RUBBER, C_COM)
bm = bmesh.new(); revolve(bm, [(0, 0), (1.4, 0), (1.4, 1.0), (0, 1.0)], ear + Vector((-0.5, 0, 0)), Vector((-1, 0, 0)), seg=12)
new_obj('v4_geofono_oliva', bm, STEEL, C_COM)

# ---------- 5) bandas, ataduras de las mangas ----------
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
T_SLV, _ = bvh_of([mangas]); bm = bmesh.new()
for s in ('l', 'r'):
    for bn, t in (('upperarm_' + s, 0.9), ('lowerarm_' + s, 0.88)):
        h, tl = bpos(bn), bpos(bn, True)
        band(bm, T_SLV, h + (tl - h) * t, tl - h, 0.4, 0.5, n=14, seg=4, ellip=1.4, r0=12, passes=2)
new_obj('v4_ataduras_mangas', bm, LINEN, C_COM)

# ---------- 6) piernas: arboles por lado, canas, rodilleras, tiras ----------
def leg_c(s):
    th_, kn, ft = bpos('thigh_' + s), bpos('calf_' + s), bpos('foot_' + s)
    def f(z):
        a, b = (kn, ft) if z < kn.z else (th_, kn)
        t = (z - a.z) / (b.z - a.z) if abs(b.z - a.z) > 1e-6 else 0
        return a.lerp(b, t)
    return f
def side_tree(objs, sg):
    bmx = bmesh.new(); dg = bpy.context.evaluated_depsgraph_get()
    for o in objs:
        oe = o.evaluated_get(dg); me = oe.to_mesh(); me.transform(oe.matrix_world); bmx.from_mesh(me); oe.to_mesh_clear()
    bmx.faces.ensure_lookup_table()
    bmesh.ops.delete(bmx, geom=[f for f in bmx.faces if f.calc_center_median().x * sg <= 0], context='FACES')
    bmesh.ops.triangulate(bmx, faces=bmx.faces)
    return BVHTree.FromBMesh(bmx)
SG = {'l': 1, 'r': -1}
T_LEG = {s: side_tree([tro], SG[s]) for s in SG}
def stack_smooth(bm, tree, cfun, zs, offs, thick, n=20, r0=12.0, passes=3):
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
    stack_smooth(bm, T_LEG[s], leg_c(s), [10.0, 13.0, 16.5, 20.0, 21.6], [0.7, 0.75, 0.8, 0.85, 0.9], 0.8, n=20)
cana = new_obj('v4_cana_botas', bm, RUBBER, C_COM); bpy.context.view_layer.update()
T_LEG2 = {s: side_tree([tro, cana], SG[s]) for s in SG}

def wrap_plate(bm, tree, cfun, zc, hh, uw, off, thick, nu=10, nv=8, r0=12.0):
    outer, inner = [], []
    for i in range(nv + 1):
        z = zc - hh / 2 + hh * i / nv; c = Vector(cfun(z)); c.z = z
        dist, pt = ray(tree, c + Vector((0, -r0, 0)), Vector((0, 1, 0)), r0 + 20)
        rh = (r0 - dist) if dist is not None else 4.5; ro, ri = [], []
        for j in range(nu + 1):
            u = -uw / 2 + uw * j / nu; ph = u / max(rh, 2.0); dv = Vector((math.sin(ph), -math.cos(ph), 0))
            dd, pp = ray(tree, c + dv * r0, -dv, r0 + 20); rr = (r0 - dd) if dd is not None else rh
            uu, vv = 2 * u / uw, 2 * (z - zc) / hh
            tf = 0.18 + 0.82 * max(0.0, 1 - max(abs(uu), abs(vv)) ** 4) ** 0.5
            ro.append(bm.verts.new(c + dv * (rr + off + thick * tf))); ri.append(bm.verts.new(c + dv * (rr + off)))
        outer.append(ro); inner.append(ri)
    for i in range(nv):
        for j in range(nu): bm.faces.new((outer[i][j], outer[i][j + 1], outer[i + 1][j + 1], outer[i + 1][j]))
    for i in range(nv):
        bm.faces.new((outer[i][0], outer[i + 1][0], inner[i + 1][0], inner[i][0])); bm.faces.new((outer[i][nu], inner[i][nu], inner[i + 1][nu], outer[i + 1][nu]))
    for j in range(nu):
        bm.faces.new((outer[0][j], inner[0][j], inner[0][j + 1], outer[0][j + 1])); bm.faces.new((outer[nv][j], outer[nv][j + 1], inner[nv][j + 1], inner[nv][j]))
bm = bmesh.new(); bs = bmesh.new(); ZC = 30.6
for s_ in ('l', 'r'):
    cf = leg_c(s_)
    wrap_plate(bm, T_LEG[s_], cf, ZC, 13.0, 12.0, 0.2, 1.8)
    band(bs, T_LEG2[s_], cf(21.8), (0, 0, 1), 0.45, 0.45, n=16, seg=4, ellip=2.2, r0=12, passes=3)
    band(bs, T_LEG[s_], cf(ZC + 7.4), (0, 0, 1), 0.45, 0.45, n=16, seg=4, ellip=2.2, r0=12, passes=3)
new_obj('v4_rodilleras', bm, RUBBER, C_COM); new_obj('v4_rodilleras_tiras', bs, LEATHER, C_COM)

# ---------- 7) hombrera derecha 14x11x1.5, rejilla 6x6, medida sobre la propia malla ----------
T_SH, _ = bvh_of([body, mangas])
def sh_hit(x, y):
    dist, hit, nn = ray_n(T_SH, Vector((x, y, 115)), Vector((0, 0, -1)), 70)
    return (Vector(hit), Vector(nn)) if dist is not None else (None, None)
yc = bpos('upperarm_r').y; xs_, arc, prev = [], [0.0], None; xx = -7.5
while xx > -25:
    h_, _n = sh_hit(xx, yc)
    if h_ is None: break
    if prev is not None: arc.append(arc[-1] + (h_ - prev).length)
    xs_.append(xx); prev = h_; xx -= 0.25
def x_at_arc(s):
    for i in range(1, len(arc)):
        if arc[i] >= s: return xs_[i - 1] + (xs_[i] - xs_[i - 1]) * (s - arc[i - 1]) / max(arc[i] - arc[i - 1], 1e-6)
    return xs_[-1]
NU = NV = 6; OFF, TH = 0.12, 1.5
def build_hombrera(FU, FV, keep=False):
    P_ = [[None] * (NV + 1) for _ in range(NU + 1)]; UV = [[None] * (NV + 1) for _ in range(NU + 1)]; DV = [[None] * (NV + 1) for _ in range(NU + 1)]
    for i in range(NU + 1):
        for j in range(NV + 1):
            u = 2 * i / NU - 1; v = 2 * j / NV - 1; m = max(abs(u), abs(v)); q = (abs(u) ** 4 + abs(v) ** 4) ** 0.25
            k = m / q if q > 1e-9 else 1.0; uu, vv = u * k, v * k
            x_ = x_at_arc(7.0 + FU * uu); tz = sh_hit(x_, yc)[0].z; psi = FV * vv / 4.6
            dv = Vector((0, math.sin(psi), math.cos(psi))); c_ = Vector((x_, yc, tz - 4.6))
            dist, hit, nn = ray_n(T_SH, c_ + dv * 16, -dv, 24)
            if dist is None: dist, hit, nn = ray_n(T_SH, c_ + dv * 16, -dv, 40)
            P_[i][j] = Vector(hit); UV[i][j] = (uu, vv); DV[i][j] = dv
    bm = bmesh.new(); out_ = [[None] * (NV + 1) for _ in range(NU + 1)]; inn_ = [[None] * (NV + 1) for _ in range(NU + 1)]; nrm = {}
    for i in range(NU + 1):
        for j in range(NV + 1):
            a = P_[min(i + 1, NU)][j] - P_[max(i - 1, 0)][j]; b = P_[i][min(j + 1, NV)] - P_[i][max(j - 1, 0)]
            nn = a.cross(b).normalized()
            if nn.dot(DV[i][j]) < 0: nn = -nn
            nrm[(i, j)] = nn
    for i in range(NU + 1):
        for j in range(NV + 1):
            uu, vv = UV[i][j]; tf = 0.2 + 0.8 * max(0.0, 1 - max(abs(uu), abs(vv)) ** 4) ** 0.5
            out_[i][j] = bm.verts.new(P_[i][j] + nrm[(i, j)] * (OFF + TH * tf))
    for i in range(NU + 1):
        for j in range(NV + 1): inn_[i][j] = bm.verts.new(P_[i][j] + nrm[(i, j)] * OFF)
    for i in range(NU):
        for j in range(NV): bm.faces.new((out_[i][j], out_[i + 1][j], out_[i + 1][j + 1], out_[i][j + 1]))
    for i in range(NU):
        for (a_, b_) in (((i, 0), (i + 1, 0)), ((i + 1, NV), (i, NV))):
            bm.faces.new((out_[a_[0]][a_[1]], out_[b_[0]][b_[1]], inn_[b_[0]][b_[1]], inn_[a_[0]][a_[1]]))
    for j in range(NV):
        for (a_, b_) in (((NU, j), (NU, j + 1)), ((0, j + 1), (0, j))):
            bm.faces.new((out_[a_[0]][a_[1]], out_[b_[0]][b_[1]], inn_[b_[0]][b_[1]], inn_[a_[0]][a_[1]]))
    li = sum((out_[i + 1][NV // 2].co - out_[i][NV // 2].co).length for i in range(NU))
    lj = sum((out_[NU // 2][j + 1].co - out_[NU // 2][j].co).length for j in range(NV))
    return bm, li, lj
FU, FV = 5.5, 4.4; bestc = None
for it in range(8):
    bm, li, lj = build_hombrera(FU, FV); err = abs(li - 11) + abs(lj - 14)
    print("[D] hombrera iter", it, "FU", round(FU, 3), "FV", round(FV, 3), "largo i", round(li, 2), "largo j", round(lj, 2), flush=True)
    if bestc is None or err < bestc[0]: bestc = (err, FU, FV)
    bm.free()
    if abs(li - 11) < 0.15 and abs(lj - 14) < 0.2: break
    FU *= 11 / li; FV *= 14 / lj
_, FU, FV = bestc
bm, li, lj = build_hombrera(FU, FV)
hom = new_obj('v4_hombrera', bm, LEATHER, C_COM); bpy.context.view_layer.update()
print("[D] hombrera final", round(FU, 3), round(FV, 3), round(li, 2), round(lj, 2), flush=True)
T_H, _ = bvh_of([hom]); bm = bmesh.new()
for (fu, fv) in ((-0.45, -0.55), (-0.45, 0.55), (0.45, -0.55), (0.45, 0.55)):
    x = x_at_arc(7.0 + FU * fu); y = yc + FV * fv
    dist, hit, nn = ray_n(T_H, Vector((x, y, 115)), Vector((0, 0, -1)), 70)
    if dist is not None:
        nn = Vector(nn).normalized()
        if nn.z < 0: nn = -nn
        revolve(bm, [(0.55, 0), (0.45, 0.4), (0, 0.55)], Vector(hit) - nn * 0.05, nn, seg=5)
new_obj('v4_hombrera_remaches', bm, BRASS, C_COM)

# ---------- 8) materiales de lo que no se rehace + skin ----------
setmat(boots, LEATHER); setmat(soles, RUBBER); setmat(tro, CANVAS)
for n in ('equip_winch',):
    pass
def skin(o, srcs):
    ent = []
    for s in srcs:
        for v in s.data.vertices: ent.append((s, v))
    tree = KDTree(len(ent))
    for i, (s, v) in enumerate(ent): tree.insert(s.matrix_world @ v.co, i)
    tree.balance(); vg = {}
    for v in o.data.vertices:
        _, i, _ = tree.find(o.matrix_world @ v.co); s, sv = ent[i]
        for g in sv.groups:
            nm = s.vertex_groups[g.group].name
            if nm not in vg: vg[nm] = o.vertex_groups.new(name=nm)
            vg[nm].add([v.index], g.weight, 'REPLACE')
    for m in list(o.modifiers):
        if m.type == 'ARMATURE': o.modifiers.remove(m)
    m = o.modifiers.new('Armature', 'ARMATURE'); m.object = rig
    if len(o.modifiers) > 1: o.modifiers.move(len(o.modifiers) - 1, 0)
SK = {'v4_cinturon': [coraza, tro], 'v4_diagonal': [coraza], 'v4_hebilla': [coraza, tro], 'v4_parche': [coraza], 'v4_grapas': [coraza], 'v4_geofono': [coraza],
      'v4_geofono_membrana': [coraza], 'v4_geofono_tubo': [coraza, body], 'v4_geofono_oliva': [body], 'v4_ataduras_mangas': [mangas],
      'v4_cana_botas': [tro], 'v4_rodilleras': [tro], 'v4_rodilleras_tiras': [tro], 'v4_hombrera': [mangas, coraza], 'v4_hombrera_remaches': [mangas, coraza],
      'outfit_boots': [body]}
for n, srcs in SK.items(): skin(ob(n), srcs)
for n in ('v4_coraza', 'v4_rodete', 'v4_mangas', 'outfit_trousers', 'outfit_soles', 'equip_winch', 'equip_thread'):
    assert any(m.type == 'ARMATURE' for m in ob(n).modifiers), n
for n in list(SK) + ['v4_rodete']:
    o = ob(n); bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.00001 * 0.05)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.normal_update(); bm.to_mesh(o.data); bm.free()
bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
rig.data.pose_position = 'POSE'; bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("[D] guardado", OUT)
