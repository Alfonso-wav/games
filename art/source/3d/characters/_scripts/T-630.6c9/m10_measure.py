# T-630.6c9 m10: mediciones sobre el .blend GUARDADO (reabierto). REST y POSE.
# blender -b --python m10_measure.py -- <carburo.blend>
import sys, math
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c1")
from rlib import *
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
ob = lambda n: bpy.data.objects[n]; rig = ob('TinyHuman_body.rig')
def pose(p): rig.data.pose_position = p; bpy.context.view_layer.update()
def ismesh(o): return o.type == 'MESH' and not (o.users_collection and o.users_collection[0].name.startswith('_cabeza')) and not o.hide_render
def ev(o):
    oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); me.calc_loop_triangles()
    P = [oe.matrix_world @ v.co / MM for v in me.vertices]; T = [(t.vertices[0], t.vertices[1], t.vertices[2]) for t in me.loop_triangles]; oe.to_mesh_clear(); return P, T
def tree_of(names):
    V = []; Tr = []
    for n in names:
        P, T = ev(ob(n)); b = len(V); V += P; Tr += [(x + b, y + b, z + b) for x, y, z in T]
    return BVHTree.FromPolygons(V, Tr), V
MESHES = [o for o in bpy.data.objects if ismesh(o)]
EQ = [o.name for o in MESHES if o.name.startswith('c7_')]
CL = lambda n: n.startswith(('v4_coraza', 'v4_rodete', 'v4_hombrera', 'v4_yugo', 'v4_cinturon', 'v4_diagonal', 'v4_parche', 'v4_grapas', 'v4_correa'))
GRP = lambda n: ('casco+lampara' if n.startswith(('c7_casco', 'c7_lampara', 'c7_banda', 'c7_barbuquejo')) else 'gasogeno+tubo' if n.startswith('c7_gasogeno') else 'cartuchos' if n.startswith('c7_cartuchos') else None)
TOPE = {'casco+lampara': 3500, 'gasogeno+tubo': 3000, 'cartuchos': 1500}
for pz in ('REST', 'POSE'):
    pose(pz); print('=== %s ===' % pz); g = {}; tot = 0; hair = 0
    for o in MESHES:
        t = len(ev(o)[1])
        if o.name in ('hair_cards', 'beard_strands', 'brow_strands'): hair += t; continue
        tot += t; k = GRP(o.name)
        if k: g[k] = g.get(k, 0) + t
    print('[N] total sin pelo %d (tope 35500: %s) | pelo %d' % (tot, 'CUMPLE' if tot <= 35500 else 'NO CUMPLE', hair))
    for k, tp in TOPE.items(): print('[N] %-14s %5d tope %d %s' % (k, g.get(k, 0), tp, 'CUMPLE' if g.get(k, 0) <= tp else 'NO CUMPLE'))
    if pz == 'REST':
        for o in MESHES:
            if o.name.startswith('c7_'): print('[N]   ', o.name.ljust(26), len(ev(o)[1]))
    allz = [p.z for o in MESHES for p in ev(o)[0]]; print('[H] altura max z - min z: %.2f mm (max %.2f min %.2f)' % (max(allz) - min(allz), max(allz), min(allz)))
pose('POSE')
# ---------- cartuchos: penetracion contra cuerpo y ropa, tres ejes, y distancia al brazo derecho ----------
body_t, _ = tree_of([o.name for o in MESHES if CL(o.name) or o.name in ('TinyHuman_body', 'outfit_trousers')])
cloth_t, _ = tree_of([o.name for o in MESHES if CL(o.name) or o.name == 'outfit_trousers'])
bo = ob('TinyHuman_body'); gn = {g_.index: g_.name for g_ in bo.vertex_groups}
oe = bo.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); me.calc_loop_triangles()
PW = [oe.matrix_world @ v.co / MM for v in me.vertices]
WA = [sum(q.weight for q in bo.data.vertices[i].groups if gn[q.group] in ('upperarm_r', 'lowerarm_r', 'hand_r', 'clavicle_r', 'shoulder_r')) for i in range(len(PW))]
tr = [tuple(t.vertices) for t in me.loop_triangles if all(WA[i] > 0.6 for i in t.vertices)]; T_ARM = BVHTree.FromPolygons(PW, tr); oe.to_mesh_clear()
BAR = Vector((-10, 4.5, 68))   # hueco de la barrena guardada
for n in EQ:
    if n == 'c7_lampara_llama' or not n.startswith(('c7_cartuchos', 'c7_gasogeno')): continue
    P = ev(ob(n))[0]; dpen = {0: 0.0, 1: 0.0, 2: 0.0}; dmin = 1e9; darm = 1e9; ni = 0
    for p in P:
        loc, nor, idx, dist = body_t.find_nearest(p)
        if loc is not None: dmin = min(dmin, dist)
        la, na, ia, da = T_ARM.find_nearest(p)
        if la is not None: darm = min(darm, da)
        ins = []
        for ax, dr in enumerate(((1, 0, 0), (0, 1, 0), (0, 0, 1))):
            h = body_t.ray_cast(p, Vector(dr), 400.0); c = 0; q = p.copy()
            while h[0] is not None and c < 20: c += 1; q = h[0] + Vector(dr) * 1e-4; h = body_t.ray_cast(q, Vector(dr), 400.0)
            ins.append(c % 2)
        if sum(ins) >= 2 and loc is not None: ni += 1; dpen[0] = max(dpen[0], dist)
        if loc is not None and (p - loc).dot(nor) < 0: dpen[1] = max(dpen[1], dist)   # por detras de la superficie vecina (normal saliente)
        if la is not None and (p - la).dot(na) < 0: dpen[2] = max(dpen[2], da)
    print('[P] %-26s verts %4d dentro(2 de 3 ejes): %3d penetracion max %.2f mm | tras la normal ropa/cuerpo %.2f | tras la normal brazo %.2f | dist. minima ropa/cuerpo %.2f | dist. al brazo %.2f' % (n, len(P), ni, dpen[0], dpen[1], dpen[2], dmin, darm))
