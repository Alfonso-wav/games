# T-630.6b b20: variante A "Carburo" sobre _work_common.blend. Guarda _work_A.blend
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from rlib import *
from mats import M
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, '_work_common.blend'))
ob = lambda n: bpy.data.objects[n]
Mx = M()
CA = get_coll('A')
S, C = math.sin(math.radians(22)), math.cos(math.radians(22))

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
T_TORSO, _ = bvh_of(objs_where(lambda n: n == 'TinyHuman_body' or n.startswith(('v4_coraza', 'v4_rodete', 'v4_hombrera'))))
T_COR, _ = bvh_of(objs_where(lambda n: n.startswith('v4_coraza')))
# arbol de cabeza: caras del cuerpo con z > 83
bmh = bmesh.new(); bo = ob('TinyHuman_body'); oe = bo.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); me.transform(oe.matrix_world); bmh.from_mesh(me); oe.to_mesh_clear()
bmesh.ops.delete(bmh, geom=[f for f in bmh.faces if min(v.co.z for v in f.verts) < 0.083], context='FACES')
bmesh.ops.triangulate(bmh, faces=bmh.faces); T_HEAD = BVHTree.FromBMesh(bmh)

# ================= CASCO casquillo E14 =================
O = Vector((0.5, -0.8, 90.8)); d = Vector((0, S, C)); u = d.cross(Vector((1, 0, 0))).normalized(); v = d.cross(u).normalized()
KY = 7.2 / 6.3
def ell(bm):
    for vt in bm.verts:
        q = vt.co - O; vt.co = vt.co + u * (u.dot(q)) * (KY - 1)
def cutfront(bm, zmax=97.5):
    bad = [f for f in bm.faces if (f.calc_center_median() - O).dot(u) < -2.0 and f.calc_center_median().z < zmax]
    bmesh.ops.delete(bm, geom=bad, context='FACES')
def shell(prof, mt, name, cut=False, dent=False, t=0.7):
    bm = bmesh.new(); revolve(bm, prof, O, d, seg=44); ell(bm)
    if dent:
        Pd = O + d * 8.0 + v * 6.4
        for vt in bm.verts:
            q = vt.co - Pd; dd = q.length
            if dd < 3.6:
                ax = vt.co - (O + d * (vt.co - O).dot(d)); ax = ax.normalized()
                vt.co -= ax * 0.9 * (1 - dd / 3.6) ** 2
    if cut: cutfront(bm)
    o = new_obj(name, bm, mt, CA, recalc=False); solid(o, t); return o
thr = [(6.0, 0.0)]
for k in range(5):
    h0 = k * 1.2; thr += [(6.3, h0 + 0.3), (6.3, h0 + 0.9), (6.0, h0 + 1.2)]
thr[-1] = (6.0, 6.0)
shell(thr, Mx['brass'], 'v4A_casco_rosca', cut=True, dent=True)
shell([(6.0, 6.0)] + [(6.2, 6.0 + 2.5 * i / 6) for i in range(7)], Mx['glass_black'], 'v4A_casco_vidrio', dent=True)
dome = [(6.2, 8.5)] + [(2.2 + 4.0 * math.sqrt(max(0, 1 - ((8.5 + 6.0 * i / 10 - 8.5) / 6.0) ** 2)), 8.5 + 6.0 * i / 10) for i in range(1, 11)]
dome = [(r, h) for r, h in dome]
shell(dome, Mx['brass'], 'v4A_casco_cupula', dent=True)
bm = bmesh.new(); revolve(bm, [(0.01, 14.4), (2.2, 14.4), (2.2, 14.9), (0.01, 14.9)], O, d, seg=16); ell(bm)
new_obj('v4A_casco_contacto', bm, Mx['brass_wear'], CA)
shell([(5.4, 0.0), (5.4, 6.0), (5.0, 8.0)], Mx['felt'], 'v4A_casco_forro', cut=True, t=1.0)
T_HELM, _ = bvh_of(objs_where(lambda n: n.startswith('v4A_casco_')))

