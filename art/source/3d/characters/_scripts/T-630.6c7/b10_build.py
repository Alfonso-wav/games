# T-630.6c7 b10: equipo CARBURO (variante A) sobre tiny_human_v4_common.blend. Reentrante: siempre parte del comun.
# blender -b --python b10_build.py -- <comun.blend> <salida.blend>
# Todo se construye en POSE (la pose de reposo del personaje, la de las imagenes) y se des-deforma a REST con la
# inversa de la matriz de piel de cada vertice, de modo que en POSE queda exacto y en REST sigue al hueso.
import sys, math, os
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c1")
from rlib import *
from mathutils.kdtree import KDTree
a = sys.argv[sys.argv.index('--') + 1:]; SRC, OUT = a[0], a[1]
bpy.ops.wm.open_mainfile(filepath=SRC)
ob = lambda n: bpy.data.objects[n]; MT = lambda n: bpy.data.materials[n]
rig = ob('TinyHuman_body.rig'); BONES = {b.name for b in rig.data.bones if b.use_deform}
def pose(p): rig.data.pose_position = p; bpy.context.view_layer.update()
pose('POSE')
sstep = lambda x: (lambda y: y * y * (3 - 2 * y))(max(0.0, min(1.0, x)))
MB = {b.name: rig.matrix_world @ rig.pose.bones[b.name].matrix @ b.matrix_local.inverted() @ rig.matrix_world.inverted() for b in rig.data.bones if b.use_deform}
def unskin(o, W):
    cache = {}
    for i, v in enumerate(o.data.vertices):
        w = W[i] if isinstance(W, list) else W; key = tuple(sorted(w.items()))
        if key not in cache:
            M = Matrix(((0, 0, 0, 0),) * 4)
            for k, x in w.items(): M = M + MB[k] * x
            cache[key] = M.inverted()
        v.co = cache[key] @ v.co
def setw(o, W):
    for i in range(len(o.data.vertices)):
        w = W[i] if isinstance(W, list) else W
        for k, x in w.items():
            if x > 1e-4: (o.vertex_groups.get(k) or o.vertex_groups.new(name=k)).add([i], x, 'REPLACE')
def bind(o, W, rigid=False):
    unskin(o, W); setw(o, W); m = o.modifiers.new('Armature', 'ARMATURE'); m.object = rig
def tris(o):
    oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); me.calc_loop_triangles(); t = len(me.loop_triangles); oe.to_mesh_clear(); return t
def posed(o):
    oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); P = [oe.matrix_world @ v.co for v in me.vertices]; oe.to_mesh_clear(); return P
def catmull(pts, n=8):
    P = [Vector(p) for p in pts]; out = []; P = [P[0]] + P + [P[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n; t2 = t * t; t3 = t2 * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(P[-2]); return out
def solid(o, t, off=-1.0):
    m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = t * MM; m.offset = off; m.use_even_offset = True
    bpy.context.view_layer.update(); oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = bpy.data.meshes.new_from_object(oe)
    o.modifiers.remove(m); o.data = me
    for p in me.polygons: p.use_smooth = True
def objs_where(f): return [o for o in bpy.data.objects if o.type == 'MESH' and f(o.name)]
# ---------- materiales (HEX del brief, planos) ----------
MX = {'laton': MT('c2_laton'), 'roce': MT('v5_laton_roce'), 'acero': MT('c2_acero'), 'cuero': MT('c2_cuero'), 'goma': MT('c2_goma'),
      'reflector': mat('#8C8F93', .45, .6, name='c7_reflector'), 'hollin': mat('#2B2926', .9, 0, name='c7_hollin'), 'vidrio': mat('#1F2022', .15, 0, name='c7_vidrio'),
      'fieltro': mat('#4A4640', .95, 0, name='c7_fieltro'), 'cal': mat('#A8A498', .9, 0, name='c7_cal'), 'carburo': mat('#777570', .85, 0, name='c7_carburo'),
      'vidrio_fus': mat('#8E9A98', .2, 0, name='c7_vidrio_fusible'), 'llama': mat('#FFB060', .5, 0, emit=('#FF9A40', 14.0), name='c7_llama')}
COLL = get_coll('equipo_carburo')
# ---------- arboles ----------
CLOTH = lambda n: n.startswith(('v4_coraza', 'v4_rodete', 'v4_hombrera', 'v4_yugo', 'v4_cinturon', 'v4_diagonal', 'v4_parche', 'v4_grapas', 'v4_correa'))
T_TOR, _ = bvh_of(objs_where(CLOTH))
T_ALL, _ = bvh_of([o for o in bpy.data.objects if o.type == 'MESH' and o.users_collection and o.users_collection[0].name in ('cuerpo', 'ropa_comun') and not o.name.startswith(('hair', 'beard', 'brow', 'eye'))])
bmh = bmesh.new(); bo = ob('TinyHuman_body'); oe = bo.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); me.transform(oe.matrix_world); bmh.from_mesh(me); oe.to_mesh_clear()
bmesh.ops.delete(bmh, geom=[f for f in bmh.faces if min(v.co.z for v in f.verts) < 0.083], context='FACES'); bmesh.ops.triangulate(bmh, faces=bmh.faces); T_HEAD = BVHTree.FromBMesh(bmh)
T_HEADR, _ = bvh_of([])  if False else (None, None)
bmr = bmh.copy()
for o in objs_where(lambda n: n.startswith('v4_rodete')):
    oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); me.transform(oe.matrix_world); bmr.from_mesh(me); oe.to_mesh_clear()
