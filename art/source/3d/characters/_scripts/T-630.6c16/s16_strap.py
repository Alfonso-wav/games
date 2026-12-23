# T-630.6c16 paso 3: correa del asa. Muñequera de cuero sobre el puño izquierdo de la manga y tira plana hasta la presilla del asa. mm y ejes locales de la barrena.
# blender -b --python s16_strap.py -- <entrada> <salida>   env: WID 1.6 (ancho), SAG -.3 (caida; negativo = arco leve sobre el geofono), T0/T1 (muñequera, mm desde la boca hacia el codo), ANG (angulo de salida, 0 = arriba)
import bpy, sys, os, math, numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0]); bpy.context.scene.frame_set(1)
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c12")
from p12lib import *
from mathutils.bvhtree import BVHTree
E = lambda k, d: float(os.environ.get(k, d)); WID, SAG, T0, T1, ANG, TH = E('WID', 1.6), E('SAG', -.3), E('T0', .35), E('T1', 2.25), E('ANG', 20), .3
root = bpy.data.objects['carburo_hand_drill']; RW = root.matrix_world.copy(); RI = RW.inverted(); dg = bpy.context.evaluated_depsgraph_get()
def lm(n, vg=None):
    o = bpy.data.objects[n]; oe = o.evaluated_get(dg); me = oe.to_mesh(); M = RI @ oe.matrix_world; V = [(M @ v.co) * 1000 for v in me.vertices]; me.calc_loop_triangles(); T = [tuple(t.vertices) for t in me.loop_triangles]
    if vg: g = o.vertex_groups[vg].index; ok = {v.index for v in o.data.vertices if any(q.group == g and q.weight > .5 for q in v.groups)}; T = [t for t in T if all(i in ok for i in t)]
    oe.to_mesh_clear(); return V, T
V1, T1_ = lm('v4_mangas', 'lowerarm_l'); V2, T2_ = lm('v4_ataduras_mangas', 'lowerarm_l'); k = len(V1); SV = V1 + V2; ST = T1_ + [tuple(i + k for i in t) for t in T2_]; SB = BVHTree.FromPolygons(SV, ST)
J = RI @ (rig.matrix_world @ rig.pose.bones['hand_l'].head) * 1000; L = RI @ (rig.matrix_world @ rig.pose.bones['lowerarm_l'].head) * 1000; ax = (J - L).normalized()
us = sorted({i for t in T1_ for i in t}); tm = max((V1[i] - J).dot(ax) for i in us); Q = [V1[i] for i in us if (V1[i] - J).dot(ax) > tm - 2.2]; c = sum(Q, Vector()) / len(Q); c = c + ax * (tm - (c - J).dot(ax))
ut = sorted({i for t in T2_ for i in t}); at = [tm - (V2[i] - J).dot(ax) for i in ut]; near = [x for x in at if x < 6]; print('[K] atadura del puño: de %.2f a %.2f mm de la boca' % (min(near), max(near)) if near else '[K] sin atadura cerca')
up = Vector((0, 0, 1)); up = (up - ax * up.dot(ax)).normalized(); inn = up.cross(ax); inn = inn if inn.x < 0 else -inn     # inn: hacia la barrena
def surf(ang, t):
    d = up * math.cos(ang) + inn * math.sin(ang); o = c - ax * t; q = SB.ray_cast(o + d * 7, -d, 7); return (q[0], d, (q[0] - o).length) if q[0] else (o + d * 2.7, d, 2.7)
bm = bmesh.new()
def strip(S, closed=False, caps=True):
    """S: lista de secciones (4 puntos en orden)"""
    R = [[bm.verts.new(p) for p in s] for s in S]; n = len(R)
    for i in range(n if closed else n - 1):
        for j in range(4): bm.faces.new((R[i][j], R[(i + 1) % n][j], R[(i + 1) % n][(j + 1) % 4], R[i][(j + 1) % 4]))
    if caps and not closed: bm.faces.new(R[0]); bm.faces.new(R[-1][::-1])
# ---- muñequera: se apoya en lo que sobresalga de la manga en su franja ----
N = 22; S = []; rad = []
for i in range(N):
    g = 2 * math.pi * i / N; r = max(surf(g + dg_, t)[2] for t in np.linspace(T0, T1, 5) for dg_ in (-.12, 0, .12)); rad.append(r)
