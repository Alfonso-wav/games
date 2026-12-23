# T-630.5k2 m1: sondeo de la espalda en reposo y estructura de arco/ataduras/dedal.
import bpy, sys, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v3d_clothes4.blend")
M = 0.001; D = bpy.data.objects; rig = D['TinyHuman_body.rig']
rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
def wbvh(names):
    vs, ps = [], []
    for n in names:
        o = D[n]
        b = len(vs); vs += [o.matrix_world @ v.co for v in o.data.vertices]; ps += [tuple(b+i for i in p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons(vs, ps)
cl = ['outfit_peto_back', 'outfit_jersey', 'outfit_trousers', 'outfit_peto_ties', 'outfit_strap_L', 'outfit_strap_R']
bv = wbvh(cl); bb = wbvh(['TinyHuman_body'])
def back_y(x, z, b=bv):
    h = b.ray_cast(Vector((x, 40*M, z)), Vector((0, -1, 0)), 0.08)
    return None if h[0] is None else h[0].y/M

for z in []:
    print("[P] z=%2d" % z, [None if back_y(x*M, z*M) is None else round(back_y(x*M, z*M), 1) for x in (-12, -8, -4, 0, 4, 8, 12)])
print("[P] perfil del cuerpo (piel) en x=0 por z", [(z, None if back_y(0, z*M, bb) is None else round(back_y(0, z*M, bb), 1)) for z in range(30, 92, 6)])
# anchura de torso (ropa) por z
for z in (40, 50, 60, 70, 80):
    xs = []
    for x in range(-30, 31):
        if back_y(x*M, z*M) is not None: xs.append(x)
    print("[P] z=%d ancho ropa x %s..%s" % (z, min(xs), max(xs)))
# pesos de los equipos
for n in ('equip_hook', 'equip_lashing', 'equip_thimble', 'equip_thread', 'equip_winch', 'equip_thimble_straps'):
    o = D[n]; print("[P]", n, "grupos", [g.name for g in o.vertex_groups], "modif", [(m.type) for m in o.modifiers])
# hook: eje y curva
o = D['equip_hook']; P = [o.matrix_world @ v.co for v in o.data.vertices]
cen = sum(P, Vector())/len(P)
import numpy as np
A = np.array([[p.x, p.y, p.z] for p in P]); c = A.mean(0); U, S, Vt = np.linalg.svd(A-c, full_matrices=False)
print("[P] hook PCA ejes", np.round(Vt, 3).tolist(), "sv", np.round(S/ math.sqrt(len(P))/M, 2).tolist())
t = (A-c) @ Vt[0]; order = np.argsort(t)
for k in range(0, 11):
    lo, hi = np.percentile(t, k*10), np.percentile(t, min(100, k*10+10))
    sel = A[(t >= lo) & (t <= hi)]
    print("[P] hook tramo %d centro mm" % k, np.round(sel.mean(0)/M, 1).tolist(), "n", len(sel))
o = D['equip_lashing']; Q = np.array([[*(o.matrix_world @ v.co)] for v in o.data.vertices])
# agrupar por z para ver travesanios
zs = np.round(Q[:, 2]/M).astype(int)
print("[P] lashing por z(mm) cuenta", sorted({int(z): int((zs == z).sum()) for z in set(zs)}.items()))
for z0 in (57, 64, 71, 78):
    sel = Q[(np.abs(Q[:, 2]/M-z0) < 3)]
    if len(sel): print("[P] lashing z~%d: x %.1f..%.1f y %.1f..%.1f" % (z0, sel[:, 0].min()/M, sel[:, 0].max()/M, sel[:, 1].min()/M, sel[:, 1].max()/M))
o = D['equip_thimble']; Q = np.array([[*(o.matrix_world @ v.co)] for v in o.data.vertices])
print("[P] thimble centro mm", np.round(Q.mean(0)/M, 1).tolist(), "bbox", np.round(Q.min(0)/M, 1).tolist(), np.round(Q.max(0)/M, 1).tolist())
# eje del dedal: PCA
c = Q.mean(0); U, S, Vt = np.linalg.svd(Q-c, full_matrices=False); print("[P] thimble PCA", np.round(Vt, 3).tolist(), np.round(S/math.sqrt(len(Q))/M, 2).tolist())
o = D['equip_thread']; Q = np.array([[*(o.matrix_world @ v.co)] for v in o.data.vertices])
for a_, b_ in ((0, 0.25), (0.25, 0.5), (0.5, 0.75), (0.75, 1.0)):
    idx = np.argsort(Q[:, 1]); s = Q[idx[int(a_*len(Q)):int(b_*len(Q))]]
    print("[P] thread cuartil y", a_, "centro", np.round(s.mean(0)/M, 1).tolist())
print("[P] objetos de la escena", [o.name for o in bpy.data.objects if o.type != 'MESH'])
