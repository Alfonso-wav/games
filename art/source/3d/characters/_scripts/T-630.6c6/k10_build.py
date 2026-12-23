# T-630.6c6 k10: cierre de la ropa comun del humano excavador. Siempre parte del .blend de c5 (reentrante).
# blender -b --python k10_build.py -- <origen_c5.blend> <salida.blend>
#  1 sisa cosida (anillo comun coraza-manga)  2 coraza metida bajo el cinturon  3 correa diagonal abierta hombro->cadera  4 cinturon limpio  5 parche y grapas apoyados  6 talon de la mano
import sys
_a = sys.argv[sys.argv.index('--') + 1:]
_src = open("./art/source/3d/characters/_scripts/T-630.6c5/k10_build.py", encoding='utf-8').read().split("W_M, W_C, W_B, W_Y = Src(mangas)")[0]
exec(_src)   # utilidades de c5: pose, csm, lsm, sstep, Src, wavg, bind, replace, tris; abre SRC en REST
def world(o):   # malla base posada (sin solidify): los indices casan con los de la malla
    md = [m for m in o.modifiers if m.type == 'SOLIDIFY']
    for m in md: m.show_viewport = False
    bpy.context.view_layer.update(); oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); P = [oe.matrix_world @ v.co / MM for v in me.vertices]; oe.to_mesh_clear()
    for m in md: m.show_viewport = True
    bpy.context.view_layer.update(); return P
def wget(o, i): return {o.vertex_groups[g.group].name: g.weight for g in o.data.vertices[i].groups if o.vertex_groups[g.group].name in BONES and g.weight > 0}
def wset(o, i, w):
    for g in o.vertex_groups: g.remove([i])
    for k, x in w.items(): (o.vertex_groups.get(k) or o.vertex_groups.new(name=k)).add([i], x, 'REPLACE')
def put(o, i, p): o.data.vertices[i].co = o.matrix_world.inverted() @ (p * MM)
CX = Vector((0, .3, 0)); rad = lambda th: Vector((math.sin(math.radians(th)), -math.cos(math.radians(th)), 0)); ang = lambda p: math.degrees(math.atan2(p.x, -(p.y - .3)))
at = lambda th, r, z: CX + rad(th) * r + Vector((0, 0, z))
f1 = lambda p: '(%.1f %.1f %.1f)' % tuple(p)
def orient(o, c):   # caras hacia fuera respecto a c(p)
    b = bmesh.new(); b.from_mesh(o.data); left = set(b.faces); R_ = []
    while left:
        st = [left.pop()]; I_ = list(st)
        while st:
            for e in st.pop().edges:
                for g in e.link_faces:
                    if g in left: left.discard(g); st.append(g); I_.append(g)
        s = sum(p.normal.dot((p.calc_center_median() / MM - c(p.calc_center_median() / MM)).normalized()) * p.calc_area() for p in I_) / sum(p.calc_area() for p in I_)
        if s < 0: bmesh.ops.reverse_faces(b, faces=I_)
        R_.append(round(s, 2))
    b.to_mesh(o.data); b.free(); print('[O]', o.name, 'hacia fuera por isla (negativo = volteada)', R_)
COLL = mangas.users_collection[0]; N0 = sum(tris(o) for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render)

# =============== 1) SISA COSIDA ===============
for n in ('v5_fuelle_axila', 'v5_sisa_der'): bpy.data.objects.remove(ob(n), do_unlink=True)
ARC = {'l': [348, 342, 343, 344, 345, 340, 337, 362, 410, 409, 357, 366, 359, 406, 408, 407, 400, 445, 441, 399, 402, 376, 375, 380],
       'r': [11, 5, 6, 3, 0, 26, 27, 86, 22, 31, 24, 84, 85, 81, 79, 90, 122, 121, 117, 51, 50, 55]}   # delante arriba -> axila -> detras arriba
CP = world(coraza); T_Y, _ = bvh_of([yugo]); T_B, _ = bvh_of([body])
def under_yoke(p, z, gap=1.4):   # sube un punto del borde y lo deja por dentro de la esclavina
    th = ang(p); h, _ = ray(T_Y, at(th, 2.0, z), rad(th), 14); r = math.hypot(p.x, p.y - .3); return at(th, min(r, 2.0 + h - gap) if h is not None else r, z)
