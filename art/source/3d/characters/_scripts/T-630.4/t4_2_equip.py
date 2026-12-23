# T-630.4 fase 2: equipo v2 sobre t4_a.blend. Cabrestante subido con la manivela hacia arriba (alcance del brazo izquierdo),
# laton envejecido (partes marcadas en atributo aux), caldero 22 x O17,7 mas bajo, inclinado y sin dominar la espalda. Reentrante.
import bpy, bmesh, math, numpy as np
from mathutils import Vector, Matrix
M = 0.001
bpy.ops.wm.open_mainfile(filepath="C:/Users/usuario/humano_lab/t4/t4_a.blend")
sc = bpy.context.scene
body = bpy.data.objects['TinyHuman_body']; rig = bpy.data.objects['TinyHuman_body.rig']
rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
V = lambda *a: Vector(a)

def newbm(): return bmesh.new()
def xf_axis(d):
    d = Vector(d).normalized(); q = d.to_track_quat('Z', 'Y'); return q.to_matrix().to_4x4()
def cyl(bm, p0, p1, r, seg=12, r1=None, caps=True):
    p0 = Vector(p0); p1 = Vector(p1); L = (p1 - p0).length
    ret = bmesh.ops.create_cone(bm, cap_ends=caps, cap_tris=False, segments=seg, radius1=r * M, radius2=(r if r1 is None else r1) * M, depth=L * M, calc_uvs=False)
    mat = Matrix.Translation((p0 + p1) / 2 * M) @ xf_axis(p1 - p0)
    bmesh.ops.transform(bm, matrix=mat, verts=ret['verts'])
def box(bm, c, size, ax=None):
    ret = bmesh.ops.create_cube(bm, size=1.0, calc_uvs=False)
    S = Matrix.Diagonal(Vector((size[0] * M, size[1] * M, size[2] * M, 1)))
    R = ax if ax is not None else Matrix.Identity(4)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(Vector(c) * M) @ R @ S, verts=ret['verts'])
def prism(bm, pts2, o, u, v, w, h):
    """prisma: poligono 2D (mm) en el plano u,v desde o, extruido h a lo largo de w"""
    o = Vector(o); b = [bm.verts.new((o + u * p[0] + v * p[1]) * M) for p in pts2]
    t = [bm.verts.new((o + u * p[0] + v * p[1] + w * h) * M) for p in pts2]
    n = len(b)
    bm.faces.new(b[::-1]); bm.faces.new(t)
    for i in range(n): bm.faces.new((b[i], b[(i + 1) % n], t[(i + 1) % n], t[i]))
def ring_prism(bm, o, u, v, w, ro, ri, h, n=14):
    o = Vector(o)
    def ell(r, z): return [bm.verts.new((o + u * math.cos(2 * math.pi * i / n) * r[0] + v * math.sin(2 * math.pi * i / n) * r[1] + w * z) * M) for i in range(n)]
    ob, ot, ib, it = ell(ro, 0), ell(ro, h), ell(ri, 0), ell(ri, h)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((ot[i], ot[j], it[j], it[i])); bm.faces.new((ib[i], ib[j], ob[j], ob[i]))
        bm.faces.new((ob[i], ob[j], ot[j], ot[i])); bm.faces.new((it[i], it[j], ib[j], ib[i]))
def tube_var(bm, pts, rf, sides=8, cap_end=True):
    rings = []
    for i, p in enumerate(pts):
        p = Vector(p); t = (Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
        a = t.cross(V(0, 1, 0)); 
        if a.length < 0.1: a = t.cross(V(1, 0, 0))
        a.normalize(); b = t.cross(a); r = rf(i / (len(pts) - 1))
        rings.append([bm.verts.new((p + (a * math.cos(2 * math.pi * k / sides) + b * math.sin(2 * math.pi * k / sides)) * r) * M) for k in range(sides)])
    for i in range(len(pts) - 1):
        for k in range(sides):
            k2 = (k + 1) % sides; bm.faces.new((rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]))
    bm.faces.new(rings[0][::-1])
    if cap_end: bm.faces.new(rings[-1])

