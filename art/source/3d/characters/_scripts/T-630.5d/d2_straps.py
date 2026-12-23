# T-630.5d paso 2: tirantes nuevos (outfit_strap_R/L) como cinta barrida a lo largo de una curva continua que apoya en la superficie
# (peto delante -> jersey sobre el hombro -> peto detras). Seccion hexagonal de 2,5 x 0,55 mm, remache en cada extremo.
# Pesos: IDW de los 3 vertices mas cercanos de jersey/peto (siguen exactamente a lo que tienen debajo). UV analitica en un hueco libre del atlas C.
# Uso: blender -b --python d2_straps.py   (lee v3c, escribe humano_lab/t5d/stage1.blend). Reentrante.
import bpy, bmesh, math, json, numpy as np
from mathutils import Vector, kdtree
from mathutils.bvhtree import BVHTree
M = 0.001; V = lambda *a: Vector(a)
C = "./art/source/3d/characters/"; OUT = "C:/Users/usuario/humano_lab/t5d/stage1.blend"
HW = 1.25; TH = 0.55; GAP0 = 0.05; STEP = 0.8
bpy.ops.wm.open_mainfile(filepath=C + "tiny_human_v3c.blend")
rig = bpy.data.objects['TinyHuman_body.rig']; rig.data.pose_position = 'REST'; bpy.context.view_layer.update(); sc = bpy.context.scene
O = lambda n: bpy.data.objects[n]; dg = bpy.context.evaluated_depsgraph_get()
SURF = ('outfit_jersey', 'outfit_peto_front', 'outfit_peto_back')
bmU = bmesh.new()
for n in SURF:
    o = O(n); me = o.evaluated_get(dg).to_mesh(); me.transform(o.matrix_world); bmU.from_mesh(me); o.evaluated_get(dg).to_mesh_clear()
bvh = BVHTree.FromBMesh(bmU)
def outer(y, z, ang, x):
    d = V(0, math.cos(ang), math.sin(ang)); c = V(x * M, y * M, z * M); o_ = c + d * 0.04
    h = bvh.ray_cast(o_, -d, 0.04)
    if h[0] is None: return None
    n = Vector(h[1]); n = n if n.dot(d) > 0 else -n
    return Vector(h[0]) / M, n
# ---- pesos: kdtree de vertices de superficie (REST) con sus grupos
kd = None; vw = []; pts = []
for n in SURF:
    o = O(n); gn = {g.index: g.name for g in o.vertex_groups}
    for v in o.data.vertices: pts.append(o.matrix_world @ v.co); vw.append({gn[g.group]: g.weight for g in v.groups})
kd = kdtree.KDTree(len(pts))
for i, p in enumerate(pts): kd.insert(p, i)
kd.balance()
def weights_for(p):
    res = kd.find_n(p, 3); acc = {}
    for co, i, d in res:
        w = 1.0 / (d / M + 0.05)
        for b, x in vw[i].items(): acc[b] = acc.get(b, 0) + w * x
    top = sorted(acc.items(), key=lambda t: -t[1])[:4]; s = sum(x for _, x in top) or 1
    return [(b, x / s) for b, x in top]
