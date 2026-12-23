# T-630.6c5 k10: remates de la ropa comun del humano excavador. Siempre parte del .blend de c4 (reentrante).
# blender -b --python k10_build.py -- <origen_c4.blend> <salida.blend>
#  mangas + punos/ataduras: una superficie parametrica unica por brazo (s, angulo); cada anillo lleva un solo juego de pesos.
import sys, math
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c1")
from rlib import *
from mathutils.kdtree import KDTree
from mathutils import noise
a = sys.argv[sys.argv.index('--') + 1:]; SRC, OUT = a[0], a[1]
bpy.ops.wm.open_mainfile(filepath=SRC)
ob = lambda n: bpy.data.objects[n]; MT = lambda n: bpy.data.materials[n]
rig = ob('TinyHuman_body.rig'); BONES = {b.name for b in rig.data.bones if b.use_deform}
def pose(p): rig.data.pose_position = p; bpy.context.view_layer.update()
pose('REST')
body, coraza, mangas, yugo = ob('TinyHuman_body'), ob('v4_coraza'), ob('v4_mangas'), ob('v4_yugo')
LEATHER, WOOL, CLOTH = MT('c2_cuero'), MT('c2_lana'), mangas.material_slots[0].material
sstep = lambda x: (lambda y: y * y * (3 - 2 * y))(max(0.0, min(1.0, x)))
mix = lambda A, B, f: A + (B - A) * f
def csm(L, p):
    n = len(L)
    for _ in range(p): L = [(L[k - 1] + 2 * L[k] + L[(k + 1) % n]) / 4 for k in range(n)]
    return L
def lsm(L, p):
    for _ in range(p): L = [L[0]] + [(L[k - 1] + 2 * L[k] + L[k + 1]) / 4 for k in range(1, len(L) - 1)] + [L[-1]]
    return L
# ---------- pesos ----------
class Src:
    def __init__(s, o):
        s.o = o; s.t = KDTree(len(o.data.vertices)); s.w = []
        for v in o.data.vertices:
            s.t.insert(o.matrix_world @ v.co / MM, v.index); g = {o.vertex_groups[q.group].name: q.weight for q in v.groups if o.vertex_groups[q.group].name in BONES and q.weight > 0}
            z = sum(g.values()) or 1; s.w.append({k: x / z for k, x in g.items()})
        s.t.balance()
    def __call__(s, p, n=6):
        acc = {}; tot = 0
        for _, i, d in s.t.find_n(p, n):
            w = 1 / (d + .3) ** 2; tot += w
            for k, x in s.w[i].items(): acc[k] = acc.get(k, 0) + x * w
        return {k: x / tot for k, x in acc.items()}
def wavg(L):
    acc = {}
    for w, f in L:
        for k, x in w.items(): acc[k] = acc.get(k, 0) + x * f
    z = sum(acc.values()) or 1; return {k: x / z for k, x in acc.items() if x / z > 1e-4}
def bind(o, W):
    for i, w in enumerate(W):
        for k, x in w.items(): (o.vertex_groups.get(k) or o.vertex_groups.new(name=k)).add([i], x, 'REPLACE')
    m = o.modifiers.new('Armature', 'ARMATURE'); m.object = rig
def replace(old, new):
    x = ob(old); bpy.data.objects.remove(x, do_unlink=True); new.name = old
def tris(o):
    oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); me.calc_loop_triangles(); t = len(me.loop_triangles); oe.to_mesh_clear(); return t
W_M, W_C, W_B, W_Y = Src(mangas), Src(coraza), Src(body), Src(yugo)
T_C, _ = bvh_of([coraza]); T_Y, _ = bvh_of([yugo]); T_B, _ = bvh_of([body])
def world(o):
    oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); P = [oe.matrix_world @ v.co / MM for v in me.vertices]; E = [tuple(e.vertices) for e in me.edges]; oe.to_mesh_clear(); return P, E
PM, EM = world(mangas)