bmesh.ops.triangulate(bmr, faces=bmr.faces); T_HEADR = BVHTree.FromBMesh(bmr)
NEW = []   # (objeto, tipo de peso) para informe
def add(name, bm, m, W, smooth=True, recalc=True, t=None, off=-1.0):
    o = new_obj(name, bm, m, COLL, smooth, recalc)
    if t: solid(o, t, off)
    bind(o, W); NEW.append(o); return o
HEAD = {'head': 1.0}
# ================= CASCO E14 =================
S, C = math.sin(math.radians(22)), math.cos(math.radians(22))
O = Vector((0.5, -0.8, 90.8)); d = Vector((0, S, C)); u = d.cross(Vector((1, 0, 0))).normalized(); v = d.cross(u).normalized()
RX, RY = 6.3, 7.65; KY = RY / RX; SEG = 24
def ell(bm):
    for vt in bm.verts: q = vt.co - O; vt.co = vt.co + u * (u.dot(q)) * (KY - 1)
def cutfront(bm, zmax=97.5):
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if (f.calc_center_median() - O).dot(u) < -2.0 and f.calc_center_median().z < zmax], context='FACES')
def dent(bm):
    Pd = O + d * 7.0 + v * 6.4
    for vt in bm.verts:
        q = vt.co - Pd; dd = q.length
        if dd < 3.8:
            ax = vt.co - (O + d * (vt.co - O).dot(d)); vt.co -= ax.normalized() * 0.9 * (1 - dd / 3.8) ** 2
def trap(x):
    x %= 1.0
    return x / .25 if x < .25 else (1 if x < .5 else ((.75 - x) / .25 if x < .75 else 0))
def pt(h, ph, r): return O + d * h + (u * math.cos(ph) + v * math.sin(ph)) * r
# rosca: superficie helicoidal (6 mm de alto, 2,1 vueltas, paso 2,8)
bm = bmesh.new(); NR = 13; rings = []
for j in range(NR):
    h = 6.0 * j / (NR - 1); am = sstep(h / .45) * sstep((6.0 - h) / .45)
    rings.append([bm.verts.new(pt(h, 2 * math.pi * k / SEG, 6.0 + .3 * am * trap(h / 2.8 - k / SEG))) for k in range(SEG)])
for j in range(NR - 1):
    for k in range(SEG): bm.faces.new((rings[j][k], rings[j][(k + 1) % SEG], rings[j + 1][(k + 1) % SEG], rings[j + 1][k]))
