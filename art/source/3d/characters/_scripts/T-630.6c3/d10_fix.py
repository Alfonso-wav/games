# T-630.6c3 d10: retoques de la ropa comun del humano excavador. Parte de una copia del .blend guardado y escribe otra.
# blender -b --python d10_fix.py -- <pasos separados por comas> <salida.blend> [<origen.blend>]
# pasos: soles, cana, yugo, rodete, puños, rodilleras, hombrera, laton
import sys, math, json
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c1")
from rlib import *
from mathutils.kdtree import KDTree
a = sys.argv[sys.argv.index('--') + 1:]
STEPS = a[0].split(','); OUT = a[1]; SRC = a[2] if len(a) > 2 else "C:/tmp/c3/base.blend"
bpy.ops.wm.open_mainfile(filepath=SRC)
ob = lambda n: bpy.data.objects[n]
rig = ob('TinyHuman_body.rig'); rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
C_COM = bpy.data.collections['ropa_comun']
MT = lambda n: bpy.data.materials[n]
body, coraza, mangas, tro, boots, rodete = ob('TinyHuman_body'), ob('v4_coraza'), ob('v4_mangas'), ob('outfit_trousers'), ob('outfit_boots'), ob('v4_rodete')
LEATHER, RUBBER, WOOL, STEEL = MT('c2_cuero'), MT('c2_goma'), MT('c2_lana'), MT('c2_acero')

def ev_pts(o):
    dg = bpy.context.evaluated_depsgraph_get(); oe = o.evaluated_get(dg); me = oe.to_mesh()
    P = [(oe.matrix_world @ v.co) / MM for v in me.vertices]; oe.to_mesh_clear(); return P
def eval_tris(o):
    oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); me.calc_loop_triangles(); t = len(me.loop_triangles); oe.to_mesh_clear(); return t
def base_tris(me):
    me.calc_loop_triangles(); return len(me.loop_triangles)
def decimate(o, target_eval):
    bt = base_tris(o.data); et = eval_tris(o); target_base = target_eval * bt / et
    if bt <= target_base: return
    tmp = o.copy()
    for c in o.users_collection: c.objects.link(tmp)
    for m in list(tmp.modifiers): tmp.modifiers.remove(m)
    dm = tmp.modifiers.new('dec', 'DECIMATE'); dm.decimate_type = 'COLLAPSE'; dm.use_collapse_triangulate = False
    lo, hi, best, bd = 0.02, 1.0, None, 1e18
    for i in range(10):
        r = (lo + hi) / 2; dm.ratio = r; bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        t = base_tris(me); d = abs(t - target_base)
        if d < bd:
            if best: bpy.data.meshes.remove(best)
            best, bd = me, d
        else: bpy.data.meshes.remove(me)
        if t > target_base: hi = r
        else: lo = r
    old = o.data; nm = old.name
    bpy.data.objects.remove(tmp, do_unlink=True)
    o.data = best; bpy.data.meshes.remove(old); best.name = nm
    for p in best.polygons: p.use_smooth = True
    print("[D] decimado", o.name, "eval", et, "->", eval_tris(o), flush=True)
def skin(o, srcs):
    ent = []
    for s in srcs:
        for v in s.data.vertices: ent.append((s, v))
    tree = KDTree(len(ent))
    for i, (s, v) in enumerate(ent): tree.insert(s.matrix_world @ v.co, i)
    tree.balance(); vg = {}
    for v in o.data.vertices:
        _, i, _ = tree.find(o.matrix_world @ v.co); s, sv = ent[i]
        for g in sv.groups:
            nm = s.vertex_groups[g.group].name
            if nm not in vg: vg[nm] = o.vertex_groups.new(name=nm)
            vg[nm].add([v.index], g.weight, 'REPLACE')
    for m in list(o.modifiers):
        if m.type == 'ARMATURE': o.modifiers.remove(m)
    m = o.modifiers.new('Armature', 'ARMATURE'); m.object = rig
    if len(o.modifiers) > 1: o.modifiers.move(len(o.modifiers) - 1, 0)
