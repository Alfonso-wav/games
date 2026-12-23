# T-630.6c14 b14: mochila cargada. Barrena girada (tambor y manivela hacia fuera), respaldo de cuero moldeado entre espalda y equipo,
# bastidor de acero, dos abrazaderas, manta enrollada bajo el deposito y hombreras hasta el bastidor.
# blender -b --python b14_pack.py -- <entrada c13.blend> <salida.blend>     Reentrante: aborta si ya existe c14_frame.
import sys, math, os
D13 = "./art/source/3d/characters/_scripts/T-630.6c13/"
src = open(D13 + "b13a_frame.py", encoding="utf-8").read(); head = src.split("# ---------- 0) quitar los soportes")[0].replace("'c13_frame' not in", "'c14_frame' not in")
exec(compile(head, "b13a_head", "exec"), globals())
from mathutils.bvhtree import BVHTree
E = lambda k, d: float(os.environ.get(k, d))
for n in ('c13_frame', 'c13_pad'):
    if n in bpy.data.objects: o = ob(n); me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
# ---------- barrena ----------
XC, YAX, ZC, PSI, TILT, ROLL = E('XC', -11), E('YAX', 15.0), E('ZC', 68.2), -40, 12, E('ROLL', 0)
R0 = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0))); ps = math.radians(PSI); lean = Vector((-math.cos(ps), math.sin(ps), 0))
RR = Matrix.Rotation(math.radians(TILT), 3, Vector((0, 0, 1)).cross(lean).normalized()) @ R0 @ Matrix.Rotation(math.radians(ROLL), 3, 'Y')
MS = RR.to_4x4(); MS.translation = Vector((XC, YAX, ZC)) * MM - RR @ Vector((0, -24 * MM, 0)); ob('barrena_socket').matrix_world = MS; bpy.context.view_layer.update()
W_ = lambda x, y, z: MS @ (Vector((x, y, z)) * MM) / MM          # local de la barrena (mm) -> mundo (mm)
ms = [o for o in bpy.data.objects if ismesh(o)]; HAIRN = ('hair', 'beard', 'brow')
DR = [o for o in ms if o.name.startswith('carburo_')]; TK = [o for o in ms if o.name.startswith('c7_gasogeno') and not o.name.endswith(('tubo', 'correas'))]; COR = ob('c7_gasogeno_correas'); TUB = ob('c7_gasogeno_tubo')
def shift(o, f):
    P = evm(o)[0]; W = [wof(o, i) for i in range(len(o.data.vertices))]; assert len(P) == len(W), o.name
    for w in W:
        q = sum(w.values())
        for k in w: w[k] /= q
    for i, v in enumerate(o.data.vertices): v.co = (P[i] + f(P[i])) * MM
    unskin(o, W)
sm = lambda t: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, t)))
DT = E('DT', 1.2)
for o in TK: shift(o, lambda p: Vector((0, DT, 0)))
shift(TUB, lambda p: Vector((0, DT * (1 - sm((p.z - 82) / 14)), 0))); bpy.context.view_layer.update()
CL = [o for o in ms if not o.name.startswith(('carburo_', 'c7_gasogeno', 'c7_casco', 'c7_lampara', 'c7_banda', 'c7_barb', 'stage') + HAIRN)]
CT = tree_of(CL + [COR])[0]; GT = tree_of(DR + TK)[0]
Y0 = Vector((0, 1, 0))
def backy(x, z):
    h = CT.ray_cast(Vector((x, 40, z)), -Y0, 80); return h[0].y if h[0] is not None else -40
def geary(x, z, y0):
    h = GT.ray_cast(Vector((x, y0, z)), Y0, 40); return h[0].y if h[0] is not None else 60
def quad(bm, vs):
    bm.faces.new(vs)
def box(bm, x, y, z, skip=()):
    v = {(i, j, k): bm.verts.new((x[i], y[j], z[k])) for i in (0, 1) for j in (0, 1) for k in (0, 1)}
    F = {'-x': ((0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)), '+x': ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)), '-y': ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)), '+y': ((0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)), '-z': ((0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)), '+z': ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1))}
    for k, f in F.items():
        if k not in skip: bm.faces.new([v[c] for c in f])
