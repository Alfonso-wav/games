# T-630.6c4 g10: posproceso sobre la salida de f10: camiseta bajo la axila, piezas hundidas a ras, correa del torno al cinturon.
# blender -b --python g10_post.py -- <entrada.blend> <salida.blend>
import sys, math
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c1")
from rlib import *
from mathutils.kdtree import KDTree
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
ob = lambda n: bpy.data.objects[n]
rig = ob('TinyHuman_body.rig'); rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
C_COM = bpy.data.collections['ropa_comun']; MT = lambda n: bpy.data.materials[n]
def dg(): return bpy.context.evaluated_depsgraph_get()
def tree(names): return [BVHTree.FromObject(ob(n), dg()) for n in names]

# ---- 1) piel que asoma bajo la axila y el hombro: se pinta con la tela de manga (camiseta oscura) ----
COV = ['v4_coraza', 'v4_mangas', 'v4_yugo', 'v4_hombrera', 'v4_diagonal', 'v4_geofono', 'outfit_trousers', 'v4_rodete', 'v4_cinturon', 'v4_ataduras_mangas']
Ts = tree(COV); body = ob('TinyHuman_body'); me = body.data
if MT('v4_tela_paraguas') not in list(me.materials): me.materials.append(MT('v4_tela_paraguas'))
slot = list(me.materials).index(MT('v4_tela_paraguas')); n_exp = 0; pts = []
for p in me.polygons:
    c = body.matrix_world @ p.center; cm = c / MM
    if not (60 < cm.z < 80.5 and abs(cm.x) > 5.5 and abs(cm.x) < 14): continue
    nrm = (body.matrix_world.to_3x3() @ p.normal).normalized()
    if any(T.ray_cast(c + nrm * 0.00003, nrm, 0.003)[0] is not None for T in Ts): continue
    p.material_index = slot; n_exp += 1; pts.append(cm)
print("[S] caras de piel expuesta a camiseta", n_exp, "bbox", [round(min(q[i] for q in pts), 1) for i in range(3)] if pts else None, [round(max(q[i] for q in pts), 1) for i in range(3)] if pts else None, flush=True)

# ---- 2) piezas hundidas: se elevan a +0.06 mm sobre su soporte conservando el grosor ----
def signed(T, p):
    r = T.find_nearest(p)
    if r[0] is None: return 99.0, Vector((0, 0, 1))
    return (1.0 if (p - r[0]).dot(r[1]) >= 0 else -1.0) * r[3] / MM, r[1]
PAIRS = [('v4_cinturon', ['v4_coraza', 'outfit_trousers']), ('v4_diagonal', ['v4_coraza']), ('v4_parche', ['v4_coraza']), ('v4_hebilla', ['v4_cinturon']),
         ('v4_grapas', ['v4_parche']), ('v4_hombrera', ['v4_mangas', 'TinyHuman_body'])]
MARGIN = 0.06
for nm, tg in PAIRS:
    o = ob(nm); bpy.context.view_layer.update(); Tt = tree(tg); mw = o.matrix_world; mi = mw.inverted()
    U = []   # (posicion mm, empuje vector mm)
    for v in o.data.vertices:
        p = (mw @ v.co); best = None
        for T in Tt:
            s, n = signed(T, p)
            if best is None or abs(s) < abs(best[0]): best = (s, n)
        s, n = best
        U.append((p / MM, n.normalized() * (MARGIN - s) if s < MARGIN else Vector()))
    kd = KDTree(len(U))
    for i, (p, _) in enumerate(U): kd.insert(p, i)
    kd.balance(); worst = 0.0; moved = 0
    for i, v in enumerate(o.data.vertices):
        cand = [U[j][1] for _, j, _ in kd.find_range(U[i][0], 2.0)]
        push = max(cand, key=lambda q: q.length) if cand else Vector()
        if push.length > 1e-6:
            v.co = mi @ (mw @ v.co + push * MM); moved += 1; worst = max(worst, push.length)
    o.data.update(); print("[P]", nm.ljust(14), "vertices movidos", moved, "de", len(U), "empuje max mm", round(worst, 2), flush=True)