# ================= LAMPARA DE CARBURO =================
dist, hit, _n = ray_n(T_HELM, Vector((0.5, -30, 100.9)), Vector((0, 1, 0)), 60)
P = Vector((0.5, -30 + dist + 0.6, 100.9)); Ld = Vector((0, -1, 0))
bm = bmesh.new(); revolve(bm, [(0.01, 0), (4.0, 0), (4.0, 1.2), (4.4, 1.4), (4.4, 2.5), (4.0, 2.5), (3.2, 2.4), (2.2, 1.9), (1.0, 1.5), (0.01, 1.4)], P, Ld, seg=28)
new_obj('v4A_lampara_reflector', bm, Mx['steel_bright'], CA)
# rueda de chispa (T-630.6b3): pequena, dentada, junto al reflector y no encima (altura <= 106)
WC = P + Vector((4.6, -1.2, 0.0)); XA = Vector((1, 0, 0))
bm = bmesh.new(); revolve(bm, [(0.01, 0), (1.55, 0), (1.55, 0.9), (0.01, 0.9)], WC, XA, seg=14)
for k in range(12):
    a = 2 * math.pi * k / 12
    box(bm, WC + XA * 0.45 + Vector((0, math.sin(a), math.cos(a))) * 1.75, (0.9, 0.55, 0.55), Matrix.Rotation(-a, 3, 'X'))
revolve(bm, [(0.01, -0.5), (0.45, -0.5), (0.45, 1.4), (0.01, 1.4)], WC, XA, seg=8)
new_obj('v4A_lampara_rueda', bm, Mx['steel_bright'], CA)
bm = bmesh.new()   # horquilla de latón: del borde del reflector al eje de la rueda, y piedra
tube(bm, [P + Vector((3.9, -0.4, 0.0)), WC + Vector((-0.5, 0.0, 0.0))], 0.45, seg=6)
tube(bm, [WC + Vector((0.9, 0.0, -2.1)), WC + Vector((0.9, 0.0, -3.1))], 0.4, seg=6)
new_obj('v4A_lampara_horquilla', bm, Mx['brass'], CA)
bm = bmesh.new(); revolve(bm, [(0.01, 0), (0.28, 0.4), (0.4, 0.9), (0.22, 1.5), (0.01, 1.9)], P + Ld * 0.9, Ld, seg=10)
new_obj('v4A_llama', bm, Mx['flame'], CA)
foc = P + Ld * 2.0
e = bpy.data.objects.new('lamp_socket', None); e.empty_display_type = 'SINGLE_ARROW'; e.empty_display_size = 0.004
e.location = foc * MM; e.rotation_euler = Ld.to_track_quat('-Z', 'Y').to_euler(); CA.objects.link(e)
print("[A] lampara P", P, "tip y", P.y + Ld.y * 5.0)

# ================= BANDA DE NUCA Y BARBUQUEJO =================
def hug(ang_deg, z, off, c=(0.5, -0.8)):
    a = math.radians(ang_deg)
    dr = Vector((math.sin(a), math.cos(a), 0))   # 0 = detras (+y), +90 = +x (izquierda)
    o = Vector((c[0], c[1], z)) + dr * 25
    dist, hp, nn = ray_n(T_HEAD, o, -dr, 40)
    if dist is None: return None, dr
    return hp + dr * off, dr
bm = bmesh.new()
pts, nr = [], []
for a in range(-100, 101, 12):
    p, dr = hug(a, 90.3, 0.45)
    if p: pts.append(p); nr.append(dr)
ribbon(bm, pts, nr, 1.5, 0.5)
new_obj('v4A_banda_nuca', bm, Mx['leather'], CA, smooth=False)
bm = bmesh.new()
# derecha (-x): arco que abraza la oreja: delante, abajo y detras
rp = []
for a, z in ((-65, 91.2), (-72, 90.0), (-78, 88.6), (-90, 88.0), (-104, 88.6), (-112, 90.0), (-118, 91.2)):
    p, dr = hug(a, z, 0.5)
    if p: rp.append((p, dr))
ribbon(bm, [p for p, _ in rp], [dr for _, dr in rp], 1.2, 0.4)
lp = []
for a, z in ((70, 91.2), (74, 89.5), (80, 87.8), (86, 86.8), (95, 87.2)):
    p, dr = hug(a, z, 0.5)
    if p: lp.append((p, dr))
ribbon(bm, [p for p, _ in lp], [dr for _, dr in lp], 1.2, 0.4)
new_obj('v4A_barbuquejo', bm, Mx['leather'], CA, smooth=False)

# ================= GASOGENO =================
def back_y(x, z):
    dist, hp, nn = ray_n(T_TORSO, Vector((x, 40, z)), Vector((0, -1, 0)), 80)
    return 40 - dist if dist is not None else None