# ---- posiciones de referencia del cuerpo vestido (reposo) ----
pf = bpy.data.objects['outfit_peto_front']; tr = bpy.data.objects['outfit_trousers']; jr = bpy.data.objects['outfit_jersey']
def maxx(o, z0, z1):
    return max((v.co.x / M for v in o.data.vertices if z0 <= v.co.z / M <= z1 and abs(v.co.y / M + 1.5) < 6), default=0)
hipx = max(maxx(pf, 39, 48), maxx(tr, 39, 48), maxx(jr, 39, 48))
bpy.data.objects['outfit_peto_back'].data  # existe
backy = max(v.co.y / M for v in bpy.data.objects['outfit_peto_back'].data.vertices if 40 <= v.co.z / M <= 70)
print("hipx", hipx, "backy", backy)

from mathutils.bvhtree import BVHTree
_dg = bpy.context.evaluated_depsgraph_get()
BVB = BVHTree.FromObject(bpy.data.objects['outfit_peto_back'], _dg)
def back_y(x, z):
    h = BVB.ray_cast(V(x * M, 0.04, z * M), V(0, -1, 0), 0.06)
    return (h[0].y / M) if h[0] is not None else backy
# ---------------- gancho: aguja curva de tapicero, 63 a lo largo del arco ----------------
P0 = V(-9.5, backy + 1.6, 89.5); P1 = V(8.5, backy + 1.6, 41.0)
ch = P1 - P0; cl = ch.length; arc = 63.0
lo, hi = 0.05, 3.0
for _ in range(60):
    th = (lo + hi) / 2
    if th / math.sin(th) < arc / cl: lo = th
    else: hi = th
th = (lo + hi) / 2; R = cl / 2 / math.sin(th)
lat = ch.cross(V(0, 1, 0)).normalized()
bd = (V(0, 1, 0) * 0.55 + lat * 0.83).normalized()
cen = (P0 + P1) / 2 - bd * R * math.cos(th)
ud = (P0 - cen).normalized(); vd = (P1 - cen).normalized()
pts = []
N = 44
for i in range(N + 1):
    t = i / N; a = (1 - t) * 0 + t * 2 * th
    # slerp sobre el arco de P0 a P1
    s = math.sin(2 * th)
    d = (ud * math.sin(2 * th * (1 - t)) + vd * math.sin(2 * th * t)) / s
    pts.append(cen + d * R)
bmH = newbm()
tube_var(bmH, pts, lambda t: 0.6 * min(1.0, 0.12 + t / 0.18) if t < 0.18 else 0.6, 8)
tang = (pts[-1] - pts[-2]).normalized(); wd = V(0, 1, 0)
ring_prism(bmH, pts[-1] + tang * 1.0, tang, tang.cross(wd).normalized(), wd, (1.0, 0.62), (0.7, 0.28), 0.55, 12)
# lazadas de hilo que sujetan la aguja a la placa trasera
bmL = newbm()
for tt in (0.30, 0.52, 0.74):
    i = int(tt * N); pp_ = pts[i]; tg = (pts[i + 1] - pts[i - 1]).normalized()
    sy = back_y(pp_.x, pp_.z)
    a_ = tg.cross(V(0, 1, 0)).normalized(); b_ = tg.cross(a_).normalized()
    ringp = [pp_ + (a_ * math.cos(k / 10 * 2 * math.pi) + b_ * math.sin(k / 10 * 2 * math.pi)) * 0.95 for k in range(11)]
    path = [V(pp_.x, sy + 0.3, pp_.z), V(pp_.x, (sy + pp_.y) / 2, pp_.z)] + ringp
    tube_var(bmL, path, lambda t: 0.3, 5)