# ---- ocupacion del atlas C (UV existentes) para colocar las islas nuevas
TC = 3072; G = 768
occ = np.zeros((G, G), bool); area_uv = 0.0; area_3d = 0.0
for n in ('outfit_peto_front', 'outfit_peto_back', 'outfit_peto_ties', 'outfit_btnthread'):
    o = O(n); me = o.data; me.calc_loop_triangles(); uv = me.uv_layers.active.data
    for t in me.loop_triangles:
        q = np.array([uv[l].uv[:] for l in t.loops]) * G; a2 = 0.5 * abs((q[1, 0] - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (q[1, 1] - q[0, 1]))
        area_uv += a2 / (G * G); p3 = [me.vertices[v].co / M for v in t.vertices]; area_3d += 0.5 * ((p3[1] - p3[0]).cross(p3[2] - p3[0])).length
        c0, c1 = int(max(q[:, 0].min() - 1, 0)), int(min(q[:, 0].max() + 2, G)); r0, r1 = int(max(q[:, 1].min() - 1, 0)), int(min(q[:, 1].max() + 2, G))
        gx, gy = np.meshgrid(np.arange(c0, c1) + .5, np.arange(r0, r1) + .5); den = (q[1, 1] - q[2, 1]) * (q[0, 0] - q[2, 0]) + (q[2, 0] - q[1, 0]) * (q[0, 1] - q[2, 1])
        if abs(den) < 1e-12: occ[r0:r1, c0:c1] |= True if False else False; continue
        w0 = ((q[1, 1] - q[2, 1]) * (gx - q[2, 0]) + (q[2, 0] - q[1, 0]) * (gy - q[2, 1])) / den; w1 = ((q[2, 1] - q[0, 1]) * (gx - q[2, 0]) + (q[0, 0] - q[2, 0]) * (gy - q[2, 1])) / den; w2 = 1 - w0 - w1
        occ[r0:r1, c0:c1] |= (w0 >= -.05) & (w1 >= -.05) & (w2 >= -.05)
ppmC = math.sqrt(area_uv * TC * TC / area_3d); print("atlas C px/mm (sin tirantes)", round(ppmC, 1), "ocupado %", round(100 * occ.mean(), 1))
PPM = max(ppmC, 28.0)
def dil(a, it):
    for _ in range(it):
        b = a.copy(); b[1:] |= a[:-1]; b[:-1] |= a[1:]; b[:, 1:] |= a[:, :-1]; b[:, :-1] |= a[:, 1:]; a = b
    return a
occd = dil(occ, 3)
def find_rect(wmm, hmm):
    best = None
    for rot in (False, True):
        w = int(math.ceil((hmm if rot else wmm) * PPM / (TC / G))) + 1; h = int(math.ceil((wmm if rot else hmm) * PPM / (TC / G))) + 1
        ii = np.cumsum(np.cumsum(np.pad(occd.astype(np.int32), ((1, 0), (1, 0))), 0), 1)
        s = ii[h:, w:] - ii[:-h, w:] - ii[h:, :-w] + ii[:-h, :-w]; free = np.argwhere(s[:G - h, :G - w] == 0)
        if len(free): r, c = free[len(free) // 2] if False else free[0]; return (c, r, w, h, rot)
    return None
# ---- construccion de un tirante
NF = [0]
def XSH(xs, t):
    u = min(1.0, max(0.0, (math.sin(t) - 0.80) / 0.20)); return (1 if xs > 0 else -1) * 3.2 * u * u * (3 - 2 * u)
def build(name, xs, ang0, ang1, yc=-1.5, zc=68.0):
    th = np.linspace(ang0, ang1, 600); cen = []
    for t in th:
        r = outer(yc, zc, t, xs + XSH(xs, t))
        cen.append(r[0] if r else None)
    ok = [i for i, c in enumerate(cen) if c is not None]; assert len(ok) > 560, (name, len(ok))
    cl = np.array([cen[i][1:] for i in ok]); thk = th[ok]; sl = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(cl, axis=0), axis=1)))); L = sl[-1]
    ns = int(round(L / STEP)); sg = np.linspace(0, L, ns + 1); thi = np.interp(sg, sl, thk); print("laterales sin acierto", NF[0]); print(name, "largo mm", round(L, 2), "estaciones", ns + 1)
    rings = []; stn = []
    for i, t in enumerate(thi):
        xx = xs + XSH(xs, t); hl = outer(yc, zc, t, xx - HW); hr = outer(yc, zc, t, xx + HW); hm = outer(yc, zc, t, xx)
        if not hm: raise Exception("sin superficie central %s %d" % (name, i))
        if not hl: hl = (hm[0] + V(-HW, 0, 0), hm[1]); NF[0] += 1
        if not hr: hr = (hm[0] + V(HW, 0, 0), hm[1]); NF[0] += 1
        nav = (hl[1] + hr[1] + hm[1]).normalized(); bl = hl[0] + hl[1] * GAP0; br = hr[0] + hr[1] * GAP0
        stn.append((bl, br, nav, hm[0]))
    # suavizado ligero a lo largo del recorrido (solo componente normal respecto al paso, 2 pasadas) para quitar el rizado del trazado por rayos
    for _ in range(2):
        new = [stn[0]]
        for i in range(1, len(stn) - 1):
            bl = (stn[i - 1][0] + 2 * stn[i][0] + stn[i + 1][0]) / 4; br = (stn[i - 1][1] + 2 * stn[i][1] + stn[i + 1][1]) / 4; nav = (stn[i - 1][2] + 2 * stn[i][2] + stn[i + 1][2]).normalized()
            new.append((bl, br, nav, stn[i][3]))
        new.append(stn[-1]); stn = new
    return stn, sg, L