CAP = E('CAP', 9.3); PZ0, PZ1 = E('PZ0', 49.9), E('PZ1', 81.0); PX0, PX1 = E('PX0', -12.6), E('PX1', 12.6)
# ---------- 1) respaldo de cuero moldeado ----------
NX, NZ = int(E('NX', 9)), int(E('NZ', 8)); XS = [PX0 + (PX1 - PX0) * i / NX for i in range(NX + 1)]; ZS = [PZ0 + (PZ1 - PZ0) * j / NZ for j in range(NZ + 1)]
hx = (PX1 - PX0) / NX; hz = (PZ1 - PZ0) / NZ; ins = {}; out = {}
SUB = [k / 8 for k in range(-8, 9)]
for i, x in enumerate(XS):
    for j, z in enumerate(ZS):
        N = [(x + a_ * hx, z + b_ * hz) for a_ in SUB for b_ in SUB if PX0 - .01 <= x + a_ * hx <= PX1 + .01 and PZ0 - .01 <= z + b_ * hz <= PZ1 + .01]
        b = max(backy(*p) for p in N) + E('PB', .04); g = min(geary(p[0], p[1], max(backy(*p), -5) + .02) for p in N) - 0.15
        out[i, j] = min(CAP, g); ins[i, j] = b
thin = [(round(XS[i], 1), round(ZS[j], 1), round(out[i, j] - ins[i, j], 2)) for (i, j) in out if out[i, j] - ins[i, j] < 0.35]
print('[P] vertices con grosor < 0.35:', thin)
MAXT = E('MAXT', 6.5); bm = bmesh.new(); OV = {}; IV = {}
for k in out:
    i, j = k
    if out[k] < ins[k] + 0.15: out[k] = ins[k] + 0.15
    OV[k] = bm.verts.new((XS[i], out[k], ZS[j]))
def inn(k):
    if k not in IV: i, j = k; IV[k] = bm.verts.new((XS[i], max(ins[k], out[k] - MAXT), ZS[j]))
    return IV[k]
for i in range(NX):
    for j in range(NZ): quad(bm, (OV[i, j], OV[i, j + 1], OV[i + 1, j + 1], OV[i + 1, j]))
for i in range(NX):
    for j in (0, NZ): quad(bm, (OV[i, j], OV[i + 1, j], inn((i + 1, j)), inn((i, j))))
for j in range(NZ):
    for i in (0, NX): quad(bm, (OV[i, j], OV[i, j + 1], inn((i, j + 1)), inn((i, j))))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
