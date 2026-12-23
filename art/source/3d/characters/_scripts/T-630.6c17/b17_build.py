# T-630.6c17 b17: acabado de malla del excavador. v4 -> v5 (v4 no se toca: save_as inmediato).
#   guantes de cuero por offset de la mano real, poda de caras ocultas, biseles, respaldo, tubo, cal, manta, cartela, hombreras, hebilla.
# blender -b --python b17_build.py -- <v4.blend> <v5.blend> <hid.json>      Reentrante: siempre parte de v4.
import sys, math, os, json, collections, traceback
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c10")
from c10lib import *
import bmesh
from mathutils.kdtree import KDTree
a = sys.argv[sys.argv.index('--') + 1:]; SRC, OUT, HIDJ = a[0], a[1], a[2]
E = lambda k, d: float(os.environ.get(k, d))
bpy.ops.wm.open_mainfile(filepath=SRC)
assert 'c17_guantes' not in bpy.data.objects, 'ya construido'
bpy.ops.wm.save_as_mainfile(filepath=OUT)
HJ = json.load(open(HIDJ))
rig = ob('TinyHuman_body.rig'); BONES = {b.name for b in rig.data.bones if b.use_deform}
rig.data.pose_position = 'POSE'; bpy.context.view_layer.update()
MB = {b.name: rig.matrix_world @ rig.pose.bones[b.name].matrix @ b.matrix_local.inverted() @ rig.matrix_world.inverted() for b in rig.data.bones if b.use_deform}
def normw(w):
    s = sum(w.values()); return {k: x / s for k, x in w.items()}
def wof(o, i=0): return {o.vertex_groups[g.group].name: g.weight for g in o.data.vertices[i].groups if o.vertex_groups[g.group].name in BONES}
def setw(o, W):
    for i in range(len(o.data.vertices)):
        w = W[i] if isinstance(W, list) else W
        for k, x in w.items():
            if x > 1e-4: (o.vertex_groups.get(k) or o.vertex_groups.new(name=k)).add([i], x, 'REPLACE')
def clearw(o):
    for g in list(o.vertex_groups): o.vertex_groups.remove(g)
def minv(w):
    M = Matrix(((0, 0, 0, 0),) * 4)
    for k, x in w.items(): M = M + MB[k] * x
    return M.inverted()
def to_rest(w, p_mm): return minv(normw(w)) @ (Vector(p_mm) * MM)       # punto posado (mm) -> local en reposo (m)
def moveverts(o, f):
    P = evm(o)[0]; n = len(o.data.vertices); assert len(P) == n, o.name
    W = [normw(wof(o, i)) for i in range(n)]; cache = {}
    for i, v in enumerate(o.data.vertices):
        key = tuple(sorted(W[i].items()))
        if key not in cache: cache[key] = minv(W[i])
        v.co = cache[key] @ ((P[i] + f(i, P[i])) * MM)
    o.data.update()
def stage(fn):
    try: fn(); print('[OK]', fn.__name__)
    except Exception: print('[FAIL]', fn.__name__); traceback.print_exc()
def ntris(o):
    oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); me.calc_loop_triangles(); t = len(me.loop_triangles); oe.to_mesh_clear(); return t
sm = lambda t: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, t)))
MT = lambda n: bpy.data.materials[n]

