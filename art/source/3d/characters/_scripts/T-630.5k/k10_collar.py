# T-630.5k fase 1: cuello redondo y blando del jersey (cuello vuelto de lana).
# Uso: -- <in.blend> <out.blend>
import bpy, bmesh, sys, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
J = bpy.data.objects['outfit_jersey']; B = bpy.data.objects['TinyHuman_body']
rig = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
MM = 0.001
bb = bmesh.new(); bb.from_mesh(B.data); bb.transform(B.matrix_world); bb.faces.ensure_lookup_table()
bvh = BVHTree.FromBMesh(bb)
def sdist(p):
    loc, n, idx, d = bvh.find_nearest(p)
    s = (p-loc).dot(n)
    return (d if s >= 0 else -d), loc, n

bm = bmesh.new(); bm.from_mesh(J.data); bm.transform(J.matrix_world)
for v in bm.verts: v.select = False
# anillo del cuello: aristas de borde con z > 80 mm
loop_edges = [e for e in bm.edges if e.is_boundary and all(v.co.z > 0.080 for v in e.verts)]
nv = {}
for e in loop_edges:
    for v in e.verts: nv.setdefault(v, []).append(e)
start = next(iter(nv)); ring = [start]; prev = None; cur = start
while True:
    nxt = None
    for e in nv[cur]:
        o = e.other_vert(cur)
        if o != prev and o != cur:
            nxt = o; break
    if nxt is None or nxt == start: break
    ring.append(nxt); prev, cur = cur, nxt
print("anillo", len(ring), "de", len(nv))
cen = sum((v.co for v in ring), Vector()) / len(ring)
nb = rig.data.bones['neck_01']
ax = (rig.matrix_world @ nb.tail_local - rig.matrix_world @ nb.head_local).normalized()
print("eje cuello", tuple(round(x, 3) for x in ax))
ds0 = [sdist(v.co)[0]/MM for v in ring]
print("distancia con signo anillo antes (mm): min %.2f med %.2f max %.2f" % (min(ds0), sorted(ds0)[len(ds0)//2], max(ds0)))

# 1) relajar 2 filas bajo el borde (quita el labio y las aristas)
def rows(seed, n):
    seen = set(seed); fr = set(seed); out = []
    for _ in range(n):
        nf = set()
        for v in fr:
            for e in v.link_edges:
                o = e.other_vert(v)
                if o not in seen: seen.add(o); nf.add(o)
        out.append(nf); fr = nf
    return out
R = rows(set(ring), 3)
relax = set(ring) | R[0] | R[1] | R[2]
for it in range(6):
    new = {}
    for v in relax:
        nbrs = [e.other_vert(v) for e in v.link_edges]
        avg = sum((n.co for n in nbrs), Vector()) / len(nbrs)
        w = 0.5 if v in R[0] or v in R[1] or v in ring else 0.3
        new[v] = v.co.lerp(avg, w)
    for v, p in new.items():
        # el anillo de borde solo se mueve a lo largo del propio anillo (no se encoge)
        v.co = p
# 2) perfil del cuello vuelto (r hacia fuera, h arriba, en mm)
prof = [(0.0, 0.0), (1.1, 0.7), (1.5, 1.8), (0.9, 2.8), (0.0, 3.0), (-0.7, 2.2), (-1.0, 0.8), (-1.0, -0.6)]
N = len(ring)
# orden: sentido del anillo; la normal sale al recalcular
rings = [ring]
newrings = []
for k in range(1, len(prof)):
    rk = []
    for v in ring:
        rad = v.co - cen; rad -= ax*rad.dot(ax); rad.normalize()
        p = v.co + rad*prof[k][0]*MM + ax*prof[k][1]*MM
        rk.append(bm.verts.new(p))
    newrings.append(rk); rings.append(rk)
# grupos de vertices: copiar del vertice del anillo (indices originales)
dl = bm.verts.layers.deform.verify()
for rk in newrings:
    for v, v0 in zip(rk, ring):
        v[dl].clear()
        for g, w in v0[dl].items(): v[dl][g] = w
# 3) caras
uvl = bm.loops.layers.uv.active
faces = []
for k in range(len(rings)-1):
    for i in range(N):
        j = (i+1) % N
        f = bm.faces.new((rings[k][i], rings[k][j], rings[k+1][j], rings[k+1][i]))
        f.smooth = True; faces.append((f, k, i))
# normales coherentes con el resto (la tela exterior)
bmesh.ops.recalc_face_normals(bm, faces=[f for f, _, _ in faces])
# comprobar sentido: la cara de la fila 3 (cima, k=3..4) debe mirar hacia arriba/fuera
fz = [f for f, k, i in faces if k == 3]
up_ok = sum(1 for f in fz if f.normal.dot(ax) > 0)
if up_ok < len(fz)/2:
    bmesh.ops.reverse_faces(bm, faces=[f for f, _, _ in faces])
print("normales cima hacia arriba:", up_ok, "/", len(fz))
# 4) UV: parche de punto liso de torso (columnas verticales), u por circunferencia, v por seccion
U0, U1, V0, V1 = 0.640, 0.815, 0.560, 0.600
for f, k, i in faces:
    for l in f.loops:
        vi = ring.index(l.vert) if l.vert in ring else None
        # posicion de la esquina en la rejilla
        # buscar (kk, ii) de este vertice
    cor = [(k, i), (k, (i+1) % N), (k+1, (i+1) % N), (k+1, i)]
    iu = [i, i+1, i+1, i]
    for l, (kk, ii), uu in zip(f.loops, cor, iu):
        l[uvl].uv = (U0 + (U1-U0)*uu/N, V0 + (V1-V0)*kk/(len(rings)-1))
# 5) empujar fuera de la piel (profundidad con signo + margen) y alisar
MARG = 0.35*MM
newv = [v for rk in newrings for v in rk]
for it in range(4):
    for v in newv + list(ring):
        d, loc, n = sdist(v.co)
        if d < MARG: v.co = loc + n*MARG
    # alisado por anillos
    for rk in newrings[:]:
        pos = [(rk[(i-1) % N].co + rk[(i+1) % N].co) / 2 for i in range(N)]
        for v, p in zip(rk, pos): v.co = v.co.lerp(p, 0.5)
for v in newv + list(ring):
    d, loc, n = sdist(v.co)
    if d < MARG: v.co = loc + n*MARG
# 6) a la malla (volver a coords locales del objeto)
bm.transform(J.matrix_world.inverted())
bm.to_mesh(J.data); J.data.update(); bm.free()
for p in J.data.polygons: p.use_smooth = True
# medidas
J.data.calc_loop_triangles()
print("tris jersey", len(J.data.loop_triangles))
bm2 = bmesh.new(); bm2.from_mesh(J.data)
print("aristas no variedad:", sum(1 for e in bm2.edges if not e.is_manifold and not e.is_boundary), "bordes:", sum(1 for e in bm2.edges if e.is_boundary))
dd = [sdist(J.matrix_world @ v.co)[0]/MM for v in J.data.vertices if (J.matrix_world @ v.co).z > 0.078]
print("jersey z>78: dist con signo a piel min %.2f (negativo = dentro)" % min(dd))
bpy.ops.wm.save_as_mainfile(filepath=a[1], copy=False)
print("guardado", a[1])