print("hook arc", th, R, "sag", R * (1 - math.cos(th)), "len", R * 2 * th)

# ---------------- cabrestante: marco, carrete, rueda de trinquete d6, gatillo 2.5, manivela 7 ----------------
x0 = hipx + 0.5; zc, yc = 46.5, -1.0
bmW = newbm()
box(bmW, (x0 + 0.5, yc, zc), (1.0, 12, 8))                 # placa interior
box(bmW, (x0 + 5.0, yc, zc), (1.0, 12, 8))                 # placa exterior
cyl(bmW, (x0 + 1.0, yc, zc), (x0 + 4.5, yc, zc), 2.0, 16)  # carrete
for yy, zz in ((-4.8, zc - 3.3), (4.8, zc + 3.3)): cyl(bmW, (x0 + 1.0, yy, zz), (x0 + 4.5, yy, zz), 0.45, 8)
xw = x0 + 5.5
tp = []
for k in range(12):
    a0 = math.radians(30 * k)
    tp += [(3.0 * math.cos(a0), 3.0 * math.sin(a0)), (2.45 * math.cos(a0 + math.radians(4)), 2.45 * math.sin(a0 + math.radians(4)))]
Wc = V(xw, yc, zc)
prism(bmW, tp, Wc, V(0, 1, 0), V(0, 0, 1), V(1, 0, 0), 1.0)    # rueda: plano (y,z), eje x
# gatillo: punta a 0.05 mm del diente que sube a 90 grados (z+)
tip = Wc + V(0.5, 0, 3.0 + 0.05); ph = math.radians(35); piv = tip + V(0, 2.5 * math.cos(ph), 2.5 * math.sin(ph))
cyl(bmW, (xw - 0.2, piv.y, piv.z), (xw + 1.6, piv.y, piv.z), 0.5, 10)
dv = (piv - tip); dvn = dv.normalized(); nv = V(0, -dvn.z, dvn.y)
prism(bmW, [(0, -0.35), (2.5, -0.45), (2.5, 0.45), (0, 0.0)], V(tip.x - 0.4, tip.y, tip.z), V(0, dvn.y, dvn.z), V(0, nv.y, nv.z), V(1, 0, 0), 0.8) if False else None
pw = [(0.0, 0.0), (2.5, -0.5), (2.5, 0.5)]
prism(bmW, pw, V(tip.x - 0.4, tip.y, tip.z), V(0, dvn.y, dvn.z), V(0, nv.y, nv.z), V(1, 0, 0), 0.8)
n_a = len(bmW.verts)
# manivela
cyl(bmW, (xw - 0.5, yc, zc), (xw + 2.6, yc, zc), 0.55, 10)
cd = V(0, -0.5, 0.866); ce = Wc + cd * 7.0 + V(1.6, 0, 0)
arm_c = Wc + V(1.6, 0, 0) + cd * 3.5
pp = Matrix.Rotation(math.atan2(cd.z, cd.y), 4, 'X')
box(bmW, arm_c, (0.7, 1.0, 7.4), Matrix.Rotation(math.atan2(-cd.y, cd.z) * 1.0, 4, 'X'))
cyl(bmW, ce + V(0, 0, 0), ce + V(2.6, 0, 0), 0.65, 10)
bmesh.ops.recalc_face_normals(bmW, faces=bmW.faces[:])
aux = bmW.verts.layers.float_vector.new('aux'); bmW.verts.ensure_lookup_table()
for i_, v_ in enumerate(bmW.verts): v_[aux] = (1.0 if i_ >= n_a else 0.0, 0, 0)
# hilo: 12 vueltas en el carrete, 2 capas, y tramo hasta el ojo del gancho
thp = []
for i in range(12):
    layer = 0 if i < 6 else 1; r = 2.0 + 0.25 + layer * 0.5
    xx = x0 + 1.4 + (i % 6) * 0.5
    for s in range(10):
        a = (i + s / 10) * 2 * math.pi
        thp.append(V(xx, yc + r * math.cos(a + 1.0), zc + r * math.sin(a + 1.0)))
