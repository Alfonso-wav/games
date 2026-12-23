# T-630.6c18 g18: FASE 1. v5 -> v6 (v5 no se toca): guantes gruesos con punta redonda, puno ancho, remiendo con costura,
# sombreado por angulo en deposito/tapa/valvula/portabrocas, hombrera pegada al hombro. Reentrante: siempre parte de v5.
# blender -b --python g18_gloves.py -- <v5.blend> <v6.blend>
import sys, math, bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c18")
from g18lib import *
a = sys.argv[sys.argv.index('--') + 1:]; SRC, OUT = a[0], a[1]
MM = 0.001
bpy.ops.wm.open_mainfile(filepath=SRC)
assert 'c18_remiendo' not in bpy.data.materials, 'ya construido'
bpy.ops.wm.save_as_mainfile(filepath=OUT)
rig = bpy.data.objects['TinyHuman_body.rig']; rig.data.pose_position = 'POSE'; bpy.context.view_layer.update()
gl = bpy.data.objects['c17_guantes']; sk = Skin(rig); W = vweights(gl); n = len(gl.data.vertices)
# validar el skinning propio contra el evaluado
oe = gl.evaluated_get(bpy.context.evaluated_depsgraph_get()); me_e = oe.to_mesh(); Pe = [oe.matrix_world @ v.co for v in me_e.vertices]; oe.to_mesh_clear()
P0 = sk.posed(gl, W); print('[V] error skinning propio vs evaluado (mm) max', round(max((P0[i] - Pe[i]).length for i in range(n)) * 1000, 4))
VC = vchains(rig, gl, sk, W)
before = measure(gl, rig, sk, 'v5 ANTES', VC)
# ---- 1) dedos: radio objetivo por dedo (limitado por la separacion con el vecino) y punta esferica
RB = {'thumb': 1.45, 'index': 1.45, 'middle': 1.45, 'ring': 1.45, 'pinky': 1.45}    # factor sobre la mediana actual
order = ['thumb', 'index', 'middle', 'ring', 'pinky']
class _D(dict):
    def __missing__(self, k): return []
CH = _D(VC)
def chdist(c1, c2):
    m = 9e9
    for a1, b1 in c1:
        for k in range(9):
            p = a1.lerp(b1, k / 8); m = min(m, min(seg_dist(p, a2, b2)[0].length for a2, b2 in c2))
    return m
RMAX = {}
for s in ('l', 'r'):
    for i, f in enumerate(order):
        if not CH[(f, s)]: continue
        nb = [chdist(CH[(f, s)], CH[(g, s)]) for g in (order[i - 1] if i else None, order[i + 1] if i < 4 else None) if g and CH[(g, s)]]
        RMAX[(f, s)] = (min(nb) / 2 - 0.00006) if nb else 0.0009
print('[X] radio maximo por vecinos (mm):', {k[0] + k[1]: round(v * 1000, 2) for k, v in RMAX.items()})
disp = {}
for i in range(n):
    fs = {}
    for k, x in W[i].items():
        for f in FING:
            if k.startswith(f + '_'): fs[(f, k[-1])] = fs.get((f, k[-1]), 0) + x
    if not fs: continue
    key = max(fs, key=fs.get); fw = fs[key]
    if fw < .35 or not CH[key]: continue
    f, s = key; ch = CH[key]; p = P0[i]
    medi = before.get(f + s, (0.7,))[0] * MM
    R0 = min(medi * RB[f], RMAX.get(key, 0.0009)); R0 = max(R0, medi)
    lens = [(b - a_).length for a_, b_ in ch for a_, b in [(a_, b_)]]; L = sum(lens)
    best = None
    for j, (a_, b_) in enumerate(ch):
        d, t = seg_dist(p, a_, b_)
        if best is None or d.length < best[0].length: best = (d, t, j)
    d, t, j = best; sp = sum(lens[:j]) + t * lens[j]; r = d.length; c = p - d
    Rt = R0 * (1 - .12); lastdir = (ch[-1][1] - ch[-1][0]).normalized(); C = ch[-1][1] - lastdir * Rt * .9
    tip = (j == len(ch) - 1 and t * lens[j] >= lens[j] - Rt * 1.1) or (p - C).dot(lastdir) > 0
    if tip:
        u = p - C
        if u.length < 1e-9: u = lastdir
        newp = C + u.normalized() * (Rt + 0.00008)
    else:
        Rs = R0 * (1 - .12 * sp / L); dd = d.normalized() if r > 1e-7 else Vector((0, 0, 1)); newp = c + dd * max(r, Rs + 0.00008)
    disp[i] = (newp - p) * sm((fw - .35) / .4)
