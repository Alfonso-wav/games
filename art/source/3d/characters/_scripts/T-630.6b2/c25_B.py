# T-630.6b2 c25: variante B "Dinamo" sobre _work_common.blend. Guarda _work_B.blend
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from rlib import *
from mats import M
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, '_work_common.blend'))
ob = lambda n: bpy.data.objects[n]
Mx = M()
CB = get_coll('B')
TILT = 12
S, C = math.sin(math.radians(TILT)), math.cos(math.radians(TILT))

def catmull(pts, n=8):
    P = [Vector(p) for p in pts]; out = []
    P = [P[0]] + P + [P[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n; t2 = t * t; t3 = t2 * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(P[-2]); return out
def solid(o, t, off=-1.0):
    m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = t * MM; m.offset = off; m.use_even_offset = True
    bpy.context.view_layer.update()
    oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = bpy.data.meshes.new_from_object(oe)
    o.modifiers.remove(m); o.data = me
    for p in me.polygons: p.use_smooth = True
def objs_where(f): return [o for o in bpy.data.objects if o.type == 'MESH' and f(o.name)]
def cube(bm, c, sz, rot=None):
    r = bmesh.ops.create_cube(bm, size=1.0)
    for vt in r['verts']:
        q = Vector((vt.co.x * sz[0], vt.co.y * sz[1], vt.co.z * sz[2]))
        if rot is not None: q = rot @ q
        vt.co = q + Vector(c)
def pivoted(name, bm, mat, coll, pivot):
    for vt in bm.verts: vt.co -= pivot
    o = new_obj(name, bm, mat, coll); o.location = pivot * MM; return o
T_TORSO, _ = bvh_of(objs_where(lambda n: n == 'TinyHuman_body' or n.startswith(('v4_coraza', 'v4_rodete', 'v4_hombrera'))))
T_COR, _ = bvh_of(objs_where(lambda n: n.startswith('v4_coraza')))
bmh = bmesh.new(); bo = ob('TinyHuman_body'); oe = bo.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); me.transform(oe.matrix_world); bmh.from_mesh(me); oe.to_mesh_clear()
bmesh.ops.delete(bmh, geom=[f for f in bmh.faces if min(v.co.z for v in f.verts) < 0.083], context='FACES')
bmesh.ops.triangulate(bmh, faces=bmh.faces); T_HEAD = BVHTree.FromBMesh(bmh)

# ================= CASCO de dedo de guante =================
OZ = float(os.environ.get('OZ', 94.3))
O = Vector((0.5, -0.8, OZ)); d = Vector((0, S, C)); u = d.cross(Vector((1, 0, 0))).normalized(); v = d.cross(u).normalized()
KY = 7.0 / 5.9
PR = [(5.9, -4.0), (5.9, -1.0), (5.75, 2.0), (5.2, 4.5), (4.2, 6.1), (2.5, 7.0), (0.01, 7.4)]
def rprof(h):
    if h <= PR[0][1]: return PR[0][0]
    for (r0, h0), (r1, h1) in zip(PR, PR[1:]):
        if h <= h1: return r0 + (r1 - r0) * (h - h0) / (h1 - h0)
    return 0.01
def hp(h, phi, off=0.45):
    ph = math.radians(phi); r = rprof(h)
    return O + d * (h + (0.35 if h > 5 else 0)) + u * math.cos(ph) * (r * KY + off) + v * math.sin(ph) * (r + off)
bm = bmesh.new(); revolve(bm, PR, O, d, seg=44)
for vt in bm.verts:
    q = vt.co - O; vt.co = vt.co + u * (u.dot(q)) * (KY - 1)
ZCUT = float(os.environ.get('ZCUT', 97.4))   # T-630.6b3: corte frontal por dos planos (borde limpio, no escalonado) para dejar libre la ceja
for pco, pno in ((Vector((0, 0, ZCUT)), Vector((0, 0, 1))), (O + u * -1.5, u)):
    bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces), dist=1e-5, plane_co=pco, plane_no=pno)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if (f.calc_center_median() - O).dot(u) < -1.5 and f.calc_center_median().z < ZCUT], context="FACES")