NECK = [17, 21, 42, 35, 46, 371, 373, 356, 355, 379, 384, 388, 392, 396, 74, 71, 66, 62, 58, 54]
for i in NECK: put(coraza, i, under_yoke(CP[i], max(CP[i].z, 83.0)))
SEAM = {}
for s in 'lr':
    sx = 1 if s == 'l' else -1; A = [CP[i].copy() for i in ARC[s]]
    if s == 'r':   # el delantero derecho estaba comido hacia el pecho: mismo trazado que el izquierdo
        A[0], A[1], A[2], A[3] = Vector((-7.5, -5.0, 82.6)), Vector((-7.3, -5.9, 81.2)), Vector((-7.4, -6.6, 79.8)), Vector((-7.9, -6.9, 78.4))
    else: A[0], A[1], A[2], A[3], A[4] = Vector((7.5, -5.0, 82.6)), Vector((7.4, -5.5, 81.9)), Vector((7.3, -6.0, 81.0)), Vector((7.3, -6.6, 79.8)), Vector((7.5, -6.8, 78.8))
    A[-1] = under_yoke(A[-1], 82.4, 1.4 if s == 'r' else .45); A[0] = under_yoke(A[0], 82.6) if s == 'r' else A[0]; A = lsm(A, 3); w = [wget(coraza, i) for i in ARC[s]]
    for _ in range(4): w = [w[0]] + [wavg([(w[k - 1], 1), (w[k], 2), (w[k + 1], 1)]) for k in range(1, len(w) - 1)] + [w[-1]]
    for i, p, x in zip(ARC[s], A, w): put(coraza, i, p); wset(coraza, i, x)
    SEAM[s] = (A, w)
# la tela de alrededor se relaja para que no quede el pellizco
bm = bmesh.new(); bm.from_mesh(coraza.data); bm.verts.ensure_lookup_table(); near = {}
for v in bm.verts:
    if not v.is_boundary:
        p = coraza.matrix_world @ v.co / MM; d = min((p - q).length for A, _ in SEAM.values() for q in A)
        if d < 4.5 and p.z < 82: near[v] = 1 - sstep((d - 2) / 2.5)
for _ in range(6):
    nw = {v: v.co.lerp(sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges), .5 * f) for v, f in near.items()}
    for v, c in nw.items(): v.co = c