ell(bm); dent(bm); cutfront(bm); o_rosca = add('c7_casco_rosca', bm, MX['laton'], HEAD, recalc=False, t=.5)
bm = bmesh.new(); revolve(bm, [(6.0, 6.0), (6.15, 6.8), (6.22, 7.6), (6.2, 8.5)], O, d, seg=SEG); ell(bm); dent(bm); add('c7_casco_vidrio', bm, MX['vidrio'], HEAD, recalc=False, t=.6)
dome = [(6.2, 8.5)] + [(2.2 + 4.0 * math.sqrt(max(0, 1 - (6.0 * i / 6 / 6.0) ** 2)), 8.5 + 6.0 * i / 6) for i in range(1, 7)]
bm = bmesh.new(); revolve(bm, dome, O, d, seg=SEG); ell(bm); dent(bm); add('c7_casco_cupula', bm, MX['laton'], HEAD, recalc=False, t=.6)
bm = bmesh.new(); revolve(bm, [(0.01, 14.4), (2.2, 14.4), (2.2, 14.9), (0.01, 14.9)], O, d, seg=16); ell(bm); add('c7_casco_contacto', bm, MX['roce'], HEAD)
bm = bmesh.new(); revolve(bm, [(5.45, -1.0), (5.45, 0.0), (5.45, 6.0), (5.0, 8.0)], O, d, seg=SEG); ell(bm); cutfront(bm); add('c7_casco_forro', bm, MX['fieltro'], HEAD, recalc=False, t=.6)
T_HELM, _ = bvh_of(objs_where(lambda n: n.startswith('c7_casco_')))
# ================= LAMPARA 13A =================
dist, hit, _n = ray_n(T_HELM, Vector((0.5, -30, 100.9)), Vector((0, 1, 0)), 60)
Ld = Vector((0, -1, 0)); HY = -30 + dist; P = Vector((0.5, HY - 2.5, 100.9))
prof = [(0.01, 0), (2.0, 0.1), (3.3, 0.7), (4.0, 1.5), (4.2, 2.5), (3.8, 2.5), (3.2, 1.95), (2.5, 1.34), (1.6, 0.81), (0.01, 0.45)]
bm = bmesh.new(); revolve(bm, prof, P, Ld, seg=24)
for f in bm.faces: f.material_index = 1 if f.calc_center_median().z > P.z + .2 else 0
o_ref = new_obj('c7_lampara_reflector', bm, MX['reflector'], COLL); o_ref.data.materials.append(MX['hollin']); bind(o_ref, HEAD); NEW.append(o_ref)
WC = P + Vector((-5.6, -0.6, 0.3)); XA = Vector((1, 0, 0))
bm = bmesh.new(); revolve(bm, [(0.01, -0.5), (2.3, -0.5), (2.3, 0.5), (0.01, 0.5)], WC, XA, seg=14)
for k in range(12):
    ang = 2 * math.pi * k / 12; box(bm, WC + Vector((0, math.sin(ang), math.cos(ang))) * 2.4, (0.9, 0.55, 0.55), Matrix.Rotation(-ang, 3, 'X'))
revolve(bm, [(0.01, -1.0), (0.4, -1.0), (0.4, 1.0), (0.01, 1.0)], WC, XA, seg=8); add('c7_lampara_rueda', bm, MX['reflector'], HEAD)
bm = bmesh.new()   # horquilla de laton, vastago al casco y piedra
tube(bm, [P + Vector((-3.9, -0.6, 0.2)), WC + Vector((0.6, 0.0, 0.0))], 0.4, seg=6); tube(bm, [P + Ld * -0.3 + Vector((0, 2.9, 0)), P + Vector((0, 0.1, 0))], 1.3, seg=8)
tube(bm, [WC + Vector((0.0, 0.0, -2.5)), WC + Vector((0.0, 0.0, -3.4))], 0.45, seg=6); add('c7_lampara_horquilla', bm, MX['laton'], HEAD)
bm = bmesh.new(); revolve(bm, [(0.01, 0), (0.3, 0.35), (0.45, 0.9), (0.3, 1.7), (0.01, 2.5)], P + Ld * 0.6, Ld, seg=10); add('c7_lampara_llama', bm, MX['llama'], HEAD)
FOC = P + Ld * 1.2
def attach_empty(name, loc_mm, rot_euler, bone, size=0.004, kind='SINGLE_ARROW'):
    e = bpy.data.objects.new(name, None); e.empty_display_type = kind; e.empty_display_size = size; COLL.objects.link(e)
    e.parent = rig; e.parent_type = 'BONE'; e.parent_bone = bone; b = rig.data.bones[bone]
    par = rig.matrix_world @ rig.pose.bones[bone].matrix @ Matrix.Translation((0, b.length, 0)); e.matrix_parent_inverse = par.inverted()
    e.location = loc_mm * MM; e.rotation_euler = rot_euler; return e