if sum(f.normal.y for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
pad = addobj('c14_pad', bm, MT('c2_cuero'), GW)
# ---------- 2) bastidor ----------
UX = [E('UXR', -14.3), E('UXL', 1.7)]; FY = (CAP + E('FP', .02), CAP + 1.02); ZB, ZT = E('ZB', 48.2), E('ZT', 78.6)
YH, YL = E('YH', -23.1), E('YL', -2.85)
def zend(y, wy): return min((k * -.01 for k in range(200, 1400)), key=lambda z: abs(W_(0, y, z).y - wy))
ZH, ZLc = zend(YH, FY[1] - .12 + .07), zend(YL, FY[1] - .12 + .07); cl_hi = W_(0, YH, ZH); cl_lo = W_(0, YL, ZLc); ZM = cl_hi.z; ZB = cl_lo.z + E('ZBO', -.4); print('[F] abrazadera alta', tuple(round(v, 2) for v in cl_hi), 'baja', tuple(round(v, 2) for v in cl_lo))
bm = bmesh.new()
for ux in UX: box(bm, (ux - .55, ux + .55), (FY[0] - (E('FR', .45) if ux < PX0 - .7 else 0), FY[1]), (ZB - .7, ZT + E('UT', 1.5)))
yb = (FY[0] + .12, FY[1] - .12)
XTL = E('XTL', 12.0); box(bm, (UX[0] - .56, XTL), yb, (ZT - .6, ZT + .6)); box(bm, (UX[0] - .2, UX[1] + .2), yb, (ZM - .6, ZM + .6), ('-x', '+x')); box(bm, (UX[0] - 1.0, E('XBL', 16.5)), yb, (ZB - .5, ZB + .5))
# bandeja del deposito y fleje
TP = [p for o in TK if o.name in ('c7_gasogeno',) for p in evm(o)[0]]; TA = [p for o in TK if o.name.endswith('_tapa') for p in evm(o)[0]]
tcx, tcy = (min(p.x for p in TP) + max(p.x for p in TP)) / 2, (min(p.y for p in TP) + max(p.y for p in TP)) / 2; tz0 = min(p.z for p in TA)
RB = E('RB', 8.05); ZF = E('ZF', 66.5); n = 16; a0, a1 = math.radians(197), math.radians(-60); rr = []
box(bm, (UX[1] - .55, 16.5), (yb[0], tcy + 5.2), (tz0 - E('TRH', 3.0), tz0 - .015))
box(bm, (UX[1] - .45, UX[1] + .5), (FY[1] + .02, tcy - 1.6), (ZF - .6, ZF + .6), ('-y',))
TKT = tree_of(TK)[0]; ha = abs(a1 - a0) / n
def rad(t):
    m = 7.0
    for q in range(-6, 7):
        for dz in (-.8, -.4, 0, .4, .8):
            d = Vector((math.cos(t + q * ha / 6), math.sin(t + q * ha / 6), 0)); h = TKT.ray_cast(Vector((tcx, tcy, ZF + dz)) + d * 20, -d, 20)
            if h[0] is not None: m = max(m, 20 - h[3])
    return (m + .06) / math.cos(ha / 2)
for k in range(n + 1):
    RB = rad(a0 + (a1 - a0) * k / n)
    t = a0 + (a1 - a0) * k / n; c, s = math.cos(t), math.sin(t)
    rr.append([bm.verts.new((tcx + c * r, tcy + s * r, z)) for r, z in ((RB, ZF - .7), (RB + .45, ZF - .7), (RB + .45, ZF + .7), (RB, ZF + .7))])
for k in range(n):
    for q in (0, 1, 2): quad(bm, (rr[k][q], rr[k][q + 1], rr[k + 1][q + 1], rr[k + 1][q]))
quad(bm, rr[0]); quad(bm, rr[-1])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); fr = addobj('c14_frame', bm, MT('c2_acero'), GW)
# ---------- 3) abrazaderas ----------
bm = bmesh.new()
def band(yc, h, r, th, n):
    f = 1 / math.cos(math.pi / n); R = []
    for k in range(n):
        t = 2 * math.pi * (k + .5) / n; c, s = math.cos(t), math.sin(t); R.append([bm.verts.new(W_(c * q, yy, s * q)) for q, yy in ((r * f, yc - h), (r * f + th, yc - h), (r * f + th, yc + h), (r * f, yc + h))])
    for k in range(n):
        for q in (0, 1, 2, 3):
            if q == 3 and n > 10: continue
            quad(bm, (R[k][q], R[k][(q + 1) % 4], R[(k + 1) % n][(q + 1) % 4], R[(k + 1) % n][q]))
RH, RL = E('RH', 2.08), E('RL', 3.48)
band(YH, .45, RH, .75, 10); band(YL, .5, RL, .7, 12)
for yc, r, hw, hh, ze in ((YH, RH + .5, 1.3, .36, ZH), (YL, RL + .45, 1.1, .33, ZLc)):
    v0 = len(bm.verts); box(bm, (-hw, hw), (yc - hh, yc + hh), (ze, -r)); bm.verts.ensure_lookup_table()
    for v in bm.verts[v0:]: v.co = W_(*v.co)
nb = len(bm.faces)
for yc, r in ((YH, RH + .85), (YL, RL + .8)):           # tornillo de laton de cara a quien mira por detras
    c = W_(.0, yc, r); box(bm, (c.x - .55, c.x + .55), (c.y - .15, c.y + .55), (c.z - .4, c.z + .4), ('-y',))
bm.faces.ensure_lookup_table();
for f in bm.faces[nb:]: f.material_index = 1
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); cp = addobj('c14_clamp', bm, MT('c2_acero'), GW); cp.data.materials.append(MT('c2_laton'))
# ---------- 4) manta enrollada bajo el deposito ----------
RR_ = E('RRL', 2.9); mx0, mx1 = E('MX0', -2.6), E('MX1', 17.2); my = yb[1] + .1 + RR_ * 1.05; mz = tz0 - E('TRH', 3.0) - .1 - RR_ * 1.03 if not os.environ.get('MZ') else E('MZ', 48); bm = bmesh.new(); n = 10; LR = []
import random; random.seed(14)
for x, s in ((mx0, .93), (mx0 + 3.6, 1.0), (mx0 + 4.6, .9), (mx0 + 5.6, 1.0), (mx1 - 5.6, 1.0), (mx1 - 4.6, .9), (mx1 - 3.6, 1.0), (mx1, .95)):
    LR.append([bm.verts.new((x, my + math.cos(2 * math.pi * k / n) * RR_ * s * (1 + random.uniform(-.03, .03)), mz + math.sin(2 * math.pi * k / n) * RR_ * s * (1 + random.uniform(-.03, .03)))) for k in range(n)])
