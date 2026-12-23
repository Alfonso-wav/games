# T-630.6c11 b11: la barrena guardada pegada a la espalda, sin varillas largas.
#   - quita c10_tank_band_1/2 y c10_drill_strap_up/lo (las varillas largas y las patas de bloque)
#   - desplaza (DX) y estrecha (S) el deposito hacia la izquierda del personaje para dejar sitio a la barrena
#   - recoloca el zocalo de la barrena (ROLL, PSI, XC, YAX, ZC)
#   - correa de cuero alrededor de la parte alta de la caja de engranajes + pletina de acero con aro bajo, ambas cortas
# blender -b --python b11_build.py -- <entrada.blend> <salida.blend>     Reentrante: aborta si ya existe c11_strap_up.
import sys, math, os
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c10")
from c10lib import *
import bmesh
a = sys.argv[sys.argv.index('--') + 1:]; SRC, OUT = a[0], a[1]
ROLL, PSI, XC, YAX, ZC = [float(x) for x in os.environ.get('C11_PLACE', '180,180,-6,21.0,69.07').split(',')]
DX, S = [float(x) for x in os.environ.get('C11_TANK', '2,0.9').split(',')]
Y_UP, Y_LO = [float(x) for x in os.environ.get('C11_RINGS', '-19,-4').split(',')]
MARG = float(os.environ.get('C11_MARG', '1.2')); GAP = float(os.environ.get('C11_GAP', '0.2')); XLIM = float(os.environ.get('C11_XLIM', '-3.5'))
bpy.ops.wm.open_mainfile(filepath=SRC)
assert 'c11_strap_up' not in bpy.data.objects, 'ya construido'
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
GW = wof(ob('c7_gasogeno')); s_ = sum(GW.values()); GW = {k: x / s_ for k, x in GW.items()}
def addobj(name, bm, mt, W):
    bm.normal_update(); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for v in me.vertices: v.co = v.co * MM
    me.materials.append(mt)
    for p in me.polygons: p.use_smooth = False
    o = bpy.data.objects.new(name, me); COLL.objects.link(o); unskin(o, W); setw(o, W); m = o.modifiers.new('Armature', 'ARMATURE'); m.object = rig; return o