ys = [back_y(x, z) for x in (-1.5, 6.0, 13.0) for z in (54, 60, 66, 72)]
print("[A] back y gasogeno", [round(y, 1) if y is not None else None for y in ys])
yb = max(y for y in ys if y is not None)
GC = Vector((6.0, yb + 7.6 - 1.0, 53.0))
prof = [(0.01, 0), (7.6, 0), (7.6, 17.0), (6.8, 19.2), (4.6, 21.0), (0.01, 22.0)]
bm = bmesh.new(); revolve(bm, prof, GC, Vector((0, 0, 1)), seg=32)
for k in range(8):  # remaches
    revolve(bm, [(0.01, 0), (7.9, 0), (7.9, 0.5), (0.01, 0.5)], GC + Vector((0, 0, 2.5 + k * 2.0)), Vector((0, 0, 1)), seg=32) if k in (0, 1) else None
new_obj('v4A_gasogeno_dedal', bm, Mx['steel'], CA)
bm = bmesh.new()  # cal en la base y goteo
revolve(bm, [(0.01, -0.3), (8.1, -0.3), (8.1, 1.4), (7.6, 2.0), (0.01, 2.0)], GC, Vector((0, 0, 1)), seg=24)
for a in (0.6, 2.1, 3.9, 5.2):
    revolve(bm, [(0.01, 0), (0.8, 0), (0.8, 4.0 + a), (0.01, 4.0 + a)], GC + Vector((math.cos(a) * 7.7, math.sin(a) * 7.7, 2.0)), Vector((0, 0, 1)), seg=6)
new_obj('v4A_gasogeno_cal', bm, Mx['lime'], CA)
VB = GC + Vector((3.0, 0.8, 20.3)); Vd = Vector((0.35, 0.1, 1)).normalized()
bm = bmesh.new(); revolve(bm, [(0.01, 0), (2.0, 0), (2.0, 6.0), (1.2, 6.0), (0.01, 6.4)], VB, Vd, seg=14)
new_obj('v4A_gasogeno_valvula', bm, Mx['brass_wear'], CA)
vt = VB + Vd * 6.4
def hel(h, phi, off):
    phi = math.radians(phi)
    return O + d * h + u * math.cos(phi) * (7.2 + off) + v * math.sin(phi) * (6.3 + off)
ctrl = [vt, vt + Vector((0, 1.2, 4)), Vector((5.5, back_y(5.5, 82) + 1.8, 82)), hel(0.5, -40, 1.1), hel(3.0, -70, 1.1), hel(5.5, -100, 1.1), hel(7.5, -135, 1.1), hel(8.0, -170, 1.0)]
path = catmull(ctrl, 8)
path = [push_out(T_TORSO, p, (0.5, -0.8, 0), 1.05) if i < 14 else p for i, p in enumerate(path)]
bm = bmesh.new(); tube(bm, path, 1.0, seg=8)
new_obj('v4A_gasogeno_tubo', bm, Mx['rubber'], CA)
bm = bmesh.new()
for z in (56.5, 71.0):
    loop_band(bm, T_COR, Vector((0.3, 0.8, z)), (0, 0, 1), 0.3, 0.6, n=40, seg=6, ellip=3.5)
new_obj('v4A_gasogeno_correas', bm, Mx['leather'], CA, smooth=False)

# ================= CARTUCHOS (fusibles 5x20) =================
bg = bmesh.new(); bc = bmesh.new(); bk = bmesh.new()
for a, full in ((14.0, True), (33.0, False)):
    ar = math.radians(a); dr = Vector((-math.sin(ar), -math.cos(ar), 0))
    dist, hp, nn = ray_n(T_COR, Vector((0.3, 0.8, 55)) + dr * 40, -dr, 60)
    c = hp + dr * 3.2; z0 = 46.5
    base = Vector((c.x, c.y, z0))
    revolve(bg, [(0.01, 1.0), (2.5, 1.0), (2.5, 19.0), (0.01, 19.0)], base, Vector((0, 0, 1)), seg=12)
    for hh in (0.0, 19.0):
        revolve(bk, [(0.01, hh), (2.6, hh), (2.6, hh + 1.0), (0.01, hh + 1.0)], base, Vector((0, 0, 1)), seg=12)
    ln = 17.0 if full else 8.0
    revolve(bc, [(0.01, 1.0), (2.0, 1.0), (2.0, 1.0 + ln), (0.01, 1.0 + ln)], base, Vector((0, 0, 1)), seg=10)
    loop_band(bk, T_COR, Vector((0.3, 0.8, 50.0)), (0, 0, 1), 0.0, 0.0001, n=3, seg=3) if False else None
new_obj('v4A_cartuchos_vidrio', bg, Mx['glass_clear'], CA)
new_obj('v4A_cartuchos_carburo', bc, Mx['carbide'], CA)
new_obj('v4A_cartuchos_casquillos', bk, Mx['brass'], CA)