la = thp[-1]
eye = pts[-1] + tang * 1.0
free = [la, V(x0 + 2.0, yc + 3.5, zc - 3.0), V(x0 - 0.2, yc + 6.0, zc - 3.5), V(hipx - 0.5, backy + 1.0, 45.0), V(eye.x + 1.5, eye.y, eye.z + 0.5), eye + V(0, 0.2, 0)]
bmT = newbm(); tube_var(bmT, thp + free[1:], lambda t: 0.25, 5)

# ---------------- caldero: dedal de aluminio 22 alto, boca 17, boca abajo en lumbar ----------------
outer = [(8.85, 0.0), (8.55, 0.5), (8.0, 6.0), (7.2, 13.0), (6.2, 18.5), (4.6, 21.0), (2.2, 21.9), (0.0, 22.0)]
inner = [(8.3, 0.0), (7.75, 6.0), (6.95, 13.0), (5.95, 18.5), (4.4, 20.6), (2.1, 21.4), (0.0, 21.5)]
SEG = 28
bmC = newbm()
def rings(prof):
    rs = []
    for (r, z) in prof:
        rs.append([bmC.verts.new(V(r * math.cos(2 * math.pi * k / SEG), r * math.sin(2 * math.pi * k / SEG), z) * M) for k in range(SEG)] if r > 0 else [bmC.verts.new(V(0, 0, z) * M)])
    return rs
ro = rings(outer); ri_ = rings(inner)
def band(a, b, flip=False):
    for k in range(SEG):
        k2 = (k + 1) % SEG
        if len(a) == 1: bmC.faces.new((a[0], b[k2], b[k]) if not flip else (a[0], b[k], b[k2]))
        elif len(b) == 1: bmC.faces.new((a[k], a[k2], b[0]) if not flip else (a[k2], a[k], b[0]))
        else: bmC.faces.new((a[k], a[k2], b[k2], b[k]) if not flip else (a[k2], a[k], b[k], b[k2]))
for i in range(len(ro) - 1): band(ro[i], ro[i + 1], True)
for i in range(len(ri_) - 1): band(ri_[i], ri_[i + 1], False)
band(ro[0], ri_[0], False)
# girar: boca abajo (el dedal estaba boca arriba con la boca en z=0): cerrado arriba -> la boca queda abajo ya; solo colocar
auxC = bmC.verts.layers.float_vector.new('aux')
for v_ in bmC.verts:
    x_, y_, z_ = v_.co / M; v_[auxC] = (math.atan2(y_, x_), z_, math.hypot(x_, y_))
from mathutils.bvhtree import BVHTree as _BT
_dg2 = bpy.context.evaluated_depsgraph_get()
_inner = [_BT.FromObject(bpy.data.objects[n_], _dg2) for n_ in ('outfit_peto_back', 'outfit_jersey', 'outfit_trousers')]
TILT = -20.0; TZ = 31.0; TX = -4.5
tilt = Matrix.Rotation(math.radians(TILT), 4, 'X')
def place(dy):
    return Matrix.Translation(V(TX * M, dy, TZ * M)) @ tilt
def sclear(p_):
    d_best = 1e9
    for bv_ in _inner:
        loc_, nr_, i_, d_ = bv_.find_nearest(p_)
        if loc_ is not None: d_best = min(d_best, d_)
        h_ = bv_.ray_cast(p_, V(0, 1, 0), 0.05)
        if h_[0] is not None: return -h_[3]
    return d_best
def clear_min(dy):
    m_ = place(dy); return min(sclear(m_ @ v_.co) for v_ in bmC.verts) / M
lo_, hi_ = 0.0, 0.02
for _ in range(30):
    mid_ = (lo_ + hi_) / 2
    if clear_min(mid_) >= 0.35: hi_ = mid_
    else: lo_ = mid_
