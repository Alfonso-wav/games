# T-630.5a fase 1 (Blender -b): parte de tiny_human_v2.blend y rehace la geometria de ropa y equipo para v3a.
#  - tronco 4 % mas plano (cuerpo + ropa, misma funcion) para bajar la profundidad de 17,54 a <17 mm; equipo de la espalda acompana
#  - tirantes nuevos sobre el hombro (trazados sobre jersey y placas), boton O11x2 sobre el hombro derecho >=3 mm de la cara, hilo en X
#  - suelas con tacon y cordones (ojetes en el empeine); jersey con bandas de canale en puno, cuello y bajo; peto con vuelo en el borde
#  - cabrestante nuevo: carrete con pestanas, eje, rueda de trinquete de dientes de sierra, gatillo, marco abierto; manivela intacta
#  - distancia al borde (aux.x) en peto y tirantes para las costuras en la textura; UV: 4 atlas (A jersey, B pantalon/botas, C cuero, equipo)
import bpy, bmesh, math, heapq, numpy as np, json
from mathutils import Vector, Matrix, kdtree
from mathutils.bvhtree import BVHTree
from mathutils.geometry import convex_hull_2d
M = 0.001; W = "C:/Users/usuario/humano_lab/t5/"
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v2.blend")
sc = bpy.context.scene; rig = bpy.data.objects['TinyHuman_body.rig']; body = bpy.data.objects['TinyHuman_body']
rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
O = lambda n: bpy.data.objects[n]; V = lambda *a: Vector(a)
def sm(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0); return t * t * (3 - 2 * t)
print("shape keys cuerpo:", body.data.shape_keys.key_blocks.keys() if body.data.shape_keys else None)
# ---------------- 1. tronco mas plano ----------------
YC = -1.2; KS = 0.065
def tf(co):
    x, y, z = co.x / M, co.y / M, co.z / M; w = sm(36, 44, z) * (1 - sm(74, 80, z)) * (1 - sm(12, 18, abs(x)))
    co.y = (YC + (y - YC) * (1 - KS * w)) * M
for n in ('TinyHuman_body', 'outfit_jersey', 'outfit_trousers', 'outfit_peto_front', 'outfit_peto_back', 'outfit_peto_ties'):
    o = O(n)
    for v in o.data.vertices: tf(v.co)
    if o.data.shape_keys:
        for kb in o.data.shape_keys.key_blocks:
            for p in kb.data: tf(p.co)
SH = -KS * (6.0 + 1.2)
for n in ('equip_hook', 'equip_lashing', 'equip_thimble'):
    for v in O(n).data.vertices: v.co.y += SH * M
for v in O('equip_thread').data.vertices: v.co.y += SH * M * (1 - sm(9.5, 15.5, v.co.x / M))
bpy.context.view_layer.update()
# ---------------- utilidades ----------------
kd = kdtree.KDTree(len(body.data.vertices))
for v in body.data.vertices: kd.insert(v.co, v.index)
kd.balance()
gname = {i: g.name for i, g in enumerate(body.vertex_groups)}; bones = {b.name for b in rig.data.bones}
def bw(i): return {gname[g.group]: g.weight for g in body.data.vertices[i].groups if gname[g.group] in bones}
def wfb(obj, rigid=False):
    vs = obj.data.vertices; idxs = list(range(len(vs)))
    if rigid:
        c = sum((v.co for v in vs), Vector()) / len(vs); top = sorted(bw(kd.find(c)[1]).items(), key=lambda t: -t[1])[:4]; s = sum(x for _, x in top) or 1
        for n_, x in top: (obj.vertex_groups.get(n_) or obj.vertex_groups.new(name=n_)).add(idxs, x / s, 'REPLACE')
        return
    for v in vs:
        top = sorted(bw(kd.find(v.co)[1]).items(), key=lambda t: -t[1])[:4]; s = sum(x for _, x in top) or 1
        for n_, x in top: (obj.vertex_groups.get(n_) or obj.vertex_groups.new(name=n_)).add([v.index], x / s, 'REPLACE')