# ================= BARRENA DE SACACORCHOS =================
def barrena():
    bm = bmesh.new(); parts = []
    def mark(k, fn):
        bm.faces.ensure_lookup_table(); n0 = len(bm.faces); fn(); bm.faces.ensure_lookup_table()
        for f in bm.faces[n0:]: f.material_index = k
    Y = Vector((0, -1, 0)); A0 = Vector((0, 10, 7))
    def rv(prof, o, dd, seg=20): revolve(bm, prof, o, dd, seg=seg)
    # 0 madera, 1 latón, 2 acero oscuro, 3 acero claro
    mark(0, lambda: rv([(0.01, 0), (6, 0), (6, 1.5), (2.8, 1.7), (2.8, 6.3), (6, 6.5), (6, 8), (0.01, 8)], A0, Y, 24))
    mark(0, lambda: rv([(0.01, -5), (1.5, -5), (1.7, -4), (1.5, -3), (1.5, 12), (0.01, 12)], Vector((0, 0, 0)), Vector((0, 0, 1)), 12))
    mark(2, lambda: rv([(0.01, 8), (1.5, 8), (1.5, 12), (0.01, 12)], A0, Y, 10))
    mark(1, lambda: rv([(0.01, 12), (6.8, 12), (7, 12.5), (7, 17.5), (6.8, 18), (0.01, 18)], A0, Y, 28))
    mark(1, lambda: rv([(0.01, 0), (4, 0), (4, 1.0), (0.01, 1.0)], Vector((7.0, 5, 7)), Vector((1, 0, 0)), 18))
    mark(2, lambda: rv([(0.01, 0), (1.5, 0), (1.5, 2), (0.01, 2)], Vector((5.5, 5, 14)), Vector((0, 0, 1)), 10))
    def crank():
        tube(bm, [Vector((8.8, 8.0, 10.0)), Vector((8.8, 8.0, 10.0)) + Vector((0, 9, 0)) * -1 + Vector((0, 0, 0))], 0.7, seg=6)
        revolve(bm, [(0.01, 0), (1.1, 0), (1.1, 2.0), (0.01, 2.0)], Vector((8.8, -1.0, 10.0)), Vector((0, -1, 0)), seg=8)
    mark(3, crank)
    mark(1, lambda: rv([(0.01, 19), (3.0, 19), (3.0, 23), (0.01, 23)], A0, Y, 14))
    mark(2, lambda: tube(bm, [Vector((0, -1, 7)), Vector((8, -1, 7))], 0.8, seg=8))
    mark(0, lambda: tube(bm, [Vector((8, -1, 2.5)), Vector((8, -1, 11.5))], 1.25, seg=10, cap=True))
    mark(2, lambda: rv([(0.01, 23), (1.5, 23), (1.5, 60), (0.01, 60)], A0, Y, 10))
    mark(2, lambda: helix(bm, A0 + Y * 29, Y, 1.5, 4.5, 30.0, 10.0, seg=8, steps_per_turn=14, wire=0.9))
    mark(3, lambda: rv([(0.01, 59), (1.8, 59), (0.01, 62)], A0, Y, 10))
    return bm
bmB = barrena()
bar = new_obj('v4A_barrena', bmB, Mx['steel_dark'], CA, recalc=True)
for k in ('wood', 'brass', 'steel_dark', 'steel_bright'):
    pass
bar.data.materials.clear()
for mk in ('wood', 'brass', 'steel_dark', 'steel_bright'): bar.data.materials.append(Mx[mk])
TILT = float(os.environ.get('TILT', 13))
s15, c15 = math.sin(math.radians(TILT)), math.cos(math.radians(TILT))
XL, YL, ZL = Vector((-1, 0, 0)), Vector((0, -s15, -c15)), Vector((0, -c15, s15))
Rm = Matrix((XL, YL, ZL)).transposed()
def axis_w(t, Ow): return Ow + YL * t + ZL * 7.0
Ow = Vector((-10.0, 0.0, 38.5))
shift = -1e9
for t in range(-52, 11, 2):
    rad = 4.6 if t < -22 else (1.6 if t < -8 else (7.1 if t < -2 else 6.1))
    a0 = axis_w(t, Ow)
    for dx in (-rad, 0, rad):
        yb2 = back_y(a0.x + dx, a0.z)
        if yb2 is not None: shift = max(shift, yb2 + rad + 0.15 - a0.y)
Ow.y = shift
bar.matrix_world = Matrix.Translation(Ow * MM) @ Rm.to_4x4()
bar.name = 'v4A_barrena_guardada'
print("[A] barrena Ow", Ow, "shift", shift)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, '_work_A.blend'))