# =============== 1 y 3) MANGAS, PUNOS Y ATADURAS ===============
NA = 18; COLL = mangas.users_collection[0]
bmS = bmesh.new(); wS = []; bmA = bmesh.new(); wA = []; ARM = {}
TU = [-.5, -.28, -.08, .1, .26, .42, .56, .66, .73, .80, .87, .95]; TF = [.05, .16, .28, .41, .54, .66, .75, .82, .89, .95]
TIE_U, CUFF_F = .765, .855
for s in 'lr':
    pb = rig.pose.bones; H, E, Wr = [rig.matrix_world @ x / MM for x in (pb['upperarm_' + s].head, pb['upperarm_' + s].tail, pb['lowerarm_' + s].tail)]; LU, LF = (E - H).length, (Wr - E).length; sx = 1 if s == 'l' else -1
    aU, aF = (E - H).normalized(), (Wr - E).normalized()
    def bone(q):   # q en mm desde el hombro -> punto y eje suavizado en el codo
        p = H + aU * q if q <= LU else E + aF * (q - LU); f = sstep((q - LU + 3.2) / 6.4); return p, aU.lerp(aF, f).normalized()
    def cut(PP, EE, c, ax, rm):
        out = []
        for i, j in EE:
            if PP[i].x * sx < 0: continue
            da, db = (PP[i] - c).dot(ax), (PP[j] - c).dot(ax)
            if da * db < 0:
                p = PP[i].lerp(PP[j], da / (da - db))
                if (p - c).length < rm: out.append(p)
        return out
    def frame(ax):
        u = (Vector((0, -1, 0)) - ax * (-ax.y)).normalized(); v = ax.cross(u).normalized(); return u, v
    qs = [t * LU for t in TU] + [LU + t * LF for t in TF]; n = len(qs); cen, rad, axs = [], [], []
    q0 = .42 * LU; q1 = LU + .80 * LF
    for q in qs:
        c, ax = bone(q); qq = max(q0, min(q1, q)); cc, axx = bone(qq); P = cut(PM, EM, cc, axx, 9.5); u, v = frame(axx)
        lo = [min((p - cc).dot(e) for p in P) for e in (u, v)]; hi = [max((p - cc).dot(e) for p in P) for e in (u, v)]; ou, ov = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
        cr = cc + u * ou + v * ov; r = [0.0] * NA   # radio exterior de la manga vieja por sectores
        for p in P:
            d = p - cr; k = round(math.atan2(d.dot(v), d.dot(u)) / (2 * math.pi) * NA) % NA; r[k] = max(r[k], d.length)
        for k in range(NA):
            if r[k] == 0: r[k] = max(r[k - 1], r[(k + 1) % NA]) or sum(r) / max(1, sum(1 for x in r if x))
        u, v = frame(ax); cen.append(c + u * ou + v * ov); rad.append(csm(r, 3)); axs.append(ax)
    cen = lsm(cen, 2)
    for k in range(NA):
        col = lsm([rad[i][k] for i in range(n)], 3)
        for i in range(n): rad[i][k] = col[i]
    qt = TIE_U * LU; qc = LU + CUFF_F * LF
    for i, q in enumerate(qs):   # tela: abolsada junto a las ataduras, arrugas de compresion en la cara interior del codo
        cin = .55 * math.exp(-((q - qt) / .9) ** 2) + .35 * math.exp(-((q - qc) / 1.6) ** 2); bag = .55 * math.exp(-((q - qt + 2.6) / 1.5) ** 2) + .4 * math.exp(-((q - qt - 2.2) / 1.3) ** 2) + .55 * math.exp(-((q - qc + 3.4) / 1.6) ** 2)
        for k in range(NA):
            th = 2 * math.pi * k / NA; ph = 0 if s == 'l' else 2.2
            fold = .20 * math.sin(3 * th + q * .55 + ph) + .13 * math.sin(5 * th - q * .8 + 1.3 * ph); fold *= sstep((q - 1.5) / 4)
            rad[i][k] += -cin + bag * (1 + .45 * math.sin(2 * th + ph + q * .3)) * sstep((q - 3) / 3) + fold + .15
    rows = []; Wring = []
    tie_w = wavg([(W_M(cen[i] + d * 4), 1) for i in range(n) if abs(qs[i] - qt) < 1.6 for d in (axs[i].orthogonal(), -axs[i].orthogonal())])
    cuf_w = wavg([(W_M(cen[i] + d * 3), 1) for i in range(n) if -2.2 < qs[i] - qc < .9 for d in (axs[i].orthogonal(), -axs[i].orthogonal())])
    print("[W]", s, "atadura", {k: round(x, 2) for k, x in tie_w.items()}, "puno", {k: round(x, 2) for k, x in cuf_w.items()})
    for i, q in enumerate(qs):
        u, v = frame(axs[i]); t = q / LU; pts = []
        for k in range(NA):
            d = u * math.cos(2 * math.pi * k / NA) + v * math.sin(2 * math.pi * k / NA); r = rad[i][k]
            if t < .3:   # la manga entra por debajo de la coraza y de la esclavina: tapa la sisa
                for T, gap in ((T_C, .3), (T_Y, .25)):
                    h, _ = ray(T, cen[i], d, 9)
                    if h is not None and h > 2.5: r = min(r, h - gap)
            pts.append(cen[i] + d * r)
        w = [wavg([(W_M(p), sstep((t + .05) / .4)), (W_C(p), 1 - sstep((t + .05) / .4))]) for p in pts]; av = wavg([(x, 1) for x in w]); g = sstep((t - .15) / .3)
        w = [wavg([(x, 1 - g), (av, g)]) for x in w]
        if abs(q - qt) < 1.5: w = [tie_w] * NA
        if q > qc - 2.6: w = [cuf_w] * NA
        rows.append([bmS.verts.new(p) for p in pts]); wS += w
    for i in range(n - 1):
        for k in range(NA): bmS.faces.new((rows[i][k], rows[i][(k + 1) % NA], rows[i + 1][(k + 1) % NA], rows[i + 1][k]))
    # aros propios con grosor
    def aro(q, span, prof, w, mi, seedp, tilt=.0, wob=.0):
        ii = [i for i in range(n) if abs(qs[i] - q) <= span]; c, ax = bone(q); j = max(range(n - 1), key=lambda i: qs[i] <= q and qs[i]); f = (q - qs[j]) / (qs[j + 1] - qs[j]); c = cen[j].lerp(cen[j + 1], f); u, v = frame(ax)
        B = csm([max(rad[i][k] for i in ii) for k in range(NA)], 2); B = [max(B[k], max(rad[i][k] for i in ii)) for k in range(NA)]; R = []
        for k in range(NA):
            th = 2 * math.pi * k / NA; d = u * math.cos(th) + v * math.sin(th); sh = tilt * math.cos(th + seedp); wb = wob * (math.sin(3 * th + seedp) * .6 + math.sin(2 * th + 2 * seedp) * .4)
            R.append([bmA.verts.new(c + ax * (aa * (1 + wb * .35) + sh) + d * ((B[k] + hh if hh > -1.5 else B[k] * (3 + hh)) + (wb if hh > .3 else 0))) for aa, hh in prof]); wA.extend([w] * len(prof))
        m = len(prof); closed = prof[0] != 'x'
        for k in range(NA):
            for l in range(m): fc = bmA.faces.new((R[k][l], R[k][(l + 1) % m], R[(k + 1) % NA][(l + 1) % m], R[(k + 1) % NA][l])); fc.material_index = mi
        return c, ax, B, u, v
    # puno vuelto: canto redondeado, 0,8 de grosor, y labio interior que cierra hacia la muneca (hh<-1,5 = fraccion del radio)
    PUNO = [(-1.9, -.1), (-1.95, .45), (-1.5, .85), (.3, .68), (1.5, .86), (2.0, .5), (1.9, .0), (.9, -2.3)]
    aro(qc, 1.7, PUNO, cuf_w, 0, 1.0 if s == 'l' else 2.7, .18, .16)
    CORREA = [(-.62, .0), (-.62, .42), (.62, .42), (.62, .0)]
    aro(qc - .25, 1.9, [(x, y + .72) for x, y in CORREA], cuf_w, 1, .4, .22, .05)
    T1 = aro(qt, .9, [(-.8, -.2), (-.8, .5), (.8, .5), (.8, -.2)], tie_w, 1, 2.0 if s == 'l' else .3, .25, .06)
    ARM[s] = dict(cen=cen, rad=rad, qs=qs)
    print("[S]", s, "radio medio por anillo", [round(sum(r) / NA, 2) for r in rad])