def newobj(name, bm, rigid=False):
    old = bpy.data.objects.get(name)
    if old: bpy.data.meshes.remove(old.data) if old.data.users == 1 else None; bpy.data.objects.remove(old) if name in bpy.data.objects else None
    bm.verts.ensure_lookup_table(); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.parent = rig; o.matrix_parent_inverse = body.matrix_parent_inverse.copy()
    for p in me.polygons: p.use_smooth = True
    if not me.uv_layers: me.uv_layers.new(name='UVMap')
    wfb(o, rigid); md = o.modifiers.new('Armature', 'ARMATURE'); md.object = rig; return o
def tube(bm, pts, r, sides=6):
    pts = [Vector(p) for p in pts]; rings = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); a = t.cross(V(0, 0, 1))
        if a.length < 1e-3: a = t.cross(V(1, 0, 0))
        a.normalize(); b = t.cross(a).normalized()
        rings.append([bm.verts.new((p + (a * math.cos(2 * math.pi * k / sides) + b * math.sin(2 * math.pi * k / sides)) * r) * M) for k in range(sides)])
    for i in range(len(rings) - 1):
        for k in range(sides): bm.faces.new((rings[i][k], rings[i][(k + 1) % sides], rings[i + 1][(k + 1) % sides], rings[i + 1][k]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
def bvh(n): return BVHTree.FromObject(O(n), bpy.context.evaluated_depsgraph_get())
# ---------------- 2. jersey: bandas de canale (puno, cuello, bajo) ----------------
jr = O('outfit_jersey'); WR = {s: Vector(rig.data.bones['hand_' + s].head_local) / M for s in 'lr'}
hem_z = min(v.co.z / M for v in jr.data.vertices if abs(v.co.x) < 15 * M); col_z = max(v.co.z / M for v in jr.data.vertices if abs(v.co.x) < 9 * M)
print("jersey bajo z", round(hem_z, 2), "cuello z", round(col_z, 2))
nb = 0
for v in jr.data.vertices:
    p = v.co / M; off = 0.0
    if abs(p.x) < 16: off = max(off, 1 - sm(2.6, 4.0, p.z - hem_z))
    if abs(p.x) < 9 and p.z > 78: off = max(off, 1 - sm(2.4, 3.6, col_z - p.z))
    for s in 'lr': off = max(off, 1 - sm(3.0, 4.6, (p - WR[s]).length))
    if off > 0: v.co += v.normal * (0.30 * off * M); nb += 1
print("jersey verts con banda", nb)
# ---------------- 2b. pantalon: pliegues de rodilla y tobillo (geometria, solo hacia fuera 0,26 mm) ----------------
def folds(z, x):
    f = 0.0
    for k in range(-2, 3): f += math.exp(-((z - (28.5 + 1.15 * k + 0.35 * math.sin(x * 0.7))) / 0.40) ** 2) * (1 - 0.28 * abs(k))
    f *= 1 - sm(5.5, 7.5, abs(z - 28.5))
    g = 0.0
    for k in range(4): g += math.exp(-((z - (9.8 + 1.15 * k + 0.30 * math.sin(x * 0.9))) / 0.36) ** 2) * (1 - 0.18 * k)
    g *= 1 - sm(14.0, 15.5, z)
    return min(f + g, 1.0)
tro = O('outfit_trousers'); nf = 0
for v in tro.data.vertices:
    p = v.co / M
    if p.z < 17 or 22 < p.z < 35:
        d = folds(p.z, p.x)
        if d > 0.02: v.co += v.normal * (0.26 * d * M); nf += 1
print("pantalon verts con pliegue", nf)
# ---------------- 3. peto: vuelo del borde inferior ----------------
for n, sg in (('outfit_peto_front', -1), ('outfit_peto_back', 1)):
    o = O(n); zb = min(v.co.z / M for v in o.data.vertices)
    for v in o.data.vertices:
        z = v.co.z / M
        if z < zb + 4: v.co.y += sg * 0.32 * M * (1 - (z - zb) / 4) ** 2
bpy.context.view_layer.update()
# ---------------- 4. tirantes y boton ----------------
SURF = [bvh(n) for n in ('outfit_jersey', 'outfit_peto_front', 'outfit_peto_back')]
def top(x, y):
    best = None
    for b in SURF:
        h = b.ray_cast(V(x * M, y * M, 0.14), V(0, 0, -1), 0.2)
        if h[0] is not None and (best is None or h[0].z > best[0].z): best = (Vector(h[0]), Vector(h[1]))
    if best is None: return None
    n = best[1]; n = -n if n.z < 0 else n; return best[0] / M, n
def strap(name, xs, hw, th=0.5):
    out = {}
    for pn, sg in (('outfit_peto_front', -1), ('outfit_peto_back', 1)):
        vs = [v.co / M for v in O(pn).data.vertices if abs(v.co.x / M - xs) < hw + 1.0 and v.co.z / M > 66]
        zt = max(v.z for v in vs); ed = [v.y for v in vs if v.z > zt - 1.2]; out[sg] = (zt, min(ed) if sg < 0 else max(ed))
    (ztf, yfa), (ztb, yba) = out[-1], out[1]; cols = (-hw, 0.0, hw); rows = []
    for z in (ztf - 3.6, ztf - 2.4, ztf - 1.2, ztf + 0.3): rows.append([V(xs + dx, yfa - 0.45, z) for dx in cols])
    ys = np.arange(yfa + 0.25, yba - 0.25 + 1e-6, 0.55); zz = np.zeros((len(ys), 3))
    for i, y in enumerate(ys):
        for j, dx in enumerate(cols):
            r = top(xs + dx, float(y)); zz[i, j] = (r[0].z + 0.55 * r[1].z) if r else (zz[i - 1, j] if i else ztf)
    for _ in range(2):
        for j in range(3): zz[1:-1, j] = (zz[:-2, j] + 2 * zz[1:-1, j] + zz[2:, j]) / 4
    for i, y in enumerate(ys): rows.append([V(xs + dx, float(y), zz[i, j]) for j, dx in enumerate(cols)])
    for z in (ztb + 0.3, ztb - 1.2, ztb - 2.4, ztb - 3.6): rows.append([V(xs + dx, yba + 0.45, z) for dx in cols])
    bm = bmesh.new(); vs_ = [[bm.verts.new(p * M) for p in r] for r in rows]
    for i in range(len(rows) - 1):
        for j in range(2): bm.faces.new((vs_[i][j], vs_[i][j + 1], vs_[i + 1][j + 1], vs_[i + 1][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); mid = [f for f in bm.faces if abs(f.calc_center_median().y) < 3]
    if sum(f.normal.z for f in mid) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=th * M); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return newobj(name, bm), (yfa, yba, ztf, ztb)
strapR, inf_ = strap('outfit_strap_R', -11.6, 2.6); print("tirante R", [round(c, 2) for c in inf_])
strapL, inf2 = strap('outfit_strap_L', 11.4, 2.3); print("tirante L", [round(c, 2) for c in inf2])
bpy.context.view_layer.update()
head = [v.co / M for v in body.data.vertices if v.co.z / M > 85.3 and abs(v.co.x / M) < 9]
SR = bvh('outfit_strap_R')
def disc(xb):
    hs = []
    for dx, dy in ((0, 0), (2.2, 0), (-2.2, 0), (0, 2.2), (0, -2.2)):
        h = SR.ray_cast(V((xb + dx) * M, (0.3 + dy) * M, 0.14), V(0, 0, -1), 0.2)
        if h[0] is not None: hs.append((Vector(h[0]) / M, Vector(h[1])))
    if not hs: return None
    n = sum((h[1] for h in hs), Vector()).normalized(); n = -n if n.z < 0 else n; c = hs[0][0] + n * 1.05
    u = n.cross(V(0, 1, 0)).normalized(); w = n.cross(u).normalized()
    pts = [c + (u * math.cos(a) + w * math.sin(a)) * 5.5 for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)]
    dmin = min((p - h).length for p in pts for h in head[::3]); return c, n, dmin
xb = -12.4
while True:
    r = disc(xb)
    if r and r[2] >= 3.0 or xb <= -14.0: break
    xb -= 0.3
cpos, nrm_, dmin = r; print("boton x", round(xb, 2), "centro", [round(c, 2) for c in cpos], "normal", [round(c, 3) for c in nrm_], "distancia minima a cara/cuello (mm)", round(dmin, 2))
bmB = bmesh.new()
bmesh.ops.create_cone(bmB, cap_ends=True, cap_tris=False, segments=24, radius1=5.5 * M, radius2=5.5 * M, depth=2.0 * M, calc_uvs=False)
tf_ = [f for f in bmB.faces if f.normal.z > 0.9][0]; bmesh.ops.inset_individual(bmB, faces=[tf_], thickness=1.1 * M, depth=0)
bmesh.ops.translate(bmB, vec=(0, 0, -0.4 * M), verts=tf_.verts[:]); bmB.normal_update()
btmp = bpy.data.meshes.new('btmp'); bmB.to_mesh(btmp); bmB.free(); bobj = bpy.data.objects.new('btmp', btmp); sc.collection.objects.link(bobj)
def cutter(loc, dim, rot=0.0, cyl=False):
    if cyl: bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.62 * M, depth=6 * M, location=loc)
    else: bpy.ops.mesh.primitive_cube_add(size=1, location=loc); bpy.context.object.scale = dim
    c = bpy.context.object; c.rotation_euler.z = rot; return c
cuts = [cutter((sx * 1.15 * M, sy * 1.15 * M, 0), None, cyl=True) for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1))]
cuts.append(cutter((5.2 * M, 2.0 * M, 1.0 * M), (1.8 * M, 1.5 * M, 1.6 * M), 0.5)); cuts.append(cutter((-4.6 * M, -3.4 * M, -0.9 * M), (1.3 * M, 1.1 * M, 1.0 * M), 1.1))
for c in cuts:
    m_ = bobj.modifiers.new('b', 'BOOLEAN'); m_.operation = 'DIFFERENCE'; m_.object = c; m_.solver = 'EXACT'