# penetracion fiable: rayo desde fuera hacia cada vertice en 3 direcciones; si la primera superficie de ropa/cuerpo esta ANTES del vertice, el vertice esta detras = penetra
for n in [n for n in EQ if n.startswith('c7_cartuchos')]:
    P = ev(ob(n))[0]; sg_ = 0.0
    for p in P:
        loc, nor, idx, dist = cloth_t.find_nearest(p)
        if loc is not None and (p - loc).dot(nor) < 0: sg_ = max(sg_, dist)
    print('[S] %-22s hundimiento tras la normal de la ropa mas cercana: %.2f mm' % (n, sg_))
    for lbl, TT in (('ropa+cuerpo', body_t), ('solo ropa', cloth_t)):
        res = []
        for ang in (-135, -110, -85):
            ar = math.radians(ang); dr = Vector((math.sin(ar), math.cos(ar), 0)); worst = 0.0; cnt = 0
            for p in P:
                o = p + dr * 60; h = TT.ray_cast(o, -dr, 70.0)
                if h[0] is not None:
                    dpen_ = 60.0 - (h[0] - o).length
                    if dpen_ > 0.05: cnt += 1; worst = max(worst, dpen_)
            res.append('ang %d: %.2f mm (%d verts)' % (ang, worst, cnt))
        print('[Q] %-22s %-11s penetracion desde fuera | %s' % (n, lbl, ' | '.join(res)))
# distancia de los cartuchos al volumen de la barrena (caja x -17..-3, z 62..90 aprox, y>3.0) y al brazo
cart = [p for n in EQ if n.startswith('c7_cartuchos') for p in ev(ob(n))[0]]
print('[B] cartuchos: z max %.2f (barrena a z>=62), y max %.2f x min %.2f' % (max(p.z for p in cart), max(p.y for p in cart), min(p.x for p in cart)))
# ---------- casco contra rodete con la cabeza girada ----------
rod_t, _ = tree_of([o.name for o in MESHES if o.name.startswith('v4_rodete')])
pb = rig.pose.bones['head']; pb.rotation_mode = 'XYZ'; base = pb.rotation_euler.copy()
for yaw, tilt in ((0, 0), (25, 0), (-25, 0), (0, 15), (0, -15), (25, 15), (-25, -15)):
    pb.rotation_euler = (base.x + math.radians(tilt), base.y + math.radians(yaw), base.z); bpy.context.view_layer.update(); dm = 1e9; pen = 0; where = None
    for n in ('c7_casco_rosca', 'c7_casco_forro', 'c7_casco_vidrio', 'c7_casco_cupula'):
        for p in ev(ob(n))[0]:
            loc, nor, idx, dist = rod_t.find_nearest(p)
            if loc is not None and dist < dm: dm = dist; where = (n, p.copy())
            if loc is not None:
                h = rod_t.ray_cast(p, Vector((0, 0, 1)), 400.0); c = 0
                while h[0] is not None and c < 20: c += 1; h = rod_t.ray_cast(h[0] + Vector((0, 0, 1e-4)), Vector((0, 0, 1)), 400.0)
                pen += c % 2
    print('[R] casco-rodete giro %+d inclinacion %+d: distancia minima %.3f mm (%s %.1f %.1f %.1f) vertices dentro: %d' % ((yaw, tilt, dm, where[0]) + tuple(where[1]) + (pen,)))
pb.rotation_euler = base; bpy.context.view_layer.update()
# ---------- hebilla: caja en POSE ----------
P = ev(ob('v4_hebilla'))[0]; print('[HB] hebilla x %.2f..%.2f z %.2f..%.2f (alto %.2f ancho %.2f)' % (min(p.x for p in P), max(p.x for p in P), min(p.z for p in P), max(p.z for p in P), max(p.z for p in P) - min(p.z for p in P), max(p.x for p in P) - min(p.x for p in P)))
# ---------- estiramiento del tubo ----------
tb = ob('c7_gasogeno_tubo'); sg = 8; ring = lambda P, r: sum((P[r * sg + k] for k in range(sg)), Vector()) / sg
ib = next(r for r in range(len(tb.data.vertices) // sg) if all(sum(q.weight for q in tb.data.vertices[r * sg + k].groups if tb.vertex_groups[q.group].name == 'head') > .99 for k in range(sg)))
for yaw in (0, 25, -25):
    pb.rotation_euler = (base.x, base.y + math.radians(yaw), base.z); bpy.context.view_layer.update(); P = ev(tb)[0]
    cen = [ring(P, r) for r in range(ib + 1)]; L = sum((cen[i + 1] - cen[i]).length for i in range(ib)); ch = (cen[ib] - cen[0]).length
    if yaw == 0: L0 = L
    print('[T] giro %+3d: cuerda %.2f longitud %.2f holgura %.2f mm' % (yaw, ch, L0, L0 - ch))
pb.rotation_euler = base; bpy.context.view_layer.update()