# ---- 2) puno ancho (reposo local) y desplazamiento de dedos a reposo
bm = bmesh.new(); bm.from_mesh(gl.data); bm.verts.ensure_lookup_table(); bm.normal_update()
for i, v in enumerate(bm.verts):
    side = 'l' if W[i].get('lowerarm_l', 0) + W[i].get('hand_l', 0) > W[i].get('lowerarm_r', 0) + W[i].get('hand_r', 0) else 'r'
    LA = rig.data.bones['lowerarm_' + side]; ax = (LA.tail_local - LA.head_local).normalized(); t = (v.co * 1000 - LA.head_local * 1000).dot(ax)
    wl = W[i].get('lowerarm_' + side, 0)
    if wl > .3:
        ex = .28 * sm((t - 11.9 - .1) / .5) * sm((11.9 + 2.4 - t) / 1.8); v.co = v.co + v.normal * ex * MM
    if i in disp: v.co = sk.to_rest(gl, i, P0[i] + disp[i], W) if False else v.co
bm.to_mesh(gl.data); bm.free(); gl.data.update()
# los dedos se mueven en POSE y se pasan a reposo con la matriz de piel (el cuff ya esta en el reposo)
P1 = sk.posed(gl, W)
for i, dv in disp.items(): gl.data.vertices[i].co = sk.to_rest(gl, i, P1[i] + dv, W)
gl.data.update()
after = measure(gl, rig, sk, 'v6 DESPUES (relleno)', VC)
# ---- 3) remiendo en el dorso de cada mano + costuras
P2 = sk.posed(gl, W); mp = bpy.data.materials
m_rem = mp['c2_cuero'].copy(); m_rem.name = 'c18_remiendo'
for nd in m_rem.node_tree.nodes:
    if nd.type == 'BSDF_PRINCIPLED': c = list(nd.inputs['Base Color'].default_value); nd.inputs['Base Color'].default_value = (min(1, c[0] * 1.5), min(1, c[1] * 1.4), min(1, c[2] * 1.15), 1)
gl.data.materials.append(m_rem)
bm = bmesh.new(); bm.from_mesh(gl.data); dl = bm.verts.layers.deform.verify(); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table(); bm.normal_update()
for f in bm.faces:       # costuras existentes mas grandes
    if f.material_index == 1:
        c = sum((v.co for v in f.verts), Vector()) / 4
        for v in f.verts: v.co = c + (v.co - c) * 1.8