def box(bm, p0, p1, w, h, up_hint):
    ax = (p1 - p0).normalized(); sd = ax.cross(up_hint)
    if sd.length < 1e-3: sd = ax.cross(Vector((1, 0, 0)))
    sd.normalize(); up = sd.cross(ax).normalized(); vs = []
    for e in (p0, p1): vs.append([bm.verts.new(e + sd * s1 * w / 2 + up * s2 * h / 2) for s1, s2 in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for k in range(4): bm.faces.new((vs[0][k], vs[0][(k + 1) % 4], vs[1][(k + 1) % 4], vs[1][k]))
    bm.faces.new(vs[0][::-1]); bm.faces.new(vs[1])
# ---------- 0) quitar las varillas y patas de c10 ----------
for n in ('c10_tank_band_1', 'c10_tank_band_2', 'c10_drill_strap_up', 'c10_drill_strap_lo'):
    o = ob(n); me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
bpy.context.view_layer.update()
# ---------- 1) deposito: desplazado a la izquierda del personaje (+x) y mas estrecho, anclado a la espalda ----------
TANKN = ['c7_gasogeno', 'c7_gasogeno_tapa', 'c7_gasogeno_valvula', 'c7_gasogeno_cal', 'c7_gasogeno_costura']
g = [p / MM for p in posed(ob('c7_gasogeno'))]; CX = (min(p.x for p in g) + max(p.x for p in g)) / 2; CY = (min(p.y for p in g) + max(p.y for p in g)) / 2; Y0 = min(p.y for p in g)
print('[B] eje deposito', round(CX, 2), round(CY, 2), 'y espalda deposito', round(Y0, 2), 'DX', DX, 'S', S)
def T(p): return Vector((CX + DX + S * (p.x - CX), Y0 + S * (p.y - Y0), p.z))
tubo = ob('c7_gasogeno_tubo'); ZV0, ZV1 = [float(x) for x in os.environ.get('C11_ZV', '82,95').split(',')]
def moveobj(o, f, W):
    P = posed(o)
    for i, v in enumerate(o.data.vertices): v.co = f(P[i] / MM) * MM
    unskin(o, W)
for n in TANKN:
    o = ob(n); Wn = wof(o); s2 = sum(Wn.values()); Wn = {k: x / s2 for k, x in Wn.items()}; moveobj(o, T, Wn)
cv = Vector((9.0, 17.4, 78.0)); dcv = T(cv) - cv
def fall(z): return 1.0 if z <= ZV0 else (0.0 if z >= ZV1 else 0.5 * (1 + math.cos(math.pi * (z - ZV0) / (ZV1 - ZV0))))
Wt = [wof(tubo, i) for i in range(len(tubo.data.vertices))]
moveobj(tubo, lambda p: p + dcv * fall(p.z), Wt)
bpy.context.view_layer.update()
# ---------- 2) recolocar el zocalo de la barrena ----------
R0 = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0))); ps = math.radians(PSI); lean = Vector((-math.cos(ps), math.sin(ps), 0))
ax_ = Vector((0, 0, 1)).cross(lean).normalized(); Rt = Matrix.Rotation(math.radians(15), 3, ax_); R = Rt @ R0 @ Matrix.Rotation(math.radians(ROLL), 3, 'Y')
M = R.to_4x4(); M.translation = Vector((XC, YAX, ZC)) * MM - R @ Vector((0, -24 * MM, 0))
sock = ob('barrena_socket'); sock.matrix_world = M; bpy.context.view_layer.update()
root = ob('carburo_hand_drill'); rm = root.matrix_world; inv = rm.inverted()
DR = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('carburo_')]
LV = []; WV = []
for o in DR:
    P, Tr = evm(o); WV += P; LV += [inv @ (p * MM) / MM for p in P]
