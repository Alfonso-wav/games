# T-630.6c10 b10: monta la barrena GUARDADA en el humano carburo (espalda derecha) + correas, abrazaderas del deposito, y repasos del c9.
# blender -b --python b10_build.py -- <entrada.blend> <salida.blend>      Reentrante: aborta si ya existe c10_tank_band_1.
import sys, math, os
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c10")
from c10lib import *
import bmesh
a = sys.argv[sys.argv.index('--') + 1:]; SRC, OUT = a[0], a[1]
ROLL, PSI, XC, YAX, ZC = [float(x) for x in os.environ.get('C10_PLACE', '180,150,-8,20.2,67.8').split(',')]
bpy.ops.wm.open_mainfile(filepath=SRC)
assert 'c10_tank_band_1' not in bpy.data.objects, 'ya construido'
rig = ob('TinyHuman_body.rig'); BONES = {b.name for b in rig.data.bones if b.use_deform}
rig.data.pose_position = 'POSE'; bpy.context.view_layer.update()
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
def wof(o, i=0): return {o.vertex_groups[g.group].name: g.weight for g in o.data.vertices[i].groups if o.vertex_groups[g.group].name in BONES}
def posed(o):
    oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); P = [oe.matrix_world @ v.co for v in me.vertices]; oe.to_mesh_clear(); return P
def tris(o):
    oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); me.calc_loop_triangles(); t = len(me.loop_triangles); oe.to_mesh_clear(); return t
MT = lambda n: bpy.data.materials[n]; COLL = bpy.data.collections['equipo_carburo']
GW = wof(ob('c7_gasogeno')); s_ = sum(GW.values()); GW = {k: x / s_ for k, x in GW.items()}; print('[A] pesos deposito', {k: round(x, 2) for k, x in GW.items()})
def addobj(name, bm, mt, W, smooth=False):
    bm.normal_update(); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for v in me.vertices: v.co = v.co * MM
    me.materials.append(mt)
    for p in me.polygons: p.use_smooth = smooth
    o = bpy.data.objects.new(name, me); COLL.objects.link(o); unskin(o, W); setw(o, W); m = o.modifiers.new('Armature', 'ARMATURE'); m.object = rig; return o
