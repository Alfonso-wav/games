# T-630.5c paso 6: reconstruye los tirantes (outfit_strap_R/L) con la misma topologia que en 5a pero sin el fallo:
# el rayo vertical de top() acertaba en la pared casi vertical del peto (z 35-55) en las filas de borde.
# Se mueven solo las posiciones (mismo orden de vertices => UV y pesos siguen validos). Guarda tiny_human_v3b.blend (etapa).
import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
M = 0.001; V = lambda *a: Vector(a)
C = "./art/source/3d/characters/"
bpy.ops.wm.open_mainfile(filepath=C + "tiny_human_v3.blend")
rig = bpy.data.objects['TinyHuman_body.rig']; rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
O = lambda n: bpy.data.objects[n]
dg = bpy.context.evaluated_depsgraph_get()
SURF = [BVHTree.FromObject(O(n), dg) for n in ('outfit_jersey', 'outfit_peto_front', 'outfit_peto_back')]
def top(x, y):
    best = None
    for b in SURF:
        h = b.ray_cast(V(x * M, y * M, 0.14), V(0, 0, -1), 0.2)
        if h[0] is not None and (best is None or h[0].z > best[0].z): best = (Vector(h[0]), Vector(h[1]))
    if best is None: return None
    n = best[1]; n = -n if n.z < 0 else n; return best[0] / M, n
def newpos(xs, hw, th=0.5):
    out = {}
    for pn, sg in (('outfit_peto_front', -1), ('outfit_peto_back', 1)):
        vs = [v.co / M for v in O(pn).data.vertices if abs(v.co.x / M - xs) < hw + 1.0 and v.co.z / M > 66]
        zt = max(v.z for v in vs); ed = [v.y for v in vs if v.z > zt - 1.2]; out[sg] = (zt, min(ed) if sg < 0 else max(ed))
    (ztf, yfa), (ztb, yba) = out[-1], out[1]; cols = (-hw, 0.0, hw); rows = []
    for z in (ztf - 3.6, ztf - 2.4, ztf - 1.2, ztf + 0.3): rows.append([V(xs + dx, yfa - 0.45, z) for dx in cols])
    ys = np.arange(yfa + 0.25, yba - 0.25 + 1e-6, 0.55); zz = np.full((len(ys), 3), np.nan)
    for i, y in enumerate(ys):
        for j, dx in enumerate(cols):
            r = top(xs + dx, float(y))
            # solo aciertos sobre el hombro; los de la pared del peto (muy por debajo del borde) se descartan
            if r and r[0].z > min(ztf, ztb) - 3.0: zz[i, j] = r[0].z + 0.55 * r[1].z
    for j in range(3):
        ok = ~np.isnan(zz[:, j]); xp = np.concatenate(([yfa], ys[ok], [yba])); fp = np.concatenate(([ztf + 0.8], zz[ok, j], [ztb + 0.8]))
        zz[:, j] = np.interp(ys, xp, fp)
    for _ in range(6):
        for j in range(3): zz[1:-1, j] = (zz[:-2, j] + 2 * zz[1:-1, j] + zz[2:, j]) / 4
    for i, y in enumerate(ys): rows.append([V(xs + dx, float(y), zz[i, j]) for j, dx in enumerate(cols)])
    for z in (ztb + 0.3, ztb - 1.2, ztb - 2.4, ztb - 3.6): rows.append([V(xs + dx, yba + 0.45, z) for dx in cols])
    bm = bmesh.new(); vs_ = [[bm.verts.new(p * M) for p in r] for r in rows]
    for i in range(len(rows) - 1):
        for j in range(2): bm.faces.new((vs_[i][j], vs_[i][j + 1], vs_[i + 1][j + 1], vs_[i + 1][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); mid = [f for f in bm.faces if abs(f.calc_center_median().y) < 3]
    if sum(f.normal.z for f in mid) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=th * M); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.verts.ensure_lookup_table(); co = np.array([v.co[:] for v in bm.verts]); bm.free()
    return co, (yfa, yba, ztf, ztb)
for name, xs, hw in (('outfit_strap_R', -11.6, 2.6), ('outfit_strap_L', 11.4, 2.3)):
    o = O(name); co, inf = newpos(xs, hw); old = np.array([v.co[:] for v in o.data.vertices])
    print(name, "verts viejo", len(old), "nuevo", len(co), "info", [round(c, 2) for c in inf])
    assert len(old) == len(co)
    # orden: las posiciones x deben coincidir con las viejas (misma topologia)
    print("  dx max vs viejo %.3f mm" % (np.abs(co[:, 0] - old[:, 0]).max() / M))
    for v, p in zip(o.data.vertices, co): v.co = p
    o.data.update()
    ed = np.array([[e.vertices[0], e.vertices[1]] for e in o.data.edges]); L = np.linalg.norm(co[ed[:, 0]] - co[ed[:, 1]], axis=1)
    print("  bbox z[%.1f,%.1f] y[%.1f,%.1f] arista med %.2f max %.2f ratio %.1f" % (co[:, 2].min() / M, co[:, 2].max() / M, co[:, 1].min() / M, co[:, 1].max() / M, np.median(L) / M, L.max() / M, L.max() / np.median(L)))
bpy.ops.wm.save_as_mainfile(filepath="C:/Users/usuario/humano_lab/t5c/stage1.blend")
print("OK guardado stage1")