o = new_obj('v5_mangas', bmS, CLOTH, COLL, True, True); bind(o, wS); mesh_m = o
o2 = new_obj('v5_atad', bmA, CLOTH, ob('v4_ataduras_mangas').users_collection[0], True, True); o2.data.materials.append(LEATHER); bind(o2, wA)
bpy.context.view_layer.update()
allc = [(c, r) for s in 'lr' for c in ARM[s]['cen'] for r in (0,)]
for x in (o, o2):
    sg = sum(p.normal.dot((p.center / MM - min((c for c, _ in allc), key=lambda c: (c - p.center / MM).length)).normalized()) for p in x.data.polygons)
    if sg < 0: x.data.flip_normals()
    print("[O]", x.name, "orientacion", round(sg / len(x.data.polygons), 2))
def sharp(ob_, deg):   # aristas vivas en los cantos, para que la correa no parezca goma
    bm = bmesh.new(); bm.from_mesh(ob_.data)
    for e in bm.edges: e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(deg))
    bm.to_mesh(ob_.data); bm.free()
sharp(o2, 62)
replace('v4_mangas', o); replace('v4_ataduras_mangas', o2)

def step_gusset():
    bpy.context.view_layer.update(); bm = bmesh.new(); bm.from_mesh(coraza.data); bm.verts.ensure_lookup_table(); PS, _ = world(ob('v4_mangas')); half = len(PS) // 2; out = bmesh.new(); W = []; WS = Src(ob('v4_mangas'))
    E = {e for e in bm.edges if e.is_boundary}; LL = []
    while E:
        e = E.pop(); L = [e.verts[0], e.verts[1]]
        while True:
            x = next((x for x in L[-1].link_edges if x in E), None)
            if x is None: break
            E.discard(x); L.append(x.other_vert(L[-1]))
        LL.append(L[:-1] if L[0] == L[-1] else L)
    P = lambda v: coraza.matrix_world @ v.co / MM
    for a_, s in enumerate('lr'):
        sx = 1 if s == 'l' else -1; c1 = ARM[s]['cen'][2]; L = max((L for L in LL if min((P(v) - c1).length for v in L) < 6 and max(P(v).z for v in L) > 78), key=len); i0 = min(range(len(L)), key=lambda i: P(L[i]).z + (0 if P(L[i]).x * sx > 5 else 99)); arc = [L[i0]]
        for st in (1, -1):
            i = i0; add = []
            while len(add) < 26:
                i = (i + st) % len(L); p = P(L[i])
                if p.x * sx < 4.2: break
                add.append(L[i])
            arc = arc + add if st == 1 else add[::-1] + arc
        SP = [(PS[a_ * half + i * NA + k], ARM[s]['cen'][i]) for i in (2, 3, 4) for k in range(NA)]; rows = []
        B = []
        for v in arc:
            p = P(v); fy = max(-1, min(1, (p.y + .6) / 4)); b, c = min(SP, key=lambda x: (x[0] - p).length - 3.2 * (x[0] - x[1]).normalized().y * fy); B.append(   # se engancha a la cara VISTA de la manga (delante o detras), no a la interior: sin bolsillo negro
                b + (c - b).normalized() * .6)
        B = lsm(B, 2)
        for v, b in zip(arc, B):
            p = P(v); w0, w1 = W_C.w[v.index], WS(b, 1); row = [out.verts.new(p)]; W.append(w0)
            for f in (.35, .7):
                q = p.lerp(b, f); loc, nn, _, d = T_B.find_nearest(q * MM); loc = loc / MM; sd = (q - loc).dot(nn)
                if sd < .35: q = q + nn * min(1.4, .35 - sd)
                row.append(out.verts.new(q)); W.append(wavg([(w0, 1 - f), (w1, f)]))
            row.append(out.verts.new(b)); W.append(w1); rows.append(row)
        for r0, r1_ in zip(rows, rows[1:]):
            for j in range(3): out.faces.new((r0[j], r1_[j], r1_[j + 1], r0[j + 1]))
        print("[F] fuelle", s, "puntos", len(arc), "de", tuple(round(x, 1) for x in P(arc[0])), "a", tuple(round(x, 1) for x in P(arc[-1])), "hueco max", round(max((P(v) - b).length for v, b in zip(arc, B)), 2))
    bm.free(); x = new_obj('v5_fuelle_axila', out, MT('v4_goma'), COLL, True, True); bind(x, W); print("[F] tris", tris(x))
step_gusset()
def hide_skin():   # hombro del cuerpo que queda bajo la ropa: mismo truco que en c4 (caras tapadas con tela oscura, sin mover la malla)
    names_ = [m.material.name for m in body.material_slots]; t = names_.index('v4_tela_paraguas'); c = 0
    for f in body.data.polygons:
        p = body.matrix_world @ f.center / MM
        if abs(p.x - .3) > 4.4 and 68 < p.z < 83.6 and abs(p.x) < 16 and f.material_index != t: f.material_index = t; c += 1
    print("[F] caras de hombro bajo la ropa", c)
hide_skin()