# ---------------------------------------------------------------- 1) cuerpo: poda de caras ocultas + guantes
GLOVE_NEW = []
def s_body():
    body = ob('TinyHuman_body'); me = body.data
    print('[G] body parent', body.parent.name if body.parent else None, 'shape keys', len(me.shape_keys.key_blocks) if me.shape_keys else 0, 'mw z', round(body.matrix_world.translation.z, 5))
    names = {g.index: g.name for g in body.vertex_groups}
    bm = bmesh.new(); bm.from_mesh(me); dl = bm.verts.layers.deform.verify(); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table(); bm.edges.ensure_lookup_table(); bm.normal_update()
    wd = lambda v: {names[k]: w for k, w in v[dl].items() if names[k] in BONES}
    hid = set(HJ.get('TinyHuman_body', [])); n0 = sum(len(f.verts) - 2 for f in bm.faces)
    visv = {v.index for f in bm.faces if f.index not in hid for v in f.verts}
    # --- guantes
    T0 = E('T0', 11.9); gb = bmesh.new(); GWt = []; delf = set(); nst = 0
    def addv(co, w): v = gb.verts.new(co); GWt.append(w); return v
    for side in ('l', 'r'):
        H = {n for n in names.values() if n.endswith('_' + side) and any(k in n for k in ('hand', 'thumb', 'index', 'middle', 'ring', 'pinky'))}; LA = 'lowerarm_' + side
        la = rig.data.bones[LA]; ax = (la.tail_local - la.head_local).normalized(); h0 = la.head_local * 1000
        sel = {}
        for v in bm.verts:
            w = wd(v); ws = sum(w.get(n, 0) for n in H) + w.get(LA, 0); t = (v.co * 1000 - h0).dot(ax)
            if ws > .5 and t >= T0: sel[v.index] = t
        fs = [f for f in bm.faces if all(v.index in sel for v in f.verts)]; fi = {f.index for f in fs}; delf |= fi
        outer = {}; inner = {}; CUFF = E('CUFF', 1.3); TH = E('GTH', .12); FL = E('GFL', .22)
        for vi, t in sel.items():
            v = bm.verts[vi]; d = TH + FL * sm((T0 + CUFF - t) / CUFF); outer[vi] = addv(v.co + v.normal * d * MM, wd(v))
        for f in fs:
            gf = gb.faces.new([outer[v.index] for v in f.verts]); gf.material_index = 0; gf.smooth = True
        bnd = []
        for e in bm.edges:
            ns = [f for f in e.link_faces if f.index in fi]
            if len(ns) == 1 and len(e.link_faces) == 2: bnd.append((e, ns[0]))
        print('[G] lado', side, 'verts', len(sel), 'caras', len(fs), 'aristas de puno', len(bnd), 'tris mano', sum(len(f.verts) - 2 for f in fs))
        for e, f in bnd:
            for l in f.loops:
                if l.edge is e: A, B = l.vert, l.link_loop_next.vert
            for v in (A, B):
                if v.index not in inner: inner[v.index] = addv(v.co, wd(v))
            q = gb.faces.new([outer[B.index], outer[A.index], inner[A.index], inner[B.index]]); q.material_index = 0; q.smooth = True
            pc = sum((outer[v.index].co for v in f.verts), Vector()) / len(f.verts); nr = f.normal.normalized(); tg = (outer[B.index].co - outer[A.index].co).normalized(); bt = nr.cross(tg).normalized()
            Lh, Wh, Hh = E('SL', .12) * MM, E('SW', .03) * MM, E('SH', .025) * MM; c = pc + nr * Hh; w = wd(A)
            qq = gb.faces.new([addv(c + tg * sx * Lh + bt * sy * Wh, w) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); qq.material_index = 1; qq.smooth = False; nst += 1
    gb.normal_update(); gme = bpy.data.meshes.new('c17_guantes'); gb.to_mesh(gme); gb.free()
    mc = MT('c2_cuero'); ms_ = mc.copy(); ms_.name = 'c17_puntada'
    for nd in ms_.node_tree.nodes:
        if nd.type == 'BSDF_PRINCIPLED':
            c = list(nd.inputs['Base Color'].default_value); nd.inputs['Base Color'].default_value = (min(1, c[0] * 1.35), min(1, c[1] * 1.3), min(1, c[2] * 1.2), 1)
    gme.materials.append(mc); gme.materials.append(ms_)
    g = bpy.data.objects.new('c17_guantes', gme); g.parent = body.parent; g.matrix_parent_inverse = body.matrix_parent_inverse.copy(); g.matrix_basis = body.matrix_basis.copy()
    for c in body.users_collection: c.objects.link(g)
    for i, w in enumerate(GWt):
        s = sum(w.values())
        for k, x in w.items(): (g.vertex_groups.get(k) or g.vertex_groups.new(name=k)).add([i], x / s, 'REPLACE')
    m = g.modifiers.new('Armature', 'ARMATURE'); m.object = rig
    print('[G] guantes verts', len(gme.vertices), 'caras', len(gme.polygons), 'puntadas', nst)
    # --- poda del cuerpo: manos (sustituidas por el guante) + caras ocultas profundas (sin tocar la cabeza)
    prune = [f for f in bm.faces if f.index in hid and not any(v.index in visv for v in f.verts) and all(v.co.z < .080 for v in f.verts) and f.index not in delf]
    kill = [bm.faces[i] for i in delf] + prune
    bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(me); me.update(); n1 = sum(len(f.verts) - 2 for f in bm.faces); bm.free()
    print('[G] cuerpo tris %d -> %d (manos %d caras, ocultas profundas %d caras)' % (n0, n1, len(delf), len(prune)))

def prune_obj(name):
    o = ob(name); hs = HJ.get(name)
    if not hs: print('[P] sin datos', name); return
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); t0 = sum(len(f.verts) - 2 for f in bm.faces)
    bmesh.ops.delete(bm, geom=[bm.faces[i] for i in hs], context='FACES'); bm.to_mesh(o.data); o.data.update(); t1 = sum(len(f.verts) - 2 for f in bm.faces); bm.free(); print('[P]', name, t0, '->', t1)