for r in range(len(LR) - 1):
    for k in range(n): quad(bm, (LR[r][k], LR[r][(k + 1) % n], LR[r + 1][(k + 1) % n], LR[r + 1][k]))
for r, x in ((0, mx0 + .5), (-1, mx1 - .5)):
    c = bm.verts.new((x, my + .2, mz)); L = LR[r]
    for k in range(n): bm.faces.new((c, L[k], L[(k + 1) % n]))
nb = len(bm.faces)
for x in (mx0 + 4.6, mx1 - 4.6):
    B = [[bm.verts.new((x + dx, my + math.cos(2 * math.pi * k / n) * RR_ * 1.035, mz + math.sin(2 * math.pi * k / n) * RR_ * 1.035)) for dx in (-.7, .7)] for k in range(n)]
    for k in range(n): bm.faces.new((B[k][0], B[k][1], B[(k + 1) % n][1], B[(k + 1) % n][0]))
bm.faces.ensure_lookup_table()
for f in bm.faces[nb:]: f.material_index = 1
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); ro = addobj('c14_roll', bm, MT('c2_lana'), GW); ro.data.materials.append(MT('c2_cuero'))
# ---------- 4b) portabrocas: tubo de cuero con tapas de laton sobre el travesano alto; llena el fondo entre bastidor y broca ----------
bm = bmesh.new(); n = 10; CR = E('CR', 2.7); cx0, cx1 = E('CX0', -6.4), E('CX1', 8.2); cy_, cz_ = yb[1] + E('SQ', 1.2) + CR, E('CZ', 78.75); LC = []
PROF = [(cx0, .8), (cx0 + .35, 1.05), (cx0 + 2.0, 1.05), (cx0 + 2.0, .96), (cx1 - 2.0, .96), (cx1 - 2.0, 1.05), (cx1 - .35, 1.05), (cx1, .8)]
for x, k_ in PROF: LC.append([bm.verts.new((x, cy_ + math.cos(2 * math.pi * k / n) * CR * k_, cz_ + math.sin(2 * math.pi * k / n) * CR * k_)) for k in range(n)])
for r in range(len(LC) - 1):
    for k in range(n): bm.faces.new((LC[r][k], LC[r][(k + 1) % n], LC[r + 1][(k + 1) % n], LC[r + 1][k])).material_index = 0 if r == 3 else 1