o = new_obj("v4B_casco_cuero", bm, Mx["leather"], CB, recalc=False); solid(o, 0.8)
# barras de varilla de paraguas (dos, cruzadas en la cupula)
bm = bmesh.new()
for phi0 in (0, 90):
    hs = [3.6, 4.9, 5.9, 6.9, 7.4]
    path = [hp(h, phi0) for h in hs] + [hp(h, phi0 + 180) for h in reversed(hs[:-1])]
    tube(bm, catmull(path, 6), 0.4, seg=6)
new_obj('v4B_casco_barras', bm, Mx['steel'], CB)
T_HELM, _ = bvh_of(objs_where(lambda n: n.startswith('v4B_casco_')))

# ================= LAMPARA ELECTRICA =================
LZ = float(os.environ.get('LZ', 99.9))
dist, hit, _n = ray_n(T_HELM, Vector((0.5, -30, LZ)), Vector((0, 1, 0)), 60)
P = Vector((0.5, -30 + dist + 0.5, LZ)); Ld = Vector((0, -1, 0))
bm = bmesh.new(); revolve(bm, [(0.01, 0), (3.6, 0), (3.6, 1.0), (4.0, 1.2), (4.0, 2.4), (3.6, 2.4), (2.9, 2.3), (2.0, 1.8), (0.9, 1.4), (0.01, 1.3)], P, Ld, seg=28)
new_obj('v4B_lampara_reflector', bm, Mx['steel_bright'], CB)
bm = bmesh.new(); revolve(bm, [(0.01, 0.0), (1.0, 0.2), (1.5, 1.0), (1.5, 4.4), (1.0, 5.6), (0.01, 6.0)], P + Ld * -0.6, Ld, seg=14)
new_obj('v4B_lampara_bombilla', bm, Mx['glass_clear'], CB)
bm = bmesh.new(); revolve(bm, [(0.01, 0), (0.22, 0.2), (0.22, 3.0), (0.01, 3.2)], P + Ld * 1.8, Ld, seg=8)
new_obj('v4B_lampara_filamento', bm, Mx['flame'], CB)
foc = P + Ld * 2.2
e = bpy.data.objects.new('lamp_socket', None); e.empty_display_type = 'SINGLE_ARROW'; e.empty_display_size = 0.004
e.location = foc * MM; e.rotation_euler = Ld.to_track_quat('-Z', 'Y').to_euler(); CB.objects.link(e)
print("[B] lampara P", P, "reflector z min", LZ - 4.0, "max", LZ + 4.0)

# ================= BANDA DE NUCA Y BARBUQUEJO =================
def hug(ang_deg, z, off, c=(0.5, -0.8)):
    a = math.radians(ang_deg); dr = Vector((math.sin(a), math.cos(a), 0)); o = Vector((c[0], c[1], z)) + dr * 25
    dist, hpp, nn = ray_n(T_HEAD, o, -dr, 40)
    if dist is None: return None, dr
    return hpp + dr * off, dr
bm = bmesh.new(); pts, nr = [], []
for a in range(-100, 101, 12):
    p, dr = hug(a, 90.3, 0.45)
    if p: pts.append(p); nr.append(dr)
ribbon(bm, pts, nr, 1.5, 0.5); new_obj('v4B_banda_nuca', bm, Mx['leather'], CB, smooth=False)
bm = bmesh.new(); rp = []
for a, z in ((-65, 91.2), (-72, 90.0), (-78, 88.6), (-90, 88.0), (-104, 88.6), (-112, 90.0), (-118, 91.2)):
    p, dr = hug(a, z, 0.5)
    if p: rp.append((p, dr))
ribbon(bm, [p for p, _ in rp], [dr for _, dr in rp], 1.2, 0.4)
lp = []
for a, z in ((70, 91.2), (74, 89.5), (80, 87.8), (86, 86.8), (95, 87.2)):
    p, dr = hug(a, z, 0.5)
    if p: lp.append((p, dr))
ribbon(bm, [p for p, _ in lp], [dr for _, dr in lp], 1.2, 0.4)
new_obj('v4B_barbuquejo', bm, Mx['leather'], CB, smooth=False)

# ================= DINAMO (motor de juguete) =================
def back_y(x, z):
    dist, hpp, nn = ray_n(T_TORSO, Vector((x, 40, z)), Vector((0, -1, 0)), 80)
    return 40 - dist if dist is not None else None