bpy.context.view_layer.update()
mb = bpy.data.meshes.new_from_object(bobj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
for c in cuts: bpy.data.objects.remove(c)
bpy.data.objects.remove(bobj); bpy.data.meshes.remove(btmp)
bmB = bmesh.new(); bmB.from_mesh(mb); bpy.data.meshes.remove(mb)
tr = Matrix.Translation(cpos * M) @ nrm_.to_track_quat('Z', 'Y').to_matrix().to_4x4(); bmesh.ops.transform(bmB, matrix=tr, verts=bmB.verts[:])
uvB = bmB.loops.layers.uv.new('UVMap'); tri = tr.inverted()
for f in bmB.faces:
    for l in f.loops: q = tri @ l.vert.co; l[uvB].uv = (q.x / (11 * M) + 0.5, q.y / (11 * M) + 0.5)
button = newobj('outfit_button', bmB, rigid=True)
bmH = bmesh.new(); loc2 = lambda x, y, z: (tr @ V(x * M, y * M, z * M)) / M
for a, b in (((-1.15, -1.15), (1.15, 1.15)), ((-1.15, 1.15), (1.15, -1.15))):
    pa = [loc2(a[0], a[1], -1.6), loc2(a[0], a[1], 0.5)]; pb_ = [loc2(b[0], b[1], 0.5), loc2(b[0], b[1], -1.6)]
    mid = [loc2(a[0] * (1 - t) + b[0] * t, a[1] * (1 - t) + b[1] * t, 0.62 + 0.3 * math.sin(math.pi * t)) for t in np.linspace(0.12, 0.88, 5)]
    tube(bmH, pa + [loc2(a[0], a[1], 0.65)] + mid + [loc2(b[0], b[1], 0.65)] + pb_, 0.2, 4)
bmesh.ops.recalc_face_normals(bmH, faces=bmH.faces[:]); btnth = newobj('outfit_btnthread', bmH, rigid=True)
# ---------------- 5. suelas con tacon y cordones ----------------
bo = O('outfit_boots'); bmS = bmesh.new(); bmL = bmesh.new()
def hull_prism(bm, pts, z0, z1, grow):
    c = sum((Vector(p) for p in pts), Vector((0, 0))) / len(pts); idx = convex_hull_2d(pts); hp = [Vector(pts[i]) for i in idx]
    hp = [p + (p - c).normalized() * grow for p in hp]
    b = [bm.verts.new((p.x * M, p.y * M, z0 * M)) for p in hp]; t = [bm.verts.new((p.x * M, p.y * M, z1 * M)) for p in hp]; n = len(b)
    bm.faces.new(b[::-1]); bm.faces.new(t)
    for i in range(n): bm.faces.new((b[i], b[(i + 1) % n], t[(i + 1) % n], t[i]))
for sgn in (-1, 1):
    vs = [v.co / M for v in bo.data.vertices if sgn * v.co.x > 0 and v.co.z / M < 4.6]; ymn = min(v.y for v in vs); ymx = max(v.y for v in vs)
    P2 = [(v.x, v.y) for v in vs]; hull_prism(bmS, P2, 0.0, 2.3, 0.55)
    hull_prism(bmS, [p for p in P2 if p[1] > ymn + 0.62 * (ymx - ymn)], 2.0, 3.7, 0.25)       # tacon
    xc = sum(v.x for v in vs) / len(vs); BB = bvh('outfit_boots')
    def hit(x, y):
        h = BB.ray_cast(V(x * M, y * M, 0.05), V(0, 0, -1), 0.1); return (Vector(h[0]) / M, Vector(h[1])) if h[0] is not None else None
    yl = [ymn + 0.50 * (ymx - ymn) - 0.0 - k * 1.15 for k in range(6)]; yl = [y for y in yl][::-1]
    rowsL = []; 
    for y in yl:
        a = hit(xc - 1.9, y); b = hit(xc + 1.9, y)
        if a and b: rowsL.append((a, b))
    print("boot", sgn, "ojetes", len(rowsL), "y", [round(y, 1) for y in yl], "ymn/ymx", round(ymn, 1), round(ymx, 1), "xc", round(xc, 1))
    for (a0, b0), (a1, b1) in zip(rowsL[:-1], rowsL[1:]):
        for p, q in ((a0, b1), (b0, a1)):
            m_ = (p[0] + q[0]) / 2 + (p[1] + q[1]).normalized() * 0.55
            tube(bmL, [p[0] + p[1] * 0.3, m_, q[0] + q[1] * 0.3], 0.2, 4)
    if rowsL:
        a, b = rowsL[-1]; c = (a[0] + b[0]) / 2 + (a[1] + b[1]).normalized() * 0.4; nn = (a[1] + b[1]).normalized(); u = V(1, 0, 0); w = nn.cross(u).normalized()
        for s in (-1, 1):
            loop = [c + u * s * (0.9 + 0.9 * math.sin(t)) + w * 0.9 * math.sin(2 * t) * 0.6 + nn * 0.15 * math.sin(t) for t in np.linspace(0, math.pi, 6)]
            tube(bmL, loop, 0.2, 4)
            tube(bmL, [c, c + u * s * 0.5 + w * -1.2, c + u * s * 0.9 + w * -2.4], 0.2, 4)
bmesh.ops.recalc_face_normals(bmS, faces=bmS.faces[:]); bmesh.ops.recalc_face_normals(bmL, faces=bmL.faces[:])
soles = newobj('outfit_soles', bmS); lacing = newobj('outfit_lacing', bmL)
# ---------------- 6. cabrestante nuevo ----------------
def xf_axis(d): return Vector(d).normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
def cyl(bm, p0, p1, r, seg=12, r1=None):
    p0 = Vector(p0); p1 = Vector(p1); L = (p1 - p0).length
    ret = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r * M, radius2=(r if r1 is None else r1) * M, depth=L * M, calc_uvs=False)
    bmesh.ops.transform(bm, matrix=Matrix.Translation((p0 + p1) / 2 * M) @ xf_axis(p1 - p0), verts=ret['verts'])