rad = np.array(rad); rad = np.maximum(rad, (np.roll(rad, 1) + rad + np.roll(rad, -1)) / 3); band = []
for i in range(N):
    g = 2 * math.pi * i / N; d = up * math.cos(g) + inn * math.sin(g); r = rad[i] + .05; o0, o1 = c - ax * T0, c - ax * T1; S.append((o0 + d * r, o0 + d * (r + TH), o1 + d * (r + TH), o1 + d * r))
strip(S, True); rr = lambda g: float(np.interp((g % (2 * math.pi)) / (2 * math.pi) * N, range(N + 1), list(rad) + [rad[0]])) + .05 + TH
# ---- hebilla de laton en la cara que ve la camara ----
gb = math.radians(-62); om = c - ax * (T0 + T1) / 2
def at_(g, h, s): d = up * math.cos(g) + inn * math.sin(g); return om + d * (rr(g) + h) + ax * s
h0 = len(bm.faces); hw = (T1 - T0) / 2 + .22
for g0, g1, s0, s1 in ((-.30, .30, hw - .22, hw), (-.30, .30, -hw, -hw + .22), (-.30, -.21, -hw, hw), (.21, .30, -hw, hw), (-.05, .02, -hw + .1, hw - .1)): strip([[at_(gb + g, h, s) for g, h in ((g0, .0), (g1, .0), (g1, .24), (g0, .24))] for s in (s0, s1)])
bm.faces.ensure_lookup_table(); brass = [bm.faces[i] for i in range(h0, len(bm.faces))]
# ---- tira ----
GV, GT = [], []
for n_ in ('v4_geofono', 'v4_geofono_membrana'): v_, t_ = lm(n_); k = len(GV); GV += v_; GT += [tuple(i + k for i in t) for t in t_]
GB = BVHTree.FromPolygons(GV, GT)
an = math.radians(ANG); path = []   # (centro, ancho, normal)
for g in np.linspace(an - .75, an, 5): d = up * math.cos(g) + inn * math.sin(g); path.append((om + d * (rr(g) + TH / 2 + .01), ax.copy(), d))
DP = lm('carburo_hand_drill'); ring = [p for p in DP[0] if 8.2 < p.x < 9.0 and -10.7 < p.y < -7.7 and -4.1 < p.z < -1.1]; print('[K] presilla n', len(ring), 'z max %.2f' % max(p.z for p in ring), 'x %.2f/%.2f' % (min(p.x for p in ring), max(p.x for p in ring)))
zt = max(p.z for p in ring); bar = Vector((8.6, E('YB', -9.2), zt - .4)); hx = .3 + .06 + TH / 2; hz = .4 + .2 + TH / 2
Y = Vector((0, 1, 0)); neck = bar + Vector((.15, 0, hz + .55)); P0, P1 = path[-1][0], neck; tg = inn * math.cos(an) - up * math.sin(an); m = 13
B1, B2 = P0 + tg * 2.0, P1 + (P0 - P1).normalized() * 1.2 + Vector((0, 0, .6))
for i in range(1, m + 1):
    u = i / m; p = P0 * (1 - u) ** 3 + B1 * 3 * u * (1 - u) ** 2 + B2 * 3 * u * u * (1 - u) + P1 * u ** 3; p.z -= SAG * 4 * u * (1 - u) * .5
    for _ in range(12):     # se separa del geofono (los dos cantos de la tira)
        s = u * u * (3 - 2 * u); w_ = (ax * (1 - s) + (Y if ax.dot(Y) > 0 else -Y) * s).normalized(); mv = Vector()
        for e in (-1, 0, 1):
            x = p + w_ * e * (WID / 2); h, nn_, _, dd = GB.find_nearest(x, 3)
            if h is None: continue
            sd = dd if (x - h).dot(nn_) > 0 else -dd
            if sd < .5: q = nn_ * (.52 - sd); mv = q if q.length > mv.length else mv
        if mv.length < 1e-4: break
        p = p + mv
    s = u * u * (3 - 2 * u); w = (ax * (1 - s) + (Y if ax.dot(Y) > 0 else -Y) * s).normalized(); path.append((p, w, None))
