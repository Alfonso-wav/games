# T-630.5k fase 2: dedal pegado a la espalda y sujeto con correas; recorte de tris en zonas tapadas.
# Uso: -- <blend de k10 (se sobreescribe)>
import bpy, bmesh, sys, math
from mathutils import Vector, Matrix, kdtree
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
D = bpy.data.objects; M = 0.001
rig = D['TinyHuman_body.rig']; th = D['equip_thimble']; pb = D['outfit_peto_back']
def world_bvh(objs):
    verts, polys = [], []
    for o in objs:
        base = len(verts)
        verts += [o.matrix_world @ v.co for v in o.data.vertices]
        polys += [tuple(base+i for i in p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons(verts, polys)
bvh_pb = world_bvh([pb])
def sd_pb(p):
    loc, n, idx, d = bvh_pb.find_nearest(p)
    return ((p-loc).dot(n) >= 0 and d or -d), loc, n
def thimble_world():
    return [th.matrix_world @ v.co for v in th.data.vertices]
def report(tag):
    ds = sorted(sd_pb(p)[0]/M for p in thimble_world())
    n3 = sum(1 for d in ds if d <= 0.3); n1 = sum(1 for d in ds if d <= 1.0)
    print("[K] %s dedal->peto_back (signed mm): min %.2f p5 %.2f med %.2f | verts<=0.3mm: %d, <=1mm: %d de %d" % (tag, ds[0], ds[len(ds)//20], ds[len(ds)//2], n3, n1, len(ds)))
report("ANTES")
# 1) enderezar eje: minimizar la extension en Y rotando alrededor de X
P = thimble_world(); c = sum(P, Vector())/len(P)
best = None
for t in range(-40, 41):
    R = Matrix.Rotation(math.radians(t), 3, 'X')
    ys = [(R @ (p-c)).y for p in P]; ext = max(ys)-min(ys)
    if best is None or ext < best[0]: best = (ext, t)
print("[K] giro para enderezar: %d grados, extension Y %.2f mm" % (best[1], best[0]/M))
# lean ligero contra la espalda (3 grados, la boca hacia fuera ya queda abajo)
ang = math.radians(best[1])
Rm = Matrix.Rotation(ang, 4, 'X')
T = Matrix.Translation(c) @ Rm @ Matrix.Translation(-c)
inv = th.matrix_world.inverted()
for v in th.data.vertices: v.co = inv @ (T @ (th.matrix_world @ v.co))
# 2) llevar al contacto: mover a lo largo de la normal de la espalda hasta 0.15 mm
for it in range(12):
    P = thimble_world()
    best = min(((sd_pb(p), p) for p in P), key=lambda t: t[0][0])
    (d, loc, n), p = best
    shift = -n*(d - 0.15*M)
    # solo dentro de la zona de apoyo: sin deslizar en vertical
    shift.z = 0
    for v in th.data.vertices: v.co += inv.to_3x3() @ shift
# zona de apoyo plana: aplana hacia el plano de la espalda los vertices a menos de 2 mm (suavizado, derivada continua)
ZONA = 3.0*M; G0 = 0.15*M
for v in th.data.vertices:
    w = th.matrix_world @ v.co
    d, loc, n = sd_pb(w)
    if G0 < d < ZONA:
        t = (d-G0)/(ZONA-G0); s = t*t*(3-2*t)
        dn = G0 + (ZONA-G0)*t*s
        v.co = inv @ (w + n*(dn-d))
for it in range(4):  # sin penetracion: nada por debajo de G0
    for v in th.data.vertices:
        w = th.matrix_world @ v.co; d, loc, n = sd_pb(w)
        if d < G0: v.co = inv @ (loc + n*G0)
report("DESPUES")
# 3) correas: cinturon de cuero alrededor del torso a ~62% de la altura del dedal, rodeando el dedal por fuera
P = thimble_world(); zmin = min(p.z for p in P); zmax = max(p.z for p in P)
Zb = zmin + 0.62*(zmax-zmin)
band = [p for p in P if abs(p.z-Zb) < 0.6*M]
cx = sum(p.x for p in band)/len(band); cy = sum(p.y for p in band)/len(band)
R_t = max(math.hypot(p.x-cx, p.y-cy) for p in band)
print("[K] correa a z=%.2f mm, dedal centro (%.2f,%.2f) radio %.2f mm" % (Zb/M, cx/M, cy/M, R_t/M))
cl = [D[n] for n in ('outfit_peto_back', 'outfit_peto_front', 'outfit_jersey', 'outfit_trousers', 'outfit_peto_ties')]
bvh_c = world_bvh(cl)
cen = Vector((0, 0.0, Zb))
for it in range(3):
    pts = []
    for k in range(32):
        th_ = 2*math.pi*k/32; d_ = Vector((math.cos(th_), math.sin(th_), 0))
        h = bvh_c.ray_cast(cen + d_*0.03, -d_, 0.06)
        if h[0] is not None: pts.append(h[0])
    cen = Vector((sum(p.x for p in pts)/len(pts), sum(p.y for p in pts)/len(pts), Zb))
print("[K] centro del torso a esa altura (%.2f,%.2f) mm, %d impactos" % (cen.x/M, cen.y/M, len(pts)))
NS = 48; GAP = 0.08*M; TH = 0.5*M; HW = 0.8*M
rs = []
for i in range(NS):
    th_ = 2*math.pi*i/NS; d_ = Vector((math.cos(th_), math.sin(th_), 0))
    h = bvh_c.ray_cast(cen + d_*0.03, -d_, 0.06)
    r_t = (h[0]-cen).length if h[0] is not None else 0.0
    # circulo del dedal (centro cx,cy radio R_t+0.25): interseccion rayo-circulo, tramo exterior
    f = Vector((cen.x-cx, cen.y-cy, 0)); b = 2*f.dot(d_); cc = f.dot(f)-(R_t+0.3*M+TH*0)**2
    disc = b*b-4*cc
    r_c = 0.0
    if disc > 0: r_c = (-b+math.sqrt(disc))/2
    rs.append(max(r_t + GAP, r_c))
for it in range(3):  # alisado leve manteniendo el maximo
    rs = [max(r0, 0.5*r0+0.25*(rs[i-1]+rs[(i+1) % NS])) for i, r0 in enumerate(rs)]
# material y UV de referencia: correa del peto
ref = D['outfit_strap_L']
print("[K] ref strap_L material", [m.name for m in ref.data.materials], "grupos", len(ref.vertex_groups))
uvr = ref.data.uv_layers.active.data
us = [l.uv[0] for l in uvr]; vs = [l.uv[1] for l in uvr]
u0, u1, v0, v1 = min(us), max(us), min(vs), max(vs)
print("[K] UV strap_L bbox", round(u0, 3), round(u1, 3), round(v0, 3), round(v1, 3))
bm = bmesh.new(); uvl = bm.loops.layers.uv.verify()
secs = []
for i in range(NS):
    th_ = 2*math.pi*i/NS; d_ = Vector((math.cos(th_), math.sin(th_), 0)); r = rs[i]
    z = Vector((0, 0, 1))
    secs.append([bm.verts.new(cen + d_*r + z*HW), bm.verts.new(cen + d_*(r+TH) + z*HW),
                 bm.verts.new(cen + d_*(r+TH) - z*HW), bm.verts.new(cen + d_*r - z*HW)])
fl = []
for i in range(NS):
    j = (i+1) % NS
    for k in range(4):
        k2 = (k+1) % 4
        f = bm.faces.new((secs[i][k], secs[j][k], secs[j][k2], secs[i][k2])); f.smooth = False; fl.append((f, i, k))
bmesh.ops.recalc_face_normals(bm, faces=[f for f, _, _ in fl])
# la normal de la cara exterior (k=1) debe apuntar hacia fuera
f_ext = [f for f, i, k in fl if k == 1][0]
if f_ext.normal.dot(f_ext.calc_center_median()-cen) < 0:
    bmesh.ops.reverse_faces(bm, faces=[f for f, _, _ in fl])
# UV: parche en medio de la correa de referencia
pu0, pu1 = u0+(u1-u0)*0.35, u0+(u1-u0)*0.55; pv0, pv1 = v0+(v1-v0)*0.35, v0+(v1-v0)*0.45
for f, i, k in fl:
    for l, (ii, kk) in zip(f.loops, [(i, k), (i+1, k), (i+1, k+1), (i, k+1)]):
        l[uvl].uv = (pu0 + (pu1-pu0)*(ii % 8)/8.0, pv0 + (pv1-pv0)*(kk/4.0))
me = bpy.data.meshes.new("equip_thimble_straps"); bm.to_mesh(me); bm.free()
ob = bpy.data.objects.new("equip_thimble_straps", me)
for c_ in ref.users_collection: c_.objects.link(ob)
ob.parent = ref.parent; ob.matrix_parent_inverse = ref.matrix_parent_inverse.copy()
for m in ref.data.materials: me.materials.append(m)
# pesos: del vertice mas cercano de la espalda/frente/jersey; los del dedal siguen al dedal (spine_01)
for g in ref.vertex_groups: ob.vertex_groups.new(name=g.name)
src = [D[n] for n in ('outfit_peto_back', 'outfit_peto_front', 'outfit_jersey')]
kd = kdtree.KDTree(sum(len(o.data.vertices) for o in src)); ent = []
for o in src:
    for v in o.data.vertices:
        kd.insert(o.matrix_world @ v.co, len(ent)); ent.append((o, v))
kd.balance()
for v in me.vertices:
    p = v.co
    _, idx, dist = kd.find(p); o, sv = ent[idx]
    for g in sv.groups:
        nm = o.vertex_groups[g.group].name
        if nm in ob.vertex_groups: ob.vertex_groups[nm].add([v.index], g.weight, 'REPLACE')
md = ob.modifiers.new("Armature", 'ARMATURE'); md.object = rig
# 4) recorte de tris en zonas tapadas: pantalon y dedal (decimacion suave)
def decimate(o, ratio):
    md = o.modifiers.new("dec", 'DECIMATE'); md.ratio = ratio
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_move_to_index(modifier=md.name, index=0)
    bpy.ops.object.modifier_apply(modifier=md.name)
RATIO = {'outfit_trousers': 0.72, 'equip_thimble': 0.8}
for n, r in RATIO.items():
    decimate(D[n], r)
def tris(o):
    o.data.calc_loop_triangles(); return len(o.data.loop_triangles)
print("[K] tris trousers", tris(D['outfit_trousers']), "thimble", tris(D['equip_thimble']), "straps", tris(ob))
HAIR = ('hair_cards', 'brow_strands', 'beard_strands', 'beard_cards', 'brow_cards')
tot = sum(tris(o) for o in D if o.type == 'MESH' and o.name not in HAIR)
print("[K] TRIS TOTAL (sin pelo, con cabeza vieja)", tot)
bpy.ops.wm.save_as_mainfile(filepath=a[0], copy=False)
print("guardado")