MX, MZ, MW, MH, MD = 7.0, 60.0, 20.0, 25.0, 15.0     # centro x, z; ancho x, alto z, fondo y
ys = [back_y(MX + a * MW / 2, MZ + b * MH / 2) for a in (-1, 0, 1) for b in (-1, 0, 1)]
yb = max(y for y in ys if y is not None) - 1.6
yf = yb + MD
print("[B] back y dinamo", [round(y, 1) if y is not None else None for y in ys], "cara trasera y", round(yf, 1))
bm = bmesh.new(); cube(bm, (MX, yb + MD / 2, MZ), (MW, MD, MH))
for sx in (-1, 1): cube(bm, (MX + sx * (MW / 2 + 0.0), yb + MD / 2, MZ), (0.6, MD + 0.6, MH + 0.6))
new_obj('v4B_dinamo_carcasa', bm, Mx['steel'], CB)
bm = bmesh.new(); cube(bm, (MX, yf + 0.04, MZ + 3.0), (13.0, 0.2, 9.0))
new_obj('v4B_dinamo_ventana', bm, Mx['glass_black'], CB)
bm = bmesh.new(); revolve(bm, [(0.01, -5.5), (3.4, -5.5), (3.4, 5.5), (0.01, 5.5)], Vector((MX, yf - 0.4, MZ + 3.0)), Vector((1, 0, 0)), seg=16)
for k in range(10): revolve(bm, [(0.01, -0.4), (3.7, -0.4), (3.7, 0.4), (0.01, 0.4)], Vector((MX - 4.5 + k, yf - 0.4, MZ + 3.0)), Vector((1, 0, 0)), seg=16)
new_obj('v4B_dinamo_bobina', bm, Mx['copper'], CB)
# corona (pivote propio), piñon, manivela
CC = Vector((MX - 4.0, yf + 0.2, MZ - 4.5)); PC = CC + Vector((8.5, 0, 0))
Yf = Vector((0, 1, 0))
bm = bmesh.new(); revolve(bm, [(0.01, 0), (5.6, 0), (5.6, 1.0), (0.01, 1.0)], CC, Yf, seg=36)
for k in range(18):
    a = 2 * math.pi * k / 18; rot = Matrix.Rotation(-a, 3, 'Y')
    cube(bm, CC + Vector((math.sin(a) * 6.0, 0.5, math.cos(a) * 6.0)), (1.0, 1.0, 1.1), Matrix.Rotation(a, 3, 'Y'))
for k in range(6):
    a = 2 * math.pi * k / 6 + 0.3
    revolve(bm, [(0.01, 1.0), (0.7, 1.0), (0.7, 1.3), (0.01, 1.3)], CC + Vector((math.sin(a) * 3.2, 0, math.cos(a) * 3.2)), Yf, seg=6)
pivoted('v4B_dinamo_corona', bm, Mx['brass'], CB, CC)
bm = bmesh.new(); revolve(bm, [(0.01, 0), (2.3, 0), (2.3, 1.0), (0.01, 1.0)], PC, Yf, seg=16)
for k in range(8):
    a = 2 * math.pi * k / 8; cube(bm, PC + Vector((math.sin(a) * 2.6, 0.5, math.cos(a) * 2.6)), (0.8, 1.0, 0.8), Matrix.Rotation(a, 3, 'Y'))
pivoted('v4B_dinamo_pinon', bm, Mx['steel_bright'], CB, PC)
bm = bmesh.new(); ang = math.radians(35)
arm = Vector((math.sin(ang) * 9.0, 0, math.cos(ang) * 9.0)); base = CC + Yf * 1.0
tube(bm, [base, base + Yf * 2.4], 0.8, seg=8)
tube(bm, [base + Yf * 2.4, base + Yf * 2.4 + arm], 0.7, seg=8)
revolve(bm, [(0.01, 0), (1.3, 0), (1.3, 2.6), (0.01, 2.6)], base + Yf * 1.6 + arm, Yf, seg=10)
pivoted('v4B_dinamo_manivela', bm, Mx['brass_wear'], CB, CC)
# muelle en la parte alta
bm = bmesh.new()
try:
    helix(bm, Vector((MX + 3.5, yb + MD / 2, MZ + MH / 2)), Vector((0, 0, 1)), 1.6, 1.6, 6.0, 4.0, seg=6, steps_per_turn=12, wire=0.4)
except Exception as ex:
    print("[B] helix fallo", ex); tube(bm, [Vector((MX + 3.5, yb + MD / 2, MZ + MH / 2)), Vector((MX + 3.5, yb + MD / 2, MZ + MH / 2 + 6))], 1.0, seg=6)