def box(bm, c, size, ax=None):
    ret = bmesh.ops.create_cube(bm, size=1.0, calc_uvs=False)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(Vector(c) * M) @ (ax if ax is not None else Matrix.Identity(4)) @ Matrix.Diagonal(Vector((size[0] * M, size[1] * M, size[2] * M, 1))), verts=ret['verts'])
def prism(bm, pts2, o, u, v, w, h):
    o = Vector(o); b = [bm.verts.new((o + u * p[0] + v * p[1]) * M) for p in pts2]; t = [bm.verts.new((o + u * p[0] + v * p[1] + w * h) * M) for p in pts2]; n = len(b)
    bm.faces.new(b[::-1]); bm.faces.new(t)
    for i in range(n): bm.faces.new((b[i], b[(i + 1) % n], t[(i + 1) % n], t[i]))
x0 = 13.5; zc, yc = 46.5, -1.0; bmW = bmesh.new()
box(bmW, (x0 + 0.5, yc, zc), (1.0, 12, 8))                              # placa interior
for zz_ in (zc - 3.35, zc + 3.35): box(bmW, (x0 + 5.0, yc, zz_), (1.0, 12, 1.3))   # marco exterior abierto: barras alta y baja
for yy_ in (yc - 5.35, yc + 5.35): box(bmW, (x0 + 5.0, yy_, zc), (1.0, 1.3, 8))
cyl(bmW, (x0 + 1.0, yc, zc), (x0 + 4.5, yc, zc), 2.0, 20)                   # tambor del carrete
cyl(bmW, (x0 + 1.0, yc, zc), (x0 + 1.35, yc, zc), 3.25, 24); cyl(bmW, (x0 + 4.15, yc, zc), (x0 + 4.5, yc, zc), 3.25, 24)   # pestanas
cyl(bmW, (x0 + 0.2, yc, zc), (x0 + 5.6, yc, zc), 0.6, 10)                   # eje
for yy, zz_ in ((-4.8, zc - 3.3), (4.8, zc + 3.3)): cyl(bmW, (x0 + 1.0, yy, zz_), (x0 + 5.0, yy, zz_), 0.45, 8)
xw = x0 + 5.5; Wc = V(xw, yc, zc); tp = []
for k in range(12):
    for rr, ang in ((2.3, 30 * k - 24), (3.0, 30 * k), (2.3, 30 * k + 2)): tp.append((rr * math.cos(math.radians(ang)), rr * math.sin(math.radians(ang))))