bm.to_mesh(coraza.data); bm.free()
SP = world(mangas); SW = [wget(mangas, i) for i in range(len(SP))]; bmS = bmesh.new(); wS = []; NA = 18; NR = 22; CENS = []
for a_, s in enumerate('lr'):
    ix = lambda i, k: a_ * 396 + i * 18 + k % 18; R4 = [SP[ix(4, k)] for k in range(18)]; c4 = sum(R4, Vector()) / 18; c0 = sum((SP[ix(0, k)] for k in range(18)), Vector()) / 18; ax = (c4 - c0).normalized()
    u = R4[0] - c4; u = (u - ax * u.dot(ax)).normalized(); v = ax.cross(u); v = v if (R4[4] - c4).dot(v) > 0 else -v
    ph = lambda p: math.atan2((p - c4).dot(v), (p - c4).dot(u)) % (2 * math.pi)
    A, w = SEAM[s]; top = [k for k in range(18) if SP[ix(0, k)].z > 82.6]; top = sorted(top, key=lambda k: -SP[ix(0, k)].y)   # cierre por encima del hombro, tapado por la esclavina: detras -> delante
    ring = [(p, x) for p, x in zip(A, w)] + [(SP[ix(0, k)], SW[ix(0, k)]) for k in top]
    # parametro monotono: angulo desenrollado alrededor del eje de la manga
    P = [ph(p) for p, _ in ring]; sg = sum(((P[(k + 1) % len(P)] - P[k] + math.pi) % (2 * math.pi) - math.pi) for k in range(len(P)))
    if sg < 0: ring = ring[::-1]; P = P[::-1]
    j0 = min(range(len(P)), key=lambda k: min(P[k], 2 * math.pi - P[k])); ring = ring[j0:] + ring[:j0]; P = P[j0:] + P[:j0]; U = [P[0] if P[0] < math.pi else P[0] - 2 * math.pi]
    for k in range(1, len(P)): U.append(U[-1] + (P[k] - P[k - 1] + math.pi) % (2 * math.pi) - math.pi)
    back = sum(1 for k in range(1, len(U)) if U[k] <= U[k - 1]); print('[1]', s, 'anillo comun', len(ring), 'retrocesos', back, 'vuelta', round(math.degrees(U[-1] - U[0])))
    for k in range(1, len(U)): U[k] = max(U[k], U[k - 1] + 1e-3)
    def samp(t):
        n = len(ring); X = U + [U[0] + 2 * math.pi]; t = U[0] + (t - U[0]) % (2 * math.pi); j = max(k for k in range(n) if X[k] <= t); f = (t - X[j]) / (X[j + 1] - X[j]); return ring[j][0].lerp(ring[(j + 1) % n][0], f), wavg([(ring[j][1], 1 - f), (ring[(j + 1) % n][1], f)])
    vs = [bmS.verts.new(p) for p, _ in ring]; wS += [x for _, x in ring]; TH = [ph(p) for p in R4]; TH[0] = 0.0 if TH[0] > 6 else TH[0]; mid = []
    for k in range(18):
        q, x = samp(TH[k]); d = (R4[k] - c4).normalized(); mid.append(bmS.verts.new(q.lerp(R4[k], .5) + d * .3)); wS.append(wavg([(x, .5), (SW[ix(4, k)], .5)]))
    i = j = 0; n = len(vs); X = U + [U[0] + 2 * math.pi]; Y = TH + [2 * math.pi]
    while i < n or j < 18:   # costura: triangula anillo comun con el primer anillo de la manga
        if j == 18 or (i < n and X[i + 1] - X[0] <= Y[j + 1] - Y[0]): bmS.faces.new((vs[i % n], vs[(i + 1) % n], mid[j % 18])); i += 1
        else: bmS.faces.new((vs[i % n], mid[(j + 1) % 18], mid[j % 18])); j += 1
    prev = mid; CENS += [(c0 + c4) / 2, c4]
    for r in range(4, NR):
        row = []
        for k in range(18): row.append(bmS.verts.new(SP[ix(r, k)])); wS.append(SW[ix(r, k)])
        for k in range(18): bmS.faces.new((prev[k], prev[(k + 1) % 18], row[(k + 1) % 18], row[k]))
        prev = row; CENS.append(sum((SP[ix(r, k)] for k in range(18)), Vector()) / 18)
CLOTH = mangas.material_slots[0].material; o = new_obj('v6_mangas', bmS, CLOTH, COLL, True, True); bind(o, wS); orient(o, lambda p: min(CENS, key=lambda c: (c - p).length)); replace('v4_mangas', o); mangas = ob('v4_mangas')

# =============== 2 y 4) CINTURON LIMPIO Y CORAZA METIDA DEBAJO ===============
belt = ob('v4_cinturon'); T_O, _ = bvh_of([belt]); W_O = Src(belt); NB = 28; TH = [360 / NB * i for i in range(NB)]; prof = {}
for z in (45.0, 52.0):   # el lado izquierdo se habia deformado al apartarlo de la diagonal vieja: manda el menor de los dos lados
    r = [ray(T_O, at(t, 1.0, z), rad(t), 15)[0] for t in TH]; r = [x + 1.0 if x is not None else 10.0 for x in r]; prof[z] = csm([min(r[i], r[-i % NB]) for i in range(NB)], 1)
LOW = set(); bm = bmesh.new(); bm.from_mesh(coraza.data); bm.verts.ensure_lookup_table()
for v in bm.verts:
    if v.is_boundary and 49.2 < (coraza.matrix_world @ v.co / MM).z < 60: LOW.add(v.index)
bm.free(); CP = world(coraza)
def rbelt(th, z):
    x = (th % 360) / 360 * NB; j = int(x) % NB; f = x - int(x); g = lambda P: P[j] * (1 - f) + P[(j + 1) % NB] * f; k = (z - 45) / 7; return g(prof[45.0]) * (1 - k) + g(prof[52.0]) * k
