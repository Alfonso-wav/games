# T-630.6c9 b10: repaso del equipo CARBURO (variante A) sobre tiny_human_v4_common.blend. Reentrante: siempre parte del comun.
# blender -b --python b10_build.py -- <comun.blend> <salida.blend>
# Cambios sobre c7: cartuchos al cinturon (costado derecho, fusibles con lazos), holgura casco-rodete, reflector con degradado
# de hollin (sin corte por z), deposito-dedal con hoyuelos/costura/tapa/costra de cal, canto del casco por bisect, hebilla rectangular.
# Todo se construye en POSE y se des-deforma a REST con la inversa de la matriz de piel de cada vertice.
import sys, math, os
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c1")
from rlib import *
from mathutils.kdtree import KDTree
from mathutils import noise as mnoise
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
lin = lambda h: tuple(((int(h[i:i + 2], 16) / 255.0) ** 2.2) for i in (1, 3, 5)) + (1.0,)
# ---------- materiales (HEX del brief, planos) ----------
MX = {'laton': MT('c2_laton'), 'roce': MT('v5_laton_roce'), 'acero': MT('c2_acero'), 'cuero': MT('c2_cuero'), 'goma': MT('c2_goma'),
      'reflector': mat('#8C8F93', .45, .6, name='c7_reflector'), 'vidrio': mat('#1F2022', .15, 0, name='c7_vidrio'),
      'fieltro': mat('#4A4640', .95, 0, name='c7_fieltro'), 'cal': mat('#A8A498', .9, 0, name='c7_cal'), 'carburo': mat('#777570', .85, 0, name='c7_carburo'),
      'vidrio_fus': mat('#8E9A98', .2, 0, name='c7_vidrio_fusible'), 'llama': mat('#FFB060', .5, 0, emit=('#FF9A40', 14.0), name='c7_llama')}
_nt = MX['reflector'].node_tree; _pb = next(n for n in _nt.nodes if n.type == 'BSDF_PRINCIPLED'); _vc = _nt.nodes.new('ShaderNodeVertexColor'); _vc.layer_name = 'hollin'
_nt.links.new(_vc.outputs['Color'], _pb.inputs['Base Color'])
_pf = next(n for n in MX['vidrio_fus'].node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); _pf.inputs['Alpha'].default_value = 0.35
try: MX['vidrio_fus'].surface_render_method = 'BLENDED'
except Exception: pass
COLL = get_coll('equipo_carburo')
# ---------- arboles ----------
CLOTH = lambda n: n.startswith(('v4_coraza', 'v4_rodete', 'v4_hombrera', 'v4_yugo', 'v4_cinturon', 'v4_diagonal', 'v4_parche', 'v4_grapas', 'v4_correa'))
T_TOR, _ = bvh_of(objs_where(CLOTH))
T_BODYC, _ = bvh_of(objs_where(lambda n: CLOTH(n) or n == 'outfit_trousers'))
T_BELT, _ = bvh_of([ob('v4_cinturon')])
T_ALL, _ = bvh_of([o for o in bpy.data.objects if o.type == 'MESH' and o.users_collection and o.users_collection[0].name in ('cuerpo', 'ropa_comun') and not o.name.startswith(('hair', 'beard', 'brow', 'eye'))])
bmh = bmesh.new(); bo = ob('TinyHuman_body'); oe = bo.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); me.transform(oe.matrix_world); bmh.from_mesh(me); oe.to_mesh_clear()
bmesh.ops.delete(bmh, geom=[f for f in bmh.faces if min(v.co.z for v in f.verts) < 0.083], context='FACES'); bmesh.ops.triangulate(bmh, faces=bmh.faces); T_HEAD = BVHTree.FromBMesh(bmh)
bmr = bmh.copy()
for o in objs_where(lambda n: n.startswith('v4_rodete')):
    oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); me.transform(oe.matrix_world); bmr.from_mesh(me); oe.to_mesh_clear()
bmesh.ops.triangulate(bmr, faces=bmr.faces); T_HEADR = BVHTree.FromBMesh(bmr)
NEW = []   # objetos nuevos (para informe)
def add(name, bm, m, W, smooth=True, recalc=True, t=None, off=-1.0):
    o = new_obj(name, bm, m, COLL, smooth, recalc)
    if t: solid(o, t, off)
    bind(o, W); NEW.append(o); return o