def csmooth(a_, passes=3):
    n = len(a_)
    for _ in range(passes): a_ = [(a_[k - 1] + 2 * a_[k] + a_[(k + 1) % n]) / 4 for k in range(n)]
    return a_
def bpos(name, tail=False):
    pb = rig.pose.bones[name]; return (rig.matrix_world @ (pb.tail if tail else pb.head)) / MM
def side_tree(objs, sg):
    bmx = bmesh.new(); dg = bpy.context.evaluated_depsgraph_get()
    for o in objs:
        oe = o.evaluated_get(dg); me = oe.to_mesh(); me.transform(oe.matrix_world); bmx.from_mesh(me); oe.to_mesh_clear()
    bmx.faces.ensure_lookup_table()
    bmesh.ops.delete(bmx, geom=[f for f in bmx.faces if f.calc_center_median().x * sg <= 0], context='FACES')
    bmesh.ops.triangulate(bmx, faces=bmx.faces)
    return BVHTree.FromBMesh(bmx)
def strip(bm, A, B, closed=True):
    n = len(A)
    for k in range(n if closed else n - 1):
        k2 = (k + 1) % n; bm.faces.new((A[k], A[k2], B[k2], B[k]))
def fan(bm, c, R, flip=False):
    n = len(R)
    for k in range(n):
        k2 = (k + 1) % n; bm.faces.new((c, R[k2], R[k]) if not flip else (c, R[k], R[k2]))
def remove_obj(n):
    bpy.data.objects.remove(ob(n), do_unlink=True)
def setmat(o, m):
    for s in o.material_slots: s.material = m

# =====================================================================================
# 1) SUELA: loft que sigue la huella de la bota, 2 mm, sin hueco
# =====================================================================================
def step_soles():
    old = ob('outfit_soles'); coll = old.users_collection[0]; N = 28; bm = bmesh.new(); Pall = ev_pts(boots)
    for sg in (1, -1):
        T = side_tree([boots], sg); Pb = [p for p in Pall if p.x * sg > 0]
        fp = [p for p in Pb if p.z < 3.5]
        cx = (min(p.x for p in fp) + max(p.x for p in fp)) / 2; cy = (min(p.y for p in fp) + max(p.y for p in fp)) / 2
        dirs = [Vector((math.cos(2 * math.pi * k / N), math.sin(2 * math.pi * k / N), 0)) for k in range(N)]
        R = []
        for d in dirs:
            best = 0.0
            for z in (0.5, 1.1, 1.8, 2.6, 3.4):
                dist, _ = ray(T, Vector((cx, cy, z)) + d * 30, -d, 60)
                if dist is not None: best = max(best, 30 - dist)
            R.append(best)
        R = [r + 0.25 for r in csmooth(R, 1)]
        def zu(x, y, fb):
            dist, _ = ray(T, Vector((x, y, -6)), Vector((0, 0, 1)), 20)
            return (-6 + dist) if dist is not None else fb
        zc = zu(cx, cy, 0.22); z1, z2 = [], []
        for k in range(N):
            d = dirs[k]; f1 = zu(cx + d.x * R[k] * 0.55, cy + d.y * R[k] * 0.55, zc); z1.append(f1 - 1.5)
            z2.append(zu(cx + d.x * R[k] * 0.88, cy + d.y * R[k] * 0.88, f1) - 1.5)
        z1 = csmooth(z1, 1); z2 = csmooth(z2, 2); zt = sum(z2) / N + 2.0
        def ring(f, zf): return [bm.verts.new(Vector((cx + dirs[k].x * R[k] * f(k), cy + dirs[k].y * R[k] * f(k), zf(k)))) for k in range(N)]
        Vc = bm.verts.new(Vector((cx, cy, zc - 1.5)))
        B1 = ring(lambda k: 0.55, lambda k: z1[k]); B2 = ring(lambda k: 0.88, lambda k: z2[k])
        E1 = ring(lambda k: 1.0, lambda k: z2[k] + 0.5); E2 = ring(lambda k: 1.0, lambda k: z2[k] + 1.55)
        E3 = ring(lambda k: 1.0 - 0.25 / max(R[k], 1), lambda k: z2[k] + 2.0)
        Vt = bm.verts.new(Vector((cx, cy, zt)))
        fan(bm, Vc, B1); strip(bm, B1, B2); strip(bm, B2, E1); strip(bm, E1, E2); strip(bm, E2, E3); fan(bm, Vt, E3, flip=True)
        print("[SOLE]", sg, "centro", round(cx, 2), round(cy, 2), "R", round(min(R), 2), round(max(R), 2), "zc", round(zc, 2), "zbot", round(min(z2 + z1), 2), "ztop", round(zt, 2), flush=True)
    o = new_obj('outfit_soles_new', bm, RUBBER, coll)
    skin(o, [boots]); remove_obj('outfit_soles'); o.name = 'outfit_soles'