prism(bmW, tp, Wc, V(0, 1, 0), V(0, 0, 1), V(1, 0, 0), 1.0)
cyl(bmW, (xw, yc, zc), (xw + 1.0, yc, zc), 1.0, 12)                          # cubo de la rueda
tip = Wc + V(0.5, 0, 3.0 + 0.05); ph = math.radians(35); piv = tip + V(0, 2.5 * math.cos(ph), 2.5 * math.sin(ph))
cyl(bmW, (xw - 0.2, piv.y, piv.z), (xw + 1.6, piv.y, piv.z), 0.5, 10)
dv = (piv - tip); dvn = dv.normalized(); nv = V(0, -dvn.z, dvn.y)
prism(bmW, [(0.0, 0.0), (2.5, -0.5), (2.5, 0.5)], V(tip.x - 0.4, tip.y, tip.z), V(0, dvn.y, dvn.z), V(0, nv.y, nv.z), V(1, 0, 0), 0.8)
n_a = len(bmW.verts)
cyl(bmW, (xw - 0.5, yc, zc), (xw + 2.6, yc, zc), 0.55, 10)
cd = V(0, -0.5, 0.866); ce = Wc + cd * 7.0 + V(1.6, 0, 0); arm_c = Wc + V(1.6, 0, 0) + cd * 3.5
box(bmW, arm_c, (0.7, 1.0, 7.4), Matrix.Rotation(math.atan2(-cd.y, cd.z), 4, 'X')); cyl(bmW, ce, ce + V(2.6, 0, 0), 0.65, 10)
bmesh.ops.recalc_face_normals(bmW, faces=bmW.faces[:])
aux = bmW.verts.layers.float_vector.new('aux'); bmW.verts.ensure_lookup_table()
for i_, v_ in enumerate(bmW.verts): v_[aux] = (1.0 if i_ >= n_a else 0.0, 0, 0)
ow = O('equip_winch'); ow.data.clear_geometry(); bmW.to_mesh(ow.data); bmW.free()
for p in ow.data.polygons: p.use_smooth = True
(ow.vertex_groups.get('pelvis') or ow.vertex_groups.new(name='pelvis')).add(list(range(len(ow.data.vertices))), 1.0, 'REPLACE')
if not ow.data.uv_layers: ow.data.uv_layers.new(name='UVMap')
# ---------------- 7. distancia al borde (costuras) en aux.x ----------------
def edge_dist(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); dist = {v.index: 1e9 for v in bm.verts}; h = []
    for e in bm.edges:
        if e.is_boundary or (len(e.link_faces) == 2 and e.calc_face_angle(0) > 0.95):
            for v in e.verts:
                if dist[v.index] > 0: dist[v.index] = 0.0; heapq.heappush(h, (0.0, v.index))
    while h:
        d, i = heapq.heappop(h)
        if d > dist[i]: continue
        for e in bm.verts[i].link_edges:
            j = e.other_vert(bm.verts[i]).index; nd = d + e.calc_length() / M
            if nd < dist[j]: dist[j] = nd; heapq.heappush(h, (nd, j))
    if 'aux' not in o.data.attributes: o.data.attributes.new('aux', 'FLOAT_VECTOR', 'POINT')
    arr = np.zeros((len(o.data.vertices), 3), np.float32); arr[:, 0] = [min(dist[i], 50.0) for i in range(len(o.data.vertices))]; o.data.attributes['aux'].data.foreach_set('vector', arr.reshape(-1)); bm.free()