for i in LOW:
    p = CP[i]; th = ang(p); z = 48.9 + .25 * math.sin(3 * math.radians(th)); q = at(th, rbelt(th, z) - .2, z); put(coraza, i, q); wset(coraza, i, W_O(q, 8))
print('[2] vertices del canto bajo metidos bajo el cinturon', len(LOW))
PR = [(.0, 44.5), (.0, 52.5), (1.0, 52.5), (1.0, 44.5)]
bm = bmesh.new(); R = []; W = []
for i, t in enumerate(TH):
    R.append([bm.verts.new(at(t, rbelt(t, z) + h, z)) for h, z in PR]); W += [wavg([(W_O(at(t, rbelt(t, 48.5) + .5, z), 8), 1) for z in (45.5, 48.5, 51.5)])] * 4
for i in range(NB):
    for k in range(4): bm.faces.new((R[i][k], R[i][(k + 1) % 4], R[(i + 1) % NB][(k + 1) % 4], R[(i + 1) % NB][k]))
mt = belt.material_slots[0].material; bc = belt.users_collection[0]; o = new_obj('v6_cint', bm, mt, bc, True, True); bind(o, W); sharp_deg = 40
def sharp(ob_, deg):
    b = bmesh.new(); b.from_mesh(ob_.data)
    for e in b.edges: e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(deg))
    b.to_mesh(ob_.data); b.free()
orient(o, lambda p: Vector((0, .3, p.z)) if math.hypot(p.x, p.y - .3) > rbelt(ang(p), 48.5) + .4 else p * 2 - Vector((0, .3, p.z))); sharp(o, 40); replace('v4_cinturon', o); belt = ob('v4_cinturon')
for it in range(4):   # el cinturon abraza coraza y pantalon por secciones enteras, en las dos poses
    D = [0.0] * NB
    for pz in ('REST', 'POSE'):
        pose(pz); T, _ = bvh_of([coraza, ob('outfit_trousers')]); P = world(belt)
        for i in range(NB):
            for i2, g in ((i, 0), ((i + 1) % NB, .5)):
                for f in (.05, .3, .55, .8, 1.0):
                    a0 = P[i * 4].lerp(P[i * 4 + 1], f).lerp(P[i2 * 4].lerp(P[i2 * 4 + 1], f), g); b0 = P[i * 4 + 3].lerp(P[i * 4 + 2], f).lerp(P[i2 * 4 + 3].lerp(P[i2 * 4 + 2], f), g); d = (b0 - a0).normalized(); h, _ = ray(T, a0 + d * 5, -d, 8)
                    if h is not None and h < 5.08: D[i] = max(D[i], 5.08 - h); D[i2] = max(D[i2], 5.08 - h) if g else D[i2]
    pose('REST'); print('[4] cinturon vuelta', it, 'hundido max', round(max(D), 2), 'en', TH[D.index(max(D))])
    if max(D) < .03: break
    S = csm(D, 2); D = [max(x, y) for x, y in zip(D, S)]
    for i in range(NB):
        for k in range(4): p = belt.matrix_world @ belt.data.vertices[i * 4 + k].co / MM; put(belt, i * 4 + k, p + rad(TH[i]) * min(D[i], 1.5))

# isla suelta de la coraza bajo la esclavina
bm = bmesh.new(); bm.from_mesh(coraza.data); seen = set(); I = []
for v in bm.verts:
    if v in seen: continue
    st = [v]; c = []; seen.add(v)
    while st:
        x = st.pop(); c.append(x)
        for e in x.link_edges:
            y = e.other_vert(x)
            if y not in seen: seen.add(y); st.append(y)
    I.append(c)
I.sort(key=len); print('[1] islas de la coraza', [len(c) for c in I])
if len(I) > 1 and all((coraza.matrix_world @ v.co / MM).z > 82 for v in I[0]): bmesh.ops.delete(bm, geom=I[0], context='VERTS'); print('[1] isla oculta fuera')
bm.to_mesh(coraza.data); bm.free(); coraza.data.update()