# =====================================================================================
# 2) POLAINA: baja hasta solapar la boca de la bota (el pantalon queda dentro)
# =====================================================================================
def leg_c(s):
    th_, kn, ft = bpos('thigh_' + s), bpos('calf_' + s), bpos('foot_' + s)
    def f(z):
        a_, b_ = (kn, ft) if z < kn.z else (th_, kn)
        t = (z - a_.z) / (b_.z - a_.z) if abs(b_.z - a_.z) > 1e-6 else 0
        return a_.lerp(b_, t)
    return f
SG = {'l': 1, 'r': -1}
def step_cana():
    old = ob('v4_cana_botas'); coll = old.users_collection[0]; bm = bmesh.new()
    ZS = [7.3, 10.0, 13.0, 16.5, 20.0, 21.6]; OF = [0.55, 0.7, 0.75, 0.8, 0.85, 0.9]; TH = 0.8; n = 24; r0 = 12.0
    for s in ('l', 'r'):
        T = side_tree([tro, boots], SG[s]); cf = leg_c(s); outer = []; inner = []
        for z, of in zip(ZS, OF):
            c = Vector(cf(z)); c.z = z; axis, dirs = circ_dirs((0, 0, 1), n); rr = []; last = 4.0
            for dv in dirs:
                dist, _ = ray(T, c + dv * r0, -dv, r0 + 20); last = (r0 - dist) if dist is not None else last; rr.append(last)
            rr = csmooth(rr, 3)
            outer.append([bm.verts.new(c + dirs[k] * (rr[k] + of)) for k in range(n)]); inner.append([bm.verts.new(c + dirs[k] * (rr[k] + of - TH)) for k in range(n)])
        for i in range(len(ZS) - 1): strip(bm, outer[i], outer[i + 1])
        strip(bm, outer[0], inner[0]); strip(bm, inner[-1], outer[-1]); strip(bm, inner[0], inner[-1])
    o = new_obj('v4_cana_new', bm, RUBBER, coll); skin(o, [tro]); remove_obj('v4_cana_botas'); o.name = 'v4_cana_botas'