for n in ('outfit_peto_front', 'outfit_peto_back', 'outfit_strap_R', 'outfit_strap_L'): edge_dist(O(n))
# ---------------- 8. UV ----------------
def smart(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.004); bpy.ops.object.mode_set(mode='OBJECT')
for o in (strapR, strapL, btnth, soles, lacing, ow, O('outfit_jersey')): smart(o)
def pack(objs, label, size=2048):
    tmp = []
    for o in objs:
        c = o.copy(); c.data = o.data.copy(); c.modifiers.clear(); c.parent = None; sc.collection.objects.link(c); tmp.append(c)
    bpy.ops.object.select_all(action='DESELECT')
    for c in tmp: c.select_set(True)
    bpy.context.view_layer.objects.active = tmp[0]
    if len(tmp) > 1: bpy.ops.object.join()
    j = bpy.context.object; sc.tool_settings.use_uv_select_sync = True
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale()
    try: bpy.ops.uv.pack_islands(rotate=True, margin_method='FRACTION', margin=(0.0007 if label == '2' else 0.0012), shape_method='CONCAVE')
    except Exception as e: print("pack fallback", e); bpy.ops.uv.pack_islands(rotate=True, margin=(0.0007 if label == '2' else 0.0012))
    bpy.ops.object.mode_set(mode='OBJECT')
    uvj = j.data.uv_layers.active; arr = np.zeros(len(uvj.data) * 2); uvj.data.foreach_get('uv', arr); arr = arr.reshape(-1, 2); off = 0; tu = 0; tm = 0
    for o in objs:
        n = len(o.data.loops); ul = o.data.uv_layers.active; ul.data.foreach_set('uv', arr[off:off + n].reshape(-1)); off += n
        for p in o.data.polygons:
            q = [ul.data[l].uv for l in p.loop_indices]
            for k in range(1, len(q) - 1): tu += abs((q[k][0] - q[0][0]) * (q[k + 1][1] - q[0][1]) - (q[k + 1][0] - q[0][0]) * (q[k][1] - q[0][1])) / 2
            tm += p.area / (M * M)
    bpy.data.objects.remove(j); print("atlas", label, "px/mm a %d: %.1f" % (size, math.sqrt(tu * size * size / tm)), "area mm2", round(tm))