# =============== 2) BUFANDA ===============
def step_scarf():
    # Lana enrollada: envolvente lisa (del cuello hasta pasar el borde de la esclavina) y 2,85 vueltas aplastadas encima; cada una monta sobre la siguiente.
    N0 = Vector((.3, -1.7, 0)); K = 48; TAU = 2 * math.pi; RR = [3 + .5 * q for q in range(28)]   # radios 3..16,5
    def neck(th):
        d = Vector((math.sin(th), -math.cos(th), 0)); L = [h for h in (ray(T_B, N0 + Vector((0, 0, z)), d, 8)[0] for z in (83.0, 83.8, 84.6)) if h]
        return min(L) if L else 3.4
    circ = lambda A, th: (lambda x: mix(A[int(x) % K], A[(int(x) + 1) % K], x - int(x)))((th / TAU * K) % K)
    NK = csm([min(5.2, neck(TAU * k / K)) for k in range(K)], 4)
    def top(T, x, y, z0=88.5):   # superficie que mira hacia arriba (descarta barbilla y caras de abajo)
        z = z0
        for _ in range(5):
            loc, n, _i, dist = T.ray_cast(Vector((x, y, z)) * MM, Vector((0, 0, -1)), 16 * MM)
            if loc is None: return None
            if n.z > .15: return loc.z / MM
            z = loc.z / MM - .02
        return None
    YEP = []
    for pz in ('POSE', 'REST'):
      pose(pz); T_Yp, _ = bvh_of([yugo]); YE = []   # borde de cuello de la esclavina: primer radio desde el que ya hay tela seguida
      for k in range(K):
        d = Vector((math.sin(TAU * k / K), -math.cos(TAU * k / K), 0)); g = [top(T_Yp, (N0 + d * (.25 * q)).x, (N0 + d * (.25 * q)).y) is not None for q in range(12, 66)]
        q = 53
        while q > 0 and not g[q]: q -= 1   # vuelo
        while q > 0 and g[q - 1]: q -= 1
        YE.append(3 + .25 * q)
      YEP.append(YE)
    YE = [max(E_[(k + j) % K] for j in (-1, 0, 1) for E_ in YEP) for k in range(K)]; RO = csm([max(YE[k] + 1.25, NK[k] + 5.2) for k in range(K)], 2); print("[N] borde esclavina", [round(x, 1) for x in YE[::4]], "radio exterior", [round(x, 1) for x in RO[::4]])
    H = []
    for k in range(K):
        th = TAU * k / K; row = []
        for r in RR:
            q = N0 + Vector((math.sin(th), -math.cos(th), 0)) * r; L = [z for z in (top(T_Y, q.x, q.y), top(T_B, q.x, q.y, 85.0) if r > NK[k] + 1.2 else None) if z is not None]; row.append(max(L) if L else None)
        ok = [i for i, z in enumerate(row) if z is not None]; row = [row[min(ok, key=lambda j: abs(j - i))] for i in range(len(RR))] if ok else [80.0] * len(RR); H.append(row)
    H = [[max(H[(k + a_) % K][max(0, min(len(RR) - 1, r + b_))] for a_, b_ in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))) for r in range(len(RR))] for k in range(K)]   # maximo local
    cols = [csm([H[k][r] for k in range(K)], 3) for r in range(len(RR))]
    def hz(th, r):
        x = max(0, min(len(RR) - 1.001, (r - RR[0]) / .5)); i = int(x); return mix(circ(cols[i], th), circ(cols[i + 1], th), x - i)
    fr = lambda th: (1 + math.cos(th)) / 2   # 1 delante, 0 detras
    ztop = lambda th: 87.9 - 3.0 * fr(th) ** 1.5
    def env(th, q):   # q 0 = cuello, 1 = borde exterior
        r0 = circ(NK, th) + .15; r1 = circ(RO, th); r = mix(r0, r1, q); ze = hz(th, r1) + .15; z = mix(max(ztop(th), ze + 1.2), ze, q ** 1.25); return r, max(z, hz(th, r) + .15)
    KM = 2.85; M = 76; m = 8; A0 = 3.5   # el cabo suelto queda en la espalda
    PROF = [(.0, -.5), (.24, -.02), (.48, .62), (.72, .95), (.92, .62), (1.0, .08), (.86, -.5), (.35, -.95)]
    so = lambda k: .2 + .8 * max(0, min(1, k / (KM - 1.0))); st = []   # la ultima vuelta entera va por el borde exterior; st = []
    for i in range(M):
        t = KM * TAU * i / (M - 1); k = t / TAU; th = A0 + t; e = min(1, k / .22 + .1, (KM - k) / .6 + .02); e = e * e * (3 - 2 * e)
        q1 = so(k) + .018 * math.sin(3 * th + 2.1 * k) + .012 * math.sin(5 * th + 1.3); q0 = max(0.0, so(k - 1) - .14) if k > 1 else 0.0; f_ = sstep((KM - k) / .4); q1 = mix(.72, q1, f_); q0 = min(q0, q1 - .08)   # el cabo se estrecha y se mete debajo
        tk = 1.0 + .18 * math.sin(2.6 * th + 1.4 * k) - .1 * math.sin(4.3 * t); sec = []
        for j, (u, h) in enumerate(PROF):
            u2 = u + (.07 * math.sin(1.7 * t + 1) if j in (2, 3) else 0); h2 = h + (.17 * math.sin(2.9 * t + 2.2 * j) if j in (2, 3, 4) else 0)
            r, z = env(th, mix(q0, q1, u2)); d = Vector((math.sin(th), -math.cos(th), 0)); sec.append(N0 + d * r + Vector((0, 0, z + (h2 * tk * e if h > 0 else h - .5 * (1 - e)) + .28 * (KM - k) / KM - .7 * (1 - f_))))
        st.append(sec)
    bm = bmesh.new(); R = [[bm.verts.new(p) for p in sec] for sec in st]
    for i in range(M - 1):
        for j in range(m): bm.faces.new((R[i][j], R[i][(j + 1) % m], R[i + 1][(j + 1) % m], R[i + 1][j]))
    bm.faces.new(R[0][::-1]); bm.faces.new(R[-1]); W = []
    for sec in st:
        for p in sec: rr = math.hypot(p.x - N0.x, p.y - N0.y); fy = .3 + .7 * sstep((rr - 3.5) / 3.5); W.append(wavg([(W_Y(p), fy), (W_B(p), 1 - fy)]))
    W = [wavg([(W[max(0, min(M - 1, i + di)) * m + j], 4 - abs(di)) for di in (-3, -2, -1, 0, 1, 2, 3)]) for i in range(M) for j in range(m)]
    x = new_obj('v5_rodete', bm, WOOL, ob('v4_rodete').users_collection[0], True, True); bind(x, W)
    for it in range(8):   # lo que asome por la cara vista se corrige subiendo la seccion ENTERA y repartiendo a los lados: sin esquirlas
        need = [0.0] * M; mx = []
        for pz in ('REST', 'POSE'):
            pose(pz); trees = [bvh_of([yugo])[0], bvh_of([body])[0]]; P, _ = world(x); worst = 0
            for i in range(M - 1):
                for j in (1, 2, 3, 4):
                    A, B, C_, D = P[i * m + j], P[i * m + j + 1], P[(i + 1) * m + j + 1], P[(i + 1) * m + j]
                    for f1 in (0, .5):
                        for f2 in (0, .5):
                            p = A.lerp(B, f1).lerp(D.lerp(C_, f1), f2)
                            for T, lim in zip(trees, (0, 7.0)):
                                if math.hypot(p.x - N0.x, p.y - N0.y) < lim: continue
                                z = top(T, p.x, p.y, p.z + 2.0 if lim == 0 else min(p.z + 2.0, 85.0))
                                if z is not None and z - p.z + .06 > 0 and KM * (i + 1) / (M - 1) <= KM - .3: q = z - p.z + .06; worst = max(worst, q); need[i] = max(need[i], q); need[i + 1] = max(need[i + 1], q)
            mx.append(round(worst, 2))
        print("[R] posado, vuelta", it, "asoma max (REST, POSE)", mx)
        if max(need) < .01: break
        need = [0 if KM * i / (M - 1) > KM - .3 else q for i, q in enumerate(need)]; N2 = need[:]   # el cabo va escondido: no se levanta
        for _ in range(3): N2 = [max(need[i], (N2[max(0, i - 1)] + 2 * N2[i] + N2[min(M - 1, i + 1)]) / 4) for i in range(M)]
        pose('REST')
        for n_, v in enumerate(x.data.vertices): i, j = divmod(n_, m); v.co.z += N2[i] * (1 if PROF[j][1] > 0 else .5) * MM
    pose('REST'); Ty, _ = bvh_of([yugo]); P, _ = world(x); off = [0.0] * M   # el canto de la ultima vuelta cae hasta tocar la esclavina: sin rendija de luz
    for i in range(M):
        if KM - 1.12 < KM * i / (M - 1) < KM - .3:
            z = top(Ty, P[i * m + 5].x, P[i * m + 5].y, P[i * m + 5].z + 1)
            if z is not None: off[i] = max(0, min(1.6, P[i * m + 5].z - z - .02))
    print("[R] caida del canto max", round(max(off), 2)); off = lsm([max(off[max(0, i - 1):i + 2]) for i in range(M)], 3)
    for i in range(M):
        for j, f in ((4, .3), (5, 1), (6, 1), (7, .8)): x.data.vertices[i * m + j].co.z -= off[i] * f * MM
    zs = [p.z for p in world(x)[0]]; print("[R] z", round(min(zs), 2), round(max(zs), 2), "alto", round(max(zs) - min(zs), 2)); replace('v4_rodete', x); print("[R] tris", tris(x))