# =====================================================================================
# 3) YUGO: esclavina de cuero sobre la piel de hombros, espalda alta y pecho alto
# =====================================================================================
def step_yugo():
    T_cov, _ = bvh_of([coraza, mangas, ob('v4_hombrera'), tro])   # sin el rodete viejo: la bufanda nueva se pone encima
    me = body.data; nv = len(me.vertices); reg = set()
    for v in me.vertices:
        p = v.co / MM
        if not (66.0 <= p.z <= 84.6) or abs(p.x) > 13: continue
        if p.z > 83.2 and math.hypot(p.x - 0.3, p.y - 0.8) < 4.8: continue   # el cuello queda a la vista
        n = v.normal.normalized(); dist, _ = ray(T_cov, p + n * 0.05, n, 4.0)
        if dist is None or dist > 1.0 or p.z >= 71.0: reg.add(v.index)
    bmb = bmesh.new(); bmb.from_mesh(me); bmb.verts.ensure_lookup_table(); bmb.faces.ensure_lookup_table()
    lvl = {i: 0 for i in reg}; front = set(reg)
    for r_ in (1, 2, 3):
        nxt = set()
        for i in front:
            for e in bmb.verts[i].link_edges:
                j = e.other_vert(bmb.verts[i]).index
                pj = bmb.verts[j].co / MM
                if j not in lvl and abs(pj.x) <= 14 and not (pj.z > 83.2 and math.hypot(pj.x - 0.3, pj.y - 0.8) < 4.8): lvl[j] = r_; nxt.add(j)
        front = nxt
    print("[Y] region", len(reg), "con anillos", len(lvl), flush=True)
    bm = bmesh.new(); mp = {}
    taper = {0: 0.9, 1: 0.55, 2: 0.25, 3: 0.06}
    DS = {}
    for i, l in lvl.items():
        v = bmb.verts[i]; nn = v.normal.normalized(); p0 = v.co / MM
        dh, _h = ray(T_cov, p0 + nn * 0.05, nn, 4.0)
        dsp = taper[l]
        if dh is not None: dsp = max(dsp, min(dh - 0.1, 2.5))   # sube hasta pegarse bajo la prenda que lo cubre: no queda rendija
        DS[i] = dsp
    for _ in range(3):   # suaviza el desplazamiento: sin dientes en el borde
        nd = {}
        for i in DS:
            es = bmb.verts[i].link_edges; av = sum(DS.get(e.other_vert(bmb.verts[i]).index, DS[i]) for e in es) / max(len(es), 1)
            nd[i] = max(taper[lvl[i]], (DS[i] * 2 + av) / 3)
        DS = nd
    for i, l in lvl.items():
        v = bmb.verts[i]; mp[i] = bm.verts.new(v.co / MM + v.normal.normalized() * DS[i])
    for f in bmb.faces:
        ids = [v.index for v in f.verts]
        if all(i in mp for i in ids): bm.faces.new([mp[i] for i in ids])
    o = new_obj('v4_yugo', bm, LEATHER, C_COM); print("[Y] tris base", base_tris(o.data), flush=True)
    decimate(o, 600); skin(o, [body, coraza])