attach_empty('lamp_socket', FOC, Ld.to_track_quat('-Z', 'Y').to_euler(), 'head')
print('[A] casco O', O, 'lampara P', P, 'borde y', P.y + Ld.y * 2.5, 'foco', FOC)
# ================= BANDA DE NUCA Y BARBUQUEJO =================
def rim_z(dr):   # z del borde del casquillo en la direccion horizontal dr
    psi = math.atan2((dr.dot(Vector((-1, 0, 0)))) / RX, dr.dot(Vector((0, 1, 0))) / RY)
    return O.z - S * RY * math.cos(psi)
def hug(ang_deg, z=None, off=0.45, drop=1.0, c=(0.5, -0.8)):
    ar = math.radians(ang_deg); dr = Vector((math.sin(ar), math.cos(ar), 0))
    zz = z if z is not None else rim_z(dr) - drop
    o = Vector((c[0], c[1], zz)) + dr * 25; dist, hp, nn = ray_n(T_HEADR, o, -dr, 40)
    return (None, dr) if dist is None else (hp + dr * off, dr)
pts, nr = [], []
for ang in range(-110, 111, 11):
    p, dr = hug(ang, None, 0.5, 1.0)
    if p: pts.append(p); nr.append(dr)
bm = bmesh.new(); ribbon(bm, pts, nr, 1.5, 0.5); add('c7_banda_nuca', bm, MX['cuero'], HEAD, smooth=False, recalc=False)
bm = bmesh.new(); R_, L_ = [], []
for ang, z in ((-62, None), (-72, 89.9), (-80, 88.5), (-90, 87.9), (-102, 88.6), (-112, 89.8), (-118, None)):
    p, dr = hug(ang, z, 0.5, 0.4)
    if p: R_.append((p, dr))
ribbon(bm, [p for p, _ in R_], [dr for _, dr in R_], 1.2, 0.4)
for ang, z in ((46, None), (56, 89.2), (62, 87.6), (66, 86.2), (68, 85.3)):
    p, dr = hug(ang, z, 0.5, 0.4)
    if p: L_.append((p, dr))
ribbon(bm, [p for p, _ in L_], [dr for _, dr in L_], 1.2, 0.4); add('c7_barbuquejo', bm, MX['cuero'], HEAD, smooth=False, recalc=False)
# ================= GASOGENO-DEDAL 14A =================
def fit_cyl(T, c0, dr, R, zs, margin):
    dr = Vector(dr).normalized(); side = dr.cross(Vector((0, 0, 1))).normalized(); best = -1e9
    for z in zs:
        for lat in (-R, -.7 * R, -.35 * R, 0, .35 * R, .7 * R, R):
            o = Vector((c0.x, c0.y, z)) + dr * 40 + side * lat; dist, hp, nn = ray_n(T, o, -dr, 80)
            if dist is not None: best = max(best, 40 - dist + math.sqrt(max(R * R - lat * lat, 0)))
    return Vector((c0.x, c0.y, 0)) + dr * (best + margin)
GR = 8.5; GZ0 = 53.0
GC = fit_cyl(T_TOR, Vector((6.0, 0.8, 0)), (0, 1, 0), GR, [GZ0 + k * 2 for k in range(12)], -0.35); GC.z = GZ0
prof = [(0.01, 0), (GR, 0), (GR, 18.4), (GR - 0.5, 19.8), (GR - 1.8, 21.0), (GR - 4.2, 21.8), (0.01, 22.0)]
bm = bmesh.new(); revolve(bm, prof, GC, Vector((0, 0, 1)), seg=28)
for zz in (2.2, 4.2, 15.5):   # costuras de chapa remachada (anillos)
    revolve(bm, [(0.01, zz), (GR + .3, zz), (GR + .3, zz + .5), (0.01, zz + .5)], GC, Vector((0, 0, 1)), seg=28)