print('[B] barrena x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (min(p.x for p in WV), max(p.x for p in WV), min(p.y for p in WV), max(p.y for p in WV), min(p.z for p in WV), max(p.z for p in WV)))
meshes = [o for o in bpy.data.objects if ismesh(o)]
CLOTH = lambda n: n.startswith(('v4_coraza', 'v4_rodete', 'v4_hombrera', 'v4_yugo', 'v4_cinturon', 'v4_diagonal', 'v4_parche', 'v4_grapas', 'v4_correa'))
T_TOR = tree_of([o for o in meshes if CLOTH(o.name)])[0]
T_TANK = tree_of([ob(n) for n in TANKN])[0]; CLR = float(os.environ.get('C11_CLR', '0'))
# ---------- 3) aro de cuero (arriba) y pletina de acero con aro (abajo), cortos ----------
def hull2(pts):
    pts = sorted(set(pts))
    def cr(o, a_, b): return (a_[0] - o[0]) * (b[1] - o[1]) - (a_[1] - o[1]) * (b[0] - o[0])
    lo = []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    up = []
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]
def ringobj(name, y0, h, th, mat, W, plate_w, plate_h, plate_th, lip):
    ax = (rm.to_3x3() @ Vector((0, 1, 0))).normalized(); cw = (rm @ (Vector((0, y0, 0)) * MM)) / MM
    # el centro: centro de la caja de los vertices de la rodaja, proyectado al plano
    S_ = [WV[i] for i, v in enumerate(LV) if abs(v.y - y0) < h / 2 + MARG]
    e1 = ax.cross(Vector((1, 0, 0)) if abs(ax.x) < .9 else Vector((0, 1, 0))).normalized(); e2 = ax.cross(e1)
    pts = [((w - cw).dot(e1), (w - cw).dot(e2)) for w in S_]; hl = hull2(pts)
    uc = sum(p[0] for p in hl) / len(hl); vc = sum(p[1] for p in hl) / len(hl); cen = cw + e1 * uc + e2 * vc
    hl = [(p[0] - uc, p[1] - vc) for p in hl]
    # esquinas del casco como angulos de la banda; si son demasiadas, 12 uniformes
    angs = sorted(math.atan2(p[1], p[0]) for p in hl)
    if len(angs) > 12: angs = [2 * math.pi * i / 12 - math.pi for i in range(12)]
    def radial(t):
        d = (math.cos(t), math.sin(t)); best = 0.0
        for i in range(len(hl)):
            p, q = hl[i], hl[(i + 1) % len(hl)]; ex, ey = q[0] - p[0], q[1] - p[1]; den = d[0] * ey - d[1] * ex
            if abs(den) < 1e-9: continue
            s_ = (p[0] * ey - p[1] * ex) / den; u = (p[0] * d[1] - p[1] * d[0]) / den   # cen + s_ d = p + u (q - p)
            if s_ > 0 and -1e-6 <= u <= 1 + 1e-6: best = max(best, s_)
        return best
    bm = bmesh.new(); rows = []
    for t in angs:
        d = e1 * math.cos(t) + e2 * math.sin(t); r = ((max(radial(t + k * math.radians(2.5)) for k in range(-6, 7)) * 1.04) if len(hl) > 12 else radial(t)) + GAP
        rows.append([bm.verts.new(cen + d * (r + o) + ax * s) for o, s in ((0, -h / 2), (th, -h / 2), (th, h / 2), (0, h / 2))])
    n = len(rows)
    for i in range(n):
        j = (i + 1) % n
        for k in range(4): bm.faces.new((rows[i][k], rows[i][(k + 1) % 4], rows[j][(k + 1) % 4], rows[j][k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    # punto del aro mas cercano a la ropa del torso y cuanto falta hasta ella
    best = None
    for rw in rows:
        q = rw[1].co.copy(); pt, nrm, idx, dist = T_TOR.find_nearest(q)
        if pt.x > XLIM: continue
        if best is None or dist < best[0]: best = (dist, q, pt)
    dist, q, pt = best; dd = (pt - q); nn = dd.normalized() if dd.length > 1e-6 else Vector((0, -1, 0))
    p0 = q - nn * 0.2; p1 = pt - nn * (plate_th - 0.25)
    box(bm, p0, p1, plate_w * 0.5, h * 0.9, ax)
    # pletina plana pegada a la ropa
    box(bm, pt - nn * plate_th, pt - nn * 0.07, plate_w, plate_h, ax)
    if lip:   # gancho: un labio que sale de la pletina por debajo del aro
        c2 = pt - nn * (plate_th - 0.35); lv = ax * (-(plate_h / 2 + 0.0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for _it in range(3):
        for v in bm.verts:
            pt_, n_, i_, d_ = T_TANK.find_nearest(v.co)
            if CLR > 0 and (d_ < CLR or (v.co - pt_).dot(n_) < 0): v.co = pt_ + n_.normalized() * CLR
    addobj(name, bm, mat, W); print('[B]', name, 'aro y', y0, 'segmentos', n, 'hueco hasta la ropa %.2f mm' % dist, 'largo del puente %.2f' % (p1 - p0).length, 'centro', [round(x, 1) for x in cen])
ringobj('c11_strap_up', Y_UP, 2.8, 0.55, MT('c2_cuero'), GW, 5.0, 3.6, 0.7, False)
ringobj('c11_hook_lo', Y_LO, 2.6, 0.6, MT('c2_acero'), GW, 3.6, 3.4, 0.7, True)
bpy.context.view_layer.update()
tot = 0
for o in bpy.data.objects:
    if ismesh(o) and o.name not in ('hair_cards', 'beard_strands', 'brow_strands', 'hair_cards_full'): tot += tris(o)
print('[T] total sin pelo', tot, 'correa', tris(ob('c11_strap_up')), 'gancho', tris(ob('c11_hook_lo')))
for o in bpy.data.objects:
    if o.type == 'MESH': o.data.update()
bpy.ops.wm.save_as_mainfile(filepath=OUT); print('[B] guardado', OUT)