def s_prune():
    for n in os.environ.get('PRUNE','equip_thread').split(','):
        if n: prune_obj(n)

# ---------------------------------------------------------------- 2) biseles
def bevel_hard(name, width, ang=55, segs=1, extra=None):
    o = ob(name); me = o.data; W0 = wof(o, 0); bm = bmesh.new(); bm.from_mesh(me); bm.edges.ensure_lookup_table(); n0 = sum(len(f.verts) - 2 for f in bm.faces)
    es = [e for e in bm.edges if len(e.link_faces) == 2 and math.degrees(e.calc_face_angle(0)) > ang and e.calc_length() > width * MM * 2.2]
    bmesh.ops.bevel(bm, geom=es, offset=width * MM * 1000 / 1000, offset_type='OFFSET', profile=.5, affect='EDGES', clamp_overlap=True, loop_slide=True, segments=segs)
    bm.to_mesh(me); me.update(); n1 = sum(len(f.verts) - 2 for f in bm.faces); bm.free(); clearw(o); setw(o, W0); print('[B] %-12s aristas %d tris %d -> %d' % (name, len(es), n0, n1))
def s_pad_round():
    o = ob('c14_pad'); me = o.data; W0 = wof(o, 0); bm = bmesh.new(); bm.from_mesh(me); bm.edges.ensure_lookup_table()
    xs = [v.co.x / MM for v in bm.verts]; zs = [v.co.z / MM for v in bm.verts]; x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
    es = [e for e in bm.edges if all(abs(abs(v.co.x / MM) - x1) < .05 for v in e.verts) and all(abs(v.co.z / MM - z0) < .05 or abs(v.co.z / MM - z1) < .05 for v in e.verts) and abs(e.verts[0].co.y - e.verts[1].co.y) / MM > .3]
    print('[B] pad esquinas', len(es), 'x', round(x0, 2), round(x1, 2), 'z', round(z0, 2), round(z1, 2))
    if es: bmesh.ops.bevel(bm, geom=es, offset=E('PADR', 2.0) * MM, offset_type='OFFSET', profile=.5, affect='EDGES', clamp_overlap=True, loop_slide=True, segments=4)
    bm.to_mesh(me); me.update(); bm.free(); clearw(o); setw(o, W0)
def s_bevel():
    bevel_hard('c14_pad', E('BPAD', .6), segs=3); bevel_hard('c14_frame', E('BFR', .12)); bevel_hard('c14_clamp', E('BCL', .09)); bevel_hard('c14_straps', E('BST', .07)); bevel_hard('c14_straps', E('BST2', .045)); bevel_hard('c14_quiver', E('BQU', .09))
def s_pad_then_bevel(): s_bevel()