step_scarf()

# =============== 4) HOMBRERA 14 x 11 x 1,5 ===============
def step_pad():
    bpy.context.view_layer.update(); T, _ = bvh_of([ob('v4_yugo'), ob('v4_mangas')])
    O = Vector((-9.5, -1.2, 76.5)); N = Vector((-.80, 0, .60)).normalized(); V = Vector((0, 1, 0)); U = N.cross(V).normalized()
    if U.z > 0: U = -U   # U baja por el brazo
    smp = []
    for i in range(-8, 9):
        for j in range(-6, 7):
            u, v = i * .85, j * .9; h, p = ray(T, O + U * u + V * v + N * 16, -N, 22)
            if h is not None: smp.append((u, v, 16 - h))
    import numpy as np
    f = lambda u, v: [1, u, v, u * u, u * v, v * v]
    A = np.array([f(u, v) for u, v, h in smp]); b = np.array([h for *_, h in smp]); k = np.linalg.lstsq(A, b, rcond=None)[0]; res = b - A @ k
    k[3] = min(k[3], -.012); k[5] = min(k[5], -.02); res = b - A @ k; k[0] += np.percentile(res, 97) + .15; print("[H] cuadrica", [round(x, 3) for x in k], "resto", round(res.min(), 2), round(res.max(), 2), "muestras", len(smp))
    S = lambda u, v: O + U * u + V * v + N * float(np.dot(k, f(u, v)))
    def arc(g, a_, b_, m=60): return sum((g(a_ + (b_ - a_) * (i + 1) / m) - g(a_ + (b_ - a_) * i / m)).length for i in range(m))
    def solve(g, L):   # semieje para que el arco mida L
        lo, hi = 1.0, 12.0
        for _ in range(40):
            m = (lo + hi) / 2
            if arc(g, -m, m) < L: lo = m
            else: hi = m
        return lo
    hu = solve(lambda x: S(x, 0), 14.0); hv = solve(lambda x: S(0, x), 11.0); NU, NV = 6, 6
    def nrm(u, v): e = .05; x = (S(u + e, v) - S(u - e, v)).cross(S(u, v + e) - S(u, v - e)).normalized(); return x if x.dot(N) > 0 else -x
    def uv(i, j, ins=0.0):   # esquinas redondeadas
        x, y = 2 * i / NU - 1, 2 * j / NV - 1; px, py = x * (hu - ins), y * (hv - ins)
        fx, fy = math.sqrt(1 - .30 * y * y), math.sqrt(1 - .30 * x * x); c = .42 * (abs(x * y)) ** 6
        return px * fx - math.copysign(c, x), py * fy - math.copysign(c, y)
    bm = bmesh.new(); W = []; sk = {}
    def rowW(i):
        if 0 not in sk: sk[0] = wavg([(wavg([(W_Y(S(*uv(i, j))), .35), (W_M(S(*uv(i, j))), .65)]), 1) for j in range(NV + 1) for i in range(NU + 1)]); print("[H] pesos", {k: round(x, 2) for k, x in sk[0].items()})
        return sk[0]
    TH = 1.5
    def lay(h, ins, only=None):
        G = {}
        for i in range(NU + 1):
            for j in range(NV + 1):
                if only and not only(i, j): continue
                u, v = uv(i, j, ins); G[i, j] = bm.verts.new(S(u, v) + nrm(u, v) * h); W.append(rowW(i))
        return G
    edge = lambda i, j: i in (0, NU) or j in (0, NV)
    top, s1, s0, bot = lay(TH, .38), lay(TH - .38, 0, edge), lay(.25, 0, edge), lay(0, .25, edge)
    for i in range(NU):
        for j in range(NV): bm.faces.new((top[i, j], top[i + 1, j], top[i + 1, j + 1], top[i, j + 1]))
    lp = [(i, 0) for i in range(NU)] + [(NU, j) for j in range(NV)] + [(i, NV) for i in range(NU, 0, -1)] + [(0, j) for j in range(NV, 0, -1)]
    for A_, B_ in ((top, s1), (s1, s0), (s0, bot)):
        for q in range(len(lp)): x, y = lp[q], lp[(q + 1) % len(lp)]; bm.faces.new((A_[x], A_[y], B_[y], B_[x]))
    bm.faces.new([bot[x] for x in lp])
    x = new_obj('v5_hombrera', bm, LEATHER, ob('v4_hombrera').users_collection[0], True, True); bind(x, W); sharp(x, 50)
    rm = bmesh.new(); WR = []   # remaches de cupula, asentados sobre la chapa
    for i, j in ((0, 0), (0, NV), (NU, 0), (NU, NV)):
        u, v = uv(i, j); u -= math.copysign(.9, u); v -= math.copysign(.9, v); n0 = nrm(u, v); nv0 = len(rm.verts)
        revolve(rm, [(.72, -.1), (.66, .2), (.38, .42), (0, .5)], S(u, v) + n0 * TH, n0, 7); WR += [rowW(i)] * (len(rm.verts) - nv0)
    r = new_obj('v5_rem', rm, MT('c2_laton'), ob('v4_hombrera_remaches').users_collection[0], True, True); bind(r, WR); replace('v4_hombrera', x); replace('v4_hombrera_remaches', r)
    print("[H] arco largo", round(arc(lambda t: S(t, 0), -hu, hu), 2), "ancho", round(arc(lambda t: S(0, t), -hv, hv), 2), "grosor", TH, "tris", tris(x), "+ remaches", tris(r))
