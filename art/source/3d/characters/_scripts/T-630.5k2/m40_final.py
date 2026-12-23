# T-630.5k2 m40: mediciones (distancias dedal/arco-espalda, poke-through, tris, huesos, px/mm) y guardado de clothes5.blend.
# Entrada C:/tmp5k2/p3.blend, salida art/source/3d/characters/tiny_human_v3d_clothes5.blend
import bpy, math, statistics, os
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath="C:/tmp5k2/p3.blend")
sc = bpy.context.scene; D = bpy.data.objects; M = 0.001
rig = D['TinyHuman_body.rig']; ad = rig.animation_data
def setact(nm):
    rig.data.pose_position = 'POSE'; ad.action = bpy.data.actions[nm]; ad.action_slot = ad.action.slots[0]; sc.frame_set(1); bpy.context.view_layer.update()
def ev_pts(o, dg):
    eo = o.evaluated_get(dg); me = eo.to_mesh(); pts = [eo.matrix_world @ v.co for v in me.vertices]
    polys = [tuple(p.vertices) for p in me.polygons]; eo.to_mesh_clear(); return pts, polys
def bvh_of(names, dg):
    vs, ps = [], []
    for n in names:
        p, q = ev_pts(D[n], dg); b = len(vs); vs += p; ps += [tuple(b+i for i in t) for t in q]
    return BVHTree.FromPolygons(vs, ps)
CLO = ['outfit_peto_back', 'outfit_jersey', 'outfit_trousers', 'outfit_peto_ties', 'outfit_strap_L', 'outfit_strap_R']
zone = None
def gaps(label):
    global zone
    dg = bpy.context.evaluated_depsgraph_get()
    bv = bvh_of(CLO, dg)
    def gap(p):
        h = bv.ray_cast(p, Vector((0, -1, 0)), 0.05)
        return None if h[0] is None else (p - h[0]).length/M
    th, _ = ev_pts(D['equip_thimble'], dg)
    if zone is None: zone = [i for i, p in enumerate(th) if (gap(p) is not None and gap(p) <= 1.0)]
    g = [gap(th[i]) for i in zone]; g = [x for x in g if x is not None]
    print("[M] %s dedal zona de apoyo n=%d  dist min %.2f mediana %.2f max %.2f mm" % (label, len(g), min(g), statistics.median(g), max(g)))
    # arco: distancia a la superficie (ropa+dedal) de los vertices de las ataduras, y por tramos del arco
    bv2 = bvh_of(CLO + ['equip_thimble'], dg)
    def gap2(p):
        h = bv2.ray_cast(p, Vector((0, -1, 0)), 0.05)
        return None if h[0] is None else (p - h[0]).length/M
    ls, _ = ev_pts(D['equip_lashing'], dg)
    gl = [gap2(p) for p in ls]; gl = [x for x in gl if x is not None]
    hk, _ = ev_pts(D['equip_hook'], dg)
    A = np.array([[*p] for p in hk]); c = A.mean(0); U, S, Vt = np.linalg.svd(A-c, full_matrices=False); t = (A-c) @ Vt[0]
    seg = []
    for k in range(10):
        lo, hi = np.percentile(t, k*10), np.percentile(t, min(100, k*10+10)); idx = [i for i in range(len(hk)) if lo <= t[i] <= hi]
        gg = [gap2(hk[i]) for i in idx]; gg = [x for x in gg if x is not None]
        seg.append(min(gg) if gg else None)
    sg = [round(x, 2) for x in seg if x is not None]
    print("[M] %s ataduras n=%d  dist min %.2f mediana %.2f max %.2f mm | arco, minimo por tramo (10 tramos): %s" % (label, len(gl), min(gl), statistics.median(gl), max(gl), sg))
def poke(label):
    dg = bpy.context.evaluated_depsgraph_get(); body = D['TinyHuman_body']
    bb = BVHTree.FromObject(body, dg); res = {}; tot = 0
    for o in D:
        if o.type == 'MESH' and o.name.startswith('outfit_'):
            pts, _ = ev_pts(o, dg); n = 0; w = 0.0
            for co in pts:
                loc, nr, idx, dd = bb.find_nearest(co)
                if loc is not None and dd < 1.5*M and (co-loc).dot(nr) < -0.02*M: n += 1; w = max(w, dd/M)
            res[o.name] = (n, round(w, 3)); tot += n
    # piel que sale por fuera de la ropa
    bc = bvh_of(CLO, dg); pts, _ = ev_pts(body, dg); outs = []
    for co in pts:
        loc, nr, idx, dd = bc.find_nearest(co)
        if loc is not None and dd < 1.5*M and (co-loc).dot(nr) > 0.02*M: outs.append(co)
    zs = sorted({round(p.z/M) for p in outs})
    print("[M] poke ropa-dentro-piel %s TOTAL %d %s | piel fuera de ropa (verts a <1.5 mm, lado exterior) %d  z(mm) %s" % (label, tot, {k: v for k, v in res.items() if v[0]} or "0", len(outs), zs[:12]))
rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
gaps("REPOSO"); poke("REPOSO")
for an in ('idle_pose', 'relaxed_pose', 'relaxed_pose_outfit'):
    setact(an)
    if an == 'idle_pose': gaps("IDLE_POSE")
    poke(an)
setact('idle_pose')
sm = D['equip_thimble_straps'].data; sm.polygons.foreach_set('use_smooth', [True]*len(sm.polygons)); sm.update()
# cuentas
HAIR = ('hair_cards', 'brow_cards', 'beard_cards', 'brow_strands', 'beard_strands')
tot = 0; hair = 0
for o in D:
    if o.type == 'MESH':
        o.data.calc_loop_triangles(); n = len(o.data.loop_triangles)
        if o.name in HAIR: hair += n
        else: tot += n
print("[M] tris sin pelo", tot, "pelo", hair, "huesos", len(rig.data.bones), "objetos", len(D))
print("[M] objetos", sorted(o.name for o in D))
bpy.ops.wm.save_as_mainfile(filepath="./art/source/3d/characters/tiny_human_v3d_clothes5.blend")
miss = []
for im in bpy.data.images:
    if im.source == 'FILE' and not im.packed_file:
        pth = bpy.path.abspath(im.filepath)
        if not os.path.exists(pth): miss.append((im.name, pth))
print("[M] texturas que faltan", miss or "ninguna", "| ejemplo ruta", [bpy.path.abspath(i.filepath) for i in bpy.data.images if i.source == 'FILE'][:2])