dyC = hi_
print("caldero dy", dyC / M, "holgura", clear_min(dyC))
cm = place(dyC)
bmesh.ops.transform(bmC, matrix=cm, verts=bmC.verts[:])
bmesh.ops.recalc_face_normals(bmC, faces=bmC.faces[:])
bmesh.ops.recalc_face_normals(bmL, faces=bmL.faces[:]); bmesh.ops.recalc_face_normals(bmH, faces=bmH.faces[:]); bmesh.ops.recalc_face_normals(bmT, faces=bmT.faces[:])

def mk(name, bm, bone):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    o.parent = rig; o.matrix_parent_inverse = body.matrix_parent_inverse.copy()
    for p in me.polygons: p.use_smooth = True
    if 'aux' not in me.attributes: me.attributes.new('aux', 'FLOAT_VECTOR', 'POINT')
    vg = o.vertex_groups.new(name=bone); vg.add(list(range(len(me.vertices))), 1.0, 'REPLACE')
    md = o.modifiers.new('Armature', 'ARMATURE'); md.object = rig
    return o
hook = mk('equip_hook', bmH, 'spine_01'); winch = mk('equip_winch', bmW, 'pelvis')
lash = mk('equip_lashing', bmL, 'spine_01'); thread = mk('equip_thread', bmT, 'pelvis'); cald = mk('equip_thimble', bmC, 'spine_01')
objs = [hook, winch, thread, cald, lash]
# (T-630.4: partes en aux)
# separar el cuerpo del cabrestante en piezas por material (latón / acero) mas tarde por zona 3D; aqui solo UV
for o in objs:
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.004)
    bpy.ops.object.mode_set(mode='OBJECT')
tmp = []
for o in objs:
    c = o.copy(); c.data = o.data.copy(); c.modifiers.clear(); c.parent = None; sc.collection.objects.link(c); tmp.append(c)
bpy.ops.object.select_all(action='DESELECT')
for c in tmp: c.select_set(True)
bpy.context.view_layer.objects.active = tmp[0]; bpy.ops.object.join(); j = bpy.context.object
sc.tool_settings.use_uv_select_sync = True
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=False, margin=0.004)
bpy.ops.object.mode_set(mode='OBJECT')
uvj = j.data.uv_layers.active; arr = np.zeros(len(uvj.data) * 2); uvj.data.foreach_get('uv', arr); arr = arr.reshape(-1, 2)
off = 0; tu = 0; tm = 0
for o in objs:
    n = len(o.data.loops); o.data.uv_layers.active.data.foreach_set('uv', arr[off:off + n].reshape(-1)); off += n
    ul = o.data.uv_layers.active
    for p in o.data.polygons:
        q = [ul.data[l].uv for l in p.loop_indices]
        for k in range(1, len(q) - 1):
            tu += abs((q[k][0] - q[0][0]) * (q[k + 1][1] - q[0][1]) - (q[k + 1][0] - q[0][0]) * (q[k][1] - q[0][1])) / 2
        tm += p.area / (M * M)
bpy.data.objects.remove(j)
print("equipo px/mm 2048: %.1f" % math.sqrt(tu * 2048 ** 2 / tm), "area", round(tm))
for o in objs: print(o.name, "tris", sum(len(p.vertices) - 2 for p in o.data.polygons), "bbox", [round(x, 1) for x in (min(v.co.x for v in o.data.vertices) / M, max(v.co.x for v in o.data.vertices) / M, min(v.co.z for v in o.data.vertices) / M, max(v.co.z for v in o.data.vertices) / M)])
rig.data.pose_position = 'POSE'
bpy.ops.wm.save_as_mainfile(filepath="C:/Users/usuario/humano_lab/t4/t4_b.blend")
for o in objs:
    print(o.name, "holgura minima a prendas (mm)", round(min(sclear(v.co) for v in o.data.vertices) / M, 2))
print("saved b")