new_obj('v4B_dinamo_muelle', bm, Mx['steel_bright'], CB)
# T-630.6b3: rasgos de motor de juguete (no un bloque): escuadras, remaches, rejillas, bornes y patas
bm = bmesh.new()   # escuadras de laton en las cuatro esquinas de la cara trasera
for sx in (-1, 1):
    for sz in (-1, 1):
        cx = MX + sx * (MW / 2 - 1.2); cz = MZ + sz * (MH / 2 - 1.2)
        cube(bm, (cx, yf + 0.25, cz), (2.4, 0.5, 2.4))
        cube(bm, (MX + sx * (MW / 2 + 0.2), yf - 1.0, cz), (0.5, 2.0, 2.4))
new_obj('v4B_dinamo_escuadras', bm, Mx['brass'], CB, smooth=False)
bm = bmesh.new()   # remaches
for sx in (-1, 1):
    for sz in (-1, 1):
        revolve(bm, [(0.01, 0), (0.55, 0), (0.45, 0.35), (0.01, 0.5)], Vector((MX + sx * (MW / 2 - 1.2), yf + 0.5, MZ + sz * (MH / 2 - 1.2))), Yf, seg=8)
for z in (MZ - 5.5, MZ + 9.0):
    for sx in (-1, 1):
        revolve(bm, [(0.01, 0), (0.45, 0), (0.35, 0.3), (0.01, 0.4)], Vector((MX + sx * 7.5, yf + 0.04, z)), Yf, seg=8)
new_obj('v4B_dinamo_remaches', bm, Mx['steel_bright'], CB)
bm = bmesh.new()   # rejillas de ventilacion en los dos costados
for sx in (-1, 1):
    for k in range(5):
        cube(bm, (MX + sx * (MW / 2 + 0.75), yb + MD / 2, MZ - 8.0 + k * 3.4), (0.25, 8.0, 1.0))
new_obj('v4B_dinamo_rejillas', bm, Mx['steel_dark'], CB, smooth=False)
bm = bmesh.new()   # bornes en lo alto: espiga, tuerca hexagonal y arandela
for bx in (MX - 6.5, MX - 2.5):
    c0 = Vector((bx, yb + MD / 2 - 1.0, MZ + MH / 2 + 0.6))
    tube(bm, [c0 - Vector((0, 0, 0.6)), c0 + Vector((0, 0, 3.4))], 0.55, seg=8)
    revolve(bm, [(0.01, 0), (1.5, 0), (1.5, 0.35), (0.01, 0.35)], c0 + Vector((0, 0, 0.3)), Vector((0, 0, 1)), seg=12)
    revolve(bm, [(0.01, 0), (1.15, 0), (1.15, 1.1), (0.01, 1.1)], c0 + Vector((0, 0, 0.9)), Vector((0, 0, 1)), seg=6)
new_obj('v4B_dinamo_bornes', bm, Mx['brass_wear'], CB)
bm = bmesh.new()   # patas de fijacion, planchuelas en la base
for sx in (-1, 1):
    cube(bm, (MX + sx * (MW / 2 + 0.7), yb + MD / 2, MZ - MH / 2 - 0.5), (1.8, MD + 1.0, 1.0))
    revolve(bm, [(0.01, 0), (0.6, 0), (0.6, 0.3), (0.01, 0.3)], Vector((MX + sx * (MW / 2 + 0.7), yb + MD / 2 + 3.0, MZ - MH / 2 - 0.05)), Vector((0, 0, 1)), seg=8)
new_obj('v4B_dinamo_patas', bm, Mx['steel_dark'], CB, smooth=False)
bm = bmesh.new()
for z in (MZ - 8.0, MZ + 8.0):
    loop_band(bm, T_COR, Vector((0.3, 0.8, z)), (0, 0, 1), 0.3, 0.6, n=40, seg=6, ellip=3.5)