# ---------------------------------------------------------------- 3) tubo de gas: suavizar los quiebros de la linea central
def s_tubo():
    o = ob('c7_gasogeno_tubo'); me = o.data; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    caps = [v for v in bm.verts if len(v.link_edges) == 8]; assert len(caps) == 2
    dist = {caps[0].index: 0}; fr = [caps[0]]
    while fr:
        nx = []
        for v in fr:
            for e in v.link_edges:
                w = e.other_vert(v)
                if w.index not in dist: dist[w.index] = dist[v.index] + 1; nx.append(w)
        fr = nx
    nr = max(dist[v.index] for v in bm.verts if v not in caps); rings = collections.defaultdict(list)
    for v in bm.verts:
        if v not in caps: rings[dist[v.index]].append(v)
    print('[T] anillos', nr, collections.Counter(len(r) for r in rings.values()))
    ks = sorted(rings); C = {k: sum((v.co for v in rings[k]), Vector()) / len(rings[k]) for k in ks}; C0 = dict(C)
    def tang(CC, k): return (CC[min(ks[-1], k + 1)] - CC[max(ks[0], k - 1)]).normalized()
    T_old = {k: tang(C0, k) for k in ks}; PIN = int(E('TPIN', 3))
    for _ in range(int(E('TIT', 60))):
        N = dict(C)
        for k in ks[PIN:-PIN]: N[k] = C[k - 1] * .25 + C[k] * .5 + C[k + 1] * .25
        C = N
    mx = max((C[k] - C0[k]).length for k in ks) / MM; print('[T] desplazamiento maximo de la linea central (mm)', round(mx, 3))
    for k in ks:
        q = T_old[k].rotation_difference(tang(C, k)).to_matrix()
        for v in rings[k]: v.co = C[k] + q @ (v.co - C0[k])
    bm.to_mesh(me); me.update(); bm.free()

# ---------------------------------------------------------------- 4) cal y tapa del deposito: sin picos ni cruces
def s_cal():
    tk = ob('c7_gasogeno'); P = [v.co / MM for v in tk.data.vertices]; tcx = (min(p.x for p in P) + max(p.x for p in P)) / 2; tcy = (min(p.y for p in P) + max(p.y for p in P)) / 2
    TT = BVHTree.FromPolygons([v.co.copy() for v in tk.data.vertices], [tuple(p.vertices) for p in tk.data.polygons])
    o = ob('c7_gasogeno_cal'); me = o.data; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    cyl = {v.index: (math.hypot(v.co.x / MM - tcx, v.co.y / MM - tcy), math.atan2(v.co.y / MM - tcy, v.co.x / MM - tcx), v.co.z / MM) for v in bm.verts}
    def spread(): return max(c[2] for c in cyl.values()) - min(c[2] for c in cyl.values())
    R = {k: [c[0], c[2]] for k, c in cyl.items()}; F = E('CALF', .55)
    for _ in range(int(E('CALI', 5))):
        N = {}
        for v in bm.verts:
            nb = [e.other_vert(v).index for e in v.link_edges]; ar = sum(R[i][0] for i in nb) / len(nb); az = sum(R[i][1] for i in nb) / len(nb)
            N[v.index] = [R[v.index][0] + (ar - R[v.index][0]) * F, R[v.index][1] + (az - R[v.index][1]) * F]
        R = N
    moved = 0; push = 0
    for v in bm.verts:
        th = cyl[v.index][1]; r, z = R[v.index]; d = Vector((math.cos(th), math.sin(th), 0)); h = TT.ray_cast(Vector((tcx, tcy, z)) * MM, d, 20 * MM)
        if h[0] is not None:
            rt = h[3] / MM
            if r < rt + .07: r = rt + .07; push += 1
        v.co = Vector((tcx + math.cos(th) * r, tcy + math.sin(th) * r, z)) * MM; moved += 1
    bm.to_mesh(me); me.update(); bm.free(); print('[C] cal: verts', moved, 'empujados sobre el deposito', push)