def make(name, xs, ang0, ang1, uvplace):
    stn, sg, L = build(name, xs, ang0, ang1)
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap'); axl = bm.verts.layers.float_vector.new('aux')
    def ring_pts(bl, br, nav):
        a = (br - bl); a.normalize(); return [bl, br, br + nav * 0.30, br - a * 0.25 + nav * TH, bl + a * 0.25 + nav * TH, bl + nav * 0.30]
    # perimetro por punto de anillo (mm), medido en el primer anillo
    p0 = ring_pts(*stn[0][:3]); per = [0.0]
    for k in range(6): per.append(per[-1] + (p0[(k + 1) % 6] - p0[k]).length)
    Pm = per[-1]; EX = 5.0
    wmm, hmm = L + EX, max(Pm, 4.6)
    if uvplace is None: uvplace = find_rect(wmm, hmm); assert uvplace, "sin hueco en atlas C"
    c0, r0, wc, hc, rot = uvplace
    def UVof(a, b):
        if rot: a, b = b, a
        px = c0 * (TC / G) + a * PPM + 2; py = r0 * (TC / G) + b * PPM + 2
        return (px / TC, 1 - py / TC)
    rv = []; 
    for i, (bl, br, nav, hm) in enumerate(stn):
        vs = [bm.verts.new(p * M) for p in ring_pts(bl, br, nav)]
        for k, v in enumerate(vs):
            ee = 0.0 if k < 2 else max(0.0, HW - abs((k in (3, 4)) and 0 or 0)) 
            v[axl] = (0.0, 0.0, 0.0)
        rv.append(vs)
    # aux: x = distancia al borde en la cara superior (mm), y = distancia al extremo, z = remache
    for i, vs in enumerate(rv):
        de = min(sg[i], L - sg[i])
        for k, v in enumerate(vs):
            ex = (0.0 if k in (0, 1, 2, 5) else 0.25 if k in (3, 4) else 0.0)
            v[axl] = (ex, de, 0.0)
    for i in range(len(rv) - 1):
        for k in range(6):
            k2 = (k + 1) % 6; f = bm.faces.new((rv[i][k], rv[i][k2], rv[i + 1][k2], rv[i + 1][k]))
            ls = list(f.loops)
            for lp, (ii, kk) in zip(ls, ((i, k), (i, k + 1), (i + 1, k + 1), (i + 1, k))): lp[uvl].uv = UVof(sg[ii], per[kk])
    for end, idx in ((0, 0), (1, len(rv) - 1)):
        f = bm.faces.new(rv[idx] if end == 0 else rv[idx][::-1])
        cu = L + 1.6 + (0 if end == 0 else 0); cv = 1.4 + 2.2 * end
        for lp in f.loops:
            k = rv[idx].index(lp.vert); a_ = (k in (1, 2, 3)) and 1 or -1; 
            pt = ring_pts(*stn[idx][:3])[k] - stn[idx][0]; lp[uvl].uv = UVof(cu + (pt.length * 0.5 if k in (1, 2, 3) else -pt.length * 0.5) * 0, cv + 0.3 * k)
    # remaches: cupula de 8 lados a 1,9 mm de cada extremo (z del aux = 1)
    for end in (0, 1):
        target = 1.9 if end == 0 else L - 1.9; i = int(np.argmin(np.abs(sg - target))); bl, br, nav, hm = stn[i]
        a = (br - bl); a.normalize(); top = (bl + br) / 2 + nav * TH; tt = nav.cross(a).normalized()
        r1 = []; 
        for rad, h in ((0.65, -0.02), (0.45, 0.22)):
            r1.append([bm.verts.new((top + (a * math.cos(2 * math.pi * k / 8) + tt * math.sin(2 * math.pi * k / 8)) * rad + nav * h) * M) for k in range(8)])
        ap = bm.verts.new((top + nav * 0.30) * M)
        for v in r1[0] + r1[1] + [ap]: v[axl] = (0.0, 9.0, 1.0)
        cuv = (L + 2.9, 1.0 + 2.2 * end + 0.0)
        for k in range(8):
            k2 = (k + 1) % 8; f = bm.faces.new((r1[0][k], r1[0][k2], r1[1][k2], r1[1][k]))
            for lp in f.loops: lp[uvl].uv = UVof(cuv[0] + 0.3 * math.cos(0), cuv[1] + 0.3)
            f = bm.faces.new((r1[1][k], r1[1][k2], ap))
            for lp in f.loops: lp[uvl].uv = UVof(cuv[0], cuv[1] + 0.3)
    bm.normal_update(); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    # orientacion: las caras de arriba deben mirar hacia fuera (con la normal de superficie)
    mid = rv[len(rv) // 2]; fc = [f for f in bm.faces if mid[3] in f.verts and mid[4] in f.verts][0]
    if fc.normal.dot(stn[len(rv) // 2][2]) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    return bm, uvplace, stn, sg, L
old_mat = O('outfit_strap_R').material_slots[0].material; mpi = O('outfit_strap_R').matrix_parent_inverse.copy()
RES = {}
for name, xs, a0, a1 in (('outfit_strap_R', -7.8, math.radians(203), math.radians(-23)), ('outfit_strap_L', 7.8, math.radians(203), math.radians(-23))):
    for old in [name]:
        if old in bpy.data.objects: ob = bpy.data.objects[old]; me_old = ob.data; bpy.data.objects.remove(ob); bpy.data.meshes.remove(me_old)
    bm, up, stn, sg, L = make(name, xs, a0, a1, None)
    # marcar el hueco usado como ocupado para el siguiente
    c0, r0, wc, hc, rot = up; occd[r0:r0 + hc + 2, c0:c0 + wc + 2] = True
    bm.verts.ensure_lookup_table(); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); ob.parent = rig; ob.matrix_parent_inverse = mpi
    me.materials.append(old_mat)
    for v in me.vertices:
        for b, w in weights_for(ob.matrix_world @ v.co): (ob.vertex_groups.get(b) or ob.vertex_groups.new(name=b)).add([v.index], w, 'REPLACE')
    md = ob.modifiers.new('Armature', 'ARMATURE'); md.object = rig
    tris = sum(len(p.vertices) - 2 for p in me.polygons); print(name, "verts", len(me.vertices), "tris", tris, "grupos", len(ob.vertex_groups), "hueco UV", up)
    RES[name] = dict(tris=tris, L=float(L))
# ---- medidas en reposo: distancia de la cara inferior a la superficie
dg = bpy.context.evaluated_depsgraph_get(); bvh2 = BVHTree.FromBMesh(bmU)
for name in ('outfit_strap_R', 'outfit_strap_L'):
    o = O(name); co = np.array([v.co[:] for v in o.data.vertices])
    gaps = []; poke = 0
    for v in o.data.vertices:
        loc, nr, idx, d = bvh2.find_nearest(v.co)
        if (v.co - loc).dot(nr) < -0.02 * M: poke += 1
    for k_, v in enumerate(o.data.vertices):
        if k_ % 6 in (0, 1) and k_ < 6 * 80:  # solo vertices inferiores del barrido
            loc, nr, idx, d = bvh2.find_nearest(v.co); gaps.append(d / M)
    print(name, "hueco inferior mm: max %.2f media %.2f" % (max(gaps), np.mean(gaps)), "vertices por debajo de la superficie", poke)
import os; os.makedirs("C:/Users/usuario/humano_lab/t5d", exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT); print("OK guardado", OUT)