step_pad()

# =============== 5) HILO DEL TORNO ===============
def islands(bm):
    seen = set(); out = []
    for v in bm.verts:
        if v in seen: continue
        st = [v]; seen.add(v); c = []
        while st:
            x = st.pop(); c.append(x)
            for e in x.link_edges:
                y = e.other_vert(x)
                if y not in seen: seen.add(y); st.append(y)
        out.append(c)
    return out
def step_thread():
    o = ob('equip_thread'); bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); N = len(bm.verts); Mw = o.matrix_world
    G = [sum(((Mw @ bm.verts[i + q].co) / MM for q in range(5)), Vector()) / 5 for i in range(0, N, 5)]; print("[T] eje del hilo, ultimos", [tuple(round(c, 1) for c in g) for g in G[-9:]])
    dead = [v for v in bm.verts if v.index >= N - 20]; bmesh.ops.delete(bm, geom=dead, context='VERTS')   # cabo al aire: 4 anillos fuera del tambor
    bed = [e for e in bm.edges if e.is_boundary]; f = bmesh.ops.holes_fill(bm, edges=bed); bm.to_mesh(o.data); bm.free(); print("[T] verts", N, "->", len(o.data.vertices), "bordes tapados", len(bed))
step_thread()

# =============== 6) MATERIALES ===============
def bsdf(m): return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
def flat(name, hx, rough=None, metal=None):
    m = MT(name); b = bsdf(m)
    for l in list(b.inputs['Base Color'].links): m.node_tree.links.remove(l)
    b.inputs['Base Color'].default_value = hexc(hx); m.diffuse_color = hexc(hx)
    if rough is not None: b.inputs['Roughness'].default_value = rough
    if metal is not None: b.inputs['Metallic'].default_value = metal
flat('c3_laton_torno', '#6F5E3C'); flat('c2_laton', '#6F5E3C', .6, .3); flat('c2_membrana', '#8F877A'); flat('v4_goma', '#232425')
w = ob('equip_winch'); bm = bmesh.new(); bm.from_mesh(w.data); roce = mat('#9A8048', .6, .3, name='v5_laton_roce'); w.data.materials.append(roce); idx = len(w.data.materials) - 1
for c in islands(bm):
    P = [w.matrix_world @ v.co / MM for v in c]; lo = [min(p[i] for p in P) for i in range(3)]; hi = [max(p[i] for p in P) for i in range(3)]; sz = [hi[i] - lo[i] for i in range(3)]
    print("[I] torno", len(c), [round(x, 1) for x in lo], [round(x, 1) for x in hi], w.material_slots[c[0].link_faces[0].material_index].material.name)
    if len(c) >= 40 and sz[0] < 2 and 4 < sz[1] < 7 and 4 < sz[2] < 7 and 'laton' in w.material_slots[c[0].link_faces[0].material_index].material.name:   # rueda dentada: el roce solo en el canto de los dientes
        ce = sum(P, Vector()) / len(P); rm_ = max(math.hypot(p.y - ce.y, p.z - ce.z) for p in P)
        for f in {f for v in c for f in v.link_faces}:
            q = w.matrix_world @ f.calc_center_median() / MM
            if math.hypot(q.y - ce.y, q.z - ce.z) > .8 * rm_: f.material_index = idx
bm.to_mesh(w.data); bm.free()

