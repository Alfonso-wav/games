# T-630.5k2 m10: dedal a la espalda (aplanado), correas planas sobre hombros + banda, arco y ataduras pegados.
# Entrada clothes4, salida C:/tmp5k2/p1.blend (fase 1). Unidades de trabajo: mm; el blend va en metros.
import bpy, bmesh, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

SRC = "./art/source/3d/characters/tiny_human_v3d_clothes4.blend"
OUT = "C:/tmp5k2/p1.blend"
bpy.ops.wm.open_mainfile(filepath=SRC)
M = 0.001; D = bpy.data.objects; rig = D['TinyHuman_body.rig']
rig.data.pose_position = 'REST'; bpy.context.view_layer.update()

def wpts(o):
    mw = o.matrix_world
    return [mw @ v.co for v in o.data.vertices]
def setw(o, pts):
    mi = o.matrix_world.inverted()
    for v, p in zip(o.data.vertices, pts): v.co = mi @ p
    o.data.update()
def bvh_of(names):
    vs, ps = [], []
    for n in names:
        o = D[n]; b = len(vs)
        vs += wpts(o); ps += [tuple(b+i for i in p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons(vs, ps)
def cast(b, o, d, dist=0.12):
    h = b.ray_cast(Vector(o)*M, Vector(d), dist)
    if h[0] is None: return None
    return (h[0]/M, h[1])
def outward(n, d, inside):
    n = Vector(n).normalized()
    dd = n.dot(Vector(d))
    return n if ((dd > 0) == inside) else -n
def surf(b, x, z):
    h = cast(b, (x, 40, z), (0, -1, 0), 0.08)
    return None if h is None else (h[0].y, h[1])

CL = ['outfit_peto_back', 'outfit_jersey', 'outfit_trousers', 'outfit_peto_ties', 'outfit_strap_L', 'outfit_strap_R', 'outfit_peto_front', 'outfit_button']
bv_cl = bvh_of(CL)

# ---------- pesos desde la ropa (vertice mas cercano) ----------
srcs = [D['outfit_peto_back'], D['outfit_jersey']]
SW = []; kd = KDTree(sum(len(s.data.vertices) for s in srcs))
for s in srcs:
    names = [g.name for g in s.vertex_groups]
    for v, p in zip(s.data.vertices, wpts(s)):
        kd.insert(p, len(SW)); SW.append([(names[g.group], g.weight) for g in v.groups if g.weight > 0.001])
kd.balance()
def copy_w(o):
    pts = wpts(o); o.vertex_groups.clear(); vgs = {}
    for i, p in enumerate(pts):
        _, idx, _ = kd.find(p)
        for g, w in SW[idx]:
            if g not in vgs: vgs[g] = o.vertex_groups.new(name=g)
            vgs[g].add([i], w, 'REPLACE')

# ---------- 1. dedal ----------
th = D['equip_thimble']; P = wpts(th); A = np.array([[p.x, p.y, p.z] for p in P])/M
mn, mx = A.min(0), A.max(0); c = (mn+mx)/2; ry = (mx[1]-mn[1])/2
yb = float(np.mean([s[0] for s in (surf(bv_cl, x, z) for x in np.linspace(-5, 5, 5) for z in np.linspace(46, 64, 7)) if s]))
TX, TZ, DEPTH = -0.5, 55.0, 3.0
d = np.array([TX-c[0], (yb-DEPTH+ry)-c[1], TZ-c[2]])
newP = []; clamped = 0
for a in A:
    q = a + d; s = surf(bv_cl, q[0], q[2])
    if s and q[1] < s[0]+0.35: q[1] = s[0]+0.35; clamped += 1
    newP.append(Vector(q)*M)
setw(th, newP)
print("[K] dedal: centro viejo", np.round(c, 1).tolist(), "desplaz", np.round(d, 1).tolist(), "dorso medio y", round(yb, 2), "verts aplanados", clamped, "de", len(A))
copy_w(th)
bv_all = bvh_of(CL + ['equip_thimble'])
bv_th = bvh_of(['equip_thimble'])

# ---------- 2. arco ----------
hk = D['equip_hook']; HP = wpts(hk); A = np.array([[p.x, p.y, p.z] for p in HP])/M
c0 = A.mean(0); U, S, Vt = np.linalg.svd(A-c0, full_matrices=False); ax = Vt[0]; rt = S[2]/math.sqrt(len(A))*math.sqrt(2)
t = (A-c0)@ax; NB = 40; edges = np.percentile(t, np.linspace(0, 100, NB+1))
def warp(x, z): return (0.75*x-0.5, 40+0.92*(z-40))
tcs, raw = [], []
for k in range(NB):
    sel = (t >= edges[k]) & (t <= edges[k+1])
    if not sel.any(): continue
    cc = A[sel].mean(0); xw, zw = warp(cc[0], cc[2]); ys = []
    for dx in (-1, 0, 1):
        s = surf(bv_all, xw+dx, zw)
        if s: ys.append(s[0])
    if not ys:
        s = surf(bv_all, max(-9, min(9, xw)), zw); ys = [s[0] if s else cc[1]-rt-0.2]
    tcs.append(t[sel].mean()); raw.append((max(ys)+rt+0.2, cc[1]))
tcs = np.array(tcs); tgt = np.array([r[0] for r in raw]); cy = np.array([r[1] for r in raw])
def mavg(v, w):
    pad = w//2; vv = np.pad(v, pad, mode='edge'); return np.convolve(vv, np.ones(w)/w, mode='valid')
fin = np.maximum(mavg(tgt, 5), tgt); fin = mavg(fin, 3); fin = np.maximum(fin, tgt-0.0)  # nunca por debajo de la superficie
dy = fin-cy
B = A.copy()
for i in range(len(A)):
    x2, z2 = warp(A[i, 0], A[i, 2]); B[i] = (x2, A[i, 1]+np.interp(t[i], tcs, dy), z2)
setw(hk, [Vector(b)*M for b in B])
print("[K] arco: radio tubo %.2f mm, dy medio %.1f, y centro nuevo %.1f..%.1f" % (rt, dy.mean(), fin.min(), fin.max()))
# ataduras: siguen al vertice mas cercano del arco y se empujan fuera de la ropa
lh = D['equip_lashing']; LP = wpts(lh); kdh = KDTree(len(A))
for i in range(len(A)): kdh.insert(Vector(A[i])*M, i)
kdh.balance(); newL = []
for p in LP:
    _, i, _ = kdh.find(p); q = Vector(p/M if False else p)/M + Vector(B[i]-A[i])
    s = surf(bv_all, q.x, q.z)
    if s and q.y < s[0]+0.25: q.y = s[0]+0.25
    newL.append(q*M)
setw(lh, newL)
# hilo: extremo unido al arco sigue al extremo del arco
tip = t >= np.percentile(t, 96); tip_old = A[tip].mean(0); delta = (B[tip]-A[tip]).mean(0)
thr = D['equip_thread']; TP = wpts(thr); newT = []
for p in TP:
    dd = (p/M - Vector(tip_old)).length; w = max(0.0, 1-dd/10.0); w = w*w*(3-2*w)
    newT.append(p + Vector(delta*w)*M)
setw(thr, newT)
print("[K] hilo: extremo arco mueve", np.round(delta, 1).tolist())
copy_w(hk); copy_w(lh)

# ---------- 3. correas planas + banda (sustituyen al cinturon-varilla) ----------
st = D['equip_thimble_straps']; me = st.data
uvname = me.uv_layers[0].name if me.uv_layers else 'UVMap'
sl = D['outfit_strap_L']; ul = sl.data.uv_layers[0].data
uvc = (sum(l.uv.x for l in ul)/len(ul), sum(l.uv.y for l in ul)/len(ul))
mats = [m for m in me.materials]
print("[K] straps viejo: tris", len(me.polygons), "mats", [m.name for m in mats], "uv", uvname, "uvc", uvc)

def ribbon(bm, uvl, pts, nrm, width, lift=0.1, thick=0.5):
    n = len(pts); T = []
    for i in range(n):
        a = pts[max(i-1, 0)]; b = pts[min(i+1, n-1)]; T.append((b-a).normalized())
    N = []
    for i in range(n):
        s = Vector()
        for j in (i-1, i, i+1):
            if 0 <= j < n: s += nrm[j]
        N.append(s.normalized())
    secs = []
    for i in range(n):
        Sd = N[i].cross(T[i]).normalized(); w = width/2
        base = pts[i]+N[i]*lift; top = pts[i]+N[i]*(lift+thick)
        secs.append([bm.verts.new((base-Sd*w)*M), bm.verts.new((top-Sd*w)*M), bm.verts.new((top+Sd*w)*M), bm.verts.new((base+Sd*w)*M)])
    fs = []
    for i in range(n-1):
        a, b = secs[i], secs[i+1]
        for k, l in ((1, 2), (0, 1), (2, 3)): fs.append(bm.faces.new((a[k], a[l], b[l], b[k])))
    f0 = bm.faces.new(secs[0]); f1 = bm.faces.new(secs[-1])
    # orientacion: la cara superior debe mirar a N; tapas hacia fuera del tubo
    top0 = fs[0]; top0.normal_update()
    ref = (N[0]).dot(top0.normal*1.0)
    flip = ref < 0
    if flip: bmesh.ops.reverse_faces(bm, faces=fs)
    f0.normal_update(); f1.normal_update()
    if f0.normal.dot(T[0]) > 0: bmesh.ops.reverse_faces(bm, faces=[f0])
    if f1.normal.dot(T[-1]) < 0: bmesh.ops.reverse_faces(bm, faces=[f1])
    for f in fs+[f0, f1]:
        for l in f.loops: l[uvl].uv = uvc
    return n

samples = {}
bm = bmesh.new(); uvl = bm.loops.layers.uv.new(uvname)
cxy = ((np.array([p.x for p in wpts(th)]).min()+np.array([p.x for p in wpts(th)]).max())/2/M, (np.array([p.y for p in wpts(th)]).min()+np.array([p.y for p in wpts(th)]).max())/2/M)
for sgn, nm in ((-1, 'R'), (1, 'L')):
    pts, nrm = [], []
    # A: espalda, por encima del dedal
    for z in np.linspace(48.5, 78, 8):
        x = sgn*(5.0+(z-48.5)/29.5*2.2); h = cast(bv_all, (x, 40, z), (0, -1, 0), 0.08)
        if h: pts.append(h[0]); nrm.append(outward(h[1], (0, -1, 0), False))
    nA = len(pts)
    # B: hombro, rayos polares desde el interior del torso
    xs = sgn*7.2; cB = Vector((xs, -1.0, 78.0))
    for ang in np.linspace(15, 175, 9):
        dv = (0, math.cos(math.radians(ang)), math.sin(math.radians(ang))); h = cast(bv_cl, tuple(cB), dv, 0.08)
        if h: pts.append(h[0]); nrm.append(outward(h[1], dv, True))
    nB = len(pts)-nA
    # C: pecho, de arriba a abajo hacia el sobaco
    for z in np.linspace(76, 60, 5):
        x = sgn*(7.2+(76-z)/16*3.5); h = cast(bv_cl, (x, -40, z), (0, 1, 0), 0.08)
        if h: pts.append(h[0]); nrm.append(outward(h[1], (0, 1, 0), False))
    nC = len(pts)-nA-nB
    print("[K] correa", nm, "muestras A/B/C", nA, nB, nC, "ini", np.round(pts[0], 1).tolist(), "fin", np.round(pts[-1], 1).tolist())
    ribbon(bm, uvl, pts, nrm, 2.2)
# banda alrededor del dedal a z=50
bp, bn = [], []
for a in np.linspace(-130, 130, 21):
    dv = (math.sin(math.radians(a)), math.cos(math.radians(a)), 0.0)
    h = cast(bv_th, (cxy[0], cxy[1], 50.0), dv, 0.04)
    if h: bp.append(h[0]); bn.append(outward(h[1], dv, True))
print("[K] banda muestras", len(bp))
ribbon(bm, uvl, bp, bn, 2.6, lift=0.08, thick=0.45)
mi = st.matrix_world.inverted()
for v in bm.verts: v.co = mi @ v.co
bm.to_mesh(me); bm.free()
for p in me.polygons: p.use_smooth = False; p.material_index = 0
me.update()
print("[K] straps nuevo: tris", sum(len(p.vertices)-2 for p in me.polygons), "mats", [m.name for m in me.materials])
copy_w(st)

# ---------- medidas ----------
tot = 0; hair = ('hair_cards', 'brow_cards', 'beard_cards', 'brow_strands', 'beard_strands')
for o in D:
    if o.type != 'MESH': continue
    o.data.calc_loop_triangles(); n = len(o.data.loop_triangles)
    if o.name not in hair: tot += n
print("[K] tris sin pelo", tot)
bvc = bvh_of(CL)
gaps = []
for p in wpts(th):
    s = surf(bvc, p.x/M, p.z/M)
    if s and p.y/M - s[0] < 4: gaps.append(p.y/M - s[0])
print("[K] dedal-espalda zona apoyo n %d min %.2f mediana %.2f max %.2f" % (len(gaps), min(gaps), float(np.median(gaps)), max(gaps)))
gb = []
for k in range(NB):
    sel = np.where((t >= edges[k]) & (t <= edges[k+1]))[0]
    if len(sel) == 0: continue
    m = min(wpts(hk)[i].y/M - (surf(bv_all, wpts(hk)[i].x/M, wpts(hk)[i].z/M) or (0,))[0] for i in sel[:6])
    gb.append(m)
print("[K] arco-superficie por tramo (min de muestra) min %.2f mediana %.2f max %.2f" % (min(gb), float(np.median(gb)), max(gb)))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("[K] guardado", OUT)