# =============== 3) DIAGONAL: dos tramos abiertos, hombro derecho -> cadera izquierda ===============
W_C2, W_M2 = Src(coraza), Src(mangas); T_S, _ = bvh_of([coraza, mangas]); T_CC, _ = bvh_of([coraza]); old = ob('v4_diagonal'); LM = old.material_slots[0].material
def surf(th, z):
    z2 = z; h = None
    while h is None and z2 > 60 or h is None and z2 == z: h, _ = ray(T_S, at(th, 24, z2), -rad(th), 23); z2 -= .5
    return 24 - h if h is not None else 9.0
def yoke(th, z): h, _ = ray(T_Y, at(th, 2.0, z), rad(th), 14); return 2.0 + h if h is not None else 99
bm = bmesh.new(); W = []; NS = 15; V = []; STN = []
for side, (tb, tt) in enumerate(((50, -31), (130, 211))):
    prev = None; bow = -5 if side == 0 else 5; TT = [tb + (tt - tb) * i / (NS - 1) + bow * math.sin(math.pi * i / (NS - 1)) for i in range(NS)]; RC = lsm([surf(TT[i], min(50.3 + 33.9 * i / (NS - 1), 82)) for i in range(NS)], 6)
    for i in range(NS):
        f = i / (NS - 1); z = 50.3 + (84.2 - 50.3) * f; th = TT[i]; rc = RC[i]; da = math.radians(tt - tb) * rc; dz = 33.9; L = math.hypot(da, dz); ca, cz_ = dz / L, -da / L   # perpendicular en el desarrollo (arco, z)
        row = []; ww = []
        for e, h in ((-1, -.3), (-1, .95), (0, 1.1), (1, .95), (1, -.3)):
            t = th + math.degrees(e * 4.0 * ca / rc); zz = z + e * 4.0 * cz_ + .12 * math.sin(i * 1.7 + e); r = surf(t, zz); h2 = h if h < 0 else -.35 + (h + .35) * sstep((zz - 49.0) / 4.5)   # se afila al entrar bajo el cinturon
            r = min(r + h2, yoke(t, zz) - (.45 if h > 0 else 1.0)); p = at(t, r, zz); row.append(bm.verts.new(p)); STN.append((t, h > 0))
            q = at(t, surf(t, zz), min(zz, 83)); ww.append(W_C2(q) if zz < 78 or q.x > -6 else wavg([(W_C2(q), 1), (W_M2(q), .5)]))
        m = wavg([(x, 1) for x in ww]); W += [wavg([(x, .5), (m, .5)]) for x in ww]
        if prev:
            for k in range(4): bm.faces.new((prev[k], prev[k + 1], row[k + 1], row[k]))
        prev = row