HEAD = {'head': 1.0}
# ================= CASCO E14 =================
S, C = math.sin(math.radians(22)), math.cos(math.radians(22))
O = Vector((0.5, -0.8, 91.05)); d = Vector((0, S, C)); u = d.cross(Vector((1, 0, 0))).normalized(); v = d.cross(u).normalized()   # c9: +0,25 mm en z (holgura con el rodete)
RX, RY = 6.3, 7.65; KY = RY / RX; SEG = 24
def ell(bm):
    for vt in bm.verts: q = vt.co - O; vt.co = vt.co + u * (u.dot(q)) * (KY - 1)
def cutfront(bm, zmax=97.5):
    # c9: canto limpio. Se parte la malla por los dos planos del recorte (z=zmax y u=-2) y luego se borra la region, sin escalera de caras
    for pco, pno in ((Vector((0, 0, zmax)), Vector((0, 0, 1))), (O + u * -2.0, u)):
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=pco, plane_no=pno)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if (f.calc_center_median() - O).dot(u) < -2.0 - 1e-4 and f.calc_center_median().z < zmax - 1e-4], context='FACES')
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
bm = bmesh.new(); NR = 11; rings = []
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
bm = bmesh.new(); revolve(bm, [(5.45, 0.0), (5.45, 6.0), (5.0, 8.0)], O, d, seg=SEG); ell(bm); cutfront(bm); add('c7_casco_forro', bm, MX['fieltro'], HEAD, recalc=False, t=.6)
T_HELM, _ = bvh_of(objs_where(lambda n: n.startswith('c7_casco_')))
# ================= LAMPARA 13A =================
dist, hit, _n = ray_n(T_HELM, Vector((0.5, -30, 100.9)), Vector((0, 1, 0)), 60)
Ld = Vector((0, -1, 0)); HY = -30 + dist; P = Vector((0.5, HY - 2.5, 100.9))
prof = [(0.01, 0), (2.0, 0.1), (3.3, 0.7), (4.0, 1.5), (4.2, 2.5), (3.8, 2.5), (3.2, 1.95), (2.5, 1.34), (1.6, 0.81), (0.01, 0.45)]
bm = bmesh.new(); revolve(bm, prof, P, Ld, seg=20)
o_ref = new_obj('c7_lampara_reflector', bm, MX['reflector'], COLL)
# c9: una sola copa continua; el hollin es un degradado suave (color de vertice) que sube desde la llama, sin corte por z
ca = o_ref.data.color_attributes.new('hollin', 'FLOAT_COLOR', 'POINT'); CLEAN, SOOT = lin('#8C8F93'), lin('#2B2926')
for i, vv in enumerate(o_ref.data.vertices):
    p = vv.co / MM; hh = max(0.0, min(1.0, Ld.dot(p - P) / 2.5)); rr = math.hypot(p.x - P.x, p.z - (P.z + 2.0))
    s = sstep(1.0 - rr / 5.2) * (1.0 - 0.6 * hh) * (0.8 + 0.3 * mnoise.noise(Vector((p.x * 0.8, p.y * 0.8, p.z * 0.8)))); s = max(0.0, min(1.0, s))
    ca.data[i].color = tuple(CLEAN[k] * (1 - s) + SOOT[k] * s for k in range(3)) + (1.0,)
bind(o_ref, HEAD); NEW.append(o_ref)
WC = P + Vector((-5.6, -0.6, 0.3)); XA = Vector((1, 0, 0))
bm = bmesh.new(); revolve(bm, [(0.01, -0.5), (2.3, -0.5), (2.3, 0.5), (0.01, 0.5)], WC, XA, seg=14)
for k in range(12):
    ang = 2 * math.pi * k / 12; box(bm, WC + Vector((0, math.sin(ang), math.cos(ang))) * 2.4, (0.9, 0.55, 0.55), Matrix.Rotation(-ang, 3, 'X'))