def box(bm, p0, p1, w, h, up_hint=Vector((0, 0, 1))):
    ax = (p1 - p0).normalized(); sd = ax.cross(up_hint)
    if sd.length < 1e-3: sd = ax.cross(Vector((1, 0, 0)))
    sd.normalize(); up = sd.cross(ax).normalized(); vs = []
    for e in (p0, p1): vs.append([bm.verts.new(e + sd * s1 * w / 2 + up * s2 * h / 2) for s1, s2 in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for k in range(4): bm.faces.new((vs[0][k], vs[0][(k + 1) % 4], vs[1][(k + 1) % 4], vs[1][k]))
    bm.faces.new(vs[0][::-1]); bm.faces.new(vs[1])
def band(bm, cen, ax, rfun, h, th, n):
    ax = ax.normalized(); e1 = ax.cross(Vector((1, 0, 0)) if abs(ax.x) < .9 else Vector((0, 1, 0))).normalized(); e2 = ax.cross(e1); rows = []
    for i in range(n):
        t = 2 * math.pi * i / n; d = e1 * math.cos(t) + e2 * math.sin(t); r = rfun(t, d)
        rows.append([bm.verts.new(cen + d * (r + o) + ax * s) for o, s in ((0, -h / 2), (th, -h / 2), (th, h / 2), (0, h / 2))])
    for i in range(n):
        j = (i + 1) % n
        for k in range(4): bm.faces.new((rows[i][k], rows[i][(k + 1) % 4], rows[j][(k + 1) % 4], rows[j][k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
# ---------- arboles (mm, pose) ----------
meshes = [o for o in bpy.data.objects if ismesh(o)]
CLOTH = lambda n: n.startswith(('v4_coraza', 'v4_rodete', 'v4_hombrera', 'v4_yugo', 'v4_cinturon', 'v4_diagonal', 'v4_parche', 'v4_grapas', 'v4_correa'))
T_TOR = tree_of([o for o in meshes if CLOTH(o.name)])[0]
T_STEEL = tree_of([ob('c7_gasogeno'), ob('c7_gasogeno_costura')])[0]
T_BODY = tree_of([ob('c7_gasogeno')])[0]
Pg = [p for p in evm(ob('c7_gasogeno'))[0]]; CX = sum(p.x for p in Pg) / len(Pg); CY = sum(p.y for p in Pg) / len(Pg)
print('[A] eje deposito', round(CX, 2), round(CY, 2))
def rtank(z):
    def f(t, d):
        m = 0.0
        for dt in (-0.12, -0.06, 0, 0.06, 0.12):
            dd = Vector((math.cos(t + dt), math.sin(t + dt), 0)); h = T_STEEL.ray_cast(Vector((CX, CY, z)), dd, 30.0)
            if h[0] is not None: m = max(m, (h[0] - Vector((CX, CY, z))).length)
        return m + 0.12
    return f
# ---------- 1) abrazaderas del deposito + patas hasta la espalda ----------
cuero = MT('c2_cuero'); acero = MT('c2_acero')
for k, z in enumerate((57.5, 68.0), 1):
    bm = bmesh.new(); rf = rtank(z); band(bm, Vector((CX, CY, z)), Vector((0, 0, 1)), lambda t, d: rf(t, d), 1.6, 0.5, 12)
    r0 = rf(-math.pi / 2, None) if False else rf(1.5 * math.pi, Vector((0, -1, 0)))
    h = T_TOR.ray_cast(Vector((CX, CY, z)), Vector((0, -1, 0)), 40.0)
    ytor = h[0].y if h[0] is not None else CY - 12.0
    box(bm, Vector((CX, CY - r0 - 0.35, z)), Vector((CX, ytor + 0.3, z)), 3.2, 1.6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    addobj('c10_tank_band_%d' % k, bm, acero, GW); print('[A] abrazadera', k, 'z', z, 'radio', round(r0, 2), 'espalda y', round(ytor, 2))
# ---------- 2) barrena guardada ----------
root, parts = load_drill()
for o in parts:
    for i, s in enumerate(o.material_slots):
        if s.material and s.material.name[-4:-3] == '.' and s.material.name[:-4] in bpy.data.materials: s.material = bpy.data.materials[s.material.name[:-4]]
    for c in list(o.users_collection): c.objects.unlink(o)
    COLL.objects.link(o)
ob('carburo_drill_crank_arm2').animation_data.action = bpy.data.actions['drill_stored']
for ac in bpy.data.actions: print('[A] accion', ac.name)
R0 = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0))); ps = math.radians(PSI); lean = Vector((-math.cos(ps), math.sin(ps), 0))
ax_ = Vector((0, 0, 1)).cross(lean).normalized(); Rt = Matrix.Rotation(math.radians(15), 3, ax_); R = Rt @ R0 @ Matrix.Rotation(math.radians(ROLL), 3, 'Y')
M = R.to_4x4(); M.translation = Vector((XC, YAX, ZC)) * MM - R @ Vector((0, -24 * MM, 0))
sock = ob('barrena_socket'); sock.matrix_world = M; bpy.context.view_layer.update()
root.parent = sock; root.parent_type = 'OBJECT'; root.matrix_parent_inverse = Matrix.Identity(4); root.matrix_basis = Matrix.Identity(4); bpy.context.view_layer.update()
print('[A] raiz mundo mm', [round(x / MM, 2) for x in root.matrix_world.translation])
inv = root.matrix_world.inverted(); LV = []
for o in [o for o in parts if o.type == 'MESH']:
    P, T = evm(o); LV += [inv @ (p * MM) / MM for p in P]
def local_ring(y0, tol=1.2):
    S = []
    while not S:
        S = [v for v in LV if abs(v.y - y0) < tol]; tol += 0.6
    cx = (min(v.x for v in S) + max(v.x for v in S)) / 2; cz = (min(v.z for v in S) + max(v.z for v in S)) / 2
    r = max(math.hypot(v.x - cx, v.z - cz) for v in S); return Vector((cx, y0, cz)), r
def w_of(p): return (root.matrix_world @ (p * MM)) / MM
rm = root.matrix_world
for nm, y0, h in (('up', -40.0, 2.0), ('lo', 3.5, 2.4)):
    c, r = local_ring(y0); bm = bmesh.new(); band(bm, c, Vector((0, 1, 0)), lambda t, d, r=r: r + 0.12, h, 0.5, 8)
    for v in bm.verts: v.co = w_of(v.co.copy())
    cw = w_of(c); axw = (rm.to_3x3() @ Vector((0, 1, 0))).normalized()
    pt = T_TOR.find_nearest(cw)[0]; dv = pt - cw; dv -= axw * dv.dot(axw); dd = dv.normalized() if dv.length > 1e-3 else Vector((0, -1, 0))
    p0 = cw + dd * (r + 0.35); p1 = pt + (pt - cw).normalized() * 0.25
    box(bm, p0, p1, 1.8, 0.7); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    addobj('c10_drill_strap_%s' % nm, bm, cuero, GW); print('[A] correa', nm, 'banda r', round(r, 2), 'y', y0, 'centro', [round(x, 1) for x in cw], 'largo', round((p1 - p0).length, 1))
# ---------- 3) repasos: cal despegada del acero, relleno del cartucho parcial, hebilla redondeada ----------
cal = ob('c7_gasogeno_cal'); PT = posed(cal); Wc = GW; NB = 0
for i, p in enumerate(PT):
    pm = p / MM; dd = Vector((pm.x - CX, pm.y - CY, 0)); rr = dd.length
    if rr < 1e-3: continue
    dn = dd / rr; h = T_BODY.ray_cast(Vector((CX, CY, pm.z)), dn, 30.0)
    if h[0] is None: continue
    hr = (h[0] - Vector((CX, CY, pm.z))).length
    if rr < hr + 0.18: NB += 1; PT[i] = Vector((CX + dn.x * (hr + 0.18), CY + dn.y * (hr + 0.18), pm.z)) * MM
for i, v in enumerate(cal.data.vertices): v.co = PT[i]
unskin(cal, GW); print('[A] cal: vertices elevados', NB)
cb = ob('c7_cartuchos_carburo'); PC = posed(cb); zs = sorted(set(round(p.z / MM, 1) for p in PC)); print('[A] niveles carburo', zs)
ztop = zs[1] if len(zs) > 2 else None
Wcb = wof(cb);
if ztop is not None:
    # cartucho parcial: la corona pasa de escalon plano a monticulo (el borde baja 0.5 mm, el centro sube 1.4 mm)
    xs_ = sorted(set(round(p.x / MM, 1) for p in PC if abs(p.z / MM - ztop) < 0.2)); sel = [i for i, p in enumerate(PC) if abs(p.z / MM - ztop) < 0.2 and p.x / MM > (-14.6)]
    print('[A] vertices de la corona parcial', len(sel))
    pts = [PC[i] / MM for i in sel]; cxp = sum(p.x for p in pts) / len(pts); cyp = sum(p.y for p in pts) / len(pts)
    for i in sel:
        pm = PC[i] / MM; rr = math.hypot(pm.x - cxp, pm.y - cyp)
        PC[i] = Vector((pm.x, pm.y, pm.z - 0.5 if rr > 1.0 else pm.z + 1.4)) * MM
    for i, v in enumerate(cb.data.vertices): v.co = PC[i]
    unskin(cb, Wcb)
beb = ob('v4_hebilla'); HW = wof(beb); s_ = sum(HW.values()); HW = {k: x / s_ for k, x in HW.items()}
T_BELT = tree_of([ob('v4_cinturon')])[0]
def ybelt(x, z):
    h = T_BELT.ray_cast(Vector((x, -40, z)), Vector((0, 1, 0)), 80.0); return h[0].y if h[0] is not None else -10.2
bm = bmesh.new(); ZCB = 49.8; AX_, AZ_, RC = 4.65, 2.85, 1.3; path = []
for cx_, cz_, a0 in ((AX_ - RC, AZ_ - RC, 0), (-(AX_ - RC), AZ_ - RC, 90), (-(AX_ - RC), -(AZ_ - RC), 180), (AX_ - RC, -(AZ_ - RC), 270)):
    for k in range(4):
        t = math.radians(a0 + 30 * k); path.append((cx_ + RC * math.cos(t), cz_ + RC * math.sin(t)))
n = len(path); rows = []
for i, (px, pz) in enumerate(path):
    q0 = path[(i - 1) % n]; q1 = path[(i + 1) % n]; tx, tz = q1[0] - q0[0], q1[1] - q0[1]; l = Vector((tz, 0, -tx)).normalized()
    if l.dot(Vector((px, 0, pz))) < 0: l = -l
    rows.append([bm.verts.new(Vector((px, 0, ZCB + pz)) + l * lat + Vector((0, -1, 0)) * out + Vector((0, ybelt(px, ZCB + pz) - 0.35, 0))) for lat, out in ((-0.65, 0.0), (-0.38, 0.9), (0.38, 0.9), (0.65, 0.0))])
for i in range(n):
    j = (i + 1) % n
    for k in range(4): bm.faces.new((rows[i][k], rows[i][(k + 1) % 4], rows[j][(k + 1) % 4], rows[j][k]))
def bp(x, z, dy=0.0): return Vector((x, ybelt(x, z) - 0.35 + dy, z))
box(bm, bp(-AX_ + 0.9, ZCB, -0.5), bp(2.6, ZCB, -0.5), 0.7, 0.6, Vector((0, 1, 0)))
for s_z in (-1, 1): pass
cyl_c = [bp(1.8, ZCB - AZ_ + 0.4, -0.1), bp(1.8, ZCB + AZ_ - 0.4, -0.1)]
ax = (cyl_c[1] - cyl_c[0]).normalized(); e1 = Vector((1, 0, 0)); e2 = ax.cross(e1).normalized(); rs = []
for p in cyl_c: rs.append([bm.verts.new(p + (e1 * math.cos(2 * math.pi * k / 6) + e2 * math.sin(2 * math.pi * k / 6)) * 0.45) for k in range(6)])
for k in range(6): bm.faces.new((rs[0][k], rs[0][(k + 1) % 6], rs[1][(k + 1) % 6], rs[1][k]))
bm.faces.new(rs[0][::-1]); bm.faces.new(rs[1])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.normal_update(); beb.vertex_groups.clear(); beb.data.clear_geometry(); bm.to_mesh(beb.data); bm.free()
for vv in beb.data.vertices: vv.co = vv.co * MM
for pp in beb.data.polygons: pp.use_smooth = False
unskin(beb, HW); setw(beb, HW)
bpy.context.view_layer.update()
tot = 0
for o in bpy.data.objects:
    if ismesh(o) and o.name != 'hair_cards_full': tot += tris(o)
print('[T] total sin hair_cards_full', tot, 'hebilla', tris(beb), 'abrazaderas', tris(ob('c10_tank_band_1')) + tris(ob('c10_tank_band_2')), 'correas', tris(ob('c10_drill_strap_up')) + tris(ob('c10_drill_strap_lo')))
for o in bpy.data.objects:
    if o.type == 'MESH': o.data.update()
bpy.ops.wm.save_as_mainfile(filepath=OUT); print('[A] guardado', OUT)