for r in (0, -1): bm.faces.new(LC[r]).material_index = 1
for x, zl, sk, ky in ((cx0 + 3.2, E('GZ', 73.0), (), .5), (cx1 - 3.2, ZT - .5, ('+y',), .6)):   # la primera es una cartela que cierra el perfil
    nb = len(bm.faces); box(bm, (x - .6, x + .6), (yb[1] + .02, cy_ - CR * ky), (zl, ZT + E('GT', .75)), sk); bm.faces.ensure_lookup_table()
    for f in bm.faces[nb:]: f.material_index = 1
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); qv = addobj('c14_quiver', bm, MT('c2_cuero'), GW); qv.data.materials.append(MT('c2_laton'))
# ---------- 5) hombreras: del travesano alto, por encima del hombro, a la coraza ----------
CTS = tree_of([o for o in CL])[0]; bm = bmesh.new(); HW, TH = 1.15, .45; WS = []
for x0, x1 in ((E('SXR', -6.6), E('SXRF', -6.2)), (E('SXL', 7.2), E('SXLF', 6.4))):
    cy, cz = 0.0, 72.0; pts = []; NA = int(E('NA', 12)); A0, A1 = math.radians(E('A0', 52)), math.radians(E('A1', 152))
    for k in range(NA + 1):
        t = A0 + (A1 - A0) * k / NA; dr = Vector((0, math.cos(t), math.sin(t))); x = x0 + (x1 - x0) * k / NA; best = 0
        for dx in (-HW, -HW / 2, 0, HW / 2, HW):
            for dt in (-.09, -.045, 0, .045, .09):
                d = Vector((0, math.cos(t + dt), math.sin(t + dt))); o_ = Vector((x + dx, cy, cz)) + d * 40; h = CTS.ray_cast(o_, -d, 40)
                if h[0] is not None: best = max(best, 40 - h[3])
        pts.append((x, dr, best))
    for _ in range(2): pts = [(x, d, max(r, (pts[max(i - 1, 0)][2] + pts[min(i + 1, NA)][2]) / 2)) for i, (x, d, r) in enumerate(pts)]
    path = [(Vector((x, cy, cz)) + d * (r + E('SO', .25)), d) for x, d, r in pts]
    path = [(Vector((x0, FY[1] - .06, ZT - 1.0)), Y0), (Vector((x0, FY[1] - .06, ZT + .7)), Y0), (Vector((x0, FY[1] - .2, ZT + 1.5)), Vector((0, .7, .7)))] + path
    R = [[bm.verts.new(p + Vector((sx * HW, 0, 0)) + d * h) for sx, h in ((-1, 0), (-1, TH), (1, TH), (1, 0))] for p, d in path]
    for a_ in range(len(R) - 1):
        for q in (0, 1, 2) + ((3,) if a_ < 4 else ()): quad(bm, (R[a_][q], R[a_][(q + 1) % 4], R[a_ + 1][(q + 1) % 4], R[a_ + 1][q]))
    quad(bm, R[0]); quad(bm, R[-1]); e = path[-2]
    print('[S] correa x0 %.1f final' % x0, tuple(round(v, 1) for v in path[-1][0]), 'cima z %.1f' % max(p.z for p, _ in path))
    nb = len(bm.faces); pe, d = e; box(bm, (pe.x - HW - .35, pe.x + HW + .35), (pe.y + d.y * (TH + .55), pe.y + d.y * (TH + .06)), (pe.z - .9, pe.z + .9), ('+y',)); bm.faces.ensure_lookup_table()
    for f in bm.faces[nb:]: f.material_index = 1
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); st = addobj('c14_straps', bm, MT('c2_cuero'), GW); st.data.materials.append(MT('c2_laton'))
bpy.context.view_layer.update()
TP0 = evm(TUB)[0]; TW = [wof(TUB, i) for i in range(len(TP0))]; TTR = evm(TUB)[1]
for w in TW:
    q = sum(w.values())
    for k in w: w[k] /= q
OTT = tree_of([o for o in bpy.data.objects if ismesh(o) and o is not TUB and not o.name.startswith(HAIRN + ('c7_gasogeno', 'stage'))])[0]
bw = lambda z: sm((z - 81) / 2.5) * (1 - sm((z - 88) / 8))
def tubx(d): return len(BVHTree.FromPolygons([p + Vector(d) * bw(p.z) for p in TP0], TTR).overlap(OTT))
base = tubx((0, 0, 0)); cand = sorted([(abs(x) + abs(y) + abs(z), (x, y, z)) for x in (-2, -1, 0, 1, 2) for y in (-1, 0, 1, 2) for z in (0, .5, 1, 1.5, 2, 2.5, 3, 4)]); bst = min((tubx(d), q, d) for q, d in cand)
for i, v in enumerate(TUB.data.vertices): v.co = (TP0[i] + Vector(bst[2]) * bw(TP0[i].z)) * MM
unskin(TUB, TW); bpy.context.view_layer.update(); print('[U] tubo cruces base', base, 'elegido', bst)
# ---------- cruces por pieza (BVH overlap de triangulos, malla entera) ----------
NEW = [pad, fr, cp, ro, st, qv]; ALLM = [o for o in bpy.data.objects if ismesh(o) and o.name != 'hair_cards_full']; TR = {o.name: tree_of([o]) for o in ALLM}
for o in NEW + DR + TK + [TUB]:
    t = TR[o.name][0]
    for q in ALLM:
        if q is o or (o in DR and (q in DR or q in NEW)) or (o in TK and (q in TK or q in NEW)): continue
        ov = t.overlap(TR[q.name][0])
        if ov: P, T = evm(q); c = sum((sum((P[i] for i in T[b_]), Vector()) / 3 for _, b_ in ov), Vector()) / len(ov); print('[X] %s x %s : %d pares, hacia (%.1f, %.1f, %.1f)' % (o.name, q.name, len(ov), *c))
def dmin(a_, B):
    t = tree_of(B)[0]; ta = tree_of([a_] if not isinstance(a_, list) else a_); return min(min(t.find_nearest(p)[3] for p in ta[1]), min(ta[0].find_nearest(p)[3] for p in tree_of(B)[1]))