# =============== 7) PENETRACIONES: hebilla y diagonal ===============
def deficit(o, tgt, minc, pz, ax=Vector((.2, -.8, 0))):
    pose(pz); T, _ = bvh_of([ob(t) for t in tgt]); P, _ = world(o); D = []
    for p in P:
        d = Vector((p.x - ax.x, p.y - ax.y, 0)).normalized(); h, q = ray(T, p + d * 9, -d, 9 + 6); D.append(max(0.0, 9 + minc - h) if h is not None and h < 9 + minc else 0.0)
    return P, D
def lift(name, tgt, minc, radius, cap=4.5):
    o = ob(name)
    for it in range(4):
        P0, D0 = deficit(o, tgt, minc, 'REST'); P1, D1 = deficit(o, tgt, minc, 'POSE'); D = [min(cap, max(x, y)) for x, y in zip(D0, D1)]; print("[P]", name, "vuelta", it, "hundido REST", round(max(D0), 2), "POSE", round(max(D1), 2))
        if max(D) < .02: break
        pose('REST'); mv = []
        for i, p in enumerate(P0): mv.append(max((D[j] * (1 - sstep(((q - p).length - radius) / radius)) for j, q in enumerate(P0) if D[j] > 0 and (q - p).length < 2 * radius), default=0))
        inv = o.matrix_world.inverted().to_3x3()
        for v, p, m in zip(o.data.vertices, P0, mv):
            d = Vector((p.x - .2, p.y + .8, 0)).normalized(); v.co += inv @ (d * m * MM)
    pose('REST')
lift('v4_diagonal', ['v4_coraza'], .05, 2.2)
lift('v4_cinturon', ['v4_coraza', 'outfit_trousers'], .05, 2.0)
lift('v4_hebilla', ['v4_cinturon', 'v4_diagonal', 'v4_coraza'], .05, 14)
def fix_tube():   # tubo del geofono: eje alisado y separado de la ropa por anillos enteros (levantarlo por vertices lo arrugaba)
    o = ob('v4_geofono_tubo'); V = o.data.vertices; assert len(V) == 152
    cen_ = lambda P: [sum((P[i * 8 + q] for q in range(8)), Vector()) / 8 for i in range(19)]
    pose('REST'); P0 = [v.co.copy() for v in V]; C0 = cen_(P0); D = lsm(C0, 14); rad = sum((P0[72 + q] - C0[9]).length for q in range(8)) / 8 / MM
    for i in range(19):
        for q in range(8): V[i * 8 + q].co = D[i] + (P0[i * 8 + q] - C0[i])
    for it in range(8):
        off = [Vector() for _ in range(19)]; mx = []
        for pz in ('REST', 'POSE'):
            pose(pz); Tc_, _ = bvh_of([ob(n) for n in ('v4_rodete', 'v4_yugo', 'v4_coraza')]); C = cen_(world(o)[0]); w_ = 0
            for i in range(2, 18):
                d = Vector((C[i].x - .3, C[i].y + 1.7, 0)).normalized(); d = (d + Vector((0, 0, .35))).normalized(); h, _ = ray(Tc_, C[i] + d * 6, -d, 6 + rad + .12)
                if h is not None:
                    q = 6 + rad + .12 - h; w_ = max(w_, q)
                    if q > off[i].length: off[i] = d * q
            mx.append(round(w_, 2))
        print("[P] tubo vuelta", it, "hundido REST/POSE", mx)
        if max(mx) < .03: break
        O2 = off[:]
        for _ in range(9): O2 = [off[i] if off[i].length > (O2[max(0, i - 1)] + O2[i] * 2 + O2[min(18, i + 1)]).length / 4 else (O2[max(0, i - 1)] + O2[i] * 2 + O2[min(18, i + 1)]) / 4 for i in range(19)]
        O2[0] = O2[18] = Vector(); pose('REST')
        for i in range(19):
            for q in range(8): V[i * 8 + q].co += O2[i] * MM
def tube_weights():   # un peso por anillo y repartido a lo largo: los pesos por vertice quebraban el tubo al posar
    o = ob('v4_geofono_tubo'); nm = [g.name for g in o.vertex_groups]; G = [{nm[g.group]: g.weight for g in v.groups} for v in o.data.vertices]
    A = [wavg([(G[i * 8 + q], 1) for q in range(8)]) for i in range(19)]
    for _ in range(4): A = [A[i] if i in (0, 18) else wavg([(A[i - 1], 1), (A[i], 1), (A[i + 1], 1)]) for i in range(19)]
    for g in list(o.vertex_groups): o.vertex_groups.remove(g)
    for n in {k for w in A for k in w}: o.vertex_groups.new(name=n)
    for i in range(19):
        for k, w in A[i].items(): o.vertex_groups[k].add(list(range(i * 8, i * 8 + 8)), w, 'REPLACE')