new_obj('v4B_dinamo_correas', bm, Mx['leather'], CB, smooth=False)
# T-630.6b3: las cinchas se leen como correa con hebilla: marco de laton, lengueta, cola con agujeros y remache
bmh = bmesh.new(); bmc = bmesh.new(); bmd = bmesh.new()
for z in (MZ - 8.0, MZ + 8.0):
    dd_, hit_, nn_ = ray_n(T_COR, Vector((-2.5, -40.0, z)), Vector((0, 1, 0)), 80)
    if dd_ is None: continue
    pp_ = Vector(hit_); dn = Vector(nn_).normalized()
    if dn.y > 0: dn = -dn
    fr2 = frame_from(dn, (0, 0, 1)); base_ = pp_ + dn * 0.3
    for off_, sz_ in (((0, 2.6, 0), (6.4, 0.9, 1.0)), ((0, -2.6, 0), (6.4, 0.9, 1.0)), ((-3.0, 0, 0), (0.9, 6.1, 1.0)), ((3.0, 0, 0), (0.9, 6.1, 1.0))):
        box(bmh, base_ + dn * 0.45 + fr2 @ Vector(off_), sz_, fr2)
    box(bmh, base_ + dn * 0.7 + fr2 @ Vector((0.3, 0, 0)), (0.7, 4.8, 0.9), fr2)                    # lengueta
    box(bmc, base_ + dn * 0.1 + fr2 @ Vector((6.5, 0, 0)), (7.0, 3.2, 0.5), fr2)                     # cola de la correa
    for k in range(3):
        box(bmd, base_ + dn * 0.42 + fr2 @ Vector((4.2 + k * 1.9, 0, 0)), (0.7, 0.7, 0.2), fr2)       # agujeros
new_obj('v4B_cincha_hebilla', bmh, Mx['brass_wear'], CB, smooth=False)
new_obj('v4B_cincha_cola', bmc, Mx['leather'], CB, smooth=False)
new_obj('v4B_cincha_agujeros', bmd, Mx['steel_dark'], CB, smooth=False)
# cables retorcidos de cobre: casco -> dinamo
base_pts = [P + Vector((0, 3.0, 0.3)), hp(5.4, 180, 0.5), hp(7.0, 180, 0.5), hp(7.4, 0, 0.5), hp(5.0, 0, 0.6), hp(1.5, 0, 0.6), hp(-2.0, 0, 0.6),
            Vector((2.5, back_y(2.5, 86) + 1.0, 86)), Vector((4.5, back_y(4.5, 78) + 1.2, 78)), Vector((5.5, yb + 5, MZ + MH / 2 + 4)), Vector((MX + 1.0, yf - 4, MZ + MH / 2 + 0.3))]
path = catmull(base_pts, 7)
for sgn in (1, -1):
    pp = []
    for i, p in enumerate(path):
        tdir = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized(); side = tdir.cross(Vector((0, 0, 1)))
        if side.length < 1e-3: side = Vector((1, 0, 0))
        side.normalize(); up2 = tdir.cross(side).normalized()
        a = i * 0.9
        pp.append(p + (side * math.cos(a) + up2 * math.sin(a)) * 0.35 * sgn)
    bm = bmesh.new(); tube(bm, pp, 0.28, seg=6); new_obj('v4B_cable_%s' % ('a' if sgn > 0 else 'b'), bm, Mx['copper'], CB)

# ================= GARRA DE TENEDOR =================
def garra():
    bm = bmesh.new()
    tube(bm, [Vector((0, 0, -5.5)), Vector((0, 0, 5.5))], 1.25, seg=10, cap=True)           # travesaño interior (agarre)
    return bm