for _ in range(2):   # pesos seguidos a lo largo de la correa
    W = [wavg([(W[n], 2)] + [(W[m], 1) for m in (n - 5, n + 5) if 0 <= m < len(W) and m // (NS * 5) == n // (NS * 5)]) for n in range(len(W))]
o = new_obj('v6_diag', bm, LM, old.users_collection[0], True, True); bind(o, W); orient(o, lambda p: Vector((0, .3, p.z))); sharp(o, 50); replace('v4_diagonal', o); diag = ob('v4_diagonal')
for it in range(6):   # holgura de la cara vista sobre la coraza en las dos poses, medida tambien a media tira
    D = [0.0] * len(diag.data.vertices); mx = {}
    for pz in ('REST', 'POSE'):
        pose(pz); T, _ = bvh_of([coraza, mangas]); P = world(diag); m_ = 0
        for b in range(2):
            for i in range(NS - 1):
                for k in (1, 2):
                    n0 = b * NS * 5 + i * 5 + k; ns = (n0, n0 + 1, n0 + 5, n0 + 6)
                    for fu in (0, .25, .5, .75, 1):
                        for fv in (0, .25, .5, .75, 1):
                            ws = ((1 - fu) * (1 - fv), fu * (1 - fv), (1 - fu) * fv, fu * fv); p = sum((P[n] * w for n, w in zip(ns, ws)), Vector())
                            if not 53 < p.z < 83.5: continue
                            d = Vector((p.x, p.y - .3, 0)).normalized(); h, _ = ray(T, p + d * 5, -d, 9)
                            if h is not None and 3.2 < h < 5.35:   # por debajo de 3,2 lo tocado es el brazo, no el torso
                                m_ = max(m_, 5.35 - h)
                                for n, w in zip(ns, ws):
                                    if w > .15: D[n] = max(D[n], 5.35 - h)
        mx[pz] = round(m_, 2)
    pose('REST'); print('[3] diagonal vuelta', it, 'falta de holgura (0,35)', mx)
    if max(mx.values()) < .03: break
    for n, x in enumerate(D):
        if x: put(diag, n, diag.matrix_world @ diag.data.vertices[n].co / MM + rad(STN[n][0]) * min(x, 1.2))

# =============== 5) PARCHE Y GRAPAS APOYADOS ===============
pose('REST'); pa, gr = ob('v4_parche'), ob('v4_grapas'); mp, mg = pa.material_slots[0].material, gr.material_slots[0].material; T_CC, _ = bvh_of([coraza]); th0 = -57; h, _ = ray(T_CC, at(th0, 24, 62), -rad(th0), 23); c0 = at(th0, 24 - h, 62); nn = rad(th0); uu = Vector((0, 0, 1)); ss = uu.cross(nn).normalized()
def on(a, b, h):   # punto (a horizontal, b vertical) proyectado sobre la coraza y levantado h por la normal suavizada
    q = c0 + ss * a + uu * b; d = Vector((q.x, q.y - .3, 0)).normalized(); hs = []
    for da, db in ((0, 0), (.6, 0), (-.6, 0), (0, .6), (0, -.6)):
        x, _ = ray(T_CC, q + ss * da + uu * db + d * 12, -d, 24)
        if x is not None: hs.append(12 - x)
    return q + d * (max(hs[0], sum(hs) / len(hs)) + h)
bm = bmesh.new(); W = []; NP = 16; rows = []
def add(b, p, L): L.append(W_C2(p)); return b.verts.new(p)
cv = add(bm, on(0, 0, .42), W)
for rr, h in ((3.2, .42), (5.7, .40), (6.0, -.25)): rows.append([add(bm, on(math.cos(2 * math.pi * k / NP) * rr * (1 + .03 * math.sin(4 * math.pi * k / NP + 1)), math.sin(2 * math.pi * k / NP) * rr * (1 + .025 * math.sin(6 * math.pi * k / NP)), h), W) for k in range(NP)])
for k in range(NP):
    k2 = (k + 1) % NP; bm.faces.new((cv, rows[0][k], rows[0][k2]))
    for a_, b_ in ((0, 1), (1, 2)): bm.faces.new((rows[a_][k], rows[b_][k], rows[b_][k2], rows[a_][k2]))
o = new_obj('v6_parche', bm, mp, pa.users_collection[0], True, True); bind(o, W); orient(o, lambda p: Vector((0, .3, p.z))); replace('v4_parche', o)
bm = bmesh.new(); W = []
for j, (b, tl, sh) in enumerate(((-2.8, .10, .15), (-.95, -.13, -.2), (.95, .07, .1), (2.75, -.06, -.1))):   # cuatro grapas puestas a mano: ni paralelas ni alineadas
    prev = None; row = None; L_ = 4.3
    for n_, a_ in enumerate((-L_, -L_ / 2, 0, L_ / 2, L_)):
        y = b + tl * a_ * .5; row = [add(bm, on(a_ + sh, y + e * .42, h), W) for e, h in ((-1, -.35), (-1, .82), (1, .82), (1, -.35))]; W[-4:] = [wavg([(x, 1) for x in W[-4:]])] * 4
        if prev:
            for k in range(3): bm.faces.new((prev[k], prev[k + 1], row[k + 1], row[k]))
        else: bm.faces.new(row)
        prev = row
    bm.faces.new(row[::-1])
o = new_obj('v6_grapas', bm, mg, gr.users_collection[0], False, True); bind(o, W); replace('v4_grapas', o)

# =============== 6) TALON DE LA MANO IZQUIERDA ===============
pose('POSE'); BP = world(body); pose('REST'); c = Vector((18.6, -13.4, 48.2))
# causa del pico: restos de peso de ring_*_l y pinky_*_l (dedos amputados) que solo se separan en POSE; pasan a hand_l
vg = body.vertex_groups; hg = vg['hand_l']; dead = {g.index: g for g in vg if g.name.endswith('_l') and g.name.startswith(('ring_', 'pinky_'))}; nt = 0; wt = 0
for v in body.data.vertices:
    gs = [(g.group, g.weight) for g in v.groups if g.group in dead]; s_ = sum(w for _, w in gs)
    if not gs: continue
    h_ = sum(g.weight for g in v.groups if g.group == hg.index)
    for gi, _ in gs: dead[gi].remove([v.index])
    if s_ > 0: hg.add([v.index], h_ + s_, 'REPLACE'); nt += 1; wt += s_
print('[6] peso de dedos amputados pasado a hand_l: vertices', nt, 'suma', round(wt, 1))
body.data.update()   # antes de leer el bmesh: si no, to_mesh deshace los pesos
bm = bmesh.new(); bm.from_mesh(body.data); bm.verts.ensure_lookup_table(); near = {v: 1 - sstep(((BP[v.index] - c).length - 2.0) / 1.9) for v in bm.verts if (BP[v.index] - c).length < 3.9 and not v.is_boundary}
a0 = max((e.calc_face_angle(0) for v in near for e in v.link_edges if len(e.link_faces) == 2), default=0)
for _ in range(40):
    nw = {v: v.co.lerp(sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges), .55 * f) for v, f in near.items()}
    for v, q in nw.items(): v.co = q
print('[6] vertices', len(near), 'angulo max antes', round(math.degrees(a0)), 'despues', round(math.degrees(max(e.calc_face_angle(0) for v in near for e in v.link_edges if len(e.link_faces) == 2)))); bm.to_mesh(body.data); bm.free(); body.data.update()


# =============== COMPROBACIONES ===============
pose('REST'); RESTC = world(coraza); ec = {}
for p in coraza.data.polygons:
    for k in p.edge_keys: ec[k] = ec.get(k, 0) + 1
EB = {k for k, n in ec.items() if n == 1}; LOW = {i for k in EB for i in k if RESTC[i].z < 51}
for pz in ('REST', 'POSE'):
    pose(pz); C, M_ = world(coraza), world(mangas); kd = KDTree(len(M_)); [kd.insert(p, i) for i, p in enumerate(M_)]; kd.balance()
    bs = {i for e in coraza.data.edges if e.key in EB for i in e.key}; SI = [i for i in bs if any((RESTC[i] - q).length < .01 for A, _ in SEAM.values() for q in A)]; print('[Q]', pz, 'costura: vertices', len(SI), 'de', sum(len(A) for A, _ in SEAM.values()), 'separacion max coraza-manga', round(max(kd.find(C[i])[2] for i in SI), 4), end=' ')
    T, _ = bvh_of([belt]); P = world(belt); G = []
    for i in LOW:
        p = C[i]; b = min(range(NB), key=lambda k: (P[k * 4].lerp(P[k * 4 + 1], .5) - p).length); G.append(P[b * 4 + 1].z - p.z)
    print('canto bajo de la coraza', len(LOW), 'vertices; por debajo del borde del cinturon: min', round(min(G), 2), 'mm')
bad = [(o.name, sum(1 for v in o.data.vertices if sum(g.weight for g in v.groups if o.vertex_groups[g.group].name in BONES) < .99)) for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render and any(m.type == 'ARMATURE' for m in o.modifiers)]
print('[Q] vertices con peso total < .01:', [(o.name, n) for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render and any(m.type == 'ARMATURE' for m in o.modifiers) for n in [sum(1 for v in o.data.vertices if sum(g.weight for g in v.groups) < .01)] if n])
print('[Q] vertices sin peso completo', [b for b in bad if b[1]]); vis = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render]; hair = ('hair', 'beard', 'brow')
print('[Q] triangulos sin pelo', sum(tris(o) for o in vis if not o.name.startswith(hair)), 'antes total', N0, 'por pieza', {o.name: tris(o) for o in vis if o.name in ('v4_coraza', 'v4_mangas', 'v4_diagonal', 'v4_cinturon', 'v4_parche', 'v4_grapas')})
pose('POSE'); bpy.ops.wm.save_as_mainfile(filepath=OUT); print('[OK]', OUT)