bm.normal_update()
H_PATCH = .18 * MM; RP = 1.9 * MM; npatch = 0; nst = 0
for side in ('l', 'r'):
    import numpy as np
    hv = [i for i in range(n) if W[i].get('hand_' + side, 0) > .5]; fv = [i for i in range(n) if sum(x for k, x in W[i].items() if k.endswith('_' + side) and k.split('_')[0] in FING) > .5]
    Hc = sum((P2[i] for i in hv), Vector()) / len(hv); Fc = sum((P2[i] for i in fv), Vector()) / len(fv)
    X = np.array([tuple(P2[i] - Hc) for i in hv]); nn_ = Vector(tuple(np.linalg.svd(X, full_matrices=False)[2][2])).normalized()
    LA = rig.pose.bones['lowerarm_' + side]; armax = (LA.tail - LA.head).normalized(); fo = Fc - Hc; fo = fo - armax * fo.dot(armax)
    dors = -nn_ if fo.dot(nn_) > 0 else nn_
    Q = Hc + (Fc - Hc) * .25 + dors * .0010
    sv = min(hv, key=lambda i: (P2[i] - Q).length); Qs = P2[sv]
    print('[P] Hc', [round(x * 1000, 2) for x in Hc], 'Fc', [round(x * 1000, 2) for x in Fc], 'n', [round(x, 2) for x in nn_], 'fo.n', round(fo.dot(nn_) * 1000, 2))
    pf = []
    for f in bm.faces:
        if f.material_index != 0: continue
        cen = sum((P2[v.index] for v in f.verts), Vector()) / len(f.verts)
        if (cen - Qs).length < RP and all(W[v.index].get('hand_' + side, 0) > .3 for v in f.verts) and f.normal.dot(sk.mat(W[f.verts[0].index])[1].to_3x3() @ dors) > .15: pf.append(f)
    S = set(pf); print('[P] lado', side, 'caras de remiendo', len(pf), 'dorso', [round(x, 2) for x in dors], 'semilla', sv, 'Qs mm', [round(x * 1000, 2) for x in Qs])
    lift = {}
    for f in pf:
        for v in f.verts:
            if v.index not in lift:
                nv = bm.verts.new(v.co + v.normal * H_PATCH)
                for k, x in v[dl].items(): nv[dl][k] = x
                lift[v.index] = nv
    for f in pf:
        nf = bm.faces.new([lift[v.index] for v in f.verts]); nf.material_index = 2; nf.smooth = True
    bnd = []
    for e in {e for f in pf for e in f.edges}:
        ls = [f for f in e.link_faces if f in S]
        if len(ls) == 1: bnd.append((e, ls[0]))
    for e, f in bnd:
        for l in f.loops:
            if l.edge is e: A, B = l.vert, l.link_loop_next.vert
        q = bm.faces.new([A, B, lift[B.index], lift[A.index]]); q.material_index = 2; q.smooth = True
        lA, lB = lift[A.index].co, lift[B.index].co; mid = (lA + lB) / 2; t = (lB - lA).normalized(); nn = (A.normal + B.normal).normalized(); acr = nn.cross(t).normalized()
        c = mid - acr * .17 * MM + nn * .03 * MM; hl, hw = .15 * MM, .05 * MM
        vs = [bm.verts.new(c + acr * sx * hl + t * sy * hw) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for v_ in vs:
            for k, x in A[dl].items(): v_[dl][k] = x
        sf = bm.faces.new(vs); sf.material_index = 1; sf.smooth = False; nst += 1
    npatch += len(pf)
bm.normal_update(); bm.to_mesh(gl.data); bm.free(); gl.data.update()
print('[P] remiendos caras', npatch, 'puntadas nuevas', nst, 'glove tris', sum(len(p.vertices) - 2 for p in gl.data.polygons))
# ---- 4) sombreado por angulo en deposito, tapa, valvula y portabrocas
for nm in ('c7_gasogeno', 'c7_gasogeno_tapa', 'c7_gasogeno_valvula', 'carburo_drill_crown', 'carburo_drill_fiador'):
    o = bpy.data.objects[nm]; b2 = bmesh.new(); b2.from_mesh(o.data); k = 0
    for e in b2.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(34): e.smooth = False; k += 1
        else: e.smooth = True
    for f in b2.faces: f.smooth = True
    b2.to_mesh(o.data); b2.free(); o.data.update(); print('[N]', nm, 'aristas duras', k)
# ---- 5) hombrera: huecos con el hombro
hb = bpy.data.objects['v4_hombrera']; HW = vweights(hb); HP = sk.posed(hb, HW)
V = []; F = []
for nm in ('TinyHuman_body', 'v4_mangas', 'v4_yugo', 'v4_coraza', 'v4_rodete'):
    o = bpy.data.objects[nm]; P = sk.posed(o); o.data.calc_loop_triangles(); b = len(V); V += P; F += [tuple(b + i for i in t.vertices) for t in o.data.loop_triangles]
bvh = BVHTree.FromPolygons(V, F); G = []; D = []
for p in HP:
    loc, nrm, idx, dist = bvh.find_nearest(p); G.append(dist * 1000); D.append((loc - p))
Gs = sorted(G); print('[H] huecos hombrera->resto (mm) min %.3f p10 %.3f mediana %.3f p90 %.3f' % (Gs[0], Gs[len(Gs) // 10], Gs[len(Gs) // 2], Gs[int(len(Gs) * .9)]))
near = [D[i] for i in range(len(HP)) if G[i] < Gs[len(Gs) // 2] + .3]; mv = sum(near, Vector()) / len(near)
amt = min(Gs[len(Gs) // 10] - .08, Gs[0] - .05)
if amt > .03 and mv.length > 0:
    sh = mv.normalized() * amt * MM
    for i, v in enumerate(hb.data.vertices): v.co = sk.to_rest(hb, i, HP[i] + sh, HW)
    hb.data.update(); HP2 = sk.posed(hb, HW); g2 = sorted(bvh.find_nearest(p)[3] * 1000 for p in HP2); print('[H] hombrera desplazada %.3f mm; huecos despues min %.3f p10 %.3f mediana %.3f' % (amt, g2[0], g2[len(g2) // 10], g2[len(g2) // 2]))
else: print('[H] hombrera sin desplazar (amt %.3f)' % amt)
bpy.ops.wm.save_mainfile()
print('[DONE] guardado', OUT)