# =====================================================================================
# 4) BUFANDA: puño de lana enrollado, dos vueltas blandas con extremos redondeados
# =====================================================================================
CX, CY = 0.3, 0.8
def step_rodete():
    P = ev_pts(rodete); NB_ = 36; z_mid = (min(p.z for p in P) + max(p.z for p in P)) / 2
    def ang(p): return math.atan2(p.x - CX, -(p.y - CY))
    bins = [[[], []] for _ in range(NB_)]
    for p in P:
        k = int(((ang(p) % (2 * math.pi)) / (2 * math.pi)) * NB_) % NB_; bins[k][0 if p.z < z_mid else 1].append(p)
    have = [len(bins[k][0]) + len(bins[k][1]) >= 4 for k in range(NB_)]
    print("[R] sectores con tela", ''.join('#' if h else '.' for h in have), "zmid", round(z_mid, 2), flush=True)
    # sector vacio mas largo (circular)
    best = (0, 0); k = 0
    for s0 in range(NB_):
        L = 0
        while L < NB_ and not have[(s0 + L) % NB_]: L += 1
        if L > best[0]: best = (L, s0)
    gapL, gap0 = best
    full = gapL < 3
    print("[R] hueco", gapL, "desde", gap0, "completo" if full else "abierto", flush=True)
    def prof(h):
        r_, z_, th_ = [], [], []
        for k in range(NB_):
            Q = bins[k][h]
            if len(Q) >= 3:
                rr = [math.hypot(q.x - CX, q.y - CY) for q in Q]; r_.append(sum(rr) / len(rr)); z_.append(sum(q.z for q in Q) / len(Q)); th_.append(max(rr) - min(rr))
            else: r_.append(None); z_.append(None); th_.append(None)
        for arr in (r_, z_, th_):
            idx = [i for i, v in enumerate(arr) if v is not None]
            for i in range(NB_):
                if arr[i] is None:
                    arr[i] = arr[min(idx, key=lambda j: min((j - i) % NB_, (i - j) % NB_))]
        return csmooth(r_, 3), csmooth(z_, 3), csmooth(th_, 3)
    PR = [prof(0), prof(1)]
    def at(arr, t):
        f = (t % (2 * math.pi)) / (2 * math.pi) * NB_ - 0.5; k = int(math.floor(f)); u = f - k
        return arr[k % NB_] * (1 - u) + arr[(k + 1) % NB_] * u
    bm = bmesh.new(); seg = 6; MS = 40
    gap_c = ((gap0 + gapL / 2) / NB_) * 2 * math.pi
    for ci in (0, 1):
        rr_, zz_, tt_ = PR[ci]
        if full: ths = [2 * math.pi * k / MS for k in range(MS)]; closed = True
        else:
            span = 2 * math.pi - gapL * 2 * math.pi / NB_ - (0.12 + 0.30 * ci)  # una vuelta mas corta que la otra
            start = gap_c + gapL * math.pi / NB_ + 0.06 + 0.22 * ci
            ths = [start + span * k / (MS - 1) for k in range(MS)]; closed = False
        rings = []
        for i, t in enumerate(ths):
            u = i / (len(ths) - 1) if not closed else 0.5
            tp = (math.sin(math.pi * u) ** 0.35) if not closed else 1.0
            rp = max(1.3, min(1.8, at(tt_, t) * 0.5 + 0.55)) * (0.5 + 0.5 * tp) * (1 + 0.12 * math.sin(7 * t + 1.7 * ci))
            rc = at(rr_, t) + 0.15 * math.sin(3 * t + ci); zc = at(zz_, t) + 0.35 * math.sin(3 * t + 1.3 * ci) + 0.22 * math.sin(5 * t) + (-0.45 if ci == 0 else 0.45)
            dv = Vector((math.sin(t), -math.cos(t), 0)); c = Vector((CX, CY, zc)) + dv * rc
            rings.append([bm.verts.new(c + dv * math.cos(2 * math.pi * j / seg) * rp + Vector((0, 0, 1)) * math.sin(2 * math.pi * j / seg) * rp * 1.05) for j in range(seg)])
        for i in range(len(rings) - (0 if closed else 1)):
            A = rings[i]; B = rings[(i + 1) % len(rings)]; strip(bm, A, B)
        if not closed:
            for ri, flip, sgn in ((0, True, -1), (-1, False, 1)):
                Rg = rings[ri]; cc = sum((v.co for v in Rg), Vector()) / seg; t = ths[ri]
                tg = Vector((math.cos(t), math.sin(t), 0)) * sgn  # tangente en el extremo
                tip = bm.verts.new(cc + tg * 0.9); fan(bm, tip, Rg, flip=flip)
    # alto 6 mm exacto sobre el centro
    zs_ = [v.co.z for v in bm.verts]; h = max(zs_) - min(zs_); zm = (max(zs_) + min(zs_)) / 2
    for v in bm.verts: v.co.z = zm + (v.co.z - zm) * 6.0 / h
    o = new_obj('v4_rodete_new', bm, WOOL, rodete.users_collection[0]); skin(o, [rodete, body])
    remove_obj('v4_rodete'); o.name = 'v4_rodete'
    print("[R] tris", eval_tris(o), flush=True)

# =====================================================================================
# 5) PUNOS: banda estrecha, tela fruncida a los lados, tono de manga
# =====================================================================================
def step_cuffs():
    old = ob('v4_ataduras_mangas'); coll = old.users_collection[0]
    T_SLV, _ = bvh_of([mangas]); bm = bmesh.new()
    M_SL = mangas.material_slots[0].material
    BAND = mat('#4B4B43', 0.88, 0.0, None, 'c3_cinta_manga')
    PROF = [(-2.2, -0.05), (-1.5, 0.85), (-0.45, 0.45), (0.45, 0.45), (1.5, 0.85), (2.2, -0.05)]
    n = 16; r0 = 12.0
    for s in ('l', 'r'):
        for bn, t in (('upperarm_' + s, 0.9), ('lowerarm_' + s, 0.88)):
            h, tl = bpos(bn), bpos(bn, True); c = h + (tl - h) * t; axis, dirs = circ_dirs(tl - h, n); rr = []; last = 4.0
            for dv in dirs:
                dist, _ = ray(T_SLV, c + dv * r0, -dv, r0 + 20); last = (r0 - dist) if dist is not None else last; rr.append(last)
            rr = csmooth(rr, 2)
            rings = []
            for k in range(n):
                rip = 1.0 + 0.3 * math.sin(2 * math.pi * 5 * k / n + (0.9 if bn.startswith('lower') else 0.0))
                rings.append([bm.verts.new(c + dirs[k] * (rr[k] + (hh * (rip if abs(aa) > 0.8 else 1.0))) + axis * aa) for aa, hh in PROF])
            for k in range(n):
                A = rings[k]; B = rings[(k + 1) % n]
                for j in range(len(PROF) - 1):
                    f = bm.faces.new((A[j], A[j + 1], B[j + 1], B[j])); f.material_index = 1 if j == 2 else 0
    o = new_obj('v4_puños_new', bm, M_SL, coll); o.data.materials.append(BAND)
    for p in o.data.polygons: p.use_smooth = True
    skin(o, [mangas]); remove_obj('v4_ataduras_mangas'); o.name = 'v4_ataduras_mangas'