bpy.context.view_layer.update()

# ---- 3) correa de cuero del cinturon al torno (dos tiras que abrazan la parte alta del torno), con peso de la pelvis ----
def strip(bm, A, B, closed=True, flip=False):
    n = len(A)
    for k in range(n if closed else n - 1):
        k2 = (k + 1) % n; bm.faces.new((A[k], A[k2], B[k2], B[k]) if not flip else (A[k], B[k], B[k2], A[k2]))
PATH = [(10.9, 48.7), (12.3, 48.7), (14.0, 48.7), (15.8, 48.7), (17.8, 48.65)]   # (x, z) mm: sale de la cara exterior del cinturon y apoya sobre la tapa del torno (z 48,2 en x 14-18)
bm = bmesh.new(); WID = 2.4; TH = 0.75; cen = []
for yc in (-4.0, 2.0):
    rings = []
    for i, (x, z) in enumerate(PATH):
        j0, j1 = max(i - 1, 0), min(i + 1, len(PATH) - 1); tx, tz = PATH[j1][0] - PATH[j0][0], PATH[j1][1] - PATH[j0][1]; l = math.hypot(tx, tz); tx, tz = tx / l, tz / l
        nx, nz = -tz, tx   # normal hacia fuera/arriba
        c = Vector((x, yc, z)); cen.append(c)
        rings.append([bm.verts.new(c + Vector((nx, 0, nz)) * TH / 2 + Vector((0, -WID / 2, 0))), bm.verts.new(c + Vector((nx, 0, nz)) * TH / 2 + Vector((0, WID / 2, 0))),
                      bm.verts.new(c - Vector((nx, 0, nz)) * TH / 2 + Vector((0, WID / 2, 0))), bm.verts.new(c - Vector((nx, 0, nz)) * TH / 2 + Vector((0, -WID / 2, 0)))])
    for i in range(len(rings) - 1): strip(bm, rings[i], rings[i + 1], True, flip=True)
    for R, fl in ((rings[0], False), (rings[-1], True)):
        bm.faces.new(R if not fl else R[::-1])
    # remache de laton en el extremo del torno
bm.normal_update()
o = new_obj('v4_correa_torno', bm, MT('c2_cuero'), C_COM, True, False)
s = 0.0
for p in o.data.polygons:
    c = p.center / MM; ref = min(cen, key=lambda q: (q - c).length); s += p.normal.dot((c - ref).normalized())
if s < 0:
    bm2 = bmesh.new(); bm2.from_mesh(o.data); bmesh.ops.reverse_faces(bm2, faces=bm2.faces); bm2.to_mesh(o.data); bm2.free()
for p in o.data.polygons: p.use_smooth = False
ent = [ob('v4_cinturon'), ob('equip_winch')]; entv = [(s_, v) for s_ in ent for v in s_.data.vertices]
kd = KDTree(len(entv))
for i, (s_, v) in enumerate(entv): kd.insert(s_.matrix_world @ v.co, i)
kd.balance(); vg = {}
for v in o.data.vertices:
    acc = {}; tot = 0.0
    for _, i, dd in kd.find_n(o.matrix_world @ v.co, 6):
        s_, sv = entv[i]; w8 = 1.0 / (dd + 0.0003) ** 2; tot += w8
        for g in sv.groups: acc[s_.vertex_groups[g.group].name] = acc.get(s_.vertex_groups[g.group].name, 0.0) + g.weight * w8
    for nm_, w in acc.items():
        if nm_ not in vg: vg[nm_] = o.vertex_groups.new(name=nm_)
        vg[nm_].add([v.index], w / tot, 'REPLACE')
m = o.modifiers.new('Armature', 'ARMATURE'); m.object = rig
o.data.calc_loop_triangles(); print("[W] correa tris", len(o.data.loop_triangles), "grupos", list(vg), flush=True)

rig.data.pose_position = 'POSE'; bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=a[1]); print("[OK] guardado", a[1])