tube_weights(); fix_tube()
def round_tube():   # malla nueva: circulo barrido por el eje corregido, con los pesos por anillo
    pose('REST'); o = ob('v4_geofono_tubo'); V = o.data.vertices; nm = [g.name for g in o.vertex_groups]
    C = [sum((V[i * 8 + q].co for q in range(8)), Vector()) / 8 / MM for i in range(19)]; A = [{nm[g.group]: g.weight for g in V[i * 8].groups} for i in range(19)]; mt = o.data.materials[0]; coll = o.users_collection[0]
    near = []
    for x in bpy.data.objects:
        if x.type == 'MESH' and x is not o and not x.hide_render and any(k in x.name.lower() for k in ('geofono', 'auric', 'ear', 'cup')):
            T, _ = bvh_of([x]); loc, nn, _i, d = T.find_nearest(C[0] * MM); near.append((d / MM, x.name, loc / MM, nn))
    near.sort(key=lambda n: n[0]); print("[P] junto al extremo del tubo", [(round(n[0], 2), n[1]) for n in near[:4]], tuple(round(c, 1) for c in C[0]))
    T, _ = bvh_of([ob('v4_geofono_oliva')]); loc, nn, _i, d = T.find_nearest(C[18] * MM); print("[P] punta a la oliva, mm", round(d / MM, 2), 'punta', tuple(round(c, 1) for c in C[18]), 'oliva', tuple(round(c / MM, 1) for c in loc))
    dv = loc / MM - nn * .3 - C[18]
    for i in range(13, 19): f = sstep((i - 12) / 6); C[i] = C[i] + dv * f
    Tb_, _ = bvh_of([body]); C = lsm(C, 3)
    for i in range(10, 18):   # que no roce la mejilla
        loc, nn, _i, d = Tb_.find_nearest(C[i] * MM); q = 1.0 - (C[i] - loc / MM).dot(nn)
        if q > 0 and d < 3 * MM: C[i] = C[i] + nn * q
    C = lsm(C, 2); bm = bmesh.new(); R = []; W = []; u = Vector((0, 0, 1))
    for i in range(19):
        t = (C[min(18, i + 1)] - C[max(0, i - 1)]).normalized(); u = u if i else (Vector((1, 0, 0)) if abs(t.x) < .8 else Vector((0, 1, 0))); u = (u - t * u.dot(t)).normalized(); w = t.cross(u)
        R.append([bm.verts.new(C[i] + (u * math.cos(math.pi * q / 4) + w * math.sin(math.pi * q / 4)) * (.62 + (.07 if i % 2 else 0))) for q in range(8)]); W += [A[i]] * 8
    for i in range(18):
        for q in range(8): bm.faces.new((R[i][q], R[i][(q + 1) % 8], R[i + 1][(q + 1) % 8], R[i + 1][q]))
    bm.faces.new(R[0][::-1]); bm.faces.new(R[-1]); x = new_obj('v5_tubo', bm, mt, coll, True, True); bind(x, W); replace('v4_geofono_tubo', x); print("[P] tubo nuevo, tris", tris(x))
round_tube()
def step_patch():   # sisa delantera derecha: tela entre manga y coraza. Se calcula en POSE mirando desde fuera y se devuelve a REST con los pesos
    pose('POSE'); src = [ob('v4_mangas'), coraza]; Tc_, _ = bvh_of(src + [ob('v5_fuelle_axila')]); Tb_, _ = bvh_of([body]); PV = []
    for o in src:
        P, _ = world(o); assert len(P) >= len(o.data.vertices); nm = [g.name for g in o.vertex_groups]; PV.append([(p, {nm[g.group]: g.weight for g in v.groups}) for p, v in zip(P, o.data.vertices)])
    d = Vector((-1, -.72, .3)).normalized(); rx = d.cross(Vector((0, 0, 1))).normalized() * -1; uy = rx.cross(d).normalized() * -1; uy = uy if uy.z > 0 else -uy; O = Vector((-6.3, -2.6, 80.2)); NX, NY = 8, 10; g = {}; hole = set()
    for i in range(NX):
        for j in range(NY):
            o_ = O + rx * (i - 3.5) * .95 + uy * (j - 5.2) * .95 + d * 8; h, _ = ray(Tc_, o_, -d, 13); hb, _ = ray(Tb_, o_, -d, 13); g[i, j] = [o_, h, hb]
            if h is None or (hb is not None and hb < h): hole.add((i, j))
    print("[A] celdas de hueco", len(hole), "de", NX * NY); D = {k: (v[1] + .3 if v[1] is not None and k not in hole else 8.0) for k, v in g.items()}
    for j in range(NY - 1, -1, -1): print("[A]  ", ' '.join('  ## ' if (i, j) in hole else f'{D[i, j]:5.1f}' for i in range(NX)))
    for _ in range(200):
        for k in hole:
            L = [D[n] for n in ((k[0] + 1, k[1]), (k[0] - 1, k[1]), (k[0], k[1] + 1), (k[0], k[1] - 1)) if n in D]; D[k] = sum(L) / len(L); hb = g[k][2]; D[k] = min(D[k], hb - .15) if hb is not None else D[k]
    dl = {(i + a_, j + b_) for i, j in hole for a_ in (-1, 0, 1) for b_ in (-1, 0, 1)}; bm = bmesh.new(); vs = {}; W = []; SK = {b.name: b.matrix @ b.bone.matrix_local.inverted() for b in rig.pose.bones}
    def vert(k):
        if k not in vs:
            p = g[k][0] - d * D[k]; (d0, w0), (d1, w1) = [min((((q - p).length, w) for q, w in L), key=lambda t: t[0]) for L in PV]; w = wavg([(w0, 1 / (d0 + .3)), (w1, 1 / (d1 + .3))]); w = {n: f for n, f in w.items() if n in SK}; t = sum(w.values()); m4 = sum((SK[n] * (f / t) for n, f in w.items()), Matrix(((0,) * 4,) * 4)); vs[k] = bm.verts.new(m4.inverted() @ (p * MM) / MM); W.append(w)
        return vs[k]
    for i in range(NX - 1):
        for j in range(NY - 1):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            if any(k in hole for k in q): bm.faces.new([vert(k) for k in q])
    bm.normal_update(); pose('REST'); x = new_obj('v5_sisa_der', bm, MT('v4_goma'), COLL, True, True); bind(x, W); print("[A] parche tris", tris(x))
step_patch()
def hand_vs_winch():
    pose('POSE'); Tw, _ = bvh_of([ob('equip_winch')]); PB, _ = world(body); PW, _ = world(ob('equip_winch')); lo = [min(p[i] for p in PW) for i in range(3)]; hi = [max(p[i] for p in PW) for i in range(3)]
    I = [p for p in PB if all(lo[i] - .3 < p[i] < hi[i] + .3 for i in range(3)) and p.y < 4]; print("[G] caja torno POSE", [round(x, 1) for x in lo], [round(x, 1) for x in hi], "vertices de mano dentro", len(I), [tuple(round(min(p[i] for p in I), 1) for i in range(3)), tuple(round(max(p[i] for p in I), 1) for i in range(3))] if I else '')
hand_vs_winch()
pose('POSE'); bpy.ops.wm.save_as_mainfile(filepath=OUT); print("[OK]", OUT)