# =====================================================================================
# 6) RODILLERAS: separacion 2.0
# =====================================================================================
def wrap_plate(bm, tree, cfun, zc, hh, uw, off, thick, nu=10, nv=8, r0=12.0):
    outer, inner = [], []
    for i in range(nv + 1):
        z = zc - hh / 2 + hh * i / nv; c = Vector(cfun(z)); c.z = z
        dist, pt = ray(tree, c + Vector((0, -r0, 0)), Vector((0, 1, 0)), r0 + 20)
        rh = (r0 - dist) if dist is not None else 4.5; ro, ri = [], []
        for j in range(nu + 1):
            u = -uw / 2 + uw * j / nu; ph = u / max(rh, 2.0); dv = Vector((math.sin(ph), -math.cos(ph), 0))
            dd, pp = ray(tree, c + dv * r0, -dv, r0 + 20); rr = (r0 - dd) if dd is not None else rh
            uu, vv = 2 * u / uw, 2 * (z - zc) / hh
            tf = 0.18 + 0.82 * max(0.0, 1 - max(abs(uu), abs(vv)) ** 4) ** 0.5
            ro.append(bm.verts.new(c + dv * (rr + off + thick * tf))); ri.append(bm.verts.new(c + dv * (rr + off)))
        outer.append(ro); inner.append(ri)
    for i in range(nv):
        for j in range(nu): bm.faces.new((outer[i][j], outer[i][j + 1], outer[i + 1][j + 1], outer[i + 1][j]))
    for i in range(nv):
        bm.faces.new((outer[i][0], outer[i + 1][0], inner[i + 1][0], inner[i][0])); bm.faces.new((outer[i][nu], inner[i][nu], inner[i + 1][nu], outer[i + 1][nu]))
    for j in range(nu):
        bm.faces.new((outer[0][j], inner[0][j], inner[0][j + 1], outer[0][j + 1])); bm.faces.new((outer[nv][j], outer[nv][j + 1], inner[nv][j + 1], inner[nv][j]))
KNEE_THICK = float(a[3]) if len(a) > 3 else 1.55
def step_rodilleras():
    old = ob('v4_rodilleras'); coll = old.users_collection[0]; bm = bmesh.new()
    for s_ in ('l', 'r'):
        wrap_plate(bm, side_tree([tro], SG[s_]), leg_c(s_), 30.6, 13.0, 12.0, 0.2, KNEE_THICK)
    o = new_obj('v4_rodilleras_new', bm, RUBBER, coll); skin(o, [tro]); remove_obj('v4_rodilleras'); o.name = 'v4_rodilleras'