# ---------------------------------------------------------------- 5) manta redonda e irregular
def s_manta():
    o = ob('c14_roll'); me = o.data; W0 = wof(o, 0); mats = [m for m in me.materials]; N = int(E('RN', 16)); cy, cz = 13.95, 47.45
    bm = bmesh.new()
    prof = [(-2.6, 2.2), (-2.3, 2.7), (-1.7, 2.86), (0.6, 2.88), (4.0, 2.83), (8.0, 2.89), (12.0, 2.84), (15.6, 2.86), (16.6, 2.86), (16.9, 2.7), (17.2, 2.2)]
    def rr(x, r, k): th = 2 * math.pi * k / N; return r * (1 + .02 * math.sin(3 * th + x * .8) + .011 * math.sin(5 * th - x * .5 + 1.0))
    def ring(x, r, dz=0.0): return [bm.verts.new((x, cy + math.cos(2 * math.pi * k / N) * rr(x, r, k), cz + math.sin(2 * math.pi * k / N) * rr(x, r, k))) for k in range(N)]
    R = [ring(x, r) for x, r in prof]
    def band(A, B, m):
        for k in range(N): f = bm.faces.new((A[k], A[(k + 1) % N], B[(k + 1) % N], B[k])); f.material_index = m
    for i in range(len(R) - 1): band(R[i], R[i + 1], 0)
    for (xe, sg, xs0) in ((-2.6, -1, -2.42), (17.2, 1, 17.02)):
        rg = R[0] if sg < 0 else R[-1]; r2 = ring(xs0, 1.45); c = bm.verts.new((xs0 + sg * .1, cy, cz))
        for k in range(N):
            f = bm.faces.new((rg[k], rg[(k + 1) % N], r2[(k + 1) % N], r2[k])); f.material_index = 0
            f = bm.faces.new((r2[k], r2[(k + 1) % N], c)); f.material_index = 0
    for x0, x1 in ((1.3, 2.7), (11.9, 13.3)):
        r_in, r_out = 2.84, 2.98; A = ring(x0, r_in); B = ring(x0, r_out); Cc = ring(x1, r_out); D = ring(x1, r_in)
        band(A, B, 1); band(B, Cc, 1); band(Cc, D, 1)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    # normales hacia fuera: comprobar con el signo del volumen en el cuerpo
    s = sum((f.calc_center_median() - Vector((8.3, cy, cz))).dot(f.normal) for f in bm.faces if f.material_index == 0)
    if s < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    for v in bm.verts: v.co = v.co * MM
    n1 = sum(len(f.verts) - 2 for f in bm.faces); bm.to_mesh(me); bm.free(); me.update()
    for p in me.polygons: p.use_smooth = True
    print('[M] manta tris', n1, 'lados', N); clearw(o); setw(o, W0)

# ---------------------------------------------------------------- 6) cartela de laton sujeta al bastidor (con dos remaches)
def s_cartela():
    q = ob('c14_quiver'); fr = ob('c14_frame'); bm = bmesh.new(); bm.from_mesh(q.data); bm.faces.ensure_lookup_table(); bm.verts.ensure_lookup_table()
    seen = set(); isl = []
    for f in bm.faces:
        if f.index in seen: continue
        st = [f]; seen.add(f.index); cur = []
        while st:
            g = st.pop(); cur.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen and h.material_index == f.material_index: seen.add(h.index); st.append(h)
        isl.append(cur)
    pl = isl[3]; S = {v.index for g in pl for v in g.verts}; bm.free()
    Pq = evm(q)[0]; FT = tree_of([fr])[0]; pts = [Pq[i] for i in S]; c = sum(pts, Vector()) / len(pts)
    best = min(((FT.find_nearest(p)[3], p, FT.find_nearest(p)[0]) for p in pts), key=lambda t: t[0]); d0, pp, qq = best; u = (qq - pp).normalized()
    print('[Q] cartela: distancia al bastidor', round(d0, 3), 'direccion', tuple(round(x, 2) for x in u)); sh = u * (d0 + .05)
    moveverts(q, lambda i, p: sh if i in S else Vector())
    Pq = evm(q)[0]; pts = [Pq[i] for i in S]; c = sum(pts, Vector()) / len(pts); out = -u; tmax = max((p - c).dot(out) for p in pts)
    zax = Vector((0, 0, 1)); ax1 = (zax - out * zax.dot(out)).normalized(); ax2 = out.cross(ax1).normalized()
    W0 = wof(q, 0); bm = bmesh.new(); bm.from_mesh(q.data)
    for sgn in (-1, 1):
        base = c + out * (tmax + .01) + ax1 * sgn * E('RIVD', 2.0); R_, H_ = E('RIVR', .5), E('RIVH', .32); lo = []; hi = []
        for k in range(6):
            th = 2 * math.pi * k / 6; o_ = ax1 * math.cos(th) * R_ + ax2 * math.sin(th) * R_
            lo.append(bm.verts.new(to_rest(W0, base + o_))); hi.append(bm.verts.new(to_rest(W0, base + o_ * .82 + out * H_)))
        fs = [bm.faces.new((lo[k], lo[(k + 1) % 6], hi[(k + 1) % 6], hi[k])) for k in range(6)] + [bm.faces.new(hi)]
        for f in fs: f.material_index = 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(q.data); bm.free(); q.data.update(); clearw(q); setw(q, W0)