def garra_parts():
    out = {}
    b = bmesh.new(); tube(b, [Vector((0, 0, -5.5)), Vector((0, 0, 5.5))], 1.25, seg=10, cap=True)
    tube(b, [Vector((0, 0, 0)), Vector((0, -4.0, 0))], 0.9, seg=8)
    out['agarre'] = (b, Mx['wood'])
    # T-630.6b3: tenedor de postre cortado y doblado en garra de topo, atado a una ferula de cuero con hebillas
    b = bmesh.new()   # ferula: media caña de cuero (abierta hacia +z) a lo largo del mango del tenedor
    NY, NA, RI, RO = 8, 8, 2.5, 3.5
    outer, inner = [], []
    for j in range(NY + 1):
        y = -3.5 - 17.5 * j / NY; ro, ri = [], []
        for a_ in range(NA + 1):
            th = math.radians(-210 + 240 * a_ / NA)
            ro.append(b.verts.new(Vector((RO * math.cos(th) * 1.15, y, RO * math.sin(th))))); ri.append(b.verts.new(Vector((RI * math.cos(th) * 1.15, y, RI * math.sin(th)))))
        outer.append(ro); inner.append(ri)
    for j in range(NY):
        for a_ in range(NA):
            b.faces.new((outer[j][a_], outer[j][a_ + 1], outer[j + 1][a_ + 1], outer[j + 1][a_]))
            b.faces.new((inner[j][a_], inner[j + 1][a_], inner[j + 1][a_ + 1], inner[j][a_ + 1]))
    for j in range(NY):
        for a_ in (0, NA):
            b.faces.new((outer[j][a_], outer[j + 1][a_], inner[j + 1][a_], inner[j][a_]))
    for a_ in range(NA):
        b.faces.new((outer[0][a_], inner[0][a_], inner[0][a_ + 1], outer[0][a_ + 1]))
        b.faces.new((outer[NY][a_], outer[NY][a_ + 1], inner[NY][a_ + 1], inner[NY][a_]))
    out['ferula'] = (b, Mx['leather'])
    b = bmesh.new(); bk = bmesh.new()   # tres correas con hebilla (cinta + marco de acero + lengueta)
    for yy in (-6.5, -12.5, -18.5):
        revolve(b, [(3.9, -0.9), (4.5, -0.9), (4.5, 0.9), (3.9, 0.9)], Vector((0, yy, 0)), Vector((0, 1, 0)), seg=16)
        cube(b, (0, yy, 4.7), (2.2, 4.0, 0.5))        # cola de la correa que pasa por la hebilla
        for sx in (-1, 1): cube(bk, (sx * 1.7, yy, 5.1), (0.4, 2.8, 0.55))
        for sy in (-1, 1): cube(bk, (0, yy + sy * 1.3, 5.1), (3.8, 0.4, 0.55))
        cube(bk, (0, yy, 5.45), (0.3, 2.2, 0.35))
    out['correas'] = (b, Mx['leather'])
    out['hebillas'] = (bk, Mx['brass_wear'])
    b = bmesh.new(); tube(b, [Vector((0, -14.5, 0)), Vector((0, -24.0, 0))], 1.2, seg=8, ellip=0.55, up=Vector((0, 0, 1)))   # mango del tenedor, aplastado
    cube(b, (0, -25.0, 0.0), (18.0, 4.0, 1.0))                                                      # palma del tenedor
    out['vastago'] = (b, Mx['steel'])
    b = bmesh.new()
    spl = {-6.75: -1.6, -2.25: -0.5, 2.25: 0.5, 6.75: 1.6}
    ln = {-6.75: 25.0, -2.25: 26.0, 2.25: 26.0, 6.75: 24.5}
    for x in (-6.75, -2.25, 2.25, 6.75):
        pts = []; rr = []
        for i in range(11):
            t = i / 10.0
            hook = max(0.0, (t - 0.30) / 0.70)
            pts.append(Vector((x + spl[x] * t ** 1.5, -26.0 - ln[x] * t, 7.2 * hook ** 1.7)))
            rr.append(0.95 * (1 - t) + 0.18 * t)
        tube(b, pts, rr, seg=6, ellip=0.55, up=Vector((0, 0, 1)))
    out['puas'] = (b, Mx['steel'])
    return out
parts = garra_parts()
s15, c15 = math.sin(math.radians(15)), math.cos(math.radians(15))
XL, YL, ZL = Vector((-1, 0, 0)), Vector((0, -s15, -c15)), Vector((0, -c15, s15))
Rm = Matrix((XL, YL, ZL)).transposed()
Ow = Vector((-11.4, 0.0, 51.9))
shift = -1e9
for t in range(-48, 4, 2):
    rad = 9.5 if t < -22 else 5.6
    a0 = Ow + YL * t
    for dx in (-rad, 0, rad):
        yb2 = back_y(a0.x + dx, a0.z)
        if yb2 is not None: shift = max(shift, yb2 + (1.6 if t < -22 else 5.6) + 0.3 - a0.y)
Ow.y = shift
objs = []
for nm, (bmx, mt) in parts.items():
    o = new_obj('v4B_garra_' + nm, bmx, mt, CB); objs.append(o)
# unir en un solo objeto con origen en el agarre
bpy.ops.object.select_all(action='DESELECT')
for o in objs: o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join()
g = bpy.context.view_layer.objects.active; g.name = 'v4B_garra_guardada'
g.matrix_world = Matrix.Translation(Ow * MM) @ Rm.to_4x4()
print("[B] garra Ow", Ow, "punta z", Ow.z + c15 * 48, "slots", len(g.data.materials))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, '_work_B.blend'))