GROUPS = {0: ['outfit_jersey'], 1: ['outfit_trousers', 'outfit_boots', 'outfit_soles', 'outfit_lacing'],
          3: ['outfit_peto_front', 'outfit_peto_back', 'outfit_peto_ties', 'outfit_strap_L', 'outfit_strap_R', 'outfit_button', 'outfit_btnthread'],
          2: ['equip_hook', 'equip_lashing', 'equip_thimble', 'equip_thread', 'equip_winch']}
for k, ns in GROUPS.items(): pack([O(n) for n in ns], str(k), 4096 if k == 3 else 2048)
# ---------------- 9. informe y guardado ----------------
tr_ = lambda ns: sum(len(p.vertices) - 2 for n in ns for p in O(n).data.polygons)
print("TRIS ropa", tr_(sum([GROUPS[0], GROUPS[1], GROUPS[3]], [])), "equipo", tr_(GROUPS[2]), "cuerpo", tr_(['TinyHuman_body']))
ys = [v.co.y / M for n in ('outfit_jersey', 'outfit_trousers', 'outfit_peto_front', 'outfit_peto_back', 'outfit_strap_R', 'outfit_strap_L') for v in O(n).data.vertices if abs(v.co.x) < 9 * M and 40 * M < v.co.z < 76 * M]
print("PROFUNDIDAD tronco", round(min(ys), 2), round(max(ys), 2), "->", round(max(ys) - min(ys), 2), "mm")
objs = [O(n) for ns in GROUPS.values() for n in ns]; names = sorted(o.name for o in objs); atl = {n: k for k, ns in GROUPS.items() for n in ns}
P = []; U = []; N = []; I = []; A = []; X = []
for o in objs:
    me = o.data; me.calc_loop_triangles(); uv = me.uv_layers.active.data; ax = np.zeros((len(me.vertices), 3), np.float32)
    if 'aux' in me.attributes: me.attributes['aux'].data.foreach_get('vector', ax.reshape(-1))
    if o.name == 'equip_thimble':
        pv = np.array([v.co[:] for v in me.vertices]) * 1000; c0 = pv.mean(0); ev, evec = np.linalg.eigh(np.cov((pv - c0).T)); a_ = evec[:, -1]
        t_ = (pv - c0) @ a_; rad = np.linalg.norm((pv - c0) - np.outer(t_, a_), axis=1)
        if rad[t_ > np.percentile(t_, 80)].mean() > rad[t_ < np.percentile(t_, 20)].mean(): a_ = -a_; t_ = -t_
        e1 = np.cross(a_, [0, 0, 1.0]); e1 = e1 / np.linalg.norm(e1) if np.linalg.norm(e1) > 1e-3 else np.array([1.0, 0, 0]); e2 = np.cross(a_, e1)
        w_ = (pv - c0) - np.outer(t_, a_); ax[:, 0] = np.arctan2(w_ @ e2, w_ @ e1); ax[:, 1] = t_.max() - t_ if False else (t_ - t_.min()); ax[:, 2] = rad
        print("dedal eje", a_.round(2), "alto", round(float(t_.max() - t_.min()), 2), "radio boca", round(float(rad[t_ < np.percentile(t_, 20)].mean()), 2))
    for t in me.loop_triangles:
        P.append([(me.vertices[v].co) * 1000 for v in t.vertices]); N.append([me.vertices[v].normal.normalized() for v in t.vertices])
        U.append([uv[l].uv[:] for l in t.loops]); X.append([ax[v] for v in t.vertices]); I.append(names.index(o.name)); A.append(atl[o.name])
np.savez(W + "t5_tris.npz", P=np.array(P, np.float32), U=np.array(U, np.float32), N=np.array(N, np.float32), X=np.array(X, np.float32), I=np.array(I), A=np.array(A), names=np.array(names))
J = {b.name: [c * 1000 for c in b.head_local] for b in rig.data.bones if any(k in b.name for k in ('lowerarm', 'calf', 'hand_', 'foot_'))}; J['_button'] = [float(c) for c in cpos]
json.dump(J, open(W + "t5_joints.json", "w")); print("npz tris", len(P), [int((np.array(A) == k).sum()) for k in range(4)])
for o in objs:
    if 'aux' in o.data.attributes and o.name.startswith('outfit_'): pass
rig.data.pose_position = 'POSE'; bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=W + "t5_a.blend"); print("saved t5_a")
