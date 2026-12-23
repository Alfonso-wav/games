# T-630.6c2 d10: recorte de triangulos (ojos, piel tapada, coraza, mangas, pantalon), suela a 2 mm, pliegues del pantalon y botas re-muestreadas.
# blender -b --python d10_trim.py   -> C:/tmp/c2/trim.blend (REST)
import sys, os, json, math
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c1")
from rlib import *
os.makedirs("C:/tmp/c2", exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=CH + "/tiny_human_v4_common.blend")
ob = lambda n: bpy.data.objects[n]
rig = ob('TinyHuman_body.rig'); rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
C_COM = bpy.data.collections['ropa_comun']
body, coraza, mangas, tro, soles, rodete, boots = ob('TinyHuman_body'), ob('v4_coraza'), ob('v4_mangas'), ob('outfit_trousers'), ob('outfit_soles'), ob('v4_rodete'), ob('outfit_boots')

def base_tris(me):
    me.calc_loop_triangles(); return len(me.loop_triangles)

def eval_tris(o):
    oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); me.calc_loop_triangles(); t = len(me.loop_triangles); oe.to_mesh_clear(); return t

def decimate(o, target_eval, vg=None):
    """Decimacion por colapso de la malla base hasta que los triangulos evaluados (con solidify) se acerquen a target_eval."""
    bt = base_tris(o.data); et = eval_tris(o); target_base = target_eval * bt / et
    if bt <= target_base: return
    tmp = o.copy()
    for c in o.users_collection: c.objects.link(tmp)
    for m in list(tmp.modifiers): tmp.modifiers.remove(m)
    dm = tmp.modifiers.new('dec', 'DECIMATE'); dm.decimate_type = 'COLLAPSE'; dm.use_collapse_triangulate = False
    if vg: dm.vertex_group = vg; dm.vertex_group_factor = 1.0
    lo, hi, best, bd = 0.02, 1.0, None, 1e18
    for i in range(10):
        r = (lo + hi) / 2; dm.ratio = r; bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        t = base_tris(me); d = abs(t - target_base)
        if d < bd:
            if best: bpy.data.meshes.remove(best)
            best, bd = me, d
        else: bpy.data.meshes.remove(me)
        if t > target_base: hi = r
        else: lo = r
    old = o.data; nm = old.name
    bpy.data.objects.remove(tmp, do_unlink=True)
    o.data = best; bpy.data.meshes.remove(old); best.name = nm
    for p in best.polygons: p.use_smooth = True
    print("[T] decimado", o.name, "base", bt, "->", base_tris(best), "eval", et, "->", eval_tris(o), "objetivo", target_eval, flush=True)

# ---------- ojos ----------
for n, t in (('eye_L', 350), ('eye_R', 350), ('eye_L_lid', 300), ('eye_R_lid', 300)):
    decimate(ob(n), t)

# ---------- suela a 2 mm (compresion lineal en z, la parte baja sube 0.3) ----------
mw = soles.matrix_world; mi = mw.inverted()
zs_ = [(mw @ v.co).z / MM for v in soles.data.vertices]; z0, z1 = min(zs_), max(zs_)
nz0 = z0 + 0.30; k = 2.0 / (z1 - z0)
for v in soles.data.vertices:
    w = mw @ v.co; z = w.z / MM; w.z = (nz0 + (z - z0) * k) * MM; v.co = mi @ w
soles.data.update()
print("[T] suela z", round(z0, 2), round(z1, 2), "->", round(nz0, 2), round(nz0 + 2.0, 2), flush=True)

# ---------- piel tapada del cuerpo ----------
T_CL, _ = bvh_of([coraza, mangas, tro, boots, soles, rodete])
mwb = body.matrix_world; n3 = mwb.to_3x3()
cov = []
for v in body.data.vertices:
    co = mwb @ v.co; n = (n3 @ v.normal).normalized()
    h = T_CL.ray_cast(co + n * 0.0001, n, 0.004)
    cov.append(h[0] is not None and co.z < 0.078)
prot = [not c for c in cov]
bm = bmesh.new(); bm.from_mesh(body.data); bm.verts.ensure_lookup_table()
for _ in range(2):
    add = [v.index for v in bm.verts if not prot[v.index] and any(prot[e.other_vert(v).index] for e in v.link_edges)]
    for i in add: prot[i] = True
bm.free()
print("[T] cuerpo vertices tapados (decimables)", sum(1 for p in prot if not p), "de", len(prot), flush=True)
g = body.vertex_groups.new(name='keepdec')
g.add([i for i, p in enumerate(prot) if p], 1.0, 'REPLACE')
ng0 = len(body.vertex_groups)
decimate(body, 12150, vg='keepdec')
body.vertex_groups.remove(body.vertex_groups['keepdec'])
print("[T] cuerpo grupos", len(body.vertex_groups), "(antes 66)", flush=True)

# ---------- coraza, mangas, pantalon ----------
decimate(coraza, 2400); decimate(mangas, 1800); decimate(tro, 1200)

# ---------- pliegues del pantalon: 4 grandes por pierna, tiesos, y arrugas en el tobillo ----------
def bpos(name, tail=False):
    pb = rig.pose.bones[name]; return (rig.matrix_world @ (pb.tail if tail else pb.head)) / MM