revolve(bm, [(0.01, -1.0), (0.4, -1.0), (0.4, 1.0), (0.01, 1.0)], WC, XA, seg=8); add('c7_lampara_rueda', bm, MX['reflector'], HEAD)
bm = bmesh.new()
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
def rim_z(dr):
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
GR = 8.5; GZ0 = 53.0; ZV = Vector((0, 0, 1))
GC = fit_cyl(T_TOR, Vector((6.0, 0.8, 0)), (0, 1, 0), GR, [GZ0 + k * 2 for k in range(12)], -0.2); GC.z = GZ0
# --- cuerpo: rejilla propia con hoyuelos (picado), abolladuras y ovalidad solo hacia dentro ---
NC, NRW, ZB, ZT = 28, 13, 1.4, 17.0; TS = 1.0   # TS = angulo de la costura
PITS = []
for j in range(1, NRW, 2):
    for i in range(NC):
        if i % 2 == (j // 2) % 2 and abs(2 * math.pi * i / NC - TS) > 0.22: PITS.append((2 * math.pi * i / NC, ZB + (ZT - ZB) * j / (NRW - 1)))
DENTS = [(1.9, 9.0, 3.2, 1.5), (4.4, 13.0, 1.8, 0.9)]
def rad(th, z):
    r = GR - 0.12 * (0.5 + 0.5 * math.cos(2 * th - 0.6))
    for tp, zp in PITS:
        dt = (th - tp + math.pi) % (2 * math.pi) - math.pi; q = (GR * dt) ** 2 + (z - zp) ** 2
        if q < 9.0: r -= 0.6 * math.exp(-q / (2 * 0.85 ** 2))
    for td, zd, sg, dp in DENTS:
        dt = (th - td + math.pi) % (2 * math.pi) - math.pi; q = (GR * dt) ** 2 + (z - zd) ** 2; r -= dp * math.exp(-q / (2 * sg * sg))
    return r
def cyl_pt(th, r, z): return GC + Vector((r * math.cos(th), r * math.sin(th), z - GC.z + GC.z)) - Vector((0, 0, GC.z)) + Vector((0, 0, GC.z)) * 0 + Vector((0, 0, 0))
def gp(th, r, z): return Vector((GC.x + r * math.cos(th), GC.y + r * math.sin(th), GC.z + z))
bm = bmesh.new(); R_ = []
for j in range(NRW):
    z = ZB + (ZT - ZB) * j / (NRW - 1); R_.append([bm.verts.new(gp(2 * math.pi * i / NC, rad(2 * math.pi * i / NC, z), z)) for i in range(NC)])
for j in range(NRW - 1):
    for i in range(NC): bm.faces.new((R_[j][i], R_[j][(i + 1) % NC], R_[j + 1][(i + 1) % NC], R_[j + 1][i]))
bm_body = bm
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
GCr = MB['spine_03'].inverted() @ (GC * MM); GW = torso_w(GCr / MM + Vector((0, 0, 11))); s_ = sum(GW.values()); GW = {k: x / s_ for k, x in GW.items()}
print('[A] pesos gasogeno', {k: round(x, 2) for k, x in GW.items()})
add('c7_gasogeno', bm_body, MX['acero'], GW)
# base (brida) y tapa con cordon rodado, hombro, collar y plato
bm = bmesh.new(); revolve(bm, [(0.01, -0.3), (GR + .4, -0.3), (GR + .45, 1.0), (GR + .1, 1.7), (0.01, 1.7)], GC, ZV, seg=20)
revolve(bm, [(GR - .5, 16.4), (GR + .45, 16.9), (GR + .5, 17.9), (GR + .1, 18.4), (GR - .7, 19.2), (GR - 1.8, 20.5), (GR - 3.4, 21.5), (GR - 3.4, 22.4), (GR - 4.0, 22.8), (GR - 6.0, 22.8), (0.01, 22.9)], GC, ZV, seg=20)
add('c7_gasogeno_tapa', bm, MX['laton'], GW)
# costura vertical elevada y remaches
bm = bmesh.new(); w_ = 0.55 / GR; rows = []
for j in range(NRW):
    z = ZB + (ZT - ZB) * j / (NRW - 1); rr = rad(TS, z)
    rows.append([bm.verts.new(gp(TS + dt, r_, z)) for dt, r_ in ((-w_, rr - .1), (-w_ * .8, rr + .55), (w_ * .8, rr + .55), (w_, rr - .1))])
for j in range(NRW - 1):
    for k in range(3): bm.faces.new((rows[j][k], rows[j][k + 1], rows[j + 1][k + 1], rows[j + 1][k]))
for k in range(4):
    z = 3.0 + 3.6 * k; rr = rad(TS, z); radial = Vector((math.cos(TS), math.sin(TS), 0))
    revolve(bm, [(0.01, 0), (0.6, 0), (0.55, 0.3), (0.01, 0.45)], gp(TS, rr + .5, z), radial, seg=6)
add('c7_gasogeno_costura', bm, MX['acero'], GW, smooth=False)
# costra de cal irregular: lenguas de hasta ~6 mm, adelgaza hacia el borde roto
bm = bmesh.new(); KR = 4; cr = []
for i in range(NC):
    th = 2 * math.pi * i / NC
    L = 0.9 + 3.6 * max(0.0, 0.55 * math.sin(2.3 * th + 0.7) + 0.35 * math.sin(5.1 * th + 2.0) + 0.25 * math.sin(9.7 * th)) + 0.4 * mnoise.noise(Vector((th * 3.1, 1.7, 0.3)))
    col = []
    for k in range(KR):
        t = k / (KR - 1); z = 16.3 - max(L, 0.8) * t; thk = 0.24 * (1 - 0.9 * t * t) + 0.07 * mnoise.noise(Vector((th * 4.0, z * 0.7, 2.0)))
        col.append(bm.verts.new(gp(th, rad(th, z) + max(thk, 0.02), z)))
    cr.append(col)
for i in range(NC):
    for k in range(KR - 1): bm.faces.new((cr[i][k], cr[(i + 1) % NC][k], cr[(i + 1) % NC][k + 1], cr[i][k + 1]))
add('c7_gasogeno_cal', bm, MX['cal'], GW)
VB = GC + Vector((2.5, 0.8, 22.6)); Vd = Vector((0.2, 0.1, 1)).normalized()
bm = bmesh.new(); revolve(bm, [(0.01, -0.5), (2.2, -0.5), (2.2, 1.0), (0.01, 1.0)], VB, Vd, seg=6)
revolve(bm, [(0.01, 0.8), (1.2, 0.8), (1.2, 5.6), (0.8, 5.8), (0.01, 6.0)], VB, Vd, seg=10)
revolve(bm, [(0.01, 4.4), (2.3, 4.4), (2.3, 5.0), (0.01, 5.0)], VB, Vd, seg=10); add('c7_gasogeno_valvula', bm, MX['acero'], GW)
vt_ = VB + Vd * 6.0
def hel(h, phi, off): phi = math.radians(phi); return O + d * h + u * math.cos(phi) * (RY + off) + v * math.sin(phi) * (RX + off)
def back_y(x, z):
    dist, hp, nn = ray_n(T_TOR, Vector((x, 40, z)), Vector((0, -1, 0)), 80); return 40 - dist if dist is not None else GC.y
END = P + Vector((2.4, 0.3, -0.6))
NAPE = hel(1.3, -22, 1.0)
helpts = [NAPE, hel(3.4, -55, 1.15), hel(5.2, -90, 1.15), hel(6.4, -125, 1.15), hel(6.6, -150, 1.2), END + Vector((0, 1.3, 0.2))]
def zone_path(A):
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
for z in (57.5, 70.0):
    pts = []
    for ang in range(-80, 81, 10):
        ar = math.radians(ang); dr = Vector((math.sin(ar), math.cos(ar), 0)); dist, hp, nn = ray_n(T_TOR, Vector((0.3, 0.8, z)) + dr * 40, -dr, 60)
        if dist is not None: pts.append(hp + dr * 0.55)
    ribbon(bm, pts, [Vector((p.x - 0.3, p.y - 0.8, 0)).normalized() for p in pts], 1.3, 0.5)
add('c7_gasogeno_correas', bm, MX['cuero'], GW, smooth=False, recalc=False)
# ================= CARTUCHOS 15A: fusibles de vidrio 5x20 en el cinturon, costado derecho, con lazos =================
bg, bc, bk, bl = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(); CR = 2.6; CZ0 = 38.0; CART = []
for ang, full in ((-110.0, True), (-88.0, False)):
    ar = math.radians(ang); dr = Vector((math.sin(ar), math.cos(ar), 0)); side = dr.cross(ZV).normalized()
    cc = fit_cyl(T_BODYC, Vector((0.3, 0.8, 0)), dr, CR, [CZ0 + k * 2.0 for k in range(11)], 0.05); cc.z = CZ0; CART.append(cc.copy())
    revolve(bg, [(0.01, 3.0), (2.45, 3.0), (2.45, 17.0), (0.01, 17.0)], cc, ZV, seg=8)
    for h0, h1 in ((0.0, 3.0), (17.0, 20.0)):
        pf = [(0.01, h0), (CR - .3, h0), (CR, h0 + .3), (CR, h1), (0.01, h1)] if h0 == 0.0 else [(0.01, h0), (CR, h0), (CR, h1 - .3), (CR - .3, h1), (0.01, h1)]
        revolve(bk, pf, cc, ZV, seg=8)
    tube(bk, [cc + Vector((0, 0, 3.2)), cc + Vector((0, 0, 16.8))], 0.14, seg=4)
    ln = 13.6 if full else 6.4; revolve(bc, [(0.01, 3.2), (2.0, 3.2), (2.0, 3.2 + ln), (0.01, 3.2 + ln)], cc, ZV, seg=8)
    zl = 48.8; ptsl, nl = [], []
    def belt_pt(s):
        q = cc + side * s; q.z = zl; dist, hp, nn = ray_n(T_BELT, q + dr * 6, -dr, 14)
        return None if dist is None else hp + dr * 0.6
    for s in (-(CR + 3.0), -(CR + 1.5)):
        b_ = belt_pt(s)
        if b_: ptsl.append(b_); nl.append(dr)
    for phi in range(-100, 101, 25):
        n_ = dr * math.cos(math.radians(phi)) + side * math.sin(math.radians(phi)); p_ = cc + n_ * (CR + 0.5); p_.z = zl; ptsl.append(p_); nl.append(n_)
    for s in (CR + 1.5, CR + 3.0):
        b_ = belt_pt(s)
        if b_: ptsl.append(b_); nl.append(dr)
    ribbon(bl, ptsl, nl, 3.0, 0.5)
mid = (CART[0] + CART[1]) / 2; cw = torso_w(Vector((mid.x, mid.y, 48.0))); s_ = sum(cw.values()); cw = {k: x / s_ for k, x in cw.items()}
add('c7_cartuchos_vidrio', bg, MX['vidrio_fus'], cw); add('c7_cartuchos_carburo', bc, MX['carburo'], cw); add('c7_cartuchos_casquillos', bk, MX['acero'], cw); add('c7_cartuchos_lazos', bl, MX['cuero'], cw, smooth=False, recalc=False)
print('[A] cartuchos centros', [tuple(round(x, 2) for x in c_) for c_ in CART])
# ================= HUECO DE LA BARRENA (solo el socket, 16A va en T-630.6c8) =================
bx, bz = -10.0, 68.0; by = back_y(bx, bz); tilt = math.radians(15)
attach_empty('barrena_socket', Vector((bx, by + 0.5, bz)), Matrix.Rotation(tilt, 3, 'X').to_euler(), 'spine_03', size=0.006, kind='ARROWS')
# ================= REPARACIONES: hebilla rectangular y paralela al cinturon; pesos del tubo del geofono =================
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
def ybelt(x, z):
    dist, hp, nn = ray_n(T_BELT, Vector((x, -40, z)), Vector((0, 1, 0)), 80); return -40 + dist if dist is not None else -10.2
def bar(bm, p0, p1, wid, th):
    ax = (p1 - p0); l1 = ax.cross(Vector((0, 1, 0))).normalized() * wid / 2; l2 = ax.cross(l1).normalized() * th / 2; vs = []
    for e in (p0, p1):
        vs.append([bm.verts.new(e + l1 * s1 + l2 * s2) for s1, s2 in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for k in range(4): bm.faces.new((vs[0][k], vs[0][(k + 1) % 4], vs[1][(k + 1) % 4], vs[1][k]))
    bm.faces.new(vs[0][::-1]); bm.faces.new(vs[1])
ZC = 49.8; HX, HZ, BW, TH = 5.3, 3.5, 1.3, 0.9; bm = bmesh.new()
def bp(x, z, dy=0.0): return Vector((x, ybelt(x, z) - 0.35 + dy, z))
for zz in (ZC - HZ + BW / 2, ZC + HZ - BW / 2):
    xs = [-HX + BW / 2 + k * (2 * HX - BW) / 3 for k in range(4)]
    for k in range(3): bar(bm, bp(xs[k], zz), bp(xs[k + 1], zz), BW, TH)
for xx in (-HX + BW / 2, HX - BW / 2):
    bar(bm, bp(xx, ZC - HZ + BW), bp(xx, ZC + HZ - BW), BW, TH)
bar(bm, bp(1.8, ZC - HZ + BW), bp(1.8, ZC + HZ - BW), 1.0, TH)
bar(bm, bp(-HX + BW, ZC, -0.55), bp(2.6, ZC, -0.55), 0.7, 0.6)
bm.normal_update(); beb.vertex_groups.clear(); beb.data.clear_geometry(); bm.to_mesh(beb.data); bm.free()
for vv in beb.data.vertices: vv.co = vv.co * MM
for pp in beb.data.polygons: pp.use_smooth = False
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
print('[T] hebilla', tris(beb), 'hair_cards', tris(hc), 'beard', tris(ob('beard_strands')), 'brow', tris(ob('brow_strands')))
for o in bpy.data.objects:
    if o.type == 'MESH': o.data.update()
bpy.ops.wm.save_as_mainfile(filepath=OUT); print('[A] guardado', OUT)