n0 = len(path); sd_ = (path[-3][0] - path[-1][0]).normalized(); un = Vector((-sd_.z, 0, sd_.x)).normalized(); un = un if un.x < 0 else -un
for x, z in ((hx, hz * .7), (hx + .02, 0), (hx * .7, -hz * .85), (0, -hz * 1.05), (-hx * .7, -hz * .85), (-hx - .02, 0), (-hx, hz * .7)): path.append((bar + Vector((x, 0, z)), path[n0 - 1][1], None))
for k in (0, .7, 1.5): path.append((P1 + sd_ * k + un * TH * 1.08, path[n0 - 1][1], None))     # cabo doblado, por encima de la tira
C = [p for p, _, _ in path]; S = []; prev = None
for i, (p, w, d) in enumerate(path):
    t = (C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)]).normalized(); w = (w - t * w.dot(t)).normalized(); nn = t.cross(w).normalized()
    if d is not None and nn.dot(d) < 0: nn = -nn
    if prev is not None and nn.dot(prev) < 0: nn = -nn
    prev = nn; W2 = WID / 2 * (.52 if i >= n0 - 1 else .75 if i == n0 - 2 else 1); h = TH / 2; S.append((p - w * W2 - nn * h, p + w * W2 - nn * h, p + w * W2 + nn * h, p - w * W2 + nn * h))
strip(S)
print('[K] tira largo libre %.2f mm, recta %.2f' % (sum((C[i + 1] - C[i]).length for i in range(4, n0 - 1)), (P1 - P0).length))
# remaches: en la muñequera y en el cuello
h1 = len(bm.faces)
def rivet(p, n, r=.3, h=.16):
    n = n.normalized(); u = n.cross(Vector((.3, .5, .8))).normalized(); v = n.cross(u); lo = [bm.verts.new(p + (u * math.cos(k * math.pi / 3) + v * math.sin(k * math.pi / 3)) * r) for k in range(6)]; hi = [bm.verts.new(p + (u * math.cos(k * math.pi / 3) + v * math.sin(k * math.pi / 3)) * r * .7 + n * h) for k in range(6)]
    for k in range(6): bm.faces.new((lo[k], lo[(k + 1) % 6], hi[(k + 1) % 6], hi[k]))
    bm.faces.new(hi)
g = an - .5; d = up * math.cos(g) + inn * math.sin(g)
for s in (-.45, .45): rivet(om + d * (rr(g) + TH) + ax * s, d)
bm.faces.ensure_lookup_table(); brass += [bm.faces[i] for i in range(h1, len(bm.faces))]
for f in brass: f.material_index = 1
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bmesh.ops.triangulate(bm, faces=bm.faces[:])
# ---- a mundo y al hueso del antebrazo ----
pb = rig.pose.bones['lowerarm_l']; M = (rig.matrix_world @ pb.matrix @ rig.data.bones['lowerarm_l'].matrix_local.inverted()).inverted() @ RW
for v in bm.verts: v.co = M @ (v.co * .001)
n = 'c16_correa_asa'; old = bpy.data.objects.get(n)
if old: bpy.data.objects.remove(old, do_unlink=True)
me = bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(n, me); bpy.data.objects['TinyHuman_body'].users_collection[0].objects.link(o); o.matrix_world = rig.matrix_world.copy()
def lin(h): q = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in q] + [1]
for nm, h, ro, mt in (('c16_correa_cuero', os.environ.get('HEXC', '#5E4030'), .68, 0), ('c16_correa_laton', '#8C6A34', .42, 1)):
    q = bpy.data.materials.get(nm) or bpy.data.materials.new(nm); q.use_nodes = True; b = next(x for x in q.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = lin(h); b.inputs['Roughness'].default_value = ro; b.inputs['Metallic'].default_value = mt; me.materials.append(q)
o.vertex_groups.new(name='lowerarm_l').add(list(range(len(me.vertices))), 1.0, 'REPLACE'); md = o.modifiers.new('Armature', 'ARMATURE'); md.object = rig; bv = o.modifiers.new('WN', 'WEIGHTED_NORMAL') if False else None
print('[K] tris', len(me.polygons)); bpy.ops.wm.save_as_mainfile(filepath=a[1]); print('[K] objetos', len(bpy.data.objects))