print('[D] portabrocas-bastidor %.3f' % dmin(qv, [fr])); print('[D] barrena-abrazadera %.3f | abrazadera-bastidor %.3f | bastidor-respaldo %.3f | respaldo-ropa %.3f | correa-bastidor %.3f | deposito-bastidor %.3f | manta-bastidor %.3f | respaldo-deposito %.3f' % (dmin(cp, DR), dmin(cp, [fr]), dmin(fr, [pad]), dmin(pad, CL), dmin(st, [fr]), dmin(fr, TK), dmin(ro, [fr]), dmin(pad, TK)))
ND = 400; ga = math.pi * (3 - math.sqrt(5)); DI = [Vector((math.cos(ga * i) * math.sqrt(1 - (1 - 2 * (i + .5) / ND) ** 2), math.sin(ga * i) * math.sqrt(1 - (1 - 2 * (i + .5) / ND) ** 2), 1 - 2 * (i + .5) / ND)) for i in range(ND)]
SELF = [o for o in DR]; PR = SELF + NEW + [COR] + [o for o in TK if o.name.endswith(('gasogeno', 'tapa', 'valvula', 'costura'))]; hid = {}
for mode in ('POSE', 'REST'):
    rig.data.pose_position = mode; bpy.context.view_layer.update()
    BT = tree_of([o for o in bpy.data.objects if ismesh(o) and 'vidrio' not in o.name and not o.name.startswith(HAIRN + ('carburo_', 'stage'))])[0]
    for o in PR:
        BU = TR[o.name][0] if o in SELF else BT
        if o in SELF and mode == 'REST': continue
        oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); assert len(me.polygons) == len(o.data.polygons), o.name
        P = [oe.matrix_world @ v.co / MM for v in me.vertices]; hs = set()
        me.calc_loop_triangles(); LT_ = {}
        for t in me.loop_triangles: LT_.setdefault(t.polygon_index, []).append(tuple(t.vertices))
        def vis(vs):
            c = sum(vs, Vector()) / 3; nn = (vs[1] - vs[0]).cross(vs[2] - vs[0])
            if nn.length < 1e-9: return False
            nn.normalize(); q_ = [c] + [c.lerp(v, .85) for v in vs] + [c.lerp((v + w) / 2, .85) for v, w in zip(vs, vs[1:] + vs[:1])]
            return any(d.dot(nn) * sg > .03 and BU.ray_cast(q + nn * sg * .004, d, 200)[0] is None for q in q_ for sg in (1, -1) for d in DI)
        for p in me.polygons:
            if mode == 'REST' and p.index not in hid[o.name]: continue
            if not any(vis([P[i] for i in t]) for t in LT_[p.index]): hs.add(p.index)
        hid[o.name] = hs; oe.to_mesh_clear(); continue
        for p in me.polygons:
            vs = [P[i] for i in p.vertices]; c = sum(vs, Vector()) / len(vs); nn = (vs[1] - vs[0]).cross(vs[2] - vs[0]).normalized()
            seen = any(d.dot(nn) * sg > .03 and BU.ray_cast(q + nn * sg * .01, d, 200)[0] is None for q in [c] + [c.lerp(v, .9) for v in vs] + [c.lerp((v + w) / 2, .9) for v, w in zip(vs, vs[1:] + vs[:1])] for sg in (1, -1) for d in DI)
            if not seen: hs.add(p.index)
        hid[o.name] = hs; oe.to_mesh_clear()
rig.data.pose_position = 'POSE'
for o in PR:
    t0 = tris(o); bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in hid[o.name]], context='FACES'); bm.to_mesh(o.data); bm.free(); o.data.update(); bpy.context.view_layer.update(); print('[H] poda', o.name, t0, '->', tris(o))
tot = 0
for o in bpy.data.objects:
    if ismesh(o) and o.name not in ('hair_cards', 'beard_strands', 'brow_strands', 'hair_cards_full'): tot += tris(o)
print('[T] total sin pelo', tot, {o.name: tris(o) for o in NEW})
ym = max(p.y for o in DR + NEW + TK for p in TR[o.name][1]); print('[T] y max %.2f fondo %.2f' % (ym, ym + 10.5), 'barrena x %.1f..%.1f z max %.1f' % (min(p.x for o in DR for p in TR[o.name][1]), max(p.x for o in DR for p in TR[o.name][1]), max(p.z for o in DR for p in TR[o.name][1])))
for o in bpy.data.objects:
    if o.type == 'MESH': o.data.update()
bpy.ops.wm.save_as_mainfile(filepath=OUT); print('[B] guardado', OUT)