def leg_c(s):
    th_, kn, ft = bpos('thigh_' + s), bpos('calf_' + s), bpos('foot_' + s)
    def f(z):
        a, b = (kn, ft) if z < kn.z else (th_, kn)
        t = (z - a.z) / (b.z - a.z) if abs(b.z - a.z) > 1e-6 else 0
        return a.lerp(b, t)
    return f
LC = {1: leg_c('l'), -1: leg_c('r')}
def sst(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
me = tro.data
fold = me.attributes.new('fold', 'FLOAT', 'POINT')
mwt = tro.matrix_world; mit = mwt.inverted(); amax = 0.0
for v in me.vertices:
    w = mwt @ v.co; x, y, z = w.x / MM, w.y / MM, w.z / MM
    if z > 46.0 or z < 4.0: continue
    s = 1 if x > 0 else -1; c = LC[s](z)
    dx, dy = x - c.x, y - c.y; rr = math.hypot(dx, dy)
    if rr < 1e-6: continue
    ph = math.atan2(dy, dx)
    big = max(0.0, math.sin(4 * ph + 0.9 * s + 0.045 * z)) ** 1.5 * sst((z - 11.0) / 6.0) * sst((44.0 - z) / 8.0)
    ank = sst((14.0 - z) / 8.0) * sst((z - 4.0) / 3.0)
    smallw = (0.5 + 0.5 * math.sin(9 * ph + 1.4 * z + 0.6 * s)) * (0.6 + 0.4 * math.sin(2.3 * ph + 0.7 * z))
    amp = 0.38 * big + 0.55 * ank * smallw
    amax = max(amax, amp)
    w.x += dx / rr * amp * MM; w.y += dy / rr * amp * MM
    v.co = mit @ w
    fold.data[v.index].value = min(1.0, amp / 0.45)
me.update()
print("[T] pliegues pantalon amp max", round(amax, 3), flush=True)

# ---------- botas: re-muestreo 32x14 -> 24x10 y limpieza de la muesca ----------
bo = boots.data; NR, NL = 32, 14; PER = NR * NL + 2
assert len(bo.vertices) == 2 * PER, len(bo.vertices)
mwo = boots.matrix_world
P = [mwo @ v.co / MM for v in bo.vertices]
mat0 = boots.material_slots[0].material
bmn = bmesh.new(); NR2, NL2 = 24, 10
for b in range(2):
    base = b * PER
    G = [[Vector(P[base + i * NR + j]) for j in range(NR)] for i in range(NL)]
    cb, ct = Vector(P[base + NR * NL]), Vector(P[base + NR * NL + 1])
    if cb.z > ct.z: cb, ct = ct, cb
    # muesca: radio de cada anillo respecto a su centro; los pellizcos hacia dentro se sustituyen por el promedio de los vecinos
    for i in range(3, NL):
        cen = sum(G[i], Vector()) / NR
        for _ in range(3):
            r = [(G[i][j] - cen).to_2d().length for j in range(NR)]
            for j in range(NR):
                avg = (r[j - 1] + r[(j + 1) % NR]) / 2
                if r[j] < avg - 0.25:
                    d2 = (G[i][j] - cen).to_2d(); d2 = d2.normalized() * avg
                    G[i][j] = Vector((cen.x + d2.x, cen.y + d2.y, G[i][j].z))
    def gp(fi, fj):
        i0 = min(int(fi), NL - 2); t = fi - i0; j0 = int(fj) % NR; u = fj - int(fj); j1 = (j0 + 1) % NR
        a = G[i0][j0].lerp(G[i0][j1], u); bq = G[i0 + 1][j0].lerp(G[i0 + 1][j1], u); return a.lerp(bq, t)
    vr = [[bmn.verts.new(gp(ii * (NL - 1) / (NL2 - 1), jj * NR / NR2)) for jj in range(NR2)] for ii in range(NL2)]
    for ii in range(NL2 - 1):
        for jj in range(NR2):
            bmn.faces.new((vr[ii][jj], vr[ii][(jj + 1) % NR2], vr[ii + 1][(jj + 1) % NR2], vr[ii + 1][jj]))
    for ring_, up, cc in ((vr[0], False, cb), (vr[-1], True, ct)):
        cv = bmn.verts.new(Vector(cc))
        for jj in range(NR2):
            bmn.faces.new((ring_[jj], ring_[(jj + 1) % NR2], cv) if up else (ring_[(jj + 1) % NR2], ring_[jj], cv))
bmesh.ops.recalc_face_normals(bmn, faces=bmn.faces)
bmesh.ops.smooth_vert(bmn, verts=list(bmn.verts), factor=0.3, use_axis_x=True, use_axis_y=True, use_axis_z=True)
bpy.data.objects.remove(boots, do_unlink=True)
boots = new_obj('outfit_boots', bmn, mat0, C_COM)
print("[T] botas nuevas tris", eval_tris(boots), flush=True)

bpy.ops.wm.save_as_mainfile(filepath="C:/tmp/c2/trim.blend")
print("[T] guardado trim.blend")