GW = None
def torso_w(p):
    cz = ob('v4_coraza'); acc = {}; tot = 0; kd = KDTree(len(cz.data.vertices))
    for vv in cz.data.vertices: kd.insert(vv.co / MM, vv.index)
    kd.balance()
    for _, i, dd in kd.find_n(p, 6):
        w_ = 1 / (dd + .3) ** 2; tot += w_
        for g in cz.data.vertices[i].groups:
            nme = cz.vertex_groups[g.group].name
            if nme in BONES: acc[nme] = acc.get(nme, 0) + g.weight * w_
    z = sum(acc.values()); return {k: x / z for k, x in acc.items() if x / z > 1e-3}
# pesos del coraza en REST: se evaluan en el punto REST equivalente (inversa de la piel de spine_03)
GCr = MB['spine_03'].inverted() @ (GC * MM); GW = torso_w(GCr / MM + Vector((0, 0, 11))); s_ = sum(GW.values()); GW = {k: x / s_ for k, x in GW.items()}
print('[A] pesos gasogeno', {k: round(x, 2) for k, x in GW.items()})
add('c7_gasogeno', bm, MX['acero'], GW)
bm = bmesh.new(); revolve(bm, [(0.01, -0.3), (GR + .3, -0.3), (GR + .3, 1.4), (GR - .2, 2.0), (0.01, 2.0)], GC, Vector((0, 0, 1)), seg=24)
for ang in (0.6, 2.1, 3.9, 5.2): revolve(bm, [(0.01, 0), (0.8, 0), (0.8, 3.0 + ang), (0.01, 3.0 + ang)], GC + Vector((math.cos(ang) * (GR - .4), math.sin(ang) * (GR - .4), 2.0)), Vector((0, 0, 1)), seg=6)
add('c7_gasogeno_cal', bm, MX['cal'], GW)
VB = GC + Vector((2.5, 0.8, 21.0)); Vd = Vector((0.2, 0.1, 1)).normalized()
bm = bmesh.new(); revolve(bm, [(0.01, -0.5), (2.0, -0.5), (2.0, 1.2), (1.2, 1.4), (1.2, 5.6), (0.8, 5.8), (0.01, 6.0)], VB, Vd, seg=12); add('c7_gasogeno_valvula', bm, MX['acero'], GW)
# tubo: valvula -> espalda -> nuca (con holgura) -> casco (lado izquierdo) -> parte trasera del reflector
vt_ = VB + Vd * 6.0
def hel(h, phi, off): phi = math.radians(phi); return O + d * h + u * math.cos(phi) * (RY + off) + v * math.sin(phi) * (RX + off)
def back_y(x, z):
    dist, hp, nn = ray_n(T_TOR, Vector((x, 40, z)), Vector((0, -1, 0)), 80); return 40 - dist if dist is not None else GC.y
END = P + Vector((2.4, 0.3, -0.6))
NAPE = hel(1.3, -22, 1.0)   # donde el tubo se une al casco, abajo y atras
helpts = [NAPE, hel(3.4, -55, 1.15), hel(5.2, -90, 1.15), hel(6.4, -125, 1.15), hel(6.6, -150, 1.2), END + Vector((0, 1.3, 0.2))]
def zone_path(A):   # de la salida de la valvula (torso) a la nuca: una S con holgura; se ajusta A para que sobren 6-8 mm
    n = 12; pts = []
    for k in range(n + 1):
        t = k / n; b = vt_.lerp(NAPE, t); w = math.sin(2 * math.pi * t) * A; bump = math.sin(math.pi * t) * (0.0 + 0.3 * A)
        pts.append(Vector((b.x + w, back_y(b.x, b.z) + 1.6 + bump if b.z < 86 else b.y + bump, b.z)))
    pts[0] = vt_; pts[-1] = NAPE; return pts
def plen(pts): return sum((pts[i + 1] - pts[i]).length for i in range(len(pts) - 1))
def zone_slack(A):
    pts = catmull(zone_path(A), 3); return plen(pts) - (NAPE - vt_).length, pts
lo, hi = 0.0, 8.0
for _ in range(16):
    mid = (lo + hi) / 2; sl, _p = zone_slack(mid)
    if sl < 7.0: lo = mid
    else: hi = mid