# =====================================================================================
# 7) HOMBRERA: cerrada por debajo, grosor 1.5 sobre la manga
# =====================================================================================
def step_hombrera():
    old = ob('v4_hombrera'); coll = old.users_collection[0]; oldr = ob('v4_hombrera_remaches')
    T_SH, _ = bvh_of([body, mangas]); T_M, _ = bvh_of([mangas])
    def sh_hit(x, y):
        dist, hit, nn = ray_n(T_SH, Vector((x, y, 115)), Vector((0, 0, -1)), 70)
        return (Vector(hit), Vector(nn)) if dist is not None else (None, None)
    yc = bpos('upperarm_r').y; xs_, arc, prev = [], [0.0], None; xx = -7.5
    while xx > -25:
        h_, _n = sh_hit(xx, yc)
        if h_ is None: break
        if prev is not None: arc.append(arc[-1] + (h_ - prev).length)
        xs_.append(xx); prev = h_; xx -= 0.25
    def x_at_arc(s):
        for i in range(1, len(arc)):
            if arc[i] >= s: return xs_[i - 1] + (xs_[i] - xs_[i - 1]) * (s - arc[i - 1]) / max(arc[i] - arc[i - 1], 1e-6)
        return xs_[-1]
    NU = NV = 6; OFF, TH = 0.05, 1.45
    def build(FU, FV):
        P_ = [[None] * (NV + 1) for _ in range(NU + 1)]; UV = [[None] * (NV + 1) for _ in range(NU + 1)]; DV = [[None] * (NV + 1) for _ in range(NU + 1)]
        for i in range(NU + 1):
            for j in range(NV + 1):
                u = 2 * i / NU - 1; v = 2 * j / NV - 1; m = max(abs(u), abs(v)); q = (abs(u) ** 4 + abs(v) ** 4) ** 0.25
                k = m / q if q > 1e-9 else 1.0; uu, vv = u * k, v * k
                x_ = x_at_arc(7.0 + FU * uu); tz = sh_hit(x_, yc)[0].z; psi = FV * vv / 4.6
                dv = Vector((0, math.sin(psi), math.cos(psi))); c_ = Vector((x_, yc, tz - 4.6))
                dist, hit, nn = ray_n(T_SH, c_ + dv * 16, -dv, 24)
                if dist is None: dist, hit, nn = ray_n(T_SH, c_ + dv * 16, -dv, 40)
                P_[i][j] = Vector(hit); UV[i][j] = (uu, vv); DV[i][j] = dv
        bm = bmesh.new(); out_ = [[None] * (NV + 1) for _ in range(NU + 1)]; inn_ = [[None] * (NV + 1) for _ in range(NU + 1)]; nrm = {}
        for i in range(NU + 1):
            for j in range(NV + 1):
                a_ = P_[min(i + 1, NU)][j] - P_[max(i - 1, 0)][j]; b_ = P_[i][min(j + 1, NV)] - P_[i][max(j - 1, 0)]
                nn = a_.cross(b_).normalized()
                if nn.dot(DV[i][j]) < 0: nn = -nn
                nrm[(i, j)] = nn
        for i in range(NU + 1):
            for j in range(NV + 1):
                uu, vv = UV[i][j]; tf = 0.34 + 0.66 * max(0.0, 1 - max(abs(uu), abs(vv)) ** 4) ** 0.5
                out_[i][j] = bm.verts.new(P_[i][j] + nrm[(i, j)] * (OFF + TH * tf))
        for i in range(NU + 1):
            for j in range(NV + 1): inn_[i][j] = bm.verts.new(P_[i][j] + nrm[(i, j)] * OFF)
        for i in range(NU):
            for j in range(NV): bm.faces.new((out_[i][j], out_[i + 1][j], out_[i + 1][j + 1], out_[i][j + 1]))
        for i in range(NU):
            for (a_, b_) in (((i, 0), (i + 1, 0)), ((i + 1, NV), (i, NV))):
                bm.faces.new((out_[a_[0]][a_[1]], out_[b_[0]][b_[1]], inn_[b_[0]][b_[1]], inn_[a_[0]][a_[1]]))
        for j in range(NV):
            for (a_, b_) in (((NU, j), (NU, j + 1)), ((0, j + 1), (0, j))):
                bm.faces.new((out_[a_[0]][a_[1]], out_[b_[0]][b_[1]], inn_[b_[0]][b_[1]], inn_[a_[0]][a_[1]]))
        # cierre inferior: abanico desde el centro de la cara interior
        per = [inn_[i][0] for i in range(NU)] + [inn_[NU][j] for j in range(NV)] + [inn_[i][NV] for i in range(NU, 0, -1)] + [inn_[0][j] for j in range(NV, 0, -1)]
        fan(bm, inn_[NU // 2][NV // 2], per, flip=True)
        li = sum((out_[i + 1][NV // 2].co - out_[i][NV // 2].co).length for i in range(NU))
        lj = sum((out_[NU // 2][j + 1].co - out_[NU // 2][j].co).length for j in range(NV))
        return bm, li, lj
    FU, FV = 5.5, 4.4; bestc = None
    for it in range(8):
        bm, li, lj = build(FU, FV); err = abs(li - 11) + abs(lj - 14)
        if bestc is None or err < bestc[0]: bestc = (err, FU, FV)
        bm.free()
        if abs(li - 11) < 0.15 and abs(lj - 14) < 0.2: break
        FU *= 11 / li; FV *= 14 / lj
    _, FU, FV = bestc; bm, li, lj = build(FU, FV); print("[H] hombrera", round(FU, 3), round(FV, 3), round(li, 2), round(lj, 2), flush=True)
    hom = new_obj('v4_hombrera_new', bm, LEATHER, coll); bpy.context.view_layer.update()
    T_H, _ = bvh_of([hom]); bm = bmesh.new()
    for (fu, fv) in ((-0.45, -0.55), (-0.45, 0.55), (0.45, -0.55), (0.45, 0.55)):
        x = x_at_arc(7.0 + FU * fu); y = yc + FV * fv
        dist, hit, nn = ray_n(T_H, Vector((x, y, 115)), Vector((0, 0, -1)), 70)
        if dist is not None:
            nn = Vector(nn).normalized()
            if nn.z < 0: nn = -nn
            revolve(bm, [(0.55, 0), (0.45, 0.4), (0, 0.55)], Vector(hit) - nn * 0.05, nn, seg=5)
    rem = new_obj('v4_remaches_new', bm, oldr.material_slots[0].material, coll)
    skin(hom, [mangas, coraza]); skin(rem, [mangas, coraza])
    remove_obj('v4_hombrera'); remove_obj('v4_hombrera_remaches'); hom.name = 'v4_hombrera'; rem.name = 'v4_hombrera_remaches'
    for o in (hom, rem):
        bm2 = bmesh.new(); bm2.from_mesh(o.data); bmesh.ops.remove_doubles(bm2, verts=bm2.verts, dist=0.0000005); bm2.normal_update(); bm2.to_mesh(o.data); bm2.free()

# =====================================================================================
# 8) LATON del torno: #6F5E3C, roce #9A8048, mas rugoso
# =====================================================================================
def step_laton():
    for n in ('equip_winch', 'equip_thread'):
        o = ob(n)
        for s in o.material_slots:
            m = s.material
            print("[L]", n, m.name, [(x.type, x.name) for x in m.node_tree.nodes][:8] if m and m.use_nodes else None, flush=True)
    m = bpy.data.materials.new('c3_laton_torno'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Metallic'].default_value = 0.75; b.inputs['Roughness'].default_value = 0.62
    geo = nt.nodes.new('ShaderNodeNewGeometry'); cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position = 0.5; cr.color_ramp.elements[1].position = 0.62
    cr.color_ramp.elements[0].color = hexc('#6F5E3C'); cr.color_ramp.elements[1].color = hexc('#9A8048')
    nt.links.new(geo.outputs['Pointiness'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], b.inputs['Base Color'])
    m.diffuse_color = hexc('#6F5E3C')
    for n in ('equip_winch', 'equip_thread'): setmat(ob(n), m) if n == 'equip_winch' else None

for st in STEPS:
    print("[STEP]", st, flush=True)
    {'soles': step_soles, 'cana': step_cana, 'yugo': step_yugo, 'rodete': step_rodete, 'puños': step_cuffs, 'rodilleras': step_rodilleras,
     'hombrera': step_hombrera, 'laton': step_laton}[st]()
    bpy.context.view_layer.update()

for _n in ("v4_mangas", "v4_cana_botas", "v4_puños"):
    if _n in bpy.data.objects:
        _m = bpy.data.objects[_n].data
        for _p in _m.polygons: _p.use_smooth = True
if "v4_rodilleras_tiras" in bpy.data.objects and "yugo" in STEPS: decimate(bpy.data.objects["v4_rodilleras_tiras"], 380)
bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
rig.data.pose_position = 'POSE'; bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("[D] guardado", OUT)