# ---------------------------------------------------------------- 7) hombreras (correas) apoyadas en el hombro
def s_hombreras():
    o = ob('c14_straps'); SUP = [x for x in bpy.data.objects if ismesh(x) and x.name.startswith(('TinyHuman_body', 'v4_coraza', 'v4_hombrera', 'v4_yugo', 'v4_mangas', 'v4_rodete', 'v4_diagonal', 'v4_cinturon'))]
    T = tree_of(SUP)[0]; P = evm(o)[0]; n = len(P); G = []; NR = []
    for p in P:
        h = T.find_nearest(p); G.append((p - h[0]).dot(h[1])); NR.append(h[1])
    kd = KDTree(n)
    for i, p in enumerate(P): kd.insert(p, i)
    kd.balance(); GM, GAP = E('SGM', 1.7), E('SGAP', .05); disp = []; nm = 0
    for i, p in enumerate(P):
        gin = min(G[j] for _, j, _ in kd.find_range(p, E('SNB', 1.0)))
        wgt = 1.0 if gin <= GM * .6 else sm((GM - gin) / (GM * .4)) if gin < GM else 0.0
        d = -NR[i] * (gin - GAP) * wgt if gin > -2 else Vector(); disp.append(d); nm += wgt > 0
    print('[S] hombreras: huecos antes min/max', round(min(G), 2), round(max(G), 2), 'verts movidos', nm, 'desp max', round(max(d.length for d in disp), 3))
    moveverts(o, lambda i, p: disp[i])
    P2 = evm(o)[0]; G2 = [(p - T.find_nearest(p)[0]).dot(T.find_nearest(p)[1]) for p in P2]
    print('[S] huecos despues: <=0.3 mm', sum(1 for g in G2 if g <= .3), 'de', n, 'min', round(min(G2), 3))

# ---------------------------------------------------------------- 8) hebilla del cinturon: enderezar con la correa
def s_hebilla():
    h = ob('v4_hebilla'); P = evm(h)[0]; belt = tree_of([ob('v4_cinturon')])[0]; c = sum(P, Vector()) / len(P); ys = []
    for dz in (-1.5, 1.5):
        r = belt.ray_cast(Vector((c.x, -40, c.z + dz)), Vector((0, 1, 0)), 80); ys.append(r[0].y if r[0] is not None else None)
    print('[B] correa y en z+-1.5', ys)
    if None in ys: return
    sl_b = (ys[1] - ys[0]) / 3.0; fr = [p for p in P if p.y < min(q.y for q in P) + .25]
    zm = sum(p.z for p in fr) / len(fr); ym = sum(p.y for p in fr) / len(fr); b = sum((p.z - zm) * (p.y - ym) for p in fr) / max(1e-9, sum((p.z - zm) ** 2 for p in fr))
    ang = math.atan(sl_b) - math.atan(b); print('[B] pendiente correa', round(math.degrees(math.atan(sl_b)), 2), 'hebilla', round(math.degrees(math.atan(b)), 2), 'giro (deg)', round(math.degrees(ang), 2))
    R = Matrix.Rotation(-ang * E('HK', .4), 3, 'X')            # y' = y cos - z sin ; pendiente dy/dz aumenta con giro negativo
    moveverts(h, lambda i, p: R @ (p - c) + c - p)
    P2 = evm(h)[0]; fr2 = [p for p in P2 if p.y < min(q.y for q in P2) + .25]; zm = sum(p.z for p in fr2) / len(fr2); ym = sum(p.y for p in fr2) / len(fr2)
    b2 = sum((p.z - zm) * (p.y - ym) for p in fr2) / max(1e-9, sum((p.z - zm) ** 2 for p in fr2)); print('[B] pendiente hebilla despues', round(math.degrees(math.atan(b2)), 2))

for fn in (s_body, s_prune, s_pad_then_bevel, s_tubo, s_cal, s_manta, s_cartela, s_hombreras, s_hebilla): stage(fn)
bpy.context.view_layer.update()
tot = sum(ntris(o) for o in bpy.data.objects if ismesh(o) and o.name != 'hair_cards_full'); print('[N] tris evaluados sin hair_cards_full (aprox., sin ocultos por render)', tot)
bpy.ops.wm.save_as_mainfile(filepath=OUT); print('[S] guardado', OUT)