sl, zp = zone_slack(lo); rest = catmull(helpts, 3); path = zp + rest[1:]; ia = 0; ib = len(zp) - 1
print('[A] tubo amplitud', round(lo, 2), 'holgura zona cuello', round(sl, 2), 'ib', ib, len(path))
path = [push_out(T_ALL, p, (0.5, -0.8, 0), 1.05) if i < ib else p for i, p in enumerate(path)]
bm = bmesh.new(); rings = tube(bm, path, 1.0, seg=8); n_ = len(path)
Wt = []; sg = 8
for i in range(n_ * sg + 2):
    r_ = min(i // sg, n_ - 1) if i < n_ * sg else (0 if i == n_ * sg else n_ - 1); s = sstep((r_ - ia) / max(ib - ia, 1)); Wt.append({'spine_03': (1 - s) ** 2, 'neck_01': 2 * s * (1 - s), 'head': s * s})
add('c7_gasogeno_tubo', bm, MX['goma'], Wt)
bm = bmesh.new()
for z in (57.5, 70.0):   # correas por la mitad trasera del torso hasta los costados
    pts = []
    for ang in range(-80, 81, 10):
        ar = math.radians(ang); dr = Vector((math.sin(ar), math.cos(ar), 0)); dist, hp, nn = ray_n(T_TOR, Vector((0.3, 0.8, z)) + dr * 40, -dr, 60)
        if dist is not None: pts.append(hp + dr * 0.55)
    ribbon(bm, pts, [Vector((p.x - 0.3, p.y - 0.8, 0)).normalized() for p in pts], 1.3, 0.5)
add('c7_gasogeno_correas', bm, MX['cuero'], GW, smooth=False, recalc=False)
# ================= CARTUCHOS 15A (fusibles 5x20) =================
bg, bc, bk, bl = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(); CR = 2.6; WCT = None
for ang, full in ((100.0, True), (115.0, False)):
    ar = math.radians(ang); dr = Vector((-math.sin(ar), -math.cos(ar), 0))
    cc = fit_cyl(T_TOR, Vector((0.3, 0.8, 0)), dr, CR, [47 + k * 2.0 for k in range(10)], -0.25); cc.z = 46.0
    revolve(bg, [(0.01, 1.0), (2.5, 1.0), (2.5, 19.0), (0.01, 19.0)], cc, Vector((0, 0, 1)), seg=10)
    for hh in (0.0, 19.0): revolve(bk, [(0.01, hh), (CR, hh), (CR, hh + 1.0), (0.01, hh + 1.0)], cc, Vector((0, 0, 1)), seg=10)
    ln = 17.0 if full else 8.0; revolve(bc, [(0.01, 1.0), (2.0, 1.0), (2.0, 1.0 + ln), (0.01, 1.0 + ln)], cc, Vector((0, 0, 1)), seg=8)
    dist, hp, nn = ray_n(T_TOR, Vector((cc.x, cc.y, 50.5)) - dr * 0 + dr * 12, -dr, 30)
    if dist is not None: tube(bl, [hp + dr * 0.1 + Vector((0, 0, 48.7 - hp.z)), cc + Vector((0, 0, 2.7))], 1.0, seg=6, cap=True)
    ring = [Vector((cc.x, cc.y, 48.3))]
    pass
CW = {'pelvis': 0.0}
cw = torso_w(Vector((0, 0.3, 50)))   # pesos de la cintura (coraza cerca del cinturon)
s_ = sum(cw.values()); cw = {k: x / s_ for k, x in cw.items()}
add('c7_cartuchos_vidrio', bg, MX['vidrio_fus'], cw); add('c7_cartuchos_carburo', bc, MX['carburo'], cw); add('c7_cartuchos_casquillos', bk, MX['acero'], cw); add('c7_cartuchos_lazos', bl, MX['cuero'], cw, smooth=False)
# ================= HUECO DE LA BARRENA (solo el socket, 16A va en T-630.6c8) =================
bx, bz = -10.0, 68.0; by = back_y(bx, bz); tilt = math.radians(15)
attach_empty('barrena_socket', Vector((bx, by + 0.5, bz)), Matrix.Rotation(tilt, 3, 'X').to_euler(), 'spine_03', size=0.006, kind='ARROWS')
# ================= REPARACIONES: hebilla rigida y pesos del tubo del geofono =================
beb = ob('v4_hebilla'); kd = KDTree(len(ob('v4_cinturon').data.vertices)); cin = ob('v4_cinturon')
for vv in cin.data.vertices: kd.insert(vv.co / MM, vv.index)
kd.balance(); cen = sum((vv.co / MM for vv in beb.data.vertices), Vector()) / len(beb.data.vertices); acc = {}; tot = 0
for _, i, dd in kd.find_n(cen, 8):
    w_ = 1 / (dd + .3) ** 2; tot += w_
    for g in cin.data.vertices[i].groups:
        nme = cin.vertex_groups[g.group].name
        if nme in BONES: acc[nme] = acc.get(nme, 0) + g.weight * w_
z = sum(acc.values()); HW = {k: x / z for k, x in acc.items() if x / z > 1e-3}; z = sum(HW.values()); HW = {k: x / z for k, x in HW.items()}
print('[A] hebilla rigida con pesos', {k: round(x, 2) for k, x in HW.items()})
PB = posed(beb); beb.vertex_groups.clear()
for i, vv in enumerate(beb.data.vertices): vv.co = PB[i]
unskin(beb, HW); setw(beb, HW)
tb = ob('v4_geofono_tubo'); PT = posed(tb); NW = []
for vv in tb.data.vertices:
    g = {tb.vertex_groups[q.group].name: q.weight for q in vv.groups if tb.vertex_groups[q.group].name in BONES and q.weight > 0}; z = sum(g.values()); NW.append({k: x / z for k, x in g.items()})
tb.vertex_groups.clear()
for i, vv in enumerate(tb.data.vertices): vv.co = PT[i]
unskin(tb, NW); setw(tb, NW)
# ================= PELO: quitar las tarjetas tapadas por el casco; copia completa oculta =================
hc = ob('hair_cards'); PH = posed(hc)
full = hc.copy(); full.data = hc.data.copy(); full.name = 'hair_cards_full'; full.data.name = 'hair_cards_full'
CH_ = bpy.data.collections.new('_cabeza_completa_oculta'); bpy.context.scene.collection.children.link(CH_); CH_.objects.link(full)
for c in list(full.users_collection):
    if c != CH_: c.objects.unlink(full)
full.hide_render = True; full.hide_viewport = True; bpy.context.view_layer.layer_collection.children['_cabeza_completa_oculta'].exclude = True
def in_helm(p):
    q = p - O; h = q.dot(d); aa = q.dot(u); bb = q.dot(v)
    if not (-1.0 <= h <= 14.6): return False
    rr = 5.3 if h <= 8.5 else max(1.0, 2.2 + 4.0 * math.sqrt(max(0, 1 - ((h - 8.5) / 6.0) ** 2)) - 0.9)
    return (aa / KY) ** 2 + bb ** 2 < rr * rr
def hidden_face(f, P):
    pts = [P[i] for i in f]
    if not all(in_helm(p) for p in pts): return False
    c = sum(pts, Vector()) / len(pts); cm = c / MM
    return not ((cm - O).dot(u) < -2.0 and cm.z < 97.5)
bmH = bmesh.new(); bmH.from_mesh(hc.data); bmH.faces.ensure_lookup_table()
dele = [f for f in bmH.faces if hidden_face([vv.index for vv in f.verts], [p / MM for p in PH])]
print('[A] pelo: tarjetas', len(bmH.faces), 'quitadas', len(dele)); bmesh.ops.delete(bmH, geom=dele, context='FACES')
bmesh.ops.delete(bmH, geom=[vv for vv in bmH.verts if not vv.link_faces], context='VERTS'); bmH.to_mesh(hc.data); bmH.free()
bpy.context.view_layer.update()
for o in NEW: print('[T]', o.name.ljust(26), tris(o))
print('[T] hair_cards', tris(hc), 'beard', tris(ob('beard_strands')), 'brow', tris(ob('brow_strands')))
for o in bpy.data.objects:
    if o.type == 'MESH': o.data.update()
bpy.ops.wm.save_as_mainfile(filepath=OUT); print('[A] guardado', OUT)
